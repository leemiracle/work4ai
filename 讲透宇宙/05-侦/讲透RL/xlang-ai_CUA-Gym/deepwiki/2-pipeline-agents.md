<!-- source: DeepWiki mcp.deepwiki.com · repo xlang-ai/CUA-Gym · page 2 Pipeline Agents · fetched 2026-12-07 -->

# Pipeline Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/orchestrator.md](.claude/agents/orchestrator.md)
- [.claude/settings.json](.claude/settings.json)

</details>



The CUA-Gym pipeline is driven by four specialized Claude Code agents that collaborate in a structured workflow to synthesize, implement, and verify complex computer-use tasks. These agents are registered in the project's agent registry [`.claude/settings.json:12-29`]() and operate within a multi-stage lifecycle that transitions from high-level task taxonomy to low-level Python environment orchestration.

### Agent Relationship Overview

The pipeline follows a "Generator-Discriminator" architecture managed by an Orchestrator. The process begins with **task-gen**, which defines the "what." The **orchestrator** then manages the "how," spawning **setup-gen** and **reward-gen** in an adversarial loop to ensure the task environment and the reward logic are perfectly aligned.

#### Agent Interaction Flow
The following diagram illustrates how the agents interact and transition from Natural Language requirements to Code Entities (scripts and VM states).

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        Taxonomy["Domain Taxonomy"]
    end

    subgraph "Agent Logic"
        TG["[task-gen] Agent"]
        OR["[orchestrator] Agent"]
        SG["[setup-gen] Agent"]
        RG["[reward-gen] Agent"]
    end

    subgraph "Code Entity Space"
        TC["task_config.json"]
        IS["initial_setup.py"]
        GP["golden_patch.py"]
        RS["reward.py"]
        VM1["initial_env (VM)"]
        VM2["golden_env (VM)"]
    end

    User --> TG
    Taxonomy --> TG
    TG -- "synthesis" --> TC
    TC --> OR
    OR -- "spawns" --> SG
    OR -- "spawns" --> RG
    SG -- "executes" --> VM1
    SG -- "executes" --> VM2
    SG -- "writes" --> IS
    SG -- "writes" --> GP
    RG -- "writes" --> RS
    RG -- "verifies" --> VM1
    RG -- "verifies" --> VM2
    
    RS -- "0.0 Score" --> VM1
    RS -- "1.0 Score" --> VM2
```
Sources: [`.claude/settings.json:12-29`](), [`.claude/agents/orchestrator.md:8-13`]()

---

### 2.1 Task Generation Agent (task-gen)
The **task-gen** agent acts as the architect of the dataset. It uses web research and domain expertise to brainstorm diverse, evaluable task sets based on a user-provided domain (e.g., "LibreOffice Calc"). It produces a structured JSON file containing task instructions, context, and difficulty distributions.

*   **Role:** Computer-use task synthesis expert.
*   **Key Output:** `output/task_generation/<domain>.json`.
*   **Details:** For more information on the three-pass generation strategy and taxonomy-first methodology, see [Task Generation Agent (task-gen)](#2.1).

Sources: [`.claude/settings.json:13-16`]()

---

### 2.2 Orchestrator Agent
The **orchestrator** is the lifecycle manager of the pipeline. It does not write task scripts itself; instead, it prepares the working environment, manages cloud resources (VMs), and facilitates the communication between the Generator and Discriminator.

*   **Role:** Process manager and environment supervisor.
*   **Dual-Environment Mode:** It creates two isolated VMs—`initial_env` and `golden_env`—to ensure state separation [`.claude/agents/orchestrator.md:17-21`]().
*   **Adversarial Loop:** It monitors the `REVIEW.md` file produced by the sub-agents to check for agreement conditions [`.claude/agents/orchestrator.md:12-12`]().
*   **Details:** For more information on VM lifecycle management and artifact collection, see [Orchestrator Agent](#2.2).

Sources: [`.claude/agents/orchestrator.md:1-43`](), [`.claude/settings.json:17-20`]()

---

### 2.3 Setup Generator Agent (setup-gen)
The **setup-gen** agent (the Generator) is responsible for the technical implementation of the task. It writes the Python scripts required to prepare a VM for a user and the scripts to demonstrate the "perfect" completion of that task.

*   **Role:** Environment implementation specialist.
*   **Key Entities:** 
    *   `initial_setup.py`: Configures the VM to the starting state (files, browser tabs, app settings) [`.claude/agents/setup-gen.md:22-22`]().
    *   `golden_patch.py`: Executes the actions required to reach the goal state [`.claude/agents/setup-gen.md:22-22`]().
*   **Details:** For more information on GUI-ready state management and iterative refinement, see [Setup Generator Agent (setup-gen)](#2.3).

Sources: [`.claude/settings.json:21-24`]()

---

### 2.4 Reward Generator Agent (reward-gen)
The **reward-gen** agent (the Discriminator) ensures the task is verifiable. It operates under an "information barrier," meaning it cannot see the source code of `setup-gen`. It must explore the VM environments to determine if the task has been completed successfully.

*   **Role:** Verification and scoring specialist.
*   **Key Entities:**
    *   `reward.py`: A script that outputs a float score from 0.0 to 1.0 [`.claude/agents/reward-gen.md:26-26`]().
    *   `REVIEW.md`: A structured verdict file used to signal agreement or request changes from `setup-gen` [`.claude/agents/reward-gen.md:27-27`]().
*   **Details:** For more information on the progressive scoring logic and the LLM-as-Judge budget rules, see [Reward Generator Agent (reward-gen)](#2.4).

Sources: [`.claude/settings.json:25-28`](), [`.claude/agents/orchestrator.md:104-108`]()

---

### Data Flow and Agent Contracts

The agents communicate through a strict file-based contract managed by the orchestrator within the `output/adversarial/<task_id>/` directory.

| Agent | Action | Code Entity | Path Example |
| :--- | :--- | :--- | :--- |
| **task-gen** | Writes | `task_config.json` | `output/task_generation/calc.json` |
| **orchestrator** | Spawns | `Agent` | N/A |
| **setup-gen** | Writes | `initial_setup.py` | `output/adversarial/task_001/initial_setup.py` |
| **setup-gen** | Writes | `golden_patch.py` | `output/adversarial/task_001/golden_patch.py` |
| **reward-gen** | Writes | `reward.py` | `output/adversarial/task_001/reward.py` |
| **reward-gen** | Writes | `REVIEW.md` | `output/adversarial/task_001/REVIEW.md` |

Sources: [`.claude/agents/orchestrator.md:63-79`]()

---

