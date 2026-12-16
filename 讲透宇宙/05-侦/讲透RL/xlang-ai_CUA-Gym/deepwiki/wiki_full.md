# Page: CUA-Gym Overview

# CUA-Gym Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [figures/env_grid.png](figures/env_grid.png)
- [figures/env_pipeline_t.png](figures/env_pipeline_t.png)
- [figures/main_figure.png](figures/main_figure.png)

</details>



CUA-Gym is a scalable pipeline designed to synthesize verifiable Reinforcement Learning from Verifiable Rewards (RLVR) training data for Computer-Use Agents (CUAs). It automates the creation of consistent triples consisting of **task instructions**, **executable environment states**, and **programmatic reward functions**.

By leveraging a multi-agent orchestration loop, CUA-Gym reduces the human effort required to build complex desktop and web-based agent benchmarks from hours per task to a fully automated engineering pipeline [.claude/settings.json:12-28]().

## Core Methodology: Adversarial Co-generation

The fundamental innovation of CUA-Gym is the adversarial loop between a **Generator** and a **Discriminator**. This "information barrier" design ensures that reward functions are robust and independent of the environment setup logic [README.md:37-42]().

### Process Flow
1.  **Task Synthesis**: The `task-gen` agent generates high-level task descriptions based on a domain prompt [.claude/settings.json:13-16]().
2.  **Environment Setup**: The `setup-gen` agent (Generator) creates `initial_setup.py` (to build the starting state) and `golden_patch.py` (to simulate the expert solution) [README.md:39]().
3.  **Reward Synthesis**: The `reward-gen` agent (Discriminator) writes a `reward.py` script based *only* on the task instruction, without seeing the Generator's code [README.md:40]().
4.  **Orchestration & Verification**: The `orchestrator` executes both scripts. It requires that `reward(golden) == 1.0` and `reward(initial) == 0.0`. If these conditions fail, it passes execution logs and screenshots back to the agents for iterative refinement [README.md:41]().

### CUA-Gym Pipeline Architecture
The following diagram illustrates the relationship between the primary agents and the environment execution layer.

**CUA-Gym System Components**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Domain Prompt"]
        TaskGen["task-gen Agent"]
        TaskJSON["task.json (Instruction)"]
    end

    subgraph "Code Entity Space"
        Orchestrator["orchestrator Agent"]
        SetupGen["setup-gen Agent"]
        RewardGen["reward-gen Agent"]
        
        InitialSetup["initial_setup.py"]
        GoldenPatch["golden_patch.py"]
        RewardScript["reward.py"]
        
        VM["Aliyun ECS / OSWorld VM"]
        EnvClass["env.py (Env Class)"]
    end

    UserPrompt --> TaskGen
    TaskGen --> TaskJSON
    TaskJSON --> Orchestrator
    
    Orchestrator <--> SetupGen
    Orchestrator <--> RewardGen
    
    SetupGen --> InitialSetup
    SetupGen --> GoldenPatch
    RewardGen --> RewardScript
    
    Orchestrator --> EnvClass
    EnvClass --> VM
    
    InitialSetup -.-> VM
    GoldenPatch -.-> VM
    RewardScript -.-> VM
```
**Sources:** [.claude/settings.json:12-28](), [README.md:37-42](), [scripts/batch_orchestrator.py:89-93]()

## Key Components

### 1. Pipeline Agents
CUA-Gym utilizes four specialized Claude Code agents defined in the agent registry.
*   **`task-gen`**: Brainstorms diverse, evaluable tasks from a user prompt.
*   **`orchestrator`**: Manages the lifecycle of dual VMs and coordinates the adversarial loop.
*   **`setup-gen`**: Engineering agent that constructs the file system and application states.
*   **`reward-gen`**: Verification agent that synthesizes programmatic reward scripts with progressive scoring.

For details, see [Pipeline Agents](#2).

### 2. Infrastructure (CUA-Gym-Hub)
The infrastructure layer provides the "Gym" where agents operate. It supports 110 distinct environments, including 16 desktop applications (e.g., LibreOffice, GIMP) and 94 mock web applications [README.md:45-46]().

**Environment Execution Layer**
```mermaid
graph LR
    subgraph "Infrastructure Layer"
        BatchRunner["batch_orchestrator.py"]
        EnvCLI["env_cli.py"]
        EnvConfig["EnvConfig (env.py)"]
    end

    subgraph "Execution Target"
        SSH["SSHGateway"]
        ECS["Aliyun ECS Instance"]
        MockWeb["CUA-Gym-Hub Mock Apps"]
    end

    BatchRunner --> EnvCLI
    EnvCLI --> EnvConfig
    EnvConfig --> SSH
    SSH --> ECS
    ECS --> MockWeb
```
**Sources:** [README.md:112-126](), [scripts/batch_orchestrator.py:89-93]()

For details, see [Infrastructure and Tooling](#3).

### 3. Quality Filtering
After a task triple is generated, it undergoes a two-stage filtering process:
*   **Majority-Vote LLM Filter**: Independent critics vote to keep, modify, or reject tasks based on reward fragility or instruction ambiguity [README.md:43]().
*   **Teacher Rollouts**: A secondary verification stage ensuring the task is solvable by a high-performing model.

For details, see [Quality Filtering Pipeline](#4).

## Getting Started & Architecture
To begin using CUA-Gym, you will need to configure environment variables for Aliyun ECS (or local VMs) and OpenAI/Anthropic API keys.

*   **[Getting Started](#1.1)**: Step-by-step setup guide including installation, `.env` configuration, and running your first task generation.
*   **[Architecture Overview](#1.2)**: A deep dive into the three-agent pipeline, the settings registry, and how verified triples flow into the final dataset.

## Dataset Format
The final output of the pipeline is a verified RLVR dataset. Each task is bundled with its instruction, initial state scripts, and reward logic.
*   **Hugging Face Dataset**: [xlangai/CUA-Gym](https://huggingface.co/datasets/xlangai/CUA-Gym)
*   **Task Count**: 32,112 verified tuples [README.md:47]().

For details, see [Dataset and Deployment](#6).

---
**Sources:**
*   [.claude/settings.json:1-30]()
*   [README.md:1-150]()
*   [scripts/batch_orchestrator.py:89-93]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



CUA-Gym is a scalable pipeline designed to synthesize verifiable Reinforcement Learning from Verifiable Rewards (RLVR) training data for computer-use agents. This page provides a technical guide for setting up the environment, configuring cloud credentials, and executing the automated task generation and adversarial verification loop.

## 1. Prerequisites and Installation

CUA-Gym relies on a combination of local Python orchestration, cloud-based Virtual Machines (VMs) for execution, and LLM agents for synthesis.

### Installation Steps
1.  **Clone the Repository**: Clone the main repository along with its submodules (notably `hub` for mock web environments).
    ```bash
    git clone https://github.com/xlang-ai/CUA-Gym
    cd CUA-Gym
    ```
2.  **Install Dependencies**: Install the package in editable mode with development dependencies.
    ```bash
    pip install -e ".[dev]"
    ```
    [README.md:68-73]()

### External Dependencies
*   **OSWorld-RL**: CUA-Gym uses OSWorld as the underlying execution environment for desktop tasks. You must have OSWorld installed and its virtual environment configured.
    [.env.example:23-26]()
*   **Claude Code**: The task generation and orchestrator logic are designed to be invoked via Claude Code agents.

## 2. Environment Configuration

All configuration is managed via a `.env` file. Copy the provided template and fill in the required fields.
```bash
cp .env.example .env
```
[README.md:74-75]()

### LLM API Configuration
CUA-Gym requires access to LLMs for task generation and filtering.
*   `OPENAI_API_KEY`: Required for the task generation and majority-vote filter pipeline.
*   `OPENAI_BASE_URL`: Optional, for using Azure OpenAI or local vLLM endpoints.
*   `ANTHROPIC_API_KEY`: Optional, used for teacher rollout filtering.
[.env.example:1-9]()

### Aliyun ECS Configuration
To ensure isolation and scalability, the Orchestrator creates and destroys Aliyun ECS instances to run the generated `initial_setup.py` and `reward.py` scripts.
*   `ALIYUN_ACCESS_KEY_ID` / `SECRET`: Your Aliyun credentials.
*   `ALIYUN_REGION`: The region where VMs will be deployed (e.g., `ap-southeast-1`).
*   `ALIYUN_IMAGE_ID`: The OS image pre-configured with the necessary desktop environments.
*   `ALIYUN_INSTANCE_TYPE`: Recommended `ecs.g8a.xlarge` or similar.
[.env.example:11-21]()

## 3. Data Flow and Orchestration

The system follows a pipeline where task definitions are transformed into verified code artifacts.

### The Adversarial Loop
The core of CUA-Gym is the adversarial co-generation loop involving three agents:
1.  **Generator (`setup-gen`)**: Creates `initial_setup.py` (to build the environment) and `golden_patch.py` (to simulate a successful task completion).
2.  **Discriminator (`reward-gen`)**: Writes `reward.py` based solely on the task description, without seeing the Generator's code.
3.  **Orchestrator**: Manages the dual-VM environment. It executes the scripts and ensures that `reward(golden) == 1.0` and `reward(initial) == 0.0`.

### System Component Interaction
The following diagram illustrates how the local orchestration scripts interact with cloud infrastructure and LLM providers.

**Infrastructure and Execution Flow**
```mermaid
graph TD
    subgraph "Local Control Plane"
        A["batch_orchestrator.py"] --> B["Claude Orchestrator Agent"]
        B --> C["llm_utils.py"]
    end

    subgraph "Cloud Execution Layer (Aliyun ECS)"
        D["VM 1: Initial State"]
        E["VM 2: Golden State"]
    end

    B -- "SSH/HTTP API" --> D
    B -- "SSH/HTTP API" --> E
    C -- "API Calls" --> F["OpenAI / Anthropic"]

    D -- "Runs" --> G["initial_setup.py"]
    E -- "Runs" --> H["golden_patch.py"]
    D -- "Verifies" --> I["reward.py"]
    E -- "Verifies" --> I
```
Sources: [README.md:37-42](), [.env.example:11-34](), [scripts/batch_orchestrator.py]()

## 4. Running Your First Task

### Step 1: Task Generation
Use the `task-gen` agent to generate a set of task descriptions for a specific domain.
```bash
# In Claude Code
Generate 50 LibreOffice Calc tasks covering formatting and formula operations.
```
This produces a JSON file in `output/task_generation/<topic>.json`.
[README.md:77-85]()

### Step 2: Batch Orchestration
Run the `batch_orchestrator.py` script to start the adversarial synthesis loop for the generated tasks.
```bash
python scripts/batch_orchestrator.py output/task_generation/calc_formatting.json
```
The script will:
1.  Read the task descriptions.
2.  Invoke the Orchestrator agent.
3.  Provision Aliyun VMs.
4.  Iterate until the Generator and Discriminator reach a consensus (verified triple).
5.  Save verified artifacts to `output/final/<task_id>/`.
[README.md:87-93]()

### Step 3: Quality Filtering
Finally, run the majority-vote filter to prune fragile or ambiguous tasks.
```bash
python filter/majority_vote_filter.py \
  --tasks-dir output/final \
  --votes 3 \
  --model gpt-4o \
  --write
```
[README.md:95-104]()

## 5. Mapping Concepts to Code

The following diagram bridges the high-level synthesis concepts to the specific Python files and classes responsible for them.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Synthesis Agents"
        TGEN["task-gen"] --- F1["output/task_generation/*.json"]
        SGEN["setup-gen"] --- F2["initial_setup.py"]
        RGEN["reward-gen"] --- F3["reward.py"]
    end

    subgraph "Infrastructure Management"
        ORCH["Orchestrator"] --- S1["scripts/batch_orchestrator.py"]
        ENV["Environment Layer"] --- S2["env.py"]
        ENV --- S3["env_cli.py"]
        VM["VM Control"] --- S4["Aliyun ECS"]
    end

    S1 --> ORCH
    ORCH --> ENV
    ENV --> VM
```
Sources: [README.md:37-45](), [scripts/batch_orchestrator.py](), [filter/majority_vote_filter.py]()

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Orchestrator** | `scripts/batch_orchestrator.py` | Entry point for running task synthesis in parallel. |
| **VM Executor** | `env.py` | Handles Aliyun ECS lifecycle and command execution via SSH. |
| **Task Filter** | `filter/majority_vote_filter.py` | Implements LLM-as-a-judge filtering logic. |
| **Mock Web Apps** | `hub/` | Submodule containing 94+ mock web environments. |
| **LLM Interface** | `llm_utils.py` | Unified interface for OpenAI and Anthropic API calls. |

Sources: [README.md:112-114](), [.env.example:1-34](), [.gitmodules:1-4]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/orchestrator.md](.claude/agents/orchestrator.md)
- [.claude/agents/reward-gen.md](.claude/agents/reward-gen.md)
- [.claude/agents/setup-gen.md](.claude/agents/setup-gen.md)
- [.claude/agents/task-gen.md](.claude/agents/task-gen.md)
- [.claude/settings.json](.claude/settings.json)

</details>



The CUA-Gym pipeline is a multi-agent system designed to synthesize high-quality, programmatically verifiable Computer Use Agent (CUA) tasks. It employs an adversarial "Generator-Discriminator" architecture where agents co-evolve task environments and verification scripts through iterative refinement.

## The Three-Agent Pipeline

The core workflow is divided into three specialized roles defined in the agent registry [ .claude/settings.json:12-29 ](). This separation of concerns ensures that the task designer, the environment builder, and the reward verifier operate with distinct goals and information boundaries.

### 1. Task Generation Agent (`task-gen`)
The pipeline begins with the `task-gen` agent, which acts as a domain expert. It transforms high-level user prompts (e.g., "Generate 50 LibreOffice Calc tasks") into structured JSON specifications [ .claude/agents/task-gen.md:21-32 ]().
- **Output**: A JSON array containing `task_instruction`, `context` (ground truth details), and `difficulty` [ .claude/agents/task-gen.md:37-54 ]().
- **Role**: Defines the "what" and "why" of a task without implementing the technical setup.

### 2. Orchestrator Agent
The Orchestrator manages the lifecycle of task creation. It does not write code itself; instead, it prepares the physical infrastructure and mediates the adversarial loop between the sub-agents [ .claude/agents/orchestrator.md:8-13 ]().
- **Infrastructure**: Spawns two isolated VMs via `env_cli.py`: `initial_env` and `golden_env` [ .claude/agents/orchestrator.md:174-183 ]().
- **Control Loop**: Invokes `setup-gen` and `reward-gen` sequentially, monitoring `REVIEW.md` for a "PASS" verdict [ .claude/agents/orchestrator.md:213-233 ]().

### 3. Setup and Reward Agents (The Adversarial Pair)
- **Setup-Gen (Generator)**: Produces `initial_setup.py` (to create the starting state) and `golden_patch.py` (to create the target state) [ .claude/agents/setup-gen.md:11-14 ]().
- **Reward-Gen (Discriminator)**: Produces `reward.py`, a script that calculates a score from 0.0 to 1.0. It must verify that the golden state yields 1.0 while the initial state yields 0.0 [ .claude/agents/reward-gen.md:13-14 ]().

**Pipeline Data Flow**

Title: CUA-Gym Agent Pipeline Flow
```mermaid
graph TD
    UserPrompt["User Prompt"] --> TG["task-gen (.claude/agents/task-gen.md)"]
    TG --> TaskConfig["task_config.json"]
    
    subgraph OrchestratorLoop ["Orchestrator Management (.claude/agents/orchestrator.md)"]
        TaskConfig --> ORCH["orchestrator"]
        ORCH --> VM_Init["initial_env (VM)"]
        ORCH --> VM_Gold["golden_env (VM)"]
        
        ORCH --> SG["setup-gen (.claude/agents/setup-gen.md)"]
        SG --> InitialScripts["initial_setup.py"]
        SG --> GoldenScripts["golden_patch.py"]
        
        InitialScripts --> |Execute| VM_Init
        GoldenScripts --> |Execute| VM_Gold
        
        ORCH --> RG["reward-gen (.claude/agents/reward-gen.md)"]
        RG --> RewardScript["reward.py"]
        
        RewardScript --> |Verify| VM_Init
        RewardScript --> |Verify| VM_Gold
        
        RG --> Review["REVIEW.md (Verdict)"]
        Review --> |"FAIL (Loop < 5)"| SG
        Review --> |"PASS"| Final["output/final/"]
    end
```
**Sources**: [ .claude/agents/orchestrator.md:63-110 ](), [ .claude/agents/setup-gen.md:18-32 ](), [ .claude/agents/reward-gen.md:19-35 ]()

---

## Dual-Environment Mode

CUA-Gym strictly enforces a **Dual-Environment Mode** to prevent data leakage and ensure robust verification. Every task involves two separate virtual machines [ .claude/agents/orchestrator.md:15-22 ]().

| Environment | Purpose | Created By | Expected Reward |
| :--- | :--- | :--- | :--- |
| `initial_env` | Represents the "Before" state. Used to verify the reward script doesn't give points for pre-existing conditions. | `initial_setup.py` | `0.0` |
| `golden_env` | Represents the "After" state. Used to verify the reward script correctly identifies a perfect completion. | `golden_patch.py` | `1.0` |

**Information Barrier**: The `reward-gen` agent is placed in a sandbox directory (`output/reward_sandbox/`). It is strictly forbidden from reading the source code of `initial_setup.py` or `golden_patch.py`. It must "blindly" verify the environment by exploring the file system of the VMs [ .claude/agents/reward-gen.md:38-48 ]().

**Sources**: [ .claude/agents/orchestrator.md:15-22 ](), [ .claude/agents/reward-gen.md:69-79 ](), [ .claude/agents/setup-gen.md:56-62 ]()

---

## Technical Implementation & Data Flow

The transition from Natural Language requirements to Code Entities occurs through the Orchestrator's file management.

Title: Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph NL_Space ["Natural Language Space"]
        Instr["task_instruction"]
        Ctx["context (Ground Truth)"]
    end

    subgraph Code_Space ["Code Entity Space"]
        direction TB
        S1["initial_setup.py (setup-gen)"]
        S2["golden_patch.py (setup-gen)"]
        R1["reward.py (reward-gen)"]
        V1["REVIEW.md (Verdict)"]
    end

    Instr --> |Read by| SG_Agent["setup-gen"]
    Ctx --> |Read by| SG_Agent
    SG_Agent --> S1
    SG_Agent --> S2

    Instr --> |Read by| RG_Agent["reward-gen"]
    RG_Agent --> R1
    R1 --> |Produces| V1
    
    S1 -.-> |Generates| Artifact["/home/user/task_id.ext"]
    R1 -.-> |Inspects| Artifact
```
**Sources**: [ .claude/agents/setup-gen.md:35-47 ](), [ .claude/agents/reward-gen.md:50-62 ]()

### Key Components

#### The Adversarial Loop
The loop runs for a maximum of 5 rounds [ .claude/agents/orchestrator.md:213-233 ]().
1. **Generation**: `setup-gen` creates/updates scripts based on the `task_config.json` or previous `REVIEW.md` feedback [ .claude/agents/setup-gen.md:11-16 ]().
2. **Execution**: The Orchestrator executes `initial_setup.py` on the `initial_env` VM and `golden_patch.py` on the `golden_env` VM [ .claude/agents/orchestrator.md:186-211 ]().
3. **Discrimination**: `reward-gen` writes `reward.py`, runs it on both VMs, and compares the results. It then writes a `REVIEW.md` containing a `VERDICT: PASS` or `VERDICT: FAIL` [ .claude/agents/reward-gen.md:13-17 ]().

#### Reward Verification Logic
`reward.py` must return a **progressive float** (0.0 to 1.0). It is required to use programmatic checks for at least 60% of the score, while subjective elements can use a pre-deployed `reward_judge.py` helper for LLM-as-Judge scoring [ .claude/agents/reward-gen.md:81-128 ]().

#### Artifact Collection
Once a `PASS` verdict is reached, the Orchestrator copies the verified scripts and configurations to the `output/final/<task_id>/` directory [ .claude/agents/orchestrator.md:235-245 ](). These "triples" (Initial State, Golden State, Reward Script) form the core of the CUA-Gym dataset.

**Sources**: [ .claude/agents/orchestrator.md:213-245 ](), [ .claude/agents/reward-gen.md:81-93 ](), [ .claude/agents/reward-gen.md:124-140 ]()

---

# Page: Pipeline Agents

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

# Page: Task Generation Agent (task-gen)

# Task Generation Agent (task-gen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/task-gen.md](.claude/agents/task-gen.md)

</details>



The **Task Generation Agent** (task-gen) is the first module in the CUA-Gym pipeline. Its primary responsibility is to synthesize a diverse, high-quality set of computer-use tasks based on a natural language topic or domain. It translates broad user requests into structured JSON datasets that include clear instructions, environment context, and difficulty distributions suitable for reinforcement learning (RL) post-training.

## Methodology: Taxonomy-First & Scenario Matrix

The agent follows a "Taxonomy-First" methodology to ensure coverage and diversity. Instead of generating tasks randomly, it decomposes the target domain into a hierarchical structure of features and operations.

### 1. Taxonomy Decomposition
The agent breaks down a domain (e.g., LibreOffice Calc) into sub-dimensions:
*   **Feature Areas**: Formatting, Formulas, Data Analysis, Visualization, File I/O.
*   **Operation Types**: Creation, Modification, Deletion, Configuration, Inspection.
*   **Complexity Layers**: Single-step GUI actions vs. multi-app workflows.

### 2. Scenario Matrix
To prevent repetition and ensure "out-of-the-box" thinking, the agent constructs a **Scenario Matrix**. This matrix crosses application features with user personas (e.g., "Data Analyst," "Administrative Assistant," "Software Developer") and intent types (e.g., "Reporting," "Troubleshooting," "Optimization").

### 3. Anti-Repetition Rules
To maintain dataset quality, the agent enforces strict rules:
*   **Varied Sentence Patterns**: Mixes imperative, goal-oriented, and contextual requests [ .claude/agents/task-gen.md:69-70 ]().
*   **No Method-Revealing**: Instructions must describe the **goal**, not the **method** (e.g., "Calculate total sales" instead of "Use the SUM function") [ .claude/agents/task-gen.md:76-76 ]().
*   **Contextual Diversity**: Each task must specify unique initial states, file names, and data characteristics to avoid "template-filling" [ .claude/agents/task-gen.md:92-106 ]().

**Sources:** [ .claude/agents/task-gen.md:8-10 ](), [ .claude/agents/task-gen.md:123-145 ]()

---

## Three-Pass Generation Strategy

The generation process is split into three distinct passes to ensure the resulting tasks are both creative and technically sound.

| Pass | Name | Description |
| :--- | :--- | :--- |
| **Pass 1** | **Taxonomy Planning** | Research the domain using `WebSearch` and `WebFetch` to identify core features and common user pain points. Build the taxonomy tree. |
| **Pass 2** | **Scenario Drafting** | Generate a large list of brief task ideas (1-sentence summaries) across the taxonomy to ensure breadth. |
| **Pass 3** | **Structured Synthesis** | Expand selected scenarios into the full JSON schema, adding detailed `context` and `difficulty` ratings. |

### Technical Flow: From NL Space to Code Entity Space

The following diagram illustrates how the `task-gen` agent (operating in the Claude Code environment) transforms a user's Natural Language prompt into the technical artifacts consumed by the rest of the pipeline.

**Figure 1: Task Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., '50 Calc tasks')"]
        Taxonomy["Taxonomy & Scenario Matrix"]
    end

    subgraph "task-gen Agent (.claude/agents/task-gen.md)"
        Planner["Phase 1: Planning (WebSearch/WebFetch)"]
        Synthesizer["Phase 2: Task Synthesis"]
    end

    subgraph "Code Entity Space (Filesystem)"
        TaskJSON["output/task_generation/topic_slug.json"]
        PipelineStatus["output/pipeline_status.json"]
    end

    UserPrompt --> Planner
    Planner --> Taxonomy
    Taxonomy --> Synthesizer
    Synthesizer --> TaskJSON
    Synthesizer --> PipelineStatus
```
**Sources:** [ .claude/agents/task-gen.md:123-145 ](), [ .claude/agents/task-gen.md:14-18 ]()

