<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-AgentWorld · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/group_capybaras_flat.png](assets/group_capybaras_flat.png)
- [assets/logo.png](assets/logo.png)
- [assets/teaser.png](assets/teaser.png)

</details>



**Qwen-AgentWorld** is a native language world model designed to simulate complex agentic environments through long chain-of-thought reasoning. Unlike traditional models that treat world modeling as a post-hoc adaptation, Qwen-AgentWorld is trained from the Continual Pre-training (CPT) stage with environment modeling as its primary objective. It unifies seven heterogeneous interaction domains into a single MoE (Mixture-of-Experts) architecture, enabling high-fidelity simulation of everything from terminal interfaces to mobile operating systems.

The repository provides the official implementation, model weights (35B and 397B variants), and the **AgentWorldBench** evaluation framework to measure simulation accuracy across five critical dimensions.

### Core Objectives
*   **Native Simulation:** Environment modeling is baked into the model from the CPT stage onward [README.md:48-53]().
*   **Unified Action Space:** Supporting seven distinct domains (MCP, Search, Terminal, SWE, Android, Web, and OS) within a single model [README.md:52-52]().
*   **Agent Foundation:** Serving as a "warm-up" environment for training agents via Simulation Reinforcement Learning (Sim RL) [README.md:55-55]().

---

### System Architecture and Training

Qwen-AgentWorld utilizes a three-stage training pipeline to achieve high simulation fidelity. It begins with **CPT** to inject environment-specific knowledge, followed by **SFT** to activate next-state prediction reasoning, and concludes with **RL** to sharpen the model's adherence to real-world interaction trajectories.

The following diagram illustrates how the natural language requests are mapped to specific system components and model entities within the codebase.

#### From Language to Environment Simulation
```mermaid
graph TD
    User["User Request (Natural Language)"] --> PromptManager["System Prompt Construction"]
    PromptManager --> MoE_Model["Qwen-AgentWorld MoE Model"]
    
    subgraph "Code Entity Space (Inference & Logic)"
        MoE_Model --> |"35B-A3B / 397B-A17B"| Weights["Model Weights (HuggingFace/ModelScope)"]
        MoE_Model --> |"Long CoT"| Reasoning["Chain-of-Thought Reasoning"]
    end

    subgraph "Natural Language World Model (NLWM)"
        Reasoning --> Terminal["Terminal Simulation"]
        Reasoning --> Android["Android UI Simulation"]
        Reasoning --> SWE["SWE Code Environment"]
        Reasoning --> OtherDomains["MCP, Search, Web, OS"]
    end

    Terminal -.-> |"Refers to"| TP["prompts/terminal/system_prompt.txt"]
    Android -.-> |"Refers to"| AP["prompts/android/system_prompt.txt"]
    SWE -.-> |"Refers to"| SP["prompts/swe/system_prompt.txt"]

    style MoE_Model stroke-width:2px
    style Reasoning stroke-dasharray: 5 5
```
**Sources:** [README.md:48-56](), [README.md:32-33]().

For details on the MoE architecture and the three-stage training pipeline, see [Architecture and Training Pipeline](#1.1).

---

### Supported Domains

The model supports seven unified domains, each governed by a specific system prompt that defines its action space, observation format, and behavioral constraints.

| Domain | Description | Key Code Entity (System Prompt) |
| :--- | :--- | :--- |
| **Terminal** | Bash/Shell simulation with keystroke-level fidelity. | `prompts/terminal/system_prompt.txt` |
| **SWE** | Software Engineering environment for code editing and linting. | `prompts/swe/system_prompt.txt` |
| **Android** | Mobile UI interaction and XML-based view hierarchies. | `prompts/android/system_prompt.txt` |
| **Search** | Web search engine simulation and fact retrieval. | `prompts/search/system_prompt.txt` |
| **MCP** | Model Context Protocol for tool-calling standardization. | `prompts/mcp/system_prompt.txt` |
| **Web** | Browser simulation including DOM manipulation. | `prompts/web/system_prompt.txt` |
| **OS** | Operating System level multi-tool orchestration. | `prompts/os/system_prompt.txt` |

**Sources:** [README.md:48-52](), [README.md:65-80]().

For a deep dive into the unique characteristics of each environment, see [Supported Domains](#1.2).

---

### Repository Organization and Evaluation

The repository is structured to facilitate both the deployment of the world model and the evaluation of other models using the **AgentWorldBench** framework.

#### Evaluation Workflow and Code Association
```mermaid
graph LR
    subgraph "Evaluation CLI"
        CLI["eval.py"] --> |"Subcommand: infer"| Infer["Inference Engine (vLLM/SGLang)"]
        CLI --> |"Subcommand: judge"| Judge["Judge Engine (OpenAI API)"]
        CLI --> |"Subcommand: score"| Scorer["Result Aggregator"]
    end

    subgraph "Data & Configuration"
        Config["task_configs.py"] --> |"Defines"| TaskDict["TASK_CONFIGS"]
        Parser["output_parser.py"] --> |"Cleans"| RawOutput["Model Generation"]
        JudgeParser["judge_parser.py"] --> |"Extracts"| Scores["1-5 Scale Metrics"]
    end

    Infer --> RawOutput
    RawOutput --> Judge
    Judge --> JudgeParser
    JudgeParser --> Scorer

    style CLI stroke-width:2px
```
**Sources:** [README.md:33-37]().

For instructions on loading the model and setting up your environment, see [Getting Started: Inference and Deployment](#1.3).

### Repository Structure
*   `prompts/`: Contains the `system_prompt.txt` and `judge_system_prompt.txt` for all seven domains.
*   `assets/`: Visual documentation and benchmark result visualizations.
*   `README.md`: High-level project summary and performance benchmarks.

**Next Steps:**
*   To understand the underlying model mechanics, visit [Architecture and Training Pipeline](#1.1).
*   To explore specific environment behaviors, visit [Supported Domains](#1.2).
*   To run your first simulation, visit [Getting Started: Inference and Deployment](#1.3).

---

