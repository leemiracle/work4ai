<!-- source: DeepWiki mcp.deepwiki.com · repo maggie0830/DCCRN · page 5 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [net_config.py](net_config.py)
- [test.py](test.py)

</details>



This guide provides developers with detailed information for extending, modifying, or customizing the DCCRN speech enhancement system. It covers the development workflow, codebase structure, and explains how to implement and test changes. For information about the overall system architecture, see [System Architecture](#2), and for details on how to use the system, refer to [Usage Guide](#4).

## Environment Setup

To set up a development environment for DCCRN, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/maggie0830/DCCRN
   cd DCCRN
   ```

2. Set up a virtual environment (recommended):
   ```bash
   python -m venv dccrn-env
   source dccrn-env/bin/activate  # On Windows: dccrn-env\Scripts\activate
   ```

3. Install required dependencies:
   ```bash
   pip install torch torchaudio numpy matplotlib scipy librosa
   ```

Sources: [.gitignore:118-125]()

## Repository Structure

The codebase is organized as follows:

```mermaid
graph TD
    subgraph "Core DCCRN Implementation"
        module["module.py - Main model implementation"]
        complex_progress["complex_progress.py - Complex-valued neural network components"]
        net_config["net_config.py - Network configuration"]
        utils["utils.py - Utility functions"]
    end
    
    subgraph "Training Infrastructure"
        train["train.py - Training script"]
        train_utils["train_utils.py - Training utilities"]
        si_snr["si_snr.py - Loss function"]
        wav_loader["wav_loader.py - Data loading"]
    end
    
    subgraph "Development Tools"
        test["test.py - Testing script"]
        logs["logs/ - Training logs"]
    end
    
    train -->|uses| module
    train -->|configures with| net_config
    train -->|calculates loss with| si_snr
    train -->|loads data with| wav_loader
    train -->|uses utilities from| train_utils
    module -->|uses components from| complex_progress
    module -->|uses| utils
```

Key components for developers:

| Component | File | Purpose |
|-----------|------|---------|
| Model Configuration | net_config.py | Defines network parameters (channels, kernel sizes, etc.) |
| DCCRN Model | module.py | Implements the DCCRN architecture |
| Complex Neural Network | complex_progress.py | Implements complex-valued neural network layers |
| Training Script | train.py | Orchestrates model training |
| Training Utilities | train_utils.py | Contains helper functions for training |
| Data Loading | wav_loader.py | Handles audio data loading and preprocessing |
| Loss Function | si_snr.py | Implements Scale-Invariant SNR loss |

Sources: [net_config.py:1-99](), [test.py:1-8]()

## Model Configuration

The network architecture is configured through parameters defined in `net_config.py`. Understanding these parameters is essential for modifying or extending the model.

```mermaid
flowchart TD
    subgraph "net_config.py"
        get_net_params["get_net_params()"]
    end
    
    subgraph "Configuration Parameters"
        encoder_channels["encoder_channels - Channel dimensions for encoder layers"]
        encoder_kernel_sizes["encoder_kernel_sizes - Kernel sizes for encoder layers"]
        encoder_strides["encoder_strides - Stride values for encoder layers"]
        encoder_paddings["encoder_paddings - Padding values for encoder layers"]
        lstm_dim["lstm_dim - LSTM hidden dimensions"]
        dense["dense - Dense layer dimensions"]
        lstm_layer_num["lstm_layer_num - Number of LSTM layers"]
        decoder_channels["decoder_channels - Channel dimensions for decoder layers"]
        decoder_kernel_sizes["decoder_kernel_sizes - Kernel sizes for decoder layers"]
        decoder_strides["decoder_strides - Stride values for decoder layers"]
        decoder_paddings["decoder_paddings - Padding values for decoder layers"]
        encoder_chw["encoder_chw - Output shapes after each encoder layer"]
        decoder_chw["decoder_chw - Output shapes after each decoder layer"]
    end
    
    get_net_params --> encoder_channels
    get_net_params --> encoder_kernel_sizes
    get_net_params --> encoder_strides
    get_net_params --> encoder_paddings
    get_net_params --> lstm_dim
    get_net_params --> dense
    get_net_params --> lstm_layer_num
    get_net_params --> decoder_channels
    get_net_params --> decoder_kernel_sizes
    get_net_params --> decoder_strides
    get_net_params --> decoder_paddings
    get_net_params --> encoder_chw
    get_net_params --> decoder_chw
```

To modify the model architecture:

1. Adjust the parameters in `get_net_params()` function in `net_config.py`
2. Ensure layer dimensions match correctly across encoder-decoder pairs
3. Update the `encoder_chw` and `decoder_chw` to reflect the expected tensor shapes

Sources: [net_config.py:5-99]()

## Extending the DCCRN Model

The DCCRN model architecture can be extended in several ways:

### Modifying Network Depth

To change the depth of the network (number of encoder/decoder layers):

1. Modify the `encoder_channels`, `encoder_kernel_sizes`, `encoder_strides`, and `encoder_paddings` lists in `net_config.py`
2. Make corresponding changes to `decoder_channels`, `decoder_kernel_sizes`, `decoder_strides`, and `decoder_paddings`
3. Update `encoder_chw` and `decoder_chw` to reflect the new layer configurations

### Customizing the Complex Network Components

The complex-valued neural network components can be modified or extended:

```mermaid
classDiagram
    class ComplexBase {
        <<abstract>>
        +forward(x)
    }
    
    class ComplexConv2d {
        +conv_re: nn.Conv2d
        +conv_im: nn.Conv2d
        +forward(x)
    }
    
    class ComplexConvTranspose2d {
        +tconv_re: nn.ConvTranspose2d
        +tconv_im: nn.ConvTranspose2d
        +forward(x)
    }
    
    class ComplexLSTM {
        +lstm_re: nn.LSTM
        +lstm_im: nn.LSTM
        +forward(x)
    }
    
    class ComplexBatchNormal {
        +forward(x, train)
    }
    
    class ComplexDense {
        +linear_re: nn.Linear
        +linear_im: nn.Linear
        +forward(x)
    }
    
    ComplexBase <|-- ComplexConv2d
    ComplexBase <|-- ComplexConvTranspose2d
    ComplexBase <|-- ComplexLSTM
    ComplexBase <|-- ComplexBatchNormal
    ComplexBase <|-- ComplexDense
```

To implement a new complex-valued layer:

1. Create a new class that inherits from `torch.nn.Module`
2. Implement separate processing for real and imaginary components
3. Ensure proper handling of complex multiplication in the forward pass

### Adding New Features to the Model

Common extensions include:

1. **Attention mechanisms**: Implement complex-valued attention in the LSTM or convolutional layers
2. **Residual connections**: Add additional skip connections between layers
3. **Different activation functions**: Replace PReLU with other activation functions

## Data Processing Pipeline

When extending the data processing pipeline, work with the following components:

```mermaid
flowchart LR
    subgraph "wav_loader.py"
        WavDataset["WavDataset class"]
    end
    
    subgraph "Training Data Flow"
        AudioFiles["Audio files (.wav)"] --> WavDataset
        WavDataset --> DataLoader["torch.utils.data.DataLoader"]
        DataLoader --> TrainingLoop["Training loop in train.py"]
    end
    
    subgraph "Data Augmentation"
        direction TB
        AddNoise["Add noise samples"]
        TimeStretch["Time stretching"]
        PitchShift["Pitch shifting"]
    end
    
    WavDataset --> AddNoise
    WavDataset --> TimeStretch
    WavDataset --> PitchShift
```

To extend the data pipeline:

1. Modify the `WavDataset` class to implement new preprocessing steps
2. Add data augmentation techniques to increase training data variety
3. Implement custom collate functions for the DataLoader to handle variable-length sequences

## Training Process Modifications

The training process can be customized through the following components:

```mermaid
flowchart TB
    subgraph "Training Configuration"
        direction LR
        batch_size["batch_size"]
        learning_rate["learning_rate"]
        epochs["epochs"]
        loss_function["loss_function (Si-SNR)"]
        optimizer["Adam optimizer"]
    end
    
    subgraph "Training Loop"
        direction TB
        load_data["Load batch data"]
        forward_pass["Forward pass through model"]
        calculate_loss["Calculate Si-SNR loss"]
        backward_pass["Backward pass"]
        update_weights["Update model weights"]
        evaluation["Periodic evaluation"]
        checkpointing["Save checkpoints"]
    end
    
    TrainingConfig["Configuration in train.py"] --> batch_size
    TrainingConfig --> learning_rate
    TrainingConfig --> epochs
    TrainingConfig --> loss_function
    TrainingConfig --> optimizer
    
    batch_size --> load_data
    load_data --> forward_pass
    forward_pass --> calculate_loss
    loss_function --> calculate_loss
    calculate_loss --> backward_pass
    backward_pass --> update_weights
    optimizer --> update_weights
    update_weights --> evaluation
    evaluation --> checkpointing
```

To modify the training process:

1. Adjust hyperparameters in the training script
2. Implement alternative loss functions beyond Si-SNR
3. Add custom learning rate schedulers
4. Implement advanced training techniques like gradient clipping or mixed precision training

## Testing and Evaluation

The evaluation process can be extended with the following metrics:

| Metric | Description | Implementation Location |
|--------|-------------|-------------------------|
| Si-SNR | Scale-invariant signal-to-noise ratio | si_snr.py |
| PESQ | Perceptual Evaluation of Speech Quality | Can be added using external libraries |
| STOI | Short-Time Objective Intelligibility | Can be added using external libraries |
| SDR | Signal-to-Distortion Ratio | Can be implemented in evaluation code |

To implement a new evaluation metric:

1. Create a new function that calculates the metric
2. Add the metric to the evaluation process in `train_utils.py`
3. Update the logging mechanism to track the new metric

## Debugging and Troubleshooting

When developing and debugging extensions to the DCCRN system:

1. **Tensor shape mismatches**: Check the dimensions of tensors throughout the forward pass, especially after reshaping operations
2. **Complex-valued operations**: Ensure proper implementation of complex multiplication and division
3. **Memory issues**: Monitor memory usage during training, especially with large batch sizes
4. **Gradient instability**: Implement gradient clipping if encountering exploding gradients

Useful debugging techniques:

```python
# Add print statements to track tensor shapes
print(f"After encoder block 1: {x.shape}")

# Check for NaN values in tensors
if torch.isnan(x).any():
    print("NaN values detected!")

# Monitor gradient norms
for name, param in model.named_parameters():
    if param.grad is not None:
        grad_norm = param.grad.norm()
        print(f"Gradient norm for {name}: {grad_norm}")
```

## Common Development Tasks

### Adding a New Model Configuration

To add a new model configuration:

1. Create a new function in `net_config.py` (e.g., `get_net_params_large()`)
2. Define the layer parameters for your new architecture
3. Modify the model initialization in `train.py` to use your new configuration

### Implementing a Custom Loss Function

To implement a custom loss function:

1. Create a new loss function file (e.g., `custom_loss.py`)
2. Implement your loss function as a PyTorch module
3. Import and use your loss function in `train.py`

### Creating a Custom Dataset

To work with new types of data:

1. Extend the `WavDataset` class or create a new dataset class
2. Implement the `__getitem__` and `__len__` methods
3. Add any necessary preprocessing in the `__getitem__` method

## Contributing Guidelines

When contributing to the DCCRN repository:

1. Follow the existing code style and organization
2. Add appropriate comments to explain complex operations
3. Update relevant documentation when making changes
4. Write tests for new functionality
5. Keep modifications modular to facilitate future extensions

## Conclusion

This development guide provides the essential information needed to extend and modify the DCCRN speech enhancement system. For more details on the model architecture, refer to [DCCRN Model](#2.1) and [Complex-Valued Neural Network Layers](#2.2). For information on the training pipeline, see [Training Pipeline](#3).