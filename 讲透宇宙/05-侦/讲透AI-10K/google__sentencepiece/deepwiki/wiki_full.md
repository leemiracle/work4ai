# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [benchmark/setup_env.sh](benchmark/setup_env.sh)
- [doc/auto_character_coverage.md](doc/auto_character_coverage.md)
- [doc/sparse_l1_unigram.md](doc/sparse_l1_unigram.md)
- [python/README.md](python/README.md)
- [python/pyproject.toml](python/pyproject.toml)

</details>



## Purpose and Scope

This document provides installation instructions, quick-start tutorials for both Python and the Command Line Interface (CLI), and an overview of the repository layout for SentencePiece. It bridges high-level user workflows with the underlying C++ code entities and build artifacts.

Sources: [README.md:1-16](), [python/README.md:1-6]()

---

## Installation

SentencePiece can be installed via pre-built Python packages (`pip`), or compiled from source using **CMake** or **Bazel**.

### Python Package (`pip`)

For standard environments (Linux x86_64/aarch64, macOS, Windows x64/arm64), install the Python bindings directly from PyPI [python/README.md:7-13]():

```bash
pip install sentencepiece
```

Optional dependencies such as NumPy and Protobuf can be managed via optional requirement groups defined in `python/pyproject.toml:41-44` (`pip install sentencepiece[numpy,protobuf,test]`).

Sources: [README.md:23-27](), [python/README.md:7-13](), [python/pyproject.toml:41-44]()

### Building from Source (CMake)

To build the core C++ libraries and command-line tools using **CMake** (v3.14+ required), run:

```bash
git clone https://github.com/google/sentencepiece.git
cd sentencepiece
cmake -B build
cmake --build build --config Release --parallel $(nproc)
sudo cmake --build build --target install
```

Sources: [benchmark/setup_env.sh:27-36]()

### Building with Bazel

SentencePiece supports Bzlmod via Bazel 7+. To build all targets, libraries, and binaries:

```bash
bazel build //...
```

Sources: [.gitignore:55-56]()

---

## Quick Start Examples

### Python Quick Start

The Python wrapper exposes `sentencepiece.SentencePieceTrainer` for training and `sentencepiece.SentencePieceProcessor` for encoding/decoding [python/README.md:17-27]().

```python
import sentencepiece as spm

# 1. Train a model directly from raw text
spm.SentencePieceTrainer.train(
    input='data/botchan.txt', 
    model_prefix='m', 
    vocab_size=1000
)

# 2. Load the trained model
sp = spm.SentencePieceProcessor(model_file='m.model')

# 3. Encode text into subword pieces or IDs
text = "I saw a girl with a telescope."
pieces = sp.encode(text, return_type=str)
ids = sp.encode(text, return_type=int)

print(f"Pieces: {pieces}")
print(f"IDs:    {ids}")

# 4. Lossless decoding
print(sp.decode(ids))
```

Sources: [README.md:33-65](), [python/README.md:31-182]()

### Command Line Interface (CLI) Quick Start

The compiled binaries (`spm_train`, `spm_encode`, `spm_decode`) provide direct shell access to core engine logic [.gitignore:16-22]():

```bash
# 1. Train model
spm_train --input=data/botchan.txt --model_prefix=m --vocab_size=1000

# 2. Encode to IDs
echo "I saw a girl with a telescope." | spm_encode --model=m.model --output_format=id

# 3. Decode IDs back to raw text
echo "9 459 11 939 44 11 4 142 82 8 28 21 132 6" | spm_decode --model=m.model --input_format=id
```

Sources: [.gitignore:16-22]()

---

## Repository Layout

The source tree is organized into core runtime libraries, python bindings, test suites, and third-party dependencies:

```
sentencepiece/
├── src/                  # Core C++ implementation (processors, trainers, models)
├── python/               # Pybind11 Python bindings and wrapper package
├── data/                 # Sample corpora (e.g., botchan.txt) and normalizer TSVs
├── doc/                  # Detailed documentation and markdown guides
├── benchmark/            # Performance benchmarking scripts
└── third_party/          # Bundled dependencies (abseil-cpp, protobuf, etc.)
```

Sources: [README.md:39](), [python/pyproject.toml:52-53](), [.gitignore:1-58]()

---

## Architectural Mapping: User Concepts to Code Entities

The following diagrams bridge natural language workflows and concepts to their precise C++ and Python code counterparts within the codebase.

