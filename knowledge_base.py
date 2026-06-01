"""
Knowledge base for SCF platform
Mock data representing real enterprise knowledge
"""
import numpy as np
from datetime import datetime, timedelta

# SUPPLIER DATABASE (Mock, but realistic)
SUPPLIERS = {
    "SUP001": {
        "name": "ElectroCore Systems",
        "industry": "Electronics",
        "location": "China",
        "contract_tier": "Strategic",
        "avg_payment_history": -3,  # Pay 3 days early
        "on_time_delivery_rate": 0.98,
        "financial_health_score": 82,
        "annual_spend": 45000000,
        "payment_terms_current": 60,
        "scf_eligible": True,
        "payment_pattern": "predictable",
        "cash_flow_status": "stable",
    },
    "SUP002": {
        "name": "Precision Materials Inc",
        "industry": "Materials",
        "location": "Singapore",
        "contract_tier": "Important",
        "avg_payment_history": 5,  # Pay 5 days late
        "on_time_delivery_rate": 0.92,
        "financial_health_score": 71,
        "annual_spend": 28000000,
        "payment_terms_current": 45,
        "scf_eligible": True,
        "payment_pattern": "variable",
        "cash_flow_status": "stressed",
    },
    "SUP003": {
        "name": "LogisticsPro Global",
        "industry": "Logistics",
        "location": "India",
        "contract_tier": "Transactional",
        "avg_payment_history": 12,  # Pay 12 days late
        "on_time_delivery_rate": 0.85,
        "financial_health_score": 58,
        "annual_spend": 12000000,
        "payment_terms_current": 30,
        "scf_eligible": True,
        "payment_pattern": "risky",
        "cash_flow_status": "concerning",
    },
}

# HONEYWELL TREASURY POLICY
TREASURY_POLICY = {
    "normal_payment_term_days": 60,
    "scf_discount_rates": {
        "Strategic": {"30days": 0.025, "60days": 0.032},
        "Important": {"30days": 0.032, "60days": 0.038},
        "Transactional": {"30days": 0.038, "60days": 0.045},
    },
    "payment_method_thresholds": {
        "normal": {"max_risk_score": 40, "min_annual_spend": 1000000},
        "scf": {"min_risk_score": 41, "max_risk_score": 75},
        "immediate": {"min_risk_score": 76, "requires_approval": True},
    },
    "wc_optimization_target": 35000000,  # $35M annual
}

# SCF MARKET CONDITIONS (Updated 2026)
SCF_MARKET_CONDITIONS = {
    "cny": {"rate": 0.035, "availability": "high"},
    "usd": {"rate": 0.032, "availability": "high"},
    "eur": {"rate": 0.028, "availability": "high"},
    "sgd": {"rate": 0.030, "availability": "high"},
    "inr": {"rate": 0.045, "availability": "medium"},
}

def get_supplier(supplier_id: str) -> dict:
    """Retrieve supplier from database"""
    return SUPPLIERS.get(supplier_id, None)

def calculate_risk_score(supplier_data: dict) -> float:
    """
    Calculate supplier risk score (0-100)
    Higher = riskier
    """
    # Weighted factors
    payment_lateness = supplier_data["avg_payment_history"]  # Positive = late
    delivery_failure_rate = 1 - supplier_data["on_time_delivery_rate"]
    financial_health = 100 - supplier_data["financial_health_score"]
    
    # Weighted calculation
    risk_score = (
        (payment_lateness * 3) +  # Weight 3: payment history critical
        (delivery_failure_rate * 100 * 2) +  # Weight 2: delivery matters
        (financial_health * 0.5)  # Weight 0.5: health is secondary
    )
    
    return min(100, max(0, risk_score))  # Clamp 0-100

def get_scf_recommendation(risk_score: float, annual_spend: float) -> dict:
    """
    Recommend SCF enrollment based on risk + spend
    """
    if risk_score < 40:
        return {
            "eligible": True,
            "recommendation": "Standard SCF available, unlikely to need",
            "priority": "low",
        }
    elif risk_score < 60:
        return {
            "eligible": True,
            "recommendation": "Recommend SCF for cash flow optimization",
            "priority": "medium",
        }
    else:
        return {
            "eligible": True,
            "recommendation": "Recommend SCF for cash flow support",
            "priority": "high",
        }

def estimate_wc_freed(invoice_amount: float, current_days: int, optimized_days: int) -> float:
    """
    Calculate working capital freed by optimizing payment terms
    Formula: amount * (days_reduction / 365)
    """
    if optimized_days >= current_days:
        return 0  # No benefit if extending terms
    
    days_freed = current_days - optimized_days
    wc_freed = invoice_amount * (days_freed / 365)
    return wc_freed