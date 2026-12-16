<!-- source: DeepWiki mcp.deepwiki.com · repo sou350121/VLA-Handbook · page 5 Reference Materials: Cheat Sheets, Benchmarks, and Formulas · fetched 2026-11-13 -->

# Reference Materials: Cheat Sheets, Benchmarks, and Formulas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cheat-sheet/README.md](cheat-sheet/README.md)
- [cheat-sheet/benchmarks.md](cheat-sheet/benchmarks.md)
- [cheat-sheet/formulas.md](cheat-sheet/formulas.md)
- [cheat-sheet/model_comparison.md](cheat-sheet/model_comparison.md)
- [cheat-sheet/timeline.md](cheat-sheet/timeline.md)
- [reports/2026-04-17-daily-digest.md](reports/2026-04-17-daily-digest.md)
- [reports/2026-04-17-pi07-paper-verified-report.html](reports/2026-04-17-pi07-paper-verified-report.html)
- [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md](theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md)

</details>



This section provides a high-level overview of the `cheat-sheet/` directory, which serves as a centralized quick-reference system for Vision-Language-Action (VLA) practitioners. It covers the evolution of the field from 2021 to 2026, mathematical foundations of policy generation, and the rigorous evaluation standards required to distinguish true generalization from simple memorization.

## 5.1 Model Comparison Matrix and Timeline

The VLA landscape has evolved through three distinct generations: the initial **Tokenization** era (RT-1, RT-2, OpenVLA), the **Diffusion** explosion (Octo, RDT), and the current **Flow Matching** dominance led by the π series [cheat-sheet/timeline.md:103-108]().

### VLA Generation Evolution
- **Generation 1 (2022-2023):** Discrete tokenization (RT-1/2). Uses VLM backbones to output action bins [cheat-sheet/model_comparison.md:60]().
- **Generation 2 (2023-2024):** Diffusion-based continuous control (Octo, Diffusion Policy). High expressivity but slow inference [cheat-sheet/model_comparison.md:62]().
- **Generation 3 (2024-2026):** Flow Matching (π series). High-frequency control (10-50Hz) via ODE velocity fields [cheat-sheet/model_comparison.md:63]().

### The π0.7 Compositional Architecture
The current state-of-the-art, π0.7, utilizes a compositional approach:
- **Backbone:** 4B Gemma 3 VLM [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:146]().
- **Vision:** 400M MEM encoder for multi-camera history [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:147]().
- **Action:** 860M Flow Matching head [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:148]().
- **World Model:** 14B BAGEL mixture-of-transformers bypass for subgoal generation [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:149]().

