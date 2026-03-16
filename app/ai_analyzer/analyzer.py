import google.generativeai as genai
import json
import logging
from typing import Dict, Any, Optional
from app.config.settings import settings

logger = logging.getLogger(__name__)

class AIAnalyzer:
    """
    Service to interface with Google Gemini API for log analysis.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
        else:
            logger.warning("GEMINI_API_KEY not set. AI analysis will fail.")
            self.model = None

    async def analyze_logs(self, log_summary: str) -> Dict[str, Any]:
        """
        Sends summarized logs to Gemini and returns structured debugging insights.
        """
        if not self.model:
            return {
                "error": "AI Analyzer not configured. Please provide a GEMINI_API_KEY.",
                "root_cause": "Configuration Error",
                "severity": "N/A",
                "recommended_fix": "Set GEMINI_API_KEY in environment variables.",
                "debug_steps": []
            }

        prompt = f"""
        You are a senior DevOps engineer and SRE specializing in log analysis.
        Analyze the following summarized log events and provide a structured debugging report.
        
        LOG DATA:
        {log_summary}
        
        RESPONSE REQUIREMENTS:
        - Return the response ONLY in valid JSON format.
        - Analyze the most likely root causes based on the patterns.
        - Estimate the severity level (High, Medium, Low).
        - Provide actionable recommended fixes and specific debugging steps.
        
        EXPECTED JSON FORMAT:
        {{
            "root_cause": "Detailed explanation of what went wrong",
            "severity": "High/Medium/Low",
            "recommended_fix": "Primary fix recommendation",
            "debug_steps": [
                "Step 1 to investigate/verify",
                "Step 2 to investigate/verify"
            ]
        }}
        """

        try:
            response = self.model.generate_content(prompt)
            # Find JSON block if LLM added markdown
            text = response.text
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            return json.loads(text)
        except Exception as e:
            logger.error(f"AI Analysis failed: {e}")
            return {
                "error": f"Failed to analyze logs through AI: {str(e)}",
                "root_cause": "Analysis Pipeline Failure",
                "severity": "Low",
                "recommended_fix": "Retry analysis or check API quota.",
                "debug_steps": ["Check Gemini API status", "Verify log content size"]
            }
