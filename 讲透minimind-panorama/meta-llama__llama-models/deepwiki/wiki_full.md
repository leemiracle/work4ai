# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation of the llama-models package, dependency management, model downloading, and environment configuration required to run Llama models locally. It focuses on the technical steps needed to get the system operational.

For information about model architecture details, see [Model Architecture](#3). For guidance on using the installed CLI tools, see [Command Line Scripts](#7).

## Installation Methods

The llama-models package can be installed through multiple methods depending on your use case and development needs.

### PyPI Installation

The simplest installation method uses the published package:

```bash
pip install llama-models
```

This installs the core package with basic dependencies as defined in [pyproject.toml:14-21]().

### Source Installation with Torch Support

For running inference locally, install from source with PyTorch dependencies:

```bash
# Clone the repository first
git clone https://github.com/meta-llama/llama-models
cd llama-models

# Install with torch dependencies
pip install .[torch]
```

This installs additional dependencies required for model execution as specified in [pyproject.toml:43-50]().

**Installation Dependency Flow**

```mermaid
graph TD
    subgraph "Installation Methods"
        PyPI["pip install llama-models"]
        Source["pip install .[torch]"]
        HF["huggingface-cli download"]
        LlamaStack["llama download"]
    end
    
    subgraph "Core Dependencies"
        PyYAML["PyYAML"]
        Jinja2["jinja2>=3.1.6"]
        TikToken["tiktoken"]
        Pydantic["pydantic>=2"]
        Pillow["Pillow"]
        Rich["rich"]
    end
    
    subgraph "Torch Dependencies"
        Torch["torch"]
        TorchVision["torchvision"]
        FairScale["fairscale"]
        Fire["fire"]
        BlobFile["blobfile"]
        FBGEMM["fbgemm-gpu-genai==1.1.2"]
    end
    
    subgraph "CLI Scripts"
        MultiChat["multimodal_example_chat_completion"]
        MultiText["multimodal_example_text_completion"] 
        ExampleChat["example_chat_completion"]
        ExampleText["example_text_completion"]
        Llama4Chat["llama4_chat_completion"]
        Llama4Comp["llama4_completion"]
    end
    
    PyPI --> PyYAML
    PyPI --> Jinja2
    PyPI --> TikToken
    PyPI --> Pydantic
    PyPI --> Pillow
    PyPI --> Rich
    
    Source --> PyYAML
    Source --> Jinja2
    Source --> TikToken
    Source --> Pydantic
    Source --> Pillow
    Source --> Rich
    Source --> Torch
    Source --> TorchVision
    Source --> FairScale
    Source --> Fire
    Source --> BlobFile
    Source --> FBGEMM
    
    PyPI --> MultiChat
    PyPI --> MultiText
    PyPI --> ExampleChat
    PyPI --> ExampleText
    PyPI --> Llama4Chat
    PyPI --> Llama4Comp
```

Sources: [pyproject.toml:14-21](), [pyproject.toml:43-50](), [pyproject.toml:27-34]()

## Core Dependencies

The package has clearly defined dependency tiers to support different usage patterns:

| Dependency Category | Purpose | Key Packages |
|-------------------|---------|--------------|
| **Core Runtime** | Basic package functionality | `PyYAML`, `jinja2`, `tiktoken`, `pydantic`, `Pillow`, `rich` |
| **Torch Execution** | Model inference and GPU support | `torch`, `torchvision`, `fairscale`, `fbgemm-gpu-genai` |
| **Development** | Code quality and testing | `pytest`, `black`, `isort`, `mypy`, `ruff` |

### Critical Dependencies

- **tiktoken**: Tokenization system for all Llama models
- **pydantic**: Data validation for structured interfaces
- **fbgemm-gpu-genai**: Optimized GPU operations for quantized inference
- **fairscale**: Distributed training and model parallelism support

Sources: [pyproject.toml:14-21](), [pyproject.toml:36-42](), [pyproject.toml:43-50]()

## Model Download and Access

Model weights must be downloaded separately through official channels due to licensing requirements.

### Meta Llama CLI Method

1. Install Llama Stack CLI:
   ```bash
   pip install llama-stack
   ```

2. List available models:
   ```bash
   llama model list
   # For all versions including older ones:
   llama model list --show-all
   ```

3. Download specific model:
   ```bash
   llama download --source meta --model-id CHOSEN_MODEL_ID
   ```

### Hugging Face Method

For models available through Hugging Face:

```bash
pip install huggingface-hub
huggingface-cli download meta-llama/Llama-4-Scout-17B-16E-Instruct-Original --local-dir meta-llama/Llama-4-Scout-17B-16E-Instruct-Original
```

**Model Access and Installation Flow**

```mermaid
graph TB
    subgraph "Authentication"
        WebForm["Meta Llama Website<br/>License Agreement"]
        Email["Email with Signed URL"]
        HFAccess["Hugging Face Access Request"]
    end
    
    subgraph "Download Methods"
        LlamaCLI["llama download<br/>--source meta"]
        HFCLI["huggingface-cli download<br/>meta-llama/MODEL_ID"]
        Manual["Manual Download<br/>from HF Files Tab"]
    end
    
    subgraph "Local Storage"
        CheckpointDir["~/.llama/checkpoints/<br/>MODEL_NAME"]
        HFCache["~/.cache/huggingface/<br/>hub/MODEL_ID"]
        CustomDir["Custom Directory<br/>--local-dir path"]
    end
    
    subgraph "Verification"
        ModelList["llama model list"]
        TorchRun["torchrun --nproc_per_node=N<br/>-m models.llama4.scripts.chat_completion"]
        HFTransformers["AutoTokenizer.from_pretrained<br/>Llama4ForConditionalGeneration"]
    end
    
    WebForm --> Email
    Email --> LlamaCLI
    HFAccess --> HFCLI
    HFAccess --> Manual
    
    LlamaCLI --> CheckpointDir
    HFCLI --> HFCache
    HFCLI --> CustomDir
    Manual --> CustomDir
    
    CheckpointDir --> TorchRun
    HFCache --> HFTransformers
    CustomDir --> TorchRun
    CustomDir --> HFTransformers
    
    LlamaCLI --> ModelList
```

Sources: [README.md:37-49](), [README.md:105-114]()

## Environment Configuration

### Python Environment Requirements

- **Python Version**: 3.10 or higher as specified in [pyproject.toml:13]()
- **Recommended**: Use virtual environments (`venv`, `conda`, or `uv`)

### GPU Requirements

Different models have varying GPU memory requirements:

| Model Series | Precision | GPUs Required | Memory per GPU |
|-------------|-----------|---------------|----------------|
| Llama 4 Scout | bf16 | 4+ | 80GB |
| Llama 4 Scout | fp8_mixed | 2 | 80GB |
| Llama 4 Scout | int4_mixed | 1 | 80GB |

### Runtime Environment Setup

Set up the Python path for running scripts:

```bash
export PYTHONPATH=$(git rev-parse --show-toplevel)
```

This ensures proper module resolution for the distributed inference scripts in [README.md:67-70]().

Sources: [README.md:55-58](), [README.md:82-83](), [pyproject.toml:13]()

## Installed CLI Tools

The package installs several command-line scripts for different use cases:

| Script Name | Module Path | Purpose |
|------------|-------------|---------|
| `multimodal_example_chat_completion` | `llama_models.scripts.multimodal_example_chat_completion` | Multimodal chat examples |
| `multimodal_example_text_completion` | `llama_models.scripts.multimodal_example_text_completion` | Multimodal text completion |
| `example_chat_completion` | `llama_models.scripts.example_chat_completion` | Basic chat completion |
| `example_text_completion` | `llama_models.scripts.example_text_completion` | Basic text completion |
| `llama4_chat_completion` | `llama_models.llama4.scripts.chat_completion` | Llama 4 chat interface |
| `llama4_completion` | `llama_models.llama4.scripts.completion` | Llama 4 text completion |

These are automatically available in your environment after installation via [pyproject.toml:27-34]().

## Installation Verification

### Package Verification

Verify the installation by checking installed scripts:
```bash
which llama4_chat_completion
pip show llama-models
```

### Model Verification

Test model access and basic functionality:
```bash
# List downloaded models
llama model list

# Test basic inference (example for Llama 4)
CHECKPOINT_DIR=~/.llama/checkpoints/Llama-4-Scout-17B-16E-Instruct
torchrun --nproc_per_node=1 -m models.llama4.scripts.chat_completion $CHECKPOINT_DIR
```

Sources: [README.md:62-74](), [pyproject.toml:27-34]()

## Troubleshooting Common Issues

### Dependency Conflicts

If you encounter version conflicts, especially with PyTorch:
```bash
pip install --upgrade pip
pip install --force-reinstall llama-models[torch]
```

### Model Download Failures

- **403 Forbidden**: Download links expire after 24 hours - request a new link
- **Connection timeouts**: Ensure stable internet connection for large model downloads
- **Authentication issues**: Verify Meta Llama website approval status

### Memory Issues

For insufficient GPU memory:
- Use quantization modes: `--quantization-mode fp8_mixed` or `--quantization-mode int4_mixed`
- Reduce batch size in inference scripts
- Consider CPU-only inference for development (slower but lower memory)

Sources: [README.md:49](), [README.md:78-97]()

---

# Page: Core Data Types and Interfaces

# Core Data Types and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/datatypes.py](models/datatypes.py)

</details>



This document covers the fundamental data structures and type definitions used throughout the llama-models system. These types provide the foundational interfaces for message handling, tool integration, content processing, and generation results across all Llama model variants.

For information about model-specific implementations and architectures, see [Model Architecture](#3). For details on tool calling workflows and function integration, see [Tool Integration](#9). For generation APIs and model loading processes, see [Model Loading and Generation](#6).

## Message and Content System

The core messaging system is built around structured data types that enable consistent handling of conversations, multimedia content, and tool interactions across different Llama models.

### Role-Based Message Structure

The system defines four primary conversation roles through the `Role` enum [models/datatypes.py:21-25]():

| Role | Purpose | Usage Context |
|------|---------|---------------|
| `system` | System instructions and context | Initial prompt setup, behavior configuration |
| `user` | User input and queries | Human-generated messages, questions |
| `assistant` | Model responses | Generated text, tool call results |
| `tool` | Tool execution results | Output from external tool calls |

### Content Type Hierarchy

Content handling supports both text and multimedia through a flexible type system:

**Core Content Types Diagram**
```mermaid
graph TD
    RawContent["RawContent"] --> StringContent["str"]
    RawContent --> SingleItem["RawContentItem"]
    RawContent --> ItemList["List[RawContentItem]"]
    
    SingleItem --> RawTextItem["RawTextItem"]
    SingleItem --> RawMediaItem["RawMediaItem"]
    
    RawTextItem --> TextType["type: 'text'"]
    RawTextItem --> TextData["text: str"]
    
    RawMediaItem --> MediaType["type: 'image'"]
    RawMediaItem --> MediaData["data: bytes | BytesIO"]
    
    ItemList --> RawTextItem
    ItemList --> RawMediaItem
```

Sources: [models/datatypes.py:136-144]()

The `RawTextItem` class [models/datatypes.py:136-138]() represents plain text content, while `RawMediaItem` [models/datatypes.py:116-134]() handles binary media data with base64 serialization support for JSON compatibility.

### Message Structure

The `RawMessage` class [models/datatypes.py:146-156]() serves as the primary container for all conversation elements:

```python
class RawMessage:
    role: Literal["user", "system", "tool", "assistant"]
    content: RawContent
    context: Optional[RawContent] = None  # RAG support
    stop_reason: Optional[StopReason] = None  # Generation termination
    tool_calls: List[ToolCall] = []  # Tool invocations
```

**Message Data Flow Diagram**
```mermaid
graph LR
    Input["Raw Input"] --> RawMessage["RawMessage"]
    RawMessage --> RoleField["role: Role"]
    RawMessage --> ContentField["content: RawContent"]
    RawMessage --> ContextField["context: RawContent?"]
    RawMessage --> ToolCallsField["tool_calls: List[ToolCall]"]
    RawMessage --> StopReasonField["stop_reason: StopReason?"]
    
    ContentField --> TextContent["Text Content"]
    ContentField --> MediaContent["Media Content"]
    ContentField --> MixedContent["Mixed Content List"]
    
    ToolCallsField --> ToolCall["ToolCall"]
    ToolCall --> CallId["call_id: str"]
    ToolCall --> ToolName["tool_name: BuiltinTool | str"]
    ToolCall --> Arguments["arguments: str | Dict"]
```

Sources: [models/datatypes.py:146-156]()

## Tool System Data Types

The tool integration system provides structured interfaces for both built-in and custom tool invocations.

### Built-in Tool Definitions

The `BuiltinTool` enum [models/datatypes.py:28-32]() defines system-provided tools:

| Tool | Purpose |
|------|---------|
| `brave_search` | Web search functionality |
| `wolfram_alpha` | Mathematical computations |
| `photogen` | Image generation |
| `code_interpreter` | Code execution environment |

### Tool Call Structure

Tool invocations use the `ToolCall` class [models/datatypes.py:39-60]() with support for both structured and string-based arguments:

```python
class ToolCall:
    call_id: str  # Unique identifier for tracking
    tool_name: Union[BuiltinTool, str]  # Built-in or custom tool
    arguments: Union[str, Dict[str, RecursiveType]]  # Function parameters
    arguments_json: Optional[str] = None  # Deprecated field
```

The `arguments` field supports migration from dictionary to string format [models/datatypes.py:42-49](), enabling client-side JSON parsing.

### Tool Definition Schema

Custom tools are defined using `ToolDefinition` [models/datatypes.py:100-113]() and `ToolParamDefinition` [models/datatypes.py:93-97]():

**Tool Definition Structure Diagram**
```mermaid
graph TD
    ToolDefinition["ToolDefinition"] --> ToolName["tool_name: BuiltinTool | str"]
    ToolDefinition --> Description["description: str?"]
    ToolDefinition --> Parameters["parameters: Dict[str, ToolParamDefinition]?"]
    
    Parameters --> ToolParamDefinition["ToolParamDefinition"]
    ToolParamDefinition --> ParamType["param_type: str"]
    ToolParamDefinition --> ParamDesc["description: str?"]
    ToolParamDefinition --> Required["required: bool = True"]
    ToolParamDefinition --> Default["default: Any?"]
```

Sources: [models/datatypes.py:93-113]()

### Tool Prompt Formats

The `ToolPromptFormat` enum [models/datatypes.py:62-84]() defines three serialization approaches:

| Format | Description | Example |
|--------|-------------|---------|
| `json` | Standard JSON function schema | `{"type": "function", "function": {...}}` |
| `function_tag` | Pseudo-XML format | `<function=name>(params)</function>` |
| `python_list` | Python expression list | `["func(param1, param2)"]` |

## Generation Results and Control

The generation system provides detailed token-level results and termination information.

### Generation Result Structure

The `GenerationResult` class [models/datatypes.py:158-174]() captures individual token generation details:

```python
class GenerationResult:
    token: int  # Token ID
    text: str   # Decoded text
    logprobs: Optional[List[float]] = None  # Token probabilities
    source: Literal["input", "output"]  # Token origin
    batch_idx: int     # Position in batch
    finished: bool     # Generation completion status
    ignore_token: bool # Padding/post-EOS indicator
```

### Stop Conditions

Generation termination is tracked through the `StopReason` enum [models/datatypes.py:87-90]():

| Reason | Description |
|--------|-------------|
| `end_of_turn` | Natural conversation turn completion |
| `end_of_message` | Message boundary reached |
| `out_of_tokens` | Maximum token limit exceeded |

**Generation Flow Diagram**
```mermaid
graph LR
    TokenGeneration["Token Generation"] --> GenerationResult["GenerationResult"]
    GenerationResult --> TokenField["token: int"]
    GenerationResult --> TextField["text: str"]
    GenerationResult --> LogprobsField["logprobs: List[float]?"]
    GenerationResult --> SourceField["source: 'input'|'output'"]
    GenerationResult --> BatchField["batch_idx: int"]
    GenerationResult --> FinishedField["finished: bool"]
    GenerationResult --> IgnoreField["ignore_token: bool"]
    
    StopCondition["Stop Condition"] --> StopReason["StopReason"]
    StopReason --> EndOfTurn["end_of_turn"]
    StopReason --> EndOfMessage["end_of_message"]
    StopReason --> OutOfTokens["out_of_tokens"]
    
    StopReason --> RawMessage["RawMessage.stop_reason"]
```

Sources: [models/datatypes.py:87-90](), [models/datatypes.py:158-174]()

## Configuration and Optimization Types

### Quantization Modes

The `QuantizationMode` enum [models/datatypes.py:176-179]() defines model optimization strategies:

| Mode | Description | Use Case |
|------|-------------|----------|
| `none` | No quantization | Full precision inference |
| `fp8_mixed` | Mixed FP8 precision | Balanced performance/quality |
| `int4_mixed` | Mixed INT4 precision | Maximum compression |

### Type System Primitives

The system defines recursive type structures for tool arguments [models/datatypes.py:35-36]():

```python
Primitive = Union[str, int, float, bool, None]
RecursiveType = Union[Primitive, List[Primitive], Dict[str, Primitive]]
```

These enable flexible parameter passing while maintaining type safety across tool invocations.

## Type Validation and Serialization

### Pydantic Integration

All data types inherit from `BaseModel` [models/datatypes.py:13]() providing automatic validation, serialization, and deserialization capabilities. Key validation features include:

- **Tool name validation** [models/datatypes.py:51-59](): Automatic conversion between string and `BuiltinTool` enum values
- **Media data handling** [models/datatypes.py:122-133](): Base64 encoding/decoding for binary content
- **Discriminated unions** [models/datatypes.py:141](): Type-safe content item handling

### Field Configuration

The system uses Pydantic's field configuration for enhanced functionality:
- **Default factories** [models/datatypes.py:155](): Empty lists for `tool_calls`
- **Arbitrary types** [models/datatypes.py:120](): Support for `BytesIO` objects
- **Field serializers** [models/datatypes.py:122](): Custom binary data encoding

Sources: [models/datatypes.py:1-180]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama4/args.py](models/llama4/args.py)
- [models/llama4/model.py](models/llama4/model.py)

</details>



This document provides a comprehensive technical overview of the Transformer architecture implementation in the llama-models repository. It covers the core architectural components, attention mechanisms, layer implementations, and specialized features across different Llama model versions.

For information about model loading and generation APIs, see [Model Loading and Generation](#6). For details about tokenization and input processing, see [Tokenization System](#4). For quantization and optimization techniques, see [Quantization and Optimization](#5).

## Core Transformer Architecture

The Llama models are built on a standard Transformer decoder architecture with several key innovations. The main implementation is found in the `Transformer` class, which orchestrates the entire model pipeline from token embeddings to output logits.

### Transformer Pipeline Architecture

```mermaid
graph TD
    Input["TransformerInput"] --> TokEmb["tok_embeddings<br/>(VocabParallelEmbedding)"]
    TokEmb --> VisionProj["vision_projection<br/>(ColumnParallelLinear)"]
    VisionProj --> Layer0["layers[0]<br/>(TransformerBlock)"]
    Layer0 --> Layer1["layers[1]<br/>(TransformerBlock)"]
    Layer1 --> LayerN["layers[n_layers-1]<br/>(TransformerBlock)"]
    LayerN --> Norm["norm<br/>(RMSNorm)"]
    Norm --> Output["output<br/>(ColumnParallelLinear)"]
    Output --> Result["TransformerOutput"]
    
    subgraph "Vision Integration"
        VisionEmb["vision_embeddings<br/>(VisionEmbeddings)"]
        VisionEmb --> VisionProj
    end
    
    subgraph "Position Encoding"
        FreqsCis["freqs_cis<br/>(precompute_freqs_cis)"]
        FreqsCis --> Layer0
        FreqsCis --> Layer1
        FreqsCis --> LayerN
    end
```

The `Transformer` class serves as the main model entry point, coordinating token embeddings, vision integration, positional encoding, and the transformer layer stack.

**Sources:** [models/llama4/model.py:337-427]()

### TransformerBlock Layer Structure

Each `TransformerBlock` implements the standard transformer decoder pattern with pre-normalization and residual connections:

```mermaid
graph TD
    Input["Input Tensor"] --> AttnNorm["attention_norm<br/>(RMSNorm)"]
    AttnNorm --> Attention["attention<br/>(Attention)"]
    Attention --> Add1["Residual Add"]
    Input --> Add1
    Add1 --> FFNNorm["ffn_norm<br/>(RMSNorm)"]
    FFNNorm --> FFN["feed_forward<br/>(FeedForward | MoE)"]
    FFN --> Add2["Residual Add"]
    Add1 --> Add2
    Add2 --> Output["Output Tensor"]
    
    subgraph "Conditional Components"
        MoECheck["MoE Layer?<br/>(interleave_moe_layer_step)"]
        MoECheck --> FeedForward["FeedForward"]
        MoECheck --> MoELayer["MoE"]
    end
    
    subgraph "Position Encoding Type"
        NopeCheck["NoPE Layer?<br/>(nope_layer_interval)"]
        NopeCheck --> RoPE["use_rope = True"]
        NopeCheck --> NoPE["use_rope = False"]
    end
```

The `TransformerBlock` dynamically configures attention and feed-forward components based on layer position and model arguments.

**Sources:** [models/llama4/model.py:251-335]()

## Attention Mechanism

The `Attention` class implements multi-head attention with several architectural innovations including Rotary Position Embedding (RoPE), Query-Key normalization, and temperature tuning.

### Attention Architecture Components

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Query Projection | `wq` (ColumnParallelLinear) | Projects input to query space |
| Key Projection | `wk` (ColumnParallelLinear) | Projects input to key space |
| Value Projection | `wv` (ColumnParallelLinear) | Projects input to value space |
| Output Projection | `wo` (RowParallelLinear) | Projects attention output back to model dimension |
| KV Cache | `cache_k`, `cache_v` | Stores past key-value pairs for efficient generation |
| Position Encoding | `apply_rotary_emb` | Applies rotary position embedding to queries and keys |
| Normalization | `rmsnorm` | Query-key normalization for stability |

### Attention Forward Pass Flow

```mermaid
graph TD
    InputX["x: Input Tensor"] --> WQ["wq(x): Query Projection"]
    InputX --> WK["wk(x): Key Projection"] 
    InputX --> WV["wv(x): Value Projection"]
    
    WQ --> ReshapeQ["Reshape to<br/>[bsz, seqlen, n_local_heads, head_dim]"]
    WK --> ReshapeK["Reshape to<br/>[bsz, seqlen, n_local_kv_heads, head_dim]"]
    WV --> ReshapeV["Reshape to<br/>[bsz, seqlen, n_local_kv_heads, head_dim]"]
    
    ReshapeQ --> RoPECheck{"use_rope?"}
    ReshapeK --> RoPECheck
    RoPECheck -->|Yes| RoPE["apply_rotary_emb(xq, xk, freqs_cis)"]
    RoPECheck -->|No| QKNormCheck{"use_qk_norm?"}
    RoPE --> QKNormCheck
    
    QKNormCheck -->|Yes| QKNorm["rmsnorm(xq), rmsnorm(xk)"]
    QKNormCheck -->|No| TempCheck{"attn_temperature_tuning?"}
    QKNorm --> TempCheck
    
    TempCheck -->|Yes| TempTune["Apply temperature scaling"]
    TempCheck -->|No| CacheUpdate["Update cache_k, cache_v"]
    TempTune --> CacheUpdate
    
    ReshapeV --> CacheUpdate
    CacheUpdate --> SDPA["F.scaled_dot_product_attention"]
    SDPA --> OutputProj["wo(attn_output)"]
    OutputProj --> Result["Attention Output"]
```

**Sources:** [models/llama4/model.py:102-249]()

### Rotary Position Embedding (RoPE)

RoPE is implemented through several key functions that enable relative position encoding:

```mermaid
graph LR
    subgraph "RoPE Implementation"
        PrecompFreqs["precompute_freqs_cis<br/>(dim, end, theta)"] --> ApplyScaling["apply_scaling<br/>(scale_factor, high_freq_factor)"]
        ApplyScaling --> FreqsCis["freqs_cis<br/>(Complex Tensor)"]
        FreqsCis --> ApplyRoPE["apply_rotary_emb<br/>(xq, xk, freqs_cis)"]
        ApplyRoPE --> RotatedQK["Rotated Query/Key Tensors"]
    end
    
    subgraph "Scaling Parameters"
        UseScaled["use_scaled_rope"] --> ScaleFactor["rope_scaling_factor"]
        UseScaled --> HighFreq["rope_high_freq_factor"]
        ScaleFactor --> ApplyScaling
        HighFreq --> ApplyScaling
    end
```

The RoPE implementation supports scaled RoPE for extended context lengths, with frequency scaling applied selectively based on wavelength ranges.

**Sources:** [models/llama4/model.py:44-100]()

## Layer Components

### RMSNorm Implementation

The `RMSNorm` class provides layer normalization without mean centering, using only the root mean square for normalization:

```python
def rmsnorm(x, eps):
    def _norm(y):
        return y * torch.rsqrt(y.pow(2).mean(-1, keepdim=True) + eps)
    return _norm(x.float()).type_as(x)
```

**Sources:** [models/llama4/model.py:27-42]()

### Feed-Forward Network Architecture

Each transformer block includes either a standard `FeedForward` network or a `MoE` (Mixture of Experts) layer, determined by the `interleave_moe_layer_step` parameter:

| Configuration | Layer Type | Implementation |
|---------------|------------|----------------|
| Standard Layer | `FeedForward` | SwiGLU activation with hidden dimension scaling |
| MoE Layer | `MoE` | Multiple expert networks with routing |

The hidden dimension calculation follows the standard transformer scaling:
- Base hidden dimension: `4 * args.dim`
- SwiGLU adjustment: `int(2 * hidden_dim / 3)`
- Multiplier scaling: `args.ffn_dim_multiplier * hidden_dim`
- Multiple alignment: Round to nearest `args.multiple_of`

**Sources:** [models/llama4/model.py:265-284]()

## Position Encoding Strategies

Llama 4 implements multiple position encoding strategies depending on layer configuration:

### NoPE (No Position Encoding) Layers

Certain layers can operate without position encoding when `nope_layer_interval` is specified:

```mermaid
graph TD
    LayerID["layer_id"] --> NopeCheck{"(layer_id + 1) % nope_layer_interval == 0"}
    NopeCheck -->|True| NopeLayer["is_nope_layer = True<br/>use_rope = False<br/>use_qk_norm = False"]
    NopeCheck -->|False| StandardLayer["is_nope_layer = False<br/>use_rope = True<br/>use_qk_norm = use_qk_norm"]
    
    NopeLayer --> TempTuning["attn_temperature_tuning<br/>Applied"]
    StandardLayer --> RoPE["apply_rotary_emb<br/>Applied"]
```

NoPE layers use attention temperature tuning instead of positional encoding, with scaling based on sequence position.

**Sources:** [models/llama4/model.py:258-262](), [models/llama4/model.py:220-230]()

### Chunked Attention for Long Context

The architecture supports chunked local attention for efficient long-context processing:

```python
def create_chunked_attention_mask(seq_len: int, attention_chunk_size: int, device: torch.device) -> torch.Tensor:
    block_pos = torch.abs(
        (torch.arange(seq_len).unsqueeze(0) // attention_chunk_size)
        - (torch.arange(seq_len).unsqueeze(1) // attention_chunk_size)
    )
    token_pos = torch.arange(seq_len).unsqueeze(0) - torch.arange(seq_len).unsqueeze(1)
    mask = (block_pos == 0) & (token_pos <= 0)
    return mask.to(device)
```

**Sources:** [models/llama4/model.py:431-438]()

## Multimodal Architecture

Llama 4 supports native multimodal processing through vision integration:

### Vision Integration Pipeline

```mermaid
graph TD
    subgraph "Vision Processing"
        VisionArgs["vision_args<br/>(VisionArgs)"] --> VisionEmb["vision_embeddings<br/>(VisionEmbeddings)"]
        VisionEmb --> VisionProj["vision_projection<br/>(ColumnParallelLinear)"]
    end
    
    subgraph "Token Processing"
        Tokens["tokens"] --> TokEmb["tok_embeddings<br/>(VocabParallelEmbedding)"]
    end
    
    subgraph "Multimodal Fusion"
        TokEmb --> Fusion["h * ~image_mask +<br/>h_image * image_mask"]
        VisionProj --> Fusion
        ImageMask["image_embedding.mask"] --> Fusion
    end
    
    Fusion --> TransformerLayers["Transformer Layers"]
```

The vision system processes images through a separate encoder and projects the embeddings to the text model dimension before fusion.

**Sources:** [models/llama4/model.py:362-374](), [models/llama4/model.py:400-403]()

## Model Configuration

The `ModelArgs` class defines all architectural parameters:

### Core Architecture Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `dim` | int | Model dimension |
| `n_layers` | int | Number of transformer layers |
| `n_heads` | int | Number of attention heads |
| `n_kv_heads` | Optional[int] | Number of key-value heads (for GQA) |
| `vocab_size` | int | Vocabulary size |
| `max_seq_len` | int | Maximum sequence length |

### Advanced Features

| Parameter | Type | Purpose |
|-----------|------|---------|
| `nope_layer_interval` | Optional[int] | Interval for NoPE layers |
| `attention_chunk_size` | Optional[int] | Chunk size for local attention |
| `attn_temperature_tuning` | bool | Enable temperature tuning |
| `use_qk_norm` | bool | Enable query-key normalization |
| `vision_args` | Optional[VisionArgs] | Multimodal vision configuration |
| `moe_args` | Optional[MoEArgs] | Mixture of Experts configuration |

**Sources:** [models/llama4/args.py:58-110]()

---

# Page: Tokenization System

# Tokenization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3/tokenizer.py](models/llama3/tokenizer.py)
- [models/llama4/scripts/quantize.py](models/llama4/scripts/quantize.py)
- [models/llama4/tokenizer.py](models/llama4/tokenizer.py)
- [models/tokenizer_utils.py](models/tokenizer_utils.py)

</details>



## Purpose and Scope

The tokenization system provides text-to-token and token-to-text conversion capabilities across different Llama model versions. This system handles the critical preprocessing step that converts raw text input into token sequences that can be processed by the transformer models, and converts model output tokens back into human-readable text.

This document covers the tokenizer implementations, special token management, and encoding/decoding processes. For information about how tokenized input flows through model generation, see [Model Loading and Generation](#6). For prompt formatting that occurs before tokenization, see [Prompt Formats](#8).

## Architecture Overview

The tokenization system uses a version-specific architecture where each Llama model family has its own tokenizer implementation with distinct special token vocabularies and encoding patterns.

**Tokenization System Architecture**
```mermaid
graph TB
    subgraph "Tokenizer Implementations"
        L3T[Llama3Tokenizer]
        L4T[Llama4Tokenizer]
    end
    
    subgraph "Shared Components"
        TU[tokenizer_utils.load_bpe_file]
        TIK[tiktoken.Encoding]
        BPE[BPE_Model_Files]
    end
    
    subgraph "Special Token Categories"
        BASIC["Basic Tokens<br/>begin_of_text, end_of_text"]
        L3ST["Llama3 Specific<br/>eom_id, eot_id, python_tag"]
        L4ST["Llama4 Specific<br/>Vision, Reasoning, PostTrain"]
    end
    
    subgraph "Input/Output"
        TEXT[Raw_Text]
        TOKENS[Token_IDs]
    end
    
    TEXT --> L3T
    TEXT --> L4T
    L3T --> TOKENS
    L4T --> TOKENS
    
    TU --> L3T
    TU --> L4T
    BPE --> TU
    TIK --> L3T
    TIK --> L4T
    
    BASIC --> L3T
    BASIC --> L4T
    L3ST --> L3T
    L4ST --> L4T
```

Sources: [models/llama3/tokenizer.py](), [models/llama4/tokenizer.py](), [models/tokenizer_utils.py]()

## Tokenizer Class Implementations

Both Llama 3 and Llama 4 tokenizers share a common interface but differ significantly in their special token vocabularies and internal configurations.

**Class Structure and Key Methods**
```mermaid
graph TB
    subgraph "Llama3.Tokenizer"
        L3_INIT["__init__(model_path: Path)"]
        L3_GET["get_instance()"]
        L3_ENC["encode(s, bos, eos, allowed_special, disallowed_special)"]
        L3_DEC["decode(t: Sequence[int])"]
        L3_SPLIT["_split_whitespaces_or_nonwhitespaces()"]
    end
    
    subgraph "Llama4.Tokenizer"
        L4_INIT["__init__(model_path: Path)"]
        L4_GET["get_instance()"]
        L4_ENC["encode(s, bos, eos, allowed_special, disallowed_special)"]
        L4_DEC["decode(t: Sequence[int])"]
        L4_SPLIT["_split_whitespaces_or_nonwhitespaces()"]
    end
    
    subgraph "Shared Attributes"
        SPECIAL_TOKENS["special_tokens: Dict[str, int]"]
        MODEL["model: tiktoken.Encoding"]
        N_WORDS["n_words: int"]
        BOS_ID["bos_id: int"]
        EOS_ID["eos_id: int"]
        STOP_TOKENS["stop_tokens: List[int]"]
    end
    
    L3_INIT --> SPECIAL_TOKENS
    L4_INIT --> SPECIAL_TOKENS
    L3_INIT --> MODEL
    L4_INIT --> MODEL
    
    SPECIAL_TOKENS --> BOS_ID
    SPECIAL_TOKENS --> EOS_ID
    SPECIAL_TOKENS --> STOP_TOKENS
```

Sources: [models/llama3/tokenizer.py:46-117](), [models/llama4/tokenizer.py:113-180]()

### Key Differences Between Versions

| Aspect | Llama 3 | Llama 4 |
|--------|---------|---------|
| Reserved Special Tokens | 256 | 2048 |
| Pattern Regex | Custom regex pattern | `O200K_PATTERN` |
| Vision Support | Basic `<|image|>` token | Comprehensive vision tokens |
| Reasoning Support | None | Dedicated reasoning tokens |
| Post-training Tokens | None | Extensive post-training vocabulary |

Sources: [models/llama3/tokenizer.py:53-55](), [models/llama4/tokenizer.py:120-122]()

## Special Token System

The special token system provides structured vocabularies for different model capabilities and use cases.

### Llama 4 Special Token Categories

```mermaid
graph TB
    subgraph "BASIC_SPECIAL_TOKENS"
        B1["<|begin_of_text|>"]
        B2["<|end_of_text|>"]
        B3["<|fim_prefix|>"]
        B4["<|fim_middle|>"]
        B5["<|fim_suffix|>"]
    end
    
    subgraph "LLAMA4_TEXT_POST_TRAIN_SPECIAL_TOKENS"
        T1["<|header_start|>"]
        T2["<|header_end|>"]
        T3["<|eom|>"]
        T4["<|eot|>"]
        T5["<|step|>"]
        T6["<|python_start|>"]
        T7["<|python_end|>"]
        T8["<|finetune_right_pad|>"]
    end
    
    subgraph "LLAMA4_VISION_SPECIAL_TOKENS"
        V1["<|image_start|>"]
        V2["<|image_end|>"]
        V3["<|tile_x_separator|>"]
        V4["<|tile_y_separator|>"]
        V5["<|image|>"]
        V6["<|patch|>"]
    end
    
    subgraph "LLAMA4_REASONING_SPECIAL_TOKENS"
        R1["<|reasoning_thinking_start|>"]
        R2["<|reasoning_thinking_end|>"]
    end
    
    subgraph "Token ID Ranges"
        BASIC_RANGE["200000-200004"]
        TEXT_RANGE["200005-200079"]
        VISION_RANGE["200080-201133"]
        REASONING_RANGE["201134-201143"]
    end
    
    B1 --> BASIC_RANGE
    T1 --> TEXT_RANGE
    V1 --> VISION_RANGE
    R1 --> REASONING_RANGE
```

Sources: [models/llama4/tokenizer.py:48-102]()

### Llama 3 Special Token Set

```mermaid
graph TB
    subgraph "Llama3_Special_Tokens"
        L3_1["<|begin_of_text|>"]
        L3_2["<|end_of_text|>"]
        L3_3["<|finetune_right_pad_id|>"]
        L3_4["<|step_id|>"]
        L3_5["<|start_header_id|>"]
        L3_6["<|end_header_id|>"]
        L3_7["<|eom_id|>"]
        L3_8["<|eot_id|>"]
        L3_9["<|python_tag|>"]
        L3_10["<|image|>"]
    end
    
    subgraph "Reserved_Tokens"
        RES["<|reserved_special_token_N|><br/>N = 2 to 255"]
    end
    
    L3_1 --> RES
    L3_10 --> RES
```

Sources: [models/llama3/tokenizer.py:77-94]()

## Encoding and Decoding Process

The encoding process converts text strings into token ID sequences, while decoding reverses this process. Both tokenizers implement chunking mechanisms to handle large inputs efficiently.

**Encoding Pipeline**
```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["Raw Text String"]
        CHUNK["Chunk Text<br/>TIKTOKEN_MAX_ENCODE_CHARS=400000"]
        SPLIT["Split Whitespace/Non-whitespace<br/>MAX_NO_WHITESPACES_CHARS=25000"]
    end
    
    subgraph "Tokenization"
        TIK_ENC["tiktoken.encode()"]
        SPECIAL_HANDLING["Handle allowed_special<br/>disallowed_special"]
        TOKEN_LIST["Token ID List"]
    end
    
    subgraph "Post-processing"
        BOS_CHECK["Add BOS if bos=True"]
        EOS_CHECK["Add EOS if eos=True"]
        FINAL["Final Token Sequence"]
    end
    
    INPUT --> CHUNK
    CHUNK --> SPLIT
    SPLIT --> TIK_ENC
    TIK_ENC --> SPECIAL_HANDLING
    SPECIAL_HANDLING --> TOKEN_LIST
    TOKEN_LIST --> BOS_CHECK
    BOS_CHECK --> EOS_CHECK
    EOS_CHECK --> FINAL
```

Sources: [models/llama3/tokenizer.py:118-172](), [models/llama4/tokenizer.py:181-235]()

### Chunking Strategy

Both tokenizers implement identical chunking logic to handle tiktoken's character limits:

1. **Primary Chunking**: Split input into chunks of `TIKTOKEN_MAX_ENCODE_CHARS` (400,000 characters)
2. **Secondary Splitting**: Use `_split_whitespaces_or_nonwhitespaces()` to prevent excessive consecutive whitespace/non-whitespace sequences exceeding `MAX_NO_WHITESPACES_CHARS` (25,000 characters)

Sources: [models/llama3/tokenizer.py:188-209](), [models/llama4/tokenizer.py:251-272]()

## BPE File Loading

The `load_bpe_file` utility function provides the foundation for both tokenizers by loading Byte Pair Encoding model files.

**BPE Loading Process**
```mermaid
graph LR
    subgraph "File Processing"
        BPE_FILE["tokenizer.model"]
        READ_LINES["Read UTF-8 Lines"]
        PARSE["Parse token rank pairs"]
    end
    
    subgraph "Data Structure"
        MERGEABLE["mergeable_ranks<br/>Dict[bytes, int]"]
        BASE64_DEC["base64.b64decode(token)"]
        RANK_INT["int(rank)"]
    end
    
    subgraph "Error Handling"
        SKIP_EMPTY["Skip empty lines"]
        LOG_WARN["Log parsing warnings"]
        CONTINUE["Continue on errors"]
    end
    
    BPE_FILE --> READ_LINES
    READ_LINES --> PARSE
    PARSE --> BASE64_DEC
    BASE64_DEC --> RANK_INT
    RANK_INT --> MERGEABLE
    
    PARSE --> SKIP_EMPTY
    PARSE --> LOG_WARN
    LOG_WARN --> CONTINUE
```

Sources: [models/tokenizer_utils.py:15-40]()

## Integration with Model Generation

The tokenization system integrates with the broader model ecosystem through well-defined interfaces and singleton patterns.

**Integration Architecture**
```mermaid
graph TB
    subgraph "Client Code"
        CLI_SCRIPTS["CLI Scripts"]
        PYTHON_API["Python APIs"]
        GEN_ENGINES["Generation Engines"]
    end
    
    subgraph "Tokenizer Access"
        L3_INSTANCE["Llama3.Tokenizer.get_instance()"]
        L4_INSTANCE["Llama4.Tokenizer.get_instance()"]
        SINGLETON["_INSTANCE global variable"]
    end
    
    subgraph "File System"
        L3_MODEL["models/llama3/tokenizer.model"]
        L4_MODEL["models/llama4/tokenizer.model"]
    end
    
    CLI_SCRIPTS --> L3_INSTANCE
    CLI_SCRIPTS --> L4_INSTANCE
    PYTHON_API --> L3_INSTANCE
    PYTHON_API --> L4_INSTANCE
    GEN_ENGINES --> L3_INSTANCE
    GEN_ENGINES --> L4_INSTANCE
    
    L3_INSTANCE --> SINGLETON
    L4_INSTANCE --> SINGLETON
    L3_INSTANCE --> L3_MODEL
    L4_INSTANCE --> L4_MODEL
```

Sources: [models/llama3/tokenizer.py:57-63](), [models/llama4/tokenizer.py:124-130]()

### Key Integration Points

Both tokenizers provide essential attributes for model generation:

- `bos_id`, `eos_id`: Sequence boundary tokens
- `eot_id`, `eom_id`: Turn/message boundary tokens  
- `pad_id`: Padding token for batch processing
- `stop_tokens`: List of tokens that indicate generation completion
- `thinking_start_id`, `thinking_end_id`: Reasoning boundary tokens (Llama 4 only)

Sources: [models/llama3/tokenizer.py:105-116](), [models/llama4/tokenizer.py:164-179]()

---

# Page: Quantization and Optimization

# Quantization and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3/tokenizer.py](models/llama3/tokenizer.py)
- [models/llama4/generation.py](models/llama4/generation.py)
- [models/llama4/quantization/loader.py](models/llama4/quantization/loader.py)
- [models/llama4/scripts/quantize.py](models/llama4/scripts/quantize.py)
- [models/llama4/tokenizer.py](models/llama4/tokenizer.py)
- [models/tokenizer_utils.py](models/tokenizer_utils.py)

</details>



This document covers the quantization and optimization systems in the llama-models repository, focusing on model weight quantization techniques for efficient deployment. The system supports FP8 and INT4 quantization schemes specifically designed for Mixture of Experts (MoE) models in Llama 4, enabling significant memory reduction and improved inference performance.

For information about model loading and checkpoint management, see [Model Loading and Generation](#6). For details about the Transformer architecture and MoE implementation, see [Model Architecture](#3).

## Quantization Modes

The system supports two primary quantization modes defined in the `QuantizationMode` enumeration:

| Mode | Description | Target Layers | Precision |
|------|-------------|---------------|-----------|
| `fp8_mixed` | FP8 quantization with mixed precision | MoE experts (excluding first/last layers) | 8-bit floating point |
| `int4_mixed` | INT4 quantization with BF16 activations | MoE experts + shared experts | 4-bit integer weights |

Both modes apply quantization selectively to MoE (Mixture of Experts) layers while preserving full precision for attention mechanisms and embedding layers. The `fp8_mixed` mode skips the first and last transformer layers to maintain model quality, while `int4_mixed` quantizes all MoE components including shared experts.

**Quantization Mode Selection**
```mermaid
graph TD
    Model["Transformer Model"] --> Check{"MoE Layer?"}
    Check -->|No| Skip["Skip Quantization"]
    Check -->|Yes| Mode{"Quantization Mode"}
    
    Mode --> FP8["fp8_mixed"]
    Mode --> INT4["int4_mixed"]
    
    FP8 --> FirstLast{"First/Last Layer?"}
    FirstLast -->|Yes| Skip
    FirstLast -->|No| FP8Quant["Apply FP8 Quantization"]
    
    INT4 --> INT4Quant["Apply INT4 Quantization"]
    INT4 --> SharedQuant["Quantize Shared Experts"]
    
    FP8Quant --> ExpertWeights["w1, w2, w3 Weights"]
    INT4Quant --> ExpertWeights
    SharedQuant --> SharedWeights["Shared Expert Weights"]
```

Sources: [models/llama4/quantization/loader.py:64-74](), [models/llama4/quantization/loader.py:146-153]()

## Quantization Workflow

The quantization process operates through two distinct pathways: pre-quantization of checkpoints and runtime quantization during model loading.

**Pre-Quantization Pipeline**
```mermaid
graph LR
    BF16["BF16 Checkpoint"] --> Script["ffn_quantize Script"]
    Script --> QWeights["Quantized Weights<br/>consolidated.XX.pth"]
    Script --> Scales["Scale Files<br/>fp8_scales_X.pt<br/>int4_scales_X.pt"]
    
    QWeights --> Loader["convert_to_quantized_model"]
    Scales --> Loader
    Loader --> OptModel["Optimized Model"]
    
    subgraph "Quantization Operations"
        FP8Op["fbgemm.quantize_fp8_per_row"]
        INT4Op["int4_row_quantize + pack_int4"]
    end
    
    Script --> FP8Op
    Script --> INT4Op
```

Sources: [models/llama4/scripts/quantize.py:45-62](), [models/llama4/scripts/quantize.py:143-171]()

### Pre-Quantization Process

The `ffn_quantize` function in [models/llama4/scripts/quantize.py:45-213]() handles offline quantization of model checkpoints. This process:

1. **Loads Model**: Reads BF16 checkpoint and model parameters
2. **Identifies MoE Layers**: Processes only `TransformerBlock` instances with `MoE` feed-forward networks
3. **Applies Quantization**: Uses specialized operators for weight quantization
4. **Saves Artifacts**: Produces quantized weights and separate scale files

The quantization targets three weight matrices in each MoE expert: `w1`, `w2`, and `w3`, corresponding to the SwiGLU feed-forward network components.

### Runtime Quantization

The `convert_to_quantized_model` function in [models/llama4/quantization/loader.py:46-171]() handles quantization during model loading:

```mermaid
graph TD
    LoadModel["Load BF16 Model"] --> CheckScales{"Pre-computed<br/>Scales Exist?"}
    
    CheckScales -->|Yes| LoadScales["Load Scale Files"]
    CheckScales -->|No| RuntimeQuant["Runtime Quantization"]
    
    LoadScales --> ApplyQuant["apply_quantization"]
    RuntimeQuant --> ApplyQuant
    
    ApplyQuant --> ReplaceWeights["Replace Expert Weights"]
    ReplaceWeights --> ReplaceOps["Replace Forward Methods"]
    
    ReplaceOps --> BatchedSwiGLU["experts_batched_swiglu_wrapper"]
    ReplaceOps --> SharedSwiGLU["swiglu_wrapper_no_reduce"]
    
    BatchedSwiGLU --> OptModel["Optimized Model"]
    SharedSwiGLU --> OptModel
```

Sources: [models/llama4/quantization/loader.py:77-117](), [models/llama4/quantization/loader.py:123-155]()

## MoE-Specific Optimizations

The quantization system includes specialized optimizations for Mixture of Experts architectures, replacing standard forward methods with quantized implementations.

### Expert Weight Organization

MoE expert weights undergo specific transformations during quantization:

| Original Key | Quantized Key | Transformation |
|--------------|---------------|----------------|
| `w1` | `moe_w_in_eD_F` | Transpose + Reshape |
| `w2` | `moe_w_out_eF_D` | Transpose + Reshape |
| `w3` | `moe_w_swiglu_eD_F` | Transpose + Reshape |

The weights are transposed from `(experts, dim, ff_dim)` to `(experts, ff_dim, dim)` for efficient batched operations, then reshaped to 2D format for storage compatibility.

### Optimized Forward Methods

**Batched Expert Processing**
```mermaid
graph LR
    Input["x: (e, g, D)"] --> W1["bmm_nt(x, w1)"]
    Input --> W3["bmm_nt(x, w3)"]
    
    W1 --> SiLU["F.silu()"]
    SiLU --> Multiply["* w3_out"]
    W3 --> Multiply
    
    Multiply --> W2["bmm_nt(middle, w2)"]
    W2 --> Output["Output: (e, g, D)"]
    
    subgraph "experts_batched_swiglu_wrapper"
        W1
        W3
        SiLU
        Multiply
        W2
    end
```

Sources: [models/llama4/quantization/loader.py:33-44](), [models/llama4/quantization/loader.py:132]()

The `experts_batched_swiglu_wrapper` function replaces the standard MoE expert forward method, enabling efficient batched processing of multiple experts using the `bmm_nt` (batch matrix multiply, no transpose) operation from the quantization implementations.

### Shared Expert Optimization

For INT4 mixed mode, shared experts receive additional optimization through the `swiglu_wrapper_no_reduce` method:

```python
# Applied to shared experts in int4_mixed mode
moe.shared_expert.forward = swiglu_wrapper_no_reduce.__get__(moe.shared_expert)
```

This wrapper uses the `ffn_swiglu` function to efficiently compute the SwiGLU activation with quantized weights.

Sources: [models/llama4/quantization/loader.py:24-31](), [models/llama4/quantization/loader.py:148]()

## Integration with Model Loading

Quantization integrates seamlessly with the model loading process in the `Llama4.build` method. The system detects quantization modes and automatically applies the appropriate optimizations:

**Model Build Process with Quantization**
```mermaid
graph TD
    Build["Llama4.build()"] --> CheckQuant{"Quantization Mode?"}
    
    CheckQuant -->|None| StandardLoad["Standard Loading"]
    CheckQuant -->|fp8/int4_mixed| QuantLoad["Quantized Loading"]
    
    StandardLoad --> SetDefault1["torch.cuda.BFloat16Tensor"]
    QuantLoad --> SetDefault2["torch.BFloat16Tensor"]
    
    SetDefault1 --> CreateModel1["Transformer(model_args)"]
    SetDefault2 --> CreateModel2["Transformer(model_args)"]
    
    CreateModel1 --> LoadState1["model.load_state_dict()"]
    CreateModel2 --> LoadState2["model.load_state_dict()"]
    
    LoadState2 --> ConvertQuant["convert_to_quantized_model()"]
    ConvertQuant --> FinalModel["Optimized Llama4"]
    LoadState1 --> FinalModel
```

Sources: [models/llama4/generation.py:89-107]()

The quantization path sets the default tensor type to CPU BFloat16 initially, loads the standard model architecture, then applies quantization optimizations before moving the final model to CUDA.

## Performance Considerations

### FBGEMM Integration

The system leverages FBGEMM for efficient quantization operations:

```python
# FP8 quantization using FBGEMM
wq, w_scale = torch.ops.fbgemm.quantize_fp8_per_row(weight)

# Batched matrix multiplication
from ...quantize_impls import bmm_nt
middle_out = bmm_nt(x, w1)  # Efficient batch MM
```

The quantization script validates FBGEMM availability and provides appropriate error messages when the optimized operators are unavailable.

Sources: [models/llama4/scripts/quantize.py:22-28](), [models/llama4/quantization/loader.py:40]()

### Memory and Compute Optimizations

**Quantization Benefits**
```mermaid
graph TB
    BF16["BF16 Weights<br/>16 bits per parameter"] --> Quant{"Quantization"}
    
    Quant --> FP8["FP8 Weights<br/>8 bits per parameter<br/>50% memory reduction"]
    Quant --> INT4["INT4 Weights<br/>4 bits per parameter<br/>75% memory reduction"]
    
    FP8 --> FP8Compute["Specialized FP8 Compute<br/>bmm_nt operations"]
    INT4 --> INT4Compute["Packed INT4 Storage<br/>int4_row_quantize"]
    
    FP8Compute --> Performance["Improved Throughput<br/>Reduced Memory Bandwidth"]
    INT4Compute --> Performance
```

The quantization system provides substantial memory savings while maintaining computational efficiency through specialized operators. The `bmm_nt` operation and packed INT4 storage formats ensure that the quantized models achieve better performance than naive implementations.

Sources: [models/llama4/quantization/loader.py:174-226](), [models/llama4/scripts/quantize.py:149-171]()

---

# Page: Model Loading and Generation

# Model Loading and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/checkpoint.py](models/checkpoint.py)
- [models/llama3/quantization/loader.py](models/llama3/quantization/loader.py)
- [models/llama3/tests/api/test_generation.py](models/llama3/tests/api/test_generation.py)
- [models/llama4/generation.py](models/llama4/generation.py)
- [models/llama4/quantization/loader.py](models/llama4/quantization/loader.py)

</details>



This document covers the model loading process, generation APIs, and checkpoint management systems in the llama-models repository. It explains how models are instantiated, loaded from checkpoints, and used for text generation across different Llama model versions.

For information about the underlying transformer architecture, see [Model Architecture](#3). For details about quantization techniques, see [Quantization and Optimization](#5). For command-line usage of generation, see [Command Line Scripts](#7).

## Model Loading Architecture

The model loading system provides a unified interface for instantiating different Llama model versions while handling distributed training setup, checkpoint loading, and optional quantization.

### Loading Process Overview

```mermaid
graph TD
    Build["build()"] --> DistInit["torch.distributed.init_process_group()"]
    DistInit --> MPInit["initialize_model_parallel()"]
    MPInit --> LoadCkpt["Load Checkpoint Files"]
    LoadCkpt --> ParseParams["Parse params.json"]
    ParseParams --> CreateArgs["ModelArgs Creation"]
    CreateArgs --> TokenizerInit["Tokenizer.get_instance()"]
    TokenizerInit --> StateDict["maybe_reshard_state_dict()"]
    StateDict --> QuantCheck{"Quantization\nMode?"}
    QuantCheck -->|"fp8_mixed/int4_mixed"| QuantLoad["convert_to_quantized_model()"]
    QuantCheck -->|"None"| StandardLoad["model.load_state_dict()"]
    QuantLoad --> Instance["Llama3/Llama4 Instance"]
    StandardLoad --> Instance
    Instance --> ChatFormat["ChatFormat Initialization"]
```

**Model Loading Flow**
Sources: [models/llama4/generation.py:38-111](), [models/llama3/tests/api/test_generation.py:32-41]()

### Build Method Interface

Both `Llama3` and `Llama4` classes expose a static `build()` method that serves as the primary entry point for model instantiation:

| Parameter | Type | Description |
|-----------|------|-------------|
| `ckpt_dir` | `str` | Path to checkpoint directory containing `.pth` files and `params.json` |
| `max_seq_len` | `int` | Maximum sequence length for generation |
| `max_batch_size` | `int` | Maximum batch size for inference |
| `world_size` | `Optional[int]` | Model parallel world size (defaults to `WORLD_SIZE` env var) |
| `quantization_mode` | `Optional[QuantizationMode]` | Quantization scheme to apply |
| `seed` | `int` | Random seed for generation (default: 1) |

The build process handles distributed setup automatically by initializing NCCL process groups and model parallelism if not already configured.

Sources: [models/llama4/generation.py:38-52](), [models/llama3/tests/api/test_generation.py:32-41]()

## Checkpoint Management and Resharding

The checkpoint loading system supports dynamic model parallel resharding, allowing checkpoints saved with different parallelism configurations to be loaded in different environments.

### Resharding Process

```mermaid
graph LR
    CkptFiles["Checkpoint Files\n*.pth"] --> MapRanks["map_mp_rank()"]
    MapRanks --> LoadShards["Load State Dicts"]
    LoadShards --> MoEConvert{"MoE Model?"}
    MoEConvert -->|"Yes"| MoEWeights["convert_moe_weights()"]
    MoEConvert -->|"No"| ReshardMP["reshard_mp()"]
    MoEWeights --> ReshardMP
    ReshardMP --> RegexMatch["Weight Key Regex Matching"]
    RegexMatch --> ConcatChunk["concat_or_chunk()"]
    ConcatChunk --> FinalState["Final State Dict"]
```

**Checkpoint Resharding Pipeline**
Sources: [models/checkpoint.py:34-69](), [models/checkpoint.py:100-156]()

### Weight Key Classification

The resharding system classifies model weights into row-parallel and column-parallel categories using regex patterns:

**Row-parallel weights** (`_WEIGHT_ROW_KEY`):
- `feed_forward.w2`
- `attention.wo` 
- `feed_forward.experts.(moe_w_in_eD_F|moe_w_swiglu_eD_F)`

**Column-parallel weights** (`_WEIGHT_COLUMN_KEY`):
- `feed_forward.(w1|w3)`
- `attention.(wk|wq|wv|wqkv).weight`
- `tok_embeddings.weight`
- `output`

This classification determines how tensors are concatenated or chunked during resharding operations.

Sources: [models/checkpoint.py:71-98](), [models/checkpoint.py:117-141]()

## Quantization Loading

The quantization loading system converts standard BFloat16 models to optimized FP8 or INT4 representations for efficient inference.

### Quantization Modes

```mermaid
graph TD
    QuantMode{"quantization_mode"}
    QuantMode -->|"fp8_mixed"| FP8Path["FP8 Quantization Path"]
    QuantMode -->|"int4_mixed"| INT4Path["INT4 Quantization Path"] 
    QuantMode -->|"None"| StandardPath["Standard Loading"]
    
    FP8Path --> FP8Check{"fp8_scales_*.pt\nexists?"}
    FP8Check -->|"Yes"| LoadFP8["load_fp8()"]
    FP8Check -->|"No"| QuantizeFP8["quantize_fp8()"]
    
    INT4Path --> INT4Check{"int4_scales_*.pt\nexists?"}
    INT4Check -->|"Yes"| LoadINT4["load_int4()"]
    INT4Check -->|"No"| QuantizeINT4["quantize_int4()"]
    
    LoadFP8 --> ConvertModel["convert_to_quantized_model()"]
    QuantizeFP8 --> ConvertModel
    LoadINT4 --> ConvertModel  
    QuantizeINT4 --> ConvertModel
```

**Quantization Loading Decision Tree**
Sources: [models/llama4/quantization/loader.py:46-170](), [models/llama3/quantization/loader.py:38-96]()

### Quantization Application

For Llama 4 models with MoE architecture, quantization is applied selectively:

- **MoE experts**: All routed expert weights (`w1`, `w3`, `w2`) are quantized
- **Shared experts**: Quantized only in `int4_mixed` mode
- **Layer selection**: First and last layers are skipped in `fp8_mixed` mode

The system replaces forward methods with optimized quantized implementations like `experts_batched_swiglu_wrapper` and `swiglu_wrapper_no_reduce`.

Sources: [models/llama4/quantization/loader.py:64-74](), [models/llama4/quantization/loader.py:123-156]()

## Generation APIs

The generation system provides three main interfaces for text generation, each optimized for different use cases.

### API Methods

```mermaid
graph LR
    Input["Input Data"] --> APIChoice{"API Selection"}
    APIChoice -->|"Raw Content"| Completion["completion()"]
    APIChoice -->|"Message Dialog"| ChatCompletion["chat_completion()"]  
    APIChoice -->|"LLMInput"| Generate["generate()"]
    
    Completion --> EncodeContent["formatter.encode_content()"]
    ChatCompletion --> EncodeDialog["formatter.encode_dialog_prompt()"]
    EncodeContent --> Generate
    EncodeDialog --> Generate
    
    Generate --> TokenGeneration["Token-by-Token Generation"]
    TokenGeneration --> Results["GenerationResult[]"]
```

**Generation API Flow**
Sources: [models/llama4/generation.py:247-290]()

### Core Generation Method

The `generate()` method implements the core generation logic with the following key features:

| Feature | Implementation |
|---------|---------------|
| **Batching** | Processes multiple inputs simultaneously up to `max_batch_size` |
| **Sampling** | Supports temperature and top-p sampling via `sample_top_p()` |
| **Multimodal** | Handles vision inputs through `MaskedEmbedding` for Llama 4 |
| **Streaming** | Yields `GenerationResult` objects token-by-token |
| **Stop Conditions** | Monitors for EOS tokens and max length limits |

The method maintains token generation state including logprobs, attention masks, and early stopping conditions.

Sources: [models/llama4/generation.py:118-246](), [models/llama4/generation.py:292-314]()

## Generation Pipeline Implementation

The generation pipeline processes inputs through multiple stages from tokenization to final output.

### Token Generation Loop

```mermaid
graph TD
    InitTokens["Initialize Token Matrix\ntorch.full(bsz, total_len, pad_id)"] --> PopulatePrompts["Populate Prompt Tokens"]
    PopulatePrompts --> GenerationLoop["Generation Loop\nfor cur_pos in range(min_prompt_len, total_len)"]
    
    GenerationLoop --> ImageCheck{"Images Present?"}
    ImageCheck -->|"Yes"| VisionEmbed["model.vision_embeddings()"]
    ImageCheck -->|"No"| TransformerInput["TransformerInput Creation"]
    VisionEmbed --> MaskedEmbed["MaskedEmbedding"]
    MaskedEmbed --> TransformerInput
    
    TransformerInput --> ModelForward["model.forward()"]
    ModelForward --> GetLogits["Extract Logits"]
    GetLogits --> SamplingCheck{"temperature > 0?"}
    
    SamplingCheck -->|"Yes"| TopPSample["sample_top_p(probs, top_p)"]
    SamplingCheck -->|"No"| ArgMax["torch.argmax(logits)"]
    TopPSample --> UpdateTokens["Update Token Matrix"]
    ArgMax --> UpdateTokens
    
    UpdateTokens --> ComputeLogprobs["Compute Log Probabilities"]
    ComputeLogprobs --> CheckEOS["Check EOS Tokens"]
    CheckEOS --> YieldResults["Yield GenerationResult[]"]
    YieldResults --> LoopCheck{"All EOS or\nMax Length?"}
    LoopCheck -->|"No"| GenerationLoop
    LoopCheck -->|"Yes"| Complete["Generation Complete"]
```

**Token Generation Pipeline**
Sources: [models/llama4/generation.py:140-246]()

### Generation Result Structure

Each generated token produces a `GenerationResult` containing:

- `token`: Token ID
- `text`: Decoded text representation  
- `source`: Either "input" (echo mode) or "output"
- `logprobs`: Token-level log probabilities (if enabled)
- `batch_idx`: Index in batch
- `finished`: Boolean indicating EOS reached
- `ignore_token`: Skip token in final output

This structure enables streaming generation with fine-grained control over output processing.

Sources: [models/llama4/generation.py:169-180](), [models/llama4/generation.py:228-242]()

### Multimodal Processing

For Llama 4 models, the pipeline supports vision inputs through specialized embedding handling:

1. **Image Detection**: Check for `<|patch|>` tokens in input
2. **Vision Embedding**: Process images via `model.vision_embeddings()`
3. **Masked Integration**: Combine text and vision embeddings using `MaskedEmbedding`
4. **Unified Forward**: Pass combined embeddings through transformer

This allows seamless text and image processing within the generation pipeline.

Sources: [models/llama4/generation.py:185-196]()

---

# Page: Command Line Scripts

# Command Line Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3/scripts/chat_completion.py](models/llama3/scripts/chat_completion.py)
- [models/llama3/scripts/completion.py](models/llama3/scripts/completion.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document covers the command line scripts provided by the llama-models repository for interacting with Llama models. These scripts provide convenient entry points for text generation, chat completion, and multimodal tasks without requiring direct Python API usage.

For information about the underlying generation APIs and model loading, see [Model Loading and Generation](#6). For details about prompt formatting used by these scripts, see [Prompt Formats](#8).

## Overview

The repository provides six main CLI scripts that are automatically installed as system commands when the package is installed. These scripts offer standardized interfaces for different generation tasks across Llama model versions.

## Available Scripts

### Script Entry Points

The CLI scripts are defined as console entry points in the package configuration:

| Script Name | Module Path | Purpose |
|-------------|-------------|---------|
| `example_chat_completion` | `llama_models.scripts.example_chat_completion:main` | Basic chat completion interface |
| `example_text_completion` | `llama_models.scripts.example_text_completion:main` | Basic text completion interface |
| `multimodal_example_chat_completion` | `llama_models.scripts.multimodal_example_chat_completion:main` | Chat completion with image support |
| `multimodal_example_text_completion` | `llama_models.scripts.multimodal_example_text_completion:main` | Text completion with image support |
| `llama4_chat_completion` | `llama_models.llama4.scripts.chat_completion:main` | Llama 4 specific chat completion |
| `llama4_completion` | `llama_models.llama4.scripts.completion:main` | Llama 4 specific text completion |

Sources: [pyproject.toml:27-33]()

### Script Architecture

```mermaid
graph TB
    subgraph "CLI Entry Points"
        CC["example_chat_completion"]
        TC["example_text_completion"]
        MCC["multimodal_example_chat_completion"]
        MTC["multimodal_example_text_completion"]
        L4CC["llama4_chat_completion"]
        L4C["llama4_completion"]
    end
    
    subgraph "Core Functions"
        MAIN["main()"]
        RUN_MAIN["run_main()"]
        FIRE["fire.Fire()"]
    end
    
    subgraph "Model Systems"
        LLAMA3["Llama3.build()"]
        LLAMA4["Llama4 generation"]
        DEVICE["get_device()"]
    end
    
    subgraph "Generation APIs"
        CHAT_COMP["chat_completion()"]
        COMPLETION["completion()"]
        TOKEN_RES["token_results"]
    end
    
    CC --> MAIN
    TC --> MAIN
    MCC --> MAIN
    MTC --> MAIN
    L4CC --> MAIN
    L4C --> MAIN
    
    MAIN --> FIRE
    FIRE --> RUN_MAIN
    RUN_MAIN --> DEVICE
    RUN_MAIN --> LLAMA3
    RUN_MAIN --> LLAMA4
    
    LLAMA3 --> CHAT_COMP
    LLAMA3 --> COMPLETION
    LLAMA4 --> CHAT_COMP
    LLAMA4 --> COMPLETION
    
    CHAT_COMP --> TOKEN_RES
    COMPLETION --> TOKEN_RES
```

Sources: [models/llama3/scripts/chat_completion.py:120-125](), [models/llama3/scripts/completion.py:92-97](), [pyproject.toml:27-33]()

## Common Parameters

All CLI scripts share common parameters for model configuration and generation control:

### Model Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ckpt_dir` | str | Required | Path to model checkpoint directory |
| `max_seq_len` | int | 512 | Maximum sequence length for generation |
| `max_batch_size` | int | 4 | Maximum batch size for processing |
| `world_size` | Optional[int] | None | Number of GPUs for distributed inference |
| `quantization_mode` | Optional[str] | None | Quantization mode (e.g., "fp8", "int4") |

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temperature` | float | 0.6 | Sampling temperature for randomness control |
| `top_p` | float | 0.9 | Nucleus sampling probability threshold |
| `max_gen_len` | int | max_seq_len | Maximum length of generated text |

Sources: [models/llama3/scripts/chat_completion.py:37-45](), [models/llama3/scripts/completion.py:38-46]()

## Device Detection and Configuration

### Automatic Device Selection

```mermaid
graph TD
    START["get_device()"]
    ENV_CHECK["Check DEVICE env var"]
    CUDA_CHECK["torch.cuda.is_available()"]
    XPU_CHECK["torch.xpu.is_available()"]
    
    ENV_SET["Return os.environ['DEVICE']"]
    CUDA_DEV["Return 'cuda'"]
    XPU_DEV["Return 'xpu'"]
    CPU_DEV["Return 'cpu'"]
    
    START --> ENV_CHECK
    ENV_CHECK -->|Set| ENV_SET
    ENV_CHECK -->|Not Set| CUDA_CHECK
    CUDA_CHECK -->|Available| CUDA_DEV
    CUDA_CHECK -->|Not Available| XPU_CHECK
    XPU_CHECK -->|Available| XPU_DEV
    XPU_CHECK -->|Not Available| CPU_DEV
```

The scripts automatically detect the best available compute device using the following priority:
1. Environment variable `DEVICE` if set
2. CUDA GPU if available
3. Intel XPU if available  
4. CPU as fallback

Sources: [models/llama3/scripts/chat_completion.py:27-35](), [models/llama3/scripts/completion.py:28-36]()

## Chat Completion Scripts

### Dialog Structure

Chat completion scripts process conversations as lists of `RawMessage` objects with different roles:

```mermaid
graph LR
    subgraph "Dialog Examples"
        D1["Single User Query"]
        D2["Multi-turn Conversation"]
        D3["System Prompt + User"]
        D4["Multimodal Input"]
    end
    
    subgraph "Message Components"
        ROLE["role: system|user|assistant"]
        CONTENT["content: str|List[RawTextItem|RawMediaItem]"]
        STOP["stop_reason: StopReason"]
    end
    
    subgraph "Processing Flow"
        BATCH["batch: List[Dialog]"]
        CHAT_API["generator.chat_completion()"]
        RESULTS["Iterator[List[TokenResult]]"]
    end
    
    D1 --> ROLE
    D2 --> ROLE
    D3 --> ROLE
    D4 --> ROLE
    ROLE --> CONTENT
    CONTENT --> STOP
    
    ROLE --> BATCH
    BATCH --> CHAT_API
    CHAT_API --> RESULTS
```

### Example Dialog Types

The chat completion scripts demonstrate several dialog patterns:

1. **Simple User Query**: Single message requesting information
2. **Multi-turn Conversation**: Assistant response followed by follow-up question
3. **System Prompt**: System message defining assistant behavior
4. **Multimodal Input**: Combined text and image content

Sources: [models/llama3/scripts/chat_completion.py:55-84]()

### Multimodal Support

Scripts automatically detect vision capabilities and include image examples:

```python
if generator.args.vision_chunk_size > 0:
    # Add image dialog example
```

Images are loaded as `RawMediaItem` objects with `BytesIO` data streams.

Sources: [models/llama3/scripts/chat_completion.py:85-99]()

## Text Completion Scripts

### Completion Content Types

Text completion scripts handle various input formats:

```mermaid
graph TD
    subgraph "Content Types"
        TEXT["Plain Text Strings"]
        INTERLEAVED["Interleaved Text + Media"]
        MEDIA["RawMediaItem Objects"]
    end
    
    subgraph "Processing"
        BATCH_PREP["Prepare batch: [content]"]
        COMPLETION_API["generator.completion()"]
        TOKEN_STREAM["Stream token results"]
        OUTPUT["Print generated text"]
    end
    
    TEXT --> BATCH_PREP
    INTERLEAVED --> BATCH_PREP
    MEDIA --> BATCH_PREP
    
    BATCH_PREP --> COMPLETION_API
    COMPLETION_API --> TOKEN_STREAM
    TOKEN_STREAM --> OUTPUT
```

### Example Completion Prompts

The completion scripts include diverse prompt examples:
- Sentence continuation
- Translation patterns
- Number sequences
- Creative prompts
- Multimodal descriptions (if vision enabled)

Sources: [models/llama3/scripts/completion.py:56-75]()

## Generation Flow and Output

### Token Streaming Process

```mermaid
graph LR
    subgraph "Generation Loop"
        START["Start Generation"]
        ITER["for token_results in generator"]
        GET_RESULT["result = token_results[0]"]
        CHECK_FINISH["if result.finished"]
        PRINT_TOKEN["print(result.text)"]
        CONTINUE["Continue Loop"]
        END_GEN["Break Loop"]
    end
    
    START --> ITER
    ITER --> GET_RESULT
    GET_RESULT --> CHECK_FINISH
    CHECK_FINISH -->|False| PRINT_TOKEN
    PRINT_TOKEN --> CONTINUE
    CONTINUE --> ITER
    CHECK_FINISH -->|True| END_GEN
```

All scripts use streaming generation with real-time token output:
1. Generator returns iterator over token results
2. Each result contains partial text and completion status
3. Text is printed immediately with colored output (`termcolor`)
4. Loop breaks when `result.finished` is True

Sources: [models/llama3/scripts/chat_completion.py:106-117](), [models/llama3/scripts/completion.py:79-90]()

## Usage Examples

### Basic Chat Completion
```bash
example_chat_completion --ckpt_dir /path/to/model --temperature 0.8 --max_seq_len 1024
```

### Text Completion with Quantization
```bash
example_text_completion --ckpt_dir /path/to/model --quantization_mode fp8 --max_batch_size 8
```

### Multimodal Chat (if vision enabled)
```bash
multimodal_example_chat_completion --ckpt_dir /path/to/multimodal_model --temperature 0.7
```

### Llama 4 Specific Scripts
```bash
llama4_chat_completion --ckpt_dir /path/to/llama4_model
llama4_completion --ckpt_dir /path/to/llama4_model
```

Sources: [models/llama3/scripts/chat_completion.py:46-53](), [models/llama3/scripts/completion.py:47-54]()

---

# Page: Prompt Formats

# Prompt Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3_3/LICENSE](models/llama3_3/LICENSE)
- [models/llama3_3/MODEL_CARD.md](models/llama3_3/MODEL_CARD.md)
- [models/llama3_3/USE_POLICY.md](models/llama3_3/USE_POLICY.md)
- [models/llama3_3/prompt_format.md](models/llama3_3/prompt_format.md)
- [models/llama4/prompt_format.md](models/llama4/prompt_format.md)

</details>



This document specifies the prompt formatting requirements and conventions for different Llama model versions. It covers special token usage, message structure, role definitions, and interaction patterns for text conversations, tool calling, and multimodal inputs.

For information about tokenization processes and encoding schemes, see [Tokenization System](#4). For details about tool integration and function calling mechanics, see [Tool Integration](#9).

## Overview

The Llama prompt format system uses special tokens to structure conversations and define message boundaries. Each model version implements specific token vocabularies and formatting conventions that enable different capabilities such as multi-turn conversations, tool calling, and multimodal processing.

```mermaid
graph TD
    subgraph "Prompt Format System"
        ST["Special Tokens"] --> MF["Message Formatting"]
        ROLES["Role Definitions"] --> MF
        MF --> CF["Conversation Flows"]
        CF --> TC["Tool Calling"]
        CF --> MM["Multimodal Input"]
    end
    
    subgraph "Model Versions"
        L33["Llama 3.3<br/>text + tools"]
        L4["Llama 4<br/>multimodal + tools"]
    end
    
    ST --> L33
    ST --> L4
    ROLES --> L33
    ROLES --> L4
    TC --> L33
    TC --> L4
    MM --> L4
```

**Diagram: Prompt Format System Architecture**

Sources: [models/llama3_3/prompt_format.md:1-480](), [models/llama4/prompt_format.md:1-119]()

## Special Tokens Reference

### Llama 3.3 Tokens

| Token | Purpose | Usage Context |
|-------|---------|---------------|
| `<|begin_of_text|>` | Prompt start marker | All conversations |
| `<|end_of_text|>` | Generation termination | Base models only |
| `<|start_header_id|>` / `<|end_header_id|>` | Role enclosure | Message headers |
| `<|eot_id|>` | End of turn | Conversation completion |
| `<|eom_id|>` | End of message | Tool interaction continuation |
| `<|python_tag|>` | Tool call marker | Built-in tool responses |
| `<|finetune_right_pad_id|>` | Padding token | Batch processing |

### Llama 4 Tokens

| Token | Purpose | Usage Context |
|-------|---------|---------------|
| `<|begin_of_text|>` | Prompt start marker | All conversations |
| `<|end_of_text|>` | Generation termination | Base models only |
| `<|header_start|>` / `<|header_end|>` | Role enclosure | Message headers |
| `<|eot|>` | End of turn | Conversation completion |
| `<|image_start|>` / `<|image_end|>` | Image data boundaries | Multimodal input |
| `<|patch|>` | Image tile piece | Vision processing |
| `<|tile_x_separator|>` / `<|tile_y_separator|>` | Image tile separators | Large image processing |
| `<|image|>` | Image scale separator | Full/downscaled image boundary |

```mermaid
graph LR
    subgraph "Token Structure Flow"
        BOT["<|begin_of_text|>"] --> HS["Header Start"]
        HS --> ROLE["Role Content"]
        ROLE --> HE["Header End"]
        HE --> MSG["Message Content"]
        MSG --> EOT["End Token"]
    end
    
    subgraph "Llama 3.3"
        HS33["<|start_header_id|>"] --> HE33["<|end_header_id|>"]
        HE33 --> EOT33["<|eot_id|>"]
    end
    
    subgraph "Llama 4"
        HS4["<|header_start|>"] --> HE4["<|header_end|>"]
        HE4 --> EOT4["<|eot|>"]
    end
    
    HS --> HS33
    HS --> HS4
    HE --> HE33
    HE --> HE4
    EOT --> EOT33
    EOT --> EOT4
```

**Diagram: Token Structure Patterns by Model Version**

Sources: [models/llama3_3/prompt_format.md:4-15](), [models/llama4/prompt_format.md:4-16]()

## Message Structure and Roles

### Supported Roles

**Llama 3.3 Roles:**
- `system`: Context and guidelines for model behavior
- `user`: Human input and queries
- `assistant`: Model-generated responses
- `tool`: Tool execution results (new in 3.3)

**Llama 4 Roles:**
- `system`: Context and guidelines for model behavior  
- `user`: Human input and queries
- `assistant`: Model-generated responses

### Basic Conversation Format

#### Llama 3.3 Format

```
<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are a helpful assistant<|eot_id|><|start_header_id|>user<|end_header_id|>

Answer who are you in the form of jeopardy?<|eot_id|><|start_header_id|>assistant<|end_header_id|>

```

#### Llama 4 Format

```
<|begin_of_text|><|header_start|>system<|header_end|>

You are a helpful assistant<|eot|><|header_start|>user<|header_end|>

Answer who are you in the form of jeopardy?<|eot|><|header_start|>assistant<|header_end|>

```

```mermaid
graph TD
    subgraph "Message Flow Structure"
        START["<|begin_of_text|>"] --> SYS_H["System Header"]
        SYS_H --> SYS_C["System Content"]
        SYS_C --> SYS_E["System End"]
        SYS_E --> USR_H["User Header"]
        USR_H --> USR_C["User Content"]
        USR_C --> USR_E["User End"]
        USR_E --> AST_H["Assistant Header"]
        AST_H --> AST_C["Assistant Response"]
        AST_C --> AST_E["Assistant End"]
    end
    
    subgraph "Multi-turn Extension"
        AST_E --> USR_H2["Next User Turn"]
        USR_H2 --> CONT["...conversation continues"]
    end
```

**Diagram: Multi-turn Conversation Structure**

Sources: [models/llama3_3/prompt_format.md:46-66](), [models/llama4/prompt_format.md:26-45]()

## Tool Calling Formats

### Zero-shot Function Calling (Llama 3.3)

The zero-shot approach allows function definitions in system or user messages with bracket-notation outputs:

```
<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are an expert in composing functions. You are given a question and a set of possible functions.
Based on the question, you will need to make one or more function/tool calls to achieve the purpose.

[func_name1(params_name1=params_value1, params_name2=params_value2...), func_name2(params)]

Here is a list of functions in JSON format that you can invoke.

[
    {
        "name": "get_weather",
        "description": "Get weather info for places",
        "parameters": {
            "type": "dict",
            "required": ["city"],
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The name of the city to get the weather for"
                }
            }
        }
    }
]<|eot_id|>
```

### Built-in Tool Calling (Llama 3.3)

Built-in tools (`brave_search`, `wolfram_alpha`, code interpreter) use the `Environment: ipython` system prompt:

```
<|begin_of_text|><|start_header_id|>system<|end_header_id|>

Environment: ipython
Tools: brave_search, wolfram_alpha
Cutting Knowledge Date: December 2023
Today Date: 21 September 2024

You are a helpful assistant.
<|eot_id|>
```

Model responses use `<|python_tag|>` prefix and `<|eom_id|>` termination:

```
<|python_tag|>brave_search.call(query="latest price of 1oz gold")<|eom_id|>
```

```mermaid
graph LR
    subgraph "Tool Calling Flow"
        USR["User Request"] --> MODEL["Model Processing"]
        MODEL --> TC["Tool Call Generation"]
        TC --> EXEC["Tool Execution"]
        EXEC --> RESP["Tool Response"]
        RESP --> MODEL2["Model Integration"]
        MODEL2 --> FINAL["Final Response"]
    end
    
    subgraph "Token Patterns"
        TC --> PTAG["<|python_tag|>"]
        PTAG --> TCALL["tool.call(...)"]
        TCALL --> EOM["<|eom_id|>"]
        RESP --> TROLE["tool role message"]
        TROLE --> EOT["<|eot_id|>"]
    end
```

**Diagram: Tool Calling Execution Flow**

Sources: [models/llama3_3/prompt_format.md:73-343]()

## Image Processing (Llama 4)

Llama 4 supports multimodal input through specialized image tokens that structure visual data into processable tiles.

### Small Image Format

For images smaller than tile size:

```
<|image_start|><|image|><|patch|><|patch|>...<|patch|><|image_end|>
```

### Large Image Format

For images requiring tiling with separators:

```
<|image_start|><|patch|>...<|patch|><|tile_x_separator|><|patch|>...<|patch|><|tile_y_separator|><|patch|>...<|patch|><|image|><|patch|>...<|patch|><|image_end|>
```

The `<|image|>` token separates full-resolution tiles from a downscaled version that fits in a single tile.

### Multiple Images

Each image requires separate `<|image_start|>` and `<|image_end|>` boundaries:

```
<|image_start|>...first image patches...<|image_end|><|image_start|>...second image patches...<|image_end|>
```

```mermaid
graph TD
    subgraph "Image Processing Pipeline"
        IMG["Raw Image"] --> SIZE_CHECK["Size Analysis"]
        SIZE_CHECK --> SMALL["Small Image<br/>Single Tile"]
        SIZE_CHECK --> LARGE["Large Image<br/>Multi-tile"]
        
        SMALL --> SIMPLE["<|image|><|patch|>..."]
        LARGE --> TILING["Tile Generation"]
        TILING --> SEPARATORS["Add Separators"]
        SEPARATORS --> DOWNSCALE["Generate Downscaled"]
        DOWNSCALE --> COMPLEX["<|patch|>...<|tile_x_separator|>...<|image|>..."]
    end
    
    subgraph "Token Structure"
        START_IMG["<|image_start|>"] --> PATCHES["Patch Tokens"]
        PATCHES --> END_IMG["<|image_end|>"]
    end
```

**Diagram: Image Processing and Token Structure**

Sources: [models/llama4/prompt_format.md:51-102]()

## Version-Specific Differences

### Token Naming Conventions

| Concept | Llama 3.3 | Llama 4 |
|---------|-----------|---------|
| Header start | `<|start_header_id|>` | `<|header_start|>` |
| Header end | `<|end_header_id|>` | `<|header_end|>` |
| Turn end | `<|eot_id|>` | `<|eot|>` |
| Message end | `<|eom_id|>` | N/A |

### Capability Differences

```mermaid
graph TB
    subgraph "Llama 3.3 Capabilities"
        L33_TEXT["Text Conversations"]
        L33_TOOLS["Built-in Tools<br/>brave_search, wolfram_alpha"]
        L33_CODE["Code Interpreter"]
        L33_ZERO["Zero-shot Functions"]
        L33_JSON["JSON Tool Calls"]
    end
    
    subgraph "Llama 4 Capabilities"
        L4_TEXT["Text Conversations"]
        L4_IMG["Image Processing"]
        L4_MULTI["Multiple Images"]
        L4_TILES["Image Tiling"]
    end
    
    subgraph "Shared Features"
        MULTI_TURN["Multi-turn Conversations"]
        ROLES["Role-based Messages"]
        SPECIAL["Special Tokens"]
    end
    
    L33_TEXT --> MULTI_TURN
    L4_TEXT --> MULTI_TURN
    L33_TEXT --> ROLES
    L4_TEXT --> ROLES
```

**Diagram: Model Version Capability Comparison**

### Tool Integration Patterns

**Llama 3.3 supports:**
- Built-in tools with `Environment: ipython`
- Zero-shot function calling with bracket notation
- JSON-based tool definitions
- Custom function formats with `<function>` tags

**Llama 4 focus:**
- Multimodal conversation capabilities
- Advanced image processing with tiling
- Visual understanding tasks

Sources: [models/llama3_3/prompt_format.md:1-480](), [models/llama4/prompt_format.md:1-119](), [models/llama3_3/MODEL_CARD.md:1-146]()

---

# Page: Tool Integration

# Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [models/llama3/tests/api/test_tool_utils.py](models/llama3/tests/api/test_tool_utils.py)
- [models/llama4/tests/__init__.py](models/llama4/tests/__init__.py)
- [models/llama4/tests/api/__init__.py](models/llama4/tests/api/__init__.py)
- [models/llama4/tests/api/test_chat_format.py](models/llama4/tests/api/test_chat_format.py)

</details>



This document covers the tool calling capabilities in the llama-models repository, including function parsing, tool call extraction, and integration with external tools. The system supports both built-in tools (like web search and code execution) and custom user-defined functions.

For information about the core data types used in tool calls, see [Core Data Types and Interfaces](#2). For prompt formatting that includes tool calls, see [Prompt Formats](#8).

## Architecture Overview

The tool integration system operates through a multi-layer architecture that processes natural language requests, extracts structured function calls, and manages tool execution.

```mermaid
graph TB
    subgraph "Input Processing"
        NL["Natural Language<br/>Tool Request"]
        CONTENT["Assistant Message<br/>Content"]
    end
    
    subgraph "Tool Extraction Layer"
        TOOLUTILS["ToolUtils"]
        CUSTOM_EXTRACT["maybe_extract_custom_tool_call()"]
        BUILTIN_EXTRACT["maybe_extract_builtin_tool_call()"]
    end
    
    subgraph "Parsing & Validation"
        PYTHON_LIST["is_valid_python_list()"]
        PARSE_LIST["parse_python_list_for_function_calls()"]
        JSON_PARSE["JSON Parsing"]
    end
    
    subgraph "Tool Call Generation"
        TOOLCALL["ToolCall Object"]
        CALL_ID["call_id"]
        TOOL_NAME["tool_name"]
        ARGUMENTS["arguments"]
        ARGS_JSON["arguments_json"]
    end
    
    subgraph "Tool Types"
        BUILTIN["BuiltinTool<br/>brave_search<br/>code_interpreter<br/>wolfram_alpha"]
        CUSTOM["Custom Functions<br/>User-defined"]
    end
    
    NL --> CONTENT
    CONTENT --> TOOLUTILS
    TOOLUTILS --> CUSTOM_EXTRACT
    TOOLUTILS --> BUILTIN_EXTRACT
    
    CUSTOM_EXTRACT --> PYTHON_LIST
    PYTHON_LIST --> PARSE_LIST
    BUILTIN_EXTRACT --> JSON_PARSE
    
    PARSE_LIST --> TOOLCALL
    JSON_PARSE --> TOOLCALL
    
    TOOLCALL --> CALL_ID
    TOOLCALL --> TOOL_NAME
    TOOLCALL --> ARGUMENTS
    TOOLCALL --> ARGS_JSON
    
    CUSTOM_EXTRACT --> CUSTOM
    BUILTIN_EXTRACT --> BUILTIN
```

Sources: [models/llama4/tests/api/test_chat_format.py:1-192](), [models/llama3/tests/api/test_tool_utils.py:1-131]()

## Tool Types

The system supports two categories of tools, each with distinct parsing and invocation mechanisms.

### Built-in Tools

Built-in tools are predefined system capabilities implemented as `BuiltinTool` enum values:

| Tool | Purpose | Argument Structure |
|------|---------|-------------------|
| `brave_search` | Web search functionality | `{"query": "search_text"}` |
| `code_interpreter` | Python code execution | `{"query": "python_code"}` |
| `wolfram_alpha` | Mathematical computations | `{"query": "math_expression"}` |

Built-in tools are extracted using natural language processing and converted to structured arguments automatically.

Sources: [models/llama4/tests/api/test_chat_format.py:83-84](), [models/llama4/tests/api/test_chat_format.py:120-121]()

### Custom Tools

Custom tools are user-defined functions specified in Python list format with keyword arguments:

```
[function_name(param1="value1", param2=42, param3=True)]
```

Custom tools must follow strict formatting rules:
- Functions must be enclosed in square brackets
- Only keyword arguments are allowed (no positional arguments)
- Arguments support strings, numbers, booleans, lists, and dictionaries

Sources: [models/llama3/tests/api/test_tool_utils.py:26-75]()

## Tool Call Data Structure

The `ToolCall` object represents a structured function invocation with the following components:

```mermaid
graph LR
    subgraph "ToolCall Object"
        CALLID["call_id<br/>Unique identifier"]
        TOOLNAME["tool_name<br/>Function/builtin name"]
        ARGS["arguments<br/>Dict of parameters"]
        ARGSJSON["arguments_json<br/>JSON string representation"]
    end
    
    subgraph "Data Flow"
        EXTRACTION["Tool Extraction"]
        VALIDATION["Argument Validation"]
        JSON_CONVERSION["JSON Serialization"]
    end
    
    EXTRACTION --> CALLID
    EXTRACTION --> TOOLNAME
    VALIDATION --> ARGS
    JSON_CONVERSION --> ARGSJSON
    
    ARGS --> ARGSJSON
```

The `arguments_json` field provides a JSON string representation that matches the `arguments` dictionary, ensuring consistency between different serialization formats.

Sources: [models/llama4/tests/api/test_chat_format.py:42-55](), [models/llama4/tests/api/test_chat_format.py:131-164]()

## Function Parsing and Validation

The `ToolUtils` class provides the core parsing functionality through several key methods:

### Python List Validation

The `is_valid_python_list()` function validates that custom tool calls follow the required format:

```mermaid
graph TB
    subgraph "Validation Pipeline"
        INPUT["Input String"]
        SYNTAX_CHECK["Syntax Validation"]
        BRACKET_CHECK["Bracket Structure"]
        FUNCTION_CHECK["Function Call Format"]
        KEYWORD_CHECK["Keyword Arguments Only"]
        RESULT["Validation Result"]
    end
    
    INPUT --> SYNTAX_CHECK
    SYNTAX_CHECK --> BRACKET_CHECK
    BRACKET_CHECK --> FUNCTION_CHECK
    FUNCTION_CHECK --> KEYWORD_CHECK
    KEYWORD_CHECK --> RESULT
    
    subgraph "Valid Examples"
        VALID1["[func(a=\"value\")]"]
        VALID2["[func(num=42, bool=True)]"]
        VALID3["[func(data={\"key\": \"value\"})]"]
    end
    
    subgraph "Invalid Examples"
        INVALID1["func(a=\"value\")"]
        INVALID2["[func(\"positional\")]"]
        INVALID3["[]"]
    end
```

Sources: [models/llama3/tests/api/test_tool_utils.py:25-75]()

### Function Call Parsing

The `parse_python_list_for_function_calls()` function extracts structured function calls from validated Python list strings:

- Parses function names and keyword arguments
- Supports complex data types including nested dictionaries and lists
- Returns tuples of `(function_name, arguments_dict)`

Sources: [models/llama3/tests/api/test_tool_utils.py:77-131]()

## Chat Format Integration

The `ChatFormat` class integrates tool extraction with message processing through the `decode_assistant_message_from_content()` method:

```mermaid
graph TB
    subgraph "Message Processing"
        CONTENT["Assistant Content"]
        DECODE["decode_assistant_message_from_content()"]
        STOPREASON["StopReason"]
    end
    
    subgraph "Tool Extraction Flow"
        TRY_CUSTOM["Try Custom Extraction"]
        TRY_BUILTIN["Try Builtin Extraction"]
        CREATE_TOOLCALL["Create ToolCall Objects"]
    end
    
    subgraph "Output Generation"
        MESSAGE["Assistant Message"]
        TOOLCALLS["tool_calls[]"]
        CONTENT_OUT["content"]
    end
    
    CONTENT --> DECODE
    STOPREASON --> DECODE
    DECODE --> TRY_CUSTOM
    TRY_CUSTOM --> TRY_BUILTIN
    TRY_BUILTIN --> CREATE_TOOLCALL
    CREATE_TOOLCALL --> MESSAGE
    MESSAGE --> TOOLCALLS
    MESSAGE --> CONTENT_OUT
```

The extraction follows a priority order: custom tools are attempted first, followed by built-in tools. If no tools are detected, the content is returned as plain text.

Sources: [models/llama4/tests/api/test_chat_format.py:26-52](), [models/llama4/tests/api/test_chat_format.py:166-187]()

## Usage Examples

### Custom Tool Call

```
Input: [get_weather(location="San Francisco", units="metric")]
Output: ToolCall {
  call_id: "generated_id",
  tool_name: "get_weather",
  arguments: {"location": "San Francisco", "units": "metric"},
  arguments_json: "{\"location\": \"San Francisco\", \"units\": \"metric\"}"
}
```

### Built-in Tool Call

```
Input: "search for weather in San Francisco"
Output: ToolCall {
  call_id: "generated_id", 
  tool_name: BuiltinTool.brave_search,
  arguments: {"query": "weather in San Francisco"},
  arguments_json: "{\"query\": \"weather in San Francisco\"}"
}
```

### Complex Arguments

```
Input: [process_data(name="sample", values=[1,2,3], config={"enabled": true})]
Output: ToolCall {
  call_id: "generated_id",
  tool_name: "process_data", 
  arguments: {"name": "sample", "values": [1,2,3], "config": {"enabled": True}},
  arguments_json: "{\"name\": \"sample\", \"values\": [1, 2, 3], \"config\": {\"enabled\": true}}"
}
```

Sources: [models/llama4/tests/api/test_chat_format.py:26-165](), [models/llama3/tests/api/test_tool_utils.py:77-130]()

## Error Handling

The system gracefully handles various error conditions:

- **Invalid syntax**: Returns `None` from extraction methods
- **Positional arguments**: Rejected during validation
- **Empty lists**: Considered invalid
- **No tools detected**: Content returned as plain text without tool calls

This robust error handling ensures that malformed tool calls don't break the message processing pipeline.

Sources: [models/llama3/tests/api/test_tool_utils.py:36-58](), [models/llama4/tests/api/test_chat_format.py:166-187]()

---

# Page: Model Versions

# Model Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3_1/MODEL_CARD.md](models/llama3_1/MODEL_CARD.md)
- [models/llama3_1/eval_details.md](models/llama3_1/eval_details.md)

</details>



This document provides an overview of the different Llama model versions available in this repository, their key capabilities, and architectural evolution. It serves as a high-level guide to help users understand the progression of model families and choose the appropriate version for their use case.

For detailed information about specific model versions, including evaluation benchmarks, implementation details, and usage examples, see the individual model documentation: [Llama 3.1](#10.1), [Llama 3.2](#10.2), [Llama 3.3](#10.3), and [Llama 4](#10.4). For information about model loading and generation workflows, see [Model Loading and Generation](#6).

## Model Family Evolution

The Llama model family has evolved through several major releases, each introducing new capabilities and architectural improvements. The following diagram shows the chronological progression and key milestones:

### Model Version Timeline

```mermaid
timeline
    title "Llama Model Evolution Timeline"
    
    section 2024
        Apr 2024 : Llama 3
                 : "Text generation"
                 : "Standard transformer"
        
        Jul 2024 : Llama 3.1
                 : "128K context length"
                 : "Multilingual support"
                 : "15T+ tokens training"
        
        Sep 2024 : Llama 3.2
                 : "Smaller variants (1B/3B)"
                 : "Edge deployment focus"
        
        Dec 2024 : Llama 3.3
                 : "Advanced tool calling"
                 : "Function integration"
    
    section 2025
        2025     : Llama 4
                 : "Multimodal capabilities"
                 : "Mixture of Experts (MoE)"
                 : "Vision understanding"
```

Sources: [models/llama3_1/MODEL_CARD.md:82]()

## Architecture and Capability Matrix

The following table summarizes the key characteristics of each model version:

| Model Version | Release Date | Context Length | Parameter Sizes | Key Capabilities | Architecture |
|---------------|--------------|----------------|-----------------|------------------|--------------|
| Llama 3 | April 2024 | 8K | 8B, 70B | Text generation, Chat | Standard Transformer |
| Llama 3.1 | July 2024 | 128K | 8B, 70B, 405B | Multilingual, Long context | Optimized Transformer + GQA |
| Llama 3.2 | September 2024 | 128K | 1B, 3B, 11B, 90B | Edge deployment, Vision | Lightweight variants |
| Llama 3.3 | December 2024 | 128K | 70B | Advanced tool calling | Enhanced function integration |
| Llama 4 | 2025 | 128K+ | Multiple sizes | Multimodal, Vision, Audio | Mixture of Experts (MoE) |

Sources: [models/llama3_1/MODEL_CARD.md:10-75]()

## Model Architecture Evolution

The following diagram illustrates how the core architecture has evolved across model versions:

### Architecture Progression

```mermaid
graph TD
    subgraph "Llama 3 Family"
        L3["Llama 3<br/>Standard Transformer"]
        L31["Llama 3.1<br/>+ GQA<br/>+ Long Context"]
        L32["Llama 3.2<br/>+ Vision Components<br/>+ Lightweight Variants"]
        L33["Llama 3.3<br/>+ Tool Integration<br/>+ Function Calling"]
    end
    
    subgraph "Llama 4 Family"
        L4["Llama 4<br/>Multimodal MoE<br/>+ Vision Encoder<br/>+ Audio Processing"]
    end
    
    subgraph "Core Components"
        TRANS["Transformer Architecture"]
        GQA["Grouped-Query Attention"]
        VISION["Vision Encoder"]
        MOE["Mixture of Experts"]
        TOOLS["Tool Integration Layer"]
    end
    
    L3 --> L31
    L31 --> L32
    L32 --> L33
    L33 --> L4
    
    L3 --> TRANS
    L31 --> GQA
    L32 --> VISION
    L33 --> TOOLS
    L4 --> MOE
    
    style L4 fill:#f9f9f9
    style MOE fill:#f0f0f0
```

Sources: [models/llama3_1/MODEL_CARD.md:7]()

## Model Size Variants

Each model version offers different parameter sizes optimized for various deployment scenarios:

### Size Distribution by Version

```mermaid
graph LR
    subgraph "Model Sizes"
        direction TB
        
        subgraph "Llama 3.1"
            L31_8B["8B Parameters"]
            L31_70B["70B Parameters"] 
            L31_405B["405B Parameters"]
        end
        
        subgraph "Llama 3.2"
            L32_1B["1B Parameters"]
            L32_3B["3B Parameters"]
            L32_11B["11B Parameters"]
            L32_90B["90B Parameters"]
        end
        
        subgraph "Llama 3.3"
            L33_70B["70B Parameters"]
        end
        
        subgraph "Llama 4"
            L4_SIZES["Multiple MoE Variants"]
        end
    end
    
    subgraph "Use Cases"
        EDGE["Edge Deployment"]
        CLOUD["Cloud Inference"]
        RESEARCH["Research & Development"]
    end
    
    L32_1B --> EDGE
    L32_3B --> EDGE
    L31_8B --> CLOUD
    L31_70B --> CLOUD
    L31_405B --> RESEARCH
    L33_70B --> CLOUD
    L4_SIZES --> RESEARCH
```

Sources: [models/llama3_1/MODEL_CARD.md:36-74]()

## Performance Characteristics

### Training and Context Specifications

```mermaid
graph TD
    subgraph "Training Specifications"
        TOKENS["15T+ Tokens<br/>(Llama 3.1)"]
        CONTEXT["128K Context Length<br/>(Llama 3.1+)"]
        LANGS["8 Languages<br/>Multilingual Support"]
        GQA_TECH["Grouped-Query Attention<br/>All Models"]
    end
    
    subgraph "Hardware Requirements"
        GPU_8B["8B: Consumer GPU"]
        GPU_70B["70B: Multi-GPU Setup"]
        GPU_405B["405B: Cluster Deployment"]
    end
    
    subgraph "Deployment Targets"
        MOBILE["Mobile/Edge<br/>(1B-3B models)"]
        SERVER["Server Deployment<br/>(8B-70B models)"]
        DATACENTER["Data Center<br/>(405B+ models)"]
    end
    
    TOKENS --> GPU_8B
    CONTEXT --> GPU_70B
    LANGS --> GPU_405B
    GQA_TECH --> SERVER
    
    GPU_8B --> MOBILE
    GPU_70B --> SERVER
    GPU_405B --> DATACENTER
```

Sources: [models/llama3_1/MODEL_CARD.md:46-48](), [models/llama3_1/MODEL_CARD.md:104-177]()

## Version-Specific Capabilities

### Llama 3.1 Features
- **Context Length**: 128K tokens for all sizes
- **Parameter Sizes**: 8B, 70B, 405B variants
- **Languages**: English, German, French, Italian, Portuguese, Hindi, Spanish, Thai
- **Architecture**: Optimized transformer with Grouped-Query Attention (GQA)
- **Training Data**: 15T+ tokens with December 2023 knowledge cutoff

For comprehensive evaluation results and detailed benchmarks, see [Llama 3.1](#10.1).

### Llama 3.2 Features  
- **Lightweight Variants**: Specialized 1B and 3B models for edge deployment
- **Vision Capabilities**: Early multimodal support in select variants
- **Optimization Focus**: Enhanced efficiency for resource-constrained environments

For detailed specifications and usage patterns, see [Llama 3.2](#10.2).

### Llama 3.3 Features
- **Advanced Tool Calling**: Enhanced function integration and API interaction
- **Improved Reasoning**: Better performance on complex multi-step tasks
- **Function Schemas**: Support for structured tool definitions

For tool integration examples and prompt formats, see [Llama 3.3](#10.3).

### Llama 4 Features
- **Multimodal Architecture**: Native support for text, vision, and audio processing
- **Mixture of Experts**: MoE architecture for improved efficiency and capability
- **Vision Understanding**: Advanced image and video processing capabilities

For multimodal usage patterns and architecture details, see [Llama 4](#10.4).

## Model Selection Guide

### Capability-Based Selection

```mermaid
flowchart TD
    START["Select Model Version"]
    
    MULTIMODAL{"Need multimodal<br/>capabilities?"}
    TOOLS{"Need advanced<br/>tool calling?"}
    EDGE{"Edge deployment<br/>constraints?"}
    SIZE{"What parameter<br/>size needed?"}
    
    L4["Llama 4<br/>Multimodal MoE"]
    L33["Llama 3.3<br/>Advanced Tools"]
    L32["Llama 3.2<br/>Lightweight"]
    L31_SMALL["Llama 3.1 8B"]
    L31_MED["Llama 3.1 70B"]
    L31_LARGE["Llama 3.1 405B"]
    
    START --> MULTIMODAL
    MULTIMODAL -->|Yes| L4
    MULTIMODAL -->|No| TOOLS
    TOOLS -->|Yes| L33
    TOOLS -->|No| EDGE
    EDGE -->|Yes| L32
    EDGE -->|No| SIZE
    SIZE -->|Small| L31_SMALL
    SIZE -->|Medium| L31_MED
    SIZE -->|Large| L31_LARGE
```

Sources: [models/llama3_1/MODEL_CARD.md:91-96]()

## File Structure and Implementation

The model versions are organized in the repository with the following structure:

- `models/llama3_1/` - Contains Llama 3.1 model cards, evaluation details, and licensing
- `models/llama3_2/` - Llama 3.2 lightweight variants and vision models  
- `models/llama3_3/` - Llama 3.3 tool-calling enhancements
- `models/llama4/` - Llama 4 multimodal and MoE implementations

Each model directory contains:
- `MODEL_CARD.md` - Detailed model specifications and capabilities
- `eval_details.md` - Evaluation methodology and benchmark results
- `LICENSE` - Model-specific licensing terms
- Implementation-specific configuration files

Sources: [models/llama3_1/eval_details.md:1-5](), [models/llama3_1/MODEL_CARD.md:1-5]()

---

# Page: Llama 3.1

# Llama 3.1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3_1/MODEL_CARD.md](models/llama3_1/MODEL_CARD.md)
- [models/llama3_1/eval_details.md](models/llama3_1/eval_details.md)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the Llama 3.1 model family, including model specifications, evaluation methodology, and performance benchmarks. Llama 3.1 represents a significant advancement in the Llama model series with extended context length (128K tokens), multilingual capabilities, and improved performance across various tasks.

For information about other Llama model versions, see [Llama 3.2](#10.2), [Llama 3.3](#10.3), and [Llama 4](#10.4). For general model architecture details, see [Model Architecture](#3). For tokenization specifics, see [Tokenization System](#4).

## Model Specifications

Llama 3.1 is a collection of multilingual large language models available in three sizes: 8B, 70B, and 405B parameters. All variants use an optimized transformer architecture with Grouped-Query Attention (GQA) for improved inference scalability.

### Model Architecture Overview

```mermaid
graph TB
    subgraph "Llama 3.1 Family"
        L31_8B["Llama 3.1 8B<br/>8 billion parameters"]
        L31_70B["Llama 3.1 70B<br/>70 billion parameters"] 
        L31_405B["Llama 3.1 405B<br/>405 billion parameters"]
    end
    
    subgraph "Core Features"
        CTX["128K Context Length"]
        GQA["Grouped-Query Attention"]
        MULTI["Multilingual Support<br/>8 languages"]
        ARCH["Optimized Transformer"]
    end
    
    subgraph "Training Data"
        TOKENS["15T+ Tokens"]
        CUTOFF["December 2023 Cutoff"]
        PUBLIC["Publicly Available Sources"]
    end
    
    L31_8B --> CTX
    L31_70B --> CTX
    L31_405B --> CTX
    
    L31_8B --> GQA
    L31_70B --> GQA
    L31_405B --> GQA
    
    L31_8B --> MULTI
    L31_70B --> MULTI
    L31_405B --> MULTI
    
    CTX --> ARCH
    GQA --> ARCH
    MULTI --> ARCH
    
    ARCH --> TOKENS
    TOKENS --> CUTOFF
    CUTOFF --> PUBLIC
```

**Sources:** [models/llama3_1/MODEL_CARD.md:10-75]()

### Model Variants Comparison

| Variant | Parameters | Context Length | GQA | Training Tokens | Knowledge Cutoff |
|---------|------------|----------------|-----|-----------------|------------------|
| Llama 3.1 8B | 8B | 128K | Yes | 15T+ | December 2023 |
| Llama 3.1 70B | 70B | 128K | Yes | 15T+ | December 2023 |
| Llama 3.1 405B | 405B | 128K | Yes | 15T+ | December 2023 |

**Supported Languages:** English, German, French, Italian, Portuguese, Hindi, Spanish, and Thai.

**Sources:** [models/llama3_1/MODEL_CARD.md:32-82]()

## Training Infrastructure and Resources

### Training Compute Requirements

```mermaid
graph LR
    subgraph "Training Infrastructure"
        GPU["H100-80GB GPUs<br/>700W TDP"]
        CLUSTER["Meta Custom GPU Cluster"]
        INFRA["Production Infrastructure"]
    end
    
    subgraph "Training Hours by Model"
        H8B["8B: 1.46M GPU hours"]
        H70B["70B: 7.0M GPU hours"] 
        H405B["405B: 30.84M GPU hours"]
        TOTAL["Total: 39.3M GPU hours"]
    end
    
    subgraph "Environmental Impact"
        EMISSIONS["11,390 tons CO2eq<br/>location-based"]
        MARKET["0 tons CO2eq<br/>market-based"]
        RENEWABLE["100% renewable energy"]
    end
    
    GPU --> H8B
    GPU --> H70B
    GPU --> H405B
    H8B --> TOTAL
    H70B --> TOTAL
    H405B --> TOTAL
    
    TOTAL --> EMISSIONS
    EMISSIONS --> MARKET
    MARKET --> RENEWABLE
```

**Sources:** [models/llama3_1/MODEL_CARD.md:104-181]()

## Evaluation Methodology

Llama 3.1 evaluation follows consistent settings across all model sizes and external comparisons. The evaluation framework covers multiple categories including general knowledge, reasoning, code generation, mathematics, and tool use.

### Evaluation Framework Structure

```mermaid
graph TD
    subgraph "Pre-trained Models"
        PT_MMLU["MMLU: 5-shot, NLL comparison"]
        PT_ARC["ARC-Challenge: 25-shot"]
        PT_SQUAD["SQuAD: 1-shot generative"]
        PT_GSM8K["GSM8K: 8-shot CoT"]
    end
    
    subgraph "Post-trained Models" 
        IT_MMLU["MMLU: 5-shot + 0-shot CoT"]
        IT_IFEVAL["IFEval: instruction following"]
        IT_HUMANEVAL["HumanEval: 0-shot pass@1"]
        IT_MATH["MATH: 0-shot CoT with sympy"]
    end
    
    subgraph "Evaluation Categories"
        GENERAL["General Knowledge"]
        REASONING["Reasoning"]
        CODE["Code Generation"]
        MATH["Mathematics"]
        TOOLS["Tool Use"]
        MULTI_LANG["Multilingual"]
    end
    
    PT_MMLU --> GENERAL
    IT_MMLU --> GENERAL
    PT_ARC --> REASONING
    IT_IFEVAL --> REASONING
    PT_SQUAD --> GENERAL
    IT_HUMANEVAL --> CODE
    PT_GSM8K --> MATH
    IT_MATH --> MATH
```

**Sources:** [models/llama3_1/eval_details.md:7-25]()

### Long Context Evaluation

Llama 3.1's 128K context capability is evaluated using specialized benchmarks:

- **SCROLLS**: 5-shot config, max 131040 tokens input
- **ZeroSCROLLS**: 0-shot config, max 131052 tokens for Llama models
- **InfiniteBench**: 0-shot config for En.QA and En.MC tasks
- **NIH/Multi-needle**: Context lengths from 2K to 131K tokens in 10 intervals

**Sources:** [models/llama3_1/eval_details.md:119-137]()

## Performance Benchmarks

### Base Model Performance

The pre-trained Llama 3.1 models demonstrate strong performance across various benchmarks, with the 405B model achieving state-of-the-art results in many categories.

#### General Knowledge and Reasoning

| Benchmark | Metric | Llama 3.1 8B | Llama 3.1 70B | Llama 3.1 405B |
|-----------|--------|--------------|---------------|-----------------|
| MMLU | macro_avg/acc_char | 66.7 | 79.3 | 85.2 |
| MMLU-Pro (CoT) | macro_avg/acc_char | 37.1 | 53.8 | 61.6 |
| AGIEval English | average/acc_char | 47.8 | 64.6 | 71.6 |
| ARC-Challenge | acc_char | 79.7 | 92.9 | 96.1 |
| BIG-Bench Hard (CoT) | average/em | 64.2 | 81.6 | 85.9 |

**Sources:** [models/llama3_1/MODEL_CARD.md:195-346]()

### Instruction-Tuned Model Performance

The instruction-tuned variants show significant improvements, particularly in tool use and mathematical reasoning capabilities.

#### Key Performance Improvements

```mermaid
graph LR
    subgraph "Performance Categories"
        GENERAL["General<br/>MMLU: 69.4→87.3"]
        CODE["Code<br/>HumanEval: 72.6→89.0"]
        MATH["Math<br/>MATH: 51.9→73.8"]
        TOOLS["Tool Use<br/>API-Bank: 82.6→92.0"]
    end
    
    subgraph "Model Variants"
        I8B["8B Instruct"]
        I70B["70B Instruct"] 
        I405B["405B Instruct"]
    end
    
    I8B --> GENERAL
    I70B --> GENERAL
    I405B --> GENERAL
    
    I8B --> CODE
    I70B --> CODE
    I405B --> CODE
    
    I8B --> MATH
    I70B --> MATH
    I405B --> MATH
    
    I8B --> TOOLS
    I70B --> TOOLS
    I405B --> TOOLS
```

**Sources:** [models/llama3_1/MODEL_CARD.md:445-787]()

#### Tool Use Performance

| Benchmark | Llama 3.1 8B Instruct | Llama 3.1 70B Instruct | Llama 3.1 405B Instruct |
|-----------|------------------------|-------------------------|--------------------------|
| API-Bank | 82.6 | 90.0 | 92.0 |
| BFCL | 76.1 | 84.8 | 88.5 |
| Gorilla API Bench | 8.2 | 29.7 | 35.3 |
| Nexus | 38.5 | 56.7 | 58.7 |

**Sources:** [models/llama3_1/MODEL_CARD.md:694-766]()

### Multilingual Capabilities

Llama 3.1 demonstrates strong multilingual performance across supported languages:

| Language | MMLU Score (8B) | MMLU Score (70B) | MMLU Score (405B) |
|----------|-----------------|------------------|-------------------|
| Portuguese | 62.12 | 80.13 | 84.95 |
| Spanish | 62.45 | 80.05 | 85.08 |
| Italian | 61.63 | 80.40 | 85.04 |
| German | 60.59 | 79.27 | 84.36 |
| French | 62.34 | 79.82 | 84.66 |
| Hindi | 50.88 | 74.52 | 80.31 |
| Thai | 50.32 | 72.95 | 78.21 |

**Sources:** [models/llama3_1/MODEL_CARD.md:789-880]()

## Safety and Responsibility

### Safety Framework

Llama 3.1 implements a comprehensive safety approach addressing critical risk areas:

```mermaid
graph TD
    subgraph "Safety Strategy"
        DEPLOY["Responsible Deployment"]
        PROTECT["Developer Protection"]
        COMMUNITY["Community Protection"]
    end
    
    subgraph "Critical Risk Areas"
        CBRNE["CBRNE Materials"]
        CHILD["Child Safety"]
        CYBER["Cyber Attack Prevention"]
    end
    
    subgraph "Safety Tools"
        GUARD["Llama Guard 3"]
        PROMPT["Prompt Guard"]
        CODE["Code Shield"]
    end
    
    subgraph "Evaluation Methods"
        REDTEAM["Red Teaming"]
        ADVERSARIAL["Adversarial Testing"]
        CAPABILITY["Capability Assessment"]
    end
    
    DEPLOY --> GUARD
    PROTECT --> PROMPT
    COMMUNITY --> CODE
    
    CBRNE --> REDTEAM
    CHILD --> ADVERSARIAL
    CYBER --> CAPABILITY
```

**Sources:** [models/llama3_1/MODEL_CARD.md:884-970]()

### New Capability Considerations

The extended context length and multilingual capabilities introduce specific safety considerations:

- **Tool Use**: Developers must assess third-party service integrity and define clear usage policies
- **Multilinguality**: Strong safety controls recommended for non-supported languages
- **Long Context**: Enhanced evaluation needed for extended context applications

**Sources:** [models/llama3_1/MODEL_CARD.md:920-927]()

## Model Access and Licensing

Llama 3.1 is released under the Llama 3.1 Community License, which allows for commercial and research use. The models support synthetic data generation and distillation use cases.

**Release Date:** July 23, 2024  
**License:** [Llama 3.1 Community License](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/LICENSE)  
**Status:** Static model trained on offline dataset

**Sources:** [models/llama3_1/MODEL_CARD.md:82-98]()

---

# Page: Llama 3.2

# Llama 3.2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3_2/MODEL_CARD.md](models/llama3_2/MODEL_CARD.md)

</details>



This document covers the Llama 3.2 model family, focusing on the technical implementation of the smaller 1B and 3B variants and their optimization techniques. The page details quantization frameworks, inference optimizations, and deployment architectures for resource-constrained environments.

## Overview

Llama 3.2 comprises two model sizes: `1B` (1.23B parameters) and `3B` (3.21B parameters), released October 24, 2024. These models are optimized for mobile and edge deployment through advanced quantization techniques integrated with the `ExecuTorch` framework.

### Model Variants and Technical Specifications

| Model Type | Parameters | Context Length | Quantization Framework | Target Backend |
|------------|------------|----------------|------------------------|----------------|
| Llama 3.2 1B | 1.23B | 128K | BF16 baseline | Standard deployment |
| Llama 3.2 3B | 3.21B | 128K | BF16 baseline | Standard deployment |
| Llama 3.2 1B SpinQuant | 1.23B | 8K | SpinQuant + GPTQ | ARM CPU / Mobile |
| Llama 3.2 3B SpinQuant | 3.21B | 8K | SpinQuant + GPTQ | ARM CPU / Mobile |
| Llama 3.2 1B QLoRA | 1.23B | 8K | QAT + LoRA | ARM CPU / Mobile |
| Llama 3.2 3B QLoRA | 3.21B | 8K | QAT + LoRA | ARM CPU / Mobile |

The quantized variants utilize the `torchao` API for quantization-aware training and are optimized for deployment via `PyTorch ExecuTorch` with `ARM CPU` backends.

Sources: [models/llama3_2/MODEL_CARD.md:9-15], [models/llama3_2/MODEL_CARD.md:66-67], [models/llama3_2/MODEL_CARD.md:74]

## Model Architecture and Training Pipeline

Llama 3.2 implements an optimized transformer architecture with specific optimizations for mobile deployment. The architecture leverages knowledge distillation from larger Llama 3.1 models during training.

### Core Architecture Components

- **Grouped-Query Attention (GQA)**: Reduces memory bandwidth requirements for inference
- **Shared Embeddings**: Input and output embeddings share weights to reduce parameter count  
- **Knowledge Distillation Pipeline**: Uses logits from `Llama 3.1 8B` and `Llama 3.1 70B` as token-level targets
- **Multi-stage Post-training**: Sequential `SFT` → `RS` → `DPO` alignment stages

### Llama 3.2 Training and Architecture Pipeline

```mermaid
graph TD
    subgraph "KnowledgeDistillation"
        llama31_8b["Llama 3.1 8B Teacher"]
        llama31_70b["Llama 3.1 70B Teacher"]
        logits["Token-level Logits"]
        
        llama31_8b --> logits
        llama31_70b --> logits
    end
    
    subgraph "Llama32Models"
        l32_1b["Llama 3.2 1B Student"]
        l32_3b["Llama 3.2 3B Student"]
        
        logits --> l32_1b
        logits --> l32_3b
    end
    
    subgraph "PostTrainingPipeline"
        sft["Supervised Fine-Tuning"]
        rs["Rejection Sampling"]
        dpo["Direct Preference Optimization"]
        
        l32_1b --> sft
        l32_3b --> sft
        sft --> rs
        rs --> dpo
    end
    
    subgraph "QuantizationFrameworks"
        torchao["torchao QAT API"]
        spinquant["SpinQuant + GPTQ"]
        executorch["ExecuTorch Runtime"]
        
        dpo --> torchao
        dpo --> spinquant
        torchao --> executorch
        spinquant --> executorch
    end
```

### Architecture Implementation Details

The transformer blocks implement standard components with mobile-optimized configurations:

| Component | Configuration | Optimization Technique |
|-----------|---------------|------------------------|
| Attention | Grouped-Query Attention | Reduces KV cache memory |
| Embeddings | Shared input/output | Parameter sharing |
| Linear Layers | Standard transformer | 4-bit quantization (mobile) |
| Layer Norm | Pre-norm architecture | Standard normalization |
| Activation | SwiGLU | Standard Llama activation |

Sources: [models/llama3_2/MODEL_CARD.md:6-12], [models/llama3_2/MODEL_CARD.md:56-59], [models/llama3_2/MODEL_CARD.md:74]

## Quantization Framework Implementation

Llama 3.2 implements two distinct quantization pathways optimized for `PyTorch ExecuTorch` deployment on `ARM CPU` backends. Both approaches target the same quantization scheme but use different optimization techniques.

### SpinQuant Implementation

The `SpinQuant` approach combines rotation matrix optimization with `GPTQ` post-training quantization:

**SpinQuant Configuration:**
- Rotation matrix fine-tuning: 100 iterations
- Dataset: `WikiText 2` (800 samples, sequence length 2048)
- Optimization target: Minimize quantization error through learned rotations

**GPTQ Configuration:**
- Dataset: `WikiText 2` (128 samples, sequence length 2048)  
- Quantization: Layer-wise optimal quantization
- Integration: Applied after SpinQuant rotation optimization

### QAT + LoRA Implementation  

The `QLoRA` approach uses the `torchao` API for quantization-aware training combined with LoRA fine-tuning:

**QAT Pipeline:**
1. Initialize from BF16 SFT checkpoint
2. Full SFT round with `torchao` QAT API
3. Freeze quantized backbone weights
4. Apply LoRA adapters to all transformer layers (BF16 precision)
5. Joint fine-tuning of backbone + LoRA with DPO

### Quantization Scheme and ExecuTorch Integration

```mermaid
graph TD
    subgraph "QuantizationScheme"
        input["BF16 Base Model"]
        
        subgraph "SpinQuantPipeline"
            wikitext2_spin["WikiText 2 Dataset<br/>800 samples, seq_len=2048"]
            spinquant_opt["SpinQuant Rotation<br/>100 iterations"]
            wikitext2_gptq["WikiText 2 Dataset<br/>128 samples, seq_len=2048"]
            gptq_quant["GPTQ Quantization"]
            
            input --> spinquant_opt
            wikitext2_spin --> spinquant_opt
            spinquant_opt --> gptq_quant
            wikitext2_gptq --> gptq_quant
        end
        
        subgraph "QLoRAPipeline"
            torchao_api["torchao QAT API"]
            qat_sft["QAT SFT Training"]
            lora_adapters["LoRA Adapters<br/>All transformer layers"]
            dpo_joint["DPO Joint Training"]
            
            input --> torchao_api
            torchao_api --> qat_sft
            qat_sft --> lora_adapters
            lora_adapters --> dpo_joint
        end
        
        gptq_quant --> quantized_model["Quantized Model"]
        dpo_joint --> quantized_model
    end
    
    subgraph "ExecuTorchDeployment"
        pte_format["PTE Binary Format"]
        arm_backend["ARM CPU Backend"]
        mobile_runtime["Mobile Runtime"]
        
        quantized_model --> pte_format
        pte_format --> arm_backend
        arm_backend --> mobile_runtime
    end
    
    subgraph "LayerQuantization"
        linear_layers["Linear Layers<br/>4-bit weights (group_size=32)<br/>8-bit activations (per-token)"]
        classification["Classification Layer<br/>8-bit weights (per-channel)<br/>8-bit activations (per-token)"]
        embedding["Embedding Layer<br/>8-bit weights (per-channel)"]
        
        quantized_model --> linear_layers
        quantized_model --> classification
        quantized_model --> embedding
    end
```

### Technical Quantization Parameters

| Layer Type | Weight Quantization | Activation Quantization | Framework Integration |
|------------|-------------------|------------------------|----------------------|
| Linear (Transformer) | 4-bit groupwise (group_size=32) | 8-bit per-token dynamic | `torchao` / `SpinQuant` |
| Classification | 8-bit per-channel | 8-bit per-token dynamic | `torchao` / `SpinQuant` |
| Embedding | 8-bit per-channel | N/A | `torchao` / `SpinQuant` |
| LoRA Adapters | BF16 (unquantized) | BF16 (unquantized) | `torchao` only |

The quantization scheme targets `ExecuTorch` framework deployment, generating `PTE` binary files optimized for `ARM CPU` inference on mobile devices.

Sources: [models/llama3_2/MODEL_CARD.md:66-79]

## Performance Metrics

### Inference Performance Comparison

The following table compares the performance metrics of different quantization methods with the BF16 baseline, evaluated using the ExecuTorch framework as the inference engine with ARM CPU backend on an Android OnePlus 12 device:

| Model | Decode (tokens/sec) | Time-to-first-token (sec) | Prefill (tokens/sec) | Model size (MB) | Memory size (MB) |
|-------|---------------------|---------------------------|----------------------|----------------|------------------|
| 1B BF16 (baseline) | 19.2 | 1.0 | 60.3 | 2358 | 3,185 |
| 1B SpinQuant | 50.2 (2.6x) | 0.3 (-76.9%) | 260.5 (4.3x) | 1083 (-54.1%) | 1,921 (-39.7%) |
| 1B QLoRA | 45.8 (2.4x) | 0.3 (-76.0%) | 252.0 (4.2x) | 1127 (-52.2%) | 2,255 (-29.2%) |
| 3B BF16 (baseline) | 7.6 | 3.0 | 21.2 | 6129 | 7,419 |
| 3B SpinQuant | 19.7 (2.6x) | 0.7 (-76.4%) | 89.7 (4.2x) | 2435 (-60.3%) | 3,726 (-49.8%) |
| 3B QLoRA | 18.5 (2.4x) | 0.7 (-76.1%) | 88.8 (4.2x) | 2529 (-58.7%) | 4,060 (-45.3%) |

Key performance metrics explained:
- **Decode (tokens/second)**: Speed of continued token generation (higher is better)
- **Time-to-first-token (TTFT)**: Time to generate the first token for a prompt (lower is better)
- **Prefill (tokens/second)**: The inverse of TTFT (higher is better)
- **Model size**: Size of the model measured by PTE file (a binary format for ExecuTorch)
- **Memory usage**: RAM usage in resident set size (RSS)

Sources: [models/llama3_2/MODEL_CARD.md:132-156]

### Benchmark Performance

Llama 3.2 models were evaluated on various standard benchmarks. Here are some key results for the instruction-tuned models:

| Capability | Benchmark | 1B bf16 | 1B SpinQuant | 1B QLoRA | 3B bf16 | 3B SpinQuant | 3B QLoRA | Llama 3.1 8B |
|------------|-----------|---------|--------------|----------|---------|--------------|----------|-------------|
| General | MMLU (5-shot) | 49.3 | 47.3 | 49.0 | 63.4 | 62.0 | 62.4 | 69.4 |
| Math | GSM8K (CoT) | 44.4 | 40.6 | 46.5 | 77.7 | 75.7 | 77.9 | 84.5 |
| Math | MATH (CoT) | 30.6 | 25.3 | 31.0 | 48.0 | 45.3 | 49.2 | 51.9 |
| Reasoning | ARC-C | 59.4 | 57.0 | 60.7 | 78.6 | 77.6 | 77.6 | 83.4 |
| Tool Use | BFCL V2 | 25.7 | 15.9 | 23.7 | 67.0 | 60.1 | 63.5 | 67.1 |
| Long Context | NIH/Multi-needle | 75.0 | N/A | N/A | 84.7 | N/A | N/A | 98.8 |

The benchmark results show that the 3B models significantly outperform the 1B variants across all tasks, and the QLoRA quantized models often perform better than SpinQuant models, particularly in reasoning and math tasks.

Sources: [models/llama3_2/MODEL_CARD.md:80-116]

## Multilingual Capabilities

Llama 3.2 officially supports 8 languages: English, German, French, Italian, Portuguese, Hindi, Spanish, and Thai. The models have been trained on a broader collection of languages than these officially supported ones.

Multilingual benchmark performance (MMLU 5-shot accuracy):

| Language | 1B bf16 | 1B SpinQuant | 1B QLoRA | 3B bf16 | 3B SpinQuant | 3B QLoRA | Llama 3.1 8B |
|----------|---------|--------------|----------|---------|--------------|----------|-------------|
| Portuguese | 39.8 | 38.9 | 40.2 | 54.5 | 53.3 | 53.4 | 62.1 |
| Spanish | 41.5 | 39.8 | 41.8 | 55.1 | 53.6 | 53.6 | 62.5 |
| Italian | 39.8 | 38.1 | 40.6 | 53.8 | 52.1 | 51.7 | 61.6 |
| German | 39.2 | 37.5 | 39.6 | 53.3 | 52.2 | 51.3 | 60.6 |
| French | 40.5 | 39.2 | 40.8 | 54.6 | 53.3 | 53.3 | 62.3 |
| Hindi | 33.5 | 32.1 | 34.0 | 43.3 | 42.0 | 42.1 | 50.9 |
| Thai | 34.7 | 32.4 | 34.9 | 44.5 | 44.0 | 42.2 | 50.3 |

The multilingual performance follows similar patterns to the English benchmarks, with 3B models outperforming 1B models, and QLoRA variants often showing better results than SpinQuant versions.

Sources: [models/llama3_2/MODEL_CARD.md:16-18], [models/llama3_2/MODEL_CARD.md:118-130]

## ExecuTorch Inference Runtime

The Llama 3.2 inference implementation leverages the `PyTorch ExecuTorch` framework for optimized mobile deployment. The runtime architecture separates prefill and decode phases for optimal resource utilization.

### ExecuTorch Runtime Architecture

```mermaid
graph TD
    subgraph "ExecuTorchRuntime"
        pte_loader["PTE Model Loader"]
        arm_backend["ARM CPU Backend"]
        memory_manager["Memory Manager"]
        
        subgraph "InferencePhases"
            prefill_phase["Prefill Phase<br/>Process input tokens"]
            kv_cache["KV Cache Management"]
            decode_phase["Decode Phase<br/>Generate output tokens"]
            
            prefill_phase --> kv_cache
            kv_cache --> decode_phase
        end
        
        pte_loader --> prefill_phase
        arm_backend --> prefill_phase
        arm_backend --> decode_phase
        memory_manager --> kv_cache
    end
    
    subgraph "QuantizedOperators"
        linear_4bit["4-bit Linear Ops<br/>group_size=32"]
        activation_8bit["8-bit Activation Ops<br/>per-token dynamic"]
        embedding_8bit["8-bit Embedding Ops<br/>per-channel"]
        
        prefill_phase --> linear_4bit
        prefill_phase --> activation_8bit
        prefill_phase --> embedding_8bit
        decode_phase --> linear_4bit
        decode_phase --> activation_8bit
    end
    
    subgraph "PerformanceOptimizations"
        gqa_cache["GQA KV Cache<br/>Reduced memory bandwidth"]
        shared_embeddings["Shared Embeddings<br/>Reduced parameters"]
        arm_neon["ARM NEON<br/>SIMD optimizations"]
        
        kv_cache --> gqa_cache
        embedding_8bit --> shared_embeddings
        arm_backend --> arm_neon
    end
```

### Runtime Performance Characteristics

The `ExecuTorch` runtime delivers significant performance improvements through quantization and ARM-specific optimizations:

| Runtime Metric | BF16 Baseline | SpinQuant | QLoRA | Optimization Factor |
|----------------|---------------|-----------|-------|-------------------|
| Decode Speed (tokens/sec) | 19.2 (1B) / 7.6 (3B) | 50.2 (1B) / 19.7 (3B) | 45.8 (1B) / 18.5 (3B) | 2.4-2.6x |
| Prefill Speed (tokens/sec) | 60.3 (1B) / 21.2 (3B) | 260.5 (1B) / 89.7 (3B) | 252.0 (1B) / 88.8 (3B) | 4.2-4.3x |
| Time-to-first-token (sec) | 1.0 (1B) / 3.0 (3B) | 0.3 (1B) / 0.7 (3B) | 0.3 (1B) / 0.7 (3B) | 76% reduction |
| PTE Model Size (MB) | 2358 (1B) / 6129 (3B) | 1083 (1B) / 2435 (3B) | 1127 (1B) / 2529 (3B) | 52-60% reduction |
| RSS Memory (MB) | 3185 (1B) / 7419 (3B) | 1921 (1B) / 3726 (3B) | 2255 (1B) / 4060 (3B) | 29-50% reduction |

### Mobile Deployment Configuration

**Target Platform:** Android OnePlus 12 device  
**Inference Engine:** `PyTorch ExecuTorch`  
**Backend:** `ARM CPU` with `NEON` SIMD optimizations  
**Model Format:** `PTE` (PyTorch ExecuTorch binary format)  
**Memory Management:** Dynamic quantization with `GQA` cache optimization

The runtime achieves optimal performance through the combination of model quantization, `ARM CPU` backend optimizations, and `ExecuTorch` framework efficiency.

Sources: [models/llama3_2/MODEL_CARD.md:132-156]

## Training Infrastructure and Resource Allocation

Llama 3.2 training utilized Meta's custom GPU cluster with specialized training libraries. The development process incorporated knowledge distillation from larger models to achieve performance in smaller parameter counts.

### Training Resource Allocation

| Training Phase | Model Size | GPU Hours | Hardware | Power (W) | CO2eq (tons) |
|----------------|------------|-----------|----------|-----------|--------------|
| Llama 3.2 1B Pretraining | 1.23B | 370,000 | H100-80GB | 700 | 107 |
| Llama 3.2 3B Pretraining | 3.21B | 460,000 | H100-80GB | 700 | 133 |
| 1B SpinQuant | 1.23B | 1.7 | H100-80GB | 700 | <0.001 |
| 3B SpinQuant | 3.21B | 2.4 | H100-80GB | 700 | <0.001 |
| 1B QLoRA | 1.23B | 1,300 | H100-80GB | 700 | 0.381 |
| 3B QLoRA | 3.21B | 1,600 | H100-80GB | 700 | 0.461 |
| **Total Training** | - | **833,000** | - | - | **240** |

### Knowledge Distillation Implementation

The training pipeline incorporates token-level knowledge distillation from larger teacher models:

**Teacher Models:**
- `Llama 3.1 8B`: Provides logits for 1B model training
- `Llama 3.1 70B`: Provides logits for 3B model training

**Distillation Process:**
1. Generate token-level logit targets from teacher models
2. Incorporate logits during pretraining stage 
3. Apply knowledge distillation post-pruning for performance recovery
4. Execute multi-round post-training alignment (`SFT` → `RS` → `DPO`)

**Training Data:**
- **Corpus Size**: Up to 9 trillion tokens
- **Data Sources**: Publicly available online data
- **Knowledge Cutoff**: December 2023  
- **Language Coverage**: 8+ officially supported languages

The quantization training phases require minimal additional compute resources, with `SpinQuant` requiring under 2.5 GPU hours and `QLoRA` requiring approximately 1,300-1,600 GPU hours per model size.

Sources: [models/llama3_2/MODEL_CARD.md:34-54], [models/llama3_2/MODEL_CARD.md:56-60]

## Use Cases and Limitations

### Intended Use Cases

Llama 3.2 models are designed for commercial and research applications in multiple languages:

- Assistant-like chat applications
- Agentic knowledge retrieval and summarization
- Mobile AI-powered writing assistants
- Query and prompt rewriting
- On-device applications with limited compute resources

The quantized models are specifically optimized for deployment on mobile and edge devices where computational resources are constrained.

### Limitations

As with all language models, Llama 3.2 has limitations that users should be aware of:

1. The models have a knowledge cutoff date of December 2023
2. Despite alignment efforts, the models may still produce inaccurate or biased outputs
3. Quantized models show some performance degradation compared to their full-precision counterparts
4. Long context performance may be limited, especially for quantized models
5. Limited benchmarking has been done on languages beyond the officially supported ones
6. As smaller models, they show lower capability on complex reasoning tasks compared to larger Llama models

Sources: [models/llama3_2/MODEL_CARD.md:28-32], [models/llama3_2/MODEL_CARD.md:212-216]

## Deployment Considerations

Llama 3.2 models are not designed to be deployed in isolation but should be part of an overall AI system with additional safety guardrails. Developers are expected to:

1. Deploy system safeguards when building agentic systems
2. Implement appropriate safety measures for their specific use cases
3. Perform thorough testing before deployment
4. Consider using lightweight safety models like Llama Guard 3-1B for mobile deployments
5. Adhere to the Llama 3.2 Community License requirements

The repository provides reference implementations that include safeguards by default to help developers build safer systems.

Sources: [models/llama3_2/MODEL_CARD.md:157-186]

---

# Page: Llama 3.3

# Llama 3.3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3_3/LICENSE](models/llama3_3/LICENSE)
- [models/llama3_3/MODEL_CARD.md](models/llama3_3/MODEL_CARD.md)
- [models/llama3_3/USE_POLICY.md](models/llama3_3/USE_POLICY.md)
- [models/llama3_3/prompt_format.md](models/llama3_3/prompt_format.md)

</details>



This document covers the Llama 3.3 model implementation, including its advanced tool calling capabilities, prompt formats, and integration patterns. For general model architecture details, see [Model Architecture](#3). For tokenization specifics across all Llama versions, see [Tokenization System](#4). For comparative analysis with other Llama versions, see [Model Versions](#10).

## Overview

Llama 3.3 is a 70B parameter multilingual instruction-tuned model released in December 2024, representing Meta's most advanced tool-calling capable model before Llama 4. The model introduces sophisticated function calling capabilities through both zero-shot and built-in tool integration patterns, supporting 8 languages with a 128K context window.

**Key Technical Specifications:**
- **Parameters:** 70B
- **Context Length:** 128K tokens  
- **Architecture:** Optimized transformer with Grouped-Query Attention (GQA)
- **Training Data:** ~15T tokens with December 2023 knowledge cutoff
- **Release Date:** December 6, 2024

Sources: [models/llama3_3/MODEL_CARD.md:1-25]()

## Tool Calling Architecture

Llama 3.3's primary innovation lies in its dual-mode tool calling system, supporting both zero-shot function calling and built-in tool integration through specialized token sequences and prompt formats.

### Tool Calling System Overview

```mermaid
graph TD
    subgraph "Input Processing"
        UserMsg["User Message"]
        SystemPrompt["System Prompt<br/>Tool Definitions"]
        ToolDefs["Tool Definitions<br/>(JSON Schema)"]
    end
    
    subgraph "Tool Call Modes"
        ZeroShot["Zero-shot Function Calling<br/>Custom Tools"]
        BuiltIn["Built-in Tool Calling<br/>brave_search, wolfram_alpha"]
        CodeInterp["Code Interpreter<br/>Python Execution"]
    end
    
    subgraph "Model Response Patterns"
        PythonTag["<|python_tag|> Response"]
        FuncCall["Function Call Format<br/>[func_name(params)]"]
        JsonCall["JSON Tool Call Format"]
        CustomTag["Custom Tool Format<br/><function=name>"]
    end
    
    subgraph "Token Termination"
        EomId["<|eom_id|><br/>End of Message"]
        EotId["<|eot_id|><br/>End of Turn"]
    end
    
    UserMsg --> ZeroShot
    SystemPrompt --> ZeroShot
    ToolDefs --> ZeroShot
    SystemPrompt --> BuiltIn
    SystemPrompt --> CodeInterp
    
    ZeroShot --> FuncCall
    ZeroShot --> JsonCall
    ZeroShot --> CustomTag
    BuiltIn --> PythonTag
    CodeInterp --> PythonTag
    
    FuncCall --> EotId
    JsonCall --> EomId
    CustomTag --> EotId
    PythonTag --> EomId
```

Sources: [models/llama3_3/prompt_format.md:73-194](), [models/llama3_3/prompt_format.md:197-278]()

### Token-Based Tool Control Flow

```mermaid
stateDiagram-v2
    [*] --> UserInput
    UserInput --> ModelProcessing
    
    state ModelProcessing {
        [*] --> DetermineMode
        DetermineMode --> ZeroShotMode: Custom tools in prompt
        DetermineMode --> BuiltInMode: Environment ipython set
        
        state ZeroShotMode {
            [*] --> GenerateFunctionCall
            GenerateFunctionCall --> EmitEotId
        }
        
        state BuiltInMode {
            [*] --> EmitPythonTag
            EmitPythonTag --> GenerateToolCall
            GenerateToolCall --> EmitEomId
        }
    }
    
    ModelProcessing --> ToolExecution: <|eom_id|> received
    ModelProcessing --> Complete: <|eot_id|> received
    
    ToolExecution --> ToolResponse
    ToolResponse --> ContinuedGeneration
    ContinuedGeneration --> Complete
    
    Complete --> [*]
```

Sources: [models/llama3_3/prompt_format.md:10-14](), [models/llama3_3/prompt_format.md:227-236]()

## Special Tokens and Message Roles

Llama 3.3 extends the token vocabulary with tool-specific control tokens that enable sophisticated multi-turn interactions between the model and external systems.

### Special Token Definitions

| Token | Purpose | Usage Context |
|-------|---------|---------------|
| `<|begin_of_text|>` | Prompt start marker | All interactions |
| `<|end_of_text|>` | Generation termination | Base model only |
| `<|start_header_id|>` / `<|end_header_id|>` | Role enclosure | Message formatting |
| `<|eom_id|>` | End of message | Tool calling, multi-step |
| `<|eot_id|>` | End of turn | Conversation completion |
| `<|python_tag|>` | Tool call indicator | Built-in tools |
| `<|finetune_right_pad_id|>` | Batch padding | Training sequences |

Sources: [models/llama3_3/prompt_format.md:4-16]()

### Message Role System

Llama 3.3 supports four distinct message roles with specific semantic meanings:

```mermaid
graph LR
    subgraph "Message Roles"
        System["system<br/>Context & Rules"]
        User["user<br/>Human Input"]
        Assistant["assistant<br/>Model Response"]
        Tool["tool<br/>Tool Output"]
    end
    
    subgraph "Role Flow"
        System --> User
        User --> Assistant
        Assistant --> Tool: "Tool call made"
        Tool --> Assistant: "Tool result"
        Assistant --> User: "Final response"
    end
    
    subgraph "Token Patterns"
        HeaderStart["<|start_header_id|>"]
        RoleName["role_name"]
        HeaderEnd["<|end_header_id|>"]
        Content["message_content"]
        Terminator["<|eot_id|> or <|eom_id|>"]
    end
    
    HeaderStart --> RoleName
    RoleName --> HeaderEnd
    HeaderEnd --> Content
    Content --> Terminator
```

Sources: [models/llama3_3/prompt_format.md:19-24]()

## Zero-Shot Function Calling

Zero-shot function calling enables integration with custom tools through structured JSON schema definitions in the system or user message, without requiring model fine-tuning for specific functions.

### Function Definition Format

The model expects JSON schema-compliant function definitions following this structure:

```json
{
    "name": "function_name",
    "description": "Function purpose and behavior",
    "parameters": {
        "type": "dict",
        "required": ["param1"],
        "properties": {
            "param1": {
                "type": "string",
                "description": "Parameter description"
            },
            "param2": {
                "type": "string", 
                "description": "Optional parameter",
                "default": "default_value"
            }
        }
    }
}
```

### Zero-Shot Call Patterns

```mermaid
graph TD
    subgraph "System Message Pattern"
        SysMsg["System Message with<br/>Tool Definitions"]
        SysInstr["Expert function composer<br/>instructions"]
        JsonSchema["JSON function schemas"]
        CallFormat["Call format specification<br/>[func(params)]"]
    end
    
    subgraph "User Message Pattern"  
        UserMsg["User Message with<br/>Tools & Question"]
        UserQ["User question"]
        UserSchema["JSON function schemas"]
        UserFormat["Format instructions"]
    end
    
    subgraph "Model Response"
        FunctionCall["[func_name(param=value)]"]
        MultiCall["[func1(params), func2(params)]"]
        EotToken["<|eot_id|>"]
    end
    
    SysMsg --> SysInstr
    SysInstr --> JsonSchema
    JsonSchema --> CallFormat
    CallFormat --> FunctionCall
    
    UserMsg --> UserQ
    UserQ --> UserSchema
    UserSchema --> UserFormat
    UserFormat --> FunctionCall
    
    FunctionCall --> MultiCall
    FunctionCall --> EotToken
    MultiCall --> EotToken
```

Sources: [models/llama3_3/prompt_format.md:87-133](), [models/llama3_3/prompt_format.md:148-188]()

## Built-in Tool Integration

Llama 3.3 provides native integration with three built-in tools activated through system prompt configuration: `brave_search`, `wolfram_alpha`, and code interpreter capabilities.

### Built-in Tool Activation

Built-in tools are enabled through specific system prompt patterns:

```
Environment: ipython
Tools: brave_search, wolfram_alpha
```

The `Environment: ipython` directive automatically enables code interpreter functionality, while the `Tools:` line specifies additional built-in tools.

### Built-in Tool Response Pattern

```mermaid
sequenceDiagram
    participant U as User
    participant M as Model
    participant T as Tool_Executor
    
    U->>M: Query with system prompt<br/>Environment: ipython
    M->>M: Generate <|python_tag|>
    M->>T: brave_search.call(query="...")
    M->>M: Emit <|eom_id|>
    T->>M: Tool result in ipython role
    M->>U: Final response with <|eot_id|>
```

### Code Interpreter Integration

Code interpreter functionality is implicitly enabled through the `Environment: ipython` system prompt setting:

```python
# Model generates executable Python code
<|python_tag|>def is_prime(n):
    if n <= 1:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

print(is_prime(7))  # Output: True<|eom_id|>
```

Sources: [models/llama3_3/prompt_format.md:208-228](), [models/llama3_3/prompt_format.md:244-272](), [models/llama3_3/prompt_format.md:278-343]()

## Custom Tool Call Formats

Beyond the standard function call syntax, Llama 3.3 supports custom tool calling formats that can be defined through user instructions, providing flexibility for different integration patterns.

### JSON-Based Tool Calling

For applications requiring structured JSON output:

```json
{
    "type": "function",
    "name": "tool_name", 
    "parameters": {
        "param1": "value1",
        "param2": "value2"
    }
}
```

### Custom Tag Format

User-defined formats using custom XML-style tags:

```xml
<function=function_name>{"param": "value"}</function>
```

```mermaid
graph LR
    subgraph "Custom Format Types"
        JsonFormat["JSON Tool Format<br/>Structured Output"]
        TagFormat["Custom Tag Format<br/><function=name>"]
        ListFormat["List Format<br/>[func(params)]"]
    end
    
    subgraph "Response Characteristics"
        WithPython["With <|python_tag|><br/>Environment: ipython"]
        WithoutPython["Without <|python_tag|><br/>Direct format"]
        EomEnd["Ends with <|eom_id|>"]
        EotEnd["Ends with <|eot_id|>"]
    end
    
    JsonFormat --> WithPython
    TagFormat --> WithoutPython  
    ListFormat --> WithoutPython
    
    WithPython --> EomEnd
    WithoutPython --> EotEnd
```

Sources: [models/llama3_3/prompt_format.md:356-422](), [models/llama3_3/prompt_format.md:434-477]()

## Performance and Capabilities

Llama 3.3 demonstrates significant improvements in tool calling and reasoning benchmarks compared to earlier versions:

| Capability | Benchmark | Llama 3.1 70B | Llama 3.3 70B | Improvement |
|------------|-----------|----------------|----------------|-------------|
| Tool Use | BFCL v2 | 77.5% | 77.3% | Maintained |
| Code Generation | HumanEval | 80.5% | 88.4% | +7.9% |
| Mathematical Reasoning | MATH (CoT) | 68.0% | 77.0% | +9.0% |
| Instruction Following | IFEval | 87.5% | 92.1% | +4.6% |
| Multilingual | MGSM | 86.9% | 91.1% | +4.2% |

The model particularly excels in mathematical reasoning and code generation tasks, showing substantial improvements over Llama 3.1 while maintaining strong tool calling performance.

Sources: [models/llama3_3/MODEL_CARD.md:63-74]()

## Integration Patterns

Llama 3.3's tool calling capabilities enable several common integration patterns for building agentic systems:

### Multi-Step Tool Interactions

The `<|eom_id|>` token enables multi-step reasoning where the model can:
1. Make initial tool calls
2. Process tool responses  
3. Make additional tool calls based on results
4. Provide final synthesized responses

### Parallel Tool Execution

Zero-shot function calling natively supports parallel tool invocation:
```
[get_weather(city='San Francisco'), get_weather(city='Seattle')]
```

### Tool Result Processing

The dedicated `tool` role enables clean separation between tool outputs and model responses, facilitating reliable parsing and conversation state management.

Sources: [models/llama3_3/prompt_format.md:130-138](), [models/llama3_3/prompt_format.md:274-343]()

---

# Page: Llama 4

# Llama 4

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama4/MODEL_CARD.md](models/llama4/MODEL_CARD.md)

</details>



This document covers the Llama 4 model series, focusing on its mixture-of-experts architecture, multimodal capabilities, and technical specifications. For general model architecture concepts, see [Model Architecture](#3). For quantization techniques used across all models, see [Tokenization and Quantization](#4). For prompt formatting specific to Llama 4, see [Prompt Formats](#7).

## Model Overview

Llama 4 represents the latest generation of Meta's language models, introducing native multimodality and mixture-of-experts (MoE) architecture. Released April 5, 2025, the series consists of two variants designed for different deployment scenarios and performance requirements.

```mermaid
graph TB
    subgraph "llama4_architecture"
        scout["Llama4Scout<br/>17Bx16E"] --> moe16["MoELayer<br/>16 experts"]
        maverick["Llama4Maverick<br/>17Bx128E"] --> moe128["MoELayer<br/>128 experts"]
        
        moe16 --> fusion["EarlyFusion<br/>text_vision_combine"]
        moe128 --> fusion
        
        fusion --> transformer["TransformerBlocks<br/>autoregressive_layers"]
        transformer --> output["OutputProjection<br/>vocab_logits"]
        
        text_input["TextTokenizer<br/>multilingual_12_langs"] --> fusion
        image_input["ImageProcessor<br/>max_5_images"] --> fusion
        
        output --> text_gen["TextGeneration"]
        output --> code_gen["CodeGeneration"]
        output --> multimodal["MultimodalReasoning"]
    end
```

**Llama 4 Model Architecture**

The models use an auto-regressive language model architecture with mixture-of-experts and early fusion for native multimodality. Both variants activate 17 billion parameters while maintaining different total parameter counts through expert routing.

Sources: [models/llama4/MODEL_CARD.md:1-46](), [models/llama4/MODEL_CARD.md:50]()

## Model Variants

### Technical Specifications

| Specification | Scout (17Bx16E) | Maverick (17Bx128E) |
|---------------|-----------------|---------------------|
| Activated Parameters | 17B | 17B |
| Total Parameters | 109B | 400B |
| Expert Count | 16 | 128 |
| Context Length | 10M tokens | 1M tokens |
| Training Tokens | ~40T | ~22T |
| Input Modalities | Text, Image | Text, Image |
| Output Modalities | Text, Code | Text, Code |
| Knowledge Cutoff | August 2024 | August 2024|

### Architecture Differences

```mermaid
flowchart LR
    subgraph "Scout Configuration"
        S1["17B Active Parameters"] --> S2["16 Expert Layers"]
        S2 --> S3["109B Total Parameters"]
        S3 --> S4["10M Context Window"]
    end
    
    subgraph "Maverick Configuration"  
        M1["17B Active Parameters"] --> M2["128 Expert Layers"]
        M2 --> M3["400B Total Parameters"]
        M3 --> M4["1M Context Window"]
    end
    
    subgraph "Shared Components"
        SC1["Early Fusion Multimodal"]
        SC2["Auto-regressive Transformer"]
        SC3["12 Language Support"]
    end
    
    S4 --> SC1
    M4 --> SC1
    SC1 --> SC2
    SC2 --> SC3
```

**Llama 4 Variant Comparison**

Sources: [models/llama4/MODEL_CARD.md:22-46]()

## Multimodal Capabilities

Llama 4 implements early fusion architecture for native multimodal processing, supporting both text and image inputs simultaneously.

### Supported Input Types

The models support multimodal input processing with specific constraints:

| Input Type | Specification | Constraints |
|------------|---------------|-------------|
| **Text** | 12 supported languages | Arabic, English, French, German, Hindi, Indonesian, Italian, Portuguese, Spanish, Tagalog, Thai, Vietnamese |
| **Images** | Visual understanding | Up to 5 input images per request, tested for image understanding up to this limit |
| **Code** | Multi-language code | Code generation and understanding across programming languages |

### Processing Pipeline

```mermaid
sequenceDiagram
    participant user_input as "UserInput"
    participant tokenizer as "Llama4Tokenizer"
    participant image_proc as "ImageProcessor"
    participant early_fusion as "EarlyFusionLayer"
    participant expert_router as "ExpertRouter"
    participant moe_layers as "MoELayers"
    participant output_gen as "OutputGenerator"
    
    user_input->>tokenizer: "tokenize_text()"
    user_input->>image_proc: "process_images()"
    
    tokenizer->>early_fusion: "text_embeddings"
    image_proc->>early_fusion: "image_embeddings"
    
    early_fusion->>expert_router: "fused_representation"
    expert_router->>moe_layers: "route_to_experts()"
    moe_layers->>output_gen: "expert_outputs"
    output_gen->>user_input: "generated_response"
    
    Note over early_fusion: Combines modalities<br/>before expert routing
    Note over expert_router: Scout: 16 experts<br/>Maverick: 128 experts
```

**Llama 4 Multimodal Processing Flow**

### Image Understanding Capabilities

The models are optimized for specific vision tasks:

- **Visual Recognition**: Object detection and classification in images
- **Image Reasoning**: Multi-step reasoning about visual content  
- **Captioning**: Generating descriptive text for images
- **Document Understanding**: Processing charts, documents, and structured visual data
- **Question Answering**: Answering questions about image content

Sources: [models/llama4/MODEL_CARD.md:9-10](), [models/llama4/MODEL_CARD.md:29-45](), [models/llama4/MODEL_CARD.md:48](), [models/llama4/MODEL_CARD.md:60](), [models/llama4/MODEL_CARD.md:68]()

## Quantization and Deployment

### Available Weight Formats

| Model | BF16 | FP8 | INT4 (On-the-fly) |
|-------|------|-----|-------------------|
| Scout | ✓ | ✗ | ✓ |
| Maverick | ✓ | ✓ | ✓ |

### Hardware Requirements

```mermaid
graph TB
    subgraph "Scout Deployment"
        SC1["BF16 Weights"] --> SC2["Single H100<br/>with INT4 quantization"]
        SC3["Memory: ~80GB"] --> SC2
    end
    
    subgraph "Maverick Deployment"
        MC1["FP8 Quantized"] --> MC2["Single H100 DGX Host"]
        MC3["BF16 Weights"] --> MC4["Multi-GPU Setup"]
        MC5["Memory: ~400GB BF16<br/>~200GB FP8"] --> MC2
    end
    
    SC2 --> GEN["Text Generation"]
    MC2 --> GEN
    MC4 --> GEN
    
    GEN --> OUT["Multimodal Output"]
```

**Llama 4 Deployment Options**

Sources: [models/llama4/MODEL_CARD.md:312]()

## Performance Benchmarks

### Pre-trained Model Performance

| Category | Benchmark | Shots | Metric | Llama 3.1 405B | Scout | Maverick |
|----------|-----------|-------|--------|-----------------|-------|----------|
| Reasoning | MMLU | 5 | macro_avg/acc_char | 85.2 | 79.6 | 85.5 |
| Reasoning | MMLU-Pro | 5 | macro_avg/em | 61.6 | 58.2 | 62.9 |
| Math | MATH | 4 | em_maj1@1 | 53.5 | 50.3 | 61.2 |
| Code | MBPP | 3 | pass@1 | 74.4 | 67.8 | 77.6 |
| Multilingual | TydiQA | 1 | average/f1 | 34.3 | 31.5 | 31.7 |
| Vision | ChartQA | 0 | relaxed_accuracy | N/A | 83.4 | 85.3 |
| Vision | DocVQA | 0 | anls | N/A | 89.4 | 91.6 |

### Instruction-tuned Model Performance

| Category | Benchmark | Shots | Metric | Llama 3.3 70B | Scout | Maverick |
|----------|-----------|-------|--------|----------------|-------|----------|
| Image Reasoning | MMMU | 0 | accuracy | N/A | 69.4 | 73.4 |
| Image Reasoning | MMMU Pro | 0 | accuracy | N/A | 52.2 | 59.6 |
| Image Reasoning | MathVista | 0 | accuracy | N/A | 70.7 | 73.7 |
| Image Understanding | ChartQA | 0 | relaxed_accuracy | N/A | 88.8 | 90.0 |
| Image Understanding | DocVQA | 0 | anls | N/A | 94.4 | 94.4 |
| Code | LiveCodeBench | 0 | pass@1 | 33.3 | 32.8 | 43.4 |
| Reasoning | MMLU Pro | 0 | macro_avg/acc | 68.9 | 74.3 | 80.5 |
| Reasoning | GPQA Diamond | 0 | accuracy | 50.5 | 57.2 | 69.8 |
| Multilingual | MGSM | 0 | average/em | 91.1 | 90.6 | 92.3 |
| Long Context | MTOB (half book) | - | chrF | N/A | 42.2/36.6 | 54.0/46.4 |
| Long Context | MTOB (full book) | - | chrF | N/A | 39.7/36.3 | 50.8/46.7 |

Sources: [models/llama4/MODEL_CARD.md:98-182](), [models/llama4/MODEL_CARD.md:186-306]()

## Training and Resource Requirements

### Training Infrastructure

```mermaid
graph TB
    subgraph "Training Resources"
        TR1["H100-80GB GPUs"] --> TR2["Meta Custom Clusters"]
        TR2 --> TR3["Production Infrastructure"]
    end
    
    subgraph "Scout Training"
        ST1["5.0M GPU Hours"] --> ST2["~40T Tokens"]
        ST3["1,354 tons CO2eq"] --> ST1
    end
    
    subgraph "Maverick Training"
        MT1["2.38M GPU Hours"] --> MT2["~22T Tokens"]  
        MT3["645 tons CO2eq"] --> MT1
    end
    
    TR3 --> ST1
    TR3 --> MT1
    
    ST2 --> OUT1["Scout Model"]
    MT2 --> OUT2["Maverick Model"]
```

**Llama 4 Training Resource Allocation**

Sources: [models/llama4/MODEL_CARD.md:74-86](), [models/llama4/MODEL_CARD.md:90-92]()

## Integration with Model Loading System

Llama 4 models integrate with the existing model loading infrastructure described in [Model Loading and Generation](#5). The MoE architecture requires specific handling for expert routing and sparse activation patterns.

### Key Integration Points

- **Data Types**: Uses standard `GenerationResult` and `LLMInput` structures from [Core Data Types](#2)
- **Quantization**: Supports FP8 and INT4 quantization schemes detailed in [Tokenization and Quantization](#4)
- **Generation Scripts**: Compatible with existing chat completion and completion scripts in [Text Generation Scripts](#6)
- **Prompt Formatting**: Follows multimodal prompt conventions covered in [Prompt Formats](#7)

Sources: [models/llama4/MODEL_CARD.md:1-409]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.ruff.toml](.ruff.toml)
- [uv.lock](uv.lock)

</details>



This document covers the development workflow, code quality tools, and testing procedures for the llama-models repository. It provides guidance for contributors on setting up their development environment, understanding the automated quality checks, and running tests.

For information about packaging and distribution processes, see [Packaging and Distribution](#12). For details about installation and setup from a user perspective, see [Installation and Setup](#1.1).

## Development Workflow Overview

The llama-models repository follows a structured development workflow that emphasizes code quality, consistency, and reliability through automated tooling and standardized processes.

```mermaid
graph TD
    subgraph "Developer Environment"
        DEV["Developer"]
        LOCAL["Local Changes"]
        COMMIT["git commit"]
    end
    
    subgraph "Pre-commit Pipeline"
        PRECOMMIT["pre-commit hooks"]
        RUFF["ruff check & format"]
        LICENSE["License Header Check"]
        MERGE["Merge Conflict Check"]
        LARGE["Large File Check"]
        UVEXPORT["uv-export"]
    end
    
    subgraph "Quality Gates"
        LINT["Linting Pass"]
        FORMAT["Formatting Pass"]
        HEADERS["Header Validation"]
        DEPS["Dependency Export"]
    end
    
    DEV --> LOCAL
    LOCAL --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT --> RUFF
    PRECOMMIT --> LICENSE
    PRECOMMIT --> MERGE
    PRECOMMIT --> LARGE
    PRECOMMIT --> UVEXPORT
    
    RUFF --> LINT
    RUFF --> FORMAT
    LICENSE --> HEADERS
    UVEXPORT --> DEPS
    
    LINT --> SUCCESS["Commit Success"]
    FORMAT --> SUCCESS
    HEADERS --> SUCCESS
    DEPS --> SUCCESS
```

**Development Workflow Architecture**

The development process is built around automated quality gates that run before each commit. Pre-commit hooks ensure code quality and consistency without requiring manual intervention from developers.

Sources: [.pre-commit-config.yaml:1-91]()

## Code Quality Tools

### Pre-commit Configuration

The repository uses a comprehensive pre-commit configuration that enforces multiple quality standards:

```mermaid
graph LR
    subgraph "Pre-commit Repositories"
        PREHOOKS["pre-commit-hooks"]
        LUCAS["Lucas-C/pre-commit-hooks"]
        RUFFPRE["astral-sh/ruff-pre-commit"]
        BLACKDOCS["adamchainz/blacken-docs"]
        UVPRE["astral-sh/uv-pre-commit"]
    end
    
    subgraph "Quality Checks"
        MERGECHECK["check-merge-conflict"]
        LARGECHECK["check-added-large-files"]
        ENDFILE["end-of-file-fixer"]
        LICENSEINS["insert-license"]
        RUFFCHECK["ruff"]
        RUFFFORMAT["ruff-format"]
        BLACKENDOCS["blacken-docs"]
        UVEXP["uv-export"]
    end
    
    PREHOOKS --> MERGECHECK
    PREHOOKS --> LARGECHECK
    PREHOOKS --> ENDFILE
    LUCAS --> LICENSEINS
    RUFFPRE --> RUFFCHECK
    RUFFPRE --> RUFFFORMAT
    BLACKDOCS --> BLACKENDOCS
    UVPRE --> UVEXP
```

**Pre-commit Tool Integration**

Key quality checks include:
- **Merge conflict detection**: Prevents commits with unresolved conflicts
- **Large file prevention**: Blocks files larger than 1MB from being committed
- **License header enforcement**: Automatically inserts copyright headers in `.py` and `.sh` files
- **Code formatting**: Uses `ruff` for both linting and formatting
- **Documentation formatting**: Applies `black` formatting to code blocks in documentation
- **Dependency synchronization**: Exports dependencies using `uv`

Sources: [.pre-commit-config.yaml:6-50]()

### Ruff Configuration

The project uses Ruff as its primary linting and formatting tool with a custom configuration:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Line Length | 120 | Maximum line length for code formatting |
| Selected Rules | B, C, E, F, N, W, B9 | Enabled linting rule categories |
| Ignored Rules | E203, E501, C408, etc. | Disabled rules for project-specific needs |

The configuration balances strict code quality with practical development needs, particularly for PyTorch conventions like `import torch.nn.functional as F`.

Sources: [.ruff.toml:1-38]()

### Disabled Quality Tools

Several additional quality tools are configured but currently disabled:

```mermaid
graph TD
    subgraph "Disabled Tools"
        MYPY["mypy - Type Checking"]
        PYDOCLINT["pydoclint - Docstring Linting"]
        LINKCHECK["markdown-link-check"]
        NOBRANCH["no-commit-to-branch"]
    end
    
    subgraph "Reasons for Disabling"
        TEMP["Temporarily disabled"]
        CONFIG["Configuration needed"]
        PERF["Performance impact"]
    end
    
    MYPY --> TEMP
    PYDOCLINT --> TEMP
    LINKCHECK --> TEMP
    NOBRANCH --> TEMP
```

**Disabled Quality Tools Status**

These tools are commented out in the configuration, suggesting they may be re-enabled in the future once properly configured for the project's needs.

Sources: [.pre-commit-config.yaml:52-73]()

## Testing Framework

### Test Dependencies

The project includes comprehensive testing dependencies managed through the development dependency group:

```mermaid
graph TD
    subgraph "Development Dependencies"
        BLACK["black - Code Formatting"]
        ISORT["isort - Import Sorting"]  
        MYPY["mypy - Type Checking"]
        PYTEST["pytest - Test Framework"]
        RUFF["ruff - Linting"]
    end
    
    subgraph "Test Infrastructure"
        TESTFILES["Test Files"]
        FIXTURES["Test Fixtures"]
        COVERAGE["Coverage Reports"]
    end
    
    PYTEST --> TESTFILES
    PYTEST --> FIXTURES
    PYTEST --> COVERAGE
    
    subgraph "Quality Assurance"
        BLACKFORMAT["Code Formatting"]
        IMPORTORDER["Import Organization"]
        TYPECHECK["Type Validation"]
        LINTING["Code Linting"]
    end
    
    BLACK --> BLACKFORMAT
    ISORT --> IMPORTORDER
    MYPY --> TYPECHECK
    RUFF --> LINTING
```

**Testing and Quality Infrastructure**

The testing setup includes `pytest` as the primary testing framework, with supporting tools for code quality and type checking.

Sources: [uv.lock:269-276]()

### Test Configuration

Test configuration details are managed through `pytest` with additional support from:
- **iniconfig**: Configuration file parsing for test setup
- **exceptiongroup**: Enhanced exception handling for test failures

Sources: [uv.lock:227-233](), [uv.lock:158-164]()

## Dependency Management

### UV Lock File Structure

The project uses `uv` for dependency management with a comprehensive lock file:

```mermaid
graph TD
    subgraph "Core Dependencies"
        PYDANTIC["pydantic - Data Validation"]
        JINJA2["jinja2 - Template Engine"]
        PILLOW["pillow - Image Processing"]
        PYYAML["pyyaml - YAML Processing"]
        RICH["rich - Terminal Formatting"]
        TIKTOKEN["tiktoken - Tokenization"]
    end
    
    subgraph "Optional Groups"
        DEV["dev - Development Tools"]
        TORCH["torch - ML Framework"]
    end
    
    subgraph "Dev Dependencies"
        DEVBLACK["black"]
        DEVISORT["isort"]  
        DEVMYPY["mypy"]
        DEVPYTEST["pytest"]
        DEVRUFF["ruff"]
    end
    
    subgraph "Torch Dependencies"
        TORCHLIB["torch"]
        TORCHVISION["torchvision"]
        BLOBFILE["blobfile"]
        FAIRSCALE["fairscale"]
        FBGEMMGPU["fbgemm-gpu"]
        FIRE["fire"]
    end
    
    DEV --> DEVBLACK
    DEV --> DEVISORT
    DEV --> DEVMYPY
    DEV --> DEVPYTEST
    DEV --> DEVRUFF
    
    TORCH --> TORCHLIB
    TORCH --> TORCHVISION
    TORCH --> BLOBFILE
    TORCH --> FAIRSCALE
    TORCH --> FBGEMMGPU
    TORCH --> FIRE
```

**Dependency Architecture**

The dependency structure separates core functionality from optional development and PyTorch-specific dependencies, allowing for flexible installation based on use case.

Sources: [uv.lock:257-285]()

### Python Version Requirements

The project supports Python 3.10+ with resolution markers for different Python versions:

| Python Version | Support Level |
|----------------|---------------|
| >= 3.10 | Required minimum |
| >= 3.12 | Full feature support |
| < 3.12 | Legacy compatibility markers |

Sources: [uv.lock:2-6]()

## Build and Development Environment

### Environment Setup

The development environment is configured through several key files:

1. **uv.lock**: Provides reproducible dependency resolution
2. **.pre-commit-config.yaml**: Enforces code quality standards
3. **.ruff.toml**: Configures linting and formatting rules

### CI/CD Integration

The pre-commit configuration includes CI-specific settings:

```mermaid
graph LR
    subgraph "CI Configuration"
        AUTOFIX["autofix_commit_msg"]
        AUTOUPDATE["autoupdate_commit_msg"]
    end
    
    subgraph "Automated Actions"
        PRECOMMITCI["pre-commit.ci"]
        FORMATTING["🎨 Auto format"]
        UPDATES["⬆ Auto update"]
    end
    
    AUTOFIX --> FORMATTING
    AUTOUPDATE --> UPDATES
    PRECOMMITCI --> FORMATTING
    PRECOMMITCI --> UPDATES
```

**CI/CD Integration Points**

The configuration enables automated formatting and dependency updates through pre-commit.ci integration.

Sources: [.pre-commit-config.yaml:88-91]()

## Development Commands and Workflows

### Common Development Tasks

| Task | Command | Purpose |
|------|---------|---------|
| Install dependencies | `uv sync` | Install all project dependencies |
| Install dev dependencies | `uv sync --group dev` | Install development tools |
| Install torch dependencies | `uv sync --group torch` | Install PyTorch ecosystem |
| Run pre-commit | `pre-commit run --all-files` | Execute all quality checks |
| Run tests | `pytest` | Execute test suite |
| Format code | `ruff format` | Apply code formatting |
| Lint code | `ruff check` | Run linting checks |

### File Exclusions

The development tools are configured to exclude certain files and directories:

- Build artifacts: `./build`, `./venv`
- Documentation: `./docs/*`
- Git metadata: `./.git`
- Type stubs: `*.pyi`
- Configuration files: `.pre-commit-config.yaml`, `*.md`, `.flake8`

Sources: [.ruff.toml:27-37]()

This development and testing infrastructure ensures code quality, consistency, and reliability across the llama-models codebase while providing developers with automated tools that streamline the contribution process.

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-to-test-pypi.yml](.github/workflows/publish-to-test-pypi.yml)
- [MANIFEST.in](MANIFEST.in)
- [models/__init__.py](models/__init__.py)

</details>



This document covers the build system, asset packaging, and distribution workflows for the llama-models repository. It explains how the Python package is structured, built, and published through automated CI/CD pipelines.

For information about development workflows and testing procedures, see [Development and Testing](#11). For installation instructions, see [Installation and Setup](#1.1).

## Overview

The llama-models repository uses a standard Python packaging approach with automated distribution to TestPyPI. The system handles both manual releases and automated builds triggered from external repositories. Key components include manifest-based asset inclusion, GitHub Actions workflows, and integration with the Python Package Index ecosystem.

## Package Structure and Asset Management

The package structure is defined by `MANIFEST.in`, which specifies exactly which files are included in the distributed package. This ensures that essential assets like tokenizer models and example resources are bundled correctly.

```mermaid
graph TD
    subgraph "Source Repository"
        SRC["Source Code"]
        MANIFEST["MANIFEST.in"]
        SETUP["setup.py"]
        PYPROJECT["pyproject.toml"]
    end
    
    subgraph "Asset Categories"
        TOKENIZERS["Tokenizer Models<br/>llama3/tokenizer.model<br/>llama4/tokenizer.model"]
        RESOURCES["Example Resources<br/>dog.jpg<br/>pasta.jpeg"]
        PROMPTS["Prompt Formats<br/>prompt_format.md files"]
        METADATA["Package Metadata<br/>README.md<br/>pyproject.toml"]
    end
    
    subgraph "Package Build"
        BUILD_TOOL["python -m build"]
        WHEEL["Binary Wheel (.whl)"]
        TARBALL["Source Tarball (.tar.gz)"]
    end
    
    MANIFEST --> TOKENIZERS
    MANIFEST --> RESOURCES
    MANIFEST --> PROMPTS
    MANIFEST --> METADATA
    
    SRC --> BUILD_TOOL
    SETUP --> BUILD_TOOL
    PYPROJECT --> BUILD_TOOL
    TOKENIZERS --> BUILD_TOOL
    RESOURCES --> BUILD_TOOL
    PROMPTS --> BUILD_TOOL
    METADATA --> BUILD_TOOL
    
    BUILD_TOOL --> WHEEL
    BUILD_TOOL --> TARBALL
```

**Package Asset Inclusion Structure**

The `MANIFEST.in` file defines a dual-path inclusion strategy, specifying assets under both `models/` and `llama_models/` directories to ensure compatibility across different import patterns.

### Asset Categories

| Asset Type | Purpose | Files Included |
|------------|---------|----------------|
| **Tokenizer Models** | Core tokenization functionality | `llama3/tokenizer.model`, `llama4/tokenizer.model` |
| **Example Resources** | Sample images for testing multimodal capabilities | `dog.jpg`, `pasta.jpeg` |
| **Prompt Formats** | Documentation for model-specific prompting | `prompt_format.md` files for each model version |
| **Package Metadata** | Standard Python package information | `README.md`, `pyproject.toml` |

*Sources: [MANIFEST.in:1-17]()*

## CI/CD Pipeline Architecture

The distribution system uses GitHub Actions to automate the build and publish process. The workflow supports both manual releases and automated triggers from external repositories.

```mermaid
graph TD
    subgraph "Triggers"
        MANUAL["workflow_dispatch<br/>Manual Trigger"]
        EXTERNAL["repository_dispatch<br/>llama-stack Integration"]
    end
    
    subgraph "Build Job"
        CHECKOUT["actions/checkout@v4"]
        DATE["Get Date Step"]
        VERSION_UPDATE["Update Version<br/>sed -i setup.py"]
        PYTHON_SETUP["actions/setup-python@v5<br/>Python 3.11"]
        INSTALL_BUILD["pip install build"]
        BUILD_DIST["python -m build"]
        UPLOAD_ARTIFACT["actions/upload-artifact@v4<br/>python-package-distributions"]
    end
    
    subgraph "Publish Job"
        DOWNLOAD_ARTIFACT["actions/download-artifact@v4"]
        PUBLISH_TESTPYPI["pypa/gh-action-pypi-publish@release/v1<br/>repository-url: test.pypi.org"]
    end
    
    subgraph "Outputs"
        TESTPYPI_PKG["TestPyPI Package<br/>test.pypi.org/p/llama-models"]
    end
    
    MANUAL --> CHECKOUT
    EXTERNAL --> CHECKOUT
    
    CHECKOUT --> DATE
    DATE --> VERSION_UPDATE
    VERSION_UPDATE --> PYTHON_SETUP
    PYTHON_SETUP --> INSTALL_BUILD
    INSTALL_BUILD --> BUILD_DIST
    BUILD_DIST --> UPLOAD_ARTIFACT
    
    UPLOAD_ARTIFACT --> DOWNLOAD_ARTIFACT
    DOWNLOAD_ARTIFACT --> PUBLISH_TESTPYPI
    PUBLISH_TESTPYPI --> TESTPYPI_PKG
```

**GitHub Actions Workflow Pipeline**

### Workflow Configuration

The `publish-to-test-pypi.yml` workflow defines two main trigger mechanisms:

- **Manual Dispatch**: Allows manual triggering with custom version input
- **Repository Dispatch**: Automated triggering from `llama-stack` repository for nightly builds

The workflow operates in two distinct jobs that run sequentially:

### Build Job Configuration

| Step | Action | Purpose |
|------|--------|---------|
| **Checkout** | `actions/checkout@v4` | Retrieve source code with credential persistence disabled |
| **Date Generation** | Custom bash script | Generate date stamp for version numbering |
| **Version Update** | `sed` command | Dynamically update version in `setup.py` based on trigger type |
| **Python Setup** | `actions/setup-python@v5` | Configure Python 3.11 environment |
| **Build Tool Installation** | `pip install build` | Install PyPA build package |
| **Package Build** | `python -m build` | Generate wheel and source distributions |
| **Artifact Storage** | `actions/upload-artifact@v4` | Store built packages for publishing job |

### Publish Job Configuration

The publish job requires the `testrelease` environment and uses trusted publishing with OIDC authentication. It downloads the built distributions and publishes them to TestPyPI using the official PyPA publishing action.

*Sources: [.github/workflows/publish-to-test-pypi.yml:1-75]()*

## Version Management

The system supports dynamic version management through `sed` commands that modify the `setup.py` file during the build process. This approach enables both automated nightly builds and manual release candidates.

```mermaid
graph LR
    subgraph "Version Sources"
        NIGHTLY["Nightly Build<br/>github.event.client_payload.version"]
        MANUAL["Manual RC<br/>inputs.version"]
        DEFAULT["Default Version<br/>setup.py baseline"]
    end
    
    subgraph "Version Processing"
        SED_CMD["sed -i 's/version=\"\\([^\"]*\\)\"/version=\"${VERSION}\"/' setup.py"]
    end
    
    subgraph "Build Process"
        SETUP_PY["setup.py<br/>Updated Version"]
        BUILD["python -m build"]
        PACKAGE["Final Package<br/>Versioned Distribution"]
    end
    
    NIGHTLY --> SED_CMD
    MANUAL --> SED_CMD
    DEFAULT --> SETUP_PY
    
    SED_CMD --> SETUP_PY
    SETUP_PY --> BUILD
    BUILD --> PACKAGE
```

**Dynamic Version Management Flow**

### Version Update Logic

The workflow implements conditional version updating based on the trigger type:

- **Repository Dispatch from llama-stack-nightly**: Uses version from `client_payload.version`
- **Manual Workflow Dispatch**: Uses version from user input
- **Default**: Maintains version specified in `setup.py`

The version update uses a `sed` regular expression that replaces the version string in the `setup.py` file while preserving the file structure.

*Sources: [.github/workflows/publish-to-test-pypi.yml:26-33]()*

## Distribution Targets

The current distribution setup publishes exclusively to TestPyPI, providing a staging environment for package testing before potential production releases.

### TestPyPI Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Repository URL** | `https://test.pypi.org/legacy/` | TestPyPI upload endpoint |
| **Package URL** | `https://test.pypi.org/p/llama-models` | Public package page |
| **Authentication** | OIDC Trusted Publishing | Secure, credential-free publishing |
| **Environment** | `testrelease` | GitHub Actions environment protection |

The system uses GitHub's OIDC trusted publishing feature, eliminating the need for API tokens while maintaining security through environment-based access controls.

*Sources: [.github/workflows/publish-to-test-pypi.yml:58-74]()*

## Integration with External Systems

The packaging system integrates with the broader Meta AI ecosystem through repository dispatch events, enabling coordinated releases across multiple repositories.

```mermaid
graph TD
    subgraph "External Integration"
        LLAMA_STACK["llama-stack Repository"]
        DISPATCH_EVENT["repository_dispatch<br/>build-models-package"]
        PAYLOAD["client_payload<br/>source: llama-stack-nightly<br/>version: X.X.XX.devYYYYMMDD"]
    end
    
    subgraph "llama-models Workflow"
        TRIGGER_HANDLER["Workflow Trigger Handler"]
        VERSION_EXTRACT["Extract Version from Payload"]
        BUILD_PROCESS["Standard Build Process"]
    end
    
    subgraph "Output"
        NIGHTLY_PKG["Nightly Package<br/>Coordinated Version"]
    end
    
    LLAMA_STACK --> DISPATCH_EVENT
    DISPATCH_EVENT --> PAYLOAD
    PAYLOAD --> TRIGGER_HANDLER
    TRIGGER_HANDLER --> VERSION_EXTRACT
    VERSION_EXTRACT --> BUILD_PROCESS
    BUILD_PROCESS --> NIGHTLY_PKG
```

**External Repository Integration Flow**

This integration enables the `llama-stack` repository to trigger synchronized package builds, ensuring version consistency across the ecosystem. The dispatch payload includes both source identification and version information, allowing for coordinated releases.

*Sources: [.github/workflows/publish-to-test-pypi.yml:4-12, 27-29]()*