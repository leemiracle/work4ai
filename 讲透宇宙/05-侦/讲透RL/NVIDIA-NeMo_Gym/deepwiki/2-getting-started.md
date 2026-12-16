<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/versions/latest/pages/about/architecture.mdx](fern/versions/latest/pages/about/architecture.mdx)
- [fern/versions/latest/pages/about/concepts/environments.mdx](fern/versions/latest/pages/about/concepts/environments.mdx)
- [fern/versions/latest/pages/about/concepts/evaluation.mdx](fern/versions/latest/pages/about/concepts/evaluation.mdx)
- [fern/versions/latest/pages/about/concepts/index.mdx](fern/versions/latest/pages/about/concepts/index.mdx)
- [fern/versions/latest/pages/contribute/index.mdx](fern/versions/latest/pages/contribute/index.mdx)
- [fern/versions/latest/pages/data/index.mdx](fern/versions/latest/pages/data/index.mdx)
- [fern/versions/latest/pages/environment-tutorials/real-world-environment/generating-training-data.mdx](fern/versions/latest/pages/environment-tutorials/real-world-environment/generating-training-data.mdx)
- [fern/versions/latest/pages/get-started/installation.mdx](fern/versions/latest/pages/get-started/installation.mdx)
- [fern/versions/latest/pages/get-started/prerequisites.mdx](fern/versions/latest/pages/get-started/prerequisites.mdx)
- [fern/versions/latest/pages/get-started/quickstart.mdx](fern/versions/latest/pages/get-started/quickstart.mdx)
- [fern/versions/latest/pages/reference/rl-framework-compatibility.mdx](fern/versions/latest/pages/reference/rl-framework-compatibility.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/about-workplace-assistant.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/about-workplace-assistant.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/index.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/index.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/multi-node-training.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/multi-node-training.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/setup.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/setup.mdx)
- [fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/single-node-training.mdx](fern/versions/latest/pages/training-tutorials/nemo-rl-grpo/single-node-training.mdx)
- [fern/versions/latest/pages/training-tutorials/offline-training-w-rollouts.mdx](fern/versions/latest/pages/training-tutorials/offline-training-w-rollouts.mdx)
- [fern/versions/v0.3.0/pages/get-started/installation.mdx](fern/versions/v0.3.0/pages/get-started/installation.mdx)
- [fern/versions/v0.3.0/pages/reference/cli-commands.mdx](fern/versions/v0.3.0/pages/reference/cli-commands.mdx)
- [fern/versions/v0.3.0/pages/reference/rl-framework-compatibility.mdx](fern/versions/v0.3.0/pages/reference/rl-framework-compatibility.mdx)
- [fern/versions/v0.3.0/pages/training-tutorials/nemo-rl-grpo/multi-node-training.mdx](fern/versions/v0.3.0/pages/training-tutorials/nemo-rl-grpo/multi-node-training.mdx)
- [fern/versions/v0.3.0/pages/training-tutorials/nemo-rl-grpo/setup.mdx](fern/versions/v0.3.0/pages/training-tutorials/nemo-rl-grpo/setup.mdx)

</details>



This parent page provides a practical onboarding path for NeMo Gym: installing requirements, running your first agent evaluation via the `gym` CLI, and understanding task structures. NeMo Gym implements environments as composable FastAPI server components communicating over async HTTP, separating agent harnesses, model inference, resources, and episode orchestration [fern/versions/latest/pages/about/architecture.mdx:15-26]().

For conceptual background on NeMo Gym's architecture and terminology, see [Overview](#1). For detailed configuration and reference, see [Configuration System](#3.2).

---

## Onboarding and Component Architecture

