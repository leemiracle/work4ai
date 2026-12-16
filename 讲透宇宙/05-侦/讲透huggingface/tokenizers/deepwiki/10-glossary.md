> 来源: [https://deepwiki.com/huggingface/tokenizers/10-glossary](https://deepwiki.com/huggingface/tokenizers/10-glossary)
> DeepWiki huggingface/tokenizers

# Glossary

  Relevant source files 
 - [bindings/node/Cargo.toml](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Cargo.toml)
 - [bindings/python/Cargo.toml](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Cargo.toml)
 - [bindings/python/src/decoders.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/decoders.rs)
 - [bindings/python/src/lib.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/lib.rs)
 - [bindings/python/src/normalizers.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/normalizers.rs)
 - [bindings/python/src/pre_tokenizers.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/pre_tokenizers.rs)
 - [bindings/python/src/processors.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/processors.rs)
 - [tokenizers/Cargo.toml](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml)
 - [tokenizers/benches/truncation_benchmark.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/benches/truncation_benchmark.rs)
 - [tokenizers/src/models/bpe/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/mod.rs)
 - [tokenizers/src/models/bpe/model.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/model.rs)
 - [tokenizers/src/models/bpe/word.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/word.rs)
 - [tokenizers/src/models/unigram/lattice.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/lattice.rs)
 - [tokenizers/src/models/unigram/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/mod.rs)
 - [tokenizers/src/models/unigram/model.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/model.rs)
 - [tokenizers/src/models/unigram/serialization.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/serialization.rs)
 - [tokenizers/src/models/unigram/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/trainer.rs)
 - [tokenizers/src/models/unigram/trie.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/trie.rs)
 - [tokenizers/src/models/wordlevel/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/mod.rs)
 - [tokenizers/src/models/wordpiece/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/mod.rs)
 - [tokenizers/src/pre_tokenizers/bert.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/pre_tokenizers/bert.rs)
 - [tokenizers/src/pre_tokenizers/byte_level.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/pre_tokenizers/byte_level.rs)
 - [tokenizers/src/pre_tokenizers/delimiter.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/pre_tokenizers/delimiter.rs)
 - [tokenizers/src/pre_tokenizers/metaspace.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/pre_tokenizers/metaspace.rs)
 - [tokenizers/src/pre_tokenizers/unicode_scripts/pre_tokenizer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/pre_tokenizers/unicode_scripts/pre_tokenizer.rs)
 - [tokenizers/src/pre_tokenizers/whitespace.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/pre_tokenizers/whitespace.rs)
 - [tokenizers/src/tokenizer/added_vocabulary.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/added_vocabulary.rs)
 - [tokenizers/src/tokenizer/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs)
 - [tokenizers/src/tokenizer/normalizer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/normalizer.rs)
 - [tokenizers/src/tokenizer/pre_tokenizer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/pre_tokenizer.rs)
 - [tokenizers/tests/unigram.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/tests/unigram.rs)
 
  This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the `tokenizers` library.

 
## Core Concepts

 
### AddedToken

 A token that is manually added to the vocabulary, separate from the tokens learned during model training. `AddedToken` objects can be configured with specific matching behaviors, such as whether they should match only single words, strip surrounding whitespace, or be treated as "special" tokens (which are typically not normalized and can be skipped during decoding).

 
 - **Code Pointers:** 
 - `AddedToken` struct: [tokenizers/src/tokenizer/added_vocabulary.rs17-30](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/added_vocabulary.rs#L17-L30)
 - Configuration methods (lstrip, rstrip, normalized): [tokenizers/src/tokenizer/added_vocabulary.rs45-77](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/added_vocabulary.rs#L45-L77)
 - Python implementation: [bindings/python/src/lib.rs59](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/lib.rs#L59-L59)
 
 
### Encoding

 The primary data structure returned by the tokenization process. It contains the resulting IDs, tokens, attention masks, type IDs, and critical offset mappings back to the original string. It also handles overflowing tokens resulting from truncation.

 
 - **Code Pointers:** 
 - `Encoding` struct: [tokenizers/src/tokenizer/encoding.rs25-45](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/encoding.rs#L25-L45)
 - Merge logic: [tokenizers/src/tokenizer/mod.rs147](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L147-L147)
 
 
### NormalizedString

 A specialized string wrapper that tracks transformations (like lowercasing or NFD normalization) while maintaining a byte-level alignment map to the original input string. This allows the system to provide offsets relative to the "Original" text even after "Normalized" text has been tokenized.

 
 - **Code Pointers:** 
 - `NormalizedString` struct: [tokenizers/src/tokenizer/normalizer.rs105-117](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/normalizer.rs#L105-L117)
 - Alignment mapping: [tokenizers/src/tokenizer/normalizer.rs110-112](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/normalizer.rs#L110-L112)
 - Offset conversion logic: [tokenizers/src/tokenizer/normalizer.rs156-185](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/normalizer.rs#L156-L185)
 
 
---

 
## Tokenization Pipeline Stages

 The following diagram illustrates the transition from raw text (Natural Language Space) to the structured entities in the code (Code Entity Space).

 **Text to Code Entity Flow**

 
```

```

 *Sources: [tokenizers/src/tokenizer/mod.rs1-10](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L1-L10) [tokenizers/src/tokenizer/mod.rs56-156](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L56-L156)*

 
### Normalizer

 The first stage of the pipeline. It implements the `Normalizer` trait to transform the input string into a canonical form (e.g., NFD, NFKC).

 
 - **Trait Definition:** [tokenizers/src/tokenizer/mod.rs56-58](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L56-L58)
 - **Implementation Example:** [bindings/python/src/normalizers.rs109-113](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/normalizers.rs#L109-L113)
 
 
### PreTokenizer

 Responsible for splitting the normalized string into smaller chunks (e.g., on whitespace or punctuation) before the `Model` processes them. It splits a `PreTokenizedString`.

 
 - **Trait Definition:** [tokenizers/src/tokenizer/mod.rs65-67](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L65-L67)
 - **ByteLevel Implementation:** [tokenizers/src/pre_tokenizers/byte_level.rs119-148](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/pre_tokenizers/byte_level.rs#L119-L148)
 
 
### Model

 The core algorithm used to map strings to IDs (e.g., BPE, WordPiece, Unigram, WordLevel).

 
 - **Trait Definition:** [tokenizers/src/tokenizer/mod.rs70-118](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L70-L118)
 - **Implementations:** [tokenizers/src/tokenizer/mod.rs36](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L36-L36)
 
 
### PostProcessor

 The final stage that handles adding special tokens (like `[CLS]` or `[SEP]`), generating type IDs, and merging encodings.

 
 - **Trait Definition:** [tokenizers/src/tokenizer/mod.rs122-156](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L122-L156)
 - **ByteLevel Implementation:** [tokenizers/src/pre_tokenizers/byte_level.rs175-196](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/pre_tokenizers/byte_level.rs#L175-L196)
 
 
---

 
## Algorithm Specific Terms

 
### BPE (Byte Pair Encoding)

 A subword tokenization method that iteratively merges the most frequent pair of adjacent tokens.

 
 - **MergeMap:** A hash map storing the rank and resulting ID of pairs: [tokenizers/src/models/bpe/model.rs22](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/model.rs#L22-L22)
 - **BpeCache:** A thread-local cache used to speed up the BPE encoding hot path: [tokenizers/src/models/bpe/model.rs37-80](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/model.rs#L37-L80)
 
 
### Unigram

 A probabilistic subword tokenization method that starts with a large vocabulary and prunes it based on the likelihood of the training data using the EM algorithm.

 
 - **Lattice:** A directed acyclic graph representing all possible tokenizations of a sentence: [tokenizers/src/models/unigram/trainer.rs1](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/trainer.rs#L1-L1)
 - **Digamma:** A function used during the M-step of Unigram training: [tokenizers/src/models/unigram/trainer.rs17-30](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/trainer.rs#L17-L30)
 
 
---

 
## Technical Jargon

 
| Term | Definition | Code Reference |
|---|---|---|
| Offset Referential | Specifies if an offset index refers to the Original string or the Normalized string. | tokenizers/src/tokenizer/normalizer.rs10-13 |
| SplitDelimiterBehavior | Determines how a delimiter (like a space) is handled during splitting (Removed, Isolated, Merged, etc). | tokenizers/src/tokenizer/normalizer.rs82-88 |
| Byte Fallback | A feature where characters not in the vocab are broken down into their UTF-8 bytes. | tokenizers/src/models/bpe/model.rs103 |
| Continuing Subword Prefix | A string prepended to subwords that are not the start of a word (e.g., ## in BERT). | tokenizers/src/models/bpe/model.rs100 |
| Sequence ID | An integer identifying which input sentence a token belongs to in a pair. | tokenizers/src/tokenizer/mod.rs138-143 |

 
---

 
## System Architecture Mapping

 The following diagram maps high-level system components to their specific Rust wrappers and traits used in the multi-language bindings.

 **Binding Architecture Mapping**

 
```

```

 *Sources: [bindings/python/src/lib.rs51-80](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/lib.rs#L51-L80) [bindings/python/src/pre_tokenizers.rs42-44](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/pre_tokenizers.rs#L42-L44) [bindings/python/src/decoders.rs40-42](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/decoders.rs#L40-L42) [tokenizers/src/tokenizer/mod.rs34-39](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L34-L39)*

 
---

 **Sources:**

 
 - `tokenizers/src/tokenizer/mod.rs`
 - `tokenizers/src/tokenizer/added_vocabulary.rs`
 - `tokenizers/src/tokenizer/normalizer.rs`
 - `tokenizers/src/tokenizer/encoding.rs`
 - `tokenizers/src/pre_tokenizers/byte_level.rs`
 - `tokenizers/src/models/bpe/model.rs`
 - `tokenizers/src/models/unigram/trainer.rs`
 - `bindings/python/src/lib.rs`
 - `bindings/python/src/pre_tokenizers.rs`
 - `bindings/python/src/normalizers.rs`
 - `bindings/python/src/decoders.rs`
