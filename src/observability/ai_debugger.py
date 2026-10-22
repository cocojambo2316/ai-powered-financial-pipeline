"""
Module: ai_debugger.py
Description: Automated Root-Cause Analysis (RCA) interceptor using Gemini API.
"""

import os
import logging
from dotenv import load_dotenv
from google import genai

logger = logging.getLogger("AI_Debugger")


def analyze_pipeline_failure(logs_or_traceback: str) -> str:
    """
    """
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        logger.warning(
            "GEMINI_API_KEY not found in .env. "
            "Add GEMINI_API_KEY=... in .env for AI RCA."
        )
        return "AI analysis skipped: missing GEMINI_API_KEY."

    prompt = f"""
    You are a Senior Data Reliability Engineer.
    An ELT pipeline ingesting financial stock data into PostgreSQL has failed.

    Execution log and error traceback:
    --------------------------------------------------
    {logs_or_traceback}
    --------------------------------------------------

    Provide a concise Root-Cause Analysis (RCA) formatted as:
    1. **Root Cause:** (What broke and why in 1-2 sentences)
    2. **Error Category:** (Network / Rate Limit / Database / Schema Drift / Authentication)
    3. **Actionable Fix:** (Exact steps to resolve the issue)
    """

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
        )
        report = response.text
        print("\n" + "=" * 55)
        print("          AI ROOT-CAUSE ANALYSIS REPORT          ")
        print("=" * 55)
        print(report)
        print("=" * 55 + "\n")
        return report

    except Exception as e:
        logger.error(f"Failed to perform AI analysis of logs: {e}")
        return "AI analysis failed."