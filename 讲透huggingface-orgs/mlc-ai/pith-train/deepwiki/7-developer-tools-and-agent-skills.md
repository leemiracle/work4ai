<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/pith-train · page 7 Developer Tools and Agent Skills · fetched 2026-11-18 -->

# Developer Tools and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-memory-prints/SKILL.md](.claude/skills/add-memory-prints/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)

</details>



This section provides an overview of the tooling ecosystem surrounding PithTrain. To maintain a high-performance, overlapped pipeline architecture like DualPipeV, the framework provides a suite of tools for memory simulation, performance profiling, and an agent-native workflow system called **Skills**.

The developer tools are designed to bridge the gap between theoretical model configurations and actual hardware execution, ensuring that models fit in memory and utilize GPU compute/communication streams efficiently.

## Memory Estimator

The **Memory Estimator** is a static analysis tool used to predict peak memory usage for a given model and parallelism mesh before launching a training run. It simulates the **8-step DualPipeV schedule** to account for activation storage, weight sharding, and the specific memory overheads of Mixture-of-Experts (MoE) layers.

*   **Core Logic**: Simulates `DualPipeV.step()` to track the lifecycle of `IntermediateTensors`.
*   **MoE Accounting**: Accounts for token deduplication (`m_dedup`), received tokens (`m_recv`), and scattered tokens (`m_scattered`) during expert dispatch.
*   **Reporting**: Provides a categorized breakdown (Weights, Gradients, Optimizer State, Activations) and flags the status as `OK`, `TIGHT`, or `OOM`.

For details, see [Memory Estimator](#7.1).

### Memory Estimation Flow
The diagram below shows how the estimator uses code-defined protocols and schedules to calculate memory.

**Diagram: Memory Estimation Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Will Qwen3-30B fit on 8xH100?'"]
    end

    subgraph "Code Entity Space"
        ME["python -m tools.memory_estimator"]
        MPP["ModelMemoryProfile [tools/memory_estimator.py]"]
        AE["ActivationEstimator [tools/memory_estimator.py]"]
        SS["ScheduleSimulator [tools/memory_estimator.py]"]
        DPV["DualPipeV.step() logic [pithtrain/dualpipe/dualpipev.py]"]
    end

    UserReq --> ME
    ME --> MPP
    MPP --> AE
    MPP --> SS
    SS -.->|Simulates| DPV
    AE -.->|References| MPP
```
Sources: [pithtrain/dualpipe/dualpipev.py:100-150](), [tools/memory_estimator.py:1-500]()

---

## Profiling and Benchmarking

PithTrain includes specialized tools for capturing and analyzing **Nsight Systems (nsys)** profiles. Because the framework relies on compute-communication overlap, profiling is focused on verifying that `comm_stream` operations (like Dispatch/Combine) are successfully hidden behind `comp_stream` operations (like Attention/MLP).

*   **Capture**: Automated via `launch_capture.sh` and `capture.py`, using the `cudaProfilerApi` to target specific training steps.
*   **Analysis**: Post-processing scripts classify CUDA streams, compute overlap percentages, and identify bottlenecks in the 5-stage pipeline.
*   **Benchmarks**: Standalone scripts for testing **Ring Attention** (Context Parallelism) and **DeepGEMM FP8** kernels to ensure operator-level performance.

For details, see [Profiling and Benchmarking](#7.2).

Sources: [pithtrain/dualpipe/overlap.py:10-100](), [CLAUDE.md:45-51]()

---

## Agent Skills Reference

PithTrain is designed to be **agent-native**. It includes a `.claude/skills/` directory containing a workflow system that allows AI agents (like Claude Code) to perform complex engineering tasks autonomously. Each "skill" consists of a `SKILL.md` specification and supporting scripts.

### Key Skills
*   **`add-new-model`**: A protocol-driven workflow for implementing `ModelProtocol` and `DecoderLayerProtocol` for new architectures.
*   **`validate-correctness`**: Compares the distributed `DualPipeV` output against a single-GPU `reference_forward` implementation.
*   **`estimate-memory`**: Wraps the memory estimator for rapid iteration on parallelism configurations.
*   **`add-memory-prints`**: Instruments the codebase with `_mem_gb()` and `_SavedTensorsProfiler` to debug OOM issues in real-time.

For details, see [Agent Skills Reference](#7.3).

### Agent-to-Code Mapping
This diagram illustrates how agent skills map natural language intents to specific codebase operations.

**Diagram: Agent Skill Execution Workflow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Intent["'Instrument memory for Qwen3'"]
    end

    subgraph "Agent Skill Space"
        Skill[".claude/skills/add-memory-prints/SKILL.md"]
    end

    subgraph "Code Entity Space"
        DPV_Mod["pithtrain/dualpipe/dualpipev.py"]
        MOD_Mod["pithtrain/dualpipe/modeling.py"]
        LMem["_lmem() helper"]
        STP["_SavedTensorsProfiler class"]
    end

    Intent --> Skill
    Skill -->|Instruments| DPV_Mod
    Skill -->|Instruments| MOD_Mod
    MOD_Mod --> LMem
    MOD_Mod --> STP
```
Sources: [.claude/skills/add-memory-prints/SKILL.md:1-155](), [pithtrain/models/interface.py:1-106]()

---

## Tooling Summary Table

| Category | Tool / Skill | Primary File(s) | Purpose |
| :--- | :--- | :--- | :--- |
| **Memory** | `memory_estimator` | [tools/memory_estimator.py]() | Predict peak GiB for (PP, DP, CP, EP) meshes. |
| **Memory** | `add-memory-prints` | [.claude/skills/add-memory-prints/SKILL.md]() | Inject live memory logging into `DualPipeV`. |
| **Profiling** | `capture-nsys-profile` | [.claude/skills/capture-nsys-profile/SKILL.md]() | Automate Nsight Systems trace generation. |
| **Profiling** | `analyze-nsys-profile` | [.claude/skills/analyze-nsys-profile/SKILL.md]() | Calculate compute/comm overlap ratios. |
| **Models** | `add-new-model` | [.claude/skills/add-new-model/SKILL.md]() | Guide implementation of `ModelProtocol`. |
| **Testing** | `validate-correctness` | [.claude/skills/validate-correctness/SKILL.md]() | Compare distributed vs. reference gradients. |

Sources: [CLAUDE.md:68-73](), [docs/architecture.md:45-54](), [.claude/skills/add-memory-prints/SKILL.md:38-133]()

---

