<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/auto_character_coverage.md](doc/auto_character_coverage.md)
- [doc/sparse_l1_unigram.md](doc/sparse_l1_unigram.md)
- [src/sentencepiece_processor.cc](src/sentencepiece_processor.cc)
- [src/sentencepiece_processor.h](src/sentencepiece_processor.h)
- [src/sentencepiece_processor_test.cc](src/sentencepiece_processor_test.cc)

</details>



SentencePiece is an unsupervised text tokenizer and detokenizer designed for neural network-based text generation systems where the vocabulary size is fixed prior to model training [README.md:13-13](). It implements subword units—including Byte-Pair-Encoding (BPE) and the unigram language model—with the ability to train directly from raw sentences [README.md:15-16](). By treating input text as a raw sequence of Unicode characters, SentencePiece provides a language-independent pipeline that eliminates the need for language-specific pre- or post-processing [README.md:15-16]().

For installation, quick start guides, and repository layout, see [Getting Started](#1.1). For details on repository directories and data assets, see [Repository Layout and Data Assets](#1.2).

Sources: [README.md:13-16]()

## Core Concepts and Features

SentencePiece addresses open-vocabulary challenges in neural text processing by operating directly on Unicode codepoints and utilizing a fixed vocabulary. The architecture bridges high-level text operations with underlying C++ classes (`sentencepiece::SentencePieceProcessor`, `sentencepiece::ModelInterface`, etc.).

### Diagram: SentencePiece Core Architecture Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        SentencePieceProcessor["sentencepiece::SentencePieceProcessor"]
        SentencePieceTrainer["sentencepiece::SentencePieceTrainer"]
        ModelInterface["sentencepiece::ModelInterface"]
        UnigramModel["sentencepiece::UnigramModel"]
        BPEModel["sentencepiece::BPEModel"]
        CharModel["sentencepiece::CharModel"]
        WordModel["sentencepiece::WordModel"]
    end
    
    subgraph "Natural Language Space"
        Tokenize["Text Tokenization"]
        Train["Model Training"]
        Segment["Subword Segmentation"]
    end

    Segment --> ModelInterface
    ModelInterface --> UnigramModel
    ModelInterface --> BPEModel
    ModelInterface --> CharModel
    ModelInterface --> WordModel
    
    Tokenize --> SentencePieceProcessor
    Train --> SentencePieceTrainer
    SentencePieceProcessor --> ModelInterface
    SentencePieceTrainer --> ModelInterface
```
Sources: [README.md:13-16](), [src/sentencepiece_processor.h:140-193]()

## Processing Pipeline

The text processing pipeline normalizes input text, segments it via model encoders (`SentencePieceProcessor::Encode`), and maps tokens to IDs using the underlying configuration (`sentencepiece::ModelProto`).

### Diagram: Processing Pipeline Code Entities
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        RawText["Raw Text String"]
        TokenIDs["Vocabulary IDs"]
    end
    
    subgraph "Code Entity Space"
        Normalizer["sentencepiece::normalizer::Normalizer"]
        Encoder["SentencePieceProcessor::Encode"]
        Decoder["SentencePieceProcessor::Decode"]
        ModelProto["sentencepiece::ModelProto"]
    end
    
    RawText --> Normalizer
    Normalizer --> Encoder
    Encoder --> TokenIDs
    
    TokenIDs --> Decoder
    Decoder --> RawText
    ModelProto --> Normalizer
    ModelProto --> Encoder
    ModelProto --> Decoder
```
Sources: [README.md:15-16](), [src/sentencepiece_processor.cc:113-169]()

## Whitespace Handling

Traditional tokenizers discard whitespace information, complicating detokenization. SentencePiece treats whitespace as a basic symbol by escaping spaces with the meta-symbol `▁` (U+2581) [README.md:70-78](). This design ensures that detokenization is a straightforward, lossless string join operation [README.md:70-78]().

Sources: [README.md:70-78]()

## Supported Algorithms

SentencePiece supports multiple model types configurable via command-line parameters or builder specifications:

| Algorithm | Description | Command-line Parameter |
|-----------|-------------|------------------------|
| **Unigram** | Language model based segmentation (default) [doc/sparse_l1_unigram.md:3-3]() | `--model_type=unigram` |
| **BPE** | Byte-Pair Encoding [README.md:16-16]() | `--model_type=bpe` |
| **Character** | Character-level tokenization | `--model_type=char` |
| **Word** | Word-level tokenization | `--model_type=word` |

Sources: [README.md:15-16](), [doc/sparse_l1_unigram.md:3-3]()

## Subword Regularization

To improve model robustness against noise and spelling variations, SentencePiece supports on-the-fly subword sampling during training and encoding [README.md:83-94](). This includes subword regularization for Unigram models and BPE-dropout for BPE models [README.md:83-94]().

Sources: [README.md:83-94]()

## Programming Interfaces

SentencePiece provides multiple integration surfaces, including a high-performance C++ API (`SentencePieceProcessor`, `SentencePieceTrainer`), pybind11-based Python bindings, and command-line utilities [README.md:21-65](), [src/sentencepiece_processor.h:140-193]().

Sources: [README.md:21-65](), [src/sentencepiece_processor.h:140-193]()

## Child Pages

- [Getting Started](#1.1) — Installation procedures (pip, source builds), quick start examples for training and encoding, and repository directory layout.
- [Repository Layout and Data Assets](#1.2) — Directory structure map (`src`, `python`, `lite`, `data`, `doc`, `benchmark`, `third_party`) and the role of normalization TSVs, precompiled charsmaps, and test models.

---

