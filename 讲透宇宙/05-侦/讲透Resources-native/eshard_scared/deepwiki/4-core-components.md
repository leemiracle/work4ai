<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · page 4 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scared/__init__.py](scared/__init__.py)
- [scared/container.py](scared/container.py)
- [scared/distinguishers/base.py](scared/distinguishers/base.py)
- [scared/distinguishers/partitioned.py](scared/distinguishers/partitioned.py)
- [tests/test_container.py](tests/test_container.py)

</details>



This page provides an overview of the main components of the `scared` framework, explaining their purpose, relationships, and how they work together in side-channel analysis workflows. For more detailed information about specific components, please refer to their respective dedicated pages.

## System Overview

The `scared` framework consists of several core components that work together to enable side-channel analysis:

```mermaid
graph TD
    subgraph "Core Components"
        Container["Container System"]
        Distinguishers["Distinguisher Framework"]
        SelectionFunctions["Selection Functions"]
        Preprocessing["Preprocessing System"]
        Analysis["Analysis Framework"]
    end

    Container --> |"provides batched\ndata to"| Analysis
    Preprocessing --> |"transforms data in"| Container
    SelectionFunctions --> |"extracts values for"| Analysis
    Distinguishers --> |"performs statistical\nanalysis in"| Analysis
    Analysis --> |"coordinates\nattack flow"| Results["Analysis Results"]
```

Sources: [scared/__init__.py:1-47](), [scared/container.py:1-238](), [scared/distinguishers/base.py:1-129]()

## Container System

The Container system is responsible for efficient trace data management. It provides a wrapper around trace header sets and offers functionality for batch processing, which is crucial for handling large trace datasets with limited memory.

```mermaid
classDiagram
    class Container {
        -_ths: TraceHeaderSet
        -frame
        -preprocesses: list
        +trace_size()
        +batch_size()
        +batches(batch_size)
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
    
    Container o-- _TracesBatchIterable : "creates"
    _TracesBatchIterable o-- _TracesBatchWrapper : "yields"
```

The Container accepts:
- A TraceHeaderSet (`ths`) containing the trace data
- An optional `frame` parameter to select specific parts of traces
- A list of `preprocesses` that transform the trace data

Key features:
- **Batch processing**: Automatically splits large trace sets into manageable batches
- **Memory optimization**: Calculates appropriate batch sizes based on trace dimensions
- **Preprocessing pipeline**: Applies transformations to traces on-the-fly when accessed

Example usage:
```python
# Create a container for your traces
container = scared.Container(ths, frame=slice(0, 1000), preprocesses=[scared.preprocesses.center])

# Iterate through batches
for batch in container.batches():
    # Process batch.samples and batch.metadatas
    pass
```

The batch size can be customized globally using the `set_batch_size` function:

```python
# Set a fixed batch size
scared.set_batch_size(5000)

# Set a batch size based on trace length
scared.set_batch_size([(0, 25000), (1001, 5000), (10001, 1000)])
```

Sources: [scared/container.py:59-191](), [scared/container.py:193-237](), [tests/test_container.py:55-64]()

## Distinguisher Framework

