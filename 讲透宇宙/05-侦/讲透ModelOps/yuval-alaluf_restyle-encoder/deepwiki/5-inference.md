<!-- source: DeepWiki mcp.deepwiki.com · repo yuval-alaluf/restyle-encoder · page 5 Inference · fetched 2026-11-28 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [predict.py](predict.py)
- [utils/inference_utils.py](utils/inference_utils.py)

</details>



This page documents the inference process for the ReStyle encoder system. It covers how to use pre-trained models to encode images into StyleGAN latent representations, with a focus on the iterative refinement mechanism that defines ReStyle. For training information, see [Training Pipeline](#4).

## Overview of Inference Process

The ReStyle inference process transforms an input image into a latent code that, when passed through a StyleGAN generator, produces a reconstructed image that closely resembles the input. What distinguishes ReStyle from other encoders is its iterative refinement approach, which progressively improves the latent code through multiple steps.

### Core Inference Flow

```mermaid
flowchart LR
    A["Input Image"] --> B["Preprocessing"]
    B --> C["Iterative Refinement Loop"]
    C --> D["Final Latent Code"]
    D --> E["StyleGAN Generator"]
    E --> F["Output Image"]
    
    subgraph "Iterative Refinement"
        G["Input + Average/Previous"] --> H["Encoder Forward Pass"]
        H --> I["Update Latent"]
        I --> J["Generate New Output"]
        J --> G
    end
    
    C -.-> G
```

Sources: [utils/inference_utils.py:16-50](), [predict.py:82-138]()

## Iterative Refinement Mechanism

The key innovation of ReStyle is its iterative refinement process. Instead of predicting the final latent code in a single pass, ReStyle uses a feedback loop where each iteration's output becomes part of the next iteration's input.

### Iterative Refinement Flow

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant Encoder as "ReStyle Encoder"
    participant Generator as "StyleGAN Generator"
    
    Note over Input,Generator: First Iteration
    Input->>Encoder: Input Image + Average Image
    Encoder->>Generator: Initial Latent Prediction
    Generator->>Encoder: Generated Output
    
    Note over Input,Generator: Subsequent Iterations
    Input->>Encoder: Input Image + Previous Output
    Encoder->>Generator: Refined Latent Prediction
    Generator->>Encoder: Improved Output
    
    Note over Input,Generator: Process repeats for n_iters_per_batch
```

Sources: [utils/inference_utils.py:16-50]()

### Technical Details of Refinement

The `run_on_batch` function is the core implementation of the iterative refinement process:

1. **First Iteration**: The input image is concatenated with an average image (representing the "average" face or object for the domain)
2. **Subsequent Iterations**: The input image is concatenated with the previous iteration's output
3. **For Each Iteration**:
   - Feed the concatenated input to the encoder
   - Get a new latent code prediction
   - Generate a new output image using StyleGAN
   - Store the intermediate results
   - Resize the output for the next iteration (if applicable)

Sources: [utils/inference_utils.py:16-50]()

## Running Inference

### Basic Inference

To run inference on images using a pre-trained ReStyle model:

```mermaid
flowchart TD
    A["Load Pre-trained Model"] --> B["Prepare Input Image"]
    B --> C["Create Average Image"]
    C --> D["Run Iterative Inference"]
    D --> E["Post-process Results"]
    
    subgraph "run_on_batch Function"
        F["Initialize Variables"] --> G["Loop Through Iterations"]
        G --> H["Concatenate Input with Previous Output"]
        H --> I["Forward Pass Through Encoder"]
        I --> J["Store Intermediate Results"]
        J --> G
    end
    
    D -.-> F
```

Sources: [predict.py:82-138](), [utils/inference_utils.py:16-50]()

### Command-Line Inference

The repository provides scripts for running inference on batches of images. The main script is `scripts/inference_iterative.py`, which can be used as follows:

1. **Basic Inference**: Saves each iteration's outputs in separate sub-directories
2. **Step-by-Step Inference**: Using `scripts/inference_iterative_save_coupled.py` to save all steps side-by-side for easy comparison

Sources: [README.md:229-280]()

## Advanced Inference Techniques

### Encoder Bootstrapping

ReStyle supports an encoder bootstrapping technique where two separately trained encoders are used in sequence to perform cross-domain translation, such as toonification.

```mermaid
flowchart LR
    A["Input Image"] --> B["FFHQ Encoder"]
    B --> C["Intermediate Latent Code"]
    C --> D["Toon Encoder"]
    D --> E["Final Latent Code"]
    E --> F["Toon Generator"]
    F --> G["Toonified Output"]
```

Sources: [predict.py:144-204](), [README.md:337-371]()

### Image Editing with Inference

ReStyle, particularly when combined with e4e (encoder for editing), supports semantic image editing by manipulating the inverted latent codes.

```mermaid
flowchart TD
    A["Input Image"] --> B["ReStyle Encoder"]
    B --> C["W+ Latent Code"]
    C --> D["Edit Latent Code"]
    D --> E["StyleGAN Generator"]
    E --> F["Edited Output"]
    
    C --> G["Age Edit"]
    C --> H["Pose Edit"]
    C --> I["Smile Edit"]
    
    G --> D
    H --> D
    I --> D
```

Sources: [README.md:308-335]()

## Technical Implementation

### Key Function: run_on_batch

The core function for inference is `run_on_batch` in [utils/inference_utils.py:16-50](). It takes the following parameters:

- `inputs`: Batch of input images
- `net`: The ReStyle encoder network (either pSp or e4e based)
- `opts`: Options containing configuration settings
- `avg_image`: The average image for the domain

The function returns:
- `results_batch`: Dictionary with intermediate outputs for each step
- `results_latent`: Dictionary with latent codes for each step

This function implements the iterative refinement loop:

1. For the first iteration, it concatenates inputs with the average image
2. For subsequent iterations, it concatenates inputs with the previous output
3. For each iteration, it runs a forward pass through the network and stores the results

Sources: [utils/inference_utils.py:16-50]()

### Input Processing and Transformations

Different domains require specific preprocessing:

| Domain | Resolution | Transformation |
|--------|------------|----------------|
| Faces  | 256x256    | Alignment using MTCNN/dlib |
| Cars   | 192x256    | No alignment needed |
| Church | 256x256    | No alignment needed |
| Horses | 256x256    | No alignment needed |

For face images, alignment is a crucial preprocessing step:

```mermaid
flowchart LR
    A["Original Image"] --> B["Face Detection"]
    B --> C["Landmark Detection"]
    C --> D["Affine Transformation"]
    D --> E["Aligned Face"]
```

Sources: [predict.py:206-215]()

### Output Formats

The inference process generates several outputs:

1. **Reconstructed Images**: The visual result of the StyleGAN-generated images
2. **Latent Codes**: The W+ space latent representations that can be used for editing
3. **Intermediate Results**: The progressive improvements across iterations

Sources: [utils/inference_utils.py:40-42](), [predict.py:232-247]()

## Common Usage Patterns

### Standard Inference

```
python scripts/inference_iterative.py \
--exp_dir=/path/to/experiment \
--checkpoint_path=experiment/checkpoints/best_model.pt \
--data_path=/path/to/test_data \
--test_batch_size=4 \
--test_workers=4 \
--n_iters_per_batch=5
```

### Step-by-Step Visual Inference

```
python scripts/inference_iterative_save_coupled.py \
--exp_dir=/path/to/experiment \
--checkpoint_path=experiment/checkpoints/best_model.pt \
--data_path=/path/to/test_data \
--test_batch_size=4 \
--test_workers=4 \
--n_iters_per_batch=5
```

### Encoder Bootstrapping (e.g., Toonification)

```
python scripts/encoder_bootstrapping_inference.py \
--exp_dir=/path/to/experiment \
--model_1_checkpoint_path=/path/to/restyle_psp_ffhq_encode.pt \
--model_2_checkpoint_path=/path/to/restyle_psp_toonify.pt \
--data_path=/path/to/test_data \
--test_batch_size=4 \
--test_workers=4 \
--n_iters_per_batch=1
```

Sources: [README.md:229-371]()

## Parameter Tuning

### Number of Iterations

The `n_iters_per_batch` parameter controls how many refinement steps are performed:

- **Face Domain**: 5 iterations typically provides good results
- **Toonification**: 1-2 iterations is usually sufficient
- **Other Domains**: 3-5 iterations is a good starting point

More iterations generally improve reconstruction quality but increase inference time.

Sources: [predict.py:55-66]()

## Integration with Downstream Tasks

The latent codes produced by ReStyle can be used for various downstream tasks:

1. **Image Manipulation**: Editing semantic attributes (age, pose, expression)
2. **Latent Space Interpolation**: Creating smooth animations between images
3. **Style Mixing**: Combining attributes from different images

Sources: [README.md:308-335]()

---

