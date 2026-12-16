# Page: AReno Overview

# AReno Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)

</details>



AReno (**A**System **Re**inforcement Learning **Nano**) is a high-performance, self-contained toolkit designed for LLM post-training (RL, SFT, DPO), serving, and agentic RL [README.md:16-18](). Originally developed by the ASystem Team at Ant Group, AReno is optimized for single-node efficiency, extracting maximum performance without requiring external training or inference backends [README.md:18-22]().

The project's mission is to make LLM reinforcement learning accessible by providing a full-stack solution—from custom CUDA kernels to an OpenAI-compatible agent proxy—in a single package [README.md:22-26]().

### Design Philosophy

AReno is built on three core pillars that distinguish it from distributed training frameworks:

*   **Single-Node, Full-Stack**: AReno brings rollout, scoring, inference, and optimizer steps into a unified engine [docs/index.rst:10-10](). It eliminates the overhead of wiring together separate serving frameworks and trainers [README.md:20-22]().
*   **Kernel-First Runtime**: Performance is driven by `areno_accel`, a custom layer of fused CUDA kernels for hot paths like MoE routing, token movement, and normalization [docs/index.rst:25-25]().
*   **Agentic-by-Default**: Unlike standard RL libraries that treat environments as simple reward functions, AReno includes a local proxy that allows models to interact with tools during the rollout phase, capturing full trajectories for training [README.md:32-32]().

### System Architecture

The codebase is organized into a strictly layered architecture, moving from high-level user interfaces down to hardware-specific acceleration.

#### The Code Entity Space
The following diagram maps the logical subsystems to their primary implementation files and classes.

**Diagram: AReno Subsystem Mapping**
```mermaid
graph TD
    subgraph "User Interface (CLI/SDK)"
        CLI["areno/cli/"]
        SDK["areno/api/trainer.py: Trainer"]
    end

    subgraph "Orchestration Layer"
        Registry["areno/api/algorithms.py: AlgorithmSpec"]
        Engine["areno/engine/engine.py: ArenoEngine"]
    end

    subgraph "Model & Hardware"
        Models["areno/models/: ModelAdapter"]
        Accel["areno/accel/: areno_accel (CUDA)"]
    end

    CLI --> SDK
    SDK --> Registry
    SDK --> Engine
    Engine --> Models
    Models --> Accel
    Engine --> Accel
```
**Sources:** [AGENTS.md:89-95](), [README.md:33-33](), [docs/index.rst:147-156]()

### Supported Algorithms

AReno supports a variety of post-training methods accessible via the `--algo` flag in the CLI or the `AlgorithmSpec` registry in the SDK [README.md:30-30]().

| Category | Algorithms | Implementation Path |
| :--- | :--- | :--- |
| **Supervised** | SFT | `areno/api/loss_fns/sft.py` |
| **Preference** | DPO | `areno/api/loss_fns/dpo.py` |
| **Reinforcement** | PPO, GRPO, GSPO | `areno/api/loss_fns/` |
| **Agentic** | Agentic Rollout | `areno/engine/rollout/` |

**Sources:** [AGENTS.md:18-19](), [docs/index.rst:16-16](), [AGENTS.md:112-114]()

### Agentic Training Flow

AReno's "Agentic-by-Default" design allows models to perform multi-turn tool use during training. The engine starts a local OpenAI-compatible proxy, the agent interacts with it to generate a trajectory, and the engine then converts that trajectory into tokens, logprobs, and rewards for the training step [docs/index.rst:26-26]().

**Diagram: Agentic Rollout Loop**
```mermaid
sequenceDiagram
    participant T as areno.api.Trainer
    participant P as OpenAI Proxy (areno/cli/serve.py)
    participant A as Agent Function (User Code)
    participant E as ArenoEngine (areno/engine/engine.py)

    T->>E: rollout_batch()
    E->>P: Start Local Session
    A->>P: ChatCompletion Requests (Multi-turn)
    P->>E: INFER_ROLLOUT (Token Gen)
    E-->>P: Logprobs & Tokens
    P-->>A: Tool Calls / Content
    A->>T: Return Trajectories + Rewards
    T->>E: train(trajectories)
```
**Sources:** [README.md:32-32](), [docs/index.rst:26-26](), [AGENTS.md:127-127]()

### Getting Started and Governance

For detailed instructions on setting up your environment or contributing to the project, please refer to the child pages:

*   **[Getting Started: Installation and Environment Setup](#1.1)**: Covers requirements (NVIDIA GPU, CUDA 8.0+), the `areno_accel` build process, and using `areno check` for diagnostics [README.md:37-57]().
*   **[Contributing and Repository Governance](#1.2)**: Details the PR workflow, testing with `pytest -k cpu`, and how new algorithms graduate from `experimental/` to the core API [AGENTS.md:25-26](), [AGENTS.md:95-95]().

**Sources:** [README.md:37-57](), [AGENTS.md:25-26](), [AGENTS.md:95-95]()

---

# Page: Getting Started: Installation and Environment Setup

# Getting Started: Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [RELEASE.md](RELEASE.md)
- [areno/accel/_extension.py](areno/accel/_extension.py)
- [docs/getting-started/build.rst](docs/getting-started/build.rst)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/test_setup_guardrails_cpu.py](tests/test_setup_guardrails_cpu.py)

</details>



This page provides a step-by-step guide to installing AReno, building the `areno_accel` CUDA extension, and verifying your environment. AReno is designed for high-performance RL post-training on single-node NVIDIA GPU systems and requires specific hardware and software configurations for its kernel-first architecture.

## Hardware and Platform Compatibility

AReno is optimized for Linux environments with NVIDIA GPUs. While metadata and documentation can be generated on other platforms, training and serving require a CUDA-capable environment [docs/getting-started/build.rst:17-31]().

| Environment | Status | Notes |
| :--- | :--- | :--- |
| **Linux x86_64** | Supported | Primary target. Requires CUDA-enabled PyTorch >= 2.6 [docs/getting-started/build.rst:17-19](). |
| **Linux aarch64** | Supported | Target for Grace-Blackwell. Build with `--no-build-isolation` [docs/getting-started/build.rst:20-22](). |
| **Windows WSL2** | Supported | Follow the Linux installation path inside WSL2 [docs/getting-started/build.rst:23-25](). |
| **macOS** | Metadata Only | Training/serving not supported. Use `ARENO_BUILD_EXT=0` [docs/getting-started/build.rst:26-28](). |

### Attention Backends
AReno supports two attention backends controlled via the `--attn-backend` flag [docs/getting-started/build.rst:115-119]():
1.  **flash**: Default high-throughput path. Requires `flash-attn` installation. Supported on Ampere (A100), Hopper (H100), and newer GPUs.
2.  **native**: Compatibility path. Automatically used on older GPUs (e.g., Tesla T4) or when `flash-attn` is missing.

**Sources:** [docs/getting-started/build.rst:8-32](), [docs/getting-started/build.rst:115-119]()

---

## Installation Procedure

### 1. Prerequisites
Before installing AReno, ensure your environment has a CUDA-enabled version of PyTorch (>= 2.6) and the `psutil` package, which is required by the CUDA extension builder to manage parallel compile jobs [setup.py:12-12](), [setup.py:29-37]().

```bash
pip install torch>=2.6 psutil
# Optional: Install flash-attn for high-throughput attention
pip install flash-attn>=2.7
```

### 2. Building from Source (Editable)
AReno uses an editable installation with `--no-build-isolation` to ensure the compiled `areno_accel` extension is ABI-compatible with your installed PyTorch and CUDA toolkit [docs/getting-started/build.rst:106-114]().

```bash
# Set architecture (e.g., 9.0 for H100, 8.0 for A100)
export TORCH_CUDA_ARCH_LIST="9.0"
export MAX_JOBS=64
pip install -e . --no-build-isolation
```

**Sources:** [setup.py:12-12](), [setup.py:29-37](), [docs/getting-started/build.rst:101-131]()

---

## The areno_accel CUDA Extension

The `areno_accel` extension contains fused CUDA kernels critical for performance. The build process is managed by `setup.py`, which compiles several source files into the `areno.accel._areno_accel` module [setup.py:55-70]().

### Extension Build Data Flow
The following diagram illustrates how `setup.py` validates the environment before invoking the `CUDAExtension` builder.

**Build Logic and Dependency Validation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command"
        "Build Requirements"
    end

    subgraph "Code Entity Space (setup.py)"
        A["pip install -e ."] --> B["_cuda_extensions()"]
        B --> C{"_metadata_only_command()"}
        C -- "No" --> D["_check_supported_build_platform()"]
        D --> E["_require_torch()"]
        E --> F["_check_torch_version()"]
        F --> G["_check_cuda_torch()"]
        G --> H["_set_default_cuda_arch_list()"]
        H --> I["CUDAExtension definition"]
    end

    I --> J["areno/accel/csrc/extension.cpp"]
    I --> K["areno/accel/csrc/activation.cu"]
    I --> L["areno/accel/csrc/attention.cu"]
    I --> M["... (other .cu files)"]
```
**Sources:** [setup.py:19-76](), [setup.py:79-125]()

### Runtime Loading
At runtime, AReno uses a lazy loader in `areno/accel/_extension.py` to import the compiled binary. This allows the package to be imported for metadata/type-checking even if the extension is missing [areno/accel/_extension.py:1-9]().

```python
# areno/accel/_extension.py:21-41
def extension():
    global _EXT
    if _EXT is None:
        _EXT = importlib.import_module("areno.accel._areno_accel")
    return _EXT
```

**Sources:** [areno/accel/_extension.py:1-41]()

---

## Environment Verification

After installation, use the `areno` CLI to verify the setup.

### areno check
The `areno check` command performs a diagnostic sweep, ensuring:
*   PyTorch is installed and CUDA-enabled [setup.py:92-124]().
*   `CUDA_HOME` is set and `nvcc` is available [setup.py:41-54]().
*   The `areno_accel` extension is correctly compiled and loadable [areno/accel/_extension.py:26-40]().

### areno env
For troubleshooting, `areno env --json` generates a machine-readable report of the system state, including library versions and hardware capabilities [docs/getting-started/build.rst:145-149]().

**Sources:** [docs/getting-started/build.rst:136-156]()

---

## Docker-Based Setup

Docker is the recommended "escape hatch" for environments with complex local dependency conflicts. The provided `Dockerfile` uses the NVIDIA PyTorch runtime as a base [Dockerfile:1-2]().

### Build and Run
```bash
# Build the image
docker build -t areno .

# Run the readiness check
docker run --gpus all --rm -it areno areno check
```

### Development Mounting
To develop locally while running inside the container, mount the repository and the Hugging Face cache [docs/getting-started/build.rst:49-59]():

```bash
docker run --gpus all --rm -it \
  -v $PWD:/workspace/areno \
  -v $HOME/.cache/huggingface:/root/.cache/huggingface \
  areno \
  /bin/bash
```

**Sources:** [Dockerfile:1-29](), [docs/getting-started/build.rst:33-74]()

---

## Summary of Environment Guardrails

AReno implements strict checks during `setup.py` to prevent broken installations. The following table maps common failure modes to the code entities that handle them.

| Failure Mode | Handling Function | Error Message Context |
| :--- | :--- | :--- |
| Missing PyTorch | `_require_torch` [setup.py:92]() | "PyTorch is not installed" |
| CPU-only PyTorch | `_check_cuda_torch` [setup.py:115]() | "this PyTorch install is CPU-only" |
| Missing `psutil` | `_cuda_extensions` [setup.py:29]() | "missing dependency `psutil`" |
| Missing `nvcc` | `_cuda_extensions` [setup.py:48]() | "nvcc was not found" |
| Non-Linux OS | `_check_supported_build_platform` [setup.py:79]() | "install is not supported on this platform" |

**Installation Flow Diagram**
```mermaid
graph LR
    subgraph "Natural Language"
        "Check Environment"
        "Install Package"
        "Verify Extension"
    end

    subgraph "Code Space"
        CLI["areno.cli.main:main"] -- "check" --> DIAG["areno check"]
        PYP["pyproject.toml"] -- "dependencies" --> PIP["pip install"]
        PIP --> SET["setup.py"]
        SET -- "builds" --> ACC["areno.accel._areno_accel"]
        DIAG -- "imports" --> ACC
    end
```

**Sources:** [setup.py:1-178](), [pyproject.toml:39-53](), [areno/accel/_extension.py:21-41](), [docs/getting-started/build.rst:136-156]()

---

# Page: Contributing and Repository Governance

# Contributing and Repository Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/doc.yml](.github/ISSUE_TEMPLATE/doc.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/cpu_unit_tests.yml](.github/workflows/cpu_unit_tests.yml)
- [.github/workflows/pr-style.yml](.github/workflows/pr-style.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/__init__.py](tests/__init__.py)

</details>



This page outlines the standards and procedures for contributing to the AReno codebase. AReno follows a "kernel-first" and "single-node efficiency" philosophy, which dictates how new features—especially algorithms—are integrated into the repository.

## Contribution Workflow

AReno utilizes a standard fork-and-pull-request model with strict enforcement of coding standards via automated hooks and CI pipelines.

### Pull Request (PR) Lifecycle
1.  **Fork and Clone**: Contributors should fork the repository and clone it locally, setting the upstream remote to `no-pushing` to prevent accidental direct pushes [CONTRIBUTING.md:101-110]().
2.  **Branching**: Work must be performed on a descriptive feature branch created from a synchronized `main` branch [CONTRIBUTING.md:112-119]().
3.  **Development**: Code should match the surrounding style and remain "surgical," touching only necessary components [CONTRIBUTING.md:168-169]().
4.  **Verification**: Before submission, contributors must verify that the CPU test suite passes using `pytest tests/ -k cpu` [CONTRIBUTING.md:171-175]().
5.  **Submission**: PR titles and commit messages must follow the **Conventional Commits** specification (e.g., `feat:`, `fix:`, `docs:`) [CONTRIBUTING.md:148-166]().

### AI Usage Policy
While AReno encourages the use of AI tools for development, the project will not review fully AI-generated PRs from first-time contributors [CONTRIBUTING.md:11-18](). Human submitters must be able to defend every line of their proposed changes [CONTRIBUTING.md:21-22]().

**Sources:** [CONTRIBUTING.md:11-169](), [.github/PULL_REQUEST_TEMPLATE.md:34-40]()

---

## Coding Standards and Enforcement

AReno enforces strict linting, formatting, and commit standards through `pre-commit` and GitHub Actions.

### Pre-commit Hooks
The repository includes a `.pre-commit-config.yaml` that orchestrates several checks [CONTRIBUTING.md:139-144]():
*   **Ruff**: Used for both linting (`ruff --fix`) and formatting (`ruff-format`) of Python files [.pre-commit-config.yaml:25-34]().
*   **Conventional Commits**: Validates that commit messages use approved prefixes such as `feat`, `fix`, `refactor`, `perf`, and `test` [.pre-commit-config.yaml:37-53]().
*   **General Sanitization**: Fixes end-of-file markers, removes trailing whitespace, and prevents the accidental commit of large files or private keys [.pre-commit-config.yaml:9-24]().

### CI Validation
GitHub Actions mirror these local checks to ensure compliance:
*   **Lint Workflow**: Runs `pre-commit` against all files and validates the commit history of the PR [.github/workflows/pre-commit.yml:20-59]().
*   **PR Style**: Specifically checks the PR title against the conventional commit regex [.github/workflows/pr-style.yml:13-28]().

**Sources:** [CONTRIBUTING.md:139-166](), [.pre-commit-config.yaml:1-53](), [.github/workflows/pre-commit.yml:1-59](), [.github/workflows/pr-style.yml:1-29]()

---

## Testing Requirements

AReno uses a dual-path testing strategy to balance fast feedback with hardware-specific validation.

### CPU Unit Tests
The primary feedback loop for contributors is the CPU-only test suite. This suite validates algorithm logic, configuration parsing, and API contracts without requiring an NVIDIA GPU [CONTRIBUTING.md:171-175]().
*   **Execution**: `pytest tests/ -k cpu` [CONTRIBUTING.md:175]().
*   **CI Environment**: The `cpu_unit_tests.yml` workflow installs a CPU-version of Torch and sets `ARENO_BUILD_EXT=0` to bypass CUDA extension requirements during testing [.github/workflows/cpu_unit_tests.yml:78-79]().

### Integration and GPU Tests
Tests that require `areno_accel` or GPU hardware should be written to skip gracefully if the environment is insufficient [CONTRIBUTING.md:178-179](). New behavior must be covered by tests; PRs without test coverage are generally rejected [.github/PULL_REQUEST_TEMPLATE.md:30-31]().

**Sources:** [CONTRIBUTING.md:171-179](), [.github/workflows/cpu_unit_tests.yml:1-83](), [.github/PULL_REQUEST_TEMPLATE.md:30-38]()

---

## Algorithm Graduation Path

AReno provides a structured path for integrating new post-training methods. This "graduation" model protects the stable API while allowing for rapid experimentation.

### 1. Experimental Phase (`experimental/`)
New or unstable algorithms are first implemented in the `areno/experimental/` directory [CONTRIBUTING.md:78-80](). This allows contributors to iterate on the implementation without committing to a long-term stable interface.

### 2. Implementation Components
To implement an algorithm, a contributor must provide:
*   **AlgorithmSpec**: Defined via `register_algorithm(...)` in `areno/api/algorithms.py` [CONTRIBUTING.md:76-77]().
*   **Loss Function**: Implemented within `areno/api/loss_fns/` [CONTRIBUTING.md:77-78]().

### 3. API Graduation (`api/`)
Once an algorithm has proven its efficiency (meaningful improvement in throughput or memory) or simplicity, it can graduate to the stable `areno/api/` surface [CONTRIBUTING.md:63-81]().

### Natural Language to Code Entity Space: Algorithm Registration
The following diagram illustrates how a conceptual "Algorithm" is mapped to specific code entities within the AReno structure.

**Diagram: Algorithm Implementation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["New RL Algorithm Concept"]
    end

    subgraph "Code Entity Space"
        B["areno/experimental/"] -- "Initial landing" --> C["AlgorithmSpec"]
        C -- "register_algorithm()" --> D["areno/api/algorithms.py"]
        E["Loss Function"] -- "Implementation" --> F["areno/api/loss_fns/"]
        
        D -. "References" .-> F
        G["areno train --algorithm"] -- "CLI Lookup" --> D
    end

    A --> B
```
**Sources:** [CONTRIBUTING.md:61-81]()

---

## Issue Governance and Templates

The repository uses structured templates to ensure that maintainers have the necessary context to act on reports.

| Template Type | Purpose | Required Fields |
| :--- | :--- | :--- |
| **Bug Report** | Report issues in AReno itself | OS/Python/CUDA versions, reproduction snippet, `areno env --json` output [.github/ISSUE_TEMPLATE/bug_report.yml]() |
| **Feature Request** | Propose enhancements | Motivation, detailed proposal, reference paper [.github/ISSUE_TEMPLATE/feature_request.yml]() |
| **Question** | Usage support | Scope (Algorithm, Training, etc.), context [.github/ISSUE_TEMPLATE/question.yml]() |
| **Documentation** | Fix docs | Location (file/URL), suggested fix [.github/ISSUE_TEMPLATE/doc.yml]() |

### System Diagnostics
When reporting bugs, contributors are expected to provide diagnostic data generated by the CLI:
*   `areno check`: Validates the CUDA environment and extension loading [.github/ISSUE_TEMPLATE/bug_report.yml:111-117]().
*   `areno env --json`: Provides a machine-readable report of the system configuration [.github/ISSUE_TEMPLATE/bug_report.yml:102-108]().

**Diagram: Bug Reporting Data Flow**
```mermaid
graph LR
    subgraph "Contributor Environment"
        A["CLI: areno check"]
        B["CLI: areno env --json"]
    end

    subgraph "GitHub Issue (bug_report.yml)"
        C["Environment Section"]
        D["Diagnostics Section"]
    end

    subgraph "Maintainer Triage"
        E["areno/api/"]
        F["areno_accel/"]
    end

    A --> D
    B --> D
    D --> E
    D --> F
```
**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-126](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-40](), [.github/ISSUE_TEMPLATE/question.yml:1-41]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [areno/api/__init__.py](areno/api/__init__.py)
- [areno/api/loss_fns/__init__.py](areno/api/loss_fns/__init__.py)
- [areno/engine/protocol.py](areno/engine/protocol.py)
- [areno/engine/runtime/rollout.py](areno/engine/runtime/rollout.py)
- [tests/test_protocol_cpu.py](tests/test_protocol_cpu.py)

</details>



AReno is built on a strictly layered architecture designed to separate high-level training logic from low-level distributed execution and hardware acceleration. The system transitions from high-level Python SDKs down to fused CUDA kernels through four distinct layers.

## Layered Hierarchy

The following diagram illustrates the flow of control and data from the user interface down to the GPU hardware:

### System Layer Overview
```mermaid
graph TD
    subgraph "User Space"
        CLI["areno CLI (areno/cli/)"]
        SDK["Trainer SDK (areno/api/trainer.py)"]
    end

    subgraph "Logic Layer"
        API["API Layer (areno/api/)"]
        ALGO["Algorithm Registry (areno/api/algorithms.py)"]
        LOSS["Loss Functions (areno/api/loss_fns/)"]
    end

    subgraph "Execution Layer"
        ENGINE["ArenoEngine (areno/engine/engine.py)"]
        CLUSTER["TPCluster (areno/engine/protocol.py)"]
        WORKER["Worker Ranks (areno/engine/worker.py)"]
    end

    subgraph "Hardware Layer"
        ACCEL["areno_accel (areno/accel/)"]
        CUDA["CUDA Kernels (.cu)"]
    end

    CLI --> SDK
    SDK --> API
    API --> ALGO
    ALGO --> LOSS
    API --> ENGINE
    ENGINE --> CLUSTER
    CLUSTER --> WORKER
    WORKER --> ACCEL
    ACCEL --> CUDA
```
**Sources:** [AGENTS.md:88-95](), [areno/api/trainer.py:127-127](), [areno/engine/protocol.py:1-9]()

---

## CLI and API Layers

The **CLI Layer** provides entry points like `areno train` and `areno serve`. These are thin wrappers around the **API Layer**, specifically the `Trainer` class. 

The `Trainer` manages the high-level lifecycle of an RL or SFT task. It interacts with the **Algorithm Registry**, which defines how specific algorithms (like PPO, GRPO, or DPO) map to configurations and loss functions.

*   **Registry-Driven Model**: New algorithms are added by registering an `AlgorithmSpec` rather than modifying core engine code [AGENTS.md:47-47]().
*   **Separation of Concerns**: The API layer handles data loading and reward scoring, while delegating heavy tensor computation to the Engine.

