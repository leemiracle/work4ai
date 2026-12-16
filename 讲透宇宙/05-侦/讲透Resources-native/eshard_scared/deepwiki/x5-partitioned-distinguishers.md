<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · extra page Partitioned Distinguishers · fetched 2026-11-16 -->

# Partitioned Distinguishers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/distinguishers/base.py](scared/distinguishers/base.py)
- [scared/distinguishers/partitioned.py](scared/distinguishers/partitioned.py)
- [tests/distinguishers/test_distinguishers.py](tests/distinguishers/test_distinguishers.py)
- [tests/distinguishers/test_partitioned_distinguishers.py](tests/distinguishers/test_partitioned_distinguishers.py)

</details>



## Overview

This document covers the partitioned distinguisher system within the scared framework, which provides statistical methods for analyzing power traces based on dividing data into partitions. Partitioned distinguishers are particularly useful for leakage assessment and can help identify points of interest in side-channel traces.

For information about correlation-based distinguishers like CPA and DPA, see [CPA and DPA Distinguishers](#4.2.1).

Sources: [scared/distinguishers/partitioned.py:64-170]()

## Architecture

Partitioned distinguishers extend the base distinguisher framework with functionality specifically designed for partition-based statistical analysis. They share a common approach of categorizing traces according to intermediate data values, accumulating statistics for each partition, and then computing distinguisher-specific metrics from these accumulated statistics.

```mermaid
classDiagram
    class "DistinguisherMixin" {
        <<abstract>>
        +update(traces, data)
        +compute()
        #_initialize(traces, data)
        #_update(traces, data)
        #_compute()
    }
    
    class "_PartitionnedDistinguisherBaseMixin" {
        #_memory_usage_coefficient(trace_size)
        #_initialize(traces, data)
        #_update(traces, data)
    }
    
    class "PartitionedDistinguisherMixin" {
        +sum
        +sum_square
        +counters
        #_initialize_accumulators()
        #_accumulate(traces, data)
        #_compute()
    }
    
    class "ANOVADistinguisherMixin" {
        #_compute_metric()
    }
    
    class "NICVDistinguisherMixin" {
        #_compute_metric()
    }
    
    class "SNRDistinguisherMixin" {
        #_compute_metric()
    }
    
    class "PartitionedDistinguisherBase" {
        -partitions
        -precision
    }
    
    class "ANOVADistinguisher" {
    }
    
    class "NICVDistinguisher" {
    }
    
    class "SNRDistinguisher" {
    }

    "DistinguisherMixin" <|-- "_PartitionnedDistinguisherBaseMixin"
    "_PartitionnedDistinguisherBaseMixin" <|-- "PartitionedDistinguisherMixin"
    "PartitionedDistinguisherMixin" <|-- "ANOVADistinguisherMixin"
    "PartitionedDistinguisherMixin" <|-- "NICVDistinguisherMixin"
    "PartitionedDistinguisherMixin" <|-- "SNRDistinguisherMixin"
    
    "PartitionedDistinguisherBase" --|> "ANOVADistinguisher"
    "ANOVADistinguisherMixin" --|> "ANOVADistinguisher"
    
    "PartitionedDistinguisherBase" --|> "NICVDistinguisher"
    "NICVDistinguisherMixin" --|> "NICVDistinguisher"
    
    "PartitionedDistinguisherBase" --|> "SNRDistinguisher"
    "SNRDistinguisherMixin" --|> "SNRDistinguisher"
```

Sources: [scared/distinguishers/base.py:13-128](), [scared/distinguishers/partitioned.py:10-170]()

## Core Functionality

The partitioned distinguisher system works by:

1. **Partitioning data**: Categorizing intermediate values into partitions
2. **Accumulating statistics**: Gathering sum, sum of squares, and counters for each partition
3. **Computing metrics**: Applying statistical tests based on the accumulated data

### Partitioning Process

```mermaid
flowchart TD
    A["Traces & Intermediate Values"] --> B["Initialize Partitions"]
    B --> C["Transform Data to Partition Indices"]
    C --> D["Accumulate Statistics"]
    D --> E["Compute Distinguisher-Specific Metric"]
    E --> F["Analysis Results"]

    subgraph "Accumulation"
        D1["Method 1 (for >9 partitions)"] 
        D2["Method 2 (for ≤9 partitions)"]
        D --> D1
        D --> D2
    end
```

Sources: [scared/distinguishers/partitioned.py:32-42](), [scared/distinguishers/partitioned.py:84-126]()

### Key Components

The `PartitionedDistinguisherMixin` class manages three main accumulators:

1. **sum**: Sum of traces for each partition (shape: trace_size × data_words × partitions)
2. **sum_square**: Sum of squared traces for each partition (same shape as sum)
3. **counters**: Number of traces accumulated per data word and partition (shape: data_words × partitions)

These accumulators store the statistics needed to compute various metrics based on the distribution of trace values across different partitions.

Sources: [scared/distinguishers/partitioned.py:64-82]()

## Partitioning Process

When a partitioned distinguisher is initialized, it must define the partitions that will be used to categorize intermediate values. This can be done:

1. **Explicitly**: By providing a partitions array at initialization
2. **Automatically**: If no partitions are provided, they are derived from the data range

The partitioning process uses a lookup table to efficiently map data values to partition indices:

```mermaid
flowchart LR
    A["Data Values"] --> B["Lookup Table (LUT)"]
    B --> C["Partition Indices"]
    C --> D["Accumulate by Partition"]
```

Sources: [scared/distinguishers/partitioned.py:16-31](), [scared/distinguishers/partitioned.py:45-61]()

## Available Distinguishers

The scared framework provides three concrete implementations of partitioned distinguishers, each using a different statistical metric:

| Distinguisher | Metric | Description | Use Case |
|---------------|--------|-------------|----------|
| `ANOVADistinguisher` | ANOVA F-test | Measures the ratio of between-group variance to within-group variance | General leakage assessment |
| `NICVDistinguisher` | Normalized Inter-Class Variance | Measures how well intermediate values explain trace variance | Identifying points of interest |
| `SNRDistinguisher` | Signal to Noise Ratio | Measures the ratio of signal variance to noise variance | Assessing signal quality |

Sources: [scared/distinguishers/partitioned.py:173-245]()

### ANOVA Distinguisher

The ANOVA (Analysis of Variance) distinguisher uses the F-test metric to identify where in the trace the intermediate values have a significant effect on the observed measurements.

**Metric calculation**:
```
numerator = sum(counts * (partition_means - global_mean)²) / (partitions - 1)
denominator = sum(sum_squared - sum² / counts) / (total_traces - partitions)
result = numerator / denominator
```

Sources: [scared/distinguishers/partitioned.py:173-200]()

### NICV Distinguisher

The NICV (Normalized Inter-Class Variance) distinguisher quantifies the amount of variance in the traces that can be explained by the intermediate values.

**Metric calculation**:
```
numerator = sum(counts * (partition_means - global_mean)² / total_traces)
denominator = (sum(sum_squared) / total_traces) - global_mean²
result = numerator / denominator
```

Sources: [scared/distinguishers/partitioned.py:203-223]()

### SNR Distinguisher

The SNR (Signal to Noise Ratio) distinguisher measures the ratio between the variance of the signal (explained by the intermediate values) and the noise (unexplained variance).

**Metric calculation**:
```
numerator = sum((partition_means - global_mean)²) / partitions
denominator = sum((sum_squared / counts) - partition_means²) / partitions
result = numerator / denominator
```

Sources: [scared/distinguishers/partitioned.py:226-245]()

## Usage Example

Here's how to use a partitioned distinguisher in practice:

1. Create a distinguisher instance, optionally specifying partitions:
   ```python
   # Automatically determine partitions based on data
   distinguisher = scared.ANOVADistinguisher()
   
   # Explicitly define partitions
   distinguisher = scared.SNRDistinguisher(partitions=range(256))
   ```

2. Update with traces and intermediate values:
   ```python
   # Update with a batch of traces and data
   distinguisher.update(traces=traces_batch, data=intermediate_values)
   
   # Can be called multiple times with different batches
   distinguisher.update(traces=another_batch, data=another_data)
   ```

3. Compute the results:
   ```python
   results = distinguisher.compute()
   ```

Sources: [tests/distinguishers/test_partitioned_distinguishers.py:200-241]()

## Performance Optimizations

The partitioned distinguisher system includes two different methods for accumulating statistics:

1. **Method 1**: Works for any number of partitions, using a nested loop approach
2. **Method 2**: Optimized for ≤9 partitions, using vectorized operations

The framework automatically selects the best method based on empirical testing and the number of partitions.

```mermaid
flowchart TD
    A["_accumulate()"] --> B{"Number of partitions > 9?"}
    B -->|Yes| C["Use Method 1"]
    B -->|No| D["Benchmark both methods\non first call"]
    D --> E["Use faster method\nfor subsequent calls"]
```

Sources: [scared/distinguishers/partitioned.py:84-126]()

## Memory Management

Partitioned distinguishers can consume significant memory, especially with large trace sizes or many partitions. The implementation includes memory usage estimation to prevent out-of-memory errors:

```python
memory_usage_coefficient = 3 * len(partitions) * trace_size
```

This coefficient is used to estimate the amount of memory needed for accumulators and raise an error if it exceeds 90% of available system memory.

Sources: [scared/distinguishers/partitioned.py:12-13](), [scared/distinguishers/base.py:81-95]()

---

