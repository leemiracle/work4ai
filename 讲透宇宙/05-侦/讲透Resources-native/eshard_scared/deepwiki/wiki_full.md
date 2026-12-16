# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/source/CHANGELOG.md](docs/source/CHANGELOG.md)
- [docs/source/README.md](docs/source/README.md)

</details>



The `scared` framework is a comprehensive side-channel analysis toolkit developed and maintained by [eShard](http://www.eshard.com). It provides tools and techniques for evaluating the security of cryptographic implementations against side-channel attacks. This overview introduces the framework's purpose, architecture, and key components.

For detailed information about installation and configuration, see [Installation & Configuration](#2). For a deeper dive into the architecture, see [Architecture](#3).

## Purpose and Scope

The `scared` framework is designed to enable security researchers, academics, and professionals to:

1. Perform side-channel attacks on cryptographic implementations
2. Evaluate the resistance of implementations against various attack techniques
3. Process and analyze power or electromagnetic traces
4. Implement and test countermeasures

The framework is primarily intended for educational and research purposes in the field of hardware security, though commercial licensing is available through eShard for industrial applications.

Sources: [README.md:7-8](), [README.md:95-99]()

## Framework Architecture

The `scared` framework is organized around several key subsystems that work together to enable side-channel analysis.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Trace Data Management"
        Container["Container"]
        Preprocesses["Preprocesses"]
    end
    
    subgraph "Analysis Techniques"
        Attack["Attack Classes"]
        Distinguishers["Distinguishers"]
        TTest["T-Test Analysis"]
    end
    
    subgraph "Cryptographic Implementations"
        AES["AES"]
        DES["DES"]
    end
    
    subgraph "Supporting Components"
        SelectionFunctions["Selection Functions"]
        SignalProcessing["Signal Processing"]
    end
    
    Container -->|"provides data to"| Attack
    Container -->|"provides data to"| TTest
    Preprocesses -->|"transforms data in"| Container
    
    Attack -->|"uses"| Distinguishers
    SelectionFunctions -->|"extracts values for"| Attack
    SelectionFunctions -->|"works with"| AES
    SelectionFunctions -->|"works with"| DES
    
    SignalProcessing -->|"helps prepare"| Container
```

The diagram illustrates how the core components of the framework interact. The Container manages trace data, which can be transformed by various preprocesses. Selection functions extract intermediate values from cryptographic operations, which are then used by attack classes leveraging distinguishers to recover keys.

Sources: [README.md:54-81](), [CHANGELOG.md:125-131]()

### Core Components Relationship

```mermaid
flowchart LR
    subgraph "Input Data"
        Traces["Traces"]
        Plaintext["Plaintext/Ciphertext"]
        Key["Key Data"]
    end
    
    subgraph "Processing Pipeline"
        Container["Container"]
        Preprocess["Preprocesses"]
        SelectionFunc["Selection Function"]
        Model["Power Model"]
        Attack["Attack Class"]
        Distinguisher["Distinguisher"]
        Result["Results"]
    end
    
    Traces -->|"loaded into"| Container
    Plaintext -->|"input to"| SelectionFunc
    Container -->|"provides samples"| Attack
    Preprocess -->|"transforms"| Container
    
    SelectionFunc -->|"intermediate values"| Attack
    Model -->|"leakage prediction"| Attack
    
    Attack -->|"uses"| Distinguisher
    Distinguisher -->|"produces"| Result
```

This diagram shows the typical workflow in a side-channel analysis using the `scared` framework. Trace data is loaded into a Container, potentially preprocessed, and then analyzed using an Attack object that combines a selection function and a distinguisher to recover secret information.

Sources: [README.md:54-81]()

## Key Components

### Container System

The Container is the central component for managing trace data. It handles efficient batch processing of traces and their associated metadata. Container objects can be enhanced with preprocesses that transform the trace data before it's used in an analysis.

```python
# Example of Container usage
ths = scared.traces.read_ths_from_ets_file('traces_file.ets')
container = scared.Container(ths)
```

Sources: [README.md:74-77]()

### Distinguishers

Distinguishers implement statistical methods to analyze the relationship between trace data and intermediate values in cryptographic operations. The framework includes various distinguisher types:

| Distinguisher Type | Description |
|--------------------|-------------|
| CPA | Correlation Power Analysis measures the linear correlation between the leakage model and the traces |
| DPA | Differential Power Analysis examines the difference in power consumption based on intermediate bit values |
| Template Attacks | Uses pre-characterized templates to match against observed traces |
| MIA | Mutual Information Analysis uses information-theoretic measures for analysis |
| Partitioned (ANOVA, NICV, SNR) | Partitions traces based on intermediate values and analyzes variance or information content |

Sources: [CHANGELOG.md:122-125](), [CHANGELOG.md:100-100]()

### Selection Functions

Selection functions extract intermediate values from cryptographic operations. They define how the cryptographic algorithm's internal states are targeted during an attack.

```python
# Example of a selection function definition
@scared.attack_selection_function
def first_add_key(plaintext, guesses):
    res = np.empty((plaintext.shape[0], len(guesses), plaintext.shape[1]), dtype='uint8')
    for i, guess in enumerate(guesses):
        res[:, i, :] = np.bitwise_xor(plaintext, guess)
    return res
```

The framework provides ready-to-use selection functions for common attacks on AES and DES implementations.

Sources: [README.md:59-65](), [CHANGELOG.md:130-130](), [CHANGELOG.md:94-94]()

### Preprocessing Capabilities

Preprocesses transform trace data before analysis to enhance signals or extract specific characteristics. The framework provides:

1. **First-Order Preprocesses**: Apply to individual trace points (square, center, standardize, FFT modulus)
2. **High-Order Preprocesses**: Combine multiple trace points for advanced attacks (difference, product, centered product)

Sources: [CHANGELOG.md:130-133]()

### Cryptographic Implementations

The framework includes implementations of common cryptographic algorithms:

1. **AES**: Full implementation with access to intermediate states, key schedule, and round functions
2. **DES**: Complete implementation including permutation functions, S-boxes, and round operations

These implementations are primarily used with selection functions to extract the intermediate values needed for attacks.

Sources: [CHANGELOG.md:94-94](), [CHANGELOG.md:130-130]()

### Analysis APIs

The framework provides specialized APIs for different analysis techniques:

1. **Attack Classes**: For key recovery using various distinguishers
2. **T-Test Analysis**: For leakage detection and vulnerability assessment
3. **Signal Processing**: Including synchronization APIs for trace alignment

```python
# Example of an attack setup
attack = scared.CPAAttack(
    selection_function=first_add_key,
    model=scared.HammingWeight(),
    discriminant=scared.maxabs)

# Run the attack
attack.run(container)
```

Sources: [README.md:67-80](), [CHANGELOG.md:124-124](), [CHANGELOG.md:67-69]()

## Version History and Development

The `scared` framework has been continuously improved since its initial 0.1.0 release in June 2019. Major features added over time include:

- Signal processing and synchronization (v0.8.0)
- Template attacks (v0.5.0)
- DES implementation (v0.6.0)
- T-test analysis (v0.3.0)
- Partitioned distinguishers (v0.3.0)

The framework supports Python 3.6, 3.7, 3.8, and 3.9, with binary builds available for Linux and macOS platforms.

Sources: [README.md:14-14](), [CHANGELOG.md:1-143](), [README.md:105-118]()

## Licensing

The `scared` framework is licensed under LGPL V3, primarily intended for non-commercial use by academics, students, and professionals learning side-channel analysis. Commercial licensing is available through eShard for industrial applications.

Sources: [README.md:95-99]()

---

# Page: Installation & Configuration

# Installation & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.gitattributes](.gitattributes)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document explains how to install and configure the `scared` side-channel analysis framework. It covers installation requirements, methods, and dependencies. For information about the architectural overview of the framework, see [Architecture](#3).

## System Requirements

The `scared` framework has the following system requirements:

- **Python Version**: 3.6.0 to 3.9.x
- **Operating System**: Platform independent

## Installation Methods

There are two main methods to install the `scared` framework:

### Installation Workflow

```mermaid
graph TB
    Start["Start"] --> CheckPython["Check Python Version (3.6-3.9)"]
    CheckPython --> InstallChoice{"Choose Installation Method"}
    
    InstallChoice -->|"Via pip (recommended)"| PipInstall["pip install scared"]
    InstallChoice -->|"From source"| CloneRepo["git clone repository"]
    
    CloneRepo --> RunSetup["python setup.py install"]
    
    PipInstall --> VerifyInstall["Verify installation: import scared"]
    RunSetup --> VerifyInstall
    
    VerifyInstall --> End["End"]
```

Sources: [setup.cfg:35-35](), [setup.py:28-31]()

### Method 1: Using pip

The simplest way to install `scared` is using pip:

```bash
pip install scared
```

This command will automatically install `scared` and all its dependencies.

### Method 2: Installing from Source

To install from source:

1. Clone the repository:
   ```bash
   git clone https://github.com/eshard/scared.git
   ```

2. Navigate to the cloned directory:
   ```bash
   cd scared
   ```

3. Install the package:
   ```bash
   python setup.py install
   ```

Sources: [setup.py:1-31]()

## Dependencies

The `scared` framework requires several dependencies that are critical for its functionality.

### Dependency Structure

```mermaid
graph TD
    subgraph "scared Framework Components"
        CORE["Core Functionality"]
        ANALYSIS["Analysis Capabilities"]
        PERFORMANCE["Performance Optimization"]
    end
    
    NUMPY["numpy"] --> CORE
    ESTRACES["estraces"] --> CORE
    SCIPY["scipy"] --> ANALYSIS
    NUMBA["numba"] --> PERFORMANCE
    PSUTIL["psutil"] --> PERFORMANCE
    
    CORE --> SCARED["scared Framework"]
    ANALYSIS --> SCARED
    PERFORMANCE --> SCARED
```

### Core Dependencies

| Dependency | Purpose |
|------------|---------|
| `numpy`    | Provides numerical computation capabilities for array handling and mathematical operations |
| `estraces` | Handles trace data for side-channel analysis |
| `psutil`   | Manages system resources and monitoring |
| `numba`    | Accelerates computations through just-in-time compilation |
| `scipy`    | Provides scientific computing algorithms and statistical functions |

Sources: [setup.cfg:36-40]()

### Development Dependencies

These dependencies are only required for development and testing:

- `pytest` - For running the test suite
- `pycrypto` - Cryptographic algorithms for testing
- `pydocstyle<4` - Documentation style checking
- `flake8` - Code linting
- `pep8-naming` - Checking naming conventions
- `flake8-docstrings` - Linting documentation strings

Sources: [setup.cfg:42-48]()

## Verifying Installation

To verify that `scared` has been installed correctly, run the following in a Python interpreter:

```python
import scared
print(scared.__version__)
```

If no errors occur and a version number is displayed, the installation was successful.

## Configuration

The `scared` framework has minimal configuration requirements. Most functionality works without additional configuration after installation.

### Python Environment Configuration

For optimal performance, it's recommended to use a dedicated Python environment:

```mermaid
graph TD
    PY["Python 3.6-3.9"] --> VENV["Create Virtual Environment"]
    VENV --> ACTIVATE["Activate Environment"]
    ACTIVATE --> INSTALL["Install scared"]
    INSTALL --> CONFIGURE["Import and Use scared"]
```

### Using with Jupyter

`scared` is designed to work well with Jupyter notebooks, which is useful for interactive analysis:

```python
# In Jupyter notebook
import scared
# Now you can use scared's analysis capabilities
```

Sources: [setup.cfg:19-21]()

## Library Metadata

The `scared` framework is maintained by eshard and is released under the GNU Lesser General Public License v3 (LGPLv3).

| Metadata | Value |
|----------|-------|
| Name | scared |
| Description | Side-channel analysis framework |
| Author | eshard |
| License | GNU Lesser General Public License v3 (LGPLv3) |
| Documentation | https://eshard.gitlab.io/scared |

Sources: [setup.cfg:1-29]()

## Troubleshooting

### Common Installation Issues

1. **Python Version Compatibility**
   - Error: If you see errors about Python version incompatibility
   - Solution: Ensure you're using Python 3.6 to 3.9

2. **Dependency Conflicts**
   - Error: Conflicts with existing packages
   - Solution: Consider using a virtual environment to isolate the installation

3. **Build Errors on Installation from Source**
   - Error: Compilation errors during installation
   - Solution: Ensure you have appropriate development tools installed for your platform

Sources: [setup.cfg:35-35](), [setup.cfg:42-48]()

---

# Page: Architecture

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

# Page: Core Components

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

# Page: Container System

# Container System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/__init__.py](scared/__init__.py)
- [scared/container.py](scared/container.py)
- [tests/test_container.py](tests/test_container.py)

</details>



## Purpose and Scope

The Container System is a core component of the scared framework that manages trace data and provides efficient batch processing capabilities. It serves as a wrapper around trace data, allowing for flexible preprocessing and frame selection during side-channel analysis. This document covers the Container class, its relationship with trace data, batch processing functionality, and customization options.

For information about preprocessing capabilities, see [Preprocessing](#4.4).

## Container in the Framework Architecture

The Container class sits at the center of the scared framework's data processing workflow, managing trace data that will be analyzed by various attack techniques.

```mermaid
graph TD
    subgraph "Data Flow"
        TraceData["TraceHeaderSet"] --> Container
        Container --> BatchProcessing["Batch Processing"]
        Container --> |"applies"| Preprocesses
        Container --> |"applies"| FrameSelection["Frame Selection"]
        BatchProcessing --> Attacks
        BatchProcessing --> TTest["T-Test Analysis"]
    end

    subgraph "Container System Components"
        Container --> TracesBatchIterable["_TracesBatchIterable"]
        TracesBatchIterable --> TracesBatchWrapper["_TracesBatchWrapper"]
        TracesBatchWrapper --> |"provides"| ProcessedSamples["Processed Samples"]
        TracesBatchWrapper --> |"provides"| Metadatas
    end

    style Container stroke-width:2px
    style BatchProcessing stroke-width:2px
```

Sources: [scared/container.py:59-192](), [scared/__init__.py:37-38]()

## Container Class Architecture

The Container class wraps a TraceHeaderSet and provides functionality for batch processing, frame selection, and preprocessing of trace data.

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
    
    class _TracesBatchIterable {
        -_ths: TraceHeaderSet
        -_slices: list
        +__iter__()
        +__getitem__(key)
        +__len__()
    }
    
    class _TracesBatchWrapper {
        +ths: TraceHeaderSet
        +frame
        +preprocesses: list
        +samples()
        +metadatas()
        +__len__()
    }
    
    Container --> _TracesBatchIterable : creates
    _TracesBatchIterable --> _TracesBatchWrapper : yields
```

Sources: [scared/container.py:59-192](), [scared/container.py:193-213](), [scared/container.py:215-237]()

## Container Class

The Container class is the main entry point for managing trace data for side-channel analysis. It wraps a TraceHeaderSet object, providing efficient batch processing capabilities while allowing frame selection and preprocessing.

### Initialization

The Container is initialized with a TraceHeaderSet object, and optionally with a frame and list of preprocesses:

```python
container = scared.Container(ths, frame=None, preprocesses=[])
```

Where:
- `ths`: A TraceHeaderSet object containing the traces to analyze
- `frame`: Optional selection of points in the trace (slice, integer, array, etc.)
- `preprocesses`: Optional list of preprocessing functions to apply to traces

Sources: [scared/container.py:76-92]()

### Key Properties

| Property | Description |
|----------|-------------|
| `trace_size` | The effective size of traces after applying frame and preprocesses |
| `batch_size` | The default batch size used when iterating through traces |
| `preprocesses` | List of preprocessing functions to apply to traces |
| `frame` | Selection of points in the trace to analyze |

Sources: [scared/container.py:93-102](), [scared/container.py:146-149]()

### Batch Processing

The core functionality of the Container is to provide efficient batch processing of traces:

```python
for batch in container.batches(batch_size=1000):
    # Process batch.samples and batch.metadatas
    pass
```

The `batches()` method returns an iterable that yields `_TracesBatchWrapper` objects containing preprocessed samples and associated metadata for each batch.

Sources: [scared/container.py:151-171]()

## Batch Size Management

The Container system includes functionality to manage batch sizes efficiently, balancing memory usage with processing efficiency.

### Default Batch Sizing

By default, the batch size is determined based on the trace length according to this mapping:

```python
[(0, 25000), (1001, 5000), (5001, 2500), (10001, 1000), (50001, 250), (100001, 100)]
```

This means that:
- Traces with lengths 0-1000 use batch size 25000
- Traces with lengths 1001-5000 use batch size 5000
- Traces with lengths 5001-10000 use batch size 2500
- And so on...

Sources: [scared/container.py:5](), [scared/container.py:119-145]()

### Custom Batch Sizing

The global batch size behavior can be customized using the `set_batch_size` function:

```python
# Set a fixed batch size for all trace lengths
scared.set_batch_size(1000)

# Set batch size based on trace length
scared.set_batch_size([(0, 1000), (5000, 500), (10000, 100)])

# Set batch size based on memory usage (in MB)
scared.set_batch_size(0.5)  # Approximately 0.5 MB per batch

# Restore default batch sizes
scared.set_batch_size()
```

Sources: [scared/container.py:8-48](), [scared/container.py:74]()

## Internal Classes

The Container system includes two internal classes that implement the batch processing functionality:

### _TracesBatchWrapper

This class wraps a subset of traces and provides:
- `samples`: Property that returns the preprocessed samples for the batch
- `metadatas`: Property that returns the metadata for the batch
- Length information via `__len__`

When the `samples` property is accessed, it applies the frame selection and all preprocesses in sequence.

Sources: [scared/container.py:193-213]()

### _TracesBatchIterable

This class creates an iterable of batches from a TraceHeaderSet, handling:
- Division of traces into slices of specified batch size
- Iteration through these slices
- Creation of _TracesBatchWrapper objects for each slice

Sources: [scared/container.py:215-237]()

## Usage Workflow

A typical workflow using the Container system involves these steps:

```mermaid
flowchart TD
    A["Load Traces into TraceHeaderSet"] --> B["Create Container with TraceHeaderSet"]
    B --> C["Optional: Add Frame Selection"]
    B --> D["Optional: Add Preprocesses"]
    C --> E["Iterate Through Batches"]
    D --> E
    E --> F["Process Each Batch in Analysis"]
    
    subgraph "Container System"
        B
        C
        D
        E
    end
```

Sources: [scared/container.py:59-192](), [tests/test_container.py:55-64]()

## Container System in Analysis Context

The Container plays a central role in side-channel analysis as it connects trace data to various analysis techniques:

```mermaid
graph TD
    subgraph "Input Data"
        THSet["TraceHeaderSet"]
    end
    
    subgraph "Container System"
        Container --> |"creates"| Batches["Trace Batches"]
        Container --> |"applies"| Frame["Frame Selection"]
        Container --> |"applies"| Preprocesses
    end
    
    subgraph "Analysis"
        Attacks["Attack Classes"]
        TTest["T-Test Analysis"]
    end
    
    THSet --> Container
    Batches --> Attacks
    Batches --> TTest
```

Sources: [scared/__init__.py:17-26](), [scared/__init__.py:38]()

## Memory Management

The Container system is designed to efficiently handle large trace datasets by processing them in batches, avoiding loading all traces into memory at once. The batch size is automatically adjusted based on the trace length to optimize memory usage and performance.

The internal computation in `_compute_batch_size` method determines an appropriate batch size based on:
1. The raw trace length
2. The effect of frame selection
3. The effect of preprocessing
4. The datatype of the trace samples

Sources: [scared/container.py:119-145](), [tests/test_container.py:95-116]()

## Performance Considerations

The Container includes optimizations for working with large trace datasets:

1. **Batch size calculation**: Automatically adjusts based on trace size to maintain reasonable memory usage
2. **Lazy processing**: Preprocesses are only applied when trace data is actually accessed
3. **Efficient slicing**: Creates views of the underlying trace data rather than copies where possible
4. **On-demand trace size calculation**: Calculates effective trace size only when needed

Sources: [scared/container.py:93-102](), [tests/test_container.py:265-296]()

---

# Page: Distinguishers

# Distinguishers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/distinguishers/base.py](scared/distinguishers/base.py)
- [scared/distinguishers/partitioned.py](scared/distinguishers/partitioned.py)
- [tests/distinguishers/test_distinguishers.py](tests/distinguishers/test_distinguishers.py)
- [tests/distinguishers/test_partitioned_distinguishers.py](tests/distinguishers/test_partitioned_distinguishers.py)

</details>



## Purpose and Scope

This document explains the distinguisher system in the scared framework, which provides statistical methods for analyzing power traces in side-channel attacks. Distinguishers are core components that evaluate the relationship between measured traces and intermediate values from cryptographic operations, allowing for key recovery or leakage assessment. 

For more detailed information about specific types of distinguishers, see:
- [CPA and DPA Distinguishers](#4.2.1)
- [Partitioned Distinguishers](#4.2.2)
- [Template Attacks](#4.2.3)
- [MIA Distinguishers](#4.2.4)

## Overview of Distinguishers

In side-channel analysis, distinguishers are statistical methods that identify correlations between physical measurements (like power traces) and predicted data-dependent values. They effectively "distinguish" the correct key hypothesis from incorrect ones by evaluating how well each matches the observed leakage.

```mermaid
flowchart TD
    subgraph "Input"
        T["Traces<br>Physical measurements"]
        D["Data<br>Intermediate values"]
    end
    
    subgraph "Distinguisher"
        UP["update()"] --> ST["Internal State"]
        ST --> CM["compute()"]
        CM --> R["Results"]
    end
    
    T --> UP
    D --> UP
    
    subgraph "Output"
        R --> A["Statistical scores<br>Higher score = better match"]
    end
```

**Distinguisher Operation Flow**

Sources: [scared/distinguishers/base.py:13-100]()

## Distinguisher Class Hierarchy

The scared framework implements distinguishers through a flexible class hierarchy that allows for different statistical approaches while maintaining a consistent interface.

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
    
    class _StandaloneDistinguisher {
        -__init__(precision)
    }
    
    class Distinguisher {
        <<abstract>>
    }
    
    class PartitionedDistinguisherMixin {
        <<abstract>>
        -sum
        -sum_square
        -counters
        #_accumulate(traces, data)
    }
    
    class DPADistinguisher {
        -accumulator_traces
        -accumulator_ones
    }
    
    class CPADistinguisher {
        -ex, ex2, exy, ey, ey2
    }
    
    class PartitionedDistinguisher {
        <<abstract>>
    }
    
    class ANOVADistinguisher {
        #_compute_metric()
    }
    
    class NICVDistinguisher {
        #_compute_metric()
    }
    
    class SNRDistinguisher {
        #_compute_metric()
    }
    
    DistinguisherMixin <|-- PartitionedDistinguisherMixin
    _StandaloneDistinguisher <|-- Distinguisher
    DistinguisherMixin <|-- Distinguisher
    
    PartitionedDistinguisherMixin <|-- ANOVADistinguisher
    PartitionedDistinguisherMixin <|-- NICVDistinguisher
    PartitionedDistinguisherMixin <|-- SNRDistinguisher
    
    Distinguisher <|-- DPADistinguisher
    Distinguisher <|-- CPADistinguisher
    Distinguisher <|-- PartitionedDistinguisher
    
    PartitionedDistinguisher <|-- ANOVADistinguisher
    PartitionedDistinguisher <|-- NICVDistinguisher
    PartitionedDistinguisher <|-- SNRDistinguisher
```

**Distinguisher Class Hierarchy**

Sources: [scared/distinguishers/base.py:13-129](), [scared/distinguishers/partitioned.py:64-170]()

## Distinguisher Interface

All distinguishers in the scared framework implement a common interface defined by the `DistinguisherMixin` abstract class.

### Core Methods

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `update(traces, data)` | Updates the distinguisher state with new traces and data | `traces`: numpy.ndarray with shape (n, trace_length)<br>`data`: numpy.ndarray with shape (n, data_dimensions) | None |
| `compute()` | Computes the statistical results based on the current state | None | numpy.ndarray with statistical scores |

### Implementation Requirements

To implement a custom distinguisher, you must override these abstract methods:

| Method | Purpose |
|--------|---------|
| `_initialize(traces, data)` | Set up initial state (called on first update) |
| `_update(traces, data)` | Implement distinguisher-specific update logic |
| `_compute()` | Implement distinguisher-specific computation logic |
| `_distinguisher_str` | Return a string identifier for the distinguisher |

Sources: [scared/distinguishers/base.py:13-110]()

## Memory Management

Distinguishers include memory management features to prevent out-of-memory errors when processing large trace sets.

```mermaid
flowchart TD
    U["update()"] --> CI["Check if initialized"]
    CI -->|"Yes"| CM["Check memory requirements"]
    CI -->|"No"| I["Initialize state<br>_initialize()"]
    I --> CM
    CM -->|"Sufficient memory"| UP["Update state<br>_update()"]
    CM -->|"Insufficient memory"| ERR["Raise DistinguisherError"]
```

**Memory Management Flow**

Sources: [scared/distinguishers/base.py:29-56](), [scared/distinguishers/base.py:81-92]()

## Distinguisher Categories

The framework provides two main categories of distinguishers:

### 1. Standard Distinguishers

These directly analyze the relationship between traces and intermediate values:

- **CPA (Correlation Power Analysis)**: Measures Pearson correlation between traces and hypothetical power consumption
- **DPA (Differential Power Analysis)**: Analyzes difference between trace groups based on bit values

### 2. Partitioned Distinguishers

These partition traces according to intermediate data values, then analyze statistical properties between partitions:

```mermaid
flowchart TD
    T["Traces"] --> P["Partition by data values"]
    P --> P1["Partition 1"]
    P --> P2["Partition 2"]
    P --> P3["..."]
    P --> PN["Partition N"]
    
    P1 --> S["Statistical analysis<br>between partitions"]
    P2 --> S
    P3 --> S
    PN --> S
    
    S --> R["Results"]
```

**Partitioned Distinguisher Operation**

The framework provides these partitioned distinguishers:
- **ANOVA**: Uses F-test to measure variation between/within partitions
- **NICV**: Measures normalized inter-class variance
- **SNR**: Computes signal-to-noise ratio between partitions

Sources: [scared/distinguishers/partitioned.py:64-245]()

## Using Distinguishers

Distinguishers can be used either:
1. Directly as standalone components
2. As part of an analysis class

### Standalone Usage Example

```python
# Create a distinguisher
distinguisher = scared.CPADistinguisher(precision="float32")

# Update with trace batches
for traces_batch, data_batch in trace_data_generator:
    distinguisher.update(traces=traces_batch, data=data_batch)

# Get results
results = distinguisher.compute()
```

### Precision Control

All distinguishers accept a `precision` parameter that controls numerical precision:

```python
# Default is float32
distinguisher = scared.ANOVADistinguisher()

# Can use higher precision if needed
distinguisher = scared.ANOVADistinguisher(precision="float64")
```

## Partitioned Distinguisher Configuration

Partitioned distinguishers require setting up partitions for grouping intermediate values:

```python
# Default: Automatically determines partitions
distinguisher = scared.SNRDistinguisher()

# Manual specification: values 0, 2, 4, 6, 8
distinguisher = scared.SNRDistinguisher(partitions=range(0, 10, 2))

# Custom array of partition values
distinguisher = scared.SNRDistinguisher(partitions=np.array([0, 1, 2, 4, 8, 16]))
```

Sources: [scared/distinguishers/partitioned.py:152-166]()

## Optimization Features

The framework provides several optimizations for efficient analysis:

1. **Batch Processing**: Process traces in manageable chunks
2. **Incremental Updates**: Add new trace data without reprocessing
3. **Automatic Method Selection**: For partitioned distinguishers, automatically selects optimal calculation method based on partition count
4. **Memory Usage Estimation**: Prevents out-of-memory errors by estimating requirements beforehand

Sources: [scared/distinguishers/base.py:81-95](), [scared/distinguishers/partitioned.py:111-126]()

---

# Page: CPA and DPA Distinguishers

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

# Page: Partitioned Distinguishers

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

# Page: Template Attacks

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

# Page: MIA Distinguishers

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

# Page: Selection Functions

# Selection Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/aes/selection_functions/encrypt.py](scared/aes/selection_functions/encrypt.py)
- [scared/selection_functions/__init__.py](scared/selection_functions/__init__.py)
- [scared/selection_functions/base.py](scared/selection_functions/base.py)
- [tests/test_aes_selection_functions.py](tests/test_aes_selection_functions.py)
- [tests/test_selection_function.py](tests/test_selection_function.py)

</details>



## Introduction

Selection functions are a core component of the scared framework that extract and compute intermediate values during cryptographic operations. These functions play a crucial role in side-channel attacks by calculating the hypothetical internal values that may be leaking through power consumption or electromagnetic emissions.

Within the scared architecture, selection functions bridge the gap between input data (plaintext/ciphertext) and the statistical distinguishers that analyze power traces to recover keys. This document explains how selection functions are implemented, how to use built-in functions, and how to create custom ones.

For information about the attack analysis framework that uses these selection functions, see [Analysis Framework](#4.5).

Sources: [scared/selection_functions/base.py:13-23]()

## Selection Function Architecture

```mermaid
classDiagram
    class SelectionFunction {
        -_function
        -words
        -_base_kwargs
        +__call__(**kwargs)
        +_set_words(words)
    }
    
    class _AttackSelectionFunction {
        -guesses
        -expected_key_function
        +compute_expected_key(**kwargs)
    }
    
    class _AttackSelectionFunctionWrapped {
        -target_tag
        -key_tag
        -target_name
        -key_name
    }
    
    SelectionFunction <|-- _AttackSelectionFunction
    _AttackSelectionFunction <|-- _AttackSelectionFunctionWrapped
    
    class "AES Selection Functions" {
        FirstAddRoundKey
        LastAddRoundKey
        FirstSubBytes
        LastSubBytes
        DeltaRLastRounds
    }
    
    _AttackSelectionFunctionWrapped <-- "AES Selection Functions"
```

The selection function system is built around a hierarchy of classes that provide increasingly specialized behavior. The base `SelectionFunction` is extended with attack-specific capabilities and then further specialized for specific algorithms like AES.

Sources: [scared/selection_functions/base.py:13-182](), [scared/aes/selection_functions/encrypt.py:39-149]()

## Core Selection Function Classes

### SelectionFunction Base Class

The `SelectionFunction` class serves as the foundation for all selection functions in the scared framework. It is a callable class that wraps a user-provided function and provides validation and consistent behavior.

Key attributes and methods:
- `_function`: The wrapped callable that computes intermediate values
- `words`: Optional parameter to select specific output bytes/words
- `__call__`: Executes the function with metadata and validates output

When called, a selection function validates input parameters, calls the wrapped function, and ensures the output shape is consistent with expectations. It also handles word selection if specified.

Sources: [scared/selection_functions/base.py:13-73]()

### AttackSelectionFunction

The `_AttackSelectionFunction` extends the base class with attack-specific functionality:
- `guesses`: Array of values to try as key hypotheses
- `expected_key_function`: Optional function to compute the correct key for reference
- `compute_expected_key`: Method to calculate the expected key given the actual key

This class is particularly important for side-channel attacks that need to test multiple key hypotheses.

Sources: [scared/selection_functions/base.py:76-113]()

## Selection Function Data Flow

```mermaid
flowchart LR
    subgraph "Input Data"
        Plain["Plaintext/Ciphertext"]
        Guesses["Key Guesses"]
    end

    subgraph "Selection Function"
        Function["_function"]
        Validation["Parameter\nValidation"]
        WordSelect["Word\nSelection"]
    end

    subgraph "Output"
        Values["Intermediate\nValues"]
    end

    Plain --> Validation
    Guesses --> Validation
    Validation --> Function
    Function --> WordSelect
    WordSelect --> Values

    style Plain stroke-width:2px
    style Guesses stroke-width:2px
    style Values stroke-width:2px
```

The diagram illustrates how data flows through a selection function. Input data (plaintext/ciphertext) along with key guesses undergo parameter validation before being processed by the wrapped function. The resulting intermediate values may be further filtered through word selection before being returned.

Sources: [scared/selection_functions/base.py:42-59]()

## Selection Function Decorators

The framework provides several decorator functions to simplify the creation of selection functions:

1. `selection_function`: Creates a general selection function
   ```python
   @scared.selection_function(words=slice(0, 4))
   def my_function(plaintext):
       # Compute intermediate values
       return values
   ```

2. `attack_selection_function`: Creates a function suitable for attacks with key guesses
   ```python
   @scared.attack_selection_function(guesses=range(256), words=[0, 1, 2])
   def my_attack_function(plaintext, guesses):
       # Compute intermediate values for each guess
       return values
   ```

3. `reverse_selection_function`: Creates a function for reverse/decryption operations

These decorators handle the creation and configuration of the appropriate selection function class, making it easier for users to focus on the computation logic.

Sources: [scared/selection_functions/base.py:126-163]()

## Working with Words and Guesses

### Words Selection

The `words` parameter allows selecting specific bytes or words from the computation results:

- Integer: Select a single byte/word
- Slice: Select a range of bytes/words
- List/Array: Select specific bytes/words
- Ellipsis (`...`): Select all bytes/words (default)

This capability is useful when targeting specific parts of the state in cryptographic algorithms.

Sources: [scared/selection_functions/base.py:31-40](), [scared/selection_functions/base.py:54-58]()

### Guesses Configuration

For attack selection functions, the `guesses` parameter specifies the key hypotheses to test:

- Default: `range(256)` for byte-level attacks
- Can be customized with specific values of interest
- Accepts numpy arrays or range objects

The selection function will compute intermediate values for each guess, allowing the attack to identify the correct key based on correlation with power traces.

Sources: [scared/selection_functions/base.py:80-84](), [scared/selection_functions/base.py:137-147]()

## Built-in Selection Functions

The scared framework provides ready-to-use selection functions for common cryptographic algorithms, particularly AES.

### AES Encryption Selection Functions

| Class | Description | Target Operation |
|-------|-------------|-----------------|
| `FirstAddRoundKey` | First round key addition | `plaintext ⊕ round_key[0]` |
| `LastAddRoundKey` | Last round key addition | `ciphertext ⊕ round_key[10]` |
| `FirstSubBytes` | First round S-box substitution | `SubBytes(plaintext ⊕ round_key[0])` |
| `LastSubBytes` | Last round S-box substitution | `InvSubBytes(ciphertext ⊕ round_key[10])` |
| `DeltaRLastRounds` | Differential between last two rounds | See implementation |

Each of these classes creates a selection function targeting a specific operation in the AES algorithm. They accept parameters for customization:
- `guesses`: Key hypotheses to test (default: all 256 byte values)
- `words`: Which state bytes to extract
- `plaintext_tag`/`ciphertext_tag`: Metadata keys for input data
- `key_tag`: Metadata key for the actual key (for expected key computation)

Sources: [scared/aes/selection_functions/encrypt.py:39-149]()

### Selection Function Output Shape

The output of a selection function has the shape `(num_traces, num_guesses, num_selected_words)`:
- `num_traces`: Number of input traces/samples
- `num_guesses`: Number of key hypotheses being tested
- `num_selected_words`: Number of selected state bytes/words

This structure allows the attack to efficiently compute correlations between each guess's predicted values and the power measurements.

Sources: [scared/selection_functions/base.py:51-53]()

## Creating Custom Selection Functions

To create a custom selection function, you need to:

1. Define a function that computes intermediate values:
   ```python
   def custom_computation(data, guesses):
       result = np.empty((len(guesses), data.shape[0], data.shape[1]), dtype='uint8')
       for i, guess in enumerate(guesses):
           # Compute intermediate values for each guess
           result[i] = ...
       return result.swapaxes(0, 1)  # Ensure correct shape
   ```

2. Apply the appropriate decorator:
   ```python
   @scared.attack_selection_function(words=[0, 1, 2])
   def custom_selection_function(plaintext, guesses):
       return custom_computation(plaintext, guesses)
   ```

Key considerations:
- Ensure the output has shape `(num_guesses, num_traces, state_size)` before swapping axes
- After the swap, the shape should be `(num_traces, num_guesses, state_size)`
- The first dimension must match the number of input traces

Sources: [scared/selection_functions/base.py:51-53](), [scared/aes/selection_functions/encrypt.py:6-28]()

## Integration with Attack Framework

```mermaid
flowchart TD
    subgraph "Attack Setup"
        Container["Container\n(Trace Data)"]
        SF["Selection Function"]
        Attack["Attack Class"]
    end

    subgraph "Selection Function Operation"
        Metadata["Trace Metadata\n(plaintext/ciphertext)"]
        Guesses["Key Guesses"]
        Compute["Compute\nIntermediate Values"]
    end

    subgraph "Attack Operation"
        IV["Intermediate Values"]
        Distinguisher["Distinguisher\n(CPA, DPA, etc.)"]
        Results["Key Recovery\nResults"]
    end

    Container --> Attack
    SF --> Attack
    
    Attack --> Metadata
    Attack --> Guesses
    Metadata --> Compute
    Guesses --> Compute
    
    Compute --> IV
    IV --> Distinguisher
    Container --> Distinguisher
    Distinguisher --> Results
```

Selection functions are a critical component in the attack workflow:

1. An attack is configured with a selection function that determines which intermediate values to target
2. The attack passes trace metadata (plaintext/ciphertext) to the selection function
3. The selection function computes intermediate values for all key guesses
4. These values are fed to a distinguisher along with the power traces
5. The distinguisher computes correlations to identify the correct key

This integration enables the core functionality of side-channel attacks: linking observable physical measurements to internal cryptographic operations.

Sources: [scared/selection_functions/base.py:76-113]()

## Common Usage Patterns

### Basic Attack Setup

```python
# Create a selection function targeting AES first round S-box
sf = scared.aes.selection_functions.encrypt.FirstSubBytes(words=0)

# Create an attack using the selection function
attack = scared.CPAAttack(
    selection_function=sf,
    model=scared.HammingWeight(),
    discriminant=scared.maxabs
)

# Run the attack on trace data
attack.run(container)
```

### Computing Expected Keys

Selection functions with an expected key function can compute the correct key value for verification:

```python
sf = scared.aes.selection_functions.encrypt.FirstAddRoundKey()
expected_key = sf.compute_expected_key(key=master_key)
```

This is useful for validating attack results against a known key.

Sources: [scared/selection_functions/base.py:90-101](), [tests/test_selection_function.py:78-98]()

## Conclusion

Selection functions are a versatile and powerful component of the scared framework that bridge cryptographic operations and side-channel analysis. They provide both ready-to-use implementations for common scenarios and a flexible API for creating custom functions.

Understanding selection functions is essential for effectively using the scared framework to perform side-channel attacks and evaluate the security of cryptographic implementations.

---

# Page: Preprocessing

# Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/preprocesses/__init__.py](scared/preprocesses/__init__.py)
- [scared/preprocesses/first_order.py](scared/preprocesses/first_order.py)
- [scared/preprocesses/high_order/__init__.py](scared/preprocesses/high_order/__init__.py)
- [tests/preprocesses/__init__.py](tests/preprocesses/__init__.py)
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py](tests/preprocesses/test_preprocesses_absolute_difference_combination.py)
- [tests/preprocesses/test_preprocesses_centered_product.py](tests/preprocesses/test_preprocesses_centered_product.py)
- [tests/preprocesses/test_preprocesses_difference_combination.py](tests/preprocesses/test_preprocesses_difference_combination.py)
- [tests/preprocesses/test_preprocesses_product_combination.py](tests/preprocesses/test_preprocesses_product_combination.py)
- [tests/preprocesses/test_preprocesses_simple.py](tests/preprocesses/test_preprocesses_simple.py)

</details>



The preprocessing system in the `scared` framework provides a comprehensive set of tools for transforming and manipulating trace data used in side-channel analysis. This page documents the architecture and functionalities of the preprocessing components, which enable signal conditioning, feature extraction, and higher-order analysis of power traces.

For information about applying preprocesses to trace data through the Container system, see [Container System](#4.1).

```mermaid
graph TD
    subgraph "Preprocessing Architecture"
        Preprocess["Preprocess Base Class"]
        PreprocessDecorator["@preprocess decorator"]
        
        subgraph "First-Order Preprocesses"
            Square["square()"]
            Center["center()"]
            Standardize["standardize()"]
            FFTModulus["fft_modulus()"]
            SerializeBit["serialize_bit()"]
            ToPower["ToPower"]
            CenterOn["CenterOn"]
            StandardizeOn["StandardizeOn"]
        end
        
        subgraph "High-Order Preprocesses"
            Product["Product"]
            Difference["Difference"]
            AbsDifference["AbsoluteDifference"]
            CenteredProduct["CenteredProduct"]
            TimeFreq["Time-Frequency\n(Xcorr, WindowFFT, etc.)"]
        end
        
        Container["Container"]
    end
    
    Preprocess --> |"extends"| First-Order
    Preprocess --> |"extends"| High-Order
    PreprocessDecorator --> |"decorates"| First-Order
    Container --> |"applies"| Preprocess
    
    classDef nodeStyle fill:#fff,stroke:#000,stroke-width:1px;
    class Container,Preprocess,PreprocessDecorator,First-Order,High-Order nodeStyle;
```

Sources: 
- [scared/preprocesses/__init__.py:1-3]()
- [scared/preprocesses/first_order.py:1-149]()
- [scared/preprocesses/high_order/__init__.py:1-3]()

## 1. Preprocessing Architecture

The preprocessing system is built around a core interface called `Preprocess` which standardizes how trace transformations are applied. Preprocesses can be used independently or within the `Container` system to transform trace data before analysis.

```mermaid
classDiagram
    class Preprocess {
        <<interface>>
        +__call__(traces: ndarray) ndarray
    }
    
    class Container {
        -preprocesses: list
        +apply_preprocesses(traces: ndarray) ndarray
    }
    
    class FirstOrderPreprocess {
        +__call__(traces: ndarray) ndarray
    }
    
    class HighOrderPreprocess {
        +frame_1: slice|int
        +frame_2: slice|int
        +mode: str
        +distance: int
        +__call__(traces: ndarray) ndarray
    }
    
    Preprocess <|-- FirstOrderPreprocess
    Preprocess <|-- HighOrderPreprocess
    Container o-- Preprocess
```

Sources:
- [scared/preprocesses/_base.py]() (inferred from imports)
- [scared/preprocesses/first_order.py:1-2]()

### 1.1 Types of Preprocesses

The framework provides two main categories of preprocesses:

1. **First-Order Preprocesses**: These operate directly on trace values on a point-by-point basis, such as centering, standardizing, or computing the square of each sample.

2. **High-Order Preprocesses**: These operate on combinations of points within traces, enabling operations like computing differences or products between different sections of traces.

## 2. First-Order Preprocesses

First-order preprocesses apply transformations directly to trace samples. These are useful for basic signal conditioning, normalization, and feature enhancement.

| Preprocess | Description | Function Signature |
|------------|-------------|-------------------|
| `square` | Computes the square of each trace sample | `square(traces)` |
| `center` | Centers traces around their mean | `center(traces)` |
| `standardize` | Centers and divides by standard deviation | `standardize(traces)` |
| `fft_modulus` | Computes modulus of FFT of traces | `fft_modulus(traces)` |
| `serialize_bit` | Serializes bits from byte traces | `serialize_bit(traces)` |

Sources:
- [scared/preprocesses/first_order.py:14-85]()

### 2.1 Creating Centered and Standardized Traces

The framework provides classes for more advanced centering and standardization:

- `CenterOn`: Centers traces around a provided mean or computes the mean if not provided
- `StandardizeOn`: Centers and standardizes traces with optional provided mean and standard deviation

```python
# Centering on a precomputed mean
my_mean = np.mean(reference_traces, axis=0)
center_preprocess = CenterOn(mean=my_mean)
centered_traces = center_preprocess(traces)

# Standardizing with precomputed statistics
std_preprocess = StandardizeOn(mean=my_mean, std=my_std, precision='float64')
standardized_traces = std_preprocess(traces)
```

Sources:
- [scared/preprocesses/first_order.py:88-148]()

### 2.2 Other First-Order Transformations

- `ToPower`: Raises trace samples to a specified power, useful for emphasizing certain features

```python
# Squaring traces (equivalent to square function)
power_preprocess = ToPower(power=2)
squared_traces = power_preprocess(traces)

# Taking the square root
sqrt_preprocess = ToPower(power=0.5)
sqrt_traces = sqrt_preprocess(traces)
```

Sources:
- [scared/preprocesses/first_order.py:140-148]()

## 3. High-Order Preprocesses

High-order preprocesses enable the analysis of relationships between different points in traces, which is essential for higher-order side-channel attacks. These preprocesses combine trace points to create new representations that can reveal leakages not visible in the raw traces.

```mermaid
graph LR
    subgraph "High-Order Preprocessing"
        Traces["Trace Data"]
        
        subgraph "Operation Modes"
            PointToPoint["Point-to-Point Mode"]
            TwoFrames["Two Frames Mode"]
            FrameDistance["Frame with Distance Mode"]
        end
        
        subgraph "Transformations"
            Diff["Difference"]
            AbsDiff["AbsoluteDifference"]
            Prod["Product"]
            CentProd["CenteredProduct"]
        end
        
        Result["Transformed Traces"]
    end
    
    Traces --> OperationMode
    OperationMode --> Transformation
    Transformation --> Result
    
    classDef nodeStyle fill:#fff,stroke:#000,stroke-width:1px;
    class Traces,OperationMode,Transformation,Result nodeStyle;
```

Sources:
- [scared/preprocesses/high_order/__init__.py:1-2]()
- [tests/preprocesses/test_preprocesses_difference_combination.py]()
- [tests/preprocesses/test_preprocesses_product_combination.py]()
- [tests/preprocesses/test_preprocesses_centered_product_combination.py]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py]()

### 3.1 Standard High-Order Preprocesses

The framework provides several standard high-order preprocesses:

| Preprocess | Description |
|------------|-------------|
| `Difference` | Computes differences between trace points or frames |
| `AbsoluteDifference` | Computes absolute value of differences |
| `Product` | Computes products between trace points or frames |
| `CenteredProduct` | Computes products of centered trace points or frames |

Each of these preprocesses can operate in different modes depending on the provided parameters:

1. **Two Frames Mode**: Computes the operation between each point in a frame with all points in another frame
2. **Same Mode**: Computes the operation between corresponding points in two frames of equal length
3. **Frame with Distance Mode**: Computes the operation between each point in a frame and the point at a specified distance

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:28-120]()
- [tests/preprocesses/test_preprocesses_product_combination.py:28-120]()
- [tests/preprocesses/test_preprocesses_centered_product_combination.py:28-137]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:28-120]()

### 3.2 Usage Examples

```python
# Using Difference in two frames mode
diff_preprocess = Difference(frame_1=slice(0, 50))
diff_traces = diff_preprocess(traces)  # Computes differences between points in first 50 samples

# Using AbsoluteDifference in same mode
abs_diff = AbsoluteDifference(frame_1=slice(0, 50), frame_2=slice(50, 100), mode='same')
abs_diff_traces = abs_diff(traces)  # Absolute difference between corresponding points

# Using Product with distance
prod = Product(frame_1=slice(0, 50), distance=5)
prod_traces = prod(traces)  # Product of each point with point 5 samples away
```

### 3.3 Time-Frequency Domain Preprocesses

The framework also includes specialized preprocesses for time-frequency domain analysis:

- `Xcorr`: Cross-correlation computation
- `WindowFFT`: Windowed Fast Fourier Transform
- `WindowFHT`: Windowed Fast Hadamard Transform
- `MaxCorr`: Maximum correlation
- `ConcatFFT`: Concatenated FFT
- `ConcatFHT`: Concatenated FHT

Sources:
- [scared/preprocesses/high_order/__init__.py:2]()

## 4. Integration with Container System

Preprocesses are designed to be integrated with the `Container` system, allowing for efficient batch processing of trace data. Multiple preprocesses can be chained to create complex transformations.

```python
# Creating a container with preprocesses
container = Container(trace_header_set, preprocesses=[
    center,  # First-order preprocessing
    square,  # Another first-order preprocessing
    Difference(frame_1=slice(0, 50))  # High-order preprocessing
])

# Traces will be automatically preprocessed when accessed
for batch in container.batches():
    # Process batch with already applied preprocesses
    pass
```

For more details on using preprocesses with the Container system, see [Container System](#4.1).

## 5. Numerical Precision Control

Most preprocesses allow specifying a minimum numerical precision for computation through a `precision` parameter. This ensures that computations have sufficient precision even when working with integer or low-precision data.

```python
# Specifying higher precision for numerical stability
high_precision_std = StandardizeOn(precision='float64')
high_precision_diff = Difference(frame_1=slice(0, 100), precision='float128')
```

Sources:
- [scared/preprocesses/first_order.py:104-107]()
- [tests/preprocesses/test_preprocesses_simple.py:138-144]()
- [tests/preprocesses/test_preprocesses_difference_combination.py:151-168]()

## 6. Creating Custom Preprocesses

To create custom preprocesses, you can either:

1. Use the `@preprocess` decorator for simple functions:

```python
@preprocess
def my_custom_preprocess(traces):
    # Implement your transformation
    return transformed_traces
```

2. Extend the `Preprocess` base class for more complex preprocesses:

```python
class MyCustomPreprocess(Preprocess):
    def __init__(self, parameter1, parameter2):
        self.parameter1 = parameter1
        self.parameter2 = parameter2
        
    def __call__(self, traces):
        # Implement your transformation using the parameters
        return transformed_traces
```

Sources:
- [scared/preprocesses/first_order.py:1]()
- [scared/preprocesses/first_order.py:14-25]() (example of @preprocess decorator)
- [scared/preprocesses/first_order.py:88-116]() (example of Preprocess class extension)

---

# Page: First-Order Preprocessing

# First-Order Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/preprocesses/__init__.py](scared/preprocesses/__init__.py)
- [scared/preprocesses/first_order.py](scared/preprocesses/first_order.py)
- [scared/preprocesses/high_order/__init__.py](scared/preprocesses/high_order/__init__.py)
- [tests/preprocesses/__init__.py](tests/preprocesses/__init__.py)
- [tests/preprocesses/test_preprocesses_simple.py](tests/preprocesses/test_preprocesses_simple.py)

</details>



## Purpose and Overview

First-order preprocessing functions in the `scared` framework provide essential transformations for side-channel analysis traces. These functions operate on individual sample points within traces, manipulating them without considering relationships between different points or traces. For preprocessing that combines multiple points or traces, see [High-Order Preprocessing](#4.4.2).

First-order preprocesses serve several critical purposes in side-channel analysis:
- Signal enhancement
- Noise reduction
- Feature extraction
- Normalization for statistical analysis

Sources: [scared/preprocesses/first_order.py:1-149]()

## Architecture

First-order preprocesses are implemented either as standalone functions decorated with `@preprocess` or as classes inheriting from the `Preprocess` base class. Both approaches provide callable objects that transform trace data.

```mermaid
classDiagram
    class Preprocess {
        <<abstract>>
        +__call__(traces) numpy.ndarray
    }
    
    class FunctionPreprocess {
        <<decorator: @preprocess>>
        +__call__(traces) numpy.ndarray
    }
    
    class ParameterizedPreprocess {
        -parameters
        +__init__(parameters)
        +__call__(traces) numpy.ndarray
    }
    
    Preprocess <|-- FunctionPreprocess
    Preprocess <|-- ParameterizedPreprocess
    
    FunctionPreprocess --> "square()"
    FunctionPreprocess --> "center()"
    FunctionPreprocess --> "standardize()"
    FunctionPreprocess --> "fft_modulus()"
    FunctionPreprocess --> "serialize_bit()"
    
    ParameterizedPreprocess --> "CenterOn"
    ParameterizedPreprocess --> "StandardizeOn"
    ParameterizedPreprocess --> "ToPower"
```

**First-Order Preprocess Architecture**

Sources: [scared/preprocesses/first_order.py:1-149](), [scared/preprocesses/__init__.py:1-4]()

## Available First-Order Preprocesses

The framework provides both basic transformation functions and parameterized classes for more flexible preprocessing:

### Basic Functions

| Preprocess | Description | Input Requirements | Output Characteristics |
|------------|-------------|-------------------|------------------------|
| `square` | Squares each value in the trace | 2D numpy array | Returns float32 or higher precision array |
| `center` | Centers traces around the mean | 2D numpy array | Returns float32 or higher precision array |
| `standardize` | Centers and normalizes by standard deviation | 2D numpy array | Returns float32 or higher precision array |
| `fft_modulus` | Computes modulus of FFT (returns first half only) | 2D numpy array | Returns complex values |
| `serialize_bit` | Serializes bit values from byte traces | 2D numpy array (cast to uint8) | Returns unpacked bits |

Sources: [scared/preprocesses/first_order.py:14-85]()

### Parameterized Classes

| Preprocess Class | Description | Parameters | Usage Scenario |
|-----------------|-------------|------------|----------------|
| `CenterOn` | Centers traces around provided mean | `mean`, `precision` | When mean from reference traces should be applied to test traces |
| `StandardizeOn` | Centers and normalizes with provided mean/std | `mean`, `std`, `precision` | When statistics from reference traces should be applied to test traces |
| `ToPower` | Raises trace values to a specified power | `power`, `precision` | For targeted leakage transformations |

Sources: [scared/preprocesses/first_order.py:88-148]()

## Workflow

```mermaid
flowchart TD
    TraceData["Raw Trace Data"] --> PreprocessFlow
    
    subgraph PreprocessFlow["Preprocess Application Workflow"]
        direction LR
        Init["Initialize Container"] --> Apply["Apply Preprocesses"]
        Apply --> Analyze["Analyze Processed Traces"]
    end
    
    subgraph Available["Available First-Order Preprocesses"]
        direction TB
        Basic["Basic Functions:
        - square()
        - center()
        - standardize()
        - fft_modulus()
        - serialize_bit()"]
        
        Parameterized["Parameterized Classes:
        - CenterOn
        - StandardizeOn
        - ToPower"]
    end
    
    Available --> Apply
```

**First-Order Preprocessing Workflow**

Sources: [scared/preprocesses/first_order.py:1-149]()

## Implementation Details

### Square

Squares each value in the trace data. Useful for emphasizing larger signals or transforming the data to match expected leakage models.

```python
@preprocess
def square(traces):
    return _np.square(traces, dtype=max(traces.dtype, 'float32'))
```

Ensures output is at least float32 precision to avoid overflow issues.

Sources: [scared/preprocesses/first_order.py:14-25]()

### Center

Centers traces by subtracting the mean value of each sample point across all traces.

```python
@preprocess
def center(traces):
    return _center(traces, _np.nanmean(traces, axis=0, dtype=max(traces.dtype, 'float32')))
```

Automatically handles NaN values with `nanmean` and preserves or upgrades numerical precision.

Sources: [scared/preprocesses/first_order.py:60-71]()

### Standardize

Centers traces and normalizes by the standard deviation, resulting in a distribution with zero mean and unit variance.

```python
@preprocess
def standardize(traces):
    return center(traces) / _np.nanstd(traces, axis=0, dtype=max(traces.dtype, 'float32'))
```

Leverages the `center` function and adds division by standard deviation.

Sources: [scared/preprocesses/first_order.py:74-85]()

### FFT Modulus

Computes the Fast Fourier Transform (FFT) of the traces and returns the modulus.

```python
@preprocess
def fft_modulus(traces):
    length = _np.ceil(traces.shape[1] / 2).astype('uint32')
    return _np.abs(_np.fft.fft(traces))[:, :length]
```

Due to symmetry of FFT modulus, only returns the first half of the computed modulus.

Sources: [scared/preprocesses/first_order.py:43-57]()

### Serialize Bit

Unpacks bytes (uint8) into individual bits, expanding the trace along the time axis.

```python
@preprocess
def serialize_bit(traces):
    return _np.unpackbits(traces.astype('uint8'), axis=1)
```

Forces uint8 casting before serializing bits.

Sources: [scared/preprocesses/first_order.py:28-40]()

### Class-Based Preprocesses

Parameterized preprocess classes provide more flexibility:

```mermaid
classDiagram
    class CenterOn {
        -mean
        -precision
        +__init__(mean, precision)
        +__call__(traces)
    }
    
    class StandardizeOn {
        -mean
        -std
        -precision
        +__init__(mean, std, precision)
        +__call__(traces)
    }
    
    class ToPower {
        -power
        -precision
        +__init__(power, precision)
        +__call__(traces)
    }
    
    Preprocess <|-- CenterOn
    Preprocess <|-- StandardizeOn
    Preprocess <|-- ToPower
```

**Parameterized Preprocess Classes**

Sources: [scared/preprocesses/first_order.py:88-148]()

#### CenterOn

Centers traces around a provided mean value, useful when applying statistics from reference traces to test traces.

```python
class CenterOn(Preprocess):
    def __init__(self, mean=None, precision='float32'):
        self.mean = mean
        self.precision = _np.dtype(precision)

    def __call__(self, traces):
        return _center(traces.astype(max(traces.dtype, self.precision)), self.mean)
```

If `mean` is None, behaves like the standard `center()` function.

Sources: [scared/preprocesses/first_order.py:119-137]()

#### StandardizeOn

Centers and normalizes traces using provided mean and standard deviation values.

```python
class StandardizeOn(Preprocess):
    def __init__(self, mean=None, std=None, precision='float32'):
        self.mean = mean
        self.std = std
        self.precision = _np.dtype(precision)
```

If either `mean` or `std` is None, calculates the missing statistic from the input traces.

Sources: [scared/preprocesses/first_order.py:88-116]()

#### ToPower

Raises each trace value to the specified power.

```python
class ToPower(Preprocess):
    def __init__(self, power: int = 1, precision='float32'):
        if not isinstance(power, (int, float)):
            raise ValueError(f'power must be an integer, not {type(power)}.')
        self.power = power
        self.precision = _np.dtype(precision)

    def __call__(self, traces):
        return _np.power(traces, self.power, dtype=max(traces.dtype, self.precision))
```

Default power of 1 leaves traces unchanged. Useful for exploring different leakage models.

Sources: [scared/preprocesses/first_order.py:140-148]()

## Usage Examples

### Applying a Single Preprocess

```python
# Load traces into a container
container = scared.Container(traces=trace_data)

# Apply square preprocess
container.apply_preprocess(scared.preprocesses.square)

# Access processed traces via samples()
preprocessed_traces = container.samples()
```

### Chaining Multiple Preprocesses

```python
# Apply multiple preprocesses in sequence
container = scared.Container(traces=trace_data)
container.apply_preprocess([
    scared.preprocesses.center,
    scared.preprocesses.square
])
```

### Using Parameterized Preprocesses

```python
# Create a reference StandardizeOn preprocess with statistics from calibration traces
reference_mean = np.mean(calibration_traces, axis=0)
reference_std = np.std(calibration_traces, axis=0)
standardize_on_ref = scared.preprocesses.StandardizeOn(mean=reference_mean, std=reference_std)

# Apply to test traces
container = scared.Container(traces=test_traces)
container.apply_preprocess(standardize_on_ref)
```

### Controlling Numerical Precision

```python
# Ensure high precision for numerical stability
to_power_preprocess = scared.preprocesses.ToPower(power=3, precision='float64')
center_preprocess = scared.preprocesses.CenterOn(precision='float64')

container = scared.Container(traces=trace_data)
container.apply_preprocess([to_power_preprocess, center_preprocess])
```

Sources: [scared/preprocesses/first_order.py:1-149](), [tests/preprocesses/test_preprocesses_simple.py:1-180]()

---

# Page: High-Order Preprocessing

# High-Order Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py](tests/preprocesses/test_preprocesses_absolute_difference_combination.py)
- [tests/preprocesses/test_preprocesses_centered_product.py](tests/preprocesses/test_preprocesses_centered_product.py)
- [tests/preprocesses/test_preprocesses_difference_combination.py](tests/preprocesses/test_preprocesses_difference_combination.py)
- [tests/preprocesses/test_preprocesses_product_combination.py](tests/preprocesses/test_preprocesses_product_combination.py)

</details>



## Purpose and Scope

This document covers high-order preprocessing techniques available in the `scared` framework for side-channel analysis. These techniques allow for combining multiple points or regions within trace data to reveal higher-order statistical relationships and leakages that might not be visible in first-order analysis. High-order preprocessing is particularly useful for analyzing implementations protected with countermeasures like masking, where leakage may be distributed across multiple points in time.

For information about basic preprocessing operations applied to single points, see [First-Order Preprocessing](#4.4.1).

## Overview of High-Order Preprocessing

The `scared` framework provides several high-order preprocessing techniques that can be applied to trace data to enhance side-channel analysis. These techniques operate by combining different points or regions of trace data through various mathematical operations.

```mermaid
classDiagram
    class HighOrderPreprocess {
        <<abstract>>
        +__call__(traces)
        #_combine(traces)
        #_compute(traces, frame_1, frame_2)
    }
    
    class Difference {
        +__init__(frame_1, frame_2, mode, distance, precision)
        #_compute(traces, frame_1, frame_2)
    }
    
    class AbsoluteDifference {
        +__init__(frame_1, frame_2, mode, distance, precision)
        #_compute(traces, frame_1, frame_2)
    }
    
    class Product {
        +__init__(frame_1, frame_2, mode, distance, precision)
        #_compute(traces, frame_1, frame_2)
    }
    
    class CenteredProduct {
        +__init__(frame_1, frame_2, mode, distance, precision, mean)
        #_compute(traces, frame_1, frame_2)
    }
    
    HighOrderPreprocess <|-- Difference
    HighOrderPreprocess <|-- AbsoluteDifference
    HighOrderPreprocess <|-- Product
    HighOrderPreprocess <|-- CenteredProduct
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py]()
- [tests/preprocesses/test_preprocesses_product_combination.py]()
- [tests/preprocesses/test_preprocesses_centered_product.py]()

## Available Preprocessing Techniques

The `scared` framework provides four main high-order preprocessing techniques:

| Technique | Description | Mathematical Operation |
|-----------|-------------|------------------------|
| `Difference` | Computes the difference between points or regions | `a - b` |
| `AbsoluteDifference` | Computes the absolute value of the difference | `|a - b|` |
| `Product` | Multiplies points or regions | `a * b` |
| `CenteredProduct` | Multiplies mean-centered points or regions | `(a - mean(a)) * (b - mean(b))` |

Each of these techniques can be applied in different modes of operation to combine trace points in various ways.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:29-31]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:29-31]()
- [tests/preprocesses/test_preprocesses_product_combination.py:29-31]()
- [tests/preprocesses/test_preprocesses_centered_product.py:29-31]()

## Modes of Operation

High-order preprocessing can be applied in different modes that determine how points are combined:

```mermaid
graph TD
    subgraph "Operating Modes"
        direction TB
        F["full (default)"] --> FM["Combines all points of frame_1<br>with all points of frame_2"]
        S["same"] --> SM["Combines points at same<br>positions in frame_1 and frame_2"]
    end
    
    subgraph "Distance Mode"
        direction TB
        D["distance parameter"] --> DM["Combines points in frame_1<br>with points at distance d"]
    end
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:82-93]()
- [tests/preprocesses/test_preprocesses_product_combination.py:82-93]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:82-93]()
- [tests/preprocesses/test_preprocesses_centered_product.py:82-93]()

### Full Mode (Default)

In full mode (default), the preprocessing functions combine all points from the specified frames. If two frames are specified, each point in the first frame is combined with each point in the second frame. If only one frame is specified, all combinations of points within that frame are computed.

### Same Mode

In same mode, points at the same position in two frames are combined. This requires both frames to have the same length. This mode is useful when analyzing signals where leakage is expected to occur at the same relative position in different parts of the trace.

### Distance-Based Combination

When using the `distance` parameter, each point in the specified frame is combined with the point that is exactly `distance` samples away from it. This is useful for analyzing time-shifted leakage.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:111-120]()
- [tests/preprocesses/test_preprocesses_product_combination.py:111-120]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:111-120]()
- [tests/preprocesses/test_preprocesses_centered_product.py:111-120]()

## Parameter Configuration

All high-order preprocessing techniques accept several parameters that control their behavior:

| Parameter | Description |
|-----------|-------------|
| `frame_1` | First frame of points to consider (slice, index, or iterable) |
| `frame_2` | Second frame of points to consider (optional) |
| `mode` | Mode of operation: 'full' (default) or 'same' |
| `distance` | Distance between points (for distance-based combination) |
| `precision` | Output data type precision ('float32' by default) |
| `mean` | Pre-computed mean (only for CenteredProduct) |

```mermaid
graph LR
    subgraph "Parameter Types"
        direction TB
        F1["frame_1/frame_2"] --> |"Options"| FO["1. slice (e.g., slice(0,50))<br>2. single point (e.g., 50)<br>3. iterable (e.g., range(60))"]
        M["mode"] --> |"Options"| MO["1. 'full' (default)<br>2. 'same'"]
        D["distance"] --> |"Requirements"| DR["1. Positive integer<br>2. Not used with frame_2<br>3. Not used with mode='same'"]
        P["precision"] --> |"Options"| PO["1. 'float32' (default)<br>2. 'float64'"]
    end
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:33-68]()
- [tests/preprocesses/test_preprocesses_product_combination.py:33-68]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:33-68]()
- [tests/preprocesses/test_preprocesses_centered_product.py:33-68]()

## Operation Modes Illustrated

The operation of high-order preprocessing techniques varies depending on the configuration:

```mermaid
graph TD
    subgraph "Two Frames Mode (frame_1 and frame_2)"
        direction TB
        TF["Traces"] --> FA["frame_1 (e.g., slice(0,50))"]
        TF --> FB["frame_2 (e.g., slice(50,100))"]
        FA --> OP1["Operation (e.g., Difference)"]
        FB --> OP1
        OP1 --> R1["Result: Combination of all<br>points or point-to-point"]
    end
    
    subgraph "Single Frame Mode (frame_1 only)"
        direction TB
        TF2["Traces"] --> FC["frame_1 (e.g., slice(0,50))"]
        FC --> OP2["Operation (e.g., Product)"]
        OP2 --> R2["Result: All combinations<br>of points within frame"]
    end
    
    subgraph "Distance Mode (frame_1 with distance)"
        direction TB
        TF3["Traces"] --> FD["frame_1 (e.g., slice(0,50))"]
        FD --> OP3["Operation with distance (e.g., 5)"]
        OP3 --> R3["Result: Each point combined with<br>point at distance d"]
    end
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:33-120]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:33-120]()
- [tests/preprocesses/test_preprocesses_product_combination.py:33-120]()
- [tests/preprocesses/test_preprocesses_centered_product.py:33-120]()

## Usage in Side-Channel Analysis Pipeline

High-order preprocessing techniques fit into the overall side-channel analysis workflow as follows:

```mermaid
graph LR
    subgraph "Side-Channel Analysis Workflow"
        direction LR
        T["Traces"] --> C["Container"]
        C --> P["Preprocessing"]
        subgraph "High-Order Preprocessing"
            direction TB
            P --> HOP["High-Order Preprocessors"]
            HOP --> DF["Difference"]
            HOP --> AD["AbsoluteDifference"]
            HOP --> PD["Product"]
            HOP --> CP["CenteredProduct"]
        end
        HOP --> PC["Processed Container"]
        PC --> A["Attack"]
        A --> D["Distinguisher"]
        D --> R["Results"]
    end
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:123-126]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:123-126]()
- [tests/preprocesses/test_preprocesses_product_combination.py:123-126]()
- [tests/preprocesses/test_preprocesses_centered_product.py:123-126]()

## Implementation Details

### Data Type Handling

All high-order preprocessing techniques automatically determine the appropriate output data type based on the input traces. The output type will be at least `float32` to ensure sufficient precision for the computed values. You can explicitly specify a higher precision using the `precision` parameter.

For integer input types, the output will be promoted to floating-point to properly handle the mathematical operations that might result in non-integer values or to prevent overflow.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:134-148]()
- [tests/preprocesses/test_preprocesses_product_combination.py:134-148]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:134-151]()
- [tests/preprocesses/test_preprocesses_centered_product.py:143-157]()

