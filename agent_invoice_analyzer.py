"""
Agent 1: Invoice Analysis Agent
Validates invoices, detects anomalies, checks supplier enrollment
"""
import os
import numpy as np
from dotenv import load_dotenv
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from data_models import Invoice, AnalysisResult
from knowledge_base import get_supplier

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    temperature=0.7,
    max_tokens=1500
)

# ============== TOOLS ==============

@tool
def validate_invoice_against_po(invoice_id: str, po_number: str, amount: float) -> str:
    """Check if invoice matches PO (mock validation)"""
    variance = np.random.uniform(-5, 15)
    if abs(variance) > 10:
        return f"WARNING: Invoice amount ${amount} is {variance:.1f}% different from PO. Review required."
    return f"VALIDATED: Invoice matches PO within {variance:.1f}% variance."

@tool
def check_supplier_enrollment(supplier_id: str) -> str:
    """Check if supplier is in system and active"""
    supplier = get_supplier(supplier_id)
    if not supplier:
        return f"ERROR: Supplier {supplier_id} not found in system."
    return f"VERIFIED: Supplier {supplier['name']} is active and enrolled. Contract tier: {supplier['contract_tier']}"

@tool
def detect_anomalies(invoice_amount: float, supplier_id: str, historical_avg: float) -> str:
    """Detect unusual invoice amounts compared to historical average"""
    if historical_avg == 0:
        return "No historical baseline available."
    variance_pct = abs(invoice_amount - historical_avg) / historical_avg * 100
    if variance_pct > 25:
        return f"ANOMALY DETECTED: Invoice ${invoice_amount} is {variance_pct:.1f}% above average for this supplier."
    return f"NORMAL: Invoice within expected range ({variance_pct:.1f}% variance)."

# ============== AGENT ==============

tools = [validate_invoice_against_po, check_supplier_enrollment, detect_anomalies]
agent = create_react_agent(model=llm, tools=tools)

# ============== MAIN FUNCTION ==============

def analyze_invoice(invoice: Invoice) -> AnalysisResult:
    """Analyze invoice for validity and anomalies"""
    query = f"""
    Analyze this invoice:
    - Invoice ID: {invoice.invoice_id}
    - Supplier: {invoice.supplier_name} (ID: {invoice.supplier_id})
    - Amount: {invoice.currency} {invoice.amount:,.0f}
    - PO: {invoice.po_number}
    - Due Date: {invoice.due_date}

    Use the tools to:
    1. validate_invoice_against_po with invoice_id="{invoice.invoice_id}", po_number="{invoice.po_number}", amount={invoice.amount}
    2. check_supplier_enrollment with supplier_id="{invoice.supplier_id}"
    3. detect_anomalies with invoice_amount={invoice.amount}, supplier_id="{invoice.supplier_id}", historical_avg={invoice.amount * 0.9}

    Provide final answer: APPROVED or FLAGGED with full reasoning.
    """

    try:
        result = agent.invoke({"messages": [{"role": "user", "content": query}]})
        reasoning = result["messages"][-1].content
        status = "approved" if "VALIDATED" in reasoning and "VERIFIED" in reasoning else "flagged"
        confidence = 0.90 if status == "approved" else 0.60

        return AnalysisResult(
            agent_name="Invoice Analysis Agent",
            status=status,
            confidence=confidence,
            reasoning=reasoning,
            recommendation="Proceed to risk analysis" if status == "approved" else "Manual review required",
            data={
                "invoice_id": invoice.invoice_id,
                "supplier_id": invoice.supplier_id,
                "amount": invoice.amount,
            }
        )
    except Exception as e:
        return AnalysisResult(
            agent_name="Invoice Analysis Agent",
            status="flagged",
            confidence=0.0,
            reasoning=f"Error analyzing invoice: {str(e)}",
            recommendation="Manual review required",
            data={}
        )