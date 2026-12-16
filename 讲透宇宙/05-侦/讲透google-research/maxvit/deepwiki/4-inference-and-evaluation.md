<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxvit · page 4 Inference and Evaluation · fetched 2026-11-24 -->

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maxvit/models/eval_ckpt.py](maxvit/models/eval_ckpt.py)

</details>



This page provides an overview of the systems used for running inference and evaluating checkpoints in the MaxViT codebase. The evaluation framework is designed to handle multiple model scales and resolutions, supporting both standard evaluation on ImageNet and inference on individual example images.

The system is built around a driver-based architecture that manages the TensorFlow graph lifecycle, dataset loading, and model restoration from checkpoints.

## Evaluation Infrastructure

The evaluation process is centered on the `EvalCkptDriver` class and its specialization for MaxViT, the `MaxViTDriver`. These drivers abstract the complexities of session management, Exponential Moving Average (EMA) weight restoration, and resolution-dependent model configuration.

### Key Components

| Component | Description |
| :--- | :--- |
| **`EvalCkptDriver`** | Base class providing the template for dataset building, checkpoint restoration, and inference loops [maxvit/models/eval_ckpt.py:90-100](). |
| **`MaxViTDriver`** | Subclass that implements MaxViT-specific model building and preprocessing logic [maxvit/models/eval_ckpt.py:246-260](). |
| **`build_model`** | A factory function that constructs the `MaxViT` architecture and dynamically adjusts window and grid sizes based on the input resolution [maxvit/models/eval_ckpt.py:45-77](). |
| **EMA Restoration** | Logic to restore variables using `tf.train.ExponentialMovingAverage`, ensuring evaluation uses the smoothed weights often used in training [maxvit/models/eval_ckpt.py:125-132](). |

For a deep dive into these classes and the model construction logic, see **[EvalCkptDriver and MaxViTDriver](#4.1)**.

**Sources:**
- [maxvit/models/eval_ckpt.py:45-132]()
- [maxvit/models/eval_ckpt.py:246-260]()

## Image Preprocessing

Before images are fed into the model during inference or evaluation, they must pass through a standardized preprocessing pipeline. This pipeline ensures that input data matches the format expected by the model, including resizing, normalization, and optional bfloat16 casting for mixed-precision execution.

The pipeline differentiates between training and evaluation:
*   **Training:** Includes data augmentation like random cropping and horizontal flips [maxvit/models/utils.py:155-168]().
*   **Evaluation:** Typically uses a center crop to maintain consistency with standard benchmarks [maxvit/models/utils.py:171-182]().

For details on the specific transformations and the `preprocess_image` entry point, see **[Image Preprocessing Pipeline](#4.2)**.

**Sources:**
- [maxvit/models/utils.py:155-182]()

## System Data Flow

The following diagram illustrates how the driver classes interact with the model and the preprocessing utilities to perform inference.

### Inference Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Image Files & Labels"]
        Ckpt["Model Checkpoint"]
    end

    subgraph "Code Entity Space: Driver & Pipeline"
        Driver["EvalCkptDriver (eval_ckpt.py)"]
        Dataset["build_dataset()"]
        PreProc["preprocess_image (utils.py)"]
        Build["build_model()"]
        Restore["restore_model()"]
    end

    subgraph "Code Entity Space: Model"
        Model["MaxViT (maxvit.py)"]
        Weights["EMA Variables"]
    end

    Input --> Dataset
    Dataset --> PreProc
    PreProc --> Driver
    Ckpt --> Restore
    Restore --> Weights
    Weights --> Model
    Driver --> Build
    Build --> Model
    Model --> Output["Logits / Probs"]
```

**Sources:**
- [maxvit/models/eval_ckpt.py:90-210]()
- [maxvit/models/utils.py:185-215]()

## Precision and Resolution Handling

The evaluation system is designed to be flexible regarding hardware and input dimensions:

1.  **Mixed Precision:** The `set_precision_policy` function and `use_bfloat16` flags allow the model to run in `mixed_bfloat16` precision, which is critical for performance on TPUs [maxvit/models/eval_ckpt.py:29-43]().
2.  **Resolution Scaling:** The `build_model` function automatically adjusts `window_size` and `grid_size` for standard resolutions (224, 384, 512). For example, at 384x384 resolution, the window and grid sizes are increased to 12 [maxvit/models/eval_ckpt.py:54-57]().

### Model Resolution Mapping
| Input Size | Window Size | Grid Size | Scale Ratio |
| :--- | :--- | :--- | :--- |
| 224 | 7 | 7 | None |
| 384 | 12 | 12 | '384/224' |
| 512 | 16 | 16 | '512/224' |

**Sources:**
- [maxvit/models/eval_ckpt.py:29-62]()

---

