from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class LogUploadResponse(BaseModel):
    log_id: str
    filename: str
    timestamp: datetime

class AnalysisReport(BaseModel):
    log_id: str
    root_cause: str
    severity: str
    recommended_fix: str
    debug_steps: List[str]
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.now)

class HealthCheck(BaseModel):
    status: str
    version: str = "1.0.0"
