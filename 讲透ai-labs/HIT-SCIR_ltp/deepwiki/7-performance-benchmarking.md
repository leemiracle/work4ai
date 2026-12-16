<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/ltp · page 7 Performance Benchmarking · fetched 2026-11-19 -->

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [python/extension/README.md](python/extension/README.md)
- [python/extension/examples/benchmark.py](python/extension/examples/benchmark.py)
- [python/extension/examples/benchmark2.py](python/extension/examples/benchmark2.py)
- [rust/ltp/README.md](rust/ltp/README.md)

</details>



## Purpose and Scope

This document provides comprehensive information about performance benchmarking in the Language Technology Platform (LTP). It covers benchmark methodologies, test environments, and performance comparisons between LTP implementations and other Chinese NLP tools. The focus is on both speed and accuracy metrics for individual tasks and pipeline workflows.

This page specifically addresses performance aspects. For information about the overall system architecture, see [System Architecture](#2).

## Benchmarking Environment

All benchmarks presented in this document were conducted under the following hardware and software conditions:

- **Hardware**: MacBook Pro (16-inch, 2019)
- **Processor**: 2.6 GHz six-core Intel Core i7
- **Memory**: 16 GB 2667 MHz DDR4
- **Software**: Python 3.10

All speed tests were performed on a standardized dataset of 33.85 MB containing 305,041 lines of text.

Sources: [rust/ltp/README.md:69-76](), [python/extension/README.md:45-52]()

## Benchmark Methodology

```mermaid
flowchart TD
    subgraph "Benchmarking Process"
        A["Data Preparation"]
        B["Model Loading"]
        C["Task Execution"]
        D["Performance Measurement"]
        E["Results Comparison"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Metrics Collected"
        M1["Speed (KB/s)"]
        M2["Accuracy (F1 Score)"]
        M3["Thread Scaling"]
    end
    
    D --> M1
    D --> M2
    D --> M3
```

LTP benchmarks utilize the following methodology:

1. **Test Datasets**: 
   - Standard datasets from the Second International Chinese Word Segmentation Bakeoff
   - Includes datasets from PKU (Peking University) and MSR (Microsoft Research)

2. **Metrics**:
   - **Speed**: Measured in KB/s of processed text
   - **Accuracy**: Measured using F1 scores on standard evaluation datasets
   - **Scalability**: Performance across different thread counts (1, 2, 4, 8, 16)

3. **Comparison Systems**:
   - Previous LTP version (LTP 3/pyltp)
   - Popular Chinese NLP tools (Jieba, Pkuseg, Thulac)

Sources: [python/extension/examples/benchmark.py:158-229](), [python/extension/examples/benchmark2.py:113-163]()

## Chinese Word Segmentation Benchmarks

Word segmentation is a fundamental task for Chinese NLP and represents a key performance indicator for the system.

### Speed and Accuracy Comparison

| Algorithm | Speed (KB/s) | PKU (F1) | MSR (F1) |
|-----------|--------------|----------|----------|
| Jieba | 982.49 | 81.8 | 81.3 |
| Pkuseg | 109.72 | 93.4 | 87.3 |
| Thulac | 48.13 | 94.0 | 87.9 |
| Thulac[Fast] | 1133.21 | *same as above* | *same as above* |
| LTP 3 (pyltp) | 451.20 | **95.3** | **88.3** |
| LTP legacy (1) | 1603.63 | 95.2 | 87.7 |
| LTP legacy (2) | 2869.42 | *same as above* | *same as above* |
| LTP legacy (4) | 4949.38 | *same as above* | *same as above* |
| LTP legacy (8) | 6803.88 | *same as above* | *same as above* |
| LTP legacy (16) | **7745.16** | *same as above* | *same as above* |

*Note: Numbers in parentheses represent thread count*

Key observations:
- LTP legacy implementation with 16 threads achieves the highest processing speed (7745.16 KB/s)
- LTP 3 maintains the highest accuracy scores on standard datasets
- The legacy implementation maintains comparable accuracy while significantly improving speed

Sources: [rust/ltp/README.md:80-101](), [python/extension/README.md:54-76]()

### Multi-threading Scaling for Word Segmentation

```mermaid
graph LR
    subgraph "CWS Performance Scaling by Thread Count"
        direction TB
        T1["1 Thread\n1603.63 KB/s"]
        T2["2 Threads\n2869.42 KB/s"]
        T4["4 Threads\n4949.38 KB/s"]
        T8["8 Threads\n6803.88 KB/s"]
        T16["16 Threads\n7745.16 KB/s"]
    end
    
    T1 --> T2 --> T4 --> T8 --> T16
```

The benchmark data demonstrates near-linear scaling up to 8 threads, with diminishing returns when using 16 threads. This indicates efficient thread utilization in the Rust implementation of CWS.

Sources: [python/extension/examples/benchmark.py:187-198]()

## Pipeline Performance Benchmarks

The pipeline benchmarks measure the combined performance of sequentially executing multiple NLP tasks (CWS → POS → NER).

### Pipeline Speed Comparison

| Algorithm | Speed (KB/s) |
|-----------|--------------|
| LTP 3 (pyltp) | 153.10 |
| LTP legacy (1) | 508.74 |
| LTP legacy (2) | 899.25 |
| LTP legacy (4) | 1598.03 |
| LTP legacy (8) | 2267.48 |
| LTP legacy (16) | 2452.34 |

*Note: Numbers in parentheses represent thread count*

Key observations:
- The LTP legacy implementation is significantly faster than LTP 3 even with a single thread
- The multi-threaded implementation shows strong scaling up to 8 threads
- Beyond 8 threads, performance gains become marginal, suggesting potential I/O or memory bandwidth limitations

Sources: [rust/ltp/README.md:108-118](), [python/extension/README.md:82-93]()

### Pipeline Architecture and Data Flow

```mermaid
flowchart LR
    subgraph "LTP Pipeline Flow"
        direction LR
        Input["Chinese Text Input"] --> CWS["Chinese Word\nSegmentation"]
        CWS --> POS["Part-of-Speech\nTagging"]
        POS --> NER["Named Entity\nRecognition"]
    end
    
    subgraph "Implementation"
        direction TB
        RustImpl["Rust Implementation\n(ltp_extension::perceptron)"]
        PyImpl["Python Implementation\n(pyltp)"]
    end
    
    RustImpl -.-> CWS & POS & NER
    PyImpl -.-> CWS & POS & NER
```

The pipeline benchmark process executes three tasks sequentially:
1. Chinese Word Segmentation (CWS) breaks the input text into words
2. Part-of-Speech Tagging (POS) assigns grammatical categories to each word
3. Named Entity Recognition (NER) identifies and classifies named entities

Each task depends on the output of the previous task, making efficient pipeline execution critical for overall performance.

Sources: [python/extension/examples/benchmark.py:149-155](), [python/extension/examples/benchmark.py:110-116]()

## Algorithm-Specific Performance

LTP implements several variations of machine learning algorithms with different performance characteristics:

| Method | LTP 3.0 (C++) | AP (1) | AP (8) | PA | PA-I (0.5) | PA-II (0.5) |
|--------|---------------|--------|--------|----|-----------:|-------------|
| CWS    | 97.83         | **97.93** | 97.67  | 97.90 | 97.90 | 97.93 |
| POS    | 98.35         | **98.41** | 98.30  | 98.39 | 98.39 | 98.38 |
| NER    | 94.17         | **94.28** | 93.42  | 94.02 | 94.06 | 93.95 |

*Note: AP = Average Perceptron, PA = Passive-Aggressive Learning*

Key findings:
- The single-threaded Average Perceptron (AP) algorithm achieves the highest accuracy
- Multi-threaded AP (8 threads) shows a small accuracy degradation, possibly due to random access patterns
- Passive-Aggressive variants offer comparable accuracy to AP with different convergence properties

Sources: [rust/ltp/README.md:14-18](), [python/extension/README.md:10-14]()

## Implementation-Specific Benchmarks

```mermaid
flowchart TD
    subgraph "Rust Implementation"
        direction TB
        RustCore["ltp Crate\n(Core Algorithms)"]
        RustCFFI["ltp-cffi Crate\n(C FFI Layer)"]
    end
    
    subgraph "Python Implementation"
        direction TB
        LTPExt["ltp_extension\n(Python Bindings)"]
        Perceptron["perceptron Module\n(Model Classes)"]
    end
    
    RustCore --> RustCFFI
    RustCFFI --> LTPExt
    LTPExt --> Perceptron
    
    subgraph "Model Classes"
        direction TB
        CWSModel["CWSModel"]
        POSModel["POSModel"]
        NERModel["NERModel"]
    end
    
    Perceptron --> CWSModel & POSModel & NERModel
```

### Rust Implementation

The Rust implementation provides several key performance advantages:

1. **Efficient Memory Management**: No garbage collection pauses
2. **Multi-threading Support**: Uses Rayon for parallel processing
3. **Vectorization**: Takes advantage of SIMD instructions where available
4. **Optimized Algorithms**: Specialized implementation of perceptron algorithms

The Rust code is exposed to Python through the `ltp_extension` package, which provides the performance benefits of native code with the convenience of Python interfaces.

Sources: [rust/ltp/README.md:20-46](), [python/extension/README.md:16-41]()

### Python API Performance

The Python API accesses the high-performance Rust implementation through the `ltp_extension.perceptron` module, which contains the following model classes:

- `CWSModel`: Chinese Word Segmentation model
- `POSModel`: Part-of-Speech Tagging model
- `NERModel`: Named Entity Recognition model

Each model provides a `batch_predict` method that supports multi-threaded processing through an optional `threads` parameter.

Sources: [python/extension/examples/benchmark.py:123-133](), [python/extension/examples/benchmark.py:136-146]()

## Running Your Own Benchmarks

LTP provides benchmarking scripts that you can use to evaluate performance in your specific environment:

1. **Word Segmentation Benchmarking**:
   The `benchmark.py` and `benchmark2.py` scripts in the `python/extension/examples` directory provide functions for benchmarking word segmentation performance.

2. **Pipeline Benchmarking**:
   The same scripts also provide functions for benchmarking the full NLP pipeline.

3. **Customizing Tests**:
   - You can modify the benchmark scripts to test different thread counts
   - You can use different input files for testing with your specific data
   - You can add new tools for comparison

Example usage:
```python
# Import benchmarking functions
from examples.benchmark import ltp_cws_load, ltp_cut

# Load the CWS model
model = ltp_cws_load("path/to/cws_model.bin")

# Test with your own sentences
sentences = ["你好，世界！", "语言技术平台是优秀的中文处理工具。"]
threads = 4  # Adjust thread count based on your CPU

# Run benchmark
results = ltp_cut(model, sentences, threads)
```

Sources: [python/extension/examples/benchmark.py:160-199](), [python/extension/examples/benchmark2.py:116-150]()

## Optimization Suggestions

Based on benchmark results, the following optimization strategies are recommended:

1. **Thread Count Optimization**:
   - For single-task processing (CWS only): Use thread count equal to available CPU cores
   - For pipeline processing: Use thread count equal to half of available cores to avoid resource contention

2. **Memory vs. Speed Tradeoffs**:
   - For maximum speed: Use the Rust implementation with multiple threads
   - For maximum accuracy: Use the single-threaded Average Perceptron (AP) implementation

3. **Model Selection**:
   - For balanced performance: The PA-II algorithm provides good accuracy with faster convergence
   - For highest accuracy: The single-threaded AP algorithm is recommended

4. **Build Optimization**:
   For maximum performance, compile with CPU-specific optimizations:
   ```bash
   maturin build --release -m python/extension/Cargo.toml --out dist --no-default-features --features="malloc" -- -C target-cpu=native
   ```

Sources: [python/extension/README.md:16-21](), [Cargo.toml:8-11]()

## Conclusion

The LTP benchmarks demonstrate significant performance improvements over previous versions and comparable tools, particularly through the Rust implementation and multi-threading capabilities. The legacy implementation achieves processing speeds of up to 7745.16 KB/s for word segmentation and 2452.34 KB/s for the full NLP pipeline while maintaining competitive accuracy.

These benchmarks provide a standardized way to evaluate and compare Chinese NLP tools and guide optimization strategies for different use cases. The trade-offs between speed and accuracy are clearly documented, allowing users to make informed decisions based on their specific requirements.