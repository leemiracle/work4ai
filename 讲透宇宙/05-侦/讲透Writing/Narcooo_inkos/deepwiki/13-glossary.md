<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 13 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.ja.md
- README.md
- assets/logo.svg
- assets/studio-dashboard.png
- assets/wechat-group-v23.jpg
- packages/core/src/__tests__/agent-session.test.ts
- packages/core/src/__tests__/agent-system-prompt.test.ts
- packages/core/src/__tests__/agent-tools.test.ts
- packages/core/src/__tests__/chapter-memo-parser.test.ts
- packages/core/src/__tests__/composer.test.ts
- packages/core/src/__tests__/hook-arbiter.test.ts
- packages/core/src/__tests__/hook-governance.test.ts
- packages/core/src/__tests__/hook-health.test.ts
- packages/core/src/__tests__/interaction-models.test.ts
- packages/core/src/__tests__/models.test.ts
- packages/core/src/__tests__/persisted-governed-plan.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/planner-prompts.test.ts
- packages/core/src/__tests__/planner.test.ts
- packages/core/src/__tests__/planning-materials.test.ts
- packages/core/src/__tests__/settler-delta-parser.test.ts
- packages/core/src/__tests__/skill-context-planner.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agent/agent-session.ts
- packages/core/src/agent/agent-system-prompt.ts
- packages/core/src/agent/agent-tools.ts
- packages/core/src/agent/index.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/composer.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/planner-prompts.ts
- packages/core/src/agents/planner.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/writer.ts
- packages/core/src/interaction/action-envelope.ts
- packages/core/src/interaction/session.ts
- packages/core/src/models/input-governance.ts
- packages/core/src/pipeline/persisted-governed-plan.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/skills/context-planner.ts
- packages/core/src/utils/chapter-memo-parser.ts
- packages/core/src/utils/context-assembly.ts
- packages/core/src/utils/hook-health.ts
- packages/core/src/utils/hook-lifecycle.ts
- packages/core/src/utils/hook-policy.ts
- packages/core/src/utils/narrative-control.ts
- skills/SKILL.md

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the InkOS multi-agent novel writing system.

## Core Narrative Concepts

### Truth Files
The seven canonical Markdown documents located in `story/` that represent the "source of truth" for a book's narrative state. They are updated after every chapter settlement phase to maintain continuity.
*   `current_state.md`: High-level status (location, goal, conflict).
*   `particle_ledger.md`: Resource tracking (inventory, currency, cultivation levels).
*   `pending_hooks.md`: Foreshadowing, active mysteries, and unresolved plot points.
*   `chapter_summaries.md`: A chronological table of all written chapters.
*   `subplot_board.md`: Tracking of secondary narrative arcs.
*   `emotional_arcs.md`: Character development and relationship shifts.
*   `character_matrix.md`: Detailed attributes and status for all characters.

**Sources:** [packages/core/src/pipeline/runner.ts:156-178](), [packages/core/src/agents/writer.ts:156-178]()

### Particle Ledger
A specific Truth File used for tracking granular, "particle-like" quantitative or status-based data. In progression fantasy (Xianxia/LitRPG), this tracks EXP, levels, items, or specific techniques.
**Sources:** [packages/core/src/pipeline/runner.ts:169-169](), [packages/core/src/agents/writer.ts:169-169]()

### Hook Agenda
A prioritized list of narrative "hooks" (mysteries, setup/payoff pairs) that the `PlannerAgent` selects for the current chapter. The `WriterAgent` is then tasked with either "Mentioning," "Resolving," or "Deferring" these hooks.
**Sources:** [packages/core/src/agents/planner.ts:111-115](), [packages/core/src/models/input-governance.ts:38-44]()

### Chapter Cadence
The rhythmic analysis of narrative progression. The `PlannerAgent` uses this to determine if the story is moving too fast (pacing monotony) or if a climax is due based on the `volume_outline.md`.
**Sources:** [packages/core/src/pipeline/runner.ts:56-63](), [packages/core/src/agents/continuity.ts:55-55]()

---

## Technical Architecture & State

### RuleStack
A multi-layered compilation of instructions passed to the Writer. It merges universal principles, genre-specific tropes, and book-level rules defined in the story frame or `book_rules.md`.
**Sources:** [packages/core/src/models/input-governance.ts:47-52](), [packages/core/src/agents/composer.ts:103-103]()

### RuntimeStateDelta
A structured object representing the *changes* to the narrative state after a chapter is written. Instead of rewriting the entire state, the `Settler` phase produces a delta that is patched into the Truth Files.
**Sources:** [packages/core/src/models/runtime-state.ts:21-37](), [packages/core/src/agents/writer.ts:107-114]()

### State-Degraded
A system status indicating that the structured Truth Files have fallen out of sync with the actual chapter content or the Markdown projections. This triggers a `repair-state` pipeline to re-synchronize the world state.
**Sources:** [packages/core/src/pipeline/runner.ts:46-50](), [packages/core/src/state/state-bootstrap.ts:43-43]()

### Durable Story Progress
A mechanism that determines the next chapter number by scanning physical files and ensuring control documents are present, preventing data loss if a single manifest is corrupted.
**Sources:** [packages/core/src/state/manager.ts:23-23](), [packages/core/src/pipeline/runner.ts:51-53]()

### Interaction Kernel
The shared execution logic used by the CLI, TUI, Studio, and OpenClaw. It processes interaction requests and maintains an interaction session.
**Sources:** [README.md:109-115](), [README.en.md:94-100]()

