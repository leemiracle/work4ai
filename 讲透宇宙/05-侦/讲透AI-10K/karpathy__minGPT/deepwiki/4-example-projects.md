<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/minGPT · page 4 Example Projects · fetched 2026-11-19 -->

# Example Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [projects/adder/adder.py](projects/adder/adder.py)
- [projects/chargpt/chargpt.py](projects/chargpt/chargpt.py)

</details>



This page documents the example projects included in minGPT, which demonstrate practical applications of the GPT model implementation. These examples show how to leverage the core components of minGPT for specific machine learning tasks. For information about the core architecture itself, see [Core Architecture](#2), and for general usage instructions, see [Using minGPT](#3).

## Overview of Example Projects

minGPT includes several example projects that showcase different applications:

1. **Number Addition** - Trains a GPT model to learn to add n-digit numbers
2. **Character-level Language Model** - Creates a model that generates text at the character level
3. **Sorting Demonstration** - Shows how to train GPT to sort numbers (in a Jupyter notebook)

These examples follow a common pattern but demonstrate different capabilities of the GPT architecture.

Sources: [README.md:11-15]()`

## Common Project Structure

All example projects follow a similar implementation pattern, leveraging the core minGPT components:

```mermaid
flowchart TD
    subgraph "Example Project Structure"
        Config["Configuration (get_config)"] --> Dataset["Custom Dataset Class"]
        Config --> ModelConfig["Model Configuration"]
        Config --> TrainerConfig["Trainer Configuration"]
        
        Dataset -->|"provides data"| Trainer
        ModelConfig -->|"configures"| Model["GPT Model Instance"]
        TrainerConfig -->|"configures"| Trainer["Trainer Instance"]
        Model -->|"trained by"| Trainer
        
        Trainer -->|"on_batch_end"| Callback["Callback Functions"]
        Callback -->|"evaluation/generation"| Model
    end
    
    subgraph "Core minGPT Components"
        GPTModel["mingpt/model.py\nGPT"] -.->|"instantiated as"| Model
        GPTTrainer["mingpt/trainer.py\nTrainer"] -.->|"instantiated as"| Trainer
        Utils["mingpt/utils.py\nCfgNode"] -.->|"used by"| Config
    end
```

Each example project typically includes:

1. A configuration function that sets up system, data, model, and trainer parameters
2. A custom Dataset class that handles the specific data representation
3. Initialization of the model and trainer
4. Custom callback functions for evaluation or generation
5. A main execution flow that runs the training loop

Sources: [projects/adder/adder.py:17-42](), [projects/chargpt/chargpt.py:16-38]()

## Number Addition Example

The Number Addition example (`projects/adder/adder.py`) trains a GPT model to add n-digit numbers, demonstrating that transformer models can learn algorithmic tasks.

### Problem Representation

The addition problem is represented as a sequence prediction task:

```mermaid
flowchart LR
    subgraph "Addition Problem Example"
        Input["Input: 85 + 50"] --> Encoded["Encoded: 8550"]
        Encoded --> Model["GPT Model"]
        Model --> Prediction["Prediction: 531"]
        Prediction --> Result["Result: 135 (reversed)"]
    end
```

Key aspects of data representation:
- Operands are concatenated (e.g., "85" + "50" → "8550")
- Results are encoded in reverse (e.g., "135" → "531") to make the addition algorithm easier to learn
- All sequences are padded to have consistent length

| Problem | Encoded Sequence | Explanation |
|---------|------------------|-------------|
| 85 + 50 = 135 | "8550531" | First two digits from first number, next two from second number, last three are the result (reversed) |
| 6 + 39 = 45 | "0639054" | Zero-padded first number (06), second number (39), reversed result (54) |

The `AdditionDataset` class ([projects/adder/adder.py:43-119]()) handles this encoding and creates training examples where:
- Input (`x`) is the sequence without the last digit
- Output (`y`) is the sequence shifted by one position
- Loss is masked so that only the digits of the result affect training

Sources: [projects/adder/adder.py:43-119]()

### Model Configuration and Training

The addition example uses a minimal GPT configuration:

```python
# model configuration
C.model = GPT.get_default_config()
C.model.model_type = 'gpt-nano'  # smaller model variant
```

Training process:
1. Dataset is split into train/test sets (80%/20%)
2. Model is configured with vocabulary size 10 (digits 0-9)
3. Training loop executes with periodic evaluation
4. Evaluation converts model predictions back to numbers and compares with ground truth

The evaluation function ([projects/adder/adder.py:145-177]()) demonstrates how the model's digit-by-digit predictions are converted back to complete numbers for verification.

Sources: [projects/adder/adder.py:125-207]()

## Character-level Language Model

The Character-level Language Model example (`projects/chargpt/chargpt.py`) trains a GPT model to generate text one character at a time.

### Data Processing and Model Setup

The character-level approach differs from token-based models by:
1. Processing text at the individual character level
2. Creating a vocabulary of all unique characters in the dataset
3. Using character indices instead of token indices

```mermaid
flowchart TD
    subgraph "Character Language Model Workflow"
        Text["Input Text File"] --> CharDataset["CharDataset Class"]
        CharDataset -->|"create char-to-index mapping"| Encoding["Character Encoding"]
        Encoding -->|"prepare sequences"| TrainingData["Training Data\nx: chars[i:i+block_size]\ny: chars[i+1:i+block_size+1]"]
        
        TrainingData -->|"feed batches"| Model["GPT Model"]
        Model -->|"train"| Trainer["Trainer Loop"]
        
        Trainer -->|"periodic sampling"| Generation["Text Generation"]
        Generation -->|"convert indices back to chars"| Output["Generated Text"]
    end
```

The `CharDataset` class ([projects/chargpt/chargpt.py:42-82]()) handles:
- Creating mappings between characters and indices (`stoi` and `itos`)
- Preparing training examples as sliding windows over the input text
- Converting characters to indices for model input

Sources: [projects/chargpt/chargpt.py:42-82]()

### Text Generation Process

During training, the model periodically generates sample text to demonstrate its learning progress:

1. A context string is provided ("O God, O God!")
2. Characters are converted to indices and passed to the model
3. The model generates 500 new tokens using sampling with temperature and top-k filtering
4. Generated indices are converted back to characters to produce readable text

```python
context = "O God, O God!"
x = torch.tensor([train_dataset.stoi[s] for s in context], dtype=torch.long)[None,...].to(trainer.device)
y = model.generate(x, 500, temperature=1.0, do_sample=True, top_k=10)[0]
completion = ''.join([train_dataset.itos[int(i)] for i in y])
```

The model uses a slightly larger configuration than the adder example:

```python
C.model.model_type = 'gpt-mini'  # medium-sized model variant
```

Sources: [projects/chargpt/chargpt.py:107-128]()

## Sorting Demonstration (demo.ipynb)

The sorting demonstration notebook provides a minimal example of training a GPT model to sort numbers.

This notebook demonstrates:
1. Basic usage of the `GPT` model and `Trainer` classes
2. How to set up a simple dataset for a sorting task
3. Training and evaluation process for algorithmic tasks

The sorting example follows the same overall pattern as the other examples but is presented in an interactive notebook format for educational purposes.

Sources: [README.md:14]()

## Example Projects Comparison

| Project | Task Type | Model Size | Vocabulary | Input/Output Format |
|---------|-----------|------------|------------|---------------------|
| Number Addition | Algorithmic | gpt-nano | 10 (digits 0-9) | Concatenated digits with reversed result |
| Character LM | Language Modeling | gpt-mini | Variable (unique chars in text) | Character sequences with sliding window |
| Sorting Demo | Algorithmic | Varies | Depends on implementation | Number sequences |

Each example demonstrates a different aspect of working with transformer models:
- Addition shows learning algorithmic patterns
- Character LM shows text generation capabilities
- Sorting provides a simple, educational example

Sources: [projects/adder/adder.py:17-42](), [projects/chargpt/chargpt.py:16-38]()

## Integration with Core Components

The example projects show how minGPT can be applied to specific problems by integrating with the core components:

```mermaid
flowchart TD
    subgraph "Example Project Components"
        direction TB
        AddDataset["AdditionDataset"] -.->|"extends"| PyTorchDataset["torch.utils.data.Dataset"]
        CharDataset["CharDataset"] -.->|"extends"| PyTorchDataset
        
        AddProject["adder.py"] -->|"uses"| AddConfig["get_config()"]
        AddProject -->|"creates"| AddDataset
        AddProject -->|"instantiates"| AddModel["GPT Model"]
        AddProject -->|"initializes"| AddTrainer["Trainer"]
        AddProject -->|"registers"| AddCallback["batch_end_callback"]
        
        CharProject["chargpt.py"] -->|"uses"| CharConfig["get_config()"]
        CharProject -->|"creates"| CharDataset
        CharProject -->|"instantiates"| CharModel["GPT Model"]
        CharProject -->|"initializes"| CharTrainer["Trainer"]
        CharProject -->|"registers"| CharCallback["batch_end_callback"]
    end
    
    subgraph "Core minGPT Components"
        Model["mingpt/model.py\nGPT"] <--> AddModel
        Model <--> CharModel
        
        Trainer["mingpt/trainer.py\nTrainer"] <--> AddTrainer
        Trainer <--> CharTrainer
        
        Utils["mingpt/utils.py\nCfgNode"] <--> AddConfig
        Utils <--> CharConfig
    end
```

This structure demonstrates how the extensible design of minGPT allows it to be applied to various tasks while maintaining a consistent architecture.

Sources: [projects/adder/adder.py:125-207](), [projects/chargpt/chargpt.py:86-133]()

---

