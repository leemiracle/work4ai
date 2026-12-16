<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 6 Workflow Engine · fetched 2026-11-12 -->

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/workflow/executor.py
- scripts/bootstrap-shared-venv.ps1

</details>



The **Workflow Engine** is the central orchestration layer of NovelClaw, responsible for transforming a high-level story brief into a multi-chapter manuscript. It resides in `apps/novelclaw/workflow/` and manages the lifecycle of a generation job, from initial strategic planning to iterative drafting and final quality refinement.

The engine operates in two primary modes:
1.  **Claw Mode (Autonomous):** Uses the `OpenClawManager` to drive a ReAct-based agentic loop, allowing the AI to autonomously select tools and manage its own sub-tasks.
2.  **Workflow Mode (Structured):** Uses a predefined pipeline managed by `CompositiveExecutor` for predictable, step-by-step generation.

### Core Orchestration

The `CompositiveExecutor` is the primary entry point for all long-form text generation tasks [apps/novelclaw/workflow/executor.py:30-31](). It initializes the necessary infrastructure, including the `LLMClient`, `MemorySystem`, and the suite of specialized agents (Plot, Character, World, Writer, etc.) [apps/novelclaw/workflow/executor.py:33-72]().

#### High-Level System Flow
The following diagram illustrates how the `CompositiveExecutor` bridges the high-level user intent with the low-level agentic execution.

**Workflow Orchestration Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserBrief["User Writing Brief"]
        StoryIdea["Refined Story Idea"]
    end

    subgraph "Workflow Engine (Code Entity Space)"
        Executor["CompositiveExecutor [executor.py]"]
        ClawMgr["OpenClawManager [claw_manager.py]"]
        PlanPacket["Planning Packet [organizer.py]"]
    end

    subgraph "Execution Layer"
        Loop["Chapter Generation Loop"]
        Registry["CAPABILITY_REGISTRY [capability_registry.py]"]
    end

    UserBrief -->|IdeaCopilotAgent| StoryIdea
    StoryIdea -->|generate_long_text| Executor
    Executor -->|if execution_mode == 'claw'| ClawMgr
    Executor -->|_ensure_strategic_outline_assets| PlanPacket
    ClawMgr -->|dispatch| Registry
    PlanPacket --> Loop
```
Sources: [apps/novelclaw/workflow/executor.py:30-72](), [apps/novelclaw/workflow/claw_manager.py:12-25](), [apps/novelclaw/workflow/organizer.py:10-20]()

---

### Primary Components

#### 6.1 CompositiveExecutor and Chapter Generation Loop
The `generate_long_text` method in `executor.py` governs the iterative loop that produces chapters one by one. It handles context assembly for the current chapter, calculates length bounds, and invokes the `WriterAgent`. It also manages "agentic subrounds" where the `EvaluatorAgent` and `ConsistencyChecker` provide feedback for the `WriterAgent` to revise the draft before moving forward.

For details, see [CompositiveExecutor and Chapter Generation Loop](#6.1).

#### 6.2 OpenClaw Manager and Capability Registry
When `execution_mode` is set to `claw`, the `OpenClawManager` takes control [apps/novelclaw/workflow/executor.py:74-75](). It implements a ReAct (Reasoning and Acting) loop where the model selects tools from the `CAPABILITY_REGISTRY`. This allows for autonomous behaviors such as "enriching world details" or "retrieving context" before drafting a chapter. It uses filesystem IPC (`claw_ask.json`) to handle Human-in-the-Loop (HITL) interactions.

For details, see [OpenClaw Manager and Capability Registry](#6.2).

#### 6.3 Strategic Planning and Outline Generation
Before drafting begins, the engine performs a planning phase. The `IdeaAnalyzer` infers genre and style [apps/novelclaw/workflow/executor.py:67](), while the `AdaptiveOrganizer` generates a global strategic outline and precomputes chapter-level outlines [apps/novelclaw/workflow/executor.py:68](). This ensures that the long-form generation maintains a coherent narrative arc.

For details, see [Strategic Planning and Outline Generation](#6.3).

#### 6.4 Quality Control and Reward System
NovelClaw employs a `RewardSystem` that uses a weighted formula (coherence, consistency, length, etc.) to score drafts [apps/novelclaw/workflow/executor.py:72](). The `EvaluatorAgent` and `JudgeAgent` provide qualitative assessments, while the `ConsistencyChecker` and `RealtimeEditor` perform surgical fixes to the text to ensure it adheres to the established story facts in the `MemorySystem`.

For details, see [Quality Control and Reward System](#6.4).

---

### Code Entity Association

The engine acts as the glue between the data models (Manuscript, Storyboard) and the generative agents.

**Data and Logic Mapping**
```mermaid
graph LR
    subgraph "Data Storage"
        DB_Job[("GenerationJob [models.py]")]
        DB_Mem[("MemorySystem [memory_system.py]")]
        Files[("runs/run_id/ [filesystem]")]
    end

    subgraph "Workflow Logic"
        Exec["CompositiveExecutor"]
        Editor["RealtimeEditor"]
        Tracker["TurningPointTracker"]
    end

    subgraph "Agents"
        Writer["WriterAgent"]
        Eval["EvaluatorAgent"]
    end

    Exec -->|updates| DB_Job
    Exec -->|reads/writes| DB_Mem
    Writer -->|generates| Files
    Editor -->|modifies| Files
    Tracker -->|logs to| DB_Mem
```
Sources: [apps/novelclaw/workflow/executor.py:48-63](), [apps/novelclaw/local_web_portal/app/models.py:41](), [apps/novelclaw/rag/memory_system.py:10-20]()

### Execution Modes Comparison

| Mode | Orchestrator | Behavior |
| :--- | :--- | :--- |
| **Claw** | `OpenClawManager` | Autonomous tool selection; highly flexible; supports HITL via `ask_user`. |
| **Workflow** | `CompositiveExecutor` | Linear, structured pipeline; predictable execution steps. |
| **Fast** | `CompositiveExecutor` | Reduced subrounds and skipping of intensive quality checks for speed. |
| **Unfixed** | `CompositiveExecutor` | Experimental mode with relaxed constraints on chapter length and structure. |

Sources: [apps/novelclaw/workflow/executor.py:74-107]()

---

