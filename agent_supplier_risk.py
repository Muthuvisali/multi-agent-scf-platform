"""
Agent 2: Supplier Risk Agent
Analyzes supplier payment history, delivery performance, financial health
"""
import os
from dotenv import load_dotenv
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from data_models import AnalysisResult
from knowledge_base import get_supplier, calculate_risk_score, get_scf_recommendation

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    temperature=0.7,
    max_tokens=1500
)

# ============== TOOLS ==============

@tool
def analyze_payment_history(supplier_id: str) -> str:
    """Analyze supplier payment history. Input: supplier_id string."""
    supplier = get_supplier(supplier_id)
    if not supplier:
        return "Supplier not found."
    history = supplier["avg_payment_history"]
    if history < 0:
        return f"Strong payer: Pays {abs(history):.0f} days early on average."
    elif history == 0:
        return "On-time payer: Consistent payment behavior."
    else:
        return f"Late payer: Averages {history:.0f} days late. Consider SCF support."

@tool
def check_delivery_performance(supplier_id: str) -> str:
    """Check on-time delivery rate. Input: supplier_id string."""
    supplier = get_supplier(supplier_id)
    if not supplier:
        return "Supplier not found."
    rate = supplier["on_time_delivery_rate"]
    if rate > 0.95:
        return f"Excellent delivery: {rate*100:.1f}% on-time. Highly reliable."
    elif rate > 0.85:
        return f"Good delivery: {rate*100:.1f}% on-time. Acceptable performance."
    else:
        return f"Poor delivery: {rate*100:.1f}% on-time. Risk factor."

@tool
def assess_financial_health(supplier_id: str) -> str:
    """Check supplier financial health score. Input: supplier_id string."""
    supplier = get_supplier(supplier_id)
    if not supplier:
        return "Supplier not found."
    score = supplier["financial_health_score"]
    if score > 80:
        return f"Strong financial health: {score}/100. Low credit risk."
    elif score > 70:
        return f"Stable financial health: {score}/100. Manageable risk."
    else:
        return f"Weak financial health: {score}/100. Elevated risk. Consider SCF support."

# ============== AGENT ==============

tools = [analyze_payment_history, check_delivery_performance, assess_financial_health]
agent = create_react_agent(model=llm, tools=tools)

# ============== MAIN FUNCTION ==============

def analyze_supplier_risk(supplier_id: str) -> AnalysisResult:
    """Analyze supplier risk and recommend SCF enrollment"""
    supplier = get_supplier(supplier_id)
    if not supplier:
        return AnalysisResult(
            agent_name="Supplier Risk Agent",
            status="error",
            confidence=0.0,
            reasoning="Supplier not found",
            recommendation="Cannot proceed",
            data={}
        )

    risk_score = calculate_risk_score(supplier)
    scf_rec = get_scf_recommendation(risk_score, supplier["annual_spend"])

    query = f"""
    Analyze risk for supplier {supplier['name']} (ID: {supplier_id}).

    Use these tools with supplier_id="{supplier_id}":
    1. analyze_payment_history
    2. check_delivery_performance
    3. assess_financial_health

    Then provide a complete risk assessment and SCF recommendation.
    """

    try:
        result = agent.invoke({"messages": [{"role": "user", "content": query}]})
        reasoning = result["messages"][-1].content
        confidence = 0.85
    except Exception as e:
        reasoning = f"Risk Score: {risk_score:.0f}/100. {scf_rec['recommendation']}. Error: {str(e)}"
        confidence = 0.60

    return AnalysisResult(
        agent_name="Supplier Risk Agent",
        status="complete",
        score=risk_score,
        confidence=confidence,
        reasoning=reasoning,
        recommendation=f"SCF Priority: {scf_rec['priority']}. {scf_rec['recommendation']}",
        data={
            "supplier_id": supplier_id,
            "risk_score": risk_score,
            "scf_eligible": scf_rec["eligible"],
        }
    )