For details, see [Trainer API and Algorithm Registry](#2.1) and [Loss Functions](#2.2).

**Sources:** [areno/api/__init__.py:18-30](), [areno/api/loss_fns/__init__.py:1-12]()

---

## Engine Layer

The **Engine Layer** (`ArenoEngine`) is the orchestrator for distributed execution. It abstracts away the complexity of Tensor Parallelism (TP) and Data Parallelism (DP).

### Coordinator-Worker Boundary
AReno uses a `TPCluster` to manage a pool of worker processes. The coordinator sends `Command` objects containing an `Op` (operation code) and a `Payload` to all ranks [areno/engine/protocol.py:31-55]().

### Code Entity Mapping: Engine Protocol
```mermaid
sequenceDiagram
    participant C as ArenoEngine (Coordinator)
    participant P as TPCluster (Protocol)
    participant W as Worker (Rank N)

    C->>P: broadcast(Op.INFER_ROLLOUT, RolloutPayload)
    P->>W: Send Command via mp.Queue
    Note over W: Execute generate()
    W->>P: Send WorkerResult
    P->>C: Return aggregated RolloutOutput
    
    C->>P: broadcast(Op.TRAIN, TrainPayload)
    Note over W: Execute train_step()
    W->>C: WorkerResult(ok=True)
```
**Sources:** [areno/engine/protocol.py:31-70](), [areno/engine/runtime/rollout.py:1-8]()

For details, see [Engine: Distributed Execution and Worker Protocol](#2.3), [Engine: Inference, Rollout, and CUDA Graphs](#2.4), and [Engine: Training Step, Optimizer, and Checkpointing](#2.5).

---

## Acceleration Layer (`areno_accel`)

The bottom-most layer consists of the `areno_accel` C++ extension. This layer contains high-performance CUDA kernels for:
*   **Fused Compute**: Operations like `RMSNorm`, `RotaryEmbedding`, and fused activation functions.
*   **Memory Management**: Efficient KV-cache management for inference.
*   **Advanced Architectures**: Specialized kernels for Mixture-of-Experts (MoE) and Linear Attention.

**Sources:** [AGENTS.md:93-93](), [AGENTS.md:121-121]()

---

## Execution Phases: Rollout vs. Train

AReno enforces a strict boundary between the **Rollout Phase** and the **Train Phase** to optimize GPU utilization.

| Phase | Responsibility | Key Components |
| :--- | :--- | :--- |
| **Rollout** | Generating on-policy trajectories from the current model. | `InferenceScheduler`, KV-Cache, CUDA Graphs [areno/engine/protocol.py:71-88]() |
| **Train** | Computing gradients and updating weights using collected data. | `train_step`, `AdamW`, Loss Functions [areno/engine/protocol.py:91-96]() |

This boundary allows the engine to switch between highly optimized inference kernels (often using CUDA graphs) and training kernels (using activation checkpointing and gradient accumulation) without state leakage.

**Sources:** [areno/api/trainer.py:127-127](), [areno/engine/runtime/rollout.py:18-41]()

---

# Page: Trainer API and Algorithm Registry

# Trainer API and Algorithm Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/__init__.py](areno/__init__.py)
- [areno/api/algorithms.py](areno/api/algorithms.py)
- [areno/api/context.py](areno/api/context.py)
- [areno/api/roles.py](areno/api/roles.py)
- [areno/api/trainer.py](areno/api/trainer.py)
- [areno/api/trainer_config.py](areno/api/trainer_config.py)
- [areno/api/trainers/dpo.py](areno/api/trainers/dpo.py)
- [areno/api/trainers/policy_only.py](areno/api/trainers/policy_only.py)
- [areno/api/trainers/ppo.py](areno/api/trainers/ppo.py)
- [areno/api/trainers/sft.py](areno/api/trainers/sft.py)
- [tests/test_trainer_api_cpu.py](tests/test_trainer_api_cpu.py)

</details>



The **Trainer API** is the high-level entrypoint for algorithm scripts in AReno. It orchestrates the lifecycle of training by bridging the gap between dataset loading, tokenizer management, and the distributed execution engine (Backend). The **Algorithm Registry** provides a declarative system for mapping algorithm names (e.g., `ppo`, `grpo`) to specific trainer implementations and loss functions.

### Trainer Lifecycle and API

The `areno.api.Trainer` class manages the end-to-end lifecycle of a training run. It is designed to be backend-agnostic, allowing the same algorithm logic to run on different execution engines.

#### Key Lifecycle Methods
1.  **`__init__`**: Sets up the trainer without starting workers. It resolves the `BackendType` and initializes the `MetricsRecorder` [areno/api/trainer.py:34-64]().
2.  **`init()`**: The critical entrypoint that loads the tokenizer, creates the `Context`, and initializes backend workers [areno/api/trainer.py:66-79]().
3.  **`rollout_batch()` / `rollout_session()`**: Performs on-policy generation. It manages a `rollout_session` context that prepares the backend for inference [areno/api/trainer.py:104-125]().
4.  **`train()`**: Executes a gradient step. It takes a list of `TrainSequence` objects and a `loss_fn`, handling micro-batching and gradient accumulation [areno/api/trainer.py:217-238]().
5.  **`close()`**: Gracefully shuts down backend workers and flushes metrics [areno/api/trainer.py:265-273]().

#### Data Flow Diagram: Trainer Step
The following diagram illustrates the standard RL loop managed by the Trainer API.

**Trainer Execution Flow**
```mermaid
sequenceDiagram
    participant A as Algorithm Script
    participant T as areno.api.Trainer
    participant B as Backend (ArenoEngine)
    
    A->>T: init()
    T->>B: initialize(Context)
    
    Loop Training Steps
        A->>T: rollout_batch(prompts)
        T->>B: begin_rollout_session()
        T->>B: rollout_batch(tokens)
        B-->>T: RolloutResult
        T->>B: end_rollout_session()
        T-->>A: List[RolloutResult]
        
        Note over A: Calculate Rewards & Advantages
        
        A->>T: train(TrainSequence, loss_fn)
        T->>B: train(batch, loss_fn, mini_bs)
        B-->>T: TrainStats
        T-->>A: TrainStats
    end
    
    A->>T: close()
    T->>B: close()
```
**Sources:** [areno/api/trainer.py:66-273](), [areno/api/trainers/policy_only.py:43-132]()

---

### Algorithm Registry and Spec

The `AlgorithmSpec` registry [areno/api/algorithms.py:26-34]() defines how algorithms are dispatched. Each spec maps a string name to a trainer class and a default loss function.

| Algorithm | Trainer Class | Loss Function | Requires Rollout |
| :--- | :--- | :--- | :--- |
| `sft` | `SFTTrainer` | `sft_loss_fn` | No |
| `dpo` | `DPOTrainer` | `dpo_loss_fn` | No |
| `gspo` | `PolicyOnlyTrainer` | `gspo_loss_fn` | Yes |
| `grpo` | `PolicyOnlyTrainer` | `grpo_loss_fn` | Yes |
| `ppo` | `PPOTrainer` | `ppo_loss_fn` | Yes |

**Sources:** [areno/api/algorithms.py:154-196]()

#### Loss Function Binding
The registry uses a `loss_fn_factory` to bind algorithm-specific hyperparameters (like clipping epsilon) from the `TrainerConfig` to the loss function via `functools.partial` [areno/api/algorithms.py:142-152]().

---

### TrainerConfig Hierarchy

Configuration is managed via a hierarchical set of dataclasses in `areno/api/trainer_config.py`. This structure ensures that shared settings (like `tp_size` or `optimizer_lr`) are defined once, while algorithm-specific knobs are added where needed.

**Code Entity Space: Config Hierarchy**
```mermaid
classDiagram
    class TrainerConfig {
        +str algo
        +str ckpt
        +int tp_size
        +float optimizer_lr
        +areno_config()
    }
    class RolloutTrainerConfig {
        +int n_samples
        +float temperature
    }
    class PolicyTrainerConfig {
        +float gspo_clip_eps
        +float grpo_clip_eps
    }
    class DPOTrainerConfig {
        +str ref_ckpt
        +float dpo_beta
    }
    class PPOTrainerConfig {
        +str critic_ckpt
        +float kl_coef
        +int critic_warmup_steps
    }

    TrainerConfig <|-- RolloutTrainerConfig
    TrainerConfig <|-- DPOTrainerConfig
    RolloutTrainerConfig <|-- PolicyTrainerConfig
    PolicyTrainerConfig <|-- PPOTrainerConfig
```
**Sources:** [areno/api/trainer_config.py:20-184]()

---

### Implementation Details: PPO and Role Management

The `PPOTrainer` extends `PolicyOnlyTrainer` to handle complex multi-model interactions. It manages four distinct **Model Roles**:
1.  **Actor**: The trainable policy being optimized [areno/api/trainers/ppo.py:69]().
2.  **Ref**: A frozen copy of the initial policy used for KL penalty [areno/api/trainers/ppo.py:70]().
3.  **Critic**: A trainable value head used for Generalized Advantage Estimation (GAE) [areno/api/trainers/ppo.py:71]().
4.  **Reward**: An optional model-based reward scorer [areno/api/trainers/ppo.py:74]().

#### Role-Based Training Flow
The `PPOTrainer` overrides `_materialize_train_batch` to perform high-throughput scoring across all roles [areno/api/trainers/ppo.py:84-178](). It issues batched calls to the backend (e.g., `areno.score_logprobs` and `areno.score_values`) to amortize kernel launch costs across all sequences in a rollout batch.

**Natural Language to Code: PPO Training Step**
```mermaid
graph TD
    subgraph "Natural Language Process"
        P1["1. Generate Samples"]
        P2["2. Score Rewards"]
        P3["3. Compute KL & Advantages"]
        P4["4. Update Models"]
    end

    subgraph "Code Entity Space"
        C1["PolicyOnlyTrainer._run_prompt_rollout"]
        C2["PPOTrainer._score_rewards"]
        C3["areno.api.advantages.compute_gae"]
        C4["areno.api.trainer.Trainer.train"]
    end

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4

    C1 -- "rollout_results" --> C2
    C2 -- "rewards_all" --> C3
    C3 -- "advantages" --> C4
```
**Sources:** [areno/api/trainers/ppo.py:1-18](), [areno/api/trainers/policy_only.py:25-131]()

### Data Structures

The Trainer API relies on several key data structures to pass information between the algorithm logic and the engine:

*   **`PromptBatch`**: A container for a batch of input prompts and their associated metadata [areno/api/data.py]().
*   **`TrainSequence`**: The primary unit of training data. It contains `tokens`, `logprobs`, `advantages`, and a `prompt_mask` [areno/api/models.py]().
*   **`Context`**: A shared object carrying the `global_step`, tokenizer, and backend configuration [areno/api/context.py:11-34]().

**Sources:** [areno/api/trainer.py:18-22](), [areno/api/context.py:11-40]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/api/__init__.py](areno/api/__init__.py)
- [areno/api/advantages.py](areno/api/advantages.py)
- [areno/api/loss_fns/__init__.py](areno/api/loss_fns/__init__.py)
- [areno/api/rewards.py](areno/api/rewards.py)
- [tests/test_losses_rewards_cpu.py](tests/test_losses_rewards_cpu.py)

</details>



The AReno trainer consumes a set of bundled loss functions designed to support both Supervised Fine-Tuning (SFT) and various Reinforcement Learning from Human Feedback (RLHF) paradigms. These functions are standardized to accept a unified `data_pack` dictionary, allowing the engine to swap algorithms without modifying the underlying data pipeline [areno/api/loss_fns/__init__.py:1-12]().

## Data Layout and Interaction

Loss functions in AReno operate on two primary data layouts: **Padded** (tensor-based with masks) and **Packed** (flattened 1D tensors with sequence ID metadata). The `data_pack` acts as the bridge between the `ArenoEngine` rollout/inference phase and the training backward pass [areno/api/loss_fns/__init__.py:10-11]().

### Natural Language to Code Entity Mapping: Data Flow
This diagram illustrates how rollout trajectories and rewards are transformed into the `data_pack` entities consumed by the loss functions.

"Data Transformation Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        [Prompt] --> [Completion]
        [Completion] --> [Reward_Score]
    end

    subgraph "Code Entity Space"
        [RewardRecord] --> |"areno.api.rewards"| [Reward_Advantage_Logic]
        [Reward_Advantage_Logic] --> |"compute_group_advantages"| [Advantages_Tensor]
        [RolloutResult] --> |"areno.api.models"| [Logprobs_Tensor]
        
        [Advantages_Tensor] --> [data_pack]
        [Logprobs_Tensor] --> [data_pack]
        [LossMaskPolicy] --> |"areno.api.agentic"| [loss_mask]
        
        [loss_mask] --> [data_pack]
        [data_pack] --> [sft_loss_fn]
        [data_pack] --> [grpo_loss_fn]
        [data_pack] --> [ppo_loss_fn]
    end
```
Sources: [areno/api/rewards.py:32-50](), [areno/api/loss_fns/__init__.py:1-12](), [areno/api/agentic.py:9-17]()

## Bundled Loss Functions

AReno provides five primary loss implementations [areno/api/loss_fns/__init__.py:3-9]():

| Function | Algorithm | Description |
| :--- | :--- | :--- |
| `sft_loss_fn` | SFT | Supervised next-token NLL on target tokens. |
| `dpo_loss_fn` | DPO | Pairwise preference loss over chosen/rejected rows. |
| `grpo_loss_fn` | GRPO | PPO-style clipping applied per response token. |
| `gspo_loss_fn` | GSPO | Sequence-level clipping using length-averaged log ratios. |
| `ppo_loss_fn` | PPO | Clipped actor loss with optional KL penalty. |

### GRPO (Group Relative Policy Optimization)
`grpo_loss_fn` implements token-level clipped policy gradient. It supports both padded tensors and packed sequences. When using packed data, it aggregates response tokens using `packed_seq_ids` to normalize by the number of sequences [tests/test_losses_rewards_cpu.py:84-101]().

*   **Padded Path**: Uses `prompt_mask` and `loss_mask` to isolate response tokens [tests/test_losses_rewards_cpu.py:51-64]().
*   **Packed Path**: Uses `packed_response_mask` and `packed_advantages` [tests/test_losses_rewards_cpu.py:87-91]().

### PPO (Proximal Policy Optimization)
`ppo_loss_fn` calculates a clipped surrogate objective. It can optionally include a KL penalty against a reference model's logprobs (`ref_logprobs`) [tests/test_losses_rewards_cpu.py:102-119](). AReno supports multiple KL variants via `_kl_penalty`:
*   `kl`: Standard Kullback–Leibler divergence.
*   `abs`: Absolute difference.
*   `mse`: Mean Squared Error.
*   `low_var_kl`: Low-variance KL estimator [tests/test_losses_rewards_cpu.py:137-147]().

Sources: [areno/api/loss_fns/grpo.py:1-10](), [areno/api/loss_fns/ppo.py:1-15](), [tests/test_losses_rewards_cpu.py:49-136]()

## Advantage Estimation

Algorithms like GRPO, GSPO, and PPO rely on advantage estimation to scale the policy gradient.

### Group-Relative Advantages (GRPO/GSPO)
For GRPO and GSPO, advantages are computed by standardizing rewards within a group of samples generated from the same prompt [areno/api/rewards.py:1-7]().
The function `compute_group_advantages` calculates:
$$A_i = \frac{r_i - \text{mean}(r)}{\text{std}(r) + \epsilon}$$
This ensures the mean advantage within a prompt group is zero [areno/api/rewards.py:51-60]().

### Generalized Advantage Estimation (PPO)
PPO utilizes `compute_gae` to calculate per-token advantages [areno/api/advantages.py:1-7](). 
*   **Kernel Path**: AReno attempts to use the fused `cugae` CUDA kernel for performance [areno/api/advantages.py:29-32]().
*   **Fallback Path**: A Python implementation `_compute_gae_python` is used for CPU-only environments, calculating advantages $A_t$ and target returns $R_t$ via a backward pass over the trajectory [areno/api/advantages.py:51-75]().

"Advantage Estimation Logic"
```mermaid
graph LR
    subgraph "Input Tensors"
        [Rewards]
        [Values/Critic]
    end

    subgraph "Logic: areno.api.advantages"
        [compute_gae] --> |"Check for CUDA"| [_resolve_cugae]
        [_resolve_cugae] -- "Available" --> [cugae.compute_gae]
        [_resolve_cugae] -- "Missing" --> [_compute_gae_python]
    end

    subgraph "Logic: areno.api.rewards"
        [compute_group_advantages] --> |"Standardize"| [Group_Advantages]
    end

    [cugae.compute_gae] --> [PPO_Advantages]
    [_compute_gae_python] --> [PPO_Advantages]
```
Sources: [areno/api/advantages.py:15-32](), [areno/api/rewards.py:51-60]()

## Loss Masking Policy
The `LossMaskPolicy` defines which tokens contribute to the gradient during training [areno/api/agentic.py:15](). In agentic trajectories, this allows the trainer to mask out system prompts or tool outputs, focusing the loss strictly on model-generated assistant tokens [tests/test_losses_rewards_cpu.py:65-82]().

Sources: [areno/api/agentic.py:9-17](), [tests/test_losses_rewards_cpu.py:65-75]()

---

# Page: Engine: Distributed Execution and Worker Protocol

# Engine: Distributed Execution and Worker Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/api/backend/areno/backend.py](areno/api/backend/areno/backend.py)
- [areno/api/backend/base.py](areno/api/backend/base.py)
- [areno/engine/api.py](areno/engine/api.py)
- [areno/engine/parallel/__init__.py](areno/engine/parallel/__init__.py)
- [areno/engine/parallel/collectives.py](areno/engine/parallel/collectives.py)
- [areno/engine/protocol.py](areno/engine/protocol.py)
- [areno/engine/roles.py](areno/engine/roles.py)
- [areno/engine/runtime/common.py](areno/engine/runtime/common.py)
- [areno/engine/runtime/rollout.py](areno/engine/runtime/rollout.py)
- [areno/engine/worker.py](areno/engine/worker.py)
- [tests/test_protocol_cpu.py](tests/test_protocol_cpu.py)

</details>



The `ArenoEngine` serves as the central coordinator for distributed RL training and inference. It manages a cluster of worker processes, sharding data across data-parallel (DP) ranks and orchestrating tensor-parallel (TP) execution within those ranks. This document details the communication protocol, the lifecycle of execution sessions, and the mechanics of distributed sharding.

## Coordinator-Worker Architecture

AReno uses a single-coordinator, multi-worker model. The `ArenoEngine` runs in the main process (often the one driving the `Trainer` API), while each GPU rank is managed by a long-lived `ArenoWorker` process spawned via the `spawn` multiprocessing method [areno/engine/protocol.py:203-206]().

### TPCluster Protocol
The `TPCluster` class manages the lifecycle of these subprocesses. Communication occurs via `multiprocessing.Queue` objects using a typed `Command` and `WorkerResult` protocol [areno/engine/protocol.py:49-68]().

*   **Blocking Calls**: `cluster.call(op, payload)` broadcasts a command to all ranks and blocks until every rank reports success or any rank fails [areno/engine/api.py:125-127]().
*   **Async Calls**: `cluster.call_async(op, payload)` allows the coordinator to manage multiple in-flight requests (e.g., concurrent inference requests in `areno serve`) using request ID demultiplexing [areno/engine/api.py:128-130]().

### Distributed Entity Map
The following diagram bridges the high-level distributed concepts to the specific classes and files implementing them.

**Diagram: Distributed Execution Entity Map**
```mermaid
graph TD
    subgraph Coordinator_Process ["Coordinator Process (CPU)"]
        A["ArenoEngine"] -- "owns" --> B["TPCluster"]
        B -- "dispatches" --> C["Command (Op)"]
    end

    subgraph Worker_Process_Rank_N ["Worker Process (GPU Rank N)"]
        D["ArenoWorker"] -- "receives" --> C
        D -- "manages" --> E["InferenceManager"]
        D -- "manages" --> F["TrainingManager"]
        D -- "manages" --> G["RoleManager"]
        E -- "executes" --> H["Inference Loop"]
        F -- "executes" --> I["train_step"]
    end

    B -- "IPC (Queue)" --> D
    D -- "IPC (Queue)" --> B
```
Sources: [areno/engine/api.py:115-131](), [areno/engine/worker.py:38-85](), [areno/engine/protocol.py:188-213]()

## Worker Operations (Op)

The engine orchestrates workers by sending `Op` enums. Each `Op` triggers specific logic within the `ArenoWorker.handle` method [areno/engine/worker.py:90-114]().

| Op Command | Description |
| :--- | :--- |
| `TRAIN` | Executes a training step on a sharded data pack [areno/engine/protocol.py:34](). |
| `INFER_ROLLOUT` | Triggers prefill and paged-KV decoding for rollout generation [areno/engine/protocol.py:35](). |
| `ENSURE_ROLES` | Loads or offloads auxiliary models (Reference, Critic, Reward) [areno/engine/protocol.py:36](). |
| `ROLLOUT_SESSION_BEGIN` | Transitions worker state from training to inference (e.g., weight loading) [areno/engine/protocol.py:41](). |
| `ROLLOUT_SESSION_END` | Transitions worker state back to training, readying optimizers [areno/engine/protocol.py:43](). |
| `SAVE_CHECKPOINT` | Instructs workers to save sharded weights to disk [areno/engine/protocol.py:44](). |

Sources: [areno/engine/protocol.py:31-46](), [areno/engine/worker.py:90-114]()

## Data-Parallel Sharding and Merging

The `ArenoEngine` is responsible for splitting global batches into shards for each DP group and merging the results back into a unified format for the `Trainer`.

### Sharding Utilities
AReno uses strided sharding to ensure balanced workloads across DP ranks:
*   **List Splitting**: `split_list_by_dp` shards lists (like prompts) using `items[rank::dp_size]` [areno/engine/runtime/common.py:64-67]().
*   **Data Pack Sharding**: `split_data_pack_by_dp` recursively slices tensors and dictionaries within a training batch so each rank sees only its relevant rows [areno/engine/runtime/common.py:76-88]().

### Result Merging
Because TP ranks within a DP group produce identical outputs for rank-0 operations, the coordinator uses `dp_rank0_results` to pick exactly one result per DP group, avoiding duplicates [areno/engine/runtime/common.py:70-73]().

For training, `merge_train_stats` averages loss values and metrics across all DP ranks to provide a global view of the optimization step [areno/engine/runtime/common.py:112-118]().

Sources: [areno/engine/runtime/common.py:64-118](), [areno/engine/api.py:43-51]()

## Rollout Session Lifecycle

To minimize the overhead of switching between training and inference (which involves moving weights and reconfiguring CUDA graphs), AReno uses a "Session" lifecycle.

**Diagram: Rollout Session State Transitions**
```mermaid
sequenceDiagram
    participant T as Trainer API
    participant E as ArenoEngine
    participant W as ArenoWorker (Ranks)

    T->>E: begin_rollout_session()
    E->>W: Op.ROLLOUT_SESSION_BEGIN
    Note over W: Load Inference Weights<br/>Allocate KV Cache<br/>Capture CUDA Graphs
    
    loop For each rollout batch
        T->>E: rollout_batch(prompts)
        E->>W: Op.INFER_ROLLOUT (Sharded)
        W-->>E: WorkerResult (Logprobs + Tokens)
        E->>E: _merge_dp_rollouts_in_input_order()
        E-->>T: RolloutResult
    end

    T->>E: end_rollout_session()
    E->>W: Op.ROLLOUT_SESSION_END
    Note over W: Offload KV Cache<br/>Prepare Master Weights
```

### Implementation Details
1.  **Session Begin**: Triggered via `begin_rollout_session`. Workers prepare the `InferenceManager` and ensure the model is in evaluation mode [areno/engine/api.py:151-154]().
2.  **Execution**: During `INFER_ROLLOUT`, prompts are chunked by the coordinator to respect `max_prefill_tokens`. Workers use continuous batching to refill slots as sequences finish [areno/engine/worker.py:137-143]().
3.  **Session End**: Triggered via `end_rollout_session`. This is a synchronization point where inference-specific resources are released and training buffers are readied [areno/engine/api.py:166-169]().

Sources: [areno/engine/api.py:151-175](), [areno/engine/worker.py:96-101](), [areno/engine/runtime/rollout.py:44-46]()

## The Coordinator-Worker Boundary

The `ArenoBackend` acts as the glue between the high-level `Trainer` and the `ArenoEngine`. It handles the translation of sampling parameters and ensures that the algorithm-specific loss function is correctly dispatched inside the worker's training loop.

*   **Loss Dispatching**: The engine is algorithm-agnostic. The `ArenoBackend` wraps the user's loss function in an `_external_loss_dispatcher`. This dispatcher is passed to the engine, which then sends it to workers inside the training `data_pack` [areno/api/backend/areno/backend.py:98-109]().
*   **Device Management**: The engine derives the DP/TP layout based on the `world_size` and user-provided `tp_size`. It validates that `world_size == dp_size * tp_size` before spawning workers [areno/api/backend/areno/backend.py:145-152]().

Sources: [areno/api/backend/areno/backend.py:113-168](), [areno/engine/worker.py:86-88]()

---

# Page: Engine: Inference, Rollout, and CUDA Graphs

# Engine: Inference, Rollout, and CUDA Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/engine/data/__init__.py](areno/engine/data/__init__.py)
- [areno/engine/data/batch.py](areno/engine/data/batch.py)
- [areno/engine/data/rollout_state.py](areno/engine/data/rollout_state.py)
- [areno/engine/inference.py](areno/engine/inference.py)
- [areno/engine/runtime/decode_graph.py](areno/engine/runtime/decode_graph.py)
- [areno/engine/runtime/logprobs.py](areno/engine/runtime/logprobs.py)
- [tests/test_inference_scheduler_cpu.py](tests/test_inference_scheduler_cpu.py)

</details>



The **Inference Engine** is responsible for the high-performance execution of on-policy rollouts. It bridges the gap between high-level sampling requests and low-level GPU execution by managing a paged KV-cache, scheduling prefill and decode chunks, and utilizing CUDA Graphs to eliminate CPU launch overhead during the auto-regressive decode phase.

## Inference Scheduler and Rollout Lifecycle

The `InferenceManager` coordinates the lifecycle of a rollout batch. Unlike standard inference servers that prioritize throughput across many users, AReno's scheduler is optimized for generating large, coherent batches of trajectories for RL training while respecting strict memory and sequence budgets.

### The Rollout State Machine
The `InferenceBatchState` class tracks the progress of every sequence in a batch. It manages the transition from "pending" (waiting for prefill) to "active" (decoding tokens) to "finished" (hit EOS or length limit).

1.  **Admission**: Prompts are admitted based on `max_running_seqs` and available `num_cache_blocks` [areno/engine/data/rollout_state.py:91-117]().
2.  **Chunked Prefill**: Long prompts are processed in chunks of `max_prefill_tokens` to avoid OOM and keep the GPU active without blocking other sequences [areno/engine/data/rollout_state.py:121-125]().
3.  **Decode Loop**: Once a prompt's prefill is complete, it enters the decode phase. Each step generates one token per active sequence [areno/engine/inference.py:343-356]().
4.  **Completion**: Sequences are marked finished when they produce an EOS token or reach `max_new_tokens`. Their KV blocks are immediately returned to the free pool [areno/engine/data/rollout_state.py:228-245]().

### Data Flow: From State to Payload
The scheduler converts the internal `InferenceBatchState` into `PrefillPayload` or decode tensors that the model can consume.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `InferenceBatchState` | Tracks block mappings (`_seq_to_blocks`) and cursors. | [areno/engine/data/rollout_state.py:20-58]() |
| `PrefillPayload` | A varlen-packed bundle of tensors for the initial prompt pass. | [areno/engine/inference.py:66-80]() |
| `block_table` | Maps `(sequence_id, block_index)` to a physical KV-cache slot. | [areno/engine/data/rollout_state.py:109-111]() |
| `RolloutOutput` | The final result containing tokens, logprobs, and masks. | [areno/engine/data/batch.py:42-52]() |

Sources: `areno/engine/inference.py`, `areno/engine/data/rollout_state.py`, `areno/engine/data/batch.py`

## Paged KV-Cache and Block Management

AReno uses a paged memory management system for the Key-Value (KV) cache to minimize fragmentation. Memory is divided into fixed-size blocks (default 256 tokens).

*   **Dynamic Allocation**: Blocks are pulled from `_free_blocks` only when a sequence needs more space [areno/engine/data/rollout_state.py:151-160]().
*   **Scratch Block**: A dedicated `_scratch_block` is reserved for "padding" sequences in a CUDA Graph bucket. This ensures that the attention kernels never read/write to invalid memory when the actual batch size is smaller than the bucket size [areno/runtime/decode_graph.py:92-95]().
*   **Virtual Mapping**: The `block_table` provides the model's attention kernels with the physical location of each token's KV vectors [areno/engine/data/rollout_state.py:157-163]().

### Diagram: Rollout State to Code Entities
This diagram shows how the conceptual "Inference Loop" maps to specific code structures.

```mermaid
graph TD
    subgraph "Inference Loop (Logical)"
        A["Schedule Prefill"] --> B["Generate Token"]
        B --> C{"Finished?"}
        C -- "No" --> B
        C -- "Yes" --> D["Assemble Rollout"]
    end

    subgraph "Code Entities"
        E["InferenceBatchState.build_prefill_payload()"] -- "Produces" --> F["PrefillPayload"]
        G["InferenceManager._infer_decode_next_token_tensor()"] -- "Invokes" --> H["DecodeGraph.replay_tensors()"]
        I["InferenceBatchState.finish_seq()"] -- "Updates" --> J["InferenceBatchState.finish_reason"]
        K["areno.engine.runtime.rollout._build_rollout_from_rows"] -- "Creates" --> L["RolloutOutput"]
    end

    A -.-> E
    B -.-> G
    C -.-> I
    D -.-> K
```
Sources: `areno/engine/data/rollout_state.py`, `areno/engine/inference.py`, `areno/engine/runtime/decode_graph.py`

## CUDA Graph Capture and Replay

The decode phase of LLM inference is highly sensitive to CPU overhead because it launches many small kernels per token. AReno uses **CUDA Graphs** to record the entire model execution path once and replay it with a single CPU launch.

### Bucketing Strategy
Since CUDA Graphs require fixed tensor shapes and addresses, AReno uses "buckets" for batch sizes (e.g., buckets of 1, 2, 4, 8, 16...). 
*   **Selection**: The scheduler picks the smallest bucket that fits the current `active_count` [areno/engine/runtime/decode_graph.py:19-25]().
*   **Padding**: If the active sequences don't fill a bucket, the remaining slots are pointed to the `scratch_block` [areno/engine/runtime/decode_graph.py:92-95]().

### Capture Lifecycle
1.  **Warmup**: The model is run in eager mode to initialize allocators and stabilize memory [areno/engine/runtime/decode_graph.py:106-125]().
2.  **Synchronization**: Ranks are synchronized via NCCL barriers to ensure a clean state before recording [areno/engine/runtime/decode_graph.py:28-46]().
3.  **Capture**: The `torch.cuda.graph` context records the operations into a `CUDAGraph` object [areno/engine/runtime/decode_graph.py:128-137]().
4.  **Replay**: At each decode step, `replay_tensors()` copies the current token IDs and block tables into the graph's static input buffers and triggers the replay [areno/engine/runtime/decode_graph.py:140-165]().

Sources: `areno/engine/runtime/decode_graph.py`, `areno/engine/inference.py`

## Logprob Computation

For RL algorithms (like PPO or GRPO), the engine must compute the log-probabilities of the generated tokens. AReno implements a **Vocab-Parallel Logprob** kernel to avoid gathering the full vocabulary across Tensor Parallel (TP) ranks.

### Vocab-Parallel Selected Logprobs
Instead of an `all_gather` on the full logits (which is $O(\text{Batch} \times \text{Seq} \times \text{Vocab})$), AReno reduces only three scalars per token position:
1.  **Global Max**: For numerical stability during Softmax [areno/engine/runtime/logprobs.py:136-139]().
2.  **Global Exp-Sum**: The denominator of the Softmax [areno/engine/runtime/logprobs.py:141-144]().
3.  **Target Logit**: The logit value of the specific token sampled [areno/engine/runtime/logprobs.py:150-154]().

This reduces communication overhead to $O(\text{Batch} \times \text{Seq})$, significantly speeding up rollout generation when using large TP degrees [areno/engine/runtime/logprobs.py:7-12]().

### Diagram: Logprob Data Flow
```mermaid
graph TD
    subgraph "TP Rank N"
        L1["logits_shard"]
        T1["target_tokens"]
        M1["local_max"]
        S1["local_exp_sum"]
    end

    subgraph "Collectives"
        RM["dist.all_reduce(MAX)"]
        RS["dist.all_reduce(SUM)"]
    end

    L1 --> M1
    M1 --> RM
    RM -- "global_max" --> E["exp(logits - global_max)"]
    E --> S1
    S1 --> RS
    RS -- "global_sum" --> OUT["target - log(global_sum)"]
```
Sources: `areno/engine/runtime/logprobs.py`

## Implementation Reference

### Key Functions
*   `InferenceManager._init_infer_cache`: Prepares the KV-cache and initializes the `DecodeGraph` objects [areno/engine/inference.py:131-187]().
*   `InferenceManager._generate_rollout_tokens_no_sync`: The main loop that alternates between prefill chunks and decode steps [areno/engine/inference.py:302-384]().
*   `InferenceBatchState.build_prefill_payload`: Logic for admitting prompts and assigning paged blocks [areno/engine/data/rollout_state.py:91-167]().
*   `vocab_parallel_selected_logprobs`: Distributed computation of logprobs for sampled tokens [areno/engine/runtime/logprobs.py:80-96]().

### Memory Management
The engine demands a 20% memory headroom before attempting CUDA Graph capture to prevent OOM during the recording process [areno/engine/runtime/decode_graph.py:48-61](). If any rank in the TP group lacks memory, all ranks skip capture and fall back to eager execution for that bucket.

Sources: `areno/engine/inference.py`, `areno/engine/runtime/decode_graph.py`, `areno/engine/data/rollout_state.py`, `areno/engine/runtime/logprobs.py`

---

# Page: Engine: Training Step, Optimizer, and Checkpointing

# Engine: Training Step, Optimizer, and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/engine/checkpoints/common.py](areno/engine/checkpoints/common.py)
- [areno/engine/checkpoints/io.py](areno/engine/checkpoints/io.py)
- [areno/engine/optim/__init__.py](areno/engine/optim/__init__.py)
- [areno/engine/optim/adamw_8bit.py](areno/engine/optim/adamw_8bit.py)
- [areno/engine/optim/adamw_fp32_master.py](areno/engine/optim/adamw_fp32_master.py)
- [areno/engine/runtime/train_step.py](areno/engine/runtime/train_step.py)
- [areno/engine/training.py](areno/engine/training.py)

</details>



This page details how the AReno engine executes the training loop, manages distributed optimizer states, and handles high-performance checkpoint I/O. The training subsystem is designed for high throughput on single-node or multi-node clusters using a combination of Data Parallel (DP) sharding and Tensor Parallel (TP) execution.

## The Training Runtime (`train_step`)

The `TrainingManager` orchestrates the forward and backward passes for a single optimizer step [areno/engine/training.py:25-31](). It manages gradient accumulation by iterating through microbatches (data packs) and scaling the loss before the backward pass [areno/engine/training.py:43-53]().

### Packed Training Data
To maximize GPU efficiency, AReno uses a "packed" varlen layout for training. This layout removes padding tokens from the computation graph while maintaining the correct sequence boundaries for the attention kernels [areno/engine/runtime/train_step.py:89-94]().
*   **Token-axis**: `input_ids` and `position_ids` are flattened into a single vector. `cu_seqlens` (cumulative sequence lengths) tracks where each sequence starts and ends [areno/engine/runtime/train_step.py:105-112]().
*   **Action-axis**: Signals like `advantages`, `logprobs`, and `loss_mask` are flattened to match the prediction sites (logits at $t$ predicting token at $t+1$) [areno/engine/runtime/train_step.py:114-124]().

### Gradient Synchronization
After the backward pass, gradients are synchronized across parallel groups:
1.  **Data Parallel (DP)**: Gradients are averaged across DP replicas using `dist.all_reduce` with a `SUM` op followed by division by `dp_size` [areno/engine/training.py:145-157]().
2.  **Tensor Parallel (TP)**: For parameters that are replicated across TP ranks (e.g., LayerNorm weights), gradients are summed across the TP group [areno/engine/training.py:159-171]().

**Sources:** [areno/engine/training.py:25-171](), [areno/engine/runtime/train_step.py:1-124]()

## Optimizers with DP-Sharded Buckets

AReno implements memory-efficient AdamW optimizers that shard the optimizer state (master weights and moments) across the Data Parallel dimension.

### AdamWFP32Master
This optimizer maintains BF16 model weights on all ranks but performs updates in FP32 [areno/engine/optim/adamw_fp32_master.py:54-61]().
*   **Bucketing**: Parameters are grouped into flat buckets (default 16M elements) to reduce fragmentation and improve collective efficiency [areno/engine/optim/adamw_fp32_master.py:18-20]().
*   **Sharding**: Each DP rank owns exactly $1/DP\_Size$ of each bucket's FP32 master weights and Adam moments (`exp_avg`, `exp_avg_sq`) [areno/engine/optim/adamw_fp32_master.py:41-52]().
*   **Step Logic**: After the Adam update on the shard, a `dist.all_gather` (or similar logic) ensures the updated BF16 weights are broadcast back to all DP replicas [areno/engine/optim/adamw_fp32_master.py:1-7]().

### AdamW8bit
A variant that uses `uint8` quantized Adam moments to further reduce memory overhead [areno/engine/optim/adamw_8bit.py:31-37](). It follows the same DP-sharding contract as the FP32 version but re-quantizes moments after every update [areno/engine/optim/adamw_8bit.py:63-77]().

### Optimizer Data Flow
The following diagram illustrates how a parameter is sharded and updated within the optimizer.

**Optimizer Sharding and Update Flow**
```mermaid
graph TD
    subgraph "Model Space (BF16)"
        P["Parameter (All Ranks)"]
        G["Gradients (DP-Synced)"]
    end

    subgraph "Optimizer Bucket (DP-Sharded)"
        S["Shard Start Index"]
        MW["FP32 Master Shard (Rank-Local)"]
        M1["8-bit/FP32 Moment 1"]
        M2["8-bit/FP32 Moment 2"]
    end

    G -->|"_param_grad"| MW
    MW -->|"Adam Update"| MW
    M1 -->|"Update"| M1
    M2 -->|"Update"| M2
    MW -->|"Cast & All-Gather"| P
```
**Sources:** [areno/engine/optim/adamw_fp32_master.py:1-105](), [areno/engine/optim/adamw_8bit.py:1-77]()

## Activation Checkpointing and Gradient Clipping

### Activation Checkpointing
To save memory during training, AReno supports activation checkpointing. When enabled via `runtime.activation_checkpointing`, intermediate activations are discarded during the forward pass and recomputed during the backward pass [areno/engine/training.py:73-76](). This is controlled via the `TrainMeta` object passed to the model layers [areno/engine/runtime/train_step.py:72-86]().

### Gradient Clipping
AReno performs TP-aware gradient clipping. The `_grad_norm` function calculates the global norm by combining local contributions across the TP group, ensuring that replicated parameters are only counted once [areno/engine/runtime/train_step.py:9-12](). Clipping is then applied before the optimizer step [areno/engine/training.py:100-101]().

**Sources:** [areno/engine/training.py:73-101](), [areno/engine/runtime/train_step.py:9-86]()

## Checkpointing and Safetensors I/O

AReno uses a structured checkpointing system designed to be compatible with HuggingFace `safetensors` while supporting Tensor Parallel sharding.

### Checkpoint Specs
Model layouts are defined using `CheckpointSpec`, which maps internal model attributes to HF checkpoint keys [areno/engine/checkpoints/common.py:201-207]().
*   **ReplicatedTensorSpec**: Full tensors copied to every rank [areno/engine/checkpoints/common.py:63-69]().
*   **ParallelTensorSpec**: Tensors sharded along a specific dimension (e.g., RowParallel or ColumnParallel) [areno/engine/checkpoints/common.py:79-85]().
*   **MergedColumnSpec**: Multiple HF keys (like Q, K, V) fused into a single local module weight [areno/engine/checkpoints/common.py:88-93]().

### Distributed I/O (`CheckpointTensorStore`)
The `CheckpointTensorStore` acts as a staging area for writing. It handles lazy materialization: TP all-gathers and Device-to-Host (D2H) copies are delayed until the specific rank that "owns" a shard needs to write it to disk [areno/engine/checkpoints/io.py:156-163]().

**Checkpoint Save/Load Architecture**
```mermaid
graph LR
    subgraph "Code Entities"
        CS["CheckpointSpec"]
        LS["LayerSpec"]
        CTS["CheckpointTensorStore"]
        SI["SafetensorsIndex"]
    end

    subgraph "I/O Operations"
        WRITE["write_hf_safetensors_checkpoint"]
        GATHER["_TensorParallelGatherTask"]
        READ["safe_open"]
    end

    CS --> LS
    LS --> WRITE
    WRITE --> CTS
    CTS --> GATHER
    GATHER -->|"Rank 0"| WRITE
    READ --> SI
    SI -->|"Load Ops"| LS
```

**Sources:** [areno/engine/checkpoints/common.py:48-207](), [areno/engine/checkpoints/io.py:1-173]()

---

# Page: Model Layers and Adapters

# Model Layers and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/engine/modeling.py](areno/engine/modeling.py)
- [areno/models/__init__.py](areno/models/__init__.py)
- [areno/models/_shared/__init__.py](areno/models/_shared/__init__.py)

</details>



AReno implements a high-performance transformer architecture designed for single-node efficiency and agentic rollout. Instead of relying on generic model loaders, AReno uses a **Model Adapter** system that maps HuggingFace configurations to optimized, AReno-native implementations built from a library of reusable, tensor-parallel (TP) aware layers.

### Architectural Overview

The modeling subsystem is divided into two primary concerns:
1.  **Layer Library**: A collection of `nn.Module` building blocks (e.g., Attention, MLP, RMSNorm) that are optimized for sharded execution across multiple GPUs within a single node.
2.  **Adapter Registry**: A pluggable system that identifies the model architecture from a HuggingFace `config.json` and assembles the corresponding AReno-native model using the layer library.

The engine utilizes `build_model_on_device` to instantiate these models directly on the target device and in the target precision (e.g., BF16/FP16), often bypassing standard initialization overhead via the `skip_torch_init` context manager [[areno/engine/modeling.py:23-33]](), [[areno/engine/modeling.py:35-58]]().

### Layer and Adapter Relationship

The following diagram illustrates how the `ArenoEngine` bridges the gap between high-level HuggingFace configurations and the low-level sharded layers defined in the library.

**Model Construction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        HF_CFG["HF config.json"]
    end

    subgraph "Code Entity Space (Adapter Registry)"
        REGISTRY["areno.models.registry.register_adapter"]
        ADAPTER["ModelAdapter subclass (e.g., LlamaAdapter)"]
        MATCH["ModelAdapter.match_hf_config()"]
    end

    subgraph "Code Entity Space (Layer Library)"
        LIB_ATTN["CausalSelfAttention"]
        LIB_MLP["MLP"]
        LIB_TP["QKVParallelLinear / RowParallelLinear"]
    end

    HF_CFG --> MATCH
    MATCH --> REGISTRY
    REGISTRY --> ADAPTER
    ADAPTER -- "build()" --> LIB_ATTN
    ADAPTER -- "build()" --> LIB_MLP
    LIB_ATTN --> LIB_TP
```
**Sources:** [[areno/models/registry.py:11-30]](), [[areno/models/base.py:5-6]](), [[areno/engine/modeling.py:23-30]]()

---

### Engine Layer Library

The Engine Layer Library provides the fundamental primitives for transformer models. These layers are designed to be "TP-aware," meaning they handle the necessary communication (like `all_reduce` for row-parallel linear layers) internally to support Tensor Parallelism.

Key components include:
*   **Attention Mechanisms**: `CausalSelfAttention` with support for sharded QKV projections and multiple backends (Flash Attention for training/inference and a native fallback).
*   **Linear Layers**: `QKVParallelLinear` for column-parallel sharding of attention heads and `RowParallelLinear` for MLP output projections.
*   **Normalization and Embeddings**: Optimized `RMSNorm`, `RotaryEmbedding` (RoPE), and vocabulary embedding layers.

For a detailed reference of these modules and their parameters, see **[Engine Layer Library (#3.1)](#)**.

---

### Supported Model Families and Adapter Registry

AReno does not use a "one-size-fits-all" model class. Instead, it uses a registry of `ModelAdapter` implementations. When a model path is provided to the engine, the registry iterates through registered adapters to find one that can handle the specific architecture.

**Registry Lookup Logic**
```mermaid
graph LR
    subgraph "Inference/Training Initialization"
        START["Engine Start"]
        BUILD["build_model()"]
    end

    subgraph "Registry Logic"
        REG["Adapter Registry"]
        L_ADAPT["LlamaAdapter"]
        Q_ADAPT["Qwen3Adapter"]
        G_ADAPT["Gemma4Adapter"]
    end

    START --> BUILD
    BUILD -- "Check config.json" --> REG
    REG -- "match_hf_config()" --> L_ADAPT
    REG -- "match_hf_config()" --> Q_ADAPT
    REG -- "match_hf_config()" --> G_ADAPT
```
**Sources:** [[areno/models/__init__.py:8-29]](), [[areno/models/registry.py:11-30]]()

#### Currently Supported Families
The registry includes adapters for several popular model families, ensuring that weights can be loaded directly from HuggingFace safetensors:
*   **Llama**: Standard Llama 2/3 architectures [[areno/models/__init__.py:13]]().
*   **Qwen**: Support for Qwen3, Qwen3.5, and their MoE (Mixture-of-Experts) variants [[areno/models/__init__.py:15-16]]().
*   **Gemma**: Support for Gemma4 [[areno/models/__init__.py:12]]().
*   **Specialized Models**: MiniCPMV4.6 and Bailing (MoE Linear V2) [[areno/models/__init__.py:11-14]]().

For details on how to implement a new adapter or the specifics of weight mapping, see **[Supported Model Families and Adapter Registry (#3.2)](#)**.

---

### Shared Utilities

The modeling system also includes a set of shared helpers in `areno.models._shared` that provide common functionality across different architectures, such as weight loading logic, specific activation functions, or tensor manipulation utilities [[areno/models/_shared/__init__.py:1]](). Additionally, `areno.engine.modeling` provides the `unwrap_model` function to handle `torch.compile` indirections during checkpointing [[areno/engine/modeling.py:66-72]]().

**Sources:**
- `areno/engine/modeling.py` [[23-33, 35-58, 66-72]]()
- `areno/models/__init__.py` [[8-31]]()
- `areno/models/_shared/__init__.py` [[1]]()

---

# Page: Engine Layer Library

# Engine Layer Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/accel/__init__.py](areno/accel/__init__.py)
- [areno/accel/ops.py](areno/accel/ops.py)
- [areno/api/data_utils.py](areno/api/data_utils.py)
- [areno/engine/config.py](areno/engine/config.py)
- [areno/engine/layers/attention.py](areno/engine/layers/attention.py)
- [areno/engine/layers/attention_backend/common.py](areno/engine/layers/attention_backend/common.py)
- [areno/engine/layers/attention_backend/infer.py](areno/engine/layers/attention_backend/infer.py)
- [areno/engine/layers/attention_backend/train.py](areno/engine/layers/attention_backend/train.py)
- [areno/engine/layers/linear.py](areno/engine/layers/linear.py)
- [areno/engine/layers/mlp.py](areno/engine/layers/mlp.py)
- [areno/engine/layers/norm.py](areno/engine/layers/norm.py)
- [areno/engine/layers/rotary.py](areno/engine/layers/rotary.py)
- [areno/engine/layers/vocab.py](areno/engine/layers/vocab.py)

</details>



The Engine Layer Library provides a suite of reusable `nn.Module` building blocks designed for high-performance, tensor-parallel (TP) transformer models. These layers integrate custom CUDA kernels from `areno_accel` with standard PyTorch operations, supporting both training and inference (including paged KV-cache management) through a unified interface.

### Architecture Overview

The library is organized into specialized modules for attention, linear projections, normalization, and embeddings. A key design principle is the separation of "Train" and "Infer" execution paths within layers, typically dispatched based on the presence of `TrainMeta` or `InferMeta` [areno/engine/layers/attention.py:72-102]().

#### Data Flow: Natural Language to Code Entities

The following diagram illustrates how high-level transformer concepts map to specific classes and functions within the engine library.

**Entity Mapping: Model Components**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Attention Mechanism"]
        B["Feed Forward Network (MLP)"]
        C["Layer Normalization"]
        D["Positional Encoding"]
    end

    subgraph "Code Entity Space"
        A --> CS["CausalSelfAttention [areno/engine/layers/attention.py]"]
        B --> GM["GatedMLP [areno/engine/layers/mlp.py]"]
        C --> RN["RMSNorm [areno/engine/layers/norm.py]"]
        D --> RE["RotaryEmbedding [areno/engine/layers/rotary.py]"]
        
        CS --> QKV["QKVParallelLinear [areno/engine/layers/linear.py]"]
        CS --> RP["RowParallelLinear [areno/engine/layers/linear.py]"]
        GM --> MC["MergedColumnParallelLinear [areno/engine/layers/linear.py]"]
    end
```
**Sources:** [areno/engine/layers/attention.py:24-33](), [areno/engine/layers/mlp.py:18-24](), [areno/engine/layers/norm.py:20-28](), [areno/engine/layers/rotary.py:25-32]()

---

### Attention System

The `CausalSelfAttention` module is the primary engine for sequence modeling. it supports Grouped-Query Attention (GQA) and integrates tensor-parallelism by sharding heads across the TP group [areno/engine/layers/attention.py:25-33]().

#### Implementation Details
*   **TP-Sharding:** Each rank owns `num_heads // world_size` query heads and a proportional fraction of KV heads [areno/engine/layers/attention.py:45-57]().
*   **Fused Projections:** Uses `QKVParallelLinear` to produce Q, K, and V in a single matmul, which is then split locally [areno/engine/layers/attention.py:48-86]().
*   **Backends:** Dispatches to `FlashAttnTrainAttentionBackend` for training [areno/engine/layers/attention_backend/train.py:58-59]() or `FlashAttnInferBackend` for inference [areno/engine/layers/attention_backend/infer.py:36-37]().

#### Attention Backend Comparison

| Feature | Flash (Default) | Native (Compatibility) |
| :--- | :--- | :--- |
| **Backend Name** | `flash` | `native` |
| **Implementation** | `flash_attn` kernels | PyTorch SDPA Math / Custom |
| **Training** | Varlen packed or Padded | SDPA Math (Slow backward) |
| **Inference** | Paged KV-Cache + Varlen | Manual scatter/gather |
| **Constraint** | Head Dim $\le 256$ | None |

**Sources:** [areno/engine/layers/attention_backend/common.py:18-128](), [areno/engine/layers/attention_backend/train.py:1-17](), [areno/engine/layers/attention_backend/infer.py:1-18]()

---

### Tensor-Parallel Linear Layers

Linear layers utilize `areno_linear` from the acceleration shim to perform sharded matrix multiplications [areno/engine/layers/linear.py:3-10]().

*   **`ColumnParallelLinear`**: Splits `out_features` across ranks. Input is replicated via `copy_to_tensor_parallel_region` or gathered from sequence-parallel regions [areno/engine/layers/linear.py:69-108]().
*   **`MergedColumnParallelLinear`**: Fuses multiple column projections (e.g., Gate and Up weights in SwiGLU) into one matmul to maximize GPU throughput [areno/engine/layers/linear.py:116-124]().
*   **`RowParallelLinear`**: Splits `in_features`. Each rank computes a partial sum, followed by an `all_reduce` or `reduce_scatter` to finalize the output [areno/engine/layers/linear.py:7-10]().

**Sources:** [areno/engine/layers/linear.py:69-163](), [areno/engine/parallel/collectives.py:20-27]()

---

### MLP and Normalization

#### Gated MLP
The `GatedMLP` implements the SwiGLU activation pattern: $down(SiLU(gate) \times up)$. It uses a `MergedColumnParallelLinear` for the gate/up projections and dispatches to the `areno_silu_and_mul` fused kernel [areno/engine/layers/mlp.py:18-45]().

#### Normalization
*   **`RMSNorm`**: Standard root-mean-square normalization using the `areno_rmsnorm` fused kernel. Weights are stored in `fp32` for precision [areno/engine/layers/norm.py:20-57]().
*   **`GroupRMSNormSigmoidGate`**: A specialized variant for linear-attention architectures. It normalizes independent groups of channels and applies a sigmoid gate via a Triton kernel [areno/engine/layers/norm.py:60-104]().

**Sources:** [areno/engine/layers/mlp.py:1-53](), [areno/engine/layers/norm.py:1-105]()

---

### Positional Embeddings (RoPE)

The library provides three implementations of Rotary Positional Embeddings (RoPE), all of which precompute `cos` and `sin` tables to minimize runtime overhead [areno/engine/layers/rotary.py:1-9]().

1.  **`RotaryEmbedding`**: Standard implementation rotating every channel pair [areno/engine/layers/rotary.py:25-44]().
2.  **`PartialRotaryEmbedding`**: Rotates only a fraction of the head dimension (specified by `partial_rotary_factor`), supporting both NeoX and GPT-J styles [areno/engine/layers/rotary.py:55-87]().
3.  **`Gemma4RotaryEmbedding`**: A specialized variant that pads the rotation table with zero frequencies, effectively treating non-rotated channels as identity rotations [areno/engine/layers/rotary.py:90-121]().

**Sources:** [areno/engine/layers/rotary.py:1-139]()

---

### Acceleration Shim (areno_accel)

The layers interact with the hardware through the `areno.accel` module, which re-exports fused kernels from the C++/CUDA extension.

**Kernel Dispatch Mapping**
```mermaid
graph LR
    subgraph "Engine Layer"
        MLP["GatedMLP"]
        NORM["RMSNorm"]
        ATTN["CausalSelfAttention"]
    end

    subgraph "Accel Shim [areno/accel/ops.py]"
        FS["areno_silu_and_mul"]
        RNK["areno_rmsnorm"]
        PCA["areno_paged_causal_attention_decode"]
        VCA["areno_varlen_causal_attention"]
    end

    subgraph "CUDA Extension"
        CU["_areno_accel.so"]
    end

    MLP --> FS
    NORM --> RNK
    ATTN --> PCA
    ATTN --> VCA
    FS --> CU
    RNK --> CU
    PCA --> CU
    VCA --> CU
```
**Sources:** [areno/accel/__init__.py:1-61](), [areno/accel/ops.py:1-90](), [areno/engine/layers/mlp.py:49-52](), [areno/engine/layers/norm.py:54-57]()

---

# Page: Supported Model Families and Adapter Registry

# Supported Model Families and Adapter Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/models/bailing/model.py](areno/models/bailing/model.py)
- [areno/models/gemma4/model.py](areno/models/gemma4/model.py)
- [areno/models/minicpmv46/model.py](areno/models/minicpmv46/model.py)
- [areno/models/qwen3_5/model.py](areno/models/qwen3_5/model.py)
- [skills/areno-model-adaptation/scripts/compare_ckpt_diff.py](skills/areno-model-adaptation/scripts/compare_ckpt_diff.py)

</details>



AReno utilizes a registry-based adapter system to bridge diverse HuggingFace transformer architectures into its high-performance execution engine. This system allows the engine to remain agnostic of specific model quirks—such as alternating layer types, complex MoE routing logic, or proprietary activation functions—while providing a unified interface for training and inference.

## The ModelAdapter Interface

Every supported model family must implement the `ModelAdapter` protocol. This class acts as a factory and manager for the model's lifecycle, from configuration parsing to weight serialization.

### Key Lifecycle Methods

| Method | Role |
| :--- | :--- |
| `match_hf_config` | Determines if this adapter handles a given HF `config.json`. |
| `config_from_hf` | Translates HF config fields into a standardized `ModelConfig`. |
| `build` | Instantiates the `nn.Module` using AReno's layer library. |
| `load_weights` | Maps and loads sharded safetensors into the model's parameters. |
| `save_weights` | Serializes the model back to HF-compatible format. |

Sources: [areno/models/base.py:89-90]()

### Adapter Registration and Lookup Flow

The `ModelRegistry` maintains a mapping of available adapters. When a model is loaded via `areno train` or `areno serve`, the engine iterates through registered adapters to find a match.

**Model Selection Sequence**

```mermaid
sequenceDiagram
    participant CLI as CLI/Engine
    participant Reg as ModelRegistry
    participant Adap as ModelAdapter (e.g. LlamaAdapter)
    participant HF as HF Config (JSON)

    CLI->>Reg: get_adapter(model_path)
    Reg->>HF: Load config.json
    loop For each registered adapter
        Reg->>Adap: match_hf_config(config_data)
        Note over Adap: Checks "model_type" or "architectures"
        Adap-->>Reg: True/False
    end
    Reg-->>CLI: Return matched Adapter class
    CLI->>Adap: build(config)
```
Sources: [areno/models/base.py:89-90](), [areno/engine/config.py:43-66]()

---

## Supported Model Families

AReno includes optimized implementations for several prominent model families, focusing on those used in reasoning and agentic tasks.

### 1. Llama & Qwen (Standard Causal LM)
Standard architectures using SwiGLU MLPs and Rotary Embeddings. These serve as the baseline for the `areno.engine.layers` library.

### 2. Qwen3 & Qwen3.5
These models introduce a hybrid stack where most layers use **Gated Delta-Net** (linear attention) while every Nth layer uses standard softmax attention. 
- **Qwen3.5 Peculiarity**: Uses an optional Q-output gate where the query projection is split into `(q, gate)` pairs [areno/models/qwen3_5/model.py:101-112]().
- **Replicated KV**: Supports TP configurations where `num_kv_heads` is smaller than the TP world size by replicating KV groups [areno/models/qwen3_5/model.py:67-87]().

### 3. Gemma4
A complex architecture requiring several custom adaptations:
- **Sandwich RMSNorm**: Four norms per layer (pre/post for both Attn and MLP). Weights are stored as `(scale - 1)` on disk [areno/models/gemma4/model.py:11-17]().
- **KV-Shared Tail Layers**: The final layers reuse K/V projections from earlier layers [areno/models/gemma4/model.py:11-13]().
- **PLE (Per-Layer Input Embeddings)**: Adds a side-channel projection to each decoder layer [areno/models/gemma4/model.py:18-20]().

### 4. MiniCPM-V-4.6
Targets the language backbone of the MiniCPM multimodal family.
- **Gated Delta-Net**: Uses depthwise causal Conv1d (kernel size 4) as a short-term mixer [areno/models/minicpmv46/model.py:21-25]().
- **Fused Projections**: Fuses Q, Output-Gate, K, and V into a single `MergedColumnParallelLinear` [areno/models/minicpmv46/model.py:17-21]().

### 5. Bailing (MoE & Linear Attention)
A highly specialized architecture for large-scale MoE.
- **Alternating Attention**: Alternates between `BailingSoftmaxAttention` and `BailingLinearAttention` (lightning-attention) [areno/models/bailing/model.py:6-12]().
- **Biased Grouped Top-K**: Uses a `BailingGate` with sigmoid scoring and per-expert biases updated online to balance load [areno/models/bailing/model.py:16-21]().
- **Fused MoE Inference**: In inference mode, expert weights are stacked into contiguous buffers to use the `areno_fused_experts` kernel [areno/models/bailing/model.py:30-33]().

---

## Weight Loading and Checkpoint Compatibility

AReno adapters are responsible for mapping HuggingFace parameter names to AReno's internal sharded structure. This is handled via a `CHECKPOINT_SPEC` or `checkpoint_spec` function within each model directory.

### Mapping and Sharding Logic

```mermaid
graph TD
    subgraph "HuggingFace Space"
        HFW["model.safetensors"]
        HFP["model.layers.0.self_attn.q_proj.weight"]
    end

    subgraph "AReno Adapter (Code Entity)"
        MAP["load_weights()"]
        SPEC["CHECKPOINT_SPEC"]
        SHARD["_shard_range()"]
    end

    subgraph "AReno Engine Space"
        AW["Engine Parameter (Sharded)"]
        AL["layer.0.attn.qkv_proj.weight"]
    end

    HFW --> MAP
    HFP --> MAP
    MAP --> SPEC
    SPEC --> SHARD
    SHARD --> AL
    AL --> AW
```
Sources: [areno/models/bailing/model.py:65-88](), [areno/models/gemma4/model.py:42-61](), [areno/engine/layers/linear.py:72-74]()

### Diagnostic Tools: `compare_ckpt_diff.py`
To verify that an adapter correctly loads and saves weights without numerical drift, AReno provides a utility to compare two safetensors directories. It calculates:
- **Missing/Extra Keys**: Identifies tensors that failed to map.
- **Shape Mismatches**: Flags incorrect sharding logic.
- **Numeric Diff**: Computes `rel_l2` and `max_abs` differences to detect precision loss or logic errors [skills/areno-model-adaptation/scripts/compare_ckpt_diff.py:15-79]().

Sources: [skills/areno-model-adaptation/scripts/compare_ckpt_diff.py:1-174]()

---

## Adding a New Model Architecture

To add support for a new model family, follow these steps:

1.  **Define the Adapter**: Create a new directory in `areno/models/` and implement the `ModelAdapter` class.
2.  **Map Configuration**: Implement `config_from_hf` to translate the architecture's specific parameters (e.g., `sliding_window`, `intermediate_size`) into `ModelConfig`.
3.  **Implement Layers**: Use the `areno.engine.layers` library. If the model uses a unique activation or norm, add it to `areno/engine/layers/` or implement it within the model file using `areno_accel` kernels.
4.  **Define Checkpoint Spec**: Create a mapping between HF keys and your model's attribute paths. Use `ColumnParallelLinear` for weights that shard the output dimension and `RowParallelLinear` for those that shard the input dimension.
5.  **Register**: Add the adapter to the registry (usually in `areno/models/__init__.py`).

Sources: [areno/models/base.py:89-90](), [areno/engine/layers/linear.py:43-52](), [areno/engine/config.py:43-66]()

---

# Page: CUDA Acceleration Layer (areno_accel)

# CUDA Acceleration Layer (areno_accel)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/accel/__init__.py](areno/accel/__init__.py)
- [areno/accel/_extension.py](areno/accel/_extension.py)
- [areno/accel/attention.py](areno/accel/attention.py)
- [areno/accel/csrc/attention.cu](areno/accel/csrc/attention.cu)
- [areno/accel/csrc/extension.cpp](areno/accel/csrc/extension.cpp)
- [areno/accel/ops.py](areno/accel/ops.py)
- [areno/api/data_utils.py](areno/api/data_utils.py)
- [areno/engine/config.py](areno/engine/config.py)
- [areno/engine/layers/attention.py](areno/engine/layers/attention.py)
- [tests/test_setup_guardrails_cpu.py](tests/test_setup_guardrails_cpu.py)

</details>



The `areno_accel` layer is a high-performance CUDA extension that provides the computational backbone for AReno. It implements fused kernels designed to minimize memory bandwidth bottlenecks and maximize throughput during both the rollout (inference) and training phases.

The extension is implemented as a hybrid C++/CUDA and Triton library. It is required for both `areno train` and `areno serve` operations [areno/accel/_extension.py:34-37]().

## Purpose and Runtime Loading

The primary purpose of `areno_accel` is to provide optimized implementations of operations that are either too slow in pure PyTorch or require specific memory access patterns (like paged attention or fused MoE routing).

### Lazy Loading Mechanism
To support environments where only Python shims are needed (e.g., for type checking or CPU-based unit testing), the extension is loaded lazily [areno/accel/_extension.py:1-9]().
*   **Initialization**: The module `areno.accel._areno_accel` is imported only upon the first call to `extension()` [areno/accel/_extension.py:21-26]().
*   **Error Handling**: If the compiled binary is missing, the system raises a `RuntimeError` with actionable steps, such as reinstalling with `ARENO_BUILD_EXT=1` [areno/accel/_extension.py:34-40]().

### Hardware Requirements
The extension requires a CUDA-enabled environment. The build process validates the presence of `nvcc` and a compatible PyTorch version [tests/test_setup_guardrails_cpu.py:33-42](). Certain high-performance features, like `flash-attn`, automatically fall back to "native" CUDA implementations if the hardware's CUDA capability is below 8.0 (Ampere) [areno/engine/config.py:19-20, 56-79]().

## System Architecture: Python to CUDA Mapping

The following diagram illustrates how high-level Python calls in the Engine layer map to the underlying C++ and CUDA implementations within `areno_accel`.

**CUDA Extension Dispatch Flow**
```mermaid
graph TD
    subgraph "Python Space (areno.accel)"
        A["areno_causal_attention"] -- "calls" --> B["_ArenoCausalAttention (Function)"]
        C["areno_silu_and_mul"] -- "direct dispatch" --> D["extension()"]
        E["areno_fused_experts"] -- "Triton" --> F["fused_moe.py"]
    end

    subgraph "C++ Boundary (extension.cpp)"
        D -- "pybind11" --> G["areno_silu_and_mul_cuda"]
        B -- "pybind11" --> H["areno_causal_attention_forward_cuda"]
    end

    subgraph "CUDA Kernels (csrc/*.cu)"
        G -- "executes" --> I["silu_kernel"]
        H -- "executes" --> J["causal_attention_forward_kernel"]
    end

    style I stroke-dasharray: 5 5
    style J stroke-dasharray: 5 5
```
Sources: [areno/accel/attention.py:81-102](), [areno/accel/csrc/extension.cpp:167-175](), [areno/accel/csrc/attention.cu:41-143]()

## Core Kernel Categories

The `areno_accel` extension exposes a wide array of kernels through its public API [areno/accel/__init__.py:37-61]().

### 1. Fused Compute Kernels
These kernels combine multiple operations into a single GPU pass to reduce "kernel launch" overhead and intermediate memory allocations.
*   **Activations**: Fused SiLU, GELU (tanh), and Sigmoid with multiplication (e.g., `areno_silu_and_mul`) [areno/accel/csrc/extension.cpp:3-12]().
*   **Normalization**: RMSNorm with optional scaling and gating [areno/accel/csrc/extension.cpp:129-156]().
*   **Linear & Attention**: Specialized forward and backward passes for dense layers and causal attention [areno/accel/csrc/extension.cpp:13-61]().

For details on implementation and autograd support, see [Fused Compute Kernels](#4.1).

### 2. Specialized Architectures (MoE & Linear Attention)
AReno provides deep optimizations for non-standard transformer components:
*   **Mixture-of-Experts (MoE)**: Includes routing utilities (`areno_grouped_topk_router`), token permutation/unpermutation, and fused expert execution [areno/accel/csrc/extension.cpp:100-128]().
*   **Segmented Linear Attention**: Optimized kernels for linear-complexity attention mechanisms (`seg_la`) [areno/accel/ops.py:30]().

For details on MoE routing and linear attention, see [Mixture-of-Experts and Linear Attention Kernels](#4.2).

## Entity Association: Code to Kernel

This table maps the internal C++ function names to the user-facing Python API and their respective source files.

| Python API | C++ Implementation | Source File |
| :--- | :--- | :--- |
| `areno_causal_attention` | `areno_causal_attention_forward_cuda` | [areno/accel/attention.py:121]() |
| `areno_rmsnorm` | `areno_rmsnorm_forward_cuda` | [areno/accel/csrc/extension.cpp:129]() |
| `areno_vocab_embedding` | `areno_vocab_embedding_forward_cuda` | [areno/accel/csrc/extension.cpp:112]() |
| `areno_fused_experts` | `fused_experts` (Triton) | [areno/accel/ops.py:27]() |
| `areno_moe_align` | `areno_moe_align_cuda` | [areno/accel/csrc/extension.cpp:157]() |

**Kernel Component Interaction**
```mermaid
graph LR
    subgraph "Model Layer (areno.engine.layers)"
        L1["CausalSelfAttention"] -- "uses" --> K1["areno_causal_attention"]
        L2["RMSNorm"] -- "uses" --> K2["areno_rmsnorm"]
    end

    subgraph "Acceleration Shim (areno.accel)"
        K1 -- "dispatches" --> EXT["_areno_accel extension"]
        K2 -- "dispatches" --> EXT
    end

    subgraph "CUDA Implementation"
        EXT --> CU1["attention.cu"]
        EXT --> CU2["normalization.cu"]
    end
```
Sources: [areno/engine/layers/attention.py:65-102](), [areno/accel/attention.py:90-97](), [areno/accel/csrc/extension.cpp:167-180]()

## Diagnostic Utilities
The `areno_accel` layer includes safety and logging utilities to ensure kernels are only used on compatible data:
*   **`can_use_cuda_kernel`**: Validates that tensors are on the correct device before dispatching [areno/accel/ops.py:60-69]().
*   **`is_cuda_graph_capturing`**: Detects if the system is currently recording a CUDA Graph, which influences kernel behavior during rollout [areno/accel/ops.py:53-56]().
*   **`log_once` / `warn_once`**: Prevents log flooding by ensuring kernel-specific warnings (like hardware fallbacks) are only printed once [areno/accel/ops.py:37-49]().

Sources: [areno/accel/_extension.py:1-41](), [areno/accel/__init__.py:1-61](), [areno/accel/ops.py:1-89](), [areno/accel/csrc/extension.cpp:1-175](), [areno/accel/attention.py:79-142]().

---

# Page: Fused Compute Kernels

# Fused Compute Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/accel/activations.py](areno/accel/activations.py)
- [areno/accel/conv.py](areno/accel/conv.py)
- [areno/accel/embedding.py](areno/accel/embedding.py)
- [areno/accel/kernels/fused_moe.py](areno/accel/kernels/fused_moe.py)
- [areno/accel/kernels/group_rmsnorm.py](areno/accel/kernels/group_rmsnorm.py)
- [areno/accel/linear.py](areno/accel/linear.py)
- [areno/accel/normalization.py](areno/accel/normalization.py)
- [areno/accel/topk.py](areno/accel/topk.py)

</details>



The `areno_accel` module provides a suite of custom CUDA kernels designed to maximize throughput and reduce memory overhead during training and inference. These kernels focus on fusing common operator sequences (e.g., Activation + Multiplication, Norm + Gate) to minimize global memory round-trips and provide high-performance autograd implementations for distributed training.

## Fused Activations and Gated Units

AReno implements fused kernels for common activations like SiLU, GELU (tanh-approximation), Sigmoid, and Softplus. A key optimization in the codebase is the "and_mul" pattern used in Gated Linear Units (GLU). These kernels split the input tensor along the last dimension, apply an activation to the first half, and multiply it by the second half in a single CUDA pass.

| Operation | Function | Description |
| :--- | :--- | :--- |
| **SiLU & Mul** | `areno_silu_and_mul` | Fuses `SiLU(x[..., :H]) * x[..., H:]`. Used in Llama-style MLPs. |
| **GELU & Mul** | `areno_gelu_tanh_and_mul` | Fuses `GELU_tanh(x[..., :H]) * x[..., H:]`. Used in Gemma-style MLPs. |
| **Element-wise** | `areno_silu`, `areno_sigmoid`, `areno_softplus` | Optimized point-wise kernels with custom backward passes. |

The autograd implementations (e.g., `_SiluMul` [areno/accel/activations.py:36-51]()) ensure that the backward pass reuses the input tensor to recompute derivatives efficiently.

**Sources:** [areno/accel/activations.py:1-174]()

## Fused Normalization

Normalization kernels in AReno go beyond standard RMSNorm by fusing subsequent scaling and gating operations. This is particularly effective for Transformer architectures where normalization is immediately followed by a residual branch or a gate.

### RMSNorm Variants
*   **Vanilla RMSNorm**: `areno_rmsnorm` [areno/accel/normalization.py:101-110]() implements the standard root-mean-square normalization with a mandatory gain vector.
*   **Optional Scale**: `areno_optional_scale_rmsnorm` [areno/accel/normalization.py:114-123]() allows for normalization without a gain vector, skipping unnecessary multiplications.
*   **Fused SiLU Gate**: `areno_rmsnorm_silu_gate` [areno/accel/normalization.py:127-138]() computes `rmsnorm(x) * silu(gate) * weight` in one kernel.

### Group RMSNorm (Triton)
For MoE and specialized architectures, `_rms_norm_gate_kernel` [areno/accel/kernels/group_rmsnorm.py:32-96]() provides a Triton-based implementation that handles 3D tensors of shape `(M, G, N)`. It normalizes `N` features across `G` groups independently and applies a Swish-style gate.

**Sources:** [areno/accel/normalization.py:1-139](), [areno/accel/kernels/group_rmsnorm.py:1-157]()

## Linear and Grouped Linear Kernels

The linear kernels provide the backbone for both dense projections and Mixture-of-Experts (MoE) execution.

*   **Dense Linear**: `areno_linear` [areno/accel/linear.py:44-54]() is a fused matmul + bias kernel. It utilizes `areno_linear_forward` and `areno_linear_backward` [areno/accel/linear.py:26-34]() from the C++ extension to provide a tuned alternative to `F.linear`.
*   **Grouped Linear**: `areno_grouped_linear` [areno/accel/linear.py:104-122]() implements per-expert matmuls. Instead of launching a kernel per expert, it performs a grouped GEMM over contiguous token groups. This is critical for MoE efficiency, as it avoids the overhead of many small kernel launches.

### MoE Alignment and Execution
The MoE pipeline relies on `areno_moe_align` to reorder tokens.

**Data Flow: MoE Token Dispatching**
```mermaid
graph TD
    subgraph "Natural Language Space"
        T["Tokens (Batch, Seq)"]
    end

    subgraph "Code Entity Space: areno.accel"
        R["Router Logits"] --> TK["areno_topk_softmax"]
        TK --> IDS["topk_ids"]
        IDS --> AL["areno_moe_align"]
        AL --> S_IDS["sorted_token_ids"]
        AL --> E_IDS["expert_ids"]
        
        S_IDS --> GL["areno_grouped_linear"]
        E_IDS --> GL
        W["Expert Weights"] --> GL
        GL --> OUT["Expert Outputs"]
    end

    T -.-> R
```
**Sources:** [areno/accel/linear.py:1-123](), [areno/accel/kernels/fused_moe.py:1-114]()

## Specialized Kernels

### Vocab Embedding
The `areno_vocab_embedding` [areno/accel/embedding.py:41-54]() kernel is optimized for Tensor Parallelism (TP). In a TP-sharded setup, each rank holds a slice of the vocabulary. This kernel gathers rows for local IDs and writes zeros for non-local IDs [areno/accel/embedding.py:1-7](), allowing a simple `all-reduce` to reconstruct the full embedding vector.

### Depthwise Causal Convolution
Used in linear-attention and Mamba-style layers, `areno_depthwise_causal_conv1d_silu` [areno/accel/conv.py:81-98]() fuses a 1D convolution with causal padding and a SiLU activation. It supports:
*   **Standard Forward**: For training on full sequences.
*   **Packed Varlen**: `areno_packed_depthwise_causal_conv1d_silu` [areno/accel/conv.py:102-120]() for sequences of different lengths packed into a single tensor.
*   **Decode Path**: `areno_depthwise_causal_conv1d_silu_decode` [areno/accel/conv.py:124-146]() for single-token autoregressive generation using a history cache.

### Top-K Softmax Router
The `areno_topk_softmax` [areno/accel/topk.py:31-38]() kernel computes the indices and gated weights for MoE routing. It fuses the softmax and top-k selection, supporting optional renormalization [areno/accel/topk.py:14-18]().

**Entity Mapping: Kernel to Implementation**
```mermaid
graph LR
    subgraph "Python API (areno.accel)"
        AE["areno_vocab_embedding"]
        AC["areno_depthwise_causal_conv1d_silu"]
        AL["areno_linear"]
    end

    subgraph "C++ / CUDA Extension (_extension)"
        FE["areno_vocab_embedding_forward"]
        BE["areno_vocab_embedding_backward"]
        FC["areno_depthwise_causal_conv1d_silu_forward"]
        FL["areno_linear_forward"]
    end

    AE -- calls --> FE
    AE -- calls --> BE
    AC -- calls --> FC
    AL -- calls --> FL
```

**Sources:** [areno/accel/embedding.py:1-55](), [areno/accel/conv.py:1-147](), [areno/accel/topk.py:1-39](), [areno/accel/linear.py:17-41]()

---

# Page: Mixture-of-Experts and Linear Attention Kernels

# Mixture-of-Experts and Linear Attention Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/accel/kernels/seg_la.py](areno/accel/kernels/seg_la.py)
- [areno/accel/moe.py](areno/accel/moe.py)
- [areno/accel/router.py](areno/accel/router.py)
- [areno/accel/routing.py](areno/accel/routing.py)

</details>



This page documents the specialized CUDA and Triton kernels within `areno_accel` designed for Mixture-of-Experts (MoE) routing and Segmented Linear Attention (seg-LA). These kernels optimize the non-standard data movement and computation patterns required for efficient MoE execution and long-sequence linear attention modeling.

## Segmented Linear Attention (seg-LA)

The Segmented Linear Attention system replaces standard $O(L^2)$ softmax attention with a linear formulation $O(L \cdot d^2)$ using cumulative outer-product state updates [areno/accel/kernels/seg_la.py:4-10](). The implementation uses Triton kernels to handle variable-length requests in a packed format.

### Mathematical Core
For each head and request, the state $S$ is updated and queried as follows:
1.  **State Update**: $S_t = S_{t-1} \cdot \exp(-\text{decay}) + k_t^T v_t$ [areno/accel/kernels/seg_la.py:13-13]()
2.  **Output Generation**: $o_t = q_t \cdot S_t \cdot \text{softmax\_scale}$ [areno/accel/kernels/seg_la.py:14-14]()

### Data Flow and Kernel Variants
The system uses a `SegLaMeta` dataclass to manage offsets and lengths for variable-length requests processed in a single kernel launch [areno/accel/kernels/seg_la.py:46-71]().

| Kernel Variant | Purpose | Key Feature |
| :--- | :--- | :--- |
| `seg_la_p_kernel` | Prefill | Partitioned along K/V split dims to fit outer products in SRAM [areno/accel/kernels/seg_la.py:22-23](). |
| `seg_la_d_kernel` | Decode | Optimized for single-token generation [areno/accel/kernels/seg_la.py:26-26](). |
| `seg_la_s_kernel` | Speculative | Supports precomputed tree/position masks for speculative decoding [areno/accel/kernels/seg_la.py:24-25](). |
| `seg_la_mtp_kernel` | MTP Decode | Multi-token-prediction that snapshots state into `CACHES` [areno/accel/kernels/seg_la.py:27-29](). |
| `seg_la_sum_kernel` | Reduction | Reduces across K-partitions when `HEAD_DIM` is split [areno/accel/kernels/seg_la.py:30-31](). |

### Seg-LA Architecture
The diagram below illustrates how the Triton kernel manages persistent state across chunks.

**Diagram: Seg-LA State Persistence and Kernel Dispatch**
```mermaid
graph TD
    subgraph "Input Tensors"
        Q["Q (sum_l, h, d)"]
        K["K (sum_l, h, d)"]
        V["V (sum_l, h, d)"]
    end

    subgraph "Metadata (SegLaMeta)"
        QO["q_offsets"]
        QL["q_lengths"]
        SO["s_offsets"]
        SS["s_scales"]
    end

    subgraph "Persistent State"
        S_POOL["S (slots, h, d, d)"]
    end

    K_VAR["Kernel Dispatch Logic"] --> P_KER["seg_la_p_kernel (Prefill)"]
    K_VAR --> D_KER["seg_la_d_kernel (Decode)"]

    P_KER -- "Load/Store State" --> S_POOL
    D_KER -- "Load/Store State" --> S_POOL

    QO -- "Index" --> Q
    QL -- "Length Check" --> P_KER
    SS -- "0: Init / 1: Resume" --> P_KER
```
**Sources:** [areno/accel/kernels/seg_la.py:46-71](), [areno/accel/kernels/seg_la.py:113-156]()

---

## Mixture-of-Experts (MoE) Kernels

The MoE subsystem provides fused kernels for routing decisions, token permutation (moving tokens to expert-major layout), and unpermutation (scattering back to token-major layout).

### Routing and Alignment
The `areno_grouped_topk_router` implements "group sigmoid + bias top-k" routing, typically used in DeepSeek-style architectures [areno/accel/router.py:3-9](). After routing, `areno_moe_align` produces the indirection arrays (sorted token IDs and expert IDs) required for grouped GEMM execution [areno/accel/routing.py:3-11]().

### Permutation Kernels
Tokens are moved between natural layout and expert-major layout via three primary interfaces:

1.  **`areno_moe_permute`**: Uses a dense routing map and probability weights [areno/accel/moe.py:6-7]().
2.  **`areno_moe_topk_permute`**: Consumes compact top-k indices and weights. It filters routes to only those belonging to the local rank's expert shard [areno/accel/moe.py:132-145]().
3.  **`areno_moe_unpermute`**: Performs a scatter-add back to token-major order, accumulating tokens routed to multiple experts via atomic adds [areno/accel/moe.py:156-161]().

### MoE Data Transformation Flow
The following diagram maps the logical MoE operations to the specific `areno_accel` kernel implementations and their Autograd wrappers.

**Diagram: MoE Token Lifecycle**
```mermaid
graph LR
    subgraph "Routing Phase"
        LOGITS["Logits (T, E)"] --> ROUTER["areno_grouped_topk_router"]
        ROUTER --> TOPK["topk_idx, topk_weight"]
    end

    subgraph "Permutation Phase"
        X["Input X (T, H)"]
        TOPK --> PERM["_MoeTopKPermute.forward"]
        PERM -- "Calls" --> K_PERM["areno_moe_topk_permute_forward"]
        K_PERM --> PX["Permuted X (T*k, H)"]
        K_PERM --> TPE["tokens_per_expert"]
    end

    subgraph "Expert Execution"
        PX --> G_GEMM["areno_grouped_linear"]
        G_GEMM --> PY["Permuted Y (T*k, H)"]
    end

    subgraph "Unpermutation Phase"
        PY --> UNPERM["_MoeUnpermute.forward"]
        UNPERM -- "Calls" --> K_UNPERM["areno_moe_unpermute_forward"]
        K_UNPERM --> Y["Output Y (T, H)"]
    end
```
**Sources:** [areno/accel/router.py:17-43](), [areno/accel/moe.py:51-74](), [areno/accel/moe.py:97-106](), [areno/accel/moe.py:156-164]()

### Summary of MoE Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `areno_grouped_topk_router` | [areno/accel/router.py:17-43]() | Fused kernel for group-based expert selection with sigmoid scores and bias. |
| `areno_moe_align` | [areno/accel/routing.py:19-49]() | Builds indirection arrays (`sorted_token_ids`, `expert_ids`) for block-wise MLP kernels. |
| `areno_moe_permute` | [areno/accel/moe.py:114-129]() | General permutation based on a boolean routing map. |
| `areno_moe_topk_permute` | [areno/accel/moe.py:132-153]() | Optimized permutation for top-k routing; returns `tokens_per_expert`. |
| `areno_moe_unpermute` | [areno/accel/moe.py:156-164]() | Scatter-add back to token-major layout; supports gradient backprop. |

**Sources:** [areno/accel/moe.py:1-16](), [areno/accel/router.py:1-9](), [areno/accel/routing.py:1-11]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/cli/__init__.py](areno/cli/__init__.py)
- [areno/cli/diagnostics.py](areno/cli/diagnostics.py)
- [areno/cli/main.py](areno/cli/main.py)
- [areno/cli/serve.py](areno/cli/serve.py)
- [areno/cli/train.py](areno/cli/train.py)
- [docs/cli/diagnostics.rst](docs/cli/diagnostics.rst)
- [docs/cli/inference.rst](docs/cli/inference.rst)
- [tests/test_cli_diagnostics_cpu.py](tests/test_cli_diagnostics_cpu.py)
- [tests/test_config_data_cpu.py](tests/test_config_data_cpu.py)
- [tests/test_runtime_utils_cpu.py](tests/test_runtime_utils_cpu.py)
- [tests/test_serve_cli_cpu.py](tests/test_serve_cli_cpu.py)
- [tests/test_train_cli_config_cpu.py](tests/test_train_cli_config_cpu.py)

</details>



The `areno` command-line interface provides a unified entry point for post-training, inference serving, and environment diagnostics. It is built using `click` and follows a lazy-loading pattern where heavy dependencies (like PyTorch and the Areno engine) are only imported when a specific subcommand is executed [areno/cli/main.py:14-33]().

## Command Overview

The CLI is organized into three primary functional areas:

| Command | Purpose | Primary Dependencies |
| :--- | :--- | :--- |
| `areno train` | Executes SFT, DPO, PPO, GRPO, or GSPO training loops. | `areno.api.Trainer`, `areno.engine` |
| `areno serve` | Starts an OpenAI-compatible FastAPI server. | `FastAPI`, `areno.engine` |
| `areno check` / `env` | Validates environment readiness and CUDA availability. | `subprocess`, `importlib.metadata` |

### Command Architecture

The following diagram illustrates how the CLI subcommands interface with the underlying `ArenoEngine` and the configuration model.

**CLI to Engine Mapping**
```mermaid
graph TD
    subgraph "CLI Layer"
        CLI["areno main"]
        T_CMD["areno train"]
        S_CMD["areno serve"]
        D_CMD["areno check/env"]
    end

    subgraph "Configuration Space"
        T_CFG["TrainerConfig / PolicyTrainerConfig"]
        R_CFG["RuntimeConfig"]
    end

    subgraph "Code Entity Space"
        API["areno.api.Trainer"]
        ENG["areno.engine.ArenoEngine"]
        FAST["FastAPI App"]
    end

    CLI --> T_CMD
    CLI --> S_CMD
    CLI --> D_CMD

    T_CMD --> T_CFG
    T_CFG --> API
    API --> ENG

    S_CMD --> R_CFG
    S_CMD --> FAST
    FAST --> ENG

    D_CMD -->|inspects| EXT["areno.accel._extension"]
```
Sources: [areno/cli/main.py:17-22](), [areno/cli/train.py:160-200](), [areno/cli/serve.py:159-194](), [areno/cli/diagnostics.py:71-107]()

---

## Shared Configuration Model

All CLI commands share a common approach to hardware and runtime configuration, primarily managed through the `RuntimeConfig` [areno/engine/config.py:17-24]().

### Hardware & Backend Selection
The CLI automatically detects hardware capabilities to select the optimal attention backend:
*   **Flash Attention:** Default for Ampere (sm80) and newer GPUs [areno/engine/config.py:121-135]().
*   **Native Attention:** Automatic fallback for older GPUs (e.g., Tesla T4) or models with unsupported dimensions (e.g., head_dim > 256) [areno/engine/config.py:104-120](), [areno/engine/config.py:136-152]().

### Parallelism Strategy
Commands that instantiate the engine require explicit parallelism settings:
*   `--tp-size`: The degree of Tensor Parallelism (sharding weights across GPUs).
*   `--world-size`: Total number of GPU ranks. The Data Parallel (DP) size is inferred as `world_size // tp_size` [areno/engine/config.py:88-94]().

---

## Subcommands

### areno train
The training CLI is the most complex entry point, supporting a wide array of post-training algorithms. It maps CLI flags to a hierarchy of configuration classes: `TrainerConfig` (SFT), `DPOTrainerConfig`, `PolicyTrainerConfig` (GRPO/GSPO), and `PPOTrainerConfig` [areno/cli/train.py:26-32]().

Options are grouped into logical sections for better usability:
*   **Basic:** Algorithm selection, checkpoint paths, and device counts.
*   **Rollout:** Generation parameters (temperature, top_p) and reward function paths.
*   **Train:** Optimizer settings (AdamW 8-bit), learning rates, and loss-specific constants (e.g., KL coefficient).
*   **Checkpoint:** Save intervals and output paths.

For details, see [areno train: Training CLI](#5.1).

### areno serve
This command launches a `FastAPI` application that implements a subset of the OpenAI Chat Completions API [areno/cli/serve.py:50-66](). It is designed for high-performance local inference, utilizing:
*   **Continuous Batching:** Requests with identical sampling parameters (captured in `BatchKey`) are merged into single engine execution steps [areno/cli/serve.py:96-111]().
*   **Persistent Rollout Session:** The engine keeps a rollout session open to reuse KV-cache blocks and CUDA graphs across requests [areno/cli/serve.py:208-216]().

For details, see [areno serve: Inference Server](#5.2).

### areno check / areno env
These diagnostic utilities are used to verify the environment without the overhead of loading heavy libraries.
*   `areno env`: Generates a report of Python, PyTorch, CUDA, and driver versions. It can emit JSON for automated support processing [areno/cli/diagnostics.py:38-45]().
*   `areno check`: Performs readiness validation, checking for the presence of the `areno_accel` CUDA extension and validating writable paths for logs and checkpoints [areno/cli/diagnostics.py:48-68]().

For details, see [areno check / areno env: Diagnostics CLI](#5.3).

---

## Natural Language to Code Mapping

To help developers navigate the CLI implementation, the following diagram maps user-facing concepts to specific code structures.

**CLI Mapping: Logic to Entity**
```mermaid
graph LR
    subgraph "Natural Language"
        ALGO["'--algo gspo'"]
        SERVE["'areno serve'"]
        ENV["'areno env --json'"]
    end

    subgraph "Code Entity"
        REG["Algorithm Registry"]
        FAST["FastAPI Instance"]
        COLL["collect_env()"]
    end

    subgraph "File Path"
        F_TRAIN["areno/cli/train.py"]
        F_SERVE["areno/cli/serve.py"]
        F_DIAG["areno/cli/diagnostics.py"]
    end

    ALGO --> REG
    REG --> F_TRAIN
    
    SERVE --> FAST
    FAST --> F_SERVE

    ENV --> COLL
    COLL --> F_DIAG
```
Sources: [areno/cli/train.py:24](), [areno/cli/serve.py:204](), [areno/cli/diagnostics.py:71]()

---

# Page: areno train: Training CLI

# areno train: Training CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/api/metrics.py](areno/api/metrics.py)
- [areno/api/models.py](areno/api/models.py)
- [areno/api/trainer_config.py](areno/api/trainer_config.py)
- [areno/cli/model_refs.py](areno/cli/model_refs.py)
- [areno/cli/train.py](areno/cli/train.py)
- [docs/cli/training.rst](docs/cli/training.rst)
- [docs/sdk/trainer.rst](docs/sdk/trainer.rst)
- [tests/test_config_data_cpu.py](tests/test_config_data_cpu.py)
- [tests/test_runtime_utils_cpu.py](tests/test_runtime_utils_cpu.py)
- [tests/test_train_cli_config_cpu.py](tests/test_train_cli_config_cpu.py)

</details>



The `areno train` command is the primary entrypoint for running supervised and reinforcement learning training loops. It orchestrates the entire lifecycle of a training run, including dataset loading, model initialization, distributed rollout generation, reward scoring, and optimizer updates.

## CLI Command Structure

The `areno train` CLI uses a grouped option structure to organize the RL-loop phases. The command is implemented in `areno/cli/train.py` using the `GroupedOptionsCommand` class [areno/cli/train.py:124-158](), which categorizes flags into intent-based sections: **Basic**, **Rollout**, **Train**, **Checkpoint**, and **Observability** [areno/cli/train.py:46-121]().

### Section 1: Basic
These flags define the fundamental inputs and the distributed layout.

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--algo` | Algorithm selection (`sft`, `dpo`, `gspo`, `grpo`, `ppo`) [docs/cli/training.rst:64](). | `gspo` |
| `--ckpt` | Actor model path or Hugging Face repo ID [docs/cli/training.rst:40-41](). | Required |
| `--dataset-path` | Path to local files (JSONL/Parquet/Arrow) or HF Hub dataset [docs/cli/training.rst:43-52](). | Required |
| `--world-size` | Total number of GPUs to use [docs/cli/training.rst:69-70](). | `8` |
| `--tp-size` | Tensor Parallel size per replica [docs/cli/training.rst:72-73](). | `4` |

### Section 2: Rollout
Controls for on-policy generation and the reward signal.

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--batch-size` | Number of prompts per rollout batch [docs/cli/training.rst:84-85](). | `32` |
| `--n-samples` | Number of rollout completions per prompt [docs/cli/training.rst:87-88](). | `8` |
| `--reward-fn-path` | Path to a Python file defining `reward_fn(record)` [docs/cli/training.rst:159-160](). | None |
| `--agent-fn` | Path to an async Python function for agentic tool-use rollouts [docs/cli/training.rst:131-135](). | None |
| `--attn-backend` | Attention implementation: `flash` or `native` [docs/cli/training.rst:119-124](). | `flash` |

### Section 3: Train
Optimizer settings and algorithm-specific hyperparameters.

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--mini-bs` | Micro-batch size for training steps [docs/cli/training.rst:180-181](). | `16` |
| `--lr` | Policy learning rate [docs/cli/training.rst:191-192](). | `1.0e-6` |
| `--activation-checkpointing` | Recompute activations during backward pass [docs/cli/training.rst:187-189](). | Enabled |
| `--ref-ckpt` | Reference model for DPO/PPO KL penalty [docs/cli/training.rst:201-202](). | None |
| `--critic-ckpt` | Critic model for PPO advantage estimation [docs/cli/training.rst:202-203](). | None |

Sources: [docs/cli/training.rst:35-210](), [areno/cli/train.py:46-121]()

---

## TrainerConfig Hierarchy

The CLI converts user flags into a typed configuration hierarchy. This ensures that only relevant parameters are passed to the underlying algorithm implementation.

### Configuration Mapping
The CLI builder `_trainer_config_from_options` instantiates the appropriate class based on the `--algo` flag [areno/cli/train.py:160-250]():

1.  **`TrainerConfig`**: Base class for all trainers (used by `SFT`) [areno/api/trainer_config.py:20-57]().
2.  **`RolloutTrainerConfig`**: Extends base with sampling parameters (temperature, top-k) [areno/api/trainer_config.py:98-107]().
3.  **`PolicyTrainerConfig`**: Extends rollout with reward paths and RL-specific clipping (GSPO/GRPO) [areno/api/trainer_config.py:134-141]().
4.  **`DPOTrainerConfig`**: Extends base with `ref_ckpt` and `dpo_beta` [areno/api/trainer_config.py:144-153]().
5.  **`PPOTrainerConfig`**: Extends policy with `critic_ckpt`, GAE `gamma`/`lam`, and value loss coefficients [areno/api/trainer_config.py:157-183]().

### Configuration to Entity Mapping
The following diagram bridges the CLI flags to the internal Configuration classes and the `Trainer` instance.

"CLI to Code Entity Mapping"
```mermaid
graph TD
    subgraph "CLI Space"
        CLI["areno train"]
        FLAGS["--algo, --ckpt, --lr, etc."]
    end

    subgraph "Code Entity Space"
        FUNC_BUILDER["_trainer_config_from_options"]
        
        subgraph "TrainerConfig Hierarchy"
            TC["TrainerConfig (SFT)"]
            RTC["RolloutTrainerConfig"]
            PTC["PolicyTrainerConfig (GSPO/GRPO)"]
            DTC["DPOTrainerConfig (DPO)"]
            PPOTC["PPOTrainerConfig (PPO)"]
        end

        TRAINER_CLASS["areno.api.Trainer"]
    end

    CLI --> FLAGS
    FLAGS --> FUNC_BUILDER
    FUNC_BUILDER --> TC
    TC --> RTC
    RTC --> PTC
    PTC --> PPOTC
    TC -.-> DTC
    
    TC --> TRAINER_CLASS
    PTC --> TRAINER_CLASS
    PPOTC --> TRAINER_CLASS
    DTC --> TRAINER_CLASS
```
Sources: [areno/api/trainer_config.py:1-183](), [areno/cli/train.py:160-250]()

---

## Data Flow: Loading and Preflight

### Dataset Pipeline
The CLI supports multiple data formats via the `datasets` library. The loading flow is managed by `Trainer.load_prompt_batches` [docs/sdk/trainer.rst:120-144]():
1.  **Loading**: Reads from HF Hub or local Parquet/JSONL/Arrow files [docs/cli/training.rst:51-52]().
2.  **Normalization**: If `--dataset-loader-fn` is provided, the raw rows are passed through a custom Python function to match the expected schema (e.g., extracting `prompt` and `solutions` fields) [docs/cli/training.rst:54-59]().
3.  **Tokenization**: Prompts are tokenized and filtered by `max_prompt_tokens` [docs/sdk/trainer.rst:120-131]().

### Preflight Validation
Before the training loop starts, AReno performs AST-based validation on user-provided hooks (`--reward-fn-path`, `--agent-fn`) to ensure they meet the expected signature [areno/cli/train.py:14-23](). It also resolves model references, downloading from Hugging Face Hub if necessary using `resolve_model_refs_for_config` [areno/cli/model_refs.py:29-44]().

### Distributed Data Flow
The system uses a hybrid Parallelism strategy:
*   **Tensor Parallel (TP)**: Models are sharded across `tp_size` GPUs.
*   **Data Parallel (DP)**: Calculated as `world_size / tp_size`. Prompt batches are sharded across DP ranks using `split_list_by_dp` [tests/test_runtime_utils_cpu.py:18-19]().

"Training Data Flow"
```mermaid
graph LR
    DS[("Dataset (JSONL/HF)")] --> LOAD["dataset_loader_fn"]
    LOAD --> BATCH["load_prompt_batches"]
    
    subgraph "Distributed Layout"
        BATCH --> DP0["DP Rank 0 (TP Workers)"]
        BATCH --> DP1["DP Rank 1 (TP Workers)"]
    end
    
    DP0 --> ROLL["rollout_batch"]
    ROLL --> REW["reward_fn"]
    REW --> TRAIN["trainer.train"]
```
Sources: [docs/cli/training.rst:54-59](), [docs/sdk/trainer.rst:120-144](), [tests/test_runtime_utils_cpu.py:47-52](), [areno/engine/config.py:88-95]()

---

## Observability and Metrics

The `MetricsRecorder` [areno/api/metrics.py:16-59]() handles logging to TensorBoard. It captures three categories of metrics:
1.  **Rollout**: `rewards_mean`, `accuracy`, `seq_len`, `logprobs_mean` [areno/api/metrics.py:141-166]().
2.  **Train**: Algorithm-specific scalars like `loss`, `policy_loss`, and `kl_divergence` returned by the backend [areno/api/metrics.py:168-169]().
3.  **Time**: Wall-clock time for stages: `rollout`, `reward`, `advantage`, and `train` [areno/api/metrics.py:171-173]().

The recorder uses `collect_train_batch_stats` to isolate response-side tokens (masking out the prompt) to ensure metrics reflect the actual learning signal [areno/api/metrics.py:79-105]().

Sources: [areno/api/metrics.py:1-175]()

---

# Page: areno serve: Inference Server

# areno serve: Inference Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/api/tokenizer.py](areno/api/tokenizer.py)
- [areno/cli/serve.py](areno/cli/serve.py)
- [docs/cli/inference.rst](docs/cli/inference.rst)
- [tests/test_serve_cli_cpu.py](tests/test_serve_cli_cpu.py)
- [tests/test_tokenizer_api_cpu.py](tests/test_tokenizer_api_cpu.py)

</details>



The `areno serve` command launches an OpenAI-compatible FastAPI server that interfaces directly with the `ArenoEngine`. It is designed for high-performance inference, utilizing a persistent rollout session to maintain CUDA graph state and KV-cache blocks across requests. The server supports continuous batching by grouping compatible requests into shared engine calls [areno/cli/serve.py:1-6]().

## System Architecture

The server is built on **FastAPI** and uses an asynchronous lifecycle to manage the `ArenoEngine`. It translates incoming HTTP requests into engine-level rollout commands.

### Serving Lifecycle
1.  **Startup**: The server initializes the `ArenoEngine` and calls `begin_rollout_session_async()`. This prepares the workers, loads model weights, and captures CUDA graphs if enabled [areno/cli/serve.py:208-216]().
2.  **Request Handling**: Incoming `/v1/chat/completions` requests are parsed into `ChatCompletionRequest` objects [areno/cli/serve.py:50-66]().
3.  **Scheduling**: Requests are wrapped in a `PendingRequest` and queued. A background scheduler loop batches these requests based on their `BatchKey` [areno/cli/serve.py:114-127]().
4.  **Engine Execution**: The batched prompts are sent to the `ArenoEngine` for generation [areno/cli/serve.py:255-265]().
5.  **Response**: Results are decoded, parsed for tool calls if necessary, and returned as a standard OpenAI-compatible JSON response [areno/cli/serve.py:21-22]().

### Request to Code Entity Mapping
The following diagram illustrates how external HTTP concepts map to internal code entities during a request lifecycle.

**Inference Request Flow**
```mermaid
graph TD
    Client["HTTP Client"] -- "POST /v1/chat/completions" --> Route["@app.post('/v1/chat/completions')"]
    Route --> Schema["ChatCompletionRequest (pydantic)"]
    Schema --> Batcher["_schedule_request()"]
    Batcher --> Key["BatchKey (dataclass)"]
    Key --> Queue["PendingRequest Queue"]
    Queue --> Loop["_run_scheduler_loop()"]
    Loop --> Engine["ArenoEngine.rollout_async()"]
    Engine --> Workers["TPCluster (Worker Processes)"]
    Workers --> Response["ChatCompletionResponse"]
    Response --> Client
```
Sources: [areno/cli/serve.py:50-66](), [areno/cli/serve.py:96-111](), [areno/cli/serve.py:114-127](), [areno/cli/serve.py:255-265]()

---

## API Reference: /v1/chat/completions

The server implements a subset of the OpenAI Chat Completions API.

### ChatCompletionRequest Schema
| Field | Type | Description |
| :--- | :--- | :--- |
| `messages` | `list[ChatMessage]` | The full conversation history [areno/cli/serve.py:54](). |
| `tools` | `list[dict]` | Optional function definitions for tool use [areno/cli/serve.py:55](). |
| `max_tokens` | `int` | Maximum tokens to generate (defaults to `--default-max-tokens`) [areno/cli/serve.py:57](). |
| `temperature` | `float` | Sampling temperature. `0.0` triggers greedy decoding [areno/cli/serve.py:59](). |
| `top_p` | `float` | Nucleus sampling threshold [areno/cli/serve.py:60](). |
| `top_k` | `int` | Top-k sampling threshold; `-1` to disable [areno/cli/serve.py:61](). |
| `stop` | `str \| list[str]` | Custom stop sequences [areno/cli/serve.py:64](). |

Sources: [areno/cli/serve.py:50-66](), [docs/cli/inference.rst:110-160]()

---

## Continuous Batching and BatchKey

To maximize throughput, `areno serve` implements continuous batching. Because the underlying engine requires identical sampling parameters for a single batch execution, the server uses a `BatchKey` to group requests [areno/cli/serve.py:96-102]().

### Compatibility Logic
Two requests can share a rollout if their `BatchKey` is identical. The key includes:
*   `max_new_tokens`
*   `temperature`, `top_p`, `top_k`
*   `seed`
*   `stop_token_ids` and `eos_token_id` [areno/cli/serve.py:104-111]()

Requests that do not match these criteria are scheduled in separate engine calls, which may lead to head-of-line blocking if the engine is saturated [docs/cli/inference.rst:168-184]().

---

## Disconnect Handling

The server gracefully handles client disconnects. When an HTTP connection is closed, the `PendingRequest` is marked as `cancelled` [areno/cli/serve.py:126](). 
*   If the request is still in the queue, it is removed.
*   If the request is already being processed by the engine, the engine continues the rollout to maintain the integrity of the worker-side continuous batching state, but the result is discarded rather than processed further [areno/cli/serve.py:4-6]().

---

## Backend Selection Logic

The server automatically determines the most efficient attention backend (`flash` vs `native`) based on the hardware and model configuration [areno/cli/serve.py:179-183]().

### Auto-Fallback Mechanism
1.  The server checks if the GPU supports FlashAttention (e.g., Turing architecture or newer) [areno/engine/config.py:27]().
2.  It verifies if the model's head dimensions are supported by the FlashAttention kernel [areno/engine/config.py:28]().
3.  If `attn_backend="flash"` is requested but unsupported, it falls back to `native` (the `areno_accel` compatibility path) and issues a `RuntimeWarning` [areno/cli/serve.py:184-185]().

**Backend Selection Flow**
```mermaid
graph TD
    Start["create_app()"] --> Resolve["_resolve_serve_attn_backend()"]
    Resolve --> CheckGPU["flash_attention_unsupported_gpu_reason()"]
    Resolve --> CheckModel["flash_attention_unsupported_model_reason()"]
    CheckGPU -- "Unsupported (e.g. T4)" --> Fallback["Set attn_backend='native'"]
    CheckModel -- "Head Dim Mismatch" --> Fallback
    Fallback --> Warn["warnings.warn(RuntimeWarning)"]
    Warn --> InitEngine["ArenoEngine.from_pretrained()"]
    CheckGPU -- "Supported" --> InitEngine
```
Sources: [areno/cli/serve.py:178-194](), [tests/test_serve_cli_cpu.py:42-78]()

---

## Tool Call Parsing

`areno serve` reuses the agentic rollout infrastructure to provide structured tool calls in the response. It employs a `ToolCallParser` selected based on the model family (e.g., Qwen, Gemma, or MiniCPM) [areno/cli/serve.py:202]().

When a request includes `tools`, the server:
1.  Encodes the messages using the model's chat template, including the tool definitions [areno/cli/serve.py:21]().
2.  Generates the response tokens.
3.  Uses the `ToolCallParser` to extract function names and arguments from the generated text [areno/cli/serve.py:22]().
4.  Populates the `tool_calls` field in the `ChatCompletionResponse` [areno/cli/serve.py:47]().

Sources: [areno/cli/serve.py:202](), [docs/cli/inference.rst:203-239](), [tests/test_serve_cli_cpu.py:88-125]()

---

# Page: areno check / areno env: Diagnostics CLI

# areno check / areno env: Diagnostics CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [areno/cli/diagnostics.py](areno/cli/diagnostics.py)
- [areno/cli/main.py](areno/cli/main.py)
- [docs/cli/diagnostics.rst](docs/cli/diagnostics.rst)
- [docs/getting-started/build.rst](docs/getting-started/build.rst)
- [tests/test_cli_diagnostics_cpu.py](tests/test_cli_diagnostics_cpu.py)

</details>



The `areno check` and `areno env` commands provide a diagnostic layer for validating the host environment, CUDA toolchain, and library dependencies. These tools are designed to identify common setup issues—such as ABI mismatches, missing CUDA headers, or incomplete extension builds—before the heavy `areno engine` or model weights are initialized [areno/cli/diagnostics.py:1-6]().

## System Overview and Command Discovery

The diagnostics commands are part of the `ArenoCli` click group, which uses a lazy-loading mechanism to keep the CLI responsive by only importing the `areno.cli.diagnostics` module when explicitly requested [areno/cli/main.py:14-22]().

### Command Registration
| Command | Function | Purpose |
| :--- | :--- | :--- |
| `areno check` | `check_command` | Validates readiness with `OK`/`WARN`/`FAIL` statuses [areno/cli/diagnostics.py:48-50](). |
| `areno env` | `env_command` | Generates a detailed report of the Python/CUDA environment [areno/cli/diagnostics.py:36-39](). |

### CLI Discovery Logic
"Natural Language Space" to "Code Entity Space" mapping for CLI execution:

```mermaid
graph TD
    subgraph "CLI Entry Point"
        A["areno"] --> B["main()"]
    end

    subgraph "Command Registry [areno/cli/main.py]"
        B -- "lookup" --> C["ArenoCli._COMMANDS"]
        C -- "check" --> D["areno.cli.diagnostics:check_command"]
        C -- "env" --> E["areno.cli.diagnostics:env_command"]
    end

    subgraph "Implementation [areno/cli/diagnostics.py]"
        D --> F["collect_env()"]
        D --> G["run_checks()"]
        E --> F
    end
```
Sources: [areno/cli/main.py:14-34](), [areno/cli/diagnostics.py:36-53]()

---

## areno env: Environment Reporting

The `areno env` command aggregates system metadata into a structured report. When the `--json` flag is provided, it produces a machine-readable output suitable for automated bug reports or CI validation [areno/cli/diagnostics.py:42-45]().

### Data Collection Flow
The `collect_env()` function gathers data from several sources without triggering full engine initialization:
1.  **Python/Platform**: Uses `platform` and `sys` to detect OS and interpreter details [areno/cli/diagnostics.py:79-85]().
2.  **PyTorch**: Checks `torch.version.cuda`, `torch.cuda.is_available()`, and visible GPU capabilities [areno/cli/diagnostics.py:74, 86]().
3.  **CUDA Toolchain**: Inspects `CUDA_HOME`, `nvcc` via `shutil.which`, and `nvidia-smi` for driver versions [areno/cli/diagnostics.py:75-76, 87-92]().
4.  **Dependencies**: Attempts to import `flash_attn`, `flash_linear_attention`, and the internal `areno_accel` extension [areno/cli/diagnostics.py:94-98]().

### Environment Variables Tracked
The tool specifically monitors variables that influence the build and runtime behavior:
*   `CUDA_HOME` / `CUDA_PATH`: Path to the CUDA toolkit [areno/cli/diagnostics.py:25-26]().
*   `ARENO_BUILD_EXT`: Flag to skip CUDA extension compilation [areno/cli/diagnostics.py:30]().
*   `TORCH_CUDA_ARCH_LIST`: Targeted GPU architectures [areno/cli/diagnostics.py:29]().
*   `MAX_JOBS`: Parallelism for extension builds [areno/cli/diagnostics.py:28]().

Sources: [areno/cli/diagnostics.py:24-33](), [areno/cli/diagnostics.py:71-107]()

---

## areno check: Readiness Validation

The `areno check` command runs a suite of `CheckResult` objects against the report generated by `collect_env()`. It classifies issues to provide actionable "Next Steps" [areno/cli/diagnostics.py:53-66]().

### Validation Logic
The `run_checks()` function evaluates the environment against the following criteria:

| Check Name | Condition | Severity if Failed |
| :--- | :--- | :--- |
| **Python Version** | `sys.version_info >= (3, 10)` | `FAIL` [areno/cli/diagnostics.py:123-130]() |
| **Platform** | `system == "Linux"` | `FAIL` [areno/cli/diagnostics.py:134-142]() |
| **PyTorch Version** | `version >= 2.6.0` | `FAIL` [areno/cli/diagnostics.py:154-161]() |
| **CUDA Availability** | `torch.cuda.is_available()` | `FAIL` [areno/cli/diagnostics.py:170-177]() |
| **areno_accel** | `import areno.accel._areno_accel` | `FAIL` [areno/cli/diagnostics.py:199-209]() |
| **CUDA_HOME** | Path exists and contains `nvcc` | `WARN` (if `areno_accel` is already built) [docs/cli/diagnostics.rst:60-62]() |

### Extension Import Logic
A critical check is the status of `areno_accel`. If `ARENO_BUILD_EXT=0` was used during installation, the extension will be missing. `areno check` identifies this specifically and directs the user to reinstall without the skip flag [areno/cli/diagnostics.py:201-209]().

```mermaid
graph TD
    subgraph "Validation Flow [areno/cli/diagnostics.py:run_checks]"
        START["collect_env()"] --> C1["Check PyTorch & CUDA"]
        C1 --> C2["Check Dependencies (Flash-Attn, etc.)"]
        C2 --> C3{"areno_accel imported?"}
        
        C3 -- "No" --> C4{"ARENO_BUILD_EXT=0?"}
        C4 -- "Yes" --> F1["FAIL: Reinstall with build enabled"]
        C4 -- "No" --> F2["FAIL: Missing extension/ABI mismatch"]
        
        C3 -- "Yes" --> C5{"CUDA_HOME set?"}
        C5 -- "No" --> W1["OK: Not needed for runtime"]
        C5 -- "Yes" --> W2["OK: Full toolkit detected"]
    end
```
Sources: [areno/cli/diagnostics.py:118-209](), [docs/cli/diagnostics.rst:57-62]()

---

## Diagnostics Test Suite

The diagnostics CLI is verified using a dedicated test suite in `tests/test_cli_diagnostics_cpu.py`. These tests use `unittest.mock` to simulate various environment failures (e.g., missing GPUs, missing `nvcc`) without requiring actual hardware [tests/test_cli_diagnostics_cpu.py:8-13]().

### Key Test Cases
*   **`test_env_json_emits_machine_readable_report`**: Verifies that `areno env --json` produces valid JSON and correctly maps keys from `collect_env()` [tests/test_cli_diagnostics_cpu.py:77-87]().
*   **`test_check_reports_failures_with_next_steps`**: Simulates a "not ready" state by mocking `cuda_available=False` and a failed `areno_accel` import, ensuring the CLI returns exit code 1 [tests/test_cli_diagnostics_cpu.py:88-102]().
*   **`test_cuda_toolkit_is_optional_when_runtime_extension_imports`**: Confirms that if the binary extension is already present, missing `CUDA_HOME` or `nvcc` only results in an `OK` or `WARN` rather than a `FAIL` [tests/test_cli_diagnostics_cpu.py:109-122]().
*   **`test_writable_path_check_warns_for_missing_parent`**: Validates the logic for checking directory permissions for HF cache and metrics logging [tests/test_cli_diagnostics_cpu.py:137-142]().

Sources: [tests/test_cli_diagnostics_cpu.py:69-153]()

---

# Page: Agentic Rollout System

# Agentic Rollout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/api/agentic.py](areno/api/agentic.py)
- [areno/api/openai_chat.py](areno/api/openai_chat.py)
- [areno/api/tool_call_parser.py](areno/api/tool_call_parser.py)
- [docs/cli/training.rst](docs/cli/training.rst)
- [docs/sdk/trainer.rst](docs/sdk/trainer.rst)
- [tests/test_agentic_cpu.py](tests/test_agentic_cpu.py)

</details>



AReno is designed with an **agentic-by-default** philosophy. Unlike traditional RL frameworks that treat model output as a single terminal string, AReno views rollouts as multi-turn trajectories where the model can interact with external tools or environments during the training loop. This is enabled by a local, high-performance OpenAI-compatible proxy that runs alongside the training process.

### System Overview

The agentic rollout system bridges the gap between raw LLM inference and structured agent behavior. When a training run is configured with an agent function (via `--agent-fn`), the `RolloutSession` launches an internal HTTP server that intercepts `/v1/chat/completions` requests from the agent code. This allows standard OpenAI SDKs to be used for complex multi-step reasoning, tool use, and environment interaction while ensuring all generated tokens and logprobs are captured for the on-policy training step.

#### Core Components
*   **`RolloutSession`**: Manages the lifecycle of an agentic rollout, including the local HTTP proxy and the conversion of chat histories into training rows [areno/api/agentic.py:311-344]().
*   **`AgentBatch`**: Represents a batch of prompts expanded by the number of samples ($N$) required for RL algorithms [areno/api/agentic.py:69-80]().
*   **`ToolCallParser`**: A model-aware protocol that extracts structured tool calls from raw model text, supporting various model families like Qwen, Gemma, and MiniCPM [areno/api/tool_call_parser.py:27-34]().
*   **OpenAI Chat Helpers**: Utilities that normalize message formats and handle chat template rendering to ensure compatibility between diverse model architectures and the OpenAI API standard [areno/api/openai_chat.py:1-12]().

### Agentic Data Flow

The following diagram illustrates how a prompt moves from the dataset through the agentic proxy and back into the trainer as a tokenized trajectory.

**Diagram: Agentic Rollout Trajectory Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Logic)"
        A["run_agent(ctx, batch)"] -- "openai.ChatCompletion" --> B["_AgenticHTTPServer"]
        B -- "HTTP 200 (JSON)" --> A
    end

    subgraph "Code Entity Space (AReno Internal)"
        B <--> C["RolloutSession"]
        C -- "Inference Request" --> D["ArenoEngine (Inference)"]
        D -- "Tokens + Logprobs" --> C
        C -- "Assemble" --> E["AgentTrainBatch"]
    end

    subgraph "Training Space"
        E -- "Loss Calculation" --> F["PolicyOnlyTrainer / PPOTrainer"]
    end

    Sources: [areno/api/agentic.py:311-400](), [areno/api/openai_chat.py:117-175]()
```

### Key Subsystems

#### 1. Session and Trajectory Assembly
The `RolloutSession` is the central orchestrator. It expands a `PromptBatch` into an `AgentBatch`, where each prompt is replicated $N$ times [areno/api/agentic.py:81-90](). As the agent executes turns, the session appends these responses to a running trajectory, maintaining the correct token sequences and logprob alignments required for RL algorithms like PPO or GRPO.

For detailed implementation of the async lifecycle and trajectory merging, see **[RolloutSession and Trajectory Assembly](#6.1)**.

#### 2. Tool-Call Parsing and Normalization
Because different models use different special tokens (sentinels) for tool use (e.g., `<|tool_call|>` in Gemma vs `<tool_call>` in Qwen), AReno uses a registry of `ToolCallParser` implementations [areno/api/tool_call_parser.py:36-43](). These parsers ensure that regardless of the model's native format, the agent logic receives a clean OpenAI-style `tool_calls` object.

For details on parser auto-detection and message normalization, see **[Tool Call Parsers and OpenAI Chat Helpers](#6.2)**.

### Loss Masking and Policy Training
A critical feature of the agentic system is the `LossMaskPolicy`. In multi-turn trajectories, not all tokens should contribute to the policy gradient. By default, AReno trains on `assistant_text` and `assistant_tool_calls` but masks out `tool_results` (environment observations) and `user_prompt` tokens [areno/api/agentic.py:46-54](). This ensures the model is only penalized or rewarded for actions it actually took.

**Table: Default Loss Masking Behavior**
| Token Source | Trainable by Default | CLI Override |
| :--- | :--- | :--- |
| System/User Prompt | No | `--train-tool-results` (partial) |
| Assistant Text | Yes | N/A |
| Assistant Tool Calls | Yes | N/A |
| Tool/Environment Results | No | `--train-tool-results` |

Sources: [areno/api/agentic.py:46-54](), [docs/cli/training.rst:146-150]()

### Integration with Trainers
The agentic system is transparent to the underlying training algorithm. Whether using `SFT`, `GSPO`, or `PPO`, the trainer receives an `AgentTrainBatch` which contains standard tensors: `token_rows`, `loss_masks`, and `rollout_logprobs` [areno/api/agentic.py:108-118](). This abstraction allows any agentic environment to be optimized using the full suite of AReno's RL kernels.

**Diagram: Entity Association (Code to System)**
```mermaid
graph LR
    subgraph "System Logic"
        direction TB
        Proxy["OpenAI Proxy"]
        Parser["Tool Parser"]
        Storage["Trajectory Storage"]
    end

    subgraph "Code Entities"
        direction TB
        Proxy --- Entity1["_AgenticHTTPServer"]
        Parser --- Entity2["ToolCallParser Protocol"]
        Storage --- Entity3["_AgentSample"]
    end

    Sources: [areno/api/agentic.py:211-215](), [areno/api/tool_call_parser.py:27-32](), [areno/api/agentic.py:149-163]()
```

***

**Child Pages:**
*   **[RolloutSession and Trajectory Assembly](#6.1)**: Detailed walkthrough of async lifecycles and token row generation.
*   **[Tool Call Parsers and OpenAI Chat Helpers](#6.2)**: Model-specific parsing logic and message normalization.

---

# Page: RolloutSession and Trajectory Assembly

# RolloutSession and Trajectory Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/api/agentic.py](areno/api/agentic.py)
- [areno/api/openai_chat.py](areno/api/openai_chat.py)
- [areno/api/tool_call_parser.py](areno/api/tool_call_parser.py)
- [tests/test_agentic_cpu.py](tests/test_agentic_cpu.py)

</details>



The `RolloutSession` is the central orchestration component for AReno's agentic-by-default rollout system. It bridges the gap between high-level agent logic (expressed via OpenAI-compatible API calls) and the low-level token/logprob requirements of the training engine. It manages the lifecycle of a rollout batch, from the initial prompt expansion to the final assembly of multi-turn trajectories into trainable data packs.

## RolloutSession Lifecycle

The `RolloutSession` operates in an asynchronous lifecycle, typically initiated by a `Trainer` during the rollout phase. It starts a local HTTP proxy that allows external agent code (or internal game loops) to interact with the model as if it were a standard OpenAI endpoint.

### Async Begin/End Flow
A session is created for a specific batch of prompts and remains active until all samples in that batch have completed their trajectories.

1.  **`begin()`**: Starts the `_AgenticHTTPServer` on a random port and begins the background orchestration thread [areno/api/agentic.py:317-346]().
2.  **`proxy_url`**: Provides the base URL (e.g., `http://127.0.0.1:54321/v1`) to be passed to the agent's OpenAI client [areno/api/agentic.py:314-315]().
3.  **`end()`**: Shuts down the HTTP server and joins the background thread, ensuring all pending requests are finalized [areno/api/agentic.py:350-362]().

### Rollout Session Orchestration
The following diagram illustrates the interaction between the Agent code, the `RolloutSession` proxy, and the `ArenoEngine`.

**Rollout Session Data Flow**
```mermaid
sequenceDiagram
    participant A as Agent Code (run_agent)
    participant RS as RolloutSession (_AgenticHTTPServer)
    participant E as ArenoEngine (Inference)

    A->>RS: POST /v1/chat/completions (Prompt + Tools)
    RS->>RS: _enqueue_chat()
    RS->>E: INFER_ROLLOUT (Batching)
    E-->>RS: Tokens + Logprobs
    RS->>RS: _ResponseData Assembly
    RS-->>A: OpenAI JSON Response
    Note over A, RS: Agent processes tool calls / game logic
    A->>RS: POST /v1/chat/completions (Next Turn)
    RS-->>A: Final Response
    A->>RS: Return AgentTrajectory
```
Sources: [areno/api/agentic.py:211-260](), [areno/api/agentic.py:463-514](), [areno/api/agentic.py:536-580]()

## Batch and Item Expansion

AReno expands a standard prompt batch into an `AgentBatch`, which further decomposes into individual `AgentItem` instances. This expansion allows for generating multiple samples ($N$) per prompt, which is critical for algorithms like GRPO or PPO.

*   **`AgentBatch`**: Holds the original records and input tokens, expanded by `n_samples` [areno/api/agentic.py:69-89]().
*   **`AgentItem`**: Represents a single unique trajectory slot defined by a `prompt_index` and `sample_index` [areno/api/agentic.py:58-66]().
*   **`iter_samples()`**: A generator that yields `AgentItem` objects in a stable order, ensuring that the training engine can map rewards back to the correct rows [areno/api/agentic.py:91-104]().

Sources: [areno/api/agentic.py:58-104](), [tests/test_agentic_cpu.py:34-47]()

## Trajectory Assembly and Merging

The `RolloutSession` is responsible for merging multiple turns of an agent interaction into a single coherent trajectory for training. This is handled primarily via `_append_sample_response`.

### Merging Logic
As the agent makes calls to the proxy, the session accumulates `_AgentSample` objects.
*   **`_append_sample_response`**: Appends new tokens and logprobs to the existing trajectory for a specific `AgentItem`. It handles the transition between different response kinds (e.g., `assistant_tool_call` vs `assistant_text`) [areno/api/agentic.py:730-766]().
*   **Multi-turn Concatenation**: The system tracks the full `messages` history. When a new turn is generated, the `RolloutSession` identifies the new tokens by comparing the previous state to the current completion [areno/api/agentic.py:750-760]().

### Loss Mask Policy
The `LossMaskPolicy` determines which tokens in the trajectory will contribute to the gradient calculation. By default, AReno trains on all assistant outputs but ignores user prompts and tool results.

| Field | Default | Description |
| :--- | :--- | :--- |
| `assistant_text` | `True` | Train on standard model reasoning/responses. |
| `assistant_tool_calls` | `True` | Train on the tokens generating the tool call. |
| `tool_results` | `False` | Usually masked; model doesn't "predict" environment output. |
| `user_prompt` | `False` | Masked; input tokens are not part of the loss. |

Sources: [areno/api/agentic.py:46-55](), [tests/test_agentic_cpu.py:49-67]()

## Train Row Generation

Once a trajectory is complete, `_train_rows_from_samples` converts the accumulated `_AgentSample` objects into the `AgentTrainBatch` format required by the engine.

### Token and Mask Alignment
The generation process ensures that the `token_rows`, `loss_masks`, and `rollout_logprobs` are perfectly aligned.

1.  **Prefix Padding**: The prompt tokens are added with `False` in the `loss_mask` [areno/api/agentic.py:804-810]().
2.  **Response Masking**: For each turn, the `_response_loss_mask` is calculated based on the `LossMaskPolicy`.
3.  **Sentinel Handling**: For tool calls, the `_tool_call_loss_mask` function ensures that training stops exactly before the tool response sentinel (e.g., `<|tool_response|>`) to prevent the model from attempting to predict the environment's response [areno/api/agentic.py:875-896](), [tests/test_agentic_cpu.py:85-93]().

**Trajectory Assembly Code Entities**
```mermaid
graph TD
    subgraph "Data Structures"
        AT[AgentTrajectory] --> ATT[AgentTrajectoryTurn]
        AS[_AgentSample]
    end

    subgraph "Processing Logic"
        RS[RolloutSession]
        TR["_train_rows_from_samples()"]
        LM["_response_loss_mask()"]
        TC["_tool_call_loss_mask()"]
    end

    ATT -- "Extracted by" --> RS
    RS -- "Accumulates" --> AS
    AS -- "Processed by" --> TR
    TR -- "Uses" --> LM
    LM -- "Calls for tools" --> TC
    TR -- "Produces" --> ATB[AgentTrainBatch]
```
Sources: [areno/api/agentic.py:108-118](), [areno/api/agentic.py:149-163](), [areno/api/agentic.py:793-840](), [areno/api/agentic.py:875-896]()

## Filtering and Constraints

To maintain training stability and memory efficiency, the `RolloutSession` implements filtering for overlong trajectories.

*   **Overlong Filtering**: If a trajectory exceeds the `max_seq_len` defined in the `TrainerConfig`, the entire sample is discarded or truncated to prevent OOM (Out of Memory) during the backward pass [areno/api/agentic.py:833-838]().
*   **Empty Trajectory Handling**: Samples that failed to generate any trainable tokens (e.g., the agent crashed or returned an empty trajectory) are filtered out before being passed to the `AgentTrainBatch` [areno/api/agentic.py:825-830]().

Sources: [areno/api/agentic.py:825-840]()

---

# Page: Tool Call Parsers and OpenAI Chat Helpers

# Tool Call Parsers and OpenAI Chat Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/api/openai_chat.py](areno/api/openai_chat.py)
- [areno/api/tokenizer.py](areno/api/tokenizer.py)
- [areno/api/tool_call_parser.py](areno/api/tool_call_parser.py)
- [tests/test_agentic_cpu.py](tests/test_agentic_cpu.py)

</details>



AReno implements an agentic-by-default architecture where models can interact with tools during the rollout phase of training or during inference. This requires a robust system to translate model-generated text (which varies significantly by model family) into structured OpenAI-compatible tool calls, and utilities to normalize chat history for model consumption.

## Tool Call Parsing Architecture

The tool call parsing system is designed to handle the diverse ways models express intent to use functions. It follows a protocol-oriented design where a central registry manages model-specific detectors.

### The ToolCallParser Protocol

All parsers must implement the `ToolCallParser` protocol [areno/api/tool_call_parser.py:27-34](). The core method `parse` takes the raw generated string and returns a `ToolCallParseResult` [areno/api/tool_call_parser.py:19-25](), which separates the "normal" assistant text from the structured tool calls.

### Model-Specific Parsers

AReno includes several specialized parsers registered in the `_PARSERS` map [areno/api/tool_call_parser.py:36-42]():

| Parser Class | Model Family | Format Example |
| :--- | :--- | :--- |
| `Gemma4ToolCallParser` | Gemma 4 | `<|tool_call|>call:name{args}<tool_call|>` [areno/api/tool_call_parser.py:113-140]() |
| `QwenToolCallParser` | Qwen 2/2.5 | `<tool_call> {"name": "...", "arguments": {...}} </tool_call>` [areno/api/tool_call_parser.py:96-111]() |
| `MiniCPMToolCallParser` | MiniCPM | `<function name="name"><param name="p">val</param></function>` [areno/api/tool_call_parser.py:143-164]() |
| `JsonToolCallParser` | Generic/Llama | Raw JSON blocks or Llama-style schema calls [areno/api/tool_call_parser.py:75-94]() |

### Parser Auto-Detection

The system automatically selects the appropriate parser using `infer_tool_call_parser_name` [areno/api/tool_call_parser.py:52-72](). It inspects the model's `chat_template`, the model path, and the `model_type` from `config.json` [areno/api/tool_call_parser.py:174-187](). For example, if `<|tool_call>` is found in the chat template, it defaults to the `gemma4` parser [areno/api/tool_call_parser.py:66-67]().

**Sources:** [areno/api/tool_call_parser.py:1-187](), [tests/test_agentic_cpu.py:9-14]()

## OpenAI Chat Normalization

The `areno/api/openai_chat.py` module provides utilities to ensure that standard OpenAI-formatted messages are compatible with the strict requirements of local model tokenizers and chat templates.

### Message Normalization

The `normalize_messages` function [areno/api/openai_chat.py:14-28]() performs two critical transformations:
1.  **Content Fixup**: OpenAI assistant messages often have `content: null` when a tool call is present. Many local templates require a string, so AReno converts `null` to `""` [areno/api/openai_chat.py:23-24]().
2.  **Tool Call Argument Parsing**: It ensures that `tool_calls.function.arguments` is a structured object if it was passed as a JSON string [areno/api/openai_chat.py:31-45]().

### Prompt Tokenization

`messages_to_prompt_tokens` [areno/api/openai_chat.py:48-73]() is the primary entry point for converting a message list into tokens for the engine. It attempts to:
1.  Apply the model's `chat_template` via `tokenizer.apply_chat_template` [areno/api/openai_chat.py:58-63]().
2.  Pass `tools` directly to the template if supported [areno/api/openai_chat.py:60-61]().
3.  Fallback to a flattened text representation if no template exists [areno/api/openai_chat.py:73]().

### Response Building

The `build_chat_completion_response` function [areno/api/openai_chat.py:117-175]() constructs the final OpenAI-compatible JSON response. It handles:
*   Decoding token IDs into text [areno/api/openai_chat.py:141-142]().
*   Applying `stop_strings` [areno/api/openai_chat.py:143]().
*   Invoking the `ToolCallParser` to extract structured calls from the generated text [areno/api/openai_chat.py:148-149]().
*   Attaching `areno` metadata (input/output tokens and logprobs) for training diagnostics [areno/api/openai_chat.py:169-174]().

**Sources:** [areno/api/openai_chat.py:1-185](), [areno/api/tokenizer.py:41-79]()

## Data Flow Diagrams

### Tool Call Extraction Flow

This diagram illustrates how raw model output is transformed into structured data during the rollout or serving process.

Title: Tool Call Extraction Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Output Text"] -- "raw string" --> B["ToolCallParser.parse()"]
    end

    subgraph "Code Entity Space"
        B -- "regex/json logic" --> C["ToolCallParseResult"]
        C -- "tool_calls list" --> D["build_chat_completion_response"]
        D -- "OpenAI JSON" --> E["API Client / RolloutSession"]
    end

    subgraph "Parser Registry"
        F["infer_tool_call_parser_name"] -- "detects" --> G["Gemma4ToolCallParser"]
        F -- "detects" --> H["QwenToolCallParser"]
        F -- "detects" --> I["JsonToolCallParser"]
    end

    A -.-> F
    G & H & I -.-> B
```
**Sources:** [areno/api/tool_call_parser.py:19-72](), [areno/api/openai_chat.py:133-156]()

### Message Normalization and Tokenization

This diagram shows the path from an OpenAI-style API request to the tokenized input used by the `ArenoEngine`.

Title: Message to Token Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["List of Messages"] -- "role/content" --> Norm["normalize_messages"]
    end

    subgraph "Code Entity Space"
        Norm -- "cleaned list" --> PTokens["messages_to_prompt_tokens"]
        PTokens -- "apply_chat_template" --> HT["HF Tokenizer"]
        HT -- "ids" --> NT["normalize_token_ids"]
        NT -- "List[int]" --> Engine["ArenoEngine Inference"]
    end

    subgraph "Logic Helpers"
        J["_normalize_message_tool_call"] --> Norm
        T["_normalize_tools_for_chat_template"] --> PTokens
    end
```
**Sources:** [areno/api/openai_chat.py:14-73](), [areno/api/tokenizer.py:59-80]()

## Implementation Details

### Loss Masking for Tool Calls
During training, it is often necessary to mask out specific parts of a tool-calling sequence (e.g., masking the tool response so the model isn't trained to predict external environment output). The `_tool_call_loss_mask` utility in `agentic.py` (referenced in tests) handles this by identifying sentinel tokens like `<|tool_response>` and stopping the loss calculation before them [tests/test_agentic_cpu.py:85-93]().

### Tokenizer Normalization
The `normalize_token_ids` function [areno/api/tokenizer.py:59-80]() provides a unified interface for various tokenizer output formats (HuggingFace `Encoding` objects, nested lists, or raw integers), ensuring the engine always receives a flat `list[int]`.

**Sources:** [areno/api/tokenizer.py:59-80](), [tests/test_agentic_cpu.py:85-104]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agentic/duelgrid/README.md](examples/agentic/duelgrid/README.md)
- [examples/agentic/shopping/reward.py](examples/agentic/shopping/reward.py)
- [examples/agentic/shopping/run_agent.py](examples/agentic/shopping/run_agent.py)
- [examples/agentic/tictactoe/reward.py](examples/agentic/tictactoe/reward.py)
- [examples/agentic/tictactoe/reward_no_tool.py](examples/agentic/tictactoe/reward_no_tool.py)
- [examples/agentic/tictactoe/run_agent.py](examples/agentic/tictactoe/run_agent.py)
- [examples/math/math_verify_reward.py](examples/math/math_verify_reward.py)

</details>



AReno provides a suite of bundled examples that demonstrate its capabilities in Reinforcement Learning from Human Feedback (RLHF) and Reinforcement Learning from Verifiable Rewards (RLVR). These examples cover two primary domains: symbolic mathematical reasoning and multi-turn agentic tool-use.

The examples serve as both benchmarks for the included algorithms (GSPO, RLVR, PPO, DPO) and as templates for implementing custom reward functions, dataset loaders, and agentic rollout loops.

## Math Reasoning (RLVR)

The math reasoning examples focus on teaching models to solve symbolic math problems through Reinforcement Learning from Verifiable Rewards. This setup uses a binary reward signal based on whether the model's final answer matches the ground truth.

### Key Components
*   **Dataset Normalization**: A dedicated `dataset_loader.py` handles the conversion of standard math benchmarks (like GSM8K or MATH) into a unified format that AReno's trainer can ingest.
*   **Symbolic Verification**: The `reward_fn` utilizes the `math_verify` library to parse and compare model outputs against ground truth solutions [examples/math/math_verify_reward.py:8-24]().
*   **Algorithm Application**: These tasks are typically used to demonstrate the `GSPO` (Group-Relative Stepwise Policy Optimization) algorithm, which optimizes for verifiable correctness without requiring a separate value model.

For a detailed guide on setup and training, see [Math Reasoning Example (GSPO/RLVR)](#7.1).

## Agentic Game Examples

AReno is "agentic-by-default," meaning its rollout system is designed to handle complex, multi-turn interactions where the model calls external tools or interacts with a simulated environment.

### Game Environments
The repository includes three distinct agentic environments of increasing complexity:

| Example | Complexity | Key Feature |
| :--- | :--- | :--- |
| **Tic-Tac-Toe** | Single-Step | Model selects a square via the `choose_square` tool [examples/agentic/tictactoe/run_agent.py:18-37](). |
| **Shopping** | Multi-Turn | Model must search a catalog, inspect items, and check constraints before submitting [examples/agentic/shopping/run_agent.py:24-83](). |
| **DuelGrid** | Tactical Grid | A turn-based tactics game where the model manages health, energy, and positioning [examples/agentic/duelgrid/README.md:1-13](). |

### Agentic Rollout Logic
The agentic examples utilize the `AgentTrajectory` and `AgentTrajectoryTurn` classes to manage the state of the conversation during the rollout phase [examples/agentic/shopping/run_agent.py:11-12](). This allows for:
1.  **Tool Call Interception**: Capturing model-generated JSON as tool calls.
2.  **Environment Feedback**: Injecting tool results back into the chat history for the next turn [examples/agentic/shopping/run_agent.py:190-194]().
3.  **Complex Reward Shaping**: Rewarding not just the final outcome, but also the adherence to specific tool-use sequences [examples/agentic/shopping/reward.py:14-26]().

For detailed walkthroughs and implementation details, see [Agentic Game Examples (Tic-Tac-Toe, Shopping, DuelGrid)](#7.2).

## From Logic to Code

The following diagram illustrates how the abstract concept of a "Game Environment" in the examples maps to specific Python entities within the AReno structure.

### Environment Mapping Diagram
"Natural Language Space" to "Code Entity Space" mapping for Agentic Examples.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        RuleEngine["Game Rules & Logic"]
        AgentBehavior["Agent Policy Logic"]
        Scoring["Reward Calculation"]
    end

    subgraph "Code Entity Space (examples/agentic/)"
        GE["game.py (Rule Engine)"]
        RA["run_agent.py (Agent Loop)"]
        RF["reward.py (Reward Function)"]
    end

    RuleEngine --> GE
    AgentBehavior --> RA
    Scoring --> RF

    RA -- "Uses" --> GE
    RF -- "Imports" --> GE
    RA -- "Returns" --> AT["areno.api.agentic.AgentTrajectory"]
```
Sources: [examples/agentic/shopping/run_agent.py:11-14](), [examples/agentic/shopping/reward.py:10-11](), [examples/agentic/tictactoe/reward.py:9-11]()

### Rollout Lifecycle in Examples
This diagram shows how the `run_agent` entrypoint interacts with the AReno `RolloutSession` via the OpenAI-compatible proxy.

```mermaid
sequenceDiagram
    participant T as areno.api.Trainer
    participant RS as RolloutSession
    participant RA as run_agent.py
    participant OAI as OpenAI Proxy

    T->>RS: rollout_batch()
    RS->>RA: invoke run_agent(ctx, batch)
    loop For each Turn
        RA->>OAI: client.chat.completions.create()
        OAI-->>RA: ChatCompletionResponse
        RA->>RA: _run_tool(tool_call)
    end
    RA-->>RS: AgentTrajectory
    RS-->>T: data_pack (Tokens + Logprobs)
```
Sources: [examples/agentic/shopping/run_agent.py:95-137](), [examples/agentic/tictactoe/run_agent.py:40-82]()

---

**Next Steps:**
*   To learn about training on math datasets, visit [Math Reasoning Example (GSPO/RLVR)](#7.1).
*   To explore building tool-use agents, visit [Agentic Game Examples (Tic-Tac-Toe, Shopping, DuelGrid)](#7.2).

---

# Page: Math Reasoning Example (GSPO/RLVR)

# Math Reasoning Example (GSPO/RLVR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/cli/train.py](areno/cli/train.py)
- [examples/agentic/shopping/reward.py](examples/agentic/shopping/reward.py)
- [examples/agentic/tictactoe/reward.py](examples/agentic/tictactoe/reward.py)
- [examples/agentic/tictactoe/reward_no_tool.py](examples/agentic/tictactoe/reward_no_tool.py)
- [examples/math/math_verify_reward.py](examples/math/math_verify_reward.py)
- [tests/test_config_data_cpu.py](tests/test_config_data_cpu.py)
- [tests/test_runtime_utils_cpu.py](tests/test_runtime_utils_cpu.py)
- [tests/test_train_cli_config_cpu.py](tests/test_train_cli_config_cpu.py)

</details>



The math reasoning example demonstrates how to apply **Group Relative Policy Optimization (GRPO)** and **Global Sequence Policy Optimization (GSPO)**—often referred to as **RLVR** (Reinforcement Learning from Verifiable Rewards)—to mathematical benchmarks. This workflow utilizes symbolic verification to provide sparse, binary rewards for complex multi-step reasoning trajectories.

## Overview of the Math RL Pipeline

The pipeline consists of three main stages: data normalization, symbolic reward verification, and the on-policy RL training loop. Unlike standard SFT, the model is encouraged to explore reasoning paths (e.g., Chain-of-Thought) that lead to the correct final answer, with the reward function acting as a "verifier" rather than a neural model.

### Data Flow Diagram

The following diagram illustrates the flow from raw dataset rows to training updates:

**Math Reasoning Data Flow**
```mermaid
graph TD
    subgraph "Dataset Preparation"
        A["Raw Math Dataset (Parquet/JSONL)"] --> B["dataset_loader.py"]
        B --> C["Normalized PromptBatch"]
    end

    subgraph "Rollout Phase (areno.engine)"
        C --> D["areno.api.Trainer.rollout_batch"]
        D --> E["CausalSelfAttention (Inference)"]
        E --> F["RolloutOutput (Completions)"]
    end

    subgraph "Verification Phase"
        F --> G["math_verify_reward.py:reward_fn"]
        G --> H["math_verify.parse / verify"]
        H --> I["Binary Rewards (0.0 / 1.0)"]
    end

    subgraph "Optimization Phase"
        I --> J["GSPO / GRPO Loss Function"]
        J --> K["AdamWFP32Master Update"]
        K --> L["Updated Model Weights"]
        L -.-> E
    end
```
Sources: [areno/cli/train.py:1-12](), [examples/math/math_verify_reward.py:1-24](), [areno/api/trainer_config.py:1-50]()

---

## Dataset Normalization: `dataset_loader.py`

To ensure compatibility with the symbolic verifier, math datasets (like GSM8K or MATH) must be normalized. The `dataset_loader.py` utility (referenced via the `--dataset-loader-fn` CLI flag) transforms raw records into the format expected by the `reward_fn`.

Specifically, it ensures that the ground truth answer is accessible via the `record.answer` attribute. If the ground truth is missing or incorrectly formatted, the verifier will fail to provide a valid signal.

Sources: [areno/cli/train.py:53-63](), [examples/math/math_verify_reward.py:11-13]()

---

## Symbolic Verification: `math_verify_reward.py`

The reward function for math reasoning is typically binary. It uses the `math_verify` library to perform symbolic comparison between the model's generated completion and the ground truth.

### Implementation Details
The `reward_fn` extracts the ground truth from the `record.answer` field and the model's response from `record.completion`.

| Component | Role |
| :--- | :--- |
| `parse(ground_truth)` | Converts the reference string into a symbolic mathematical representation. |
| `parse(record.completion)` | Extracts the final answer from the model's Chain-of-Thought (CoT) text. |
| `verify(gt, pred)` | Performs symbolic equality checking (e.g., $1/2$ vs $0.5$). |

```python
def reward_fn(record) -> float:
    solutions = record.answer
    ground_truth = solutions[0] if isinstance(solutions, list) else solutions
    gt_parsed = parse(ground_truth)
    pred_parsed = parse(record.completion)
    return 1.0 if verify(gt_parsed, pred_parsed) else 0.0
```

Sources: [examples/math/math_verify_reward.py:8-24]()

---

## Running the Example with `areno train`

The math example is executed using the `areno train` CLI. For math reasoning, `gspo` (Global Sequence Policy Optimization) or `grpo` (Group Relative Policy Optimization) are preferred as they optimize the sequence-level reward without requiring a separate critic model (value head).

### Example Invocation (GSPO/RLVR)

```bash
areno train \
    --algo gspo \
    --ckpt /path/to/base_model \
    --dataset-path /path/to/math_dataset \
    --reward-fn-path examples/math/math_verify_reward.py \
    --n-samples 8 \
    --batch-size 16 \
    --mini-bs 1 \
    --gspo-clip-eps 0.2 \
    --temperature 0.9 \
    --max-new-tokens 512 \
    --save-path ./math_rl_model
```

### Key CLI Parameters for Math RL

| Flag | Purpose |
| :--- | :--- |
| `--algo gspo` | Selects sequence-level policy optimization. |
| `--n-samples` | Number of completions to generate per prompt for relative advantage estimation. |
| `--reward-fn-path` | Points to the symbolic verifier script. |
| `--max-new-tokens` | Sufficient budget for Chain-of-Thought reasoning steps. |
| `--temperature` | High temperature (e.g., 0.9) encourages exploration of different reasoning paths. |

Sources: [areno/cli/train.py:46-121](), [tests/test_train_cli_config_cpu.py:149-177]()

---

## Implementation Logic: Rollout to Training

The `Trainer` orchestrates the transition between the Natural Language space (text prompts/completions) and the Code Entity space (tensors/gradients).

**Rollout and Training Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Prompt Text"]
        C["Completion Text"]
        R["Reward (0/1)"]
    end

    subgraph "Code Entity Space"
        PB["areno.api.data:PromptBatch"]
        RO["areno.engine.data:RolloutOutput"]
        DP["areno.engine.runtime.common:split_data_pack_by_dp"]
        AL["areno.api.algorithms:get_algorithm"]
    end

    P --> PB
    PB --> RO
    RO --> C
    C --> R
    R --> DP
    DP --> AL
```

### Advantage Estimation in GSPO/GRPO
In math RL, the advantage is calculated relative to the group of samples generated for the same prompt. If `--n-samples` is 8, the rewards for those 8 completions are normalized (typically by subtracting the mean) to determine which reasoning paths were better than average for that specific problem.

Sources: [areno/cli/train.py:105-106](), [areno/engine/runtime/common.py:17-19](), [tests/test_runtime_utils_cpu.py:47-54]()

---

# Page: Agentic Game Examples (Tic-Tac-Toe, Shopping, DuelGrid)

# Agentic Game Examples (Tic-Tac-Toe, Shopping, DuelGrid)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agentic/duelgrid/dataset_generator.py](examples/agentic/duelgrid/dataset_generator.py)
- [examples/agentic/duelgrid/dataset_loader.py](examples/agentic/duelgrid/dataset_loader.py)
- [examples/agentic/duelgrid/game.py](examples/agentic/duelgrid/game.py)
- [examples/agentic/duelgrid/images/train_after.gif](examples/agentic/duelgrid/images/train_after.gif)
- [examples/agentic/duelgrid/images/train_before.gif](examples/agentic/duelgrid/images/train_before.gif)
- [examples/agentic/duelgrid/images/train_reward.jpg](examples/agentic/duelgrid/images/train_reward.jpg)
- [examples/agentic/duelgrid/reward.py](examples/agentic/duelgrid/reward.py)
- [examples/agentic/duelgrid/run_agent.py](examples/agentic/duelgrid/run_agent.py)
- [examples/agentic/duelgrid/web_ui.py](examples/agentic/duelgrid/web_ui.py)
- [examples/agentic/shopping/game.py](examples/agentic/shopping/game.py)
- [examples/agentic/shopping/run_agent.py](examples/agentic/shopping/run_agent.py)
- [examples/agentic/tictactoe/game.py](examples/agentic/tictactoe/game.py)
- [examples/agentic/tictactoe/run_agent.py](examples/agentic/tictactoe/run_agent.py)
- [examples/agentic/tictactoe/run_agent_no_tool.py](examples/agentic/tictactoe/run_agent_no_tool.py)
- [tests/test_agentic_shopping_example_cpu.py](tests/test_agentic_shopping_example_cpu.py)

</details>



AReno provides a suite of agentic game examples designed to demonstrate reinforcement learning from environment feedback. These examples range from single-step tool calls to complex multi-turn tactical simulations. Each example includes a rule engine (`game.py`), a dataset generator, a reward function (`reward.py`), and an agent entrypoint (`run_agent.py`) that interacts with the AReno local proxy.

## Architecture Overview

The agentic examples bridge the gap between "Natural Language Space" (prompts and model completions) and "Code Entity Space" (game state objects and rule engines).

### Data Flow: Rollout to Reward
The following diagram illustrates how a training sample moves through the agentic loop.

**Agentic Feedback Loop**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt (State Description)"]
        MC["Model Completion (Tool Call)"]
    end

    subgraph "Code Entity Space"
        RL["dataset_loader.py"]
        RA["run_agent.py"]
        GS["game.py (State Object)"]
        RF["reward.py (reward_fn)"]
    end

    RL -- "formats" --> P
    P -- "input to" --> RA
    RA -- "calls /v1/chat/completions" --> MC
    MC -- "parsed by" --> RF
    RF -- "rebuilds" --> GS
    GS -- "rules engine" --> R["Scalar Reward"]
    R -- "updates" --> A["Algorithm (GRPO/PPO)"]
```
**Sources:** [examples/agentic/duelgrid/dataset_loader.py:40-49](), [examples/agentic/duelgrid/reward.py:15-20](), [examples/agentic/duelgrid/run_agent.py:57-96]()

---

## Tic-Tac-Toe: Single-Step Tool Use

Tic-Tac-Toe serves as the baseline example for structured tool-calling. It demonstrates how to train a model to output a valid move in a specific format (JSON tool call or XML) based on a board state.

- **Game Engine**: `examples/agentic/tictactoe/game.py` maintains the 3x3 grid and validates legal moves.
- **Agent Patterns**:
    - **Tool-Call**: Uses `CHOOSE_SQUARE_TOOL` to force the model to call `choose_square(square=N)` [examples/agentic/tictactoe/run_agent.py:18-37]().
    - **XML**: Uses a system prompt to request `<move>N</move>` tags [examples/agentic/tictactoe/run_agent_no_tool.py:13-15]().
- **Reward**: Rewards are binary (1.0 for a winning move, 0.5 for a draw-preventing move, 0.0 for losing or illegal moves).

**Sources:** [examples/agentic/tictactoe/run_agent.py:1-85](), [examples/agentic/tictactoe/run_agent_no_tool.py:1-54]()

---

## Shopping: Multi-Turn Trajectories

The Shopping example simulates a procurement task requiring four distinct turns. It demonstrates AReno's ability to handle `AgentTrajectory` objects with multiple `AgentTrajectoryTurn` entries.

### Implementation Detail
The agent entrypoint `run_agent` in `examples/agentic/shopping/run_agent.py` uses `asyncio.gather` to manage multiple tasks concurrently, each executing a fixed sequence of tool calls:
1. `search_catalog`: Search for categories (jacket, shoes, etc.) [examples/agentic/shopping/run_agent.py:28-43]().
2. `inspect_items`: Get details for specific IDs [examples/agentic/shopping/run_agent.py:44-56]().
3. `check_kit`: Verify budget and feature constraints [examples/agentic/shopping/run_agent.py:57-69]().
4. `submit_bundle`: Finalize the purchase [examples/agentic/shopping/run_agent.py:70-82]().

**Multi-Turn Data Flow**
```mermaid
sequenceDiagram
    participant RA as run_agent.py
    participant Proxy as AReno Proxy
    participant Game as game.py

    RA->>Proxy: Turn 1: search_catalog
    Proxy-->>RA: Assistant Tool Call
    RA->>Game: search_catalog_many()
    Game-->>RA: Tool Result (Items)
    RA->>Proxy: Turn 2: inspect_items (with Tool Result)
    Note over RA, Proxy: ... Repeated for Turn 3 & 4 ...
    RA->>RA: Assemble AgentTrajectory
```
**Sources:** [examples/agentic/shopping/run_agent.py:115-133](), [examples/agentic/shopping/run_agent.py:142-187]()

---

## DuelGrid: Grid Tactics and Web UI

DuelGrid is a complex tactical game where an LLM (Player A) competes against a user or heuristic (Player U). It features energy management, line-of-sight ranged attacks, and environmental pickups.

### Game State and Rules
The state is defined by the `State` and `Player` dataclasses [examples/agentic/duelgrid/game.py:57-74](). 
- **Action Costs**: Actions like `MOVE` and `ATTACK` cost 1 energy, while `RANGED_ATTACK` costs 2 [examples/agentic/duelgrid/game.py:31-38]().
- **Legal Actions**: The `legal_actions` function filters moves based on walls, energy, and opponent position [examples/agentic/duelgrid/game.py:166-191]().

### Reward Calculation
The `reward_fn` in `reward.py` extracts tool calls and passes them to `game.score_actions` [examples/agentic/duelgrid/reward.py:15-20](). This scoring logic rewards:
1. Dealing damage to the opponent.
2. Moving closer to the opponent or pickups.
3. Successfully collecting health or energy tiles.

### Dataset Generation
`dataset_generator.py` creates reproducible scenarios (e.g., "adjacent", "ranged", "pickup_energy") to ensure the model encounters diverse tactical situations during training [examples/agentic/duelgrid/dataset_generator.py:70-74]().

### Browser UI
The `web_ui.py` provides a `ThreadingHTTPServer` that renders the game state as an interactive HTML/JS grid [examples/agentic/duelgrid/web_ui.py:80-101](). It allows developers to play against a trained model by serving the model via `areno serve` and pointing the UI to the local endpoint.

**DuelGrid System Components**
| Component | File Path | Role |
| :--- | :--- | :--- |
| **State Definition** | `game.py` | Defines `Player` and `State` dataclasses. |
| **Action Parser** | `game.py` | `parse_actions()` converts model strings to dicts. |
| **Dataset Generator** | `dataset_generator.py` | Generates JSONL records for `areno train`. |
| **Dataset Loader** | `dataset_loader.py` | Implements `load_training_dataset` for AReno. |
| **Reward Function** | `reward.py` | Scores trajectories using `game.score_actions`. |
| **Agent Entrypoint** | `run_agent.py` | Orchestrates the tool-calling rollout. |
| **Visualization** | `web_ui.py` | Interactive testing environment. |

**Sources:** [examples/agentic/duelgrid/game.py:1-200](), [examples/agentic/duelgrid/reward.py:1-36](), [examples/agentic/duelgrid/dataset_generator.py:1-195](), [examples/agentic/duelgrid/web_ui.py:1-180]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpu_unit_tests.yml](.github/workflows/cpu_unit_tests.yml)
- [.github/workflows/pr-style.yml](.github/workflows/pr-style.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [areno/__init__.py](areno/__init__.py)
- [areno/api/openai_chat.py](areno/api/openai_chat.py)
- [areno/api/tool_call_parser.py](areno/api/tool_call_parser.py)
- [areno/cli/train.py](areno/cli/train.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_agentic_cpu.py](tests/test_agentic_cpu.py)
- [tests/test_config_data_cpu.py](tests/test_config_data_cpu.py)
- [tests/test_inference_scheduler_cpu.py](tests/test_inference_scheduler_cpu.py)
- [tests/test_losses_rewards_cpu.py](tests/test_losses_rewards_cpu.py)
- [tests/test_runtime_utils_cpu.py](tests/test_runtime_utils_cpu.py)
- [tests/test_train_cli_config_cpu.py](tests/test_train_cli_config_cpu.py)
- [tests/test_trainer_api_cpu.py](tests/test_trainer_api_cpu.py)

</details>



AReno utilizes a dual-path testing strategy designed to balance rapid development with hardware-specific verification. The infrastructure distinguishes between **CPU-only unit tests**, which validate algorithm logic, configuration, and data flow without requiring a GPU, and **GPU integration tests** that exercise custom CUDA kernels and distributed execution.

## Test Strategy and Organization

The test suite is organized into functional modules, with a strict naming convention (`*_cpu.py`) for tests that must remain runnable on standard CI runners without CUDA hardware.

| Test Category | Target | Scope | Key Command |
|:---|:---|:---|:---|
| **CPU Unit Tests** | Algorithm logic, Config, API | `pytest -k cpu` | Validates Trainer lifecycle, prompt batching, and CLI options. |
| **GPU Integration** | Kernels, TP/DP, Flash-Attn | `pytest` (full) | Validates `areno_accel` performance and multi-GPU sharding. |
| **Linter/Style** | Code quality, Formatting | `pre-commit` | Enforces `ruff` formatting and conventional commit messages. |

### Code Entity Mapping: CLI to Config Validation

The following diagram bridges the "Natural Language Space" of CLI flags to the "Code Entity Space" of the configuration validation logic.

**CLI Configuration Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        FLAG["--algo sft --tp-size 2"]
    end

    subgraph "Code Entity Space (areno.cli.train)"
        CMD["GroupedOptionsCommand"]
        OPTS["_trainer_config_from_options()"]
        V_TP["validate_tp()"]
        V_POS["Positive Field Checks"]
    end

    FLAG --> CMD
    CMD --> OPTS
    OPTS -- "world_size % tp_size == 0" --> V_TP
    OPTS -- "lr > 0, batch_size > 0" --> V_POS
    V_TP --> CFG["TrainerConfig / PolicyTrainerConfig"]
```
Sources: [areno/cli/train.py:124-159](), [areno/cli/train.py:160-210](), [tests/test_train_cli_config_cpu.py:38-72]()

## CPU-Only Testing (Logic & Config)

The bulk of the algorithm verification is performed in CPU-only tests. These tests use stubs for the `ArenoEngine` and `areno_accel` to verify that tensors are sharded correctly and that loss functions behave as expected.

### Key Test Modules
*   **`tests/test_train_cli_config_cpu.py`**: Validates the `TrainerConfig` hierarchy. It ensures that required flags (like `--ckpt` and `--dataset-path`) are present [tests/test_train_cli_config_cpu.py:18-26]() and that algorithm-specific requirements (like reward functions for RL) are enforced [tests/test_train_cli_config_cpu.py:28-31]().
*   **`tests/test_trainer_api_cpu.py`**: Exercises the `Trainer` class [areno/api/trainer.py:11-12](). It verifies prompt batching logic, ensuring overlong prompts are skipped without dropping metadata [tests/test_trainer_api_cpu.py:35-58](), and validates that the `rollout_session` context manager correctly interacts with the backend [tests/test_trainer_api_cpu.py:123-132]().
*   **`tests/test_agentic_cpu.py`**: Tests the `RolloutSession` [areno/api/agentic.py:31]() and `ToolCallParser` [areno/api/tool_call_parser.py:27]() logic. It verifies that assistant tool calls are correctly masked in the loss calculation [tests/test_agentic_cpu.py:49-68]() and that multi-turn trajectories are assembled correctly [tests/test_agentic_cpu.py:118-132]().
*   **`tests/test_inference_scheduler_cpu.py`**: Uses a `_FakeInferenceManager` [tests/test_inference_scheduler_cpu.py:19-23]() to test the scheduling of prefill and decode phases. It verifies that chunked prefill interleaves with active decodes [tests/test_inference_scheduler_cpu.py:160-184]() and respects slot limits [tests/test_inference_scheduler_cpu.py:56-81]().

### Data Flow in Distributed Utilities
The testing infrastructure also validates the core distributed utilities used for Data Parallelism (DP) and Tensor Parallelism (TP).

**Distributed Data Sharding Flow**
```mermaid
graph LR
    subgraph "Coordinator (Rank 0)"
        DP_PACK["DataPack (Batch Size N)"]
    end

    subgraph "Utility Functions (areno.engine.runtime.common)"
        SPLIT["split_data_pack_by_dp()"]
        RR["split_list_by_dp()"]
    end

    subgraph "Workers"
        W0["DP Rank 0 (Batch N/2)"]
        W1["DP Rank 1 (Batch N/2)"]
    end

    DP_PACK --> SPLIT
    SPLIT -- "Round Robin" --> RR
    RR --> W0
    RR --> W1
```
Sources: [tests/test_runtime_utils_cpu.py:47-64](), [areno/engine/runtime/common.py:11-19]()

## Automated Quality Enforcement

AReno uses `pre-commit` to enforce coding standards before code reaches the repository.

### Linting and Formatting
The project uses `ruff` for both linting and formatting [ .pre-commit-config.yaml:25-34](). This ensures consistent style across the `areno/` and `tests/` directories.
*   **Linter**: Checks for logic errors, unused imports, and common pitfalls.
*   **Formatter**: Enforces a consistent code layout (similar to Black).

### Commit Standards
Commit messages must follow the **Conventional Commits** specification (e.g., `feat:`, `fix:`, `docs:`, `test:`) [ .pre-commit-config.yaml:37-53](). This is enforced via the `conventional-pre-commit` hook and a GitHub Action workflow [ .github/workflows/pre-commit.yml:47-59]().

## Running the Suite

### Local Execution
To run the CPU-only suite:
```bash
pytest -k cpu
```

To run all tests (including GPU integration, if hardware is available):
```bash
pytest
```

### Continuous Integration
The repository includes workflows for:
1.  **Linting**: Runs `pre-commit` on all files [ .github/workflows/pre-commit.yml:42-46]().
2.  **CPU Unit Tests**: Executes the `*_cpu.py` suite on every PR to `main`.

Sources: [ .pre-commit-config.yaml:1-53](), [ .github/workflows/pre-commit.yml:1-60](), [tests/test_train_cli_config_cpu.py:1-15]()

---

# Page: Packaging and Release

# Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [MANIFEST.in](MANIFEST.in)
- [RELEASE.md](RELEASE.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



AReno is distributed as a source-only Python package that compiles its high-performance CUDA extensions on the target machine during installation. This strategy ensures compatibility across various NVIDIA GPU architectures and CUDA toolkit versions without requiring the maintainers to ship a combinatorial explosion of pre-compiled wheels.

## Distribution Policy: sdist-only

AReno strictly follows a **Source Distribution (sdist) only** policy [RELEASE.md:15-15](). No binary wheels (`.whl`) are published to PyPI.

The rationale for this design is that `areno.accel` (the CUDA acceleration layer) must be compiled against the specific version of PyTorch and the CUDA Toolkit present on the user's system [RELEASE.md:75-77](). By shipping only the source, AReno allows `pip` to trigger a local build that matches the host's ABI and GPU capabilities.

To support this, the `MANIFEST.in` file explicitly includes all C++ and CUDA source files required for the build [MANIFEST.in:1-1]().

### Package Structure and Metadata
The package metadata is defined in `pyproject.toml`, which specifies the build system and dependencies:
*   **Build System**: Uses `setuptools` with the `build_meta` backend [pyproject.toml:1-3]().
*   **Dependencies**: Requires `torch>=2.6` and `flash-linear-attention>=0.2` as core requirements [pyproject.toml:40-41]().
*   **Optional Dependencies**: The `flash` extra provides `flash-attn>=2.7` for optimized attention backends [pyproject.toml:55-58]().
*   **Entry Points**: The `areno` command-line interface is mapped to `areno.cli.main:main` [pyproject.toml:89-90]().

**Sources:** [pyproject.toml:1-91](), [MANIFEST.in:1-1](), [RELEASE.md:15-15]()

## Version Synchronization

AReno uses a "Git Tag as Truth" model for versioning. The workflow ensures that the version string in the Python package remains in lockstep with Git release tags.

| Entity | Format | Example |
| :--- | :--- | :--- |
| **Git Tag** | `vMAJOR.MINOR.PATCH` | `v0.0.2` |
| **Package Version** | PEP 440 (no leading `v`) | `0.0.2` |

The release workflow [RELEASE.md:11-13]() automatically strips the leading `v` from the Git tag to populate the `version` field in `pyproject.toml` during the build process [.github/workflows/publish-pypi.yml:52-52]().

### Release Data Flow
The following diagram illustrates how a version travels from a developer's Git command to the final PyPI artifact.

**Release Version Propagation**
```mermaid
graph TD
    subgraph "Developer Environment"
        A["git tag vX.Y.Z"] --> B["git push origin vX.Y.Z"]
    end

    subgraph "GitHub Actions: publish-pypi.yml"
        B --> C["workflow_dispatch(tag='vX.Y.Z')"]
        C --> D["Validate Tag Format (regex 'v...')"]
        D --> E["Extract RELEASE_VERSION (strip 'v')"]
        E --> F["Rewrite pyproject.toml 'version'"]
        F --> G["python -m build --sdist"]
    end

    subgraph "PyPI"
        G --> H["areno-X.Y.Z.tar.gz"]
    end

    style D stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [.github/workflows/publish-pypi.yml:31-52](), [RELEASE.md:11-13]()

## Build Configuration and Environment Variables

The `setup.py` script manages the complex logic of detecting the environment and configuring the `CUDAExtension` build. It relies on several environment variables to control the build behavior.

### Key Environment Variables

*   **`ARENO_BUILD_EXT`**: Controls whether to build the CUDA extension. Defaults to `"1"`. Set to `"0"` for metadata-only installs or documentation builds [setup.py:22-24]().
*   **`TORCH_CUDA_ARCH_LIST`**: Specifies which NVIDIA GPU architectures to target (e.g., `8.0;8.6;9.0`). If not set, `setup.py` attempts to detect the architectures of currently visible GPUs [setup.py:126-147]().
*   **`MAX_JOBS`**: (Inherited from PyTorch's `BuildExtension`) Controls the number of parallel compilation jobs.

### Build Logic Flow
The build process performs several safety checks before invoking `nvcc`.

**Build Pre-flight and Extension Logic**
```mermaid
graph TD
    Start["setup.py execution"] --> IsMeta{"_metadata_only_command()?"}
    IsMeta -- "Yes" --> NoExt["Return empty ext_modules"]
    IsMeta -- "No" --> CheckEnv{"ARENO_BUILD_EXT == '0'?"}
    
    CheckEnv -- "Yes" --> NoExt
    CheckEnv -- "No" --> CheckPlatform["_check_supported_build_platform()"]
    
    CheckPlatform --> ReqTorch["_require_torch()"]
    ReqTorch --> CheckTorchVer["_check_torch_version() >= 2.6"]
    CheckTorchVer --> CheckCUDA["_check_cuda_torch()"]
    
    CheckCUDA --> SetArch["_set_default_cuda_arch_list()"]
    SetArch --> FindNVCC["Locate nvcc via CUDA_HOME"]
    
    FindNVCC --> Build["Define CUDAExtension('areno.accel._areno_accel')"]
```

**Sources:** [setup.py:19-76](), [setup.py:126-155]()

## The `publish-pypi` Workflow

The GitHub Actions workflow [.github/workflows/publish-pypi.yml]() automates the release process to ensure consistency.

1.  **Tag Validation**: Verifies the tag follows the `v*` pattern [line 39]().
2.  **Reachability Check**: Ensures the tag is reachable from the `main` branch to prevent releasing unmerged experimental code [lines 47-50]().
3.  **Metadata Injection**: Dynamically updates `pyproject.toml` with the version derived from the tag [lines 71-77]().
4.  **Sdist Build**: Executes `python -m build --sdist` while explicitly setting `ARENO_BUILD_EXT=0` [lines 80-84](). This ensures the source distribution itself does not attempt to compile CUDA kernels on the GitHub runner.
5.  **Verification**: Runs `twine check` on the resulting `.tar.gz` [line 89]().
6.  **Publication**: Uploads the artifact to PyPI using a secure token [lines 91-95]().

### Compilation of `areno_accel`
The `areno.accel._areno_accel` extension includes a variety of performance-critical kernels. The `setup.py` maps the following source files to the extension:
*   **Core**: `extension.cpp` [line 59]()
*   **Ops**: `activation.cu`, `attention.cu`, `linear.cu`, `normalization.cu` [lines 60-67]()
*   **MoE**: `moe_align_kernel.cu`, `moe_permute.cu`, `router.cu` [lines 65-68]()
*   **Utils**: `embedding.cu`, `topk.cu`, `conv.cu` [lines 63-69]()

**Sources:** [.github/workflows/publish-pypi.yml:1-96](), [setup.py:55-75]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [areno/accel/_extension.py](areno/accel/_extension.py)
- [areno/api/advantages.py](areno/api/advantages.py)
- [areno/api/algorithms.py](areno/api/algorithms.py)
- [areno/api/openai_chat.py](areno/api/openai_chat.py)
- [areno/api/tool_call_parser.py](areno/api/tool_call_parser.py)
- [areno/cli/train.py](areno/cli/train.py)
- [areno/engine/protocol.py](areno/engine/protocol.py)
- [areno/engine/runtime/rollout.py](areno/engine/runtime/rollout.py)
- [docs/index.rst](docs/index.rst)
- [tests/test_agentic_cpu.py](tests/test_agentic_cpu.py)
- [tests/test_config_data_cpu.py](tests/test_config_data_cpu.py)
- [tests/test_protocol_cpu.py](tests/test_protocol_cpu.py)
- [tests/test_runtime_utils_cpu.py](tests/test_runtime_utils_cpu.py)
- [tests/test_setup_guardrails_cpu.py](tests/test_setup_guardrails_cpu.py)
- [tests/test_train_cli_config_cpu.py](tests/test_train_cli_config_cpu.py)

</details>



This page defines the technical terms, abbreviations, and domain-specific concepts used throughout the AReno codebase. It serves as a bridge between the reinforcement learning (RL) domain and the specific implementation details of the AReno engine.

## Core Concepts & Terms

### Agentic Rollout
The process of generating trajectories where the model acts as an agent, potentially interacting with external tools or environments via a local OpenAI-compatible proxy. Unlike standard LLM generation, agentic rollouts capture multi-turn interactions, tool calls, and tool responses to form a complete training trajectory.
*   **Implementation**: Managed by `RolloutSession` in [areno/api/agentic.py:31-31]().
*   **Data Flow**: `AgentBatch` expands prompt records [tests/test_agentic_cpu.py:34-35]() into samples that are processed through the `areno serve` proxy.

### Algorithm Registry
A central registry that maps algorithm names (e.g., `gspo`, `grpo`, `ppo`) to their specific `AlgorithmSpec`. This specification defines the trainer class, the default loss function, and whether the algorithm requires a rollout phase.
*   **Implementation**: [areno/api/algorithms.py:24-24]().
*   **Usage**: The CLI uses `get_algorithm` to resolve the requested `--algo` flag [areno/cli/train.py:24-24]().

### areno_accel
The compiled C++/CUDA extension containing fused kernels for high-performance training and inference. It is lazily loaded to allow Python-only tasks (like documentation generation or CPU testing) to run without a GPU.
*   **Implementation**: [areno/accel/_extension.py:1-41]().
*   **Kernels**: Includes fused activations, RMSNorm, and MoE routing [docs/index.rst:149-150]().

### Attention Backend
AReno supports two primary backends for attention:
1.  **Flash**: High-throughput training/inference using `flash-attn`. Default for Ampere+ GPUs.
2.  **Native**: A PyTorch-native fallback for unsupported hardware (e.g., Turing T4) or specific model dimensions (e.g., large head dims) [tests/test_config_data_cpu.py:104-120]().
*   **Implementation**: Selected via `RuntimeConfig` [tests/test_config_data_cpu.py:20-20]().

### Data Pack
A dictionary-like structure containing batched tensors (input IDs, labels, masks) used during the training step. AReno provides utilities to shard these packs across Data Parallel (DP) ranks.
*   **Implementation**: Sharded via `split_data_pack_by_dp` [tests/test_runtime_utils_cpu.py:51-65]().

### DP (Data Parallelism)
A distributed training strategy where the model is replicated across multiple GPU groups, and each group processes a different shard of the data. AReno calculates `dp_size` as `world_size / tp_size` [tests/test_config_data_cpu.py:88-94]().

### TP (Tensor Parallelism)
A strategy where individual model layers (e.g., Linear, Attention) are sharded across multiple GPUs within a node. AReno uses a `TPCluster` protocol for orchestration.
*   **Implementation**: Validated in `ModelConfig.validate_tp` [tests/test_config_data_cpu.py:46-51]().

---

## Natural Language to Code Mapping

The following diagrams bridge the gap between high-level system concepts and the actual code entities.

### Training Loop Orchestration
This diagram shows how CLI options flow into the API and eventually trigger Engine operations.

```mermaid
graph TD
    subgraph "CLI Space (areno/cli/)"
        A["'areno train' command"] --> B["_trainer_config_from_options()"]
    end

    subgraph "API Space (areno/api/)"
        B -- "TrainerConfig" --> C["Trainer class"]
        C --> D["AlgorithmSpec (Registry)"]
        D -- "selects" --> E["xxx_loss_fn"]
    end

    subgraph "Engine Space (areno/engine/)"
        C -- "calls" --> F["ArenoEngine"]
        F -- "manages" --> G["TPCluster / Workers"]
        F -- "executes" --> H["train_step()"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-width:2px
```
**Sources**: [areno/cli/train.py:160-161](), [areno/api/algorithms.py:24-24](), [areno/api/trainer.py:127-128]().

### Agentic Rollout Data Flow
This diagram maps the lifecycle of an agentic interaction from messages to training tokens.

```mermaid
graph LR
    subgraph "Input"
        M["OpenAI Messages"]
    end

    subgraph "Normalization (areno/api/openai_chat.py)"
        M --> N["normalize_messages()"]
        N --> P["messages_to_prompt_tokens()"]
    end

    subgraph "Rollout (areno/api/agentic.py)"
        P --> RS["RolloutSession"]
        RS --> AT["AgentTrajectoryTurn"]
    end

    subgraph "Training Preparation"
        AT --> TR["_train_rows_from_samples()"]
        TR --> TK["Token Rows / Loss Masks"]
    end
```
**Sources**: [areno/api/openai_chat.py:14-15](), [areno/api/agentic.py:31-31](), [tests/test_agentic_cpu.py:75-82]().

---

## Technical Abbreviations Table

| Abbreviation | Full Term | Context in AReno | Code Pointer |
| :--- | :--- | :--- | :--- |
| **SFT** | Supervised Fine-Tuning | Standard NLL loss on prompt-response pairs. | [areno/cli/train.py:1-1]() |
| **DPO** | Direct Preference Optimization | Pairwise preference training without a reward model. | [areno/api/trainer_config.py:27-27]() |
| **GSPO** | Grouped Sequence Policy Optimization | Sequence-level clipped policy gradient (variant of RLVR). | [areno/cli/train.py:105-105]() |
| **GRPO** | Grouped Relative Policy Optimization | Token-level clipped policy gradient with group relative rewards. | [areno/cli/train.py:106-106]() |
| **PPO** | Proximal Policy Optimization | Actor-critic RL algorithm using clipped surrogate loss. | [areno/api/trainer_config.py:29-29]() |
| **KV Cache** | Key-Value Cache | Memory management for inference/rollout tokens. | [tests/test_config_data_cpu.py:79-80]() |
| **TP** | Tensor Parallel | Sharding weights across GPUs (intra-op parallelism). | [areno/engine/config.py:84-84]() |
| **DP** | Data Parallel | Replicating model across GPUs (inter-op parallelism). | [areno/engine/runtime/common.py:17-18]() |

**Sources**: [areno/cli/train.py:1-12](), [areno/api/trainer_config.py:7-15](), [tests/test_config_data_cpu.py:79-94]().

---

## Implementation Details

### Loss Mask Policy
Determines which tokens in a trajectory contribute to the loss calculation. In agentic RL, this is crucial for deciding whether to train on tool calls or only on the final assistant response.
*   **Class**: `LossMaskPolicy` in `areno.api.agentic`.
*   **Behavior**: Can mask `assistant_tool_calls` [tests/test_agentic_cpu.py:60-60]().
*   **Logic**: Uses `_tool_call_loss_mask` to stop masking before tool response sentinels [tests/test_agentic_cpu.py:85-92]().

### Tool Call Parsers
Model-specific logic to extract structured tool calls from raw text generated during rollout.
*   **Protocol**: `ToolCallParser` [areno/api/tool_call_parser.py:27-27]().
*   **Inference**: `infer_tool_call_parser_name` looks at the model path and `chat_template` [areno/api/tool_call_parser.py:52-72]().
*   **Supported**: `Gemma4`, `Qwen`, `MiniCPM`, and a generic `Json` parser [areno/api/tool_call_parser.py:75-164]().

**Sources**: [areno/api/agentic.py:30-31](), [areno/api/tool_call_parser.py:1-164]().