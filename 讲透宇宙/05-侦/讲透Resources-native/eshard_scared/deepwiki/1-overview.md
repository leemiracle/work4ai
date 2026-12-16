<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · page 1 Overview · fetched 2026-11-16 -->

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

