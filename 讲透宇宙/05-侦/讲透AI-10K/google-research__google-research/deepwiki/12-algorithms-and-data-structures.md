<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 12 Algorithms and Data Structures · fetched 2026-11-19 -->

# Algorithms and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jslm/README.md](jslm/README.md)
- [jslm/example.js](jslm/example.js)
- [jslm/histogram_language_model.js](jslm/histogram_language_model.js)
- [jslm/language_model_driver.js](jslm/language_model_driver.js)
- [jslm/polya_tree_language_model.js](jslm/polya_tree_language_model.js)
- [jslm/ppm_language_model.js](jslm/ppm_language_model.js)
- [jslm/vocabulary.js](jslm/vocabulary.js)
- [sketching/BUILD.bazel](sketching/BUILD.bazel)
- [sketching/WORKSPACE](sketching/WORKSPACE)
- [sketching/benchmark_utils.cc](sketching/benchmark_utils.cc)
- [sketching/benchmark_utils.h](sketching/benchmark_utils.h)
- [sketching/countmin.cc](sketching/countmin.cc)
- [sketching/countmin.h](sketching/countmin.h)
- [sketching/countmin_test.cc](sketching/countmin_test.cc)
- [sketching/frequent.cc](sketching/frequent.cc)
- [sketching/frequent.h](sketching/frequent.h)
- [sketching/frequent_benchmark.cc](sketching/frequent_benchmark.cc)
- [sketching/frequent_test.cc](sketching/frequent_test.cc)
- [sketching/lossy_count.cc](sketching/lossy_count.cc)
- [sketching/lossy_count.h](sketching/lossy_count.h)
- [sketching/lossy_weight.cc](sketching/lossy_weight.cc)
- [sketching/lossy_weight.h](sketching/lossy_weight.h)
- [sketching/lossy_weight_test.cc](sketching/lossy_weight_test.cc)
- [sketching/run_sketches.cc](sketching/run_sketches.cc)
- [sketching/utils.cc](sketching/utils.cc)
- [sketching/utils.h](sketching/utils.h)
- [soft_sort/layers.py](soft_sort/layers.py)
- [soft_sort/layers_test.py](soft_sort/layers_test.py)
- [soft_sort/losses.py](soft_sort/losses.py)
- [soft_sort/losses_test.py](soft_sort/losses_test.py)
- [soft_sort/metrics.py](soft_sort/metrics.py)
- [soft_sort/metrics_test.py](soft_sort/metrics_test.py)
- [soft_sort/ops.py](soft_sort/ops.py)
- [soft_sort/ops_test.py](soft_sort/ops_test.py)
- [soft_sort/sinkhorn.py](soft_sort/sinkhorn.py)
- [soft_sort/sinkhorn_test.py](soft_sort/sinkhorn_test.py)
- [soft_sort/soft_quantilizer.py](soft_sort/soft_quantilizer.py)
- [soft_sort/squash.py](soft_sort/squash.py)
- [soft_sort/squash_test.py](soft_sort/squash_test.py)

</details>



This section provides an overview of research and implementations related to fundamental algorithms and data structures within the `google-research` repository. The codebase covers three primary domains: efficient streaming algorithms for large-scale data, differentiable approximations of sorting and ranking for machine learning, and lightweight language models implemented in JavaScript for on-device applications.

## 12.1. Streaming Algorithms and Sketching

The sketching library provides C++ implementations of various streaming algorithms designed to estimate frequencies and identify "heavy hitters" in data streams where memory is constrained. These algorithms use "sketches"—compact data structures that summarize the stream with theoretical error bounds.

### Key Components and Sketch Types
The library is built around a base `Sketch` interface [sketching/sketch.h]() and includes several specialized implementations:

| Algorithm | Class Name | Description |
| :--- | :--- | :--- |
| **Count-Min Sketch** | `CountMin` | Uses multiple hash functions to estimate item frequencies [sketching/countmin.cc:44-51](). |
| **Conservative Update** | `CountMinCU` | An optimization of Count-Min that only updates the minimum counters, reducing overestimation [sketching/countmin.cc:111-125](). |
| **Hierarchical CM** | `CountMinHierarchical` | A multi-level sketch structure for finding heavy hitters over large ranges [sketching/countmin.cc:174-204](). |
| **Frequent Items** | `Frequent` | Implements the Misra-Gries algorithm to find items exceeding a frequency threshold [sketching/frequent.h](). |
| **Lossy Counting** | `LossyCount` | A window-based approach for approximate frequency counting [sketching/lossy_count.h](). |
| **Lossy Weight** | `LossyWeight` | Combines a window of exact counters with a `CountMinCU` fallback for discarded items [sketching/lossy_weight.cc:24-27](). |

### System Architecture: Streaming & Sketching
The following diagram illustrates how the sketching utilities interact with data streams to produce frequency estimates and heavy hitter lists.

