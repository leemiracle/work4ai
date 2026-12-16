<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/reasoning-bank · page 5 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WebArena/agents/legacy/agent.py](WebArena/agents/legacy/agent.py)
- [WebArena/autoeval/evaluator.py](WebArena/autoeval/evaluator.py)
- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [WebArena/memory_management.py](WebArena/memory_management.py)
- [WebArena/prompts/memory_instruction.py](WebArena/prompts/memory_instruction.py)
- [third_party/src/minisweagent/agents/default.py](third_party/src/minisweagent/agents/default.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)
- [third_party/src/minisweagent/models/litellm_model.py](third_party/src/minisweagent/models/litellm_model.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used in ReasoningBank. It serves as a technical reference for engineers to understand the implementation details and data flow across the `WebArena` and `SWE-Bench` domains.

## Core Concepts

### Reasoning Memory
A structured storage mechanism that captures insights from agent trajectories. Unlike simple action logs, Reasoning Memory contains high-level reflections on why certain actions succeeded or failed. In the codebase, this is often represented as a collection of "Memory Items" containing a Title, Description, and Content [WebArena/prompts/memory_instruction.py:32-36]().

### Self-Evolving Loop
The iterative process where an agent:
1. Generates a trajectory (a sequence of observations and actions) [WebArena/induce_memory.py:47-68]().
2. Evaluates the trajectory using an LLM-as-a-judge [WebArena/autoeval/evaluator.py:26-34]().
3. Induces memory items from the trajectory based on the evaluation result [WebArena/induce_memory.py:159-175]().
4. Uses retrieved memories to inform future task execution by injecting them into the system prompt [third_party/src/minisweagent/agents/default.py:75-82]().

### Memory-Aware Test-Time Scaling
An extension of the self-evolving loop where multiple trajectories are generated for a single task. The system then uses "self-contrast reasoning" to compare successful and failed attempts, inducing more robust memories (e.g., `PARALLEL_SI`) or complex action workflows (`PARALLEL_AWM_SI`) [WebArena/prompts/memory_instruction.py:63-130]().

---

## Technical Terms & Components

### Agent Implementation
| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `DefaultAgent` | The base class for SWE-Bench agents, managing the `query` -> `parse_action` -> `execute_action` loop. | [third_party/src/minisweagent/agents/default.py:56]() |
| `GenericAgent` | A legacy agent for WebArena that uses a complex dynamic prompting system and supports vision. | [WebArena/agents/legacy/agent.py:46]() |
| `Action Space` | The set of allowed actions (e.g., `bid` for element IDs, `coord` for mouse coordinates). | [WebArena/agents/legacy/agent.py:84]() |
| `Trajectory` | A record of agent reasoning (`<think>`) and actions (`<action>`) extracted from step files or logs. | [WebArena/induce_memory.py:70-76]() |

### Memory Management
| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `select_memory` | Function that retrieves top-N relevant memories from a bank based on embedding similarity. | [WebArena/memory_management.py:138]() |
| `screening` | The process of computing similarity between a task query and cached embeddings (Gemini or Qwen). | [WebArena/memory_management.py:172]() |
| `Memory Induction` | The process of transforming a raw trajectory into structured "Memory Items" using specific prompts. | [WebArena/induce_memory.py:159-166]() |
| `get_embeddings` | Utility to generate vector representations for memory items using `gemini-embedding-001`. | [WebArena/memory_management.py:41]() |

### Evaluation & Infrastructure
| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `Evaluator` | Orchestrates trajectory evaluation using text or vision-based LLM clients. | [WebArena/autoeval/evaluator.py:21]() |
| `LitellmModel` | A provider-agnostic wrapper (using `litellm.completion`) for LLM calls with cost tracking and retries. | [third_party/src/minisweagent/models/litellm_model.py:29]() |
| `one_step_chat` | Standardized method in LLM clients to perform a single turn of interaction with a system message. | [WebArena/induce_memory.py:164]() |

---

## System Architecture Diagrams

### From Task to Memory: Code Entity Space
This diagram maps the flow of data from a raw task statement to the final induced memory stored in the Reasoning Bank.

```mermaid
graph TD
    subgraph "Task Execution (SWE-Bench)"
        A["Task Query"] --> B["DefaultAgent.run()"]
        B --> C["DefaultAgent.step()"]
        C --> D["LitellmModel.query()"]
        C --> E["Environment.execute()"]
    end

    subgraph "Memory Induction (induce_memory.py)"
        F["Trajectory (Log/PKL)"] --> G["extract_think_and_action()"]
        G --> H["format_trajectory()"]
        H --> I["llm_generate() / one_step_chat()"]
        I -- "Uses SUCCESSFUL_SI / FAILED_SI" --> J["Memory Item"]
    end

    subgraph "Storage & Retrieval"
        J --> K["reasoning_bank (.jsonl)"]
        K --> L["embeddings.jsonl"]
        L -- "select_memory()" --> B
    end

    E --> F
    D --> F
```
**Sources:** [third_party/src/minisweagent/agents/default.py:71-109](), [WebArena/induce_memory.py:47-76](), [WebArena/memory_management.py:138-170]()

### WebArena Autoeval Data Flow
This diagram illustrates how the `Evaluator` processes trajectories to determine task status.

```mermaid
graph LR
    subgraph "Data Preparation"
        Traj["Trajectory Folder"] --> Ext["extract_think_and_action()"]
        Ext --> Hist["Action History String"]
    end

    subgraph "Evaluator.__call__"
        Hist --> Judge["eval_text() / eval_vision()"]
        Intent["config['intent']"] --> Judge
        Judge --> Prompt["build_text_eval_prompt()"]
    end

    subgraph "LLM Judgment"
        Prompt --> LLM["one_step_chat()"]
        LLM --> Out["Raw Response"]
        Out --> Status["extract_content()"]
    end

    subgraph "Results"
        Status --> S1["msg_dict['status']"]
        Status --> S2["msg_dict['thoughts']"]
    end
```
**Sources:** [WebArena/autoeval/evaluator.py:26-98](), [WebArena/induce_memory.py:47-68]()

---

## Prompt Template Reference

The system relies on specialized instructions to guide the LLM through different phases of the self-evolving loop.

| Prompt Constant | Purpose | Implementation |
| :--- | :--- | :--- |
| `SUCCESSFUL_SI` | Summarizes insights from a successful task (max 3 items). | [WebArena/prompts/memory_instruction.py:15]() |
| `FAILED_SI` | Reflects on mistakes and lessons learned from failures. | [WebArena/prompts/memory_instruction.py:39]() |
| `PARALLEL_SI` | Performs "self-contrast reasoning" across multiple trials. | [WebArena/prompts/memory_instruction.py:63]() |
| `PARALLEL_AWM_SI` | Extracts multi-step "Action Workflows" from multiple trajectories. | [WebArena/prompts/memory_instruction.py:92]() |
| `SEQUENTIAL_PROMPT` | Triggers the agent to re-examine its previous trajectory for errors. | [WebArena/prompts/memory_instruction.py:132]() |
| `AWM_INSTRUCTION` | Instructions for general Action Workflow Modeling. | [WebArena/prompts/memory_instruction.py:144]() |

**Sources:** [WebArena/prompts/memory_instruction.py:15-144]()

---

## Agent Configuration & State

### DefaultAgent State
*   `messages`: A list of message dictionaries (role/content) representing the conversation history [third_party/src/minisweagent/agents/default.py:59]().
*   `extra_template_vars`: Dictionary used for Jinja2 template rendering, including the current task and retrieved memory [third_party/src/minisweagent/agents/default.py:62]().

### GenericAgent (WebArena) Components
*   `obs_preprocessor`: Augments raw observations with `dom_txt` and `axtree_txt` representations [WebArena/agents/legacy/agent.py:48-71]().
*   `fit_tokens`: A utility used to ensure the `MainPrompt` fits within the model's token budget [WebArena/agents/legacy/agent.py:124-128]().
*   `max_retry`: The number of times the agent will attempt to recover from `ParseError` during action selection [WebArena/agents/legacy/agent.py:38]().

**Sources:** [third_party/src/minisweagent/agents/default.py:56-82](), [WebArena/agents/legacy/agent.py:34-128]()