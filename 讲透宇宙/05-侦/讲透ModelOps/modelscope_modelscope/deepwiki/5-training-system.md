<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 5 Training System · fetched 2026-11-28 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cv/configuration.json](configs/cv/configuration.json)
- [modelscope/metrics/sequence_classification_metric.py](modelscope/metrics/sequence_classification_metric.py)
- [modelscope/pipelines/base.py](modelscope/pipelines/base.py)
- [modelscope/preprocessors/base.py](modelscope/preprocessors/base.py)
- [modelscope/trainers/default_config.py](modelscope/trainers/default_config.py)
- [modelscope/trainers/hooks/__init__.py](modelscope/trainers/hooks/__init__.py)
- [modelscope/trainers/hooks/distributed/__init__.py](modelscope/trainers/hooks/distributed/__init__.py)
- [modelscope/trainers/hooks/evaluation_hook.py](modelscope/trainers/hooks/evaluation_hook.py)
- [modelscope/trainers/hooks/hook.py](modelscope/trainers/hooks/hook.py)
- [modelscope/trainers/hooks/logger/base.py](modelscope/trainers/hooks/logger/base.py)
- [modelscope/trainers/hooks/logger/text_logger_hook.py](modelscope/trainers/hooks/logger/text_logger_hook.py)
- [modelscope/trainers/hooks/lr_scheduler_hook.py](modelscope/trainers/hooks/lr_scheduler_hook.py)
- [modelscope/trainers/hooks/optimizer/base.py](modelscope/trainers/hooks/optimizer/base.py)
- [modelscope/trainers/lrscheduler/warmup/base.py](modelscope/trainers/lrscheduler/warmup/base.py)
- [modelscope/trainers/nlp_trainer.py](modelscope/trainers/nlp_trainer.py)
- [modelscope/trainers/trainer.py](modelscope/trainers/trainer.py)
- [modelscope/trainers/utils/inference.py](modelscope/trainers/utils/inference.py)
- [modelscope/utils/checkpoint.py](modelscope/utils/checkpoint.py)
- [modelscope/utils/config.py](modelscope/utils/config.py)
- [modelscope/utils/data_utils.py](modelscope/utils/data_utils.py)
- [modelscope/utils/hub.py](modelscope/utils/hub.py)
- [modelscope/utils/json_utils.py](modelscope/utils/json_utils.py)
- [modelscope/utils/torch_utils.py](modelscope/utils/torch_utils.py)
- [tests/hub/test_hub_examples.py](tests/hub/test_hub_examples.py)
- [tests/pipelines/test_base.py](tests/pipelines/test_base.py)
- [tests/trainers/hooks/logger/test_tensorboard_hook.py](tests/trainers/hooks/logger/test_tensorboard_hook.py)
- [tests/trainers/hooks/test_checkpoint_hook.py](tests/trainers/hooks/test_checkpoint_hook.py)
- [tests/trainers/hooks/test_evaluation_hook.py](tests/trainers/hooks/test_evaluation_hook.py)
- [tests/trainers/hooks/test_lr_scheduler_hook.py](tests/trainers/hooks/test_lr_scheduler_hook.py)
- [tests/trainers/hooks/test_optimizer_hook.py](tests/trainers/hooks/test_optimizer_hook.py)
- [tests/trainers/hooks/test_timer_hook.py](tests/trainers/hooks/test_timer_hook.py)
- [tests/trainers/test_finetune_sequence_classification.py](tests/trainers/test_finetune_sequence_classification.py)
- [tests/trainers/test_trainer.py](tests/trainers/test_trainer.py)
- [tests/trainers/test_trainer_gpu.py](tests/trainers/test_trainer_gpu.py)
- [tests/trainers/test_trainer_with_nlp.py](tests/trainers/test_trainer_with_nlp.py)

</details>



