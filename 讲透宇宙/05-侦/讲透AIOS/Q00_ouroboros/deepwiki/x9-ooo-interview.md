<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page ooo interview · fetched 2026-11-16 -->

# ooo interview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/events/interview.py](src/ouroboros/events/interview.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_interview_start_persist_failure.py](tests/unit/bigbang/test_interview_start_persist_failure.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/mcp/tools/test_interview_lateral_review_advisory.py](tests/unit/mcp/tools/test_interview_lateral_review_advisory.py)
- [tests/unit/mcp/tools/test_interview_persists_session_on_failure.py](tests/unit/mcp/tools/test_interview_persists_session_on_failure.py)
- [tests/unit/mcp/tools/test_interview_response_diagnostics.py](tests/unit/mcp/tools/test_interview_response_diagnostics.py)

</details>



## Purpose and Scope

The `ooo interview` command implements the **Big Bang** phase of Ouroboros, transforming vague project ideas into clear, executable requirements through a Socratic questioning process. This phase is governed by an interactive `InterviewEngine` that iteratively refines the project's goal, constraints, and success criteria [src/ouroboros/bigbang/interview.py:1-5](). The process is gated by an **ambiguity score**; only when requirements reach a clarity threshold (score ≤ 0.2) can the system proceed to generate an immutable **Seed** [src/ouroboros/bigbang/ambiguity.py:35]().

The interview system is designed to handle both **Greenfield** (new projects) and **Brownfield** (existing codebases) scenarios, using specialized perspectives and automated codebase exploration to minimize human effort [src/ouroboros/bigbang/interview.py:172-176]().

---

## Architecture and Data Flow

The interview system bridges natural language requirements with structured code entities. It utilizes a stateful engine that persists data via an event-driven or file-based architecture.

### Interview System Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Idea / Vague Prompt"]
        SocraticQuest["Socratic Questions"]
        UserResp["User Responses"]
    end
    
    subgraph "Code Entity Space (Big Bang)"
        InitCMD["InitCommand<br/>src/ouroboros/cli/commands/init.py"]
        PMCMD["PMCommand<br/>src/ouroboros/cli/commands/pm.py"]
        Engine["InterviewEngine<br/>src/ouroboros/bigbang/interview.py"]
        State["InterviewState<br/>(Pydantic Model)"]
        Scorer["AmbiguityScorer<br/>src/ouroboros/bigbang/ambiguity.py"]
    end
    
    subgraph "Persistence & Infrastructure"
        LLM["LLMAdapter<br/>src/ouroboros/providers/base.py"]
        SkillMD["Skill Metadata<br/>skills/interview/SKILL.md"]
        MCP["MCP Tool: ouroboros_interview<br/>skills/interview/SKILL.md"]
    end

    UserIntent --> InitCMD
    UserIntent --> PMCMD
    InitCMD --> Engine
    PMCMD --> Engine
    Engine --> State
    
    Engine --> Scorer
    Scorer --> LLM
    Scorer --> State
    
    SocraticQuest -.-> UserIntent
    UserResp -.-> Engine
    
    SkillMD -.-> InitCMD
    MCP -.-> Engine
