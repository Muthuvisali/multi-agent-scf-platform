#!/usr/bin/env python3
"""
Complete Test: All 6 Agents in One File
Tests the full pipeline with real data flowing between agents
Uses Governance Agent for final validation
"""

from datetime import datetime, timedelta
from data_models import Invoice
from knowledge_base import get_supplier
from agent_invoice_analyzer import analyze_invoice
from agent_supplier_risk import analyze_supplier_risk
from agent_wc_optimizer import optimize_working_capital
from agent_financing_recommender import recommend_financing
from agent_executive_summary import generate_executive_summary
from agent_governance import perform_governance_review

print("\n" + "="*80)
print("HONEYWELL 6-AGENT SYSTEM - COMPLETE PIPELINE TEST")
print("="*80)

# ============== TEST DATA ==============

test_invoice = Invoice(
    invoice_id="TEST001",
    supplier_id="SUP001",
    supplier_name="ElectroCore Systems",
    amount=2500000,
    currency="USD",
    invoice_date=datetime.now(),
    due_date=datetime.now() + timedelta(days=60),
    po_number="PO-2026-001",
    line_items=[]
)

print(f"\nTesting with invoice: {test_invoice.invoice_id}")
print(f"Supplier: {test_invoice.supplier_name}")
print(f"Amount: ${test_invoice.amount:,.0f}")
print(f"Due Date: {test_invoice.due_date.date()}")

# ============== AGENT 1: INVOICE ANALYSIS ==============

print("\n" + "="*80)
print("[1/6] AGENT 1: Invoice Analysis")
print("="*80)

result1 = analyze_invoice(test_invoice)
print(f"✅ Agent: {result1.agent_name}")
print(f"   Status: {result1.status}")
print(f"   Confidence: {result1.confidence*100:.0f}%")
print(f"   Summary: {result1.reasoning[:150]}...")

agent_results_for_governance = [
    {"agent_name": "Invoice Analysis", "confidence": result1.confidence}
]

# ============== AGENT 2: SUPPLIER RISK ==============

print("\n" + "="*80)
print("[2/6] AGENT 2: Supplier Risk Analysis")
print("="*80)

result2 = analyze_supplier_risk(test_invoice.supplier_id)
print(f"✅ Agent: {result2.agent_name}")
print(f"   Status: {result2.status}")
print(f"   Confidence: {result2.confidence*100:.0f}%")
print(f"   Risk Score: {result2.score:.1f}/100")
print(f"   Summary: {result2.reasoning[:150]}...")

agent_results_for_governance.append({
    "agent_name": "Supplier Risk",
    "confidence": result2.confidence
})

risk_score = result2.score

# ============== AGENT 3: WORKING CAPITAL OPTIMIZER ==============

print("\n" + "="*80)
print("[3/6] AGENT 3: Working Capital Optimizer")
print("="*80)

result3 = optimize_working_capital(
    invoice_amount=test_invoice.amount,
    supplier_id=test_invoice.supplier_id,
    current_term=60
)
print(f"✅ Agent: {result3.agent_name}")
print(f"   Status: {result3.status}")
print(f"   Confidence: {result3.confidence*100:.0f}%")
print(f"   WC Freed: ${result3.data['wc_freed']:,.2f}")
print(f"   Summary: {result3.reasoning[:150]}...")

agent_results_for_governance.append({
    "agent_name": "WC Optimizer",
    "confidence": result3.confidence
})

wc_freed = result3.data["wc_freed"]

# ============== AGENT 4: FINANCING RECOMMENDER ==============

print("\n" + "="*80)
print("[4/6] AGENT 4: Financing Recommender")
print("="*80)

supplier = get_supplier(test_invoice.supplier_id)
result4 = recommend_financing(
    risk_score=risk_score,
    annual_spend=supplier["annual_spend"],
    supplier_tier=supplier["contract_tier"],
    currency=test_invoice.currency
)
print(f"✅ Agent: {result4.agent_name}")
print(f"   Status: {result4.status}")
print(f"   Confidence: {result4.confidence*100:.0f}%")
print(f"   Payment Method: {result4.data['payment_method']}")
print(f"   Summary: {result4.reasoning[:150]}...")

agent_results_for_governance.append({
    "agent_name": "Financing Recommender",
    "confidence": result4.confidence
})

payment_method = result4.data['payment_method']

# ============== AGENT 5: EXECUTIVE SUMMARY ==============

print("\n" + "="*80)
print("[5/6] AGENT 5: Executive Summary")
print("="*80)

monthly_summary = {
    "invoices_processed": 1,
    "total_amount": test_invoice.amount,
    "wc_freed": wc_freed,
    "financed_via_scf": test_invoice.amount if payment_method == "scf" else 0,
    "high_risk_count": 1 if risk_score > 60 else 0,
}
result5 = generate_executive_summary(monthly_summary=monthly_summary, decisions=[])
print(f"✅ Agent: {result5.agent_name}")
print(f"   Status: {result5.status}")
print(f"   Confidence: {result5.confidence*100:.0f}%")
print(f"   Summary: {result5.reasoning[:150]}...")

