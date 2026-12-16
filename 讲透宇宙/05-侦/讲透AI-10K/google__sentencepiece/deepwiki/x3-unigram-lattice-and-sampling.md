<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · extra page Unigram Lattice and Sampling · fetched 2026-11-19 -->

# Unigel Lattice and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/unigram_model.cc](src/unigram_model.cc)
- [src/unigram_model.h](src/unigram_model.h)
- [src/unigram_model_test.cc](src/unigram_model_test.cc)

</details>



## Purpose and Scope
This page details the implementation of the Unigram language model tokenization backend in SentencePiece, focusing on the search lattice structure (`sentencepiece::unigram::Lattice`), Viterbi decoding, N-best A* search, stochastic Gumbel sampling, and the memory-optimized streaming encoder (`EncodeOptimized`).

---

## 1. Lattice Structure and Memory Management
The search space for tokenizing a sentence under the Unigram model is represented as a Directed Acyclic Graph (DAG) called a lattice. The `Lattice` class manages nodes representing potential sub-word pieces aligned to Unicode positions within the sentence.

### `Lattice` and `Lattice::Node` Definitions
Each node in the lattice corresponds to a candidate sentence piece spanning a specific range of Unicode characters. The `Lattice::Node` struct maintains backtracking links and scoring accumulators used during Viterbi decoding and forward-backward algorithms.

```cpp
struct Node {
  absl::string_view piece;  // Sentence piece representation.
  uint32_t pos;             // Unicode position in the sentence.
  uint32_t length;          // Unicode length, not UTF-8 byte length.
  uint32_t node_id;         // Unique id in the current lattice.
  int id;                   // Vocabulary id (-1 for UNK)
  float score;              // Log probability of this sentencepiece.
  float backtrace_score;    // Backtrace info used in Viterbi.
  Node* prev;               // Best previous node on Viterbi path.
};
```

Sources: `[src/unigram_model.h:39-48]()`

### High-Performance Allocation via `FreeList`
Because sentence parsing generates numerous temporary nodes, SentencePiece avoids standard heap allocations per node by utilizing a specialized block allocator (`model::FreeList<T>`). `FreeList` pre-allocates contiguous chunks of memory, resetting offsets instead of freeing individual allocations during `Lattice::Clear()`.

Sources: `[src/freelist.h:28-85]()`, `[src/unigram_model.h:120-120]()`

### Lattice Initialization and Node Insertion
When a sentence is loaded into the lattice via `Lattice::SetSentence()`, the input string is tokenized into UTF-8 multi-byte character boundaries, and special Beginning-Of-Sentence (`BOS`) and End-Of-Sentence (`EOS`) nodes are created using `Lattice::NewNode()`. Nodes can be manually inserted using `Lattice::Insert()`.

```cpp
void Lattice::SetSentence(absl::string_view sentence);
Lattice::Node* Lattice::Insert(int pos, int length);
```

Sources: `[src/unigram_model.cc:131-183]()`

### Diagram: Lattice Data Structure & Memory Mapping
Title: "Lattice Data Structure Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["InputSentence"]
    end

    subgraph "Code Entity Space"
      B["sentencepiece::unigram::Lattice"] --> C["model::FreeList<Lattice::Node> node_allocator_"]
      C --> D["Lattice::bos_node"]
      C --> E["Lattice::eos_node"]
      C --> F["Lattice::begin_nodes"]
      C --> G["Lattice::end_nodes"]
    end

    A --> B
