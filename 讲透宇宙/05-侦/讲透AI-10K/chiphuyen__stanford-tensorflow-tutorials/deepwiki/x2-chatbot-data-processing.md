<!-- source: DeepWiki mcp.deepwiki.com · repo chiphuyen/stanford-tensorflow-tutorials · extra page Chatbot Data Processing · fetched 2026-11-19 -->

# Chatbot Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assignments/chatbot/chatbot.py](assignments/chatbot/chatbot.py)
- [assignments/chatbot/config.py](assignments/chatbot/config.py)
- [assignments/chatbot/data.py](assignments/chatbot/data.py)

</details>



## Purpose and Scope

This document details the data processing pipeline for the sequence-to-sequence chatbot implemented in the Stanford TensorFlow Tutorials codebase. It focuses on how raw conversational data is transformed into a format suitable for training the neural network model. This includes corpus extraction, tokenization, vocabulary building, bucketing, and batch preparation. For information about the chatbot's model architecture, see [Chatbot Architecture](#4.2.1), and for details on training and interaction, see [Chatbot Training and Interaction](#4.2.3).

Sources: [assignments/chatbot/data.py:1-17]()

## Data Processing Pipeline Overview

The chatbot uses the Cornell Movie Dialogs Corpus as its training data. Before this raw conversational data can be used to train the sequence-to-sequence model, it must go through several processing steps. The following diagram illustrates the complete data processing pipeline:

```mermaid
flowchart TD
    subgraph "Raw Data Processing"
        A["Cornell Movie-Dialogs Corpus"] -->|"get_lines()"| B["Extracted Lines (id2line)"]
        A -->|"get_convos()"| C["Extracted Conversations"]
        B --> D["question_answers()"]
        C --> D
        D --> E["Questions & Answers Lists"]
        E -->|"prepare_dataset()"| F["train.enc/dec & test.enc/dec"]
    end
    
    subgraph "Vocabulary Building"
        F -->|"build_vocab()"| G["vocab.enc & vocab.dec"]
        G -->|"token2id()"| H["train_ids.enc/dec & test_ids.enc/dec"]
    end
    
    subgraph "Data Organization"
        H -->|"load_data()"| I["Bucketed Data"]
        I -->|"get_batch()"| J["Training Batches"]
    end
    
    J --> K["Model Training"]
```

Sources: [assignments/chatbot/data.py:181-196](), [assignments/chatbot/data.py:197-257]()

## Raw Data Processing

### Loading the Corpus

The data processing begins with extracting structured information from the Cornell Movie Dialogs Corpus. This raw data consists of movie conversations stored in specific formatted files.

```mermaid
flowchart LR
    subgraph "get_lines()"
        A["movie_lines.txt"] --> B["Parse Lines"]
        B --> C["id2line Dictionary"]
    end
    
    subgraph "get_convos()"
        D["movie_conversations.txt"] --> E["Parse Conversations"]
        E --> F["conversations List"]
    end
    
    subgraph "question_answers()"
        C --> G["Extract QA Pairs"]
        F --> G
        G --> H["questions List"]
        G --> I["answers List"]
    end
```

The data loading process involves three main functions:

1. `get_lines()`: Parses the movie_lines.txt file to create a dictionary mapping line IDs to actual dialog text.
2. `get_convos()`: Extracts conversation sequences from movie_conversations.txt.
3. `question_answers()`: Divides conversations into question-answer pairs for training the chatbot.

Sources: [assignments/chatbot/data.py:26-69](), [assignments/chatbot/config.py:18-22]()

### Preparing the Dataset

After extracting the dialog pairs, the data is split into training and testing sets:

```mermaid
flowchart TD
    A["questions & answers Lists"] --> B["prepare_dataset()"]
    B --> C["Random Sampling"]
    C -->|"Test Set (25,000 pairs)"| D["test.enc & test.dec Files"]
    C -->|"Remaining Pairs"| E["train.enc & train.dec Files"]
```

