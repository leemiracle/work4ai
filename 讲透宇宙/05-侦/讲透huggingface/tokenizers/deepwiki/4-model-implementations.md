> 来源: [https://deepwiki.com/huggingface/tokenizers/4-model-implementations](https://deepwiki.com/huggingface/tokenizers/4-model-implementations)
> DeepWiki huggingface/tokenizers

# Model Implementations

  Relevant source files 
 - [tokenizers/src/models/bpe/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/mod.rs)
 - [tokenizers/src/models/bpe/model.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/model.rs)
 - [tokenizers/src/models/bpe/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/trainer.rs)
 - [tokenizers/src/models/bpe/word.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/word.rs)
 - [tokenizers/src/models/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs)
 - [tokenizers/src/models/unigram/lattice.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/lattice.rs)
 - [tokenizers/src/models/unigram/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/mod.rs)
 - [tokenizers/src/models/unigram/model.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/model.rs)
 - [tokenizers/src/models/unigram/serialization.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/serialization.rs)
 - [tokenizers/src/models/unigram/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/trainer.rs)
 - [tokenizers/src/models/unigram/trie.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/trie.rs)
 - [tokenizers/src/models/wordlevel/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/mod.rs)
 - [tokenizers/src/models/wordlevel/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/trainer.rs)
 - [tokenizers/src/models/wordpiece/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/mod.rs)
 - [tokenizers/src/models/wordpiece/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs)
 - [tokenizers/tests/unigram.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/tests/unigram.rs)
 
  This page provides an overview of the four tokenization model implementations in the `tokenizers` library: BPE, WordPiece, Unigram, and WordLevel. Each model implements the same `Model` trait but uses different algorithms to segment text into tokens. For detailed information about individual models, see pages [BPE (Byte Pair Encoding)](https://deepwiki.com/huggingface/tokenizers/4.1-bpe-(byte-pair-encoding)), [WordPiece](https://deepwiki.com/huggingface/tokenizers/4.2-wordpiece), [Unigram](https://deepwiki.com/huggingface/tokenizers/4.3-unigram), and [WordLevel](https://deepwiki.com/huggingface/tokenizers/4.4-wordlevel). For information about training these models, see [Training Tokenizers](https://deepwiki.com/huggingface/tokenizers/5-training-tokenizers).

 
## The Model Trait

 All models implement the `Model` trait. The trait defines the core operations required for tokenization, including converting between strings and IDs, managing vocabulary, and providing an associated trainer.

 
```

```

 The `tokenize` method is the primary entry point, taking a string and returning a `Vec<Token>` containing the token IDs, values, and byte offsets. Each model has an associated `Trainer` type that can learn vocabularies from training data.

 Sources: [tokenizers/src/models/mod.rs143-194](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L143-L194) [tokenizers/src/models/bpe/model.rs213-215](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/model.rs#L213-L215)

 
## Model Architecture

 **Model Type Hierarchy and Wrapper Pattern**

 
```

```

 The `ModelWrapper` enum enables runtime polymorphism and serialization. It implements the `Model` trait by delegating to the wrapped concrete model. This pattern allows the `TokenizerImpl` to hold a single `ModelWrapper` field that can be any of the four model types.

 Sources: [tokenizers/src/models/mod.rs60-69](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L60-L69) [tokenizers/src/models/mod.rs143-153](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L143-L153)

 
## Model Comparison

 
| Feature | BPE | WordPiece | Unigram | WordLevel |
|---|---|---|---|---|
| Algorithm | Iterative pair merging | Greedy longest-match | Probabilistic (Viterbi) | Direct lookup |
| Tokenization | Iterative merges via Word | Left-to-right longest match | Best path in Lattice | Exact word match |
| Training | BpeTrainer (Pair counts) | WordPieceTrainer (wraps BPE) | UnigramTrainer (EM) | WordLevelTrainer |
| Subword Prefix | continuing_subword_prefix | ## prefix (default) | N/A | N/A |
| UNK Handling | unk_token, byte_fallback | Required [UNK] token | unk_id, byte_fallback | Required unk_token |
| Caching | BpeCache (Thread-local) | No | Cache<String, Vec<String>> | No |
| Special Features | Dropout, fuse_unk | max_input_chars_per_word | Lattice sampling | Simple |

 Sources: [tokenizers/src/models/bpe/model.rs37-80](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/model.rs#L37-L80) [tokenizers/src/models/wordpiece/mod.rs124-130](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/mod.rs#L124-L130) [tokenizers/src/models/unigram/model.rs19-35](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/model.rs#L19-L35) [tokenizers/src/models/wordlevel/mod.rs98-103](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/mod.rs#L98-L103)

 
## Vocabulary Management

 **Vocabulary Structure Across Models**

 
```

```

 All models maintain bidirectional mappings between tokens and IDs. BPE additionally stores merge rules as pairs of token IDs with their rank and resulting token ID. Unigram uses a scored vocabulary where each token has an associated log probability, and maintains a trie for efficient common prefix search during tokenization.

 Sources: [tokenizers/src/models/bpe/model.rs20-22](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/model.rs#L20-L22) [tokenizers/src/models/wordpiece/mod.rs26-27](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/mod.rs#L26-L27) [tokenizers/src/models/unigram/model.rs15-23](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/model.rs#L15-L23) [tokenizers/src/models/wordlevel/mod.rs98-103](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/mod.rs#L98-L103)

 
## Tokenization Algorithms

 
### BPE: Iterative Merging

 BPE tokenization starts by splitting input into characters, then iteratively merges pairs according to learned merge rules. The `Word` struct manages the iterative merging of `Symbol` objects.

 
 - Split into characters and wrap in a `Word` struct.
 - Apply merges iteratively using a `QuaternaryHeap` to select the highest-ranked merge.
 - Support `dropout` by randomly skipping merges during training.
 - Handle unknown tokens via `unk_token`, `byte_fallback`, or `fuse_unk`.
 
 Sources: [tokenizers/src/models/bpe/word.rs57-105](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/word.rs#L57-L105) [tokenizers/src/models/bpe/word.rs162-213](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/word.rs#L162-L213)

 
### WordPiece: Greedy Longest-Match

 WordPiece uses a greedy longest-match algorithm. Starting from the beginning of the sequence:

 
 - Try to match the longest substring from the current position.
 - For non-initial substrings, prepend `continuing_subword_prefix` (default `##`).
 - If no valid tokenization exists, return the `unk_token`.
 - Enforces `max_input_chars_per_word` (default 100) for performance.
 
 Sources: [tokenizers/src/models/wordpiece/mod.rs224-225](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/mod.rs#L224-L225) [tokenizers/src/models/wordpiece/mod.rs43-51](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/mod.rs#L43-L51)

 
### Unigram: Probabilistic Viterbi

 Unigram uses a probabilistic model that finds the most likely tokenization by building a `Lattice`.

 
 - Use a `Trie` to perform `common_prefix_search` for all possible subwords at each position.
 - Insert candidates into a `Lattice` with their associated log-probabilities.
 - Use the Viterbi algorithm to find the path with the highest total score.
 - Support `byte_fallback` and `fuse_unk` for handling out-of-vocabulary characters.
 
 Sources: [tokenizers/src/models/unigram/model.rs170-209](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/model.rs#L170-L209) [tokenizers/src/models/unigram/lattice.rs176-217](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/lattice.rs#L176-L217)

 
### WordLevel: Direct Lookup

 WordLevel is the simplest model, performing direct vocabulary lookup:

 
 - Check if the entire input string exists in the `vocab` map.
 - If missing, return the configured `unk_token`.
 - This model requires a `PreTokenizer` (like `Whitespace`) to be effective.
 
 Sources: [tokenizers/src/models/wordlevel/mod.rs162-178](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/mod.rs#L162-L178)

 
## Performance Optimizations

 
### Caching Strategy

 BPE and Unigram both use caching to avoid re-tokenizing frequently seen sequences.

 
 - **BPE**: Uses `BpeCache` with a generation ID and a thread-local `BPE_LOCAL_CACHE` to avoid synchronization overhead.
 - **Unigram**: Caches the final `Vec<String>` of pieces using a standard `Cache` structure.
 - Both models limit caching to sequences under 512 bytes (`MAX_LENGTH`) to control memory usage.
 
 Sources: [tokenizers/src/models/bpe/model.rs37-90](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/model.rs#L37-L90) [tokenizers/src/models/unigram/model.rs22](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/model.rs#L22-L22) [tokenizers/src/utils/cache.rs3-5](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/utils/cache.rs#L3-L5)

 
### Trie-Based Prefix Search

 Unigram uses a `Trie` for efficient subword lookup. The `common_prefix_search` allows the model to find all valid vocabulary tokens starting at a specific byte offset in the input sentence.

 Sources: [tokenizers/src/models/unigram/model.rs185-200](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/model.rs#L185-L200) [tokenizers/src/models/unigram/trie.rs4-5](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/trie.rs#L4-L5)

 
## Trainer Association

 Each model defines an associated `Trainer` type used for vocabulary learning:

 
 - **BPE**: `BpeTrainer` counts pair frequencies and selects merges using an `OctonaryHeap`.
 - **WordPiece**: `WordPieceTrainer` wraps a `BpeTrainer` and converts the result to WordPiece format via `WordPiece::from_bpe`.
 - **Unigram**: `UnigramTrainer` uses the EM algorithm, calculating marginal probabilities via a `Lattice` to prune a large seed vocabulary.
 - **WordLevel**: `WordLevelTrainer` simply counts word frequencies.
 
 Sources: [tokenizers/src/models/bpe/trainer.rs197-210](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/trainer.rs#L197-L210) [tokenizers/src/models/wordpiece/trainer.rs169-182](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs#L169-L182) [tokenizers/src/models/unigram/trainer.rs49-72](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/unigram/trainer.rs#L49-L72) [tokenizers/src/models/wordlevel/mod.rs214-217](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/mod.rs#L214-L217)

 For details on specific algorithms, see:

 
 - [BPE (Byte Pair Encoding)](https://deepwiki.com/huggingface/tokenizers/4.1-bpe-(byte-pair-encoding))
 - [WordPiece](https://deepwiki.com/huggingface/tokenizers/4.2-wordpiece)
 - [Unigram](https://deepwiki.com/huggingface/tokenizers/4.3-unigram)
 - [WordLevel](https://deepwiki.com/huggingface/tokenizers/4.4-wordlevel)