### Special Case: CenteredProduct

The `CenteredProduct` preprocessor has an additional `mean` parameter that allows providing a pre-computed mean. This can be useful for ensuring consistent centering across multiple analyses or when working with large datasets where computing the mean multiple times would be inefficient.

Sources:
- [tests/preprocesses/test_preprocesses_centered_product.py:129-135]()

## Error Handling

The high-order preprocessing functions include extensive error checking to ensure valid parameter combinations:

1. When using mode='same', both frames must have the same length
2. The distance parameter cannot be used with frame_2 or mode='same'
3. Distance must be a positive integer
4. Mode must be either 'full' or 'same'

Invalid parameter combinations will raise appropriate exceptions with descriptive error messages.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:71-108]()
- [tests/preprocesses/test_preprocesses_product_combination.py:71-108]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:71-108]()
- [tests/preprocesses/test_preprocesses_centered_product.py:71-108]()

## Performance Considerations

When working with large trace sets, high-order preprocessing can significantly increase the dimensionality of the data, as it creates combinations of points. For example, combining two frames of 50 points each in full mode produces 2,500 output points per trace. It's important to consider memory requirements and processing time when applying these techniques to large datasets.

The precision parameter allows balancing between numerical precision and memory usage/computational efficiency.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:151-168]()
- [tests/preprocesses/test_preprocesses_product_combination.py:151-168]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:154-171]()
- [tests/preprocesses/test_preprocesses_centered_product.py:160-177]()

