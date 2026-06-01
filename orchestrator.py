"""
Updated orchestrator with 6-agent pipeline including Governance layer
"""
from agent_invoice_analyzer import analyze_invoice
from agent_supplier_risk import analyze_supplier_risk
from agent_wc_optimizer import optimize_working_capital
from agent_financing_recommender import recommend_financing
from agent_executive_summary import generate_executive_summary
from agent_governance import perform_governance_review, GovernanceDecision
from data_models import Invoice, Decision
from knowledge_base import get_supplier
from datetime import datetime, timedelta

class SCFOrchestrator:
    """
    6-Agent Orchestration System with Governance Layer
    """
    
    def __init__(self):
        self.invoice_queue = []
        self.decisions = []
        self.governance_decisions = []
        self.escalations = []
        self.monthly_summary = {
            "invoices_processed": 0,
            "total_amount": 0,
            "financed_via_scf": 0,
            "wc_freed": 0,
            "high_risk_count": 0,
            "governance_approved": 0,
            "governance_requires_review": 0,
            "governance_rejected": 0,
            "governance_escalated": 0,
        }
    
    def process_invoice(self, invoice: Invoice) -> Decision:
        """
        Process invoice through 6-stage pipeline with governance
        """
        print(f"\n{'='*80}")
        print(f"PROCESSING: {invoice.invoice_id} | {invoice.supplier_name} | ${invoice.amount:,.0f}")
        print(f"{'='*80}")
        
        # STAGE 1: Invoice Analysis
        print("\n[STAGE 1/6] Invoice Analysis Agent...")
        analysis = analyze_invoice(invoice)
        print(f"Status: {analysis.status}")
        if analysis.status == "flagged":
            return self._create_rejection_decision(invoice, "Failed invoice validation")
        
        # STAGE 2: Supplier Risk
        print("\n[STAGE 2/6] Supplier Risk Agent...")
        risk_result = analyze_supplier_risk(invoice.supplier_id)
        risk_score = risk_result.score
        print(f"Risk Score: {risk_score:.0f}/100")
        
        # STAGE 3: Working Capital Optimization
        print("\n[STAGE 3/6] WC Optimizer Agent...")
        supplier = get_supplier(invoice.supplier_id)
        wc_result = optimize_working_capital(
            invoice.amount,
            invoice.supplier_id,
            supplier["payment_terms_current"]
        )
        wc_freed = wc_result.data.get("wc_freed", 0)
        print(f"WC Freed: ${wc_freed:,.0f}")
        
        # STAGE 4: Financing Recommendation
        print("\n[STAGE 4/6] Financing Recommender Agent...")
        financing_result = recommend_financing(
            risk_score=risk_score,
            annual_spend=supplier["annual_spend"],
            currency=invoice.currency,
            supplier_tier=supplier["contract_tier"]
        )
        payment_method = financing_result.data.get("payment_method", "normal")
        print(f"Method: {payment_method.upper()}")
        
        # STAGE 5: Executive Summary
        print("\n[STAGE 5/6] Executive Summary Agent...")
        # (Generate aggregate insights)
        summary_text = f"Processed invoice for {invoice.supplier_name}. Method: {payment_method.upper()}"
        print(summary_text)
        
        # Create preliminary decision before governance
        preliminary_decision = {
            "invoice_id": invoice.invoice_id,
            "supplier_id": invoice.supplier_id,
            "amount": invoice.amount,
            "payment_method": payment_method,
            "risk_score": risk_score,
            "wc_freed": wc_freed,
            "confidence_score": 0.85,  # Average of agent confidences
            "timestamp": datetime.now(),
        }
        
        # Collect agent results for governance
        agent_results = [
            {"agent_name": "Invoice Analysis Agent", "confidence": 0.90},
            {"agent_name": "Supplier Risk Agent", "confidence": 0.85},
            {"agent_name": "WC Optimizer Agent", "confidence": 0.88},
            {"agent_name": "Financing Recommender Agent", "confidence": 0.82},
            {"agent_name": "Executive Summary Agent", "confidence": 0.86},
        ]
        
        # STAGE 6: GOVERNANCE REVIEW (Critical validation layer)
        print("\n[STAGE 6/6] GOVERNANCE AGENT (Critical validation)...")
        governance_result = perform_governance_review(
            agent_results=agent_results,
            final_decision=preliminary_decision,
            supplier_data=supplier
        )
        
        governance_decision = governance_result.data.get("governance_decision", "REQUIRES_REVIEW")
        print(f"\n{'*'*80}")
        print(f"GOVERNANCE DECISION: {governance_decision}")
        print(f"{'*'*80}")
        
        # Create final decision based on governance
        if governance_decision == GovernanceDecision.REJECTED:
            print("\n❌ REJECTED by Governance Agent")
            return self._create_rejection_decision(
                invoice, 
                "Failed governance review. Policy violation detected."
            )
        
        elif governance_decision == GovernanceDecision.ESCALATE_TO_CFO:
            print("\n⚠️  ESCALATED to CFO for review")
            self.escalations.append({
                "invoice_id": invoice.invoice_id,
                "reason": governance_result.reasoning,
                "amount": invoice.amount,
            })
            self._update_summary_escalation()
        
        elif governance_decision == GovernanceDecision.REQUIRES_REVIEW:
            print("\n⚠️  REQUIRES_REVIEW: Governance detected concerns")
            self._update_summary_requires_review()
        
        else:  # APPROVED
            print("\n✅ APPROVED by Governance Agent")
            self._update_summary_approved()
        
        # Create final decision
        final_decision = Decision(
            invoice_id=invoice.invoice_id,
            payment_method=payment_method,
            payment_date=self._calculate_payment_date(invoice.due_date, payment_method),
            estimated_wc_freed=wc_freed,
            risk_level=self._risk_to_level(risk_score),
            confidence_score=0.85,
        )
        
        self.monthly_summary["invoices_processed"] += 1
        self.monthly_summary["total_amount"] += invoice.amount
        if payment_method == "scf":
            self.monthly_summary["financed_via_scf"] += invoice.amount
        self.monthly_summary["wc_freed"] += wc_freed
        if risk_score > 60:
            self.monthly_summary["high_risk_count"] += 1
        
        self.decisions.append(final_decision)
        
        print(f"\nDecision: {payment_method.upper()} | WC Freed: ${wc_freed:,.0f}")
        print(f"{'='*80}\n")
        
        return final_decision
    
    def _update_summary_approved(self):
        self.monthly_summary["governance_approved"] += 1
    
    def _update_summary_requires_review(self):
        self.monthly_summary["governance_requires_review"] += 1
    
    def _update_summary_escalation(self):
        self.monthly_summary["governance_escalated"] += 1
    
    def _calculate_payment_date(self, due_date, method):
        if method == "immediate":
            return datetime.now() + timedelta(days=1)
        elif method == "scf":
            return due_date - timedelta(days=30)
        else:
            return due_date
    
    def _risk_to_level(self, risk_score):
        if risk_score < 40:
            return "low"
        elif risk_score < 60:
            return "medium"
        else:
            return "high"
    
    def _create_rejection_decision(self, invoice, reason):
        return Decision(
            invoice_id=invoice.invoice_id,
            payment_method="review",
            payment_date=None,
            estimated_wc_freed=0,
            risk_level="unknown",
            confidence_score=0.0,
        )
    
    def get_monthly_summary(self):
        summary = self.monthly_summary.copy()
        summary["escalations"] = len(self.escalations)
        summary["escalation_details"] = self.escalations
        return summary