<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 6 Multi-Agent Editorial System · fetched 2026-11-12 -->

# Multi-Agent Editorial System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SKILL.md
- references/editorial-team-protocol.md

</details>



The Multi-Agent Editorial System is a collaborative architecture designed to mimic a professional publishing house. By decomposing the monolithic "write a chapter" task into specialized roles, the system prevents common LLM failures such as **AI hallucination** (inventing unregistered facts), **character drift** (inconsistent behavior), and **thought pollution** (analytical meta-talk leaking into prose) [references/editorial-team-protocol.md:9-15]().

This system ensures that every chapter produced is factually consistent with the 3-million-word project memory, stylistically calibrated, and free of "AI-isms" before it ever reaches the final quality gate.

## Editorial Team Architecture

The system utilizes five distinct agent personas, each with a single responsibility and strict isolation boundaries. This "separation of concerns" ensures that the agent writing the prose is not the same agent checking the facts.

| Role | Code Entity / Responsibility | Key Output |
| :--- | :--- | :--- |
| **Planning Editor** | `planning-editor` / Translates high-level plot into actionable briefs [references/editorial-team-protocol.md:31-33](). | `CHAPTER_BRIEF` |
| **Novelist** | `novelist` / Generates pure creative prose based on the brief [references/editorial-team-protocol.md:42-44](). | `NOVEL_TEXT` |
| **Anti-AI Editor** | `anti-ai-editor` / Scans for and removes 7 categories of AI patterns [references/editorial-team-protocol.md:54-56](). | `HUMANIZED_TEXT` |
| **Consistency Reviewer** | `consistency-reviewer` / Fact-checks characters, locations, and timeline [references/editorial-team-protocol.md:69-71](). | `CONSISTENCY_REPORT` |
| **Chief Editor** | `Claude Code` / Orchestrates the flow and makes final "Publish" decisions [references/editorial-team-protocol.md:83-85](). | `gate_result.json` |

### Natural Language to Code Entity Mapping

The following diagram illustrates how the conceptual editorial roles map to specific system prompts and file-based communication channels.

**Editorial Data Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (Personas)"
        PE["Planning Editor"]
        NV["Novelist Agent"]
        AA["Anti-AI Editor"]
        CR["Consistency Reviewer"]
    end

    subgraph "Code Entity Space (Implementation)"
        MB["00_memory/character_tracker.md"]
        NP["00_memory/novel_plan.md"]
        ETM["editorial_team_manager.py"]
        CAR["cross_agent_reviewer.py"]
        TH["text_humanizer.py"]
    end

    NP -->|Read Plot| PE
    MB -->|Read State| PE
    PE -->|Generate| CB["CHAPTER_BRIEF_START/END"]
    CB --> NV
    NV -->|Generate| NT["NOVEL_TEXT_START/END"]
    NT --> AA
    AA -->|Refine| TH
    TH -->|Output| HT["HUMANIZED_TEXT_START/END"]
    HT --> CR
    CR -->|Validate| CAR
    CAR -->|P0/P1/P2 Errors| ETM
```
**Sources:** [references/editorial-team-protocol.md:101-127](), [SKILL.md:46-58](), [references/editorial-team-protocol.md:164-178]()

## Core Safeguards

### 1. Thought Pollution Isolation
To prevent "Agent thoughts" (e.g., "[In this scene, I will...]") from appearing in the manuscript, the system enforces strict **Isolation Markers**. Any content outside the `NOVEL_TEXT_START` and `NOVEL_TEXT_END` tags is discarded, and any meta-commentary found *inside* these tags triggers an automatic **P0 (Critical) Error** and immediate rewrite [references/editorial-team-protocol.md:97-110](), [references/editorial-team-protocol.md:129-138]().

### 2. The Multi-Agent Protocol
The system uses a structured protocol for agent communication, managed via `editorial_team_manager.py`. This includes:
*   **Snapshotting**: Capturing the state of all memory files before a writing session.
*   **Adjudication**: The Chief Editor evaluates the `CONSISTENCY_REPORT`. If a **P0 error** (e.g., a dead character appearing in a scene) is found, the chapter is rejected [references/editorial-team-protocol.md:87-91]().
*   **Human Intervention**: If an agent fails to resolve a P0 error after two attempts, the system pauses and requests human input [references/editorial-team-protocol.md:88-90]().

For a deep dive into the specific roles and command-line interactions, see **[Editorial Team Protocol (#6.1)](#)**.

## Cross-Agent Review (The "Second Pair of Eyes")

While the internal editorial team handles chapter-by-chapter production, the **Cross-Agent Reviewer** (`cross_agent_reviewer.py`) provides a higher-level "health check" for the novel.

**Review Coordination Diagram**
```mermaid
graph LR
    subgraph "Agent A (Writer)"
        CC["Claude Code"]
    end

    subgraph "Agent B (Reviewer)"
        CX["Codex / GPT-4o"]
    end

    subgraph "Review Artifacts"
        RR["04_editing/review_reports/"]
        UI["unresolved_issues.json"]
    end

    CC -->|Submits 10 Chapters| CX
    CX -->|Three-Dimension Review| RR
    RR -->|Update| UI
    UI -->|Inject Constraints| CC
```
**Sources:** [SKILL.md:183-188](), [SKILL.md:56-58]()

Key features of this subsystem include:
*   **Heterogeneous Review**: If Claude wrote the chapter, a different model (e.g., Codex/GPT-4o) reviews it to break "same-model bias" [SKILL.md:185-186]().
*   **Batch Analysis**: Performed every 10 chapters to detect slow-moving issues like "pacing fatigue" or "style drift" that are invisible at the single-chapter level [SKILL.md:186]().
*   **Conditional Pass**: If minor issues (P2) are found, the system allows progress but tracks them in `unresolved_issues.json` for future correction [references/editorial-team-protocol.md:90-91]().

For details on the review templates and routing logic, see **[Cross-Agent Review (#6.2)](#)**.

## Related Components
*   **Quality Gate**: The editorial team's output is the primary input for the final script-based gate checks. See [Chapter Gate Check (#4.1)](#).
*   **Humanizer**: The `anti-ai-editor` persona is powered by the `text_humanizer.py` logic. See [Text Humanizer (#3.3)](#).

**Sources:**
*   `SKILL.md:46-58` (Consistency mechanism layers)
*   `SKILL.md:183-188` (Cross-agent review overview)
*   `references/editorial-team-protocol.md:1-199` (Complete team role definitions and isolation protocols)

---

