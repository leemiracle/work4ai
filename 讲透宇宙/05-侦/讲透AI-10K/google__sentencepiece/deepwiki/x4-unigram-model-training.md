<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · extra page Unigram Model Training · fetched 2026-11-19 -->

# Unigram Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/auto_character_coverage.md](doc/auto_character_coverage.md)
- [doc/sparse_l1_unigram.md](doc/sparse_l1_unigram.md)
- [src/unigram_model_trainer.cc](src/unigram_model_trainer.cc)
- [src/unigram_model_trainer.h](src/unigram_model_trainer.h)
- [src/unigram_model_trainer_test.cc](src/unigram_model_trainer_test.cc)

</details>



## Purpose and Scope
This page details the internal implementation of the Unigram language model trainer in SentencePiece (`sentencepiece::unigram::Trainer`), responsible for building a subword vocabulary from a raw text corpus via likelihood maximization, suffix-array-based seed piece extraction, Expectation-Maximization (EM) optimization, and heuristic or sparse pruning.

Sources: `src/unigram_model_trainer.h:36-126`, `src/unigram_model_trainer.cc:191-210`

---

## 1. Seed Piece Mining & Suffix Arrays

The Unigram training process begins by generating an initial candidate set of subword pieces ("seed pieces") from the training corpus. This can be loaded from an external file via `LoadSeedSentencePiecesFromFile` or dynamically mined using parallel suffix arrays (`MakeSeedSentencePiecesFromCorpus`) (`[src/unigram_model_trainer.h:80-86]`) via the bundled `libsais` library.

### Seed Mining Data Flow
The following diagram connects natural language corpus processing concepts to the specific C++ classes and functions responsible for text extraction and frequency scoring:

```mermaid
graph TD
    RawCorpusText["RawCorpusText"] -->|LoadSentences| TrainerInterfaceSentences["TrainerInterface::sentences_"]
    TrainerInterfaceSentences -->|MakeSeedSentencePiecesFromCorpus| LibsaisGsa["libsais_omp_gsa"]
    LibsaisGsa -->|SuffixArraySubstrings| BoundedPriorityQueue["BoundedPriorityQueue"]
    BoundedPriorityQueue -->|CalculatePieceScore| InitialSeedPieces["InitialSeedPieces"]
    
    subgraph CodeEntitySpace
        TrainerInterfaceSentences["TrainerInterface::sentences_"]
        LibsaisGsa["libsais_omp_gsa (from libsais.h)"]
        BoundedPriorityQueue["BoundedPriorityQueue (src/unigram_model_trainer.cc)"]
        InitialSeedPieces["TrainerModel::SentencePieces"]
    end
```
Sources: `src/unigram_model_trainer.cc:75-188`, `src/unigram_model_trainer.h:83-86`

`BoundedPriorityQueue` (`[src/unigram_model_trainer.cc:75-188]`) aggregates substring counts and computes piece scores using a length-penalty power factor (`FLAGS_seed_piece_length_power`), periodically invoking quickselect-based garbage collection `MaybeGc()` (`[src/unigram_model_trainer.cc:89-93]`) to manage memory. The score calculation function `CalculatePieceScore` (`[src/unigram_model_trainer.cc:144-148]`) uses `string_util::UTF8Len` to get the length of the piece in Unicode characters.

Sources: `src/unigram_model_trainer.cc:75-188`, `src/unigram_model_trainer.cc:144-148`

---

## 2. Expectation-Maximization (EM) Training Pipeline

Once seed pieces are established, the trainer enters an iterative optimization loop alternating between the E-step (Expectation) and M-step (Maximization) to estimate the unigram symbol occurrence probabilities.

### EM Iteration Architecture
The diagram below illustrates how corpus sentences and natural text sequences are evaluated against the current model parameters (`TrainerModel`) during the EM phases:

