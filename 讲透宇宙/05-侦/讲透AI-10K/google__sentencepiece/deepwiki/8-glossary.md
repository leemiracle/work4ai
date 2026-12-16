<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · page 8 Glossary · fetched 2026-11-19 -->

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