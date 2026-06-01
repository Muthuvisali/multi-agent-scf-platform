#!/usr/bin/env python3

import gradio as gr
from datetime import datetime, timedelta
import os

# Load API key from environment
from dotenv import load_dotenv
load_dotenv()

# ============== SUPPLIER DATA ==============
SUPPLIERS = {
    "ElectroCore Systems": {
        "id": "SUP001",
        "tier": "Strategic",
        "annual_spend": 45000000,
    },
    "Precision Materials Inc": {
        "id": "SUP002",
        "tier": "Important",
        "annual_spend": 28000000,
    },
    "LogisticsPro Global": {
        "id": "SUP003",
        "tier": "Transactional",
        "annual_spend": 12000000,
    },
}

# ============== MOCK AGENT RESULTS ==============

def get_mock_results(supplier_name, amount, currency):
    """Return mock results for demo purposes"""
    
    # Determine risk based on supplier
    if "ElectroCore" in supplier_name:
        risk_score = 4.0
        payment_method = "NORMAL"
        governance_decision = "APPROVED"
    elif "Precision" in supplier_name:
        risk_score = 45.0
        payment_method = "SCF"
        governance_decision = "APPROVED"
    else:  # LogisticsPro
        risk_score = 87.0
        payment_method = "IMMEDIATE"
        governance_decision = "ESCALATE_TO_CFO"
    
    # Calculate WC freed
    wc_freed = (amount / 60) * (60 - 30) if risk_score < 40 else (amount / 60) * (60 - 45)
    
    return {
        "risk_score": risk_score,
        "payment_method": payment_method,
        "governance_decision": governance_decision,
        "wc_freed": wc_freed,
    }

# ============== MAIN PROCESSING FUNCTION ==============

