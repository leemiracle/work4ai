<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/alpaca_eval · page 4 Model Interfaces · fetched 2026-11-28 -->

# Model Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/alpaca_eval/decoders/__init__.py](src/alpaca_eval/decoders/__init__.py)
- [src/alpaca_eval/decoders/bedrock_anthropic.py](src/alpaca_eval/decoders/bedrock_anthropic.py)
- [tests/integration_tests/test_decoders_integration.py](tests/integration_tests/test_decoders_integration.py)

</details>



## Purpose and Scope

This document explains how AlpacaEval interfaces with various language models to obtain completions for evaluation. It covers the decoder system architecture, supported model providers, and common interface patterns used across different model integrations. This page focuses specifically on the technical implementation of model interfaces, not on how to configure models (see [Model Configurations](#5.1)) or how the evaluation system uses these interfaces (see [Core Evaluation System](#2)).

## Decoder System Overview

AlpacaEval's model interfaces are implemented through a flexible "decoder" system that abstracts away the specifics of different model providers. This allows the evaluation system to work with various models regardless of whether they're accessed through APIs or run locally.

```mermaid
flowchart TD
    A["AlpacaEval Evaluation System"] --> B["get_fn_completions()"]
    B --> C{"Model Type?"}
    C -->|"API-based"| D["API Decoders"]
    C -->|"Local"| E["Local Decoders"]
    
    D --> F["openai_completions"]
    D --> G["anthropic_completions"]
    D --> H["cohere_completions"]
    D --> I["huggingface_api_completions"]
    D --> J["replicate_completions"]
    D --> K["bedrock_anthropic_completions"]
    D --> L["google_completions"]
    D --> M["jina_chat_completions"]
    
    E --> N["huggingface_local_completions"]
    E --> O["vllm_local_completions"]
    
    P["Prompt Templates"] --> B
```

Sources: [src/alpaca_eval/decoders/__init__.py:1-117](), [tests/integration_tests/test_decoders_integration.py:1-86]()

## The Decoder Registry Pattern

The core of the model interfaces is the `get_fn_completions` function, which serves as a registry for all decoder implementations. This function takes a model name (as a string) or a callable and returns the appropriate decoder function.

```mermaid
flowchart LR
    A["get_fn_completions()"] --> B{"Is input a\ncallable?"}
    B -->|"Yes"| C["Return callable\ndirectly"]
    B -->|"No"| D{"Lookup decoder by name"}
    D --> E["Import appropriate\ndecoder module"]
    E --> F["Return decoder\nfunction"]
    E --> G["ImportError"]
    G --> H["Log helpful error\nmessage with\nrequired packages"]
```

Sources: [src/alpaca_eval/decoders/__init__.py:5-116]()

### Decoder Function Registration

When `get_fn_completions` is called with a string name, it:

1. Attempts to import the corresponding decoder function
2. Catches ImportError and provides a helpful message about missing dependencies
3. Returns the imported function if successful

For example, when requesting "anthropic_completions":

```python
# From src/alpaca_eval/decoders/__init__.py
if name == "anthropic_completions":
    try:
        from .anthropic import anthropic_completions
    except ImportError as e:
        packages = ["anthropic"]
        logging.exception(f"You need {packages} to use anthropic_completions. Error:")
        raise e
    return anthropic_completions
```

Sources: [src/alpaca_eval/decoders/__init__.py:10-18]()

## Common Decoder Interface

All decoder functions in AlpacaEval follow a common interface pattern, making them interchangeable from the perspective of the evaluation system:

```mermaid
classDiagram
    class "Decoder Function" {
        +call(prompts, model_name, **kwargs)
        +return dict
    }
    
    class "Return Dictionary" {
        +completions: list[str]
        +price_per_example: list[float]
        +time_per_example: list[float]
        +completions_all: list
    }
    
    "Decoder Function" --> "Return Dictionary" : returns
```

Sources: [src/alpaca_eval/decoders/bedrock_anthropic.py:20-85](), [tests/integration_tests/test_decoders_integration.py:13-85]()

### Input Parameters

Standard parameters accepted by most decoder functions:

| Parameter | Type | Description |
|-----------|------|-------------|
| prompts | Sequence[str] | List of text prompts to complete |
| model_name | str | Name of the specific model to use |
| max_tokens/max_new_tokens | int | Maximum number of tokens to generate |
| temperature | float | Controls randomness (higher = more random) |
| num_procs | int | Number of parallel processes for batching |
| **decoding_kwargs | dict | Additional model-specific parameters |

Sources: [src/alpaca_eval/decoders/bedrock_anthropic.py:20-42]()

### Return Format

All decoders return a dictionary with these standard keys:

| Key | Type | Description |
|-----|------|-------------|
| completions | list[str] | Generated text completions |
| price_per_example | list[float] | Cost estimates per prompt |
| time_per_example | list[float] | Time taken per prompt |
| completions_all | list | Raw response objects |

Sources: [src/alpaca_eval/decoders/bedrock_anthropic.py:76-85]()

## Supported Model Providers

AlpacaEval supports two main categories of model providers:

### API-Based Providers

These interfaces call external APIs to generate completions:

1. **OpenAI** (`openai_completions`)
   - Interfaces with OpenAI's ChatGPT and GPT-4 models
   - Requires the `openai` package

2. **Anthropic** (`anthropic_completions`) 
   - Interfaces with Anthropic's Claude models
   - Requires the `anthropic` package

3. **Google** (`google_completions`)
   - Interfaces with Google's generative AI models
   - Requires the `google.generativeai` package

4. **Cohere** (`cohere_completions`)
   - Interfaces with Cohere's language models
   - Requires the `cohere` package

5. **Hugging Face API** (`huggingface_api_completions`)
   - Interfaces with models hosted on Hugging Face Inference API
   - Requires the `huggingface_hub` package

6. **Replicate** (`replicate_completions`)
   - Interfaces with models hosted on Replicate
   - Requires the `replicate` package

7. **AWS Bedrock Anthropic** (`bedrock_anthropic_completions`)
   - Interfaces with Anthropic Claude models through AWS Bedrock
   - Requires the `boto3` package

8. **Jina Chat** (`jina_chat_completions`)
   - Interfaces with Jina AI's chat models

Sources: [src/alpaca_eval/decoders/__init__.py:10-103](), [setup.py:36-42]()

### Local Model Providers

These interfaces run models locally:

1. **Hugging Face Local** (`huggingface_local_completions`)
   - Runs Hugging Face transformer models locally
   - Requires packages like `transformers`, `accelerate`, `bitsandbytes`, etc.

2. **VLLM Local** (`vllm_local_completions`)
   - Uses VLLM for efficient local model inference
   - Requires `vllm`, `ray`, and `transformers` packages

Sources: [src/alpaca_eval/decoders/__init__.py:50-93](), [setup.py:25-35]()

## Example Implementation: Bedrock Anthropic

Here's an example of how a typical decoder implementation works, focusing on the Bedrock Anthropic implementation:

```mermaid
flowchart TD
    A["bedrock_anthropic_completions()"] --> B["Process input parameters"]
    B --> C{"num_procs > 1?"}
    C -->|"Yes"| D["Use multiprocessing Pool"]
    C -->|"No"| E["Process sequentially"]
    D --> F["Call _bedrock_anthropic_completion_helper\nfor each prompt"]
    E --> F
    F --> G["Prepare AWS Bedrock client"]
    G --> H["Build request body"]
    H --> I["Call invoke_model API"]
    I --> J["Handle rate limiting\nand other errors"]
    J --> K["Extract completion\nfrom response"]
    K --> L["Return results dictionary"]
```

Sources: [src/alpaca_eval/decoders/bedrock_anthropic.py:20-122]()

## Dependency Management

AlpacaEval uses a modular dependency system to avoid requiring users to install all dependencies for every model provider. Instead, dependencies are grouped into categories like "local" and "api":

```mermaid
flowchart TD
    A["AlpacaEval Package"] --> B["Core Dependencies"]
    A --> C["Optional Dependencies"]
    
    C --> D["local"]
    C --> E["api"]
    C --> F["dev"]
    C --> G["analysis"]
    
    D --> H["accelerate\ntransformers\nbitsandbytes\ntorch\nxformers\npeft\noptimum\neinops\nvllm"]
    E --> I["anthropic\ncohere\nreplicate\nboto3\ngoogle-generativeai"]
```

Users can install specific dependency groups using pip extras:

- `pip install alpaca_eval[api]` - For API-based models
- `pip install alpaca_eval[local]` - For running models locally
- `pip install alpaca_eval[all]` - For all model interfaces

Sources: [setup.py:14-70](), [requirements.txt:1-9]()

## Adding New Model Providers

To add a new model provider to AlpacaEval:

1. Create a new module in the `alpaca_eval/decoders` directory
2. Implement a function that follows the common decoder interface
3. Register the function in `get_fn_completions`
4. Add necessary dependencies to `setup.py`

The modular design makes it straightforward to extend AlpacaEval with new model providers without modifying the core evaluation system.

---

