<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/SwissArmyTransformer · page 4 Text Generation System · fetched 2026-11-19 -->

# Text Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm2/README.md](examples/chatglm2/README.md)
- [examples/chatglm2/chat.py](examples/chatglm2/chat.py)
- [examples/chatglm2/chat_model.py](examples/chatglm2/chat_model.py)
- [examples/chatglm2/chat_sat.py](examples/chatglm2/chat_sat.py)
- [sat/generation/autoregressive_sampling.py](sat/generation/autoregressive_sampling.py)
- [sat/model/cached_autoregressive_model.py](sat/model/cached_autoregressive_model.py)

</details>



This page documents the autoregressive text generation system in the SwissArmyTransformer (SAT) framework. The system provides efficient mechanisms for generating text with transformer models, including core functionality for sequence filling, memory caching, and streaming token generation.

For information about specific sampling strategies used during generation, see [Sampling Strategies](#4.1).

## Overview

The text generation system in SAT is designed for efficient autoregressive generation with transformer models, focusing on optimizing both memory usage and computational efficiency during the token-by-token generation process.

```mermaid
flowchart TD
    subgraph "Text Generation System"
        A["Input Sequence"] --> B["Tokenizer"]
        B --> C["Processed Input"]
        C --> D["filling_sequence()"]
        
        D --> E["Model Forward Pass"]
        E --> F["Sampling Strategy"]
        F --> G["Generated Token"]
        G -->|Add to Sequence| D
        
        D --> H["Final Output"]
        
        subgraph "Memory Optimization"
            I["CachedAutoregressiveMixin"]
            J["update_mems()"]
        end
        
        E --> I
        I --> J
        J --> E
    end
```

Sources: [sat/generation/autoregressive_sampling.py:52-132](), [sat/model/cached_autoregressive_model.py:19-45]()

## Core Generation Functions

The text generation system centers around two main functions:

1. `filling_sequence`: The primary function for performing autoregressive text generation
2. `stream_filling_sequence`: A streaming variant that yields tokens as they're generated

### Sequence Filling

The `filling_sequence` function is the central component for text generation. It takes a model, starting sequence, and generates completions step by step.

```mermaid
sequenceDiagram
    participant User
    participant FS as "filling_sequence"
    participant Model
    participant Strategy as "Sampling Strategy"
    participant Mems as "Memory Cache"
    
    User->>FS: Call with model, sequence, strategy
    FS->>FS: Process context tokens
    loop For each position to fill
        FS->>Model: Forward pass with current tokens
        Model->>FS: Return logits
        FS->>Mems: Update memory cache
        FS->>Strategy: Forward logits for sampling
        Strategy->>FS: Return selected tokens
        alt Generation complete
            Strategy->>FS: Signal completion
        end
    end
    FS->>User: Return final tokens and mems
```

Key parameters of `filling_sequence`:
- `model`: The transformer model
- `seq`: Input sequence with `-1` in positions to be generated
- `batch_size`: Number of sequences to generate in parallel
- `strategy`: Sampling strategy object (defaults to `BaseStrategy`)
- `max_memory_length`: Maximum length of key-value cache
- `mems`: Optional precomputed memory (for multi-phase generation)

Sources: [sat/generation/autoregressive_sampling.py:52-132]()

### Streaming Generation

The `stream_filling_sequence` function provides the same functionality as `filling_sequence`, but yields tokens and memory state at each step. This enables real-time processing of generated tokens, useful for applications like interactive chatbots.

```python
filling_stream = stream_filling_sequence(
    model, seq,
    batch_size=1,
    strategy=strategy
)
for tokens, mems in filling_stream:
    # Process tokens in real-time
    pass
```

Sources: [sat/generation/autoregressive_sampling.py:135-223](), [examples/chatglm2/chat_sat.py:17-28]()

## Memory Management

The generation system includes sophisticated memory management to optimize autoregressive generation.

### Memory Caching

The `update_mems` function manages the key-value cache for efficient generation:

```mermaid
flowchart LR
    subgraph "Memory Management"
        A["Hidden States"] --> B["update_mems()"]
        C["Current Memory"] --> B
        B --> D["Updated Memory"]
        
        subgraph "Memory Structure"
            E["Layer 1 KV Cache"]
            F["Layer 2 KV Cache"]
            G["Layer n KV Cache"]
        end
        
        D --> E
        D --> F
        D --> G
    end
```

Key features of memory management:
- Maintains key-value pairs from previous generation steps
- Controlled by `max_memory_length` to manage memory usage
- Efficiently concatenates new hidden states with existing memory

Sources: [sat/generation/autoregressive_sampling.py:29-49]()

## Cached Autoregressive Generation

The `CachedAutoregressiveMixin` provides optimizations for autoregressive text generation by caching attention key-value pairs.

```mermaid
flowchart TD
    subgraph "CachedAutoregressiveMixin"
        A["Model with CachedAutoregressiveMixin"] --> B["attention_fn()"]
        B --> C{"Cross Attention?"}
        
        C -->|No| D["Cache KV pairs"]
        C -->|Yes| E["Use cross cache"]
        
        D --> F["Combine with previous KV"]
        F --> G["Standard attention computation"]
        E --> G
    end
```

Key operations:
1. Caches key-value pairs for each layer
2. Reuses cached values in subsequent forward passes
3. Significantly reduces computation by avoiding redundant processing of unchanged input

Sources: [sat/model/cached_autoregressive_model.py:19-45]()

## Generation Process Flow

The full generation process combines all these components in a step-by-step flow:

```mermaid
flowchart TD
    subgraph "Complete Generation Process"
        A["Input Sequence"] --> B["Initialize context"]
        B --> C["Get masks and position IDs"]
        
        C --> D["Start generation loop"]
        
        D --> E{"Provided token?"}
        E -->|Yes| F["Use provided token"]
        E -->|No| G["Model forward pass"]
        
        G --> H["Update memory cache"]
        H --> I["Apply sampling strategy"]
        I --> J["Add token to sequence"]
        
        J --> K{"Generation done?"}
        K -->|No| D
        K -->|Yes| L["Return final sequence"]
        
        F --> J
    end
```

Sources: [sat/generation/autoregressive_sampling.py:52-132]()

## Integration with Models

The generation system is designed to be model-agnostic within the SAT framework. A model can be enhanced with caching capabilities by adding the `CachedAutoregressiveMixin`:

```python
model.add_mixin('auto-regressive', CachedAutoregressiveMixin())
```

Sources: [examples/chatglm2/chat_sat.py:53]()

## Example: ChatGLM2 Generation

Here's how the text generation system is used with the ChatGLM2 model:

```mermaid
flowchart LR
    subgraph "ChatGLM2 Generation Example"
        A["ChatGLM2 Model"] --> B["Add CachedAutoregressiveMixin"]
        B --> C["Prepare Input Sequence"]
        C --> D["Create Sampling Strategy"]
        D --> E["Call stream_filling_sequence"]
        E --> F["Process Streaming Tokens"]
        F --> G["Finalize Generation"]
    end
```

The chat function processes tokens in real-time, demonstrating the streaming capability:

```python
# Process stream of tokens
filling_stream = stream_filling_sequence(model, seq, batch_size=1, strategy=strategy)
for tokens, mems in filling_stream:
    tmp_response = tokenizer.decode(tokens[0])
    if tmp_response[-1] != "�":
        print(tmp_response[offset:], end='')
        offset = len(tmp_response)
```

Sources: [examples/chatglm2/chat_sat.py:1-54]()

## Advanced Usage: Perplexity Evaluation

The system also provides functionality for evaluating model performance through the `evaluate_perplexity` function:

```mermaid
flowchart LR
    subgraph "Perplexity Evaluation"
        A["Input Tokens"] --> B["Model Forward Pass"]
        B --> C["Calculate Log Probabilities"]
        C --> D["Gather Target Token Probabilities"]
        D --> E["Apply Loss Mask"]
        E --> F["Compute Final Score"]
    end
```

Sources: [sat/generation/autoregressive_sampling.py:227-256]()

## System Interfaces

The text generation system interfaces with other components of the SAT framework:

1. **Core Model Architecture** (see [Core Architecture](#2)): The generation system works with any model built on the `BaseModel` class.

2. **Sampling Strategies** (see [Sampling Strategies](#4.1)): The generation system leverages different sampling strategies for token selection.

3. **Model Implementations** (see [Model Implementations](#5)): Various model implementations can utilize the generation system.

Sources: [sat/generation/autoregressive_sampling.py:15](), [sat/model/cached_autoregressive_model.py:16]()

## Performance Considerations

For optimal performance when using the text generation system:

1. **Memory Management**: Adjust `max_memory_length` based on available GPU memory and required context length.

2. **Batch Size**: Set appropriate batch size for parallel generation.

3. **Caching**: Always use the `CachedAutoregressiveMixin` for significant speed improvements during generation.

4. **Streaming**: Use `stream_filling_sequence` for applications requiring real-time output.

Sources: [sat/generation/autoregressive_sampling.py:52-132](), [sat/generation/autoregressive_sampling.py:135-223](), [sat/model/cached_autoregressive_model.py:19-45]()

---

