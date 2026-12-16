<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · extra page Model Protos and Specifications · fetched 2026-11-19 -->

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