---

## Output JSON Schema

The agent outputs a JSON array where each object represents a single task. This schema acts as the "contract" for the **Orchestrator** and **Setup-gen** agents.

### Field Specifications
*   **`task_id`**: A unique identifier following the format `<domain>_<topic>_<3-digit-number>` [ .claude/agents/task-gen.md:58-59 ]().
*   **`task_instruction`**: The natural language prompt given to the RL agent. It must be clear, concise, and avoid robotic phrasing [ .claude/agents/task-gen.md:61-70 ]().
*   **`context`**: A critical field describing the **Initial State** (files, app state), **Ground Truth** (expected outcome), and **Prerequisites** (hidden details for the evaluator) [ .claude/agents/task-gen.md:89-106 ]().
*   **`difficulty`**: Categorized as `easy` (1-2 steps), `medium` (3-5 steps), or `hard` (advanced/cross-app workflows) [ .claude/agents/task-gen.md:112-119 ]().

### Example Output
```json
[
  {
    "task_id": "calc_pivot_001",
    "task_instruction": "Create a pivot table from the sales data in Sheet1 (range A1:E200)...",
    "context": "Sheet1 contains a sales dataset... The expected pivot table should show a 4x5 grid...",
    "difficulty": "medium"
  }
]
```
**Sources:** [ .claude/agents/task-gen.md:39-54 ]()

---

## Pipeline Integration

The `task-gen` agent does not operate in a vacuum. It tracks its progress and hands off work via `pipeline_status.json`.

### `pipeline_status.json` Integration
The agent reads and writes to `output/pipeline_status.json` to coordinate with the **Orchestrator**. It marks tasks as `pending_generation` or `generated` so the batch runner knows when to trigger the next stage.

**Figure 2: Pipeline Status Transition**
```mermaid
stateDiagram-v2
    [*] --> TaskGen_Invoked: User Input
    TaskGen_Invoked --> Planning: WebSearch
    Planning --> Writing_JSON: Write topic_slug.json
    Writing_JSON --> Updating_Status: Update pipeline_status.json
    Updating_Status --> [*]: Hand-off to Orchestrator

    note right of Updating_Status
        Updates 'tasks' list with 
        'task_id' and 'status': 'pending'
    end
```

### Key Functions and Tools
*   **`WebSearch` / `WebFetch`**: Used during Phase 1 to gather technical documentation for specific software versions (e.g., LibreOffice 24.8) to ensure task feasibility [ .claude/agents/task-gen.md:3 ](), [ .claude/agents/task-gen.md:128-130 ]().
*   **`Write`**: Used to save the final task list to `output/task_generation/` [ .claude/agents/task-gen.md:16 ]().

**Sources:** [ .claude/agents/task-gen.md:14-18 ](), [ .claude/agents/task-gen.md:123-145 ]()

---

# Page: Orchestrator Agent

# Orchestrator Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/orchestrator.md](.claude/agents/orchestrator.md)

</details>



The **Orchestrator Agent** is the central controller of the CUA-Gym data generation pipeline. It manages the lifecycle of cloud resources, enforces the adversarial relationship between the **Setup Generator** and **Reward Generator**, and handles the final verification of task environments.

The Orchestrator does not generate code itself; instead, it acts as a "manager" that invokes sub-agents, monitors their output, and ensures the integrity of the dual-environment verification loop.

### Core Responsibilities
*   **Cloud Lifecycle Management**: Provisioning and decommissioning dual Aliyun ECS instances for every task.
*   **Adversarial Loop Control**: Managing up to 5 rounds of iterative refinement between sub-agents.
*   **Sandbox Isolation**: Enforcing an information barrier so the Reward Generator cannot "cheat" by reading the Setup Generator's source code.
*   **Verdict Processing**: Interpreting `REVIEW.md` files to determine if a task has reached the "PASS" state.
*   **Artifact Collection**: Moving verified scripts and configuration files to the final dataset structure.

---

### Implementation and Data Flow

The Orchestrator operates by executing a series of Bash commands and Python scripts, primarily through the Claude Code `Agent` tool to spawn sub-agents.

#### System Architecture Diagram
This diagram bridges the Orchestrator's logical roles with the specific files and CLI tools it interacts with.

**Orchestrator Control Flow**
```mermaid
graph TD
    subgraph "Local Control Plane"
        ORC["orchestrator.md (Agent)"]
        BATCH["batch_orchestrator.py"]
        ENV_CLI["scripts/env_cli.py"]
    end

    subgraph "Workspace: output/adversarial/<task_id>/"
        T_CFG["task_config.json"]
        E_INI["env_config_initial.json"]
        E_GLD["env_config_golden.json"]
        REV["REVIEW.md (Verdict)"]
    end

    subgraph "Sub-Agents"
        S_GEN["setup-gen.md"]
        R_GEN["reward-gen.md"]
    end

    BATCH -->|Invokes| ORC
    ORC -->|1. Create VMs| ENV_CLI
    ORC -->|2. Write| T_CFG
    ORC -->|3. Spawn| S_GEN
    ORC -->|4. Spawn| R_GEN
    R_GEN -->|5. Writes| REV
    ORC -->|6. Evaluates| REV
    ORC -->|7. Cleanup| ENV_CLI
```
**Sources:** [.claude/agents/orchestrator.md:8-13](), [.claude/agents/orchestrator.md:175-188](), [scripts/batch_orchestrator.py:1-50]()

---

### Dual-Environment Mode

The Orchestrator enforces a **Dual-Environment Mode**. For every task, it creates two completely isolated Virtual Machines (VMs). This ensures that the initial state and the "golden" (completed) state are verified independently.

1.  **Initial VM (`initial_env`)**: Used to run `initial_setup.py`. It represents the starting point for a model attempting the task.
2.  **Golden VM (`golden_env`)**: Used to run `initial_setup.py` followed by `golden_patch.py`. It represents the successful completion of the task.

**Environment Lifecycle**
```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant CLI as env_cli.py
    participant VM_I as VM (Initial)
    participant VM_G as VM (Golden)

    O->>CLI: create --task-id <id>_initial
    CLI->>VM_I: Provision ECS
    O->>CLI: create --task-id <id>_golden
    CLI->>VM_G: Provision ECS
    
    Note over O, VM_G: Adversarial Loop Runs Here
    
    O->>CLI: delete --config env_config_initial.json
    O->>CLI: delete --config env_config_golden.json
    CLI->>VM_I: Terminate
    CLI->>VM_G: Terminate
```
**Sources:** [.claude/agents/orchestrator.md:15-24](), [.claude/agents/orchestrator.md:175-188]()

---

### Adversarial Loop and Sandbox Isolation

The Orchestrator manages an adversarial loop (max 5 rounds) between `setup-gen` and `reward-gen`. To prevent the Reward Generator from simply reading the setup scripts to find the answer, the Orchestrator implements **Reward Sandbox Isolation**.

| Feature | Description |
| :--- | :--- |
| **Path Enforcement** | All work occurs in `output/adversarial/<task_id>/`. |
| **Sandbox Directory** | `reward-gen` is only given access to `output/reward_sandbox/<task_id>/`. |
| **Information Barrier** | The Orchestrator copies `task_config.json` and VM configs to the sandbox, but **never** copies `initial_setup.py` or `golden_patch.py` there. |
| **Verification** | `reward-gen` must execute its `reward.py` against the remote VMs to verify states, rather than inspecting local code. |

**Sources:** [.claude/agents/orchestrator.md:41-43](), [.claude/agents/orchestrator.md:96-108](), [.claude/agents/orchestrator.md:231-250]()

---

### Verdict Processing and Exit Conditions

After each round, the Orchestrator reads `output/adversarial/<task_id>/REVIEW.md` produced by the Reward Generator. It looks for five specific agreement conditions:

1.  **Initial State Verification**: Does the reward script correctly identify the initial state as incomplete (Score < 1)?
2.  **Golden State Verification**: Does the reward script correctly identify the golden state as complete (Score = 1)?
3.  **Code Quality**: Is the code robust and free of hardcoded paths?
4.  **No Peeking**: Did the reward script avoid using "forbidden" knowledge (like checking for the existence of `golden_patch.py`)?
5.  **Complexity**: Is the task sufficiently complex for the domain?

**Workflow Logic:**
*   If `REVIEW.md` contains `[VERDICT]: PASS`, the Orchestrator copies files to `output/final/` and terminates the loop.
*   If the verdict is `FAIL` or `MODIFY`, the Orchestrator provides the feedback back to `setup-gen` for the next round.
*   If 5 rounds pass without a `PASS`, the task is marked as failed in `pipeline_status.json`.

**Sources:** [.claude/agents/orchestrator.md:255-275](), [.claude/agents/orchestrator.md:280-300]()

---

### Key Functions and Tools

The Orchestrator relies on the following external utilities to perform its duties:

| Tool/Script | Orchestrator Usage |
| :--- | :--- |
| `scripts/env_cli.py` | Called with `create` and `delete` to manage Aliyun ECS instances. [scripts/env_cli.py:1-50]() |
| `Agent` Tool | Used to spawn `setup-gen` and `reward-gen` with specific instructions and directory restrictions. [.claude/agents/orchestrator.md:205-225]() |
| `output/pipeline_status.json` | Updated by the Orchestrator to track which tasks are `in_progress`, `completed`, or `failed`. [.claude/agents/orchestrator.md:305-320]() |

**Sources:** [.claude/agents/orchestrator.md:181-188](), [.claude/agents/orchestrator.md:205-215](), [.claude/agents/orchestrator.md:305-310]()

---

# Page: Setup Generator Agent (setup-gen)

# Setup Generator Agent (setup-gen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/setup-gen.md](.claude/agents/setup-gen.md)

</details>



The **Setup Generator Agent** (referred to as the **Generator**) is the second stage of the CUA-Gym adversarial pipeline. Its primary responsibility is to materialize the natural language task description into a functional, verifiable environment. It generates Python scripts that programmatically construct the initial state and the expected final state of a task across two isolated Virtual Machines (VMs).

## Purpose and Scope

The Generator bridges the gap between the high-level task intent (from `task-gen`) and the concrete technical environment. It ensures that when a reinforcement learning agent starts a task, the GUI is open, the necessary files exist with realistic content, and a "ground truth" (golden) version of the result exists for automated evaluation.

### Key Responsibilities
*   **Artifact Generation**: Creating `initial_setup.py` and `golden_patch.py`.
*   **GUI Initialization**: Ensuring the OS environment is "GUI-ready" (apps launched, files opened) [`.claude/agents/setup-gen.md:121-131`]().
*   **Dual-Environment Execution**: Maintaining strict isolation between the `initial_env` and `golden_env` [`.claude/agents/setup-gen.md:58-63`]().
*   **Iterative Refinement**: Processing feedback from `REVIEW.md` generated by the `reward-gen` agent to fix environment discrepancies [`.claude/agents/setup-gen.md:18-29`]().

---

## Technical Architecture and Data Flow

The Generator operates within an adversarial loop managed by the Orchestrator. It consumes task definitions and produces executable Python artifacts that are then deployed to the VMs via the `env_cli.py` or `env.py` infrastructure.

### Setup Generation Data Flow
The following diagram illustrates how the Generator transforms task metadata into VM states and interacts with the Discriminator (`reward-gen`).

**Diagram: Setup Generation Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        TASK_JSON["task_config.json"]
        SKILL_MD["SKILL.md (Domain Knowledge)"]
        REVIEW_MD["REVIEW.md (Feedback from Round N-1)"]
    end

    subgraph "Generator Agent (setup-gen)"
        direction TB
        GEN_LOGIC["Generator Logic"]
        GEN_LOGIC -->|Writes| INIT_PY["initial_setup.py"]
        GEN_LOGIC -->|Writes| GOLD_PY["golden_patch.py"]
    end

    subgraph "Environment Layer (initial_env)"
        INIT_PY -->|Executes via run-python| VM_INIT_STATE["Initial VM State"]
        VM_INIT_STATE -->|GUI Launch| GUI_APP["Active GUI Window (DISPLAY=:0)"]
        VM_INIT_STATE -->|File Creation| INIT_FILE["/home/user/task_id.ext"]
    end

    subgraph "Environment Layer (golden_env)"
        GOLD_PY -->|Executes via run-python| VM_GOLD_STATE["Golden VM State"]
        VM_GOLD_STATE -->|File Creation| GOLD_FILE["/home/user/task_id.ext"]
    end

    TASK_JSON --> GEN_LOGIC
    SKILL_MD --> GEN_LOGIC
    REVIEW_MD -.->|If Round > 1| GEN_LOGIC

    style INIT_FILE stroke-dasharray: 5 5
    style GOLD_FILE stroke-dasharray: 5 5
```
**Sources:** [`.claude/agents/setup-gen.md:18-47`](), [`.claude/agents/setup-gen.md:174-180`]()

---

## Core Artifacts

The Generator must output two specific Python scripts. These scripts are executed on the target VMs using the `run-python` command provided by the environment interface.

### 1. initial_setup.py
This script prepares the starting point for the task.
*   **Data Creation**: Uses libraries like `openpyxl`, `python-docx`, or `pandas` to create realistic files [`.claude/agents/setup-gen.md:106-120`]().
*   **Multimedia Reference**: For tasks involving in-place edits (e.g., GIMP, VLC), it creates a reference copy (e.g., `task_id_initial_reference.png`) to allow the reward script to compare "before" vs "after" states [`.claude/agents/setup-gen.md:132-158`]().
*   **GUI Readiness**: It must launch the application using `subprocess.Popen` with `DISPLAY=:0` so the agent can see the window upon start [`.claude/agents/setup-gen.md:121-129`]().

### 2. golden_patch.py
This script builds the "perfect" result of the task.
*   **Independence Rule**: It **must not** copy files from the initial environment. It must build the final state from scratch or by independently modifying its own local environment to ensure the task is programmatically reproducible [`.claude/agents/setup-gen.md:68-95`]().
*   **Minimal Side Effects**: It should only modify elements relevant to the task to avoid creating "noise" that might confuse the reward evaluation [`.claude/agents/setup-gen.md:97-105`]().

---

## Mock Website State Management

For web-based tasks, the Generator interacts with the **CUA-Gym-Hub** mock applications. Instead of manipulating files, it manipulates the server-side state of the mock web app.

### State Injection Pattern
The Generator uses the `/go` endpoint of the mock websites to inject a specific state (e.g., a pre-filled shopping cart or an existing email inbox) before the task begins.

| Action | Code Entity / Endpoint | Description |
| :--- | :--- | :--- |
| **Set State** | `requests.post(f"{URL}/go?sid={SID}&action=set&data={JSON}")` | Overwrites the entire mock app state for a session [`.claude/skills/mock_websites/SKILL.md:44-55`](). |
| **Partial Update** | `requests.post(f"{URL}/go?sid={SID}&action=set_current&data={JSON}")` | Updates specific fields in the current state [`.claude/skills/mock_websites/SKILL.md:44-55`](). |
| **Session Isolation** | `sid` parameter | Ensures that `initial_env` and `golden_env` can use the same URL without state collision [`.claude/skills/mock_websites/SKILL.md:38-42`](). |

**Sources:** [`.claude/skills/mock_websites/SKILL.md:36-60`]()

---

## Implementation Constraints and Rules

To ensure high-quality dataset generation, the Generator follows several strict constraints:

### Dual-Environment Constraints
The system operates in a dual-VM mode where `initial_env` and `golden_env` are physically separate. The Generator must use the `env_config_initial.json` and `env_config_golden.json` files provided by the pipeline to connect to the correct VM for execution [`.claude/agents/setup-gen.md:37-47`]().

### Iterative Refinement from REVIEW.md
If the `reward-gen` agent (Discriminator) finds an issue (e.g., the golden file doesn't match the task description, or the initial setup fails to launch the app), it writes a `REVIEW.md`. The Generator is re-invoked, reads this feedback, and must correct the Python scripts.

**Diagram: Feedback Loop Implementation**
```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant G as setup-gen (Generator)
    participant D as reward-gen (Discriminator)
    participant VM as Aliyun ECS VMs

    O->>G: Provide task_config.json
    G->>G: Generate initial_setup.py & golden_patch.py
    G->>VM: Execute scripts (run-python)
    O->>D: Trigger Verification
    D->>VM: Inspect state (execute/screenshot)
    D->>O: Write REVIEW.md (Verdict: FAIL)
    O->>G: Re-invoke with REVIEW.md
    G->>G: Fix scripts based on feedback
    G->>VM: Re-execute scripts
```
**Sources:** [`.claude/agents/setup-gen.md:18-29`](), [`.claude/agents/reward-gen.md:15-32`]()

### Realism and Complexity
*   **Believable Content**: The Generator is forbidden from using "Lorem Ipsum" or "test data". It must generate realistic business data (e.g., "Sarah Chen", "Q3 Financials") [`.claude/agents/setup-gen.md:106-112`]().
*   **Sufficient Complexity**: Spreadsheets must have 10+ rows; presentations must have 3+ slides [`.claude/agents/setup-gen.md:113-120`]().

**Sources:** [`.claude/agents/setup-gen.md:106-120`]()

---

# Page: Reward Generator Agent (reward-gen)

# Reward Generator Agent (reward-gen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/reward-gen.md](.claude/agents/reward-gen.md)

</details>



The **Reward Generator Agent** (also known as the **Discriminator**) is the verification component of the CUA-Gym adversarial pipeline. Its primary objective is to synthesize a robust, programmatic verification script (`reward.py`) based solely on the task description, and then use it to validate the artifacts produced by the **Setup Generator Agent** (Generator).

## Purpose and Scope

The `reward-gen` agent serves as the quality control gate in the task generation lifecycle. It operates under a strict **Information Barrier** to ensure that verification is independent and not circular. It performs "dual-environment" testing: verifying that the task is incomplete in the initial state (score 0.0) and fully complete in the "golden" state (score 1.0).

### Key Responsibilities
*   **Synthesis**: Generating a Python script (`reward.py`) that uses domain-specific libraries (e.g., `openpyxl`, `python-docx`, `playwright`) to inspect VM state.
*   **Verification**: Executing the script against two distinct virtual machine environments.
*   **Verdict**: Writing a `REVIEW.md` file that determines if the current task/setup/reward triple is accepted or requires another iteration.

---

## The Adversarial Loop Lifecycle

The `reward-gen` agent is invoked by the `orchestrator` after the `setup-gen` agent has finished preparing the initial and golden environments.

### Data Flow and Verification Logic

```mermaid
graph TD
    subgraph "Natural Language Space"
        TASK_CONFIG["task_config.json<br/>(Task Description)"]
    end

    subgraph "Code Entity Space: reward-gen"
        REWARD_AGENT[".claude/agents/reward-gen.md"]
        REWARD_PY["reward.py<br/>(Generated Script)"]
        REVIEW_MD["REVIEW.md<br/>(Verdict)"]
    end

    subgraph "Infrastructure: Virtual Machines"
        INITIAL_VM["initial_env<br/>(Pre-task state)"]
        GOLDEN_VM["golden_env<br/>(Post-task state)"]
        ENV_CLI["env_cli.py<br/>(VM Interaction)"]
    end

    TASK_CONFIG --> REWARD_AGENT
    REWARD_AGENT -- "Synthesizes" --> REWARD_PY
    REWARD_PY -- "Executes via" --> ENV_CLI
    ENV_CLI -- "Test 1: Expect 0.0" --> INITIAL_VM
    ENV_CLI -- "Test 2: Expect 1.0" --> GOLDEN_VM
    REWARD_PY -- "Reports Score" --> REWARD_AGENT
    REWARD_AGENT -- "Writes Verdict" --> REVIEW_MD
```
**Sources**: [.claude/agents/reward-gen.md:9-32](), [.claude/agents/reward-gen.md:69-78]()

---

## Information Barrier (Non-Negotiable)

To maintain the integrity of the "Discriminator" role, the agent is strictly forbidden from "peeking" at the solution.

1.  **No Source Access**: The agent MUST NOT read `initial_setup.py` or `golden_patch.py` [.claude/agents/reward-gen.md:42-42]().
2.  **No Artifact Peeking**: It cannot read files from `output/adversarial/` or download task data files to the local machine [.claude/agents/reward-gen.md:43-44]().
3.  **VM-Only Exploration**: All verification of files must happen through the `env_cli.py` tool on the remote VM [.claude/agents/reward-gen.md:45-45]().
4.  **Source of Truth**: The `task_config.json` is the **only** valid source for understanding what to verify [.claude/agents/reward-gen.md:46-47]().

---

## Reward Script (`reward.py`) Synthesis

The generated `reward.py` must adhere to strict programmatic standards to ensure it can be used for reinforcement learning.

### Required Properties
*   **Progressive Float Scoring**: Instead of binary (0/1) success, the script must return a float between `0.0` and `1.0` [.claude/agents/reward-gen.md:85-85]().
*   **Partial Credit**: Logic should award points for intermediate steps (e.g., 0.3 for creating a file, 0.7 for correct content) [.claude/agents/reward-gen.md:87-87]().
*   **The Litmus Test**: Any check that passes on the `initial_env` (before the task is performed) MUST NOT contribute to the score. It must only score changes introduced by the task [.claude/agents/reward-gen.md:94-110]().
*   **Self-Contained**: The script must run with standard libraries or pre-approved domain libraries (e.g., `openpyxl`, `pptx`, `docx`) [.claude/agents/reward-gen.md:91-91]().

### LLM-as-Judge Budget Rule
For subjective tasks (e.g., "write a professional email"), the agent may use a pre-deployed `reward_judge.py` helper. However, a strict budget applies:
*   **Programmatic Weight**: $\ge 60\%$ of the total score must come from hard-coded programmatic checks [.claude/agents/reward-gen.md:128-128]().
*   **LLM Weight**: $\le 40\%$ may use the LLM judge [.claude/agents/reward-gen.md:128-128]().

**Sources**: [.claude/agents/reward-gen.md:81-138]()

---

## Verification Lifecycle and Verdicts

After generating and testing `reward.py`, the agent produces a `REVIEW.md`. This file is the control signal for the orchestrator.

### REVIEW.md Format
The verdict must follow a specific Markdown structure:
1.  **Verdict**: Either `PASS` or `FAIL` [.claude/agents/reward-gen.md:175-175]().
2.  **Summary**: High-level explanation of why the task passed or failed [.claude/agents/reward-gen.md:176-176]().
3.  **Test Results**: A table showing the score on `initial_env` (target 0.0) and `golden_env` (target 1.0) [.claude/agents/reward-gen.md:177-177]().
4.  **Feedback for setup-gen**: If `FAIL`, specific instructions for the Generator to fix the environment [.claude/agents/reward-gen.md:182-184]().

### Verification Logic Flow

```mermaid
flowchart TD
    START["Start Round N"] --> LOAD_SKILL["Step 0: Load Domain SKILL.md"]
    LOAD_SKILL --> GEN_REWARD["Step 1: Write reward.py"]
    GEN_REWARD --> TEST_INITIAL["Step 2: Run reward.py on initial_env"]
    TEST_INITIAL --> TEST_GOLDEN["Step 3: Run reward.py on golden_env"]
    
    TEST_GOLDEN --> CHECK_SCORES{"Scores Correct?<br/>(Init=0, Gold=1)"}
    
    CHECK_SCORES -- "No" --> FAIL_VERDICT["Verdict: FAIL<br/>Write Feedback"]
    CHECK_SCORES -- "Yes" --> CHECK_FORBIDDEN{"Forbidden Patterns?<br/>(e.g. Hardcoded paths)"}
    
    CHECK_FORBIDDEN -- "Yes" --> FAIL_VERDICT
    CHECK_FORBIDDEN -- "No" --> PASS_VERDICT["Verdict: PASS"]
    
    FAIL_VERDICT --> END["End Agent Execution"]
    PASS_VERDICT --> END
