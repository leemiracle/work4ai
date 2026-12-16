<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the llama-models repository, which serves as the official implementation and distribution hub for Meta's Llama family of large language models. The repository contains model weights, tokenizers, inference engines, and supporting infrastructure for Llama models from version 2 through the latest Llama 4 series.

The material covered includes the model ecosystem architecture, core data types and interfaces, generation pipelines, and access methods. For detailed information about specific model versions and their capabilities, see [Model Versions](#10). For implementation details of individual components like tokenization or quantization, refer to their respective sections ([Tokenization System](#4), [Quantization and Optimization](#5)).

## Repository Architecture

The llama-models repository is structured as a comprehensive ecosystem supporting multiple model generations with shared infrastructure and version-specific implementations.

### Model Family Structure

```mermaid
graph TB
    subgraph repo["llama-models Repository"]
        subgraph models_dir["models/"]
            llama2["llama2/"]
            llama3["llama3/"]
            llama3_1["llama3_1/"]
            llama3_2["llama3_2/"]
            llama3_3["llama3_3/"]
            llama4["llama4/"]
        end
        
        subgraph core["Core Infrastructure"]
            data_types["llama_models/datatypes/"]
            tokenizer["llama_models/tokenizer/"]
            generation["llama_models/sku_list.py"]
            scripts["llama_models/scripts/"]
        end
        
        subgraph entry_points["Entry Points"]
            cli_scripts["CLI Scripts"]
            python_api["Python APIs"]
            pip_install["pip install llama-models"]
        end
    end
    
    llama2 --> core
    llama3 --> core
    llama3_1 --> core
    llama3_2 --> core
    llama3_3 --> core
    llama4 --> core
    
    core --> entry_points
    
    cli_scripts --> llama3
    cli_scripts --> llama4
    python_api --> core
    pip_install --> core
```

**Repository Structure with Code Entities**

Sources: [README.md:1-165]()

### Model Capabilities Matrix

The repository supports models with varying capabilities and resource requirements:

| Model | Context Length | Tokenizer | Quantization Support | GPU Requirements |
|-------|----------------|-----------|---------------------|------------------|
| Llama 2 | 4K | Sentencepiece | Limited | Variable |
| Llama 3 | 8K | TikToken-based | Yes | Variable |
| Llama 3.1 | 128K | TikToken-based | Yes | Variable |
| Llama 3.2 | 128K | TikToken-based | Yes | 1-4 GPUs |
| Llama 3.3 | 128K | TikToken-based | Yes | Variable |
| Llama 4 | 10M/1M | TikToken-based | Yes (fp8_mixed, int4_mixed) | 1-4 GPUs |

Sources: [README.md:25-33]()

## Inference Pipeline Architecture

The generation pipeline transforms raw input through tokenization, model processing, and output generation with optional quantization optimization.

### Generation Flow with Code Entities

```mermaid
graph LR
    subgraph input["Input Processing"]
        raw_content["Raw Text/Images"]
        messages["RawMessage Objects"]
    end
    
    subgraph tokenization["Tokenization Layer"]
        llama3_tok["llama3/tokenizer"]
        llama4_tok["llama4/tokenizer"]
        tiktoken["TikToken-based"]
    end
    
    subgraph model_layer["Model Processing"]
        checkpoint_dir["CHECKPOINT_DIR"]
        torchrun["torchrun --nproc_per_node"]
        chat_completion["models.llama4.scripts.chat_completion"]
        completion["models.llama4.scripts.completion"]
    end
    
    subgraph quantization["Quantization Options"]
        fp8_mixed["--quantization-mode fp8_mixed"]
        int4_mixed["--quantization-mode int4_mixed"]
        world_size["--world_size NGPUS"]
    end
    
    subgraph output["Output Generation"]
        generation_result["GenerationResult"]
        text_output["Text Output"]
    end
    
    raw_content --> messages
    messages --> llama3_tok
    messages --> llama4_tok
    llama3_tok --> tiktoken
    llama4_tok --> tiktoken
    
    tiktoken --> checkpoint_dir
    checkpoint_dir --> torchrun
    torchrun --> chat_completion
    torchrun --> completion
    
    chat_completion --> fp8_mixed
    chat_completion --> int4_mixed
    completion --> fp8_mixed
    completion --> int4_mixed
    
    fp8_mixed --> world_size
    int4_mixed --> world_size
    world_size --> generation_result
    generation_result --> text_output
```

**Inference Pipeline with Actual Script Names and CLI Arguments**

Sources: [README.md:62-97]()

## Access Methods

The repository provides multiple access methods for different use cases and integration requirements.

### Installation and Access Points

**Package Installation**
- Direct installation: `pip install llama-models`
- Development installation: `pip install .[torch]`

**Model Download Process**
1. Visit [Meta Llama website](https://llama.meta.com/llama-downloads/)
2. Install Llama CLI: `pip install llama-stack`
3. List models: `llama model list`
4. Download: `llama download --source meta --model-id CHOSEN_MODEL_ID`

**Hugging Face Integration**
- Transformers format available
- Native `llama4` formats supported
- CLI download: `huggingface-cli download meta-llama/Llama-4-Scout-17B-16E-Instruct-Original`

Sources: [README.md:35-50](), [README.md:103-144](), [README.md:145-148]()

## Core System Components

The repository implements several core systems that work together to provide model functionality:

### Data Type System
- `RawContent` and `RawMessage` structures for input handling
- `Role` types for conversation management
- `ToolCall` integration for function calling
- Cross-model compatibility interfaces

### Generation Infrastructure
- Model loading and checkpoint management
- Multi-GPU support via `torchrun`
- Quantization modes (`fp8_mixed`, `int4_mixed`)
- Memory optimization strategies

### Script Organization
- Model-specific scripts in `models/{version}/scripts/`
- Common utilities in `llama_models/scripts/`
- CLI entry points for standard operations

Sources: [README.md:60-100]()

## Resource Requirements

Different models have varying computational requirements:

**Llama 4 Requirements**
- Full precision (bf16): 4 GPUs minimum
- FP8 quantization: 2 GPUs with 80GB memory
- Int4 quantization: 1 GPU with 80GB memory

**Memory Optimization**
- Quantization reduces memory footprint with minimal accuracy loss
- Mixed precision support for efficient inference
- Dynamic GPU allocation based on model size

Sources: [README.md:76-97]()

## Integration Ecosystem

The repository integrates with broader tooling and infrastructure:

**Related Tools**
- [Llama Stack](https://github.com/meta-llama/llama-stack) for flexible inference
- [Llama Cookbook](https://github.com/meta-llama/llama-cookbook) for examples
- Hugging Face Transformers integration

**Safety and Governance**
- Responsible Use Guide implementation
- Model-specific use policies and licenses
- Community feedback mechanisms

Sources: [README.md:100-165]()

---