### Governed Context
A mechanism to control the LLM's context window by categorizing information into `protected` (must keep) and `compressible` (can be summarized) layers. This prevents "context drowning" in long books.
**Sources:** [README.md:59-59](), [packages/core/src/utils/governed-context.ts:31-31]()

---

## Writing & Quality Control

### De-AI-ification
The process of removing "AI-isms" from generated text. This includes filtering "Fatigue Words" (e.g., "shiver," "tapestry"), varying sentence structure, and using the `anti-detect` revision mode.
**Sources:** [packages/core/src/agents/reviser.ts:96-107](), [packages/core/src/agents/continuity.ts:58-58]()

### AI Tells
Heuristic markers used by the `ContinuityAuditor` and `WriterAgent` to identify low-quality AI prose, such as repetitive transition phrases or over-explanation.
**Sources:** [packages/core/src/agents/ai-tells.ts:21-21](), [packages/core/src/agents/writer.ts:18-18]()

### Spot-Fix
A targeted revision mode where the `ReviserAgent` generates a specific patch for a single audit issue using a patch mechanism rather than rewriting the entire chapter.
**Sources:** [packages/core/src/agents/reviser.ts:108-109](), [packages/core/src/agent/agent-tools.ts:12-12]()

### Long-Span Fatigue
A quality metric that detects if the narrative has become repetitive over a sequence of chapters (e.g., pacing monotony or opening pattern repetition).
**Sources:** [packages/core/src/utils/long-span-fatigue.ts:34-34](), [packages/core/src/pipeline/runner.ts:56-63]()

### POV Filter
A logic layer in the `ComposerAgent` that filters the `CharacterMatrix` and `PendingHooks` to only include information the current Point-of-View character is aware of.
**Sources:** [packages/core/src/utils/pov-filter.ts:38-38](), [packages/core/src/agents/writer.ts:38-38]()

---

## Workflow Phases

### Settler/Observer Phases
The two-step process for updating state:
1.  **Observer**: Monitors the new chapter prose to extract raw facts.
2.  **Settler**: Reconciles those facts with existing Truth Files to generate a `RuntimeStateDelta`.

**Sources:** [packages/core/src/agents/writer.ts:6-9](), [skills/SKILL.md:15-15]()

### Foundation Reviewer
A gatekeeper agent that evaluates the initial story bible and volume outline generated by the `Architect`. It ensures the foundation is strong before the writing pipeline begins.
**Sources:** [packages/core/src/agents/foundation-reviewer.ts:9-9](), [packages/core/src/pipeline/runner.ts:9-9]()

### Fanfic Mode
An operational mode where the system imports an existing "canon" (parent_canon.md) and allows the generation of spinoffs, AU (Alternate Universe), or style-imitation chapters.
**Sources:** [packages/core/src/models/book.ts:4-4](), [packages/core/src/agent/agent-tools.ts:116-119]()

---

## Data Flow Diagrams

### From Natural Language to Code Execution
This diagram shows how a user's intent moves from the shared interaction surface into specific agent calls.

```mermaid
graph TD
    User["User/OpenClaw Input"] --> IK["Interaction Kernel (inkos interact)"]
    IK --> RR["Request Router (InteractionRequest)"]
    RR --> PR["Pipeline Runner (writeChapter)"]
    
    subgraph "Agent Execution Space"
        PR --> Planner["PlannerAgent.planChapter()"]
        PR --> Composer["ComposerAgent.composeGovernedChapter()"]
        PR --> Writer["WriterAgent.writeChapter()"]
        PR --> Auditor["ContinuityAuditor.audit()"]
    end
    
    Writer --> SM["StateManager.saveChapter()"]
```
**Sources:** [README.md:109-115](), [packages/core/src/pipeline/runner.ts:10-16]()

### The State Settlement Pipeline
This diagram bridges the gap between raw prose and the structured `Truth Files`.

```mermaid
graph LR
    Prose["Chapter Prose (WriterAgent)"] --> Obs["Observer (buildObserverSystemPrompt)"]
    Obs --> Facts["Extracted Facts"]
    Facts --> Settler["Settler (parseSettlerDeltaOutput)"]
    Settler --> Delta["RuntimeStateDelta"]
    Delta --> SM["StateManager.applyDelta()"]
    SM --> TF["Truth Files (story/*.md)"]
```
**Sources:** [packages/core/src/agents/writer.ts:6-9](), [packages/core/src/pipeline/runner.ts:129-136]()

### Glossary Table: Key Entities

| Term | Code Entity / Symbol | File Location |
| :--- | :--- | :--- |
| **Truth Files** | `readCurrentStateWithFallback` | [packages/core/src/utils/outline-paths.ts:70]() |
| **Rule Stack** | `RuleStack` (Type) | [packages/core/src/models/input-governance.ts:19]() |
| **Audit Dimension** | `AuditIssue` (Type) | [packages/core/src/agents/continuity.ts:28]() |
| **Length Spec** | `LengthSpec` (Type) | [packages/core/src/models/length-governance.ts:30]() |
| **Memory DB** | `MemoryDB` (Class) | [packages/core/src/state/memory-db.ts:24]() |
| **Fanfic Mode** | `FanficMode` (Type) | [packages/core/src/models/book.ts:4]() |
| **Poisoned Manifest** | `RuntimeStateDelta` (Validation) | [packages/core/src/models/runtime-state.ts:21]() |
| **Book Session** | `AgentSessionConfig` | [packages/core/src/agent/agent-session.ts:65]() |

**Sources:** [packages/core/src/pipeline/runner.ts:1-55](), [packages/core/src/models/input-governance.ts:1-20]()