```
Sources: `[src/unigram_model.h:33-121]`, `[src/freelist.h:28-85]()`

---

## 2. Viterbi Decoding and Scoring
Once all valid vocabulary pieces matching substrings of the sentence are inserted into the lattice, Viterbi decoding computes the single highest-scoring segmentation path.

### The Viterbi Algorithm Implementation
The `Lattice::Viterbi()` method iterates sequentially through Unicode positions from `0` to the length of the sentence. For each right-node starting at position `pos`, it evaluates all left-nodes ending at `pos`, accumulating `backtrace_score + rnode->score`.

```cpp
Lattice::LatticePathWithScore Lattice::Viterbi() {
  const size_t len = size();
  for (size_t pos = 0; pos <= len; ++pos) {
    for (Node* rnode : begin_nodes_[pos]) {
      rnode->prev = nullptr;
      float best_score = 0.0;
      Node* best_node = nullptr;
      for (Node* lnode : end_nodes_[pos]) {
        const float score = lnode->backtrace_score + rnode->score;
        if (best_node == nullptr || score > best_score) {
          best_node = lnode;
          best_score = score;
        }
      }
      // ...
    }
  }
  // Backtrace and return results ...
}
```

Sources: `[src/unigram_model.cc:185-217]()`

### Scoring Logic & User-Defined Symbols
Log probabilities serve as base scores (`Node::score`). For user-defined symbols, SentencePiece applies a length-based preference (Maximal Matching) using a segmentation penalty formula implemented in `GetUserDefinedScore()`:

```cpp
inline float GetUserDefinedScore(int length) { return 0.1 * (length - 1); }
```

Sources: `[src/unigram_model.cc:67-77]`, `[src/unigram_model.cc:195-195]()`

---

## 3. Forward-Backward Algorithms and Gumbel Sampling
Beyond deterministic Viterbi decoding, SentencePiece supports stochastic segmentation via unigram lattice sampling using Gumbel noise.

### Forward and Backward Algorithms
The forward and backward passes compute marginal path probabilities across the lattice, scaled by a temperature smoothing parameter `theta`:

```cpp
std::vector<float> Lattice::ForwardAlgorithm(float theta) const;
std::vector<float> Lattice::BackwardAlgorithm(float theta) const;
```

Sources: `[src/unigram_model.h:89-93]()`

### Stochastic Gumbel Sampling
To sample segmentations reflecting the model's posterior probability distribution, random noise sampled from a standard Gumbel distribution via `Gumbel()` is added to node transition scores before path selection:

```cpp
inline float Gumbel() {
  const float kEpsilon = 1e-7;
  auto* mt = random::GetRandomGenerator();
  float noise =
      -std::log(-(std::log(absl::Uniform(*mt, kEpsilon, 1.0f - kEpsilon))));

  return noise;
}
```

Sources: `[src/unigram_model.cc:79-88]`, `[src/unigram_model.h:98-101]()`

---

## 4. The Optimized Streaming Encoder (`EncodeOptimized`)
For standard deterministic tokenization (`Model::Encode`), SentencePiece implements an optimized streaming path that bypasses full `Lattice` object creation and heap allocations.

### Key Optimizations in `EncodeOptimized`
1. **Direct UTF-8 Parsing:** Operates directly on byte sequences without instantiating explicit multi-byte index vectors.
2. **Path Memorization:** Memoizes the best-scoring path state locally at each character offset.
3. **Reduced Struct Footprint:** Uses a lightweight internal state structure with fewer fields than `Lattice::Node`.
4. **Zero Lattice Overhead:** Omits calls to `Lattice::SetSentence()`, `PopulateNodes()`, and `Lattice::Viterbi()`.

```cpp
EncodeResult Model::EncodeOptimized(absl::string_view normalized) const;
```

Sources: `[src/unigram_model.h:157-168]()`

### Diagram: Tokenization Execution Path Mapping
Title: "Tokenization Execution Path"
```mermaid
graph TD
    subgraph "Natural Language Space"
      IN["NormalizedTextInput"]
    end

    subgraph "Code Entity Space"
      IN --> M["ModelInterface::Encode"]
      M --> UNIGRAM["sentencepiece::unigram::Model::Encode"]
      
      UNIGRAM --> OPT{"IsStandardEncode"}
      OPT -- Yes --> EO["Model::EncodeOptimized"]
      OPT -- No --> LAT["Lattice::SetSentence"]
      
      LAT --> POP["Model::PopulateNodes"]
      POP --> VIT["Lattice::Viterbi"]
      
      EO --> RES["EncodeResult"]
      VIT --> RES
    end
```
Sources: `[src/unigram_model.h:129-137]`, `[src/unigram_model.h:145-168]()`

---

## Summary of Core Unigram Classes and Functions

| Component | Symbol / Class | File Location | Role |
| :--- | :--- | :--- | :--- |
| **Search Space** | `sentencepiece::unigram::Lattice` | `[src/unigram_model.h:34-121]()` | DAG container for segmentation candidates. |
| **Node Element** | `sentencepiece::unigram::Lattice::Node` | `[src/unigram_model.h:39-48]()` | Represents a candidate piece with position and score. |
| **Block Allocator**| `sentencepiece::model::FreeList<T>` | `[src/freelist.h:28-85]()` | High-efficiency chunk allocator for lattice nodes. |
| **Decoding** | `Lattice::Viterbi()` | `[src/unigram_model.cc:185-217]()` | Computes the optimal single path via dynamic programming. |
| **Stochasticity**| `unigram::Gumbel()` | `[src/unigram_model.cc:79-88]()` | Generates Gumbel noise for randomized sampling. |
| **Fast Path** | `Model::EncodeOptimized()` | `[src/unigram_model.h:166-166]()` | Zero-allocation streaming Viterbi encoder. |

Sources: `[src/unigram_model.h:33-174]`, `[src/unigram_model.cc:79-217]`, `[src/freelist.h:28-85]()`

---