Title: "System Concept to Code Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TrainConcept["Model Training"]
        EncodeConcept["Text Tokenization"]
        DecodeConcept["Text Detokenization"]
        NormalizeConcept["Unicode Normalization"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TrainerClass["sentencepiece::TrainerInterface / SentencePieceTrainer"]
        ProcessorClass["sentencepiece::SentencePieceProcessor"]
        CliTrain["spm_train (.cc)"]
        CliEncode["spm_encode (.cc)"]
        NormalizerClass["sentencepiece::Normalizer"]
    end

    TrainConcept -->|implemented by| TrainerClass
    TrainConcept -->|invoked via CLI| CliTrain
    EncodeConcept -->|implemented by| ProcessorClass
    EncodeConcept -->|invoked via CLI| CliEncode
    DecodeConcept -->|implemented by| ProcessorClass
    NormalizeConcept -->|implemented by| NormalizerClass
```

Sources: [README.md:38-45](), [python/README.md:17-21](), [.gitignore:16-22]()

Title: "Build and Distribution Pipeline"
```mermaid
graph TD
    subgraph SourceArtifacts ["Source Artifacts"]
        CMakeList["CMakeLists.txt"]
        BazelModule["MODULE.bazel & BUILD"]
        PyProject["python/pyproject.toml"]
    end

    subgraph BuildEngines ["Build Engines"]
        CMakeEngine["CMake Build System"]
        BazelEngine["Bazel Build System"]
        SetuptoolsEngine["setuptools / cibuildwheel"]
    end

    subgraph OutputBinaries ["Output Binaries & Libraries"]
        LibCore["libsentencepiece.so"]
        LibTrain["libsentencepiece_train.so"]
        Tools["spm_train / spm_encode / spm_decode"]
        PythonWheel["sentencepiece Wheel (.whl)"]
    end

    CMakeList -->|configures| CMakeEngine
    BazelModule -->|configures| BazelEngine
    PyProject -->|configures| SetuptoolsEngine

    CMakeEngine --> LibCore
    CMakeEngine --> LibTrain
    CMakeEngine --> Tools
    
    BazelEngine --> LibCore
    BazelEngine --> Tools

    SetuptoolsEngine --> PythonWheel
```

Sources: [python/pyproject.toml:1-7](), [benchmark/setup_env.sh:27-36]()

---

# Page: Repository Layout and Data Assets

# Repository Layout and Data Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [data/Scripts.txt](data/Scripts.txt)
- [data/botchan.txt](data/botchan.txt)
- [data/nfc_cf.tsv](data/nfc_cf.tsv)
- [data/nfd_cf.tsv](data/nfd_cf.tsv)
- [data/nfkc.bin](data/nfkc.bin)
- [data/nfkc_cf.bin](data/nfkc_cf.bin)
- [data/nfkd.tsv](data/nfkd.tsv)
- [data/nfkd_cf.tsv](data/nfkd_cf.tsv)
- [data/nmt_nfkc.bin](data/nmt_nfkc.bin)
- [data/nmt_nfkc_cf.bin](data/nmt_nfkc_cf.bin)
- [data/wagahaiwa_nekodearu.txt](data/wagahaiwa_nekodearu.txt)
- [third_party/libsais/libsais.h](third_party/libsais/libsais.h)

</details>



This page maps the directory layout of the SentencePiece repository and details the role of its core data assets, precompiled charsmaps, test corpora, and embedded third-party libraries. Understanding this layout is essential for navigating the codebase, modifying normalization routines, or building bindings.

---

## 1. Directory Structure Overview

The repository is organized into clear functional boundaries separating the C++ core implementation, Python wrappers, test assets, documentation, and vendored third-party dependencies.

```mermaid
graph TD
    Root["SentencePiece Repository Root"] --> Src["src/ (C++ Core Engine)"]
    Root --> Python["python/ (Pybind11 & Python Packaging)"]
    Root --> Data["data/ (Normalization TSVs & Test Corpora)"]
    Root --> Doc["doc/ (Markdown & Guides)"]
    Root --> Benchmark["benchmark/ (Performance Scripts)"]
    Root --> ThirdParty["third_party/ (Vendored Dependencies)"]

    Src --> SubSrc["SentencePieceProcessor, TrainerInterface, Normalizer"]
    Python --> SubPython["sentencepiece wrapper, setup.py, pybind11"]
    Data --> SubData["nfkc.tsv, nfkc.bin, botchan.txt"]
    ThirdParty --> SubTP["darts_clone, libsais"]
```
Sources: [third_party/darts_clone/darts.h:1](), [third_party/libsais/libsais.h:1]().

### Core Directories
* **`src/`**: Contains the complete C++ implementation of SentencePiece, including tokenization engines, training pipelines (`TrainerInterface`), model specifications (`sentencepiece_model.proto`), and the normalization engine.
* **`python/`**: Houses the Pybind11 C++ extension module source (`sentencepiece_python.cc`), high-level Python wrappers, type stubs (`.pyi`), and packaging configuration.
* **`data/`**: Stores Unicode normalization definition tables (`.tsv`), precompiled binary character maps (`.bin`), script definition files, and small test corpora (`botchan.txt`, `wagahaiwa_nekodearu.txt`).
* **`doc/`**: Technical documentation, command-line flag descriptions, and user guides.
* **`benchmark/`**: Scripts and data used for evaluating tokenization throughput and memory footprints across model types.
* **`third_party/`**: Contains minimal, vendored third-party dependencies required for building SentencePiece without external system packages.

---

## 2. Data Assets in `data/`

The `data/` directory provides essential character mapping assets and sample corpora used both at compile-time/build-time and during runtime normalization and testing.

### Normalization TSVs and Precompiled Binaries
SentencePiece supports customizable text normalization using rule files derived from Unicode normalization standards (NFKC, KC casefold, etc.). 

* **TSV Source Files (`data/*.tsv`)**: Plain-text mapping files where each line specifies a sequence of source Unicode codepoints, a target replacement codepoint sequence, and an optional comment describing the mapping [data/nfc_cf.tsv:1-3](), [data/nfkd.tsv:1-3](), [data/nfd_cf.tsv:1-3](), [data/nfkd_cf.tsv:1-3]().
* **Precompiled Binary Charsmaps (`data/*.bin`)**: Compiled binary finite-state transition tables generated from the TSV files via the `compile_charsmap` utility. These binaries are embedded directly into the C++ binary or loaded by `Normalizer` to avoid text-parsing overhead at runtime [data/nfkc.bin:1-5](), [data/nmt_nfkc.bin:1-5](), [data/nfkc_cf.bin:1-5](), [data/nmt_nfkc_cf.bin:1-5]().

```mermaid
graph TD
    TSV["Unicode TSV File \n (e.g., data/nfc_cf.tsv)"] --> CompileTool["compile_charsmap Tool"]
    CompileTool --> Bin["Precompiled Binary Charsmap \n (e.g., data/nmt_nfkc_cf.bin)"]
    Bin --> Normalizer["Normalizer Class \n (Loaded at runtime)"]
    Normalizer --> Proc["SentencePieceProcessor"]
```
Sources: [data/nfc_cf.tsv:1](), [data/nmt_nfkc_cf.bin:1]().

### Test Corpora
The repository includes classic literary texts used for integration testing, unit tests, and training validation:
* **`data/botchan.txt`**: An English translation of Natsume Sōseki's *Botchan*, utilized for Latin-script tokenization and BPE/Unigram training tests [data/botchan.txt:1-15]().
* **`data/wagahaiwa_nekodearu.txt`**: Sōseki's *I Am a Cat* (*Wagahai wa Neko de Aru*), containing mixed Japanese text (Kanji, Hiragana, Katakana) used for validating CJK character handling, normalization, and subword segmentation [data/wagahaiwa_nekodearu.txt:1-19]().

---

## 3. Vendored Third-Party Components

SentencePiece minimizes external library dependencies by vendoring critical data structure implementations inside `third_party/`.

### Darts-Clone (`third_party/darts_clone`)
`darts.h` implements a double-array trie structure (`Darts::DoubleArrayImpl`) used for fast string retrieval, vocabulary lookups, and common prefix searches [third_party/darts_clone/darts.h:117-130]().

* **Role**: Provides $O(1)$ or key-length bounded lookup times for matching prefix tokens in the tokenization lattice and dictionary structures.
* **Key Class**: `Darts::DoubleArrayImpl` manages unit allocations and stores terminal leaf values with support for exact matches and common prefix searches [third_party/darts_clone/darts.h:117-145]().

```mermaid
graph TD
    Query["Input String Prefix"] --> DA["Darts::DoubleArrayImpl \n (third_party/darts_clone/darts.h)"]
    DA --> Unit["DoubleArrayUnit \n (Check/Base State Machine)"]
    Unit --> Match["Exact Match / Vocabulary ID"]
```
Sources: [third_party/darts_clone/darts.h:51-78](), [third_party/darts_clone/darts.h:117-130]().

### Libsais (`third_party/libsais`)
`libsais.h` provides linear-time Suffix Array (SA), Longest Common Prefix (LCP) array, and Burrows-Wheeler Transform (BWT) construction algorithms [third_party/libsais/libsais.h:1-18]().

* **Role**: Utilized by the Unigram training pipeline (`UnigramTrainer`) to mine frequent substring patterns and seed pieces from large raw text corpora efficiently.
* **Key Functions**: `libsais()` and `libsais_gsa()` are used to construct suffix arrays for a given string or string set, respectively [third_party/libsais/libsais.h:88-103]().

```mermaid
graph TD
    InputText["Raw Text Corpus"] --> Libsais["libsais_gsa() \n (third_party/libsais/libsais.h)"]
    Libsais --> SuffixArray["Suffix Array (SA)"]
    SuffixArray --> UnigramTrainer["UnigramTrainer \n (Seed Piece Mining)"]
```
Sources: [third_party/libsais/libsais.h:88-103]().

---

## Summary of Data and Asset Roles

| Path / Asset Pattern | Type | Primary Role & Consumers |
|----------------------|------|--------------------------|
| `data/*.tsv` | Text Rules | Human-readable Unicode mapping rules (`nfc_cf.tsv`, `nfkd.tsv`, `nfd_cf.tsv`, `nfkd_cf.tsv`) |
| `data/*.bin` | Binary State Machine | Fast runtime normalization tables loaded by `Normalizer` |
| `data/botchan.txt` | Corpus | English integration test text and training benchmark |
| `data/wagahaiwa_nekodearu.txt` | Corpus | Japanese CJK integration test text and validation corpus |
| `third_party/darts_clone/` | C++ Library | Double-array trie for fast vocabulary prefix searches |
| `third_party/libsais/` | C++ Library | Linear-time suffix array construction for Unigram seed mining |

Sources: [third_party/darts_clone/darts.h:1](), [third_party/libsais/libsais.h:1](), [data/nfc_cf.tsv:1](), [data/botchan.txt:1]().

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model_interface.cc](src/model_interface.cc)
- [src/model_interface.h](src/model_interface.h)
- [src/sentencepiece_processor.cc](src/sentencepiece_processor.cc)
- [src/sentencepiece_processor.h](src/sentencepiece_processor.h)
- [src/sentencepiece_processor_test.cc](src/sentencepiece_processor_test.cc)

</details>



This page provides a high-level overview of the main functional components in SentencePiece, explaining how they work together to enable tokenization and model training. For information about using these components through programming interfaces, see [Programming Interfaces](#3).

SentencePiece is built around three core functional areas:
1. **Tokenization Engine**: Responsible for converting raw text into token sequences (encoding) and converting token sequences back to text (decoding) via `SentencePieceProcessor` [src/sentencepiece_processor.h:140]() and `ModelInterface` [src/model_interface.h:54]().
2. **Training System**: Handles the process of learning tokenization models from raw text data using `TrainerInterface`.
3. **Model Types**: Different tokenization algorithms supported by SentencePiece (Unigram, BPE, Character, Word) sharing the `ModelInterface` abstraction [src/model_interface.h:54]().

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        RawText["RawText (absl::string_view)"]
    end

    subgraph "CodeEntitySpace"
        SPP["SentencePieceProcessor\n[src/sentencepiece_processor.h:140]"]
        Norm["normalizer::Normalizer\n[src/sentencepiece_processor.cc:139]"]
        Model["ModelInterface\n[src/model_interface.h:54]"]
        Trainer["SentencePieceTrainer\n[src/sentencepiece_trainer.h]"]
    end

    subgraph "ModelStorage"
        Proto["ModelProto\n[src/sentencepiece_model.proto]"]
    end

    RawText --> SPP
    SPP --> Norm
    Norm --> Model
    Trainer --> Proto
    Proto --> Model
    Model --> SPP
```
Sources:
- [src/sentencepiece_processor.h:140-193]()
- [src/sentencepiece_processor.cc:138-140]()
- [src/model_interface.h:54-85]()

---

## 2.1 Tokenization Engine

The Tokenization Engine handles the conversion between text and token IDs. It coordinates text normalization, segmentation via loaded models, and denormalization. The primary class for this functionality is `SentencePieceProcessor` [src/sentencepiece_processor.h:140](), which loads a `ModelProto` [src/sentencepiece_processor.cc:118]() and initializes a `ModelInterface` [src/sentencepiece_processor.cc:138]() and `normalizer::Normalizer` [src/sentencepiece_processor.cc:139](). It provides `Encode` and `Decode` methods for converting between raw text and token sequences.

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        Input["absl::string_view input"]
        Processor["SentencePieceProcessor::Encode()\n[src/sentencepiece_processor.h:178]"]
        Normalizer["normalizer::Normalizer\n[src/sentencepiece_processor.cc:139]"]
        ModelEnc["ModelInterface::Encode()\n[src/model_interface.h:84]"]
        Output["std::vector<int> ids"]
    end

    Input --> Processor
    Processor --> Normalizer
    Normalizer --> ModelEnc
    ModelEnc --> Output
```

For detailed explanation of the tokenization and detokenization process in `SentencePieceProcessor`, extra options, byte fallback, offset mapping, and parallel encode, see [Tokenization Engine](#2.1).

Sources:
- [src/sentencepiece_processor.cc:118-139]()
- [src/sentencepiece_processor.h:140-193]()
- [src/model_interface.h:84-85]()

---

## 2.2 Training System

The Training System learns tokenization models from raw text corpora. It manages sentence loading, normalizer specification, vocabulary extraction, and model serialization into protocol buffers. The `SentencePieceTrainer` class orchestrates the training process, which internally uses a `TrainerInterface` [src/trainer_interface.cc:15]() to implement the specific training algorithm.

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        CLI["spm_train_main.cc"]
        Trainer["SentencePieceTrainer\n[src/sentencepiece_trainer.h]"]
        TrainerInt["TrainerInterface\n[src/trainer_interface.cc:15]"]
        ModelProto["ModelProto\n[src/sentencepiece_model.proto]"]
    end

    CLI --> Trainer
    Trainer --> TrainerInt
    TrainerInt --> ModelProto
```

For details on the `TrainerInterface` pipeline, sentence loading, meta-pieces, serialization, and trainer factory, see [Training System](#2.2).

### 2.2.1 Unigram Model Training
For details on Unigram trainer internals, seed piece mining via suffix arrays, EM steps, and discrete and sparse pruning, see [Unigram Model Training](#2.2.1).

### 2.2.2 BPE, Word and Char Trainers
For details on BPE merge-based training plus the simpler word and character trainers and their unit tests, see [BPE, Word and Char Trainers](#2.2.2).

Sources:
- [src/trainer_interface.cc:15-165]()

---

## 2.3 Model Types

SentencePiece supports multiple tokenization model types under a shared model abstraction (`ModelInterface` [src/model_interface.h:54]()). Each model implements algorithm-specific segmentation logic while exposing a uniform API for encoding (`Encode`, `NBestEncode`, `SampleEncode`) and providing access to piece information (`PieceToId`, `IdToPiece`, `GetPieceSize`, `GetScore`) [src/model_interface.h:73-140](). The `ModelFactory::Create` [src/sentencepiece_processor.cc:138]() method is responsible for instantiating the correct model type based on the `ModelProto`.

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        Base["ModelInterface\n[src/model_interface.h:54]"]
        Unigram["UnigramModel"]
        BPE["BPEModel"]
        Char["CharModel"]
        Word["WordModel"]
    end

    Base --> Unigram
    Base --> BPE
    Base --> Char
    Base --> Word
```

For details on the shared `ModelInterface` abstraction, see [Model Types](#2.3).

### 2.3.1 Unigram Lattice and Sampling
For details on the lattice structure, Viterbi decoding, N-best A* search, Gumbel sampling, and the optimized streaming encoder, see [Unigram Lattice and Sampling](#2.3.1).

### 2.3.2 Model Protos and Specifications
For details on `sentencepiece_model.proto`, `sentencepiece.proto`, `TrainerSpec`, `NormalizerSpec`, and spec parsing, see [Model Protos and Specifications](#2.3.2).

Sources:
- [src/sentencepiece_processor.cc:138-138]()
- [src/model_interface.h:54-140]()

---

# Page: Tokenization Engine

# Tokenization Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model_interface.cc](src/model_interface.cc)
- [src/model_interface.h](src/model_interface.h)
- [src/sentencepiece_processor.cc](src/sentencepiece_processor.cc)
- [src/sentencepiece_processor.h](src/sentencepiece_processor.h)
- [src/sentencepiece_processor_test.cc](src/sentencepiece_processor_test.cc)

</details>



The Tokenization Engine is responsible for converting raw text into token sequences (encoding) and converting token sequences back into raw text (detokenization). It serves as the core execution pipeline in `SentencePieceProcessor` (`[src/sentencepiece_processor.h:140]()`), handling text normalization, model segmentation, offset mapping, byte fallback, and parallel batch execution.

Sources: `[src/sentencepiece_processor.h:31-84]`, `[src/sentencepiece_processor.cc:90-169]()`

---

## Architectural Overview & Code Entity Mapping

The tokenization engine bridges high-level natural language processing concepts with concrete C++ classes and methods. The diagrams below map these conceptual workflows to their underlying code implementations.

### Diagram: Natural Language Encoding Space to Code Entities

```mermaid
flowchart TD
    NL_Input[""Raw Natural Language Text""] --> SP_Encode[""sentencepiece::SentencePieceProcessor::Encode()""]
    
    subgraph Code_Execution_Pipeline ["Code Entity Space"]
        SP_Encode --> Norm_Call[""normalizer::Normalizer::Normalize()""]
        Norm_Call --> Model_Call[""sentencepiece::ModelInterface::Encode()""]
        Model_Call --> Text_Populate[""sentencepiece::SentencePieceProcessor::PopulateSentencePieceText()""]
        Text_Populate --> Option_Apply[""sentencepiece::SentencePieceProcessor::ApplyExtraOptions()""]
    end
    
    Option_Apply --> NL_Output[""Token IDs / SentencePieceText Proto""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[src/sentencepiece_processor.cc:90-169]`, `[src/model_interface.h:82-87]()`

### Diagram: Natural Language Decoding Space to Code Entities

```mermaid
flowchart TD
    Token_Input[""Token ID Sequence / Piece Span""] --> SP_Decode[""sentencepiece::SentencePieceProcessor::Decode()""]
    
    subgraph Decoding_Code_Pipeline ["Code Entity Space"]
        SP_Decode --> Decode_Opt[""sentencepiece::SentencePieceProcessor::DecodeOptimized()""]
        Decode_Opt --> Id_Resolve[""sentencepiece::ModelInterface::IdToPiece()""]
        Id_Resolve --> Byte_Proc[""sentencepiece::SentencePieceProcessor::ProcessBytePieces()""]
        Byte_Proc --> Denorm_Call[""normalizer::Normalizer::Denormalize()""]
    end
    
    Denorm_Call --> Token_Output[""Reconstructed Raw String""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[src/sentencepiece_processor.h:185-193]`, `[src/model_interface.h:117-123]()`

---

## Core Components and Data Flow

`SentencePieceProcessor` acts as the primary coordinator, owning the `ModelInterface` (`[src/model_interface.h:54]()`) for segmentation and the `Normalizer` (`[src/sentencepiece_processor.cc:138-140]()`) for character transformations.

```mermaid
flowchart LR
    subgraph Processor_Core ["Processor Core"]
        SPP[""SentencePieceProcessor""]
    end
    
    subgraph Sub_Components ["Sub-Components"]
        Model[""ModelInterface (UnigramModel / BPEModel)""]
        Norm[""normalizer::Normalizer""]
        Proto[""ModelProto""]
    end
    
    SPP -->|owns| Model
    SPP -->|owns| Norm
    SPP -->|loads| Proto
    Model -->|references| Proto

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[src/sentencepiece_processor.cc:100-115]`, `[src/model_interface.h:54-75]`, `[src/sentencepiece_processor.cc:138-140]()`

---

## The Encoding and Offset Mapping Process

The encoding method transforms raw text into structured output while maintaining precise byte-level tracking between the original input and normalized pieces via `SentencePieceText` (`[src/sentencepiece_processor.h:69-83]()`).

```mermaid
flowchart TD
    Input[""Raw Input String""] --> Norm[""Normalizer::Normalize()""]
    Norm --> NormText[""Normalized Text String""]
    Norm --> Map[""Character/Byte Offset Map""]
    NormText --> ModelEnc[""ModelInterface::Encode()""]
    ModelEnc --> Res[""EncodeResult (pieces + IDs)""]
    Res --> Populate[""PopulateSentencePieceText()""]
    Map --> Populate
    Input --> Populate
    Populate --> SPT[""SentencePieceText Proto""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[src/sentencepiece_processor.cc:90-169]`, `[src/model_interface.h:82-87]()`

### Offset Mapping Details
`SentencePieceText::SentencePiece` records `begin` and `end` byte offsets pointing directly into the immutable source text field. This allows applications to map tokenized boundaries back to the user's raw input string accurately, even when normalization alters character lengths or case.

Sources: `[src/sentencepiece_processor.h:69-83]`, `[src/sentencepiece_processor_test.cc:179-186]()`

---

## Byte Fallback Mechanism

When an input contains rare characters or bytes absent from the learned vocabulary, SentencePiece can fall back to individual UTF-8 byte representations if enabled (`[src/model_interface.h:174-177]()`).

```mermaid
flowchart TD
    UnkChar[""Unknown Character / Byte""] --> Check{"byte_fallback enabled?"}
    Check -->|Yes| BytePieces[""Decompose into <0xXX> Byte Pieces""]
    Check -->|No| UnkId[""Emit <unk> ID (0)""]
    BytePieces --> ModelVocab[""Map to 256 UTF-8 Byte Vocab Entries""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[src/model_interface.cc:172-187]`, `[src/sentencepiece_processor_test.cc:96-99]()`

During model initialization, `ModelInterface::InitializePieces` validates that all 256 possible byte pieces are present in the vocabulary when `byte_fallback` is active (`[src/model_interface.cc:195-203]()`).

Sources: `[src/model_interface.cc:195-203]()`

---

## Extra Options

Both encoding and decoding support custom modifiers through extra options strings (`[src/sentencepiece_processor.cc:171-179]()`).

| Option | Functionality | Code Reference |
| :--- | :--- | :--- |
| `bos` | Prepends beginning-of-sentence (`<s>`) token | `[src/sentencepiece_processor.cc:171-174]()` |
| `eos` | Appends end-of-sentence (`</s>`) token | `[src/sentencepiece_processor.cc:176-179]()` |
| `reverse` | Reverses the output token sequence order | `[src/sentencepiece_processor.cc:171-179]()` |

Options are configured via `SentencePieceProcessor::SetEncodeExtraOptions` (`[src/sentencepiece_processor.cc:171-174]()`) and `SentencePieceProcessor::SetDecodeExtraOptions` (`[src/sentencepiece_processor.cc:176-179]()`).

Sources: `[src/sentencepiece_processor.cc:171-179]()`

---

## Parallel Encoding and Batch Processing

To maximize throughput across multi-core processors, SentencePiece provides thread pool utilities and batch execution wrappers (`[src/sentencepiece_processor.h:100-135]()`).

```mermaid
flowchart LR
    BatchInput[""Vector of Raw Inputs""] --> RunBatch[""sentencepiece::RunBatch()""]
    
    subgraph ThreadPool_Workers ["ThreadPool (Abseil Impl)"]
        RunBatch --> Thread1[""Worker Thread 1\nSentencePieceProcessor::Encode()""]
        RunBatch --> Thread2[""Worker Thread 2\nSentencePieceProcessor::Encode()""]
        RunBatch --> ThreadN[""Worker Thread N\nSentencePieceProcessor::Encode()""]
    end
    
    Thread1 --> BatchOutput[""Vector of Encoded Outputs""]
    Thread2 --> BatchOutput
    ThreadN --> BatchOutput

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[src/sentencepiece_processor.h:100-135]()`

`RunBatch` dynamically balances tasks across workers and aborts early if any thread returns an error status (`[src/sentencepiece_processor.h:118-134]()`).

Sources: `[src/sentencepiece_processor.h:100-135]()`

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model_factory.cc](src/model_factory.cc)
- [src/trainer_factory.cc](src/trainer_factory.cc)
- [src/trainer_interface.cc](src/trainer_interface.cc)
- [src/trainer_interface.h](src/trainer_interface.h)
- [src/trainer_interface_test.cc](src/trainer_interface_test.cc)

</details>



The SentencePiece training system builds tokenization models from raw text corpora. It provides a flexible configuration framework via protocol buffers (`TrainerSpec` and `NormalizerSpec`) and implements multiple tokenization algorithms. For inference and text tokenization using trained models, see [Tokenization Engine](#2.1).

This is a parent page covering the high-level training pipeline, sentence loading, meta-pieces, serialization, and trainer factories. For detailed algorithm internals, refer to the child pages:
- [Unigram Model Training](#2.2.1) — Unigram trainer internals: seed piece mining via suffix arrays, EM steps, discrete and sparse pruning
- [BPE, Word and Char Trainers](#2.2.2) — BPE merge-based training plus the simpler word and character trainers and their tests

---

## 1. High-Level Training Pipeline

The training process orchestrates sentence loading, normalization, vocabulary pruning, and model serialization through `SentencePieceTrainer` and `TrainerInterface` subclasses `[src/trainer_interface.cc:43-211]()`.

### Pipeline Architecture

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        Input["RawTextFiles"]
        TrainerSpec["TrainerSpecProto"]
        NormalizerSpec["NormalizerSpecProto"]
    end

    subgraph "CodeEntitySpace"
        Trainer["SentencePieceTrainer::Train()\nsrc/sentencepiece_trainer.cc"]
        Factory["TrainerFactory::Create()\nsrc/trainer_factory.cc"]
        Interface["TrainerInterface Pipeline\nsrc/trainer_interface.cc"]
        Model["ModelInterface / ModelProto\nsrc/model_factory.cc"]
    end

    Input --> Trainer
    TrainerSpec --> Trainer
    NormalizerSpec --> Trainer
    Trainer --> Factory
    Factory --> Interface
    Interface --> Model
```
Sources: `[src/trainer_interface.cc:43-211]`, `[src/trainer_factory.cc:28-51]()`

---

## 2. Trainer Factory and Components

`SentencePieceTrainer` exposes static entry points to initiate training using command-line arguments, `kwargs` maps, or a `TrainerComponents` container holding a `SentenceIterator` `[src/trainer_interface.cc:43-211]()`.

The `TrainerFactory::Create` method inspects the `TrainerSpec::ModelType` enum inside the `TrainerSpec` and instantiates the appropriate subclass of `TrainerInterface` (such as `unigram::Trainer`, `bpe::Trainer`, `word::Trainer`, or `character::Trainer`) `[src/trainer_factory.cc:28-51]()`.

### Component Relationships

```mermaid
classDiagram
    class SentencePieceTrainer {
        +Train(TrainerComponents, string*): Status
        +Train(string_view, TrainerComponents, string*): Status
    }

    class TrainerFactory {
        +Create(TrainerSpec, NormalizerSpec, NormalizerSpec): unique_ptr~TrainerInterface~
    }

    class TrainerInterface {
        <<abstract>>
        +Train(TrainerComponents, ModelProto*): Status
        #LoadSentences(): Status
        #Init(): Status
    }

    class unigram_Trainer {
        +Train(TrainerComponents, ModelProto*): Status
    }

    class bpe_Trainer {
        +Train(TrainerComponents, ModelProto*): Status
    }

    SentencePieceTrainer --> TrainerFactory : "invokes"
    TrainerFactory --> TrainerInterface : "instantiates"
    TrainerInterface <|-- unigram_Trainer
    TrainerInterface <|-- bpe_Trainer
```
Sources: `[src/trainer_interface.cc:43-211]`, `[src/trainer_factory.cc:28-51]()`

---

## 3. Sentence Loading, Meta-Pieces, and Serialization

Before model-specific training begins, `TrainerInterface` handles sentence ingestion, text normalization, filtering of oversized sentences, and frequency counting of characters to satisfy `character_coverage` constraints `[src/trainer_interface.cc:103-165]()`. The `SentenceSelector` class manages the loading and potential sampling of input sentences based on `input_sentence_size` and `shuffle_input_sentence` parameters `[src/trainer_interface.cc:145-165]()`.

Meta-pieces (such as `<unk>`, `<s>`, `</s>`, and `<pad>`) and user-defined or control symbols are injected into the vocabulary according to the configuration specs `[src/trainer_interface.cc:164-166]()`. The `TrainerInterface` defines constants for special characters like the whitespace character (`kWSChar`), unknown character (`kUNKChar`), and pretokenization boundary character (`kPretokenizationBoundaryChar`) `[src/trainer_interface.cc:66-74]()`. Once training converges, the resulting vocabulary and parameters are packed into a `ModelProto` and serialized to disk as `.model` and `.vocab` files.

Sources: `[src/trainer_interface.cc:66-74]`, `[src/trainer_interface.cc:145-166]`, `[src/trainer_interface.h:103-166]()`

---

## 4. Model Training Types

SentencePiece supports four distinct tokenization model types configured via `TrainerSpec::model_type` `[src/trainer_factory.cc:28-51]()`:

- **Unigram**: Expectation-Maximization (EM) training over a large pool of suffix-array mined candidate pieces. For complete details, see [Unigram Model Training](#2.2.1).
- **BPE (Byte-Pair Encoding)**: Iterative bottom-up merge-based training starting from characters or bytes. For complete details, see [BPE, Word and Char Trainers](#2.2.2).
- **Word**: Simple frequency counting over whitespace-delimited tokens. For complete details, see [BPE, Word and Char Trainers](#2.2.2).
- **Character**: Character-level frequency aggregation. For complete details, see [BPE, Word and Char Trainers](#2.2.2).

The `ModelFactory::Create` method is responsible for instantiating the correct `ModelInterface` implementation based on the `model_type` specified in the `ModelProto`'s `trainer_spec` `[src/model_factory.cc:28-45]()`.

Sources: `[src/trainer_factory.cc:28-51]`, `[src/model_factory.cc:28-45]()`

---

# Page: Unigram Model Training

# Unigram Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/auto_character_coverage.md](doc/auto_character_coverage.md)
- [doc/sparse_l1_unigram.md](doc/sparse_l1_unigram.md)
- [src/unigram_model_trainer.cc](src/unigram_model_trainer.cc)
- [src/unigram_model_trainer.h](src/unigram_model_trainer.h)
- [src/unigram_model_trainer_test.cc](src/unigram_model_trainer_test.cc)

</details>



## Purpose and Scope
This page details the internal implementation of the Unigram language model trainer in SentencePiece (`sentencepiece::unigram::Trainer`), responsible for building a subword vocabulary from a raw text corpus via likelihood maximization, suffix-array-based seed piece extraction, Expectation-Maximization (EM) optimization, and heuristic or sparse pruning.

Sources: `src/unigram_model_trainer.h:36-126`, `src/unigram_model_trainer.cc:191-210`

---

## 1. Seed Piece Mining & Suffix Arrays

The Unigram training process begins by generating an initial candidate set of subword pieces ("seed pieces") from the training corpus. This can be loaded from an external file via `LoadSeedSentencePiecesFromFile` or dynamically mined using parallel suffix arrays (`MakeSeedSentencePiecesFromCorpus`) (`[src/unigram_model_trainer.h:80-86]`) via the bundled `libsais` library.

### Seed Mining Data Flow
The following diagram connects natural language corpus processing concepts to the specific C++ classes and functions responsible for text extraction and frequency scoring:

```mermaid
graph TD
    RawCorpusText["RawCorpusText"] -->|LoadSentences| TrainerInterfaceSentences["TrainerInterface::sentences_"]
    TrainerInterfaceSentences -->|MakeSeedSentencePiecesFromCorpus| LibsaisGsa["libsais_omp_gsa"]
    LibsaisGsa -->|SuffixArraySubstrings| BoundedPriorityQueue["BoundedPriorityQueue"]
    BoundedPriorityQueue -->|CalculatePieceScore| InitialSeedPieces["InitialSeedPieces"]
    
    subgraph CodeEntitySpace
        TrainerInterfaceSentences["TrainerInterface::sentences_"]
        LibsaisGsa["libsais_omp_gsa (from libsais.h)"]
        BoundedPriorityQueue["BoundedPriorityQueue (src/unigram_model_trainer.cc)"]
        InitialSeedPieces["TrainerModel::SentencePieces"]
    end
```
Sources: `src/unigram_model_trainer.cc:75-188`, `src/unigram_model_trainer.h:83-86`

`BoundedPriorityQueue` (`[src/unigram_model_trainer.cc:75-188]`) aggregates substring counts and computes piece scores using a length-penalty power factor (`FLAGS_seed_piece_length_power`), periodically invoking quickselect-based garbage collection `MaybeGc()` (`[src/unigram_model_trainer.cc:89-93]`) to manage memory. The score calculation function `CalculatePieceScore` (`[src/unigram_model_trainer.cc:144-148]`) uses `string_util::UTF8Len` to get the length of the piece in Unicode characters.

Sources: `src/unigram_model_trainer.cc:75-188`, `src/unigram_model_trainer.cc:144-148`

---

## 2. Expectation-Maximization (EM) Training Pipeline

Once seed pieces are established, the trainer enters an iterative optimization loop alternating between the E-step (Expectation) and M-step (Maximization) to estimate the unigram symbol occurrence probabilities.

### EM Iteration Architecture
The diagram below illustrates how corpus sentences and natural text sequences are evaluated against the current model parameters (`TrainerModel`) during the EM phases:

```mermaid
graph TD
    CorpusSentences["CorpusSentences"] -->|RunEStep| ExpectationStep["unigram::Trainer::RunEStep"]
    TrainerModelObj["unigram::TrainerModel"] -->|ModelParameters| ExpectationStep
    ExpectationStep -->|ComputeExpectedCounts| VectorFloatExpectedCounts["std::vector<float> expected_counts"]
    VectorFloatExpectedCounts -->|RunMStep| MaximizationStep["unigram::Trainer::RunMStep"]
    MaximizationStep -->|UpdateProbabilities| NewTrainerModelPieces["unigram::TrainerModel::SentencePieces"]
    NewTrainerModelPieces -->|PruneSentencePieces| PrunedVocabulary["unigram::TrainerModel::SentencePieces"]
    
    subgraph CodeEntitySpace
        TrainerModelObj["unigram::TrainerModel"]
        ExpectationStep["unigram::Trainer::RunEStep"]
        VectorFloatExpectedCounts["std::vector<float> expected_counts"]
        MaximizationStep["unigram::Trainer::RunMStep"]
        NewTrainerModelPieces["unigram::TrainerModel::SentencePieces"]
        PrunedVocabulary["unigram::TrainerModel::SentencePieces"]
    end
```
Sources: `src/unigram_model_trainer.h:36-60`, `src/unigram_model_trainer.h:88-104`

- **E-step (`RunEStep`)**: Computes expected token counts over the training corpus given current model parameters (`[src/unigram_model_trainer.h:88-94]`). It evaluates piece frequencies using lattice segmentation and sums expected counts, converting them into log probabilities via `ToLogProb` (`[src/unigram_model_trainer.cc:62-73]`).
- **M-step (`RunMStep`)**: Updates piece probabilities based on expected counts using digamma functions implemented in `Digamma` (`[src/unigram_model_trainer.cc:50-60]`) (`[src/unigram_model_trainer.h:97-99]`).

Sources: `src/unigram_model_trainer.cc:50-73`, `src/unigram_model_trainer.h:88-99`

---

## 3. Discrete and Sparse Pruning

To reach the target vocabulary size (`vocab_size`), the trainer systematically prunes low-utility or redundant pieces after each EM iteration using either discrete shrinking or continuous L1 relaxation.

- **Heuristic Pruning (`PruneSentencePieces`)**: Removes a fixed percentage of pieces that contribute least to the overall model likelihood (`[src/unigram_model_trainer.h:103-104]`).
- **Unreachable Pruning (`PruneUnreachableSentencePieces`)**: Eliminates pieces whose Viterbi score is lower than their alternative segmentations, identifying shadowed tokens whose removal does not alter corpus tokenization (`[src/unigram_model_trainer.h:107-109]`). This is tested in `UnigramTrainerTest.PruneUnreachableSentencePiecesTest` (`[src/unigram_model_trainer_test.cc:45-70]`).
- **Training Loops (`TrainDiscretePruning` / `TrainSparsePruning`)**:
  - **Discrete Pruning (`TrainDiscretePruning`)**: Iteratively estimates counts, ranks subwords by a heuristic removal cost (based on 1-best frequencies and 2-best alternatives), and prunes a fixed fraction (`--shrinking_factor`) of the vocabulary per epoch (`[src/unigram_model_trainer.h:112]`).
  - **Sparse Pruning (`TrainSparsePruning`)**: Utilizes an L1-regularized continuous formulation where unnormalized expected frequencies $w_i \ge 0$ are optimized under an L1 penalty $\lambda$. The proximal operator (soft-thresholding) updates weights as $w_i^{(t+1)} = \max(0, \mathbb{E}[c_i] - \lambda)$, where $\lambda$ is dynamically adjusted to meet the target vocabulary size $K$, followed optionally by a debiasing refit step (`[src/unigram_model_trainer.h:115]`).

Sources: `src/unigram_model_trainer.h:103-115`, `src/unigram_model_trainer_test.cc:45-70`

---

## 4. Finalization and Serialization

Upon reaching `desired_vocab_size_` (`[src/unigram_model_trainer.h:125]`), `FinalizeSentencePieces` (`[src/unigram_model_trainer.h:119-120]`) merges required characters, control symbols, and user-defined symbols into the final vocabulary, which is then compiled into a `ModelProto` structure. The `TrainerModel` class (`[src/unigram_model_trainer.h:36-60]`) holds the `SentencePieces` and `ModelProto` data.

Sources: `src/unigram_model_trainer.h:36-60`, `src/unigram_model_trainer.h:119-125`

---

# Page: BPE, Word and Char Trainers

# BPE, Word and Char Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bpe_model_trainer.cc](src/bpe_model_trainer.cc)
- [src/bpe_model_trainer.h](src/bpe_model_trainer.h)
- [src/bpe_model_trainer_test.cc](src/bpe_model_trainer_test.cc)
- [src/char_model_trainer.cc](src/char_model_trainer.cc)
- [src/char_model_trainer_test.cc](src/char_model_trainer_test.cc)
- [src/spm_export_vocab_main.cc](src/spm_export_vocab_main.cc)
- [src/spm_normalize_main.cc](src/spm_normalize_main.cc)
- [src/word_model_trainer.cc](src/word_model_trainer.cc)
- [src/word_model_trainer_test.cc](src/word_model_trainer_test.cc)

</details>



## Purpose and Scope

This page covers the implementation details of the non-Unigram trainers in SentencePiece: the Byte-Pair Encoding (BPE) trainer, the Word trainer, and the Character trainer. These components inherit from the base `TrainerInterface` [src/trainer_interface.h]() and are responsible for constructing vocabulary pieces and scoring parameters for BPE, word-level, and character-level tokenization models.

Sources: [src/bpe_model_trainer.h:35-148](), [src/word_model_trainer.cc:32-75](), [src/char_model_trainer.cc:30-64]()

---

## 1. Byte-Pair Encoding (BPE) Trainer Internals

The BPE trainer iteratively merges the most frequent character bigrams until the target vocabulary size is reached. It is implemented in `sentencepiece::bpe::Trainer` [src/bpe_model_trainer.h:35]().

### Key Data Structures and Algorithms

*   `Symbol`: Represents either a single character or a bigram composed of two `Symbol` pointers. It tracks character sequences, fingerprint hashes, frequencies, activity status, and an ordered position list [src/bpe_model_trainer.h:47-68]().
*   `Position`: Stores the sentence ID (`sid`), left symbol index (`left`), and right symbol index (`right`) [src/bpe_model_trainer.h:49-51](). It defines an `operator<` for ordering within collections [src/bpe_model_trainer.h:53-56]().
*   `QueueEntryComparator`: Prioritizes bigram merging candidates based on frequency (descending), character length (descending), and lexicographical order [src/bpe_model_trainer.h:115-125]().
*   `FenwickTree`: A 1D Binary Indexed Tree supporting prefix sums and binary-lifting search in $O(\log N)$ time, used during candidate pruning [src/bpe_model_trainer.cc:56-99]().
*   `PrunePiecesWithGlobalSearch`: Selects an optimal set of subwords and single characters using global search with the `FenwickTree` [src/bpe_model_trainer.h:144-146]().

Title: BPE Training Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL["Natural_Language_Sentences"]
    end

    subgraph "Code_Entity_Space"
        TI["TrainerInterface::LoadSentences"]
        BPE_TRAINER["sentencepiece::bpe::Trainer"]
        GET_CHAR_SYMBOL["Trainer::GetCharSymbol"]
        GET_PAIR_SYMBOL["Trainer::GetPairSymbol"]
        SYMBOL_CACHE["symbols_cache_"]
        SYMBOL_STRUCT["Symbol_struct"]
        POSITION_STRUCT["Position_struct"]
        ADD_NEW_PAIR["Trainer::AddNewPair"]
        PENDING_QUEUE["pending_queue_"]
        COMPUTE_FREQ["Trainer::ComputeFreq"]
        RESET_FREQ["Trainer::ResetFreq"]
        ACCEPT_SYMBOL["Trainer::AcceptSymbol"]
        PQ["pq_"]
        FENWICK["FenwickTree"]
        PRUNE["PrunePiecesWithGlobalSearch"]
        MODEL_PROTO["ModelProto"]
    end

    NL --> TI
    TI --> BPE_TRAINER
    BPE_TRAINER --> GET_CHAR_SYMBOL
    GET_CHAR_SYMBOL --> SYMBOL_STRUCT
    GET_CHAR_SYMBOL --> SYMBOL_CACHE
    BPE_TRAINER --> GET_PAIR_SYMBOL
    GET_PAIR_SYMBOL --> SYMBOL_STRUCT
    GET_PAIR_SYMBOL --> SYMBOL_CACHE
    SYMBOL_STRUCT --> POSITION_STRUCT
    BPE_TRAINER --> ADD_NEW_PAIR
    ADD_NEW_PAIR --> PENDING_QUEUE
    PENDING_QUEUE --> COMPUTE_FREQ
    COMPUTE_FREQ --> SYMBOL_STRUCT
    BPE_TRAINER --> ACCEPT_SYMBOL
    ACCEPT_SYMBOL --> RESET_FREQ
    RESET_FREQ --> SYMBOL_STRUCT
    COMPUTE_FREQ --> PQ
    PQ --> ACCEPT_SYMBOL
    ACCEPT_SYMBOL --> PRUNE
    PRUNE --> FENWICK
    PRUNE --> MODEL_PROTO
```
*Figure 1: BPE Training Pipeline bridging natural language sentences to code entities in `sentencepiece::bpe::Trainer`.*

Sources: [src/bpe_model_trainer.h:35-148](), [src/bpe_model_trainer.cc:56-99](), [src/bpe_model_trainer.cc:153-222]()

### Position Encoding and Frequency Updates

The `Position` struct [src/bpe_model_trainer.h:49-51]() tracks occurrences of symbols within sentences. When a symbol pair is accepted via `AcceptSymbol` [src/bpe_model_trainer.h:105](), affected neighbor bigrams [src/bpe_model_trainer.cc:202-211]() have their frequencies recalculated lazily through `ComputeFreq` [src/bpe_model_trainer.cc:157-165]() and `ResetFreq` [src/bpe_model_trainer.cc:202-211](). `ComputeFreq` validates that constituent symbols match current pointers and updates frequency [src/bpe_model_trainer.cc:157-165]().

Sources: [src/bpe_model_trainer.h:49-51](), [src/bpe_model_trainer.cc:157-165](), [src/bpe_model_trainer.cc:202-211]()

---

## 2. Word Model Trainer

The Word model trainer (`sentencepiece::word::Trainer`) builds a vocabulary by splitting sentences into whitespace-separated words, counting absolute frequencies, and calculating normalized log probabilities [src/word_model_trainer.cc:32-75]().

### Implementation Details

1.  **Sentence Loading & Word Splitting**: Loads sentences via `LoadSentences()` [src/word_model_trainer.cc:38]() and splits each sentence into word tokens using `SplitIntoWords()` [src/word_model_trainer.cc:42]().
2.  **Frequency Accumulation**: Aggregates word frequencies into an `absl::flat_hash_map<std::string, uint64_t>` [src/word_model_trainer.cc:40-45]().
3.  **Log-Probability Scoring**: Computes the sum of all frequencies, takes the natural logarithm (`logsum`), and assigns log probabilities to vocabulary entries [src/word_model_trainer.cc:50-68]() using:
    $$\text{score} = \log(\text{frequency}) - \log(\text{sum})$$
4.  **Vocabulary Filtering**: Skips unknown strings containing `kUNKStr` and respects the requested `vocab_size` unless `use_all_vocab()` is enabled [src/word_model_trainer.cc:59-72]().
5.  **Model Saving**: The `Save()` method serializes `final_pieces_` into a `ModelProto` and writes it to disk [src/word_model_trainer.cc:75]().

Sources: [src/word_model_trainer.cc:32-75]()

---

## 3. Character Model Trainer

The Character model trainer (`sentencepiece::character::Trainer`) extracts individual UTF-8 characters as vocabulary pieces, relying on required characters populated during sentence loading [src/char_model_trainer.cc:30-64]().

### Implementation Details

1.  **Character Aggregation**: Gathers character frequencies directly from `required_chars_` defined in `TrainerInterface` [src/char_model_trainer.cc:41-44]().
2.  **Probability Assignment**: Computes total character frequency, applies logarithmic normalization, and populates `final_pieces_` with UTF-8 encoded characters and their log probabilities [src/char_model_trainer.cc:41-57](). The `string_util::UnicodeCharToUTF8` utility performs conversion [src/char_model_trainer.cc:56]().
3.  **Model Serialization**: Finalizes parameters and invokes `Save()` to produce the model file [src/char_model_trainer.cc:63]().

Sources: [src/char_model_trainer.cc:30-64]()

---

## 4. Trainer Tests and Verification

Both word and character model trainers are validated via dedicated test suites (`word_model_trainer_test.cc` and `char_model_trainer_test.cc`).

Title: Trainer Testing Flow
```mermaid
graph TD
    subgraph "Test_Environment_Setup"
        TEMP_DIR["testing::TempDir"]
        INPUT_FILE["filesystem::JoinPath"]
        MODEL_PREFIX["filesystem::JoinPath"]
        WRITE_INPUT["filesystem::NewWritableFile"]
    end

    subgraph "Trainer_Configuration"
        TRAINER_SPEC["TrainerSpec"]
        NORMALIZER_SPEC["NormalizerSpec"]
        DENORMALIZER_SPEC["NormalizerSpec"]
        TRAINER_OBJ["word::Trainer_or_character::Trainer"]
    end

    subgraph "Training_and_Model_Loading"
        TRAIN_CALL["Trainer::Train"]
        PROCESSOR_OBJ["SentencePieceProcessor"]
        LOAD_MODEL["SentencePieceProcessor::Load"]
    end

    subgraph "Verification"
        GET_MODEL_PROTO["SentencePieceProcessor::model_proto"]
        EXTRACT_PIECES["Extract_pieces"]
        ASSERT_EQ_PIECES["EXPECT_EQ"]
        ENCODE_INPUT["SentencePieceProcessor::Encode"]
        ASSERT_EQ_ENCODED["ASSERT_EQ"]
        EXPECT_EQ_TOKEN["EXPECT_EQ"]
        ENCODE_IDS["SentencePieceProcessor::Encode"]
        EXPECT_IS_UNKNOWN["SentencePieceProcessor::IsUnknown"]
    end

    TEMP_DIR --> INPUT_FILE
    TEMP_DIR --> MODEL_PREFIX
    INPUT_FILE --> WRITE_INPUT
    WRITE_INPUT --> TRAINER_SPEC
    TRAINER_SPEC --> TRAINER_OBJ
    NORMALIZER_SPEC --> TRAINER_OBJ
    DENORMALIZER_SPEC --> TRAINER_OBJ
    TRAINER_OBJ --> TRAIN_CALL
    TRAIN_CALL --> LOAD_MODEL
    LOAD_MODEL --> PROCESSOR_OBJ
    PROCESSOR_OBJ --> GET_MODEL_PROTO
    GET_MODEL_PROTO --> EXTRACT_PIECES
    EXTRACT_PIECES --> ASSERT_EQ_PIECES
    PROCESSOR_OBJ --> ENCODE_INPUT
    ENCODE_INPUT --> ASSERT_EQ_ENCODED
    ENCODE_INPUT --> EXPECT_EQ_TOKEN
    PROCESSOR_OBJ --> ENCODE_IDS
    ENCODE_IDS --> EXPECT_IS_UNKNOWN
```
*Figure 2: Trainer testing and execution flow associating test helpers with processor verification.*

Sources: [src/word_model_trainer_test.cc:34-124](), [src/char_model_trainer_test.cc:34-81](), [src/bpe_model_trainer_test.cc:39-197]()

### Test Coverage Summary

| Test File | Test Case | Description |
| :--- | :--- | :--- |
| `word_model_trainer_test.cc` | `BasicTest` | Verifies basic word frequency sorting and tokenization output [src/word_model_trainer_test.cc:76-79]() |
| `word_model_trainer_test.cc` | `UserDefinedSymbolsAreTokenizedInWordModel` | Ensures user-defined symbols are recognized and encoded without being marked unknown [src/word_model_trainer_test.cc:81-124]() |
| `char_model_trainer_test.cc` | `BasicTest` | Validates character model generation and vocabulary limit truncation [src/char_model_trainer_test.cc:74-80]() |
| `bpe_model_trainer_test.cc` | `BasicTest` | Verifies basic BPE merge sequences [src/bpe_model_trainer_test.cc:86-95]() |
| `bpe_model_trainer_test.cc` | `EndToEndTest` | Tests end-to-end BPE training on corpus files [src/bpe_model_trainer_test.cc:99-139]() |
| `bpe_model_trainer_test.cc` | `AutoCharacterCoverageTest` | Validates automatic character coverage and fallback mechanisms [src/bpe_model_trainer_test.cc:141-197]() |

Sources: [src/word_model_trainer_test.cc:34-124](), [src/char_model_trainer_test.cc:34-81](), [src/bpe_model_trainer_test.cc:39-197]()

---

# Page: Model Types

# Model Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bpe_model.cc](src/bpe_model.cc)
- [src/bpe_model_test.cc](src/bpe_model_test.cc)
- [src/char_model.cc](src/char_model.cc)
- [src/char_model.h](src/char_model.h)
- [src/char_model_test.cc](src/char_model_test.cc)
- [src/model_interface.cc](src/model_interface.cc)
- [src/model_interface.h](src/model_interface.h)
- [src/word_model.cc](src/word_model.cc)
- [src/word_model.h](src/word_model.h)
- [src/word_model_test.cc](src/word_model_test.cc)

</details>



This document explains the different tokenization model types supported by SentencePiece and the shared `ModelInterface` abstraction (`[src/model_interface.h:54-187]()`). These models implement different algorithms for segmenting text into tokens during training and inference.

For deep technical details on unigram lattices, Viterbi/A* search, and sampling, see [Unigram Lattice and Sampling](#2.3.1). For configuration specifications and protocol buffers (`sentencepiece_model.proto`), see [Model Protos and Specifications](#2.3.2).

Sources: `[src/model_interface.h:54-187]()`

## Shared Abstraction: `ModelInterface`

All tokenization models in SentencePiece inherit from the `ModelInterface` base class (`[src/model_interface.h:54-187]()`), which defines the core contract for encoding, decoding, vocabulary lookup, and piece property inspection. Instances are constructed dynamically based on the model type specified in the serialized model proto.

```mermaid
graph TD
    subgraph "Code Entity Space"
        MF["ModelFactory::Create()"] --> MI["ModelInterface <br/> [src/model_interface.h:54-187]()"]
        MI --> UM["sentencepiece::unigram::Model"]
        MI --> BPE["sentencepiece::bpe::Model"]
        MI --> CHAR["sentencepiece::character::Model <br/> [src/char_model.cc:22-44]()"]
        MI --> WORD["sentencepiece::word::Model <br/> [src/word_model.cc:22-40]()"]
    end
    subgraph "Natural Language Space"
        NLP1["Raw Text Input"] --> NLP2["Normalized Text String"]
        NLP2 --> NLP3["Tokenized Piece & ID Sequence"]
    end
    MI -.->|"Virtual Encode()"| NLP3
```
Sources: `[src/model_interface.h:54-187]()`, `[src/word_model.cc:22-40]()`, `[src/char_model.cc:22-44]()`

The `ModelInterface` provides virtual methods for `Encode`, `NBestEncode`, and `SampleEncode` (`[src/model_interface.h:84-100]()`), allowing different model types to implement their specific tokenization logic. It also manages the vocabulary (`pieces_`) and reserved symbols (`reserved_id_map_`) and provides utility functions like `PieceToId` (`[src/model_interface.h:109-115]()`) and `IdToPiece` (`[src/model_interface.h:119-123]()`).

Sources: `[src/model_interface.h:54-187]()`, `[src/model_interface.cc:84-190]()`

## Unigram Model

The Unigram Model is a probabilistic tokenization model where each piece is assigned a log probability score. It determines the optimal segmentation by finding the maximum likelihood path over a lattice of possible token combinations using the Viterbi algorithm.

For details on lattice structures, Viterbi decoding, N-best A* search, Gumbel sampling, and the optimized streaming encoder, see [Unigram Lattice and Sampling](#2.3.1).

Sources: `[src/model_interface.h:54-187]()`

## BPE Model (Byte Pair Encoding)

The BPE Model (`[src/bpe_model.cc:100-107]()`) implements the Byte Pair Encoding algorithm, iteratively merging frequent adjacent token pairs according to a fixed set of merge rules learned during training (`[src/bpe_model.cc:111-186]()`). The `bpe::Model::SampleEncode` method (`[src/bpe_model.cc:111-186]()`) handles the segmentation process, including longest prefix matching for user-defined symbols and character splitting as a fallback. It uses `PieceToIdNoReserved` (`[src/bpe_model.cc:164]()`) to efficiently check for mergeable pieces, bypassing reserved IDs.

```mermaid
graph TD
    subgraph "Code Entity Space"
        BM["bpe::Model"] --> SM["matcher_->PrefixMatch() <br/> [src/bpe_model.cc:126]()"]
        SM --> AV["agenda_vec <br/> [src/bpe_model.cc:140]()"]
        AV --> MR["PieceToIdNoReserved() <br/> [src/bpe_model.cc:164]()"]
    end
    subgraph "Natural Language Space"
        T1["Normalized Input String"] --> T2["Initial Character Tokens"]
        T2 --> T3["Merged BPE Piece Sequence"]
    end
    BM -.->|"Encode()"| T3
```
Sources: `[src/bpe_model.cc:100-186]()`, `[src/bpe_model.cc:126]()`, `[src/bpe_model.cc:140]()`, `[src/bpe_model.cc:164]()`

## Character Model

The Character Model (`[src/char_model.cc:22-44]()`) splits normalized text into individual Unicode characters or user-defined symbols. It requires no training corpus statistics and provides complete coverage without unknown tokens (except for malformed byte sequences). The `character::Model::Encode` method (`[src/char_model.cc:29-44]()`) uses `matcher_->PrefixMatch` (`[src/char_model.cc:37]()`) to identify character boundaries and user-defined symbols.

Sources: `[src/char_model.cc:22-44]()`, `[src/char_model_test.cc:54-110]()`

## Word Model

The Word Model (`[src/word_model.cc:22-40]()`) segments text on whitespace boundaries using `SplitIntoWords()` (`[src/model_interface.h:36-38]()`), mapping each resulting word to a vocabulary ID or falling back to the unknown token. The `word::Model::Encode` method (`[src/word_model.cc:29-40]()`) iterates over the words produced by `SplitIntoWords` and uses `PieceToIdNoReserved` (`[src/word_model.cc:36]()`) for vocabulary lookup.

Sources: `[src/word_model.cc:22-40]()`, `[src/model_interface.h:36-38]()`

## Model Specifications and Protos

SentencePiece models serialize their vocabulary, scores, and hyperparameters into protocol buffer messages defined in `sentencepiece_model.proto` (`[src/model_interface.h:30]()`). These protos include `TrainerSpec` and `NormalizerSpec`, which define the configuration used during model training and normalization. For details on proto schemas, `TrainerSpec`, `NormalizerSpec`, and spec parsing, see [Model Protos and Specifications](#2.3.2).

Sources: `[src/model_interface.h:30]()`

---

# Page: Unigram Lattice and Sampling

# Unigel Lattice and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/unigram_model.cc](src/unigram_model.cc)
- [src/unigram_model.h](src/unigram_model.h)
- [src/unigram_model_test.cc](src/unigram_model_test.cc)

</details>



## Purpose and Scope
This page details the implementation of the Unigram language model tokenization backend in SentencePiece, focusing on the search lattice structure (`sentencepiece::unigram::Lattice`), Viterbi decoding, N-best A* search, stochastic Gumbel sampling, and the memory-optimized streaming encoder (`EncodeOptimized`).

---

## 1. Lattice Structure and Memory Management
The search space for tokenizing a sentence under the Unigram model is represented as a Directed Acyclic Graph (DAG) called a lattice. The `Lattice` class manages nodes representing potential sub-word pieces aligned to Unicode positions within the sentence.

### `Lattice` and `Lattice::Node` Definitions
Each node in the lattice corresponds to a candidate sentence piece spanning a specific range of Unicode characters. The `Lattice::Node` struct maintains backtracking links and scoring accumulators used during Viterbi decoding and forward-backward algorithms.

```cpp
struct Node {
  absl::string_view piece;  // Sentence piece representation.
  uint32_t pos;             // Unicode position in the sentence.
  uint32_t length;          // Unicode length, not UTF-8 byte length.
  uint32_t node_id;         // Unique id in the current lattice.
  int id;                   // Vocabulary id (-1 for UNK)
  float score;              // Log probability of this sentencepiece.
  float backtrace_score;    // Backtrace info used in Viterbi.
  Node* prev;               // Best previous node on Viterbi path.
};
```

Sources: `[src/unigram_model.h:39-48]()`

### High-Performance Allocation via `FreeList`
Because sentence parsing generates numerous temporary nodes, SentencePiece avoids standard heap allocations per node by utilizing a specialized block allocator (`model::FreeList<T>`). `FreeList` pre-allocates contiguous chunks of memory, resetting offsets instead of freeing individual allocations during `Lattice::Clear()`.

Sources: `[src/freelist.h:28-85]()`, `[src/unigram_model.h:120-120]()`

### Lattice Initialization and Node Insertion
When a sentence is loaded into the lattice via `Lattice::SetSentence()`, the input string is tokenized into UTF-8 multi-byte character boundaries, and special Beginning-Of-Sentence (`BOS`) and End-Of-Sentence (`EOS`) nodes are created using `Lattice::NewNode()`. Nodes can be manually inserted using `Lattice::Insert()`.

```cpp
void Lattice::SetSentence(absl::string_view sentence);
Lattice::Node* Lattice::Insert(int pos, int length);
```

Sources: `[src/unigram_model.cc:131-183]()`

### Diagram: Lattice Data Structure & Memory Mapping
Title: "Lattice Data Structure Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["InputSentence"]
    end

    subgraph "Code Entity Space"
      B["sentencepiece::unigram::Lattice"] --> C["model::FreeList<Lattice::Node> node_allocator_"]
      C --> D["Lattice::bos_node"]
      C --> E["Lattice::eos_node"]
      C --> F["Lattice::begin_nodes"]
      C --> G["Lattice::end_nodes"]
    end

    A --> B
```
Sources: `[src/unigram_model.h:33-121]`, `[src/freelist.h:28-85]()`

---

## 2. Viterbi Decoding and Scoring
Once all valid vocabulary pieces matching substrings of the sentence are inserted into the lattice, Viterbi decoding computes the single highest-scoring segmentation path.

### The Viterbi Algorithm Implementation
The `Lattice::Viterbi()` method iterates sequentially through Unicode positions from `0` to the length of the sentence. For each right-node starting at position `pos`, it evaluates all left-nodes ending at `pos`, accumulating `backtrace_score + rnode->score`.

```cpp
Lattice::LatticePathWithScore Lattice::Viterbi() {
  const size_t len = size();
  for (size_t pos = 0; pos <= len; ++pos) {
    for (Node* rnode : begin_nodes_[pos]) {
      rnode->prev = nullptr;
      float best_score = 0.0;
      Node* best_node = nullptr;
      for (Node* lnode : end_nodes_[pos]) {
        const float score = lnode->backtrace_score + rnode->score;
        if (best_node == nullptr || score > best_score) {
          best_node = lnode;
          best_score = score;
        }
      }
      // ...
    }
  }
  // Backtrace and return results ...
}
```

Sources: `[src/unigram_model.cc:185-217]()`

### Scoring Logic & User-Defined Symbols
Log probabilities serve as base scores (`Node::score`). For user-defined symbols, SentencePiece applies a length-based preference (Maximal Matching) using a segmentation penalty formula implemented in `GetUserDefinedScore()`:

```cpp
inline float GetUserDefinedScore(int length) { return 0.1 * (length - 1); }
```

Sources: `[src/unigram_model.cc:67-77]`, `[src/unigram_model.cc:195-195]()`

---

## 3. Forward-Backward Algorithms and Gumbel Sampling
Beyond deterministic Viterbi decoding, SentencePiece supports stochastic segmentation via unigram lattice sampling using Gumbel noise.

### Forward and Backward Algorithms
The forward and backward passes compute marginal path probabilities across the lattice, scaled by a temperature smoothing parameter `theta`:

```cpp
std::vector<float> Lattice::ForwardAlgorithm(float theta) const;
std::vector<float> Lattice::BackwardAlgorithm(float theta) const;
```

Sources: `[src/unigram_model.h:89-93]()`

### Stochastic Gumbel Sampling
To sample segmentations reflecting the model's posterior probability distribution, random noise sampled from a standard Gumbel distribution via `Gumbel()` is added to node transition scores before path selection:

```cpp
inline float Gumbel() {
  const float kEpsilon = 1e-7;
  auto* mt = random::GetRandomGenerator();
  float noise =
      -std::log(-(std::log(absl::Uniform(*mt, kEpsilon, 1.0f - kEpsilon))));

  return noise;
}
```

Sources: `[src/unigram_model.cc:79-88]`, `[src/unigram_model.h:98-101]()`

---

## 4. The Optimized Streaming Encoder (`EncodeOptimized`)
For standard deterministic tokenization (`Model::Encode`), SentencePiece implements an optimized streaming path that bypasses full `Lattice` object creation and heap allocations.

### Key Optimizations in `EncodeOptimized`
1. **Direct UTF-8 Parsing:** Operates directly on byte sequences without instantiating explicit multi-byte index vectors.
2. **Path Memorization:** Memoizes the best-scoring path state locally at each character offset.
3. **Reduced Struct Footprint:** Uses a lightweight internal state structure with fewer fields than `Lattice::Node`.
4. **Zero Lattice Overhead:** Omits calls to `Lattice::SetSentence()`, `PopulateNodes()`, and `Lattice::Viterbi()`.

```cpp
EncodeResult Model::EncodeOptimized(absl::string_view normalized) const;
```

Sources: `[src/unigram_model.h:157-168]()`

### Diagram: Tokenization Execution Path Mapping
Title: "Tokenization Execution Path"
```mermaid
graph TD
    subgraph "Natural Language Space"
      IN["NormalizedTextInput"]
    end

    subgraph "Code Entity Space"
      IN --> M["ModelInterface::Encode"]
      M --> UNIGRAM["sentencepiece::unigram::Model::Encode"]
      
      UNIGRAM --> OPT{"IsStandardEncode"}
      OPT -- Yes --> EO["Model::EncodeOptimized"]
      OPT -- No --> LAT["Lattice::SetSentence"]
      
      LAT --> POP["Model::PopulateNodes"]
      POP --> VIT["Lattice::Viterbi"]
      
      EO --> RES["EncodeResult"]
      VIT --> RES
    end
```
Sources: `[src/unigram_model.h:129-137]`, `[src/unigram_model.h:145-168]()`

---

## Summary of Core Unigram Classes and Functions

| Component | Symbol / Class | File Location | Role |
| :--- | :--- | :--- | :--- |
| **Search Space** | `sentencepiece::unigram::Lattice` | `[src/unigram_model.h:34-121]()` | DAG container for segmentation candidates. |
| **Node Element** | `sentencepiece::unigram::Lattice::Node` | `[src/unigram_model.h:39-48]()` | Represents a candidate piece with position and score. |
| **Block Allocator**| `sentencepiece::model::FreeList<T>` | `[src/freelist.h:28-85]()` | High-efficiency chunk allocator for lattice nodes. |
| **Decoding** | `Lattice::Viterbi()` | `[src/unigram_model.cc:185-217]()` | Computes the optimal single path via dynamic programming. |
| **Stochasticity**| `unigram::Gumbel()` | `[src/unigram_model.cc:79-88]()` | Generates Gumbel noise for randomized sampling. |
| **Fast Path** | `Model::EncodeOptimized()` | `[src/unigram_model.h:166-166]()` | Zero-allocation streaming Viterbi encoder. |

Sources: `[src/unigram_model.h:33-174]`, `[src/unigram_model.cc:79-217]`, `[src/freelist.h:28-85]()`

---

# Page: Model Protos and Specifications

# Model Protos and Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/options.md](doc/options.md)
- [doc/piece_constraints.md](doc/piece_constraints.md)
- [doc/special_symbols.md](doc/special_symbols.md)
- [python/src/sentencepiece/sentencepiece_model_pb2.py](python/src/sentencepiece/sentencepiece_model_pb2.py)
- [src/sentencepiece.proto](src/sentencepiece.proto)
- [src/sentencepiece_model.proto](src/sentencepiece_model.proto)
- [src/spec_parser.h](src/spec_parser.h)
- [src/spm_train_main.cc](src/spm_train_main.cc)

</details>



## Purpose and Scope

SentencePiece model files (typically `.model`) and client interaction structures are defined entirely using Protocol Buffers (`protobuf`). This design ensures that models are completely self-contained, storing not only the vocabulary weights and piece types, but also the exact training parameters (`TrainerSpec`) and normalization configurations (`NormalizerSpec`) used to build them. This section details the structural design of `src/sentencepiece_model.proto` and `src/sentencepiece.proto`, the configuration specification interfaces, text serialization utilities in `src/spec_parser.h`, and the extension mechanisms used for model metadata customization.

---

## 1. Core Model Protobuf Definition (`sentencepiece_model.proto`)

The primary file governing the binary representation of a trained SentencePiece model is `src/sentencepiece_model.proto`. The root message is `ModelProto`, which aggregates model metadata, vocabulary tokens, training configurations, and normalization rules.

### Structure of `ModelProto` and Sub-messages

*   **`ModelProto`**: The top-level message stored in every `.model` file. It contains a repeated list of `ModelProto::SentencePiece` entries, an embedded `TrainerSpec`, and an embedded `NormalizerSpec` [src/sentencepiece_model.proto:270-273]().
*   **`ModelProto::SentencePiece`**: Defines an individual token in the vocabulary. Each entry contains the subword string (`piece`), its score (log probability or frequency weight), and an enumeration type indicating its behavioral role [src/sentencepiece_model.proto:280-290]().
*   **Piece Types**:
    *   `NORMAL`: A regular subword piece [src/sentencepiece_model.proto:292]().
    *   `UNKNOWN`: Fallback token for out-of-vocabulary text (`<unk>`) [src/sentencepiece_model.proto:293]().
    *   `CONTROL`: Special routing or formatting tokens (`<s>`, `</s>`) [src/sentencepiece_model.proto:294]().
    *   `USER_DEFINED`: Explicitly protected symbols added via user configuration [src/sentencepiece_model.proto:295]().
    *   `BYTE`: Raw byte fallback pieces used when `byte_fallback` is active [src/sentencepiece_model.proto:296]().
    *   `UNUSED`: Pruned or reserved vocabulary slots [src/sentencepiece_model.proto:297]().

Title: ModelProto Schema Hierarchy
```mermaid
graph TD
    ModelProto["ModelProto (src/sentencepiece_model.proto)"] --> TrainerSpec["TrainerSpec (src/sentencepiece_model.proto)"]
    ModelProto --> NormalizerSpec["NormalizerSpec (src/sentencepiece_model.proto)"]
    ModelProto --> DenormalizerSpec["DenormalizerSpec (src/sentencepiece_model.proto)"]
    ModelProto --> SentencePieceArray["repeated SentencePiece pieces"]
    SentencePieceArray --> SentencePiece["ModelProto::SentencePiece (src/sentencepiece_model.proto)"]
    SentencePiece --> PieceType["enum Type: NORMAL, UNKNOWN, CONTROL, USER_DEFINED, BYTE, UNUSED"]
```
Sources: `[src/sentencepiece_model.proto:270-273](), [src/sentencepiece_model.proto:280-290](), [src/sentencepiece_model.proto:292-297]()`

---

## 2. Training and Normalization Specifications (`TrainerSpec` & `NormalizerSpec`)

The training parameters and normalization behaviors are captured inside `TrainerSpec` and `NormalizerSpec`, which are embedded directly into `ModelProto`.

### `TrainerSpec` Fields and Algorithm Configurations

`TrainerSpec` encodes hyperparameters across several functional categories:
*   **General Parameters**: `input` file paths, `input_format` (`text` or `tsv`), `model_prefix`, and `vocab_size` [src/sentencepiece_model.proto:36-57]().
*   **Algorithm Types**: Supports `UNIGRAM`, `BPE`, `WORD`, and `CHAR` via the `ModelType` enum [src/sentencepiece_model.proto:48-54]().
*   **Corpus Coverage & Limits**: `character_coverage` (default `0.9995`), `input_sentence_size`, `max_sentence_length`, and `hard_vocab_limit` [src/sentencepiece_model.proto:66-89](), [src/sentencepiece_model.proto:170]().
*   **Unigram Tuning**: `seed_sentencepiece_size`, `shrinking_factor` (default `0.75`), and `num_sub_iterations` [src/sentencepiece_model.proto:75-96]().
*   **Special Token Overrides**: `unk_id`, `bos_id`, `eos_id`, `pad_id`, and their respective string representations [src/sentencepiece_model.proto:189-206]().
*   **Piece Constraints**: `max_sentencepiece_length`, `split_by_unicode_script`, `split_by_number`, `split_by_whitespace`, `treat_whitespace_as_suffix`, `allow_whitespace_only_pieces`, `split_digits`, and `pretokenization_delimiter` [src/sentencepiece_model.proto:100-140](), [doc/piece_constraints.md:19-32]().
*   **Special Symbols**: `control_symbols`, `user_defined_symbols`, `required_chars` [src/sentencepiece_model.proto:153-163](), [doc/special_symbols.md:68-99]().

### `NormalizerSpec` Fields

`NormalizerSpec` controls text pre-processing before segmentation occurs:
*   `name`: Selects built-in rules like `nmt_nfkc`, `nfkc`, `nmt_nfkc_cf`, `nfkc_cf`, or `identity` [src/sentencepiece_model.proto:243]().
*   `precompiled_charsmap`: Stores the compiled normalization rules [src/sentencepiece_model.proto:244]().
*   `add_dummy_prefix`: Prepends a dummy whitespace meta-symbol (`▁`, U+2581) to ensure uniform tokenization at word boundaries [src/sentencepiece_model.proto:245]().
*   `remove_extra_whitespaces`: Collapses redundant spaces [src/sentencepiece_model.proto:246]().
*   `escape_whitespaces`: Replaces normal spaces with the meta-symbol `▁` (U+2581) [src/sentencepiece_model.proto:247]().
*   `normalization_rule_tsv`: Path to a custom mapping table [src/sentencepiece_model.proto:248]().

Title: Spec Parsing Pipeline and Code Entities
```mermaid
graph TD
    CLI_Flags["spm_train_main.cc (ABSL_FLAG)"] --> SpecParserMacros["spec_parser.h (PARSE_* Macros)"]
    Python_API["SentencePieceTrainer.train (Python)"] --> SpecParserMacros

    subgraph TrainerSpec_Parsing
        SpecParserMacros -- "Parse TrainerSpec fields" --> TrainerSpecProto[("TrainerSpec (sentencepiece_model.proto)")]
        TrainerSpecProto -- "Model Type" --> ModelTypeEnum[("ModelType {UNIGRAM, BPE, WORD, CHAR}")]
        TrainerSpecProto -- "Input/Output" --> InputOutputParams["input, input_format, model_prefix, vocab_size"]
        TrainerSpecProto -- "Training Params" --> TrainingParams["character_coverage, input_sentence_size, num_threads, num_sub_iterations, shrinking_factor"]
        TrainerSpecProto -- "Piece Constraints" --> PieceConstraints["max_sentencepiece_length, split_by_unicode_script, split_by_number, split_by_whitespace, split_digits, pretokenization_delimiter"]
        TrainerSpecProto -- "Special Symbols" --> SpecialSymbols["control_symbols, user_defined_symbols, unk_id, bos_id, eos_id, pad_id"]
    end

    subgraph NormalizerSpec_Parsing
        SpecParserMacros -- "Parse NormalizerSpec fields" --> NormalizerSpecProto[("NormalizerSpec (sentencepiece_model.proto)")]
        NormalizerSpecProto -- "Rule Selection" --> NormalizationRules["name, normalization_rule_tsv, denormalization_rule_tsv"]
        NormalizerSpecProto -- "Whitespace Handling" --> WhitespaceHandling["add_dummy_prefix, remove_extra_whitespaces, escape_whitespaces"]
    end

    TrainerSpecProto --> ModelFactory["ModelFactory::Create"]
    NormalizerSpecProto --> Normalizer["Normalizer (builder.h)"]
```
Sources: `[src/sentencepiece_model.proto:36-140](), [src/sentencepiece_model.proto:153-163](), [src/sentencepiece_model.proto:170](), [src/sentencepiece_model.proto:189-206](), [src/sentencepiece_model.proto:243-248](), [src/spm_train_main.cc:39-143](), [src/spec_parser.h:37-106](), [doc/piece_constraints.md:19-32](), [doc/special_symbols.md:68-99]()`

---

## 3. Client Output Protos (`sentencepiece.proto`)

While `sentencepiece_model.proto` defines internal model parameters, `src/sentencepiece.proto` defines structures returned to client applications during inference, such as token-to-text alignments and N-best hypotheses.

### `SentencePieceText` and `NBestSentencePieceText`

*   **`SentencePieceText`**: Manages the relationship between the client's raw input string (`text`) and the segmenting subwords (`pieces`) [src/sentencepiece.proto:22-25]().
    *   `SentencePiece` (nested message): Holds the token string (`piece`), vocabulary index (`id`), client-visible surface text (`surface`), and byte offset pointers (`begin`, `end`) [src/sentencepiece.proto:26-53]().
    *   *Guarantee*: The substring `text.substr(begin, end - begin)` always precisely matches `surface` [src/sentencepiece.proto:38-39]().
*   **`NBestSentencePieceText`**: Wraps a repeated list of `SentencePieceText` objects corresponding to N-best sampling outputs [src/sentencepiece.proto:73-75]().

Title: SentencePieceText Inference Output Mapping
```mermaid
graph TD
    InputText["User Input String"] --> SentencePieceProcessor["SentencePieceProcessor::Encode"]
    SentencePieceProcessor --> SentencePieceTextProto["SentencePieceText (sentencepiece.proto)"]

    SentencePieceTextProto --> TextString["text: string (original or postprocessed)"]
    SentencePieceTextProto --> PiecesList["repeated SentencePiece pieces"]
    SentencePieceTextProto --> ScoreFloat["score: float (for N-best)"]

    PiecesList --> IndividualPiece["SentencePiece (nested message)"]
    IndividualPiece --> PieceString["piece: string (internal token)"]
    IndividualPiece --> IDUint32["id: uint32 (vocabulary index)"]
    IndividualPiece --> SurfaceString["surface: string (client-visible text)"]
    IndividualPiece --> BeginUint32["begin: uint32 (byte offset start)"]
    IndividualPiece --> EndUint32["end: uint32 (byte offset end)"]

    SentencePieceProcessor -- "N-best encoding" --> NBestSentencePieceTextProto["NBestSentencePieceText (sentencepiece.proto)"]
    NBestSentencePieceTextProto --> NBestList["repeated SentencePieceText nbests"]
```
Sources: `[src/sentencepiece.proto:22-25](), [src/sentencepiece.proto:26-53](), [src/sentencepiece.proto:38-39](), [src/sentencepiece.proto:73-75]()`

---

## 4. Spec Parsing and Text Serialization (`spec_parser.h`)

To enable configuration via command-line flags and string inputs, SentencePiece provides parsing macros and printing utilities in `src/spec_parser.h`.

### Parsing Macros and `PrintProto`

`src/spec_parser.h` defines macro wrappers that map configuration flag strings to typed protobuf fields [src/spec_parser.h:37-106]():
*   `PARSE_STRING(param_name)` and `PARSE_BYTE(param_name)`: Sets string fields [src/spec_parser.h:37-41](), [src/spec_parser.h:51-55]().
*   `PARSE_REPEATED_STRING(param_name)`: Adds multiple string values from a CSV-formatted input [src/spec_parser.h:43-49]().
*   `PARSE_INT32(param_name)` / `PARSE_UINT64(param_name)` / `PARSE_DOUBLE(param_name)`: Parses numeric values using `absl::SimpleAtoi` and `absl::SimpleAtod` with error handling [src/spec_parser.h:57-85]().
*   `PARSE_BOOL(param_name)`: Parses boolean flags [src/spec_parser.h:87-95]().
*   `PARSE_ENUM(param_name, map_name)`: Validates and maps string arguments to protobuf enumeration values [src/spec_parser.h:97-106]().
*   `PrintProto`: Serializes `TrainerSpec` configurations into human-readable text representations using helper macros like `PRINT_PARAM` and `PRINT_ENUM` [src/spec_parser.h:114-126](), [src/spec_parser.h:128-161]().

Sources: `[src/spec_parser.h:37-161]()`

---

## 5. Model Metadata and Protobuf Extensions

All major messages within `src/sentencepiece_model.proto` reserve open extension ranges (`extensions 200 to max`) to allow third-party developers to embed custom metadata without breaking parser compatibility.

### Extensible Messages
*   `ModelProto` (Global model level) [src/sentencepiece_model.proto:300]()
*   `TrainerSpec` (Training configuration level) [src/sentencepiece_model.proto:233]()
*   `NormalizerSpec` (Normalization configuration level) [src/sentencepiece_model.proto:250]()
*   `ModelProto::SentencePiece` (Token level) [src/sentencepiece_model.proto:298]()

Custom metadata extensions (such as dataset versioning or author tags) can be defined in a separate `.proto` schema, compiled via `protoc`, and accessed dynamically via Python or C++ protobuf bindings. The core C++ `SentencePieceProcessor` ignores unrecognized extension ranges during deserialization, preserving full backward compatibility.

Sources: `[src/sentencepiece_model.proto:233](), [src/sentencepiece_model.proto:250](), [src/sentencepiece_model.proto:298](), [src/sentencepiece_model.proto:300]()`

---

# Page: Programming Interfaces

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

# Page: C++ API

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/sentencepieceConfig.cmake.in](cmake/sentencepieceConfig.cmake.in)
- [doc/cpp.md](doc/cpp.md)
- [src/ret_check.h](src/ret_check.h)
- [src/sentencepiece_trainer.cc](src/sentencepiece_trainer.cc)
- [src/sentencepiece_trainer.h](src/sentencepiece_trainer.h)
- [src/sentencepiece_trainer_test.cc](src/sentencepiece_trainer_test.cc)

</details>



This document provides a comprehensive guide to the C++ API of SentencePiece, which forms the core implementation of the library. For Python bindings, see [Python Bindings](#3.2). For command-line tools, see [Command Line Tools](#3.3).

## Overview

The SentencePiece C++ API provides efficient methods for text tokenization (encoding) and detokenization (decoding) using various model types. It is designed to be thread-safe, memory-efficient, and easy to integrate into larger applications.

```mermaid
graph TD
    subgraph "Core_API_Classes"
        SentencePieceProcessor["sentencepiece::SentencePieceProcessor"]
        ImmutableSentencePieceText["sentencepiece::ImmutableSentencePieceText"]
        Status["absl::Status"]
    end
    
    subgraph "Data_Flow"
        InputText["Input Text"]
        TokenizedOutput["Tokenized Output"]
        
        InputText -->|"Encode()"| SentencePieceProcessor
        SentencePieceProcessor -->|"Return tokens or ids"| TokenizedOutput
        TokenizedOutput -->|"Decode()"| SentencePieceProcessor
        SentencePieceProcessor -->|"Return text"| InputText
    end
    
    SentencePieceProcessor -->|"Returns"| Status
    SentencePieceProcessor -->|"Produces"| ImmutableSentencePieceText
```
Sources: [src/sentencepiece_processor.h:140-193](), [src/sentencepiece_processor.cc:90-169]()

## Main Components

### SentencePieceProcessor Class

The `SentencePieceProcessor` class is the main interface for tokenization and detokenization operations. It provides methods to load models, encode text into tokens or IDs, and decode tokens or IDs back to text.

```mermaid
classDiagram
    class SentencePieceProcessor {
        -std::unique_ptr<ModelProto> model_proto_
        -std::unique_ptr<ModelInterface> model_
        -std::unique_ptr<normalizer::Normalizer> normalizer_
        -std::unique_ptr<normalizer::Normalizer> denormalizer_
        +Load(filename) absl::Status
        +Load(model_proto) absl::Status
        +LoadFromSerializedProto(serialized) absl::Status
        +status() absl::Status const
        +SetEncodeExtraOptions(extra_option) absl::Status
        +SetDecodeExtraOptions(extra_option) absl::Status
        +Encode(input, pieces*) absl::Status const
        +Encode(input, ids*) absl::Status const
        +Decode(pieces, detokenized*) absl::Status const
        +Decode(ids, detokenized*) absl::Status const
        +NBestEncode(input, nbest_size, pieces*) absl::Status const
        +SampleEncode(input, nbest_size, alpha, pieces*) absl::Status const
        +GetPieceSize() int const
        +PieceToId(piece) int const
        +IdToPiece(id) const std::string&
        +GetScore(id) float const
        +IsUnknown(id) bool const
        +IsControl(id) bool const
        +IsUnused(id) bool const
        +IsByte(id) bool const
        +unk_id() int const
        +bos_id() int const
        +eos_id() int const
        +pad_id() int const
        +Normalize(input, normalized*) absl::Status const
        +Normalize(input, normalized*, norm_to_orig*) absl::Status const
    }
```
Sources: [src/sentencepiece_processor.h:140-320](), [src/sentencepiece_processor.cc:90-169]()

### Status Handling

SentencePiece uses Abseil's `absl::Status` class for error handling. Most methods return an `absl::Status` object that can be checked for success or failure using `.ok()`. Internal checks make heavy use of `RET_CHECK` macros [src/ret_check.h:21-34]().

```cpp
// Status usage example
absl::Status status = processor.Load("model.model");
if (!status.ok()) {
    // Handle error
    std::cerr << status.message() << std::endl;
} else {
    // Proceed with using the processor
}

// Alternative style with chaining
processor.Load("model.model").IgnoreError();
```
Sources: [src/sentencepiece_processor.h:165-166](), [src/sentencepiece_processor.cc:181-190](), [src/ret_check.h:21-34]()

### SentencePieceText and ImmutableSentencePieceText

The `SentencePieceText` class (defined in `sentencepiece.proto`) holds detailed information about tokenized text, including token boundaries and original text. The `ImmutableSentencePieceText` class provides a read-only wrapper around this with a more user-friendly interface.

```mermaid
classDiagram
    class ImmutableSentencePieceText {
        -const SentencePieceText* spt_
        -std::shared_ptr<SentencePieceText> rep_
        +pieces() vector~ImmutableSentencePieceText_ImmutableSentencePiece~
        +pieces_size() size_t
        +text() string
        +score() float
        +SerializeAsString() string
        +mutable_proto() SentencePieceText*
    }
    
    class ImmutableSentencePieceText_ImmutableSentencePiece {
        -const SentencePieceText_SentencePiece* sp_
        +piece() string
        +surface() string
        +id() uint32_t
        +begin() uint32_t
        +end() uint32_t
    }
    
    ImmutableSentencePieceText --> ImmutableSentencePieceText_ImmutableSentencePiece
```
Sources: [src/sentencepiece_processor.h:85-144](), [src/sentencepiece_processor.cc:573-612]()

## Basic Usage

### Loading a Model

```cpp
#include "sentencepiece_processor.h"

sentencepiece::SentencePieceProcessor processor;

// Load from file
auto status = processor.Load("path/to/model.model");
if (!status.ok()) {
    std::cerr << status.message() << std::endl;
    return -1;
}

// Alternative: Load from serialized protobuf
std::string serialized_model = ...;
processor.LoadFromSerializedProto(serialized_model);
```
Sources: [src/sentencepiece_processor.h:145-164](), [src/sentencepiece_processor.cc:90-111]()

### Text Tokenization (Encoding)

```cpp
// Encode into string pieces
std::vector<std::string> pieces;
processor.Encode("Hello world.", &pieces);

// Encode into integer IDs
std::vector<int> ids;
processor.Encode("Hello world.", &ids);
```
Sources: [src/sentencepiece_processor.h:178-184](), [src/sentencepiece_processor.cc:190-210]()

### Text Detokenization (Decoding)

```cpp
// Decode from string pieces
std::string detokenized;
processor.Decode({"▁Hello", "▁world", "."}, &detokenized);

// Decode from integer IDs
processor.Decode({151, 88, 21}, &detokenized);
```
Sources: [src/sentencepiece_processor.h:186-193](), [src/sentencepiece_processor.cc:211-230]()

## Advanced Usage

### N-Best Encoding

N-Best encoding returns multiple tokenization candidates for a given input.

```cpp
// N-Best encoding into string pieces
std::vector<std::vector<std::string>> nbest_pieces;
processor.NBestEncode("Hello world.", 5, &nbest_pieces);

// N-Best encoding into integer IDs
std::vector<std::vector<int>> nbest_ids;
processor.NBestEncode("Hello world.", 5, &nbest_ids);
```
Sources: [src/sentencepiece_processor.h:198-205](), [src/sentencepiece_processor.cc:231-250]()

### Sampling-Based Encoding

Sampling-based encoding introduces randomness to tokenization, which can be useful for data augmentation and robustness.

```cpp
// Sample encoding into string pieces
std::vector<std::string> sampled_pieces;
processor.SampleEncode("Hello world.", 5, 0.1, &sampled_pieces);

// Sample encoding into integer IDs
std::vector<int> sampled_ids;
processor.SampleEncode("Hello world.", 5, 0.1, &sampled_ids);
```
Sources: [src/sentencepiece_processor.h:207-219](), [src/sentencepiece_processor.cc:251-270]()

### Advanced Encoding/Decoding with SentencePieceText

For more detailed tokenization information, you can use the `SentencePieceText` interface.

```cpp
// Encode with detailed token information
sentencepiece::SentencePieceText spt;
processor.Encode("Hello world.", &spt);

// Access token information
for (const auto& piece : spt.pieces()) {
    std::cout << "Token: " << piece.piece() 
              << ", ID: " << piece.id()
              << ", Surface: " << piece.surface()
              << ", Position: [" << piece.begin() << "," << piece.end() << "]"
              << std::endl;
}
```
Sources: [src/sentencepiece_processor.h:72-83](), [src/sentencepiece_processor.cc:190-220]()

### Normalization

```cpp
// Normalize text according to the model's normalizer
std::string normalized;
processor.Normalize("ＨＥＬＬＯ　ＷＯＲＬＤ．", &normalized);

// Normalize with character mapping
std::vector<size_t> norm_to_orig;
processor.Normalize("ＨＥＬＬＯ　ＷＯＲＬＤ．", &normalized, &norm_to_orig);
```
Sources: [src/sentencepiece_processor.h:268-278]()

## Complete Processing Flow

The following diagram illustrates the complete text processing flow in SentencePiece:

```mermaid
flowchart LR
    subgraph "Encoding_Tokenization"
        Input["Raw Text"] -->|"1. Normalize normalizer_"| Normalized["Normalized Text"]
        Normalized -->|"2. Tokenize model_"| TokenSequence["Token Sequence"]
        TokenSequence -->|"3. Convert to IDs"| IDSequence["ID Sequence"]
    end
    
    subgraph "Decoding_Detokenization"
        IDSequence2["ID Sequence"] -->|"1. Convert to Tokens"| TokenSequence2["Token Sequence"]
        TokenSequence2 -->|"2. Concatenate"| NormalizedText["Normalized Text"]
        NormalizedText -->|"3. Denormalize denormalizer_"| Output["Original Text"]
    end
    
    IDSequence --> IDSequence2
```
Sources: [src/sentencepiece_processor.cc:165-220]()

## Utility Methods

The `SentencePieceProcessor` provides various utility methods for working with tokens and IDs:

```cpp
// Get vocabulary size
int vocab_size = processor.GetPieceSize();

// Convert between pieces and IDs
int id = processor.PieceToId("▁Hello");
std::string piece = std::string(processor.IdToPiece(151));

// Get token score (log probability)
float score = processor.GetScore(151);

// Check token types
bool is_unknown = processor.IsUnknown(id);
bool is_control = processor.IsControl(id);
bool is_unused = processor.IsUnused(id);
bool is_byte = processor.IsByte(id);

// Get special token IDs
int unk_id = processor.unk_id();  // Unknown token
int bos_id = processor.bos_id();  // Beginning of sentence
int eos_id = processor.eos_id();  // End of sentence
int pad_id = processor.pad_id();  // Padding token
```
Sources: [src/sentencepiece_processor.h:280-320]()

## Thread Safety

The `SentencePieceProcessor` class is designed to be thread-safe after the model is loaded. Multiple threads can safely call encoding and decoding methods on the same processor instance without additional synchronization.
Sources: [src/sentencepiece_processor.h:140-320]()

## Extra Options

SentencePiece supports various extra options for encoding and decoding:

```cpp
// Set extra options for encoding
processor.SetEncodeExtraOptions("bos:eos");  // Add beginning and end of sentence tokens

// Set extra options for decoding
processor.SetDecodeExtraOptions("reverse");  // Reverse the order of tokens
```
Sources: [src/sentencepiece_processor.h:169-174](), [src/sentencepiece_processor.cc:171-179]()

## Training a Model (`SentencePieceTrainer`)

The `SentencePieceTrainer` class provides static methods to train new models [src/sentencepiece_trainer.h:89-168](). It supports various ways to specify training parameters, including command-line argument strings, key-value maps, and structured `TrainerComponents` [src/sentencepiece_trainer.h:60-87]().

```mermaid
classDiagram
    class SentencePieceTrainer {
        +Train(components) absl::Status static
        +Train(args, components) absl::Status static
        +Train(kwargs, components) absl::Status static
        +Train(trainer_spec, sentence_iterator) absl::Status static
        +Train(trainer_spec, normalizer_spec, sentence_iterator) absl::Status static
        +Train(trainer_spec, normalizer_spec, denormalizer_spec, sentence_iterator) absl::Status static
        +Train(args, sentence_iterator) absl::Status static
        +Train(kwargs, sentence_iterator) absl::Status static
        +Train(args, sentences) absl::Status static
        +Train(kwargs, sentences) absl::Status static
    }

    class TrainerComponents {
        +SentenceIterator* sentence_iterator
        +Pretokenizer pretokenizer
        +bool allow_inconsistent_pretokenization
        +mutable_trainer_spec() TrainerSpec*
        +trainer_spec() const TrainerSpec&
        +mutable_normalizer_spec() NormalizerSpec*
        +normalizer_spec() const NormalizerSpec&
        +mutable_denormalizer_spec() NormalizerSpec*
        +denormalizer_spec() const NormalizerSpec&
    }

    class SentenceIterator {
        <<interface>>
        +done() bool const
        +Next() void
        +value() const std::string&
        +status() absl::Status const
    }

    SentencePieceTrainer ..> TrainerComponents
    TrainerComponents ..> SentenceIterator
```
Sources: [src/sentencepiece_trainer.h:47-168](), [src/sentencepiece_trainer.cc:131-180]()

### Using a Command-Line Flag String

```cpp
#include "sentencepiece_trainer.h"

const auto status = sentencepiece::SentencePieceTrainer::Train(
    "--input=data/botchan.txt --model_prefix=m --vocab_size=1000");
if (!status.ok()) {
    std::cerr << "Training failed: " << status.message() << std::endl;
}
```
Sources: [src/sentencepiece_trainer.h:137-141](), [src/sentencepiece_trainer_test.cc:60-67]()

### Using a Key-Value Map

```cpp
#include "sentencepiece_trainer.h"

const auto status = sentencepiece::SentencePieceTrainer::Train({
    {"input", "data/botchan.txt"},
    {"model_prefix", "m"},
    {"vocab_size", "1000"},
    {"model_type", "unigram"},
}, sentencepiece::TrainerComponents{});
if (!status.ok()) {
    std::cerr << "Training failed: " << status.message() << std::endl;
}
```
Sources: [src/sentencepiece_trainer.h:144-152](), [src/sentencepiece_trainer_test.cc:138-142]()

### Using `TrainerComponents`

For programmatic control—such as streaming sentences via `SentenceIterator`, attaching a custom `Pretokenizer`, or writing the trained `ModelProto` directly to memory without creating files on disk—use the `TrainerComponents` overload.

```cpp
#include "sentencepiece_trainer.h"
#include "sentencepiece_model.pb.h"

class MySentenceIterator : public sentencepiece::SentenceIterator {
 public:
  MySentenceIterator(const std::vector<std::string>& sentences) : sentences_(sentences) {}
  bool done() const override { return index_ >= sentences_.size(); }
  void Next() override { ++index_; }
  const std::string& value() const override { return sentences_[index_]; }
  absl::Status status() const override { return absl::OkStatus(); }

 private:
  const std::vector<std::string>& sentences_;
  size_t index_ = 0;
};

// Example usage:
sentencepiece::TrainerComponents components;
components.mutable_trainer_spec()->set_model_prefix("my_model");
components.mutable_trainer_spec()->set_vocab_size(1000);

std::vector<std::string> training_data = {"This is a sentence.", "Another sentence here."};
MySentenceIterator iterator(training_data);
components.sentence_iterator = &iterator;

std::string serialized_model_proto;
const auto status = sentencepiece::SentencePieceTrainer::Train(components, &serialized_model_proto);
if (!status.ok()) {
    std::cerr << "Training failed: " << status.message() << std::endl;
}
```
Sources: [src/sentencepiece_trainer.h:59-87](), [src/sentencepiece_trainer.cc:65-160]()

## ThreadPool and Batch Processing

SentencePiece provides a `ThreadPool` class for concurrent execution of tasks. This can be used with the `RunBatch` utility function to process multiple inputs in parallel.

```mermaid
classDiagram
    class ThreadPool {
        +ThreadPool(num_threads)
        +Schedule(func) void
        +num_threads() size_t const
    }

    class RunBatch {
        +RunBatch(total_tasks, task_func, pool) absl::Status static
    }

    ThreadPool <.. RunBatch : uses
```
Sources: [src/sentencepiece_processor.h:100-134]()

```cpp
#include "sentencepiece_processor.h"
#include <vector>
#include <string>
#include <iostream>

sentencepiece::SentencePieceProcessor processor;
processor.Load("path/to/model.model").IgnoreError();

std::vector<std::string> inputs = {"Hello world.", "This is a test.", "Another example."};
std::vector<std::vector<int>> outputs(inputs.size());

sentencepiece::ThreadPool pool(4);

auto status = sentencepiece::RunBatch(inputs.size(), [&](size_t i) {
  return processor.Encode(inputs[i], &outputs[i]);
}, pool);

if (!status.ok()) {
    std::cerr << "Batch encoding failed: " << status.message() << std::endl;
}
```
Sources: [src/sentencepiece_processor.h:100-134](), [src/sentencepiece_processor.cc:1-50]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/botchan_en_bpe_1000.model](data/botchan_en_bpe_1000.model)
- [data/botchan_en_unigram_1000.model](data/botchan_en_unigram_1000.model)
- [data/wagahaiwa_nekodearu_ja_bpe_byte_2000.model](data/wagahaiwa_nekodearu_ja_bpe_byte_2000.model)
- [python/src/sentencepiece/__init__.py](python/src/sentencepiece/__init__.py)
- [python/src/sentencepiece/__init__.pyi](python/src/sentencepiece/__init__.pyi)
- [python/src/sentencepiece/sentencepiece_pb2.py](python/src/sentencepiece/sentencepiece_pb2.py)
- [python/src/sentencepiece/sentencepiece_pybind.cc](python/src/sentencepiece/sentencepiece_pybind.cc)
- [python/test/gil_release_test.py](python/test/gil_release_test.py)
- [python/test/kyoto_ja_unigram_8000.model](python/test/kyoto_ja_unigram_8000.model)
- [python/test/numpy_test.py](python/test/numpy_test.py)
- [python/test/sentencepiece_test.py](python/test/sentencepiece_test.py)
- [python/tools/gen_stubs.py](python/tools/gen_stubs.py)

</details>



This page details the Python bindings for SentencePiece, implemented via a modern Pybind11 extension module (`_sentencepiece`) paired with a Python-side wrapper layer (`sentencepiece/__init__.py`). These bindings map high-level tokenization, training, normalization, and deserialization operations directly to the underlying C++ classes (`sentencepiece::SentencePieceProcessor`, `sentencepiece::SentencePieceTrainer`, `sentencepiece::Normalizer`), supporting efficient NumPy integration, batched execution, and GIL release during heavy computations.

Sources: [python/src/sentencepiece/sentencepiece_pybind.cc:1-85](), [python/src/sentencepiece/__init__.py:1-122]()

## Architecture and Pybind11 Extension

The Python package structure bridges Python calls to C++ routines using Pybind11 bindings defined in `[python/src/sentencepiece/sentencepiece_pybind.cc]()`. C++ exceptions (such as `absl::Status`) are translated into appropriate Python exceptions (`RuntimeError`, `IndexError`, `ValueError`) via a custom exception translator [python/src/sentencepiece/sentencepiece_pybind.cc:76-94](). Input strings are processed without extra copies using `PyInputStringView` [python/src/sentencepiece/sentencepiece_pybind.cc:33-48]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PythonUserAPI["PythonUserAPI"] --> PythonWrapper["sentencepiece/__init__.py"]
    end

    subgraph "CodeEntitySpace"
        PythonWrapper --> PSP["SentencePieceProcessor [python/src/sentencepiece/__init__.py:18]"]
        PSP --> DISP["_ENCODE_DISPATCH [python/src/sentencepiece/__init__.py:63]"]
        DISP --> PCC["_sentencepiece [python/src/sentencepiece/sentencepiece_pybind.cc:1]"]
        PCC --> EXC["RegisterExceptionTranslator [python/src/sentencepiece/sentencepiece_pybind.cc:76]"]
        PCC --> SITER["PySentenceIterator [python/src/sentencepiece/sentencepiece_pybind.cc:98]"]
        PCC --> SPP["sentencepiece::SentencePieceProcessor [src/sentencepiece_processor.h]"]
        PCC --> SPT["sentencepiece::SentencePieceTrainer [src/sentencepiece_trainer.h]"]
    end
```

Title: "Python Binding Architecture and Code Entity Mapping"

Sources: [python/src/sentencepiece/sentencepiece_pybind.cc:1-141](), [python/src/sentencepiece/__init__.py:63-136]()

## High-Level Wrapper Dispatch Tables

The user-facing `SentencePieceProcessor` class in `[python/src/sentencepiece/__init__.py]()` delegates encoding and decoding operations through static dispatch dictionaries (`_ENCODE_DISPATCH` and `_DECODE_DISPATCH`). These tables map input formats (single sequence vs. batch) and requested return types to specific low-level C++ methods exported by the `_sentencepiece` extension module.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        EncodeCall["EncodeCall"] --> DispatchLogic["DispatchLogic"]
    end

    subgraph "CodeEntitySpace"
        EncodeCall --> IsBatch{"is_batch?"}
        IsBatch -->|False| EncTable["_ENCODE_DISPATCH [python/src/sentencepiece/__init__.py:63]"]
        IsBatch -->|True| EncTable
        EncTable -->|int| MId["_EncodeAsIds [python/src/sentencepiece/__init__.py:66]"]
        EncTable -->|str/bytes| MPiece["_EncodeAsPieces [python/src/sentencepiece/__init__.py:67]"]
        EncTable -->|proto/serialized_proto| MProto["_EncodeAsSerializedProto [python/src/sentencepiece/__init__.py:69]"]
        EncTable -->|numpy| MBuffer["_EncodeAsBuffer [python/src/sentencepiece/__init__.py:72]"]
    end
```

Title: "Encoding and Decoding Dispatch Routing"

Sources: [python/src/sentencepiece/__init__.py:56-122]()

## Return Types and NumPy/Proto Integration

`SentencePieceProcessor` supports multiple return types specified via `return_type` or `out_type`:
* `int`: Returns token IDs [python/test/numpy_test.py:21]().
* `str` / `bytes`: Returns decoded text or piece strings [python/src/sentencepiece/__init__.py:67-68]().
* `'serialized_proto'`: Returns raw serialized protocol buffer bytes [python/src/sentencepiece/__init__.py:69]().
* `'proto'`: Parses serialized bytes into Python protobuf objects (`SentencePieceText` or `NBestSentencePieceText`) via `_load_protobuf()` [python/src/sentencepiece/__init__.py:14-25]().
* `'numpy'`: Integrates with NumPy via `_load_numpy()` [python/src/sentencepiece/__init__.py:30-42](), returning read-only `np.ndarray` objects (`np.int32`) directly from internal buffers without data copying (`_EncodeAsBuffer`, `_EncodeAsBufferBatch`) [python/test/numpy_test.py:26-36](). Downcasting from `np.int64` is handled safely during decoding [python/test/numpy_test.py:93-99]().
* `'offset_mapping'`: Returns dictionary mapping text, IDs, pieces, and character start/end offsets [python/test/sentencepiece_test.py:131-136]().

Sources: [python/src/sentencepiece/__init__.py:14-48](), [python/test/numpy_test.py:17-173](), [python/test/sentencepiece_test.py:122-126]()

## GIL Release and Thread Safety

To ensure that multi-threaded batch operations and parallel tokenization routines do not block the Python interpreter, heavy compute-bound C++ methods release the Global Interpreter Lock (GIL). Background validation of GIL release behavior is verified in `[python/test/gil_release_test.py]()`, ensuring concurrent heartbeat threads maintain execution during `Encode`, `Decode`, and `ParallelEncode` operations [python/test/gil_release_test.py:110-124]().

Sources: [python/test/gil_release_test.py:23-128]()

## Type Stubs and Maintenance

Static type annotations are provided in `[python/src/sentencepiece/__init__.pyi]()`. This stub file is validated and generated using `[python/tools/gen_stubs.py]()`, which introspects live runtime classes and functions from the built `sentencepiece` module and combines them with curated type signatures [python/tools/gen_stubs.py:16-37]().

Sources: [python/src/sentencepiece/__init__.pyi:1-80](), [python/tools/gen_stubs.py:16-151]()

## Test Suite

Comprehensive test coverage is maintained across several modules:
* `[python/test/sentencepiece_test.py]()`: Tests loading models, roundtrips, decoding invalid IDs, batch edge cases with leading empty sequences, and sampling [python/test/sentencepiece_test.py:75-176]().
* `[python/test/numpy_test.py]()`: Validates NumPy array zero-copy encoding, dtype downcasting, read-only buffer enforcement, and non-contiguous slice handling [python/test/numpy_test.py:12-173]().
* `[python/test/gil_release_test.py]()`: Confirms proper GIL release during execution [python/test/gil_release_test.py:110-124]().

Sources: [python/test/sentencepiece_test.py:1-176](), [python/test/numpy_test.py:1-173](), [python/test/gil_release_test.py:1-128]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cli.md](doc/cli.md)
- [doc/model_proto.md](doc/model_proto.md)
- [doc/normalization.md](doc/normalization.md)
- [python/tokenizer_comparison_cheat_sheet.md](python/tokenizer_comparison_cheat_sheet.md)
- [src/char_model_trainer_test.cc](src/char_model_trainer_test.cc)
- [src/spm_decode_main.cc](src/spm_decode_main.cc)
- [src/spm_encode_main.cc](src/spm_encode_main.cc)
- [src/spm_eval_main.cc](src/spm_eval_main.cc)
- [src/spm_export_vocab_main.cc](src/spm_export_vocab_main.cc)
- [src/spm_normalize_main.cc](src/spm_normalize_main.cc)
- [src/word_model_trainer_test.cc](src/word_model_trainer_test.cc)

</details>



This document provides detailed documentation of the command line tools included with SentencePiece (`spm_train`, `spm_encode`, `spm_decode`, `spm_normalize`, `spm_export_vocab`, `spm_eval`, and `compile_charsmap`). These tools allow you to train tokenization models, encode text into tokens, decode tokens back to text, normalize raw text, evaluate model likelihood, and export vocabulary information. For information about using SentencePiece programmatically via its APIs, see [C++ API](#3.1) and [Python Bindings](#3.2).

Sources: `[src/spm_encode_main.cc:34-161]()`, `[doc/cli.md:1-113]()`, `[src/spm_normalize_main.cc:28-113]()`

---

## Overview and Code Entity Mapping

The command line tools act as thin wrapper binaries over core C++ classes such as `sentencepiece::SentencePieceTrainer`, `sentencepiece::SentencePieceProcessor`, `sentencepiece::normalizer::Normalizer`, and protocol buffer definitions like `sentencepiece::TrainerSpec` and `sentencepiece::NormalizerSpec`.

```mermaid
title "Command Line Tool to Code Entity Mapping"
flowchart TB
    subgraph NaturalLanguageSpace["Command Line Binaries"]
        CLI_Train["spm_train"]
        CLI_Encode["spm_encode"]
        CLI_Decode["spm_decode"]
        CLI_Normalize["spm_normalize"]
        CLI_Vocab["spm_export_vocab"]
        CLI_Eval["spm_eval"]
        CLI_CompileCharsmap["compile_charsmap"]
    end

    subgraph CodeEntitySpace["C++ Core Classes and Functions"]
        TrainerClass["sentencepiece::SentencePieceTrainer::Train()"]
        ProcessorClass["sentencepiece::SentencePieceProcessor"]
        NormalizerClass["sentencepiece::normalizer::Normalizer"]
        BuilderClass["sentencepiece::normalizer::Builder::DecompileCharsMap()"]
        ModelProtoMsg["sentencepiece::ModelProto"]
    end

    CLI_Train --> TrainerClass
    CLI_Encode --> ProcessorClass
    CLI_Decode --> ProcessorClass
    CLI_Normalize --> NormalizerClass
    CLI_Normalize --> BuilderClass
    CLI_Vocab --> ModelProtoMsg
    CLI_Eval --> ProcessorClass
    CLI_CompileCharsmap --> BuilderClass

    TrainerClass --> ModelProtoMsg
    ProcessorClass --> ModelProtoMsg
```

Sources: `[src/spm_encode_main.cc:34-50]()`, `[src/spm_decode_main.cc:29-35]()`, `[src/spm_normalize_main.cc:29-49]()`, `[src/spm_export_vocab_main.cc:26-30]()`, `[src/spm_eval_main.cc:17-148]()`, `[doc/cli.md:1-113]()`

---

## spm_train

The `spm_train` tool builds a tokenization model from a raw text or TSV corpus by constructing a `TrainerSpec` populated with user-provided Abseil flags and invoking `sentencepiece::SentencePieceTrainer::Train()` `[doc/cli.md:11-28]()`. It supports multiple model types including unigram, BPE, word, and char models `[doc/cli.md:26]`.

### Basic Usage

```bash
spm_train --input=<input_file> --model_prefix=<model_name> --vocab_size=<vocab_size> [options]
```

### Primary Parameters and Flags

| Flag                         | Description                                                      | Default                  |
|------------------------------|------------------------------------------------------------------|--------------------------|
| `--input`                    | Comma-separated list of input corpus files                       | `""`                     |
| `--input_format`             | Input format: `text` or `tsv`                                    | `text`                   |
| `--model_prefix`             | Output model file prefix (`.model` and `.vocab`)                 | `""`                     |
| `--model_type`               | Algorithm: `unigram`, `bpe`, `word`, or `char`                   | `unigram`                |
| `--vocab_size`               | Desired vocabulary size                                          | 8000                     |
| `--character_coverage`       | Character coverage ratio to determine the character set          | 0.9995                   |
| `--normalization_rule_name` | Normalization rule name (`nfkc`, `identity`, or `nmt_nfkc`)     | `nmt_nfkc`               |
| `--normalization_rule_tsv`  | Path to custom normalization rule TSV file                      | `""`                     |
| `--byte_fallback`            | Decompose unknown pieces into UTF-8 bytes                       | false                    |

Sources: `[doc/cli.md:19-28]`, `[doc/normalization.md:19-23]()`

### Implementation Details

Internally, configuration arguments are parsed via Abseil flags, filled into a `TrainerSpec` protobuf message, and passed to the trainer interface `[src/word_model_trainer_test.cc:46-58]()`. Multi-threaded sentence loading, sharding, and EM iterations are handled concurrently `[doc/cli.md:20-27]()`.

#### Internal Data Flow:

```mermaid
title "spm_train Internal Process Flow"
flowchart LR
    InputFiles["Raw Text / TSV Input files"]
    TrainerSpecBuilder["CommandLine Args => TrainerSpec Proto"]
    Trainer["sentencepiece::SentencePieceTrainer"]
    ModelFile["Output files (.model, .vocab)"]

    InputFiles --> TrainerSpecBuilder --> Trainer
    Trainer --> ModelFile
```

Sources: `[src/word_model_trainer_test.cc:34-60]()`, `[doc/cli.md:11-28]()`

---

## spm_encode

The `spm_encode` tool (`src/spm_encode_main.cc`) tokenizes input text files or streams according to a trained SentencePiece model `[src/spm_encode_main.cc:34-161]()`. It supports outputting pieces, IDs, N-best lists, and sampling formulations for subword regularization `[src/spm_encode_main.cc:36-37]()`.

### Basic Usage

```bash
spm_encode --model=<model_file> --output_format=<format> [--input=<input_file>] [options]
```

### Primary Parameters and Flags

| Flag                     | Description                                                                 | Default           |
|--------------------------|-----------------------------------------------------------------------------|-------------------|
| `--model`               | Model file name                                                             | `""`              |
| `--input`               | Input filename (reads from stdin if empty)                                 | `""`              |
| `--output`              | Output filename (writes to stdout if empty)                                | `""`              |
| `--output_format`       | Output format (`piece`, `id`, `sample_piece`, `sample_id`, `nbest_piece`, `nbest_id`) | `piece`            |
| `--extra_options`       | Colon-separated encoder extra options (e.g., `reverse:bos:eos`)             | `""`              |
| `--nbest_size`          | N-best size for sampling or N-best segmentation                             | 10                |
| `--alpha`               | Smoothing parameter for sampling (sampling temperature)                     | 0.5               |
| `--random_seed`         | Random generator seed for sampling                                          | Max uint32 value   |
| `--generate_vocabulary` | Generate vocabulary frequency file instead of tokenizing                    | false             |

Sources: `[src/spm_encode_main.cc:34-49]()`

### Implementation Details

In `src/spm_encode_main.cc`, the tool loads the binary model using `sentencepiece::SentencePieceProcessor` and applies extra options via `sp.SetEncodeExtraOptions()` `[src/spm_encode_main.cc:79-81]()`. It processes input line-by-line using `sp.Encode()`, `sp.SampleEncode()`, or `sp.NBestEncode()` depending on the requested `--output_format` `[src/spm_encode_main.cc:107-140]()`.

#### Output Format Dispatch Logic:

```mermaid
title "spm_encode OutputFormat Control Flow"
flowchart LR
    Start["Input Line"]
    CheckGenVocab{"--generate_vocabulary?"}
    EncodePiece["Encode => pieces"]
    EncodeId["Encode => ids"]
    SamplePiece["SampleEncode => pieces"]
    SampleId["SampleEncode => ids"]
    NBestPiece["NBestEncode => nbest pieces"]
    NBestId["NBestEncode => nbest ids"]
    WriteOutput["Write encoded output"]

    Start --> CheckGenVocab
    CheckGenVocab -->|true| SamplePiece --> WriteOutput
    CheckGenVocab -->|false| Decision{"--output_format?"}
    Decision --> |"piece"| EncodePiece --> WriteOutput
    Decision --> |"id"| EncodeId --> WriteOutput
    Decision --> |"sample_piece"| SamplePiece --> WriteOutput
    Decision --> |"sample_id"| SampleId --> WriteOutput
    Decision --> |"nbest_piece"| NBestPiece --> WriteOutput
    Decision --> |"nbest_id"| NBestId --> WriteOutput
```

Sources: `[src/spm_encode_main.cc:99-144]()`

---

## spm_decode

The `spm_decode` tool (`src/spm_decode_main.cc`) restores raw text from sequences of SentencePiece token pieces or IDs `[src/spm_decode_main.cc:1-110]()`.

### Basic Usage

```bash
spm_decode --model=<model_file> --input_format=<format> [--input=<input_file>] [options]
```

### Primary Parameters and Flags

| Flag             | Description                              | Default    |
|------------------|------------------------------------------|------------|
| `--model`        | Model file name                          | `""`       |
| `--input`        | Input filename                          | `""`       |
| `--output`       | Output filename                         | `""`       |
| `--input_format` | Input format (`piece` or `id`)          | `piece`    |
| `--output_format`| Output format (currently only `string`) | `string`   |
| `--extra_options`| Colon-separated decoder extra options   | `""`       |

Sources: `[src/spm_decode_main.cc:28-34]()`

### Implementation Details

The tool loads the model via `SentencePieceProcessor::Load()` and tokenizes each whitespace-separated line from input files or stdin `[src/spm_decode_main.cc:53-55, 100-106]()`. It decodes token sequences using `sp.Decode()` and writes out the resulting string `[src/spm_decode_main.cc:78-91]()`.

Sources: `[src/spm_decode_main.cc:53-107]()`

---

## spm_normalize

The `spm_normalize` tool (`src/spm_normalize_main.cc`) applies text normalization rules independently of tokenization `[src/spm_normalize_main.cc:1-114]()`. It normalizes text according to embedded specifications or TSV rule files, or decompiles compiled charsmaps back to TSV format `[src/spm_normalize_main.cc:28-42]()`.

### Basic Usage

```bash
spm_normalize --model=<model_file> [--input=<input_file>] [--output=<output_file>] [options]
```

### Primary Parameters and Flags

| Flag                     | Description                                                                | Default        |
|--------------------------|----------------------------------------------------------------------------|----------------|
| `--model`               | Model file name to load normalization specs                               | `""`           |
| `--use_internal_normalization` | Use normalization rules encoded in model for SentencePiece segmentation | false          |
| `--normalization_rule_name` | Built-in normalization rule name (`nfkc`, `identity`)                   | `""`           |
| `--normalization_rule_tsv` | Custom normalization rule TSV file                                     | `""`           |
| `--decompile`            | Decompile compiled normalization charmap into TSV                        | false          |
| `--input`                | Input filename                                                           | `""`           |
| `--output`               | Output filename                                                          | `""`           |

Sources: `[src/spm_normalize_main.cc:28-41]()`

### Implementation Details

The normalizer spec is retrieved from the model proto or loaded directly via `SentencePieceTrainer::PopulateNormalizerSpec()` `[src/spm_normalize_main.cc:64-78]()`. If `--decompile` is specified, `sentencepiece::normalizer::Builder::DecompileCharsMap()` converts the binary precompiled charsmap into TSV `[src/spm_normalize_main.cc:88-92]`. Otherwise, `sentencepiece::normalizer::Normalizer` normalizes each input line `[src/spm_normalize_main.cc:94-110]`.

Sources: `[src/spm_normalize_main.cc:50-113]()`

---

## spm_export_vocab

The `spm_export_vocab` tool (`src/spm_export_vocab_main.cc`) extracts vocabulary pieces and associated scores or indices from a trained binary model `[src/spm_export_vocab_main.cc:1-60]()`.

### Basic Usage

```bash
spm_export_vocab --model=<model_file> --output=<output_file> [--output_format=vocab|syms]
```

### Primary Parameters and Flags

| Flag             | Description                                     | Default  |
|------------------|------------------------------------------------|----------|
| `--model`        | Input binary model file                         | `""`     |
| `--output`       | Output filename to write vocabulary             | `""`     |
| `--output_format`| Format of output: `vocab` (pieces and scores), `syms` (pieces and indices) | `vocab`  |

Sources: `[src/spm_export_vocab_main.cc:26-30]()`

### Implementation Details

The tool loads the model file into `SentencePieceProcessor` and iterates through `sp.model_proto().pieces()`, formatting either piece-score pairs (`vocab`) or piece-index pairs (`syms`) into the output file `[src/spm_export_vocab_main.cc:35-57]()`.

Sources: `[src/spm_export_vocab_main.cc:32-60]()`

---

## spm_eval

The `spm_eval` tool (`src/spm_eval_main.cc`) evaluates the exact raw log-likelihood, perplexity, compression ratios, and vocabulary coverage of a test corpus under a trained Unigram SentencePiece model `[src/spm_eval_main.cc:1-150]()`.

### Basic Usage

```bash
spm_eval --model=<model_file> --input=<input_file>
```

### Primary Parameters and Flags

| Flag    | Description         | Default  |
|---------|---------------------|----------|
| `--model` | Model file name    | `""`     |
| `--input` | Test corpus input file | `""` |

Sources: `[src/spm_eval_main.cc:17-18]()`

### Implementation Details

For each line in the test corpus, `sp.Encode()` computes token sequences and Viterbi scores via `sp.GetScore(id)` `[src/spm_eval_main.cc:51-67]()`. It calculates empirical unigram log-likelihood, byte-weighted perplexity, compression density in bytes per token, and vocabulary coverage percentages `[src/spm_eval_main.cc:70-108]()`.

Sources: `[src/spm_eval_main.cc:20-150]()`

---

## compile_charsmap

The `compile_charsmap` tool compiles Unicode normalization character maps from TSV sources into compact precompiled binary charsmaps embedded within `NormalizerSpec` `[doc/normalization.md:5-64]()`.

### Basic Usage

This tool is invoked during training or normalization spec population (`SentencePieceTrainer::PopulateNormalizerSpec`) to build binary lookup tables and headers `[src/spm_normalize_main.cc:68-75]()`.

### Implementation Details

It utilizes `sentencepiece::normalizer::Builder` to process normalization TSV mappings and compile them into dense state machines and serialization buffers.

Sources: `[src/spm_normalize_main.cc:47-48]()`, `[doc/normalization.md:35-64]()`

---

## End-to-End Data Flow and Code Execution

The following diagram illustrates the execution pathways and data flow across all command line binaries and their underlying C++ core classes:

```mermaid
title "Execution Data Flow Across CLI Binaries"
flowchart TD
    subgraph InputSpace ["Corpus / Token Files"]
        RawInput["Raw Text / TSV File"]
        TokenInput["Token Pieces / ID File"]
    end

    subgraph BinaryExecution ["Command Line Binaries"]
        TrainBin["spm_train"]
        EncodeBin["spm_encode"]
        DecodeBin["spm_decode"]
        NormalizeBin["spm_normalize"]
        ExportVocabBin["spm_export_vocab"]
        EvalBin["spm_eval"]
        CompileCharsmapBin["compile_charsmap"]
    end

    subgraph CoreExecution ["Core Execution Methods / Classes"]
        TrainerExec["sentencepiece::SentencePieceTrainer::Train()"]
        ProcessorEncodeExec["sentencepiece::SentencePieceProcessor::Encode()"]
        ProcessorDecodeExec["sentencepiece::SentencePieceProcessor::Decode()"]
        NormalizerExec["sentencepiece::normalizer::Normalizer"]
        BuilderExec["sentencepiece::normalizer::Builder"]
        ModelProto["sentencepiece::ModelProto"]
    end

    RawInput --> TrainBin --> TrainerExec --> ModelProto
    RawInput --> EncodeBin --> ProcessorEncodeExec --> ModelProto
    TokenInput --> DecodeBin --> ProcessorDecodeExec --> "Detokenized Text Output"
    RawInput --> NormalizeBin --> NormalizerExec
    NormalizeBin --> BuilderExec
    TrainerExec --> ExportVocabBin --> ModelProto
    RawInput --> EvalBin --> ProcessorEncodeExec
    CompileCharsmapBin --> BuilderExec
```

Sources: `[src/spm_encode_main.cc:34-161]()`, `[src/spm_decode_main.cc:29-110]()`, `[src/spm_normalize_main.cc:29-113]()`, `[src/spm_export_vocab_main.cc:26-30]()`, `[src/spm_eval_main.cc:17-148]()`, `[src/word_model_trainer_test.cc:46-59]()`

---

# Page: SentencePiece Lite Runtime

# SentencePiece Lite Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lite/README.md](lite/README.md)
- [lite/amalgamate.py](lite/amalgamate.py)
- [lite/cached_sentencepiece_lite.cc](lite/cached_sentencepiece_lite.cc)
- [lite/cached_sentencepiece_lite_test.cc](lite/cached_sentencepiece_lite_test.cc)
- [lite/sentencepiece_lite.cc](lite/sentencepiece_lite.cc)
- [lite/sentencepiece_lite.fbs](lite/sentencepiece_lite.fbs)
- [lite/sentencepiece_lite.h](lite/sentencepiece_lite.h)
- [lite/sentencepiece_lite_test.cc](lite/sentencepiece_lite_test.cc)
- [lite/sentencepiece_model_converters.h](lite/sentencepiece_model_converters.h)
- [lite/spm_to_fb_main.cc](lite/spm_to_fb_main.cc)

</details>



The SentencePiece Lite Runtime is a lightweight, zero-dependency C++20 library designed to execute tokenization directly on memory-mapped FlatBuffers model binaries (`.spm.fb`). This parent wiki page provides a high-level overview of its core goals, the FlatBuffers model format, performance characteristics, and primary components, linking to detailed child pages for deeper exploration.

Sources: [lite/sentencepiece_lite.h:18-46](), [lite/README.md:3-10]()

## 1. Goals and Design Principles

The SentencePiece Lite Runtime is built to provide essential tokenization primitives—including Unicode text normalization, raw input byte offset tracking, stochastic subword sampling (Gumbel Unigram & BPE Dropout), byte fallback, and safe boundary detection—without heavy external library dependencies.

Key design principles include:
* **Compact Footprint:** Implemented in under 2,000 lines of C++ code, compiling into a ~45 KB static binary (`libsentencepiece_lite.a` stripped) suitable for mobile apps and embedded systems.
* **Zero Dependencies:** Depends exclusively on the FlatBuffers runtime and standard C++20, avoiding runtime dependencies on Protobuf or Abseil.
* **Zero-Copy Startup:** Maps model binaries directly via `mmap`, reading vocabulary strings, scores, and offline Double-Array Trie (`Darts::DoubleArray`) structures in-place without heap allocations.
* **Amalgamation Support:** Provides a consolidated 2-file distribution (`dist/sentencepiece_lite.h` and `dist/sentencepiece_lite.cc`) with all dependencies inlined for drop-in compilation.

For a detailed discussion of the design principles and constraints, see [Lite Build and Amalgamation](#4.3) and [lite/sentencepiece_lite.h:32-46]().

Sources: [lite/sentencepiece_lite.h:18-46](), [lite/README.md:11-19]()

## 2. FlatBuffers Model Format

The runtime operates directly on FlatBuffers model binaries (`.spm.fb`) defined by `sentencepiece_lite.fbs`. This schema mirrors SentencePiece's configuration specifications while embedding precompiled Double-Array Trie blobs (`pieces_trie_blob`, `prefix_matcher_trie_blob`, `char_bigram_trie_blob`) for $O(1)$ lookups and fast boundary pre-tokenization.

Model conversion tools (such as `spm_to_fb_main.cc`) parse standard Protobuf `.model` files and generate the optimized FlatBuffers model binary. For a detailed breakdown of the schema structure and offline conversion utilities, see [FlatBuffers Model Format and Converters](#4.2).

Sources: [lite/README.md:4](), [lite/sentencepiece_lite.fbs:1-144](), [lite/spm_to_fb_main.cc:15-95]()

## 3. Performance

Engineering optimizations—such as zero-copy memory mapping, branchless Double-Array Trie transitions, and token caching—allow SentencePiece Lite to achieve high single-core encoding and decoding throughput compared to standard Protobuf-based runtimes.

### Single-Core Encoding Throughput Summary

| Engine | Model | Algorithm | Throughput (MB/s) |
| :--- | :--- | :---: | :---: |
| **SentencePiece Lite (Cached)** | LLM-jp-4 (196K) | Unigram | **53.01** |
| **SentencePiece Lite (Cached)** | Gemma 3 (256K) | BPE | **52.99** |
| **SentencePiece Lite** | Gemma 3 (256K) | BPE | **41.70** |
| **SentencePiece Lite (Cached)** | PLaMo-13B (64K) | Unigram | **30.37** |
| **SentencePiece Lite** | LLM-jp-4 (196K) | Unigram | **23.57** |
| SentencePiece | PLaMo-13B (64K) | Unigram | 17.47 |
| SentencePiece | LLM-jp-4 (196K) | Unigram | 15.98 |

For comprehensive benchmark results, dataset details, and resource footprint evaluations, see [Lite Runtime Internals](#4.1) and [lite/README.md:20-78]().

Sources: [lite/README.md:20-78]()

## 4. Core Components

The primary entry point for tokenization is `SentencePieceLiteProcessor`, which handles zero-copy model loading, normalization, encoding, and decoding. For repetitive input text blocks, `CachedSentencePieceLite` and `TokenCache` provide a high-performance caching layer.

```mermaid
graph TD
    InputText["InputText"] -->|Normalize/Encode| SPLP["sentencepiece::lite::SentencePieceLiteProcessor"]
    SPLP -->|Lookup| DA["sentencepiece::lite::DoubleArray"]
    InputText -->|Cached Encode| CSPL["sentencepiece::lite::CachedSentencePieceLite"]
    CSPL -->|Store/Retrieve| TC["sentencepiece::lite::TokenCache"]
    CSPL -->|Chunk Encode| SPLP
```
Title: "Tokenization Engine Code Entity Mapping"
Sources: [lite/sentencepiece_lite.h:154-177](), [lite/cached_sentencepiece_lite.cc:66-78]()

For detailed insights into encoding algorithms, Viterbi dynamic programming tables, BPE merge rules, and caching benchmarks, see [Lite Runtime Internals](#4.1).

Sources: [lite/sentencepiece_lite.h:157-177](), [lite/cached_sentencepiece_lite.cc:56-78]()

## 5. Build and Amalgamation

The Lite runtime supports flexible building via CMake and Bazel targets. Its amalgamation pipeline (`amalgamate.py`) merges header and source files, inlining FlatBuffers and `rapidhash` dependencies into a simple two-file distribution (`dist/sentencepiece_lite.h` and `dist/sentencepiece_lite.cc`).

```mermaid
graph TD
    ProtoModel["ModelProto (.model)"] -->|spm_to_fb_main.cc| Converter["sentencepiece::lite::ToFlatbuffer"]
    Converter -->|sentencepiece_lite.fbs| FlatBufferModel["FlatBufferModel (.spm.fb)"]
    SourceFiles["lite/sentencepiece_lite.cc"] -->|amalgamate.py| AmalgamatedDist["dist/sentencepiece_lite.cc"]
    HeaderFiles["lite/sentencepiece_lite.h"] -->|amalgamate.py| AmalgamatedHeader["dist/sentencepiece_lite.h"]
```
Title: "Conversion and Amalgamation Pipeline"
Sources: [lite/amalgamate.py:15](), [lite/spm_to_fb_main.cc:27-95](), [lite/sentencepiece_model_converters.h:118-120]()

For complete build instructions, compiler flags, and CI workflow setups, see [Lite Build and Amalgamation](#4.3).

Sources: [lite/amalgamate.py:15](), [lite/amalgamate.py:173-211]()

## Child Pages

* [Lite Runtime Internals](#4.1) — `sentencepiece_lite.cc/.h` encoding and decoding, normalization, byte fallback, sampling, token caching (`CachedSentencePieceLite`) and benchmarks/tests
* [FlatBuffers Model Format and Converters](#4.2) — `sentencepiece_lite.fbs` schema, `spm_to_fb_main` conversion tool and `sentencepiece_model_converters` for turning `.model` into `.spm.fb`
* [Lite Build and Amalgamation](#4.3) — `lite/CMakeLists.txt` and `BUILD.bazel` targets, the `amalgamate.py` 2-file distribution, and the lite CI workflow

---

# Page: Lite Runtime Internals

# Lite Runtime Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cmake.md](doc/cmake.md)
- [lite/amalgamate.py](lite/amalgamate.py)
- [lite/cached_sentencepiece_lite.cc](lite/cached_sentencepiece_lite.cc)
- [lite/cached_sentencepiece_lite.h](lite/cached_sentencepiece_lite.h)
- [lite/cached_sentencepiece_lite_test.cc](lite/cached_sentencepiece_lite_test.cc)
- [lite/sentencepiece_lite.cc](lite/sentencepiece_lite.cc)
- [lite/sentencepiece_lite.h](lite/sentencepiece_lite.h)
- [lite/sentencepiece_lite_benchmark.cc](lite/sentencepiece_lite_benchmark.cc)
- [lite/sentencepiece_lite_test.cc](lite/sentencepiece_lite_test.cc)

</details>



This page provides a detailed technical overview of the SentencePiece Lite runtime, focusing on the implementation of `sentencepiece_lite.cc` [lite/sentencepiece_lite.cc:1-201]() and `sentencepiece_lite.h` [lite/sentencepiece_lite.h:1-177](). It covers the core encoding and decoding mechanisms, text normalization, byte fallback strategies, token sampling, and the `CachedSentencePieceLite` [lite/cached_sentencepiece_lite.cc:66-78]() for performance optimization. Benchmarks and tests related to these components are also discussed.

## SentencePieceLiteProcessor Overview

The `SentencePieceLiteProcessor` class [lite/sentencepiece_lite.h:154-155]() is the primary interface for the Lite runtime. It provides methods for encoding text into token IDs, decoding token IDs back into text, and normalizing input strings. Unlike the full SentencePiece library, the Lite runtime is designed for minimal dependencies and a smaller footprint, making it suitable for embedded systems or environments where resource usage is critical. It operates directly on FlatBuffers models, which are memory-mapped for efficient access.

The processor's lifecycle involves loading a FlatBuffer model, which then provides access to the model's vocabulary, normalization rules, and other configurations.

### Core Components and Data Flow

The `SentencePieceLiteProcessor` orchestrates several internal components to perform its tasks:

1.  **Model Loading and Verification**: The constructor takes a `std::string_view` or `std::shared_ptr<std::string>` representing the FlatBuffer model data. It verifies the FlatBuffer structure and initializes internal pointers to the model's data. [lite/sentencepiece_lite.cc:1-201]()
2.  **Normalization**: Before tokenization, input text is normalized according to the `NormalizerSpec` embedded in the model. This involves character mapping, whitespace handling, and potentially adding a dummy prefix. [lite/sentencepiece_lite.cc:1-201]()
3.  **Pre-tokenization**: The normalized text is then pre-tokenized into chunks based on whitespace or other delimiters. [lite/cached_sentencepiece_lite.cc:105-124]()
4.  **Encoding (Tokenization)**: Each pre-tokenized chunk is then tokenized into subword units using either a Unigram or BPE algorithm, depending on the model type. [lite/sentencepiece_lite.cc:1-201]()
5.  **Decoding**: Token IDs are converted back into a string, handling special tokens and whitespace. [lite/sentencepiece_lite_test.cc:141-169]()

The `StatusCode` enum [lite/sentencepiece_lite.h:65-71]() is used for error reporting, with `kOk` indicating success.

Title: "Lite Runtime Encoding and Decoding Data Flow"
```mermaid
graph TD
    A["std::string_view input_text"] --> B["sentencepiece::lite::SentencePieceLiteProcessor::Encode"];
    B --> C["sentencepiece::lite::SentencePieceLiteProcessor::Normalize"];
    C --> D["sentencepiece::lite::SentencePieceLiteProcessor::PretokenizeAtSafeBoundaries"];
    D --> E["sentencepiece::lite::SentencePieceLiteProcessor::EncodeNormalizedChunk"];
    E --> F["std::vector<int> token_ids"];
    F --> G["sentencepiece::lite::SentencePieceLiteProcessor::Decode"];
    G --> H["sentencepiece::lite::SentencePieceLiteProcessor::DecodeInternal"];
    H --> I["std::string output_text"];

    subgraph "Natural Language Space"
        A
        I
    end

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
        G
        H
    end
```
Sources:
- [lite/sentencepiece_lite.h:154-155]()
- [lite/sentencepiece_lite.cc:1-201]()
- [lite/cached_sentencepiece_lite.cc:105-124]()
- [lite/sentencepiece_lite_test.cc:141-169]()
- [lite/sentencepiece_lite.h:65-71]()

## Normalization

Text normalization is a crucial preprocessing step in SentencePiece. The `SentencePieceLiteProcessor::Normalize` method [lite/sentencepiece_lite.h:175-176]() applies rules defined in the model's `NormalizerSpec` to transform the input string. This includes:

*   **Character Mapping**: Replacing characters based on a predefined mapping (e.g., full-width to half-width characters). This is handled by the `DoubleArray` class [lite/sentencepiece_lite.cc:93-112](), which uses a prefix tree where child transitions are computed via O(1) XOR arithmetic (`node ^ offset ^ byte`) without pointer indirection [lite/sentencepiece_lite.cc:82-92]().
*   **Whitespace Handling**:
    *   `add_dummy_prefix`: Prepends a special whitespace character (U+2581, " ") to the input [lite/sentencepiece_lite_test.cc:141-169]().
    *   `remove_extra_whitespaces`: Collapses multiple whitespace characters into a single one [lite/sentencepiece_lite_test.cc:171-190]().
    *   `escape_whitespaces`: Replaces all whitespace characters with the U+2581 symbol [lite/sentencepiece_lite_test.cc:141-169]().
*   **Offset Mapping**: The `Normalize` method can also return a vector of `size_t` offsets, mapping each character in the normalized string back to its original position in the input string [lite/sentencepiece_lite.h:175-176](). This is critical for applications that need to preserve character-level alignment.

Title: "Lite Runtime Normalization Pipeline"
```mermaid
graph TD
    A["std::string_view raw_input"] --> B["sentencepiece::lite::SentencePieceLiteProcessor::Normalize"];
    B --> C["sentencepiece::lite::DoubleArray::common_prefix_lookup"];
    C --> D["sentencepiece::lite::DoubleArray::View::transition"];
    D --> E["Normalized String & Offset Map"];

    subgraph "Natural Language Space"
        A
        E
    end

    subgraph "Code Entity Space"
        B
        C
        D
    end
```
Sources:
- [lite/sentencepiece_lite.h:175-176]()
- [lite/sentencepiece_lite.cc:93-112]()
- [lite/sentencepiece_lite.cc:82-92]()
- [lite/sentencepiece_lite_test.cc:141-190]()

## Encoding and Decoding

The `SentencePieceLiteProcessor` provides methods for tokenization and reconstruction.

### Encoding

The encoding process involves normalization, pre-tokenization into safe boundaries, chunk encoding via Unigram Viterbi dynamic programming or BPE merge rules, and optional byte fallback handling for out-of-vocabulary codepoints [lite/sentencepiece_lite.cc:1-201]().

### Decoding

The `Decode` method reconstructs the original text from a sequence of token IDs, handling special tokens, reversing whitespace padding (such as prefix/suffix U+2581 handling), and reassembling byte fallback sequences [lite/sentencepiece_lite_test.cc:141-169]().

Sources:
- [lite/sentencepiece_lite.cc:1-201]()
- [lite/sentencepiece_lite_test.cc:141-169]()

## Token Caching (CachedSentencePieceLite)

The `CachedSentencePieceLite` class [lite/cached_sentencepiece_lite.cc:66-78]() provides a performance optimization by caching tokenization results for frequently encountered text chunks. This is particularly useful for applications processing repetitive text.

### TokenCache

The `TokenCache` class [lite/cached_sentencepiece_lite.cc:41-61]() implements an efficient caching layer.

Key features:
*   **Zero Heap Allocations**: Avoids dynamic memory allocations during lookup and insertion, ensuring predictable performance.
*   **Hashing**: Uses a 64-bit rapidhash implementation (`rapidhash_withSeed_unrolled`) of the input chunk and a 16-bit tag for efficient lookup [lite/cached_sentencepiece_lite.cc:37-40]().
*   **Capacity**: Supports various predefined capacities (`kTiny`, `kSmall`, `kMedium`, `kLarge`) to balance memory usage and cache hit rates [lite/cached_sentencepiece_lite.cc:41-50]().

Title: "Cached Tokenization Execution Flow"
```mermaid
graph TD
    A["std::string_view text"] --> B["sentencepiece::lite::CachedSentencePieceLite::Encode"];
    B --> C["sentencepiece::lite::SentencePieceLiteProcessor::CanSkipNormalization"];
    C --> D["sentencepiece::lite::TokenCache::Lookup"];
    D -- "Cache Hit" --> E["Return Cached IDs"];
    D -- "Cache Miss" --> F["sentencepiece::lite::SentencePieceLiteProcessor::EncodeNormalizedChunk"];
    F --> G["sentencepiece::lite::TokenCache::Insert"];
    G --> E;

    subgraph "Natural Language Space"
        A
        E
    end

    subgraph "Code Entity Space"
        B
        C
        D
        F
        G
    end
```
Sources:
- [lite/cached_sentencepiece_lite.cc:66-78]()
- [lite/cached_sentencepiece_lite.cc:41-61]()
- [lite/cached_sentencepiece_lite.cc:37-40]()
- [lite/cached_sentencepiece_lite.cc:41-50]()

## Benchmarks and Tests

The Lite runtime includes dedicated benchmarks and tests to ensure correctness and performance.

### Unit Tests

*   `sentencepiece_lite_test.cc` contains comprehensive unit tests verifying idempotency and offset mappings [lite/sentencepiece_lite_test.cc:141-196]().
*   `cached_sentencepiece_lite_test.cc` tests `TokenCache` capacity sizing and hit/miss parity [lite/cached_sentencepiece_lite_test.cc:110-182]().

### Benchmarks

`sentencepiece_lite_benchmark.cc` benchmarks core runtime pathways including `BM_Lite_Encode`, `BM_Lite_Cached_Encode`, `BM_Lite_Decode`, and `BM_Lite_Normalize` using Google Benchmark [lite/sentencepiece_lite_benchmark.cc:122-185]().

Sources:
- [lite/sentencepiece_lite_test.cc:141-196]()
- [lite/cached_sentencepiece_lite_test.cc:110-182]()
- [lite/sentencepiece_lite_benchmark.cc:122-185]()

---

# Page: FlatBuffers Model Format and Converters

# FlatBuffers Model Format and Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lite/README.md](lite/README.md)
- [lite/sentencepiece_lite.fbs](lite/sentencepiece_lite.fbs)
- [lite/sentencepiece_lite_canonical_test.cc](lite/sentencepiece_lite_canonical_test.cc)
- [lite/sentencepiece_model_converters.h](lite/sentencepiece_model_converters.h)
- [lite/spm_lite_main.cc](lite/spm_lite_main.cc)
- [lite/spm_to_fb_main.cc](lite/spm_to_fb_main.cc)

</details>



This page details the FlatBuffers model format used by the SentencePiece Lite runtime (`lite/sentencepiece_lite.fbs`) and the conversion infrastructure (`lite/sentencepiece_model_converters.h`, `lite/spm_to_fb_main.cc`) that transforms standard protobuf models (`.model`) into optimized FlatBuffers binaries (`.spm.fb`).

## FlatBuffers Schema: `sentencepiece_lite.fbs`

The schema defines the zero-copy binary layout used by `sentencepiece::lite::SentencePieceLiteProcessor`. It mirrors essential components of the protobuf specification while incorporating precompiled double-array tries (`Darts::DoubleArray`) and accelerator structures for fast lookups.

Key components in `lite/sentencepiece_lite.fbs`:
* `ModelType`: Enumeration matching `sentencepiece::TrainerSpec::ModelType` (`UNIGRAM`, `BPE`, `WORD`, `CHAR`) [lite/sentencepiece_lite.fbs:33-38]().
* `PieceType`: Enumeration matching `sentencepiece::ModelProto::SentencePiece::Type` (`DEFAULT`, `NORMAL`, `UNKNOWN`, `CONTROL`, `USER_DEFINED`, `UNUSED`, `BYTE`) [lite/sentencepiece_lite.fbs:42-50]().
* `NormalizerSpec`: Mirrors `sentencepiece::NormalizerSpec`, containing flags and alignment-forced precompiled charsmap blobs [lite/sentencepiece_lite.fbs:54-61]().
* `ModelProto`: The root FlatBuffers table containing vocabulary pieces, scores, types, tries (`pieces_trie_blob`, `prefix_matcher_trie_blob`, `char_bigram_trie_blob`), direct mapping flags, and special token IDs (`bos_id`, `eos_id`, `pad_id`) [lite/sentencepiece_lite.fbs:63-142]().

### FlatBuffers Model Structure (Code Entity Mapping)

```mermaid
graph TD
    ModelProtoTable["ModelProto (lite/sentencepiece_lite.fbs:63)"] --> PiecesField["pieces: [string] (lite/sentencepiece_lite.fbs:67)"]
    ModelProtoTable --> ScoresField["scores: [float] (lite/sentencepiece_lite.fbs:71)"]
    ModelProtoTable --> IntScoresField["int_scores: [int] (lite/sentencepiece_lite.fbs:75)"]
    ModelProtoTable --> TypesField["types: [PieceType] (lite/sentencepiece_lite.fbs:79)"]
    ModelProtoTable --> ModelTypeField["model_type: ModelType (lite/sentencepiece_lite.fbs:89)"]
    ModelProtoTable --> NormalizerSpecTable["normalizer_spec: NormalizerSpec (lite/sentencepiece_lite.fbs:92)"]
    
    NormalizerSpecTable --> CharsmapField["precompiled_charsmap: [ubyte] (lite/sentencepiece_lite.fbs:56)"]
    
    ModelProtoTable --> PiecesTrie["pieces_trie_blob: [ubyte] (lite/sentencepiece_lite.fbs:99)"]
    ModelProtoTable --> PrefixMatcherTrie["prefix_matcher_trie_blob: [ubyte] (lite/sentencepiece_lite.fbs:104)"]
    ModelProtoTable --> CharBigramTrie["char_bigram_trie_blob: [ubyte] (lite/sentencepiece_lite.fbs:109)"]
    ModelProtoTable --> DirectMappings["has_direct_mappings: bool (lite/sentencepiece_lite.fbs:115)"]
```
Sources: [lite/sentencepiece_lite.fbs:1-142]()

## Model Conversion Utility: `sentencepiece_model_converters.h`

The conversion library translates `::sentencepiece::ModelProto` into serialized FlatBuffers binary strings.

### `ConverterOptions`

The `ConverterOptions` struct controls conversion behavior [lite/sentencepiece_model_converters.h:30-55]():
* `skip_char_bigrams`: Skips building the character bigram trie (`char_bigram_trie_blob`) to reduce model size and conversion time (disables safe boundary pre-tokenization for Unigram) [lite/sentencepiece_model_converters.h:31-37]().
* `treat_null_byte_as_unused`: Automatically converts pieces containing null bytes (`\0`) into `UNUSED` tokens when byte fallback is enabled [lite/sentencepiece_model_converters.h:39-46]().
* `allow_unsupported_model_type`: Permits conversion of `WORD` and `CHAR` models, which fall back to `UNIGRAM` at runtime in `SentencePieceLiteProcessor` [lite/sentencepiece_model_converters.h:48-54]().

### Core Conversion Functions

* `ToFlatbuffer()`: Main entry point defined in `lite/sentencepiece_model_converters.h:118-120` that processes pieces, builds Darts tries, and serializes the result.
* `SwapPrecompiledCharsmapEndian()`: Template helper function handling endianness conversion for the `precompiled_charsmap` Darts trie on big-endian hosts [lite/sentencepiece_model_converters.h:126-144]().

### Conversion Data Flow (Code Entity Mapping)

```mermaid
graph TD
    ProtoInput["sentencepiece::ModelProto (lite/sentencepiece_model_converters.h:119)"] --> ConvFunc["ToFlatbuffer(...) (lite/sentencepiece_model_converters.h:118)"]
    
    ConvFunc --> SwapEndian["SwapPrecompiledCharsmapEndian() (lite/sentencepiece_model_converters.h:126)"]
    SwapEndian --> NormSpec["NormalizerSpec (lite/sentencepiece_lite.fbs:54)"]

    NormSpec --> FlatBufferBuilder["flatbuffers::FlatBufferBuilder"]
    FlatBufferBuilder --> SerializedOutput["std::string (.spm.fb binary)"]
```
Sources: [lite/sentencepiece_model_converters.h:1-148]()

## Conversion Tool: `spm_to_fb_main`

`spm_to_fb_main` is a standalone CLI tool for offline model conversion [lite/spm_to_fb_main.cc:15-38]():

```bash
spm_to_fb_main --model=<input.model> --output=<output.spm.fb> [--treat_null_byte_as_unused] [--allow_unsupported_model_type]
```

### Execution Flow
1. Parses command-line flags via `absl::ParseCommandLine` (`--model`, `--output`, `--treat_null_byte_as_unused`, `--allow_unsupported_model_type`) [lite/spm_to_fb_main.cc:40-66]().
2. Loads and parses the input protobuf file into `sentencepiece::ModelProto` [lite/spm_to_fb_main.cc:50-60]().
3. Calls `sentencepiece::lite::ToFlatbuffer` to obtain the binary blob [lite/spm_to_fb_main.cc:68]().
4. Instantiates `sentencepiece::lite::SentencePieceLiteProcessor` to verify the converted model integrity [lite/spm_to_fb_main.cc:77-82]().
5. Writes the serialized FlatBuffers model to disk [lite/spm_to_fb_main.cc:84-90]().

Sources: [lite/spm_to_fb_main.cc:1-95]()

## On-the-Fly Conversion in `spm_lite_main`

The `spm_lite_main` utility supports transparent on-the-fly conversion when given an original `.model` protobuf file instead of a precompiled `.spm.fb` file [lite/spm_lite_main.cc:94-114](). If the path ends with `.model`, it parses the protobuf, invokes `sentencepiece::lite::ToFlatbuffer`, and initializes `SentencePieceLiteProcessor` in memory without requiring a separate offline conversion step [lite/spm_lite_main.cc:95-110]().

Sources: [lite/spm_lite_main.cc:1-187]()

---

# Page: Lite Build and Amalgamation

# Lite Build and Amalgamation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/workflows/lite.yml](.github/workflows/lite.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [doc/bazel.md](doc/bazel.md)
- [lite/BUILD.bazel](lite/BUILD.bazel)
- [lite/CMakeLists.txt](lite/CMakeLists.txt)
- [lite/sentencepiece_model_converters.cc](lite/sentencepiece_model_converters.cc)
- [python/build_sdist.py](python/build_sdist.py)

</details>



This page details the build processes and distribution mechanisms for the SentencePiece Lite runtime. It covers the CMake and Bazel build targets specifically for the `lite/` directory, the amalgamation strategy for generating a two-file distribution, and the continuous integration (CI) workflow that validates the Lite build. The SentencePiece Lite runtime is designed for minimal dependencies and a compact footprint, making these build and distribution strategies crucial for its intended use cases.

## CMake Build Targets for SentencePiece Lite

The `lite/CMakeLists.txt` file defines the build configuration for the SentencePiece Lite runtime when using CMake. It handles dependency management, FlatBuffers schema compilation, and the creation of various targets for the Lite library, converters, and tests.

### Standalone Build Configuration

When `lite/CMakeLists.txt` is configured independently (i.e., `CMAKE_SOURCE_DIR` is equal to `CMAKE_CURRENT_SOURCE_DIR`), it sets up a standalone project. This includes defining the project name as `sentencepiece_lite`, setting the C++ standard to C++20, and ensuring `CMAKE_BUILD_TYPE` defaults to `Release` if not specified [lite/CMakeLists.txt:20-30]().

```cmake
cmake_minimum_required(VERSION 3.14 FATAL_ERROR)

# Root directory of SentencePiece repository relative to lite
get_filename_component(SPM_ROOT_DIR "${CMAKE_CURRENT_SOURCE_DIR}/.." ABSOLUTE)

# Standalone build check when lite is configured independently
if (CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
  project(sentencepiece_lite VERSION 1.0.0 LANGUAGES C CXX)
  set(CMAKE_CXX_STANDARD 20)
  set(CMAKE_CXX_STANDARD_REQUIRED ON)
  set(SENTENCEPIECE_LITE_STANDALONE_BUILD ON)

  if (NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Choose build type" FORCE)
  endif()
endif()
```

Sources:
- [lite/CMakeLists.txt:1-178]()

### Dependency Management with FetchContent

The `lite/CMakeLists.txt` uses CMake's `FetchContent` module to manage external dependencies like FlatBuffers and Abseil. This ensures that these dependencies are downloaded and built as part of the SentencePiece Lite project if they are not already available.

#### FlatBuffers
FlatBuffers is a critical dependency for SentencePiece Lite, as the runtime operates directly on FlatBuffers model binaries. The build script declares and makes available the `flatbuffers` project from its GitHub repository, specifying a particular `GIT_TAG` for reproducibility [lite/CMakeLists.txt:46-58](). It also configures FlatBuffers to build only the necessary components (`FLATBUFFERS_BUILD_FLATLIB` and `FLATBUFFERS_BUILD_FLATC`) and disables tests to minimize build time and footprint [lite/CMakeLists.txt:47-50]().

#### Abseil
If `SENTENCEPIECE_LITE_STANDALONE_BUILD` is enabled and Abseil targets are not already present, the script fetches `abseil-cpp` using `FetchContent` [lite/CMakeLists.txt:102-114](). This allows the standalone build to include Abseil if needed, although the core Lite runtime aims for zero external dependencies.

#### Protobuf
For model conversion and testing purposes, Protobuf is also fetched if not already available. Similar to FlatBuffers, it's configured to build only essential components and disable examples and tests [lite/CMakeLists.txt:121-131]().

Sources:
- [lite/CMakeLists.txt:1-178]()

### FlatBuffers Schema Compilation

The `sentencepiece_lite.fbs` schema is compiled into a C++ header file (`sentencepiece_lite_generated.h`) using the `flatc` compiler. An `add_custom_command` is used to define this compilation step, ensuring that the header is generated before other source files that depend on it are compiled [lite/CMakeLists.txt:81-87](). A custom target `generate_sentencepiece_lite_fbs` is also created to manage this dependency [lite/CMakeLists.txt:90]().

Sources:
- [lite/CMakeLists.txt:1-178]()

### Library and Executable Targets

The `lite/CMakeLists.txt` defines several targets:
*   `sentencepiece_lite`: The core SentencePiece Lite library.
*   `sentencepiece_model_converters`: A library for converting SentencePiece models between Protobuf and FlatBuffers formats [lite/sentencepiece_model_converters.cc:15-37]().
*   `sentencepiece_lite_test`: Unit tests for the Lite runtime.
*   `sentencepiece_lite_benchmark`: Benchmarks for evaluating the performance of the Lite runtime.
*   `spm_to_fb`: An executable for converting `.model` files to `.spm.fb` files [doc/bazel.md:35]().

#### CMake Build Process Flow and Code Entities
```mermaid
graph TD
    CMakeRoot["CMakeLists.txt"] --> StandaloneCheck{Standalone Build?}
    StandaloneCheck -- Yes --> SetCxx["Set C++20 / Release"]
    StandaloneCheck -- No --> ParentProj["Use Parent Project Settings"]
    SetCxx --> FetchFB["FetchContent: flatbuffers"]
    ParentProj --> FetchFB
    FetchFB --> FlatcGen["Custom Command: flatc -> sentencepiece_lite_generated.h"]
    FlatcGen --> TargetLib["add_library(sentencepiece_lite)"]
    FlatcGen --> TargetConv["add_library(sentencepiece_model_converters)"]
    TargetConv --> TargetBin["add_executable(spm_to_fb)"]
    TargetLib --> TargetTest["add_executable(sentencepiece_lite_test)"]
    TargetLib --> TargetBench["add_executable(sentencepiece_lite_benchmark)"]
```
Sources:
- [lite/CMakeLists.txt:1-178]()
- [doc/bazel.md:1-84]()

---

## Bazel Build Targets for SentencePiece Lite

The `lite/BUILD.bazel` file defines the Bazel build rules for the SentencePiece Lite runtime. It provides targets for the core library, a standalone version, a cached version, model converters, executables, and tests.

### FlatBuffers Schema Generation

Similar to CMake, Bazel handles the compilation of `sentencepiece_lite.fbs` into `sentencepiece_lite_generated.h` using a `genrule` named `sentencepiece_lite_fbs_gen` that invokes the `flatc` tool from the `@flatbuffers` external repository [lite/BUILD.bazel:20-26]().

### Core Libraries

*   **`sentencepiece_lite`**: This `cc_library` target represents the main SentencePiece Lite runtime. It includes `sentencepiece_lite.cc` and `sentencepiece_lite.h`, along with the generated FlatBuffers header [lite/BUILD.bazel:29-48]().
*   **`sentencepiece_lite_standalone`**: This target provides a truly zero-dependency version of the Lite runtime, relying only on the FlatBuffers library [lite/BUILD.bazel:50-62]().
*   **`cached_sentencepiece_lite`**: This library provides a high-performance, 2-way set-associative token cache, implemented in `cached_sentencepiece_lite.cc` and `cached_sentencepiece_lite.h` [lite/BUILD.bazel:65-74]().

Sources:
- [lite/BUILD.bazel:1-182]()

### Model Converters and Executables

*   **`sentencepiece_model_converters`**: Facilitates conversion between the Protobuf-based SentencePiece model format and the FlatBuffers format (`sentencepiece_model_converters.cc`) [lite/BUILD.bazel:77-92]().
*   **`spm_lite`**: A command-line tool providing basic SentencePiece Lite functionality [lite/BUILD.bazel:95-106]().
*   **`spm_to_fb`**: Executable designed for converting SentencePiece models (`.model` files) into the FlatBuffers format (`.spm.fb` files) [lite/BUILD.bazel:108-118]().

Sources:
- [lite/BUILD.bazel:1-182]()

### Tests and Benchmarks

Bazel defines several `cc_test` and `cc_binary` targets:
*   `sentencepiece_lite_test`: Unit tests for core Lite functionality [lite/BUILD.bazel:121-135]().
*   `cached_sentencepiece_lite_test`: Tests specifically for the `cached_sentencepiece_lite` library [lite/BUILD.bazel:137-148]().
*   `sentencepiece_lite_canonical_test`: Tests comparing Lite behavior against the canonical `SentencePieceProcessor` [lite/BUILD.bazel:150-161]().
*   `sentencepiece_lite_benchmark`: A benchmark target [lite/BUILD.bazel:164-182]().

#### Bazel Build Targets and Code Mapping
```mermaid
graph TD
    BazelBuild["lite/BUILD.bazel"] --> GenRule["genrule: sentencepiece_lite_fbs_gen"]
    GenRule --> LibLite["cc_library: sentencepiece_lite"]
    GenRule --> LibStandalone["cc_library: sentencepiece_lite_standalone"]
    LibLite --> LibCached["cc_library: cached_sentencepiece_lite"]
    LibLite --> LibConv["cc_library: sentencepiece_model_converters"]
    LibConv --> BinLite["cc_binary: spm_lite"]
    LibConv --> BinToFB["cc_binary: spm_to_fb"]
    LibLite --> TestLite["cc_test: sentencepiece_lite_test"]
    LibCached --> TestCached["cc_test: cached_sentencepiece_lite_test"]
    LibLite --> TestCanon["cc_test: sentencepiece_lite_canonical_test"]
    LibCached --> Bench["cc_binary: sentencepiece_lite_benchmark"]
```
Sources:
- [lite/BUILD.bazel:1-182]()

---

## Amalgamation Tool for 2-File Distribution

The amalgamation mechanism in SentencePiece Lite packages the runtime into a self-contained two-file distribution (`sentencepiece_lite.h` and `sentencepiece_lite.cc`), making it straightforward to drop into external C++ projects without complex build dependencies.

### Purpose and Output

The primary goal is to bundle all necessary C++ source code and headers, including the FlatBuffers runtime headers and `rapidhash`, into two files:
*   `dist/sentencepiece_lite.h`: Contains public interface declarations and inlined FlatBuffers headers.
*   `dist/sentencepiece_lite.cc`: Contains implementation details, generated FlatBuffers schema, and inlined source files.

Sources:
- [lite/BUILD.bazel:1-182]()

---

## Lite CI Workflow

The SentencePiece Lite runtime has a dedicated Continuous Integration (CI) workflow defined in `.github/workflows/lite.yml` [lite/.github/workflows/lite.yml:1-67]().

### Trigger Conditions and Matrix

The workflow triggers on `push` and `pull_request` events targeting `master` when changes occur under `lite/**` or within the workflow file itself [lite/.github/workflows/lite.yml:4-15](). It utilizes a matrix strategy covering:
*   `ubuntu-latest` (`x64`) [lite/.github/workflows/lite.yml:26]()
*   `macos-latest` (`x64`) [lite/.github/workflows/lite.yml:26]()
*   `windows-latest` (`Win32` and `x64`) [lite/.github/workflows/lite.yml:29-32]()

### Workflow Steps

1.  **Checkout**: Uses `actions/checkout` [lite/.github/workflows/lite.yml:37]()
2.  **Configure CMake**: Invokes `cmake` pointing to the `lite` directory with `-DSPM_ENABLE_BENCHMARK=ON` [lite/.github/workflows/lite.yml:45,49]()
3.  **Build**: Compiles binaries in `Release` mode using parallel execution (`cmake --build`) [lite/.github/workflows/lite.yml:52]()
4.  **Test**: Executes `ctest -C Release --output-on-failure` [lite/.github/workflows/lite.yml:56]()
5.  **Benchmark Smoke Test**: Runs `sentencepiece_lite_benchmark` filtering for `BM_.*_Encode` to prevent performance regressions [lite/.github/workflows/lite.yml:61,66]()

#### Lite CI Workflow Execution
```mermaid
graph TD
    Trigger["Push or PR to master (lite/**)"] --> MatrixSetup{OS Matrix Configuration}
    MatrixSetup -- "Ubuntu/macOS" --> CheckoutUnix["actions/checkout"]
    MatrixSetup -- "Windows" --> CheckoutWin["actions/checkout"]
    CheckoutUnix --> CMakeUnix["cmake -S lite -B lite/build"]
    CheckoutWin --> CMakeWin["cmake -A ARCH -S lite -B lite/build"]
    CMakeUnix --> BuildUnix["cmake --build lite/build --config Release"]
    CMakeWin --> BuildWin["cmake --build lite/build --config Release"]
    BuildUnix --> TestUnix["ctest -C Release --output-on-failure"]
    BuildWin --> TestWin["ctest -C Release --output-on-failure"]
    TestUnix --> BenchUnix["sentencepiece_lite_benchmark (BM_.*_Encode)"]
    TestWin --> BenchWin["sentencepiece_lite_benchmark.exe (BM_.*_Encode)"]
    BenchUnix --> Success["CI Success"]
    BenchWin --> Success
```
Sources:
- [lite/.github/workflows/lite.yml:1-67]()

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [python/build_bundled.sh](python/build_bundled.sh)
- [python/exports.txt](python/exports.txt)
- [python/setup.py](python/setup.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This page explains how SentencePiece is built from source and distributed across platforms. SentencePiece provides a flexible build infrastructure supporting **CMake** for core C++ components [CMakeLists.txt:15-36](), **Bazel** for modular workspace integration, **setuptools** for Python packaging [python/setup.py:24-30](), and automated **CI/CD workflows** for multi-platform binary distribution.

As a parent page, this section provides a high-level overview. For deep technical details, configuration parameters, and step-by-step instructions, refer to the child pages:
- [CMake Build System](#5.1)
- [Python Package Build](#5.2)
- [CI/CD Workflows](#5.3)
- [Bazel Build and Docker](#5.4)

---

## Build System Architecture and Code Entities

The following diagrams bridge the high-level build and distribution infrastructure to the underlying code entities and configuration scripts (`CMakeLists.txt`, `python/setup.py`, `python/build_bundled.sh`, and `python/exports.txt`).

### Title: Build Configuration to Target Entities Mapping
```mermaid
flowchart TD
    subgraph "Build Config Space"
        CMakeRoot["CMakeLists.txt"]
        CMakeSrc["src/CMakeLists.txt"]
        SetupPy["python/setup.py"]
    end

    subgraph "Target Entities"
        LibSP["sentencepiece / sentencepiece_processor"]
        LibTrain["sentencepiece_train / sentencepiece_trainer"]
        Protos["sentencepiece_proto / sentencepiece_model_proto"]
        PyExt["_sentencepiece Python Extension"]
    end

    CMakeRoot --> CMakeSrc
    CMakeSrc --> LibSP
    CMakeSrc --> LibTrain
    CMakeSrc --> Protos

    SetupPy --> PyExt
    LibSP --> PyExt
    LibTrain --> PyExt
```
Sources: [CMakeLists.txt:15-196](), [src/CMakeLists.txt:18-192](), [python/setup.py:24-160]()

### Title: Distribution Channels to Packaging Scripts Mapping
```mermaid
flowchart TD
    subgraph "Distribution Channel"
        PyPI["Python PyPI Wheel"]
        NativePkg["Native C++ Package"]
    end

    subgraph "Code Entity Space"
        Setup["python/setup.py"]
        Bundled["python/build_bundled.sh"]
        CMake["CMakeLists.txt"]
        Exports["python/exports.txt"]
    end

    PyPI --> Setup
    PyPI --> Bundled
    PyPI --> Exports
    NativePkg --> CMake
```
Sources: [python/setup.py:24-160](), [python/build_bundled.sh:1-26](), [CMakeLists.txt:15-196](), [python/exports.txt:1-6]()

---

## 5.1 CMake Build System

SentencePiece uses **CMake** as its primary native build system for compiling the core C++ libraries (`libsentencepiece` and `libsentencepiece_train`) and command-line utilities (`spm_train`, `spm_encode`, etc.) [CMakeLists.txt:26-36](). It supports dependency providers for Abseil and Protocol Buffers (`SPM_ABSL_PROVIDER`, `SPM_PROTOBUF_PROVIDER`) [CMakeLists.txt:55-60](), protocol buffer compilation, pkg-config exports, cross-compilation toolchains, and CPack packaging.

For detailed configuration options, target exports, and platform-specific compilation rules, see [CMake Build System](#5.1).

Sources: [CMakeLists.txt:15-196](), [src/CMakeLists.txt:18-119]()

---

## 5.2 Python Package Build

Python bindings are distributed via `setuptools` and `pybind11` [python/setup.py:24-30](). The build script (`python/setup.py`) coordinates compilation of the C++ extension module by locating pre-built static libraries or triggering bundled builds (`python/build_bundled.sh`) [python/setup.py:101-113](), linking platform-specific symbols, applying symbol export lists (`python/exports.txt`) [python/setup.py:126-144](), and generating wheel distributions.

For details on `setup.py` hooks, MANIFEST configuration, and symbol visibility management, see [Python Package Build](#5.2).

Sources: [python/setup.py:1-215](), [python/build_bundled.sh:1-26](), [python/exports.txt:1-6]()

---

## 5.3 CI/CD Workflows

Continuous integration and automated distribution are handled through GitHub Actions. Workflows validate commits, execute unit tests across diverse operating systems, compile cross-architecture binaries using QEMU, run fuzzing suites, and automatically publish verified Python wheels and binary distributions to PyPI and GitHub Releases upon tagging.

For details on matrix configurations, wheel building scripts, and pinned dependencies, see [CI/CD Workflows](#5.3).

Sources: [CMakeLists.txt:15-36]()

---

## 5.4 Bazel Build and Docker

In addition to CMake, SentencePiece provides full Bazel workspace support for seamless integration into larger projects with external dependencies such as `abseil-cpp`, `protobuf`, `darts-clone`, and `libsais`. Pre-configured Docker environments are also provided for containerized compilation and deployment.

For workspace rules, `.bazelrc` options, and container image descriptions, see [Bazel Build and Docker](#5.4).

Sources: [CMakeLists.txt:15-36]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ios.toolchain.cmake](cmake/ios.toolchain.cmake)
- [config.h.in](config.h.in)
- [sentencepiece.pc.in](sentencepiece.pc.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This document provides a technical specification of the CMake-based build system used by SentencePiece for compiling its core C++ libraries, protocol buffer codegen pipelines, tests, and command-line utilities. It covers build configuration options, dependency providers, target architectures, package exports (`pkg-config` and CMake package configs), and cross-compilation support (such as iOS toolchains). For details on Python packaging that invokes this build system, see [FlatBuffers Model Format and Converters](#4.2).

## Build System Overview and Architecture

The SentencePiece build is orchestrated via root and subdirectory `CMakeLists.txt` files [CMakeLists.txt:1-36](), [src/CMakeLists.txt:1-53](). It initializes standard C++20 settings, detects platform flags, configures external dependency providers (Abseil and Protocol Buffers), generates protocol buffer sources, and defines core static/shared libraries alongside standalone command-line executables.

The following diagram maps natural language build components to their concrete code entities within the build scripts:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RootConfig["Root Configuration Script"]
        CoreLib["Core Inference Library"]
        TrainLib["Model Training Library"]
        ProtoGen["Protocol Buffer Codegen"]
    end

    subgraph "CodeEntitySpace"
        CMakeRoot["CMakeLists.txt [CMakeLists.txt:18-36]"]
        SrcCMake["src/CMakeLists.txt [src/CMakeLists.txt:18-36]"]
        ProtoCmd1["add_custom_command sentencepiece.proto [src/CMakeLists.txt:75-81]"]
        ProtoCmd2["add_custom_command sentencepiece_model.proto [src/CMakeLists.txt:85-91]"]
    end

    RootConfig --> CMakeRoot
    CoreLib --> SrcCMake
    TrainLib --> SrcCMake
    ProtoGen --> ProtoCmd1
    ProtoGen --> ProtoCmd2
```

Sources: [CMakeLists.txt:18-36](), [src/CMakeLists.txt:18-36](), [src/CMakeLists.txt:75-91]()

## Build Configuration Options

The CMake build system exposes several cache variables and options to configure compilation behavior:

| Option | Default | Description |
|--------|---------|-------------|
| `SPM_ENABLE_SHARED` | `ON` (Linux/macOS)<br>`OFF` (Windows) | Builds shared libraries (`.so`/`.dll`/`.dylib`) in addition to static archives. |
| `SPM_BUILD_TEST` | `OFF` | Compiles unit test binaries using GoogleTest. |
| `SPM_ENABLE_BENCHMARK` | `OFF` | Builds benchmark programs. |
| `SPM_ENABLE_TCMALLOC` | `ON` | Attempts to find and link `tcmalloc_minimal` for memory allocation optimization. |
| `SPM_TCMALLOC_STATIC` | `OFF` | Links static library variant of TCMalloc. |
| `SPM_ENABLE_NFKC_COMPILE` | `OFF` | Compiles NFKC character tables using ICU. |
| `SPM_ENABLE_MSVC_MT_BUILD` | `OFF` | Uses `/MT` static runtime flag in MSVC builds. |
| `SPM_DISABLE_EMBEDDED_DATA` | `OFF` | Disables embedding pre-compiled character normalization data. |
| `SPM_CROSS_SYSTEM_PROCESSOR` | `""` | Overrides the target system processor for cross-compilation. |
| `SPM_ABSL_PROVIDER` | `"module"` | Specifies provider for Abseil (`module` or `package`). |
| `SPM_PROTOBUF_PROVIDER` | `"module"` | Specifies provider for Protocol Buffers (`module` or `package`). |

Sources: [CMakeLists.txt:41-60]()

## Dependency Providers and Management

SentencePiece depends heavily on Abseil (`absl`) and Protocol Buffers (`protobuf`). The build system supports flexible dependency resolution through provider variables (`SPM_ABSL_PROVIDER` and `SPM_PROTOBUF_PROVIDER`) which dictate whether dependencies are fetched via CMake `FetchContent`/external subprojects or discovered via system-wide package finders (`find_package`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DependencyResolution["Dependency Resolution"]
        ExternalProviders["External Package Providers"]
    end

    subgraph "CodeEntitySpace"
        AbslCache["SPM_ABSL_PROVIDER Cache [CMakeLists.txt:56-57]"]
        ProtoCache["SPM_PROTOBUF_PROVIDER Cache [CMakeLists.txt:59-60]"]
        PkgConfigFind["find_package(Protobuf)"]
        AbslFind["find_package(absl)"]
    end

    DependencyResolution --> AbslCache
    DependencyResolution --> ProtoCache
    ExternalProviders --> PkgConfigFind
    ExternalProviders --> AbslFind
```

Sources: [CMakeLists.txt:56-60]()

## Protocol Buffers Code Generation

SentencePiece relies on `sentencepiece.proto` and `sentencepiece_model.proto` for core data structures and model serialization [src/CMakeLists.txt:57-95](). When `SPM_PROTOBUF_PROVIDER` is set to `module`, the build system invokes the protocol buffer compiler (`protoc`) as a custom command.

```mermaid
graph TD
    subgraph "Codegen Pipeline"
        ProtoFiles["sentencepiece.proto<br>sentencepiece_model.proto"]
        ProtocCompiler["protoc Executable Target"]
        CustomCommand["add_custom_command() [src/CMakeLists.txt:75-81]"]
        GeneratedOutputs["sentencepiece.pb.cc<br>sentencepiece.pb.h<br>sentencepiece_model.pb.cc<br>sentencepiece_model.pb.h"]
    end

    ProtoFiles --> CustomCommand
    ProtocCompiler --> CustomCommand
    CustomCommand --> GeneratedOutputs
```

The custom command queries target paths (`$<TARGET_FILE:protoc>`) or cross-compilation emulators to build `.pb.cc` and `.pb.h` files directly into `${CMAKE_CURRENT_BINARY_DIR}` [src/CMakeLists.txt:62-91]().

Sources: [src/CMakeLists.txt:57-95]()

## Library and Executable Targets

Core link libraries are aggregated into `SPM_LIBS`, including Abseil components (`absl::status`, `absl::strings`, `absl::log`, etc.), threads, and protobuf lite libraries [src/CMakeLists.txt:18-36](). Optional integrations such as `OpenMP`, `ICU`, `TCMalloc`, and platform atomic libraries are conditionally appended [src/CMakeLists.txt:38-52]().

Sources: [src/CMakeLists.txt:18-52]()

## Pkg-Config and CMake Package Configuration

To support downstream consumers integrating SentencePiece via CMake or pkg-config, the build system generates configuration templates.

- **pkg-config**: `sentencepiece.pc` is generated from `sentencepiece.pc.in`, declaring required private dependencies like `libprotobuf-lite`, search include directories, and link flags (`-lsentencepiece -lsentencepiece_train`) [sentencepiece.pc.in:1-12]().

Sources: [sentencepiece.pc.in:1-12]()

## Platform-Specific Toolchains and Configurations

SentencePiece incorporates specialized handling for various target platforms:

- **Windows (MSVC)**: Disables shared libraries by default, applies strict string and UTF-8 flags (`/Zc:strictStrings /utf-8`), and manages static/shared CRT linkages for GoogleTest and Abseil via `SPM_ENABLE_MSVC_MT_BUILD` [CMakeLists.txt:41-45](), [CMakeLists.txt:87-102]().
- **macOS / iOS**: Sets `CMAKE_MACOSX_RPATH`, configures installation rpaths, and supports specialized cross-compilation toolchains such as `cmake/ios.toolchain.cmake` which sets deployment targets and sysroots [CMakeLists.txt:108-118](), [cmake/ios.toolchain.cmake:1-125]().
- **Android / FreeBSD / RISC-V**: Automatically links against platform atomic libraries (`-latomic`) on RISC-V and other architectures, and adds compilation definitions on FreeBSD [CMakeLists.txt:83-85](), [CMakeLists.txt:163-173]().

Sources: [CMakeLists.txt:41-123](), [CMakeLists.txt:163-173](), [cmake/ios.toolchain.cmake:1-125]()

---

# Page: Python Package Build

# Python Package Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/setup_env.sh](benchmark/setup_env.sh)
- [python/.gitignore](python/.gitignore)
- [python/MANIFEST.in](python/MANIFEST.in)
- [python/README.md](python/README.md)
- [python/build_bundled.sh](python/build_bundled.sh)
- [python/exports.txt](python/exports.txt)
- [python/exports_aix.txt](python/exports_aix.txt)
- [python/exports_mac.txt](python/exports_mac.txt)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)

</details>



This page details the implementation of the Python package build and distribution system for SentencePiece. It covers `python/setup.py`, `python/pyproject.toml`, the bundled build script `python/build_bundled.sh`, source distribution generation, and exported symbol visibility configurations (`python/exports.txt`, `python/exports_mac.txt`, `python/MANIFEST.in`).

Sources: [python/setup.py:1-30](), [python/pyproject.toml:1-61](), [python/build_bundled.sh:1-25](), [python/MANIFEST.in:1-4]()

## 1. Package Configuration and Metadata (`pyproject.toml` & `setup.py`)

The packaging metadata, build system requirements, optional dependencies, and tool settings are declared in `python/pyproject.toml` [python/pyproject.toml:1-61](). `python/setup.py` reads versioning info to maintain consistency across the pure Python modules and the C++ extension. The `pyproject.toml` specifies build system requirements like `setuptools`, `wheel`, and `pybind11` [python/pyproject.toml:2](), project metadata such as name, version, authors, description, and license [python/pyproject.toml:6-13](), and classifiers for PyPI [python/pyproject.toml:16-36](). It also defines optional dependencies for `numpy` and `protobuf`, and test dependencies [python/pyproject.toml:38-41]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ProjectConfig[""Package Metadata & Build Dependencies""]
        OptionalDeps[""Optional Dependencies (e.g., numpy, protobuf)""]
        BuildSystemReqs[""Build System Requirements (setuptools, wheel, pybind11)""]
    end

    subgraph "Code Entity Space"
        PyProject[""python/pyproject.toml:1-61""]
        SetupScript[""python/setup.py""]
    end

    ProjectConfig --> PyProject
    OptionalDeps --> PyProject
    BuildSystemReqs --> PyProject

    style ProjectConfig fill:#fff,stroke:#000,stroke-width:1px
    style OptionalDeps fill:#fff,stroke:#000,stroke-width:1px
    style BuildSystemReqs fill:#fff,stroke:#000,stroke-width:1px
    style PyProject fill:#fff,stroke:#000,stroke-width:1px
    style SetupScript fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 1: Bridging package configuration metadata concepts to their corresponding file definitions.*

Sources: [python/pyproject.toml:1-61](), [python/setup.py:1-30]()

## 2. Build Pipeline & Bundled C++ Compilation (`build_bundled.sh`)

When precompiled static libraries are not found in the search paths, `python/setup.py` falls back to triggering `python/build_bundled.sh` [python/build_bundled.sh:1-26](). This script automates the configuration and compilation of the core C++ libraries as position-independent code (PIC) [python/build_bundled.sh:18-24]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        TriggerBuild[""Invoke Bundled C++ Build Fallback""]
        CMakeConfigurator[""Configure CMake with PIC and Visibility Flags""]
        StaticInstall[""Compile and Install Static Libraries to Local Root""]
    end

    subgraph "Code Entity Space"
        SetupExt[""python/setup.py""]
        BundledScript[""python/build_bundled.sh:1-27""]
        CMakeBin[""cmake ${SRC_DIR} -B ${BUILD_DIR}""]
    end

    TriggerBuild --> SetupExt
    SetupExt --> BundledScript
    BundledScript --> CMakeConfigurator
    CMakeConfigurator --> CMakeBin
    CMakeBin --> StaticInstall

    style TriggerBuild fill:#fff,stroke:#000,stroke-width:1px
    style CMakeConfigurator fill:#fff,stroke:#000,stroke-width:1px
    style StaticInstall fill:#fff,stroke:#000,stroke-width:1px
    style SetupExt fill:#fff,stroke:#000,stroke-width:1px
    style BundledScript fill:#fff,stroke:#000,stroke-width:1px
    style CMakeBin fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 2: Mapping fallback compilation logic to `build_bundled.sh` and `setup.py` extension methods.*

The script [python/build_bundled.sh:1-26]() dynamically resolves the source root directory (`./sentencepiece` or `..`) [python/build_bundled.sh:8-15](), queries available CPU cores using `nproc` or `sysctl` [python/build_bundled.sh:17](), and executes `cmake` with `-DSPM_ENABLE_SHARED=OFF`, `-DSPM_ENABLE_LITE=OFF`, `-DSPM_DISABLE_EMBEDDED_DATA=ON`, and custom C++ flags (`-fPIC -fvisibility=default -ffunction-sections -fdata-sections`) [python/build_bundled.sh:18-24](). The compiled libraries are then installed to `./build/root` [python/build_bundled.sh:6]().

Sources: [python/build_bundled.sh:1-26]()

## 3. Extension Building Classes (`setup.py`)

`python/setup.py` implements platform-specific extension builders that subclass setuptools' `_build_ext`. These classes locate include directories, find Abseil and Protobuf static libraries, and configure linker flags.

For Unix-like systems, the build extension determines C++ flags (`-std=c++20`) and library paths. It handles macOS-specific linker flags (`-mmacosx-version-min`, `-stdlib=libc++`, `-isysroot`, `-Wl,-dead_strip`, `-Wl,-exported_symbols_list,exports_mac.txt`) and GNU linker flags for other Unix systems (`-Wl,--start-group`, `-lgomp`, `-Wl,--end-group`, `-Wl,--gc-sections`, `-Wl,--version-script=exports.txt`) [python/exports.txt:1-6]().

```mermaid
flowchart TD
    subgraph "Build Dispatch"
        StartExt[""build_ext command invoked""] --> PlatformCheck{"Platform Check"}
        PlatformCheck --> WinExt[""Windows Architecture Setup""]
        PlatformCheck --> UnixExt[""Unix C++ Flags & Linker Setup""]
    end

    subgraph "Execution Flow"
        UnixExt --> FindLibs[""Locate Static Libraries & Abseil""]
        FindLibs --> MissingLibs{"Libraries Found?"}
        MissingLibs -->|No| RunBundled[""subprocess.check_call(['./build_bundled.sh'])""]
        MissingLibs -->|Yes| LinkFlags[""Apply Linker Flags & Symbol Exports""]
        RunBundled --> LinkFlags
    end

    style StartExt fill:#fff,stroke:#000,stroke-width:1px
    style PlatformCheck fill:#fff,stroke:#000,stroke-width:1px
    style WinExt fill:#fff,stroke:#000,stroke-width:1px
    style UnixExt fill:#fff,stroke:#000,stroke-width:1px
    style FindLibs fill:#fff,stroke:#000,stroke-width:1px
    style MissingLibs fill:#fff,stroke:#000,stroke-width:1px
    style RunBundled fill:#fff,stroke:#000,stroke-width:1px
    style LinkFlags fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 3: Extension building control flow across Unix and Windows environments.*

Sources: [python/setup.py:1-30](), [python/build_bundled.sh:1-26]()

## 4. Exported Symbol Lists and MANIFEST

To restrict exported symbols and prevent namespace collision with other loaded modules, the linker configuration explicitly limits visibility:
- On Linux and ELF platforms, it uses a GNU version script: `-Wl,--version-script=exports.txt`. The `exports.txt` file specifies that only `PyInit__sentencepiece` should be globally visible, with all other symbols being local [python/exports.txt:1-6]().
- On macOS, it restricts symbols via `-Wl,-exported_symbols_list,exports_mac.txt`. The `exports_mac.txt` file lists `_PyInit__sentencepiece` as the only exported symbol [python/exports_mac.txt:1]().
- On AIX, symbols are exported via `exports_aix.txt` [python/exports_aix.txt:1]().

The source package contents and manifest inclusion rules are defined in `python/MANIFEST.in`, ensuring that test corpora, model fixtures, script utilities, and export maps are bundled correctly into distributions [python/MANIFEST.in:1-4](). Specifically, it includes `test` directory contents, `src` and `sentencepiece` directories, `exports.txt`, `exports_mac.txt`, `exports_aix.txt`, markdown files, `build_bundled.sh`, and `tools/gen_stubs.py` [python/MANIFEST.in:1-4](). Type stubs (`*.pyi`) and package type indicators (`py.typed`) are packaged via setuptools configuration rules in `python/pyproject.toml` [python/pyproject.toml:55-56]().

Sources: [python/exports.txt:1-6](), [python/exports_mac.txt:1](), [python/exports_aix.txt:1](), [python/MANIFEST.in:1-4](), [python/pyproject.toml:55-56]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.github/scripts/update_dependencies.py](.github/scripts/update_dependencies.py)
- [.github/workflows/bazel.yml](.github/workflows/bazel.yml)
- [.github/workflows/cifuzz.yml](.github/workflows/cifuzz.yml)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/cross_build.yml](.github/workflows/cross_build.yml)
- [.github/workflows/requirements/base.in](.github/workflows/requirements/base.in)
- [.github/workflows/requirements/base.txt](.github/workflows/requirements/base.txt)
- [.github/workflows/requirements/cibuildwheel.in](.github/workflows/requirements/cibuildwheel.in)
- [.github/workflows/requirements/cibuildwheel.txt](.github/workflows/requirements/cibuildwheel.txt)
- [.github/workflows/update_dependencies.yml](.github/workflows/update_dependencies.yml)
- [.github/workflows/wheel.yml](.github/workflows/wheel.yml)
- [BUILD.bazel](BUILD.bazel)
- [data/BUILD.bazel](data/BUILD.bazel)
- [mkdocs.yml](mkdocs.yml)

</details>



This page details the Continuous Integration and Continuous Delivery (CI/CD) pipelines implemented via GitHub Actions [.github/workflows/cmake.yml:1](). These workflows automate building, cross-compilation, testing, Python wheel generation, fuzzing, dependency maintenance, and repository hygiene across platforms.

## 1. Workflow Overview

SentencePiece relies on several primary GitHub Actions workflows to validate code health and produce distribution artifacts. The following diagram bridges workflow event triggers and configuration files to their respective execution scripts and code entities.

```mermaid
flowchart TD
    subgraph "Event Triggers"
        push["Push to master\n.github/workflows/cmake.yml:4"]
        pr["Pull Request\n.github/workflows/cifuzz.yml:2"]
        tag["Version Tag v*\n.github/workflows/wheel.yml:6"]
        schedule["Scheduled / Dispatch\n.github/workflows/update_dependencies.yml:4"]
    end

    subgraph "Workflows and Scripts"
        cmake["General Build\n.github/workflows/cmake.yml"]
        wheel["Wheel Building\n.github/workflows/wheel.yml"]
        cross["Cross-Compilation\n.github/workflows/cross_build.yml"]
        fuzz["Fuzzing\n.github/workflows/cifuzz.yml"]
        bazelci["Bazel CI\n.github/workflows/bazel.yml"]
        deps["Dependency Updates\n.github/scripts/update_dependencies.py"]
    end

    push --> cmake
    push --> wheel
    push --> cross
    push --> bazelci
    pr --> cmake
    pr --> wheel
    pr --> cross
    pr --> fuzz
    pr --> bazelci
    tag --> cmake
    tag --> wheel
    tag --> cross
    tag --> bazelci
    schedule --> deps
```

Sources: [.github/workflows/wheel.yml:3-13](), [.github/workflows/cmake.yml:3-13](), [.github/workflows/cross_build.yml:3-13](), [.github/workflows/cifuzz.yml:2](), [.github/workflows/update_dependencies.yml:4-7](), [.github/workflows/bazel.yml:3-12]()

## 2. CMake General Build Workflow

The general CI pipeline (`cmake.yml`) builds and tests the core C++ library, executable tools, and unit tests across Linux, macOS, and Windows matrix configurations [.github/workflows/cmake.yml:18-35]().

### Configuration & Process Flow

```mermaid
flowchart TD
    subgraph "Execution Pipeline"
        checkout["actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"]
        configWin["Configure Windows CMake\ncmake -A Arch -B build -DSPM_BUILD_TEST=ON"]
        configUnix["Configure Linux/macOS CMake\ncmake -B build -DSPM_BUILD_TEST=ON"]
        build["Build Library & Binaries\ncmake --build build --target install"]
        test["Run CTest\nctest -C Release"]
        package["Pack Binaries\ncpack"]
        uploadArtifacts["Upload Artifacts\nactions/upload-artifact"]
        uploadRelease["Upload Release Assets\nsvenstaro/upload-release-action"]
    end

    checkout --> configWin
    checkout --> configUnix
    configWin --> build
    configUnix --> build
    build --> test
    test --> package
    package --> uploadArtifacts
    package --> uploadRelease
```

Sources: [.github/workflows/cmake.yml:42-84]()

## 3. Python Wheel Building Workflow

The wheel workflow (`wheel.yml`) builds Python wheels and source distributions for multiple OS/architecture combinations [.github/workflows/wheel.yml:23-37](). It uses `cibuildwheel` and pins all Python build dependencies with hashes [.github/workflows/wheel.yml:74-82]().

### Wheel Build Strategy

```mermaid
flowchart TD
    subgraph "Matrix Build"
        ubuntu_x64["ubuntu-latest x64"]
        ubuntu_arm64["ubuntu-24.04-arm arm64"]
        windows_x64["windows-latest x64"]
        windows_arm64["windows-11-arm arm64"]
        macos_arm64["macos-latest arm64"]
    end

    subgraph "Build Steps"
        checkout["actions/checkout"]
        setupPython["actions/setup-python"]
        nativeWinX64["Build Native Libs Windows x64\ncmake -A x64"]
        nativeWinARM64["Build Native Libs Windows ARM64\ncmake -A arm64"]
        nativeMac["Build Native Libs macOS\ncmake -B build"]
        installCibw["Install cibuildwheel"]
        buildWheels["Build wheels\npython -m cibuildwheel"]
        fetchSdist["Fetch sdist archive"]
        buildSdistWheel["Build wheel from sdist"]
        copySdist["Copy sdist"]
        validateArtifact["Validate artifact\ntwine check"]
        uploadArtifact["Upload artifact\nactions/upload-artifact"]
        uploadRelease["Upload wheel release\nsvenstaro/upload-release-action"]
    end

    checkout --> setupPython
    setupPython --> nativeWinX64
    setupPython --> nativeWinARM64
    setupPython --> nativeMac

    nativeWinX64 --> installCibw
    nativeWinARM64 --> installCibw
    nativeMac --> installCibw

    installCibw --> buildWheels
    buildWheels --> fetchSdist
    fetchSdist --> buildSdistWheel
    buildSdistWheel --> copySdist
    copySdist --> validateArtifact
    validateArtifact --> uploadArtifact
    uploadArtifact --> uploadRelease
```

Sources: [.github/workflows/wheel.yml:23-136]()

## 4. Cross-Compilation Workflow

To guarantee compatibility with non-standard CPU architectures, the cross-build workflow (`cross_build.yml`) compiles SentencePiece using GCC cross-toolchains and executes target binaries via QEMU user-mode emulation [.github/workflows/cross_build.yml:18-56]().

Supported architectures include `i686`, `arm`, `aarch64`, `riscv64`, `powerpc`, `powerpc64`, `powerpc64le`, `s390x`, `sparc64`, `sh4`, and `alpha` [.github/workflows/cross_build.yml:24](). The following diagram maps the execution steps to underlying shell commands and test binaries.

```mermaid
flowchart TD
    subgraph "Cross-Compilation Pipeline"
        checkout["actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"]
        install["Install cross tools & qemu-user\nsudo apt-get install qemu-user gcc-14-*"]
        cmakeCross["Configure CMake\ncmake .. -DCMAKE_CROSSCOMPILING_EMULATOR"]
        make["Build via make -j"]
        qemuTest["Execute Tests under QEMU\nqemu-${qemu_arch} src/spm_test"]
    end

    checkout --> install --> cmakeCross --> make --> qemuTest
```

Sources: [.github/workflows/cross_build.yml:27-59]()

## 5. Fuzzing Workflow

Continuous fuzzing is integrated using Google's OSS-Fuzz infrastructure (`cifuzz.yml`) on pull requests [.github/workflows/cifuzz.yml:2]().

```mermaid
flowchart TD
    pr["Pull Request Event"]
    build["Build Fuzzers\ngoogle/oss-fuzz/infra/cifuzz/actions/build_fuzzers"]
    run["Run Fuzzers 300s\ngoogle/oss-fuzz/infra/cifuzz/actions/run_fuzzers"]
    fail["Upload Crash Artifacts on Failure\nactions/upload-artifact"]

    pr --> build --> run --> fail
```

Sources: [.github/workflows/cifuzz.yml:2-30]()

## 6. Bazel CI Workflow

The Bazel CI workflow (`bazel.yml`) validates builds and runs tests using Bazel across Linux, macOS, and Windows matrix configurations [.github/workflows/bazel.yml:18-36](). It mounts disk and repository caches to speed up incremental compilation [.github/workflows/bazel.yml:54-64](), packages binaries into 7z archives [.github/workflows/bazel.yml:88-125](), and uploads them as release assets or workflow artifacts [.github/workflows/bazel.yml:127-143]().

```mermaid
flowchart TD
    subgraph "Bazel CI Pipeline"
        checkout["actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"]
        cache["Mount Bazel Caches\nactions/cache@55cc8345"]
        config["Configure Bazel\nbazelrc setup"]
        build["Build all targets\nbazel build //..."]
        test["Run all tests\nbazel test //..."]
        package["Package Artifacts (.7z)\ncpack / 7z"]
        upload["Upload Artifacts\nactions/upload-artifact"]
    end

    checkout --> cache --> config --> build --> test --> package --> upload
```

Sources: [.github/workflows/bazel.yml:49-133]()

## 7. Dependency Updates and Pinned Requirements

SentencePiece manages build and test dependencies using pinned requirement files accompanied by SHA-256 hashes inside `.github/workflows/requirements/`.

- **`base.txt`**: Autogenerated pinned requirements containing hashes for packages like `build`, `certifi`, and `cffi` [.github/workflows/requirements/base.txt:1-25](). This file is generated from `base.in` [.github/workflows/requirements/base.in:1-7]().
- **`cibuildwheel.txt`**: Pinned dependencies for wheel packaging, generated from `cibuildwheel.in` [.github/workflows/requirements/cibuildwheel.txt:1-30]().
- **Auto-Update Script**: `.github/scripts/update_dependencies.py` runs weekly via the `update_dependencies.yml` workflow to fetch upstream tags from GitHub and Bazel Central Registry (BCR), submitting automated PRs [.github/workflows/update_dependencies.yml:4-6](), [.github/scripts/update_dependencies.py:61-143]().

```mermaid
flowchart TD
    subgraph "Automated Dependency Pipeline"
        schedule["Weekly Schedule\n0 0 * * 1"]
        checkout["actions/checkout"]
        setupPython["actions/setup-python"]
        updateScript["Execute update_dependencies.py"]
        updateBazelLock["Update MODULE.bazel.lock"]
        createPR["create-pull-request@v8"]
    end

    schedule --> checkout
    checkout --> setupPython
    setupPython --> updateScript
    updateScript -- if UPDATED == true --> updateBazelLock
    updateBazelLock -- if UPDATED == true --> createPR
```

Sources: [.github/workflows/requirements/base.txt:1-15](), [.github/workflows/requirements/cibuildwheel.txt:1-30](), [.github/workflows/update_dependencies.yml:4-71](), [.github/scripts/update_dependencies.py:61-143](), [.github/workflows/requirements/base.in:1-7]()

---

# Page: Bazel Build and Docker

# Bazel Build and Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [.github/workflows/lite.yml](.github/workflows/lite.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [contrib/docker/Dockerfile](contrib/docker/Dockerfile)
- [contrib/docker/README.md](contrib/docker/README.md)
- [doc/bazel.md](doc/bazel.md)
- [src/BUILD.bazel](src/BUILD.bazel)
- [third_party/BUILD.bazel](third_party/BUILD.bazel)

</details>



This page details the Bazel build configuration, module dependencies via Bzlmod, build-time flags, target definitions in `src/BUILD.bazel`, platform-specific configurations in `.bazelrc`, and the community-maintained Docker image used for packaging and distributing SentencePiece.

---

## 1. Module Specification and External Dependencies (`MODULE.bazel`)

SentencePiece uses Bazel's Bzlmod dependency management system. The root module defines its identity and external dependencies in `MODULE.bazel`. 

The module is declared with the name `sentencepiece` and version `0.2.3` [MODULE.bazel:1-4](). It declares dependencies on standard Bazel registries for platforms, skylib, C++ rules, proto rules, Protocol Buffers (`protobuf`), Abseil C++ libraries (`abseil-cpp`), and specialized algorithmic libraries like `darts-clone` (Double-Array Trie), `libsais` (Induced Sorting Suffix Array), and `flatbuffers` [MODULE.bazel:6-28]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SentencePieceModule"]
        B["DoubleArrayTrie"]
        C["SuffixArrayLibrary"]
        D["ProtocolBuffers"]
        E["AbseilCore"]
        F["FlatBuffers"]
    end

    subgraph "CodeEntitySpace"
        G["MODULE.bazel:1-4"]
        H["MODULE.bazel:13"]
        I["MODULE.bazel:21"]
        J["MODULE.bazel:24"]
        K["MODULE.bazel:25"]
        L["MODULE.bazel:28"]
    end

    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
```
*Diagram: Bridging module definitions to external dependencies in `MODULE.bazel`.*

Sources: `MODULE.bazel:1-28`()

---

## 2. Workspace and Package Build Files (`BUILD.bazel` & `src/BUILD.bazel`)

The workspace exposes public aliases at the root `BUILD.bazel` file while core compilation logic, protocol buffer translation, genrules, and binary targets are structured in `src/BUILD.bazel`.

### Target Mapping
Root targets alias internal package targets to provide clean top-level labels:
- `//:sentencepiece` maps to `//src:sentencepiece_processor` [src/BUILD.bazel:173-176](). This target provides the core runtime library for encoding, decoding, and normalization [src/BUILD.bazel:70-131]().
- `//:sentencepiece_train` maps to `//src:sentencepiece_trainer` [src/BUILD.bazel:179-182](). This target provides the model training library [src/BUILD.bazel:134-170]().
- CLI executables such as `//src:spm_encode`, `//src:spm_decode`, `//src:spm_normalize`, and `//src:spm_train` are defined as `cc_binary` targets in `src/BUILD.bazel` [src/BUILD.bazel:206-238]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RootAlias["RootAliasTargets"]
        CoreLib["sentencepiece_processor"]
        TrainerLib["sentencepiece_trainer"]
        CLI["spm_encode_spm_decode"]
    end

    subgraph "CodeEntitySpace"
        A["src/BUILD.bazel:173-183"]
        B["src/BUILD.bazel:70-131"]
        C["src/BUILD.bazel:134-170"]
        D["src/BUILD.bazel:206-238"]
    end

    RootAlias --> A
    CoreLib --> B
    TrainerLib --> C
    CLI --> D
```
*Diagram: Target mapping from root aliases to package implementations in `src/BUILD.bazel`.*

Sources: `src/BUILD.bazel:70-183`(), `src/BUILD.bazel:206-238`()

### Protocol Buffer Definitions
The `src/BUILD.bazel` file defines `proto_library` and `cc_proto_library` targets for `sentencepiece.proto` and `sentencepiece_model.proto` [src/BUILD.bazel:8-44](). These are crucial for defining the data structures used by SentencePiece models and configurations.

### Configuration Header Generation
A `genrule` named `config_h` is used to generate `config.h` from `VERSION.txt` and `config.h.in`. This header includes project version and name information [src/BUILD.bazel:47-61]().

### Shared Library Targets
`cc_binary` targets are defined with `linkshared = True` for `libsentencepiece.so` and `libsentencepiece_train.so`, allowing SentencePiece to be built as shared libraries [src/BUILD.bazel:186-203]().

### Third-Party Aliases
The `third_party/BUILD.bazel` file defines aliases for external dependencies like `darts-clone` and `libsais` as well as local headers like `rapidhash` to integrate them seamlessly into the Bazel build [third_party/BUILD.bazel:19-32]().

Sources: `src/BUILD.bazel:8-61`(), `src/BUILD.bazel:186-203`(), `third_party/BUILD.bazel:19-32`()

---

## 3. Configuration and Build Flags (`.bazelrc` & `.bazelversion`)

Build parameters are governed by `.bazelrc` and the pinned Bazel binary version in `.bazelversion` (pinning Bazel to version `9.2.0`) [.bazelversion:1-1]().

- **C++ Standard**: Enforces C++20 across all compilation modes (`build:linux --cxxopt=-std=c++20`, `build:macos --cxxopt=-std=c++20`, `build:windows --cxxopt=/std:c++20`) [.bazelrc:9-21]().
- **Optimization Profiles**: The `:bench` build configuration enables optimization (`build:bench --compilation_mode=opt`, `build:bench --copt=-O3`) [.bazelrc:4-6]().
- **Platform Flags**:
  - Linux/macOS: Applies warning controls (`-Wall`, `-Wno-deprecated-declarations`) [.bazelrc:11-12]().
  - Windows MSVC: Sets UTF-8 encoding flags (`/utf-8`), disables `min`/`max` macros (`/DNOMINMAX`), and suppresses specific truncation/deprecation warnings (`/wd4267`, `/wd4244`, `/wd4305`, `/wd4996`) [.bazelrc:23-30]().

Sources: `.bazelrc:1-31]`, `.bazelversion:1-1`()

---

## 4. Contrib Docker Image (`contrib/docker/Dockerfile`)

A community-maintained multi-stage Dockerfile builds SentencePiece in an Alpine Linux environment [contrib/docker/Dockerfile:1-34](), [contrib/docker/README.md:1-20]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StageBuild["AlpineBuildStage"]
        StageRuntime["AlpineRuntimeStage"]
    end

    subgraph "CodeEntitySpace"
        A["contrib/docker/Dockerfile:1-22"]
        B["contrib/docker/Dockerfile:26-35"]
    end

    StageBuild --> A
    StageRuntime --> B
```
*Diagram: Multi-stage Docker build process.*

### Build Stage (`FROM alpine:3.24 AS build`)
1. Installs build tools (`git`, `cmake`, `make`, `g++`, `pkgconf`) and profiling/allocation libraries (`gperftools-dev`, `tcmalloc`) from Alpine edge/testing repositories [contrib/docker/Dockerfile:1-12]().
2. Copies the workspace, creates a build directory, executes CMake configuration, compiles, and runs `make install` [contrib/docker/Dockerfile:14-22]().

### Runtime Stage (`FROM alpine:3.24`)
1. Sets up the binary execution path (`/usr/local/bin`) [contrib/docker/Dockerfile:28]().
2. Copies compiled artifacts from `/usr/local` of the build stage [contrib/docker/Dockerfile:29]().
3. Installs runtime dependencies including `libgomp` and `tcmalloc` [contrib/docker/Dockerfile:31-34]().

Sources: `contrib/docker/Dockerfile:1-35]`, `contrib/docker/README.md:1-21`()

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model_interface_test.cc](src/model_interface_test.cc)
- [src/normalizer.cc](src/normalizer.cc)
- [src/normalizer.h](src/normalizer.h)
- [src/normalizer_test.cc](src/normalizer_test.cc)
- [src/util.cc](src/util.cc)
- [src/util.h](src/util.h)
- [src/util_test.cc](src/util_test.cc)
- [third_party/darts_clone/darts.h](third_party/darts_clone/darts.h)

</details>



The SentencePiece library relies on a robust set of utility components that provide fundamental functionality used throughout the codebase. These components handle common tasks such as string manipulation, UTF-8 encoding/decoding, normalization, memory management, filesystem operations, error handling, and testing infrastructure. This page provides a high-level overview of these utility elements, serving as a parent guide to more detailed child documentation pages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Multilingual Text & Strings"]
        ResourceData["Global Resources & Data Path"]
        MathOps["Statistical & Log-Domain Calculations"]
    end

    subgraph "Code Entity Space"
        StringCode["string_util namespace\nsrc/util.h:63-160"]
        DataDirCode["GetDataDir() / SetDataDir()\nsrc/util.h:58-60"]
        LogDomainCode["log_domain::LogSum()\nsrc/util.h:211"]
        RandomCode["random::ReservoirSampler\nsrc/util.h:167"]
    end

    InputText --> StringCode
    ResourceData --> DataDirCode
    MathOps --> LogDomainCode
    MathOps --> RandomCode
```
Sources: [src/util.h:53-228]()

## String Processing and UTF-8 Handling

SentencePiece heavily relies on robust UTF-8 handling for multilingual text processing. The `string_util` namespace provides codecs for converting between UTF-8 byte sequences and `UnicodeText` vectors (`char32_t`), structural validation (`IsStructurallyValid()`), and offset mapping tables [src/util.h:63-160](). It also includes helper utilities such as CSV splitting (`util::StrSplitAsCSV()`) [src/util.h:205](), reservoir sampling (`random::ReservoirSampler`) [src/util.h:167-199](), and log-domain mathematical operations (`log_domain::LogSum()`) [src/util.h:211]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawBytes["UTF-8 Byte Stream"]
        CSVData["CSV-formatted Text"]
    end

    subgraph "Code Entity Space"
        DecodeUTF8["string_util::DecodeUTF8()\nsrc/util.cc:105-138"]
        Validate["string_util::IsStructurallyValid()\nsrc/util.cc:140-151"]
        Offsets["string_util::UTF8ToUnicodeTextAndOffsets()\nsrc/util.h:158"]
        SplitCSV["util::StrSplitAsCSV()\nsrc/util.h:205"]
    end

    RawBytes --> DecodeUTF8
    RawBytes --> Validate
    RawBytes --> Offsets
    CSVData --> SplitCSV
```
Sources: [src/util.h:63-207](), [src/util.cc:102-151]()

For details, see [String Processing and UTF-8 Handling](#6.1).

Sources: [src/util.h:63-228](), [src/util.cc:102-226]()

## Normalization and Charsmap Builder

Text normalization is a critical precursor to tokenization, ensuring that raw inputs are standardized according to rules defined in normalization TSV configuration files. SentencePiece compiles these rules into precompiled character maps (`charsmap`) using dedicated builders and administrative tools like `compile_charsmap`. The `SetDataDir()` and `GetDataDir()` functions [src/util.h:58-60]() manage the directory for global resources, including pre-compiled normalization data.

For details, see [Normalization and Charsmap Builder](#6.2).

Sources: [src/util.h:58-60](), [src/util.cc:77-92]()

## Memory Management, I/O and Error Handling

To achieve high performance and reliability across platforms, SentencePiece implements custom infrastructure including `FreeList` allocators, filesystem abstractions, initialization and logging frameworks, and robust error handling via `absl::Status` and assertion macros (`ret_check`). The `SetMinLogLevel()` function [src/util.cc:94-96]() allows runtime control over the minimum logging severity.

For details, see [Memory Management, I/O and Error Handling](#6.3).

Sources: [src/util.h:1-46](), [src/util.cc:94-96]()

## Testing and Benchmarking

Testing and performance validation are managed through a GoogleTest harness covering unit tests, parallel encoding tests, and invalid model resilience tests, alongside benchmark scripts for measuring throughput and latency across different backends. 

For details, see [Testing and Benchmarking](#6.4).

Sources: [src/util_test.cc:1-381]()

---

# Page: String Processing and UTF-8 Handling

# String Processing and UTF-8 Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/gen_unicode_scripts_code.pl](data/gen_unicode_scripts_code.pl)
- [src/unicode_script.cc](src/unicode_script.cc)
- [src/unicode_script.h](src/unicode_script.h)
- [src/unicode_script_map.h](src/unicode_script_map.h)
- [src/util.cc](src/util.cc)
- [src/util.h](src/util.h)
- [src/util_test.cc](src/util_test.cc)

</details>



This page documents the string processing utilities, UTF-8 codecs, Unicode script lookup tables, CSV parsing, and random/log-domain helper components defined in `src/util.h`, `src/util.cc`, `src/unicode_script.h`, and related files. These utilities provide the fundamental infrastructure for text manipulation, input validation, and sampling across the SentencePiece library.

## Overview of String and Utility Modules

SentencePiece implements a dedicated set of utilities under namespaces `string_util`, `random`, `util`, and `log_domain`. The architecture handles raw byte streams, transforms them into Unicode code points (`UnicodeText`), classifies scripts, parses structured metadata, and executes numerical operations in the log domain.

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        RawBytes["Raw UTF-8 Byte Stream"]
        ScriptChars["Unicode Characters & Scripts"]
        CSVText["CSV Corpus Lines"]
        LogProbs["Model Probabilities"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Decode["string_util::DecodeUTF8()\nsrc/util.cc"]
        Encode["string_util::EncodeUTF8()\nsrc/util.cc"]
        ScriptLookup["unicode_script::GetScript()\nsrc/unicode_script.cc"]
        CSVParser["util::StrSplitAsCSV()\nsrc/util.cc"]
        Sampler["random::ReservoirSampler\nsrc/util.h"]
        LogHelper["log_domain::LogSum()\nsrc/util.h"]
    end

    RawBytes --> Decode
    RawBytes --> Encode
    ScriptChars --> ScriptLookup
    CSVText --> CSVParser
    RawBytes --> Sampler
    LogProbs --> LogHelper
```

Sources: `[src/util.h:32-228]()`, `[src/util.cc:102-188]`, `[src/unicode_script.cc:15-41]()`, `[src/unicode_script_map.h:21-157]()`

---

## String Utilities and UTF-8 Codecs (`string_util`)

The `string_util` namespace within `src/util.h` and `src/util.cc` provides high-performance routines for UTF-8 string encoding, decoding, validation, byte-to-codepoint offset mapping, and POD serialization without relying on heavy external ICU dependencies for basic character tasks.

### Core Data Types and Constants

- `kUnicodeError`: Defined as `0xFFFD`, representing the Unicode replacement character used when decoding malformed sequences `[src/util.h:32-32]()`.
- `UnicodeText`: Defined as `std::vector<char32_t>`, representing a sequence of decoded Unicode code points `[src/util.h:128-128]()`.
- `UnicodeTextAndOffsets`: A struct containing a `UnicodeText` vector and an accompanying `std::vector<uint32_t> offsets` tracking the byte offset of each codepoint in the original UTF-8 string `[src/util.h:149-152]()`.

### Codec and Validation Functions

- `string_util::OneCharLen(const char* src)`: Uses a lookup bitmask array to determine the byte length of a single UTF-8 source character from its leading byte `[src/util.h:84-86]()`.
- `string_util::IsTrailByte(char x)`: Optimized check returning true if a byte falls within the continuation range `[0x80, 0xBF]` `[src/util.h:111-111]()`.
- `string_util::DecodeUTF8(const char* begin, const char* end, size_t* mblen)`: Decodes a UTF-8 sequence into a `char32_t` code point, updating `mblen` with the number of consumed bytes `[src/util.cc:105-138]()`.
- `string_util::EncodeUTF8(char32_t c, char* output)`: Encodes a `char32_t` code point into a UTF-8 character byte buffer, returning the length in bytes `[src/util.cc:153-188]()`.
- `string_util::IsStructurallyValid(absl::string_view str)`: Validates whether an entire `absl::string_view` consists of valid UTF-8 byte sequences and legal codepoints `[src/util.cc:140-151]()`.
- `string_util::UTF8ToUnicodeOffsets(absl::string_view str)`: Builds a byte-offset to codepoint index mapping table of size `str.size() + 1` `[src/util.h:90-107]()`.
- `string_util::DecodePOD<T>(absl::string_view str, T* result)`: Decodes a Plain Old Data (POD) type `T` from a `absl::string_view` by direct memory copy, verifying trivial copyability and size matching `[src/util.h:66-74]()`.
- `string_util::EncodePOD<T>(const T& value)`: Encodes a POD type `T` into a `std::string` via direct memory copy `[src/util.h:76-81]()`.

```mermaid
flowchart TD
    subgraph "Code Entity: UTF-8 Decoding Pipeline"
        Input["absl::string_view / char* begin"] --> CheckLead{"Leading Byte\n< 0x80?"}
        CheckLead -->|"Yes (1 byte)"| ASCII["Return char32_t\n*mblen = 1"]
        CheckLead -->|"No"| MultiByte["Evaluate 2, 3, or 4-byte sequence\nsrc/util.cc"]
        MultiByte --> ValidateTrail{"IsTrailByte() &&\nIsValidCodepoint()?"}
        ValidateTrail -->|"Valid"| Success["Return decoded char32_t\n*mblen = len"]
        ValidateTrail -->|"Invalid"| Error["Return kUnicodeError (0xFFFD)\n*mblen = 1"]
    end
```

Sources: `[src/util.h:32-160]()`, `[src/util.cc:102-188]()`

---

## Unicode Script Tables (`unicode_script`)

To support language-specific script handling and segmentation, SentencePiece implements a Unicode script categorization module in `src/unicode_script.h`, `src/unicode_script_map.h`, and `src/unicode_script.cc`.

### Script Classification

The `unicode_script::ScriptType` enum defines identifiers for scripts across the Unicode standard (e.g., `U_Common`, `U_Latin`, `U_Han`, etc.).

- `unicode_script::GetScript(char32_t c)`: Queries a thread-safe singleton map (`GetScriptInternal`) initialized via `InitTable` in `src/unicode_script_map.h` to return the `ScriptType` for any given Unicode code point `[src/unicode_script.cc:23-40]()`, `[src/unicode_script_map.h:21-157]()`.

```mermaid
flowchart TD
    subgraph "Code Entity: Script Lookup Flow"
        Char["char32_t c"] --> GetScriptFunc["unicode_script::GetScript(c)\nsrc/unicode_script.cc"]
        GetScriptFunc --> Singleton["static GetScriptInternal sc\nsrc/unicode_script.cc"]
        Singleton --> Init["InitTable()\nsrc/unicode_script_map.h"]
        Init --> HashMap["absl::flat_hash_map<char32_t, ScriptType>\nsmap_"]
        HashMap --> ReturnType["Return ScriptType\n(e.g., U_Latin, U_Han)"]
    end
```

Sources: `[src/unicode_script.h:1-41]()`, `[src/unicode_script_map.h:21-157]()`, `[src/unicode_script.cc:15-41]()`

---

## CSV Parsing Utility (`util::StrSplitAsCSV`)

SentencePiece provides utility functions for parsing structured text configuration and metadata files, including comma-separated values.

- `util::StrSplitAsCSV(absl::string_view text)`: Defined in `src/util.h` and implemented in `src/util.cc`, this function splits a CSV-formatted text string into a `std::vector<std::string>`, respecting quotes and escaped delimiters `[src/util.h:203-207]()`, `[src/util.cc:36-37]()`.

```mermaid
flowchart LR
    subgraph "Code Entity: CSV Splitting"
        InputText["absl::string_view text"] --> SplitCall["util::StrSplitAsCSV()\nsrc/util.cc"]
        SplitCall --> AbslSplit["absl::StrSplit()"]
        AbslSplit --> OutputVec["std::vector<std::string>"]
    end
```

Sources: `[src/util.h:203-207]()`, `[src/util.cc:36-37]()`

---

## Random Sampling and Log-Domain Helpers (`random` and `log_domain`)

Probabilistic training and tokenization models require robust pseudo-random generation, reservoir sampling, and numerical stability helpers operating in the log domain.

### Random Utilities

- `random::GetRandomGenerator()`: Returns a thread-local `absl::BitGen` instance seeded via global state `g_seed` `[src/util.h:162-165]()`, `[src/util.cc:51-64]()`. The seed can be configured using `SetRandomGeneratorSeed(uint32_t seed)` `[src/util.cc:66-72]()`.
- `random::ReservoirSampler<T>`: A template class providing reservoir sampling over streams of items of type `T` using `absl::BitGen` `[src/util.h:166-199]()`.

### Log-Domain Helpers

- `log_domain::LogSum(const std::vector<double>& xs)`: Computes the log-sum-exp operation safely across a vector of log-probabilities to prevent underflow during Viterbi or Unigram lattice evaluations `[src/util.h:209-212]()`.
- `log_domain::SanitizeDiscreteProbs(std::vector<T>* probs)`: Validates and sanitizes discrete probability vectors, ensuring finite positive values or falling back safely `[src/util.h:213-226]()`.

```mermaid
flowchart TD
    subgraph "Code Entity: Numerical & Sampling Operations"
        Stream["Data Stream / Items"] --> SamplerAdd["random::ReservoirSampler::Add()\nsrc/util.h"]
        SamplerAdd --> Uniform["absl::Uniform(gen_, ...)\nsrc/util.h"]
        
        LogVector["std::vector<double> log_probs"] --> LogSumCall["log_domain::LogSum()\nsrc/util.h"]
        LogSumCall --> StableExp["Log-Sum-Exp Stable Computation"]
    end
```

Sources: `[src/util.h:162-228]()`, `[src/util.cc:51-75]()`

---

# Page: Normalization and Charsmap Builder

# Normalization and Charsmap Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/nfkc.tsv](data/nfkc.tsv)
- [data/nfkc_cf.tsv](data/nfkc_cf.tsv)
- [data/nmt_nfkc.tsv](data/nmt_nfkc.tsv)
- [data/nmt_nfkc_cf.tsv](data/nmt_nfkc_cf.tsv)
- [doc/cli.md](doc/cli.md)
- [doc/model_proto.md](doc/model_proto.md)
- [doc/normalization.md](doc/normalization.md)
- [python/tokenizer_comparison_cheat_sheet.md](python/tokenizer_comparison_cheat_sheet.md)
- [src/builder.cc](src/builder.cc)
- [src/builder.h](src/builder.h)
- [src/builder_test.cc](src/builder_test.cc)
- [src/compile_charsmap_main.cc](src/compile_charsmap_main.cc)
- [src/model_interface_test.cc](src/model_interface_test.cc)
- [src/normalization_rule.h](src/normalization_rule.h)
- [src/normalizer.cc](src/normalizer.cc)
- [src/normalizer.h](src/normalizer.h)
- [src/normalizer_test.cc](src/normalizer_test.cc)
- [third_party/darts_clone/darts.h](third_party/darts_clone/darts.h)

</details>



This page details the text normalization subsystem and charsmap compilation architecture in SentencePiece. Text normalization transforms raw Unicode input into a standardized format using user-defined or precompiled string-to-string replacement rules prior to tokenization. The core components include `Normalizer`, `PrefixMatcher`, and `Builder`, along with the standalone `compile_charsmap` utility.

---

## 1. Architecture Overview of the Normalizer

The `Normalizer` class processes raw UTF-8 input strings into normalized sequences suitable for downstream tokenization. It applies leftmost-longest matching rules backed by a Double-Array Trie (`Darts::DoubleArray`) and handles whitespace escaping, dummy prefix insertion, and redundant whitespace removal.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        RawInput["Raw_UTF-8_Input_Text"]
        NormOutput["Normalized_Internal_Representation"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        NormalizerClass["sentencepiece::normalizer::Normalizer"]
        NormalizeMethod["Normalizer::Normalize()"]
        PrefixMethod["Normalizer::NormalizePrefix()"]
        TrieLookup["Darts::DoubleArray"]
    end

    RawInput --> NormalizeMethod
    NormalizeMethod --> NormalizerClass
    NormalizerClass --> PrefixMethod
    PrefixMethod --> TrieLookup
    TrieLookup --> NormOutput
```
Sources: [src/normalizer.h:64-156](), [src/normalizer.cc:88-196]()

---

## 2. Normalizer Implementation and Prefix Matching

The normalization pipeline is driven by `Normalizer::Normalize` and `Normalizer::NormalizePrefix`. 

### Key Classes and Functions

- **`PrefixMatcher`**: Defined in [src/normalizer.h:35-52](), this class takes a set of dictionary strings and indexes them in a `Darts::DoubleArray` trie (`trie_`). Its `PrefixMatch()` method finds the longest matching prefix for a given string view, falling back to consuming a single Unicode character if no rule matches [src/normalizer.cc:204-212]().
- **`Normalizer::Normalize`**: Handles leading/trailing whitespace removal (`remove_extra_whitespaces`), whitespace escaping (`escape_whitespaces`), and prepending/appending dummy space symbols (such as U+2581 `▅`, represented in UTF-8 as `\xe2\x96\x81`) via `add_dummy_prefix` [src/normalizer.cc:88-196]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        InputText["Input_string_view"]
        MatchedPrefix["Longest_Matching_Prefix_or_Char"]
        OutputString["Normalized_String_Buffer"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Normalize["Normalizer::Normalize()"]
        NormalizePrefix["Normalizer::NormalizePrefix()"]
        PrefixMatch["PrefixMatcher::PrefixMatch()"]
        DoubleArray["Darts::DoubleArray"]
    end

    InputText --> Normalize
    Normalize --> NormalizePrefix
    NormalizePrefix --> PrefixMatch
    PrefixMatch --> DoubleArray
    DoubleArray --> MatchedPrefix
    MatchedPrefix --> OutputString
```
Sources: [src/normalizer.h:35-156](), [src/normalizer.cc:88-212]()

---

## 3. Charsmap Builder and Precompiled Rules

The `Builder` class compiles character-to-character or string-to-string mapping tables (`CharsMap`) into a compact binary blob index (`precompiled_charsmap`) stored directly inside the model Protocol Buffer [src/builder.h:28-45]().

### Predefined Normalization Rules

SentencePiece provides several built-in normalization rules implemented via `Builder` methods and backed by TSV data files under `data/`:
- **`nmt_nfkc`**: NFKC normalization with NMT-specific whitespace normalization [src/builder.h:90-94](), [data/nmt_nfkc.tsv:1-279]() (Default rule).
- **`nfkc`**: Standard Unicode NFKC normalization [src/builder.h:55-90](), [data/nfkc.tsv:1-285]().
- **`nmt_nfkc_cf`**: `nmt_nfkc` combined with Unicode Case Folding [src/builder.h:105-105](), [data/nmt_nfkc_cf.tsv:1-285]().
- **`nfkc_cf`**: NFKC combined with Unicode Case Folding [src/builder.h:102-102](), [data/nfkc_cf.tsv:1-273]().
- **`nfc`**: Unicode Normalization Form C [src/builder.h:111-111](), [data/nfc.tsv:1-267]().
- **`nfd`**: Unicode Normalization Form D [src/builder.h:114-114]().
- **`nfkd`**: Unicode Normalization Form KD [src/builder.h:108-108]().
- **`identity`**: No normalization applied.

The `Builder::CompileCharsMap` function takes a `CharsMap` (a map from `std::vector<char32_t>` to `std::vector<char32_t>`) and serializes it into a compact binary format suitable for embedding [src/builder.h:43-44](), [src/builder.cc:178-208](). This process involves:
1. Aggregating identical target strings to reduce storage [src/builder.cc:194-207]().
2. Building a `Darts::DoubleArray` trie where keys are source character sequences and values are pointers to aggregated target strings [src/builder.cc:209-240]().
3. Storing the trie data and the aggregated target strings in the output blob.

The `Builder::RemoveRedundantMap` function optimizes the `CharsMap` by removing redundant rules [src/builder.h:135-139](), [src/builder_test.cc:34-49]().

```mermaid
classDiagram
    class Builder {
        +CompileCharsMap(CharsMap chars_map, string* output) Status
        +DecompileCharsMap(string_view blob, CharsMap* chars_map) Status
        +GetPrecompiledCharsMap(string_view name, string* output) Status
        +BuildNFKCMap(CharsMap* chars_map) Status
        +BuildNmtNFKCMap(CharsMap* chars_map) Status
        +LoadCharsMap(string_view filename, CharsMap* chars_map) Status
        +SaveCharsMap(string_view filename, const CharsMap& chars_map) Status
        +RemoveRedundantMap(CharsMap* chars_map) Status
    }

    class Normalizer {
        +Normalizer(const NormalizerSpec& spec)
        +Normalize(string_view input, string* normalized, vector<size_t>* norm_to_orig) Status
        +Normalize(string_view input) string
        -NormalizePrefix(string_view input) pair~string_view, int~
        -trie_: unique_ptr~Darts::DoubleArray~
        -normalized_: absl::string_view
    }

    Builder ..> Normalizer : "produces precompiled blob"
    Normalizer "1" *-- "1" Darts.DoubleArray : "uses"
```
Sources: [src/builder.h:28-142](), [src/builder.cc:178-208](), [src/normalizer.h:64-156](), [src/normalizer.cc:56-85](), [src/builder_test.cc:34-49]()

---

## 4. The `compile_charsmap` Tool and Embedded Data Generation

The `compile_charsmap` command-line executable (`src/compile_charsmap_main.cc`) builds the precompiled normalization rule header (`normalization_rule.h`) and binary blob files from TSV definitions [src/compile_charsmap_main.cc:35-212](). This tool embeds normalization rules directly into the SentencePiece library to avoid runtime loading of large data files.

The `normalization_rule.h` file contains a `BinaryBlob` struct array pointing to precompiled charsmaps, embedded as a `constexpr unsigned long long int` array [src/normalization_rule.h:7-120]().

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--output_precompiled_header` | bool | `false` | Generates `normalization_rule.h` embedding binary rule blobs [src/compile_charsmap_main.cc:35-36]() |
| `--output_precompiled_data` | bool | `false` | Generates standalone `<name>.bin` files for precompiled chasmaps [src/compile_charsmap_main.cc:37-38]() |

Sources: [src/compile_charsmap_main.cc:35-222](), [src/normalization_rule.h:1-120]()

---

## 5. Summary of Normalization Options

| Normalization Option | Default | Description |
| :--- | :--- | :--- |
| `normalization_rule_name` | `"nmt_nfkc"` | Pre-defined rule name (`nmt_nfkc`, `nfkc`, `nmt_nfkc_cf`, `identity`) |
| `normalization_rule_tsv` | `""` | Path to custom TSV rule file containing Unicode hex code point mappings |
| `add_dummy_prefix` | `true` | Prepends U+2581 whitespace meta-symbol to text beginning |
| `remove_extra_whitespaces` | `true` | Collapses consecutive whitespaces and trims edges |
| `escape_whitespaces` | `true` | Replaces literal spaces with U+2581 meta-symbol |

Sources: [src/normalizer.cc:103-135](), [src/normalizer.cc:143-165](), [src/normalizer.cc:175-185]()

---

# Page: Memory Management, I/O and Error Handling

# Memory Management, I/O and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/filesystem.cc](src/filesystem.cc)
- [src/filesystem.h](src/filesystem.h)
- [src/freelist.h](src/freelist.h)
- [src/init.cc](src/init.cc)
- [src/init.h](src/init.h)
- [src/ret_check.h](src/ret_check.h)

</details>



This page covers the infrastructure components of SentencePiece, including memory allocation via the `FreeList` allocator, filesystem abstractions, initialization and logging helpers, and error-checking macros built on `absl::Status`.

## Memory Management: FreeList Allocator

SentencePiece implements a specialized, high-performance memory allocator called `FreeList` to minimize heap allocation overhead during lattice parsing and tokenization tasks.

### Implementation and Data Flow

The `FreeList<T>` class is templated on type `T` and requires `T` to be both trivially copyable and of standard layout `[src/freelist.h:31-34]()`. Instead of issuing individual dynamic allocations for every node or edge in tokenization lattices, `FreeList` allocates memory in configurable blocks known as chunks `[src/freelist.h:28-38]()`.

```mermaid
graph TD
    ClientRequest["ClientRequest"] --> CheckSize{"element_index_ >= chunk_size_?"}
    CheckSize -->|Yes| IncrementChunk["IncrementChunkIndex"]
    CheckSize -->|No| FetchChunk["FetchChunk"]
    IncrementChunk --> CheckList{"chunk_index_ == freelist_.size()?"}
    CheckList -->|Yes| AllocateNew["AllocateNewChunk"]
    AllocateNew --> ZeroMem["ZeroMemory"]
    ZeroMem --> PushChunk["PushChunkToVector"]
    CheckList -->|No| ReuseChunk["ReuseExistingChunk"]
    PushChunk --> ReturnPtr["ReturnPointer"]
    ReuseChunk --> ReturnPtr
    FetchChunk --> ReturnPtr

    style ClientRequest fill:none,stroke:#000
    style CheckSize fill:none,stroke:#000
    style IncrementChunk fill:none,stroke:#000
    style FetchChunk fill:none,stroke:#000
    style CheckList fill:none,stroke:#000
    style AllocateNew fill:none,stroke:#000
    style ZeroMem fill:none,stroke:#000
    style PushChunk fill:none,stroke:#000
    style ReuseChunk fill:none,stroke:#000
    style ReturnPtr fill:none,stroke:#000
```
**FreeList Allocation Flow**

When recycling objects across multiple decoding iterations, the `Free()` method zeroes out all allocated memory chunks via `std::memset` and resets internal indices without freeing underlying memory buffers back to the operating system `[src/freelist.h:47-53]()`.

Sources: `[src/freelist.h:25-86]()`

---

## Filesystem Abstraction

SentencePiece abstracts file operations through a clean interface layer defined in `src/filesystem.h` and implemented in `src/filesystem.cc`. This allows the library to handle standard input/output streams transparently alongside regular file paths across POSIX and Windows platforms.

### Architecture of Filesystem Components

```mermaid
graph TD
    NewReadable["NewReadableFile"] --> PosixRead["PosixReadableFile"]
    PosixRead --> CheckEmptyRead{"filename.empty()?"}
    CheckEmptyRead -->|Yes| AssignCin["AssignCin"]
    CheckEmptyRead -->|No| OpenIf["OpenIfstream"]
    OpenIf --> CheckStatusRead["CheckStatus"]

    NewWritable["NewWritableFile"] --> PosixWrite["PosixWritableFile"]
    PosixWrite --> CheckEmptyWrite{"filename.empty()?"}
    CheckEmptyWrite -->|Yes| AssignCout["AssignCout"]
    CheckEmptyWrite -->|No| OpenOf["OpenOfstream"]
    OpenOf --> CheckStatusWrite["CheckStatus"]

    style NewReadable fill:none,stroke:#000
    style PosixRead fill:none,stroke:#000
    style CheckEmptyRead fill:none,stroke:#000
    style AssignCin fill:none,stroke:#000
    style OpenIf fill:none,stroke:#000
    style CheckStatusRead fill:none,stroke:#000
    style NewWritable fill:none,stroke:#000
    style PosixWrite fill:none,stroke:#000
    style CheckEmptyWrite fill:none,stroke:#000
    style AssignCout fill:none,stroke:#000
    style OpenOf fill:none,stroke:#000
    style CheckStatusWrite fill:none,stroke:#000
```
**Filesystem Abstraction Overview**

### Key Classes and Functions

- **`JoinPath`**: Cross-platform path concatenation utility that joins components using `kPathSeparator` (`/` on POSIX, `\` on Windows) `[src/filesystem.h:29-40]()`.
- **`ReadableFile`**: Abstract interface providing `ReadLine(std::string* line)` and `ReadAll(std::string* line)`, alongside status checks `[src/filesystem.h:42-51]()`.
- **`PosixReadableFile`**: Concrete implementation supporting binary/text reading and standard input redirection `[src/filesystem.cc:54-92]()`. On Windows builds with `UNICODE` defined, paths are converted via `Utf8ToWide` `[src/filesystem.cc:29-49]()`.
- **`WritableFile`**: Abstract interface providing `Write(absl::string_view text)` and `WriteLine(absl::string_view text)` `[src/filesystem.h:53-62]()`.
- **`PosixWritableFile`**: Concrete implementation wrapping `std::ofstream` or `std::cout` `[src/filesystem.cc:94-127]()`.
- **Factory Functions**: `NewReadableFile` and `NewWritableFile` instantiate default file handles `[src/filesystem.cc:131-140]()`.

Sources: `[src/filesystem.h:1-71]`, `[src/filesystem.cc:1-142]()`

---

## Initialization and Logging

Command-line utilities and library initialization routines are centralized in `src/init.h` and `src/init.cc`.

### Command Line Flag Parsing

The `ParseCommandLineFlags` function initializes the Abseil logging infrastructure and parses command-line arguments `[src/init.cc:31-57]()`.

```cpp
namespace sentencepiece {
void ParseCommandLineFlags(const char* usage, int* argc, char*** argv,
                           bool remove_arg);
}
```

Key operations inside `ParseCommandLineFlags` include:
1. Calling `absl::InitializeLog()` and setting the minimum stderr severity threshold to info `[src/init.cc:33-34]()`.
2. Configuring program usage and version messages using `PACKAGE_STRING` and `VERSION` macro constants `[src/init.cc:35-43]()`.
3. Parsing flags via `absl::ParseCommandLine` and optionally stripping processed arguments from `argv` `[src/init.cc:45-52]()`.
4. Suppressing log output if the `--quiet` flag is enabled `[src/init.cc:54-56]()`.

Sources: `[src/init.h:1-25]`, `[src/init.cc:1-59]()`

---

## Error Handling and ret_check Macros

SentencePiece uses `absl::Status` for non-fatal error propagation and provides assertion macros in `src/ret_check.h` to simplify invariant validation.

### The RET_CHECK Macros

The `RET_CHECK` family of macros evaluates conditions and returns an `absl::StatusBuilder` populated with `absl::StatusCode::kInternal` upon failure, capturing the source file and line number `[src/ret_check.h:21-34]()`.

```cpp
#ifndef RET_CHECK
#define RET_CHECK(condition)                                  \
  if (condition) {                                            \
  } else /* NOLINT */                                         \
    return absl::StatusBuilder(::absl::StatusCode::kInternal) \
           << __FILE__ << "(" << __LINE__ << ") [" << #condition << "] "
#endif
```

Additional helper macros wrap relational operators:
- `RET_CHECK_EQ(a, b)` `[src/ret_check.h:28]()`
- `RET_CHECK_NE(a, b)` `[src/ret_check.h:29]()`
- `RET_CHECK_GE(a, b)` `[src/ret_check.h:30]()`
- `RET_CHECK_LE(a, b)` `[src/ret_check.h:31]()`
- `RET_CHECK_GT(a, b)` `[src/ret_check.h:32]()`
- `RET_CHECK_LT(a, b)` `[src/ret_check.h:33]()`

Sources: `[src/ret_check.h:1-36]()`

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/.gitignore](benchmark/.gitignore)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/analyze_results.py](benchmark/analyze_results.py)
- [benchmark/download_models.py](benchmark/download_models.py)
- [benchmark/prepare_balanced_raw_multilingual.py](benchmark/prepare_balanced_raw_multilingual.py)
- [benchmark/run_bench.py](benchmark/run_bench.py)
- [doc/performance_benchmark.md](doc/performance_benchmark.md)
- [python/test/gen_stubs_test.py](python/test/gen_stubs_test.py)
- [src/filesystem_test.cc](src/filesystem_test.cc)
- [src/gtest_prod.h](src/gtest_prod.h)
- [src/invalid_model_test.cc](src/invalid_model_test.cc)
- [src/sentencepiece_processor_benchmarks_test.cc](src/sentencepiece_processor_benchmarks_test.cc)
- [src/sentencepiece_processor_parallel_test.cc](src/sentencepiece_processor_parallel_test.cc)
- [src/test_main.cc](src/test_main.cc)

</details>



This page documents the testing, validation, and benchmarking infrastructure of the SentencePiece codebase. It covers the GoogleTest unit testing suite, specialized parallel execution tests, invalid model and security regression tests, Python bindings test suites, Google Benchmark micro-benchmarks, and macro-benchmark performance documentation.

---

## 1. GoogleTest Unit Testing Architecture

The SentencePiece unit testing harness is built on top of GoogleTest and validates individual utility functions, string/UTF-8 operations, normalizer builder logic, and trainer specs. 

### Core Unit Test Suites

*   **Utility & UTF-8 Tests (`src/util_test.cc`)**: Validates POD encoding/decoding, UTF-8 decoding (`string_util::DecodeUTF8`), codepoint validation (`string_util::IsValidCodepoint`), and structural validity (`string_util::IsStructurallyValid`) `[src/util_test.cc:44-235]()`.
*   **Normalizer & Charsmap Builder Tests (`src/builder_test.cc`)**: Tests prefix-tree compilation, redundant map removal (`Builder::RemoveRedundantMap`), precompiled charsmap loading, and compilation/decompression of normalization rules `[src/builder_test.cc:33-197]()`.
*   **BPE Trainer Tests (`src/bpe_model_trainer_test.cc`)**: Verifies end-to-end Byte-Pair Encoding model training (`Trainer`), vocabulary generation, user-defined symbols, and control symbols `[src/bpe_model_trainer_test.cc:36-136]()`.
*   **Filesystem Abstraction Tests (`src/filesystem_test.cc`)**: Ensures robust handling of file streams via `NewReadableFile`, `NewWritableFile`, and cross-platform path joining (`filesystem::JoinPath`) `[src/filesystem_test.cc:25-65]()`.
*   **Model Factory Tests (`src/model_factory_test.cc`)**: Verifies that `ModelFactory::Create` can correctly instantiate different model types (Unigram, BPE, Word, Char) from a `ModelProto` `[src/model_factory_test.cc:23-59]()`.

```mermaid
graph TD
    sub54_TestRunner["Test Runner"] --> sub54_UtilTest["UtilTest (src/util_test.cc)"]
    sub54_TestRunner --> sub54_BuilderTest["BuilderTest (src/builder_test.cc)"]
    sub54_TestRunner --> sub54_BPETrainerTest["BPETrainerTest (src/bpe_model_trainer_test.cc)"]
    sub54_TestRunner --> sub54_FilesystemTest["FilesystemTest (src/filesystem_test.cc)"]
    sub54_TestRunner --> sub54_ModelFactoryTest["ModelFactoryTest (src/model_factory_test.cc)"]

    sub54_UtilTest --> sub54_DecodeUTF8["string_util::DecodeUTF8"]
    sub54_BuilderTest --> sub54_CompileCharsmap["Builder::CompileCharsmap"]
    sub54_BPETrainerTest --> sub54_Trainer["bpe::Trainer"]
    sub54_FilesystemTest --> sub54_JoinPath["filesystem::JoinPath"]
    sub54_ModelFactoryTest --> sub54_ModelFactoryCreate["ModelFactory::Create"]

    sub54_DecodeUTF8 -.-> sub54_NaturalText["Natural Language UTF-8 Byte Stream"]
    sub54_CompileCharsmap -.-> sub54_RuleTSV["Normalization TSV Assets"]
    sub54_Trainer -.-> sub54_RawCorpus["Raw Text Training Corpus"]
    sub54_JoinPath -.-> sub54_DiskFiles["On-Disk Filesystem Paths"]
    sub54_ModelFactoryCreate -.-> sub54_ModelProto["sentencepiece::ModelProto"]
```
Sources: `src/util_test.cc`, `src/builder_test.cc`, `src/bpe_model_trainer_test.cc`, `src/filesystem_test.cc`, `src/model_factory_test.cc`

---

## 2. Robustness and Security Testing: Invalid Models

To prevent crashes, out-of-bounds reads, and stack overflows on corrupted or maliciously crafted model files, SentencePiece includes explicit negative tests in `src/invalid_model_test.cc`.

### Key Regression Tests

*   **GitHub Issue #1269 (`RejectCorruptedModel1269`)**: Corrupts the `precompiled_charsmap` trie root unit with an out-of-range offset to verify that `SentencePieceProcessor::Load` catches the corruption and returns an internal `absl::Status` instead of triggering an out-of-bounds read `[src/invalid_model_test.cc:46-72]()`.
*   **GitHub Issue #1263 (`ReproduceIssue1263`)**: Injects an excessively long piece string (200KB) into a `ModelProto` to verify that `SentencePieceProcessor::Load` rejects over-long pieces safely with a `piece is too long.` error `[src/invalid_model_test.cc:75-109]()`.
*   **Charsmap Validation Tests (`CharsmapValidationTests`)**: Validates multiple corruption vectors in normalizer precompiled blobs:
    1. Blob too small (`Blob for normalization rule is broken.`) `[src/invalid_model_test.cc:123-128]()`.
    2. Trie size exceeding input blob size (`Trie data size exceeds the input blob size.`) `[src/invalid_model_test.cc:130-140]()`.
    3. Trie size not divisible by 1024 (`Trie data size is not divisible by 1024.`) `[src/invalid_model_test.cc:142-162]()`.
    4. Missing null-termination in normalized block (`normalized block must be null terminated.`) `[src/invalid_model_test.cc:164-173]()`.

Sources: `src/invalid_model_test.cc`

---

## 3. Parallel Execution and Thread-Safety Testing

Parallel encoding mechanisms are validated in `src/sentencepiece_processor_parallel_test.cc`. This test suite checks that multi-threaded encoding chunks produce identical output IDs compared to sequential encoding across different scripts and tokenization strategies.

### Test Scenarios

*   **Empty String Parallel Encoding (`ParallelEncodeTestEmptyString`)**: Ensures edge cases with zero-length inputs work identically under multi-threading `[src/sentencepiece_processor_parallel_test.cc:68-89]()`.
*   **English & Japanese Parallel Encoding (`ParallelEncodeTestEn`, `ParallelEncodeTestJaWithUNK`, `ParallelEncodeTestJaWithByte`)**: Validates correctness across varying chunk sizes (`128`, `256`, `512`) using `ThreadPool` instances `[src/sentencepiece_processor_parallel_test.cc:91-165]()`.
*   **Zero-Loop SentencePieceText Integration (`ParallelEncodeTestJaWithByteIntoSPTZeroLoops`)**: Subclasses `SentencePieceProcessor` to override reparse loops (`SentencePieceProcessorMaxLoops`) and asserts exact piece-level alignment between sequential and parallel execution `[src/sentencepiece_processor_parallel_test.cc:47-52, 167-189]()`.

Sources: `src/sentencepiece_processor_parallel_test.cc`

---

## 4. Python Wrapper and Integration Testing

Python bindings are tested via comprehensive wrapper test suites such as `python/test/gen_stubs_test.py`. 

### Key Python Test Coverage

*   **Stub Generation Synchronization (`test_committed_stub_in_sync`)**: Verifies that the generated Python type stubs (`__init__.pyi`) are in sync with the current SentencePieceProcessor API, ensuring type hints are up-to-date `[python/test/gen_stubs_test.py:47-49]()`.
*   **Method/Property Addition/Removal (`test_added_method`, `test_removed_method`, `test_added_property`)**: Tests the stub generator's ability to correctly reflect changes in the C++ API exposed through Python bindings, such as adding or removing methods and properties `[python/test/gen_stubs_test.py:51-100]()`.
*   **Module-level Leakage (`test_leaked_module_level_import_ignored`)**: Ensures that unintended module-level imports or constants do not appear in the generated stubs `[python/test/gen_stubs_test.py:101-111]()`.
*   **Determinism (`test_determinism`)**: Confirms that repeated stub generation produces identical output, ensuring consistency `[python/test/gen_stubs_test.py:113-117]()`.

Sources: `python/test/gen_stubs_test.py`

---

## 5. Performance Benchmarking and Micro-Benchmarks

Micro-benchmarks are implemented using the Google Benchmark framework in `src/sentencepiece_processor_benchmarks_test.cc`.

### Benchmark Implementations

*   **Sequential vs. Parallel Encoding (`BM_Encode`)**: Benchmarks `SentencePieceProcessor::Encode` against `SentencePieceProcessor::ParallelEncode` over full document texts (e.g., `botchan.txt`) using a shared `ThreadPool` (`kNumThreads = 16`, `kChunkLength = 10000`) `[src/sentencepiece_processor_benchmarks_test.cc:48-99, 173-183]()`.
*   **Short Line Batch Encoding (`BM_Encode_ShortLines`)**: Splits input text by newline (`absl::StrSplit`) to simulate ML model batch training workloads where numerous short sequences are tokenized sequentially `[src/sentencepiece_processor_benchmarks_test.cc:101-129, 185-188]()`.
*   **Decoding Benchmarks (`BM_Decode`)**: Measures detokenization throughput from integer IDs or piece strings back to raw text `[src/sentencepiece_processor_benchmarks_test.cc:131-171]()`.

```mermaid
graph TD
    sub54_GoogleBenchmark["Google Benchmark Framework (benchmark::State)"] --> sub54_BMEncode["BM_Encode<BenchmarkMode>"]
    sub54_GoogleBenchmark --> sub54_BMShort["BM_Encode_ShortLines"]
    sub54_GoogleBenchmark --> sub54_BMDecode["BM_Decode<DecodeInputMode>"]

    sub54_BMEncode --> sub54_ProcParallel["SentencePieceProcessor::ParallelEncode"]
    sub54_BMEncode --> sub54_ProcSeq["SentencePieceProcessor::Encode"]
    sub54_BMShort --> sub54_StrSplit["absl::StrSplit (Line-by-Line)"]
    sub54_BMDecode --> sub54_ProcDecodeIds["SentencePieceProcessor::Decode (ids)"]
    sub54_BMDecode --> sub54_ProcDecodePieces["SentencePieceProcessor::Decode (pieces)"]

    sub54_ProcParallel -.-> sub54_ThreadPool["ThreadPool (16 Threads)"]
    sub54_ProcSeq -.-> sub54_ModelProto["ModelProto (botchan_en_bpe_1000.model)"]
    sub54_StrSplit -.-> sub54_CorpusText["Text Corpus (botchan.txt)"]
    sub54_ProcDecodeIds -.-> sub54_EncodedIds["std::vector<int>"]
    sub54_ProcDecodePieces -.-> sub54_EncodedPieces["std::vector<std::string>"]
```
Sources: `src/sentencepiece_processor_benchmarks_test.cc`

---

## 6. Macro-Benchmarking and Multilingual Analysis

Performance benchmark reports (`doc/performance_benchmark.md`) evaluate end-to-end throughput across tokenizers (SentencePiece, Hugging Face Fast Tokenizers, Tiktoken) using balanced multilingual datasets derived from FLORES-200. The `benchmark/` directory contains scripts to reproduce these benchmarks.

### Macro-Benchmark Setup and Findings

*   **Environment Setup (`benchmark/README.md`)**: This script creates a Python virtual environment, installs necessary dependencies (including `pybind11`, `tiktoken`, `tokenizers`, `pandas`, `datasets`), builds the SentencePiece C++ library from source, and then builds and installs the Python wheel into the virtual environment `[benchmark/README.md:9-14]()`.
*   **Model and Data Preparation**:
    *   `benchmark/download_models.py`: Downloads pre-trained models (T5, Gemma 3, GPT2) from Hugging Face Hub, including SentencePiece's `.model` files and Hugging Face's `tokenizer.json` files `[benchmark/download_models.py:1-36]()`.
    *   `benchmark/prepare_balanced_raw_multilingual.py`: Loads the FLORES-200 dataset, extracts English, Chinese, Japanese, and Thai sentences, balances them, and replicates them to create a ~11MB raw multilingual dataset (`data/multilingual_raw_balanced.txt`) `[benchmark/prepare_balanced_raw_multilingual.py:1-57]()`.
*   **Benchmark Execution (`benchmark/run_bench.py`)**:
    *   **Dataset**: 11.29 MB raw multilingual text (English, Chinese, Japanese, Thai) with **no pre-segmentation** `[doc/performance_benchmark.md:8-9]()`.
    *   **Batch Request**: The entire dataset (60,720 sentences) is fed as a single Python `list[str]` to measure internal C++/Rust parallelization and Python wrapper overhead `[doc/performance_benchmark.md:11]()`.
    *   **Worker Process (`benchmark_worker`)**: Each benchmark run is executed in a separate process to ensure isolation and proper resource management. It sets `RAYON_NUM_THREADS` for Hugging Face tokenizers and uses `spm.ThreadPool` for SentencePiece `[benchmark/run_bench.py:62-77]()`.
    *   **Metrics**: Measures encoding duration, bytes per second, characters per second, and tokens per second `[benchmark/run_bench.py:101-110]()`.
*   **Scaling and Bottlenecks**: While native C++ core execution scales efficiently across multiple threads (releasing the GIL), Python wrapper conversion creates a scaling bottleneck because converting native structures into Python objects must be executed sequentially on the main Python thread `[doc/performance_benchmark.md:45-54]()`.
*   **Throughput Reference**: SentencePiece outperforms Python-heavy wrappers by returning direct nested lists of integers with minimal Python overhead `[doc/performance_benchmark.md:52-54]()`.

| Model Type | Model Name (Vocab Size) | Tokenizer | Multilingual Throughput (MB/s) |
| :--- | :--- | :--- | :---: |
| **Unigram** | T5 (32k) | **SentencePiece** | **27.41** |
| Unigram | T5 (32k) | Hugging Face | 3.78 |
| **BPE** | Gemma 3 (256k) | **SentencePiece** | **7.44** |
| BPE | Gemma 3 (256k) | Hugging Face | 3.66 |

```mermaid
graph TD
    sub54_User["User"] --> sub54_SetupEnv["benchmark/README.md"]
    sub54_SetupEnv --> sub54_Venv["Python Virtual Environment"]
    sub54_Venv --> sub54_InstallDeps["pip install dependencies"]
    sub54_Venv --> sub54_BuildSPCpp["Build SentencePiece C++"]
    sub54_Venv --> sub54_BuildSPPy["Build SentencePiece Python Wheel"]
    sub54_Venv --> sub54_InstallSPPy["pip install sentencepiece.whl"]

    sub54_User --> sub54_DownloadModels["benchmark/download_models.py"]
    sub54_DownloadModels --> sub54_HuggingFaceHub["Hugging Face Hub"]
    sub54_HuggingFaceHub --> sub54_ModelsDir["models/ (spiece.model, tokenizer.json)"]

    sub54_User --> sub54_PrepareData["benchmark/prepare_balanced_raw_multilingual.py"]
    sub54_PrepareData --> sub54_FLORES200["FLORES-200 Dataset"]
    sub54_FLORES200 --> sub54_DataDir["data/multilingual_raw_balanced.txt"]

    sub54_User --> sub54_RunBench["benchmark/run_bench.py"]
    sub54_RunBench --> sub54_BenchmarkWorker["benchmark_worker (multiprocessing.Process)"]
    sub54_BenchmarkWorker --> sub54_SPMProcessor["sentencepiece.SentencePieceProcessor"]
    sub54_BenchmarkWorker --> sub54_HFTokenizer["tokenizers.Tokenizer"]
    sub54_BenchmarkWorker --> sub54_Tiktoken["tiktoken.get_encoding"]
    sub54_BenchmarkWorker --> sub54_ModelsDir
    sub54_BenchmarkWorker --> sub54_DataDir
    sub54_BenchmarkWorker --> sub54_ThreadPool["spm.ThreadPool / RAYON_NUM_THREADS"]

    sub54_RunBench --> sub54_Results["Benchmark Results (JSON)"]
    sub54_Results --> sub54_AnalyzeResults["benchmark/analyze_results.py"]
    sub54_AnalyzeResults --> sub54_PerformanceDoc["doc/performance_benchmark.md"]

    sub54_SPMProcessor -.-> sub54_EncodeSP["encode()"]
    sub54_HFTokenizer -.-> sub54_EncodeHF["encode_batch()"]
    sub54_Tiktoken -.-> sub54_EncodeTT["encode_ordinary_batch()"]
```
Sources: `doc/performance_benchmark.md`, `benchmark/README.md`, `benchmark/download_models.py`, `benchmark/prepare_balanced_raw_multilingual.py`, `benchmark/run_bench.py`

---

# Page: Versioning and Releases

# Versioning and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [VERSION.txt](VERSION.txt)
- [python/src/sentencepiece/_version.py](python/src/sentencepiece/_version.py)

</details>



This document describes the versioning scheme, release process, and contribution guidelines used by SentencePiece. It covers how version numbers are managed across the C++ and Python components, where version information is stored in the codebase, the automated workflows for building and releasing packages, and how developers can contribute to the repository.

## Versioning Scheme and Version Files

SentencePiece employs a unified versioning approach where the C++ library and Python bindings share a synchronized version number following semantic versioning (`MAJOR.MINOR.PATCH`). 

The version number is declared centrally and mirrored across build configurations:
- `VERSION.txt`: Stores the master version string for the C++ library and build systems [VERSION.txt:1]().
- `python/src/sentencepiece/_version.py`: Defines `__version__` for the Python package runtime [python/src/sentencepiece/_version.py:1]().

```mermaid
flowchart TD
    subgraph "Version Files (Code Entity Space)"
        VT["VERSION.txt<br>VERSION.txt:1"]
        PYV["_version.py<br>python/src/sentencepiece/_version.py:1"]
    end
    
    subgraph "Build Integration"
        CMAKE["CMake Build System"]
        SETUP["Setuptools / cibuildwheel"]
    end
    
    VT -->|"Reads version"| CMAKE
    VT -->|"Synchronized to"| PYV
    PYV -->|"Read at runtime"| SETUP
```

Sources: [VERSION.txt:1](), [python/src/sentencepiece/_version.py:1]()

## Release Process and Automation

Releases are managed via GitHub Actions workflows triggered by pushing version tags (e.g., `v0.2.3`) to the repository. Dependabot also automates monthly dependency updates for GitHub Actions and pip packages [.github/dependabot.yml:1-23]().

### Release Workflow and Automation Overview

When a tag matching `v*` is pushed, workflows execute to compile and package binaries across multiple operating systems and architectures. Contributions and bug reports are managed via structured GitHub issue templates like `bug_report.md` [.github/ISSUE_TEMPLATE/bug_report.md:1-28]() and `feature_request.md` [.github/ISSUE_TEMPLATE/feature_request.md:1-14]().

```mermaid
flowchart TD
    subgraph "Trigger"
        TAG["Git Tag<br>refs/tags/v*"]
    end
    
    subgraph "Issue Templates"
        BUG["bug_report.md<br>.github/ISSUE_TEMPLATE/bug_report.md:1-29"]
        FEAT["feature_request.md<br>.github/ISSUE_TEMPLATE/feature_request.md:1-15"]
    end
    
    subgraph "Artifact Output"
        WHL[".whl Binary Packages"]
        SDIST[".tar.gz Source Dist"]
        CPP[".7z C++ Archives"]
    end
    
    TAG -- "Release trigger" --> WHL
    BUG -.->|"Guides reporting"| TAG
    FEAT -.->|"Guides requests"| TAG
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-28](), [.github/ISSUE_TEMPLATE/feature_request.md:1-14](), [.github/dependabot.yml:1-23]()

