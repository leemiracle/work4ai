<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · extra page CPA and DPA Distinguishers · fetched 2026-11-16 -->

# CPA and DPA Distinguishers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/distinguishers/cpa.py](scared/distinguishers/cpa.py)
- [scared/distinguishers/dpa.py](scared/distinguishers/dpa.py)
- [tests/distinguishers/test_mia_distinguishers.py](tests/distinguishers/test_mia_distinguishers.py)
- [tests/end_to_end/test_e2e_anova.py](tests/end_to_end/test_e2e_anova.py)
- [tests/test_attacks_analysis.py](tests/test_attacks_analysis.py)
- [tests/test_reverses_analysis.py](tests/test_reverses_analysis.py)

</details>



## Purpose and Overview

This document details the Correlation Power Analysis (CPA) and Differential Power Analysis (DPA) distinguishers in the scared framework. These distinguishers form the statistical foundation for power analysis attacks on cryptographic implementations. For information about other distinguishers such as ANOVA, NICV, and SNR, see [Partitioned Distinguishers](#4.2.2), and for Mutual Information Analysis, see [MIA Distinguishers](#4.2.4).

Distinguishers in scared are statistical methods that analyze the relationship between captured power traces and predicted intermediate values to reveal secret cryptographic keys. CPA and DPA are two of the most fundamental and widely used methods in side-channel analysis.

## Distinguisher Architecture

The CPA and DPA distinguishers follow the same architectural pattern in the scared framework, inheriting from a common base class while implementing their specific statistical techniques.

```mermaid
classDiagram
    class DistinguisherMixin {
        <<abstract>>
        +update(traces, data)
        +compute()
        #_initialize(traces, data)
        #_update(traces, data)
        #_compute()
        +precision: dtype
        +processed_traces: int
    }
    
    class DPADistinguisherMixin {
        +accumulator_traces: ndarray
        +accumulator_ones: ndarray
        +processed_ones: ndarray
        #_initialize(traces, data)
        #_update(traces, data)
        #_compute()
    }
    
    class CPADistinguisherMixin {
        +ex: ndarray
        +ex2: ndarray
        +exy: ndarray
        +ey: ndarray
        +ey2: ndarray
        #_initialize(traces, data)
        #_update(traces, data)
        #_compute()
    }
    
    class CPAAlternativeDistinguisherMixin {
        #_compute()
    }
    
    class _StandaloneDistinguisher {
        +update(traces, data)
        +compute()
    }
    
    class DPADistinguisher {
    }
    
    class CPADistinguisher {
    }
    
    class CPAAlternativeDistinguisher {
    }
    
    DistinguisherMixin <|-- CPADistinguisherMixin
    DistinguisherMixin <|-- DPADistinguisherMixin
    CPADistinguisherMixin <|-- CPAAlternativeDistinguisherMixin
    
    _StandaloneDistinguisher <|-- DPADistinguisher
    DPADistinguisherMixin <|-- DPADistinguisher
    
    _StandaloneDistinguisher <|-- CPADistinguisher
    CPADistinguisherMixin <|-- CPADistinguisher
    
    _StandaloneDistinguisher <|-- CPAAlternativeDistinguisher
    CPAAlternativeDistinguisherMixin <|-- CPAAlternativeDistinguisher
```

Sources: [scared/distinguishers/cpa.py:1-92](), [scared/distinguishers/dpa.py:1-61]()

## Correlation Power Analysis (CPA)

### Principles and Implementation

CPA uses Pearson correlation coefficients to measure the linear relationship between the observed power traces and predicted power consumption based on a leakage model. It's particularly effective for revealing correlations between the physical measurements and hypothetical values for each key guess.

The CPA distinguisher accumulates statistical information over multiple traces to build correlation matrices:

```mermaid
flowchart TD
    subgraph "CPA Process"
        direction TB
        A["Initialize Accumulators"] --> B["Update with Traces Batch"]
        B --> C["Compute Correlation"]
        C --> D["Return Results"]
    end
    
    subgraph "Accumulators"
        direction TB
        E["ex: Sum of traces"]
        F["ex2: Sum of squared traces"]
        G["ey: Sum of predicted values"]
        H["ey2: Sum of squared predicted values"]
        I["exy: Sum of traces × predictions"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    
    E --> C
    F --> C
    G --> C
    H --> C
    I --> C
```

Sources: [scared/distinguishers/cpa.py:7-60]()

### Key Attributes and Methods

The `CPADistinguisherMixin` maintains the following accumulators:

| Attribute | Description | Shape |
|-----------|-------------|-------|
| `ex` | Sum of traces | `(trace_size,)` |
| `ex2` | Sum of squared traces | `(trace_size,)` |
| `ey` | Sum of predicted values | `(data_words,)` |
| `ey2` | Sum of squared predicted values | `(data_words,)` |
| `exy` | Sum of traces × predicted values | `(data_words, trace_size)` |

The key methods of the CPA distinguisher include:

1. **_initialize(traces, data)**: Sets up accumulators based on trace and data dimensions
2. **_update(traces, data)**: Updates accumulators with new batch of traces and intermediate values
3. **_compute()**: Calculates Pearson correlation coefficients using accumulated statistics

Sources: [scared/distinguishers/cpa.py:19-56]()

### Alternative Implementation

The framework also provides `CPAAlternativeDistinguisherMixin`, which uses a different computation method that may improve performance for some workloads:

- Uses matrix operations instead of loops
- Can be faster but consumes approximately twice the memory
- Same statistical foundation and results as the standard implementation

Sources: [scared/distinguishers/cpa.py:63-84]()

## Differential Power Analysis (DPA)

### Principles and Implementation

DPA examines the difference between average power traces when a specific bit (usually from an intermediate value) is set to 1 versus when it's set to 0. This technique:

- Requires a binary model (specifically Monobit)
- Is effective even with simple equipment and analysis
- Has lower computational complexity than CPA

```mermaid
flowchart TD
    subgraph "DPA Process"
        direction TB
        A["Initialize Accumulators"] --> B["Update with Traces Batch"]
        B --> C["Compute Differential"]
        C --> D["Return Results"]
    end
    
    subgraph "Accumulators"
        direction TB
        E["accumulator_traces: Sum of all traces"]
        F["accumulator_ones: Sum of traces when bit=1"]
        G["processed_ones: Count of traces when bit=1"]
    end
    
    A --> E
    A --> F
    A --> G
    
    B --> E
    B --> F
    B --> G
    
    E --> C
    F --> C
    G --> C
```

Sources: [scared/distinguishers/dpa.py:8-57]()

### Key Attributes and Methods

The `DPADistinguisherMixin` maintains the following accumulators:

| Attribute | Description | Shape |
|-----------|-------------|-------|
| `accumulator_traces` | Sum of all traces | `(trace_size,)` |
| `accumulator_ones` | Sum of traces when bit=1 | `(data_words, trace_size)` |
| `processed_ones` | Count of traces when bit=1 | `(data_words,)` |

The key methods of the DPA distinguisher include:

1. **_initialize(traces, data)**: Sets up accumulators and validates that the data is binary
2. **_update(traces, data)**: Updates accumulators with new batch of traces and intermediate values
3. **_compute()**: Calculates the difference between average traces when bit=1 versus bit=0

Sources: [scared/distinguishers/dpa.py:18-53]()

## Usage in the Attack Framework

Both CPA and DPA distinguishers are used within the attack framework through corresponding attack classes: `CPAAttack` and `DPAAttack`. These classes combine:

1. A selection function that computes intermediate values
2. A leakage model that predicts power consumption
3. The distinguisher that performs statistical analysis
4. A discriminant function that extracts scores from results

```mermaid
flowchart LR
    Container["Container\n(Trace Data)"] --> Attack
    
    subgraph Attack["CPAAttack/DPAAttack"]
        direction TB
        SF["Selection Function"] --> Model["Power Model"]
        Model --> Distinguisher["CPA/DPA Distinguisher"]
        Distinguisher --> Discriminant["Discriminant Function"]
    end
    
    Attack --> Results["Attack Results\n(scores, key guess ranking)"]
```

Sources: [tests/test_attacks_analysis.py:16-19](), [tests/test_attacks_analysis.py:277-283]()

### Initialization Requirements

The attack classes have specific requirements:

1. **CPA Attack**:
   - Can use any power model (HammingWeight, Value, etc.)
   - Works with any valid selection function

2. **DPA Attack**:
   - Must use a Monobit model (binary output)
   - Will raise an exception if a non-Monobit model is used

Sources: [tests/test_attacks_analysis.py:277-283]()

### Memory Considerations

Both distinguishers monitor memory usage to prevent crashes:

- They estimate memory requirements based on trace size and data dimensions
- They raise exceptions if the estimated memory usage exceeds 90% of available memory
- CPA generally requires less memory than DPA for the same trace size and data dimensions

Sources: [tests/test_attacks_analysis.py:162-193](), [scared/distinguishers/cpa.py:22-29](), [scared/distinguishers/dpa.py:26-33]()

## Comparison of CPA and DPA

| Feature | CPA | DPA |
|---------|-----|-----|
| **Statistical Method** | Pearson correlation | Differential averaging |
| **Model Requirements** | Any power model | Monobit model only |
| **Memory Usage** | Lower | Higher |
| **Computation Complexity** | Higher | Lower |
| **Noise Resistance** | Better | Worse |
| **Key Information Used** | Exploits multiple bits | Focuses on single bits |

## Example Use Case

A typical usage pattern for CPA or DPA attack involves:

1. Loading traces into a Container
2. Creating a selection function for the target operation
3. Instantiating an attack with appropriate model and distinguisher
4. Running the attack and analyzing results

For example, with CPA:

```python
# Select appropriate components
container = scared.Container(ths)
sf = scared.aes.selection_functions.encrypt.LastRoundKeyKnown()

# Create and run attack
attack = scared.CPAAttack(
    selection_function=sf,
    model=scared.HammingWeight(),
    discriminant=scared.maxabs
)
attack.run(container)

# Extract key from results
key_guess = np.argmax(attack.scores, axis=0)
```

Sources: [tests/end_to_end/test_e2e_anova.py:8-22]()

## Error Handling

The distinguishers implement several safety checks:

1. Trace size consistency is verified between updates
2. Memory requirements are estimated before allocation
3. DPA checks that the data contains only binary values (0 or 1)
4. Type checks are performed on all inputs

Sources: [scared/distinguishers/cpa.py:32-33](), [scared/distinguishers/dpa.py:36-37](), [scared/distinguishers/dpa.py:22-25]()

## Summary

CPA and DPA distinguishers form the core statistical methods in the scared framework for side-channel analysis. They implement different approaches to extracting key information from power traces, with CPA offering better noise resistance and flexibility in leakage models, while DPA provides a simpler approach focused on binary values. Both are integrated into the attack framework with corresponding attack classes that combine selection functions, power models, and distinguishers into a complete analysis pipeline.

---

