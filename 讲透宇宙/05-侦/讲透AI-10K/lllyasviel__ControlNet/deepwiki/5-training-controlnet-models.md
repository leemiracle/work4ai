<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/ControlNet · page 5 Training ControlNet Models · fetched 2026-11-19 -->

# Training ControlNet Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/train.md](docs/train.md)
- [github_page/ex1.jpg](github_page/ex1.jpg)
- [tutorial_dataset.py](tutorial_dataset.py)

</details>



This document provides a comprehensive guide on how to train your own ControlNet models. ControlNet enables conditional control of Stable Diffusion using various signals such as edges, poses, depth maps, and more. This page focuses specifically on the training process; for information about the core architecture, see [Architecture](#2), and for details about different types of control signals, see [Annotators](#3).

## Overview of the Training Process

The training process for ControlNet models follows these main steps:

1. **Design your control** - Decide what type of control signal you want to use
2. **Prepare a dataset** - Create or obtain a dataset with control signals, target images, and prompts
3. **Load the dataset** - Implement a PyTorch dataset class to load and process your data
4. **Initialize the model** - Add a ControlNet to a Stable Diffusion model
5. **Train the model** - Use PyTorch Lightning to train the model efficiently

```mermaid
flowchart TD
    A["1. Design Control Signal"] --> B["2. Prepare Dataset"]
    B --> C["3. Load Dataset"]
    C --> D["4. Initialize Model"]
    D --> E["5. Train Model"]
    E --> F["Save Checkpoints"]
    
    subgraph "Model Configuration"
        G["Base SD Model"]
        H["ControlNet Architecture"]
        I["Training Parameters"]
    end
    
    G --> D
    H --> D
    I --> E
```

Sources: [docs/train.md:9-21](), [docs/train.md:144-184]()

## Dataset Preparation

A typical ControlNet training dataset consists of three components:

1. **Control signal images** - Images that will be used as the control input (e.g., edge maps, pose skeletons)
2. **Target images** - The corresponding images you want the model to generate
3. **Prompts** - Text descriptions for the target images

The repository provides a sample dataset called "Fill50K" which is recommended as a starting point to understand the training process. This dataset contains circle outlines (control signals) and filled circles (target images) with corresponding prompts.

The dataset should be structured as follows:

```
training/your_dataset/prompt.json
training/your_dataset/source/    # Control signal images
training/your_dataset/target/    # Target images
```

The `prompt.json` file contains entries like:
```json
{"source": "source/00000.png", "target": "target/00000.png", "prompt": "description of the image"}
```

```mermaid
graph TD
    subgraph "Dataset Structure"
        A["prompt.json"] --> B["JSON Entry"]
        B --> C["source: path to control image"]
        B --> D["target: path to target image"]
        B --> E["prompt: text description"]
        
        F["source/ directory"] --> G["Control Signal Images"]
        H["target/ directory"] --> I["Target Images"]
    end
```

Sources: [docs/train.md:21-40](), [tutorial_dataset.py:1-39]()

## Dataset Loading

To use your dataset for training, you need to implement a PyTorch `Dataset` class. The following example from `tutorial_dataset.py` demonstrates how to load the Fill50K dataset:

```mermaid
classDiagram
    class MyDataset {
        +data: List
        +__init__()
        +__len__()
        +__getitem__(idx)
    }
    
    class DataItem {
        +source: String
        +target: String
        +prompt: String
    }
    
    class ProcessedItem {
        +jpg: numpy.ndarray[-1,1]
        +txt: String
        +hint: numpy.ndarray[0,1]
    }
    
    MyDataset --> DataItem: Loads from JSON
    DataItem --> ProcessedItem: Processes images
```

Key points in the dataset implementation:
- Control images ("hint") are normalized to [0, 1]
- Target images ("jpg") are normalized to [-1, 1]
- Each item returns a dictionary with keys: "jpg", "txt", and "hint"

Sources: [docs/train.md:41-116](), [tutorial_dataset.py:1-39]()

## Model Initialization

Before training, you need to initialize the model by attaching a ControlNet to a base Stable Diffusion model. The repository provides tools for this purpose:

1. Choose a base Stable Diffusion model (SD1.5 or SD2.1)
2. Use the provided tool to add ControlNet architecture to the base model:
   - For SD1.5: `python tool_add_control.py ./models/v1-5-pruned.ckpt ./models/control_sd15_ini.ckpt`
   - For SD2.1: `python tool_add_control_sd21.py ./models/v2-1_512-ema-pruned.ckpt ./models/control_sd21_ini.ckpt`

```mermaid
flowchart LR
    A["Base SD Model"] --> B["tool_add_control.py"]
    B --> C["SD Model with ControlNet"]
    
    subgraph "ControlNet Architecture"
        D["Zero Convolutions"] --> E["Trainable Copy"]
        E --> F["Locked Copy (SD Weights)"]
    end
    
    B --> D
```

Sources: [docs/train.md:117-143]()

## Training Configuration

ControlNet training uses PyTorch Lightning, which provides an efficient framework for training deep learning models. The key configuration options include:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `resume_path` | Path to the initialized model | - | Required |
| `batch_size` | Batch size for training | 4 | Adjust based on VRAM |
| `learning_rate` | Learning rate | 1e-5 | Lower (2e-6) if `sd_locked=False` |
| `sd_locked` | Whether to lock SD model weights | True | See below |
| `only_mid_control` | Whether to only condition middle blocks | False | See below |
| `logger_freq` | Frequency of logging images | 300 | In steps |

Two important training parameters deserve special attention:

1. **sd_locked** - Controls whether the Stable Diffusion model weights are locked during training:
   - `True` (default): Only the ControlNet is trained
   - `False`: Some layers in SD are also trained (use with caution, may degrade SD capabilities)

2. **only_mid_control** - Controls which parts of the U-Net are conditioned:
   - `False` (default): All blocks are conditioned
   - `True`: Only middle blocks are conditioned (faster training, less precise control)

```mermaid
graph TD
    subgraph "Training Configuration Options"
        A["sd_locked=True (Default)"] --> B["Only train ControlNet<br>Preserve SD capabilities"]
        C["sd_locked=False"] --> D["Train ControlNet + some SD layers<br>May improve style adaptation"]
        
        E["only_mid_control=False (Default)"] --> F["Condition all U-Net blocks<br>Better control precision"]
        G["only_mid_control=True"] --> H["Condition only middle blocks<br>Faster training"]
    end
```

Sources: [docs/train.md:157-172](), [docs/train.md:232-261]()

## Training Process

The actual training is executed using PyTorch Lightning's `Trainer` class. A basic training script follows this pattern:

```mermaid
flowchart TD
    A["Create Dataset"] --> B["Create DataLoader"]
    B --> C["Create Model"]
    C --> D["Configure Trainer"]
    D --> E["Start Training"]
    
    subgraph "Model Setup"
        F["Load YAML Config"]
        G["Load Initial Weights"]
        H["Set Learning Parameters"]
    end
    
    F --> C
    G --> C
    H --> C
```

For machines with limited VRAM, you can enable options like gradient accumulation:

```python
trainer = pl.Trainer(gpus=1, precision=32, callbacks=[logger], accumulate_grad_batches=4)
```

Sources: [docs/train.md:144-184](), [docs/train.md:188-201]()

## Training Dynamics and Optimization

### Sudden Converge Phenomenon

A notable characteristic of ControlNet training is the "sudden converge phenomenon." Around 3,000-7,000 steps, the model often suddenly becomes able to fit the training conditions. This creates an inflection point in the training process.

```mermaid
flowchart LR
    A["Start Training"] --> B["Early Training<br>(0-3k steps)"]
    B --> C["Sudden Converge<br>(3k-7k steps)"]
    C --> D["Refinement<br>(additional steps)"]
    
    style C fill:#f9f9f9,stroke:#333
```

### Gradient Accumulation Strategy

Because of this sudden converge phenomenon, it's often more effective to use gradient accumulation to increase the effective batch size for those critical early steps, rather than training for many more steps after convergence.

For example, if you have resources for 90,000 computation steps:
- Option 1: Train 3,000 steps, reach sudden convergence, then train 87,000 more steps
- Option 2: Use 30x gradient accumulation, train 3,000 steps (equivalent to 90,000 computation steps), reach better convergence

In practice, a balanced approach often works best, with higher effective batch sizes during early training (through gradient accumulation) followed by additional refinement steps after convergence.

Sources: [docs/train.md:262-277]()

## Practical Tips

1. **Start with Fill50K**: Begin with the provided toy dataset as a sanity check to understand the training process
2. **Memory Optimization**: If facing OOM issues, reduce batch size, enable gradient accumulation, or explore options like sliced attention
3. **Learning Rate**: Use a lower learning rate (~2e-6) if training with `sd_locked=False`
4. **Batch Size**: A logical batch size of 64-128 (using gradient accumulation) works well for many control tasks
5. **Training Duration**: Most models become usable after the sudden convergence (3k-7k steps), but additional training improves results

Sources: [docs/train.md:5-8](), [docs/train.md:191-201](), [docs/train.md:262-277]()

---