## Contribution Guidelines

Contributing to SentencePiece requires adherence to code style, testing standards, and licensing agreements defined in `CONTRIBUTING.md` and pull request templates.

### Contributor License Agreement (CLA)
Before any code contribution can be merged, contributors must sign the Google Individual Contributor License Agreement (CLA) or Corporate CLA, ensuring copyright ownership and distribution rights [CONTRIBUTING.md:4-12]().

### Pull Request Workflow
1. **Issues First**: Before starting on a larger contribution, it is recommended to get in touch through the issue tracker to discuss ideas and guidance [CONTRIBUTING.md:13-16]().
2. **Code Reviews**: All submissions, including those from project members, require review via GitHub pull requests [CONTRIBUTING.md:18-20]().

```mermaid
flowchart TD
    subgraph "Contribution Lifecycle"
        IDEA["Contribution Idea"]
        ISSUE["Discuss on GitHub Issue"]
        CLA["Sign Google CLA<br>CONTRIBUTING.md:4-12"]
        PR["Submit Pull Request"]
        REVIEW["Code Review by Maintainers<br>CONTRIBUTING.md:18-20"]
    end
    
    IDEA --> ISSUE
    ISSUE --> CLA
    CLA --> PR
    PR --> REVIEW
```

Sources: [CONTRIBUTING.md:1-24]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/auto_character_coverage.md](doc/auto_character_coverage.md)
- [doc/options.md](doc/options.md)
- [doc/piece_constraints.md](doc/piece_constraints.md)
- [doc/sparse_l1_unigram.md](doc/sparse_l1_unigram.md)
- [doc/special_symbols.md](doc/special_symbols.md)
- [python/src/sentencepiece/sentencepiece_model_pb2.py](python/src/sentencepiece/sentencepiece_model_pb2.py)
- [src/spec_parser.h](src/spec_parser.h)
- [src/trainer_interface.cc](src/trainer_interface.cc)
- [src/trainer_interface_test.cc](src/trainer_interface_test.cc)
- [src/unigram_model.cc](src/unigram_model.cc)
- [src/unigram_model.h](src/unigram_model.h)
- [src/unigram_model_test.cc](src/unigram_model_test.cc)

