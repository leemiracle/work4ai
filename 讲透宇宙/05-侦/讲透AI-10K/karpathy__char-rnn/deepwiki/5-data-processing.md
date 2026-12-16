<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/char-rnn · page 5 Data Processing · fetched 2026-11-19 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/tinyshakespeare/input.txt](data/tinyshakespeare/input.txt)
- [util/CharSplitLMMinibatchLoader.lua](util/CharSplitLMMinibatchLoader.lua)

</details>



This document explains how the char-rnn system processes text data for training character-level language models. It covers the text preprocessing pipeline, vocabulary creation, tensor conversion, and batch management systems used by the training and sampling components.

## Overview

The char-rnn data processing system is responsible for converting raw text into the numerical format required for training recurrent neural networks. This process includes reading input text files, building character vocabularies, converting characters to numerical tensors, and organizing data into batches.

The system is implemented primarily through the `CharSplitLMMinibatchLoader` class, which provides an interface for accessing training, validation, and test data in properly formatted batches.

```mermaid
flowchart TD
    subgraph "Data Processing Overview"
        direction TB
        inputText["Input Text File"] --> dataLoader["CharSplitLMMinibatchLoader"]
        dataLoader --> vocabMap["Vocabulary Mapping"]
        dataLoader --> dataTensor["Data Tensor"]
        dataLoader --> batchManager["Batch Management"]
        
        batchManager --> trainData["Training Batches"]
        batchManager --> valData["Validation Batches"] 
        batchManager --> testData["Test Batches"]
        
        trainData & valData & testData --> modelTraining["Training Loop"]
    end
```

Sources: [util/CharSplitLMMinibatchLoader.lua:1-179]()

## CharSplitLMMinibatchLoader Class

The `CharSplitLMMinibatchLoader` class is the central component responsible for handling all data processing needs. It transforms text into a format suitable for training RNNs and provides easy access to batches.

### Key Responsibilities

- Loading and preprocessing text data
- Creating character-to-index vocabulary mappings
- Converting text to numerical tensors
- Managing data batches with specified sequence lengths
- Splitting data into training, validation, and test sets
- Providing optimized access to data batches

### Creation and Initialization

The loader is initialized with parameters specifying:
- Data directory: Location of the input text file
- Batch size: Number of sequences in each batch
- Sequence length: Number of characters in each sequence
- Split fractions: Proportions of data used for train/val/test

```mermaid
classDiagram
    class CharSplitLMMinibatchLoader {
        +batch_size
        +seq_length
        +vocab_size
        +vocab_mapping
        +x_batches
        +y_batches
        +split_sizes
        +batch_ix
        +ntrain, nval, ntest
        +create(data_dir, batch_size, seq_length, split_fractions)
        +reset_batch_pointer(split_index, batch_index)
        +next_batch(split_index)
        +text_to_tensor(in_textfile, out_vocabfile, out_tensorfile)
    }
```

Sources: [util/CharSplitLMMinibatchLoader.lua:5-99]()

## Data Preprocessing Pipeline

The data preprocessing pipeline involves several key steps that transform raw text into the tensor format required for training the RNN model.

```mermaid
flowchart TB
    inputText["input.txt"] --> checkFiles{"Check for<br/>preprocessed files"}
    
    checkFiles -->|"Missing/stale"| preprocess["text_to_tensor()"]
    checkFiles -->|"Up to date"| loadCached["Load cached files"]
    
    preprocess --> createVocab["Create character vocabulary"]
    createVocab --> convertToTensor["Convert text to tensor"]
    convertToTensor --> saveFiles["Save vocab.t7 and data.t7"]
    saveFiles --> loadCached
    
    loadCached --> reshape["Reshape data into batches"]
    reshape --> splitData["Split into train/val/test"]
    
    splitData --> resetPointers["Initialize batch pointers"]
    resetPointers --> dataLoaderObj["CharSplitLMMinibatchLoader object"]
```

Sources: [util/CharSplitLMMinibatchLoader.lua:8-99](), [util/CharSplitLMMinibatchLoader.lua:125-177]()

### File Handling and Caching

The loader first checks if preprocessed files already exist:
- `vocab.t7`: Contains character-to-index mapping
- `data.t7`: Contains the tensor representation of the input text

If these files exist and are up-to-date (not older than the input text file), they're loaded directly. Otherwise, the system runs the preprocessing steps to create them.

Sources: [util/CharSplitLMMinibatchLoader.lua:14-39]()

### Vocabulary Creation

The vocabulary creation process:
1. Reads the input text in chunks
2. Identifies all unique characters in the text
3. Assigns a unique numerical index to each character
4. Stores this mapping in the `vocab_mapping` table

