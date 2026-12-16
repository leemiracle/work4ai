<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · page 5 Training Techniques · fetched 2026-11-19 -->

# Training Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/mae.png](images/mae.png)
- [vit_pytorch/distill.py](vit_pytorch/distill.py)
- [vit_pytorch/mae.py](vit_pytorch/mae.py)
- [vit_pytorch/t2t.py](vit_pytorch/t2t.py)

</details>



This page describes the various training techniques available in the vit-pytorch library for effectively training Vision Transformer models. While traditional supervised learning with labeled data is always an option, this library implements several advanced training methodologies that can improve performance, reduce data requirements, or enable pre-training on unlabeled data.

For detailed information about specific model architectures, see [Core Architecture](#2) and [ViT Variants](#3).

## Overview of Training Approaches

```mermaid
flowchart TD
    subgraph "ViT Training Techniques"
        direction TB
        
        SL["Supervised Learning"] --> |"Requires labeled data"| CE["Cross-entropy loss<br/>with labeled data"]
        
        KD["Knowledge Distillation"] --> |"Teacher-student"| DW["DistillWrapper<br/>Transfer knowledge from<br/>larger to smaller models"]
        
        SSL["Self-Supervised Learning"] --> MAE["Masked Autoencoder<br/>Reconstruct masked patches"]
        SSL --> SimMIM["SimMIM<br/>Simple mask reconstruction"]
        SSL --> MPP["Masked Patch Prediction<br/>Predict masked tokens"]
        SSL --> DINO["DINO<br/>Self-distillation with no labels"]
        SSL --> ES["EsViT<br/>Emerging properties"]
        
        VR["Variable Resolution"] --> NaViT["NaViT<br/>Train with multiple<br/>image resolutions"]
    end
```

Sources: [README.md:30-42]()

The vit-pytorch library provides implementations for several modern training techniques that have shown significant improvements for Vision Transformers:

1. **Knowledge Distillation**: Transferring knowledge from a larger "teacher" model to a smaller "student" ViT
2. **Self-Supervised Learning**: Training on large amounts of unlabeled data using tasks like:
   - Masked patch reconstruction
   - Masked token prediction
   - Self-distillation approaches
3. **Variable Resolution Training**: Training with images at multiple resolutions to improve efficiency and performance

Let's examine each approach in detail.

## Knowledge Distillation

```mermaid
flowchart LR
    subgraph "Knowledge Distillation Architecture"
        direction LR
        
        IMG["Input Image"]
        
        subgraph "Teacher Model"
            TM["Pretrained<br/>CNN/ViT"]
        end
        
        subgraph "Student Model"
            SM["DistillableViT"]
            DT["Distillation Token"]
            SM --> DT
        end
        
        IMG --> TM
        IMG --> SM
        
        TM --> |"Teacher logits<br/>(frozen)"| DL["Distillation Loss"]
        DT --> |"Distillation logits"| DL
        SM --> |"Student logits"| CL["Classification Loss"]
        
        DL --> TL["Total Loss"]
        CL --> TL
        
        TL --> |"Backprop"| SM
    end
```

Sources: [vit_pytorch/distill.py:21-68](), [vit_pytorch/distill.py:105-159](), [README.md:233-287]()

Knowledge distillation enables training a smaller, more efficient ViT model (the student) by leveraging the knowledge of a pre-trained, typically larger model (the teacher). The implementation in vit-pytorch consists of:

1. **Distillable Model Variants**: 
   - `DistillableViT` - A version of the standard ViT that can accept distillation tokens
   - `DistillableT2TViT` - A distillable version of the Token-to-Token ViT
   - `DistillableEfficientViT` - A distillable version of the Efficient ViT

2. **Distillation Wrapper**: 
   - `DistillWrapper` class that manages the distillation process between teacher and student models
   - Accepts a temperature parameter that controls the softness of probability distribution
   - Blends classification loss and distillation loss with an alpha parameter

### Implementation Details

The distillation mechanism works by:

1. Adding a learnable distillation token to the student model (similar to the CLS token)
2. Passing the input image through both teacher and student models
3. Computing two losses:
   - Standard classification loss between student outputs and labels
   - Distillation loss between teacher outputs and the distillation token projection
4. Combining these losses with a weighting factor alpha

```mermaid
sequenceDiagram
    participant I as "Image"
    participant T as "Teacher Model"
    participant S as "DistillableViT"
    participant D as "DistillWrapper"
    
    I ->> T: Forward pass (frozen)
    I ->> S: Forward pass with distillation token
    T ->> D: Teacher logits
    S ->> D: Student logits & distillation token
    D ->> D: Compute classification loss
    D ->> D: Compute distillation loss
    D ->> D: Combine losses with alpha weighting
    D ->> S: Backpropagate gradients
```

Sources: [vit_pytorch/distill.py:105-159]()

### Example Usage

To use knowledge distillation with a ViT model:

1. Create a `DistillableViT` student model
2. Create or load a teacher model (e.g., ResNet or another ViT)
3. Wrap both in a `DistillWrapper`
4. Train with the combined loss

After training, you can convert the distilled model back to a standard ViT using the `to_vit()` method.

Sources: [README.md:233-287](), [vit_pytorch/distill.py:59-62]()

## Self-Supervised Learning

Self-supervised learning enables pre-training Vision Transformers on large amounts of unlabeled data by designing pretext tasks that create artificial supervision signals. The vit-pytorch library implements several approaches:

### Masked Autoencoder (MAE)

```mermaid
flowchart TD
    subgraph "Masked Autoencoder Architecture"
        direction TB
        
        IMG["Input Image"] --> PATCH["Patch Embedding"]
        PATCH --> MASK["Random Masking<br/>(~75% of patches)"]
        
        subgraph "Encoder (ViT)"
            ENC["Process only<br/>unmasked patches"]
        end
        
        subgraph "Decoder (Light Transformer)"
            DEC["Reconstruct<br/>masked patches"]
        end
        
        MASK --> |"Unmasked<br/>tokens"| ENC
        ENC --> |"Encoded<br/>features"| DEC
        MASK --> |"Mask<br/>tokens"| DEC
        
        DEC --> |"Predicted<br/>pixel values"| LOSS["MSE Loss"]
        MASK --> |"Original<br/>masked patches"| LOSS
    end
```

Sources: [vit_pytorch/mae.py:8-104](), [README.md:880-923]()

The Masked Autoencoder (MAE) is a self-supervised pretraining approach proposed by Kaiming He et al. The implementation in vit-pytorch:

1. Randomly masks a high portion (75% recommended) of image patches
2. Processes only the unmasked patches through the ViT encoder
3. Uses a smaller decoder to reconstruct the masked patches
4. Trains the encoder to learn useful representations by minimizing reconstruction error

Key components of the MAE implementation:
- Masking is done by randomly selecting indices to mask
- The encoder only processes unmasked tokens (saving computation)
- The decoder receives both encoded tokens and mask tokens with position embeddings
- Reconstruction loss is calculated only on the masked patches

### Simple Masked Image Modeling (SimMIM)

```mermaid
flowchart LR
    subgraph "Simple Masked Image Modeling"
        direction LR
        
        IMG["Input Image"] --> PATCH["Patch Embedding"]
        PATCH --> MASK["Random Masking<br/>(~50% of patches)"]
        
        MASK --> |"All tokens with<br/>masked positions"| ENC["ViT Encoder"]
        
        ENC --> |"Features at<br/>masked positions"| PROJ["Linear Projection"]
        
        PROJ --> |"Predicted<br/>pixel values"| LOSS["L1 Loss"]
        MASK --> |"Original<br/>masked patches"| LOSS
    end
```

Sources: [README.md:840-877]()

SimMIM (Simple Masked Image Modeling) is a simpler approach to masked image modeling where:

1. A portion of image patches are randomly masked (50% recommended)
2. All tokens (including masked ones) are processed by the ViT encoder
3. A simple linear projection maps encoder features to pixel values at masked positions
4. The model is trained to minimize the L1 loss between predicted and actual pixel values

### Masked Patch Prediction (MPP)

```mermaid
flowchart TD
    subgraph "Masked Patch Prediction"
        direction TB
        
        IMG["Input Image"] --> PATCH["Patch Embedding"]
        PATCH --> SEL["Select tokens for prediction<br/>(~15% of patches)"]
        
        SEL --> |"70% of selected<br/>tokens"| MASK["Replace with<br/>MASK token"]
        SEL --> |"30% of selected<br/>tokens"| RAND["Replace with<br/>random patch"]
        
        PATCH --> |"All tokens"| ENC["ViT Encoder"]
        MASK --> ENC
        RAND --> ENC
        
        ENC --> |"Features at<br/>masked positions"| PRED["Predict original<br/>patch embeddings"]
        
        PRED --> LOSS["Prediction Loss"]
        SEL --> |"Original<br/>embeddings"| LOSS
    end
```

Sources: [README.md:925-969]()

Masked Patch Prediction (MPP) is similar to the masked language modeling approach used in BERT:

1. A small percentage (~15%) of patches are selected for prediction
2. Selected patches are replaced with:
   - A special MASK token (50% of the time)
   - A random patch from elsewhere in the image (30% of the time)
   - Left unchanged (20% of the time)
3. The model is trained to predict the original patch embeddings for the selected positions

## Variable Resolution Training (NaViT)

```mermaid
flowchart TD
    subgraph "NaViT Variable Resolution Training"
        direction TB
        
        IMGS["Images of Different<br/>Resolutions"] --> PACK["Pack into<br/>batch elements"]
        
        PACK --> PATCH["Patch Embedding"]
        
        PATCH --> SEQ["Variable-length<br/>token sequences"]
        
        SEQ --> |"Masked self-attention<br/>with padding"| ATT["Attention Layers"]
        
        ATT --> |"Different outputs<br/>per image"| OUT["Model Outputs"]
    end
```

Sources: [README.md:144-231]()

NaViT (Native Vision Transformer) is an approach that allows training with images of multiple resolutions packed into a single batch:

1. Images with different resolutions generate different numbers of patches
2. These variable-length token sequences are processed with masked self-attention
3. The model learns to handle variations in image size and aspect ratio
4. This flexibility leads to both faster training and improved accuracy

Key components of NaViT include:
- Factorized 2D positional encodings
- Query-key normalization
- Token dropping for regularization
- Ability to process images with arbitrary dimensions

## Comparison of Self-Supervised Methods

| Method | Masking Ratio | Decoder | Loss Type | Distinctive Feature |
|--------|--------------|---------|-----------|---------------------|
| MAE    | 75%          | Light transformer | MSE on pixels | Only processes unmasked patches in encoder |
| SimMIM | 50%          | Linear layer | L1 on pixels | Extreme simplicity |
| MPP    | 15%          | None (direct prediction) | CE on patch embeddings | Uses BERT-like masking strategy |
| DINO   | None (no masking) | None | Self-distillation | Uses momentum teacher and student networks |

Sources: [README.md:840-1003]()

## Integration with Model Variants

The training techniques in this library are designed to work with various ViT model variants. For example:

1. The `DistillWrapper` can work with:
   - `DistillableViT` (standard Vision Transformer)
   - `DistillableT2TViT` (Token-to-Token Vision Transformer)
   - `DistillableEfficientViT` (Efficient Vision Transformer)

2. The `MAE` class accepts any encoder with the standard ViT interface

3. Self-supervised techniques generally train a standard ViT which can then be fine-tuned for specific downstream tasks

Sources: [vit_pytorch/distill.py:21-101](), [vit_pytorch/mae.py:8-40]()

## Training Process Workflow

```mermaid
flowchart LR
    subgraph "Training Process"
        direction LR
        
        START["Initialize Model<br/>& Training Technique"] --> BATCH["Load Batch"]
        
        BATCH --> FWD["Forward Pass<br/>(model-specific)"]
        
        FWD --> LOSS["Compute Loss<br/>(technique-specific)"]
        
        LOSS --> BACK["Backward Pass"]
        
        BACK --> OPT["Optimizer Step"]
        
        OPT --> |"Next<br/>batch"| BATCH
        
        OPT --> |"Training<br/>complete"| SAVE["Save Model"]
        
        SAVE --> FINE["Fine-tune or<br/>Deploy Model"]
    end
```

Sources: [README.md:840-1003]()

The general workflow for training a ViT model using any of these techniques follows a standard PyTorch training loop pattern, but with technique-specific forward passes and loss calculations. After pre-training with self-supervised techniques or knowledge distillation, the model can be fine-tuned on downstream tasks or used directly.

## Model Checkpointing and Conversion

After training with specialized techniques, models can be converted or checkpointed:

1. **Distillation**: `DistillableViT` can be converted to a standard `ViT` using the `to_vit()` method
2. **Self-Supervised**: After pre-training with MAE, SimMIM, or MPP, the encoder can be saved and used for downstream tasks

Sources: [vit_pytorch/distill.py:59-62](), [README.md:875-877](), [README.md:921-922]()

---

