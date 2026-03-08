from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class ExtractedParam(BaseModel):
    icon: str
    label: str


class AnalyzeRequest(BaseModel):
    farmer_id: str = Field(..., description='Stable client-side id for idempotency grouping')
    crop: str
    irrigation: str
    machinery: str
    water_source: Optional[str] = None
    village: Optional[str] = None
    farm_size_acres: Optional[float] = None
    observations: Optional[str] = None
    question: str
    language: Literal['en', 'hi'] = 'en'
    soil_report_uploaded: bool = False
    extracted_params: List[ExtractedParam] = []


class CauseItem(BaseModel):
    factor: str
    effect: str


class PeerItem(BaseModel):
    name: str
    action: str
    outcome: str
    type: Literal['good', 'bad', 'neutral']


class AnalyzeResponse(BaseModel):
    confidence: Literal['HIGH', 'MEDIUM', 'LOW']
    signal: Literal['ACT', 'WAIT', 'AVOID']
    risk_score: int
    plain_reason: str
    plain_reason_hi: Optional[str] = None
    cause_chain: List[CauseItem]
    peers: List[PeerItem]
    peer_insight: str
    safe_options: List[str]
    explanation_source: Literal['bedrock', 'rule_fallback']
    machine_advice: str
    request_id: str
    duplicate_request: bool = False
