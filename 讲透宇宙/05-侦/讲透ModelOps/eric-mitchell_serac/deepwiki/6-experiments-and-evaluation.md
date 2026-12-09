<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/serac · page 6 Experiments and Evaluation · fetched 2026-11-28 -->

# Experiments and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [config/experiment/fnli.yaml](config/experiment/fnli.yaml)
- [config/experiment/qa.yaml](config/experiment/qa.yaml)
- [config/experiment/sent.yaml](config/experiment/sent.yaml)

</details>



This page provides an overview of the experimental framework and evaluation infrastructure in SERAC. It covers the configuration-driven approach to running model editing experiments, the hierarchical structure of experiment configurations, and the general workflow for conducting evaluations across different tasks and algorithms.

For detailed information about specific experiment types, see [Experiment Types](#6.1). For model-specific configurations, see [Model Configurations](#6.2). For practical guidance on executing experiments, see [Running Experiments](#6.3).

## Experimental Framework Overview

The SERAC framework implements a comprehensive experimental system built on Hydra configuration management. This system enables systematic evaluation of different model editing algorithms across multiple tasks and model architectures through a flexible, composable configuration approach.

### Configuration Hierarchy

The experimental configuration follows a four-tier hierarchy that allows for modular combination of components:

```mermaid
graph TD
    GlobalConfig["config.yaml<br/>Global Settings"] --> HydraManager["Hydra Configuration Manager"]
    
    AlgConfigs["Algorithm Configs<br/>alg/*.yaml"] --> HydraManager
    ModelConfigs["Model Configs<br/>model/*.yaml"] --> HydraManager  
    ExpConfigs["Experiment Configs<br/>experiment/*.yaml"] --> HydraManager
    
    HydraManager --> RuntimeConfig["Runtime Configuration<br/>Merged Parameters"]
    
    RuntimeConfig --> ExperimentExecution["python -m run<br/>+alg=ALG +experiment=EXP +model=MODEL"]
```

**Configuration Structure and Parameter Flow**

```mermaid
graph LR
    subgraph "Global Parameters"
        GlobalParams["lr: 1e-5<br/>edit_lr: 1e-2<br/>batch_size: 2<br/>max_iters: 1000000<br/>device: cuda"]
    end
    
    subgraph "Experiment-Specific"
        FNLI["fnli.yaml<br/>task: fnli<br/>dataset: fnli<br/>cbase: 1.0"]
        QA["qa.yaml<br/>task: qa<br/>dataset: zsre<br/>cbase: 1.0"]  
        SENT["sent.yaml<br/>task: sent<br/>dataset: sentiment"]
    end
    
    subgraph "Algorithm-Specific"
        ALG_REP["rep.yaml<br/>Algorithm Parameters"]
        ALG_ENN["enn.yaml<br/>Algorithm Parameters"]
        ALG_FT["ft.yaml<br/>Algorithm Parameters"]
    end
    
    subgraph "Model-Specific"
        MODEL_BERT["bert-base.yaml<br/>Model Parameters"]
        MODEL_T5["t5large.yaml<br/>Model Parameters"]
        MODEL_BLENDER["blender-small.yaml<br/>Model Parameters"]
    end
    
    GlobalParams --> RuntimeMerge["Merged Runtime Config"]
    FNLI --> RuntimeMerge
    QA --> RuntimeMerge  
    SENT --> RuntimeMerge
    ALG_REP --> RuntimeMerge
    ALG_ENN --> RuntimeMerge
    ALG_FT --> RuntimeMerge
    MODEL_BERT --> RuntimeMerge
    MODEL_T5 --> RuntimeMerge
    MODEL_BLENDER --> RuntimeMerge
```

Sources: [config/config.yaml:1-78](), [config/experiment/fnli.yaml:1-6](), [config/experiment/qa.yaml:1-6](), [config/experiment/sent.yaml:1-6]()

## Core Configuration Parameters

The main configuration file defines several categories of parameters that control experimental behavior:

### Training and Optimization Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `lr` | `1e-5` | Base learning rate for model training |
| `edit_lr` | `1e-2` | Learning rate for edit-specific operations |
| `batch_size` | `2` | Training batch size |
| `edit_bs` | `1` | Edit batch size |
| `accumulate_bs` | `10` | Gradient accumulation batch size |
| `max_iters` | `1000000` | Maximum training iterations |

### Loss Function Coefficients

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `cedit` | `0.1` | Coefficient for edit loss |
| `cloc` | `1.0` | Coefficient for locality loss |
| `cbase` | `1.0` | Coefficient for base model loss |

### Evaluation and Monitoring

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `log_interval` | `100` | Logging frequency during training |
| `val_interval` | `5000` | Validation frequency |
| `val_steps` | `500` | Number of validation steps |
| `early_stop_patience` | `40000` | Early stopping patience |
| `early_stop_key` | `"loss/total_edit_val"` | Metric for early stopping |

Sources: [config/config.yaml:1-41]()

## Data Configuration System

The framework supports flexible data configuration through the `data` section, allowing for different dataset paths and processing options:

### Dataset Path Configuration

```mermaid
graph TD
    DataConfig["data:<br/>Configuration Block"] --> ZSREPath["zsre_path:<br/>${hydra:runtime.cwd}/data/zsre/structured_zeroshot-{}-new_annotated_final.jsonl"]
    DataConfig --> NQPath["nq_path:<br/>${hydra:runtime.cwd}/data/nq"]
    DataConfig --> ZSREImplPath["zsre_impl_path:<br/>${hydra:runtime.cwd}/data/zsre/impl_{}.json"]
    DataConfig --> ZSREYNPath["zsre_yn_path:<br/>${hydra:runtime.cwd}/data/zsre/zsre_yn_{}.txt"]
    
    ZSREPath --> ZSREDataset["ZSRE Dataset<br/>Zero-Shot Relation Extraction"]
    NQPath --> NQDataset["NQ Dataset<br/>Natural Questions"]
    ZSREImplPath --> ZSREImpl["ZSRE Implications"]
    ZSREYNPath --> ZSREYN["ZSRE Yes/No Questions"]
```

### Data Processing Options

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `rephrase` | `true` | Enable data rephrasing |
| `wiki_webtext` | `true` | Use Wikipedia web text |
| `n_edits` | `1` | Number of edits per example |
| `hard_neg` | `false` | Enable hard negative sampling |
| `hard_neg_neighbors` | `100` | Number of hard negative neighbors |

Sources: [config/config.yaml:45-66]()

## Experiment Execution Workflow

The experimental workflow follows a structured pipeline from configuration loading through model training and evaluation:

```mermaid
graph TB
    subgraph "Initialization Phase"
        ConfigLoad["Load Hydra Config<br/>Merge Parameters"]
        ModelInit["Initialize Base Model<br/>get_model()"]
        DatasetInit["Initialize Dataset<br/>Task-specific Dataset Class"]
    end
    
    subgraph "Training Phase"
        AlgInit["Initialize Algorithm<br/>EditableModel Subclass"]
        TrainLoop["Training Loop<br/>max_iters iterations"]
        ValCheck["Validation Check<br/>Every val_interval steps"]
        EarlyStop["Early Stopping Check<br/>early_stop_patience"]
    end
    
    subgraph "Evaluation Phase"
        FinalEval["Final Evaluation<br/>eval.final_eval: True"]
        MetricsCalc["Calculate Metrics<br/>Task-specific Metrics"]
        ResultsLog["Log Results<br/>Hydra Output Directory"]
    end
    
    subgraph "Output Management"
        HydraOutput["Hydra Output Dir<br/>./outputs/{timestamp}_{uuid}"]
        ModelSave["Model Checkpoints<br/>Every model_save_pt steps"]
        ResultsDir["Results Directory<br/>results_dir parameter"]
    end
    
    ConfigLoad --> ModelInit
    ModelInit --> DatasetInit
    DatasetInit --> AlgInit
    
    AlgInit --> TrainLoop
    TrainLoop --> ValCheck
    ValCheck --> EarlyStop
    ValCheck --> TrainLoop
    EarlyStop --> FinalEval
    
    FinalEval --> MetricsCalc
    MetricsCalc --> ResultsLog
    
    TrainLoop --> ModelSave
    ResultsLog --> HydraOutput
    ResultsLog --> ResultsDir
```

Sources: [config/config.yaml:72-78](), [config/config.yaml:67-71]()

## Evaluation Configuration

The evaluation system is controlled through the `eval` configuration block and supports comprehensive model assessment:

### Evaluation Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `eval.verbose` | `True` | Enable verbose evaluation output |
| `eval.log_interval` | `100` | Evaluation logging frequency |
| `eval.final_eval` | `True` | Perform final evaluation after training |

### Additional Evaluation Controls

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `eval_only` | `False` | Skip training and only evaluate |
| `log_errors` | `False` | Log detailed error information |
| `save` | `False` | Save model checkpoints |

Sources: [config/config.yaml:67-71](), [config/config.yaml:36-39]()

## Output and Logging Management

The framework uses Hydra's built-in output management system to organize experimental results:

### Directory Structure

```mermaid
graph TD
    RootDir["./outputs/"] --> TimestampDir["{timestamp}_{uuid}/"]
    TimestampDir --> ConfigFiles["Config Files<br/>.hydra/"]
    TimestampDir --> LogFiles["Log Files<br/>Training Logs"]
    TimestampDir --> Checkpoints["Model Checkpoints<br/>Every model_save_pt steps"]
    TimestampDir --> Results["Results Files<br/>Evaluation Metrics"]
    
    SweepMode["Sweep Mode"] --> SweepDir["./outputs/{timestamp}/"]
    SweepDir --> JobDirs["{hydra.job.num}/<br/>Individual Job Results"]
```

### Hydra Configuration

The Hydra configuration enables automatic experiment organization and parameter tracking:

- **Run Directory**: `./outputs/${now:%Y-%m-%d_%H-%M-%S_%f${uuid:}}`
- **Sweep Directory**: `./outputs/${now:%Y-%m-%d_%H-%M-%S_%f}`
- **Job Subdirectory**: `${hydra.job.num}`

Sources: [config/config.yaml:72-78]()

---