</details>



## Purpose and Scope
This page defines codebase-specific terms, terminology, abbreviations, and domain concepts used throughout the SentencePiece repository. It provides technical definitions alongside direct code pointers to implementations, classes, and helper functions within the C++ codebase.

Sources: [README.md:1-126](), [src/sentencepiece_processor.h:31-113]()

---

## Term Definitions

### Auto-character Coverage
A global vocabulary budget optimization feature (`--auto_character_coverage=true`) introduced in SentencePiece v0.2.3. It mathematically balances the trade-off between registering single characters and multi-character subwords, working alongside byte fallback (`--byte_fallback=true`) to eliminate out-of-vocabulary errors without requiring manual frequency thresholds.
* Code Pointers: `--auto_character_coverage` specification in `TrainerSpec` [python/src/sentencepiece/sentencepiece_model_pb2.py:27-59](), documentation [doc/auto_character_coverage.md:1-5]().

Sources: [python/src/sentencepiece/sentencepiece_model_pb2.py:27-59](), [doc/auto_character_coverage.md:1-5]()

---

### Byte-Fallback
A training and encoding configuration option (`byte_fallback`) that enables the tokenizer to handle any arbitrary out-of-vocabulary Unicode character or raw byte sequence by falling back to UTF-8 byte-level pieces (e.g., `<0x41>`). This guarantees zero unknown-token errors during inference.
* Code Pointers: `TrainerSpec::byte_fallback` field [python/src/sentencepiece/sentencepiece_model_pb2.py:27-59](), `TrainerInterface::VerifySpec` checks [src/trainer_interface.cc:131-132]().

