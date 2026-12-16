<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tensor2robot · page 2 Core Framework · fetched 2026-11-24 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta_learning/maml_model.py](meta_learning/maml_model.py)
- [models/abstract_model.py](models/abstract_model.py)
- [models/classification_model.py](models/classification_model.py)
- [models/critic_model.py](models/critic_model.py)
- [models/model_interface.py](models/model_interface.py)
- [models/regression_model.py](models/regression_model.py)
- [models/tpu_model_wrapper.py](models/tpu_model_wrapper.py)

</details>



The Core Framework provides the foundational abstractions and interfaces that define the T2R framework. This includes the base model interface, abstract model implementations, device-specific optimizations, and meta-learning integration. All T2R models inherit from these core abstractions to ensure consistency and compatibility with the broader T2R infrastructure.

For information about training infrastructure that uses these models, see [Training & Evaluation](#4). For details on data specifications that models consume, see [Data Pipeline](#3).

## Model Interface & Abstractions

The core framework is built around two primary abstractions: `ModelInterface` and `AbstractT2RModel`. The `ModelInterface` defines the minimal contract required by T2R infrastructure, while `AbstractT2RModel` provides a comprehensive base implementation that most models inherit from.

```mermaid
graph TB
    MI[ModelInterface<br/>"Minimal interface"] --> AM[AbstractT2RModel<br/>"Base implementation"]
    AM --> CM[CriticModel<br/>"Q-value functions"]
    AM --> RM[RegressionModel<br/>"Continuous output"]
    AM --> CLM[ClassificationModel<br/>"Discrete output"]
    AM --> MAML[MAMLModel<br/>"Meta-learning"]
    AM --> TPU[TPUT2RModelWrapper<br/>"TPU optimization"]
    
    MI --> |"Required methods"| METHODS["get_feature_specification()<br/>get_label_specification()<br/>model_fn()<br/>preprocessor"]
    AM --> |"Core functions"| CORE["inference_network_fn()<br/>model_train_fn()<br/>model_eval_fn()<br/>create_export_outputs_fn()"]
```

**Sources:** [models/model_interface.py:47-145](), [models/abstract_model.py:162-173]()

### ModelInterface

The `ModelInterface` class defines the minimal contract that all T2R models must implement. It specifies essential methods for feature/label specifications, model functions, and device configuration.

| Method | Purpose |
|--------|---------|
| `get_feature_specification()` | Define required input features for each mode |
| `get_label_specification()` | Define required labels for training/evaluation |
| `model_fn()` | Main Estimator model function |
| `preprocessor` | Data preprocessing pipeline |
| `is_device_tpu`/`is_device_gpu` | Device type detection |

**Sources:** [models/model_interface.py:47-145]()

### AbstractT2RModel

The `AbstractT2RModel` provides the primary implementation that most T2R models inherit from. It implements the full model lifecycle through a structured set of abstract methods:

```mermaid
graph LR
    FEATURES["Features"] --> INF["inference_network_fn()"]
    LABELS["Labels"] --> INF
    INF --> OUTPUTS["Inference Outputs"]
    
    OUTPUTS --> TRAIN["model_train_fn()"]
    LABELS --> TRAIN
    TRAIN --> LOSS["Loss"]
    
    OUTPUTS --> EVAL["model_eval_fn()"]
    LABELS --> EVAL
    EVAL --> METRICS["Eval Metrics"]
    
    OUTPUTS --> EXPORT["create_export_outputs_fn()"]
    EXPORT --> PREDICTIONS["Predictions"]
```

**Sources:** [models/abstract_model.py:404-451](), [models/abstract_model.py:453-504]()

The `AbstractT2RModel` separates concerns through distinct abstract methods:

- `inference_network_fn()`: Core network computation producing outputs
- `model_train_fn()`: Loss computation and training logic  
- `model_eval_fn()`: Evaluation metrics computation
- `create_export_outputs_fn()`: Model serving and export logic

### Specialized Model Types

The framework provides specialized model classes for common use cases:

**CriticModel** - For Q-value function models in reinforcement learning:
```python
@abc.abstractmethod
def q_func(self, features, scope, mode, config=None, params=None, reuse=tf.AUTO_REUSE):
    """Q(state, action) value function."""
```

**RegressionModel** - For continuous output prediction:
```python
@abc.abstractmethod  
def a_func(self, features, scope, mode, config=None, params=None, reuse=tf.AUTO_REUSE):
    """A(state) regression function."""
```

**ClassificationModel** - For discrete output prediction:
```python
@abc.abstractmethod
def a_func(self, features, scope, mode, config=None, params=None):
    """The F(state) function."""
```

**Sources:** [models/critic_model.py:138-169](), [models/regression_model.py:56-89](), [models/classification_model.py:89-115]()

## TPU Support & Optimization

The `TPUT2RModelWrapper` provides TPU-specific optimizations while maintaining compatibility with CPU/GPU inference. It handles bfloat16 conversion, cross-shard optimization, and TPU-specific model function requirements.

```mermaid
graph TB
    BASE[Base T2R Model] --> WRAPPER[TPUT2RModelWrapper]
    WRAPPER --> TPU_SPEC["TPU Specifications<br/>bfloat16 conversion"]
    WRAPPER --> CROSS_SHARD["CrossShardOptimizer<br/>gradient aggregation"]
    WRAPPER --> TPU_EST["TPUEstimatorSpec<br/>TPU-specific outputs"]
    
    TPU_SPEC --> |"Training"| BFLOAT16["bfloat16_scope()<br/>memory optimization"]
    TPU_SPEC --> |"Inference"| FLOAT32["cast_bfloat16_to_float32()<br/>compatibility"]
    
    CROSS_SHARD --> OPT["get_cross_shard_optimizer()"]
    TPU_EST --> SCAFFOLD["scaffold_fn<br/>initialization"]
```

**Sources:** [models/tpu_model_wrapper.py:53-75](), [models/tpu_model_wrapper.py:45-49]()

### Key TPU Optimizations

**Data Type Conversion**: The wrapper automatically converts float32 tensors to bfloat16 for TPU training while maintaining float32 for CPU/GPU inference:

```python
# TPU training uses bfloat16 for memory efficiency
if self._train_in_bfloat16 and mode == tf_estimator.ModeKeys.TRAIN:
    with contrib_tpu.bfloat16_scope():
        inference_outputs = self._t2r_model.inference_network_fn(...)
```

**Cross-Shard Optimization**: Gradients are aggregated across TPU cores using `CrossShardOptimizer`:

```python
optimizer = get_cross_shard_optimizer(self._t2r_model.create_optimizer(params))
```

**TPU Estimator Integration**: Returns `TPUEstimatorSpec` instead of standard `EstimatorSpec` for TPU compatibility.

**Sources:** [models/tpu_model_wrapper.py:185-191](), [models/tpu_model_wrapper.py:236-237](), [models/tpu_model_wrapper.py:218-219]()

## Meta-Learning Integration

The `MAMLModel` extends `AbstractT2RModel` to support Model-Agnostic Meta-Learning (MAML). It wraps any base T2R model and adds meta-learning capabilities through task-specific adaptation.

```mermaid
graph TB
    BASE_MODEL[Base T2R Model] --> MAML[MAMLModel]
    MAML --> TASK_BATCH["Task Batch<br/>condition/inference split"]
    
    TASK_BATCH --> MAP_FN["_map_task_learn()<br/>vectorized across tasks"]
    MAP_FN --> INNER_LOOP["MAMLInnerLoopGradientDescent<br/>adaptation steps"]
    
    INNER_LOOP --> CONDITION["Condition Outputs<br/>before adaptation"]
    INNER_LOOP --> INFERENCE["Inference Outputs<br/>after adaptation"]
    
    CONDITION --> META_LOSS["Meta Loss<br/>outer loop optimization"]
    INFERENCE --> META_LOSS
    
    META_LOSS --> GRADIENTS["Meta Gradients<br/>update base model"]
```

**Sources:** [meta_learning/maml_model.py:71-112](), [meta_learning/maml_model.py:186-227]()

### MAML Architecture

The `MAMLModel` operates on batches of tasks, each containing conditioning data (for adaptation) and inference data (for evaluation):

**Task Structure**:
```python
# Each task contains condition and inference examples
elems = ((features.condition.features, features.condition.labels),) * num_inner_loop_steps + \
        ((features.inference.features, unused_inference_labels),)
```

**Inner Loop Process**:
1. **Condition Phase**: Model processes conditioning examples
2. **Adaptation**: Gradient descent on condition loss  
3. **Inference Phase**: Adapted model processes inference examples
4. **Meta Loss**: Outer loop optimizes based on inference performance

**Vectorization**: The framework supports both `tf.map_fn` and `tf.vectorized_map` (parallel_for) for efficient task processing.

**Sources:** [meta_learning/maml_model.py:296-298](), [meta_learning/maml_model.py:258-288](), [meta_learning/maml_model.py:200-227]()

### Meta-Learning Model Functions

The `MAMLModel` overrides key `AbstractT2RModel` methods to support meta-learning:

- `get_feature_specification()`: Returns MAML-specific feature specs with condition/inference structure
- `inference_network_fn()`: Executes inner loop adaptation and returns both conditioned and unconditioned outputs  
- `model_train_fn()`: Computes meta-loss using base model's training function on flattened inference data
- `create_train_op()`: Supports configurable variable scoping for meta-parameter updates

**Sources:** [meta_learning/maml_model.py:126-137](), [meta_learning/maml_model.py:229-354](), [meta_learning/maml_model.py:373-413]()

---

