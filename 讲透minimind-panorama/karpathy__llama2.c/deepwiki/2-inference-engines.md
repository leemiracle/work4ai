<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llama2.c · page 2 Inference Engines · fetched 2026-11-26 -->

# Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.c](run.c)
- [runq.c](runq.c)

</details>



The inference engines in the llama2.c repository are responsible for executing (inferencing) Llama 2 models to generate text outputs. This document provides a technical overview of the two primary inference implementations: the full precision engine (`run.c`) and the quantized engine (`runq.c`).

For information about training models that can be run with these inference engines, see [Training System](#3). For converting models between formats, see [Model Export](#4).

## Core Architecture

The inference engines are designed with a focus on simplicity, readability, and minimal dependencies. Both engines share the same core architecture while differing in their numerical precision and memory usage characteristics.

### Key Components Diagram

```mermaid
graph TD
    subgraph "Inference Architecture"
        TokenIn["Input Token"] --> Forward["forward()"]
        Forward --> Logits["Output Logits"]
        Logits --> Sampler["sample()"]
        Sampler --> TokenOut["Next Token"]
        TokenOut --> Forward
        
        ModelWeights["TransformerWeights"] --> Forward
        KVCache["Key-Value Cache"] --> Forward
        Forward --> KVCache
    end
    
    subgraph "Higher Level APIs"
        Generate["generate()"] --> TokenIn
        TokenOut --> Tokenizer["decode()"]
        Tokenizer --> Text["Generated Text"]
        Chat["chat()"] --> Generate
    end
```

Sources: [run.c:231-362](), [runq.c:344-481]()

### Core Data Structures

Both inference engines operate on the same fundamental structures:

```mermaid
classDiagram
    class Config {
        +int dim
        +int hidden_dim
        +int n_layers
        +int n_heads
        +int n_kv_heads
        +int vocab_size
        +int seq_len
    }
    
    class Transformer {
        +Config config
        +TransformerWeights weights
        +RunState state
        +int fd
        +float* data
        +ssize_t file_size
        +build_transformer()
        +free_transformer()
    }
    
    class RunState {
        +float* x
        +float* xb
        +float* att
        +float* logits
        +float* key_cache
        +float* value_cache
    }
    
    class Tokenizer {
        +char** vocab
        +float* vocab_scores
        +int vocab_size
        +encode()
        +decode()
    }
    
    class Sampler {
        +float temperature
        +float topp
        +unsigned long long rng_state
        +sample()
    }
    
    Transformer *-- Config
    Transformer *-- RunState
    Transformer *-- "TransformerWeights"
```

Sources: [run.c:19-75](), [runq.c:24-89]()

## Execution Flow

The inference engines follow a consistent execution flow for generating text:

```mermaid
flowchart TD
    Start["Initialize"] --> LoadModel["Load Model Checkpoint"]
    LoadModel --> AllocateBuffers["Allocate RunState Buffers"]
    AllocateBuffers --> EncodePrompt["Encode Prompt to Tokens"]
    EncodePrompt --> Loop["Main Generation Loop"]
    
    subgraph "Main Loop"
        Token["Current Token"] --> ForwardPass["Run Forward Pass"]
        ForwardPass --> GetLogits["Get Output Logits"]
        GetLogits --> SampleNext["Sample Next Token"]
        SampleNext --> Decode["Decode Token to Text"]
        Decode --> Output["Output Text Piece"]
        Output --> NextToken["Advance to Next Token"]
        NextToken --> Token
    end
    
    Loop --> Cleanup["Free Resources"]
```

Sources: [run.c:729-784](), [runq.c:848-903]()

## Full Precision Engine (run.c)

The full precision engine implements the Llama 2 architecture using 32-bit floating point operations throughout the entire calculation pipeline. This approach prioritizes accuracy and simplicity over memory efficiency.

### TransformerWeights Structure (Full Precision)

In the full precision engine, weights are stored directly as float arrays:

```mermaid
classDiagram
    class TransformerWeights {
        +float* token_embedding_table
        +float* rms_att_weight
        +float* rms_ffn_weight
        +float* wq
        +float* wk
        +float* wv
        +float* wo
        +float* w1
        +float* w2
        +float* w3
        +float* rms_final_weight
        +float* wcls
    }
```

Sources: [run.c:29-48]()

### Memory Mapping

The full precision engine maps the model file directly into memory for efficient loading:

```mermaid
flowchart LR
    subgraph "Model File"
        Config["Config Header"]
        WeightsData["Raw Weight Data"]
    end
    
    subgraph "Mapped Memory"
        MappedConfig["Config"]
        TokenEmbedding["Token Embedding Table"]
        AttentionWeights["Attention Weights"]
        FFNWeights["FFN Weights"]
        NormWeights["Normalization Weights"]
    end
    
    Config --> MappedConfig
    WeightsData --> TokenEmbedding
    WeightsData --> AttentionWeights
    WeightsData --> FFNWeights
    WeightsData --> NormWeights
```

Sources: [run.c:142-162]()

## Quantized Engine (runq.c)

The quantized engine uses 8-bit integer precision for weights and activations, significantly reducing memory usage and improving computation speed. This is achieved by quantizing weights and dynamically quantizing activations during the forward pass.

### Quantization Approach

```mermaid
flowchart LR
    subgraph "Quantization Process"
        FloatWeights["Float32 Weights"] --> GroupWeights["Group into Chunks"]
        GroupWeights --> FindScaleFactor["Find Max Absolute Value"]
        FindScaleFactor --> CalculateScale["Scale = Max / 127.0"]
        CalculateScale --> QuantizeValues["Quantize to int8"]
    end
    
    subgraph "Storage Format"
        Int8Values["Int8 Values"]
        ScaleFactors["Float Scale Factors"]
    end
    
    QuantizeValues --> Int8Values
    CalculateScale --> ScaleFactors
```

Sources: [runq.c:139-171]()

### QuantizedTensor Structure

The primary difference in the quantized engine is the introduction of the `QuantizedTensor` structure:

```mermaid
classDiagram
    class QuantizedTensor {
        +int8_t* q
        +float* s
    }
    
    class TransformerWeights {
        +QuantizedTensor* q_tokens
        +float* token_embedding_table
        +float* rms_att_weight
        +float* rms_ffn_weight
        +QuantizedTensor* wq
        +QuantizedTensor* wk
        +QuantizedTensor* wv
        +QuantizedTensor* wo
        +QuantizedTensor* w1
        +QuantizedTensor* w2
        +QuantizedTensor* w3
        +float* rms_final_weight
        +QuantizedTensor* wcls
    }
```

Sources: [runq.c:34-60]()

### Quantized Matrix Multiplication

The quantized engine performs efficient int8 matrix multiplication:

```mermaid
flowchart TD
    subgraph "Full Precision matmul"
        FPInputs["Float Inputs"] --> FPComputation["Float Matrix Multiplication"]
        FPComputation --> FPOutput["Float Output"]
    end
    
    subgraph "Quantized matmul"
        Input["Float Input"] --> Quantize["Quantize Input to int8"]
        Quantize --> Int8Computation["Int8 Matrix Multiplication"]
        Int8Computation --> Accumulate["Accumulate with Scale Factors"]
        Accumulate --> QOutput["Float Output"]
    end
```

Sources: [runq.c:317-342](), [run.c:217-229]()

## Shared Neural Network Operations

Both engines implement the core neural network operations needed for the Llama 2 architecture:

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| RMSNorm | Root Mean Square Normalization | [run.c:182-195](), [runq.c:282-295]() |
| Softmax | Converts logits to probabilities | [run.c:197-215](), [runq.c:297-315]() |
| Attention | Multi-head attention mechanism | [run.c:281-319](), [runq.c:397-434]() |
| RoPE | Rotary Positional Encoding | [run.c:264-279](), [runq.c:373-387]() |
| Feed Forward | SwiGLU activation in MLP | [run.c:331-353](), [runq.c:454-466]() |

## Memory Consumption Comparison

Memory usage differs significantly between the two engines:

| Engine | Weight Storage | File Size | Memory Usage | Speed |
|--------|---------------|-----------|--------------|-------|
| Full Precision (run.c) | 4 bytes per parameter | 26GB for 7B model | Higher | Baseline |
| Quantized (runq.c) | ~1.03 bytes per parameter | 6.7GB for 7B model | ~4x lower | ~3x faster |

Sources: [README.md:119-140]()

## Key-Value Cache Management

Both engines implement a key-value cache to avoid recomputing attention for previous tokens:

```mermaid
flowchart LR
    subgraph "KV-Cache Structure"
        direction TB
        KeyCache["Key Cache (layers × seq_len × kv_dim)"]
        ValueCache["Value Cache (layers × seq_len × kv_dim)"]
    end
    
    subgraph "Cache Usage"
        StoreKV["Store K,V at current position"]
        UseKV["Reuse cached K,V for previous positions"]
    end
    
    ForwardPass["Forward Pass"] --> StoreKV
    ForwardPass --> UseKV
    StoreKV --> KeyCache & ValueCache
    KeyCache & ValueCache --> UseKV
```

Sources: [run.c:254-262](), [runq.c:390-394]()

## Text Generation and Sampling

Both engines use the same sampling mechanisms to generate text:

```mermaid
flowchart TD
    Logits["Output Logits"] --> Temperature["Apply Temperature"]
    Temperature --> SamplingStrategy["Select Sampling Strategy"]
    
    SamplingStrategy -->|temperature = 0| Greedy["Greedy (Argmax)"]
    SamplingStrategy -->|0 < topp < 1| TopP["Top-P (Nucleus) Sampling"]
    SamplingStrategy -->|Otherwise| Multinomial["Multinomial Sampling"]
    
    Greedy & TopP & Multinomial --> NextToken["Next Token"]
```

Sources: [run.c:690-714](), [runq.c:809-833]()

## Chat Mode Support

Both engines provide a chat interface for interaction with chat models:

```mermaid
flowchart TD
    Start["Start Chat"] --> SystemPrompt["Get System Prompt"]
    SystemPrompt --> UserPrompt["Get User Prompt"]
    UserPrompt --> FormatPrompt["Format in Chat Template"]
    FormatPrompt --> Encode["Encode to Tokens"]
    Encode --> Inference["Run Inference"]
    Inference --> Response["Generate Response"]
    Response --> DisplayOutput["Display Assistant Output"]
    DisplayOutput --> UserPrompt
```

Sources: [run.c:802-884](), [runq.c:921-1003]()

## Usage Examples

Both inference engines are invoked with similar command-line arguments:

```
./run <checkpoint> [options]
./runq <checkpoint> [options]
```

Common options include:
- `-t <float>` - Temperature (0.0 = greedy, 1.0 = standard)
- `-p <float>` - Top-p value for nucleus sampling (0.9 recommended)
- `-n <int>` - Maximum generation steps
- `-i <string>` - Input prompt
- `-m <string>` - Mode (generate or chat)

Sources: [run.c:892-904](), [runq.c:1010-1022]()

## Windows Compatibility

Both engines include Windows support via a compatibility layer:

```mermaid
flowchart TD
    subgraph "Platform Detection"
        CheckPlatform{"Is Windows?"}
        CheckPlatform -->|Yes| WinHeaders["Include win.h"]
        CheckPlatform -->|No| UnixHeaders["Include Unix headers"]
    end
    
    subgraph "Memory Mapping"
        Win["Windows Memory API"]
        Unix["Unix mmap API"]
    end
    
    WinHeaders --> Win
    UnixHeaders --> Unix
```

Sources: [run.c:10-15](), [runq.c:11-16]()

## Conclusion

The llama2.c inference engines provide a simple yet efficient solution for running Llama 2 models, with two different implementations optimized for different use cases:

1. **Full Precision (run.c)**: Simpler, accurate, but higher memory usage
2. **Quantized (runq.c)**: More complex implementation, but significantly more efficient

These engines demonstrate how the same architecture can be implemented with different numerical precision approaches to achieve different performance characteristics while maintaining the same functionality.

---