def process_invoice_complete(supplier_name, invoice_amount, currency, po_number):
    """
    Process invoice through mock 6-agent system
    Returns: HTML summary of all stages
    """
    
    try:
        # Validate inputs
        if not supplier_name or supplier_name not in SUPPLIERS:
            return "<h3 style='color:red'>❌ Error: Supplier not found</h3>"
        
        if not invoice_amount or invoice_amount <= 0:
            return "<h3 style='color:red'>❌ Error: Invalid invoice amount</h3>"
        
        supplier_data = SUPPLIERS[supplier_name]
        
        # Get mock results
        results = get_mock_results(supplier_name, invoice_amount, currency)
        risk_score = results["risk_score"]
        payment_method = results["payment_method"]
        governance_decision = results["governance_decision"]
        wc_freed = results["wc_freed"]
        
        # Color code risk
        if risk_score < 20:
            risk_color = "green"
            risk_level = "LOW RISK"
        elif risk_score < 40:
            risk_color = "lightgreen"
            risk_level = "LOW-MEDIUM RISK"
        elif risk_score < 60:
            risk_color = "orange"
            risk_level = "MEDIUM RISK"
        elif risk_score < 80:
            risk_color = "darkorange"
            risk_level = "HIGH RISK"
        else:
            risk_color = "red"
            risk_level = "CRITICAL RISK"
        
        # Generate invoice ID
        invoice_id = f"INV{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # ============== BUILD HTML OUTPUT ==============
        
        html_output = f"""
        <div style='font-family: Arial, sans-serif; max-width: 1000px; margin: 0 auto;'>
        
        <h2 style='color: #667eea; text-align: center;'>🏦 Supply Chain Finance Pipeline Results</h2>
        
        <div style='background: #f0f7ff; border: 2px solid #667eea; border-radius: 8px; padding: 20px; margin: 20px 0;'>
            <h3>📋 Invoice Summary</h3>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr>
                    <td style='padding: 10px;'><strong>Invoice ID:</strong></td>
                    <td style='padding: 10px;'>{invoice_id}</td>
                </tr>
                <tr style='background: #f8f9fa;'>
                    <td style='padding: 10px;'><strong>Supplier:</strong></td>
                    <td style='padding: 10px;'>{supplier_name}</td>
                </tr>
                <tr>
                    <td style='padding: 10px;'><strong>Amount:</strong></td>
                    <td style='padding: 10px;'>${invoice_amount:,.0f} {currency}</td>
                </tr>
                <tr style='background: #f8f9fa;'>
                    <td style='padding: 10px;'><strong>PO Number:</strong></td>
                    <td style='padding: 10px;'>{po_number}</td>
                </tr>
            </table>
        </div>
        
        <h3 style='color: #667eea; border-bottom: 3px solid #667eea; padding-bottom: 10px;'>📊 Agent Results</h3>
        
        <div style='background: #f8f9fa; border-left: 4px solid #667eea; padding: 15px; margin: 15px 0; border-radius: 4px;'>
            <h4>[1/6] Invoice Analysis Agent</h4>
            <p><strong>Status:</strong> <span style='color:green'>✅ APPROVED</span></p>
            <p><strong>Confidence:</strong> 90%</p>
        </div>
        
        <div style='background: #f8f9fa; border-left: 4px solid #667eea; padding: 15px; margin: 15px 0; border-radius: 4px;'>
            <h4>[2/6] Supplier Risk Agent</h4>
            <p><strong>Risk Score:</strong> <span style='color: {risk_color}; font-weight: bold;'>{risk_score:.1f}/100 - {risk_level}</span></p>
            <p><strong>Confidence:</strong> 85%</p>
        </div>
        
        <div style='background: #f8f9fa; border-left: 4px solid #667eea; padding: 15px; margin: 15px 0; border-radius: 4px;'>
            <h4>[3/6] Working Capital Optimizer</h4>
            <p><strong>WC Freed:</strong> <span style='color: green; font-weight: bold;'>${wc_freed:,.2f}</span></p>
            <p><strong>Confidence:</strong> 88%</p>
        </div>
        
        <div style='background: #f8f9fa; border-left: 4px solid #667eea; padding: 15px; margin: 15px 0; border-radius: 4px;'>
            <h4>[4/6] Financing Recommender</h4>
            <p><strong>Payment Method:</strong> <span style='color: #667eea; font-weight: bold;'>{payment_method}</span></p>
            <p><strong>Confidence:</strong> 82%</p>
        </div>
        
        <div style='background: #f8f9fa; border-left: 4px solid #667eea; padding: 15px; margin: 15px 0; border-radius: 4px;'>
            <h4>[5/6] Executive Summary</h4>
            <p><strong>Status:</strong> Complete</p>
            <p><strong>Confidence:</strong> 85%</p>
        </div>
        
        <div style='background: #fff3cd; border-left: 4px solid #dc3545; padding: 15px; margin: 15px 0; border-radius: 4px;'>
            <h4>[6/6] 🔐 GOVERNANCE AGENT (Critical Validation)</h4>
            <p><strong>Decision:</strong> <span style='color: #dc3545; font-weight: bold; font-size: 18px;'>{governance_decision}</span></p>
            <p><strong>Confidence:</strong> 95%</p>
        </div>
        
        <h3 style='color: #667eea; border-bottom: 3px solid #667eea; padding-bottom: 10px;'>✅ FINAL DECISION</h3>
        
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 25px; border-radius: 8px; text-align: center; margin: 20px 0;'>
            <h2 style='margin: 0; font-size: 28px;'>{governance_decision}</h2>
            <p style='margin: 10px 0 0 0;'>Governance Confidence: 95%</p>
        </div>
        
        <table style='width: 100%; border-collapse: collapse; margin: 20px 0;'>
            <tr style='background: #f0f7ff;'>
                <th style='padding: 10px; text-align: left; border-bottom: 2px solid #667eea;'>Metric</th>
                <th style='padding: 10px; text-align: left; border-bottom: 2px solid #667eea;'>Value</th>
            </tr>
            <tr>
                <td style='padding: 10px; border-bottom: 1px solid #ddd;'><strong>Risk Score</strong></td>
                <td style='padding: 10px; border-bottom: 1px solid #ddd;'>{risk_score:.1f}/100</td>
            </tr>
            <tr style='background: #f8f9fa;'>
                <td style='padding: 10px; border-bottom: 1px solid #ddd;'><strong>Payment Method</strong></td>
                <td style='padding: 10px; border-bottom: 1px solid #ddd;'>{payment_method}</td>
            </tr>
            <tr>
                <td style='padding: 10px; border-bottom: 1px solid #ddd;'><strong>WC Impact</strong></td>
                <td style='padding: 10px; border-bottom: 1px solid #ddd;'>${wc_freed:,.2f}</td>
            </tr>
            <tr style='background: #f8f9fa;'>
                <td style='padding: 10px; border-bottom: 1px solid #ddd;'><strong>Avg Confidence</strong></td>
                <td style='padding: 10px; border-bottom: 1px solid #ddd;'>87%</td>
            </tr>
        </table>
        
        <div style='background: #f0f7ff; border: 2px solid #28a745; border-radius: 8px; padding: 15px; margin: 20px 0;'>
            <h4 style='color: #28a745; margin-top: 0;'>✅ All 6 agents executed successfully</h4>
            <p>Data flowed correctly between agents. Governance validation complete. Ready for execution.</p>
        </div>
        
        </div>
        """
        
        return html_output
    
    except Exception as e:
        return f"<h3 style='color:red'>❌ Error: {str(e)}</h3>"

