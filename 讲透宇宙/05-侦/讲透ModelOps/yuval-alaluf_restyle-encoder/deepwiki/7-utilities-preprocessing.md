<!-- source: DeepWiki mcp.deepwiki.com · repo yuval-alaluf/restyle-encoder · page 7 Utilities & Preprocessing · fetched 2026-11-28 -->

# Utilities & Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/calc_id_loss_parallel.py](scripts/calc_id_loss_parallel.py)
- [scripts/calc_losses_on_images.py](scripts/calc_losses_on_images.py)
- [utils/inference_utils.py](utils/inference_utils.py)
- [utils/model_utils.py](utils/model_utils.py)

</details>



This page documents the utility functions and preprocessing steps used throughout the ReStyle framework. These components provide critical support for model inference, data preparation, and evaluation. For detailed information about face alignment techniques, see [Face Alignment](#7.1). For evaluation metrics implementation details, see [Evaluation Metrics](#7.2).

## Overview

The ReStyle framework includes several utility modules that handle common operations required for both training and inference. These utilities can be categorized into:

1. Inference utilities - Functions that support the iterative refinement process
2. Model utilities - Constants and mappings to identify model types and manage layers
3. Preprocessing utilities - Functions for image preparation and transformation

```mermaid
flowchart TD
    subgraph "Utilities & Preprocessing"
        A["Inference Utilities"] --> A1["get_average_image()"]
        A --> A2["run_on_batch()"]
        
        B["Model Utilities"] --> B1["ENCODER_TYPES Mapping"]
        B --> B2["RESNET_MAPPING"]
        
        C["Preprocessing"] --> C1["Image Transforms"]
        C --> C2["Face Alignment"]
        
        D["Evaluation Utilities"] --> D1["LPIPS Loss Calculation"]
        D --> D2["Identity Score Calculation"]
        D --> D3["L2 Loss Calculation"]
    end
```

Sources: [utils/inference_utils.py](), [utils/model_utils.py](), [scripts/calc_losses_on_images.py](), [scripts/calc_id_loss_parallel.py]()

## Inference Utilities

The inference utilities in ReStyle implement the core iterative refinement process that distinguishes the framework from single-pass encoders.

### Average Image Generation

The `get_average_image` function retrieves the average image from a pre-trained generator using the model's latent average. This average image serves as the initial input for the iterative refinement process.

```mermaid
flowchart LR
    A["get_average_image()"] --> B["Input: net, opts"]
    B --> C["Generate image from latent_avg"]
    C --> D["Crop if cars dataset"]
    D --> E["Return avg_image"]
```

Sources: [utils/inference_utils.py:4-13]()

The function handles dataset-specific cropping for the cars dataset, where it crops the image to dimensions [32:224, :] to focus on the relevant parts of the image.

### Iterative Refinement Process

The `run_on_batch` function implements the iterative refinement process central to ReStyle's approach. This function:

1. Takes input images and a trained model
2. Initializes with the average image in the first iteration
3. Concatenates the original input with previous output for subsequent iterations
4. Collects results and latents for each iteration

```mermaid
flowchart TD
    A["run_on_batch()"] --> B["Inputs: inputs, net, opts, avg_image"]
    B --> C{"First iteration?"}
    C -->|"Yes"| D["Concatenate inputs with avg_image"]
    C -->|"No"| E["Concatenate inputs with previous output (y_hat)"]
    D --> F["Forward pass through network"]
    E --> F
    F --> G["Handle dataset-specific cropping"]
    G --> H["Store results in results_batch and results_latent"]
    H --> I["Resize output for next iteration"]
    I --> J{"More iterations?"}
    J -->|"Yes"| C
    J -->|"No"| K["Return results_batch, results_latent"]
```

Sources: [utils/inference_utils.py:16-50]()

Key implementation details:
- The function iterates for `opts.n_iters_per_batch` iterations
- For the first iteration, it concatenates input images with the average image
- For subsequent iterations, it concatenates input images with the previous output
- Dataset-specific handling for the cars dataset includes custom cropping
- Outputs are resized using either AdaptiveAvgPool2d (for cars) or face_pool (for faces) before the next iteration

## Model Utilities

The model utilities module provides constants and mappings that help identify model types and manage layer representations across the framework.

### Encoder Type Identification

The `ENCODER_TYPES` dictionary maps encoder architecture names to their respective framework types (pSp or e4e). This mapping is primarily used during inference to determine the appropriate encoder approach.

| Framework | Encoder Architecture Types |
|-----------|----------------------------|
| pSp | GradualStyleEncoder, ResNetGradualStyleEncoder, BackboneEncoder, ResNetBackboneEncoder |
| e4e | ProgressiveBackboneEncoder, ResNetProgressiveBackboneEncoder |

Sources: [utils/model_utils.py:1-5]()

### ResNet Layer Mapping

The `RESNET_MAPPING` dictionary provides a mapping between standard ResNet layer names and the custom body module names used in the encoder implementation. This mapping facilitates loading pre-trained weights from standard ResNet models into the custom encoder architecture.

```
Standard ResNet → ReStyle Encoder
'layer1.0' → 'body.0'
'layer2.0' → 'body.3'
'layer3.0' → 'body.7'
'layer4.0' → 'body.13'
```

Sources: [utils/model_utils.py:7-24]()

## Preprocessing Pipeline

The preprocessing pipeline handles image preparation for both training and inference. This includes transformations, alignment, and dataset-specific adjustments.

```mermaid
flowchart LR
    A["Input Image"] --> B["Face Alignment (MTCNN)"]
    B --> C["Resize (256x256)"]
    C --> D["ToTensor()"]
    D --> E["Normalize ([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])"]
    E --> F["Processed Image"]
    
    subgraph "Dataset-Specific Processing"
        G["Cars Dataset"] --> H["Crop to specific dimensions"]
        I["Faces Dataset"] --> J["Apply face_pool"]
    end
```

Sources: [scripts/calc_losses_on_images.py:43-45](), [scripts/calc_id_loss_parallel.py:34-37](), [utils/inference_utils.py:45-48]()

Common preprocessing steps include:
1. Face alignment (for face datasets) using MTCNN
2. Resizing images to a standard size (typically 256×256)
3. Converting to tensors and normalizing with mean [0.5, 0.5, 0.5] and std [0.5, 0.5, 0.5]
4. Dataset-specific transformations:
   - For cars: Custom cropping to dimensions [32:224, :] or [64:448, :]
   - For faces: Applying face_pool (a pooling operation specific to face images)

## Evaluation Utilities

ReStyle includes several utilities for evaluating model performance. These utilities calculate various metrics between generated images and ground truth images.

### Loss Calculation Utilities

The framework provides scripts for calculating perceptual losses (LPIPS) and pixel-wise losses (L2) between output images and ground truth images.

```mermaid
flowchart TD
    A["Evaluation Script"] --> B["Load Dataset (GTResDataset)"]
    B --> C["Choose Loss Function"]
    C -->|"LPIPS"| D["LPIPS Loss (alex network)"]
    C -->|"L2"| E["MSE Loss"]
    D --> F["Calculate Loss for Each Image"]
    E --> F
    F --> G["Compute Statistics (mean, std)"]
    G --> H["Save Results"]
```

Sources: [scripts/calc_losses_on_images.py]()

### Identity Score Calculation

For face-related tasks, the framework includes utilities to calculate identity preservation scores using a pre-trained facial recognition model (IR_101) and face alignment with MTCNN.

```mermaid
flowchart TD
    A["Identity Evaluation"] --> B["Load Models"]
    B --> B1["IR_101 (FaceNet)"]
    B --> B2["MTCNN"]
    B --> C["Process Images in Parallel"]
    C --> D["For Each Image Pair:"]
    D --> E["Align faces with MTCNN"]
    E --> F["Extract identity embeddings"]
    F --> G["Calculate cosine similarity"]
    G --> H["Aggregate Scores"]
    H --> I["Compute Statistics"]
    I --> J["Save Results"]
```

Sources: [scripts/calc_id_loss_parallel.py]()

Key implementation details:
- Uses multiprocessing for efficient evaluation across multiple image pairs
- Leverages MTCNN for consistent face alignment
- Calculates identity scores using the dot product of facial embeddings
- Outputs both individual scores and summary statistics (mean and standard deviation)

## Data Structures and Formats

The utility functions in ReStyle operate on several common data structures:

| Data Structure | Description | Used In |
|----------------|-------------|---------|
| Latent Codes | Tensor representing W or W+ latent space vectors | `run_on_batch`, `get_average_image` |
| Image Tensors | NCHW-format tensors with normalized pixel values [-1,1] | All preprocessing and inference utilities |
| Batch Results | Dictionary mapping image indices to lists of outputs | `run_on_batch` |
| Score Dictionaries | Dictionary mapping image filenames to metric scores | Evaluation utilities |

Sources: [utils/inference_utils.py](), [scripts/calc_losses_on_images.py](), [scripts/calc_id_loss_parallel.py]()

## Integration with Main Pipeline

The utilities and preprocessing components integrate with the main ReStyle pipeline during both training and inference:

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        A["Input Image"] --> B["Preprocessing"]
        B --> C["get_average_image()"]
        C --> D["run_on_batch()"]
        D --> E["Iterative Refinement"]
        E --> F["Final Output"]
    end
    
    subgraph "Evaluation Pipeline"
        G["Output Images"] --> H["Ground Truth Images"]
        G --> I["Evaluation Utilities"]
        H --> I
        I --> J["LPIPS/L2 Calculation"]
        I --> K["Identity Score Calculation"]
        J --> L["Performance Metrics"]
        K --> L
    end
```

Sources: [utils/inference_utils.py](), [scripts/calc_losses_on_images.py](), [scripts/calc_id_loss_parallel.py]()

During inference, the utilities handle:
1. Initial preprocessing of input images
2. Generating the average image as a starting point
3. Managing the iterative refinement process
4. Post-processing outputs for visualization or further processing

During evaluation, the utilities:
1. Load generated outputs and ground truth images
2. Calculate various metrics to assess model performance
3. Aggregate and save statistics for analysis

---

