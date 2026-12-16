<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/makemore · page 4 Data Processing · fetched 2026-11-26 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)
- [names.txt](names.txt)

</details>



This document provides a detailed explanation of how the makemore system processes input data, focusing specifically on character encoding, dataset creation, and data management for training language models. For information about the training process itself, see [Training Process](#5), and for text generation details, see [Text Generation](#6).

## Overview

The makemore system processes text data to train character-level language models that can generate new text samples. Input data typically consists of a text file with one word or name per line. The system processes this data by:

1. Reading and preprocessing the input text
2. Creating a vocabulary of unique characters
3. Encoding words as sequences of integers
4. Creating training and test datasets
5. Providing data loading mechanisms for model training

```mermaid
flowchart TD
    A["Input Text File"] -->|"read"| B["Text Preprocessing"]
    B -->|"extract unique chars"| C["Vocabulary Creation"]
    C -->|"map chars to indices"| D["Character Encoding"]
    D -->|"convert words to indices"| E["Dataset Creation"]
    E -->|"split data"| F1["Train Dataset"]
    E -->|"split data"| F2["Test Dataset"]
    F1 -->|"InfiniteDataLoader"| G["Training Process"]
    F2 -->|"DataLoader"| H["Evaluation"]
```

Sources: [makemore.py:545-571](), [makemore.py:506-543](), [makemore.py:574-591]()

## Input Data Processing

The data processing pipeline begins with reading and preprocessing the input text file:

```mermaid
flowchart LR
    A["Input File"] -->|"read()"| B["Raw Text"]
    B -->|"splitlines()"| C["Line Separation"]
    C -->|"strip() whitespace"| D["Clean Words"]
    D -->|"filter empty strings"| E["Filtered Words"]
    E -->|"extract unique chars"| F["Character Set"]
    F -->|"determine max length"| G["Dataset Parameters"]
```

Sources: [makemore.py:545-558]()

The preprocessing steps include:
1. Reading the input file as text
2. Splitting the text into lines (one word per line)
3. Stripping leading/trailing whitespace
4. Removing empty strings
5. Determining the set of unique characters
6. Finding the maximum word length

The system then reports statistics about the dataset, including:
- Number of examples
- Maximum word length
- Number of unique characters
- The vocabulary (all unique characters)

Sources: [makemore.py:547-559]()

## Character Encoding

The `CharDataset` class handles the encoding and decoding between characters and integer indices:

```mermaid
classDiagram
    class "CharDataset" {
        +words: List[str]
        +chars: List[char]
        +max_word_length: int
        +stoi: Dict[char, int]
        +itos: Dict[int, char]
        +__len__()
        +contains(word): bool
        +get_vocab_size(): int
        +get_output_length(): int
        +encode(word): Tensor
        +decode(ix): str
        +__getitem__(idx): Tuple[Tensor, Tensor]
    }
```

Sources: [makemore.py:506-543]()

Key components of character encoding:

1. **Character-to-Index Mapping (`stoi`)**: Maps each character to a unique integer index starting from 1
   - Index 0 is reserved as a special token

2. **Index-to-Character Mapping (`itos`)**: The inverse mapping for decoding

3. **Encoding Process**: Converts a word into a tensor of integer indices
   ```
   "hello" → [8, 5, 12, 12, 15]  (example indices)
   ```

4. **Decoding Process**: Converts a tensor of indices back into a string
   ```
   [8, 5, 12, 12, 15] → "hello"
   ```

Sources: [makemore.py:512-533]()

## Dataset Creation

The `create_datasets` function splits the input data into training and test sets:

```mermaid
flowchart TD
    A["Input Words"] -->|"random permutation"| B["Shuffled Words"]
    B -->|"split 90/10"| C1["Training Words"]
    B -->|"split 90/10"| C2["Test Words"]
    C1 -->|"CharDataset constructor"| D1["Train Dataset"]
    C2 -->|"CharDataset constructor"| D2["Test Dataset"]
    D1 --> E["Return Datasets"]
    D2 --> E
```

Sources: [makemore.py:545-571]()

The dataset creation process:
1. Shuffles all words using a random permutation
2. Takes 90% of words for training (up to a maximum of 1000 words for testing)
3. Creates separate `CharDataset` instances for training and testing

For each word in the dataset, the `__getitem__` method of `CharDataset` returns:
- An input tensor `x`: Contains the encoded word with a leading zero (start token)
- A target tensor `y`: Contains the encoded word shifted by one position (for next character prediction)

Sources: [makemore.py:535-543](), [makemore.py:562-570]()

## Data Format for Model Training

When accessing a word from the `CharDataset`, it is transformed into a format suitable for training:

```mermaid
flowchart LR
    A["Word: 'hello'"] -->|"encode()"| B["Indices: [8,5,12,12,15]"]
    B -->|"prepare x"| C["x: [0,8,5,12,12,15,0,...,0]"]
    B -->|"prepare y"| D["y: [8,5,12,12,15,0,-1,...,-1]"]
    
    subgraph "Example Tensors (block_size=10)"
        C
        D
    end
```

Sources: [makemore.py:535-543]()

The transformation process:
1. The input tensor `x` starts with a 0 (start token) followed by the encoded word
2. The target tensor `y` contains the encoded word followed by a 0 (end token)
3. The remaining positions in both tensors are padded:
   - `x` is padded with zeros
   - `y` is padded with -1 (which masks the loss for these positions)
4. Both tensors have length `max_word_length + 1`

Sources: [makemore.py:535-543]()

## Data Loading for Training

The makemore system uses a custom `InfiniteDataLoader` class for training:

```mermaid
classDiagram
    class "InfiniteDataLoader" {
        +train_loader: DataLoader
        +data_iter: Iterator
        +__init__(dataset, **kwargs)
        +next(): Batch
    }
    
    class "DataLoader" {
        +dataset: Dataset
        +batch_size: int
        +sampler: Sampler
        +num_workers: int
    }
    
    "InfiniteDataLoader" --> "DataLoader": wraps
    "DataLoader" --> "RandomSampler": uses
    "DataLoader" --> "CharDataset": loads from
```

Sources: [makemore.py:574-591]()

Key features of the data loading mechanism:
1. Uses PyTorch's `RandomSampler` with replacement to continuously sample from the dataset
2. Wraps PyTorch's `DataLoader` to handle batching and multiprocessing
3. Provides a `next()` method to get the next batch indefinitely (never runs out of data)
4. Used in the training loop for continuous iteration over the training data

Each returned batch contains:
- A batch of input tensors (`X`) of shape `[batch_size, max_word_length+1]`
- A batch of target tensors (`Y`) of the same shape

Sources: [makemore.py:574-591](), [makemore.py:666](), [makemore.py:675-677]()

## Data Flow in the Overall System

The following diagram illustrates how data processing fits within the overall makemore system:

```mermaid
flowchart TD
    A["Input File"] -->|"create_datasets()"| B["CharDataset Creation"]
    B -->|"Train Dataset"| C["InfiniteDataLoader"]
    B -->|"Test Dataset"| D["Evaluation DataLoader"]
    
    C -->|"batch.next()"| E["Training Loop"]
    D -->|"iterate batches"| F["Model Evaluation"]
    
    E -->|"X, Y = batch"| G["Model Forward Pass"]
    G -->|"logits, loss"| H["Backward Pass & Update"]
    
    F -->|"calculate loss"| I["Test Performance"]
    
    subgraph "Model Training"
        E
        G
        H
        F
        I
    end
    
    subgraph "Data Processing"
        A
        B
        C
        D
    end
```

Sources: [makemore.py:628-632](), [makemore.py:665-677](), [makemore.py:487-501]()

## Technical Implementation Details

### Vocabulary and Block Size

The vocabulary size and block size are determined from the dataset:

```python
vocab_size = train_dataset.get_vocab_size()       # Number of unique characters + 1
block_size = train_dataset.get_output_length()    # Maximum word length + 1
```

These values are passed to the `ModelConfig` and used to initialize the language model.

Sources: [makemore.py:630-632](), [makemore.py:635-637]()

### Dataset to Model Interface

The `CharDataset` provides several methods that facilitate interaction with the language models:

| Method | Return Value | Purpose |
|--------|--------------|---------|
| `get_vocab_size()` | int | Returns the size of the vocabulary (unique characters + 1) |
| `get_output_length()` | int | Returns the maximum sequence length (max word length + 1) |
| `encode(word)` | torch.Tensor | Converts a word to a tensor of integer indices |
| `decode(indices)` | str | Converts integer indices back to a word |
| `contains(word)` | bool | Checks if a word exists in the dataset |

Sources: [makemore.py:518-533]()

## Command-Line Interface for Data Input

Data input is controlled through command-line arguments:

```
--input-file, -i     Input file with text, one item per line (default: names.txt)
--work-dir, -o      Output working directory (default: out)
```

These parameters control where the input data is read from and where the model checkpoints and logs are saved.

Sources: [makemore.py:599-600]()

## Summary

The data processing system in makemore:

1. Takes a text file with one word per line as input
2. Creates a vocabulary of unique characters
3. Encodes words as sequences of integer indices
4. Creates separate datasets for training and testing
5. Provides efficient data loading for training and evaluation
6. Interfaces with the model training process through well-defined methods

This data processing pipeline serves as the foundation for training the various language model architectures in makemore, providing a consistent interface regardless of the model type used.

Sources: [makemore.py:506-571](), [makemore.py:574-591](), [makemore.py:628-632]()

---