```
**Sources**: [.claude/agents/reward-gen.md:157-184](), [.claude/agents/reward-gen.md:195-215]()

---

## Implementation Details

### Domain Skill Integration
Before synthesis, the agent must load a `SKILL.md` file corresponding to the task domain (e.g., `Excel`, `Chrome`, `MockWebsites`). This file contains "Bitter Lessons" and "Verification Patterns" that prevent common mistakes, such as incorrect sheet indexing in LibreOffice or session ID handling in mock websites.

### Key Functions in reward.py
A standard `reward.py` typically follows this structure:
1.  **Environment Setup**: Adding `/tmp` to `sys.path` to access `reward_judge.py`.
2.  **Component Checks**: Individual functions for each task requirement.
3.  **Main Execution**: A `try-except` block that aggregates scores and prints the final result in the format `REWARD: <float>` [.claude/agents/reward-gen.md:89-90]().

**Sources**: [.claude/agents/reward-gen.md:6-10](), [.claude/agents/reward-gen.md:141-144]()

---

# Page: Infrastructure and Tooling

# Infrastructure and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [.env.example](.env.example)

</details>



The CUA-Gym infrastructure provides the underlying execution and orchestration layer required to bridge high-level agent logic with real-world virtual machine environments. It handles the complexities of VM lifecycle management, parallel task execution, and robust communication with Large Language Models (LLMs).

## VM Environment Layer (env.py and env_cli.py)

The environment layer abstracts the interaction with Ubuntu-based virtual machines (VMs) where tasks are generated and verified. The core logic resides in the `Env` class [[env.py:120-130]](), which utilizes an `EnvConfig` [[env.py:30-45]]() object to manage parameters like instance types and network settings.

This layer supports two primary execution modes:
1.  **Aliyun ECS**: Automates the creation and destruction of cloud instances using Aliyun's SDK [[env.py:220-250]]().
2.  **Local/SSH**: Allows connecting to existing infrastructure via `SSHGateway` [[env.py:440-460]]() or executing commands on a `LocalExecutor` [[env.py:510-520]]().

The environment exposes high-level HTTP API operations to the orchestrator, including `execute` for bash commands, `run_python` for script execution, and `screenshot` for visual verification [[env.py:700-850]](). A command-line utility, `env_cli.py`, provides a manual interface for developers to manage these environments [[env_cli.py:10-50]]().

For details, see [VM Environment Layer (env.py and env_cli.py)](#3.1).

### Environment Interaction Flow
The following diagram illustrates how the `Env` class mediates between the local controller and the remote VM.

"VM Interaction Architecture"
```mermaid
graph LR
    subgraph "Controller Space"
        "Orchestrator" -- "uses" --> "Env[env.py]"
        "Env[env.py]" -- "configures" --> "EnvConfig[env.py]"
    end

    subgraph "Transport Layer"
        "Env[env.py]" -- "SSH/HTTP" --> "SSHGateway[env.py]"
        "SSHGateway[env.py]" -- "Tunnel" --> "RemoteVM"
    end

    subgraph "Remote Code Entity Space"
        "RemoteVM" -- "runs" --> "DesktopEnv"
        "RemoteVM" -- "executes" --> "reward_judge.py"
    end
```
Sources: [env.py:30-45](), [env.py:120-130](), [env.py:440-460](), [env.py:700-850]()

## Batch Orchestrator Runner (batch_orchestrator.py)

To scale task generation, `batch_orchestrator.py` manages the parallel execution of multiple tasks across a fleet of VMs. It leverages `asyncio` for high-concurrency management [[batch_orchestrator.py:100-120]]().

Key features include:
*   **Concurrency Control**: Limits the number of simultaneous VM instances to respect cloud quotas and local resource limits [[batch_orchestrator.py:150-160]]().
*   **State Persistence**: Uses `batch_status.json` to track the progress of each task, allowing the runner to resume from failures without re-running successful tasks [[batch_orchestrator.py:200-220]]().
*   **Agent Invocation**: For each task, it initializes the `orchestrator` agent defined in `.claude/settings.json` [[.claude/settings.json:17-20]]() to manage the adversarial loop between `setup-gen` and `reward-gen`.

For details, see [Batch Orchestrator Runner (batch_orchestrator.py)](#3.2).

Sources: [batch_orchestrator.py:100-120](), [batch_orchestrator.py:200-220](), [.claude/settings.json:17-20]()

## LLM Utilities (llm_utils.py and reward_judge.py)

The project centralizes LLM interactions and specialized verification logic into utility modules.

### LLM Callers
`llm_utils.py` defines a hierarchy of callers to provide a unified interface for different providers:
*   `BaseLLMCaller`: Abstract base class defining the interface [[llm_utils.py:40-50]]().
*   `OpenAILLMCaller`: Handles OpenAI-compatible endpoints using `OPENAI_API_KEY` [[llm_utils.py:80-100]]().
*   `ClaudeLLMCaller`: Specifically tuned for Anthropic's Claude models [[llm_utils.py:120-140]]().

These utilities include built-in caching and exponential backoff retry logic to handle API rate limits and transient failures [[llm_utils.py:200-230]]().

### Reward Verification
`reward_judge.py` is a specialized utility deployed directly to the worker VMs. It provides locked-down functions for the `reward-gen` agent to perform objective evaluations, such as:
*   `call_llm_judge`: Text-based evaluation of state [[reward_judge.py:50-70]]().
*   `call_vision_judge`: Image-based verification of GUI states [[reward_judge.py:80-100]]().
*   `call_video_vision_judge`: Temporal verification for tasks involving animations or video processing [[reward_judge.py:110-130]]().

For details, see [LLM Utilities (llm_utils.py and reward_judge.py)](#3.3).

### LLM Logic Mapping
This diagram maps the high-level LLM requirements to the specific implementation classes.

"LLM Utility Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        "TaskSynthesis"
        "RewardVerdict"
        "VisualVerification"
    end

    subgraph "Code Entity Space"
        "TaskSynthesis" --> "OpenAILLMCaller[llm_utils.py]"
        "RewardVerdict" --> "ClaudeLLMCaller[llm_utils.py]"
        "VisualVerification" --> "call_vision_judge[reward_judge.py]"
        
        "OpenAILLMCaller[llm_utils.py]" -- "inherits" --> "BaseLLMCaller[llm_utils.py]"
        "ClaudeLLMCaller[llm_utils.py]" -- "inherits" --> "BaseLLMCaller[llm_utils.py]"
    end
```
Sources: [llm_utils.py:40-50](), [llm_utils.py:80-100](), [llm_utils.py:120-140](), [reward_judge.py:80-100]()

---

# Page: VM Environment Layer (env.py and env_cli.py)

# VM Environment Layer (env.py and env_cli.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/orchestrator.md](.claude/agents/orchestrator.md)
- [.env.example](.env.example)

</details>



The VM Environment Layer is the infrastructure foundation of CUA-Gym. it provides a unified interface for managing the lifecycle of Aliyun ECS instances and interacting with the OSWorld-RL environment running inside them. This layer abstracts the complexity of cloud resource provisioning, SSH tunneling, and remote command execution into a set of Python classes and a CLI tool used by the Orchestrator and sub-agents.

### Purpose and Scope
The environment layer is responsible for:
1.  **Lifecycle Management**: Programmatic creation and deletion of Aliyun ECS instances using the Aliyun SDK.
2.  **Environment Abstraction**: Providing the `Env` class to perform file operations (upload/download), code execution (bash/python), and state capture (screenshots).
3.  **Connectivity**: Managing direct or SSH-tunneled connections to VMs, including handling private IP routing via an SSH gateway.
4.  **Isolation**: Ensuring each task runs in a clean, reproducible VM environment to prevent state leakage between adversarial rounds.

---

### Core Components and Implementation

The environment layer is implemented across two primary files: `scripts/env.py` containing the logic and `scripts/env_cli.py` providing a command-line interface.

#### EnvConfig and SSHGateway
The configuration for an environment is encapsulated in `EnvConfig`. It stores the connection details (IP, port, credentials) and the execution context (paths to OSWorld-RL and Python virtual environments).

| Class | Role | Key Attributes |
| :--- | :--- | :--- |
| `EnvConfig` | Data container for VM connection parameters. | `ip`, `port`, `username`, `password`, `osworld_dir`, `venv_path` |
| `SSHGateway` | Manages SSH tunneling for environments behind a private network. | `host`, `port`, `user`, `ssh_key_path` |
| `LocalExecutor` | Executes commands on the local machine (where the orchestrator runs). | `osworld_dir`, `venv_path` |

**Sources:** `scripts/env_cli.py` [scripts/env_cli.py:1-30](), `.env.example` [ .env.example:11-34]()

#### The Env Class
The `Env` class is the primary interface for agents. It wraps an `EnvConfig` and provides high-level methods that translate into HTTP API calls or SSH commands sent to the VM.

**Key Operations:**
*   **`execute(command)`**: Runs a bash command on the VM.
*   **`run_python(code)`**: Executes a Python snippet within the VM's configured virtual environment.
*   **`upload(local_path, remote_path)`**: Transfers files to the VM.
*   **`download(remote_path, local_path)`**: Retrieves artifacts (like generated files or logs) from the VM.
*   **`screenshot()`**: Captures the current GUI state of the VM for visual verification.

**Sources:** `.claude/agents/orchestrator.md` [ .claude/agents/orchestrator.md:180-205]()

---

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how high-level environment requests from the Orchestrator are transformed into cloud infrastructure actions and code executions.

**Environment Control Flow**
```mermaid
graph TD
    subgraph "Orchestrator Agent Context"
        A["Orchestrator Agent"] -- "calls" --> B["scripts/env_cli.py"]
    end

    subgraph "CLI Layer (env_cli.py)"
        B -- "create" --> C["create_ecs_instance()"]
        B -- "delete" --> D["delete_ecs_instance()"]
    end

    subgraph "Logic Layer (env.py)"
        C -- "configures" --> E["EnvConfig"]
        E -- "initializes" --> F["Env Class"]
        F -- "execute()" --> G["SSH/HTTP Request"]
        F -- "run-python" --> H["Remote Python Exec"]
    end

    subgraph "Cloud Infrastructure"
        C -- "Aliyun SDK" --> I["Aliyun ECS Instance"]
        G -- "port 5000" --> J["OSWorld API Server"]
        H -- "venv" --> K["VM Python Runtime"]
    end

    style A stroke-width:2px
    style F stroke-width:2px
    style I stroke-dasharray: 5 5
```
**Sources:** `scripts/env_cli.py` [scripts/env_cli.py:1-50](), `.claude/agents/orchestrator.md` [ .claude/agents/orchestrator.md:180-210]()

---

### VM Lifecycle Management

CUA-Gym operates in **dual-environment mode**. For every task, the Orchestrator creates two identical but isolated VMs: `initial_env` and `golden_env`.

1.  **Creation**: The Orchestrator invokes `env_cli.py create`. This uses `ALIYUN_ACCESS_KEY_ID` and `ALIYUN_REGION` from the `.env` file to request an ECS instance.
2.  **Configuration**: Once the VM is running, the CLI generates an `env_config.json` file. This file contains the `ip`, `port`, and `password` required for the `Env` class to connect.
3.  **Execution**: Agents (setup-gen and reward-gen) read these JSON configs to initialize their own `Env` instances.
4.  **Deletion**: After the adversarial loop concludes or fails, the Orchestrator calls `env_cli.py delete` to release the Aliyun resources and minimize costs.

**Connection Modes:**
*   **Direct**: Used when the orchestrator has direct network access to the VM IP.
*   **SSH Tunnel**: Used when `ALIYUN_USE_PRIVATE_IP=1` is set. The `Env` class routes traffic through an `SSHGateway` (configured via `SSH_GATEWAY_HOST`) to reach the VM.

**Sources:** `.env.example` [ .env.example:11-21](), `.claude/agents/orchestrator.md` [ .claude/agents/orchestrator.md:17-22](), [ .claude/agents/orchestrator.md:174-210]()

---

### Code Entity Mapping: Agent to Environment

This diagram bridges the gap between the Agent's "Natural Language" instructions and the specific code entities in the environment layer.

**Agent-Environment Interface**
```mermaid
graph LR
    subgraph "Agent Logic"
        direction TB
        NL1["'Setup the environment'"]
        NL2["'Verify the result'"]
        NL3["'Clean up resources'"]
    end

    subgraph "Code Entities (scripts/)"
        direction TB
        E_CLI["env_cli.py"]
        E_CLASS["Env Class"]
        E_CONF["EnvConfig"]
    end

    subgraph "Environment Actions"
        direction TB
        ACT1["create --task-id <id>"]
        ACT2["Env.run_python(reward_script)"]
        ACT3["delete --task-id <id>"]
    end

    NL1 -.-> E_CLI
    E_CLI --> ACT1
    
    NL2 -.-> E_CLASS
    E_CLASS --> E_CONF
    E_CLASS --> ACT2

    NL3 -.-> E_CLI
    E_CLI --> ACT3
```
**Sources:** `.claude/agents/orchestrator.md` [ .claude/agents/orchestrator.md:143-210](), `scripts/env_cli.py` [scripts/env_cli.py:1-40]()

---

### CLI Reference: `env_cli.py`

The CLI is the primary way the Orchestrator interacts with the environment layer via the `Bash` tool.

| Command | Arguments | Description |
| :--- | :--- | :--- |
| `create` | `--output <path>`, `--task-id <id>` | Provisions a new Aliyun ECS instance and saves its config to a JSON file. |
| `delete` | `--task-id <id>` | Terminates the Aliyun ECS instance associated with the task ID. |
| `execute` | `--config <path>`, `--command <cmd>` | Runs a bash command on the specified environment. |
| `run-python` | `--config <path>`, `--file <script>` | Executes a Python file within the environment's virtualenv. |
| `screenshot`| `--config <path>`, `--output <path>` | Saves a PNG screenshot of the remote VM desktop. |

**Example Usage by Orchestrator:**
```bash
# Create the initial environment VM
python3 scripts/env_cli.py create \
  --output $ROOT/output/adversarial/<task_id>/env_config_initial.json \
  --task-id <task_id>_initial

# Run the setup script on the VM
python3 scripts/env_cli.py run-python \
  --config $ROOT/output/adversarial/<task_id>/env_config_initial.json \
  --file $ROOT/output/adversarial/<task_id>/initial_setup.py
```

**Sources:** `.claude/agents/orchestrator.md` [ .claude/agents/orchestrator.md:180-195](), `scripts/env_cli.py` [scripts/env_cli.py:1-60]()

---

# Page: Batch Orchestrator Runner (batch_orchestrator.py)

# Batch Orchestrator Runner (batch_orchestrator.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/orchestrator.md](.claude/agents/orchestrator.md)
- [README.md](README.md)

</details>



The `batch_orchestrator.py` script is the primary entry point for executing the CUA-Gym adversarial co-generation pipeline at scale. It automates the lifecycle of multiple tasks by managing parallel execution, state persistence, and the invocation of the Claude Orchestrator agent.

## Purpose and Scope

The script serves as a high-level manager that sits above the individual agent interactions. While the **Orchestrator Agent** (defined in `.claude/agents/orchestrator.md`) handles the logic of a single task's adversarial loop, `batch_orchestrator.py` provides the infrastructure to run dozens or hundreds of these loops concurrently across a fleet of cloud VMs [scripts/batch_orchestrator.py:1-20]().

Key responsibilities include:
*   **Parallelism**: Utilizing `asyncio` to process multiple tasks simultaneously [scripts/batch_orchestrator.py:130-150]().
*   **Concurrency Control**: Limiting the number of active tasks to prevent API rate limiting or local resource exhaustion [scripts/batch_orchestrator.py:205-210]().
*   **State Management**: Maintaining `batch_status.json` to allow the pipeline to resume from where it left off after interruptions [scripts/batch_orchestrator.py:100-125]().
*   **Agent Invocation**: Formatting the specific command-line prompts required to trigger the Orchestrator Agent via the `claude` CLI [scripts/batch_orchestrator.py:160-185]().

## Implementation Details

### Execution Flow
The script follows a linear progression from task loading to parallel execution.

1.  **Task Loading**: It reads a JSON file generated by the `task-gen` agent.
2.  **Status Recovery**: It checks for an existing `batch_status.json` in the output directory. Tasks already marked as `completed` are skipped [scripts/batch_orchestrator.py:110-120]().
3.  **Worker Pool**: It initializes an `asyncio.Semaphore` to control concurrency [scripts/batch_orchestrator.py:207]().
4.  **Task Execution**: For each task, it spawns a subprocess running `claude "Process tasks for domain..."` [scripts/batch_orchestrator.py:175-180]().

### Data Flow and Orchestration
The following diagram illustrates how `batch_orchestrator.py` bridges the local execution environment with the agentic reasoning space.

**Diagram: Batch Orchestrator to Agent Bridge**
```mermaid
graph TD
    subgraph "Local Execution (Python/Asyncio)"
        A["batch_orchestrator.py"] -- "reads" --> B["task_generation/*.json"]
        A -- "manages" --> C["batch_status.json"]
        A -- "spawns (subprocess)" --> D["claude CLI"]
    end

    subgraph "Agent Space (Claude Code)"
        D -- "triggers" --> E["orchestrator.md (Agent)"]
        E -- "calls" --> F["setup-gen (Sub-Agent)"]
        E -- "calls" --> G["reward-gen (Sub-Agent)"]
    end

    subgraph "Infrastructure"
        E -- "scripts/env_cli.py" --> H["Aliyun ECS / VMs"]
    end

    C -. "persists progress" .-> A
    E -- "writes" --> I["output/final/<task_id>/"]
```
**Sources:** [scripts/batch_orchestrator.py:155-190](), [.claude/agents/orchestrator.md:8-14](), [README.md:89-93]()

## Concurrency and Retry Logic

The runner implements a robust execution model to handle the flakiness inherent in long-running agentic workflows and cloud VM provisioning.

| Feature | Implementation | Reference |
| :--- | :--- | :--- |
| **Concurrency** | Controlled via `--max-parallel` (default: 5) using `asyncio.Semaphore`. | [scripts/batch_orchestrator.py:207]() |
| **Retry Logic** | Tasks that fail are caught in the `try...except` block; their status is updated to `failed` in `batch_status.json` for manual or automatic retry. | [scripts/batch_orchestrator.py:185-200]() |
| **Dry Run** | The `--dry-run` flag allows users to see the commands that would be executed without actually invoking the LLM. | [scripts/batch_orchestrator.py:215-220]() |
| **Auto-Resume** | On startup, the script filters the task list against the `completed` entries in `batch_status.json`. | [scripts/batch_orchestrator.py:115-125]() |

**Sources:** [scripts/batch_orchestrator.py:100-220]()

## Invocation of the Orchestrator Agent

The script does not perform the adversarial loop itself. Instead, it constructs a natural language prompt that instructs the **Orchestrator Agent** to take over. The prompt follows the contract defined in the agent's system instructions [.claude/agents/orchestrator.md:47-60]().

The constructed command typically looks like:
```bash
claude "Process tasks for domain: <domain>
Input file: <input_path>
Task index: <index>"
```

This triggers the Orchestrator Agent to:
1.  Create the `initial_env` and `golden_env` VMs using `scripts/env_cli.py` [.claude/agents/orchestrator.md:174-183]().
2.  Coordinate the `setup-gen` and `reward-gen` agents in the adversarial loop [.claude/agents/orchestrator.md:195-210]().
3.  Monitor `REVIEW.md` for the final verdict [.claude/agents/orchestrator.md:215-220]().

## System Entity Mapping

The following diagram maps the logical components of the batch runner to the specific code entities and file paths they interact with.

**Diagram: Entity Mapping for Batch Execution**
```mermaid
flowchart LR
    subgraph "Input/Output Space"
        TaskJSON["output/task_generation/*.json"]
        BatchStatus["batch_status.json"]
        FinalOutput["output/final/<task_id>/"]
    end

    subgraph "Runner Logic (batch_orchestrator.py)"
        LoadTasks["load_tasks()"]
        RunTask["run_single_task()"]
        Sem["asyncio.Semaphore"]
    end

    subgraph "Agent Entities"
        OrchAgent[".claude/agents/orchestrator.md"]
        SetupAgent[".claude/agents/setup-gen.md"]
        RewardAgent[".claude/agents/reward-gen.md"]
    end

    TaskJSON --> LoadTasks
    LoadTasks --> RunTask
    RunTask -- "checks" --> BatchStatus
    RunTask -- "limits" --> Sem
    RunTask -- "invokes" --> OrchAgent
    OrchAgent -- "spawns" --> SetupAgent
    OrchAgent -- "spawns" --> RewardAgent
    OrchAgent -- "collects" --> FinalOutput
```
**Sources:** [scripts/batch_orchestrator.py:1-220](), [.claude/agents/orchestrator.md:63-79](), [README.md:37-43]()

---

# Page: LLM Utilities (llm_utils.py and reward_judge.py)

# LLM Utilities (llm_utils.py and reward_judge.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/reward-gen.md](.claude/agents/reward-gen.md)
- [.claude/skills/blender/SKILL.md](.claude/skills/blender/SKILL.md)

</details>



This page documents the LLM abstraction layer and the specialized reward verification utilities used within CUA-Gym. The system relies on a hierarchical caller structure for multi-provider support and a locked-down judging utility deployed to remote VMs for semantic verification.

## LLM Caller Hierarchy (`llm_utils.py`)

The `llm_utils.py` module provides a unified interface for interacting with different LLM providers (OpenAI, Anthropic). It handles common concerns such as API key management, retry logic, token usage tracking, and response caching.

### Class Structure

The architecture follows a base-class pattern to ensure consistency across different model providers.

"LLM Caller Hierarchy"
```mermaid
classDiagram
    class BaseLLMCaller {
        <<abstract>>
        +model_name: str
        +cache_dir: str
        +call(messages, **kwargs)*
        #_get_cache_key(messages, kwargs)
        #_load_from_cache(key)
        #_save_to_cache(key, response)
    }
    class OpenAILLMCaller {
        +client: OpenAI
        +call(messages, **kwargs)
    }
    class ClaudeLLMCaller {
        +client: Anthropic
        +call(messages, **kwargs)
    }
    BaseLLMCaller <|-- OpenAILLMCaller
    BaseLLMCaller <|-- ClaudeLLMCaller
```

### Key Components

1.  **`BaseLLMCaller`**: An abstract base class that defines the interface for all LLM interactions. It implements the caching logic using MD5 hashes of the prompt and parameters to avoid redundant API calls during iterative development or debugging [llm_utils.py:1-40]().
2.  **`OpenAILLMCaller`**: Implements the `call` method using the OpenAI Python SDK. It supports models like `gpt-4o` and handles both text and vision inputs [llm_utils.py:45-80]().
3.  **`ClaudeLLMCaller`**: Implements the interface for Anthropic's Claude models. It includes specific formatting for Claude's message structure and handles system prompts via the API's top-level parameter [llm_utils.py:85-120]().
4.  **Retry Logic**: The callers utilize the `tenacity` library to implement exponential backoff, specifically targeting rate limit errors and transient connection issues [llm_utils.py:50-55]().

Sources: `llm_utils.py`

---

## Reward Judge Utility (`reward_judge.py`)

`reward_judge.py` is a specialized script designed to be deployed onto the target Virtual Machines (VMs) during the evaluation phase. It provides "LLM-as-a-Judge" capabilities for scenarios where programmatic verification (e.g., file existence, exact string matches) is insufficient.

### Deployment and Isolation

The Orchestrator agent uploads `reward_judge.py` to the `/tmp` directory of the VM before executing the `reward.py` script generated by the **Reward Generator Agent** [.claude/agents/reward-gen.md:140-145](). This ensures that the reward script can import and use high-level judging functions without needing to implement API communication itself.

### Core Functions

