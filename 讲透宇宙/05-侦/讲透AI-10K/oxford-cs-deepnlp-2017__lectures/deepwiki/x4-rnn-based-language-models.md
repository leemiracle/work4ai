<!-- source: DeepWiki mcp.deepwiki.com · repo oxford-cs-deepnlp-2017/lectures · extra page RNN-based Language Models · fetched 2026-11-19 -->

# RNN-based Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lecture 3 - Language Modelling and RNNs Part 1.pdf](Lecture 3 - Language Modelling and RNNs Part 1.pdf)

</details>



## Purpose and Scope

This document describes Recurrent Neural Network (RNN) based language models as implemented in the Oxford CS Deep NLP 2017 course materials. RNN-based language models represent a neural approach to modeling language probability distributions by leveraging recurrent architectures to capture sequential dependencies in text. This page focuses specifically on the fundamental RNN architecture for language modeling; for information about more advanced RNN variants like LSTMs and GRUs, see [Advanced RNN Architectures](#3.2.2).

## Fundamentals of Language Models

Language models compute the probability of a sequence of words (or tokens) by modeling the probability distribution of the next word given the previous context:

P(w₁, w₂, ..., wₙ) = P(w₁) × P(w₂|w₁) × P(w₃|w₁,w₂) × ... × P(wₙ|w₁,...,wₙ₋₁)

Traditional n-gram models limit the context to a fixed window of n-1 previous words, while RNN-based approaches can theoretically model unlimited context length.

```mermaid
flowchart LR
    A["Traditional Models"] --> B["N-gram Models"]
    A --> C["Neural Models"]
    C --> D["Feedforward LMs"]
    C --> E["RNN-based LMs"]
    E --> F["Basic RNN LMs"]
    E --> G["Advanced Architectures"]
    G --> H["LSTM LMs"]
    G --> I["GRU LMs"]
```

## RNN Architecture for Language Modeling

RNN-based language models process sequences one token at a time while maintaining a hidden state that captures information from all previously seen tokens.

```mermaid
flowchart TD
    subgraph "Basic RNN Cell Structure"
        W1["Input-to-Hidden\nWeights"] --> H["Hidden Layer"]
        W2["Hidden-to-Hidden\nWeights"] --> H
        H --> W3["Hidden-to-Output\nWeights"]
        W3 --> O["Output Layer"]
    end
```

The RNN unfolds in time, with each step processing a new input token:

```mermaid
flowchart LR
    X1["x₁"] --> H1["h₁"]
    H0["h₀\n(initial state)"] --> H1
    H1 --> Y1["y₁"]
    H1 --> H2["h₂"]
    X2["x₂"] --> H2
    H2 --> Y2["y₂"]
    H2 --> H3["h₃"]
    X3["x₃"] --> H3
    H3 --> Y3["y₃"]
    H3 --> Hn["..."]
    Xn["..."] --> Hn
    Hn --> Yn["..."]

    classDef input fill:white;
    classDef hidden fill:white;
    classDef output fill:white;
    
    class X1,X2,X3,Xn input;
    class H0,H1,H2,H3,Hn hidden;
    class Y1,Y2,Y3,Yn output;
```

## Mathematical Formulation

The basic RNN-based language model computes:

1. Hidden state: h_t = tanh(W_hx · x_t + W_hh · h_{t-1} + b_h)
2. Output: y_t = softmax(W_hy · h_t + b_y)

Where:
- x_t: input word embedding at time t
- h_t: hidden state at time t
- y_t: probability distribution over vocabulary for next word
- W_hx, W_hh, W_hy: weight matrices
- b_h, b_y: bias vectors

## Training RNN Language Models

RNN language models are typically trained using the following approach:

```mermaid
flowchart TD
    A["Input Sequence"] --> B["Embed Words"]
    B --> C["Feed Through RNN"]
    C --> D["Predict Next Word"]
    D --> E["Calculate Loss\n(Cross-Entropy)"]
    E --> F["Backpropagate\nThrough Time"]
    F --> G["Update Parameters"]
    G --> C
```

### Training Procedure

1. **Data preparation**: Tokenize text and convert to word indices
2. **Batch creation**: Create batches of sequence data with targets shifted by one position
3. **Forward pass**: Run input through the RNN and compute probabilities
4. **Loss computation**: Calculate cross-entropy loss between predictions and targets
5. **Backward pass**: Backpropagate through time (BPTT)
6. **Parameter update**: Apply gradients using an optimizer like Adam or SGD

### Common Challenges

- **Vanishing/exploding gradients**: The basic RNN architecture struggles with long sequences due to gradient issues
- **Handling unknown words**: Strategies include UNK tokens and vocabulary truncation
- **Overfitting**: Mitigated through dropout, weight decay, and early stopping

## Implementation Considerations

### Vocabulary Management

Language models require vocabulary management for efficient computation:

| Component | Description |
|-----------|-------------|
| Vocabulary Size | Typically limited to ~10k-50k most frequent words |
| Word Embedding | Dense vector representations of vocabulary items |
| Special Tokens | `<unk>` for unknown words, `<eos>` for end of sentence |
| Tokenization | Word, subword, or character-level splits |

### Batching and Sequence Processing

RNNs can be batched for efficient computation:

```mermaid
flowchart TD
    subgraph "Batched RNN Processing"
        A["Sequence Batch\n[batch_size × seq_length]"] --> B["Word Embedding\n[batch_size × seq_length × embed_dim]"]
        B --> C["RNN\n[batch_size × hidden_size]"]
        C --> D["Output Layer\n[batch_size × vocab_size]"]
    end
```

## Applications of RNN Language Models

RNN-based language models serve as a foundation for many NLP tasks:

```mermaid
flowchart TD
    A["RNN Language Model"] --> B["Text Generation"]
    A --> C["Machine Translation"]
    A --> D["Speech Recognition"]
    A --> E["Text Classification"]
    A --> F["Dialog Systems"]
    A --> G["Text Completion"]
```

### Text Generation

To generate text with an RNN language model:
1. Start with an initial context (e.g., a few seed words)
2. Feed the context through the model to get probability distribution for next word
3. Sample from this distribution (or take argmax for deterministic generation)
4. Add the generated word to context and repeat from step 2

## Limitations and Extensions

The basic RNN language model has several limitations:

1. **Limited context memory**: Basic RNNs struggle to retain information over long sequences
2. **Training difficulties**: Vanishing/exploding gradient problems
3. **Unidirectional context**: Only considers left context (previous words)

These limitations are addressed in [Advanced RNN Architectures](#3.2.2) through models like LSTM and GRU, as well as bidirectional and attention-based approaches.

## Evaluation Metrics

RNN language models are typically evaluated using:

1. **Perplexity**: exp(average negative log-likelihood per token)
2. **Word Error Rate**: For speech recognition and related tasks
3. **BLEU/ROUGE scores**: For generation tasks

Lower perplexity indicates a better language model that assigns higher probability to the observed test data.

## Conclusion

RNN-based language models represent a fundamental approach to neural language modeling that captures sequential dependencies in text. While the basic RNN architecture has limitations, it establishes the foundation for more advanced models covered in subsequent sections. These models have significantly advanced the state of NLP by improving performance on tasks ranging from speech recognition to text generation.

---

