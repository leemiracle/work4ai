<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/char-rnn · page 6 Checkpoint Management · fetched 2026-11-19 -->

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [convert_gpu_cpu_checkpoint.lua](convert_gpu_cpu_checkpoint.lua)
- [inspect_checkpoint.lua](inspect_checkpoint.lua)

</details>



## Overview

This document details the checkpoint management system in char-rnn, which handles how model checkpoints are saved, loaded, inspected, and converted. Checkpoints are essential for preserving training progress, enabling text generation from trained models, and transferring models between computing environments (GPU/CPU).

The checkpoint system interfaces directly with both the [Training Pipeline](#2) and [Text Generation](#3) components of char-rnn.

Sources: [Readme.md:69-72](), [Readme.md:77-84](), [Readme.md:90-96]()

## Checkpoint File Structure

Checkpoints in char-rnn are stored as Torch serialized files (`.t7` format) that contain three primary components:

1. **Neural network models** (`protos`): The trained neural network components
2. **Configuration options** (`opt`): Settings used during training
3. **Validation losses** (`val_losses`): History of validation performance

```mermaid
flowchart TD
    subgraph "Checkpoint File (.t7)"
        direction TB
        protos["protos: Neural Network Models"]
        opt["opt: Training Configuration"]
        val_losses["val_losses: Validation History"]
    end

    subgraph "Components of protos"
        direction TB
        rnn["RNN/LSTM/GRU Model"]
        encoder["One-Hot Encoder"]
        criterion["Training Criterion"]
    end

    protos --> rnn
    protos --> encoder
    protos --> criterion
```

Sources: [inspect_checkpoint.lua:37-42](), [convert_gpu_cpu_checkpoint.lua:61-62]()

## Checkpoint Creation and Naming

During training, checkpoints are automatically saved to the `cv` directory. The frequency of checkpoint creation is controlled by the `eval_val_every` parameter in the training configuration.

### Checkpoint Naming Convention

Checkpoint filenames follow this convention:
`lm_[model-type]_epoch[epoch-number]_[validation-loss].t7`

For example:
`lm_lstm_epoch0.95_2.0681.t7`

This filename indicates:
- Model type: LSTM
- Training progress: Epoch 0.95 (95% through the first epoch)
- Validation loss: 2.0681

The validation loss value is particularly important as it indicates model quality - lower values generally represent better models.

```mermaid
flowchart LR
    subgraph "Training Process"
        direction TB
        train["Training Loop"]
        eval["Validation Evaluation"]
        save["Save Checkpoint"]
    end

    subgraph "Checkpoint Lifecycle"
        direction TB
        checkpoints["cv/lm_lstm_epoch0.95_2.0681.t7"]
        inspect["Inspect Checkpoint"]
        convert["Convert GPU→CPU"]
        sample["Sample Text"]
        converted["cv/lm_lstm_epoch0.95_2.0681.t7_cpu.t7"]
    end

    train --> |"Every eval_val_every iterations"| eval
    eval --> |"Save progress"| save
    save --> checkpoints
    
    checkpoints --> inspect
    checkpoints --> convert
    checkpoints --> |"GPU sampling"| sample
    convert --> converted
    converted --> |"CPU sampling"| sample
```

Sources: [Readme.md:69-72]()

## Checkpoint Management Tools

The char-rnn system provides two specialized tools for working with checkpoints:

### 1. Inspecting Checkpoints

The `inspect_checkpoint.lua` script allows you to examine the contents of a checkpoint without loading it for training or sampling:

```
th inspect_checkpoint.lua -model cv/lm_lstm_epoch30.00_1.3950.t7 -gpuid -1
```

This displays:
- The training configuration options (`opt`)
- The validation loss history (`val_losses`)

This information helps you understand how the model was trained and select the best checkpoint for text generation.

Sources: [inspect_checkpoint.lua:1-43]()

### 2. Converting GPU Checkpoints to CPU

The `convert_gpu_cpu_checkpoint.lua` script converts checkpoints trained on GPU to a format compatible with CPU:

```
th convert_gpu_cpu_checkpoint.lua cv/lm_lstm_epoch30.00_1.3950.t7
```

This creates a new checkpoint file named `cv/lm_lstm_epoch30.00_1.3950.t7_cpu.t7` that can be used for text generation on systems without GPU support.

```mermaid
flowchart TD
    subgraph "GPU → CPU Conversion Process"
        load["Load Checkpoint\ncheckpoint = torch.load(model)"]
        convert["Convert to CPU\nprotos[k]:double()"]
        save["Save as New File\nmodel_cpu.t7"]
    end
    
    orig["GPU Checkpoint\n(.t7)"] --> load
    load --> convert
    convert --> save
    save --> cpu["CPU Checkpoint\n(.t7_cpu.t7)"]
    
    subgraph "Usage"
        gpu_sample["GPU Sampling\nth sample.lua model.t7"]
        cpu_sample["CPU Sampling\nth sample.lua model_cpu.t7 -gpuid -1"]
    end
    
    orig --> gpu_sample
    cpu --> cpu_sample
```

Sources: [convert_gpu_cpu_checkpoint.lua:1-74](), [Readme.md:90-96]()

## Best Practices for Checkpoint Management

### Selecting the Best Checkpoint

While it might be tempting to use the final checkpoint from training, the best model is typically the one with the lowest validation loss. These are not always the same due to potential overfitting.

1. Run `inspect_checkpoint.lua` on multiple checkpoints to identify the one with the lowest validation loss
2. Use that checkpoint for text generation

### GPU and CPU Compatibility

To ensure smooth workflow between different computing environments:

1. If training on GPU but needing to generate text on CPU:
   - Convert your checkpoint using `convert_gpu_cpu_checkpoint.lua`
   - Use the resulting CPU checkpoint with `sample.lua -gpuid -1`

2. Always maintain consistency between training and sampling environments:
   - GPU checkpoint → GPU sampling
   - CPU checkpoint → CPU sampling

Sources: [Readme.md:120-126](), [Readme.md:90-96]()

## Relationship to Training and Sampling Workflows

```mermaid
sequenceDiagram
    participant train as "train.lua"
    participant cv as "Checkpoint Files"
    participant convert as "convert_gpu_cpu_checkpoint.lua"
    participant inspect as "inspect_checkpoint.lua"
    participant sample as "sample.lua"
    
    train->>cv: Save model checkpoint<br/>(every eval_val_every iterations)
    Note over cv: lm_lstm_epoch[N]_[loss].t7
    
    alt Checkpoint inspection
        inspect->>cv: Request checkpoint
        cv->>inspect: Return model configuration<br/>and validation losses
    end
    
    alt GPU to CPU conversion
        convert->>cv: Request GPU checkpoint
        cv->>convert: Return checkpoint data
        convert->>cv: Save CPU version<br/>(with _cpu.t7 suffix)
    end
    
    alt Text generation
        sample->>cv: Load best checkpoint<br/>(lowest validation loss)
        cv->>sample: Return model
        sample->>sample: Generate text
    end
```

Sources: [Readme.md:69-72](), [Readme.md:77-84](), [Readme.md:90-96]()

## Command-Line Options for Checkpoint Tools

### inspect_checkpoint.lua Options

| Option    | Description                | Default |
|-----------|----------------------------|---------|
| `-model`  | Path to checkpoint file    | (required) |
| `-gpuid`  | GPU ID to use (-1 for CPU) | 0       |
| `-opencl` | Use OpenCL instead of CUDA | 0       |

### convert_gpu_cpu_checkpoint.lua Options

| Option    | Description                | Default |
|-----------|----------------------------|---------|
| `-model`  | GPU checkpoint to convert  | (required) |
| `-gpuid`  | GPU ID to use              | 0       |
| `-opencl` | Use OpenCL instead of CUDA | 0       |

Sources: [inspect_checkpoint.lua:10-18](), [convert_gpu_cpu_checkpoint.lua:17-25]()

## Summary

Checkpoint management is a critical aspect of working with char-rnn models. Proper understanding of checkpoint naming, selection, and conversion ensures optimal results when generating text from trained models and enables efficient workflow across different computing environments.

The checkpoint system bridges the gap between the training and sampling phases of char-rnn, allowing users to preserve training progress, evaluate model quality, and deploy models in various environments.

---

