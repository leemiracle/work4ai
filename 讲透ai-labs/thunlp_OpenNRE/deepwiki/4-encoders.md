<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNRE · page 4 Encoders · fetched 2026-11-19 -->

# Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opennre/encoder/base_encoder.py](opennre/encoder/base_encoder.py)
- [opennre/encoder/bert_encoder.py](opennre/encoder/bert_encoder.py)
- [opennre/encoder/cnn_encoder.py](opennre/encoder/cnn_encoder.py)
- [opennre/encoder/pcnn_encoder.py](opennre/encoder/pcnn_encoder.py)
- [opennre/framework/sentence_re.py](opennre/framework/sentence_re.py)
- [opennre/tokenization/word_tokenizer.py](opennre/tokenization/word_tokenizer.py)

</details>



Encoders in OpenNRE are responsible for transforming text inputs (sentences containing entity pairs) into vector representations suitable for relation extraction models. They handle tokenization, positional information, and encode semantic features based on different neural architectures.

For information about how these encoders are utilized by relation extraction models, see [Models](#3).

## Overview of Encoders in OpenNRE

Encoders serve as the foundation for relation extraction by converting natural language text into machine-readable embeddings. They process sentences that contain entity pairs and produce fixed-dimensional feature vectors that capture the semantic relationships between these entities.

```mermaid
flowchart LR
    subgraph "Natural Language Text"
        Text["Raw Text with Entities"]
    end
    
    subgraph "Encoder Process"
        Tokenize["Tokenization"]
        Position["Position Embedding"]
        EntityMark["Entity Marking"]
        Encode["Neural Encoding"]
    end
    
    subgraph "Vector Space"
        Output["Sentence Embedding"]
    end
    
    Text --> Tokenize --> EntityMark --> Position --> Encode --> Output
```

Sources: [opennre/encoder/base_encoder.py](), [opennre/encoder/bert_encoder.py](), [opennre/encoder/cnn_encoder.py]()

## Encoder Architecture

OpenNRE implements a modular encoder architecture with a base abstract class and specialized implementations. All encoders share a common interface that includes methods for tokenization and encoding.

```mermaid
classDiagram
    class BaseEncoder {
        <<abstract>>
        +hidden_size
        +word_embedding
        +pos1_embedding
        +pos2_embedding
        +tokenize(item)
        +forward(token, pos1, pos2)
    }
    
    class BERTEncoder {
        +bert
        +tokenizer
        +hidden_size
        +max_length
        +tokenize(item)
        +forward(token, att_mask, pos1, pos2)
    }
    
    class BERTEntityEncoder {
        +bert
        +tokenizer
        +linear
        +hidden_size
        +max_length
        +tokenize(item)
        +forward(token, att_mask, pos1, pos2)
    }
    
    class CNNEncoder {
        +conv
        +pool
        +hidden_size
        +kernel_size
        +tokenize(item)
        +forward(token, pos1, pos2)
    }
    
    class PCNNEncoder {
        +conv
        +pool
        +mask_embedding
        +hidden_size
        +tokenize(item)
        +forward(token, pos1, pos2, mask)
    }
    
    BaseEncoder <|-- CNNEncoder
    BaseEncoder <|-- PCNNEncoder
    BERTEncoder -- BERTEntityEncoder
```

Sources: [opennre/encoder/base_encoder.py:8-84](), [opennre/encoder/bert_encoder.py:7-105](), [opennre/encoder/bert_encoder.py:106-215](), [opennre/encoder/cnn_encoder.py:9-68](), [opennre/encoder/pcnn_encoder.py:11-174]()

## Types of Encoders

OpenNRE primarily offers two families of encoders: BERT-based and CNN-based.

### BERT-based Encoders

BERT-based encoders leverage pre-trained BERT models to capture deep contextual representations of text.

#### BERTEncoder

The `BERTEncoder` uses BERT to encode the entire sentence, producing a representation that captures the contextual semantics.

Key characteristics:
- Utilizes the final hidden state of BERT's `[CLS]` token
- Hidden size: 768 (BERT base)
- Handles entity positions using special tokens

```python
# Example of BERTEncoder output shape:
# Input: (batch_size, sequence_length) - token IDs
# Output: (batch_size, 768) - sentence embeddings
```

Sources: [opennre/encoder/bert_encoder.py:7-104]()

#### BERTEntityEncoder

The `BERTEntityEncoder` extends the standard `BERTEncoder` by specifically focusing on entity representations.

Key characteristics:
- Extracts and combines embeddings at head and tail entity positions
- Hidden size: 768 * 2 = 1536 (concatenates head and tail entity representations)
- Uses a linear layer for dimensionality adjustment

```python
# Example of BERTEntityEncoder output shape:
# Input: (batch_size, sequence_length) - token IDs
# Output: (batch_size, 1536) - combined entity embeddings
```

Sources: [opennre/encoder/bert_encoder.py:106-215]()

### CNN-based Encoders

CNN-based encoders use convolutional neural networks to extract features from token sequences augmented with positional information.

#### CNNEncoder

The `CNNEncoder` applies a CNN over the token sequence with positional embeddings, followed by max-pooling.

Key characteristics:
- Uses word embeddings and position embeddings
- Convolutional layer with configurable kernel size (default: 3)
- Max-pooling over the entire sequence

```python
# Example of CNNEncoder output shape:
# Input: (batch_size, sequence_length) - token IDs and position IDs
# Output: (batch_size, hidden_size) - typically 230 dimensional
```

Sources: [opennre/encoder/cnn_encoder.py:9-68]()

#### PCNNEncoder

The `PCNNEncoder` (Piecewise CNN) extends `CNNEncoder` by applying piece-wise max-pooling over different segments of the sentence.

Key characteristics:
- Divides the sentence into three segments based on entity positions
- Applies separate max-pooling to each segment
- Hidden size is tripled compared to CNNEncoder (typically 230 * 3 = 690)
- Uses a mask to identify different segments

```python
# Example of PCNNEncoder output shape:
# Input: (batch_size, sequence_length) - token IDs, position IDs, and segment mask
# Output: (batch_size, hidden_size * 3) - typically 690 dimensional
```

Sources: [opennre/encoder/pcnn_encoder.py:11-174]()

## Data Flow and Processing

The following diagram illustrates how data flows through encoders in OpenNRE:

```mermaid
flowchart TD
    subgraph "Input Data"
        InputText["Text with Entity Pair"]
        EntityPos["Entity Positions"]
    end
    
    subgraph "Tokenization Process"
        SplitText["Split Text Around Entities"]
        TokenizeSegments["Tokenize Text Segments"]
        AddSpecial["Add Special Tokens"]
        PositionCalc["Calculate Relative Positions"]
    end
    
    subgraph "Encoding Process"
        WordEmbed["Word Embedding Layer"]
        PosEmbed["Position Embedding Layer"]
        NeuralLayer["Neural Encoder Layer (BERT/CNN)"]
        Pooling["Pooling Layer"]
    end
    
    subgraph "Output"
        SentenceVector["Sentence Representation"]
    end
    
    InputText --> SplitText
    EntityPos --> SplitText
    SplitText --> TokenizeSegments --> AddSpecial --> PositionCalc
    
    PositionCalc --> WordEmbed
    PositionCalc --> PosEmbed
    
    WordEmbed --> NeuralLayer
    PosEmbed --> NeuralLayer
    NeuralLayer --> Pooling --> SentenceVector
```

Sources: [opennre/encoder/base_encoder.py:84-154](), [opennre/encoder/bert_encoder.py:35-103](), [opennre/encoder/pcnn_encoder.py:82-173]()

## Tokenization

All encoders implement a `tokenize` method that processes input text into the format required for encoding. The tokenization process differs between BERT-based and CNN-based encoders.

### BERT Tokenization

BERT encoders use subword tokenization through the Hugging Face `BertTokenizer`:

1. Split text around head and tail entities
2. Tokenize each segment separately
3. Add special markers around entities (`[unused0]`, `[unused1]`, etc.)
4. Add `[CLS]` and `[SEP]` tokens
5. Convert tokens to IDs
6. Create attention masks
7. Calculate entity positions in the tokenized sequence

Sources: [opennre/encoder/bert_encoder.py:35-103](), [opennre/encoder/bert_encoder.py:145-215]()

### CNN Tokenization

CNN-based encoders use word-level tokenization through the `WordTokenizer`:

1. Split text around head and tail entities
2. Tokenize each segment separately
3. Calculate relative positions to head and tail entities
4. Pad or truncate to max_length
5. For PCNN, create segment masks based on entity positions

Sources: [opennre/encoder/base_encoder.py:84-154](), [opennre/encoder/pcnn_encoder.py:82-173](), [opennre/tokenization/word_tokenizer.py:31-70]()

## Implementation Details

### Input and Output Formats

All encoders accept:
- Text with marked entity positions
- Entity positions as `[start, end]` indices

They output:
- Fixed-dimensional vectors representing the sentence with emphasis on the relation between entities

### Key Parameters

| Parameter | Description | Used In |
|-----------|-------------|---------|
| `max_length` | Maximum sequence length | All encoders |
| `hidden_size` | Dimension of output embedding | All encoders |
| `word_size` | Dimension of word embeddings | Base/CNN/PCNN |
| `position_size` | Dimension of position embeddings | Base/CNN/PCNN |
| `blank_padding` | Whether to pad sequences to max_length | All encoders |
| `word2vec` | Pre-trained word embeddings | Base/CNN/PCNN |
| `kernel_size` | Size of convolutional kernels | CNN/PCNN |
| `mask_entity` | Whether to mask entity tokens | All encoders |

Sources: [opennre/encoder/base_encoder.py:10-47](), [opennre/encoder/bert_encoder.py:8-21](), [opennre/encoder/cnn_encoder.py:11-42](), [opennre/encoder/pcnn_encoder.py:13-43]()

## Usage in the Framework

Encoders are the backbone of relation extraction models in OpenNRE. They are typically used as follows:

```mermaid
sequenceDiagram
    participant User
    participant Framework as SentenceRE Framework
    participant Model as Relation Extraction Model
    participant Encoder as Sentence Encoder
    
    User->>Framework: Create with model
    Framework->>Model: Initialize
    Model->>Encoder: Initialize
    
    User->>Framework: train_model()
    Framework->>Framework: Load data
    Framework->>Model: Forward pass with batch
    Model->>Encoder: tokenize(item)
    Encoder->>Model: Return tokens, positions
    Model->>Encoder: forward(tokens, positions)
    Encoder->>Model: Return sentence embedding
    Model->>Framework: Return relation prediction
    
    User->>Model: infer(text)
    Model->>Encoder: tokenize(text)
    Encoder->>Model: Return tokens, positions
    Model->>Encoder: forward(tokens, positions)
    Encoder->>Model: Return sentence embedding
    Model->>User: Return relation prediction
```

Sources: [opennre/framework/sentence_re.py:8-171]()

## Examples

The following examples illustrate how to instantiate encoders:

For BERT Encoder:
```python
encoder = BERTEncoder(
    max_length=128,
    pretrain_path='bert-base-uncased',
    blank_padding=True
)
```

For CNN Encoder:
```python
encoder = CNNEncoder(
    token2id=word_dict,
    max_length=128,
    word_size=50,
    position_size=5,
    hidden_size=230,
    blank_padding=True,
    kernel_size=3,
    padding_size=1,
    word2vec=word2vec,
    dropout=0.5
)
```

Sources: [opennre/encoder/bert_encoder.py:8-21](), [opennre/encoder/cnn_encoder.py:11-42]()

---