Sources: [python/src/sentencepiece/sentencepiece_model_pb2.py:27-59](), [src/trainer_interface.cc:131-132]()

---

### Control Symbols vs. User-Defined Symbols
Special symbol categories defined in the trainer specification. **Control symbols** (e.g., `<s>`, `</s>`, `<pad>`) guide model control flow and are *never* tokenized from raw input text, protecting against prompt injection and jailbreaking attacks. **User-defined symbols** (e.g., `<user1>`, emojis) are guaranteed to be matched as single, indivisible tokens directly from raw input text.
* Code Pointers: `TrainerSpec::control_symbols` and `TrainerSpec::user_defined_symbols` fields [python/src/sentencepiece/sentencepiece_model_pb2.py:27-59](), detailed behavior guide [doc/special_symbols.md:1-30]().

Sources: [python/src/sentencepiece/sentencepiece_model_pb2.py:27-59](), [doc/special_symbols.md:1-30]()

---

### Lattice
A directed acyclic graph representing the search space of all possible sentence piece segmentations for an input text string. Each node corresponds to a candidate sentence piece spanning a specific Unicode position and length, weighted by its log-probability or score.
* Code Pointers: `unigram::Lattice` class [src/unigram_model.h:33-123](), `Lattice::SetSentence()` [src/unigram_model.cc:133-166](), `Lattice::Viterbi()` [src/unigram_model.cc:181-218]().

