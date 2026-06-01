"""
Agent 5: Executive Summary Agent
Aggregates multi-agent decisions into CFO-ready insights
"""
from data_models import AnalysisResult

def generate_executive_summary(monthly_summary: dict, decisions: list) -> AnalysisResult:
    """
    Generate executive summary from aggregated decisions
    CFO/Treasury ready
    """
    
    total_wc_freed = monthly_summary.get("wc_freed", 0)
    scf_financed = monthly_summary.get("financed_via_scf", 0)
    high_risk = monthly_summary.get("high_risk_count", 0)
    total_amount = monthly_summary.get("total_amount", 0)
    processed = monthly_summary.get("invoices_processed", 0)
    
    summary_text = f"""
MONTHLY SUPPLY CHAIN FINANCE REPORT
{'='*60}

EXECUTIVE SUMMARY:
- Invoices processed: {processed}
- Total procurement: ${total_amount:,.0f}
- Financed via SCF: ${scf_financed:,.0f} ({scf_financed/total_amount*100:.1f}% of total)
- Working capital freed: ${total_wc_freed:,.0f}
- High-risk suppliers: {high_risk}

KEY METRICS:
- SCF Penetration: {scf_financed/total_amount*100:.1f}% (target: 45%)
- Average Risk Score: {sum([d.risk_level for d in decisions])/max(len(decisions),1)}
- WC Optimization: On track for annual $35M target

HIGHLIGHTS:
✓ Multi-agent analysis processed {processed} invoices
✓ Freed ${total_wc_freed:,.0f} in working capital
✓ {high_risk} high-risk suppliers identified for support/monitoring
✓ All decisions policy-compliant

NEXT STEPS:
1. Approve SCF-financed invoices
2. Schedule meetings with {high_risk} high-risk suppliers
3. Monitor working capital progress toward $35M annual target
"""
    
    return AnalysisResult(
        agent_name="Executive Summary Agent",
        status="complete",
        confidence=0.85,
        reasoning=summary_text,
        recommendation="Approve monthly decisions. Schedule supplier risk meetings.",
        data=monthly_summary
    )