For details, see [Model Comparison Matrix and Timeline](#5.1).

**Sources:** [cheat-sheet/timeline.md](), [cheat-sheet/model_comparison.md](), [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md]()

## 5.2 Mathematical Formulas and Action Generation

Effective VLA implementation relies on specific mathematical protocols for action representation and policy optimization.

### Core Mathematical Concepts
- **Flow Matching (CFM):** Defined by the ODE $\frac{dx}{dt} = v_t(x)$. Training utilizes the Conditional Flow Matching loss $\mathcal{L}_{\text{CFM}}(\theta) = \mathbb{E} \lVert v_\theta(x_t, t) - (x_1 - x_0) \rVert^2$ [cheat-sheet/formulas.md:53-61]().
- **6D Continuous Rotation:** Uses the first two columns of a rotation matrix $[b_1, b_2]$ to avoid gimbal lock and discontinuities associated with Euler angles [cheat-sheet/formulas.md:101-106]().
- **Action Chunking:** Predicting a sequence of future actions $[a_t, ..., a_{t+k-1}]$ to reduce cumulative error [cheat-sheet/formulas.md:122-130]().
- **Normalization:** Percentile-based normalization ($\tilde{x} = \frac{x - q_{1\%}}{q_{99\%} - q_{1\%}}$) is preferred over Min-Max to prevent outlier contamination [cheat-sheet/formulas.md:162-168]().

### Scaling Laws
The **EgoScale** law demonstrates a log-linear relationship between data scale (human video hours) and validation loss, with an empirical $R^2 = 0.9983$ [cheat-sheet/formulas.md:254-258]().

For details, see [Mathematical Formulas and Action Generation Reference](#5.2).

**Sources:** [cheat-sheet/formulas.md]()

## 5.3 Benchmarks and Evaluation Standards

The handbook identifies a critical "generalization gap" where models achieving 90%+ on standard benchmarks like LIBERO often drop to ~0% under slight perturbations [cheat-sheet/benchmarks.md:9-14]().

### The Six Failure Modes (F1-F6)
Practitioners use this taxonomy to debug real-world performance:
1. **F1: Spurious Correlation** (Visual shortcuts)
2. **F2: OOD** (Out-of-distribution environments)
3. **F3: Temporal Misalignment** (History processing errors)
4. **F4: Coordinate Drift** (Calibration errors)
5. **F5: Language Decoupling** (Ignoring text instructions)
6. **F6: Action Bias** (Stuck in training distribution)
[cheat-sheet/README.md:19]()

### Benchmark Map
- **General Manipulation:** LIBERO-PRO/Plus/X (Robustness), CALVIN (Long-horizon) [cheat-sheet/benchmarks.md:56-61]().
- **World Models:** MIND, WorldEval [cheat-sheet/benchmarks.md:139]().
- **Safety:** HazardArena [cheat-sheet/benchmarks.md:68]().

For details, see [Benchmarks and Evaluation Standards](#5.3).

**Sources:** [cheat-sheet/benchmarks.md](), [cheat-sheet/README.md]()

## VLA System Architecture: From Code to Physical Action

The following diagrams illustrate the relationship between high-level VLA concepts and the specific code entities or data structures used in the handbook.

### Diagram 1: Action Generation Pipeline
This diagram maps the mathematical flow matching process to the components defined in the π series architecture.

```mermaid
graph TD
    subgraph "Natural Language & Vision Space"
        Instruction["'Open the air fryer'"]
        VisualInput["RGB Camera Streams (448x448)"]
    end

    subgraph "Code Entity Space (VLA Backbone)"
        VLM["Gemma-3-4B-VLM"]
        MEM["MEM-Vision-Encoder-400M"]
        Expert["Flow-Matching-Action-Expert-860M"]
    end

    subgraph "Mathematical Execution"
        CFM["Conditional Flow Matching (CFM) Loss"]
        Euler["Euler Integration (4-10 steps)"]
        Chunk["Action-Chunk (k=50)"]
    end

    Instruction --> VLM
    VisualInput --> MEM
    MEM --> VLM
    VLM --> Expert
    Expert --> CFM
    CFM --> Euler
    Euler --> Chunk
```
**Sources:** [theory/vla-core/pi0_7_steerable_compositional_generalization_2026.md:143-150](), [cheat-sheet/formulas.md:53-71]()

### Diagram 2: Evaluation and Failure Taxonomy
This diagram bridges the benchmark systems with the specific failure modes (F1-F6) used for debugging.

```mermaid
graph LR
    subgraph "Benchmarks (Code & Data)"
        LIBERO["LIBERO-PRO/Plus/X"]
        Hazard["HazardArena"]
        Simpler["SimplerEnv"]
    end

    subgraph "Failure Diagnosis (Taxonomy)"
        F1["F1: Spurious Correlation"]
        F2["F2: OOD (Out-of-Distribution)"]
        F5["F5: Language Decoupling"]
        F6["F6: Action Bias"]
    end

    subgraph "Metrics"
        SR["Success Rate (SR)"]
        Wilson["Wilson Confidence Interval"]
    end

    LIBERO -- "Detects" --> F1
    LIBERO -- "Detects" --> F2
    Hazard -- "Detects" --> F5
    Simpler -- "Validates" --> F6
    F1 & F2 & F5 & F6 --> SR
    SR --> Wilson
```
**Sources:** [cheat-sheet/benchmarks.md:9-31](), [cheat-sheet/README.md:19](), [cheat-sheet/formulas.md:243-246]()

---

