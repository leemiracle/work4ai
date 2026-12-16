<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · page 3 Programming Interfaces · fetched 2026-11-19 -->

# Programming Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/sentencepieceConfig.cmake.in](cmake/sentencepieceConfig.cmake.in)
- [doc/cpp.md](doc/cpp.md)
- [python/src/sentencepiece/__init__.py](python/src/sentencepiece/__init__.py)
- [python/src/sentencepiece/sentencepiece_pybind.cc](python/src/sentencepiece/sentencepiece_pybind.cc)
- [python/test/sentencepiece_test.py](python/test/sentencepiece_test.py)

</details>



This page provides a high-level overview of the programmatic interfaces available in SentencePiece, enabling developers to integrate tokenization, detokenization, and model training into various software environments. SentencePiece offers three primary interfaces: a native C++ API [doc/cpp.md:1-217](), Python bindings [python/src/sentencepiece/__init__.py:1-188](), and command-line tools [doc/cmake.md:1-142]().

## Interface Overview

Diagram: "Architecture of SentencePiece Programming Interfaces bridging natural language to code"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Text["Raw Text & Corpora"]
        Subwords["Subword Tokens"]
    end

    subgraph "Code_Entity_Space"
        CPP["C++ API\nsentencepiece::SentencePieceProcessor"]
        Python["Python Bindings\nsentencepiece._sentencepiece"]
        CLI["Command Line Tools\nspm_train / spm_encode"]
    end

    NL_Text --> CPP
    NL_Text --> Python
    NL_Text --> CLI
    CPP --> Subwords
    Python --> Subwords
    CLI --> Subwords

    Python -- "Pybind11" --> CPP
    CLI -- "Links" --> CPP
```
Sources: [doc/cpp.md:1-217](), [python/src/sentencepiece/__init__.py:1-188](), [python/src/sentencepiece/sentencepiece_pybind.cc:1-94]()

## 3.1 C++ API

The C++ API is the core implementation underlying all SentencePiece features, providing high-performance text segmentation, normalization, and model training. Key classes include `sentencepiece::SentencePieceProcessor` for tokenization and detokenization [doc/cpp.md:17-89](), `sentencepiece::SentencePieceTrainer` for model training [doc/cpp.md:169-201](), and status handling mechanisms [doc/cpp.md:20-24]().

For detailed documentation of the core C++ API, including `SentencePieceProcessor`, `SentencePieceTrainer`, `SentencePieceNormalizer`, and status handling, see [C++ API](#3.1).

Sources: [doc/cpp.md:1-217]()

## 3.2 Python Bindings

The Python bindings wrap the C++ library via Pybind11 [python/src/sentencepiece/sentencepiece_pybind.cc:1-94](), offering native integration with Python data structures, NumPy arrays, and Protocol Buffers [python/src/sentencepiece/__init__.py:14-42](). They support polymorphic single and batch inputs via dispatch tables [python/src/sentencepiece/__init__.py:56-122](), subword regularization, and offset mappings.

Diagram: "Python Dispatch to C++ Implementation mapping script to code"
```mermaid
graph TD
    subgraph "Python_Space"
        PyAPI["sentencepiece.SentencePieceProcessor"]
        Dispatch["_ENCODE_DISPATCH / _DECODE_DISPATCH\n(python/src/sentencepiece/__init__.py)"]
    end

    subgraph "C++_Binding_Space"
        PyBind["sentencepiece_pybind.cc\n(PyInputStringView & ToPyString)"]
        CPPProc["sentencepiece::SentencePieceProcessor\n(sentencepiece_processor.h)"]
    end

    PyAPI --> Dispatch
    Dispatch --> PyBind
    PyBind --> CPPProc
```
Sources: [python/src/sentencepiece/__init__.py:56-122](), [python/src/sentencepiece/sentencepiece_pybind.cc:1-94]()

For detailed information on the Pybind11 extension, wrapper dispatch tables, return types, NumPy/proto integration, type stubs, and tests, see [Python Bindings](#3.2).

Sources: [python/src/sentencepiece/__init__.py:1-188](), [python/src/sentencepiece/sentencepiece_pybind.cc:1-210]()

## 3.3 Command Line Tools

SentencePiece provides standalone command-line executables such as `spm_train`, `spm_encode`, `spm_decode`, `spm_normalize`, `spm_export_vocab`, `spm_eval`, and `compile_charsmap` [doc/cmake.md:1-142](). These tools are designed for shell-based pipelines, rapid experimentation, and batch processing without writing code, linking directly against the core C++ targets.

For complete usage instructions, flags, and workflow examples for `spm_train`, `spm_encode`, `spm_decode`, `spm_normalize`, `spm_export_vocab`, `spm_eval`, and `compile_charsmap`, see [Command Line Tools](#3.3).

Sources: [doc/cmake.md:1-142]()

---