---

# Page: Analysis Framework

# Analysis Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/analysis/base.py](scared/analysis/base.py)
- [scared/preprocesses/high_order/standard.py](scared/preprocesses/high_order/standard.py)
- [tests/distinguishers/test_mia_distinguishers.py](tests/distinguishers/test_mia_distinguishers.py)
- [tests/end_to_end/test_e2e_anova.py](tests/end_to_end/test_e2e_anova.py)
- [tests/test_attacks_analysis.py](tests/test_attacks_analysis.py)
- [tests/test_reverses_analysis.py](tests/test_reverses_analysis.py)

</details>



The Analysis Framework in the `scared` library provides a structured system for conducting side-channel attacks and performing reverse engineering of cryptographic implementations. This framework connects the various components of the library into cohesive analysis workflows, handling the orchestration between trace data, selection functions, models, and distinguishers.

For information about specific distinguisher implementations, see [Distinguishers](#4.2). For details on selection functions, see [Selection Functions](#4.3).

## 1. Overview

The Analysis Framework provides two primary types of analysis:

1. **Attack Analysis** - For recovering secret keys using side-channel leakages
2. **Reverse Engineering Analysis** - For exploring the relationship between intermediate values and power traces

```mermaid
flowchart LR
    subgraph "Input"
        Traces["Trace Data"]
        Metadata["Metadata\n(plaintext, key)"]
    end

    subgraph "Analysis Framework"
        Container["Container"]
        SF["Selection Function"]
        Model["Leakage Model"]
        Distinguisher["Distinguisher"]
        Analysis["Analysis Object\n(Attack/Reverse)"]
    end

    subgraph "Output"
        Results["Results"]
        Scores["Scores\n(Attack only)"]
    end

    Traces --> Container
    Metadata --> SF
    Container --> Analysis
    SF --> Analysis
    Model --> Analysis
    Distinguisher -.-> Analysis
    Analysis --> Results
    Analysis --> Scores
```

Sources: [scared/analysis/base.py:8-261]()

## 2. Core Components

The Analysis Framework is built around a class hierarchy with two main base classes:

### 2.1 Base Classes

```mermaid
classDiagram
    class _BaseAnalysis {
        +selection_function
        +model
        +results
        +run(container)
        +process(traces_batch)
        +compute_results()
        +compute_intermediate_values(metadata)
    }
    
    class BaseAttack {
        +discriminant
        +scores
        +convergence_step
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
    
    _BaseAnalysis <|-- BaseAttack
    _BaseAnalysis <|-- BaseReverse
    BaseAttack <|-- BasePartitionedAttack
    BaseReverse <|-- BasePartitionedReverse
    
    note for _BaseAnalysis "Must be combined with a\nDistinguisherMixin"
```

Sources: [scared/analysis/base.py:8-261]()

The framework requires each analysis class to be combined with a distinguisher mixin that inherits from `DistinguisherMixin`. This design pattern allows for flexible composition of analysis types and distinguisher methods.

### 2.2 Key Components and Their Roles

| Component | Role |
|-----------|------|
| Selection Function | Extracts intermediate values from cryptographic operations using metadata (plaintext, key) |
| Model | Transforms intermediate values into leakage predictions (e.g., Hamming Weight) |
| Distinguisher | Statistical method that analyzes the relationship between traces and predicted leakages |
| Discriminant | Function that computes scores from distinguisher results (attack analysis only) |
| Container | Manages trace data and provides batch processing capabilities |

Sources: [scared/analysis/base.py:8-261]()

## 3. Analysis Workflow

The Analysis Framework follows a batch processing model to efficiently handle large trace datasets:

```mermaid
sequenceDiagram
    participant User
    participant Analysis as "Analysis Object"
    participant Container
    participant SF as "Selection Function"
    participant Model
    participant Distinguisher

    User->>Analysis: Create(selection_function, model, ...)
    User->>Analysis: run(container)
    
    loop For each batch
        Analysis->>Container: batches(batch_size)
        Container-->>Analysis: traces_batch
        Analysis->>SF: compute_intermediate_values(metadata)
        SF-->>Analysis: intermediate_values
        Analysis->>Model: apply(intermediate_values)
        Model-->>Analysis: leakage_predictions
        Analysis->>Distinguisher: update(traces, leakage_predictions)
        
        opt Convergence step reached (Attack only)
            Analysis->>Distinguisher: compute()
            Distinguisher-->>Analysis: results
            Analysis->>Analysis: compute_scores()
            Analysis->>Analysis: update convergence_traces
        end
    end
    
    Analysis->>Distinguisher: compute()
    Distinguisher-->>Analysis: final_results
    Analysis->>Analysis: compute_results()
    
    opt Attack analysis
        Analysis->>Analysis: compute_scores()
    end
    
    User->>Analysis: access results/scores
```

Sources: [scared/analysis/base.py:45-70](), [scared/analysis/base.py:184-221]()

### 3.1 Batch Processing

The framework processes traces in batches to optimize memory usage and enable convergence tracking during attacks. The batch size is automatically calculated based on:

- The container's default batch size
- The convergence step (if specified)
- Available system memory

Sources: [scared/analysis/base.py:38-40](), [scared/analysis/base.py:184-190]()

## 4. Attack Analysis

Attack Analysis is used to recover secret keys from side-channel leakage. It is implemented through the `BaseAttack` class combined with various distinguisher mixins.

### 4.1 Attack Configuration

When creating an attack analysis object, you need to specify:

```python
attack = AttackClass(
    selection_function,  # Extracts intermediate values
    model,               # Transforms values to leakage predictions  
    discriminant,        # Computes scores from results
    precision='float32', # Numerical precision
    convergence_step=None # Optional tracking of convergence
)
```

Sources: [scared/analysis/base.py:150-162](), [tests/test_attacks_analysis.py:115-119]()

### 4.2 Convergence Tracking

Attack analysis supports tracking the evolution of results over time through the `convergence_step` parameter. This creates snapshots of the attack results at regular intervals, allowing you to analyze how quickly a key is recovered.

```mermaid
graph TD
    subgraph "Attack Analysis"
        direction LR
        Start["Run Attack"] --> Process["Process Batch"]
        Process --> Threshold{"Reached\nconvergence_step?"}
        Threshold -->|Yes| Compute["Compute Intermediate Results"]
        Threshold -->|No| NextBatch["Process Next Batch"]
        Compute --> Store["Store in convergence_traces"]
        Store --> NextBatch
        NextBatch --> Threshold
        NextBatch -->|No more batches| Final["Compute Final Results"]
    end
```

Sources: [scared/analysis/base.py:168-221](), [tests/test_attacks_analysis.py:334-376]()

### 4.3 Available Attack Types

The framework provides several attack implementations by combining `BaseAttack` with different distinguisher mixins:

| Attack Class | Description | Distinguisher |
|--------------|-------------|--------------|
| `CPAAttack` | Correlation Power Analysis | Correlation coefficient |
| `DPAAttack` | Differential Power Analysis | Difference of means |
| `ANOVAAttack` | Analysis of Variance | F-test |
| `NICVAttack` | Normalized Inter-Class Variance | NICV metric |
| `SNRAttack` | Signal-to-Noise Ratio | SNR metric |
| `MIAAttack` | Mutual Information Analysis | Information theoretic |

Sources: [tests/test_attacks_analysis.py:16-18](), [tests/test_e2e_anova.py:8-22]()

## 5. Reverse Engineering Analysis

Reverse Engineering Analysis helps explore the relationship between intermediate values and power traces without trying to recover a key. It is implemented through the `BaseReverse` class combined with distinguisher mixins.

### 5.1 Reverse Analysis Configuration

```python
reverse = ReverseClass(
    selection_function,  # Extracts intermediate values
    model,               # Transforms values to leakage predictions  
    precision='float32'  # Numerical precision
)
```

Sources: [scared/analysis/base.py:233-249](), [tests/test_reverses_analysis.py:131-137]()

### 5.2 Available Reverse Analysis Types

| Reverse Class | Description | Distinguisher |
|---------------|-------------|--------------|
| `CPAReverse` | Correlation-based reverse | Correlation coefficient |
| `DPAReverse` | Difference-based reverse | Difference of means |
| `ANOVAReverse` | ANOVA-based reverse | F-test |
| `NICVReverse` | NICV-based reverse | NICV metric |
| `SNRReverse` | SNR-based reverse | SNR metric |
| `MIAReverse` | Information-based reverse | Information theoretic |

Sources: [tests/test_reverses_analysis.py:16-18]()

## 6. High-Order Analysis Support

The Analysis Framework supports high-order side-channel analysis through preprocesses that combine multiple points in traces:

```mermaid
flowchart LR
    subgraph "First-Order Analysis"
        direction TB
        Trace1["Raw Trace"] --> Analysis1["Analysis"]
    end
    
    subgraph "High-Order Analysis"
        direction TB
        Trace2["Raw Trace"] --> Preprocess["High-Order Preprocessing"]
        Preprocess --> Analysis2["Analysis"]
    end
    
    subgraph "High-Order Preprocesses"
        direction TB
        Diff["Difference"]
        Prod["Product"]
        CentProd["CenteredProduct"]
        AbsDiff["AbsoluteDifference"]
    end
    
    Preprocess -.- Diff
    Preprocess -.- Prod
    Preprocess -.- CentProd
    Preprocess -.- AbsDiff
```

Sources: [scared/preprocesses/high_order/standard.py:1-117]()

High-order analysis enables detection of leakages that may not be visible in single trace points, such as when masking countermeasures are used.

## 7. Creating Custom Analyses

To create a custom analysis, you need to:

1. Create a distinguisher mixin that inherits from `DistinguisherMixin`
2. Combine it with either `BaseAttack` or `BaseReverse`

Example of a custom attack class:

```python
class MyDistinguisherMixin(scared.DistinguisherMixin):
    def _initialize(self, traces, data):
        # Initialize state
        
    def _update(self, traces, data):
        # Update state with new traces
        
    def _compute(self):
        # Compute results from current state
        
    @property
    def _distinguisher_str(self):
        return 'MyDistinguisher'

class MyAttack(scared.BaseAttack, MyDistinguisherMixin):
    pass
```

Sources: [tests/test_attacks_analysis.py:42-70](), [scared/analysis/base.py:132-143]()

The framework will handle the batch processing, intermediate value computation, and other common tasks, while your custom distinguisher focuses on the specific statistical method.

---

# Page: T-Test Analysis

# T-Test Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/ttest.py](scared/ttest.py)
- [tests/test_ttest.py](tests/test_ttest.py)
- [tests/test_ttest_container.py](tests/test_ttest_container.py)

</details>



This document describes the T-Test analysis functionality provided by the `scared` framework, which enables leakage detection in side-channel analysis without requiring knowledge of the leakage model. The T-Test is a statistical tool that compares two sets of traces to identify potential information leakage points.

## Overview

The T-Test analysis in `scared` allows users to perform differential power analysis by comparing two sets of traces (typically fixed vs. random inputs) to detect statistically significant differences that may indicate information leakage. This is a powerful technique for identifying vulnerabilities in cryptographic implementations without requiring a specific leakage model.

```mermaid
graph TD
    subgraph "T-Test System"
        TTC["TTestContainer"]
        TTA["TTestAnalysis"]
        TTTA["TTestThreadAccumulator"]
    end

    THS1["TraceHeaderSet 1"] --> TTC
    THS2["TraceHeaderSet 2"] --> TTC
    TTC --> TTA
    TTA --> |"creates and manages"| TTTA
    TTTA --> |"accumulates statistics"| TTA
    TTA --> |"outputs"| Results["T-Test Results"]
```

Sources: [scared/ttest.py:10-32](), [scared/ttest.py:35-120](), [scared/ttest.py:123-227]()

## Key Components

### TTestContainer

The `TTestContainer` class wraps two trace header sets that will be compared in the T-Test analysis. It serves as a data container that manages access to the traces for the analysis.

```mermaid
classDiagram
    class TTestContainer {
        +containers: list
        +__init__(ths_1, ths_2, frame=None, preprocesses=[])
        +__str__()
    }
    
    class Container {
        +ths: TraceHeaderSet
        +frame
        +preprocesses: list
    }
    
    TTestContainer o-- "2" Container
```

Sources: [scared/ttest.py:10-32]()

The `TTestContainer` accepts two trace header sets during initialization and creates a standard `Container` object for each. These containers handle the batching of traces and apply any preprocessing steps. The container also supports:

- Specifying a `frame` to limit analysis to specific time points
- Applying `preprocesses` to transform the trace data before analysis

### TTestAnalysis

The `TTestAnalysis` class is the main component that performs the actual T-Test calculation. It processes the two trace sets and computes the T-Test statistic at each sample point.

```mermaid
classDiagram
    class TTestAnalysis {
        +accumulators: list
        +result: numpy.ndarray
        +precision: numpy.dtype
        +__init__(precision='float32')
        +run(ttest_container)
        -_set_precision(precision)
        -_compute()
    }
    
    class TTestThreadAccumulator {
        +processed_traces: int
        +sum: numpy.ndarray
        +sum_squared: numpy.ndarray
        +mean: numpy.ndarray
        +var: numpy.ndarray
        +run(container)
        +start(container)
        +join()
        +compute()
    }
    
    TTestAnalysis o-- "2" TTestThreadAccumulator
```

Sources: [scared/ttest.py:35-120](), [scared/ttest.py:123-227]()

The `TTestAnalysis` class leverages two `TTestThreadAccumulator` instances to parallelize the processing of the two trace sets. When the `run` method is called, it:

1. Creates two thread accumulators if they don't exist yet
2. Starts processing each container in a separate thread
3. Joins the threads after processing completes
4. Computes the final T-Test result using the statistics from both accumulators

The T-Test result is stored in the `result` attribute as a NumPy array with the same length as the trace samples.

### TTestThreadAccumulator

The `TTestThreadAccumulator` class handles the actual trace processing in a threaded manner. It accumulates statistics needed for the T-Test computation.

```mermaid
sequenceDiagram
    participant TTA as TTestAnalysis
    participant TTTA1 as "TTestThreadAccumulator 1"
    participant TTTA2 as "TTestThreadAccumulator 2"
    participant Cont1 as "Container 1"
    participant Cont2 as "Container 2"
    
    TTA->>TTTA1: start(container1)
    TTA->>TTTA2: start(container2)
    activate TTTA1
    activate TTTA2
    TTTA1->>Cont1: request batches
    TTTA2->>Cont2: request batches
    
    loop For each batch
        Cont1-->>TTTA1: return batch
        TTTA1->>TTTA1: update(batch.samples)
    end
    
    loop For each batch
        Cont2-->>TTTA2: return batch
        TTTA2->>TTTA2: update(batch.samples)
    end
    
    TTA->>TTTA1: join()
    deactivate TTTA1
    TTA->>TTTA2: join()
    deactivate TTTA2
    
    TTA->>TTTA1: compute()
    TTA->>TTTA2: compute()
    
    TTA->>TTA: _compute()
```

Sources: [scared/ttest.py:123-227]()

The `TTestThreadAccumulator` maintains:
- `processed_traces`: Count of traces processed
- `sum`: Sum of all trace values at each sample point
- `sum_squared`: Sum of squared trace values at each sample point
- `mean`: Mean of trace values after computation
- `var`: Variance of trace values after computation

## Using T-Test Analysis

The following steps demonstrate how to use the T-Test analysis functionality:

1. Create a `TTestContainer` with two trace header sets:
```python
container = scared.TTestContainer(ths_1, ths_2)
```

2. Create a `TTestAnalysis` object:
```python
ttest = scared.TTestAnalysis()
```

3. Run the analysis:
```python
ttest.run(container)
```

4. Access the results:
```python
result = ttest.result
```

You can optionally specify a precision for the calculations:
```python
ttest = scared.TTestAnalysis(precision='float64')
```

The `result` attribute contains the T-Test statistic at each sample point. Larger absolute values indicate stronger evidence of information leakage at that point.

## Technical Details

### T-Test Calculation

The T-Test statistic is calculated using the following formula:

$$t = \frac{\mu_1 - \mu_2}{\sqrt{\frac{\sigma_1^2}{n_1} + \frac{\sigma_2^2}{n_2}}}$$

Where:
- $\mu_1$ and $\mu_2$ are the means of the two trace sets
- $\sigma_1^2$ and $\sigma_2^2$ are the variances of the two trace sets
- $n_1$ and $n_2$ are the number of traces in each set

In the code, this is implemented in the `_compute` method of `TTestAnalysis`:

```python
self.result = (accu_1.mean - accu_2.mean) / _np.sqrt(accu_1.var / accu_1.processed_traces + accu_2.var / accu_2.processed_traces)
```

Sources: [scared/ttest.py:115-117]()

### Parallel Processing

The T-Test analysis uses threading to process the two trace sets in parallel. The `TTestThreadAccumulator` class extends Python's `threading.Thread` class and handles the processing of a complete container. This allows for efficient utilization of computational resources, especially for large trace sets.

### Precision Considerations

The `TTestAnalysis` class allows specifying the numeric precision used for calculations via the `precision` parameter. By default, it uses `float32`, but you can specify other floating-point types like `float64` for higher precision at the cost of increased memory usage.

## Advanced Usage

### Using Preprocesses

You can apply preprocessing functions to the traces before analysis:

```python
container = scared.TTestContainer(ths_1, ths_2, preprocesses=[scared.preprocesses.square])
```

This is useful for detecting higher-order leakages by transforming the traces before analysis.

### Specifying a Frame

You can limit the analysis to a specific range of sample points:

```python
container = scared.TTestContainer(ths_1, ths_2, frame=slice(0, 1000))
```

This can significantly reduce computation time when only a portion of the trace is of interest.

### Interpretation of Results

When interpreting T-Test results:

1. Typically, absolute values greater than 4.5 are considered statistically significant evidence of leakage.
2. The sign of the value indicates which trace set has a higher mean.
3. Multiple points with significant values may indicate multiple sources of leakage.

A common visualization is to plot the absolute T-Test values versus sample points, highlighting those above the threshold:

```
|      *                            
|     * *                 *         
|------*-*---------------*---------  Threshold (e.g., 4.5)
|    *   *              * *        
|   *     *            *   *       
|  *       *          *     *      
| *         *        *       *     
|*           *      *         *    
|             *    *           *   
|              *  *             *  
|               **               * 
+----------------------------------
                Time
```

## Error Handling

The `TTestAnalysis` handles various error conditions:

- Invalid precision types raise appropriate exceptions
- Invalid container types are caught and reported
- Thread exceptions are propagated to the caller

The `TTestError` class provides specific exception handling for T-Test related errors:

```python
class TTestError(Exception):
    pass
```

Sources: [scared/ttest.py:229-230]()

## Summary

The T-Test analysis functionality in `scared` provides a powerful, model-agnostic approach to detecting information leakage in cryptographic implementations. By comparing two sets of traces, it can identify statistically significant differences that may indicate vulnerabilities. The implementation is efficient, supporting parallel processing and customizable precision, and integrates seamlessly with the rest of the `scared` framework.

---

# Page: Cryptographic Implementations

# Cryptographic Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/targets.rst](docs/source/api_reference/targets.rst)
- [scared/aes/base.py](scared/aes/base.py)
- [scared/des/base.py](scared/des/base.py)
- [scared/preprocesses/high_order/_base.py](scared/preprocesses/high_order/_base.py)

</details>



This page provides detailed information about the cryptographic cipher implementations available in the `scared` framework. The focus is on the structure, functionality, and integration of these implementations with the side-channel analysis capabilities of the framework.

## Purpose and Scope

The cryptographic implementations in `scared` serve two main purposes:

1. Providing complete, reference implementations of common cryptographic algorithms
2. Enabling access to intermediate computation states for side-channel analysis

These implementations are specifically designed to facilitate side-channel analysis by exposing internal operations that would typically be hidden in production cryptographic libraries. For information about how these implementations integrate with the analysis framework, see [Analysis Framework](#4.5).

## Supported Algorithms

The framework currently implements:

- **Advanced Encryption Standard (AES)** - Supporting key sizes of 128, 192, and 256 bits
- **Data Encryption Standard (DES)** - Including Triple DES (TDES) with 2-key and 3-key variants

Sources: [scared/aes/base.py:1-4](), [scared/des/base.py:1-4]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Cryptographic Implementations"
        AES["AES Module"]
        DES["DES Module"]
        
        subgraph "AES Components"
            AES_Enc["encrypt()"]
            AES_Dec["decrypt()"]
            AES_Keys["key_schedule()"]
            AES_Round["Round Operations"]
        end
        
        subgraph "DES Components"
            DES_Enc["encrypt()"]
            DES_Dec["decrypt()"]
            DES_Keys["key_schedule()"]
            DES_Round["Round Operations"]
        end
        
        AES --> AES_Enc
        AES --> AES_Dec
        AES --> AES_Keys
        AES --> AES_Round
        
        DES --> DES_Enc
        DES --> DES_Dec
        DES --> DES_Keys
        DES --> DES_Round
    end
    
    subgraph "Selection Functions"
        SF_AES["AES Selection Functions"]
        SF_DES["DES Selection Functions"]
    end
    
    subgraph "Analysis Framework"
        Attack["Attack Classes"]
    end
    
    AES --> SF_AES
    DES --> SF_DES
    SF_AES --> Attack
    SF_DES --> Attack
```

Sources: [scared/aes/base.py](), [scared/des/base.py]()

## Common Design Principles

Both implementations share these key characteristics:

1. **Parametric Execution** - All operations support parameterized execution allowing:
   - Multiple inputs with one key
   - One input with multiple keys
   - Multiple inputs with multiple keys
   - Batch processing for efficiency

2. **Interruptible Operations** - Encryption/decryption can be stopped at:
   - Any specific round
   - Any operation within a round
   - Any internal step (for TDES)

3. **Numpy Implementation** - Optimized for vectorized operations using NumPy arrays

4. **Clear API Structure** - Consistent function naming and parameter conventions

Sources: [scared/aes/base.py:520-535](), [scared/des/base.py:696-713]()

## AES Implementation

The AES module implements all variants of the Advanced Encryption Standard algorithm (AES-128, AES-192, and AES-256).

### AES Structure and Operations

```mermaid
graph TD
    Input["Plaintext/Ciphertext"] --> |"encrypt()/decrypt()"| FirstRound
    
    subgraph "Round Operations"
        FirstRound["First Round"] --> MainRounds["Main Rounds"]
        MainRounds --> FinalRound["Final Round"]
    end
    
    subgraph "Individual Operations"
        SB["sub_bytes()"]
        SR["shift_rows()"]
        MC["mix_columns()"]
        ARK["add_round_key()"]
    end
    
    Key["Key Input"] --> KS["key_schedule()"]
    KS --> RoundKeys["Round Keys"]
    RoundKeys --> ARK
    
    FirstRound --> SB
    FirstRound --> SR
    FirstRound --> MC
    FirstRound --> ARK
    
    FinalRound --> Output["Ciphertext/Plaintext"]
```

Sources: [scared/aes/base.py:195-210](), [scared/aes/base.py:511-517]()

### Key Operations

The AES implementation provides these key functions:

| Function | Description | File Reference |
|----------|-------------|----------------|
| `key_schedule()` | Computes all round keys for AES-128/192/256 | [scared/aes/base.py:219-242]() |
| `key_expansion()` | Forward or backward key expansion | [scared/aes/base.py:251-281]() |
| `sub_bytes()` | S-box substitution | [scared/aes/base.py:331-342]() |
| `shift_rows()` | Byte shifting for diffusion | [scared/aes/base.py:359-371]() |
| `mix_columns()` | Column mixing for diffusion | [scared/aes/base.py:416-431]() |
| `add_round_key()` | XOR with round key | [scared/aes/base.py:479-501]() |
| `encrypt()` | Full encryption with parameterization | [scared/aes/base.py:520-556]() |
| `decrypt()` | Full decryption with parameterization | [scared/aes/base.py:559-595]() |

### Round Steps

AES operations are organized into steps that can be individually accessed:

```python
class Steps(enum.IntEnum):
    """Enumeration for the four AES round steps."""
    SUB_BYTES = 0
    SHIFT_ROWS = 1
    MIX_COLUMNS = 2
    ADD_ROUND_KEY = 3
```

This allows interrupting encryption/decryption at specific operations for analysis.

Sources: [scared/aes/base.py:194-201]()

## DES Implementation

The DES module implements the Data Encryption Standard and Triple DES (TDES) variants.

### DES Structure and Operations

```mermaid
graph TD
    Input["Plaintext/Ciphertext"] --> |"encrypt()/decrypt()"| IP["initial_permutation()"]
    
    subgraph "Round Operations"
        IP --> Rounds["16 Rounds"]
        Rounds --> FP["final_permutation()"]
    end
    
    subgraph "Round Structure"
        EP["expansive_permutation()"]
        ARK["add_round_key()"]
        SB["sboxes()"]
        PP["permutation_p()"]
        XOR["XOR with Left Half"]
    end
    
    Key["Key Input"] --> KS["key_schedule()"]
    KS --> RoundKeys["Round Keys"]
    RoundKeys --> ARK
    
    EP --> ARK --> SB --> PP --> XOR
    
    FP --> Output["Ciphertext/Plaintext"]
```

Sources: [scared/des/base.py:782-836](), [scared/des/base.py:275-288]()

### Key Operations

The DES implementation provides these key functions:

| Function | Description | File Reference |
|----------|-------------|----------------|
| `key_schedule()` | Generates round keys from master key | [scared/des/base.py:297-354]() |
| `get_master_key()` | Retrieves master key from round key | [scared/des/base.py:357-388]() |
| `initial_permutation()` | Initial bit permutation | [scared/des/base.py:442-475]() |
| `expansive_permutation()` | Expands right half | [scared/des/base.py:478-498]() |
| `add_round_key()` | XOR with round key | [scared/des/base.py:501-523]() |
| `sboxes()` | S-box substitution | [scared/des/base.py:526-543]() |
| `permutation_p()` | Post-S-box permutation | [scared/des/base.py:546-598]() |
| `final_permutation()` | Final bit permutation | [scared/des/base.py:659-693]() |
| `encrypt()` | Full encryption with parameterization | [scared/des/base.py:696-736]() |
| `decrypt()` | Full decryption with parameterization | [scared/des/base.py:739-779]() |

### Round Steps

DES operations are organized into steps that can be individually accessed:

```python
class Steps(enum.IntEnum):
    """Enumeration for the DES round steps."""
    INITIAL_PERMUTATION = 0
    EXPANSIVE_PERMUTATION = 1
    ADD_ROUND_KEY = 2
    SBOXES = 3
    PERMUTATION_P = 4
    XOR_WITH_SAVED_LEFT_RIGHT = 5
    PERMUTE_RIGHT_LEFT = 6
    INV_PERMUTATION_P_RIGHT = 7
    INV_PERMUTATION_P_DELTA_RIGHT = 8
    FINAL_PERMUTATION = 9
```

This allows precise control over the execution for side-channel analysis.

Sources: [scared/des/base.py:275-288]()

## Integration with Side-Channel Analysis

The cryptographic implementations are designed to work seamlessly with the side-channel analysis framework through selection functions.

```mermaid
graph LR
    subgraph "Crypto Implementations"
        Impl["AES/DES Implementations"]
        Ops["Intermediate Operations"]
    end
    
    subgraph "Side-Channel Analysis"
        SF["Selection Functions"]
        Attack["Attack Classes"]
        Distinguisher["Distinguishers<br>(CPA, DPA, etc.)"]
    end
    
    Impl --> Ops
    Ops --> SF
    SF --> Attack
    Attack --> Distinguisher
    
    subgraph "Data Processing"
        Preprocess["Preprocesses"]
        HO["High-Order Combinations"]
    end
    
    Preprocess --> Attack
    HO --> Attack
```

### Parameterized Execution for Analysis

Both cipher implementations provide features specifically designed for side-channel analysis:

1. **Intermediate Value Access** - Each internal operation can be accessed separately
2. **Batch Processing** - Multiple inputs/keys can be processed efficiently
3. **Interruptible Execution** - Operations can be stopped at any stage
4. **Vectorized Operations** - Optimized for large datasets using NumPy

Sources: [scared/aes/base.py:598-655](), [scared/des/base.py:782-897]()

### Selection Functions Integration

The selection functions (documented in [Selection Functions](#4.3)) use these cryptographic implementations to extract specific intermediate values for analysis. The APIs are designed to easily allow:

1. Targeting specific round operations
2. Computing values for different key hypotheses 
3. Accessing intermediate states that leak information

Sources: [docs/source/api_reference/targets.rst:15-52]()

## High-Order Analysis Support

The framework also supports high-order side-channel analysis through the combination of intermediate values. This is implemented in the high-order preprocesses module:

```python
def _combination(operation, frame_1, frame_2=None, mode='full', distance=None, precision='float32'):
    # Creates different types of combinations between frames
```

These combinations allow analyzing higher-order leakages that may appear when multiple operations are considered together.

Sources: [scared/preprocesses/high_order/_base.py:100-115]()

## Summary

The cryptographic implementations in the `scared` framework provide:

1. Complete implementations of AES and DES algorithms
2. Granular access to intermediate operations
3. Parameterized execution for flexible analysis
4. Efficient batch processing for large datasets
5. Seamless integration with the side-channel analysis framework

These features make them specifically suited for side-channel analysis research and security evaluation of cryptographic implementations.

---

# Page: AES Implementation

# AES Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/targets.rst](docs/source/api_reference/targets.rst)
- [scared/_utils.py](scared/_utils.py)
- [scared/aes/base.py](scared/aes/base.py)
- [tests/test_aes.py](tests/test_aes.py)
- [tests/test_des.py](tests/test_des.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents the Advanced Encryption Standard (AES) implementation in the scared library. The implementation provides complete AES functionality with extensive features for side-channel analysis. For information about DES implementation, see [DES Implementation](#5.2).

## Overview

The scared AES module provides a comprehensive implementation of the Advanced Encryption Standard cipher with support for AES-128, AES-192, and AES-256. The implementation is specifically designed for side-channel analysis, allowing access to any intermediate state during encryption or decryption operations.

The module offers:
- Complete encryption and decryption functionality
- Access to all intermediate states during encryption/decryption
- Support for batch processing (multiple plaintexts/ciphertexts)
- Individual AES operations (SubBytes, ShiftRows, MixColumns, AddRoundKey)
- Key schedule generation and manipulation
- Selection functions for side-channel analysis

Sources: [scared/aes/base.py:1-5]()

## AES Architecture

### AES Round Operations

The AES algorithm processes data in blocks of 16 bytes (128 bits) and uses a series of transformations organized in rounds. The number of rounds depends on the key size:
- AES-128: 10 rounds (16-byte key)
- AES-192: 12 rounds (24-byte key)
- AES-256: 14 rounds (32-byte key)

```mermaid
flowchart TB
    subgraph "Round 0"
        ARK0["AddRoundKey"]
    end
    
    subgraph "Rounds 1...N-1"
        SB1["SubBytes"]
        SR1["ShiftRows"]
        MC1["MixColumns"]
        ARK1["AddRoundKey"]
        
        SB1 --> SR1 --> MC1 --> ARK1
    end
    
    subgraph "Round N (Final)"
        SBN["SubBytes"]
        SRN["ShiftRows"]
        ARKN["AddRoundKey"]
        
        SBN --> SRN --> ARKN
    end
    
    Plaintext --> ARK0
    ARK0 --> SB1
    ARK1 --> SBN
    ARKN --> Ciphertext
```

Sources: [scared/aes/base.py:194-201](), [scared/aes/base.py:511-516]()

### AES Key Schedule

The key schedule expands the master key into round keys used for each round of encryption or decryption.

```mermaid
flowchart TD
    MK["Master Key (128/192/256 bits)"]
    KE["Key Expansion"]
    RKS["Round Keys"]
    
    subgraph "AES-128 (11 keys)"
        K0_128["Round Key 0"]
        K1_128["Round Key 1"]
        K10_128["Round Key 10"]
    end
    
    subgraph "AES-192 (13 keys)"
        K0_192["Round Key 0"]
        K1_192["Round Key 1"]
        K12_192["Round Key 12"]
    end
    
    subgraph "AES-256 (15 keys)"
        K0_256["Round Key 0"]
        K1_256["Round Key 1"]
        K14_256["Round Key 14"]
    end
    
    MK --> KE
    KE --> RKS
    RKS --> K0_128
    K0_128 --> K1_128
    K1_128 --> "..." --> K10_128
    
    RKS --> K0_192
    K0_192 --> K1_192
    K1_192 --> "..." --> K12_192
    
    RKS --> K0_256
    K0_256 --> K1_256
    K1_256 --> "..." --> K14_256
```

Sources: [scared/aes/base.py:250-263](), [scared/aes/base.py:180-191]()

## Core AES Operations

The AES implementation provides access to all core operations:

| Operation | Description | Function |
|-----------|-------------|----------|
| SubBytes | Non-linear substitution using the S-box | `sub_bytes` |
| ShiftRows | Row-wise circular shifting | `shift_rows` |
| MixColumns | Column-wise matrix multiplication in GF(2⁸) | `mix_columns` |
| AddRoundKey | XOR with round key | `add_round_key` |
| Key Schedule | Derivation of round keys from master key | `key_schedule` |

Each operation can be applied independently, making it useful for side-channel analysis:

```mermaid
flowchart LR
    S["State (16 bytes)"]
    
    subgraph "SubBytes"
        SBOX["S-Box Lookup\nSBOX[state]"]
    end
    
    subgraph "ShiftRows"
        SR0["row0: no shift"]
        SR1["row1: shift left 1"]
        SR2["row2: shift left 2"]
        SR3["row3: shift left 3"]
    end
    
    subgraph "MixColumns"
        MUL["Matrix Multiplication\nin GF(2^8)"]
    end
    
    subgraph "AddRoundKey"
        XOR["XOR with\nRound Key"]
    end
    
    S --> SBOX
    S --> SR0
    S --> MUL
    S --> XOR
```

Sources: [scared/aes/base.py:331-342](), [scared/aes/base.py:359-371](), [scared/aes/base.py:415-431](), [scared/aes/base.py:479-502]()

### SubBytes Operation

The SubBytes operation applies a fixed substitution table (S-box) to each byte of the state:

```python
def sub_bytes(state):
    """Compute AES sub bytes operation results on a 16 bytes words state."""
    _is_bytes_of_len(state)
    return SBOX[state]
```

The S-box is defined as a lookup table in the module and is used for non-linear substitution.

Sources: [scared/aes/base.py:331-342](), [scared/aes/base.py:9-27]()

### ShiftRows Operation

The ShiftRows operation performs a cyclic shift on each row of the state, with different shift values for each row:

```python
def shift_rows(state):
    """Compute AES shift rows operation results on a 16 bytes words state."""
    _is_bytes_of_len(state)
    dims = state.shape
    return state.reshape((-1, 16))[:, SHIFT_ROWS].reshape(dims)
```

The SHIFT_ROWS constant defines the permutation applied to the state bytes.

Sources: [scared/aes/base.py:359-371](), [scared/aes/base.py:63]()

### MixColumns Operation

The MixColumns operation applies a linear transformation to each column of the state matrix:

```python
def mix_columns(state):
    """Compute AES mix columns operation results on a 16 bytes words state."""
    _is_bytes_of_len(state)
    dims = state.shape
    data = state.reshape((-1, 4, 4))
    out = _np.empty(data.shape, dtype='uint8')
    for col in range(4):
        out[:, col] = mix_column(data[:, col])
    return out.reshape(dims)
```

This operation uses Galois Field multiplication, implemented using lookup tables (XTIME_2, XTIME_3, etc.).

Sources: [scared/aes/base.py:415-431](), [scared/aes/base.py:66-178]()

### AddRoundKey Operation

The AddRoundKey operation is a simple XOR between the state and the round key:

```python
def add_round_key(state, keys):
    """Compute AES final xor operation between a 16 bytes words state and a round keys array."""
    _is_bytes_of_len(state)
    _is_bytes_of_len(keys)
    return _np.bitwise_xor(state, keys)
```

Sources: [scared/aes/base.py:479-502]()

## Key Schedule

The key schedule expands the master key into a series of round keys used during the encryption or decryption process. It supports all three AES key sizes:

```python
def key_schedule(key):
    """Compute AES key schedules for any AES mode."""
    keys = key_expansion(key, col_in=0)
    if key.shape[:-1]:
        final_shape = (keys.shape[0], int(keys.shape[1] / 16), 16)
    else:
        final_shape = (int(keys.shape[1] / 16), 16)
    return keys.reshape(final_shape)
```

The module also provides a function to derive the master key from any round key:

```python
def inv_key_schedule(key, round_in=10):
    """Derive master key from any round key."""
    masters = key_expansion(key, col_in=round_in * 4, col_out=0).swapaxes(0, -1)[:16].swapaxes(0, -1)
    return key_schedule(masters)
```

Sources: [scared/aes/base.py:219-243](), [scared/aes/base.py:245-282]()

## Encryption and Decryption

The AES module provides complete encryption and decryption functionality with extensive options:

```mermaid
flowchart LR
    subgraph "Input"
        P["Plaintext"]
        K["Key"]
        Options["Options:\n- at_round\n- after_step"]
    end
    
    subgraph "encrypt()"
        KS["Key Schedule"]
        Rounds["Round Operations"]
        Int["Intermediate\nState Access"]
    end
    
    subgraph "Output"
        C["Ciphertext or\nIntermediate State"]
    end
    
    P --> encrypt
    K --> encrypt
    Options --> encrypt
    encrypt --> C
```

### Single Encryption/Decryption

Basic encryption/decryption is performed using the `encrypt` and `decrypt` functions:

```python
# Encrypt a single plaintext with a single key
ciphertext = aes.encrypt(plaintext, key)

# Decrypt a single ciphertext with a single key
plaintext = aes.decrypt(ciphertext, key)
```

Sources: [scared/aes/base.py:520-556](), [scared/aes/base.py:559-595]()

### Batch Processing

The module supports batch processing for multiple plaintexts/ciphertexts and/or keys:

| Scenario | Input Shapes | Output Shape |
|----------|--------------|--------------|
| Single plaintext, single key | plaintext(16), key(16/24/32) | ciphertext(16) |
| Multiple plaintexts, single key | plaintext(N,16), key(16/24/32) | ciphertext(N,16) |
| Single plaintext, multiple keys | plaintext(16), key(N,16/24/32) | ciphertext(N,16) |
| Multiple plaintexts, multiple keys | plaintext(N,16), key(N,16/24/32) | ciphertext(N,16) |

Sources: [scared/aes/base.py:532-549](), [scared/aes/base.py:583-589]()

### Accessing Intermediate States

The AES module allows stopping encryption or decryption at any round and after any operation within that round:

```python
# Get state after SubBytes in round 1
state_after_sub_bytes = aes.encrypt(
    plaintext, key, 
    at_round=1, 
    after_step=aes.Steps.SUB_BYTES
)

# Get state after MixColumns in round 2
state_after_mix_columns = aes.encrypt(
    plaintext, key, 
    at_round=2, 
    after_step=aes.Steps.MIX_COLUMNS
)
```

This is particularly useful for side-channel analysis, allowing access to any intermediate value.

Sources: [scared/aes/base.py:194-201](), [scared/aes/base.py:203-210](), [scared/aes/base.py:602-616]()

## Integration with Side-Channel Analysis

The AES implementation is integrated with the scared framework's side-channel analysis capabilities. This integration enables:

```mermaid
flowchart TD
    subgraph "AES Implementation"
        Enc["encrypt()"]
        Dec["decrypt()"]
        KS["key_schedule()"]
        Ops["AES Operations:\n- sub_bytes()\n- shift_rows()\n- mix_columns()\n- add_round_key()"]
    end
    
    subgraph "Side-Channel Analysis"
        SF["Selection Functions"]
        AT["Attack Classes"]
        DIS["Distinguishers"]
    end
    
    Enc --> SF
    Dec --> SF
    KS --> SF
    Ops --> SF
    
    SF --> AT
    AT --> DIS
```

The AES module is designed to facilitate targeting specific intermediate values during side-channel analysis, using the appropriate selection functions.

Sources: [scared/aes/base.py:1-5](), [docs/source/api_reference/targets.rst:7-29]()

## Performance Considerations

The implementation efficiently handles different data types, with optimized processing for uint8 arrays:

```python
# Both statements work, but the first is more efficient
ciphertext = aes.encrypt(np.zeros((1000, 16), dtype='uint8'), key)  # Faster
ciphertext = aes.encrypt(np.zeros((1000, 16), dtype='int32'), key)  # Slower but works
```

The implementation ensures performance is not significantly degraded when using non-uint8 arrays.

Sources: [tests/test_utils.py:45-57](), [tests/test_utils.py:73-85]()

## Error Handling

The AES implementation includes comprehensive error checking:

- Validation of input types (must be numpy arrays)
- Validation of array shapes (compatible dimensions)
- Validation of array values (bytes within 0-255)
- Validation of round and step parameters

This ensures that issues are detected early with clear error messages.

Sources: [scared/aes/base.py:61-65](), [scared/aes/base.py:212-217](), [scared/_utils.py:4-16]()

---

# Page: DES Implementation

# DES Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/des/base.py](scared/des/base.py)
- [scared/preprocesses/high_order/_base.py](scared/preprocesses/high_order/_base.py)

</details>



This document explains the Data Encryption Standard (DES) implementation within the `scared` framework. The module provides DES cipher primitives to encrypt, decrypt, and access any intermediate states needed for side-channel analysis.

## Purpose and Scope

The DES implementation in `scared` serves several key purposes:

- Providing a complete implementation of the DES algorithm, including all steps of the Feistel network
- Supporting classic DES, as well as Triple DES with two keys (TDES2) and three keys (TDES3)
- Enabling access to intermediate values for side-channel analysis
- Allowing parametric execution with control over stopping at specific rounds or steps

For information about AES implementation, see [AES Implementation](#5.1).

## Key Components

The DES implementation is built around several core components and constants that define the algorithm:

```mermaid
graph TD
    subgraph "DES Core Components"
        KeySchedule["key_schedule()"]
        Encrypt["encrypt()"]
        Decrypt["decrypt()"]
        GetMasterKey["get_master_key()"]
        Constants["Constants<br>SBOXES<br>PC1/PC2<br>ROUND_KEY_BITS_INDEXES"]
    end

    subgraph "Feistel Network Operations"
        InitialPerm["initial_permutation()"]
        ExpansivePerm["expansive_permutation()"]
        AddRoundKey["add_round_key()"]
        SBoxes["sboxes()"]
        PermutationP["permutation_p()"]
        FinalPerm["final_permutation()"]
    end

    subgraph "Internal Implementation"
        ParametricCipher["_ParametricCipher class"]
        StepsEnum["Steps Enumeration"]
    end

    Encrypt --> ParametricCipher
    Decrypt --> ParametricCipher
    ParametricCipher --> KeySchedule
    ParametricCipher --> StepsEnum
    ParametricCipher --> InitialPerm
    ParametricCipher --> ExpansivePerm
    ParametricCipher --> AddRoundKey
    ParametricCipher --> SBoxes
    ParametricCipher --> PermutationP
    ParametricCipher --> FinalPerm
    KeySchedule --> Constants
    SBoxes --> Constants
```

Sources: [scared/des/base.py:13-46](), [scared/des/base.py:252-272](), [scared/des/base.py:275-288]()

### Constants and Tables

The implementation includes several predefined tables that are essential to the DES algorithm:

- **SBOXES**: The 8 substitution boxes used in the DES algorithm
- **ROUND_KEY_BITS_INDEXES**: Indexes of the bits used in each round key
- **ROUND_KEY_MISSING_BITS_INDEXES**: Indexes of bits not used in each round key
- **PC1** and **PC2**: Permuted Choice tables for key scheduling
- **DES_ROUNDS**: Constant set to 16, defining the number of rounds in DES

Sources: [scared/des/base.py:13-46](), [scared/des/base.py:48-249](), [scared/des/base.py:252-272]()

### Steps Enumeration

The `Steps` enumeration defines the various steps in the DES algorithm:

```
Steps.INITIAL_PERMUTATION       # Initial permutation resulting in LR
Steps.EXPANSIVE_PERMUTATION     # Expansion on R part
Steps.ADD_ROUND_KEY             # Adding round key
Steps.SBOXES                    # S-box substitution
Steps.PERMUTATION_P             # P permutation
Steps.XOR_WITH_SAVED_LEFT_RIGHT # New Right-Left
Steps.PERMUTE_RIGHT_LEFT        # Left-Right for next round
Steps.INV_PERMUTATION_P_RIGHT   # Inverted P permutation of Ri
Steps.INV_PERMUTATION_P_DELTA_RIGHT # Inverted P of (Ri xor Ri-1)
Steps.FINAL_PERMUTATION         # Final cipher
```

Sources: [scared/des/base.py:275-288]()

## DES Algorithm Implementation

The DES implementation follows the standard Feistel network structure with the ability to access any intermediate state.

```mermaid
flowchart TD
    subgraph "DES Encryption Flow"
        Plaintext["Plaintext"] --> InitialPerm["initial_permutation()"]
        InitialPerm --> Split["Split into L0, R0"]
        
        Split --> |"L0"| L0["Left Half (L0)"]
        Split --> |"R0"| R0["Right Half (R0)"]
        
        R0 --> ExpansivePerm["expansive_permutation()"]
        ExpansivePerm --> AddKey["add_round_key()"]
        AddKey --> SBoxSub["sboxes()"]
        SBoxSub --> PermP["permutation_p()"]
        
        L0 --> XOR
        PermP --> XOR["XOR_WITH_SAVED_LEFT_RIGHT"]
        
        XOR --> |"R1"| R1["New Right Half (R1)"]
        R0 --> |"L1"| L1["New Left Half (L1)"]
        
        L1 --> |"..."| Rounds["Rounds 2-15"]
        R1 --> |"..."| Rounds
        
        Rounds --> |"L16"| L16["L16"]
        Rounds --> |"R16"| R16["R16"] 
        
        L16 --> Swap["Swap"]
        R16 --> Swap
        
        Swap --> FinalPerm["final_permutation()"]
        FinalPerm --> Ciphertext["Ciphertext"]
    end
```

Sources: [scared/des/base.py:696-737](), [scared/des/base.py:442-476](), [scared/des/base.py:479-499](), [scared/des/base.py:501-523](), [scared/des/base.py:526-543](), [scared/des/base.py:546-598](), [scared/des/base.py:660-693]()

### Key Schedule

The key schedule process generates the 16 round keys used in the DES algorithm:

```mermaid
flowchart TD
    Key["Master Key (64 bits)"] --> PC1["Apply PC1 (56 bits)"]
    PC1 --> Split["Split into C0, D0 (28 bits each)"]
    
    Split --> |"C0"| C0["C0"]
    Split --> |"D0"| D0["D0"]
    
    C0 --> LS1["Left Shift"]
    D0 --> LS1
    
    LS1 --> |"C1"| C1["C1"]
    LS1 --> |"D1"| D1["D1"]
    
    C1 --> PC2_1["Apply PC2"]
    D1 --> PC2_1
    
    PC2_1 --> K1["Round Key 1 (48 bits)"]
    
    C1 --> LS2["Left Shift"]
    D1 --> LS2
    
    LS2 --> |"..."| MoreShifts["More Shifts"]
    MoreShifts --> |"C16, D16"| FinalCD["C16, D16"]
    
    FinalCD --> PC2_16["Apply PC2"]
    PC2_16 --> K16["Round Key 16 (48 bits)"]
```

Sources: [scared/des/base.py:297-354]()

## Core Functions and API

The DES implementation provides several key functions for encryption, decryption, and key operations:

### Encryption and Decryption

The main API functions for encryption and decryption are:

- `encrypt(plaintext, key, at_round=None, after_step=Steps.FINAL_PERMUTATION, at_des=None)`
- `decrypt(ciphertext, key, at_round=None, after_step=Steps.FINAL_PERMUTATION, at_des=None)`

These functions support:
- Multiple DES modes (classic DES, TDES2, TDES3)
- Multiple plaintexts with one key
- One plaintext with multiple keys
- Multiple plaintexts and keys associated by pairs
- Stopping at any desired round, step, or DES operation

Sources: [scared/des/base.py:696-737](), [scared/des/base.py:739-779]()

### Key Operations

Key-related functions include:

- `key_schedule(key, interrupt_after_round=15)`: Computes the DES key schedule
- `get_master_key(round_key, nb_round, plaintext, expected_ciphertext)`: Retrieves the DES master key from a round key

Sources: [scared/des/base.py:297-354](), [scared/des/base.py:357-389]()

### Round Functions

The implementation provides access to individual operations within the DES rounds:

| Function | Description |
|----------|-------------|
| `initial_permutation(state)` | Computes DES initial permutation (IP) resulting in L0R0 |
| `expansive_permutation(state)` | Expands the right half (4 bytes) to 8×6-bit words |
| `add_round_key(state, keys)` | XORs the state with round keys |
| `sboxes(state)` | Applies the 8 S-box substitutions to 6-bit inputs |
| `permutation_p(state)` | Applies the P permutation after S-boxes |
| `inv_permutation_p(state)` | Applies the inverse P permutation |
| `final_permutation(state)` | Performs the final permutation on R16L16 |

Sources: [scared/des/base.py:442-693]()

## Internal Implementation Details

The core of the DES implementation is the `_ParametricCipher` class, which provides a flexible framework for executing the cipher operations with parametric control.

### _ParametricCipher Class

This internal class implements the core DES logic with flexible control over:
- Which round to stop at
- Which step within a round to stop at
- Which DES operation to stop at (for TDES)
- Encryption or decryption mode

The class defines several predefined round structures:
- `FIRST_ROUND`: The first round with initial permutation
- `ROUND`: Standard middle rounds
- `LAST_ROUND`: The last round before final permutation
- `FINAL_ROUND`: The final round with final permutation

Sources: [scared/des/base.py:782-959]()

## Integration with Side-Channel Analysis

The DES implementation is designed to integrate with the side-channel analysis framework by providing detailed access to intermediate state values.

```mermaid
flowchart LR
    subgraph "Side-Channel Analysis"
        Container["Container"]
        SelectionFunctions["Selection Functions"]
        Attack["Attack"]
        Distinguisher["Distinguisher"]
    end
    
    subgraph "DES Implementation"
        Encrypt["encrypt()"]
        Decrypt["decrypt()"]
        IntermediateStates["Intermediate States"]
    end
    
    Encrypt --> |"Provides"| IntermediateStates
    Decrypt --> |"Provides"| IntermediateStates
    IntermediateStates --> |"Used by"| SelectionFunctions
    SelectionFunctions --> Attack
    Attack --> Distinguisher
    Container --> Attack
```

Sources: [scared/des/base.py:696-737](), [scared/des/base.py:739-779]()

The parameters `at_round` and `after_step` in the `encrypt` and `decrypt` functions allow analysts to target specific operations within the DES algorithm, enabling the collection of power trace data at precise points for side-channel attacks.

## Performance Considerations

The implementation uses NumPy arrays for efficient processing of multiple plaintexts and keys in parallel. The batch processing capabilities enable efficient side-channel analysis with large datasets.

Key performance features:
- Vectorized operations with NumPy
- Support for parallel encryption/decryption of multiple inputs
- Efficient key schedule computation
- Optimized S-box lookups and permutations

Sources: [scared/des/base.py:298-354](), [scared/des/base.py:696-737]()

## Conclusion

The DES implementation in the `scared` framework provides a comprehensive, flexible, and efficient implementation of the DES algorithm and its variants. It is specifically designed for side-channel analysis, offering detailed access to intermediate states and supporting various modes of operation. The implementation follows the standard DES specification while providing additional features for security analysis and research.

---

# Page: Signal Processing

# Signal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/signal_processing/peaks_detection.py](scared/signal_processing/peaks_detection.py)
- [scared/synchronization.py](scared/synchronization.py)
- [tests/signal_processing/test_peaks_detection.py](tests/signal_processing/test_peaks_detection.py)
- [tests/test_synchronization.py](tests/test_synchronization.py)

</details>



## Purpose and Scope

The Signal Processing module provides utilities for analyzing, manipulating, and synchronizing side-channel attack trace data. This module includes functions for peak detection, interval recognition, data extraction around specific points of interest, and trace synchronization. These capabilities are essential for preparing raw signal data for further analysis in side-channel attacks.

## Overview

The Signal Processing functionality in scared is organized into two main components:

```mermaid
graph TD
    subgraph "Signal Processing"
        PeaksDetection["Peaks Detection"]
        Synchronization["Synchronization"]
    end
    
    subgraph "Peaks Detection Functions"
        FindPeaks["find_peaks()"]
        FindWidth["find_width()"]
        Extract["extract_around_indexes()"]
    end
    
    subgraph "Synchronization"
        SynchronizerClass["Synchronizer Class"]
        ErrorHandling["Error Handling"]
    end
    
    PeaksDetection --> FindPeaks
    PeaksDetection --> FindWidth
    PeaksDetection --> Extract
    
    Synchronization --> SynchronizerClass
    Synchronization --> ErrorHandling
```

Sources: [scared/signal_processing/peaks_detection.py:1-184](), [scared/synchronization.py:1-199]()

## Peaks Detection

The Peaks Detection module provides functions for identifying important features in signal data, which is critical for analyzing side-channel attack traces.

### Finding Peaks

The `find_peaks` function detects local maxima in one-dimensional signal data:

```mermaid
graph LR
    SignalData["1D Signal Data"] --> FindPeaks["find_peaks()"]
    FindPeaks --> Parameters["Parameters:
    - min_peak_distance
    - min_peak_height"]
    FindPeaks --> PeaksArray["Array of peak indices"]
```

**Usage Example:**
```python
import numpy as np
from scared.signal_processing import find_peaks

# Sample signal data
data = np.zeros(100)
data[[20, 40, 60]] = 20  # Create peaks at specific positions

# Find peaks with minimum distance of 10 samples and minimum height of 15
peaks = find_peaks(data, min_peak_distance=10, min_peak_height=15)
# Result: array([20, 40, 60])
```

The function first identifies all potential peaks (local maxima) in the data, filters those that meet the minimum height threshold, and then applies a minimum distance constraint to select representative peaks.

Sources: [scared/signal_processing/peaks_detection.py:10-47]()

### Finding Windows/Intervals

The `find_width` function detects intervals (windows) in signal data where values exceed a specified threshold for a minimum width:

```mermaid
graph LR
    SignalData["1D Signal Data"] --> FindWidth["find_width()"]
    
    FindWidth --> Direction["Direction:
    - POSITIVE (humps)
    - NEGATIVE (hollows)"]
    
    FindWidth --> Parameters["Parameters:
    - threshold
    - min_width
    - max_width (optional)
    - delta (optional)"]
    
    FindWidth --> Intervals["Array of intervals [start, end]"]
```

The `Direction` enum provides two options:
- `POSITIVE`: Detects "humps" in the signal (pattern ___|--|___)
- `NEGATIVE`: Detects "hollows" in the signal (pattern ---|__|---)

**Usage Example:**
```python
import numpy as np
from scared.signal_processing import find_width, Direction

# Sample signal data with positive intervals
data = np.zeros(100)
data[15:25] = 1    # First interval
data[50:70] = 1    # Second interval

# Find positive intervals with minimum width of 5
intervals = find_width(data, Direction.POSITIVE, threshold=0.5, min_width=5)
# Result: array([[15, 25], [50, 70]])
```

Sources: [scared/signal_processing/peaks_detection.py:50-117]()

### Extracting Signal Segments

The `extract_around_indexes` function allows extracting segments of signal data around specific points of interest:

```mermaid
graph LR
    SignalData["1D Signal Data"] --> Extract["extract_around_indexes()"]
    
    Extract --> Indexes["Array of indexes"]
    Extract --> Window["Window size:
    - before
    - after"]
    
    Extract --> Mode["ExtractMode:
    - STACK
    - CONCATENATE
    - AVERAGE"]
    
    Extract --> ExtractedData["Extracted data segments"]
```

The `ExtractMode` enum provides three options for handling the extracted segments:
- `STACK`: Returns a 2D array where each row is an extracted segment
- `CONCATENATE`: Returns all segments concatenated into a 1D array
- `AVERAGE`: Returns the average of all extracted segments

**Usage Example:**
```python
import numpy as np
from scared.signal_processing import extract_around_indexes, ExtractMode

# Sample signal data
data = np.random.rand(100)
indexes = np.array([20, 40, 60])  # Points of interest

# Extract 5 samples before and 3 after each index, and stack them
extracted = extract_around_indexes(data, indexes, before=5, after=3, 
                                  mode=ExtractMode.STACK)
# Result: array with shape (3, 9) - 3 segments, each 9 samples long
```

Sources: [scared/signal_processing/peaks_detection.py:120-183]()

## Synchronization

The Synchronization module provides a high-level interface for aligning traces, which is crucial for accurate side-channel analysis.

### Synchronizer Class

The `Synchronizer` class applies a user-defined synchronization function to each trace in a trace set:

```mermaid
graph TD
    subgraph "Synchronizer Class"
        Init["Initialize:
        - input_ths
        - output
        - function"]
        
        Methods["Methods:
        - check()
        - run()
        - report()"]
    end
    
    Input["TraceHeaderSet (Input)"] --> Init
    Init --> Function["Synchronization Function"]
    Init --> Output["Output: File or TraceHeaderSet"]
    
    Function --> TraceObject["trace_object"]
    Function --> Parameters["Additional parameters"]
    
    Methods --> Check["Test on random traces"]
    Methods --> Run["Process all traces"]
    Methods --> Report["Display statistics"]
```

**Synchronization Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant Sync as Synchronizer
    participant Func as Sync Function
    participant Input as Input TraceHeaderSet
    participant Output as Output TraceHeaderSet
    
    User->>Sync: Initialize(input_ths, output, function)
    User->>Sync: check(nb_traces=5)
    Sync->>Input: Get random traces
    
    loop For each test trace
        Sync->>Func: Apply(trace_object)
        Func-->>Sync: Return synchronized data
    end
    
    Sync-->>User: Return test results
    
    User->>Sync: run()
    
    loop For each trace in input_ths
        Sync->>Input: Get next trace
        Sync->>Func: Apply(trace_object)
        Func-->>Sync: Return synchronized data
        Sync->>Output: Write synchronized trace
    end
    
    Sync-->>User: Return output TraceHeaderSet
    User->>Sync: report()
    Sync-->>User: Display statistics
```

**Usage Example:**
```python
import estraces
from scared import Synchronizer

# Load trace set
input_ths = estraces.read_ths_from_ets_file("traces.ets")

# Define synchronization function
def sync_function(trace_object, reference_trace=None):
    # Apply synchronization algorithm
    # ...
    return synchronized_data

# Create and run synchronizer
synchronizer = Synchronizer(
    input_ths=input_ths,
    output="synchronized_traces.ets",
    function=sync_function,
    reference_trace=reference_trace  # Additional parameter passed to sync_function
)

# Test on a few traces first
test_results = synchronizer.check(nb_traces=5)

# Run synchronization on all traces
out_ths = synchronizer.run()

# Display statistics
synchronizer.report()
```

Sources: [scared/synchronization.py:69-199]()

### Error Handling

The Synchronization module provides specific error classes and handling mechanisms:

- `ResynchroError`: Raised within a synchronization function to reject a trace
- `SynchronizerError`: General synchronization error class
- `_ErrorCounter`: Internal class to track consecutive errors and warn when too many occur

```mermaid
graph LR
    SyncFunction["Synchronization Function"] --> Success["Return synchronized data"]
    SyncFunction --> Reject["Raise ResynchroError"]
    
    Reject --> ErrorTracking["_ErrorCounter"]
    ErrorTracking --> Warning["Warn if too many consecutive errors"]
    
    Success --> WriteTrace["Write to output"]
```

The synchronization process maintains counters for both processed traces and successfully synchronized traces, allowing for calculation of the success rate.

Sources: [scared/synchronization.py:31-67]()

## Integration with the Analysis Framework

Signal processing functions are typically used in the early stages of the side-channel analysis workflow:

```mermaid
graph LR
    subgraph "Signal Processing"
        PeaksDetect["Peak Detection"]
        Synchronize["Trace Synchronization"]
    end
    
    subgraph "Analysis Framework"
        Container["Container"]
        Preprocess["Preprocessing"]
        Attack["Attack Class"]
    end
    
    RawTraces["Raw Traces"] --> PeaksDetect
    RawTraces --> Synchronize
    
    PeaksDetect --> SyncFunc["Synchronization Function"]
    SyncFunc --> Synchronize
    
    Synchronize --> Container
    Container --> Preprocess
    Preprocess --> Attack
```

The signal processing capabilities in scared provide powerful tools for preparing raw signal data for side-channel analysis. The peaks detection functions help identify important features in signals, while the synchronization framework enables alignment of traces to improve attack effectiveness.

Sources: [scared/signal_processing/peaks_detection.py:1-184](), [scared/synchronization.py:1-199]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [docs/source/CONTRIBUTING.md](docs/source/CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides essential information for developers who want to contribute to the `scared` framework. It covers development setup, contribution workflow, code standards, and the CI/CD pipeline. For information about the architecture and components of the framework, see [Architecture](#3), and for details about specific components, refer to the corresponding pages in [Core Components](#4).

## Development Environment Setup

### Requirements

To contribute to `scared`, you need:

- Python 3.6 or higher
- setuptools 0.40 or greater
- Git for version control

### Installation for Development

To set up your development environment:

1. Clone the repository
2. Install in development mode:

```bash
pip install -e .
```

This allows you to modify the code and see changes immediately without reinstalling.

Sources: [CONTRIBUTING.md:125-129]()

## Contributing Process

The contribution workflow follows a standard GitHub/GitLab flow:

```mermaid
flowchart TD
    A["Create Issue"] --> B["Fork Repository"]
    B --> C["Create Branch"]
    C --> D["Implement Changes"]
    D --> E["Run Tests"]
    E --> F["Update Documentation"]
    F --> G["Submit Merge Request"]
    G --> H["Code Review"]
    H --> I["Apply Feedback"]
    I --> J["Merge"]

    style A stroke-width:2px
    style J stroke-width:2px
```

### Key Steps in the Contribution Process

1. **Issue Creation**: All development should relate to an existing issue
2. **Branch Creation**: Create a branch that references the issue number
3. **Implementation**: Make changes with frequent small commits
4. **Testing**: Ensure all tests pass, including new tests for your changes
5. **Documentation**: Update docstrings and documentation as needed
6. **Merge Request**: Submit a merge request to the main repository's master branch

Sources: [CONTRIBUTING.md:67-77](), [CONTRIBUTING.md:105-111]()

### Merge Request Checklist

For a merge request to be accepted:

- [ ] Related issue is documented and qualified
- [ ] Development is finished (pipeline passing) with tests
- [ ] Docstrings are updated if needed
- [ ] Documentation is updated if relevant
- [ ] Commit message follows conventional commit format
- [ ] Approval by a maintainer is obtained

Sources: [CONTRIBUTING.md:78-87]()

## Code Standards

### Style Guidelines

The project follows the Python standards defined by PEP8 with some exceptions:

- Maximum line length is 160 characters
- Code should be linted with `flake8`, `pep8-naming`, and `flake8-docstrings`
- The linter configuration is in the `.flake8` file

Sources: [CONTRIBUTING.md:155-158]()

### Docstrings

All public APIs must be documented following PEP257 and Google style conventions:

```python
def example_function(param1, param2):
    """Short description of the function.
    
    Longer description explaining details.
    
    Args:
        param1 (type): Description of param1.
        param2 (type): Description of param2.
        
    Returns:
        type: Description of return value.
        
    Raises:
        ExceptionType: When and why exception is raised.
    """
```

Documentation is generated using Sphinx, which supports Google-style docstrings.

Sources: [CONTRIBUTING.md:161-171]()

## Testing Framework

The project uses pytest for testing. To run the test suite:

```bash
pytest
```

### Testing Guidelines

- Tests should reflect the organization of the source code
- New features require corresponding tests
- Tests should be comprehensive and cover edge cases
- Use numpy compressed array files (.npz) for test data when appropriate

```mermaid
flowchart LR
    A["Write Tests"] --> B["Implement Feature"]
    B --> C["Run Tests"]
    C --> D{Tests Pass?}
    D -->|Yes| E["Submit Code"]
    D -->|No| B
    
    style A stroke-width:2px
    style E stroke-width:2px
```

Sources: [CONTRIBUTING.md:132-152]()

## CI/CD Pipeline

The `scared` framework uses a GitLab CI/CD pipeline for continuous integration and deployment.

### Pipeline Stages

```mermaid
flowchart LR
    A["Lint"] --> B["Test"]
    B --> C["Build"]
    C --> D["Deploy"]
    
    subgraph "Test Stage"
    B1["Python 3.6"]
    B2["Python 3.7"]
    B3["Python 3.8"]
    B4["Python 3.9"]
    end
    
    subgraph "Build Stage"
    C1["PyPI Source"]
    C2["PyPI Wheel"]
    C3["Conda Package"]
    C4["Documentation"]
    end
    
    subgraph "Deploy Stage"
    D1["PyPI Upload"]
    D2["Conda Upload"]
    D3["Pages Deployment"]
    end
    
    B --> B1 & B2 & B3 & B4
    C --> C1 & C2 & C3 & C4
    D --> D1 & D2 & D3
    
    style A stroke-width:2px
    style D stroke-width:2px
```

### CI/CD Components

| Stage | Purpose | Scripts | Trigger |
|-------|---------|---------|---------|
| Lint | Code quality checks | flake8, pep8-naming, flake8-docstrings | Every commit |
| Test | Run tests on multiple Python versions | pytest | Every commit |
| Build | Create distribution packages | sdist, bdist_wheel, conda build | Tags only |
| Deploy | Publish to PyPI and Conda | twine upload, anaconda upload | Manual on tags |

Sources: [.gitlab-ci.yml:3-7](), [.gitlab-ci.yml:9-16](), [.gitlab-ci.yml:18-52](), [.gitlab-ci.yml:54-124]()

## Documentation

Documentation for `scared` is built using Sphinx with support for Markdown through myst-parser.

### Building Documentation

To build the documentation locally:

1. Install required dependencies:
   ```bash
   conda install -c conda-forge myst-parser
   ```

2. Navigate to the docs directory and run the build script:
   ```bash
   cd docs
   ./build_doc.sh
   ```

The documentation will be generated in the `public` directory.

Sources: [.gitlab-ci.yml:125-138]()

### Documentation Structure

The documentation is organized in the `docs/` directory:
- Source files in `docs/source/`
- Markdown files for general guides
- API documentation generated from docstrings

## Building and Distribution

### Building for PyPI

To build the package for PyPI:

1. Install build requirements:
   ```bash
   pip install -U pip setuptools wheel
   ```

2. Build the package:
   ```bash
   python setup.py bdist_wheel
   ```

3. The built packages will be in the `dist/` directory

Sources: [CONTRIBUTING.md:173-179](), [pyproject.toml:1-7]()

### Building for Conda

To build the package for Conda:

1. Create a build environment:
   ```bash
   conda create -n buildenv python=3.6 conda-build conda-verify
   ```

2. Configure and build:
   ```bash
   conda config --add channels eshard
   conda build --output_folder out .recipe
   ```

3. The built packages will be in the `out/` directory

Sources: [CONTRIBUTING.md:181-188]()

## Code Organization

The `scared` framework is organized into several key modules:

```mermaid
graph TD
    A["scared"] --> B["container"]
    A --> C["distinguishers"]
    A --> D["selection_functions"]
    A --> E["preprocesses"]
    A --> F["analysis"]
    A --> G["crypta"]
    A --> H["signal_processing"]
    
    C --> C1["dpa"]
    C --> C2["cpa"]
    C --> C3["partitioned"]
    C --> C4["mia"]
    C --> C5["template"]
    
    G --> G1["aes"]
    G --> G2["des"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Understanding this structure is essential for contributions as it helps locate the appropriate module for modifications.

Sources: [MANIFEST.in:1-2]()

## Getting Help

If you have questions or need help, you can reach out to the core contributors at scared@eshard.com.

For bug reports or feature requests, use the issue tracker on the repository, following the guidelines in the contribution guide.

Sources: [CONTRIBUTING.md:30-32](), [CONTRIBUTING.md:47-57]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [docs/source/CONTRIBUTING.md](docs/source/CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline implemented for the `scared` framework. The CI/CD pipeline automates the testing, building, and deployment processes, ensuring code quality and facilitating efficient releases. This page focuses on the technical implementation of the pipeline and its various stages. For information about general contribution guidelines, see [Contributing Guidelines](#7.2).

## Pipeline Overview

The CI/CD pipeline is implemented using GitLab CI/CD and is defined in the `.gitlab-ci.yml` file at the repository root. The pipeline runs on a `continuumio/miniconda3` Docker image and consists of four main stages.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        direction TB
        A["Lint Stage"] --> B["Test Stage"]
        B --> C["Build Stage"]
        C --> D["Deploy Stage"]
    end

    subgraph "Lint Stage"
        A1["Code Quality Check"]
        A2["Documentation Standards"]
    end

    subgraph "Test Stage"
        B1["Python 3.6 Tests"]
        B2["Python 3.7 Tests"]
        B3["Python 3.8 Tests"]
        B4["Python 3.9 Tests"]
    end

    subgraph "Build Stage"
        C1["PyPI Source"]
        C2["PyPI Wheel"]
        C3["Conda Package (Dev)"]
        C4["Conda Package (Prod)"]
        C5["Documentation"]
    end

    subgraph "Deploy Stage"
        D1["PyPI Deployment"]
        D2["Conda Deployment"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    D --> D1
    D --> D2
```

Sources: [.gitlab-ci.yml:3-7]()

## Pipeline Stages

### Lint Stage

The lint stage checks code quality, ensuring that all code follows the project's style guidelines and documentation standards.

```mermaid
flowchart LR
    A["flake8"] --> B["Code Quality Check"]
    C["pydocstyle"] --> D["Documentation Check"]
    E["pep8-naming"] --> F["Naming Conventions"]
    G["flake8-docstrings"] --> D
```

**Pipeline Configuration:**
- Uses Python 3.9 environment
- Installs required linting tools: pydocstyle, flake8, pep8-naming, and flake8-docstrings
- Runs flake8 with configurations from `.flake8` file

Sources: [.gitlab-ci.yml:9-16]()

### Test Stage

The test stage runs the test suite on multiple Python versions to ensure compatibility. Tests are executed using pytest via the `setup.py test` command.

```mermaid
flowchart TD
    A["Test Stage"] --> B["Python 3.6 Tests"]
    A --> C["Python 3.7 Tests"]
    A --> D["Python 3.8 Tests"]
    A --> E["Python 3.9 Tests"]
    
    B --> F["setup.py test"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Test Execution"]
```

**Pipeline Configuration:**
- Creates separate conda environments for each Python version (3.6, 3.7, 3.8, 3.9)
- Runs test suite in each environment independently
- Uses `setup.py test -v` command for verbose test execution

Sources: [.gitlab-ci.yml:18-52]()

### Build Stage

The build stage prepares distribution packages and documentation for deployment. It has several jobs that run conditionally based on the context (tag vs. branch).

#### PyPI Build Jobs

```mermaid
flowchart LR
    A["PyPI Source Build"] --> B["sdist"]
    C["PyPI Wheel Build"] --> D["bdist_wheel"]
    
    B --> E["Source Archive\n(dist/*.tar.gz)"]
    D --> F["Wheel Package\n(dist/*.whl)"]
```

**Pipeline Configuration:**
- `build:pypi:src`: Creates source distribution using `python setup.py sdist`
- `build:pypi:wheel`: Creates wheel distribution using `python setup.py bdist_wheel`
- Both jobs run only when a tag is pushed
- Build artifacts are stored in the `dist/` directory

Sources: [.gitlab-ci.yml:54-74]()

#### Conda Build Jobs

```mermaid
flowchart TD
    A["Conda Build Jobs"] --> B["Development Build"]
    A --> C["Production Build"]
    
    B --> D["conda-build dev"]
    C --> E["conda-build prod"]
    
    D --> F["Package (dev)\n(.recipe/out/*/*.tar.bz2)"]
    E --> G["Package (prod)\n(.recipe/out/*/*.tar.bz2)"]
```

**Pipeline Configuration:**
- `build-dev:conda`: Creates development conda package from `.recipe/dev` directory
- `build:conda`: Creates production conda package from `.recipe/prod` directory
- Production build runs only when a tag is pushed
- Build artifacts are stored in `.recipe/out/` directory

Sources: [.gitlab-ci.yml:86-108]()

#### Documentation Build Job

Documentation is built using Sphinx and stored as GitLab Pages.

**Pipeline Configuration:**
- Uses Python 3.6 and myst-parser
- Runs `build_doc.sh` script in the `docs` directory
- Artifacts are stored in the `public/` directory
- Runs only when a tag is pushed

Sources: [.gitlab-ci.yml:125-138]()

### Deploy Stage

The deploy stage publishes built packages to PyPI and Conda repositories. All deployment jobs are manual and require explicit approval.

```mermaid
flowchart LR
    A["Deploy Stage"] --> B["PyPI Deployment"]
    A --> C["Conda Deployment"]
    
    B --> D["twine upload"]
    C --> E["anaconda upload"]
    
    D --> F["PyPI Repository"]
    E --> G["Anaconda Repository"]
```

**Pipeline Configuration:**
- `deploy:pypi`: Uploads source and wheel packages to PyPI using twine
- `deploy:conda`: Uploads conda packages to Anaconda repository
- Both jobs require manual intervention (`when: manual`)
- Both jobs run only when a tag is pushed

Sources: [.gitlab-ci.yml:76-85](), [.gitlab-ci.yml:110-123]()

## Environment Variables and Secrets

The CI/CD pipeline uses several environment variables that need to be configured in the GitLab CI/CD settings:

| Variable | Purpose | Used In |
|----------|---------|---------|
| `PYPI_REPOSITORY` | URL for PyPI repository | `deploy:pypi` job |
| `PYPI_USERNAME` | Username for PyPI authentication | `deploy:pypi` job |
| `PYPI_PWD` | Password for PyPI authentication | `deploy:pypi` job |
| `ANACONDA_CHANNEL` | Conda channel to use for dependencies | Conda build jobs |
| `ANACONDA_USERNAME` | Username for Anaconda authentication | `deploy:conda` job |
| `ANACONDA_PWD` | Password for Anaconda authentication | `deploy:conda` job |

Sources: [.gitlab-ci.yml:83-84](), [.gitlab-ci.yml:91-92](), [.gitlab-ci.yml:101-102](), [.gitlab-ci.yml:114-117]()

## Release Process

The CI/CD pipeline is designed to support a tag-based release workflow:

1. Development work is done on feature branches
2. When changes are ready to be released:
   - Version information is updated
   - A tag is created
   - The tag is pushed to the repository
3. The CI/CD pipeline automatically:
   - Runs linting and tests
   - Builds PyPI and Conda packages
   - Builds documentation
4. Manual approval is required for deployment to package repositories

Tags trigger the build of production packages and enable the deployment jobs, which means only tagged commits can be deployed to production repositories.

Sources: [.gitlab-ci.yml:59-60](), [.gitlab-ci.yml:70-71](), [.gitlab-ci.yml:78-79](), [.gitlab-ci.yml:104-105]()

## Build Dependencies

The CI/CD pipeline requires specific dependencies to build the project:

```mermaid
flowchart TD
    A["Build Dependencies"] --> B["setuptools (≥40.0)"]
    A --> C["wheel"]
    A --> D["numpy"]
    
    E["Lint Dependencies"] --> F["pydocstyle (<4)"]
    E --> G["flake8"]
    E --> H["pep8-naming"]
    E --> I["flake8-docstrings"]
    
    J["Documentation Dependencies"] --> K["myst-parser"]
```

The core build dependencies are defined in `pyproject.toml`, while other dependencies are installed during the pipeline execution.

Sources: [pyproject.toml:1-6](), [.gitlab-ci.yml:15-16](), [.gitlab-ci.yml:129-130]()

## Customizing the Pipeline

Contributors who need to modify the CI/CD pipeline should focus on the `.gitlab-ci.yml` file. Common modifications might include:

1. Adding support for new Python versions
2. Adding new test environments
3. Modifying build configurations
4. Adding new deployment targets

All changes to the CI/CD pipeline should be thoroughly tested in a branch before being merged to master.

Sources: [.gitlab-ci.yml](), [docs/source/CONTRIBUTING.md:66-89]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab/issue_templates/bug.md](.gitlab/issue_templates/bug.md)
- [.gitlab/issue_templates/doc.md](.gitlab/issue_templates/doc.md)
- [.gitlab/issue_templates/feature.md](.gitlab/issue_templates/feature.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)

</details>



## Purpose and Scope

This page provides comprehensive guidelines for contributing to the scared project. It outlines the various ways to contribute, the process for submitting changes, and the technical requirements that all contributions must meet. These guidelines help ensure that contributions are in line with the project's standards and that the contribution process runs smoothly for all participants.

For information about the CI/CD pipeline, see [CI/CD Pipeline](#7.1). For details on documentation standards and building documentation, see [Documentation](#7.3).

## Code of Conduct

All contributors to the scared project must adhere to a simple but important code of conduct:

- Be kind
- Be respectful

Sources: [CONTRIBUTING.md:34-40]()

## Contribution Workflow

The following diagram illustrates the general workflow for contributing to the scared project:

```mermaid
flowchart TD
    A["Identify Issue"] --> B["Check Existing Issues/MRs"]
    B --> C{"Issue Exists?"}
    C -->|"Yes"| D["Join Discussion"]
    C -->|"No"| E["Create New Issue"]
    D --> F["Begin Work"]
    E --> F
    F --> G["Fork Repository"]
    G --> H["Create Branch"]
    H --> I["Implement Changes"]
    I --> J["Run Tests"]
    J --> K{"Tests Pass?"}
    K -->|"No"| I
    K -->|"Yes"| L["Submit Merge Request"]
    L --> M["Code Review"]
    M --> N{"Changes Requested?"}
    N -->|"Yes"| O["Address Feedback"]
    O --> J
    N -->|"No"| P["Merge Approved"]
```

Sources: [CONTRIBUTING.md:66-77](), [CONTRIBUTING.md:101-111]()

## Types of Contributions

### Bug Reports

Bug reports are essential for improving the quality of the scared framework. Before submitting a new bug report:

1. Check the GitLab issues (both open and closed) to ensure the bug hasn't already been reported
2. Use the designated bug report template
3. Provide a detailed reproduction scenario with all contextual elements

The bug report template requires the following information:
- Summary of the bug
- Steps to reproduce
- Current behavior vs. expected behavior
- Library version and dependencies
- Relevant screenshots or logs
- Possible fixes (if applicable)

Sources: [CONTRIBUTING.md:47-51](), [.gitlab/issue_templates/bug.md:1-26]()

### Feature Requests

Feature requests should be submitted through the GitLab issue tracker using the feature request template. When submitting a feature request:

1. Provide a clear summary of the feature
2. Explain the context and rationale for the feature
3. Describe example usage scenarios

Note that not all feature requests will be accepted. The core maintainers will evaluate each request based on project goals and available resources.

Sources: [CONTRIBUTING.md:53-57](), [.gitlab/issue_templates/feature.md:1-19]()

### Documentation Contributions

Documentation improvements are always welcome. The documentation files are located in the `docs/` directory and use Markdown format with Sphinx for generating the full documentation.

When contributing to documentation:
- Follow the existing style of documentation files
- Use single-quoted strings in Python code examples
- Ensure accuracy and clarity

Sources: [CONTRIBUTING.md:59-63](), [.gitlab/issue_templates/doc.md:1-18]()

### Code Contributions

Code contributions form the core of project development. The following sections detail the process and requirements for submitting code changes.

## Code Contribution Process

```mermaid
stateDiagram-v2
    [*] --> Fork
    Fork --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> Pass
    Test --> Fail
    Fail --> Develop
    Pass --> MergeRequest
    MergeRequest --> Review
    Review --> ApprovalChecklist
    ApprovalChecklist --> Approved
    ApprovalChecklist --> ChangesRequested
    ChangesRequested --> Develop
    Approved --> Merged
    Merged --> [*]

    state Develop {
        [*] --> WriteCode
        WriteCode --> WriteDocs
        WriteDocs --> [*]
    }

    state ApprovalChecklist {
        [*] --> "Related issue documented"
        "Related issue documented" --> "Tests included"
        "Tests included" --> "Docstrings updated"
        "Docstrings updated" --> "Documentation updated"
        "Documentation updated" --> "Conventional commit message"
        "Conventional commit message" --> "Maintainer approval"
        "Maintainer approval" --> [*]
    }
```

Sources: [CONTRIBUTING.md:66-77](), [CONTRIBUTING.md:78-88]()

### Steps for Submitting Code

1. Fork the repository on GitLab
2. Run the tests to ensure they pass on your system
3. Write tests demonstrating your bug fix or feature
4. Make your changes and add yourself to the AUTHORS file
5. Run the entire test suite again to confirm all tests pass
6. Send a GitLab Merge Request to the main repository's master branch

Sources: [CONTRIBUTING.md:66-77]()

### Merge Request Approval Checklist

For your merge request to be accepted, it must meet the following criteria:

- [ ] Related issue is documented and qualified
- [ ] Development is complete with pipeline passing and includes new/modified tests
- [ ] Docstrings have been updated if needed
- [ ] Documentation is updated if relevant
- [ ] A commit message following [conventional commit](https://www.conventionalcommits.org/) format is provided
- [ ] Approval by one of the maintainers is obtained

Sources: [CONTRIBUTING.md:78-88]()

### Code Review Process

All contributions undergo code review before being merged. You should implement any feedback received during the review process unless you have strong objections. If you disagree with review feedback, make your case clearly and calmly. If after discussion the feedback still applies, you must either apply it or withdraw your contribution.

Sources: [CONTRIBUTING.md:90-93]()

### Guidance for New Contributors

If you're new to open source, welcome! Don't hesitate to contact a maintainer for help with the contribution process. Early feedback is valuable, so feel free to submit an unfinished version of your contribution to get guidance on your approach.

Recommended workflow for new contributors:
1. Identify or create an issue on GitLab
2. Checkout the project
3. Create a branch referencing the issue number
4. Commit small changes frequently (aim for at least 2 commits per day)
5. Push changes daily
6. Request review when work is complete

Sources: [CONTRIBUTING.md:95-111]()

## Development Guidelines

### Python Requirements

All developments should be compatible with **Python 3.6+**. To set up a development environment:

1. Ensure you have setuptools 0.40 or greater (`pip install -U pip setuptools`)
2. Install the library in development mode with `pip install -e .`

Sources: [CONTRIBUTING.md:117-129]()

### Test Suite

The project uses pytest for testing. To run all tests, execute:

```bash
pytest
```

Test organization should mirror the source code structure for clarity. Create appropriate folder hierarchies to keep everything organized.

Sources: [CONTRIBUTING.md:131-141]()

### Working with Test Data

For test modules using numpy arrays, compressed `.npz` files are used to save space. To add a new array to an existing file:

```python
my_dict = dict(numpy.load('tests/samples/the_appropriate_file.npz'))
my_dict['my_new_array_name'] = my_new_numpy_array
numpy.savez('tests/samples/the_appropriate_file.npz', **my_dict)
```

Sources: [CONTRIBUTING.md:143-152]()

### Code Style and Formatting

The project follows PEP8 with some exceptions:
- Maximum line length is 160 characters
- Code should be linted with `flake8`, `pep8-naming`, and `flake8-docstrings`
- Configuration is in the `.flake8` file

Sources: [CONTRIBUTING.md:154-158]()

## Documentation Standards

```mermaid
graph TD
    A["Docstring Requirements"] --> B["Public API Methods"]
    A --> C["Google Style Format"]
    
    C --> D["Arguments Documentation"]
    C --> E["Return Types Documentation"]
    C --> F["Section Headers"]
    
    G["Documentation Tools"] --> H["Sphinx"]
    G --> I["Markdown"]
    
    J["Cross-Linking"] --> K["Python Domain Directives"]
    
    L["Building Documentation"] --> M["Included in Merge Request"]
```

Sources: [CONTRIBUTING.md:160-172]()

### Docstrings

All public API methods should be documented following PEP257 using Google style guide conventions:

- Document all arguments and return types 
- Use appropriate section headers supported by Sphinx
- Enhance documentation with cross-linking using Python domain directives
- Omit docstrings only for truly trivial methods where they add no value

Examples of Google style docstrings and Sphinx integration are available in the [Documentation](#7.3) section.

Sources: [CONTRIBUTING.md:160-172]()

## Building and Distribution

### Building for PyPI

To build the package for PyPI:

1. Install build requirements: `pip install -U pip setuptools wheel`
2. Run `python setup.py bdist_wheel` from the root folder
3. Find build files in the `dist/` directory

Sources: [CONTRIBUTING.md:174-179]()

### Building for Conda

To build the package for Conda:

1. Create a dedicated conda environment: `conda create -n buildenv python=3.6 conda-build conda-verify`
2. Add the eshard channel: `conda config --add channels eshard`
3. Run `conda build --output_folder out .recipe` from the root folder
4. Find build files in the `out` subdirectory

Sources: [CONTRIBUTING.md:181-188]()

## Summary of Contribution Process

The table below summarizes the key steps in the scared contribution process:

| Step | Description | Key Requirements |
|------|-------------|------------------|
| Issue Creation | Identify or create an issue | Clear problem description |
| Development | Fork, branch, and implement changes | Follow Python 3.6+ compatibility |
| Testing | Run and add tests | All tests must pass |
| Documentation | Update docstrings and docs | Google style format |
| Code Style | Format and lint code | PEP8 with 160 char line limit |
| Merge Request | Submit changes for review | Complete approval checklist |
| Review | Address feedback | Be open to constructive feedback |
| Merge | Changes merged to master | Maintainer approval required |

Sources: [CONTRIBUTING.md:1-189]()

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)

</details>



This page explains how to document code and build documentation for the `scared` framework using Sphinx. For information about contributing code to the project, see [Contributing Guidelines](#7.2).

## Documentation System Overview

The `scared` framework uses Sphinx for generating documentation from source code docstrings and standalone documentation files. Both reStructuredText (.rst) and Markdown (.md) files are supported as documentation sources.

```mermaid
graph TD
    subgraph "Documentation Sources"
        Code["Python Code with Docstrings"]
        RST["RST Files (.rst)"]
        MD["Markdown Files (.md)"]
    end
    
    subgraph "Documentation Build System"
        Sphinx["Sphinx Build Process"]
        Extensions["Sphinx Extensions"]
        Config["conf.py Configuration"]
    end
    
    subgraph "Output"
        HTML["HTML Documentation"]
        PDF["PDF Documentation"]
        Man["Manual Pages"]
    end
    
    Code --> |"autodoc extracts"| Sphinx
    RST --> |"Sphinx processes"| Sphinx
    MD --> |"myst_parser converts"| Sphinx
    
    Extensions --> Sphinx
    Config --> Sphinx
    
    Sphinx --> HTML
    Sphinx --> PDF
    Sphinx --> Man
```

Sources: [docs/source/conf.py:1-185]()

## Documentation Structure

The documentation for `scared` follows a standard Sphinx project structure, organized as follows:

```mermaid
graph TD
    Docs["docs/"] --> Source["source/"]
    Source --> ConfPy["conf.py"]
    Source --> IndexRST["index.rst (main page)"]
    Source --> API["API documentation (.rst)"]
    Source --> Guides["How-to guides (.md/.rst)"]
    Source --> Templates["_templates/ (custom templates)"]
    Source --> Static["_static/ (CSS, images)"]
```

Sources: [docs/source/conf.py:52-54](), [docs/source/conf.py:61-62]()

## Writing Documentation

### Code Documentation (Docstrings)

The `scared` framework uses Google-style docstrings as indicated by the `napoleon_google_docstring = True` setting in the configuration. This format is processed by the Napoleon extension to generate clean API documentation.

Example of a properly formatted Google-style docstring:

```python
def function(arg1, arg2):
    """Summary of function purpose.
    
    More detailed description if needed.
    
    Args:
        arg1 (int): Description of arg1
        arg2 (str): Description of arg2
        
    Returns:
        bool: Description of return value
        
    Raises:
        ValueError: Description of when this error is raised
        
    Example:
        >>> function(1, "test")
        True
    """
    # Function implementation
```

Sources: [docs/source/conf.py:33-40](), [docs/source/conf.py:50]()

### Documentation File Formats

The documentation system supports both reStructuredText (.rst) and Markdown (.md) files:

| Format | File Extension | Processed By | Best For |
|--------|---------------|--------------|----------|
| reStructuredText | .rst | Sphinx built-in | Complex documentation with advanced features |
| Markdown | .md | myst_parser extension | Simple, readable documentation |

Sources: [docs/source/conf.py:56-58]()

## Documentation Build Process

The build process combines Python docstrings with standalone documentation files to generate the complete documentation.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Sphinx as "Sphinx Build System"
    participant Extensions as "Sphinx Extensions"
    participant Output as "Documentation Output"
    
    Dev->>Sphinx: Run build command
    Sphinx->>Sphinx: Load conf.py configuration
    Sphinx->>Extensions: Load extensions
    
    par Process Documentation Sources
        Sphinx->>Sphinx: Process .rst files
        Sphinx->>Extensions: Process .md files via myst_parser
        Sphinx->>Extensions: Extract docstrings via autodoc
    end
    
    Sphinx->>Output: Generate HTML documentation
    Sphinx->>Output: Generate other formats (if configured)
    Output->>Dev: Documentation available for review
```

Sources: [docs/source/conf.py:33-41]()

## Sphinx Configuration

The documentation build process is configured in `conf.py`, which includes settings for:

1. Project information
2. Extensions
3. Theme settings (ReadTheDocs theme)
4. Documentation generation options

Key configuration parameters include:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `project` | 'scared' | Project name |
| `extensions` | [See file] | List of Sphinx extensions to use |
| `html_theme` | 'sphinx_rtd_theme' | Documentation theme (ReadTheDocs) |
| `autodoc_default_options` | [See file] | Default options for autodoc extension |
| `source_suffix` | ['.rst', '.md'] | Supported file extensions |
| `master_doc` | 'index' | Main documentation file |

Sources: [docs/source/conf.py:21-28](), [docs/source/conf.py:33-41](), [docs/source/conf.py:42](), [docs/source/conf.py:44-48](), [docs/source/conf.py:58](), [docs/source/conf.py:62]()

## Sphinx Extensions

The `scared` documentation system uses several Sphinx extensions to enhance functionality:

| Extension | Purpose |
|-----------|---------|
| `sphinx.ext.autodoc` | Automatically generates API documentation from docstrings |
| `sphinx.ext.mathjax` | Renders mathematical formulas |
| `sphinx.ext.viewcode` | Provides links to source code |
| `sphinx.ext.napoleon` | Processes Google-style docstrings |
| `sphinx_autodoc_typehints` | Includes type hints in documentation |
| `myst_parser` | Supports Markdown documentation files |

Sources: [docs/source/conf.py:33-41]()

## Building the Documentation

To build the documentation:

1. Navigate to the `docs` directory
2. Run `sphinx-build -b html source build/html`
3. The generated documentation will be available in the `build/html` directory

Additional build options:

| Build Command | Output Format |
|---------------|---------------|
| `sphinx-build -b html source build/html` | HTML |
| `sphinx-build -b latex source build/latex` | LaTeX (for PDF) |
| `sphinx-build -b man source build/man` | Man pages |

Sources: [docs/source/conf.py:109-112](), [docs/source/conf.py:138-141](), [docs/source/conf.py:148-151]()

## Documentation Best Practices

For consistent and high-quality documentation:

1. **Docstrings**:
   - Include docstrings for all public modules, functions, classes, and methods
   - Use Google-style format consistently
   - Document parameters, return values, exceptions, and examples

2. **Standalone Documentation**:
   - Keep documentation up-to-date with code changes
   - Use cross-references to connect related documentation
   - Include examples and use cases where appropriate

3. **Build Process**:
   - Test documentation builds before submitting changes
   - Check for warnings during the build process

4. **Code Coverage**:
   - Aim for 100% documentation coverage of public APIs
   - Prioritize documentation for complex components

Sources: [docs/source/conf.py:44-48](), [docs/source/conf.py:50]()