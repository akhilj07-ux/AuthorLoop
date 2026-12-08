# AuthorLoop

### A Human-in-the-Loop AI Narrative Consistency Engine for Interactive Storytelling

**Release: v1.0 Prototype** · Python / FastAPI / React / SQLite / Gemini

AuthorLoop is an experimental interactive authoring application that explores how generative AI can support storytelling while preserving author control and narrative continuity. It combines a structured narrative-rule engine, persistent story management and a branch-aware AI authoring interface.

## Motivation

Long-running interactive stories can contain conflicting events, inconsistent character behaviour and information revealed too early. Branching narratives add another challenge: events from one storyline must not accidentally become part of another. AuthorLoop explores a human-guided approach in which AI proposes content, checks it against established context and supports revision, while the author decides what becomes canon.

## Features

| Capability | Description |
| --- | --- |
| Story and character management | Create persistent story worlds and character profiles. |
| AI Narrative Studio | Generate scenes with creative instructions and a target length using Google Gemini. |
| Human-guided revision | Edit, reject, revise and approve drafts; compare session versions. |
| Consistency review | Receive AI-assisted findings with severity, evidence and suggested corrections. |
| Narrative memory | Supply recent approved scenes and character profiles as generation context. |
| Interactive Narrative Explorer | Explore animated narrative paths, create alternative and nested branches, and inspect inherited scenes. |
| Branch-aware timeline | Read the approved history of a selected path. |
| Persistent approval | Save approved scenes to the selected path and refresh its narrative memory. |
| Structured rule engine | Validate character knowledge transfers, chapter order, event identity and author-defined revelation constraints. |

## Authoring workflow

1. Create a story and its characters.
2. Choose the main narrative or create an alternative branch from an existing scene.
3. Open the selected timeline and enter the AI Narrative Studio.
4. Provide creative direction and generate a draft.
5. Assess continuity, review findings and revise or manually edit the draft.
6. Approve and save the scene when satisfied. Only approved scenes become persistent narrative history.

```mermaid
flowchart TD
    A[Select story and narrative path] --> B[Retrieve approved history]
    B --> C[Generate AI draft]
    C --> D[Review consistency]
    D --> E{Author decision}
    E -->|Revise| F[Edit or request AI revision]
    F --> D
    E -->|Approve| G[Save scene to selected path]
    E -->|Reject| H[Discard draft]
    G --> B
```

## Architecture

```mermaid
flowchart LR
    UI[React and Motion interface] --> API[FastAPI]
    API --> R[Repositories]
    R --> DB[(SQLite)]
    API --> CTX[Narrative context service]
    CTX --> R
    CTX --> AI[Generation and consistency services]
    AI --> GEM[Google Gemini API]
    RULES[Structured narrative rule engine]
```

The structured rule engine is a separate foundation for validating explicit narrative events. The current prose authoring workflow uses AI-assisted consistency assessment; it does not automatically translate every generated scene into structured events or enforce every deterministic rule.

### Technology stack

- **Backend:** Python 3.13, FastAPI, Pydantic, Uvicorn
- **Frontend:** React 19, Vite 8, Motion, CSS
- **Storage:** SQLite
- **AI:** Google Gemini via the Google Gen AI SDK
- **Testing:** pytest, FastAPI test client and mocked AI service tests
- **Version control:** Git and GitHub

### Project structure

```text
AuthorLoop/
├── app/
│   ├── core/          # Configuration, database and AI exceptions
│   ├── models/        # Narrative and validation models
│   ├── repositories/  # Persistent story, character, scene and branch data
│   ├── services/      # Narrative rules, context, generation and assessment
│   └── main.py        # FastAPI application
├── frontend/
│   ├── src/
│   │   └── components/ # Story workspace, explorer, timeline and studios
│   └── package.json
├── scripts/           # Development demonstrations
├── tests/             # Automated backend tests
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting started

The prototype was developed on Windows 11 using Python 3.13 and Node.js 26. Use a compatible Node.js version for Vite 8. The commands below use PowerShell.

### 1. Clone and install backend dependencies

```powershell
git clone https://github.com/akhilj07-ux/AuthorLoop.git
cd AuthorLoop
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Configure Gemini