Distinguishers are statistical methods used to recover cryptographic keys from side-channel measurements. The `scared` framework provides a comprehensive hierarchy of distinguishers with a common interface.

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
    
    class Distinguisher {
        -precision
        -processed_traces
    }
    
    class PartitionedDistinguisherMixin {
        +sum
        +sum_square
        +counters
        #_accumulate(traces, data)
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
    
    DistinguisherMixin <|-- Distinguisher
    DistinguisherMixin <|-- PartitionedDistinguisherMixin
    PartitionedDistinguisherMixin <|-- ANOVADistinguisherMixin
    PartitionedDistinguisherMixin <|-- NICVDistinguisherMixin
    PartitionedDistinguisherMixin <|-- SNRDistinguisherMixin
```

The distinguisher interface consists of two main methods:
- `update(traces, data)`: Takes trace batches and updates internal state
- `compute()`: Returns the result of the distinguisher's analysis

Key distinguisher types:
- **DPA/CPA Distinguishers**: For differential and correlation power analysis
- **Partitioned Distinguishers**: Include ANOVA, NICV, and SNR analysis
- **MIA Distinguisher**: For mutual information analysis
- **Template Attack Distinguisher**: For profiled attacks

All distinguishers can be used either:
1. Standalone, by directly instantiating and using them
2. Through Analysis classes that combine them with selection functions

Sources: [scared/distinguishers/base.py:13-129](), [scared/distinguishers/partitioned.py:64-245](), [scared/__init__.py:8-16]()

## Selection Functions

Selection functions extract intermediate values from cryptographic algorithms for side-channel analysis. They calculate how a secret key would affect observable values during cryptographic operations.

Selection functions are decorated with one of:
- `@scared.selection_function`: Generic selection function
- `@scared.attack_selection_function`: For attack scenarios
- `@scared.reverse_selection_function`: For reverse engineering

Example selection function:
```python
@scared.attack_selection_function
def first_add_key(plaintext, guesses):
    res = np.empty((plaintext.shape[0], len(guesses), plaintext.shape[1]), dtype='uint8')
    for i, guess in enumerate(guesses):
        res[:, i, :] = np.bitwise_xor(plaintext, guess)
    return res
```

The framework provides built-in selection functions for common ciphers like AES and DES, and allows users to create custom ones for specific analysis needs.

Sources: [scared/__init__.py:6](), [README.md:59-65]()

## Preprocessing System

The preprocessing system transforms trace data before analysis. It includes:

1. **Preprocess Decorator**: Transforms functions to properly handle trace data
   ```python
   @scared.preprocess
   def square(traces):
       return traces ** 2
   ```

2. **First-Order Preprocessing**: Operations on individual trace points
   - `square`: Squares each sample
   - `center`: Centers traces around mean
   - `standardize`: Centers and normalizes traces
   - `serialize_bit`: Expands samples to bit representations

3. **High-Order Preprocessing**: Combines multiple trace points
   - `Difference`: Computes differences between frames
   - `Product`: Computes products between frames
   - `CenteredProduct`: Centers before product
   - `AbsoluteDifference`: Absolute value of differences

Preprocesses can be chained to create complex transformations.

Sources: [scared/__init__.py:27](), [tests/test_container.py:152-207]()

## Analysis Framework

The Analysis classes tie together all the components for conducting attacks and analyzing results.

```mermaid
graph LR
    subgraph "Analysis Workflow"
        Container["Container"] --> |"provides trace batches"| Analysis["Analysis Classes"]
        SelectionFunction["Selection Functions"] --> |"computes intermediate values"| Analysis
        Analysis --> |"uses"| Distinguisher["Distinguisher"]
        Distinguisher --> |"produces"| Results["Results (scores, key recovery)"]
    end
```

Key Analysis classes:
- **Base Attack Classes**: `BaseAttack`, `CPAAttack`, `DPAAttack`, etc.
- **Partitioned Attack Classes**: `ANOVAAttack`, `NICVAttack`, `SNRAttack`
- **Template Attack Classes**: For profiled attacks
- **Reverse Engineering Classes**: For reverse engineering unknown algorithms

Example usage:
```python
# Create an attack
attack = scared.CPAAttack(
    selection_function=my_selection_function,
    model=scared.HammingWeight()
)

# Run the attack
attack.run(container)

# Get results
results = attack.results
```

Sources: [scared/__init__.py:18-26](), [README.md:67-80]()

## Component Relationships

The core components of `scared` work together in a typical side-channel analysis workflow:

1. **Data Management**: Container loads and preprocesses traces
2. **Value Extraction**: Selection functions compute intermediate values
3. **Statistical Analysis**: Distinguishers analyze correlations between traces and values
4. **Key Recovery**: Analysis classes combine everything to identify cryptographic keys

This modular design allows for flexible combinations of techniques to address various side-channel analysis scenarios.

Sources: [scared/__init__.py:1-47](), [README.md:52-81]()

---

