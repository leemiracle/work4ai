<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/CHANGELOG.md](docs/source/CHANGELOG.md)
- [docs/source/README.md](docs/source/README.md)
- [scared/__init__.py](scared/__init__.py)
- [scared/analysis/base.py](scared/analysis/base.py)
- [scared/container.py](scared/container.py)
- [scared/preprocesses/high_order/standard.py](scared/preprocesses/high_order/standard.py)
- [tests/test_container.py](tests/test_container.py)

</details>



This document provides a high-level overview of the `scared` framework architecture, its key components, and how they interact. `scared` is a side-channel analysis framework designed for evaluating the security of cryptographic implementations against power analysis attacks and other side-channel techniques.

For information about specific components, see the detailed pages on [Core Components](#4), [Container System](#4.1), [Distinguishers](#4.2), and [Selection Functions](#4.3).

## Core Architecture Overview

The `scared` framework follows a modular architecture with clear separation of concerns, allowing flexible combinations of components to perform various side-channel analyses.

**High-level Architecture Diagram**

```mermaid
graph TD
    subgraph "Data Management"
        Container["Container"] --> |"manages"| Traces["Trace Data"]
        Preprocesses["Preprocesses"] --> Container
    end
    
    subgraph "Analysis Framework"
        BaseAttack["BaseAttack"]
        BaseReverse["BaseReverse"]
        TTestAnalysis["TTestAnalysis"]
    end
    
    subgraph "Statistical Methods"
        Distinguishers["Distinguishers"] 
    end
    
    subgraph "Cryptographic Implementations"
        AES["AES"]
        DES["DES"]
    end
    
    SelectionFunctions["Selection Functions"] --> AES
    SelectionFunctions --> DES
    
    Container --> BaseAttack
    Container --> BaseReverse
    Container --> TTestAnalysis
    
    BaseAttack --> Distinguishers
    BaseReverse --> Distinguishers
    
    SelectionFunctions --> BaseAttack
    SelectionFunctions --> BaseReverse
```

Sources: [scared/__init__.py:1-47](), [scared/container.py:1-48]()

The architecture centers around several key concepts:

1. **Container System**: Manages trace data and provides efficient batch processing
2. **Distinguishers**: Statistical methods for analyzing power traces
3. **Selection Functions**: Extract intermediate values from cryptographic operations
4. **Preprocessing**: Data transformation capabilities
5. **Analysis Framework**: Classes for conducting attacks and reverse engineering
6. **Cryptographic Implementations**: AES and DES implementations

## Container System

The Container system is the foundation of the framework, providing efficient management and processing of trace data.

```mermaid
classDiagram
    class Container {
        -_ths: TraceHeaderSet
        -frame
        -preprocesses: list
        +trace_size()
        +batch_size()
        +batches(batch_size=None)
        -_compute_batch_size(trace_size)
    }
    
    class _TracesBatchWrapper {
        +ths: TraceHeaderSet
        +frame
        +preprocesses: list
        +samples()
        +metadatas()
    }
    
    class _TracesBatchIterable {
        -_ths: TraceHeaderSet
        -_slices: list
        +__iter__()
    }
    
    Container o-- _TracesBatchIterable: "creates"
    _TracesBatchIterable o-- _TracesBatchWrapper: "yields"
```

Sources: [scared/container.py:59-191](), [scared/container.py:193-237]()

The `Container` class:
- Wraps a `TraceHeaderSet` object which contains trace data and metadata
- Supports optional frame selection to focus on specific parts of traces
- Applies preprocesses on-the-fly when accessing trace data
- Automatically determines optimal batch sizes based on trace length
- Provides the `batches()` method which returns an iterator of trace batches for efficient processing

## Distinguisher System

Distinguishers are the statistical methods used to analyze power traces and identify correlations with intermediate values.

```mermaid
classDiagram
    class DistinguisherMixin {
        <<abstract>>
        +update(traces, data)
        +compute()
        #_initialize(traces, data)
        #_update(traces, data)
        #_compute()
    }
    
    class PartitionedDistinguisherMixin {
        +sum
        +sum_square
        +counters
        #_accumulate(traces, data)
    }
    
    class DPADistinguisherMixin {
        +accumulator_traces
        +accumulator_ones
    }
    
    class CPADistinguisherMixin {
        +ex, ex2, exy, ey, ey2
    }
    
    class ANOVADistinguisherMixin {
        #_compute_metric()
    }
    
    class NICVDistinguisherMixin {
        #_compute_metric()
    }
    
    class SNRDistinguisherMixin {
        #_compute_metric()
    }
    
    class MIADistinguisher {
        +bins_number
        +bin_edges
    }
    
    class TemplateAttackDistinguisherMixin {
        +templates
        +pooled_covariance
    }
    
    DistinguisherMixin <|-- DPADistinguisherMixin
    DistinguisherMixin <|-- CPADistinguisherMixin
    DistinguisherMixin <|-- PartitionedDistinguisherMixin
    DistinguisherMixin <|-- MIADistinguisher
    DistinguisherMixin <|-- TemplateAttackDistinguisherMixin
    
    PartitionedDistinguisherMixin <|-- ANOVADistinguisherMixin
    PartitionedDistinguisherMixin <|-- NICVDistinguisherMixin
    PartitionedDistinguisherMixin <|-- SNRDistinguisherMixin
```

Sources: [scared/__init__.py:8-16]()

The distinguisher system provides various statistical methods:
- **DPA**: Differential Power Analysis - analyzes difference in average traces
- **CPA**: Correlation Power Analysis - measures correlation between predicted model and traces
- **Partitioned Distinguishers**: Include ANOVA, NICV, and SNR which analyze trace distributions across partitions
- **MIA**: Mutual Information Analysis - measures information shared between traces and model
- **Template Attacks**: Builds statistical models of leakage for different values

## Analysis Framework

The analysis framework provides classes for conducting attacks and reverse engineering cryptographic implementations.

```mermaid
classDiagram
    class _BaseAnalysis {
        +selection_function
        +model
        +results
        +run(container)
        +process(traces_batch)
        +compute_results()
    }
    
    class BaseAttack {
        +discriminant
        +convergence_step
        +scores
        +convergence_traces
    }
    
    class BaseReverse {
    }
    
    class BasePartitionedAttack {
        +partitions
    }
    
    class BasePartitionedReverse {
        +partitions
    }
    
    class SpecificAttacks {
        CPAAttack
        DPAAttack
        ANOVAAttack
        NICVAttack
        SNRAttack
        MIAAttack
        TemplateAttack
    }
    
    _BaseAnalysis <|-- BaseAttack
    _BaseAnalysis <|-- BaseReverse
    BaseAttack <|-- BasePartitionedAttack
    BaseReverse <|-- BasePartitionedReverse
    BaseAttack <|-- SpecificAttacks
```

Sources: [scared/analysis/base.py:8-261](), [scared/__init__.py:17-26]()

The analysis framework combines:
- Basic analysis functionality from `_BaseAnalysis`
- Statistical methods from distinguisher mixins
- A common interface for attack and reverse engineering operations
- Specialized implementations for different types of analyses (CPA, DPA, etc.)

## Analysis Workflow

The following diagram illustrates the typical workflow of an attack in the `scared` framework:

```mermaid
graph LR
    subgraph "Input Data"
        Traces["Traces"]
        Plaintext["Plaintext"]
        Key["Key"]
    end
    
    subgraph "Processing"
        Container["Container"]
        Preprocess["Preprocesses"]
        SelectionFunc["Selection Function"]
        Model["Power Model"]
    end
    
    subgraph "Analysis"
        Attack["Attack Class"]
        Distinguisher["Distinguisher"]
        Result["Results"]
    end
    
    Traces --> Container
    Plaintext --> SelectionFunc
    Container --> |"batch processing"| Attack
    Container --> Preprocess --> Container
    
    SelectionFunc --> |"intermediate values"| Attack
    Model --> |"leakage prediction"| Attack
    
    Attack --> Distinguisher
    Distinguisher --> Result
```

Sources: [scared/analysis/base.py:44-69](), [scared/analysis/base.py:84-112]()

The workflow involves:
1. Trace data is loaded into a `Container`
2. The container provides batched access to traces via the `batches()` method
3. For each batch, the attack:
   - Extracts intermediate values using the selection function
   - Updates the distinguisher with traces and intermediate values
4. After processing all batches, the attack computes results and scores

## Preprocessing System

The preprocessing system provides functions for transforming trace data before analysis.

```mermaid
classDiagram
    class Preprocess {
        <<interface>>
        +__call__(traces)
    }
    
    class FirstOrderPreprocesses {
        +square(traces)
        +center(traces)
        +standardize(traces)
        +fft_modulus(traces)
    }
    
    class HighOrderPreprocesses {
        +Difference(frame_1, frame_2)
        +Product(frame_1, frame_2)
        +CenteredProduct(frame_1, frame_2)
        +AbsoluteDifference(frame_1, frame_2)
    }
    
    Preprocess <|-- FirstOrderPreprocesses
    Preprocess <|-- HighOrderPreprocesses
```

Sources: [scared/__init__.py:27-29](), [scared/preprocesses/high_order/standard.py:1-118]()

Preprocesses include:
- **First-Order**: Operate on individual sample points (square, center, standardize)
- **High-Order**: Combine multiple points to analyze higher-order leakages

## Memory and Performance Considerations

The `scared` framework is designed to handle large datasets efficiently through batch processing. The key features that enable this are:

1. **Automatic Batch Sizing**: `Container` calculates optimal batch sizes based on trace length
2. **Manual Batch Configuration**: Using `set_batch_size` function
3. **On-Demand Processing**: Preprocesses are applied when traces are accessed, not stored
4. **Memory Usage Estimation**: Distinguishers estimate memory requirements before processing

```python
# Example batch size configuration
scared.set_batch_size([(0, 25000), (1001, 5000), (5001, 2500)])  # By trace length
scared.set_batch_size(0.5)  # By memory usage (in MB)
scared.set_batch_size(1000)  # Fixed number of traces
```

Sources: [scared/container.py:8-48](), [scared/container.py:119-145](), [scared/test_container.py:303-374]()

## Extension Points

The framework provides several extension points for customization:

1. **Custom Selection Functions**: Create with `@scared.attack_selection_function` decorator
2. **Custom Preprocesses**: Create with `@scared.preprocess` decorator
3. **Custom Distinguishers**: Extend `DistinguisherMixin` class
4. **Custom Analysis Objects**: Combine base analysis classes with distinguisher mixins

These extension points allow users to implement new attack techniques and adapt the framework to specific use cases.

## Conclusion

The `scared` framework provides a modular and extensible architecture for side-channel analysis. Its key strengths are:

1. **Modular Design**: Clear separation of concerns with reusable components
2. **Efficient Data Handling**: Batch processing for large datasets
3. **Flexibility**: Multiple attack techniques and cryptographic implementations
4. **Extensibility**: Well-defined interfaces for customization

This architecture enables researchers and security analysts to efficiently implement and evaluate various side-channel attacks against cryptographic implementations.

Sources: [scared/__init__.py:1-47](), [README.md:8-100]()

---

