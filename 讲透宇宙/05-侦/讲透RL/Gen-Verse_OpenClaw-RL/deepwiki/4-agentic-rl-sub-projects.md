<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 4 Agentic RL Sub-Projects · fetched 2026-11-13 -->

# Agentic RL Sub-Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page provides a high-level overview of the domain-specific Reinforcement Learning (RL) training sub-projects within the OpenClaw-RL repository. These projects leverage the `slime` training framework as their backbone to train specialized agents for complex, multi-step reasoning and environment interaction tasks.

The sub-projects are categorized by their interaction domains: graphical user interfaces, software engineering environments, command-line interfaces, and tool-augmented mathematical reasoning.

### Sub-Project Ecosystem

The following diagram illustrates how the different sub-projects interface with the core `slime` framework and their respective environment abstractions.

**Sub-Project Architecture Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (Training Backbone)"
        SLIME["slime Framework"]
        MEG["Megatron-LM Actor"]
        SGL["SGLang Rollout"]
    end

    subgraph "Agentic RL Sub-Projects"
        GUI["GUI-RL"]
        SWE["SWE-RL"]
        TERM["Terminal-RL"]
        TOOL["ToolCall-RL"]
    end

    subgraph "Environment Entities"
        VM["Flask VM Pool Server"]
        DOCKER["Docker/ECS Container"]
        SANDBOX["PythonSandbox"]
    end

    GUI -->|Uses| SLIME
    SWE -->|Uses| SLIME
    TERM -->|Uses| SLIME
    TOOL -->|Uses| SLIME

    GUI --> VM
    SWE --> DOCKER
    TERM --> DOCKER
    TOOL --> SANDBOX

    SLIME --> MEG
    SLIME --> SGL
```
Sources: [LICENSE:1-135]()

---

### GUI-RL: Desktop GUI Agent Training
GUI-RL focuses on training Vision-Language Models (VLMs), specifically architectures like Qwen3-VL, to navigate and operate desktop operating systems. The system captures screenshots, processes them through the VLM, and outputs `pyautogui` commands to interact with the environment. It utilizes a Flask-based **Env Pool Server** to manage the lifecycle of virtual machines across various cloud providers (AWS, Aliyun, Volcengine).

**Key Features:**
*   **OSWorld Evaluators:** Integration with benchmark suites for desktop automation.
*   **Operating Modes:** Supports evaluation-only, GRPO RL, and PRM+RL.
*   **Infrastructure:** Automated VM lifecycle management for scaling training rollouts.

For details, see [GUI-RL: Desktop GUI Agent Training](#4.1).

---

### SWE-RL: Software Engineering Agent Training
SWE-RL is designed for training agents to solve real-world software engineering issues, primarily targeting the **SWE-Bench** benchmark. It employs a Docker-based environment where agents can explore codebases, run tests, and submit patches. The architecture features an ECS execution server and a specialized `mini-swe-agent` for efficient trajectory generation.

**Key Features:**
*   **Trajectory Loop:** Managed via `generate_with_swe_remote.py`.
*   **Step-wise Evaluation:** Integration with Process Reward Models (PRM) to score intermediate coding steps.
*   **Distributed Training:** Support for multi-node training scripts to handle large-scale codebase exploration.

For details, see [SWE-RL: Software Engineering Agent Training](#4.2).

---

### Terminal-RL: Shell Agent Training
Terminal-RL targets the development of shell-proficient agents using the **CAMEL** framework. It focuses on command-line interactions within isolated Docker workers. The project provides tools for downloading and converting the `seta_env` dataset into training-ready formats for both GRPO and PRM-based reinforcement learning.

**Key Features:**
*   **Remote Pool Server:** Orchestrates a fleet of Docker containers for parallel command execution.
*   **Dataset Pipeline:** Specialized scripts for handling terminal-specific interaction data.
*   **Hybrid Training:** Supports both sequence-level and step-level reward signals.

For details, see [Terminal-RL: Shell Agent Training](#4.3).

---

### ToolCall-RL: Math Reasoning with Code Execution
ToolCall-RL (based on the **ReTool** framework) trains models to solve complex mathematical and reasoning problems by executing Python code. It enforces strict XML-tagged tool-call formats and utilizes a secure `PythonSandbox` to prevent dangerous code execution while maintaining performance through memory and time limits.

**Key Features:**
*   **Safety Constraints:** Module allowlists and pattern detection within the `PythonSandbox`.
*   **Multi-turn Reasoning:** Managed via `generate_with_retool.py` for iterative problem solving.
*   **Scaling:** Optimized for training large-scale models (e.g., 32B parameters) across multiple nodes.

For details, see [ToolCall-RL: Math Reasoning with Code Execution](#4.4).

---

### Sub-Project Comparison

The table below summarizes the technical differences between the sub-projects:

| Sub-Project | Primary Model Type | Environment Type | Primary Reward Signal |
| :--- | :--- | :--- | :--- |
| **GUI-RL** | VLM (Vision) | Cloud VMs (Windows/Linux) | Task Success / PRM |
| **SWE-RL** | LLM (Text) | Docker / ECS | Test Pass Rate / PRM |
| **Terminal-RL** | LLM (Text) | Docker Shell | Command Success / PRM |
| **ToolCall-RL** | LLM (Text) | Python Sandbox | Numerical Correctness |

**Interaction Flow to Code Entities**
```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ["User Requirement"]
        FEED["Env Feedback"]
    end

    subgraph "Code Entity Space"
        AGENT["Agent (Qwen/Llama)"]
        GEN["generate_with_*.py"]
        POOL["Env Pool / Sandbox"]
    end

    REQ --> AGENT
    AGENT -->|Action| GEN
    GEN -->|Execute| POOL
    POOL -->|Observation| FEED
    FEED --> AGENT
```
Sources: [LICENSE:1-135]()

---

