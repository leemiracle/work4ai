<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/WebWorld · page 7 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/global_config.yaml](config/global_config.yaml)
- [core/pipeline.py](core/pipeline.py)
- [core/serve/unified_api.py](core/serve/unified_api.py)
- [core/tasks/web_wm.py](core/tasks/web_wm.py)
- [demo/world_model_context.py](demo/world_model_context.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the WebWorld project. It serves as a technical reference for engineers onboarding to the browser simulator and evaluation framework.

## Core Concepts

### World Model
In the context of WebWorld, a **World Model** is a large language model trained to simulate the state transitions of a web browser. Given a current page state (e.g., A11y Tree, HTML) and an agent action (e.g., `click [15]`), the model predicts the subsequent state of the page [README.md:14-24]().

### A11y Tree (Accessibility Tree)
The primary state representation used by WebWorld. It is a simplified version of the DOM tree that focuses on interactive elements, labels, and roles, making it more token-efficient for LLMs than raw HTML [README.md:126-170]().

### Web2NAL
A specific data format and task category where "NAL" stands for **Natural Language**. In these tasks, the model predicts or describes state changes using natural language instead of structured markup [core/tasks/web_wm.py:90-94]().

## Evaluation Metrics

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Factuality Score** | Measures the functional correctness of state transitions. It uses an LLM judge to determine if the predicted state logically follows the action. | [core/tasks/web_wm.py:22-25]() |
| **Web Turing Score** | Measures perceptual realism. It is calculated via **Plausibility Score**, an adversarial A/B test where the model must distinguish a real state from a hallucinated one. | [README.md:37-40]() |
| **Action Effect Accuracy** | The internal metric name (`action_effect_accuracy_score`) used to track Factuality. | [core/tasks/web_wm.py:22]() |

**Sources:** [README.md:37-50](), [core/tasks/web_wm.py:21-25]()

## System Components

### Unified API
A centralized abstraction layer that decouples the evaluation logic from specific LLM providers. It handles dispatching requests to different backends like OpenAI, DashScope, or local vLLM instances [core/serve/unified_api.py:49-88]().

### TaskRunner
The execution engine for a single evaluation sample. It handles the lifecycle of generating a prompt, calling the model, and invoking the evaluation metric for that specific sample [core/runner.py:8-15]().

### Pipeline
The high-level orchestrator that manages multi-threaded execution across all selected tasks. It handles state persistence using `.infer.log` and `.eval.log` files to support resuming interrupted runs [core/pipeline.py:16-30]().

### Sliding Window (Context Management)
A technique used in the interactive demo to maintain long-horizon simulations (30+ steps). When the token limit is approached, the `WorldModelContext` trims the history by collapsing the earliest state-action pair into a new "initial" state [demo/world_model_context.py:48-77]().

## Technical Diagrams

### Model Interaction Flow
The following diagram illustrates how the `Pipeline` coordinates with the `TaskRunner` and `Unified API` to process evaluation data.

**Data Flow: From Config to Result**
```mermaid
graph TD
    subgraph "Configuration Space"
        GC["global_config.yaml"]
        TC["task_config.yaml"]
        MC["model_config.yaml"]
    end

    subgraph "Execution Space (core/pipeline.py)"
        P["class Pipeline"]
        TR["class TaskRunner"]
    end

    subgraph "Service Space (core/serve/)"
        UA["unified_call()"]
        BD["Backend Drivers (oai.py, dlc.py, etc.)"]
    end

    GC --> P
    TC --> P
    MC --> P
    P -- "instantiates" --> TR
    TR -- "calls" --> UA
    UA -- "dispatches" --> BD
    BD -- "returns response" --> TR
    TR -- "updates" --> P
    P -- "writes to" --> LOG[".infer.log / .eval.log"]
```
**Sources:** [core/pipeline.py:16-40](), [core/runner.py:8-15](), [core/serve/unified_api.py:49-81](), [config/global_config.yaml:1-10]()

### Demo Interaction Loop
This diagram maps the natural language concepts of "Agent" and "World" to their specific code implementations in the `demo/` directory.

**Interaction Loop: Natural Language to Code Entities**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["Agent (Decision Maker)"]
        W["World (Environment Simulator)"]
        C["Context (Memory)"]
    end

    subgraph "Code Entity Space"
        AC["demo/demo.py: AgentConfig"]
        LLMC["demo/llm_client.py: LLMClient"]
        WMC["demo/world_model_context.py: WorldModelContext"]
        UA_CALL["core/serve/unified_api.py: unified_call"]
    end

    A <==> AC
    A -- "requests action" --> LLMC
    W <==> UA_CALL
    C <==> WMC
    
    LLMC -- "uses" --> UA_CALL
    WMC -- "manages window" --> LLMC
```
**Sources:** [demo/world_model_context.py:8-25](), [core/serve/unified_api.py:49-63](), [README.md:91-97]()

## File Suffixes & Logging

*   `.infer.log`: An append-only JSONL file where raw model responses are stored during the inference phase [core/pipeline.py:24-25]().
*   `.eval.log`: An append-only JSONL file where the results of the LLM judge or lexical matching are stored [core/pipeline.py:27-28]().
*   `data.tar.gz`: The compressed archive containing the evaluation datasets (JSON/JSONL) for the nine benchmark categories [README.md:80-85]().

**Sources:** [core/pipeline.py:24-28](), [README.md:80-85]()