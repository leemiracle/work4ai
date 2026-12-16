<!-- source: DeepWiki mcp.deepwiki.com · repo d2l-ai/d2l-en · page 6 Natural Language Processing · fetched 2026-11-19 -->

# Natural Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_natural-language-processing-applications/finetuning-bert.md](chapter_natural-language-processing-applications/finetuning-bert.md)
- [chapter_natural-language-processing-applications/index.md](chapter_natural-language-processing-applications/index.md)
- [chapter_natural-language-processing-applications/natural-language-inference-bert.md](chapter_natural-language-processing-applications/natural-language-inference-bert.md)
- [chapter_natural-language-processing-pretraining/bert-dataset.md](chapter_natural-language-processing-pretraining/bert-dataset.md)
- [chapter_natural-language-processing-pretraining/bert-pretraining.md](chapter_natural-language-processing-pretraining/bert-pretraining.md)
- [chapter_natural-language-processing-pretraining/bert.md](chapter_natural-language-processing-pretraining/bert.md)
- [chapter_natural-language-processing-pretraining/index.md](chapter_natural-language-processing-pretraining/index.md)
- [chapter_recurrent-neural-networks/bptt.md](chapter_recurrent-neural-networks/bptt.md)
- [chapter_recurrent-neural-networks/index.md](chapter_recurrent-neural-networks/index.md)
- [chapter_recurrent-neural-networks/language-model.md](chapter_recurrent-neural-networks/language-model.md)
- [chapter_recurrent-neural-networks/rnn.md](chapter_recurrent-neural-networks/rnn.md)
- [chapter_recurrent-neural-networks/sequence.md](chapter_recurrent-neural-networks/sequence.md)
- [chapter_recurrent-neural-networks/text-sequence.md](chapter_recurrent-neural-networks/text-sequence.md)

</details>



## Purpose and Scope

This document explains the natural language processing (NLP) capabilities in the d2l.ai codebase. It covers how text data is processed, represented, and modeled using various deep learning architectures, from simple RNNs to advanced Transformer-based models like BERT. The document describes both the fundamental concepts and practical implementations for tasks like text classification, sentiment analysis, and natural language inference.

