# 🚀 Auto-Project-Maker v28.0

<div align="center">

![Python](https://img.shields.io/badge/Python-3.12+-blue?logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-6.6+-green?logo=qt&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-AI%20Powered-4285F4?logo=google&logoColor=white)

**Transform Research Papers into Production-Ready Applications with Multi-Agent AI**

</div>

---

## 📖 Overview

Auto-Project-Maker is a **PyQt6 desktop application** that uses a **multi-agent AI pipeline** to automatically generate complete, runnable Streamlit applications from research papers.

---

## ✨ Features

- 📄 **Document Parsing** - PDF, TeX, TXT, Markdown support
- 🧠 **AI-Powered** - Google Gemini/Gemma-3-27B
- 🔄 **Multi-Agent Pipeline** - 5 specialized agents
- ✅ **Auto-Repair** - Automatic error fixing
- 🔬 **Sandbox Testing** - Isolated execution
- 🐙 **GitHub Integration** - One-click deploy

---

## 🏗 Architecture

```mermaid
flowchart LR
    subgraph Input
        A[📄 Research Paper]
    end

    subgraph Agents
        B[Strategist] --> C[Architect]
        C --> D[Backend]
        D --> E[Frontend]
        E --> F[QA Lead]
    end

    subgraph Output
        G[🚀 Streamlit App]
    end

    A --> B
    F --> G
```

### Agent Pipeline

| # | Agent | Output |
|---|-------|--------|
| 1 | **Strategist** | 10 project proposals |
| 2 | **Architect** | Project structure, README |
| 3 | **Backend Engineer** | engine.py, data_loader.py |
| 4 | **Frontend Designer** | app.py (Streamlit) |
| 5 | **QA Lead** | Validated & fixed code |

---

## 📦 Installation

```bash
# Clone
git clone https://github.com/Mark-Joseph-42/Auto-Project-Maker.git
cd Auto-Project-Maker

# Install
pip install -r apm-v28/requirements.txt

# Configure .env
GOOGLE_API_KEY=your_key_here
GITHUB_TOKEN=your_token_here

# Run
python apm-v28/main.py
```

---

## 🎯 Usage

1. **Upload** a research paper (PDF/TXT/TeX)
2. **Analyze** to generate project proposals
3. **Select** a proposal
4. **Build** the project
5. **Test** in sandbox or **Deploy** to GitHub

---

## 📁 Project Structure

```
apm-v28/
├── main.py              # Entry point
├── config.py            # Settings
├── agents/              # AI Agents
├── core/                # Utilities (TPM, checkpoints)
├── pipeline/            # Build pipeline
├── github/              # Git operations
└── ui/                  # PyQt6 interface
```

---

## ⚙️ Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `PRIMARY_MODEL` | `gemma-3-27b-it` | AI model |
| `TPM_LIMIT` | `15000` | Tokens per minute |
| `SANDBOX_PORT` | `8502` | Streamlit port |

---

<div align="center">

**Made with ❤️ by Mark Joseph** • *Powered by Google Gemini AI*

</div>
