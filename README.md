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

## Technology selection and architectural design decisions

The stack is suited to a local, research-oriented prototype that prioritises author control, narrative continuity, maintainability and rapid iteration. The following rationale explains the suitability and trade-offs of the implemented design; it is not a record of formal comparative benchmarking.

### Technology selection

| Technology | Rationale |
| --- | --- |
| Python | Readable implementation and a mature AI ecosystem support rapid experimentation with narrative logic and language models. |
| FastAPI and Uvicorn | A lightweight API-focused backend with automatic OpenAPI documentation, typed request validation and a separate application server. |
| Pydantic | Explicit data schemas and validation help maintain reliable character models, narrative constraints and structured AI assessment responses. |
| React | Reusable components and state-driven rendering support interactive drafts, character management and narrative exploration. |
| Vite | Fast development feedback and a straightforward production build workflow. |
| Motion | Animated transitions and visual feedback support exploration of branching narratives. |
| CSS | Direct control over the visual identity and responsive layouts without an additional styling framework. |
| SQLite | Embedded relational storage provides persistence and transactions without a separate database server. |
| Google Gemini and Google Gen AI SDK | Direct model access supports contextual generation, revision and consistency assessment while allowing explicit control of prompts and error handling. |
| pytest | Repeatable regression tests, parameterisation and mocked AI calls support verification without requiring live model access for every test. |
| Git and GitHub | Version history, traceability and tagged milestones support reproducibility and public presentation. |

### Architectural decisions

| Decision | Rationale |
| --- | --- |
| Modular backend and repository pattern | Separate persistence, validation, narrative logic and API responsibilities to make components easier to maintain and test. |
| Human-in-the-loop approval | Keep generated drafts separate from approved narrative history so the author retains creative authority. |
| Branch-specific context | Retrieve the selected path's approved history rather than mixing alternative storylines. This isolates retrieved context but does not guarantee that the model will never hallucinate. |
| Inherited branch history | Store branch-specific scenes separately and resolve inherited history at the fork point, avoiding duplication of shared scenes. |
| Bounded narrative memory | Limit prompt growth and processing overhead using a chronological suffix of approved scenes; older events may be omitted. |
| Configurable model fallback | Attempt an alternative model when the primary model is temporarily unavailable; fallback cannot guarantee service availability. |
| Structured rules and AI-assisted assessment | Explore complementary approaches to explicit event validation and prose-level continuity review. These remain separate validation mechanisms in this prototype. |
| Environment-based configuration | Keep credentials outside version control and allow model settings to change without modifying application code. |
| Local-first deployment | Reduce infrastructure and operational complexity during development while retaining persistent local story data. AI inference still requires an external provider. |

### Alternatives and trade-offs

| Implemented approach | Alternative and trade-off |
| --- | --- |
| SQLite | PostgreSQL would be a candidate for concurrent multi-user workloads and centralised deployment, at the cost of additional infrastructure. |
| FastAPI | Django provides broader integrated web application facilities; an API-focused framework keeps this prototype's backend relatively small. |
| Direct Gemini SDK | An orchestration framework such as LangChain could support more complex model workflows, but adds abstractions and dependencies that are not required for the current workflow. |
| Chronological context retrieval | Vector-based retrieval could help recover relevant older events in longer stories, but would introduce indexing and retrieval complexity and would still need branch-aware filtering. |
| Modular monolithic backend | Microservices could support independent deployment and scaling, but would add network, coordination and operational complexity without a demonstrated need at this stage. |

These choices favour simplicity and testability at prototype scale. Future architectural changes should be guided by measured narrative quality, usability, reliability and workload requirements rather than assumptions about technology superiority.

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