Sources: [src/unigram_model.h:33-123](), [src/unigram_model.cc:133-218]()

---

### Meta-Symbol (Whitespace Escaping)
The visible replacement symbol used to represent whitespace boundaries within text. SentencePiece escapes whitespaces with `U+2581` (`▁`), allowing whitespaces to be treated as core tokens. This makes detokenization a lossless string concatenation without language-dependent post-processing.
* Code Pointers: `TrainerInterface::kWSChar` and `TrainerInterface::kWSStr` [src/trainer_interface.cc:66-67](), `kSpaceSymbol` in `sentencepiece_processor.cc` [src/sentencepiece_processor.cc:60-60]().

Sources: [README.md:74-78](), [src/trainer_interface.cc:66-67](), [src/sentencepiece_processor.cc:60-60]()

---

### ModelInterface
The foundational abstract base class defining the common interface for all tokenization models in SentencePiece (Unigram, BPE, Word, and Character). It exposes methods for piece encoding, N-best decoding, sample encoding, and vocabulary queries.
* Code Pointers: `ModelInterface` class [src/model_interface.h:30-100](), `unigram::Model` implementation [src/unigram_model.h:125-176]().

Sources: [src/unigram_model.h:125-176]()

---

### ModelProto
The Protocol Buffer message structure defined in `sentencepiece_model.proto` that encapsulates the entire trained model state, including normalization specifications, vocabulary pieces, scores, and trainer configurations. A `.model` file is a serialized `ModelProto`.
* Code Pointers: `ModelProto` loading in `SentencePieceProcessor::Load` [src/sentencepiece_processor.cc:78-82](), `ModelProto` definition [python/src/sentencepiece/sentencepiece_model_pb2.py:27-59]().