The `prepare_dataset()` function:
- Creates necessary directories
- Randomly selects 25,000 question-answer pairs for the test set (defined by `TESTSET_SIZE`)
- Writes the remaining pairs to training files
- Each question is stored in .enc files (encoder input)
- Each answer is stored in .dec files (decoder target)

Sources: [assignments/chatbot/data.py:71-93](), [assignments/chatbot/config.py:33]()

## Tokenization and Vocabulary Building

### Text Tokenization

Before building vocabularies, the text is tokenized using the `basic_tokenizer()` function:

```mermaid
flowchart LR
    A["Raw Text"] --> B["basic_tokenizer()"]
    B --> C["Remove HTML Tags"]
    C --> D["Remove Brackets"]
    D --> E["Split on Whitespace"]
    E --> F["Split on Punctuation"]
    F --> G["Normalize Digits"]
    G --> H["Tokenized Words List"]
```

The tokenizer:
- Removes HTML tags and brackets
- Converts text to lowercase
- Splits on punctuation and whitespace
- Replaces digits with '#' symbol (optional)

Sources: [assignments/chatbot/data.py:101-118]()

### Vocabulary Creation

Vocabularies are built separately for encoder and decoder inputs:

```mermaid
flowchart TD
    A["train.enc/dec Files"] --> B["build_vocab()"]
    B --> C["Count Word Frequencies"]
    C --> D["Sort by Frequency"]
    D --> E["Filter by Threshold"]
    E --> F["Add Special Tokens"]
    F --> G["vocab.enc & vocab.dec Files"]
```

The vocabulary building process:
1. Counts frequency of each token in the training data
2. Sorts tokens by frequency (descending)
3. Filters out tokens below the frequency threshold (default: 2)
4. Adds special tokens: `<pad>`, `<unk>`, `<s>`, `</s>`
5. Writes vocabulary to files with one token per line

Special tokens serve specific purposes:
- `<pad>` (ID 0): Padding token for variable-length sequences
- `<unk>` (ID 1): Unknown token for words not in vocabulary
- `<s>` (ID 2): Start-of-sequence token (decoder only)
- `</s>` (ID 3): End-of-sequence token (decoder only)

Sources: [assignments/chatbot/data.py:120-148](), [assignments/chatbot/config.py:26-31]()

## Token ID Conversion

Once vocabularies are built, all text data is converted to token IDs:

```mermaid
flowchart TD
    A["vocab.enc & vocab.dec"] --> B["token2id()"]
    C["train.enc/dec & test.enc/dec"] --> B
    B --> D["sentence2id()"]
    D --> E["Add Start/End Tokens (decoder only)"]
    E --> F["train_ids.enc/dec & test_ids.enc/dec"]
```

The conversion process:
1. Loads vocabularies as dictionaries mapping tokens to IDs
2. Processes each line in training and test files
3. For decoder sequences, adds start-of-sequence token at the beginning
4. Converts each token to its corresponding ID using the vocabulary
5. For decoder sequences, adds end-of-sequence token at the end
6. Writes ID sequences to output files

Sources: [assignments/chatbot/data.py:155-179]()

## Bucketing and Batch Creation

### Data Bucketing

To efficiently train the model, conversations are organized into buckets based on their lengths:

```mermaid
flowchart LR
    A["train_ids.enc/dec & test_ids.enc/dec"] --> B["load_data()"]
    B --> C["Read ID Sequences"]
    C --> D["Bucket Selection"]
    D --> E["Bucket 1: (19,19)"]
    D --> F["Bucket 2: (28,28)"]
    D --> G["Bucket 3: (33,33)"]
    D --> H["Bucket 4: (40,43)"]
    D --> I["Bucket 5: (50,53)"]
    D --> J["Bucket 6: (60,63)"]
```

The bucketing process:
1. Reads encoder and decoder ID sequences from files
2. For each conversation pair, finds the smallest bucket it fits in
3. A conversation fits in a bucket if both the encoder and decoder sequences are shorter than the bucket's maximum lengths
4. Stores the conversation pair in that bucket

