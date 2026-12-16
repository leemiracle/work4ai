<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/WebWorld · page 1 WebWorld Overview · fetched 2026-11-18 -->

# WebWorld Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/inference_case.png](assets/inference_case.png)
- [assets/overview.png](assets/overview.png)

</details>



**WebWorld** is a large-scale browser simulator and world model series designed to address the data scarcity and safety risks associated with training web agents in real-world environments [README.md:14-16](). By modeling web dynamics at scale, WebWorld allows agents to generalize across diverse web interfaces through simulated interaction trajectories rather than live network requests [README.md:16-17]().

## System Purpose and Capabilities

WebWorld serves as a "world model" for the web, predicting the next state of a browser given a current state and a specific action [README.md:101-124]().

*   **Large-Scale Simulation**: Trained on over 1M real-world web interaction trajectories [README.md:20]().
*   **Long-Horizon Tracking**: Supports multi-turn simulations exceeding 30 steps while maintaining state consistency [README.md:21]().
*   **Multi-Format Support**: Capable of predicting states in Accessibility (A11y) Trees, HTML, XML, Markdown, and natural language [README.md:22]().
*   **Causal Reasoning**: Utilizes a two-stage training curriculum to first inject web dynamics and then activate explicit causal reasoning [README.md:23]().

## Subsystems Overview

The codebase is organized into two primary functional areas: evaluation and interaction.

### 1. WebWorld-Bench (Evaluation)
The intrinsic evaluation framework measures the model's accuracy as a simulator. It uses two primary metrics:
*   **Factuality Score**: Evaluates the functional correctness of predicted state transitions [README.md:39]().
*   **Web Turing Score**: Measures perceptual realism through adversarial discrimination [README.md:39]().

### 2. Interactive Demo
The demo subsystem simulates a closed-loop interaction between an **Agent** (decision-maker) and the **WebWorld Model** (the environment) [README.md:91-93](). This allows users to observe agent navigation without a live internet connection.

### System Architecture Diagram
The following diagram illustrates the relationship between the evaluation pipeline, the interactive demo, and the underlying model backends.

**WebWorld System Architecture**
```mermaid
graph TD
    subgraph "Evaluation_Layer"
        [core/pipeline.py] --> [core/runner.py]
        [core/runner.py] --> [core/evaluation.py]
    end

    subgraph "Interaction_Layer"
        [demo/demo.py] --> [demo/llm_client.py]
        [demo/demo.py] --> [demo/world_model_context.py]
    end

    subgraph "Model_Serving_Layer"
        [core/serve/unified_api.py] --> [core/serve/huggingface.py]
        [core/serve/unified_api.py] --> [core/serve/oai.py]
        [core/serve/unified_api.py] --> [core/serve/dlc.py]
        [core/serve/unified_api.py] --> [core/serve/dashscope.py]
    end

    [core/runner.py] -- "calls" --> [core/serve/unified_api.py]
    [demo/llm_client.py] -- "calls" --> [core/serve/unified_api.py]
```
Sources: [README.md:89-96](), [core/serve/unified_api.py:1-10]().

## Model Variants

WebWorld provides a family of models based on the Qwen3 architecture, varying in parameter count to balance simulation fidelity and inference speed [README.md:27-31]().

| Model | Base Architecture | Parameters |
| :--- | :--- | :--- |
| `WebWorld-8B` | Qwen3-8B | 8 Billion |
| `WebWorld-14B` | Qwen3-14B | 14 Billion |
| `WebWorld-32B` | Qwen3-32B | 32 Billion |

For detailed information on the training process and architecture, see [Model Architecture and Training](#1.2).

## Core Concepts and Data Flow

The system bridges the gap between natural language instructions and code-based web representations (like the A11y tree).

**Prompt to Prediction Data Flow**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        A["User Query / Task"]
        B["System Prompt"]
    end

    subgraph "Code_Entity_Space"
        C["current_state (A11y/HTML)"]
        D["action (click/type/scroll)"]
        E["WebWorldModelTask.generate_prompt"]
        F["unified_call"]
        G["Predicted next_state"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
```
Sources: [README.md:106-125](), [core/serve/unified_api.py:1-5]().

## Getting Started and Further Reading

To begin using WebWorld, you must install dependencies and extract the evaluation data [README.md:80-85]().

*   **[Getting Started](#1.1)**: Detailed setup instructions, environment variables, and execution guides for `main.py` and `demo.py`.
*   **[Model Architecture and Training](#1.2)**: Deep dive into the Qwen3-based variants and the two-stage training curriculum.
*   **[Configuration System](#2)**: Explanation of `global_config.yaml`, `task_config.yaml`, and `model_config.yaml`.
*   **[Core Evaluation Framework](#3)**: Details on the `Pipeline`, `TaskRunner`, and metric calculation logic.
*   **[Interactive Demo (demo/)](#5)**: How the agent-world simulation loop is implemented in the `demo/` directory.

Sources: [README.md:80-98]().

---