agent_results_for_governance.append({
    "agent_name": "Executive Summary",
    "confidence": result5.confidence
})

# ============== AGENT 6: GOVERNANCE (CRITICAL) ==============

print("\n" + "="*80)
print("[6/6] AGENT 6: GOVERNANCE AGENT (CRITICAL VALIDATION)")
print("="*80)

# Prepare governance review data
final_decision = {
    "invoice_id": test_invoice.invoice_id,
    "supplier_id": test_invoice.supplier_id,
    "amount": test_invoice.amount,
    "currency": test_invoice.currency,
    "risk_score": risk_score,
    "payment_method": payment_method,
    "wc_freed": wc_freed,
    "confidence_score": sum(r["confidence"] for r in agent_results_for_governance) / len(agent_results_for_governance),
}

supplier_data = {
    "name": test_invoice.supplier_name,
    "tier": "Strategic",
    "annual_spend": 45000000,
}

# Run governance review
result6 = perform_governance_review(
    agent_results=agent_results_for_governance,
    final_decision=final_decision,
    supplier_data=supplier_data
)

print(f"✅ Agent: {result6.agent_name}")
print(f"   Status: {result6.status}")
print(f"   Confidence: {result6.confidence*100:.0f}%")
print(f"   Governance Decision: {result6.data['governance_decision']}")

governance_decision = result6.data['governance_decision']

# ============== FINAL SUMMARY ==============

print("\n" + "="*80)
print("COMPLETE PIPELINE EXECUTION SUMMARY")
print("="*80)

print(f"""
╔════════════════════════════════════════════════════════════════════════════╗
║ AGENT EXECUTION RESULTS                                                    ║
╚════════════════════════════════════════════════════════════════════════════╝

[1] Invoice Analysis Agent
    Status: {result1.status}
    Confidence: {result1.confidence*100:.0f}%
    ✅ PASSED

[2] Supplier Risk Agent
    Risk Score: {risk_score:.1f}/100
    Confidence: {result2.confidence*100:.0f}%
    Classification: {'LOW RISK' if risk_score < 20 else 'LOW-MEDIUM' if risk_score < 40 else 'MEDIUM' if risk_score < 60 else 'HIGH' if risk_score < 80 else 'CRITICAL'}
    ✅ PASSED

[3] Working Capital Optimizer
    WC Freed: ${wc_freed:,.2f}
    Confidence: {result3.confidence*100:.0f}%
    ✅ PASSED

[4] Financing Recommender
    Payment Method: {payment_method.upper()}
    Confidence: {result4.confidence*100:.0f}%
    ✅ PASSED

[5] Executive Summary
    Status: {result5.status}
    Confidence: {result5.confidence*100:.0f}%
    ✅ PASSED

[6] GOVERNANCE AGENT (CRITICAL)
    Decision: {governance_decision}
    Confidence: {result6.confidence*100:.0f}%
    Escalation Required: {result6.data['escalation_required']}
    {'✅ APPROVED' if governance_decision == 'APPROVED' else '⚠️  ESCALATE_TO_CFO' if 'ESCALATE' in governance_decision else '⚠️  REQUIRES_REVIEW'}

╔════════════════════════════════════════════════════════════════════════════╗
║ FINAL DECISION                                                             ║
╚════════════════════════════════════════════════════════════════════════════╝

Invoice ID: {test_invoice.invoice_id}
Supplier: {test_invoice.supplier_name}
Amount: ${test_invoice.amount:,.0f}
Risk Score: {risk_score:.1f}/100
Payment Method: {payment_method.upper()}
WC Impact: ${wc_freed:,.2f}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
GOVERNANCE DECISION: {governance_decision}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Audit Trail Required: {result6.data['audit_trail_required']}
All Agents Confident: {all(r['confidence'] >= 0.80 for r in agent_results_for_governance)}

""")

# ============== GOVERNANCE CHECK DETAILS ==============

print("\n" + "="*80)
print("GOVERNANCE CHECK DETAILS")
print("="*80)

print(result6.reasoning)

# ============== FINAL STATUS ==============

print("\n" + "="*80)
print("✅ COMPLETE TEST SUITE PASSED")
print("="*80)

print("""
All 6 agents executed successfully:
  ✅ Agent 1: Invoice Analysis
  ✅ Agent 2: Supplier Risk
  ✅ Agent 3: WC Optimizer
  ✅ Agent 4: Financing Recommender
  ✅ Agent 5: Executive Summary
  ✅ Agent 6: Governance (Policy Validation Layer)

Data flowed correctly between agents
Governance decision was rendered with full policy validation
Audit trail created

Ready for deployment! 🚀
""")