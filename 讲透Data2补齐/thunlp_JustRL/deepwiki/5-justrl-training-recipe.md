<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/JustRL · page 5 JustRL Training Recipe · fetched 2026-11-22 -->

# JustRL Training Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the minimalist training approach used to create the JustRL models (JustRL-DeepSeek-1.5B and JustRL-Nemotron-1.5B). The training recipe demonstrates that competitive reinforcement learning performance at 1.5B scale can be achieved through deliberate simplicity: single-stage training, fixed hyperparameters, and standard algorithms without complex multi-stage pipelines or dynamic schedules.

**Note**: This repository focuses on evaluation infrastructure. The training code is not included, but the training methodology is fully documented here. For evaluation system details, see [System Architecture](#3). For the models trained using this recipe, see the [Hugging Face collection](https://huggingface.co/collections/hbx/justrl).

**Sources**: [README.md:149-165]()

---

## Training Philosophy: Simplicity at Scale

The JustRL approach explicitly rejects complexity in favor of simplicity at every decision point. The core hypothesis is that careful implementation of simple techniques can match or exceed complex multi-stage approaches, while being more reproducible, debuggable, and computationally efficient.

### Design Principles

| Principle | Implementation | Alternative (Rejected) |
|-----------|----------------|------------------------|
| **Single-Stage Training** | No curriculum, no stage transitions | Multi-stage pipelines with warmup/finetuning phases |
| **Fixed Hyperparameters** | Constants throughout training | Adaptive schedules, learning rate decay |
| **Simple Verification** | String-matching DAPO verifier | Symbolic computation (SymPy), model-based verification |
| **Standard Algorithm** | GRPO with binary rewards | Custom RL variants, complex reward shaping |
| **Raw Data** | DAPO-Math-17k unfiltered | Difficulty-based filtering, dynamic sampling |
| **Minimal Stabilization** | Gradient clipping only | Length penalties, KL constraints, multiple regularizers |

**Sources**: [README.md:149-162]()

---

## Core Algorithm: GRPO with Binary Rewards

```mermaid
graph TD
    subgraph "Standard GRPO Algorithm"
        P["Policy Model<br/>(JustRL-DeepSeek-1.5B<br/>or JustRL-Nemotron-1.5B)"]
        S["Sampling Phase<br/>Generate solutions<br/>for math problems"]
        V["DAPO Verifier<br/>String-matching<br/>binary rewards"]
        R["Reward Assignment<br/>correct = +1<br/>incorrect = 0"]
        G["Gradient Computation<br/>GRPO objective<br/>with clip-higher"]
        U["Policy Update<br/>Fixed learning rate<br/>No schedules"]
    end
    
    D["DAPO-Math-17k<br/>Training Dataset"] --> S
    P --> S
    S --> V
    V --> R
    R --> G
    G --> U
    U --> P
    
    subgraph "Stabilization (Minimal)"
        C["Gradient Clipping<br/>'clip higher' only"]
        L["Length Control<br/>16K context cap<br/>No explicit penalties"]
    end
    
    G --> C
    C --> U
    S --> L
```

**GRPO (Group Relative Policy Optimization)** is the core algorithm, using binary outcome rewards based on answer correctness. The training loop follows standard policy gradient methods without algorithmic innovations or complex reward shaping.

### Binary Reward Structure

- **Correct Answer**: Reward = +1
- **Incorrect Answer**: Reward = 0
- **No Partial Credit**: Unlike some approaches that use graded rewards or process supervision, JustRL uses simple binary outcomes

**Sources**: [README.md:153-154]()

---

## Training Components

### Reward System: DAPO Verifier

The training reward comes from a simple **DAPO verifier** that performs string-matching comparison between predicted and ground-truth answers. This is intentionally simpler than the hybrid verification system used during evaluation.

```mermaid
graph LR
    subgraph "Training Verifier (Simple)"
        M["Model Output"]
        E["Extract Answer<br/>Parse boxed"]
        N["Normalize<br/>String cleaning"]
        C["String Match<br/>Exact comparison"]
        B["Binary Reward<br/>0 or 1"]
    end
    
    M --> E
    E --> N
    N --> C
    C --> B
    
    subgraph "Evaluation Verifier (Robust)"
        R["Rule-Based<br/>grade_answer_verl"]
        MV["Model-Based<br/>CompassVerifier-3B"]
        S["Symbolic<br/>SymPy comparison"]
    end
    
    B -.->|"Training uses<br/>simple verifier"| R
    R -.->|"Evaluation adds<br/>robustness"| MV
    R -.->|"Evaluation adds<br/>symbolic math"| S
    
    style B fill:#f0f0f0
    style R fill:#f0f0f0
    style MV fill:#f0f0f0
    style S fill:#f0f0f0
```

**Key Characteristics**:
- **No SymPy**: Unlike evaluation which uses symbolic computation ([evals/utils.py]() functions like `sympy_compare`), training verification is pure string-matching
- **Fast**: String comparison is orders of magnitude faster than symbolic verification, enabling higher throughput
- **Deterministic**: No model-based verification means consistent, reproducible rewards

**Contrast with Evaluation**: The evaluation system uses `grade_answer_verl()` from [evals/utils.py]() which includes normalization, symbolic comparison, and model-based verification via CompassVerifier-3B. This is documented in [Hybrid Verification System](#3.3).

**Sources**: [README.md:155](), [evals/utils.py]()

---

### Training Strategy: Single-Stage Approach

Unlike multi-stage methods that separate supervised fine-tuning, warmup, and reinforcement learning phases, JustRL uses **single-stage training** from start to finish.

```mermaid
graph TB
    subgraph "JustRL Single-Stage"
        S1["Start:<br/>Base Model<br/>(DeepSeek-R1-Distill-Qwen-1.5B<br/>or OpenMath-Nemotron-1.5B)"]
        T1["4000+ Training Steps<br/>GRPO with fixed config"]
        E1["End:<br/>JustRL Model"]
        
        S1 --> T1
        T1 --> E1
    end
    
    subgraph "Multi-Stage Approach (Not Used)"
        S2["Stage 1:<br/>Supervised Fine-Tuning"]
        S3["Stage 2:<br/>Warmup with<br/>scheduled rewards"]
        S4["Stage 3:<br/>Full RL with<br/>curriculum"]
        S5["Stage 4:<br/>Refinement"]
        
        S2 --> S3
        S3 --> S4
        S4 --> S5
    end
    
    T1 -.->|"Simplicity:<br/>No stage transitions<br/>No curriculum"| S2
```

**Benefits**:
- **Monotonic Improvement**: Figure 1 in [README.md:35]() shows smooth performance curves without oscillations or collapses typical of stage transitions
- **Reproducibility**: No subjective decisions about when to transition between stages
- **Computational Efficiency**: 2× less compute than multi-stage approaches (ProRL-V2) while achieving competitive performance

**Sources**: [README.md:39, 156]()

---

### Hyperparameters: Fixed Configuration

All hyperparameters remain **constant throughout training** with no adaptive schedules or dynamic adjustments.

| Hyperparameter | Value | Note |
|----------------|-------|------|
| **Learning Rate** | Fixed (not specified) | No decay schedule |
| **Batch Size** | Fixed (not specified) | No curriculum-based adjustment |
| **Temperature** | Fixed (not specified) | Same throughout training |
| **Sampling Strategy** | Fixed (not specified) | No dynamic exploration |
| **Context Window** | 16K tokens | Hard cap, no dynamic adjustment |

**Consistency Across Models**: Both JustRL-DeepSeek-1.5B and JustRL-Nemotron-1.5B use **identical hyperparameters** without per-model tuning, demonstrating the robustness of the fixed configuration approach.

```mermaid
graph LR
    subgraph "Fixed Hyperparameters (4000+ steps)"
        H1["Step 0:<br/>lr=α, batch=B"]
        H2["Step 2000:<br/>lr=α, batch=B"]
        H3["Step 4000:<br/>lr=α, batch=B"]
    end
    
    H1 --> H2
    H2 --> H3
    
    subgraph "Adaptive Approach (Not Used)"
        A1["Step 0:<br/>lr=α₀, batch=B₀"]
        A2["Step 2000:<br/>lr=α₀/2, batch=B₁"]
        A3["Step 4000:<br/>lr=α₀/4, batch=B₂"]
    end
    
    A1 --> A2
    A2 --> A3
```

**Sources**: [README.md:33, 157]()

---

### Training Data: DAPO-Math-17k

Training uses the **[DAPO-Math-17k](https://huggingface.co/datasets/BytedTsinghua-SIA/DAPO-Math-17k)** dataset, a curated collection of mathematical problems.

```mermaid
graph TD
    D["DAPO-Math-17k<br/>17,000 problems"]
    
    subgraph "Data Processing (Simple)"
        N1["No Difficulty Filtering"]
        N2["No Quality Filtering"]
        N3["No Dynamic Sampling"]
        N4["No Curriculum Ordering"]
    end
    
    D --> N1
    D --> N2
    D --> N3
    D --> N4
    
    subgraph "Training Pipeline"
        N1 & N2 & N3 & N4 --> T["GRPO Training<br/>Fixed data distribution"]
    end
    
    subgraph "Complex Approaches (Not Used)"
        F1["Offline Filtering:<br/>Remove easy/hard"]
        F2["Online Sampling:<br/>Adjust distribution"]
        F3["Curriculum:<br/>Easy → Hard"]
    end
    
    T -.->|"Simplicity:<br/>Raw data"| F1
```

**Data Characteristics**:
- **Size**: 17,000 mathematical problems
- **Coverage**: Diverse mathematical domains (Algebra, Geometry, Number Theory, Combinatorics)
- **Format**: Similar to the evaluation benchmarks documented in [Dataset Schema and Format](#4.3)

**No Data Engineering**: Unlike approaches that filter problems by difficulty, dynamically sample based on model performance, or design curriculum sequences, JustRL uses the raw dataset as-is.

**Sources**: [README.md:158, 164]()

---

### Length Control: 16K Context Cap

Response length is controlled through a simple **16,000 token context cap** with no explicit length penalties or soft constraints.

```mermaid
graph LR
    G["Generation"]
    C["Check Length"]
    T["Truncate at 16K"]
    V["Verify Answer"]
    
    G --> C
    C -->|"> 16K tokens"| T
    C -->|"≤ 16K tokens"| V
    T --> V
    
    subgraph "Alternative Approaches (Not Used)"
        P1["Length Penalty<br/>in reward function"]
        P2["Soft Constraints<br/>KL divergence"]
        P3["Token Budgets<br/>per problem type"]
    end
    
    T -.->|"Simplicity:<br/>Hard cap only"| P1
```

**Implementation Details**:
- **Hard Cap**: Generation stops at 16,000 tokens regardless of completion
- **No Penalties**: The reward function does not penalize length explicitly
- **Generalization**: During evaluation, the generation parameters (documented in [Configuration Reference](#7)) use `max_tokens=31744`, showing the model generalizes beyond training constraints

**Sources**: [README.md:159]()

---

### Stabilization: Gradient Clipping

The only stabilization technique is **"clip higher"** gradient clipping for numerical stability.

```mermaid
graph TD
    C["Compute Gradients<br/>from GRPO objective"]
    G["Gradient Clipping<br/>'clip higher'"]
    U["Update Parameters"]
    
    C --> G
    G --> U
    
    subgraph "Alternative Stabilizers (Not Used)"
        K["KL Divergence<br/>Penalty"]
        E["Entropy<br/>Regularization"]
        V["Value Function<br/>Clipping"]
        M["Multiple Clipping<br/>Strategies"]
    end
    
    G -.->|"Simplicity:<br/>Single technique"| K
```

**"Clip Higher" Technique**: This is a standard gradient clipping approach that prevents extremely large gradient magnitudes from destabilizing training, while allowing gradients below the threshold to pass through unchanged.

**Contrast with Complex Approaches**: Many RL methods use multiple stabilization techniques simultaneously (KL penalties, entropy bonuses, value clipping). JustRL uses only gradient clipping.

**Sources**: [README.md:160]()

---

## Training vs. Evaluation Philosophy

A key design principle is the intentional divergence between training simplicity and evaluation robustness.

```mermaid
graph TB
    subgraph "Training Phase (Simplicity)"
        TM["Simple DAPO Verifier<br/>String matching"]
        TH["Fixed Hyperparameters<br/>No schedules"]
        TD["Raw Dataset<br/>No filtering"]
        TS["Single Stage<br/>No curriculum"]
    end
    
    subgraph "Models"
        M1["JustRL-DeepSeek-1.5B"]
        M2["JustRL-Nemotron-1.5B"]
    end
    
    subgraph "Evaluation Phase (Robustness)"
        EB["9 Benchmarks<br/>Diverse coverage"]
        EV["Hybrid Verification<br/>Rule + Model + Symbolic"]
        EN["Multiple Generations<br/>N=4 to N=64"]
        EM["Comprehensive Metrics<br/>accuracy + diversity"]
    end
    
    TM & TH & TD & TS --> M1
    TM & TH & TD & TS --> M2
    
    M1 --> EB
    M2 --> EB
    
    EB --> EV
    EB --> EN
    EB --> EM
    
    subgraph "Key Insight"
        I["Training Simplicity<br/>+<br/>Rigorous Evaluation<br/>=<br/>Competitive Performance"]
    end
    
    M1 --> I
    M2 --> I
    EM --> I
```

**Training Simplicity**:
- **Fast Iteration**: Simple string-matching verification enables rapid training cycles
- **Reproducibility**: Fixed hyperparameters eliminate subjective tuning decisions
- **Debuggability**: Single-stage training makes issues easier to diagnose

**Evaluation Robustness**:
- **Hybrid Verification**: Combines rule-based (`grade_answer_verl`), symbolic (`sympy_compare`), and model-based (CompassVerifier-3B) verification from [evals/utils.py]()
- **Multiple Benchmarks**: Tests generalization across 9 datasets documented in [Mathematical Benchmarks](#4)
- **Statistical Confidence**: N=32 generations for competitions, N=4 for standard benchmarks

**Code References**:
- Training verification: Simple string-matching (not in repository)
- Evaluation verification: [evals/utils.py]() with `grade_answer_verl()`, `sympy_compare()`, and model-based verification
- Evaluation pipeline: [evals/gen_vllm.py]() and [evals/grade.py]()

**Sources**: [README.md:37-46, 149-165]()

---

## Comparison with Complex Approaches

The table below contrasts JustRL's simple recipe with complex multi-stage approaches:

| Technique | JustRL | ProRL-V2 | QuestA | BroRL |
|-----------|--------|----------|---------|--------|
| **Training Stages** | 1 | Multiple | Multiple (curriculum) | Multiple |
| **Hyperparameter Schedules** | Fixed | Adaptive | Adaptive | Adaptive |
| **Verification During Training** | String-matching | Model-based | Model-based | Model-based |
| **Data Filtering** | None | Difficulty-based | Curriculum-based | Extensive |
| **Compute Budget** | 1× | 2× | 2× | 4.9× |
| **Stabilization Techniques** | Gradient clipping only | Multiple | Multiple | Multiple |

### Performance vs. Compute Efficiency

```mermaid
graph TB
    subgraph "Compute Efficiency Analysis"
        J["JustRL<br/>Compute: 1×<br/>Avg Score: 54.87% (DeepSeek)<br/>64.32% (Nemotron)"]
        P["ProRL-V2<br/>Compute: 2×<br/>Avg Score: 53.08%"]
        B["BroRL<br/>Compute: 4.9×<br/>Avg Score: ~57.50% (AIME24)"]
        Q["QuestA<br/>Compute: 2×<br/>Avg Score: 63.81%"]
    end
    
    J -.->|"50% less compute<br/>1.79% higher score"| P
    J -.->|"79% less compute<br/>competitive performance"| B
    J -.->|"50% less compute<br/>0.51% higher score"| Q
```

**Key Results**:
- **JustRL-DeepSeek-1.5B**: 54.87% average with 1× compute vs. ProRL-V2's 53.08% with 2× compute
- **JustRL-Nemotron-1.5B**: 64.32% average with 1× compute vs. QuestA's 63.81% with 2× compute
- **BroRL**: Uses 4.9× compute by increasing rollouts to 512 per example (exhaustive exploration), which JustRL avoids

**Sources**: [README.md:126-148]()

---

## Training Output: Model Artifacts

The training recipe produces two models available on Hugging Face:

### Model Specifications

| Attribute | JustRL-DeepSeek-1.5B | JustRL-Nemotron-1.5B |
|-----------|---------------------|---------------------|
| **Base Model** | DeepSeek-R1-Distill-Qwen-1.5B | OpenMath-Nemotron-1.5B |
| **Parameters** | 1.5B | 1.5B |
| **Training Steps** | 4000+ | 4000+ |
| **Hyperparameters** | Fixed config | **Identical** to DeepSeek |
| **Training Data** | DAPO-Math-17k | DAPO-Math-17k |
| **Hugging Face** | [hbx/JustRL-DeepSeek-1.5B](https://huggingface.co/hbx/JustRL-DeepSeek-1.5B) | [hbx/JustRL-Nemotron-1.5B](https://huggingface.co/hbx/JustRL-Nemotron-1.5B) |

**Identical Configuration**: Both models use the exact same hyperparameters without per-model tuning, demonstrating the robustness of the simple recipe across different base models with different strengths (DeepSeek starts weaker, Nemotron starts stronger).

**Evaluation Usage**: These models are loaded by [evals/gen_vllm.py]() using vLLM for efficient inference during evaluation. See [Generation Phase](#3.1) for details.

**Sources**: [README.md:28-33]()

---

## Reproducibility and Transparency

While the training code is not included in this repository, the training recipe is fully specified:

```mermaid
graph TD
    subgraph "Published Information"
        R["README.md<br/>Training Recipe Section<br/>(Lines 149-165)"]
        P["ArXiv Paper<br/>2512.16649<br/>Full methodology"]
        B["Blog Post<br/>Notion documentation<br/>Detailed comparisons"]
        M["Model Weights<br/>Hugging Face<br/>Open release"]
    end
    
    subgraph "Reproducibility Assets"
        D["Training Dataset<br/>DAPO-Math-17k<br/>Public access"]
        E["Evaluation Code<br/>This repository<br/>Complete scripts"]
        O["Evaluation Outputs<br/>Google Drive<br/>Raw results"]
    end
    
    R --> RE["Reproduce<br/>Training"]
    P --> RE
    B --> RE
    M --> RE
    
    D --> RE
    
    M --> RV["Reproduce<br/>Evaluation"]
    E --> RV
    O --> RV
```

**Available Resources**:
- **Training Recipe**: Documented in [README.md:149-165]()
- **Models**: Released on [Hugging Face](https://huggingface.co/collections/hbx/justrl)
- **Training Data**: [DAPO-Math-17k](https://huggingface.co/datasets/BytedTsinghua-SIA/DAPO-Math-17k)
- **Evaluation Code**: Complete pipeline in [evals/]()
- **Evaluation Outputs**: Raw results on [Google Drive](https://drive.google.com/file/d/1G5oHTNYR8edbj6NLDgY8_6X3SB1MDngc/view)
- **Paper**: Full methodology in [arXiv:2512.16649](https://arxiv.org/abs/2512.16649)
- **Blog**: Detailed comparisons in [Notion](https://relieved-cafe-fe1.notion.site/JustRL-Scaling-a-1-5B-LLM-with-a-Simple-RL-Recipe-24f6198b0b6b80e48e74f519bfdaf0a8)

**Sources**: [README.md:16-21, 99-101, 162, 166-178]()

---

## Summary: The Simple Recipe

The JustRL training recipe can be summarized as making the simplest possible choice at every decision point:

1. **Algorithm**: Standard GRPO (no custom variants)
2. **Rewards**: Binary outcomes from string-matching (no complex reward shaping)
3. **Training**: Single-stage (no curriculum or multi-phase pipelines)
4. **Hyperparameters**: Fixed throughout (no adaptive schedules)
5. **Data**: Raw DAPO-Math-17k (no filtering or dynamic sampling)
6. **Length Control**: Hard 16K cap (no soft penalties)
7. **Stabilization**: Gradient clipping only (no multiple regularizers)

This deliberate simplicity achieves **competitive performance** with **2× less compute** than multi-stage approaches, demonstrating that careful execution of simple techniques can match or exceed complex methods.

**Next Steps**:
- For model usage in evaluation, see [Generation Phase](#3.1)
- For verification during evaluation (different from training), see [Hybrid Verification System](#3.3)
- For performance results, see [Evaluation Metrics and Results](#6)
- For benchmark characteristics, see [Mathematical Benchmarks](#4)

**Sources**: [README.md:37-46, 149-165]()

---