Sources: [src/sentencepiece_processor.cc:78-82](), [python/src/sentencepiece/sentencepiece_model_pb2.py:27-59]()

---

### Normalizer
The preprocessing text normalization engine that applies NFKC normalization, handles user-defined characters, maps custom replacement rules via precompiled character maps (`charsmap`), and applies whitespace normalization.
* Code Pointers: `normalizer::Normalizer` [src/sentencepiece_processor.cc:105-115]().

Sources: [src/sentencepiece_processor.cc:105-115]()

---

### SentencePiece / Piece
A subword unit, word, or character token derived from raw text during training and utilized as the fundamental vocabulary unit during encoding and decoding.
* Code Pointers: `SentencePieceText` [src/sentencepiece_processor.h:85-88](), `EncodeResult` [src/model_interface.h:30-50]().

Sources: [README.md:13-15](), [src/sentencepiece_processor.h:85-88]()

---

### Subword Regularization & Sampling
A stochastic training and inference technique that generates multiple possible segmentations for the same input text by sampling from a probability distribution over the lattice (using Unigram temperature scaling/smoothing `theta`/`alpha` or BPE-dropout). This regularizes neural network models against noise and spelling variations.
* Code Pointers: `unigram::Lattice::Sample` [src/unigram_model.h:100-103](), `SampleEncode` [src/unigram_model.h:134-135]().

