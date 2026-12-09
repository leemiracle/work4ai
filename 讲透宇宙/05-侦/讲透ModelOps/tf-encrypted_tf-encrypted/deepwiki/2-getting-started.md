<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/source/conf.py](docs/source/conf.py)
- [meta.yaml](meta.yaml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tf_encrypted/operations/secure_random/secure_random_test.py](tf_encrypted/operations/secure_random/secure_random_test.py)

</details>



This page provides installation instructions, basic setup, first examples, and development environment configuration for tf-encrypted. It covers the essential steps to get tf-encrypted running and demonstrates core functionality through practical examples.

For detailed information about the core architecture components, see [Core Architecture](#3). For model conversion workflows, see [Model Conversion](#4). For Keras integration features, see [Keras Integration](#5).

## Installation

### PyPI Installation

The simplest way to install tf-encrypted is via the official PyPI package. This method provides pre-compiled custom operations and handles all dependencies automatically.

```bash
pip install tf-encrypted
```

**System Requirements:**
- Python 3.8+ 
- TensorFlow 2.9.1+

Sources: [README.md:22-26](), [setup.py:17-23]()

### Conda Environment Setup

For better dependency management, create a dedicated conda environment:

```bash
conda create -n tfe python=3.8
conda activate tfe
conda install tensorflow notebook
pip install tf-encrypted
```

Sources: [README.md:28-35]()

### Source Installation

For development or platforms without pre-compiled packages, install from source:

```bash
git clone https://github.com/tf-encrypted/tf-encrypted.git
cd tf-encrypted
pip install -e .
make build
```

The `make build` step compiles custom TensorFlow operations required for optimal performance and security.

Sources: [README.md:37-47](), [Makefile:387]()

## Installation Workflow

```mermaid
flowchart TD
    Start["Installation Start"] --> Choice{"Installation Type?"}
    
    Choice -->|"Production Use"| PyPI["pip install tf-encrypted"]
    Choice -->|"Development"| Source["git clone + pip install -e ."]
    
    PyPI --> Verify["import tf_encrypted as tfe"]
    
    Source --> BuildOps["make build"]
    BuildOps --> CompileLibsodium["Build libsodium"]
    BuildOps --> CompileSecureRandom["Compile secure_random ops"]
    BuildOps --> CompileAux["Compile aux ops"] 
    BuildOps --> CompileInt128["Compile int128 ops"]
    BuildOps --> CompileDataset["Compile dataset ops"]
    
    CompileLibsodium --> Verify
    CompileSecureRandom --> Verify
    CompileAux --> Verify
    CompileInt128 --> Verify
    CompileDataset --> Verify
    
    Verify --> Ready["tf-encrypted Ready"]
```

Sources: [README.md:20-47](), [Makefile:280-394]()

## Basic Configuration

### Protocol Selection

tf-encrypted supports multiple secure multi-party computation protocols. The framework uses a global protocol configuration system managed through `tfe.set_protocol()` and `tfe.get_protocol()`.

```mermaid
flowchart LR
    SetProtocol["tfe.set_protocol()"] --> ProtocolInterface["Protocol Interface"]
    
    ProtocolInterface --> Pond["Pond Protocol\n(2-party + helper)"]
    ProtocolInterface --> ABY3["ABY3 Protocol\n(3-party)"] 
    ProtocolInterface --> SecureNN["SecureNN Protocol\n(3-party)"]
    
    Pond --> LocalConfig["LocalConfig\n(simulation)"]
    ABY3 --> LocalConfig
    SecureNN --> LocalConfig
    
    Pond --> RemoteConfig["RemoteConfig\n(distributed)"]
    ABY3 --> RemoteConfig  
    SecureNN --> RemoteConfig
    
    LocalConfig --> Players["Player Management\nserver0, server1, server2"]
    RemoteConfig --> Players
```

### Configuration Types

**LocalConfig**: Multi-threaded simulation on a single machine for development and testing.

**RemoteConfig**: Distributed execution across multiple machines for production deployments.

Sources: Architecture diagrams provided, [tf_encrypted/__init__.py]() (protocol management functions)

## First Examples

### Basic Matrix Multiplication

The following example demonstrates core tf-encrypted functionality using both eager execution and graph compilation:

```python
import tensorflow as tf
import tf_encrypted as tfe

@tfe.local_computation('input-provider')
def provide_input():
    # normal TensorFlow operations can be run locally
    # as part of defining a private input, in this
    # case on the machine of the input provider
    return tf.ones(shape=(5, 10))

# provide inputs
w = tfe.define_private_variable(tf.ones(shape=(10,10)))
x = provide_input()

# eager execution
y = tfe.matmul(x, w)
res = y.reveal().to_native()

# build graph and run graph
@tfe.function
def matmul_func(x, w):
    y = tfe.matmul(x, w)
    return y.reveal().to_native()

res = matmul_func(x, w)
```

Sources: [README.md:54-80]()

### Execution Mode Workflow

```mermaid
flowchart TD
    Input["Input Data"] --> LocalComp["@tfe.local_computation"]
    LocalComp --> PrivateVar["tfe.define_private_variable()"]
    
    PrivateVar --> Choice{"Execution Mode?"}
    
    Choice -->|"Eager"| EagerOps["Direct tfe.matmul()"]
    Choice -->|"Graph"| GraphFunc["@tfe.function decorator"]
    
    EagerOps --> Reveal["tensor.reveal().to_native()"]
    GraphFunc --> Reveal
    
    Reveal --> Result["Plain TensorFlow Result"]
```

### Key Decorators and Functions

- **`@tfe.local_computation`**: Marks functions for local (non-encrypted) execution on specific players
- **`@tfe.function`**: Compiles encrypted operations into optimized computation graphs  
- **`tfe.define_private_variable`**: Creates encrypted variables from TensorFlow tensors
- **`tensor.reveal().to_native()`**: Decrypts results back to plaintext TensorFlow tensors

Sources: [README.md:58-79]()

## Development Environment Setup

### Building Custom Operations

tf-encrypted relies on custom TensorFlow operations for cryptographic primitives and optimized computation. These must be compiled when installing from source.

### Build Dependencies

The build process requires several system dependencies and handles multiple custom operation types:

| Operation Type | Purpose | Source Files |
|---|---|---|
| `secure_random` | Cryptographically secure RNG using libsodium | [operations/secure_random/]() |
| `aux` | Auxiliary mathematical operations | [operations/aux/]() |
| `int128` | 128-bit integer arithmetic | [operations/tf_i128/]() |
| `dataset` | TFRecord dataset operations | [operations/dataset/]() |

Sources: [Makefile:280-380]()

### Build Process Flow

```mermaid
flowchart TD
    Bootstrap["make bootstrap"] --> InstallDeps["pip install requirements"]
    InstallDeps --> BuildAll["make build"]
    
    BuildAll --> Libsodium["Build libsodium-1.0.17"]
    BuildAll --> SecureRandom["Compile secure_random_module"]
    BuildAll --> AuxOps["Compile aux_module"] 
    BuildAll --> Int128Ops["Compile tf_i128_module"]
    BuildAll --> DatasetOps["Compile tf_dataset_module"]
    
    Libsodium --> LibsodiumStatic["libsodium.a static library"]
    
    SecureRandom --> SecureRandomSO["secure_random_module_tf_X.X.X.so"]
    AuxOps --> AuxSO["aux_module_tf_X.X.X.so"]
    Int128Ops --> Int128SO["tf_i128_module_tf_X.X.X.so"] 
    DatasetOps --> DatasetSO["tf_dataset_module_tf_X.X.X.so"]
    
    LibsodiumStatic --> SecureRandomSO
    
    SecureRandomSO --> Ready["Development Ready"]
    AuxSO --> Ready
    Int128SO --> Ready
    DatasetSO --> Ready
```

### Platform-Specific Instructions

**macOS**: Requires system packages via Homebrew
```bash
brew install libtool automake libomp
make bootstrap
```

**Linux/Ubuntu**: Uses Docker for consistent compilation environment
```bash
docker pull tensorflow/tensorflow:custom-op
# See full instructions in docs/INSTALL.md
```

Sources: [Makefile:12-60](), [docs/INSTALL.md:44-78]()

### Testing and Validation

Verify the installation by running the test suite:

```bash
make test
```

This executes protocol-specific test suites:
- ABY3 protocol tests (`pytest -m "aby3"`)
- Pond protocol tests (`pytest -m "pond"`) 
- SecureNN protocol tests (`pytest -m "securenn"`)
- Keras layer tests (`pytest -m "layers"`)

Sources: [Makefile:67-72](), [.circleci/config.yml:78-81]()

### Performance Verification

tf-encrypted includes comprehensive benchmarks demonstrating real-world performance. Key metrics include:

- **Neural Network Inference**: ResNet50 inference in 19.07 seconds (LAN, 3-party ABY3)
- **Secure Comparison**: Sort/Max operations on large datasets
- **Training Performance**: MNIST model training with various optimizers

Sources: [README.md:84-145]()

---

