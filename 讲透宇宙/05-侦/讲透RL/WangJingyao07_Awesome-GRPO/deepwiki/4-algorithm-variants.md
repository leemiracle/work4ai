<!-- source: DeepWiki mcp.deepwiki.com · repo WangJingyao07/Awesome-GRPO · page 4 Algorithm Variants · fetched 2026-12-07 -->

# Algorithm Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This page provides an overview of all Group Relative Policy Optimization (GRPO) algorithm variants available in the Awesome-GRPO framework. It explains the variant taxonomy, their relationships, key differentiators, and guidance for selecting the appropriate variant for specific use cases.

For detailed implementation specifics of each variant, see the individual variant pages: [GRPO](#4.1), [DAPO](#4.2), [Dr.GRPO](#4.3), [2-GRPO](#4.4), [GTPO](#4.5), [GSPO](#4.6), [GMPO](#4.7), and [Other Variants](#4.8). For information on the broader system architecture, see [Core Architecture](#3). For configuration details, see [Configuration Reference](#6.3).

## Purpose and Scope

The Awesome-GRPO repository implements a **unified framework for GRPO and its variants**, allowing researchers to switch between different optimization strategies with a single command-line flag. All variants share the same core infrastructure (DeepSpeed training, vLLM generation, reference server) but differ in their policy update mechanisms, baseline computation, and exploration strategies.

This document covers:
- The dynamic algorithm loading mechanism
- Available variants and their implementation status
- Variant categorization by purpose (performance optimization, task-specific enhancements, specialized extensions)
- Selection guidance based on training challenges and objectives

**Sources:** [README.md:1-84](), [CODE/README.md:1-37](), [Papers and Summary/README.md:1-40]()

---

## Dynamic Algorithm Loading System

The framework uses Python's `importlib` module to dynamically load algorithm implementations and configurations at runtime based on the `--algo` command-line argument.

### Algorithm Selection Mechanism

```mermaid
graph TB
    subgraph "Command Line Input"
        User["User executes:<br/>deepspeed train.py --algo VARIANT"]
    end
    
    subgraph "train.py Parsing"
        ArgParse["argparse.ArgumentParser<br/>args.algo = VARIANT"]
    end
    
    subgraph "Dynamic Import (train.py:41-51)"
        AlgoImport["algo_module = importlib.import_module<br/>f'algorithms.{args.algo}'"]
        ConfigImport["config_module = importlib.import_module<br/>f'configs.config_{args.algo}'"]
    end
    
    subgraph "Module Contents"
        AlgoClass["algo_module.Algorithm<br/>Class with __init__, gen_worker, step"]
        ConfigClass["config_module.Config<br/>dataclass with hyperparameters"]
        MakeDSConfig["config_module.make_ds_config<br/>function returning dict"]
    end
    
    subgraph "Instantiation (train.py:101-114)"
        ConfigObj["config = Config()<br/>model_path, beta, clip_param, etc."]
        DSConfig["ds_config = make_ds_config(config)<br/>ZeRO settings, optimizer, bf16"]
        AlgoObj["algorithm = Algorithm(engine, tokenizer, **config)"]
    end
    
    subgraph "Training Execution"
        GenWorker["algorithm.gen_worker(Q)<br/>vLLM generation process"]
        StepMethod["algorithm.step(batch)<br/>policy update logic"]
    end
    
    User --> ArgParse
    ArgParse --> AlgoImport
    ArgParse --> ConfigImport
    
    AlgoImport --> AlgoClass
    ConfigImport --> ConfigClass
    ConfigImport --> MakeDSConfig
    
    ConfigClass --> ConfigObj
    MakeDSConfig --> DSConfig
    AlgoClass --> AlgoObj
    
    AlgoObj --> GenWorker
    AlgoObj --> StepMethod
```

**Diagram: Dynamic Algorithm Loading and Instantiation Flow**

The loading mechanism works as follows:

1. **Command-Line Parsing**: User specifies `--algo VARIANT` (e.g., `--algo grpo`, `--algo dapo`)
2. **Dynamic Import**: [train.py:41-51]() uses `importlib.import_module()` to load both the algorithm module (`algorithms.{VARIANT}`) and configuration module (`configs.config_{VARIANT}`)
3. **Class Extraction**: Extracts the `Algorithm` class from the algorithm module and `Config` dataclass from the configuration module
4. **Instantiation**: Creates a `Config` instance with variant-specific hyperparameters, generates a DeepSpeed configuration dictionary via `make_ds_config()`, and instantiates the `Algorithm` class with the DeepSpeed engine and tokenizer
5. **Execution**: The training loop calls `algorithm.gen_worker()` to spawn the generation process and `algorithm.step()` for each policy update iteration

This plugin-style architecture enables **zero-code changes** when switching algorithms—adding a new variant requires only creating two new files under `algorithms/` and `configs/`.

**Sources:** [README.md:108-110](), [CODE/README.md:143-158](), [train.py:41-51](), [train.py:101-114]()

---

## Implemented Variants Overview

The following table lists all variants documented in the repository, their implementation status, and key characteristics:

| Variant | Code Status | Config Status | Primary Innovation | Target Problem | Code File |
|---------|-------------|---------------|-------------------|----------------|-----------|
| **GRPO** | ✅ | ✅ | Group-average baseline, sequence-level normalization | Value-function-free RL | `algorithms/grpo.py` |
| **DAPO** | ✅ | ✅ | Decoupled clip, dynamic sampling, token-level averaging | Entropy collapse, gradient degeneration | `algorithms/dapo.py` |
| **Dr.GRPO** | ✅ | ✅ | Remove normalization biases (length, difficulty) | Response-length bias, question-difficulty bias | `algorithms/drgrpo.py` |
| **2-GRPO** | ✅ | ✅ | Two-stage optimization | Training stability | `algorithms/2grpo.py` |
| **GTPO** | ✅ | ✅ | Token-level entropy shaping with α₁, α₂ | Exploration at token level | `algorithms/gtpo.py` |
| **GSPO** (GRPO-S) | ✅ | ✅ | Sequence-level entropy shaping with β₁, β₂ | Exploration at sequence level | `algorithms/gspo.py` |
| **GMPO** | ✅ | ✅ | Geometric mean baseline | Robust baseline estimation | `algorithms/gmpo.py` |
| **GEPO** | ✅ | ✅ | Group-level entropy bonus | Collective exploration | `algorithms/gepo.py` |
| **Pref-GRPO** | ☐ | ☐ | Preference-based learning | Human preference alignment | - |
| **L2T-GRPO** | ☐ | ☐ | Learn-to-teach framework | Curriculum learning | - |
| **TreePO** | ☐ | ☐ | Tree-structured policy search | Compositional reasoning | - |
| **GPO** | ☐ | ☐ | Information gain maximization | Exploration efficiency | - |
| **GiGPO** | ☐ | ☐ | Generalized information gain | Advanced exploration | - |
| **Flow-GRPO** | ☐ | ☐ | Flow matching integration | Continuous action spaces | - |
| **GRPO-SCS** | ☐ | ☐ | Self-consistency sampling | Reasoning robustness | - |
| **SGPO** | ☐ | ☐ | Sophisticated sampling strategies | Sample efficiency | - |
| **DirectAPO** | ☐ | ☐ | Direct advantage estimation | Reduce variance | - |
| **DiversityAPO** | ☐ | ☐ | Diversity-aware sampling | Prevent mode collapse | - |

**Legend:**
- ✅ = Fully implemented with runnable code and configuration
- ☐ = Paper documented in repository but implementation pending

**Sources:** [README.md:44-84](), [CODE/README.md:40-65](), [Papers and Summary/README.md:14-35]()

---

## Variant Categories and Relationships

The algorithm variants can be organized into three primary categories based on their design goals:

```mermaid
graph TB
    subgraph "Base Algorithm"
        GRPO["GRPO<br/>━━━━━━━━━━━━━━━━━━<br/>Group-average baseline<br/>PPO-style clipping<br/>KL regularization<br/>Sequence-level normalization"]
    end
    
    subgraph "Performance-Optimized Variants"
        DAPO["DAPO<br/>━━━━━━━━━━━━━━━━━━<br/>Decoupled clip (eps_up, eps_down)<br/>Dynamic sampling (skip degenerate)<br/>Token-level averaging<br/>No explicit KL term"]
        
        DrGRPO["Dr.GRPO<br/>━━━━━━━━━━━━━━━━━━<br/>Remove 1/|o_i| normalization<br/>Remove std normalization<br/>Fixed constant averaging<br/>Unbiased PPO objective"]
        
        TwoGRPO["2-GRPO<br/>━━━━━━━━━━━━━━━━━━<br/>Two-stage optimization<br/>Separate Q and policy updates"]
    end
    
    subgraph "Exploration-Focused Variants"
        GTPO["GTPO<br/>━━━━━━━━━━━━━━━━━━<br/>Token-level entropy shaping<br/>alpha1 * advantage<br/>alpha2 * token_entropy"]
        
        GSPO["GSPO (GRPO-S)<br/>━━━━━━━━━━━━━━━━━━<br/>Sequence-level entropy shaping<br/>beta1 * reward_pos<br/>beta2 * seq_entropy<br/>Split positive/negative rewards"]
        
        GEPO["GEPO<br/>━━━━━━━━━━━━━━━━━━<br/>Group-level entropy bonus<br/>Collective exploration signal"]
    end
    
    subgraph "Baseline Variants"
        GMPO["GMPO<br/>━━━━━━━━━━━━━━━━━━<br/>Geometric mean baseline<br/>Sequence-level objectives<br/>Robust to outliers"]
    end
    
    subgraph "Specialized Extensions (Planned)"
        Others["Pref-GRPO, L2T-GRPO<br/>TreePO, GPO, GiGPO<br/>Flow-GRPO, GRPO-SCS<br/>SGPO, DirectAPO, DiversityAPO"]
    end
    
    GRPO --> DAPO
    GRPO --> DrGRPO
    GRPO --> TwoGRPO
    GRPO --> GTPO
    GRPO --> GSPO
    GRPO --> GEPO
    GRPO --> GMPO
    GRPO --> Others
```

**Diagram: Variant Taxonomy and Evolution from Base GRPO**

### Category 1: Performance-Optimized Variants

These variants address fundamental optimization challenges in large-scale GRPO training:

- **DAPO** (Dynamic Sampling Policy Optimization): Tackles three critical issues:
  - **Entropy collapse**: Decoupled clipping with asymmetric bounds (`eps_up` vs `eps_down`) prevents premature truncation of high-reward samples
  - **Gradient degeneration**: Dynamic sampling skips groups where all responses are identical (accuracy = 1.0 or 0.0), eliminating zero-gradient batches
  - **Gradient variance**: Token-level averaging instead of sequence-level averaging reduces variance from variable-length responses
  
- **Dr.GRPO** (Debiased Relative GRPO): Removes systematic biases introduced by GRPO's normalization:
  - **Length bias**: Eliminating `1/|o_i|` normalization prevents overemphasis on short correct responses
  - **Difficulty bias**: Removing std normalization prevents easy questions (low variance) from receiving disproportionate gradient updates
  
- **2-GRPO** (Two-Stage GRPO): Implements two-stage optimization for improved stability

### Category 2: Exploration-Focused Variants

These variants enhance exploration through entropy shaping mechanisms:

- **GTPO** (Token-Level Entropy): Adds per-token entropy bonuses to encourage diverse token choices at each generation step. Uses `alpha1` and `alpha2` coefficients to balance reward maximization with exploration.

- **GSPO** (Sequence-Level Entropy): Adds sequence-level entropy bonuses to encourage diverse full responses. Uses `beta1` and `beta2` coefficients and splits rewards into positive/negative components for targeted exploration.

- **GEPO** (Group-Level Entropy): Incorporates entropy measured across the entire group of responses, providing a collective exploration signal.

### Category 3: Baseline Variants

- **GMPO** (Geometric Mean Policy Optimization): Uses geometric mean instead of arithmetic mean for baseline computation, providing robustness to outlier rewards and maintaining multiplicative scale properties.

### Category 4: Specialized Extensions (Planned)

These variants target specific application domains or advanced RL techniques:
- Preference-based learning (Pref-GRPO)
- Curriculum learning (L2T-GRPO)
- Tree-structured reasoning (TreePO)
- Information-theoretic exploration (GPO, GiGPO)
- Flow matching (Flow-GRPO)
- Self-consistency mechanisms (GRPO-SCS)
- Advanced sampling strategies (SGPO, DirectAPO, DiversityAPO)

**Sources:** [Papers and Summary/README.md:41-224](), [README.md:44-81](), Diagram 3 from high-level architecture

---

## Selection Guidance

The following decision tree helps determine which variant to use based on training challenges and objectives:

```mermaid
graph TB
    Start["Select GRPO Variant"]
    
    Start --> Q1{"Experiencing<br/>training issues?"}
    
    Q1 -->|"No major issues"| GRPO_Rec["Use GRPO<br/>━━━━━━━━━━━━━━<br/>Standard baseline<br/>Well-tested and stable"]
    
    Q1 -->|"Yes"| Q2{"Type of issue?"}
    
    Q2 -->|"Entropy collapse,<br/>skewed rewards,<br/>zero gradients"| DAPO_Rec["Use DAPO<br/>━━━━━━━━━━━━━━<br/>Decoupled clip<br/>Dynamic sampling<br/>Token-level averaging"]
    
    Q2 -->|"Length bias,<br/>difficulty bias,<br/>unfair weighting"| DrGRPO_Rec["Use Dr.GRPO<br/>━━━━━━━━━━━━━━<br/>Remove normalization<br/>Unbiased objective"]
    
    Q2 -->|"Instability,<br/>oscillations"| TwoGRPO_Rec["Use 2-GRPO<br/>━━━━━━━━━━━━━━<br/>Two-stage optimization"]
    
    Q1 -->|"Need more exploration"| Q3{"Exploration level?"}
    
    Q3 -->|"Token diversity"| GTPO_Rec["Use GTPO<br/>━━━━━━━━━━━━━━<br/>Token-level entropy<br/>α1, α2 coefficients"]
    
    Q3 -->|"Response diversity"| GSPO_Rec["Use GSPO<br/>━━━━━━━━━━━━━━<br/>Sequence-level entropy<br/>β1, β2 coefficients"]
    
    Q3 -->|"Group-wide diversity"| GEPO_Rec["Use GEPO<br/>━━━━━━━━━━━━━━<br/>Group entropy bonus"]
    
    Start --> Q4{"Need robust<br/>baseline?"}
    
    Q4 -->|"Yes, outlier-resistant"| GMPO_Rec["Use GMPO<br/>━━━━━━━━━━━━━━<br/>Geometric mean<br/>Robust to outliers"]
```

**Diagram: Variant Selection Decision Tree**

### Use Case Scenarios

| Scenario | Recommended Variant | Rationale |
|----------|-------------------|-----------|
| **Starting GRPO training for the first time** | GRPO | Well-tested baseline, stable across datasets |
| **Large-scale training with 8B+ parameter models** | DAPO | Handles skewed reward distributions and reduces gradient variance |
| **Mathematical reasoning (GSM8K, MATH)** | Dr.GRPO | Eliminates length bias common in math problems with variable-length solutions |
| **Training converges but entropy drops too fast** | DAPO or GSPO | DAPO's decoupled clip prevents entropy collapse; GSPO adds explicit exploration |
| **Significant performance difference on easy vs hard questions** | Dr.GRPO | Removes difficulty bias from std normalization |
| **Need to encourage diverse reasoning paths** | GTPO or GSPO | Token-level (GTPO) for word choice diversity; sequence-level (GSPO) for full response diversity |
| **Training loss unstable or oscillating** | 2-GRPO | Two-stage optimization provides stability |
| **Reward distribution has extreme outliers** | GMPO | Geometric mean is more robust than arithmetic mean |

### Implementation Status and Maturity

**Fully Implemented (Production-Ready):**
- GRPO, DAPO, Dr.GRPO: Extensively tested, documented in peer-reviewed papers
- 2-GRPO, GTPO, GSPO, GMPO, GEPO: Implemented and configurable, newer variants

**Planned (Paper-Documented Only):**
- All other variants: Research papers available in `papers/` directory, implementations planned for future releases

**Sources:** [Papers and Summary/README.md:85-224](), [README.md:44-84](), Diagram 3 from high-level architecture

---

## Key Hyperparameters Across Variants

Different variants introduce variant-specific hyperparameters in addition to common GRPO parameters:

| Hyperparameter | Variants | Typical Values | Purpose |
|----------------|----------|----------------|---------|
| `beta` | All | 0.1 - 0.5 | KL divergence penalty weight |
| `clip_param` | GRPO, Dr.GRPO, 2-GRPO, GMPO | 0.2 | Symmetric PPO clipping bound |
| `eps_up` | DAPO | 0.3 - 0.5 | Upper (positive advantage) clipping bound |
| `eps_down` | DAPO | 0.1 - 0.2 | Lower (negative advantage) clipping bound |
| `alpha1` | GTPO | 0.8 - 1.0 | Weight for reward term in token-level objective |
| `alpha2` | GTPO | 0.1 - 0.2 | Weight for token entropy term |
| `beta1` | GSPO | 0.8 - 1.0 | Weight for reward term in sequence-level objective |
| `beta2` | GSPO | 0.1 - 0.2 | Weight for sequence entropy term |
| `num_pre_Q` | All | 8 - 16 | Number of responses generated per question (group size) |
| `Q_batch_size` | All | 64 - 128 | Number of questions sampled per training step |

For detailed configuration specifications, see [Configuration Reference](#6.3).

**Sources:** [configs/config_grpo.py](), [configs/config_dapo.py](), [configs/config_drgrpo.py](), [configs/config_gtpo.py](), [configs/config_gspo.py](), [configs/config_gmpo.py]()

---

## Variant Interface Contract

All algorithm implementations must conform to the following interface defined by the dynamic loading system:

### Required Module Structure

**Algorithm Module** (`algorithms/{variant}.py`):
```python
class Algorithm:
    def __init__(self, engine, tokenizer, **kwargs):
        """Initialize with DeepSpeed engine and tokenizer"""
        pass
    
    def gen_worker(self, Q):
        """Generation worker process for vLLM sampling"""
        pass
    
    def step(self, batch):
        """Single training step with batch update"""
        pass
```

**Configuration Module** (`configs/config_{variant}.py`):
```python
@dataclass
class Config:
    """Variant-specific hyperparameters"""
    model_path: str
    beta: float
    # ... additional parameters
    pass

def make_ds_config(config: Config) -> dict:
    """Generate DeepSpeed configuration dictionary"""
    pass
```

### Execution Flow

1. User specifies `--algo {variant}` when launching `train.py`
2. [train.py:41-51]() dynamically imports `algorithms.{variant}` and `configs.config_{variant}`
3. [train.py:101-114]() instantiates `Config` and calls `make_ds_config()` to generate DeepSpeed settings
4. [train.py:115-140]() instantiates `Algorithm` class and calls `gen_worker()` to spawn generation process
5. [train.py:140+]() training loop repeatedly calls `algorithm.step(batch)` for policy updates

This contract ensures all variants are interchangeable without modifying the core training loop.

**Sources:** [train.py:41-140](), [CODE/README.md:1-10](), Diagram 4 from high-level architecture

---

## Summary

The Awesome-GRPO framework provides a comprehensive suite of GRPO variants spanning performance optimization, exploration enhancement, and specialized applications. The dynamic loading system enables seamless switching between variants using command-line flags, while the standardized interface contract ensures consistency across implementations.

**Key Takeaways:**
- 8 variants fully implemented and production-ready
- 10+ additional variants documented with research papers
- Three main categories: performance-optimized, exploration-focused, and specialized
- Plugin architecture requires only two files per variant (algorithm + config)
- Selection guidance based on specific training challenges and objectives

For implementation details of specific variants, refer to their individual documentation pages ([4.1](#4.1) - [4.8](#4.8)).

**Sources:** [README.md:1-144](), [CODE/README.md:1-187](), [Papers and Summary/README.md:1-224]()

---

