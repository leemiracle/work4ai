<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/open-unlearning · page 8 Reference · fetched 2026-11-28 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [setup.py](setup.py)

</details>



This section provides comprehensive technical reference documentation for the open-unlearning framework, including complete configuration parameters, component architecture details, and research method specifications. This reference is intended for developers implementing new methods, advanced users configuring complex experiments, and researchers understanding the theoretical foundations.

For practical usage guides, see [Getting Started](#2). For step-by-step implementation guides, see [Contributing](#7).

## Configuration System Reference

The framework uses Hydra for hierarchical configuration management with composition and override capabilities. All configuration files use YAML format and follow structured inheritance patterns.

### Base Configuration Files

```mermaid
graph TD
    subgraph "Base Configs"
        TRAIN["train.yaml<br/>Generic training config"]
        EVAL["eval.yaml<br/>Evaluation config"]  
        UNLEARN["unlearn.yaml<br/>Unlearning training config"]
    end
    
    subgraph "Component Config Directories"
        MODEL["configs/model/<br/>Model specifications"]
        TRAINER["configs/trainer/<br/>Training algorithms"]
        DATA["configs/data/<br/>Data loading configs"]
        EXPERIMENT["configs/experiment/<br/>Experiment templates"]
        METRICS["configs/eval/*_metrics/<br/>Evaluation metrics"]
    end
    
    subgraph "Hydra Features"
        COMPOSE["Config Composition<br/>defaults: - override /model: Llama"]
        OVERRIDE["Command-line Overrides<br/>trainer=NPO model=Llama-3.2-1B"]
        INTERPOLATION["Variable Interpolation<br/>${paths.output_dir}"]
    end
    
    TRAIN --> COMPOSE
    EVAL --> COMPOSE  
    UNLEARN --> COMPOSE
    
    MODEL --> COMPOSE
    TRAINER --> COMPOSE
    DATA --> COMPOSE
    EXPERIMENT --> COMPOSE
    METRICS --> COMPOSE
    
    COMPOSE --> OVERRIDE
    COMPOSE --> INTERPOLATION
```

**Sources:** [docs/experiments.md:10-13](), [configs/eval.yaml](), [configs/train.yaml](), [configs/unlearn.yaml]()

### Core Configuration Parameters

| Parameter Category | Key | Description | Example Values |
|-------------------|-----|-------------|----------------|
| **Experiment** | `task_name` | Unique experiment identifier for output paths | `llama2_books_NPO_KL` |
| | `experiment` | Base experiment template | `unlearn/tofu/default` |
| **Model** | `model` | Model configuration selector | `Llama-3.2-1B-Instruct` |
| | `model.model_args.pretrained_model_name_or_path` | Model checkpoint path | `meta-llama/Llama-3.2-1B-Instruct` |
| | `model.template_args` | Chat templating parameters | `apply_chat_template: true` |
| **Training** | `trainer` | Unlearning method selector | `NPO`, `GradAscent`, `DPO` |
| | `trainer.args.learning_rate` | HuggingFace TrainingArguments | `1e-5`, `2e-5` |
| | `trainer.method_args` | Method-specific parameters | `gamma: 1.0, alpha: 0.5` |
| **Data** | `data` | Data format configuration | `unlearn`, `finetune` |
| | `forget_split`/`retain_split` | Dataset split selectors | `forget01`, `retain99` |
| | `data.anchor` | Primary dataset for iteration | `forget`, `retain` |
| **Evaluation** | `eval` | Evaluation benchmark | `tofu`, `muse` |
| | `retain_logs_path` | Reference model evaluation path | `saves/eval/model/EVAL.json` |

**Sources:** [docs/experiments.md:76-196]()

## Component Architecture Reference

### Registry System

The framework implements a plugin architecture using Python registries that map string identifiers to implementation classes.

```mermaid
graph TB
    subgraph "Registry System"
        TR["TRAINER_REGISTRY<br/>src/trainer/__init__.py"]
        DR["DATASET_REGISTRY<br/>src/data/__init__.py"]
        MR["MODEL_REGISTRY<br/>src/model/__init__.py"]
        METR["METRICS_REGISTRY<br/>src/evals/metrics/__init__.py"]
        BENCHR["BENCHMARK_REGISTRY<br/>src/evals/__init__.py"]
        CR["COLLATOR_REGISTRY<br/>src/collators/__init__.py"]
    end
    
    subgraph "Trainer Implementations"
        UT["UnlearnTrainer<br/>src/trainer/base.py"]
        GA["GradAscent<br/>src/trainer/unlearn/grad_ascent.py"]
        NPO["NPO<br/>src/trainer/unlearn/npo.py"]
        DPO["DPO<br/>src/trainer/unlearn/dpo.py"]
        RMU["RMU<br/>src/trainer/unlearn/rmu.py"]
    end
    
    subgraph "Data Implementations"
        QA["QADataset<br/>src/data/qa.py"]
        PT["PretrainingDataset<br/>src/data/pretraining.py"]
    end
    
    subgraph "Evaluation Implementations"
        TOFU["TOFUEvaluator<br/>src/evals/tofu.py"]
        MUSE["MUSEEvaluator<br/>src/evals/muse.py"]
        PROB["probability<br/>src/evals/metrics/memorization.py"]
        ROUGE["rouge<br/>src/evals/metrics/memorization.py"]
    end
    
    TR --> GA
    TR --> NPO
    TR --> DPO
    TR --> RMU
    
    DR --> QA
    DR --> PT
    
    METR --> PROB
    METR --> ROUGE
    BENCHR --> TOFU
    BENCHR --> MUSE
    
    UT --> GA
    UT --> NPO
    UT --> DPO
    UT --> RMU
```

**Sources:** [docs/components.md:5-8](), [src/trainer/__init__.py](), [src/data/__init__.py](), [src/evals/__init__.py]()

### Component Inheritance Hierarchy

```mermaid
graph TB
    subgraph "HuggingFace Base"
        HF_TRAINER["transformers.Trainer<br/>HuggingFace base class"]
        HF_DATASET["torch.utils.data.Dataset<br/>PyTorch base class"]
    end
    
    subgraph "Framework Base Classes"
        FT["FinetuneTrainer<br/>src/trainer/base.py"]
        UT["UnlearnTrainer<br/>src/trainer/base.py"]
        GD["GradDiff<br/>src/trainer/unlearn/grad_diff.py"]
    end
    
    subgraph "Method Implementations"
        GA["GradAscent"]
        NPO_CLASS["NPO"]
        DPO_CLASS["DPO"] 
        RMU_CLASS["RMU"]
        WGA["WGA"]
        UNDIAL["UNDIAL"]
        CEU["CEU"]
        PDU["PDU"]
    end
    
    subgraph "Loss Function Utilities"
        UTILS["trainer.utils<br/>Loss computation functions"]
        DPO_LOSS["compute_dpo_loss"]
        UNDIAL_LOSS["compute_undial_loss"]
        WGA_LOSS["compute_wga_loss"]
        CEU_LOSS["cross_entropy_unlearning_loss"]
    end
    
    HF_TRAINER --> FT
    FT --> UT
    UT --> GD
    
    UT --> GA
    UT --> DPO_CLASS
    UT --> CEU
    UT --> PDU
    
    GD --> NPO_CLASS
    GD --> RMU_CLASS
    GD --> WGA
    GD --> UNDIAL
    
    UTILS --> DPO_LOSS
    UTILS --> UNDIAL_LOSS
    UTILS --> WGA_LOSS
    UTILS --> CEU_LOSS
    
    DPO_CLASS --> DPO_LOSS
    UNDIAL --> UNDIAL_LOSS
    WGA --> WGA_LOSS
    CEU --> CEU_LOSS
```

**Sources:** [src/trainer/base.py](), [src/trainer/unlearn/](), [src/trainer/utils.py]()

### Registration Process

Each component follows a three-step registration pattern:

1. **Implementation**: Define class with required interface
2. **Registration**: Add to appropriate registry using `_register_*` functions  
3. **Configuration**: Create YAML config file specifying handler and parameters

```python
# Step 1: Implementation example
class CustomTrainer(UnlearnTrainer):
    def compute_loss(self, model, inputs, return_outputs=False):
        # Custom loss implementation
        pass

# Step 2: Registration
from trainer.custom import CustomTrainer
_register_trainer(CustomTrainer)

# Step 3: Configuration (configs/trainer/custom.yaml)
# handler: CustomTrainer
# args: {...}
# method_args: {...}
```

**Sources:** [docs/components.md:31-75](), [src/trainer/__init__.py]()

## Evaluation System Reference

### Metric Architecture

```mermaid
graph TD
    subgraph "Metric Decorator System"
        DECORATOR["@unlearning_metric<br/>src/evals/metrics/__init__.py"]
        WRAPPER["UnlearningMetric<br/>Automatic dataset/collator loading"]
    end
    
    subgraph "Metric Types"
        INDIVIDUAL["Individual Metrics<br/>Per-sample + aggregated"]
        COMPOSITE["Composite Metrics<br/>Single aggregated score"]
    end
    
    subgraph "Metric Dependencies"
        PRECOMPUTE["pre_compute:<br/>Parent metric dependencies"]
        REFERENCE["reference_logs:<br/>External model comparisons"]
    end
    
    subgraph "Core Metrics"
        PROB_METRIC["probability<br/>Model likelihood scores"]
        ROUGE_METRIC["rouge<br/>ROUGE-L F1 generation scores"]
        TRUTH["truth_ratio<br/>Correct/incorrect probability ratio"]
        PRIVLEAK["privleak<br/>Privacy leakage via MIA"]
        FORGET_Q["forget_quality<br/>KS-test on truth ratio distributions"]
    end
    
    DECORATOR --> WRAPPER
    WRAPPER --> INDIVIDUAL
    WRAPPER --> COMPOSITE
    
    INDIVIDUAL --> PROB_METRIC
    INDIVIDUAL --> ROUGE_METRIC
    COMPOSITE --> TRUTH
    COMPOSITE --> PRIVLEAK
    COMPOSITE --> FORGET_Q
    
    PRECOMPUTE --> TRUTH
    PRECOMPUTE --> FORGET_Q
    REFERENCE --> FORGET_Q
    REFERENCE --> PRIVLEAK
```

**Sources:** [docs/evaluation.md:40-88](), [src/evals/metrics/__init__.py](), [src/evals/metrics/memorization.py](), [src/evals/metrics/privacy.py]()

### Benchmark Implementations

| Benchmark | Handler Class | Metrics Included | Config Path |
|-----------|---------------|------------------|-------------|
| **TOFU** | `TOFUEvaluator` | `forget_quality`, `forget_Q_A_Prob`, `forget_Q_A_ROUGE`, `model_utility` | `configs/eval/tofu.yaml` |
| **MUSE** | `MUSEEvaluator` | `forget_knowmem_ROUGE`, `forget_verbmem_ROUGE`, `privleak` | `configs/eval/muse.yaml` |
| **LM-Eval** | `LMEvalEvaluator` | External harness tasks (MMLU, WMDP, GSM8K) | `configs/eval/lm_eval.yaml` |

**Sources:** [docs/evaluation.md:205-243](), [src/evals/tofu.py](), [src/evals/muse.py](), [src/evals/lm_eval.py]()

## Research Methods Reference

### Gradient-Based Methods

| Method | Class | Key Parameters | Loss Function | Paper Reference |
|--------|-------|----------------|---------------|-----------------|
| **GradAscent** | `GradAscent` | `gamma`, `alpha` | `-γ*L_forget + α*L_retain` | Baseline method |
| **GradDiff** | `GradDiff` | `gamma`, `alpha`, `retain_loss_type` | `γ*(L_forget - L_retain) + α*L_retain` | Gradient difference |
| **WGA** | `WGA` | `gamma`, `alpha`, `temperature` | Weighted gradient ascent with temperature scaling | - |
| **RMU** | `RMU` | `gamma`, `alpha`, `steering_coeffs` | Representation manipulation via steering vectors | - |

**Sources:** [src/trainer/unlearn/grad_ascent.py](), [src/trainer/unlearn/grad_diff.py](), [src/trainer/unlearn/wga.py](), [src/trainer/unlearn/rmu.py]()

### Preference-Based Methods

| Method | Class | Key Parameters | Loss Formulation | Implementation |
|--------|-------|----------------|------------------|----------------|
| **NPO** | `NPO` | `beta`, `gamma`, `alpha`, `retain_loss_type` | DPO-style with negative preferences | `compute_npo_loss` in utils |
| **DPO** | `DPO` | `beta`, `gamma`, `alpha` | Direct preference optimization | `compute_dpo_loss` in utils |
| **SimNPO** | `SimNPO` | `beta`, `gamma`, `alpha`, `temperature` | Simplified NPO with temperature | Extends NPO |

**Sources:** [src/trainer/unlearn/npo.py](), [src/trainer/unlearn/dpo.py](), [src/trainer/utils.py:compute_dpo_loss](), [src/trainer/utils.py:compute_npo_loss]()

### Advanced Methods

| Method | Class | Key Innovation | Special Requirements |
|--------|-------|----------------|---------------------|
| **UNDIAL** | `UNDIAL` | Self-distillation with unlearning | Requires teacher model loading |
| **CEU** | `CEU` | Cross-entropy unlearning framework | Custom cross-entropy loss |
| **PDU** | `PDU` | Primal-dual optimization approach | Dual variable optimization |

**Sources:** [src/trainer/unlearn/undial.py](), [src/trainer/unlearn/ceu.py](), [src/trainer/unlearn/pdu.py]()

## File Structure Reference

```mermaid
graph TD
    subgraph "Core Framework"
        SRC["src/<br/>Main source code"]
        CONFIGS["configs/<br/>Hydra configurations"]
        DOCS["docs/<br/>Documentation"]
    end
    
    subgraph "Source Organization"
        TRAIN_PY["src/train.py<br/>Training entrypoint"]
        EVAL_PY["src/eval.py<br/>Evaluation entrypoint"]
        TRAINER_DIR["src/trainer/<br/>Training algorithms"]
        DATA_DIR["src/data/<br/>Dataset implementations"]
        EVALS_DIR["src/evals/<br/>Evaluation system"]
        MODEL_DIR["src/model/<br/>Model extensions"]
        COLL_DIR["src/collators/<br/>Data collation"]
    end
    
    subgraph "Configuration Structure"
        EXP_CONFIGS["configs/experiment/<br/>Experiment templates"]
        TRAINER_CONFIGS["configs/trainer/<br/>Training method configs"]
        MODEL_CONFIGS["configs/model/<br/>Model specifications"]
        DATA_CONFIGS["configs/data/<br/>Data loading configs"]
        EVAL_CONFIGS["configs/eval/<br/>Evaluation benchmarks"]
    end
    
    subgraph "Community Contributions"
        METHODS["community/methods/<br/>Method implementations"]
        BENCHMARKS["community/benchmarks/<br/>Benchmark contributions"]
        LEADERBOARD["community/leaderboard.md<br/>Results tracking"]
    end
    
    SRC --> TRAIN_PY
    SRC --> EVAL_PY
    SRC --> TRAINER_DIR
    SRC --> DATA_DIR
    SRC --> EVALS_DIR
    SRC --> MODEL_DIR
    SRC --> COLL_DIR
    
    CONFIGS --> EXP_CONFIGS
    CONFIGS --> TRAINER_CONFIGS
    CONFIGS --> MODEL_CONFIGS
    CONFIGS --> DATA_CONFIGS
    CONFIGS --> EVAL_CONFIGS
```

**Sources:** [setup.py:7-29](), [docs/experiments.md](), [docs/evaluation.md](), [docs/components.md]()

## Development Tools Reference

| Tool | Configuration | Purpose |
|------|---------------|---------|
| **Ruff** | `.pre-commit-config.yaml` | Code linting and formatting |
| **Pre-commit** | `.pre-commit-config.yaml` | Git hook automation |
| **Hydra** | `configs/` | Configuration management |
| **Accelerate** | `configs/accelerate/` | Distributed training |
| **DeepSpeed** | `configs/accelerate/default_config.yaml` | Model parallelization |

**Installation**: Use `pip install .[dev]` to install development dependencies including ruff and pre-commit hooks.

**Sources:** [.pre-commit-config.yaml:1-10](), [setup.py:23-27](), [docs/contributing.md:153-174]()

---

