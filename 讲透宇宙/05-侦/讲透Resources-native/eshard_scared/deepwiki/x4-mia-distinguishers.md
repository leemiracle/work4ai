<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · extra page MIA Distinguishers · fetched 2026-11-16 -->

# MIA Distinguishers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/distinguishers/mia.py](scared/distinguishers/mia.py)

</details>



## Purpose and Scope

This document details the Mutual Information Analysis (MIA) distinguishers in the scared framework. MIA distinguishers use information theory principles to measure statistical dependencies between power traces and hypothetical intermediate values during cryptographic operations. For information about other distinguisher types, see [CPA and DPA Distinguishers](#4.2.1) or [Partitioned Distinguishers](#4.2.2).

## Overview

Mutual Information Analysis is a powerful side-channel attack technique that measures the amount of information shared between two random variables. In side-channel analysis, MIA quantifies the information shared between observed physical measurements (power traces) and hypothetical intermediate values for different key guesses.

Unlike correlation-based methods, MIA has minimal assumptions about the leakage model, making it robust against various implementations.

```mermaid
graph TB
    subgraph "MIA Distinguisher System"
        MIA["MIADistinguisher"]
        MIAMixin["MIADistinguisherMixin"]
        PartBase["PartitionedDistinguisherBase"]
        PartMixin["_PartitionnedDistinguisherBaseMixin"]
    end

    MIAMixin -->|"inherits"| PartMixin
    MIA -->|"inherits"| PartBase
    MIA -->|"inherits"| MIAMixin

    subgraph "Core Functionality"
        Binning["Histogram Binning"]
        PDF["PDF Calculation"]
        MI["Mutual Information Computation"]
    end

    MIA -->|"uses"| Binning
    MIA -->|"uses"| PDF
    MIA -->|"uses"| MI
```

Sources: [scared/distinguishers/mia.py:9-112]()

## Implementation Details

### Class Hierarchy

The MIA distinguisher is implemented through two main classes:

1. `MIADistinguisherMixin`: Provides the core mutual information computation logic
2. `MIADistinguisher`: Concrete class that combines the mixin with the partitioned distinguisher base

```mermaid
classDiagram
    class _PartitionnedDistinguisherBaseMixin {
        <<mixin>>
    }
    
    class PartitionedDistinguisherBase {
        <<base>>
    }
    
    class MIADistinguisherMixin {
        +_memory_usage_coefficient(trace_size)
        +bin_edges
        +_initialize_accumulators()
        +_accumulate(traces, data)
        +_compute()
    }
    
    class MIADistinguisher {
        +__init__(bins_number, bin_edges, partitions, precision)
    }
    
    _PartitionnedDistinguisherBaseMixin <|-- MIADistinguisherMixin
    PartitionedDistinguisherBase <|-- MIADistinguisher
    MIADistinguisherMixin <|-- MIADistinguisher
```

Sources: [scared/distinguishers/mia.py:9-115]()

### Key Components

The MIA distinguisher has several key components that define its behavior:

1. **Histogram Configuration**:
   - `bins_number`: Number of bins for discretizing trace values
   - `bin_edges`: Edges of histogram bins (must be uniformly spaced)

2. **Accumulators**:
   - 4D array with dimensions: (trace_length × bins_number × number_of_partitions × data_words)
   - Used to accumulate occurrence counts

3. **Computation Process**:
   - Accumulate traces into histograms based on partition values
   - Compute probability distributions
   - Calculate mutual information between distributions

Sources: [scared/distinguishers/mia.py:12-94]()

## Workflow and Algorithm

The MIA distinguisher follows a specific workflow for processing trace data and computing the mutual information metric:

```mermaid
flowchart TD
    A["Initialize Distinguisher
    (bins_number, bin_edges, partitions)"] --> B["Initialize Accumulators
    4D Array: (trace_length × bins_number × partitions × data_words)"]
    B --> C["Process Trace Batches"]
    C --> D["For each trace and sample:
    1. Determine bin index
    2. Increment counter in accumulator"]
    D --> E["Compute Mutual Information:
    1. Calculate PDFs
    2. Compute information gain
    3. Weight by partition probabilities"]
    E --> F["Return Distinguisher Scores"]
```

Sources: [scared/distinguishers/mia.py:46-94]()

### Accumulation Process

The core accumulation function utilizes Numba for performance optimization. For each trace sample:

1. Determine which bin the sample value falls into
2. Increment the corresponding counter in the accumulator array
3. Process all data indices for the current trace

The accumulation is paralelized across sample indices for efficiency.

Sources: [scared/distinguishers/mia.py:46-72]()

### Computation Process

The mutual information computation involves these steps:

1. Calculate the background distribution by summing accumulators across partitions
2. Compute PDFs for background and per-partition histograms
3. Calculate information gain between distributions (using logarithms)
4. Weight by partition probabilities
5. Sum across bins to get the final distinguisher scores

Sources: [scared/distinguishers/mia.py:74-94]()

## Usage and Configuration

### Initialization Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `bins_number` | int | Number of bins for the histogram | 128 |
| `bin_edges` | ndarray, list, range | Edges of the histogram bins | None (auto-determined) |
| `partitions` | list, ndarray | Possible values for partitioning | None (determined from data) |
| `precision` | str, dtype | Data type for accumulators | 'uint32' |

Sources: [scared/distinguishers/mia.py:111-115]()

### Automatic Bin Configuration

If `bin_edges` is not provided, the distinguisher automatically determines appropriate bin edges during the first trace accumulation:

1. Finds the minimum and maximum values in the trace data
2. Creates uniformly spaced bins within this range

```python
# Example of how bin edges are determined automatically
self.y_window = (np.min(traces), np.max(traces))
self.bin_edges = np.linspace(*self.y_window, self.bins_number + 1)
```

Sources: [scared/distinguishers/mia.py:66-72]()

## Memory Usage Considerations

MIA distinguishers can require significant memory due to their multi-dimensional accumulators. The memory usage scales with:

- Number of sample points in traces
- Number of bins in the histogram
- Number of partitions (possible values in the target data)
- Number of data words (key hypotheses)

The memory requirement is estimated by the `_memory_usage_coefficient` method:

```python
def _memory_usage_coefficient(self, trace_size):
    return 3 * len(self.partitions) * self.bins_number * trace_size
```

Consider adjusting the `bins_number` parameter to balance between precision and memory requirements for large trace sets.

Sources: [scared/distinguishers/mia.py:12-13]()

## Integration with the Attack Framework

The MIA distinguisher integrates with the scared attack framework like other distinguishers:

```mermaid
graph LR
    subgraph "Attack Configuration"
        SF["Selection Function"]
        Container["Trace Container"]
        MIA["MIADistinguisher"]
    end

    subgraph "Attack Process"
        Attack["Attack Instance"]
        Results["Attack Results"]
    end

    SF -->|"provides predictions"| Attack
    Container -->|"provides traces"| Attack
    MIA -->|"provides distinguisher"| Attack
    Attack -->|"computes scores"| Results

    subgraph "MIA Internals"
        Binning["Histogram Creation"]
        PDFs["PDF Computation"]
        MI["MI Calculation"]
    end

    MIA -->|"orchestrates"| Binning
    Binning -->|"produces"| PDFs
    PDFs -->|"used in"| MI
```

Sources: [scared/distinguishers/mia.py:9-115]()

## Comparison with Other Distinguishers

MIA distinguishers have distinct characteristics compared to other distinguishers in the scared framework:

| Feature | MIA | CPA | DPA | Partitioned (SNR, NICV) |
|---------|-----|-----|-----|--------------------------|
| Assumption on leakage model | Minimal | Linear relationship | Binary model | Model-dependent |
| Information metric | Mutual information | Pearson correlation | Difference of means | Variance-based |
| Computational complexity | Higher | Medium | Low | Medium |
| Memory requirements | Higher | Medium | Medium | Medium |
| Binning requirement | Yes | No | No | Yes |
| Robustness to non-linear leakage | High | Lower | Medium | Varies |

MIA is particularly useful when the leakage model is unknown or non-linear, though at the cost of higher computational and memory requirements.

Sources: [scared/distinguishers/mia.py:9-115]()

## Limitations

- MIA requires appropriate binning, which can impact performance if poorly configured
- The distinguisher may require more traces than correlation-based methods in some scenarios
- Memory usage can be high for large trace sets or numerous partitions
- The quality of the information estimate depends on the binning strategy

---

