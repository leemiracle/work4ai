<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 3 Python API Reference · fetched 2026-11-18 -->

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/xgrammar/__init__.py](python/xgrammar/__init__.py)

</details>



This document provides a comprehensive high-level reference for XGrammar's Python API. The Python API exposes high-performance C++ grammar-guided generation capabilities through an intuitive, Pythonic interface designed to integrate seamlessly with LLM inference engines.

Sources: [python/xgrammar/__init__.py:1-66]()

## API Organization

XGrammar's Python API is organized into modular components handling grammar definitions, compilation, stateful matching, batching, tokenizer integration, and runtime configuration:

| Module | Primary Classes / Functions | Purpose |
|--------|----------------|---------|
| `xgrammar.grammar` | `Grammar`, `StructuralTagItem` | Grammar creation from EBNF, JSON Schema, regex, Lark, and structural tags [python/xgrammar/__init__.py:22]() |
| `xgrammar.compiler` | `GrammarCompiler`, `CompiledGrammar` | Compilation of grammars against tokenizers with caching and multi-threading [python/xgrammar/__init__.py:8]() |
| `xgrammar.matcher` | `GrammarMatcher`, `BatchGrammarMatcher` | Stateful token matching, bitmask generation, and parallel batch operations [python/xgrammar/__init__.py:23-31]() |
| `xgrammar.tokenizer_info` | `TokenizerInfo`, `VocabType` | Tokenizer vocabulary handling, special tokens, and metadata management [python/xgrammar/__init__.py:33]() |
| `xgrammar.config` | `max_recursion_depth`, `get_serialization_version` | Runtime safeguards, recursion limits, and serialization versioning [python/xgrammar/__init__.py:9-14]() |
| `xgrammar.testing` | (internal utilities) | Testing helpers, functors, and speculative decoding tools [python/xgrammar/__init__.py:1]() |

Sources: [python/xgrammar/__init__.py:1-66]()

## Python-C++ Architecture

The Python API wraps high-performance C++ implementations via underlying FFI bridges. Core classes inherit from base management objects which handle object lifecycles using internal handles across language boundaries.

### Python-C++ Layer Structure

**Diagram: Python-C++ API Binding Architecture**

```mermaid
graph TB
    subgraph "Python_Layer"
        [Grammar_Py]
        [GrammarCompiler_Py]
        [CompiledGrammar_Py]
        [GrammarMatcher_Py]
        [BatchGrammarMatcher_Py]
        [TokenizerInfo_Py]
        [StructuralTag_Py]
    end
    
    subgraph "Binding_Layer"
        [XGRObject]
        [core_module]
        [tvm_ffi_bridge]
    end
    
    subgraph "CPP_Core_Space"
        [xgrammar_Grammar]
        [xgrammar_GrammarCompiler]
        [xgrammar_CompiledGrammar]
        [xgrammar_GrammarMatcher]
        [xgrammar_TokenizerInfo]
    end
    
    [Grammar_Py] --> [XGRObject]
    [GrammarCompiler_Py] --> [XGRObject]
    [CompiledGrammar_Py] --> [XGRObject]
    [GrammarMatcher_Py] --> [XGRObject]
    [BatchGrammarMatcher_Py] --> [XGRObject]
    [TokenizerInfo_Py] --> [XGRObject]
    [StructuralTag_Py] -.->|"model_dump_json"| [core_module]
    
    [XGRObject] -->|"_handle"| [core_module]
    
    [core_module] -->|"TVM_FFI"| [tvm_ffi_bridge]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_Grammar]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_GrammarCompiler]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_CompiledGrammar]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_GrammarMatcher]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_TokenizerInfo]
```

Sources: [python/xgrammar/__init__.py:1-33]()

### Typical Usage Workflow

