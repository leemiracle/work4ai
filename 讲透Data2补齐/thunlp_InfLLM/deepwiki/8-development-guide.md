<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/InfLLM · page 8 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [inf_llm/attention/dot_production_attention/base.py](inf_llm/attention/dot_production_attention/base.py)

</details>



This document provides technical guidance for developers who want to understand, extend, or contribute to the InfLLM codebase. It covers the internal architecture, key extension points, and development patterns used throughout the system.

For detailed information about specific components, see [Core System Architecture](#2). For user-facing interfaces and configuration, see [User Interfaces](#5) and [Configuration and Setup](#7).

## Code Organization and Architecture

InfLLM follows a modular architecture with clear separation of concerns. The codebase is organized around three main subsystems: attention mechanisms, model integration, and evaluation infrastructure.

### Core Module Structure

```mermaid
graph TB
    subgraph "inf_llm/"
        subgraph "attention/"
            ATT_BASE["dot_production_attention/base.py<br/>MultiStageDotProductionAttention"]
            ATT_TORCH["dot_production_attention/pytorch.py<br/>PyTorchDotProductionAttention"]
            ATT_TRITON["dot_production_attention/triton_fused.py<br/>TritonDotProductionAttention"]
            ATT_INF["infinite_lm.py<br/>infinite_lm_forward"]
            ATT_STREAM["stream_llm.py<br/>stream_llm_forward"]
            ATT_MAIN["inf_llm.py<br/>inf_llm_forward"]
        end
        
        subgraph "core/"
            CONTEXT["context_manager.py<br/>ContextManager"]
            PATCH["patch.py<br/>patch_hf"]
            ROPE["rope.py<br/>yarn_get_mscale"]
            UTILS["attention_utils.py<br/>repeat_kv"]
        end
        
        subgraph "utils/"
            CHAT["chat.py<br/>main"]
        end
    end
    
    subgraph "benchmark/"
        PRED["pred.py<br/>main"]
        EVAL["eval.py<br/>get_score"]
        MERGE["merge.py<br/>main"]
    end
    
    subgraph "configs/"
        MODEL_CONFIGS["*.yaml<br/>Model Configurations"]
        DATA_CONFIGS["dataset2*.json<br/>Dataset Configurations"]
    end
    
    ATT_BASE --> ATT_TORCH
    ATT_BASE --> ATT_TRITON
    CONTEXT --> ATT_INF
    CONTEXT --> ATT_STREAM
    CONTEXT --> ATT_MAIN
    PATCH --> CONTEXT
    ROPE --> PATCH
    UTILS --> ATT_INF
```

Sources: [inf_llm/attention/dot_production_attention/base.py:1-31]()

### Key Interfaces and Base Classes

The system defines several key interfaces that enable extensibility and modularity. Understanding these base classes is crucial for extending InfLLM functionality.

```mermaid
graph TB
    subgraph "Base Classes"
        MULTI_STAGE["MultiStageDotProductionAttention<br/>base.py:3-31"]
        MULTI_STAGE_METHODS["Methods:<br/>append()<br/>get_result()"]
    end
    
    subgraph "Concrete Implementations"
        PYTORCH_IMPL["PyTorchDotProductionAttention<br/>pytorch.py"]
        TRITON_IMPL["TritonDotProductionAttention<br/>triton_fused.py"]
    end
    
    subgraph "High-Level Attention Functions"
        INF_LLM_FORWARD["inf_llm_forward()<br/>inf_llm.py"]
        INFINITE_LM_FORWARD["infinite_lm_forward()<br/>infinite_lm.py"]
        STREAM_LLM_FORWARD["stream_llm_forward()<br/>stream_llm.py"]
    end
    
    subgraph "Core Services"
        CONTEXT_MANAGER["ContextManager<br/>context_manager.py"]
        PATCH_FUNCTION["patch_hf()<br/>patch.py"]
    end
    
    MULTI_STAGE --> PYTORCH_IMPL
    MULTI_STAGE --> TRITON_IMPL
    
    PYTORCH_IMPL --> INF_LLM_FORWARD
    TRITON_IMPL --> INF_LLM_FORWARD
    
    CONTEXT_MANAGER --> INF_LLM_FORWARD
    CONTEXT_MANAGER --> INFINITE_LM_FORWARD
    CONTEXT_MANAGER --> STREAM_LLM_FORWARD
    
    PATCH_FUNCTION --> CONTEXT_MANAGER
```

Sources: [inf_llm/attention/dot_production_attention/base.py:3-31]()

## Core Extension Points

### Adding New Attention Mechanisms

To implement a new attention mechanism, you need to understand the `MultiStageDotProductionAttention` base class interface:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__` | Initialize attention state | `q_shape`, `dtype`, `device` |
| `append` | Process attention stage | `q`, `k`, `v`, `sliding_window`, `complement_sliding_window`, `end`, `get_score` |
| `get_result` | Return final attention output | None |

The base class provides the following state management:

- `self.ret`: Accumulated attention results tensor initialized to zeros [inf_llm/attention/dot_production_attention/base.py:14-16]()
- `self.score_list`: List for storing attention scores [inf_llm/attention/dot_production_attention/base.py:17]()
- `self.end`: Boolean flag for processing completion [inf_llm/attention/dot_production_attention/base.py:13]()

#### Implementation Pattern

```mermaid
graph LR
    subgraph "Attention Implementation Flow"
        INIT["Initialize<br/>MultiStageDotProductionAttention"]
        APPEND_LOOP["Loop: append()<br/>for each stage"]
        ACCUMULATE["Accumulate results<br/>in self.ret"]
        GET_RESULT["get_result()<br/>return final output"]
    end
    
    INIT --> APPEND_LOOP
    APPEND_LOOP --> ACCUMULATE
    ACCUMULATE --> APPEND_LOOP
    APPEND_LOOP --> GET_RESULT
```

Sources: [inf_llm/attention/dot_production_attention/base.py:19-26](), [inf_llm/attention/dot_production_attention/base.py:29-30]()

### Model Integration Points

InfLLM uses a patching system to integrate with existing HuggingFace models. The key integration points are:

1. **Model Detection**: Identify model type and architecture
2. **Attention Layer Replacement**: Replace forward methods with InfLLM variants
3. **RoPE Integration**: Custom rotary position embeddings for infinite context
4. **Context Manager Setup**: Initialize memory management for the model

### Benchmarking Extension Points

The evaluation system supports extension through several mechanisms:

| Component | Extension Point | Purpose |
|-----------|----------------|---------|
| Dataset Support | `dataset2prompt.json` | Add new prompt templates |
| Length Limits | `dataset2maxlen.json` | Configure maximum sequence lengths |
| Evaluation Metrics | `eval.py` scoring functions | Add custom scoring logic |
| Model Configurations | YAML config files | Add support for new models |

## Development Workflow

### Setting Up Development Environment

1. **Repository Structure**: The codebase follows Python package conventions with `inf_llm/` as the main package
2. **Dependencies**: Core dependencies include PyTorch, HuggingFace Transformers, and optional Triton for GPU acceleration
3. **Ignored Files**: The `.gitignore` excludes Python cache files, JSONL data files, and benchmark data [.gitignore:1-3]()

### Testing and Validation

Development should follow these validation patterns:

```mermaid
graph TD
    subgraph "Validation Pipeline"
        UNIT_TESTS["Unit Tests<br/>Individual Components"]
        INTEGRATION_TESTS["Integration Tests<br/>Attention Mechanisms"]
        BENCHMARK_TESTS["Benchmark Tests<br/>LongBench/InfiniteBench"]
        PERFORMANCE_TESTS["Performance Tests<br/>Memory and Speed"]
    end
    
    subgraph "Test Targets"
        ATTENTION_IMPL["Attention Implementations<br/>PyTorch vs Triton"]
        CONTEXT_MGMT["Context Management<br/>Memory Efficiency"]
        MODEL_PATCH["Model Patching<br/>HuggingFace Compatibility"]
        EVAL_METRICS["Evaluation Metrics<br/>Score Accuracy"]
    end
    
    UNIT_TESTS --> ATTENTION_IMPL
    UNIT_TESTS --> CONTEXT_MGMT
    INTEGRATION_TESTS --> MODEL_PATCH
    BENCHMARK_TESTS --> EVAL_METRICS
    PERFORMANCE_TESTS --> ATTENTION_IMPL
    PERFORMANCE_TESTS --> CONTEXT_MGMT
```

### Code Style and Patterns

1. **Base Classes**: Use abstract base classes for extensible components like attention mechanisms
2. **Configuration**: Use YAML files for model configurations and JSON for dataset parameters
3. **Error Handling**: Implement proper exception handling for memory management and GPU operations
4. **Documentation**: Include docstrings for public APIs and complex algorithms

Sources: [inf_llm/attention/dot_production_attention/base.py:1-31](), [.gitignore:1-3]()

## Best Practices for Extension

### Memory Management

When extending InfLLM, pay special attention to memory management patterns:

- Use the `ContextManager` for all memory-intensive operations
- Implement proper cleanup in attention mechanisms
- Consider GPU memory constraints when adding new features

### Performance Considerations

- Prefer Triton implementations for GPU-intensive operations
- Use PyTorch fallbacks for compatibility
- Profile memory usage with long sequences during development
- Test with multiple GPU configurations

### Integration Testing

Always test extensions with:

- Multiple model architectures (LLaMA, Mistral, Qwen, MiniCPM)
- Various sequence lengths including edge cases
- Both single and multi-GPU configurations
- Standard benchmark datasets for regression testing

Sources: [inf_llm/attention/dot_production_attention/base.py:3-31]()

---