```
**Sources:** [src/ouroboros/bigbang/interview.py:162-182](), [src/ouroboros/cli/commands/init.py:19-24](), [src/ouroboros/bigbang/ambiguity.py:1-10](), [skills/interview/SKILL.md:1-8](), [skills/interview/SKILL.md:108-115]()

---

## Interview State and Rounds

The `InterviewState` acts as the single source of truth for an ongoing session. It tracks the evolution of requirements through `InterviewRound` objects.

### Data Models

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `InterviewState` | [src/ouroboros/bigbang/interview.py:162-182]() | Tracks `interview_id`, `status`, `rounds`, and `ambiguity_score`. |
| `InterviewRound` | [src/ouroboros/bigbang/interview.py:146-160]() | Stores `round_number`, `question`, and `user_response`. |
| `InterviewStatus` | [src/ouroboros/bigbang/interview.py:138-143]() | Enum: `IN_PROGRESS`, `COMPLETED`, `ABORTED`. |

**Key Properties:**
- **Round Numbering**: 1-based index starting from 1 [src/ouroboros/bigbang/interview.py:156]().
- **Brownfield Detection**: The `is_brownfield` flag triggers specialized exploration logic and directory tracking [src/ouroboros/bigbang/interview.py:172-175]().
- **Prompt Safety**: Large initial contexts are truncated to `MAX_PROMPT_SAFE_INITIAL_CONTEXT_CHARS` (3500) to prevent CLI failures [src/ouroboros/bigbang/interview.py:40-46](). The engine also monitors empirical CLI response limits (~16k chars) and budgets for framing overhead [src/ouroboros/bigbang/interview.py:58-69]().

---

## Ambiguity Scoring Strategy

The system uses an `AmbiguityScorer` to evaluate the quality of the gathered requirements. The interview cannot be finalized for seed generation until the `overall_score` is ≤ `0.2` [src/ouroboros/bigbang/ambiguity.py:35]().

### Scoring Components

The score is a weighted average of three (greenfield) or four (brownfield) dimensions:

| Component | Greenfield Weight | Brownfield Weight | Floor Threshold |
| :--- | :--- | :--- | :--- |
| **Goal Clarity** | 40% | 35% | 0.75 |
| **Constraint Clarity** | 30% | 25% | 0.65 |
| **Success Criteria** | 30% | 25% | 0.70 |
| **Context Clarity** | N/A | 15% | 0.60 |

**Sources:** [src/ouroboros/bigbang/ambiguity.py:40-54]()

### Ambiguity Milestones
The system categorizes progress into semantic milestones used for both display and LLM context adaptation [src/ouroboros/bigbang/ambiguity.py:68-77]():
1. **INITIAL** (Score up to 1.0): Major gaps in requirements [src/ouroboros/bigbang/ambiguity.py:87-91]().
2. **PROGRESS** (Score ≤ 0.4): Most requirements captured [src/ouroboros/bigbang/ambiguity.py:92-96]().
3. **REFINED** (Score ≤ 0.3): Success criteria partially defined [src/ouroboros/bigbang/ambiguity.py:97-101]().
4. **READY** (Score ≤ 0.2): Ready for Seed generation [src/ouroboros/bigbang/ambiguity.py:102-106]().

**Sources:** [src/ouroboros/bigbang/ambiguity.py:68-107]()

---

## Execution Logic: The Interview Loop

The interview is conducted through the `init` command or via the `interview` skill. In MCP mode, the main session acts as a router, while the MCP tool generates questions and manages state [skills/interview/SKILL.md:110-121]().

### Sequence Diagram: Round Execution

```mermaid
sequenceDiagram
    participant U as User
    participant C as InitCommand / MCP Skill
    participant E as InterviewEngine
    participant S as AmbiguityScorer
    participant L as LLMAdapter

    U->>C: ooo interview "Build a tool"
    C->>E: start_interview(initial_context)
    E->>L: generate_question(state)
    L-->>C: Socratic Question
    C-->>U: Display Question
    
    U->>C: "It should be a CLI"
    C->>E: record_response(state, response)
    
    alt Rounds >= 3 (MIN_ROUNDS_BEFORE_EARLY_EXIT)
        C->>S: score_interview(state)
        S-->>C: AmbiguityScore
        C->>E: update_state(score)
    end

    alt score <= 0.2
        C-->>U: "Ready for Seed. Generate? (y/n)"
    else
        C->>L: generate_question(state)
        L-->>C: Next Socratic Question
        C-->>U: Display Question
    end
```
**Sources:** [src/ouroboros/cli/commands/init.py:187-208](), [src/ouroboros/bigbang/interview.py:33-35](), [src/ouroboros/bigbang/ambiguity.py:35-37](), [skills/interview/SKILL.md:123-150]()

---

## Questioning Strategies and Personas

The `InterviewEngine` uses specific `InterviewPerspective` strategies to keep the interview broad and practical. These are lazy-loaded from agent persona data [src/ouroboros/bigbang/interview.py:90-117]().

### Perspective Mapping

| Perspective | Role |
| :--- | :--- |
| `RESEARCHER` | Focuses on technical feasibility and deep-dive details. |
| `SIMPLIFIER` | Attempts to reduce scope and find the MVP. |
| `ARCHITECT` | Focuses on structural decisions and system boundaries. |
| `BREADTH_KEEPER` | Ensures multiple tracks of a request are not collapsed. |
| `SEED_CLOSER` | Activates when ambiguity is near threshold (≤ 0.25) to wrap up. |

**Sources:** [src/ouroboros/bigbang/interview.py:90-97](), [src/ouroboros/bigbang/ambiguity.py:36]()

---

## Brownfield Detection and Exploration

For projects targeting existing codebases, the system initiates an automated exploration phase.

### Codebase Exploration Mapping

```mermaid
graph LR
    subgraph "Exploration Logic"
        State["InterviewState<br/>(is_brownfield=True)"]
        Paths["codebase_paths"]
        Explorer["CodebaseExplorer<br/>(src/ouroboros/bigbang/interview.py)"]
    end

    subgraph "Context Tools"
        Grep["Grep Tool"]
        Read["Read Tool"]
        Glob["Glob Tool"]
    end

    State --> Paths
    Paths --> Explorer
    Explorer --> Grep
    Explorer --> Read
    Explorer --> Glob
    Explorer --> ContextSummary["codebase_context<br/>(Summary in State)"]
```
**Sources:** [src/ouroboros/bigbang/interview.py:172-176](), [src/ouroboros/cli/commands/init.py:172-182](), [skills/interview/SKILL.md:18-21]()

---

## Seed Generation and Readiness

An interview is considered complete when the user explicitly stops or the ambiguity score triggers auto-completion.

### Transition to Seed
Once the ambiguity gate is passed (score ≤ 0.2), the `SeedGenerator` extracts structured requirements from the `InterviewState` [src/ouroboros/bigbang/seed_generator.py:170-176]().

- **Extraction**: Uses LLM to transform free-text rounds into Goals, Constraints, and Acceptance Criteria [src/ouroboros/bigbang/seed_generator.py:9-12]().
- **Validation**: Ensures initial context summaries are present if the context was too long [src/ouroboros/bigbang/seed_generator.py:161-168]().
- **Immutability**: Produces a `Seed` object with a unique `seed_id` and provenance metadata including the final ambiguity score [src/ouroboros/bigbang/seed_generator.py:179-187]().

**Sources:** [src/ouroboros/bigbang/seed_generator.py:1-12](), [src/ouroboros/bigbang/seed_generator.py:133-160]()

---