Sources: [README.md:83-94](), [src/unigram_model.h:100-103](), [src/unigram_model.h:134-135]()

---

### Viterbi & N-Best Decoding
Dynamic programming algorithms executed over a `Lattice` to compute either the single highest-scoring token segmentation path (`Viterbi()`) or a ranked list of top-N alternative segmentation paths (`NBest()`).
* Code Pointers: `Lattice::Viterbi()` [src/unigram_model.cc:181-218](), `Lattice::NBest()` [src/unigram_model.h:96-98]().

Sources: [src/unigram_model.cc:181-218](), [src/unigram_model.h:96-98]()

---

### DoubleArray Trie
A compact, memory-efficient data structure used for fast prefix matching and exact key lookups, particularly for vocabulary search. It represents a prefix tree as a pair of 1D arrays, allowing O(1) transitions between nodes.
* Code Pointers: `Darts::DoubleArray` class [src/darts.h:30-100](), `unigram::Model::trie_` member [src/unigram_model.h:169-169]().

Sources: [src/darts.h:30-100](), [src/unigram_model.h:169-169]()

---

## Architecture and Entity Bridges

### Bridge: Natural Language Input to C++ Processing Entities
This diagram maps abstract tokenization concepts from natural language input to concrete C++ classes and files in the codebase.

```mermaid
graph TD
    NLP["Raw Natural Language Text"] -->|Loads Model| SPP["SentencePieceProcessor\n[src/sentencepiece_processor.h:145]"]
    SPP -->|Normalizes Text| NORM["normalizer::Normalizer\n[src/sentencepiece_processor.cc:105]"]
    NORM -->|Segments Text| MODEL["ModelInterface\n[src/model_interface.h:30]"]
    MODEL -->|Unigram Subwords| UMODEL["unigram::Model\n[src/unigram_model.h:125]"]
    UMODEL -->|Viterbi Path / Lattice| LATTICE["unigram::Lattice\n[src/unigram_model.h:33]"]
    LATTICE -->|Returns Results| SPT["SentencePieceText Proto\n[src/sentencepiece_processor.h:87]"]
```
Sources: [src/sentencepiece_processor.h:87](), [src/sentencepiece_processor.h:145](), [src/sentencepiece_processor.cc:105](), [src/model_interface.h:30](), [src/unigram_model.h:33](), [src/unigram_model.h:125]()

---

### Bridge: Training Corpus to Unigram Lattice Architecture
This diagram connects raw text corpus inputs through the training pipeline components to the resulting model serialization structs.

```mermaid
graph TD
    CORPUS["Raw Corpus Text Files"] -->|Configures Specs| SPEC["TrainerSpec & NormalizerSpec\n[src/trainer_interface.cc:87]"]
    SPEC -->|Extracts Sentences| SEL["SentenceSelector\n[src/trainer_interface.cc:156]"]
    SEL -->|Builds Search Space| LAT["unigram::Lattice\n[src/unigram_model.h:33]"]
    LAT -->|Optimizes via EM| EM["Unigram Training Pipeline\n[src/trainer_interface.cc:1]"]
    EM -->|Serializes Output| PROTO["ModelProto Message\n[src/sentencepiece_processor.cc:78]"]
```
Sources: [src/trainer_interface.cc:1](), [src/trainer_interface.cc:87](), [src/trainer_interface.cc:156](), [src/sentencepiece_processor.cc:78](), [src/unigram_model.h:33]()