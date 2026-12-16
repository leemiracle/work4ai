> 来源: [https://deepwiki.com/huggingface/tokenizers/7-serialization-and-configuration](https://deepwiki.com/huggingface/tokenizers/7-serialization-and-configuration)
> DeepWiki huggingface/tokenizers

# Serialization and Configuration

  Relevant source files 
 - [bindings/node/src/tokenizer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/src/tokenizer.rs)
 - [bindings/python/scripts/convert.py](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/scripts/convert.py)
 - [bindings/python/scripts/spm_parity_check.py](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/scripts/spm_parity_check.py)
 - [tokenizers/benches/bert_benchmark.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/benches/bert_benchmark.rs)
 - [tokenizers/benches/bpe_benchmark.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/benches/bpe_benchmark.rs)
 - [tokenizers/src/models/bpe/serialization.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/serialization.rs)
 - [tokenizers/src/models/wordlevel/serialization.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/serialization.rs)
 - [tokenizers/src/models/wordpiece/serialization.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/serialization.rs)
 - [tokenizers/src/normalizers/precompiled.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/normalizers/precompiled.rs)
 - [tokenizers/src/tokenizer/serialization.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs)
 - [tokenizers/src/utils/from_pretrained.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/from_pretrained.rs)
 - [tokenizers/src/utils/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/mod.rs)
 - [tokenizers/src/utils/padding.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/padding.rs)
 - [tokenizers/src/utils/progress.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/progress.rs)
 - [tokenizers/src/utils/truncation.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/truncation.rs)
 - [tokenizers/tests/common/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/tests/common/mod.rs)
 - [tokenizers/tests/from_pretrained.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/tests/from_pretrained.rs)
 - [tokenizers/tests/serialization.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/tests/serialization.rs)
 
  This document covers the serialization and configuration systems in the `tokenizers` library. These components handle persisting tokenizer state to disk, loading tokenizers from various sources including the Hugging Face Hub, and managing tokenizer configuration parameters.

 
## Overview

 The serialization system enables complete persistence of tokenizer state including all pipeline components (model, normalizer, pre-tokenizer, post-processor, decoder), added vocabulary, and configuration parameters (truncation, padding). Tokenizers can be saved to and loaded from JSON files, downloaded from the Hugging Face Hub, or serialized using pickle in Python bindings.

 **Serialization and Loading Flow**

 
```

```

 Sources: [tokenizers/src/tokenizer/serialization.rs13-47](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L13-L47) [tokenizers/src/utils/from_pretrained.rs26-68](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/from_pretrained.rs#L26-L68)

 
## JSON Serialization Format

 The tokenizer serialization system uses a versioned JSON format to persist complete tokenizer state. The format version is controlled by `SERIALIZATION_VERSION` (currently "1.0") defined in [tokenizers/src/tokenizer/serialization.rs13](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L13-L13)

 
### JSON Structure

 The serialized JSON includes all tokenizer components and configuration in a flat structure:

 **TokenizerImpl Serialization Structure**

 
```

```

 Each component is serialized using its own `Serialize` implementation. For example, the BPE model serializes its `vocab`, `merges`, and various flags like `dropout` and `byte_fallback` [tokenizers/src/models/bpe/serialization.rs9-44](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/serialization.rs#L9-L44)

 Sources: [tokenizers/src/tokenizer/serialization.rs15-48](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L15-L48) [tokenizers/src/models/bpe/serialization.rs9-44](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/serialization.rs#L9-L44)

 
### Serialization Implementation

 The `TokenizerImpl<M, N, PT, PP, D>` implements Serde's `Serialize` trait with a custom implementation that serializes all components in a specific order:

 
| Field | Type | Description |
|---|---|---|
| version | String | Format version ("1.0") |
| truncation | Option<TruncationParams> | Truncation configuration tokenizers/src/utils/truncation.rs23-29 |
| padding | Option<PaddingParams> | Padding configuration |
| added_tokens | Vec<AddedTokenWithId> | Custom added tokens with IDs tokenizers/src/tokenizer/serialization.rs10 |
| normalizer | Option<N> | Text normalization component |
| pre_tokenizer | Option<PT> | Pre-tokenization component |
| post_processor | Option<PP> | Post-processing component |
| decoder | Option<D> | Decoding component |
| model | M | Core tokenization model |

 Sources: [tokenizers/src/tokenizer/serialization.rs15-48](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L15-L48)

 
### Deserialization Implementation

 Deserialization uses a custom `TokenizerVisitor` that builds the tokenizer through `TokenizerBuilder` and validates token IDs:

 **Deserialization Process Flow**

 
```

```

 The deserialization process includes token ID validation. If an added token's ID in the JSON doesn't match the ID it receives during reconstruction, a warning is logged [tokenizers/src/tokenizer/serialization.rs155-164](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L155-L164)

 Sources: [tokenizers/src/tokenizer/serialization.rs50-171](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L50-L171)

 
### Version Compatibility

 The `SERIALIZATION_VERSION` constant ensures forward and backward compatibility. Currently set to "1.0", the deserializer checks this version and returns an error for unknown versions [tokenizers/src/tokenizer/serialization.rs116-120](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L116-L120)

 Sources: [tokenizers/src/tokenizer/serialization.rs13](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L13-L13) [tokenizers/src/tokenizer/serialization.rs116-120](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/tokenizer/serialization.rs#L116-L120)

 
## Loading from Hugging Face Hub

 The `from_pretrained()` utility enables downloading tokenizers directly from the Hugging Face Hub. This feature requires the `http` feature flag to be enabled [tokenizers/src/utils/mod.rs2-3](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/mod.rs#L2-L3)

 
### from_pretrained Implementation

 The `from_pretrained` function uses `hf-hub` to fetch `tokenizer.json` from a model repository:

 
```

```

 **Hub Download Process**

 
```

```

 Sources: [tokenizers/src/utils/from_pretrained.rs26-68](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/from_pretrained.rs#L26-L68)

 
### FromPretrainedParameters

 The download can be customized with `FromPretrainedParameters`:

 
| Parameter | Type | Default | Description |
|---|---|---|---|
| revision | String | "main" | Git branch/tag/commit |
| user_agent | HashMap<String, String> | {} | Custom user agent headers |
| token | Option<String> | None | Authentication token for private repos |

 Sources: [tokenizers/src/utils/from_pretrained.rs7-22](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/from_pretrained.rs#L7-L22)

 
## Model-Specific Serialization

 Each model implementation handles its own serialization of weights and vocabulary.

 
### BPE Serialization

 The BPE model serializes its `vocab` (mapping strings to IDs) and `merges` (pairs of strings). It supports a "legacy" format where merges are single strings separated by space, and a modern format where merges are tuples of strings [tokenizers/src/models/bpe/serialization.rs85-91](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/serialization.rs#L85-L91)

 Sources: [tokenizers/src/models/bpe/serialization.rs9-44](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/serialization.rs#L9-L44) [tokenizers/src/models/bpe/serialization.rs144-149](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/serialization.rs#L144-L149)

 
### WordLevel Serialization

 The WordLevel model serializes its `vocab` and `unk_token`. It uses `OrderedVocabIter` to ensure stable serialization order of the vocabulary [tokenizers/src/models/wordlevel/serialization.rs15-18](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/serialization.rs#L15-L18)

 Sources: [tokenizers/src/models/wordlevel/serialization.rs9-20](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/serialization.rs#L9-L20) [tokenizers/src/models/wordlevel/serialization.rs56-69](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/serialization.rs#L56-L69)

 
## Configuration Structures

 Configuration for padding and truncation is stored in dedicated structures that support serialization.

 
### TruncationParams

 Controls how sequences are shortened to fit a `max_length`.

 
 - `direction`: `TruncationDirection` (Left or Right) [tokenizers/src/utils/truncation.rs7-11](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/truncation.rs#L7-L11)
 - `max_length`: Maximum sequence length.
 - `strategy`: `TruncationStrategy` (LongestFirst, OnlyFirst, OnlySecond) [tokenizers/src/utils/truncation.rs53-58](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/truncation.rs#L53-L58)
 - `stride`: Overlap between truncated segments.
 
 Sources: [tokenizers/src/utils/truncation.rs23-29](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/truncation.rs#L23-L29)

 
### Serialization Helpers

 The library provides `impl_serde_type!` macro to handle serialization of components that require a `type` tag in JSON for polymorphic deserialization [tokenizers/src/utils/mod.rs129-222](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/mod.rs#L129-L222)

 Sources: [tokenizers/src/utils/mod.rs129-222](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/mod.rs#L129-L222)
