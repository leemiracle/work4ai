> 来源: [https://deepwiki.com/huggingface/tokenizers/5-training-tokenizers](https://deepwiki.com/huggingface/tokenizers/5-training-tokenizers)
> DeepWiki huggingface/tokenizers

# Training Tokenizers

  Relevant source files 
 - [bindings/python/src/encoding.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/encoding.rs)
 - [bindings/python/src/trainers.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/trainers.rs)
 - [tokenizers/src/models/bpe/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/trainer.rs)
 - [tokenizers/src/models/mod.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs)
 - [tokenizers/src/models/wordlevel/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/trainer.rs)
 - [tokenizers/src/models/wordpiece/trainer.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs)
 - [tokenizers/tests/training.rs](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/tests/training.rs)
 
  Training tokenizers involves building a vocabulary and learning segmentation rules from text corpora. The `tokenizers` library provides a unified training interface through the `Trainer` trait, with specialized implementations for each model type (BPE, Unigram, WordPiece, WordLevel).

 This page covers the common training architecture and data flow. For algorithm-specific details, see [BPE Training](https://deepwiki.com/huggingface/tokenizers/5.1-bpe-training), [Unigram Training](https://deepwiki.com/huggingface/tokenizers/5.2-unigram-training), and [WordPiece and WordLevel Training](https://deepwiki.com/huggingface/tokenizers/5.3-wordpiece-and-wordlevel-training).

 
## The Trainer Trait

 All training implementations share a common interface defined by the `Trainer` trait. This trait defines how data is ingested and how the final model is updated.

 **Key Methods defined in `Trainer`:**

 
| Method | Purpose | Implementation Detail |
|---|---|---|
| train() | Executes the training algorithm on collected data to produce a trained model. | Returns Result<Vec<AddedToken>> containing special tokens tokenizers/src/models/bpe/trainer.rs193 |
| feed() | Collects and processes training data from an iterator of strings. | Often uses parallelism (e.g., maybe_par_bridge) to count frequencies tokenizers/src/models/wordlevel/trainer.rs97-127 |
| should_show_progress() | Determines whether a progress bar should be displayed during the process. | Controlled by show_progress config tokenizers/src/models/bpe/trainer.rs166 |

 **Sources:** [tokenizers/src/models/bpe/trainer.rs184-194](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/trainer.rs#L184-L194) [tokenizers/src/models/wordlevel/trainer.rs84-127](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/trainer.rs#L84-L127) [tokenizers/src/models/wordpiece/trainer.rs184-203](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs#L184-L203)

 
### Trainer Implementations

 The library uses a wrapper pattern (`TrainerWrapper`) to provide a unified type for different training algorithms, facilitating use in the multi-language bindings.

 **Diagram: Trainer Trait System**

 
```

```

 **Sources:** [tokenizers/src/models/mod.rs14-18](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L14-L18) [bindings/python/src/trainers.rs39-50](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/trainers.rs#L39-L50)

 
## Model-Trainer Association

 Each `Model` implementation is paired with a specific `Trainer`. For example, `BPE` uses `BpeTrainer`, while `WordPiece` reuses `BpeTrainer` logic internally but wraps it in a `WordPieceTrainer`.

 **Diagram: Model-Trainer Relationships**

 
```

```

 **Sources:** [tokenizers/src/models/wordpiece/trainer.rs170-181](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs#L170-L181) [tokenizers/src/models/wordlevel/trainer.rs88-90](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/trainer.rs#L88-L90) [tokenizers/src/models/mod.rs143-145](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/mod.rs#L143-L145)

 
## Feeding Training Data

 Training data is ingested via the `feed()` method. This method takes an iterator of strings and a processing function (usually the `Tokenizer`'s pre-tokenization step) to split raw text into initial units.

 **Diagram: Data Feed Pipeline**

 
```

```

 In `WordLevelTrainer`, the `feed` method uses `maybe_par_bridge` to parallelize the counting of words across available CPU cores [tokenizers/src/models/wordlevel/trainer.rs103-112](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/trainer.rs#L103-L112)

 **Sources:** [tokenizers/src/models/wordlevel/trainer.rs97-127](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/trainer.rs#L97-L127) [tokenizers/src/models/bpe/trainer.rs190](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/trainer.rs#L190-L190)

 
## Configuration via Builders

 Trainers are constructed using a builder pattern (e.g., `BpeTrainerBuilder`, `WordPieceTrainerBuilder`) to manage complex configurations.

 **Common Configuration Options:**

 
| Option | Description | Code Reference |
|---|---|---|
| vocab_size | Target size of the final vocabulary. | tokenizers/src/models/bpe/trainer.rs94-97 |
| min_frequency | Minimum occurrences for a token to be kept. | tokenizers/src/models/bpe/trainer.rs87-90 |
| special_tokens | List of AddedToken to ensure are in the vocab. | tokenizers/src/models/bpe/trainer.rs120-123 |
| limit_alphabet | Maximum number of initial characters to keep. | tokenizers/src/models/bpe/trainer.rs127-130 |
| show_progress | Toggles progress reporting (Indicatif, JsonLines, or Silent). | tokenizers/src/models/bpe/trainer.rs101-116 |

 **Sources:** [tokenizers/src/models/bpe/trainer.rs56-177](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/bpe/trainer.rs#L56-L177) [tokenizers/src/models/wordpiece/trainer.rs11-90](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs#L11-L90)

 
## Model-Specific Training Approaches

 
### BPE Training (`BpeTrainer`)

 Learns merge rules by iteratively pairing the most frequent adjacent tokens. It supports alphabet limiting and specific subword prefixes/suffixes like `continuing_subword_prefix` and `end_of_word_suffix`. For details, see [BPE Training](https://deepwiki.com/huggingface/tokenizers/5.1-bpe-training).

 
### Unigram Training (`UnigramTrainer`)

 Uses an Expectation-Maximization (EM) algorithm to find the optimal set of subword units based on a probabilistic model. For details, see [Unigram Training](https://deepwiki.com/huggingface/tokenizers/5.2-unigram-training).

 
### WordPiece and WordLevel Training

 `WordPieceTrainer` reuses the `BpeTrainer` logic [tokenizers/src/models/wordpiece/trainer.rs170-171](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs#L170-L171) but enforces WordPiece-specific conventions like the `##` prefix [tokenizers/src/models/wordpiece/trainer.rs18-19](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs#L18-L19) `WordLevelTrainer` simply counts word frequencies and selects the top `vocab_size` tokens [tokenizers/src/models/wordlevel/trainer.rs58-74](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/trainer.rs#L58-L74) For details, see [WordPiece and WordLevel Training](https://deepwiki.com/huggingface/tokenizers/5.3-wordpiece-and-wordlevel-training).

 **Sources:** [tokenizers/src/models/wordpiece/trainer.rs94-96](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordpiece/trainer.rs#L94-L96) [tokenizers/src/models/wordlevel/trainer.rs39-81](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/src/models/wordlevel/trainer.rs#L39-L81)
