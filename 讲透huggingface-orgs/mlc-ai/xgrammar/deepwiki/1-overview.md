<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Package.swift](Package.swift)
- [README.md](README.md)
- [docs/defining_structures/json_generation.md](docs/defining_structures/json_generation.md)
- [docs/index.rst](docs/index.rst)
- [docs/start/constrained_decoding.md](docs/start/constrained_decoding.md)
- [docs/start/quick_start.md](docs/start/quick_start.md)
- [docs/using_xgrammar/engine_integration.md](docs/using_xgrammar/engine_integration.md)
- [include/module.modulemap](include/module.modulemap)

</details>



XGrammar is an open-source library designed for efficient, flexible, and portable structured generation for Large Language Models (LLMs) [README.md:36-37](). The project's core mission is to bring zero-overhead structured generation everywhere across diverse hardware, platforms, and inference engines [README.md:42-48](), [docs/index.rst:4-5](). 

This page provides a high-level overview of XGrammar's architecture, key features, and integration ecosystem. For detailed installation steps, refer to [Installation and Setup](#1.1). For hands-on usage examples, see the [Quick Start Guide](#1.2).

Sources: [README.md:36-48](), [docs/index.rst:4-5]()

## What is Structured Generation?

Structured generation forces LLM outputs to adhere strictly to a predefined format or schema (such as JSON, regular expressions, or custom context-free grammars) [README.md:38](). Without structural constraints, LLMs can produce malformed syntax or semantically invalid outputs. XGrammar implements **constrained decoding** to intercept token generation logits and mask out invalid tokens, guaranteeing 100% structural correctness [README.md:36-39](), [docs/start/constrained_decoding.md:3-5]().

Diagram: Structured Generation Pipeline Mapping

```mermaid
graph LR
    GrammarSpec["GrammarSpecification<br/>(xgrammar.Grammar)"]
    Compiler["GrammarCompiler<br/>(cpp/compiler/compiler.cc)"]
    CompiledObj["CompiledGrammar<br/>(cpp/grammar/grammar.h)"]
    Matcher["GrammarMatcher<br/>(cpp/grammar/grammar_matcher.cc)"]
    Logits["LLMRawLogits<br/>(float tensor)"]
    Bitmask["TokenBitmask<br/>(allocate_token_bitmask)"]
    Output["StructuredOutput<br/>(100% Valid)"]
    
    GrammarSpec --> Compiler
    Compiler --> CompiledObj
    CompiledObj --> Matcher
    Logits --> Matcher
    Matcher --> Bitmask
    Bitmask --> Logits
    Logits --> Output
    Output -.-> Matcher
```

Sources: [README.md:36-39](), [docs/start/constrained_decoding.md:26-30]()

## Problems XGrammar Solves

XGrammar addresses three main limitations in existing structured generation solutions:

1. **Correctness**: Eliminates syntax errors and schema deviations through token-level constrained decoding [README.md:36-39]().
2. **Performance**: Minimizes serving latency via multi-level caching, precomputed token bitmasks, and hardware-accelerated logits manipulation [README.md:40-41]().
3. **Portability**: Unifies deployment across operating systems (Linux, macOS, Windows), hardware backends (CPU, NVIDIA GPU, AMD GPU, Apple Silicon), and host languages (Python, C++, JavaScript, Swift) [README.md:42-45](), [Package.swift:14-16]().

Sources: [README.md:36-47](), [Package.swift:14-16]()

## Key Features

### 100% Structural Correctness

XGrammar maintains precise state machines during generation to compute valid token sets dynamically, preventing the model from deviating from the target grammar [README.md:38-39](), [docs/start/constrained_decoding.md:13]().

Sources: [README.md:36-39](), [docs/start/constrained_decoding.md:13]()

### Near-Zero Overhead Performance

Through efficient C++ implementations, precomputed finite state machines (`CompactFSM`), and CPU-GPU overlap pipelines, XGrammar achieves near-zero overhead during JSON generation [README.md:40-41](), [docs/using_xgrammar/engine_integration.md:38-42]().

Sources: [README.md:40-41](), [docs/using_xgrammar/engine_integration.md:38-42]()

