"""
Agent 3: Working Capital Optimizer
Calculates working capital impact of different payment term scenarios
"""
import os
from dotenv import load_dotenv
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from data_models import AnalysisResult
from knowledge_base import estimate_wc_freed, get_supplier, TREASURY_POLICY

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    temperature=0.7,
    max_tokens=1500
)

# ============== TOOLS ==============

@tool
def calculate_wc_scenarios(invoice_amount: float, current_term: int) -> str:
    """Calculate WC freed under different payment term scenarios."""
    scenarios = []
    for optimized_term in [15, 30, 45, 60]:
        if optimized_term >= current_term:
            continue
        wc_freed = estimate_wc_freed(invoice_amount, current_term, optimized_term)
        scenarios.append(f"- Pay in {optimized_term} days: ${wc_freed:,.0f} freed ({current_term - optimized_term} days reduction)")
    if not scenarios:
        return "No optimization possible: current term is already at minimum."
    return "Working Capital Scenarios:\n" + "\n".join(scenarios)

@tool
def estimate_supplier_impact(supplier_id: str, new_payment_term: int) -> str:
    """Estimate impact on supplier of changing payment terms."""
    supplier = get_supplier(supplier_id)
    if not supplier:
        return "Supplier not found."
    current_term = supplier["payment_terms_current"]
    if new_payment_term < current_term:
        reduction_days = current_term - new_payment_term
        if supplier["cash_flow_status"] == "stressed":
            return f"CAUTION: Accelerating payment by {reduction_days} days to stressed supplier. Consider SCF support."
        return f"Impact: Reducing payment period by {reduction_days} days. {supplier['name']} should absorb this."
    return f"No negative impact if extending terms (current: {current_term} days)."

@tool
def check_wc_target_progress(total_freed_this_month: float) -> str:
    """Check progress toward annual WC target."""
    annual_target = TREASURY_POLICY["wc_optimization_target"]
    monthly_rate = total_freed_this_month * 12
    pct_of_target = (monthly_rate / annual_target) * 100
    if pct_of_target > 100:
        return f"Target exceeded: {pct_of_target:.0f}% of annual target at current run rate."
    elif pct_of_target > 80:
        return f"On track: {pct_of_target:.0f}% of annual target."
    return f"Below target: {pct_of_target:.0f}% of annual target. Need more optimization."

# ============== AGENT ==============

tools = [calculate_wc_scenarios, estimate_supplier_impact, check_wc_target_progress]
agent = create_react_agent(model=llm, tools=tools)

# ============== MAIN FUNCTION ==============

def optimize_working_capital(invoice_amount: float, supplier_id: str, current_term: int) -> AnalysisResult:
    """Optimize working capital by analyzing payment term scenarios"""
    optimal_wc = estimate_wc_freed(invoice_amount, current_term, 30)

    query = f"""
    Optimize working capital for a ${invoice_amount:,.0f} invoice from supplier {supplier_id}.
    Current payment term: {current_term} days.

    1. calculate_wc_scenarios with invoice_amount={invoice_amount}, current_term={current_term}
    2. estimate_supplier_impact with supplier_id="{supplier_id}", new_payment_term=30
    3. check_wc_target_progress with total_freed_this_month={optimal_wc}

    Provide: Optimal payment term recommendation with WC freed amount.
    """

    try:
        result = agent.invoke({"messages": [{"role": "user", "content": query}]})
        reasoning = result["messages"][-1].content
        confidence = 0.88
    except Exception as e:
        reasoning = f"Optimal: Reduce to 30-day payment term. WC freed: ${optimal_wc:,.0f}. Error: {str(e)}"
        confidence = 0.60

    return AnalysisResult(
        agent_name="WC Optimizer Agent",
        status="complete",
        confidence=confidence,
        reasoning=reasoning,
        recommendation=f"Reduce payment term from {current_term} to 30 days. WC freed: ${optimal_wc:,.0f}",
        data={"current_term": current_term, "optimal_term": 30, "wc_freed": optimal_wc}
    )