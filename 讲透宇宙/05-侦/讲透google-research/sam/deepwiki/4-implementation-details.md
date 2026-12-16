<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/sam · page 4 Implementation Details · fetched 2026-11-24 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam_jax/imagenet_models/load_model.py](sam_jax/imagenet_models/load_model.py)
- [sam_jax/training_utils/flax_training.py](sam_jax/training_utils/flax_training.py)

</details>



This document provides detailed technical documentation of the core implementation components and utilities in the SAM framework. It covers the low-level mechanisms for model instantiation, training infrastructure, checkpoint management, and the SAM algorithm implementation.

For information about specific model architectures and their configurations, see [Model Architectures](#3.3). For dataset processing and augmentation strategies, see [Data Augmentation](#4.2). For the high-level training workflow, see [Training Pipeline](#3.1).

## Model Instantiation and Loading System

The SAM framework implements a flexible model management system that handles both from-scratch training and fine-tuning scenarios. The core functionality is centralized in the `get_model()` function, which serves as the primary entry point for model creation.

### Model Creation Workflow

```mermaid
graph TD
    A["get_model()"] --> B{"Model Type Check"}
    B -->|"ResNet50/101/152"| C["resnet.ResNet50/101/152.partial()"]
    B -->|"EfficientNet variants"| D["efficientnet.get_efficientnet_module()"]
    C --> E["create_image_model()"]
    D --> E
    E --> F["flax.nn.Model instantiation"]
    F --> G{"FLAGS.from_pretrained_checkpoint?"}
    G -->|"No"| H["Return fresh model"]
    G -->|"Yes"| I{"num_classes == 1000?"}
    I -->|"Yes"| J["checkpoints.restore_checkpoint()"]
    I -->|"No"| K["_replace_dense_layer()"]
    J --> H
    K --> H
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bfb,stroke:#333,stroke-width:2px
```

**Model Creation Flow: From Architecture Selection to Initialized Model**

The `create_image_model()` function handles the low-level FLAX model instantiation using a standardized input shape of `(batch_size, image_size, image_size, 3)`. The function initializes both the model parameters and the associated state collections required for stateful layers like batch normalization.

**Sources:** [sam_jax/imagenet_models/load_model.py:44-64](), [sam_jax/imagenet_models/load_model.py:94-161]()

### Fine-tuning and Head Replacement

For transfer learning scenarios where the number of output classes differs from the pre-trained model, the `_replace_dense_layer()` function performs selective parameter transfer. This mechanism preserves all pre-trained weights except for the final classification head, which is replaced with a randomly initialized layer matching the target number of classes.

| Component | Function | Purpose |
|-----------|----------|---------|
| Model Loading | `get_model()` | Primary model factory function |
| FLAX Instantiation | `create_image_model()` | Low-level model creation with state |
| Transfer Learning | `_replace_dense_layer()` | Head replacement for fine-tuning |
| Architecture Registry | `_AVAILABLE_MODEL_NAMES` | Supported model architectures |

**Sources:** [sam_jax/imagenet_models/load_model.py:72-91](), [sam_jax/imagenet_models/load_model.py:39-41]()

## Training Infrastructure and SAM Implementation

The training infrastructure is built around the `train_step()` function, which implements the core SAM algorithm alongside standard SGD. The system uses JAX's `pmap` for distributed training and provides comprehensive gradient computation mechanisms.

### SAM Algorithm Implementation

```mermaid
graph TD
    A["train_step()"] --> B{"FLAGS.sam_rho > 0?"}
    B -->|"Yes"| C["get_sam_gradient()"]
    B -->|"No"| D["Standard SGD gradient"]
    
    C --> E["forward_and_loss() - First pass"]
    E --> F["jax.value_and_grad()"]
    F --> G["dual_vector() - Normalize gradient"]
    G --> H["Add perturbation: θ + ρ * ∇L(θ)/||∇L(θ)||"]
    H --> I["forward_and_loss() - Second pass"]
    I --> J["jax.value_and_grad() on perturbed model"]
    
    D --> K["Single forward_and_loss()"]
    K --> L["jax.value_and_grad()"]
    
    J --> M["jax.lax.pmean() - Sync gradients"]
    L --> M
    M --> N["clip_by_global_norm()"]
    N --> O["optimizer.apply_gradient()"]
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
```

**SAM Training Step: Sharpness-Aware vs Standard Gradient Computation**

The `get_sam_gradient()` function implements the core SAM algorithm through a two-stage process. First, it computes the gradient on the current parameters, normalizes it using `dual_vector()`, and creates a perturbed model. Then, it computes the gradient on this perturbed model, which becomes the update direction.

**Sources:** [sam_jax/training_utils/flax_training.py:527-551](), [sam_jax/training_utils/flax_training.py:466-583]()

### Loss Computation and Regularization

The `forward_and_loss()` function combines cross-entropy loss with L2 weight decay. The implementation applies weight decay to all parameters by default, with an optional flag `no_weight_decay_on_bn` to exclude batch normalization parameters.

```python
# Weight decay computation from forward_and_loss()
weight_penalty_params = jax.tree_leaves(model.params)
if FLAGS.no_weight_decay_on_bn:
    weight_l2 = sum([jnp.sum(x**2) for x in weight_penalty_params if x.ndim > 1])
else:
    weight_l2 = sum([jnp.sum(x ** 2) for x in weight_penalty_params])
```

**Sources:** [sam_jax/training_utils/flax_training.py:496-523](), [sam_jax/training_utils/flax_training.py:516-521]()

## Distributed Training and Synchronization

The framework supports multi-replica training with optional perturbation synchronization for SAM. The `local_replica_groups()` function creates topology-aware device groupings for efficient gradient synchronization.

### Gradient Synchronization Mechanisms

| Mechanism | Function | Usage |
|-----------|----------|-------|
| Standard Sync | `jax.lax.pmean(grad, 'batch')` | Always applied after gradient computation |
| SAM Perturbation Sync | Conditional `pmean` in `get_sam_gradient()` | Only when `FLAGS.sync_perturbations=True` |
| Group-wise Sync | `local_replica_groups()` | Topology-aware synchronization groups |

The synchronization strategy allows for different levels of communication overhead based on the `sync_perturbations` and `inner_group_size` flags.

**Sources:** [sam_jax/training_utils/flax_training.py:95-142](), [sam_jax/training_utils/flax_training.py:539-545]()

## Checkpoint and State Management

The checkpoint system handles both optimizer state and model state persistence. The implementation supports resumable training and provides mechanisms for saving additional checkpoints at specific epochs.

### Checkpoint Operations

```mermaid
graph LR
    A["save_checkpoint()"] --> B["jax.tree_map() - Sync replicas"]
    B --> C["Create train_state dict"]
    C --> D["checkpoints.save_checkpoint()"]
    
    E["restore_checkpoint()"] --> F["checkpoints.restore_checkpoint()"]
    F --> G["Extract optimizer, model_state, epoch"]
    
    H["Additional checkpoints"] --> I["FLAGS.additional_checkpoints_at_epochs"]
    I --> J["Save to separate directory"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
```

**Checkpoint Management: Save, Restore, and Additional Checkpoint Operations**

The checkpoint system automatically handles replica synchronization by averaging state across devices before saving. The `train_state` dictionary contains the optimizer (including model parameters), model state (batch norm moving averages), and current epoch information.

**Sources:** [sam_jax/training_utils/flax_training.py:170-195](), [sam_jax/training_utils/flax_training.py:145-167]()

## Evaluation and Metrics System

The evaluation infrastructure provides comprehensive metrics computation including error rates, loss values, and optional top-k accuracy. The system handles variable batch sizes and masking for proper metric aggregation.

### Metrics Computation Pipeline

| Metric Function | Purpose | Output |
|-----------------|---------|---------|
| `error_rate_metric()` | Top-1 classification error | Scalar error rate |
| `top_k_error_rate_metric()` | Top-k classification error | Scalar top-k error rate |
| `cross_entropy_loss()` | Loss computation with label smoothing | Scalar loss value |
| `eval_on_dataset()` | Dataset-wide evaluation | Aggregated metrics dict |

The `eval_step()` function computes per-batch metrics and uses `jax.lax.psum()` for cross-replica aggregation. The metrics are accumulated across batches and normalized by the total number of samples for accurate dataset-wide statistics.

**Sources:** [sam_jax/training_utils/flax_training.py:599-642](), [sam_jax/training_utils/flax_training.py:650-692](), [sam_jax/training_utils/flax_training.py:251-298]()

## Learning Rate Scheduling

The framework provides multiple learning rate scheduling strategies through dedicated functions that integrate with the training loop.

### Schedule Types and Implementation

| Schedule Type | Function | Characteristics |
|---------------|----------|----------------|
| Cosine Annealing | `get_cosine_schedule()` | Smooth decay to zero |
| Exponential Decay | `get_exponential_schedule()` | Exponential decay with 1.2% end ratio |
| Constant Rate | Lambda function | Fixed learning rate |

The scheduling system calculates steps per epoch based on dataset size and batch size, automatically adjusting for multi-host training scenarios using `jax.host_count()`.

**Sources:** [sam_jax/training_utils/flax_training.py:377-396](), [sam_jax/training_utils/flax_training.py:399-421](), [sam_jax/training_utils/flax_training.py:819-831]()

---

