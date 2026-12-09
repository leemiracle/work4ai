<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page Distillation Strategies · fetched 2026-11-28 -->

# Distillation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/distillation/feature_extraction/projection_test.py](tests/distillation/feature_extraction/projection_test.py)
- [tests/distillation/feature_extraction/sowed_module_test.py](tests/distillation/feature_extraction/sowed_module_test.py)
- [tests/distillation/strategies/attention_test.py](tests/distillation/strategies/attention_test.py)
- [tests/distillation/strategies/feature_pooling_test.py](tests/distillation/strategies/feature_pooling_test.py)
- [tests/distillation/strategies/feature_projection_test.py](tests/distillation/strategies/feature_projection_test.py)
- [tests/perf/trace_test.py](tests/perf/trace_test.py)
- [tunix/distillation/feature_extraction/__init__.py](tunix/distillation/feature_extraction/__init__.py)
- [tunix/distillation/feature_extraction/projection.py](tunix/distillation/feature_extraction/projection.py)
- [tunix/distillation/feature_extraction/sowed_module.py](tunix/distillation/feature_extraction/sowed_module.py)
- [tunix/distillation/strategies/__init__.py](tunix/distillation/strategies/__init__.py)
- [tunix/distillation/strategies/attention.py](tunix/distillation/strategies/attention.py)
- [tunix/distillation/strategies/feature_pooling.py](tunix/distillation/strategies/feature_pooling.py)
- [tunix/distillation/strategies/feature_projection.py](tunix/distillation/strategies/feature_projection.py)
- [tunix/perf/trace.py](tunix/perf/trace.py)

</details>



This wiki page provides a comprehensive technical reference for knowledge distillation strategies implemented in the Tunix framework. It details the architecture of logit-based distillation, sowed-module feature extraction, feature pooling and projection mechanisms, attention transfer, temperature scaling, and composite loss computation.

---

## 1. Strategy Architecture Overview

Tunix structures knowledge distillation around the `BaseStrategy` abstract base class located in `tunix/distillation/strategies/base_strategy.py` [tunix/distillation/strategies/base_strategy.py:1](). Concrete strategies inherit from `BaseStrategy` to implement specialized knowledge transfer modalities, including logit matching, feature pooling, feature projection, and attention transfer.

```mermaid
graph TB
    subgraph "Code Entity Space: Strategy Hierarchy"
        BaseStrategy["BaseStrategy<br/>tunix.distillation.strategies.base_strategy"]
        LogitStrategy["LogitStrategy<br/>tunix.distillation.strategies.logit"]
        FeaturePoolingStrategy["FeaturePoolingStrategy<br/>tunix.distillation.strategies.feature_pooling"]
        FeatureProjectionStrategy["FeatureProjectionStrategy<br/>tunix.distillation.strategies.feature_projection"]
        AttentionTransferStrategy["AttentionTransferStrategy<br/>tunix.distillation.strategies.attention"]
        AttentionProjectionStrategy["AttentionProjectionStrategy<br/>tunix.distillation.strategies.attention"]
    end

    BaseStrategy --> LogitStrategy
    BaseStrategy --> FeaturePoolingStrategy
    BaseStrategy --> FeatureProjectionStrategy
    FeaturePoolingStrategy --> AttentionTransferStrategy
    FeatureProjectionStrategy --> AttentionProjectionStrategy
```

Sources: [tunix/distillation/strategies/base_strategy.py](), [tunix/distillation/strategies/logit.py](), [tunix/distillation/strategies/feature_pooling.py](), [tunix/distillation/strategies/feature_projection.py](), [tunix/distillation/strategies/attention.py]()

---

## 2. LogitStrategy and Temperature Scaling

The `LogitStrategy` class implemented in `tunix/distillation/strategies/logit.py` performs logit-based knowledge distillation. It matches soft probability distributions between the teacher model and student model using temperature scaling alongside a standard task cross-entropy loss.

