<!-- source: DeepWiki mcp.deepwiki.com · repo junyanz/pytorch-CycleGAN-and-pix2pix · page 6 Training · fetched 2026-11-19 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



This page documents the training process for models in the pytorch-CycleGAN-and-pix2pix framework. We'll cover how to train both CycleGAN (for unpaired image translation) and pix2pix (for paired image translation) models, explain the training script, configuration options, and monitoring capabilities.

For testing and inference information, see [Testing](#6).

## Training Workflow Overview

The training process follows a standardized workflow implemented in the main training script, which handles various models and datasets through a unified interface.

```mermaid
flowchart TD
    A["train.py"] --> B["Parse Options\n(TrainOptions)"]
    B --> C["Create Dataset\n(create_dataset)"]
    C --> D["Create Model\n(create_model)"]
    D --> E["Setup Model\n(model.setup)"]
    E --> F["Create Visualizer\n(Visualizer)"]
    F --> G["Training Loop"]
    
    subgraph "Training Loop"
        H["Update Learning Rate\n(model.update_learning_rate)"] --> I["Load Batch\n(data from dataset)"]
        I --> J["Set Input\n(model.set_input)"] 
        J --> K["Optimize Parameters\n(model.optimize_parameters)"]
        K --> L["Visualize Results\n(if display_freq iterations)"]
        L --> M["Print Losses\n(if print_freq iterations)"]
        M --> N["Save Latest Model\n(if save_latest_freq iterations)"]
        N --> O["Save Epoch Model\n(if save_epoch_freq epochs)"]
        O --> H
    end
```

Sources: [train.py:27-77]()

## Training Script

The main training script (`train.py`) orchestrates the entire training process. It performs the following steps:

1. Parse command-line options using `TrainOptions`
2. Create a dataset based on the specified dataset mode
3. Create a model based on the specified model type
4. Set up the model (load networks, create schedulers)
5. Create a visualizer for displaying/saving results
6. Execute the training loop:
   - For each epoch:
     - Update learning rates
     - For each batch:
       - Process input data
       - Optimize model parameters
       - Visualize results periodically
       - Print losses periodically
       - Save model checkpoints periodically

Sources: [train.py:1-77]()

## Command-Line Usage

The training script can be invoked directly from the command line with various arguments:

```
# Train a CycleGAN model
python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan

# Train a pix2pix model
python train.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA
```

Sources: [train.py:11-15]()

## Training Options

The framework provides a comprehensive set of training options through `TrainOptions`, which inherits from `BaseOptions`. These options control various aspects of the training process including visualization, checkpointing, and optimization parameters.

### Key Training Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| n_epochs | int | 100 | Number of epochs with initial learning rate |
| n_epochs_decay | int | 100 | Number of epochs to linearly decay learning rate to zero |
| lr | float | 0.0002 | Initial learning rate for Adam optimizer |
| beta1 | float | 0.5 | Momentum term of Adam optimizer |
| gan_mode | str | 'lsgan' | GAN objective type (vanilla, lsgan, wgangp) |
| pool_size | int | 50 | Size of image buffer for previously generated images |
| lr_policy | str | 'linear' | Learning rate policy (linear, step, plateau, cosine) |
| batch_size | int | - | Number of images per batch (defined in BaseOptions) |
| continue_train | bool | False | Continue training from latest checkpoint |
| epoch_count | int | 1 | Starting epoch count |

### Visualization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| display_freq | int | 400 | Frequency of showing training results on screen |
| display_id | int | 1 | Window ID of the Visdom web display |
| display_server | str | "http://localhost" | Visdom server address |
| display_port | int | 8097 | Visdom server port |
| update_html_freq | int | 1000 | Frequency of saving training results to HTML |
| print_freq | int | 100 | Frequency of showing training results on console |
| no_html | bool | False | Disable saving intermediate results to HTML |

### Checkpointing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| save_latest_freq | int | 5000 | Frequency of saving the latest model (iterations) |
| save_epoch_freq | int | 5 | Frequency of saving checkpoints at the end of epochs |
| save_by_iter | bool | False | Whether to save model by iteration instead of epoch |

Sources: [options/train_options.py:1-40]()

## Training Loop Details

The training loop is the core of the training process, handling batches of data, model optimization, visualization, and checkpointing.

```mermaid
flowchart LR
    subgraph "Training Loop Components"
        A["Outer Loop\n(Epochs)"] --> B["Inner Loop\n(Batches)"]
        
        B --> C["Data Loading"]
        C --> D["Model Optimization"]
        D --> E["Visualization"]
        E --> F["Loss Tracking"]
        F --> G["Checkpointing"]
    end
    
    subgraph "Model Optimization Flow"
        H["model.set_input()"] --> I["model.optimize_parameters()"]
        I --> J["Forward Pass"]
        J --> K["Loss Calculation"]
        K --> L["Backward Pass"]
        L --> M["Parameter Update"]
    end
```

### Key Loop Components:

1. **Epoch Management**:
   - Tracks current epoch and iterations
   - Updates learning rate at the beginning of each epoch
   - Times duration of each epoch

2. **Batch Processing**:
   - Loads batches from the dataset
   - Calls `model.set_input(data)` to preprocess the batch
   - Calls `model.optimize_parameters()` to update model weights

3. **Visualization**:
   - Displays current results every `display_freq` iterations
   - Uses the `Visualizer` class to show results in Visdom or HTML

4. **Loss Reporting**:
   - Prints current losses every `print_freq` iterations
   - Plots loss curves if Visdom is enabled

5. **Checkpointing**:
   - Saves latest model every `save_latest_freq` iterations
   - Saves epoch checkpoints every `save_epoch_freq` epochs

Sources: [train.py:38-77]()

## Monitoring Training Progress

The framework provides several ways to monitor training progress:

1. **Console Output**: Regular updates on losses and timing are printed to the console during training.

2. **Visdom Visualization**: A web-based visualization interface that shows:
   - Generated images during training
   - Loss curves over time
   
   To use Visdom:
   - Start the Visdom server: `python -m visdom.server`
   - Access the interface at `http://localhost:8097` in your browser

3. **HTML Results**: Training samples and results are saved to an HTML page for easy viewing.
   - Located at `[checkpoints_dir]/[name]/web/`
   - Updated every `update_html_freq` iterations

Sources: [train.py:54-64]()

## Model Saving and Resuming

The framework provides robust model saving and resuming capabilities:

### Automatic Checkpointing

Models are automatically saved at two intervals:
1. Every `save_latest_freq` iterations (saved as `latest`)
2. Every `save_epoch_freq` epochs (saved with epoch number)

### Resuming Training

To resume training from a checkpoint:
- Use the `--continue_train` flag
- The system will automatically load the latest checkpoint
- Use `--epoch_count` to specify the starting epoch count

Example:
```
python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan --continue_train
```

Sources: [train.py:66-75](), [options/train_options.py:22-27]()

## Training Different Models

The framework supports training different models by specifying the `--model` option. The two main models are:

```mermaid
flowchart TD
    subgraph "Training Different Models"
        A["train.py"] --> B{{"--model"}}
        B -->|"cycle_gan"| C["CycleGAN Model"]
        B -->|"pix2pix"| D["Pix2Pix Model"]
        
        C --> E["Unpaired Image Translation"]
        C --> F["Dual Generators & Discriminators"]
        C --> G["Cycle Consistency Loss"]
        
        D --> H["Paired Image Translation"]
        D --> I["Single Generator & Discriminator"]
        D --> J["Conditional GAN Loss + L1 Loss"]
    end
```

### CycleGAN Training

CycleGAN is designed for unpaired image-to-image translation with these key characteristics:
- Two generators: G_A (A→B) and G_B (B→A)
- Two discriminators: D_A and D_B
- Cycle consistency loss to enforce bijective mapping
- Identity loss (optional) for color preservation

Example:
```
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra_cyclegan --model cycle_gan
```

### Pix2Pix Training

Pix2Pix is designed for paired image-to-image translation:
- One generator: G
- One discriminator: D
- Conditional GAN loss
- L1 loss for output-target similarity

Example:
```
python train.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA
```

Sources: [train.py:11-15]()

## Best Practices for Training

### Hyperparameter Selection

- Learning rate (`--lr`): 0.0002 works well for most cases
- Batch size (`--batch_size`): Limited by GPU memory, typically 1-8
- Number of epochs: Start with 100 + 100 decay epochs
- GAN mode (`--gan_mode`): 'lsgan' is stable for most applications

### GPU Usage

- The framework automatically uses GPU if available
- Use `--gpu_ids` to specify which GPUs to use (e.g., `--gpu_ids 0,1`)
- For multi-GPU training, larger batch sizes are more efficient

### Memory Optimization

- If running out of memory, try:
  - Reducing `--batch_size`
  - Using a smaller network (`--netG resnet_6blocks` instead of `resnet_9blocks`)
  - Reducing image size (`--load_size` and `--crop_size`)

### Data Preparation

- Ensure training data is properly prepared (see [Dataset Preparation](#4.4))
- For CycleGAN: Use `--dataset_mode unaligned`
- For Pix2Pix: Use `--dataset_mode aligned`

Sources: [train.py:1-20](), [options/train_options.py:29-37]()

## Learning Rate Scheduling

The framework supports multiple learning rate scheduling policies:

```mermaid
flowchart LR
    A["Learning Rate Policies\n(--lr_policy)"] --> B["linear"]
    A --> C["step"]
    A --> D["plateau"]
    A --> E["cosine"]
    
    B --> F["Linear decay\nafter n_epochs"]
    C --> G["Step decay every\nlr_decay_iters"]
    D --> H["Reduce on\nplateau"]
    E --> I["Cosine annealing"]
```

- **Linear**: Default policy that linearly decays learning rate to zero over `n_epochs_decay`
- **Step**: Decays by a gamma factor every `lr_decay_iters` iterations
- **Plateau**: Reduces learning rate when metrics stop improving
- **Cosine**: Follows cosine annealing schedule

Sources: [options/train_options.py:36-37]()

## Related Pages

- For model details, see [Models](#2)
- For network architecture details, see [Network Architecture](#3)
- For dataset information, see [Datasets](#4)
- For testing and inference, see [Testing](#6)
- For visualization tools, see [Visualization](#7)

---

