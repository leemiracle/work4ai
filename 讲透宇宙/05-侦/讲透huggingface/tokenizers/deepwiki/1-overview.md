> 来源: [https://deepwiki.com/huggingface/tokenizers/1-overview](https://deepwiki.com/huggingface/tokenizers/1-overview)
> DeepWiki huggingface/tokenizers

# Overview

  Relevant source files 
 - [README.md](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1)
 - [bindings/node/.prettierignore](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/.prettierignore)
 - [bindings/node/Cargo.toml](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Cargo.toml)
 - [bindings/node/README.md](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/README.md?plain=1)
 - [bindings/node/examples/documentation/pipeline.test.ts](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/examples/documentation/pipeline.test.ts)
 - [bindings/node/examples/documentation/quicktour.test.ts](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/examples/documentation/quicktour.test.ts)
 - [bindings/node/lib/bindings/encoding.test.ts](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/lib/bindings/encoding.test.ts)
 - [bindings/python/Cargo.toml](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Cargo.toml)
 - [bindings/python/README.md](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/README.md?plain=1)
 - [docs/source/components.rst](https://github.com/huggingface/tokenizers/blob/d5827816/docs/source/components.rst)
 - [docs/source/entities.inc](https://github.com/huggingface/tokenizers/blob/d5827816/docs/source/entities.inc)
 - [docs/source/index.rst](https://github.com/huggingface/tokenizers/blob/d5827816/docs/source/index.rst)
 - [docs/source/pipeline.rst](https://github.com/huggingface/tokenizers/blob/d5827816/docs/source/pipeline.rst)
 - [docs/source/quicktour.rst](https://github.com/huggingface/tokenizers/blob/d5827816/docs/source/quicktour.rst)
 - [tokenizers/Cargo.toml](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml)
 - [tokenizers/README.md](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/README.md?plain=1)
 - [tokenizers/src/lib.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs)
 
  This page provides an architectural overview of the `tokenizers` repository, a high-performance tokenization library designed for Natural Language Processing (NLP) applications. The library implements modern tokenization algorithms with a focus on performance and versatility across multiple programming languages.

 For installation and basic usage examples, see [Getting Started](https://deepwiki.com/huggingface/tokenizers/1.1-getting-started). For detailed information about the tokenization pipeline flow, see [Tokenization Pipeline](https://deepwiki.com/huggingface/tokenizers/2.1-tokenization-pipeline). For individual component details, see [Core Components](https://deepwiki.com/huggingface/tokenizers/3-core-components).

 
## Purpose and Scope

 The `tokenizers` library provides:

 
 - A **high-performance Rust core** implementing BPE, WordPiece, Unigram, and WordLevel tokenization algorithms [tokenizers/Cargo.toml15-18](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml#L15-L18)
 - **Language bindings** for Python and Node.js with idiomatic APIs [README.md35-42](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1#L35-L42)
 - A **modular pipeline architecture** where components (normalizers, pre-tokenizers, models, post-processors, decoders) can be composed [bindings/python/README.md171-180](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/README.md?plain=1#L171-L180)
 - **Training capabilities** to build custom tokenizers from scratch [README.md75-82](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1#L75-L82)
 - **Serialization support** for saving and loading tokenizers via JSON [tokenizers/src/lib.rs112](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L112-L112)
 
 The library is distributed via crates.io (Rust), PyPI (Python), and npm (Node.js).

 Sources: [tokenizers/Cargo.toml1-18](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml#L1-L18) [README.md16-42](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1#L16-L42) [tokenizers/src/lib.rs7-25](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L7-L25)

 
## Multi-Language Architecture

 The repository follows a three-tier architecture where a single Rust core provides the implementation, with language-specific bindings exposing functionality to different ecosystems.

 **Architecture: Three-Tier Design**

 
```

```

 Sources: [tokenizers/Cargo.toml1-10](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml#L1-L10) [bindings/python/Cargo.toml1-17](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Cargo.toml#L1-L17) [bindings/node/Cargo.toml1-16](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Cargo.toml#L1-L16) [bindings/python/README.md78-82](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/README.md?plain=1#L78-L82)

 
### Language Binding Characteristics

 
| Language | FFI Technology | Key Features | Package Name |
|---|---|---|---|
| Rust | Native | Full API access, zero-cost abstractions | tokenizers |
| Python | PyO3 | Thread safety via Arc<RwLock>, async support (Tokio) | tokenizers |
| Node.js | napi-rs | Native addons, multi-platform support | tokenizers |

 The Python bindings use `PyO3` [bindings/python/Cargo.toml17](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Cargo.toml#L17-L17) and integrate with `tokio` for async runtimes [bindings/python/Cargo.toml18-19](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Cargo.toml#L18-L19) The Node.js bindings utilize `napi-rs` to provide native performance within the Node ecosystem [bindings/node/Cargo.toml13](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Cargo.toml#L13-L13)

 Sources: [bindings/python/Cargo.toml17-19](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Cargo.toml#L17-L19) [bindings/node/Cargo.toml13-16](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Cargo.toml#L13-L16) [bindings/python/README.md78-82](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/README.md?plain=1#L78-L82)

 
## Core Pipeline Architecture

 Every tokenization operation flows through a configurable pipeline. The pipeline processes raw text into an `Encoding` object containing IDs, tokens, and offsets.

 **Tokenization Pipeline Flow**

 
```

```

 Sources: [tokenizers/src/lib.rs13-25](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L13-L25) [docs/source/pipeline.rst4-10](https://github.com/huggingface/tokenizers/blob/d5827816/docs/source/pipeline.rst#L4-L10) [README.md19-29](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1#L19-L29)

 
### Pipeline Component Roles

 
| Component | Required | Purpose | Examples |
|---|---|---|---|
| AddedVocabulary | Optional | Manage custom tokens (e.g., [MASK]) and special tokens | AddedToken tokenizers/src/lib.rs75 |
| Normalizer | Optional | Text cleaning, Unicode normalization, lowercasing | NFC, Strip tokenizers/src/lib.rs71 |
| PreTokenizer | Optional | Initial segmentation (splitting on whitespace, punctuation) | Whitespace, ByteLevel README.md70-72 |
| Model | Required | Core subword algorithm (BPE, WordPiece, etc.) | BPE, WordPiece, Unigram README.md58-65 |
| PostProcessor | Optional | Add special tokens (CLS/SEP) and generate type IDs | ByteLevel tokenizers/src/lib.rs102 |
| Decoder | Optional | Convert token IDs back to human-readable text | ByteLevel tokenizers/src/lib.rs103 |

 Sources: [tokenizers/src/lib.rs13-25](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L13-L25) [README.md58-73](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1#L58-L73) [docs/source/pipeline.rst47-187](https://github.com/huggingface/tokenizers/blob/d5827816/docs/source/pipeline.rst#L47-L187)

 
## Trait-Based Component System

 The library uses a trait-based design in Rust to ensure a consistent interface across different implementations.

 **Trait System and Wrapper Pattern**

 
```

```

 Sources: [tokenizers/src/lib.rs134-150](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L134-L150) [README.md58-73](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1#L58-L73) [bindings/python/README.md171-180](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/README.md?plain=1#L171-L180)

 
## Model Implementations

 The library provides four primary models, each suited for different architectures and training objectives.

 
| Model | Algorithm | Primary Use Case |
|---|---|---|
| BPE | Byte Pair Encoding | GPT-2, RoBERTa, Llama tokenizers/Cargo.toml53 |
| WordPiece | Greedy subword matching | BERT bindings/node/examples/documentation/pipeline.test.ts97 |
| Unigram | Probabilistic subword model | T5, SentencePiece tokenizers/Cargo.toml49 |
| WordLevel | Direct word-to-ID mapping | Simple vocabularies README.md58 |

 Sources: [tokenizers/Cargo.toml13](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml#L13-L13) [README.md58-65](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1#L58-L65) [tokenizers/src/lib.rs22-23](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L22-L23)

 
## Performance and Parallelism

 The library is optimized for speed using Rust's safety and concurrency features.

 
 - **Rayon Integration**: Used for parallelizing batch encoding [tokenizers/Cargo.toml78-79](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml#L78-L79)
 - **Environment Control**: Parallelism can be tuned by setting the `RAYON_RS_NUM_THREADS` environment variable [tokenizers/src/lib.rs121-123](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L121-L123)
 - **Speed**: Capable of tokenizing 1 GB of text in under 20 seconds [README.md22-23](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1#L22-L23)
 
 Sources: [tokenizers/Cargo.toml78-79](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml#L78-L79) [tokenizers/src/lib.rs120-123](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L120-L123) [README.md22-23](https://github.com/huggingface/tokenizers/blob/d5827816/README.md?plain=1#L22-L23)

 
## Project Structure

 
```
tokenizers/
├── tokenizers/              # Rust core library
│   ├── src/                 # Core implementation [tokenizers/Cargo.toml:33]
│   ├── benches/             # Performance benchmarks [tokenizers/Cargo.toml:36-71]
│   └── Cargo.toml           # Core dependencies
├── bindings/
│   ├── python/              # PyO3 Python bindings
│   │   ├── py_src/          # Python source
│   │   └── Cargo.toml
│   └── node/                # napi-rs Node.js bindings
│       ├── examples/        # Node.js usage examples
│       └── Cargo.toml
└── README.md                # Project overview
```

 Sources: [tokenizers/Cargo.toml1-100](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml#L1-L100) [bindings/python/Cargo.toml1-30](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Cargo.toml#L1-L30) [bindings/node/Cargo.toml1-20](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Cargo.toml#L1-L20)

 
## Next Steps

 
 - **For quick start instructions**: See [Getting Started](https://deepwiki.com/huggingface/tokenizers/1.1-getting-started)
 - **For pipeline details**: See [Tokenization Pipeline](https://deepwiki.com/huggingface/tokenizers/2.1-tokenization-pipeline)
 - **For component details**: See [Core Components](https://deepwiki.com/huggingface/tokenizers/3-core-components)
 - **For Python usage**: See [Python Bindings](https://deepwiki.com/huggingface/tokenizers/6.1-python-bindings)
 - **For Node.js usage**: See [Node.js Bindings](https://deepwiki.com/huggingface/tokenizers/6.2-node.js-bindings)
