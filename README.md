
# AuthorLoop

### A Human-Guided Narrative Consistency Engine for Interactive Storytelling

AuthorLoop is an experimental Python project exploring how authors can maintain control over narrative consistency in interactive, AI-assisted storytelling.

The project aims to combine structured story-world modelling, narrative constraints, and eventually AI-generated narrative suggestions within a human-guided authoring workflow.

**Current version:** v0.1 — Rule-Based Narrative Engine

> AI-generated storytelling and the interactive authoring interface are planned features and are not yet implemented.

## Project Objectives

AuthorLoop is designed to explore several questions:

- How can character knowledge be tracked across a developing narrative?
- How can author-defined constraints prevent premature revelations?
- How can a story engine detect inconsistent events?
- How can AI-generated narrative suggestions be validated before an author accepts them?
- How can authors retain creative control while using generative AI?

## Current Features

### Character Modelling
Create characters with attributes including occupation, personality, background, motivation, secrets, and knowledge.

### Knowledge Tracking
Track facts known by individual characters and validate knowledge transfers between them.

### Narrative Constraints
Define the earliest chapter in which a character may learn a particular fact.

### Event Processing
Process narrative events while enforcing:
- Unique processed event IDs
- Chronological chapter progression
- Valid event participants
- Participant membership for knowledge transfers
- Existing knowledge requirements for information sharing
- Author-defined knowledge constraints

### Atomic Event Processing
Events are validated against a trial copy of the story world before their knowledge changes are committed.

If validation fails, the event does not update character knowledge or processing history.

## Technology Stack

- Python 3.13
- Pydantic — Data models and validation
- pytest — Automated testing
- Git — Version control

## Project Structure

```text
AuthorLoop/
├── app/
│   ├── core/
│   ├── models/
│   │   ├── character.py
│   │   ├── knowledge_transfer.py
│   │   ├── narrative_constraint.py
│   │   ├── narrative_event.py
│   │   └── story_world.py
│   └── services/
├── tests/
├── data/
├── docs/
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AuthorLoop.git
cd AuthorLoop
```

Replace `YOUR_USERNAME` with the repository owner's GitHub username.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install pydantic pytest
```

### 4. Run automated tests

```bash
python -m pytest -v
```

The v0.1 development milestone includes 18 passing automated tests.

## Example Narrative Scenario

In a fictional detective thriller set in Belfast:

- Sarah Collins, a journalist, knows a fact about a murder.
- Alex Morgan, a detective, initially does not know that fact.
- Sarah attempts to reveal the information to Alex.
- An author-defined constraint prevents Alex from learning the fact before Chapter 5.

AuthorLoop rejects an event that violates the constraint while allowing a valid revelation at the permitted chapter.

This demonstrates how narrative rules can preserve story consistency.

## Roadmap

### v0.1 — Rule-Based Narrative Engine
- [x] Character models
- [x] Knowledge tracking
- [x] Narrative events
- [x] Knowledge-transfer validation
- [x] Chapter-order validation
- [x] Author-defined knowledge constraints
- [x] Atomic event processing
- [x] Automated tests

### v0.2 — Human-in-the-Loop Authoring
- [ ] Author approval and rejection workflow
- [ ] Narrative event revision
- [ ] Improved narrative consistency checks

### v0.3 — AI-Assisted Storytelling
- [ ] Large language model integration
- [ ] AI-generated narrative suggestions
- [ ] Constraint-aware suggestion validation

### v0.4 — Interactive Prototype
- [ ] User interface
- [ ] Story-world editor
- [ ] Save and reload stories
- [ ] Evaluation and demonstration

## Project Status

AuthorLoop is an early-stage experimental prototype. It is not yet a complete AI storytelling application.

Its current focus is establishing a reliable narrative consistency foundation that can support future human-guided AI authoring.

## Author

Akhil Javvadi

MSc Business Analytics — Queen's University Belfast

Interests: Artificial Intelligence, Machine Learning, Data Analytics, and Human-AI Collaboration.
