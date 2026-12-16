<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 8 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [program.md](program.md)
- [train.py](train.py)

</details>



This page covers advanced usage patterns, customization strategies, and system extension techniques for the `autoresearch` framework. It serves as a high-level entry point for users looking to push the system beyond its default configuration.

---

## 8.1. Modifying train.py Effectively

The `autoresearch` system maintains a strict boundary between **mutable** and **immutable** components. The agent is permitted to modify only `train.py`, while `prepare.py` and the core system constants remain fixed to ensure fair evaluation.

### Code Modification Boundaries

The following diagram illustrates the relationship between the mutable agent space and the immutable infrastructure.

**Diagram: System Mutability and Code Entity Relationships**
```mermaid
graph TB
    subgraph "Mutable: train.py"
        ["Model Architecture<br/>train.py:32-293"] -- "Defines" --> GPTConfig["GPTConfig dataclass<br/>train.py:32-40"]
        GPTClass["GPT class<br/>train.py:124-293"] -- "Uses" --> Attn["CausalSelfAttention<br/>train.py:61-96"]
        
        ["Optimizer Setup<br/>train.py:357-428"] -- "Uses" --> MuonAdamW["MuonAdamW class<br/>train.py:357"]
        
        TrainLoop["Training Loop<br/>train.py:544-606"] -- "Controls" --> Hyperparams["Hyperparameters<br/>train.py:430-452"]
    end
    
    subgraph "Immutable: prepare.py & Environment"
        Constants["Fixed Constants<br/>MAX_SEQ_LEN, TIME_BUDGET<br/>prepare.py:24-29"]
        EvalHarness["evaluate_bpb()<br/>prepare.py:330-358"]
        Deps["pyproject.toml<br/>Locked Dependencies"]
    end
    
    TrainLoop -.->|"imports"| Constants
    TrainLoop -.->|"calls"| EvalHarness
    GPTClass -.->|"constrained by"| Constants
    MuonAdamW -.->|"limited by"| Deps
```
**Sources:** [README.md:13-15](), [train.py:32-40](), [train.py:544-606](), [prepare.py:24-29]()

For a deep dive into modification strategies, see [Modifying train.py Effectively](#8.1).

---

## 8.2. Simplicity Criterion

The simplicity criterion is a core philosophical constraint that prevents the agent from introducing "spaghetti code" for marginal gains. It forces a trade-off between raw performance (`val_bpb`) and code maintainability.

**Decision Matrix: Complexity vs. Performance**

| Performance Change | Complexity Change | Decision | Rationale |
| :--- | :--- | :--- | :--- |
| Significant Improvement | Added Complexity | **Keep** | Large gains justify architectural cost |
| Minor Improvement | Significant Complexity | **Discard** | "Hacky" code is not worth 0.001 BPB |
| Neutral / Minor Loss | Significant Simplification | **Keep** | Deleting code is a "simplification win" |

For detailed examples of how the agent weighs these factors, see [Simplicity Criterion](#8.2).
**Sources:** [program.md:37]()

---

## 8.3. Custom Research Programs

The `program.md` file acts as the "Research Org Code." By modifying this file, humans can redirect the autonomous swarm toward different research objectives, such as memory efficiency, throughput optimization, or alternative architectural paradigms.

**Diagram: Mapping Program Instructions to Code Execution**
```mermaid
graph LR
    subgraph "Natural Language Space (program.md)"
        Instruction["'Modify train.py'<br/>program.md:26"]
        MetricGoal["'Lowest val_bpb'<br/>program.md:33"]
        LoopLogic["'LOOP FOREVER'<br/>program.md:94"]
    end

    subgraph "Code Entity Space"
        TargetFile["train.py<br/>train.py:1-632"]
        EvalFunc["evaluate_bpb()<br/>prepare.py:330"]
        GitCmd["git commit / reset<br/>program.md:98-104"]
    end

    Instruction --> TargetFile
    MetricGoal --> EvalFunc
    LoopLogic --> GitCmd
```
**Sources:** [program.md:26-33](), [program.md:94-104](), [prepare.py:330-358]()

For guides on writing effective research instructions, see [Custom Research Programs](#8.3).

---

## 8.4. Platform Adaptation and Forks

While the core repository is optimized for NVIDIA H100 GPUs, the system can be adapted for MacOS (MLX/MPS) and consumer hardware. Adapting the system requires tuning specific "knobs" in both `prepare.py` and `train.py`.

**Key Tuning Knobs for Small Hardware:**
*   **`MAX_SEQ_LEN`**: Lowering this in [prepare.py:26]() significantly reduces VRAM.
*   **`DEPTH`**: The primary complexity controller in [train.py:451]().
*   **`WINDOW_PATTERN`**: Switching from `"SSSL"` to `"L"` in [train.py:436]() can improve efficiency on non-Hopper GPUs.
*   **`TOTAL_BATCH_SIZE`**: Reducing this to `2**14` (~16K) for smaller memory footprints [README.md:79]().

For platform-specific recommendations and a list of notable forks, see [Platform Adaptation and Forks](#8.4).
**Sources:** [README.md:71-80](), [train.py:430-452](), [prepare.py:26]()

---

## 8.5. System Limitations and Future Work

The current iteration of `autoresearch` has several architectural constraints:
*   **Single-GPU**: No native support for multi-node or multi-GPU distribution in the default `train.py` [README.md:65]().
*   **Fixed Time**: The 5-minute budget [prepare.py:27]() favors models that converge quickly over those that scale better with long-term compute.
*   **Single-File**: The agent cannot refactor the project structure into multiple modules [README.md:63]().

For a discussion on scaling constraints and planned enhancements, see [System Limitations and Future Work](#8.5).
**Sources:** [README.md:61-65](), [prepare.py:27]()

---