The following diagram maps high-level onboarding phases to the underlying system components and script entrypoints.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Install[""Installation & Setup""]
        Eval[""First Evaluation""]
        Tasks[""Task Data & Environments""]
    end

    subgraph "CodeEntitySpace"
        Pyproject[""pyproject.toml & uv.lock""]
        CliRun[""gym.cli:RunConfig & gym env start""]
        RolloutCol[""nemo_gym.rollout_collection:RolloutCollectionHelper""]
        ResServer[""nemo_gym.base_resources_server""]
    end

    Install --> Pyproject
    Eval --> CliRun
    CliRun --> RolloutCol
    Tasks --> ResServer
```

**Diagram: Natural Language to Code Entity Mapping for Onboarding**

Sources: [fern/versions/latest/pages/get-started/installation.mdx:1-43](), [fern/versions/latest/pages/get-started/quickstart.mdx:15-81]()

---

## 2.1 Installation and Setup

Installing NeMo Gym requires Python 3.13.14 and leverages `uv` for dependency management [fern/versions/latest/pages/get-started/installation.mdx:7-25](). You can install via PyPI (`nemo-gym`), clone from Git using `uv sync --locked`, or run pre-built NGC containers (`nvcr.io/nvidia/nemo-gym`) [fern/versions/latest/pages/get-started/installation.mdx:11-62](). Repository-managed servers maintain individual `pyproject.toml` and `uv.lock` files to isolate component dependencies [fern/versions/latest/pages/get-started/installation.mdx:137-142]().

For details, see [Installation and Setup](#2.1).

Sources: [fern/versions/latest/pages/get-started/installation.mdx:1-177]()

---

## 2.2 Running Your First Evaluation

The quickstart workflow involves configuring your model credentials in an `env.yaml` file, starting local server components with `gym env start`, and executing rollouts using `gym eval run` [fern/versions/latest/pages/get-started/quickstart.mdx:15-64](). This exercises the `simple_agent` harness against example environments like `mcqa`, producing materialized inputs, rollout records, and aggregate metrics [fern/versions/latest/pages/get-started/quickstart.mdx:31-81]().

For details, see [Running Your First Evaluation](#2.2).

Sources: [fern/versions/latest/pages/get-started/quickstart.mdx:1-151]()

---

## Evaluation Pipeline and Server Orchestration

The following diagram illustrates how the CLI and evaluation runner interact with server processes during rollout collection.

```mermaid
graph LR
    subgraph "ExecutionPipeline"
        CLI[""gym eval run""] --> Helper[""RolloutCollectionHelper""]
        Helper --> EnvServ[""Environment Server""]
        EnvServ --> AgentServ[""Agent Server""]
        AgentServ --> ModelServ[""Model Server""]
        EnvServ --> ResServ[""Resources Server""]
    end
```

**Diagram: Evaluation Pipeline and Component Interactions**

Sources: [fern/versions/latest/pages/about/architecture.mdx:46-77](), [fern/versions/latest/pages/get-started/quickstart.mdx:29-81]()

---

## 2.3 Task Folders and Example Environments

NeMo Gym consumes tasks in two primary formats: JSONL dataset rows paired with a Resources Server (ideal for math, tool-calling, and instruction following), or Harbor-compatible task folders containing `instruction.md`, an `environment/Dockerfile`, `tests/`, and `task.toml` (ideal for isolated coding and terminal tasks) [fern/versions/latest/pages/data/index.mdx:7-20]().

For details, see [Task Folders and Example Environments](#2.3).

Sources: [fern/versions/latest/pages/data/index.mdx:1-26](), [fern/versions/latest/pages/about/architecture.mdx:15-26]()

---

## Next Steps

Follow the child pages in order to complete your onboarding and evaluation setup:

1. **[Installation and Setup](#2.1)** — Install NeMo Gym and verify system dependencies.
2. **[Running Your First Evaluation](#2.2)** — Run your first agent evaluation and inspect output metrics.
3. **[Task Folders and Example Environments](#2.3)** — Explore built-in environments and Harbor task folder formats.

Sources: [fern/versions/latest/pages/get-started/installation.mdx:113-135](), [fern/versions/latest/pages/get-started/quickstart.mdx:91-123]()

---

