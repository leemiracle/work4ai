<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/__init__.py](dspy/__init__.py)
- [dspy/adapters/__init__.py](dspy/adapters/__init__.py)
- [dspy/adapters/types/__init__.py](dspy/adapters/types/__init__.py)
- [dspy/primitives/base_module.py](dspy/primitives/base_module.py)
- [dspy/primitives/module.py](dspy/primitives/module.py)
- [dspy/utils/saving.py](dspy/utils/saving.py)
- [tests/primitives/test_base_module.py](tests/primitives/test_base_module.py)
- [tests/primitives/test_module.py](tests/primitives/test_module.py)
- [tests/typing/saving.py](tests/typing/saving.py)
- [tests/utils/test_saving.py](tests/utils/test_saving.py)

</details>



This document provides a technical overview of DSPy's layered architecture, explaining how the framework's major subsystems—Signatures, Modules, Language Model Clients, Adapters, and Data Primitives—fit together to enable declarative programming over foundation models.

**Scope**: This page covers the architectural patterns and component interactions that form DSPy's core. As a parent page, it provides a high-level overview. For detailed subsystem implementations, see:
- Package organization and public API: [Package Structure & Public API](#2.1)
- Language model integration and engine mechanics: [Language Model Integration](#2.2)
  - Engine layer and vendored `lm15`: [Engine Layer & Vendored lm15](#2.2.1)
  - Model metadata, costs, and capabilities: [Model Metadata, Costs & Capabilities](#2.2.2)
- Task definition and signature system: [Signatures & Task Definition](#2.3)
- Adapter architecture and format/parse flows: [Adapter System](#2.4)
- Base classes, module lifecycle, and composition: [Module System & Base Classes](#2.5)
- Data handling, examples, and predictions: [Example & Data Primitives](#2.6)

## Three-Layer Architecture

DSPy is organized into three distinct layers that separate concerns between declarative task definition, translation/execution, and global infrastructure/optimization:

```mermaid
graph TB
    subgraph "Logic Layer (Public API)"
        Signature["dspy.Signature<br/>(signatures/signature.py)"]
        Module["dspy.Module<br/>(primitives/module.py)"]
        Predict["dspy.Predict<br/>(predict/predict.py)"]
        ChainOfThought["dspy.ChainOfThought<br/>(predict/chain_of_thought.py)"]
    end
    
    subgraph "Execution Layer (Translation)"
        LM["dspy.LM<br/>(clients/lm.py)"]
        LMRequest["dspy.LMRequest<br/>(core/types.py)"]
        LMResponse["dspy.LMResponse<br/>(core/types.py)"]
        Adapter["Adapter<br/>(adapters/base.py)"]
        ChatAdapter["ChatAdapter<br/>(adapters/chat_adapter.py)"]
        JSONAdapter["JSONAdapter<br/>(adapters/json_adapter.py)"]
    end
    
    subgraph "Infrastructure & Optimization"
        Teleprompter["Teleprompter<br/>(teleprompt/teleprompt.py)"]
        Evaluate["Evaluate<br/>(evaluate/evaluate.py)"]
        Settings["dspy.settings<br/>(dsp/utils/settings.py)"]
        Cache["DSPY_CACHE<br/>(dspy/clients/__init__.py)"]
        UsageTracker["track_usage<br/>(utils/usage_tracker.py)"]
    end
    
    Signature --> Module
    Module --> Predict
    Predict --> Adapter
    
    Adapter --> LMRequest
    LMRequest --> LM
    LM --> LMResponse
    LMResponse --> Adapter
    
    Teleprompter --> Evaluate
    Module --> Settings
    LM --> Cache
    LM --> UsageTracker
```

**Sources**: [dspy/__init__.py:1-45](), [dspy/primitives/module.py:40-67](), [dspy/adapters/__init__.py:1-18]()

### User-Facing Layer
The top layer exposes declarative abstractions for defining tasks. Users interact with `Signature` objects to define the task interface and `Module` objects (`dspy.Module`) to define the program logic and structure [dspy/primitives/module.py:40-67]().

### Execution Layer
The middle layer handles the transition from Python objects to model-specific formats. Adapters like `ChatAdapter`, `JSONAdapter`, `XMLAdapter`, and `TwoStepAdapter` bridge the gap between `Signatures`, inputs, and structured LLM requests/responses [dspy/adapters/__init__.py:1-18]().

### Infrastructure & Optimization
The bottom layer provides global services, including `dspy.settings` for context management [dspy/__init__.py:52-54](), caching mechanisms [dspy/__init__.py:61-70](), usage tracking [dspy/__init__.py:43](), and evaluation/teleprompting frameworks.

## Request Lifecycle: Code to Model Space

The following diagram traces a prediction request through the architecture, showing how Python entities map to the internal execution and communication system.

```mermaid
sequenceDiagram
    participant Code as "Python Code (dspy.Module)"
    participant Adapter as "dspy.Adapter"
    participant Request as "dspy.LMRequest"
    participant LM as "dspy.LM (BaseLM)"
    participant Response as "dspy.LMResponse"
    
    Code->>Adapter: "call(signature, inputs)"
    Note over Adapter: "format() logic"
    Adapter->>Request: "Instantiate with request payload"
    Request->>LM: "forward(request)"
    
    Note over LM: "Provider Execution (OpenAI/Anthropic/LiteLLM)"
    
    LM->>Response: "Instantiate with output data"
    Response-->>Adapter: "Return typed response"
    Note over Adapter: "parse() logic"
    Adapter-->>Code: "Return Prediction object"
```

**Sources**: [dspy/__init__.py:13-13](), [dspy/primitives/module.py:94-110]()

---

## Subsystems Overview

### 2.1. Package Structure & Public API
The main package entry point `dspy/__init__.py` exposes the public API by importing and re-exporting prediction modules, primitives, retrievers, signatures, teleprompters, and evaluation utilities [dspy/__init__.py:1-45](). It also manages global configuration singletons (`configure`, `load_settings`, `context`) and deferred cache initialization [dspy/__init__.py:51-70]().
For details, see [Package Structure & Public API](#2.1).

**Sources**: [dspy/__init__.py:1-70]()

### 2.2. Language Model Integration
Language model integration unifies access across various backend providers via the `LM` class and underlying engine layers. It manages provider requests, capabilities, cost accounting, and model metadata.
For details, see [Language Model Integration](#2.2).

**Sources**: [dspy/__init__.py:3-4]()

#### 2.2.1. Engine Layer & Vendored lm15
The engine infrastructure (`dspy/clients/engines`) handles backend execution across provider clients, leveraging the vendored `lm15` provider stack (`openai`, `anthropic`, `gemini`, router, registry, and serde).
For details, see [Language Model Integration](#2.2).

**Sources**: [dspy/__init__.py:3-3]()

#### 2.2.2. Model Metadata, Costs & Capabilities
DSPy tracks bundled model metadata, provenance, token cost accounting, and feature capability detection to support backend selection and request constraints.
For details, see [Language Model Integration](#2.2).

**Sources**: [dspy/__init__.py:3-4]()

### 2.3. Signatures & Task Definition
Signatures define the input/output contract for tasks using `InputField` and `OutputField` declarations. They support concise string signatures (e.g., `"question -> answer"`) as well as rich class-based definitions with field descriptions and validation types.
For details, see [Signatures & Task Definition](#2.3).

**Sources**: [dspy/__init__.py:7-7]()

### 2.4. Adapter System
The Adapter architecture (`ChatAdapter`, `JSONAdapter`, `TwoStepAdapter`, `XMLAdapter`, `BAMLAdapter`) governs how structured signatures and inputs are formatted into prompts or message payloads, and how raw model outputs are parsed back into `Prediction` objects and custom types (`Image`, `Audio`, `ToolCalls`, `Reasoning`, etc.) [dspy/__init__.py:13-13]().
For details, see [Adapter System](#2.4).

**Sources**: [dspy/__init__.py:13-13]()

### 2.5. Module System & Base Classes
`dspy.Module` (built on `BaseModule`) serves as the foundational base class for all DSPy programs [dspy/primitives/module.py:40-67](). It manages module lifecycles (`forward`/`aforward`, `__call__`/`acall`), recursive parameter and sub-module traversal via `named_parameters()` and `named_sub_modules()` [dspy/primitives/base_module.py:24-107](), and state persistence (`save`, `load`, `dump_state`, `load_state`) [dspy/primitives/base_module.py:157-172]().
For details, see [Module System & Base Classes](#2.5).

**Sources**: [dspy/primitives/module.py:40-130](), [dspy/primitives/base_module.py:24-172]()

### 2.6. Example & Data Primitives
`dspy.Example` provides flexible data containers for training and evaluation items with distinct input/output field separation, while `Prediction` handles structured module outputs [dspy/primitives/module.py:8-9]().
For details, see [Example & Data Primitives](#2.6).

**Sources**: [dspy/primitives/module.py:8-9]()

---

