"""
Data models for the multi-agent SCF platform
Represents real enterprise data structures
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class Invoice(BaseModel):
    """Represents a supplier invoice"""
    invoice_id: str
    supplier_id: str
    supplier_name: str
    amount: float
    currency: str
    invoice_date: datetime
    due_date: datetime
    po_number: str
    line_items: list = []  # List of items ordered
    status: str = "pending"

class Supplier(BaseModel):
    """Represents a supplier in the system"""
    supplier_id: str
    name: str
    industry: str
    location: str
    contract_tier: str  # Strategic, Important, Transactional
    avg_payment_history: float  # Days late (negative = early)
    on_time_delivery_rate: float  # 0-1
    financial_health_score: float  # 0-100
    annual_spend: float
    payment_terms_current: int  # Days
    scf_eligible: bool = True

class AnalysisResult(BaseModel):
    """Result from an agent"""
    agent_name: str
    status: str  # approved, flagged, requires_review
    score: Optional[float] = None
    reasoning: str
    recommendation: Optional[str] = None
    data: dict  # Raw output data
    confidence: float  # 0-1

class Decision(BaseModel):
    """Final payment decision"""
    invoice_id: str
    payment_method: str  # "normal", "scf", "immediate"
    payment_date: datetime
    discount_offered: Optional[float] = None  # Percentage
    estimated_wc_freed: float
    risk_level: str  # "low", "medium", "high"
    confidence_score: float  # 0-1