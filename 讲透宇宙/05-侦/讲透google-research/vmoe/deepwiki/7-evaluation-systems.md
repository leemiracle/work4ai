<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vmoe · page 7 Evaluation Systems · fetched 2026-11-24 -->

# Evaluation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/configs/common_fewshot.py](vmoe/configs/common_fewshot.py)
- [vmoe/evaluate/evaluator.py](vmoe/evaluate/evaluator.py)
- [vmoe/evaluate/fewshot.py](vmoe/evaluate/fewshot.py)
- [vmoe/evaluate/fewshot_test.py](vmoe/evaluate/fewshot_test.py)

</details>



## Purpose and Scope

This document describes the evaluation infrastructure in VMoE, which provides two complementary approaches for assessing model performance: standard supervised evaluation on multiple datasets and few-shot transfer learning evaluation. These systems integrate with the training loop via periodic callbacks and report metrics to monitoring systems.

For information about the training loop orchestration, see [Training Loop and Orchestration](#4.1). For details on the data pipeline used by evaluators, see [Data Pipeline](#4.2).

## Overview

VMoE implements two distinct evaluation systems that run periodically during training:

1. **Standard Multi-Dataset Evaluation** - Evaluates models on multiple supervised learning benchmarks, computing accuracy and loss metrics
2. **Few-Shot Evaluation** - Assesses transfer learning capabilities by training linear classifiers on top of frozen representations with limited examples per class

Both systems inherit from `periodic_actions.PeriodicCallback` and execute at configurable intervals without blocking the training loop.

```mermaid
graph TB
    subgraph "Training Loop"
        TrainStep["train_step()<br/>Update parameters"]
        PeriodicHooks["Periodic Hooks<br/>PeriodicCallback"]
    end
    
    subgraph "Standard Evaluation"
        EvalMulti["EvaluateMultipleDatasets<br/>vmoe/evaluate/evaluator.py"]
        EvalStep["evaluate_step()<br/>Compute logits, loss, correct"]
        EvalState["EvalState<br/>num, sum_correct, sum_loss, rngs"]
    end
    
    subgraph "Few-Shot Evaluation"
        FewShot["FewShotPeriodicAction<br/>vmoe/evaluate/fewshot.py"]
        RepFn["_fewshot_step()<br/>Extract features"]
        LinearReg["_eig_fewshot_acc_fn()<br/>Ridge regression"]
    end
    
    subgraph "Output"
        Writer["MetricWriter<br/>write_scalars()"]
        Metrics["Metrics:<br/>prec@1, loss,<br/>fewshot/dataset/Nshot"]
    end
    
    TrainStep --> PeriodicHooks
    PeriodicHooks --> EvalMulti
    PeriodicHooks --> FewShot
    
    EvalMulti --> EvalStep
    EvalStep --> EvalState
    EvalState --> Writer
    
    FewShot --> RepFn
    RepFn --> LinearReg
    LinearReg --> Writer
    
    Writer --> Metrics
```

**Sources:** [vmoe/evaluate/evaluator.py:61-282](), [vmoe/evaluate/fewshot.py:52-225]()

## Integration with Training Loop

Both evaluation systems integrate with training through the CLU library's `PeriodicCallback` mechanism. They are instantiated during training initialization and called at each training step, but only execute when the configured conditions are met.

### Periodic Execution Configuration

Evaluators support three execution modes:

| Configuration Parameter | Description | Example |
|------------------------|-------------|---------|
| `every_steps` | Execute every N training steps | `every_steps=1000` |
| `every_secs` | Execute every N seconds | `every_secs=3600` |
| `on_steps` | Execute on specific step numbers | `on_steps=[10000, 20000, 50000]` |

These parameters are passed to the parent `PeriodicCallback` constructor at [vmoe/evaluate/evaluator.py:121-127]() and [vmoe/evaluate/fewshot.py:132-138]().

### Execution Flow

```mermaid
graph LR
    subgraph "Each Training Step"
        StepN["step = N"]
        CheckCondition{"Periodic condition<br/>satisfied?"}
        ContinueTrain["Continue training"]
        ExecuteEval["Execute evaluation"]
    end
    
    subgraph "Evaluation Execution"
        CompileCheck{"Compiled?"}
        Compile["Compile evaluation<br/>function"]
        RunEval["Run evaluation"]
        WriteMetrics["Write metrics"]
        Reset["Reset dataset<br/>iterator"]
    end
    
    StepN --> CheckCondition
    CheckCondition -->|No| ContinueTrain
    CheckCondition -->|Yes| ExecuteEval
    
    ExecuteEval --> CompileCheck
    CompileCheck -->|No| Compile
    CompileCheck -->|Yes| RunEval
    Compile --> RunEval
    RunEval --> WriteMetrics
    WriteMetrics --> Reset
    Reset --> ContinueTrain
```

**Sources:** [vmoe/evaluate/evaluator.py:61-127](), [vmoe/evaluate/fewshot.py:52-138]()

## Standard Multi-Dataset Evaluation

The `EvaluateMultipleDatasets` class implements standard supervised evaluation across multiple validation and test datasets. It compiles separate evaluation functions for each dataset and accumulates metrics across all examples.

### Architecture

```mermaid
graph TB
    subgraph "Initialization"
        ApplyFn["apply_fn<br/>Model.apply"]
        LossFn["loss_fn<br/>Compute per-example loss"]
        LabelPredFn["label_pred_fn<br/>Extract predictions"]
        Datasets["datasets: Dict[str, Iterator]<br/>Name -> DatasetIterator"]
    end
    
    subgraph "Compilation (Cached)"
        MakeEvalStep["make_eval_step_pjit()<br/>Create pjitted eval step"]
        CompileDataset["compile_for_dataset()<br/>Compile per dataset"]
        EvalStepPjit["eval_step_pjit<br/>Compiled function"]
    end
    
    subgraph "Evaluation Loop"
        InitState["make_eval_state_pjit()<br/>num=0, sum_correct=0,<br/>sum_loss=0"]
        EvaluateDataset["evaluate_dataset()<br/>Iterate batches"]
        EvaluateStep["evaluate_step()<br/>Update state"]
        FinalState["EvalState<br/>Accumulated metrics"]
    end
    
    subgraph "Metrics Computation"
        Precision["prec@1 = sum_correct / num"]
        Loss["loss = sum_loss / num"]
        Duration["duration_secs"]
    end
    
    ApplyFn --> MakeEvalStep
    LossFn --> MakeEvalStep
    LabelPredFn --> MakeEvalStep
    
    MakeEvalStep --> CompileDataset
    Datasets --> CompileDataset
    CompileDataset --> EvalStepPjit
    
    InitState --> EvaluateDataset
    EvalStepPjit --> EvaluateDataset
    EvaluateDataset --> EvaluateStep
    EvaluateStep --> FinalState
    
    FinalState --> Precision
    FinalState --> Loss
    FinalState --> Duration
```

**Sources:** [vmoe/evaluate/evaluator.py:61-224]()

### EvalState

The `EvalState` class accumulates statistics across batches:

```python
# From vmoe/evaluate/evaluator.py:46-58
class EvalState(flax.struct.PyTreeNode):
  num: int                    # Total number of valid examples
  sum_correct: int            # Sum of correct predictions
  sum_loss: float             # Sum of losses
  rngs: Dict[str, PRNGKey]    # PRNG states for stochastic evaluation
```

The state is updated at each evaluation step at [vmoe/evaluate/evaluator.py:240-258]():

| Field | Update Rule | Purpose |
|-------|-------------|---------|
| `num` | `+= sum(valid)` | Count valid examples (excludes fake padding) |
| `sum_correct` | `+= sum(valid * correct)` | Accumulate correct predictions |
| `sum_loss` | `+= sum(valid * loss)` | Accumulate loss values |
| `rngs` | `tree_rngs_split(rngs)` | Update PRNG keys for next batch |

**Sources:** [vmoe/evaluate/evaluator.py:46-58]()

### Compilation and Caching

To avoid repeated compilation overhead, `EvaluateMultipleDatasets` implements a caching mechanism at [vmoe/evaluate/evaluator.py:169-190]():

1. **Shape/dtype detection** - Extract dataset shapes at initialization using `pjit_utils.get_dataset_shape_dtype_struct()` at [vmoe/evaluate/evaluator.py:133-136]()
2. **Cached compilation** - Use `cachetools.cached()` decorator to compile once per unique dataset signature at [vmoe/evaluate/evaluator.py:169-170]()
3. **Performance metrics** - Record compilation time and FLOPS at [vmoe/evaluate/evaluator.py:182-189]()

When multiple datasets share the same shape/dtype, they reuse the same compiled function, significantly reducing compilation overhead.

**Sources:** [vmoe/evaluate/evaluator.py:133-190]()

### Evaluation Step Implementation

The core evaluation logic is in `evaluate_step()` at [vmoe/evaluate/evaluator.py:240-258]():

```mermaid
graph LR
    subgraph "Input"
        State["EvalState"]
        Params["params"]
        Images["images"]
        Labels["labels"]
        Valid["valid mask"]
    end
    
    subgraph "Computation"
        Split["tree_rngs_split()<br/>Split RNGs"]
        Apply["apply_fn()<br/>Compute logits"]
        ComputeLoss["loss_fn()<br/>Per-example loss"]
        MaskLoss["valid * loss<br/>Mask invalid examples"]
        ComputeCorrect["correct = valid * labels *<br/>one_hot(argmax(logits))"]
    end
    
    subgraph "Output"
        UpdateState["state.update()<br/>Accumulate metrics"]
    end
    
    State --> Split
    Split --> Apply
    Params --> Apply
    Images --> Apply
    
    Apply --> ComputeLoss
    Labels --> ComputeLoss
    ComputeLoss --> MaskLoss
    Valid --> MaskLoss
    
    Apply --> ComputeCorrect
    Labels --> ComputeCorrect
    Valid --> ComputeCorrect
    
    MaskLoss --> UpdateState
    ComputeCorrect --> UpdateState
    Split --> UpdateState
```

**Sources:** [vmoe/evaluate/evaluator.py:240-258]()

### Reported Metrics

For each dataset with name `{name}`, the following metrics are reported:

| Metric Key | Formula | Description |
|------------|---------|-------------|
| `{name}/prec@1` | `sum_correct / num` | Top-1 accuracy |
| `{name}/loss` | `sum_loss / num` | Average loss |
| `{name}/duration_secs` | Wall clock time | Evaluation duration |
| `{name}/compile_secs` | Wall clock time | Compilation duration (first eval only) |
| `{name}/step_flops_per_device` | Extracted from XLA | FLOPS per device (if available) |
| `{name}/step_seconds_per_device` | Extracted from XLA | Seconds per device (if available) |

**Sources:** [vmoe/evaluate/evaluator.py:182-217]()

## Few-Shot Evaluation

The `FewShotPeriodicAction` class implements few-shot transfer learning evaluation by training lightweight linear classifiers on frozen representations. This approach assesses how well learned representations transfer to new tasks with limited supervision.

### Overview

```mermaid
graph TB
    subgraph "Configuration"
        Datasets["datasets<br/>9 TFDS datasets"]
        Shots["shots<br/>[1, 5, 10, 25]"]
        L2Regs["l2_regs<br/>2^-10 to 2^19"]
        MainTask["main_task<br/>(imagenet, 10)"]
    end
    
    subgraph "Feature Extraction"
        ApplyFn["apply_fn()<br/>Model with num_classes=None"]
        TrainIter["Training split iterator"]
        TestIter["Test split iterator"]
        FewshotStep["_fewshot_step()<br/>Extract features + labels"]
        TrainFeats["Train features"]
        TestFeats["Test features"]
    end
    
    subgraph "Linear Regression"
        SelectExamples["Select N-shot examples<br/>per class"]
        Precompute["_precompute_cache()<br/>Eigen decomposition"]
        EigAcc["_eig_fewshot_acc_fn()<br/>Compute accuracy per L2"]
        Results["Results[shot, l2_reg]<br/>Accuracy values"]
    end
    
    subgraph "L2 Selection"
        FindBest["_find_best_l2_reg()<br/>Rank-based selection"]
        BestL2["Best L2 per shot"]
    end
    
    subgraph "Output"
        Metrics["Metrics:<br/>fewshot/{dataset}/{shot}shot<br/>fewshot/{shot}shot_best_l2<br/>0/{main_task}/{shot}shot"]
    end
    
    Datasets --> TrainIter
    Datasets --> TestIter
    ApplyFn --> FewshotStep
    TrainIter --> FewshotStep
    TestIter --> FewshotStep
    FewshotStep --> TrainFeats
    FewshotStep --> TestFeats
    
    TrainFeats --> SelectExamples
    Shots --> SelectExamples
    SelectExamples --> Precompute
    Precompute --> EigAcc
    L2Regs --> EigAcc
    TestFeats --> EigAcc
    EigAcc --> Results
    
    Results --> FindBest
    FindBest --> BestL2
    BestL2 --> Metrics
    MainTask --> Metrics
```

**Sources:** [vmoe/evaluate/fewshot.py:52-225]()

### FewShotState

The `FewShotState` class is simpler than `EvalState`, only managing PRNG keys:

```python
# From vmoe/evaluate/fewshot.py:48-49
class FewShotState(flax.struct.PyTreeNode):
  rngs: Dict[str, PRNGKey]
```

This state is created at [vmoe/evaluate/fewshot.py:151-164]() and updated during feature extraction.

**Sources:** [vmoe/evaluate/fewshot.py:48-49]()

### Few-Shot Datasets

The standard few-shot configuration includes 9 diverse datasets defined at [vmoe/configs/common_fewshot.py:31-41]():

| Dataset Key | TFDS Name | Train Split | Test Split | Domain |
|-------------|-----------|-------------|------------|--------|
| `birds` | `caltech_birds2011` | `train` | `test` | Fine-grained recognition |
| `caltech` | `caltech101` | `train` | `test` | Object categories |
| `cars` | `cars196:2.1.0` | `train` | `test` | Fine-grained recognition |
| `cifar100` | `cifar100` | `train` | `test` | Natural images |
| `col_hist` | `colorectal_histology` | `train[:2000]` | `train[2000:]` | Medical imaging |
| `dtd` | `dtd` | `train` | `test` | Textures |
| `imagenet` | `imagenet2012_subset/10pct` | `train` | `validation` | Natural images |
| `pets` | `oxford_iiit_pet` | `train` | `test` | Fine-grained recognition |
| `uc_merced` | `uc_merced` | `train[:1000]` | `train[1000:]` | Aerial imagery |

**Sources:** [vmoe/configs/common_fewshot.py:31-41]()

### Feature Extraction

Feature extraction is implemented in `_fewshot_step()` at [vmoe/evaluate/fewshot.py:280-291]():

```mermaid
graph LR
    subgraph "Input Batch"
        Images["images<br/>[B, H, W, C]"]
        Labels["labels<br/>[B]"]
        Valid["valid<br/>[B] mask"]
    end
    
    subgraph "Processing"
        SplitRNGs["tree_rngs_split()<br/>Update RNGs"]
        ApplyModel["apply_fn()<br/>Extract features"]
        Features["features<br/>[B, D]"]
    end
    
    subgraph "Output"
        NextState["FewShotState<br/>Updated RNGs"]
        FilterValid["Filter by valid mask"]
        ValidFeats["Valid features<br/>[N, D] where N <= B"]
        ValidLabels["Valid labels<br/>[N]"]
    end
    
    Images --> ApplyModel
    Labels --> FilterValid
    Valid --> FilterValid
    
    SplitRNGs --> ApplyModel
    SplitRNGs --> NextState
    
    ApplyModel --> Features
    Features --> FilterValid
    FilterValid --> ValidFeats
    FilterValid --> ValidLabels
```

The function is wrapped with `pjit` at [vmoe/evaluate/fewshot.py:332-350]() with `PartitionSpec()` for features, labels, and valid mask, ensuring each host receives a complete copy of all data.

**Sources:** [vmoe/evaluate/fewshot.py:280-291](), [vmoe/evaluate/fewshot.py:332-350]()

### Linear Regression with Ridge Regularization

The few-shot evaluation uses ridge regression (L2-regularized least squares) to train linear classifiers. The implementation at [vmoe/evaluate/fewshot.py:375-418]() uses eigen decomposition for efficient computation across multiple L2 values.

#### Mathematical Formulation

Given training features $X \in \mathbb{R}^{N \times D}$ and labels $Y \in \mathbb{R}^{N \times C}$ (one-hot encoded and scaled to {-1, 1}), ridge regression solves:

$$W^* = \arg\min_W ||XW - Y||^2 + \lambda ||W||^2$$

The solution depends on whether $N \geq D$ or $D > N$:

- **Case A** ($N \geq D$): $W^* = (X^T X + \lambda I)^{-1} X^T Y$
- **Case B** ($D > N$): $W^* = X^T (X X^T + \lambda I)^{-1} Y$

The implementation precomputes an eigen decomposition at [vmoe/evaluate/fewshot.py:408-415]() and reuses it for all L2 values at [vmoe/evaluate/fewshot.py:353-371]().

**Sources:** [vmoe/evaluate/fewshot.py:375-418](), [vmoe/evaluate/fewshot.py:353-371]()

### L2 Regularization Selection

The system explores a wide range of L2 regularization values (default: $2^{-10}$ to $2^{19}$) and selects the best value using a ranking-based approach at [vmoe/evaluate/fewshot.py:294-307]():

```mermaid
graph TB
    subgraph "Input"
        AllResults["all_results<br/>Dict[dataset_name]<br/> -> Dict[(shot, l2)] -> accuracy"]
        Shots["shots<br/>[1, 5, 10, 25]"]
        L2Regs["l2_regs<br/>[2^-10, ..., 2^19]"]
    end
    
    subgraph "Per Shot"
        ForEachShot["For each shot value"]
        ForEachDataset["For each dataset"]
        GetAccuracies["Get accuracies<br/>for all L2 values"]
        ComputeRanks["argsort(argsort(accuracies))<br/>Compute ranks"]
        AccumulateRanks["Accumulate ranks<br/>across datasets"]
    end
    
    subgraph "Selection"
        MeanRank["mean(ranks)<br/>Average rank per L2"]
        SelectBest["argmax(mean_rank)<br/>Best L2 value"]
        BestL2["best_l2[shot]"]
    end
    
    AllResults --> ForEachShot
    Shots --> ForEachShot
    ForEachShot --> ForEachDataset
    ForEachDataset --> GetAccuracies
    L2Regs --> GetAccuracies
    GetAccuracies --> ComputeRanks
    ComputeRanks --> AccumulateRanks
    AccumulateRanks --> MeanRank
    MeanRank --> SelectBest
    SelectBest --> BestL2
```

This ranking-based approach (inspired by the ATARI benchmark) prevents overfitting to any single dataset by selecting the L2 value that performs best on average across all tasks.

**Sources:** [vmoe/evaluate/fewshot.py:294-307]()

### Example Selection and Permutation

For each N-shot evaluation at [vmoe/evaluate/fewshot.py:244-256]():

1. Group training examples by class: `class_indices[c] = indices where tr_labels == c`
2. Permute indices within each class using `np.random.permutation()` with a deterministic seed
3. Select first N examples per class: `indices[:shot]`
4. Concatenate across all classes

The permutation seed at [vmoe/evaluate/fewshot.py:174-175]() is computed as:
```python
permute_seed = hash((seed, step, sub_seed) if seed_fold_in_step else (seed, sub_seed))
```

This ensures reproducible example selection while allowing variation across evaluation runs if `seed_fold_in_step=True`.

**Sources:** [vmoe/evaluate/fewshot.py:244-256](), [vmoe/evaluate/fewshot.py:174-175]()

### Multi-Seed Evaluation

The `seeds_per_step` parameter at [vmoe/evaluate/fewshot.py:66]() enables running few-shot evaluation with multiple random seeds in a single evaluation run. When `seeds_per_step > 1`:

- Each seed uses different PRNG states for feature extraction
- Each seed uses different example permutations
- Results are reported separately as `fewshot/{dataset}-seed-{i}/{shot}shot`
- Main task accuracy is averaged across all seeds at [vmoe/evaluate/fewshot.py:210-214]()

**Sources:** [vmoe/evaluate/fewshot.py:66](), [vmoe/evaluate/fewshot.py:172-184](), [vmoe/evaluate/fewshot.py:210-214]()

### Reported Metrics

Few-shot evaluation reports the following metrics:

| Metric Key | Description |
|------------|-------------|
| `fewshot/{dataset}/{shot}shot` | Accuracy using best L2 for given shot |
| `fewshot/{shot}shot_best_l2` | Best L2 regularization value for shot |
| `fewshot/{dataset}/duration_secs` | Evaluation time per dataset |
| `fewshot/duration_secs` | Total evaluation time |
| `0/{main_task_name}/{main_task_shot}shot` | Main task accuracy (for primary metric tracking) |

When using multiple seeds, dataset-specific metrics include the seed index: `fewshot/{dataset}-seed-{i}/{shot}shot`.

**Sources:** [vmoe/evaluate/fewshot.py:196-218]()

## Metric Writing and Monitoring

Both evaluation systems write metrics using CLU's `MetricWriter` interface. The metric writer is passed during initialization and receives scalar metrics via `write_scalars(step, metrics_dict)`.

### Timing and Performance Metrics

Both evaluators track timing information:

```mermaid
graph LR
    subgraph "EvaluateMultipleDatasets"
        EvalTime1["Record t0"]
        EvalDataset["evaluate_dataset()"]
        EvalTime2["Record t1"]
        EvalDuration["{name}/duration_secs = t1 - t0"]
    end
    
    subgraph "FewShotPeriodicAction"
        FewshotTime1["Record t0"]
        FewshotCompute["Compute all shots/L2s"]
        FewshotTime2["Record t1"]
        FewshotDuration["fewshot/duration_secs = t1 - t0"]
    end
    
    EvalTime1 --> EvalDataset
    EvalDataset --> EvalTime2
    EvalTime2 --> EvalDuration
    
    FewshotTime1 --> FewshotCompute
    FewshotCompute --> FewshotTime2
    FewshotTime2 --> FewshotDuration
```

**Sources:** [vmoe/evaluate/evaluator.py:204-212](), [vmoe/evaluate/fewshot.py:171-192]()

### Integration with ReportProgress

Both evaluators support optional integration with CLU's `ReportProgress` for enhanced monitoring:

```python
# From vmoe/evaluate/evaluator.py:219-223
if report_progress is None:
  return callback_fn
else:
  return report_progress.timed(
      report_progress_name, wait_jax_async_dispatch=False)(callback_fn)
```

This wraps the callback function with timing and progress reporting functionality.

**Sources:** [vmoe/evaluate/evaluator.py:219-223](), [vmoe/evaluate/fewshot.py:220-224]()

## Summary

The VMoE evaluation systems provide comprehensive model assessment through two complementary approaches:

| System | Class | Purpose | Key Metrics |
|--------|-------|---------|-------------|
| Standard | `EvaluateMultipleDatasets` | Multi-dataset supervised evaluation | `prec@1`, `loss` per dataset |
| Few-Shot | `FewShotPeriodicAction` | Transfer learning assessment | `{shot}shot` accuracy across 9 datasets |

Both systems:
- Integrate via `PeriodicCallback` for non-blocking evaluation
- Support flexible scheduling (`every_steps`, `every_secs`, `on_steps`)
- Use compiled `pjit` functions for efficient distributed execution
- Handle fake examples in padded batches via `VALID_KEY` masks
- Write metrics to CLU `MetricWriter` for monitoring
- Reset dataset iterators between evaluations for reproducibility

The standard evaluator focuses on direct task performance, while the few-shot evaluator assesses representation quality and generalization to new tasks with limited supervision.

**Sources:** [vmoe/evaluate/evaluator.py:1-282](), [vmoe/evaluate/fewshot.py:1-419]()

---

