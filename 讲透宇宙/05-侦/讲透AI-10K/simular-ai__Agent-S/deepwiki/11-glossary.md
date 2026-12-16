<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gui_agents/s2/agents/agent_s.py](gui_agents/s2/agents/agent_s.py)
- [gui_agents/s2/agents/grounding.py](gui_agents/s2/agents/grounding.py)
- [gui_agents/s2/core/engine.py](gui_agents/s2/core/engine.py)
- [gui_agents/s2/core/mllm.py](gui_agents/s2/core/mllm.py)
- [gui_agents/s3/agents/worker.py](gui_agents/s3/agents/worker.py)
- [images/s3_results_new.png](images/s3_results_new.png)
- [models.md](models.md)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for an onboarding engineer working with the Agent-S framework.

## Core Concepts

### Agent-Computer Interface (ACI)
The ACI is the abstraction layer that translates high-level agent intents into low-level OS interactions. Unlike a standard API, the ACI provides primitives that mimic human interaction (e.g., "click the 'Save' button") rather than programmatic function calls.
*   **Implementation**: Defined in the `ACI` base class [gui_agents/s2/agents/grounding.py:19-22]() and specialized in `OSWorldACI` [gui_agents/s2/agents/grounding.py:159-167]().
*   **Action Primitives**: Methods decorated with `@agent_action` [gui_agents/s2/agents/grounding.py:25-27]() such as `click`, `type`, and `scroll`.

### Grounding
The process of mapping a natural language description of a UI element (a "referring expression") to specific pixel coordinates on the screen.
*   **Visual Grounding**: Uses models like UI-TARS to find coordinates [gui_agents/s2/agents/grounding.py:194-209]().
*   **Text Grounding**: Uses OCR (Tesseract) and LLMs to locate specific text spans [gui_agents/s2/agents/grounding.py:188-192]().

### LMM Engine
The `LMMEngine` is a provider-agnostic abstraction for Multimodal Large Language Models. It handles the nuances of different API providers (OpenAI, Anthropic, Gemini, etc.).
*   **Base Class**: `LMMEngine` [gui_agents/s2/core/engine.py:18-19]().
*   **Specializations**: `LMMEngineOpenAI` [gui_agents/s2/core/engine.py:150-153](), `LMMEngineAnthropic` [gui_agents/s2/core/engine.py:188-191](), and others.

---

## Architectural Entities

### Worker
In both AgentS2 and AgentS3, the Worker is the execution unit. It observes the current state, receives an instruction, and generates the next action.
*   **AgentS3 Worker**: Uses a simplified loop with optional reflection [gui_agents/s3/agents/worker.py:24-32]().
*   **AgentS2 Worker**: Acts as a subtask executor managed by a hierarchical planner [gui_agents/s2/agents/agent_s.py:184-189]().

### Manager (Planner)
Exclusive to the AgentS2 architecture, the Manager decomposes a complex task into a Directed Acyclic Graph (DAG) of subtasks.
*   **Implementation**: `Manager` class [gui_agents/s2/agents/agent_s.py:176-183]().

### Trajectory
A sequence of observations (screenshots), thoughts, and actions taken by the agent during a task.
*   **Management**: Handled via `worker_history` and `screenshot_inputs` in the Worker [gui_agents/s3/agents/worker.py:85-88]().

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **bBoN** | Behavior Best-of-N. A technique for evaluating multiple trajectories and selecting the best outcome. | [README.md:94-96]() |
| **Accessibility Tree** | A structural representation of the UI elements provided by the OS, used primarily by AgentS1. | [gui_agents/s2/agents/agent_s.py:30-31]() |
| **Procedural Memory** | Pre-defined prompt templates and "best practice" instructions for the agent. | [gui_agents/s2/memory/procedural_memory.py:11-11]() |
| **Thinking Response** | LLM outputs that include internal reasoning (e.g., Claude's `<thought>` tags). | [gui_agents/s3/utils/common_utils.py:13-13]() |
| **Embedding Engine** | Used to convert text into vectors for semantic search in the Knowledge Base. | [gui_agents/s2/core/engine.py:22-27]() |

---

## Data Flow Diagrams

### From Natural Language to Action Execution
This diagram bridges the gap between a user's natural language request and the final code executed on the system.

Title: Agent Action Generation Flow
```mermaid
graph TD
    User["User Instruction"] --> Worker["Worker.generate_next_action()"]
    Worker --> Generator["generator_agent (LMMAgent)"]
    Generator --> RefExpr["Referring Expression (e.g., 'click the search bar')"]
    RefExpr --> Grounding["OSWorldACI.generate_coords()"]
    Grounding --> GroundingModel["UI-TARS / LMMEngine"]
    GroundingModel --> Coords["Screen Coordinates (x, y)"]
    Coords --> PyAutoGUI["create_pyautogui_code()"]
    PyAutoGUI --> OS["OS Execution (PyAutoGUI)"]
```
Sources: [gui_agents/s3/agents/worker.py:178-180](), [gui_agents/s2/agents/grounding.py:194-206](), [gui_agents/s3/utils/common_utils.py:14-15]()

### Knowledge Base Retrieval Flow
This diagram shows how natural language tasks interact with the semantic memory system.

Title: Knowledge Base Semantic Search
```mermaid
graph TD
    Subtask["Current Subtask (Text)"] --> Embedder["EmbeddingEngine.get_embeddings()"]
    Embedder --> QueryVec["Query Vector"]
    QueryVec --> KB["Local Knowledge Base (JSON/Vector)"]
    KB --> Retrieval["OpenAI/Gemini/Azure Embedding Engine"]
    Retrieval --> Context["Relevant Past Experiences"]
    Context --> Planner["Manager / Worker Prompt"]
```
Sources: [gui_agents/s2/agents/agent_s.py:162-170](), [gui_agents/s2/core/engine.py:45-53](), [gui_agents/s2/agents/agent_s.py:134-137]()

---

## Abbreviations

*   **LMM**: Large Multimodal Model (an LLM that can process images).
*   **SOTA**: State of the Art.
*   **KB**: Knowledge Base.
*   **DAG**: Directed Acyclic Graph (used for planning in S2).
*   **OCR**: Optical Character Recognition (used in text grounding).

Sources: [README.md:1-118](), [gui_agents/s2/core/engine.py:18-201](), [gui_agents/s2/core/mllm.py:17-184](), [gui_agents/s2/agents/agent_s.py:21-189](), [gui_agents/s2/agents/grounding.py:19-209](), [gui_agents/s3/agents/worker.py:24-176](), [models.md:1-72]()