**Diagram: End-to-End API Workflow**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        [JSON_Schema]
        [EBNF_String]
        [Regex_Pattern]
        [StructuralTag_Spec]
        [Lark_Syntax]
    end
    
    subgraph "Code_Entity_Space"
        [Grammar_from_json_schema]
        [Grammar_from_ebnf]
        [Grammar_from_regex]
        [Grammar_from_structural_tag]
        [Grammar_from_lark]
        [Grammar_Instance]
    end
    
    subgraph "Tokenizer_Context"
        [HF_Tokenizer]
        [TokenizerInfo_from_huggingface]
        [TokenizerInfo_Instance]
    end
    
    subgraph "Compilation_Pipeline"
        [GrammarCompiler_Instance]
        [CompileGrammar_Method]
        [CompiledGrammar_Instance]
    end
    
    subgraph "Runtime_Matching_Engine"
        [GrammarMatcher_Instance]
        [allocate_token_bitmask]
        [fill_next_token_bitmask]
        [apply_token_bitmask_inplace]
        [accept_token]
    end
    
    [JSON_Schema] --> [Grammar_from_json_schema]
    [EBNF_String] --> [Grammar_from_ebnf]
    [Regex_Pattern] --> [Grammar_from_regex]
    [StructuralTag_Spec] --> [Grammar_from_structural_tag]
    [Lark_Syntax] --> [Grammar_from_lark]
    
    [Grammar_from_json_schema] --> [Grammar_Instance]
    [Grammar_from_ebnf] --> [Grammar_Instance]
    [Grammar_from_regex] --> [Grammar_Instance]
    [Grammar_from_structural_tag] --> [Grammar_Instance]
    [Grammar_from_lark] --> [Grammar_Instance]
    
    [HF_Tokenizer] --> [TokenizerInfo_from_huggingface]
    [TokenizerInfo_from_huggingface] --> [TokenizerInfo_Instance]
    
    [TokenizerInfo_Instance] --> [GrammarCompiler_Instance]
    [Grammar_Instance] --> [CompileGrammar_Method]
    [GrammarCompiler_Instance] --> [CompileGrammar_Method]
    [CompileGrammar_Method] --> [CompiledGrammar_Instance]
    
    [CompiledGrammar_Instance] --> [GrammarMatcher_Instance]
    [GrammarMatcher_Instance] --> [allocate_token_bitmask]
    [allocate_token_bitmask] --> [fill_next_token_bitmask]
    [fill_next_token_bitmask] --> [apply_token_bitmask_inplace]
    [apply_token_bitmask_inplace] --> [accept_token]
    [accept_token] -.->|"loop"| [fill_next_token_bitmask]
```

Sources: [python/xgrammar/__init__.py:1-66]()

## Subsections and Detailed Modules

- [Grammar Definition and Construction](#3.1) — Document the `Grammar` class and its factory methods (`from_ebnf`, `from_json_schema`, `from_regex`, `from_lark`, `from_structural_tag`, `builtin_json_grammar`). Cover grammar combination operations (`union`, `concat`), `StructuralTagItem`, and serialization. For details, see [Grammar Definition and Construction](#3.1).
- [Grammar Compilation](#3.2) — Document the `GrammarCompiler` class, its constructor parameters (`tokenizer_info`, `max_threads`, cache configuration), compilation methods (`compile_grammar`, `compile_json_schema`, `compile_regex`, `compile_structural_tag`), and cache management. For details, see [Grammar Compilation](#3.2).
- [Grammar Matching and Validation](#3.3) — Document the `GrammarMatcher` class and its methods: `accept_token`, `accept_string`, `fill_next_token_bitmask`, `find_jump_forward_string`, `rollback`, `is_terminated`, `is_completed`, `reset`, `fork`, `get_captures`, and `traverse_draft_tree`. For details, see [Grammar Matching and Validation](#3.3).
- [Batch Processing](#3.4) — Document the `BatchGrammarMatcher` class for parallel processing of multiple matchers. Cover `batch_fill_next_token_bitmask`, `batch_accept_token`, `batch_accept_string`, and threading configuration. For details, see [Batch Processing](#3.4).
- [Token Bitmask Operations](#3.5) — Document token bitmask utilities: `allocate_token_bitmask`, `reset_token_bitmask`, `get_bitmask_shape`, `apply_token_bitmask_inplace`, and conversion functions (`bool_mask_to_bitmask`, `bitmask_to_bool_mask`). For details, see [Token Bitmask Operations](#3.5).
- [Tokenizer Integration](#3.6) — Document the `TokenizerInfo` class and its `from_huggingface` factory method. Cover vocabulary handling, special tokens, stop tokens, and metadata management. For details, see [Tokenizer Integration](#3.6).
- [Runtime Configuration and Safeguards](#3.7) — Document the `xgrammar.config` module: `get_max_recursion_depth`, `set_max_recursion_depth`, `max_recursion_depth` context manager, and `get_serialization_version`. For details, see [Runtime Configuration and Safeguards](#3.7).
- [Testing and Development Utilities](#3.8) — Document the `xgrammar.testing` module: `GrammarFunctor` transformations, `_json_schema_to_ebnf`, speculative decoding utilities, and other internal testing functions. For details, see [Testing and Development Utilities](#3.8).

Sources: [python/xgrammar/__init__.py:1-66]()

---

