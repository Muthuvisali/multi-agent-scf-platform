from agent_invoice_analyzer import analyze_invoice
from data_models import Invoice
from datetime import datetime, timedelta

invoice = Invoice(
    invoice_id="TEST001",
    supplier_id="SUP001",
    supplier_name="Test Supplier",
    amount=1000000,
    currency="USD",
    invoice_date=datetime.now(),
    due_date=datetime.now() + timedelta(days=60),
    po_number="TEST-PO",
    line_items=[],  
)

result = analyze_invoice(invoice)
print(f"Agent: {result.agent_name}")
print(f"Status: {result.status}")
print(f"Confidence: {result.confidence*100:.0f}%")
print(f"Reasoning: {result.reasoning}")