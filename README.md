# 🚀 Auto-Project-Maker v28.0

<div align="center">

![Python](https://img.shields.io/badge/Python-3.12+-blue?logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-6.6+-green?logo=qt&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-AI%20Powered-4285F4?logo=google&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow)

**Transform Research Papers into Production-Ready Applications with Multi-Agent AI**

[Features](#-features) • [Architecture](#-architecture) • [Installation](#-installation) • [Usage](#-usage) • [Configuration](#-configuration)

</div>

---

## 📖 Overview

Auto-Project-Maker (APM) is a **PyQt6 desktop application** that leverages a sophisticated **multi-agent AI pipeline** to automatically generate complete, runnable software applications from research papers. Simply upload a PDF, and watch as specialized AI agents collaborate to produce a fully functional Streamlit application.

### What Makes APM Unique?

- **Research-to-Code Pipeline**: Upload any research paper (PDF, TeX, TXT) and get a working application
- **Multi-Agent Architecture**: 5 specialized AI agents work in sequence, each handling a specific phase
- **Self-Healing Code**: Automatic validation and repair of generated code
- **Sandbox Execution**: Test generated projects in isolated environments before deployment
- **One-Click GitHub Deploy**: Push your generated project directly to GitHub

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **Document Parsing** | Supports PDF, TeX, TXT, and Markdown research papers |
| 🧠 **AI-Powered Analysis** | Uses Google Gemini/Gemma-3-27B for intelligent code generation |
| 🔄 **Multi-Agent Pipeline** | 5 specialized agents: Strategist, Architect, Backend, Frontend, QA |
| ✅ **Auto-Repair** | Automatically detects and fixes import/syntax errors |
| 🔬 **Sandbox Testing** | Run generated projects in isolated virtual environments |
| 🐙 **GitHub Integration** | Create repositories and deploy with one click |
| 💾 **Checkpointing** | Resume interrupted sessions with automatic state persistence |
| ⚡ **TPM Management** | Intelligent rate limiting to avoid API quota issues |

---

## 🏗 Architecture

```mermaid
flowchart LR
    A[📄 Research Paper] --> B[Strategist]
    B --> C[Architect]
    C --> D[Backend]
    D --> E[Frontend]
    E --> F[QA Lead]
    F --> G[🚀 Streamlit App]
```

### Agent Responsibilities

| Agent | Phase | Responsibility |
|-------|-------|----------------|
| **Strategist** | 1 | Analyzes research paper, generates 10 project proposals with user stories |
| **Architect** | 2.1 | Creates project structure, `requirements.txt`, `README.md`, entry points |
| **Backend Engineer** | 2.2 | Implements `engine.py` (core logic) and `data_loader.py` (ETL) |
| **Frontend Designer** | 2.3 | Builds `app.py` Streamlit interface with graceful degradation |
| **QA Lead** | 3 | Validates code, fixes import errors, ensures runnability |

> 📘 See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed component documentation.

---

## 📦 Installation

### Prerequisites

- Python 3.12+
- Git
- Google API Key (for Gemini access)
- GitHub Token (optional, for deployment)

### Setup

```bash
# Clone the repository
git clone https://github.com/Mark-Joseph-42/Auto-Project-Maker.git
cd Auto-Project-Maker

# Install dependencies
pip install -r apm-v28/requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Dependencies

```
PyQt6>=6.6.0
google-genai>=1.0.0
pypdf>=4.0.0
PyMuPDF>=1.24.0
GitPython>=3.1.0
requests>=2.31.0
psutil>=5.9.0
python-dotenv>=1.0.0
pytest>=8.0.0
```

---

## 🎯 Usage

### Starting the Application

```bash
cd apm-v28
python main.py
```

### Workflow

1. **📄 Upload Research Paper**
   - Click "Upload Paper" and select a PDF, TXT, TeX, or MD file
   - Optionally add your own vision/requirements in the text area

2. **🧠 Analyze & Generate Proposals**
   - Click "Analyze & Formulate Strategy"
   - AI generates 10 project proposals from your research

3. **✅ Select a Project**
   - Review generated proposals in the Proposals tab
   - Select one to proceed with building

4. **🔨 Build Project**
   - Click "Build" to trigger the multi-agent assembly line
   - Watch real-time logs as agents generate your project

5. **🔬 Test in Sandbox**
   - Click "Run in Sandbox" to launch the generated Streamlit app
   - Test functionality in an isolated environment

6. **🚀 Deploy to GitHub**
   - Configure GitHub username in the sidebar
   - Click "Save to GitHub" to create a repository and push

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key_here
GITHUB_TOKEN=your_github_personal_access_token
```

### Application Settings

Edit `config.py` to customize:

| Setting | Default | Description |
|---------|---------|-------------|
| `PRIMARY_MODEL` | `gemma-3-27b-it` | AI model for code generation |
| `TPM_LIMIT` | `15000` | Tokens per minute limit |
| `TPM_CHECKPOINT_THRESHOLD` | `12000` | Trigger checkpoint when approaching limit |
| `SANDBOX_PORT` | `8502` | Default port for Streamlit sandbox |
| `WINDOW_WIDTH` | `1200` | Application window width |
| `WINDOW_HEIGHT` | `800` | Application window height |

---

## 📁 Project Structure

```
apm-v28/
├── main.py                 # Application entry point
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
│
├── agents/                 # AI Agent implementations
│   ├── base_agent.py       # Abstract base class with Gemini integration
│   ├── strategist.py       # Phase 1: Research analysis
│   ├── architect.py        # Phase 2.1: Project structure
│   ├── backend_engineer.py # Phase 2.2: Core logic
│   ├── frontend_designer.py# Phase 2.3: Streamlit UI
│   ├── qa_lead.py          # Phase 3: Validation & repair
│   └── agent_coordinator.py# Pipeline orchestration
│
├── core/                   # Core utilities
│   ├── tpm_limiter.py      # API rate limiting
│   ├── checkpointer.py     # State persistence
│   ├── document_parser.py  # PDF/TeX/TXT parsing
│   ├── port_utils.py       # Port availability checking
│   └── workers.py          # QThread workers for async operations
│
├── pipeline/               # Build pipeline
│   ├── assembly_line.py    # Main build orchestrator
│   ├── file_manager.py     # Workspace file operations
│   ├── validator.py        # Syntax & import validation
│   └── sandbox_runner.py   # Isolated project execution
│
├── github/                 # GitHub integration
│   └── git_ops.py          # Repository creation & push
│
├── ui/                     # PyQt6 user interface
│   ├── main_window.py      # Main application window
│   ├── styles/             # QSS stylesheets
│   └── widgets/            # Custom UI components
│
└── cloud_workspace/        # Generated project output directory
```

---

## 🛠 Technology Stack

| Category | Technology |
|----------|------------|
| **Frontend** | PyQt6 |
| **AI/ML** | Google Gemini API, Gemma-3-27B |
| **Document Processing** | PyPDF, PyMuPDF |
| **Version Control** | GitPython |
| **Generated Apps** | Streamlit |

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

<div align="center">

**Made with ❤️ by Mark Joseph**

*Powered by Google Gemini AI*

</div>
