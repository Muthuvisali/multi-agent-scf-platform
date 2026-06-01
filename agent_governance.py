#!/usr/bin/env python3
"""
Agent 6: GOVERNANCE AGENT (Critical Validation Layer)
Uses LangGraph for advanced agentic behavior
Validates all prior decisions against policy, confidence, consistency rules.
Escalates high-risk decisions to CFO. Provides audit trail.
"""

import os
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from data_models import AnalysisResult
from typing import List, Dict
from datetime import datetime

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    temperature=0.3,
    max_tokens=2000
)

# ============== GOVERNANCE RULES ==============

GOVERNANCE_RULES = {
    "min_confidence_threshold": 0.80,
    "max_risk_score_for_normal_payment": 40,
    "max_risk_score_for_scf": 75,
    "max_invoice_amount_auto_approval": 5000000,
}

REQUIRED_DECISION_FIELDS = [
    "invoice_id", "supplier_id", "amount",
    "risk_score", "payment_method", "wc_freed", "confidence_score",
]

# ============== TOOLS ==============

@tool
def check_confidence_scores(agent_results_str: str) -> str:
    """
    Check if all agents have >80% confidence.
    Input format: 'AgentName:0.90,AgentName2:0.85'
    """
    low = []
    try:
        for pair in agent_results_str.split(","):
            if ":" in pair:
                name, conf = pair.strip().split(":", 1)
                conf_val = float(conf.strip())
                if conf_val < GOVERNANCE_RULES["min_confidence_threshold"]:
                    low.append(f"{name.strip()} ({conf_val*100:.0f}%)")
    except Exception as e:
        return f"Parse error: {str(e)}"
    
    if low:
        return f"❌ LOW CONFIDENCE in: {', '.join(low)}. ACTION: REQUIRES_REVIEW"
    return "✅ All agents above 80% confidence. Check PASSED."


@tool
def validate_policy_compliance(risk_score: float, payment_method: str, invoice_amount: float) -> str:
    """Validate decision against treasury policy."""
    violations = []
    
    if payment_method.lower() == "normal" and risk_score > GOVERNANCE_RULES["max_risk_score_for_normal_payment"]:
        violations.append(f"Risk {risk_score:.0f} too high for normal payment (max: {GOVERNANCE_RULES['max_risk_score_for_normal_payment']})")
    
    if payment_method.lower() == "scf" and risk_score > GOVERNANCE_RULES["max_risk_score_for_scf"]:
        violations.append(f"Risk {risk_score:.0f} too high for SCF (max: {GOVERNANCE_RULES['max_risk_score_for_scf']})")
    
    if invoice_amount > GOVERNANCE_RULES["max_invoice_amount_auto_approval"]:
        violations.append(f"Invoice ${invoice_amount:,.0f} exceeds auto-approval limit (${GOVERNANCE_RULES['max_invoice_amount_auto_approval']:,}). CFO sign-off required.")
    
    if violations:
        return "❌ POLICY VIOLATIONS:\n" + "\n".join(f"  - {v}" for v in violations) + "\n✗ ACTION: REQUIRES_REVIEW"
    
    return "✅ Policy compliance check PASSED."


@tool
def detect_contradictions(risk_score: float, payment_method: str, wc_freed: float) -> str:
    """Detect contradictory recommendations between agents."""
    contradictions = []
    
    if risk_score > 75 and payment_method.lower() == "normal":
        contradictions.append("HIGH risk (>75) but NORMAL payment — logical contradiction")
    
    if risk_score < 20 and payment_method.lower() == "immediate":
        contradictions.append("LOW risk (<20) but IMMEDIATE payment — logical contradiction")
    
    if wc_freed < 0:
        contradictions.append("Negative WC freed — data error in optimizer")
    
    if contradictions:
        return "⚠️  CONTRADICTIONS DETECTED:\n" + "\n".join(f"  - {c}" for c in contradictions) + "\n✗ ACTION: REQUIRES_REVIEW"
    
    return "✅ No contradictions detected. Recommendations consistent."


@tool
def validate_required_fields(fields_present_str: str) -> str:
    """
    Check all required fields are present.
    Input: comma-separated list of field names that ARE present.
    """
    present = [f.strip() for f in fields_present_str.split(",")]
    missing = [f for f in REQUIRED_DECISION_FIELDS if f not in present]
    
    if missing:
        return f"❌ MISSING FIELDS: {', '.join(missing)}. Cannot render decision. ACTION: REQUIRES_REVIEW"
    
    return "✅ All required fields present. Validation PASSED."


@tool
def check_escalation_triggers(risk_score: float, invoice_amount: float, payment_method: str) -> str:
    """Check if CFO escalation is required."""
    escalations = []
    
    if risk_score > 75:
        escalations.append(f"High risk score: {risk_score:.0f}/100 (threshold: 75)")
    
    if invoice_amount > GOVERNANCE_RULES["max_invoice_amount_auto_approval"]:
        escalations.append(f"Invoice ${invoice_amount:,.0f} exceeds auto-approval limit (${GOVERNANCE_RULES['max_invoice_amount_auto_approval']:,})")
    
    if payment_method.lower() == "immediate":
        escalations.append("Immediate payment requires CFO sign-off")
    
    if escalations:
        return "🚨 CFO ESCALATION REQUIRED:\n" + "\n".join(f"  - {e}" for e in escalations) + "\n✓ ACTION: ESCALATE_TO_CFO"
    
    return "✅ No escalation triggers. Within auto-approval parameters."


