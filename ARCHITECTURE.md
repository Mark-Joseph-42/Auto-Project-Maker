# 🏗️ Auto-Project-Maker Architecture

This document provides a detailed overview of the Auto-Project-Maker v28 system architecture.

## High-Level Overview

Auto-Project-Maker is designed around three core principles:

1. **Multi-Agent Collaboration**: Specialized AI agents work in sequence, each handling a specific domain
2. **Fault Tolerance**: Checkpointing and auto-repair ensure reliability
3. **Separation of Concerns**: Clear boundaries between UI, business logic, and infrastructure

---

## System Architecture Diagram

```mermaid
graph TB
    subgraph USER["👤 User Interaction"]
        PDF[/"📄 Research Paper"/]
        VISION[/"💭 User Vision"/]
    end

    subgraph UI_LAYER["🖥️ UI Layer (PyQt6)"]
        direction TB
        MW["MainWindow"]
        
        subgraph TABS["Tab Views"]
            T1["PaperInputTab"]
            T2["ProposalTab"]
            T3["ConstructionTab"]
            T4["HistoryTab"]
            T5["SandboxTab"]
        end
        
        SB["Sidebar<br/>(GitHub Config)"]
        WORKERS["QThread Workers<br/>(Async Operations)"]
    end

    subgraph ORCHESTRATION["🎯 Orchestration Layer"]
        AC["AgentCoordinator<br/>━━━━━━━━━━━━━━━<br/>• Pipeline Manager<br/>• State Machine<br/>• Agent Dispatcher"]
    end

    subgraph AGENTS["🤖 Agent Layer"]
        direction LR
        
        subgraph PHASE1["Phase 1: Strategy"]
            STRAT["StrategistAgent<br/>━━━━━━━━━━━━━━━<br/>Analyzes research<br/>Generates proposals"]
        end
        
        subgraph PHASE2["Phase 2: Assembly"]
            ARCH["ArchitectAgent<br/>━━━━━━━━━━━━━━━<br/>Project structure<br/>requirements.txt"]
            BACK["BackendEngineerAgent<br/>━━━━━━━━━━━━━━━<br/>engine.py<br/>data_loader.py"]
            FRONT["FrontendDesignerAgent<br/>━━━━━━━━━━━━━━━<br/>app.py (Streamlit)<br/>UI components"]
        end
        
        subgraph PHASE3["Phase 3: QA"]
            QA["QALeadAgent<br/>━━━━━━━━━━━━━━━<br/>Validation<br/>Auto-repair"]
        end
    end

    subgraph INFRA["⚙️ Infrastructure Layer"]
        direction TB
        
        subgraph CORE_SERVICES["Core Services"]
            TPM["TPMLimiter<br/>Rate Control"]
            CP["Checkpointer<br/>State Persistence"]
            DP["DocumentParser<br/>PDF/TeX/TXT"]
        end
        
        subgraph PIPELINE["Build Pipeline"]
            AL["AssemblyLine"]
            FM["FileManager"]
            PV["ProjectValidator"]
            SR["SandboxRunner"]
        end
        
        subgraph EXTERNAL["External Services"]
            GEMINI[("Google Gemini<br/>API")]
            GITHUB[("GitHub<br/>API")]
        end
    end

    subgraph OUTPUT["📦 Output"]
        WS[/"cloud_workspace/<br/>Generated Project"/]
        REPO[/"GitHub Repository"/]
    end

    %% User Flow
    PDF --> T1
    VISION --> T1
    
    %% UI to Orchestration
    T1 -->|"analyze()"| WORKERS
    WORKERS --> AC
    
    %% Agent Pipeline
    AC --> STRAT
    STRAT -->|"proposals[]"| T2
    T2 -->|"select()"| AC
    AC --> ARCH
    ARCH --> BACK
    BACK --> FRONT
    FRONT --> QA
    
    %% QA Repair Loop
    QA -->|"repair()"| BACK
    
    %% Infrastructure Connections
    AC -.-> TPM
    AC -.-> CP
    T1 --> DP
    
    STRAT --> GEMINI
    ARCH --> GEMINI
    BACK --> GEMINI
    FRONT --> GEMINI
    QA --> GEMINI
    
    %% Pipeline Flow
    AC --> AL
    AL --> FM
    AL --> PV
    AL --> SR
    FM --> WS
    
    %% Deployment
    T3 -->|"deploy()"| GITHUB
    GITHUB --> REPO
    
    %% Styling
    classDef user fill:#e1bee7,stroke:#7b1fa2
    classDef ui fill:#bbdefb,stroke:#1976d2
    classDef orchestration fill:#c8e6c9,stroke:#388e3c
    classDef agent fill:#fff9c4,stroke:#fbc02d
    classDef infra fill:#ffccbc,stroke:#e64a19
    classDef output fill:#b2dfdb,stroke:#00796b
    classDef external fill:#f5f5f5,stroke:#616161
    
    class PDF,VISION user
    class MW,T1,T2,T3,T4,T5,SB,WORKERS ui
    class AC orchestration
    class STRAT,ARCH,BACK,FRONT,QA agent
    class TPM,CP,DP,AL,FM,PV,SR infra
    class WS,REPO output
    class GEMINI,GITHUB external
```

