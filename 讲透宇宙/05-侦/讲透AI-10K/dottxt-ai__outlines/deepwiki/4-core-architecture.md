<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · page 4 Core Architecture · fetched 2026-11-19 -->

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

