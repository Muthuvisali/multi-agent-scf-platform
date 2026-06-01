"""
Agent 4: Financing Recommendation Agent
Decides: Normal payment vs. SCF vs. Immediate payment
"""
import os
from dotenv import load_dotenv
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from data_models import AnalysisResult
from knowledge_base import TREASURY_POLICY, SCF_MARKET_CONDITIONS

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    temperature=0.7,
    max_tokens=1500
)

# ============== TOOLS ==============

@tool
def evaluate_payment_method_options(risk_score: float) -> str:
    """Determine available payment methods based on risk score."""
    thresholds = TREASURY_POLICY["payment_method_thresholds"]
    options = []
    if risk_score <= thresholds["normal"]["max_risk_score"]:
        options.append("NORMAL: Standard 60-day payment")
    if thresholds["scf"]["min_risk_score"] <= risk_score <= thresholds["scf"]["max_risk_score"]:
        options.append("SCF: Supply Chain Finance with early payment discount")
    if risk_score >= thresholds["immediate"]["min_risk_score"]:
        options.append("IMMEDIATE: Expedited payment (requires CFO approval)")
    if not options:
        options.append("SCF: Default recommendation")
    return "Available options:\n" + "\n".join(options)

@tool
def get_scf_financing_terms(currency: str, supplier_tier: str) -> str:
    """Get SCF financing rates for this supplier."""
    currency_key = currency.lower()
    if currency_key not in SCF_MARKET_CONDITIONS:
        currency_key = "usd"
    rate = SCF_MARKET_CONDITIONS[currency_key]["rate"]
    discount_rates = TREASURY_POLICY["scf_discount_rates"].get(supplier_tier, {})
    result = f"SCF Terms ({supplier_tier} supplier, {currency.upper()}):\n- Market rate: {rate*100:.1f}%\n"
    for term, disc in discount_rates.items():
        result += f"- {term} early payment: {disc*100:.2f}% discount\n"
    return result

@tool
def apply_policy_rules(risk_score: float, annual_spend: float, payment_method: str) -> str:
    """Apply treasury policy rules to validate decision."""
    policy = TREASURY_POLICY["payment_method_thresholds"]
    if payment_method == "normal":
        if annual_spend < policy["normal"]["min_annual_spend"]:
            return f"POLICY VIOLATION: Spend ${annual_spend:,.0f} below minimum for normal payment."
        return "Policy compliant: Normal payment approved."
    elif payment_method == "scf":
        if not (policy["scf"]["min_risk_score"] <= risk_score <= policy["scf"]["max_risk_score"]):
            return f"POLICY NOTE: Risk score {risk_score:.0f} outside ideal SCF range, but SCF still available."
        return "Policy compliant: SCF approved."
    elif payment_method == "immediate":
        if risk_score < policy["immediate"]["min_risk_score"]:
            return f"POLICY VIOLATION: Risk {risk_score:.0f} insufficient to justify immediate payment."
        return "Requires CFO approval for immediate payment."
    return "Unknown payment method."

# ============== AGENT ==============

tools = [evaluate_payment_method_options, get_scf_financing_terms, apply_policy_rules]
agent = create_react_agent(model=llm, tools=tools)

# ============== MAIN FUNCTION ==============

def recommend_financing(risk_score: float, annual_spend: float, currency: str, supplier_tier: str) -> AnalysisResult:
    """Recommend optimal payment/financing method"""
    if risk_score < 40:
        payment_method = "normal"
    elif risk_score < 75:
        payment_method = "scf"
    else:
        payment_method = "immediate"

    query = f"""
    Recommend payment method for a supplier with:
    - Risk score: {risk_score:.0f}/100
    - Annual spend: ${annual_spend:,.0f}
    - Currency: {currency}
    - Supplier tier: {supplier_tier}

    1. evaluate_payment_method_options with risk_score={risk_score}
    2. get_scf_financing_terms with currency="{currency}", supplier_tier="{supplier_tier}"
    3. apply_policy_rules with risk_score={risk_score}, annual_spend={annual_spend}, payment_method="{payment_method}"

    Provide: Recommended method (NORMAL / SCF / IMMEDIATE) with full justification.
    """

    try:
        result = agent.invoke({"messages": [{"role": "user", "content": query}]})
        reasoning = result["messages"][-1].content
        confidence = 0.82
    except Exception as e:
        reasoning = f"Recommended: {payment_method.upper()} based on risk score {risk_score:.0f}. Error: {str(e)}"
        confidence = 0.60

    return AnalysisResult(
        agent_name="Financing Recommender Agent",
        status="complete",
        confidence=confidence,
        reasoning=reasoning,
        recommendation=f"Payment method: {payment_method.upper()}",
        data={"payment_method": payment_method, "risk_score": risk_score}
    )