---

## Component Details

### 1. UI Layer (`ui/`)

The user interface is built with **PyQt6** and follows a tab-based design pattern.

| Component | File | Responsibility |
|-----------|------|----------------|
| `MainWindow` | `main_window.py` | Application shell, signal routing, worker management |
| `Sidebar` | `widgets/sidebar.py` | GitHub configuration, application options |
| `PaperInputTab` | `widgets/paper_input.py` | Document upload, vision input, progress feedback |
| `ProposalTab` | `widgets/proposal_view.py` | Display and select generated proposals |
| `ConstructionTab` | `widgets/construction_view.py` | Build logs, post-build actions |
| `HistoryTab` | `widgets/history_view.py` | Checkpoint restoration |
| `SandboxTab` | `widgets/sandbox_view.py` | Embedded project execution |

**Threading Model**: Long-running operations use `QThread` workers to prevent UI freezing:
- `AnalysisWorker`: Runs Phase 1 (Strategist)
- `BuildWorker`: Runs Phase 2+3 (Assembly + QA)
- `DeployWorker`: Handles GitHub operations

---

### 2. Agent Layer (`agents/`)

All agents inherit from `BaseAgent`, which provides:
- Gemini API integration via `google.genai`
- Exponential backoff retry logic
- JSON extraction from LLM responses
- TPM-aware content generation

#### Agent Pipeline Flow

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ Strategist  │ → │  Architect  │ → │   Backend   │ → │  Frontend   │ → │   QA Lead   │
│             │    │             │    │  Engineer   │    │  Designer   │    │             │
├─────────────┤    ├─────────────┤    ├─────────────┤    ├─────────────┤    ├─────────────┤
│ INPUT:      │    │ INPUT:      │    │ INPUT:      │    │ INPUT:      │    │ INPUT:      │
│ - Paper text│    │ - Proposal  │    │ - Proposal  │    │ - Proposal  │    │ - Code      │
│ - Vision    │    │ - Spec      │    │ - Spec      │    │ - Backend   │    │ - Error     │
│             │    │             │    │             │    │   exports   │    │ - Exports   │
├─────────────┤    ├─────────────┤    ├─────────────┤    ├─────────────┤    ├─────────────┤
│ OUTPUT:     │    │ OUTPUT:     │    │ OUTPUT:     │    │ OUTPUT:     │    │ OUTPUT:     │
│ - 10 project│    │ - structure │    │ - engine.py │    │ - app.py    │    │ - Fixed     │
│   proposals │    │ - README.md │    │ - data_     │    │             │    │   code      │
│             │    │ - main.py   │    │   loader.py │    │             │    │             │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

#### Key Design Patterns

1. **Contract-First Generation**: Backend defines exports, Frontend consumes them
2. **Graceful Degradation**: All generated code includes demo mode fallbacks
3. **Self-Contained Code**: No external file dependencies (models, data)

---

### 3. Orchestration Layer

The `AgentCoordinator` is the central nervous system:

```python
class AgentCoordinator:
    def __init__(self, checkpoint_dir):
        self.tpm_limiter = TPMLimiter()
        self.checkpointer = Checkpointer(checkpoint_dir)
        
        # Initialize all agents
        self.strategist = StrategistAgent(self.tpm_limiter)
        self.architect = ArchitectAgent(self.tpm_limiter)
        self.backend = BackendEngineerAgent(self.tpm_limiter)
        self.frontend = FrontendDesignerAgent(self.tpm_limiter)
        self.qa = QALeadAgent(self.tpm_limiter)
        
        # State management
        self.current_project_id = None
        self.current_state = {}
```

**State Machine Phases**:
1. `strategist` - Analyzing research, generating proposals
2. `assembly` - Building project files
3. `qa` - Validating and repairing

---

### 4. Infrastructure Layer

#### TPM Limiter (`core/tpm_limiter.py`)

Manages Google API rate limits:
- Tracks token usage per minute window
- Triggers checkpoints before hitting limits
- Implements blocking wait when quota exhausted