Buckets are defined as pairs of (encoder_max_length, decoder_max_length):
- Bucket 1: (19, 19) - Shortest conversations
- Bucket 2: (28, 28)
- Bucket 3: (33, 33)
- Bucket 4: (40, 43)
- Bucket 5: (50, 53)
- Bucket 6: (60, 63) - Longest conversations

Sources: [assignments/chatbot/data.py:197-214](), [assignments/chatbot/config.py:35]()

### Batch Preparation

For training, random batches are created from the bucketed data:

```mermaid
flowchart TD
    A["Bucketed Data"] --> B["get_batch()"]
    B --> C["Random Selection"]
    C --> D["Pad Sequences"]
    D --> E["Reverse Encoder Inputs"]
    E --> F["Create Batch-Major Inputs"]
    F --> G["Generate Decoder Masks"]
    G --> H["Final Batch for Training"]
```

The batch creation process:
1. Randomly selects conversation pairs from a specific bucket
2. Pads encoder and decoder sequences to the bucket's maximum lengths
3. Reverses encoder inputs (important for sequence-to-sequence learning)
4. Reshapes data into batch-major format (time-major tensors)
5. Creates decoder masks to ignore padding during loss calculation
6. Returns three components:
   - Batch encoder inputs
   - Batch decoder inputs
   - Batch decoder masks

Sources: [assignments/chatbot/data.py:216-257]()

## Integration with the Training Loop

The processed data is used by the chatbot's training loop as follows:

```mermaid
flowchart LR
    subgraph "Data Processing System"
        A["load_data()"] --> B["Bucketed Data"]
        B --> C["get_batch()"]
        C --> D["Training Batches"]
    end
    
    subgraph "Training System"
        D --> E["_get_random_bucket()"]
        E --> F["run_step()"]
        F --> G["Model Update"]
        G --> H["Training Iteration"]
        H --> E
    end
```

During training:
1. The `_get_buckets()` function loads the processed data into buckets
2. The `_get_random_bucket()` function selects a random bucket based on the distribution of data across buckets
3. The `get_batch()` function creates a batch from the selected bucket
4. The `run_step()` function feeds the batch to the model for training

Sources: [assignments/chatbot/chatbot.py:85-99](), [assignments/chatbot/chatbot.py:31-35](), [assignments/chatbot/chatbot.py:130-166]()

## Data Processing for Chat Mode

When the chatbot is in interactive mode, user inputs undergo similar processing:

```mermaid
flowchart TD
    A["User Input"] --> B["sentence2id()"]
    B --> C["Find Appropriate Bucket"]
    C --> D["get_batch()"]
    D --> E["Model Inference"]
    E --> F["_construct_response()"]
    F --> G["Chatbot Response"]
```

The chat mode processing:
1. Converts user input to token IDs using the encoder vocabulary
2. Finds the appropriate bucket based on the input length
3. Creates a batch (of size 1) for model inference
4. Feeds the batch to the model and gets output logits
5. Constructs a response by converting output IDs back to words

Sources: [assignments/chatbot/chatbot.py:168-238]()

## Data Statistics and Configuration

The chatbot's data processing pipeline is configured with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| DATA_PATH | 'data/cornell movie-dialogs corpus' | Path to raw data |
| CONVO_FILE | 'movie_conversations.txt' | Conversations filename |
| LINE_FILE | 'movie_lines.txt' | Dialog lines filename |
| PROCESSED_PATH | 'processed' | Directory for processed data |
| THRESHOLD | 2 | Minimum word frequency for vocabulary inclusion |
| TESTSET_SIZE | 25000 | Number of conversation pairs for testing |
| BUCKETS | [(19, 19), (28, 28), (33, 33), (40, 43), (50, 53), (60, 63)] | Bucket size configurations |

Sources: [assignments/chatbot/config.py:18-35]()

---

