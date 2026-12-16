<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 8 Model Variants · fetched 2026-11-19 -->

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/README.md](python/README.md)
- [python/src/moonshine_voice/__init__.py](python/src/moonshine_voice/__init__.py)
- [python/src/moonshine_voice/download.py](python/src/moonshine_voice/download.py)
- [python/src/moonshine_voice/requirements.txt](python/src/moonshine_voice/requirements.txt)
- [scripts/run-benchmarks.py](scripts/run-benchmarks.py)

</details>



This page documents the available Moonshine model variants, their characteristics, parameter sizes, language support, and performance metrics. Model variants are differentiated by size class (`tiny` or `base`) and target language. For detailed documentation on using these models with different backends, see [Backends and Deployment](#4). For implementation details of the underlying architecture, see [Model Architecture](#7).

## Model Family Structure

Moonshine provides nine distinct model variants across eight languages, organized into two size classes:

```mermaid
graph TB
    subgraph "Moonshine Model Family"
        direction TB
        
        subgraph "Tiny Models - 27M Parameters"
            TINY["moonshine/tiny<br/>English<br/>Token Rate: 6"]
            TINY_AR["moonshine/tiny-ar<br/>Arabic<br/>Token Rate: 13"]
            TINY_ZH["moonshine/tiny-zh<br/>Chinese<br/>Token Rate: 13"]
            TINY_JA["moonshine/tiny-ja<br/>Japanese<br/>Token Rate: 13"]
            TINY_KO["moonshine/tiny-ko<br/>Korean<br/>Token Rate: 13"]
            TINY_UK["moonshine/tiny-uk<br/>Ukrainian<br/>Token Rate: 8"]
            TINY_VI["moonshine/tiny-vi<br/>Vietnamese<br/>Token Rate: 13"]
        end
        
        subgraph "Base Models - 62M Parameters"
            BASE["moonshine/base<br/>English<br/>Token Rate: 6"]
            BASE_ES["moonshine/base-es<br/>Spanish<br/>Token Rate: 6"]
        end
    end
    
    FLAVOR_DICT["_MOONSHINE_FLAVORS<br/>moonshine-onnx/src/model.py"]
    
    TINY -.-> FLAVOR_DICT
    TINY_AR -.-> FLAVOR_DICT
    TINY_ZH -.-> FLAVOR_DICT
    TINY_JA -.-> FLAVOR_DICT
    TINY_KO -.-> FLAVOR_DICT
    TINY_UK -.-> FLAVOR_DICT
    TINY_VI -.-> FLAVOR_DICT
    BASE -.-> FLAVOR_DICT
    BASE_ES -.-> FLAVOR_DICT
```

**Sources:** [README.md:15-32](), [moonshine-onnx/src/model.py:1-11]()

## Model Naming and Registry

Model variants are identified by a consistent naming scheme: `moonshine/<size>[-<language_tag>]`. The English models omit the language tag. All model names and their associated metadata are registered in the `_MOONSHINE_FLAVORS` dictionary:

```mermaid
graph LR
    subgraph "Model Name Resolution"
        INPUT["Model Name Input<br/>'moonshine/tiny-ko' or 'tiny-ko'"]
        SPLIT["Split on '/'<br/>model.py:45"]
        LOOKUP["_MOONSHINE_FLAVORS Lookup<br/>model.py:1-11"]
        METADATA["Model Metadata<br/>language, token_rate"]
        
        INPUT --> SPLIT
        SPLIT --> LOOKUP
        LOOKUP --> METADATA
    end
    
    subgraph "Metadata Structure"
        DICT["Dictionary Entry"]
        LANG["'language': 'Korean'"]
        RATE["'token_rate': 13"]
        
        DICT --> LANG
        DICT --> RATE
    end
    
    METADATA --> DICT
```

The model name can be specified with or without the `moonshine/` prefix. The code normalizes this by splitting on `/` and taking the last component at [moonshine-onnx/src/model.py:45]().

**Sources:** [moonshine-onnx/src/model.py:1-11](), [moonshine-onnx/src/model.py:38-76]()

## Size Variants

### Tiny Models (27M Parameters)

Tiny models contain approximately 27 million parameters (~190MB unquantized) and use a 6-layer encoder architecture. These models are optimized for resource-constrained environments and real-time applications.

**Architecture Configuration:**
- Encoder layers: 6
- Key-value heads: 8
- Head dimension: 36

Configuration is determined at [moonshine-onnx/src/model.py:67-70]().

### Base Models (62M Parameters)

Base models contain approximately 62 million parameters (~400MB unquantized) and use an 8-layer encoder architecture. These models provide improved accuracy at the cost of increased computational requirements.

**Architecture Configuration:**
- Encoder layers: 8
- Key-value heads: 8
- Head dimension: 52

Configuration is determined at [moonshine-onnx/src/model.py:71-74]().

**Sources:** [README.md:13](), [moonshine-onnx/src/model.py:67-76]()

## Language Coverage

Moonshine currently supports eight languages across nine model variants:

| Language   | IETF Tag | Tiny Variant      | Base Variant      | Token Rate |
|------------|----------|-------------------|-------------------|------------|
| Arabic     | `ar`     | `moonshine/tiny-ar` | —                 | 13         |
| Chinese    | `zh`     | `moonshine/tiny-zh` | —                 | 13         |
| English    | —        | `moonshine/tiny`    | `moonshine/base`  | 6          |
| Japanese   | `ja`     | `moonshine/tiny-ja` | —                 | 13         |
| Korean     | `ko`     | `moonshine/tiny-ko` | —                 | 13         |
| Spanish    | `es`     | —                   | `moonshine/base-es` | 6        |
| Ukrainian  | `uk`     | `moonshine/tiny-uk` | —                 | 8          |
| Vietnamese | `vi`     | `moonshine/tiny-vi` | —                 | 13         |

The `get_supported_languages()` function at [moonshine-onnx/src/model.py:14-20]() provides programmatic access to this mapping, organizing models by language.

**Sources:** [README.md:15-32](), [moonshine-onnx/src/model.py:1-11](), [moonshine-onnx/src/model.py:14-20]()

## Token Rate Specifications

Token rate determines the expected number of tokens generated per second of audio, which directly impacts the maximum generation length calculation at [moonshine-onnx/src/model.py:87](). This varies by language and writing system:

```mermaid
graph TD
    subgraph "Token Rate by Writing System"
        RATE_6["Token Rate: 6<br/>English, Spanish"]
        RATE_8["Token Rate: 8<br/>Ukrainian"]
        RATE_13["Token Rate: 13<br/>Arabic, Chinese, Japanese,<br/>Korean, Vietnamese"]
    end
    
    subgraph "Max Length Calculation"
        AUDIO["Audio Duration<br/>audio.shape[-1] / 16000"]
        MULTIPLY["Multiply by token_rate<br/>model.py:87"]
        MAX_LEN["max_len for Generation"]
        
        AUDIO --> MULTIPLY
        MULTIPLY --> MAX_LEN
    end
    
    RATE_6 -.-> MULTIPLY
    RATE_8 -.-> MULTIPLY
    RATE_13 -.-> MULTIPLY
```

Lower token rates (6) are more efficient for generation, as fewer tokens are needed to represent the same amount of audio content. Languages with character-based writing systems typically require higher token rates (13).

**Sources:** [moonshine-onnx/src/model.py:1-11](), [moonshine-onnx/src/model.py:84-87]()

## Performance Characteristics

### Accuracy Metrics

Performance is measured using Word Error Rate (WER) for alphabetic languages and Character Error Rate (CER) for character-based languages:

| Model              | Arabic (CER) | English (WER) | Chinese (CER) | Japanese (CER) | Korean (CER) | Ukrainian (WER) | Vietnamese (WER) |
|-------------------|--------------|---------------|---------------|----------------|--------------|-----------------|------------------|
| moonshine/tiny    | —            | 12.66         | —             | —              | —            | —               | —                |
| moonshine/tiny-ar | 24.76        | —             | —             | —              | —            | —               | —                |
| moonshine/tiny-zh | —            | —             | 32.77         | —              | —            | —               | —                |
| moonshine/tiny-ja | —            | —             | —             | 15.69          | —            | —               | —                |
| moonshine/tiny-ko | —            | —             | —             | —              | 9.85         | —               | —                |
| moonshine/tiny-uk | —            | —             | —             | —              | —            | 19.70           | —                |
| moonshine/tiny-vi | —            | —             | —             | —              | —            | —               | 15.92            |
| moonshine/base    | —            | 10.07         | —             | —              | —            | —               | —                |

### Whisper Comparison

Moonshine tiny models (27M parameters) achieve competitive accuracy with Whisper Tiny (39M) and Base (74M) models, while Moonshine base models match or exceed Whisper Base performance. For non-English languages, Moonshine tiny variants significantly outperform Whisper Small (244M) and Medium (769M) models that are 9x and 28x larger respectively.

**Processing Speed:** All Moonshine variants process audio 5x-15x faster than comparable Whisper models due to variable-length processing. Unlike Whisper's fixed 30-second chunks, Moonshine's compute scales with actual audio duration.

**Sources:** [README.md:9-32]()

## Model Selection Guide

### Choose Tiny When:
- Deploying to resource-constrained devices (Raspberry Pi, mobile)
- Real-time processing is critical
- Non-English language support is needed (most languages only available in tiny)
- Model size must be minimized (190MB vs 400MB)

### Choose Base When:
- Accuracy is prioritized over size
- Sufficient compute resources are available
- English or Spanish transcription is required
- Lower error rates justify the 2x parameter increase

### Architecture Detection

The `MoonshineOnnxModel` constructor automatically determines architecture parameters based on the model name at [moonshine-onnx/src/model.py:67-76]():

- If `"tiny"` appears in model name → 6 layers, 8 KV heads, 36 head dimension
- If `"base"` appears in model name → 8 layers, 8 KV heads, 52 head dimension
- Otherwise → raises `ValueError`

**Sources:** [README.md:9-32](), [moonshine-onnx/src/model.py:67-76]()

## Backend Support Matrix

| Model            | Transformers | ONNX Runtime | Keras (deprecated) |
|------------------|--------------|--------------|---------------------|
| tiny             | ✅           | ✅           | ✅                  |
| tiny-ar          | ✅           | ✅           | ❌                  |
| tiny-zh          | ✅           | ✅           | ❌                  |
| tiny-ja          | ✅           | ✅           | ❌                  |
| tiny-ko          | ✅           | ✅           | ❌                  |
| tiny-uk          | ✅           | ✅           | ❌                  |
| tiny-vi          | ✅           | ✅           | ❌                  |
| base             | ✅           | ✅           | ✅                  |
| base-es          | ✅           | ✅           | ❌                  |

The Keras backend is deprecated and only supports English models. For production deployments, use ONNX Runtime (see [ONNX Runtime Backend](#4.2)). For experimentation and model evaluation, use the Transformers backend (see [Transformers Backend](#4.1)).

**Sources:** [README.md:34-49]()

---

