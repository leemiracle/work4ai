<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/pith-train · page 1 PithTrain Overview · fetched 2026-11-18 -->

# PithTrain Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-memory-prints/SKILL.md](.claude/skills/add-memory-prints/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)
- [pyproject.toml](pyproject.toml)

</details>



PithTrain is a compact, agent-native training framework specifically designed for Mixture-of-Experts (MoE) language models. It is built to deliver production-grade performance—including 4D parallelism, compute-communication overlap, and FP8 training—within a codebase of approximately 11,000 lines of Python [README.md:18-19]().

The project prioritizes **local readability** over complex abstractions. It avoids plugin registries and heavy indirection, making the codebase easily navigable for both human developers and AI coding agents [docs/architecture.md:7-13]().

## Design Philosophy

PithTrain is guided by four core principles:
1.  **Compact over Comprehensive:** Focuses on the smallest change that solves a problem rather than broad feature coverage [CONTRIBUTING.md:19-22]().
2.  **Python-native:** Uses Python DSLs like Triton for custom kernels and wraps external libraries (DeepGEMM, FlashAttention) in thin Python operators [CONTRIBUTING.md:24-28]().
3.  **Minimal Implicit Indirection:** Code behavior is discoverable by direct reading; for example, each model is a self-contained file [CONTRIBUTING.md:30-36]().
4.  **Agent-Native Skills:** Ships with dedicated "skills" (found in `.claude/skills/`) to automate recurring developer tasks like memory profiling or adding new models [README.md:18-19](), [CONTRIBUTING.md:38-41]().

## System Architecture

PithTrain is structured into three distinct layers that bridge high-level training tasks down to hardware-optimized operators.

### The Three-Layer Stack

| Layer | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Application** | End-to-end workflows and entry points | `pithtrain.tasks.pretrain_lm`, `pithtrain.tasks.tokenize_corpus` |
| **Engine** | Pipeline scheduling, model protocols, and distributed infra | `DualPipeV`, `ModelProtocol`, `DistributedCtx` |
| **Operator** | Fused Triton kernels and library-backed ops | `deepgemm_fp8_quantize`, `ring_attention`, `ep_dispatch` |

Sources: [docs/architecture.md:29-37](), [docs/architecture.md:46-54]()

### Code Entity Mapping

The following diagram illustrates how high-level system concepts map to specific classes and modules within the `pithtrain/` directory.

**System Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Application Layer"
        TaskPretrain["tasks/pretrain_lm.py"]
        TaskTokenize["tasks/tokenize_corpus.py"]
    end

    subgraph "Engine Layer"
        Scheduler["dualpipe/dualpipev.py: DualPipeV"]
        ModelIntf["models/interface.py: ModelProtocol"]
        DistCtx["modules/distributed.py: DistributedCtx"]
        LayerFact["layers/factory.py: ModelImplMode"]
    end

    subgraph "Operator Layer"
        RingAttn["operators/ring_attention.py"]
        EP["operators/ep_dispatch.py"]
        FP8["operators/deepgemm_fp8_quantize.py"]
    end

    TaskPretrain --> Scheduler
    Scheduler --> ModelIntf
    ModelIntf --> LayerFact
    LayerFact --> EP
    DistCtx -.-> Scheduler
```
Sources: [docs/architecture.md:46-54](), [CLAUDE.md:76-117]()

## The 5-Stage Pipeline Concept

The central innovation in PithTrain is the decomposition of a transformer decoder layer into five stages. This split allows the **DualPipeV** engine to overlap computation with expert-parallel communication [docs/architecture.md:61-66]().

**Decoder Layer Stage Decomposition**
```mermaid
sequenceDiagram
    participant CS as Compute Stream
    participant COMM as Communication Stream (NCCL)

    CS->>CS: "Stage 1: Attention & Routing (forward_attn)"
    Note over CS, COMM: Overlap Window
    COMM->>COMM: "Stage 2: Dispatch (All-to-All)"
    CS->>CS: "Stage 3: MLP / Expert Computation (forward_mlp)"
    Note over CS, COMM: Overlap Window
    COMM->>COMM: "Stage 4: Combine (All-to-All)"
    CS->>CS: "Stage 5: Aggregate & Residual (forward_aggregate)"
```
Sources: [docs/architecture.md:68-78](), [pithtrain/models/interface.py:85-93]()

## Supported Models & Hardware

PithTrain requires **NVIDIA Hopper (SM90)** or **Blackwell (SM100)** GPUs and **CUDA >= 13.0** [README.md:22]().

| Model | Total Params | Active Params | Implementation |
| :--- | :--- | :--- | :--- |
| **DeepSeek-V2-Lite** | ~16B | ~2.4B | `pithtrain/models/deepseek_v2_lite.py` |
| **Qwen3-30B-A3B** | ~30B | ~3B | `pithtrain/models/qwen3_moe.py` |
| **GPT-OSS-20B/120B** | 21B / 117B | 3.6B / 5B | `pithtrain/models/gpt_oss.py` |

Sources: [docs/user-guide.md:37-43](), [CLAUDE.md:103-105]()

## Key Subsystems

*   **DualPipeV Engine:** A V-shaped pipeline scheduler that achieves near-zero bubble overhead by overlapping forward and backward passes across ranks [CLAUDE.md:76-93]().
*   **4D Parallelism:** Composes Pipeline (PP), Data (FSDP2), Context (CP), and Expert (EP) parallelism into a unified device mesh [CLAUDE.md:99-101]().
*   **FP8 Training:** High-performance training path using `deep-gemm` and custom Triton kernels for block-wise scaling [CLAUDE.md:95-97]().
*   **Configuration System:** Uses a `SlottedDefault` base class and a `Cfg`/`Ctx` pattern to manage complex training hyperparameters [CLAUDE.md:120-122]().

## Next Steps

To begin using or developing with PithTrain, refer to the following child pages:

*   **[Getting Started](#1.1)**: Installation, environment setup with `uv`, and running your first training job.
*   **[Configuration System (Cfg / Ctx Pattern)](#1.2)**: Deep dive into how PithTrain handles hierarchical configurations and runtime contexts.

---

