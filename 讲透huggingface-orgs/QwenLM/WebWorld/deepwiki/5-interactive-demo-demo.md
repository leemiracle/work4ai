<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/WebWorld · page 5 Interactive Demo (demo/) · fetched 2026-11-18 -->

# Interactive Demo (demo/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/config.py](demo/config.py)
- [demo/demo.py](demo/demo.py)
- [demo/demo.zip](demo/demo.zip)

</details>



The `demo/` directory contains an interactive simulation environment where a LLM-based **Agent** interacts with a **World Model**. Unlike the batch evaluation framework, this subsystem is designed for real-time observation of multi-step web task execution. It simulates a browser environment by replacing a live browser engine with the WebWorld world model, allowing for rapid prototyping and visualization of agent trajectories.

## Overview of the Interaction Loop

The demo operates on a closed-loop execution cycle. In each step, the Agent receives the current accessibility tree (observation) and a goal, then decides on an action. The World Model then predicts the resulting state of the webpage based on that action.

### The Execution Flow
1.  **Initialization**: The system loads an initial accessibility tree from a predefined set of pages [demo/initial_states.py:1-18]().
2.  **Agent Decision**: The `LLMClient` sends a formatted prompt to the Agent model to obtain the next action [demo/demo.py:151-158]().
3.  **Terminal Detection**: The system checks if the Agent has issued a stop command or declared the task infeasible [demo/demo.py:184-196]().
4.  **World Model Prediction**: If the action is functional (e.g., `click`, `type`), the World Model predicts the new page state [demo/demo.py:228-243]().
5.  **Logging**: Every transition is recorded into an interactive HTML file for post-hoc analysis [demo/demo.py:122-131]().

For a detailed breakdown of the loop implementation and CLI usage, see [Demo Interaction Loop and Configuration (#5.1)](#).

### System Architecture: Code Entity Space
The following diagram maps the logical components of the demo to their respective code implementations.

```mermaid
graph TD
    subgraph "Interaction Loop (demo/demo.py)"
        RUN["run() function"]
        LOOP["Step Loop (for step in range)"]
    end

    subgraph "Agents & Models"
        AGENT["Agent (LLMClient)"]
        WM["World Model (LLMClient)"]
    end

    subgraph "State Management"
        CTX["WorldModelContext"]
        INIT["PAGES (initial_states.py)"]
    end

    subgraph "Utilities"
        PARSE["parser.py (parse_response)"]
        PROMPT["prompts.py (build_agent_prompt)"]
        LOGGER["TrajectoryLogger"]
    end

    RUN --> INIT
    RUN --> LOOP
    LOOP --> PROMPT
    PROMPT --> AGENT
    AGENT --> PARSE
    PARSE --> WM
    WM --> CTX
    LOOP --> LOGGER
```
**Sources:** [demo/demo.py:103-125](), [demo/demo.py:142-243](), [demo/initial_states.py:1-18]().

---

## Configuration and Setup

The demo is configured using a set of dataclasses defined in `demo/config.py`. These classes manage hyperparameters for both the Agent and the World Model, as well as global simulation settings like context window sizes.

| Class | Purpose | Key Fields |
| :--- | :--- | :--- |
| `AgentConfig` | Settings for the acting agent | `backend`, `model`, `temperature` [demo/config.py:6-10]() |
| `WorldModelConfig` | Settings for the simulator | `backend`, `model`, `max_tokens` [demo/config.py:13-17]() |
| `AppConfig` | Global simulation parameters | `max_steps`, `wm_context_window` [demo/config.py:20-26]() |

The demo supports various backends (e.g., `dashscope`, `dlc`, `openai`) by leveraging the unified serving layer [demo/demo.py:44-46]().

For more details on configuration and the initial state registry, see [Demo Interaction Loop and Configuration (#5.1)](#).

---

## Supporting Modules

The demo relies on several specialized modules to handle LLM communication, prompt engineering, and state history.

### Prompting and Parsing
The demo uses specific templates to guide the models. The Agent is provided with a history of past actions and observations to maintain context [demo/demo.py:151-156](). The `parser.py` module is then used to extract structured thoughts and actions from the raw LLM strings [demo/demo.py:165-171]().

### Context and Logging
*   **WorldModelContext**: Manages a sliding window of the interaction history to keep the World Model within its token limits [demo/world_model_context.py]().
*   **TrajectoryLogger**: Generates an HTML report of the session, including "Agent Reasoning" blocks and rendered accessibility trees [demo/demo.py:169-179]().

### Natural Language to Code Mapping
The following diagram illustrates how natural language concepts are transformed into code objects during a single step of the demo.

```mermaid
graph LR
    subgraph "Natural Language Space"
        GOAL("User Goal / Task")
        REASON("Agent Reasoning")
        ACTION("Browser Action")
        STATE("New Page State")
    end

    subgraph "Code Entity Space"
        P_BUILDER["build_agent_prompt()"]
        P_DATA["ParsedResponse.reasoning"]
        P_CONTENT["ParsedResponse.content"]
        WM_CALL["world_model.query()"]
        LOG["TrajectoryLogger.observation()"]
    end

    GOAL --> P_BUILDER
    REASON --> P_DATA
    ACTION --> P_CONTENT
    P_CONTENT --> WM_CALL
    WM_CALL --> STATE
    STATE --> LOG
```
**Sources:** [demo/demo.py:151-156](), [demo/parser.py:14-17](), [demo/demo.py:165-179](), [demo/demo.py:238-243]().

For details on these modules, see [Demo Supporting Modules (#5.2)](#).

---

