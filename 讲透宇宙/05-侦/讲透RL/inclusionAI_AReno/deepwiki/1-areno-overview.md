<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AReno · page 1 AReno Overview · fetched 2026-11-13 -->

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

