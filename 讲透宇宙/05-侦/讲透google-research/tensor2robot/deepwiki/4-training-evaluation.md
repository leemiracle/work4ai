<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tensor2robot · page 4 Training & Evaluation · fetched 2026-11-24 -->

# Training & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/run_collect_eval.py](bin/run_collect_eval.py)
- [bin/run_t2r_trainer.py](bin/run_t2r_trainer.py)
- [export_generators/abstract_export_generator_test.py](export_generators/abstract_export_generator_test.py)
- [hooks/gin_config_hook_builder.py](hooks/gin_config_hook_builder.py)
- [hooks/golden_values_hook_builder.py](hooks/golden_values_hook_builder.py)
- [policies/policies.py](policies/policies.py)
- [preprocessors/abstract_preprocessor.py](preprocessors/abstract_preprocessor.py)
- [research/dql_grasping_lib/run_env.py](research/dql_grasping_lib/run_env.py)
- [utils/t2r_test_fixture.py](utils/t2r_test_fixture.py)
- [utils/train_eval.py](utils/train_eval.py)

</details>



This page covers the training and evaluation infrastructure in Tensor2Robot (T2R), including the core orchestration system, estimator integration, and evaluation loops. The training system coordinates between data pipelines, models, and serving infrastructure to provide a complete ML workflow.

