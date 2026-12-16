<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/makemore · page 2 Getting Started · fetched 2026-11-26 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [makemore.py](makemore.py)
- [names.txt](names.txt)

</details>



This guide walks you through installing makemore and using it to train character-level language models and generate text. For detailed information about the specific model architectures available, see [Model Architectures](#3).

## Installation and Requirements

makemore is designed to be lightweight with minimal dependencies. The only requirement is PyTorch.

```bash
pip install torch
```

No installation is required for makemore itself; simply clone the repository:

```bash
git clone https://github.com/karpathy/makemore
cd makemore
```

Sources: [README.md:6]()

## Basic Usage

The basic workflow of makemore consists of:
1. Providing an input text file (with one example per line)
2. Training a language model
3. Generating new examples

```mermaid
flowchart LR
    A["Input File\n(one example per line)"] --> B["makemore.py"]
    B --> C["Training Loop"]
    C --> D["Saved Model"]
    D --> E["Generated Examples"]
    C -.-> F["Training Progress\n& Samples"]
```

Sources: [makemore.py:2-4](), [README.md:18-38]()

### Quick Start Example

To train a model using the included `names.txt` dataset (containing 32K common names):

```bash
python makemore.py -i names.txt -o names
```

This will:
- Train a Transformer model (default)
- Save outputs, logs, and model checkpoints to the `names` directory
- Print sample generations periodically during training

To generate samples from a previously trained model:

```bash
python makemore.py -i names.txt -o names --sample-only
```

Sources: [README.md:34-42](), [makemore.py:597-602]()

## Command-Line Arguments

makemore offers numerous configuration options through command-line arguments. Here are the key parameters:

### System and I/O Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--input-file`, `-i` | `names.txt` | Input file with examples (one per line) |
| `--work-dir`, `-o` | `out` | Output working directory for logs and models |
| `--resume` | False | Resume optimization from existing model |
| `--sample-only` | False | Only generate samples from trained model |
| `--num-workers`, `-n` | 4 | Number of data workers for training/testing |
| `--max-steps` | -1 | Maximum number of training steps (-1 for infinite) |
| `--device` | `cpu` | Compute device (e.g., cpu, cuda, cuda:2, mps) |
| `--seed` | 3407 | Random seed for reproducibility |

### Model Configuration Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--type` | `transformer` | Model architecture (bigram, mlp, rnn, gru, bow, transformer) |
| `--n-layer` | 4 | Number of layers |
| `--n-head` | 4 | Number of attention heads (for transformer) |
| `--n-embd` | 64 | Embedding dimension |
| `--n-embd2` | 64 | Secondary embedding dimension |

### Training Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--batch-size`, `-b` | 32 | Batch size for training |
| `--learning-rate`, `-l` | 5e-4 | Learning rate |
| `--weight-decay`, `-w` | 0.01 | Weight decay for regularization |

### Sampling Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--top-k` | -1 | Top-k sampling parameter (-1 for no top-k) |

Sources: [makemore.py:597-618]()

## Input Data Format

makemore expects a simple text file format where **each line contains one complete example**. For instance, the included `names.txt` looks like:

```
emma
olivia
ava
isabella
sophia
...
```

### Data Processing Flow

```mermaid
flowchart TD
    A["Input Text File"] -->|"create_datasets()"| B["Character Encoding"]
    B -->|"Build vocabulary"| C["CharDataset Creation"]
    C -->|"Split data (90/10)"| D["Train Dataset"]
    C -->|"Split data (90/10)"| E["Test Dataset"]
    D --> F["InfiniteDataLoader"]
    E --> G["Regular DataLoader"]
    F --> H["Training Loop"]
    G --> I["Evaluation"]
```

When processing input data, makemore:
1. Reads the text file
2. Creates a vocabulary of all unique characters
3. Converts characters to integer indices
4. Splits the data into training (90%) and test (10%) sets
5. Wraps the data in dataset objects for training and evaluation

Sources: [makemore.py:506-572](), [makemore.py:628-632]()

## Model Selection and Initialization

makemore supports multiple model architectures of increasing complexity. The default is a Transformer, but you can specify a different model using the `--type` argument.

```mermaid
classDiagram
    ModelConfig <-- Bigram: configures
    ModelConfig <-- MLP: configures
    ModelConfig <-- RNN: configures
    ModelConfig <-- BoW: configures
    ModelConfig <-- Transformer: configures
    
    class ModelConfig {
        +block_size: int
        +vocab_size: int
        +n_layer: int
        +n_embd: int
        +n_embd2: int
        +n_head: int
    }
    
    class Bigram {
        +Simple lookup table
        +get_block_size()
        +forward()
    }
    
    class MLP {
        +Multi-layer perceptron
        +get_block_size()
        +forward()
    }
    
    class RNN {
        +Recurrent neural network
        +get_block_size()
        +forward()
    }
    
    class BoW {
        +Bag of words model
        +get_block_size()
        +forward()
    }
    
    class Transformer {
        +Transformer architecture
        +get_block_size()
        +forward()
    }
```

Available models, from simplest to most complex:

1. **Bigram**: Simple lookup table of character pairs
2. **MLP**: Multi-layer perceptron following Bengio et al. 2003
3. **RNN/GRU**: Recurrent neural networks
4. **BoW**: Bag of words model
5. **Transformer**: Modern transformer architecture (default)

Example of selecting a specific model:

```bash
python makemore.py -i names.txt -o names --type gru
```

Sources: [makemore.py:31-41](), [makemore.py:635-651]()

## Training Process

When you run makemore without the `--sample-only` flag, training begins automatically. The training loop:

1. Loads batches of data
2. Performs forward and backward passes
3. Updates model parameters
4. Periodically evaluates the model on test data
5. Saves the best model (lowest test loss)
6. Generates samples to show progress

```mermaid
sequenceDiagram
    participant User
    participant makemore
    participant Model
    participant Filesystem
    
    User->>makemore: python makemore.py -i names.txt -o names
    makemore->>Filesystem: Read input file
    makemore->>makemore: create_datasets()
    makemore->>Model: Initialize model
    
    loop Training Loop
        makemore->>Model: Forward pass (model(X, Y))
        Model-->>makemore: Return logits and loss
        makemore->>Model: Backward pass (loss.backward())
        makemore->>Model: Update parameters (optimizer.step())
        
        alt Every 500 steps
            makemore->>Model: Evaluate on test set
            makemore->>Filesystem: Save best model
        end
        
        alt Every 200 steps
            makemore->>Model: Generate samples
            makemore->>User: Display samples
        end
    end
```

Training progress is displayed in the terminal and also logged to TensorBoard in the specified working directory.

Sources: [makemore.py:670-718](), [makemore.py:488-501]()

## Generating Samples

### During Training

During training, samples are automatically generated every 200 steps and displayed in the terminal.

### From a Saved Model

To generate samples from a previously trained model:

```bash
python makemore.py -i names.txt -o names --sample-only
```

This will:
1. Load the model from the specified working directory
2. Generate 50 samples
3. Display them categorized as "in train" (seen during training), "in test" (in test set), or "new" (novel generations)

### Controlling Generation

The sampling process can be controlled with these parameters:

- `--top-k`: Limits sampling to the top K most probable next characters (-1 for no limit)

Sources: [makemore.py:427-457](), [makemore.py:459-485](), [makemore.py:603](), [makemore.py:607-608]()

## Understanding Output and Saving

All outputs are saved to the working directory specified with `-o`:

- **Model checkpoint**: Saved as `model.pt` when test loss improves
- **TensorBoard logs**: Training and test loss metrics
- **Generated samples**: Displayed in terminal during training and when using `--sample-only`

To analyze the training progress, you can use TensorBoard:

```bash
tensorboard --logdir=names
```

Sources: [makemore.py:625-626](), [makemore.py:700-709]()

---

