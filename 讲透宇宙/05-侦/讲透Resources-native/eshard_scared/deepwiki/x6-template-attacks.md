<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · extra page Template Attacks · fetched 2026-11-16 -->

# Template Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/analysis/template.py](scared/analysis/template.py)
- [scared/distinguishers/template.py](scared/distinguishers/template.py)
- [tests/test_template_attack.py](tests/test_template_attack.py)

</details>



## Purpose and Scope

This document describes the Template Attack implementation in the scared framework, a powerful side-channel attack technique that requires a profiling phase to create statistical models (templates) of the cryptographic device's leakage. For other distinguisher techniques, see [CPA and DPA Distinguishers](#4.2.1), [Partitioned Distinguishers](#4.2.2), and [MIA Distinguishers](#4.2.4).

## Overview of Template Attacks

Template Attacks are among the most powerful side-channel attacks when the attacker has access to a device identical to the target. Unlike other distinguishers that directly correlate predictions with measurements, Template Attacks work in two distinct phases:

1. **Profiling/Building Phase**: Create statistical templates using a device with known keys
2. **Matching/Attack Phase**: Apply these templates to attack an unknown device

Template Attacks build multivariate Gaussian models of the power consumption for different intermediate values, characterizing both the mean and covariance of the leakage.

Sources: [scared/distinguishers/template.py:11-77](), [scared/analysis/template.py:8-43]()

## Template Attack Architecture

The following diagram illustrates the components and workflow of the Template Attack implementation:

```mermaid
graph TD
    subgraph "Template Building Phase"
        BuildContainer["Container (profiling)"] --> BuildAnalysis["_TemplateBuildAnalysis"]
        ReverseSF["reverse_selection_function"] --> BuildAnalysis
        BuildModel["Model (profiling)"] --> BuildAnalysis
        BuildAnalysis --> Templates["Templates"]
        BuildAnalysis --> CovMatrix["Pooled Covariance Matrix"]
    end

    subgraph "Template Matching Phase"
        Templates --> Matching["Template Matching"]
        CovMatrix --> Matching
        AttackContainer["Container (target)"] --> Matching
        SelectionFunc["selection_function"] --> Matching
        Matching --> Results["Attack Results"]
    end

    subgraph "Template Classes"
        Base["BaseTemplateAttack"] --> Static["TemplateAttack"]
        Base --> DPA["TemplateDPAAttack"]
    end
    
    Static --- Matching
    DPA --- Matching
```

Sources: [scared/analysis/template.py:12-62](), [scared/analysis/template.py:62-152]()

## Core Components

The Template Attack implementation consists of several interrelated classes:

```mermaid
classDiagram
    class "BasePartitionedAttack" {
        +selection_function
        +model
        +precision
        +run()
    }
    
    class "BaseTemplateAttack" {
        +container_building
        +is_build
        +build()
        +_init_template()
    }
    
    class "TemplateAttack" {
        +templates
        +pooled_covariance
        +pooled_covariance_inv
    }
    
    class "TemplateDPAAttack" {
        +templates
        +pooled_covariance
        +pooled_covariance_inv
    }
    
    class "_TemplateBuildAnalysis" {
        +_accumulate()
        +_compute()
    }
    
    class "DistinguisherMixin" {
        +update()
        +compute()
    }
    
    class "_TemplateBuildDistinguisherMixin" {
        +_initialize_accumulators()
        +_accumulate_core_1()
        +_accumulate_core_2()
        +_compute()
    }
    
    class "_BaseTemplateAttackDistinguisherMixin" {
        +_initialize()
        +_update()
        +_compute()
    }
    
    class "TemplateAttackDistinguisherMixin" {
        +_get_dimension()
        +get_template_index()
    }
    
    class "TemplateDPADistinguisherMixin" {
        +_get_dimension()
        +get_template_index()
    }
    
    BasePartitionedAttack <|-- BaseTemplateAttack
    BaseTemplateAttack <|-- TemplateAttack
    BaseTemplateAttack <|-- TemplateDPAAttack
    
    DistinguisherMixin <|-- _TemplateBuildDistinguisherMixin
    DistinguisherMixin <|-- _BaseTemplateAttackDistinguisherMixin
    _BaseTemplateAttackDistinguisherMixin <|-- TemplateAttackDistinguisherMixin
    _BaseTemplateAttackDistinguisherMixin <|-- TemplateDPADistinguisherMixin
    
    TemplateAttack *-- _TemplateBuildAnalysis
    TemplateAttack *-- TemplateAttackDistinguisherMixin
    TemplateDPAAttack *-- _TemplateBuildAnalysis
    TemplateDPAAttack *-- TemplateDPADistinguisherMixin
    _TemplateBuildAnalysis *-- _TemplateBuildDistinguisherMixin
```

Sources: [scared/distinguishers/template.py:11-144](), [scared/analysis/template.py:8-152]()

### Template Building Process

The template building process involves:

1. Partitioning traces according to intermediate values (partitions)
2. Computing mean vectors for each partition
3. Computing the pooled covariance matrix across all partitions
4. Inverting the covariance matrix for later use in matching

The template building classes use two different accumulation methods and automatically select the most efficient one based on trace characteristics:

| Method | Best For | Implementation |
|--------|----------|----------------|
| `_accumulate_core_1` | Short traces, few partitions | Per-sample iteration |
| `_accumulate_core_2` | Long traces, many partitions | Per-partition iteration with matrix operations |

Sources: [scared/distinguishers/template.py:13-77](), [tests/test_template_attack.py:244-303]()

