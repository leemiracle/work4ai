<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-mint · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [pyproject.toml](pyproject.toml)

</details>



`verl-mint` is the commercial open-source edition of the [MinT](https://mint-console.macaron.xin/) training runtime, built in collaboration with [veRL](https://github.com/verl-project/verl) [README.md:16-22](). It provides a high-performance, API-driven execution layer for Large Language Model (LLM) training and Reinforcement Learning (RL) workloads.

The project allows teams to run MinT-style workflows—including session management, checkpointing, and experience collection—on their own infrastructure (GPUs, Ray clusters, or local machines) while maintaining compatibility with the MinT SDK [README.md:18-20]().

### Purpose and Scope
The primary goal of `verl-mint` is to bridge the gap between high-level training mental models (sessions, futures, samplers) and low-level distributed execution engines like veRL and Ray [README.md:162-163](). It exposes a FastAPI-based control plane that manages the lifecycle of training sessions and delegates heavy computation to specialized backends [README.md:161-163]().

### High-Level Architecture
The system is organized into a layered architecture that transitions from a RESTful API boundary down to distributed execution on a Ray cluster.

#### System Flow: API to Execution
The following diagram illustrates how a client request traverses the system layers to reach the execution backends.

**Request Flow Architecture**
```mermaid
graph TD
    subgraph "Client Space"
        SDK["MinT SDK (mindlab-toolkit)"]
    end

    subgraph "FastAPI Application Layer"
        APP["app.py (FastAPI)"]
        FS["InMemoryFutureStore"]
    end

    subgraph "Core Service Layer"
        MS["MintService"]
        BR["BackendRouter"]
    end

    subgraph "Backend Implementation Layer"
        VB["VerlTrainingBackend"]
        QB["QwenSFTTrainingBackend"]
        FB["FakeTrainingBackend"]
    end

    SDK -- "HTTP REST" --> APP
    APP -- "calls" --> MS
    MS -- "delegates" --> BR
    BR -- "routes to" --> VB
    BR -- "routes to" --> QB
    BR -- "routes to" --> FB
    APP -- "polls status" --> FS
```
**Sources:** [README.md:161-163](), [pyproject.toml:38-43](), [README.md:20-22]()

### Major Subsystems

#### 1. Getting Started
The project uses `uv` for dependency management and defines several optional dependency groups (extras) such as `ray`, `server`, and `smoke` to tailor the environment for different roles (e.g., API node vs. compute worker) [pyproject.toml:40-73](). The primary entry point for the service is the `verl-mint serve` CLI command [pyproject.toml:37-38]().

For details, see [Getting Started](#1.1).

#### 2. FastAPI Application Layer
The application layer, centered in `app.py`, provides the HTTP interface. It handles asynchronous task management through an `InMemoryFutureStore`, allowing long-running training operations to return a `request_id` immediately while the client polls for results [README.md:166-173]().

For details, see [FastAPI Application Layer](#3).

#### 3. Core Service Layer
This layer contains the business logic for managing training and inference. The `MintService` orchestrates sub-services like `TrainingService` and `RolloutService`, while the `BackendRouter` maintains the registry of active sessions and ensures requests are routed to the correct backend instance [README.md:161-163]().

For details, see [Core Service Layer](#2).

#### 4. Backend Implementations
`verl-mint` supports multiple backends to accommodate different use cases:
*   **veRL Backend:** The recommended path for model-backed distributed training using Ray [README.md:162-163]().
*   **Qwen SFT Backend:** A local PyTorch-based backend for diagnostic SFT and DPO paths [README.md:86-91]().
*   **Fake Backend:** A lightweight backend used for contract validation and testing [README.md:79-84]().

For details, see [Backend Implementations](#4).

#### 5. Model Registry and Storage
The system includes a centralized `ModelConfig` registry that defines parallelism strategies (TP/PP/DP) for supported models like Qwen [README.md:34-41](). Artifact management is handled via a `LocalStorageRepo` that supports specialized URI schemes like `mint://` and `repo://` for referencing checkpoints across shared filesystems [README.md:62-63]().

For details, see [Model Registry and Storage](#5).

### Support Matrix

| Category | Supported Features |
| :--- | :--- |
| **Algorithms** | SFT (LoRA), GRPO (Group Relative Policy Optimization), DPO (Planned) [README.md:28-32]() |
| **Models** | Qwen series (0.6B, 4B, 30B validated) [README.md:36-41]() |
| **Execution** | Local (Single GPU/CPU), Distributed (Ray + veRL) [README.md:154-158]() |

**Sources:** [README.md:24-42](), [pyproject.toml:5-28]()

---