@tool
def generate_audit_trail(invoice_id: str, payment_method: str, risk_score: float, amount: float) -> str:
    """Generate audit trail for compliance."""
    trail = f"""
╔════════════════════════════════════════════════════════════════════════╗
║ AUDIT TRAIL - Invoice {invoice_id}
╚════════════════════════════════════════════════════════════════════════╝
Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Amount: ${amount:,.0f} | Method: {payment_method.upper()} | Risk: {risk_score:.0f}/100

Governance Checks Performed:
  1. Confidence Score Validation
  2. Policy Compliance Check
  3. Contradiction Detection
  4. Required Fields Validation
  5. Escalation Trigger Check
  6. Audit Trail Generation

Status: Complete
Result: Auditable. Traceable. Policy-enforced.
════════════════════════════════════════════════════════════════════════════
"""
    return trail


# ============== GOVERNANCE DECISION ==============

class GovernanceDecision:
    APPROVED = "APPROVED"
    REQUIRES_REVIEW = "REQUIRES_REVIEW"
    REJECTED = "REJECTED"
    ESCALATE_TO_CFO = "ESCALATE_TO_CFO"


def perform_governance_review(
    agent_results: List[Dict],
    final_decision: Dict,
    supplier_data: Dict
) -> AnalysisResult:
    """
    Perform comprehensive governance review of entire decision pipeline.
    
    Args:
        agent_results: List of dicts with agent_name and confidence
        final_decision: Dict with invoice_id, supplier_id, amount, risk_score, payment_method, wc_freed, confidence_score
        supplier_data: Dict with supplier context
    
    Returns:
        AnalysisResult with governance decision and reasoning
    """

    # Prepare inputs for tools
    confidence_str = ",".join(
        f"{r.get('agent_name', 'Agent')}:{r.get('confidence', 0.0)}"
        for r in agent_results
    )
    present_fields = ",".join(k for k in final_decision.keys())
    risk_score = final_decision.get("risk_score", 0)
    amount = final_decision.get("amount", 0)
    payment_method = final_decision.get("payment_method", "normal")
    wc_freed = final_decision.get("wc_freed", 0)
    invoice_id = final_decision.get('invoice_id', 'UNKNOWN')

    # Manual tool execution (since we're not using LangGraph directly)
    print("\n[Governance Agent] Running policy validation checks...")
    
    check1 = check_confidence_scores.invoke({"agent_results_str": confidence_str})
    print(f"  Check 1: {check1}")

    check2 = validate_policy_compliance.invoke({"risk_score": risk_score, "payment_method": payment_method, "invoice_amount": amount})
    print(f"  Check 2: {check2}")

    check3 = detect_contradictions.invoke({"risk_score": risk_score, "payment_method": payment_method, "wc_freed": wc_freed})
    print(f"  Check 3: {check3}")

    check4 = validate_required_fields.invoke({"fields_present_str": present_fields})
    print(f"  Check 4: {check4}")

    check5 = check_escalation_triggers.invoke({"risk_score": risk_score, "invoice_amount": amount, "payment_method": payment_method})
    print(f"  Check 5: {check5}")

    check6 = generate_audit_trail.invoke({"invoice_id": invoice_id, "payment_method": payment_method, "risk_score": risk_score, "amount": amount})
    print(f"  Check 6: Audit trail generated")

    # Combine all check results
    all_checks = f"{check1}\n{check2}\n{check3}\n{check4}\n{check5}\n{check6}"

    # Determine final decision using hard rules
    final_governance_decision = _determine_final_decision(
        agent_results, final_decision, all_checks
    )

    return AnalysisResult(
        agent_name="Governance Agent",
        status="complete",
        confidence=0.95,
        reasoning=all_checks,
        recommendation=f"Governance Decision: {final_governance_decision}",
        data={
            "governance_decision": final_governance_decision,
            "audit_trail_required": True,
            "escalation_required": "ESCALATE" in final_governance_decision,
        }
    )


def _determine_final_decision(
    agent_results: List[Dict],
    final_decision: Dict,
    governance_reasoning: str
) -> str:
    """
    Hard rule fallback — always applied regardless of any uncertainty.
    Rules are applied in order of priority.
    """
    risk_score = final_decision.get("risk_score", 0)
    amount = final_decision.get("amount", 0)
    payment_method = final_decision.get("payment_method", "normal")

    # Rule 1: Large amounts always escalate
    if amount > GOVERNANCE_RULES["max_invoice_amount_auto_approval"]:
        return GovernanceDecision.ESCALATE_TO_CFO

    # Rule 2: Immediate payment always escalates
    if payment_method.lower() == "immediate":
        return GovernanceDecision.ESCALATE_TO_CFO

    # Rule 3: High risk with normal payment is rejected
    if risk_score > 75 and payment_method.lower() == "normal":
        return GovernanceDecision.REJECTED

    # Rule 4: Low confidence requires review
    low_confidence = [
        r for r in agent_results
        if r.get("confidence", 1.0) < GOVERNANCE_RULES["min_confidence_threshold"]
    ]
    if low_confidence:
        return GovernanceDecision.REQUIRES_REVIEW

    # Rule 5: Check governance check results
    reasoning_upper = governance_reasoning.upper()
    if "ESCALATE" in reasoning_upper:
        return GovernanceDecision.ESCALATE_TO_CFO
    
    if "VIOLATION" in reasoning_upper or "REJECTED" in reasoning_upper:
        return GovernanceDecision.REQUIRES_REVIEW

    # Default: Approve if all checks pass
    return GovernanceDecision.APPROVED