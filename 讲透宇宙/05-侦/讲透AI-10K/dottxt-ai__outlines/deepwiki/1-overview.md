<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · page 1 Overview · fetched 2026-11-19 -->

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

