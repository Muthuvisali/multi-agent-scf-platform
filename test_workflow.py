from orchestrator import SCFOrchestrator
from data_models import Invoice
from datetime import datetime, timedelta

def test_simple():
    orchestrator = SCFOrchestrator()
    
    invoice = Invoice(
        invoice_id="INV001",
        supplier_id="SUP001",
        supplier_name="ElectroCore Systems",
        amount=2500000.00,
        currency="CNY",
        invoice_date=datetime.now(),
        due_date=datetime.now() + timedelta(days=60),
        po_number="PO-001",
    )
    
    print("Processing invoice through 6-agent pipeline...")
    decision = orchestrator.process_invoice(invoice)
    print(f"\nDecision: {decision}")
    print(f"\nSummary: {orchestrator.get_monthly_summary()}")

if __name__ == "__main__":
    test_simple()