<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 10 System Architecture · fetched 2026-11-18 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xgrammar/xgrammar.h](include/xgrammar/xgrammar.h)

</details>



This document provides a high-level architectural overview of XGrammar's system design, explaining how the major components interact to enable efficient grammar-guided generation for LLMs. It covers the layered architecture, data flow from grammar specification to token masking, and the organization of the codebase.

For detailed information about specific aspects of the architecture, see:
- Core component interactions and data flow: [Core Components and Data Flow](#10.1)
- Python-C++ binding architecture: [Python-C++ Architecture](#10.2)
- Internal data structure design: [Key Data Structures](#10.3)
- WebAssembly and JavaScript Bindings: [WebAssembly and JavaScript Bindings](#10.4)

## Five-Layer Architecture

XGrammar is organized into five distinct architectural layers that transform high-level grammar specifications into low-level token constraints for LLM generation.

### High-Level Component Interaction

```mermaid
graph TB
    subgraph Layer1["Layer 1: Grammar Definition"]
        EBNF["EBNF String<br/>Grammar.from_ebnf"]
        JSON["JSON Schema<br/>Grammar.from_json_schema"]
        Regex["Regular Expression<br/>Grammar.from_regex"]
        Lark["Lark Grammar<br/>Grammar.from_lark"]
        StructTag["Structural Tag<br/>Grammar.from_structural_tag"]
        Builtin["Builtin JSON<br/>Grammar.builtin_json_grammar"]
    end
    
    subgraph Layer2["Layer 2: Conversion to EBNF"]
        EBNFParser["EBNFParser<br/>cpp/grammar_parser.h"]
        JSONConv["JSONSchemaToGrammar<br/>cpp/json_schema_converter.h"]
        RegexConv["RegexToEBNF<br/>cpp/regex_converter.h"]
        LarkConv["LarkToGrammar<br/>cpp/lark_converter.h"]
        StructConv["StructuralTagToGrammar<br/>cpp/structural_tag.h"]
    end
    
    subgraph Layer3["Layer 3: Grammar Core"]
        GrammarObj["Grammar::Impl<br/>cpp/grammar.cc"]
        Normalizer["GrammarNormalizer<br/>cpp/grammar_functor.h"]
    end
    
    subgraph Layer4["Layer 4: Compilation"]
        Compiler["GrammarCompiler<br/>include/xgrammar/compiler.h"]
        CompiledGrammar["CompiledGrammar<br/>include/xgrammar/compiler.h"]
        TokenizerInfo["TokenizerInfo<br/>include/xgrammar/tokenizer_info.h"]
    end
    
    subgraph Layer5["Layer 5: Matching & Masking"]
        Matcher["GrammarMatcher<br/>include/xgrammar/matcher.h"]
        TokenMask["Token Bitmask<br/>DLTensor"]
    end
    
    EBNF --> EBNFParser
    JSON --> JSONConv
    Regex --> RegexConv
    Lark --> LarkConv
    StructTag --> StructConv
    Builtin --> GrammarObj
    
    EBNFParser --> GrammarObj
    JSONConv --> GrammarObj
    RegexConv --> EBNFParser
    LarkConv --> GrammarObj
    StructConv --> GrammarObj
    
    GrammarObj --> Normalizer
    Normalizer --> GrammarObj
    
    GrammarObj --> Compiler
    TokenizerInfo --> Compiler
    Compiler --> CompiledGrammar
    
    CompiledGrammar --> Matcher
    Matcher --> TokenMask
```

**Sources:** `[python/xgrammar/grammar.py:158-168]()`, `[python/xgrammar/compiler.py:19-29]()`, `[include/xgrammar/compiler.h:28-48]()`, `[include/xgrammar/grammar.h:37-82]()`, `[include/xgrammar/tokenizer_info.h:1-15]()`, `[include/xgrammar/matcher.h:1-30]()`

### Layer 1: Grammar Definition
The Grammar Definition layer provides multiple input formats for specifying output constraints. These are exposed through factory methods in the Python API `[python/xgrammar/grammar.py:158-228]()` and handled by C++ factory functions.

| Input Format | Implementation | Primary Use Case |
|-------------|----------------|------------------|
| EBNF | `Grammar.from_ebnf` | Direct BNF grammar specification |
| JSON Schema | `Grammar.from_json_schema` | Structured JSON output, Pydantic models |
| Regex | `Grammar.from_regex` | Pattern-based string matching |
| Lark | `Grammar.from_lark` | Lark-dialect grammar support |
| Structural Tag | `Grammar.from_structural_tag` | Tool calling, mixed text/structured output |
| Builtin JSON | `Grammar.builtin_json_grammar` | Optimized standard JSON format |

**Sources:** `[python/xgrammar/grammar.py:181-228]()`, `[python/xgrammar/compiler.py:143-185]()`

### Layer 2: Conversion to EBNF
All non-EBNF input formats are converted to EBNF or the internal `Grammar` AST. The conversion logic resides in the C++ core to ensure high performance and consistency across different language bindings. For example, `Grammar.from_json_schema` `[python/xgrammar/grammar.py:230-247]()` internally uses `_convert_schema_to_str` `[python/xgrammar/grammar.py:76-115]()` to pass the schema string to the C++ backend, where `JSONSchemaToGrammar` `[cpp/tvm_ffi/tvm_ffi.cc:22-22]()` handles the conversion. Similarly, `Grammar.from_regex` `[python/xgrammar/grammar.py:270-280]()` leverages `RegexToEBNF` `[cpp/tvm_ffi/tvm_ffi.cc:23-23]()`. Lark grammars are processed by `LarkToGrammar` `[cpp/tvm_ffi/tvm_ffi.cc:22-22]()` (implicitly via `Grammar::FromLark` `[tests/cpp/test_lark_converter.cc:12-19]()`).

**Sources:** `[python/xgrammar/grammar.py:76-115]()`, `[python/xgrammar/grammar.py:230-280]()`, `[cpp/tvm_ffi/tvm_ffi.cc:22-23]()`, `[tests/cpp/test_lark_converter.cc:12-19]()`

### Layer 3: Grammar Core
The Grammar Core manages the internal representation and optimization of grammars.
- **Grammar Object**: The `Grammar` class `[python/xgrammar/grammar.py:158-168]()` in Python wraps a C++ `xgrammar::Grammar` object `[include/xgrammar/grammar.h:37-82]()`. This object stores rules and finite state machines (FSMs) in a CSR-style storage format.
- **Normalization**: The `GrammarCompiler` `[python/xgrammar/compiler.py:100-105]()` applies various optimization passes, including normalization, to simplify the grammar structure.
- **Composition**: The `Grammar` class supports grammar combination through `union` `[python/xgrammar/grammar.py:400-413]()` and `concat` `[python/xgrammar/grammar.py:415-428]()` operations.

**Sources:** `[python/xgrammar/grammar.py:158-168]()`, `[python/xgrammar/grammar.py:400-428]()`, `[python/xgrammar/compiler.py:100-105]()`, `[include/xgrammar/grammar.h:37-82]()`

### Layer 4: Compilation
The Compilation layer combines grammars with `TokenizerInfo` to produce optimized `CompiledGrammar` objects.
- **GrammarCompiler**: The `GrammarCompiler` class `[python/xgrammar/compiler.py:100-105]()` manages the compilation process, parallelization via `max_threads` `[python/xgrammar/compiler.py:123-123]()`, and caching `[python/xgrammar/compiler.py:124-124]()`. It exposes methods like `compile_json_schema` `[python/xgrammar/compiler.py:143-185]()` and `compile_grammar` `[include/xgrammar/compiler.h:98-103]()`.
- **CompiledGrammar**: The `CompiledGrammar` object `[python/xgrammar/compiler.py:19-29]()` stores precomputed token masks and optimized FSMs associated with a specific tokenizer. It can be serialized and deserialized `[python/xgrammar/compiler.py:45-97]()`.
- **TokenizerInfo**: The `TokenizerInfo` class `[python/xgrammar/tokenizer_info.py:1-15]()` holds vocabulary data and metadata for the compiler.

**Sources:** `[python/xgrammar/compiler.py:19-29]()`, `[python/xgrammar/compiler.py:45-97]()`, `[python/xgrammar/compiler.py:100-105]()`, `[python/xgrammar/compiler.py:123-124]()`, `[python/xgrammar/compiler.py:143-185]()`, `[include/xgrammar/compiler.h:98-103]()`

### Layer 5: Matching & Masking
The Matching & Masking layer performs runtime grammar matching and token constraint application.
- **GrammarMatcher**: The `GrammarMatcher` class `[include/xgrammar/matcher.h:1-30]()` is a stateful matcher managing parsing state through methods like `AcceptToken` and `FillNextTokenBitmask`.
- **Earley Parser**: The core matching logic uses an Earley parser implementation to handle context-free grammars efficiently.
- **Hardware Acceleration**: Bitmasks are typically returned as `DLTensor` objects for efficient application in inference backends.

**Sources:** `[include/xgrammar/matcher.h:1-30]()`

## Core Data Flow

The following diagram shows the complete data flow through XGrammar from grammar specification to constrained LLM output:

```mermaid
graph TB
    User["User Input<br/>EBNF/JSON/Regex"] --> Grammar["Grammar Object<br/>xgrammar.Grammar"]
    Tokenizer["Tokenizer<br/>xgrammar.TokenizerInfo"] --> Compiler["GrammarCompiler<br/>xgrammar.GrammarCompiler"]
    Grammar --> Compiler
    
    Compiler --> CompiledGrammar["CompiledGrammar<br/>xgrammar.CompiledGrammar"]
    
    CompiledGrammar --> Matcher["GrammarMatcher<br/>xgrammar.GrammarMatcher"]
    
    Matcher --> FillBitmask["fill_next_token_bitmask"]
    FillBitmask --> Bitmask["Token Bitmask<br/>DLTensor"]
    
    Bitmask --> ApplyMask["apply_token_bitmask_inplace"]
    
    Token["Sampled Token ID"] --> AcceptToken["accept_token"]
    AcceptToken --> Matcher
```

**Sources:** `[python/xgrammar/grammar.py:158-168]()`, `[python/xgrammar/tokenizer_info.py:1-15]()`, `[python/xgrammar/compiler.py:100-105]()`, `[python/xgrammar/compiler.py:19-29]()`, `[python/xgrammar/matcher.py:19-29]()`, `[python/xgrammar/matcher.py:100-100]()`, `[python/xgrammar/token_bitmask.py:10-10]()`, `[python/xgrammar/matcher.py:116-116]()`

## Python-C++ Architecture

XGrammar uses a three-layer architecture to separate the user-facing Python API from the high-performance C++ core, utilizing the `apache-tvm-ffi` bridge.

```mermaid
graph TD
    subgraph PythonLayer["Python User API"]
        XGRObject_py["XGRObject (python/xgrammar/base.py)"]
        Grammar_py["Grammar (python/xgrammar/grammar.py)"]
        Compiler_py["GrammarCompiler (python/xgrammar/compiler.py)"]
        Matcher_py["GrammarMatcher (python/xgrammar/matcher.py)"]
        TokenizerInfo_py["TokenizerInfo (python/xgrammar/tokenizer_info.py)"]
    end

    subgraph TVMFFIBridge["TVM-FFI Bridge (cpp/tvm_ffi/tvm_ffi.cc)"]
        TVMFFI_Module["tvm::ffi::Module"]
        XGRObject_ffi["XGRObject (tvm_ffi.cc)"]
        GrammarObj_ffi["GrammarObj (tvm_ffi.cc)"]
        CompiledGrammarObj_ffi["CompiledGrammarObj (tvm_ffi.cc)"]
        TokenizerInfoObj_ffi["TokenizerInfoObj (tvm_ffi.cc)"]
        DLTensor_ffi["DLTensor Conversions"]
    end

    subgraph CppCore["C++ Core (include/xgrammar/, cpp/)"]
        XGRObject_cpp["xgrammar::XGRObject (include/xgrammar/object.h)"]
        Grammar_cpp["xgrammar::Grammar (include/xgrammar/grammar.h)"]
        Grammar_Impl_cpp["xgrammar::Grammar::Impl (cpp/grammar.cc)"]
        CompiledGrammar_cpp["xgrammar::CompiledGrammar (include/xgrammar/compiler.h)"]
        CompiledGrammar_Impl_cpp["xgrammar::CompiledGrammar::Impl (cpp/compiler.cc)"]
        TokenizerInfo_cpp["xgrammar::TokenizerInfo (include/xgrammar/tokenizer_info.h)"]
        TokenizerInfo_Impl_cpp["xgrammar::TokenizerInfo::Impl (cpp/tokenizer_info.cc)"]
        PImpl_Macro["XGRAMMAR_DEFINE_PIMPL_METHODS"]
    end

    Grammar_py -- "_handle" --> GrammarObj_ffi
    Compiler_py -- "_handle" --> CompiledGrammarObj_ffi
    TokenizerInfo_py -- "_handle" --> TokenizerInfoObj_ffi
    Matcher_py -- "_handle" --> CompiledGrammarObj_ffi

    XGRObject_py -- "Inherits" --> XGRObject_ffi
    XGRObject_ffi -- "Wraps" --> XGRObject_cpp

    GrammarObj_ffi -- "Wraps" --> Grammar_cpp
    CompiledGrammarObj_ffi -- "Wraps" --> CompiledGrammar_cpp
    TokenizerInfoObj_ffi -- "Wraps" --> TokenizerInfo_cpp

    Grammar_cpp -- "PImpl Pattern" --> Grammar_Impl_cpp
    CompiledGrammar_cpp -- "PImpl Pattern" --> CompiledGrammar_Impl_cpp
    TokenizerInfo_cpp -- "PImpl Pattern" --> TokenizerInfo_Impl_cpp
    PImpl_Macro -- "Generates PImpl boilerplate" --> Grammar_cpp
    PImpl_Macro -- "Generates PImpl boilerplate" --> CompiledGrammar_cpp
    PImpl_Macro -- "Generates PImpl boilerplate" --> TokenizerInfo_cpp

    TVMFFI_Module -- "Registers classes/methods" --> GrammarObj_ffi
    TVMFFI_Module -- "Registers classes/methods" --> CompiledGrammarObj_ffi
    TVMFFI_Module -- "Registers classes/methods" --> TokenizerInfoObj_ffi
    TVMFFI_Module -- "Registers classes/methods" --> DLTensor_ffi
```

**Sources:** `[python/xgrammar/base.py:9-10]()`, `[python/xgrammar/grammar.py:9-10]()`, `[python/xgrammar/compiler.py:7-7]()`, `[cpp/tvm_ffi/tvm_ffi.cc:31-33]()`, `[cpp/tvm_ffi/tvm_ffi.cc:136-175]()`, `[cpp/tvm_ffi/tvm_ffi.cc:200-201]()`, `[include/xgrammar/object.h:28-47]()`, `[include/xgrammar/grammar.h:37-82]()`, `[include/xgrammar/compiler.h:28-48]()`, `[include/xgrammar/tokenizer_info.h:1-15]()`

### Key Implementation Patterns
- **TVM-FFI Bridge**: XGrammar leverages `apache-tvm-ffi` `[cpp/tvm_ffi/tvm_ffi.cc:8-12]()` for efficient and robust type conversion between Python and C++. This includes handling `DLTensor` objects for token bitmasks `[cpp/tvm_ffi/tvm_ffi.cc:7-7]()`. The `_core` object in Python `[python/xgrammar/base.py:9-9]()` is the entry point to the C++ functions exposed via TVM-FFI.
- **XGRObject Base**: The Python `XGRObject` `[python/xgrammar/base.py:9-9]()` serves as the base class for all XGrammar objects that wrap C++ counterparts. It manages the lifecycle of the underlying C++ object handle (`_handle`) `[python/xgrammar/grammar.py:29-29]()`, ensuring proper memory management.
- **PImpl Pattern**: C++ classes like `xgrammar::Grammar` `[include/xgrammar/grammar.h:37-82]()` and `xgrammar::CompiledGrammar` `[include/xgrammar/compiler.h:28-48]()` utilize the Pointer to Implementation (PImpl) pattern. This is facilitated by the `XGRAMMAR_DEFINE_PIMPL_METHODS` macro `[include/xgrammar/compiler.h:47-47]()`, which hides implementation details (e.g., `Grammar::Impl`) and maintains a stable Application Binary Interface (ABI).
- **Serialization**: Both `Grammar` and `CompiledGrammar` support JSON serialization for persistence. For instance, `CompiledGrammar.serialize_json` `[python/xgrammar/compiler.py:45-60]()` and `CompiledGrammar.deserialize_json` `[python/xgrammar/compiler.py:62-97]()` handle the conversion to and from JSON strings.

**Sources:** `[python/xgrammar/base.py:9-9]()`, `[python/xgrammar/grammar.py:29-29]()`, `[python/xgrammar/compiler.py:45-97]()`, `[cpp/tvm_ffi/tvm_ffi.cc:7-12]()`, `[include/xgrammar/compiler.h:47-47]()`, `[include/xgrammar/grammar.h:37-82]()`, `[include/xgrammar/compiler.h:28-48]()`

## Platform Support and Deployment

XGrammar is designed for portability across diverse environments:

- **Native C++**: The core logic is implemented in C++17 for high performance.
- **Python**: High-level bindings `[python/xgrammar/grammar.py:1-11]()` are provided for integration with PyTorch and HuggingFace ecosystems.
- **WebAssembly**: XGrammar can be compiled to WebAssembly via Emscripten for browser and Node.js environments.
- **Swift Support**: Swift Package Manager support is available for macOS and iOS integration.

For detailed information on these layers, see the child pages:
- [Core Components and Data Flow](#10.1)
- [Python-C++ Architecture](#10.2)
- [Key Data Structures](#10.3)
- [WebAssembly and JavaScript Bindings](#10.4)

---