```mermaid
flowchart LR
    subgraph "Vocabulary Creation"
        inputText["Raw Text"] --> uniqueChars["Identify Unique Characters"]
        uniqueChars --> indexAssignment["Assign Index to Each Character"]
        indexAssignment --> vocabMap["vocab_mapping Dictionary"]
    end
```

Sources: [util/CharSplitLMMinibatchLoader.lua:136-156]()

### Text to Tensor Conversion

Once the vocabulary mapping is created, the system converts the text into a tensor:

1. Creates a ByteTensor of the same length as the input text
2. Iterates through the text, replacing each character with its vocabulary index
3. Saves the resulting tensor to `data.t7`

This conversion is performed by the static `text_to_tensor` method.

Sources: [util/CharSplitLMMinibatchLoader.lua:157-177]()

## Batch Management

After converting text to a tensor, the system organizes the data into batches suitable for training.

### Data Reshaping

The loader reshapes the data into a 2D representation:
1. Views the data as a matrix of `batch_size × (seq_length * nbatches)`
2. Splits this into chunks of sequence length
3. Creates corresponding target tensors (shifted by one character)

```mermaid
flowchart TD
    subgraph "Tensor to Batches"
        dataTensor["1D Data Tensor"] --> reshape["Reshape to batch_size × sequences"]
        reshape --> splitSequences["Split into sequence chunks"]
        splitSequences --> createXY["Create x_batches and y_batches"]
        
        note["y_batches = x_batches shifted by 1 <br/>(next character prediction)"]
    end
```

Sources: [util/CharSplitLMMinibatchLoader.lua:61-70]()

### Train/Validation/Test Splits

The data is divided into training, validation, and test sets based on the specified split fractions:

```
┌───────────────────────────────────────────────────────────┐
│                      All Batches                           │
├────────────────────┬────────────┬─────────────────────────┤
│     Training       │ Validation │         Test            │
│     (ntrain)       │   (nval)   │        (ntest)          │
└────────────────────┴────────────┴─────────────────────────┘
```

Sources: [util/CharSplitLMMinibatchLoader.lua:77-91]()

### Batch Access Methods

The loader provides methods to access batches:

- `reset_batch_pointer(split_index, batch_index)`: Resets the pointer for a specific data split
- `next_batch(split_index)`: Returns the next batch for a given split (train/val/test)

These methods handle the logistics of cycling through batches and ensuring proper offsets between different data splits.

Sources: [util/CharSplitLMMinibatchLoader.lua:101-123]()

## Implementation Details

### Character-Level Processing

The system processes text at the character level rather than word level:
- Each unique character in the text is assigned an index
- This includes letters, numbers, punctuation, whitespace, etc.
- No tokenization or word-level processing is performed

This granular representation allows the model to learn patterns at the character level, including word formation, punctuation usage, and spacing.

Sources: [util/CharSplitLMMinibatchLoader.lua:136-156]()

### Data Structure

The key data structures maintained by the loader:

| Structure | Description |
|-----------|-------------|
| `vocab_mapping` | Dictionary mapping characters to numerical indices |
| `x_batches` | Tensor of input batches (each of size batch_size × seq_length) |
| `y_batches` | Tensor of target batches (x shifted by one character) |
| `batch_ix` | Array of current batch indices for each split |
| `split_sizes` | Array containing number of batches in each split |

Sources: [util/CharSplitLMMinibatchLoader.lua:11-70]()

### Batch Preparation Logic

The batch preparation process involves several key steps:

```mermaid
flowchart LR
    subgraph "Batch Preparation"
        data["Raw Tensor"] --> ydata["Create y_data (shifted version)"]
        data --> reshape["Reshape to batch_size × (seq_length * nbatches)"]
        ydata --> reshapeY["Reshape y_data similarly"]
        reshape --> splitX["Split into x_batches"]
        reshapeY --> splitY["Split into y_batches"]
    end
```

The system prepares both input batches (`x_batches`) and corresponding target batches (`y_batches`). The target batches are shifted by one character, as the model's task is to predict the next character in the sequence.

Sources: [util/CharSplitLMMinibatchLoader.lua:60-70]()

## Usage in Training

The data loader is used by the training pipeline to:
1. Load and preprocess the input text
2. Create vocabulary mappings
3. Provide batches of data during training iterations
4. Cycle through training, validation, and test data as needed

The loader's interface abstracts away the complexities of data management, allowing the training code to focus on model optimization.

Sources: [util/CharSplitLMMinibatchLoader.lua:106-123]()

---