### Universal Deployment

XGrammar is built for cross-platform integration, supporting multiple languages and inference frameworks [README.md:42-48]().

Sources: [README.md:42-48]()

### Multiple Input Formats

XGrammar normalizes multiple input specifications into an internal representation (`Grammar`), supporting EBNF, JSON Schema, Regular Expressions, Lark grammars, and Structural Tags [README.md:38](), [docs/start/quick_start.md:6-15]().

Sources: [README.md:38](), [docs/start/quick_start.md:6-15]()

## System Architecture Overview

XGrammar separates its pipeline into distinct layers, handling parsing, compilation, and runtime token matching using a high-performance C++ core bridged via foreign function interfaces [Package.swift:1-12]().

Diagram: Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph Layer1["Grammar Definition Layer"]
        Inputs["InputParsing<br/>(Grammar::from_ebnf / from_json_schema)"]
    end
    
    subgraph Layer2["Conversion Layer"]
        Converters["FormatConverters<br/>(cpp/grammar/json_schema_converter.cc)"]
    end
    
    subgraph Layer3["Grammar Core"]
        GrammarClass["GrammarClass<br/>(cpp/grammar/grammar.cc)"]
    end
    
    subgraph Layer4["Compilation Layer"]
        Compiler["GrammarCompiler<br/>(cpp/compiler/compiler.cc)"]
        Compiled["CompiledGrammar<br/>(cpp/grammar/compiled_grammar.cc)"]
    end
    
    subgraph Layer5["Matching Layer"]
        Matcher["GrammarMatcher<br/>(cpp/grammar/grammar_matcher.cc)"]
        BitmaskFn["apply_token_bitmask_inplace<br/>(cpp/support/bitmask.cc)"]
    end
    
    Inputs --> Converters
    Converters --> GrammarClass
    GrammarClass --> Compiler
    Compiler --> Compiled
    Compiled --> Matcher
    Matcher --> BitmaskFn
```

Sources: [include/module.modulemap:1-4](), [Package.swift:1-12]()

Diagram: Execution and Runtime Code Entity Mapping

```mermaid
graph LR
    TokenInput["TokenInput<br/>(tokenizer.decode)"]
    MatcherEngine["GrammarMatcher<br/>(cpp/grammar/grammar_matcher.cc)"]
    BitmaskGen["FillNextTokenBitmask<br/>(cpp/grammar/grammar_matcher.cc)"]
    LogitsMod["ApplyTokenBitmaskInplace<br/>(cpp/support/bitmask.cc)"]
    Sampler["TokenSampler<br/>(model.generate)"]

    TokenInput --> MatcherEngine
    MatcherEngine --> BitmaskGen
    BitmaskGen --> LogitsMod
    LogitsMod --> Sampler
    Sampler -.-> TokenInput
```

Sources: [docs/using_xgrammar/engine_integration.md:46-63]()

## Integration with LLM Inference Engines

XGrammar serves as the default structured generation backend for major open-source inference frameworks [README.md:48]().

| Inference Engine | Ecosystem | Integration Status |
|------------------|-----------|--------------------|
| **vLLM** | UC Berkeley / vLLM Project | Official Integration [README.md:28]() |
| **SGLang** | LMSys | Official Integration [README.md:30]() |
| **TensorRT-LLM** | NVIDIA | Official Integration [README.md:27]() |
| **MLC-LLM** | MLC Community | Official Integration [README.md:31]() |
| **OpenVINO GenAI** | Intel | Official Integration [README.md:25]() |
| **Modular MAX** | Modular | Official Integration [README.md:26]() |
| **Mirai (Uzu)** | Mirai | Official Integration [README.md:24]() |

Sources: [README.md:23-32](), [README.md:48]()

## Getting Started

To begin working with XGrammar:
- For detailed installation instructions via pip, conda, and from source, platform-specific setup, and verification steps, see [Installation and Setup](#1.1).
- For a rapid introduction with practical examples showing how to define grammars, compile them, and perform constrained generation using HuggingFace models, see the [Quick Start Guide](#1.2).

Sources: [README.md:52-69](), [docs/index.rst:11-12]()

---

