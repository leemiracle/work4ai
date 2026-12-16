<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 19 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/srt/constrained/base_grammar_backend.py](python/sglang/srt/constrained/base_grammar_backend.py)
- [python/sglang/srt/constrained/llguidance_backend.py](python/sglang/srt/constrained/llguidance_backend.py)
- [python/sglang/srt/constrained/outlines_backend.py](python/sglang/srt/constrained/outlines_backend.py)
- [python/sglang/srt/constrained/reasoner_grammar_backend.py](python/sglang/srt/constrained/reasoner_grammar_backend.py)
- [python/sglang/srt/constrained/xgrammar_backend.py](python/sglang/srt/constrained/xgrammar_backend.py)
- [python/sglang/srt/function_call/deepseekv32_detector.py](python/sglang/srt/function_call/deepseekv32_detector.py)
- [python/sglang/srt/function_call/deepseekv41_detector.py](python/sglang/srt/function_call/deepseekv41_detector.py)
- [python/sglang/srt/function_call/glm47_moe_detector.py](python/sglang/srt/function_call/glm47_moe_detector.py)
- [python/sglang/srt/function_call/glm4_moe_detector.py](python/sglang/srt/function_call/glm4_moe_detector.py)
- [python/sglang/srt/function_call/inkling_detector.py](python/sglang/srt/function_call/inkling_detector.py)
- [python/sglang/srt/function_call/ling3_detector.py](python/sglang/srt/function_call/ling3_detector.py)
- [python/sglang/srt/parser/reasoning_parser.py](python/sglang/srt/parser/reasoning_parser.py)
- [test/registered/unit/constrained/test_base_grammar_backend.py](test/registered/unit/constrained/test_base_grammar_backend.py)
- [test/registered/unit/constrained/test_reasoner_grammar_backend.py](test/registered/unit/constrained/test_reasoner_grammar_backend.py)
- [test/registered/unit/function_call/test_deepseekv41_detector.py](test/registered/unit/function_call/test_deepseekv41_detector.py)
- [test/registered/unit/function_call/test_function_call_parser.py](test/registered/unit/function_call/test_function_call_parser.py)
- [test/registered/unit/function_call/test_glm47_schema_types.py](test/registered/unit/function_call/test_glm47_schema_types.py)
- [test/registered/unit/parser/test_reasoning_parser.py](test/registered/unit/parser/test_reasoning_parser.py)

</details>



## Purpose and Scope

This page introduces SGLang’s advanced capabilities and shows how they relate to one another at a high level. It is a parent page: consult the child pages for implementation details and configuration.

Sources: [python/sglang/srt/lora/lora_manager.py:68-81]()

## Overview

The child pages cover adapter serving, constrained generation, observability, stateful sessions, function calling, discrete diffusion LLMs, RL-oriented engine features, and Engram/sparse attention subsystems. Together, these topics extend generation beyond a basic request-and-response flow. For details, see the relevant child page.