```
┌────────────────────────────────────────────────────────┐
│                    TPM Window (60s)                    │
├────────────────────────────────────────────────────────┤
│ ████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│
│ 12,000 tokens used     ← Checkpoint threshold          │
│                            15,000 tokens ← Hard limit  │
└────────────────────────────────────────────────────────┘
```

#### Checkpointer (`core/checkpointer.py`)

JSON-based state persistence:
- Saves after each phase completion
- Saves when approaching TPM limits
- Enables session recovery from History tab

#### Project Validator (`pipeline/validator.py`)

Two-pass validation:
1. **Syntax Check**: `ast.parse()` all Python files
2. **Import Check**: Verify cross-file imports match exports

---

### 5. Build Pipeline (`pipeline/`)

The `AssemblyLine` orchestrates the full build:

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Agent     │ →  │    File     │ →  │   Project   │ →  │   Sandbox   │
│ Coordinator │     │   Manager   │     │  Validator  │     │   Runner    │
├─────────────┤     ├─────────────┤     ├─────────────┤     ├─────────────┤
│ Generate    │     │ Write files │     │ Check syntax│     │ Install deps│
│ code dict   │     │ to workspace│     │ Check imports│    │ Launch app  │
│             │     │             │     │             │     │ Stream logs │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
                                              │
                                              ▼ (on error)
                                        ┌─────────────┐
                                        │   QA Lead   │
                                        │   Agent     │
                                        ├─────────────┤
                                        │ Repair code │
                                        │ Update file │
                                        └─────────────┘
```

---

## Data Flow

### Complete Request Lifecycle

```mermaid
sequenceDiagram
    actor User
    participant UI as MainWindow
    participant DP as DocumentParser
    participant AC as AgentCoordinator
    participant S as Strategist
    participant A as Architect
    participant BE as BackendEngineer
    participant FD as FrontendDesigner
    participant QA as QALead
    participant AL as AssemblyLine
    participant SR as SandboxRunner
    participant GH as GitHub

    User->>UI: Upload PDF + Vision
    UI->>DP: parse(file_path)
    DP-->>UI: extracted_text
    
    Note over UI,AC: Phase 1: Strategy
    UI->>AC: start_research(text, vision)
    AC->>S: run(context)
    S-->>AC: proposals[]
    AC-->>UI: proposals[]
    
    User->>UI: Select proposal
    
    Note over UI,QA: Phase 2: Assembly
    UI->>AC: run_assembly(proposal)
    AC->>A: run(context)
    A-->>AC: files{structure}
    AC->>BE: run(context)
    BE-->>AC: files{engine, loader}
    AC->>FD: run(context)
    FD-->>AC: files{app.py}
    
    Note over AC,QA: Phase 3: QA
    AC->>AL: build_project(proposal)
    AL->>AL: validate files
    
    alt Errors Found
        AL->>QA: run(error_context)
        QA-->>AL: fixed_code
        AL->>AL: update file
    end
    
    AL-->>UI: build complete
    
    alt Run in Sandbox
        User->>UI: Click "Run"
        UI->>SR: start()
        SR-->>UI: Streamlit URL
    end
    
    alt Deploy to GitHub
        User->>UI: Click "Deploy"
        UI->>GH: init_and_push()
        GH-->>UI: repo_url
    end
```

---

## Security Considerations

1. **API Keys**: Stored in `.env`, never committed to Git
2. **GitHub Tokens**: Used for authenticated API calls only
3. **Sandbox Isolation**: Generated code runs in separate venv
4. **Input Validation**: Document parser handles malformed inputs gracefully

---

## Performance Optimizations

1. **Lazy Loading**: Agents instantiated once, reused across requests
2. **Streaming Logs**: QProcess for non-blocking sandbox output
3. **Chunked TPM**: Prevents quota exhaustion with pre-flight checks
4. **Background Workers**: All LLM calls run on QThreads

---

## Extensibility

### Adding a New Agent

1. Create `agents/new_agent.py` inheriting from `BaseAgent`
2. Implement `run(context) -> dict` method
3. Register in `AgentCoordinator.__init__()`
4. Call from appropriate phase in `run_assembly()`

### Supporting New Output Formats

1. Modify agent prompts to include new file types
2. Update `_parse_xml_files()` if needed
3. Add validation rules in `ProjectValidator`

---

## Future Roadmap

- [ ] Multi-file project support (beyond single Streamlit app)
- [ ] Alternative LLM backends (Claude, GPT-4)
- [ ] Docker-based sandbox isolation
- [ ] Web-based UI alternative
- [ ] Plugin system for custom agents