### Template Matching Process

The matching phase uses the built templates to attack a target device:

1. For each possible key hypothesis:
   - Compute the expected intermediate values
   - Calculate the Mahalanobis distance between observed traces and the corresponding template
   - Convert distances to scores (higher score = better match)
2. The key hypothesis with the highest score is the likely correct key

Sources: [scared/distinguishers/template.py:89-111]()

## Template Attack Types

The scared library provides two types of template attacks:

### Static Template Attack

The static template attack (`TemplateAttack` class) is the standard implementation where templates are directly matched against the observed traces.

```python
template = scared.TemplateAttack(
    container_building=profiling_container,
    reverse_selection_function=profiling_selection_function,
    model=scared.Value()
)
template.build()  # Building phase
template.run(target_container)  # Matching phase
```

Sources: [scared/analysis/template.py:62-112]()

### DPA Template Attack

The DPA template attack (`TemplateDPAAttack` class) combines template attacks with DPA-style key hypothesis testing:

```python
template = scared.TemplateDPAAttack(
    container_building=profiling_container,
    selection_function=attack_selection_function,
    reverse_selection_function=profiling_selection_function,
    model=scared.HammingWeight()
)
template.build()  # Building phase
template.run(target_container)  # Matching phase
```

Sources: [scared/analysis/template.py:114-152]()

## Key Parameters and Attributes

The template attack classes accept several important parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `container_building` | Container with profiling traces | Required |
| `reverse_selection_function` | Selection function for building templates | Required |
| `selection_function` | Selection function for attack (DPA only) | Required for DPA |
| `model` | Power model (e.g., HammingWeight, Value) | Required |
| `partitions` | Specific partition values to use | Auto-determined by model |
| `precision` | Numeric precision for computations | 'float32' |
| `convergence_step` | Trace interval for result calculation | None |

After building templates, the following attributes become available:

| Attribute | Description |
|-----------|-------------|
| `templates` | Template means for each partition |
| `pooled_covariance` | Pooled covariance matrix |
| `pooled_covariance_inv` | Inverse of pooled covariance matrix |
| `is_build` | Flag indicating if templates are built |
| `results` | Attack results after running matching phase |
| `convergence_traces` | Results at each convergence step |

Sources: [scared/analysis/template.py:14-43](), [scared/analysis/template.py:62-112](), [scared/analysis/template.py:114-152]()

## Implementation Details

### Optimizations

The template building phase includes performance optimizations:

1. **Auto-selection of accumulation method**: The framework measures performance of both accumulation methods (`_accumulate_core_1` and `_accumulate_core_2`) and automatically selects the faster one for given trace characteristics.

2. **Numba acceleration**: The core accumulation loops are accelerated using Numba's just-in-time compilation (`@_nb.njit(parallel=True)`) to significantly improve performance.

Sources: [scared/distinguishers/template.py:20-58]()

### Error Handling

The implementation includes various checks to ensure correct usage:

- Verifying trace dimensions match between building and matching phases
- Ensuring templates are built before matching
- Checking for correct selection function output dimensions
- Warning when template categories have insufficient traces

Sources: [scared/distinguishers/template.py:83-96](), [tests/test_template_attack.py:204-232](), [tests/test_template_attack.py:324-339]()

## Usage Examples

### Basic Template Attack Example

```python
# Create containers for profiling and attack
profiling_container = scared.Container(profiling_traces)
attack_container = scared.Container(attack_traces)

# Define selection function for profiling
@scared.selection_function
def profiling_sf(key, plaintext):
    return scared.aes.encrypt(plaintext=plaintext, key=key, 
                             at_round=1, after_step=scared.aes.Steps.SUB_BYTES)[:, 0]

# Initialize and run template attack
template = scared.TemplateAttack(
    container_building=profiling_container,
    reverse_selection_function=profiling_sf,
    model=scared.Value(),
    convergence_step=100  # Optional: compute results every 100 traces
)

# Build templates
template.build()

# Run attack
template.run(attack_container)

# Get results
print("Key byte ranking:", np.argsort(template.results)[::-1])
```

Sources: [scared/analysis/template.py:67-91](), [tests/test_template_attack.py:305-321]()

### Template DPA Attack Example

```python
# Create containers for profiling and attack
profiling_container = scared.Container(profiling_traces)
attack_container = scared.Container(attack_traces)

# Define selection functions
@scared.selection_function
def profiling_sf(key, plaintext):
    return scared.aes.encrypt(plaintext=plaintext, key=key, 
                             at_round=1, after_step=scared.aes.Steps.SUB_BYTES)[:, 0]

# Use pre-defined selection function for attack
attack_sf = scared.aes.selection_functions.encrypt.FirstSubBytes(words=0)

# Initialize and run template DPA attack
template = scared.TemplateDPAAttack(
    container_building=profiling_container,
    reverse_selection_function=profiling_sf,
    selection_function=attack_sf,
    model=scared.HammingWeight()
)

# Build templates
template.build()

# Run attack
template.run(attack_container)

# Get results
print("Key byte ranking:", np.argsort(template.results)[::-1])
```

Sources: [scared/analysis/template.py:114-144](), [tests/test_template_attack.py:390-407]()

## Conclusion

Template Attacks in the scared framework provide a comprehensive implementation of this powerful side-channel technique. The implementation supports both standard template attacks and DPA-style template attacks, with optimizations for efficient processing of large trace sets. By separating the building and matching phases, the framework allows for flexible profiling and attack strategies.

---