| Feature | Focus | Details |
|---|---|---|
| LoRA Adapter Support | Adapter management, multi-adapter execution, memory pools, backends, and MoE LoRA | [LoRA Adapter Support](#19.1) |
| Constrained and Structured Output | Grammar constraints, JSON schema, and structured output generation via `xgrammar`, `outlines`, and `llguidance` | [Constrained and Structured Output](#19.2) |
| Observability and Monitoring | Metrics collection, Prometheus integration, OpenTelemetry tracing, and production metrics | [Observability and Monitoring](#19.3) |
| Session Management | Session-based APIs, streaming sessions, context persistence, and multi-turn conversations | [Session Management](#19.4) |
| Function Calling and Tool Use | Function-call parsing, model-specific detectors, tool call formats, and reasoning parsers | [Function Calling and Tool Use](#19.5) |
| Diffusion LLM (DLLM) Support | Discrete diffusion models, `DllmConfig`, `SchedulerDllmMixin`, and denoising algorithms | [Diffusion LLM (DLLM) Support](#19.6) |
| RL Integration and Advanced Engine Features | Engine sleep/wake, weight refit, partial rollout, deterministic inference, and state capturers | [RL Integration and Advanced Engine Features](#19.7) |
| Engram N-gram Retrieval and Sparse Attention Features | Engram n-gram lookup/embedding subsystem, HiSparse, and Qwen sparse attention (QSA) | [Engram N-gram Retrieval and Sparse Attention Features](#19.8) |

Sources: [python/sglang/srt/lora/lora_manager.py:68-81](), [python/sglang/srt/constrained/base_grammar_backend.py:36-57]()

## Architecture Integration

The diagram traces the LoRA path represented in the codebase: `LoRAManager` selects a backend and initializes state; LoRA layers use backend batch metadata during forward execution. It is an example of how an advanced feature plugs into model execution.

**Diagram: LoRA Feature Integration**

```mermaid
flowchart LR
    Request["AdapterSelection"] --> Manager["LoRAManager"]
    Manager --> Pool["LoRAMemoryPool"]
    Manager --> Backend["BaseLoRABackend"]
    Backend --> Batch["LoRABatchInfo"]
    Batch --> Layer["BaseLayerWithLoRA"]
    Layer --> Forward["ModelForward"]
```

Sources: [python/sglang/srt/lora/lora_manager.py:68-81](), [python/sglang/srt/lora/mem_pool.py:131-149](), [python/sglang/srt/lora/backend/base_backend.py:18-45](), [python/sglang/srt/lora/utils.py:51-105](), [python/sglang/srt/lora/layers.py:45-88]()

## Feature-Specific Overviews

### LoRA Adapter Support

`LoRAManager` is initialized with a base model, a maximum number of adapters per batch, server arguments, and a backend name. It creates the selected backend through `get_backend_from_name` and initializes its state. `LoRAMemoryPool` manages adapter-module memory, while `BaseLayerWithLoRA` provides a wrapper layer that consults backend batch metadata to determine whether LoRA execution is active. For details, see [LoRA Adapter Support](#19.1).

Sources: [python/sglang/srt/lora/lora_manager.py:68-81](), [python/sglang/srt/lora/lora_manager.py:132-150](), [python/sglang/srt/lora/mem_pool.py:131-149](), [python/sglang/srt/lora/layers.py:45-88]()

### Constrained and Structured Output

This component handles grammar-guided and schema-constrained decoding via backends like `XGrammarBackend` and `GuidanceGrammar`, implementing vocabulary masking through `BaseGrammarObject` and `BaseGrammarBackend`. It also integrates reasoning parsers (`BaseReasoningFormatDetector`) to govern thinking phases and structural constraints. See [Constrained and Structured Output](#19.2) for details.

Sources: [python/sglang/srt/constrained/base_grammar_backend.py:39-129](), [python/sglang/srt/constrained/xgrammar_backend.py:78-187](), [python/sglang/srt/constrained/llguidance_backend.py:89-189](), [python/sglang/srt/parser/reasoning_parser.py:66-121]()

### Observability and Monitoring

This child page covers metrics collection, Prometheus integration, OpenTelemetry tracing, request-time statistics, production metrics, and the Grafana stack. See [Observability and Monitoring](#19.3) for details.

Sources: [python/sglang/srt/lora/lora_manager.py:68-81]()

### Session Management

This child page covers session-based APIs, streaming sessions, context persistence, and multi-turn conversations. See [Session Management](#19.4) for details.

Sources: [python/sglang/srt/session/streaming_session.py:59-74]()

### Function Calling and Tool Use

This subsystem handles function-call parsing and model-specific tool formatting through detector classes such as `DeepSeekV32Detector` and reasoning-aware parsers. See [Function Calling and Tool Use](#19.5) for details.

Sources: [python/sglang/srt/parser/reasoning_parser.py:66-121](), [python/sglang/srt/function_call/deepseekv32_detector.py:21-71]()

### Diffusion LLM (DLLM) Support

This child page covers discrete diffusion LLM support, including LLaDA2 and SDAR, `DllmConfig`, `SchedulerDllmMixin`, and denoising algorithms for masked language models. See [Diffusion LLM (DLLM) Support](#19.6) for details.

Sources: [python/sglang/srt/lora/lora_manager.py:68-81]()

### RL Integration and Advanced Engine Features

This child page covers engine sleep and wake, weight refit, partial rollout, deterministic inference, checkpointing, state capturers, and post-training framework integrations. See [RL Integration and Advanced Engine Features](#19.7) for details.

Sources: [python/sglang/srt/managers/scheduler_components/weight_updater.py:120-138]()

### Engram N-gram Retrieval and Sparse Attention Features

This child page covers the Engram n-gram lookup/embedding subsystem, HiSparse hierarchical sparse attention, and Qwen sparse attention (QSA) features. See [Engram N-gram Retrieval and Sparse Attention Features](#19.8) for details.

Sources: [python/sglang/srt/lora/lora_manager.py:68-81]()

## Natural-Language and Code-Entity Mapping

The following diagrams connect adapter-serving and constrained generation concepts to code symbols visible in the codebase.

**Diagram: Adapter Management Entities**

```mermaid
flowchart LR
    Concept["ManageAdapters"] --> Manager["LoRAManager"]
    Concept --> Pool["LoRAMemoryPool"]
    Manager --> Selector["get_backend_from_name"]
    Manager --> Registry["LoRARef"]
    Manager --> Config["LoRAConfig"]
```

Sources: [python/sglang/srt/lora/lora_manager.py:32-38](), [python/sglang/srt/lora/lora_manager.py:68-81](), [python/sglang/srt/lora/mem_pool.py:131-149]()

**Diagram: Constrained Decoding and Grammar Subsystem**

```mermaid
flowchart LR
    Concept["GrammarCompilation"] --> Backend["BaseGrammarBackend"]
    Concept --> Obj["BaseGrammarObject"]
    Backend --> XGrammar["XGrammarGrammarBackend"]
    Backend --> Llguidance["GuidanceGrammar"]
    Backend --> Reasoner["ReasonerGrammarObject"]
    Obj --> Mask["GrammarMask"]
    Mask --> Ops["apply_vocab_mask"]
```

Sources: [python/sglang/srt/constrained/base_grammar_backend.py:39-142](), [python/sglang/srt/constrained/xgrammar_backend.py:78-187](), [python/sglang/srt/constrained/llguidance_backend.py:89-189](), [python/sglang/srt/constrained/reasoner_grammar_backend.py:43-116]()

## LoRA Backend Notes

The implementation includes Triton, chunked SGMV, Torch-native, and Ascend backend classes. `BaseLoRABackend` defines common backend state and capabilities, including per-batch metadata and support flags. Backend-specific behavior and limitations are documented on [LoRA Adapter Support](#19.1).

Sources: [python/sglang/srt/lora/backend/base_backend.py:18-45](), [python/sglang/srt/lora/backend/triton_backend.py:29-40](), [python/sglang/srt/lora/backend/chunked_backend.py:27-41](), [python/sglang/srt/lora/backend/torch_backend.py:16-45](), [python/sglang/srt/lora/backend/ascend_backend.py:13-22]()

## LoRA and MoE

The LoRA manager records MoE-related settings, including the MoE runner backend and whether virtual experts are enabled. `LoRAMemoryPool` determines whether expert IDs are local or global based on the MoE parallel context and runner behavior. `StandardDispatcher` checks for compatible expert-ID conventions when LoRA is used with expert parallelism. See [LoRA Adapter Support](#19.1) for MoE LoRA details.

Sources: [python/sglang/srt/lora/lora_manager.py:121-130](), [python/sglang/srt/lora/mem_pool.py:92-128](), [python/sglang/srt/lora/mem_pool.py:165-188](), [python/sglang/srt/layers/moe/token_dispatcher/standard.py:117-145]()

---

