import os
import time
import logging
from google import genai
from google.genai import types
from google.genai.errors import ServerError
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class DigestAgent:
    def __init__(self):
        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = "gemini-3.5-flash"

    def generate_career_dashboard(self, raw_tech_news: str, raw_job_listings: str, field: str = "AI/ML Engineer") -> str:
        """
        Generates a highly structured 3-item career dashboard.
        Optimized to bypass internal chain-of-thought truncation issues.
        """
        
        system_instruction = (
            f"You are an elite Tech Career Coach specializing in the {field} domain. "
            "Your task is to synthesize raw tech data into exactly three structured sections. "
            "CRITICAL: Do not output any thinking process, internal reasoning, or introductory remarks. "
            "Begin your output immediately with the markdown title line '# 🎯 DAILY TECH CAREER & UPSKILL DASHBOARD'."
        )

        prompt = f"""
        Analyze the raw input data provided below and compile a 3-item dashboard.
        Do not explain your thought process. Do not write a chain of thought. Go straight to the output.

        ### DATA INPUTS:
        ---
        RAW TECH NEWS:
        {raw_tech_news}

        RAW JOB LISTINGS:
        {raw_job_listings}
        ---

        ### STRICT OUTPUT FORMAT REQUIREMENT:
        You must output EXACTLY three main items following this structure:

        # 🎯 DAILY TECH CAREER & UPSKILL DASHBOARD

        ## 🚀 ITEM 1: UPSKILL FOCUS & ROADMAP
        - **Target Skill/Tool**: Select one highly relevant technical skill or tool needed for a modern {field} (e.g., PyTorch, LangChain, Vector Databases).
        - **Actionable Steps**: Provide 2 brief bullet points on what to master.
        - **Suggested Resource**: Provide a specific search concept phrase for a YouTube search (e.g., "Search on YouTube: '[Skill Name] full course tutorial for beginners'").

        ## 💡 ITEM 2: POSITIVE TECH INNOVATION
        - **The Breakthrough**: Identify the most meaningful, positive technical advancement or invention from the RAW TECH NEWS.
        - **Why It Matters**: Summarize its immediate industry impact in 2 clear, short bullet points.
        - **Source Link**: [Provide the exact URL link to the article or corporate announcement from the RAW TECH NEWS context]

        ## 💼 ITEM 3: FRESH TARGETED JOB OPENING (< 1000 Applicants)
        - Find a relevant job opening from the RAW JOB LISTINGS posted within the last 24 hours that states or implies low application volume (<1000 applicants).
        - **Job Title**: [Title]
        - **Company**: [Company Name]
        - **Key Requirement**: [1 major skill they request]
        - **Application Link**: [Provide the source URL]

        ### MISSING DATA RULE:
        - If RAW TECH NEWS says "NO FRESH ITEMS TODAY", ITEM 2 must contain only the line "_No fresh tech news today._"
        - If RAW JOB LISTINGS says "NO FRESH ITEMS TODAY", ITEM 3 must contain only the line "_No fresh job openings today._"
        - Never invent articles, companies, job postings or links that are not in the DATA INPUTS.
        """

        max_retries = 3
        base_delay = 4  # seconds

        for attempt in range(max_retries):
            try:
                # Increased limit to 2048 to completely eliminate buffer exhaustion
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.2, 
                        max_output_tokens=2048 
                    ),
                )
                
                if hasattr(response, 'text') and response.text:
                    return response.text
                
                text_parts = [
                    part.text for part in response.candidates[0].content.parts 
                    if hasattr(part, 'text') and part.text
                ]
                return "".join(text_parts)

            except ServerError as e:
                if e.code == 503 and attempt < max_retries - 1:
                    sleep_duration = base_delay * (2 ** attempt)
                    logger.warning(f"⚠️ Gemini API model is experiencing high demand (503). Retrying in {sleep_duration}s...")
                    time.sleep(sleep_duration)
                    continue
                else:
                    logger.error(f"❌ Gemini API completely unavailable after retries: {e}")
                    return (
                        "# 🎯 DAILY TECH CAREER & UPSKILL DASHBOARD\n\n"
                        "## ⚠️ SYSTEM NOTICE\n"
                        "The upstream AI modeling engine is currently experiencing exceptionally high traffic loads. "
                        "Please re-trigger the aggregator pipeline execution shortly."
                    )
            except Exception as e:
                logger.error(f"❌ Unexpected agent failure: {e}")
                return "<h2>Pipeline Error</h2><p>An unexpected error occurred during summary synthesis.</p>"