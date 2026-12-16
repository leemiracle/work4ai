<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · extra page BPE, Word and Char Trainers · fetched 2026-11-19 -->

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

