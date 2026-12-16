<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · extra page VitaBench (Interactive Task Evaluation) · fetched 2026-11-22 -->

# VitaBench (Interactive Task Evaluation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



VitaBench is a comprehensive evaluation framework designed to assess the interactive capabilities of agents across complex, multi-turn service domains. It features a high-fidelity simulation environment with 66 specialized tools and a rubric-based sliding window evaluator to measure task success in delivery, in-store, and OTA (Online Travel Agency) scenarios.

## Overview and Architecture

VitaBench operates as a dual-agent simulation where a **User Simulator** interacts with the **Target Agent** (e.g., Agents-A1) to complete specific tasks. The environment provides a rich set of tools that allow the agent to query databases, manage orders, and process transactions.

### Data Flow and System Components

The evaluation process follows a structured pipeline from configuration loading to rubric-based judging.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskJSON["task.json (Task Descriptions)"]
        UserSim["User Simulator (LLM)"]
        Evaluator["Rubric Evaluator (LLM)"]
    end

    subgraph "Code Entity Space"
        Config["models.yaml (Model Configs)"]
        VitaRunner["run_vita.sh (Entrypoint)"]
        Environment["Vita Environment (66 Tools)"]
        ModelWrapper["src/vita/models.py"]
    end

    VitaRunner --> Config
    VitaRunner --> TaskJSON
    UserSim <-- "Dialogue" --> ModelWrapper
    ModelWrapper -- "Tool Calls" --> Environment
    Environment -- "Observation" --> ModelWrapper
    ModelWrapper --> Evaluator
    Evaluator -- "Final Score" --> Results["Evaluation Metrics"]
```

Sources: [evaluation/Tools/README.md:201-216](), [evaluation/Tools/README.md:230-238]()

## Domain and Tool Environment

VitaBench evaluates agents across three primary service domains, supported by a unified toolset.

| Domain | Description | Example Tasks |
| :--- | :--- | :--- |
| **Delivery** | Food and package logistics | Tracking orders, modifying delivery addresses, handling refunds. |
| **In-store** | Physical retail assistance | Inventory checks, membership management, in-store navigation. |
| **OTA** | Online Travel Agency | Flight bookings, hotel cancellations, itinerary adjustments. |

### Tool Integration
The environment provides **66 tools** that the agent must invoke using standard tool-calling protocols. These tools interface with simulated backends for:
*   **User Management:** Fetching profile details and membership status.
*   **Order Management:** Creating, updating, and canceling service requests.
*   **Search & Retrieval:** Querying product catalogs, flight schedules, or store locations.

Sources: [evaluation/Tools/README.md:243-245](), [evaluation/Tools/README.md:1-16]()

## Configuration and Implementation

VitaBench uses a YAML-based configuration system to manage different LLM providers for the agent, user simulator, and evaluator.

### Model Configuration (`models.yaml`)
Models are defined in `src/vita/models.yaml` (templated from `models_example.yaml`). This file specifies the API base URLs, keys, and specific parameters for each model entity.

```mermaid
classDiagram
    class VitaModelConfig {
        +String model_name
        +String api_base
        +String api_key
        +Float temperature
    }
    class VitaRunner {
        +VITA_DOMAIN
        +VITA_LANGUAGE
        +VITA_NUM_TASKS
        +run()
    }
    VitaRunner --> VitaModelConfig : loads via VITA_MODEL_CONFIG_PATH
```

### Key Execution Variables
The framework relies on environment variables to control the evaluation scope:
*   `MODEL`: The target agent being evaluated (e.g., `Agents-A1`).
*   `USER_MODEL`: The LLM driving the user simulation (defaults to `deepseek-v3.2`).
*   `EVALUATOR_MODEL`: The LLM responsible for rubric-based scoring (defaults to `deepseek-v3.2`).
*   `VITA_DOMAIN`: Comma-separated list of domains (`delivery,instore,ota`).

Sources: [evaluation/Tools/README.md:50-57](), [evaluation/Tools/README.md:203-208](), [evaluation/Tools/README.md:233-238]()

## Evaluation Protocol

VitaBench utilizes a **rubric-based sliding window evaluator**. Unlike simple string matching, the evaluator analyzes the entire interaction trace against a set of task-specific rubrics.

1.  **Interaction:** The Target Agent and User Simulator engage in a multi-turn dialogue until the task is completed or the turn limit is reached.
2.  **Trace Logging:** All tool calls, observations, and dialogue turns are recorded.
3.  **Rubric Scoring:** The `EVALUATOR_MODEL` reviews the logs. It checks for:
    *   **Goal Completion:** Did the agent fulfill the user's primary request?
    *   **Constraint Adherence:** Did the agent follow domain-specific rules (e.g., verifying identity before a refund)?
    *   **Tool Accuracy:** Were the correct tools used with valid parameters?

Sources: [evaluation/Tools/README.md:16-17](), [evaluation/Tools/README.md:235-236]()

## Execution Commands

### Installation
VitaBench requires a dedicated environment due to its specific tool dependencies.

```bash
cd evaluation/Tools/vita
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp src/vita/models_example.yaml src/vita/models.yaml
# Edit src/vita/models.yaml with provider details
```

### Running Evaluation
The wrapper script `run_vita.sh` orchestrates the process.

```bash
# Set configuration paths
export VITA_MODEL_CONFIG_PATH="$PWD/src/vita/models.yaml"
export MODEL=Agents-A1
export USER_MODEL=deepseek-v3.2
export EVALUATOR_MODEL=deepseek-v3.2

# Execute full evaluation across all domains
../scripts/run_vita.sh
```

Sources: [evaluation/Tools/README.md:209-216](), [evaluation/Tools/README.md:233-238]()

---

