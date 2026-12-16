<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 3 Agent Roles and Prompts · fetched 2026-11-12 -->

# Agent Roles and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/architect-long.md
- assets/prompts/architect-short.md
- assets/prompts/editor.md
- assets/prompts/writer.md
- go.mod
- go.sum
- internal/agents/build.go
- internal/store/outline.go
- internal/store/store.go

</details>



This page provides an overview of the four specialized LLM agent roles within the `ainovel-cli` ecosystem. The system employs a "LLM-driven, Host-serviced" architecture, where the **Coordinator** acts as the central intelligence, delegating specific creative tasks to the **Architect**, **Writer**, and **Editor** via the `subagent` tool.

## Division of Creative Responsibility

The orchestration is designed as a long-loop process where the Host initializes the environment and then hands control to the Coordinator. Each agent operates with a specialized system prompt and a distinct context envelope, collaborating through shared artifacts in the `Store` [internal/store/store.go:15-40]().

### Agent Interaction Flow
The following diagram illustrates how the Coordinator manages the lifecycle of a novel by routing to sub-agents based on the project's state.

"Agent Delegation and Tool Flow"
```mermaid
graph TD
    subgraph "Host Runtime"
        H["internal/host/host.go"] -- "Start/Resume" --> C["Coordinator Agent"]
    end

    subgraph "Coordinator (Decision Maker)"
        C -- "subagent(role='architect')" --> A["Architect Agent"]
        C -- "subagent(role='writer')" --> W["Writer Agent"]
        C -- "subagent(role='editor')" --> E["Editor Agent"]
    end

    subgraph "Sub-Agents (Specialists)"
        A -- "save_foundation()" --> S[("internal/store/store.go")]
        W -- "commit_chapter()" --> S
        E -- "save_review()" --> S
    end

    C -- "novel_context()" --> S
```
Sources: [internal/agents/build.go:103-117](), [internal/store/store.go:15-40](), [assets/prompts/architect-long.md:1-9]()

---

## Coordinator Agent
The **Coordinator** is the sole decision-maker in the system. It interprets instructions from the Host (such as `[Host 下达指令]` or `[用户干预]`), evaluates the current `Progress` state, and decides which sub-agent to invoke.

- **Routing Logic**: It uses the `subagent()` tool to dispatch tasks. It does not write prose or plan outlines itself but ensures the workflow transitions correctly between planning, writing, and reviewing.
- **Intervention Handling**: When a user provides real-time feedback, the Coordinator assesses the impact and instructs the relevant sub-agent to adjust.
- **StopGuard**: A specialized mechanism implemented via `guard.NewArchitectStopGuard` and related factories to prevent the LLM from prematurely ending its turn before a critical tool has been successfully executed [internal/agents/build.go:189-191]().

For details on decision-making and routing, see **[Coordinator Agent](#3.1)**.

---

## Architect Agent
The **Architect** is responsible for the structural foundation of the novel. It operates in two modes: `architect-short` for high-density, single-volume stories [assets/prompts/architect-short.md:1-2]() and `architect-long` for multi-volume serialized works [assets/prompts/architect-long.md:1-2]().

- **Foundation Sequence**: It follows a strict initialization sequence: Premise → Characters → World Rules → Outline → Compass [assets/prompts/architect-long.md:21-118]().
- **Rolling Planning**: In long-form mode, it only generates detailed chapters for the current arc, leaving future arcs as "skeletons" to be expanded Just-In-Time (JIT) via `save_foundation(type="expand_arc")` [assets/prompts/architect-long.md:17-18]().
- **Story Compass**: Manages the `ending_direction` and `open_threads` to ensure long-term narrative consistency and handle the `complete_book` protocol [assets/prompts/architect-long.md:99-118]().

For details on structural planning and rolling outlines, see **[Architect Agent](#3.2)**.

---

## Writer Agent
The **Writer** focuses on the execution of individual chapters. It follows a rigid protocol to ensure that every chapter is grounded in the established world state and character arcs.

- **Five-Step Protocol**: `novel_context` → `read_chapter` → `plan_chapter` → `draft_chapter` → `check_consistency` → `commit_chapter` [assets/prompts/writer.md:5-12]().
- **Anti-AI Tone**: Enforces strict stylistic constraints, avoiding "AI-typical" phrasing and utilizing `style_stats` to prevent repetitive sentence structures [assets/prompts/writer.md:41-53]().
- **Cast Ledger**: Tracks minor characters via `recent_cast` to maintain continuity for characters not found in the main `characters.json` [assets/prompts/writer.md:57-64]().

For details on the chapter writing pipeline and stylistic enforcement, see **[Writer Agent](#3.3)**.

---

## Editor Agent
The **Editor** provides quality control by reviewing completed chapters or entire arcs. It does not modify text directly but issues "verdicts" that the Coordinator uses to trigger rewrites or polishes.

- **Seven-Dimension Framework**: Reviews work based on Consistency, Character, Pacing, Continuity, Foreshadowing, Hook, and Aesthetic [assets/prompts/editor.md:37-84]().
- **Verdict System**: Issues a verdict of `accept`, `polish`, or `rewrite` based on the severity of issues found (critical/error/warning) [assets/prompts/editor.md:124-142]().
- **Summarization**: Generates arc summaries (`save_arc_summary`) and volume summaries (`save_volume_summary`) to facilitate long-term memory [assets/prompts/editor.md:143-164]().

For details on the review dimensions and verdict system, see **[Editor Agent](#3.4)**.

---

## Prompt-to-Code Mapping

The following diagram bridges the natural language instructions found in the system prompts to the underlying Go structures and tool definitions.

"Prompt Logic to Code Entity Mapping"
```mermaid
graph LR
    subgraph "System Prompts (Natural Language)"
        P1["architect-long.md"]
        P2["writer.md"]
        P3["editor.md"]
    end

    subgraph "Store Entities (internal/store/)"
        D1["OutlineStore"]
        D2["ProgressStore"]
        D3["CharacterStore"]
    end

    subgraph "Tool Definitions (internal/agents/build.go)"
        T1["NewSaveFoundationTool"]
        T2["NewCommitChapterTool"]
        T3["NewSaveReviewTool"]
    end

    P1 -- "save_foundation" --> T1
    P2 -- "commit_chapter" --> T2
    P3 -- "save_review" --> T3
    T1 -- "Persists to" --> D1
    T2 -- "Updates" --> D2
    T2 -- "Refers to" --> D3
```
Sources: [internal/agents/build.go:122-145](), [internal/store/store.go:19-37](), [assets/prompts/writer.md:5-12](), [assets/prompts/editor.md:115-123]()

---