```mermaid
graph TD
    CorpusSentences["CorpusSentences"] -->|RunEStep| ExpectationStep["unigram::Trainer::RunEStep"]
    TrainerModelObj["unigram::TrainerModel"] -->|ModelParameters| ExpectationStep
    ExpectationStep -->|ComputeExpectedCounts| VectorFloatExpectedCounts["std::vector<float> expected_counts"]
    VectorFloatExpectedCounts -->|RunMStep| MaximizationStep["unigram::Trainer::RunMStep"]
    MaximizationStep -->|UpdateProbabilities| NewTrainerModelPieces["unigram::TrainerModel::SentencePieces"]
    NewTrainerModelPieces -->|PruneSentencePieces| PrunedVocabulary["unigram::TrainerModel::SentencePieces"]
    
    subgraph CodeEntitySpace
        TrainerModelObj["unigram::TrainerModel"]
        ExpectationStep["unigram::Trainer::RunEStep"]
        VectorFloatExpectedCounts["std::vector<float> expected_counts"]
        MaximizationStep["unigram::Trainer::RunMStep"]
        NewTrainerModelPieces["unigram::TrainerModel::SentencePieces"]
        PrunedVocabulary["unigram::TrainerModel::SentencePieces"]
    end
```
Sources: `src/unigram_model_trainer.h:36-60`, `src/unigram_model_trainer.h:88-104`

- **E-step (`RunEStep`)**: Computes expected token counts over the training corpus given current model parameters (`[src/unigram_model_trainer.h:88-94]`). It evaluates piece frequencies using lattice segmentation and sums expected counts, converting them into log probabilities via `ToLogProb` (`[src/unigram_model_trainer.cc:62-73]`).
- **M-step (`RunMStep`)**: Updates piece probabilities based on expected counts using digamma functions implemented in `Digamma` (`[src/unigram_model_trainer.cc:50-60]`) (`[src/unigram_model_trainer.h:97-99]`).

Sources: `src/unigram_model_trainer.cc:50-73`, `src/unigram_model_trainer.h:88-99`

---

## 3. Discrete and Sparse Pruning

To reach the target vocabulary size (`vocab_size`), the trainer systematically prunes low-utility or redundant pieces after each EM iteration using either discrete shrinking or continuous L1 relaxation.

- **Heuristic Pruning (`PruneSentencePieces`)**: Removes a fixed percentage of pieces that contribute least to the overall model likelihood (`[src/unigram_model_trainer.h:103-104]`).
- **Unreachable Pruning (`PruneUnreachableSentencePieces`)**: Eliminates pieces whose Viterbi score is lower than their alternative segmentations, identifying shadowed tokens whose removal does not alter corpus tokenization (`[src/unigram_model_trainer.h:107-109]`). This is tested in `UnigramTrainerTest.PruneUnreachableSentencePiecesTest` (`[src/unigram_model_trainer_test.cc:45-70]`).
- **Training Loops (`TrainDiscretePruning` / `TrainSparsePruning`)**:
  - **Discrete Pruning (`TrainDiscretePruning`)**: Iteratively estimates counts, ranks subwords by a heuristic removal cost (based on 1-best frequencies and 2-best alternatives), and prunes a fixed fraction (`--shrinking_factor`) of the vocabulary per epoch (`[src/unigram_model_trainer.h:112]`).
  - **Sparse Pruning (`TrainSparsePruning`)**: Utilizes an L1-regularized continuous formulation where unnormalized expected frequencies $w_i \ge 0$ are optimized under an L1 penalty $\lambda$. The proximal operator (soft-thresholding) updates weights as $w_i^{(t+1)} = \max(0, \mathbb{E}[c_i] - \lambda)$, where $\lambda$ is dynamically adjusted to meet the target vocabulary size $K$, followed optionally by a debiasing refit step (`[src/unigram_model_trainer.h:115]`).

Sources: `src/unigram_model_trainer.h:103-115`, `src/unigram_model_trainer_test.cc:45-70`

---

## 4. Finalization and Serialization

Upon reaching `desired_vocab_size_` (`[src/unigram_model_trainer.h:125]`), `FinalizeSentencePieces` (`[src/unigram_model_trainer.h:119-120]`) merges required characters, control symbols, and user-defined symbols into the final vocabulary, which is then compiled into a `ModelProto` structure. The `TrainerModel` class (`[src/unigram_model_trainer.h:36-60]`) holds the `SentencePieces` and `ModelProto` data.

Sources: `src/unigram_model_trainer.h:36-60`, `src/unigram_model_trainer.h:119-125`

---

