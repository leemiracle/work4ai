<!-- source: DeepWiki mcp.deepwiki.com · repo wdndev/llm_interview_note · page 4 LLM Architecture · fetched 2026-11-19 -->

# LLM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_sidebar.md](_sidebar.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Large Language Model (LLM) architectures, focusing on the fundamental designs and components that power modern LLMs. It covers the Transformer architecture, attention mechanisms, positional encoding, layer normalization, and various model architectures including decoder-only models like LLaMA and ChatGLM, encoder-only models like BERT, and specialized architectures like Mixture of Experts (MoE).

For information about specific implementations of these architectures, see [Popular LLM Architectures](#4.2). For details on inference optimization and deployment of these architectures, see [Inference Optimization](#6).

Sources: [README.md:34-45](), [_sidebar.md:21-45]()

## 1. Transformer Architecture Overview

The Transformer architecture, introduced in the "Attention is All You Need" paper, forms the foundation of all modern LLMs. Unlike previous sequence models like RNNs and LSTMs, Transformers process the entire sequence simultaneously through self-attention mechanisms, enabling more efficient parallel computation and better handling of long-range dependencies.

### Transformer Architecture Diagram

```mermaid
flowchart TD
    subgraph "Transformer"
        Input["Input Tokens"] --> Embedding["Token Embedding"]
        Embedding --> PosEnc["Positional Encoding"]
        
        subgraph "Encoder"
            PosEnc --> EncoderBlock["Encoder Blocks (N×)"]
            EncoderBlock --> EncoderOut["Encoder Output"]
            
            subgraph "Encoder Block"
                EA["Self-Attention"] --> EAdd1["Add & Norm"]
                EAdd1 --> EFF["Feed Forward"]
                EFF --> EAdd2["Add & Norm"]
            end
        end
        
        subgraph "Decoder"
            DecoderIn["Decoder Input"] --> DecoderBlock["Decoder Blocks (N×)"]
            EncoderOut --> DecoderBlock
            DecoderBlock --> DecoderOut["Decoder Output"]
            DecoderOut --> Linear["Linear Layer"]
            Linear --> Softmax["Softmax"]
            Softmax --> Output["Output Probabilities"]
            
            subgraph "Decoder Block"
                MaskedA["Masked Self-Attention"] --> DAdd1["Add & Norm"]
                DAdd1 --> CrossA["Cross-Attention"]
                CrossA --> DAdd2["Add & Norm"]
                DAdd2 --> DFF["Feed Forward"]
                DFF --> DAdd3["Add & Norm"]
            end
        end
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The original Transformer model features both encoder and decoder components. Modern LLMs typically use either encoder-only (like BERT) or decoder-only (like GPT, LLaMA) architectures, simplifying the design while maintaining effectiveness for specific tasks.

Sources: [_sidebar.md:22-28](), [README.md:55-63]()

## 2. Core Components

### 2.1 Attention Mechanisms

Attention is the key innovation in Transformer models, allowing the model to focus on relevant parts of the input sequence when producing each element of the output.

#### Types of Attention Mechanisms

```mermaid
flowchart TD
    subgraph "Attention Mechanisms"
        SelfA["Self-Attention"] --> MHA["Multi-Head Attention (MHA)"]
        SelfA --> MQA["Multi-Query Attention (MQA)"]
        SelfA --> GQA["Grouped-Query Attention (GQA)"]
        
        CrossA["Cross-Attention"]
        
        subgraph "Self-Attention Process"
            Query["Query (Q)"]
            Key["Key (K)"]
            Value["Value (V)"]
            Query & Key --> QKT["Q·Kᵀ"]
            QKT --> Scale["Scale (÷√d_k)"]
            Scale --> Mask["Optional Masking"]
            Mask --> Softmax["Softmax"]
            Softmax & Value --> WeightedSum["Weighted Sum"]
            WeightedSum --> AttentionOutput["Attention Output"]
        end
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Multi-Head Attention (MHA) projects queries, keys, and values into multiple heads, allowing the model to attend to information from different representation subspaces. Multi-Query Attention (MQA) and Grouped-Query Attention (GQA) are optimizations that reduce memory requirements during inference by sharing keys and values across attention heads.

The attention calculation can be expressed as:

$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V
$$

Where:
- Q, K, V are query, key, and value matrices
- d_k is the dimension of keys
- The scaling factor prevents extremely small gradients

Sources: [_sidebar.md:29-30](), [README.md:63-64]()

### 2.2 Layer Normalization

Layer normalization is an essential component that stabilizes the learning process by normalizing the inputs across the feature dimension. In Transformers, it's typically applied after the attention and feed-forward sublayers:

$$
\text{LayerNorm}(x) = \gamma \cdot \frac{x - \mu}{\sqrt{\sigma^2 + \epsilon}} + \beta
$$

Where:
- μ and σ are the mean and standard deviation of the input
- γ and β are learnable parameters
- ε is a small constant for numerical stability

Sources: [_sidebar.md:24](), [README.md:58]()

### 2.3 Positional Encoding

Since Transformers process all tokens simultaneously, they lack inherent understanding of token position. Positional encodings solve this by adding position information to each token's embedding:

```mermaid
flowchart LR
    subgraph "Positional Encoding"
        direction TB
        TokenEmb["Token Embeddings"] --> Add["+ Add"]
        PosEnc["Positional Encodings"] --> Add
        Add --> Output["Enhanced Embeddings"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The original Transformer used sinusoidal positional encodings:

$$
PE_{(pos,2i)} = \sin(pos/10000^{2i/d_{model}})
$$

$$
PE_{(pos,2i+1)} = \cos(pos/10000^{2i/d_{model}})
$$

Where:
- pos is the position
- i is the dimension
- d_model is the embedding dimension

Modern LLMs often use learned positional embeddings or relative positional encodings instead of fixed sinusoidal encodings.

Sources: [_sidebar.md:25](), [README.md:59]()

### 2.4 Feed-Forward Networks

Each block in a Transformer contains a feed-forward network (FFN) that processes each position independently:

$$
\text{FFN}(x) = \max(0, xW_1 + b_1)W_2 + b_2
$$

This is typically implemented as two linear transformations with a ReLU activation in between, and is sometimes referred to as a position-wise feed-forward network.

### 2.5 Tokenization

Tokenization is the process of converting raw text into tokens that can be processed by the model:

```mermaid
flowchart LR
    subgraph "Tokenization Process"
        Text["Raw Text"] --> Tokenizer["Tokenizer"]
        Tokenizer --> Tokens["Token IDs"]
        Tokens --> Embedding["Token Embeddings"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Modern LLMs typically use subword tokenization methods like BPE (Byte-Pair Encoding), WordPiece, or SentencePiece. These methods break down words into subword units, allowing the model to handle out-of-vocabulary words effectively.

Sources: [_sidebar.md:26](), [README.md:60]()

## 3. LLM Architecture Types

### 3.1 Architecture Taxonomy

LLM architectures can be categorized based on which parts of the Transformer they utilize:

```mermaid
flowchart TD
    subgraph "LLM Architecture Types"
        Transformer["Transformer Architecture"] --> EncoderOnly["Encoder-Only Models"]
        Transformer --> DecoderOnly["Decoder-Only Models"]
        Transformer --> EncoderDecoder["Encoder-Decoder Models"]
        
        EncoderOnly --> BERT["BERT"]
        EncoderOnly --> RoBERTa["RoBERTa"]
        
        DecoderOnly --> GPT["GPT Family"]
        DecoderOnly --> LLaMA["LLaMA Series"]
        DecoderOnly --> ChatGLM["ChatGLM Series"]
        
        EncoderDecoder --> T5["T5"]
        EncoderDecoder --> BART["BART"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

#### Encoder-Only (BERT-like)
- Utilizes only the encoder portion of the Transformer
- Bidirectional attention (can see full context)
- Primarily used for understanding tasks (classification, NER, etc.)
- Examples: BERT, RoBERTa, DeBERTa

#### Decoder-Only (GPT-like)
- Utilizes only the decoder portion of the Transformer
- Unidirectional attention (can only see past tokens)
- Used for text generation and completion
- Examples: GPT family, LLaMA, ChatGLM

#### Encoder-Decoder
- Utilizes both encoder and decoder
- Good for sequence-to-sequence tasks
- Examples: T5, BART

Sources: [_sidebar.md:33-36](), [README.md:67-75]()

### 3.2 Decoder-Only Architecture Deep Dive

Most modern LLMs use decoder-only architectures. Here's how a typical decoder-only model is structured:

```mermaid
flowchart TD
    subgraph "Decoder-Only LLM (e.g., LLaMA, ChatGLM)"
        Input["Input Tokens"] --> Embedding["Token Embedding"]
        Embedding --> PosEmb["+ Positional Embedding"]
        
        PosEmb --> Blocks["Transformer Decoder Blocks (N×)"]
        
        subgraph "Decoder Block"
            Attn["Self-Attention (Masked)"] --> ResAttn["+ Residual"]
            ResAttn --> LN1["Layer Normalization"]
            LN1 --> FFN["Feed-Forward Network"]
            FFN --> ResFFN["+ Residual"]
            ResFFN --> LN2["Layer Normalization"]
        end
        
        Blocks --> FinalLN["Final Layer Normalization"]
        FinalLN --> LMHead["Language Model Head"]
        LMHead --> Probs["Token Probabilities"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key characteristics of decoder-only architectures:
- Causal/masked attention (each token can only attend to previous tokens)
- Residual connections around each sublayer
- Layer normalization
- Final feed-forward layer that projects to vocabulary size (LM head)

Sources: [_sidebar.md:37-41](), [README.md:72-75]()

### 3.3 BERT Architecture

BERT (Bidirectional Encoder Representations from Transformers) is an encoder-only architecture:

```mermaid
flowchart TD
    subgraph "BERT Architecture"
        Input["Input Tokens"] --> WordEmb["Word Embeddings"]
        WordEmb --> SegEmb["+ Segment Embeddings"]
        SegEmb --> PosEmb["+ Position Embeddings"]
        
        PosEmb --> Blocks["Transformer Encoder Blocks (N×)"]
        
        subgraph "Encoder Block"
            MHA["Multi-Head Self-Attention"] --> ResMHA["+ Residual"]
            ResMHA --> LN1["Layer Normalization"]
            LN1 --> FFN["Feed-Forward Network"]
            FFN --> ResFFN["+ Residual"]
            ResFFN --> LN2["Layer Normalization"]
        end
        
        Blocks --> FinalRep["Final Representations"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key characteristics of BERT:
- Bidirectional attention (can see full context)
- Pre-trained using Masked Language Modeling (MLM) and Next Sentence Prediction (NSP)
- Uses special tokens ([CLS], [SEP]) for specific purposes
- Has segment embeddings to handle sentence pairs

Sources: [_sidebar.md:33-36](), [README.md:68]()

## 4. Popular LLM Architectures

### 4.1 LLaMA Series

The LLaMA (Large Language Model Meta AI) series represents a family of open-source LLMs developed by Meta:

| Model | Parameters | Context Length | Key Features |
|-------|------------|---------------|--------------|
| LLaMA | 7B-65B | 2048 | RMSNorm, SwiGLU activations, Rotary Positional Embeddings |
| LLaMA 2 | 7B-70B | 4096 | Improved training data, longer context, grouped-query attention |
| LLaMA 3 | 8B-70B | 8192 | New tokenizer, increased context, improved performance |

Key architectural innovations in LLaMA:
- Pre-normalization using RMSNorm
- SwiGLU activation function instead of ReLU
- Rotary positional embeddings (RoPE) instead of absolute positions
- Efficient attention implementations (GQA in LLaMA 2)

Sources: [_sidebar.md:37-41](), [README.md:72-75]()

### 4.2 ChatGLM Series

ChatGLM is a series of bilingual (Chinese-English) LLMs developed by Tsinghua University and Zhipu AI:

| Model | Parameters | Context Length | Key Features |
|-------|------------|---------------|--------------|
| ChatGLM | 6B | 2048 | Bilingual, GLM architecture |
| ChatGLM2 | 6B | 32K | Int4 quantization support, longer context |
| ChatGLM3 | 6B-130B | 128K | Tool use capabilities, multi-turn dialogue |

Key architectural elements:
- Based on General Language Model (GLM) architecture
- Combines advantages of both autoregressive and autoencoding models
- Uses multi-query attention for efficient inference
- Employs pre-normalization design

Sources: [_sidebar.md:38](), [README.md:73]()

## 5. Mixture of Experts (MoE)

Mixture of Experts (MoE) is an architectural approach that significantly increases model capacity without proportionally increasing computational cost:

```mermaid
flowchart TD
    subgraph "Mixture of Experts Architecture"
        Input["Input"] --> Router["Router Network"]
        Router --> Expert1["Expert 1"]
        Router --> Expert2["Expert 2"]
        Router --> ExpertN["Expert N"]
        
        Expert1 --> Combiner["Output Combiner"]
        Expert2 --> Combiner
        ExpertN --> Combiner
        Combiner --> Output["Output"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

In LLMs, MoE typically replaces the feed-forward networks in Transformer blocks with a router that selects one or more "expert" feed-forward networks for each token:

```mermaid
flowchart LR
    subgraph "Standard Transformer Block"
        SAttention["Self-Attention"] --> LayerNorm1["Layer Norm"]
        LayerNorm1 --> FFN["Feed-Forward Network"]
        FFN --> LayerNorm2["Layer Norm"]
    end
    
    subgraph "MoE Transformer Block"
        MoEAttention["Self-Attention"] --> MoELayerNorm1["Layer Norm"]
        MoELayerNorm1 --> Router["Expert Router"]
        
        Router --> Expert1["Expert FFN 1"]
        Router --> Expert2["Expert FFN 2"]
        Router --> ExpertK["Expert FFN K"]
        
        Expert1 & Expert2 & ExpertK --> Weighted["Weighted Combination"]
        Weighted --> MoELayerNorm2["Layer Norm"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### 5.1 Switch Transformers

Switch Transformers are a popular implementation of MoE in LLMs:
- Employ a "switch" routing mechanism that selects a single expert per token
- Use a load balancing loss to ensure even distribution of tokens across experts
- Significantly reduce training cost while maintaining or improving performance

Key advantages of MoE architectures:
- Increased parameter count without proportional computation increase
- Specialized experts that can handle different types of inputs
- Improved performance on diverse tasks

Sources: [_sidebar.md:42-45](), [README.md:76-79]()

## 6. Decoding Strategies

Decoding strategies determine how the model generates text during inference:

```mermaid
flowchart TD
    subgraph "Decoding Strategies"
        Input["Input Prompt"] --> Model["LLM"]
        Model --> Logits["Output Logits"]
        
        Logits --> Greedy["Greedy Decoding"]
        Logits --> Beam["Beam Search"]
        Logits --> Sampling["Sampling Methods"]
        
        Sampling --> TopK["Top-K Sampling"]
        Sampling --> TopP["Top-P/Nucleus Sampling"]
        Sampling --> Temp["Temperature Sampling"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

| Strategy | Description | Trade-offs |
|----------|-------------|------------|
| Greedy | Select the most probable token at each step | Deterministic, but often repetitive |
| Beam Search | Keep track of k most likely sequences | Better quality but slower, still deterministic |
| Top-K | Sample from k most probable tokens | Controllable randomness, avoids unlikely tokens |
| Top-P/Nucleus | Sample from smallest set of tokens whose cumulative probability exceeds p | Adaptive, works well across contexts |
| Temperature | Controls randomness of distribution (T→0: deterministic, T→∞: uniform) | Simple way to adjust creativity vs. coherence |

These strategies are typically combined (e.g., Top-K + Temperature) to achieve the desired generation behavior.

Sources: [_sidebar.md:31-32](), [README.md:65-66]()

## Conclusion

LLM architectures have evolved significantly since the introduction of the Transformer model, with innovations in attention mechanisms, positional encoding, normalization techniques, and overall architecture design. Modern LLMs predominantly use decoder-only architectures (LLaMA, ChatGLM) for generative tasks, with specialized variants like Mixture of Experts (MoE) enabling even larger and more capable models.

The architectural choices made in LLM design directly impact model capabilities, efficiency, and scalability. Understanding these architectural components is essential for developing, fine-tuning, and deploying LLMs effectively.

For more detailed information on specific implementations, refer to the dedicated pages for [LLaMA Series](#4.2), [ChatGLM Series](#4.2), and [MoE](#4.3).

Sources: [README.md:55-79](), [_sidebar.md:21-45]()

---