For information about data pipeline components, see [Data Pipeline](#3). For model serving and inference details, see [Model Serving & Inference](#5). For specific training hooks and monitoring, see [Training Hooks & Monitoring](#4.3).

## Training Infrastructure Overview

The T2R training infrastructure centers around the `train_eval_model` function, which orchestrates training and evaluation using TensorFlow's Estimator API. The system supports both standard CPU/GPU training and TPU acceleration through specialized wrappers.

```mermaid
graph TB
    subgraph "Training Orchestration"
        TEM["train_eval_model()"]
        CE["create_estimator()"]
        CTE["create_tpu_estimator()"]
        
        TEM --> CE
        TEM --> CTE
    end
    
    subgraph "Input Processing"
        IGT["input_generator_train"]
        IGE["input_generator_eval"]
        PIGI["provide_input_generator_with_model_information()"]
        
        IGT --> PIGI
        IGE --> PIGI
    end
    
    subgraph "Estimator API"
        EST["tf.Estimator"]
        TPUEST["TPUEstimator"]
        TS["TrainSpec"]
        ES["EvalSpec"]
        
        CE --> EST
        CTE --> TPUEST
        EST --> TS
        EST --> ES
        TPUEST --> TS
        TPUEST --> ES
    end
    
    subgraph "Model Components"
        T2R["T2RModel"]
        TPUW["TPUT2RModelWrapper"]
        MF["model_fn"]
        
        T2R --> TPUW
        T2R --> MF
        TPUW --> MF
    end
    
    TEM --> IGT
    TEM --> IGE
    PIGI --> T2R
    MF --> EST
    MF --> TPUEST
```

**Sources**: [utils/train_eval.py:424-614](), [utils/train_eval.py:132-204]()

## Training and Evaluation Flow

The training process follows a structured pipeline that integrates data loading, model specification, and evaluation. The system can operate in training-only, evaluation-only, or combined training-and-evaluation modes.

### Core Training Loop

```mermaid
flowchart LR
    subgraph "Data Preparation"
        FP["File Patterns"] --> IG["Input Generator"]
        IG --> PIGI["provide_input_generator_with_model_information()"]
        PIGI --> DS["Dataset Input Function"]
    end
    
    subgraph "Model Setup"
        T2R["T2RModel"] --> PS["print_specification()"]
        T2R --> MF["model_fn"]
        PS --> SPEC["Feature/Label Specs"]
    end
    
    subgraph "Training Execution"
        DS --> TS["TrainSpec"]
        MF --> EST["Estimator"]
        TS --> TL["Training Loop"]
        EST --> TL
        TL --> CP["Checkpoints"]
    end
    
    subgraph "Evaluation"
        DS --> ES["EvalSpec"]
        ES --> EL["Evaluation Loop"]
        EL --> METRICS["Metrics"]
        EL --> EXP["Model Export"]
    end
    
    PIGI --> T2R
    EST --> ES
    CP --> EL
```

The `train_eval_model` function coordinates this entire flow, handling three main execution modes:

1. **Training + Evaluation**: Uses `tf.estimator.train_and_evaluate()` for concurrent training and evaluation
2. **Training Only**: Runs `estimator.train()` with specified training hooks
3. **Evaluation Only**: Runs continuous evaluation with `estimator.evaluate()` or one-time evaluation

**Sources**: [utils/train_eval.py:424-614](), [utils/train_eval.py:97-128]()

### Specification Validation

Before training begins, the system validates model specifications to ensure compatibility between input generators and models:

```mermaid
graph TB
    subgraph "Specification Flow"
        T2R["T2RModel"] --> PP["Preprocessor"]
        PP --> IFS["get_in_feature_specification()"]
        PP --> ILS["get_in_label_specification()"]
        PP --> OFS["get_out_feature_specification()"]
        PP --> OLS["get_out_label_specification()"]
        
        T2R --> MFS["get_feature_specification()"]
        T2R --> MLS["get_label_specification()"]
    end
    
    subgraph "Validation"
        PS["print_specification()"] --> LOG["Specification Logging"]
        IFS --> PS
        ILS --> PS
        OFS --> PS
        OLS --> PS
        MFS --> PS
        MLS --> PS
    end
    
    subgraph "Input Generator Setup"
        IG["Input Generator"] --> SSFM["set_specification_from_model()"]
        SSFM --> IFS
        SSFM --> ILS
    end
```

The `print_specification` function logs detailed specification information for debugging and validation purposes.

**Sources**: [utils/train_eval.py:73-95](), [utils/train_eval.py:97-128]()

## Estimator Integration

T2R provides unified interfaces for both standard TensorFlow Estimators and TPU Estimators, allowing seamless switching between CPU/GPU and TPU hardware.

### Estimator Creation

```mermaid
graph LR
    subgraph "Estimator Selection"
        IDT["is_device_tpu"] --> CE["create_estimator()"]
        IDT --> CTE["create_tpu_estimator()"]
    end
    
    subgraph "Standard Estimator"
        CE --> EST["tf.Estimator"]
        EST --> RC["get_run_config()"]
        EST --> MF1["model_fn"]
    end
    
    subgraph "TPU Estimator"
        CTE --> TPUEST["TPUEstimator"]
        TPUEST --> TRC["get_tpu_run_config()"]
        TPUEST --> MF2["model_fn"]
        TPUEST --> BS["Batch Size Config"]
    end
    
    subgraph "Shared Configuration"
        MD["model_dir"] --> EST
        MD --> TPUEST
        PARAMS["params"] --> EST
        PARAMS --> TPUEST
    end
```

The system automatically selects the appropriate estimator based on the model's `is_device_tpu` property and provides consistent configuration interfaces.

**Sources**: [utils/train_eval.py:177-204](), [utils/train_eval.py:132-175]()

### TPU Optimization

When using TPU hardware, T2R applies the `TPUT2RModelWrapper` to optimize model execution:

```mermaid
graph TB
    subgraph "TPU Wrapper Application"
        TEM["train_eval_model()"] --> UTW["use_tpu_tf_wrapper"]
        UTW --> TPUW["TPUT2RModelWrapper"]
        T2R["Original T2RModel"] --> TPUW
        TPUW --> OPT["Optimized Model"]
    end
    
    subgraph "TPU Optimizations"
        OPT --> BF16["bfloat16 Conversion"]
        OPT --> BATCH["Batch Optimization"]
        OPT --> COMP["Computation Optimization"]
    end
```

**Sources**: [utils/train_eval.py:477-481]()

## Data Pipeline Integration

The training system integrates closely with T2R's data pipeline through input generators, which provide standardized interfaces for data loading and preprocessing.

### Input Generator Configuration

```mermaid
flowchart TB
    subgraph "Input Generator Setup"
        IG["Input Generator"] --> PIGI["provide_input_generator_with_model_information()"]
        T2R["T2RModel"] --> PIGI
        MODE["Training Mode"] --> PIGI
        
        PIGI --> SSFM["set_specification_from_model()"]
        SSFM --> IG
    end
    
    subgraph "Dataset Creation"
        IG --> CDIF["create_dataset_input_fn()"]
        CDIF --> DATASET["tf.data.Dataset"]
        DATASET --> BATCH["Batched Data"]
    end
    
    subgraph "Mode-Specific Processing"
        TRAIN["ModeKeys.TRAIN"] --> BATCH
        EVAL["ModeKeys.EVAL"] --> BATCH
        PREDICT["ModeKeys.PREDICT"] --> BATCH
    end
```

The `provide_input_generator_with_model_information` function ensures that input generators receive the correct feature and label specifications from the model.

**Sources**: [utils/train_eval.py:97-128](), [utils/train_eval.py:488-502]()

## Model Export and Serving

During evaluation, T2R automatically exports models in multiple formats for serving and inference. The export system creates both best-performing and latest checkpoint exports.

### Export Generation

```mermaid
graph TB
    subgraph "Exporter Creation"
        CDE["create_default_exporters()"] --> EG["Export Generator"]
        EG --> NPY["Numpy Exporters"]
        EG --> TFE["TFExample Exporters"]
        EG --> SERVO["Servo Exporter"]
    end
    
    subgraph "Export Types"
        NPY --> BE1["BestExporter (numpy)"]
        NPY --> LE1["LatestExporter (numpy)"]
        TFE --> BE2["BestExporter (tf_example)"]
        TFE --> LE2["LatestExporter (tf_example)"]
        SERVO --> LE3["LatestExporter (servo)"]
    end
    
    subgraph "Comparison Functions"
        CDE --> VRS["create_valid_result_smaller()"]
        CDE --> VRL["create_valid_result_larger()"]
        VRS --> CF["compare_fn"]
        VRL --> CF
    end
    
    subgraph "Assets"
        T2R["T2RModel"] --> SPECS["Feature/Label Specs"]
        SPECS --> T2RA["T2RAssets"]
        T2RA --> ASSETS["assets_extra"]
        ASSETS --> BE1
        ASSETS --> LE1
        ASSETS --> BE2
        ASSETS --> LE2
    end
```

The export system supports multiple serving formats and includes T2R-specific assets for model specification information.

**Sources**: [utils/train_eval.py:295-387](), [utils/train_eval.py:206-293]()

## Hook System

T2R provides a flexible hook system for customizing training behavior through `HookBuilder` classes that create training and evaluation hooks.

### Hook Builder Integration

```mermaid
graph LR
    subgraph "Hook Configuration"
        THB["train_hook_builders"] --> BH["_build_hooks()"]
        CTHB["chief_train_hook_builders"] --> BH
        EHB["eval_hook_builders"] --> BH
    end
    
    subgraph "Hook Creation"
        BH --> CH["create_hooks()"]
        CH --> HOOKS["Training Hooks"]
        T2R["T2RModel"] --> CH
        EST["Estimator"] --> CH
    end
    
    subgraph "Hook Application"
        HOOKS --> TS["TrainSpec"]
        HOOKS --> ES["EvalSpec"]
        TS --> TL["Training Loop"]
        ES --> EL["Evaluation Loop"]
    end
```

The hook system allows for customization of training behavior, including logging, monitoring, and model export operations.

**Sources**: [utils/train_eval.py:515-533](), [utils/train_eval.py:540-555]()

## Testing and Validation

T2R provides comprehensive testing infrastructure through the `T2RModelFixture` class and related testing utilities.

### Test Fixture Architecture

```mermaid
graph TB
    subgraph "Test Fixture"
        TMF["T2RModelFixture"] --> RT["random_train()"]
        TMF --> RTM["random_train_model()"]
        TMF --> RCT["recordio_train()"]
        TMF --> RP["random_predict()"]
    end
    
    subgraph "Test Execution"
        RT --> DRIG["DefaultRandomInputGenerator"]
        RCT --> DRIG2["DefaultRecordInputGenerator"]
        DRIG --> TEM["train_eval_model()"]
        DRIG2 --> TEM
    end
    
    subgraph "Validation"
        TEM --> AOF["assert_output_files()"]
        TEM --> GV["Golden Values"]
        GV --> GVH["GoldenValuesHook"]
        GVH --> TCHGP["train_and_check_golden_predictions()"]
    end
```

The testing system provides utilities for deterministic testing of model training and prediction behavior.

**Sources**: [utils/t2r_test_fixture.py:42-197](), [hooks/golden_values_hook_builder.py:70-80]()

## Command Line Tools

T2R provides command-line entry points for training and evaluation operations.

### Training Entry Point

The main training binary uses Gin configuration for flexible parameter management:

```mermaid
graph LR
    subgraph "Command Line"
        CLI["run_t2r_trainer.py"] --> GIN["Gin Config Parsing"]
        GIN --> FLAGS["gin_configs, gin_bindings"]
    end
    
    subgraph "Configuration"
        FLAGS --> GPC["gin.parse_config_files_and_bindings()"]
        GPC --> TEM["train_eval_model()"]
    end
    
    subgraph "Execution"
        TEM --> EST["Estimator Training"]
        EST --> LOGS["Training Logs"]
        EST --> CKPT["Checkpoints"]
        EST --> EXP["Model Export"]
    end
```

**Sources**: [bin/run_t2r_trainer.py:28-36]()

### Evaluation and Data Collection

For reinforcement learning experiments, T2R provides specialized evaluation tools:

```mermaid
graph TB
    subgraph "Collection/Evaluation"
        RCE["run_collect_eval.py"] --> CEL["collect_eval_loop()"]
        CEL --> POL["Policy Evaluation"]
        POL --> ENV["Environment Interaction"]
    end
    
    subgraph "Environment Support"
        ENV --> GYM["Gym Environments"]
        ENV --> TFA["TF-Agents Environments"]
        GYM --> RE["run_env()"]
        TFA --> RTE["run_tfagents_env()"]
    end
```

This system supports both Gym and TF-Agents environments for policy evaluation and data collection.

**Sources**: [bin/run_collect_eval.py:40-47](), [research/dql_grasping_lib/run_env.py:76-130]()

---

