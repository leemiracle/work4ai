> 来源: [https://deepwiki.com/huggingface/tokenizers/2-core-architecture](https://deepwiki.com/huggingface/tokenizers/2-core-architecture)
> DeepWiki huggingface/tokenizers

# Core Architecture

  Relevant source files 
 - [tokenizers/README.md](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/README.md?plain=1)
 - [tokenizers/src/lib.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs)
 - [tokenizers/src/models/bpe/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/trainer.rs)
 - [tokenizers/src/models/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs)
 - [tokenizers/src/models/wordlevel/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/trainer.rs)
 - [tokenizers/src/models/wordpiece/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs)
 - [tokenizers/src/tokenizer/added_vocabulary.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/added_vocabulary.rs)
 - [tokenizers/src/tokenizer/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs)
 - [tokenizers/src/tokenizer/normalizer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/normalizer.rs)
 
  This document describes the high-level architecture of the tokenizers library's Rust core, focusing on its trait-based design, the wrapper enum pattern, and how components compose to form a complete tokenization pipeline. For details on the specific tokenization pipeline flow and data transformations, see [Tokenization Pipeline](https://deepwiki.com/huggingface/tokenizers/2.1-tokenization-pipeline). For information about individual component implementations, see [Core Components](https://deepwiki.com/huggingface/tokenizers/3-core-components).

 
## Overview

 The tokenizers library is built around a modular, trait-based architecture where each stage of tokenization is defined by a Rust trait. This design provides three key benefits:

 
 - **Flexibility**: Different implementations can be swapped in and out at each pipeline stage.
 - **Type Safety**: The Rust type system ensures compile-time correctness.
 - **Serialization**: A wrapper enum layer enables JSON serialization while maintaining type safety.
 
 The architecture consists of two primary layers:

 
 - **Trait Layer**: Abstract interfaces defining component behavior.
 - **Wrapper Layer**: Concrete enums enabling runtime polymorphism and serialization.
 
 Sources: [tokenizers/src/tokenizer/mod.rs1-127](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L1-L127) [tokenizers/src/lib.rs1-157](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L1-L157)

 
## The Five Core Traits

 The tokenization pipeline is built on five fundamental traits, each representing a stage of text processing:

 
```

```

 
### Trait Definitions

 Each trait defines a minimal interface for its stage:

 
| Trait | Key Method | Purpose | Required |
|---|---|---|---|
| Normalizer | normalize(&self, normalized: &mut NormalizedString) | Text normalization (unicode, casing, etc.) | No |
| PreTokenizer | pre_tokenize(&self, pretokenized: &mut PreTokenizedString) | Initial text splitting | No |
| Model | tokenize(&self, sequence: &str) -> Vec<Token> | Core tokenization algorithm | Yes |
| PostProcessor | process(&self, encoding: Encoding, ...) -> Encoding | Add special tokens, merge pairs | No |
| Decoder | decode(&self, tokens: Vec<String>) -> String | Convert tokens back to text | No |

 The `Model` trait also defines vocabulary operations such as `token_to_id` and `get_vocab` [tokenizers/src/tokenizer/mod.rs75-82](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L75-L82)

 Sources: [tokenizers/src/tokenizer/mod.rs56-88](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L56-L88) [tokenizers/src/tokenizer/mod.rs92-126](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L92-L126) [tokenizers/src/tokenizer/mod.rs152-159](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L152-L159)

 
## The Wrapper Enum Pattern

 While traits provide abstraction, they cannot be directly serialized or stored in heterogeneous collections. The library solves this with **wrapper enums** that contain all possible implementations of each trait.

 
### Wrapper Architecture

 
```

```

 Each wrapper enum (e.g., `ModelWrapper`, `NormalizerWrapper`) implements its respective trait by delegating to the contained variant using a match statement [tokenizers/src/models/mod.rs143-194](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L143-L194) This enables runtime polymorphism and `serde` serialization.

 Sources: [tokenizers/src/tokenizer/mod.rs34-39](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L34-L39) [tokenizers/src/models/mod.rs62-136](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L62-L136) [tokenizers/src/models/mod.rs143-194](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L143-L194)

 
## TokenizerImpl: The Core Structure

 `TokenizerImpl` is the generic structure that orchestrates the entire tokenization pipeline [tokenizers/src/tokenizer/mod.rs513-527](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L513-L527) It holds all five component types and manages the flow of data through them.

 
### Structure Definition

 
```

```

 The generic type parameters `<M, N, PT, PP, D>` represent the implementations of the core traits. Only the `model` field is required; others are optional. The `AddedVocabulary` handles user-defined tokens and special tokens that should be matched before the core model [tokenizers/src/tokenizer/added_vocabulary.rs142-167](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/added_vocabulary.rs#L142-L167)

 Sources: [tokenizers/src/tokenizer/mod.rs513-527](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L513-L527) [tokenizers/src/tokenizer/added_vocabulary.rs142-167](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/added_vocabulary.rs#L142-L167)

 
### Encoding Flow Through TokenizerImpl

 The `encode` process involves several steps, starting with extracting tokens from the `AddedVocabulary`, followed by normalization, pre-tokenization, and finally model tokenization [tokenizers/src/tokenizer/mod.rs717-761](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L717-L761)

 Sources: [tokenizers/src/tokenizer/mod.rs717-761](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L717-L761) [tokenizers/src/tokenizer/mod.rs827-845](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L827-L845)

 
## The Builder Pattern

 `TokenizerImpl` is constructed using the builder pattern via `TokenizerBuilder`. This allows for a fluent API to configure the normalizer, pre-tokenizer, and other components before building the final tokenizer instance.

 Sources: [tokenizers/src/tokenizer/mod.rs282-407](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L282-L407) [tokenizers/src/tokenizer/mod.rs537-660](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/mod.rs#L537-L660)

 
## Serialization Architecture

 The wrapper enum pattern enables JSON serialization of the entire tokenizer pipeline. The library uses a versioned approach to ensure compatibility. The `ModelWrapper` uses a tagged union approach for deserialization to handle both new and legacy formats [tokenizers/src/models/mod.rs71-135](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L71-L135)

 Sources: [tokenizers/src/tokenizer/serialization.rs1-171](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L1-L171) [tokenizers/src/models/mod.rs71-135](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L71-L135)

 
## Language Bindings Strategy

 The Rust core is exposed to Python and Node.js through FFI bindings. These bindings maintain performance by delegating the heavy lifting to the Rust core while providing idiomatic interfaces for the target languages.

 Sources: [tokenizers/src/lib.rs7-25](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/lib.rs#L7-L25) [tokenizers/README.md18-36](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/README.md?plain=1#L18-L36)
