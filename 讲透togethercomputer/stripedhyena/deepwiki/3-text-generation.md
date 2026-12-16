<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/stripedhyena · page 3 Text Generation · fetched 2026-12-02 -->

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)
- [generate_transformers.py](generate_transformers.py)

</details>



This page provides an overview of text generation capabilities in the StripedHyena model. It explains the text generation interfaces available in the codebase, covering both the native StripedHyena API and HuggingFace integration. For details about the model architecture itself, see [Model Architecture](#2).

## Text Generation Overview

StripedHyena provides two main interfaces for text generation:

1. **Native generation API** - A dedicated generator implementation in the StripedHyena codebase
2. **HuggingFace integration** - Support for using the model through the HuggingFace Transformers library

Both approaches follow the standard autoregressive text generation paradigm where tokens are generated one by one, but they differ in their implementation details and available options.

### Generation Pipeline

The text generation process follows this general flow:

```mermaid
flowchart TD
    A["User Prompt"] --> B["Tokenization"]
    B --> C["Model Initialization"]
    C --> D["Generation Loop"]
    
    subgraph "Generation Loop"
        D1["Forward Pass"] --> D2["Sampling"]
        D2 --> D3["Token Selection"]
        D3 --> D4["Append to Context"]
        D4 --> D5["Check Stopping Criteria"]
        D5 -->|"Continue"| D1
        D5 -->|"Stop"| E
    end
    
    D --> E["Detokenization"]
    E --> F["Generated Text"]
```

Sources: [generate.py:50-61](), [generate_transformers.py:36-51]()

## Native Generation API

The native generation API is implemented through the `Generator` class, which wraps the StripedHyena model and provides a simple interface for generating text.

### Generator Class Structure

```mermaid
classDiagram
    class Generator {
        +StripedHyena model
        +HFAutoTokenizer tokenizer
        +float temperature
        +int top_k
        +float top_p
        +generate()
    }
    
    Generator --> StripedHyena : uses
    Generator --> HFAutoTokenizer : uses
    Generator --> "sample" : calls for token selection
```

Sources: [generate.py:52-60]()

### Usage Example

The native generation API is used in the `generate.py` script, which serves as a command-line interface for text generation. It loads a model configuration and checkpoint, initializes the tokenizer and model, and then uses the `Generator` to generate text based on a prompt.

The script supports several parameters:

- `config_path` - Path to the model configuration file
- `checkpoint_path` - Path to the model checkpoint
- `num_tokens` - Number of tokens to generate
- `prompt_file` - File containing the input prompt
- `cached_generation` - Whether to use KV and Hyena caching to speed up generation

Example workflow:

```mermaid
flowchart LR
    A["Load Config"] --> B["Initialize Tokenizer"]
    B --> C["Initialize Model"]
    C --> D["Load Checkpoint"]
    D --> E["Load Prompt"]
    E --> F["Initialize Generator"]
    F --> G["Generate Text"]
    
    subgraph "Generator Configuration"
        F1["top_k=1"]
        F2["top_p=1"]
        F3["temperature=1"]
    end
    
    F --> F1
    F --> F2
    F --> F3
```

Sources: [generate.py:33-61]()

### Cached Generation

The native API supports cached generation, which uses KV caching and Hyena caching to speed up the generation process. This is particularly useful for generating long sequences, as it avoids recomputing the hidden states for the entire sequence at each step.

```mermaid
flowchart TD
    A["Input Prompt"] --> B["Initial Forward Pass"]
    
    B --> C["Cache KV States"]
    B --> D["Cache Hyena States"]
    
    C --> E["Subsequent Token Generations"]
    D --> E
    
    E -->|"New Token"| F["Update Caches"]
    F --> E
```

Sources: [generate.py:53-57]()

## HuggingFace Integration

StripedHyena also provides integration with the HuggingFace Transformers library, allowing users to leverage the familiar HuggingFace API for text generation.

### Integration Structure

```mermaid
flowchart TD
    A["AutoModelForCausalLM.from_pretrained()"] --> B["StripedHyena Model"]
    C["AutoTokenizer.from_pretrained()"] --> D["Tokenizer"]
    
    B --> E["model.generate()"]
    D --> E
    
    E --> F["Generated Text"]
    
    subgraph "HuggingFace Interface"
        A
        C
        E
    end
    
    subgraph "StripedHyena Implementation"
        B
        D
    end
```

Sources: [generate_transformers.py:10-25](), [generate_transformers.py:36-51]()

### Usage Example

The HuggingFace integration is used in the `generate_transformers.py` script, which provides a command-line interface for text generation using the HuggingFace API.

Example workflow:

```mermaid
flowchart LR
    A["Load Tokenizer"] --> B["Load Config"]
    B --> C["Load Model"]
    C --> D["Read Prompt"]
    D --> E["Tokenize Prompt"]
    E --> F["Generate Text"]
    F --> G["Stream Output"]
```

Sources: [generate_transformers.py:9-51]()

## Generation Parameters

Both the native API and HuggingFace integration support various parameters to control the generation process:

| Parameter | Description | Native API | HuggingFace |
|-----------|-------------|------------|-------------|
| `temperature` | Controls randomness in sampling | ✓ | ✓ |
| `top_k` | Limit sampling to top k tokens | ✓ | ✓ |
| `top_p` | Nucleus sampling threshold | ✓ | ✓ |
| `num_tokens`/`max_new_tokens` | Maximum tokens to generate | ✓ | ✓ |
| `repetition_penalty` | Penalizes repeated tokens | ✗ | ✓ |
| `penalty_alpha` | Controls penalty for frequency and presence | ✗ | ✓ |
| `cached_generation` | Uses KV and Hyena caching | ✓ | ✓ (via `use_cache`) |

Sources: [generate.py:52-61](), [generate_transformers.py:40-50]()

## Sampling Strategies

Token sampling is a critical part of the generation process. StripedHyena supports several sampling strategies:

```mermaid
flowchart TD
    A["Model Logits"] --> B["Temperature Scaling"]
    B --> C["Top-k Filtering"]
    C --> D["Top-p Filtering"]
    D --> E["Multinomial Sampling"]
    E --> F["Selected Token"]
```

- **Temperature scaling**: Divides logits by temperature value to control randomness
- **Top-k filtering**: Keeps only the top k most likely tokens
- **Top-p filtering**: Keeps minimal set of tokens whose cumulative probability exceeds p
- **Multinomial sampling**: Samples from the resulting probability distribution

Sources: [generate.py:52](), [generate_transformers.py:42-47]()

## Performance Considerations

When generating text with StripedHyena, several factors can affect performance:

1. **Cached generation**: Enabling cached generation in the native API or `use_cache` in the HuggingFace integration can significantly speed up generation, especially for long sequences.

2. **Precision**: The native API uses bfloat16 precision for most model parameters while maintaining full precision for critical components (poles and residues).

3. **Device placement**: Both APIs support running the model on GPU for faster generation.

4. **Sequence length**: The maximum sequence length (`max_seqlen` in native API) can affect memory usage and generation speed.

Sources: [generate.py:45](), [generate.py:60]()

---

