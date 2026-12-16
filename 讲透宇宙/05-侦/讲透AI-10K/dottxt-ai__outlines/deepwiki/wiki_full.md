# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [outlines/__init__.py](outlines/__init__.py)
- [outlines/templates.py](outlines/templates.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_templates.py](tests/test_templates.py)
- [uv.lock](uv.lock)

</details>



Outlines is a Python framework for **structured text generation** with large language models (LLMs). It guarantees that model outputs conform to predefined structures such as JSON schemas, regular expressions, context-free grammars, or Python types during generation. The framework provides a unified interface across multiple LLM providers while maintaining provider independence.

**Key Value Propositions:**
- **Provider-agnostic interface** - Same code runs across OpenAI, local models, vLLM, and more.
- **Simple API** - Pass your desired output type: `model(prompt, output_type)`.
- **Guaranteed valid outputs** - Structured generation ensures conformance during token sampling.
- **Pluggable backends** - Choose between `outlines_core`, `xgrammar`, or `llguidance` for local models.

The framework operates through a layered architecture that separates concerns between model integration, type conversion, and constraint enforcement. This design enables Outlines to support both API-based models (which enforce constraints server-side) and local models (which enforce constraints client-side through logits manipulation).

**Sources:** [README.md:55-65](), [pyproject.toml:5-16](), [outlines/__init__.py:1-23]()

## High-Level Architecture

The Outlines framework is organized into layers that work together to enable structured text generation:

**Layered System Architecture**
```mermaid
graph TB
    subgraph "User_Interface_Layer"
        Generator["Generator"]
        Template["Template"]
        Application["Application"]
        from_transformers["from_transformers()"]
        from_openai["from_openai()"]
        from_llamacpp["from_llamacpp()"]
        from_gemini["from_gemini()"]
    end
    
    subgraph "Model_Integration_Layer"
        subgraph "Steerable_Models"
            Transformers["Transformers"]
            LlamaCpp["LlamaCpp"]
            MLXLM["MLXLM"]
        end
        
        subgraph "Black_Box_Models"
            OpenAI["OpenAI/AsyncOpenAI"]
            Gemini["Gemini"]
            Anthropic["Anthropic"]
            Mistral["Mistral/AsyncMistral"]
            VLLM["VLLM/AsyncVLLM"]
            Ollama["Ollama/AsyncOllama"]
        end
    end
    
    subgraph "Type_System_Layer"
        ModelTypeAdapter["ModelTypeAdapter"]
        python_types_to_terms["python_types_to_terms()"]
        JsonSchema_Term["json_schema"]
        Regex_Term["regex"]
        CFG_Term["cfg"]
    end
    
    subgraph "Constraint_Enforcement_Layer"
        OutlinesCore["outlines_core<br/>LogitsProcessor"]
        XGrammar["xgrammar<br/>LogitsProcessor"]
        LLGuidance["llguidance<br/>LogitsProcessor"]
    end
    
    from_transformers --> Transformers
    from_openai --> OpenAI
    from_llamacpp --> LlamaCpp
    
    Generator --> Transformers
    Generator --> OpenAI
    
    Transformers --> ModelTypeAdapter
    OpenAI --> ModelTypeAdapter
    
    ModelTypeAdapter --> python_types_to_terms
    python_types_to_terms --> JsonSchema_Term
    python_types_to_terms --> Regex_Term
    python_types_to_terms --> CFG_Term
    
    Transformers --> OutlinesCore
    Transformers --> XGrammar
    Transformers --> LLGuidance
```

**Architecture Layers:**

1. **User Interface Layer**: Factory functions like `from_transformers()` or `from_openai()` return `Generator` instances. `Template` [outlines/templates.py:59-66]() provides Jinja2-based prompt management, and `Application` [outlines/applications.py:9]() encapsulates logic into callables.
2. **Model Integration Layer**: Divided into **Steerable Models** (direct logits access) and **Black Box Models** (API-based).
3. **Type System Layer**: The `ModelTypeAdapter` pattern handles input formatting and output type conversion. The system converts Python types to internal `Term` representations (`json_schema`, `regex`, `cfg`) [outlines/__init__.py:20-22]().
4. **Constraint Enforcement Layer**: Three pluggable backends (`outlines_core`, `xgrammar`, `llguidance`) create `LogitsProcessor` instances that mask invalid tokens during generation for steerable models.

**Sources:** [outlines/__init__.py:1-23](), [outlines/templates.py:59-66](), [pyproject.toml:34,54-55]()

## Core Components

### Factory Functions and Model Instantiation

Outlines provides factory functions for each model integration. These functions coordinate between their underlying client/model and the type adapter to enforce output constraints.

| Factory Function | Category | Source File |
|-----------------|----------|-------------|
| `from_openai()` | Black Box | [outlines/models/openai.py]() |
| `from_transformers()` | Steerable | [outlines/models/transformers.py]() |
| `from_llamacpp()` | Steerable | [outlines/models/llamacpp.py]() |
| `from_mlxlm()` | Steerable | [outlines/models/mlxlm.py]() |
| `from_gemini()` | Black Box | [outlines/models/gemini.py]() |
| `from_vllm()` | Black Box/Offline | [outlines/models/vllm.py]() |

For details, see [Installation and Setup](#1.2).

**Sources:** [README.md:89-99](), [outlines/__init__.py:17]()

### Model Categories: Steerable vs Black Box

Outlines categorizes model integrations based on how they enforce constraints:

**Steerable Models** provide direct access to logits during generation. This enables client-side constraint enforcement through `LogitsProcessor` instances that mask invalid tokens at each generation step. These models support all constraint types: JSON schemas, regex patterns, context-free grammars, and choice types.

**Black Box Models** interact with models through APIs that do not expose logits. Constraints are encoded in API-specific parameters (e.g., OpenAI's `response_format`) and enforced server-side. Support varies by provider - most support JSON schemas, but support for regex or CFG is limited.

For details, see [Key Concepts](#1.1).

**Sources:** [README.md:55-65](), [outlines/models/openai.py:157-167]()

### Type System and Templates

The system converts user-provided Python types into internal representations that describe constraints.

**Type Conversion Pipeline**
```mermaid
graph TB
    subgraph "User_Input_Types"
        PydanticModel["Pydantic BaseModel"]
        Enum["Enum"]
        Literal["Literal"]
        BasicTypes["int / str / bool"]
    end
    
    subgraph "Type_Conversion"
        python_types_to_terms["python_types_to_terms()"]
    end
    
    subgraph "Internal_Terms"
        json_schema["json_schema"]
        regex["regex"]
        cfg["cfg"]
    end
    
    PydanticModel --> python_types_to_terms
    Enum --> python_types_to_terms
    BasicTypes --> python_types_to_terms
    
    python_types_to_terms --> json_schema
    python_types_to_terms --> regex
    python_types_to_terms --> cfg
```

The `Template` class [outlines/templates.py:59-66]() allows for dynamic prompt generation using Jinja2. It includes built-in filters for extracting function signatures, docstrings, and schemas [outlines/templates.py:188-193]().

**Sources:** [outlines/templates.py:59-66](), [outlines/templates.py:188-193](), [outlines/__init__.py:20-22]()

## Key Dependencies

Outlines integrates with the Python ML ecosystem through a core engine and optional extensions:

**Core Dependencies** (always installed):
- `outlines_core`: The underlying FSM-based generation engine [pyproject.toml:34]().
- `pydantic`: For data validation and schema generation [pyproject.toml:30]().
- `jinja2`: For prompt templating [pyproject.toml:27]().
- `diskcache`: For persistent caching of compiled constraints [pyproject.toml:29]().

**Optional Dependencies**:
- `transformers`: For HuggingFace model support [pyproject.toml:52]().
- `openai`: For OpenAI API integration [pyproject.toml:48]().
- `vllm`: For high-throughput serving [pyproject.toml:53]().
- `xgrammar` / `llguidance`: Alternative backends for structured generation [pyproject.toml:54-55]().

**Sources:** [pyproject.toml:26-55]()

---
- [Key Concepts](#1.1) — Explain fundamental concepts including steerable vs black box models, the type system, structured generation philosophy, and the adapter pattern
- [Installation and Setup](#1.2) — Guide users through installing outlines, understanding dependencies, and setting up their development environment

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/guide/architecture.md](docs/guide/architecture.md)
- [docs/index.md](docs/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [outlines/generator.py](outlines/generator.py)
- [outlines/models/base.py](outlines/models/base.py)
- [tests/test_generator.py](tests/test_generator.py)

</details>



This page explains the fundamental concepts underlying the Outlines framework and how its components work together to enable structured text generation. Outlines operates by constraining the language model at generation time, ensuring the output matches specific patterns like JSON schemas, regular expressions, or context-free grammars.

## Steerable vs. Black-Box Models

Outlines categorizes model integrations based on how much control the library has over the token selection process. This distinction determines whether Outlines builds a custom logits processor or delegates the constraint logic to an external provider.

| Category | Description | Examples |
| :--- | :--- | :--- |
| **Steerable Models** | Outlines directly applies a `LogitsProcessor` to the model's output distribution during generation. | `Transformers`, `LlamaCpp`, `MLXLM` |
| **Black-Box Models** | Outlines delegates structured generation to the provider's API or a specialized inference server. | `OpenAI`, `Anthropic`, `Gemini`, `vLLM`, `Ollama` |

**Model Hierarchy and Data Flow:**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt + Output Type"]
    end

    subgraph "Code Entity Space"
        A --> B["Generator Factory"]
        B --> C{"Model Type?"}
        
        C -- "SteerableModel" --> D["SteerableGenerator"]
        C -- "BlackBoxModel" --> E["BlackBoxGenerator"]
        
        D --> F["build_logits_processor"]
        F --> G["OutlinesLogitsProcessor"]
        
        E --> H["model.generate(prompt, output_type)"]
        G --> I["model.generate(prompt, logits_processor)"]
    end
```
Sources: [outlines/models/base.py:12-27](), [outlines/generator.py:197-213](), [docs/guide/architecture.md:13-27]()

## The Type System and DSL

Outlines uses a unified type system to bridge Python types and structured constraints. The `python_types_to_terms` function acts as the entry point, converting standard Python objects into internal `Term` representations.

**Type Conversion Pipeline:**
```mermaid
graph LR
    subgraph "Python Types"
        A["int/float/str"]
        B["Pydantic/TypedDict"]
        C["Enum/Literal"]
    end

    subgraph "Outlines Terms"
        A --> D["Regex Term"]
        B --> E["JsonSchema Term"]
        C --> F["Alternatives Term"]
    end

    subgraph "Execution"
        D --> G["RegexLogitsProcessor"]
        E --> H["JsonSchemaLogitsProcessor"]
        F --> G
    end
```
Sources: [outlines/types/dsl.py:25-25](), [outlines/generator.py:237-250](), [docs/guide/architecture.md:117-152]()

## The Adapter Pattern (`ModelTypeAdapter`)

To maintain provider independence, Outlines uses the `ModelTypeAdapter` to handle format conversion between the Outlines core and specific model providers. This ensures that the same `Generator` interface works whether you are calling a local HuggingFace model or the OpenAI API.

The `ModelTypeAdapter` defines two critical operations:
1.  `format_input`: Converts user input (like strings or message lists) into the specific format expected by the backend (e.g., OpenAI's `messages` array).
2.  `format_output_type`: Converts the desired structure (like a Pydantic model) into the backend's specific configuration (e.g., OpenAI's `response_format` or a local `LogitsProcessor`).

Sources: [outlines/models/base.py:7-60](), [docs/guide/architecture.md:47-70]()

## Structured Generation Philosophy

The core philosophy of Outlines is that **parsing is a failure of generation**. Instead of attempting to fix malformed JSON or text after it is generated, Outlines enforces constraints at the token level.

**Constraint Enforcement Process:**
```mermaid
graph TB
    subgraph "Token Selection Loop"
        A["Model Logits"] --> B["get_allowed_tokens"]
        B --> C["Mask Invalid Tokens"]
        C --> D["Biased Logits"]
        D --> E["Sampler"]
        E --> F["Selected Token"]
        F --> G["Update FSM State"]
        G --> B
    end

    subgraph "Code Entities"
        B --- H["FSM/Guide"]
        C --- I["bias_logits"]
        G --- J["LogitsProcessor.state"]
    end
```
Sources: [outlines/generator.py:200-213](), [README.md:55-76](), [docs/index.md:15-23]()

## Unified Generator Interface

The `Generator` class (and its variants `SteerableGenerator`, `BlackBoxGenerator`, and `AsyncBlackBoxGenerator`) encapsulates both the model and the constraint. This design allows for expensive operations—like compiling a Regex into a Finite State Machine—to happen once during initialization rather than on every request.

*   **Caching:** For `SteerableGenerator`, the `logits_processor` is built and stored upon instantiation.
*   **Uniformity:** Users interact with the `Generator` through `__call__`, `batch()`, and `stream()` regardless of the underlying backend.

Sources: [outlines/generator.py:1-27](), [outlines/generator.py:197-245](), [docs/guide/architecture.md:72-115]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/utility/regex_dsl.md](docs/features/utility/regex_dsl.md)
- [docs/guide/getting_started.md](docs/guide/getting_started.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [pyproject.toml](pyproject.toml)
- [tests/types/test_custom_types.py](tests/types/test_custom_types.py)
- [uv.lock](uv.lock)

</details>



This page provides technical guidance for installing the Outlines library and configuring its diverse model integrations. Outlines is designed with a modular architecture, allowing users to install only the dependencies required for their specific hardware or API provider.

## Installation Requirements

Outlines requires Python 3.10 to 3.13. The project uses `setuptools_scm` for versioning and `uv` as the recommended package manager for high-performance dependency resolution.

```mermaid
graph TD
    subgraph "System Environment"
        Python["Python 3.10 - 3.13"]
        PackageMgr["uv / pip"]
    end

    subgraph "Core Runtime"
        Outlines["outlines package"]
        OC["outlines_core == 0.2.14"]
        Pydantic["pydantic >= 2.0"]
        Jinja["jinja2"]
    end

    Python --> PackageMgr
    PackageMgr --> Outlines
    Outlines --> OC
    Outlines --> Pydantic
    Outlines --> Jinja
```

Sources: [pyproject.toml:9](), [pyproject.toml:26-37](), [uv.lock:1-3]()

## Dependency Management

The library utilizes optional dependencies (extras) to manage the large footprint of various LLM backends.

### Basic Installation

To install the core library with standard structured generation support (Regex, JSON Schema via `outlines_core`):

```bash
# Using uv (Recommended)
uv pip install outlines

# Using pip
pip install outlines
```

### Optional Dependencies (Extras)

Outlines categorizes its integrations into API-based "Black Box" models and local "Steerable" models. You must install the corresponding extra to use these features.

| Extra | Command | Primary Dependencies |
| :--- | :--- | :--- |
| **OpenAI** | `pip install outlines[openai]` | `openai` |
| **Transformers** | `pip install outlines[transformers]` | `transformers`, `accelerate`, `sentencepiece` |
| **vLLM** | `pip install outlines[vllm]` | `openai` (for server), `vllm` (for offline) |
| **Llama.cpp** | `pip install outlines[llamacpp]` | `llama-cpp-python`, `huggingface-hub`, `numba` |
| **MLX (Apple)** | `pip install outlines[mlxlm]` | `mlx`, `mlx-lm`, `datasets` |
| **Gemini** | `pip install outlines[gemini]` | `google-genai` |
| **Anthropic** | `pip install outlines[anthropic]` | `anthropic` |
| **Mistral** | `pip install outlines[mistral]` | `mistralai` |

Sources: [pyproject.toml:40-57](), [docs/guide/installation.md:33-51]()

## Development Environment Setup

For contributors, Outlines provides a comprehensive `test` extra that includes all supported backends and testing utilities.

```bash
# Clone the repository
git clone https://github.com/dottxt-ai/outlines.git
cd outlines

# Install development dependencies
uv pip install -e ".[test]"
```

### Testing Infrastructure
The testing suite relies on `pytest` and includes specific configurations for handling various model types.

- **GPU Testing**: `vllm` is excluded from the standard lock file due to circular dependencies with `outlines-core`. For GPU-bound tests, install it manually: `pip install vllm`.
- **Mocking**: The suite uses `responses` for API mocking and `pytest-mock` for internal logic verification.

Sources: [pyproject.toml:58-97](), [pyproject.toml:100-102](), [pyproject.toml:122-134]()

## Model Integration Flow

Outlines uses factory functions to bridge the gap between third-party clients and the internal `Generator` interface.

### Steerable vs. Black Box Initialization

The initialization process differs based on whether the backend allows direct logit manipulation.

```mermaid
graph LR
    subgraph "Natural Language Space (User Input)"
        Prompt["'Write a story about a cat'"]
        Type["int / Pydantic / Regex"]
    end

    subgraph "Code Entity Space (outlines.models)"
        direction TB
        F_HF["outlines.from_transformers()"]
        F_OAI["outlines.from_openai()"]
        F_VLLM["outlines.from_vllm_offline()"]
        
        HF_Client["transformers.AutoModelForCausalLM"]
        OAI_Client["openai.OpenAI"]
        VLLM_Client["vllm.LLM"]
    end

    Prompt --> F_HF
    Type --> F_HF
    HF_Client --> F_HF
    
    Prompt --> F_OAI
    OAI_Client --> F_OAI
    
    VLLM_Client --> F_VLLM
```

Sources: [docs/guide/getting_started.md:31-173](), [outlines/models/__init__.py:1-20]() (implied by factory pattern)

### Implementation Examples

#### Hugging Face Transformers
The `from_transformers` function wraps the native `AutoModel` and `AutoTokenizer`.

```python
import outlines
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "HuggingFaceTB/SmolLM2-135M-Instruct"
hf_model = AutoModelForCausalLM.from_pretrained(model_name)
hf_tokenizer = AutoTokenizer.from_pretrained(model_name)

model = outlines.from_transformers(hf_model, hf_tokenizer)
```
Sources: [docs/guide/getting_started.md:71-86]()

#### OpenAI API
The `from_openai` function adapts the standard OpenAI client for structured generation.

```python
import outlines
from openai import OpenAI

openai_client = OpenAI()
model = outlines.from_openai(openai_client, "gpt-4o")
```
Sources: [docs/guide/getting_started.md:58-69]()

## Configuration and Caching

Outlines uses a disk-based caching system to store compiled Finite State Machines (FSMs) and index-to-token mappings, significantly speeding up subsequent runs with the same constraints.

- **Cache Implementation**: `diskcache` and `cloudpickle`.
- **Environment Variables**:
    - `OUTLINES_CACHE_DIR`: Set the directory for the disk cache.
    - `OUTLINES_DISABLE_CACHE`: Set to `1` to disable the caching mechanism.

Sources: [pyproject.toml:28-29](), [uv.lock:154-155]() (implied by dependency inclusion)

## Verification

To verify the installation and backend setup, run a basic generation task using a native Python type:

```python
import outlines

# Using a dummy or lightweight model for verification
# result = model("How many planets?", int)
# print(result)
```

Sources: [docs/guide/getting_started.md:214-223]()

---

# Page: Model Integrations

# Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/index.md](docs/features/models/index.md)
- [llm.txt](llm.txt)
- [outlines/models/__init__.py](outlines/models/__init__.py)
- [outlines/models/openai.py](outlines/models/openai.py)
- [outlines/models/tokenizer.py](outlines/models/tokenizer.py)
- [outlines/models/transformers.py](outlines/models/transformers.py)
- [scripts/gen_ref_pages.py](scripts/gen_ref_pages.py)
- [tests/models/test_openai.py](tests/models/test_openai.py)
- [tests/models/test_tokenizer.py](tests/models/test_tokenizer.py)
- [tests/models/test_transformers.py](tests/models/test_transformers.py)

</details>



Outlines provides a unified interface for language models across different providers and inference engines. The integration layer supports two fundamental categories of models: **steerable models** (with direct logits access) and **black box models** (API-based). This design enables seamless switching between providers while preserving structured generation capabilities.

This page provides an overview of the model integration architecture. For specific integrations, see:
- [API-Based Models](#2.1) — Explain the black box model category, how outlines interacts with API-based LLMs, and the limitations/capabilities of this approach
- [Local Model Backends](#2.2) — Explain steerable models, the benefits of local inference, and how outlines provides direct logits control
- [Inference Server Integrations](#2.3) — Document integrations with inference servers that handle structured generation server-side, including vLLM, SGLang, and TGI, explaining the server vs offline distinction
- [Vision and Multimodal Models](#2.4) — Document multimodal capabilities across different integrations, including image inputs, the Vision factory function, and model-specific support

For structured generation capabilities, see [Structured Generation](#3). For deployment, see [Deployment](#7).

## Model Categories

Outlines organizes model integrations into two fundamental categories based on the level of control available during generation. The system differentiates between `SteerableModel` and `BlackBoxModel` (including its asynchronous counterpart `AsyncBlackBoxModel`).

### Category Overview Diagram

```mermaid
graph TB
    subgraph "Steerable Models - Direct Logits Control"
        [Transformers]
        [LlamaCpp]
        [MLXLM]
    end
    
    subgraph "Black Box Models - API-Based"
        [OpenAI]
        [Gemini]
        [Anthropic]
        [Mistral]
        [Dottxt]
        [Ollama]
        [LMStudio]
    end
    
    subgraph "Constraint Enforcement"
        SC["Steerable: OutlinesLogitsProcessor<br/>Backends: OutlinesCore, XGrammar, LLGuidance"]
        BC["Black Box: Native API Features<br/>response_format, json_schema, etc."]
    end
    
    [Transformers] --> SC
    [LlamaCpp] --> SC
    [MLXLM] --> SC
    
    [OpenAI] --> BC
    [Gemini] --> BC
    [Anthropic] --> BC
    [Mistral] --> BC
    [Dottxt] --> BC
    [Ollama] --> BC
    [LMStudio] --> BC
```

Sources: [outlines/models/__init__.py:32-55]()

### Steerable Models

Steerable models provide direct access to token probabilities (logits) during generation, allowing Outlines to enforce constraints by manipulating the probability distribution at each generation step using an `OutlinesLogitsProcessor`. These models support all constraint types (JSON Schema, Regex, CFG) through multiple backend options.

**Supported Integrations:**
- **Transformers**: Integration with the HuggingFace `transformers` library, supporting `PreTrainedModel` and `PreTrainedTokenizer`. [outlines/models/transformers.py:198-214]()
- **LlamaCpp**: Integration for GGUF format models via `llama-cpp-python`. [outlines/models/__init__.py:15]()
- **MLXLM**: Optimized for Apple Silicon using the MLX framework. [outlines/models/__init__.py:18]()

### Black Box Models

Black box models are accessed through APIs where Outlines cannot directly control logits. Instead, these integrations rely on native API features for structured generation, such as OpenAI's `response_format`.

**Supported Integrations:**
- **OpenAI**: Supports `json_schema` and `json_object` modes. Does not support `Regex` or `CFG` types. [outlines/models/openai.py:153-165]()
- **Mistral**: Supports synchronous and asynchronous clients with JSON schema constraints. [outlines/models/__init__.py:17]()
- **Ollama**: Local model serving with vision and structured generation support. [outlines/models/__init__.py:19]()
- **Gemini**, **Anthropic**, **Dottxt**, **LMStudio**: Various levels of support for multimodal inputs and structured outputs. [outlines/models/__init__.py:11-16]()

## Type Adapter Pattern

All model integrations use the `ModelTypeAdapter` pattern to convert between Outlines' unified interface and provider-specific APIs. Each model implementation (e.g., `OpenAI`, `Transformers`) contains a dedicated adapter that handles input formatting and output type conversion.

### Type Adapter Architecture

```mermaid
graph LR
    subgraph "outlines.inputs"
        StrInput["str"]
        ChatInput["Chat"]
        ImgInput["Image"]
    end
    
    subgraph "Type Adapters"
        OA["OpenAITypeAdapter"]
        TA["TransformersTypeAdapter"]
    end
    
    subgraph "Provider Methods"
        O_FI["OpenAITypeAdapter.format_input"]
        O_FO["OpenAITypeAdapter.format_output_type"]
        T_FI["TransformersTypeAdapter.format_input"]
        T_FO["TransformersTypeAdapter.format_output_type"]
    end
    
    StrInput --> OA
    ChatInput --> OA
    ImgInput --> OA
    
    OA --> O_FI
    OA --> O_FO
    
    TA --> T_FI
    TA --> T_FO
```

Sources: [outlines/models/openai.py:33-40](), [outlines/models/transformers.py:133-140]()

### Type Adapter Responsibilities

The `ModelTypeAdapter` defines the protocol for preparing arguments for the underlying inference engine:

1.  **`format_input(model_input)`**: Converts high-level inputs (like `Chat` or `Image`) into the format expected by the provider (e.g., the `messages` array for OpenAI). [outlines/models/openai.py:42-91]()
2.  **`format_output_type(output_type)`**: Converts Outlines constraint types (like `JsonSchema`) into provider-specific arguments (e.g., `response_format` for OpenAI or a `LogitsProcessorList` for Transformers). [outlines/models/openai.py:138-152](), [outlines/models/transformers.py:174-196]()

## Factory Functions

Outlines provides a standardized set of loader functions, typically named `from_[provider]`, to initialize model instances. These functions abstract away the complexity of setting up the underlying clients and adapters.

| Loader Function | Returns | Purpose |
| :--- | :--- | :--- |
| `from_openai` | `OpenAI` or `AsyncOpenAI` | Wraps OpenAI/AzureOpenAI clients. [outlines/models/openai.py:512]() |
| `from_transformers` | `Transformers` | Wraps HuggingFace model/tokenizer. [outlines/models/transformers.py:443]() |
| `from_vllm` | `VLLM` or `AsyncVLLM` | Connects to vLLM inference servers. [outlines/models/vllm.py:176]() |
| `from_llamacpp` | `LlamaCpp` | Loads GGUF models locally. [outlines/models/llamacpp.py:202]() |

Sources: [outlines/models/__init__.py:11-30]()

## Model Capabilities Overview

The following table summarizes high-level capabilities across the major integration categories. For a detailed feature matrix, see the [API-Based Models](#2.1).

| Feature | Steerable (Local) | Black Box (API) | Server (vLLM/TGI) |
| :--- | :--- | :--- | :--- |
| **Constraint Types** | Full (Regex, JSON, CFG) | Limited (Mostly JSON) | Full (Server-side) |
| **Logits Control** | Direct (`OutlinesLogitsProcessor`) | None (Provider Managed) | Indirect (Guided Decoding) |
| **Multimodal** | Supported (`TransformersMultiModal`) | Supported (Vision API) | Supported (Server dependent) |
| **Streaming** | Implementation specific | Widely supported | Supported |

Sources: [docs/features/models/index.md:87-100](), [outlines/models/__init__.py:32-55]()

---

# Page: API-Based Models

# API-Based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/anthropic.md](docs/features/models/anthropic.md)
- [docs/features/models/dottxt.md](docs/features/models/dottxt.md)
- [docs/features/models/gemini.md](docs/features/models/gemini.md)
- [docs/features/models/ollama.md](docs/features/models/ollama.md)
- [docs/features/models/openai.md](docs/features/models/openai.md)
- [docs/features/models/openai_compatible.md](docs/features/models/openai_compatible.md)
- [outlines/models/__init__.py](outlines/models/__init__.py)
- [outlines/models/openai.py](outlines/models/openai.py)
- [tests/models/test_openai.py](tests/models/test_openai.py)

</details>



API-Based Models (also called "Black Box Models") are external LLM services accessed through their REST APIs. Unlike local models, Outlines cannot directly manipulate token probabilities during generation. Instead, these integrations rely on each provider's native structured generation features (if available) or fallback to unstructured text generation.

For information about local models with direct logits control, see [Local Model Backends](#2.2). For server-side structured generation with vLLM, see [Inference Server Integrations](#2.3).

---

## Architecture Overview

API-based models in Outlines follow a fundamentally different architecture than steerable models. The key distinction is that Outlines acts as a client to external services rather than controlling generation directly.

### Black Box Model Integration Pattern

```mermaid
graph TB
    subgraph "Outlines Library Space"
        User["User Code"]
        ModelWrapper["Model Class<br/>(OpenAI, Gemini, etc.)"]
        TypeAdapter["ModelTypeAdapter subclass<br/>(format_input, format_output_type)"]
    end
    
    subgraph "External Service Space"
        API["Provider REST API<br/>(completions.create, etc.)"]
        NativeFeatures["Native Structured<br/>Generation Features"]
    end
    
    User -->|"generate(prompt, output_type)"| ModelWrapper
    ModelWrapper -->|"format_input(prompt)"| TypeAdapter
    ModelWrapper -->|"format_output_type(output_type)"| TypeAdapter
    TypeAdapter -->|"API-specific params"| ModelWrapper
    ModelWrapper -->|"HTTP Request (JSON)"| API
    API -->|"Uses if available"| NativeFeatures
    API -->|"JSON Response"| ModelWrapper
    ModelWrapper -->|"Extracted text"| User
```

**Sources:** [outlines/models/openai.py:33-210](), [outlines/models/gemini.py:31-244](), [outlines/models/anthropic.py:15-126](), [outlines/models/base.py:15-40]()

In this architecture:
1. **User Code** calls the model wrapper's `generate()` method with a prompt and optional output type.
2. **Model Wrapper** delegates to the type adapter for formatting.
3. **TypeAdapter** transforms inputs and output types to provider-specific API parameters.
4. **Provider API** performs generation using its native features.
5. **Response** is extracted and returned to the user.

---

## The Type Adapter Pattern

All API-based model integrations implement the `ModelTypeAdapter` protocol, which defines core methods for translating between Outlines' abstractions and provider-specific API formats.

### ModelTypeAdapter Interface

```mermaid
classDiagram
    class ModelTypeAdapter {
        <<interface>>
        +format_input(model_input) dict
        +format_output_type(output_type) dict
    }
    
    class OpenAITypeAdapter {
        +format_input(model_input) list
        +format_output_type(output_type) dict
        -_create_message(role, content) dict
        +format_json_output_type(schema) dict
        +format_json_mode_type() dict
    }
    
    class GeminiTypeAdapter {
        +format_input(model_input) dict
        +format_output_type(output_type) dict
        -_create_message(role, content) dict
        +format_enum_output_type(output_type) dict
        +format_json_output_type(output_type) dict
    }
    
    class AnthropicTypeAdapter {
        +format_input(model_input) dict
        +format_output_type(output_type) dict
    }
    
    class DottxtTypeAdapter {
        +format_input(model_input) str
        +format_output_type(output_type) str
    }
    
    ModelTypeAdapter <|-- OpenAITypeAdapter
    ModelTypeAdapter <|-- GeminiTypeAdapter
    ModelTypeAdapter <|-- AnthropicTypeAdapter
    ModelTypeAdapter <|-- DottxtTypeAdapter
```

**Sources:** [outlines/models/base.py:15-40](), [outlines/models/openai.py:33-210](), [outlines/models/gemini.py:31-244](), [outlines/models/anthropic.py:15-126](), [outlines/models/dottxt.py:14-79]()

### Type Adapter Methods

#### `format_input(model_input)`
Converts user-provided input into the API's expected format. It uses `@singledispatchmethod` to handle `str`, `list` (multimodal), and `Chat` instances [outlines/models/openai.py:42-91]().

#### `format_output_type(output_type)`
Converts Outlines type specifications (`JsonSchema`, `Regex`, `CFG`, etc.) into provider-specific parameters. For example, `OpenAITypeAdapter` converts `JsonSchema` into the `response_format` dictionary required by the OpenAI client [outlines/models/openai.py:138-183]().

---

## Input Format Support

| Input Type | Description | Supported By |
|------------|-------------|--------------|
| `str` | Simple text prompt | All models |
| `list` | Multimodal: `[prompt, Image(...), ...]` | OpenAI, Gemini, Anthropic, Ollama |
| `Chat` | Multi-turn conversation | OpenAI, Gemini, Anthropic, Ollama |

**Sources:** [outlines/models/openai.py:62-91](), [outlines/models/gemini.py:61-84](), [docs/features/models/ollama.md:68-100]()

### Vision and Chat
For vision-capable models, pass a list where the first element is the prompt and subsequent elements are `Image` objects [outlines/models/openai.py:72-80](). For multi-turn conversations, use the `Chat` input type [outlines/models/openai.py:82-91]().

---

## Output Type Support

Different API providers support different structured generation features. Outlines unifies these through the `format_output_type()` method.

### Capability Matrix

| Output Type | OpenAI | Gemini | Anthropic | Dottxt | Ollama |
|-------------|--------|--------|-----------|--------|--------|
| **JSON Schema** | ✅ | ✅ | ❌ | ✅ | ✅ |
| **JSON Mode** | ✅ | ❌ | ❌ | ❌ | ❌ |
| **Enum / Choice** | ❌ | ✅ | ❌ | ❌ | ❌ |
| **Regex / CFG** | ❌ | ❌ | ❌ | ❌ | ❌ |

**Sources:** [outlines/models/openai.py:138-183](), [outlines/models/gemini.py:144-243](), [outlines/models/anthropic.py:117-126](), [docs/features/models/ollama.md:227-251]()

---

## Integration Sub-topics

### [OpenAI Integration](#2.1.1)
Wraps `openai.OpenAI` and `openai.AsyncOpenAI` clients. Supports Structured Outputs via `json_schema` with `strict: True` [outlines/models/openai.py:181-198]().
For details, see [OpenAI Integration](#2.1.1).

### [Gemini Integration](#2.1.2)
Wraps `google.genai.Client`. Supports `response_mime_type` for JSON and enums [outlines/models/gemini.py:144-243]().
For details, see [Gemini Integration](#2.1.2).

### [Anthropic Integration](#2.1.3)
Wraps `anthropic.Anthropic`. Primarily for unstructured text and vision, as Anthropic does not natively support schema-constrained generation via API parameters in this implementation [outlines/models/anthropic.py:117-126]().
For details, see [Anthropic Integration](#2.1.3).

### [Mistral Integration](#2.1.4)
Provides `Mistral` and `AsyncMistral` clients with JSON schema support [outlines/models/mistral.py:1-180]().
For details, see [Mistral Integration](#2.1.4).

### [Dottxt Integration](#2.1.5)
Integrates with the Dottxt service. Requires an `output_type` as it focuses on constrained generation [docs/features/models/dottxt.md:41-44]().
For details, see [Dottxt Integration](#2.1.5).

### [Ollama Integration](#2.1.6)
Supports local model serving via the Ollama API. Provides JSON schema-based structured generation [docs/features/models/ollama.md:227-251]().
For details, see [Ollama Integration](#2.1.6).

### [LMStudio Integration](#2.1.7)
Provides synchronous and asynchronous clients for LMStudio's local server [outlines/models/lmstudio.py:1-150]().
For details, see [LMStudio Integration](#2.1.7).

### [OpenAI-Compatible APIs](#2.1.8)
A generic pattern for using providers like Groq or Together AI by pointing the OpenAI client to a custom `base_url` [docs/features/models/openai_compatible.md:13-29]().
For details, see [OpenAI-Compatible APIs](#2.1.8).

---

## Comparison: Black Box vs. Steerable

The fundamental difference is where constraint enforcement happens.

```mermaid
graph LR
    subgraph "Black Box (API-Based)"
        A1["User"] --> A2["Model Wrapper"]
        A2 --> A3["HTTP Request"]
        A3 --> A4["Provider Server"]
        A4 --> A5["Provider Logic"]
        A5 --> A6["Generated Text"]
        A6 --> A1
    end
    
    subgraph "Steerable (Local)"
        B1["User"] --> B2["Generator Class"]
        B2 --> B3["LogitsProcessor subclass"]
        B3 --> B4["Local Model (Transformers/MLX)"]
        B4 --> B5["Logits Tensor"]
        B5 --> B3
        B3 --> B6["Masked Logits"]
        B6 --> B4
        B4 --> B1
    end
```

**Sources:** [outlines/models/openai.py:212-360](), [outlines/models/__init__.py:32-45]()

---

# Page: OpenAI Integration

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/__init__.py](outlines/models/__init__.py)
- [outlines/models/openai.py](outlines/models/openai.py)
- [tests/models/test_dottxt_type_adapter.py](tests/models/test_dottxt_type_adapter.py)
- [tests/models/test_openai.py](tests/models/test_openai.py)
- [tests/models/test_openai_type_adapter.py](tests/models/test_openai_type_adapter.py)

</details>



## Purpose and Scope

This document describes the OpenAI API integration in the `outlines` library. The integration provides a thin wrapper around the `openai` Python client to support structured generation using OpenAI's native JSON schema feature. The wrapper follows outlines' adapter pattern to provide a consistent interface while delegating constraint enforcement to OpenAI's API.

For information about other API-based models, see [API-Based Models](#2.1). For local model integrations with direct logits control, see [Local Model Backends](#2.2). For server-side structured generation with OpenAI compatibility, see [Inference Server Integrations](#2.3).

**Sources:** [outlines/models/openai.py:1-549]()

---

## Architecture Overview

The OpenAI integration consists of three main components that follow the type adapter pattern used throughout outlines:

```mermaid
graph TB
    subgraph "User Interface"
        User["User Code"]
    end
    
    subgraph "Wrapper Classes"
        OpenAI["OpenAI (outlines.models.openai.OpenAI)"]
        AsyncOpenAI["AsyncOpenAI (outlines.models.openai.AsyncOpenAI)"]
        Factory["from_openai() (outlines.models.openai.from_openai)"]
    end
    
    subgraph "Type Adapter"
        TypeAdapter["OpenAITypeAdapter (outlines.models.openai.OpenAITypeAdapter)"]
        FormatInput["format_input()"]
        FormatOutput["format_output_type()"]
    end
    
    subgraph "OpenAI Clients"
        OpenAIClient["openai.OpenAI"]
        AsyncOpenAIClient["openai.AsyncOpenAI"]
        AzureClient["openai.AzureOpenAI"]
        AsyncAzureClient["openai.AsyncAzureOpenAI"]
    end
    
    subgraph "API Methods"
        ChatCompletions["chat.completions.create()"]
    end
    
    User --> Factory
    Factory --> OpenAI
    Factory --> AsyncOpenAI
    
    OpenAI --> TypeAdapter
    AsyncOpenAI --> TypeAdapter
    
    TypeAdapter --> FormatInput
    TypeAdapter --> FormatOutput
    
    OpenAI --> OpenAIClient
    OpenAI --> AzureClient
    AsyncOpenAI --> AsyncOpenAIClient
    AsyncOpenAI --> AsyncAzureClient
    
    OpenAIClient --> ChatCompletions
    AsyncOpenAIClient --> ChatCompletions
    AzureClient --> ChatCompletions
    AsyncAzureClient --> ChatCompletions
```

**Diagram: OpenAI Integration Component Architecture**

The architecture separates concerns into:
- **Wrapper classes** (`OpenAI`, `AsyncOpenAI`) manage client instances and orchestrate generation [outlines/models/openai.py:209-509]().
- **Type adapter** (`OpenAITypeAdapter`) transforms outlines types into OpenAI API parameters [outlines/models/openai.py:33-207]().
- **Factory function** (`from_openai()`) provides convenient client initialization [outlines/models/openai.py:512-548]().

**Sources:** [outlines/models/openai.py:33-549](), [outlines/models/__init__.py:20]()

---

## OpenAITypeAdapter

The `OpenAITypeAdapter` class implements the `ModelTypeAdapter` protocol to convert outlines' input and output types into OpenAI-specific API parameters.

```mermaid
graph LR
    subgraph "Input Types (outlines.inputs)"
        StrInput["str"]
        ListInput["list (multimodal)"]
        ChatInput["Chat"]
    end
    
    subgraph "OpenAITypeAdapter Methods"
        FormatInput["format_input()"]
        FormatStrInput["format_str_model_input()"]
        FormatListInput["format_list_model_input()"]
        FormatChatInput["format_chat_model_input()"]
        CreateMessage["_create_message()"]
        CreateImgContent["_create_img_content()"]
    end
    
    subgraph "Output Types (outlines.types)"
        NoneOutput["None"]
        DictOutput["dict"]
        JsonSchemaOutput["JsonSchema"]
        RegexOutput["Regex (unsupported)"]
        CFGOutput["CFG (unsupported)"]
    end
    
    subgraph "OpenAITypeAdapter Output Methods"
        FormatOutputType["format_output_type()"]
        FormatJsonOutput["format_json_output_type()"]
        FormatJsonMode["format_json_mode_type()"]
    end
    
    subgraph "API Parameters"
        Messages["messages: list[dict]"]
        ResponseFormat["response_format: dict"]
    end
    
    StrInput --> FormatInput
    ListInput --> FormatInput
    ChatInput --> FormatInput
    
    FormatInput --> FormatStrInput
    FormatInput --> FormatListInput
    FormatInput --> FormatChatInput
    
    FormatStrInput --> CreateMessage
    FormatListInput --> CreateMessage
    FormatChatInput --> CreateMessage
    CreateMessage --> CreateImgContent
    
    CreateMessage --> Messages
    
    NoneOutput --> FormatOutputType
    DictOutput --> FormatOutputType
    JsonSchemaOutput --> FormatOutputType
    RegexOutput --> FormatOutputType
    CFGOutput --> FormatOutputType
    
    FormatOutputType --> FormatJsonOutput
    FormatOutputType --> FormatJsonMode
    
    FormatJsonOutput --> ResponseFormat
    FormatJsonMode --> ResponseFormat
```

**Diagram: OpenAITypeAdapter Data Flow**

### Input Formatting

The adapter uses single-dispatch methods to handle different input types [outlines/models/openai.py:42-91]():

| Input Type | Method | Output Format |
|------------|--------|---------------|
| `str` | `format_str_model_input()` | `[{"role": "user", "content": str}]` |
| `list` | `format_list_model_input()` | `[{"role": "user", "content": [text, images...]}]` |
| `Chat` | `format_chat_model_input()` | List of message dicts with roles and content |

**Sources:** [outlines/models/openai.py:42-127]()

### Output Type Formatting

The adapter converts outlines constraint types into OpenAI's `response_format` parameter [outlines/models/openai.py:138-207]():

| Output Type | OpenAI Format | Notes |
|-------------|---------------|-------|
| `None` | Empty dict `{}` | No constraints |
| `dict` | `{"response_format": {"type": "json_object"}}` | JSON mode |
| `JsonSchema` | `{"response_format": {"type": "json_schema", "json_schema": {...}}}` | Structured outputs |
| `Regex` | Raises `TypeError` | Not supported by OpenAI |
| `CFG` | Raises `TypeError` | Not supported by OpenAI |

**Sources:** [outlines/models/openai.py:138-207]()

---

## Synchronous Client: OpenAI

The `OpenAI` class wraps `openai.OpenAI` and `openai.AzureOpenAI` clients to provide synchronous generation [outlines/models/openai.py:209-359]().

### Key Methods

#### `generate()`

Performs synchronous text generation with optional structured output [outlines/models/openai.py:238-296]():

```python
def generate(
    self,
    model_input: Union[Chat, list, str],
    output_type: Optional[Union[type[BaseModel], str]] = None,
    **inference_kwargs: Any,
) -> Union[str, list[str]]
```

The method:
1. Formats input using `type_adapter.format_input()` [outlines/models/openai.py:257]()
2. Formats output type using `type_adapter.format_output_type()` [outlines/models/openai.py:258]()
3. Calls `client.chat.completions.create()` [outlines/models/openai.py:265]()
4. Handles errors and refusals [outlines/models/openai.py:277-291]()
5. Returns single string or list of strings (when `n > 1`) [outlines/models/openai.py:293-296]()

**Sources:** [outlines/models/openai.py:238-296]()

#### `generate_stream()`

Streams text generation token by token [outlines/models/openai.py:308-359]():

```python
def generate_stream(
    self,
    model_input: Union[Chat, list, str],
    output_type: Optional[Union[type[BaseModel], str]] = None,
    **inference_kwargs,
) -> Iterator[str]
```

Returns an iterator that yields text chunks as they're generated by the API.

**Sources:** [outlines/models/openai.py:308-359]()

#### `generate_batch()`

Not implemented - raises `NotImplementedError` because the OpenAI library doesn't support batch inference in this context [outlines/models/openai.py:298-306]().

---

## Asynchronous Client: AsyncOpenAI

The `AsyncOpenAI` class provides asynchronous generation using `openai.AsyncOpenAI` and `openai.AsyncAzureOpenAI` clients [outlines/models/openai.py:362-509]().

The `AsyncOpenAI` class mirrors the synchronous `OpenAI` interface but with async/await semantics. All methods are identical except they're declared as `async` and use `await` for API calls [outlines/models/openai.py:413-509]().

**Sources:** [outlines/models/openai.py:362-509]()

---

## Factory Function: from_openai()

The `from_openai()` function provides a convenient way to create model instances from OpenAI clients [outlines/models/openai.py:512-548]():

```python
def from_openai(
    client: Union[
        "OpenAIClient",
        "AsyncOpenAIClient",
        "AzureOpenAIClient",
        "AsyncAzureOpenAIClient",
    ],
    model_name: Optional[str] = None,
) -> Union[OpenAI, AsyncOpenAI]
```

The function automatically detects the client type and returns the appropriate wrapper [outlines/models/openai.py:539-548]():

| Client Type | Return Type |
|-------------|-------------|
| `openai.OpenAI` | `OpenAI` |
| `openai.AsyncOpenAI` | `AsyncOpenAI` |
| `openai.AzureOpenAI` | `OpenAI` |
| `openai.AsyncAzureOpenAI` | `AsyncOpenAI` |

**Sources:** [outlines/models/openai.py:512-548]()

---

## Vision and Multimodal Support

The OpenAI integration supports vision inputs by converting outlines' `Image` objects into OpenAI's multimodal message format [outlines/models/openai.py:102-136]().

Images are encoded as base64 data URLs in the format [outlines/models/openai.py:134]():
```
data:{image_format};base64,{image_str}
```

**Sources:** [outlines/models/openai.py:93-136]()

---

## JSON Schema Support

The OpenAI integration supports structured outputs through JSON schemas with specific requirements:

### Schema Conversion

OpenAI requires `additionalProperties: false` on all objects in the schema. The adapter automatically adds this using `set_additional_properties_false_json_schema()` [outlines/models/openai.py:187]():

```mermaid
graph LR
    subgraph "Input Schema"
        UserSchema["User-provided JsonSchema"]
    end
    
    subgraph "Processing"
        Convert["JsonSchema.convert_to()"]
        AddlProps["set_additional_properties_false_json_schema()"]
    end
    
    subgraph "OpenAI Format"
        ResponseFormat["response_format"]
        JsonSchemaType["type: 'json_schema'"]
        JsonSchemaObj["json_schema: {...}"]
        Name["name: 'default'"]
        Strict["strict: True"]
        Schema["schema: {...}"]
    end
    
    UserSchema --> Convert
    Convert --> AddlProps
    AddlProps --> ResponseFormat
    
    ResponseFormat --> JsonSchemaType
    ResponseFormat --> JsonSchemaObj
    JsonSchemaObj --> Name
    JsonSchemaObj --> Strict
    JsonSchemaObj --> Schema
```

**Diagram: JSON Schema Formatting Pipeline**

### JSON Mode vs Structured Outputs

| Mode | Trigger | OpenAI Format | Validation |
|------|---------|---------------|------------|
| JSON Mode | `is_native_dict(output_type)` | `{"response_format": {"type": "json_object"}}` | None - free-form JSON [outlines/models/openai.py:206]() |
| Structured Outputs | `JsonSchema.is_json_schema(output_type)` | `{"response_format": {"type": "json_schema", ...}}` | Strict schema validation [outlines/models/openai.py:190-198]() |

**Sources:** [outlines/models/openai.py:138-210](), [outlines/models/utils.py:18]()

---

## Error Handling

The OpenAI integration implements comprehensive error handling for API limitations and failures:

### Common Error Scenarios

| Error Condition | Exception Type | Error Message |
|----------------|----------------|---------------|
| Regex output type | `TypeError` | "Neither regex-based structured outputs...available with OpenAI" [outlines/models/openai.py:155]() |
| CFG output type | `TypeError` | "CFG-based structured outputs are not available with OpenAI" [outlines/models/openai.py:161]() |
| Invalid schema | `TypeError` | "OpenAI does not support your schema: {details}" [outlines/models/openai.py:280]() |
| Model refusal | `ValueError` | "OpenAI refused to answer the request: {refusal}" [outlines/models/openai.py:288]() |
| Wrong input type | `TypeError` | "The input type ... is not available with OpenAI" [outlines/models/openai.py:57]() |
| Unsupported output type | `TypeError` | "The type ... is not available with OpenAI" [outlines/models/openai.py:177]() |

**Sources:** [outlines/models/openai.py:157-182](), [outlines/models/openai.py:277-291](), [outlines/models/openai.py:348-355]()

---

## Azure OpenAI Support

Both `OpenAI` and `AsyncOpenAI` wrappers support Azure OpenAI clients transparently. The wrappers accept Azure clients in their constructors and the `from_openai()` factory function automatically detects the client type [outlines/models/openai.py:512-548]().

**Sources:** [outlines/models/openai.py:220-224](), [outlines/models/openai.py:370-374](), [outlines/models/openai.py:512-548]()

---

## Usage Examples

### Basic Text Generation

```python
from openai import OpenAI as OpenAIClient
from outlines import from_openai

client = OpenAIClient(api_key="...")
model = from_openai(client, "gpt-4o-mini")

# Simple generation
result = model.generate("What is the capital of France?")
```

**Sources:** [tests/models/test_openai.py:68-82](), [tests/models/test_openai.py:111-113]()

### Structured Output with Pydantic

```python
from pydantic import BaseModel

class Response(BaseModel):
    city: str
    country: str

result = model.generate(
    "What is the capital of France?",
    output_type=Response
)
# Returns JSON string: '{"city": "Paris", "country": "France"}'
```

**Sources:** [tests/models/test_openai.py:153-159]()

### Vision/Multimodal Input

```python
from PIL import Image as PILImage
from outlines.inputs import Image

pil_img = PILImage.open("logo.png")
result = model.generate([
    "What does this logo represent?",
    Image(pil_img)
])
```

**Sources:** [tests/models/test_openai.py:135-137]()

---

## Limitations and Constraints

The OpenAI integration has several important limitations:

| Feature | Support | Notes |
|---------|---------|-------|
| JSON Schema | ✅ Full support | Requires `additionalProperties: false` |
| JSON Mode | ✅ Full support | Free-form JSON without schema |
| Regex | ❌ Not supported | Raises `TypeError` [outlines/models/openai.py:155]() |
| CFG/Grammar | ❌ Not supported | Raises `TypeError` [outlines/models/openai.py:161]() |
| Vision/Images | ✅ Full support | Via multimodal messages |
| Streaming | ✅ Full support | Token-by-token generation |
| Batch inference | ❌ Not supported | OpenAI library limitation [outlines/models/openai.py:301]() |

**Sources:** [outlines/models/openai.py:154-180](), [outlines/models/openai.py:298-306]()

---

# Page: Gemini Integration

# Gemini Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/gemini.py](outlines/models/gemini.py)
- [tests/models/test_gemini.py](tests/models/test_gemini.py)
- [tests/models/test_gemini_type_adapter.py](tests/models/test_gemini_type_adapter.py)

</details>



This page documents the Google Gemini integration in Outlines, which provides access to Google's Gemini models (e.g., `gemini-1.5-flash`, `gemini-1.5-pro`) through their native API. The integration is implemented as an API-based model that supports structured JSON generation, multiple choice selection, vision inputs, and streaming.

For information about other API-based model integrations, see [API-Based Models](#2.1). For local model integrations with full constraint control, see [Local Model Backends](#2.2).

## Architecture Overview

The Gemini integration follows Outlines' standard model integration pattern, consisting of a thin wrapper around the `google.genai.Client` and a type adapter that translates between Outlines' high-level abstractions and Gemini's API format.

### System-to-Code Mapping

The following diagram bridges the conceptual generation flow with the specific classes and methods implemented in the codebase.

Title: Gemini Integration Data Flow
```mermaid
graph TB
    subgraph "User Space"
        UserPrompt["User Input<br/>(str/list/Chat)"]
        OutputType["Output Type<br/>(Pydantic/Enum/Choice)"]
    end
    
    subgraph "outlines.models.gemini"
        Generator["Generator"]
        GeminiClass["Gemini"]
        GeminiTypeAdapter["GeminiTypeAdapter"]
    end
    
    subgraph "google.genai SDK"
        Client["Client"]
    end
    
    subgraph "Google API Space"
        GeminiAPI["Gemini API<br/>(Server-Side Constraints)"]
    end
    
    UserPrompt --> Generator
    OutputType --> Generator
    Generator --> GeminiClass
    GeminiClass --> GeminiTypeAdapter
    GeminiTypeAdapter -->|"format_input()"| Contents["contents dict"]
    GeminiTypeAdapter -->|"format_output_type()"| Config["generation_config dict"]
    Contents --> GeminiClass
    Config --> GeminiClass
    GeminiClass --> Client
    Client -->|"models.generate_content()"| GeminiAPI
    GeminiAPI -->|"Structured Response"| Client
    Client --> GeminiClass
    GeminiClass --> Generator
    Generator --> UserPrompt
```

**Key Data Flow:**
1. User provides prompt and output type to `Generator`.
2. `Gemini` model delegates formatting to `GeminiTypeAdapter` [outlines/models/gemini.py:31-38]().
3. `format_input()` converts prompt to `contents` argument [outlines/models/gemini.py:41-84]().
4. `format_output_type()` converts output type to `generation_config` [outlines/models/gemini.py:144-204]().
5. `google.genai.Client.models.generate_content()` called with formatted arguments [outlines/models/gemini.py:297-301]().
6. Gemini API enforces constraints server-side.
7. Response text returned through the wrapper chain.

**Sources:** [outlines/models/gemini.py:31-301]()

## Core Components

### Gemini Class

The `Gemini` class [outlines/models/gemini.py:246-353]() is the main model wrapper that inherits from `Model` base class. It maintains a reference to the Google client and model name, and provides three generation methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `generate()` | Synchronous generation | `str` [outlines/models/gemini.py:269-303]() |
| `generate_stream()` | Streaming generation | `Iterator[str]` [outlines/models/gemini.py:315-351]() |
| `generate_batch()` | Batch generation | Not supported (raises `NotImplementedError`) [outlines/models/gemini.py:305-313]() |

The class constructor [outlines/models/gemini.py:255-267]() takes:
- `client`: A `google.genai.Client` instance.
- `model_name`: Optional model identifier (e.g., `"gemini-1.5-flash-latest"`).

### GeminiTypeAdapter Class

The `GeminiTypeAdapter` [outlines/models/gemini.py:31-244]() handles all input/output transformations using the single-dispatch pattern. It implements two primary methods:

**`format_input(model_input)`** [outlines/models/gemini.py:40-127](): Dispatches on input type to create the `contents` dict:
- `str` → simple text message [outlines/models/gemini.py:61-63]().
- `list` → vision message with text and images [outlines/models/gemini.py:65-71]().
- `Chat` → multi-turn conversation [outlines/models/gemini.py:73-84]().

**`format_output_type(output_type)`** [outlines/models/gemini.py:144-243](): Converts output type to `generation_config` dict:
- JSON schema types → `response_mime_type: "application/json"` [outlines/models/gemini.py:211-215]().
- Enum/Choice types → `response_mime_type: "text/x.enum"` [outlines/models/gemini.py:205-209]().
- `None` → empty config (free-form text) [outlines/models/gemini.py:172-173]().
- Regex/CFG → raises `TypeError` (unsupported) [outlines/models/gemini.py:160-170]().

### Factory Function

The `from_gemini()` function [outlines/models/gemini.py:354-371]() provides a convenient factory for creating `Gemini` instances:

```python
def from_gemini(client: "Client", model_name: Optional[str] = None) -> Gemini
```

**Sources:** [outlines/models/gemini.py:246-371]()

## Input Formatting

The `GeminiTypeAdapter` uses `@singledispatchmethod` to handle three input types, each mapped to Gemini's `contents` format.

Title: Input Dispatch Logic
```mermaid
graph LR
    subgraph "Input Types"
        StrInput["str"]
        ListInput["list"]
        ChatInput["Chat"]
    end
    
    subgraph "GeminiTypeAdapter Methods"
        format_str["format_str_model_input()"]
        format_list["format_list_model_input()"]
        format_chat["format_chat_model_input()"]
        create_message["_create_message()"]
        create_text["_create_text_part()"]
        create_img["_create_img_part()"]
    end
    
    StrInput --> format_str
    ListInput --> format_list
    ChatInput --> format_chat
    
    format_str --> create_text
    format_list --> create_message
    format_chat --> create_message
    
    create_message --> create_text
    create_message --> create_img
```

### String Input

Simple text prompts [outlines/models/gemini.py:61-63]() are wrapped in a text part:

```python
# Input: "What is 2+2?"
# Output:
{
    "contents": [
        {"text": "What is 2+2?"}
    ]
}
```

### List Input (Vision)

Lists containing text and `Image` objects [outlines/models/gemini.py:65-71]() are formatted as user messages with multiple parts:

```python
# Input: ["Describe this image", Image(pil_image)]
# Output:
{
    "contents": [
        {
            "role": "user",
            "parts": [
                {"text": "Describe this image"},
                {
                    "inline_data": {
                        "mime_type": "image/png",
                        "data": "<base64-encoded-image>"
                    }
                }
            ]
        }
    ]
}
```

The `_create_img_part()` method [outlines/models/gemini.py:135-142]() extracts image format and base64 data from `Image` objects.

### Chat Input

`Chat` objects [outlines/models/gemini.py:73-84]() are converted to multi-turn conversations. Note that Gemini uses `"model"` instead of `"assistant"` for the role [outlines/models/gemini.py:89-91]():

```python
# Input: Chat(messages=[
#     {"role": "assistant", "content": "Hello!"},
#     {"role": "user", "content": "Hi there"}
# ])
# Output:
{
    "contents": [
        {"role": "model", "parts": [{"text": "Hello!"}]},
        {"role": "user", "parts": [{"text": "Hi there"}]}
    ]
}
```

**Sources:** [outlines/models/gemini.py:40-142](), [tests/models/test_gemini_type_adapter.py:56-123]()

## Output Type Support

Gemini supports two primary output constraint modes: JSON schema and enum selection. The `format_output_type()` method [outlines/models/gemini.py:144-243]() routes output types to the appropriate handler.

### JSON Schema Types

Gemini supports structured JSON generation through its native JSON schema support. The adapter converts various Python types to dataclass/TypedDict/Pydantic format [outlines/models/gemini.py:176-182]():

**Supported JSON Schema Sources:**
- Pydantic `BaseModel` classes [outlines/models/gemini.py:180]()
- Python `dataclass` definitions [outlines/models/gemini.py:180]()
- `TypedDict` classes [outlines/models/gemini.py:180]()
- `JsonSchema` wrapper objects [outlines/models/gemini.py:176]()
- `SchemaBuilder` objects (from genson) [outlines/models/gemini.py:20]()

The `JsonSchema.convert_to()` method [outlines/models/gemini.py:178-181]() transforms these types to formats compatible with Gemini's serialization. The resulting config [outlines/models/gemini.py:211-215]() is:

```python
{
    "response_mime_type": "application/json",
    "response_schema": ConvertedType
}
```

### List of JSON Types

Gemini supports generating lists of structured objects [outlines/models/gemini.py:217-243](). The adapter validates that list items are JSON schema types and converts them:

```python
# Input: list[UserModel]
# Output:
{
    "response_mime_type": "application/json",
    "response_schema": list[ConvertedUserModel]
}
```

Only homogeneous lists are supported - attempting to use heterogeneous types raises a `TypeError` [outlines/models/gemini.py:239-243]().

### Enum and Choice Types

Multiple choice constraints use Gemini's enum support [outlines/models/gemini.py:205-209]():

- **Enum Types** [outlines/models/gemini.py:189-190](): Python `Enum` classes are passed directly.
- **Literal Types** [outlines/models/gemini.py:191-193](): Converted to enum using `get_enum_from_literal()`.
- **Choice Types** [outlines/models/gemini.py:194-196](): Converted to enum using `get_enum_from_choice()`.

All result in `response_mime_type: "text/x.enum"` [outlines/models/gemini.py:207]().

**Sources:** [outlines/models/gemini.py:144-243](), [tests/models/test_gemini_type_adapter.py:125-276]()

## Vision Support

Gemini supports multimodal inputs through the `Image` class from `outlines.inputs`. The vision flow integrates with the list input format:

```mermaid
sequenceDiagram
    participant User
    participant Gemini
    participant GeminiTypeAdapter
    participant Image
    participant Client
    
    User->>Image: Image(pil_image)
    Image->>Image: Convert to base64
    Note over Image: image_str, image_format
    
    User->>Gemini: generate([prompt, Image])
    Gemini->>GeminiTypeAdapter: format_input([prompt, Image])
    GeminiTypeAdapter->>GeminiTypeAdapter: _create_message("user", list)
    GeminiTypeAdapter->>GeminiTypeAdapter: _create_text_part(prompt)
    GeminiTypeAdapter->>GeminiTypeAdapter: _create_img_part(Image)
    GeminiTypeAdapter-->>Gemini: contents dict
    
    Gemini->>Client: generate_content(contents=...)
    Client-->>Gemini: response
    Gemini-->>User: response.text
```

### Validation

The `_create_message()` method [outlines/models/gemini.py:86-125]() validates that all non-text elements in a list are `Image` instances [outlines/models/gemini.py:103-104]():

```python
if not all(isinstance(image, Image) for image in images):
    raise ValueError("All assets provided must be of type Image")
```

**Sources:** [outlines/models/gemini.py:86-142](), [tests/models/test_gemini.py:96-131]()

## Generation Methods

### Synchronous Generation

The `generate()` method [outlines/models/gemini.py:269-303]() is the primary interface:

1. Format input via `type_adapter.format_input(model_input)` [outlines/models/gemini.py:294]().
2. Format output type via `type_adapter.format_output_type(output_type)` [outlines/models/gemini.py:295]().
3. Call `client.models.generate_content()` [outlines/models/gemini.py:297-301]().
4. Extract and return `completion.text` [outlines/models/gemini.py:303]().

### Streaming Generation

The `generate_stream()` method [outlines/models/gemini.py:315-351]() iterates over chunks:

```python
for chunk in stream:
    if hasattr(chunk, "text") and chunk.text:
        yield chunk.text
```

**Sources:** [outlines/models/gemini.py:269-351](), [tests/models/test_gemini.py:81-256]()

## Limitations and Constraints

### Unsupported Output Types

- **Regex Constraints** [outlines/models/gemini.py:160-165](): Not supported. This includes both explicit `Regex` types and the `pattern` field in JSON schemas.
- **CFG Constraints** [outlines/models/gemini.py:166-170](): Context-free grammars are not supported.

### JSON Schema Format Restrictions

The Gemini SDK's serialization requires specific formats [tests/models/test_gemini.py:149-173]():
- JSON schema **strings** are not supported [tests/models/test_gemini.py:149-153]().
- JSON schema **dictionaries** are not supported [tests/models/test_gemini.py:160-164]().
- Only dataclass, TypedDict, and Pydantic types work reliably.

### No Batch Processing

The `generate_batch()` method is not implemented [outlines/models/gemini.py:305-313]().

**Sources:** [outlines/models/gemini.py:160-170](), [outlines/models/gemini.py:305-313](), [tests/models/test_gemini.py:149-230]()

---

# Page: Anthropic Integration

# Anthropic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/anthropic.py](outlines/models/anthropic.py)
- [tests/models/test_anthopic_type_adapter.py](tests/models/test_anthopic_type_adapter.py)
- [tests/models/test_anthropic.py](tests/models/test_anthropic.py)

</details>



This document covers the integration between Outlines and Anthropic's Claude models. The Anthropic integration provides streaming text generation and vision capabilities, but **does not support structured outputs** (JSON schema, regex, or grammar-based generation). For structured generation with Anthropic models, consider using a local model or other API-based integrations like OpenAI, Gemini, or Dottxt. For information about other API-based integrations that support structured outputs, see [OpenAI Integration](#2.1.1), [Gemini Integration](#2.1.2), and [Dottxt Integration](#2.1.5).

## Overview

The Anthropic integration is implemented as a thin wrapper around the `anthropic.Anthropic` client, converting Outlines' high-level input types (text prompts, images, chat messages) into the format expected by Anthropic's Messages API. Unlike other API-based integrations, Anthropic does not provide server-side structured output enforcement, so this integration is limited to unstructured text generation with optional streaming and vision support.

**Sources:** [outlines/models/anthropic.py:1-277]()

## Architecture

### Data Flow and System Components

```mermaid
graph TB
    subgraph "User Code"
        UserPrompt["model.generate(prompt, output_type=None)"]
        UserStream["model.stream(prompt)"]
    end
    
    subgraph "outlines/models/anthropic.py"
        Anthropic["Anthropic<br/>(Model subclass)"]
        AnthropicTypeAdapter["AnthropicTypeAdapter<br/>(ModelTypeAdapter subclass)"]
        
        subgraph "AnthropicTypeAdapter Methods"
            FormatInput["format_input()<br/>singledispatchmethod"]
            FormatStrInput["format_str_model_input()"]
            FormatListInput["format_list_model_input()"]
            FormatChatInput["format_chat_model_input()"]
            FormatOutput["format_output_type()<br/>raises NotImplementedError"]
            CreateMessage["_create_message()"]
        end
        
        subgraph "Anthropic Methods"
            Generate["generate()"]
            GenerateStream["generate_stream()"]
            GenerateBatch["generate_batch()<br/>raises NotImplementedError"]
        end
    end
    
    subgraph "Anthropic SDK"
        AnthropicClient["anthropic.Anthropic client"]
        MessagesCreate["client.messages.create()"]
    end
    
    UserPrompt --> Generate
    UserStream --> GenerateStream
    
    Anthropic --> AnthropicTypeAdapter
    
    Generate --> FormatInput
    Generate --> FormatOutput
    GenerateStream --> FormatInput
    
    FormatInput --> FormatStrInput
    FormatInput --> FormatListInput
    FormatInput --> FormatChatInput
    
    FormatStrInput --> CreateMessage
    FormatListInput --> CreateMessage
    FormatChatInput --> CreateMessage
    
    Generate --> MessagesCreate
    GenerateStream --> MessagesCreate
    
    MessagesCreate --> AnthropicClient
```

The integration consists of two main classes:

| Class | File Location | Purpose |
|-------|--------------|---------|
| `Anthropic` | [outlines/models/anthropic.py:128-255]() | Wrapper around `anthropic.Anthropic` client, implements `Model` interface |
| `AnthropicTypeAdapter` | [outlines/models/anthropic.py:15-126]() | Converts Outlines input/output types to Anthropic API format |

**Sources:** [outlines/models/anthropic.py:15-277]()

## Class Responsibilities

### Anthropic Class

The `Anthropic` class inherits from the `Model` base class and provides three generation methods:

```mermaid
graph LR
    subgraph "Anthropic Methods"
        Init["__init__(client, model_name)"]
        Generate["generate(model_input, output_type, **kwargs)<br/>Returns: str"]
        Stream["generate_stream(model_input, output_type, **kwargs)<br/>Returns: Iterator[str]"]
        Batch["generate_batch()<br/>Raises: NotImplementedError"]
    end
    
    Init --> ClientStorage["Stores anthropic.Anthropic client<br/>Stores optional model_name<br/>Creates AnthropicTypeAdapter instance"]
    
    Generate --> ValidateOutput["Validates output_type is None<br/>Raises NotImplementedError if not None"]
    Generate --> FormatMessages["Formats input via type_adapter"]
    Generate --> CallAPI["Calls client.messages.create()"]
    Generate --> ExtractText["Extracts completion.content[0].text"]
    
    Stream --> ValidateOutput2["Validates output_type is None"]
    Stream --> FormatMessages2["Formats input via type_adapter"]
    Stream --> CallStreamAPI["Calls client.messages.create(stream=True)"]
    Stream --> YieldChunks["Yields text deltas from chunks"]
```

**Sources:** [outlines/models/anthropic.py:128-255]()

### AnthropicTypeAdapter Class

The `AnthropicTypeAdapter` uses the `singledispatchmethod` pattern to handle different input types:

```mermaid
graph TB
    subgraph "Input Dispatching"
        FormatInput["@singledispatchmethod<br/>format_input(model_input)"]
        
        RegisterStr["@format_input.register(str)<br/>format_str_model_input()"]
        RegisterList["@format_input.register(list)<br/>format_list_model_input()"]
        RegisterChat["@format_input.register(Chat)<br/>format_chat_model_input()"]
        DefaultError["Default: raises TypeError<br/>'input type not available'"]
    end
    
    FormatInput --> RegisterStr
    FormatInput --> RegisterList
    FormatInput --> RegisterChat
    FormatInput --> DefaultError
    
    RegisterStr --> CreateMsg1["_create_message('user', str)"]
    RegisterList --> CreateMsg2["_create_message('user', list)"]
    RegisterChat --> CreateMsg3["_create_message(role, content)<br/>for each message"]
    
    CreateMsg1 --> MessagesDict["Returns: {'messages': [message]}"]
    CreateMsg2 --> MessagesDict
    CreateMsg3 --> MessagesDict
```

**Sources:** [outlines/models/anthropic.py:15-126]()

## Input Format Handling

### Text Input

Simple string prompts are wrapped in a user message:

**Input:** `"What is the capital of France?"`

**Output:** 
```python
{
    "messages": [
        {"role": "user", "content": "What is the capital of France?"}
    ]
}
```

**Implementation:** [outlines/models/anthropic.py:47-51]()

### List Input (Text + Images)

Lists are interpreted as `[prompt, image1, image2, ...]` for vision tasks. Images must be `Image` instances:

**Input:** `["Describe this image", Image(pil_image)]`

**Output:**
```python
{
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": "<base64_encoded_image>"
                    }
                },
                {"type": "text", "text": "Describe this image"}
            ]
        }
    ]
}
```

**Implementation:** [outlines/models/anthropic.py:53-59](), [outlines/models/anthropic.py:74-108]()

**Sources:** [outlines/models/anthropic.py:53-115]()

### Chat Input

The `Chat` input type supports multi-turn conversations with optional images in any message:

```mermaid
graph TB
    ChatInput["Chat(messages=[...])"]
    
    ChatInput --> IterateMessages["Iterate over messages"]
    
    IterateMessages --> CheckRole["Check message['role']"]
    IterateMessages --> CheckContent["Check message['content'] type"]
    
    CheckContent --> IsString["content is str"]
    CheckContent --> IsList["content is list<br/>[prompt, Image, Image, ...]"]
    
    IsString --> SimpleMessage["{'role': role, 'content': str}"]
    IsList --> ValidateImages["Validate all items after first are Image"]
    ValidateImages --> ImageMessage["{'role': role, 'content': [<br/>  {'type': 'image', 'source': {...}},<br/>  {'type': 'text', 'text': prompt}<br/>]}"]
    
    SimpleMessage --> MessagesList
    ImageMessage --> MessagesList
    
    MessagesList["Returns: {'messages': [msg1, msg2, ...]}"]
```

**Example:**
```python
from outlines.inputs import Chat, Image

chat = Chat(messages=[
    {"role": "assistant", "content": "How can I help you?"},
    {"role": "user", "content": ["What is this?", Image(image)]}
])
```

**Implementation:** [outlines/models/anthropic.py:61-72](), [outlines/models/anthropic.py:74-115]()

**Sources:** [outlines/models/anthropic.py:61-115](), [tests/models/test_anthropic.py:116-124]()

## Output Type Handling

The Anthropic integration **does not support structured outputs**. Any attempt to specify an `output_type` will raise a `NotImplementedError`:

```mermaid
graph TB
    UserCall["model.generate(prompt, output_type)"]
    
    UserCall --> CheckType["format_output_type(output_type)"]
    
    CheckType --> IsNone{"output_type is None?"}
    
    IsNone -->|Yes| ReturnEmpty["Return {}"]
    IsNone -->|No| RaiseError["raise NotImplementedError:<br/>'output type not available with Anthropic'"]
    
    ReturnEmpty --> Continue["Continue generation"]
    RaiseError --> StopExecution["Stop execution"]
```

**Implementation:** [outlines/models/anthropic.py:117-125]()

This limitation is enforced in both `generate()` and `generate_stream()` methods:

- [outlines/models/anthropic.py:178-181]() - Check in `generate()`
- [outlines/models/anthropic.py:232-235]() - Check in `generate_stream()`

**Sources:** [outlines/models/anthropic.py:117-125](), [outlines/models/anthropic.py:178-181](), [tests/models/test_anthropic.py:76-84]()

## Generation Methods

### Standard Generation

The `generate()` method performs synchronous text generation:

**Flow:**
1. Format input via `type_adapter.format_input()`
2. Validate `output_type` is `None`
3. Call `client.messages.create()` with formatted messages
4. Extract text from `completion.content[0].text`

**Key Parameters:**
- `model_input`: `str`, `list`, or `Chat`
- `output_type`: Must be `None`
- `**inference_kwargs`: Passed directly to Anthropic API (e.g., `max_tokens`, `temperature`)

**Required Parameter:** The Anthropic API requires `max_tokens` to be specified in `inference_kwargs`.

**Implementation:** [outlines/models/anthropic.py:151-193]()

**Sources:** [outlines/models/anthropic.py:151-193](), [tests/models/test_anthropic.py:86-89]()

### Streaming Generation

The `generate_stream()` method returns an iterator that yields text chunks as they arrive:

```mermaid
graph LR
    StreamCall["model.stream(prompt, max_tokens=1024)"]
    
    StreamCall --> FormatInput["Format input"]
    StreamCall --> ValidateType["Validate output_type is None"]
    
    ValidateType --> CreateStream["client.messages.create(<br/>  stream=True,<br/>  **messages,<br/>  **inference_kwargs<br/>)"]
    
    CreateStream --> IterateChunks["for chunk in stream:"]
    
    IterateChunks --> CheckChunkType{"chunk.type ==<br/>'content_block_delta'<br/>and<br/>chunk.delta.type ==<br/>'text_delta'?"}
    
    CheckChunkType -->|Yes| YieldText["yield chunk.delta.text"]
    CheckChunkType -->|No| SkipChunk["Skip chunk"]
    
    YieldText --> IterateChunks
    SkipChunk --> IterateChunks
```

**Implementation:** [outlines/models/anthropic.py:205-254]()

**Chunk filtering logic:** [outlines/models/anthropic.py:249-254]() - Only yields chunks where `chunk.type == "content_block_delta"` and `chunk.delta.type == "text_delta"`

**Sources:** [outlines/models/anthropic.py:205-254](), [tests/models/test_anthropic.py:127-131]()

### Batch Generation

Batch generation is **not supported** by the Anthropic integration:

**Implementation:** [outlines/models/anthropic.py:195-203]() - Raises `NotImplementedError`

**Sources:** [outlines/models/anthropic.py:195-203](), [tests/models/test_anthropic.py:134-139]()

## Vision Support

The Anthropic integration supports vision inputs through the `Image` class from `outlines.inputs`:

```mermaid
graph TB
    subgraph "Vision Input Processing"
        ImageInstance["Image(pil_image)"]
        
        ImageInstance --> ExtractFormat["image.image_format<br/>(e.g., 'image/png')"]
        ImageInstance --> ExtractBase64["image.image_str<br/>(base64 encoded string)"]
        
        ExtractFormat --> BuildSource
        ExtractBase64 --> BuildSource
        
        BuildSource["Build image source dict:<br/>{<br/>  'type': 'image',<br/>  'source': {<br/>    'type': 'base64',<br/>    'media_type': format,<br/>    'data': base64_str<br/>  }<br/>}"]
        
        BuildSource --> InsertContent["Insert into message content list<br/>before text prompt"]
    end
    
    subgraph "Content Structure"
        ContentList["message['content'] = [<br/>  image_dict1,<br/>  image_dict2,<br/>  ...,<br/>  {'type': 'text', 'text': prompt}<br/>]"]
    end
    
    InsertContent --> ContentList
```

**Image Validation:** [outlines/models/anthropic.py:87-88]() - Validates all assets after the first element are `Image` instances

**Image Formatting:** [outlines/models/anthropic.py:90-100]() - Converts `Image` to Anthropic API format

**Sources:** [outlines/models/anthropic.py:74-115](), [tests/models/test_anthropic.py:103-112]()

## Factory Function

The `from_anthropic()` factory function provides a convenient way to create an `Anthropic` model instance:

```python
def from_anthropic(
    client: "AnthropicClient", 
    model_name: Optional[str] = None
) -> Anthropic:
    """Create an Outlines Anthropic model instance."""
    return Anthropic(client, model_name)
```

**Usage:**
```python
from anthropic import Anthropic as AnthropicClient
import outlines

client = AnthropicClient()
model = outlines.from_anthropic(client, "claude-3-haiku-20240307")
```

**Implementation:** [outlines/models/anthropic.py:257-276]()

**Sources:** [outlines/models/anthropic.py:257-276](), [tests/models/test_anthropic.py:41-54]()

## Limitations and Comparison

### Supported Features

| Feature | Anthropic | OpenAI | Gemini | Mistral | Dottxt |
|---------|-----------|--------|--------|---------|--------|
| Text Generation | ✓ | ✓ | ✓ | ✓ | ✓ |
| Streaming | ✓ | ✓ | ✓ | ✓ | ✗ |
| Vision (Images) | ✓ | ✓ | ✓ | ✓ | ✗ |
| Chat/Multi-turn | ✓ | ✓ | ✓ | ✓ | ✗ |
| JSON Schema | ✗ | ✓ | ✓ | ✓ | ✓ |
| Regex | ✗ | ✗ | ✗ | ✗ | ✗ |
| CFG | ✗ | ✗ | ✗ | ✗ | ✗ |
| Batch Generation | ✗ | ✓ | ✗ | ✗ | ✗ |

### Key Limitations

1. **No Structured Outputs:** Cannot enforce JSON schemas, regex patterns, or grammars. For structured generation, use local models (see [Local Model Backends](#2.2)) or other API providers.

2. **No Batch Generation:** Must process requests sequentially. [outlines/models/anthropic.py:195-203]()

3. **Requires `max_tokens`:** The Anthropic API mandates the `max_tokens` parameter in all generation calls. [tests/models/test_anthropic.py:92-100]()

4. **Text-Only Output:** While inputs can include images (vision), the model can only generate text responses.

**Sources:** [outlines/models/anthropic.py:117-125](), [outlines/models/anthropic.py:195-203](), [tests/models/test_anthropic.py:76-84]()

## Usage Examples

### Basic Text Generation

```python
from anthropic import Anthropic as AnthropicClient
import outlines

client = AnthropicClient()
model = outlines.from_anthropic(client, "claude-3-haiku-20240307")

# Simple generation
response = model.generate(
    "Explain quantum computing in one sentence.",
    max_tokens=100
)
```

**Test:** [tests/models/test_anthropic.py:86-89]()

### Vision Input

```python
from PIL import Image as PILImage
from outlines.inputs import Image

# Load image
pil_image = PILImage.open("diagram.png")

# Generate with vision
response = model.generate(
    ["Describe this diagram", Image(pil_image)],
    max_tokens=200
)
```

**Test:** [tests/models/test_anthropic.py:103-112]()

### Chat Conversation

```python
from outlines.inputs import Chat, Image

conversation = Chat(messages=[
    {"role": "assistant", "content": "How can I help you today?"},
    {"role": "user", "content": ["What is in this image?", Image(pil_image)]}
])

response = model.generate(conversation, max_tokens=150)
```

**Test:** [tests/models/test_anthropic.py:116-124]()

### Streaming Generation

```python
# Stream responses
for chunk in model.stream("Write a short story", max_tokens=500):
    print(chunk, end="", flush=True)
```

**Test:** [tests/models/test_anthropic.py:127-131]()

**Sources:** [tests/models/test_anthropic.py:1-140]()

## Error Handling

### Invalid Input Type

```mermaid
graph LR
    InvalidInput["model.generate(custom_object)"]
    
    InvalidInput --> FormatInput["format_input(custom_object)"]
    
    FormatInput --> DefaultHandler["@singledispatchmethod default handler"]
    
    DefaultHandler --> RaiseTypeError["raise TypeError:<br/>'input type not available'"]
```

**Implementation:** [outlines/models/anthropic.py:26-45]()

**Test:** [tests/models/test_anthropic.py:63-74]()

### Invalid Output Type

Any non-`None` output type raises `NotImplementedError`:

**Implementation:** [outlines/models/anthropic.py:117-125]()

**Test:** [tests/models/test_anthropic.py:76-84]()

### Invalid Image Asset

If a list input contains non-`Image` objects after the first element:

**Implementation:** [outlines/models/anthropic.py:87-88]()

**Test:** [tests/models/test_anthropic.py:72-74]()

**Sources:** [outlines/models/anthropic.py:26-125](), [tests/models/test_anthropic.py:57-84]()

## Integration with Generator

The `Anthropic` model can be used with the `Generator` interface, but only for text generation:

```python
from outlines import Generator
import outlines

model = outlines.from_anthropic(client, "claude-3-haiku-20240307")

# Generator for text generation only
generator = Generator(model)  # No output_type

# Generate
result = generator("Write a haiku", max_tokens=50)
```

**Note:** Attempting to create a `Generator` with an `output_type` will fail at generation time when the model raises `NotImplementedError`.

**Sources:** [outlines/models/anthropic.py:128-193]()

---

# Page: Mistral Integration

# Mistral Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/mistral.md](docs/features/models/mistral.md)
- [outlines/models/mistral.py](outlines/models/mistral.py)
- [tests/models/test_mistral.py](tests/models/test_mistral.py)
- [tests/models/test_mistral_type_adapter.py](tests/models/test_mistral_type_adapter.py)

</details>



This page documents the Mistral API integration within Outlines. The integration provides access to Mistral's language models through their official Python SDK, supporting both synchronous and asynchronous generation, vision inputs, and JSON schema-based structured generation. For other API-based model integrations, see [OpenAI Integration](#2.1.1), [Gemini Integration](#2.1.2), and [Anthropic Integration](#2.1.3). For local model inference with full constraint support, see [Local Model Backends](#2.2).

## Architecture Overview

The Mistral integration follows the standard black-box model pattern used by all API-based integrations in Outlines. It wraps the `mistralai.Mistral` client and uses the `MistralTypeAdapter` to convert Outlines input/output types into Mistral API parameters.

### Component Structure

```mermaid
graph TB
    subgraph "User Code"
        User["User"]
    end
    
    subgraph "Outlines Wrapper Layer"
        FromMistral["from_mistral()"]
        SyncModel["Mistral"]
        AsyncModel["AsyncMistral"]
        TypeAdapter["MistralTypeAdapter"]
    end
    
    subgraph "SDK Layer"
        MistralClient["mistralai.Mistral"]
        ChatAPI["client.chat"]
    end
    
    subgraph "API Methods"
        Complete["complete()"]
        CompleteAsync["complete_async()"]
        Stream["stream()"]
        StreamAsync["stream_async()"]
    end
    
    User --> FromMistral
    FromMistral --> SyncModel
    FromMistral --> AsyncModel
    
    SyncModel --> TypeAdapter
    AsyncModel --> TypeAdapter
    
    SyncModel --> MistralClient
    AsyncModel --> MistralClient
    
    MistralClient --> ChatAPI
    ChatAPI --> Complete
    ChatAPI --> CompleteAsync
    ChatAPI --> Stream
    ChatAPI --> StreamAsync
```

**Sources:** [outlines/models/mistral.py:1-588]()

### Type Adapter Pattern

```mermaid
graph LR
    subgraph "Input Types"
        StrInput["str"]
        ListInput["list[str, Image, ...]"]
        ChatInput["Chat"]
    end
    
    subgraph "MistralTypeAdapter"
        FormatInput["format_input()"]
        FormatOutput["format_output_type()"]
    end
    
    subgraph "Output Types"
        NoType["None"]
        DictType["dict"]
        PydanticType["Pydantic Model"]
        DataclassType["dataclass"]
        TypedDictType["TypedDict"]
        JsonSchemaType["JsonSchema"]
        RegexType["Regex (unsupported)"]
        CFGType["CFG (unsupported)"]
    end
    
    subgraph "Mistral API Format"
        Messages["messages: list[UserMessage|AssistantMessage|SystemMessage]"]
        ResponseFormat["response_format: dict"]
    end
    
    StrInput --> FormatInput
    ListInput --> FormatInput
    ChatInput --> FormatInput
    FormatInput --> Messages
    
    NoType --> FormatOutput
    DictType --> FormatOutput
    PydanticType --> FormatOutput
    DataclassType --> FormatOutput
    TypedDictType --> FormatOutput
    JsonSchemaType --> FormatOutput
    RegexType --> FormatOutput
    CFGType --> FormatOutput
    FormatOutput --> ResponseFormat
```

**Sources:** [outlines/models/mistral.py:35-271](), [tests/models/test_mistral_type_adapter.py:1-217]()

## Core Classes

### Mistral (Synchronous)

The `Mistral` class is the primary synchronous wrapper around the `mistralai.Mistral` client. It implements the `Model` base class and provides text generation capabilities.

| Method | Description | Returns |
|--------|-------------|---------|
| `generate()` | Generate a single response | `str` or `list[str]` |
| `generate_stream()` | Generate a streaming response | `Iterator[str]` |
| `generate_batch()` | Batch generation (unsupported) | Raises `NotImplementedError` |

**Key attributes:**
- `client`: The underlying `mistralai.Mistral` instance [outlines/models/mistral.py:282]()
- `model_name`: Optional model name to use for all calls [outlines/models/mistral.py:283]()
- `type_adapter`: `MistralTypeAdapter` instance for input/output conversion [outlines/models/mistral.py:284]()

**Sources:** [outlines/models/mistral.py:273-409]()

### AsyncMistral (Asynchronous)

The `AsyncMistral` class provides the same functionality as `Mistral` but with async/await support. It implements the `AsyncModel` base class.

| Method | Description | Returns |
|--------|-------------|---------|
| `generate()` | Generate a single response asynchronously | `str` or `list[str]` |
| `generate_stream()` | Generate a streaming response asynchronously | `AsyncIterator[str]` |
| `generate_batch()` | Batch generation (unsupported) | Raises `NotImplementedError` |

**Sources:** [outlines/models/mistral.py:411-550]()

### MistralTypeAdapter

The `MistralTypeAdapter` class handles all type conversions between Outlines types and Mistral API formats. It uses single-dispatch methods to handle different input types.

**Input Formatting Methods:**
- `format_input(str)` → `list[UserMessage]` [outlines/models/mistral.py:63-80]()
- `format_input(list)` → `list[UserMessage]` with multimodal content [outlines/models/mistral.py:82-100]()
- `format_input(Chat)` → `list[UserMessage|AssistantMessage|SystemMessage]` [outlines/models/mistral.py:102-135]()

**Output Formatting Method:**
- `format_output_type()` → `dict` containing `response_format` [outlines/models/mistral.py:189-240]()

**Sources:** [outlines/models/mistral.py:35-271]()

## Input Handling

### Text Input

Simple string prompts are converted to a single `UserMessage`:

```python
# User code
model("What is the capital of France?")

# Internal conversion
[UserMessage(content="What is the capital of France?")]
```

**Sources:** [outlines/models/mistral.py:63-80](), [tests/models/test_mistral_type_adapter.py:59-64]()

### Multimodal Input (Vision)

Lists containing text and `Image` objects are converted to multimodal message content:

```mermaid
graph LR
    ListInput["['Text prompt', Image(pil_image)]"]
    Content["UserMessage.content"]
    TextPart["{'type': 'text', 'text': '...'}"]
    ImagePart["{'type': 'image_url', 'image_url': {'url': 'data:...'}}"]
    
    ListInput --> Content
    Content --> TextPart
    Content --> ImagePart
```

**Implementation details:**
- First element must be a string [outlines/models/mistral.py:160-163]()
- Subsequent elements must be `Image` objects [outlines/models/mistral.py:169-180]()
- Images are converted to data URLs with base64 encoding [outlines/models/mistral.py:171-174]()

**Sources:** [outlines/models/mistral.py:137-187](), [tests/models/test_mistral_type_adapter.py:67-76]()

### Chat Input

The `Chat` input type is converted to a sequence of Mistral message objects:

| Outlines Role | Mistral Message Class |
|---------------|----------------------|
| `"system"` | `SystemMessage` |
| `"user"` | `UserMessage` |
| `"assistant"` | `AssistantMessage` |

Message content can be either plain text or multimodal (for user messages).

**Sources:** [outlines/models/mistral.py:102-135](), [tests/models/test_mistral_type_adapter.py:79-95]()

## Output Type Support

### Supported Output Types

The Mistral integration supports JSON schema-based structured generation through the following input types:

```mermaid
graph TB
    subgraph "Python Types"
        Pydantic["Pydantic BaseModel"]
        Dataclass["dataclass"]
        TypedDict["TypedDict"]
        GensonBuilder["SchemaBuilder"]
    end
    
    subgraph "Outlines Types"
        JsonSchemaStr["JsonSchema(str)"]
        DictType["dict"]
    end
    
    subgraph "Conversion Process"
        ExtractSchema["Extract JSON Schema"]
        SetAdditional["set_additional_properties_false_json_schema()"]
    end
    
    subgraph "Mistral API Format"
        ResponseFormat["response_format = {'type': 'json_schema', 'json_schema': {...}}"]
        JsonMode["response_format = {'type': 'json_object'}"]
    end
    
    Pydantic --> ExtractSchema
    Dataclass --> ExtractSchema
    TypedDict --> ExtractSchema
    GensonBuilder --> ExtractSchema
    JsonSchemaStr --> ExtractSchema
    
    ExtractSchema --> SetAdditional
    SetAdditional --> ResponseFormat
    
    DictType --> JsonMode
```

**Key transformations:**

1. **Pydantic Models**: `model.model_json_schema()` [outlines/models/mistral.py:207-209]()
2. **Dataclasses**: `TypeAdapter(output_type).json_schema()` [outlines/models/mistral.py:210-212]()
3. **TypedDict**: `TypeAdapter(output_type).json_schema()` [outlines/models/mistral.py:213-215]()
4. **SchemaBuilder**: `json.loads(output_type.to_json())` [outlines/models/mistral.py:216-218]()
5. **JsonSchema**: `json.loads(output_type.schema)` [outlines/models/mistral.py:219-221]()

All schemas are processed to set `additionalProperties: false` using `set_additional_properties_false_json_schema` [outlines/models/mistral.py:261]().

**Sources:** [outlines/models/mistral.py:189-270](), [tests/models/test_mistral_type_adapter.py:131-200]()

### JSON Mode

When the output type is `dict`, Mistral's JSON mode is used, which guarantees valid JSON output without enforcing a specific schema:

```python
# Returns: {"type": "json_object"}
adapter.format_output_type(dict)
```

**Sources:** [outlines/models/mistral.py:223-224](), [tests/models/test_mistral_type_adapter.py:136-138]()

### Unsupported Output Types

The following constraint types are not supported by the Mistral API:

| Type | Error Message |
|------|---------------|
| `Regex` | "Regex-based structured outputs are not available with Mistral." |
| `CFG` | "CFG-based structured outputs are not available with Mistral." |
| Other types | "The type {name} is not available with Mistral." |

**Sources:** [outlines/models/mistral.py:227-240](), [tests/models/test_mistral_type_adapter.py:202-216]()

## Generation Methods

### Synchronous Generation

The `generate()` method handles single-shot generation:

```mermaid
sequenceDiagram
    participant User
    participant Mistral
    participant TypeAdapter
    participant MistralClient
    participant API as "Mistral API"
    
    User->>Mistral: generate(model_input, output_type, **kwargs)
    Mistral->>TypeAdapter: format_input(model_input)
    TypeAdapter-->>Mistral: messages
    Mistral->>TypeAdapter: format_output_type(output_type)
    TypeAdapter-->>Mistral: response_format
    Mistral->>MistralClient: chat.complete(messages, response_format, **kwargs)
    MistralClient->>API: HTTP POST
    API-->>MistralClient: ChatCompletionResponse
    MistralClient-->>Mistral: result
    Mistral->>Mistral: Extract content from choices
    Mistral-->>User: str or list[str]
```

**Parameters:**
- `model_input`: `str`, `list`, or `Chat` object [outlines/models/mistral.py:297]()
- `output_type`: Optional type specification (Pydantic, JsonSchema, etc.) [outlines/models/mistral.py:298]()
- `**inference_kwargs`: Passed to `client.chat.complete()` (e.g., `max_tokens`, `temperature`, `n`) [outlines/models/mistral.py:299]()

**Return behavior:**
- Single response: Returns `str` (the content of the first choice) [outlines/models/mistral.py:341-343]()
- Multiple responses (when `n > 1`): Returns `list[str]` [outlines/models/mistral.py:345-346]()

**Error handling:**
- Schema errors: Raises `TypeError` with suggestion to use local models [outlines/models/mistral.py:333-337]()
- API errors: Raises `RuntimeError` [outlines/models/mistral.py:339]()

**Sources:** [outlines/models/mistral.py:297-346](), [tests/models/test_mistral.py:113-135]()

### Asynchronous Generation

The `generate()` method on `AsyncMistral` provides the same functionality with async/await:

```python
result = await async_model("prompt", OutputType)
```

Uses `client.chat.complete_async()` with `stream=False` parameter [outlines/models/mistral.py:465]().

**Sources:** [outlines/models/mistral.py:435-485](), [tests/models/test_mistral.py:247-272]()

### Streaming

Both synchronous and asynchronous models support streaming responses:

**Synchronous streaming:**
```python
for chunk in model.stream("prompt"):
    print(chunk, end="")
```

**Asynchronous streaming:**
```python
async for chunk in async_model.stream("prompt"):
    print(chunk, end="")
```

**Implementation details:**
- Synchronous: Uses `client.chat.stream()` [outlines/models/mistral.py:388]()
- Asynchronous: Uses `client.chat.stream_async()` [outlines/models/mistral.py:527]()
- Extracts content from `chunk.data.choices[0].delta.content` [outlines/models/mistral.py:402-408]()

**Sources:** [outlines/models/mistral.py:358-409](), [outlines/models/mistral.py:497-549](), [tests/models/test_mistral.py:196-201](), [tests/models/test_mistral.py:339-347]()

## Factory Function

The `from_mistral()` function creates `Mistral` or `AsyncMistral` instances:

```mermaid
graph LR
    Client["mistralai.Mistral client"]
    Factory["from_mistral(client, model_name, async_client)"]
    SyncModel["Mistral instance"]
    AsyncModel["AsyncMistral instance"]
    
    Client --> Factory
    Factory -->|async_client=False| SyncModel
    Factory -->|async_client=True| AsyncModel
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `client` | `mistralai.Mistral` | Yes | The Mistral SDK client instance |
| `model_name` | `str` | No | Default model name for all generations |
| `async_client` | `bool` | No | If `True`, returns `AsyncMistral`; otherwise `Mistral` |

**Validation:**
- Ensures `client` is an instance of `mistralai.Mistral` [outlines/models/mistral.py:578-582]()

**Sources:** [outlines/models/mistral.py:552-588](), [tests/models/test_mistral.py:79-93](), [tests/models/test_mistral.py:210-224]()

## Error Handling

### Schema Compatibility Errors

When Mistral rejects a JSON schema, the integration raises a helpful `TypeError`:

```python
try:
    result = model("prompt", ComplexType)
except TypeError as e:
    # Message: "Mistral does not support your schema: {error}. 
    #          Try a local model or dottxt instead."
```

**Detection logic:** Checks if "schema" or "json_schema" appears in error message (case-insensitive) [outlines/models/mistral.py:333-337](), [outlines/models/mistral.py:394-398](), [outlines/models/mistral.py:472-476](), [outlines/models/mistral.py:533-537]()

**Sources:** [outlines/models/mistral.py:326-339](), [tests/models/test_mistral.py:165-171]()

### API Errors

Generic API errors are wrapped in `RuntimeError`:

```python
raise RuntimeError(f"Mistral API error: {e}") from e
```

**Sources:** [outlines/models/mistral.py:339](), [outlines/models/mistral.py:400](), [outlines/models/mistral.py:478](), [outlines/models/mistral.py:539]()

### Input Validation Errors

The type adapter raises validation errors for invalid inputs:

| Error Condition | Exception Type | Message |
|----------------|----------------|---------|
| Invalid input type | `TypeError` | "The input type {type} is not available with Mistral." |
| Empty list input | `ValueError` | "Content list cannot be empty." |
| List not starting with string | `ValueError` | "The first item in the list should be a string." |
| Invalid list item type | `ValueError` | "Expected Image objects after the first string." |
| Invalid content type | `TypeError` | "Invalid content type: {type}." |
| Invalid chat role | `ValueError` | "Unsupported role: {role}" |

**Sources:** [outlines/models/mistral.py:58-61](), [outlines/models/mistral.py:158-187](), [tests/models/test_mistral_type_adapter.py:98-128]()

## Model Name Handling

The integration supports two patterns for specifying model names:

### Pattern 1: Model Name at Initialization

```python
model = outlines.from_mistral(client, "mistral-large-latest")
result = model("prompt")  # Uses mistral-large-latest
```

**Sources:** [outlines/models/mistral.py:282-294]()

### Pattern 2: Model Name at Call Time

```python
model = outlines.from_mistral(client)  # No model name
result = model("prompt", model="mistral-small-latest")  # Specify per call
```

**Logic:** If `model_name` is set on the instance and not in `inference_kwargs`, it's added automatically [outlines/models/mistral.py:323-324](), [outlines/models/mistral.py:384-385](), [outlines/models/mistral.py:461-462](), [outlines/models/mistral.py:523-524]()

**Sources:** [tests/models/test_mistral.py:120-125](), [tests/models/test_mistral.py:255-261]()

## Limitations

### Batch Generation

The Mistral SDK does not support batch inference. Calling `generate_batch()` raises:

```python
NotImplementedError("The `mistralai` library does not support batch inference.")
```

**Sources:** [outlines/models/mistral.py:348-356](), [outlines/models/mistral.py:487-495](), [tests/models/test_mistral.py:203-207]()

### Constraint Types

Only JSON schema-based constraints are supported. Attempts to use `Regex` or `CFG` types raise `TypeError` [outlines/models/mistral.py:227-235]().

**Sources:** [outlines/models/mistral.py:227-235](), [tests/models/test_mistral_type_adapter.py:202-214]()

### Schema Restrictions

Mistral has limitations on JSON schema complexity. For example, schemas with certain `pattern` fields in Pydantic models may be rejected [tests/models/test_mistral.py:165-171](). The integration automatically sets `additionalProperties: false` which is required by Mistral's strict mode [outlines/models/mistral.py:261]().

**Sources:** [outlines/models/mistral.py:261](), [tests/models/test_mistral.py:165-171]()

## Testing

### Test Structure

The test suite is split into two files:

1. **Type Adapter Tests** [tests/models/test_mistral_type_adapter.py:1-217]()
   - Tests input formatting for all supported types
   - Tests output type formatting
   - Tests error conditions
   - No API calls required

2. **Integration Tests** [tests/models/test_mistral.py:1-355]()
   - Tests actual API calls (marked with `@pytest.mark.api_call`)
   - Tests sync and async models
   - Tests vision and chat features
   - Tests structured generation

**Sources:** [tests/models/test_mistral_type_adapter.py:1-217](), [tests/models/test_mistral.py:1-355]()

---

# Page: Dottxt Integration

# Dottxt Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/dottxt.py](outlines/models/dottxt.py)
- [tests/models/test_dottxt.py](tests/models/test_dottxt.py)
- [tests/models/test_dottxt_type_adapter.py](tests/models/test_dottxt_type_adapter.py)
- [tests/models/test_openai_type_adapter.py](tests/models/test_openai_type_adapter.py)

</details>



## Purpose and Scope

This page documents the Dottxt service integration in Outlines, which provides structured JSON generation through an external API service. The integration is implemented in [outlines/models/dottxt.py]() and follows the standard Model Integration pattern using the `Model` and `AsyncModel` base classes.

For information about other API-based model integrations, see:
- OpenAI Integration [2.1.1]()
- Gemini Integration [2.1.2]()
- Anthropic Integration [2.1.3]()
- Mistral Integration [2.1.4]()

---

## Overview

The Dottxt integration provides access to Dottxt's API for constrained JSON generation. Unlike other API-based integrations, Dottxt **requires** an output type to be specified—it does not support unconstrained text generation. The integration is designed exclusively for structured output use cases.

### Key Characteristics

| Feature | Support | Notes |
|---------|---------|-------|
| Input Types | `str` only | No Chat, Images, or lists [outlines/models/dottxt.py:19-38]() |
| Output Types | JSON Schema only | No Regex or CFG support [outlines/models/dottxt.py:54-71]() |
| Streaming | ❌ No | `NotImplementedError` [outlines/models/dottxt.py:159-168]() |
| Batch Generation | ❌ No | `NotImplementedError` [outlines/models/dottxt.py:149-157]() |
| Vision Support | ❌ No | Text-only [outlines/models/dottxt.py:33-38]() |
| Async | ✅ Yes | Supported via `AsyncDottxt` [outlines/models/dottxt.py:171-246]() |

Sources: [outlines/models/dottxt.py:1-246]()

---

## Architecture Overview

The Dottxt integration consists of a type adapter (`DottxtTypeAdapter`) and two model wrappers (`Dottxt` and `AsyncDottxt`).

### Integration Architecture

```mermaid
graph TB
    subgraph "User Layer"
        User["User Code"]
        Generator["outlines.Generator"]
    end
    
    subgraph "Outlines Integration Layer"
        Dottxt["Dottxt / AsyncDottxt<br/>(Model / AsyncModel)"]
        DottxtTypeAdapter["DottxtTypeAdapter<br/>(ModelTypeAdapter)"]
    end
    
    subgraph "External Service"
        DottxtClient["dottxt.DotTxt / AsyncDotTxt<br/>(External Client)"]
        DottxtAPI["Dottxt API<br/>(Remote Service)"]
    end
    
    subgraph "Type System"
        JsonSchema["JsonSchema<br/>(outlines.types)"]
        PydanticModel["Pydantic BaseModel"]
        TypedDict["TypedDict"]
        Dataclass["dataclass"]
    end
    
    User -->|"from_dottxt(client)"| Dottxt
    Generator -->|"instantiated with"| Dottxt
    
    Dottxt -->|"uses"| DottxtTypeAdapter
    Dottxt -->|"wraps"| DottxtClient
    
    DottxtTypeAdapter -->|"format_input(str)"| DottxtTypeAdapter
    DottxtTypeAdapter -->|"format_output_type"| JsonSchema
    
    JsonSchema -->|"converts"| PydanticModel
    JsonSchema -->|"converts"| TypedDict
    JsonSchema -->|"converts"| Dataclass
    
    Dottxt -->|"client.generate()"| DottxtClient
    DottxtClient -->|"API Call"| DottxtAPI
    
    DottxtAPI -->|"JSON response"| DottxtClient
    DottxtClient -->|"dict result"| Dottxt
    Dottxt -->|"json.dumps(result)"| Generator
```

Sources: [outlines/models/dottxt.py:16-103](), [outlines/models/base.py]()

---

## Setup and Initialization

### Creating a Dottxt Client

The Dottxt integration requires an external `dottxt.DotTxt` or `dottxt.AsyncDotTxt` client instance.

```python
from dottxt import DotTxt as DottxtClient
import outlines

# Create Dottxt client
client = DottxtClient(api_key="your-api-key")

# Create Outlines model wrapper
model = outlines.from_dottxt(client, model="dottxt/dottxt-v1-alpha")
```

### Constructor Parameters

The `Dottxt` and `AsyncDottxt` classes [outlines/models/dottxt.py:87-103](), [outlines/models/dottxt.py:180-196]() accept:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `client` | `DottxtClient` / `AsyncDottxtClient` | Yes | External Dottxt client instance |
| `model` | `str` | No | Model identifier (e.g. `"dottxt/dottxt-v1-alpha"`) |

If `model` is not provided during initialization, it must be passed as a keyword argument to `generate()` calls [outlines/models/dottxt.py:136-140]().

Sources: [outlines/models/dottxt.py:87-103](), [outlines/models/dottxt.py:180-196](), [tests/models/test_dottxt.py:69-81]()

---

## Component Structure

### Class Hierarchy

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +generate()
    }
    class AsyncModel {
        <<abstract>>
        +generate()
    }
    class ModelTypeAdapter {
        <<abstract>>
        +format_input()
        +format_output_type()
    }
    
    class Dottxt {
        -client: DottxtClient
        -model: Optional[str]
        -type_adapter: DottxtTypeAdapter
        +generate(model_input, output_type, **kwargs) str
    }
    
    class AsyncDottxt {
        -client: AsyncDottxtClient
        -model: Optional[str]
        -type_adapter: DottxtTypeAdapter
        +generate(model_input, output_type, **kwargs) str
    }
    
    class DottxtTypeAdapter {
        +format_input(model_input: str) str
        +format_output_type(output_type: Any) str
    }
    
    Model <|-- Dottxt
    AsyncModel <|-- AsyncDottxt
    ModelTypeAdapter <|-- DottxtTypeAdapter
    Dottxt --> DottxtTypeAdapter : uses
    AsyncDottxt --> DottxtTypeAdapter : uses
```

Sources: [outlines/models/dottxt.py:16-171](), [outlines/models/base.py]()

---

## Input and Output Handling

### Input Validation

The `DottxtTypeAdapter.format_input()` method [outlines/models/dottxt.py:19-38]() strictly validates that the prompt is a string.

```mermaid
graph LR
    Input["model_input"]
    Check{{"isinstance(str)?"}}
    Return["return model_input"]
    Error["raise TypeError"]
    
    Input --> Check
    Check -->|Yes| Return
    Check -->|No| Error
```

### Output Type Support

Dottxt **requires** an output type and only supports JSON Schema-compatible types. The `format_output_type()` method [outlines/models/dottxt.py:40-77]() performs conversion via `JsonSchema.convert_to`.

| Type Category | Support | Conversion Target |
|---------------|---------|-------------------|
| `None` | ❌ No | Raises `TypeError` [outlines/models/dottxt.py:54-58]() |
| Pydantic `BaseModel` | ✅ Yes | JSON Schema string [outlines/models/dottxt.py:69-70]() |
| `dataclass` / `TypedDict` | ✅ Yes | JSON Schema string [outlines/models/dottxt.py:69-70]() |
| `Regex` / `CFG` | ❌ No | Raises `TypeError` [outlines/models/dottxt.py:59-68]() |

Sources: [outlines/models/dottxt.py:19-77](), [tests/models/test_dottxt_type_adapter.py:66-110]()

---

## Generation Flow

The `generate()` method coordinates type adaptation and client interaction.

```mermaid
sequenceDiagram
    participant User
    participant Dottxt
    participant Adapter as DottxtTypeAdapter
    participant Client as DottxtClient
    
    User->>Dottxt: generate(prompt, output_type)
    Dottxt->>Adapter: format_input(prompt)
    Adapter-->>Dottxt: prompt_str
    Dottxt->>Adapter: format_output_type(output_type)
    Adapter-->>Dottxt: json_schema_str
    
    Dottxt->>Client: client.generate(input=prompt_str, response_format=json_schema_str)
    Client-->>Dottxt: dict_result
    Dottxt-->>User: json.dumps(dict_result)
```

### Implementation Details

The `generate()` method [outlines/models/dottxt.py:105-147]() (and its async counterpart [outlines/models/dottxt.py:198-239]()) performs the following:

1. **Type Adaptation**: Invokes `type_adapter.format_input` and `format_output_type` [outlines/models/dottxt.py:130-131]().
2. **Model Selection**: Ensures a `model` identifier is present [outlines/models/dottxt.py:133-140]().
3. **API Execution**: Calls `self.client.generate` with `response_format` [outlines/models/dottxt.py:142-146]().
4. **Serialization**: Converts the resulting dictionary back to a JSON string via `json.dumps()` [outlines/models/dottxt.py:147]().

Sources: [outlines/models/dottxt.py:105-147](), [outlines/models/dottxt.py:198-239]()

---

## Limitations and Constraints

### Unsupported Features

| Feature | Implementation Status |
|---------|-----------------------|
| **Streaming** | Raises `NotImplementedError` [outlines/models/dottxt.py:159-168]() |
| **Batching** | Raises `NotImplementedError` [outlines/models/dottxt.py:149-157]() |
| **Regex/CFG** | Explicitly blocked in `format_output_type` [outlines/models/dottxt.py:59-68]() |
| **Multimodal** | Rejects non-string inputs in `format_input` [outlines/models/dottxt.py:33-38]() |

### Explicit Error Messages

The implementation provides clear error messages for unsupported features:
- **No output type**: `"You must provide an output type. Dottxt only supports constrained generation."` [outlines/models/dottxt.py:55-58]()
- **Regex/CFG**: `"Regex-based structured outputs will soon be available with Dottxt."` [outlines/models/dottxt.py:61-63]()
- **Non-string input**: `"The input type {model_input} is not available with Dottxt."` [outlines/models/dottxt.py:35-37]()

Sources: [outlines/models/dottxt.py:33-168](), [tests/models/test_dottxt.py:83-97]()

---

## Factory Function

The `from_dottxt()` function [outlines/models/dottxt.py:249-276]() automatically selects between `Dottxt` and `AsyncDottxt` based on the provided client type.

```python
import outlines
from dottxt import DotTxt

client = DotTxt(api_key="...")
model = outlines.from_dottxt(client, model="dottxt/dottxt-v1-alpha")
```

Sources: [outlines/models/dottxt.py:249-276](), [tests/models/test_dottxt.py:69-81]()

---

# Page: Ollama Integration

# Ollama Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/anthropic.md](docs/features/models/anthropic.md)
- [docs/features/models/dottxt.md](docs/features/models/dottxt.md)
- [docs/features/models/gemini.md](docs/features/models/gemini.md)
- [docs/features/models/ollama.md](docs/features/models/ollama.md)
- [docs/features/models/openai.md](docs/features/models/openai.md)
- [docs/features/models/openai_compatible.md](docs/features/models/openai_compatible.md)
- [outlines/models/ollama.py](outlines/models/ollama.py)
- [tests/models/test_ollama.py](tests/models/test_ollama.py)
- [tests/models/test_ollama_type_adapter.py](tests/models/test_ollama_type_adapter.py)

</details>



The Ollama integration allows Outlines to interact with locally served models through the Ollama API. It provides a unified interface for synchronous and asynchronous text generation, vision-language processing, and structured output via JSON schema.

### Overview and Initialization

Outlines integrates with Ollama by wrapping the official `ollama.Client` and `ollama.AsyncClient` [outlines/models/ollama.py:148-153](). The primary entry point for creating these models is the `from_ollama` factory function, which dispatches to either the `Ollama` or `AsyncOllama` class based on the client type provided [outlines/models/ollama.py:338-369]().

| Feature | Support Status |
| :--- | :--- |
| **Sync Client** | Supported via `Ollama` class [outlines/models/ollama.py:147]() |
| **Async Client** | Supported via `AsyncOllama` class [outlines/models/ollama.py:241]() |
| **Vision** | Supported via `outlines.inputs.Image` [outlines/models/ollama.py:89-100]() |
| **Streaming** | Supported (Sync and Async) [outlines/models/ollama.py:215, 309]() |
| **Structured Output** | JSON Schema only [outlines/models/ollama.py:137-138]() |
| **Batching** | Not supported by underlying library [outlines/models/ollama.py:211-213]() |

**Model Initialization Flow**
The following diagram illustrates how the `from_ollama` function bridges the user-provided Ollama client to the Outlines model hierarchy.

Title: Ollama Model Initialization
```mermaid
graph TD
    User["User Code"] -- "calls from_ollama(client, model_name)" --> Factory["outlines.models.ollama.from_ollama"]
    Factory -- "isinstance(client, ollama.Client)" --> SyncClass["class Ollama"]
    Factory -- "isinstance(client, ollama.AsyncClient)" --> AsyncClass["class AsyncOllama"]
    SyncClass -- "instantiates" --> Adapter["class OllamaTypeAdapter"]
    AsyncClass -- "instantiates" --> Adapter
```
Sources: [outlines/models/ollama.py:147-168](), [outlines/models/ollama.py:241-262](), [outlines/models/ollama.py:338-369]()

---

### Data Flow and Type Adaptation

The `OllamaTypeAdapter` handles the translation between Outlines-specific types (like `Chat` or `Image`) and the dictionary format expected by the Ollama API's `messages` parameter [outlines/models/ollama.py:25-47]().

#### Input Formatting
The adapter uses `@singledispatchmethod` to handle different input types:
- **`str`**: Converted to a single user message [outlines/models/ollama.py:49-57]().
- **`list`**: Used for multimodal inputs (text prompt + `Image` objects) [outlines/models/ollama.py:59-67]().
- **`Chat`**: Iterates through chat messages and maps roles and content [outlines/models/ollama.py:69-78]().

#### Structured Output Handling
Ollama's structured generation is restricted to JSON Schema. The `format_output_type` method converts Python types (Pydantic models, TypedDicts, Dataclasses) into JSON schemas using `JsonSchema.convert_to` [outlines/models/ollama.py:109-138](). 

!!! Warning "Constraint Limitations"
    Regex-based (`Regex`) and Grammar-based (`CFG`) structured outputs are explicitly unsupported for the Ollama backend and will raise a `TypeError` [outlines/models/ollama.py:127-136]().

**Data Flow: From Prompt to API Call**
This diagram shows how the `Ollama.generate` method utilizes the `OllamaTypeAdapter` to prepare the payload for the `ollama.Client.chat` call.

Title: Ollama Generation Data Flow
```mermaid
graph LR
    Input["Chat / str / list"] --> Generate["Ollama.generate()"]
    Generate --> AdapterIn["OllamaTypeAdapter.format_input()"]
    OutputType["Pydantic/TypedDict"] --> AdapterOut["OllamaTypeAdapter.format_output_type()"]
    
    AdapterIn --> MsgList["messages: list[dict]"]
    AdapterOut --> SchemaDict["format: dict (JSON Schema)"]
    
    MsgList --> ClientCall["ollama.Client.chat()"]
    SchemaDict --> ClientCall
    ClientCall --> Response["Response.message.content"]
```
Sources: [outlines/models/ollama.py:28-144](), [outlines/models/ollama.py:169-203]()

---

### Implementation Details

#### Synchronous Generation
The `Ollama.generate` method is the core execution point for synchronous requests. It injects the `model_name` into the keyword arguments if not already present and calls the underlying client's `chat` method [outlines/models/ollama.py:169-203]().

#### Asynchronous Generation
The `AsyncOllama` class implements the `AsyncModel` interface. It provides an `awaitable` `generate` method and an `async` generator for `generate_stream` [outlines/models/ollama.py:241-335]().

#### Vision Support
Vision is implemented by detecting `outlines.inputs.Image` objects within the input content. The adapter extracts the base64 string representation (via `image.image_str`) and places it into the `images` field of the Ollama message dictionary [outlines/models/ollama.py:89-100]().

**Key Functions and Classes**

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `Ollama` | Main synchronous model class | [outlines/models/ollama.py:147]() |
| `AsyncOllama` | Main asynchronous model class | [outlines/models/ollama.py:241]() |
| `OllamaTypeAdapter` | Handles conversion of inputs and JSON schemas | [outlines/models/ollama.py:25]() |
| `from_ollama` | Factory function for model instantiation | [outlines/models/ollama.py:338]() |
| `format_input` | Dispatches input formatting based on type | [outlines/models/ollama.py:28]() |
| `_create_message` | Internal helper to build Ollama message dicts | [outlines/models/ollama.py:80]() |

Sources: [outlines/models/ollama.py:25-369](), [tests/models/test_ollama.py:54-72]()

---

### Usage Examples

#### JSON Structured Generation
```python
from pydantic import BaseModel
import ollama
import outlines

class User(BaseModel):
    name: str
    id: int

model = outlines.from_ollama(ollama.Client(), "llama3")
# The adapter converts User to a JSON Schema for Ollama's 'format' parameter
result = model("Create a user", User)
```
Sources: [docs/features/models/ollama.md:233-251](), [tests/models/test_ollama_type_adapter.py:138-145]()

#### Vision Input
```python
from outlines.inputs import Image
import outlines
import ollama

model = outlines.from_ollama(ollama.Client(), "llava")
# list input triggers format_list_model_input in the adapter
response = model(["Describe this image", Image(my_pil_image)])
```
Sources: [docs/features/models/ollama.md:70-100](), [outlines/models/ollama.py:59-67]()

---

# Page: LMStudio Integration

# LMStudio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/lmstudio.py](outlines/models/lmstudio.py)
- [tests/models/test_lmstudio.py](tests/models/test_lmstudio.py)
- [tests/models/test_lmstudio_type_adapter.py](tests/models/test_lmstudio_type_adapter.py)
- [tests/test_utils/mock_lmstudio_client.py](tests/test_utils/mock_lmstudio_client.py)

</details>



The LMStudio integration provides a high-level interface for interacting with local models served via [LM Studio](https://lmstudio.ai/). Unlike generic OpenAI-compatible integrations, this implementation utilizes the official `lmstudio` Python SDK to handle complex data types, including native image processing and structured JSON schema enforcement.

## Overview and Implementation

Outlines supports both synchronous and asynchronous interaction with LM Studio through the `LMStudio` and `AsyncLMStudio` classes [outlines/models/lmstudio.py:160-264](). The integration is built around the `LMStudioTypeAdapter`, which translates Outlines-specific objects (like `Chat` and `Image`) into formats compatible with the LM Studio SDK [outlines/models/lmstudio.py:24-158]().

### Data Flow Architecture

The following diagram illustrates how an Outlines generation request is transformed and passed to the LM Studio backend.

**LMStudio Request Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Prompt (str / Chat / list)"]
        Schema["Pydantic Model / JSON Schema"]
    end

    subgraph "Code Entity Space: Outlines"
        LMStudioClass["LMStudio (outlines.models.lmstudio)"]
        Adapter["LMStudioTypeAdapter (outlines.models.lmstudio)"]
        FormatIn["format_input()"]
        FormatOut["format_output_type()"]
    end

    subgraph "External: LM Studio SDK"
        LMSClient["lmstudio.Client"]
        LMSChat["lmstudio.Chat"]
        LMSModel["lms.model().respond()"]
    end

    Input --> LMStudioClass
    Schema --> LMStudioClass
    LMStudioClass --> Adapter
    Adapter --> FormatIn
    Adapter --> FormatOut
    FormatIn --> LMSChat
    FormatOut --> JSON["JSON Schema Dict"]
    LMSChat --> LMSModel
    JSON --> LMSModel
```
Sources: [outlines/models/lmstudio.py:40-158](), [outlines/models/lmstudio.py:184-211]()

## Key Classes and Functions

### Factory Function: `from_lmstudio`
The recommended way to initialize the integration is via the `from_lmstudio` utility [outlines/models/lmstudio.py:321-352](). It automatically detects whether a synchronous `lmstudio.Client` or an asynchronous `lmstudio.AsyncClient` is provided and returns the appropriate Outlines model wrapper [outlines/models/lmstudio.py:346-350]().

### `LMStudioTypeAdapter`
This class manages the conversion of Outlines types to LM Studio SDK types:
*   **Input Formatting**: Uses `@singledispatchmethod` to handle `str`, `list`, and `Chat` objects [outlines/models/lmstudio.py:40-120]().
*   **Image Processing**: The `_prepare_lmstudio_image` method decodes base64 strings from Outlines `Image` objects and uses `lms.prepare_image` to create handles for the SDK [outlines/models/lmstudio.py:27-38]().
*   **Output Constraints**: Converts Pydantic models or JSON schemas into dictionaries for the LM Studio `response_format` parameter [outlines/models/lmstudio.py:122-158]().

### `LMStudio` and `AsyncLMStudio`
These classes wrap the SDK's generation logic. The `generate` and `stream` methods (and their async counterparts) orchestrate the call to the underlying LM Studio model [outlines/models/lmstudio.py:184-264]().

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Outlines Entities"
        Adapter["LMStudioTypeAdapter"]
        SyncModel["LMStudio"]
        AsyncModel["AsyncLMStudio"]
    end

    subgraph "LM Studio SDK Entities"
        LMSClient["lmstudio.Client"]
        LMSAsyncClient["lmstudio.AsyncClient"]
        LMSChat["lmstudio.Chat"]
    end

    SyncModel -- "wraps" --> LMSClient
    AsyncModel -- "wraps" --> LMSAsyncClient
    Adapter -- "produces" --> LMSChat
    SyncModel -- "uses" --> Adapter
    AsyncModel -- "uses" --> Adapter
```
Sources: [outlines/models/lmstudio.py:24-25](), [outlines/models/lmstudio.py:160-168](), [outlines/models/lmstudio.py:267-275]()

## Feature Support Matrix

The LM Studio integration supports a subset of Outlines features based on the capabilities of the LM Studio SDK.

| Feature | Supported | Implementation Detail |
| :--- | :--- | :--- |
| **JSON Schema** | Yes | Converted via `JsonSchema.convert_to(output_type, ["dict"])` [outlines/models/lmstudio.py:150-151]() |
| **Pydantic Models** | Yes | Handled by the JSON schema converter [tests/models/test_lmstudio_type_adapter.py:184-191]() |
| **Vision (Images)** | Yes | Via `lms.prepare_image` and `lmstudio.Chat` [outlines/models/lmstudio.py:76-79]() |
| **Regex Constraints** | No | Raises `TypeError` [outlines/models/lmstudio.py:140-144]() |
| **CFG Constraints** | No | Raises `TypeError` [outlines/models/lmstudio.py:145-149]() |
| **Streaming** | Yes | Via `model.respond_stream()` [outlines/models/lmstudio.py:236-245]() |

## Differences from OpenAI-Compatible Integrations

While LM Studio provides an OpenAI-compatible server endpoint, the Outlines `LMStudio` integration is distinct in several ways:

1.  **SDK Dependency**: It requires the `lmstudio` library rather than `openai` [outlines/models/lmstudio.py:8]().
2.  **Native Chat Objects**: It constructs `lmstudio.Chat` objects directly, allowing for better handling of multi-turn conversations and system prompts [outlines/models/lmstudio.py:82-120]().
3.  **Image Handling**: Instead of passing base64 strings in a JSON payload (OpenAI style), it uses the SDK's `prepare_image` utility to process binary data [outlines/models/lmstudio.py:37-38]().
4.  **Client-Side Model Selection**: If no `model_name` is provided during initialization, it defaults to the model currently loaded in the LM Studio application [outlines/models/lmstudio.py:176-177]().

Sources: [outlines/models/lmstudio.py:1-158](), [tests/models/test_lmstudio.py:136-167]()

---

# Page: OpenAI-Compatible APIs

# OpenAI-Compatible APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/anthropic.md](docs/features/models/anthropic.md)
- [docs/features/models/dottxt.md](docs/features/models/dottxt.md)
- [docs/features/models/gemini.md](docs/features/models/gemini.md)
- [docs/features/models/ollama.md](docs/features/models/ollama.md)
- [docs/features/models/openai.md](docs/features/models/openai.md)
- [docs/features/models/openai_compatible.md](docs/features/models/openai_compatible.md)
- [outlines/models/__init__.py](outlines/models/__init__.py)
- [outlines/models/openai.py](outlines/models/openai.py)
- [tests/models/test_openai.py](tests/models/test_openai.py)

</details>



Outlines provides a generic integration pattern for any inference provider that implements an OpenAI-compatible REST API. This allows users to leverage a wide variety of backends—including hosted services like Groq and Together AI, or local servers like LocalAI—while using the standardized Outlines interface.

## Overview

OpenAI-compatible APIs implement the same endpoints and data structures as the official OpenAI API. In Outlines, these are handled by the `OpenAI` and `AsyncOpenAI` classes [outlines/models/openai.py:209-215](). By providing a custom `base_url` to the underlying `openai` client, Outlines can route its structured generation requests to any compatible provider [docs/features/models/openai_compatible.md:13-29]().

### Supported Providers
The following providers are commonly used with this pattern:
*   **Hosted Services**: Groq, Together AI, Anyscale, Fireworks AI, Perplexity.
*   **Local Servers**: LocalAI, vLLM (server mode), SGLang (server mode).

## Architecture and Data Flow

The integration relies on the `OpenAITypeAdapter` to translate Outlines' high-level requests into the specific JSON payloads expected by OpenAI-compatible endpoints.

### Request Transformation
When a user calls a model, the `OpenAITypeAdapter` performs the following mapping:
1.  **Input Formatting**: Converts strings, lists (for vision), or `Chat` objects into the standard `messages` array [outlines/models/openai.py:43-91]().
2.  **Output Formatting**: Maps Python types or Pydantic models to the `response_format` parameter.
    *   **JSON Mode**: Triggered when passing `dict` [outlines/models/openai.py:200-206]().
    *   **Structured Outputs**: Triggered by Pydantic models or JSON schemas, using the `json_schema` response format [outlines/models/openai.py:181-198]().

### Data Flow Diagram
This diagram shows how a request moves from the high-level Outlines API through the adapter to the external compatible endpoint.

**Outlines to OpenAI-Compatible API Flow**
```mermaid
graph TD
    User["User Code"] -- "model(prompt, output_type=BaseModel)" --> Gen["Generator"]
    Gen -- "format_input()" --> Adapter["OpenAITypeAdapter"]
    Gen -- "format_output_type()" --> Adapter
    Adapter -- "messages" --> Client["openai.OpenAI Client"]
    Adapter -- "response_format" --> Client
    Client -- "HTTP POST (base_url)" --> Endpoint["Compatible API Endpoint (Groq/Together/etc)"]
    Endpoint -- "JSON Response" --> Client
    Client -- "Choice Content" --> Gen
    Gen -- "Parsed Object/String" --> User
```
Sources: [outlines/models/openai.py:33-40](), [outlines/models/openai.py:209-215](), [docs/features/models/openai_compatible.md:13-29]()

## Implementation Detail

The core of the integration is the `from_openai` factory function, which detects whether the provided client is synchronous or asynchronous and returns the appropriate Outlines model wrapper [outlines/models/openai.py:317-347]().

### Code Entity Mapping
The following diagram maps the Natural Language concepts of "Client" and "Model" to the specific classes and functions in the codebase.

**Code Entity Space Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Sync["Synchronous Client"]
        Async["Asynchronous Client"]
        Adapter["Type Translation"]
    end

    subgraph "Code Entity Space"
        direction TB
        Sync --> f_op["from_openai()"]
        Async --> f_op
        f_op --> C_Sync["class OpenAI"]
        f_op --> C_Async["class AsyncOpenAI"]
        C_Sync --> C_Adapt["class OpenAITypeAdapter"]
        C_Async --> C_Adapt
    end
```
Sources: [outlines/models/openai.py:33](), [outlines/models/openai.py:209](), [outlines/models/openai.py:265](), [outlines/models/openai.py:317]()

### Key Classes and Methods

| Class/Function | Role | File |
| :--- | :--- | :--- |
| `OpenAITypeAdapter` | Translates Outlines types to OpenAI API parameters (`messages`, `response_format`). | [outlines/models/openai.py:33]() |
| `OpenAI` | Synchronous model wrapper that calls `client.chat.completions.create`. | [outlines/models/openai.py:209]() |
| `AsyncOpenAI` | Asynchronous model wrapper for non-blocking API calls. | [outlines/models/openai.py:265]() |
| `from_openai` | Factory function to instantiate the correct model class from a client. | [outlines/models/openai.py:317]() |

## Usage Pattern

To use an OpenAI-compatible API, you must initialize the standard `openai` client with a custom `base_url`.

```python
import openai
import outlines

# 1. Initialize the OpenAI client with the provider's endpoint
client = openai.OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key="gsk_..."
)

# 2. Wrap the client using Outlines
model = outlines.from_openai(client, "llama-3.1-70b-versatile")

# 3. Use structured generation as usual
from pydantic import BaseModel

class UserInfo(BaseModel):
    name: str
    age: int

result = model("Extract user info: John is 30", output_type=UserInfo)
```
Sources: [docs/features/models/openai_compatible.md:52-64](), [outlines/models/openai.py:317-347]()

## Constraints and Limitations

Because these are "Black Box" models (the logits are not accessible), Outlines relies on the provider's native support for JSON schemas [outlines/models/__init__.py:33-45]().

1.  **Unsupported Constraints**: Regex-based and CFG-based (Context-Free Grammar) structured outputs are not supported because the OpenAI API does not expose the necessary logit-level control [outlines/models/openai.py:154-164]().
2.  **Schema Strictness**: Outlines automatically sets `additionalProperties: False` and `strict: True` in the JSON schema to satisfy OpenAI-compatible requirements for structured outputs [outlines/models/openai.py:181-198]().
3.  **Provider Parameters**: Some providers require specific "extra" parameters for guided decoding. These can be passed as keyword arguments in the model call, which are then forwarded to the underlying client [docs/features/models/openai_compatible.md:31-38]().

Sources: [outlines/models/openai.py:154-164](), [outlines/models/openai.py:181-198](), [docs/features/models/openai_compatible.md:31-38]()

---

# Page: Local Model Backends

# Local Model Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/llamacpp.md](docs/features/models/llamacpp.md)
- [docs/features/models/mlxlm.md](docs/features/models/mlxlm.md)
- [outlines/models/llamacpp.py](outlines/models/llamacpp.py)
- [outlines/models/mlxlm.py](outlines/models/mlxlm.py)
- [outlines/models/tokenizer.py](outlines/models/tokenizer.py)
- [outlines/models/transformers.py](outlines/models/transformers.py)
- [tests/models/test_llamacpp.py](tests/models/test_llamacpp.py)
- [tests/models/test_mlxlm.py](tests/models/test_mlxlm.py)
- [tests/models/test_tokenizer.py](tests/models/test_tokenizer.py)
- [tests/models/test_transformers.py](tests/models/test_transformers.py)

</details>



This page provides an overview of local model integrations in Outlines. Local backends run inference on the client side, giving you full control over the generation process through direct logits control. Unlike API-based models that rely on server-side structured output features, local backends use logits processors to mask invalid tokens at each generation step, providing guaranteed structure for any model.

The local backends covered in this section are:

- **[Transformers Integration](#2.2.1)**: HuggingFace models with PyTorch, supporting the largest ecosystem of open models.
- **[LlamaCpp Integration](#2.2.2)**: GGUF format models optimized for CPU and resource-constrained environments via `llama-cpp-python`.
- **[MLXLM Integration](#2.2.3)**: Models optimized for Apple Silicon (M1/M2/M3/M4) using the MLX framework.

For high-throughput serving using remote inference engines, see the [Inference Server Integrations](#2.3) section.

## Why Local Model Backends?

Local model backends offer several advantages over API-based models:

| Feature | Local Backends | API-Based Models |
|---------|---------------|------------------|
| **Constraint Support** | Full support for JSON, Regex, and CFG through direct logits masking | Often limited to JSON schemas or specific server features |
| **Control** | Complete control over sampling, logits manipulation, and precision | Limited to parameters exposed by the API provider |
| **Privacy** | Data remains entirely within your infrastructure | Requires sending prompts to external services |
| **Latency** | No network round-trips or API rate limits | Subject to internet latency and provider availability |
| **Cost** | Fixed hardware cost | Variable per-token usage costs |

Sources: [outlines/models/transformers.py:1-23](), [outlines/models/llamacpp.py:1-25](), [outlines/models/mlxlm.py:1-16]()

## Architecture Overview

All local model integrations in Outlines follow a consistent architecture pattern. Each backend implements the `Model` base class and provides a `ModelTypeAdapter` to translate high-level types into backend-specific formats.

### System to Code Entity Mapping
The following diagram bridges the conceptual "Local Backend" space with the specific code entities used in the Outlines architecture.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["Structured Request (JSON/Regex)"]
    end
    
    subgraph "Code Entity Space"
        direction TB
        Generator["outlines.generate.BaseGenerator"]
        
        subgraph "Model Wrappers"
            Transformers["class Transformers"]
            LlamaCpp["class LlamaCpp"]
            MLXLM["class MLXLM"]
        end
        
        subgraph "Adapters"
            TransAdapter["class TransformersTypeAdapter"]
            LlamaAdapter["class LlamaCppTypeAdapter"]
            MLXAdapter["class MLXLMTypeAdapter"]
        end
        
        subgraph "Tokenizers"
            TransTok["class TransformerTokenizer"]
            LlamaTok["class LlamaCppTokenizer"]
        end
    end
    
    UserRequest --> Generator
    Generator --> Transformers
    Generator --> LlamaCpp
    Generator --> MLXLM
    
    Transformers --> TransAdapter
    LlamaCpp --> LlamaAdapter
    MLXLM --> MLXAdapter
    
    Transformers --> TransTok
    LlamaCpp --> LlamaTok
    MLXLM --> TransTok
```
Sources: [outlines/models/transformers.py:198-212](), [outlines/models/llamacpp.py:221-240](), [outlines/models/mlxlm.py:90-114](), [outlines/models/base.py:10-21]()

### Structured Generation Flow
This diagram illustrates how the `OutlinesLogitsProcessor` interacts with the underlying model engines to enforce constraints.

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as "Backend Wrapper (e.g., LlamaCpp)"
    participant Adapter as "ModelTypeAdapter"
    participant Engine as "Library Engine (e.g., llama-cpp-python)"
    participant LP as "OutlinesLogitsProcessor"
    
    User->>Wrapper: generate(prompt, output_type)
    Wrapper->>Adapter: format_input(prompt)
    Adapter-->>Wrapper: formatted_string
    
    Wrapper->>Adapter: format_output_type(output_type)
    Adapter-->>Wrapper: LogitsProcessorList([LP])
    
    Wrapper->>Engine: call(formatted_string, logits_processor)
    
    loop Per Token Generation
        Engine->>LP: __call__(input_ids, scores)
        Note over LP: Apply FSM Masking
        LP-->>Engine: masked_scores
        Engine->>Engine: Sample Token
    end
    
    Engine-->>Wrapper: generated_text
    Wrapper-->>User: validated_output
```
Sources: [outlines/models/transformers.py:174-196](), [outlines/models/llamacpp.py:207-219](), [outlines/models/mlxlm.py:125-157](), [outlines/processors.py:1-50]()

## Supported Backends

### Transformers
The Transformers integration provides support for HuggingFace models using PyTorch. This is the most versatile backend, supporting text and multimodal models, batch processing, and any model compatible with the `transformers` library.

**Key Features**:
- **Batch Generation**: Supported via `generate_batch` [outlines/models/transformers.py:351-370]().
- **Multimodal**: Support for images and vision models [outlines/models/transformers.py:416-440]().
- **Direct Access**: Use `from_transformers` to initialize [outlines/models/transformers.py:686-733]().

**See**: [Transformers Integration](#2.2.1) for details.

### LlamaCpp
The LlamaCpp integration uses `llama-cpp-python` to run GGUF format models. It is highly optimized for local execution on a variety of hardware, including CPUs.

**Key Features**:
- **Streaming**: Native support for token-by-token streaming [outlines/models/llamacpp.py:296-342]().
- **Chat Templates**: Automatically handles chat formatting if provided [outlines/models/llamacpp.py:197-205]().
- **Resource Efficient**: Best for running quantized models on consumer hardware.

**See**: [LlamaCpp Integration](#2.2.2) for details.

### MLXLM
The MLXLM integration provides support for models optimized for Apple Silicon using the MLX framework. It leverages Metal acceleration for high-performance inference on Mac hardware.

**Key Features**:
- **Apple Silicon Optimized**: Uses `mlx_lm` for Metal-accelerated generation [outlines/models/mlxlm.py:149-157]().
- **Streaming**: Supports streaming output [outlines/models/mlxlm.py:218-247]().
- **Constraint Support**: Full support for Outlines regex and JSON constraints [tests/models/test_mlxlm.py:88-111]().

**See**: [MLXLM Integration](#2.2.3) for details.

## Feature Comparison

| Feature | Transformers | LlamaCpp | MLXLM |
|---------|:------------:|:--------:|:-----:|
| **Primary Library** | `transformers` | `llama-cpp-python` | `mlx-lm` |
| **Tensor Backend** | `torch` | `numpy` | `mlx` |
| **Streaming** | ❌ (Not implemented) | ✅ | ✅ |
| **Batch Generation** | ✅ | ❌ | ✅ (Unconstrained only) |
| **Multimodal** | ✅ | ❌ | ❌ |
| **Chat Support** | ✅ | ✅ | ✅ |

Sources: [outlines/models/transformers.py:40-41](), [outlines/models/llamacpp.py:31-32](), [outlines/models/mlxlm.py:98-99](), [tests/models/test_transformers.py:230-233](), [outlines/models/mlxlm.py:185-190]()

---

# Page: Transformers Integration

# Transformers Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/transformers.md](docs/features/models/transformers.md)
- [docs/features/models/transformers_multimodal.md](docs/features/models/transformers_multimodal.md)
- [outlines/models/tokenizer.py](outlines/models/tokenizer.py)
- [outlines/models/transformers.py](outlines/models/transformers.py)
- [tests/models/test_llamacpp_type_adapter.py](tests/models/test_llamacpp_type_adapter.py)
- [tests/models/test_mlxlm_type_adapter.py](tests/models/test_mlxlm_type_adapter.py)
- [tests/models/test_tokenizer.py](tests/models/test_tokenizer.py)
- [tests/models/test_transformers.py](tests/models/test_transformers.py)
- [tests/models/test_transformers_multimodal.py](tests/models/test_transformers_multimodal.py)
- [tests/models/test_transformers_multimodal_type_adapter.py](tests/models/test_transformers_multimodal_type_adapter.py)
- [tests/models/test_transformers_type_adapter.py](tests/models/test_transformers_type_adapter.py)
- [tests/models/test_vllm_offline_type_adapter.py](tests/models/test_vllm_offline_type_adapter.py)

</details>



The Transformers integration provides support for HuggingFace Transformers models within Outlines, enabling structured generation through direct logits manipulation. This integration is categorized as a **steerable model**, meaning Outlines has complete access to the model's logits during generation, allowing precise constraint enforcement through logits processors.

This page covers both text-only models (via the `Transformers` class) and multimodal models (via the `TransformersMultiModal` class). For information about other local model backends, see [LlamaCpp Integration](#2.2.2) and [MLXLM Integration](#2.2.3). For API-based models that don't provide logits access, see [API-Based Models](#2.1).

**Sources:** [outlines/models/transformers.py:1-23]()

---

## Architecture Overview

The Transformers integration follows the standard Outlines adapter pattern with several specialized components:

### Natural Language Space to Code Entity Space: Architecture
Title: Transformers Integration Architecture
```mermaid
graph TB
    subgraph "Entry Point"
        from_transformers["from_transformers()"]
    end
    
    subgraph "Model Classes"
        Transformers["Transformers<br/>(text-only models)"]
        TransformersMultiModal["TransformersMultiModal<br/>(multimodal models)"]
    end
    
    subgraph "Type Adapters"
        TransformersTypeAdapter["TransformersTypeAdapter<br/>format_input()<br/>format_output_type()"]
        TransformersMultiModalTypeAdapter["TransformersMultiModalTypeAdapter<br/>format_input()<br/>format_output_type()"]
    end
    
    subgraph "Tokenizer"
        TransformerTokenizer["TransformerTokenizer<br/>(Outlines protocol wrapper)"]
        HFTokenizer["PreTrainedTokenizer"]
    end
    
    subgraph "HuggingFace Components"
        PreTrainedModel["PreTrainedModel<br/>(model.generate())"]
        PreTrainedTokenizerClass["PreTrainedTokenizer/<br/>PreTrainedTokenizerFast"]
        ProcessorMixin["ProcessorMixin<br/>(multimodal processor)"]
    end
    
    from_transformers -->|tokenizer| Transformers
    from_transformers -->|processor| TransformersMultiModal
    
    Transformers --> TransformersTypeAdapter
    TransformersMultiModal --> TransformersMultiModalTypeAdapter
    
    Transformers --> TransformerTokenizer
    TransformersMultiModal --> TransformerTokenizer
    
    TransformerTokenizer --> HFTokenizer
    HFTokenizer --> PreTrainedTokenizerClass
    
    Transformers --> PreTrainedModel
    TransformersMultiModal --> PreTrainedModel
    TransformersMultiModal --> ProcessorMixin
```

**Sources:** [outlines/models/transformers.py:133-196](), [outlines/models/transformers.py:198-413](), [outlines/models/transformers.py:415-601](), [outlines/models/transformers.py:603-684](), [outlines/models/transformers.py:686-733]()

---

## Model Factory Function

### `from_transformers()`

The `from_transformers()` function serves as the unified entry point for creating Outlines model instances from HuggingFace models. It automatically detects whether to instantiate a text-only or multimodal model based on the second argument type.

Title: Factory Function Logic
```mermaid
graph LR
    Input["from_transformers(model,<br/>tokenizer_or_processor,<br/>device_dtype)"]
    
    Check{"Is second arg<br/>ProcessorMixin?"}
    
    TextModel["Transformers<br/>(text-only)"]
    MultiModalModel["TransformersMultiModal<br/>(multimodal)"]
    
    Input --> Check
    Check -->|"No<br/>(PreTrainedTokenizer)"| TextModel
    Check -->|"Yes"| MultiModalModel
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `PreTrainedModel` | HuggingFace model instance (e.g., from `AutoModelForCausalLM`) |
| `tokenizer_or_processor` | `PreTrainedTokenizer` or `ProcessorMixin` | Tokenizer for text models, processor for multimodal |
| `device_dtype` | `Optional[torch.dtype]` | Optional dtype for model tensors |

**Sources:** [outlines/models/transformers.py:686-733]()

---

## Model Classes

### Transformers Class

The `Transformers` class wraps HuggingFace text models and implements the steerable model interface. It manages model initialization, input preparation, generation orchestration, and output decoding.

#### Key Responsibilities

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| **Initialization** | `__init__()` | Wraps model and tokenizer, creates type adapter |
| **Input Preparation** | `_prepare_model_inputs()` | Converts user inputs to model-ready tensors |
| **Generation** | `generate()`, `generate_batch()` | Orchestrates constrained generation |
| **Output Decoding** | `_decode_generation()` | Converts token IDs to strings |

#### Supported Model Types

The integration supports multiple HuggingFace model architectures:

- **Decoder-only models** (`PreTrainedModelForCausalLM`): GPT, Llama, Mistral, etc. [outlines/models/transformers.py:252-254]()
- **Encoder-decoder models** (`PreTrainedModelForSeq2Seq`): BART, T5, etc. [outlines/models/transformers.py:256-258]()
- **State-space models** (`PreTrainedMambaForCausalLM`): Mamba architectures [outlines/models/transformers.py:260-262]()

**Sources:** [outlines/models/transformers.py:198-413](), [tests/models/test_transformers.py:32-49]()

#### Generation Flow

Title: Generation Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant Transformers
    participant TypeAdapter
    participant TransformerTokenizer
    participant HFModel as "HuggingFace Model"
    participant Backend as "Logits Processor"
    
    User->>Transformers: generate(input, output_type)
    Transformers->>TypeAdapter: format_input(input)
    TypeAdapter-->>Transformers: formatted_prompt
    
    Transformers->>TransformerTokenizer: encode(prompt)
    TransformerTokenizer-->>Transformers: input_ids, attention_mask
    
    Transformers->>TypeAdapter: format_output_type(output_type)
    TypeAdapter-->>Transformers: LogitsProcessorList
    
    Transformers->>HFModel: generate(input_ids, logits_processor)
    
    loop "Each token generation"
        HFModel->>Backend: process_logits(token_ids, logits)
        Backend-->>HFModel: constrained_logits
    end
    
    HFModel-->>Transformers: generated_token_ids
    Transformers->>TransformerTokenizer: decode(token_ids)
    TransformerTokenizer-->>Transformers: decoded_text
    Transformers-->>User: result
```

**Sources:** [outlines/models/transformers.py:305-349](), [outlines/models/transformers.py:382-396]()

---

### TransformersMultiModal Class

The `TransformersMultiModal` class extends `Transformers` to support vision and audio models through HuggingFace processors. It handles multimodal input preparation by processing both text and asset data (images, videos, audio).

#### Key Differences from Transformers

| Aspect | Transformers | TransformersMultiModal |
|--------|-------------|------------------------|
| **Second Constructor Arg** | `PreTrainedTokenizer` | `ProcessorMixin` |
| **Input Format** | `str` or `Chat` | `list` (text + assets) or `Chat` |
| **Input Processing** | Tokenizer only | Processor (handles text + assets) |
| **Type Adapter** | `TransformersTypeAdapter` | `TransformersMultiModalTypeAdapter` |

#### Processor Configuration

The class automatically configures the processor for batch processing:

```python
# Key initialization from outlines/models/transformers.py:638-641
self.processor = processor
self.processor.padding_side = "left"
self.processor.pad_token = "[PAD]"
```

**Sources:** [outlines/models/transformers.py:603-684](), [tests/models/test_transformers_multimodal.py:51-62]()

---

## Type Adapters

Type adapters implement the `ModelTypeAdapter` protocol, providing two critical transformations:

1. **Input Formatting**: Convert user inputs to model-specific format
2. **Output Type Formatting**: Convert constraint specifications to logits processors

### TransformersTypeAdapter

Handles text-only model input/output formatting.

Title: Text Input Formatting Dispatch
```mermaid
graph TD
    FormatInput["format_input()"]
    
    StrDispatch["@format_input.register(str)"]
    ChatDispatch["@format_input.register(Chat)"]
    
    StrHandler["format_str_input():<br/>return prompt as-is"]
    ChatHandler["format_chat_input():<br/>apply_chat_template()"]
    
    FormatInput --> StrDispatch
    FormatInput --> ChatDispatch
    
    StrDispatch --> StrHandler
    ChatDispatch --> ChatHandler
```

| Input Type | Method | Transformation |
|------------|--------|----------------|
| `str` | `format_str_input()` | Pass through unchanged (or wrap in chat if `has_chat_template` is True) [outlines/models/transformers.py:160-165]() |
| `Chat` | `format_chat_input()` | Apply tokenizer's chat template with `add_generation_prompt=True` [outlines/models/transformers.py:166-172]() |

**Sources:** [outlines/models/transformers.py:133-196](), [tests/models/test_transformers_type_adapter.py:48-62]()

#### Output Type Formatting

The `format_output_type()` method wraps an `OutlinesLogitsProcessor` in a HuggingFace `LogitsProcessorList`:

```python
# From outlines/models/transformers.py:174-195
def format_output_type(
    self,
    output_type: Optional[OutlinesLogitsProcessor] = None,
) -> Optional["LogitsProcessorList"]:
    from transformers import LogitsProcessorList
    
    if output_type is not None:
        return LogitsProcessorList([output_type])
    return None
```

**Sources:** [outlines/models/transformers.py:174-195](), [tests/models/test_transformers_type_adapter.py:72-82]()

---

### TransformersMultiModalTypeAdapter

Handles multimodal model input/output formatting with complex asset processing logic.

Title: Multimodal Input Processing Components
```mermaid
graph TD
    FormatInput["format_input()"]
    
    ListDispatch["@format_input.register(list)"]
    ChatDispatch["@format_input.register(Chat)"]
    
    ListHandler["format_list_input():<br/>{'text': prompt,<br/>'images': [...]}"]
    ChatHandler["format_chat_input():<br/>process messages<br/>+ assets"]
    
    ExtractAssets["_extract_assets_from_content()"]
    FormatAsset["_format_asset_for_template()"]
    PrepareMessage["_prepare_message()"]
    
    FormatInput --> ListDispatch
    FormatInput --> ChatDispatch
    
    ListDispatch --> ListHandler
    ChatDispatch --> ChatHandler
    
    ChatHandler --> PrepareMessage
    PrepareMessage --> ExtractAssets
    PrepareMessage --> FormatAsset
```

#### List Input Format

When the input is a list `[prompt, asset1, asset2, ...]`, the adapter:

1. Extracts the first element as the text prompt
2. Groups remaining assets by type (all must be same type)
3. Returns a dictionary with appropriate keys:

| Asset Type | Output Keys | Example |
|------------|-------------|---------|
| `Image` | `text`, `images` | `{"text": "...", "images": [img1, img2]}` |
| `Audio` | `text`, `audio` | `{"text": "...", "audio": [aud1]}` |
| `Video` | `text`, `videos` | `{"text": "...", "videos": [vid1]}` |

**Sources:** [outlines/models/transformers.py:545-577](), [tests/models/test_transformers_multimodal_type_adapter.py:56-76]()

#### Chat Input Format

For `Chat` inputs, the adapter processes each message's content:

Title: Chat Content Processing Logic
```mermaid
graph TD
    ProcessChat["Process Chat messages"]
    
    CheckContent{"content type?"}
    
    StringContent["String:<br/>{'role': role,<br/>'content': text}"]
    ListContent["List:<br/>Check format"]
    
    CheckListFormat{"List items<br/>all dicts?"}
    
    HFFormat["HF multimodal template:<br/>[{'type': 'text', 'text': ...},<br/>{'type': 'image', 'image': ...}]"]
    SimpleFormat["Simple format:<br/>[text, asset1, asset2]"]
    
    ConvertToHF["Convert to HF format"]
    ExtractAssets["Extract assets"]
    
    ProcessChat --> CheckContent
    CheckContent -->|string| StringContent
    CheckContent -->|list| ListContent
    
    ListContent --> CheckListFormat
    CheckListFormat -->|Yes| HFFormat
    CheckListFormat -->|No| SimpleFormat
    
    SimpleFormat --> ConvertToHF
    HFFormat --> ExtractAssets
    ConvertToHF --> ExtractAssets
```

**Supported Content Formats:**

1. **String content**: `{"role": "user", "content": "Hello"}` [outlines/models/transformers.py:448-450]()
2. **Simple list**: `{"role": "user", "content": ["Describe this:", Image(...)]}` [outlines/models/transformers.py:451-453]()
3. **HF multimodal template**: `{"role": "user", "content": [{"type": "text", "text": "..."}, {"type": "image", "image": Image(...)}]}` [outlines/models/transformers.py:454-456]()

**Sources:** [outlines/models/transformers.py:443-487](), [outlines/models/transformers.py:489-529](), [tests/models/test_transformers_multimodal_type_adapter.py:78-99]()

#### Asset Validation

The adapter performs strict validation on assets:

| Validation | Error Condition | Error Message |
|------------|----------------|---------------|
| Type key presence | Missing `'type'` in dict | "Each item in the content list must be a dictionary with a 'type' key" [outlines/models/transformers.py:491-495]() |
| Asset key matching | Type is 'image' but no 'image' key | "Item with type 'image' must contain a 'image' key" [outlines/models/transformers.py:500-503]() |
| Asset type validity | Asset is not `Image`, `Video`, or `Audio` | "Assets must be of type `Image`, `Video` or `Audio`" [outlines/models/transformers.py:514-518]() |
| Multiple keys | Dict has `'type'` + multiple asset keys | "Found item with multiple keys" [outlines/models/transformers.py:519-523]() |

**Sources:** [outlines/models/transformers.py:489-529](), [tests/models/test_transformers_multimodal_type_adapter.py:148-173](), [tests/models/test_transformers_multimodal_type_adapter.py:175-188]()

---

## TransformerTokenizer

The `TransformerTokenizer` class wraps a HuggingFace tokenizer to implement Outlines' `Tokenizer` protocol, ensuring compatibility with the backend constraint enforcement systems.

### Key Responsibilities

Title: Tokenizer Protocol Implementation
```mermaid
graph LR
    subgraph "TransformerTokenizer Wrapper"
        Init["__init__():<br/>Store HF tokenizer<br/>Extract special tokens<br/>Build vocabulary"]
        Encode["encode():<br/>Add padding<br/>Return tensors"]
        Decode["decode():<br/>Batch decode<br/>Skip special tokens"]
        Convert["convert_token_to_string():<br/>Handle Llama workaround"]
    end
    
    subgraph "HF Tokenizer"
        HFEncode["__call__()"]
        HFDecode["batch_decode()"]
        HFConvert["convert_tokens_to_string()"]
    end
    
    Encode --> HFEncode
    Decode --> HFDecode
    Convert --> HFConvert
```

### Special Token Handling

The tokenizer manages padding tokens automatically:

```python
# From outlines/models/transformers.py:78-83
if self.tokenizer.pad_token_id is None:
    self.tokenizer.pad_token_id = self.tokenizer.eos_token_id
    self.pad_token_id = self.eos_token_id
else:
    self.pad_token_id = self.tokenizer.pad_token_id
    self.pad_token = self.tokenizer.pad_token
```

**Sources:** [outlines/models/transformers.py:69-131]()

### Llama Tokenizer Workaround

The tokenizer includes special handling for Llama-family tokenizers to address space handling issues:

```python
# From outlines/models/transformers.py:102-108
def convert_token_to_string(self, token: str) -> str:
    string = self.tokenizer.convert_tokens_to_string([token])

    if token.startswith(SPIECE_UNDERLINE) or token == "<0x20>":
        return " " + string

    return string
```

**Supported Llama Variants:**
- `LlamaTokenizer`
- `LlamaTokenizerFast`
- `CodeLlamaTokenizer`
- `CodeLlamaTokenizerFast`

**Sources:** [outlines/models/transformers.py:27-66](), [outlines/models/transformers.py:102-108]()

---

## Input Processing Pipeline

### Text Model Input Flow

Title: Text Input Processing Pipeline
```mermaid
graph TB
    UserInput["User provides:<br/>str or Chat"]
    
    PrepareInputs["_prepare_model_inputs()"]
    
    FormatInput["type_adapter.format_input()"]
    EncodeInput["tokenizer.encode()"]
    
    MoveTensors["Move to device<br/>Apply device_dtype"]
    
    Result["Return:<br/>(prompts, inputs_dict)"]
    
    UserInput --> PrepareInputs
    PrepareInputs --> FormatInput
    FormatInput --> EncodeInput
    EncodeInput --> MoveTensors
    MoveTensors --> Result
```

The `_prepare_model_inputs()` method handles both single and batch inputs:

| Input Mode | Processing |
|------------|------------|
| Single (`is_batch=False`) | Format once, encode, move to device [outlines/models/transformers.py:280-285]() |
| Batch (`is_batch=True`) | Format each item in list, encode together, move to device [outlines/models/transformers.py:286-301]() |

**Sources:** [outlines/models/transformers.py:279-303]()

### Multimodal Model Input Flow

Title: Multimodal Input Processing Pipeline
```mermaid
graph TB
    UserInput["User provides:<br/>list or Chat"]
    
    PrepareInputs["_prepare_model_inputs()"]
    
    FormatInput["type_adapter.format_input()"]
    
    CheckBatch{"is_batch?"}
    
    MergeBatch["Merge batch dicts:<br/>concatenate asset lists<br/>collect text prompts"]
    SingleDict["Single dict:<br/>{'text': ..., 'images': [...]}"]
    
    ProcessorCall["processor():<br/>padding=True<br/>return_tensors='pt'"]
    
    MoveTensors["Move to device<br/>Apply device_dtype"]
    
    Result["Return:<br/>(text_prompts, inputs_dict)"]
    
    UserInput --> PrepareInputs
    PrepareInputs --> FormatInput
    FormatInput --> CheckBatch
    
    CheckBatch -->|Yes| MergeBatch
    CheckBatch -->|No| SingleDict
    
    MergeBatch --> ProcessorCall
    SingleDict --> ProcessorCall
    
    ProcessorCall --> MoveTensors
    MoveTensors --> Result
```

**Batch Merging Logic:**

When processing a batch of multimodal inputs, the adapter merges dictionaries:

```python
# From outlines/models/transformers.py:664-672
if is_batch:
    merged_prompts = defaultdict(list)
    for d in prompts:
        for key, value in d.items():
            if key == "text":
                merged_prompts[key].append(value)
            else:
                merged_prompts[key].extend(value)
```

**Sources:** [outlines/models/transformers.py:650-683]()

---

## Generation Methods

### Single Generation: `generate()`

Handles single-prompt generation with optional structured output:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_input` | `str`, `dict`, or `Chat` | User's prompt |
| `output_type` | `Optional[OutlinesLogitsProcessor]` | Constraint specification |
| `**inference_kwargs` | `Any` | Arguments passed to HF's `generate()` |

**Return Types:**
- Single sample: `str` [outlines/models/transformers.py:343-344]()
- Multiple samples (`num_return_sequences > 1`): `List[str]` [outlines/models/transformers.py:346-347]()

**Sources:** [outlines/models/transformers.py:305-349]()

### Batch Generation: `generate_batch()`

Processes multiple prompts in a single batch:

```python
# Signature from outlines/models/transformers.py:351-356
def generate_batch(
    self,
    model_input: List[Union[str, dict, Chat]],
    output_type: Optional[OutlinesLogitsProcessor] = None,
    **inference_kwargs: Any,
) -> List[Union[str, List[str]]]:
```

**Return Structure:**
- Each prompt returns `str` (single sample) or `List[str]` (multiple samples)
- Final result: `List[Union[str, List[str]]]` [outlines/models/transformers.py:366-370]()

**Example Return Shapes:**

| Configuration | Input | Output Shape |
|---------------|-------|--------------|
| 2 prompts, 1 sample each | `[p1, p2]` | `[str, str]` |
| 2 prompts, 2 samples each | `[p1, p2]` with `num_return_sequences=2` | `[[str, str], [str, str]]` |

**Sources:** [outlines/models/transformers.py:351-370](), [tests/models/test_transformers.py:155-187]()

---

## Output Decoding

The `_decode_generation()` method handles tensor-to-string conversion with multiple return shapes:

Title: Output Decoding Logic
```mermaid
graph TD
    DecodeGen["_decode_generation(generated_ids)"]
    
    CheckShape{"Tensor shape?"}
    
    Shape1D["1D tensor:<br/>Single token sequence"]
    Shape2D["2D tensor:<br/>Batch of sequences"]
    Shape3D["3D tensor:<br/>Batch with multiple samples"]
    
    Decode1["decode([tensor])[0]:<br/>Return single string"]
    Decode2["decode(tensor):<br/>Return list of strings"]
    Decode3["Loop over batch:<br/>decode each<br/>Return list of lists"]
    
    DecodeGen --> CheckShape
    
    CheckShape -->|"len(shape) == 1"| Shape1D
    CheckShape -->|"len(shape) == 2"| Shape2D
    CheckShape -->|"len(shape) == 3"| Shape3D
    
    Shape1D --> Decode1
    Shape2D --> Decode2
    Shape3D --> Decode3
```

| Tensor Shape | Scenario | Return Type |
|--------------|----------|-------------|
| 1D: `[seq_len]` | Single prompt, single sample | `str` [outlines/models/transformers.py:401-402]() |
| 2D: `[batch, seq_len]` | Multiple prompts OR single prompt with `num_return_sequences=1` | `List[str]` [outlines/models/transformers.py:404-405]() |
| 3D: `[batch, num_samples, seq_len]` | Multiple prompts with `num_return_sequences > 1` | `List[List[str]]` [outlines/models/transformers.py:407-412]() |

**Sources:** [outlines/models/transformers.py:398-412]()

---

## Encoder-Decoder Model Handling

The integration automatically detects and handles encoder-decoder models differently:

```python
# From outlines/models/transformers.py:390-394
# encoder-decoder returns output_ids only, decoder-only returns full seq ids
if self.model.config.is_encoder_decoder:
    generated_ids = output_ids
else:
    generated_ids = output_ids[:, input_ids.shape[1] :]
```

| Model Type | Output Processing | Reasoning |
|------------|------------------|-----------|
| Encoder-decoder (BART, T5) | Use `output_ids` directly | Only generates new tokens [outlines/models/transformers.py:391]() |
| Decoder-only (GPT, Llama) | Slice to remove input tokens: `output_ids[:, input_ids.shape[1]:]` | Returns full sequence including input [outlines/models/transformers.py:393]() |

**Sources:** [outlines/models/transformers.py:382-396](), [tests/models/test_transformers.py:77-99]()

---

## Structured Generation Support

The Transformers integration supports all constraint types available in Outlines because it's a steerable model with direct logits access:

| Constraint Type | Example Usage | Backend Support |
|----------------|---------------|-----------------|
| **JSON Schema** | Pydantic models, TypedDict | ✅ All backends |
| **Regex** | `Regex(r"\d{3}-\d{2}-\d{4}")` | ✅ All backends |
| **CFG** | `CFG(grammar_string)` | ✅ All backends |
| **Choice/Enum** | `Literal["a", "b", "c"]` | ✅ All backends |
| **Python types** | `int`, `float`, `bool` | ✅ All backends |

The logits processor is passed to HuggingFace's `generate()` method, where it intercepts each generation step:

```python
# Flow: User constraint → Backend → LogitsProcessor → HF generate()
output_ids = self.model.generate(
    **inputs,
    logits_processor=logits_processor,  # Enforces constraints
    **inference_kwargs,
)
```

**Sources:** [outlines/models/transformers.py:335-340](), [tests/models/test_transformers.py:122-143]()

---

## Framework Support and Deprecation

The integration historically supported multiple tensor frameworks but is now focused on PyTorch:

Title: Framework Support and Deprecation Status
```mermaid
graph TD
    CheckFramework["Detect model framework"]
    
    IsTorch{"PyTorch model?"}
    IsJax{"JAX/Flax model?"}
    IsTF{"TensorFlow model?"}
    
    TorchPath["Set tensor_library_name = 'torch'<br/>Full structured generation support"]
    JaxPath["Set tensor_library_name = 'jax'<br/>⚠️ Deprecated - no structured generation"]
    TFPath["Set tensor_library_name = 'tensorflow'<br/>⚠️ Deprecated - no structured generation"]
    
    CheckFramework --> IsTorch
    IsTorch -->|Yes| TorchPath
    IsTorch -->|No| IsJax
    IsJax -->|Yes| JaxPath
    IsJax -->|No| IsTF
    IsTF -->|Yes| TFPath
```

**Deprecation Warnings:**

Both JAX and TensorFlow support are deprecated and will be removed in version 1.4.0. Only PyTorch models support structured generation. [outlines/models/transformers.py:265-277]()

**Sources:** [outlines/models/transformers.py:248-277]()

---

## Limitations

### Streaming Not Supported

The Transformers integration does not currently support streaming generation:

```python
# From outlines/models/transformers.py:372-380
def generate_stream(self, model_input, output_type, **inference_kwargs):
    """Not available for `transformers` models.
    
    TODO: implement following completion of 
    https://github.com/huggingface/transformers/issues/30810
    """
    raise NotImplementedError(
        "Streaming is not implemented for Transformers models."
    )
```

**Sources:** [outlines/models/transformers.py:372-380](), [tests/models/test_transformers.py:230-232]()

---

## Component Summary

| Component | Purpose | Key Methods/Attributes |
|-----------|---------|----------------------|
| `from_transformers()` | Factory function for creating model instances | - [outlines/models/transformers.py:686]() |
| `Transformers` | Text-only model wrapper | `generate()`, `generate_batch()`, `_prepare_model_inputs()`, `_decode_generation()` [outlines/models/transformers.py:198]() |
| `TransformersMultiModal` | Multimodal model wrapper (inherits from `Transformers`) | `_prepare_model_inputs()` (overridden) [outlines/models/transformers.py:603]() |
| `TransformersTypeAdapter` | Text input/output formatting | `format_input()`, `format_output_type()` [outlines/models/transformers.py:133]() |
| `TransformersMultiModalTypeAdapter` | Multimodal input/output formatting | `format_input()`, `_prepare_message()`, `_extract_assets_from_content()`, `_format_asset_for_template()` [outlines/models/transformers.py:415]() |
| `TransformerTokenizer` | HF tokenizer wrapper implementing Outlines protocol | `encode()`, `decode()`, `convert_token_to_string()` [outlines/models/transformers.py:69]() |

**Sources:** All files in [outlines/models/transformers.py]()

---

# Page: LlamaCpp Integration

# LlamaCpp Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/llamacpp.md](docs/features/models/llamacpp.md)
- [docs/guide/migration.md](docs/guide/migration.md)
- [outlines/models/llamacpp.py](outlines/models/llamacpp.py)
- [tests/models/test_llamacpp.py](tests/models/test_llamacpp.py)
- [tests/models/test_llamacpp_tokenizer.py](tests/models/test_llamacpp_tokenizer.py)
- [tests/models/test_transformers_tokenizer.py](tests/models/test_transformers_tokenizer.py)

</details>



## Purpose and Scope

The LlamaCpp integration provides support for running GGUF-format models locally using the `llama-cpp-python` library. This integration is a **steerable model** backend that provides direct access to model logits, enabling structured generation through constraint enforcement. It allows users to run quantized models on machines with limited compute resources while maintaining strict output formats.

**Sources:** [outlines/models/llamacpp.py:1-25](), [docs/features/models/llamacpp.md:5-7]()

---

## Architecture Overview

The LlamaCpp integration consists of three primary components that follow the standard model integration pattern in Outlines:

```mermaid
classDiagram
    class LlamaCpp {
        +Llama model
        +LlamaCppTokenizer tokenizer
        +LlamaCppTypeAdapter type_adapter
        +str tensor_library_name
        +generate(model_input, output_type) str
        +stream(model_input, output_type) Iterator
        +batch() NotImplementedError
    }
    
    class LlamaCppTokenizer {
        +tokenizer
        +Dict vocabulary
        +Set special_tokens
        +int eos_token_id
        +str eos_token
        +int pad_token_id
        +decode(token_ids) List[str]
        +encode(prompt, add_bos, special) Tuple
        +convert_token_to_string(token) str
    }
    
    class LlamaCppTypeAdapter {
        +bool has_chat_template
        +format_input(model_input)
        +format_str_input(str) str
        +format_chat_input(Chat) list
        +format_output_type(OutlinesLogitsProcessor) LogitsProcessorList
    }
    
    class Llama {
        <<llama_cpp>>
        +__call__()
        +create_chat_completion()
        +tokenizer()
    }
    
    LlamaCpp --> LlamaCppTokenizer : uses
    LlamaCpp --> LlamaCppTypeAdapter : uses
    LlamaCpp --> Llama : wraps
    
    LlamaCppTokenizer --> Llama : extracts vocabulary
```

**Sources:** [outlines/models/llamacpp.py:29-158](), [outlines/models/llamacpp.py:159-221](), [outlines/models/llamacpp.py:223-352]()

---

## Model Initialization

### Factory Function

The `from_llamacpp` function is the primary entry point for creating an Outlines-compatible model wrapper from a `llama_cpp.Llama` instance:

```python
from llama_cpp import Llama
import outlines

# Load GGUF model
llama_model = Llama.from_pretrained(
    repo_id="M4-ai/TinyMistral-248M-v2-Instruct-GGUF",
    filename="TinyMistral-248M-v2-Instruct.Q4_K_M.gguf"
)

# Wrap in Outlines
model = outlines.from_llamacpp(llama_model)
```

The factory function is defined at [outlines/models/llamacpp.py:353-370]() and allows toggling `chat_mode`. If `chat_mode` is `True` (default), string inputs are treated as user messages in a conversation.

### LlamaCpp Class

The `LlamaCpp` class [outlines/models/llamacpp.py:223-289]() is initialized with:

| Attribute | Type | Description |
|-----------|------|-------------|
| `model` | `llama_cpp.Llama` | The underlying llama-cpp-python model instance |
| `tokenizer` | `LlamaCppTokenizer` | Tokenizer extracted from the model |
| `type_adapter` | `LlamaCppTypeAdapter` | Adapter for input/output formatting |
| `tensor_library_name` | `str` | Always `"numpy"` for LlamaCpp |

**Sources:** [outlines/models/llamacpp.py:223-242](), [docs/features/models/llamacpp.md:16-34](), [tests/models/test_llamacpp.py:18-32]()

---

## LlamaCppTokenizer

### Vocabulary Extraction

The `LlamaCppTokenizer` [outlines/models/llamacpp.py:29-158]() extracts vocabulary information from the `Llama` model. It handles two different scenarios to ensure accuracy:

```mermaid
flowchart TD
    Init["LlamaCppTokenizer.__init__(model)"]
    CheckHF{"Has HF tokenizer<br/>attribute?"}
    UseHF["Use model.tokenizer_.hf_tokenizer<br/>- Get vocab via get_vocab()<br/>- Get EOS token directly"]
    UseLlama["Use llama_cpp C-API functions<br/>- llama_token_to_piece()<br/>- llama_model_get_vocab()<br/>- Iterate through n_vocab()"]
    BufferCheck{"Piece > 32 bytes?"}
    Retry["Retry with larger buffer"]
    BuildVocab["Build vocabulary dict<br/>Sort by token_id<br/>Set eos_token_id, pad_token_id"]
    
    Init --> CheckHF
    CheckHF -->|Yes| UseHF
    CheckHF -->|No| UseLlama
    UseLlama --> BufferCheck
    BufferCheck -->|Yes| Retry
    BufferCheck -->|No| BuildVocab
    Retry --> BuildVocab
    UseHF --> BuildVocab
```

The tokenizer checks for a HuggingFace tokenizer backend at [outlines/models/llamacpp.py:38-46]() before falling back to manual extraction via `llama_token_to_piece` at [outlines/models/llamacpp.py:47-80]().

### Key Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `encode` | `(prompt: str, add_bos: bool, special: bool) -> Tuple[List[int], List[int]]` | Tokenizes prompt; returns token IDs and a 1-filled attention mask [outlines/models/llamacpp.py:94-114]() |
| `decode` | `(token_ids: List[int]) -> List[str]` | Detokenizes token IDs to strings [outlines/models/llamacpp.py:90-92]() |
| `convert_token_to_string` | `(token: str) -> str` | Handles specific token formatting, including `SPIECE_UNDERLINE` [outlines/models/llamacpp.py:116-127]() |

**Sources:** [outlines/models/llamacpp.py:90-127](), [tests/models/test_llamacpp_tokenizer.py:80-97]()

---

## LlamaCppTypeAdapter

The `LlamaCppTypeAdapter` [outlines/models/llamacpp.py:159-221]() implements the adapter pattern to convert between Outlines types and the llama-cpp-python API.

### Input Formatting

The adapter uses `singledispatchmethod` to format inputs based on the `has_chat_template` status:

- **String Input**: If `has_chat_template` is True, it wraps the string in a user message list `[{"role": "user", "content": model_input}]`. Otherwise, it returns the raw string [outlines/models/llamacpp.py:197-201]().
- **Chat Input**: Validates that all messages are text-based (no vision support) and returns the list of messages [outlines/models/llamacpp.py:203-214]().

### Output Type Formatting

The `format_output_type` method [outlines/models/llamacpp.py:216-221]() converts an `OutlinesLogitsProcessor` into llama-cpp-python's `LogitsProcessorList`:

```python
def format_output_type(self, output_type: Optional[OutlinesLogitsProcessor] = None):
    from llama_cpp import LogitsProcessorList
    if output_type is not None:
        return LogitsProcessorList([output_type])
    return None
```

**Sources:** [outlines/models/llamacpp.py:159-221](), [tests/models/test_llamacpp.py:29-30]()

---

## Generation Flow

### Standard Generation

The `generate` method [outlines/models/llamacpp.py:244-288]() handles non-streaming text generation:

```mermaid
sequenceDiagram
    participant User
    participant LlamaCpp
    participant TypeAdapter
    participant Llama as "llama_cpp.Llama"
    
    User->>LlamaCpp: generate(model_input, output_type)
    LlamaCpp->>TypeAdapter: format_input(model_input)
    TypeAdapter-->>LlamaCpp: formatted_input (str or list)
    LlamaCpp->>TypeAdapter: format_output_type(output_type)
    TypeAdapter-->>LlamaCpp: LogitsProcessorList or None
    
    alt formatted_input is list
        LlamaCpp->>Llama: create_chat_completion(messages, logits_processor)
        Llama-->>LlamaCpp: completion dict
        LlamaCpp->>LlamaCpp: Extract choices[0]["message"]["content"]
    else formatted_input is str
        LlamaCpp->>Llama: __call__(prompt, logits_processor)
        Llama-->>LlamaCpp: completion dict
        LlamaCpp->>LlamaCpp: Extract choices[0]["text"]
    end
    
    LlamaCpp->>Llama: reset()
    LlamaCpp-->>User: generated text
```

### Streaming Generation

The `stream` method [outlines/models/llamacpp.py:298-352]() yields tokens incrementally. It passes `stream=True` to the underlying API and yields text chunks as they arrive. Crucially, it only calls `model.reset()` after the iteration is complete or interrupted [outlines/models/llamacpp.py:348-352]().

**Sources:** [outlines/models/llamacpp.py:244-288](), [outlines/models/llamacpp.py:298-352](), [tests/models/test_llamacpp.py:85-101]()

---

## Constraints and Limitations

### Supported Structured Generation

| Feature | Supported | Example Output Type |
|---------|-----------|---------------------|
| **Regex** | ✓ | `Regex(r"\d{3}")` |
| **JSON** | ✓ | `PydanticModel` |
| **Choices** | ✓ | `Enum` or `Literal` |
| **CFG** | ✓* | `CFG(ebnf_grammar)` |

*Note: Context-free grammars (CFG) are supported via the default backend, but using `backend="outlines_core"` with CFG will raise a `NotImplementedError` [tests/models/test_llamacpp.py:133-143]().

### Integration Constraints

1.  **No Batch Support**: The `batch` method raises `NotImplementedError` because the `llama-cpp-python` tokenizer does not support batch tokenization [outlines/models/llamacpp.py:290-296](), [outlines/models/llamacpp.py:101-103]().
2.  **No Multimodal Support**: Attempting to pass `Chat` messages with non-string content (e.g., images) raises a `ValueError` [outlines/models/llamacpp.py:204-209]().
3.  **Serialization**: The tokenizer cannot be unpickled because it requires a reference to a live C++ model object [outlines/models/llamacpp.py:155-156]().

**Sources:** [outlines/models/llamacpp.py:290-296](), [outlines/models/llamacpp.py:204-209](), [tests/models/test_llamacpp.py:231-235]()

---

# Page: MLXLM Integration

# MLXLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/mlxlm.md](docs/features/models/mlxlm.md)
- [outlines/models/mlxlm.py](outlines/models/mlxlm.py)
- [tests/models/test_mlxlm.py](tests/models/test_mlxlm.py)

</details>



## Purpose and Scope

This document describes the MLX integration for running language models on Apple Silicon using the `mlx_lm` library. The MLXLM integration is a **steerable model** backend that provides direct logits control for structured generation on macOS devices with Apple Silicon (M1, M2, M3, M4 chips).

For other local model backends, see [Transformers Integration](#2.2.1) and [LlamaCpp Integration](#2.2.2). For information about multimodal capabilities, see [Vision and Multimodal Models](#2.4) (note: MLXLM does not support multimodal inputs).

**Sources:** [outlines/models/mlxlm.py:1-266]()

## Overview

The MLXLM integration wraps the `mlx_lm` library to provide Outlines' structured generation capabilities on Apple Silicon. MLX is Apple's machine learning framework optimized for unified memory architecture, making it particularly efficient for local inference on Mac devices.

Key characteristics:
- **Platform**: Apple Silicon only (M1/M2/M3/M4 chips) [tests/models/test_mlxlm.py:28]()
- **Model Access**: Steerable (direct logits control) [outlines/models/mlxlm.py:10-11]()
- **Constraint Support**: JSON Schema, Regex, CFG, Enum/Literal [tests/models/test_mlxlm.py:88-110]()
- **Input Types**: String and Chat (no multimodal) [outlines/models/mlxlm.py:41-61]()
- **Generation Modes**: Single, batch (unconstrained only), streaming [outlines/models/mlxlm.py:125-245]()
- **Backend**: Uses OutlinesCore for constraint enforcement via `OutlinesLogitsProcessor` [outlines/models/mlxlm.py:10-11]()

**Sources:** [outlines/models/mlxlm.py:1-16](), [outlines/models/mlxlm.py:86-116](), [docs/features/models/mlxlm.md:7-13]()

## Architecture and Components

### Component Diagram

```mermaid
graph TB
    User["User Code"]
    Generator["outlines.Generator"]
    
    subgraph "MLXLM Integration"
        MLXLM["MLXLM<br/>[outlines/models/mlxlm.py]"]
        MLXLMTypeAdapter["MLXLMTypeAdapter<br/>[format_input, format_output_type]"]
        TransformerTokenizer["TransformerTokenizer<br/>[outlines/models/transformers.py]"]
    end
    
    subgraph "MLX Library Components"
        MLXModel["nn.Module<br/>[mlx_lm model]"]
        MLXTokenizer["PreTrainedTokenizer<br/>[mlx_lm tokenizer]"]
        MLXGenerate["mlx_lm.generate"]
        MLXBatchGenerate["mlx_lm.batch_generate"]
        MLXStreamGenerate["mlx_lm.stream_generate"]
    end
    
    subgraph "Constraint Enforcement"
        OutlinesLogitsProcessor["OutlinesLogitsProcessor<br/>[outlines/processors/__init__.py]"]
        Backend["OutlinesCore Backend"]
    end
    
    User --> Generator
    Generator --> MLXLM
    MLXLM --> MLXLMTypeAdapter
    MLXLM --> TransformerTokenizer
    MLXLM --> MLXModel
    MLXLM --> MLXTokenizer
    
    MLXLM --> MLXGenerate
    MLXLM --> MLXBatchGenerate
    MLXLM --> MLXStreamGenerate
    
    MLXLMTypeAdapter --> OutlinesLogitsProcessor
    Backend --> OutlinesLogitsProcessor
    
    MLXGenerate --> OutlinesLogitsProcessor
    MLXStreamGenerate --> OutlinesLogitsProcessor
```

**Sources:** [outlines/models/mlxlm.py:19-25](), [outlines/models/mlxlm.py:90-123](), [outlines/models/mlxlm.py:149-236]()

### Class Structure

The MLXLM integration consists of three primary classes:

| Class | Purpose | Key Methods/Attributes |
|-------|---------|----------------------|
| `MLXLM` | Model wrapper for mlx_lm models | `generate()`, `generate_batch()`, `generate_stream()` |
| `MLXLMTypeAdapter` | Type adapter for input/output formatting | `format_input()`, `format_output_type()` |
| `TransformerTokenizer` | Tokenizer wrapper for constraint enforcement | `encode()`, `decode()`, `vocabulary` |

**Sources:** [outlines/models/mlxlm.py:19-88](), [outlines/models/mlxlm.py:90-245](), [outlines/models/transformers.py:1-150]()

## Model Initialization

### Using the Factory Function

The `from_mlxlm()` factory function creates an `MLXLM` instance from an mlx_lm model and tokenizer:

```python
from_mlxlm(model: nn.Module, tokenizer: PreTrainedTokenizer) -> MLXLM
```

This function is defined at [outlines/models/mlxlm.py:247-265]() and wraps the `MLXLM` constructor.

### MLXLM Class Initialization

The `MLXLM` class constructor at [outlines/models/mlxlm.py:100-123]() performs the following setup:

1. **Stores the mlx_lm model**: `self.model = model` [outlines/models/mlxlm.py:115]()
2. **Stores the mlx_lm tokenizer**: `self.mlx_tokenizer = tokenizer` (used by mlx-lm's generate functions) [outlines/models/mlxlm.py:117]()
3. **Creates a TransformerTokenizer**: `self.tokenizer = TransformerTokenizer(tokenizer._tokenizer)` (used by logits processors) [outlines/models/mlxlm.py:119]()
4. **Creates the type adapter**: `self.type_adapter = MLXLMTypeAdapter(tokenizer=tokenizer, has_chat_template=...)` [outlines/models/mlxlm.py:120-123]()
5. **Sets tensor library name**: `self.tensor_library_name = "mlx"` [outlines/models/mlxlm.py:98]()

The dual tokenizer setup is necessary because `mlx_tokenizer` is required by mlx-lm's native generation functions, while `tokenizer` (TransformerTokenizer) is required by Outlines' logits processors for vocabulary mapping.

**Sources:** [outlines/models/mlxlm.py:90-123](), [tests/models/test_mlxlm.py:29-39]()

## Input Type Adaptation

### Type Adapter Flow

```mermaid
graph LR
    subgraph "Input Types"
        StrInput["str"]
        ChatInput["Chat"]
        InvalidInput["list/other"]
    end
    
    subgraph "MLXLMTypeAdapter"
        FormatInput["format_input()"]
        FormatStr["format_str_input()"]
        FormatChat["format_chat_input()"]
    end
    
    subgraph "Output"
        FormattedStr["str (template applied if has_chat_template)"]
        FormattedChat["str (chat template applied)"]
        Error["NotImplementedError"]
    end
    
    StrInput --> FormatInput
    ChatInput --> FormatInput
    InvalidInput --> FormatInput
    
    FormatInput --> FormatStr
    FormatInput --> FormatChat
    
    FormatStr --> FormattedStr
    FormatChat --> FormattedChat
    FormatInput --> Error
```

**Sources:** [outlines/models/mlxlm.py:26-67]()

### Supported Input Types

The `MLXLMTypeAdapter` class at [outlines/models/mlxlm.py:19-88]() uses `singledispatchmethod` to handle different input types:

#### String Input
- **Format**: Plain text string
- **Processing**: If `has_chat_template` is true, it wraps the string in a user message and applies the chat template. Otherwise, it returns the string unchanged.
- **Implementation**: [outlines/models/mlxlm.py:46-50]()

#### Chat Input
- **Format**: `Chat` object with messages [outlines/inputs.py:1-50]()
- **Processing**: 
  1. Validates that all message content is string (no multimodal) [outlines/models/mlxlm.py:54-61]()
  2. Applies tokenizer's chat template via `apply_chat_template` [outlines/models/mlxlm.py:63-67]()
  3. Sets `add_generation_prompt=True` [outlines/models/mlxlm.py:66]()
- **Validation**: Raises `ValueError` if any message content is not a string [outlines/models/mlxlm.py:58-61]()

#### Invalid Input Types
Any input type other than `str` or `Chat` raises a `NotImplementedError` with message: "The input type {type} is not available with mlx-lm. The available types are `str` and `Chat`." [outlines/models/mlxlm.py:41-44]()

**Sources:** [outlines/models/mlxlm.py:19-67](), [tests/models/test_mlxlm.py:69-71]()

## Output Type Adaptation

### Logits Processor Conversion

The `format_output_type()` method at [outlines/models/mlxlm.py:69-87]() converts Outlines' constraint types into the format expected by mlx-lm:

```python
def format_output_type(
    self, output_type: Optional[OutlinesLogitsProcessor] = None,
) -> Optional[List[OutlinesLogitsProcessor]]:
```

**Behavior**:
- If `output_type` is `None`: Returns `None` (unconstrained generation) [outlines/models/mlxlm.py:85-86]()
- If `output_type` is an `OutlinesLogitsProcessor`: Wraps it in a list `[output_type]` [outlines/models/mlxlm.py:87]()

The mlx-lm library expects logits processors to be passed as a list to its `logits_processors` parameter.

**Sources:** [outlines/models/mlxlm.py:69-87](), [outlines/models/mlxlm.py:155]()

## Generation Methods

### Generation Method Comparison

| Method | Input | Output Type Support | Batching | Streaming | Implementation |
|--------|-------|-------------------|----------|-----------|----------------|
| `generate()` | Single prompt | ✓ Yes | ✗ No | ✗ No | [125-157]() |
| `generate_batch()` | List of prompts | ✗ No | ✓ Yes | ✗ No | [159-216]() |
| `generate_stream()` | Single prompt | ✓ Yes | ✗ No | ✓ Yes | [218-245]() |

**Sources:** [outlines/models/mlxlm.py:125-245]()

### Single Generation

The `generate()` method at [outlines/models/mlxlm.py:125-157]() provides standard text generation:

**Process**:
1. Formats input using `self.type_adapter.format_input(model_input)` [outlines/models/mlxlm.py:154]()
2. Formats output type using `self.type_adapter.format_output_type(output_type)` [outlines/models/mlxlm.py:155]()
3. Calls `mlx_lm.generate()` with the model, tokenizer, and formatted parameters [outlines/models/mlxlm.py:151-157]()
4. Returns the generated string.

**Sources:** [outlines/models/mlxlm.py:125-157]()

### Batch Generation

The `generate_batch()` method at [outlines/models/mlxlm.py:159-216]() generates multiple outputs in parallel:

**Process**:
1. **Checks for output_type**: Raises `NotImplementedError` if provided [outlines/models/mlxlm.py:186-189]()
2. Formats each input in the list [outlines/models/mlxlm.py:191]()
3. Tokenizes each prompt with special token handling [outlines/models/mlxlm.py:202-207]()
4. Calls `mlx_lm.batch_generate()` with tokenized inputs [outlines/models/mlxlm.py:209-214]()
5. Returns `response.texts` [outlines/models/mlxlm.py:216]()

**Special token handling** [outlines/models/mlxlm.py:195-201]():
- Determines if BOS token should be added based on whether the prompt already starts with it.
- Uses `add_special_tokens` flag during tokenization.

**Limitation**: Does not support constrained generation. This is a limitation of the underlying `mlx_lm.batch_generate` function.

**Sources:** [outlines/models/mlxlm.py:159-216](), [tests/models/test_mlxlm.py:133-142]()

### Streaming Generation

The `generate_stream()` method at [outlines/models/mlxlm.py:218-245]() provides token-by-token streaming:

**Process**:
1. Formats input and output type [outlines/models/mlxlm.py:240-241]()
2. Calls `mlx_lm.stream_generate()` which returns a generator [outlines/models/mlxlm.py:236-242]()
3. Yields `gen_response.text` for each generated token [outlines/models/mlxlm.py:244-245]()

**Sources:** [outlines/models/mlxlm.py:218-245](), [tests/models/test_mlxlm.py:113-119]()

## Structured Generation Support

### Constraint Type Support

The MLXLM integration supports all major constraint types through the OutlinesCore backend:

| Constraint Type | Support | Example | Test Reference |
|----------------|---------|---------|----------------|
| JSON Schema | ✓ Full | Pydantic models, TypedDict | [test_mlxlm.py:95-101]() |
| Regex | ✓ Full | Pattern matching | [test_mlxlm.py:88-92]() |
| CFG | ✓ Full | Context-free grammars | [docs/features/models/mlxlm.md:195-230]() |
| Enum/Literal | ✓ Full | Multiple choice | [test_mlxlm.py:104-111]() |
| Simple Types | ✓ Full | int, float, bool | [docs/features/models/mlxlm.md:123-137]() |

**Sources:** [tests/models/test_mlxlm.py:88-111](), [docs/features/models/mlxlm.md:119-230]()

### Constraint Enforcement Flow

```mermaid
sequenceDiagram
    participant User
    participant MLXLM
    participant TypeAdapter["MLXLMTypeAdapter"]
    participant MLXGenerate["mlx_lm.generate"]
    participant LogitsProcessor["OutlinesLogitsProcessor"]
    
    User->>MLXLM: generate(prompt, output_type)
    MLXLM->>TypeAdapter: format_input(prompt)
    TypeAdapter-->>MLXLM: formatted_prompt
    
    MLXLM->>TypeAdapter: format_output_type(output_type)
    TypeAdapter-->>MLXLM: [logits_processor]
    
    MLXLM->>MLXGenerate: generate(model, tokenizer, prompt, logits_processors)
    
    loop "Each Token"
        MLXGenerate->>LogitsProcessor: process_logits(input_ids, logits)
        LogitsProcessor-->>MLXGenerate: constrained_logits
    end
    
    MLXGenerate-->>MLXLM: generated_text
    MLXLM-->>User: generated_text
```

**Sources:** [outlines/models/mlxlm.py:125-157](), [outlines/models/mlxlm.py:19-88]()

## Limitations and Constraints

### Platform Requirements

- **Apple Silicon Only**: Requires macOS with M1/M2/M3/M4 chips.
- **MLX Metal Support**: Requires `mlx.core.metal.is_available()` to return `True`.
- Tests are skipped when MLX is not available: [tests/models/test_mlxlm.py:28]()

**Sources:** [tests/models/test_mlxlm.py:16-28](), [docs/features/models/mlxlm.md:9-13]()

### Input Limitations

| Feature | Support | Error Message |
|---------|---------|---------------|
| String input | ✓ Supported | - |
| Chat input | ✓ Supported | - |
| Multimodal (images) | ✗ Not supported | "mlx-lm does not support multi-modal messages." |
| List input | ✗ Not supported | "The input type {type} is not available with mlx-lm." |

**Multimodal Validation**: [outlines/models/mlxlm.py:54-61]() checks that all message content is a string and raises `ValueError` if any non-string content is found.

**Sources:** [outlines/models/mlxlm.py:41-61](), [tests/models/test_mlxlm.py:69-71]()

### Generation Limitations

1. **No Batch Constrained Generation**
   - `generate_batch()` raises `NotImplementedError` if `output_type` is provided [outlines/models/mlxlm.py:186-189]().
   - Test: [tests/models/test_mlxlm.py:134-142]().

2. **Backend Selection**
   - Uses the `mlx` tensor library adapter [outlines/models/mlxlm.py:98]().
   - Logits processing is integrated directly into the `mlx_lm` generation loop via the `logits_processors` parameter [outlines/models/mlxlm.py:155]().

**Sources:** [outlines/models/mlxlm.py:98](), [outlines/models/mlxlm.py:155](), [outlines/models/mlxlm.py:186-189]()

---

# Page: Inference Server Integrations

# Inference Server Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/sglang.md](docs/features/models/sglang.md)
- [docs/features/models/tgi.md](docs/features/models/tgi.md)
- [docs/features/models/vllm.md](docs/features/models/vllm.md)
- [docs/features/models/vllm_offline.md](docs/features/models/vllm_offline.md)
- [outlines/models/sglang.py](outlines/models/sglang.py)
- [outlines/models/tgi.py](outlines/models/tgi.py)
- [outlines/models/vllm.py](outlines/models/vllm.py)
- [outlines/models/vllm_offline.py](outlines/models/vllm_offline.py)
- [tests/models/test_sglang.py](tests/models/test_sglang.py)
- [tests/models/test_sglang_type_adapter.py](tests/models/test_sglang_type_adapter.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)
- [tests/models/test_vllm_offline.py](tests/models/test_vllm_offline.py)
- [tests/models/test_vllm_type_adapter.py](tests/models/test_vllm_type_adapter.py)

</details>



## Purpose and Scope

This document covers integrations with high-performance inference servers that handle structured generation server-side. Unlike local model backends where Outlines performs logits masking on the client, these integrations delegate constraint enforcement to the server's own guided decoding engines. This category includes **vLLM**, **SGLang**, and **TGI**.

This page provides a high-level overview of the server-side architecture and links to detailed documentation for each specific integration.

## Server vs. Offline Distinction

Outlines distinguishes between two modes of operation for high-performance engines like vLLM:

1.  **Server Mode**: Outlines acts as a client communicating via HTTP (usually through an OpenAI-compatible API) to a separate running process. Constraint parameters are passed in the request body (e.g., `extra_body`).
2.  **Offline Mode**: Outlines imports the engine as a library (e.g., `import vllm`) and runs inference within the same process. This bypasses the HTTP layer and allows direct interaction with the engine's internal classes like `vllm.LLM`.

| Integration | Mode | Primary Class | Communication |
| :--- | :--- | :--- | :--- |
| **vLLM Server** | Server | `VLLM` / `AsyncVLLM` | OpenAI-compatible API |
| **vLLM Offline** | Offline | `VLLMOffline` | Direct Python API calls |
| **SGLang** | Server | `SGLang` / `AsyncSGLang` | OpenAI-compatible API |
| **TGI** | Server | `TGI` / `AsyncTGI` | HuggingFace Inference Client |

Sources: [outlines/models/vllm.py:68-207](), [outlines/models/vllm_offline.py:99-191](), [outlines/models/sglang.py:82-150](), [outlines/models/tgi.py:88-140]()

## Architecture and Type Adaptation

Inference server integrations rely on the `ModelTypeAdapter` pattern to bridge Outlines' high-level type system with the specific JSON parameters required by each server's guided decoding API.

### Integration Hierarchy

```mermaid
graph TD
    subgraph "Outlines Core"
        Model["Model (Base Class)"]
        TypeAdapter["ModelTypeAdapter (Protocol)"]
    end

    subgraph "Server Adapters"
        VLLMAdapter["VLLMTypeAdapter"]
        SGLangAdapter["SGLangTypeAdapter"]
        TGIAdapter["TGITypeAdapter"]
    end

    subgraph "Model Implementations"
        VLLMServer["VLLM / AsyncVLLM"]
        SGLangServer["SGLang / AsyncSGLang"]
        TGIServer["TGI / AsyncTGI"]
    end

    Model --> VLLMServer
    Model --> SGLangServer
    Model --> TGIServer

    VLLMServer --> VLLMAdapter
    SGLangServer --> SGLangAdapter
    TGIServer --> TGIAdapter

    VLLMAdapter -.->|"implements"| TypeAdapter
    SGLangAdapter -.->|"implements"| TypeAdapter
    TGIAdapter -.->|"implements"| TypeAdapter
```

**Diagram: Server Integration Architecture** - How server-specific implementations utilize custom adapters to satisfy the `Model` interface.

Sources: [outlines/models/vllm.py:17-66](), [outlines/models/sglang.py:25-80](), [outlines/models/tgi.py:23-86]()

### Request Flow for Structured Generation

When a user provides an `output_type` (like a Pydantic model or Regex), the integration performs the following steps:

1.  **Term Conversion**: The `output_type` is converted to an Outlines Term (e.g., `JsonSchema`) via `python_types_to_terms`.
2.  **API Mapping**: The adapter maps this Term to the server's specific API fields (e.g., vLLM's `guided_json` or TGI's `grammar`).
3.  **Request Dispatch**: The wrapper sends the request to the server, which handles the token-by-token constraint enforcement.

```mermaid
sequenceDiagram
    participant U as User
    participant W as Wrapper (VLLM/SGLang/TGI)
    participant A as TypeAdapter
    participant S as Remote Server
    
    U->>W: generate(prompt, output_type=Character)
    W->>A: format_output_type(Character)
    A->>A: python_types_to_terms()
    A-->>W: { "guided_json": { ...schema... } }
    W->>S: POST /completions (with guided_json)
    S->>S: Server-side Logits Masking
    S-->>W: { "choices": [...] }
    W-->>U: "{"name": "Evelyn", ...}"
```

**Diagram: Structured Generation Request Flow** - Bridging Python types to remote server parameters.

Sources: [outlines/models/vllm.py:39-65](), [outlines/models/sglang.py:47-79](), [outlines/models/tgi.py:50-85]()

## Supported Integrations

### vLLM Integration
Outlines provides a comprehensive integration with vLLM, supporting both server-side API calls and direct offline inference. It supports JSON schemas, Regex, and CFG constraints.
For details, see [vLLM Integration](#2.3.1).

### SGLang Integration
The SGLang integration supports high-speed inference with structured output. Note that SGLang expects EBNF format for context-free grammars rather than the Lark format used natively by Outlines.
For details, see [SGLang and TGI Integrations](#2.3.2).

### TGI Integration
The Text Generation Inference (TGI) integration uses the `huggingface_hub` client. It supports JSON and Regex constraints but does not currently support Outlines CFG-based structured outputs.
For details, see [SGLang and TGI Integrations](#2.3.2).

## Feature Comparison

| Feature | vLLM (Server) | vLLM (Offline) | SGLang | TGI |
| :--- | :--- | :--- | :--- | :--- |
| **Sync/Async** | Both | Sync Only | Both | Both |
| **JSON Schema** | Supported | Supported | Supported | Supported |
| **Regex** | Supported | Supported | Supported | Supported |
| **CFG (Grammar)** | Supported | Supported | EBNF Only | Not Supported |
| **Streaming** | Supported | Not Supported | Supported | Supported |
| **Batching** | Not Supported | Supported | Not Supported | Not Supported |
| **Vision** | Supported | Not Supported | Supported | Not Supported |

Sources: [outlines/models/vllm.py:139-145](), [outlines/models/vllm_offline.py:155-161](), [outlines/models/sglang.py:152-160](), [outlines/models/tgi.py:142-148](), [docs/features/models/vllm.md:68-102](), [docs/features/models/sglang.md:69-100]()

## Sources:
- [outlines/models/vllm.py:1-379]()
- [outlines/models/vllm_offline.py:1-210]()
- [outlines/models/sglang.py:1-218]()
- [outlines/models/tgi.py:1-246]()
- [docs/features/models/vllm.md:1-163]()
- [docs/features/models/vllm_offline.md:1-210]()
- [docs/features/models/sglang.md:1-230]()
- [docs/features/models/tgi.md:1-216]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/sglang.md](docs/features/models/sglang.md)
- [docs/features/models/tgi.md](docs/features/models/tgi.md)
- [docs/features/models/vllm.md](docs/features/models/vllm.md)
- [docs/features/models/vllm_offline.md](docs/features/models/vllm_offline.md)
- [outlines/models/vllm.py](outlines/models/vllm.py)
- [outlines/models/vllm_offline.py](outlines/models/vllm_offline.py)
- [tests/models/test_llamacpp_type_adapter.py](tests/models/test_llamacpp_type_adapter.py)
- [tests/models/test_mlxlm_type_adapter.py](tests/models/test_mlxlm_type_adapter.py)
- [tests/models/test_transformers_type_adapter.py](tests/models/test_transformers_type_adapter.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)
- [tests/models/test_vllm_offline.py](tests/models/test_vllm_offline.py)
- [tests/models/test_vllm_offline_type_adapter.py](tests/models/test_vllm_offline_type_adapter.py)
- [tests/models/test_vllm_type_adapter.py](tests/models/test_vllm_type_adapter.py)

</details>



This document describes how to deploy and use Outlines with vLLM. vLLM is a high-throughput inference server that provides an OpenAI-compatible API with server-side structured generation capabilities. This integration allows you to leverage vLLM's optimized inference while using Outlines' unified interface for structured generation.

Outlines supports vLLM in two distinct modes:
1. **Server Mode**: Communicating with a remote or local vLLM server via the OpenAI-compatible API using the `VLLM` or `AsyncVLLM` classes.
2. **Offline Mode**: Running vLLM directly within the same Python process as a library using the `VLLMOffline` class.

---

## Overview

The vLLM integration acts as a bridge between Outlines' constraint system and vLLM's internal guided decoding mechanisms. In server mode, Outlines translates constraint specifications into API parameters. In offline mode, it interacts directly with vLLM's `SamplingParams` and `LLM` engine.

**Sources**: [outlines/models/vllm.py:1-14](), [outlines/models/vllm_offline.py:1-16](), [docs/features/models/vllm.md:1-23]()

---

## System Architecture

### Component Data Flow

```mermaid
graph TB
    subgraph "Outlines Client Space"
        UserCode["User Code"]
        VLLMModel["VLLM / AsyncVLLM"]
        OfflineModel["VLLMOffline"]
        TypeAdapter["VLLMTypeAdapter /<br/>VLLMOfflineTypeAdapter"]
    end
    
    subgraph "vLLM Entity Space"
        VLLMServer["vLLM Server<br/>(OpenAI API)"]
        VLLMLibrary["vLLM Library<br/>(vllm.LLM)"]
        SamplingParams["vllm.SamplingParams"]
        StructuredParams["StructuredOutputsParams"]
    end
    
    UserCode --> VLLMModel
    UserCode --> OfflineModel
    
    VLLMModel --> TypeAdapter
    OfflineModel --> TypeAdapter
    
    TypeAdapter -- "extra_body" --> VLLMServer
    TypeAdapter -- "guided_decoding" --> SamplingParams
    SamplingParams --> StructuredParams
    StructuredParams --> VLLMLibrary
```

**Sources**: [outlines/models/vllm.py:17-66](), [outlines/models/vllm_offline.py:19-98](), [outlines/models/vllm_offline.py:120-140]()

### Class Hierarchy

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +generate()
        +generate_batch()
        +generate_stream()
    }
    
    class VLLM {
        -OpenAI client
        -VLLMTypeAdapter type_adapter
        +generate()
        +generate_stream()
    }
    
    class AsyncVLLM {
        -AsyncOpenAI client
        +generate()
        +generate_stream()
    }
    
    class VLLMOffline {
        -vllm.LLM model
        -VLLMOfflineTypeAdapter type_adapter
        +generate()
        +generate_batch()
        +generate_stream()
    }
    
    Model <|-- VLLM
    Model <|-- VLLMOffline
    AsyncModel <|-- AsyncVLLM
```

**Sources**: [outlines/models/vllm.py:68-207](), [outlines/models/vllm.py:209-346](), [outlines/models/vllm_offline.py:99-236]()

---

## vLLM Server Mode (VLLM / AsyncVLLM)

In server mode, Outlines wraps the `openai.OpenAI` or `openai.AsyncOpenAI` client. It maps Outlines terms to vLLM's `extra_body` parameters.

### Request Parameter Mapping

The `VLLMTypeAdapter.format_output_type` method performs the following mapping:

| Outlines Type | vLLM API Parameter | File:Line |
| :--- | :--- | :--- |
| `CFG` | `guided_grammar` | [outlines/models/vllm.py:58]() |
| `JsonSchema` | `guided_json` | [outlines/models/vllm.py:60]() |
| `Regex` | `guided_regex` | [outlines/models/vllm.py:65]() |
| `whitespace_pattern` | `whitespace_pattern` | [outlines/models/vllm.py:62]() |

### Implementation Details
- **Input Formatting**: Delegates to `OpenAITypeAdapter` to ensure compatibility with OpenAI message formats [outlines/models/vllm.py:20-37]().
- **Refusal Handling**: The `generate` method explicitly checks the `message.refusal` field from the server response and raises a `ValueError` if the model refuses the request [outlines/models/vllm.py:126-132]().
- **Streaming**: Implemented via `chat.completions.create(stream=True)` [outlines/models/vllm.py:176-178]().

**Sources**: [outlines/models/vllm.py:17-66](), [outlines/models/vllm.py:93-137]()

---

## vLLM Offline Mode (VLLMOffline)

The `VLLMOffline` class allows running vLLM without a separate server. It requires the `vllm` library to be installed locally.

### Data Flow for Offline Generation

```mermaid
sequenceDiagram
    participant User
    participant Model as VLLMOffline
    participant Adapter as VLLMOfflineTypeAdapter
    participant vLLM as vllm.LLM
    
    User->>Model: generate(input, output_type, sampling_params)
    Model->>Adapter: format_output_type(output_type)
    Adapter-->>Model: guided_decoding_dict
    Model->>Model: _build_generation_args()
    Note over Model: Creates vllm.SamplingParams<br/>with StructuredOutputsParams
    Model->>vLLM: chat() or generate()
    vLLM-->>Model: RequestOutput
    Model-->>User: generated text
```

**Sources**: [outlines/models/vllm_offline.py:120-140](), [outlines/models/vllm_offline.py:142-191]()

### Offline Input Handling
The `VLLMOfflineTypeAdapter` uses a `singledispatchmethod` for `format_input` [outlines/models/vllm_offline.py:25-26]():
- **`str`**: If the model has a chat template, it wraps the string in a user message; otherwise, it returns the raw string [outlines/models/vllm_offline.py:41-48]().
- **`Chat`**: Converts the `Chat` object to a list of messages. Note that multi-modal assets are currently **not supported** in offline mode [outlines/models/vllm_offline.py:50-62]().

### Batching and Streaming
- **Batching**: Supported via `generate_batch`. It takes a list of prompts and returns a list of completions [outlines/models/vllm_offline.py:193-231]().
- **Streaming**: Currently **not implemented** in offline mode and will raise a `NotImplementedError` [outlines/models/vllm_offline.py:233-236]().

**Sources**: [outlines/models/vllm_offline.py:19-62](), [outlines/models/vllm_offline.py:193-236]()

---

## Structured Generation Parameters

Both modes support passing additional inference parameters to vLLM.

### Server Mode Kwargs
In server mode, any keyword arguments passed to `generate` or `stream` are forwarded to the OpenAI client's `create` method [outlines/models/vllm.py:124](). Common parameters include `max_tokens`, `temperature`, and `top_p`.

### Offline SamplingParams
In offline mode, you can pass a `vllm.SamplingParams` object. Outlines will automatically inject the structured generation constraints into this object [outlines/models/vllm_offline.py:129-140]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `sampling_params` | `vllm.SamplingParams` | Standard vLLM sampling settings |
| `output_type` | `Any` | Outlines type or Term for structured output |
| `use_tqdm` | `bool` | Whether to show progress bar (offline only) |

**Sources**: [outlines/models/vllm.py:184-206](), [outlines/models/vllm_offline.py:120-140](), [docs/features/models/vllm_offline.md:133-210]()

---

## Guided Decoding Backends

vLLM supports multiple backends for structured generation. When using Outlines with vLLM, you can specify the backend in the server configuration or via `extra_body`.

- **Outlines**: The default backend for many vLLM versions.
- **XGrammar**: Optimized for high-speed JSON and grammar-based decoding.
- **LM-Format-Enforcer**: Alternative regex and JSON backend.

To select a backend in server mode:
```python
model.generate(prompt, output_type=MySchema, extra_body={"guided_decoding_backend": "outlines"})
```

**Sources**: [docs/features/models/vllm.md:369-373](), [docs/features/models/vllm_offline.md:35-38]()

---

# Page: SGLang and TGI Integrations

# SGLang and TGI Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/sglang.md](docs/features/models/sglang.md)
- [docs/features/models/tgi.md](docs/features/models/tgi.md)
- [docs/features/models/vllm.md](docs/features/models/vllm.md)
- [outlines/models/sglang.py](outlines/models/sglang.py)
- [outlines/models/tgi.py](outlines/models/tgi.py)
- [tests/models/test_sglang.py](tests/models/test_sglang.py)
- [tests/models/test_sglang_type_adapter.py](tests/models/test_sglang_type_adapter.py)
- [tests/models/test_tgi.py](tests/models/test_tgi.py)
- [tests/models/test_tgi_model_adapter.py](tests/models/test_tgi_model_adapter.py)
- [tests/models/test_vllm_type_adapter.py](tests/models/test_vllm_type_adapter.py)

</details>



This page documents the integration between Outlines and two high-performance inference servers: **SGLang** and HuggingFace **Text Generation Inference (TGI)**. These integrations allow users to leverage the structured generation capabilities of Outlines while utilizing the throughput and optimization features of remote inference servers.

## Overview

The Outlines integration with SGLang and TGI follows a consistent pattern: a thin wrapper around the server's native client that translates Outlines' structured generation definitions into the specific format required by the server's backend. Both integrations support synchronous and asynchronous operations and utilize the `ModelTypeAdapter` pattern to handle input/output transformations [outlines/models/sglang.py:25-26](), [outlines/models/tgi.py:23-24]().

### Data Flow and Architecture

The following diagram illustrates how Outlines bridges the gap between Python types and the specific API payloads for SGLang and TGI.

**Structured Generation Request Flow**

```mermaid
graph TD
    User["User Code"] -- "calls model(prompt, output_type)" --> Wrapper["SGLang/TGI Model Wrapper"]
    Wrapper -- "delegates to" --> Adapter["TypeAdapter (SGLangTypeAdapter / TGITypeAdapter)"]
    
    subgraph "Transformation Logic"
        Adapter -- "python_types_to_terms()" --> Term["DSL Term (Regex, JsonSchema, CFG)"]
        Term -- "format_output_type()" --> Payload["Server-Specific JSON Payload"]
    end
    
    Payload -- "client.chat.completions.create() / client.text_generation()" --> Remote["Remote Inference Server"]
    Remote -- "Response" --> Wrapper
    Wrapper -- "str / list[str]" --> User
```
Sources: [outlines/models/sglang.py:106-137](), [outlines/models/tgi.py:109-140](), [outlines/models/sglang.py:47-80]()

---

## SGLang Integration

The SGLang integration is designed to communicate with an SGLang server using the OpenAI-compatible API [outlines/models/sglang.py:82-84]().

### Setup and Initialization
Users can initialize the model using the `from_sglang` factory function, which accepts either an `openai.OpenAI` or `openai.AsyncOpenAI` client [outlines/models/sglang.py:258-285]().

```python
import openai
import outlines

client = openai.OpenAI(base_url="http://localhost:30000/v1", api_key="EMPTY")
model = outlines.from_sglang(client, model_name="meta-llama/Llama-3-8B-Instruct")
```

### Implementation Details
The `SGLang` class wraps the OpenAI client and uses `SGLangTypeAdapter` to format structured generation parameters into the `extra_body` or `response_format` fields of the API request [outlines/models/sglang.py:199-218]().

| Feature | Implementation Detail |
| :--- | :--- |
| **JSON Schema** | Uses `OpenAITypeAdapter.format_json_output_type` to generate a standard JSON schema payload [outlines/models/sglang.py:74-77](). |
| **Regex** | Passed via `extra_body` using the key `regex` [outlines/models/sglang.py:79](). |
| **Grammar (CFG)** | **Warning:** SGLang expects **EBNF** syntax instead of the Lark syntax used by other Outlines backends [outlines/models/sglang.py:66-72](). Passed via `extra_body` using the key `ebnf` [outlines/models/sglang.py:73](). |
| **Vision** | Supported by passing a list containing text and `outlines.inputs.Image` instances [docs/features/models/sglang.md:69-100](). |

**SGLang Entity Mapping**

```mermaid
classDiagram
    class Model {
        <<interface>>
        +generate()
        +generate_stream()
    }
    class SGLang {
        +client: OpenAI
        +type_adapter: SGLangTypeAdapter
        +_build_client_args()
    }
    class SGLangTypeAdapter {
        +format_input(model_input)
        +format_output_type(output_type)
    }
    Model <|-- SGLang
    SGLang *-- SGLangTypeAdapter
    SGLangTypeAdapter ..> OpenAITypeAdapter : uses for input formatting
```
Sources: [outlines/models/sglang.py:25-82](), [outlines/models/sglang.py:45]()

---

## TGI Integration

The TGI integration communicates with HuggingFace's `Text Generation Inference` server using the `huggingface_hub.InferenceClient` [outlines/models/tgi.py:88-91]().

### Setup and Initialization
The `from_tgi` function is used to create a `TGI` or `AsyncTGI` instance [outlines/models/tgi.py:269-296]().

```python
from huggingface_hub import InferenceClient
import outlines

client = InferenceClient("http://localhost:8080")
model = outlines.from_tgi(client)
```

### Implementation Details
The `TGITypeAdapter` handles the conversion of Outlines terms into TGI's `grammar` parameter [outlines/models/tgi.py:50-85]().

*   **Input Constraints:** TGI integration currently only supports `str` inputs; complex types like `Chat` or `Image` are not yet implemented for this specific wrapper [outlines/models/tgi.py:41-48]().
*   **Structured Output:**
    *   **JSON:** Formats as `{"grammar": {"type": "json", "value": ...}}` [outlines/models/tgi.py:72-78]().
    *   **Regex:** Formats as `{"grammar": {"type": "regex", "value": ...}}` [outlines/models/tgi.py:79-85]().
    *   **CFG:** Not supported. Attempting to use a `CFG` term with TGI will raise a `NotImplementedError` [outlines/models/tgi.py:68-71]().

**TGI Entity Mapping**

```mermaid
graph LR
    subgraph "Outlines Code Space"
        TGI_Class["class TGI"]
        Adapter["class TGITypeAdapter"]
        Factory["from_tgi()"]
    end

    subgraph "External Dependency Space"
        HF_Client["huggingface_hub.InferenceClient"]
    end

    Factory -- "instantiates" --> TGI_Class
    TGI_Class -- "wraps" --> HF_Client
    TGI_Class -- "uses" --> Adapter
    Adapter -- "python_types_to_terms" --> DSL["outlines.types.dsl"]
```
Sources: [outlines/models/tgi.py:20-224](), [outlines/models/tgi.py:269]()

---

## Comparison of Server Support

While both integrations provide access to remote structured generation, their feature sets differ based on the underlying server capabilities:

| Feature | SGLang Integration | TGI Integration |
| :--- | :--- | :--- |
| **Base Client** | `openai.OpenAI` [outlines/models/sglang.py:92]() | `huggingface_hub.InferenceClient` [outlines/models/tgi.py:89]() |
| **Input Types** | `str`, `list`, `Chat`, `Image` [outlines/models/sglang.py:28]() | `str` only [outlines/models/tgi.py:41-48]() |
| **Regex Support** | Yes [outlines/models/sglang.py:79]() | Yes [outlines/models/tgi.py:80-85]() |
| **JSON Support** | Yes [outlines/models/sglang.py:74-77]() | Yes [outlines/models/tgi.py:72-78]() |
| **CFG Support** | Yes (EBNF format) [outlines/models/sglang.py:65-73]() | No [outlines/models/tgi.py:68-71]() |
| **Batching** | Not Supported [outlines/models/sglang.py:158-160]() | Not Supported [outlines/models/tgi.py:148]() |
| **Streaming** | Supported [outlines/models/sglang.py:162-197]() | Supported [outlines/models/tgi.py:150-184]() |

Sources: [outlines/models/sglang.py:1-256](), [outlines/models/tgi.py:1-267]()

---

# Page: Vision and Multimodal Models

# Vision and Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/core/inputs.md](docs/features/core/inputs.md)
- [docs/features/models/transformers.md](docs/features/models/transformers.md)
- [docs/features/models/transformers_multimodal.md](docs/features/models/transformers_multimodal.md)
- [docs/guide/chat_templating.md](docs/guide/chat_templating.md)
- [docs/guide/vlm.md](docs/guide/vlm.md)
- [outlines/inputs.py](outlines/inputs.py)
- [tests/models/test_transformers_multimodal.py](tests/models/test_transformers_multimodal.py)
- [tests/models/test_transformers_multimodal_type_adapter.py](tests/models/test_transformers_multimodal_type_adapter.py)
- [tests/test_inputs.py](tests/test_inputs.py)

</details>



This document describes multimodal capabilities in Outlines, including vision, audio, and video inputs. Multimodal models can process text prompts alongside images, audio clips, or video files to generate responses. 

For general model integration patterns, see [Model Integrations](#2). For text-only Transformers usage, see [Transformers Integration](#2.2.1). For API-based models with vision support, see [OpenAI Integration](#2.1.1) and [Gemini Integration](#2.1.2).

---

## Multimodal Input Types

Outlines provides three input wrapper classes for multimodal content: `Image`, `Audio`, and `Video`. These classes are exported from `outlines.inputs` and serve as standardized containers for asset data.

### Input Class Definitions

```mermaid
classDiagram
    class Image {
        +PIL.Image.Image image
        +str image_str
        +str image_format
        +__init__(image)
    }
    
    class Audio {
        +audio audio
        +__init__(audio)
    }
    
    class Video {
        +video video
        +__init__(video)
    }
    
    note for Image "Base64-encodes PIL images\nfor API transmission"
    note for Audio "Wraps raw audio data"
    note for Video "Wraps raw video data"
```

The `Image` class handles format validation and base64 encoding during initialization [outlines/inputs.py:26-37](). It requires a `PIL.Image` object with a defined format [outlines/inputs.py:29-32]().

**Sources:** [outlines/inputs.py:11-73]()

---

## Model Support Matrix

Different model integrations support different multimodal capabilities:

| Model Integration | Vision | Audio | Video | Input Format |
|-------------------|--------|-------|-------|--------------|
| **TransformersMultiModal** | ✓ | ✓ | ✓ | `list` or `Chat` |
| **OpenAI** | ✓ | ✗ | ✗ | `list` or `Chat` |
| **Gemini** | ✓ | ✓ | ✓ | `list` or `Chat` |
| **Anthropic** | ✓ | ✗ | ✗ | `list` or `Chat` |
| **Mistral** | ✓ | ✗ | ✗ | `list` or `Chat` |
| **Transformers** | ✗ | ✗ | ✗ | Text only |

**Sources:** [docs/features/core/inputs.md:38-114](), [docs/features/models/transformers_multimodal.md:31-82](), [docs/guide/vlm.md:14-45]()

---

## Transformers Multimodal Integration

The `TransformersMultiModal` class extends `Transformers` to support multimodal inputs with HuggingFace models. It uses a `ProcessorMixin` instead of a tokenizer to handle asset preprocessing [docs/features/models/transformers_multimodal.md:9-16]().

### Architecture

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Factory Function"
        FromTF["from_transformers()"]
    end
    
    subgraph "Model Classes"
        TF["Transformers"]
        TFMM["TransformersMultiModal"]
    end
    
    subgraph "Type Adapters"
        TFAdapter["TransformersTypeAdapter"]
        TFMMAdapter["TransformersMultiModalTypeAdapter"]
    end
    
    subgraph "HuggingFace Components"
        HFModel["PreTrainedModel"]
        HFTokenizer["PreTrainedTokenizer"]
        HFProcessor["ProcessorMixin"]
    end
    
    User --> FromTF
    FromTF -->|"tokenizer provided"| TF
    FromTF -->|"processor provided"| TFMM
    
    TF --> TFAdapter
    TFMM --> TFMMAdapter
    
    TF --> HFTokenizer
    TFMM --> HFProcessor
    
    TF --> HFModel
    TFMM --> HFModel
    
    HFProcessor --> HFTokenizer
```

**Sources:** [docs/features/models/transformers_multimodal.md:9-29](), [tests/models/test_transformers_multimodal.py:51-61]()

### Class Relationships

The `TransformersMultiModal` class overrides input preparation to leverage the `TransformersMultiModalTypeAdapter` [tests/models/test_transformers_multimodal.py:51-61]().

```mermaid
classDiagram
    class Transformers {
        +PreTrainedModel model
        +TransformerTokenizer tokenizer
        +TransformersTypeAdapter type_adapter
        +generate()
        +batch()
    }
    
    class TransformersMultiModal {
        +ProcessorMixin processor
        +TransformersMultiModalTypeAdapter type_adapter
    }
    
    class TransformersTypeAdapter {
        +format_input(str | Chat)
        +format_output_type()
    }
    
    class TransformersMultiModalTypeAdapter {
        +format_input(list | Chat)
        +format_output_type()
        +_prepare_message()
        +_format_asset_for_template()
        +_extract_assets_from_content()
    }
    
    Transformers <|-- TransformersMultiModal
    TransformersTypeAdapter <|-- TransformersMultiModalTypeAdapter
    Transformers --> TransformersTypeAdapter
    TransformersMultiModal --> TransformersMultiModalTypeAdapter
```

**Sources:** [tests/models/test_transformers_multimodal_type_adapter.py:11-24](), [tests/models/test_transformers_multimodal.py:18-22]()

---

## Input Format: List with Assets

The list format requires explicit asset placement tags (like `<image>`) in the prompt string when using raw model calls [docs/features/models/transformers_multimodal.md:80-82]().

```python
[prompt_with_tags, Image(image1), Image(image2), ...]
```

### Format Processing Flow

The `TransformersMultiModalTypeAdapter` extracts text and assets from the list, ensuring all assets are of the same type (e.g., all Images or all Videos) [tests/models/test_transformers_multimodal_type_adapter.py:63-76]().

```mermaid
sequenceDiagram
    participant User
    participant Adapter as "TransformersMultiModalTypeAdapter"
    participant Processor as "HF ProcessorMixin"
    
    User->>Adapter: ["<image>Describe", Image(img)]
    Adapter->>Adapter: format_input()
    Note over Adapter: Validates asset types<br/>Extracts PIL images
    Adapter->>Adapter: {"text": "...", "images": [...]}
    Adapter->>Processor: Process via HF pipeline
```

**Sources:** [tests/models/test_transformers_multimodal_type_adapter.py:56-105]()

---

## Input Format: Chat with Multimodal Content

The `Chat` interface provides a more flexible way to structure multimodal inputs. The processor's chat template handles asset positioning [docs/features/models/transformers_multimodal.md:85-87]().

### Chat Content Formats

Two content formats are supported within chat messages [outlines/inputs.py:85-87]():

**Format 1: List with text and asset instances**
```python
Chat([{
    "role": "user",
    "content": ["Describe this image", Image(img)]
}])
```

**Format 2: List of typed dictionaries (HuggingFace specific)**
```python
Chat([{
    "role": "user", 
    "content": [
        {"type": "text", "text": "Describe this image"},
        {"type": "image", "image": Image(img)}
    ]
}])
```

### Content Validation

The `TransformersMultiModalTypeAdapter` enforces strict content structure rules during `format_input` for `Chat` objects:

1. **Type Key**: Each item in a content list must have a `"type"` key [tests/models/test_transformers_multimodal_type_adapter.py:185-186]().
2. **Asset Mapping**: Items with type `"image"` must contain an `"image"` key [tests/models/test_transformers_multimodal_type_adapter.py:159-160]().
3. **Asset Consistency**: Assets must be valid `Image`, `Video`, or `Audio` instances [tests/models/test_transformers_multimodal_type_adapter.py:119-120]().

**Sources:** [tests/models/test_transformers_multimodal_type_adapter.py:108-204](), [outlines/inputs.py:75-110]()

---

## Batch Processing with Multimodal Inputs

`TransformersMultiModal` supports batching through the `batch` method [docs/features/models/transformers_multimodal.md:188-189](). This allows passing a list of multimodal prompts (either list-style or `Chat`-style) for simultaneous processing [tests/models/test_transformers_multimodal.py:214-239]().

```mermaid
graph LR
    subgraph "Batch Input"
        Input1["[prompt1, Image(img1)]"]
        Input2["[prompt2, Image(img2)]"]
    end
    
    subgraph "Adapter Processing"
        Proc1["Format Input 1"]
        Proc2["Format Input 2"]
    end
    
    subgraph "Model Execution"
        BatchGen["model.batch()"]
    end
    
    Input1 --> Proc1
    Input2 --> Proc2
    Proc1 --> BatchGen
    Proc2 --> BatchGen
```

**Sources:** [tests/models/test_transformers_multimodal.py:214-260](), [docs/features/models/transformers_multimodal.md:188-193]()

---

## Structured Generation with Multimodal Inputs

Multimodal models in Outlines support the full suite of structured generation constraints, including Pydantic models, Regex, and Enums [tests/models/test_transformers_multimodal.py:167-201]().

| Constraint Type | Implementation | Example Source |
|----------------|----------------|----------------|
| **JSON Schema** | `Pydantic` models | [tests/models/test_transformers_multimodal.py:168-177]() |
| **Regex** | `outlines.types.Regex` | [tests/models/test_transformers_multimodal.py:179-187]() |
| **Choices** | `Enum` or `Literal` | [tests/models/test_transformers_multimodal.py:189-201]() |

The `TransformersMultiModalTypeAdapter` ensures that the `OutlinesCoreLogitsProcessor` is correctly integrated into the HuggingFace `LogitsProcessorList` [tests/models/test_transformers_multimodal_type_adapter.py:135-146]().

**Sources:** [tests/models/test_transformers_multimodal.py:167-201](), [tests/models/test_transformers_multimodal_type_adapter.py:135-146]()

---

## Implementation Details

### Key Files and Classes

| Component | File Path | Primary Classes/Functions |
|-----------|-----------|--------------------------|
| Multimodal Model | `outlines/models/transformers.py` | `TransformersMultiModal` |
| Type Adapter | `outlines/models/transformers.py` | `TransformersMultiModalTypeAdapter` |
| Input Classes | `outlines/inputs.py` | `Image`, `Audio`, `Video`, `Chat` |
| Factory Function | `outlines/__init__.py` | `from_transformers` |

### Input Asset Processing

The `Image` class handles the conversion of `PIL.Image` objects into base64 strings [outlines/inputs.py:34-37](). This is used by API-based models (like OpenAI) for transmission and by local models for standardized internal representation.

**Sources:** [outlines/inputs.py:11-38](), [tests/test_inputs.py:23-44]()

---

# Page: Structured Generation

# Structured Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/advanced/logits_processors.md](docs/features/advanced/logits_processors.md)
- [docs/features/core/generator.md](docs/features/core/generator.md)
- [docs/features/core/output_types.md](docs/features/core/output_types.md)
- [docs/features/index.md](docs/features/index.md)
- [docs/features/utility/application.md](docs/features/utility/application.md)
- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)

</details>



Structured generation is the core capability of Outlines that guarantees LLM outputs match a specified structure **during token generation**, not through post-processing. This page documents the type system and constraint enforcement mechanisms that enable structured generation.

For information about specific model integrations and how they implement structured generation, see [Model Integrations](#2). For details on how constraints are enforced via logits manipulation, see [Structured Generation Backends](#4.3).

---

## Overview

Structured generation works by constraining the model's token generation to only produce valid outputs according to a specification. Outlines supports four primary constraint types:

| Constraint Type | Description | Use Case |
|-----------------|-------------|----------|
| **JsonSchema** | Matches JSON schemas, Pydantic models, TypedDicts, dataclasses | Structured data extraction, API responses |
| **Regex** | Matches regular expression patterns | Phone numbers, emails, custom formats |
| **CFG** | Context-free grammars in EBNF notation | Complex nested structures, domain-specific languages |
| **Choice** | Selects from predefined options | Classification, multiple choice |

The constraint enforcement mechanism differs based on model type:

```mermaid
graph TB
    subgraph "User Input"
        PT["Python Type<br/>(int, str, Pydantic, etc.)"]
    end
    
    subgraph "Type System Conversion"
        PTT["python_types_to_terms()"]
        Term["Term Instance<br/>(JsonSchema, Regex, CFG)"]
    end
    
    subgraph "Steerable Models"
        TR["to_regex()"]
        Backend["Backend creates<br/>LogitsProcessor"]
        TokenMask["Token-level masking<br/>during generation"]
    end
    
    subgraph "Black Box Models"
        TypeAdapter["TypeAdapter formats<br/>to API config"]
        NativeAPI["Native API<br/>enforcement"]
    end
    
    PT --> PTT
    PTT --> Term
    
    Term --> TR
    Term --> TypeAdapter
    
    TR --> Backend
    Backend --> TokenMask
    
    TypeAdapter --> NativeAPI
```

**Diagram: Structured Generation Flow**

Sources: [outlines/types/dsl.py:10-13](), [docs/features/core/output_types.md:7-23](), [docs/features/advanced/logits_processors.md:15-25]()

---

## The Type System and DSL

### Term Base Class

All constraint types inherit from the `Term` base class, which provides the foundational DSL for defining output structures.

```mermaid
classDiagram
    class Term {
        +validate(value: str) str
        +matches(value: str) bool
        +optional() Optional
        +exactly(count: int) QuantifyExact
        +at_least(count: int) QuantifyMinimum
        +at_most(count: int) QuantifyMaximum
        +between(min, max) QuantifyBetween
        +one_or_more() KleenePlus
        +zero_or_more() KleeneStar
        +__add__(other) Sequence
        +__or__(other) Alternatives
    }
    
    class String {
        +value: str
    }
    
    class Regex {
        +pattern: str
    }
    
    class JsonSchema {
        +schema: str
        +whitespace_pattern: Optional~str~
    }
    
    class CFG {
        +definition: str
    }
    
    class Choice {
        +items: List~Any~
    }
    
    class Sequence {
        +terms: List~Term~
    }
    
    class Alternatives {
        +terms: List~Term~
    }
    
    class KleeneStar {
        +term: Term
    }
    
    class KleenePlus {
        +term: Term
    }
    
    class Optional {
        +term: Term
    }
    
    class QuantifyExact {
        +term: Term
        +count: int
    }
    
    Term <|-- String
    Term <|-- Regex
    Term <|-- JsonSchema
    Term <|-- CFG
    Term <|-- Choice
    Term <|-- Sequence
    Term <|-- Alternatives
    Term <|-- KleeneStar
    Term <|-- KleenePlus
    Term <|-- Optional
    Term <|-- QuantifyExact
```

**Diagram: Term Class Hierarchy**

The `Term` class provides:
- **Validation**: `validate()` checks if a value matches the constraint using the generated regex [outlines/types/dsl.py:144-151]().
- **Matching**: `matches()` returns boolean for constraint satisfaction [outlines/types/dsl.py:153-164]().
- **DSL Operators**: Methods for composing constraints like `__add__` and `__or__` [outlines/types/dsl.py:104-126]().
- **Quantifiers**: Repetition methods like `exactly`, `at_least`, and `between` [outlines/types/dsl.py:188-208]().

Sources: [outlines/types/dsl.py:82-208](), [tests/types/test_dsl.py:69-156]()

### Converting Python Types to Terms

The `python_types_to_terms()` function is the entry point for converting Python type annotations into `Term` instances. This allows users to pass standard Python types directly to a `Generator` [docs/features/core/generator.md:53-82]().

The conversion handles:

| Python Type | Output Term | Example / Pattern |
|-------------|-------------|---------|
| `int` | `types.integer` | `[+-]?(0\|[1-9][0-9]*)` |
| `float` | `types.number` | Scientific notation support |
| `str` | `types.string` | `"[^"]*"` |
| `bool` | `types.boolean` | `(True\|False)` |
| `Pydantic/TypedDict/dataclass` | `JsonSchema` | Schema derived from model |
| `Literal["a", "b"]` | `Alternatives` | Choice between literals |
| `Union[T1, T2]` | `Alternatives` | Choice between types |
| `list[T]` | `Sequence` | JSON-style list structure |
| `Enum` | `Alternatives` | Choice between members |

Sources: [outlines/types/dsl.py:707-799](), [outlines/types/__init__.py:94-140](), [docs/features/core/output_types.md:72-101]()

### String and Regex Terms

**String Term**: Represents literal string values [outlines/types/dsl.py:211-220]().

**Regex Term**: Represents regular expression patterns [outlines/types/dsl.py:222-239]().

Pre-defined regex patterns available in `outlines.types`:

| Pattern | Definition |
|---------|------------|
| `email` | RFC 5322 compliant [outlines/types/__init__.py:128-130]() |
| `uuid4` | Version 4 UUID [outlines/types/__init__.py:109-115]() |
| `ipv4` | IPv4 address [outlines/types/__init__.py:116-119]() |
| `isbn` | ISBN-10 or ISBN-13 [outlines/types/__init__.py:138-140]() |
| `datetime` | ISO-like datetime [outlines/types/__init__.py:101]() |

Sources: [outlines/types/dsl.py:211-239](), [outlines/types/__init__.py:94-140]()

### JsonSchema Term

The `JsonSchema` class handles JSON structure constraints. It accepts JSON schema strings, dictionaries, or Pydantic models [outlines/types/dsl.py:294-336]().

Key features:
- **Whitespace Control**: `whitespace_pattern` allows customizing JSON formatting [outlines/types/dsl.py:330]().
- **Validation**: Ensures schemas follow Draft7 [outlines/types/dsl.py:316]().
- **File Loading**: `JsonSchema.from_file(path)` [outlines/types/dsl.py:460-477]().

Sources: [outlines/types/dsl.py:283-478](), [docs/features/core/output_types.md:133-183]()

### CFG (Context-Free Grammar) Term

The `CFG` class represents grammars in EBNF notation, allowing for highly complex structural constraints like programming languages or nested mathematical expressions [outlines/types/dsl.py:241-281]().

Key features:
- **Lark Syntax**: Uses standard EBNF [outlines/types/dsl.py:241]().
- **File Loading**: `CFG.from_file(path)` [outlines/types/dsl.py:264-280]().

Sources: [outlines/types/dsl.py:241-281](), [docs/features/core/output_types.md:197-205]()

---

## Converting Terms to Regular Expressions

The `to_regex()` function is the internal engine that converts the abstract `Term` tree into a concrete regular expression string used by logits processors [outlines/types/dsl.py:899-948]().

```mermaid
graph LR
    subgraph "Term DSL"
        T_ALT["Alternatives"]
        T_SEQ["Sequence"]
        T_JSON["JsonSchema"]
    end
    
    subgraph "Conversion Engine"
        TR["to_regex()"]
        JS_B["build_regex_from_schema()"]
    end
    
    subgraph "Output Regex"
        R_STR["(a|b)"]
        R_CON["ab"]
        R_COMP["Complex JSON Regex"]
    end
    
    T_ALT --> TR
    T_SEQ --> TR
    T_JSON --> JS_B
    
    TR --> R_STR
    TR --> R_CON
    JS_B --> R_COMP
```

**Diagram: Term to Regex Pipeline**

Conversion rules:
- **Alternatives**: Joins sub-terms with `|` and wraps in parentheses [outlines/types/dsl.py:917]().
- **Sequence**: Concatenates sub-term regexes [outlines/types/dsl.py:919]().
- **JsonSchema**: Delegates to `outlines_core.json_schema.build_regex_from_schema` [outlines/types/dsl.py:915]().

Sources: [outlines/types/dsl.py:899-948]()

---

## Type Conversion Utilities

The `outlines.types.json_schema_utils` module provides utilities for bidirectional conversion between JSON schemas and Python types.

- **`schema_type_to_python`**: Converts a JSON schema dictionary into a Python type (str, int, List, etc.) [outlines/types/json_schema_utils.py:15-64]().
- **`json_schema_dict_to_pydantic`**: Generates a Pydantic `BaseModel` dynamically from a schema [outlines/types/json_schema_utils.py:100-131]().
- **`json_schema_dict_to_typeddict`**: Generates a `TypedDict` from a schema [outlines/types/json_schema_utils.py:67-97]().
- **`json_schema_dict_to_dataclass`**: Generates a dataclass from a schema [outlines/types/json_schema_utils.py:134-175]().

Sources: [outlines/types/json_schema_utils.py](), [tests/types/test_json_schema_utils.py]()

---

## Child Pages

For detailed documentation on specific constraint types and the underlying type system, see:

- [Type System and DSL](#3.1) — Term DSL, `python_types_to_terms`, and Python type mapping.
- [JSON Schema Generation](#3.2) — Pydantic models, TypedDicts, and schema utilities.
- [Regex-Guided Generation](#3.3) — Regex patterns and FSM-based enforcement.
- [Grammar-Based Generation](#3.4) — Context-free grammars and EBNF syntax.
- [Type Constraints and Choices](#3.5) — Enum, Literal, and Choice types.

---

# Page: Type System and DSL

# Type System and DSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/airports.py](outlines/types/airports.py)
- [outlines/types/countries.py](outlines/types/countries.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [outlines/types/utils.py](outlines/types/utils.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)
- [tests/types/test_to_regex.py](tests/types/test_to_regex.py)
- [tests/types/test_types_utils.py](tests/types/test_types_utils.py)

</details>



The type system defines the internal `Term` DSL for representing output constraints and provides conversion between Python types and constraint specifications. The system enables unified constraint representation across regex patterns, JSON schemas, and context-free grammars.

## Overview

Three-layer architecture:

| Layer | Components | Purpose |
|-------|-----------|---------|
| **User types** | `BaseModel`, `TypedDict`, `dataclass`, `Enum`, `Literal`, `Union` | Python-native type definitions |
| **DSL terms** | `Term` subclasses (`String`, `Regex`, `JsonSchema`, `CFG`, etc.) | Unified constraint representation |
| **Backend formats** | Regex strings, FSM, compiled grammars | Execution-ready constraint forms |

Core conversion functions:
- `python_types_to_terms()` - converts Python types to `Term` instances [outlines/types/dsl.py:707-707]()
- `to_regex()` - converts `Term` to regex pattern string [outlines/types/dsl.py:899-899]()
- `JsonSchema.convert_to()` - converts between schema representations [outlines/types/dsl.py:364-364]()

Sources: [outlines/types/dsl.py:1-13](), [outlines/types/dsl.py:707-799](), [outlines/types/dsl.py:899-949]()

## Term Class Hierarchy

### Base Term Class

The `Term` class is the abstract base for all constraint types. It provides:
- Operator overloading for DSL composition (`+`, `|`) [outlines/types/dsl.py:104-127]()
- Pydantic integration for schema generation [outlines/types/dsl.py:134-143]()
- Validation methods [outlines/types/dsl.py:144-164]()
- Display/debugging utilities [outlines/types/dsl.py:166-187]()

```mermaid
graph TD
    Term["Term (Base Class)"]
    
    Term --> String["String<br/>Literal string values"]
    Term --> Regex["Regex<br/>Regular expression patterns"]
    Term --> JsonSchema["JsonSchema<br/>JSON Schema constraints"]
    Term --> CFG["CFG<br/>Context-free grammars"]
    Term --> Choice["Choice<br/>Select from items"]
    
    Term --> Quantifiers["Quantifiers"]
    Quantifiers --> KleeneStar["KleeneStar (*)<br/>Zero or more"]
    Quantifiers --> KleenePlus["KleenePlus (+)<br/>One or more"]
    Quantifiers --> Optional["Optional (?)<br/>Zero or one"]
    Quantifiers --> QuantifyExact["QuantifyExact {n}<br/>Exactly n times"]
    Quantifiers --> QuantifyMinimum["QuantifyMinimum {n,}<br/>At least n times"]
    Quantifiers --> QuantifyMaximum["QuantifyMaximum {,n}<br/>At most n times"]
    Quantifiers --> QuantifyBetween["QuantifyBetween {m,n}<br/>Between m and n times"]
    
    Term --> Combinators["Combinators"]
    Combinators --> Alternatives["Alternatives (|)<br/>One of multiple terms"]
    Combinators --> Sequence["Sequence<br/>Concatenation of terms"]
```

Sources: [outlines/types/dsl.py:82-208]()

### Core Term Types

**String**: Represents literal string values. [outlines/types/dsl.py:210-219]()

```python
@dataclass
class String(Term):
    value: str
```

**Regex**: Represents a regular expression pattern. [outlines/types/dsl.py:221-238]()

```python
@dataclass
class Regex(Term):
    pattern: str
```

**CFG**: Represents a context-free grammar definition. [outlines/types/dsl.py:241-281]()

```python
@dataclass
class CFG(Term):
    definition: str
    
    @classmethod
    def from_file(cls, path: str) -> "CFG":
        # Load grammar from file
```

**JsonSchema**: Represents a JSON schema constraint. This is the most versatile term type, accepting multiple input formats including Pydantic models, TypedDicts, and dataclasses. [outlines/types/dsl.py:283-478]()

```python
class JsonSchema(Term):
    schema: str  # JSON schema as string
    whitespace_pattern: OptionalType[str]
    
    def __init__(
        self,
        schema: Union[dict, str, type[BaseModel], _TypedDictMeta, type, SchemaBuilder],
        whitespace_pattern: OptionalType[str] = None,
        ensure_ascii: bool = True,
    ):
        # Converts various schema formats to JSON string
```

Sources: [outlines/types/dsl.py:210-478]()

### Quantifiers and Combinators

**Quantifiers** control repetition of patterns:

| Class | Symbol | Meaning | Example |
|-------|--------|---------|---------|
| `KleeneStar` | `*` | Zero or more | `String("a").zero_or_more()` |
| `KleenePlus` | `+` | One or more | `String("a").one_or_more()` |
| `Optional` | `?` | Zero or one | `String("a").optional()` |
| `QuantifyExact` | `{n}` | Exactly n times | `String("a").exactly(3)` |
| `QuantifyMinimum` | `{n,}` | At least n times | `String("a").at_least(2)` |
| `QuantifyMaximum` | `{,n}` | At most n times | `String("a").at_most(5)` |
| `QuantifyBetween` | `{m,n}` | Between m and n times | `String("a").between(2, 4)` |

**Combinators** compose multiple terms:

- `Sequence`: Concatenates terms in order (via `+` operator) [outlines/types/dsl.py:539-557]()
- `Alternatives`: Matches one of several terms (via `|` operator) [outlines/types/dsl.py:559-577]()

Sources: [outlines/types/dsl.py:499-644]()

### DSL Operators and Methods

The `Term` class overloads operators for intuitive constraint composition:

```python
# Sequence (concatenation)
term1 + term2  # Returns Sequence([term1, term2]) [outlines/types/dsl.py:104-108]
"literal" + term  # String coercion supported [outlines/types/dsl.py:110-114]

# Alternatives (choice)
term1 | term2  # Returns Alternatives([term1, term2]) [outlines/types/dsl.py:116-120]
"a" | term  # String coercion supported [outlines/types/dsl.py:122-126]

# Quantifier methods
term.optional()          # Optional(term) [outlines/types/dsl.py:188-189]
term.zero_or_more()      # KleeneStar(term) [outlines/types/dsl.py:206-207]
term.one_or_more()       # KleenePlus(term) [outlines/types/dsl.py:203-204]
term.exactly(n)          # QuantifyExact(term, n) [outlines/types/dsl.py:191-192]
term.at_least(n)         # QuantifyMinimum(term, n) [outlines/types/dsl.py:194-195]
term.at_most(n)          # QuantifyMaximum(term, n) [outlines/types/dsl.py:197-198]
term.between(m, n)       # QuantifyBetween(term, m, n) [outlines/types/dsl.py:200-201]
```

Sources: [outlines/types/dsl.py:104-208]()

## DSL Factory Functions

Convenience functions create `Term` instances with less verbosity:

| Function | Returns | Example |
|----------|---------|---------|
| `regex(pattern)` | `Regex` | `regex(r"[0-9]+")` |
| `cfg(definition)` | `CFG` | `cfg("start: expr")` |
| `json_schema(schema)` | `JsonSchema` | `json_schema({"type": "string"})` |
| `either(*terms)` | `Alternatives` | `either("a", "b", "c")` |
| `optional(term)` | `Optional` | `optional("text")` |
| `exactly(n, term)` | `QuantifyExact` | `exactly(3, "a")` |
| `at_least(n, term)` | `QuantifyMinimum` | `at_least(2, "a")` |
| `at_most(n, term)` | `QuantifyMaximum` | `at_most(5, "a")` |
| `between(m, n, term)` | `QuantifyBetween` | `between(2, 4, "a")` |
| `zero_or_more(term)` | `KleeneStar` | `zero_or_more("a")` |
| `one_or_more(term)` | `KleenePlus` | `one_or_more("a")` |

Sources: [outlines/types/dsl.py:646-705]()

## Python Type to Term Conversion

### python_types_to_terms Function

`python_types_to_terms(ptype: Any, recursion_depth: int = 0) -> Term` dispatches to type-specific handlers based on runtime type inspection. [outlines/types/dsl.py:707-799]()

**python_types_to_terms() Dispatch Logic**

```mermaid
graph TB
    Input["python_types_to_terms(ptype)"]
    
    Input --> CheckTerm{"isinstance(ptype, Term)"}
    CheckTerm -->|Yes| ReturnTerm["return ptype"]
    CheckTerm -->|No| CheckBasic{"is_int/is_float/is_bool/is_str?"}
    
    CheckBasic -->|"is_int(ptype)"| Integer["return types.integer"]
    CheckBasic -->|"is_float(ptype)"| Number["return types.number"]
    CheckBasic -->|"is_bool(ptype)"| Boolean["return types.boolean"]
    CheckBasic -->|"is_str(ptype)"| StringType["return types.string"]
    CheckBasic -->|"is_native_dict(ptype)"| DictType["return CFG(grammars.json)"]
    CheckBasic -->|"is_date/time/datetime"| DateTime["return types.date/time/datetime"]
    
    CheckBasic -->|No| CheckInstance{"is_str_instance/is_int_instance?"}
    CheckInstance -->|"is_str_instance"| StringInst["return String(ptype)"]
    CheckInstance -->|"is_int_instance"| NumInst["return Regex(str(ptype))"]
    
    CheckInstance -->|No| CheckStructured{"is_dataclass/is_typed_dict<br/>is_pydantic_model?"}
    CheckStructured -->|"Yes"| StructuredType["return JsonSchema(TypeAdapter(ptype).json_schema())"]
    CheckStructured -->|"is_genson_schema_builder"| SchemaBuilder["return JsonSchema(ptype.to_json())"]
    CheckStructured -->|"is_enum"| EnumType["return Alternatives([...members])"]
    CheckStructured -->|"is_callable"| CallableType["return JsonSchema(get_schema_from_signature(ptype))"]
    
    CheckStructured -->|No| CheckGeneric{"is_literal/is_union<br/>is_typing_list/tuple/dict?"}
    CheckGeneric -->|"is_literal"| HandleLiteral["return _handle_literal(get_args(ptype))"]
    CheckGeneric -->|"is_union"| HandleUnion["return _handle_union(get_args(ptype), ...)"]
    CheckGeneric -->|"is_typing_list"| HandleList["return _handle_list(get_args(ptype), ...)"]
    CheckGeneric -->|"is_typing_tuple"| HandleTuple["return _handle_tuple(get_args(ptype), ...)"]
    CheckGeneric -->|"is_typing_dict"| HandleDict["return _handle_dict(get_args(ptype), ...)"]
    
    CheckGeneric -->|No| Error["raise TypeError"]
```

Sources: [outlines/types/dsl.py:707-799](), [outlines/types/utils.py:35-149]()

### Generic Type Handlers

Generic type handlers construct composite `Term` structures to represent nested Python containers:

| Handler | Input | Output | Implementation |
|---------|-------|--------|----------------|
| `_handle_literal(args)` | `Literal["a", "b"]` args | `Alternatives([String("a"), String("b")])` | [outlines/types/dsl.py:814-815]() |
| `_handle_union(args, depth)` | `Union[int, str]` args | `Alternatives([integer, string])` | [outlines/types/dsl.py:818-831]() |
| `_handle_list(args, depth)` | `list[int]` args | `Sequence` with list syntax | [outlines/types/dsl.py:833-847]() |
| `_handle_tuple(args, depth)` | `tuple[int, str]` args | `Sequence` with tuple syntax | [outlines/types/dsl.py:849-871]() |
| `_handle_dict(args, depth)` | `dict[str, int]` args | `Sequence` with dict syntax | [outlines/types/dsl.py:873-897]() |

**Union/Optional special case**: `_handle_union()` detects `Optional[T]` pattern (2 args with `None`) and creates `Alternatives([python_types_to_terms(T), String("None")])`. [outlines/types/dsl.py:821-825]()

Sources: [outlines/types/dsl.py:814-897]()

### Enum Handling

Enums are converted to `Alternatives` of their member values. The `_get_enum_members()` helper extracts both regular members and function members:

```python
def _get_enum_members(ptype: EnumMeta) -> List[Any]:
    regular_members = [member.value for member in ptype]
    function_members = []
    for key, value in ptype.__dict__.items():
        if isinstance(value, FunctionType) and not (key.startswith('__') and key.endswith('__')):
            function_members.append(value)
    return regular_members + function_members
```

This allows enums to contain callable values that are then converted to JSON schemas via `get_schema_from_signature()`. [outlines/types/utils.py:168-191]()

Sources: [outlines/types/dsl.py:771-812](), [outlines/types/utils.py:168-191]()

## Term to Regex Conversion

The `to_regex()` function converts `Term` instances to regular expression strings. This is used by structured generation backends that work with regex/FSM representations. [outlines/types/dsl.py:899-949]()

```mermaid
graph TD
    ToRegex["to_regex(term)"]
    
    ToRegex --> String["String<br/>re.escape(value)"]
    ToRegex --> Regex["Regex<br/>(pattern)"]
    ToRegex --> JsonSchema["JsonSchema<br/>outlines_core.json_schema<br/>.build_regex_from_schema()"]
    ToRegex --> Choice["Choice<br/>Convert items to regex<br/>Join with |"]
    
    ToRegex --> KleeneStar["KleeneStar<br/>(regex)*"]
    ToRegex --> KleenePlus["KleenePlus<br/>(regex)+"]
    ToRegex --> Optional["Optional<br/>(regex)?"]
    
    ToRegex --> QuantifyExact["QuantifyExact<br/>(regex){n}"]
    ToRegex --> QuantifyMinimum["QuantifyMinimum<br/>(regex){n,}"]
    ToRegex --> QuantifyMaximum["QuantifyMaximum<br/>(regex){,n}"]
    ToRegex --> QuantifyBetween["QuantifyBetween<br/>(regex){m,n}"]
    
    ToRegex --> Alternatives["Alternatives<br/>Join subterms with |"]
    ToRegex --> Sequence["Sequence<br/>Concatenate subterms"]
```

Sources: [outlines/types/dsl.py:899-949]()

### Regex Conversion Implementation

For `JsonSchema` terms, the conversion delegates to `outlines_core.json_schema.build_regex_from_schema()`, which generates regex patterns matching the schema constraints. [outlines/types/dsl.py:910-914]()

```python
def to_regex(term: Term) -> str:
    if isinstance(term, String):
        return re.escape(term.value)
    elif isinstance(term, Regex):
        return f"({term.pattern})"
    elif isinstance(term, JsonSchema):
        regex_str = build_regex_from_schema(
            term.schema, term.whitespace_pattern
        )
        return f"({regex_str})"
    # ... handles other Term types
```

Sources: [outlines/types/dsl.py:899-949]()

## JSON Schema Utilities

The `json_schema_utils` module provides bidirectional conversion between JSON schemas and Python types.

### Schema to Python Type Conversion

The `schema_type_to_python()` function converts JSON schema definitions to Python types. [outlines/types/json_schema_utils.py:15-65]()

```mermaid
graph LR
    Schema["JSON Schema Dict"]
    
    Schema -->|"type: string"| Str["str"]
    Schema -->|"type: integer"| Int["int"]
    Schema -->|"type: number"| Float["float"]
    Schema -->|"type: boolean"| Bool["bool"]
    Schema -->|"type: array"| List["List[T]"]
    Schema -->|"type: object"| Object["Pydantic/TypedDict/dataclass"]
    Schema -->|"enum: [...]"| Literal["Literal[...]"]
    Schema -->|"unknown/empty"| Any["Any"]
```

Sources: [outlines/types/json_schema_utils.py:15-65]()

### JSON Schema to Structured Types

Three functions convert JSON schemas to Python structured types:

**To Pydantic**: `json_schema_dict_to_pydantic` [outlines/types/json_schema_utils.py:100-132]()
**To TypedDict**: `json_schema_dict_to_typeddict` [outlines/types/json_schema_utils.py:67-98]()
**To dataclass**: `json_schema_dict_to_dataclass` [outlines/types/json_schema_utils.py:134-176]()

These functions are used by `JsonSchema.convert_to()` to transform schemas between different Python representations. [outlines/types/dsl.py:364-443]()

Sources: [outlines/types/json_schema_utils.py:1-176](), [outlines/types/dsl.py:364-443]()

## Predefined Types

The `outlines.types` module exports commonly used regex-based types:

### Python Native Types

```python
string = Regex(r'"[^"]*"')                      # [outlines/types/__init__.py:95]
integer = Regex(r"[+-]?(0|[1-9][0-9]*)")       # [outlines/types/__init__.py:96]
boolean = Regex("(True|False)")                 # [outlines/types/__init__.py:97]
number = Regex(rf"{integer.pattern}(\.[0-9]+)?([eE][+-][0-9]+)?") # [outlines/types/__init__.py:98]
date = Regex(r"(\d{4})-(0[1-9]|1[0-2])-([0-2][0-9]|3[0-1])") # [outlines/types/__init__.py:99]
time = Regex(r"([0-1][0-9]|2[0-3]):([0-5][0-9]):([0-5][0-9])") # [outlines/types/__init__.py:100]
```

### Basic Regex Types

```python
digit = Regex(r"\d")                            # [outlines/types/__init__.py:104]
char = Regex(r"\w")                             # [outlines/types/__init__.py:105]
newline = Regex(r"(\r\n|\r|\n)")               # [outlines/types/__init__.py:106]
whitespace = Regex(r"\s")                       # [outlines/types/__init__.py:107]
hex_str = Regex(r"(0x)?[a-fA-F0-9]+")          # [outlines/types/__init__.py:108]
uuid4 = Regex(r"[a-fA-F0-9]{8}-...")           # [outlines/types/__init__.py:109-115]
ipv4 = Regex(r"((25[0-5]|...)\.){3}...")       # [outlines/types/__init__.py:116-119]
```

Sources: [outlines/types/__init__.py:94-141]()

## Validation and Debugging

### Term Validation

Terms can validate strings against their constraints using the `validate` and `matches` methods. [outlines/types/dsl.py:144-164]()

```python
def validate(self, value: str) -> str:
    pattern = to_regex(self)
    compiled = re.compile(pattern)
    if not compiled.fullmatch(str(value)):
        raise ValueError(f"Input should be in the language of the regular expression {pattern}")
    return value
```

### ASCII Tree Display

Terms can be visualized as ASCII trees for debugging using `display_ascii_tree`. [outlines/types/dsl.py:166-187]()

Example output:
```
└── Sequence
    ├── KleeneStar(*)
    │   └── Alternatives(|)
    │       ├── String('a')
    │       └── String('b')
    └── Regex('[0-9]')
```

Sources: [outlines/types/dsl.py:144-187]()

## Pydantic Integration

`Term` instances can be used as Pydantic field types through custom validators:

```python
def __get_pydantic_core_schema__(
    self, source_type: Any, handler: GetCoreSchemaHandler
) -> cs.CoreSchema:
    return cs.no_info_plain_validator_function(lambda value: self.validate(value))

def __get_pydantic_json_schema__(
    self, core_schema: cs.CoreSchema, handler: GetJsonSchemaHandler
) -> JsonSchemaValue:
    return {"type": "string", "pattern": to_regex(self)}
```

This allows using DSL terms directly in Pydantic models, where they are automatically translated to JSON Schema patterns. [outlines/types/dsl.py:134-143]()

Sources: [outlines/types/dsl.py:134-143]()

---

# Page: JSON Schema Generation

# JSON Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/advanced/logits_processors.md](docs/features/advanced/logits_processors.md)
- [docs/features/core/generator.md](docs/features/core/generator.md)
- [docs/features/core/output_types.md](docs/features/core/output_types.md)
- [docs/features/index.md](docs/features/index.md)
- [docs/features/utility/application.md](docs/features/utility/application.md)
- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)

</details>



## Purpose and Scope

This page documents JSON schema-based structured generation in Outlines. It covers how to define and work with JSON schemas using the `JsonSchema` class, including support for Pydantic models, TypedDicts, dataclasses, and schema conversion utilities. This page focuses specifically on the JSON schema type; for information about the broader type system and DSL, see [Type System and DSL](#3.1). For other constraint types like regex and grammars, see [Regex-Guided Generation](#3.3) and [Grammar-Based Generation](#3.4).

---

## The JsonSchema Class

The `JsonSchema` class is the core abstraction for JSON schema-based structured generation. It is defined in [outlines/types/dsl.py:283-478]() and inherits from the `Term` base class. A `JsonSchema` instance stores a JSON schema as a string and provides validation and conversion capabilities.

### Class Structure

```mermaid
classDiagram
    class Term {
        +validate(value: str) str
        +matches(value: str) bool
        +optional() Optional
    }
    
    class JsonSchema {
        -schema: str
        -whitespace_pattern: Optional[str]
        +__init__(schema, whitespace_pattern, ensure_ascii)
        +is_json_schema(obj) bool
        +convert_to(schema, target_types) Union
        +from_file(path) JsonSchema
    }
    
    class SupportedInputs {
        <<interface>>
        dict
        str
        BaseModel
        _TypedDictMeta
        dataclass
        SchemaBuilder
    }
    
    Term <|-- JsonSchema
    SupportedInputs ..> JsonSchema : "input to"
```

**Sources:** [outlines/types/dsl.py:82-151](), [outlines/types/dsl.py:283-478]()

### Constructor Parameters

The `JsonSchema` constructor accepts three parameters as defined in [outlines/types/dsl.py:294-336]():

| Parameter | Type | Description |
|-----------|------|-------------|
| `schema` | `Union[dict, str, type[BaseModel], _TypedDictMeta, type, SchemaBuilder]` | The JSON schema definition in various formats |
| `whitespace_pattern` | `Optional[str]` | Pattern for matching whitespace characters (default: `None`) |
| `ensure_ascii` | `bool` | Whether to ensure the schema is ASCII-only (default: `True`) |

---

## Creating JSON Schemas

### From Dictionary

You can create a `JsonSchema` from a Python dictionary containing a valid JSON schema:

```python
from outlines.types import json_schema

schema = json_schema({
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer"}
    },
    "required": ["name"]
})
```

The dictionary is serialized to a JSON string internally using `json.dumps()` as shown in [outlines/types/dsl.py:315-316]().

**Sources:** [outlines/types/dsl.py:315-316](), [tests/types/test_dsl.py:423-424]()

### From String

A JSON schema can be created directly from a JSON string:

```python
schema = json_schema('{"type": "string", "minLength": 5}')
```

String inputs are stored directly as shown in [outlines/types/dsl.py:317-318]().

**Sources:** [outlines/types/dsl.py:317-318](), [tests/types/test_dsl.py:427-428]()

### From Pydantic Models

Pydantic models are automatically converted to JSON schemas using Pydantic's `model_json_schema()` method:

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    email: str
    age: int

schema = json_schema(User)
```

The conversion is handled in [outlines/types/dsl.py:319-320]().

**Sources:** [outlines/types/dsl.py:319-320](), [tests/types/test_dsl.py:431-432]()

### From TypedDict

TypedDict classes are converted to JSON schemas using Pydantic's `TypeAdapter`:

```python
from typing import TypedDict

class UserDict(TypedDict):
    name: str
    email: str
    age: int

schema = json_schema(UserDict)
```

The conversion uses `TypeAdapter(schema).json_schema()` as shown in [outlines/types/dsl.py:321-322]().

**Sources:** [outlines/types/dsl.py:321-322](), [tests/types/test_dsl.py:435-436]()

### From Dataclasses

Dataclasses are also supported via `TypeAdapter`:

```python
from dataclasses import dataclass

@dataclass
class User:
    name: str
    email: str
    age: int

schema = json_schema(User)
```

The conversion is handled in [outlines/types/dsl.py:323-324]().

**Sources:** [outlines/types/dsl.py:323-324](), [tests/types/test_dsl.py:439-440]()

### From genSON SchemaBuilder

The `genSON` library's `SchemaBuilder` allows building schemas from examples:

```python
from genson import SchemaBuilder

builder = SchemaBuilder()
builder.add_object({"name": "Alice", "age": 30})
builder.add_object({"name": "Bob", "age": 25})

schema = json_schema(builder)
```

The `SchemaBuilder.to_json()` method is called internally as shown in [outlines/types/dsl.py:325-326]().

**Sources:** [outlines/types/dsl.py:325-326](), [tests/types/test_dsl.py:443-444]()

### From Files

JSON schemas can be loaded from `.json` files:

```python
schema = JsonSchema.from_file("path/to/schema.json")
```

This is implemented in [outlines/types/dsl.py:461-477]() and reads the file using `json.load()`.

**Sources:** [outlines/types/dsl.py:461-477](), [tests/types/test_dsl.py:499-515]()

---

## Schema Conversion Flow

The following diagram illustrates how different input formats are converted to the internal JSON schema string representation:

```mermaid
graph TD
    Dict["dict<br/>{type: object, ...}"] --> JsonDumps["json.dumps()"]
    Str["str<br/>'{type: object, ...}'"] --> Direct["Direct storage"]
    Pydantic["BaseModel<br/>class User(BaseModel)"] --> ModelJsonSchema["model_json_schema()"]
    TypedDict["TypedDict<br/>class UserDict(TypedDict)"] --> TypeAdapter1["TypeAdapter.json_schema()"]
    Dataclass["@dataclass<br/>class User"] --> TypeAdapter2["TypeAdapter.json_schema()"]
    SchemaBuilder["SchemaBuilder<br/>builder.add_object()"] --> ToJson["to_json()"]
    
    JsonDumps --> SchemaStr["schema: str<br/>Stored in JsonSchema"]
    Direct --> SchemaStr
    ModelJsonSchema --> JsonDumps2["json.dumps()"]
    JsonDumps2 --> SchemaStr
    TypeAdapter1 --> JsonDumps3["json.dumps()"]
    JsonDumps3 --> SchemaStr
    TypeAdapter2 --> JsonDumps4["json.dumps()"]
    JsonDumps4 --> SchemaStr
    ToJson --> SchemaStr
    
    SchemaStr --> Validation["jsonschema.Draft7Validator<br/>check_schema()"]
```

**Sources:** [outlines/types/dsl.py:294-339]()

---

## Schema Conversion Utilities

Outlines provides utilities to convert between different Python type representations. These are particularly useful when working with different frameworks or when you need a specific type format.

### The convert_to Method

The `JsonSchema.convert_to()` class method converts between different schema representations:

```python
# Convert JsonSchema to Pydantic model
pydantic_model = JsonSchema.convert_to(schema, ["pydantic"])

# Convert JsonSchema to TypedDict
typed_dict = JsonSchema.convert_to(schema, ["typeddict"])

# Convert JsonSchema to dataclass
dataclass_type = JsonSchema.convert_to(schema, ["dataclass"])

# Convert to string or dict
schema_str = JsonSchema.convert_to(schema, ["str"])
schema_dict = JsonSchema.convert_to(schema, ["dict"])
```

The method is defined in [outlines/types/dsl.py:364-442]() and tries each target type in order until one succeeds.

**Sources:** [outlines/types/dsl.py:364-442](), [tests/types/test_dsl.py:460-473]()

### Conversion Helper Functions

The [outlines/types/json_schema_utils.py]() module provides three main conversion functions:

#### json_schema_dict_to_pydantic

Converts a JSON schema dictionary to a Pydantic `BaseModel` class:

```python
from outlines.types.json_schema_utils import json_schema_dict_to_pydantic

schema_dict = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer"}
    },
    "required": ["name"]
}

PydanticModel = json_schema_dict_to_pydantic(schema_dict, "User")
```

Implemented in [outlines/types/json_schema_utils.py:100-131](), this function uses `pydantic.create_model()` to dynamically create a model class.

**Sources:** [outlines/types/json_schema_utils.py:100-131](), [tests/types/test_json_schema_utils.py:170-187]()

#### json_schema_dict_to_typeddict

Converts a JSON schema dictionary to a `TypedDict`:

```python
from outlines.types.json_schema_utils import json_schema_dict_to_typeddict

UserDict = json_schema_dict_to_typeddict(schema_dict, "User")
```

Implemented in [outlines/types/json_schema_utils.py:67-97](), this function constructs a TypedDict with appropriate annotations.

**Sources:** [outlines/types/json_schema_utils.py:67-97](), [tests/types/test_json_schema_utils.py:100-117]()

#### json_schema_dict_to_dataclass

Converts a JSON schema dictionary to a dataclass:

```python
from outlines.types.json_schema_utils import json_schema_dict_to_dataclass

UserDataclass = json_schema_dict_to_dataclass(schema_dict, "User")
```

Implemented in [outlines/types/json_schema_utils.py:134-175](), this function creates a dataclass with appropriate field annotations and defaults.

**Sources:** [outlines/types/json_schema_utils.py:134-175](), [tests/types/test_json_schema_utils.py:245-263]()

### schema_type_to_python Helper

The `schema_type_to_python()` function in [outlines/types/json_schema_utils.py:15-64]() recursively converts JSON schema type specifications to Python type annotations. It handles:

- Basic types: `string` → `str`, `integer` → `int`, `number` → `float`, `boolean` → `bool`
- Arrays: `{"type": "array", "items": {...}}` → `List[ItemType]`
- Enums: `{"enum": ["a", "b"]}` → `Literal["a", "b"]`
- Nested objects: Recursively converts using the appropriate conversion function (`json_schema_dict_to_pydantic`, `json_schema_dict_to_typeddict`, or `json_schema_dict_to_dataclass`).

**Sources:** [outlines/types/json_schema_utils.py:15-64](), [tests/types/test_json_schema_utils.py:21-98]()

---

## Python Types to JSON Schema Conversion

The `python_types_to_terms()` function in [outlines/types/dsl.py:707-798]() automatically converts Python types to `Term` instances, including `JsonSchema` terms for structured types.

### Conversion Diagram

```mermaid
graph LR
    PydanticModel["Pydantic BaseModel"] --> CheckStructured["is_pydantic_model()"]
    TypedDict["TypedDict"] --> CheckStructured2["is_typed_dict()"]
    Dataclass["@dataclass"] --> CheckStructured3["is_dataclass()"]
    SchemaBuilder["SchemaBuilder"] --> CheckGenson["is_genson_schema_builder()"]
    Callable["Callable/Function"] --> CheckCallable["is_callable()"]
    
    CheckStructured --> TypeAdapterConvert["TypeAdapter(type).json_schema()"]
    CheckStructured2 --> TypeAdapterConvert
    CheckStructured3 --> TypeAdapterConvert
    CheckGenson --> GensonToJson["schema_builder.to_json()"]
    CheckCallable --> GetSchemaFromSig["get_schema_from_signature()"]
    
    TypeAdapterConvert --> CreateJsonSchema["JsonSchema(schema)"]
    GensonToJson --> CreateJsonSchema
    GetSchemaFromSig --> CreateJsonSchema
```

**Sources:** [outlines/types/dsl.py:757-792]()

### Structured Type Handling

When `python_types_to_terms()` encounters a structured type, it follows this process:

1. **Type Detection** - Uses type checking functions from [outlines/types/utils.py]():
   - `is_pydantic_model()` - [outlines/types/utils.py:131-136]()
   - `is_typed_dict()` - [outlines/types/utils.py:127-128]()
   - `is_dataclass()` - [outlines/types/utils.py:123-124]()
   - `is_genson_schema_builder()` - [outlines/types/utils.py:139-140]()

2. **Schema Generation** - Creates a JSON schema using `TypeAdapter` or native methods:
   ```python
   schema = TypeAdapter(ptype).json_schema()
   return JsonSchema(schema)
   ```
   
   As shown in [outlines/types/dsl.py:764-765]().

3. **Function Signatures** - For callable objects, extracts parameters to create a schema:
   ```python
   return JsonSchema(get_schema_from_signature(ptype))
   ```
   
   Using `get_schema_from_signature()` from [outlines/types/utils.py:168-193]().

**Sources:** [outlines/types/dsl.py:757-792](), [outlines/types/utils.py:123-148](), [tests/types/test_dsl.py:541-607]()

---

## Schema Validation

JSON schemas are validated during initialization using the `jsonschema` library. The validation occurs in the `__post_init__` method as shown in [outlines/types/dsl.py:338-339]():

```python
def __post_init__(self):
    jsonschema.Draft7Validator.check_schema(json.loads(self.schema))
```

This ensures that the schema conforms to JSON Schema Draft 7 specification. If the schema is invalid, a `jsonschema.exceptions.SchemaError` is raised.

**Sources:** [outlines/types/dsl.py:338-339]()

---

## Checking JSON Schema Types

The `JsonSchema.is_json_schema()` class method determines whether an object is a JSON schema type:

```python
JsonSchema.is_json_schema(my_schema)  # Returns bool
```

Defined in [outlines/types/dsl.py:342-362](), this method returns `True` for:
- `JsonSchema` instances
- Pydantic `BaseModel` classes
- `TypedDict` classes
- Dataclass types
- `SchemaBuilder` instances

**Sources:** [outlines/types/dsl.py:342-362](), [tests/types/test_dsl.py:450-458]()

---

## Regex Conversion

When a `JsonSchema` term is converted to a regex pattern for steerable model generation, the conversion uses the `outlines_core` library. The process is defined in the `to_regex()` function at [outlines/types/dsl.py:919-921]():

```python
elif isinstance(term, JsonSchema):
    regex_str = outlines_core.json_schema.build_regex_from_schema(
        term.schema, term.whitespace_pattern
    )
    return f"({regex_str})"
```

The `build_regex_from_schema()` function from `outlines_core` compiles the JSON schema into a regular expression that matches valid JSON conforming to the schema. This regex is then used by the backend to constrain token generation.

**Sources:** [outlines/types/dsl.py:899-948](), [tests/types/test_to_regex.py:34-38]()

---

## Integration with the Generation Pipeline

The following diagram shows how `JsonSchema` terms are used in the structured generation pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Generator
    participant python_types_to_terms
    participant JsonSchema
    participant Backend["OutlinesCore/XGrammar/LLGuidance"]
    
    User->>Generator: model(prompt, PydanticModel)
    Generator->>python_types_to_terms: convert(PydanticModel)
    python_types_to_terms->>JsonSchema: JsonSchema(schema)
    JsonSchema->>JsonSchema: validate schema
    JsonSchema-->>python_types_to_terms: JsonSchema term
    python_types_to_terms-->>Generator: JsonSchema term
    
    Generator->>Backend: get_logits_processor(JsonSchema)
    Backend->>JsonSchema: to_regex(JsonSchema)
    JsonSchema->>Backend: regex pattern
    Backend-->>Generator: LogitsProcessor
    
    Generator->>Generator: generate with constraints
    Generator-->>User: valid JSON output
```

**Sources:** [outlines/types/dsl.py:707-798](), [outlines/types/dsl.py:899-948]()

---

## Common Usage Patterns

### Nested Object Schemas

JSON schemas support nested objects, which are automatically handled:

```python
from pydantic import BaseModel

class Address(BaseModel):
    street: str
    city: str
    zipcode: str

class Person(BaseModel):
    name: str
    age: int
    address: Address

schema = json_schema(Person)
```

The nested `Address` model is automatically included in the schema as shown by the Pydantic `model_json_schema()` conversion.

**Sources:** [outlines/types/dsl.py:319-320](), [tests/types/test_json_schema_utils.py:143-167]()

### Optional Fields

Optional fields are handled correctly in all conversion methods:

```python
from typing import Optional
from pydantic import BaseModel

class User(BaseModel):
    name: str
    email: Optional[str] = None
    age: Optional[int] = None

schema = json_schema(User)
```

The schema will mark `name` as required while `email` and `age` are optional, as determined by Pydantic's schema generation.

**Sources:** [tests/types/test_dsl.py:411-420]()

### Array Types

Arrays are supported in JSON schemas:

```python
from typing import List
from pydantic import BaseModel

class Tags(BaseModel):
    items: List[str]

schema = json_schema(Tags)
```

The schema will specify an array type with string items.

**Sources:** [outlines/types/json_schema_utils.py:48-54](), [tests/types/test_json_schema_utils.py:36-50]()

### Enum/Literal Types

Enums and literals are represented in the schema:

```python
from typing import Literal
from pydantic import BaseModel

class Config(BaseModel):
    mode: Literal["development", "production", "test"]

schema = json_schema(Config)
```

The schema will include an `enum` constraint for the `mode` field.

**Sources:** [outlines/types/json_schema_utils.py:34-36](), [tests/types/test_json_schema_utils.py:30-33]()

---

## Summary Table

| Input Type | Conversion Method | File Location |
|------------|------------------|---------------|
| `dict` | `json.dumps()` | [outlines/types/dsl.py:315-316]() |
| `str` | Direct storage | [outlines/types/dsl.py:317-318]() |
| `BaseModel` | `model_json_schema()` | [outlines/types/dsl.py:319-320]() |
| `TypedDict` | `TypeAdapter.json_schema()` | [outlines/types/dsl.py:321-322]() |
| `@dataclass` | `TypeAdapter.json_schema()` | [outlines/types/dsl.py:323-324]() |
| `SchemaBuilder` | `to_json()` | [outlines/types/dsl.py:325-326]() |
| `.json` file | `json.load()` | [outlines/types/dsl.py:461-477]() |

**Sources:** [outlines/types/dsl.py:294-336](), [outlines/types/dsl.py:461-477]()

---

# Page: Regex-Guided Generation

# Regex-Guided Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/utility/regex_dsl.md](docs/features/utility/regex_dsl.md)
- [docs/guide/getting_started.md](docs/guide/getting_started.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/types/test_custom_types.py](tests/types/test_custom_types.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)

</details>



This page documents regex-based output constraints in Outlines. Regex-guided generation allows you to specify output patterns using regular expressions, ensuring the LLM generates text that matches your desired format. For JSON-based constraints, see [JSON Schema Generation](3.2). For context-free grammars, see [Grammar-Based Generation](3.4). For simple choice constraints, see [Type Constraints and Choices](3.5).

## Overview

Regex-guided generation works by compiling regular expression patterns into finite state machines (FSMs) that mask invalid tokens during generation. This ensures that only tokens leading to valid pattern matches are sampled. The system supports both pre-defined regex types for common patterns and custom regex patterns for specialized needs.

**Applicable Model Types:**
- **Local Models** (Transformers, LlamaCpp, MLXLM): Full support via client-side FSM constraint enforcement.
- **API Models**: Limited support - some providers like vLLM support regex constraints server-side, but most API-based models (OpenAI, Gemini, Anthropic) do not support regex constraints directly.

Sources: [outlines/types/dsl.py:1-13](), [outlines/types/__init__.py:1-91]()

## The Regex Class

The `Regex` class is a core `Term` type in the DSL representing a regular expression pattern. It inherits from `Term` and can be combined with other terms to create complex constraints.

```mermaid
graph TB
    Term["Term<br/>(outlines.types.dsl.Term)"]
    Regex["Regex<br/>(outlines.types.dsl.Regex)"]
    String["String<br/>(outlines.types.dsl.String)"]
    JsonSchema["JsonSchema<br/>(outlines.types.dsl.JsonSchema)"]
    Alternatives["Alternatives<br/>(outlines.types.dsl.Alternatives)"]
    Sequence["Sequence<br/>(outlines.types.dsl.Sequence)"]
    
    Term --> Regex
    Term --> String
    Term --> JsonSchema
    Term --> Alternatives
    Term --> Sequence
    
    Regex -.->|"to_regex()"| FSMPattern["Regex String Pattern"]
    String -.->|"to_regex()"| FSMPattern
    Alternatives -.->|"to_regex()"| FSMPattern
    Sequence -.->|"to_regex()"| FSMPattern
```

**Diagram: Regex in the Term Hierarchy**

The `Regex` class has these key components:

| Component | Type | Description |
|-----------|------|-------------|
| `pattern` | `str` | The regular expression pattern as a string [outlines/types/dsl.py:231]() |
| `validate()` | method | Validates that a string matches the pattern using `re.fullmatch` [outlines/types/dsl.py:144-151]() |
| `matches()` | method | Checks if a value is in the language defined by the regex [outlines/types/dsl.py:153-164]() |
| `__get_pydantic_json_schema__()` | method | Returns JSON Schema representation with `"pattern"` keyword [outlines/types/dsl.py:139-142]() |

Sources: [outlines/types/dsl.py:222-239]()

### Creating Regex Instances

```python
from outlines.types import Regex, regex

# Using the class directly
phone_pattern = Regex(r"\d{3}-\d{3}-\d{4}")

# Using the factory function
phone_pattern = regex(r"\d{3}-\d{3}-\d{4}")
```

Sources: [outlines/types/dsl.py:646-647](), [outlines/types/__init__.py:4-19]()

## Pre-defined Regex Types

Outlines provides pre-defined `Regex` instances for common patterns in `outlines.types`:

### Python Types

| Type | Pattern | Example Match |
|------|---------|---------------|
| `string` | `"[^"]*"` | `"hello"` |
| `integer` | `[+-]?(0\|[1-9][0-9]*)` | `42`, `-17` |
| `boolean` | `(True\|False)` | `True` |
| `number` | `{integer}(\.[0-9]+)?([eE][+-][0-9]+)?` | `3.14`, `1e-5` |
| `date` | `(\d{4})-(0[1-9]\|1[0-2])-([0-2][0-9]\|3[0-1])` | `2024-01-15` |
| `time` | `([0-1][0-9]\|2[0-3]):([0-5][0-9]):([0-5][0-9])` | `14:30:00` |
| `datetime` | `{date}(\s){time}` | `2024-01-15 14:30:00` |

Sources: [outlines/types/__init__.py:95-101]()

### Basic Regex Types

| Type | Pattern | Example Match |
|------|---------|---------------|
| `digit` | `\d` | `5` |
| `char` | `\w` | `a`, `_` |
| `newline` | `(\r\n\|\r\|\n)` | Platform-specific newlines |
| `whitespace` | `\s` | Space, tab, newline |
| `hex_str` | `(0x)?[a-fA-F0-9]+` | `0xFF`, `DEADBEEF` |
| `uuid4` | `[a-fA-F0-9]{8}-...` | `550e8400-e29b-41d4-a716-446655440000` |
| `ipv4` | `((25[0-5]\|...){3}(...))` | `192.168.1.1` |

Sources: [outlines/types/__init__.py:104-119]()

### Document-Specific Types

| Type | Pattern | Description |
|------|---------|-------------|
| `sentence` | `[A-Z].*\s*[.!?]` | Starts with capital, ends with punctuation |
| `paragraph` | `{sentence}(?:\s+{sentence})*\n+` | Sequence of sentences ending in newline |
| `email` | RFC 5322 compliant | `user@example.com` |
| `isbn` | ISBN-10 or ISBN-13 | `978-0-123456-78-9` |

Sources: [outlines/types/__init__.py:122-140]()

## Regex DSL Operations

Regex terms can be combined using DSL operators that generate complex `Term` trees.

```mermaid
graph LR
    RegexA["Regex('dog|cat')"]
    String["String('fish')"]
    RegexB["Regex('[0-9]+')"]
    
    RegexA -->|"+"| Seq1["Sequence<br/>(outlines.types.dsl.Sequence)"]
    String -->|"+"| Seq1
    
    RegexA -->|"|"| Alt1["Alternatives<br/>(outlines.types.dsl.Alternatives)"]
    RegexB -->|"|"| Alt1
    
    Seq1 -->|to_regex| SeqPattern["(dog|cat)fish"]
    Alt1 -->|to_regex| AltPattern["(dog|cat|[0-9]+)"]
```

**Diagram: Combining Regex with DSL Operators**

### Sequence (Concatenation)
The `+` operator on a `Term` creates a `Sequence` [outlines/types/dsl.py:104-108]().

```python
from outlines.types import Regex, String
pattern = Regex("dog|cat") + String("fish") # (dog|cat)fish
```

### Alternatives (Choice)
The `|` operator creates an `Alternatives` term [outlines/types/dsl.py:116-120]().

```python
from outlines.types import Regex, either
pattern = Regex("[0-9]+") | Regex("[a-z]+") # ([0-9]+|[a-z]+)
```

### Quantifiers
Quantifiers are available as methods on `Term` [outlines/types/dsl.py:188-208]():
- `zero_or_more()`: `KleeneStar` [outlines/types/dsl.py:206-207]()
- `one_or_more()`: `KleenePlus` [outlines/types/dsl.py:203-204]()
- `optional()`: `Optional` [outlines/types/dsl.py:188-189]()
- `exactly(count)`: `QuantifyExact` [outlines/types/dsl.py:191-192]()
- `between(min, max)`: `QuantifyBetween` [outlines/types/dsl.py:200-201]()

## Conversion to Backend Format

The `to_regex()` function recursively converts `Term` instances into the final regex string required by the FSM builder.

```mermaid
graph TB
    subgraph "DSL Layer"
        RegexTerm["Regex Term"]
        StringTerm["String Term"]
        SeqTerm["Sequence Term"]
    end
    
    subgraph "Logic Layer"
        ToRegex["to_regex()<br/>(outlines.types.dsl.to_regex)"]
    end
    
    subgraph "Inference Layer"
        RegexString["Regex String"]
        LogitsProcessor["OutlinesLogitsProcessor<br/>(outlines.processors.OutlinesLogitsProcessor)"]
        Model["SteerableGenerator"]
    end
    
    RegexTerm --> ToRegex
    StringTerm --> ToRegex
    SeqTerm --> ToRegex
    
    ToRegex --> RegexString
    RegexString --> LogitsProcessor
    LogitsProcessor --> Model
```

**Diagram: Regex to FSM Conversion Pipeline**

### Conversion Rules
| Term Type | Conversion Rule [outlines/types/dsl.py:899-948]() |
|-----------|---------------------------------------------------|
| `String` | Escapes special regex characters using `re.escape`. |
| `Regex` | Wraps the pattern in parentheses `(pattern)`. |
| `Sequence` | Concatenates sub-terms. |
| `Alternatives` | Joins sub-terms with `|` and wraps in `()`. |
| `KleeneStar` | Appends `*`. |
| `QuantifyExact`| Appends `{count}`. |

Sources: [outlines/types/dsl.py:899-948]()

## Usage with Models

### Local Models (Full Support)
For local models (Transformers, LlamaCpp, MLXLM), regex constraints are enforced client-side via a `LogitsProcessor` that uses the compiled FSM to mask invalid tokens.

```python
from outlines import Generator
from outlines.models import transformers
from outlines.types import Regex

model = transformers("microsoft/Phi-3-mini-4k-instruct")
phone_number = Regex(r"\d{3}-\d{3}-\d{4}")
generator = Generator(model)

result = generator.generate("What is your phone number?", output_type=phone_number)
```

### API Models
Most API-based models (OpenAI, Gemini, Anthropic) do not support regex constraints directly. However, the `JsonSchema` term uses `build_regex_from_schema` from `outlines_core` to enforce constraints for structured JSON generation [outlines/types/dsl.py:40]().

Sources: [outlines/types/dsl.py:40](), [outlines/types/dsl.py:142]()

## Validation in Pydantic Models

`Regex` terms can be used as field types in Pydantic models. They implement `__get_pydantic_json_schema__` to translate the DSL term into a JSON Schema "pattern" keyword.

```python
from pydantic import BaseModel
from outlines.types import Regex

ZipCode = Regex(r"\d{5}(-\d{4})?")

class Address(BaseModel):
    zip_code: ZipCode

# schema['properties']['zip_code']['pattern'] == "\\d{5}(-\\d{4})?"
```

Sources: [outlines/types/dsl.py:139-143](), [tests/types/test_dsl.py:345-376]()

## Integration with Type System

The function `python_types_to_terms` maps standard Python types and values to regex-based `Term` objects:
- `str` maps to `types.string` [outlines/types/dsl.py:734]().
- `int` maps to `types.integer` [outlines/types/dsl.py:736]().
- Literal values (e.g., `42`) are converted to exact-match `Regex` patterns [outlines/types/dsl.py:752-755]().

Sources: [outlines/types/dsl.py:707-798]()

---

# Page: Grammar-Based Generation

# Grammar-Based Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/applications.py](outlines/applications.py)
- [outlines/grammars.py](outlines/grammars.py)
- [outlines/grammars/arithmetic.lark](outlines/grammars/arithmetic.lark)
- [outlines/grammars/common.lark](outlines/grammars/common.lark)
- [outlines/grammars/json.lark](outlines/grammars/json.lark)
- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/test_applications.py](tests/test_applications.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)

</details>



## Purpose and Scope

Grammar-based generation in Outlines allows you to constrain LLM outputs using context-free grammars (CFGs) specified in Extended Backus-Naur Form (EBNF) notation. This approach provides maximum expressiveness for defining structured output formats that go beyond what can be easily expressed with regular expressions or JSON schemas.

This page covers the `CFG` Term type, EBNF syntax for defining grammars, grammar compilation, and how backends enforce grammar constraints. For information about:
- Regular expression-based constraints, see [Regex-Guided Generation](#3.3)
- JSON schema constraints, see [JSON Schema Generation](#3.2)
- Backend selection and constraint enforcement algorithms, see [Structured Generation Backends](#4.3)

---

## What are Context-Free Grammars?

Context-free grammars (CFGs) are formal language specifications that define valid sequences of tokens through production rules. Unlike regular expressions which describe patterns, CFGs can express recursive and nested structures, making them ideal for:

- Programming language syntax
- Mathematical expressions with operator precedence
- Nested data structures (lists, trees)
- Domain-specific languages (DSLs)
- Any format requiring balanced delimiters or recursive patterns

### Grammar Structure

```mermaid
graph TD
    Grammar["CFG Grammar Definition"]
    Rules["Production Rules"]
    Terminals["Terminal Symbols<br/>(literal tokens)"]
    NonTerminals["Non-Terminal Symbols<br/>(rule names)"]
    StartSymbol["Start Symbol<br/>(entry point)"]
    
    Grammar --> Rules
    Rules --> NonTerminals
    Rules --> Terminals
    Grammar --> StartSymbol
    
    NonTerminals -->|"can reference"| NonTerminals
    NonTerminals -->|"can expand to"| Terminals
```

**Sources:** [outlines/types/dsl.py:241-257]()

---

## The CFG Term Type

The `CFG` class is a `Term` subclass that represents context-free grammar constraints in the Outlines type system. It serves as the primary container for EBNF definitions.

### Class Definition

| Attribute | Type | Description |
|-----------|------|-------------|
| `definition` | `str` | The EBNF grammar definition as a string |

### Key Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(definition: str)` | Create a CFG from a grammar string |
| `from_file` | `(path: str) -> CFG` | Load grammar definition from a file |
| `__eq__` | `(other) -> bool` | Compare grammars by definition equality |

**Sources:** [outlines/types/dsl.py:241-281]()

---

## EBNF Syntax for Grammar Definitions

Outlines uses Extended Backus-Naur Form (EBNF) for grammar specifications. This syntax extends traditional BNF with additional operators for common patterns.

### Basic EBNF Elements

| Syntax | Meaning | Example |
|--------|---------|---------|
| `rule_name:` | Define a production rule | `expr: term` |
| `"literal"` | Terminal string literal | `"+"` or `"while"` |
| `\|` | Alternative productions | `expr: term \| factor` |
| `?` | Optional (0 or 1) | `sign? digit` |
| `*` | Zero or more repetitions | `digit*` |
| `+` | One or more repetitions | `digit+` |
| `( )` | Grouping | `("+" \| "-") term` |
| `?rule_name:` | Inline rule (not in parse tree) | `?start: expr` |

### Example: Arithmetic Expression Grammar

```python
from outlines.types import cfg

arithmetic_grammar = cfg("""
?start: expr

?expr: term
     | expr "+" term -> add
     | expr "-" term -> sub

?term: factor
     | term "*" factor -> mul
     | term "/" factor -> div

?factor: NUMBER
       | "(" expr ")"

%import common.NUMBER
""")
```

This grammar:
- Defines operator precedence (multiplication before addition)
- Supports parenthesized sub-expressions
- Uses the `?` prefix to inline rules (flatten parse tree)
- Imports the standard `NUMBER` terminal from `common.lark`
- Uses `->` annotations for parse tree node names

**Sources:** [outlines/grammars/arithmetic.lark:1-19](), [tests/types/test_dsl.py:392-404](), [tests/types/test_dsl.py:484-497]()

---

## Creating CFG Instances

### Method 1: From String Definition

The most direct way is using the `cfg()` factory function or `CFG` constructor:

```python
from outlines.types import cfg, CFG

# Using factory function
grammar = cfg("""
?start: greeting

greeting: "Hello" name "!"
name: /[A-Za-z]+/
""")

# Using constructor directly
grammar = CFG("""
?start: greeting

greeting: "Hello" name "!"
name: /[A-Za-z]+/
""")
```

### Method 2: From File

For complex grammars, load from external files using the `from_file` class method:

```python
from outlines.types import CFG

# Load from .ebnf or .lark file
grammar = CFG.from_file("path/to/grammar.lark")
```

### Method 3: Using Built-in Grammars

Outlines provides predefined grammars for common formats like JSON and Arithmetic via the `outlines.grammars` module:

```python
from outlines import grammars
from outlines.types import CFG

# Use built-in JSON grammar
json_grammar = CFG(grammars.json)
```

**Sources:** [outlines/types/dsl.py:264-281](), [outlines/types/__init__.py:4-19](), [outlines/grammars.py:32-34]()

---

## Grammar Compilation and Backend Processing

The transformation from a grammar string to a functional constraint involves several layers of the Outlines architecture.

```mermaid
sequenceDiagram
    participant User
    participant App as "Application"
    participant Gen as "Generator"
    participant Backend as "Structured Backend<br/>(OutlinesCore/XGrammar)"
    participant Model as "SteerableModel"
    
    User->>App: "__call__(model, vars)"
    App->>Gen: "Generator(model, CFG)"
    Gen->>Backend: "get_logits_processor(CFG)"
    Backend->>Backend: "Compile EBNF to FSM/Parser"
    Backend-->>Gen: "OutlinesLogitsProcessor"
    Gen-->>App: "SteerableGenerator"
    
    App->>Gen: "__call__(prompt)"
    loop Generation Loop
        Gen->>Model: "forward(tokens)"
        Model-->>Gen: "logits"
        Gen->>Backend: "process_logits(logits)"
        Backend->>Backend: "Apply grammar mask"
        Backend-->>Gen: "masked_logits"
        Gen->>Model: "sample(masked_logits)"
    end
    Gen-->>User: "Final String"
```

### Backend-Specific Processing

Different backends handle CFG compilation differently:

| Backend | Grammar Processing | Algorithm |
|---------|-------------------|-----------|
| **OutlinesCore** | Converts CFG to equivalent FSM | State machine construction from grammar |
| **XGrammar** | Uses NVIDIA's grammar compiler | Grammar-based token filtering with incremental parsing |
| **LLGuidance** | Uses Microsoft's LLMatcher | Constraint satisfaction with grammar matchers |

**Sources:** [outlines/applications.py:101-103](), [outlines/types/dsl.py:241-257](), [outlines/grammars.py:8-29]()

---

## Integration with Python Types

The type system automatically converts certain Python types to CFG constraints when standard JSON schema generation is insufficient.

### Automatic CFG Generation

The `python_types_to_terms` utility maps Python `dict` and other complex types to the built-in JSON grammar when applicable.

```python
from outlines.types.dsl import python_types_to_terms
from outlines import grammars
from outlines.types import CFG

# Native dict type → JSON grammar CFG
result = python_types_to_terms(dict)
assert isinstance(result, CFG)
assert result.definition == grammars.json
```

**Sources:** [outlines/types/dsl.py:742-743](), [outlines/grammars.py:33]()

---

## Built-in Grammar Library

Outlines includes a `grammars` module with predefined grammar definitions stored in `.lark` files.

### Available Built-in Grammars

| Grammar | Access | Description |
|---------|--------|-------------|
| **JSON** | `grammars.json` | Complete JSON specification (objects, arrays, strings, numbers, booleans) |
| **Arithmetic** | `grammars.arithmetic` | Basic mathematical expressions with operator precedence |

### Implementation Details

The `read_grammar` function in `outlines/grammars.py` loads these definitions from the `outlines/grammars/` directory.

```python
# outlines/grammars.py
def read_grammar(grammar_file_name: str, base_grammar_path: Path = GRAMMAR_PATH) -> str:
    full_path = base_grammar_path / grammar_file_name
    with open(full_path) as file:
        return file.read()
```

**Sources:** [outlines/grammars.py:8-34](), [outlines/grammars/json.lark:1-20](), [outlines/grammars/arithmetic.lark:1-19]()

---

## Grammar vs. Regex vs. JSON Schema

### When to Use Each Constraint Type

| Constraint Type | Best For | Implementation |
|----------------|----------|-------------|
| **CFG** | Complex recursive structures, DSLs, programming languages | Compiled to specialized parsers or complex FSMs |
| **Regex** | Simple patterns, flat structures, specific string formats | Translated directly to FSMs |
| **JSON Schema** | Structured data objects with known fields | Converted to regex patterns via `build_regex_from_schema` |

```mermaid
graph LR
    subgraph "High Level Types"
        Pydantic["Pydantic/TypedDict"]
        Dict["dict"]
    end

    subgraph "Constraint Terms"
        JS["JsonSchema"]
        CFGTerm["CFG"]
        Reg["Regex"]
    end

    subgraph "Core Constraints"
        FSM["Finite State Machine"]
        Parser["Context-Free Parser"]
    end

    Pydantic --> JS
    Dict --> CFGTerm
    JS --> Reg
    Reg --> FSM
    CFGTerm --> Parser
    CFGTerm -.->|"Simple CFGs"| FSM
```

**Sources:** [outlines/types/dsl.py:40](), [outlines/types/dsl.py:142](), [outlines/types/dsl.py:241-257]()

---

## Validation and Error Handling

### Definition Comparison

The `CFG` class implements `__eq__` to allow the caching system and `Application` class to identify when a grammar has changed, necessitating a new `LogitsProcessor`.

```python
# outlines/types/dsl.py
def __eq__(self, other):
    if isinstance(other, CFG):
        return self.definition == other.definition
    return False
```

### Grammar Syntax Validation

When a `CFG` is initialized, the definition string is stored. Validation typically occurs during the backend compilation phase (e.g., when the `Generator` is instantiated). If the EBNF syntax is invalid (e.g., missing rule separators or undefined non-terminals), the backend will raise a compilation error.

**Sources:** [outlines/types/dsl.py:259-262](), [outlines/applications.py:101-103]()

---

## Advanced Grammar Features

### Common Terminal Library

Outlines grammars frequently import from `common.lark`, which provides robust definitions for standard tokens:

- `DIGIT`, `HEXDIGIT`, `INT`, `DECIMAL`, `FLOAT`, `NUMBER`
- `ESCAPED_STRING`, `UNESCAPED_STRING`
- `LCASE_LETTER`, `UCASE_LETTER`, `LETTER`, `WORD`, `CNAME`
- `WS`, `WS_INLINE`, `NEWLINE`

### Ignore Directives

To handle flexible formatting (like arbitrary whitespace), use the `%ignore` directive:

```ebnf
%import common.WS
%ignore WS
```

This allows the LLM to generate spaces or newlines between grammar-defined tokens without them being explicitly part of every production rule.

**Sources:** [outlines/grammars/common.lark:1-84](), [outlines/grammars/json.lark:19](), [outlines/grammars/arithmetic.lark:18]()

---

# Page: Type Constraints and Choices

# Type Constraints and Choices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/airports.py](outlines/types/airports.py)
- [outlines/types/countries.py](outlines/types/countries.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)
- [tests/types/test_to_regex.py](tests/types/test_to_regex.py)

</details>



This page documents Outlines' support for constraining LLM outputs to select from predefined choices or match specific Python literal/enum types. These constraints are implemented through the type system's `Choice`, `Literal`, and `Enum` handling, which convert type specifications into regular expressions or alternatives that guide generation.

For broader structured generation using JSON schemas, see [JSON Generation (3.2)](#). For pattern-based constraints using regular expressions, see [Regex-Guided Generation (3.3)](#).

## Overview

The type system supports three primary mechanisms for constraining outputs to specific choices:

1.  **Literal types** - `Literal["option1", "option2"]` for compile-time constant values.
2.  **Enum types** - Python `Enum` classes for named choices.
3.  **Choice DSL** - Direct `Choice(items)` instantiation for runtime choice lists.

All three mechanisms are handled by `python_types_to_terms()` which converts them into `Alternatives` or `Choice` term representations.

**Sources:** [outlines/types/dsl.py:707-798]()

## Literal Types

Python's `Literal` type allows specifying a fixed set of allowed values. Outlines converts these into `Alternatives` terms during type processing.

### Usage

```python
from typing import Literal
import outlines

# Define literal type
Sentiment = Literal["Positive", "Negative", "Neutral"]

# Use in generation
model = outlines.models.transformers("gpt2")
generator = outlines.generate.format(model, Sentiment)
result = generator("Review: Great product!")
# result is one of: "Positive", "Negative", "Neutral"
```

### Type Conversion Flow for Literals

**Diagram: Literal Type Processing**

```mermaid
graph TD
    A["Literal['a', 'b', 1]"] --> B["get_args()"]
    B --> C["('a', 'b', 1)"]
    C --> D["_handle_literal()"]
    D --> E["python_types_to_terms() for each arg"]
    E --> F["String('a')"]
    E --> G["String('b')"]
    E --> H["Regex('1')"]
    F --> I["Alternatives([String('a'), String('b'), Regex('1')])"]
    G --> I
    H --> I
    I --> J["to_regex()"]
    J --> K["(a|b|1)"]
```

The conversion process:
1.  `is_literal()` checks if the type is a `Literal` type [[outlines/types/utils.py:119-120]()]
2.  `get_args()` extracts the literal values [[outlines/types/dsl.py:779-781]()]
3.  `_handle_literal()` processes each value through `python_types_to_terms()` [[outlines/types/dsl.py:814-815]()]
4.  String values become `String` terms, numbers become `Regex` terms [[outlines/types/dsl.py:710-725]()]
5.  All alternatives are wrapped in an `Alternatives` term [[outlines/types/dsl.py:815]()]

**Sources:** [outlines/types/dsl.py:779-781](), [outlines/types/dsl.py:814-815](), [outlines/types/utils.py:119-120](), [tests/types/test_dsl.py:644-651]()

### Literal Types with Mixed Values

Literals can contain mixed types including strings, integers, floats, and even enum members:

```python
from typing import Literal
from enum import Enum

class Status(Enum):
    ACTIVE = "active"

# Mixed literal with string, int, and enum
MixedLiteral = Literal["text", 42, Status.ACTIVE]
```

**Sources:** [tests/types/test_dsl.py:644-651]()

## Enum Types

Python `Enum` classes provide named constants and are converted by `python_types_to_terms()` into `Alternatives` containing the enum member values.

### Basic Enum Usage

```python
from enum import Enum
import outlines

class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

model = outlines.models.transformers("gpt2")
generator = outlines.generate.format(model, Priority)
priority = generator("Customer complaint about delayed order")
# priority will be one of the enum value strings
```

### Enum Processing

**Diagram: Enum Type Processing**

```mermaid
graph TD
    A["Enum Class"] --> B["is_enum()"]
    B --> C["_get_enum_members()"]
    C --> D["member.value for each member"]
    D --> E["['low', 'medium', 'high', 'urgent']"]
    E --> F["python_types_to_terms() for each value"]
    F --> G["String('low')"]
    F --> H["String('medium')"]
    F --> I["String('high')"]
    F --> J["String('urgent')"]
    G --> K["Alternatives([...])"]
    H --> K
    I --> K
    J --> K
    K --> L["to_regex()"]
    L --> M["(low|medium|high|urgent)"]
```

The system uses `EnumMeta` check in `is_enum` to identify these types [[outlines/types/utils.py:143-144]()]. The function `_get_enum_members` iterates through the class members to extract values [[outlines/types/dsl.py:801-811]()].

**Sources:** [outlines/types/dsl.py:771-777](), [outlines/types/dsl.py:801-811](), [outlines/types/utils.py:143-144](), [tests/types/test_dsl.py:609-630]()

### Specialized Enum Types

Outlines provides pre-defined Enums for common domain-specific data:
*   **Countries**: `Alpha2`, `Alpha3`, `Numeric`, `Name`, and `Flag` enums derived from ISO 3166 [[outlines/types/countries.py:18-32]()].
*   **Airports**: `IATA` enum containing valid airport codes [[outlines/types/airports.py:7-10]()].

**Sources:** [outlines/types/countries.py:1-33](), [outlines/types/airports.py:1-11]()

## Choice DSL Class

The `Choice` class is a direct DSL construct for specifying a list of allowed items at runtime.

### Definition

The `Choice` class is defined as a `Term` subclass:

```python
@dataclass
class Choice(Term):
    """Class representing a choice between different items.
    
    Parameters
    ----------
    items
        The items to choose from.
    """
    items: List[Any]
```

**Sources:** [outlines/types/dsl.py:480-497]()

### Choice to Regex Conversion

**Diagram: Choice Class to Regex Conversion**

```mermaid
graph TD
    A["Choice(['a', 'b', 'c'])"] --> B["to_regex(choice)"]
    B --> C["for item in choice.items"]
    C --> D["python_types_to_terms(item)"]
    D --> E["to_regex() for each term"]
    E --> F["'a', 'b', 'c'"]
    F --> G["'|'.join(regexes)"]
    G --> H["(a|b|c)"]
```

The `to_regex()` function handles `Choice` terms by converting each item to a term via `python_types_to_terms`, then to regex, and joining with alternation [[outlines/types/dsl.py:922-924]()].

**Sources:** [outlines/types/dsl.py:922-924](), [tests/types/test_to_regex.py:40-44]()

## Integration with FSM System

Both type and choice constraints ultimately rely on the finite state machine constraint system.

**Diagram: Natural Language to Code Entity Space (Constraints)**

```mermaid
graph LR
    subgraph "Natural Language Space"
    NL1["'Select from A, B, or C'"]
    NL2["'Must be an Integer'"]
    end

    subgraph "Code Entity Space"
    NL1 --> ChoiceClass["Choice(['A', 'B', 'C'])"]
    NL2 --> IntRegex["outlines.types.integer"]
    
    ChoiceClass --> ToRegex["outlines.types.dsl.to_regex()"]
    IntRegex --> ToRegex
    
    ToRegex --> Pattern["Regex Pattern"]
    Pattern --> Guide["outlines_core.fsm.guide.RegexGuide"]
    Guide --> Processor["outlines.generate.logits_process.RegexLogitsProcessor"]
    end
```

**Sources:** [outlines/types/dsl.py:82-152](), [outlines/types/__init__.py:95-101](), [outlines/types/dsl.py:864-930]()

## Type-to-Python Utility

When dealing with JSON Schemas that contain enums, Outlines provides `schema_type_to_python` to convert those schema definitions back into Python `Literal` types.

```python
from outlines.types.json_schema_utils import schema_type_to_python

schema = {"enum": ["red", "green", "blue"]}
python_type = schema_type_to_python(schema, "pydantic")
# python_type is Literal["red", "green", "blue"]
```

**Sources:** [outlines/types/json_schema_utils.py:34-36](), [tests/types/test_json_schema_utils.py:30-33]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/architecture.md](docs/guide/architecture.md)
- [outlines/generator.py](outlines/generator.py)
- [outlines/models/base.py](outlines/models/base.py)
- [tests/test_generator.py](tests/test_generator.py)

</details>



## Purpose and Scope

This document provides a technical deep dive into the internal architecture of the Outlines library. It explains the core components that enable structured text generation: the Generator interface, type adapter pattern, backend implementations, and tokenizer protocol.

For information about specific model integrations and their capabilities, see [Model Integrations](#2). For details on how output types are defined and converted, see [Type System and DSL](#3.1).

---

## Architecture Overview

The Outlines architecture consists of four distinct layers that separate concerns and enable extensibility:

```mermaid
graph TB
    subgraph UserLayer["User Interface Layer"]
        Generator["Generator<br/>(SteerableGenerator / BlackBoxGenerator)"]
        Application["Application<br/>(Prompt + OutputType)"]
    end
    
    subgraph TypeLayer["Type System Layer"]
        DSL["Type DSL (Term)"]
        PythonTypesToTerms["python_types_to_terms()"]
        Terms["Term Types<br/>(JsonSchema, Regex, CFG)"]
    end
    
    subgraph ModelLayer["Model Integration Layer"]
        TypeAdapter["ModelTypeAdapter"]
        ModelWrapper["Model Wrapper Classes (outlines.models.base.Model)"]
        UnderlyingAPI["Underlying APIs/Libraries"]
    end
    
    subgraph ConstraintLayer["Constraint Enforcement Layer"]
        BackendFactory["Backend Factory"]
        LogitsProcessor["OutlinesLogitsProcessor"]
        FSMEngine["FSM/Grammar Engines"]
    end
    
    Generator --> PythonTypesToTerms
    PythonTypesToTerms --> Terms
    Generator --> TypeAdapter
    TypeAdapter --> ModelWrapper
    ModelWrapper --> UnderlyingAPI
    
    Terms --> BackendFactory
    BackendFactory --> LogitsProcessor
    LogitsProcessor --> FSMEngine
    
    TypeAdapter -.->|"formats output_type"| Terms
    LogitsProcessor -.->|"constrains tokens"| ModelWrapper
```

**Sources:** [outlines/models/base.py:1-122](), [outlines/generator.py:1-255](), [docs/guide/architecture.md:9-135]()

### Layer Responsibilities

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **User Interface** | `Generator`, `Application` | Provides simple API for users to specify prompts and output types [outlines/generator.py:1-255]() |
| **Type System** | `python_types_to_terms()`, `Term` classes | Converts Python types to internal constraint representations [outlines/types/dsl.py:119-155]() |
| **Model Integration** | `ModelTypeAdapter`, model wrappers | Handles model-specific formatting and API communication [outlines/models/base.py:7-60]() |
| **Constraint Enforcement** | Backends, `LogitsProcessor` | Enforces structural constraints during generation [outlines/backends/base.py:23-23]() |

---

## Generator Architecture

The `Generator` function is a factory that returns the appropriate generator class based on the model type [outlines/generator.py:231-255](). Internally, it has two distinct implementations based on whether the model is "steerable" (local logits control) or "black-box" (API-based).

### Generator Class Hierarchy

```mermaid
graph TB
    User["User Code"]
    GeneratorFactory["outlines.generator.Generator"]
    
    subgraph GeneratorTypes["Generator Implementations"]
        SteerableGen["SteerableGenerator"]
        BlackBoxGen["BlackBoxGenerator"]
        AsyncBlackBoxGen["AsyncBlackBoxGenerator"]
    end
    
    subgraph SteerableComponents["Steerable Model Components"]
        Backend["Backend<br/>(OutlinesCore/XGrammar/LLGuidance)"]
        LogitsProc["outlines.processors.OutlinesLogitsProcessor"]
    end
    
    subgraph BlackBoxComponents["Black Box Model Components"]
        APIAdapter["ModelTypeAdapter"]
        NativeFeatures["Native API Features<br/>(response_format, guided_json)"]
    end
    
    User -->|"Generator(model, output_type)"| GeneratorFactory
    GeneratorFactory -->|"isinstance(model, SteerableModel)"| SteerableGen
    GeneratorFactory -->|"isinstance(model, BlackBoxModel)"| BlackBoxGen
    GeneratorFactory -->|"isinstance(model, AsyncBlackBoxModel)"| AsyncBlackBoxGen
    
    SteerableGen --> Backend
    Backend --> LogitsProc
    
    BlackBoxGen --> APIAdapter
    APIAdapter --> NativeFeatures
```

**Sources:** [outlines/generator.py:28-255](), [docs/guide/architecture.md:72-116]()

### SteerableGenerator vs BlackBoxGenerator

- **SteerableGenerator**: Responsible for building and storing the `logits_processor` (which can be expensive to build) and passing it to the model [outlines/generator.py:198-203](). It supports `output_type` conversion or direct initialization `from_processor` [outlines/generator.py:204-213]().
- **BlackBoxGenerator**: Used when Outlines doesn't control constrained generation directly. The `output_type` is passed directly to the model's `generate` method [outlines/generator.py:28-35]().

For details, see [Generator Interface](#4.1).

---

## Type Adapter Pattern

Type adapters provide a clean abstraction layer between Outlines' unified interface and model-specific APIs. Each model integration has a dedicated adapter class [outlines/models/base.py:7-16]().

### Type Adapter Responsibilities

Each `ModelTypeAdapter` must implement two primary methods:
1. `format_input(model_input)`: Converts user input (like strings or chat lists) to the format expected by the underlying model [outlines/models/base.py:19-39]().
2. `format_output_type(output_type)`: Converts the Outlines `output_type` to the format expected by the model (e.g., a `response_format` dict for OpenAI or a logits processor for local models) [outlines/models/base.py:42-60]().

For details, see [Type Adapters](#4.2).

---

## Backend System

For steerable models, Outlines supports interchangeable backend implementations that enforce constraints through logits manipulation.

### Backend Selection and Constraints

The `SteerableGenerator` uses specific backend functions based on the type of term generated from the Python output type:
- `CFG` terms use `get_cfg_logits_processor` [outlines/generator.py:238-241]().
- `JsonSchema` terms use `get_json_schema_logits_processor` [outlines/generator.py:242-245]().
- Other terms (Regex, Choice, etc.) are converted to regex via `to_regex()` and use `get_regex_logits_processor` [outlines/generator.py:246-250]().

**Sources:** [outlines/generator.py:18-25](), [outlines/generator.py:237-250]()

### Backend Comparison

| Backend | Algorithm | Primary Use Case |
|---------|-----------|------------------|
| **OutlinesCore** | FSM-based token masking | Default choice, pure Python/Rust FSMs [tests/test_generator.py:8-8]() |
| **XGrammar** | Grammar compiler | High-performance grammar constraints |
| **LLGuidance** | Matcher library | Advanced matching and experimental features |

For details, see [Structured Generation Backends](#4.3).

---

## Tokenizer Protocol

The tokenizer protocol defines the interface between Outlines and model-specific tokenization implementations. This is critical for backends to map vocabulary to the state machines used for masking [docs/guide/architecture.md:132-135]().

### Protocol Requirements
Every tokenizer used in Outlines must support:
- `vocabulary`: A mapping of token strings to IDs [tests/test_generator.py:72-73]().
- `encode()` and `decode()` operations.
- Special token management (EOS, BOS).

For details, see [Tokenizer Protocol](#4.4).

---

## Logits Processors and Tensor Adapters

Constraint enforcement happens via `OutlinesLogitsProcessor` [tests/test_generator.py:16-18](). These processors modify the `scores` (logits) produced by the model before sampling.

To support multiple frameworks (PyTorch, MLX, NumPy), Outlines uses tensor adapters. The model's `tensor_library_name` attribute [outlines/models/base.py:78-78]() tells the generator which tensor implementation to use when creating the processor [outlines/generator.py:251-251]().

For details, see [Logits Processors and Tensor Adapters](#4.5).

---

## Caching System

Building logits processors—especially for complex JSON schemas or large grammars—can be computationally expensive. Outlines includes a caching system to store compiled constraints.

For details, see [Caching System](#4.6).

---

# Page: Generator Interface

# Generator Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/advanced/logits_processors.md](docs/features/advanced/logits_processors.md)
- [docs/features/core/generator.md](docs/features/core/generator.md)
- [docs/features/core/output_types.md](docs/features/core/output_types.md)
- [docs/features/index.md](docs/features/index.md)
- [docs/features/utility/application.md](docs/features/utility/application.md)
- [outlines/applications.py](outlines/applications.py)
- [outlines/generator.py](outlines/generator.py)
- [outlines/grammars.py](outlines/grammars.py)
- [outlines/models/base.py](outlines/models/base.py)
- [tests/test_applications.py](tests/test_applications.py)
- [tests/test_generator.py](tests/test_generator.py)

</details>



## Purpose and Scope

This document describes the `Generator` class, the primary entrypoint for text generation in Outlines. The Generator provides a unified interface for generating text from any supported model with optional output type constraints. It handles the orchestration between models, logits processors, and type adapters to ensure structured output.

**Sources:** [outlines/generator.py:1-27](), [outlines/models/base.py:62-123]()

## Overview

The `Generator` class is the main abstraction users interact with to perform text generation. It encapsulates a model instance and an optional output type specification. In Outlines v1, the `Generator` replaces specialized functions like `generate.json` or `generate.regex` with a single, unified interface.

The system distinguishes between two primary internal generator types based on the model's capabilities:
1. **SteerableGenerator**: Used for models where Outlines controls the generation process at the token level (e.g., Transformers, LlamaCpp). It builds and stores a `logits_processor` to enforce constraints. [outlines/generator.py:197-213]()
2. **BlackBoxGenerator**: Used for API-based models (e.g., OpenAI, Gemini) where the model provider handles the constraints server-side. [outlines/generator.py:28-35]()

**Sources:** [outlines/generator.py:28-213](), [docs/features/core/generator.py:5-21]()

## Basic Usage Pattern

### Instantiation

The `Generator` factory function automatically selects the appropriate implementation (`SteerableGenerator`, `BlackBoxGenerator`, or their asynchronous counterparts) based on the provided model. [outlines/generator.py:586-620]()

```python
from outlines import Generator
generator = Generator(model, output_type=None)
```

**Parameters:**
- `model`: An instance of `Model` or `AsyncModel`. [outlines/generator.py:590]()
- `output_type` (optional): A Python type (e.g., `int`, `List[str]`), a Pydantic model, or Outlines-specific types like `Regex`, `JsonSchema`, or `CFG`. [outlines/generator.py:592](), [docs/features/core/output_types.md:7-22]()
- `processor` (optional): A pre-built `LogitsProcessor`. Mutually exclusive with `output_type`. [outlines/generator.py:594]()

**Sources:** [outlines/generator.py:586-620](), [docs/features/core/output_types.md:133-195]()

### Invocation

Generators implement the same core methods as the models they encapsulate: `__call__`, `batch`, and `stream`. [docs/features/core/generator.md:22-29]()

```python
# Synchronous call
result = generator("Prompt text", max_tokens=50)

# Batch call
results = generator.batch(["Prompt 1", "Prompt 2"])

# Streaming call
for chunk in generator.stream("Prompt text"):
    print(chunk)
```

**Note:** Unlike Outlines v0, the Generator in v1 always returns a **string**. Users are responsible for parsing this string into the desired object (e.g., using `PydanticModel.model_validate_json(result)`). [docs/features/core/generator.md:110-130]()

**Sources:** [outlines/generator.py:51-109](), [docs/features/core/generator.md:110-130]()

## Generator Lifecycle

The following diagram illustrates the internal flow when a `Generator` is initialized and called, highlighting the role of `ModelTypeAdapter`.

### System Logic Flow: Instantiation to Execution
```mermaid
sequenceDiagram
    participant User
    participant GeneratorFactory["Generator (Factory)"]
    participant Gen["Steerable / BlackBox Generator"]
    participant Adapter["ModelTypeAdapter"]
    participant Model["Model Instance"]

    User->>GeneratorFactory: Generator(model, output_type)
    GeneratorFactory->>Gen: Instantiate(model, output_type)
    
    alt is SteerableGenerator
        Gen->>Gen: python_types_to_terms(output_type)
        Gen->>Gen: Build LogitsProcessor
    end

    User->>Gen: __call__(prompt, **kwargs)
    Gen->>Adapter: format_input(prompt)
    Adapter-->>Gen: formatted_prompt
    
    Gen->>Adapter: format_output_type(output_type / processor)
    Adapter-->>Gen: model_specific_constraints
    
    Gen->>Model: generate(formatted_prompt, constraints, **kwargs)
    Model-->>Gen: raw_string_output
    Gen-->>User: raw_string_output
```
**Sources:** [outlines/generator.py:586-620](), [outlines/models/base.py:7-60](), [outlines/generator.py:237-250]()

## Component Architecture

The Generator acts as a high-level wrapper that bridges the user's high-level type definitions with the low-level model implementations.

### Code Entity Space Map
```mermaid
graph TD
    subgraph "Interface Layer"
        G["Generator (Factory Function)"]
        BBG["BlackBoxGenerator"]
        ABBG["AsyncBlackBoxGenerator"]
        SG["SteerableGenerator"]
    end

    subgraph "Model Adaptation [outlines.models.base]"
        MTA["ModelTypeAdapter"]
        MTA_FI["format_input()"]
        MTA_FOT["format_output_type()"]
    end

    subgraph "Structured Logic [outlines.backends]"
        LGP["LogitsProcessor"]
        PTT["python_types_to_terms()"]
    end

    G -->|detects model type| BBG
    G -->|detects model type| SG
    
    BBG -->|uses| MTA
    SG -->|uses| MTA
    SG -->|uses| LGP
    SG -->|uses| PTT
    
    MTA --> MTA_FI
    MTA --> MTA_FOT
```
**Sources:** [outlines/generator.py:586-620](), [outlines/models/base.py:7-16](), [outlines/generator.py:237-245]()

## Steerable vs Black Box Generators

The implementation details differ significantly based on whether the model allows direct logit manipulation.

| Feature | SteerableGenerator | BlackBoxGenerator |
| :--- | :--- | :--- |
| **Model Examples** | Transformers, LlamaCpp, MLXLM | OpenAI, Gemini, Mistral API |
| **Constraint Logic** | Outlines Logits Processors | Provider-side API (e.g. `response_format`) |
| **Processor Build** | Done during `__init__` (can be expensive) | N/A |
| **Initialization** | `SteerableGenerator(model, output_type)` | `BlackBoxGenerator(model, output_type)` |
| **Custom Processors** | Supported via `from_processor` | Not supported |

**Sources:** [outlines/generator.py:28-213](), [docs/features/advanced/logits_processors.md:15-25]()

## The Application Class

The `Application` class encapsulates a `Template` and an `output_type` into a single reusable object. It lazily initializes the `Generator` when first called with a specific model.

**Key features:**
- **Encapsulation**: Combines prompt logic and output constraints. [outlines/applications.py:15-19]()
- **Lazy Initialization**: The `Generator` is only created when the application is called. [outlines/applications.py:99-103]()
- **Model Switching**: If a different model is passed in a subsequent call, the `Application` automatically recreates the internal `Generator`. [outlines/applications.py:101-103]()

```python
from outlines import Application, Template
from outlines.types import JsonSchema

template = Template.from_string("User info for {{ name }}")
app = Application(template, JsonSchema(MyPydanticModel))

# Generator is created here
result = app(model, {"name": "Alice"}) 
```

**Sources:** [outlines/applications.py:14-107](), [docs/features/utility/application.md:5-15]()

## Unified Generation Interface

The `Model` base class provides a shortcut for calling generators. Calling a model instance directly or using `model.batch()` / `model.stream()` will internally instantiate a `Generator` and execute it. [outlines/models/base.py:80-122]()

```python
# These are equivalent:
# 1. Direct Model Call
result = model("Prompt", int)

# 2. Manual Generator Call
generator = Generator(model, int)
result = generator("Prompt")
```

**Sources:** [outlines/models/base.py:120-122](), [outlines/models/base.py:165-168]()

---

# Page: Type Adapters

# Type Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/__init__.py](outlines/models/__init__.py)
- [outlines/models/openai.py](outlines/models/openai.py)
- [outlines/models/tokenizer.py](outlines/models/tokenizer.py)
- [outlines/models/transformers.py](outlines/models/transformers.py)
- [tests/models/test_llamacpp_type_adapter.py](tests/models/test_llamacpp_type_adapter.py)
- [tests/models/test_mlxlm_type_adapter.py](tests/models/test_mlxlm_type_adapter.py)
- [tests/models/test_openai.py](tests/models/test_openai.py)
- [tests/models/test_tokenizer.py](tests/models/test_tokenizer.py)
- [tests/models/test_transformers.py](tests/models/test_transformers.py)
- [tests/models/test_transformers_type_adapter.py](tests/models/test_transformers_type_adapter.py)
- [tests/models/test_vllm_offline_type_adapter.py](tests/models/test_vllm_offline_type_adapter.py)

</details>



## Purpose and Scope

Type Adapters provide a translation layer between Outlines' unified input/output interfaces and the diverse APIs of different model providers. Each model integration implements a `ModelTypeAdapter` subclass that converts high-level user inputs (prompts, chat messages, images) and output type specifications (JSON schemas, regexes, CFGs) into the specific format required by that model's API.

This page documents the type adapter pattern and its implementations. For information about the model classes that use these adapters, see [Model Integrations](#2). For information about how output types are converted to structured generation constraints, see [Structured Generation Backends](#4.3).

## Core Responsibilities

Type adapters serve two primary functions:

1.  **Input Formatting**: Transform user-provided inputs into model-specific request formats (e.g., converting a `Chat` object into a list of dictionaries for OpenAI).
2.  **Output Type Formatting**: Convert output type specifications into model-specific constraint mechanisms (e.g., converting a Pydantic model into a JSON Schema for OpenAI's `response_format`).

Each model integration in Outlines instantiates its own type adapter to handle these transformations. The pattern allows Outlines to present a consistent interface to users while accommodating the heterogeneous APIs of different providers.

**Sources:** [outlines/models/openai.py:33-40](), [outlines/models/transformers.py:133-134](), [outlines/models/base.py:17-17]()

## Type Adapter Architecture

```mermaid
graph TB
    subgraph "Natural Language Space (User Input)"
        UserInput["str | Chat | list"]
        OutputType["Pydantic | dict | Regex | CFG"]
    end
    
    subgraph "Code Entity Space (Type Adapter Layer)"
        TypeAdapter["ModelTypeAdapter"]
        FormatInput["format_input()"]
        FormatOutput["format_output_type()"]
    end
    
    subgraph "Model-Specific Formats"
        OpenAIFormat["OpenAI messages list"]
        TransformersFormat["Transformers prompt string"]
        ProcessorFormat["Processor dict with assets"]
        ResponseFormat["OpenAI response_format dict"]
        LogitsProcessor["LogitsProcessorList"]
    end
    
    subgraph "Model Integration"
        ModelGenerate["Model.generate()"]
        ClientAPI["OpenAI.client.chat.completions.create()"]
        HFGenerate["Transformers.model.generate()"]
    end
    
    UserInput --> FormatInput
    FormatInput --> TypeAdapter
    TypeAdapter --> OpenAIFormat
    TypeAdapter --> TransformersFormat
    TypeAdapter --> ProcessorFormat
    
    OutputType --> FormatOutput
    FormatOutput --> TypeAdapter
    TypeAdapter --> ResponseFormat
    TypeAdapter --> LogitsProcessor
    
    OpenAIFormat --> ClientAPI
    ResponseFormat --> ClientAPI
    
    TransformersFormat --> HFGenerate
    LogitsProcessor --> HFGenerate
    
    ProcessorFormat --> ModelGenerate
```

**Sources:** [outlines/models/openai.py:33-210](), [outlines/models/transformers.py:136-196](), [outlines/models/base.py:17-17]()

## Base Pattern: ModelTypeAdapter

The `ModelTypeAdapter` base class defines the interface that all type adapters must implement. Model integrations inherit from this class and override its methods to provide provider-specific formatting logic.

**Class Hierarchy: ModelTypeAdapter Implementations**

```mermaid
classDiagram
    class ModelTypeAdapter {
        <<interface>>
        +format_input(model_input)
        +format_output_type(output_type)
    }
    
    class OpenAITypeAdapter {
        +format_input(model_input) list
        +format_output_type(output_type) dict
        -_create_message(role, content) dict
        -_create_img_content(image) dict
        +format_json_output_type(schema) dict
        +format_json_mode_type() dict
    }
    
    class TransformersTypeAdapter {
        -tokenizer: PreTrainedTokenizer
        +format_input(model_input) str
        +format_output_type(output_type) LogitsProcessorList
    }

    class VLLMOfflineTypeAdapter {
        +format_input(model_input)
        +format_output_type(output_type) dict
    }

    class LlamaCppTypeAdapter {
        +format_input(model_input)
        +format_output_type(output_type) LogitsProcessorList
    }

    class MLXLMTypeAdapter {
        +format_input(model_input)
        +format_output_type(output_type) list
    }
    
    ModelTypeAdapter <|-- OpenAITypeAdapter
    ModelTypeAdapter <|-- TransformersTypeAdapter
    ModelTypeAdapter <|-- VLLMOfflineTypeAdapter
    ModelTypeAdapter <|-- LlamaCppTypeAdapter
    ModelTypeAdapter <|-- MLXLMTypeAdapter
```

Each model integration instantiates its type adapter in the model's `__init__` method. For example:
- `OpenAI` creates an `OpenAITypeAdapter` at [outlines/models/openai.py:236]().
- `Transformers` creates a `TransformersTypeAdapter` at [outlines/models/transformers.py:246]().
- `VLLMOffline` uses `VLLMOfflineTypeAdapter` at [tests/models/test_vllm_offline_type_adapter.py:8]().

**Sources:** [outlines/models/openai.py:33-138](), [outlines/models/transformers.py:133-196](), [outlines/models/llamacpp.py:10-10](), [outlines/models/mlxlm.py:10-10]()

## Input Formatting with format_input()

The `format_input()` method transforms user-provided inputs into the format expected by the model's generation API. Type adapters often use `@singledispatchmethod` from Python's `functools` module to handle different input types polymorphically.

### OpenAITypeAdapter Input Formatting

The `OpenAITypeAdapter` converts inputs into OpenAI's messages format - a list of dictionaries with `role` and `content` keys.

| Input Type | Method | Output Format | Line Reference |
|------------|--------|---------------|----------------|
| `str` | `format_str_model_input()` | `[{"role": "user", "content": str}]` | [outlines/models/openai.py:62-70]() |
| `list` (with images) | `format_list_model_input()` | `[{"role": "user", "content": [{"type": "text", "text": str}, {"type": "image_url", "image_url": {...}}]}]` | [outlines/models/openai.py:72-80]() |
| `Chat` | `format_chat_model_input()` | List of message dicts preserving roles | [outlines/models/openai.py:82-91]() |

The adapter handles image assets by encoding them as base64 data URLs via `_create_img_content()` [outlines/models/openai.py:129-136]().

**Sources:** [outlines/models/openai.py:42-136](), [tests/models/test_openai.py:89-99]()

### TransformersTypeAdapter Input Formatting

The `TransformersTypeAdapter` converts inputs into a single string prompt or applies chat templates.

| Input Type | Method | Output Format | Line Reference |
|------------|--------|---------------|----------------|
| `str` | `format_str_input()` | Returns the string or applies chat template if `has_chat_template` is True | [outlines/models/transformers.py:160-164]() |
| `Chat` | `format_chat_input()` | Applies tokenizer's `apply_chat_template()` | [outlines/models/transformers.py:166-172]() |

**Sources:** [outlines/models/transformers.py:140-172](), [tests/models/test_transformers_type_adapter.py:48-70]()

## Output Type Formatting with format_output_type()

The `format_output_type()` method translates Outlines' unified output type specifications into model-specific constraint mechanisms.

### API Models vs. Steerable Models

The translation differs fundamentally between API-based models (Black Box) and steerable local models.

```mermaid
graph TB
    subgraph "Natural Language Space (Output Type)"
        OutputType["User Output Type"]
    end
    
    subgraph "Code Entity Space (Adapter Logic)"
        CheckAPI["Is API Model?"]
        CheckSteerable["Is Steerable Model?"]
        
        FormatJSON["OpenAITypeAdapter.format_json_output_type()"]
        FormatLogits["TransformersTypeAdapter.format_output_type()"]
    end
    
    subgraph "Implementation Details"
        OpenAISchema["response_format: { 'type': 'json_schema', ... }"]
        HFLogits["LogitsProcessorList([OutlinesCoreLogitsProcessor])"]
    end
    
    OutputType --> CheckAPI
    OutputType --> CheckSteerable
    
    CheckAPI --> FormatJSON
    FormatJSON --> OpenAISchema
    
    CheckSteerable --> FormatLogits
    FormatLogits --> HFLogits
```

**Sources:** [outlines/models/openai.py:138-152](), [outlines/models/transformers.py:174-190](), [outlines/models/base.py:17-17]()

### OpenAITypeAdapter Output Formatting

The `OpenAITypeAdapter` converts output types into OpenAI's `response_format` parameter structure.

- **JSON Mode**: Returns `{"type": "json_object"}` [outlines/models/openai.py:200-207]().
- **JSON Schema**: Returns a schema with `strict: True` and `additionalProperties: False` [outlines/models/openai.py:181-198]().
- **Unsupported Types**: Rejects `Regex` and `CFG` types with a `TypeError` [outlines/models/openai.py:154-164]().

**Sources:** [outlines/models/openai.py:138-207](), [tests/models/test_openai.py:101-108]()

### Local Backend Adapters (Transformers, LlamaCpp, MLXLM)

For local models, the adapter wraps an `OutlinesLogitsProcessor` into the container format expected by the backend's inference engine.

- **Transformers**: Returns a `LogitsProcessorList` [outlines/models/transformers.py:191-194]().
- **LlamaCpp**: Returns a `LogitsProcessorList` from the `llama_cpp` library [tests/models/test_llamacpp_type_adapter.py:81-86]().
- **MLXLM**: Returns a `list` of processors [tests/models/test_mlxlm_type_adapter.py:109-114]().

**Sources:** [outlines/models/transformers.py:174-196](), [tests/models/test_llamacpp_type_adapter.py:81-86](), [tests/models/test_mlxlm_type_adapter.py:109-114]()

## Summary of Implementations

| Adapter Class | Associated Model | Input Strategy | Output Strategy |
| :--- | :--- | :--- | :--- |
| `OpenAITypeAdapter` | `OpenAI`, `AsyncOpenAI` | List of message dicts | OpenAI `response_format` |
| `TransformersTypeAdapter` | `Transformers` | Formatted string (via chat template) | HF `LogitsProcessorList` |
| `VLLMOfflineTypeAdapter` | `VLLMOffline` | Prompt string or list of messages | vLLM sampling parameters (json/regex/grammar) |
| `LlamaCppTypeAdapter` | `LlamaCpp` | Prompt string or list of messages | `llama_cpp.LogitsProcessorList` |
| `MLXLMTypeAdapter` | `MLXLM` | Formatted string | List of processors |

**Sources:** [outlines/models/openai.py:33-40](), [outlines/models/transformers.py:133-134](), [tests/models/test_vllm_offline_type_adapter.py:8-9](), [tests/models/test_llamacpp_type_adapter.py:10-10](), [tests/models/test_mlxlm_type_adapter.py:10-10]()

---

# Page: Structured Generation Backends

# Structured Generation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/advanced/backends.md](docs/features/advanced/backends.md)
- [outlines/backends/__init__.py](outlines/backends/__init__.py)
- [outlines/backends/base.py](outlines/backends/base.py)
- [outlines/backends/llguidance.py](outlines/backends/llguidance.py)
- [outlines/backends/outlines_core.py](outlines/backends/outlines_core.py)
- [outlines/backends/xgrammar.py](outlines/backends/xgrammar.py)
- [tests/backends/test_backends.py](tests/backends/test_backends.py)
- [tests/backends/test_llguidance.py](tests/backends/test_llguidance.py)
- [tests/backends/test_outlines_core.py](tests/backends/test_outlines_core.py)
- [tests/backends/test_xgrammar.py](tests/backends/test_xgrammar.py)

</details>



Structured generation backends are the core constraint enforcement engines that enable steerable models to generate text conforming to specified output types. These backends operate by manipulating model logits at each generation step to mask invalid token continuations, ensuring the output adheres to JSON schemas, regular expressions, or context-free grammars.

This document covers the three backend implementations (`outlines-core`, `xgrammar`, `llguidance`), their architecture, and how they integrate with steerable models.

## Backend Architecture

The backend system follows a two-layer architecture: a **Backend** class that compiles constraints into internal representations, and a **LogitsProcessor** that applies these constraints during generation by biasing logits at each token step.

### Backend Class Hierarchy

```mermaid
classDiagram
    class BaseBackend {
        <<abstract>>
        +get_json_schema_logits_processor(json_schema: str) LogitsProcessor
        +get_regex_logits_processor(regex: str) LogitsProcessor
        +get_cfg_logits_processor(grammar: str) LogitsProcessor
    }
    
    class OutlinesCoreBackend {
        +Vocabulary vocabulary
        +str tensor_library_name
        +create_outlines_core_vocabulary() Vocabulary
        +get_json_schema_logits_processor()
        +get_regex_logits_processor()
        +get_cfg_logits_processor() raises NotImplementedError
    }
    
    class XGrammarBackend {
        +GrammarCompiler grammar_compiler
        +str tensor_library_name
        +get_json_schema_logits_processor()
        +get_regex_logits_processor()
        +get_cfg_logits_processor()
    }
    
    class LLGuidanceBackend {
        +LLGTokenizer llg_tokenizer
        +str tensor_library_name
        +_create_llg_tokenizer() LLGTokenizer
        +get_json_schema_logits_processor()
        +get_regex_logits_processor()
        +get_cfg_logits_processor()
    }
    
    BaseBackend <|-- OutlinesCoreBackend
    BaseBackend <|-- XGrammarBackend
    BaseBackend <|-- LLGuidanceBackend
    
    OutlinesCoreBackend --> OutlinesCoreLogitsProcessor : creates
    XGrammarBackend --> XGrammarLogitsProcessor : creates
    LLGuidanceBackend --> LLGuidanceLogitsProcessor : creates
```

**Sources:** [outlines/backends/base.py:10-70](), [outlines/backends/outlines_core.py:176-233](), [outlines/backends/xgrammar.py:113-210](), [outlines/backends/llguidance.py:180-303]()

### Backend Selection Logic

Backend selection occurs in two places: default selection based on output type, or explicit user specification via the `backend` parameter.

```mermaid
graph TD
    UserRequest["User calls Generator<br/>with output_type"]
    
    CheckBackendParam{"backend parameter<br/>specified?"}
    
    ExplicitBackend["Use specified backend:<br/>outlines_core, xgrammar,<br/>or llguidance"]
    
    CheckOutputType{"Output type?"}
    
    DefaultJSON["JSON/Regex:<br/>outlines_core"]
    DefaultCFG["CFG:<br/>llguidance"]
    
    CreateBackend["_get_backend() creates<br/>backend instance"]
    
    GetProcessor["Backend.get_*_logits_processor()<br/>creates LogitsProcessor"]
    
    UserRequest --> CheckBackendParam
    CheckBackendParam -->|Yes| ExplicitBackend
    CheckBackendParam -->|No| CheckOutputType
    CheckOutputType -->|JSON/Regex| DefaultJSON
    CheckOutputType -->|CFG| DefaultCFG
    
    ExplicitBackend --> CreateBackend
    DefaultJSON --> CreateBackend
    DefaultCFG --> CreateBackend
    
    CreateBackend --> GetProcessor
```

**Sources:** [outlines/backends/__init__.py:27-56](), [docs/features/advanced/backends.md:35-40](), [tests/backends/test_backends.py:72-83]()

### Capability Matrix

Each backend has different support for output types and model integrations:

| Feature | outlines_core | xgrammar | llguidance |
|---------|--------------|----------|------------|
| **Models** | | | |
| Transformers | ✅ | ✅ | ✅ |
| LlamaCpp | ✅ | ❌ | ✅ |
| MLXLM | ✅ | ✅ | ✅ |
| **Output Types** | | | |
| JSON Schema | ✅ | ✅ | ✅ |
| Regex | ✅ | ✅ | ✅ |
| CFG | ❌ | ✅ | ✅ |

**Sources:** [docs/features/advanced/backends.md:45-55](), [outlines/backends/xgrammar.py:130-134](), [outlines/backends/outlines_core.py:255-260]()

## Outlines Core Backend

The `OutlinesCoreBackend` is the default backend for JSON and regex constraints. It uses the `outlines_core` library to build finite state machines (FSMs) that guide generation.

### Key Components

**OutlinesCoreBackend Class** [outlines/backends/outlines_core.py:176-233]()

The backend initializes by extracting tokenizer information from the model and creating an `outlines_core.Vocabulary` object:

- For `Transformers`: Uses `model.tokenizer.get_vocab()`, `model.tokenizer.eos_token_id`, and `model.tokenizer.convert_token_to_string` [outlines/backends/outlines_core.py:188-192]()
- For `LlamaCpp`: Accesses `model.tokenizer.vocabulary` and `model.tokenizer.eos_token_id` [outlines/backends/outlines_core.py:193-196]()
- For `MLXLM`: Uses `model.mlx_tokenizer` and its internal vocabulary [outlines/backends/outlines_core.py:200-204]()

The `create_outlines_core_vocabulary()` method transforms the tokenizer vocabulary into a format usable by `outlines_core`, converting tokens to their string representations while handling duplicate decoded strings [outlines/backends/outlines_core.py:276-311]().

**OutlinesCoreLogitsProcessor Class** [outlines/backends/outlines_core.py:19-174]()

This processor maintains:
- `index`: An `Index` object that encodes the FSM structure [outlines/backends/outlines_core.py:33]()
- `_guides`: A list of `Guide` instances (one per batch element) [outlines/backends/outlines_core.py:79]()
- `_bitmasks`: Token bitmasks for each batch element [outlines/backends/outlines_core.py:80-82]()
- `tensor_library_name`: Determines which tensor operations to use ("torch", "numpy", "mlx") [outlines/backends/outlines_core.py:34]()

The processor uses lazy initialization via `_setup()` on the first token, creating guides and bitmasks sized for the batch [outlines/backends/outlines_core.py:42-82]().

### Tensor Library Support

The backend adapts to three tensor libraries by dispatching to library-specific kernel implementations:

- **torch**: Uses `outlines_core.kernels.torch` with `apply_token_bitmask_inplace` [outlines/backends/outlines_core.py:104-122]()
- **numpy**: Uses `outlines_core.kernels.numpy` with `apply_token_bitmask_inplace` [outlines/backends/outlines_core.py:124-138]()
- **mlx**: Uses `outlines_core.kernels.mlx` with `apply_token_bitmask` [outlines/backends/outlines_core.py:84-102]()

## XGrammar Backend

The `XGrammarBackend` uses the `xgrammar` library. It's the default backend for CFG constraints when specifically configured or when using MLX/Transformers models.

### Architecture

```mermaid
graph TB
    subgraph "XGrammarBackend"
        Backend["XGrammarBackend<br/>__init__(model)"]
        TokenizerInfo["TokenizerInfo<br/>.from_huggingface()"]
        GrammarCompiler["GrammarCompiler<br/>(tokenizer_info)"]
    end
    
    subgraph "XGrammarLogitsProcessor"
        Processor["XGrammarLogitsProcessor<br/>(compiled_grammar,<br/>tensor_library_name)"]
        Setup["_setup(batch_size, vocab_size)"]
        Matchers["GrammarMatcher instances"]
        Bitmask["allocate_token_bitmask()"]
    end
    
    Backend --> TokenizerInfo
    TokenizerInfo --> GrammarCompiler
    
    GrammarCompiler --> Processor
    Processor --> Setup
    Setup --> Matchers
    Setup --> Bitmask
```

**Sources:** [outlines/backends/xgrammar.py:113-210]()

### Key Components

**XGrammarBackend Class** [outlines/backends/xgrammar.py:113-210]()

The backend initializes by creating an `xgrammar.TokenizerInfo` from the HuggingFace tokenizer:
- For `Transformers`: Uses `model.hf_tokenizer` [outlines/backends/xgrammar.py:127]()
- For `MLXLM`: Uses `model.mlx_tokenizer._tokenizer` [outlines/backends/xgrammar.py:129]()
- Does not support `LlamaCpp` models [outlines/backends/xgrammar.py:130-134]()

**XGrammarLogitsProcessor Class** [outlines/backends/xgrammar.py:13-111]()

This processor maintains:
- `_matchers`: A list of `GrammarMatcher` instances (one per batch element) [outlines/backends/xgrammar.py:49-52]()
- `_bitmask`: A single shared bitmask for the batch [outlines/backends/xgrammar.py:53]()

### Tensor Library Support

XGrammar supports two tensor libraries:

- **torch**: Uses in-place bitmask application via `xgr.apply_token_bitmask_inplace` [outlines/backends/xgrammar.py:55-73]()
- **mlx**: Uses functional bitmask application via `apply_token_bitmask_mlx` [outlines/backends/xgrammar.py:75-90]()

## LLGuidance Backend

The `LLGuidanceBackend` uses the `llguidance` library. It is the default backend for context-free grammar constraints [outlines/backends/__init__.py:27]().

### Key Components

**LLGuidanceBackend Class** [outlines/backends/llguidance.py:180-303]()

The backend creates an `LLGTokenizer` using model-specific adapters:
- For `Transformers`: Uses `llguidance.hf.from_tokenizer(model.hf_tokenizer)` [outlines/backends/llguidance.py:211-214]()
- For `LlamaCpp`: Uses `llguidance.llamacpp.lltokenizer_from_vocab` [outlines/backends/llguidance.py:216-221]()
- For `MLXLM`: Uses `llguidance.hf.from_tokenizer(model.mlx_tokenizer._tokenizer)` [outlines/backends/llguidance.py:223-228]()

**LLGuidanceLogitsProcessor Class** [outlines/backends/llguidance.py:20-178]()

This processor maintains:
- `ll_matchers`: A list of `LLMatcher` instances (one per batch element) [outlines/backends/llguidance.py:65-68]()
- `bitmask`: Token bitmask allocated per tensor library [outlines/backends/llguidance.py:75-85]()

### Tensor Library Support

LLGuidance provides comprehensive tensor library support:

- **torch**: Uses `llguidance.torch` module [outlines/backends/llguidance.py:107-128]()
- **numpy**: Uses `llguidance.numpy` module [outlines/backends/llguidance.py:130-142]()
- **mlx**: Uses `llguidance.mlx` for application and `llguidance.numpy` for bitmask filling [outlines/backends/llguidance.py:90-105]()

## Constraint Enforcement Flow

```mermaid
sequenceDiagram
    participant Model as "Steerable Model"
    participant Processor as "LogitsProcessor"
    participant Matcher as "Constraint Matcher (FSM/Grammar)"
    
    Model->>Processor: process_logits(input_ids, logits)
    
    alt First Token
        Processor->>Processor: _setup(batch_size)
    else Subsequent Tokens
        loop For each batch element
            Processor->>Matcher: advance/consume_token(last_token_id)
        end
    end
    
    loop For each batch element
        Processor->>Matcher: fill_next_token_bitmask(bitmask, i)
    end
    
    Processor->>Processor: apply_token_bitmask(logits, bitmask)
    Processor-->>Model: Biased logits
```

**Sources:** [outlines/backends/outlines_core.py:140-174](), [outlines/backends/xgrammar.py:92-110](), [outlines/backends/llguidance.py:144-177]()

## Public API

The backends module exposes several convenience functions for creating logits processors.

### get_json_schema_logits_processor

```python
def get_json_schema_logits_processor(
    backend_name: str | None,
    model: SteerableModel,
    json_schema: str,
) -> LogitsProcessorType
```

Creates a logits processor for JSON schema constraints. Defaults to `outlines_core` if `backend_name` is `None` [outlines/backends/__init__.py:58-84]().

### get_regex_logits_processor

```python
def get_regex_logits_processor(
    backend_name: str | None,
    model: SteerableModel,
    regex: str,
) -> LogitsProcessorType
```

Creates a logits processor for regex constraints. Defaults to `outlines_core` if `backend_name` is `None` [outlines/backends/__init__.py:87-113]().

### get_cfg_logits_processor

```python
def get_cfg_logits_processor(
    backend_name: str | None,
    model: SteerableModel,
    grammar: str,
) -> LogitsProcessorType
```

Creates a logits processor for context-free grammar constraints. Defaults to `llguidance` if `backend_name` is `None` [outlines/backends/__init__.py:116-142]().

**Sources:** [outlines/backends/__init__.py:12-30](), [tests/backends/test_backends.py:86-120]()

---

# Page: Tokenizer Protocol

# Tokenizer Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/migration.md](docs/guide/migration.md)
- [outlines/models/tokenizer.py](outlines/models/tokenizer.py)
- [outlines/models/transformers.py](outlines/models/transformers.py)
- [tests/models/test_llamacpp_tokenizer.py](tests/models/test_llamacpp_tokenizer.py)
- [tests/models/test_tokenizer.py](tests/models/test_tokenizer.py)
- [tests/models/test_transformers.py](tests/models/test_transformers.py)
- [tests/models/test_transformers_tokenizer.py](tests/models/test_transformers_tokenizer.py)

</details>



## Purpose and Scope

The Tokenizer Protocol defines a standard interface that all tokenizer implementations in Outlines must satisfy. This protocol enables the library to work with tokenizers from different sources (HuggingFace Transformers, llama.cpp, MLX) in a unified way, abstracting away implementation details while ensuring consistent behavior across model backends.

The Tokenizer Protocol is specifically used by local model integrations that require direct token-level control for structured generation. For information about how these tokenizers are used in constraint enforcement, see [Structured Generation Backends](#4.3). For details on specific model integrations that use tokenizers, see [Local Model Backends](#2.2).

**Sources:** [outlines/models/tokenizer.py:1-34]()

## Protocol Overview

The Tokenizer Protocol is defined using Python's `Protocol` class, which enables structural subtyping (duck typing with type checking). Any class that implements the required attributes and methods automatically satisfies the protocol without explicit inheritance.

### Natural Language to Code Entity Mapping: Tokenizer Implementation

This diagram illustrates how high-level tokenizer concepts map to specific classes and the protocol definition within the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Concept["Tokenizer Protocol"]
        Spec["Special Token Handling"]
        Trans["Transformers Support"]
        GGUF["GGUF/LlamaCpp Support"]
    end

    subgraph "Code Entity Space"
        Protocol["outlines.models.tokenizer.Tokenizer"]
        SpecMethod["outlines.models.tokenizer.Tokenizer.special_tokens"]
        TransImpl["outlines.models.transformers.TransformerTokenizer"]
        LlamaImpl["outlines.models.llamacpp.LlamaCppTokenizer"]
    end

    Concept --> Protocol
    Spec --> SpecMethod
    Trans --> TransImpl
    GGUF --> LlamaImpl

    Protocol -.->|"implemented by"| TransImpl
    Protocol -.->|"implemented by"| LlamaImpl
```

**Sources:** [outlines/models/tokenizer.py:10-15](), [outlines/models/transformers.py:69-70](), [tests/models/test_llamacpp_tokenizer.py:10]()

## Required Attributes

The protocol mandates five attributes that provide essential tokenizer metadata and mappings:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `eos_token` | `str` | The end-of-sequence token string (e.g., `"</s>"`) |
| `eos_token_id` | `int` | The token ID corresponding to the EOS token |
| `pad_token_id` | `int` | The token ID used for padding sequences |
| `vocabulary` | `Dict[str, int]` | Complete mapping from token strings to token IDs |
| `special_tokens` | `Set[str]` | Set of all special tokens (EOS, BOS, PAD, etc.) |

These attributes are critical for structured generation backends, which need to identify valid token boundaries during constraint enforcement and handle special tokens appropriately.

**Sources:** [outlines/models/tokenizer.py:11-15]()

## Required Methods

### encode()

```python
def encode(
    self, prompt: Union[str, List[str]]
) -> "Tuple['NDArray[np.int64]', 'NDArray[np.int64]']":
    """Translate the input prompts into arrays of token ids and attention mask."""
    ...
```

The `encode` method converts text prompts into numerical representations suitable for model input. In the `TransformerTokenizer` implementation, it utilizes the underlying HuggingFace tokenizer with `padding=True` and returns PyTorch tensors [outlines/models/transformers.py:90-96](). In contrast, `LlamaCppTokenizer` currently raises `NotImplementedError` for batch (list) inputs [tests/models/test_llamacpp_tokenizer.py:82-83]().

**Sources:** [outlines/models/tokenizer.py:17-21](), [outlines/models/transformers.py:90-96]()

### decode()

```python
def decode(self, token_ids: "NDArray[np.int64]") -> List[str]:
    """Translate an array of token ids to a string or list of strings."""
    ...
```

The `decode` method converts token IDs back to human-readable text. For `TransformerTokenizer`, this calls `batch_decode` with `skip_special_tokens=True` [outlines/models/transformers.py:98-100]().

**Sources:** [outlines/models/tokenizer.py:23-25](), [outlines/models/transformers.py:98-100]()

### convert_token_to_string()

```python
def convert_token_to_string(self, token: str) -> str:
    """Convert a token to its equivalent string."""
    ...
```

This method handles tokenizer-specific string representations, such as BPE whitespace markers (`Ġ`) or SentencePiece underlines (`\u2581`). For Llama-based tokenizers, `TransformerTokenizer` explicitly checks for `SPIECE_UNDERLINE` or the hex code `<0x20>` to prepend a space to the resulting string [outlines/models/transformers.py:102-108]().

**Sources:** [outlines/models/tokenizer.py:27-34](), [outlines/models/transformers.py:102-108]()

## Implementation Details: Transformers vs. LlamaCpp

The two primary implementations handle vocabulary and special tokens differently based on their underlying libraries.

### Natural Language to Code Entity Mapping: Data Flow

This diagram shows how data flows through the tokenizer implementations to satisfy the `Tokenizer` protocol.

```mermaid
graph LR
    subgraph "Input Processing"
        Prompt["Prompt String"]
        IDs["Token IDs"]
    end

    subgraph "TransformerTokenizer (outlines/models/transformers.py)"
        T_Enc["encode() calls self.tokenizer()"]
        T_Dec["decode() calls batch_decode()"]
        T_Voc["vocabulary from get_vocab()"]
    end

    subgraph "LlamaCppTokenizer (outlines/models/llamacpp.py)"
        L_Enc["encode() calls llama_tokenize()"]
        L_Voc["vocabulary via llama_token_to_piece loop"]
    end

    Prompt --> T_Enc
    Prompt --> L_Enc
    IDs --> T_Dec
    T_Voc --> IDs
    L_Voc --> IDs
```

**Sources:** [outlines/models/transformers.py:87-100](), [tests/models/test_llamacpp_tokenizer.py:161-178]()

### TransformerTokenizer
The `TransformerTokenizer` wraps a `PreTrainedTokenizer` from the `transformers` library. It automatically handles padding by setting `self.tokenizer.pad_token_id` to `self.tokenizer.eos_token_id` if it is missing [outlines/models/transformers.py:78-80](). It also identifies Llama-specific tokenizer classes to apply specialized string conversion logic [outlines/models/transformers.py:27-66]().

### LlamaCppTokenizer
The `LlamaCppTokenizer` interacts with GGUF models. If a HuggingFace tokenizer is not available within the `Llama` object, it manually reconstructs the vocabulary by iterating through all token IDs using `llama_token_to_piece` [tests/models/test_llamacpp_tokenizer.py:161-180](). It handles long token pieces by triggering a retry path with a larger buffer if the default 32-byte buffer is exceeded [tests/models/test_llamacpp_tokenizer.py:161-164]().

**Sources:** [outlines/models/transformers.py:72-89](), [tests/models/test_llamacpp_tokenizer.py:10-11](), [tests/models/test_llamacpp_tokenizer.py:161-180]()

## Hashability and State

The protocol inherits from `Hashable` [outlines/models/tokenizer.py:10]().
- **TransformerTokenizer**: Implements `__hash__` using `datasets.fingerprint.Hasher` on the underlying tokenizer object [outlines/models/transformers.py:120-123]().
- **LlamaCppTokenizer**: Implements `__getstate__` to return a tuple containing the vocabulary, EOS ID, EOS token, PAD ID, and special tokens for serialization [tests/models/test_llamacpp_tokenizer.py:124-132]().

**Sources:** [outlines/models/tokenizer.py:10](), [outlines/models/transformers.py:120-123](), [tests/models/test_llamacpp_tokenizer.py:124-132]()

## Utility Functions

### _check_hf_chat_template
A helper function used to determine if a HuggingFace tokenizer has a chat template defined. It attempts to call `tokenizer.get_chat_template()` and returns a boolean [outlines/models/tokenizer.py:37-43](). This is used by `TransformersTypeAdapter` to decide whether to wrap string inputs in a `Chat` object [outlines/models/transformers.py:160-164]().

**Sources:** [outlines/models/tokenizer.py:37-43](), [outlines/models/transformers.py:160-164]()

---

# Page: Logits Processors and Tensor Adapters

# Logits Processors and Tensor Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/processors/__init__.py](outlines/processors/__init__.py)
- [outlines/processors/base_logits_processor.py](outlines/processors/base_logits_processor.py)
- [outlines/processors/tensor_adapters/__init__.py](outlines/processors/tensor_adapters/__init__.py)
- [outlines/processors/tensor_adapters/base.py](outlines/processors/tensor_adapters/base.py)
- [outlines/processors/tensor_adapters/mlx.py](outlines/processors/tensor_adapters/mlx.py)
- [outlines/processors/tensor_adapters/numpy.py](outlines/processors/tensor_adapters/numpy.py)
- [outlines/processors/tensor_adapters/torch.py](outlines/processors/tensor_adapters/torch.py)
- [tests/processors/test_base_processor.py](tests/processors/test_base_processor.py)
- [tests/processors/test_tensor_adapters.py](tests/processors/test_tensor_adapters.py)

</details>



Logits processors are the primary mechanism through which Outlines enforces constraints on steerable models. By intercepting the raw output scores (logits) from a language model's prediction step, Outlines can apply masks that zero out the probability of tokens that would violate a specified schema or regex. To maintain compatibility across different hardware backends and inference libraries, Outlines utilizes a "Tensor Adapter" pattern, allowing the same logic to operate on PyTorch, MLX, or NumPy arrays.

## OutlinesLogitsProcessor

The `OutlinesLogitsProcessor` is the base class for all generation control logic [outlines/processors/base_logits_processor.py:14-22](). It provides a unified interface for models to pass `input_ids` and `logits` to be transformed.

### Initialization and Library Selection
When initialized, the processor requires a `tensor_library_name` (one of "mlx", "numpy", or "torch") [outlines/processors/base_logits_processor.py:25-33](). This selection determines which `TensorAdapterImplementation` is instantiated to handle array manipulations [outlines/processors/base_logits_processor.py:41-46]().

### The Processing Pipeline
The core logic resides in the `__call__` method, which standardizes the shape of incoming tensors before passing them to the specialized `process_logits` implementation.

1.  **Shape Standardization**: The processor ensures that `input_ids` and `logits` are treated as 2D tensors (batch size, sequence length/vocab size) [outlines/processors/base_logits_processor.py:108-114]().
2.  **Constraint Enforcement**: The abstract `process_logits` method is invoked. Subclasses implement this to apply masks based on the current state of a Finite State Machine (FSM) or grammar [outlines/processors/base_logits_processor.py:58-83]().
3.  **Shape Restoration**: If the model originally passed 1D tensors, the result is squeezed back to the original dimensionality before being returned [outlines/processors/base_logits_processor.py:124-130]().

### Logits Processing Data Flow

This diagram illustrates how the `OutlinesLogitsProcessor` bridges the gap between the model's raw output and the library-specific tensor operations.

| Logic Space | Code Entity Space |
| :--- | :--- |
| **Model Output** | `logits` / `input_ids` |
| **Processor Entry** | `OutlinesLogitsProcessor.__call__` |
| **Adapter Selection** | `tensor_adapters.get(library_name)` |
| **Constraint Logic** | `process_logits(input_ids, logits)` |
| **Backend Ops** | `TensorAdapter.apply_mask` |

```mermaid
graph TD
    A["Model Step"] --> B["OutlinesLogitsProcessor.__call__"]
    B --> C{"Check Shapes"}
    C -->|"1D/Mismatch"| D["TensorAdapter.unsqueeze"]
    C -->|"2D"| E["process_logits"]
    D --> E
    E --> F["Constraint Implementation"]
    F --> G["TensorAdapter.apply_mask"]
    G --> H["TensorAdapter.squeeze (if needed)"]
    H --> I["Return Processed Logits"]
```
Sources: [outlines/processors/base_logits_processor.py:85-137](), [outlines/processors/tensor_adapters/base.py:12-26]()

## Tensor Adapters

The `TensorAdapter` abstract base class defines a standard interface for tensor manipulation [outlines/processors/tensor_adapters/base.py:12-25](). This abstraction allows Outlines to remain agnostic of the underlying mathematical library used by the LLM backend.

### Supported Implementations
Outlines provides three concrete implementations [outlines/processors/tensor_adapters/__init__.py:9-13]():
*   `TorchTensorAdapter`: For HuggingFace Transformers and other PyTorch-based models [outlines/processors/tensor_adapters/torch.py:6-49]().
*   `MLXTensorAdapter`: Optimized for Apple Silicon via the `mlx` library [outlines/processors/tensor_adapters/mlx.py:6-61]().
*   `NumpyTensorAdapter`: A generic implementation for backends that export arrays as NumPy objects [outlines/processors/tensor_adapters/numpy.py:6-51]().

### Key Adapter Methods
Every adapter must implement a suite of operations used during the masking process:

| Method | Purpose |
| :--- | :--- |
| `shape(tensor)` | Returns the dimensions of the tensor [outlines/processors/tensor_adapters/base.py:29-44](). |
| `apply_mask(tensor, mask, value)` | Fills tensor elements where the mask is `True` with a value (usually `-inf`) [outlines/processors/tensor_adapters/base.py:215-236](). |
| `full_like(tensor, fill_value)` | Creates a new tensor of the same shape filled with a specific value [outlines/processors/tensor_adapters/base.py:115-137](). |
| `argsort_descending(tensor)` | Returns indices that sort the tensor in descending order, used for sampling [outlines/processors/tensor_adapters/base.py:239-258](). |
| `to_device(tensor, device)` | Moves tensors between CPU/GPU (primarily for PyTorch) [outlines/processors/tensor_adapters/base.py:177-195](). |

### Adapter Architecture

The following diagram shows the relationship between the `OutlinesLogitsProcessor` and the library-specific adapters.

```mermaid
classDiagram
    class OutlinesLogitsProcessor {
        +tensor_adapter: TensorAdapter
        +__call__(input_ids, logits)
        +process_logits(input_ids, logits)*
    }

    class TensorAdapter {
        <<abstract>>
        +shape(tensor)
        +apply_mask(tensor, mask, value)
        +concatenate(tensors)
    }

    class TorchTensorAdapter {
        +library_name: "torch"
        +apply_mask() : torch.masked_fill
    }

    class MLXTensorAdapter {
        +library_name: "mlx"
        +apply_mask() : mx.where
    }

    class NumpyTensorAdapter {
        +library_name: "numpy"
        +apply_mask() : result[mask] = value
    }

    OutlinesLogitsProcessor o-- TensorAdapter
    TensorAdapter <|-- TorchTensorAdapter
    TensorAdapter <|-- MLXTensorAdapter
    TensorAdapter <|-- NumpyTensorAdapter
```
Sources: [outlines/processors/base_logits_processor.py:14-23](), [outlines/processors/tensor_adapters/base.py:12-258](), [outlines/processors/tensor_adapters/__init__.py:1-27]()

## Implementation Details

### Handling PyTorch Warnings
In Python 3.12, certain PyTorch configurations can trigger warnings that interfere with generation. The `OutlinesLogitsProcessor` constructor explicitly suppresses `torch._dynamo` errors when the "torch" library is selected to ensure stability [outlines/processors/base_logits_processor.py:34-39]().

### Memory and Device Management
The `TensorAdapter` interface includes `get_device` and `to_device` methods [outlines/processors/tensor_adapters/base.py:161-195](). In `TorchTensorAdapter`, these map directly to `tensor.device` and `tensor.to(device)` [outlines/processors/tensor_adapters/torch.py:35-39](). For `NumpyTensorAdapter` and `MLXTensorAdapter`, these operations are largely no-ops or return `None`, as those libraries handle memory placement differently [outlines/processors/tensor_adapters/numpy.py:35-39](), [outlines/processors/tensor_adapters/mlx.py:45-49]().

### Logit Masking Mechanics
The actual enforcement of constraints happens by:
1. Identifying invalid token IDs for the current step.
2. Creating a boolean `mask` where `True` indicates an invalid token.
3. Calling `adapter.apply_mask(logits, mask, -float("inf"))` [outlines/processors/tensor_adapters/base.py:215-236]().
This ensures the probability of selecting an invalid token becomes zero during the subsequent sampling step (Softmax).

Sources: [outlines/processors/base_logits_processor.py:1-137](), [outlines/processors/tensor_adapters/base.py:1-258](), [outlines/processors/tensor_adapters/torch.py:1-49](), [outlines/processors/tensor_adapters/numpy.py:1-51](), [outlines/processors/tensor_adapters/mlx.py:1-61]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/caching.py](outlines/caching.py)
- [tests/backends/test_backends_utils.py](tests/backends/test_backends_utils.py)
- [tests/test_cache.py](tests/test_cache.py)

</details>



The Outlines caching system provides a persistent, disk-based mechanism for memoizing function calls. Its primary purpose is to avoid redundant, expensive computations and API calls during structured text generation and model initialization [outlines/caching.py:44-47](). By default, Outlines caches the results of operations to ensure that repeated requests with the same parameters return instantly.

## Architecture and Implementation

The system is built on top of the `diskcache` library but extends it with `cloudpickle` to support the serialization of complex Python objects that standard pickling cannot handle [outlines/caching.py:10-11]().

### CloudpickleDisk

The `CloudpickleDisk` class is a custom implementation of the `diskcache.Disk` interface. It overrides the standard storage and retrieval methods to use `cloudpickle` for data serialization [outlines/caching.py:17-40]().

| Method | Role | Implementation Detail |
| :--- | :--- | :--- |
| `put(key)` | Serializes keys | Uses `cloudpickle.dumps(key)` before calling super [outlines/caching.py:22-24](). |
| `get(key, raw)` | Deserializes keys | Uses `cloudpickle.loads(data)` on retrieved data [outlines/caching.py:26-28](). |
| `store(value, ...)` | Serializes values | Dumps value via `cloudpickle` if not in read mode [outlines/caching.py:30-33](). |
| `fetch(mode, ...)` | Deserializes values | Loads data via `cloudpickle` if not in read mode [outlines/caching.py:35-39](). |

**Sources:** [outlines/caching.py:17-40]()

### Cache Initialization and Versioning

The cache is managed through the `get_cache()` function, which is itself cached using `functools.lru_cache(1)` to ensure a singleton instance per session [outlines/caching.py:42-43]().

One critical feature is **automatic cache invalidation on version upgrades**. When Outlines is updated, old cached results might become incompatible with new internal logic or data structures. `get_cache()` checks the current `outlines.__version__` against a stored `__version__` key in the disk cache. If they do not match, the entire cache is cleared [outlines/caching.py:78-81]().

**Sources:** [outlines/caching.py:42-83](), [tests/test_cache.py:128-168]()

## Configuration

The cache location is determined based on a hierarchy of environment variables and system defaults.

### Directory Resolution Logic

1.  **`OUTLINES_CACHE_DIR`**: If set, this path takes absolute precedence [outlines/caching.py:59-61]().
2.  **`XDG_CACHE_HOME`**: If the first is not set, it uses `$XDG_CACHE_HOME/outlines` [outlines/caching.py:62-63]().
3.  **Default Home**: Defaults to `~/.cache/outlines` [outlines/caching.py:64-65]().
4.  **Fallback**: If the home directory is unavailable (e.g., in some Docker environments), it falls back to the system temporary directory [outlines/caching.py:67-69]().

**Sources:** [outlines/caching.py:56-70]()

### Cache Policy

The cache is initialized with an `eviction_policy="none"` and `cull_limit=0`, meaning it will grow indefinitely unless manually cleared or invalidated by a version change [outlines/caching.py:71-76]().

## Usage and Control

### The @cache Decorator

The `cache` decorator is the primary interface for memoization. It supports both synchronous and asynchronous functions [outlines/caching.py:86-113]().

**Functionality Flow:**
1.  Generates a unique `cache_key` using `diskcache.core.args_to_key` based on the function name and arguments [outlines/caching.py:111-145]().
2.  Checks if `_caching_enabled` is True [outlines/caching.py:116-132]().
3.  Attempts to retrieve the result from the `CloudpickleDisk` [outlines/caching.py:120-135]().
4.  If the result is missing (`ENOVAL`), executes the function and stores the result [outlines/caching.py:122-140]().

**Sources:** [outlines/caching.py:86-153]()

### Enabling and Disabling Caching

Caching can be toggled globally or scoped using a context manager.

*   **`disable_cache()`**: Sets a global flag `_caching_enabled` to `False` for the remainder of the session [outlines/caching.py:156-177]().
*   **`cache_disabled()`**: A context manager that temporarily disables caching [outlines/caching.py:186-196]().
*   **`clear_cache()`**: Completely erases the disk cache contents [outlines/caching.py:180-183]().

**Sources:** [outlines/caching.py:156-196]()

## System Diagrams

### Data Flow: Natural Language to Disk Entities

This diagram illustrates how a user-defined function and its parameters are transformed into persistent disk entities.

**Cache Key and Storage Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Code)"
        UserFn["@cache function 'my_llm_call'"]
        Params["Arguments: prompt='Hello', temp=0.7"]
    end

    subgraph "Code Entity Space (outlines.caching)"
        Wrapper["wrapper function (outlines/caching.py:115)"]
        KeyGen["args_to_key (outlines/caching.py:145)"]
        Pickler["CloudpickleDisk.put (outlines/caching.py:22)"]
        DiskCache["diskcache.Cache (outlines/caching.py:71)"]
    end

    UserFn --> Wrapper
    Params --> KeyGen
    KeyGen --> Pickler
    Pickler --> DiskCache
    DiskCache --> Disk[(".cache/outlines/db.sqlite + data files")]
```
**Sources:** [outlines/caching.py:22-24](), [outlines/caching.py:71-76](), [outlines/caching.py:115-145]()

### Cache Retrieval Logic

This diagram details the internal decision logic when a cached function is invoked.

**Execution Flow for Cached Functions**
```mermaid
flowchart TD
    Start["Call wrapped function"] --> CheckEnabled{"_caching_enabled? (outlines/caching.py:116)"}
    CheckEnabled -- No --> Exec["Execute cached_function"]
    CheckEnabled -- Yes --> GenKey["Generate cache_key (outlines/caching.py:143)"]
    
    GenKey --> Lookup["memory.get(cache_key) (outlines/caching.py:120)"]
    Lookup --> Found{"Result == ENOVAL?"}
    
    Found -- No --> Return["Return cached result"]
    Found -- Yes --> Run["Execute cached_function"]
    
    Run --> Store["memory.set(cache_key, result) (outlines/caching.py:124)"]
    Store --> Return
```
**Sources:** [outlines/caching.py:113-141]()

---

# Page: Templates and Prompting

# Templates and Prompting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/babyagi.py](examples/babyagi.py)
- [examples/math_generate_code.py](examples/math_generate_code.py)
- [examples/meta_prompting.py](examples/meta_prompting.py)
- [examples/pick_odd_one_out.py](examples/pick_odd_one_out.py)
- [examples/react.py](examples/react.py)
- [examples/self_consistency.py](examples/self_consistency.py)
- [outlines/__init__.py](outlines/__init__.py)
- [outlines/templates.py](outlines/templates.py)
- [tests/test_templates.py](tests/test_templates.py)

</details>



This page provides an overview of Outlines' template system and advanced prompting patterns. The `Template` class enables structured prompt engineering by separating prompt logic from application code using Jinja2 templating. Combined with the `Generator` class, templates support sophisticated prompting workflows including few-shot learning, chain-of-thought reasoning, and multi-step agent patterns.

For detailed documentation of the `Template` class and its filters, see page **5.1: Template System**. For concrete examples of prompting techniques with implementation details, see page **5.2: Advanced Prompting Patterns**.

## Template System Overview

The template system is implemented in [outlines/templates.py:1-202]() and provides Jinja2-based prompt templating with specialized features for LLM workflows:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| **Template Class** | Dynamic prompt construction with variables and control flow | `Template.from_string()`, `Template.from_file()` |
| **Built-in Filters** | Extract function metadata (name, docstring, source, args, schema) | `name`, `description`, `source`, `signature`, `args`, `schema` filters |
| **File Templates** | Version-controlled prompts with inheritance and includes | `jinja2.FileSystemLoader` with `extends` and `include` directives |
| **Custom Filters** | User-defined filters for domain-specific formatting | `filters` parameter in `from_string()` and `from_file()` |

**Sources:** [outlines/templates.py:59-122](), [outlines/templates.py:156-200]()

## Integration with Generator

Templates integrate with the `Generator` class to enable structured prompting workflows. The typical pattern involves:

1. **Template Creation**: Define prompts using `Template.from_string()` or `Template.from_file()`.
2. **Template Rendering**: Call the template instance with variables to generate a prompt string.
3. **Generation**: Pass the rendered prompt to a `Generator` (for structured output) or a model directly.

#### Template and Generator Integration Pattern

```mermaid
graph LR
    TemplateFile["Template.from_file('prompts/example.txt')"]
    TemplateStr["Template.from_string(content)"]
    TemplateCall["template(var1=value, var2=value)"]
    PromptStr["Rendered Prompt String"]
    Model["outlines.from_openai()"]
    GeneratorClass["Generator(model, output_type)"]
    Generation["generator(prompt)"]
    Result["Structured Output"]
    
    TemplateFile --> TemplateCall
    TemplateStr --> TemplateCall
    TemplateCall --> PromptStr
    PromptStr --> Generation
    Model --> GeneratorClass
    GeneratorClass --> Generation
    Generation --> Result
```

**Sources:** [examples/babyagi.py:20-23](), [examples/react.py:24-43](), [examples/meta_prompting.py:25-29](), [outlines/generator.py:1-20]()

## Basic Template Usage Example

The following example from the codebase demonstrates the template pattern:

```python
# Create template from string
solve_template = Template.from_string(
    """{{question}}
    Rephrase : : as a true or false statement, identify an Object, relationship and subject
    """
)

# Create model
model = outlines.from_openai(client, "gpt-4o-mini")

# Render template and generate
prompt = solve_template(question="What is 2+2?")
answer = model(prompt, max_tokens=500)
```

Templates support Jinja2 features including conditionals, loops, and filters:

```python
# Template with loop and custom variables
few_shot_template = Template.from_string(
    """
    {% for example in examples %}
    QUESTION: {{example.question}}
    CODE: {{example.code}}
    {% endfor %}
    QUESTION: {{question}}
    CODE:"""
)
```

**Sources:** [examples/meta_prompting.py:25-42](), [examples/math_generate_code.py:23-32]()

## File-Based Template Organization

The codebase demonstrates organized prompt management using file-based templates. The BabyAGI example loads multiple prompt templates from files:

```python
# Load prompts from files
perform_task_ppt = Template.from_file("prompts/babyagi_perform_task.txt")
create_tasks_ppt = Template.from_file("prompts/babyagi_create_task.txt")
prioritize_tasks_ppt = Template.from_file("prompts/babyagi_prioritize_task.txt")

# Use templates in workflow
prompt = perform_task_ppt(objective=objective, task=task)
result = complete(prompt)
```

File-based templates support Jinja2's `extends` and `include` directives for template composition and reuse.

**Sources:** [examples/babyagi.py:21-23](), [examples/pick_odd_one_out.py:22](), [tests/test_templates.py:236-297]()

## Advanced Prompting Patterns Overview

The codebase includes several examples demonstrating advanced prompting techniques. These patterns combine templates with structured generation to implement sophisticated LLM workflows:

| Pattern | Example | Purpose | Key Techniques |
|---------|---------|---------|----------------|
| **Chain-of-Thought** | [examples/pick_odd_one_out.py]() | Multi-step reasoning with intermediate outputs | Few-shot examples, structured reasoning, stop sequences |
| **ReAct** | [examples/react.py]() | Reasoning + Acting with tool use | Thought-Action-Observation loop, JSON schema for choices |
| **Meta-Prompting** | [examples/meta_prompting.py]() | Dynamic expert selection and multi-stage prompting | Template composition, context building, expert simulation |
| **BabyAGI** | [examples/babyagi.py]() | Autonomous task management agent | File-based templates, task decomposition |
| **Self-Consistency** | [examples/self_consistency.py]() | Multiple reasoning paths with voting | Sampling `n` outputs, regex extraction, consensus selection |
| **Code Generation** | [examples/math_generate_code.py]() | Few-shot learning for code generation | In-context examples, code execution |

These patterns are explored in detail on page **5.2: Advanced Prompting Patterns**.

**Sources:** [examples/react.py:1-106](), [examples/babyagi.py:1-123](), [examples/meta_prompting.py:1-169](), [examples/pick_odd_one_out.py:1-47](), [examples/self_consistency.py:1-74](), [examples/math_generate_code.py:1-45]()

## Template and Structured Generation Pattern

Templates work seamlessly with structured generation to implement complex workflows. The following pattern is common in the codebase:

#### ReAct Pattern with Templates and JSON Schema

```mermaid
sequenceDiagram
    participant User
    participant Template["Template.from_string()"]
    participant Model["outlines.from_openai()"]
    participant ModeGen["Generator(model, mode_schema)"]
    participant ActionGen["Generator(model, action_schema)"]
    participant TextGen["Generator(model)"]
    participant ExternalAPI["search_wikipedia()"]
    
    User->>Template: Create ReAct prompt template
    User->>Model: Initialize model
    User->>ModeGen: Generator with mode_schema (Tho/Act)
    User->>ActionGen: Generator with action_schema (Search/Finish)
    User->>TextGen: Generator for free text
    
    loop "ReAct Loop"
        User->>ModeGen: Generate mode choice
        ModeGen-->>User: "Tho" or "Act"
        
        alt "Mode is Tho"
            User->>TextGen: Generate thought
            TextGen-->>User: Reasoning text
        else "Mode is Act"
            User->>ActionGen: Generate action choice
            ActionGen-->>User: "Search" or "Finish"
            
            alt "Action is Search"
                User->>TextGen: Generate search query
                TextGen-->>User: Query text
                User->>ExternalAPI: search_wikipedia(query)
                ExternalAPI-->>User: Search results
            else "Action is Finish"
                User->>User: Break loop
            end
        end
    end
```

This pattern demonstrates:
- Templates for multi-turn prompt construction [examples/react.py:38-42]().
- `JsonSchema` constraints for structured choices [examples/react.py:56-75]().
- Multiple `Generator` instances with different output types [examples/react.py:77-79]().
- Integration with external APIs [examples/react.py:45-50]().

**Sources:** [examples/react.py:24-105](), [examples/pick_odd_one_out.py:22-46]()

## Custom Filter System

Templates include a set of custom Jinja2 filters for working with functions and schemas:

| Filter | Implementation | Purpose |
|--------|----------|---------|
| `name` | `get_fn_name` | Extract callable name [outlines/templates.py:203-214]() |
| `description` | `get_fn_description` | Get first line of docstring [outlines/templates.py:228-234]() |
| `source` | `get_fn_source` | Get function source code [outlines/templates.py:245-251]() |
| `signature` | `get_fn_signature` | Extract function signature [outlines/templates.py:262-268]() |
| `args` | `get_fn_args` | Get formatted argument list [outlines/templates.py:216-226]() |
| `schema` | `get_schema` | Render Pydantic/dict schemas [outlines/templates.py:280-286]() |

**Sources:** [outlines/templates.py:188-200](), [tests/test_templates.py:182-234]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/versioning.md](docs/community/versioning.md)
- [docs/features/utility/template.md](docs/features/utility/template.md)
- [outlines/__init__.py](outlines/__init__.py)
- [outlines/templates.py](outlines/templates.py)
- [tests/test_templates.py](tests/test_templates.py)

</details>



The Template System provides a Jinja2-based prompt engineering framework for creating reusable, dynamic prompts with variable substitution and advanced introspection capabilities. It serves as the primary interface for separating prompt structure from application logic, enabling maintainable and testable prompt designs.

For information about advanced prompting patterns (meta-prompting, ReAct, chain-of-thought), see [Advanced Prompting Patterns](#5.2). For the Generator interface that consumes rendered templates, see [Generator Interface](#4.1).

## Architecture Overview

The Template System is implemented in [outlines/templates.py:1-322]() and consists of three main components: the `Template` class, the Jinja2 environment configuration, and a set of built-in filters for function introspection.

```mermaid
graph TB
    subgraph "User Interface"
        UserCode["User Code"]
        TemplateStr["Template String"]
        TemplateFile["Template File (.txt)"]
        Variables["Template Variables"]
    end
    
    subgraph "Template Class"
        Template["Template (dataclass)"]
        FromString["Template.from_string()"]
        FromFile["Template.from_file()"]
        Call["Template.__call__()"]
    end
    
    subgraph "Template Building"
        BuildString["build_template_from_string()"]
        BuildFile["build_template_from_file()"]
        CreateEnv["create_jinja_env()"]
    end
    
    subgraph "Jinja2 Environment"
        JinjaEnv["jinja2.Environment"]
        JinjaTemplate["jinja2.Template"]
        Loader["jinja2.FileSystemLoader"]
    end
    
    subgraph "Built-in Filters"
        NameFilter["name: get_fn_name()"]
        DescFilter["description: get_fn_description()"]
        SourceFilter["source: get_fn_source()"]
        SigFilter["signature: get_fn_signature()"]
        ArgsFilter["args: get_fn_args()"]
        SchemaFilter["schema: get_schema()"]
    end
    
    subgraph "Output"
        RenderedStr["Rendered String"]
        Generator["outlines.Generator"]
    end
    
    UserCode --> FromString
    UserCode --> FromFile
    TemplateStr --> FromString
    TemplateFile --> FromFile
    
    FromString --> BuildString
    FromFile --> BuildFile
    
    BuildString --> CreateEnv
    BuildFile --> CreateEnv
    BuildFile --> Loader
    
    CreateEnv --> JinjaEnv
    Loader --> JinjaEnv
    
    JinjaEnv --> NameFilter
    JinjaEnv --> DescFilter
    JinjaEnv --> SourceFilter
    JinjaEnv --> SigFilter
    JinjaEnv --> ArgsFilter
    JinjaEnv --> SchemaFilter
    
    JinjaEnv --> JinjaTemplate
    
    FromString --> Template
    FromFile --> Template
    Template --> JinjaTemplate
    
    UserCode --> Call
    Variables --> Call
    Call --> JinjaTemplate
    JinjaTemplate --> RenderedStr
    
    RenderedStr --> Generator
```

**Template System Data Flow**

Sources: [outlines/templates.py:1-322]()

## Template Class

The `Template` class is a dataclass wrapper around `jinja2.Template` that provides factory methods for template creation and a callable interface for rendering.

```mermaid
classDiagram
    class Template {
        +jinja2.Template template
        +__call__(*args, **kwargs) str
        +from_string(content: str, filters: Dict) Template
        +from_file(path: Path, filters: Dict) Template
    }
    
    class jinja2_Template {
        +render(**kwargs) str
    }
    
    Template --> jinja2_Template : contains
```

**Template Class Structure**

### Template Constructor

The `Template` class is defined as a dataclass at [outlines/templates.py:58-66]():

| Attribute | Type | Description |
|-----------|------|-------------|
| `template` | `jinja2.Template` | The underlying Jinja2 template instance |

### Rendering Method

The `__call__` method at [outlines/templates.py:68-77]() provides the rendering interface:

- **Parameters**: Accepts keyword arguments that are passed to the Jinja2 template.
- **Returns**: `str` - The rendered template content.
- **Implementation**: Delegates to `self.template.render(**kwargs)` [outlines/templates.py:77]().

Sources: [outlines/templates.py:58-77]()

## Template Creation Methods

### from_string Method

The `from_string` class method at [outlines/templates.py:79-95]() creates a template from a string:

```mermaid
graph LR
    ContentStr["content: str"] --> FromString["Template.from_string()"]
    Filters["filters: Dict"] --> FromString
    FromString --> BuildString["build_template_from_string()"]
    BuildString --> CleanDoc["inspect.cleandoc()"]
    BuildString --> RemoveWS["Regex whitespace cleanup"]
    BuildString --> CreateEnv["create_jinja_env()"]
    CreateEnv --> JinjaTemplate["jinja2.Template"]
    JinjaTemplate --> Template["Template instance"]
```

**String Template Creation Pipeline**

The `build_template_from_string` function at [outlines/templates.py:125-144]() performs the following operations:

1. **Dedent**: Uses `inspect.cleandoc()` to remove common leading whitespace [outlines/templates.py:129]().
2. **Preserve trailing linebreaks**: Adds back a newline if the original content ended with double newlines [outlines/templates.py:133-135]().
3. **Whitespace normalization**: Applies regex pattern `r"(?![\r\n])(\b\s+)"` to collapse whitespaces except those following a newline [outlines/templates.py:140]().
4. **Environment creation**: Calls `create_jinja_env(None, filters)` [outlines/templates.py:142]().
5. **Template compilation**: Uses `env.from_string(cleaned_template)` to create the Jinja2 template [outlines/templates.py:144]().

Sources: [outlines/templates.py:79-95](), [outlines/templates.py:125-144]()

### from_file Method

The `from_file` class method at [outlines/templates.py:97-122]() creates a template from a file:

```mermaid
graph LR
    PathObj["path: Path"] --> FromFile["Template.from_file()"]
    Filters["filters: Dict"] --> FromFile
    FromFile --> BuildFile["build_template_from_file()"]
    BuildFile --> ExtractDir["os.path.dirname()"]
    ExtractDir --> FSLoader["jinja2.FileSystemLoader"]
    FSLoader --> CreateEnv["create_jinja_env()"]
    BuildFile --> GetTemplate["env.get_template()"]
    GetTemplate --> JinjaTemplate["jinja2.Template"]
    JinjaTemplate --> Template["Template instance"]
```

**File Template Creation Pipeline**

The `build_template_from_file` function at [outlines/templates.py:147-153]() performs:

1. **Directory extraction**: Gets the absolute directory path containing the template file [outlines/templates.py:150]().
2. **FileSystemLoader**: Creates a `jinja2.FileSystemLoader` pointing to that directory [outlines/templates.py:151]().
3. **Environment creation**: Calls `create_jinja_env()` with the loader and custom filters [outlines/templates.py:151]().
4. **Template loading**: Uses `env.get_template()` with the base filename [outlines/templates.py:153]().

This approach enables Jinja2 features like `{% include %}` and `{% extends %}` that reference other files in the same directory or subdirectories [outlines/templates.py:102-104]().

Sources: [outlines/templates.py:97-122](), [outlines/templates.py:147-153]()

## Jinja2 Environment Configuration

The `create_jinja_env` function at [outlines/templates.py:156-200]() configures the Jinja2 environment with specific settings and built-in filters:

### Environment Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `loader` | Optional `BaseLoader` | Filesystem loader for file-based templates |
| `trim_blocks` | `True` | Remove first newline after template tags [outlines/templates.py:182]() |
| `lstrip_blocks` | `True` | Strip leading whitespace from line start to block [outlines/templates.py:183]() |
| `keep_trailing_newline` | `True` | Preserve trailing newlines in templates [outlines/templates.py:184]() |
| `undefined` | `jinja2.StrictUndefined` | Raise errors for undefined variables [outlines/templates.py:185]() |

### Filter Registration

The environment registers six built-in filters and any user-provided custom filters:

```mermaid
graph TB
    CreateEnv["create_jinja_env()"]
    
    subgraph "Built-in Filters"
        NameF["name -> get_fn_name"]
        DescF["description -> get_fn_description"]
        SourceF["source -> get_fn_source"]
        SigF["signature -> get_fn_signature"]
        ArgsF["args -> get_fn_args"]
        SchemaF["schema -> get_schema"]
    end
    
    subgraph "User Filters"
        CustomF["filters: Dict[str, Callable]"]
    end
    
    CreateEnv --> NameF
    CreateEnv --> DescF
    CreateEnv --> SourceF
    CreateEnv --> SigF
    CreateEnv --> ArgsF
    CreateEnv --> SchemaF
    CreateEnv --> CustomF
    
    CustomF -.->|"may override"| NameF
    CustomF -.->|"may override"| DescF
    CustomF -.->|"may override"| SourceF
    CustomF -.->|"may override"| SigF
    CustomF -.->|"may override"| ArgsF
    CustomF -.->|"may override"| SchemaF
```

**Filter Registration Flow**

User-provided filters in the `filters` parameter can override built-in filters, allowing customization of filter behavior [outlines/templates.py:195-198]().

Sources: [outlines/templates.py:156-200]()

## Built-in Filters

The Template System provides six built-in filters that use Python's `inspect` module to extract metadata from functions and classes.

### name Filter

**Implementation**: [outlines/templates.py:203-213]()  
**Function**: `get_fn_name(fn: Callable) -> str`

Extracts the name of a callable:
- If `fn` has `__name__`, returns it [outlines/templates.py:211]().
- Otherwise, returns `type(fn).__name__` [outlines/templates.py:209]().
- Raises `TypeError` if `fn` is not callable [outlines/templates.py:206]().

### args Filter

**Implementation**: [outlines/templates.py:216-225]()  
**Function**: `get_fn_args(fn: Callable) -> str`

Extracts function arguments with type annotations and defaults:
- Uses `inspect.signature(fn)` [outlines/templates.py:222]().
- Joins parameters into a comma-separated string [outlines/templates.py:223-224]().

### description Filter

**Implementation**: [outlines/templates.py:228-239]()  
**Function**: `get_fn_description(fn: Callable) -> str`

Extracts the first line of a callable's docstring using `inspect.getdoc(fn)` [outlines/templates.py:233-238]().

### source Filter

**Implementation**: [outlines/templates.py:242-254]()  
**Function**: `get_fn_source(fn: Callable) -> str`

Retrieves the complete source code of a callable:
- Uses `inspect.getsource(fn)` [outlines/templates.py:247]().
- Applies `textwrap.dedent()` [outlines/templates.py:247]().
- Uses regex to extract from the `def` keyword onwards [outlines/templates.py:249-250]().

### signature Filter

**Implementation**: [outlines/templates.py:257-269]()  
**Function**: `get_fn_signature(fn: Callable) -> str`

Extracts the parameter list from a function signature using regex on the source code [outlines/templates.py:262-267]().

### schema Filter

**Implementation**: [outlines/templates.py:272-298]()  
**Function**: `get_schema(model: Any) -> str`

Uses `functools.singledispatch` to handle different schema types:
- **dict**: Pretty-prints with `json.dumps(model, indent=2)` [outlines/templates.py:279-282]().
- **BaseModel**: Extracts Pydantic JSON schema and simplifies it via `parse_pydantic_schema` [outlines/templates.py:285-298]().

Sources: [outlines/templates.py:203-321]()

## Template Composition

Templates can be nested and composed by passing the output of one template as a variable to another.

```python
# Create component templates
user_template = Template.from_string("User: {{ query }}")
system_template = Template.from_string("System: {{ instruction }}")

# Create a composite template
chat_template = Template.from_string("""
{{ system }}
{{ user }}
""")

# Render composite
prompt = chat_template(
    system=system_template(instruction="You are a helpful assistant."),
    user=user_template(query="What is machine learning?")
)
```

Sources: [docs/features/utility/template.md:37-64]()

## Vision and Multimodal Support

The `Vision` factory function is provided for backward compatibility but is deprecated in favor of using `outlines.inputs.Image` directly [outlines/templates.py:21-55]().

```mermaid
graph LR
    VisionFn["Vision(prompt, PILImage)"]
    ImageInput["outlines.inputs.Image"]
    OutputList["[prompt, Image]"]
    
    VisionFn --> ImageInput
    ImageInput --> OutputList
```

**Vision Function Transformation**

The `Vision` function returns a list containing the text prompt and an `Image` instance, which is the expected input format for multimodal models in Outlines [outlines/templates.py:55]().

Sources: [outlines/templates.py:21-55](), [tests/test_templates.py:44-67]()

## Integration with Generator

The `Template` class is the standard way to construct inputs for the `Generator` class.

```mermaid
graph LR
    Template["Template instance"]
    Variables["Variable dict"]
    RenderCall["template(**variables)"]
    RenderedStr["Rendered string"]
    Generator["outlines.Generator"]
    
    Template --> RenderCall
    Variables --> RenderCall
    RenderCall --> RenderedStr
    RenderedStr --> Generator
```

**Template-to-Generator Flow**

Sources: [outlines/templates.py:1-77](), [outlines/__init__.py:13-18]()

---

# Page: Advanced Prompting Patterns

# Advanced Prompting Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/examples.md](docs/community/examples.md)
- [examples/babyagi.py](examples/babyagi.py)
- [examples/math_generate_code.py](examples/math_generate_code.py)
- [examples/meta_prompting.py](examples/meta_prompting.py)
- [examples/pick_odd_one_out.py](examples/pick_odd_one_out.py)
- [examples/react.py](examples/react.py)
- [examples/self_consistency.py](examples/self_consistency.py)

</details>



## Purpose and Scope

This document covers advanced prompting techniques that leverage the `outlines` library to implement sophisticated reasoning patterns with language models. These patterns combine the Template system ([see 5.1]()) with structured generation capabilities ([see 3]()) to create more reliable and powerful LLM applications.

The patterns documented here include:
- **Chain-of-Thought (CoT)**: Explicit reasoning steps before final answers.
- **Self-consistency**: Majority voting over multiple reasoning paths.
- **ReAct (Reasoning + Acting)**: Interleaving reasoning with external tool use.
- **Meta-prompting**: Transformative techniques like "Ask an Expert" or "Split into Steps".
- **Autonomous Task Decomposition**: Dynamic task management as seen in BabyAGI.

For basic template usage, see [Template System](). For structured output types, see [Structured Generation]().

---

## Pattern Architecture Overview

Advanced prompting patterns in `outlines` combine three core components to create reliable multi-step reasoning workflows:

**Pattern Architecture Diagram**
```mermaid
graph TB
    subgraph "Input Layer"
        Question["User Question/Task"]
        Examples["Few-Shot Examples"]
    end
    
    subgraph "Template Layer"
        TemplateFile["Template.from_file()"]
        TemplateString["Template.from_string()"]
        Composition["Template Composition"]
    end
    
    subgraph "Generation Layer"
        Generator["Generator(model, schema)"]
        TextGen["Generator(model)"]
        StructuredGen["Generator(model, JsonSchema/Regex/CFG)"]
    end
    
    subgraph "Control Flow Layer"
        Sequential["Sequential Generation"]
        Iterative["Iterative Loops"]
        Conditional["Conditional Branching"]
    end
    
    subgraph "Output Layer"
        IntermediateResult["Intermediate Reasoning"]
        FinalAnswer["Final Answer"]
        StructuredOutput["Structured Output"]
    end
    
    Question --> TemplateFile
    Examples --> TemplateString
    TemplateFile --> Generator
    TemplateString --> TextGen
    Composition --> StructuredGen
    
    Generator --> Sequential
    TextGen --> Iterative
    StructuredGen --> Conditional
    
    Sequential --> IntermediateResult
    Iterative --> FinalAnswer
    Conditional --> StructuredOutput
```
**Sources:** [examples/react.py:1-106](), [examples/babyagi.py:1-123](), [examples/meta_prompting.py:1-169]()

---

## Chain-of-Thought Prompting

Chain-of-Thought (CoT) prompting guides the model through explicit reasoning steps before producing a final answer. `outlines` enhances CoT by combining free-form reasoning with structured extraction.

### Basic Chain-of-Thought Pattern

The pattern involves two generation phases: reasoning generation and answer extraction.

**CoT Sequence Diagram**
```mermaid
sequenceDiagram
    participant User
    participant Template
    participant Generator
    participant Model
    
    User->>Template: Question + Examples
    Template->>Generator: Formatted Prompt
    Note over Generator: Phase 1: Reasoning
    Generator->>Model: generate(prompt, stop=signal)
    Model-->>Generator: Reasoning text
    Note over Generator: Phase 2: Answer Extraction
    Generator->>Model: generate(prompt + reasoning, schema)
    Model-->>Generator: Structured answer
    Generator-->>User: Final result
```
**Sources:** [examples/pick_odd_one_out.py:1-47]()

### Implementation with Outlines

The odd-one-out example demonstrates CoT with structured answer extraction:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `Template.from_file()` | Load prompt with examples | [examples/pick_odd_one_out.py:22]() |
| `Generator(model)` | Unrestricted text generation for reasoning | [examples/pick_odd_one_out.py:37]() |
| `Generator(model, options_schema)` | Structured answer extraction via `JsonSchema` | [examples/pick_odd_one_out.py:38]() |
| `stop` parameter | Control where reasoning ends | [examples/pick_odd_one_out.py:41]() |

**Sources:** [examples/pick_odd_one_out.py:1-47]()

---

## Self-Consistency

Self-consistency improves reasoning reliability by generating multiple reasoning paths and selecting the most consistent answer through majority voting.

### Self-Consistency Architecture

```mermaid
graph TB
    Prompt["Initial Prompt"]
    Generate["generator(prompt, n=10)"]
    
    subgraph "Parallel Generations"
        A1["Answer Path 1"]
        A2["Answer Path 2"]
        A3["Answer Path 3"]
        AN["Answer Path N"]
    end
    
    subgraph "Answer Extraction"
        E1["Extract digit from Path 1"]
        E2["Extract digit from Path 2"]
        E3["Extract digit from Path 3"]
        EN["Extract digit from Path N"]
    end
    
    subgraph "Voting"
        Count["Count occurrences"]
        Vote["Select majority"]
    end
    
    Prompt --> Generate
    Generate --> A1
    Generate --> A2
    Generate --> A3
    Generate --> AN
    
    A1 --> E1
    A2 --> E2
    A3 --> E3
    AN --> EN
    
    E1 --> Count
    E2 --> Count
    E3 --> Count
    EN --> Count
    
    Count --> Vote
```
**Sources:** [examples/self_consistency.py:1-74]()

### Implementation Pattern

The pattern leverages the `n` parameter in the `Generator` to sample multiple completions.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `generator(prompt, n=10)` | Generate multiple reasoning paths | [examples/self_consistency.py:52]() |
| `re.findall(r"\d+", answer)` | Extract numerical answers from paths | [examples/self_consistency.py:57]() |
| `np.unique(digits, return_counts=True)` | Count answer frequencies | [examples/self_consistency.py:64]() |

**Sources:** [examples/self_consistency.py:1-74]()

---

## ReAct Framework

ReAct (Reasoning + Acting) alternates between reasoning steps ("Thoughts") and actions ("Acts") that query external sources ("Observations").

### ReAct Execution Flow

```mermaid
graph TB
    Start["Initial Question"]
    
    subgraph "ReAct Loop"
        direction TB
        GenMode["Generate Mode: Tho/Act"]
        CheckMode{"Mode?"}
        
        subgraph "Thought Branch"
            GenThought["Generate free-text thought"]
            AppendThought["Append thought to prompt"]
        end
        
        subgraph "Action Branch"
            GenAction["Generate Action: Search/Finish"]
            CheckAction{"Action?"}
            GenSubject["Generate search subject"]
            SearchWiki["search_wikipedia(subject)"]
            AppendObs["Append observation to prompt"]
        end
    end
    
    Start --> GenMode
    GenMode --> CheckMode
    CheckMode -->|"Tho"| GenThought
    CheckMode -->|"Act"| GenAction
    
    GenThought --> AppendThought
    AppendThought --> GenMode
    
    GenAction --> CheckAction
    CheckAction -->|"Search"| GenSubject
    CheckAction -->|"Finish"| End["Return final answer"]
    
    GenSubject --> SearchWiki
    SearchWiki --> AppendObs
    AppendObs --> GenMode
```
**Sources:** [examples/react.py:1-106]()

### Implementation Components

The ReAct pattern uses three distinct `Generator` instances to control the state machine:

| Entity | Role | Code Entity |
|-----------|------|---------|
| `mode_generator` | Select "Tho" or "Act" | [examples/react.py:77]() |
| `action_generator` | Select "Search" or "Finish" | [examples/react.py:78]() |
| `text_generator` | Unconstrained reasoning/search terms | [examples/react.py:79]() |
| `search_wikipedia` | External tool function | [examples/react.py:45]() |

**Sources:** [examples/react.py:1-106]()

---

## Meta-Prompting

Meta-prompting involves using the model to transform the problem space before solving it.

### Meta-Prompting Patterns

**Meta-Prompting Logic Flow**
```mermaid
graph TB
    subgraph "Split Into Steps"
        Q1["Original Question"]
        R1["Rephrase as true/false"]
        I1["Identify Object/Relationship/Subject"]
        S1["Solve step by step"]
    end
    
    subgraph "Fill in the Blanks"
        Q2["Original Question"]
        D2["Determine goal: 'we will analyze...'"]
        B2["Generate completion with stop='.'"]
        E2["Execute: 'Let's begin'"]
    end
    
    subgraph "Ask an Expert"
        Q3["Original Question"]
        F3["Find expert using Expert Generator"]
        A3["Ask expert the question"]
        G3["Get expert's answer"]
    end
    
    Q1 --> R1 --> I1 --> S1
    Q2 --> D2 --> B2 --> E2
    Q3 --> F3 --> A3 --> G3
```
**Sources:** [examples/meta_prompting.py:1-169]()

### Pattern Details

1.  **Split Into Steps**: Rephrases the question into components (Object, relationship, subject) to clarify the logic before answering [examples/meta_prompting.py:24-42]().
2.  **Fill in the Blanks**: Guides the model to explicitly state a plan by starting a sentence ("In order to solve this problem...") and stopping at the first period [examples/meta_prompting.py:45-63]().
3.  **Ask an Expert**: Simulates a qualified expert (e.g., a philosopher or scientist) to provide domain-specific answers [examples/meta_prompting.py:66-102]().

---

## Autonomous Task Decomposition (BabyAGI)

BabyAGI implements an autonomous agent loop that executes, creates, and prioritizes tasks based on an objective.

### BabyAGI Logic and Code Entities

```mermaid
graph TB
    Start["Objective + First Task"]
    
    subgraph "BabyAGI Loop [one_cycle]"
        direction TB
        Pop["task_list.popleft()"]
        Perform["perform_task_ppt<br/>Execute Task"]
        Result["Task Result"]
        Create["create_tasks_ppt<br/>Generate Subtasks"]
        Parse["create_tasks_fmt()"]
        Add["Add tasks to task_list"]
        Prioritize["prioritize_tasks_ppt<br/>Reorder Queue"]
        ParsePri["prioritize_tasks_fmt()"]
    end
    
    Start --> Pop
    Pop --> Perform
    Perform --> Result
    Result --> Create
    Create --> Parse
    Parse --> Add
    Add --> Prioritize
    Prioritize --> ParsePri
    ParsePri --> Pop
```
**Sources:** [examples/babyagi.py:1-123]()

### Core Components

| Function/Template | Purpose | Code Reference |
|-----------|---------|----------------|
| `one_cycle` | Main execution loop | [examples/babyagi.py:61]() |
| `perform_task_ppt` | Template for executing a specific task | [examples/babyagi.py:21]() |
| `create_tasks_ppt` | Template for generating new tasks from results | [examples/babyagi.py:22]() |
| `prioritize_tasks_ppt` | Template for ranking the task queue | [examples/babyagi.py:23]() |
| `create_tasks_fmt` | Logic to parse text into a list of strings | [examples/babyagi.py:26]() |

**Sources:** [examples/babyagi.py:1-123]()

---

## Few-Shot Learning Patterns

Few-shot learning provides context through examples within the prompt. `outlines` uses Jinja2 loops to render these dynamically.

### Math Code Generation Example

This pattern generates executable Python code to solve math problems.

**Template Structure:**
```jinja2
{% for example in examples %}
QUESTION: {{example.question}}
CODE: {{example.code}}

{% endfor %}
QUESTION: {{question}}
CODE:
```
**Sources:** [examples/math_generate_code.py:23-32]()

**Execution Flow:**
1.  **Render**: `answer_with_code_prompt(question=question, examples=examples)` [examples/math_generate_code.py:40]().
2.  **Generate**: The model generates the Python expression [examples/math_generate_code.py:42]().
3.  **Execute**: `eval(code)` calculates the final result [examples/math_generate_code.py:36-37]().

---

## Best Practices

-   **Stop Tokens**: Use `stop` sequences to prevent models from hallucinating beyond the intended reasoning step [examples/meta_prompting.py:58](), [examples/react.py:94]().
-   **Prompt Accumulation**: In iterative patterns (ReAct, Meta-prompting), append previous answers back into the prompt to maintain state [examples/react.py:84](), [examples/meta_prompting.py:35]().
-   **Structured Validation**: Even in reasoning-heavy patterns, use `JsonSchema` or `enum` for the final decision step to ensure the output is machine-readable [examples/pick_odd_one_out.py:38](), [examples/react.py:56-75]().

**Sources:** [examples/react.py:1-106](), [examples/meta_prompting.py:1-169](), [examples/pick_odd_one_out.py:1-47]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/applications.py](outlines/applications.py)
- [outlines/grammars.py](outlines/grammars.py)
- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/test_applications.py](tests/test_applications.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)

</details>



This page covers advanced functionality in Outlines for power users, including custom type registration, sophisticated schema processing, and the `Application` class for building reusable generation components.

## Custom Types and Schema Processing

Outlines provides a comprehensive system for processing various schema formats and converting them into constraints that can guide text generation. This system handles multiple input formats and converts them to a unified representation via the Regular Expression DSL.

### Type System and DSL Architecture

The core of the advanced type system is the `Term` class, which serves as the base for all structured generation constraints. These terms can be combined using Python operators like `+` for sequences and `|` for alternatives.

```mermaid
classDiagram
    class Term {
        +validate(value)
        +matches(value)
        +to_regex()
        +__add__(other)
        +__or__(other)
    }
    class Regex {
        +pattern: str
    }
    class String {
        +value: str
    }
    class JsonSchema {
        +schema: str
    }
    class CFG {
        +definition: str
    }
    class Alternatives {
        +terms: List[Term]
    }
    class Sequence {
        +terms: List[Term]
    }

    Term <|-- Regex
    Term <|-- String
    Term <|-- JsonSchema
    Term <|-- CFG
    Term <|-- Alternatives
    Term <|-- Sequence
```
**Title: Outlines Term DSL Hierarchy**

Sources: [outlines/types/dsl.py:82-240](), [outlines/types/dsl.py:343-410]()

### Schema Conversion Utilities

Outlines includes utilities to bridge the gap between JSON schemas and Python code entities. The `schema_type_to_python` function can dynamically generate Pydantic models, `TypedDict` classes, or dataclasses from a JSON schema dictionary.

| Function | Output Entity | Source |
|----------|---------------|--------|
| `json_schema_dict_to_pydantic` | `type[BaseModel]` | [outlines/types/json_schema_utils.py:100-131]() |
| `json_schema_dict_to_typeddict` | `_TypedDictMeta` | [outlines/types/json_schema_utils.py:67-97]() |
| `json_schema_dict_to_dataclass` | `type` (dataclass) | [outlines/types/json_schema_utils.py:134-175]() |

For details, see [Custom Types and Schema Processing](#6.1).

## Application Class

The `Application` class encapsulates a prompt template and an output type into a reusable, callable object. This abstraction allows developers to define the "logic" of a generation task once and apply it across different models.

### Lifecycle and Lazy Initialization

The `Application` class manages the lifecycle of `Generator` instances. It performs lazy initialization, creating a `SteerableGenerator` or `BlackBoxGenerator` only when the application is first called with a specific model.

```mermaid
sequenceDiagram
    participant User
    participant App as Application
    participant Gen as Generator
    participant Model as Model Instance

    User->>App: __call__(model, vars)
    Note over App: Check if model changed
    App->>Gen: Generator(model, output_type)
    Gen-->>App: generator_instance
    App->>App: format template(vars)
    App->>Gen: __call__(prompt)
    Gen->>Model: generate
    Model-->>Gen: logits/tokens
    Gen-->>App: structured_output
    App-->>User: result
```
**Title: Application Call and Generator Initialization**

Sources: [outlines/applications.py:14-107](), [outlines/applications.py:98-103]()

### Key Features of Application
- **Model Switching**: If a different `Model` is passed to the same `Application` instance, it automatically invalidates the old generator and creates a new one compatible with the new model [outlines/applications.py:101-103]().
- **Template Integration**: Supports both Outlines `Template` objects and standard Python callables for prompt construction [outlines/applications.py:55-59]().
- **State Persistence**: Saves the generator to avoid the overhead of re-building Finite State Machines (FSMs) on every call [outlines/applications.py:98-100]().

For details, see [Application Class](#6.2).

## Specialized Type Modules

Outlines includes pre-defined specialized types for common domains, available in the `outlines.types` namespace:

- **Locale**: Types for languages and locales [outlines/types/__init__.py:21]().
- **Geography**: Support for `countries` (via `iso3166`) and `airports` (via `airportsdata`) [outlines/types/__init__.py:23-47]().
- **Common Patterns**: Built-in regex terms for `zip_codes`, `phone_numbers`, `isbn`, and `email` [outlines/types/__init__.py:128-140]().

Sources: [outlines/types/__init__.py:49-91]()

---

# Page: Custom Types and Schema Processing

# Custom Types and Schema Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/airports.py](outlines/types/airports.py)
- [outlines/types/countries.py](outlines/types/countries.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [outlines/types/locale/__init__.py](outlines/types/locale/__init__.py)
- [outlines/types/locale/us.py](outlines/types/locale/us.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)
- [tests/types/test_to_regex.py](tests/types/test_to_regex.py)

</details>



Outlines provides a flexible system for creating custom types and processing various schema formats. The type system consists of:

1.  **Term DSL Classes**: Composable types for defining output constraints.
2.  **Type Conversion**: `python_types_to_terms` converts Python types to `Term` instances.
3.  **Schema Processing**: `JsonSchema` class and utilities for converting between different schema representations.
4.  **Specialized Modules**: Built-in modules for locale-specific data, countries, and airports.

## Type System Architecture

```mermaid
graph TB
    subgraph "Python Type Space"
        PyTypes["Python Types<br/>int, str, Pydantic,<br/>dataclass, TypedDict,<br/>Enum, Literal"]
    end
    
    subgraph "Term DSL Space"
        PTT["python_types_to_terms()"]
        Terms["Term Classes<br/>String, Regex,<br/>JsonSchema, CFG,<br/>Choice, Alternatives"]
    end
    
    subgraph "Schema Conversion"
        JsonSchemaClass["JsonSchema Class"]
        ConvertTo["JsonSchema.convert_to()"]
        Utilities["json_schema_dict_to_*<br/>pydantic/typeddict/dataclass"]
    end
    
    subgraph "Regex Space"
        ToRegex["to_regex()"]
        RegexStr["Regex String"]
    end
    
    PyTypes --> PTT
    PTT --> Terms
    Terms --> JsonSchemaClass
    JsonSchemaClass --> ConvertTo
    ConvertTo --> Utilities
    Terms --> ToRegex
    ToRegex --> RegexStr
```

Sources: [outlines/types/dsl.py:1-13]()

## Python Types to Terms Conversion

The `python_types_to_terms` function in [outlines/types/dsl.py:707-799]() converts Python types into `Term` instances. This is the primary entry point for type conversion used by the generation system.

### Type Conversion Flow

```mermaid
graph TD
    Input["python_types_to_terms(ptype)"]
    
    CheckTerm{{"isinstance(Term)?"}}
    CheckBasic{{"Basic type?<br/>int/str/bool/float"}}
    CheckStructured{{"Structured?<br/>Pydantic/dataclass<br/>TypedDict"}}
    CheckGeneric{{"Generic type?<br/>Literal/Union<br/>list/tuple/dict"}}
    CheckEnum{{"is_enum()?"}}
    CheckCallable{{"is_callable()?"}}
    
    BasicTerm["types.integer<br/>types.string<br/>types.boolean<br/>types.number"]
    StructuredTerm["JsonSchema(ptype)"]
    EnumTerm["Alternatives([...])"]
    GenericHandler["_handle_literal()<br/>_handle_union()<br/>_handle_list()<br/>_handle_tuple()<br/>_handle_dict()"]
    CallableHandler["get_schema_from_signature()"]
    
    Input --> CheckTerm
    CheckTerm -->|Yes| ReturnTerm["Return as-is"]
    CheckTerm -->|No| CheckBasic
    CheckBasic -->|Yes| BasicTerm
    CheckBasic -->|No| CheckStructured
    CheckStructured -->|Yes| StructuredTerm
    CheckStructured -->|No| CheckEnum
    CheckEnum -->|Yes| EnumTerm
    CheckEnum -->|No| CheckGeneric
    CheckGeneric -->|Yes| GenericHandler
    CheckGeneric -->|No| CheckCallable
    CheckCallable -->|Yes| CallableHandler
    CheckCallable -->|No| Error["TypeError"]
```

Sources: [outlines/types/dsl.py:707-799]()

### Supported Type Conversions

| Python Type | Term Result | Source |
| :--- | :--- | :--- |
| `int` | `types.integer` | [outlines/types/dsl.py:729-730]() |
| `float` | `types.number` | [outlines/types/dsl.py:733-734]() |
| `bool` | `types.boolean` | [outlines/types/dsl.py:737-738]() |
| `str` | `types.string` | [outlines/types/dsl.py:731-732]() |
| `datetime` | `types.datetime` | [outlines/types/dsl.py:739-740]() |
| `Pydantic model` | `JsonSchema` | [outlines/types/dsl.py:758-759]() |
| `dataclass` | `JsonSchema` | [outlines/types/dsl.py:760-761]() |
| `TypedDict` | `JsonSchema` | [outlines/types/dsl.py:762-763]() |
| `Enum` | `Alternatives` | [outlines/types/dsl.py:771-782]() |
| `Literal` | `Alternatives` | [outlines/types/dsl.py:743-744]() |

## JSON Schema Utilities

The [outlines/types/json_schema_utils.py]() module provides utilities for converting JSON schema dictionaries back into Python type representations like Pydantic models, `TypedDicts`, or `dataclasses`.

### schema_type_to_python()

This function serves as a dispatcher to map JSON schema types to Python types [outlines/types/json_schema_utils.py:15-64]().

| JSON Schema Type | Python Type | Logic Site |
| :--- | :--- | :--- |
| `string` | `str` | [outlines/types/json_schema_utils.py:40-41]() |
| `integer` | `int` | [outlines/types/json_schema_utils.py:42-43]() |
| `number` | `float` | [outlines/types/json_schema_utils.py:44-45]() |
| `boolean` | `bool` | [outlines/types/json_schema_utils.py:46-47]() |
| `array` | `List[T]` | [outlines/types/json_schema_utils.py:48-54]() |
| `object` | Dynamic Class | [outlines/types/json_schema_utils.py:55-62]() |

### Core Utility Functions

*   **`json_schema_dict_to_pydantic`**: Uses `pydantic.create_model` to dynamically generate a `BaseModel` from a dictionary [outlines/types/json_schema_utils.py:100-132]().
*   **`json_schema_dict_to_typeddict`**: Generates a `TypedDict` using the standard library or `typing_extensions` [outlines/types/json_schema_utils.py:67-98]().
*   **`json_schema_dict_to_dataclass`**: Dynamically creates a class with `__annotations__` and wraps it with `@dataclass` [outlines/types/json_schema_utils.py:134-175]().

## Specialized Type Modules

Outlines includes several modules providing predefined `Enum` types and `Regex` patterns for common data categories.

### Countries Module
The `outlines.types.countries` module provides Enums for ISO 3166-1 standards [outlines/types/countries.py:1-33]():
*   `Alpha2`: 2-letter country codes (e.g., "US").
*   `Alpha3`: 3-letter country codes (e.g., "USA").
*   `Numeric`: Numeric country codes.
*   `Name`: Full country names.
*   `Flag`: Unicode emoji flags generated via `get_country_flags()` [outlines/types/countries.py:8-15]().

### Airports Module
The `outlines.types.airports` module provides IATA airport codes [outlines/types/airports.py:1-11]().
*   It requires the `airportsdata` package.
*   Defines the `IATA` Enum containing all valid airport codes [outlines/types/airports.py:7-10]().

### Locale Module
Located in `outlines/types/locale/`, this module provides region-specific regex patterns.
*   **US Locale**: Includes `zip_code` (supporting 5-digit and ZIP+4) and `phone_number` patterns [outlines/types/locale/us.py:5-6]().

## Term DSL and Regex Generation

All types eventually compile down to a regular expression via `to_regex`.

### Term Methods
The base `Term` class provides methods for pattern composition [outlines/types/dsl.py:82-208]():
*   `__add__`: Creates a `Sequence` of terms [outlines/types/dsl.py:104-108]().
*   `__or__`: Creates `Alternatives` (logical OR) [outlines/types/dsl.py:116-120]().
*   `optional()`: Wraps term in an `Optional` pattern [outlines/types/dsl.py:188-189]().
*   `exactly(count)`: Repeats the pattern exactly N times [outlines/types/dsl.py:191-192]().

### Built-in Regex Types
The `outlines.types` module exports several predefined `Regex` terms for common data formats [outlines/types/__init__.py:95-140]():
*   `uuid4`: Matches standard UUID v4 format.
*   `ipv4`: Matches valid IPv4 addresses.
*   `email`: An RFC 5322 compliant email pattern.
*   `isbn`: Matches ISBN-10 or ISBN-13 numbers.
*   `sentence` / `paragraph`: Patterns for natural language segments.

Sources: [outlines/types/dsl.py:1-949](), [outlines/types/json_schema_utils.py:1-176](), [outlines/types/__init__.py:1-141](), [outlines/types/countries.py:1-33](), [outlines/types/airports.py:1-11](), [outlines/types/locale/us.py:1-7]()

---

# Page: Application Class

# Application Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/applications.py](outlines/applications.py)
- [outlines/generator.py](outlines/generator.py)
- [outlines/grammars.py](outlines/grammars.py)
- [outlines/models/base.py](outlines/models/base.py)
- [tests/test_applications.py](tests/test_applications.py)
- [tests/test_generator.py](tests/test_generator.py)

</details>



The `Application` class is a high-level abstraction designed to encapsulate a prompt template and a desired output type into a reusable, callable object [outlines/applications.py:1-19](). It simplifies the workflow of generating structured data by managing the relationship between templates, models, and generators, while providing performance optimizations like lazy initialization and generator reuse [outlines/applications.py:98-103]().

## Core Functionality

An `Application` instance acts as a blueprint for a specific task (e.g., "Extract Entities" or "Solve Math Problem"). It decouples the definition of the task logic (the template and schema) from the specific model instance used to execute it [outlines/applications.py:14-26]().

### Key Features
- **Template Encapsulation**: Accepts either an Outlines `Template` object or a standard Python `Callable` [outlines/applications.py:55-59]().
- **Lazy Generator Initialization**: The internal `Generator` is only created upon the first call, ensuring that heavy initialization (like FSM compilation for structured generation) only happens when needed [outlines/applications.py:101-103]().
- **Model Switching**: If the model passed to the application changes between calls, the class automatically invalidates and recreates the internal generator to match the new model's requirements [outlines/applications.py:98-103]().
- **State Persistence**: It caches the `Generator` instance to avoid the overhead of re-compiling logits processors on every call [outlines/applications.py:98-100]().

## Technical Architecture

The `Application` class serves as a bridge between the **Natural Language Space** (templates) and the **Code Entity Space** (models and generators).

### System Data Flow
The following diagram illustrates how the `Application` class coordinates components during a call.

**Application Execution Flow**
```mermaid
graph TD
    User["User Code"] -- "call(model, vars)" --> App["Application Instance"]
    App -- "check model" --> Cache{"model == self.model?"}
    Cache -- "No" --> Factory["Generator Factory"]
    Factory -- "instantiate" --> Gen["Generator (Steerable/BlackBox)"]
    Cache -- "Yes" --> Gen
    App -- "render" --> Temp["Template/Callable"]
    Temp -- "prompt string" --> Gen
    Gen -- "generate(prompt)" --> Model["Model Instance"]
    Model -- "structured output" --> User
```
Sources: [outlines/applications.py:76-107](), [outlines/generator.py:120-122]()

### Component Mapping
This diagram maps the conceptual "Application" components to their implementation classes within the codebase.

**Code Entity Association**
```mermaid
classDiagram
    class Application {
        +template: Union[Template, Callable]
        +output_type: Any
        +generator: Optional[Generator]
        +model: Optional[Model]
        +__call__(model, template_vars)
    }
    class Template {
        +from_string(string)
        +__call__(**kwargs)
    }
    class Generator {
        <<factory>>
        +SteerableGenerator
        +BlackBoxGenerator
    }
    class Model {
        <<abstract>>
        +type_adapter: ModelTypeAdapter
    }

    Application --> Template : "uses for prompting"
    Application --> Generator : "lazily creates"
    Generator --> Model : "wraps"
```
Sources: [outlines/applications.py:14-74](), [outlines/generator.py:1-28](), [outlines/models/base.py:62-79]()

## Implementation Details

### Initialization and State
When initialized, the `Application` stores the template and the desired output type but does not yet know about the model [outlines/applications.py:55-74]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `template` | `Union[Template, Callable]` | The logic used to render the prompt string [outlines/applications.py:69](). |
| `output_type` | `Optional[Any]` | The Python type, Pydantic model, or regex used for structure [outlines/applications.py:70](). |
| `generator` | `Optional[Generator]` | The internal generator instance (cached) [outlines/applications.py:71-73](). |
| `model` | `Optional[Model]` | The last model used, for change detection [outlines/applications.py:74](). |

### The Call Mechanism
The `__call__` method performs three primary steps:
1. **Model Validation**: Ensures a model is provided and checks if it matches the cached model [outlines/applications.py:96-101]().
2. **Generator Sync**: If the model is new, it invokes the `Generator` factory to create a `SteerableGenerator` or `BlackBoxGenerator` based on the model's capabilities [outlines/applications.py:101-103]().
3. **Rendering & Execution**: Renders the prompt using the provided `template_vars` and passes the result to the generator's `__call__` method along with any `inference_kwargs` [outlines/applications.py:105-107]().

Sources: [outlines/applications.py:76-108](), [outlines/generator.py:28-213]()

## Usage Example

The following example demonstrates how the `Application` class encapsulates a Pydantic schema and a Jinja2 template.

```python
from pydantic import BaseModel
from outlines import models, Application
from outlines.templates import Template

class UserInfo(BaseModel):
    name: str
    age: int

# Define the task
template = Template.from_string("Extract user info from: {{ text }}")
app = Application(template, UserInfo)

# Execute with a specific model
model = models.from_transformers(...)
result = app(model, {"text": "John Doe is 30 years old"})
# result is an instance of UserInfo
```
Sources: [outlines/applications.py:30-52](), [tests/test_applications.py:48-55]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/fastapi_vllm_deployment.md](docs/guide/fastapi_vllm_deployment.md)
- [examples/cerebrium/main.py](examples/cerebrium/main.py)
- [examples/dating_profile.py](examples/dating_profile.py)
- [examples/modal_example.py](examples/modal_example.py)

</details>



## Purpose and Scope

This document provides comprehensive guidance for deploying Outlines-based applications in production environments. It covers deployment architectures, server configurations, and cloud platform integrations that enable structured text generation at scale.

**Related Documentation:**
- For vLLM server-specific setup and configuration, see [Serving with vLLM](#7.1)
- For platform-specific deployment guides (Cerebrium, BentoML, Modal), see [Cloud Deployment Examples](#7.2)
- For model integration details, see [Model Integrations](#2)
- For local model backends, see [Local Model Backends](#2.2)

---

## Deployment Architecture Overview

Outlines applications can be deployed in several configurations depending on model type, infrastructure requirements, and performance needs. The deployment strategy differs significantly between local steerable models and API-based black box models.

### Deployment Topology

```mermaid
graph TB
    subgraph "Client Applications"
        WebApp["Web Application"]
        APIClient["API Client"]
        BatchJob["Batch Processing Job"]
    end
    
    subgraph "Deployment Options"
        LocalDeploy["Local Deployment<br/>Transformers/LlamaCpp/MLXLM"]
        ServerDeploy["Server Deployment<br/>vLLM/TGI"]
        CloudDeploy["Cloud Deployment<br/>Cerebrium/BentoML/Modal"]
        APIDeploy["API Integration<br/>OpenAI/Gemini/Anthropic"]
    end
    
    subgraph "Infrastructure"
        GPU["GPU Resources<br/>CUDA/ROCm/Metal"]
        CPU["CPU Resources"]
        CloudGPU["Cloud GPU Instances"]
        ManagedAPI["Managed API Services"]
    end
    
    WebApp --> LocalDeploy
    WebApp --> ServerDeploy
    WebApp --> CloudDeploy
    WebApp --> APIDeploy
    
    APIClient --> ServerDeploy
    APIClient --> APIDeploy
    
    BatchJob --> LocalDeploy
    BatchJob --> CloudDeploy
    
    LocalDeploy --> GPU
    LocalDeploy --> CPU
    ServerDeploy --> GPU
    CloudDeploy --> CloudGPU
    APIDeploy --> ManagedAPI
```

**Sources:** [examples/dating_profile.py:89-93](), [examples/modal_example.py:6-11](), [docs/guide/fastapi_vllm_deployment.md:105-119]()

---

## Deployment Patterns by Model Type

The deployment approach varies significantly based on whether you're using steerable models (with direct logits access) or black box API models.

### Steerable Model Deployment

```mermaid
graph LR
    subgraph "In-Process Deployment"
        App["Application Code"]
        Model["Model<br/>Transformers/LlamaCpp/MLXLM"]
        Backend["Backend<br/>OutlinesCore/XGrammar/LLGuidance"]
        
        App --> Model
        Model --> Backend
    end
    
    subgraph "Server-Based Deployment"
        Client["Client Application"]
        Server["vLLM Server<br/>OpenAI-Compatible API"]
        ServerModel["Model Instance"]
        GuidedDecoding["Guided Decoding Backend"]
        
        Client --> Server
        Server --> ServerModel
        Server --> GuidedDecoding
    end
    
    subgraph "Cloud Platform Deployment"
        CloudClient["Client"]
        CloudAPI["Cloud Platform API<br/>Cerebrium/BentoML/Modal"]
        CloudModel["Containerized Model"]
        CloudBackend["Structured Generation"]
        
        CloudClient --> CloudAPI
        CloudAPI --> CloudModel
        CloudModel --> CloudBackend
    end
```

| Deployment Pattern | Use Case | Pros | Cons |
|-------------------|----------|------|------|
| **In-Process** | Single-tenant applications, batch processing | Simple setup, full control | Resource intensive per instance |
| **Server-Based (vLLM)** | Multi-tenant APIs, high concurrency | Efficient resource sharing, scalable | Requires server setup and maintenance |
| **Cloud Platform** | Rapid prototyping, serverless needs | Easy deployment, auto-scaling | Platform-specific constraints, cold starts |

**Sources:** [examples/dating_profile.py:89-93](), [docs/guide/fastapi_vllm_deployment.md:111-119](), [examples/cerebrium/main.py:6-9]()

---

## vLLM Server Deployment

The `VLLM` model integration provides a production-ready deployment pattern using vLLM's OpenAI-compatible server with server-side structured generation. For a full implementation guide using FastAPI, see [Serving with vLLM](#7.1).

### vLLM Architecture

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant VLLM as "VLLM Model<br/>outlines.models.vllm.VLLM"
    participant Adapter as "VLLMTypeAdapter"
    participant OpenAIClient as "OpenAI Client"
    participant Server as "vLLM Server"
    participant Backend as "Guided Decoding Backend"
    
    Client->>VLLM: model(prompt, output_type)
    VLLM->>Adapter: format_input(prompt)
    Adapter-->>VLLM: formatted_messages
    VLLM->>Adapter: format_output_type(output_type)
    Adapter-->>VLLM: extra_body params
    Note over Adapter: Converts to guided_json,<br/>guided_regex, or guided_grammar
    VLLM->>OpenAIClient: chat.completions.create(messages, extra_body)
    OpenAIClient->>Server: POST /v1/chat/completions
    Server->>Backend: apply_constraints(output_type)
    Backend-->>Server: constrained_output
    Server-->>OpenAIClient: response
    OpenAIClient-->>VLLM: completion
    VLLM-->>Client: result
```

### Key Implementation Details

The `VLLM` class wraps an `OpenAI` client instance configured to communicate with a vLLM server. The type adapter converts Outlines constraint types into vLLM's guided decoding parameters.

**Server Startup Example:**
```bash
vllm serve Qwen/Qwen2.5-VL-7B-Instruct
```

**Client Initialization in FastAPI:**
```python
# From docs/guide/fastapi_vllm_deployment.md:115-119
client = openai.AsyncOpenAI(
    base_url="http://localhost:8000/v1",
    api_key="dummy"
)
async_model = models.from_vllm(client, "Qwen/Qwen2.5-VL-7B-Instruct")
```

**Sources:** [docs/guide/fastapi_vllm_deployment.md:111-119](), [docs/guide/fastapi_vllm_deployment.md:187-191]()

---

## Cloud Platform Deployment

Outlines can be deployed to specialized AI infrastructure providers. For detailed examples, see [Cloud Deployment Examples](#7.2).

### Modal Deployment

Modal provides serverless functions with GPU support. In `examples/modal_example.py`, a custom image is built with necessary dependencies like `transformers` and `outlines` [examples/modal_example.py:6-11](). The model is typically loaded within the containerized function to leverage GPU acceleration [examples/modal_example.py:63-74]().

### Cerebrium Deployment

Cerebrium allows for direct model deployment where the model instance is initialized at the module level to minimize cold-start latency [examples/cerebrium/main.py:6-9]().

```mermaid
graph LR
    subgraph "Cerebrium Runtime"
        MainPy["main.py"]
        ModelInit["outlines.from_transformers()"]
        SchemaDef["JSON Schema"]
        GenFunc["generate()"]
        
        MainPy --> ModelInit
        MainPy --> SchemaDef
        MainPy --> GenFunc
    end
    
    subgraph "Request Flow"
        User["User Request"]
        API["Cerebrium API"]
        
        User --> API
        API --> GenFunc
    end
```

**Sources:** [examples/modal_example.py:1-89](), [examples/cerebrium/main.py:1-50]()

---

## Production Best Practices

### Resource Management

- **Memory Requirements:** Large models (e.g., 7B parameters) typically require significant GPU memory (approx. 13GB for MPT-7B) [examples/dating_profile.py:86-89]().
- **Async Operations:** Use `AsyncOpenAI` and `AsyncVLLM` in web frameworks like FastAPI to prevent blocking the event loop during inference [docs/guide/fastapi_vllm_deployment.md:111-119]().
- **Lifecycle Management:** Use FastAPI's `lifespan` context manager to initialize and clean up model connections [docs/guide/fastapi_vllm_deployment.md:110-123]().

### Deployment Checklist

| Category | Consideration | Implementation |
|----------|--------------|----------------|
| **Performance** | String length constraints | Use `constr` carefully as it may increase generation time [examples/dating_profile.py:28-29](). |
| **Scalability** | Concurrency | Use vLLM for high-throughput serving with paged attention. |
| **Maintainability** | Prompt separation | Store prompts in separate files (e.g., `.txt`) and load via `Template.from_file` [docs/guide/fastapi_vllm_deployment.md:140-144](). |
| **Validation** | Schema adherence | Validate generated JSON against Pydantic models using `model_validate_json` [docs/guide/fastapi_vllm_deployment.md:149](). |

**Sources:** [examples/dating_profile.py:28-29](), [docs/guide/fastapi_vllm_deployment.md:110-149]()

---

## Summary

Outlines provides flexible deployment options across the spectrum from in-process local models to serverless cloud platforms. The choice of deployment pattern depends on:

1. **Model Type:** Steerable models offer more deployment flexibility with direct logits control.
2. **Concurrency Requirements:** Server-based deployments (vLLM) for high-traffic APIs.
3. **Infrastructure Preferences:** Cloud platforms for rapid deployment, self-hosted for control.

For detailed setup instructions, see:
- [Serving with vLLM](#7.1) for vLLM server configuration.
- [Cloud Deployment Examples](#7.2) for platform-specific guides.

**Sources:** [docs/guide/fastapi_vllm_deployment.md:5-15](), [examples/modal_example.py:1-11](), [examples/cerebrium/main.py:1-9]()

---

# Page: Serving with vLLM

# Serving with vLLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/fastapi_vllm_deployment.md](docs/guide/fastapi_vllm_deployment.md)
- [outlines/models/vllm.py](outlines/models/vllm.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)

</details>



This document describes how to deploy and use Outlines with a vLLM server. vLLM is a high-throughput inference server that provides an OpenAI-compatible API with server-side structured generation capabilities. This integration allows you to leverage vLLM's optimized inference while using Outlines' unified interface for structured generation.

**Note**: This page covers the vLLM *server* integration. For information about vLLM offline inference mode, see [vLLM Integration](#2.3.1). For general vLLM server documentation, refer to the [vLLM documentation](https://docs.vllm.ai/).

---

## Overview

The vLLM integration is unique among Outlines' model integrations because it is a **black box model** that performs structured generation on the *server side* rather than in the client. Unlike local models like Transformers or LlamaCpp where Outlines directly manipulates logits, the vLLM integration:

1. Communicates with a separate vLLM server via HTTP/REST API.
2. Translates Outlines constraint types into vLLM server parameters [outlines/models/vllm.py:39-66]().
3. Relies on the vLLM server's built-in structured generation backend.
4. Supports all Outlines output types (JSON Schema, Regex, CFG) provided the server is configured appropriately [outlines/models/vllm.py:53-65]().

The integration provides both synchronous (`VLLM`) and asynchronous (`AsyncVLLM`) client wrappers around the OpenAI Python SDK [outlines/models/vllm.py:68-346]().

**Sources**: [outlines/models/vllm.py:1-14](), [outlines/models/vllm.py:68-75](), [outlines/models/vllm.py:209-216]()

---

## System Architecture

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Client Side - Outlines"
        UserCode["User Code"]
        Factory["from_vllm()"]
        VLLM["VLLM / AsyncVLLM"]
        TypeAdapter["VLLMTypeAdapter"]
        OpenAIClient["openai.OpenAI /<br/>openai.AsyncOpenAI"]
    end
    
    subgraph "Server Side - vLLM Server"
        OpenAIAPI["OpenAI-Compatible API<br/>/v1/chat/completions"]
        StructuredBackend["Structured Generation Backend<br/>(outlines, xgrammar, lm-format-enforcer)"]
        ModelEngine["vLLM Inference Engine"]
    end
    
    UserCode --> Factory
    Factory --> VLLM
    VLLM --> TypeAdapter
    TypeAdapter --> OpenAIClient
    OpenAIClient --> OpenAIAPI
    OpenAIAPI --> StructuredBackend
    StructuredBackend --> ModelEngine
```

The vLLM integration is a thin wrapper around the OpenAI SDK that translates Outlines' input and output type specifications into vLLM-specific API parameters. The actual constraint enforcement happens entirely on the server side.

**Sources**: [outlines/models/vllm.py:17-66](), [outlines/models/vllm.py:68-207](), [outlines/models/vllm.py:348-378]()

### Class Hierarchy

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +generate()
        +generate_batch()
        +generate_stream()
    }
    
    class AsyncModel {
        <<abstract>>
        +generate()
        +generate_batch()
        +generate_stream()
    }
    
    class VLLM {
        -OpenAI client
        -str model_name
        -VLLMTypeAdapter type_adapter
        +generate()
        +generate_batch()
        +generate_stream()
        -_build_client_args()
    }
    
    class AsyncVLLM {
        -AsyncOpenAI client
        -str model_name
        -VLLMTypeAdapter type_adapter
        +generate()
        +generate_batch()
        +generate_stream()
        -_build_client_args()
    }
    
    class VLLMTypeAdapter {
        +format_input()
        +format_output_type()
    }
    
    Model <|-- VLLM
    AsyncModel <|-- AsyncVLLM
    VLLM --> VLLMTypeAdapter
    AsyncVLLM --> VLLMTypeAdapter
```

**Sources**: [outlines/models/vllm.py:68-207](), [outlines/models/vllm.py:209-346](), [outlines/models/vllm.py:17-66]()

---

## Type Adapter Pattern

The `VLLMTypeAdapter` class implements the type adapter pattern used throughout Outlines to translate high-level user inputs and constraint specifications into model-specific API parameters.

### Input Formatting

The `format_input` method delegates to `OpenAITypeAdapter` since vLLM uses the OpenAI-compatible message format [outlines/models/vllm.py:37]():

```mermaid
graph LR
    StrInput["str input"]
    ChatInput["Chat input"]
    ListInput["list input<br/>(multimodal)"]
    
    FormatInput["VLLMTypeAdapter.format_input()"]
    OpenAIAdapter["OpenAITypeAdapter.format_input()"]
    
    Messages["OpenAI messages format<br/>[{role, content}, ...]"]
    
    StrInput --> FormatInput
    ChatInput --> FormatInput
    ListInput --> FormatInput
    
    FormatInput --> OpenAIAdapter
    OpenAIAdapter --> Messages
```

The adapter converts:
- **String prompts** → Single user message.
- **Chat objects** → List of role-based messages.
- **Multimodal lists** → OpenAI vision format with text and `image_url` content [tests/models/test_vllm.py:120-131]().

**Sources**: [outlines/models/vllm.py:17-37](), [tests/models/test_vllm.py:120-131]()

### Output Type Formatting

The `format_output_type` method converts Outlines constraint types into vLLM server parameters [outlines/models/vllm.py:39-66]():

```mermaid
graph TB
    InputTypes["Output Type Specification"]
    
    PythonTypes["Python Type<br/>(int, float, Pydantic, etc.)"]
    CFGType["CFG Term"]
    JsonSchemaType["JsonSchema Term"]
    RegexType["Regex Term / Other"]
    
    ToTerms["python_types_to_terms()"]
    FormatOutput["VLLMTypeAdapter.format_output_type()"]
    
    GuidedGrammar["extra_body:<br/>{guided_grammar: str}"]
    GuidedJson["extra_body:<br/>{guided_json: dict,<br/>whitespace_pattern?: str}"]
    GuidedRegex["extra_body:<br/>{guided_regex: str}"]
    
    InputTypes --> ToTerms
    ToTerms --> CFGType
    ToTerms --> JsonSchemaType
    ToTerms --> RegexType
    
    PythonTypes --> ToTerms
    
    CFGType --> FormatOutput
    JsonSchemaType --> FormatOutput
    RegexType --> FormatOutput
    
    FormatOutput --> GuidedGrammar
    FormatOutput --> GuidedJson
    FormatOutput --> GuidedRegex
```

The translation logic in [outlines/models/vllm.py:39-65]():

| Constraint Type | vLLM Parameter | Implementation Detail |
|----------------|----------------|---------|
| `CFG` | `guided_grammar` | `term.definition` [outlines/models/vllm.py:58]() |
| `JsonSchema` | `guided_json` | `json.loads(term.schema)` [outlines/models/vllm.py:60]() |
| `JsonSchema` (with whitespace) | `guided_json` + `whitespace_pattern` | Includes `term.whitespace_pattern` [outlines/models/vllm.py:63]() |
| Regex or other | `guided_regex` | `to_regex(term)` [outlines/models/vllm.py:65]() |

**Sources**: [outlines/models/vllm.py:39-66](), [tests/models/test_vllm.py:101-117]()

---

## Model Classes

### Factory Function: `from_vllm`

The `from_vllm` function creates either a `VLLM` or `AsyncVLLM` instance based on the client type [outlines/models/vllm.py:348-378]():

```mermaid
graph LR
    OpenAIClient["openai.OpenAI"]
    AsyncOpenAIClient["openai.AsyncOpenAI"]
    
    FromVLLM["from_vllm(client, model_name?)"]
    
    VLLMInstance["VLLM instance"]
    AsyncVLLMInstance["AsyncVLLM instance"]
    
    OpenAIClient --> FromVLLM
    AsyncOpenAIClient --> FromVLLM
    
    FromVLLM --> VLLMInstance
    FromVLLM --> AsyncVLLMInstance
```

The function performs a type check and instantiates the appropriate model class:
- `OpenAI` client → `VLLM` (synchronous) [outlines/models/vllm.py:365]().
- `AsyncOpenAI` client → `AsyncVLLM` (asynchronous) [outlines/models/vllm.py:372]().

**Sources**: [outlines/models/vllm.py:348-378](), [tests/models/test_vllm.py:192-224]()

### VLLM Class (Synchronous)

The `VLLM` class provides synchronous text generation [outlines/models/vllm.py:68-207]():

```mermaid
graph TB
    Generate["generate(model_input, output_type, **kwargs)"]
    Stream["generate_stream(model_input, output_type, **kwargs)"]
    Batch["generate_batch() - NotImplementedError"]
    
    BuildArgs["_build_client_args()"]
    TypeAdapter["type_adapter.format_input()"]
    OutputFormat["type_adapter.format_output_type()"]
    
    ClientCreate["client.chat.completions.create()"]
    ClientStream["client.chat.completions.create(stream=True)"]
    
    Generate --> BuildArgs
    Stream --> BuildArgs
    
    BuildArgs --> TypeAdapter
    BuildArgs --> OutputFormat
    
    BuildArgs --> ClientCreate
    BuildArgs --> ClientStream
```

**Key Methods**:
- `generate()` - [outlines/models/vllm.py:93-137](): Calls the vLLM server and returns the generated text.
- `generate_stream()` - [outlines/models/vllm.py:147-182](): Returns an iterator for streaming responses.
- `generate_batch()` - [outlines/models/vllm.py:139-145](): Not supported, raises `NotImplementedError`.
- `_build_client_args()` - [outlines/models/vllm.py:184-206](): Constructs OpenAI API call parameters.

**Sources**: [outlines/models/vllm.py:68-207](), [tests/models/test_vllm.py:226-244]()

### AsyncVLLM Class (Asynchronous)

The `AsyncVLLM` class mirrors `VLLM` but with async/await support [outlines/models/vllm.py:209-346]():

All methods have the same signatures as `VLLM` but are declared as `async` and use `await` for API calls. The streaming method returns an `AsyncIterator[str]` instead of `Iterator[str]` [outlines/models/vllm.py:286-321]().

**Sources**: [outlines/models/vllm.py:209-346](), [tests/models/test_vllm.py:294-314]()

---

## Structured Generation Flow

### Request Construction

The following sequence diagram shows how a structured generation request is built:

```mermaid
sequenceDiagram
    participant User
    participant Model as VLLM/AsyncVLLM
    participant BuildArgs as _build_client_args
    participant TypeAdapter as VLLMTypeAdapter
    participant OpenAI as OpenAI Client
    participant Server as vLLM Server
    
    User->>Model: generate(input, output_type, **kwargs)
    Model->>BuildArgs: _build_client_args(input, output_type, kwargs)
    BuildArgs->>TypeAdapter: format_input(input)
    TypeAdapter-->>BuildArgs: messages
    BuildArgs->>TypeAdapter: format_output_type(output_type)
    TypeAdapter-->>BuildArgs: extra_body dict
    BuildArgs->>BuildArgs: merge extra_body with kwargs
    BuildArgs-->>Model: client_args
    Model->>OpenAI: chat.completions.create(**client_args)
    OpenAI->>Server: POST /v1/chat/completions
    Server-->>OpenAI: response
    OpenAI-->>Model: completion
    Model-->>User: result
```

**Sources**: [outlines/models/vllm.py:184-206](), [outlines/models/vllm.py:93-137]()

### Parameter Mapping

The `_build_client_args` method [outlines/models/vllm.py:184-206]() constructs the final API call parameters:

| Parameter | Source | Description |
|-----------|--------|-------------|
| `messages` | `format_input(model_input)` | OpenAI-format message list [outlines/models/vllm.py:191]() |
| `model` | `model_name` or `kwargs["model"]` | Model identifier on server [outlines/models/vllm.py:197]() |
| `extra_body` | `format_output_type(output_type)` + user `extra_body` | vLLM-specific parameters [outlines/models/vllm.py:194]() |
| Other kwargs | User-provided | `max_tokens`, `temperature`, etc. [outlines/models/vllm.py:201]() |

The `extra_body` parameter contains the structured generation directives [outlines/models/vllm.py:194]().

**Sources**: [outlines/models/vllm.py:184-206](), [tests/models/test_vllm.py:85-117]()

---

## Deployment with FastAPI

The vLLM integration is ideal for serving structured generation via an API. Using `AsyncVLLM` allows for non-blocking I/O when communicating with the vLLM server.

### Example Integration

```python
# main.py
import openai
from outlines import models, Template
from fastapi import FastAPI
from pydantic import BaseModel

class TicketAnalysis(BaseModel):
    category: str
    priority: str

async_model = None

@app.on_event("startup")
async def startup():
    global async_model
    client = openai.AsyncOpenAI(base_url="http://localhost:8000/v1", api_key="dummy")
    async_model = models.from_vllm(client, "Qwen/Qwen2.5-VL-7B-Instruct")

@app.post("/analyze-ticket")
async def analyze_ticket(message: str):
    # Generate structured response via AsyncVLLM
    result = await async_model(message, TicketAnalysis)
    return TicketAnalysis.model_validate_json(result)
```

**Sources**: [docs/guide/fastapi_vllm_deployment.md:111-151]()

---

## Error Handling

### Model Refusals

The `generate` and `generate_stream` methods check the response for model refusals. If the vLLM server refuses to answer (e.g., due to safety filters), a `ValueError` is raised [outlines/models/vllm.py:128-132]().

```python
# Implementation in outlines/models/vllm.py:128-132
if message.refusal is not None:
    raise ValueError(
        f"The vLLM server refused to answer the request: "
        f"{message.refusal}"
    )
```

**Sources**: [outlines/models/vllm.py:128-132](), [outlines/models/vllm.py:266-271]()

---

## Limitations

1. **Batch Generation Not Supported**: The `generate_batch()` method raises `NotImplementedError` as the OpenAI client interface does not support true batch processing [outlines/models/vllm.py:145]().
2. **Server Dependency**: Requires a running vLLM server with an OpenAI-compatible endpoint [docs/guide/fastapi_vllm_deployment.md:116]().
3. **No Direct Logits Access**: As a black-box integration, Outlines cannot manipulate the logits directly; it relies on the server's guided decoding implementation [outlines/models/vllm.py:69-75]().

**Sources**: [outlines/models/vllm.py:139-145](), [outlines/models/vllm.py:278-284](), [outlines/models/vllm.py:69-75]()

---

# Page: Cloud Deployment Examples

# Cloud Deployment Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/chain_of_thought.md](docs/examples/chain_of_thought.md)
- [docs/examples/deploy-using-bentoml.md](docs/examples/deploy-using-bentoml.md)
- [docs/examples/deploy-using-cerebrium.md](docs/examples/deploy-using-cerebrium.md)
- [docs/examples/deploy-using-modal.md](docs/examples/deploy-using-modal.md)
- [examples/beam-cloud/README.md](examples/beam-cloud/README.md)
- [examples/beam-cloud/app.py](examples/beam-cloud/app.py)
- [examples/bentoml/service.py](examples/bentoml/service.py)
- [examples/cerebrium/main.py](examples/cerebrium/main.py)
- [examples/dating_profile.py](examples/dating_profile.py)
- [examples/llamacpp_processor.py](examples/llamacpp_processor.py)
- [examples/modal_example.py](examples/modal_example.py)

</details>



## Purpose and Scope

This document covers deployment patterns for `outlines`-based applications on cloud platforms. It demonstrates how to deploy structured generation services using serverless and containerized cloud infrastructure, with detailed implementations for **Modal**, **BentoML**, **Cerebrium**, and **Beam**.

For local deployment with vLLM server, see [Serving with vLLM](#7.1). For model integration details, see [Model Integrations](#2).

---

## Overview

Cloud deployment of `outlines` applications involves packaging model inference code with structured generation constraints into serverless functions or containerized services. The fundamental pattern for cloud deployment with `outlines` is:

```mermaid
graph LR
    Client["Client Application"]
    Gateway["API Gateway / Endpoint"]
    Function["Cloud Function / Service"]
    Model["Model + Outlines Generator"]
    Storage["Model Weights Storage<br/>(HF Hub, S3, etc)"]
    
    Client --> Gateway
    Gateway --> Function
    Function --> Model
    Storage -.-> Model
    Model --> Function
    Function --> Gateway
    Gateway --> Client
```

**Cloud Deployment Architecture Pattern**

Sources: [examples/modal_example.py:1-89](), [examples/bentoml/service.py:1-83](), [examples/cerebrium/main.py:1-50]()

---

## Modal Deployment

Modal is a serverless platform that allows you to run code on cloud GPUs with minimal configuration. It is particularly effective for `outlines` because it allows pre-building container images with model weights and caching them.

### Architecture

```mermaid
graph TB
    subgraph "Modal App [outlines-app]"
        Entry["@app.local_entrypoint<br/>main()"]
        GenFn["@app.function<br/>generate()"]
        Img["modal.Image<br/>outlines_image"]
    end
    
    subgraph "Execution Environment"
        GPU["NVIDIA A100 GPU"]
        Model["AutoModelForCausalLM<br/>Mistral-7B-Instruct-v0.2"]
        Proc["JSONLogitsProcessor"]
    end
    
    Entry -->|".remote()"| GenFn
    GenFn --> Img
    GenFn --> GPU
    GPU --> Model
    Model --> Proc
```

**Modal Deployment Entity Mapping**

Sources: [examples/modal_example.py:3-11](), [examples/modal_example.py:63-74](), [examples/modal_example.py:84-89]()

### Implementation Details

The Modal implementation uses a two-step process: building the environment and defining the inference function.

1.  **Image Definition**: The image is built with necessary dependencies and the model is downloaded during the build phase using `run_function` to avoid downloading weights on every cold start [examples/modal_example.py:6-22]().
2.  **Schema Definition**: A JSON schema string is defined to guide the generation of character attributes [examples/modal_example.py:25-60]().
3.  **Inference Function**: The `generate` function loads the model onto the GPU (e.g., `A100-40GB`) and uses `outlines.from_transformers` and `outlines.json_schema` to produce structured output [examples/modal_example.py:63-81]().

Sources: [examples/modal_example.py:1-89]()

---

## BentoML Deployment

BentoML provides a framework for packaging ML models as scalable services. It uses a `service.py` to define the API and a separate script to import models into a local store.

### Architecture

```mermaid
graph TB
    subgraph "BentoML Service [Outlines]"
        Init["__init__()<br/>Load Model"]
        API["@bentoml.api<br/>generate()"]
        Store["BentoML Model Store"]
    end
    
    subgraph "Outlines Logic"
        ModelInst["outlines.from_transformers"]
        GenInst["outlines.Generator"]
        Schema["DEFAULT_SCHEMA"]
    end
    
    API --> GenInst
    GenInst --> ModelInst
    Init --> Store
    ModelInst --> Init
```

**BentoML Service Entity Mapping**

Sources: [examples/bentoml/service.py:53-69](), [examples/bentoml/service.py:71-82]()

### Implementation Details

-   **Model Store**: Models are first imported into the BentoML model store using `bentoml.models.create` [examples/bentoml/import_model.py:37-39]().
-   **Service Class**: The `Outlines` class is decorated with `@bentoml.service`. It initializes the `outlines` model in the `__init__` method to ensure it stays in memory across requests [examples/bentoml/service.py:53-69]().
-   **API Endpoint**: The `generate` method is an `async` function that creates a new `outlines.Generator` for each request (allowing for dynamic schemas) and returns the structured result [examples/bentoml/service.py:72-82]().

Sources: [examples/bentoml/service.py:1-83](), [docs/examples/deploy-using-bentoml.md:1-165]()

---

## Cerebrium Deployment

Cerebrium is a serverless GPU platform that treats standard Python functions as API endpoints.

### Implementation

The Cerebrium implementation is concise, initializing the model at the module level for persistence across warm starts.

[examples/cerebrium/main.py:6-9]()

The `generate` function uses the global `model` instance to perform schema-constrained generation:

[examples/cerebrium/main.py:40-49]()

Sources: [examples/cerebrium/main.py:1-50](), [docs/examples/deploy-using-cerebrium.md:1-127]()

---

## Beam Cloud Deployment

Beam allows for serverless deployment with a focus on lifecycle management through `on_start` hooks.

### Implementation

The Beam example uses the `on_start` parameter in the `@endpoint` decorator to load the model into memory once when the container starts.

[examples/beam-cloud/app.py:22-31]()

The cached model is then retrieved from the `context` during inference:

[examples/beam-cloud/app.py:41-46]()

Sources: [examples/beam-cloud/app.py:1-47]()

---

## Platform Comparison Summary

| Platform | Model Loading Mechanism | Scaling Trigger | Best Use Case |
| :--- | :--- | :--- | :--- |
| **Modal** | `image.run_function()` | Function call (`.remote()`) | Fast iteration, complex image builds |
| **BentoML** | `bentoml.models.get()` | HTTP Request | Production-grade, multi-model pipelines |
| **Cerebrium** | Module-level global init | HTTP Request | Simple serverless API deployments |
| **Beam** | `on_start` lifecycle hook | HTTP Request | Serverless with specific GPU/CPU requirements |

Sources: [examples/modal_example.py:22](), [examples/bentoml/service.py:54](), [examples/cerebrium/main.py:6](), [examples/beam-cloud/app.py:27]()

---

## Performance Optimization

### Cold Start Mitigation
To minimize cold start latency:
1.  **Pre-download weights**: Use Modal's `run_function` [examples/modal_example.py:22]() or Beam's `on_start` [examples/beam-cloud/app.py:27]() to ensure weights are present in the container image.
2.  **Global Initialization**: Initialize the `outlines` model outside the request function [examples/cerebrium/main.py:6-9]().
3.  **Low CPU Memory Usage**: Use `low_cpu_mem_usage=True` when loading via Transformers to speed up the loading process [examples/bentoml/service.py:67]().

### Memory Management
For 7B parameter models, platforms like Modal recommend **A100 (40GB or 80GB)** [examples/modal_example.py:63](), while Beam suggests **A10G (16Gi memory)** for smaller models like Phi-3 [examples/beam-cloud/app.py:24-26]().

Sources: [examples/modal_example.py:1-89](), [examples/beam-cloud/app.py:1-47](), [examples/bentoml/service.py:1-83]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [.github/scripts/build_sdist_and_wheel.sh](.github/scripts/build_sdist_and_wheel.sh)
- [.github/workflows/release_pypi.yaml](.github/workflows/release_pypi.yaml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/tests_api_models.yml](.github/workflows/tests_api_models.yml)
- [docs/community/contribute.md](docs/community/contribute.md)
- [docs/community/feedback.md](docs/community/feedback.md)
- [docs/community/index.md](docs/community/index.md)

</details>



This document provides an overview of the development workflow for contributing to Outlines, including environment setup, code organization, testing procedures, and documentation practices. It serves as the entry point for developers who want to contribute to the project.

For detailed information on specific topics:
- Testing infrastructure and running tests locally: See [Testing Framework](#8.1)
- Documentation building and contribution guidelines: See [Documentation System](#8.2)
- Versioning and release procedures: See [Versioning and Releases](#8.3)

## Development Environment Setup

Outlines uses `uv` as its dependency manager and build tool. The project requires Python 3.10 or higher.

### Prerequisites

**Required Tools:**
- Python 3.10+
- `uv` package manager [docs/community/contribute.md:28-34]()
- Git
- Ollama (for local model testing) [.github/workflows/tests.yml:42-46]()

**Installation Steps:**

```bash
# Clone the repository
git clone git@github.com:dottxt-ai/outlines.git
cd outlines

# Install uv and sync dependencies
pip install uv
uv sync --no-group test-gpu --extra test

# Install pre-commit hooks
pre-commit install
```

The project uses optional dependency groups defined in `pyproject.toml`:
- `test`: Testing dependencies (pytest, coverage) [.github/workflows/tests.yml:51]()
- `test-gpu`: GPU-specific testing dependencies (excluded from standard CI) [docs/community/contribute.md:55-59]()
- Model-specific extras: `vllm`, `openai`, `anthropic`, etc. [docs/community/contribute.md:63-67]()

**Sources:** [docs/community/contribute.md:17-67](), [.github/workflows/tests.yml:47-51]()

## Project Structure

```mermaid
graph TB
    subgraph "Core Modules"
        outlines["outlines/"]
        models["outlines/models/"]
        types["outlines/types/"]
        generate["outlines/generate/"]
    end
    
    subgraph "Model Integrations"
        transformers["models/transformers.py"]
        openai["models/openai.py"]
        mistral["models/mistral.py"]
        anthropic["models/anthropic.py"]
        gemini["models/gemini.py"]
        llamacpp["models/llamacpp.py"]
    end
    
    subgraph "Testing Infrastructure"
        tests["tests/"]
        test_models["tests/models/"]
        workflows[".github/workflows/"]
    end
    
    subgraph "Documentation"
        docs["docs/"]
        mkdocs["mkdocs.yml"]
    end
    
    models --> transformers
    models --> openai
    models --> mistral
    models --> anthropic
    models --> gemini
    models --> llamacpp
    
    tests --> test_models
    
    workflows --> tests_yml[".github/workflows/tests.yml"]
    workflows --> api_tests_yml[".github/workflows/tests_api_models.yml"]
```

**Key Directories:**

| Directory | Purpose |
|-----------|---------|
| `outlines/models/` | Model integrations (OpenAI, Mistral, Transformers, etc.) |
| `outlines/generate/` | Generator implementations and logic |
| `tests/` | Test suite mirroring source structure |
| `docs/` | MkDocs documentation source files |
| `.github/workflows/` | CI/CD pipeline definitions |

**Sources:** [.github/workflows/tests.yml:72](), [docs/community/contribute.md:146-151]()

## Contribution Workflow

### CI/CD Pipeline

```mermaid
graph LR
    subgraph "Pull Request Triggers"
        PR["Pull Request to main"]
        Push["Push to main"]
    end
    
    subgraph "Style Check Job"
        PreCommit["pre-commit/action@v3.0.0"]
    end
    
    subgraph "Tests Job"
        Setup["Setup Python"]
        InstallOllama["Install Ollama & tinyllama"]
        RunTests["pytest -m 'not api_call'"]
    end
    
    subgraph "Coverage Job"
        CombineCoverage["coverage combine"]
        EnforceThreshold["Fail if <100%"]
    end
    
    PR --> PreCommit
    Push --> PreCommit
    PR --> Setup
    Push --> Setup
    
    Setup --> InstallOllama
    InstallOllama --> RunTests
    RunTests --> CombineCoverage
    CombineCoverage --> EnforceThreshold
```

The CI/CD pipeline defined in [.github/workflows/tests.yml]() runs on every pull request and push to `main`.

**1. Style Check (`style` job)**
- Runs `pre-commit` hooks to enforce code style [.github/workflows/tests.yml:10-18]()
- Includes linting and formatting checks.

**2. Tests (`tests` job)**
- Installs Ollama and pulls `tinyllama` model for local integration testing [.github/workflows/tests.yml:42-46]()
- Excludes API call tests (`-m 'not api_call'`) [.github/workflows/tests.yml:72]()
- Runs with coverage tracking in parallel mode [.github/workflows/tests.yml:72]()

**3. Coverage (`coverage` job)**
- Combines coverage data from different Python versions [.github/workflows/tests.yml:107]()
- **Enforces 100% coverage threshold**; the build fails if coverage is lower [.github/workflows/tests.yml:110]()

**Sources:** [.github/workflows/tests.yml:1-110]()

### API Model Testing

API model tests are separated into a distinct workflow ([.github/workflows/tests_api_models.yml]()) because they require secrets and incur costs.

- **Trigger:** Manual workflow dispatch [.github/workflows/tests_api_models.yml:4]()
- **Credentials:** Uses secrets for OpenAI, Anthropic, Gemini, and Dottxt [.github/workflows/tests_api_models.yml:11-14]()
- **Execution:** Runs tests marked with `api_call` [.github/workflows/tests_api_models.yml:73]()

**Sources:** [.github/workflows/tests_api_models.yml:1-76]()

## Code Quality Standards

### Pull Request Guidelines

Before submitting a PR, ensure:
- The PR title is descriptive enough to understand the change [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:5]()
- You have linked all relevant issues and discussions [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:8]()
- Branch is rebased on the latest `main` commit [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:9]()
- Docstrings follow the **NumPy style guide** [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:13]()
- `pre-commit` has been run locally [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:14]()

### Benchmarking

Outlines uses `asv` (Airspeed Velocity) for performance tracking.
- Run locally: `asv run --config benchmarks/asv.conf.json` [docs/community/contribute.md:112]()
- Benchmarks fail if performance degrades by more than 10% [docs/community/contribute.md:143]()

**Sources:** [docs/community/contribute.md:105-144](), [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-16]()

## Documentation System Overview

The documentation system uses **MkDocs** with the **Material** theme.

- **Dependencies:** Install via `pip install -r requirements-doc.txt` [docs/community/contribute.md:151]()
- **Local Preview:** Run `mkdocs serve` to view changes in real-time [docs/community/contribute.md:157]()
- **Versioning:** Managed via `mike` [docs/community/contribute.md:8.2]()

For detailed documentation contribution guidelines, see [Documentation System](#8.2).

**Sources:** [docs/community/contribute.md:146-162]()

## Release Process Overview

Releases are triggered by GitHub release creation.
- **Workflow:** [.github/workflows/release_pypi.yaml]()
- **Process:** Builds SDist and Wheel, verifies the version matches the release tag, and publishes to PyPI [.github/workflows/release_pypi.yaml:18-27]()
- **Script:** Uses `./.github/scripts/build_sdist_and_wheel.sh` for the build process [.github/workflows/release_pypi.yaml:19]()

For complete release procedures, see [Versioning and Releases](#8.3).

**Sources:** [.github/workflows/release_pypi.yaml:1-28](), [.github/scripts/build_sdist_and_wheel.sh:1-23]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build_sdist_and_wheel.sh](.github/scripts/build_sdist_and_wheel.sh)
- [.github/workflows/release_pypi.yaml](.github/workflows/release_pypi.yaml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/tests_api_models.yml](.github/workflows/tests_api_models.yml)
- [tests/conftest.py](tests/conftest.py)

</details>



This document describes the testing framework used in Outlines, including CI/CD workflows, test execution, coverage requirements, and testing best practices. The testing system validates structured generation functionality across model backends and ensures code quality through automated checks.

For information about the development workflow and contributing guidelines, see page 8. For details about the documentation system, see page 8.2.

## Test Architecture Overview

The testing framework is built around `pytest` with GitHub Actions for continuous integration. Tests are organized into two main categories: regular tests (including local model tests) and API model tests that require authentication.

```mermaid
graph TB
    subgraph "CI/CD Workflows"
        GHA["GitHub Actions"]
        TestsYml["tests.yml"]
        APITestsYml["tests_api_models.yml"]
    end
    
    subgraph "Test Execution"
        PreCommit["pre-commit hooks"]
        StyleCheck["Code style check"]
        UnitTests["Unit tests"]
        CoverageCheck["Coverage check"]
    end
    
    subgraph "Test Categories"
        RegularTests["Regular Tests<br/>-m 'not api_call'"]
        APITests["API Tests<br/>-m 'api_call'"]
    end
    
    subgraph "Tools"
        UV["uv package manager"]
        Pytest["pytest"]
        Coverage["coverage.py"]
    end
    
    GHA --> TestsYml
    GHA --> APITestsYml
    
    TestsYml --> PreCommit
    TestsYml --> UnitTests
    TestsYml --> CoverageCheck
    
    APITestsYml --> APITests
    
    UnitTests --> RegularTests
    CoverageCheck --> Coverage
    
    UV --> Pytest
    Pytest --> UnitTests
```

**Test Architecture: CI/CD Workflows and Test Execution**

Sources: [.github/workflows/tests.yml:1-110](), [.github/workflows/tests_api_models.yml:1-76]()

## CI/CD Workflows

### Main Test Workflow

The primary test workflow runs on pull requests and pushes to `main` and `v1.0` branches. It consists of jobs for style checking, test execution, and coverage validation.

```mermaid
graph LR
    subgraph "tests.yml Workflow"
        Style["style job"]
        Tests["tests job"]
        Coverage["coverage job"]
    end
    
    subgraph "Style Job Steps"
        S1["actions/checkout@v3"]
        S2["actions/setup-python@v4"]
        S3["pre-commit/action@v3.0.0"]
    end
    
    subgraph "Tests Job Steps"
        T1["Setup Python Matrix"]
        T2["Install Ollama"]
        T3["Pull tinyllama"]
        T4["uv sync --extra test"]
        T5["pytest -m 'not api_call'"]
    end
    
    subgraph "Coverage Job Steps"
        C1["Download coverage data"]
        C2["Combine coverage"]
        C3["Fail if < 100%"]
    end
    
    Style --> S1
    S1 --> S2
    S2 --> S3
    
    Tests --> T1
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    
    Coverage --> C1
    C1 --> C2
    C2 --> C3
```

**Main Test Workflow: Three-Stage Validation Process**

Sources: [.github/workflows/tests.yml:10-110]()

### API Models Test Workflow

API model tests run separately via manual workflow dispatch (`workflow_dispatch`) and require API keys for external services. These tests are marked with `api_call` and excluded from the main test runs to avoid dependency on secrets during standard PRs.

| Service | Environment Variable | Test Coverage |
|---------|---------------------|---------------|
| OpenAI | `OPENAI_API_KEY` | Text, vision, structured output |
| Anthropic | `ANTHROPIC_API_KEY` | Text, streaming |
| Google Gemini | `GEMINI_API_KEY` | Text, vision, JSON schema |
| Dottxt | `DOTTXT_API_KEY` | Structured JSON generation |

Sources: [.github/workflows/tests_api_models.yml:10-14](), [.github/workflows/tests_api_models.yml:73]()

## Test Execution

### Running Tests Locally

The project uses `uv` for dependency management. To run tests locally:

```bash
# Install dependencies with uv
pip install uv
uv sync --no-group test-gpu --extra test

# Run all non-API tests
uv run pytest -x -m 'not api_call'

# Run with coverage tracking
uv run python -m coverage run --branch --source=outlines --parallel-mode -m pytest -x -m 'not api_call'

# Run API tests (requires environment variables)
uv run pytest -m 'api_call'
```

Sources: [.github/workflows/tests.yml:48-72](), [.github/workflows/tests_api_models.yml:48-73]()

### Test Markers

Tests use `pytest` markers to categorize different test types. The `api_call` marker is specifically used to isolate tests that make network requests to external LLM providers.

Sources: [.github/workflows/tests.yml:72](), [.github/workflows/tests_api_models.yml:73]()

## Coverage Requirements

### 100% Coverage Enforcement

Outlines enforces a strict **100% test coverage** policy. The CI pipeline will fail if coverage drops below this threshold.

```mermaid
graph TB
    subgraph "Coverage Pipeline"
        Combine["coverage combine"]
        Report["coverage report --fail-under=100"]
        HTML["coverage html"]
        Artifact["Upload html-report"]
    end
    
    Combine --> Report
    Report -->|Failure| HTML
    HTML --> Artifact
```

**Coverage Validation: 100% Requirement**

Sources: [.github/workflows/tests.yml:105-118]()

## Test Environment Setup

### Dependency Management

The test environment is provisioned using `uv`. It excludes the `test-gpu` group by default in standard CI to run on CPU-only runners but includes the `test` extra for necessary testing utilities like `pytest` and `coverage`.

Sources: [.github/workflows/tests.yml:51](), [.github/workflows/tests_api_models.yml:51]()

### Ollama for Local Integration

For local model integration testing, the CI installs `Ollama` and pulls the `tinyllama` model to provide a lightweight local LLM backend.

Sources: [.github/workflows/tests.yml:42-46](), [.github/workflows/tests_api_models.yml:41-45]()

## Test Organization

### Platform-Specific Handling

The `tests/conftest.py` file contains logic to skip specific tests based on the operating system. For example, `vLLM` tests are restricted to Linux environments.

```python
def pytest_collection_modifyitems(config, items):
    if sys.platform != "linux":
        skip_vllm = pytest.mark.skip(reason="vLLM models can only be run on Linux.")
        for item in items:
            if "test_integration_vllm" in item.nodeid:
                item.add_marker(skip_vllm)
```

Sources: [tests/conftest.py:6-17]()

### Distribution Testing

The `build-wheel` job ensures that the package can be correctly built into a Source Distribution (SDist) and a Wheel. It validates that the resulting artifacts are installable and that `import outlines` works in a clean virtual environment.

Sources: [.github/workflows/tests.yml:120-127](), [.github/scripts/build_sdist_and_wheel.sh:1-23]()

## Release Validation

During the PyPi release process, the CI verifies that the package version in the metadata matches the GitHub release tag before publishing.

Sources: [.github/workflows/release_pypi.yaml:20-22]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [.github/workflows/build_documentation.yml](.github/workflows/build_documentation.yml)
- [.github/workflows/publish_documentation.yml](.github/workflows/publish_documentation.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/community/contribute.md](docs/community/contribute.md)
- [docs/community/feedback.md](docs/community/feedback.md)
- [docs/community/index.md](docs/community/index.md)
- [environment.yml](environment.yml)
- [requirements-doc.txt](requirements-doc.txt)

</details>



## Purpose and Scope

This document describes the MkDocs-based documentation system used in the Outlines project. It covers the configuration, build process, versioning strategy, styling customization, and contribution guidelines for the documentation. For information about testing infrastructure, see [8.1 Testing Framework](). For information about the release process, see [8.3 Versioning and Releases]().

---

## MkDocs Configuration

The documentation system is built using [MkDocs](https://www.mkdocs.org/) with the Material theme. All configuration is centralized in the `mkdocs.yml` file at the repository root.

### Environment Setup

To work on the documentation, specific dependencies must be installed beyond the core library. These are defined in `requirements-doc.txt`.

| Tool | Purpose |
| :--- | :--- |
| `mkdocs` | Static site generator |
| `mkdocs-material` | Base theme with responsive design |
| `mike` | Versioning and alias management |
| `mkdocstrings[python]` | Automatic API documentation from docstrings |
| `mkdocs-mermaid2-plugin` | Support for Mermaid diagrams |

**Sources:** [requirements-doc.txt:1-12](), [docs/community/contribute.md:148-152]()

---

## Documentation Building Process

### Local Development

Developers can preview changes locally using the MkDocs development server. This provides live reloading as files are saved.

1. **Install dependencies:**
   ```bash
   pip install -r requirements-doc.txt
   ```
2. **Serve locally:**
   ```bash
   mkdocs serve
   ```
   The site is served at `http://127.0.0.1:8000/` by default.

**Sources:** [docs/community/contribute.md:148-158]()

### CI/CD Pipeline

The documentation has two primary GitHub Actions workflows for validation and deployment.

#### 1. Build and Preview Workflow
The `build_documentation.yml` workflow runs on pull requests to ensure the documentation builds correctly and provides a live preview for reviewers.

```mermaid
graph TD
    Trigger["PR Event (opened/sync)"] --> Checkout["actions/checkout@v4"]
    Checkout --> SetupPy["actions/setup-python@v4 (3.10)"]
    SetupPy --> Install["pip install -r requirements-doc.txt"]
    Install --> Build["mkdocs build"]
    Build --> Preview["rossjrw/pr-preview-action@v1"]
    Preview --> Comment["Comment PR with Preview Link"]

    subgraph "Data Flow"
        Build -- "site/ directory" --> Preview
    end
```

- **Validation**: The workflow fails if `mkdocs build` encounters errors [[.github/workflows/build_documentation.yml:35]()]
- **Preview**: It deploys the static site to a `pr-preview/` directory on the `gh-pages` branch [[.github/workflows/build_documentation.yml:37-45]()]
- **Feedback**: It automatically comments on the PR with the preview URL [[.github/workflows/build_documentation.yml:47-84]()]

**Sources:** [.github/workflows/build_documentation.yml:1-85]()

#### 2. Publish Documentation Workflow
The `publish_documentation.yml` workflow handles the final deployment to the production site.

```mermaid
sequenceDiagram
    participant GH as GitHub Event
    participant CI as Publish Workflow
    participant Mike as mike CLI
    participant GHP as gh-pages Branch

    alt Push to main
        GH->>CI: push branch: main
        CI->>Mike: mike deploy unstable
        Mike->>GHP: update /unstable/
    else New Release
        GH->>CI: release created
        CI->>Mike: mike deploy [tag] latest
        Mike->>GHP: update /[tag]/ and /latest/
        CI->>Mike: mike set-default latest
    end
```

- **Main Branch**: Deploys the current state of `main` to the `unstable` alias [[.github/workflows/publish_documentation.yml:48-54]()]
- **Releases**: Deploys the specific tag and updates the `latest` alias [[.github/workflows/publish_documentation.yml:40-46]()]
- **Caching**: Uses `actions/cache` for `.cache` to speed up Material theme builds [[.github/workflows/publish_documentation.yml:26-31]()]

**Sources:** [.github/workflows/publish_documentation.yml:1-54]()

---

## Version Management with Mike

The documentation uses `mike` to manage multiple versions of the documentation simultaneously. This allows users to view documentation for specific releases or the development version.

| Alias | Source | Update Trigger |
| :--- | :--- | :--- |
| `latest` | Latest Git Tag | GitHub Release created [[.github/workflows/publish_documentation.yml:45]()] |
| `unstable` | `main` branch | Push to `main` [[.github/workflows/publish_documentation.yml:53]()] |

The `mike` provider is integrated into the MkDocs configuration to provide a version selector in the UI.

**Sources:** [.github/workflows/publish_documentation.yml:40-54](), [requirements-doc.txt:12]()

---

## Contributing to Documentation

### Guidelines
Contributors are encouraged to provide documentation for new features and examples of Outlines in use.

- **Docstring Style**: Must follow the [NumPy style guide](https://numpydoc.readthedocs.io/en/latest/format.html) [[.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:13](), [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:23]()]
- **Formatting**: Use standard Markdown. The system supports Material-specific extensions like admonitions and content tabs.
- **Verification**: Contributors must run `mkdocs serve` to verify their changes before pushing [[docs/community/contribute.md:154-162]()]

### Setup for Contributors
The project supports several development environments for documentation work:
- **Local**: Using `venv`, `uv`, or `conda` [[docs/community/contribute.md:26-48]()]
- **Containerized**: VSCode DevContainers or GitHub Codespaces are fully pre-configured with necessary system dependencies [[docs/community/contribute.md:71-89]()]

**Sources:** [docs/community/contribute.md:1-162](), [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-24]()

---

## Alternative Hosting
While the primary documentation is hosted on GitHub Pages via `mike`, the project also maintains a `.readthedocs.yaml` configuration for ReadTheDocs compatibility.

- **Python Version**: 3.8 [[.readthedocs.yaml:4]()]
- **Builder**: Sphinx (HTML) [[.readthedocs.yaml:13]()]
- **Requirements**: Uses `requirements-doc.txt` [[.readthedocs.yaml:10]()]

**Sources:** [.readthedocs.yaml:1-16]()

---

# Page: Versioning and Releases

# Versioning and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build_sdist_and_wheel.sh](.github/scripts/build_sdist_and_wheel.sh)
- [.github/workflows/release_pypi.yaml](.github/workflows/release_pypi.yaml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/tests_api_models.yml](.github/workflows/tests_api_models.yml)
- [docs/community/versioning.md](docs/community/versioning.md)
- [docs/features/utility/template.md](docs/features/utility/template.md)

</details>



This document describes the versioning scheme, release process, and branch management strategy for the Outlines project. It covers how version numbers are assigned, what types of changes trigger different version increments, and the automated testing and build processes that support releases.

For information about contributing code changes, see [Testing Framework](#8.1). For documentation updates, see [Documentation System](#8.2).

---

## Semantic Versioning Scheme

Outlines follows semantic versioning with a `major.minor.patch` format. Each component of the version number conveys specific information about the nature and impact of changes in that release.

### Version Components

| Component | Meaning | Example Changes |
|-----------|---------|-----------------|
| **Major** | Breaking changes to core interfaces | Changes to `LogitsProcessor` API, `Guide` interfaces, or other public APIs that require code changes in downstream projects |
| **Minor** | Substantial internal changes maintaining compatibility | New model integrations, backend implementations, internal refactoring of unexposed functionality |
| **Patch** | Bug fixes and low-risk improvements | Error handling improvements, documentation updates, performance optimizations without API changes |

The v1.0 release introduced several breaking changes to the core interface, establishing the current stable API surface.

**Sources:** [docs/community/versioning.md:1-31]()

---

## Version Increment Decision Flow

```mermaid
graph TB
    Change["Code Change"]
    
    Change --> Q1{"Does it break<br/>core interface?"}
    
    Q1 -->|Yes| Major["Increment Major<br/>(X.0.0)"]
    Q1 -->|No| Q2{"Is it a substantial<br/>feature or refactor?"}
    
    Q2 -->|Yes| Minor["Increment Minor<br/>(x.Y.0)"]
    Q2 -->|No| Patch["Increment Patch<br/>(x.y.Z)"]
    
    Major --> CoreInterfaces["Examples:<br/>- LogitsProcessor API<br/>- Guide interface<br/>- Generator signatures"]
    
    Minor --> InternalChanges["Examples:<br/>- New model integration<br/>- Backend implementation<br/>- Type system updates"]
    
    Patch --> BugFixes["Examples:<br/>- Error message fixes<br/>- Documentation<br/>- Performance tweaks"]
```

**Sources:** [docs/community/versioning.md:12-14]()

---

## Branch Strategy

The project maintains multiple branches to support development and stable releases:

### Branch Types

```mermaid
graph LR
    main["main branch"]
    v1["v1.0 branch"]
    feature["feature branches"]
    
    feature -->|"PR"| main
    feature -->|"backport PR"| v1
    
    main -->|"release tag"| release_main["Release from main"]
    v1 -->|"patch tag"| release_v1["Patch release<br/>from v1.0"]
    
    main -.->|"major changes"| main
    v1 -.->|"bug fixes only"| v1
```

**Sources:** [.github/workflows/tests.yml:5-7]()

### Branch Purposes

- **`main`**: Active development branch for upcoming releases. Receives all new features, refactoring, and bug fixes [ .github/workflows/tests.yml:7 ]().
- **`v1.0`**: Stable branch for version 1.x releases. Only receives critical bug fixes and security patches via backport PRs [ .github/workflows/tests.yml:5 ]().
- **Feature branches**: Short-lived branches for individual changes, merged to `main` or stable branches via pull requests.

Pull requests targeting `main` or `v1.0` trigger the full test suite before merging [ .github/workflows/tests.yml:4-7 ]().

---

## Continuous Integration Workflows

The project uses GitHub Actions to ensure code quality and prevent regressions before releases.

### Main Test Workflow

```mermaid
graph TB
    PR["Pull Request or Push"]
    
    PR --> StyleCheck["style job<br/>pre-commit/action@v3.0.0"]
    PR --> TestJob["tests job"]
    
    StyleCheck --> StylePass{"Style checks<br/>pass?"}
    StylePass -->|No| Fail1["Block merge"]
    StylePass -->|Yes| Continue1["Continue"]
    
    TestJob --> Setup["Setup:<br/>- Python 3.10/3.13<br/>- Install Ollama<br/>- uv sync"]
    Setup --> RunTests["Run pytest<br/>coverage run --branch"]
    RunTests --> CoverageArtifact["Upload .coverage.*<br/>artifacts"]
    
    CoverageArtifact --> CombineJob["coverage job"]
    CombineJob --> CombineCoverage["coverage combine<br/>coverage report"]
    CombineCoverage --> CheckCoverage{"Coverage<br/>== 100%?"}
    
    CheckCoverage -->|No| Fail2["Block merge<br/>Upload HTML report"]
    CheckCoverage -->|Yes| Pass["Continue"]
    
    Pass --> BuildJob["build-wheel job"]
    BuildJob --> BuildArtifacts["Build SDist + Wheel<br/>.github/scripts/build_sdist_and_wheel.sh"]
```

**Sources:** [.github/workflows/tests.yml:10-127]()

### Test Job Configuration

The main test suite runs with the following configuration:

- **Python Versions**: 3.10 and 3.13 [ .github/workflows/tests.yml:25 ]().
- **Test Exclusions**: API-requiring tests are excluded with `-m 'not api_call'` marker [ .github/workflows/tests.yml:72 ]().
- **Coverage Requirements**: 100% branch coverage is enforced [ .github/workflows/tests.yml:110 ]().
- **Test Dependencies**: Installed via `uv sync --no-group test-gpu --extra test` [ .github/workflows/tests.yml:51 ]().
- **Local Model**: Ollama's `tinyllama` model is pulled for integration tests [ .github/workflows/tests.yml:46 ]().

**Sources:** [.github/workflows/tests.yml:20-72]()

### API Model Testing

A separate workflow tests integrations with external API providers:

```mermaid
graph TB
    Trigger["Manual Dispatch<br/>workflow_dispatch"]
    
    Trigger --> SecretCheck["Load API Keys:<br/>- OPENAI_API_KEY<br/>- ANTHROPIC_API_KEY<br/>- GEMINI_API_KEY<br/>- DOTTXT_API_KEY"]
    
    SecretCheck --> Setup["Setup Environment"]
    Setup --> RunAPITests["pytest -m 'api_call'<br/>--ignore=tests/models/test_dottxt.py"]
    
    RunAPITests --> Results["API Tests Results"]
```

**Sources:** [.github/workflows/tests_api_models.yml:1-76]()

This workflow:
- Runs manually via `workflow_dispatch` to avoid exhausting API quotas [ .github/workflows/tests_api_models.yml:4 ]().
- Requires secret API keys for OpenAI, Anthropic, Gemini, and Dottxt [ .github/workflows/tests_api_models.yml:11-14 ]().
- Excludes specific Dottxt tests with `--ignore=tests/models/test_dottxt.py` [ .github/workflows/tests_api_models.yml:73 ]().
- Only runs tests marked with `api_call` [ .github/workflows/tests_api_models.yml:73 ]().

---

## Release Publication Process

When a GitHub Release is created, an automated workflow handles the publication to PyPI.

### PyPI Release Workflow

```mermaid
graph TD
    RelCreated["Release Created"] --> Checkout["Checkout Code"]
    Checkout --> Build["Build SDist and Wheel<br/>build_sdist_and_wheel.sh"]
    Build --> CheckVersion["Check Version Match<br/>GITHUB_REF vs PKG-INFO"]
    CheckVersion --> Publish["Publish to PyPI<br/>pypa/gh-action-pypi-publish"]
```

**Sources:** [.github/workflows/release_pypi.yaml:1-28]()

The publication process includes a safety check to ensure the package version in `outlines.egg-info/PKG-INFO` matches the Git release tag (`GITHUB_REF`) before uploading [ .github/workflows/release_pypi.yaml:20-22 ]().

### Wheel and Source Distribution Build

The script `.github/scripts/build_sdist_and_wheel.sh` is used to generate and verify artifacts:
1. Installs `build` module [ .github/scripts/build_sdist_and_wheel.sh:5 ]().
2. Generates `.tar.gz` and `.whl` files [ .github/scripts/build_sdist_and_wheel.sh:6 ]().
3. Creates fresh virtual environments to verify that the generated SDist and Wheel can be installed and that `import outlines` works without errors [ .github/scripts/build_sdist_and_wheel.sh:9-21 ]().

---

## Testing Requirements for Releases

Before any release can be published, all code must pass:

### Coverage Requirements

- **Branch Coverage**: 100% required on all branches [ .github/workflows/tests.yml:110 ]().
- **Coverage Tool**: `coverage[toml]>=5.1` with parallel mode [ .github/workflows/tests.yml:98 ]().
- **Failure Action**: If coverage falls below 100%, the HTML coverage report is uploaded as an artifact for review [ .github/workflows/tests.yml:112-118 ]().

### Test Markers and Organization

Tests are organized with pytest markers to enable selective execution:

| Marker | Purpose | When Executed |
|--------|---------|---------------|
| `api_call` | Tests requiring external API access | Manual workflow only [ .github/workflows/tests_api_models.yml:73 ]() |
| (default) | Standard unit and integration tests | Every PR and push [ .github/workflows/tests.yml:72 ]() |

---

## Version Pinning Recommendations

Downstream projects should pin Outlines versions based on their risk tolerance:

### Pinning Strategies

```mermaid
graph TB
    Project["Your Project"]
    
    Project --> Risk{"Risk Tolerance"}
    
    Risk -->|"Small, Risk-Tolerant"| MajorPin["Pin to Major Version<br/>outlines~=1.0<br/>(allows 1.x updates)"]
    
    Risk -->|"Large, Conservative"| MinorPin["Pin to Minor Version<br/>outlines~=1.2.0<br/>(allows 1.2.x patches only)"]
    
    MajorPin --> Benefits1["Benefits:<br/>- Automatic minor features<br/>- Security patches<br/>- Bug fixes"]
    
    MinorPin --> Benefits2["Benefits:<br/>- Maximum stability<br/>- Predictable behavior<br/>- Controlled updates"]
```

**Sources:** [docs/community/versioning.md:24-31]()

---

## Migration Guides

When breaking changes are introduced in major versions, migration guides help users update their code:

- **v1.0 Migration**: The v1.0 release introduced breaking changes to core interfaces. Users should consult the migration guide for details [ docs/community/versioning.md:16-18 ]().
- **Location**: Migration guides are typically referenced in the documentation at `/user_guide/migration`.

Official release notes and downloadable artifacts are published on the [Outlines Releases GitHub Page](https://github.com/dottxt-ai/outlines/releases) [ docs/community/versioning.md:22 ]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [outlines/backends/outlines_core.py](outlines/backends/outlines_core.py)
- [outlines/generator.py](outlines/generator.py)
- [outlines/models/base.py](outlines/models/base.py)
- [outlines/models/tokenizer.py](outlines/models/tokenizer.py)
- [outlines/models/transformers.py](outlines/models/transformers.py)
- [outlines/processors/__init__.py](outlines/processors/__init__.py)
- [outlines/processors/base_logits_processor.py](outlines/processors/base_logits_processor.py)
- [outlines/processors/tensor_adapters/__init__.py](outlines/processors/tensor_adapters/__init__.py)
- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/backends/test_backends.py](tests/backends/test_backends.py)
- [tests/backends/test_outlines_core.py](tests/backends/test_outlines_core.py)
- [tests/models/test_tokenizer.py](tests/models/test_tokenizer.py)
- [tests/models/test_transformers.py](tests/models/test_transformers.py)
- [tests/processors/test_base_processor.py](tests/processors/test_base_processor.py)
- [tests/processors/test_tensor_adapters.py](tests/processors/test_tensor_adapters.py)
- [tests/test_generator.py](tests/test_generator.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)

</details>



This glossary defines the core technical terms, implementation details, and domain concepts used throughout the Outlines codebase. It serves as a reference for onboarding engineers to understand the internal mechanics of structured generation.

## Core Concepts

### Steerable Model
A **Steerable Model** is a local Large Language Model (LLM) where Outlines has direct access to the next-token probability distribution (logits) during the sampling process [outlines/models/base.py:12-25](). By intercepting these logits, Outlines can apply a mask to zero out tokens that would violate the requested structure.
*   **Implementations**: `Transformers` [outlines/models/transformers.py:198-214](), `LlamaCpp` [outlines/models/llamacpp.py:151-170](), and `MLXLM` [outlines/models/mlxlm.py:101-118]().

### Black Box Model
A **Black Box Model** refers to models accessed via an API (like OpenAI or Anthropic) where the internal logits are not directly accessible [outlines/models/base.py:102-115](). For these models, Outlines relies on the provider's native structured output capabilities (e.g., JSON mode or Tool Calling) or server-side guided decoding.

### Structured Generation Backend
The logic responsible for determining which tokens are valid at any given point in the generation sequence. Outlines supports multiple backends:
*   **Outlines Core**: The default backend using Finite State Machines (FSMs) and an `Index` to map valid strings to token IDs [outlines/backends/outlines_core.py:176-192]().
*   **XGrammar**: A high-performance grammar-based backend.
*   **LLGuidance**: A backend focused on guidance for various schema types.

---

## Technical Components

### Generator
The `Generator` is the primary entry point for users [outlines/generator.py:22-45](). It encapsulates a model and a structured generation backend to produce valid outputs.
*   **SteerableGenerator**: Uses a `LogitsProcessor` to mask tokens on local models [outlines/generator.py:112-135]().
*   **BlackBoxGenerator**: Passes constraints to API providers [outlines/generator.py:285-300]().

### Logits Processor
A class that implements the `OutlinesLogitsProcessor` interface to modify the probability distribution of the next token [outlines/processors/base_logits_processor.py:14-23]().
*   **Function**: It takes `input_ids` and current `logits`, then returns "biased" logits where invalid tokens have been assigned a value of $-\infty$ [outlines/processors/base_logits_processor.py:58-83]().
*   **Implementation**: `OutlinesCoreLogitsProcessor` uses an `Index` and a `Guide` to track the current state of the FSM [outlines/backends/outlines_core.py:19-36]().

### Term (DSL)
A `Term` is the base class for the Outlines Regular Expression Domain Specific Language (DSL) [outlines/types/dsl.py:82-102](). Terms represent structured constraints that can be converted into regex patterns.
*   **Types**: `Regex`, `String`, `Choice`, `CFG`, and `JsonSchema` [outlines/types/dsl.py:211-250]().
*   **Combinators**: Terms can be combined using operators like `+` (Sequence) and `|` (Alternatives) [outlines/types/dsl.py:104-126]().

### Tensor Adapter
Because Outlines supports multiple local backends (PyTorch, NumPy, MLX), it uses `TensorAdapterImplementation` to perform tensor operations (like `unsqueeze`, `concatenate`, or `to_device`) in a library-agnostic way [outlines/processors/tensor_adapters/__init__.py:10-25]().

---

## Data Flow Diagrams

### From Python Type to Token Masking
The following diagram illustrates how a Python type (like a Pydantic model) is transformed into the low-level masks applied during inference.

**Natural Language to Code Entity Space: The Steering Pipeline**
```mermaid
graph TD
    subgraph "Python Space"
        A["Pydantic Model / Type"] --> B["python_types_to_terms()"]
        B --> C["Term (JsonSchema)"]
    end

    subgraph "Constraint Space"
        C --> D["to_regex()"]
        D --> E["outlines_core.Index"]
        E --> F["outlines_core.Guide"]
    end

    subgraph "Inference Space"
        F --> G["OutlinesCoreLogitsProcessor"]
        H["Model Logits"] --> G
        G --> I["apply_token_bitmask_inplace()"]
        I --> J["Masked Logits"]
    end
```
**Sources**: [outlines/types/dsl.py:10-13](), [outlines/backends/outlines_core.py:19-36](), [outlines/backends/outlines_core.py:104-122]()

---

### Model Integration Architecture
This diagram shows how different model types are unified under the `Model` and `ModelTypeAdapter` interfaces.

**Model Abstraction Hierarchy**
```mermaid
graph DT
    subgraph "Base Interfaces"
        BASE_M["Model (Base Class)"]
        BASE_A["ModelTypeAdapter"]
    end

    subgraph "Transformers Implementation"
        T_MOD["Transformers (Model)"] -- "uses" --> T_TOK["TransformerTokenizer"]
        T_MOD -- "uses" --> T_ADP["TransformersTypeAdapter"]
    end

    subgraph "LlamaCpp Implementation"
        L_MOD["LlamaCpp (Model)"] -- "uses" --> L_TOK["LlamaCppTokenizer"]
        L_MOD -- "uses" --> L_ADP["LlamaCppTypeAdapter"]
    end

    BASE_M <|-- T_MOD
    BASE_M <|-- L_MOD
    BASE_A <|-- T_ADP
    BASE_A <|-- L_ADP
```
**Sources**: [outlines/models/base.py:12-40](), [outlines/models/transformers.py:133-138](), [outlines/models/transformers.py:198-214](), [outlines/models/llamacpp.py:151-170]()

---

## Key Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **FSM** | Finite State Machine used to validate if a sequence of tokens matches a regex. | [outlines/backends/outlines_core.py:5-6]() |
| **Vocabulary** | A mapping between tokens and their string representations, cleaned for the backend. | [outlines/backends/outlines_core.py:206-215]() |
| **Index** | A pre-compiled data structure that maps FSM states to allowed token IDs. | [outlines/backends/outlines_core.py:88-89]() |
| **Guide** | An object that tracks the current state of an FSM during a single generation. | [outlines/backends/outlines_core.py:79-82]() |
| **Tokenization** | The process of converting text to token IDs via a `Tokenizer` protocol. | [outlines/models/tokenizer.py:15-30]() |
| **Application** | A high-level wrapper combining a prompt template and an output type. | [outlines/generator.py:48-60]() |

**Sources**: [outlines/backends/outlines_core.py:5-100](), [outlines/models/tokenizer.py:15-30](), [outlines/generator.py:22-60]()