The Training System provides ModelScope's core infrastructure for training machine learning models across various domains including computer vision, natural language processing, and audio processing. This system implements an epoch-based training framework with an extensible hook architecture for customizing training behavior, checkpoint management, evaluation, and distributed training scenarios.

For information about model inference and pipeline execution, see [Pipeline System](#2.2). For details about dataset loading and preprocessing, see [Dataset System](#4).

## Core Training Architecture

The training system is built around the `EpochBasedTrainer` class, which orchestrates the complete training lifecycle through a hook-based architecture. The trainer manages model training, evaluation, checkpointing, and logging through configurable hooks that execute at specific stages of the training process.

```mermaid
graph TB
    subgraph "EpochBasedTrainer Core"
        Trainer["EpochBasedTrainer<br/>[trainer.py:61]"]
        BaseTrainer["BaseTrainer<br/>[base.py]"]
        Config["Config<br/>[cfg]"]
        
        Trainer --> BaseTrainer
        Config --> Trainer
    end
    
    subgraph "Training Components"
        Model["model<br/>[TorchModel]"]
        Optimizer["optimizer<br/>[torch.optim]"]
        LRScheduler["lr_scheduler<br/>[torch.optim.lr_scheduler]"]
        DataLoader["train_dataloader<br/>eval_dataloader"]
        
        Trainer --> Model
        Trainer --> Optimizer
        Trainer --> LRScheduler
        Trainer --> DataLoader
    end
    
    subgraph "Hook System"
        HookRegistry["HOOKS<br/>[builder.py]"]
        HookList["_hooks: List[Hook]<br/>[trainer.py:132]"]
        Priority["Priority<br/>[priority.py]"]
        
        Trainer --> HookList
        HookRegistry --> HookList
        Priority --> HookList
    end
    
    subgraph "Training Lifecycle"
        TrainLoop["train_loop()<br/>[trainer.py:711]"]
        EvalLoop["evaluation_loop()<br/>[trainer.py:800]"]
        TrainStep["train_step()<br/>[trainer.py:852]"]
        
        Trainer --> TrainLoop
        Trainer --> EvalLoop
        TrainLoop --> TrainStep
    end
```

**Training System Core Components**

Sources: [modelscope/trainers/trainer.py:61-283](), [modelscope/trainers/base.py](), [modelscope/trainers/builder.py]()

## Hook-Based Architecture

The training system uses a priority-based hook system that allows modular customization of training behavior. Hooks execute at specific stages of the training lifecycle, enabling features like checkpointing, evaluation, logging, and optimization without modifying core trainer code.

```mermaid
graph LR
    subgraph "Hook Types"
        CheckpointHook["CheckpointHook<br/>[checkpoint_hook.py]"]
        EvaluationHook["EvaluationHook<br/>[evaluation_hook.py]"]
        TextLoggerHook["TextLoggerHook<br/>[text_logger_hook.py]"]
        TensorboardHook["TensorboardHook<br/>[tensorboard_hook.py]"]
        OptimizerHook["OptimizerHook<br/>[optimizer/base.py]"]
        LrSchedulerHook["LrSchedulerHook<br/>[lr_scheduler_hook.py]"]
    end
    
    subgraph "Hook Execution Stages"
        AfterInit["after_init<br/>[trainer.py:268]"]
        BeforeRun["before_run"]
        BeforeTrainEpoch["before_train_epoch"]
        BeforeTrainIter["before_train_iter"]
        AfterTrainIter["after_train_iter"]
        AfterTrainEpoch["after_train_epoch"]
        BeforeValEpoch["before_val_epoch"]
        AfterValEpoch["after_val_epoch"]
        AfterRun["after_run"]
    end
    
    subgraph "Priority System"
        VeryHigh["VERY_HIGH<br/>[priority.py]"]
        High["HIGH"]
        Normal["NORMAL"]
        Low["LOW"]
        VeryLow["VERY_LOW"]
    end
    
    subgraph "Hook Registration"
        HooksBuilder["HOOKS.register_module<br/>[builder.py]"]
        RegisterHook["register_hook()<br/>[trainer.py:262]"]
        InvokeHook["invoke_hook()<br/>[base.py]"]
    end
    
    HooksBuilder --> RegisterHook
    RegisterHook --> InvokeHook
    Priority --> InvokeHook
```

**Hook System Components and Execution Flow**

| Hook Type | Priority | Primary Function | Configuration Key |
|-----------|----------|------------------|-------------------|
| `CheckpointHook` | NORMAL | Model checkpoint saving | `train.checkpoint.period` |
| `BestCkptSaverHook` | NORMAL | Best model checkpoint saving | `train.checkpoint.best` |
| `EvaluationHook` | NORMAL | Model evaluation during training | `evaluation.period` |
| `TextLoggerHook` | LOW | Text-based logging | `train.logging` |
| `TensorboardHook` | LOW | TensorBoard visualization | `train.tensorboard` |
| `OptimizerHook` | HIGH | Gradient computation and optimization | Built-in |
| `LrSchedulerHook` | LOW | Learning rate scheduling | Built-in |

Sources: [modelscope/trainers/hooks/](), [modelscope/trainers/hooks/priority.py:8-20](), [modelscope/trainers/default_config.py:7-24]()

## Training Lifecycle Management

The `EpochBasedTrainer` implements a comprehensive training lifecycle with distinct phases for training, evaluation, and checkpointing. The lifecycle is managed through hook invocations at specific training stages.

```mermaid
graph TD
    subgraph "Initialization Phase"
        Init["__init__()<br/>[trainer.py:104]"]
        ConfigMerge["merge_cfg()<br/>[default_config.py:27]"]
        BuildModel["build_model()<br/>[trainer.py:810]"]
        BuildDataset["build_dataset()<br/>[trainer.py:510]"]
        RegisterHooks["register_hook_from_cfg()<br/>[trainer.py:262]"]
        AfterInitHook["invoke_hook(after_init)<br/>[trainer.py:268]"]
        
        Init --> ConfigMerge
        ConfigMerge --> BuildModel
        BuildModel --> BuildDataset
        BuildDataset --> RegisterHooks
        RegisterHooks --> AfterInitHook
    end
    
    subgraph "Training Phase"
        TrainCall["train()<br/>[trainer.py:684]"]
        TrainLoop["train_loop()<br/>[base.py]"]
        EpochLoop["for epoch in range(max_epochs)"]
        IterLoop["for data in train_dataloader"]
        TrainStep["train_step()<br/>[trainer.py:852]"]
        BackwardPass["loss.backward()"]
        OptimizerStep["optimizer.step()"]
        
        TrainCall --> TrainLoop
        TrainLoop --> EpochLoop
        EpochLoop --> IterLoop
        IterLoop --> TrainStep
        TrainStep --> BackwardPass
        BackwardPass --> OptimizerStep
    end
    
    subgraph "Evaluation Phase"
        EvaluationLoop["evaluation_loop()<br/>[trainer.py:800]"]
        EvalStep["evaluation_step()<br/>[base.py]"]
        MetricComputation["metric.evaluate()"]
        
        EvaluationLoop --> EvalStep
        EvalStep --> MetricComputation
    end
    
    subgraph "Hook Invocations"
        BeforeTrainEpoch["before_train_epoch"]
        BeforeTrainIter["before_train_iter"]
        AfterTrainIter["after_train_iter"]
        AfterTrainEpoch["after_train_epoch"]
        BeforeValEpoch["before_val_epoch"]
        AfterValEpoch["after_val_epoch"]
    end
    
    EpochLoop --> BeforeTrainEpoch
    IterLoop --> BeforeTrainIter
    OptimizerStep --> AfterTrainIter
    TrainLoop --> AfterTrainEpoch
    EvaluationLoop --> BeforeValEpoch
    MetricComputation --> AfterValEpoch
```

**Training Execution Flow and Hook Integration**

Sources: [modelscope/trainers/trainer.py:684-711](), [modelscope/trainers/base.py](), [modelscope/trainers/hooks/hook.py:15-21]()

## Configuration System

The training system uses a hierarchical configuration approach that merges default configurations with user-specified settings. Configuration supports both traditional hook-based setup and simplified key-based configuration.

```mermaid
graph TB
    subgraph "Configuration Sources"
        DefaultConfig["DEFAULT_HOOKS_CONFIG<br/>[default_config.py:7]"]
        UserConfig["cfg_file<br/>[JSON/YAML]"]
        CfgModifyFn["cfg_modify_fn<br/>[callable]"]
        KwargsConfig["**kwargs"]
    end
    
    subgraph "Configuration Processing"
        MergeCfg["merge_cfg()<br/>[default_config.py:27]"]
        MergeHooks["merge_hooks()<br/>[default_config.py:38]"]
        UpdateCfg["update_cfg()<br/>[default_config.py:47]"]
        RebuildConfig["rebuild_config()<br/>[trainer.py:402]"]
    end
    
    subgraph "Configuration Structure"
        TrainConfig["train:<br/>- work_dir<br/>- max_epochs<br/>- dataloader<br/>- optimizer<br/>- lr_scheduler<br/>- hooks"]
        EvalConfig["evaluation:<br/>- dataloader<br/>- metrics"]
        ModelConfig["model:<br/>- type<br/>- config"]
        PreprocessorConfig["preprocessor:<br/>- type<br/>- config"]
    end
    
    subgraph "Hook Configuration Mapping"
        KeyChainMap["_HOOK_KEY_CHAIN_MAP<br/>[default_config.py:19]"]
        CheckpointMapping["CheckpointHook -> train.checkpoint.period"]
        BestCkptMapping["BestCkptSaverHook -> train.checkpoint.best"]
        EvalMapping["EvaluationHook -> evaluation.period"]
        LogMapping["TextLoggerHook -> train.logging"]
    end
    
    DefaultConfig --> MergeCfg
    UserConfig --> MergeCfg
    MergeCfg --> MergeHooks
    MergeHooks --> UpdateCfg
    UpdateCfg --> RebuildConfig
    CfgModifyFn --> RebuildConfig
    
    KeyChainMap --> CheckpointMapping
    KeyChainMap --> BestCkptMapping
    KeyChainMap --> EvalMapping
    KeyChainMap --> LogMapping
```

**Configuration Processing and Hook Mapping**

Sources: [modelscope/trainers/default_config.py](), [modelscope/trainers/trainer.py:402-410](), [modelscope/utils/config.py]()

## Distributed Training Support

The training system supports distributed training through multiple backends including PyTorch DDP, DeepSpeed, and Megatron for large-scale model training. Distributed capabilities are managed through specialized hooks and parallel group management.

```mermaid
graph TB
    subgraph "Distributed Training Components"
        DDPHook["DDPHook<br/>[ddp_hook.py]"]
        DeepspeedHook["DeepspeedHook<br/>[deepspeed_hook.py]"]
        MegatronHook["MegatronHook<br/>[megatron_hook.py]"]
        
        ParallelGroups["parallel_groups<br/>[trainer.py:248]"]
        DpGroup["dp_group (Data Parallel)"]
        TpGroup["tp_group (Tensor Parallel)"]
        PpGroup["pp_group (Pipeline Parallel)"]
        
        ParallelGroups --> DpGroup
        ParallelGroups --> TpGroup
        ParallelGroups --> PpGroup
    end
    
    subgraph "Distributed Initialization"
        InitDist["init_dist()<br/>[trainer.py:339]"]
        Launcher["launcher: pytorch|mpi|slurm"]
        TorchUtils["torch_utils.init_dist()<br/>[torch_utils.py:51]"]
        
        Launcher --> InitDist
        InitDist --> TorchUtils
    end
    
    subgraph "Distributed Execution"
        PlaceModel["place_model()<br/>[trainer.py:294]"]
        ToParallel["to_parallel()<br/>[trainer.py:823]"]
        BuildParallel["build_parallel()<br/>[parallel/builder.py]"]
        
        PlaceModel --> ToParallel
        ToParallel --> BuildParallel
    end
    
    subgraph "Multi-GPU Evaluation"
        MultiGpuTest["multi_gpu_test()<br/>[utils/inference.py:80]"]
        CollectResults["collect_results_gpu()<br/>[utils/inference.py:250]"]
        DistReduce["dist.all_reduce()"]
        
        MultiGpuTest --> CollectResults
        CollectResults --> DistReduce
    end
    
    DDPHook --> ParallelGroups
    DeepspeedHook --> ParallelGroups
    MegatronHook --> ParallelGroups
```

**Distributed Training Architecture**

| Parallel Type | Group Property | Hook Class | Purpose |
|---------------|----------------|------------|---------|
| Data Parallel | `dp_group` | `DDPHook` | Distribute batches across GPUs |
| Tensor Parallel | `tp_group` | `MegatronHook` | Split model layers across GPUs |
| Pipeline Parallel | `pp_group` | `MegatronHook` | Split model stages across GPUs |

Sources: [modelscope/trainers/hooks/distributed/](), [modelscope/trainers/trainer.py:294-301](), [modelscope/trainers/utils/inference.py:80-176](), [modelscope/utils/torch_utils.py:51-121]()

## Specialized Trainers

The training system provides specialized trainer implementations for domain-specific requirements, including NLP tasks and efficient fine-tuning scenarios.

```mermaid
graph TB
    subgraph "Trainer Hierarchy"
        BaseTrainer["BaseTrainer<br/>[base.py]"]
        EpochBasedTrainer["EpochBasedTrainer<br/>[trainer.py:61]"]
        NlpTrainer["NlpEpochBasedTrainer<br/>[nlp_trainer.py:20]"]
        
        BaseTrainer --> EpochBasedTrainer
        EpochBasedTrainer --> NlpTrainer
    end
    
    subgraph "NLP Specializations"
        LabelProcessing["prepare_labels()<br/>[nlp_trainer.py:58]"]
        DatasetKeys["build_dataset_keys()<br/>[nlp_trainer.py:67]"]
        Label2Id["label2id mapping"]
        Id2Label["id2label mapping"]
        
        NlpTrainer --> LabelProcessing
        LabelProcessing --> Label2Id
        LabelProcessing --> Id2Label
        NlpTrainer --> DatasetKeys
    end
    
    subgraph "Efficient Tuning"
        SwiftHook["SwiftHook<br/>[swift_hook.py]"]
        TuneModule["tune_module()<br/>[trainer.py:285]"]
        EfficientTuners["efficient_tuners<br/>[LoRA, AdaLoRA, etc.]"]
        
        TuneModule --> SwiftHook
        SwiftHook --> EfficientTuners
    end
    
    subgraph "Trainer Registration"
        TrainersRegistry["TRAINERS<br/>[builder.py]"]
        DefaultTrainer["Trainers.default -> EpochBasedTrainer"]
        NlpBaseTrainer["Trainers.nlp_base_trainer -> NlpEpochBasedTrainer"]
        
        TrainersRegistry --> DefaultTrainer
        TrainersRegistry --> NlpBaseTrainer
    end
```

**Specialized Trainer Components and Registration**

Sources: [modelscope/trainers/nlp_trainer.py:19-56](), [modelscope/trainers/trainer.py:285-293](), [modelscope/trainers/hooks/swift/swift_hook.py](), [modelscope/trainers/builder.py]()

## Checkpointing and Model Persistence

The training system implements comprehensive checkpointing capabilities through dedicated hooks that manage model state persistence, best model tracking, and training resumption.

```mermaid
graph TB
    subgraph "Checkpoint Management"
        CheckpointHook["CheckpointHook<br/>[checkpoint_hook.py]"]
        BestCkptSaverHook["BestCkptSaverHook<br/>[checkpoint_hook.py]"]
        LoadCheckpointHook["LoadCheckpointHook<br/>[checkpoint_hook.py]"]
    end
    
    subgraph "Checkpoint Operations"
        SaveCheckpoint["save_checkpoint()<br/>[checkpoint.py:47]"]
        LoadCheckpoint["load_checkpoint()<br/>[checkpoint.py:118]"]
        SaveConfiguration["save_configuration()<br/>[checkpoint.py]"]
        
        CheckpointHook --> SaveCheckpoint
        LoadCheckpointHook --> LoadCheckpoint
        BestCkptSaverHook --> SaveConfiguration
    end
    
    subgraph "Checkpoint Content"
        StateDict["state_dict<br/>[model weights]"]
        OptimizerState["optimizer<br/>[optimizer state]"]
        LrSchedulerState["lr_scheduler<br/>[scheduler state]"]
        MetaInfo["meta<br/>[epoch, iter, metrics]"]
        
        SaveCheckpoint --> StateDict
        SaveCheckpoint --> OptimizerState
        SaveCheckpoint --> LrSchedulerState
        SaveCheckpoint --> MetaInfo
    end
    
    subgraph "Best Model Tracking"
        MetricKey["metric_key<br/>[accuracy, f1, loss]"]
        MaxCheckpointNum["max_checkpoint_num"]
        RestoreBest["restore_best"]
        
        BestCkptSaverHook --> MetricKey
        BestCkptSaverHook --> MaxCheckpointNum
        BestCkptSaverHook --> RestoreBest
    end
```

**Checkpoint System Architecture**

Sources: [modelscope/trainers/hooks/checkpoint/](), [modelscope/utils/checkpoint.py:47-156]()

## Logging and Monitoring

The training system provides comprehensive logging and monitoring capabilities through specialized hooks that output training metrics, visualizations, and progress tracking.

```mermaid
graph LR
    subgraph "Logging Components"
        TextLogger["TextLoggerHook<br/>[text_logger_hook.py:20]"]
        TensorboardHook["TensorboardHook<br/>[tensorboard_hook.py]"]
        LogBuffer["log_buffer<br/>[base.py]"]
    end
    
    subgraph "Log Output Types"
        ConsoleLog["Console Output<br/>[trainer.logger.info]"]
        JsonLog["JSON Log File<br/>[timestamp.log.json]"]
        TensorboardLog["TensorBoard Events<br/>[tensorboard_output/]"]
        
        TextLogger --> ConsoleLog
        TextLogger --> JsonLog
        TensorboardHook --> TensorboardLog
    end
    
    subgraph "Logged Metrics"
        TrainingMetrics["lr, loss, iter_time, data_load_time"]
        EvaluationMetrics["accuracy, f1, precision, recall"]
        SystemMetrics["memory, eta, epoch, iter"]
        
        LogBuffer --> TrainingMetrics
        LogBuffer --> EvaluationMetrics
        LogBuffer --> SystemMetrics
    end
    
    subgraph "Log Configuration"
        LogInterval["interval<br/>[logging frequency]"]
        LogDir["out_dir<br/>[log output directory]"]
        RoundingDigits["rounding_digits<br/>[float precision]"]
        
        TextLogger --> LogInterval
        TextLogger --> LogDir
        TextLogger --> RoundingDigits
    end
```

**Logging and Monitoring System**

Sources: [modelscope/trainers/hooks/logger/text_logger_hook.py:19-186](), [modelscope/trainers/hooks/logger/base.py](), [modelscope/trainers/base.py]()

---

