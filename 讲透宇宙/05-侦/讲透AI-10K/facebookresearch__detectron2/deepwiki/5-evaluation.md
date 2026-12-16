<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 5 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_ZOO.md](MODEL_ZOO.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [detectron2/config/defaults.py](detectron2/config/defaults.py)
- [detectron2/engine/defaults.py](detectron2/engine/defaults.py)
- [detectron2/engine/hooks.py](detectron2/engine/hooks.py)
- [detectron2/engine/train_loop.py](detectron2/engine/train_loop.py)
- [detectron2/utils/events.py](detectron2/utils/events.py)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/utils/test_tensorboardx.py](tests/utils/test_tensorboardx.py)

</details>



This document describes Detectron2's evaluation framework for computing metrics on validation/test datasets. It covers the `DatasetEvaluator` interface, the `inference_on_dataset` function, integration with the training loop via `EvalHook`, and common evaluators like `COCOEvaluator`.

For information about training workflows and hooks, see [Training System](#4). For visualization of results, see [Visualization](#6).

---

## Overview

The evaluation system in Detectron2 provides a standardized framework for computing metrics during or after training. The system is designed around the `DatasetEvaluator` interface, which defines how to collect predictions and compute final metrics. The framework supports:

- Running inference on entire datasets via `inference_on_dataset`
- Computing standard metrics (AP, AR for COCO, accuracy for classification, etc.)
- Integration with the training loop through `EvalHook`
- Custom evaluator implementation for novel tasks
- Result verification against expected values

The evaluation process is separate from model inference, allowing flexible metric computation without modifying model code.

Sources: [detectron2/engine/defaults.py:32-37](), [detectron2/engine/defaults.py:613-666]()

---

## Core Components

### DatasetEvaluator Interface

The `DatasetEvaluator` class is the base interface that all evaluators must implement. It defines a protocol for processing predictions and computing metrics:

**Required Methods:**
- `reset()`: Called before starting evaluation on a dataset
- `process(inputs, outputs)`: Called for each batch, receives model inputs and outputs
- `evaluate()`: Called after all batches, computes and returns final metrics as a dict

The evaluator accumulates predictions during `process()` calls and performs metric computation in `evaluate()`. This separation allows efficient batched inference without holding all results in memory simultaneously.

Sources: [detectron2/engine/defaults.py:32-34](), [detectron2/engine/defaults.py:629-630]()

### inference_on_dataset Function

The `inference_on_dataset` function orchestrates the evaluation workflow. It takes a model, data loader, and evaluator, then:

1. Resets the evaluator
2. Iterates through the data loader
3. Runs model inference on each batch
4. Passes inputs and outputs to the evaluator's `process()` method
5. Calls `evaluate()` to obtain final metrics
6. Returns the metrics dictionary

This function handles the iteration logic so evaluators only need to implement metric computation.

```mermaid
graph TB
    Start["inference_on_dataset(model, data_loader, evaluator)"]
    Reset["evaluator.reset()"]
    Loop["For each batch in data_loader"]
    Inference["outputs = model(inputs)"]
    Process["evaluator.process(inputs, outputs)"]
    Evaluate["results = evaluator.evaluate()"]
    Return["return results"]
    
    Start --> Reset
    Reset --> Loop
    Loop --> Inference
    Inference --> Process
    Process --> Loop
    Loop --> Evaluate
    Evaluate --> Return
    
    style Start fill:#f9f9f9
    style Evaluate fill:#f9f9f9
    style Return fill:#f9f9f9
```

**Diagram: inference_on_dataset Execution Flow**

Sources: [detectron2/engine/defaults.py:653](), [detectron2/evaluation module reference]()

### Common Evaluators

**COCOEvaluator**

The most commonly used evaluator for object detection, instance segmentation, and keypoint detection tasks on COCO-format datasets. It computes:
- Box AP (Average Precision) at multiple IoU thresholds
- Mask AP for instance segmentation
- Keypoint AP for pose estimation
- AR (Average Recall) metrics

**Other Built-in Evaluators**
- `SemSegEvaluator`: For semantic segmentation (pixel accuracy, mIoU)
- `CityscapesEvaluator`: For Cityscapes-specific metrics
- `PascalVOCEvaluator`: For Pascal VOC detection metrics
- `LVISEvaluator`: For LVIS dataset evaluation
- `COCOPanopticEvaluator`: For panoptic segmentation

Sources: [detectron2/engine/defaults.py:32](), [MODEL_ZOO.md:1-28]()

---

## Evaluation Workflow

### Standard Evaluation Process

```mermaid
graph LR
    subgraph "Setup"
        Config["Config (cfg)"]
        BuildModel["build_model(cfg)"]
        BuildLoader["build_detection_test_loader(cfg, dataset_name)"]
        BuildEval["build_evaluator(cfg, dataset_name)"]
    end
    
    subgraph "Execution"
        InferenceFunc["inference_on_dataset"]
        ModelInfer["Model Inference<br/>(batched)"]
        AccumPreds["Accumulate Predictions<br/>(evaluator.process)"]
        ComputeMetrics["Compute Metrics<br/>(evaluator.evaluate)"]
    end
    
    subgraph "Output"
        ResultDict["Results Dict<br/>{bbox/AP: 0.379, ...}"]
        PrintCSV["print_csv_format"]
        LogMetrics["EventStorage Logging"]
    end
    
    Config --> BuildModel
    Config --> BuildLoader
    Config --> BuildEval
    
    BuildModel --> InferenceFunc
    BuildLoader --> InferenceFunc
    BuildEval --> InferenceFunc
    
    InferenceFunc --> ModelInfer
    ModelInfer --> AccumPreds
    AccumPreds --> ComputeMetrics
    ComputeMetrics --> ResultDict
    
    ResultDict --> PrintCSV
    ResultDict --> LogMetrics
    
    style InferenceFunc fill:#f9f9f9
    style ResultDict fill:#f9f9f9
```

**Diagram: Complete Evaluation Workflow**

The typical evaluation workflow involves:

1. **Configuration**: Specify test dataset(s) in `cfg.DATASETS.TEST`
2. **Build Components**: Create model, test data loader, and evaluator
3. **Run Inference**: Call `inference_on_dataset` which handles the loop
4. **Process Results**: Evaluator computes metrics and returns a dictionary
5. **Report Metrics**: Print or log the results

Sources: [detectron2/engine/defaults.py:613-666](), [detectron2/engine/defaults.py:637-654]()

### DefaultTrainer.test() Method

The `DefaultTrainer.test()` class method provides a convenient wrapper for evaluation:

```python
@classmethod
def test(cls, cfg, model, evaluators=None):
    """
    Evaluate the given model on cfg.DATASETS.TEST.
    
    Args:
        cfg (CfgNode): Configuration
        model (nn.Module): Model with loaded weights
        evaluators (list[DatasetEvaluator] or None): Custom evaluators
        
    Returns:
        dict: Results dictionary with metrics
    """
```

**Behavior:**
- Iterates over each dataset in `cfg.DATASETS.TEST`
- Builds test data loader via `build_test_loader(cfg, dataset_name)`
- Builds evaluator via `build_evaluator(cfg, dataset_name)` if not provided
- Calls `inference_on_dataset(model, data_loader, evaluator)`
- Logs results in CSV format
- Returns OrderedDict of results keyed by dataset name

Sources: [detectron2/engine/defaults.py:613-666]()

### Result Dictionary Format

Evaluation results are returned as a dictionary with metric names as keys:

| Metric Key | Description | Example Value |
|------------|-------------|---------------|
| `bbox/AP` | Box Average Precision | 37.9 |
| `bbox/AP50` | Box AP at IoU=0.50 | 58.2 |
| `bbox/AP75` | Box AP at IoU=0.75 | 41.3 |
| `bbox/APl` | Box AP for large objects | 48.1 |
| `segm/AP` | Mask Average Precision | 35.2 |
| `keypoint/AP` | Keypoint Average Precision | 64.2 |

The exact metrics depend on the evaluator used. COCO evaluators follow the COCO evaluation protocol.

Sources: [MODEL_ZOO.md:76-201](), [detectron2/engine/defaults.py:656-662]()

---

## Integration with Training

### EvalHook

The `EvalHook` integrates evaluation into the training loop. It runs evaluation periodically during training based on `cfg.TEST.EVAL_PERIOD`:

```mermaid
graph TB
    subgraph "Training Loop"
        TrainIter["Training Iteration"]
        CheckPeriod{"(iter + 1) % EVAL_PERIOD == 0<br/>OR<br/>iter == max_iter - 1"}
        ContinueTrain["Continue Training"]
    end
    
    subgraph "EvalHook Execution"
        TestFunc["test_and_save_results()"]
        RunTest["DefaultTrainer.test(cfg, model)"]
        SaveResults["Store in trainer._last_eval_results"]
        PutStorage["Put metrics in EventStorage"]
    end
    
    subgraph "Downstream Hooks"
        BestCheck["BestCheckpointer<br/>(saves best model)"]
        Writers["PeriodicWriter<br/>(logs metrics)"]
    end
    
    TrainIter --> CheckPeriod
    CheckPeriod -->|No| ContinueTrain
    CheckPeriod -->|Yes| TestFunc
    
    TestFunc --> RunTest
    RunTest --> SaveResults
    SaveResults --> PutStorage
    
    PutStorage --> BestCheck
    PutStorage --> Writers
    BestCheck --> ContinueTrain
    Writers --> ContinueTrain
    
    style CheckPeriod fill:#f9f9f9
    style RunTest fill:#f9f9f9
```

**Diagram: EvalHook Integration in Training**

**Configuration:**
- `cfg.TEST.EVAL_PERIOD`: Number of iterations between evaluations (0 disables)
- `cfg.DATASETS.TEST`: List of datasets to evaluate on
- Evaluation runs after the last iteration regardless of period

**Hook Registration in DefaultTrainer:**

The `EvalHook` is registered in `DefaultTrainer.build_hooks()` along with other standard hooks:

```python
def build_hooks(self):
    ret = [
        hooks.IterationTimer(),
        hooks.LRScheduler(),
        hooks.PreciseBN(...),  # if enabled
    ]
    
    if comm.is_main_process():
        ret.append(hooks.PeriodicCheckpointer(...))
    
    def test_and_save_results():
        self._last_eval_results = self.test(self.cfg, self.model)
        return self._last_eval_results
    
    ret.append(hooks.EvalHook(cfg.TEST.EVAL_PERIOD, test_and_save_results))
    
    if comm.is_main_process():
        ret.append(hooks.PeriodicWriter(self.build_writers(), period=20))
    
    return ret
```

Sources: [detectron2/engine/defaults.py:452-500](), [detectron2/engine/defaults.py:488-494](), [detectron2/engine/hooks.py:38]()

### Result Verification

The `verify_results` function checks if evaluation metrics match expected values specified in `cfg.TEST.EXPECTED_RESULTS`:

**Configuration Format:**
```python
cfg.TEST.EXPECTED_RESULTS = [
    ["bbox", "AP", 38.5, 0.2],  # [task, metric, expected_value, tolerance]
    ["segm", "AP", 35.2, 0.2],
]
```

This is useful for:
- Regression testing of model performance
- CI/CD pipelines that verify model quality
- Detecting unexpected performance degradation

The verification runs after training completes if expected results are configured.

Sources: [detectron2/engine/defaults.py:521-526](), [detectron2/config/defaults.py:601-604]()

---

## Custom Evaluators

### Implementing DatasetEvaluator

To create a custom evaluator, subclass `DatasetEvaluator` and implement three methods:

```python
class MyCustomEvaluator(DatasetEvaluator):
    def reset(self):
        """Called before evaluation begins. Initialize state."""
        self._predictions = []
        
    def process(self, inputs, outputs):
        """
        Called for each batch.
        
        Args:
            inputs: List[dict] - model inputs (same format as training)
            outputs: List[dict] - model outputs (instances, scores, etc.)
        """
        for input, output in zip(inputs, outputs):
            # Extract relevant information
            self._predictions.append({
                "image_id": input["image_id"],
                "instances": output["instances"],
            })
    
    def evaluate(self):
        """
        Called after all batches. Compute and return metrics.
        
        Returns:
            dict: Metrics dictionary, e.g. {"my_metric": 0.95}
        """
        # Compute metrics from self._predictions
        metric_value = compute_my_metric(self._predictions)
        return {"my_metric": metric_value}
```

**Key Considerations:**
- `process()` is called with the exact format the model outputs (see [Model Output Format](#3.5))
- Predictions should be accumulated efficiently (avoid excessive memory usage)
- Metrics are computed only once in `evaluate()`, not per-batch
- Return values must be JSON-serializable (primitive types, lists, dicts)

Sources: [detectron2/engine/defaults.py:629-630]()

### Registering with DefaultTrainer

To use a custom evaluator with `DefaultTrainer`, override `build_evaluator()`:

```python
class MyTrainer(DefaultTrainer):
    @classmethod
    def build_evaluator(cls, cfg, dataset_name):
        """
        Create evaluator for the given dataset.
        
        Args:
            cfg: Configuration object
            dataset_name: Name of dataset being evaluated
            
        Returns:
            DatasetEvaluator or None
        """
        if dataset_name == "my_custom_dataset":
            return MyCustomEvaluator(...)
        elif "coco" in dataset_name:
            return COCOEvaluator(dataset_name, cfg, ...)
        else:
            return None
```

This method is called by `DefaultTrainer.test()` for each dataset in `cfg.DATASETS.TEST`.

Sources: [detectron2/engine/defaults.py:596-610](), [detectron2/engine/defaults.py:644-652]()

---

## Evaluation Configuration

### Key Configuration Options

**Dataset Selection:**
- `cfg.DATASETS.TEST`: Tuple of dataset names to evaluate on (e.g., `("coco_2017_val",)`)

**Evaluation Period:**
- `cfg.TEST.EVAL_PERIOD`: Iterations between evaluations during training (0 = disabled, only final eval)

**Expected Results:**
- `cfg.TEST.EXPECTED_RESULTS`: List of [task, metric, value, tolerance] for verification

**Detection-Specific:**
- `cfg.TEST.DETECTIONS_PER_IMAGE`: Maximum detections to return per image (default: 100)
- `cfg.TEST.AUG.ENABLED`: Enable test-time augmentation
- `cfg.TEST.KEYPOINT_OKS_SIGMAS`: Keypoint OKS sigmas for evaluation

**Precise BN:**
- `cfg.TEST.PRECISE_BN.ENABLED`: Recompute BN statistics on eval set before evaluation
- `cfg.TEST.PRECISE_BN.NUM_ITER`: Number of iterations for BN recomputation

Sources: [detectron2/config/defaults.py:598-623]()

### Evaluation-Only Mode

To run evaluation without training:

```python
# Command line
python train_net.py --config-file config.yaml --eval-only MODEL.WEIGHTS /path/to/model.pth

# In code
if args.eval_only:
    model = trainer.build_model(cfg)
    DetectionCheckpointer(model, save_dir=cfg.OUTPUT_DIR).resume_or_load(
        cfg.MODEL.WEIGHTS, resume=args.resume
    )
    res = trainer.test(cfg, model)
    if cfg.TEST.EXPECTED_RESULTS:
        verify_results(cfg, res)
    return res
```

The `--eval-only` flag is handled by `default_argument_parser` and skips the training loop.

Sources: [detectron2/engine/defaults.py:116](), [tools/train_net.py example usage]()

---

## Result Utilities

### print_csv_format

The `print_csv_format` function formats evaluation results as a CSV table for easy viewing:

```python
from detectron2.evaluation import print_csv_format

results = {
    "bbox/AP": 37.9,
    "bbox/AP50": 58.2,
    "bbox/AP75": 41.3,
    "segm/AP": 35.2,
}

print_csv_format(results)
# Output:
# bbox/AP,bbox/AP50,bbox/AP75,segm/AP
# 37.9,58.2,41.3,35.2
```

This is automatically called by `DefaultTrainer.test()` for each dataset.

Sources: [detectron2/engine/defaults.py:35-36](), [detectron2/engine/defaults.py:661-662]()

### EventStorage Integration

During training with `EvalHook`, evaluation metrics are written to `EventStorage` and can be:
- Logged to JSON via `JSONWriter`
- Visualized in TensorBoard via `TensorboardXWriter`  
- Printed to console via `CommonMetricPrinter`
- Accessed programmatically via `trainer.storage.latest()`

Metrics are stored with their iteration number, allowing tracking of validation performance over time.

Sources: [detectron2/engine/defaults.py:488-494](), [detectron2/utils/events.py:321-558]()

---

## Summary

| Component | Purpose | Key Method/Function |
|-----------|---------|---------------------|
| `DatasetEvaluator` | Interface for evaluators | `process()`, `evaluate()` |
| `inference_on_dataset` | Runs model on dataset and computes metrics | Main evaluation function |
| `COCOEvaluator` | COCO-format metric computation | Standard for detection/segmentation |
| `EvalHook` | Periodic evaluation during training | Registered in `build_hooks()` |
| `DefaultTrainer.test()` | High-level evaluation wrapper | Class method for evaluation |
| `build_evaluator()` | Factory for evaluator instances | Override for custom evaluators |

The evaluation system is designed to be modular and extensible. While `COCOEvaluator` handles most standard cases, custom evaluators can be easily integrated by implementing the `DatasetEvaluator` interface and overriding `build_evaluator()` in your trainer.

Sources: [detectron2/engine/defaults.py:32-37](), [detectron2/engine/defaults.py:452-667](), [detectron2/engine/hooks.py:30-42]()

---