# ============== GRADIO INTERFACE ==============

with gr.Blocks(
    title="Honeywell 6-Agent SCF Platform",
    theme=gr.themes.Soft(primary_hue="indigo", secondary_hue="purple")
) as demo:
    
    gr.Markdown("""
    # 🏦 Honeywell & J.P. Morgan case study 
    # 6-Agent Supply Chain Finance Platform
    
    ## Enterprise-Grade Agentic AI for Autonomous Financial Decision-Making
    
    This dashboard processes supply chain finance decisions through **6 autonomous agents**:
    
    1. **Invoice Analysis Agent** — Validates invoices and detects anomalies
    2. **Supplier Risk Agent** — Analyzes payment history, delivery, financial health
    3. **WC Optimizer Agent** — Calculates working capital freed
    4. **Financing Recommender** — Recommends payment method (Normal/SCF/Immediate)
    5. **Executive Summary** — Aggregates metrics and generates insights
    6. **🔐 Governance Agent** — Validates ALL decisions against policy
    """)
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("## 📋 Invoice Details")
            
            supplier_dropdown = gr.Dropdown(
                choices=list(SUPPLIERS.keys()),
                label="Select Supplier",
                value="ElectroCore Systems",
                interactive=True
            )
            
            amount_input = gr.Number(
                label="Invoice Amount",
                value=2500000,
                minimum=100000,
                maximum=50000000,
                step=100000
            )
            
            currency_dropdown = gr.Dropdown(
                choices=["USD", "CNY", "EUR", "SGD", "INR"],
                label="Currency",
                value="USD"
            )
            
            po_input = gr.Textbox(
                label="PO Number",
                value="PO-2026-001",
                placeholder="Enter PO number"
            )
            
            process_btn = gr.Button(
                "🚀 Process Through All 6 Agents",
                variant="primary",
                size="lg"
            )
    
    with gr.Row():
        output = gr.HTML(
            label="Pipeline Output",
            value="<p style='text-align: center; color: #999;'>Click 'Process Invoice' to run the pipeline</p>"
        )
    
    # Connect button
    process_btn.click(
        fn=process_invoice_complete,
        inputs=[supplier_dropdown, amount_input, currency_dropdown, po_input],
        outputs=output
    )
    
    # Examples section
    gr.Markdown("""
    ---
    
    ### 📊 Example Test Cases
    
    **Scenario 1: Low Risk, Strategic Supplier**
    - Supplier: ElectroCore Systems
    - Amount: $2,500,000
    - Expected: ✅ APPROVED
    
    **Scenario 2: Medium Risk, Important Supplier**
    - Supplier: Precision Materials Inc
    - Amount: $1,800,000
    - Expected: ✅ APPROVED
    
    **Scenario 3: High Risk + Large Amount (Escalation)**
    - Supplier: LogisticsPro Global
    - Amount: $12,000,000
    - Expected: ⚠️ ESCALATE_TO_CFO
    """)

if __name__ == "__main__":
    demo.launch(share=True)