```powershell
Copy-Item .env.example .env
```

Open `.env` locally and configure:

```dotenv
LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.5-flash-lite
LLM_FALLBACK_MODEL=gemini-3.1-flash-lite
GEMINI_API_KEY=YOUR_API_KEY
```

Obtain a key from [Google AI Studio](https://aistudio.google.com/apikey). Model access and availability may vary; use supported Gemini model identifiers for your account. AI calls may incur provider charges. Never commit the actual `.env` file.

### 3. Start the backend

```powershell
python -m uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs

The application initialises its local SQLite database on startup. A fresh installation starts without the developer's private demonstration database.

### 4. Start the frontend

In a second PowerShell terminal, from the repository root:

```powershell
npm --prefix frontend install
npm --prefix frontend run dev
```

Open http://localhost:5173 and keep both servers running. Create a story and characters to begin. The development CORS configuration expects the local frontend on port 5173.

## Demonstration: The Hidden Letter

A mystery set in Victorian London follows private investigator Alex Morgan and journalist Sarah Collins. After discovering a silver key while trapped in an underground chamber, the author can explore alternative continuations:

- **Main narrative:** the original four approved scenes.
- **The Escape:** the characters enter a concealed passage.
- **The Investigation:** the characters examine secret correspondence.
- **The Betrayal:** a nested branch inherited from The Investigation at scene five.

```mermaid
flowchart TD
    M[Main: scenes 1–4] --> E[Escape: scene 5 — The Hidden Passage]
    M --> I[Investigation: scene 5 — The Secret Correspondence]
    I --> W[Investigation: scene 6 — The Wax Seal]
    I --> B[Betrayal: fork at scene 5]
```

In a live authoring experiment, The Wax Seal was generated and approved through the branch-aware interface, and the memory panel subsequently displayed six approved scenes. The nested branch is designed to inherit only history up to its fork point, not subsequent parent scenes.

## Testing and observed results

```powershell
python -m pytest -q
npm --prefix frontend run build
```

Development verification on 8 December 2026:

| Check | Observed result |
| --- | --- |
| Backend automated tests | 238 passed in 12.46 seconds |
| Frontend production build | Successful; 451 modules transformed in 1.24 seconds |
| Live AI authoring example | 193 words against a 200-word target |
| Last AI call in that example | 3.85 seconds; 1,823 tokens reported |
| Updated narrative memory | Six approved scenes, zero omitted |

Backend coverage includes data models, structured event processing, repositories, API behaviour, branch inheritance and isolation, narrative context and AI service behaviour. The frontend has been exercised manually. These figures are observations from the development environment, not performance benchmarks or evidence of exhaustive correctness.

## Limitations and research direction

- AI consistency assessments are advisory and may miss contradictions or report false positives. The author retains the final decision.
- Narrative memory is bounded to up to ten recent complete scenes and 30,000 narrative characters; older context may be omitted.
- Character profiles are shared across branches; persistent branch-specific character knowledge and state are not yet implemented.
- Draft revision history is session-based; approved scenes are persisted.
- The prototype is designed for local, single-user development, not authenticated multi-user production deployment.
- AI requests send selected story context to an external provider. Separate character secret fields are excluded, but approved prose may contain sensitive details.
- Fresh-install reproducibility, automated frontend coverage and formal evaluation of narrative consistency remain future validation work.

Potential research directions include comparing rule-based and AI-assisted consistency checks, evaluating author agency and studying how branch-aware context affects narrative coherence in interactive games.

## Author

**Akhil Javvadi**  
MSc Business Analytics — Queen's University Belfast

Research interests: artificial intelligence, machine learning, data analytics and human–AI collaboration.

AuthorLoop is an independent experimental portfolio and research prototype.
