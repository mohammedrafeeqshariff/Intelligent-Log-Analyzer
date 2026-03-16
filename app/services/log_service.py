import uuid
import os
import shutil
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, Tuple

from app.config.settings import settings
from app.log_parser.parser import LogParser
from app.ai_analyzer.analyzer import AIAnalyzer
from app.models.schemas import AnalysisReport

class LogService:
    """
    Orchestrates the lifecycle of log files: storage, parsing, and analysis.
    """
    
    def __init__(self):
        self.storage_path = settings.storage_path
        self.reports_path = self.storage_path / "reports"
        self.reports_path.mkdir(exist_ok=True)
        self.ai_analyzer = AIAnalyzer()

    async def save_log(self, filename: str, content: bytes) -> str:
        """
        Saves uploaded log file and returns a unique log_id.
        """
        log_id = str(uuid.uuid4())
        file_path = self.storage_path / f"{log_id}_{filename}"
        
        with open(file_path, "wb") as f:
            f.write(content)
            
        return log_id

    def get_log_content(self, log_id: str) -> Optional[str]:
        """
        Retrieves the content of a previously uploaded log.
        """
        # Look for file starting with log_id
        for file in self.storage_path.glob(f"{log_id}_*"):
            if file.is_file():
                return file.read_text(errors='ignore')
        return None

    async def run_analysis(self, log_id: str) -> Optional[AnalysisReport]:
        """
        Parses logs and runs AI analysis, storing the result.
        """
        content = self.get_log_content(log_id)
        if not content:
            return None
            
        # 1. Parse logs
        parser = LogParser(content)
        log_summary = parser.get_summary_for_llm()
        
        # 2. AI Analysis
        ai_results = await self.ai_analyzer.analyze_logs(log_summary)
        
        # 3. Create Report
        report = AnalysisReport(
            log_id=log_id,
            root_cause=ai_results.get("root_cause", "Unknown"),
            severity=ai_results.get("severity", "Medium"),
            recommended_fix=ai_results.get("recommended_fix", "No recommendation"),
            debug_steps=ai_results.get("debug_steps", []),
            metadata={
                "parser_summary": log_summary[:500] + "..." if len(log_summary) > 500 else log_summary
            }
        )
        
        # 4. Save Report
        report_file = self.reports_path / f"{log_id}.json"
        report_file.write_text(report.model_dump_json())
        
        return report

    def get_report(self, log_id: str) -> Optional[AnalysisReport]:
        """
        Retrieves a saved analysis report.
        """
        report_file = self.reports_path / f"{log_id}.json"
        if report_file.exists():
            data = json.loads(report_file.read_text())
            return AnalysisReport(**data)
        return None
