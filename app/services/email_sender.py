"""
Outbound email via the Resend API (https://resend.com).

Every digest is sent FROM one server address (RESEND_FROM_EMAIL) TO a destination address.
Users only ever supply where to deliver; no one provides mailbox credentials.

Env:
  RESEND_API_KEY     required: API key from resend.com
  RESEND_FROM_EMAIL  optional: "Name <address>" on a domain verified in Resend.
                     Defaults to Resend's shared test sender, which can only deliver to the
                     email address of the Resend account that owns the API key.
"""
import os

import resend

DEFAULT_FROM = "Prepwise Intel <onboarding@resend.dev>"


def _clean(value: str | None) -> str:
    """Strip whitespace and stray quotes that sneak in from .env files."""
    return (value or "").strip().strip("'").strip('"').strip()


def send_html_email(to: str, subject: str, html: str) -> dict:
    """
    Send one HTML email. Returns {"success": bool, "error": str | None, "id": str | None}
    and never raises, so the pipeline can report the failure instead of crashing.
    """
    api_key = _clean(os.getenv("RESEND_API_KEY"))
    if not api_key:
        return {"success": False, "error": "RESEND_API_KEY is not set.", "id": None}

    to = _clean(to)
    if not to:
        return {"success": False, "error": "No recipient email address.", "id": None}

    resend.api_key = api_key
    params: resend.Emails.SendParams = {
        "from": _clean(os.getenv("RESEND_FROM_EMAIL")) or DEFAULT_FROM,
        "to": [to],
        "subject": subject,
        "html": html,
    }
    try:
        response = resend.Emails.send(params)
        return {"success": True, "error": None, "id": response.get("id")}
    except Exception as e:  # resend.exceptions.ResendError and network errors
        return {"success": False, "error": f"Resend: {e}", "id": None}
