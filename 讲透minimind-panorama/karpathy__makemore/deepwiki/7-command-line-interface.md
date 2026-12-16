<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/makemore · page 7 Command-Line Interface · fetched 2026-11-26 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [makemore.py](makemore.py)

</details>



This document provides a comprehensive guide to the command-line interface (CLI) of the makemore repository. It covers all available command-line arguments and options, explains how to use them effectively, and illustrates the interaction between the CLI and the rest of the system. For information about the text generation process itself, see [Text Generation](#6).

## Overview

The makemore CLI allows users to interact with the character-level language models implemented in the repository. Through the CLI, users can:

1. Train various model architectures (Bigram, MLP, RNN, GRU, BoW, or Transformer)
2. Configure model hyperparameters
3. Generate text samples from trained models
4. Control training and sampling processes

Sources: [makemore.py:594-599]()

## Basic Usage

### Training a Model

To train a model using the default settings (transformer model):

```bash
python makemore.py --input-file names.txt --work-dir output
```

Or using the shorthand flags:

```bash
python makemore.py -i names.txt -o output
```

### Generating Samples Only

To generate samples from an already trained model without performing any training:

```bash
python makemore.py -i names.txt -o output --sample-only
```

Sources: [makemore.py:657-659](), [README.md:34-42]()

## CLI Architecture

The diagram below shows how the CLI interfaces with the rest of the makemore system:

```mermaid
flowchart TD
    subgraph "CLI Layer"
        A["argparse.ArgumentParser"]
        B["Command Line Arguments"]
    end
    
    subgraph "Core Components"
        C["Dataset Creation"]
        D["Model Initialization"]
        E["Training Loop"]
        F["Sampling/Generation"]
    end
    
    subgraph "I/O Operations"
        G["Input Text File"]
        H["Model Checkpoints"]
        I["Generated Samples"]
    end
    
    B -->|"--input-file"| G
    B -->|"--work-dir"| H
    B -->|"--type"| D
    B -->|"--n-layer, --n-embd, etc."| D
    B -->|"--batch-size, --learning-rate"| E
    B -->|"--top-k"| F
    B -->|"--sample-only"| F
    
    G --> C
    C --> D
    D --> E
    E --> H
    H --> F
    F --> I
```

Sources: [makemore.py:594-719]()

## Command Line Arguments

The command-line arguments are organized into several categories:

### System and I/O Arguments

| Argument | Shorthand | Type | Default | Description |
|----------|-----------|------|---------|-------------|
| `--input-file` | `-i` | str | `names.txt` | Input file with training examples (one per line) |
| `--work-dir` | `-o` | str | `out` | Output working directory for logs and model checkpoints |
| `--resume` | - | flag | `False` | Resume optimization from existing model in the work directory |
| `--sample-only` | - | flag | `False` | Sample from the model without training |
| `--num-workers` | `-n` | int | `4` | Number of data workers for both train/test |
| `--max-steps` | - | int | `-1` | Maximum number of optimization steps to run (-1 for infinite) |
| `--device` | - | str | `cpu` | Device to use for compute (e.g., `cpu`, `cuda`, `cuda:2`, `mps`) |
| `--seed` | - | int | `3407` | Random seed for reproducibility |

Sources: [makemore.py:598-606]()

### Model Configuration Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--type` | str | `transformer` | Model architecture to use (`bigram`, `mlp`, `rnn`, `gru`, `bow`, `transformer`) |
| `--n-layer` | int | `4` | Number of layers in the model |
| `--n-head` | int | `4` | Number of attention heads (for transformer model) |
| `--n-embd` | int | `64` | Number of feature channels in the model |
| `--n-embd2` | int | `64` | Number of feature channels elsewhere in the model |

Sources: [makemore.py:609-614]()

### Optimization Arguments

| Argument | Shorthand | Type | Default | Description |
|----------|-----------|------|---------|-------------|
| `--batch-size` | `-b` | int | `32` | Batch size during optimization |
| `--learning-rate` | `-l` | float | `5e-4` | Learning rate |
| `--weight-decay` | `-w` | float | `0.01` | Weight decay for regularization |

Sources: [makemore.py:616-618]()

### Sampling Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--top-k` | int | `-1` | Top-k for sampling (-1 means no top-k restriction) |

Sources: [makemore.py:608]()

## User Interaction Flow

The diagram below illustrates the interaction flow between the user and the makemore system through the CLI:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "ArgumentParser" as AP
    participant "create_datasets" as CD
    participant "ModelConfig" as MC
    participant "Model" as M
    participant "Training Loop" as TL
    participant "generate" as G
    
    U->>AP: python makemore.py with args
    AP->>AP: Parse arguments
    
    alt Sample Only Mode
        AP->>M: Load model from checkpoint
        M->>G: Generate samples
        G->>U: Display generated samples
    else Training Mode
        AP->>CD: Create datasets from input file
        CD->>MC: Configure model parameters
        MC->>M: Initialize model
        
        loop Training Loop
            M->>TL: Forward/backward pass
            TL->>M: Update parameters
            
            alt Every 200 steps
                TL->>G: Generate samples
                G->>U: Display samples
            end
            
            alt Every 500 steps
                TL->>M: Evaluate model
                M->>AP: Save checkpoint if improved
            end
        end
    end
```

Sources: [makemore.py:594-719]()

## Common Command-Line Examples

### Training Different Model Architectures

```bash
# Train a bigram model
python makemore.py -i names.txt -o out_bigram --type bigram

# Train an MLP model
python makemore.py -i names.txt -o out_mlp --type mlp

# Train an RNN model
python makemore.py -i names.txt -o out_rnn --type rnn

# Train a GRU model
python makemore.py -i names.txt -o out_gru --type gru

# Train a Bag of Words model
python makemore.py -i names.txt -o out_bow --type bow

# Train a transformer model (default)
python makemore.py -i names.txt -o out_transformer --type transformer
```

Sources: [makemore.py:638-651]()

### Configuring Model Size

```bash
# Train a larger transformer model
python makemore.py -i names.txt -o out_large --type transformer --n-layer 8 --n-head 8 --n-embd 128 --n-embd2 128

# Train a smaller, faster model
python makemore.py -i names.txt -o out_small --type transformer --n-layer 2 --n-head 2 --n-embd 32 --n-embd2 32
```

Sources: [makemore.py:634-637]()

### Adjusting Training Parameters

```bash
# Train with a larger batch size
python makemore.py -i names.txt -o out_big_batch -b 128

# Train with a different learning rate
python makemore.py -i names.txt -o out_lr -l 1e-3

# Train for a specific number of steps
python makemore.py -i names.txt -o out_steps --max-steps 10000
```

Sources: [makemore.py:616-618](), [makemore.py:605]()

### GPU Training

```bash
# Train on the first CUDA GPU
python makemore.py -i names.txt -o out_gpu --device cuda

# Train on a specific GPU
python makemore.py -i names.txt -o out_gpu2 --device cuda:1

# Train on Apple Silicon (M1/M2)
python makemore.py -i names.txt -o out_mps --device mps
```

Sources: [makemore.py:606]()

## CLI Implementation Details

The CLI is implemented using Python's `argparse` library and is defined in the main section of `makemore.py`. The argument parser is created and configured at lines 597-618, and the parsed arguments are used throughout the training and sampling process.

```mermaid
classDiagram
    class "argparse.ArgumentParser" {
        +add_argument()
        +parse_args()
    }
    
    class "args" {
        +input_file: str
        +work_dir: str
        +resume: bool
        +sample_only: bool
        +num_workers: int
        +max_steps: int
        +device: str
        +seed: int
        +top_k: int
        +type: str
        +n_layer: int
        +n_head: int
        +n_embd: int
        +n_embd2: int
        +batch_size: int
        +learning_rate: float
        +weight_decay: float
    }
    
    class "ModelConfig" {
        +block_size: int
        +vocab_size: int
        +n_layer: int
        +n_embd: int
        +n_embd2: int
        +n_head: int
    }
    
    "argparse.ArgumentParser" --> "args": creates
    "args" --> "ModelConfig": configures
```

Sources: [makemore.py:597-619](), [makemore.py:32-40]()

## CLI Execution Flow

When `makemore.py` is executed, the CLI follows a specific flow depending on the provided arguments:

1. Parse command-line arguments
2. Set up the system (random seed, working directory, TensorBoard)
3. Create datasets from the input file
4. Initialize the model based on type and configuration
5. If `--resume` or `--sample-only` is specified, load the model from the checkpoint
6. If `--sample-only` is specified, generate samples and exit
7. Otherwise, enter the training loop:
   - Train the model
   - Periodically evaluate the model and save checkpoints
   - Periodically generate and display samples

Sources: [makemore.py:594-719]()

---

