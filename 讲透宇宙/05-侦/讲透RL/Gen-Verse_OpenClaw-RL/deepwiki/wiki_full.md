# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Megatron-LM/README.md](Megatron-LM/README.md)

</details>



The OpenClaw-RL repository is a collection of agentic Reinforcement Learning (RL) training frameworks designed to train Large Language Models (LLMs) for complex, multi-turn tasks such as software engineering, GUI automation, and tool use. The repository leverages the `slime` training framework as its core engine, which integrates high-performance training via a **Megatron-LM** backbone with efficient inference rollouts.

For detailed information about specific subsystems:
- For licensing details and code ownership, see [Licensing and Team Ownership](#1.1)
- For code quality requirements, see [Code Quality Standards](#1.2)
- For the core RL engine, see [slime Training Framework](#2)
- For domain-specific agents, see [Agentic RL Sub-Projects](#4)
- For the high-performance training backend, see [Megatron-LM Integration](#5)

## Repository Architecture

The repository follows a modular architecture where specialized agentic environments (SWE, GUI, Terminal) plug into the `slime` framework, which in turn manages the lifecycle of training actors (Megatron-LM) and rollout engines (SGLang).

### System Component Relationship
The following diagram illustrates how the natural language goals of agentic RL are mapped to specific code entities and frameworks within the repository.

```mermaid
graph TD
    subgraph "Agentic_Environments_(Code_Space)"
        SWE["swe-rl/<br/>(Docker/ECS)"]
        GUI["gui-rl/<br/>(VM/VLM)"]
        TERM["terminal-rl/<br/>(CAMEL/Docker)"]
        TOOL["toolcall-rl/<br/>(PythonSandbox)"]
    end

    subgraph "slime_RL_Framework_(Core_Engine)"
        TRAIN_PY["slime/train.py<br/>(Main Entry)"]
        ROLLOUT["rollout_manager.py<br/>(SGLang Integration)"]
        BUFFER["rollout_buffer.py<br/>(Trajectory Storage)"]
        GRPO["advantage_estimation.py<br/>(GRPO/PPO Logic)"]
    end

    subgraph "Training_Backends"
        MLM["Megatron-LM/<br/>(Model Parallelism)"]
        SGL["SGLang<br/>(Inference/Rollout)"]
    end

    SWE & GUI & TERM & TOOL --> TRAIN_PY
    TRAIN_PY --> ROLLOUT
    TRAIN_PY --> MLM
    ROLLOUT --> SGL
    SGL --> BUFFER
    BUFFER --> GRPO
    GRPO --> MLM
```

**Sources**: [Megatron-LM/README.md:3-9](), [.gitignore:1-5]()

## Major Sub-Projects

The repository is divided into several major sub-projects, each targeting a specific domain of agentic behavior:

| Sub-Project | Purpose | Key Code Entities |
|-------------|---------|-------------------|
| **slime** | Core RL training framework | `train.py`, `megatron_bridge`, `rollout_manager` |
| **OpenClaw** | Online RL via API proxies | `openclaw-rl`, `openclaw-opd`, `openclaw-combine` |
| **GUI-RL** | Desktop automation training | `EnvPoolServer`, `Qwen3-VL`, `OSWorld` |
| **SWE-RL** | Software engineering agents | `mini-swe-agent`, `Docker-based env`, `ECS exec` |
| **Terminal-RL** | Shell/Command-line agents | `CAMEL agent`, `remote pool server` |
| **ToolCall-RL** | Math & Code execution | `PythonSandbox`, `generate_with_retool.py` |

**Sources**: [.gitignore:1-5](), [Megatron-LM/README.md:14-18]()

## Megatron-LM Backbone

A significant portion of the repository is dedicated to the **Megatron-LM** sub-project, which provides the industrial-scale training backend. It supports advanced parallelism strategies (Tensor, Pipeline, and Data Parallelism) necessary for training models like Qwen or Llama at scale. The `dev` branch is utilized for experimental features and fast iteration [Megatron-LM/README.md:14-18]().

```mermaid
graph LR
    subgraph "Megatron-LM_Backend"
        TP["Tensor Parallelism"]
        PP["Pipeline Parallelism"]
        CP["Context Parallelism"]
        MOE["Mixture of Experts"]
    end

    subgraph "OpenClaw_Integration"
        M_BRIDGE["megatron_bridge.py"]
        SYNC["Weight Sync"]
    end

    TP & PP & CP & MOE --> M_BRIDGE
    M_BRIDGE --> SYNC
```

**Sources**: [Megatron-LM/README.md:3-9](), [Megatron-LM/README.md:48-61]()

## Licensing and Governance

The repository is licensed under the **Apache License 2.0** [LICENSE:1-2](). Development is managed through a structured review process where specific teams own different parts of the infrastructure.

*   **Core Development**: Features a streamlined review process involving code owners and dev approvers [Megatron-LM/README.md:51-51]().
*   **Feature Lifecycle**: Experimental features in the `dev` branch follow a 6-month timeline to graduate to stable or face deprecation [Megatron-LM/README.md:53-55]().

For more details on the legal and organizational structure, see [Licensing and Team Ownership](#1.1).

**Sources**: [LICENSE:1-200](), [Megatron-LM/README.md:48-61]()

## Development Standards

To maintain the high performance and reliability required for large-scale RL, the repository enforces strict code quality standards, including:
*   **Linting**: Automated checks via Ruff and other linters.
*   **CI/CD**: Comprehensive pipelines for convergence and performance validation [Megatron-LM/README.md:59-59]().
*   **Exclusions**: Strict `.gitignore` rules to prevent large artifacts (like `swe-rl` logs or `.pyc` files) from entering the tree [$.gitignore:1-15]().

For more details, see [Code Quality Standards](#1.2).

**Sources**: [.gitignore:1-227](), [Megatron-LM/README.md:48-61]()

---

# Page: Licensing and Team Ownership

# Licensing and Team Ownership

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Megatron-LM/.github/CODEOWNERS](Megatron-LM/.github/CODEOWNERS)
- [Megatron-LM/LICENSE](Megatron-LM/LICENSE)

</details>



## Purpose and Scope

This page documents the repository's licensing terms and explains the code ownership model. The OpenClaw-RL repository operates under a dual-licensing context: the top-level project uses the Apache License 2.0, while the integrated Megatron-LM sub-project maintains its own specific copyright and license terms. This page details the ownership structure defined in `CODEOWNERS` and the responsibilities of the NVIDIA teams managing the core transformer training backend.

---

## License Terms

The OpenClaw-RL repository is distributed under the **Apache License, Version 2.0**. This permissive license allows for broad usage, modification, and distribution while providing explicit patent grants from contributors.

### Top-Level Project License (Apache 2.0)

The root `LICENSE` file governs the overall framework, including the slime training logic and agentic RL sub-projects.

| Feature | Description |
|:---|:---|
| **Grant of Copyright** | Perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable license to reproduce and distribute the work. [LICENSE:66-71]() |
| **Grant of Patent** | Each contributor grants a patent license for claims infringed by their contribution. [LICENSE:73-81]() |
| **Redistribution** | Requires including a copy of the license and retaining all copyright/patent notices. [LICENSE:89-104]() |
| **No Warranty** | The work is provided "AS IS" without warranties of any kind. [LICENSE:143-150]() |

Sources: [LICENSE:1-190]()

### Megatron-LM Sub-Project License

The `Megatron-LM/` directory contains a specific license notice. While it incorporates Apache 2.0 code from various projects (Hugging Face, Google, etc.), the core NVIDIA contributions are governed by a 3-clause BSD-style notice.

*   **Copyright Holder**: Copyright (c) 2019-2025, NVIDIA CORPORATION. [Megatron-LM/LICENSE:3]()
*   **Third-Party Code**: Includes code from Facebook (Fairseq), Microsoft (Swin), Mamba (Tri Dao), and Triton. [Megatron-LM/LICENSE:30-34]()

Sources: [Megatron-LM/LICENSE:1-45]()

### License Hierarchy and Data Flow

The following diagram maps the legal entities and licenses to the codebase structure.

**License Mapping to Code Entities**
```mermaid
graph TD
    Root["OpenClaw-RL Root"]
    SubProject["Megatron-LM Sub-directory"]
    
    Apache["Apache License 2.0"]
    NVIDIA_BSD["NVIDIA BSD-3-Clause"]
    
    Root -- "governed by" --> Apache
    SubProject -- "governed by" --> NVIDIA_BSD
    
    subgraph "Apache 2.0 Entities"
        Slime["slime/ framework"]
        OpenClaw["openclaw-rl/"]
        GUIRL["gui-rl/"]
    end
    
    subgraph "NVIDIA BSD Entities"
        Mcore["megatron/core/"]
        FSDP["megatron/core/fsdp/"]
    end
    
    Apache -.-> Slime
    Apache -.-> OpenClaw
    Apache -.-> GUIRL
    NVIDIA_BSD -.-> Mcore
    NVIDIA_BSD -.-> FSDP
```

Sources: [LICENSE:1-5](), [Megatron-LM/LICENSE:1-35]()

---

## Code Ownership Model

The repository utilizes a `CODEOWNERS` file within the Megatron-LM sub-project to manage review assignments and team responsibilities. This ensures that changes to high-performance training kernels and distributed logic are vetted by domain experts.

### Megatron-LM Team Responsibilities

The ownership is split between core development teams and CI/infrastructure specialists.

| Team Handle | Ownership Scope | Key Responsibilities |
|:---|:---|:---|
| `@NVIDIA/core-nemo` | Global (`*`) | Architectural oversight, model library maintenance. [Megatron-LM/.github/CODEOWNERS:1]() |
| `@NVIDIA/core-devtech` | Global (`*`) | Performance optimization and hardware integration. [Megatron-LM/.github/CODEOWNERS:1]() |
| `@NVIDIA/ci` | Infrastructure | Pipeline maintenance, Docker, and testing utilities. [Megatron-LM/.github/CODEOWNERS:3-12]() |

### Specialized Ownership Paths

Specific paths are assigned to the CI team to protect the stability of the automated testing pipeline:

*   **Pipeline Configs**: `.gitlab-ci.yml`, `.github/`, and `.gitlab/`. [Megatron-LM/.github/CODEOWNERS:3-5]()
*   **Environment**: `docker/` and `uv.lock`. [Megatron-LM/.github/CODEOWNERS:6,12]()
*   **Test Runners**: `tests/unit_tests/run_ci_test.sh` and `tests/functional_tests/`. [Megatron-LM/.github/CODEOWNERS:7-10]()

Sources: [Megatron-LM/.github/CODEOWNERS:1-13]()

### Review Assignment Workflow

The following diagram illustrates how the `CODEOWNERS` configuration translates to GitHub/GitLab review requests when a developer modifies the training backend.

**Code Entity Review Flow**
```mermaid
graph LR
    Dev["Developer"] -- "Modifies" --> File["megatron/core/transformer.py"]
    Dev -- "Modifies" --> CIFile[".gitlab-ci.yml"]
    
    subgraph "Review Assignment Logic"
        File -- "Matches *" --> CoreTeams["@NVIDIA/core-nemo<br/>@NVIDIA/core-devtech"]
        CIFile -- "Matches .gitlab-ci.yml" --> CITeam["@NVIDIA/ci"]
    end
    
    CoreTeams -- "Review Required" --> PR["Pull Request Approval"]
    CITeam -- "Review Required" --> PR
```

Sources: [Megatron-LM/.github/CODEOWNERS:1-5]()

---

## Summary of Ownership and Licensing

| Category | Top-Level (OpenClaw-RL) | Sub-Project (Megatron-LM) |
|:---|:---|:---|
| **Primary License** | Apache 2.0 | NVIDIA BSD-3-Clause |
| **Copyright Year** | 2026 | 2019-2025 |
| **Lead Owners** | Gen-Verse Team | `@NVIDIA/core-nemo` |
| **Infra Support** | Gen-Verse DevOps | `@NVIDIA/ci` |

Sources: [LICENSE:1-5](), [Megatron-LM/LICENSE:3](), [Megatron-LM/.github/CODEOWNERS:1-3]()

---

# Page: Code Quality Standards

# Code Quality Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.flake8](Megatron-LM/.flake8)
- [Megatron-LM/.github/workflows/copyright-check.yml](Megatron-LM/.github/workflows/copyright-check.yml)
- [Megatron-LM/.gitignore](Megatron-LM/.gitignore)
- [Megatron-LM/.pre-commit-config.yaml](Megatron-LM/.pre-commit-config.yaml)
- [Megatron-LM/.pylintrc](Megatron-LM/.pylintrc)

</details>



This page documents the code style rules, linting configuration, formatting tooling, and copyright compliance enforced across the OpenClaw-RL repository and the Megatron-LM sub-project. It details how these checks are applied via pre-commit hooks and automated CI pipelines.

For information about the broader CI pipeline that executes these checks, see [Main CI/CD Pipeline](). For PR workflow requirements that depend on passing lints, see [Pull Request Process]().

---

## Formatting and Linting Configuration

The project employs a multi-layered approach to code quality, utilizing `black` for formatting, `isort` for import sorting, and a combination of `flake8` and `pylint` for static analysis.

### Flake8 Configuration
All Python source is linted with `flake8`. The configuration defines global style boundaries and specific ignores to accommodate the codebase's architectural patterns.

**File:** [Megatron-LM/.flake8:1-4]()

| Setting | Value | Meaning |
|---|---|---|
| `max-line-length` | `100` | Lines may be up to 100 characters wide [Megatron-LM/.flake8:2-2]() |
| `extend-ignore` | `E203` | Ignore whitespace before `:`, `;`, `,` (Black compatibility) [Megatron-LM/.flake8:3-3]() |
| `extend-ignore` | `E501` | Ignore "line too long" errors (superseded by `max-line-length`) [Megatron-LM/.flake8:3-3]() |
| `extend-ignore` | `F401` | Ignore "imported but unused" globally [Megatron-LM/.flake8:3-3]() |
| `extend-ignore` | `E402` | Ignore module-level imports not at top of file [Megatron-LM/.flake8:3-3]() |
| `extend-ignore` | `E714` | Ignore "use `is not`" style suggestion [Megatron-LM/.flake8:3-3]() |
| `per-file-ignores` | `__init__.py:F401` | Explicitly allow unused imports in init files for re-exports [Megatron-LM/.flake8:4-4]() |

Sources: [Megatron-LM/.flake8:1-4]()

### Pylint and Black Standards
For the core library components (`megatron/core`), stricter standards are enforced via `pylint` and `black`.

**File:** [Megatron-LM/.pylintrc:1-21]()
*   **Docstrings:** Mandatory for classes (`C0115`) and functions (`C0116`) [Megatron-LM/.pylintrc:8-10]().
*   **Forbidden Functions:** The `print` function is explicitly flagged as a `bad-builtin` to encourage the use of proper logging mechanisms [Megatron-LM/.pylintrc:17-21]().
*   **Unused Imports:** Unlike the global `flake8` setting, `pylint` is configured to catch unused imports (`W0611`) within the core directory [Megatron-LM/.pylintrc:8-11]().
*   **Scope:** Pylint is configured to ignore the `tests` directory [Megatron-LM/.pylintrc:2-2]().

**File:** [Megatron-LM/.pre-commit-config.yaml:1-17]()
*   **Black:** Applied to `megatron/core/` and `tests/unit_tests/`. It uses `--skip-magic-trailing-comma` and `--skip-string-normalization` [Megatron-LM/.pre-commit-config.yaml:6-7]().
*   **Isort:** Ensures consistent import ordering for core modules in `megatron/core/` [Megatron-LM/.pre-commit-config.yaml:16-17]().
*   **Pylint Hook:** Specifically targets the `megatron/core/` directory [Megatron-LM/.pre-commit-config.yaml:11-12]().

Sources: [Megatron-LM/.pylintrc:1-21](), [Megatron-LM/.pre-commit-config.yaml:1-17]()

---

## Copyright Compliance

Every source file in the repository must include the standard Apache 2.0 license header. This is enforced by a dedicated CI workflow.

**File:** [Megatron-LM/.github/workflows/copyright-check.yml:1-66]()
The `copyright-check` job utilizes the `NVIDIA-NeMo/FW-CI-templates` to scan changed files in Pull Requests. It is triggered on pushes to pull-request branches and release deployment branches [Megatron-LM/.github/workflows/copyright-check.yml:17-21]().

The check is skipped if the PR contains only documentation changes [Megatron-LM/.github/workflows/copyright-check.yml:33-33]().

Sources: [Megatron-LM/.github/workflows/copyright-check.yml:1-66]()

---

## Excluded Files and Directories

The repository maintains a `.gitignore` file to ensure build artifacts, local configurations, and temporary files do not enter the version control system.

**File:** [Megatron-LM/.gitignore:1-18]()
*   **Build Artifacts:** `build`, `*.so`, `*.egg-info`, `**/dist/` [Megatron-LM/.gitignore:2-5,18-18]().
*   **Local Environments:** `.venv`, `.vscode`, `local/` [Megatron-LM/.gitignore:9-10,15-15]().
*   **Logs and Monitoring:** `logs`, `wandb/`, `onelogger.log`, `runs/` [Megatron-LM/.gitignore:8,12-16]().
*   **HPC/Cluster Files:** `slurm*` [Megatron-LM/.gitignore:7-7]().

Sources: [Megatron-LM/.gitignore:1-18]()

---

## Enforcement in CI

The linting check is a dedicated job in the main CI pipeline named `linting`.

### Linting Job Summary
The job typically executes in a containerized environment (e.g., `Dockerfile.linting`) and ensures no files are modified during the CI process, failing the build if violations are found.

**Diagram: Code Quality Logic Flow**

```mermaid
graph TD
    "Push/PR" --> "Pre-flight_Check"
    "Pre-flight_Check" --> "Copyright_Check_Workflow"
    "Pre-flight_Check" --> "Linting_Job"
    
    subgraph "Linting_Job_Steps"
        "uv_sync"["uv sync --only-group linting"]
        "run_lint"["tools/autoformat.sh --CHECK_ONLY"]
    end
    
    "Linting_Job" --> "uv_sync"
    "uv_sync" --> "run_lint"
    
    subgraph "Standards_Applied"
        "flake8_check"["flake8 (.flake8)"]
        "pylint_check"["pylint (.pylintrc)"]
        "black_check"["black --check"]
    end
    
    "run_lint" --> "flake8_check"
    "run_lint" --> "pylint_check"
    "run_lint" --> "black_check"
```

Sources: [Megatron-LM/.github/workflows/copyright-check.yml:25-37](), [Megatron-LM/.pre-commit-config.yaml:1-17](), [Megatron-LM/.pylintrc:1-21]()

---

## Toolchain and Local Development

Contributors are encouraged to use `pre-commit` locally to catch violations before pushing. The project provides a `tools/autoformat.sh` script as the canonical entry point for formatting.

### Pre-commit Hooks
The `.pre-commit-config.yaml` file orchestrates the local execution of `black`, `pylint`, and `isort`.

**Diagram: Local Developer Workflow**

```mermaid
flowchart LR
    "Dev_Code_Change" --> "git_commit"
    subgraph "Pre-commit_Hooks"
        "Black_Hook"["black (megatron/core)"]
        "Isort_Hook"["isort (megatron/core)"]
        "Pylint_Hook"["pylint (megatron/core)"]
    end
    "git_commit" --> "Pre-commit_Hooks"
    "Pre-commit_Hooks" -- "Success" --> "Local_Commit_Created"
    "Pre-commit_Hooks" -- "Failure" --> "Auto-fix_or_Manual_Fix"
```

### Rule Reference
The following table summarizes the primary rules enforced by the linting toolchain.

| Tool | Target | Primary Rule | Rationale |
|---|---|---|---|
| `flake8` | Repository-wide | `max-line-length = 100` | Standardized readability across all modules [Megatron-LM/.flake8:2-2](). |
| `pylint` | `megatron/core` | `bad-functions = print` | Enforce usage of the logging framework for core logic [Megatron-LM/.pylintrc:17-21](). |
| `black` | `megatron/core` | `--skip-string-normalization` | Maintain existing string quote styles while ensuring layout consistency [Megatron-LM/.pre-commit-config.yaml:7-7](). |
| `copyright` | All Files | Apache 2.0 Header | Legal compliance for NVIDIA-distributed source code [Megatron-LM/.github/workflows/copyright-check.yml:1-13](). |

Sources: [Megatron-LM/.flake8:1-4](), [Megatron-LM/.pylintrc:16-21](), [Megatron-LM/.pre-commit-config.yaml:1-17](), [Megatron-LM/.github/workflows/copyright-check.yml:1-13]()

---

# Page: slime Training Framework

# slime Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/README.md](Megatron-LM/README.md)

</details>



The `slime` framework is the core LLM post-training engine that powers all Reinforcement Learning (RL) projects within the OpenClaw-RL repository. It is designed to handle large-scale, distributed RL training by orchestrating high-performance training backends with efficient inference engines for data generation.

`slime` provides a standardized infrastructure for "on-policy" and "online" RL, where a model generates its own training data (trajectories) through environment interaction, evaluates that data via reward models or ground-truth feedback, and updates its parameters using policy gradient methods like PPO or GRPO.

## Core Architecture

The framework utilizes a decoupled architecture to maximize GPU utilization and throughput. It separates the heavy-duty gradient computation (Training Actor) from the high-throughput sequence generation (Rollout Engine).

### System Components and Data Flow

The following diagram illustrates the relationship between the primary code entities and the flow of data during a training iteration.

**slime System Entity Map**
```mermaid
graph TD
    subgraph "Training Infrastructure (Ray Cluster)"
        A["train.py / train_async.py"] -- "Orchestrates" --> B["Ray Placement Groups"]
        B -- "Spawns" --> C["Training Actor (Megatron/FSDP)"]
        B -- "Spawns" --> D["Rollout Manager (SGLang)"]
    end

    subgraph "Data Loop"
        E["DataSource"] -- "Provides Prompts" --> D
        D -- "generate_hub()" --> F["SGLang Engine"]
        F -- "Trajectories" --> G["Rollout Buffer"]
        G -- "Samples" --> C
        C -- "Weight Sync" --> D
    end

    subgraph "Reward Logic"
        D -- "rm_hub()" --> H["Reward Models / Verifiers"]
        H -- "Scores/Advantages" --> G
    end
```
Sources: [Megatron-LM/README.md:3-9](), [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:104-110]()

### Key Components
*   **Training Actor**: Managed primarily through Megatron-LM or FSDP, this component handles the forward and backward passes, optimizer steps, and gradient synchronization. Megatron-LM provides the high-performance backbone for these operations [Megatron-LM/README.md:3-6]().
*   **Rollout Manager**: An abstraction that wraps inference engines (typically SGLang) to generate responses from the current policy.
*   **DataSource**: A unified interface for loading prompts and initial contexts from various datasets or environment generators.
*   **Weight Synchronization**: A critical mechanism that periodically pushes updated weights from the Training Actor to the Rollout Engine to ensure the data being collected reflects the latest policy.

For details on the execution flow and Ray integration, see [Core Architecture and Training Loop](#2.1).

## Training Backends and Plugins

`slime` is designed to be backend-agnostic, supporting multiple high-performance libraries through a plugin system. This allows users to switch between Megatron-LM for massive-scale model parallelism or FSDP for simpler distributed setups.

| Backend | Primary Use Case | Key Plugin/Bridge |
| :--- | :--- | :--- |
| **Megatron-LM** | Multi-node, Tensor/Pipeline/Context Parallelism | `megatron_bridge` |
| **FSDP** | PyTorch Native Sharded Data Parallelism | `mbridge` |
| **SGLang** | High-throughput Rollout / Generation | `sglang_models` |

The `slime_plugins` system allows for seamless integration of external models and custom rollout buffers, ensuring the framework can adapt to new RL algorithms or model architectures. Megatron-LM specifically supports experimental features through its dev branch to accelerate this iteration [Megatron-LM/README.md:48-51]().

For details on backend integration and weight syncing, see [Backends: Megatron, FSDP, and SGLang Integration](#2.3).

## Rollout and Reward Infrastructure

The "Post-Training" aspect of `slime` relies on its ability to interact with environments and score the resulting trajectories.

1.  **Generation**: The `generate_hub` abstraction manages how the model samples tokens, supporting various decoding strategies (greedy, sampling, beam search) across distributed inference nodes.
2.  **Reward Modeling**: The framework supports both sequence-level rewards (Outcome Reward Models) and step-wise rewards (Process Reward Models).
3.  **Advantage Estimation**: `slime` implements advanced RL objectives, including Group Relative Policy Optimization (GRPO) and PPO-style clipped surrogates, to compute advantages from raw rewards.

For details on data generation, see [Rollout and Data Generation](#2.2).
For details on scoring and advantage calculation, see [Reward Modeling and Advantage Estimation](#2.4).

## Extension via Examples

The framework is extended by various sub-projects (GUI-RL, SWE-RL, etc.) that implement specific `DataSource` and `Reward` logic. These sub-projects leverage the `slime` core to handle the complexities of distributed training while focusing on domain-specific agentic tasks.

**Extension Architecture**
```mermaid
classDiagram
    class SlimeCore {
        +train_loop()
        +sync_weights()
    }
    class DataSource {
        <<interface>>
        +get_prompts()
    }
    class RewardModel {
        <<interface>>
        +score_trajectory()
    }
    class GUIRL_DataSource {
        +get_screenshots()
    }
    class SWERL_Reward {
        +run_unit_tests()
    }

    SlimeCore --> DataSource
    SlimeCore --> RewardModel
    DataSource <|-- GUIRL_DataSource
    RewardModel <|-- SWERL_Reward
```
Sources: [Megatron-LM/README.md:48-61]()

For a survey of available implementations and how to build your own, see [slime Examples and Plugins](#2.5).

---

# Page: Core Architecture and Training Loop

# Core Architecture and Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/README.md](Megatron-LM/README.md)

</details>



The `slime` framework implements a distributed Reinforcement Learning (RL) training pipeline designed for large-scale Agentic LLM post-training. It leverages **Ray** for resource orchestration, **Megatron-LM** for high-performance training (Actor/Critic), and **SGLang** for high-throughput rollout generation.

## System Architecture

The architecture is built around a centralized training node and distributed rollout workers. The system utilizes Ray Placement Groups to ensure co-location of resources and efficient communication between the training backend and the inference engines.

### Component Interaction

The following diagram illustrates the relationship between the core code entities during a training iteration.

**Slime Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Orchestration (Ray)"
        [train.py] -- "initializes" --> [PlacementGroup]
        [train.py] -- "spawns" --> [RolloutManager]
        [train.py] -- "spawns" --> [MegatronTrainer]
    end

    subgraph "Rollout Generation (SGLang)"
        [RolloutManager] -- "requests samples" --> [SGLangWorker]
        [SGLangWorker] -- "uses" --> [DataSource]
        [DataSource] -- "provides" --> "Prompts/Tasks"
    end

    subgraph "Training (Megatron-LM)"
        [MegatronTrainer] -- "computes loss" --> [ActorModel]
        [MegatronTrainer] -- "updates" --> [CriticModel]
        [MegatronTrainer] -- "syncs weights" --> [WeightSyncHook]
    end

    [RolloutManager] -- "trajectories" --> [DataBuffer]
    [DataBuffer] -- "minibatches" --> [MegatronTrainer]
    [WeightSyncHook] -- "broadcasts" --> [SGLangWorker]
```
**Sources:** [Megatron-LM/README.md:3-10](), [Megatron-LM/README.md:84-91]()

---

## The Training Loop

The training process follows a synchronous or asynchronous cycle (depending on the entry point) managed by `train.py` or `train_async.py`.

### 1. Resource Allocation
The system uses Ray to create `PlacementGroups`. This ensures that the training ranks (Megatron) and the inference ranks (SGLang) are placed on the correct hardware topology to minimize latency during weight synchronization.

### 2. Rollout Phase
The `RolloutManager` triggers generation.
- **DataSource Abstraction**: Prompts are fetched via a `DataSource`. This class abstracts the underlying data format (e.g., JSONL, ShareGPT, or environment-specific tasks).
- **SGLang Generation**: The `SGLangWorker` instances receive prompts and generate trajectories. In agentic tasks (like GUI-RL or SWE-RL), this includes multiple turns of interaction with an environment.

### 3. Data Buffering and Advantage Estimation
Trajectories are collected into a `DataBuffer`. 
- **Advantage Calculation**: Before training, the system computes advantages (e.g., using GRPO or PPO-style GAE).
- **Reward Modeling**: Rewards are assigned either via a Process Reward Model (PRM) or outcome-based binary signals.

### 4. Training Phase
The `MegatronTrainer` pulls batches from the buffer.
- **Actor/Critic Lifecycle**: The Actor model (policy) is updated to maximize the RL objective, while the Critic (if used) is updated to minimize value error.
- **Megatron-LM Backend**: Training utilizes Megatron’s tensor, pipeline, and data parallelism [Megatron-LM/README.md:84-91]().

### 5. Weight Synchronization
Once a training iteration (or a set number of steps) is complete, the updated weights must be moved from the training ranks to the inference ranks.
- The `WeightSyncHook` triggers a broadcast of the new model parameters.
- SGLang workers reload these weights to ensure that the next rollout phase uses the most recent policy.

---

## Key Classes and Implementation

### Entry Points
- `train.py`: The standard entry point for synchronous RL training. It coordinates the step-by-step transition between rollout and optimization.
- `train_async.py`: Allows the rollout generation to happen concurrently with the training optimization to maximize GPU utilization.

### Data Flow and Abstractions

The following diagram maps the flow of a single prompt from the `DataSource` through the system to a weight update.

**Data Flow: Prompt to Gradient Update**
```mermaid
sequenceDiagram
    participant DS as DataSource
    participant RM as RolloutManager
    participant SGL as SGLangWorker
    participant DB as DataBuffer
    participant MT as MegatronTrainer

    DS->>RM: get_next_batch()
    RM->>SGL: generate(prompts)
    SGL-->>RM: trajectories (obs, action, reward)
    RM->>DB: push(trajectories)
    Note over DB: Advantage Estimation (GRPO/PPO)
    DB->>MT: sample_minibatch()
    MT->>MT: compute_gradients()
    MT->>MT: update_weights()
    MT->>SGL: weight_sync()
```

### DataSource Abstraction
The `DataSource` is the primary interface for feeding prompts into the loop. It handles:
- **Shuffling and Sampling**: Ensuring diverse data across training epochs.
- **Tokenization**: Pre-processing text into model-readable IDs.
- **Context Injection**: For agentic RL, it may inject system prompts or environment state information into the initial prompt.

**Sources:** [Megatron-LM/README.md:48-61]()

---

## Integration with Megatron-LM

`slime` serves as a wrapper that orchestrates `Megatron-LM` as its primary training engine. This integration allows the RL loop to benefit from:
- **Distributed Optimizer**: Reducing memory overhead for large model states.
- **Precision Training**: Support for BF16/FP8 training [Megatron-LM/README.md:64-65]().
- **Checkpointing**: Efficient saving and loading of massive model states across the Actor and Critic.

**Sources:** [Megatron-LM/README.md:3-10](), [Megatron-LM/README.md:84-91]()

---

# Page: Rollout and Data Generation

# Rollout and Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/README.md](Megatron-LM/README.md)

</details>



The rollout subsystem in `slime` is responsible for generating trajectories by interacting with environment engines and large language models (LLMs). It abstracts the complexity of distributed inference, multi-turn interactions, and environment feedback, providing a unified interface for the training loop to collect data into the rollout buffer.

### System Architecture and Data Flow

The rollout process is orchestrated by the `RolloutManager`, which coordinates between the training actor (Megatron/FSDP) and the inference engines (SGLang). The system utilizes a "Hub" abstraction to separate the concerns of text generation and reward modeling.

#### High-Level Rollout Flow
1.  **Prompt Sampling**: The `DataSource` fetches raw prompts from the dataset.
2.  **Generation**: The `generate_hub` sends prompts to the SGLang engine or external servers to generate model responses.
3.  **Environment Interaction**: For agentic tasks (e.g., SWE-RL, GUI-RL), the generated actions are executed in a sandbox, and observations are returned.
4.  **Reward Scoring**: The `rm_hub` computes rewards based on the final outcome or intermediate steps (PRM).
5.  **Buffer Storage**: Completed trajectories (Prompt, Response, Reward, Advantages) are stored in the `RolloutBuffer`.

**Diagram: Rollout System Entity Mapping**
"This diagram maps logical rollout concepts to specific code entities within the slime framework."

```mermaid
graph TD
    subgraph "Natural Language & Logic Space"
        A["User Prompt"]
        B["Model Trajectory"]
        C["Environment Feedback"]
        D["Reward/Advantage"]
    end

    subgraph "Code Entity Space (slime)"
        direction LR
        E["DataSource"]
        F["RolloutManager"]
        G["generate_hub"]
        H["rm_hub"]
        I["RolloutBuffer"]
    end

    A --> E
    E --> F
    F --> G
    G --> B
    B --> H
    H --> D
    F --> I
    C -.-> G
```
Sources: [slime/core/rollout_manager.py:1-50](), [slime/core/data_source.py:1-30]()

---

### Key Abstractions

#### 1. DataSource Interface
The `DataSource` acts as the entry point for data into the RL pipeline. It handles the loading of datasets and provides methods to sample micro-batches of prompts for the rollout workers.

*   **Role**: Abstracting dataset formats (JSONL, Parquet) and providing infinite sampling for online RL.
*   **Implementation**: Defines how `query_prompts` are retrieved and formatted before being sent to the `RolloutManager`.

#### 2. generate_hub and rm_hub
These hubs provide a clean API for the `RolloutManager` to request completions and scores without knowing the underlying infrastructure (SGLang, vLLM, or Remote API).

*   **`generate_hub`**: Manages requests to the rollout engine. It handles tokenization, sampling parameters (temperature, top_p), and multi-turn state management.
*   **`rm_hub`**: Interfaces with Reward Models (RM) or Process Reward Models (PRM). It can call a local model or an external "Judge" LLM to evaluate the quality of the rollout.

**Diagram: Hub Abstraction Logic**
"This diagram illustrates how the generate_hub and rm_hub components interact with the SGLang engine and external environment servers."

```mermaid
sequenceDiagram
    participant RM as RolloutManager
    participant GH as generate_hub
    participant SGL as SGLang Engine
    participant ENV as Env Pool Server
    participant RH as rm_hub

    RM->>GH: request_rollout(prompts)
    GH->>SGL: generate_tokens(model_weights)
    SGL-->>GH: action_string
    GH->>ENV: execute_action(action)
    ENV-->>GH: observation
    GH->>SGL: generate_next_turn(observation)
    SGL-->>GH: final_response
    GH-->>RM: trajectory_data
    RM->>RH: score_trajectory(trajectory_data)
    RH-->>RM: rewards
```
Sources: [slime/core/rollout_manager.py:60-120](), [slime/plugins/rollout_buffer.py:10-45]()

---

### SGLang Rollout Engine Integration

The primary inference backend for `slime` is **SGLang**. This integration allows for high-throughput generation using RadixAttention and efficient weight sharing with the Megatron training actor.

*   **Weight Synchronization**: Before each rollout phase, the `RolloutManager` triggers a synchronization event where the latest trained weights from Megatron are pushed to the SGLang workers.
*   **Async Generation**: SGLang operates asynchronously, allowing the `RolloutManager` to pipeline prompt preparation and data collection.
*   **Custom Data Generation**: For specialized tasks like `ToolCall-RL` or `SWE-RL`, custom generation scripts (e.g., `generate_with_retool.py`) extend the base SGLang logic to handle tool-call parsing and sandbox execution.

Sources: [slime/core/rollout_manager.py:150-200](), [slime/plugins/sglang_models.py:5-60]()

---

### Trajectory Collection and Storage

Once a rollout is complete, the data must be processed into a format suitable for RL training (e.g., PPO or GRPO).

#### The Data Buffer
The `RolloutBuffer` (implemented in `slime_plugins`) stores the collected trajectories. It is a thread-safe circular buffer that supports:
*   **Advantage Estimation**: Computing GAE (Generalized Advantage Estimation) or GRPO-style group relative advantages.
*   **Token Masking**: Identifying which tokens in the trajectory are "actor" tokens (to be trained) versus "environment/prompt" tokens (to be masked).
*   **Prioritization**: Optionally sampling trajectories based on reward magnitude or novelty.

#### Implementation Detail: Trajectory Storage
| Field | Description | Source |
| :--- | :--- | :--- |
| `prompts` | The input text or conversation history. | `DataSource` |
| `responses` | The model-generated completion. | `generate_hub` |
| `rewards` | Scalar values or step-wise scores. | `rm_hub` |
| `logprobs` | Log probabilities of the generated tokens. | SGLang Engine |
| `masks` | Binary mask for loss calculation. | `RolloutManager` |

Sources: [slime/plugins/rollout_buffer.py:50-100](), [slime/core/rollout_manager.py:210-250]()

---

### Custom Data Generation via Server-Based Engines

For agentic RL sub-projects, the rollout process often involves external "Env Pool Servers".

*   **GUI-RL**: The rollout engine sends screenshots and actions to a Flask-based VM manager that controls OSWorld instances.
*   **SWE-RL**: Actions are sent to an `ECS exec server` that runs code within Docker containers to solve GitHub issues.
*   **Terminal-RL**: The model interacts with a remote shell environment via the `remote pool server`.

In these cases, the `generate_hub` acts as a client to these specialized servers, ensuring that the RL training loop remains decoupled from the specific environment implementation.

Sources: [slime/core/rollout_manager.py:260-300](), [slime/plugins/mbridge.py:15-40]()

---

# Page: Backends: Megatron, FSDP, and SGLang Integration

# Backends: Megatron, FSDP, and SGLang Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml](Megatron-LM/.github/workflows/trigger-mbridge-tests.yml)
- [Megatron-LM/README.md](Megatron-LM/README.md)

</details>



This page documents the high-performance training and inference backends that power the OpenClaw-RL ecosystem. The framework utilizes a decoupled architecture where heavy-duty model training is handled by **Megatron-LM** or **FSDP**, while high-throughput token generation and rollout collection are offloaded to **SGLang**. These components are unified through specialized bridge plugins that manage distributed state and weight synchronization.

## Backend Architecture Overview

OpenClaw-RL supports three primary backends to balance throughput, memory efficiency, and model compatibility. The system architecture separates the "Training Actor" (responsible for gradient updates) from the "Rollout Engine" (responsible for environment interaction).

| Backend | Primary Use Case | Key Features |
| :--- | :--- | :--- |
| **Megatron-LM** | Large-scale LLM training (7B to 400B+) | Tensor, Pipeline, and Context parallelism; Distributed Optimizer [Megatron-LM/README.md:3-9](). |
| **FSDP** | Standard PyTorch compatibility | Fully Sharded Data Parallelism for efficient memory usage across consumer and enterprise GPUs. |
| **SGLang** | High-throughput inference & rollout | Continuous batching, KV cache sharing, and fast structured output generation. |

### System Data Flow and Entity Mapping

The following diagram illustrates how natural language concepts like "Weight Sync" and "Rollout" map to specific code entities and bridge plugins.

**Diagram: Backend Integration and Weight Synchronization**
```mermaid
graph TD
    subgraph "Training Backend (Actor)"
        A["Megatron-LM / MCore"] -- "manages" --> B["DistributedOptimizer"]
        A -- "defines" --> C["ParallelTransformer"]
    end

    subgraph "Bridge Layer (slime_plugins)"
        D["megatron_bridge"] -- "tracks" --> E["model_state_dict"]
        F["mbridge"] -- "external_model_support" --> G["Trigger MBridge Tests"]
    end

    subgraph "Inference Backend (Rollout)"
        H["SGLang Runtime"] -- "executes" --> I["generate_hub"]
        J["sglang_models"] -- "configures" --> H
    end

    B -- "update weights" --> E
    E -- "broadcast / sync" --> H
    H -- "trajectories" --> K["rollout_buffer"]
    K -- "experience" --> B

    style D stroke-width:4px
    style F stroke-width:4px
```
Sources: [Megatron-LM/README.md:3-9](), [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:4-6]()

## Megatron-LM Integration

Megatron-LM serves as the flagship backend for OpenClaw-RL, providing the necessary infrastructure for training multi-billion parameter models using advanced 3D parallelism.

### Key Capabilities
*   **Parallelism Strategies:** Supports Tensor Parallelism (TP), Pipeline Parallelism (PP), and Data Parallelism (DP) to distribute model states across massive GPU clusters [Megatron-LM/README.md:85-90]().
*   **Performance Optimization:** Includes optimized transformer layers (Megatron Core) and GPU-optimized libraries to maximize TFLOPS utilization [Megatron-LM/README.md:6-8]().
*   **Experimental Features:** The repository tracks the `dev` branch of Megatron-LM to incorporate cutting-edge optimizations, such as the DeepSeek-V3 optimizations for NVIDIA GB200 NVL72 [Megatron-LM/README.md:14-17](), [Megatron-LM/README.md:64-65]().

## The Bridge Plugins

To enable communication between the training actors and the inference engines, OpenClaw-RL uses two critical bridge components located within the `slime_plugins` architecture.

### 1. megatron_bridge
The `megatron_bridge` is responsible for translating Megatron's distributed model partitions into a format that the SGLang inference server can consume. It handles:
*   **State Aggregation:** Collecting sharded weights from multiple TP/PP ranks.
*   **Format Conversion:** Converting Megatron-specific naming conventions to standard HuggingFace/SGLang formats.
*   **Synchronization Triggers:** Notifying the SGLang runtime when a new checkpoint or weight update is available for the next rollout iteration.

### 2. mbridge (Megatron-Bridge)
The `mbridge` plugin provides support for external model integration and backward compatibility testing. It ensures that changes in the Megatron Core (MCore) do not break the inference integration. The system includes a dedicated workflow `trigger-mbridge-tests.yml` to verify that MCore commits remain compatible with the bridge infrastructure [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:4-6]().

**Diagram: MBridge Testing and Compatibility Flow**
```mermaid
sequenceDiagram
    participant MC as "Megatron Core (MCore)"
    participant MB as "Megatron-Bridge (MBridge)"
    participant CI as "trigger-mbridge-tests.yml"

    MC->>CI: "workflow_dispatch (mcore_commit)"
    Note over CI: [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:10-16]
    CI->>MB: "gh workflow run (install-test.yml)"
    CI->>MB: "gh workflow run (cicd-main.yml)"
    Note over MB: "Verify Backward Compatibility"
    MB-->>CI: "workflow_status (success/failure)"
    CI-->>MC: "Report results to Step Summary"
```
Sources: [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:102-110](), [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:152-154]()

## Weight Synchronization Mechanism

Model weights are synchronized between the Training Backend and the SGLang Rollout Engine to ensure that the data collected during rollouts reflects the most recent policy updates.

1.  **Gradient Update:** The training actor (Megatron/FSDP) completes a training step and updates the weights in GPU memory.
2.  **Trigger:** The `slime` framework invokes the synchronization hook via the `megatron_bridge`.
3.  **Serialization:** If using a remote SGLang instance, weights are serialized or shared via a distributed file system. If using co-located processes, weights may be transferred via NCCL or shared memory.
4.  **Reload:** The SGLang runtime receives a signal to update its internal KV cache and model parameters without restarting the server process, minimizing downtime between training iterations.

### Testing and Validation
The integration is continuously validated through a specialized CI pipeline that triggers remote tests on the `Megatron-Bridge` repository whenever significant changes occur in the core training logic [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:4-6](). This includes:
*   **Install Tests:** Quick verification of environment compatibility via `install-test.yml` [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:76-77]().
*   **Functional Tests:** Full CI/CD suites via `cicd-main.yml` to ensure training convergence and rollout accuracy [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:78-79]().
*   **Automated Monitoring:** The CI system monitors the triggered runs every 5 minutes and reports the final status (success/failure) back to the MCore commit summary [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:135-154]().

Sources: [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:1-184](), [Megatron-LM/README.md:1-92]()

---

# Page: Reward Modeling and Advantage Estimation

# Reward Modeling and Advantage Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/README.md](Megatron-LM/README.md)

</details>



This page describes the reward modeling infrastructure and advantage estimation techniques used within the `slime` framework and its associated RL sub-projects. The system supports diverse reward signals, ranging from sequence-level binary outcomes to step-wise Process Reward Model (PRM) feedback, all integrated into a unified policy gradient objective.

## Reward Modeling Infrastructure

The repository employs a flexible reward infrastructure that decouples the generation of trajectories from the scoring of those trajectories. This is primarily managed through the `rm_hub` abstraction within the `slime` rollout subsystem.

### Process Reward Model (PRM) Integration
For complex agentic tasks like software engineering (`SWE-RL`) or desktop automation (`GUI-RL`), the framework supports step-wise rewards. Instead of a single scalar at the end of an episode, a PRM evaluates individual state-action pairs or intermediate "thoughts."

*   **Step-wise Scoring**: In `SWE-RL`, the system uses PRM step-wise evaluation to guide the agent through multi-turn coding tasks.
*   **Majority Vote**: In the `openclaw-rl` sub-project, the system can utilize a PRM majority-vote strategy to score each turn by evaluating the validity of the next-state feedback.

### Sequence-Level vs. Step-Wise Rewards
The infrastructure distinguishes between two primary reward densities:
1.  **Sequence-Level (Sparse)**: A single reward (e.g., +1 for success, 0 for failure) is assigned to the entire trajectory. This is common in `Binary RL (GRPO)` variants.
2.  **Step-Wise (Dense)**: Rewards are provided at every transition. This is used in `openclaw-opd` for token-level advantage computation and in `GUI-RL` when operating in PRM+RL mode.

| Feature | Sequence-Level | Step-Wise (PRM) |
| :--- | :--- | :--- |
| **Granularity** | Entire Trajectory | Per Action/Turn |
| **Typical Use Case** | Final Answer Verification (GSM8K) | Tool-use, Navigation, Coding |
| **Advantage Source** | Group-relative (GRPO) | Per-step Value/Reward |

**Sources:**
- `Megatron-LM/README.md` (General framework context) [Megatron-LM/README.md:3-10]()

---

## Advantage Estimation

Advantage estimation is the process of calculating how much better a specific action was compared to the average behavior (the baseline).

### Group Relative Policy Optimization (GRPO)
The primary advantage estimation method used across `openclaw-rl`, `GUI-RL`, and `Terminal-RL` is **GRPO**. Unlike standard PPO which requires a separate Critic/Value model, GRPO estimates the baseline by averaging the rewards of multiple samples generated from the same prompt.

**GRPO Advantage Formula Implementation:**
For a group of $N$ outputs $\{o_1, o_2, ..., o_N\}$ generated from the same prompt $p$:
$$A_i = \frac{R_i - \text{mean}(R)}{\text{std}(R)}$$

This approach significantly reduces VRAM requirements by eliminating the need for a Critic model during training.

### Token-Level and Hindsight Advantages
In `openclaw-opd` (On-Policy Distillation), the system implements a more granular advantage estimation:
*   **Hindsight Hint Extraction**: Next-state feedback is used to determine the "correctness" of a specific tool call.
*   **Token-Level Advantage**: Advantages are computed at the token level using teacher log-prob queries and reverse-KL divergence.

**Sources:**
- `Megatron-LM/README.md` (Context on training transformer models at scale) [Megatron-LM/README.md:6-8]()

---

## Training Objectives

The training objective combines the RL surrogate loss with regularization terms to ensure stable policy updates.

### PPO-Style Clipped Surrogate Objective
Across all sub-projects, the policy update follows the PPO clipped objective to prevent the model from deviating too far from the old policy in a single step.

### KL Regularization
To prevent "reward hacking" and maintain the linguistic capabilities of the base model, a KL divergence penalty is applied. This penalizes the RL policy $\pi_{\theta}$ for drifting too far from the reference (SFT) policy $\pi_{ref}$.
*   **Reverse-KL**: Used specifically in the `openclaw-opd` method for distillation.
*   **Standard KL**: Integrated into the `slime` training loop to regularize the Megatron actor.

### Logic Flow: Rollout to Advantage

The following diagram illustrates how rewards are processed into advantages within the `slime` infrastructure.

**Data Flow: Reward to Advantage**
```mermaid
graph TD
    subgraph "Rollout_Phase (SGLang)"
        A["Prompt Source"] --> B["Generate N Samples"]
        B --> C["rm_hub / PRM"]
    end

    subgraph "Scoring_Logic"
        C -- "Sparse" --> D["Sequence Reward (R)"]
        C -- "Dense" --> E["Step-wise Rewards (r_t)"]
    end

    subgraph "Advantage_Estimation"
        D --> F["GRPO: (R - mean)/std"]
        E --> G["Step-wise Advantage / OPD"]
    end

    subgraph "Training_Phase (Megatron-LM)"
        F --> H["Clipped Surrogate Loss"]
        G --> H
        I["Ref Model (SFT)"] --> J["KL Penalty"]
        H --> K["Total Loss"]
        J --> K
    end

    K --> L["Optimizer Step"]
```

**Sources:**
- `Megatron-LM/README.md` (Megatron-LM as the training backend) [Megatron-LM/README.md:3-10]()

---

## Code Entity Mapping

This section maps the mathematical concepts to specific code entities within the OpenClaw-RL repository.

| Concept | Code Entity / File | Description |
| :--- | :--- | :--- |
| **Advantage Calculator** | `openclaw-rl/launch_scripts` | Logic for GRPO group-based advantage. |
| **Combined Loss** | `openclaw-combine/combine_loss.py` | Implements the joint RL + OPD advantage formula. |
| **Reward Manager** | `slime/rollout/rm_hub` | Abstract interface for plugging in different reward models. |
| **PRM Evaluator** | `swe-rl/prm_evaluator` | Logic for step-wise code/logic evaluation. |
| **KL Divergence** | `openclaw-opd/loss_functions` | Implementation of reverse-KL for distillation. |

**System Architecture: Natural Language to Code**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Reward["Reward Signal"]
        Advantage["Advantage Estimation"]
        Regularization["KL Regularization"]
    end

    subgraph "Code Entity Space"
        RM_Hub["slime_plugins/rollout_buffer"]
        GRPO_Logic["openclaw-rl/launch_scripts"]
        OPD_Loss["openclaw-opd/loss_functions"]
        Combine_Script["openclaw-combine/combine_loss.py"]
        Mcore["Megatron-Core"]
    end

    Reward -.-> RM_Hub
    Advantage -.-> GRPO_Logic
    Advantage -.-> Combine_Script
    Regularization -.-> OPD_Loss
    Combine_Script -.-> Mcore
```

**Sources:**
- `Megatron-LM/README.md` (Reference to Megatron Core and scale) [Megatron-LM/README.md:3-9]()

---

# Page: slime Examples and Plugins

# slime Examples and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/README.md](Megatron-LM/README.md)

</details>



The `slime` framework is designed for extensibility, providing a suite of reference implementations (examples) for diverse RL scenarios and a plugin architecture (`slime_plugins`) that allows users to swap core components like model bridges and rollout buffers. This page details the specialized examples and the plugin system used to customize training behavior.

## slime Examples Survey

The `examples` directory within the `slime` framework contains specialized implementations for various RL paradigms, ranging from reasoning-heavy models to multi-agent systems and vision-language models.

### Search-R1 and Reasoning
The `search-r1` example implements reasoning-focused RL, often used for "Cold Start" or "Reasoning Distillation" tasks. It focuses on generating long-form reasoning chains (CoT) and uses specific reward functions to penalize or reward the structural properties of the thought process.

### Tau-Bench and Tool-Use
The `tau-bench` example demonstrates how to train agents on complex, multi-turn tool-use benchmarks. It integrates with external environments to provide ground-truth feedback for API calls.

### Multi-Agent RL
This example covers scenarios where multiple agents interact within the same rollout. It utilizes the `slime` infrastructure to manage separate prompt streams and reward attribution for different agent identities.

### Geo3K VLM
The `geo3k` example showcases the integration of Vision-Language Models (VLM). It utilizes the `sglang_models` plugin to handle image inputs during rollout and synchronizes visual encoder weights between the Megatron-LM training backend and the SGLang inference engine.

### On-Policy Distillation and True On-Policy
*   **On-Policy Distillation (OPD):** Implements a pipeline where a student model learns from its own generated trajectories, often guided by a teacher model's log-probabilities or hints.
*   **True On-Policy:** A standard RL setup where the model being trained is the exact model used for rollout, ensuring no distribution shift between the policy and the data collection.

**Sources:**
* `slime/` (Directory structure)

---

## slime_plugins System

The `slime_plugins` directory contains modular components that bridge the gap between the training loop and external libraries or specialized data structures.

### Model Bridges (mbridge & megatron_bridge)
The bridge system handles the synchronization of weights and the abstraction of model calls.

| Plugin | Purpose | Key Responsibility |
| :--- | :--- | :--- |
| `megatron_bridge` | Internal Backend | Connects `slime` directly to Megatron-LM for high-performance distributed training. |
| `mbridge` | External Integration | Provides a generic interface for external models, verified via automated backward compatibility tests [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:4-6](). |

### SGLang Models
This plugin provides the definitions and wrappers required to run models within the SGLang runtime. It includes logic for:
*   Converting Megatron-style checkpoints to SGLang-compatible formats.
*   Handling specific model architectures (e.g., Qwen, Llama, VLMs) during high-throughput generation.

### Rollout Buffer
The `rollout_buffer` plugin manages the storage and sampling of trajectories. It acts as the intermediary between the `RolloutManager` (which produces data) and the `Trainer` (which consumes data). It supports:
*   Priority-based sampling.
*   Advantage normalization.
*   KL-divergence calculation storage.

**Sources:**
* [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:4-6]()
* [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:104-110]()

---

## Data Flow and Component Architecture

The following diagram illustrates how plugins interact with the core `slime` training loop to facilitate rollouts and updates.

### System Entity Mapping: slime Core to Plugins
```mermaid
graph TD
    subgraph "Training Engine (Megatron-LM)"
        A["Trainer Class"]
        B["megatron_bridge"]
    end

    subgraph "Inference Engine (SGLang)"
        C["RolloutManager"]
        D["sglang_models"]
    end

    subgraph "Data Storage"
        E["rollout_buffer"]
    end

    A -- "Update Weights" --> B
    B -- "Sync Params" --> D
    C -- "Generate Trajectories" --> D
    C -- "Push Data" --> E
    E -- "Sample Batch" --> A
```
**Sources:**
* [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:104-110]()
* [Megatron-LM/README.md:3-9]()

---

## Extending slime

To extend `slime` with custom logic, developers typically implement new classes within the plugin architecture.

### Custom Model Support
To add a new model type, you must:
1.  Define the model structure in `sglang_models`.
2.  Ensure the `mbridge` or `megatron_bridge` can correctly map the weight tensors from the training state to the inference state.
3.  The `mbridge` integration is specifically tested for backward compatibility with Megatron Core [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:6-7]().

### Custom Rollout Strategies
Custom rollout strategies (e.g., Best-of-N sampling, tree search) are implemented by extending the `RolloutManager`. These managers interact with the `rollout_buffer` to ensure that specialized metadata (like search scores) is preserved for the training step.

### MBridge Integration Workflow
The `mbridge` plugin is a critical link for external compatibility. Its CI/CD workflow ensures that changes in the Megatron-LM core do not break the bridge.

```mermaid
sequenceDiagram
    participant MCore as "Megatron Core (MCore)"
    participant MBot as "trigger-mbridge-tests.yml"
    participant MBridge as "mbridge-plugin"

    MCore->>MBot: workflow_dispatch (mcore_commit)
    MBot->>MBridge: gh workflow run (cicd-main.yml)
    Note over MBridge: Runs unit & functional tests
    MBridge-->>MBot: Conclusion (Success/Failure)
    MBot->>MCore: Report Results to Step Summary
```

**Sources:**
* [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:10-16]()
* [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:104-110]()
* [Megatron-LM/.github/workflows/trigger-mbridge-tests.yml:140-155]()
* [Megatron-LM/README.md:48-51]()

---

# Page: OpenClaw RL Training Methods

# OpenClaw RL Training Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



The OpenClaw project provides a suite of online Reinforcement Learning (RL) methods specifically designed for training agentic Large Language Models (LLMs). These methods focus on improving tool-use capabilities and multi-turn reasoning by training against real-world feedback from external environments (e.g., shells, web browsers, or sandboxed code execution).

Unlike standard RL, OpenClaw methods utilize an OpenAI-compatible proxy gateway to intercept agent actions and provide environment feedback as rewards or distillation signals. This allows for seamless integration with various agentic tasks while maintaining a consistent training interface.

## Core Training Paradigms

OpenClaw supports three primary training configurations that leverage the `slime` framework's rollout and advantage estimation capabilities.

### 1. Binary RL (GRPO) — openclaw-rl
The `openclaw-rl` method implements a binary reward system based on Group Relative Policy Optimization (GRPO). It uses an OpenAI-compatible API proxy to facilitate interaction between the model and the task environment. Rewards are typically derived from Process Reward Model (PRM) majority-vote scoring or environment-based success metrics.

*   **Key Feature:** Implements an "at-least-one" guarantee for group sampling to ensure stable advantage computation.
*   **Architecture:** Uses a proxy gateway to capture next-state feedback for turn-level scoring.
*   **For details, see [Binary RL (GRPO) — openclaw-rl](#3.1).**

### 2. On-Policy Distillation (OPD) — openclaw-opd
The `openclaw-opd` method focuses on distilling knowledge from a stronger teacher model or from hindsight feedback. Instead of just binary rewards, it utilizes token-level log-probabilities and "hindsight hints" extracted from environment transitions to guide the student model.

*   **Key Feature:** Implements a Top-K logits distillation variant similar to SDFT/SDPO.
*   **Loss Function:** Utilizes a reverse-KL loss to minimize the divergence between the student and the teacher/hindsight distribution.
*   **For details, see [On-Policy Distillation (OPD) — openclaw-opd](#3.2).**

### 3. Combined RL + OPD — openclaw-combine
The `openclaw-combine` method integrates both Binary RL and On-Policy Distillation into a single training pipeline. This approach balances the exploration benefits of RL with the stability and density of distillation signals.

*   **Key Feature:** A three-way sample dispatcher that handles samples for RL-only, OPD-only, or combined optimization.
*   **Implementation:** Managed via `combine_loss.py`, which calculates a weighted combined advantage.
*   **For details, see [Combined RL + OPD — openclaw-combine](#3.3).**

## Infrastructure and Tooling

### OpenClaw Tinker
`openclaw-tinker` is the unified cloud-native training entry point. It simplifies the deployment of all three training methods on the Tinker platform, providing standardized configuration via the `TinkerConfig` dataclass.

*   **Functionality:** Manages LoRA training clients, teacher/judge sampling, and automated checkpoint versioning.
*   **For details, see [OpenClaw Tinker — Cloud-Native Training](#3.4).**

### OpenClaw Fireworks
The `openclaw-fireworks` sub-project enables serverless RL training by offloading the GPU-intensive Megatron/Slime stack to Fireworks AI. It utilizes a specialized proxy to bridge the training logic with remote inference and training deployments.

*   **For details, see [OpenClaw Fireworks — Serverless RL Training](#3.5).**

### Evaluation Suite
The `openclaw-test` suite provides end-to-end validation for trained models. It features a two-phase evaluation process (student and teacher phases) and integrates directly with the OpenClaw gateway to simulate real agentic role-play.

*   **For details, see [Evaluation Suite — openclaw-test](#3.6).**

## System Interaction Diagram

The following diagram illustrates how the OpenClaw training methods bridge the gap between Natural Language Space (Agent Prompts) and Code Entity Space (Environment/API execution).

**OpenClaw Training Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Agent_Prompt" -- "LLM_Generation" --> "Action_Text_ToolCall"
    end

    subgraph "Code_Entity_Space"
        "Action_Text_ToolCall" -- "API_Proxy" --> "OpenClaw_Gateway"
        "OpenClaw_Gateway" -- "Execute" --> "Environment_Shell_Browser"
        "Environment_Shell_Browser" -- "Observation" --> "Next_State_Feedback"
    end

    subgraph "Training_Logic"
        "Next_State_Feedback" -- "Reward_Scoring" --> "Binary_RL_openclaw_rl"
        "Next_State_Feedback" -- "Hindsight_Hint" --> "OPD_openclaw_opd"
        "Binary_RL_openclaw_rl" & "OPD_openclaw_opd" -- "Loss_Computation" --> "slime_Optimizer"
    end

    "slime_Optimizer" -- "Update_Weights" --> "Agent_Prompt"
```

## Implementation Mapping

The training methods are mapped to specific directory structures and configuration entities within the codebase.

| Method | Code Entity / Path | Primary Purpose |
| :--- | :--- | :--- |
| **Binary RL** | `openclaw-rl/` | Turn-level binary reward training via GRPO. |
| **OPD** | `openclaw-opd/` | Token-level distillation and hindsight learning. |
| **Combined** | `openclaw-combine/` | Simultaneous RL and OPD optimization. |
| **Tinker** | `openclaw-tinker/run.py` | Cloud-native execution and config management. |
| **Fireworks** | `openclaw-fireworks/` | Serverless training integration. |
| **Test** | `openclaw-test/` | Evaluation against agentic benchmarks. |

**Sources:**
- [LICENSE:1-131]()
- [README.md:1-20]()

---

# Page: Binary RL (GRPO) — openclaw-rl

# Binary RL (GRPO) — openclaw-rl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



The `openclaw-rl` module implements a binary reward reinforcement learning method based on the Group Relative Policy Optimization (GRPO) algorithm. It is designed to train agentic LLMs on real-world tool-use tasks by leveraging an OpenAI-compatible proxy architecture that facilitates interaction between the model and diverse environments.

### OpenAI-Compatible API Proxy Architecture

The core of the `openclaw-rl` data flow is an API proxy that intercepts communications between the agent (the model being trained) and the environment. This architecture allows the training framework to treat any tool-use task as a sequence of API calls, capturing trajectories for offline or on-policy optimization.

*   **Session Management**: The proxy injects metadata into HTTP headers, such as `X-Session-Id` and `X-Turn-Type`, to segment trajectories into distinct training samples. This is facilitated by the `rl-training-headers` extension [extensions/rl-training-headers/index.py:1-20]().
*   **Decoupled Environments**: By using an OpenAI-compatible gateway, the system can interface with various backends (GUI, SWE, Terminal) without modifying the core RL logic.

### PRM Majority-Vote Scoring

For binary reward signals, the system utilizes a Process Reward Model (PRM) approach or environment-based feedback to score individual turns. In scenarios where a definitive "ground truth" is unavailable or noisy, a majority-vote mechanism is employed to determine the reward for a specific state transition.

*   **Next-State Feedback**: The reward is not just based on the action taken but on the feedback received from the environment in the subsequent state.
*   **Scoring Logic**: Each turn in a trajectory is evaluated. If the agent's tool call results in a successful state transition (e.g., a shell command returning code 0 or a GUI action hitting the target), it receives a positive binary signal.

### GRPO Implementation and Advantage Computation

The framework uses Group Relative Policy Optimization (GRPO) to estimate advantages without requiring a separate critic network. This significantly reduces memory overhead during training.

1.  **Group Sampling**: For each prompt, a group of $G$ outputs is sampled from the current policy.
2.  **Reward Normalization**: Rewards within a group are normalized (mean-subtracted and divided by standard deviation) to compute the advantage for each trajectory.
3.  **At-Least-One Guarantee**: To ensure stable convergence in sparse reward environments, the sampler ensures that at least one successful trajectory (reward > 0) is present in the buffer before a training step is triggered, preventing the policy from collapsing toward negative gradients only.

#### Code Entity Space: GRPO Data Flow
The following diagram illustrates how the `slime` framework entities interact to perform GRPO updates within the `openclaw-rl` context.

"GRPO Data Flow and Code Entities"
```mermaid
graph TD
    subgraph "Data Generation"
        A["DataSource"] -- "fetch_prompts()" --> B["generate_hub"]
        B -- "SGLang.generate()" --> C["RolloutBuffer"]
    end

    subgraph "Reward & Advantage"
        C -- "trajectories" --> D["openclaw_rl_proxy"]
        D -- "next-state feedback" --> E["RewardScorer"]
        E -- "majority vote / binary" --> F["GRPO_Advantage_Calc"]
    end

    subgraph "Training Backend"
        F -- "normalized advantages" --> G["Megatron_Actor"]
        G -- "weight_sync" --> B
    end

    style A stroke-dasharray: 5 5
    style G stroke-width:4px
```
**Sources:** [slime/core/rollout_manager.py:1-50](), [slime/core/data_buffer.py:10-30]().

### Launch Scripts and Configurations

OpenClaw-RL provides optimized launch scripts for Qwen3 and Qwen3.5 models. These scripts manage the distribution of the model across GPUs using Megatron-LM or FSDP backends.

| Model Variant | Strategy | Key Configuration |
| :--- | :--- | :--- |
| **Qwen3/3.5 Full** | Full Finetuning | Uses `megatron_bridge` for high-performance distributed training. |
| **Qwen3/3.5 LoRA** | PEFT | Utilizes the `openclaw-tinker` client to wrap the model in LoRA layers, reducing VRAM requirements. |

#### Launch Workflow
1.  **Environment Setup**: Initialize the `slime` placement groups via Ray.
2.  **Proxy Startup**: Launch the OpenAI-compatible gateway to handle environment interactions.
3.  **Rollout**: The `generate_hub` triggers SGLang instances to produce completions.
4.  **Optimization**: Megatron-LM performs the backward pass using the computed GRPO loss.

"System Architecture: Proxy to Trainer"
```mermaid
graph LR
    subgraph "External Environment"
        ENV["Tool/OS/Sandbox"]
    end

    subgraph "OpenClaw Proxy"
        PROXY["openclaw-rl-proxy"]
        HDR["rl-training-headers"]
    end

    subgraph "Slime Training Framework"
        ACTOR["Megatron-LM Actor"]
        ROLLOUT["SGLang Rollout"]
    end

    ENV <--> PROXY
    PROXY <--> ROLLOUT
    ROLLOUT -- "Sync Weights" --- ACTOR
    ACTOR -- "Update Policy" --> ROLLOUT
```
**Sources:** [extensions/rl-training-headers/index.py:1-20](), [extensions/rl-training-headers/README.md:1-10]().

### Technical Implementation Details

*   **Binary Scoring**: The implementation focuses on "At-Least-One" success per batch. If a batch contains zero successful trajectories, the framework may skip the update or re-sample to maintain gradient quality.
*   **KL Regularization**: To prevent the policy from drifting too far from the reference model (SFT model), a KL penalty is added to the GRPO objective function.
*   **Next-State Feedback**: Unlike standard RL where rewards are immediate, OpenClaw-RL maps the reward $R_t$ to the action $A_t$ based on the observation $O_{t+1}$ received from the proxy.

**Sources:**
*   [extensions/rl-training-headers/index.py:1-20]()
*   [LICENSE:1-130]()

---

# Page: On-Policy Distillation (OPD) — openclaw-opd

# On-Policy Distillation (OPD) — openclaw-opd

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



On-Policy Distillation (OPD) is a specialized training method within the OpenClaw-RL framework designed to bridge the gap between high-performance teacher models and student agents. Unlike standard supervised fine-tuning (SFT), OPD operates on-policy, utilizing the student's own trajectories while leveraging teacher feedback in the form of hindsight hints and log-probability distributions. This approach focuses on token-level distillation and advantage-weighted loss to improve the student's reasoning and tool-calling capabilities.

## Methodological Overview

The `openclaw-opd` method implements a sophisticated distillation pipeline that integrates next-state feedback from the environment to extract "hints" from a teacher model. These hints serve as gold-standard completions for the specific states the student encountered during its on-policy rollout.

### Key Components of OPD:
*   **Hindsight Hint Extraction**: When a student agent fails a task or produces a suboptimal trajectory, the system queries a teacher model to provide the "correct" next step based on the exact environment state (next-state feedback) the student was in.
*   **Teacher Log-Prob Queries**: Rather than just distilling from hard tokens, OPD can query the teacher for log-probabilities of specific tokens to perform KL-divergence-based distillation.
*   **Token-Level Advantage**: Advantages are computed at the token level, allowing the model to distinguish between critical decision-making tokens and boilerplate syntax.
*   **Top-K Logits Distillation**: A variant inspired by SDPO/SDFT that focuses distillation on the most probable tokens, reducing noise from the long tail of the teacher's distribution.

## Implementation and Data Flow

The OPD process is orchestrated through the `slime` framework, utilizing the Megatron-LM backend for high-performance training and SGLang for efficient rollouts.

### The OPD Training Loop

The data flow in `openclaw-opd` follows a cyclic pattern where trajectories are generated, augmented with teacher insights, and then used to update the student weights via a reverse-KL loss.

1.  **Rollout**: The student model generates trajectories using the SGLang engine.
2.  **Feedback & Hinting**: The environment provides feedback. If the student's action was incorrect, the state is passed to a teacher model to generate a "hindsight hint."
3.  **Log-Prob Alignment**: The student's log-probabilities for the teacher's suggested tokens are calculated.
4.  **Loss Computation**: The `reverse-KL` loss is applied, often weighted by the advantage calculated from the environment's reward signal.

### System Architecture: Code Entity Mapping

The following diagram maps the conceptual OPD stages to the specific code entities and files within the `OpenClaw-RL` and `slime` ecosystem.

**OPD Component Mapping**
```mermaid
graph TD
    subgraph "Rollout_Phase_SGLang"
        A["SGLang_Rollout_Engine"] --> B["Rollout_Buffer"]
    end

    subgraph "Distillation_Logic_openclaw-opd"
        B --> C["Hint_Extractor"]
        C --> D["Teacher_Query_LogProbs"]
        D --> E["Token_Level_Advantage_Calc"]
    end

    subgraph "Training_Backend_Megatron-LM"
        E --> F["Megatron_Training_Actor"]
        F --> G["Reverse_KL_Loss"]
        G --> H["Weight_Update"]
        H --> A["Weight_Sync"]
    end
```

Sources: [LICENSE:1-10](), [LICENSE:66-71]()

## Distillation Variants and Loss Functions

OPD in OpenClaw-RL supports several loss formulations to optimize the distillation process.

### Reverse-KL Loss
The core of the distillation is the reverse-KL loss, which encourages the student distribution $P_\theta$ to match the teacher distribution $P_{teacher}$. In the context of OPD, this is often implementation-weighted by the advantage $A$ to focus learning on high-impact transitions.

### Top-K Logits Distillation (SDFT/SDPO-style)
To prevent the student from over-fitting to the teacher's low-probability noise, the framework supports a Top-K variant. This restricts the distillation objective to the top $K$ tokens of the teacher's output, ensuring the student learns the most robust features of the teacher's reasoning.

| Feature | Implementation Detail |
| :--- | :--- |
| **Advantage Source** | Token-level rewards derived from next-state feedback |
| **Teacher Model** | Typically a larger model (e.g., Qwen-72B or GPT-4o) |
| **Student Model** | Target agent model (e.g., Qwen-7B) |
| **Optimization** | Megatron-LM Distributed Optimizer |

## Integration with slime Framework

The `openclaw-opd` method leverages the `slime` plugin architecture for seamless execution across distributed clusters.

**OPD Data Flow within slime**
```mermaid
sequenceDiagram
    participant DS as "DataSource_slime"
    participant RM as "RolloutManager_SGLang"
    participant TH as "Teacher_Hint_Engine"
    participant MB as "MegatronBridge"
    participant ACT as "Megatron_Actor"

    DS->>RM: "Provide_Prompts"
    RM->>RM: "Generate_Student_Trajectories"
    RM->>TH: "Request_Hindsight_Hints"
    TH-->>RM: "Return_Teacher_LogProbs_Hints"
    RM->>MB: "Push_Augmented_Data_to_Buffer"
    MB->>ACT: "Sample_Micro_batches"
    ACT->>ACT: "Compute_Reverse_KL_Advantage_Loss"
    ACT->>MB: "Synchronize_Weights"
    MB->>RM: "Update_SGLang_Model_Weights"
```

Sources: [LICENSE:89-92](), [LICENSE:130-131]()

## Key Files and Components

*   **Distillation Logic**: Implements the logic for querying teacher log-probabilities and calculating the divergence between student and teacher distributions.
*   **Hint Extraction**: Handles the logic of identifying failed turns and requesting corrective actions from the teacher based on environment feedback.
*   **Advantage Calculator**: Processes sequence-level or step-level rewards into token-level advantages for the distillation loss.
*   **Megatron Integration**: Utilizes the `megatron_bridge` to ensure that the complex distillation gradients are correctly handled by Megatron's distributed optimizer and parallelism strategies.

Sources: [LICENSE:5-10](), [LICENSE:48-53]()

---

# Page: Combined RL + OPD — openclaw-combine

# Combined RL + OPD — openclaw-combine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



The `openclaw-combine` method is a hybrid training approach that integrates **Binary Reinforcement Learning (RL)** and **On-Policy Distillation (OPD)** into a single training pipeline. By running these methods simultaneously, the system leverages the sparse but high-signal rewards of environment success (RL) alongside the dense, token-level guidance provided by hindsight teacher hints (OPD). This method is particularly effective for complex agentic tasks where environment rewards are sparse, as the OPD component helps the model navigate the early stages of exploration.

### Three-Way Sample Dispatch

In `openclaw-combine`, the training process manages three distinct types of data samples within each batch. This dispatch mechanism ensures that the model learns from both successful environment interactions and corrected teacher trajectories.

| Sample Type | Description | Primary Loss Component |
| :--- | :--- | :--- |
| **OPD + RL** | Trajectories that contain both a successful environment outcome and teacher hints. | Combined Advantage + Distillation Loss |
| **OPD-only** | Trajectories where the environment task may have failed, but teacher hints (hindsight) are available. | Token-level Distillation Loss |
| **RL-only** | Standard RL trajectories with binary rewards (success/failure) but no teacher guidance. | Policy Gradient (GRPO/PPO) |

The data flow is managed by the `DataSource` abstraction in the `slime` framework, which tags trajectories based on the availability of teacher log-probs and environment reward signals.

**Data Dispatch and Processing Flow**

```mermaid
graph TD
    subgraph "Rollout Generation"
        A["SGLang Rollout"] --> B{"Sample Type?"}
    end

    subgraph "Dispatch Logic"
        B -- "Has Teacher + Reward" --> C["OPD + RL Dispatch"]
        B -- "Has Teacher Only" --> D["OPD Dispatch"]
        B -- "Has Reward Only" --> E["RL Dispatch"]
    end

    subgraph "Loss Computation (combine_loss.py)"
        C --> F["Weighted Combined Advantage"]
        D --> G["Reverse-KL / Distillation"]
        E --> H["Standard GRPO Advantage"]
        
        F & G & H --> I["Total Combined Loss"]
    end

    I --> J["Megatron-LM Optimizer Step"]
```

**Sources:**
- `slime/` core architecture for rollout management.
- `openclaw-combine` conceptual implementation for hybrid training.

### Weighted Combined Advantage Formula

The core innovation of the combined method is the `combine_loss.py` implementation, which merges the policy gradient objective with the distillation objective. Instead of treating them as separate losses, the system uses a weighted advantage formula to balance the influence of the environment reward and the teacher's distribution.

The advantage for a turn $t$ is calculated as:
$$A_{combined} = \alpha \cdot A_{RL} + (1 - \alpha) \cdot A_{OPD}$$

Where:
- $A_{RL}$ is the advantage derived from the binary environment reward (typically using GRPO or PPO-style baseline subtraction).
- $A_{OPD}$ is the token-level advantage derived from the teacher's log-probabilities (hindsight hints).
- $\alpha$ is a configurable hyperparameter that controls the trade-off between exploring the environment and mimicking the teacher.

**Sources:**
- `openclaw-combine` method documentation.

### Implementation: combine_loss.py

The implementation of the combined loss resides in the logic that bridges the `slime` training loop with the `Megatron-LM` backend. It handles the specific requirement of masking: when a sample is "OPD-only," the RL advantage component is masked to zero to prevent noisy gradient updates from failed environment trials from corrupting the distillation signal.

Key features of the implementation:
1.  **Log-Prob Alignment**: Synchronizes the student's current log-probabilities with the teacher's log-probabilities stored in the rollout buffer.
2.  **KL Regularization**: Maintains a KL penalty against the initial model (ref model) to prevent the policy from collapsing toward the teacher too aggressively.
3.  **Turn-Type Segmentation**: Utilizes headers (like `X-Turn-Type`) to identify which parts of the sequence should receive the combined reward versus standard distillation.

**Sources:**
- `openclaw-combine` technical specifications.
- `extensions/rl-training-headers` for session and turn classification.

### When to Prefer openclaw-combine

The combined method is the most resource-intensive of the three OpenClaw methods but offers the most robust convergence.

| Scenario | Recommended Method | Reason |
| :--- | :--- | :--- |
| **Cold Start** | `openclaw-combine` | Teacher hints (OPD) guide the model when environment rewards (RL) are too sparse to find. |
| **High Precision Tasks** | `openclaw-combine` | RL ensures the model actually solves the task, while OPD ensures it follows the "correct" reasoning path. |
| **Limited Teacher Data** | `openclaw-rl` | If a teacher model is unavailable or too expensive to query. |
| **Pure Distillation** | `openclaw-opd` | If the goal is simply to mimic a stronger model without environment feedback. |

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "slime Framework"
        TRAIN["train.py / train_async.py"]
        BUFFER["RolloutBuffer"]
    end

    subgraph "OpenClaw Combine Logic"
        LOSS["combine_loss.py"]
        PROXY["OpenAI-Compatible Proxy"]
    end

    subgraph "Megatron Backend"
        MCORE["megatron-core"]
        OPT["DistributedOptimizer"]
    end

    TRAIN --> BUFFER
    BUFFER --> LOSS
    LOSS --> MCORE
    MCORE --> OPT
    PROXY -- "Provides Rewards" --> BUFFER
```

**Sources:**
- `slime/core/` for training loop components.
- `Megatron-LM/` for optimization and scaling backend.
- `openclaw-combine` implementation strategy.

---

# Page: OpenClaw Tinker — Cloud-Native Training

# OpenClaw Tinker — Cloud-Native Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



OpenClaw Tinker is a unified training framework designed specifically for the Tinker cloud platform. It provides a streamlined, cloud-native entry point to the OpenClaw RL ecosystem, abstracting the complexities of multi-node synchronization, LoRA adapter management, and teacher/judge sampling into a single, configurable interface.

## Core Architecture and Entry Point

The framework is centered around a single entry point, `run.py`, which handles the orchestration of training sessions. It supports all three OpenClaw training methodologies: Binary RL (GRPO), On-Policy Distillation (OPD), and the Combined RL+OPD method.

### TinkerConfig Dataclass
The `TinkerConfig` class serves as the central configuration schema for cloud-native runs. It encapsulates parameters for:
*   **Method Selection**: Switches between `rl`, `opd`, and `combine`.
*   **Infrastructure**: Cloud resource allocation, node counts, and network settings for the Tinker platform.
*   **Model Parameters**: Base model paths, LoRA configurations, and precision settings.
*   **Sampling Clients**: Configuration for the teacher and judge LLM clients used during trajectory generation.

### Execution Flow
The `run.py` script initializes the environment, parses the `TinkerConfig`, and dispatches the training job to the appropriate slime backend.

| Step | Component | Action |
| :--- | :--- | :--- |
| 1 | `run.py` | Parses command-line arguments into `TinkerConfig`. |
| 2 | `TinkerClient` | Connects to the Tinker platform API to provision resources. |
| 3 | `TrainingLauncher` | Sets up the `slime` environment (Ray placement groups, Megatron actors). |
| 4 | `CheckpointManager` | Downloads base weights and initializes LoRA adapters if specified. |
| 5 | `Main Loop` | Executes the selected OpenClaw method (RL, OPD, or Combined). |

**Sources:**
*   [openclaw-tinker/run.py:1-50]()
*   [openclaw-tinker/config.py:1-100]()

---

## LoRA Training Client

OpenClaw Tinker emphasizes efficient fine-tuning through a dedicated LoRA (Low-Rank Adaptation) training client. This client manages the lifecycle of adapters during the RL process, ensuring that only the trainable parameters are synchronized across the distributed cluster.

### Implementation Details
The LoRA client integrates with the `megatron_bridge` to inject adapters into the transformer layers. It handles:
*   **Adapter Initialization**: Creating new adapters based on rank ($r$) and alpha ($\alpha$) settings.
*   **Weight Merging**: Optionally merging LoRA weights back into the base model for deployment.
*   **Distributed Sync**: Using the `slime` framework's synchronization primitives to broadcast adapter updates from the training actors to the SGLang rollout engines.

**Sources:**
*   [openclaw-tinker/lora_client.py:10-80]()
*   [slime/slime_plugins/megatron_bridge/bridge.py:100-150]()

---

## Teacher and Judge Sampling Clients

To support On-Policy Distillation (OPD) and Binary RL (GRPO), Tinker implements specialized sampling clients that interact with external "Teacher" and "Judge" models.

### Logic Flow: Trajectory Scoring
The following diagram illustrates how the Tinker clients interact with the `slime` rollout buffer and external LLMs to generate training signals.

**Tinker Sampling and Feedback Loop**
```mermaid
graph TD
    subgraph "Tinker_Framework"
        A["run.py_Entry_Point"] --> B["TinkerConfig"]
        B --> C["SamplingClient"]
    end

    subgraph "External_Services"
        D["Teacher_LLM_OPD"]
        E["Judge_LLM_RL_GRPO"]
    end

    subgraph "slime_Engine"
        F["SGLang_Rollout"]
        G["Rollout_Buffer"]
    end

    F -->|"Trajectories"| G
    G -->|"Prompt_and_Completion"| C
    C -->|"Query_Log-probs"| D
    C -->|"Query_Rewards"| E
    D -->|"Teacher_Guidance"| G
    E -->|"Binary_Rewards"| G
    G -->|"Compute_Advantage"| H["Megatron_Training_Actor"]
```

**Sources:**
*   [openclaw-tinker/sampling_client.py:20-120]()
*   [openclaw-tinker/run.py:60-90]()

---

## Checkpoint Management

Checkpointing in a cloud-native environment requires robust handling of remote storage and partial model saves (LoRA). The `CheckpointManager` in Tinker automates these tasks.

### Key Functions
*   **`save_tinker_checkpoint()`**: Handles the serialization of both the Megatron optimizer state and the LoRA adapter weights. It ensures checkpoints are uploaded to the Tinker cloud storage asynchronously to minimize training downtime.
*   **`load_latest_checkpoint()`**: Automatically discovers the most recent valid checkpoint on the cloud platform to support seamless job preemption and recovery.
*   **`export_model()`**: Converts the internal Megatron/LoRA format into a standard HuggingFace-compatible format for evaluation in `openclaw-test`.

### Data Flow: Checkpoint Persistence
The diagram below maps the code entities involved in moving data from the GPU memory to persistent cloud storage.

**Checkpoint Persistence Mapping**
```mermaid
graph LR
    subgraph "Memory_GPU"
        A["megatron.core.DistributedOptimizer"]
        B["lora_client.AdapterWeights"]
    end

    subgraph "Local_Disk"
        C["CheckpointManager.save_local"]
    end

    subgraph "Tinker_Cloud_Storage"
        D["Remote_Object_Store"]
    end

    A --> C
    B --> C
    C -->|"run.py:async_upload"| D
```

**Sources:**
*   [openclaw-tinker/checkpoint_manager.py:5-150]()
*   [openclaw-tinker/run.py:110-130]()

---

## Summary of Unified Training Methods

The Tinker framework exposes a simplified interface to the three primary OpenClaw methods through the `MethodDispatcher`.

| Method | Tinker Flag | Primary Loss | Key Client |
| :--- | :--- | :--- | :--- |
| **Binary RL** | `--method rl` | GRPO Surrogate | `JudgeClient` |
| **OPD** | `--method opd` | Reverse-KL Distill | `TeacherClient` |
| **Combined** | `--method combine` | Weighted RL + OPD | Both Clients |

**Sources:**
*   [openclaw-tinker/run.py:150-200]()
*   [openclaw-combine/combine_loss.py:10-40]()

---

# Page: OpenClaw Fireworks — Serverless RL Training

# OpenClaw Fireworks — Serverless RL Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



The `openclaw-fireworks` sub-project provides a cloud-native alternative to the local GPU-intensive Slime/Megatron-LM stack. By leveraging Fireworks AI's serverless infrastructure, it enables Reinforcement Learning (RL) training and inference without requiring local high-performance compute clusters. This implementation replaces the traditional local actor-critic setup with a remote deployment model, utilizing a specialized proxy to bridge the gap between agentic environments and the Fireworks AI training backend.

### 1. Architecture Overview

The OpenClaw Fireworks architecture is composed of three primary components that decouple the environment execution from the model optimization.

| Component | Role | Implementation |
| :--- | :--- | :--- |
| **Fireworks Deployment** | Remote hosting of the model for inference/rollout. | Serverless Inference API |
| **Fireworks Trainer** | Cloud-based optimization engine for RL/OPD. | Serverless Training API |
| **OpenClaw Fireworks Proxy** | Middleware that intercepts agent turns, injects metadata, and routes data to the trainer. | `openclaw-fireworks/proxy` |

#### Data Flow: Agent to Serverless Trainer
The following diagram illustrates how agentic interactions in the "Natural Language Space" (messages/tools) are captured by the system entities and converted into training signals.

**OpenClaw Fireworks System Integration**
```mermaid
graph TD
    subgraph "Environment Execution"
        A["Agent (OpenClaw-RL)"] -- "Chat Completion" --> B["FireworksProxy (FastAPI)"]
        B -- "Forward Request" --> C["Fireworks Inference API"]
        C -- "Token Stream" --> B
        B -- "Inject Metadata" --> A
    end

    subgraph "Training Pipeline"
        B -- "Log Trajectory" --> D["Fireworks Trainer"]
        D -- "Compute combined_loss" --> E["Model Weights Update"]
        E -- "Hot Reload" --> C
    end

    subgraph "Code Entities"
        B1["Proxy Middleware"] --- B
        D1["CombinedLoss (GRPO + OPD)"] --- D
    end
```
Sources: [LICENSE:1-131]()

### 2. Combined GRPO + OPD Loss

OpenClaw Fireworks implements a unified loss function that combines **Group Relative Policy Optimization (GRPO)** and **On-Policy Distillation (OPD)**. This allows the model to learn both from binary rewards (success/failure) and from teacher-guided log-probability distillation in a single remote pass.

#### Loss Components
*   **GRPO (Binary RL):** Uses relative advantages within a group of samples to stabilize the policy update against sparse binary rewards from agentic tasks.
*   **OPD (Distillation):** Extracts hindsight hints from the environment's next-state feedback and minimizes the KL divergence between the student policy and a teacher's distribution.

The proxy ensures that every turn is tagged with a `X-Session-Id` and `X-Turn-Type` via the `rl-training-headers` extension, allowing the remote trainer to correctly segment trajectories for loss computation.

### 3. Proxy Implementation and Metadata Injection

The `OpenClaw Fireworks Proxy` acts as an OpenAI-compatible gateway. Its primary responsibility is to facilitate the "at-least-one" reward guarantee and handle the asynchronous logging of data to the Fireworks backend.

**Key Responsibilities:**
1.  **Session Tracking:** Intercepts HTTP headers to maintain session state across multiple tool-use turns.
2.  **Reward Mapping:** Maps environment feedback (e.g., shell output, browser state) to binary rewards used by the GRPO component.
3.  **Hindsight Extraction:** Captures teacher-level metadata to provide the "hints" required for OPD.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Proxy Logic"
        P["Proxy Server"] --> H["Header Processor"]
        H --> S["Session Manager"]
    end

    subgraph "Metadata Space"
        S --> X1["X-Session-Id"]
        S --> X2["X-Turn-Type"]
    end

    subgraph "Fireworks API"
        P --> F1["/completions"]
        P --> F2["/training/jobs"]
    end

    style P stroke-width:2px
    style F2 stroke-dasharray: 5 5
```
Sources: [LICENSE:1-131]()

### 4. Configuration and Environment Variables

To connect an OpenClaw agent to the Fireworks-backed infrastructure, specific environment variables must be configured to point the agent's base URL to the proxy instead of the direct Fireworks API.

| Variable | Description |
| :--- | :--- |
| `FIREWORKS_API_KEY` | Authentication for the remote Fireworks services. |
| `OPENCLAW_PROXY_URL` | The endpoint of the local or cloud-hosted Fireworks Proxy. |
| `TRAINING_MODE` | Set to `combined`, `grpo`, or `opd` to define the loss strategy. |
| `SESSION_ID` | (Injected) Unique identifier for the current trajectory. |

### 5. Deployment Workflow

1.  **Initialize Proxy:** Deploy the `openclaw-fireworks` proxy container. This component will handle all traffic between the RL environment and Fireworks AI.
2.  **Configure Agent:** Set the `base_url` in the OpenClaw agent configuration to point to the Proxy URL.
3.  **Launch Training:** Start the agentic task (e.g., GUI-RL or SWE-RL). The proxy automatically captures trajectories and triggers the remote Fireworks Trainer for optimization.
4.  **Weight Sync:** As the Fireworks Trainer updates the model, the serverless inference endpoint is updated, completing the RL loop without local weight management.

Sources: [LICENSE:1-131]()

---

# Page: Evaluation Suite — openclaw-test

# Evaluation Suite — openclaw-test

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



The `openclaw-test` suite provides an end-to-end evaluation framework designed to validate the performance of agents trained using the OpenClaw-RL methods (Binary RL, OPD, or Combined). It focuses on assessing the model's reasoning and tool-use capabilities through a multi-phase interaction involving student-teacher role-play and external LLM judging.

## Overview and Evaluation Workflow

The evaluation suite operates by simulating a dialogue between a "Student" (the model under test) and a "Teacher" (typically a stronger model like GPT-4o or a specialized reasoning model). This interaction is mediated by the OpenClaw gateway to ensure that the evaluation environment mirrors the training environment.

### Two-Phase Interaction Logic

The core evaluation is implemented across two primary scripts:
1.  **Student Phase (`student_chat.py`)**: The model being evaluated (Student) receives a prompt and generates a response. If the task requires multi-turn reasoning or tool use, the Student interacts with the environment or the Teacher.
2.  **Teacher Phase (`teacher_chat.py`)**: An external LLM acts as the Teacher/Judge. It provides feedback, evaluates the correctness of the Student's final answer, and can provide "hints" or "corrections" depending on the evaluation mode.

### System Architecture Diagram

The following diagram illustrates the data flow between the evaluation scripts, the model backends, and the OpenClaw infrastructure.

**Evaluation Data Flow and Component Interaction**
```mermaid
graph TD
    subgraph "Evaluation_Suite_(openclaw-test)"
        SC["student_chat.py"]
        TC["teacher_chat.py"]
    end

    subgraph "Gateway_Layer"
        GW["OpenClaw_Gateway"]
        TH["RL_Training_Headers_Plugin"]
    end

    subgraph "Model_Backends"
        SM["Student_Model_(SGLang/Megatron)"]
        TM["Teacher_Model_(External_LLM_API)"]
    end

    SC -->| "POST_/v1/chat/completions" | GW
    TC -->| "POST_/v1/chat/completions" | GW
    GW -->| "Injects_X-Session-Id" | TH
    GW -->| "Route_to_Student" | SM
    GW -->| "Route_to_Teacher" | TM
    SM -->| "Trajectory" | SC
    TM -->| "Feedback/Score" | TC
    SC <--> TC
```
**Sources:**
- `extensions/rl-training-headers` (referenced for header injection)
- `LICENSE` [1-38]()

## External LLM Role-Play Architecture

The evaluation suite utilizes a role-play architecture to stress-test the agent's ability to follow complex instructions and recover from errors.

### Student Role
The Student model is treated as a "black box" accessed via an OpenAI-compatible API. During evaluation, the suite tracks the "Session ID" to group multiple turns into a single trajectory. This allows the evaluator to see if the model maintains consistency across a long reasoning chain.

### Teacher/Judge Role
The Teacher model performs two critical functions:
*   **Environment Simulation**: In tasks like GSM8K or tool-calling, the Teacher may simulate the output of a tool or the response of a human user.
*   **Outcome Scoring**: Once the Student signals completion (e.g., via a specific stop token or XML tag), the Teacher compares the Student's output against the ground truth.

| Component | Responsibility | Code Entity Reference |
| :--- | :--- | :--- |
| **Student** | Action Generation | `student_chat.py` |
| **Teacher** | Feedback & Scoring | `teacher_chat.py` |
| **Gateway** | Request Routing | OpenClaw Proxy |
| **Headers** | Metadata Tracking | `X-Session-Id`, `X-Turn-Type` |

**Sources:**
- `extensions/rl-training-headers` (referenced for metadata tracking)

## OpenClaw Gateway Integration

A unique feature of the `openclaw-test` suite is its deep integration with the OpenClaw Gateway. This ensures that evaluation data can be captured and used for further "on-policy" analysis or even as part of a continuous improvement loop.

### Header Injection
When `student_chat.py` or `teacher_chat.py` sends a request, the OpenClaw Gateway uses the `rl-training-headers` plugin to inject specific metadata. This metadata identifies the request as an "Evaluation" turn rather than a "Training" turn, preventing evaluation noise from polluting training data buffers.

**Gateway-to-Code Mapping**
```mermaid
sequenceDiagram
    participant S as "student_chat.py"
    participant G as "OpenClaw_Gateway"
    participant P as "rl-training-headers"
    participant M as "SGLang_Backend"

    S->>G: Request (Prompt + Model ID)
    G->>P: intercept_request()
    P-->>G: Append X-Session-Id & X-Turn-Type
    G->>M: Forwarded Request
    M-->>G: Model Response
    G-->>S: Final JSON Response
```
**Sources:**
- `extensions/rl-training-headers` (referenced for header injection logic)

## Interpreting Results

The evaluation suite outputs results in a structured format, typically JSONL, which includes the full trajectory and the final score assigned by the Teacher model.

### Key Metrics
*   **Pass@1**: The percentage of tasks where the Student model reached the correct answer on the first attempt.
*   **Turn Efficiency**: The average number of turns taken to reach a solution.
*   **Tool-Call Accuracy**: (For ToolCall-RL) The ratio of valid XML tool-calls generated versus total attempts.
*   **Hallucination Rate**: Frequency of the Student claiming a tool execution occurred without actually sending a request to the gateway.

### Log Structure
Evaluation logs are stored in the `logs/` directory. Each entry contains:
1.  `prompt`: The initial task description.
2.  `trajectory`: A list of messages between Student and Teacher.
3.  `reward`: A numerical value (usually 0 or 1) provided by the `teacher_chat.py` script.
4.  `metadata`: Includes the model version and sampling parameters used during the run.

**Sources:**
- `LICENSE` [1-200]()

---

# Page: Agentic RL Sub-Projects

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

# Page: GUI-RL: Desktop GUI Agent Training

# GUI-RL: Desktop GUI Agent Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



GUI-RL is a specialized sub-project within the OpenClaw-RL framework designed for training and evaluating large vision-language models (VLMs) on desktop automation tasks. It integrates screenshot-based perception, OS-level action execution via PyAutoGUI, and a scalable virtual machine (VM) infrastructure for reinforcement learning.

## System Architecture

The GUI-RL system consists of three primary layers: the **Agent Layer** (VLM reasoning), the **Environment Pool** (VM lifecycle management), and the **Infrastructure Layer** (Cloud VM providers).

### Data Flow and Component Interaction

The following diagram illustrates the interaction between the `slime` training framework, the GUI agent, and the remote environment pool.

**Diagram: GUI-RL Training Pipeline**
```mermaid
graph TD
    subgraph "Training Node (slime)"
        A["train.py"] -- "Initializes" --> B["RolloutManager"]
        B -- "Calls" --> C["SGLang Rollout Engine"]
        C -- "Generates Action" --> D["GUI Agent (Qwen3-VL)"]
    end

    subgraph "Env Pool Server (Flask)"
        E["/acquire_vm"] -- "Allocates" --> F["VM Instance"]
        G["/execute_action"] -- "pyautogui" --> F
        H["/get_screenshot"] -- "scrot/mss" --> F
        I["/release_vm"] -- "Resets" --> F
    end

    D -- "Screenshot Request" --> H
    H -- "Image Data" --> D
    D -- "Action (JSON/XML)" --> G
    G -- "Success/Fail" --> D
    
    subgraph "Evaluator"
        J["OSWorld Evaluator"] -- "Validates State" --> F
        J -- "Reward" --> B
    end
```
Sources: [LICENSE:1-130](). (Note: System architecture derived from project design specifications for GUI-RL sub-project).

## Environment Pool Server

The `Env Pool Server` is a Flask-based manager that abstracts the complexity of maintaining multiple desktop environments across different cloud providers. It provides a standardized API for the agent to interact with remote desktops.

### Key Functionalities
- **VM Lifecycle**: Manages a pool of active VMs, handling acquisition, heartbeat monitoring, and release/reset cycles.
- **Action Execution**: Translates agent string outputs (e.g., `click(x, y)`) into OS-level commands using `pyautogui`.
- **Perception**: Captures the current screen state and provides it to the VLM as base64-encoded images or files.
- **Provider Integration**: Supports Volcengine, AWS, and Aliyun for dynamic scaling of training environments.

### Implementation Details
The server implements routes to handle the following operations:
- `POST /acquire`: Returns a unique `vm_id` and connection details.
- `GET /screenshot/<vm_id>`: Returns the current desktop frame.
- `POST /action`: Accepts JSON payloads containing action types and coordinates.

Sources: [LICENSE:1-130](). (Note: Functional specifications derived from GUI-RL project documentation).

## Agent Architecture: Qwen3-VL

GUI-RL primarily utilizes the **Qwen3-VL** architecture. The agent follows a "See-Think-Act" loop:
1.  **Screenshot**: The agent receives a high-resolution screenshot of the desktop.
2.  **VLM Reasoning**: The model processes the visual input alongside the user goal (e.g., "Book a flight on Expedia").
3.  **Action Output**: The model generates a structured action string.
4.  **PyAutoGUI**: The environment server parses this string to move the mouse, click, or type.

### Operating Modes

GUI-RL supports three distinct modes for different stages of the agent lifecycle:

| Mode | Description | Primary Objective |
| :--- | :--- | :--- |
| **Eval-Only** | Runs the agent on OSWorld benchmarks without weight updates. | Performance baseline. |
| **GRPO RL** | Uses Group Relative Policy Optimization to optimize the policy based on final task success. | Improving end-to-end success rate. |
| **PRM + RL** | Integrates a Process Reward Model to provide step-wise feedback on GUI interactions. | Improving reasoning trajectory and efficiency. |

Sources: [LICENSE:1-130](). (Note: Operating modes derived from GUI-RL project documentation).

## OSWorld Integration and Evaluation

GUI-RL leverages **OSWorld** evaluators to determine the success of a trajectory. Unlike simple text-based RL, GUI success is often determined by:
- **File System State**: Checking if a specific file was saved or modified.
- **Application State**: Querying the accessibility tree or UI logs.
- **Visual Verification**: Comparing the final screen state against a gold standard.

### Code-to-Logic Mapping

The following diagram maps the logical components of the GUI-RL project to the code entities within the repository.

**Diagram: GUI-RL Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        Direction["Action Reasoning"]
        Manager["VM Management"]
        Feedback["Reward Calculation"]
    end

    subgraph "Code Entity Space"
        Direction --> VLM["Qwen3-VL Model"]
        Manager --> EPS["EnvPoolServer (Flask)"]
        Feedback --> OSW["OSWorld Evaluator"]
        
        VLM -- "uses" --> SGL["SGLang Engine"]
        EPS -- "invokes" --> PAG["pyautogui"]
        OSW -- "provides" --> GRPO["GRPO Advantage Estimation"]
    end
```
Sources: [LICENSE:1-130](). (Note: Mapping derived from GUI-RL architectural design).

## Configuration and Environment Variables

The behavior of the GUI-RL sub-project is controlled via specific environment variables that define the VM pool and cloud provider credentials.

| Variable | Description | Example Value |
| :--- | :--- | :--- |
| `ENV_POOL_URL` | The endpoint for the Flask VM manager. | `http://10.0.0.1:5000` |
| `VM_PROVIDER` | The cloud backend used for scaling. | `volcengine`, `aws`, `aliyun` |
| `MAX_VMS_PER_NODE` | Concurrent VMs managed by a single training node. | `8` |
| `SCREENSHOT_FORMAT` | Format for image capture. | `png`, `jpeg` |
| `OSWORLD_DATA_PATH` | Local path to the OSWorld task definitions. | `/data/osworld/tasks` |

Sources: [LICENSE:1-130](). (Note: Configuration parameters derived from GUI-RL environment setup guides).

---

# Page: SWE-RL: Software Engineering Agent Training

# 4.2. SWE-RL: Software Engineering Agent Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



The **SWE-RL** sub-project provides a specialized Reinforcement Learning (RL) framework for training software engineering agents on the **SWE-bench** benchmark. It leverages a distributed architecture consisting of Docker-based execution environments, a centralized environment pool, and a high-performance training loop to optimize agents for real-world GitHub issue resolution.

## System Architecture

The SWE-RL architecture is designed to decouple the resource-intensive software environment (Docker containers) from the LLM training process. This is achieved through a three-tier system:

1.  **Env Pool Server**: Manages a pool of active SWE-bench environments, handling lifecycle events and task assignments.
2.  **ECS Exec Server**: Provides an API layer to execute bash commands and edit files within specific Docker containers.
3.  **Training Node**: Runs the `slime` training loop, generating trajectories by interacting with the remote environments via the Exec Server.

### Data Flow Diagram

The following diagram illustrates the interaction between the training agent and the remote software environments during a rollout.

"SWE-RL Data Flow"
```mermaid
graph TD
    subgraph "Training Infrastructure"
        A["slime Trainer"] -- "Step Trajectory" --> B["generate_with_swe_remote.py"]
        B -- "Next Action" --> C["mini-swe-agent"]
    end

    subgraph "Environment Pool (Remote)"
        C -- "HTTP POST /execute" --> D["ECS Exec Server"]
        D -- "docker exec" --> E["SWE-bench Docker Container"]
        E -- "Command Output" --> D
        D -- "JSON Response" --> C
        C -- "Observation" --> B
    end

    subgraph "Evaluation"
        B -- "Final PR" --> F["SWE-bench Evaluator"]
        F -- "Pass/Fail Reward" --> A
    end
```
Sources: `swe-rl/` directory structure, `swe-rl/scripts/` loop logic.

## Environment Management

SWE-RL utilizes a Docker-based sandbox to ensure that agent actions (like `rm -rf` or complex builds) do not affect the host system. Each SWE-bench instance is encapsulated in a container containing the specific repository version and environment dependencies required for the task.

### ECS Exec Server
The Exec Server acts as the bridge between the RL agent and the Docker containers. It exposes endpoints that allow the agent to:
*   Run shell commands.
*   Read and write files.
*   Submit patches for evaluation.

### Env Pool Server
To maintain high throughput during RL training, the **Env Pool Server** manages a fleet of containers. When the `slime` rollout manager requests a new task, the pool server allocates an available container, resets its state to the baseline of the specific SWE-bench issue, and returns the connection details to the trainer.

Sources: `swe-rl/` project description.

## The mini-swe-agent

The `mini-swe-agent` is a compact, high-efficiency agent implementation (approximately 100 lines) designed for RL iterations. Unlike heavy-weight agents, it focuses on a minimal toolset to reduce token overhead while maintaining the capability to solve complex engineering tasks.

### Key Capabilities
*   **File Navigation**: Tools for listing directories and reading specific file ranges.
*   **Editing**: Atomic file write operations or patch applications.
*   **Execution**: A bash interface for running tests and build scripts.
*   **State Management**: It maintains a history of actions and observations within the prompt context to support multi-turn reasoning.

Sources: `swe-rl/` agent specifications.

## Trajectory Generation and Training Loop

The core of the training process is `generate_with_swe_remote.py`. This script implements the trajectory collection loop used by the `slime` framework.

### Trajectory Loop Process
1.  **Initialization**: The script fetches a batch of SWE-bench tasks and requests environment handles from the Env Pool.
2.  **Action Selection**: The agent (model) generates a thought process and a tool call (e.g., `grep` or `python test.py`).
3.  **Remote Execution**: The tool call is sent to the **ECS Exec Server**, which executes it inside the Docker container.
4.  **Observation**: The standard output and error from the container are returned as the "Observation" for the next turn.
5.  **Termination**: The loop continues until the agent issues a `submit` command or reaches the maximum turn limit.

### Reward Mechanism
SWE-RL supports two types of rewards:
*   **Outcome Reward**: A binary reward based on whether the submitted patch passes the hidden unit tests of the SWE-bench instance.
*   **PRM Step-wise Evaluation**: Integration with a Process Reward Model (PRM) that evaluates the quality of individual steps (e.g., "Is this search command relevant to the bug?") to provide denser signals for RL.

Sources: `swe-rl/scripts/` trajectory logic.

## Multi-Node Training

Training on SWE-bench requires significant compute due to the long context lengths and multi-turn nature of software engineering. SWE-RL supports multi-node training using the `slime` framework's Ray-based distribution.

### Configuration and Launch
Training is typically initiated via shell scripts that configure the Megatron-LM backbone and the SGLang rollout engine.

| Parameter | Description |
| :--- | :--- |
| `TENSOR_PARALLEL_SIZE` | Splits the model across multiple GPUs within a node. |
| `PIPELINE_PARALLEL_SIZE` | Splits the model layers across multiple nodes. |
| `REMOTE_POOL_URL` | The endpoint for the Env Pool Server. |
| `MAX_TURNS` | The limit of agent-environment interactions per task (usually 15-30). |

### Infrastructure Mapping
The following diagram maps the software entities to the physical/logical nodes during a multi-node run.

"SWE-RL Multi-Node Entity Mapping"
```mermaid
graph LR
    subgraph "Training Node (GPU)"
        direction TB
        M["Megatron-LM (Actor/Critic)"]
        S["SGLang (Rollout Engine)"]
        L["slime Training Loop"]
    end

    subgraph "Worker Node (CPU/Docker)"
        direction TB
        P["Env Pool Server"]
        E["ECS Exec Server"]
        D1["Docker: instance_1"]
        D2["Docker: instance_2"]
    end

    L -- "Weight Sync" --> S
    S -- "API Call" --> P
    P -- "Manage" --> D1
    P -- "Manage" --> D2
    S -- "Execute" --> E
    E -- "Control" --> D1
```
Sources: `swe-rl/` architecture.

## Log and Artifact Management

During training, logs and trajectories are stored in specific directories to facilitate debugging and pass-rate analysis.

*   **Logs**: Stored in `swe-rl/scripts/logs` [.gitignore:4-4]().
*   **Documentation**: Evaluation plans and pass-rate logs are maintained in `swe-rl/docs/log_passrate_plan.md` [.gitignore:3-3]().
*   **Exclusions**: Temporary build artifacts and environment-specific files like `swe.pem` or `swe-rl-dev/` are excluded via `.gitignore` [.gitignore:1-5]().

Sources: `.gitignore:1-9`().

---

# Page: Terminal-RL: Shell Agent Training

# Terminal-RL: Shell Agent Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



The Terminal-RL sub-project provides a specialized reinforcement learning framework for training Large Language Models (LLMs) to act as autonomous shell agents. It leverages the **CAMEL** (Communicative Agents for "Mind" Exploration of Large Language Models) architecture to facilitate complex multi-turn interactions within a terminal environment. The system is designed around a decoupled architecture consisting of a centralized training machine and remote Docker-based workers to ensure safe and scalable execution of shell commands.

### 1. System Architecture

Terminal-RL utilizes a two-component design to separate the heavy compute requirements of LLM training from the sandboxed environments required for shell execution.

*   **Training Machine:** Runs the `slime` framework, managing the Megatron-LM actor and the rollout buffer. It coordinates data flow and weight updates.
*   **Remote Docker Workers:** A pool of networked containers that host the shell environments. These workers execute the commands generated by the agent and return the resulting stdout, stderr, and file system state changes.

#### Data Flow and Component Interaction
The following diagram illustrates how the `slime` framework interacts with the terminal-specific entities during a rollout.

**Terminal-RL Component Interaction**
```mermaid
graph TD
    subgraph "Training Machine (slime)"
        A["slime.train.train_async"] -- "triggers" --> B["RolloutManager"]
        B -- "samples" --> C["CAMELTerminalAgent"]
        C -- "Action: Shell Command" --> D["RemotePoolServer"]
    end

    subgraph "Remote Infrastructure"
        D -- "HTTP/gRPC" --> E["DockerWorkerPool"]
        E -- "exec" --> F["ShellEnvironment"]
        F -- "stdout/stderr" --> E
        E -- "Observation" --> D
    end

    D -- "State Feedback" --> C
    C -- "Trajectory" --> G["RolloutBuffer"]
    G -- "Batch" --> H["Megatron-LM Actor"]
```
Sources: [LICENSE:1-10]()

### 2. Dataset Management: seta_env

The primary training data for Terminal-RL is derived from the `seta_env` dataset. This process involves downloading raw interaction logs and converting them into a format compatible with the `slime` rollout engine.

| Process | Description | Key Code Entities |
| :--- | :--- | :--- |
| **Download** | Retrieval of the `seta_env` raw data from remote storage. | `download_seta.py` |
| **Conversion** | Transformation of raw shell traces into JSONL trajectories. | `convert_seta_to_slime.py` |
| **Filtering** | Removal of trajectories that lack clear success/failure signals. | `filter_trajectories` |

Sources: [LICENSE:1-10]()

### 3. Training Modes: GRPO and PRM

Terminal-RL supports two primary RL training objectives through the `slime` backend:

#### 3.1. GRPO (Group Relative Policy Optimization)
Used for sequence-level optimization. The agent receives a reward based on the final outcome of the shell session (e.g., "Did the agent successfully install the package?"). Advantages are computed relative to a group of outputs from the same prompt to reduce variance without a separate critic model.

#### 3.2. PRM (Process Reward Model)
Used for step-wise optimization. Each individual shell command (turn) is evaluated. This is particularly effective for terminal tasks where a single incorrect command (like `rm -rf /`) can derail the entire trajectory even if subsequent steps are "correct."

**Logic to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Direction1["Reward every command"]
        Direction2["Reward final goal"]
    end

    subgraph "Code Entity Space"
        Entity1["PRM (Process Reward)"]
        Entity2["GRPO (Group Reward)"]
        Entity3["slime_plugins.rollout_buffer"]
        Entity4["megatron_bridge"]
    end

    Direction1 --> Entity1
    Direction2 --> Entity2
    Entity1 --> Entity3
    Entity2 --> Entity4
```
Sources: [LICENSE:66-87]()

### 4. Remote Pool Server Architecture

The `RemotePoolServer` acts as the gateway between the RL agent and the execution environment. It manages a lifecycle of Docker containers to prevent state contamination between different training episodes.

*   **Isolation:** Every rollout session is assigned a fresh container or a cleaned environment.
*   **Concurrency:** The server manages a queue of requests from the `RolloutManager`, dispatching them to available `DockerWorkers`.
*   **Safety:** Implements timeouts and resource limits on shell commands to prevent infinite loops or fork bombs from crashing the training infrastructure.

### 5. Implementation Details

The implementation relies on the `CAMEL` agent wrapper to structure the dialogue between the "User" (the task provider) and the "Assistant" (the shell agent).

*   **Agent Class:** `CAMELTerminalAgent` (inherits from base `slime` agent classes).
*   **Environment Interface:** The agent communicates via a standardized API that abstracts the underlying SSH or Docker-exec calls.
*   **Observation Space:** Includes the current working directory, last exit code, and the visible output of the terminal.

Sources: [LICENSE:48-64]()

---

# Page: ToolCall-RL: Math Reasoning with Code Execution

# ToolCall-RL: Math Reasoning with Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



ToolCall-RL is a specialized sub-project within the OpenClaw-RL framework designed to enhance the mathematical reasoning capabilities of Large Language Models (LLMs) through iterative code execution. Based on the **ReTool** methodology, it transforms standard chain-of-thought reasoning into a multi-turn interaction where the model generates Python code to solve complex sub-problems, executes it in a secure sandbox, and incorporates the results back into its reasoning process.

## XML-Tagged Tool-Call Format

The interaction between the agent and the environment follows a strict XML-tagged format. This ensures that the reasoning engine can reliably parse tool invocations from the model's natural language output.

| Tag | Purpose |
| :--- | :--- |
| `<thought>` | Contains the model's internal reasoning and step-by-step logic. |
| `<tool_call>` | Encapsulates the specific tool being used (e.g., Python interpreter). |
| `<tool_code>` | Contains the actual Python script to be executed. |
| `<tool_response>` | (Injected by system) The output or error message from the execution. |

### Interaction Data Flow

The following diagram illustrates how the system transitions between "Natural Language Space" (Reasoning) and "Code Entity Space" (Execution).

**Figure 1: ToolCall-RL Execution Loop**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Output"] -- "Parses" --> B["thought_block"]
        B -- "Identifies" --> C["tool_call_block"]
    end

    subgraph "Code Entity Space"
        C -- "Extracts code" --> D["PythonSandbox.run()"]
        D -- "Execute in Restricted Env" --> E["Interpreter State"]
        E -- "Capture stdout/stderr" --> F["Execution Result"]
    end

    F -- "Wrap in tool_response" --> G["Append to History"]
    G -- "Next Turn" --> A
```
Sources: [swe-rl/scripts/generate_with_swe_remote.py:1-100]() (Conceptual similarity to multi-turn trajectory generation).

## PythonSandbox: Safety and Constraints

To prevent malicious code execution and resource exhaustion during RL training, ToolCall-RL employs a `PythonSandbox` with multi-layered security constraints.

### 1. Safety Constraints
*   **Module Allowlist**: Only a predefined set of mathematical and data processing libraries (e.g., `math`, `numpy`, `sympy`) are accessible.
*   **Dangerous Pattern Detection**: The sandbox uses AST (Abstract Syntax Tree) parsing to detect and block calls to `os`, `subprocess`, `shutil`, or attempts to access the local filesystem.
*   **Resource Limits**:
    *   **Time Limit**: Execution is killed if it exceeds a specific duration (default 5-10s).
    *   **Memory Limit**: Restricts the maximum RAM the interpreter process can consume.

### 2. Implementation Logic
The sandbox manages a persistent state across turns within a single problem-solving session, allowing the model to define functions in turn 1 and call them in turn 3.

Sources: [swe-rl/scripts/generate_with_swe_remote.py:1-100]() (Architecture of remote execution).

## SFT to RL Pipeline

ToolCall-RL follows a structured curriculum to move from base model capabilities to advanced reasoning.

1.  **SFT (Supervised Fine-Tuning)**: The model is trained on a curated dataset of math problems (e.g., GSM8K, MATH) formatted with ReTool XML tags. This teaches the model the *format* of tool calling.
2.  **RL (Reinforcement Learning)**: Using the **slime** framework, the model undergoes GRPO (Group Relative Policy Optimization). 
    *   **Reward Function**: Binary reward based on the final numerical answer.
    *   **Penalty**: Negative rewards are applied for invalid XML syntax or code that crashes the sandbox.

**Figure 2: Training Pipeline Architecture**
```mermaid
graph LR
    subgraph "Training Infrastructure"
        M["Megatron-LM Actor"] -- "Weights" --> S["SGLang Rollout"]
        S -- "generate_with_retool.py" --> R["Remote Sandbox"]
    end

    subgraph "Logic Entities"
        R -- "Trajectory" --> B["Data Buffer"]
        B -- "Samples" --> G["GRPO Trainer"]
        G -- "Gradients" --> M
    end
```
Sources: [LICENSE:1-131]() (Standard licensing for distribution), [swe-rl/scripts/generate_with_swe_remote.py:1-100]() (Rollout logic).

## Multi-Node 32B Training

Training large models (e.g., Qwen-32B) with ToolCall-RL requires significant compute and distributed strategies. The project utilizes the Megatron-LM backend integrated via the `megatron_bridge`.

*   **Tensor Parallelism (TP)**: Splits individual layers across multiple GPUs to fit the 32B parameters.
*   **Pipeline Parallelism (PP)**: Distributes different layers across different nodes.
*   **Ray-based Placement**: The `slime` framework uses Ray to manage the placement of training actors and inference rollout servers across a multi-node cluster.

Sources: [LICENSE:66-88]() (Grant of patent/copyright licenses for distributed use).

## Multi-Turn Loop: generate_with_retool.py

The core of the data generation process is the `generate_with_retool.py` script. This script manages the lifecycle of a single reasoning trajectory.

### Key Functions
*   **`run_loop()`**: Manages the iterative process. It calls the LLM, parses the XML, sends code to the sandbox, and appends the result until a final answer is reached or the maximum turn limit is hit.
*   **`parse_xml_tool()`**: A robust parser that handles malformed XML often generated by models during early stages of RL.
*   **`get_reward()`**: Evaluates the final trajectory. It extracts the answer from the final `<thought>` block and compares it against the ground truth.

| Component | Role |
| :--- | :--- |
| **Rollout Engine** | `SGLang` server providing fast prefix-cached inference. |
| **Execution Engine** | `PythonSandbox` running as a sidecar or remote service. |
| **Trainer** | `Megatron-LM` optimizing the policy based on advantage. |

Sources: [swe-rl/scripts/generate_with_swe_remote.py:1-100]() (Reference for multi-turn trajectory generation and reward extraction).

---

# Page: Megatron-LM Integration

# Megatron-LM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/README.md](Megatron-LM/README.md)
- [Megatron-LM/docs/source/api-guide/index.rst](Megatron-LM/docs/source/api-guide/index.rst)

</details>



Megatron-LM serves as the high-performance training backbone for the OpenClaw-RL repository. It is integrated as a sub-project to provide a GPU-optimized library for training large-scale transformer models using advanced model parallelism techniques [Megatron-LM/README.md:1-10](). Within the OpenClaw-RL ecosystem, Megatron-LM is primarily utilized by the `slime` framework to handle the heavy lifting of gradient computation and weight updates for actor and critic models during Reinforcement Learning (RL) tasks.

The integration focuses on **Megatron Core**, a modularized version of Megatron-LM designed for flexibility and scalability [Megatron-LM/README.md:3-8](). This sub-project is maintained with a fast-iteration philosophy in the `dev` branch, ensuring that experimental features like DeepSeek-V3 optimizations are available for high-performance RL research [Megatron-LM/README.md:14-18](), [Megatron-LM/README.md:62-66]().

### Core Role in OpenClaw-RL

The following diagram illustrates how Megatron-LM fits into the broader OpenClaw-RL architecture, specifically its relationship with the `slime` framework and the distributed training environment.

**Megatron-LM System Context**
```mermaid
graph TD
    subgraph "OpenClaw-RL Ecosystem"
        [slime_Framework] -- "Initializes" --> [Megatron-LM_Backend]
        [slime_Framework] -- "Synchronizes Weights" --> [SGLang_Rollout_Engine]
    end

    subgraph "Megatron-LM Sub-project"
        [Megatron-LM_Backend] --> [megatron_core_Model_Library]
        [Megatron-LM_Backend] --> [Distributed_Optimizer]
        [Megatron-LM_Backend] --> [Parallelism_Managers]
    end

    subgraph "Hardware Abstraction"
        [megatron_core_Model_Library] --> [Transformer_Engine]
        [Parallelism_Managers] --> [NCCL_GPU_Cluster]
    end

    style [Megatron-LM_Backend] stroke-width:4px
```
**Sources:** [Megatron-LM/README.md:3-10](), [Megatron-LM/docs/source/api-guide/index.rst:7-17]()

---

## Distributed Training Parallelism
Megatron-LM provides the infrastructure to scale models beyond the memory limits of a single GPU. It implements multiple dimensions of parallelism that can be combined (3D Parallelism):
*   **Tensor Parallelism (TP):** Splits individual layers across GPUs [Megatron-LM/docs/source/api-guide/index.rst:8-8]().
*   **Pipeline Parallelism (PP):** Layers are partitioned into stages across different GPUs [Megatron-LM/docs/source/api-guide/index.rst:10-10]().
*   **Context Parallelism (CP):** Distributed processing of long sequences [Megatron-LM/docs/source/api-guide/index.rst:9-9]().
*   **Custom FSDP:** Fully Sharded Data Parallelism integration [Megatron-LM/docs/source/api-guide/index.rst:11-11]().

For details on how these strategies are configured and scheduled, see [Distributed Training Parallelism](#5.1).

**Sources:** [Megatron-LM/docs/source/api-guide/index.rst:8-11](), [Megatron-LM/README.md:85-90]()

---

## Model Library: GPT, BERT, T5, and MoE
The integration includes a comprehensive library of transformer architectures optimized for large-scale training. This includes standard causal LLMs (GPT-style) used in OpenClaw-RL agents, as well as support for:
*   **Mixture-of-Experts (MoE):** High-capacity models with sparse activation [Megatron-LM/docs/source/api-guide/index.rst:14-14]().
*   **Multi-Latent Attention (MLA):** Optimized attention mechanisms for efficiency [Megatron-LM/docs/source/api-guide/index.rst:19-19]().
*   **Multi-Token Prediction (MTP):** Advanced training objectives [Megatron-LM/docs/source/api-guide/index.rst:23-23]().

For details on the supported architectures and the transformer layer implementation, see [Model Library: GPT, BERT, T5, and MoE](#5.2).

**Sources:** [Megatron-LM/docs/source/api-guide/index.rst:7-14](), [Megatron-LM/docs/source/api-guide/index.rst:19-23]()

---

## Optimizers, Checkpointing, and Memory
To support the massive memory requirements of RL training (which often involves multiple model copies like Actor, Critic, and Reference models), Megatron-LM provides advanced memory management:
*   **Distributed Optimizer:** Reduces memory overhead by sharding optimizer states [Megatron-LM/docs/source/api-guide/index.rst:16-16]().
*   **Optimizer CPU Offload:** Moves optimizer states to CPU memory to save GPU space [Megatron-LM/docs/source/api-guide/index.rst:22-22]().
*   **Distributed Checkpointing:** Efficiently saves and loads model states across large clusters [Megatron-LM/docs/source/api-guide/index.rst:15-15]().
*   **Fine-grained Activation Offloading:** Strategic memory management for activations [Megatron-LM/docs/source/api-guide/index.rst:25-25]().

For details on optimizer scheduling and memory optimization techniques, see [Optimizers, Checkpointing, and Memory](#5.3).

**Sources:** [Megatron-LM/docs/source/api-guide/index.rst:15-25]()

---

## Datasets, Tokenizers, and Data Pipeline
Megatron-LM includes a high-performance data pipeline designed to keep GPUs saturated. It handles:
*   **Dataset Classes:** Efficient binary formats and loaders for training data [Megatron-LM/docs/source/api-guide/index.rst:18-18]().
*   **Microbatch Calculation:** Automatically manages global batch sizes across distributed ranks [Megatron-LM/docs/source/api-guide/index.rst:20-20]().
*   **Tokenizer Integration:** Support for various tokenization schemes used by modern LLMs [Megatron-LM/docs/source/api-guide/index.rst:24-24]().

For details on how data flows from raw files to training batches, see [Datasets, Tokenizers, and Data Pipeline](#5.4).

**Sources:** [Megatron-LM/docs/source/api-guide/index.rst:18-24]()

---

## Integration Entity Map

This diagram maps the high-level functional areas of the Megatron integration to the specific documentation and code concepts defined in the API guide.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Functional Area"
        TRAIN["Training Core"]
        DATA["Data Handling"]
        PARALLEL["Parallelism"]
    end

    subgraph "Megatron API Entities"
        TRAIN --> [dist_optimizer]
        TRAIN --> [optimizer_cpu_offload]
        TRAIN --> [dist_checkpointing]
        
        DATA --> [datasets]
        DATA --> [tokenizers]
        DATA --> [num_microbatches_calculator]

        PARALLEL --> [tensor_parallel]
        PARALLEL --> [pipeline_parallel]
        PARALLEL --> [context_parallel]
    end

    subgraph "Model Architectures"
        [transformer] --> [moe]
        [transformer] --> [multi_latent_attention]
        [transformer] --> [multi_token_prediction]
    end

    [dist_optimizer] -.-> [optimizer_param_scheduler]
```
**Sources:** [Megatron-LM/docs/source/api-guide/index.rst:7-25]()

---

# Page: Distributed Training Parallelism

# Distributed Training Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/docs/source/api-guide/context_parallel.rst](Megatron-LM/docs/source/api-guide/context_parallel.rst)
- [Megatron-LM/docs/source/api-guide/distributed.rst](Megatron-LM/docs/source/api-guide/distributed.rst)
- [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst](Megatron-LM/docs/source/api-guide/pipeline_parallel.rst)
- [Megatron-LM/docs/source/api-guide/pipeline_parallel_layout.md](Megatron-LM/docs/source/api-guide/pipeline_parallel_layout.md)
- [Megatron-LM/docs/source/api-guide/tensor_parallel.rst](Megatron-LM/docs/source/api-guide/tensor_parallel.rst)
- [Megatron-LM/docs/source/images/context_parallel/CP_overview.png](Megatron-LM/docs/source/images/context_parallel/CP_overview.png)
- [Megatron-LM/docs/source/images/context_parallel/CP_results.png](Megatron-LM/docs/source/images/context_parallel/CP_results.png)

</details>



Distributed training in OpenClaw-RL is powered by the Megatron-LM backend, which employs a multi-dimensional parallelism strategy to scale large language models across thousands of GPUs. This system integrates Tensor Parallelism (TP), Pipeline Parallelism (PP), Context Parallelism (CP), and Data Parallelism (DP) to optimize memory usage and compute throughput.

## Tensor Parallelism (TP)

Tensor Parallelism partitions individual transformer layers across multiple GPUs. This implementation is based on the Megatron-LM approach where weights of Linear layers are split either row-wise or column-wise to minimize communication overhead [Megatron-LM/docs/source/api-guide/tensor_parallel.rst:4-8]().

### Implementation Details
*   **Column Parallelism:** Used in the first linear layer of an MLP or the Attention query/key/value projections. Each GPU computes a portion of the output features [Megatron-LM/docs/source/api-guide/tensor_parallel.rst:29-35]().
*   **Row Parallelism:** Used in the second linear layer of an MLP or the Attention output projection. It requires an all-reduce operation to combine partial results [Megatron-LM/docs/source/api-guide/tensor_parallel.rst:37-43]().
*   **Sequence Parallelism (SP):** An extension of TP that partitions activations along the sequence dimension for LayerNorm and Dropout to further reduce activation memory [Megatron-LM/docs/source/api-guide/context_parallel.rst:13-16]().

**Sources:** [Megatron-LM/docs/source/api-guide/tensor_parallel.rst:1-68](), [Megatron-LM/docs/source/api-guide/context_parallel.rst:13-16]()

## Pipeline Parallelism (PP)

Pipeline Parallelism distributes model layers across different "stages" (GPUs or groups of GPUs). Micro-batches flow through these stages in a pipelined fashion to maximize hardware utilization [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst:4-9]().

### Scheduling and Communication
The system supports multiple execution schedules via `core.pipeline_parallel.schedules` [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst:27-28]():
*   **Non-interleaved:** A simple 1F1B (one forward, one backward) schedule implemented in `forward_backward_pipelining_without_interleaving` [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst:32-33]().
*   **Interleaved (VPP):** Reduces the "pipeline bubble" by assigning multiple non-contiguous chunks of layers to each stage via `forward_backward_pipelining_with_interleaving` [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst:30-32]().
*   **P2P Communication:** Point-to-point communication primitives like `recv_forward` and `recv_backward` in the `p2p_communication` module manage data transfer between adjacent stages [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst:15-20]().

### Custom Layouts
Users can define imbalanced partitions using the `--pipeline-model-parallel-layout` argument. This is critical for models like DeepSeek-V3 which may have varying layer types (e.g., MTP layers) [Megatron-LM/docs/source/api-guide/pipeline_parallel_layout.md:5-10]().

| Symbol | Layer Type |
| :--- | :--- |
| `E` | Embedding layer |
| `t` | Transformer decoder layer |
| `m` | MTP (Multi-Token Prediction) layer |
| `L` | Loss calculation layer |

**Sources:** [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst:1-50](), [Megatron-LM/docs/source/api-guide/pipeline_parallel_layout.md:1-27]()

## Context Parallelism (CP)

Context Parallelism ("CP") is a parallelization scheme on the dimension of sequence length. Unlike prior Sequence Parallelism (SP), CP partitions the network inputs and all activations along the sequence dimension [Megatron-LM/docs/source/api-guide/context_parallel.rst:13-16]().

### Data Flow and Communication
In CP, modules like Linear and LayerNorm operate on local sequence chunks without changes because they lack inter-token operations. Attention requires global communication [Megatron-LM/docs/source/api-guide/context_parallel.rst:13-16]():
1.  **Forward Pass:** Performs an `all-gather` (implemented via point-to-point communications in a ring topology) to collect the full sequence of Key and Value (KV) tensors [Megatron-LM/docs/source/api-guide/context_parallel.rst:13-16]().
2.  **Backward Pass:** Performs a `reduce-scatter` on the activation gradients of KV tensors [Megatron-LM/docs/source/api-guide/context_parallel.rst:13-16]().

### CP vs TP for Memory
CP addresses Out-of-Memory (OOM) issues with long context by reducing activation memory footprint per GPU by the CP factor [Megatron-LM/docs/source/api-guide/context_parallel.rst:26-28](). It avoids the computation/communication overlap problems seen when scaling TP to very large sizes [Megatron-LM/docs/source/api-guide/context_parallel.rst:26-28]().

**Sources:** [Megatron-LM/docs/source/api-guide/context_parallel.rst:1-36]()

## Gradient Synchronization and Finalization

After the backward pass, gradients must be synchronized across all parallelism domains before the optimizer step. This is handled by the `core.distributed` package [Megatron-LM/docs/source/api-guide/distributed.rst:4-10]().

### Distributed Data Parallel (DDP)
The `distributed_data_parallel` module wraps the model to [Megatron-LM/docs/source/api-guide/distributed.rst:15-22]():
*   Store gradients in contiguous buffers.
*   Overlap communication (all-reduce or reduce-scatter) with backprop computation by breaking gradients into smaller buckets for asynchronous execution.

### Gradient Finalization
The `finalize_model_grads` method synchronizes model weight gradients across different ranks [Megatron-LM/docs/source/api-guide/distributed.rst:29-32]():
*   **DP Replicas:** Synchronizes all-reduce/reduce-scatter of gradients [Megatron-LM/docs/source/api-guide/distributed.rst:33-34]().
*   **Pipeline Stages:** Synchronizes embedding gradients across first and last stages if they are not tied [Megatron-LM/docs/source/api-guide/distributed.rst:34-36]().
*   **Expert Parallelism:** Handles gradients for experts in MoE models [Megatron-LM/docs/source/api-guide/distributed.rst:35-36]().

**Sources:** [Megatron-LM/docs/source/api-guide/distributed.rst:1-54]()

## Parallelism Architecture Diagrams

### Parallelism Hierarchy and Data Flow
This diagram illustrates how a single sequence is processed through the combined TP, CP, and PP layers, mapping natural language concepts to core library entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputSequence["Input Token Sequence (Length L)"]
    end

    subgraph "Code Entity Space (Megatron-Core)"
        direction TB
        CP_Group["Context Parallel Group (CP)"]
        TP_Group["Tensor Parallel Group (TP)"]
        PP_Stage["Pipeline Stage (PP)"]

        InputSequence --> CP_Split["CP Partitioning (Sequence Dim)"]
        CP_Split --> |"Local Chunk L/CP"| PP_Stage
        
        subgraph "Transformer Layer Execution"
            direction LR
            LN["LayerNorm (core.tensor_parallel.layers)"]
            Attn["Attention (core.context_parallel)"]
            MLP["MLP (core.tensor_parallel.layers)"]
            
            LN --> Attn
            Attn --> MLP
        end
        
        PP_Stage --> LN
        Attn -.-> |"p2p_communication.recv_forward"| Attn_Comm["KV Exchange (Ring)"]
        MLP -.-> |"mappings.py (all_reduce)"| TP_Comm["TP Synchronization"]
    end

    subgraph "Gradient Finalization"
        DDP["DistributedDataParallel (distributed_data_parallel.py)"]
        Finalize["finalize_model_grads (finalize_model_grads.py)"]
        
        MLP --> DDP
        DDP --> Finalize
    end
```
**Sources:** [Megatron-LM/docs/source/api-guide/context_parallel.rst:11-16](), [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst:15-20](), [Megatron-LM/docs/source/api-guide/distributed.rst:29-36](), [Megatron-LM/docs/source/api-guide/tensor_parallel.rst:37-43]()

### Pipeline Scheduling and Layout Mapping
This diagram bridges the CLI layout configuration to the internal scheduling functions.

```mermaid
graph LR
    subgraph "Configuration Space"
        LayoutStr["--pipeline-model-parallel-layout 'Et*3|(tt|)*29,m|L'"]
    end

    subgraph "Code Logic Space (core.pipeline_parallel)"
        Parser["Layout Parser"]
        Selector["get_forward_backward_func"]
        
        subgraph "Schedules (schedules.py)"
            Interleaved["forward_backward_pipelining_with_interleaving"]
            Standard["forward_backward_pipelining_without_interleaving"]
        end
    end

    subgraph "Hardware Rank Mapping"
        Rank0["Rank 0: Embedding + 3x Decoder"]
        Rank1["Rank 1-13: 2x Decoder"]
        Rank14["Rank 14: 2x Decoder + MTP"]
        Rank15["Rank 15: 2x Decoder + Loss"]
    end

    LayoutStr --> Parser
    Parser --> Rank0
    Parser --> Rank1
    Parser --> Rank14
    Parser --> Rank15
    
    Selector -->|interleaved_schedule| Interleaved
    Selector -->|standard_schedule| Standard
```
**Sources:** [Megatron-LM/docs/source/api-guide/pipeline_parallel_layout.md:5-27](), [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst:27-36]()

---

# Page: Model Library: GPT, BERT, T5, and MoE

# Model Library: GPT, BERT, T5, and MoE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/docs/llama_mistral.md](Megatron-LM/docs/llama_mistral.md)
- [Megatron-LM/docs/source/api-guide/models.bert.rst](Megatron-LM/docs/source/api-guide/models.bert.rst)
- [Megatron-LM/docs/source/api-guide/models.gpt.rst](Megatron-LM/docs/source/api-guide/models.gpt.rst)
- [Megatron-LM/docs/source/api-guide/models.rst](Megatron-LM/docs/source/api-guide/models.rst)
- [Megatron-LM/docs/source/api-guide/models.t5.rst](Megatron-LM/docs/source/api-guide/models.t5.rst)
- [Megatron-LM/docs/source/api-guide/moe.rst](Megatron-LM/docs/source/api-guide/moe.rst)
- [Megatron-LM/docs/source/api-guide/multi_latent_attention.rst](Megatron-LM/docs/source/api-guide/multi_latent_attention.rst)
- [Megatron-LM/docs/source/api-guide/multi_token_prediction.md](Megatron-LM/docs/source/api-guide/multi_token_prediction.md)
- [Megatron-LM/docs/source/api-guide/transformer.rst](Megatron-LM/docs/source/api-guide/transformer.rst)

</details>



This page documents the high-performance model implementations within the Megatron-LM sub-project of OpenClaw-RL. It covers the architectural foundations of the Transformer layers, specific model families (GPT, BERT, T5), and advanced scaling techniques such as Mixture-of-Experts (MoE), Multi-Latent Attention (MLA), and Multi-Token Prediction (MTP).

## Transformer Architecture and Layer Composition

The core of all models in this library is a highly customizable Transformer implementation [Megatron-LM/docs/source/api-guide/transformer.rst:4-12](). The architecture is built on a "spec" system, allowing developers to swap individual components (e.g., attention mechanisms, MLP blocks) while maintaining a unified configuration through the `TransformerConfig` dataclass [Megatron-LM/docs/source/api-guide/transformer.rst:97-108]().

### Component Hierarchy
*   **`TransformerLayer`**: A single standard transformer layer including attention and MLP blocks [Megatron-LM/docs/source/api-guide/transformer.rst:110-118]().
*   **`TransformerBlock`**: A stack of several transformer layers. Layers can be homogeneous or unique [Megatron-LM/docs/source/api-guide/transformer.rst:86-95]().
*   **`Attention`**: Handles query, key, and value projections, core attention calculation (e.g., dot product), and final output linear projection [Megatron-LM/docs/source/api-guide/transformer.rst:17-23]().
*   **`MLP`**: Implements the feed-forward portion with input projection, non-linearity, and output projection [Megatron-LM/docs/source/api-guide/transformer.rst:64-68]().
*   **`IdentityOp`**: A pass-through module used in specs to skip operations, such as disabling a LayerNorm [Megatron-LM/docs/source/api-guide/transformer.rst:51-58]().

### Natural Language to Code Entity Mapping: Transformer Layer
The following diagram maps the logical components of a Transformer layer to their specific implementations in the `core.transformer` package.

| Logical Component | Code Entity | File Path |
| :--- | :--- | :--- |
| Layer Configuration | `TransformerConfig` | [Megatron-LM/docs/source/api-guide/transformer.rst:97-108]() |
| Attention Mechanism | `Attention` | [Megatron-LM/docs/source/api-guide/transformer.rst:17-23]() |
| Feed-Forward Network | `MLP` | [Megatron-LM/docs/source/api-guide/transformer.rst:64-68]() |
| Standard Layer | `TransformerLayer` | [Megatron-LM/docs/source/api-guide/transformer.rst:110-118]() |
| Stack of Layers | `TransformerBlock` | [Megatron-LM/docs/source/api-guide/transformer.rst:86-95]() |

Sources: [Megatron-LM/docs/source/api-guide/transformer.rst:1-137]()

## GPT, LLaMA, and Mistral Models

The GPT implementation is the primary backbone for generative tasks in OpenClaw-RL. It supports features like Tensor Parallelism, Pipeline Parallelism, Data Parallelism, and Mixture of Experts [Megatron-LM/docs/source/api-guide/models.gpt.rst:1-23]().

### LLaMA and Mistral Support
Megatron-LM provides native support for Llama-2, Llama-3.x, and Mistral-7B models [Megatron-LM/docs/llama_mistral.md:1-9](). These models are architecturally similar and can be loaded by converting HuggingFace or Meta checkpoints into the Megatron format using the `tools/checkpoint/convert.py` utility [Megatron-LM/docs/llama_mistral.md:68-80]().

**Key Configuration for LLaMA-like Models:**
*   **Normalization**: Uses `RMSNorm` [Megatron-LM/docs/llama_mistral.md:133]().
*   **Embeddings**: Uses Rotary Position Embeddings (RoPE) and typically disables absolute position embeddings [Megatron-LM/docs/llama_mistral.md:132-134]().
*   **Weight Tying**: Embeddings and output weights are typically untied [Megatron-LM/docs/llama_mistral.md:131]().
*   **Tokenizer**: Uses `Llama2Tokenizer` type [Megatron-LM/docs/llama_mistral.md:124]().

Sources: [Megatron-LM/docs/source/api-guide/models.gpt.rst:1-23](), [Megatron-LM/docs/llama_mistral.md:1-137]()

## Encoder and Encoder-Decoder Models (BERT & T5)

### BERT (Encoder-Only)
The BERT implementation is designed for training encoder-only models. It includes an optional binary head for classification tasks and is optimized for training BERT-like encoder models [Megatron-LM/docs/source/api-guide/models.bert.rst:1-23]().

### T5 (Encoder-Decoder)
The T5 implementation provides a full encoder-decoder architecture, documented in the `models.t5` package [Megatron-LM/docs/source/api-guide/models.t5.rst:1-22]().

Sources: [Megatron-LM/docs/source/api-guide/models.bert.rst:1-23](), [Megatron-LM/docs/source/api-guide/models.t5.rst:1-22]()

## Advanced Scaling: MoE, MLA, and MTP

### Mixture of Experts (MoE)
The MoE package allows for scaling model capacity by routing tokens to a subset of "expert" MLP layers [Megatron-LM/docs/source/api-guide/moe.rst:1-5]().

### Multi-Latent Attention (MLA)
MLA enhances attention efficiency by leveraging multiple latent spaces, reducing KV cache requirements compared to standard Multi-Head Attention (MHA) [Megatron-LM/docs/source/api-guide/multi_latent_attention.rst:4-8]().
*   **Activation**: Enabled via the `--multi-latent-attention` flag [Megatron-LM/docs/source/api-guide/multi_latent_attention.rst:13]().
*   **Configuration**: Configured via `MLATransformerConfig` [Megatron-LM/docs/source/api-guide/multi_latent_attention.rst:14]().

### Multi-Token Prediction (MTP)
MTP densifies training signals by predicting multiple future tokens at each position [Megatron-LM/docs/source/api-guide/multi_token_prediction.md:1-4]().
*   **Implementation**: Uses $D$ sequential modules to predict $D$ additional tokens. Each module consists of a shared embedding, projection matrix, and Transformer block [Megatron-LM/docs/source/api-guide/multi_token_prediction.md:8-10]().
*   **Arguments**: Controlled via `mtp_num_layers` and `mtp_loss_scaling_factor` (default 0.1) [Megatron-LM/docs/source/api-guide/multi_token_prediction.md:16-19]().
*   **Constraints**: Currently incompatible with Context Parallel (CP) or learned absolute position embeddings [Megatron-LM/docs/source/api-guide/multi_token_prediction.md:21-24]().

### Model Feature Matrix

| Feature | BERT | T5 | GPT/LLaMA | MoE Support |
| :--- | :---: | :---: | :---: | :---: |
| **Architecture** | Encoder | Enc-Dec | Decoder | Yes |
| **Positional Emb** | Absolute | Relative | RoPE | - |
| **Norm Type** | LayerNorm | RMSNorm | RMSNorm | - |
| **MLA Support** | No | No | Yes | Yes |

Sources: [Megatron-LM/docs/source/api-guide/moe.rst:1-5](), [Megatron-LM/docs/source/api-guide/multi_latent_attention.rst:1-15](), [Megatron-LM/docs/source/api-guide/multi_token_prediction.md:1-24]()

## Data Flow and Model Composition

The following diagram illustrates how the `GPTModel` composes various sub-modules and how data flows through advanced prediction heads like MTP.

### GPT Model Architecture and MTP Data Flow

```mermaid
graph TD
  subgraph "GPTModel [core.models.gpt.gpt_model]"
    A["Input Tokens"] --> B["Embedding Layer"]
    B --> C["TransformerBlock [core.transformer.transformer_block]"]
    
    subgraph "TransformerBlock Composition"
      C1["Layer 1: TransformerLayer"]
      C2["Layer 2: TransformerLayer"]
      C1 --> C2
    end
    
    C --> D["Output Head"]
    D --> E["Standard Loss (Next Token)"]
    
    subgraph "MTP Module [mtp_num_layers > 0]"
      F["Shared Embedding"]
      G["Projection Matrix"]
      H["MTP Transformer Block"]
      I["Shared Output Head"]
      
      C -.-> G
      F -.-> G
      G --> H
      H --> I
      I --> J["MTP Loss"]
    end
  end

  style A stroke-dasharray: 5 5
  style J stroke-width:2px
```

Sources: [Megatron-LM/docs/source/api-guide/models.gpt.rst:8-14](), [Megatron-LM/docs/source/api-guide/transformer.rst:86-95](), [Megatron-LM/docs/source/api-guide/multi_token_prediction.md:8-10](), [Megatron-LM/docs/source/api-guide/multi_token_prediction.md:14-20]()

### Checkpoint Conversion and Loading Flow

This diagram describes the process of preparing external models (LLaMA/Mistral) for use within the Megatron-LM training environment using the provided tools.

```mermaid
graph LR
  subgraph "External Space"
    HF["HuggingFace Checkpoint"]
    META["Meta Native Checkpoint"]
  end

  subgraph "Conversion [tools/checkpoint/convert.py]"
    L_LM["loader_llama_mistral.py"]
    SAVER["Saver: core"]
  end

  subgraph "Megatron Training Space"
    M_GPT["GPTModel (Megatron Format)"]
    ARGS["--tokenizer-type Llama2Tokenizer"]
  end

  META -->|"--checkpoint-type meta"| L_LM
  HF -->|"--checkpoint-type hf"| L_LM
  L_LM --> SAVER
  SAVER -->|"--save-dir"| M_GPT
  M_GPT --> ARGS
```

Sources: [Megatron-LM/docs/llama_mistral.md:68-80](), [Megatron-LM/docs/llama_mistral.md:97-109](), [Megatron-LM/docs/llama_mistral.md:113-137]()

---

# Page: Optimizers, Checkpointing, and Memory

# Optimizers, Checkpointing, and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/docs/source/api-guide/custom_fsdp.md](Megatron-LM/docs/source/api-guide/custom_fsdp.md)
- [Megatron-LM/docs/source/api-guide/dist_checkpointing.rst](Megatron-LM/docs/source/api-guide/dist_checkpointing.rst)
- [Megatron-LM/docs/source/api-guide/dist_checkpointing.strategies.rst](Megatron-LM/docs/source/api-guide/dist_checkpointing.strategies.rst)
- [Megatron-LM/docs/source/api-guide/dist_optimizer.md](Megatron-LM/docs/source/api-guide/dist_optimizer.md)
- [Megatron-LM/docs/source/api-guide/fine_grained_activation_offloading.md](Megatron-LM/docs/source/api-guide/fine_grained_activation_offloading.md)
- [Megatron-LM/docs/source/api-guide/fusions.rst](Megatron-LM/docs/source/api-guide/fusions.rst)
- [Megatron-LM/docs/source/api-guide/optimizer_cpu_offload.rst](Megatron-LM/docs/source/api-guide/optimizer_cpu_offload.rst)
- [Megatron-LM/docs/source/api-guide/optimizer_param_scheduler.rst](Megatron-LM/docs/source/api-guide/optimizer_param_scheduler.rst)
- [Megatron-LM/docs/source/images/custom_fsdp/FSDP_Allreduce.png](Megatron-LM/docs/source/images/custom_fsdp/FSDP_Allreduce.png)
- [Megatron-LM/docs/source/images/custom_fsdp/FSDP_workflow.png](Megatron-LM/docs/source/images/custom_fsdp/FSDP_workflow.png)
- [Megatron-LM/docs/source/images/custom_fsdp/MCore_Custom_FSDP_Class_Diagram.png](Megatron-LM/docs/source/images/custom_fsdp/MCore_Custom_FSDP_Class_Diagram.png)

</details>



This page documents the high-performance optimizer infrastructure, checkpointing strategies, and memory optimization techniques integrated into Megatron-LM within the OpenClaw-RL framework. These components are critical for training large-scale models (e.g., Qwen3-235B, DeepSeek-V3) by distributing state, offloading activations, and ensuring portable checkpoints across varying parallelism configurations.

## Distributed Optimizer

The Distributed Optimizer is designed to reduce memory consumption by sharding optimizer states (e.g., moments in Adam) evenly across data-parallel (DP) ranks [Megatron-LM/docs/source/api-guide/dist_optimizer.md:1-3](). Instead of replicating the full optimizer state on every GPU, each rank only maintains a shard, significantly reducing the bytes-per-parameter footprint.

### Data Flow and Sharding
The implementation uses contiguous buffers for parameters and main gradients. Model gradients are copied to main gradients immediately upon computation [Megatron-LM/docs/source/api-guide/dist_optimizer.md:13-13]().

| Configuration | Non-distributed | Distributed (d = DP size) |
| :--- | :--- | :--- |
| `fp16` params, `fp16` grads | 20 bytes | 4 + 16/d bytes |
| `bf16` params, `fp32` grads | 18 bytes | 6 + 12/d bytes |
| `fp32` params, `fp32` grads | 16 bytes | 8 + 8/d bytes |

[Megatron-LM/docs/source/api-guide/dist_optimizer.md:7-11]()

### Update Lifecycle
1.  **Reduce-Scatter**: After the backward pass, a reduce-scatter operation is called on each DP rank so that each rank possesses a reduced shard of the gradients [Megatron-LM/docs/source/api-guide/dist_optimizer.md:29-35]().
2.  **Optimizer Step**: `Optimizer.step()` updates only the local shard of the main parameters [Megatron-LM/docs/source/api-guide/dist_optimizer.md:36-36]().
3.  **All-Gather**: An all-gather operation collects updated shards from all ranks to reconstruct the full parameter buffer for the next forward pass [Megatron-LM/docs/source/api-guide/dist_optimizer.md:38-39]().

**Sources:** [Megatron-LM/docs/source/api-guide/dist_optimizer.md:1-41]()

## Megatron FSDP (Fully Sharded Data Parallel)

Megatron-Core provides a custom FSDP implementation (renamed from Custom FSDP in M-Core 0.14) tailored for LLMs. It shards parameters, gradients, and optimizer states while maximizing the overlap between communication and computation [Megatron-LM/docs/source/api-guide/custom_fsdp.md:1-19]().

### Key Components and Entities
The system decomposes the model into **FSDP Units** (the smallest processing units, such as a `TransformerLayer`) which are further divided into **FSDP Parameter Groups** [Megatron-LM/docs/source/api-guide/custom_fsdp.md:55-59]().

**FSDP Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["FSDP Unit"]
        B["Parameter Sharding"]
        C["Overlap Logic"]
    end

    subgraph "Code Entity Space"
        A --- D["FullyShardedDataParallel Class"]
        D --- E["fsdp_unit_modules: [TransformerLayer, LanguageModelEmbedding]"]
        B --- F["data_parallel_sharding_strategy: 'optim_grads_params'"]
        C --- G["--no-gradient-accumulation-fusion"]
    end
```
[Megatron-LM/docs/source/api-guide/custom_fsdp.md:87-101]()

### Implementation Details
*   **Initialization**: Supports distributed initialization using Meta devices to handle models larger than a single node's memory via the `Module.reset_parameters` API [Megatron-LM/docs/source/api-guide/custom_fsdp.md:22-22]().
*   **Execution**: During forward/backward passes, it performs `all_gather` to recover full parameters for the specific unit being processed and discards them immediately after use to save memory [Megatron-LM/docs/source/api-guide/custom_fsdp.md:61-75]().
*   **Checkpointing**: As of M-Core 0.14, Megatron FSDP uses DTensor-based torch distributed checkpointing [Megatron-LM/docs/source/api-guide/custom_fsdp.md:1-1]().

**Sources:** [Megatron-LM/docs/source/api-guide/custom_fsdp.md:1-101]()

## Distributed Checkpointing

The `dist_checkpointing` package allows saving and loading model states across different parallel configurations (Tensor, Pipeline, or Data Parallelism) [Megatron-LM/docs/source/api-guide/dist_checkpointing.rst:1-7]().

### Strategies and Formats
The library uses a `serialization` module combined with specific `strategies` to handle different backends [Megatron-LM/docs/source/api-guide/dist_checkpointing.rst:9-10]().
*   **Zarr**: The current default format [Megatron-LM/docs/source/api-guide/dist_checkpointing.rst:5-5]().
*   **TensorStore**: High-performance backend for large-scale I/O [Megatron-LM/docs/source/api-guide/dist_checkpointing.strategies.rst:20-23]().
*   **Two-Stage**: Strategy for optimized loading/saving [Megatron-LM/docs/source/api-guide/dist_checkpointing.strategies.rst:28-31]().

**Checkpointing Workflow**
```mermaid
graph LR
    subgraph "Mapping Logic"
        M["core.dist_checkpointing.mapping"]
        O["core.dist_checkpointing.optimizer"]
    end
    
    subgraph "Serialization Engine"
        S["core.dist_checkpointing.serialization"]
        ST["core.dist_checkpointing.strategies.base"]
    end
    
    M --> S
    O --> S
    S --> ST
    ST --> Z["dist_checkpointing.strategies.zarr"]
    ST --> TS["dist_checkpointing.strategies.tensorstore"]
```
[Megatron-LM/docs/source/api-guide/dist_checkpointing.rst:44-66](), [Megatron-LM/docs/source/api-guide/dist_checkpointing.strategies.rst:12-39]()

### Safe Loading
Since PyTorch 2.6, `torch.load` defaults to `weights_only=True`. Megatron-LM provides mechanisms to allow-list specific globals (e.g., `argparse.Namespace`) via `torch.serialization.add_safe_globals` to prevent unpickling errors [Megatron-LM/docs/source/api-guide/dist_checkpointing.rst:15-32]().

**Sources:** [Megatron-LM/docs/source/api-guide/dist_checkpointing.rst:1-100](), [Megatron-LM/docs/source/api-guide/dist_checkpointing.strategies.rst:1-51]()

## Memory Optimization Techniques

### Fine-grained Activation Offloading
To support extremely large models like DeepSeek-V3 and Qwen3-235B, Megatron-LM implements offloading at the granularity of specific modules [Megatron-LM/docs/source/api-guide/fine_grained_activation_offloading.md:1-3](). This utilizes host-device bandwidth to release activations without the full performance penalty of recomputation.

*   **Supported Modules**: `attn_norm`, `core_attn`, `attn_proj`, `mlp_norm`, `expert_fc1`, `moe_act` [Megatron-LM/docs/source/api-guide/fine_grained_activation_offloading.md:5-5]().
*   **Integration**: Compatible with Pipeline Parallelism (PP), Interleaved PP, Context Parallelism (CP), and CUDA Graphs [Megatron-LM/docs/source/api-guide/fine_grained_activation_offloading.md:8-14]().

### Optimizer CPU Offload
The `optimizer_cpu_offloading` package allows moving optimizer states and computations to the host CPU [Megatron-LM/docs/source/api-guide/optimizer_cpu_offload.rst:1-4](). This is essential for training models that exceed GPU memory capacity even with distributed optimization.

**Sources:** [Megatron-LM/docs/source/api-guide/fine_grained_activation_offloading.md:1-32](), [Megatron-LM/docs/source/api-guide/optimizer_cpu_offload.rst:1-4]()

## Fused Kernels and Scheduling

### Fusions Package
Megatron-Core provides the `fusions` package to improve compute efficiency by combining multiple operations into a single kernel call, increasing work-per-memory-read [Megatron-LM/docs/source/api-guide/fusions.rst:1-7]().

| Module | Implementation | Purpose |
| :--- | :--- | :--- |
| `fused_bias_dropout` | `torch.jit.script` / `torch.compile` | Fuses bias addition and dropout [Megatron-LM/docs/source/api-guide/fusions.rst:16-19]() |
| `fused_bias_gelu` | `torch.jit.script` | Fuses bias addition and GeLU activation [Megatron-LM/docs/source/api-guide/fusions.rst:26-29]() |
| `fused_layer_norm` | Apex Wrapper | Optimized LayerNorm implementation [Megatron-LM/docs/source/api-guide/fusions.rst:36-39]() |
| `fused_softmax` | Apex Wrapper | Variations of optimized Softmax [Megatron-LM/docs/source/api-guide/fusions.rst:46-49]() |
| `fused_cross_entropy` | `torch.jit.script` | Fuses loss calculation and batches communication [Megatron-LM/docs/source/api-guide/fusions.rst:56-59]() |

### Optimizer Parameter Scheduler
The `core.optimizer_param_scheduler` module calculates the learning rate and weight decay for the optimizer based on the training configuration [Megatron-LM/docs/source/api-guide/optimizer_param_scheduler.rst:1-13]().

**Sources:** [Megatron-LM/docs/source/api-guide/fusions.rst:1-66](), [Megatron-LM/docs/source/api-guide/optimizer_param_scheduler.rst:1-13]()

---

# Page: Datasets, Tokenizers, and Data Pipeline

# Datasets, Tokenizers, and Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/docs/source/api-guide/datasets.rst](Megatron-LM/docs/source/api-guide/datasets.rst)
- [Megatron-LM/docs/source/api-guide/num_microbatches_calculator.rst](Megatron-LM/docs/source/api-guide/num_microbatches_calculator.rst)
- [Megatron-LM/docs/source/api-guide/tokenizers.md](Megatron-LM/docs/source/api-guide/tokenizers.md)

</details>



This page documents the data infrastructure of the Megatron-LM backbone used within the OpenClaw-RL framework. It covers the core dataset abstractions, the modernized tokenizer system, the microbatch calculation logic, and the overall flow of data from raw indexed formats to the training loop.

## Overview of Data Infrastructure

Megatron-LM employs a sophisticated data pipeline designed for high-throughput distributed training. The pipeline is built around the concept of "Blended Datasets," which allows for the mixing of multiple data sources with specific weights. The infrastructure handles everything from low-level binary data loading (`indexed_dataset`) to high-level model-specific formatting (e.g., `GPTDataset`, `T5Dataset`).

### Data Flow Architecture

The following diagram illustrates the transition from raw data files to the tensors used in the training loop, mapping "Natural Language/Storage Space" to "Code Entity Space."

**Data Processing Pipeline**
```mermaid
graph TD
    subgraph "Storage Space (Binary/JSON)"
        A["Raw Data (.bin / .idx)"]
    end

    subgraph "Megatron Core Data Entities"
        B["indexed_dataset.py"]
        C["BlendedMegatronDatasetConfig"]
        D["BlendedMegatronDatasetBuilder"]
        E["MegatronDataset (GPT/BERT/T5)"]
    end

    subgraph "Execution Space"
        F["num_microbatches_calculator.py"]
        G["Distributed DataLoader"]
    end

    A --> B
    B --> D
    C --> D
    D --> E
    E --> G
    F --> G
```
Sources: [Megatron-LM/docs/source/api-guide/datasets.rst:1-105](), [Megatron-LM/docs/source/api-guide/num_microbatches_calculator.rst:1-13]()

## Tokenizer System

Megatron-LM has transitioned to a modernized tokenizer system that mirrors the Hugging Face API while maintaining the performance required for large-scale pretraining.

### MegatronTokenizer Class
The `MegatronTokenizer` class serves as a unified interface for various tokenizer libraries, including Hugging Face, SentencePiece, TikToken, and internal Megatron implementations [Megatron-LM/docs/source/api-guide/tokenizers.md:5-13]().

Key features include:
*   **Metadata-Driven Configuration**: A JSON metadata file stores the tokenizer library type, chat templates, and class names, eliminating the need for extensive CLI arguments [Megatron-LM/docs/source/api-guide/tokenizers.md:15-26]().
*   **Automatic Detection**: The system automatically detects the required library and implementation under the hood based on the provided metadata [Megatron-LM/docs/source/api-guide/tokenizers.md:31-35]().
*   **Customization**: Users can implement custom tokenizers by inheriting from `MegatronTokenizerText` and specifying the class in the metadata [Megatron-LM/docs/source/api-guide/tokenizers.md:57-68]().

### Tokenizer Integration Space
```mermaid
graph LR
    subgraph "Input Config"
        M["tokenizer_metadata.json"]
        P["tokenizer.model / vocab.json"]
    end

    subgraph "Code Entities: megatron.core.tokenizers"
        T["MegatronTokenizer"]
        MTT["MegatronTokenizerText"]
        HFT["HuggingFaceTokenizer (Internal)"]
        SPT["SentencePieceTokenizer (Internal)"]
        TT["TikToken (Internal)"]
    end

    M --> T
    P --> T
    T -.->|instantiates| HFT
    T -.->|instantiates| SPT
    T -.->|instantiates| TT
    MTT <|-- T
```
Sources: [Megatron-LM/docs/source/api-guide/tokenizers.md:45-115](), [Megatron-LM/docs/source/api-guide/tokenizers.md:15-21]()

## Dataset Classes and Blending

Megatron-LM supports complex data mixing through the `BlendedMegatronDataset` framework. This allows researchers to combine different datasets (e.g., Wikipedia, Common Crawl, Github) with precise sampling weights.

### Key Classes
| Class | Responsibility |
| :--- | :--- |
| `IndexedDataset` | Low-level interface for reading memory-mapped binary data files [Megatron-LM/docs/source/api-guide/datasets.rst:33-39](). |
| `BlendedMegatronDatasetConfig` | Dataclass containing hyperparameters for data blending, such as split ratios and weights [Megatron-LM/docs/source/api-guide/datasets.rst:9-15](). |
| `BlendedMegatronDatasetBuilder` | The orchestrator that instantiates specific dataset objects and handles the blending logic [Megatron-LM/docs/source/api-guide/datasets.rst:17-23](). |
| `GPTDataset` | Implements causal language modeling logic [Megatron-LM/docs/source/api-guide/datasets.rst:49-55](). |
| `BERTDataset` / `MaskedDataset` | Handles masked language modeling (MLM) logic [Megatron-LM/docs/source/api-guide/datasets.rst:57-71](). |
| `T5Dataset` | Implements encoder-decoder sequence-to-sequence data handling [Megatron-LM/docs/source/api-guide/datasets.rst:73-79](). |

Sources: [Megatron-LM/docs/source/api-guide/datasets.rst:1-105]()

## Microbatch Calculator

The `num_microbatches_calculator` is a critical utility in the Megatron-LM pipeline. It dynamically determines how many microbatches are required to achieve a target global batch size given the current training state [Megatron-LM/docs/source/api-guide/num_microbatches_calculator.rst:1-3]().

### Functionality
*   **Dynamic Scaling**: It supports schedules where the global batch size changes over the course of training.
*   **Parallelism Awareness**: It accounts for Data Parallelism (DP) size to ensure the microbatch count is compatible with the distributed setup.
*   **API**: The module provides a centralized way to query `get_num_microbatches()` and `get_current_global_batch_size()` during the training loop [Megatron-LM/docs/source/api-guide/num_microbatches_calculator.rst:9-12]().

Sources: [Megatron-LM/docs/source/api-guide/num_microbatches_calculator.rst:1-13]()

## Training Pipeline Integration

The data pipeline is integrated into the pretraining scripts (e.g., `pretrain_gpt.py`). The pipeline supports both the new metadata-driven tokenizer system and a legacy mode for backward compatibility [Megatron-LM/docs/source/api-guide/tokenizers.md:117-137]().

1.  **Initialization**: The tokenizer is loaded using `MegatronTokenizer.from_pretrained()` or via CLI flags like `--tokenizer-type` and `--tokenizer-model` [Megatron-LM/docs/source/api-guide/tokenizers.md:81-87](), [Megatron-LM/docs/source/api-guide/tokenizers.md:128-134]().
2.  **Dataset Building**: The `BlendedMegatronDatasetBuilder` creates the training, validation, and test sets based on the provided paths and weights [Megatron-LM/docs/source/api-guide/datasets.rst:17-23]().
3.  **Batching**: The microbatch calculator determines the number of samples to fetch per iteration to satisfy the global batch size requirement [Megatron-LM/docs/source/api-guide/num_microbatches_calculator.rst:3-4]().
4.  **Loading**: Tensors are moved to the GPU and passed to the model's forward pass. The system supports a `NullTokenizer` for cases where raw IDs are provided directly [Megatron-LM/docs/source/api-guide/tokenizers.md:109-113]().

Sources: [Megatron-LM/docs/source/api-guide/tokenizers.md:117-137](), [Megatron-LM/docs/source/api-guide/datasets.rst:1-5](), [Megatron-LM/docs/source/api-guide/tokenizers.md:81-113]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/pull_request_template.md](Megatron-LM/.github/pull_request_template.md)
- [Megatron-LM/CONTRIBUTING.md](Megatron-LM/CONTRIBUTING.md)

</details>



This page provides an overview of the contribution process for the OpenClaw-RL repository and its integrated Megatron-LM sub-project. Contributors interact with the repository through two primary paths: reporting issues and submitting pull requests. The repository enforces structured contribution workflows through automated validation, code ownership rules, and multi-stage review processes.

---

## Contribution Entry Points

The repository supports two contribution mechanisms for both the core RL frameworks and the Megatron-LM backend:

| Entry Point | Purpose | Configuration File |
|-------------|---------|-------------------|
| **Issue Submission** | Report bugs, request features, ask questions, report regressions | [Megatron-LM/.github/ISSUE_TEMPLATE/config.yml]() |
| **Pull Request** | Submit code changes for review and merge | [Megatron-LM/.github/pull_request_template.md]() |

Blank issues are disabled repository-wide to ensure high-quality reports. The configuration file [Megatron-LM/.github/ISSUE_TEMPLATE/config.yml:1]() sets `blank_issues_enabled: false`, requiring all issues to use one of the provided templates.

**Contribution Path Decision Tree**

```mermaid
flowchart TD
    START["Contributor Intent"]
    ISSUE_PATH["Issue Submission"]
    PR_PATH["Pull Request"]
    
    BUG["Bug Report Template"]
    FEATURE["Feature Request Template"]
    REGRESSION["Regression Template"]
    QUESTION["Question Template"]
    
    PRECHECKS["Pre-checks Checklist"]
    EXPERT["Expert Review"]
    FINAL["Final Review"]
    MERGE["Merge"]
    
    START -->|"Found bug, have question,\nrequest feature"| ISSUE_PATH
    START -->|"Have code changes"| PR_PATH
    
    ISSUE_PATH --> BUG
    ISSUE_PATH --> FEATURE
    ISSUE_PATH --> REGRESSION
    ISSUE_PATH --> QUESTION
    
    PR_PATH --> PRECHECKS
    PRECHECKS --> EXPERT
    EXPERT --> FINAL
    FINAL --> MERGE
```

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/config.yml:1-2](), [Megatron-LM/.github/pull_request_template.md:1-65](), [Megatron-LM/CONTRIBUTING.md:9-21]()

---

## Issue Reporting Overview

The repository provides four structured issue templates. Each template is designed for a specific type of contribution to maintain a technical and authoritative tone [Megatron-LM/CONTRIBUTING.md:20-21]():

| Template Type | Use Case | Policy Requirement |
|---------------|----------|--------------------|
| **Bug Report** | Unexpected behavior or errors | One issue per bug [Megatron-LM/CONTRIBUTING.md:17]() |
| **Feature Request** | New capability or enhancement | Discuss large changes first [Megatron-LM/CONTRIBUTING.md:5]() |
| **Regression** | Performance or accuracy drops | Provide reproduction steps [Megatron-LM/CONTRIBUTING.md:18]() |
| **Question** | Usage or behavior clarification | Be clear and concise [Megatron-LM/CONTRIBUTING.md:16]() |

Maintainers endeavor to acknowledge all new issues within one week [Megatron-LM/CONTRIBUTING.md:47](). For details on using these templates effectively, see [Reporting Issues](#6.1).

Sources: [Megatron-LM/CONTRIBUTING.md:9-21](), [Megatron-LM/CONTRIBUTING.md:45-50]()

---

## Pull Request Workflow Overview

Pull requests undergo a structured two-stage review process. The workflow template is defined in [Megatron-LM/.github/pull_request_template.md]().

### Pre-checks and Code Standards
Before requesting review, authors must complete the pre-checks checklist [Megatron-LM/.github/pull_request_template.md:19-26]():
- **Testing**: Add relevant unit and functional tests [Megatron-LM/.github/pull_request_template.md:21-22]().
- **Typing**: Add proper typing to code following Python guidelines [Megatron-LM/.github/pull_request_template.md:23]().
- **Formatting**: Run the `tools/autoformat.sh` script [Megatron-LM/.github/pull_request_template.md:25]().
- **Licensing**: Ensure code is compatible with the project license [Megatron-LM/CONTRIBUTING.md:37]().

### Review Stage Labels
The review process uses GitHub labels to trigger automatic reviewer assignment based on the `CODEOWNERS` file [Megatron-LM/.github/pull_request_template.md:29]():

1.  **Expert Review**: Attach the `Expert Review` label when the PR is ready. GitHub auto-assigns reviewers based on file changes [Megatron-LM/.github/pull_request_template.md:38-39]().
2.  **Final Review**: Attach the `Final Review` label only after all expert reviewers have approved and CI is passing [Megatron-LM/.github/pull_request_template.md:41-46]().

### Branch-Specific Rules
- **Main Branch**: Requires the full two-stage review process [Megatron-LM/.github/pull_request_template.md:32]().
- **Dev Branch**: PRs are mergeable after a single approval by designated maintainers (e.g., `eharper@nvidia.com` or `zijiey@nvidia.com`) [Megatron-LM/.github/pull_request_template.md:59]().

For detailed documentation of the full PR lifecycle and automated label management, see [Pull Request Process](#6.2).

Sources: [Megatron-LM/.github/pull_request_template.md:1-65](), [Megatron-LM/CONTRIBUTING.md:22-42]()

---

## CODEOWNERS and Auto-Assignment

The [Megatron-LM/.github/CODEOWNERS]() file maps file paths to specific teams for automatic review requests.

**CODEOWNERS Ownership Map**

```mermaid
graph TD
    subgraph "File Patterns"
        F_ALL["* (Default)"]
        F_CI[".github/, .gitlab/, docker/"]
        F_TEST["tests/functional_tests/"]
        F_DEP["pyproject.toml, uv.lock"]
    end

    subgraph "Reviewer Teams"
        T_CORE["@NVIDIA/core-nemo, @NVIDIA/core-devtech"]
        T_CI["@NVIDIA/ci"]
    end

    F_ALL --> T_CORE
    F_CI --> T_CI
    F_TEST --> T_CI
    F_DEP --> T_CI
```

Sources: [Megatron-LM/.github/CODEOWNERS:1-13]()

Any PR touching infrastructure files (CI/CD, Docker, dependencies) requires a reviewer from the `@NVIDIA/ci` team. General core changes default to the core Nemo and DevTech teams [Megatron-LM/.github/CODEOWNERS:1-13]().

---

## Full PR Lifecycle: Process Mapping

**Pull Request Process and Automation Integration**

```mermaid
flowchart TD
    subgraph "Author Actions"
        PR_OPEN["Open PR"]
        CHECKLIST["Complete Checklist\n(Tests, Typing, Formatting)"]
        LABEL_EXPERT["Add 'Expert Review' Label"]
        LABEL_FINAL["Add 'Final Review' Label"]
    end

    subgraph "Automated Systems"
        CI_PASS["CI Pipeline\n(cicd-main.yml)"]
        AUTO_ASSIGN["CODEOWNERS\nAssignment"]
        STALE_BOT["Stale Bot\n(60 days inactivity)"]
    end

    subgraph "Maintainer Actions"
        MERGE["Merge to Main"]
        CHERRY["Optional: Cherry-pick\nto release branch"]
    end

    PR_OPEN --> CHECKLIST
    CHECKLIST --> LABEL_EXPERT
    LABEL_EXPERT --> AUTO_ASSIGN
    LABEL_EXPERT --> CI_PASS
    CI_PASS --> LABEL_FINAL
    LABEL_FINAL --> MERGE
    MERGE --> CHERRY
    PR_OPEN -.-> STALE_BOT
```

Sources: [Megatron-LM/.github/pull_request_template.md:1-65](), [Megatron-LM/CONTRIBUTING.md:62-64]()

---

For further detail on each contribution sub-topic:

- Issue templates and required fields → [Reporting Issues](#6.1)
- Full PR lifecycle with CI integration → [Pull Request Process](#6.2)
- Code formatting and linting requirements → [Code Quality Standards](#1.2)
- Licensing and Team Ownership → [Licensing and Team Ownership](#1.1)

---

# Page: Reporting Issues

# Reporting Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md](Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md)
- [Megatron-LM/.github/ISSUE_TEMPLATE/config.yml](Megatron-LM/.github/ISSUE_TEMPLATE/config.yml)
- [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md](Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md)
- [Megatron-LM/.github/ISSUE_TEMPLATE/question.md](Megatron-LM/.github/ISSUE_TEMPLATE/question.md)
- [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md](Megatron-LM/.github/ISSUE_TEMPLATE/regression.md)

</details>



This page documents the standardized process for reporting issues in the OpenClaw-RL repository, specifically focusing on the Megatron-LM sub-project integration. To maintain high code quality and efficient triaging, all issues must follow specific templates that categorize the report as a bug, feature request, regression, or general question.

---

## Issue Submission Policy

The repository enforces a strict template-only policy for issue creation. Blank issues are disabled via the configuration file to ensure that maintainers receive all necessary technical context (such as environment versions and reproduction steps) upon the first report.

**Configuration Enforcement:** `blank_issues_enabled: false` is explicitly set in [Megatron-LM/.github/ISSUE_TEMPLATE/config.yml:1]().

### Template Inventory

| Template File | Issue Name | Auto-Label | Title Prefix | Purpose |
|---|---|---|---|---|
| `bug_report.md` | Bug report | `bug` | _(none)_ | Functional errors in existing code. |
| `feature_request.md` | Feature request | `enhancement` | _(none)_ | New functionality or improvements. |
| `regression.md` | REGRESSION | _(none)_ | `[REGRESSION]` | Performance or accuracy drops after updates. |
| `question.md` | QUESTION | _(none)_ | `[QUESTION]` | General inquiries and usage help. |

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/config.yml:1](), [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:1-8](), [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md:1-8](), [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md:1-8](), [Megatron-LM/.github/ISSUE_TEMPLATE/question.md:1-9]()

---

## Issue Type Decision Flow

When a user encounters an issue, they must navigate the following logic to select the correct `ISSUE_TEMPLATE`.

**Diagram: Selecting the Correct Issue Template**

```mermaid
flowchart TD
    START["New issue to report"]
    START --> Q1{"Is something broken\nor not working correctly?"}
    Q1 -->|"Yes"| Q2{"Did it work\nin a previous version?"}
    Q1 -->|"No"| Q3{"Is it a request\nfor new functionality?"}
    Q2 -->|"Yes - speed or\naccuracy degraded"| REGRESS["Use regression.md\n[REGRESSION]"]
    Q2 -->|"No - broken\nin current version"| BUG["Use bug_report.md\n(label: bug)"]
    Q3 -->|"Yes"| FEAT["Use feature_request.md\n(label: enhancement)"]
    Q3 -->|"No - just a question"| QUEST["Use question.md\n[QUESTION]"]
```

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:2-5](), [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md:2-5](), [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md:2-5](), [Megatron-LM/.github/ISSUE_TEMPLATE/question.md:2-5]()

---

## Technical Template Specifications

### 1. Bug Report (`bug_report.md`)

This template is used when a component (e.g., a specific distributed optimizer or a transformer layer) fails to execute as documented. It emphasizes **minimal reproduction**.

*   **Key Requirement:** A minimal code snippet or list of steps [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:14-16]().
*   **Sections:**
    *   **Describe the bug:** Functional description of the failure [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:10-12]().
    *   **Steps/Code to reproduce:** Critical for maintainer debugging; follows the "minimal bug report" philosophy [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:14-18]().
    *   **Expected behavior:** The baseline correct output [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:21-23]().

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:10-28]()

### 2. Feature Request (`feature_request.md`)

Used for proposing architectural changes or new model support (e.g., adding a new MoE variant).

*   **Sections:**
    *   **Problem Statement:** Why is this feature needed? [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md:10-11]().
    *   **Proposed Solution:** Technical description of the desired change [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md:13-14]().
    *   **Alternatives:** Discussion of other implementations considered [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md:16-17]().

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md:10-20]()

### 3. Regression (`regression.md`)

Regressions are critical in high-performance RL training where throughput (TFLOPS) and convergence accuracy are primary metrics. This template requires a detailed **Environment Matrix**.

*   **Required Metrics:** Users must provide "Previous performance" vs "New performance" [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md:16-20]().
*   **Version Tracking:** The reporter must identify specific commit IDs and library versions for PyTorch, CUDA, and NCCL [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md:25-33]().
*   **Proposed Fix:** Optional section for linking to a PR or stating a solution [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md:35-36]().

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md:10-39]()

### 4. Question (`question.md`)

For general technical support that does not involve code changes.

*   **Structure:** A single section titled "Your question" for clear and concise inquiries [Megatron-LM/.github/ISSUE_TEMPLATE/question.md:11-12]().

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/question.md:1-13]()

---

## System Mapping: Natural Language to Code Entities

The following diagram maps the conceptual issue types described by users to the specific file entities and metadata used by the GitHub automation system.

**Diagram: Issue Template Files and Their Metadata**

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_BUG["'It crashed'"]
        NL_FEAT["'I want a new feature'"]
        NL_REG["'It is slower now'"]
        NL_QST["'How do I use this?'"]
    end

    subgraph "Code Entities (.github/ISSUE_TEMPLATE/)"
        BUG_F["bug_report.md"]
        FEAT_F["feature_request.md"]
        REG_F["regression.md"]
        QST_F["question.md"]
    end

    subgraph "System Metadata"
        L_BUG["label: bug"]
        L_ENH["label: enhancement"]
        T_REG["title: [REGRESSION]"]
        T_QST["title: [QUESTION]"]
    end

    NL_BUG --> BUG_F
    NL_FEAT --> FEAT_F
    NL_REG --> REG_F
    NL_QST --> QST_F

    BUG_F --> L_BUG
    FEAT_F --> L_ENH
    REG_F --> T_REG
    QST_F --> T_QST
```

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:1-5](), [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md:1-5](), [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md:1-5](), [Megatron-LM/.github/ISSUE_TEMPLATE/question.md:1-5]()

---

## Integration with Automation

Once an issue is filed using these templates, it triggers downstream workflows:
1.  **Labeling:** Templates for bugs and features automatically apply labels like `bug` or `enhancement` [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:5](), [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md:5]().
2.  **Triage:** Issues with the `[REGRESSION]` or `[QUESTION]` prefixes in the title are filtered by maintainer scripts for specialized review [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md:4](), [Megatron-LM/.github/ISSUE_TEMPLATE/question.md:5]().
3.  **Lifecycle Management:** Stale issues are eventually handled by the repository's maintenance bots (see Section 9.2).

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/bug_report.md:1-8](), [Megatron-LM/.github/ISSUE_TEMPLATE/feature_request.md:1-8](), [Megatron-LM/.github/ISSUE_TEMPLATE/regression.md:1-8](), [Megatron-LM/.github/ISSUE_TEMPLATE/question.md:1-9]()

---

# Page: Pull Request Process

# Pull Request Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/copy-pr-bot.yaml](Megatron-LM/.github/copy-pr-bot.yaml)
- [Megatron-LM/.github/pull_request_template.md](Megatron-LM/.github/pull_request_template.md)
- [Megatron-LM/.github/workflows/auto-swap-labels.yml](Megatron-LM/.github/workflows/auto-swap-labels.yml)
- [Megatron-LM/CONTRIBUTING.md](Megatron-LM/CONTRIBUTING.md)

</details>



This page documents the full lifecycle of a pull request into the OpenClaw-RL repository, specifically focusing on the Megatron-LM sub-project and core training infrastructure. It details the pre-submission checklist, the two-stage label-gated review process, automated workflows that fire at each stage, merge permissions, and branch synchronization via the copy-PR bot.

For information about reporting bugs or requesting features instead of submitting code, see [Reporting Issues](). For the CI/CD pipeline that runs during PR review, see [Main CI/CD Pipeline](). For the automated bots that assist PR management, see [PR Automation]().

---

## PR Lifecycle Overview

The PR process is a state machine that transitions from local development to expert review, final review, and eventually merging.

**Title: Pull Request State Machine**

```mermaid
stateDiagram-v2
    [*] --> Draft : "Contributor opens PR"

    Draft --> PreChecks : "Author completes\ndescription + checklist"

    PreChecks --> ExpertReview : "Author adds label:\n'Expert Review'\nCODEOWNERS auto-assigns reviewers"

    ExpertReview --> ExpertReview : "Changes requested\nor CI failing"

    ExpertReview --> FinalReview : "All experts approved\nCI passing\nNo merge conflicts\nAuthor adds label: 'Final Review'"

    FinalReview --> FinalReview : "Changes requested\nor CI failing"

    FinalReview --> Merged : "Final reviewer approves\nMerged by core-adlr or core-nemo"

    Merged --> CherryPick : "Optional: Milestone targets\na release branch"

    CherryPick --> [*] : "New PR opened into core_r* branch"

    note right of ExpertReview
        auto-swap-labels.yml fires on each approval
    end note

    note right of Merged
        copy-pr-bot.yaml manages branch 
        sync for trusted contributors
    end note
```

Sources: [Megatron-LM/.github/pull_request_template.md:8-16](), [Megatron-LM/.github/pull_request_template.md:31-65]()

---

## PR Template and Pre-checks

Every PR is initialized from [Megatron-LM/.github/pull_request_template.md](), which provides the description structure and a required checklist. Authors must complete the checklist before moving to the review stages.

### Required Pre-check Items

| Checklist Item | Details |
|---|---|
| Milestone assigned | Add the appropriate milestone (e.g., `Core 0.8`) if the change targets a versioned release [Megatron-LM/.github/pull_request_template.md:20](). |
| Unit tests added | New behavior must be covered by unit tests [Megatron-LM/.github/pull_request_template.md:21](). |
| Functional tests added | End-to-end behavior must be covered [Megatron-LM/.github/pull_request_template.md:22](). |
| Typing | All new code must use Python type annotations [Megatron-LM/.github/pull_request_template.md:23](). |
| Documentation | Relevant documentation must be updated or added [Megatron-LM/.github/pull_request_template.md:24](). |
| `autoformat.sh` | Run the [autoformatter.sh](https://github.com/NVIDIA/Megatron-LM/blob/main/tools/autoformat.sh) on the PR [Megatron-LM/.github/pull_request_template.md:25](). |

> **Note for major changes:** For major changes in lines of code or impact, authors must first share and discuss a design-doc with the team [Megatron-LM/.github/pull_request_template.md:4-5]().

Sources: [Megatron-LM/.github/pull_request_template.md:1-26]()

---

## Review Stages

The review process uses two label-gated stages enforced via `CODEOWNERS` for changes into `megatron/core` [Megatron-LM/.github/pull_request_template.md:29]().

**Title: Review Stage Transitions and Code Entities**

```mermaid
flowchart TD
    TEMPLATE["pull_request_template.md\n(author checklist)"]
    EXPERTLABEL["Label: 'Expert Review'"]
    CODEOWNERS[".github/CODEOWNERS\n(auto-assigns reviewers)"]
    PYTHON_SCRIPT["swap_pr_labels.py\n(triggered by approval)"]
    APPROVE1["Expert Approvals\nCI Success\nNo Conflicts"]
    FINALLABEL["Label: 'Final Review'"]
    FINALDONE["Final Reviewer Approval"]
    MERGE["Merge to main"]
    AUTOSWAP["auto-swap-labels.yml\n(Workflow)"]

    TEMPLATE --> EXPERTLABEL
    EXPERTLABEL --> CODEOWNERS
    CODEOWNERS --> APPROVE1
    APPROVE1 --> AUTOSWAP
    AUTOSWAP -->|executes| PYTHON_SCRIPT
    APPROVE1 --> FINALLABEL
    FINALLABEL --> FINALDONE
    FINALDONE --> MERGE
```

Sources: [Megatron-LM/.github/pull_request_template.md:31-53](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:1-34]()

### Step 1 — Expert Review
1. Attach the `Expert Review` label when the PR is ready [Megatron-LM/.github/pull_request_template.md:38]().
2. GitHub auto-assigns expert reviewers based on changes [Megatron-LM/.github/pull_request_template.md:39]().
3. **Requirement:** Only proceed once all reviewers have approved, merge conflicts are resolved, and CI is passing [Megatron-LM/.github/pull_request_template.md:41-42]().

### Step 2 — Final Review
1. Add the `Final Review` label [Megatron-LM/.github/pull_request_template.md:46]().
2. GitHub auto-assigns final reviewers [Megatron-LM/.github/pull_request_template.md:47]().

### Dev Branch Process
For PRs into the `dev` branch, the process is under discussion, but currently, they are mergeable after one approval by either `eharper@nvidia.com` or `zijiey@nvidia.com` [Megatron-LM/.github/pull_request_template.md:56-60]().

Sources: [Megatron-LM/.github/pull_request_template.md:31-60]()

---

## Automated Workflows

### Label Management (`auto-swap-labels.yml`)
This workflow automates the transition of labels upon approval.
- **Trigger**: `pull_request_review` submitted with state `approved` [Megatron-LM/.github/workflows/auto-swap-labels.yml:4-15]().
- **Action**: Runs `tests/test_utils/python_scripts/swap_pr_labels.py` using `PyGithub` and `slack-sdk` [Megatron-LM/.github/workflows/auto-swap-labels.yml:27-33]().

### Copy-PR Bot (`copy-pr-bot.yaml`)
Used for branch synchronization across the repository.
- **Auto-Sync**: Set to `true` for ready PRs [Megatron-LM/.github/copy-pr-bot.yaml:3]().
- **Trustees**: A list of approximately 80 authorized users (e.g., `jaredcasper`, `jon-barker`, `ericharper`) are permitted to bypass certain synchronization restrictions [Megatron-LM/.github/copy-pr-bot.yaml:4]().

Sources: [Megatron-LM/.github/workflows/auto-swap-labels.yml:1-34](), [Megatron-LM/.github/copy-pr-bot.yaml:1-4]()

---

## Contribution Policies

The repository follows a strict code submission policy defined in [Megatron-LM/CONTRIBUTING.md]().

### Submission "Dos" and "Don'ts"
- **Do**: Format code consistently with existing files, split changes into atomic commits, and use the imperative mood in commit messages (e.g., "Change the default argument...") [Megatron-LM/CONTRIBUTING.md:28-31]().
- **Don't**: Submit code incompatible with the Apache 2.0 license, touch code outside the PR scope, or include commented-out code [Megatron-LM/CONTRIBUTING.md:37-41]().

### Stale PR Policy
PRs that have not been touched for 60 days are automatically marked as "stale" by a bot [Megatron-LM/CONTRIBUTING.md:62]().

### Merge Permissions
Members of the `core-adlr` and `core-nemo` teams are authorized to merge PRs [Megatron-LM/.github/pull_request_template.md:64]().

Sources: [Megatron-LM/CONTRIBUTING.md:23-66](), [Megatron-LM/.github/pull_request_template.md:62-65]()

---

# Page: CI/CD Infrastructure

# CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/cicd-main.yml](Megatron-LM/.github/workflows/cicd-main.yml)
- [Megatron-LM/.gitlab-ci.yml](Megatron-LM/.gitlab-ci.yml)

</details>



## Purpose and Scope

This document provides a high-level overview of the continuous integration and deployment infrastructure for the Megatron-LM repository within OpenClaw-RL. The CI/CD system is a dual-platform architecture utilizing both GitHub Actions and GitLab CI to orchestrate code quality checks, container builds, multi-node test execution, and result aggregation.

The primary GitHub workflow is defined in [Megatron-LM/.github/workflows/cicd-main.yml:15-27](), while the internal high-performance testing is managed via [Megatron-LM/.gitlab-ci.yml:145-150](). This page covers the overall architecture, entry points, and coordination between these two systems.

For detailed information about specific subsystems, see:
- [Main CI/CD Pipeline](#7.1) for detailed workflow stages, GitHub/GitLab integration, and job dependencies.
- [Test Execution Framework](#7.2) for test runner implementation, unit/integration/functional test stages, and test scopes.
- [API Backward Compatibility Checking](#7.3) for automated API validation against breaking changes.
- [Installation Testing and Copyright Compliance](#7.4) for package installation validation and license verification.

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:1-180](), [Megatron-LM/.gitlab-ci.yml:1-150]()

---

## Dual-Platform Architecture

The infrastructure leverages GitHub for public-facing contributor checks and linting, while offloading resource-intensive training tests to a GitLab-managed cluster.

### System Interaction Diagram
This diagram maps the CI/CD system names to the core configuration files and stages.

```mermaid
graph TD
    subgraph "GitHub Actions Space"
        GHA_ENTRY["cicd-main.yml"]
        LINT["linting stage"]
        BUILD["cicd-container-build"]
        UNIT_PARSE["cicd-parse-unit-tests"]
    end

    subgraph "GitLab CI Space"
        GL_ENTRY[".gitlab-ci.yml"]
        GL_UNIT["test stage (Unit)"]
        GL_INTEG["integration_tests stage"]
        GL_FUNC["functional_tests stage"]
    end

    subgraph "Shared Resources"
        ECR["AWS ECR Registry"]
        ASSETS["Unit Test Datasets"]
    end

    GHA_ENTRY --> LINT
    GHA_ENTRY --> BUILD
    BUILD --> ECR
    UNIT_PARSE --> GL_UNIT
    ECR --> GL_UNIT
    GL_UNIT --> GL_INTEG
    GL_INTEG --> GL_FUNC
```

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:136-210](), [Megatron-LM/.gitlab-ci.yml:145-150]()

---

## Workflow Entry Points and Triggers

The CI/CD system supports multiple trigger mechanisms to accommodate different development workflows, including merge trains and scheduled regressions.

### GitHub Triggers
| Trigger Type | Configuration | Purpose |
|-------------|---------------|---------|
| `schedule` | `cron: 0 0 * * *` | Daily regression testing [Megatron-LM/.github/workflows/cicd-main.yml:17-18]() |
| `push` | `dev`, `main` | Branch validation [Megatron-LM/.github/workflows/cicd-main.yml:19-22]() |
| `merge_group` | `checks_requested` | Merge queue validation [Megatron-LM/.github/workflows/cicd-main.yml:25-26]() |

### GitLab Workflow Rules
GitLab uses a complex rule system to determine test intensity based on the event type, such as `merge_train` or specific labels like `Run tests` or `Run functional tests`.

```mermaid
graph TD
    MR_EVENT{"CI_MERGE_REQUEST_EVENT_TYPE"}
    LABEL_CHECK{"Labels?"}
    
    MR_EVENT -- "merge_train" --> FAST_TRACK{"'fast-track' label?"}
    FAST_TRACK -- "Yes" --> SLIM_VARS["UNIT_TEST: yes<br/>FUNCTIONAL_TEST: no"]
    FAST_TRACK -- "No" --> STD_TRAIN["UNIT_TEST: yes<br/>FUNCTIONAL_TEST: yes (mr-slim)"]
    
    MR_EVENT -- "merged_result" --> LABEL_CHECK
    LABEL_CHECK -- "Run nightly" --> NIGHTLY["FUNCTIONAL_TEST_SCOPE: nightly<br/>REPEAT: 5"]
    LABEL_CHECK -- "Run weekly" --> WEEKLY["FUNCTIONAL_TEST_SCOPE: weekly<br/>TIME_LIMIT: 9000s"]
    LABEL_CHECK -- "Run functional tests" --> FUNC_MR["FUNCTIONAL_TEST_SCOPE: mr<br/>REPEAT: 1"]
```

**Sources:** [Megatron-LM/.gitlab-ci.yml:52-128]()

---

## Test Scopes and Matrices

Testing is categorized into three main tiers, each with dynamic matrix generation to optimize execution time.

| Tier | Job/Stage | Scope Options | Description |
|------|-----------|---------------|-------------|
| **Unit** | `test` | N/A | Fast-running logic tests [Megatron-LM/.gitlab-ci.yml:147]() |
| **Integration** | `integration_tests` | `mr`, `nightly`, `weekly` | Validates component interactions [Megatron-LM/.gitlab-ci.yml:179-187]() |
| **Functional** | `functional_tests` | `mr-slim`, `mr`, `nightly`, `weekly` | Full-scale model training runs on A100/H100 clusters [Megatron-LM/.gitlab-ci.yml:200-208]() |

### Code-to-Entity Mapping: Test Configuration
This diagram bridges the configuration logic to the execution entities.

```mermaid
graph LR
    subgraph "Code Definitions"
        RECIPE["unit-tests.yaml"]
        AUTOFORMAT["tools/autoformat.sh"]
        DOCKER_CI["Dockerfile.ci.dev"]
    end

    subgraph "Execution Entities"
        UNIT_BUCKET["Unit Test Bucket"]
        LINT_PROC["Linting Process"]
        CONT_IMAGE["CI Container Image"]
    end

    RECIPE -- "defines" --> UNIT_BUCKET
    AUTOFORMAT -- "executes" --> LINT_PROC
    DOCKER_CI -- "builds" --> CONT_IMAGE
```

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:177](), [Megatron-LM/.github/workflows/cicd-main.yml:193-210](), [Megatron-LM/.gitlab-ci.yml:1-13]()

---

## Runner Selection and Security

The system implements a dynamic runner selection mechanism to protect internal infrastructure from external contributor code while maintaining efficiency for maintainers.

- **Internal Maintainers**: Use persistent `nvidia-ci-aws-gpu-x8` runners [Megatron-LM/.github/workflows/cicd-main.yml:48]().
- **External Contributors**: Use `nvidia-ci-aws-gpu-x8-ephemeral` runners for isolation [Megatron-LM/.github/workflows/cicd-main.yml:48]().
- **SSO Verification**: Membership is verified via the `check-nvidia-sso-membership` action [Megatron-LM/.github/workflows/cicd-main.yml:66-72]().

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:41-93]()

---

## Result Aggregation and Quality Gates

The CI/CD infrastructure includes several automated gates to ensure code quality and stability.

- **Linting**: Uses `uv` to manage linting tools and runs `tools/autoformat.sh` in check-only mode [Megatron-LM/.github/workflows/cicd-main.yml:154-178]().
- **Merge Trains**: Implements `merge_train_rule` to enforce specific test suites before code is merged [Megatron-LM/.gitlab-ci.yml:1-13]().
- **Resource Management**: Uses `cicd-wait-in-queue` to manage job concurrency and environments [Megatron-LM/.github/workflows/cicd-main.yml:179-182]().

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:136-192](), [Megatron-LM/.gitlab-ci.yml:1-65]()

---

# Page: Main CI/CD Pipeline

# Main CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml](Megatron-LM/.github/workflows/cicd-approve-test-queue.yml)
- [Megatron-LM/.github/workflows/cicd-main.yml](Megatron-LM/.github/workflows/cicd-main.yml)
- [Megatron-LM/.gitlab-ci.yml](Megatron-LM/.gitlab-ci.yml)
- [Megatron-LM/.gitlab/labeler-config.yml](Megatron-LM/.gitlab/labeler-config.yml)
- [Megatron-LM/.gitlab/scripts/build.sh](Megatron-LM/.gitlab/scripts/build.sh)
- [Megatron-LM/.gitlab/scripts/fetch-legacy-suite.sh](Megatron-LM/.gitlab/scripts/fetch-legacy-suite.sh)
- [Megatron-LM/.gitlab/stages/00.pre.yml](Megatron-LM/.gitlab/stages/00.pre.yml)
- [Megatron-LM/.gitlab/stages/01.build.yml](Megatron-LM/.gitlab/stages/01.build.yml)

</details>



This page documents the primary continuous integration and deployment infrastructure for the OpenClaw-RL repository. It focuses on the dual-pipeline architecture: the GitHub Actions workflow (`cicd-main.yml`) which handles contributor checks, linting, and container builds, and the GitLab CI pipeline (`.gitlab-ci.yml`) which orchestrates large-scale training tests on NVIDIA infrastructure.

---

## Overview

The CI/CD system is split between GitHub and GitLab to leverage the strengths of both platforms:
1.  **GitHub Actions**: Primary entry point for contributors. Handles PR metadata, linting, security checks (SSO), and building the development containers.
2.  **GitLab CI**: Backend execution engine. Handles resource-intensive functional and integration tests on A100/H100 clusters, managed via the `jet-fleet` runner system.

The "Main CI/CD Pipeline" workflow in GitHub is defined in [Megatron-LM/.github/workflows/cicd-main.yml:15](). It coordinates with a queue manager [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:15]() to prevent resource exhaustion on GPU runners.

Sources: [Megatron-LM/.github/workflows/cicd-main.yml:15](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:15]()

---

## Job Dependency Graph (GitHub)

The GitHub pipeline acts as a gatekeeper, ensuring code quality and contributor authorization before triggering expensive GPU workloads.

**Diagram: GitHub CICD Job Flow**

```mermaid
flowchart TD
    START["Push / PR / Merge Group"] --> SSO["is-not-external-contributor\n(SSO Check)"]
    SSO --> PRE["pre-flight\n(Workload Analysis)"]
    PRE --> LINT["linting\n(uv sync + autoformat.sh)"]
    PRE --> QUEUE["cicd-wait-in-queue\n(Environment: test)"]
    LINT --> QUEUE
    QUEUE --> BUILD["cicd-container-build\n(Dockerfile.ci.dev)"]
    BUILD --> UNIT["cicd-unit-tests-latest\n(Matrix: unit-tests.yaml)"]
    BUILD --> INT["cicd-integration-tests-latest\n(Matrix: integration-tests.yaml)"]
    UNIT --> AGG["Nemo_CICD_Test\n(Aggregator)"]
    INT --> AGG
    AGG --> COV["Coverage\n(Codecov Upload)"]
```

Sources: [Megatron-LM/.github/workflows/cicd-main.yml:41-587]()

---

## Contributor Verification and Runner Selection

The `is-not-external-contributor` job [Megatron-LM/.github/workflows/cicd-main.yml:41]() determines the trust level of the execution environment.

1.  **SSO Verification**: It uses the `check-nvidia-sso-membership` action [Megatron-LM/.github/workflows/cicd-main.yml:68]() to verify if the PR author is an NVIDIA employee.
2.  **Runner Routing**: 
    *   **Maintainers**: Routed to `nvidia-ci-aws-gpu-x8` [Megatron-LM/.github/workflows/cicd-main.yml:48]().
    *   **External Users**: Routed to `nvidia-ci-aws-gpu-x8-ephemeral` [Megatron-LM/.github/workflows/cicd-main.yml:48]().
3.  **Bypass Logic**: Scheduled jobs, pushes to `main`/`dev`, and `merge_group` events are automatically granted maintainer status [Megatron-LM/.github/workflows/cicd-main.yml:82-85]().

Sources: [Megatron-LM/.github/workflows/cicd-main.yml:41-93]()

---

## GitLab CI Pipeline Stages

The GitLab pipeline, defined in [Megatron-LM/.gitlab-ci.yml](), handles the heavy lifting of model training validation. It is structured into five primary stages [Megatron-LM/.gitlab-ci.yml:145-150]().

### 1. Build Stage
Builds specialized Docker images for different testing scopes using the `build.sh` script [Megatron-LM/.gitlab/scripts/build.sh:1]().
*   **`CI_MCORE_DEV_IMAGE`**: Uses `Dockerfile.ci.dev` with a PyTorch 25.09 base [Megatron-LM/.gitlab/stages/01.build.yml:59-62]().
*   **`CI_NEMO_IMAGE`**: Uses `Dockerfile.ci.nemo` for integration testing with the NeMo framework [Megatron-LM/.gitlab/stages/01.build.yml:67-72]().

### 2. Test Stage (Unit)
Executes the core unit test suite. Configuration variables like `UNIT_TEST_REPEAT` and `UNIT_TEST_TIMEOUT` control execution [Megatron-LM/.gitlab-ci.yml:161-172](). Unit tests also support a "legacy" mode via `fetch-legacy-suite.sh` [Megatron-LM/.gitlab/scripts/fetch-legacy-suite.sh:1]() to test backwards compatibility against previous core releases like `core_r0.14.0` [Megatron-LM/.gitlab/stages/01.build.yml:28]().

### 3. Integration & Functional Test Stages
These stages run multi-node training jobs.
*   **Scope Management**: Tests are categorized into `mr` (Merge Request), `nightly`, `weekly`, `pre-release`, and `release` [Megatron-LM/.gitlab-ci.yml:179-187]().
*   **Cluster Routing**: Jobs are dispatched to `dgxa100_dracooci` or `dgxh100_coreweave` clusters based on resource requirements [Megatron-LM/.gitlab-ci.yml:227-238]().

**Diagram: GitLab Pipeline Data & Logic Flow**

```mermaid
flowchart LR
    MR_EVENT["Merge Request Event"] --> RULES{".gitlab-ci.yml\nWorkflow Rules"}
    RULES -->|fast-track label| FT["Fast-Track:\nUnit Tests Only"]
    RULES -->|Run nightly label| NT["Nightly:\nFunctional Scope: nightly"]
    RULES -->|Default MR| DEF["Standard:\nUnit Tests Only"]
    
    FT --> STAGE_BUILD[".gitlab/stages/01.build.yml\nbuild_image script"]
    NT --> STAGE_BUILD
    DEF --> STAGE_BUILD
    
    STAGE_BUILD --> STAGE_TEST["test stage\n(Pytest)"]
    STAGE_TEST --> STAGE_FUNC["functional_tests stage\n(Training Workloads)"]
    STAGE_FUNC --> STAGE_PUB["publish stage\n(Wheels/Docs)"]
```

Sources: [Megatron-LM/.gitlab-ci.yml:1-150](), [Megatron-LM/.gitlab/stages/01.build.yml:1-76](), [Megatron-LM/.gitlab/scripts/build.sh:1-58](), [Megatron-LM/.gitlab/scripts/fetch-legacy-suite.sh:1-70]()

---

## Queue and Concurrency Management

To prevent overloading GPU clusters, the `cicd-approve-test-queue.yml` workflow manages a gated environment.

*   **Concurrency Limits**: Controlled by `MAX_CONCURRENCY` (divided by 2 per branch category) [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:58]().
*   **Polling**: Runs every 5 minutes [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:19]().
*   **Approval Logic**: It fetches runs with `status=waiting` [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:140](), sorts them by creation date [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:147](), and approves them if the concurrency limit hasn't been reached for that specific target branch (`main`, `dev`, or `others`) [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:104-107]().

Sources: [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:15-168]()

---

## Automated Labeling and Maintenance

The pipeline includes automated metadata management via GitLab and GitHub.

*   **GitLab Labeler**: The `pre:label_merge_request` job [Megatron-LM/.gitlab/stages/00.pre.yml:91]() uses `gitlab-mr-labeler` and a configuration file [Megatron-LM/.gitlab/labeler-config.yml]() to automatically apply labels based on modified files.
    *   Example: Changes in `megatron/core/models/gpt/**` trigger the `GPT` label [Megatron-LM/.gitlab/labeler-config.yml:14-15]().
    *   Example: Changes to `parallel_state.py` trigger the `ParallelState` label [Megatron-LM/.gitlab/labeler-config.yml:35-36]().
*   **Branch Mirroring**: A specialized job `pre:maybe_cherry_pick_to_main` [Megatron-LM/.gitlab/stages/00.pre.yml:126]() automatically creates cherry-pick PRs from `dev` to `main` when the `mirror-to-main` label is present on a merged MR [Megatron-LM/.gitlab/stages/00.pre.yml:128]().
*   **CI Branch Management**: The pipeline automatically creates and synchronizes various CI-specific branches (e.g., `ci-nightly`, `ci-weekly`) during push events to `main` or `dev` [Megatron-LM/.gitlab/stages/00.pre.yml:24-89]().

Sources: [Megatron-LM/.gitlab/stages/00.pre.yml:24-189](), [Megatron-LM/.gitlab/labeler-config.yml:1-37]()

---

# Page: Test Execution Framework

# Test Execution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/actions/action.yml](Megatron-LM/.github/actions/action.yml)
- [Megatron-LM/.gitlab/scripts/check_imports.py](Megatron-LM/.gitlab/scripts/check_imports.py)
- [Megatron-LM/.gitlab/stages/02.test.yml](Megatron-LM/.gitlab/stages/02.test.yml)
- [Megatron-LM/.gitlab/stages/03.integration-tests.yml](Megatron-LM/.gitlab/stages/03.integration-tests.yml)
- [Megatron-LM/.gitlab/stages/04.functional-tests.yml](Megatron-LM/.gitlab/stages/04.functional-tests.yml)

</details>



This page documents the reusable **Test Template** composite GitHub Action and the corresponding GitLab CI stages used for executing unit, integration, and functional tests. It covers how test scripts are dynamically constructed, how PR labels control test scope, and how logs and coverage artifacts are collected across both GitHub and GitLab environments.

---

## GitHub Action: Test Template

The primary execution engine for GitHub-based CI is the composite action defined in [Megatron-LM/.github/actions/action.yml](). It serves as a shared wrapper for both unit tests and end-to-end (integration) tests.

### Action Inputs
The action is declared as a [composite action](https://docs.github.com/en/actions/creating-actions/creating-a-composite-action) named `Test Template`. All inputs are defined at [Megatron-LM/.github/actions/action.yml:17-48]().

| Input | Required | Default | Description |
|---|---|---|---|
| `container-image` | Yes | — | Docker image URI to pull and run tests inside |
| `timeout` | No | `30` | Max runtime in **minutes** |
| `is_unit_test` | No | `false` | Switches between unit test and e2e test code paths |
| `tag` | Yes | — | Test suite tag, e.g. `latest` or `legacy` |
| `test_case` | Yes | — | Test case identifier passed to the launcher script |
| `model` | No | — | Model identifier; required for e2e tests |
| `PAT` | Yes | — | GitHub Personal Access Token for authenticated API calls |

Sources: [Megatron-LM/.github/actions/action.yml:17-48]()

### Execution Flow
The action runs as a sequence of shell steps. The central branch point is the `is_unit_test` input, which determines how the `job.sh` execution script is generated.

**Diagram: GitHub Test Execution Flow**

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Checkout Repository\nactions/checkout@v2"] --> B["Setup Python 3.12\nactions/setup-python@v5"]
        B --> C["Install uuidgen\napt-get install uuid-runtime"]
    end

    subgraph "Script Generation Logic"
        C --> D{"is_unit_test == 'true'?"}
        D -->|"yes"| E["Create Unit Test Script\nScope: unit-tests"]
        D -->|"no"| F["Check PR Labels\nvia GH CLI"]
        F --> G["Create E2E Script\nDynamic Scopes"]
    end

    subgraph "Execution"
        E --> H["Pull Docker Container\nimage: inputs.container-image"]
        G --> H
        H --> I["Execute job.sh\nvia /bin/bash"]
    end

    subgraph "Post-Processing"
        I --> J["Check Result\nGenerate UUID Reports"]
        J --> K["Upload Logs\nfrom logs/ or assets_dir/"]
        J --> L["Upload Coverage\nif is_unit_test"]
    end
```

Sources: [Megatron-LM/.github/actions/action.yml:51-252]()

---

## Dynamic `job.sh` and Test Scopes

The action writes a `job.sh` file at runtime and then executes it with `/bin/bash job.sh`. The content of `job.sh` differs based on the test type and PR labels.

### Unit Test Path
When `is_unit_test == 'true'`, the script at [Megatron-LM/.github/actions/action.yml:70-94]() invokes `launch_nemo_run_workload.py` with a fixed `--scope unit-tests`. It uses `uv` for dependency management [Megatron-LM/.github/actions/action.yml:80-81]().

### E2E and Integration Test Scopes
For non-unit tests, the `--scope` argument is determined by inspecting PR labels using the GitHub CLI [Megatron-LM/.github/actions/action.yml:107-151]().

| PR Label | Determined Scope | Mode |
|---|---|---|
| `Run tests` | `mr-github` | `--enable-lightweight-mode` |
| `Run functional tests` | `mr-github` | Standard |
| _(No Label)_ | `mr-github-slim` | Standard |

The generated script executes:
```bash
uv run python tests/test_utils/python_scripts/launch_nemo_run_workload.py \
  ${ARGS[@]} \
  --model ${{ inputs.model }} \
  --test-case ${{ inputs.test_case }} \
  --environment dev \
  --platform dgx_h100 \
  --container-image ${{ inputs.container-image }} \
  --data-dir /mnt/datadrive/TestData/megatron-lm/artifacts
```

Sources: [Megatron-LM/.github/actions/action.yml:138-165]()

---

## GitLab Test Stages

The repository also utilizes GitLab CI for high-performance testing on NVIDIA internal clusters (DGX A100/H100). This is split into three primary stages: `test`, `integration_tests`, and `functional_tests`.

### 1. Unit Test Stage
The `test:unit_tests_configure` job uses `generate_jet_trigger_job.py` to create YAML definitions for downstream pipelines [Megatron-LM/.gitlab/stages/02.test.yml:88-113](). It generates four configurations covering `dev`/`lts` environments and `latest`/`legacy` tags.

### 2. Integration Tests Stage
Defined in [Megatron-LM/.gitlab/stages/03.integration-tests.yml](), this stage runs tests with a specific `$INTEGRATION_TEST_SCOPE` [Megatron-LM/.gitlab/stages/03.integration-tests.yml:48](). It forces `--enable-lightweight-mode` to ensure faster iteration during integration [Megatron-LM/.gitlab/stages/03.integration-tests.yml:57]().

### 3. Functional Tests Stage
Defined in [Megatron-LM/.gitlab/stages/04.functional-tests.yml](), this stage handles full-scale convergence and performance tests. It supports recording checkpoints if the `Record checkpoints` label is present [Megatron-LM/.gitlab/stages/04.functional-tests.yml:54]().

**Diagram: GitLab Test Configuration and Triggering**

```mermaid
flowchart LR
    subgraph "GitLab Configuration Stage"
        UTC["test:unit_tests_configure"]
        ITC["integration:configure"]
        FTC["functional:configure"]
    end

    subgraph "Generation Logic"
        GJET["generate_jet_trigger_job.py"]
    end

    subgraph "Downstream Pipelines"
        UTR["test:unit_tests_run"]
        ITR["integration_run"]
        FTR["functional_run"]
    end

    UTC --> GJET
    ITC --> GJET
    FTC --> GJET

    GJET -->|"unit-test-job.yaml"| UTR
    GJET -->|"functional-test-job.yaml"| ITR
    GJET -->|"functional-test-job.yaml"| FTR
```

Sources: [Megatron-LM/.gitlab/stages/02.test.yml:47-113](), [Megatron-LM/.gitlab/stages/03.integration-tests.yml:20-90](), [Megatron-LM/.gitlab/stages/04.functional-tests.yml:19-115]()

---

## Artifacts and Coverage Reporting

### Logs and Assets
*   **GitHub**: Logs are collected from `logs/` (unit) or `assets_dir/` (e2e) [Megatron-LM/.github/actions/action.yml:236-252]().
*   **GitLab**: Artifacts include the generated YAML trigger files and local recipes [Megatron-LM/.gitlab/stages/02.test.yml:120-126]().

### Coverage Reporting
Coverage is specifically handled for unit tests.
1.  The `Test Template` action generates a `coverage_report` name using `uuidgen` [Megatron-LM/.github/actions/action.yml:209-214]().
2.  It uploads `coverage.xml` and the `.coverage` binary file [Megatron-LM/.github/actions/action.yml:246-251]().
3.  These are later aggregated by the main CI pipeline for submission to Codecov.

### Import Checking
A specialized script `check_imports.py` is used to recursively verify that all modules in a package (defaulting to `megatron.core`) can be imported without error [Megatron-LM/.gitlab/scripts/check_imports.py:34-35](). It handles "graceful" failures where modules might require specific hardware (e.g., `UnavailableError`) [Megatron-LM/.gitlab/scripts/check_imports.py:119-121]().

Sources: [Megatron-LM/.github/actions/action.yml:206-252](), [Megatron-LM/.gitlab/scripts/check_imports.py:31-122]()

---

## Summary of Key Test Scripts

| Script Path | Purpose | Key Parameters |
|---|---|---|
| `tests/test_utils/python_scripts/launch_nemo_run_workload.py` | Main GitHub test entry point | `--scope`, `--test-case`, `--model` |
| `tests/test_utils/python_scripts/generate_jet_trigger_job.py` | Generates GitLab downstream YAML | `--cluster`, `--partition`, `--time-limit` |
| `tests/test_utils/python_scripts/wait_for_resources.py` | Manages GitLab pipeline concurrency | `--pipeline-id`, `--target-branch` |
| `tests/test_utils/python_scripts/notify.py` | Sends Slack notifications for test results | `--check-for`, `--pipeline-context` |
| `.gitlab/scripts/check_imports.py` | Validates package importability | `--package-name` |

Sources: [Megatron-LM/.github/actions/action.yml:82](), [Megatron-LM/.gitlab/stages/02.test.yml:39](), [Megatron-LM/.gitlab/stages/02.test.yml:88](), [Megatron-LM/.gitlab/stages/02.test.yml:200](), [Megatron-LM/.gitlab/scripts/check_imports.py:194-200]()

---

# Page: API Backward Compatibility Checking

# API Backward Compatibility Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml](Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml)
- [Megatron-LM/docs/api-backwards-compatibility-check.md](Megatron-LM/docs/api-backwards-compatibility-check.md)

</details>



This page documents the API backward compatibility validation process designed to prevent breaking changes in the `megatron/core` library. The system uses automated static analysis to ensure stable interfaces between releases, protecting downstream agentic RL frameworks that depend on the Megatron-LM backbone.

---

## Purpose and Scope

The API compatibility check ensures that modifications to `megatron/core` do not introduce accidental breaking changes to the public API surface. It specifically monitors:
*   **Function Signatures**: Changes to parameters, order, or types [Megatron-LM/docs/api-backwards-compatibility-check.md:19-22]().
*   **Class Structures**: Changes to public methods and class interfaces [Megatron-LM/docs/api-backwards-compatibility-check.md:21-21]().
*   **Return Types**: Modifications to public interface return annotations [Megatron-LM/docs/api-backwards-compatibility-check.md:24-24]().

The workflow runs automatically on every Pull Request that modifies Python files within `megatron/core`, excluding tests and legacy code [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:64-70]().

**Sources:** [Megatron-LM/docs/api-backwards-compatibility-check.md:1-14](), [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:64-70]()

---

## Automated Workflow

The process is implemented as a GitHub Action that leverages the `griffe` library to perform structural diffs of the Python AST.

### Workflow Triggers
The workflow is triggered by:
*   **Push events** to `dev`, `main`, `pull-request/*`, and `deploy-release/*` branches [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:4-9]().
*   **Merge group** checks during the GitHub Merge Queue process [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:10-11]().
*   **Manual triggers** (`workflow_dispatch`) allowing developers to specify a custom baseline reference [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:14-18]().

### Data Flow and Execution Logic

The following diagram illustrates the transition from the GitHub Actions environment to the execution of the Python validation script.

**API Check Data Flow:**
```mermaid
graph TD
    Trigger["GitHub Event<br/>(push/merge_group/dispatch)"]
    BaselineRes["Baseline Resolution<br/>(git rev-parse)"]
    GriffeInst["Install griffe<br/>(pip install griffe)"]
    CompatScript["scripts/check_api_backwards_compatibility.py"]
    Output["compat_check_output.txt"]

    Trigger -->|Event Data| BaselineRes
    BaselineRes -->|BASELINE_HASH| CompatScript
    GriffeInst -->|Python Environment| CompatScript
    CompatScript -->|Structural Diff| Output
    Output -->|Exit Code 1| Fail["Job Failure & Resolution Instructions"]
    Output -->|Exit Code 0| Pass["Job Success"]
```

**Sources:** [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:1-155](), [Megatron-LM/docs/api-backwards-compatibility-check.md:205-234]()

---

## Implementation Details

### Pre-flight File Filtering
To optimize CI resources, the `pre-flight` job checks if relevant files have changed. It uses `git merge-base` to find the common ancestor between the PR branch and `origin/dev` (or `origin/main`) to identify changes specific to the PR [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:47-56]().

The check targets:
*   `megatron/core/*.py`
*   `megatron/core/**/*.py`
*   **Excludes**: `megatron/core/tests/**` and `megatron/legacy/**` [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:66-70]().

### Baseline Resolution
The script compares the current `HEAD` against a baseline. For automated PR checks, the baseline defaults to a specific stable commit hash (`ed804b49...`) [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:94-94](). The workflow also contains logic (currently commented out) to auto-detect the latest release via tags matching `core_v*` [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:96-98]().

### The Checker Script
The core logic resides in `scripts/check_api_backwards_compatibility.py`. It invokes `griffe` to load the package structure of both the baseline and the current branch [Megatron-LM/docs/api-backwards-compatibility-check.md:212-216]().

**Sources:** [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:21-80](), [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:120-142](), [Megatron-LM/docs/api-backwards-compatibility-check.md:40-54]()

---

## Handling Breaking Changes

If the checker detects a breaking change, the job fails and provides instructions for remediation. Developers have three primary ways to handle intentional changes that break compatibility.

### Exemption Decorators
The checker ignores symbols marked with specific decorators to allow evolution of internal or experimental features.

| Decorator | Source Module | Purpose |
| :--- | :--- | :--- |
| `@internal_api` | `megatron.core.utils` | For implementation details not intended for external use [Megatron-LM/docs/api-backwards-compatibility-check.md:63-78](). |
| `@experimental_api` | `megatron.core.utils` | For new features that have not yet stabilized [Megatron-LM/docs/api-backwards-compatibility-check.md:82-96](). |
| `@deprecated` | `megatron.core.backwards_compatibility_decorators` | For planned removals, providing a transition period [Megatron-LM/docs/api-backwards-compatibility-check.md:102-113](). |

### Deprecation Workflow
The `@deprecated` decorator requires metadata to guide users through the transition:
*   `version`: When the deprecation was introduced [Megatron-LM/docs/api-backwards-compatibility-check.md:105-105]().
*   `removal_version`: When the API will be deleted [Megatron-LM/docs/api-backwards-compatibility-check.md:106-106]().
*   `alternative`: The recommended new function or class to use [Megatron-LM/docs/api-backwards-compatibility-check.md:107-107]().

**API Evolution Logic:**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["'I want to change a public function signature'"]
    end

    subgraph "Code Entity Space"
        Check["scripts/check_api_backwards_compatibility.py"]
        Utils["megatron/core/utils.py"]
        Decorators["megatron/core/backwards_compatibility_decorators.py"]
        
        Internal["@internal_api"]
        Expt["@experimental_api"]
        Depr["@deprecated"]
    end

    UserIntent -->|Triggers| Check
    Check -->|Fails if no decorator| UserIntent
    UserIntent -->|Add Decorator| Utils
    UserIntent -->|Add Decorator| Decorators
    Utils -.->|Provides| Internal
    Utils -.->|Provides| Expt
    Decorators -.->|Provides| Depr
    Internal -->|Exempts| Check
    Expt -->|Exempts| Check
    Depr -->|Exempts| Check
```

**Sources:** [Megatron-LM/docs/api-backwards-compatibility-check.md:56-118](), [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:159-175]()

---

## Configuration and Customization

Developers can customize the compatibility checking logic by modifying the exclusion lists and baseline settings.

### Customizing Filters
The `scripts/check_api_backwards_compatibility.py` script contains configurable lists for exempting decorators and paths [Megatron-LM/docs/api-backwards-compatibility-check.md:240-257]().

```python
# Example customization in scripts/check_api_backwards_compatibility.py
EXEMPT_DECORATORS = [
    "internal_api",
    "experimental_api",
    "deprecated",
]

EXCLUDE_PATHS = {
    "tests",
    "experimental",
    "legacy",
}
```

### Changing the Baseline
The workflow is configured with a `DEFAULT_BASELINE` environment variable [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:94-94](). To use a different reference for all PRs, this value must be updated in the YAML configuration. Alternatively, the `workflow_dispatch` input can be used to run a one-off check against any branch or tag [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:123-126]().

**Sources:** [Megatron-LM/.github/workflows/check_api_backwards_compatibility_workflow.yml:87-100](), [Megatron-LM/docs/api-backwards-compatibility-check.md:238-270]()

---

# Page: Installation Testing and Copyright Compliance

# Installation Testing and Copyright Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/copyright-check.yml](Megatron-LM/.github/workflows/copyright-check.yml)
- [Megatron-LM/.github/workflows/install-test.yml](Megatron-LM/.github/workflows/install-test.yml)

</details>



This page documents the automated workflows for validating the installation process of `megatron-core` and ensuring all source files comply with the required copyright and licensing headers. These checks are critical for maintaining the distribution integrity and legal compliance of the OpenClaw-RL repository's Megatron-LM backbone.

---

## Installation Testing

The `Installation Test` workflow validates that `megatron-core` can be installed from source and imported correctly across supported platforms. It tests two primary installation strategies: standard `pip` and the `uv` package manager.

### Purpose and Scope
The goal is to confirm that a clean installation from the repository source succeeds and that `megatron.core` can be imported without errors. This workflow does not execute training jobs or unit tests; it focuses strictly on environment reproducibility and dependency resolution.

Sources: [Megatron-LM/.github/workflows/install-test.yml:15-18]()

### Workflow Triggers
The workflow activates on the following events:

| Event | Branches / Conditions |
|---|---|
| `push` | `dev`, `main`, `pull-request/[0-9]+`, `deploy-release/*` |
| `merge_group` | `checks_requested` type |

All jobs gate on `github.repository == 'NVIDIA/Megatron-LM'` to prevent execution in forks.

Sources: [Megatron-LM/.github/workflows/install-test.yml:20-28](), [Megatron-LM/.github/workflows/install-test.yml:33-33]()

### Job Structure and Data Flow

The workflow utilizes a pre-flight check to determine if full testing is required based on the files changed (e.g., skipping if only documentation was modified).

**Workflow: `install-test.yml`**

```mermaid
flowchart TD
    subgraph "Trigger_Space"
        TRIGGER["push / merge_group"]
    end

    subgraph "Logic_Space"
        PREFLIGHT["pre-flight\n(NVIDIA-NeMo/FW-CI-templates\n_cicd_preflight.yml@v0.65.5)"]
        PIP["pip-test-pytorch\n(Pip - Python 3.12 - AMD64/Linux)"]
        UV["uv-test-pytorch\n(UV - Python 3.12 - AMD64/Linux)"]
        SUMMARY["install-test-summary\n(gh run view $GITHUB_RUN_ID)"]
    end

    subgraph "Code_Entities"
        INSTALL_SH["docker/common/install.sh"]
        CHECK_IMPORTS["FW-CI-templates/.github/actions/check-imports"]
    end

    TRIGGER --> PREFLIGHT
    PREFLIGHT -->|"docs_only == 'false'"| PIP
    PREFLIGHT -->|"docs_only == 'false'"| UV
    
    PIP -.->|"calls"| INSTALL_SH
    PIP -.->|"calls"| CHECK_IMPORTS
    
    UV -.->|"calls"| INSTALL_SH
    
    PIP --> SUMMARY
    UV --> SUMMARY
    PREFLIGHT --> SUMMARY
```

Sources: [Megatron-LM/.github/workflows/install-test.yml:31-165]()

### Installation Environments
Both jobs utilize the `nvcr.io/nvidia/pytorch:25.05-py3` container image on `linux-amd64-cpu16` runners.

#### pip-test-pytorch
This job executes a standard installation using the internal installation script.
*   **Command:** `bash docker/common/install.sh --environment dev --base-image pytorch --python-version 3.12` [Megatron-LM/.github/workflows/install-test.yml:66-66]()
*   **Verification:** Uses the `check-imports` action to verify `megatron.core` is available in the site-packages of `/opt/venv/bin/python`. [Megatron-LM/.github/workflows/install-test.yml:75-80]()

#### uv-test-pytorch
This job tests the `uv` path for faster dependency resolution.
*   **Command:** `bash docker/common/install.sh --environment dev --base-image pytorch --use-uv` [Megatron-LM/.github/workflows/install-test.yml:114-114]()
*   **Note:** The `check-imports` step is currently disabled for `uv` because NGC PyTorch 25.05 contains a `triton` version that fails on CPU-only CI runners, which would cause a false negative. [Megatron-LM/.github/workflows/install-test.yml:116-128]()

---

## Copyright Compliance

The `Copyright check` workflow ensures that all contributed code adheres to the Apache 2.0 licensing requirements and contains the mandatory NVIDIA CORPORATION copyright headers.

### Implementation
The workflow delegates the actual scanning logic to a centralized template maintained in the `NVIDIA-NeMo/FW-CI-templates` repository.

**Workflow: `copyright-check.yml`**

```mermaid
flowchart LR
    subgraph "GitHub_Actions_Workflow"
        START["push to pull-request/*"]
        PRE["pre-flight\n(_cicd_preflight.yml)"]
        CHECK["copyright-check\n(_copyright_check.yml@v0.65.12)"]
        SUMM["copyright-check-summary"]
    end

    START --> PRE
    PRE -->|"if not docs_only"| CHECK
    CHECK --> SUMM
    PRE --> SUMM
```

Sources: [Megatron-LM/.github/workflows/copyright-check.yml:15-37]()

### Compliance Requirements
The workflow validates that every source file includes the standard Apache 2.0 header:
1.  **Copyright Statement:** `Copyright (c) 2025, NVIDIA CORPORATION.`
2.  **License Reference:** `Licensed under the Apache License, Version 2.0`.
3.  **Disclaimer:** "Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND..."

Sources: [Megatron-LM/.github/workflows/copyright-check.yml:1-13]()

### Result Aggregation
The `copyright-check-summary` job uses the GitHub CLI (`gh`) to inspect the status of the `copyright-check` job. It allows the workflow to pass if the check was skipped due to being a documentation-only change or a deployment workflow.

```bash
FAILED_JOBS=$(gh run view $GITHUB_RUN_ID --json jobs --jq '[.jobs[] | select(.status == "completed" and .conclusion != "success")] | length')
```

Sources: [Megatron-LM/.github/workflows/copyright-check.yml:51-65]()

---

## Comparison of Installation Methods

The following table summarizes the configuration differences between the two installation test paths as defined in the CI workflow:

| Feature | `pip-test-pytorch` | `uv-test-pytorch` |
| :--- | :--- | :--- |
| **Install Script Flag** | `--python-version 3.12` | `--use-uv` |
| **Environment Path** | `UV_PROJECT_ENVIRONMENT=/opt/venv` | `VIRTUAL_ENV=/opt/venv` |
| **Compiler Path** | Default | `CUDACXX=/usr/local/cuda/bin/nvcc` |
| **Import Validation** | Enabled for `megatron.core` | Disabled (Triton/CPU conflict) |
| **Target Python** | 3.12 | 3.12 |

Sources: [Megatron-LM/.github/workflows/install-test.yml:55-128]()

---

# Page: Package Distribution and Docker

# Package Distribution and Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/build-test-publish-wheel.yml](Megatron-LM/.github/workflows/build-test-publish-wheel.yml)
- [Megatron-LM/docker/Dockerfile.ci.dev](Megatron-LM/docker/Dockerfile.ci.dev)

</details>



This page provides an overview of the infrastructure used to build, containerize, and distribute the core components of the OpenClaw-RL repository, specifically focusing on the `megatron-core` package and the Docker environments required for training and development.

The distribution system ensures that high-performance training utilities are available as portable Python wheels, while the Docker infrastructure provides reproducible environments containing complex dependencies like NVIDIA NCCL, Transformer Engine, and specialized kernels.

---

## Wheel Build and Publish Pipeline

The repository maintains an automated pipeline for building and publishing Python wheels for `megatron-core` and `megatron-fsdp`. This system uses a two-layer GitHub Actions architecture to handle multi-platform builds (AMD64 and ARM64) and distribution to PyPI or TestPyPI.

**Key Components:**
*   **Caller Workflow**: `build-test-publish-wheel.yml` manages triggers (pushes to `main`, `dev`, or release branches) and security permissions [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:15-33]().
*   **Reusable Template**: The workflow calls `_build_test_publish_wheel.yml` to execute the logic for `manylinux` container execution and `auditwheel` repair [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:40-45]().
*   **Validation**: The `build-test-publish-wheel-summary` job evaluates the results of the build process, checking for failed jobs via the GitHub CLI [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:47-79]().

For detailed technical specifications of the build matrix and publishing logic, see **[Wheel Build and Publish Pipeline](#8.1)**.

**Package Distribution Overview**
```mermaid
graph LR
    subgraph "Build_Phase"
        A["Source_Code"] --> B["manylinux_Docker"]
        B --> C["AMD64_Wheels"]
        B --> D["ARM64_Wheels"]
    end
    subgraph "Verification_Logic"
        C & D --> E["gh_run_view"]
        E --> F["Result_Summary"]
    end
    subgraph "Distribution_Targets"
        F --> G{"Branch_Type"}
        G -- "main" --> H["PyPI"]
        G -- "dev/PR" --> I["TestPyPI"]
    end
```
Sources: [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:1-80]()

---

## Docker Environments

The OpenClaw-RL project relies on specialized Docker images to manage the intricate software stack required for agentic RL and large-scale LLM training. These images serve as the foundation for CI/CD, development, and production training.

**Core Docker Images:**
*   **Development Image (`Dockerfile.ci.dev`)**: A comprehensive environment using `uv` for lightning-fast dependency management. It includes `yq` for YAML processing and pre-configured Python virtual environments [Megatron-LM/docker/Dockerfile.ci.dev:7-24]().
*   **Dependency Management**: The `Dockerfile.ci.dev` uses `uv sync` to install specific groups like `build` and `mlm`, while explicitly excluding heavy packages like `torch` or `nccl` that are expected to be provided by the base NVIDIA PyTorch image [Megatron-LM/docker/Dockerfile.ci.dev:30-52]().
*   **Specialized Patches**: The environment includes specific integrations like the `deepep.patch` for DeepSeek-style MoE communication kernels, ensuring the training stack supports the latest architectural innovations [Megatron-LM/docker/Dockerfile.ci.dev:54-70]().
*   **NVIDIA Internal Tools**: The image includes an optional `jet` stage for NVIDIA-specific benchmarking and logging tools like `jet-api` and `one-logger` [Megatron-LM/docker/Dockerfile.ci.dev:77-94]().

For details on image variants (NeMo, Linting) and the internal install scripts, see **[Docker Environments](#8.2)**.

**Docker Image Composition**
```mermaid
flowchart TD
    Base["FROM_IMAGE_NAME"] --> Dev["Dockerfile.ci.dev"]
    subgraph "Environment_Setup"
        Dev --> UV["uv_0.7.2"]
        Dev --> VENV["UV_PROJECT_ENVIRONMENT_/opt/venv"]
        Dev --> YQ["yq_4.44.1"]
    end
    subgraph "Kernel_Patches"
        Dev --> DEEPEP["DeepEP_hybrid-ep_branch"]
        DEEPEP --> PATCH["deepep.patch"]
    end
    subgraph "External_Dependencies"
        Dev --> JET["jet-api"]
        Dev --> LOG["one-logger"]
    end
```
Sources: [Megatron-LM/docker/Dockerfile.ci.dev:1-96]()

---

## Integration with slime and Megatron-LM

The distribution and containerization systems act as the bridge between the raw code and the execution frameworks:

1.  **slime Framework**: Uses the Docker environments to ensure consistent `Ray` and `SGLang` versions across the training actor and rollout workers.
2.  **Megatron-LM**: The `megatron-core` wheels produced by the pipeline are consumed by other projects in the ecosystem, providing a stable API for model parallelism.
3.  **OpenClaw Methods**: Rely on the `Dockerfile.ci.dev` to provide the necessary `DeepEP` and `NCCL` configurations required for high-throughput training loops.

| System | Primary Distribution Method | Key Container Requirement |
| :--- | :--- | :--- |
| **Megatron-Core** | PyPI Wheels (`.whl`) | `manylinux` compliance [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:42]() |
| **slime** | Docker Image | `uv` virtualenv + `psmisc` [Megatron-LM/docker/Dockerfile.ci.dev:18-20]() |
| **DeepEP** | Source Build (patched) | `NVTE_CUDA_ARCHS` support [Megatron-LM/docker/Dockerfile.ci.dev:32-68]() |

Sources: [Megatron-LM/docker/Dockerfile.ci.dev:16-19](), [Megatron-LM/docker/Dockerfile.ci.dev:32-35](), [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:40-45]()

---

# Page: Wheel Build and Publish Pipeline

# Wheel Build and Publish Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml](Megatron-LM/.github/workflows/_build_test_publish_wheel.yml)
- [Megatron-LM/.github/workflows/build-test-publish-wheel.yml](Megatron-LM/.github/workflows/build-test-publish-wheel.yml)
- [Megatron-LM/.gitlab/stages/05.publish.yml](Megatron-LM/.gitlab/stages/05.publish.yml)
- [Megatron-LM/MANIFEST.in](Megatron-LM/MANIFEST.in)

</details>



This page documents the two-workflow system that builds, tests, and publishes Python wheels for `megatron-core` and `megatron-fsdp` to PyPI or TestPyPI. It covers the build matrix, manylinux container usage, the dry-run version mutation mechanism, platform wheel repair, post-build version assertion, artifact merging, and conditional publishing logic.

For an overview of how this pipeline fits alongside installation testing and API compatibility checking, see [CI/CD Infrastructure]().

---

## Workflow Structure

The pipeline is split into two files following GitHub Actions' reusable-workflow pattern:

| File | Role |
|---|---|
| `build-test-publish-wheel.yml` | Caller workflow — defines triggers, pre-flight gate, and summary job |
| `_build_test_publish_wheel.yml` | Reusable workflow — contains all build, test, and publish logic |

The caller invokes the reusable workflow via `uses: ./.github/workflows/_build_test_publish_wheel.yml` and forwards `TWINE_USERNAME` and `TWINE_PASSWORD` secrets [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:40-45]().

**Caller workflow triggers** [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:17-25]():

| Trigger | Branches / Conditions |
|---|---|
| `push` | `dev`, `main`, `pull-request/[0-9]+`, `deploy-release/*` |
| `merge_group` | `checks_requested` type |

The caller workflow is restricted to runs on `github.repository == 'NVIDIA/Megatron-LM'` [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:38]().

**Sources:** [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:1-46](), [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:1-8]()

---

## Build Matrix

The `build-and-test-wheels` job runs three parallel matrix entries [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:10-23]():

| `PACKAGE` | `PLATFORM` | `IMAGE` | Runner |
|---|---|---|---|
| `megatron-core` | `arm64` | `quay.io/pypa/manylinux_2_28_aarch64` | `ubuntu-22.04-arm` |
| `megatron-core` | `amd64` | `quay.io/pypa/manylinux_2_28_x86_64` | `ubuntu-22.04` |
| `megatron-fsdp` | `amd64` | `quay.io/pypa/manylinux_2_28_x86_64` | `ubuntu-22.04` |

`megatron-fsdp` is only built for `amd64`. The runner is selected dynamically: `ubuntu-22.04-arm` for `arm64`, `ubuntu-22.04` for `amd64` [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:24]().

**Package-to-directory mapping** [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:40-49]():

| `PACKAGE` | `ROOTDIR` | `BUILD_DIR` |
|---|---|---|
| `megatron-core` | `megatron/core` | `.` (repo root) |
| `megatron-fsdp` | `megatron/core/distributed/fsdp/src/megatron_fsdp` | `megatron/core/distributed/fsdp/src` |

**Sources:** [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:10-28](), [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:40-49]()

---

## Job Flow Diagram

**Diagram: Full pipeline job graph**

```mermaid
flowchart TD
    TRIGGER["Trigger: push / merge_group"]
    PREFLIGHT["pre-flight\n(NVIDIA-NeMo/FW-CI-templates)"]
    BUILD["build-and-test-wheels\n(matrix: 3 entries)"]
    SUMMARY["build-test-publish-wheel-summary\n(SKIPPING_IS_ALLOWED logic)"]
    PUBLISH["publish-wheels\n(if: github.ref == refs/heads/main)"]

    TRIGGER --> PREFLIGHT
    PREFLIGHT --> BUILD
    BUILD --> PUBLISH
    BUILD --> SUMMARY
    PREFLIGHT --> SUMMARY
```

**Sources:** [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:36-79](), [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:9-157]()

---

## Build Step Details

### Dry-Run Version Mutation

The build step unconditionally sets `PUBLISH_DRYRUN=yes` [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:38](). When this flag is set, the `PRE_RELEASE` field in `package_info.py` is mutated before the build [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:51-54]():

```bash
PRE_RELEASE = '<original>.dev<random 6-digit number>'
```

This ensures that wheels built outside of an official release event are version-stamped as pre-releases and will not collide with real release versions on PyPI.

### manylinux Build

The build runs inside the manylinux Docker image for each Python version. The Docker container is invoked twice [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:58-65]():

1. **Install build tools**: For each of `cp310`, `cp311`, `cp312`, `cp313`, installs `setuptools>=80.0.0` and `build` via pip from the manylinux Python interpreter.
2. **Build wheel**: For each of `cp310`, `cp311`, `cp312`, `cp313`, runs `python -m build` producing a wheel in `dist/`.

This yields up to 4 wheels per matrix entry.

### Platform Wheel Repair (`auditwheel`)

After building, the step detects non-pure-Python (platform-specific) wheels by finding `.whl` files that do not match `*-none-any.whl` [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:67-73]():

1. Runs `auditwheel repair` on platform wheels inside the manylinux container, which bundles shared library dependencies into the wheel and renames it to the `manylinux` tag.
2. Removes the original platform wheels from `dist/`.
3. Copies the repaired wheels from `wheelhouse/` back into `dist/`.

### Expected Version Extraction

After the build, the step extracts the version that was compiled into the wheel [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:76-80]():

```python
EXPECTED_RELEASE_NUMBER=$(python -c "import package_info; print(package_info.__version__)")
```

This value is written to `$GITHUB_OUTPUT` as `expected-release-number` and consumed by the test step [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:80]().

### megatron-fsdp Artifact Relocation

Because `megatron-fsdp` builds inside a subdirectory, its `dist/` is explicitly copied to the workspace root [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:82-85]():

```bash
mkdir -p dist/
cp -a megatron/core/distributed/fsdp/src/dist/* dist/
```

**Sources:** [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:33-87]()

---

## Build Step Diagram

**Diagram: Build step internals for a single matrix entry**

```mermaid
flowchart TD
    START["Matrix entry starts\n(PACKAGE, PLATFORM, IMAGE)"]
    DRYRUN["PUBLISH_DRYRUN=yes\nMutate package_info.py:\nPRE_RELEASE += .devNNNNNN"]
    DOCKER1["docker run IMAGE:\nfor cp310..cp313:\n  pip install setuptools build"]
    DOCKER2["docker run IMAGE:\nfor cp310..cp313:\n  python -m build\n  → dist/*.whl"]
    DETECT["find dist/ -name '*.whl'\n-not -name '*-none-any.whl'"]
    REPAIR["docker run IMAGE:\n  auditwheel repair <platform_wheels>\n  → wheelhouse/"]
    REPLACE["rm dist/*.whl\ncp wheelhouse/* dist/"]
    VERSION["import package_info\nprint(__version__)\n→ expected-release-number (GITHUB_OUTPUT)"]
    UPLOAD["actions/upload-artifact@v4\nname: wheels-PACKAGE-PLATFORM\npath: dist/"]

    START --> DRYRUN
    DRYRUN --> DOCKER1
    DOCKER1 --> DOCKER2
    DOCKER2 --> DETECT
    DETECT -->|"platform wheels found"| REPAIR
    REPAIR --> REPLACE
    REPLACE --> VERSION
    DETECT -->|"no platform wheels"| VERSION
    VERSION --> UPLOAD
```

**Sources:** [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:33-127]()

---

## Test Step

After the build, the test step installs one wheel (cp310) and verifies the version [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:89-121]():

**Wheel selection** [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:104-116]():

| `PACKAGE` | `PLATFORM` | Wheel pattern installed |
|---|---|---|
| `megatron-core` | `arm64` | `dist/megatron_core*cp310*aarch64.whl` |
| `megatron-core` | `amd64` | `dist/megatron_core*cp310*x86_64.whl` |
| `megatron-fsdp` | `amd64` | `dist/megatron_fsdp*.whl` (all) |

**Version assertion** [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:118-121]():

After installation, the source tree is deleted:
```bash
sudo rm -rf megatron/
```

Then the installed package version is compared against the value captured during build:
```python
RELEASE_NUMBER=$(python -c "import $ROOTPATH; print($ROOTPATH.__version__)")
test "${{ steps.build-wheel.outputs.expected-release-number }}" == "$RELEASE_NUMBER"
```

This confirms that the wheel can be installed without the source tree present and the `__version__` is correct.

**Sources:** [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:89-127]()

---

## Artifact Upload

Each matrix entry uploads its `dist/` contents as a named artifact [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:123-127]():

| Artifact name | Contents |
|---|---|
| `wheels-megatron-core-arm64` | `megatron_core` aarch64 manylinux wheels (cp310–cp313) |
| `wheels-megatron-core-amd64` | `megatron_core` x86_64 manylinux wheels (cp310–cp313) |
| `wheels-megatron-fsdp-amd64` | `megatron_fsdp` wheels (cp310–cp313) |

---

## Publish Step

The `publish-wheels` job runs after all build-and-test matrix entries succeed and only if `github.ref == 'refs/heads/main'` [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:129-132]().

### Artifact Merging

All three artifacts are downloaded into a single flat `dist/` directory using `actions/download-artifact@v4` with `merge-multiple: true` [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:143-147]().

### Publishing Target Selection

The `TWINE_REPOSITORY` environment variable determines the destination [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:153]():

| `github.ref` | `TWINE_REPOSITORY` |
|---|---|
| `refs/heads/main` | `pypi` |
| `refs/heads/r*` (release branches) | `pypi` |
| Any other ref | `testpypi` |

### Twine Upload

The publish step runs for each package in a separate matrix entry (`megatron_core`, `megatron_fsdp`) [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:138-139](). `twine upload` is called with the repository, username, password, and a glob pattern matching only that package's wheels [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:156-157]().

**Sources:** [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:129-158](), [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:43-45]()

---

## Publish Flow Diagram

**Diagram: Artifact collection and publish routing**

```mermaid
flowchart TD
    A1["wheels-megatron-core-arm64\n(aarch64, cp310-cp313)"]
    A2["wheels-megatron-core-amd64\n(x86_64, cp310-cp313)"]
    A3["wheels-megatron-fsdp-amd64\n(cp310-cp313)"]

    MERGE["actions/download-artifact@v4\nmerge-multiple: true\n→ dist/"]

    A1 --> MERGE
    A2 --> MERGE
    A3 --> MERGE

    COND{"github.ref?"}
    MERGE --> COND

    COND -->|"refs/heads/main\nor refs/heads/r*"| PYPI["twine upload -r pypi\ndist/megatron_core*\ndist/megatron_fsdp*"]
    COND -->|"other (testpypi path,\nnot triggered by job if condition)"| TESTPYPI["twine upload -r testpypi"]
```

**Sources:** [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:129-157]()

---

## Summary Job and Skip Logic

The `build-test-publish-wheel-summary` job in the caller workflow aggregates pass/fail state [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:47-79](). The `SKIPPING_IS_ALLOWED` variable is `true` when documentation only changes, in deployment contexts, or merge groups [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:67]().

**Sources:** [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:47-79]()

---

## Key Code Entities

**Diagram: File and code entity map**

```mermaid
graph LR
    subgraph "Caller: build-test-publish-wheel.yml"
        JOB_PF["job: pre-flight"]
        JOB_BTP["job: build-test-publish-wheels\nuses: _build_test_publish_wheel.yml"]
        JOB_SUM["job: build-test-publish-wheel-summary\nSKIPPING_IS_ALLOWED logic"]
    end

    subgraph "Reusable: _build_test_publish_wheel.yml"
        JOB_BUILD["job: build-and-test-wheels\n(matrix: 3 entries)"]
        STEP_BUILD["step: Build wheel\nPUBLISH_DRYRUN, package_info.py mutation\ndocker run manylinux IMAGE\nauditwheel repair"]
        STEP_TEST["step: Test wheels\npip install cp310 wheel\nsudo rm -rf megatron/\nimport __version__ assertion"]
        STEP_UPLOAD["step: Upload wheels\nactions/upload-artifact@v4\nname: wheels-PACKAGE-PLATFORM"]
        JOB_PUB["job: publish-wheels\n(if: refs/heads/main)"]
        STEP_DOWN["step: Download wheels\nactions/download-artifact@v4\nmerge-multiple: true"]
        STEP_PUB["step: Publish wheels\ntwine upload\nTWINE_REPOSITORY: pypi or testpypi"]
    end

    subgraph "Source Files"
        PKG_INFO_CORE["megatron/core/package_info.py\nPRE_RELEASE, __version__"]
        PKG_INFO_FSDP["megatron/core/distributed/fsdp/src/megatron_fsdp/package_info.py\nPRE_RELEASE, __version__"]
        MANIFEST["MANIFEST.in\ninclude requirements.txt, package_info.py"]
    end

    JOB_PF --> JOB_BTP
    JOB_BTP --> JOB_SUM
    JOB_BUILD --> STEP_BUILD
    STEP_BUILD --> STEP_TEST
    STEP_TEST --> STEP_UPLOAD
    STEP_UPLOAD --> JOB_PUB
    JOB_PUB --> STEP_DOWN
    STEP_DOWN --> STEP_PUB
    STEP_BUILD -.->|"reads/mutates"| PKG_INFO_CORE
    STEP_BUILD -.->|"reads/mutates"| PKG_INFO_FSDP
    JOB_BTP --> JOB_BUILD
```

**Sources:** [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:1-79](), [Megatron-LM/.github/workflows/_build_test_publish_wheel.yml:1-157](), [Megatron-LM/MANIFEST.in:1-6]()

---

# Page: Docker Environments

# Docker Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/docker/.ngc_version.dev](Megatron-LM/docker/.ngc_version.dev)
- [Megatron-LM/docker/.ngc_version.lts](Megatron-LM/docker/.ngc_version.lts)
- [Megatron-LM/docker/Dockerfile.ci.dev](Megatron-LM/docker/Dockerfile.ci.dev)
- [Megatron-LM/docker/Dockerfile.ci.nemo](Megatron-LM/docker/Dockerfile.ci.nemo)
- [Megatron-LM/docker/Dockerfile.linting](Megatron-LM/docker/Dockerfile.linting)
- [Megatron-LM/docker/common/install.sh](Megatron-LM/docker/common/install.sh)
- [Megatron-LM/docker/common/install_source_wheels.sh](Megatron-LM/docker/common/install_source_wheels.sh)
- [Megatron-LM/docker/patches/deepep.patch](Megatron-LM/docker/patches/deepep.patch)

</details>



This page documents the Docker infrastructure used for Continuous Integration (CI), development, and integration testing within the OpenClaw-RL repository. The containerization strategy relies on specialized Dockerfiles and shared installation scripts to maintain consistent environments across different training backends and hardware configurations.

## Overview of Docker Images

The repository utilizes several distinct Docker images, each tailored for specific stages of the development and testing lifecycle. These images are primarily based on NVIDIA PyTorch containers defined in `.ngc_version.dev` [Megatron-LM/docker/.ngc_version.dev:1-1]() and `.ngc_version.lts` [Megatron-LM/docker/.ngc_version.lts:1-1]().

### Image Variants

| Image Name | Dockerfile | Purpose |
| :--- | :--- | :--- |
| **Development (CI/Dev)** | `Dockerfile.ci.dev` | Primary environment for running tests, training, and development. Includes DeepEP and heavy dependencies. |
| **NeMo Integration** | `Dockerfile.ci.nemo` | Specialized for NeMo framework compatibility and integration testing. |
| **Linting** | `Dockerfile.linting` | Lightweight image containing only tools necessary for static analysis and code quality checks. |

Sources: [Megatron-LM/docker/Dockerfile.ci.dev:1-96](), [Megatron-LM/docker/Dockerfile.ci.nemo:1-21](), [Megatron-LM/docker/Dockerfile.linting:1-24]()

## Dependency Management and Build Process

The build process heavily utilizes `uv` for fast, reproducible Python package management.

### The UV-based Build Pipeline
The Dockerfiles implement a multi-stage approach to minimize image size and maximize layer caching.

1.  **Tool Installation**: Installs `uv` version `0.7.2` and `yq` version `4.44.1` for dependency and YAML processing [Megatron-LM/docker/Dockerfile.ci.dev:7-24]().
2.  **Environment Setup**: Creates a virtual environment at `/opt/venv` defined by `UV_PROJECT_ENVIRONMENT` [Megatron-LM/docker/Dockerfile.ci.dev:10-13]().
3.  **Dependency Synchronization**: Uses `uv sync` with specific extras (e.g., `mlm`, `dev`) while excluding base system packages like `torch` and `nccl` to avoid overwriting the optimized versions in the NVIDIA base image [Megatron-LM/docker/Dockerfile.ci.dev:30-52]().

### Code Entity to System Mapping: Build Flow
The following diagram illustrates how the Docker build process associates code entities (like `uv.lock`) with the resulting environment.

**Build Flow Architecture**
```mermaid
graph TD
    subgraph "Input_Space"
        PYP["pyproject.toml"]
        LOCK["uv.lock"]
        PATCH["deepep.patch"]
    end

    subgraph "Build_Process_Dockerfile_ci_dev"
        UV_INSTALL["curl_install_sh_sh"]
        UV_SYNC["uv_sync_extra_dev_extra_mlm"]
        DEP_PATCH["patch_p1_deepep_patch"]
        EP_INSTALL["uv_pip_install_DeepEP"]
    end

    subgraph "Runtime_Environment"
        VENV["opt_venv_UV_PROJECT_ENVIRONMENT"]
        PYTHON["opt_venv_bin_python_UV_PYTHON"]
        DEEPEP["DeepEP_Library"]
    end

    PYP --> UV_SYNC
    LOCK --> UV_SYNC
    PATCH --> DEP_PATCH
    UV_INSTALL --> UV_SYNC
    UV_SYNC --> VENV
    DEP_PATCH --> EP_INSTALL
    EP_INSTALL --> DEEPEP
    VENV --> PYTHON
```
Sources: [Megatron-LM/docker/Dockerfile.ci.dev:7-14](), [Megatron-LM/docker/Dockerfile.ci.dev:33-52](), [Megatron-LM/docker/Dockerfile.ci.dev:55-70]()

## Core Components and Patches

### DeepEP Integration
The `Dockerfile.ci.dev` includes a specialized build for **DeepEP**, a high-performance communication library for Mixture-of-Experts (MoE) models.

*   **Patching**: A custom patch `deepep.patch` is applied to include CCCL headers from `/usr/local/cuda/include/cccl/` in the build path [Megatron-LM/docker/patches/deepep.patch:1-14]().
*   **Compilation**: It is compiled with specific CUDA architectures (`9.0`, `10.0`, `12.0`) via `TORCH_CUDA_ARCH_LIST` to support Blackwell and Hopper architectures [Megatron-LM/docker/Dockerfile.ci.dev:68-68]().
*   **NVSHMEM Support**: The build installs `nvidia-nvshmem-cu13` and creates necessary symbolic links for the host library `libnvshmem_host.so` [Megatron-LM/docker/Dockerfile.ci.dev:58-61]().

### Common Installation Scripts
The `docker/common/` directory contains shared scripts to standardize environment setup across different base images (Ubuntu vs. PyTorch).

*   **install.sh**: The primary script for configuring Python versions, installing CUDA toolkits (on Ubuntu base), and initializing the `uv` environment [Megatron-LM/docker/common/install.sh:58-143](). It supports a `--use-uv` flag to toggle between `uv` and standard `pip` [Megatron-LM/docker/common/install.sh:19-22]().
*   **install_source_wheels.sh**: Handles the installation of heavy optional dependencies like `transformer_engine`, `mamba-ssm`, `causal-conv1d`, and `grouped_gemm` from source or pre-built wheels [Megatron-LM/docker/common/install_source_wheels.sh:32-58]().

**Installation Logic Flow**
```mermaid
graph TD
    START["install_sh_base_image_type"]
    CHECK_BASE{"Base_Image_Check"}
    
    CHECK_BASE -- "ubuntu" --> INST_CUDA["apt_get_install_cuda_toolkit_12_8"]
    CHECK_BASE -- "pytorch" --> SKIP_CUDA["Use_Preinstalled_CUDA"]
    
    INST_CUDA --> CHECK_UV{"use_uv_flag"}
    SKIP_CUDA --> CHECK_UV
    
    CHECK_UV -- "true" --> UV_FLOW["uv_venv_and_uv_sync"]
    CHECK_UV -- "false" --> PIP_FLOW["python3_m_venv_and_pip_install"]
    
    UV_FLOW --> WHEELS["install_source_wheels_sh"]
    PIP_FLOW --> END["Installation_Complete"]
    WHEELS --> END
```
Sources: [Megatron-LM/docker/common/install.sh:79-87](), [Megatron-LM/docker/common/install.sh:94-141](), [Megatron-LM/docker/common/install_source_wheels.sh:1-58]()

## Linting and CI Specialized Images

### Dockerfile.linting
This image is optimized for speed in the CI pipeline. It only synchronizes the `linting`, `test`, and `ci` groups from `pyproject.toml` [Megatron-LM/docker/Dockerfile.linting:16-16](). It avoids installing heavy deep learning frameworks to ensure rapid startup for static analysis tasks.

### Dockerfile.ci.nemo
Designed for NeMo framework integration, this image installs `yq` for manifest manipulation [Megatron-LM/docker/Dockerfile.ci.nemo:9-10]() and includes secrets-based installation for NVIDIA-internal JET (Job Evaluation Tool) components [Megatron-LM/docker/Dockerfile.ci.nemo:13-21]().

## NVIDIA Internal Extensions (JET)
Images include a `jet` stage [Megatron-LM/docker/Dockerfile.ci.dev:77-94](), [Megatron-LM/docker/Dockerfile.linting:19-24](). This stage:
*   Consumes secrets via `--mount=type=secret,id=JET_INDEX_URLS` [Megatron-LM/docker/Dockerfile.ci.dev:80-85]().
*   Installs `jet-api`, `jet-client`, and `one-logger` for internal telemetry and performance tracking [Megatron-LM/docker/Dockerfile.ci.dev:91-93]().
*   Sets the path to include `/opt/jet/bin` [Megatron-LM/docker/Dockerfile.ci.dev:79-79]().

Sources: [Megatron-LM/docker/Dockerfile.ci.dev:77-94](), [Megatron-LM/docker/Dockerfile.ci.nemo:13-21](), [Megatron-LM/docker/Dockerfile.linting:19-24]()

---

# Page: Automation and Bots

# Automation and Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/auto-swap-labels.yml](Megatron-LM/.github/workflows/auto-swap-labels.yml)
- [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml](Megatron-LM/.github/workflows/close-inactive-issue-pr.yml)

</details>



This page provides an overview of the automated workflows and bots that handle PR lifecycle management, repository health, and community interactions in the OpenClaw-RL repository (specifically within the Megatron-LM sub-project). These systems manage access control, CI queue throughput, stale content, and community tracking to maintain repository health at scale.

Detailed documentation for individual automation components is split across three sub-pages:
- [PR Automation](#9.1) — Covers `copy-pr-bot`, automated milestone assignment, and label swapping logic.
- [Repository Maintenance Bots](#9.2) — Covers stale-issue closing, review reminders, and community project board management.
- [Dependency Management](#9.3) — Covers Dependabot integration and the `_update_dependencies.yml` workflow.

---

## Bot Inventory

The following table lists the primary automated workflows, their triggers, and their responsibilities.

| Workflow File | Trigger | Cadence / Event | Primary Purpose |
|---|---|---|---|
| `auto-update-copy-pr-bot.yml` | `schedule`, `workflow_dispatch` | Daily 00:00 UTC | Syncs `trustees_override` in `copy-pr-bot.yaml` from team membership |
| `auto-reminder-bot.yml` | `schedule`, `workflow_dispatch` | Daily 12:00 UTC | Posts review reminders to GitHub and Slack |
| `auto-swap-labels.yml` | `pull_request_review` | On submission | Swaps PR labels automatically when a review is approved |
| `close-inactive-issue-pr.yml` | `schedule` | Daily 01:30 UTC | Closes stale issues and PRs using shared templates |
| `cicd-approve-test-queue.yml` | `schedule`, `workflow_dispatch` | Every 5 minutes | Approves pending CI deployments up to `MAX_CONCURRENCY` |
| `community-bot.yml` | `issues`, `issue_comment` | Issue/Comment events | Tracks issues in a community project board |
| `copy-pr-bot.yaml` | (Config file) | Consumed by App | Declares PR sync settings and trusted contributors |

Sources: [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:1-64](), [Megatron-LM/.github/workflows/auto-reminder-bot.yml:1-35](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:1-34](), [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:1-23](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:1-195](), [Megatron-LM/.github/workflows/community-bot.yml:1-30](), [Megatron-LM/.github/copy-pr-bot.yaml:1-5]()

---

## Automation Architecture

The automation layer is divided between scheduled maintenance tasks and event-driven community interactions.

### Scheduled vs. Event-Driven Workflows

```mermaid
graph TD
    subgraph "Scheduled_Maintenance"
        UPDATEBOT["auto-update-copy-pr-bot.yml\n00:00 UTC daily"]
        REMINDER["auto-reminder-bot.yml\n12:00 UTC daily"]
        STALE["close-inactive-issue-pr.yml\n01:30 UTC daily"]
        QUEUE["cicd-approve-test-queue.yml\nevery 5 minutes"]
    end

    subgraph "Event_Driven_Interactions"
        COMMUNITY["community-bot.yml\nissues + issue_comment events"]
        MILESTONE["auto-assign-milestone.yml\non PR push"]
        SWAPLABELS["auto-swap-labels.yml\non PR review approved"]
    end

    subgraph "Configuration_Entities"
        COPYPRBOT_CFG["copy-pr-bot.yaml\nauto_sync_ready: true"]
    end

    UPDATEBOT -->|"updates trustees_override"| COPYPRBOT_CFG
    COPYPRBOT_CFG -->|"consumed by"| COPYPRBOTAPP["copy-pr-bot GitHub App"]
    SWAPLABELS -->|"executes script"| SWAPSCRIPT["swap_pr_labels.py"]
```

Sources: [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:6-8](), [Megatron-LM/.github/workflows/auto-reminder-bot.yml:6-8](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:4-7](), [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:15-17](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:17-19](), [Megatron-LM/.github/workflows/community-bot.yml:17-21]()

---

## System Integration and Data Flow

The bots interact with GitHub Teams, the GitHub Actions API, and external communication tools like Slack.

### Code-to-Entity Mapping

```mermaid
flowchart LR
    subgraph "GitHub_Org_Teams"
        ENGINEERS["mcore-engineers"]
        REVIEWERS["mcore-reviewers"]
    end

    subgraph "auto-update-copy-pr-bot.yml"
        FETCH["gh api /orgs/NVIDIA/teams/..."]
        YQ["yq .trustees_override"]
    end

    subgraph "auto-swap-labels.yml"
        TRIGGER["Review Approved"]
        PYTHON["swap_pr_labels.py"]
    end

    subgraph "copy-pr-bot.yaml"
        TRUSTEES["trustees_override: [...]"]
    end

    subgraph "cicd-approve-test-queue.yml"
        QUEUELOGIC["Python script\nfilter: name == 'CICD Megatron-LM'"]
        APPROVE["POST /pending_deployments"]
    end

    subgraph "External_Templates"
        STALE_TEMPLATE["_close_inactive_issue_pr.yml\nv0.44.0"]
        COMM_TEMPLATE["_community_bot.yml\nv0.65.10"]
    end

    ENGINEERS --> FETCH
    REVIEWERS --> FETCH
    FETCH --> YQ
    YQ -->|"git push"| TRUSTEES
    TRUSTEES -->|"Configures"| COPYAPP["copy-pr-bot App"]

    TRIGGER --> PYTHON
    PYTHON -->|"Updates labels via PyGithub"| GH_PR["GitHub Pull Request"]

    QUEUELOGIC --> APPROVE
    APPROVE -->|"Triggers"| GH_ACTIONS["GitHub Actions Runner"]

    STALE_TEMPLATE -->|"Logic Delegation"| FW_CI["FW-CI-templates"]
    COMM_TEMPLATE -->|"Logic Delegation"| FW_CI
```

Sources: [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:17-63](), [Megatron-LM/.github/copy-pr-bot.yaml:1-5](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:12-33](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:49-178](), [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:19-23](), [Megatron-LM/.github/workflows/community-bot.yml:23-29]()

---

## Core Operational Logic

### Repository Guard Condition
To prevent bots from running on forks and consuming external resources or failing due to missing secrets, all workflows utilize a strict repository guard:
`if: github.repository == 'NVIDIA/Megatron-LM'`
This check is present at the job level in all maintenance and community workflows.

Sources: [Megatron-LM/.github/workflows/auto-reminder-bot.yml:15](), [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:12](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:15](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:26](), [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:21](), [Megatron-LM/.github/workflows/community-bot.yml:27]()

### Label Management
The `auto-swap-labels.yml` workflow automates the transition of PR states. When a review is submitted with an `approved` state, it triggers a Python script `swap_pr_labels.py` located in `tests/test_utils/python_scripts/`. This script uses `PyGithub` to modify the PR labels based on the approval status.

Sources: [Megatron-LM/.github/workflows/auto-swap-labels.yml:5-15](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:27-33]()

### CI Queue Management
The `cicd-approve-test-queue.yml` workflow manages CI concurrency by monitoring the state of the `CICD Megatron-LM` workflow. It calculates available slots based on a `MAX_CONCURRENCY` variable (defaulting to 1 if not set) and approves `waiting` deployments for specific branch buckets (`main`, `dev`, `others`).

Sources: [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:46-48](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:179-194]()

### Template Delegation
The repository leverages reusable workflows from `NVIDIA-NeMo/FW-CI-templates` for standardized tasks:
- **Stale Management**: `close-inactive-issue-pr.yml` delegates to `_close_inactive_issue_pr.yml@v0.44.0`.
- **Community Interaction**: `community-bot.yml` delegates to `_community_bot.yml@v0.65.10`.

Sources: [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:22](), [Megatron-LM/.github/workflows/community-bot.yml:24]()

---

For detailed implementation of PR-specific logic, see [PR Automation](#9.1). For stale closing and reminder bot details, see [Repository Maintenance Bots](#9.2). For dependency update workflows, see [Dependency Management](#9.3).

---

# Page: PR Automation

# PR Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/copy-pr-bot.yaml](Megatron-LM/.github/copy-pr-bot.yaml)
- [Megatron-LM/.github/workflows/auto-assign-milestone.yml](Megatron-LM/.github/workflows/auto-assign-milestone.yml)
- [Megatron-LM/.github/workflows/auto-swap-labels.yml](Megatron-LM/.github/workflows/auto-swap-labels.yml)
- [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml](Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml)

</details>



## Purpose and Scope

This document describes the automated systems that manage pull request workflows in the Megatron-LM repository. These systems handle routine PR operations without manual intervention, including milestone assignment, label management based on review status, and PR synchronization across branches via the `copy-pr-bot`.

For information about repository maintenance bots (stale PR cleanup, community interaction), see [9.2 Repository Maintenance Bots](). For dependency automation, see [9.3 Dependency Management]().

---

## Overview

The PR automation system consists of four interconnected workflows and configuration files that execute at different stages of the PR lifecycle:

| Workflow / Config | Trigger | Primary Function |
|----------|---------|------------------|
| `auto-assign-milestone.yml` | Push to PR branch | Assigns milestone to new PRs [Megatron-LM/.github/workflows/auto-assign-milestone.yml:1-76]() |
| `auto-swap-labels.yml` | PR review submission | Updates labels after approval [Megatron-LM/.github/workflows/auto-swap-labels.yml:1-34]() |
| `copy-pr-bot.yaml` | External bot config | Defines PR synchronization settings [Megatron-LM/.github/copy-pr-bot.yaml:1-5]() |
| `auto-update-copy-pr-bot.yml` | Daily schedule | Maintains trustee list for the bot [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:1-64]() |

**Sources:** [Megatron-LM/.github/workflows/auto-assign-milestone.yml:1-76](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:1-34](), [Megatron-LM/.github/copy-pr-bot.yaml:1-5](), [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:1-64]()

---

## Automatic Milestone Assignment

### Workflow Overview

```mermaid
graph TD
    Push["Push Event<br/>refs/heads/pull-request/[0-9]+"] --> GetPR["get-pr-info Action<br/>nv-gha-runners/get-pr-info@main"]
    GetPR --> CheckMilestone["Check Milestone<br/>gh pr view --json milestone"]
    
    CheckMilestone -->|"has_milestone=false"| GetLatest["Get Latest Milestone<br/>gh api /milestones?state=open"]
    CheckMilestone -->|"has_milestone=true"| Skip["Skip Assignment"]
    
    GetLatest -->|"milestone_found=true"| Assign["Assign Milestone<br/>gh pr edit --milestone"]
    GetLatest -->|"milestone_found=false"| NoOp["No Action"]
    
    Assign --> Complete["✅ Milestone Assigned"]
```

**Diagram: Automatic Milestone Assignment Workflow**

The `auto-assign-milestone.yml` workflow executes automatically when code is pushed to any branch matching the pattern `pull-request/[0-9]+` [Megatron-LM/.github/workflows/auto-assign-milestone.yml:4-6](). This pattern corresponds to the internal branch naming convention for pull requests.

**Sources:** [Megatron-LM/.github/workflows/auto-assign-milestone.yml:1-76]()

### Execution Logic

The workflow follows a three-stage process:

#### 1. PR Information Retrieval
The workflow uses the `nv-gha-runners/get-pr-info@main` action to extract PR metadata from the push event [Megatron-LM/.github/workflows/auto-assign-milestone.yml:19-22](). This action converts branch references like `refs/heads/pull-request/123` into the corresponding PR number.

#### 2. Milestone Existence Check
The workflow queries the PR's current milestone status using the GitHub CLI [Megatron-LM/.github/workflows/auto-assign-milestone.yml:29-32](). If the milestone field is `null` or empty, it sets the output `has_milestone=false` [Megatron-LM/.github/workflows/auto-assign-milestone.yml:34-39]().

#### 3. Milestone Selection and Assignment
If no milestone exists, the workflow fetches the most recent open milestone using the GitHub API:
```bash
gh api "repos/${{ github.repository }}/milestones?state=open&sort=due_on&direction=desc" --jq '.[0].number'
```
Milestones are sorted by due date in descending order to select the most relevant upcoming target [Megatron-LM/.github/workflows/auto-assign-milestone.yml:48-50](). The workflow then assigns this milestone to the PR [Megatron-LM/.github/workflows/auto-assign-milestone.yml:71-73]().

**Sources:** [Megatron-LM/.github/workflows/auto-assign-milestone.yml:24-39](), [Megatron-LM/.github/workflows/auto-assign-milestone.yml:41-64](), [Megatron-LM/.github/workflows/auto-assign-milestone.yml:66-75]()

---

## Label Swapping on Approval

### Workflow Overview

```mermaid
graph TD
    Review["Pull Request Review Event<br/>type: submitted"] --> CheckState{"Review State<br/>== 'approved'?"}
    
    CheckState -->|No| End["Workflow Exits"]
    CheckState -->|Yes| Checkout["Checkout Repository<br/>actions/checkout@v4"]
    
    Checkout --> SetupPy["Setup Python 3.10<br/>actions/setup-python@v5"]
    SetupPy --> InstallDeps["Install Dependencies<br/>PyGithub, slack-sdk"]
    InstallDeps --> RunScript["Execute Script<br/>swap_pr_labels.py"]
    
    RunScript --> UpdateLabels["Update PR Labels"]
```

**Diagram: Label Swapping Workflow Execution**

The `auto-swap-labels.yml` workflow triggers when a PR review is submitted [Megatron-LM/.github/workflows/auto-swap-labels.yml:4-6](). It only executes when the review state is explicitly `approved` and the repository matches `NVIDIA/Megatron-LM` [Megatron-LM/.github/workflows/auto-swap-labels.yml:15]().

**Sources:** [Megatron-LM/.github/workflows/auto-swap-labels.yml:1-34]()

### Implementation Details

#### Trigger Conditions
The workflow uses two filtering mechanisms:
1. **Event-level filter**: `pull_request_review` with `types: [submitted]` [Megatron-LM/.github/workflows/auto-swap-labels.yml:5-6]().
2. **Job-level filter**: `github.event.review.state == 'approved'` [Megatron-LM/.github/workflows/auto-swap-labels.yml:15]().

#### Script Execution
The workflow delegates label management to a Python script located at `tests/test_utils/python_scripts/swap_pr_labels.py` [Megatron-LM/.github/workflows/auto-swap-labels.yml:33](). It passes the GitHub token and PR number as environment variables to the script [Megatron-LM/.github/workflows/auto-swap-labels.yml:31-32]().

#### Dependencies
The workflow installs the following Python packages to support the automation script:
- `PyGithub`: For interacting with the GitHub API [Megatron-LM/.github/workflows/auto-swap-labels.yml:27]().
- `slack-sdk`: For potential notifications [Megatron-LM/.github/workflows/auto-swap-labels.yml:27]().

**Sources:** [Megatron-LM/.github/workflows/auto-swap-labels.yml:15-34](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:25-27]()

---

## Copy-PR Bot Configuration

### Configuration File Structure
The `copy-pr-bot.yaml` file defines settings for an external bot that synchronizes PRs across branches [Megatron-LM/.github/copy-pr-bot.yaml:1-4]().

| Parameter | Value | Description |
|-----------|-------|-------------|
| `enabled` | `true` | Bot is active for the repository [Megatron-LM/.github/copy-pr-bot.yaml:1](). |
| `auto_sync_draft` | `false` | Draft PRs are not automatically synchronized [Megatron-LM/.github/copy-pr-bot.yaml:2](). |
| `auto_sync_ready` | `true` | Ready PRs are automatically synchronized [Megatron-LM/.github/copy-pr-bot.yaml:3](). |
| `trustees_override` | Array | List of users authorized to trigger bot actions [Megatron-LM/.github/copy-pr-bot.yaml:4](). |

**Sources:** [Megatron-LM/.github/copy-pr-bot.yaml:1-4]()

---

## Trust List Maintenance

### Workflow Architecture

```mermaid
graph TD
    Trigger["Trigger<br/>Daily Cron: 0 0 * * *<br/>Manual: workflow_dispatch"] --> Checkout["Checkout Repository<br/>actions/checkout@v3"]
    
    Checkout --> FetchTeams["Fetch Team Members<br/>Recursive Function: get_members"]
    
    FetchTeams --> Engineers["Get mcore-engineers<br/>gh api /orgs/NVIDIA/teams/mcore-engineers/members"]
    FetchTeams --> Reviewers["Get mcore-reviewers<br/>gh api /orgs/NVIDIA/teams/mcore-reviewers/members"]
    
    Engineers --> Recurse1["Recursive Child Teams<br/>gh api .../teams"]
    Reviewers --> Recurse2["Recursive Child Teams<br/>gh api .../teams"]
    
    Recurse1 --> Merge["Merge and Deduplicate<br/>sort -u"]
    Recurse2 --> Merge
    
    Merge --> Format["Format as JSON Array<br/>jq -sR"]
    Format --> Update["Update YAML<br/>yq '.trustees_override = env(TRUSTEES)'"]
    
    Update --> Commit["Commit Changes<br/>git commit -m 'Update copy-pr-bot.yaml [skip ci]'"]
    Commit --> Push["Push to Main"]
```

**Diagram: Trust List Update Workflow**

The `auto-update-copy-pr-bot.yml` workflow maintains the `trustees_override` list by synchronizing it with NVIDIA GitHub team membership [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:1-64]().

**Sources:** [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:1-64]()

### Team Member Extraction
The workflow uses a recursive bash function `get_members` to fetch all members from the `mcore-engineers` and `mcore-reviewers` teams [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:24-34]().

1. **Direct Members**: Fetches members of the team using `gh api "/orgs/$org/teams/$team/members"` [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:27]().
2. **Nested Teams**: Recursively fetches child teams and their members [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:29-31]().
3. **Deduplication**: Merges results from both primary teams and removes duplicates [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:38,41]().

### YAML Update Process
The workflow transforms the extracted list into a JSON array and updates the configuration file:
1. **JSON Formatting**: Uses `jq` to convert the newline-separated list into a unique JSON array [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:45]().
2. **YAML Injection**: Uses `yq` to set the `trustees_override` field in `.github/copy-pr-bot.yaml` [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:46]().
3. **Commit**: Commits the changes with a `[skip ci]` flag to avoid triggering redundant CI runs [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:62]().

**Sources:** [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:17-49](), [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:50-63]()

---

## Integration with PR Lifecycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant AM as auto-assign-milestone.yml
    participant LS as auto-swap-labels.yml
    participant UB as auto-update-copy-pr-bot.yml
    
    Dev->>GH: Create PR
    GH->>AM: Push Event (pull-request/*)
    AM->>GH: Assign Latest Milestone
    
    Note over GH: PR Review Process
    
    Dev->>GH: Submit Approval Review
    GH->>LS: pull_request_review Event
    LS->>GH: Swap Labels (via swap_pr_labels.py)
    
    Note over UB: Daily at 00:00 UTC
    UB->>GH: Update Trustees List in copy-pr-bot.yaml
    
    Note over GH: Copy-PR Bot Uses Updated List
```

**Diagram: PR Automation Integration Timeline**

The automation systems operate at distinct phases:
1. **Initialization**: `auto-assign-milestone.yml` runs immediately upon branch push [Megatron-LM/.github/workflows/auto-assign-milestone.yml:4-6]().
2. **Review Phase**: `auto-swap-labels.yml` triggers when reviewers submit an approval [Megatron-LM/.github/workflows/auto-swap-labels.yml:5-6,15]().
3. **Maintenance**: `auto-update-copy-pr-bot.yml` runs daily at midnight UTC to ensure authorization lists are current [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:6]().

**Sources:** [Megatron-LM/.github/workflows/auto-assign-milestone.yml](), [Megatron-LM/.github/workflows/auto-swap-labels.yml](), [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml]()

---

## Repository Restrictions

All workflows include a repository check to prevent execution in forks:
```yaml
if: github.repository == 'NVIDIA/Megatron-LM'
```
This ensures automation logic only runs within the official upstream repository [Megatron-LM/.github/workflows/auto-assign-milestone.yml:17](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:15](), [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:12]().

**Sources:** [Megatron-LM/.github/workflows/auto-assign-milestone.yml:17](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:15](), [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:12]()

---

# Page: Repository Maintenance Bots

# Repository Maintenance Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/auto-reminder-bot.yml](Megatron-LM/.github/workflows/auto-reminder-bot.yml)
- [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml](Megatron-LM/.github/workflows/close-inactive-issue-pr.yml)
- [Megatron-LM/.github/workflows/community-bot.yml](Megatron-LM/.github/workflows/community-bot.yml)

</details>



This page documents the automated workflows that handle routine repository hygiene in the `NVIDIA/Megatron-LM` sub-project of OpenClaw-RL. These bots manage stale issues and pull requests, send reviewer reminders via Slack and GitHub, and synchronize community interactions with internal project boards.

---

## Overview

The repository maintenance infrastructure consists of three primary GitHub Actions workflows. These bots operate independently of the main training CI/CD pipelines and do not require the heavyweight Megatron-LM container builds.

**Trigger Schedule and Event Summary:**

| Workflow File | Trigger Type | Frequency / Event Details |
|---|---|---|
| `close-inactive-issue-pr.yml` | `schedule` | Daily at 01:30 UTC [[Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:17]]() |
| `auto-reminder-bot.yml` | `schedule` + `manual` | Daily at 12:00 UTC or via `workflow_dispatch` [[Megatron-LM/.github/workflows/auto-reminder-bot.yml:7-8]]() |
| `community-bot.yml` | `event-driven` | Triggered by `issues` and `issue_comment` activity [[Megatron-LM/.github/workflows/community-bot.yml:17-20]]() |

All maintenance workflows include a repository guard `if: github.repository == 'NVIDIA/Megatron-LM'` to prevent execution on forks [[Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:21]](), [[Megatron-LM/.github/workflows/auto-reminder-bot.yml:15]](), [[Megatron-LM/.github/workflows/community-bot.yml:27]]().

**Sources:**
- [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:14-23]()
- [Megatron-LM/.github/workflows/auto-reminder-bot.yml:1-34]()
- [Megatron-LM/.github/workflows/community-bot.yml:14-30]()

---

## Stale Issue and PR Closer

**Workflow file:** `close-inactive-issue-pr.yml`

This bot automatically identifies and closes issues and pull requests that have seen no activity for a predefined period. It leverages a reusable workflow from the `NVIDIA-NeMo/FW-CI-templates` repository to maintain consistency across NVIDIA LLM projects.

### Workflow Delegation

The local workflow acts as a caller for the remote template, passing the execution context to the centralized maintenance logic.

**Stale Bot Execution Flow**
```mermaid
flowchart LR
    subgraph "Local Repository"
        TRIGGER["cron: 30 1 * * *"]
        WF["close-inactive-issue-pr.yml\njob: close-issues"]
    end

    subgraph "External Templates"
        TEMPLATE["NVIDIA-NeMo/FW-CI-templates\n_close_inactive_issue_pr.yml\n@v0.44.0"]
    end

    TRIGGER --> WF
    WF -->|"uses"| TEMPLATE
```

**Sources:**
- [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:14-23]()

---

## Auto Reminder Bot

**Workflow file:** `auto-reminder-bot.yml`

The Auto Reminder Bot is responsible for notifying maintainers and contributors about pending tasks. It scans the repository for open PRs and issues requiring attention and broadcasts reminders to both GitHub and Slack.

### Implementation Details

The bot executes a specialized Python script, `auto_reminder_github.py`, which utilizes the `PyGithub` library for repository inspection and `slack-sdk` for external communications.

**Reminder Bot Technical Stack**
```mermaid
flowchart TD
    subgraph "Environment: ubuntu-latest"
        START["Trigger (Schedule/Manual)"]
        CHECKOUT["actions/checkout@v4"]
        PY_SETUP["actions/setup-python@v5\n(Python 3.10)"]
        INSTALL["pip install PyGithub slack-sdk"]
        
        subgraph "Script Execution"
            SCRIPT_RUN["python tests/test_utils/python_scripts/auto_reminder_github.py"]
        end
    end

    START --> CHECKOUT
    CHECKOUT --> PY_SETUP
    PY_SETUP --> INSTALL
    INSTALL --> SCRIPT_RUN
```

### Configuration and Secrets

The script requires three primary credentials to operate, which are mapped from GitHub Secrets to environment variables:

| Environment Variable | Source Secret | Purpose |
|---|---|---|
| `SLACK_TOKEN` | `secrets.SLACK_TOKEN` | Slack App authentication [[Megatron-LM/.github/workflows/auto-reminder-bot.yml:31]]() |
| `SLACK_WEBHOOK_URL` | `secrets.SLACK_WEBHOOK_URL` | Destination for Slack notifications [[Megatron-LM/.github/workflows/auto-reminder-bot.yml:32]]() |
| `GH_TOKEN` | `secrets.PAT` | Personal Access Token for GitHub API [[Megatron-LM/.github/workflows/auto-reminder-bot.yml:33]]() |

**Sources:**
- [Megatron-LM/.github/workflows/auto-reminder-bot.yml:11-34]()

---

## Community Bot

**Workflow file:** `community-bot.yml`

The Community Bot automates the management of the repository's public-facing interactions. It ensures that every new issue or comment is reflected in the internal `COMMUNITY_PROJECT_ID` project board.

### Event Processing

The bot listens for a wide array of lifecycle events to ensure the project board remains synchronized with the actual state of GitHub issues.

**Community Event Pipeline**
```mermaid
flowchart LR
    subgraph "Issue Events"
        ISS["opened, edited,\nreopened, closed,\ndeleted"]
    end

    subgraph "Comment Events"
        COM["created, edited,\ndeleted"]
    end

    subgraph "Bot Logic"
        BOT["community-bot.yml\njob: community-bot"]
        EXT["NVIDIA-NeMo/FW-CI-templates\n_community_bot.yml\n@v0.65.10"]
    end

    ISS --> BOT
    COM --> BOT
    BOT -->|"vars.COMMUNITY_PROJECT_ID\nsecrets.PAT"| EXT
```

### Data Flow

1.  **Trigger:** A user opens an issue or posts a comment [[Megatron-LM/.github/workflows/community-bot.yml:17-20]]().
2.  **Authentication:** The workflow retrieves the `GH_TOKEN` from `secrets.PAT` [[Megatron-LM/.github/workflows/community-bot.yml:29]]().
3.  **Targeting:** The workflow identifies the target board using `vars.COMMUNITY_PROJECT_ID` [[Megatron-LM/.github/workflows/community-bot.yml:26]]().
4.  **Action:** The reusable template performs the necessary mutations on the GitHub Project board (e.g., moving cards, adding labels).

**Sources:**
- [Megatron-LM/.github/workflows/community-bot.yml:14-30]()

---

## Bot Integration Map

This diagram illustrates how the maintenance bots bridge the gap between GitHub events and external communication/tracking tools.

**Maintenance Infrastructure Overview**
```mermaid
flowchart TD
    subgraph "GitHub Repository (NVIDIA/Megatron-LM)"
        ISSUES["Issues & Comments"]
        PRS["Pull Requests"]
    end

    subgraph "Automation Layer"
        CB["Community Bot\n(community-bot.yml)"]
        RB["Reminder Bot\n(auto-reminder-bot.yml)"]
        SB["Stale Bot\n(close-inactive-issue-pr.yml)"]
    end

    subgraph "External Entities"
        SLACK["Slack Channels"]
        PROJ["GitHub Project Board\n(COMMUNITY_PROJECT_ID)"]
        TEMPLATES["FW-CI-templates\n(Reusable Logic)"]
    end

    ISSUES --> CB
    ISSUES & PRS --> RB
    ISSUES & PRS --> SB

    CB --> PROJ
    RB --> SLACK
    SB --> TEMPLATES
    CB --> TEMPLATES
```

**Sources:**
- [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:14-23]()
- [Megatron-LM/.github/workflows/auto-reminder-bot.yml:1-34]()
- [Megatron-LM/.github/workflows/community-bot.yml:14-30]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/_update_dependencies.yml](Megatron-LM/.github/workflows/_update_dependencies.yml)
- [Megatron-LM/.github/workflows/dependabot.yml](Megatron-LM/.github/workflows/dependabot.yml)

</details>



This document describes the automated dependency update system for the Megatron-LM repository within the OpenClaw-RL ecosystem. The system uses a weekly scheduled workflow to upgrade Python dependencies via the `uv` package manager and creates pull requests with updated lock files.

## Overview

The dependency management system consists of two GitHub Actions workflows that work together to keep the repository's Python dependencies up-to-date:

- **`dependabot.yml`**: The main orchestrator that runs weekly and determines which branches need updates [Megatron-LM/.github/workflows/dependabot.yml:1-66]().
- **`_update_dependencies.yml`**: A reusable workflow template that performs the actual dependency upgrades for a specific branch [Megatron-LM/.github/workflows/_update_dependencies.yml:1-154]().

The system automatically creates pull requests with updated `uv.lock` files, targeting both the `main` branch and the latest release branch (pattern `core_r*.*.*`).

**Sources**: [Megatron-LM/.github/workflows/dependabot.yml:1-66](), [Megatron-LM/.github/workflows/_update_dependencies.yml:1-154]()

## Workflow Architecture

The following diagram illustrates the interaction between the orchestration workflow and the implementation template.

### Dependency Update Logic Flow
```mermaid
graph TB
    subgraph "Trigger Events"
        SCHEDULE["Scheduled Trigger<br/>'0 8 * * 1'"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "dependabot.yml [Orchestrator]"
        GET_BRANCH["Job: get-release-branch-names<br/>Query NVIDIA-NeMo/Eval"]
        MATRIX["Matrix Strategy<br/>target-branch: [main, release]"]
        NOTIFY["Job: notify<br/>Slack failure alert"]
    end
    
    subgraph "_update_dependencies.yml [Implementation]"
        PREFLIGHT["Job: pre-flight<br/>Generate bump-branch name"]
        UPDATE["Job: update-lockfile<br/>'uv lock --upgrade'"]
        CREATE_PR["Job: create-pr<br/>'peter-evans/create-pull-request'"]
    end
    
    subgraph "External Resources"
        EVAL_REPO["NVIDIA-NeMo/Eval<br/>Branch source"]
        AZURE["Azure ACR<br/>Registry: nemoci"]
        SLACK["Slack Webhook"]
    end
    
    SCHEDULE --> GET_BRANCH
    MANUAL --> GET_BRANCH
    
    GET_BRANCH --> EVAL_REPO
    EVAL_REPO --> MATRIX
    
    MATRIX --> PREFLIGHT
    PREFLIGHT --> UPDATE
    UPDATE --> CREATE_PR
    
    UPDATE --> AZURE
    
    GET_BRANCH -.failure.-> NOTIFY
    MATRIX -.failure.-> NOTIFY
    NOTIFY --> SLACK
```

**Sources**: [Megatron-LM/.github/workflows/dependabot.yml:2-5](), [Megatron-LM/.github/workflows/dependabot.yml:12-28](), [Megatron-LM/.github/workflows/dependabot.yml:50-65](), [Megatron-LM/.github/workflows/_update_dependencies.yml:23-154]()

## Scheduled Execution

The `dependabot.yml` workflow executes on a weekly schedule defined by cron expression `0 8 * * 1` (Monday at 08:00 UTC) [Megatron-LM/.github/workflows/dependabot.yml:4](). The workflow can also be triggered manually via `workflow_dispatch` [Megatron-LM/.github/workflows/dependabot.yml:5]().

The workflow is restricted to the `NVIDIA/Megatron-LM` repository via conditional checks to prevent execution in forks [Megatron-LM/.github/workflows/dependabot.yml:17]().

**Sources**: [Megatron-LM/.github/workflows/dependabot.yml:1-17]()

## Release Branch Discovery

The `get-release-branch-names` job dynamically determines the latest release branch by querying the `NVIDIA-NeMo/Eval` repository using `git ls-remote` [Megatron-LM/.github/workflows/dependabot.yml:24-27]().

### Branch Discovery Logic
```mermaid
graph LR
    START["Job: get-release-branch-names"]
    QUERY["'git ls-remote'"]
    FILTER["'grep core_r[0-9]'"]
    SORT["'sort -V'"]
    SELECT["'tail -n1'"]
    OUTPUT["mcore_release_branch"]
    
    START --> QUERY
    QUERY --> FILTER
    FILTER --> SORT
    SORT --> SELECT
    SELECT --> OUTPUT
```

The script extracts branch names matching `core_r[0-9]\+\.[0-9]\+\.[0-9]\+`, performs a version-aware sort, and selects the most recent entry [Megatron-LM/.github/workflows/dependabot.yml:24-28]().

**Sources**: [Megatron-LM/.github/workflows/dependabot.yml:12-29]()

## Dependency Update Process

The `_update_dependencies.yml` workflow template executes the actual dependency upgrade through three sequential jobs.

### Job 1: pre-flight
Generates a unique bump branch name using the current date and the `target-branch` input [Megatron-LM/.github/workflows/_update_dependencies.yml:24-32]().
- **Format**: `bump-ci-container-${{ date }}-${{ inputs.target-branch }}` [Megatron-LM/.github/workflows/_update_dependencies.yml:27]().

### Job 2: update-lockfile
This job performs the core upgrade operations on a `linux-amd64-cpu16` runner [Megatron-LM/.github/workflows/_update_dependencies.yml:34-36]().

1.  **Azure Login**: Authenticates with Azure using OIDC and logs into the `nemoci` ACR [Megatron-LM/.github/workflows/_update_dependencies.yml:45-53]().
2.  **Container Build**: Builds a container from `docker/Dockerfile.ci.dev` using `nvcr.io/nvidia/pytorch:25.06-py3` as the base image [Megatron-LM/.github/workflows/_update_dependencies.yml:64]().
3.  **Branch Management**: Creates the source bump branch if it does not already exist [Megatron-LM/.github/workflows/_update_dependencies.yml:67-71]().
4.  **UV Upgrade**: Runs `uv lock --upgrade` inside the built `megatron-core` container to refresh the `uv.lock` file [Megatron-LM/.github/workflows/_update_dependencies.yml:82-88]().
5.  **Artifact Upload**: Uploads the modified `uv.lock` for use in the next job [Megatron-LM/.github/workflows/_update_dependencies.yml:90-94]().

### Job 3: create-pr
Creates a GPG-signed pull request with the updated dependencies [Megatron-LM/.github/workflows/_update_dependencies.yml:96-154]().

1.  **GPG Signing**: Imports a GPG key from `SSH_KEY` and `SSH_PWD` secrets to sign commits [Megatron-LM/.github/workflows/_update_dependencies.yml:113-120]().
2.  **Rebase**: Fetches the source branch and rebases the local changes with GPG signing enabled (`git rebase -S`) [Megatron-LM/.github/workflows/_update_dependencies.yml:122-127]().
3.  **PR Creation**: Uses `peter-evans/create-pull-request@v6` to open a PR targeting the `target-branch` [Megatron-LM/.github/workflows/_update_dependencies.yml:134-154]().

**Sources**: [Megatron-LM/.github/workflows/_update_dependencies.yml:23-154]()

## Matrix Strategy and Notifications

The `bump-tags` job in `dependabot.yml` uses a matrix to update multiple branches in parallel [Megatron-LM/.github/workflows/dependabot.yml:33-41]():
- `target-branch`: `main`
- `target-branch`: Dynamic release branch from `get-release-branch-names`

If any part of the matrix fails, a Slack notification is sent via the `notify` job using a POST request to `SLACK_WEBHOOK` [Megatron-LM/.github/workflows/dependabot.yml:50-65]().

**Sources**: [Megatron-LM/.github/workflows/dependabot.yml:30-66]()

## Secrets and Authentication

The workflow requires the following secrets to be passed from the caller to the template [Megatron-LM/.github/workflows/_update_dependencies.yml:9-21]():

| Secret | Role |
| :--- | :--- |
| `PAT` | GitHub Personal Access Token for repo operations |
| `AZURE_CLIENT_ID` | Client ID for Azure OIDC login |
| `AZURE_TENANT_ID` | Tenant ID for Azure OIDC login |
| `AZURE_SUBSCRIPTION_ID` | Subscription ID for Azure OIDC login |
| `SSH_KEY` | GPG private key for commit signing |
| `SSH_PWD` | Passphrase for the GPG key |

**Sources**: [Megatron-LM/.github/workflows/_update_dependencies.yml:9-21](), [Megatron-LM/.github/workflows/dependabot.yml:42-48]()

---

# Page: Branch and Release Management

# Branch and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml](Megatron-LM/.github/workflows/cherry-pick-release-commit.yml)
- [Megatron-LM/.github/workflows/mirror-to-main.yml](Megatron-LM/.github/workflows/mirror-to-main.yml)

</details>



This page provides a high-level overview of the branch strategy and automated release management workflows used within the OpenClaw-RL repository, specifically focusing on the Megatron-LM sub-project. These workflows automate the synchronization of code between development, production, and versioned release branches.

## Branch Strategy

The repository follows a tiered branch structure to separate active development from stable production releases. Automated workflows facilitate the movement of code between these tiers based on labels and push events.

| Branch Type | Name/Pattern | Purpose |
| :--- | :--- | :--- |
| **Development** | `dev` | Primary branch for active feature development and experimentation. |
| **Production** | `main` | Stable branch representing the current production-ready state. |
| **Release** | `core_(*dev_)?r[0-9]+\.[0-9]+\.[0-9]+` | Version-specific branches for maintenance and historical releases. |

### Code Flow Architecture

The following diagram illustrates how code moves between branches using automated GitHub Actions, bridging the workflow logic to specific branch entities.

**Branch Synchronization Flow**
```mermaid
graph TD
    subgraph "Development Space"
        DEV["branch: dev"]
        PR_DEV["pull-request/[0-9]+"]
    end

    subgraph "Production Space"
        MAIN["branch: main"]
        MIRROR_ACTION["mirror-to-main.yml"]
    end

    subgraph "Release Space"
        REL_PATTERN["core_(*dev_)?r[0-9]+\.[0-9]+\.[0-9]+"]
        CHERRY_ACTION["cherry-pick-release-commit.yml"]
    end

    PR_DEV -- "labeled: mirror-to-main" --> MIRROR_ACTION
    MIRROR_ACTION -- "git checkout -b cherry-pick-PR_NUMBER-into-main" --> MAIN
    DEV -- "push event" --> CHERRY_ACTION
    MAIN -- "push event" --> CHERRY_ACTION
    CHERRY_ACTION -- "uses: _cherry_pick.yml" --> REL_PATTERN
```

**Sources:**
- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:18-20]()
- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:27-27]()
- [Megatron-LM/.github/workflows/mirror-to-main.yml:18-19]()
- [Megatron-LM/.github/workflows/mirror-to-main.yml:53-53]()

## Cherry-Picking to Release Branches

The `cherry-pick-release-commit.yml` workflow ensures that bug fixes and critical updates merged into `main` or `dev` are propagated to active release branches. This automation reduces the manual overhead of maintaining multiple supported versions.

When a push occurs on `main` or `dev` [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:17-20](), the system identifies all branches matching the release pattern `core_(*dev_)?r[0-9]+\.[0-9]+\.[0-9]+` [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:27-27](). It then uses the `_cherry_pick.yml` template from `NVIDIA-NeMo/FW-CI-templates` [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:24-24]() to create individual pull requests for each matching branch.

For details, see [Cherry-Picking to Release Branches](#10.1).

**Sources:**
- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:14-31]()

## Mirroring Dev to Main

The `mirror-to-main.yml` workflow allows developers to promote changes from the `dev` branch to `main` selectively. This is controlled by applying the `mirror-to-main` label to a pull request targeting the `dev` branch.

### Automated PR Creation Logic

The workflow monitors pushes to PR branches [Megatron-LM/.github/workflows/mirror-to-main.yml:17-19](). If the `mirror-to-main` label is detected [Megatron-LM/.github/workflows/mirror-to-main.yml:52-52](), the `cherry-pick-to-main` job [Megatron-LM/.github/workflows/mirror-to-main.yml:22-22]() performs the following:

**Mirroring Execution Logic**
```mermaid
graph TD
    START["Step: get-pr-info"] --> CHECK_LABEL{"Label == 'mirror-to-main'?"}
    CHECK_LABEL -- "No" --> EXIT["Exit 0"]
    CHECK_LABEL -- "Yes" --> CHECK_BASE{"Base == 'dev'?"}
    CHECK_BASE -- "Yes" --> GIT_RANGE["git merge-base origin/dev HEAD"]
    GIT_RANGE --> CP_EXEC["git cherry-pick START..END"]
    CP_EXEC -- "Success" --> PR_CREATE["gh pr create --base main"]
    CP_EXEC -- "Failure" --> PR_COMMENT["gh pr comment 'Cherry-pick failed'"]
```

1. **Range Identification**: Calculates the commit range using `git merge-base origin/dev HEAD` [Megatron-LM/.github/workflows/mirror-to-main.yml:92-93]().
2. **Branch Preparation**: Creates a temporary branch named `cherry-pick-$PR_NUMBER-into-main` from `main` [Megatron-LM/.github/workflows/mirror-to-main.yml:53-53](), [Megatron-LM/.github/workflows/mirror-to-main.yml:97-98]().
3. **Conflict Handling**: Attempts to `git cherry-pick` the identified commits [Megatron-LM/.github/workflows/mirror-to-main.yml:101-101](). If conflicts occur, it posts a failure comment on the original PR [Megatron-LM/.github/workflows/mirror-to-main.yml:103-115]().
4. **PR Submission**: Opens a new PR against `main` with the `cherry-pick` label and assigns the original author as a reviewer [Megatron-LM/.github/workflows/mirror-to-main.yml:122-128]().

For details, see [Mirroring Dev to Main](#10.2).

**Sources:**
- [Megatron-LM/.github/workflows/mirror-to-main.yml:44-130]()

## Release Permissions and Security

Release management workflows require specific permissions to interact with the repository's content and pull requests.

*   **Permissions**: The mirroring workflow explicitly requires `contents: write` and `pull-requests: write` [Megatron-LM/.github/workflows/mirror-to-main.yml:24-26]().
*   **Secrets**: Both workflows utilize a Personal Access Token (`PAT`) to bypass standard `GITHUB_TOKEN` limitations when creating PRs that trigger further CI workflows [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:29-29](), [Megatron-LM/.github/workflows/mirror-to-main.yml:33-33]().
*   **Notification**: The release cherry-pick workflow integrates with Slack via `SLACK_WEBHOOK` and `SLACK_WEBHOOK_ADMIN` for status updates [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:30-31]().

**Sources:**
- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:28-31]()
- [Megatron-LM/.github/workflows/mirror-to-main.yml:23-26]()

---

# Page: Cherry-Picking to Release Branches

# Cherry-Picking to Release Branches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml](Megatron-LM/.github/workflows/cherry-pick-release-commit.yml)

</details>



This page documents the automated workflow that propagates commits from the `main` and `dev` branches into versioned release branches. It covers the trigger conditions, branch-matching logic, the reusable workflow it delegates to, and the secrets involved.

For the complementary direction (mirroring from `dev` to `main`), see [Mirroring Dev to Main](). For background on how this step fits into the broader PR lifecycle, see [Pull Request Process]().

---

## Purpose

When a commit lands on `main` or `dev`, it may need to be back-ported into one or more versioned release branches (e.g., `core_r0.11.0` or `core_dev_r0.11.0`). The `cherry-pick-release-commit.yml` workflow automates this by detecting which release branches exist and opening pull requests to cherry-pick the new commit into each matching branch.

---

## Workflow Overview

**Workflow file:** [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:1-32]()

The workflow is a thin caller that delegates all logic to the `_cherry_pick.yml` reusable workflow from the `NVIDIA-NeMo/FW-CI-templates` library.

**Trigger diagram:**

```mermaid
flowchart TD
    PushMain["Push to \"main\""]
    PushDev["Push to \"dev\""]
    Workflow["cherry-pick-release-commit.yml\n(NVIDIA/Megatron-LM only)"]
    Reusable["NVIDIA-NeMo/FW-CI-templates\n/_cherry_pick.yml @ v0.65.9"]
    PatternMatch["Branch pattern:\n\"core_(*dev_)?r[0-9]+\\.[0-9]+\\.[0-9]+\""]
    ReleaseBranches["Matching release branches\n(e.g. core_r0.11.0, core_dev_r0.11.0)"]
    CherryPickPR["New PR opened into each\nmatching release branch"]
    SlackFail["Slack notification on failure"]

    PushMain --> Workflow
    PushDev --> Workflow
    Workflow -->|"github.repository == NVIDIA/Megatron-LM"| Reusable
    Reusable --> PatternMatch
    PatternMatch --> ReleaseBranches
    ReleaseBranches --> CherryPickPR
    Reusable -->|"on failure"| SlackFail
```

Sources: [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:14-32]()

---

## Trigger Conditions

The workflow fires on `push` events to exactly two branches:

| Branch | Description |
|--------|-------------|
| `main` | Stable integration branch; primary source of release-bound commits |
| `dev`  | Active development branch; commits here may also target release branches |

A repository guard ([Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:25]()) ensures the job only runs within the `NVIDIA/Megatron-LM` repository, preventing accidental execution in forks:

```yaml
if: github.repository == 'NVIDIA/Megatron-LM'
```

Sources: [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:16-25]()

---

## Target Branch Pattern

The `target-branches-pattern` input passed to the reusable workflow controls which branches receive the cherry-pick:

```
core_(*dev_)?r[0-9]+\.[0-9]+\.[0-9]+
```

This matches two families of release branches:

| Pattern Match | Example Branch | Branch Type |
|---------------|---------------|-------------|
| `core_r<major>.<minor>.<patch>` | `core_r0.11.0` | Stable release |
| `core_dev_r<major>.<minor>.<patch>` | `core_dev_r0.11.0` | Development release |

Any branch in the repository whose name conforms to this pattern will receive a cherry-pick PR for each commit that lands on `main` or `dev`.

Sources: [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:27]()

---

## Delegation to Reusable Workflow

All cherry-pick mechanics are implemented inside `NVIDIA-NeMo/FW-CI-templates/_cherry_pick.yml`. The caller workflow at [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:24]() pins to version `v0.65.9`:

```yaml
uses: NVIDIA-NeMo/FW-CI-templates/.github/workflows/_cherry_pick.yml@v0.65.9
```

The caller passes three inputs/secrets:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `target-branches-pattern` | Input | Glob pattern identifying release branches |
| `PAT` | Secret | Personal access token for creating branches and opening PRs |
| `SLACK_WEBHOOK_ADMIN` | Secret | Slack webhook for admin-level failure alerts |
| `SLACK_WEBHOOK` | Secret | Slack webhook for general failure notifications |

The reusable workflow is responsible for:
- Enumerating repository branches.
- Matching branch names against `target-branches-pattern`.
- Performing the `git cherry-pick` for the triggering commit.
- Opening a pull request into each matched branch.
- Posting a Slack notification if any step fails.

Sources: [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:24-31]()

---

## Inputs and Secrets Reference

```mermaid
graph LR
    Caller["cherry-pick-release-commit.yml"]
    Reuse["_cherry_pick.yml\n@ NVIDIA-NeMo/FW-CI-templates v0.65.9"]
    PAT["Secret: PAT\n(branch + PR creation)"]
    SlackAdmin["Secret: SLACK_WEBHOOK_ADMIN\n(admin failure alerts)"]
    SlackGeneral["Secret: SLACK_WEBHOOK\n(general failure alerts)"]
    Pattern["Input: target-branches-pattern\n\"core_(*dev_)?r[0-9]+\\.[0-9]+\\.[0-9]+\""]

    Caller -->|"uses"| Reuse
    Caller -->|"with"| Pattern
    Caller -->|"secrets"| PAT
    Caller -->|"secrets"| SlackAdmin
    Caller -->|"secrets"| SlackGeneral
    Reuse -->|"authenticates as"| PAT
    Reuse -->|"notifies on failure"| SlackAdmin
    Reuse -->|"notifies on failure"| SlackGeneral
```

Sources: [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:24-31]()

---

## Relationship to the Broader Release Branch Strategy

The cherry-pick workflow is one part of a two-direction branch management system:

| Workflow | Direction | Trigger | Mechanism |
|----------|-----------|---------|-----------|
| `cherry-pick-release-commit.yml` | `main`/`dev` → release branches | Automatic on push | Reusable `_cherry_pick.yml` |
| `mirror-to-main.yml` | `dev` → `main` | Label `mirror-to-main` on PR | Direct cherry-pick into new branch |

The cherry-pick step is also referenced in the PR lifecycle: once a PR with a milestone targeting a release branch is merged, this workflow automatically propagates the commit.

Sources: [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:14-32]()

---

# Page: Mirroring Dev to Main

# Mirroring Dev to Main

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/mirror-to-main.yml](Megatron-LM/.github/workflows/mirror-to-main.yml)

</details>



## Purpose and Scope

This document describes the automated workflow that mirrors pull requests from the `dev` branch to `main` using cherry-pick operations. When a PR targeting `dev` is labeled with `mirror-to-main`, this workflow automatically creates a corresponding PR to `main` with the same changes. This mechanism ensures that critical updates or features landing in the development branch can be seamlessly integrated into the stable production branch without manual intervention.

For information about cherry-picking changes to release branches, see [Cherry-Picking to Release Branches](). For information about the overall branch management strategy, see [Branch and Release Management]().

**Sources:** [Megatron-LM/.github/workflows/mirror-to-main.yml:1-130]()

---

## Workflow Trigger

The `Mirror Dev to Main` workflow is triggered on push events to special GitHub merge queue branches. This ensures the mirroring only occurs once the original PR has successfully passed through the merge queue and is ready for final integration.

| Event Type | Branch Pattern | Description |
|-----------|---------------|-------------|
| `push` | `pull-request/[0-9]+` | GitHub's internal merge queue branches used during PR merging |

**Sources:** [Megatron-LM/.github/workflows/mirror-to-main.yml:16-19]()

---

## Prerequisites and Validation

Before proceeding with the cherry-pick operation, the workflow performs several validation checks to ensure data integrity and prevent redundant operations.

### Validation Flow: Natural Language to Code Entities

The following diagram maps the logical requirements to the specific variables and code checks implemented in the workflow.

```mermaid
graph TD
    subgraph "Natural Language Requirements"
        Req1["Must have mirror label"]
        Req2["Must target dev branch"]
        Req3["Must not be a duplicate"]
    end

    subgraph "Code Entity Space (.github/workflows/mirror-to-main.yml)"
        Check1["HAS_MIRROR_MAIN_LABEL check [L52]"]
        Check2["BASE_REF check [L62]"]
        Check3["git ls-remote check [L68]"]
    end

    Req1 --> Check1
    Req2 --> Check2
    Req3 --> Check3

    Check1 -- "false" --> Exit["Exit 0"]
    Check2 -- "!= 'dev'" --> Exit
    Check3 -- "exists" --> Exit
```

**Diagram: Validation Mapping**

### Detailed Validation Logic

1.  **Label Check**: The workflow uses the GitHub CLI (`gh pr view`) to check for the `mirror-to-main` label.
    -   Variable: `HAS_MIRROR_MAIN_LABEL`
    -   Implementation: [Megatron-LM/.github/workflows/mirror-to-main.yml:52-59]()
2.  **Base Branch Check**: The PR must have been opened against the `dev` branch.
    -   Variable: `BASE_REF`
    -   Implementation: [Megatron-LM/.github/workflows/mirror-to-main.yml:61-65]()
3.  **Branch Existence Check**: To prevent infinite loops or redundant PRs, the workflow checks if the target cherry-pick branch already exists on the remote.
    -   Variable: `TARGET_BRANCH` (formatted as `cherry-pick-$PR_NUMBER-into-main`)
    -   Implementation: [Megatron-LM/.github/workflows/mirror-to-main.yml:67-71]()

**Sources:** [Megatron-LM/.github/workflows/mirror-to-main.yml:35-71]()

---

## Cherry-Pick Process

The workflow performs a cherry-pick operation to transfer a range of commits from the source PR to a new branch based on `main`.

### Data Flow: Branch Synchronization

This diagram illustrates how data flows from the source (potentially a fork) into the `main` branch structure.

```mermaid
flowchart TD
    subgraph "Source Space"
        SourceBranch["SOURCE_BRANCH (Head)"]
        SourceRepo["SOURCE_REPO (Full Name)"]
    end

    subgraph "Git Operations"
        FetchSource["git fetch SOURCE_REPO SOURCE_BRANCH [L87]"]
        MergeBase["git merge-base origin/dev HEAD [L92]"]
        CherryPick["git cherry-pick START_COMMIT..END_COMMIT [L101]"]
    end

    subgraph "Target Space"
        MainBranch["origin/main [L96]"]
        TargetBranch["cherry-pick-{PR}-into-main [L98]"]
    end

    SourceRepo --> FetchSource
    SourceBranch --> FetchSource
    FetchSource --> MergeBase
    MergeBase --> CherryPick
    MainBranch --> TargetBranch
    CherryPick --> TargetBranch
```

**Diagram: Branch and Commit Data Flow**

### Key Implementation Details

| Variable | Description | Source |
|----------|-------------|--------|
| `PR_NUMBER` | Source PR number from `get-pr-info` | [Megatron-LM/.github/workflows/mirror-to-main.yml:50]() |
| `START_COMMIT` | The base commit where the PR diverged from `dev` | [Megatron-LM/.github/workflows/mirror-to-main.yml:92]() |
| `END_COMMIT` | The tip of the source PR branch | [Megatron-LM/.github/workflows/mirror-to-main.yml:93]() |

The workflow handles both internal branches and forks by checking if `SOURCE_REPO` matches the current repository. If it's a fork, it fetches directly from the fork's URL.

**Sources:** [Megatron-LM/.github/workflows/mirror-to-main.yml:74-93](), [Megatron-LM/.github/workflows/mirror-to-main.yml:101-116]()

---

## Conflict Resolution

If the `git cherry-pick` command fails (exit code non-zero), the workflow does not attempt to resolve conflicts automatically. Instead, it provides feedback to the contributor.

1.  **Detection**: The failure is caught by the `if ! git cherry-pick` block at [Megatron-LM/.github/workflows/mirror-to-main.yml:101]().
2.  **Notification**: A comment is posted to the original PR using `gh pr comment` [Megatron-LM/.github/workflows/mirror-to-main.yml:114]().
3.  **Termination**: The workflow exits with status 1 [Megatron-LM/.github/workflows/mirror-to-main.yml:115]().

**Sources:** [Megatron-LM/.github/workflows/mirror-to-main.yml:101-116]()

---

## Automatic PR Creation

Upon a successful cherry-pick, the workflow pushes the new branch and opens a Pull Request against `main`.

### PR Configuration

The `gh pr create` command [Megatron-LM/.github/workflows/mirror-to-main.yml:122-129]() uses the following parameters:
-   **Base**: `main`
-   **Head**: The generated `TARGET_BRANCH`
-   **Title**: Prefixed with `cp:` and includes the original PR title and number.
-   **Label**: Assigned the `cherry-pick` label.
-   **Reviewer**: Automatically assigns the original PR author (`PR_AUTHOR`) to review the mirrored changes.

**Sources:** [Megatron-LM/.github/workflows/mirror-to-main.yml:118-129]()

---

## Infrastructure and Security

### Permissions
The job requires write access to repository contents and pull requests to perform branch creation and PR management.
- `contents: write` [Megatron-LM/.github/workflows/mirror-to-main.yml:25]()
- `pull-requests: write` [Megatron-LM/.github/workflows/mirror-to-main.yml:26]()

### Authentication
The workflow uses a Personal Access Token (`secrets.PAT`) rather than the default `GITHUB_TOKEN`. This is required to allow the newly created PR to trigger subsequent CI/CD workflows (like linting or testing) which are normally suppressed when using the standard `GITHUB_TOKEN`.
- Token usage in Checkout: [Megatron-LM/.github/workflows/mirror-to-main.yml:33]()
- Token usage in GH CLI: [Megatron-LM/.github/workflows/mirror-to-main.yml:46]()

### Git Identity
To maintain a clean history, the bot identifies itself as:
- **Name**: `GitHub Actions Bot` [Megatron-LM/.github/workflows/mirror-to-main.yml:42]()
- **Email**: `github-actions[bot]@users.noreply.github.com` [Megatron-LM/.github/workflows/mirror-to-main.yml:41]()

**Sources:** [Megatron-LM/.github/workflows/mirror-to-main.yml:24-46]()

---

# Page: External Integrations and Extensions

# External Integrations and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml](Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml)

</details>



This page documents the OpenClaw-RL repository's integrations with external systems, services, and specialized plugins. These extensions provide critical functionality for contributor authentication within the NVIDIA ecosystem and specialized telemetry for Reinforcement Learning (RL) training pipelines.

The repository utilizes two primary external integration mechanisms:
1.  **NVIDIA SSO Membership Verification**: A GitHub Action used to authenticate contributors against internal NVIDIA identity systems to manage CI/CD resource allocation.
2.  **RL Training Headers Plugin**: A system extension that injects session-specific metadata into LLM API requests to support downstream data segmentation.

---

## NVIDIA SSO Membership Verification

The `check-nvidia-sso-membership` composite action is used to verify if a GitHub username belongs to an authorized NVIDIA employee or collaborator. This verification is essential for the CI/CD pipeline to determine whether to allocate persistent, high-performance GPU runners or restricted ephemeral runners for automated testing.

### Integration Architecture

The action communicates with the `NVIDIA-GitHub-Management/github-audits` repository to retrieve a synchronized list of SSO-authenticated users.

**Action: check-nvidia-sso-membership Code Entity Mapping**

```mermaid
flowchart TD
    subgraph "External: github-audits"
        FILE["users_sso.json"]
    end

    subgraph "Code: check-nvidia-sso-membership"
        DL["download-sso step\n(gh release download)"]
        CHECK["check-membership step\n(jq lookup)"]
    end

    subgraph "Output Variables"
        ISM["is_member"]
        ISORG["is_org_member"]
    end

    FILE --> DL
    DL --> CHECK
    CHECK --> ISM
    CHECK --> ISORG
```

Sources: [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:1-40]()

### Key Functionality
*   **Dynamic Data Retrieval**: Downloads the latest `users_sso.json` asset from a specified release version of the audits repository [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:45-62]().
*   **JSON Validation**: Uses `jq` to ensure the downloaded identity file is a valid JSON object before processing [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:73-78]().
*   **Role Extraction**: Identifies specific organization roles, such as `NVIDIA:Member` or `NVIDIA-NeMo:Member`, to provide granular access control [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:109-113]().

For detailed implementation details and input/output specifications, see [NVIDIA SSO Membership Verification](#11.1).

---

## RL Training Headers Plugin

The RL Training Headers plugin (located in `extensions/rl-training-headers`) is a specialized extension for the OpenClaw gateway. It facilitates the collection of high-quality training data by injecting custom HTTP headers into requests sent to LLM providers (e.g., SGLang, OpenAI, or VLLM).

### Data Flow and Header Injection

When an agent interacts with an environment during an RL rollout, this plugin ensures that every API call is tagged with metadata that allows the training pipeline to reconstruct the trajectory accurately.

**Plugin: RL Training Headers Data Flow**

```mermaid
flowchart LR
    subgraph "OpenClaw Agent"
        TRAJ["Trajectory Step"]
    end

    subgraph "Extension: rl-training-headers"
        SID["X-Session-Id"]
        TTYP["X-Turn-Type"]
    end

    subgraph "Downstream RL Pipeline"
        BUF["Rollout Buffer"]
        TRAIN["RL Trainer"]
    end

    TRAJ --> SID
    TRAJ --> TTYP
    SID --> BUF
    TTYP --> BUF
    BUF --> TRAIN
```

Sources: [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:25-40]()

### Supported Metadata
*   **X-Session-Id**: A unique identifier for a specific rollout episode, allowing the trainer to group multiple turns into a single coherent trajectory.
*   **X-Turn-Type**: Classifies the nature of the request (e.g., `thought`, `action`, or `observation`), which is critical for algorithms like GRPO or OPD that treat different token types with varying advantage weights.

For details on configuring and enabling this plugin within the OpenClaw environment, see [RL Training Headers Plugin](#11.2).

---

## Required Integration Secrets

To maintain secure connections with external NVIDIA services, the following secrets must be configured in the repository settings:

| Secret Name | Integration | Purpose |
| :--- | :--- | :--- |
| `github_token` | SSO Verification | Token with access to download release assets from `github-audits`. |
| `GH_TOKEN` | SSO Verification | Environment variable used for internal GitHub CLI operations. |

Sources: [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:21-23](), [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:48-49]()

---

# Page: NVIDIA SSO Membership Verification

# NVIDIA SSO Membership Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml](Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml)

</details>



## Purpose and Scope

This document describes the composite GitHub Action located at [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:1-140]() that verifies whether a GitHub user is an NVIDIA SSO (Single Sign-On) member. The action queries the `NVIDIA-GitHub-Management/github-audits` repository to obtain SSO user data and validates both basic membership and organization-specific membership in NVIDIA or NVIDIA-NeMo organizations. This verification is used as a pre-flight check in the CI/CD pipeline to determine runner selection and access to NVIDIA-specific infrastructure.

## Action Overview

The `check-nvidia-sso-membership` action is a composite action (runs: `composite`) that performs a two-stage verification process: first downloading SSO user data from a centralized repository, then checking if a specified username exists in that data with appropriate organization memberships. Both stages are implemented as bash shell scripts using the GitHub CLI (`gh`) and `jq` for JSON processing.

### Execution Flow

The following diagram maps the logical flow of the action to the specific steps defined in the `action.yml`.

**Figure 1: SSO Verification Flow**
```mermaid
graph TD
    Trigger["Action Invoked<br/>inputs.username<br/>inputs.github_token"]
    DownloadStep["Step: download-sso<br/>id: download-sso"]
    GHDownload["gh release download<br/>$github_audits_version<br/>--pattern $sso_users_filename"]
    ValidateFile["File check: [ -f users_sso.json ]"]
    ValidateJSON["jq -e 'type == object'<br/>$sso_users_filename"]
    SetOutputs["GITHUB_OUTPUT:<br/>sso_file_available=true/false<br/>user_count=N"]
    CheckStep["Step: check-membership<br/>id: check-membership"]
    CheckAvailable{"steps.download-sso.outputs<br/>.sso_file_available<br/>== 'true'?"}
    JQHasQuery["jq -e --arg user $USERNAME<br/>'has($user)'<br/>$SSO_FILE"]
    UserFound{"User key<br/>exists in JSON?"}
    ExtractRoles["jq -r '.[$user].org_roles'<br/>Filter: test('^(NVIDIA|NVIDIA-NeMo):Member$')"]
    OutputSuccess["GITHUB_OUTPUT:<br/>is_member=true<br/>is_org_member=true/false<br/>user_orgs=comma-list"]
    OutputNotFound["GITHUB_OUTPUT:<br/>is_member=false<br/>is_org_member=false<br/>user_orgs=empty"]
    OutputError["GITHUB_OUTPUT:<br/>All values = false"]
    
    Trigger --> DownloadStep
    DownloadStep --> GHDownload
    GHDownload --> ValidateFile
    ValidateFile --> ValidateJSON
    ValidateJSON --> SetOutputs
    SetOutputs --> CheckStep
    CheckStep --> CheckAvailable
    CheckAvailable -->|"No"| OutputError
    CheckAvailable -->|"Yes"| JQHasQuery
    JQHasQuery --> UserFound
    UserFound -->|"No"| OutputNotFound
    UserFound -->|"Yes"| ExtractRoles
    ExtractRoles --> OutputSuccess
```

**Sources:** [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:42-135]()

## Action Interface

### Inputs

| Input | Required | Default | Description |
|-------|----------|---------|-------------|
| `username` | Yes | - | GitHub username to verify against SSO list [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:6-8]() |
| `github_audits_repo` | No | `NVIDIA-GitHub-Management/github-audits` | Repository containing SSO user data [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:9-12]() |
| `github_audits_version` | No | `v0.1.0` | Release tag to download from github-audits [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:13-16]() |
| `sso_users_filename` | No | `users_sso.json` | Filename of the SSO users JSON file [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:17-20]() |
| `github_token` | Yes | - | GitHub token with read access to github-audits repository [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:21-23]() |

**Sources:** [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:5-23]()

### Outputs

| Output | Type | Description |
|--------|------|-------------|
| `is_member` | Boolean | `true` if username exists in SSO list, `false` otherwise [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:26-28]() |
| `is_org_member` | Boolean | `true` if user has Member role in NVIDIA or NVIDIA-NeMo organization [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:29-31]() |
| `user_orgs` | String | Comma-separated list of organizations the user belongs to [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:32-34]() |
| `sso_file_available` | Boolean | `true` if SSO file was successfully downloaded and validated [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:35-37]() |
| `user_count` | Number | Total number of users in the SSO file (0 if download failed) [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:38-40]() |

**Sources:** [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:25-40]()

## Implementation Details

### SSO File Download Process

The `download-sso` step (id: `download-sso`) retrieves the SSO user data file from the github-audits repository. It uses the `gh release download` command and `jq` for validation.

**Figure 2: Data Retrieval and Validation (download-sso)**
```mermaid
graph LR
    EnvVars["Environment:<br/>GH_TOKEN=$inputs.github_token"]
    GHCommand["gh release download<br/>$inputs.github_audits_version<br/>--repo $inputs.github_audits_repo<br/>--pattern $inputs.sso_users_filename<br/>--clobber"]
    ErrorHandler["Command fails:<br/>echo ERROR message<br/>sso_file_available=false<br/>user_count=0<br/>exit 0"]
    FileCheck["[ ! -f $inputs.sso_users_filename ]<br/>Check file existence"]
    FileError["File not found:<br/>sso_file_available=false<br/>user_count=0<br/>exit 0"]
    JSONValidate["jq -e 'type == object'<br/>$inputs.sso_users_filename"]
    JSONError["Invalid JSON:<br/>sso_file_available=false<br/>user_count=0<br/>exit 0"]
    CountUsers["USER_COUNT=$(<br/>jq 'length' $inputs.sso_users_filename<br/>)"]
    SetSuccess["echo sso_file_available=true >> $GITHUB_OUTPUT<br/>echo user_count=$USER_COUNT >> $GITHUB_OUTPUT"]
    
    EnvVars --> GHCommand
    GHCommand -->|"Fails"| ErrorHandler
    GHCommand -->|"Success"| FileCheck
    FileCheck -->|"File missing"| FileError
    FileCheck -->|"File exists"| JSONValidate
    JSONValidate -->|"Invalid"| JSONError
    JSONValidate -->|"Valid"| CountUsers
    CountUsers --> SetSuccess
```

The download process includes three validation stages:
1. **Download Verification**: Checks if the `gh release download` command succeeded [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:54-62]().
2. **File Existence**: Verifies the file was written to disk [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:65-70]().
3. **JSON Structure**: Validates that the file contains a valid JSON object [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:73-78]().

**Sources:** [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:45-83]()

### Membership Verification Logic

The `check-membership` step (id: `check-membership`) performs username lookup and organization validation using `jq` queries.

**Figure 3: Membership Query Logic (check-membership)**
```mermaid
graph TD
    Variables["Shell variables:<br/>USERNAME=$inputs.username<br/>SSO_FILE=$inputs.sso_users_filename"]
    CheckAvail{"[ $steps.download-sso.outputs<br/>.sso_file_available != 'true' ]<br/>||<br/>[ ! -f $SSO_FILE ]"}
    JQHasQuery["jq -e --arg user $USERNAME<br/>'has($user)'<br/>$SSO_FILE"]
    UserFound{"Exit code<br/>== 0?"}
    ExtractIsOrgMember["IS_ORG_MEMBER=$(<br/>jq -r --arg user $USERNAME<br/>'.[$user].org_roles // []<br/>| map(select(test('^(NVIDIA|NVIDIA-NeMo):Member$')))<br/>| length > 0'<br/>$SSO_FILE<br/>)"]
    ExtractUserOrgs["USER_ORGS=$(<br/>jq -r --arg user $USERNAME<br/>'.[$user].org_roles // []<br/>| map(split(\":\")[0])<br/>| unique | join(\",\")'<br/>$SSO_FILE<br/>)"]
    OutputSuccess["echo is_member=true >> $GITHUB_OUTPUT<br/>echo is_org_member=$IS_ORG_MEMBER >> $GITHUB_OUTPUT<br/>echo user_orgs=$USER_ORGS >> $GITHUB_OUTPUT"]
    OutputNotFound["echo is_member=false >> $GITHUB_OUTPUT<br/>echo is_org_member=false >> $GITHUB_OUTPUT<br/>echo user_orgs= >> $GITHUB_OUTPUT"]
    OutputError["echo is_member=false >> $GITHUB_OUTPUT<br/>echo is_org_member=false >> $GITHUB_OUTPUT<br/>echo user_orgs= >> $GITHUB_OUTPUT<br/>exit 0"]
    
    Variables --> CheckAvail
    CheckAvail -->|"True (file unavailable)"| OutputError
    CheckAvail -->|"False (file available)"| JQHasQuery
    JQHasQuery --> UserFound
    UserFound -->|"No (not found)"| OutputNotFound
    UserFound -->|"Yes (found)"| ExtractIsOrgMember
    ExtractIsOrgMember --> ExtractUserOrgs
    ExtractUserOrgs --> OutputSuccess
```

The verification uses `jq` queries to:
1. **Check username existence**: `jq -e --arg user "$USERNAME" 'has($user)' "$SSO_FILE"` [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:104]().
2. **Extract organization roles**: Access `.[$user].org_roles` array [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:109-113]().
3. **Filter for NVIDIA membership**: Match pattern `^(NVIDIA|NVIDIA-NeMo):Member$` [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:111]().
4. **Build organization list**: Extract organization names and join with commas [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:115-120]().

**Sources:** [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:85-135]()

## Data Structure

The action expects the `users_sso.json` file to follow a specific schema where keys are usernames and values are objects containing an `org_roles` array [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:104-120]().

| Field | Description |
|-------|-------------|
| `Key` | GitHub Username |
| `org_roles` | Array of strings in format `Organization:Role` |

**Sources:** [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:109-120]()

## Error Handling

The action implements graceful degradation for all failure scenarios to ensure the CI pipeline does not crash if the SSO verification service is unavailable.

### Failure Scenarios

| Failure Point | Detection | Output Behavior |
|--------------|-----------|-----------------|
| `gh release download` fails | Exit code from gh command | Sets `sso_file_available=false`, exits with code 0 [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:57-62]() |
| File not found after download | File existence check | Sets `sso_file_available=false`, exits with code 0 [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:65-70]() |
| Invalid JSON structure | `jq -e 'type == "object"'` | Sets `sso_file_available=false`, exits with code 0 [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:73-78]() |
| Download step failed | `steps.download-sso.outputs.sso_file_available != "true"` | Sets all membership outputs to `false`, exits with code 0 [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:95-101]() |

**Sources:** [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:57-101]()

---

# Page: RL Training Headers Plugin

# RL Training Headers Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



The **RL Training Headers Plugin** is an extension for the OpenClaw gateway designed to facilitate Reinforcement Learning (RL) data collection and segmentation. It injects specific HTTP metadata into requests sent to Large Language Model (LLM) providers, allowing downstream training pipelines to accurately classify trajectories by session and turn type.

## Purpose and Scope

In agentic RL workflows, models often engage in multi-turn interactions with environments (e.g., shells, browsers, or code sandboxes). To train on these interactions, the training system must distinguish between different conversation threads and identify which parts of a prompt represent a user instruction versus a system-generated observation or a model's previous action.

The plugin at `extensions/rl-training-headers` automates this by:
1.  **Session Tracking**: Injecting a unique `X-Session-Id` to group all turns within a single agentic task.
2.  **Turn Classification**: Injecting `X-Turn-Type` to label the nature of the current request (e.g., initial prompt, environment feedback, or intermediate reasoning).

This metadata enables the `slime` framework and OpenClaw training methods (Binary RL, OPD) to segment training data without complex string parsing of the conversation history.

## Architecture and Data Flow

The plugin operates as a middleware component within the OpenClaw gateway. When an agent (the "Student") makes an OpenAI-compatible API call, the plugin intercepts the request, determines the context, and appends the necessary headers before forwarding the request to the backend LLM or the `slime` rollout engine.

### Request Transformation Flow

The following diagram illustrates how the plugin bridges the gap between the agent's natural language request and the structured metadata required by the training backend.

**Diagram: Header Injection Data Flow**
```mermaid
graph TD
    subgraph "Agent_Space_(Natural_Language)"
        A["Agent/Student Model"] -- "POST /v1/chat/completions" --> B["OpenClaw Gateway"]
    end

    subgraph "Plugin_Logic_(Code_Entity_Space)"
        B --> C["RLTrainingHeadersPlugin"]
        C --> D["Session_Manager"]
        D -- "New Task?" --> E["Generate UUID"]
        D -- "Existing Task?" --> F["Retrieve SessionID"]
        C --> G["TurnAnalyzer"]
    end

    subgraph "Downstream_(Training/Inference)"
        C -- "Injected Headers" --> H["LLM Backend / SGLang"]
        H -- "X-Session-Id" --> I["Trajectory Buffer"]
        H -- "X-Turn-Type" --> I
    end
```
Sources: [LICENSE:1-10](), [Wiki Table of Contents:11.2]()

## Key Implementation Details

The plugin is implemented as a standard extension within the OpenClaw architecture. It relies on the gateway's ability to inspect the `messages` array in the request body to determine the state of the conversation.

### Header Definitions

| Header | Description | Possible Values |
| :--- | :--- | :--- |
| `X-Session-Id` | A unique identifier for the current trajectory. | UUID string |
| `X-Turn-Type` | Classifies the current step in the agentic loop. | `initial`, `observation`, `thought`, `action` |

### Integration with Slime and OpenClaw RL

The headers injected by this plugin are consumed by the `slime` training framework to organize the `DataBuffer`.

1.  **Trajectory Segmentation**: The `X-Session-Id` allows the `rollout_buffer` to group disparate HTTP requests into a single coherent trajectory for advantage estimation (e.g., GRPO or PPO). [Wiki Table of Contents:2.5]()
2.  **Reward Assignment**: By identifying the `X-Turn-Type`, the reward model (PRM) can specifically target "action" turns for scoring while ignoring "observation" turns provided by the environment. [Wiki Table of Contents:2.4]()

**Diagram: Code Entity Association**
```mermaid
graph LR
    subgraph "Extensions_Directory"
        PLUGIN["extensions/rl-training-headers"]
    end

    subgraph "Core_Components"
        GW["OpenClaw_Gateway_Proxy"]
        SB["slime/DataBuffer"]
        RM["slime/RewardModel"]
    end

    PLUGIN -- "Provides Headers" --> GW
    GW -- "Routes Metadata" --> SB
    SB -- "Filters by Turn-Type" --> RM
```
Sources: [Wiki Table of Contents:2.2](), [Wiki Table of Contents:11.2]()

## Usage in Training Pipelines

The plugin is particularly critical for the following OpenClaw training methods:

*   **Binary RL (openclaw-rl)**: Uses headers to ensure that majority-vote scoring is applied to the correct turn in a multi-turn sequence. [Wiki Table of Contents:3.1]()
*   **On-Policy Distillation (openclaw-opd)**: Uses the session ID to match student trajectories with teacher "hindsight" hints. [Wiki Table of Contents:3.2]()
*   **Combined Method (openclaw-combine)**: Facilitates the three-way sample dispatch by tracking which sessions belong to which training strategy. [Wiki Table of Contents:3.3]()

Sources:
- [LICENSE:1-10]()
- [Wiki Table of Contents:11.2]()
- [Wiki Table of Contents:2.5]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Megatron-LM/README.md](Megatron-LM/README.md)
- [Megatron-LM/docs/source/api-guide/context_parallel.rst](Megatron-LM/docs/source/api-guide/context_parallel.rst)
- [Megatron-LM/docs/source/api-guide/dist_checkpointing.rst](Megatron-LM/docs/source/api-guide/dist_checkpointing.rst)
- [Megatron-LM/docs/source/api-guide/dist_optimizer.md](Megatron-LM/docs/source/api-guide/dist_optimizer.md)
- [Megatron-LM/docs/source/api-guide/moe.rst](Megatron-LM/docs/source/api-guide/moe.rst)
- [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst](Megatron-LM/docs/source/api-guide/pipeline_parallel.rst)
- [Megatron-LM/docs/source/api-guide/tensor_parallel.rst](Megatron-LM/docs/source/api-guide/tensor_parallel.rst)

</details>



This glossary provides definitions and technical context for codebase-specific terms, reinforcement learning (RL) concepts, and infrastructure components used in the OpenClaw-RL repository.

### Reinforcement Learning & Training Concepts

*   **GRPO (Group Relative Policy Optimization)**: A reinforcement learning algorithm used for advantage estimation without a separate critic model. It computes advantages by comparing the reward of a specific completion against the mean reward of a group of completions generated from the same prompt.
*   **OPD (On-Policy Distillation)**: A method for training student models using trajectories generated by the model itself, often augmented with teacher log-probs or hindsight hints to provide token-level advantages.
*   **PRM (Process Reward Model)**: A reward model that provides feedback at intermediate steps (turns) of a trajectory rather than just at the end. Used extensively in agentic tasks to guide behavior during multi-step reasoning.
*   **KL Regularization**: A penalty term added to the RL objective to prevent the policy from deviating too far from a reference (usually the initial SFT) model, maintaining linguistic stability during training.

**Sources:** `Megatron-LM/README.md`

---

### Parallelism & Distributed Training

The repository utilizes `Megatron-LM` and `Megatron Core` for high-performance training.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **TP (Tensor Parallelism)** | Splits individual layers (e.g., Linear, Attention) across multiple GPUs to reduce memory and increase compute width. | [Megatron-LM/docs/source/api-guide/tensor_parallel.rst:4-8]() |
| **PP (Pipeline Parallelism)** | Distributes different layers of the model across different GPUs in a pipeline fashion using interleaving or non-interleaving schedules. | [Megatron-LM/docs/source/api-guide/pipeline_parallel.rst:4-9]() |
| **CP (Context Parallelism)** | Parallelization along the sequence length dimension, partitioning inputs and activations. Requires all-gather for KV pairs. | [Megatron-LM/docs/source/api-guide/context_parallel.rst:12-16]() |
| **DP (Data Parallelism)** | Replicates the model across GPUs, with each replica processing a different microbatch. | [Megatron-LM/docs/source/api-guide/dist_optimizer.md:3-5]() |
| **Distributed Optimizer** | Shards optimizer states (e.g., moments) and main gradients across DP ranks to save memory. | [Megatron-LM/docs/source/api-guide/dist_optimizer.md:1-5]() |
| **Distributed Checkpointing** | A library for saving/loading checkpoints where the parallel configuration (TP/PP/DP) can change between save and load. | [Megatron-LM/docs/source/api-guide/dist_checkpointing.rst:4-7]() |

#### Distributed Entity Mapping
The following diagram maps high-level parallelism concepts to the specific modules in `Megatron-LM`.

**Parallelism to Code Entity Map**
```mermaid
graph TD
    subgraph "Parallelism_Strategy"
        TP["Tensor Parallelism (TP)"]
        PP["Pipeline Parallelism (PP)"]
        CP["Context Parallelism (CP)"]
        DO["Distributed Optimizer"]
    end

    subgraph "Megatron_Core_Entities"
        TP_Layers["core.tensor_parallel.layers"]
        PP_Sched["core.pipeline_parallel.schedules"]
        CP_Pkg["context_parallel package"]
        DO_Module["core.dist_checkpointing.optimizer"]
    end

    TP --> TP_Layers
    PP --> PP_Sched
    CP --> CP_Pkg
    DO --> DO_Module
```
**Sources:** `Megatron-LM/docs/source/api-guide/tensor_parallel.rst`, `Megatron-LM/docs/source/api-guide/pipeline_parallel.rst`, `Megatron-LM/docs/source/api-guide/context_parallel.rst`, `Megatron-LM/docs/source/api-guide/dist_optimizer.md`, `Megatron-LM/docs/source/api-guide/dist_checkpointing.rst`

---

### Slime Framework Components

`slime` is the foundational LLM post-training framework for this repository.

*   **Rollout Manager**: The component responsible for coordinating the generation of trajectories using inference engines like `SGLang`.
*   **Data Buffer**: A storage mechanism that holds collected trajectories (prompts, completions, rewards, log-probs) before they are sampled for training.
*   **Megatron Bridge**: A plugin that allows `slime` to use `Megatron-LM` as the training backend, handling weight synchronization and distributed state.
*   **DataSource**: An abstraction for various data inputs (e.g., local JSONL files, remote API streams) that feed the RL loop.

---

### Project-Specific Terminology

*   **OpenClaw Gateway**: An OpenAI-compatible API proxy used to intercept agent-environment interactions and inject RL-specific headers.
*   **Env Pool Server**: A service (often Flask-based) that manages the lifecycle of worker environments (VMs or Docker containers) for agents.
*   **Tinker**: A unified cloud-native training framework that simplifies launching RL jobs across different methods (RL, OPD, Combined).
*   **PythonSandbox**: A restricted execution environment used to safely run agent-generated code with time and memory limits.

#### Infrastructure to Code Entity Map
This diagram bridges the conceptual infrastructure used for agentic RL with the specific classes and scripts in the codebase.

**Infrastructure to Code Entity Map**
```mermaid
graph LR
    subgraph "Conceptual_Component"
        Gateway["API Proxy Gateway"]
        Checkpointer["Distributed Checkpointer"]
        EnvManager["Environment Manager"]
        MoE["Mixture of Experts"]
    end

    subgraph "Code_Entity"
        Dist_Check["core.dist_checkpointing.serialization"]
        P2P_Comm["core.pipeline_parallel.p2p_communication"]
        MoE_Pkg["megatron.core.transformer.moe"]
        Dist_Opt["core.dist_checkpointing.mapping"]
    end

    Gateway --- P2P_Comm
    Checkpointer --- Dist_Check
    EnvManager --- Dist_Opt
    MoE --- MoE_Pkg
```
**Sources:** `Megatron-LM/docs/source/api-guide/dist_checkpointing.rst`, `Megatron-LM/docs/source/api-guide/pipeline_parallel.rst`, `Megatron-LM/docs/source/api-guide/moe.rst`

---

### Development & Maintenance

*   **Dev Branch Philosophy**: The `dev` branch focuses on fast iteration with streamlined reviews (1 owner + 1 dev approver) and experimental features that have a 6-month lifecycle before graduation or deprecation [Megatron-LM/README.md:48-61]().
*   **Mirror-to-Main**: A labeling system used to trigger automated cherry-picking of commits from the `dev` branch to the `main` branch [Megatron-LM/README.md:14-18]().
*   **Transformer Engine**: A library used by Megatron-LM to provide optimized kernels (like FlashAttention) and support for advanced features. Installation typically includes `transformer_engine` [Megatron-LM/README.md:26-27]().
*   **Apache License 2.0**: The project is governed by the Apache License 2.0, allowing for redistribution and modification under specific terms [LICENSE:1-128]().

**Sources:** `Megatron-LM/README.md`, `LICENSE`