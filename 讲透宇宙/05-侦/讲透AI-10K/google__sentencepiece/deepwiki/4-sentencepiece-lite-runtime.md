<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · page 4 SentencePiece Lite Runtime · fetched 2026-11-19 -->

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

