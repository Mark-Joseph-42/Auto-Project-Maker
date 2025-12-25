# Collaborative Architect (v24.0)

An autonomous software development agent powered by **Gemma-3-27b-it**. It researches ideas, proposes structured projects, builds full-stack applications, and self-heals runtime errors.

## 🌟 Key Features

### 🧠 Phase 1: The Strategist
*   **Dual-Input Research**: Analyze PDF papers or raw user ideas.
*   **Intelligent Branching**: Generates a specific "Strategic Plan" for user ideas OR a cluster of 10 distinct proposals if the idea is open-ended.
*   **Persona**: Uses Gemma-3-27b to extract implementation details, formulas, and architectural requirements.

### 🏭 Phase 2: The Assembly Line (Sequential)
*   **3-Step Build Process**:
    1.  **Architect**: Defines structure, requirements, and main entry points.
    2.  **Backend**: Implements core logic engines and data loaders.
    3.  **Frontend**: Builds interactive Streamlit dashboards (`app.py`).
*   **TPM Management (v23.0)**: Built-in `TokenRateLimiter` respects the Gemini Free Tier (15k TPM), pausing execution automatically to prevent crashes.

### 🧪 Phase 3: Visual Sandbox & Logic Doctor
*   **Live Preview**: Launches the generated app in a local subprocess (Port 8502).
*   **Iterative Repair (v23.1)**: Automatically detects syntax errors during generation and re-prompts the LLM to fix them.
*   **🚑 Logic Doctor (v24.0)**:
    *   **Runtime Diagnostics**: Captures `stderr` logs from the Sandbox.
    *   **Auto-Refactor**: If the app crashes (e.g., `AttributeError`, `ModuleNotFoundError`), you can trigger a "Refactor" to heal the code and regenerate missing files.

### 🚀 Phase 4: GitOps Deployment
*   **Atomic Deploy**: Initializes, commits, and pushes the verified code to a new GitHub repository.
*   **Janitor**: Optional auto-cleanup of local workspace files.

---

## 🛠️ Getting Started

### 1. Prerequisites
- Python 3.12+
- Git

### 2. Installation
```bash
git clone https://github.com/Mark-Joseph-42/Auto-Project-Maker.git
cd Auto-Project-Maker
pip install -r requirements.txt
```

### 3. Configuration (.env)
Create a `.env` file in the root directory:
```ini
GOOGLE_API_KEY=your_gemini_api_key_here
GITHUB_TOKEN=your_github_personal_access_token_here
```

### 4. Running the Agent
Launch the Control Panel:
```bash
python -m streamlit run control_panel.py
```
*   **Main Interface**: `http://localhost:8501`
*   **Visual Sandbox**: `http://localhost:8502`

---

## 📋 usage Guide

1.  **Consultation**: Upload a paper or type an idea. Click "Analyze".
2.  **Selection**: Pick a proposal to build.
3.  **Construction**: Go to the "Construction" tab and click "Start Assembly Line".
    *   *Note: Watch the TPM bar in the sidebar. It may pause for ~60s if the rate limit is hit.*
4.  **Verification**: Click the Sandbox link.
    *   **If it crashes**: Look for the "Logic Doctor" alert. Click "Auto-Refactor" to fix the bug.
5.  **Deployment**: Once satisfied, click "Verified: Deploy to GitHub".

## 📦 Dependencies
*   `streamlit`
*   `google-genai` (Migrating from `google.generativeai`)
*   `gitpython`
*   `pypdf`
*   `python-dotenv`
*   `psutil`
