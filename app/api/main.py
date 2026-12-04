"""
FastAPI backend for the React frontend.

Run:  uv run uvicorn app.api.main:app --reload --port 8000
(The Vite dev server on :5173 proxies /api/* here.)

Auth: the frontend sends the user's Supabase access token as `Authorization: Bearer <jwt>`.
Supabase signs user tokens with an asymmetric key (ES256/RS256) published at
{SUPABASE_URL}/auth/v1/.well-known/jwks.json; tokens are verified against that key set.
Projects still on the legacy shared secret issue HS256 tokens, verified with SUPABASE_JWT_SECRET.
"""
import asyncio
import logging
import os
import threading
import time
from typing import Any, Optional

import requests
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt
from jose.exceptions import ExpiredSignatureError, JWTClaimsError, JWTError
from sqlalchemy import text

from app.database.connection import engine

load_dotenv()
logger = logging.getLogger("prepwise.api")

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
SUPABASE_JWT_SECRET = os.getenv("SUPABASE_JWT_SECRET", "").strip()
JWT_AUDIENCE = "authenticated"
ASYMMETRIC_ALGORITHMS = {"ES256", "RS256"}

app = FastAPI(title="Prepwise Intel API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------------------------------- #
# Supabase JWT verification
# --------------------------------------------------------------------------- #
class JWKSCache:
    """Supabase's public signing keys, cached; refetched on expiry or an unknown key id."""

    TTL_SECONDS = 600
    MIN_REFETCH_SECONDS = 30  # don't let unknown-kid tokens hammer the JWKS endpoint

    def __init__(self, url: str):
        self.url = url
        self._keys: dict[str, dict] = {}
        self._fetched_at = 0.0
        self._lock = threading.Lock()

    def _refresh(self) -> None:
        response = requests.get(self.url, timeout=10)
        response.raise_for_status()
        self._keys = {k["kid"]: k for k in response.json().get("keys", []) if "kid" in k}
        self._fetched_at = time.monotonic()

    def get(self, kid: Optional[str]) -> Optional[dict]:
        with self._lock:
            age = time.monotonic() - self._fetched_at
            if not self._keys or age > self.TTL_SECONDS or (kid not in self._keys and age > self.MIN_REFETCH_SECONDS):
                self._refresh()
            return self._keys.get(kid) if kid else None


jwks_cache = JWKSCache(f"{SUPABASE_URL}/auth/v1/.well-known/jwks.json")


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, detail=detail, headers={"WWW-Authenticate": "Bearer"})


def verify_supabase_token(token: str) -> dict[str, Any]:
    """Validate signature, expiry, audience and issuer; return the token's claims."""
    if not SUPABASE_URL:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "SUPABASE_URL is not configured on the server.")
    try:
        header = jwt.get_unverified_header(token)
    except JWTError:
        raise _unauthorized("Malformed token.")

    algorithm = header.get("alg")
    if algorithm in ASYMMETRIC_ALGORITHMS:
        try:
            key: Any = jwks_cache.get(header.get("kid"))
        except requests.RequestException:
            logger.exception("Could not fetch Supabase JWKS")
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Could not reach Supabase to verify sign-in.")
        if key is None:
            raise _unauthorized("Token signed with an unknown key.")
    elif algorithm == "HS256":
        if not SUPABASE_JWT_SECRET:
            raise _unauthorized("HS256 tokens need SUPABASE_JWT_SECRET to be configured on the server.")
        key = SUPABASE_JWT_SECRET
    else:
        raise _unauthorized("Unsupported token algorithm.")

    try:
        claims = jwt.decode(
            token,
            key,
            algorithms=[algorithm],  # pinned to the header's (allow-listed) alg
            audience=JWT_AUDIENCE,
            issuer=f"{SUPABASE_URL}/auth/v1",
        )
    except ExpiredSignatureError:
        raise _unauthorized("Session expired. Please sign in again.")
    except JWTClaimsError:
        raise _unauthorized("Token audience or issuer is invalid.")
    except JWTError:
        raise _unauthorized("Invalid token.")

    if not claims.get("sub"):
        raise _unauthorized("Token has no subject.")
    return claims


bearer_scheme = HTTPBearer(auto_error=False)


def current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme)) -> dict[str, Any]:
    """FastAPI dependency: the verified Supabase JWT claims of the caller."""
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise _unauthorized("Missing Bearer token.")
    return verify_supabase_token(credentials.credentials)


# --------------------------------------------------------------------------- #
# Data access
# --------------------------------------------------------------------------- #
def fetch_profile(user_id: str) -> Optional[dict[str, Any]]:
    with engine.connect() as conn:
        row = conn.execute(
            text(
                "SELECT id, digest_email, career_role, schedule_time, timezone, is_active, created_at, updated_at "
                "FROM public.user_profiles WHERE id = :id"
            ),
            {"id": user_id},
        ).mappings().first()
    return dict(row) if row else None


# --------------------------------------------------------------------------- #
# Pipeline runs
# --------------------------------------------------------------------------- #
# One run at a time: every run clears and rebuilds the shared ChromaDB store
# (app/chroma_db), so concurrent runs would corrupt each other's retrieval.
_pipeline_lock = threading.Lock()
_background_tasks: set[asyncio.Task] = set()


def _run_pipeline_locked(user_id: str, field: str, recipient_email: str, recipient_name: Optional[str]) -> None:
    try:
        from app.daily_runner import run_daily_pipeline  # heavy import (chromadb, genai): load on first run

        result = run_daily_pipeline(
            user_id=user_id, field=field, recipient_email=recipient_email, recipient_name=recipient_name
        )
        logger.info("Digest run for %s finished: success=%s", user_id, result.get("success"))
    except Exception:
        logger.exception("Digest run for %s crashed", user_id)
    finally:
        _pipeline_lock.release()


# --------------------------------------------------------------------------- #
# Routes
# --------------------------------------------------------------------------- #
@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/me/profile")
async def me_profile(claims: dict = Depends(current_user)) -> Any:
    profile = await asyncio.to_thread(fetch_profile, claims["sub"])
    if profile is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No profile yet. Finish onboarding first.")
    return jsonable_encoder(profile)


@app.post("/api/run-digest", status_code=status.HTTP_202_ACCEPTED)
async def run_digest(claims: dict = Depends(current_user)) -> dict[str, str]:
    user_id = claims["sub"]
    profile = await asyncio.to_thread(fetch_profile, user_id)
    if profile is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No profile yet. Finish onboarding first.")
    if not profile["is_active"]:
        raise HTTPException(status.HTTP_409_CONFLICT, "Your digest is paused.")
    if not os.getenv("RESEND_API_KEY", "").strip():
        # Fail now rather than reporting "queued" and failing silently in the background.
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Email delivery is not configured on the server.")

    if not _pipeline_lock.acquire(blocking=False):
        raise HTTPException(
            status.HTTP_409_CONFLICT, "A digest is already being generated. Please try again in a few minutes."
        )

    metadata = claims.get("user_metadata") or {}
    recipient_name = metadata.get("full_name") or metadata.get("name")
    try:
        task = asyncio.create_task(
            asyncio.to_thread(
                _run_pipeline_locked, user_id, profile["career_role"], profile["digest_email"], recipient_name
            )
        )
    except Exception:
        _pipeline_lock.release()  # the worker never started, so it can't release the lock itself
        raise
    _background_tasks.add(task)  # keep a reference so the task isn't garbage-collected mid-run
    task.add_done_callback(_background_tasks.discard)

    return {"status": "queued", "user_id": user_id}
