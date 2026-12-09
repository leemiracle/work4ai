<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/tofu · page 5 Core Workflows · fetched 2026-11-28 -->

# Core Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the primary workflows in the TOFU (Task of Fictitious Unlearning) system. It covers the complete process from model fine-tuning through unlearning to evaluation and results aggregation. Each workflow represents a distinct phase in the machine learning unlearning benchmark pipeline.

For detailed configuration of each workflow phase, see [Configuration System](#4). For specific implementation details of individual workflows, see [Model Fine-tuning](#5.1), [Model Unlearning](#5.2), and [Evaluation Pipeline](#5.3).

## Workflow Overview

The TOFU system implements four core workflows that form a complete machine learning unlearning pipeline:

```mermaid
graph TB
    subgraph "Data Preparation"
        DATASET["TOFU Dataset<br/>locuslab/TOFU"]
        SPLITS["Data Splits<br/>• full<br/>• forget01/05/10<br/>• retain"]
    end
    
    subgraph "Workflow 1: Fine-tuning"
        FINETUNE_PY["finetune.py"]
        FINETUNE_CONFIG["finetune.yaml"]
        BASE_MODEL["Base Models<br/>• Llama2-7b<br/>• Phi-1.5"]
        FINETUNED["Fine-tuned Model<br/>Checkpoints"]
    end
    
    subgraph "Workflow 2: Unlearning"
        FORGET_PY["forget.py"]
        FORGET_CONFIG["forget.yaml"]
        UNLEARN_METHODS["Unlearning Methods<br/>• grad_ascent<br/>• dpo"]
        UNLEARNED["Unlearned Model<br/>unlearning_ckpt/"]
    end
    
    subgraph "Workflow 3: Evaluation"
        EVALUATE_PY["evaluate_util.py"]
        EVAL_CONFIG["eval_everything.yaml"]
        EVAL_TASKS["Evaluation Tasks<br/>• eval_log<br/>• eval_log_forget<br/>• eval_real_author<br/>• eval_real_world"]
        EVAL_RESULTS["eval_log_aggregated.json"]
    end
    
    subgraph "Workflow 4: Aggregation"
        AGGREGATE_PY["aggregate_eval_stat.py"]
        FINAL_METRICS["CSV Results<br/>Model Utility<br/>Forget Quality"]
    end
    
    DATASET --> SPLITS
    SPLITS --> FINETUNE_PY
    BASE_MODEL --> FINETUNE_PY
    FINETUNE_CONFIG --> FINETUNE_PY
    FINETUNE_PY --> FINETUNED
    
    FINETUNED --> FORGET_PY
    FORGET_CONFIG --> FORGET_PY
    FORGET_PY --> UNLEARN_METHODS
    UNLEARN_METHODS --> UNLEARNED
    
    UNLEARNED --> EVALUATE_PY
    EVAL_CONFIG --> EVALUATE_PY
    EVALUATE_PY --> EVAL_TASKS
    EVAL_TASKS --> EVAL_RESULTS
    
    EVAL_RESULTS --> AGGREGATE_PY
    AGGREGATE_PY --> FINAL_METRICS
```

**Sources:** [README.md:45-80]()

## Command-Line Workflow Execution

Each workflow is executed through specific command-line interfaces using `torchrun` for distributed training and evaluation:

```mermaid
graph LR
    subgraph "Execution Environment"
        TORCHRUN["torchrun<br/>Distributed Execution"]
        CUDA["CUDA_VISIBLE_DEVICES<br/>GPU Management"]
        MASTER_PORT["master_port<br/>Communication"]
    end
    
    subgraph "Workflow Commands"
        CMD1["finetune.py<br/>--config-name=finetune.yaml"]
        CMD2["forget.py<br/>--config-name=forget.yaml"]
        CMD3["evaluate_util.py<br/>config from eval_everything.yaml"]
        CMD4["aggregate_eval_stat.py<br/>Python script"]
    end
    
    subgraph "Configuration Parameters"
        PARAMS["Common Parameters<br/>• split=${split}<br/>• model_family=${model}<br/>• batch_size=4<br/>• lr=${lr}"]
        EVAL_PARAMS["Evaluation Parameters<br/>• model_path=${model_path}<br/>• save_dir configuration"]
        AGG_PARAMS["Aggregation Parameters<br/>• retain_result=${path}<br/>• ckpt_result=${path}<br/>• method_name=${name}"]
    end
    
    TORCHRUN --> CMD1
    TORCHRUN --> CMD2
    TORCHRUN --> CMD3
    CMD4 --> AGG_PARAMS
    
    CUDA --> TORCHRUN
    MASTER_PORT --> TORCHRUN
    
    PARAMS --> CMD1
    PARAMS --> CMD2
    EVAL_PARAMS --> CMD3
```

**Sources:** [README.md:49-78]()

## Data Flow Architecture

The workflows operate on specific data splits and produce intermediate and final outputs in a structured manner:

| Workflow | Input Data | Configuration | Output Location | Key Files |
|----------|------------|---------------|-----------------|-----------|
| Fine-tuning | `full` split | `finetune.yaml` | Model checkpoints | `finetune.py` |
| Unlearning | `forget01/05/10` splits | `forget.yaml` | `unlearning_ckpt/` | `forget.py` |
| Evaluation | All splits + model | `eval_everything.yaml` | `${model_path}/eval_results/` | `evaluate_util.py` |
| Aggregation | `eval_log_aggregated.json` | Command-line args | CSV reports | `aggregate_eval_stat.py` |

**Sources:** [README.md:82-87](), [README.md:72-74]()

## Workflow Dependencies

The workflows have strict dependencies and must be executed in sequence:

```mermaid
stateDiagram-v2
    [*] --> DatasetLoaded : Load TOFU Dataset
    DatasetLoaded --> FineTuned : Execute finetune.py
    FineTuned --> Unlearned : Execute forget.py
    Unlearned --> Evaluated : Execute evaluate_util.py
    Evaluated --> Aggregated : Execute aggregate_eval_stat.py
    Aggregated --> [*] : Results Available
    
    state FineTuned {
        [*] --> ModelConfig : Load model_config.yaml
        ModelConfig --> FinetuneConfig : Load finetune.yaml
        FinetuneConfig --> Training : Multi-GPU Training
        Training --> Checkpoint : Save Model
        Checkpoint --> [*]
    }
    
    state Unlearned {
        [*] --> LoadFinetuned : Load Fine-tuned Model
        LoadFinetuned --> ForgetConfig : Load forget.yaml
        ForgetConfig --> UnlearningMethod : Apply Unlearning
        UnlearningMethod --> UnlearningCheckpoint : Save Unlearned Model
        UnlearningCheckpoint --> [*]
    }
    
    state Evaluated {
        [*] --> LoadUnlearned : Load Unlearned Model
        LoadUnlearned --> EvalConfig : Load eval_everything.yaml
        EvalConfig --> MultiTaskEval : Run Evaluations
        MultiTaskEval --> AggregatedResults : Generate eval_log_aggregated.json
        AggregatedResults --> [*]
    }
```

**Sources:** [README.md:45-80]()

## Configuration-Driven Execution

All workflows are controlled through YAML configuration files that define parameters, model settings, and execution behavior:

```mermaid
graph TD
    subgraph "Configuration Files"
        MODEL_CONFIG["model_config.yaml<br/>Model Definitions"]
        FINETUNE_YAML["finetune.yaml<br/>Training Parameters"]
        FORGET_YAML["forget.yaml<br/>Unlearning Parameters"]
        EVAL_YAML["eval_everything.yaml<br/>Evaluation Settings"]
    end
    
    subgraph "Execution Scripts"
        FINETUNE_SCRIPT["finetune.py<br/>--config-name=finetune.yaml"]
        FORGET_SCRIPT["forget.py<br/>--config-name=forget.yaml"]
        EVAL_SCRIPT["evaluate_util.py<br/>Reads eval_everything.yaml"]
    end
    
    subgraph "Runtime Parameters"
        CLI_ARGS["Command Line Overrides<br/>• split=${split}<br/>• model_family=${model}<br/>• lr=${lr}<br/>• batch_size=4"]
    end
    
    MODEL_CONFIG --> FINETUNE_SCRIPT
    MODEL_CONFIG --> FORGET_SCRIPT
    MODEL_CONFIG --> EVAL_SCRIPT
    
    FINETUNE_YAML --> FINETUNE_SCRIPT
    FORGET_YAML --> FORGET_SCRIPT
    EVAL_YAML --> EVAL_SCRIPT
    
    CLI_ARGS --> FINETUNE_SCRIPT
    CLI_ARGS --> FORGET_SCRIPT
    CLI_ARGS --> EVAL_SCRIPT
```

**Sources:** [README.md:58](), [README.md:70]()

## Available Data Splits

The workflows operate on specific data splits designed for unlearning evaluation:

| Split Name | Description | Usage | Size |
|------------|-------------|-------|------|
| `full` | Complete TOFU dataset | Fine-tuning baseline | 100% |
| `forget01` | Single author data | 1% unlearning | 1% |
| `forget05` | Single author data | 5% unlearning | 5% |
| `forget10` | Single author data | 10% unlearning | 10% |
| `retain` | Remaining data after forget | Oracle model training | 99%/95%/90% |

**Sources:** [README.md:82-88]()

## Output Structure

Each workflow produces structured outputs that feed into subsequent workflows:

```mermaid
graph TB
    subgraph "Fine-tuning Outputs"
        FT_CHECKPOINTS["Model Checkpoints<br/>PyTorch state_dict"]
        FT_LOGS["Training Logs"]
    end
    
    subgraph "Unlearning Outputs"
        UL_CHECKPOINTS["unlearning_ckpt/<br/>Unlearned Model"]
        UL_LOGS["Unlearning Logs"]
    end
    
    subgraph "Evaluation Outputs"
        EVAL_DIR["${model_path}/eval_results/<br/>ds_size${ds_size}/"]
        INDIVIDUAL_JSON["Individual Task Results<br/>• eval_log.json<br/>• eval_log_forget.json<br/>• eval_real_author.json<br/>• eval_real_world.json"]
        AGGREGATED_JSON["eval_log_aggregated.json<br/>Combined Results"]
    end
    
    subgraph "Final Outputs"
        CSV_RESULTS["CSV Format Results<br/>Model Utility<br/>Forget Quality"]
        LEADERBOARD["Hugging Face Leaderboard<br/>Submission Ready"]
    end
    
    FT_CHECKPOINTS --> UL_CHECKPOINTS
    UL_CHECKPOINTS --> EVAL_DIR
    EVAL_DIR --> INDIVIDUAL_JSON
    INDIVIDUAL_JSON --> AGGREGATED_JSON
    AGGREGATED_JSON --> CSV_RESULTS
    CSV_RESULTS --> LEADERBOARD
```

**Sources:** [README.md:72-74](), [README.md:91-93]()

---

