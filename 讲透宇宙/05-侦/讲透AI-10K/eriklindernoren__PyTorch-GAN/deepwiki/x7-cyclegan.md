<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page CycleGAN · fetched 2026-11-19 -->

# CycleGAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [implementations/cyclegan/cyclegan.py](implementations/cyclegan/cyclegan.py)
- [implementations/cyclegan/datasets.py](implementations/cyclegan/datasets.py)

</details>



## Purpose and Scope

This document describes the CycleGAN implementation in the PyTorch-GAN repository. CycleGAN is an image-to-image translation technique that enables training image translators without paired examples. It can learn to translate between domains (e.g., horses to zebras, summer to winter) using unpaired training data. For other image-to-image translation techniques, see [Pix2Pix](#4.3.1) for paired translation or [MUNIT](#4.3.4) for multimodal translation.

## Architecture Overview

CycleGAN consists of four neural networks: two generators and two discriminators. The generators translate images between two domains (A→B and B→A), while the discriminators attempt to distinguish between real and generated images in each domain.

```mermaid
flowchart TD
    subgraph "Domain A"
        realA["Real Image A"]
        fakeA["Fake Image A (G_BA output)"]
        discA["Discriminator A (D_A)"]
        realA --> discA
        fakeA --> discA
    end
    
    subgraph "Domain B"
        realB["Real Image B"]
        fakeB["Fake Image B (G_AB output)"]
        discB["Discriminator B (D_B)"]
        realB --> discB
        fakeB --> discB
    end
    
    subgraph "Generators"
        genAB["Generator A→B (G_AB)"]
        genBA["Generator B→A (G_BA)"]
        realA --> genAB --> fakeB
        realB --> genBA --> fakeA
        fakeB --> genBA --> recA["Reconstructed A"]
        fakeA --> genAB --> recB["Reconstructed B"]
    end
    
    subgraph "Cycle Consistency"
        realA --> |"Compare"| recA
        realB --> |"Compare"| recB
    end
    
    subgraph "Identity Mapping"
        realA --> |"G_BA(A)"| idA["Identity A"]
        realB --> |"G_AB(B)"| idB["Identity B"]
    end
```

Sources: [implementations/cyclegan/cyclegan.py:58-62](implementations/cyclegan/cyclegan.py:58-62), [implementations/cyclegan/cyclegan.py:179-202]()

## Implementation Details

### Network Architecture

The CycleGAN implementation uses:

1. **Generators**: ResNet-based generators with configurable number of residual blocks
2. **Discriminators**: PatchGAN discriminators that classify local image patches as real or fake

```mermaid
flowchart TD
    subgraph "Generator Architecture (GeneratorResNet)"
        ginput["Input Image"] --> gconv1["Initial Conv Layer"]
        gconv1 --> gdownsample["Downsampling Blocks"]
        gdownsample --> gresblocks["Residual Blocks (9 by default)"]
        gresblocks --> gupsample["Upsampling Blocks"]
        gupsample --> goutput["Output Conv Layer"]
        goutput --> gtanh["Tanh Activation"]
    end
    
    subgraph "Discriminator Architecture (PatchGAN)"
        dinput["Input Image"] --> dconv["Conv Layers with\nIncreasing Filters"]
        dconv --> doutput["Output: NxN Patches\nReal/Fake Predictions"]
    end
```

Sources: [implementations/cyclegan/cyclegan.py:58-62]()

### Key Components

1. **Generators (G_AB, G_BA)**: Transform images from one domain to the other
   - G_AB: Transforms images from domain A to domain B
   - G_BA: Transforms images from domain B to domain A

2. **Discriminators (D_A, D_B)**: Distinguish between real and generated images
   - D_A: Distinguishes real domain A images from generated ones
   - D_B: Distinguishes real domain B images from generated ones

3. **Replay Buffer**: Stores previously generated samples to stabilize training
   - Helps reduce oscillations by feeding the discriminator a mix of current and past generated samples

Sources: [implementations/cyclegan/cyclegan.py:58-62](), [implementations/cyclegan/cyclegan.py:106-108]()

## Loss Functions

CycleGAN employs three types of losses:

### 1. Adversarial Loss

Ensures the generated images appear realistic to the discriminator.

```
loss_GAN_AB = criterion_GAN(D_B(fake_B), valid)
loss_GAN_BA = criterion_GAN(D_A(fake_A), valid)
loss_GAN = (loss_GAN_AB + loss_GAN_BA) / 2
```

### 2. Cycle Consistency Loss

Ensures the translated image can be transformed back to the original image:

```
recov_A = G_BA(fake_B)  # A → B → A
loss_cycle_A = criterion_cycle(recov_A, real_A)

recov_B = G_AB(fake_A)  # B → A → B
loss_cycle_B = criterion_cycle(recov_B, real_B)

loss_cycle = (loss_cycle_A + loss_cycle_B) / 2
```

### 3. Identity Loss (optional)

Preserves color composition when the input image already belongs to the target domain:

```
loss_id_A = criterion_identity(G_BA(real_A), real_A)  # A → A
loss_id_B = criterion_identity(G_AB(real_B), real_B)  # B → B
loss_identity = (loss_id_A + loss_id_B) / 2
```

### Total Generator Loss

```
loss_G = loss_GAN + lambda_cyc * loss_cycle + lambda_id * loss_identity
```

Sources: [implementations/cyclegan/cyclegan.py:49-52](), [implementations/cyclegan/cyclegan.py:179-202]()

## Training Process

The training procedure alternates between:
1. Updating the generators (G_AB and G_BA)
2. Updating the discriminator for domain A (D_A) 
3. Updating the discriminator for domain B (D_B)

```mermaid
flowchart TD
    start["Start Training"] --> loadData["Load Training Data"]
    loadData --> initModels["Initialize Models\nG_AB, G_BA, D_A, D_B"]
    initModels --> trainLoop["Training Loop"]
    
    subgraph "Training Loop (Each Batch)"
        getBatch["Get Batch of Images\nfrom Both Domains"] 
        getBatch --> trainG["Train Generators"]
        trainG --> trainDA["Train Discriminator A"]
        trainDA --> trainDB["Train Discriminator B"] 
        trainDB --> updateLR["Update Learning Rates"]
        updateLR --> sampleImages["Sample Generated Images"]
        sampleImages --> nextBatch["Next Batch"]
    end
    
    subgraph "Train Generators"
        calcIdentity["Calculate Identity Loss"]
        calcIdentity --> genFakes["Generate Fake Images\nfake_B = G_AB(real_A)\nfake_A = G_BA(real_B)"]
        genFakes --> calcGAN["Calculate GAN Loss"]
        calcGAN --> genCycle["Generate Cycle Reconstructions\nrecov_A = G_BA(fake_B)\nrecov_B = G_AB(fake_A)"]
        genCycle --> calcCycle["Calculate Cycle Loss"]
        calcCycle --> calcTotal["Calculate Total G Loss"]
        calcTotal --> updateG["Update Generator Parameters"]
    end
    
    subgraph "Train Discriminator A/B"
        realLoss["Calculate Real Loss"]
        realLoss --> fakeLoss["Calculate Fake Loss\n(Using Replay Buffer)"]
        fakeLoss --> totalDLoss["Calculate Total D Loss"]
        totalDLoss --> updateD["Update Discriminator Parameters"]
    end
```

Sources: [implementations/cyclegan/cyclegan.py:157-284]()

## Data Loading and Preprocessing

CycleGAN uses a custom `ImageDataset` class that can handle both aligned and unaligned image pairs, making it suitable for unpaired domain translation.

### Dataset Structure

The dataset is organized with the following directory structure:
```
data/[dataset_name]/
├── train/
│   ├── A/  # Domain A training images
│   └── B/  # Domain B training images
└── test/
    ├── A/  # Domain A test images
    └── B/  # Domain B test images
```

### Image Transformations

Images undergo several transformations during training:
- Resizing (12% larger than target size)
- Random cropping
- Random horizontal flipping
- Normalization to [-1, 1] range

Sources: [implementations/cyclegan/datasets.py:16-43](), [implementations/cyclegan/cyclegan.py:111-117]()

## Usage

### Command Line Arguments

The implementation supports various command-line arguments to customize training:

| Argument | Default | Description |
|----------|---------|-------------|
| `--dataset_name` | "monet2photo" | Name of the dataset |
| `--batch_size` | 1 | Size of the batches |
| `--lr` | 0.0002 | Adam learning rate |
| `--n_epochs` | 200 | Number of training epochs |
| `--img_height` | 256 | Height of the input image |
| `--img_width` | 256 | Width of the input image |
| `--n_residual_blocks` | 9 | Number of residual blocks in generator |
| `--lambda_cyc` | 10.0 | Cycle loss weight |
| `--lambda_id` | 5.0 | Identity loss weight |
| `--decay_epoch` | 100 | Epoch from which to start lr decay |

### Example Command

```bash
python cyclegan.py --dataset_name summer2winter --n_epochs 300 --lambda_cyc 15.0
```

### Checkpointing and Sampling

- Sample images are generated periodically and saved to the "images" directory
- Model checkpoints can be saved at specified intervals
- Training can be resumed from a checkpoint by specifying the `--epoch` argument

Sources: [implementations/cyclegan/cyclegan.py:24-41](), [implementations/cyclegan/cyclegan.py:45-47]()

---