### Constructor Parameters and Data Flow

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `student_forward_fn` | `ModelForwardCallable[jax.Array]` | Required | Callable executing the student forward pass |
| `teacher_forward_fn` | `ModelForwardCallable[jax.Array]` | Required | Callable executing the teacher forward pass |
| `labels_fn` | `Callable[..., jax.Array]` | Required | Function generating ground truth labels |
| `temperature` | `float` | `2.0` | Softening temperature factor ($T > 0$) |
| `alpha` | `float` | `0.5` | Weight balance between distillation loss and task loss ($[0.0, 1.0]$) |

Sources: [tunix/distillation/strategies/logit.py]()

```mermaid
graph TB
    subgraph "Code Entity Space: LogitStrategy Execution"
        Inputs["inputs: dict[str, jax.Array]"]
        StudentFwd["_student_forward_fn(student_model, **inputs)<br/>tunix.distillation.strategies.logit"]
        TeacherFwd["_teacher_forward_fn(teacher_model, **inputs)<br/>tunix.distillation.strategies.logit"]
        ScaleTemp["Divide by temperature T<br/>logit / temperature"]
        ComputeKL["jax.nn.log_softmax & softmax<br/>KL Divergence calculation"]
        TaskLoss["optax.softmax_cross_entropy<br/>Task Loss"]
        CombineLoss["alpha * distillation_loss + (1 - alpha) * task_loss"]
    end

    Inputs --> StudentFwd
    Inputs --> TeacherFwd
    StudentFwd --> ScaleTemp
    TeacherFwd --> ScaleTemp
    ScaleTemp --> ComputeKL
    StudentFwd --> TaskLoss
    ComputeKL --> CombineLoss
    TaskLoss --> CombineLoss
```

Sources: [tunix/distillation/strategies/logit.py]()

---

## 3. Sowed-Module Feature Extraction

To capture intermediate representations without altering model definitions manually, Tunix provides the `SowedModule` utility in `tunix/distillation/feature_extraction/sowed_module.py`. This wraps `nnx.Module` instances to store intermediate outputs using Flax's `nnx.Intermediate` state tagging [tunix/distillation/feature_extraction/sowed_module.py:21-44]().

### Key Functions and Classes

* `SowedModule`: An `nnx.Module` wrapper that captures the return value of its `wrapped_model` during `__call__` and records it under the tag `intermediate_output` [tunix/distillation/feature_extraction/sowed_module.py:21-44]().
* `wrap_model_with_sowed_modules`: Recursively traverses an `nnx.Module` and replaces instances of target modules with `SowedModule` in-place [tunix/distillation/feature_extraction/sowed_module.py:54-121]().
* `pop_sowed_intermediate_outputs`: Extracts and pops sowed intermediate states from the model container [tunix/distillation/feature_extraction/sowed_module.py:47-51]().
* `unwrap_sowed_modules`: Restores original modules by unwrapping `SowedModule` instances in-place [tunix/distillation/feature_extraction/sowed_module.py:123-179]().

```mermaid
graph TB
    subgraph "Code Entity Space: SowedModule Wrapping"
        RootModel["nnx.Module<br/>Root Model Instance"]
        IterModules["model.iter_modules()<br/>Traversal"]
        CheckType["isinstance(module, modules_to_capture)"]
        WrapInstance["SowedModule(module)<br/>tunix.distillation.feature_extraction.sowed_module"]
        StoreIntermediate["self.sow(nnx.Intermediate, 'intermediate_output', output)<br/>Sow Operation"]
        PopIntermediates["pop_sowed_intermediate_outputs(model)<br/>Extract State"]
    end

    RootModel --> IterModules
    IterModules --> CheckType
    CheckType -->|Match| WrapInstance
    WrapInstance --> StoreIntermediate
    StoreIntermediate --> PopIntermediates
```

Sources: [tunix/distillation/feature_extraction/sowed_module.py:21-179]()

---

## 4. Feature Pooling and Projection Strategies