For information on computer vision techniques, see [Convolutional Neural Networks](#4). For deep learning fundamentals, see [Neural Network Fundamentals](#3).

## Text Representation and Processing

NLP models require transforming raw text into numerical representations that machine learning algorithms can process. The codebase implements several approaches for text representation.

### Tokenization and Vocabulary Building

Text data must first be tokenized into individual units (characters, words, or subwords). The codebase provides tools to handle this preprocessing:

```mermaid
flowchart LR
    subgraph "Text Processing Pipeline"
        A["Raw Text"] --> B["Preprocessing"]
        B --> C["Tokenization"]
        C --> D["Vocabulary Building"]
        D --> E["Numerical Encoding"]
    end
    
    subgraph "TimeMachine Class"
        TM1["_download()"] --> TM2["_preprocess()"]
        TM2 --> TM3["_tokenize()"]
        TM3 --> TM4["build()"]
    end
    
    A -.-> TM1
    B -.-> TM2
    C -.-> TM3
    D -.-> TM4
```

The main components in this pipeline:

1. **Preprocessing**: Cleaning text by removing punctuation and converting to lowercase
2. **Tokenization**: Splitting text into tokens (words or characters)
3. **Vocabulary Building**: Creating a dictionary that maps tokens to indices
4. **Numerical Encoding**: Converting token sequences to numerical sequences

Sources: [chapter_recurrent-neural-networks/text-sequence.md:129-193](chapter_recurrent-neural-networks/text-sequence.md:129-193)

The `Vocab` class plays a central role in vocabulary management:

```python
# Create vocabulary from list of tokens
vocab = Vocab(tokens, min_freq=5, reserved_tokens=['<pad>', '<mask>', '<cls>', '<sep>'])

# Convert tokens to indices
indices = vocab[tokens]

# Convert indices back to tokens
tokens = vocab.to_tokens(indices)
```

Sources: [chapter_recurrent-neural-networks/text-sequence.md:150-182](chapter_recurrent-neural-networks/text-sequence.md:150-182)

### Sequence Models and Language Modeling

Language models estimate the joint probability of a text sequence. They form the foundation of many NLP tasks by learning statistical patterns in language.

```mermaid
flowchart TD
    subgraph "Language Model Types"
        A["Traditional n-gram Models"]
        B["Neural Language Models"]
    end
    
    A --> A1["Unigram P(w)"]
    A --> A2["Bigram P(w|w-1)"]
    A --> A3["Trigram P(w|w-2,w-1)"]
    
    B --> B1["RNN-based"]
    B --> B2["Transformer-based"]
    
    subgraph "Evaluation"
        E1["Cross-entropy Loss"]
        E2["Perplexity"]
    end
    
    B1 --> E1
    B2 --> E1
    E1 --> E2
```

The codebase implements both traditional n-gram models and neural language models. A key metric for evaluating language models is **perplexity**, which is the exponential of the cross-entropy loss.

Sources: [chapter_recurrent-neural-networks/language-model.md:56-125](chapter_recurrent-neural-networks/language-model.md:56-125), [chapter_recurrent-neural-networks/language-model.md:170-216](chapter_recurrent-neural-networks/language-model.md:170-216)

## Recurrent Neural Networks for NLP

RNNs are fundamental neural network architectures for sequential data like text. They maintain hidden states that capture information from previous time steps.

### RNN Architecture

```mermaid
flowchart LR
    subgraph "RNN Cell Structure"
        X["Input x_t"] --> H["Hidden State h_t"]
        H_prev["Previous State h_t-1"] --> H
        H --> Y["Output y_t"]
    end
    
    subgraph "Unrolled Through Time"
        X1["x_1"] --> H1["h_1"] --> Y1["y_1"]
        X2["x_2"] --> H2["h_2"] --> Y2["y_2"]
        X3["x_3"] --> H3["h_3"] --> Y3["y_3"]
        H1 --> H2 --> H3
    end
```

The hidden state update in an RNN is defined as:

```
h_t = φ(x_t·W_xh + h_{t-1}·W_hh + b_h)
```

Where:
- `x_t` is the input at time step t
- `h_t` is the hidden state at time step t
- `W_xh` and `W_hh` are weight matrices
- `b_h` is the bias vector
- `φ` is an activation function

Sources: [chapter_recurrent-neural-networks/rnn.md:84-148](chapter_recurrent-neural-networks/rnn.md:84-148)

### Character-Level Language Model

The codebase implements character-level language models using RNNs, where each token is a single character. The RNN predicts the next character based on the previous characters.

```mermaid
flowchart LR
    subgraph "Character-level Language Model"
        direction LR
        A["Input: 'machin'"] --> B["RNN"]
        B --> C["Output: 'achine'"]
    end
    
    subgraph "Training Process"
        D["Text Sequence"] --> E["Create Input-Target Pairs"]
        E --> F["Train RNN"]
        F --> G["Backpropagation Through Time"]
    end
```

Sources: [chapter_recurrent-neural-networks/rnn.md:204-226](chapter_recurrent-neural-networks/rnn.md:204-226), [chapter_recurrent-neural-networks/bptt.md:11-105](chapter_recurrent-neural-networks/bptt.md:11-105)

### Backpropagation Through Time

Training RNNs uses backpropagation through time (BPTT), which unrolls the RNN and applies backpropagation. Due to long sequences, truncated BPTT is often used.

```mermaid
flowchart TD
    subgraph "Backpropagation Through Time"
        A["Unroll RNN"] --> B["Apply Chain Rule"]
        B --> C["Sum Gradients Across Time Steps"]
        
        D["Challenges"] --> D1["Vanishing Gradients"]
        D --> D2["Exploding Gradients"]
        
        E["Solutions"] --> E1["Truncated BPTT"]
        E --> E2["Gradient Clipping"]
        E --> E3["Better Architectures (LSTM, GRU)"]
    end
```

Sources: [chapter_recurrent-neural-networks/bptt.md:11-105](chapter_recurrent-neural-networks/bptt.md:11-105), [chapter_recurrent-neural-networks/bptt.md:151-238](chapter_recurrent-neural-networks/bptt.md:151-238)

## Advanced Sequence Models: BERT

BERT (Bidirectional Encoder Representations from Transformers) represents a significant advancement in NLP by using bidirectional context and requiring minimal architecture changes for different tasks.

### BERT Architecture and Pretraining

```mermaid
flowchart TD
    subgraph "BERT Architecture"
        direction TB
        Input["Input Embedding"] --> Encoder1["Transformer Encoder Layer 1"]
        Encoder1 --> Encoder2["Transformer Encoder Layer 2"]
        Encoder2 --> Encoder3["..."]
        Encoder3 --> EncoderN["Transformer Encoder Layer N"]
    end
    
    subgraph "Input Representation"
        TokenEmb["Token Embedding"] --> Sum(("+"))
        SegmentEmb["Segment Embedding"] --> Sum
        PosEmb["Position Embedding"] --> Sum
        Sum --> InputRepr["Final Input Representation"]
    end
    
    subgraph "Pretraining Tasks"
        MLM["Masked Language Modeling"]
        NSP["Next Sentence Prediction"]
    end
    
    InputRepr --> Input
    EncoderN --> MLM
    EncoderN --> NSP
```

BERT's input representation combines token embeddings, segment embeddings (to distinguish different sentences), and position embeddings (to maintain sequence order). The model is pretrained using two objectives:

1. **Masked Language Modeling (MLM)**: Predicting randomly masked tokens based on bidirectional context
2. **Next Sentence Prediction (NSP)**: Predicting whether two sentences appear consecutively in the original text

Sources: [chapter_natural-language-processing-pretraining/bert.md:77-105](chapter_natural-language-processing-pretraining/bert.md:77-105), [chapter_natural-language-processing-pretraining/bert.md:129-185](chapter_natural-language-processing-pretraining/bert.md:129-185), [chapter_natural-language-processing-pretraining/bert.md:295-304](chapter_natural-language-processing-pretraining/bert.md:295-304)

The `BERTModel` class integrates the encoder with components for both pretraining tasks:

```python
class BERTModel(nn.Module):
    def __init__(self, vocab_size, num_hiddens, ffn_num_hiddens, num_heads, 
                 num_blks, dropout, max_len=1000):
        # Initialize encoder, hidden layer, MLM, and NSP components
        
    def forward(self, tokens, segments, valid_lens=None, pred_positions=None):
        # Process input through the encoder
        # Apply MLM and NSP components
        # Return encoded representations and predictions
```

Sources: [chapter_natural-language-processing-pretraining/bert.md:532-594](chapter_natural-language-processing-pretraining/bert.md:532-594)

### Pretraining Dataset Preparation

Preparing data for BERT pretraining involves generating examples for both MLM and NSP tasks:

```mermaid
flowchart LR
    subgraph "BERT Pretraining Data Pipeline"
        A["Raw Text Corpus"] --> B["Split into Paragraphs"]
        B --> C["Generate NSP Examples"]
        C --> D["Generate MLM Examples"]
        D --> E["Pad Sequences"]
        E --> F["Create DataLoader"]
    end
    
    subgraph "MLM Task"
        M1["Select 15% of Tokens"] --> M2["Replace with [MASK] (80%)"]
        M2 --> M3["Replace with Random Token (10%)"]
        M3 --> M4["Keep Original (10%)"]
    end
    
    subgraph "NSP Task"
        N1["50% Consecutive Sentences"] --> N2["IsNext=True"]
        N1 --> N3["50% Random Sentences"] --> N4["IsNext=False"]
    end
```

The `_WikiTextDataset` class handles the dataset creation process for BERT pretraining:

```python
class _WikiTextDataset(torch.utils.data.Dataset):
    def __init__(self, paragraphs, max_len):
        # Process paragraphs into tokens
        # Build vocabulary
        # Generate NSP examples
        # Generate MLM examples
        # Pad inputs
        
    def __getitem__(self, idx):
        # Return preprocessed examples
```

Sources: [chapter_natural-language-processing-pretraining/bert-dataset.md:66-166](chapter_natural-language-processing-pretraining/bert-dataset.md:66-166), [chapter_natural-language-processing-pretraining/bert-dataset.md:195-354](chapter_natural-language-processing-pretraining/bert-dataset.md:195-354)

## Fine-tuning BERT for Downstream Tasks

BERT can be fine-tuned for various NLP applications with minimal architecture changes, typically by adding a few task-specific layers.

### Task Categories

```mermaid
flowchart TD
    subgraph "BERT Fine-tuning Applications"
        BERT["Pretrained BERT"] --> SeqLevel["Sequence-level Tasks"]
        BERT --> TokenLevel["Token-level Tasks"]
        
        SeqLevel --> SingleText["Single Text Classification"]
        SeqLevel --> TextPair["Text Pair Classification/Regression"]
        
        TokenLevel --> Tagging["Text Tagging"]
        TokenLevel --> QA["Question Answering"]
    end
    
    subgraph "Code Implementation"
        BF["BERTClassifier"] --> BF1["encoder"]
        BF --> BF2["hidden"]
        BF --> BF3["output"]
    end
    
    BERT -.-> BF1
```

Sources: [chapter_natural-language-processing-applications/finetuning-bert.md:27-45](chapter_natural-language-processing-applications/finetuning-bert.md:27-45)

### Sequence-Level Applications

For sequence-level classification tasks (e.g., sentiment analysis, natural language inference), the BERT representation of the `[CLS]` token is passed through a classifier:

```mermaid
flowchart LR
    subgraph "Single Text Classification"
        A1["Input: [CLS] text [SEP]"] --> B1["BERT"]
        B1 --> C1["[CLS] Representation"] --> D1["Classifier"] --> E1["Output Label"]
    end
    
    subgraph "Text Pair Classification"
        A2["Input: [CLS] text1 [SEP] text2 [SEP]"] --> B2["BERT"]
        B2 --> C2["[CLS] Representation"] --> D2["Classifier"] --> E2["Output Label"]
    end
```

Sources: [chapter_natural-language-processing-applications/finetuning-bert.md:46-102](chapter_natural-language-processing-applications/finetuning-bert.md:46-102)

### Token-Level Applications

For token-level tasks (e.g., named entity recognition, part-of-speech tagging), the BERT representations of each token are used:

```mermaid
flowchart LR
    subgraph "Text Tagging"
        A1["Input: [CLS] token1 token2... [SEP]"] --> B1["BERT"]
        B1 --> C1["Token Representations"] --> D1["Classifier (shared)"] --> E1["Token Labels"]
    end
    
    subgraph "Question Answering"
        A2["Input: [CLS] question [SEP] passage [SEP]"] --> B2["BERT"]
        B2 --> C2["Token Representations"] 
        C2 --> D2a["Start Classifier"] --> E2a["Start Position"]
        C2 --> D2b["End Classifier"] --> E2b["End Position"]
    end
```

Sources: [chapter_natural-language-processing-applications/finetuning-bert.md:104-166](chapter_natural-language-processing-applications/finetuning-bert.md:104-166)

### Fine-tuning Process

```mermaid
flowchart TD
    subgraph "BERT Fine-tuning Process"
        A["Load Pretrained BERT Model"] --> B["Add Task-specific Layers"]
        B --> C["Prepare Task-specific Dataset"]
        C --> D["Train Model"]
        D --> E["Evaluate on Test Set"]
    end
    
    subgraph "Implementation Classes"
        I1["BERTClassifier"] --> I2["SNLIBERTDataset"]
        I2 --> I3["load_pretrained_model()"]
    end
    
    B -.-> I1
    C -.-> I2
    A -.-> I3
```

The fine-tuning process for natural language inference using BERT:

```python
# Load pretrained BERT
bert, vocab = load_pretrained_model('bert.small', ...)

# Create classifier model
net = BERTClassifier(bert)

# Prepare dataset
train_set = SNLIBERTDataset(d2l.read_snli(data_dir, True), max_len, vocab)
train_iter = torch.utils.data.DataLoader(train_set, batch_size, shuffle=True)

# Train model
trainer = torch.optim.Adam(net.parameters(), lr=lr)
loss = nn.CrossEntropyLoss(reduction='none')
d2l.train_ch13(net, train_iter, test_iter, loss, trainer, num_epochs, devices)
```

Sources: [chapter_natural-language-processing-applications/natural-language-inference-bert.md:45-145](chapter_natural-language-processing-applications/natural-language-inference-bert.md:45-145), [chapter_natural-language-processing-applications/natural-language-inference-bert.md:296-381](chapter_natural-language-processing-applications/natural-language-inference-bert.md:296-381)

## Applications

### Natural Language Inference

Natural language inference (NLI) determines the relationship between a premise and hypothesis: entailment, contradiction, or neutral.

```mermaid
flowchart TD
    subgraph "NLI with BERT"
        A["Premise & Hypothesis"] --> B["Format: [CLS] premise [SEP] hypothesis [SEP]"]
        B --> C["BERT Encoding"]
        C --> D["MLP Classifier"]
        D --> E["Entailment/Contradiction/Neutral"]
    end
    
    subgraph "Implementation Components"
        I1["SNLIBERTDataset"] --> I2["BERTClassifier"]
        I2 --> I3["train_ch13()"]
    end
```

The `BERTClassifier` class for NLI:

```python
class BERTClassifier(nn.Module):
    def __init__(self, bert):
        super(BERTClassifier, self).__init__()
        self.encoder = bert.encoder
        self.hidden = bert.hidden
        self.output = nn.LazyLinear(3)  # 3 classes for NLI

    def forward(self, inputs):
        tokens_X, segments_X, valid_lens_x = inputs
        encoded_X = self.encoder(tokens_X, segments_X, valid_lens_x)
        return self.output(self.hidden(encoded_X[:, 0, :]))
```

Sources: [chapter_natural-language-processing-applications/natural-language-inference-bert.md:296-324](chapter_natural-language-processing-applications/natural-language-inference-bert.md:296-324)

### Sentiment Analysis and Other Applications

The framework supports various other applications, including:

1. **Sentiment Analysis**: Determining the sentiment (positive, negative, neutral) of text
2. **Text Tagging**: Part-of-speech tagging, named entity recognition
3. **Question Answering**: Extracting answers from passages based on questions

Each application uses a similar approach of adapting the pretrained BERT model with task-specific layers.

Sources: [chapter_natural-language-processing-applications/finetuning-bert.md:46-70](chapter_natural-language-processing-applications/finetuning-bert.md:46-70), [chapter_natural-language-processing-applications/finetuning-bert.md:104-135](chapter_natural-language-processing-applications/finetuning-bert.md:104-135), [chapter_natural-language-processing-applications/finetuning-bert.md:130-179](chapter_natural-language-processing-applications/finetuning-bert.md:130-179)

## Summary

The Natural Language Processing system in this codebase provides a comprehensive framework for working with text data:

1. **Text Preprocessing**: Tokenization, vocabulary building, sequence creation
2. **Language Modeling**: Both statistical and neural approaches
3. **Model Architectures**: RNNs, CNNs, and Transformer-based models (BERT)
4. **Pretraining Methods**: MLM and NSP for context-sensitive representations
5. **Fine-tuning Techniques**: Adapting pretrained models for various downstream tasks
6. **Applications**: Sentiment analysis, natural language inference, text tagging, question answering

This framework strikes a balance between educational clarity and practical implementation, making it suitable for both learning NLP concepts and building real applications.

---

