<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-techreport · page 2 Model Architecture · fetched 2026-11-22 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM.pdf](InternLM.pdf)
- [README.md](README.md)

</details>



This page describes the technical architecture of InternLM, a 104B parameter multilingual large language model. For information about how the model was trained, see [Training Methodology](#3) and for details on performance evaluation, see [Evaluation Framework](#4).

## Purpose and Scope

This document outlines the architectural design of InternLM, focusing on its transformer-based structure, component organization, and design decisions that enable its capabilities across diverse tasks. The architecture described here provides the foundation for InternLM's strengths in knowledge understanding, reading comprehension, mathematics, and coding, with particular emphasis on Chinese language processing.

## High-Level Architecture Overview

InternLM is a decoder-only transformer language model with 104 billion parameters. According to the technical documentation, it was pre-trained on a large corpus with 1.6T tokens using a multi-phase progressive process, followed by fine-tuning to align with human preferences.

### Core Architecture Diagram

```mermaid
flowchart TD
    input["Input Text"] --> tokenizer["Tokenizer"]
    tokenizer --> embeddings["TokenEmbeddings"]
    embeddings --> pos["PositionalEncoding"]
    pos --> decoder_stack["TransformerDecoderStack"]
    decoder_stack --> norm["FinalLayerNorm"]
    norm --> lm_head["LMHead"]
    lm_head --> output["Output Probabilities"]
    
    subgraph "TransformerDecoderBlock"
        block_in["Input"] --> ln1["LayerNorm1"]
        ln1 --> self_attn["SelfAttention"]
        block_in --> res1["ResidualConnection"]
        self_attn --> res1
        res1 --> ln2["LayerNorm2"]
        ln2 --> ffn["FeedForwardNetwork"]
        res1 --> res2["ResidualConnection"]
        ffn --> res2
        res2 --> block_out["Output"]
    end
```

Sources: README.md

## Model Scale and Parameters

InternLM features 104 billion parameters, positioning it between models like LLaMA (65B) and GPT-3 (175B). The parameters are likely distributed as follows:

| Component | Parameter Formula | Approximate Count | Percentage |
|-----------|-------------------|-------------------|------------|
| Token Embeddings | vocab_size × hidden_dim | ~2-3B | ~2-3% |
| Self-Attention | num_layers × 4 × hidden_dim² | ~30-40B | ~30-40% |
| Feed-Forward | num_layers × 2 × hidden_dim × ffn_dim | ~55-65B | ~55-65% |
| Layer Normalization | num_layers × 4 × hidden_dim | ~0.1-0.5B | <1% |
| LM Head | hidden_dim × vocab_size | ~2-3B | ~2-3% |

Sources: README.md

## Transformer Block Architecture

### Self-Attention Mechanism

The self-attention mechanism allows the model to weigh the importance of different tokens in the input sequence:

```mermaid
flowchart LR
    hidden["Hidden States"] --> qproj["QueryProjection"]
    hidden --> kproj["KeyProjection"]
    hidden --> vproj["ValueProjection"]
    
    qproj --> q["Queries"]
    kproj --> k["Keys"]
    vproj --> v["Values"]
    
    q --> scores["AttentionScores (Q·K^T/√d)"]
    k --> scores
    scores --> mask["AttentionMask (Causal)"]
    mask --> probs["AttentionProbabilities (softmax)"]
    probs --> weighted["WeightedValues"]
    v --> weighted
    weighted --> output_proj["OutputProjection"]
    output_proj --> attn_output["AttentionOutput"]
```

Sources: README.md

### Feed-Forward Network (FFN)

Each transformer block contains a feed-forward network that processes each position independently:

```mermaid
flowchart LR
    input["Hidden States"] --> fc1["FC1 (hidden_dim → ffn_dim)"]
    fc1 --> activation["ActivationFunction (GELU/SwiGLU)"]
    activation --> fc2["FC2 (ffn_dim → hidden_dim)"]
    fc2 --> output["Processed States"]
```

Sources: README.md

## Model Processing Pipeline

The following sequence diagram illustrates how text flows through the InternLM architecture:

```mermaid
sequenceDiagram
    participant Input as "Input Text"
    participant Tokenizer as "Tokenizer"
    participant Embeddings as "TokenEmbeddings"
    participant PosEnc as "PositionalEncoding"
    participant Blocks as "TransformerBlocks"
    participant LMHead as "LMHead"
    participant Output as "Output Probabilities"
    
    Input->>Tokenizer: Raw text input
    Tokenizer->>Embeddings: Token IDs
    Embeddings->>PosEnc: Embedded vectors
    PosEnc->>Blocks: Position-encoded vectors
    
    loop For each transformer block
        Blocks->>Blocks: Self-attention processing
        Blocks->>Blocks: Feed-forward processing
    end
    
    Blocks->>LMHead: Final hidden states
    LMHead->>Output: Next token probabilities
```

Sources: README.md

## Architecture for Multilingual Support

InternLM is designed with strong multilingual capabilities, with particular emphasis on Chinese language understanding. As stated in the README, the model "demonstrates excellent capability of understanding Chinese language and Chinese culture." This is likely achieved through:

1. A tokenizer optimized for both English and Chinese character sets
2. A robust embedding space that captures semantic relationships across languages
3. Architectural design choices that handle the unique characteristics of different languages
4. Training on a diverse multilingual corpus

Sources: README.md:13

## Progressive Model Architecture

The README mentions that InternLM was trained using a "multi-phase progressive process." This suggests an architectural approach that might involve:

```mermaid
flowchart LR
    initial["InitialPhaseModel"] --> intermediate["IntermediatePhaseModel"]
    intermediate --> final["FinalModel (104B)"]
    final --> aligned["AlignedModel"]
```

This progressive scaling approach likely helped in achieving the model's strong performance across various tasks.

Sources: README.md:13

## Model Capabilities from Architecture

InternLM's architecture enables strong performance across diverse tasks, as demonstrated by its results on various benchmarks mentioned in the README:

1. **Comprehensive Exams**: MMLU, AGIEval, C-Eval, and GAOKAO-Bench
2. **Knowledge QA**: TriviaQA and NaturalQuestions
3. **Reading Comprehension**: RACE
4. **Chinese Understanding**: CLUE and FewCLUE
5. **Mathematics**: GSM8k and MATH
6. **Coding**: HumanEval and MBP

The architecture has been designed to balance general language modeling capabilities with specialized processing for different types of tasks.

Sources: README.md:71-77

## Architecture Comparison

The following table compares InternLM's architecture with other prominent large language models:

| Model | Parameters | Architecture Type | Notable Features |
|-------|------------|-------------------|-----------------|
| InternLM | 104B | Decoder-only Transformer | Multilingual focus, Progressive training |
| GPT-3 | 175B | Decoder-only Transformer | Dense attention patterns |
| PaLM | 540B | Decoder-only Transformer | Pathways system, Scaling techniques |
| LLaMA | 65B | Decoder-only Transformer | Efficient training, RMS normalization |
| BLOOM | 176B | Decoder-only Transformer | Multilingual focus (46 languages) |

Sources: README.md

## Related Systems

The InternLM model architecture works in conjunction with other systems:

1. **Uniscale-LLM**: The training system developed specifically for efficient large language model training, mentioned in the README
2. **Tokenization System**: For processing raw text into model-readable tokens
3. **Inference Optimization**: Techniques for efficient model serving and deployment

For details on the training methodology, including the use of Uniscale-LLM, see [Training Methodology](#3).

Sources: README.md:13

## Model Performance and Scale Relationship

The following diagram illustrates how InternLM's 104B parameter count positions it relative to other models, and how this scale contributes to its performance on benchmarks:

```mermaid
graph TD
    subgraph "Model Scale Comparison"
        LLaMA["LLaMA (65B)"]
        InternLM["InternLM (104B)"]
        GPT3["GPT-3 (175B)"]
        PaLM["PaLM (540B)"]
    end
    
    subgraph "Performance Benchmarks"
        MMLU["MMLU"]
        AGIEval["AGIEval"]
        CEval["C-Eval"]
        Gaokao["GAOKAO-Bench"]
    end
    
    LLaMA --> InternLM
    InternLM --> GPT3
    GPT3 --> PaLM
    
    InternLM --> MMLU
    InternLM --> AGIEval
    InternLM --> CEval
    InternLM --> Gaokao
```

Sources: README.md:46-67

---

