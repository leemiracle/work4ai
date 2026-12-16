<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/minGPT · page 3 Using minGPT · fetched 2026-11-19 -->

# Using minGPT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.ipynb](generate.ipynb)

</details>



This guide provides practical instructions for using the minGPT library for model configuration, training, and text generation. It focuses on hands-on usage rather than internal architecture details, which can be found in [Core Architecture](#2).

## Installation

To use minGPT, you first need to install it by cloning the repository and installing it as a local package:

```bash
git clone https://github.com/karpathy/minGPT.git
cd minGPT
pip install -e .
```

Sources: [README.md:17-25]()

## Basic Model Configuration

Creating a GPT model requires configuring model parameters using the configuration system. Here's the typical flow:

```mermaid
flowchart TD
    A["Import GPT class"] --> B["Get default configuration"]
    B --> C["Customize configuration"]
    C --> D["Initialize model"]
    D --> E["Move to device (CPU/GPU)"]
    
    subgraph "Common Configuration Parameters"
        F["model_type: Pre-defined model size"]
        G["vocab_size: Size of vocabulary"]
        H["block_size: Context window size"]
        I["n_layer: Number of transformer blocks"]
        J["n_head: Number of attention heads"]
        K["n_embd: Embedding dimension"]
    end
```

Example of configuring a GPT-2 model:

```python
from mingpt.model import GPT

# Get default configuration
model_config = GPT.get_default_config()

# Customize configuration
model_config.model_type = 'gpt2'
model_config.vocab_size = 50257  # OpenAI's model vocabulary
model_config.block_size = 1024   # Context window size

# Initialize model
model = GPT(model_config)
```

Sources: [README.md:29-38]()

## Training a Model

Training a model requires setting up a dataset and configuring the training process:

```mermaid
flowchart LR
    subgraph "Model Setup"
        A["Initialize GPT model"]
    end
    
    subgraph "Data Setup"
        B["Prepare dataset"]
        C["Define data format"]
    end
    
    subgraph "Trainer Setup"
        D["Configure Trainer"]
        E["Set learning rate"]
        F["Set batch size"]
        G["Set iterations"]
    end
    
    subgraph "Training"
        H["Run training loop"]
        I["Monitor progress"]
        J["Save model"]
    end
    
    A --> D
    B --> D
    D --> H
```

The training process in minGPT is handled by the `Trainer` class, which provides a high-level interface for model training:

```python
from mingpt.trainer import Trainer

# Your custom dataset that provides sequences of token indices
train_dataset = YourDataset()

# Configure the trainer
train_config = Trainer.get_default_config()
train_config.learning_rate = 5e-4
train_config.max_iters = 1000
train_config.batch_size = 32

# Initialize and run the trainer
trainer = Trainer(train_config, model, train_dataset)
trainer.run()
```

Your dataset must be a subclass of `torch.utils.data.Dataset` that returns tensors of token indices within the vocabulary range.

Sources: [README.md:40-56]()

## Text Generation

Once you have a trained or pre-trained model, you can use it to generate text:

```mermaid
sequenceDiagram
    participant User
    participant GPT as GPT Model
    participant Tokenizer as BPETokenizer
    
    User->>Tokenizer: Input prompt text
    Tokenizer->>GPT: Convert to token indices
    
    loop For specified number of steps
        GPT->>GPT: Process through transformer
        GPT->>GPT: Get output distribution
        
        alt do_sample=True
            GPT->>GPT: Sample from distribution
        else do_sample=False
            GPT->>GPT: Take most likely token
        end
        
        GPT->>GPT: Append new token to sequence
    end
    
    GPT->>Tokenizer: Complete sequence of indices
    Tokenizer->>User: Decoded text output
```

Example of generating text using a pre-trained model:

```python
import torch
from mingpt.model import GPT
from mingpt.bpe import BPETokenizer

# Load a pre-trained model
model = GPT.from_pretrained('gpt2-medium')
model.eval()
device = 'cuda' if torch.cuda.is_available() else 'cpu'
model.to(device)

# Initialize tokenizer
tokenizer = BPETokenizer()

def generate_text(prompt, num_samples=1, steps=20, do_sample=True):
    # Tokenize the prompt
    x = tokenizer(prompt).to(device)
    
    # Expand for batch dimension if generating multiple samples
    x = x.expand(num_samples, -1)
    
    # Generate text
    y = model.generate(x, max_new_tokens=steps, do_sample=do_sample, top_k=40)
    
    # Decode and return
    outputs = []
    for i in range(num_samples):
        out = tokenizer.decode(y[i].cpu().squeeze())
        outputs.append(out)
    
    return outputs

# Example usage
results = generate_text("Once upon a time", num_samples=3, steps=30)
for result in results:
    print(result)
    print('-' * 40)
```

Sources: [generate.ipynb:66-98]()

## Loading Pre-trained Models

minGPT allows you to load pre-trained models in two ways:

1. **Using minGPT's built-in functionality**:
   ```python
   from mingpt.model import GPT
   
   # Load a pre-trained GPT-2 model
   model = GPT.from_pretrained('gpt2')  # Or 'gpt2-medium', 'gpt2-large', 'gpt2-xl'
   ```

2. **Using Hugging Face integration**:
   ```python
   from transformers import GPT2LMHeadModel, GPT2Tokenizer
   
   # Load model and tokenizer from Hugging Face
   model = GPT2LMHeadModel.from_pretrained('gpt2')
   tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
   ```

```mermaid
flowchart TD
    subgraph "minGPT Loading"
        A1["GPT.from_pretrained()"] --> B1["Load model weights"]
        B1 --> C1["Initialize minGPT model"]
        C1 --> D1["BPETokenizer for text processing"]
    end
    
    subgraph "Hugging Face Loading"
        A2["GPT2LMHeadModel.from_pretrained()"] --> B2["Load model weights"]
        B2 --> C2["Initialize HF model"]
        A3["GPT2Tokenizer.from_pretrained()"] --> D2["Initialize HF tokenizer"]
    end
    
    E["Generate text"] --> F["Return decoded output"]
    
    C1 --> E
    C2 --> E
    D1 --> F
    D2 --> F
```

The interoperability between minGPT and Hugging Face models is tested in the repository's test suite (`tests/test_huggingface_import.py`), ensuring compatibility between the two implementations.

Sources: [generate.ipynb:16-20](), [generate.ipynb:49-58]()

## Complete Generation Example

Here's a complete example from `generate.ipynb` showing how to generate text with multiple samples using a pre-trained model:

```python
import torch
from mingpt.model import GPT
from mingpt.bpe import BPETokenizer
from mingpt.utils import set_seed

# Set seed for reproducibility
set_seed(3407)

# Load model
model_type = 'gpt2-xl'
model = GPT.from_pretrained(model_type)
model.to('cuda')
model.eval()

def generate(prompt='', num_samples=10, steps=20, do_sample=True):
    # Initialize tokenizer
    tokenizer = BPETokenizer()
    
    # Handle empty prompt case
    if prompt == '':
        x = torch.tensor([[tokenizer.encoder.encoder['<|endoftext|>']]], dtype=torch.long)
    else:
        x = tokenizer(prompt).to('cuda')
    
    # Expand for batch processing
    x = x.expand(num_samples, -1)

    # Generate text
    y = model.generate(x, max_new_tokens=steps, do_sample=do_sample, top_k=40)
    
    # Print results
    for i in range(num_samples):
        out = tokenizer.decode(y[i].cpu().squeeze())
        print('-'*80)
        print(out)

# Generate 10 completions for the prompt
generate(prompt='Andrej Karpathy, the', num_samples=10, steps=20)
```

Example output:
```
--------------------------------------------------------------------------------
Andrej Karpathy, the chief of the criminal investigation department, said during a news conference, "We still have a lot of
--------------------------------------------------------------------------------
Andrej Karpathy, the man whom most of America believes is the architect of the current financial crisis. He runs the National Council
...
```

Sources: [generate.ipynb:1-136]()

## Example Project Usage

For more complex usage examples, minGPT includes several example projects:

1. **Character-level Language Model** (`projects/chargpt/chargpt.py`): Trains a GPT model on character-level text data
2. **Number Addition** (`projects/adder/adder.py`): Trains a GPT model to add numbers
3. **Sorting Demo** (`demo.ipynb`): Shows how to train a GPT model to sort numbers

These examples demonstrate how to:
- Create custom datasets
- Configure models for specific tasks
- Set up training loops
- Evaluate model performance

For more details on these examples, see [Example Projects](#4).

Sources: [README.md:10-16]()

## Key Configuration Parameters

When using minGPT, you'll commonly work with these important configuration parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `model_type` | Predefined model configuration | 'gpt2', 'gpt2-medium', 'gpt2-large', 'gpt2-xl' |
| `vocab_size` | Size of the vocabulary | 50257 for GPT-2 models |
| `block_size` | Maximum context length | 1024 for GPT-2 models |
| `n_layer` | Number of transformer blocks | 12 (small), 24 (medium), 36 (large), 48 (xl) |
| `n_head` | Number of attention heads | 12 (small), 16 (medium), 20 (large), 25 (xl) |
| `n_embd` | Embedding dimension | 768 (small), 1024 (medium), 1280 (large), 1600 (xl) |
| `learning_rate` | Training learning rate | Typically 3e-4 to 6e-4 |
| `max_iters` | Maximum training iterations | Task dependent |
| `batch_size` | Batch size for training | Depends on available memory |
| `dropout` | Dropout rate | Usually 0.1 |
| `do_sample` | Whether to sample or use greedy decoding | True for creative text, False for deterministic |
| `top_k` | Limits sampling to top k tokens | 40 is common |
| `temperature` | Controls randomness in sampling | 0.8-1.2 typical (lower is more focused) |

Sources: [README.md:29-38](), [README.md:40-56](), [generate.ipynb:66-98]()

---