When distilling internal representations across models with mismatched hidden dimensions or layer counts, Tunix offers `FeaturePoolingStrategy` and `FeatureProjectionStrategy`.

### FeaturePoolingStrategy

Implemented in `tunix/distillation/strategies/feature_pooling.py`, this strategy extracts feature maps using `SowedModule`, aligns their shapes via average pooling (`avg_pool_array_to_target_shape`), and computes the loss using cosine distance (`optax.cosine_distance`) [tunix/distillation/strategies/feature_pooling.py:30-79]().

```python
# Default cosine distance feature loss calculation
lambda student_features, teacher_features: jnp.mean(
    optax.cosine_distance(
        student_features, teacher_features, axis=cosine_distance_axis
    )
)
```
Sources: [tunix/distillation/strategies/feature_pooling.py:73-79]()

### FeatureProjectionStrategy & ModelWithFeatureProjection

Implemented in `tunix/distillation/strategies/feature_projection.py` and `tunix/distillation/feature_extraction/projection.py`, this approach passes captured student features through a linear projection layer (`nnx.LinearGeneral`) to match the teacher's feature dimension space [tunix/distillation/feature_extraction/projection.py:26-64]().

* `ModelWithFeatureProjection`: Wraps a base model, captures intermediate features, and applies `projection_layer` [tunix/distillation/feature_extraction/projection.py:26-64]().
* `setup_models_with_feature_projection`: Wraps student and teacher models, runs a dummy forward pass to infer shapes, and instantiates the projection layer [tunix/distillation/feature_extraction/projection.py:67-120]().

```mermaid
graph TB
    subgraph "Code Entity Space: Feature Projection Workflow"
        Student["Student Model"]
        Teacher["Teacher Model"]
        SetupProj["setup_models_with_feature_projection()<br/>tunix.distillation.feature_extraction.projection"]
        WrapProj["ModelWithFeatureProjection<br/>tunix.distillation.feature_extraction.projection"]
        LinearGeneral["nnx.LinearGeneral<br/>Projection Layer"]
        ComputeProjLoss["Feature Loss via MSE<br/>FeatureProjectionStrategy"]
    end

    Student --> SetupProj
    Teacher --> SetupProj
    SetupProj --> WrapProj
    WrapProj --> LinearGeneral
    LinearGeneral --> ComputeProjLoss
```

Sources: [tunix/distillation/feature_extraction/projection.py:26-120](), [tunix/distillation/strategies/feature_projection.py:30-198]()

---

## 5. Attention Transfer and Attention Projection

The `AttentionTransferStrategy` and `AttentionProjectionStrategy` inherit from `FeaturePoolingStrategy` and `FeatureProjectionStrategy` respectively, specializing in distilling attention map distributions from specific attention modules [tunix/distillation/strategies/attention.py:28-115]().

* `AttentionTransferStrategy`: Minimizes cosine distance between student and teacher attention maps [tunix/distillation/strategies/attention.py:28-67]().
* `AttentionProjectionStrategy`: Projects student attention maps using mean squared error over projected dimensions [tunix/distillation/strategies/attention.py:70-115]().

Sources: [tunix/distillation/strategies/attention.py:28-115]()

---

## 6. Loss Computation and Evaluation

All distillation strategies implement two primary loss computation hooks invoked by `DistillationTrainer`:

1. `compute_loss`: Computes the composite loss combining the distillation objective (KL divergence, MSE, or cosine distance) and the task objective (softmax cross-entropy) weighted by $\alpha$ [tunix/distillation/strategies/feature_projection.py:159-198](), [tunix/distillation/strategies/feature_pooling.py:157-199]().
2. `compute_eval_loss`: Computes the task-specific validation loss (softmax cross-entropy on final logits) independently of the distillation objective [tunix/distillation/strategies/feature_projection.py:137-157]().

Sources: [tunix/distillation/strategies/feature_projection.py:137-198](), [tunix/distillation/strategies/feature_pooling.py:135-199]()

---

