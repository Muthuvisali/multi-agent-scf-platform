# 🏦 Multi-Agent Supply Chain Finance Platform

A production-grade 6-agent agentic AI system for autonomous supply chain finance decision-making, built with LangChain, Claude 3.5 Sonnet, and deployed on Hugging Face Spaces.

**[Live Demo](https://huggingface.co/spaces/visaliravi/multi-agent-scf-platform)** | **[LinkedIn](https://www.linkedin.com/in/muthuvisali-ravi/)** | **[Portfolio](https://muthuvisali.github.io/portfolio/index.html)**

---

## 🎯 Overview

This system processes supply chain finance decisions through a pipeline of 6 autonomous agents, each with specialized reasoning capabilities. A critical governance validation layer ensures all decisions comply with treasury policy, enforce confidence thresholds, and escalate high-risk decisions automatically.

**Based on:** JPMorgan/Honeywell Supply Chain Finance case study ($900M+ procurement, 260+ suppliers, 7+ currencies)

---

## 🏗️ System Architecture

### **6-Agent Pipeline**

```
Invoice Input
    ↓
[Agent 1] Invoice Analysis Agent
    ├─ Validates invoice against PO
    ├─ Detects anomalies (price variance, qty mismatch)
    └─ Confidence: 90%
    ↓
[Agent 2] Supplier Risk Agent
    ├─ Analyzes payment history (early/late payment patterns)
    ├─ Checks delivery performance (on-time %)
    ├─ Assesses financial health (credit score)
    └─ Risk Score: 0-100 | Confidence: 85%
    ↓
[Agent 3] Working Capital Optimizer
    ├─ Calculates cash freed under different payment terms
    ├─ Estimates supplier cash flow impact
    └─ WC Impact: $ amount | Confidence: 88%
    ↓
[Agent 4] Financing Recommender
    ├─ Combines risk + cash need + SCF rates
    ├─ Decides: Normal / SCF / Immediate payment
    └─ Confidence: 82%
    ↓
[Agent 5] Executive Summary
    ├─ Aggregates metrics across portfolio
    ├─ Generates CFO-ready insights
    └─ Confidence: 85%
    ↓
[Agent 6] 🔐 GOVERNANCE AGENT (Critical Validation)
    ├─ ✓ Confidence threshold validation (all agents >80%?)
    ├─ ✓ Policy compliance check (risk/payment alignment)
    ├─ ✓ Contradiction detection (logical conflicts?)
    ├─ ✓ Data completeness validation (required fields?)
    ├─ ✓ Escalation triggers (CFO review needed?)
    └─ Decision: APPROVED / REQUIRES_REVIEW / REJECTED / ESCALATE_TO_CFO
    ↓
Final Treasury Decision
```

---

## ✨ Key Features

### **1. Multi-Agent Autonomy**

- Each agent reasons independently using Claude 3.5 Sonnet
- Tool-calling patterns (ReAct) for structured decision-making
- Confidence scoring on every output
- Runs in parallel where possible

### **2. Governance & Policy Layer**

- **Confidence Enforcement:** All agents must exceed 80% confidence
- **Policy Compliance:** Risk scores vs. payment methods must align
  - Normal: risk ≤ 40
  - SCF: 41-75
  - Immediate: >75
- **Automatic Escalation:** Risk >75 or amount >$5M → CFO review
- **Audit Trail:** Every decision documented with reasoning

### **3. Enterprise-Ready**

- Handles multiple currencies (USD, CNY, EUR, SGD, INR)
- Scales to $900M+ procurement volumes
- Supplier diversity (strategic, important, transactional tiers)
- Compliant with treasury policies

### **4. Beautiful UI**

- Gradio dashboard (responsive, mobile-friendly)
- Color-coded risk visualization
- Real-time agent execution feedback
- Professional HTML output formatting

---

## 🚀 Live Demo

**[View Live Demo](https://huggingface.co/spaces/visaliravi/multi-agent-scf-platform)**

### Test Cases Built-In

| Supplier                | Amount | Risk Level        | Expected Decision  |
| ----------------------- | ------ | ----------------- | ------------------ |
| ElectroCore Systems     | $2.5M  | 4/100 (LOW)       | ✅ APPROVED        |
| Precision Materials Inc | $1.8M  | 45/100 (MEDIUM)   | ✅ APPROVED        |
| LogisticsPro Global     | $12M   | 87/100 (CRITICAL) | ⚠️ ESCALATE_TO_CFO |

---

## 🛠️ Tech Stack

| Component           | Technology                        |
| ------------------- | --------------------------------- |
| **LLM**             | Claude 3.5 Sonnet (Anthropic API) |
| **Orchestration**   | LangChain (0.1.14)                |
| **Agentic Pattern** | ReAct (reasoning + tool-calling)  |
| **UI**              | Gradio (4.36.0)                   |
| **Deployment**      | Hugging Face Spaces               |
| **Language**        | Python 3.13                       |
| **Container**       | Docker (HF default)               |

---

## 📊 What You Can Do

### Process an Invoice

1. Select supplier (ElectroCore, Precision Materials, LogisticsPro)
2. Enter invoice amount ($100K-$50M)
3. Choose currency (5 options)
4. Enter PO number
5. Click "Process Through All 6 Agents"
6. See beautiful results in 5-10 seconds

### Understand the Decision

- **Risk Score** (0-100): Payment history, delivery, financial health
- **Payment Method**: NORMAL (60 days) / SCF (45 days) / IMMEDIATE (1 day)
- **Working Capital**: How much cash is freed
- **Governance**: Why the decision was made + policy alignment

### Learn Agentic AI

- See how autonomous agents reason independently
- Understand governance in production systems
- Learn how to validate AI decisions
- Study confidence scoring patterns

---

## 📁 Project Structure

```
multi-agent-scf-platform/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── .env.example                       # API key template
├── .gitignore                         # Git ignore rules
│
├── gradio_app_minimal.py              # Main Gradio app (production)
├── gradio_app_fixed.py                # Full-featured version (local)
│
├── agents/
│   ├── __init__.py
│   ├── data_models.py                 # Invoice, AnalysisResult classes
│   ├── agent_invoice_analyzer.py      # Agent 1
│   ├── agent_supplier_risk.py         # Agent 2
│   ├── agent_wc_optimizer.py          # Agent 3
│   ├── agent_financing_recommender.py # Agent 4
│   ├── agent_executive_summary.py     # Agent 5
│   └── agent_governance_langgraph.py  # Agent 6 (Governance)
│
├── tests/
│   ├── test_all_agents.py             # Integration tests
│   └── test_scenarios.py              # 3 test cases
│
├── docs/
│   ├── ARCHITECTURE.md                # Detailed architecture
│   ├── GOVERNANCE.md                  # Governance layer deep-dive
│   ├── INTERVIEW.md                   # Interview talking points
│   └── DEPLOYMENT.md                  # HF Spaces deployment guide
│
└── screenshots/
    ├── demo_low_risk.png
    ├── demo_medium_risk.png
    └── demo_high_risk.png
```

---

## 🚀 Quick Start

### Local Testing (Recommended First)

```bash
# 1. Clone the repo
git clone https://github.com/Muthuvisali/multi-agent-scf-platform
cd multi-agent-scf-platform

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env

# 5. Run locally
python gradio_app_fixed.py

# 6. Open browser
# Go to http://127.0.0.1:7860
```

### Deploy to Hugging Face Spaces

```bash
# 1. Create Space at https://huggingface.co/spaces
# Name: multi-agent-scf-platform
# SDK: Gradio

# 2. Upload files
# - gradio_app_minimal.py (rename to gradio_app.py)
# - requirements.txt
# - .env (or set ANTHROPIC_API_KEY in Space Secrets)

# 3. Wait for build (2-3 minutes)

# 4. Space will show "Running" when ready

# Your live URL:
# https://huggingface.co/spaces/visaliravi/multi-agent-scf-platform
```

---

## 📋 Requirements

- Python 3.13+
- Anthropic API key (free tier OK for testing)
- 100MB disk space
- Internet connection (for Claude API)

---

## 🔑 Environment Variables

```bash
# .env file
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

Get your API key at [console.anthropic.com](https://console.anthropic.com)

---

## 📞 Contact & Support

- **GitHub:** [github.com/Muthuvisali/multi-agent-scf-platform](https://github.com/Muthuvisali/multi-agent-scf-platform)
- **LinkedIn:** [linkedin.com/in/muthuvisali-ravi](https://www.linkedin.com/in/muthuvisali-ravi/)
- **Email:** visaliravi4@gmail.com
- **Live Demo:** [Hugging Face Spaces](https://huggingface.co/spaces/visaliravi/multi-agent-scf-platform)

---

## 🙏 Acknowledgments

- Based on JPMorgan/Honeywell Supply Chain Finance case study
- Inspired by enterprise AI patterns
- Built with Claude 3.5 Sonnet (Anthropic)
- Deployed on Hugging Face Spaces

---

**Happy coding! 🚀**

---

_Last updated: June 2026_
_Version: 1.0.0 - Production Ready_