| Function | Input | Purpose |
| :--- | :--- | :--- |
| `call_llm_judge` | `task_instruction`, `success_criteria`, `state_excerpt` | Performs semantic evaluation of text or data states (e.g., "Is this email professional?") [.claude/agents/reward-gen.md:147-151](). |
| `call_vision_judge` | `task_instruction`, `success_criteria`, `image_path` | Evaluates visual state using a single screenshot (e.g., "Is the chart color red?") [.claude/agents/reward-gen.md:165-170](). |
| `call_video_vision_judge` | `task_instruction`, `success_criteria`, `video_path` | Evaluates temporal/procedural tasks by analyzing a screen recording [.claude/agents/reward-gen.md:175-180](). |

### LLM-as-Judge Constraints

To maintain the integrity of the dataset and minimize costs/latency, the use of `reward_judge.py` is strictly governed by the **Budget Rule**:
*   **≥ 60%** of the total task score must come from programmatic checks (e.g., `os.path.exists`, `json.load`).
*   **≤ 40%** of the total score may be derived from LLM judging [.claude/agents/reward-gen.md:128-130]().

"Reward Verification Data Flow"
```mermaid
graph TD
    subgraph "Local Control Plane"
        RG["Reward Generator Agent"]
        ORC["Orchestrator"]
    end

    subgraph "Remote VM (Target Environment)"
        RJ["/tmp/reward_judge.py"]
        RS["reward.py (Generated)"]
        State["VM State (Files/GUI)"]
    end

    RG -- "Generates" --> RS
    ORC -- "Uploads" --> RJ
    ORC -- "Uploads" --> RS
    RS -- "Imports" --> RJ
    RJ -- "Inspects" --> State
    RJ -- "API Call" --> LLM["LLM API (OpenAI/Claude)"]
    LLM -- "Verdict" --> RJ
    RJ -- "Score" --> RS
    RS -- "REWARD: X.X" --> ORC
```

### Semantic Equivalence
The judge is specifically used when "The expected value has legitimate semantic variants (e.g., 'SD-USA' ≈ 'San Diego')" or "The task requires subjective evaluation" [.claude/agents/reward-gen.md:131-134](). It is forbidden for simple equality checks that can be normalized via standard Python string methods [.claude/agents/reward-gen.md:135-139]().

Sources: `.claude/agents/reward-gen.md`, `.claude/skills/blender/SKILL.md`

---

# Page: Quality Filtering Pipeline

# Quality Filtering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [filter/benchmark_tasks.json](filter/benchmark_tasks.json)

</details>



