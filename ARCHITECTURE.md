# 🏗️ Auto-Project-Maker Architecture

## System Overview

```mermaid
flowchart TB
    UI[🖥️ PyQt6 UI] --> AC[Agent Coordinator]
    
    AC --> S[1. Strategist]
    S --> A[2. Architect]
    A --> BE[3. Backend]
    BE --> FE[4. Frontend]
    FE --> QA[5. QA Lead]
    
    QA --> AL[Assembly Line]
    AL --> VAL[Validator]
    VAL -->|errors| QA
    VAL -->|ok| OUT[📦 Output]
    
    OUT --> SB[🔬 Sandbox]
    OUT --> GH[🐙 GitHub]
```

---

## Components

### UI Layer
| Component | Purpose |
|-----------|---------|
| MainWindow | App shell, routing |
| PaperInputTab | Upload research papers |
| ProposalTab | View/select proposals |
| ConstructionTab | Build logs, actions |

### Agent Layer
| Agent | Phase | Creates |
|-------|-------|---------|
| Strategist | 1 | Project proposals |
| Architect | 2.1 | Structure, README |
| Backend | 2.2 | engine.py, data_loader.py |
| Frontend | 2.3 | app.py (Streamlit) |
| QA Lead | 3 | Repairs errors |

### Core Services
| Service | Purpose |
|---------|---------|
| TPMLimiter | API rate control |
| Checkpointer | State persistence |
| DocumentParser | PDF/TeX parsing |

### Pipeline
| Component | Purpose |
|-----------|---------|
| AssemblyLine | Build orchestration |
| FileManager | Workspace I/O |
| Validator | Syntax/import checks |
| SandboxRunner | Isolated execution |

---

## Data Flow

```mermaid
sequenceDiagram
    User->>UI: Upload PDF
    UI->>Strategist: Analyze
    Strategist-->>UI: Proposals
    User->>UI: Select project
    UI->>Agents: Build
    Agents-->>Pipeline: Generated files
    Pipeline->>Validator: Check
    Validator-->>QA: Fix errors
    Pipeline-->>User: Ready!
```

---

## Key Design Patterns

1. **Sequential Agents** - Each agent builds on previous output
2. **Auto-Repair Loop** - QA fixes validation errors
3. **Checkpointing** - Resume after API limits
4. **Graceful Degradation** - Generated apps work without external files
