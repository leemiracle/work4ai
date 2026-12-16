<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/examples · page 3 Natural Language Processing Examples · fetched 2026-11-19 -->

# Natural Language Processing Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [language_translation/README.md](language_translation/README.md)
- [language_translation/main.py](language_translation/main.py)
- [language_translation/src/data.py](language_translation/src/data.py)
- [language_translation/src/model.py](language_translation/src/model.py)
- [word_language_model/README.md](word_language_model/README.md)
- [word_language_model/data.py](word_language_model/data.py)
- [word_language_model/generate.py](word_language_model/generate.py)
- [word_language_model/main.py](word_language_model/main.py)
- [word_language_model/model.py](word_language_model/model.py)

</details>



This document provides an overview of the Natural Language Processing (NLP) examples in the PyTorch Examples repository. It covers the core NLP implementations demonstrated in the repository, focusing on language modeling and translation use cases. 

## Table of Contents
- [Overview](#overview)
- [Word Language Modeling](#word-language-modeling)
- [Language Translation](#language-translation)
- [Additional NLP Examples](#additional-nlp-examples)

## Overview

The PyTorch Examples repository includes several implementations showcasing NLP tasks using various architectures. The main examples covered in this document are:

1. **Word Language Modeling** - Training language models on the Wikitext-2 dataset using RNN, LSTM, GRU, and Transformer architectures
2. **Language Translation** - Neural machine translation using Transformer models

These examples demonstrate how to implement common NLP tasks in PyTorch, from data preprocessing to model architecture and training.

### NLP Examples Architecture

```mermaid
graph TD
    subgraph "NLP Examples"
        WLM["Word Language Model"]
        LT["Language Translation"]
        SNLI["SNLI Classification"]
    end
    
    subgraph "Model Architectures"
        RNN_MODELS["RNN/LSTM/GRU Models"]
        TRANSFORMER["Transformer Models"]
    end
    
    subgraph "Data Processing"
        TOKENIZATION["Tokenization"]
        BATCHING["Batching"]
        VOCAB["Vocabulary Management"]
    end
    
    WLM --> RNN_MODELS
    WLM --> TRANSFORMER
    LT --> TRANSFORMER
    
    WLM --> TOKENIZATION
    WLM --> BATCHING
    WLM --> VOCAB
    
    LT --> TOKENIZATION
    LT --> BATCHING
    LT --> VOCAB
```

Sources: [README.md:18-25](), [word_language_model/README.md:1-4](), [language_translation/README.md:1-3]()

## Word Language Modeling

The Word Language Model example demonstrates how to train a language model to predict the next word in a sequence. This is a fundamental NLP task that underpins many applications like text generation, auto-completion, and machine translation.

### Model Architectures

The implementation supports multiple model architectures:

- **RNN with Tanh activation**
- **RNN with ReLU activation**
- **LSTM (Long Short-Term Memory)**
- **GRU (Gated Recurrent Unit)**
- **Transformer**

### Implementation Flow

```mermaid
flowchart TD
    subgraph "Data Processing"
        CORPUS["Corpus/Dictionary"]
        BATCHIFY["batchify()"]
        GET_BATCH["get_batch()"]
    end
    
    subgraph "Model Architecture"
        EMBED["Embedding Layer"]
        RNN_LAYER["RNN/LSTM/GRU/Transformer"]
        DROPOUT["Dropout Layer"]
        DECODER["Linear Decoder"]
        SOFTMAX["Log Softmax"]
    end
    
    subgraph "Training Process"
        TRAIN["train()"]
        EVALUATE["evaluate()"]
        REPACKAGE["repackage_hidden()"]
    end
    
    TEXT_DATA["Raw Text Data"] --> CORPUS
    CORPUS --> BATCHIFY
    BATCHIFY --> GET_BATCH
    
    GET_BATCH --> EMBED
    EMBED --> DROPOUT
    DROPOUT --> RNN_LAYER
    RNN_LAYER --> DROPOUT
    DROPOUT --> DECODER
    DECODER --> SOFTMAX
    
    GET_BATCH --> TRAIN
    TRAIN --> RNN_LAYER
    RNN_LAYER --> EVALUATE
    TRAIN --> REPACKAGE
```

Sources: [word_language_model/main.py:1-260](), [word_language_model/model.py:1-145]()

### Model Architecture Details

The `RNNModel` class encapsulates the core language modeling architecture:

```mermaid
classDiagram
    class RNNModel {
        +encoder: Embedding
        +rnn: RNN/LSTM/GRU
        +decoder: Linear
        +dropout: Dropout
        +init_weights()
        +forward(input, hidden)
        +init_hidden(batch_size)
    }
    
    class TransformerModel {
        +input_emb: Embedding
        +pos_encoder: PositionalEncoding
        +encoder: TransformerEncoder
        +decoder: Linear
        +init_weights()
        +forward(src, has_mask)
    }
    
    class PositionalEncoding {
        +pe: Buffer
        +dropout: Dropout
        +forward(x)
    }
    
    RNNModel --> "1" nn.Embedding : embedding
    RNNModel --> "1" nn.RNN : rnn_variant
    RNNModel --> "1" nn.Linear : decoder
    
    TransformerModel --> "1" nn.Embedding : embedding
    TransformerModel --> "1" PositionalEncoding : pos_encoder
    TransformerModel --> "1" nn.Linear : decoder
```

Sources: [word_language_model/model.py:6-63](), [word_language_model/model.py:65-145]()

### Data Processing

The language model uses a custom data processing pipeline:

1. **Corpus Creation**: Builds a vocabulary from the text corpus
2. **Dictionary**: Maps words to indices and vice versa
3. **Batchify**: Arranges data into batches for efficient processing
4. **get_batch**: Extracts sequence chunks for sequential processing

```mermaid
graph TD
    subgraph "data.py"
        Dictionary["Dictionary Class"]
        Corpus["Corpus Class"]
    end
    
    subgraph "main.py"
        Batchify["batchify() Function"]
        GetBatch["get_batch() Function"]
    end
    
    RAW_DATA["Text Files"] --> Corpus
    Corpus --> Dictionary
    Corpus --> TOKENIZED["Tokenized Data"]
    TOKENIZED --> Batchify
    Batchify --> BATCH_DATA["Batched Data"]
    BATCH_DATA --> GetBatch
    GetBatch --> MODEL_INPUT["Sequence Data for Model"]
```

Sources: [word_language_model/data.py:1-48](), [word_language_model/main.py:79-144]()

### Usage Examples

The Word Language Model can be trained with various configurations:

```
# Train a LSTM model on Wikitext-2
python main.py --cuda --epochs 6

# Train a tied LSTM model
python main.py --cuda --epochs 6 --tied

# Train a Transformer model
python main.py --cuda --epochs 6 --model Transformer --lr 5

# Generate text from a trained model
python generate.py
```

Key parameters include:
- `--model`: Model architecture (RNN_TANH, RNN_RELU, LSTM, GRU, or Transformer)
- `--emsize`: Size of word embeddings
- `--nhid`: Number of hidden units
- `--nlayers`: Number of layers
- `--tied`: Option to tie embedding and output weights

Sources: [word_language_model/README.md:6-46](), [word_language_model/main.py:13-54]()

## Language Translation

The Language Translation example demonstrates how to implement a neural machine translation system using Transformer models. This example is based on the "Attention is All You Need" paper.

### Translator Model Architecture

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        SRC_TKN["Source Tokenizer"]
        TGT_TKN["Target Tokenizer"]
        SRC_VOCAB["Source Vocabulary"]
        TGT_VOCAB["Target Vocabulary"]
    end
    
    subgraph "Translator Model"
        SRC_EMB["Source Embedding"]
        TGT_EMB["Target Embedding"]
        POS_ENC["Positional Encoding"]
        TRANSFORMER["nn.Transformer"]
        FF["Linear Layer"]
    end
    
    subgraph "Processing Flow"
        ENCODE["encode() Method"]
        DECODE["decode() Method"]
        FORWARD["forward() Method"]
    end
    
    SRC_INPUT["Source Sentence"] --> SRC_TKN
    SRC_TKN --> SRC_VOCAB
    SRC_VOCAB --> SRC_TOKENS["Source Tokens"]
    
    TGT_INPUT["Target Sentence"] --> TGT_TKN
    TGT_TKN --> TGT_VOCAB
    TGT_VOCAB --> TGT_TOKENS["Target Tokens"]
    
    SRC_TOKENS --> SRC_EMB
    SRC_EMB --> POS_ENC
    POS_ENC --> TRANSFORMER
    
    TGT_TOKENS --> TGT_EMB
    TGT_EMB --> POS_ENC
    
    TRANSFORMER --> FF
    FF --> OUTPUT["Output Probabilities"]
    
    SRC_TOKENS --> ENCODE
    ENCODE --> MEMORY["Encoder Memory"]
    MEMORY --> DECODE
    TGT_TOKENS --> DECODE
    
    SRC_TOKENS --> FORWARD
    TGT_TOKENS --> FORWARD
    FORWARD --> OUTPUT
```

Sources: [language_translation/src/model.py:28-98]()

### Translation Data Processing

The translation example uses the Multi30k dataset and processes it with torchtext:

```mermaid
graph TD
    subgraph "Data Preparation"
        DATASET["Multi30k Dataset"]
        SRC_TKN["Source Tokenizer (Spacy)"]
        TGT_TKN["Target Tokenizer (Spacy)"]
        BUILD_VOCAB["build_vocab_from_iterator()"]
        TRANSFORM["Transform Functions"]
    end
    
    subgraph "Data Loading"
        DATALOADER["DataLoader"]
        COLLATE["collate_fn()"]
        PAD_SEQ["pad_sequence()"]
    end
    
    subgraph "Masking"
        SRC_MASK["Source Mask"]
        TGT_MASK["Target Mask (Causal)"]
        PAD_MASK["Padding Masks"]
    end
    
    DATASET --> SRC_TKN
    DATASET --> TGT_TKN
    SRC_TKN --> BUILD_VOCAB
    TGT_TKN --> BUILD_VOCAB
    BUILD_VOCAB --> SRC_VOCAB["Source Vocabulary"]
    BUILD_VOCAB --> TGT_VOCAB["Target Vocabulary"]
    
    SRC_VOCAB --> TRANSFORM
    TGT_VOCAB --> TRANSFORM
    TRANSFORM --> COLLATE
    COLLATE --> PAD_SEQ
    PAD_SEQ --> DATALOADER
    
    DATALOADER --> SRC_MASK
    DATALOADER --> TGT_MASK
    DATALOADER --> PAD_MASK
```

Sources: [language_translation/src/data.py:1-118]()

### Training and Inference

The translation model includes both training and inference:

```mermaid
flowchart TD
    subgraph "Training"
        TRAIN_FUNC["train() Function"]
        VALIDATE["validate() Function"]
        MAIN["main() Function"]
        OPTIM["Adam Optimizer"]
        LOSS["CrossEntropyLoss"]
    end
    
    subgraph "Inference"
        INFERENCE["inference() Function"]
        GREEDY["greedy_decode() Function"]
    end
    
    GET_DATA["get_data() Function"] --> TRAIN_FUNC
    GET_DATA --> VALIDATE
    GET_DATA --> INFERENCE
    
    TRAIN_FUNC --> MODEL["Translator Model"]
    VALIDATE --> MODEL
    MODEL --> LOSS
    LOSS --> OPTIM
    OPTIM --> MODEL
    
    TRAIN_FUNC --> MAIN
    VALIDATE --> MAIN
    MAIN --> SAVE["Save Model"]
    
    INFERENCE --> GREEDY
    GREEDY --> MODEL
    GREEDY --> OUTPUT["Translated Output"]
```

Sources: [language_translation/main.py:17-307]()

### Usage Examples

The Language Translation example can be used as follows:

```
# Train a German to English translation model
python main.py

# Train with custom language pair
python main.py --src en --tgt fr  # English to French

# Run inference with a trained model
python main.py --inference --model_path <path-to-model>
```

Key parameters include:
- `--src`: Source language code
- `--tgt`: Target language code
- `--attn_heads`: Number of attention heads
- `--enc_layers`: Number of encoder layers
- `--dec_layers`: Number of decoder layers

Sources: [language_translation/README.md:37-49](), [language_translation/main.py:252-302]()

## Additional NLP Examples

The repository also includes a Natural Language Inference (SNLI) example with GloVe vectors, LSTMs, and torchtext. This implementation demonstrates how to classify the relationships between sentence pairs (entailment, contradiction, or neutral).

While detailed files for this example were not provided, it's mentioned in the repository's README, and it showcases another important NLP task beyond language modeling and translation.

Sources: [README.md:25]()

## Relationship Between Components

```mermaid
graph TD
    subgraph "NLP Tasks"
        LM["Language Modeling"]
        MT["Machine Translation"]
        NLI["Natural Language Inference"]
    end
    
    subgraph "Core Components"
        VOCAB["Vocabulary Management"] 
        TOKEN["Tokenization"]
        EMBED["Word Embeddings"]
        BATCH["Batching & Masking"]
    end
    
    subgraph "Model Architectures"
        RNN["RNNModel"]
        TRANSFORMER["TransformerModel"]
        TRANSLATOR["Translator"]
    end
    
    LM --> RNN
    LM --> TRANSFORMER
    MT --> TRANSLATOR
    
    VOCAB --> LM
    VOCAB --> MT
    VOCAB --> NLI
    
    TOKEN --> VOCAB
    
    EMBED --> RNN
    EMBED --> TRANSFORMER
    EMBED --> TRANSLATOR
    
    BATCH --> LM
    BATCH --> MT
    BATCH --> NLI
```

Sources: [word_language_model/model.py:6-145](), [language_translation/src/model.py:28-98](), [README.md:18-25]()

This diagram shows how the various NLP examples share common components while implementing different tasks with appropriate architectures.

---

