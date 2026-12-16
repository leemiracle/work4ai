<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · extra page Training Loop · fetched 2026-11-24 -->

# Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/train_utils.py](internal/train_utils.py)
- [train.py](train.py)

</details>



The Training Loop is the core system responsible for optimizing the NeRF model parameters in MultiNeRF. This page explains how the training process is implemented, including the training step function, loss computation, gradient handling, and parallel execution across devices. For information about the specific loss functions used, see [Loss Functions](#3.3.2).

## Overview

The training loop in MultiNeRF iteratively updates the model parameters to minimize the discrepancy between rendered and ground truth images. It processes batches of rays, computes losses, calculates gradients, and applies these gradients to update model parameters.

```mermaid
flowchart TD
    A["train.py:main"] --> B["Load Dataset & Setup Model"]
    B --> C["Initialize Training State"]
    C --> D["Training Loop"]
    D --> E["Get Batch of Rays"]
    E --> F["Compute Learning Rate & Training Progress"]
    F --> G["Execute Training Step (train_pstep)"]
    G --> H["Log Statistics & Visualizations"]
    H --> I["Save Checkpoint?"]
    I -- "Yes" --> J["Save Model Checkpoint"]
    I -- "No" --> K["Evaluate on Test Set?"]
    J --> K
    K -- "Yes" --> L["Render Test Image & Compute Metrics"]
    K -- "No" --> D
    L --> D
```

Sources: [train.py:44-288](), [internal/train_utils.py:221-246]()

## Training Step Function

The training step function (`train_step`) is the workhorse of the training process. It's created by `create_train_step` in `train_utils.py` and performs a single optimization step.

```mermaid
flowchart TD
    A["train_step"] --> B["Split RNG (Random Number Generator)"]
    B --> C["Define Loss Function"]
    C --> D["Compute Loss & Gradients"]
    D --> E["Parallel Mean (pmean) of Gradients"]
    E --> F["Track Gradient Statistics"]
    F --> G["Clip Gradients"]
    G --> H["Replace NaN Values"]
    H --> I["Apply Gradients to Update Parameters"]
    I --> J["Track Optimization Statistics"]
    J --> K["Return New State, Stats, RNG"]
```

Sources: [internal/train_utils.py:239-339]()

The training step function takes several inputs:
- `rng`: Random number generator
- `state`: Current training state (contains model parameters and optimizer state)
- `batch`: Mini-batch of training data
- `cameras`: Camera information
- `train_frac`: Training progress (between 0 and 1)
- `loss_threshold`: Threshold for outlier rejection (for RobustNeRF)

And returns:
- Updated training state
- Training statistics
- Updated random number generator

Sources: [internal/train_utils.py:239-246]()

## Loss Function

The loss function is defined within the training step and computes various loss terms based on the discrepancy between rendered and ground truth data.

```mermaid
flowchart TD
    A["loss_fn"] --> B["Prepare Rays"]
    B --> C["Apply Model to Rays"]
    C --> D["Compute Data Loss"]
    
    C --> E["Compute Additional Losses"]
    E --> E1["Interlevel Loss"]
    E --> E2["Distortion Loss"]
    E --> E3["Orientation Loss"]
    E --> E4["Predicted Normal Loss"]
    E --> E5["Weight Decay"]
    
    D --> F["Sum All Losses"]
    E1 --> F
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    
    F --> G["Return Total Loss & Statistics"]
```

Sources: [internal/train_utils.py:265-314]()

The key components of the loss function are:

1. **Data Loss**: Measures the discrepancy between rendered and ground truth RGB values using different metrics (MSE, Charbonnier, RawNeRF, or RobustNeRF)
2. **Interlevel Loss**: Encourages consistency between coarse and fine sampling levels
3. **Distortion Loss**: Penalizes highly varying sampling distributions to avoid artifacts
4. **Orientation Loss**: Encourages normal vectors to face toward the camera
5. **Predicted Normal Loss**: Ensures predicted normals align with gradients of the density field
6. **Weight Decay**: Regularizes model parameters to prevent overfitting

Sources: [internal/train_utils.py:72-136](), [internal/train_utils.py:139-197]()

## Gradient Handling

After computing the loss and gradients, the training step processes the gradients in several ways:

1. **Gradient Averaging**: Gradients are averaged across devices using `jax.lax.pmean`
2. **Gradient Statistics**: Statistics like norms and maximum values are computed
3. **Gradient Clipping**: Gradients are clipped based on value and norm to prevent training instability
4. **NaN Handling**: NaN values in gradients are replaced with zeros

```mermaid
flowchart LR
    A["Raw Gradients"] --> B["Average Across Devices"]
    B --> C["Compute Statistics"]
    C --> D["Clip by Value"]
    D --> E["Clip by Norm"]
    E --> F["Replace NaNs with Zeros"]
    F --> G["Apply to Parameters"]
```

Sources: [internal/train_utils.py:200-217](), [internal/train_utils.py:323-328]()

## Parallel Training

MultiNeRF leverages JAX's parallelization capabilities to efficiently distribute training across multiple devices:

```mermaid
flowchart TD
    A["create_train_step"] --> B["Define train_step Function"]
    B --> C["jax.pmap(train_step)"]
    C --> D["Parallelized Training Step"]
    
    E["train.py:main"] --> F["Replicate Initial State"]
    F --> G["Prefetch Data to Devices"]
    G --> H["Split RNG for Each Device"]
    H --> I["Execute Parallelized Train Step"]
```

Sources: [internal/train_utils.py:341-346](), [train.py:87-120]()

The `train_pstep` function is created by applying `jax.pmap` to the `train_step` function, which maps the computation across multiple devices. The input state, batch data, and random number generators are distributed across devices, and the results are gathered and aggregated.

## Logging and Checkpointing

The main training loop in `train.py` handles logging statistics and saving checkpoints:

1. **Statistics Tracking**: Training metrics are collected and periodically summarized
2. **TensorBoard Logging**: Statistics, histograms, and visualizations are logged to TensorBoard
3. **Progress Reporting**: Training progress is printed to the console
4. **Checkpointing**: Model state is periodically saved to disk
5. **Test Rendering**: The model is periodically evaluated on test images

Sources: [train.py:134-283]()

## Training Loop Entry Point

The entire training process starts from the `main` function in `train.py`. Here's how the training loop is initialized and executed:

```mermaid
flowchart TD
    A["train.py:main"] --> B["Load Configuration"]
    B --> C["Load Datasets"]
    C --> D["Setup Model Components"]
    D --> E["Restore Checkpoint (if available)"]
    E --> F["Replicate State Across Devices"]
    F --> G["Prefetch Dataset"]
    G --> H["Enter Training Loop"]
```

Sources: [train.py:44-110]()

## Key Functions and Their Relationships

| Function | Purpose | Location |
|----------|---------|----------|
| `setup_model` | Creates model, optimizer, and training functions | [internal/train_utils.py:399-419]() |
| `create_train_step` | Creates the parallelized training step function | [internal/train_utils.py:221-346]() |
| `create_optimizer` | Sets up the Adam optimizer with learning rate schedule | [internal/train_utils.py:349-374]() |
| `train_step` | Executes a single optimization step | [internal/train_utils.py:239-339]() |
| `compute_data_loss` | Computes loss between rendered and ground truth images | [internal/train_utils.py:72-136]() |
| `clip_gradients` | Clips gradients to prevent training instability | [internal/train_utils.py:200-217]() |

Sources: [internal/train_utils.py:15-419]()

## Training State Management

MultiNeRF uses Flax's `TrainState` to manage the model parameters and optimizer state. The training state is updated at each step and periodically saved to disk as checkpoints.

```mermaid
flowchart LR
    A["TrainState"] --> B["params (Model Parameters)"]
    A --> C["tx (Optimizer)"]
    A --> D["step (Current Step)"]
    A --> E["apply_gradients() Method"]
    
    F["Gradients"] --> E
    E --> G["Updated TrainState"]
```

Sources: [internal/train_utils.py:330-338](), [train.py:84-86](), [train.py:219-223]()

## Summary

The training loop in MultiNeRF is a sophisticated system that handles:

1. Efficient batch processing of rays
2. Computation of various loss terms
3. Gradient calculation, clipping, and application
4. Parallelization across multiple devices
5. Logging and visualization of training progress
6. Periodic model evaluation and checkpointing

This well-structured approach allows MultiNeRF to efficiently train high-quality neural radiance fields for novel view synthesis.

---

