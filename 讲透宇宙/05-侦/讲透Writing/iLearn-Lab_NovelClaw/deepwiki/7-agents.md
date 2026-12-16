<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 7 Agents · fetched 2026-11-12 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/multiagent/local_web_portal/app/main.py
- apps/novelclaw/local_web_portal/app/main.py
- apps/novelclaw/workflow/executor.py
- scripts/bootstrap-shared-venv.ps1

</details>



The Agent layer in NovelClaw is a collection of specialized LLM-driven components designed to handle specific aspects of the creative writing process. These agents are not merely wrappers around prompts; they are stateful entities that leverage the RAG (Retrieval-Augmented Generation) pipeline, dynamic memory banks, and domain-specific logic to maintain narrative continuity.

The system distinguishes between **Creative Agents** (used during the generation loop in `CompositiveExecutor`) and the **IdeaCopilotAgent** (used during the initial refinement phase). All agents inherit from a common foundation to ensure consistent behavior across different LLM providers and languages.

## Agent Architecture Overview

NovelClaw uses a modular agent architecture where each class is responsible for a single domain (e.g., world-building, character consistency, or prose generation). These agents are instantiated within the `CompositiveExecutor` and are provided with access to the `MemorySystem` and `Retriever`.

### System Hierarchy Diagram

The following diagram illustrates how the `CompositiveExecutor` coordinates various agent entities and their relationship to the underlying code infrastructure.

**Agent Coordination and Entity Mapping**
```mermaid
graph TD
    subgraph "Execution Layer (Workflow)"
        CE["CompositiveExecutor [apps/novelclaw/workflow/executor.py]"]
        OCM["OpenClawManager [apps/novelclaw/workflow/claw_manager.py]"]
    end

    subgraph "Agent Layer (Specialized Entities)"
        BA["BaseAgent [apps/novelclaw/agents/base.py]"]
        WA["WriterAgent [apps/novelclaw/agents/writer_agent.py]"]
        PA["PlotAgent [apps/novelclaw/agents/plot_agent.py]"]
        CA["CharacterAgent [apps/novelclaw/agents/character_agent.py]"]
        ICA["IdeaCopilotAgent [apps/novelclaw/agents/idea_copilot_agent.py]"]
    end

    subgraph "Infrastructure Layer"
        MS["MemorySystem [apps/novelclaw/rag/memory_system.py]"]
        RT["Retriever [apps/novelclaw/rag/retriever.py]"]
        LLM["LLMClient [apps/novelclaw/utils/llm_client.py]"]
    end

    CE --> WA
    CE --> PA
    CE --> CA
    OCM --> BA
    
    WA -- inherits --> BA
    PA -- inherits --> BA
    CA -- inherits --> BA
    ICA -- inherits --> BA

    BA --> MS
    BA --> RT
    BA --> LLM
```
**Sources:** [apps/novelclaw/workflow/executor.py:163-178](), [apps/novelclaw/agents/idea_copilot_agent.py:45-50](), [apps/novelclaw/workflow/claw_manager.py:16-30]()

---

## Shared Foundation: BaseAgent

All agents in the system extend the `BaseAgent` abstract class. This foundation provides the necessary plumbing for multi-language support, RAG integration, and memory access. It standardizes how prompts are constructed by injecting relevant context from the `MemorySystem` before sending requests to the `LLMClient`.

Key responsibilities include:
*   **Context Assembly**: Automatically building message lists that include RAG results and historical context.
*   **Language Detection**: Handling transitions between English and Chinese based on runtime configuration.
*   **Memory Integration**: Interfacing with the 16 specialized memory banks (e.g., `world_state`, `entity_state`).

For details on the implementation of these shared utilities, see [BaseAgent and Shared Infrastructure](#7.1).

**Sources:** [apps/novelclaw/workflow/executor.py:150-156](), [apps/novelclaw/workflow/executor.py:165-170]()

---

## Creative Writing Agents

The generation workflow employs a suite of domain-specific agents. These agents are orchestrated by the `CompositiveExecutor` to transform high-level plot points into detailed prose while maintaining consistency.

| Agent Class | Primary Responsibility | Key Files |
| :--- | :--- | :--- |
| `WriterAgent` | Generates the actual prose for chapters based on outlines and style guides. | `writer_agent.py` |
| `PlotAgent` | Manages plot progression, conflict escalation, and turning points. | `plot_agent.py` |
| `CharacterAgent` | Maintains character profiles, motives, and relationship dynamics. | `character_agent.py` |
| `WorldAgent` | Enforces world-building rules, setting facts, and "canon" consistency. | `world_agent.py` |
| `EvaluatorAgent` | Provides quality scoring for generated drafts (coherence, style, etc.). | `evaluator_agent.py` |
| `JudgeAgent` | Compares multiple drafts to select the best version for the manuscript. | `judge_agent.py` |

For a deep dive into how these agents interact during the writing loop, see [Creative Writing Agents](#7.2).

**Sources:** [apps/novelclaw/workflow/executor.py:19-25](), [apps/novelclaw/workflow/executor.py:164-178]()

---

## The Idea Copilot Agent

Unlike the writing agents that operate in an autonomous loop, the `IdeaCopilotAgent` is designed for human-in-the-loop interaction. It serves as the primary interface for the "Idea Refinement" phase, where it analyzes user premises and asks clarifying questions to build a comprehensive "Writing Brief."

**Agent State and Data Flow**
```mermaid
graph LR
    User["User Input"] --> ICA["IdeaCopilotAgent [apps/novelclaw/agents/idea_copilot_agent.py]"]
    ICA --> ID["Intent Detection [_model_generation_intent]"]
    ICA --> RS["Readiness Scoring [readiness]"]
    ICA --> State["Session State [dump_state]"]
    State --> DB["SQLAlchemy: IdeaCopilotSession"]
    
    subgraph "Response Structure"
        ICA --> Analysis["analysis"]
        ICA --> Questions["next_questions"]
        ICA --> Refined["refined_idea"]
    end
```

The `IdeaCopilotAgent` is responsible for:
*   **Dialogue Management**: Tracking multi-turn conversations and maintaining a structured "Refined Idea."
*   **Readiness Assessment**: Determining if the current brief is detailed enough to start the generation job.
*   **Handoff**: Preparing the final JSON payload for the `CompositiveExecutor`.

For details on the copilot's internal state machine and refinement logic, see [IdeaCopilotAgent](#7.3).

**Sources:** [apps/novelclaw/agents/idea_copilot_agent.py:45-120](), [apps/novelclaw/local_web_portal/app/main.py:28-38]()

---