**Diagram: Sketching Library Flow**
```mermaid
graph TD
    subgraph "Stream Processing"
        Stream["CreateStream (utils.h)"] --> |"IntFloatPair"| Add["Sketch::Add(item, delta)"]
    end

    subgraph "Sketch Implementations"
        Add --> CM["CountMin (countmin.cc)"]
        Add --> CMCU["CountMinCU (countmin.cc)"]
        Add --> LW["LossyWeight (lossy_weight.cc)"]
        
        CM -.-> |"Min over Hashes"| Est["Estimate(item)"]
        CMCU -.-> |"Update Min Only"| Est
        LW -.-> |"Exact + CM Fallback"| Est
    end

    subgraph "Output Space"
        Est --> HH["HeavyHitters(threshold)"]
        HH --> Filter["FilterOutAboveThreshold (utils.h)"]
    end

    style CM stroke-dasharray: 5 5
    style CMCU stroke-dasharray: 5 5
```
**Sources:** [sketching/sketch.h](), [sketching/countmin.cc:60-74](), [sketching/lossy_weight.cc:59-65](), [sketching/utils.h:57-61]()

For details, see [Streaming Algorithms and Sketching](#12.1).

---

## 12.2. Differentiable Sorting and Ranking

The `soft_sort` library provides differentiable alternatives to non-differentiable operations like `tf.sort` and `tf.argsort`. By using optimal transport and Sinkhorn iterations, these operators allow gradients to flow through sorting and ranking logic in neural networks.

### Core Operators
*   **`softsort`**: A differentiable alternative to sorting that returns sorted values [soft_sort/ops.py:80-100]().
*   **`softranks`**: Returns soft ranks (real numbers) that quantify the relative standing of entries [soft_sort/ops.py:123-149]().
*   **`softquantiles`**: Computes quantiles via optimal transport by transporting input values onto weighted target buckets [soft_sort/ops.py:152-183]().

### Mathematical Foundation
The library relies on the `SoftQuantilizer` [soft_sort/soft_quantilizer.py:38](), which solves an optimal transport problem between the input `x` and a target sorted vector `y` using `sinkhorn_iterations` [soft_sort/sinkhorn.py:81-91]().

**Diagram: Differentiable Sorting Pipeline**
```mermaid
graph LR
    subgraph "Input Processing"
        X["Input Tensor x"] --> Prep["preprocess (ops.py)"]
    end

    subgraph "Optimal Transport Engine"
        Prep --> SQ["SoftQuantilizer (soft_quantilizer.py)"]
        SQ --> Sink["sinkhorn_iterations (sinkhorn.py)"]
        Sink --> Trans["Transport Matrix P"]
    end

    subgraph "Differentiable Outputs"
        Trans --> SS["softsort (P^T * x)"]
        Trans --> SR["softranks (P * cumsum(weights))"]
    end

    Prep -.-> |"Axis/Shape Info"| Post["postprocess (ops.py)"]
    SS --> Post
    SR --> Post
```
**Sources:** [soft_sort/ops.py:108-119](), [soft_sort/soft_quantilizer.py:115-127](), [soft_sort/sinkhorn.py:123-150]()

For details, see [Differentiable Sorting and Ranking](#12.2).

---

## 12.3. JavaScript Language Models (JSLM)

The JSLM directory contains adaptive language models implemented in JavaScript. These models are designed to be memory-efficient and fast enough to train on-the-fly within a web browser or on-device environment.

### Available Models
*   **Prediction by Partial Matching (PPM)**: A character-level language model using a suffix trie (implemented via `Node` objects) to store context and counts [jslm/ppm_language_model.js:168-185](). It uses Kneser-Ney-like smoothing [jslm/ppm_language_model.js:50-56]().
*   **Pólya Tree (PT)**: A context-less predictive distribution based on balanced binary search trees [jslm/README.md:35-37]().
*   **Histogram Language Model**: A simple context-less character model based on frequency counts [jslm/histogram_language_model.js]().

### Technical Implementation
The PPM model represents the state of the art for this library, using a "vine" or "suffix link" structure (`backoff_`) to efficiently navigate shorter contexts when a full match is not found in the trie [jslm/ppm_language_model.js:81-91]().

**Table: JSLM Component Roles**
| File | Role |
| :--- | :--- |
| `vocabulary.js` | Manages the mapping between characters and integer symbols [jslm/ppm_language_model.js:47](). |
| `ppm_language_model.js` | Implements the `PPMLanguageModel` class and its underlying `Node` trie structure [jslm/ppm_language_model.js:75-168](). |
| `language_model_driver.js` | Test utility for running models over training/test text files via Node.js [jslm/README.md:60-64](). |

For details, see [JavaScript Language Models (JSLM)](#12.3).

---