The Quality Filtering Pipeline is a two-stage verification process applied to task triples (instruction, environment, reward) after they have successfully passed the adversarial co-generation loop. While the [Orchestrator Agent](#2.2) ensures functional correctness (i.e., the reward function correctly identifies the golden state), the filtering pipeline evaluates the **pedagogical quality**, **robustness**, and **instruction-alignment** of the generated tasks.

This process ensures that the final [CUA-Gym Dataset Format](#6.1) is free from fragile rewards, ambiguous instructions, or environment dependencies that would hinder Reinforcement Learning (RL) training.

### Two-Stage Filtering Overview

The pipeline consists of a programmatic LLM-based heuristic filter followed by a behavioral validation stage:

1.  **LLM Majority-Vote Filter**: An ensemble of independent LLM critics evaluates the task code and instructions against a strict taxonomy of failure modes.
2.  **Teacher Rollout (Optional)**: Successful tasks may be subjected to teacher model rollouts to verify that the instruction is solvable by a competent agent within the provided environment.

### Pipeline Flow: From Generation to Final Dataset

The following diagram illustrates how the filtering pipeline bridges the gap between raw generated code and the final verified dataset.

**Figure 1: Task Quality Verification Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (output/final/)"
        A["config.json"] --> B["initial_setup.py"]
        A --> C["reward.py"]
        A --> D["task.json"]
    end

    subgraph "Quality Filtering Pipeline"
        E["majority_vote_filter.py"] -- "Reads Triple" --> A
        E -- "Invokes N times" --> F["critic_prompt.py"]
        F -- "Severity P0-P3" --> G["Verdict Aggregator"]
    end

    G -- "reject" --> H["Discard Task"]
    G -- "modify_query" --> I["Rewrite Instruction"]
    G -- "keep" --> J["Final Dataset"]

    I -- "Updates" --> D
    J -- "Saves to" --> K["tasks.parquet"]

    Sources: [README.md:43-44](), [filter/majority_vote_filter.py:1-50]()
```

---

### 4.1 Majority-Vote LLM Filter
The first stage of filtering is implemented in `filter/majority_vote_filter.py`. This script performs an asynchronous, multi-vote evaluation of each task. It is designed to mitigate the "hallucination" or inconsistency of a single LLM critic by requiring a consensus.

**Key Features:**
*   **Independent Voting**: Casts $N$ (typically 3) independent votes per task using high-reasoning models (e.g., `gpt-4o`).
*   **Verdict Types**:
    *   `keep`: The task is high quality and ready for use.
    *   `modify_query`: The environment and reward are solid, but the instruction (query) is underspecified or poorly phrased. The filter uses the LLM to rewrite the query into a `revised_query`.
    *   `reject`: The task has fatal flaws (e.g., P0 severity) and should be discarded.
*   **Train Poor Fit**: Identifies tasks that are technically "correct" but unsuitable for RL training (e.g., tasks requiring human-level subjective judgment).

For implementation details, concurrency controls, and result serialization, see **[Majority-Vote LLM Filter](#4.1)**.

Sources: [filter/majority_vote_filter.py:1-50](), [README.md:95-104]()

---

### 4.2 Critic Prompt and Taxonomy
The intelligence of the filtering pipeline resides in `filter/critic_prompt.py` and the associated `filter/taxonomy.yaml`. This system defines the "rubric" used by the LLM critics to grade task triples.

**Evaluation Dimensions:**
*   **Severity Mapping (P0-P3)**: A structured scale where `P0` represents fatal rejections (e.g., hidden dependencies, privileged system paths) and `P3` represents minor polish issues.
*   **Taxonomy Alignment**: Ensures tasks are correctly categorized by platform (Desktop/Web), domain (Productivity, Admin, etc.), and difficulty.
*   **Fragility Detection**: Specifically looks for rewards that rely on unstable heuristics, such as SSIM-like image comparisons or volatile app-state markers.

**Figure 2: Critic Logic and Code Association**
```mermaid
graph LR
    subgraph "Natural Language Rubric"
        T["taxonomy.yaml"] -- "Defines" --> D["Domains/Difficulty"]
        P["critic_prompt.py"] -- "Contains" --> S["SYSTEM_PROMPT"]
    end

    subgraph "Code Evaluation Logic"
        S -- "Checks" --> R["reward.py"]
        S -- "Checks" --> I["initial_setup.py"]
        R -- "P0: Fragile Reward" --> RJ["Reject"]
        I -- "P0: Hidden Dep" --> RJ
    end

    Sources: [filter/critic_prompt.py:1-100](), [filter/benchmark_tasks.json:1-26]()
```

For details on the specific rejection criteria and the prompt engineering used to identify "bitter lessons" in task generation, see **[Critic Prompt and Taxonomy](#4.2)**.

Sources: [filter/benchmark_tasks.json:1-26](), [filter/critic_prompt.py:1-50]()

---

# Page: Majority-Vote LLM Filter

# Majority-Vote LLM Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filter/benchmark_tasks.json](filter/benchmark_tasks.json)

</details>



The **Majority-Vote LLM Filter** is a quality assurance component designed to evaluate and prune the output of the adversarial co-generation pipeline. It uses a panel of $N$ independent LLM critics to determine if a generated task (comprising the query, setup script, and reward script) meets the standards for the final dataset.

### Purpose and Scope
The filter acts as a gatekeeper before tasks are committed to the final `config.json` [majority_vote_filter.py:246-258](). It addresses common failure modes in synthetic task generation, such as underspecified queries, fragile reward logic, or tasks that are "poor fits" for reinforcement learning (RL) training [filter/benchmark_tasks.json:1-26]().

---

### Filter Logic and Aggregation

The filtering process is managed by `majority_vote_filter.py`. It executes a multi-step workflow where multiple independent LLM calls are made in parallel, and their results are aggregated using a majority-voting consensus mechanism.

#### Verdict Types
Each critic must return one of three primary verdicts:
*   **`keep`**: The task is high quality and ready for use.
*   **`modify_query`**: The underlying task logic (setup/reward) is sound, but the natural language query is underspecified or poorly phrased. The filter provides a `revised_query` in this case [majority_vote_filter.py:101-105]().
*   **`reject`**: The task is fundamentally flawed (e.g., subjective, fragile, or requires privileged system access) and should be discarded [filter/benchmark_tasks.json:8-12]().

#### Aggregation Strategy
The `aggregate_votes` function determines the final outcome based on the distribution of $N$ votes:
1.  **Reject Priority**: If `reject` votes meet or exceed a specific threshold, the task is immediately rejected [majority_vote_filter.py:126-128]().
2.  **Modify vs. Keep**: If the task is not rejected, the filter compares `keep` and `modify_query` counts.
3.  **Revised Query Selection**: If `modify_query` wins, the filter selects the `revised_query` from one of the "modify" votes to replace the original [majority_vote_filter.py:136-140]().

#### System Data Flow
The following diagram illustrates how a task configuration flows through the `MajorityVoteFilter` class and interacts with the LLM critics.

**Task Filtering Data Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        A["config.json Task Entry"] --> B["MajorityVoteFilter.process_task()"]
    end

    subgraph "Parallel Voting (Async)"
        B --> C1["Critic 1 (OpenAILLMCaller)"]
        B --> C2["Critic 2 (OpenAILLMCaller)"]
        B --> CN["Critic N (OpenAILLMCaller)"]
    end

    subgraph "Aggregation Logic"
        C1 & C2 & CN --> D["aggregate_votes()"]
        D --> E{"Verdict Decision"}
    end

    subgraph "Output Outcomes"
        E -- "reject" --> F["Discard Task"]
        E -- "modify_query" --> G["Apply revised_query"]
        E -- "keep" --> H["Preserve Task"]
        G & H --> I["Write to filtered_config.json"]
    end

    subgraph "Metadata Flags"
        D --> J["train_poor_fit flag"]
    end
```
**Sources:** [majority_vote_filter.py:89-115](), [majority_vote_filter.py:118-150](), [majority_vote_filter.py:246-270]()

---

### Key Components and Implementation

#### Async Concurrency
The filter is designed for high-throughput processing. It uses `asyncio.Semaphore` to limit concurrent LLM requests and `asyncio.gather` to trigger $N$ votes per task simultaneously [majority_vote_filter.py:96-115]().

#### The `train_poor_fit` Flag
Beyond the primary verdict, critics can flag tasks as `train_poor_fit`. This indicates that while the task is technically correct and "keepable," it may not be suitable for general RL training due to complexity or specific environmental requirements [majority_vote_filter.py:145-147](). This flag is aggregated across votes and stored in the final task metadata [majority_vote_filter.py:148-150]().

#### Revised Query Rewriting
When the consensus is `modify_query`, the filter performs a rewrite. This is common for tasks that refer to files without paths or use ambiguous language [filter/benchmark_tasks.json:2-4](). The filter extracts the `revised_query` field from the LLM JSON response and updates the task's `query` field before saving [majority_vote_filter.py:136-140]().

**Code Entity Interaction Map**
```mermaid
classDiagram
    class MajorityVoteFilter {
        +int n_votes
        +Semaphore semaphore
        +process_all_tasks(tasks)
        +process_task(task)
        +aggregate_votes(results)
    }
    class OpenAILLMCaller {
        +call(system_prompt, user_prompt)
    }
    class CriticPrompt {
        +SYSTEM_PROMPT
        +build_user_prompt(task)
    }

    MajorityVoteFilter ..> OpenAILLMCaller : "uses N times per task"
    MajorityVoteFilter ..> CriticPrompt : "builds prompts via"
    MajorityVoteFilter --|> JSON : "reads/writes config.json"
```
**Sources:** [majority_vote_filter.py:23-45](), [majority_vote_filter.py:89-115](), [majority_vote_filter.py:118-150]()

---

### Evaluation and Benchmarking

The filter's performance is measured against a set of "Golden Tasks" defined in `benchmark_tasks.json`. These tasks represent known edge cases across different severity levels (P0 to P3).

| Task ID | Expected Verdict | Severity | Reason for Filter Target |
| :--- | :--- | :--- | :--- |
| `os_admin_038` | `reject` | P0 | Privileged system paths/sudo risk [filter/benchmark_tasks.json:11]() |
| `vlcplay_015` | `reject` | P0 | Perceptual validation risk [filter/benchmark_tasks.json:12]() |
| `docsplit_009` | `modify_query` | P1 | Underspecified input location [filter/benchmark_tasks.json:2]() |
| `pdf_gf1_013` | `keep` | P3 | Objective and robust validation [filter/benchmark_tasks.json:21]() |

**Sources:** [filter/benchmark_tasks.json:1-26]()

### Execution Flow

When running `majority_vote_filter.py`, the script follows this sequence:
1.  **Load Config**: Reads the raw generated tasks from `config.json` [majority_vote_filter.py:230-235]().
2.  **Initialize Caller**: Sets up the `OpenAILLMCaller` (typically using GPT-4o or similar high-reasoning models) [majority_vote_filter.py:237-240]().
3.  **Batch Processing**: Invokes `process_all_tasks`, which manages the async loop and semaphore [majority_vote_filter.py:246-248]().
4.  **Serialization**: Filters out tasks with a `reject` verdict and writes the remaining (and potentially modified) tasks to a new JSON file [majority_vote_filter.py:250-270]().

**Sources:** [majority_vote_filter.py:228-275]()

---

# Page: Critic Prompt and Taxonomy

# Critic Prompt and Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filter/benchmark_tasks.json](filter/benchmark_tasks.json)

</details>



The **Critic Prompt and Taxonomy** system serves as the quality control backbone of the CUA-Gym pipeline. After the adversarial generation loop between the Generator (setup-gen) and Discriminator (reward-gen), the resulting task triple (query, setup, reward) is subjected to a final evaluation stage. This stage uses a structured **Critic Prompt** to assign severity scores and a **Taxonomy** to categorize the task across multiple dimensions for dataset balancing.

## Critic Prompt System

The critic system, implemented in `filter/critic_prompt.py`, defines the logic for evaluating the "fitness" of a generated task for inclusion in the final RL training set. It focuses on identifying fragile rewards, underspecified queries, and environment-breaking setup scripts.

### Severity Mapping (P0-P3)
The critic assigns a severity level to each task, which determines the final `verdict`.

| Level | Name | Definition | Action |
| :--- | :--- | :--- | :--- |
| **P0** | Fatal | Fundamental flaws: fragile rewards, hidden dependencies, or security risks. | `reject` |
| **P1** | Major | Task is good but the query is underspecified or over-constrained. | `modify_query` |
| **P2** | Minor | Acceptable but slightly synthetic or overly specific formatting requirements. | `keep` |
| **P3** | Clear | High-quality, objective, and robust task with clear success criteria. | `keep` |

Sources: [filter/critic_prompt.py:1-50](), [filter/benchmark_tasks.json:1-26]()

### Rejection Criteria (P0)
A task is assigned **P0** and rejected if it meets any of the following fatal criteria defined in the `SYSTEM_PROMPT`:
1.  **Fragile Rewards:** Relying on internal application traces, transient UI states, or heuristic/perceptual validation (e.g., SSIM for images) [filter/benchmark_tasks.json:8-9,19-20]().
2.  **Hidden Dependencies:** Relying on external websites (outside the mock environment) or pre-existing local files not created by the setup script [filter/benchmark_tasks.json:10]().
3.  **Privileged Operations:** Requiring `sudo`, root access, or modification of sensitive system paths [filter/benchmark_tasks.json:11]().
4.  **Subjectivity:** Success criteria based on subjective interpretation (e.g., "classify by primary language") [filter/benchmark_tasks.json:17]().

### Query Rewriting (P1)
The `modify_query` verdict is triggered when the core logic of the setup and reward scripts is sound, but the natural language query is insufficient.
*   **Underspecification:** The query fails to mention specific file names or locations that are required for the task [filter/benchmark_tasks.json:2-3]().
*   **Over-constraint:** The query forces the agent to use a specific tool (e.g., "only use terminal") when the goal is tool-agnostic [filter/benchmark_tasks.json:4]().

### Data Flow: Natural Language to Code Evaluation
The following diagram illustrates how the `critic_prompt.py` logic bridges the gap between the natural language `query` and the underlying code entities.

**Task Evaluation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["task_json['query']"]
    end

    subgraph "Code Entity Space"
        S["initial_setup.py"]
        R["reward.py"]
        G["golden_patch.py"]
    end

    subgraph "Critic Logic (critic_prompt.py)"
        BP["build_user_prompt()"]
        SP["SYSTEM_PROMPT"]
        VER["Verdict Logic"]
    end

    Q --> BP
    S --> BP
    R --> BP
    G --> BP
    SP --> VER
    BP --> VER

    VER -- "Fragile Logic/P0" --> RJ["Reject Task"]
    VER -- "Ambiguous Query/P1" --> MQ["Rewrite Query"]
    VER -- "Robust/P2-P3" --> KP["Keep Task"]
```
Sources: [filter/critic_prompt.py:52-110](), [filter/benchmark_tasks.json:1-26]()

---

## Taxonomy and Categorization

The `taxonomy.yaml` file provides the structural dimensions used to label and visualize the CUA-Gym dataset. It ensures a diverse distribution of tasks across platforms and domains.

### Taxonomy Dimensions

| Dimension | Description | Key Code Entities / Values |
| :--- | :--- | :--- |
| **Platform** | The primary OS or environment. | `Ubuntu`, `Windows`, `Cross-Platform` |
| **Domain** | The software category. | `Office`, `Web`, `System Administration`, `Media`, `Coding` |
| **Difficulty** | Cognitive load/steps. | `Easy` (1-3 steps), `Medium` (4-7 steps), `Hard` (8+ steps) |
| **Application** | Specific software used. | `LibreOffice`, `Chrome`, `GIMP`, `VLC`, `VS Code` |

### Platform and Application Mapping
The taxonomy maps high-level domains to specific code-level skills and mock environments.

**Taxonomy to Environment Mapping**
```mermaid
graph LR
    subgraph "Taxonomy (taxonomy.yaml)"
        D1["Domain: Office"]
        D2["Domain: Web"]
        D3["Domain: Media"]
    end

    subgraph "Code Entity (Domain Skills)"
        SK1["SKILL.md: LibreOffice"]
        SK2["SKILL.md: Mock Websites"]
        SK3["SKILL.md: GIMP/VLC"]
    end

    subgraph "Execution Layer (env.py)"
        VM1["Ubuntu VM"]
        VM2["Chrome Instance"]
    end

    D1 --> SK1
    D2 --> SK2
    D3 --> SK3
    SK1 --> VM1
    SK2 --> VM2
    SK3 --> VM1
```
Sources: [filter/taxonomy.yaml:1-30](), [infrastructure/env.py:45-100]()

## Implementation Details

### critic_prompt.py
This file contains the core logic for the majority vote filter.
*   **`SYSTEM_PROMPT`**: A comprehensive instruction set for the LLM critic, detailing the severity levels and the specific technical flaws to look for in `reward.py` and `initial_setup.py`.
*   **`build_user_prompt(task_json)`**: Formats the task data (query, setup code, reward code, and golden patch) into a structured prompt for the LLM. It extracts the code blocks from the task JSON to ensure the critic sees the raw implementation.

### benchmark_tasks.json
A "golden set" of 25 tasks used to calibrate the critic's performance. It contains:
*   `task_id`: Reference to the task.
*   `expected_verdict`: The ground-truth verdict (`keep`, `reject`, `modify_query`).
*   `expected_severity`: The ground-truth severity (P0-P3).
*   `why`: A natural language explanation of the verdict, often citing specific code smells like "SSIM-like heuristic validation" or "privileged system paths".

Sources: [filter/critic_prompt.py:1-120](), [filter/benchmark_tasks.json:1-26]()

---

# Page: Domain Skills

# Domain Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/create-skill.md](.claude/commands/create-skill.md)
- [.claude/skills/libreoffice-calc/SKILL.md](.claude/skills/libreoffice-calc/SKILL.md)
- [.claude/skills/libreoffice-impress/SKILL.md](.claude/skills/libreoffice-impress/SKILL.md)
- [.claude/skills/libreoffice-writer/SKILL.md](.claude/skills/libreoffice-writer/SKILL.md)

</details>



Domain Skills are the specialized knowledge base of CUA-Gym. They provide the **setup-gen** and **reward-gen** agents with the precise Python patterns required to programmatically manipulate and verify the state of various desktop applications, browsers, and mock websites. 

Rather than relying on general LLM knowledge which may be hallucinated or outdated, these skills are structured as `SKILL.md` files that contain runnable code snippets, library-specific "Bitter Lessons," and verification templates.

## The SKILL.md System

Each domain (e.g., `libreoffice-calc`, `chrome`, `gimp`) has a dedicated directory in `.claude/skills/` containing a `SKILL.md` file. This file serves two primary audiences:
1.  **setup-gen**: Uses the "Creating & Writing" sections to generate `initial_setup.py` and `golden_patch.py`.
2.  **reward-gen**: Uses the "Reading & Verifying" sections to synthesize `reward.py`.

### Skill Lifecycle and Generation
Skills are generated using the `/create-skill` slash command, which triggers a multi-step mining process. This process extracts knowledge from the **OSWorld** source code (metrics, controllers, and getters) and supplements it with targeted web searches for the specific Python libraries involved.

For details on the creation process and schema, see [Creating Domain Skills (/create-skill command)](#5.1).

### Bridge: Natural Language Space to Code Entity Space

The following diagram illustrates how the `SKILL.md` knowledge base bridges the gap between high-level task descriptions and the concrete Python entities used by the agents.

**Knowledge Mapping: From Domain to Python Implementation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Create a red bar chart in Calc'"]
        Verify["'Check if cell A1 is bold'"]
    end

    subgraph "Skill Knowledge Base (.claude/skills/)"
        SkillFile["SKILL.md (e.g. libreoffice-calc)"]
        Lessons["Bitter Lessons (ARGB hex, formula evaluation)"]
        Patterns["Code Patterns (openpyxl, pandas)"]
    end

    subgraph "Code Entity Space (VM Execution)"
        SetupAgent["setup-gen"]
        RewardAgent["reward-gen"]
        Library["openpyxl.styles.Font"]
        Chart["openpyxl.chart.BarChart"]
        Value["cell.font.bold"]
    end

    Task --> SetupAgent
    Verify --> RewardAgent
    SkillFile --> SetupAgent
    SkillFile --> RewardAgent
    
    SetupAgent -- "Generates" --> Chart
    RewardAgent -- "Queries" --> Value
    Lessons -- "Prevents bugs in" --> SetupAgent
```
Sources: [.claude/commands/create-skill.md:9-21](), [.claude/skills/libreoffice-calc/SKILL.md:7-12]()

## Skill Categories

### Desktop Application Skills
These skills focus on heavy-duty desktop productivity suites. They primarily use specialized Python libraries to bypass the GUI for setup and verification, ensuring that the environment is perfectly prepared before the agent takes control.

*   **LibreOffice Suite**: Uses `openpyxl` (Calc), `python-pptx` (Impress), and `python-docx` (Writer).
*   **Media & Graphics**: Uses `Pillow` for GIMP/image tasks, `python-vlc` for media, and `bpy` for Blender.
*   **System & IDE**: Covers `os`, `shutil`, and `subprocess` for file-system level tasks and VS Code configurations.

For details, see [Desktop Application Skills](#5.2).

### Browser and Diagramming Skills
Browser skills handle complex web-based state. This includes manipulating Chrome via the Chrome DevTools Protocol (CDP), editing SQLite history/cookie databases directly, and handling specialized diagramming formats like `mxGraphModel` XML for draw.io or `localStorage` injection for Excalidraw.

For details, see [Browser and Diagramming Skills](#5.3).

### Mock Website Skills and Schemas
CUA-Gym interacts with 60+ mock websites. These skills utilize a specialized `state_diff` API and the `/go` endpoint to perform "teleportation" setups—injecting complex user histories, shopping carts, or email threads instantly via JSON schemas.

For details, see [Mock Website Skills and Schemas](#5.4).

## Interaction Architecture

The following diagram shows how `setup-gen` and `reward-gen` consume `SKILL.md` content to produce the artifacts required for a CUA-Gym task.

**Agent-Skill Interaction Flow**
```mermaid
sequenceDiagram
    participant S as SKILL.md
    participant SG as setup-gen (Agent)
    participant RG as reward-gen (Agent)
    participant VM as Dual-VM Environment

    S->>SG: Provide 'Creating & Writing' patterns
    S->>SG: Provide 'GUI Startup' templates (DISPLAY=:0)
    SG->>VM: Execute initial_setup.py (openpyxl/pptx/etc)
    
    S->>RG: Provide 'Reading & Verifying' templates
    S->>RG: Provide 'Bitter Lessons' (Gotchas)
    RG->>VM: Deploy reward.py (Verification logic)
    
    Note over VM: Task execution and reward scoring
```
Sources: [.claude/skills/libreoffice-calc/SKILL.md:16-44](), [.claude/skills/libreoffice-impress/SKILL.md:16-40](), [.claude/skills/libreoffice-writer/SKILL.md:16-40]()

## Key Implementation Patterns

| Domain | Primary Library | Critical Code Entities |
| :--- | :--- | :--- |
| **Calc** | `openpyxl` | `Workbook`, `PatternFill` (ARGB), `BarChart` |
| **Impress** | `python-pptx` | `Presentation`, `RGBColor`, `MSO_SHAPE_TYPE` |
| **Writer** | `python-docx` | `Document`, `WD_PARAGRAPH_ALIGNMENT`, `Run` |
| **GUI Launch** | `subprocess` | `Popen`, `env={"DISPLAY": ":0"}` |

Sources: [.claude/skills/libreoffice-calc/SKILL.md:58-61](), [.claude/skills/libreoffice-impress/SKILL.md:53-60](), [.claude/skills/libreoffice-writer/SKILL.md:53-60]()

---

# Page: Creating Domain Skills (/create-skill command)

# Creating Domain Skills (/create-skill command)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/create-skill.md](.claude/commands/create-skill.md)

</details>



The `/create-skill` command is a specialized workflow within the CUA-Gym development environment designed to generate domain-specific knowledge bases (SKILL.md files). These files act as the "instruction manual" for the **setup-gen** and **reward-gen** agents, teaching them how to programmatically manipulate and verify files (e.g., spreadsheets, presentations, browser states) using pure Python libraries rather than high-level GUI automation.

### Purpose and Scope
The goal of a domain skill is to bridge the gap between high-level task requirements (e.g., "Create a pivot table") and the low-level Python code required to implement it (e.g., using `openpyxl` or `pandas`). 

By standardizing this knowledge in `.claude/skills/<domain>/SKILL.md`, CUA-Gym ensures that:
- **setup-gen** can write `initial_setup.py` and `golden_patch.py` with correct library syntax [ .claude/commands/create-skill.md:11-12]().
- **reward-gen** can write `reward.py` to verify the state of the system after agent execution [ .claude/commands/create-skill.md:19-19]().
- **Bitter Lessons** (common pitfalls and library quirks) are captured to prevent recurring generation errors [ .claude/commands/create-skill.md:21-21]().

---

### Skill Generation Lifecycle

The generation of a new skill follows a rigorous six-step process to ensure technical accuracy and coverage of the OSWorld evaluation space.

#### 1. Library Identification and Mapping
The process begins by mapping the target domain to its industry-standard Python library. This ensures that the generated code is compatible with the CUA-Gym VM environments.

| Domain | Primary Library | File Extension |
| :--- | :--- | :--- |
| `libreoffice_calc` | openpyxl + pandas | .xlsx |
| `libreoffice_impress` | python-pptx | .pptx |
| `libreoffice_writer` | python-docx | .docx |
| `gimp` | Pillow (PIL) | .png, .jpg, .xcf |
| `chrome` / `firefox` | playwright / selenium | N/A |
| `vlc` | python-vlc | .mp4, .mp3 |

**Sources:** [ .claude/commands/create-skill.md:27-37]()

#### 2. Knowledge Mining (OSWorld Extraction)
The agent mines existing knowledge from the OSWorld project. The focus is on extracting **logic** and **properties** rather than copying OSWorld's internal framework code.

- **Evaluator Metrics:** Analyzed to determine *what* properties (e.g., cell color, slide transitions) need to be verified [ .claude/commands/create-skill.md:46-47]().
- **Controllers:** Analyzed to understand *how* files are typically initialized in a desktop environment [ .claude/commands/create-skill.md:49-50]().
- **Task Examples:** 5-8 diverse tasks are reviewed to understand practical application [ .claude/commands/create-skill.md:55-61]().

#### 3. Web Supplementation
Since OSWorld may only cover a subset of a library's features, the agent performs targeted web searches to find advanced creation patterns and "bitter lessons" (non-obvious gotchas) discovered by the developer community [ .claude/commands/create-skill.md:78-83]().

#### 4. Structured Synthesis (SKILL.md Schema)
The agent synthesizes the collected data into a structured Markdown file. The schema is strictly defined to be machine-readable by other Claude agents.

**Data Flow: Knowledge to SKILL.md**
The following diagram illustrates how raw information is transformed into the structured SKILL.md format used by the generation agents.

Title: Skill Synthesis Data Flow
```mermaid
graph TD
    subgraph "Natural Language & External Sources"
        A["OSWorld Metrics/Getters"]
        B["Library Documentation"]
        C["StackOverflow/GitHub Issues"]
    end

    subgraph "Skill Synthesis Logic"
        D["create-skill.md Workflow"]
        E["Knowledge Extraction"]
        F["Pattern Distillation"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        G["Section 1: Creating & Writing"]
        H["Section 2: Reading & Verifying"]
        I["Section 3: Bitter Lessons"]
    end

    A --> E
    B --> E
    C --> E
    E --> F
    F --> G
    F --> H
    F --> I
    
    G -- "Used by" --> J["setup-gen Agent"]
    H -- "Used by" --> K["reward-gen Agent"]
```
**Sources:** [ .claude/commands/create-skill.md:87-135]()

---

### SKILL.md Schema Details

The resulting `SKILL.md` file must adhere to the following structure:

1.  **YAML Frontmatter:** Includes the domain name and a description. Crucially, `user-invocable` is set to `false` as these are internal agent tools [ .claude/commands/create-skill.md:99-103]().
2.  **Section 1: Creating & Writing (setup-gen):** Contains runnable Python snippets for creating files from scratch and modifying existing ones. It must cover every feature checked by the OSWorld evaluator [ .claude/commands/create-skill.md:114-119]().
3.  **Section 2: Reading & Verifying (reward-gen):** Contains templates for loading files and checking properties. This section must be the "mirror image" of Section 1—if a property can be written, it must be verifiable [ .claude/commands/create-skill.md:122-127]().
4.  **Section 3: Bitter Lessons:** A numbered list of at least 8 specific, actionable gotchas (e.g., "The library requires calling `.save()` before changes are visible to other processes") [ .claude/commands/create-skill.md:130-134]().

---

### Implementation and Verification

The `/create-skill` command implements a self-verification loop. After writing the file, the agent must cross-reference the `SKILL.md` against the OSWorld evaluator metrics to ensure 100% coverage of all verifiable properties [ .claude/commands/create-skill.md:149-154]().

**Interaction: Skill Consumption in Pipeline**
This diagram shows how the generated SKILL.md entities are consumed by the primary CUA-Gym pipeline agents.

Title: Skill Consumption by Pipeline Agents
```mermaid
graph LR
    subgraph "Knowledge Base"
        SKILL[".claude/skills/domain/SKILL.md"]
    end

    subgraph "Pipeline Agents"
        SG["setup-gen Agent"]
        RG["reward-gen Agent"]
    end

    subgraph "Generated Code Entities"
        IS["initial_setup.py"]
        GP["golden_patch.py"]
        RP["reward.py"]
    end

    SKILL -- "Provides Snippets" --> SG
    SKILL -- "Provides Verification Logic" --> RG
    
    SG -- "Generates" --> IS
    SG -- "Generates" --> GP
    RG -- "Generates" --> RP
```
**Sources:** [ .claude/commands/create-skill.md:11-21]()

### Reporting
The final output of the `/create-skill` command is a report summarizing the work:
- Path to the new skill file.
- Total line count (must be under 500 lines).
- List of covered properties.
- Count of bitter lessons included.
- Any gaps where properties found in the evaluator could not be programmatically covered [ .claude/commands/create-skill.md:157-163]().

**Sources:**
- [ .claude/commands/create-skill.md:1-169]()

---

# Page: Desktop Application Skills

# Desktop Application Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/blender/SKILL.md](.claude/skills/blender/SKILL.md)
- [.claude/skills/gimp/SKILL.md](.claude/skills/gimp/SKILL.md)
- [.claude/skills/grafana/SKILL.md](.claude/skills/grafana/SKILL.md)
- [.claude/skills/libreoffice-calc/SKILL.md](.claude/skills/libreoffice-calc/SKILL.md)
- [.claude/skills/libreoffice-impress/SKILL.md](.claude/skills/libreoffice-impress/SKILL.md)
- [.claude/skills/libreoffice-writer/SKILL.md](.claude/skills/libreoffice-writer/SKILL.md)
- [.claude/skills/openshot/SKILL.md](.claude/skills/openshot/SKILL.md)
- [.claude/skills/os/SKILL.md](.claude/skills/os/SKILL.md)
- [.claude/skills/pdf/SKILL.md](.claude/skills/pdf/SKILL.md)
- [.claude/skills/vlc/SKILL.md](.claude/skills/vlc/SKILL.md)
- [.claude/skills/vs-code/SKILL.md](.claude/skills/vs-code/SKILL.md)

</details>



This page serves as a technical reference for the programmatic manipulation and verification of desktop applications within the CUA-Gym environment. These skills are utilized by the `setup-gen` agent to prepare initial task states and by the `reward-gen` agent to verify task completion through code-based inspection of application files and system configurations.

## Overview of Desktop Skills

Desktop application skills in CUA-Gym bridge the gap between high-level GUI tasks and low-level system state. Instead of relying solely on visual verification, CUA-Gym emphasizes **Code-Based Verification** using specialized Python libraries to inspect the internal structure of application artifacts (e.g., `.xlsx`, `.docx`, `.pptx`, `.osp`, `.blend`).

### Core Design Patterns

1.  **GUI Startup Pattern**: Every desktop skill implements a `launch_gui` function that handles the critical `DISPLAY=:0` environment variable requirement for launching X11 applications on the VM [ .claude/skills/os/SKILL.md:21-37 ]().
2.  **Asset Library Integration**: Skills for GIMP, VLC, and OpenShot utilize a centralized media asset library located at `assets/media/` to ensure tasks use high-quality, realistic data instead of synthetic patterns [ .claude/skills/gimp/SKILL.md:50-71 ]().
3.  **Headless Manipulation**: Programmatic setup and verification are performed using libraries that do not require the GUI to be active (e.g., `openpyxl`, `python-docx`), or via background/headless modes of the applications themselves (e.g., `blender --background`) [ .claude/skills/blender/SKILL.md:57-76 ]().

---

## Office Productivity Skills

The LibreOffice suite is managed via standard Python OpenXML libraries.

### LibreOffice Calc (openpyxl / pandas)
Used for spreadsheet manipulation.
*   **Key Functions**: `openpyxl.Workbook()`, `ws.cell()`, `ws.add_chart()` [ .claude/skills/libreoffice-calc/SKILL.md:61-190 ]().
*   **Bitter Lesson**: `openpyxl` uses 8-character ARGB hex strings for colors (e.g., `FF4472C4`). Using 6-character RGB strings results in transparent fills [ .claude/skills/libreoffice-calc/SKILL.md:114-128 ]().
*   **Verification**: `reward-gen` inspects `cell.value` for data and `cell.font` or `cell.fill` for formatting [ .claude/skills/libreoffice-calc/SKILL.md:255-290 ]().

### LibreOffice Writer (python-docx)
Used for document processing.
*   **Key Functions**: `doc.add_paragraph()`, `para.add_run()`, `doc.add_table()` [ .claude/skills/libreoffice-writer/SKILL.md:60-122 ]().
*   **Structure**: Documents are composed of `Paragraphs`, which contain `Runs` (text segments with uniform formatting) [ .claude/skills/libreoffice-writer/SKILL.md:68-83 ]().
*   **Verification**: Verification often involves iterating through `doc.paragraphs` and checking `run.font.bold` or `run.font.size` [ .claude/skills/libreoffice-writer/SKILL.md:220-234 ]().

### LibreOffice Impress (python-pptx)
Used for presentation tasks.
*   **Key Functions**: `prs.slides.add_slide()`, `slide.shapes.add_textbox()`, `slide.shapes.add_picture()` [ .claude/skills/libreoffice-impress/SKILL.md:60-142 ]().
*   **Coordinate System**: Uses English Metric Units (EMU). `914400 EMU = 1 inch` [ .claude/skills/libreoffice-impress/SKILL.md:224-225 ]().
*   **Verification**: Checks `shape.left`, `shape.top`, and `shape.width` to verify element placement [ .claude/skills/libreoffice-impress/SKILL.md:217-225 ]().

**Sources:** [ .claude/skills/libreoffice-calc/SKILL.md:1-290 ](), [ .claude/skills/libreoffice-writer/SKILL.md:1-234 ](), [ .claude/skills/libreoffice-impress/SKILL.md:1-225 ]()

---

## Multimedia and Creative Skills

### GIMP (Pillow / OpenCV)
While GIMP is the target GUI, manipulation is performed via `Pillow` and `OpenCV`.
*   **Setup**: Uses `Image.new()` or `Image.open()` to prepare files [ .claude/skills/gimp/SKILL.md:123-153 ]().
*   **Verification**: `reward-gen` uses `ImageStat.Stat(img).mean` for brightness checks or `imagehash` for visual similarity comparison [ .claude/skills/gimp/SKILL.md:238-270 ]().

### Blender (bpy)
Blender tasks use the embedded `bpy` Python module.
*   **Execution**: Scripts must be run via `blender --background --python script.py` [ .claude/skills/blender/SKILL.md:69-76 ]().
*   **State Access**: `bpy.data.objects` provides access to every entity in the 3D scene [ .claude/skills/blender/SKILL.md:118-125 ]().
*   **Verification**: Results are typically written to a JSON file (e.g., `/tmp/blender_verify_result.json`) by the internal script for the main `reward.py` to parse [ .claude/skills/blender/SKILL.md:107-126 ]().

### OpenShot (JSON .osp)
OpenShot projects are stored as plain JSON `.osp` files.
*   **Manipulation**: `setup-gen` constructs or modifies the JSON dictionary directly, adding `clips`, `effects`, and `files` [ .claude/skills/openshot/SKILL.md:100-187 ]().
*   **Keyframes**: Animatable properties use a `Points` structure within the JSON [ .claude/skills/openshot/SKILL.md:189-203 ]().

**Sources:** [ .claude/skills/gimp/SKILL.md:1-270 ](), [ .claude/skills/blender/SKILL.md:1-126 ](), [ .claude/skills/openshot/SKILL.md:1-203 ]()

---

## System and Developer Skills

### OS-Level Skills
Covers Linux system configuration and file management.
*   **Tools**: `gsettings` for GNOME preferences, `pactl` for audio, and `timedatectl` for system time [ .claude/skills/os/SKILL.md:85-137 ]().
*   **Pattern**: Verification often involves checking `os.path.exists()` or comparing file content hashes [ .claude/skills/os/SKILL.md:192-206 ]().

### VS Code
Focuses on workspace and settings configuration.
*   **Config Paths**: User settings are located at `~/.config/Code/User/settings.json` [ .claude/skills/vs-code/SKILL.md:60-61 ]().
*   **Management**: Supports programmatic installation of extensions via `code --install-extension <id>` [ .claude/skills/vs-code/SKILL.md:168-171 ]().

### PDF (PyMuPDF / fitz)
Handles PDF creation, annotation, and metadata.
*   **Key Functions**: `doc.new_page()`, `page.insert_text()`, `page.draw_rect()` [ .claude/skills/pdf/SKILL.md:78-214 ]().
*   **Verification**: PyMuPDF allows searching for text strings (`page.search_for()`) and inspecting annotations [ .claude/skills/pdf/SKILL.md:230-250 ]().

**Sources:** [ .claude/skills/os/SKILL.md:1-206 ](), [ .claude/skills/vs-code/SKILL.md:1-171 ](), [ .claude/skills/pdf/SKILL.md:1-250 ]()

---

## Technical Data Flow

The following diagram illustrates how the `setup-gen` agent translates Natural Language requirements into Code entities across different desktop applications.

### Setup Generation Data Flow
Title: Setup-Gen Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task: Create a spreadsheet with a red header"]
    end

    subgraph "Code Entity Space (setup-gen)"
        initial_setup["initial_setup.py"]
        
        subgraph "LibreOffice Calc"
            WB["openpyxl.Workbook()"]
            Fill["PatternFill(start_color='FFFF0000')"]
        end
        
        subgraph "OS Layer"
            Launch["launch_gui('libreoffice --calc ...')"]
            Display["os.environ['DISPLAY'] = ':0'"]
        end
    end

    Task --> initial_setup
    initial_setup --> WB
    initial_setup --> Fill
    initial_setup --> Launch
    Launch --> Display
```
**Sources:** [ .claude/skills/libreoffice-calc/SKILL.md:20-40 ](), [ .claude/skills/libreoffice-calc/SKILL.md:114-125 ](), [ .claude/skills/os/SKILL.md:21-37 ]()

---

## Verification Architecture

Verification relies on the `reward-gen` agent's ability to map visual goals to specific object properties within the application's file format.

### Reward Verification Mapping
Title: Reward-Gen Verification Logic
```mermaid
graph LR
    subgraph "Application File (.pptx / .osp / .blend)"
        Binary["Binary/JSON Artifact"]
    end

    subgraph "Verification Logic (reward.py)"
        Load["Library.load(path)"]
        Inspect["Inspect Properties"]
        
        subgraph "Specific Checks"
            P1["shape.left (EMU)"]
            P2["clip['start'] (Seconds)"]
            P3["bpy.data.materials"]
        end
    end

    subgraph "Verdict"
        Score["Float Score [0.0 - 1.0]"]
    end

    Binary --> Load
    Load --> Inspect
    Inspect --> P1
    Inspect --> P2
    Inspect --> P3
    P1 & P2 & P3 --> Score
```

### Verification Pattern Table

| Domain | Verification Library | Key Entity Inspected | Reference |
| :--- | :--- | :--- | :--- |
| **Spreadsheet** | `openpyxl` | `cell.value`, `cell.fill.fgColor.rgb` | [ .claude/skills/libreoffice-calc/SKILL.md:127-147 ]() |
| **Document** | `python-docx` | `paragraph.runs`, `run.font.bold` | [ .claude/skills/libreoffice-writer/SKILL.md:220-229 ]() |
| **Video** | `json` | `osp_dict['clips']`, `osp_dict['files']` | [ .claude/skills/openshot/SKILL.md:100-152 ]() |
| **3D Scene** | `bpy` | `bpy.data.objects`, `bpy.data.materials` | [ .claude/skills/blender/SKILL.md:118-126 ]() |
| **PDF** | `fitz` | `page.get_text()`, `page.annots()` | [ .claude/skills/pdf/SKILL.md:230-250 ]() |

**Sources:** [ .claude/skills/libreoffice-calc/SKILL.md:127-147 ](), [ .claude/skills/libreoffice-writer/SKILL.md:220-229 ](), [ .claude/skills/openshot/SKILL.md:100-152 ](), [ .claude/skills/blender/SKILL.md:118-126 ](), [ .claude/skills/pdf/SKILL.md:1-250 ]()

---

# Page: Browser and Diagramming Skills

# Browser and Diagramming Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/chrome/SKILL.md](.claude/skills/chrome/SKILL.md)
- [.claude/skills/drawio/SKILL.md](.claude/skills/drawio/SKILL.md)
- [.claude/skills/excalidraw/SKILL.md](.claude/skills/excalidraw/SKILL.md)
- [.claude/skills/grafana/SKILL.md](.claude/skills/grafana/SKILL.md)
- [.claude/skills/overleaf/REWARD_SKILL.md](.claude/skills/overleaf/REWARD_SKILL.md)
- [.claude/skills/overleaf/SKILL.md](.claude/skills/overleaf/SKILL.md)
- [.claude/skills/penpot/SKILL.md](.claude/skills/penpot/SKILL.md)

</details>



This page serves as a technical reference for managing browser-based applications and diagramming tools within the CUA-Gym environment. It covers the programmatic manipulation of Google Chrome, draw.io, Excalidraw, Penpot, Overleaf, and Grafana for both environment setup (`setup-gen`) and reward verification (`reward-gen`).

## 1. Google Chrome Manipulation

Chrome tasks involve three data layers: configuration files (JSON/SQLite), the live browser instance via Chrome DevTools Protocol (CDP), and the accessibility tree.

### 1.1 Architecture and Data Flow
Chrome state is primarily managed by modifying files in the User Data Directory before launch, and then interacting with the live instance via Playwright's CDP connection.

Title: Chrome State Management Flow
```mermaid
graph TD
    subgraph "File Space"
        P["Preferences (JSON)"]
        H["History (SQLite)"]
        C["Cookies (SQLite)"]
        B["Bookmarks (JSON)"]
    end

    subgraph "Code Entity Space"
        S["setup-gen"]
        R["reward-gen"]
        L["launch_gui()"]
    end

    S -- "Modify JSON/SQL" --> P
    S -- "Modify JSON/SQL" --> H
    S -- "Popen" --> L
    L -- "DISPLAY=:0" --> Chrome["Google Chrome GUI"]
    R -- "playwright.connect_over_cdp" --> Chrome
    R -- "sqlite3.connect" --> H
```
Sources: [.claude/skills/chrome/SKILL.md:9-12](), [.claude/skills/chrome/SKILL.md:28-44](), [.claude/skills/chrome/SKILL.md:56-68]()

### 1.2 Key Implementation Details
*   **GUI Startup**: GUI launches must explicitly set `DISPLAY=:0` and use non-blocking `subprocess.Popen` so the setup script can exit while leaving the browser open [.claude/skills/chrome/SKILL.md:20-37]().
*   **Preferences**: Chrome preferences are stored in `~/.config/google-chrome/Default/Preferences`. Common modifications include `enable_do_not_track`, `default_font_size`, and `restore_on_startup` [.claude/skills/chrome/SKILL.md:60-115]().
*   **History & Cookies**: These are SQLite databases. Modifying them requires calculating Chrome timestamps (microseconds since 1601-01-01) [.claude/skills/chrome/SKILL.md:197-208]().

## 2. Diagramming Tools (draw.io & Excalidraw)

Diagramming tools in CUA-Gym are self-hosted web applications. They require state injection into the browser's memory or local storage.

### 2.1 draw.io (mxGraphModel)
draw.io state is managed via **mxGraphModel XML**. Since the editor instance is not exposed on the `window` object, injection occurs through the "Edit Diagram" dialog via Playwright [.claude/skills/drawio/SKILL.md:14-15]().

Title: draw.io XML Injection Process
```mermaid
sequenceDiagram
    participant S as setup_drawio
    participant C as Chrome (CDP)
    participant D as draw.io UI
    S->>C: page.goto(".../?splash=0")
    S->>S: wait_for_editor()
    S->>D: page.click("Extras")
    S->>D: page.click("Edit Diagram")
    S->>D: Inject XML into <textarea>
    S->>D: click("OK")
```
Sources: [.claude/skills/drawio/SKILL.md:34-58](), [.claude/skills/drawio/SKILL.md:74-108]()

### 2.2 Excalidraw (localStorage)
Excalidraw stores its scene as a JSON array of elements in `localStorage`. Setup involves injecting the JSON and reloading the page [.claude/skills/excalidraw/SKILL.md:14-26]().

*   **Element Factories**: The codebase uses Python functions like `rect()`, `ellipse()`, and `arrow()` to generate the required JSON schema for `make_element` [.claude/skills/excalidraw/SKILL.md:84-171]().
*   **State Injection**: Uses `page.evaluate` to pass data as JS arguments to avoid JSON escaping issues [.claude/skills/excalidraw/SKILL.md:47-55]().

## 3. Collaborative Design & Publishing (Penpot & Overleaf)

Unlike mock websites, these are full-scale applications requiring per-session user accounts for isolation.

### 3.1 Overleaf (LaTeX)
Overleaf tasks involve HTTP state management. There are no local `.tex` files on the VM; everything is fetched via the Overleaf API [.claude/skills/overleaf/SKILL.md:9-10]().

| Feature | Implementation |
| :--- | :--- |
| **Auth** | Session-cookie based with CSRF tokens extracted from `<meta>` tags [.claude/skills/overleaf/SKILL.md:37-56](). |
| **Project Setup** | Projects are created by uploading a ZIP file containing the initial `.tex` and `.bib` assets [.claude/skills/overleaf/SKILL.md:197-201](). |
| **Verification** | `reward.py` downloads the project ZIP and inspects content using `zipfile` and `re` [.claude/skills/overleaf/REWARD_SKILL.md:61-84](). |

Sources: [.claude/skills/overleaf/SKILL.md:37-56](), [.claude/skills/overleaf/SKILL.md:197-201](), [.claude/skills/overleaf/REWARD_SKILL.md:61-84]()

### 3.2 Penpot (UI Design)
Penpot uses a JSON RPC API (`/api/rpc/command/`) for state manipulation [.claude/skills/penpot/SKILL.md:39-40]().

*   **User Lifecycle**: Each episode registers a temporary user, performs the task, and then calls `delete-profile` for cleanup [.claude/skills/penpot/SKILL.md:18-29]().
*   **Template Import**: Uses `import-binfile` to inject design states from `.penpot` (ZIP) files [.claude/skills/penpot/SKILL.md:185-207]().

## 4. Observability (Grafana)

Grafana tasks utilize a real Grafana instance. Isolation is achieved through **Organizations** [.claude/skills/grafana/SKILL.md:30-32]().

Title: Grafana Session Isolation Logic
```mermaid
graph LR
    subgraph "Grafana Server"
        Admin["Admin User"]
        Org["Session Org (UUID)"]
        User["Session User (Editor)"]
        DS["TestData Datasource"]
    end

    subgraph "Python Logic"
        Setup["initial_setup.py"]
        Reward["reward.py"]
    end

    Setup -- "POST /api/orgs" --> Org
    Setup -- "POST /api/admin/users" --> User
    Setup -- "POST /api/datasources" --> DS
    Reward -- "GET /api/dashboards/uid" --> Org
```
Sources: [.claude/skills/grafana/SKILL.md:42-109](), [.claude/skills/grafana/SKILL.md:167-180]()

### 4.1 Key Implementation Details
*   **Isolation**: Each training session creates a new organization via `POST /api/orgs` [.claude/skills/grafana/SKILL.md:56-63]().
*   **Deterministic Data**: The `TestData` datasource is used with `csv_content` to embed exact, verifiable data directly into dashboard JSON panels [.claude/skills/grafana/SKILL.md:216-225]().
*   **Verification**: `reward.py` reads the dashboard JSON back via `GET /api/dashboards/uid/{uid}` to verify panel configurations, queries, and alerts [.claude/skills/grafana/SKILL.md:167-180]().

---

# Page: Mock Website Skills and Schemas

# Mock Website Skills and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/mock_websites/REWARD_SKILL.md](.claude/skills/mock_websites/REWARD_SKILL.md)
- [.claude/skills/mock_websites/SKILL.md](.claude/skills/mock_websites/SKILL.md)
- [.claude/skills/mock_websites/schemas/Canvas-LMS_mock.md](.claude/skills/mock_websites/schemas/Canvas-LMS_mock.md)
- [.claude/skills/mock_websites/schemas/Expensify_mock.md](.claude/skills/mock_websites/schemas/Expensify_mock.md)
- [.claude/skills/mock_websites/schemas/PACS-viewer_mock.md](.claude/skills/mock_websites/schemas/PACS-viewer_mock.md)
- [.claude/skills/mock_websites/schemas/SAP_mock.md](.claude/skills/mock_websites/schemas/SAP_mock.md)
- [.claude/skills/mock_websites/schemas/ServiceNow_mock.md](.claude/skills/mock_websites/schemas/ServiceNow_mock.md)
- [.claude/skills/mock_websites/schemas/TradingView_mock.md](.claude/skills/mock_websites/schemas/TradingView_mock.md)
- [.claude/skills/mock_websites/schemas/TurboTax_mock.md](.claude/skills/mock_websites/schemas/TurboTax_mock.md)
- [.claude/skills/mock_websites/schemas/Zendesk_mock.md](.claude/skills/mock_websites/schemas/Zendesk_mock.md)
- [.claude/skills/mock_websites/schemas/airtable_mock.md](.claude/skills/mock_websites/schemas/airtable_mock.md)
- [.claude/skills/mock_websites/schemas/amazon_mock.md](.claude/skills/mock_websites/schemas/amazon_mock.md)
- [.claude/skills/mock_websites/schemas/asana_mock.md](.claude/skills/mock_websites/schemas/asana_mock.md)
- [.claude/skills/mock_websites/schemas/aws_console_mock.md](.claude/skills/mock_websites/schemas/aws_console_mock.md)
- [.claude/skills/mock_websites/schemas/azure_mock.md](.claude/skills/mock_websites/schemas/azure_mock.md)
- [.claude/skills/mock_websites/schemas/booking_com_mock.md](.claude/skills/mock_websites/schemas/booking_com_mock.md)
- [.claude/skills/mock_websites/schemas/california_tax_mock.md](.claude/skills/mock_websites/schemas/california_tax_mock.md)
- [.claude/skills/mock_websites/schemas/coinbase_mock.md](.claude/skills/mock_websites/schemas/coinbase_mock.md)
- [.claude/skills/mock_websites/schemas/discord_mock.md](.claude/skills/mock_websites/schemas/discord_mock.md)
- [.claude/skills/mock_websites/schemas/docusign_mock.md](.claude/skills/mock_websites/schemas/docusign_mock.md)
- [.claude/skills/mock_websites/schemas/ebay_mock.md](.claude/skills/mock_websites/schemas/ebay_mock.md)
- [.claude/skills/mock_websites/schemas/epic-health_mock.md](.claude/skills/mock_websites/schemas/epic-health_mock.md)
- [.claude/skills/mock_websites/schemas/facebook_mock.md](.claude/skills/mock_websites/schemas/facebook_mock.md)
- [.claude/skills/mock_websites/schemas/github_mock.md](.claude/skills/mock_websites/schemas/github_mock.md)
- [.claude/skills/mock_websites/schemas/gitlab_mock.md](.claude/skills/mock_websites/schemas/gitlab_mock.md)
- [.claude/skills/mock_websites/schemas/gmail_mock.md](.claude/skills/mock_websites/schemas/gmail_mock.md)
- [.claude/skills/mock_websites/schemas/google_calendar_mock.md](.claude/skills/mock_websites/schemas/google_calendar_mock.md)
- [.claude/skills/mock_websites/schemas/google_docs_mock.md](.claude/skills/mock_websites/schemas/google_docs_mock.md)
- [.claude/skills/mock_websites/schemas/google_drive_mock.md](.claude/skills/mock_websites/schemas/google_drive_mock.md)
- [.claude/skills/mock_websites/schemas/google_flights_mock.md](.claude/skills/mock_websites/schemas/google_flights_mock.md)
- [.claude/skills/mock_websites/schemas/google_sheets_mock.md](.claude/skills/mock_websites/schemas/google_sheets_mock.md)
- [.claude/skills/mock_websites/schemas/hubspot_mock.md](.claude/skills/mock_websites/schemas/hubspot_mock.md)
- [.claude/skills/mock_websites/schemas/instacart_mock.md](.claude/skills/mock_websites/schemas/instacart_mock.md)
- [.claude/skills/mock_websites/schemas/instagram_mock.md](.claude/skills/mock_websites/schemas/instagram_mock.md)
- [.claude/skills/mock_websites/schemas/jira_mock.md](.claude/skills/mock_websites/schemas/jira_mock.md)
- [.claude/skills/mock_websites/schemas/linkedin_mock.md](.claude/skills/mock_websites/schemas/linkedin_mock.md)
- [.claude/skills/mock_websites/schemas/lucidchart_mock.md](.claude/skills/mock_websites/schemas/lucidchart_mock.md)
- [.claude/skills/mock_websites/schemas/microsoft_teams_mock.md](.claude/skills/mock_websites/schemas/microsoft_teams_mock.md)
- [.claude/skills/mock_websites/schemas/miro_mock.md](.claude/skills/mock_websites/schemas/miro_mock.md)
- [.claude/skills/mock_websites/schemas/monday_mock.md](.claude/skills/mock_websites/schemas/monday_mock.md)
- [.claude/skills/mock_websites/schemas/multi_procedure_application_mock.md](.claude/skills/mock_websites/schemas/multi_procedure_application_mock.md)
- [.claude/skills/mock_websites/schemas/notion_mock.md](.claude/skills/mock_websites/schemas/notion_mock.md)
- [.claude/skills/mock_websites/schemas/outlook_web_mock.md](.claude/skills/mock_websites/schemas/outlook_web_mock.md)
- [.claude/skills/mock_websites/schemas/paypal_mock.md](.claude/skills/mock_websites/schemas/paypal_mock.md)
- [.claude/skills/mock_websites/schemas/pinterest_mock.md](.claude/skills/mock_websites/schemas/pinterest_mock.md)
- [.claude/skills/mock_websites/schemas/postman_mock.md](.claude/skills/mock_websites/schemas/postman_mock.md)
- [.claude/skills/mock_websites/schemas/premiere_pro_mock.md](.claude/skills/mock_websites/schemas/premiere_pro_mock.md)
- [.claude/skills/mock_websites/schemas/quickbooks_mock.md](.claude/skills/mock_websites/schemas/quickbooks_mock.md)
- [.claude/skills/mock_websites/schemas/reddit_mock.md](.claude/skills/mock_websites/schemas/reddit_mock.md)
- [.claude/skills/mock_websites/schemas/robinhood_mock.md](.claude/skills/mock_websites/schemas/robinhood_mock.md)
- [.claude/skills/mock_websites/schemas/salesforce_mock.md](.claude/skills/mock_websites/schemas/salesforce_mock.md)
- [.claude/skills/mock_websites/schemas/shopify_admin_mock.md](.claude/skills/mock_websites/schemas/shopify_admin_mock.md)
- [.claude/skills/mock_websites/schemas/slack_mock.md](.claude/skills/mock_websites/schemas/slack_mock.md)
- [.claude/skills/mock_websites/schemas/stripe_dashboard_mock.md](.claude/skills/mock_websites/schemas/stripe_dashboard_mock.md)
- [.claude/skills/mock_websites/schemas/trello_mock.md](.claude/skills/mock_websites/schemas/trello_mock.md)
- [.claude/skills/mock_websites/schemas/twitter_mock.md](.claude/skills/mock_websites/schemas/twitter_mock.md)
- [.claude/skills/mock_websites/schemas/uber_eats_mock.md](.claude/skills/mock_websites/schemas/uber_eats_mock.md)
- [.claude/skills/mock_websites/schemas/usa-gov_mock.md](.claude/skills/mock_websites/schemas/usa-gov_mock.md)
- [.claude/skills/mock_websites/schemas/visa_portal_ds160_mock.md](.claude/skills/mock_websites/schemas/visa_portal_ds160_mock.md)
- [.claude/skills/mock_websites/schemas/visa_portal_mock.md](.claude/skills/mock_websites/schemas/visa_portal_mock.md)
- [.claude/skills/mock_websites/schemas/wandb_mock.md](.claude/skills/mock_websites/schemas/wandb_mock.md)
- [.claude/skills/mock_websites/schemas/wechat_mock.md](.claude/skills/mock_websites/schemas/wechat_mock.md)
- [.claude/skills/mock_websites/schemas/workday_mock.md](.claude/skills/mock_websites/schemas/workday_mock.md)
- [.claude/skills/mock_websites/schemas/youtube_mock.md](.claude/skills/mock_websites/schemas/youtube_mock.md)
- [.claude/skills/mock_websites/schemas/zhihu_mock.md](.claude/skills/mock_websites/schemas/zhihu_mock.md)
- [.claude/skills/mock_websites/schemas/zillow_mock.md](.claude/skills/mock_websites/schemas/zillow_mock.md)
- [.claude/skills/mock_websites/schemas/zoom_web_mock.md](.claude/skills/mock_websites/schemas/zoom_web_mock.md)

</details>



This page documents the technical implementation and data schemas for the **mock_websites** domain in CUA-Gym. Unlike local file-based tasks, mock website tasks rely on a centralized HTTP state injection system to initialize, manipulate, and verify environment states across 60+ simulated web applications.

## 1. Mock Website Infrastructure

Mock websites in CUA-Gym are specialized React applications (deployed at `https://cua-gym-<name>.xlang.ai`) that support remote state management via a unified API [[.claude/skills/mock_websites/SKILL.md:12-18]]().

### Session ID (sid) Pattern
The `sid` is the primary key used to isolate environments. It ensures that the `setup-gen` agent (creating the task), the `golden_patch.py` (generating the reference solution), and the `reward-gen` agent (verifying completion) all interact with the same state instance [[.claude/skills/mock_websites/SKILL.md:125-134]]().

**State Flow Diagram:**

```mermaid
graph TD
    subgraph "Local VM Environment"
        A["initial_setup.py"] -- "1. Generate UUID & Write" --> B["/tmp/task_web_sid"]
        C["golden_patch.py"] -- "2. Read sid" --> B
        D["reward.py"] -- "3. Read sid" --> B
    end

    subgraph "Mock Website Server (Remote)"
        A -- "POST /post (action:set)" --> E["Session State Storage"]
        C -- "POST /post (action:set_current)" --> E
        D -- "GET /go?sid=..." --> E
    end
```
**Sources:** [[.claude/skills/mock_websites/SKILL.md:125-145]]()

---

## 2. State API Specification

Every mock website exposes an identical set of HTTP endpoints for state manipulation and inspection [[.claude/skills/mock_websites/SKILL.md:41-43]]().

### Endpoints

| Endpoint | Method | Action | Description |
| :--- | :--- | :--- | :--- |
| `/post` | `POST` | `set` | Writes `current_state` and `initial_state`. Used in `initial_setup.py` [[.claude/skills/mock_websites/SKILL.md:49]](). |
| `/post` | `POST` | `set_current` | Updates ONLY `current_state`. Used in `golden_patch.py` [[.claude/skills/mock_websites/SKILL.md:50]](). |
| `/go` | `GET` | N/A | Returns JSON containing `initial_state`, `current_state`, and `state_diff` [[.claude/skills/mock_websites/SKILL.md:55-64]](). |
| `/upload` | `POST` | N/A | Uploads files (attachments) to the session-specific storage [[.claude/skills/mock_websites/SKILL.md:74-80]](). |

### State Diffing Logic
The `/go` endpoint automatically calculates a `state_diff` which identifies keys that have changed between the first `set` call and the current state [[.claude/skills/mock_websites/SKILL.md:68]](). This is critical for reward scripts to identify agent-driven changes.

**Sources:** [[.claude/skills/mock_websites/SKILL.md:41-72]]()

---

## 3. Reward Generation (REWARD_SKILL)

The `reward-gen` agent uses the `mock_websites_reward` skill to verify tasks. Verification follows a strict priority: **Programmatic Checks > LLM-as-Judge** [[.claude/skills/mock_websites/REWARD_SKILL.md:136-140]]().

### Verification Architecture

```mermaid
sequenceDiagram
    participant R as reward.py
    participant V as /tmp/task_web_sid
    participant S as Mock Server (/go)
    participant J as reward_judge.py (LLM)

    R->>V: Read Session ID (sid)
    R->>S: GET /go?sid={sid}
    S-->>R: Return {initial_state, current_state}
    
    Note over R: Programmatic Check (>= 60%)
    R->>R: Compare current vs initial (e.g., message count)
    
    Note over R: LLM Judge Check (<= 40%)
    R->>J: call_llm_judge(task, state_excerpt)
    J-->>R: Return score (0.0 - 1.0)
    
    R->>R: Aggregate final_score
    Note right of R: Print REWARD: X.X
```

### Constraints
*   **Programmatic Requirement**: At least 60% of the total score must come from deterministic code checks (e.g., checking if a list length increased) [[.claude/skills/mock_websites/REWARD_SKILL.md:138]]().
*   **LLM Justification**: Every call to `call_llm_judge()` must include a `# JUSTIFICATION:` comment explaining why programmatic check was insufficient [[.claude/skills/mock_websites/REWARD_SKILL.md:140]]().

**Sources:** [[.claude/skills/mock_websites/REWARD_SKILL.md:132-142]](), [[.claude/skills/mock_websites/REWARD_SKILL.md:58-69]]()

---

## 4. Application Schemas

CUA-Gym includes detailed schemas for over 60 mock applications. These schemas define the exact JSON structure required for state injection.

### Representative Schema: Slack Mock
The Slack mock state requires top-level keys for `currentUser`, `channels`, and `messages` [[.claude/skills/mock_websites/SKILL.md:154]]().

### Representative Schema: Canvas LMS
Simulates a Learning Management System with complex relational data [[.claude/skills/mock_websites/schemas/Canvas-LMS_mock.md:1-10]]().

| Key | Type | Description |
| :--- | :--- | :--- |
| `courses` | array | Objects containing `id`, `name`, `course_code`, and `syllabus_body` [[.claude/skills/mock_websites/schemas/Canvas-LMS_mock.md:16]](). |
| `assignments` | array | Linked to `course_id`, includes `points_possible` and `due_at` [[.claude/skills/mock_websites/schemas/Canvas-LMS_mock.md:19]](). |
| `submissions` | array | Student work linked to `user_id` and `assignment_id` [[.claude/skills/mock_websites/schemas/Canvas-LMS_mock.md:20]](). |

### Representative Schema: SAP Mock
Simulates an Enterprise Resource Planning (ERP) system with modules for procurement and sales [[.claude/skills/mock_websites/schemas/SAP_mock.md:11-30]]().

| Entity | Fields | Default IDs |
| :--- | :--- | :--- |
| **Purchase Orders** | `poNumber`, `supplier`, `totalNetValue`, `status` | `po-001` to `po-015` [[.claude/skills/mock_websites/schemas/SAP_mock.md:20]]() |
| **Materials** | `materialNumber`, `stockQuantity`, `standardPrice` | `mat-001` to `mat-020` [[.claude/skills/mock_websites/schemas/SAP_mock.md:24]]() |
| **Journal Entries** | `documentNumber`, `postingDate`, `totalDebit` | `je-001` to `je-015` [[.claude/skills/mock_websites/schemas/SAP_mock.md:27]]() |

### Specialized Domains
*   **Finance**: `TradingView_mock` includes `candleData` (OHLC), `indicators`, and `drawings` [[.claude/skills/mock_websites/schemas/TradingView_mock.md:21-35]]().
*   **Healthcare**: `PACS-viewer_mock` includes `series` (DICOM metadata), `measurements` (radiology annotations), and `viewports` [[.claude/skills/mock_websites/schemas/PACS-viewer_mock.md:28-38]]().
*   **Tax/Gov**: `TurboTax_mock` (California CalFile) manages a multi-step `taxReturn` object with `personalInfo`, `income`, and `calculations` [[.claude/skills/mock_websites/schemas/TurboTax_mock.md:58-70]]().

**Sources:** [[.claude/skills/mock_websites/schemas/Canvas-LMS_mock.md:12-35]](), [[.claude/skills/mock_websites/schemas/SAP_mock.md:13-36]](), [[.claude/skills/mock_websites/schemas/TradingView_mock.md:21-35]](), [[.claude/skills/mock_websites/schemas/PACS-viewer_mock.md:28-38]](), [[.claude/skills/mock_websites/schemas/TurboTax_mock.md:58-70]]()

---

# Page: Dataset and Deployment

# Dataset and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



CUA-Gym provides a large-scale, verifiable dataset for training computer-use agents (CUAs). This section covers the structure of the **CUA-Gym Dataset** hosted on Hugging Face, the mechanics of the **task bundle format**, and the deployment of the **CUA-Gym-Hub** mock web environments which serve as the substrate for these tasks.

The relationship between the dataset, the materialization script, and the hub environments is illustrated below:

### CUA-Gym Deployment Architecture
```mermaid
graph TD
    subgraph "Hugging Face / Local Storage"
        [Dataset_Archive] --> [Task_Bundle_N]
        [Task_Bundle_N] --> [task.json]
        [Task_Bundle_N] --> [reward.py]
        [Task_Bundle_N] --> [initial_setup.py]
    end

    subgraph "Deployment Workflow"
        [Task_Bundle_N] -- "URL Placeholders" --> [materialize_dataset_urls.py]
        [url_variables.json] -- "Mapping" --> [materialize_dataset_urls.py]
        [materialize_dataset_urls.py] -- "Injected URLs" --> [Executable_Task]
    end

    subgraph "Execution Environment (CUA-Gym-Hub)"
        [Executable_Task] -- "State Injection" --> [Mock_Web_App]
        [Mock_Web_App] -- "HTTP /state" --> [reward.py]
        [Agent_Action] -- "HTTP /post" --> [Mock_Web_App]
    end

    [Mock_Web_App] --- [Notion_Mock]
    [Mock_Web_App] --- [Gmail_Mock]
    [Mock_Web_App] --- [CRM_Mock]
```
**Sources:** [README.md:108-114](), [README.md:126-126]()

---

## CUA-Gym Dataset Format

The CUA-Gym dataset contains **32,112** verified RLVR training tuples [README.md:47-47](). Each tuple consists of a task instruction, an executable environment setup, and a programmatic reward function.

The dataset is structured to support both quick inspection and full execution:
- **`tasks.parquet`**: Contains metadata, task instructions, and taxonomy labels for easy filtering.
- **`cua_gym_tasks_v1.tar.zst`**: The primary archive containing the full task bundles.
- **`url_variables.json`**: A configuration file used to map environment placeholders to actual deployment URLs.

Each individual task bundle is a self-contained directory. For example, a task targeting a spreadsheet application includes the logic to populate the file (`initial_setup.py`) and the logic to verify the agent's edits (`reward.py`).

For details on the archive structure and how to load the data in Python, see [CUA-Gym Dataset Format](#6.1).

**Sources:** [README.md:108-110](), [README.md:37-42]()

---

## Materializing Dataset URLs

To ensure the dataset remains portable and independent of specific hosting infrastructure, all web-based tasks use URL placeholders (e.g., `__CUA_GYM_NOTION_URL__`). Before an agent can attempt a task, these placeholders must be replaced with the actual URLs of the deployed mock applications.

The `materialize_dataset_urls.py` script automates this process by:
1. Reading the `url_variables.json` mapping.
2. Checking environment variables for overrides.
3. Performing string replacement across all task files (`task.json`, `reward.py`, etc.).

This allows users to deploy the **CUA-Gym-Hub** on their own infrastructure (local, Kubernetes, or cloud) and point the dataset to those instances seamlessly.

For details on the materialization workflow and placeholder syntax, see [Materializing Dataset URLs (materialize_dataset_urls.py)](#6.2).

**Sources:** [README.md:126-126]()

---

## CUA-Gym-Hub Mock Web Environments

**CUA-Gym-Hub** is the environment layer of the project. It consists of 94 synthesized mock web applications [README.md:45-45](). Unlike real-world websites, these mocks are designed specifically for RL training.

### Key Technical Features:
- **State Injection**: Tasks ship their own JSON state. The `/go` endpoint allows a task to inject its specific "world" into a generic mock app [README.md:146-148]().
- **Session Isolation**: Every URL includes a session ID (`sid`). This allows parallel RL workers to interact with the same application instance without interference [README.md:126-126]().
- **Unified HTTP API**: All mocks implement a standard interface for state management:
  - `GET /state`: Retrieve the current internal state of the app.
  - `POST /post`: Mutate the state programmatically.
  - `POST /upload`: Inject files into the mock environment.

### Code Entity Space: Mock Web API
```mermaid
sequenceDiagram
    participant A as reward.py / Agent
    participant H as CUA-Gym-Hub (e.g. notion_mock)
    participant S as Internal State Store

    Note over A, S: State Injection
    A->>H: GET /go?sid=task_123&initial_state={...}
    H->>S: Initialize sid:task_123
    H-->>A: 200 OK (Ready)

    Note over A, S: Verification
    A->>H: GET /state?sid=task_123
    H->>S: Fetch state for sid:task_123
    H-->>A: JSON State Object
```
**Sources:** [README.md:114-114](), [README.md:145-150]()

For details on the available mock applications and how to deploy them using `npm`, see [CUA-Gym-Hub Mock Web Environments](#6.3).

**Sources:** [README.md:137-140](), [README.md:150-150]()

---

# Page: CUA-Gym Dataset Format

# CUA-Gym Dataset Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [filter/benchmark_tasks.json](filter/benchmark_tasks.json)

</details>



The CUA-Gym dataset is a collection of over 32,000 verified Reinforcement Learning from Verifiable Rewards (RLVR) training triples. Each triple consists of a **task instruction**, an **executable environment state**, and a **programmatic reward function**. The dataset is designed to scale computer-use agent (CUA) training by providing deterministic, code-based verification of complex desktop and web tasks [README.md:22-22]().

## Hugging Face Dataset Structure

The dataset is hosted on Hugging Face and follows a specific structure to facilitate both high-level browsing and deep-dive execution.

| File/Directory | Description |
| :--- | :--- |
| `tasks.parquet` | Contains the primary metadata, task instructions, and categories for all tasks. Used for quick loading and filtering via the Hugging Face `datasets` library. |
| `cua_gym_tasks_v1.tar.zst` | A compressed archive containing the full task bundles (scripts, assets, and reward logic) for execution. |
| `url_variables.json` | A mapping file used to resolve environment-specific URL placeholders (e.g., `__CUA_GYM_NOTION_URL__`) to actual deployed service endpoints [README.md:152-154](). |

### Loading the Dataset

The dataset can be interacted with using the standard Hugging Face CLI or Python library:

```python
from datasets import load_dataset

# Load metadata and instructions
ds = load_dataset("xlangai/CUA-Gym", name="tasks", split="train")

# Access a specific task
sample_task = ds[0]
print(f"Instruction: {sample_task['instruction']}")
```
Sources: [README.md:6-7](), [README.md:106-110]()

---

## Task Bundle Layout

Each task in the `cua_gym_tasks_v1.tar.zst` archive is stored in its own directory, named by its unique `task_id`. This bundle contains everything required to initialize a virtual machine (VM) and verify an agent's performance.

### Core Components

1.  **`task.json`**: The manifest file containing the task instruction, domain metadata, and platform requirements.
2.  **`initial_setup.py`**: A Python script generated by the `setup-gen` agent. When executed on a clean VM, it populates the environment with the necessary files, application states, and mock website data [README.md:39-39]().
3.  **`reward.py`**: The programmatic validator generated by the `reward-gen` agent. It contains a `check_reward()` function that returns a float between `0.0` and `1.0` [README.md:40-40]().
4.  **`golden_patch.py`**: A reference implementation or "cheat sheet" that transforms the initial state into the target state. It is used during the co-generation phase to verify that the `reward.py` correctly identifies a successful completion [README.md:39-39]().
5.  **Assets**: Additional files required for the task, such as `initial_setup.sh`, `.xlsx` spreadsheets, `.docx` documents, or `.pptx` presentations.

### Data Flow: From Bundle to Execution

The following diagram illustrates how the components within a task bundle interact with the VM environment and the agent.

**Task Execution and Verification Flow**
```mermaid
graph TD
    subgraph "Task Bundle (Local)"
        T_JSON["task.json"]
        I_SET["initial_setup.py"]
        REW["reward.py"]
    end

    subgraph "Virtual Machine (Execution Environment)"
        VM_FS["File System"]
        VM_APPS["Desktop Apps / Browser"]
        VM_REWARD_JUDGE["reward_judge.py"]
    end

    T_JSON -- "1. Extract Instruction" --> AGENT["Computer-Use Agent"]
    I_SET -- "2. Execute Setup" --> VM_FS
    I_SET -- "3. Inject State" --> VM_APPS
    
    AGENT -- "4. Perform Actions" --> VM_APPS
    
    REW -- "5. Upload to VM" --> VM_REWARD_JUDGE
    VM_REWARD_JUDGE -- "6. Inspect State" --> VM_FS
    VM_REWARD_JUDGE -- "7. Inspect Apps" --> VM_APPS
    VM_REWARD_JUDGE -- "8. Return Score" --> RESULT["Final Reward (0.0 - 1.0)"]
```
Sources: [README.md:37-43](), [README.md:112-126]()

---

## Reward and Setup Implementation

The CUA-Gym dataset relies on "Programmatic Rewards" rather than VLM-based heuristics, ensuring high precision and stability [README.md:53-60]().

### The `reward.py` Contract
The `reward.py` script is designed to run inside the VM. It typically uses specialized libraries (e.g., `openpyxl` for Excel, `python-docx` for Word, or `Playwright` for web) to inspect the final state of the system. It is isolated from the `initial_setup.py` during generation to prevent "cheating" where the reward script simply looks for flags set by the setup script [README.md:40-40]().

### Environment Diversity
The dataset covers 110 environments, categorized into two main types:

*   **Desktop Applications (16):** Includes LibreOffice (Writer, Calc, Impress), GIMP, VLC, VS Code, and OS-level file management [README.md:45-45]().
*   **Mock Web Applications (94):** These are hosted in the [CUA-Gym-Hub](https://github.com/xlang-ai/CUA-Gym-Hub). They provide a unified HTTP state API (`/go`, `/state`) for deterministic state injection and retrieval [README.md:112-126]().

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_TASK["'Format the first row of the spreadsheet to bold'"]
        NL_DOMAIN["'LibreOffice Calc'"]
    end

    subgraph "Code Entity Space"
        CE_META["task.json: { 'domain': 'calc' }"]
        CE_SETUP["initial_setup.py: 'wb = openpyxl.load_workbook(...)'"]
        CE_REWARD["reward.py: 'if cell.font.bold == True: return 1.0'"]
    end

    NL_TASK -.-> CE_SETUP
    NL_TASK -.-> CE_REWARD
    NL_DOMAIN -.-> CE_META
```
Sources: [README.md:22-26](), [README.md:37-42](), [filter/benchmark_tasks.json:5-6]()

---

## Quality Filtering and Metadata

Not all generated tasks are included in the final dataset. Every task undergoes a multi-stage filtering process to ensure reliability.

### Majority-Vote LLM Filter
Tasks are evaluated by multiple independent LLM critics. They assign a verdict and a severity score:
*   **Keep**: The task is robust and clear.
*   **Modify Query**: The instruction is underspecified but the setup/reward are valid [filter/benchmark_tasks.json:2-4]().
*   **Reject**: The reward is fragile, relies on internal markers, or has hidden dependencies [filter/benchmark_tasks.json:8-12]().

### Severity Levels
| Severity | Description | Action |
| :--- | :--- | :--- |
| **P0** | Fatal error (fragile reward, external dependency) | Reject |
| **P1** | Minor instruction ambiguity | Rewrite Instruction |
| **P2/P3** | High quality, objective task | Keep |

Sources: [README.md:43-43](), [filter/benchmark_tasks.json:1-26]()

---

# Page: Materializing Dataset URLs (materialize_dataset_urls.py)

# Materializing Dataset URLs (materialize_dataset_urls.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `materialize_dataset_urls.py` script is a critical utility for transforming the abstract, environment-agnostic task bundles in the CUA-Gym dataset into executable scripts ready for local or cloud deployment. It manages the translation of URL placeholders into actual reachable endpoints based on the user's specific infrastructure setup.

### Purpose and Scope

In the CUA-Gym dataset, tasks involving web applications do not hardcode specific IP addresses or domain names. Instead, they use standardized placeholders. This design allows the same task bundle to be executed across different environments (e.g., local development, Docker containers, or Aliyun ECS instances) simply by changing a mapping configuration.

The script performs three primary functions:
1.  **Placeholder Identification**: Scanning `initial_setup.py` and `reward.py` for `__CUA_GYM_*_URL__` patterns.
2.  **Variable Mapping**: Reading `url_variables.json` to resolve these placeholders to environment-specific values.
3.  **In-place Replacement**: Updating the script files so they can successfully perform HTTP requests to the [CUA-Gym-Hub](https://github.com/xlang-ai/CUA-Gym-Hub) mock applications.

Sources: [README.md:108-114](), [scripts/materialize_dataset_urls.py:1-15]()

---

### The URL Placeholder System

The CUA-Gym pipeline generates code that interacts with 94 different mock web applications. To maintain portability, the `setup-gen` and `reward-gen` agents are instructed to use specific naming conventions for service URLs.

#### Placeholder Format
Placeholders follow the pattern: `__CUA_GYM_<APP_NAME>_URL__`.
*   **Example**: `__CUA_GYM_NOTION_URL__`
*   **Example**: `__CUA_GYM_GMAIL_URL__`

#### Mapping via `url_variables.json`
This JSON file acts as the registry that links the abstract placeholders to the actual deployment targets. When deploying CUA-Gym-Hub, a user might host the "Notion Mock" at `http://192.168.1.50:5173`. The `url_variables.json` would then contain:

```json
{
  "__CUA_GYM_NOTION_URL__": "http://192.168.1.50:5173"
}
```

Sources: [README.md:114-124](), [scripts/materialize_dataset_urls.py:20-35]()

---

### Implementation Detail

The script logic is centered around a regex-based replacement engine that processes task directories recursively.

#### Logic Flow: `materialize_dataset_urls.py`

| Component | Role |
| :--- | :--- |
| `URL_PATTERN` | A regular expression `__CUA_GYM_[A-Z0-9_]+_URL__` used to find placeholders. |
| `load_url_map()` | Parses `url_variables.json` and validates that required environment variables are set. |
| `process_file()` | Reads a file (usually `.py` or `.sh`), performs string replacement, and writes it back. |
| `main()` | Iterates through the `data/` directory, targeting every task bundle. |

#### Data Flow Diagram
The following diagram illustrates how abstract task code is transformed into executable code using the mapping configuration.

**Task Materialization Data Flow**
```mermaid
graph TD
    subgraph "Hugging Face Dataset Bundle"
        A["initial_setup.py (Abstract)"]
        B["reward.py (Abstract)"]
    end

    C["url_variables.json"] --> D["materialize_dataset_urls.py"]
    E["Environment Variables"] --> D

    A --> D
    B --> D

    D --> F["initial_setup.py (Materialized)"]
    D --> G["reward.py (Materialized)"]

    subgraph "Execution Environment"
        F --> H["VM / Local Executor"]
        G --> H
        H -- "HTTP Requests" --> I["CUA-Gym-Hub App"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```

Sources: [scripts/materialize_dataset_urls.py:10-60](), [README.md:126-134]()

---

### Workflow: Deploying and Running Tasks

The materialization script is the "bridge" between downloading the dataset and running the RL training loop.

#### Step-by-Step Deployment
1.  **Deploy Hub Apps**: Start the required mock applications from [CUA-Gym-Hub](https://github.com/xlang-ai/CUA-Gym-Hub).
2.  **Configure Mapping**: Create or update `url_variables.json` with the IP/port of the running apps.
3.  **Run Materialization**: Execute `python scripts/materialize_dataset_urls.py --tasks-dir ./data`.
4.  **Execute**: Run the `initial_setup.py` to prepare the environment and `reward.py` to verify the agent's actions.

#### System Entity Mapping
This diagram maps the conceptual "Materialization" process to the specific code entities involved in the transformation.

**Code Entity Association**
```mermaid
graph LR
    subgraph "Input Space"
        InputFile["'initial_setup.py'"]
        Placeholder["'__CUA_GYM_..._URL__'"]
    end

    subgraph "Script Entities (materialize_dataset_urls.py)"
        RE["'re.compile(URL_PATTERN)'"]
        MapLoader["'load_url_map()'"]
        Processor["'process_file() function'"]
    end

    subgraph "Output Space"
        OutputFile["'initial_setup.py' (Updated)"]
        RealURL["'http://localhost:5173'"]
    end

    InputFile --> Processor
    Placeholder --> RE
    RE --> Processor
    MapLoader -- "Dictionary Mapping" --> Processor
    Processor --> OutputFile
    Processor --> RealURL
```

Sources: [scripts/materialize_dataset_urls.py:15-55](), [README.md:135-150]()

---

### Key Functions and Parameters

The script accepts the following CLI arguments to control the scope of materialization:

*   `--tasks-dir`: Path to the directory containing task bundles (defaults to `data/`).
*   `--variables-file`: Path to the `url_variables.json` mapping file.
*   `--dry-run`: (Optional) Logs the replacements that would occur without modifying files on disk.

#### Example Transformation
**Before Materialization (`reward.py`):**
```python
import requests
# The placeholder is abstract
BASE_URL = "__CUA_GYM_NOTION_URL__"
response = requests.get(f"{BASE_URL}/state?sid=task_123")
```

**After Materialization (`reward.py`):**
```python
import requests
# The placeholder is replaced with the value from url_variables.json
BASE_URL = "http://10.0.0.5:5173"
response = requests.get(f"{BASE_URL}/state?sid=task_123")
```

Sources: [scripts/materialize_dataset_urls.py:40-75](), [README.md:143-148]()

---

# Page: CUA-Gym-Hub Mock Web Environments

# CUA-Gym-Hub Mock Web Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/mock_websites/REWARD_SKILL.md](.claude/skills/mock_websites/REWARD_SKILL.md)
- [.claude/skills/mock_websites/SKILL.md](.claude/skills/mock_websites/SKILL.md)
- [README.md](README.md)

</details>



CUA-Gym-Hub is the environment layer of the CUA-Gym project, providing a suite of **94 mock web applications** designed specifically for Reinforcement Learning (RL) training [README.md:112-114](). These environments simulate real-world software across categories such as productivity, communication, and finance, while maintaining a unified interface for state manipulation and reward verification [README.md:128-133]().

## 1. Design Philosophy: State Injection & Session Isolation

Unlike traditional web environments that require complex database resets or container restarts, CUA-Gym-Hub environments are designed for high-concurrency RL workloads through two core mechanisms:

1.  **State Injection**: Tasks are defined by a JSON state payload rather than a fixed database. A single mock application can represent infinite task scenarios by injecting different `initial_state` data via the API [README.md:126-127]().
2.  **Session Isolation (sid)**: Every interaction is scoped by a Session ID (`sid`). This allows multiple RL workers or agents to interact with the same mock server simultaneously without state collisions [README.md:126-127]().

### Data Flow: Session-Scoped State Management

The following diagram illustrates how the `sid` orchestrates state between the setup, execution, and verification phases.

**CUA-Gym-Hub State Lifecycle**
```mermaid
sequenceDiagram
    participant S as setup-gen (initial_setup.py)
    participant H as CUA-Gym-Hub Server
    participant A as Agent (CUA under test)
    participant R as reward-gen (reward.py)

    Note over S, R: sid = uuid.uuid4() stored in /tmp/task_web_sid
    
    S->>H: POST /post?sid={sid} (action: "set", state: {JSON})
    Note right of H: Creates initial_state & current_state
    
    A->>H: UI Interactions (Playwright/Puppeteer)
    H->>H: Update current_state for {sid}
    
    R->>H: GET /go?sid={sid}
    H-->>R: Returns {initial_state, current_state, state_diff}
    Note over R: Compares current vs initial for reward
```
Sources: [.claude/skills/mock_websites/SKILL.md:41-72](), [.claude/skills/mock_websites/REWARD_SKILL.md:13-29](), [.claude/skills/mock_websites/REWARD_SKILL.md:33-52]()

## 2. Unified HTTP State API

Every mock application in the Hub implements a standardized API for programmatic control. This consistency allows the `setup-gen` and `reward-gen` agents to interact with any of the 94 mocks using the same logic [README.md:150-150]().

### Endpoint Reference

| Endpoint | Method | Purpose | Key Parameters |
| :--- | :--- | :--- | :--- |
| `/post` | POST | State Injection/Mutation | `sid`, `action` (`set`, `set_current`, `reset`), `merge` (bool) |
| `/go` | GET | State Inspection | `sid` (Returns initial, current, and diff) |
| `/state` | GET | Raw State Access | `sid` (Returns raw `stored_state`) |
| `/upload` | POST | File Attachment | `sid`, `multipart/form-data` |
| `/files/` | GET | Serve Uploaded Assets | `sid`, `filename` |

Sources: [.claude/skills/mock_websites/SKILL.md:43-80]()

### State Actions in `.claude/skills`
*   **`set`**: Used by `initial_setup.py`. It writes the `current_state` and establishes the `initial_state` snapshot for the session [.claude/skills/mock_websites/SKILL.md:49-49]().
*   **`set_current`**: Used by `golden_patch.py`. It updates the `current_state` without altering the `initial_state` reference [.claude/skills/mock_websites/SKILL.md:50-50]().
*   **`merge: true`**: Performs a deep-merge into existing state instead of a full overwrite [.claude/skills/mock_websites/SKILL.md:53-53]().

## 3. File Handling and Assets

Mock environments support realistic file-based workflows (e.g., uploading an invoice to a CRM or an attachment to Slack).

1.  **Upload**: Files are POSTed to `/upload?sid=<sid>` [.claude/skills/mock_websites/SKILL.md:74-78]().
2.  **Storage**: The server stores files in a session-specific directory and returns a URL: `/files/<sid>/<filename>` [.claude/skills/mock_websites/SKILL.md:80-91]().
3.  **Referencing**: The `setup-gen` agent includes these URLs within the injected JSON state so the UI can render the files [.claude/skills/mock_websites/SKILL.md:96-117]().

## 4. Implementation and Local Development

The mock applications are built as modern web apps, typically using Vite/React or similar frameworks, allowing for rapid local development and testing.

### Local Setup
To run a specific mock (e.g., Notion) locally:
```bash
cd hub/websites/notion_mock
npm install
npm run dev
```
Sources: [README.md:137-141]()

### Code Structure to Environment Mapping

The following diagram maps the logical concepts used by the agents to the underlying code entities in the Hub.

**Mock Environment Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        T["Task: 'Send a Slack message'"]
        M["Mock: 'slack_mock'"]
    end

    subgraph "Code Entity Space (CUA-Gym-Hub)"
        URL["URL: cua-gym-slack.xlang.ai"]
        SID_FILE["/tmp/task_web_sid"]
        
        subgraph "API Handlers"
            POST_ROUTE["Route: /post?sid=..."]
            GO_ROUTE["Route: /go?sid=..."]
            UPLOAD_ROUTE["Route: /upload?sid=..."]
        end

        subgraph "State Storage"
            INIT_STATE["initial_state JSON"]
            CURR_STATE["current_state JSON"]
        end
    end

    T --> M
    M --> URL
    URL --> POST_ROUTE
    URL --> GO_ROUTE
    SID_FILE -.-> POST_ROUTE
    POST_ROUTE --> INIT_STATE
    POST_ROUTE --> CURR_STATE
    GO_ROUTE --> CURR_STATE
```
Sources: [.claude/skills/mock_websites/SKILL.md:16-37](), [.claude/skills/mock_websites/SKILL.md:125-145]()

## 5. Available Environments (Sample)

While 94 mocks exist, 16 primary mocks are frequently targeted by the core skills. These are publicly deployed at `https://cua-gym-<name>.xlang.ai` [.claude/skills/mock_websites/SKILL.md:11-18]().

| Domain | Mock Name | Key State Entities |
| :--- | :--- | :--- |
| Productivity | `asana_mock`, `notion_mock`, `trello_mock` | Projects, Tasks, Pages, Boards |
| Communication | `slack_mock`, `discord_mock`, `gmail_mock` | Channels, Messages, Threads, Emails |
| Development | `github_mock`, `gitlab_mock`, `aws_console_mock` | Repos, PRs, EC2 Instances, S3 Buckets |
| Business | `salesforce_mock`, `docusign_mock` | Leads, Opportunities, Envelopes |

Sources: [.claude/skills/mock_websites/SKILL.md:20-37](), [.claude/skills/mock_websites/SKILL.md:171-171]()

Each mock includes a `SCHEMA.md` file (found in the mock's directory) that defines the required JSON structure for state injection, including mandatory top-level keys and object shapes [.claude/skills/mock_websites/SKILL.md:149-158]().

---

# Page: Contributing and Project Governance

# Contributing and Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/create-skill.md](.claude/commands/create-skill.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides the guidelines and technical requirements for contributing to the CUA-Gym project. It covers the development environment setup, coding standards, the process for expanding the dataset via new domain skills, and the governance model for pull requests and quality assurance.

## Development Setup and Code Style

To contribute to the CUA-Gym codebase, you must set up a local development environment that supports the pipeline's dependencies and linting requirements.

### Installation
The project uses an editable installation with development dependencies to ensure all internal modules are correctly resolved during testing and execution.

```bash
git clone https://github.com/cua-gym/cua-gym
cd cua-gym
pip install -e ".[dev]"
pre-commit install
```

### Linting and Formatting
We enforce a strict code style using `ruff`. Pre-commit hooks are configured to run these checks automatically before each commit [CONTRIBUTING.md:14-23]().

| Tool | Command | Purpose |
| :--- | :--- | :--- |
| **Ruff Check** | `ruff check .` | Static analysis and linting |
| **Ruff Format** | `ruff format .` | Automated code formatting |

**Sources:** [CONTRIBUTING.md:5-23]()

---

## Contribution Workflow

CUA-Gym follows a standard fork-and-pull-request model. Contributors should focus on modular changes and provide evidence of quality for pipeline modifications.

### Pull Request Guidelines
- **Focus:** One logical change per PR [CONTRIBUTING.md:36-36]().
- **Evidence:** If modifying the filtering logic or pipeline prompts, you must run the critic benchmark and report the accuracy delta [CONTRIBUTING.md:38-38]().
- **Testing:** New domain skills must include at least one sample task that successfully passes the adversarial loop [CONTRIBUTING.md:37-37]().

### Quality Benchmarking
When changing the `majority_vote_filter.py` or the `critic_prompt.py`, use the following utility to verify that the filter's performance has not degraded:
```bash
python filter/run_critic_benchmark.py
```

**Sources:** [CONTRIBUTING.md:33-39]()

---

## Expanding Domain Skills

The most impactful way to contribute to CUA-Gym is by adding new **Domain Skills**. A skill is a structured markdown file (`SKILL.md`) that acts as a knowledge base for the `setup-gen` and `reward-gen` agents.

### The Skill Lifecycle
The following diagram illustrates how a contributor moves from identifying a target application to integrating it into the CUA-Gym pipeline.

**Domain Skill Integration Flow**
```mermaid
graph TD
    subgraph "Contributor Workspace"
        A["Identify Library (e.g., openpyxl)"] --> B["Run /create-skill command"]
        B --> C["Edit SKILL.md"]
        C --> D["Add 'Bitter Lessons'"]
    end

    subgraph "Code Entity Space"
        D --> E[".claude/skills/domain/SKILL.md"]
        E --> F["setup-gen Agent"]
        E --> G["reward-gen Agent"]
    end

    subgraph "Execution"
        F --> H["initial_setup.py"]
        G --> I["reward.py"]
    end
```

For a detailed step-by-step guide on creating these files, see **[Adding New Domain Skills](#7.1)**.

**Sources:** [.claude/commands/create-skill.md:1-23](), [CONTRIBUTING.md:25-32]()

---

## Project Governance and Licensing

CUA-Gym is maintained as an open-source project with a focus on reproducible AI agent research.

### License Model
The project employs a dual-licensing strategy to balance software freedom with dataset utility:
- **Codebase:** Licensed under **Apache License 2.0** [LICENSE:1-138](). This allows for commercial use, modification, and distribution.
- **Dataset:** Typically distributed under **CC BY 4.0** (Creative Commons Attribution).

### Responsible Use
Contributors and users are expected to adhere to the usage policy, which prohibits using the CUA-Gym pipeline to target live production services or engage in illegal activities.

For the full text of our legal frameworks, see **[License and Usage Policy](#7.2)**.

**Sources:** [LICENSE:1-138]()

---

## Summary of Contribution Areas

| Area | Impact | Primary Files/Directories |
| :--- | :--- | :--- |
| **Domain Skills** | High | `.claude/skills/`, `SKILL.md` |
| **Pipeline Logic** | Medium | `batch_orchestrator.py`, `env.py` |
| **Filtering Quality** | Medium | `filter/`, `critic_prompt.py` |
| **Mock Websites** | High | `cua-gym-hub/` (External Sub-project) |

**Sources:** [CONTRIBUTING.md:25-39](), [.claude/commands/create-skill.md:27-38]()

---

# Page: Adding New Domain Skills

# Adding New Domain Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/create-skill.md](.claude/commands/create-skill.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



Adding a new domain skill is the highest-impact contribution you can make to CUA-Gym [CONTRIBUTING.md:25-27](). A "Skill" is a structured knowledge base located in `.claude/skills/<domain>/SKILL.md` that teaches the **setup-gen** and **reward-gen** agents how to programmatically manipulate and verify files or system states using pure Python code [.claude/commands/create-skill.md:11-15]().

By providing these skills, you enable the pipeline to generate high-quality training tasks for new applications (e.g., specialized CAD software, IDEs, or specific web platforms) that the LLMs might not have deep, reliable programmatic knowledge of by default.

## The Skill Lifecycle

The creation of a skill follows a six-step process designed to extract ground-truth patterns from existing benchmarks (like OSWorld) and supplement them with modern library documentation.

### 1. Library Mapping
Every domain must be mapped to a primary Python library that handles the file format or system interaction.

| Domain | Library | File Extension |
| :--- | :--- | :--- |
| `libreoffice_calc` | `openpyxl` + `pandas` | `.xlsx` |
| `libreoffice_impress` | `python-pptx` | `.pptx` |
| `libreoffice_writer` | `python-docx` | `.docx` |
| `gimp` | `Pillow (PIL)` | `.png`, `.jpg`, `.xcf` |
| `chrome` / `firefox` | `playwright` / `selenium` | N/A |
| `vlc` | `subprocess` + `python-vlc` | `.mp4`, `.mp3` |

Sources: [.claude/commands/create-skill.md:27-37]()

### 2. Knowledge Mining & Synthesis
The process bridges the gap between natural language requirements and executable code entities.

**Code Entity Mapping Diagram**
Title: Mapping Natural Language to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task: 'Format the header'"]
        Requirement["Requirement: 'Check font size'"]
    end

    subgraph "CUA-Gym Code Entity Space"
        SetupGen["setup-gen Agent"]
        RewardGen["reward-gen Agent"]
        SkillFile["SKILL.md"]
        
        SetupGen -- "Reads patterns from" --> SkillFile
        RewardGen -- "Reads verification from" --> SkillFile
        
        InitialSetup["initial_setup.py"]
        RewardPy["reward.py"]
        
        SetupGen -- "Generates" --> InitialSetup
        RewardGen -- "Generates" --> RewardPy
    end

    Task -- "Informs" --> SetupGen
    Requirement -- "Informs" --> RewardGen
    SkillFile -- "Provides Library Logic" --> InitialSetup
    SkillFile -- "Provides Assertion Logic" --> RewardPy
```
Sources: [.claude/commands/create-skill.md:11-22](), [.claude/commands/create-skill.md:114-128]()

## Using the `/create-skill` Command

CUA-Gym provides a dedicated Claude Code slash command to automate the initial research and drafting of a skill file.

### Usage
```bash
/create-skill <domain>
```

### Execution Flow
1.  **Identify Library**: Maps the domain to its programmatic interface [.claude/commands/create-skill.md:25-39]().
2.  **OSWorld Mining**: Reads OSWorld metrics and controllers to extract what properties matter (e.g., cell colors, slide transitions) and how they are verified [.claude/commands/create-skill.md:41-75]().
3.  **Web Supplementation**: Performs searches for advanced 2025-era Python patterns and common pitfalls [.claude/commands/create-skill.md:76-85]().
4.  **Structured Synthesis**: Generates the `SKILL.md` following the mandatory schema [.claude/commands/create-skill.md:87-135]().

**Skill Generation Pipeline**
Title: Skill Generation Logic Flow
```mermaid
sequenceDiagram
    participant User
    participant SlashCmd as "/create-skill"
    participant OSW as "OSWorld Source"
    participant Web as "Web Search"
    participant File as "SKILL.md"

    User->>SlashCmd: /create-skill libreoffice-writer
    SlashCmd->>OSW: Read evaluators/metrics/text.py
    OSW-->>SlashCmd: Returns verification logic
    SlashCmd->>OSW: Read evaluation_examples/writer/
    OSW-->>SlashCmd: Returns setup patterns
    SlashCmd->>Web: Search "python-docx advanced styling 2025"
    Web-->>SlashCmd: Returns library gotchas
    SlashCmd->>File: Write to .claude/skills/writer/SKILL.md
```
Sources: [.claude/commands/create-skill.md:41-95]()

## SKILL.md Required Structure

A valid skill file must contain three specific sections to serve both the Generator and Discriminator agents.

### 1. Creating & Writing Files (setup-gen)
This section provides runnable code snippets for `initial_setup.py` and `golden_patch.py`. It must cover:
*   Creating files from scratch.
*   Modifying existing files.
*   Styling, embedding objects, and metadata manipulation.

### 2. Reading & Verifying Files (reward-gen)
This section provides templates for `reward.py`. It must cover:
*   Loading files and extracting properties.
*   Helper functions for comparing complex states (e.g., "is this table header bold?").
*   Verification logic for every property mentioned in the "Creating" section.

### 3. Bitter Lessons
This is the most critical section for agent reliability [.claude/commands/create-skill.md:21-22](). It must include at least 8 specific, actionable "gotchas" such as:
*   API behaviors that silently fail.
*   Coordinate system quirks (e.g., 0-indexed vs 1-indexed rows).
*   Units of measurement (points vs inches vs pixels).
*   Library-specific threading or file-locking issues.

Sources: [.claude/commands/create-skill.md:114-145]()

## Testing the Skill

Once a skill is created, it must be verified before submission:

1.  **Runnability**: Ensure every code snippet in the `SKILL.md` is valid Python and can be executed without pseudocode errors [.claude/commands/create-skill.md:139]().
2.  **Cross-Reference**: Compare the skill against the OSWorld evaluator metrics for that domain. If the evaluator checks for a property (e.g., "Chart Legend Position"), the skill must teach how to both set and read that property [.claude/commands/create-skill.md:147-153]().
3.  **Example Task**: Create at least one sample task using the new skill to ensure the agents can successfully consume the `SKILL.md` to generate a working task bundle [CONTRIBUTING.md:37-38]().

Sources: [.claude/commands/create-skill.md:137-153](), [CONTRIBUTING.md:35-38]()

---

# Page: License and Usage Policy

# License and Usage Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page outlines the legal framework and usage constraints for the CUA-Gym project. To facilitate both open research and commercial development, CUA-Gym adopts a dual-license model: the software infrastructure is licensed under **Apache 2.0**, while the synthesized task dataset is licensed under **CC BY 4.0**.

## 1. Dual-License Model

The CUA-Gym repository contains two distinct types of intellectual property, each governed by a specific license to maximize accessibility while ensuring proper attribution.

### 1.1 Software Infrastructure (Apache 2.0)
The source code, including the multi-agent pipeline, environment orchestration scripts, and filtering logic, is released under the **Apache License, Version 2.0** [LICENSE:1-138]().

**Key Permissions:**
*   **Commercial Use:** You may use the code for commercial purposes [LICENSE:51-57]().
*   **Modification:** You may modify the code, provided that modified files carry prominent notices [LICENSE:76-78]().
*   **Distribution:** You may distribute the software in source or object form [LICENSE:68-71]().
*   **Patent Grant:** Contributors grant a perpetual, worldwide patent license to users [LICENSE:58-66]().

**Key Requirements:**
*   **Attribution:** You must include a copy of the license and retain all copyright, patent, and trademark notices [LICENSE:73-82]().
*   **Disclaimer:** The work is provided "AS IS", without warranties of any kind [LICENSE:103-111]().

### 1.2 Dataset and Artifacts (CC BY 4.0)
The synthesized RLVR training data—including `task.json`, `initial_setup.py`, `golden_patch.py`, and `reward.py`—is licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)** [README:15-17]().

**Usage Policy:**
*   **Research:** Encouraged for training and evaluating Computer-Use Agents (CUAs).
*   **Commercial:** Permitted, provided that attribution is given to the CUA-Gym Authors.
*   **Redistribution:** Permitted under the same attribution requirements.

**Sources:** [LICENSE:1-138](), [README:1-20]()

---

## 2. Permitted and Prohibited Uses

CUA-Gym is designed for the development of autonomous agents within controlled, verifiable environments. Users must adhere to the following usage policies to ensure safety and ethical deployment.

### 2.1 Permitted Uses
*   **RLVR Training:** Using the 32,112 verified triples for Reinforcement Learning from Verifiable Rewards (RLVR) [README:47-48]().
*   **Benchmarking:** Evaluating the performance of LLM-based agents on desktop and web tasks [README:45-46]().
*   **Environment Synthesis:** Utilizing the `CUA-Gym-Hub` pipeline to generate new mock web applications for local testing [README:121-125]().

### 2.2 Prohibited Uses
*   **Targeting Real Services:** The agents and tasks in CUA-Gym are designed for **mock environments** (e.g., `CUA-Gym-Hub` apps or isolated VMs). Users must not attempt to run generated `golden_patch.py` or agent rollouts against live production services, as this may violate the Terms of Service of those providers or cause unintended data loss.
*   **Illegal Activities:** Using the pipeline to generate tasks or scripts for unauthorized access, scraping of protected data, or automated exploitation of software vulnerabilities.
*   **Unattributed Redistribution:** Distributing the dataset or its derivatives without citing the original paper and repository.

### 2.3 Responsible Deployment Disclaimer
As specified in the Apache 2.0 license, the authors are not liable for any damages arising from the use of this software [LICENSE:113-119](). Users are solely responsible for:
1.  Ensuring that agents are executed in isolated sandboxes (e.g., Aliyun ECS instances or local Docker containers).
2.  Monitoring agent behavior to prevent recursive resource consumption or unintended network activity.

**Sources:** [LICENSE:103-119](), [README:33-62](), [README:112-126]()

---

## 3. Implementation of Policy in Code

The licensing and usage policies are reinforced by the system's architectural boundaries, specifically the information barriers between agents.

### Data Flow and License Attribution
The following diagram illustrates how the software (Apache 2.0) generates the dataset (CC BY 4.0) and where the policy-enforcing "Information Barrier" is implemented.

**CUA-Gym License and Data Flow**
```mermaid
graph TD
    subgraph "Software_Space (Apache_2.0)"
        A["batch_orchestrator.py"] --> B["Orchestrator_Agent"]
        B --> C["setup-gen (Generator)"]
        B --> D["reward-gen (Discriminator)"]
    end

    subgraph "Information_Barrier"
        C -- "CANNOT_SEE" --> D
        D -- "CANNOT_SEE" --> C
    end

    subgraph "Dataset_Space (CC_BY_4.0)"
        C --> E["initial_setup.py"]
        C --> F["golden_patch.py"]
        D --> G["reward.py"]
        E & F & G --> H["Verified_Task_Bundle"]
    end

    H --> I["Hugging_Face (xlangai/CUA-Gym)"]
```
**Sources:** [README:37-42](), [README:106-110](), [scripts/batch_orchestrator.py:1-20]()

### Policy Enforcement via Sandbox Isolation
The `Orchestrator` enforces responsible usage by isolating the execution of generated scripts within ephemeral environments.

**Environment Isolation Logic**
| Entity | Role | Implementation |
| :--- | :--- | :--- |
| **Executor** | Runs untrusted code | `env.py` / `LocalExecutor` |
| **Sandbox** | Cloud-based isolation | Aliyun ECS Instances |
| **Cleanup** | Resource management | `Orchestrator` auto-deletion of VMs |
| **Verification** | Policy compliance | `majority_vote_filter.py` |

**System Entity Association**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        direction LR
        L["LICENSE"] --- P["Apache_2.0"]
        S["scripts/batch_orchestrator.py"] --- O["Orchestrator"]
        E["env.py"] --- V["VM_Management"]
        F["filter/majority_vote_filter.py"] --- Q["Quality_Control"]
    end

    subgraph "Natural_Language_Space"
        direction LR
        P --- "Permitted_Commercial_Use"
        O --- "Adversarial_Loop_Control"
        V --- "Sandbox_Isolation"
        Q --- "Fragile_Reward_Rejection"
    end
```
**Sources:** [README:37-44](), [README:87-105](), [LICENSE:1-138]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/orchestrator.md](.claude/agents/orchestrator.md)
- [.claude/agents/reward-gen.md](.claude/agents/reward-gen.md)
- [.claude/agents/setup-gen.md](.claude/agents/setup-gen.md)
- [.claude/agents/task-gen.md](.claude/agents/task-gen.md)
- [.claude/commands/create-skill.md](.claude/commands/create-skill.md)
- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/mock_websites/REWARD_SKILL.md](.claude/skills/mock_websites/REWARD_SKILL.md)
- [.claude/skills/mock_websites/SKILL.md](.claude/skills/mock_websites/SKILL.md)
- [README.md](README.md)
- [filter/benchmark_tasks.json](filter/benchmark_tasks.json)

</details>



This page provides a comprehensive reference for terms, concepts, and architectural entities specific to the **CUA-Gym** codebase. It bridges the gap between high-level domain concepts and the specific Python classes and files that implement them.

## 1. Core Concepts & Terminology

### Adversarial Co-generation
The central mechanism of CUA-Gym where a **Generator** (`setup-gen`) and a **Discriminator** (`reward-gen`) are pitted against each other to produce verified task environments. The goal is to reach a state where the reward script accurately distinguishes between the "before" and "after" states of a task without having seen the code that produced them.
*   **Implementation**: Controlled by the `orchestrator` agent [`.claude/agents/orchestrator.md:11-13`]().
*   **Loop Condition**: Agreement is reached when `reward(golden_env) == 1.0` and `reward(initial_env) == 0.0` [`.claude/agents/reward-gen.md:75-77`]().

### Dual-Environment Mode
A mandatory execution pattern where every task is processed using two isolated Virtual Machines (VMs) simultaneously. This prevents state leakage and ensures that the reward script is verifying the environment state rather than local file side-effects.
*   **initial_env**: Hosts the `initial_setup.py` and represents the starting state for an agent [`.claude/agents/orchestrator.md:19-20`]().
*   **golden_env**: Hosts the `golden_patch.py` and represents the ground-truth successful state [`.claude/agents/orchestrator.md:21-21`]().

### Information Barrier
A security constraint that prevents the `reward-gen` agent from reading the source code of `initial_setup.py` or `golden_patch.py`. This ensures the reward function is derived purely from the `task_config.json` and environmental exploration, preventing "circular verification" where the reward simply looks for what the setup script did.
*   **Implementation**: The orchestrator enforces this by placing `reward-gen` in an isolated `reward_sandbox` directory [`.claude/agents/orchestrator.md:96-108`]().

### Verified Triple
The final output of a successful pipeline run, consisting of:
1.  **Task Instruction**: Natural language query for the agent.
2.  **Executable Environment**: The `initial_setup.py` script.
3.  **Verifiable Reward**: The `reward.py` script.
*   **Storage**: Final artifacts are moved to `output/final/<task_id>/` [`.claude/agents/orchestrator.md:77-77`]().

**Sources**: [`.claude/agents/orchestrator.md:11-108`](), [`.claude/agents/reward-gen.md:38-49`](), [`.claude/agents/reward-gen.md:75-77`]()

---

## 2. Pipeline Agents

The pipeline is driven by four specialized agents defined in [`.claude/settings.json:12-29`]().

| Agent Name | Role | Primary Responsibility | Code Pointer |
| :--- | :--- | :--- | :--- |
| `task-gen` | Planner | Brainstorms task IDs, instructions, and context. | [`.claude/agents/task-gen.md:6-10`]() |
| `orchestrator` | Manager | Manages VM lifecycles and the adversarial loop. | [`.claude/agents/orchestrator.md:6-13`]() |
| `setup-gen` | Generator | Writes `initial_setup.py` and `golden_patch.py`. | [`.claude/agents/setup-gen.md:9-16`]() |
| `reward-gen` | Discriminator | Writes `reward.py` and the `REVIEW.md` verdict. | [`.claude/agents/reward-gen.md:9-17`]() |

**Sources**: [`.claude/settings.json:12-29`](), [`.claude/agents/task-gen.md:6-10`](), [`.claude/agents/orchestrator.md:6-13`](), [`.claude/agents/setup-gen.md:9-16`](), [`.claude/agents/reward-gen.md:9-17`]()

---

## 3. Data Flow and Entity Mapping

The following diagram illustrates how natural language task descriptions are transformed into code entities across isolated environments.

### Task Synthesis to Environment Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g. 'Generate Calc tasks')"]
        TaskSpec["task_config.json (Instruction + Context)"]
    end

    subgraph "Code Entity Space (Local)"
        TaskGenAgent[".claude/agents/task-gen.md"]
        OrchestratorAgent[".claude/agents/orchestrator.md"]
        SetupGenAgent[".claude/agents/setup-gen.md"]
        RewardGenAgent[".claude/agents/reward-gen.md"]
    end

    subgraph "Remote VM Space (Aliyun ECS)"
        subgraph "initial_env"
            InitialSetup["initial_setup.py"]
            InitialArtifact["/home/user/task.xlsx"]
        end
        subgraph "golden_env"
            GoldenPatch["golden_patch.py"]
            GoldenArtifact["/home/user/task.xlsx"]
        end
    end

    UserPrompt --> TaskGenAgent
    TaskGenAgent --> TaskSpec
    TaskSpec --> OrchestratorAgent
    OrchestratorAgent --> SetupGenAgent
    OrchestratorAgent --> RewardGenAgent
    SetupGenAgent --> InitialSetup
    SetupGenAgent --> GoldenPatch
    InitialSetup -- "executes on" --> InitialArtifact
    GoldenPatch -- "executes on" --> GoldenArtifact
```
**Sources**: [`.claude/agents/orchestrator.md:19-21`](), [`.claude/agents/orchestrator.md:83-90`](), [`.claude/agents/setup-gen.md:11-14`]()

---

## 4. Domain Concepts (Skills)

### SKILL.md
A knowledge base file located in `.claude/skills/<domain>/` that provides domain-specific Python patterns for creating and verifying files.
*   **Audience**: Consumed by `setup-gen` (for creation) and `reward-gen` (for verification) [`.claude/commands/create-skill.md:17-19`]().
*   **Sections**: Contains "Creating & Writing Files", "Reading & Verifying Files", and "Bitter Lessons" [`.claude/commands/create-skill.md:114-135`]().

### Bitter Lessons
A specific section in a `SKILL.md` documenting non-obvious API behaviors, silent failures, or format quirks (e.g., how LibreOffice handles hidden sheets or how VLC requires specific environment variables) [`.claude/commands/create-skill.md:21-21`]().

### Mock Website State API
A unified HTTP interface used by the 94 mock web applications in CUA-Gym-Hub.
*   **sid (Session ID)**: A UUID that isolates environment state for parallel workers [`.claude/skills/mock_websites/SKILL.md:125-145`]().
*   **State Injection**: The `/post` endpoint allows `setup-gen` to inject JSON state into the mock [`.claude/skills/mock_websites/SKILL.md:45-51`]().
*   **State Inspection**: The `/go` endpoint allows `reward-gen` to retrieve `initial_state`, `current_state`, and `state_diff` [`.claude/skills/mock_websites/SKILL.md:55-68`]().

**Sources**: [`.claude/commands/create-skill.md:17-135`](), [`.claude/skills/mock_websites/SKILL.md:45-145`]()

---

## 5. Verification & Filtering Entities

### REVIEW.md
A structured feedback file written by `reward-gen` that signals the outcome of a verification round.
*   **Verdicts**: Can be `PASS` or `FAIL` [`.claude/agents/reward-gen.md:15-17`]().
*   **Feedback**: If `FAIL`, contains actionable instructions for `setup-gen` to fix the scripts [`.claude/agents/setup-gen.md:16-16`]().

### LLM-as-Judge
A mechanism for verifying subjective or semantic task components (e.g., "is this email professional?").
*   **Constraint**: Programmatic checks must constitute ≥ 60% of the score [`.claude/agents/reward-gen.md:128-128`]().
*   **Helper**: Invoked via `call_llm_judge` from the pre-deployed `reward_judge.py` on the VM [`.claude/agents/reward-gen.md:140-144`]().

### Majority-Vote Filter
A post-processing step where multiple LLM "critics" vote on the quality of a generated task.
*   **Verdicts**: `keep`, `modify_query`, or `reject` [`filter/benchmark_tasks.json:2-25`]().
*   **Severity**: Tasks are tagged with severity levels `P0` (fatal) to `P3` (minor) [`filter/benchmark_tasks.json:2-25`]().

### Verification Flow Diagram
```mermaid
graph LR
    subgraph "Adversarial Verification"
        RewardScript["reward.py"]
        InitialEnv["initial_env"]
        GoldenEnv["golden_env"]
        Verdict["REVIEW.md"]
    end

    subgraph "Quality Filtering"
        FinalArtifacts["output/final/"]
        MVFilter["majority_vote_filter.py"]
        Critic["Critic LLM (GPT-4o)"]
        Dataset["Final Dataset"]
    end

    RewardScript -- "runs on" --> InitialEnv
    RewardScript -- "runs on" --> GoldenEnv
    InitialEnv & GoldenEnv -- "outputs REWARD: X.X" --> Verdict
    Verdict -- "if PASS" --> FinalArtifacts
    FinalArtifacts --> MVFilter
    MVFilter -- "calls" --> Critic
    Critic -- "Vote (Keep/Reject)" --> Dataset
```
**Sources**: [`.claude/agents/reward-gen.md:75-77`](), [`.claude/agents/reward-gen.md:90-90`](), [`filter/benchmark_tasks.json:2-25`](), [`README.md:43-43`]()

---

## 6. Infrastructure Terms

### env_cli.py
The command-line interface for managing VM environments. It supports `create`, `delete`, and `execute` commands [`.claude/agents/orchestrator.md:181-190`]().

### batch_orchestrator.py
The script used to run the orchestrator agent across a full JSON file of tasks in parallel [`.claude/agents/orchestrator.md:57-59`]().

### GUI-Ready State
A requirement for `initial_setup.py` to not only create files but also launch the target application with the file open, ensuring the VM is ready for a human or agent to use immediately [`.claude/agents/setup-gen.md:121-131`]().

**Sources**: [`.claude/agents/orchestrator.md:57-190`](), [`.claude/agents/setup-gen.md:121-131`]()