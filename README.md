# Auto-Project-Maker (Collaborative Architect v18.0)

An autonomous software development agent powered by **Gemma-3-27b-it**. It researches ideas, proposes structured projects, and writes reproducible code with citation-backed logic.

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.12+
- Git

### 2. Installation
Clone the repository and install dependencies:
```bash
git clone https://github.com/Mark-Joseph-42/Auto-Project-Maker.git
cd Auto-Project-Maker
pip install -r requirements.txt
```

### 3. Configuration (.env)
You must create a `.env` file in the root directory to authenticate the AI and GitHub tools.

1.  Copy the example file:
    ```bash
    cp .env.example .env
    # OR on Windows CMD
    copy .env.example .env
    ```
2.  Open `.env` and fill in your keys:
    ```ini
    GOOGLE_API_KEY=your_gemini_api_key_here
    GITHUB_TOKEN=your_github_personal_access_token_here
    ```
    *   **GOOGLE_API_KEY**: Get it from [Google AI Studio](https://aistudio.google.com/).
    *   **GITHUB_TOKEN**: Generate a Classic Token (repo scope) in GitHub Developer Settings.

### 4. Running the Agent
Launch the Collaborative Architect interface:

```bash
python -m streamlit run control_panel.py
```

### 5. Workflow
1.  **Phase 1 (Consultation)**: Upload a research paper (PDF/TXT) or search ArXiv. The Architect (Gemma-3-27b) will generate a cluster of 10 project proposals.
2.  **Selection**: Choose your favorite proposal from the Carousel.
3.  **Phase 2 (Construction)**: Click "Approve & Build". The Builder (Gemma-3-27b) will generate the full codebase, run tests, and push the repo to your GitHub automatically.

## 🛠️ Tech Stack
- **Engine**: Gemma-3-27b-it (via Google GenAI SDK)
- **Interface**: Streamlit
- **Tools**: GitPython, PyPDF, ArXiv API
