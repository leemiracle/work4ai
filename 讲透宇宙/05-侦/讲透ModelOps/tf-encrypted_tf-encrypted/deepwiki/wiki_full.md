# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/source/conf.py](docs/source/conf.py)
- [meta.yaml](meta.yaml)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of TF Encrypted, a framework for privacy-preserving machine learning that enables training and inference over encrypted data using secure multi-party computation (MPC) and homomorphic encryption. It covers the core architecture, key components, and how they work together to provide a TensorFlow-compatible interface for encrypted computation.

For specific implementation details of MPC protocols, see [MPC Protocols](#3.1). For information about building and training neural networks, see [Keras Integration](#5). For converting existing models to encrypted format, see [Model Conversion](#4).

## What is TF Encrypted

TF Encrypted is a Python framework that extends TensorFlow to support computation over encrypted data without requiring expertise in cryptography or distributed systems. The framework maintains the familiar TensorFlow/Keras API while transparently handling the underlying cryptographic protocols needed for privacy-preserving computation.

**Core Framework Architecture**

```mermaid
graph TB
    subgraph "TF Encrypted Framework"
        Core["tf_encrypted.__init__<br/>Core Framework"]
        
        subgraph "Protocol Layer"
            ProtocolMgmt["set_protocol/get_protocol<br/>Global Protocol Management"]
            Pond["protocols.pond<br/>2-party + helper"]
            ABY3["protocols.aby3<br/>3-party replicated"]
            SecureNN["protocols.securenn<br/>3-party extended"]
        end
        
        subgraph "Tensor System"
            TensorFactory["tensor.factory<br/>AbstractFactory"]
            NativeFactory["tensor.native<br/>tf.int32/64 tensors"]
            Int100Factory["tensor.int100<br/>CRT-based tensors"]
            BoolFactory["tensor.bool<br/>Boolean operations"]
        end
        
        subgraph "High-Level APIs"
            KerasAPI["keras.models.Sequential<br/>keras.layers.*"]
            Convert["convert.convert<br/>TF/ONNX → TFE"]
            LocalComputation["local_computation<br/>@decorator"]
        end
    end
    
    subgraph "External Dependencies"
        TensorFlow["TensorFlow 2.9.1+"]
        LibSodium["libsodium<br/>Cryptographic primitives"]
        ONNX["ONNX/tf2onnx<br/>Model interchange"]
    end
    
    Core --> ProtocolMgmt
    ProtocolMgmt --> Pond
    ProtocolMgmt --> ABY3 
    ProtocolMgmt --> SecureNN
    
    Pond --> TensorFactory
    ABY3 --> TensorFactory
    SecureNN --> TensorFactory
    
    TensorFactory --> NativeFactory
    TensorFactory --> Int100Factory
    TensorFactory --> BoolFactory
    
    KerasAPI --> ProtocolMgmt
    Convert --> ProtocolMgmt
    LocalComputation --> Core
    
    NativeFactory --> TensorFlow
    Int100Factory --> LibSodium
    Convert --> ONNX
```

Sources: [README.md:1-231](), [setup.py:7-42]()

## Key Capabilities

TF Encrypted provides several core capabilities for privacy-preserving machine learning:

| Capability | Description | Key Components |
|------------|-------------|----------------|
| **Secure Multi-Party Computation** | Protocols enabling computation across multiple parties without revealing private data | `protocols.pond`, `protocols.aby3`, `protocols.securenn` |
| **Encrypted Neural Networks** | Keras-compatible API for building and training neural networks over encrypted data | `keras.models`, `keras.layers.*` |
| **Model Conversion** | Converting existing TensorFlow/ONNX models to encrypted format | `convert.convert`, ONNX integration |
| **High-Precision Arithmetic** | Support for various numerical representations including CRT-based operations | `tensor.int100`, `tensor.native` |
| **Cryptographic Primitives** | Secure random generation and authenticated encryption | `operations.secure_random`, `primitives.sodium` |

**Protocol and Tensor Integration**

```mermaid
graph LR
    subgraph "Application Layer"
        UserCode["User Python Code<br/>tfe.matmul, tfe.keras"]
        LocalComp["@tfe.local_computation<br/>Input/Output decoration"]
        TFEFunction["@tfe.function<br/>Graph compilation"]
    end
    
    subgraph "Protocol Abstraction"
        SetProtocol["tfe.set_protocol<br/>Active protocol selection"]
        ProtocolInterface["protocol.Protocol<br/>Abstract base class"]
    end
    
    subgraph "Concrete Protocols"
        PondImpl["pond.Pond<br/>2PC implementation"]
        ABY3Impl["aby3.ABY3<br/>3PC implementation"] 
        SecureNNImpl["securenn.SecureNN<br/>3PC with optimizations"]
    end
    
    subgraph "Tensor Factories"
        PondFactory["pond.PondTensorFactory"]
        ABY3Factory["aby3.ABY3TensorFactory"]
        NativeBackend["tensor.native.NativeFactory<br/>tf.Tensor wrapper"]
        Int100Backend["tensor.int100.Int100Factory<br/>CRT arithmetic"]
    end
    
    UserCode --> SetProtocol
    LocalComp --> UserCode
    TFEFunction --> UserCode
    
    SetProtocol --> ProtocolInterface
    ProtocolInterface --> PondImpl
    ProtocolInterface --> ABY3Impl
    ProtocolInterface --> SecureNNImpl
    
    PondImpl --> PondFactory
    ABY3Impl --> ABY3Factory
    
    PondFactory --> NativeBackend
    PondFactory --> Int100Backend
    ABY3Factory --> NativeBackend
    ABY3Factory --> Int100Backend
```

Sources: [tf_encrypted/__init__.py](), [tf_encrypted/protocol/__init__.py](), [tf_encrypted/tensor/__init__.py]()

## Core Architecture Components

### Protocol Layer
The protocol layer implements different MPC schemes, each with specific security and performance characteristics:

- **Pond Protocol**: Two-party computation with a crypto-producer helper, optimized for scenarios with a trusted third party
- **ABY3 Protocol**: Three-party replicated secret sharing with arithmetic and boolean operations  
- **SecureNN Protocol**: Extension of Pond with specialized operations for neural networks like secure ReLU and max pooling

### Tensor System
The tensor system provides different numerical representations and operations:

- **Native Tensors**: Direct TensorFlow tensor wrappers for `tf.int32` and `tf.int64`
- **Int100 Tensors**: High-precision arithmetic using Chinese Remainder Theorem (CRT)
- **Boolean Tensors**: Specialized operations for boolean circuits and comparisons

### Keras Integration
A high-level API that mirrors `tf.keras` but operates over encrypted data:

- **Layers**: Dense, convolutional, pooling, activation, and normalization layers
- **Models**: Sequential model construction and training workflows
- **Training**: Optimizers, loss functions, and backpropagation over encrypted data

## Execution Models

TF Encrypted supports multiple execution paradigms compatible with TensorFlow 2.x:

**Eager Execution**
```python
# Direct computation over encrypted data
y = tfe.matmul(x, w)
result = y.reveal().to_native()
```

**Graph Compilation**  
```python
@tfe.function
def encrypted_inference(x, w):
    return tfe.matmul(x, w).reveal()
```

**Local Computation Decoration**
```python
@tfe.local_computation('input-provider')
def provide_input():
    return tf.ones(shape=(5, 10))
```

Sources: [README.md:54-80]()

## Configuration and Deployment

TF Encrypted supports both local simulation and distributed deployment across multiple machines:

- **Local Configuration**: Multi-threaded simulation for development and testing
- **Remote Configuration**: Distributed execution across networked parties  
- **Serving Infrastructure**: Production deployment with `bin/serve` and `bin/run` scripts
- **Cloud Deployment**: Integration with cloud platforms and container orchestration

For detailed configuration options, see [Configuration Management](#3.3). For production deployment patterns, see [Deployment and Serving](#7).

## Performance Characteristics

The framework provides competitive performance for secure computation workloads:

- **Neural Network Inference**: ResNet50 inference in ~19 seconds (LAN), ~84 seconds (WAN)
- **Training**: Support for SGD, Adam, and AMSGrad optimizers on encrypted data
- **Scalability**: Efficient protocols for large-scale models and datasets

Detailed benchmarks and performance analysis can be found in the project's benchmark suite.

Sources: [README.md:84-145]()

## Project Status and Compatibility

TF Encrypted is research-oriented software built on TensorFlow 2.9.1+ with Python 3.8+ support. The framework focuses on cryptographic protocol development and privacy-preserving ML techniques, with some practical security considerations deferred for production readiness.

Key version information:
- **Current Version**: 0.9.1  
- **TensorFlow Compatibility**: 2.9.1+
- **Python Support**: 3.8+
- **License**: Apache 2.0

Sources: [setup.py:17-29](), [CHANGELOG.md:9-22]()

---

# Page: Getting Started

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/source/conf.py](docs/source/conf.py)
- [meta.yaml](meta.yaml)
- [setup.py](setup.py)
- [tf_encrypted/__init__.py](tf_encrypted/__init__.py)
- [tf_encrypted/config.py](tf_encrypted/config.py)
- [tf_encrypted/protocol/__init__.py](tf_encrypted/protocol/__init__.py)
- [tf_encrypted/protocol/protocol.py](tf_encrypted/protocol/protocol.py)

</details>



This document provides an overview of the core architectural components that form the foundation of tf-encrypted: the protocol management system, tensor factories, and configuration management. These three pillars work together to enable secure multi-party computation across different deployment scenarios.

For detailed information about specific MPC protocol implementations, see [MPC Protocols](#3.1). For information about the tensor type system and numerical representations, see [Tensor System](#3.2).

## Architectural Overview

The tf-encrypted framework is built around a global protocol state management system that coordinates between three main architectural components:

```mermaid
graph TB
    subgraph "Global State Management"
        GlobalProtocol["__protocol__<br/>Global Protocol Instance"]
        SetProtocol["set_protocol()<br/>Protocol Switching"]
        GetProtocol["get_protocol()<br/>Protocol Access"]
    end
    
    subgraph "Protocol Layer"
        ProtocolBase["Protocol<br/>Abstract Base Class"]
        PondProtocol["Pond<br/>2-party + helper"]
        ABY3Protocol["ABY3<br/>3-party replicated"]
        SecureNNProtocol["SecureNN<br/>3-party neural networks"]
    end
    
    subgraph "Configuration Layer"
        ConfigBase["Config<br/>Abstract Base"]
        LocalConfig["LocalConfig<br/>Thread-based simulation"]
        RemoteConfig["RemoteConfig<br/>Network-based distributed"]
        PlayerMgmt["Player Management<br/>server0, server1, server2"]
    end
    
    subgraph "Tensor Factory Layer"
        TensorFactories["Tensor Factories<br/>native, int100, bool, odd"]
        BackingTensors["Backing Tensors<br/>tf.Tensor wrappers"]
        CustomOps["Custom TF Operations<br/>.so libraries"]
    end
    
    GlobalProtocol --> ProtocolBase
    SetProtocol --> GlobalProtocol
    GetProtocol --> GlobalProtocol
    
    ProtocolBase --> PondProtocol
    ProtocolBase --> ABY3Protocol
    ProtocolBase --> SecureNNProtocol
    
    ConfigBase --> LocalConfig
    ConfigBase --> RemoteConfig
    PlayerMgmt --> LocalConfig
    PlayerMgmt --> RemoteConfig
    
    PondProtocol --> TensorFactories
    ABY3Protocol --> TensorFactories
    SecureNNProtocol --> TensorFactories
    
    TensorFactories --> BackingTensors
    BackingTensors --> CustomOps
    
    LocalConfig --> PlayerMgmt
    RemoteConfig --> PlayerMgmt
```

Sources: [tf_encrypted/__init__.py:39-98](), [tf_encrypted/protocol/protocol.py:19-43](), [tf_encrypted/config.py:51-83]()

## Global Protocol Management

The tf-encrypted framework uses a global state pattern to manage the active protocol instance. This design allows users to switch between different MPC protocols seamlessly while maintaining a consistent API.

### Protocol State Management

The global protocol state is managed through several key functions in the main module:

| Function | Purpose | Location |
|----------|---------|----------|
| `set_protocol()` | Sets the active global protocol and updates function bindings | [tf_encrypted/__init__.py:63-84]() |
| `get_protocol()` | Returns the current active protocol instance | [tf_encrypted/__init__.py:54-61]() |
| `_update_protocol()` | Internal function to update the global protocol reference | [tf_encrypted/__init__.py:48-52]() |

The protocol switching mechanism works by:
1. Resetting all protocol function names to a not-implemented placeholder
2. Inspecting the new protocol instance for public methods
3. Binding those methods to the global namespace
4. Updating the global `__protocol__` reference

```mermaid
graph LR
    SetProtocol["set_protocol(aby3_instance)"]
    ResetFuncs["Reset all function names<br/>to _prot_func_not_implemented"]
    InspectMethods["Inspect protocol methods<br/>using inspect.getmembers()"]
    BindGlobals["Bind public methods<br/>to globals() namespace"]
    UpdateRef["Update __protocol__<br/>global reference"]
    
    SetProtocol --> ResetFuncs
    ResetFuncs --> InspectMethods
    InspectMethods --> BindGlobals
    BindGlobals --> UpdateRef
```

Sources: [tf_encrypted/__init__.py:63-84](), [tf_encrypted/protocol/__init__.py:21-32]()

### Protocol Context Management

The base `Protocol` class provides context manager functionality, allowing protocols to be used with Python's `with` statement for temporary protocol switching:

```mermaid
graph TD
    WithStatement["with Protocol():"]
    EnterMethod["__enter__()<br/>Save current protocol"]
    SetNewProtocol["set_protocol(self)<br/>Activate new protocol"]
    ExecuteCode["Execute code block<br/>with new protocol"]
    ExitMethod["__exit__()<br/>Restore previous protocol"]
    
    WithStatement --> EnterMethod
    EnterMethod --> SetNewProtocol
    SetNewProtocol --> ExecuteCode
    ExecuteCode --> ExitMethod
```

Sources: [tf_encrypted/protocol/protocol.py:28-40]()

## Configuration Management

The configuration management system provides abstractions for different deployment scenarios, from local development to distributed production environments.

### Configuration Hierarchy

The configuration system is built on an abstract base class that defines the interface for player management:

```mermaid
graph TB
    ConfigABC["Config<br/>Abstract Base Class"]
    LocalConfigImpl["LocalConfig<br/>Thread-based Players"]
    RemoteConfigImpl["RemoteConfig<br/>Network-based Players"]
    
    PlayerInterface["Player Interface<br/>get_player(), players property"]
    DebugInterface["Debug Interface<br/>debug property, set_debug_mode()"]
    
    ConfigABC --> LocalConfigImpl
    ConfigABC --> RemoteConfigImpl
    
    ConfigABC --> PlayerInterface
    ConfigABC --> DebugInterface
    
    LocalConfigImpl --> ThreadPlayers["Thread Players<br/>CPU:0 devices"]
    RemoteConfigImpl --> NetworkPlayers["Network Players<br/>Host + port mapping"]
```

Sources: [tf_encrypted/config.py:51-83](), [tf_encrypted/config.py:84-149](), [tf_encrypted/config.py:151-256]()

### Player Management

Both configuration types manage `Player` objects that represent the parties in the secure computation:

| Configuration | Player Creation | Device Assignment | Use Case |
|---------------|-----------------|-------------------|----------|
| `LocalConfig` | Auto-created threads | `/job:localhost/replica:0/task:0/device:CPU:0` | Development, testing |
| `RemoteConfig` | Network hosts from hostmap | `/job:tfe/replica:0/task:{index}/device:CPU:0` | Production deployment |

The `LocalConfig` supports automatic player discovery for development convenience, while `RemoteConfig` requires explicit host mapping for production security.

Sources: [tf_encrypted/config.py:115-124](), [tf_encrypted/config.py:170-181]()

## Component Integration

The three architectural layers integrate through well-defined interfaces that allow for flexible composition:

```mermaid
graph TD
    subgraph "Application Layer"
        UserCode["User Code<br/>tfe.function decorated"]
        KerasAPI["tfe.keras API<br/>High-level interface"]
    end
    
    subgraph "Protocol Coordination Layer"
        GlobalState["Global Protocol State<br/>__protocol__, set_protocol()"]
        ProtocolMethods["Protocol Methods<br/>add(), mul(), conv2d()"]
        FunctionDecorator["@tfe.function<br/>Graph compilation"]
    end
    
    subgraph "Execution Layer"
        TensorOps["Tensor Operations<br/>Factory-created tensors"]
        ConfigPlayers["Configuration Players<br/>LocalConfig/RemoteConfig"]
        TFGraphs["TensorFlow Graphs<br/>Compiled operations"]
    end
    
    UserCode --> GlobalState
    KerasAPI --> ProtocolMethods
    
    GlobalState --> ProtocolMethods
    ProtocolMethods --> FunctionDecorator
    
    FunctionDecorator --> TensorOps
    ProtocolMethods --> ConfigPlayers
    TensorOps --> TFGraphs
    ConfigPlayers --> TFGraphs
```

Sources: [tf_encrypted/__init__.py:86-98](), [tf_encrypted/protocol/protocol.py:165-194](), [tf_encrypted/config.py:258-273]()

The architecture enables several key capabilities:

1. **Protocol Agnostic Programming**: Users write code against the global protocol interface, allowing easy switching between Pond, ABY3, and SecureNN
2. **Flexible Deployment**: The same code can run locally for development or distributed across networks for production
3. **Graph Compilation**: The `@tfe.function` decorator compiles secure computations into optimized TensorFlow graphs
4. **Resource Management**: Configuration objects manage the lifecycle of distributed TensorFlow servers and device placement

This layered architecture provides both flexibility for development and optimization for production deployment of secure multi-party computations.

---

# Page: MPC Protocols

# MPC Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tf_encrypted/protocol/aby3/__init__.py](tf_encrypted/protocol/aby3/__init__.py)
- [tf_encrypted/protocol/aby3/aby3.py](tf_encrypted/protocol/aby3/aby3.py)
- [tf_encrypted/protocol/aby3/aby3_test.py](tf_encrypted/protocol/aby3/aby3_test.py)
- [tf_encrypted/protocol/pond/__init__.py](tf_encrypted/protocol/pond/__init__.py)
- [tf_encrypted/protocol/pond/pond.py](tf_encrypted/protocol/pond/pond.py)
- [tf_encrypted/protocol/pond/pond_test.py](tf_encrypted/protocol/pond/pond_test.py)
- [tf_encrypted/protocol/securenn/securenn.py](tf_encrypted/protocol/securenn/securenn.py)
- [tf_encrypted/tensor/boolfactory.py](tf_encrypted/tensor/boolfactory.py)
- [tf_encrypted/tensor/native.py](tf_encrypted/tensor/native.py)
- [tf_encrypted/utils.py](tf_encrypted/utils.py)

</details>



This document covers the secure multi-party computation (MPC) protocols implemented in tf-encrypted. These protocols enable privacy-preserving machine learning by performing computations on secret-shared data without revealing the underlying values to any individual party.

For information about the tensor system that underlies these protocols, see [Tensor System](#3.2). For details about configuration and player management, see [Configuration Management](#3.3).

## Overview

tf-encrypted implements three main MPC protocols, each designed for different security models and performance characteristics:

- **Pond**: A two-party protocol with crypto producer for Beaver triple generation
- **ABY3**: A three-party replicated secret sharing protocol supporting both arithmetic and boolean operations  
- **SecureNN**: An extension of Pond with specialized neural network operations

All protocols inherit from the base `Protocol` class and provide a consistent interface for defining computations while implementing different underlying cryptographic schemes.

## Protocol Architecture

The protocol system is built around a common abstraction that allows seamless switching between different MPC schemes:

```mermaid
graph TD
    Protocol["Protocol (Base Class)"]
    Pond["Pond Protocol"]
    ABY3["ABY3 Protocol"] 
    SecureNN["SecureNN Protocol"]
    
    Protocol --> Pond
    Protocol --> ABY3
    Pond --> SecureNN
    
    Pond --> PondTensors["PondPublicTensor<br/>PondPrivateTensor<br/>PondMaskedTensor"]
    ABY3 --> ABY3Tensors["ABY3PublicTensor<br/>ABY3PrivateTensor<br/>ShareType enum"]
    SecureNN --> SecureNNOps["MSB/LSB Operations<br/>ReLU/Comparison Ops<br/>Odd Tensor Support"]
    
    GlobalConfig["tfe.set_protocol()"] --> Protocol
```

**Protocol Interface Components**

Each protocol implements core methods for:

| Operation Category | Methods | Purpose |
|-------------------|---------|---------|
| **Tensor Creation** | `define_constant()`, `define_private_variable()`, `define_public_variable()` | Create protocol-specific tensor objects |
| **Input/Output** | `define_private_input()`, `define_public_input()`, `define_output()` | Handle data flow between parties |
| **Arithmetic** | `add()`, `mul()`, `matmul()`, `sub()` | Basic mathematical operations |
| **Protocol-Specific** | `truncate()`, `reveal()`, protocol-dependent ops | Specialized operations per protocol |

Sources: [tf_encrypted/protocol/pond/pond.py:63-890](), [tf_encrypted/protocol/aby3/aby3.py:65-436](), [tf_encrypted/protocol/securenn/securenn.py:37-563]()

## Pond Protocol

Pond implements a vectorized two-party secret sharing scheme similar to SPDZ, optimized for machine learning workloads.

### Architecture

```mermaid
graph TB
    subgraph "Pond Protocol Components"
        Server0["server_0 (Alice)"]
        Server1["server_1 (Bob)"]
        CryptoProducer["triple_source<br/>(Crypto Producer)"]
        
        Server0 <--> Server1
        CryptoProducer --> Server0
        CryptoProducer --> Server1
        
        TripleSource["BaseTripleSource<br/>OnlineTripleSource"] --> CryptoProducer
        
        TensorFactory["tensor_factory<br/>(int64factory/int100factory)"] --> Server0
        TensorFactory --> Server1
        
        FixedPoint["fixedpoint_config<br/>(fixed64/fixed100)"] --> TensorFactory
    end
    
    subgraph "Pond Tensor Types"
        PondPublic["PondPublicTensor<br/>- value_on_0<br/>- value_on_1"]
        PondPrivate["PondPrivateTensor<br/>- share0<br/>- share1"] 
        PondMasked["PondMaskedTensor<br/>- unmasked<br/>- mask components"]
    end
```

### Key Features

- **Two-party computation** with designated roles (Alice/Bob)
- **Beaver triple generation** via crypto producer for secure multiplication
- **Multiple precision levels** via `fixedpoint_config` (64-bit or 100-bit)
- **Masked tensors** for additional security in some operations

### Secret Sharing Scheme

Pond uses additive secret sharing where a secret value `x` is split into shares `x₀` and `x₁` such that `x = x₀ + x₁ (mod p)`. Each party holds one share, and both shares are required to reconstruct the secret.

**Share Generation Process:**
1. Generate random `share0` using secure randomness
2. Compute `share1 = secret - share0` 
3. Distribute shares to respective servers

Sources: [tf_encrypted/protocol/pond/pond.py:81-127](), [tf_encrypted/protocol/pond/pond.py:798-841]()

## ABY3 Protocol

ABY3 implements a three-party replicated secret sharing protocol that supports both arithmetic and boolean operations efficiently.

### Architecture

```mermaid
graph TB
    subgraph "ABY3 Three-Party Setup"
        Server0["servers[0]"]
        Server1["servers[1]"] 
        Server2["servers[2]"]
        
        Server0 <--> Server1
        Server1 <--> Server2
        Server2 <--> Server0
    end
    
    subgraph "Sharing Types"
        ArithmeticShares["ShareType.ARITHMETIC<br/>Additive shares"]
        BooleanShares["ShareType.BOOLEAN<br/>XOR shares"]
    end
    
    subgraph "Key Management"
        PairwiseKeys["pairwise_keys_<br/>Shared randomness"]
        B2AKeys["b2a_keys_1_/b2a_keys_2_<br/>Boolean-to-Arithmetic conversion"]
        Nonces["pairwise_nonces_<br/>Replay protection"]
    end
    
    subgraph "ABY3 Operations"
        A2BConversion["a2b() - Arithmetic to Boolean"]
        B2AConversion["b2a() - Boolean to Arithmetic"] 
        BitwiseOps["XOR, AND, NOT operations"]
        PPAOps["ppa() - Parallel Prefix Adders"]
    end
```

### Replicated Secret Sharing

In ABY3, each secret `x` is split into three shares `(x₀, x₁, x₂)` where `x = x₀ + x₁ + x₂`. Each party holds two consecutive shares:
- Party 0: holds `(x₀, x₁)`
- Party 1: holds `(x₁, x₂)` 
- Party 2: holds `(x₂, x₀)`

This replication enables efficient local operations without communication for many computations.

### Share Type System

| Share Type | Use Case | Operations |
|------------|----------|------------|
| `ShareType.ARITHMETIC` | Fixed-point computations | Addition, multiplication, matrix operations |
| `ShareType.BOOLEAN` | Bitwise operations | XOR, AND, bit shifts, comparisons |

### Boolean-to-Arithmetic Conversion

ABY3 provides efficient conversion between sharing types via specialized key management:

```mermaid
graph LR
    BooleanShares["Boolean Shares<br/>(XOR-based)"] 
    ConversionKeys["B2A Keys<br/>b2a_keys_1_<br/>b2a_keys_2_"]
    ArithmeticShares["Arithmetic Shares<br/>(Addition-based)"]
    
    BooleanShares --> ConversionKeys
    ConversionKeys --> ArithmeticShares
```

Sources: [tf_encrypted/protocol/aby3/aby3.py:68-142](), [tf_encrypted/protocol/aby3/aby3.py:144-282](), [tf_encrypted/protocol/aby3/aby3_test.py:21-896]()

## SecureNN Protocol

SecureNN extends the Pond protocol with specialized operations for secure neural network inference and training.

### Architecture

```mermaid
graph TB
    PondBase["Pond Protocol<br/>(Base Implementation)"]
    SecureNN["SecureNN Protocol<br/>(Extends Pond)"]
    
    PondBase --> SecureNN
    
    subgraph "SecureNN Extensions"
        MSBOperations["msb() - Most Significant Bit"]
        LSBOperations["lsb() - Least Significant Bit"] 
        ComparisonOps["less(), greater()<br/>equal_zero()"]
        ReLUOperations["relu(), non_negative()"]
        SelectionOps["select(), maximum()"]
        MaxPoolOps["maxpool2d(), reduce_max()"]
    end
    
    subgraph "Specialized Tensors"
        OddTensors["odd_factory<br/>(Odd modulus tensors)"]
        PrimeTensors["prime_factory<br/>(Prime field tensors)"]
    end
    
    SecureNN --> MSBOperations
    SecureNN --> LSBOperations
    SecureNN --> ComparisonOps
    SecureNN --> ReLUOperations
    SecureNN --> SelectionOps
    SecureNN --> MaxPoolOps
    
    OddTensors --> MSBOperations
    PrimeTensors --> LSBOperations
```

### Neural Network Operations

SecureNN implements privacy-preserving versions of common neural network operations:

**Activation Functions:**
- `relu(x)`: Computes ReLU activation using secure comparison
- `non_negative(x)`: Returns derivative of ReLU (0 or 1)

**Comparison Operations:**
- `less(x, y)`, `greater(x, y)`: Secure comparison via MSB extraction
- `equal_zero(x)`: Tests if value equals zero

**Pooling Operations:**
- `maxpool2d()`: Secure maximum pooling using comparison tree
- `reduce_max()`: Find maximum along tensor axis

### Bit Extraction Techniques

SecureNN uses specialized tensor types for efficient bit operations:

| Tensor Type | Modulus | Use Case |
|-------------|---------|----------|
| `odd_factory` | Odd modulus (2ᴺ-1) | MSB extraction via LSB of doubled value |
| `prime_factory` | Small prime (e.g., 107) | Secure bit decomposition |

The MSB extraction leverages the mathematical property that for odd modulus `q`, `msb(x) = lsb(2x mod q)`.

Sources: [tf_encrypted/protocol/securenn/securenn.py:37-88](), [tf_encrypted/protocol/securenn/securenn.py:148-564]()

## Protocol Selection and Usage

### Setting Active Protocol

```python
import tf_encrypted as tfe

# Set Pond protocol (default)
pond_prot = tfe.protocol.Pond()
tfe.set_protocol(pond_prot)

# Set ABY3 protocol  
aby3_prot = tfe.protocol.ABY3()
tfe.set_protocol(aby3_prot)

# Set SecureNN protocol
securenn_prot = tfe.protocol.SecureNN()
tfe.set_protocol(securenn_prot)
```

### Protocol Comparison

| Protocol | Parties | Communication Rounds | Best For |
|----------|---------|---------------------|----------|
| **Pond** | 2 + crypto producer | Moderate | General ML, established security model |
| **ABY3** | 3 | Low (many local ops) | Mixed arithmetic/boolean, high throughput |
| **SecureNN** | 3 | Moderate | Neural networks, ReLU-heavy models |

### Configuration Options

All protocols support customizable precision via `fixedpoint_config`:

```python
# Low precision (64-bit)
protocol = tfe.protocol.Pond(fixedpoint_config="low")

# High precision (100-bit) 
protocol = tfe.protocol.Pond(fixedpoint_config="high")

# Custom configuration
from tf_encrypted.tensor.fixed import FixedpointConfig
custom_config = FixedpointConfig(...)
protocol = tfe.protocol.Pond(fixedpoint_config=custom_config)
```

Sources: [tf_encrypted/protocol/pond/pond.py:105-126](), [tf_encrypted/protocol/aby3/aby3.py:77-95]()

---

# Page: Pond Protocol

# Pond Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/protocol/pond/pond.py](tf_encrypted/protocol/pond/pond.py)
- [tf_encrypted/protocol/pond/pond_test.py](tf_encrypted/protocol/pond/pond_test.py)
- [tf_encrypted/protocol/pond/triple_sources.py](tf_encrypted/protocol/pond/triple_sources.py)
- [tf_encrypted/protocol/securenn/securenn.py](tf_encrypted/protocol/securenn/securenn.py)

</details>



## Purpose and Scope

This document covers the Pond protocol implementation in tf-encrypted, a vectorized two-party secret sharing protocol for secure multi-party computation. The Pond protocol enables two computational parties to perform privacy-preserving operations on shared data with the assistance of a third-party crypto producer for generating Beaver triples.

For information about other MPC protocols supported in tf-encrypted, see [ABY3 Protocol](#3.1.2). For details about the underlying tensor system used by Pond, see [Tensor System](#3.2).

## Protocol Overview

The Pond protocol is a vectorized implementation similar to SPDZ that operates with two computational servers (`server_0` and `server_1`) and one crypto producer (`triple_source`) responsible for generating Beaver triples. The protocol supports both interactive and non-interactive computations through secret sharing mechanisms.

```mermaid
graph TB
    subgraph "Pond Protocol Architecture"
        Server0["server_0<br/>(Alice)"]
        Server1["server_1<br/>(Bob)"] 
        TripleSource["triple_source<br/>(Crypto Producer)"]
        
        subgraph "Core Protocol Class"
            PondClass["Pond<br/>protocol.pond.pond.py"]
        end
        
        subgraph "Tensor Types"
            PublicTensor["PondPublicTensor<br/>Replicated on both servers"]
            PrivateTensor["PondPrivateTensor<br/>Secret-shared between servers"]
            MaskedTensor["PondMaskedTensor<br/>Masked private tensor"]
            Constant["PondConstant<br/>Fixed constants"]
        end
        
        subgraph "Triple Generation"
            BaseTripleSource["BaseTripleSource<br/>Abstract base class"]
            OnlineTripleSource["OnlineTripleSource<br/>Real-time generation"]
        end
        
        PondClass --> Server0
        PondClass --> Server1
        PondClass --> TripleSource
        
        PondClass --> PublicTensor
        PondClass --> PrivateTensor
        PondClass --> MaskedTensor
        PondClass --> Constant
        
        TripleSource --> BaseTripleSource
        TripleSource --> OnlineTripleSource
        
        OnlineTripleSource --> Server0
        OnlineTripleSource --> Server1
    end
```

Sources: [tf_encrypted/protocol/pond/pond.py:63-126](), [tf_encrypted/protocol/pond/triple_sources.py:14-200]()

## Protocol Initialization and Configuration

The `Pond` class serves as the main protocol implementation, configured with computational servers and a triple source for Beaver triple generation.

```mermaid
graph LR
    subgraph "Pond Initialization Flow"
        Config["get_config()"]
        
        subgraph "Server Configuration"
            Server0Config["server_0<br/>default: 'server0'"]
            Server1Config["server_1<br/>default: 'server1'"]
            TripleConfig["triple_source<br/>default: 'server2'"]
        end
        
        subgraph "Precision Configuration"
            FixedPoint["fixedpoint_config<br/>fixed64 or fixed100"]
            TensorFactory["tensor_factory<br/>int64factory or int100factory"]
        end
        
        subgraph "Pond Instance"
            PondInstance["Pond protocol instance"]
        end
        
        Config --> Server0Config
        Config --> Server1Config  
        Config --> TripleConfig
        
        Server0Config --> PondInstance
        Server1Config --> PondInstance
        TripleConfig --> PondInstance
        FixedPoint --> PondInstance
        TensorFactory --> PondInstance
    end
```

The protocol constructor accepts several key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `server_0` | `Player` | `"server0"` | First computational party (Alice) |
| `server_1` | `Player` | `"server1"` | Second computational party (Bob) |
| `triple_source` | `TripleSourceOrPlayer` | `"server2"` | Crypto producer for Beaver triples |
| `fixedpoint_config` | `FixedpointConfig` | `fixed64` | Precision configuration for fixed-point arithmetic |

Sources: [tf_encrypted/protocol/pond/pond.py:81-126]()

## Secret Sharing Mechanism

Pond implements additive secret sharing where values are split between two servers. The sharing process uses cryptographically secure randomness to ensure privacy.

```mermaid
graph TD
    subgraph "Secret Sharing Process"
        Secret["secret: AbstractTensor<br/>Value to be shared"]
        
        subgraph "Share Generation"
            SecureSeed["crypto.secure_seed()<br/>Cryptographically secure seed"]
            Share0Gen["share0 = sample_seeded_uniform(shape, seed)<br/>Generated on server_0 or server_1"]
            Share1Gen["share1 = secret - share0<br/>Computed share"]
        end
        
        subgraph "Distribution"
            Server0Share["share0 on server_0<br/>First additive share"]
            Server1Share["share1 on server_1<br/>Second additive share"]
        end
        
        subgraph "Reconstruction" 
            Reconstruct["secret = share0 + share1<br/>Reconstruction formula"]
        end
        
        Secret --> SecureSeed
        SecureSeed --> Share0Gen
        Share0Gen --> Share1Gen
        
        Share0Gen --> Server0Share
        Share1Gen --> Server1Share
        
        Server0Share --> Reconstruct
        Server1Share --> Reconstruct
        Reconstruct --> Secret
    end
```

The sharing implementation includes load balancing through randomized distribution:

- Random selection determines which server generates the seeded uniform share
- The other server receives the computed complement share
- Reconstruction requires both shares: `secret = share0 + share1`

Sources: [tf_encrypted/protocol/pond/pond.py:798-842]()

## Beaver Triple Generation

Beaver triples enable secure multiplication operations by providing pre-computed masked values. The triple source architecture supports different generation strategies.

```mermaid
graph TB
    subgraph "Triple Source Architecture"
        BaseTripleSource["BaseTripleSource<br/>Abstract base class"]
        
        subgraph "Triple Types"
            MulTriple["mul_triple(a, b)<br/>Returns ab shares"]
            SquareTriple["square_triple(a)<br/>Returns a² shares"] 
            MatmulTriple["matmul_triple(a, b)<br/>Returns matrix product shares"]
            Conv2dTriple["conv2d_triple(a, b, strides, padding)<br/>Returns convolution shares"]
        end
        
        subgraph "Mask Operations"
            MaskGen["mask(backing_dtype, shape)<br/>Generates random mask"]
            IndexerMask["indexer_mask(a, slc)<br/>Applies indexing to mask"]
            TransposeMask["transpose_mask(a, perm)<br/>Transposes mask"]
            ReshapeMask["reshape_mask(a, shape)<br/>Reshapes mask"]
        end
        
        subgraph "Implementation"
            OnlineTripleSource["OnlineTripleSource<br/>Real-time generation"]
            Producer["producer.device_name<br/>Crypto producer device"]
        end
        
        BaseTripleSource --> MulTriple
        BaseTripleSource --> SquareTriple
        BaseTripleSource --> MatmulTriple
        BaseTripleSource --> Conv2dTriple
        
        BaseTripleSource --> MaskGen
        BaseTripleSource --> IndexerMask
        BaseTripleSource --> TransposeMask
        BaseTripleSource --> ReshapeMask
        
        BaseTripleSource --> OnlineTripleSource
        OnlineTripleSource --> Producer
    end
```

The `OnlineTripleSource` generates triples during the online computation phase without requiring pre-computation or queuing mechanisms.

Sources: [tf_encrypted/protocol/pond/triple_sources.py:14-200]()

## Tensor Types and Operations

Pond defines three primary tensor types for different use cases in secure computation.

### Tensor Type Hierarchy

```mermaid
graph TD
    subgraph "Pond Tensor Types"
        PondTensor["PondTensor<br/>Base tensor interface"]
        
        subgraph "Public Tensors"
            PondPublicTensor["PondPublicTensor<br/>value_on_0, value_on_1<br/>Replicated on both servers"]
            PondConstant["PondConstant<br/>Immutable public values"]
            PondPublicVariable["PondPublicVariable<br/>Mutable public values"]
        end
        
        subgraph "Private Tensors"
            PondPrivateTensor["PondPrivateTensor<br/>share0, share1<br/>Secret-shared between servers"]
            PondPrivateVariable["PondPrivateVariable<br/>Mutable private values"]
        end
        
        subgraph "Masked Tensors"
            PondMaskedTensor["PondMaskedTensor<br/>unmasked, a, a0, a1, alpha0, alpha1<br/>Masked for secure operations"]
        end
        
        PondTensor --> PondPublicTensor
        PondTensor --> PondPrivateTensor
        PondTensor --> PondMaskedTensor
        
        PondPublicTensor --> PondConstant
        PondPublicTensor --> PondPublicVariable
        PondPrivateTensor --> PondPrivateVariable
    end
```

### Core Operations Dispatch

The protocol implements a dispatch system for routing operations to appropriate tensor-specific implementations:

| Operation Category | Method Examples | Supported Tensor Types |
|-------------------|-----------------|----------------------|
| Arithmetic | `add()`, `mul()`, `sub()`, `div()` | Public, Private, Masked |
| Linear Algebra | `matmul()`, `dot()`, `transpose()` | Public, Private, Masked |
| Aggregation | `reduce_sum()`, `cumsum()` | Public, Private, Masked |
| Shape Manipulation | `reshape()`, `expand_dims()`, `squeeze()` | Public, Private, Masked |
| Indexing | `indexer()`, `gather()`, `strided_slice()` | Public, Private, Masked |

Sources: [tf_encrypted/protocol/pond/pond.py:890-1246]()

## Input and Output Operations

Pond provides methods for securely inputting data from different players and outputting results through local computation.

```mermaid
graph LR
    subgraph "Input/Output Flow"
        subgraph "Input Methods"
            PublicInput["define_public_input(player, inputter_fn)<br/>Public input from specific player"]
            PrivateInput["define_private_input(player, inputter_fn)<br/>Private input with secret sharing"]
            LocalComp["define_local_computation(player, computation_fn)<br/>Plaintext computation on player"]
        end
        
        subgraph "Processing"
            Encoding["_encode(rationals, apply_scaling)<br/>Convert to ring elements"]
            Sharing["_share(secret)<br/>Split into additive shares"]
            Reconstruction["_reconstruct(share0, share1)<br/>Combine shares"]
            Decoding["_decode(elements, is_scaled)<br/>Convert to rationals"]
        end
        
        subgraph "Output Methods"
            DefineOutput["define_output(player, arguments, outputter_fn)<br/>Send results to player"]
            Reveal["reveal().to_native()<br/>Decrypt and convert to native format"]
        end
        
        PublicInput --> Encoding
        PrivateInput --> Encoding
        LocalComp --> Encoding
        
        Encoding --> Sharing
        Sharing --> Reconstruction
        Reconstruction --> Decoding
        
        Decoding --> DefineOutput
        Decoding --> Reveal
    end
```

The `local_computation` decorator enables easy definition of player-specific computations:

```python
@protocol.local_computation('input-provider')
def provide_input():
    return tf.random.normal((3, 3))
```

Sources: [tf_encrypted/protocol/pond/pond.py:360-677](), [tf_encrypted/protocol/pond/pond.py:724-796]()

## Advanced Features

### Masking for Enhanced Security

The `mask()` operation converts private tensors to masked tensors for additional security in certain operations:

```mermaid
graph TD
    subgraph "Masking Process"
        PrivateTensor["PondPrivateTensor<br/>x with shares (x0, x1)"]
        
        subgraph "Mask Generation"
            RandomMask["Generate random mask 'a'<br/>a = a0 + a1"]
            AlphaMask["Compute alpha = x - a<br/>Revealed difference"]
        end
        
        subgraph "Masked Tensor"
            MaskedTensor["PondMaskedTensor<br/>Contains: unmasked, a, a0, a1, alpha0, alpha1"]
        end
        
        PrivateTensor --> RandomMask
        RandomMask --> AlphaMask
        AlphaMask --> MaskedTensor
    end
```

### Fixed-Point Arithmetic

Pond supports configurable fixed-point precision through `FixedpointConfig`:

| Configuration | Precision | Tensor Factory | Use Case |
|--------------|-----------|----------------|----------|
| `fixed64` | Lower precision | `int64factory` | Faster computation |
| `fixed100` | Higher precision | `int100factory` | Higher accuracy |

The encoding and decoding processes handle the scaling factors for fixed-point representation automatically.

Sources: [tf_encrypted/protocol/pond/pond.py:104-126](), [tf_encrypted/protocol/pond/pond.py:992-1011]()

---

# Page: ABY3 Protocol

# ABY3 Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/protocol/aby3/__init__.py](tf_encrypted/protocol/aby3/__init__.py)
- [tf_encrypted/protocol/aby3/aby3.py](tf_encrypted/protocol/aby3/aby3.py)
- [tf_encrypted/protocol/aby3/aby3_test.py](tf_encrypted/protocol/aby3/aby3_test.py)
- [tf_encrypted/tensor/boolfactory.py](tf_encrypted/tensor/boolfactory.py)
- [tf_encrypted/tensor/native.py](tf_encrypted/tensor/native.py)

</details>



The ABY3 protocol is a three-party secure multi-party computation (MPC) framework implementation in tf-encrypted that enables privacy-preserving computation using replicated secret sharing. This document covers the ABY3 protocol implementation, its secret sharing mechanisms, key management, supported operations, and usage patterns.

For information about other MPC protocols in tf-encrypted, see [Pond Protocol](#3.1.1). For details about the underlying tensor system that ABY3 uses, see [Tensor System](#3.2).

## Protocol Overview

The ABY3 protocol implements a three-party computation model where secret values are shared among three servers using replicated secret sharing. Each party holds two out of three shares, enabling secure computation without revealing the underlying data to any individual party.

### ABY3 Protocol Architecture

```mermaid
graph TB
    subgraph "ABY3 Protocol Core"
        ABY3["ABY3"]
        ShareType["ShareType enum"]
        FixedConfig["FixedpointConfig"]
    end
    
    subgraph "Three Server Architecture"
        Server0["server0"]
        Server1["server1"] 
        Server2["server2"]
    end
    
    subgraph "Tensor Types"
        ABY3Public["ABY3PublicTensor"]
        ABY3Private["ABY3PrivateTensor"]
        ABY3Constant["ABY3Constant"]
        ABY3Variable["ABY3PrivateVariable"]
    end
    
    subgraph "Secret Sharing"
        ArithmeticShares["ARITHMETIC shares"]
        BooleanShares["BOOLEAN shares"]
        ReplicatedSharing["Replicated sharing<br/>3x2 share matrix"]
    end
    
    subgraph "Key Management"
        PairwiseKeys["pairwise_keys_"]
        PairwiseNonces["pairwise_nonces_"]
        B2AKeys["b2a_keys_1_<br/>b2a_keys_2_"]
    end
    
    ABY3 --> Server0
    ABY3 --> Server1
    ABY3 --> Server2
    
    ABY3 --> ABY3Public
    ABY3 --> ABY3Private
    ABY3 --> ABY3Constant
    ABY3 --> ABY3Variable
    
    ShareType --> ArithmeticShares
    ShareType --> BooleanShares
    
    ABY3Private --> ReplicatedSharing
    
    ABY3 --> PairwiseKeys
    ABY3 --> PairwiseNonces
    ABY3 --> B2AKeys
```

Sources: [tf_encrypted/protocol/aby3/aby3.py:65-98](), [tf_encrypted/protocol/aby3/aby3_tensors.py](), [tf_encrypted/protocol/aby3/__init__.py:1-9]()

## Core Protocol Class

The `ABY3` class serves as the main protocol implementation, inheriting from the base `Protocol` class and providing three-party MPC capabilities.

| Component | Type | Purpose |
|-----------|------|---------|
| `servers` | `List[Player]` | Three computation parties (server0, server1, server2) |
| `fixedpoint_config` | `FixedpointConfig` | Fixed-point arithmetic configuration |
| `default_factory` | `AbstractFactory` | Default tensor factory for the protocol |
| `pairwise_keys_` | `List[List[Tensor]]` | Cryptographic keys for pairwise randomness |
| `b2a_keys_1_`, `b2a_keys_2_` | `List[List[Tensor]]` | Keys for boolean-to-arithmetic conversion |

Sources: [tf_encrypted/protocol/aby3/aby3.py:65-98](), [tf_encrypted/protocol/aby3/aby3.py:139-283]()

## Secret Sharing Mechanisms

ABY3 implements replicated secret sharing where each secret value is split into three shares, with each party holding exactly two shares.

### Share Type System

```mermaid
graph LR
    subgraph "ShareType enum"
        ARITHMETIC["ShareType.ARITHMETIC"]
        BOOLEAN["ShareType.BOOLEAN"]
    end
    
    subgraph "Arithmetic Sharing"
        ArithOp["secret = share0 + share1 + share2"]
        ArithUse["Addition, Multiplication<br/>Matrix operations"]
    end
    
    subgraph "Boolean Sharing"
        BoolOp["secret = share0 ⊕ share1 ⊕ share2"]
        BoolUse["XOR, AND, NOT<br/>Bit operations"]
    end
    
    ARITHMETIC --> ArithOp
    ARITHMETIC --> ArithUse
    BOOLEAN --> BoolOp
    BOOLEAN --> BoolUse
```

Sources: [tf_encrypted/protocol/aby3/aby3_tensors.py](), [tf_encrypted/protocol/aby3/aby3.py:842-887]()

### Replicated Sharing Structure

Each secret is distributed as a 3×2 matrix of shares:

| Party | Share 0 | Share 1 |
|-------|---------|---------|
| Server 0 | `share0` | `share1` |
| Server 1 | `share1` | `share2` |
| Server 2 | `share2` | `share0` |

This structure ensures that any two parties can reconstruct the secret, providing fault tolerance and enabling secure computation.

Sources: [tf_encrypted/protocol/aby3/aby3.py:865-884](), [tf_encrypted/protocol/aby3/aby3.py:921-936]()

## Key Management System

ABY3 maintains several types of cryptographic keys for secure operations:

### Pairwise Randomness Keys

```mermaid
graph TB
    subgraph "Pairwise Key Setup"
        Server0Keys["Server 0<br/>[seed0, seed1]"]
        Server1Keys["Server 1<br/>[seed1, seed2]"] 
        Server2Keys["Server 2<br/>[seed2, seed0]"]
    end
    
    subgraph "Key Usage"
        ZeroSharing["_gen_zero_sharing()"]
        RandomSharing["_gen_random_sharing()"]
        NonceUpdate["_update_pairwise_nonces()"]
    end
    
    Server0Keys --> ZeroSharing
    Server1Keys --> ZeroSharing
    Server2Keys --> ZeroSharing
    
    ZeroSharing --> RandomSharing
    ZeroSharing --> NonceUpdate
```

Sources: [tf_encrypted/protocol/aby3/aby3.py:144-196](), [tf_encrypted/protocol/aby3/aby3.py:938-983]()

### Boolean-to-Arithmetic Conversion Keys

The protocol maintains two sets of B2A keys for efficient conversion between boolean and arithmetic sharings:

- `b2a_keys_1_`: Server 0 and 1 hold three keys each, Server 2 holds two
- `b2a_keys_2_`: Server 1 and 2 hold three keys each, Server 0 holds two

Sources: [tf_encrypted/protocol/aby3/aby3.py:198-282](), [tf_encrypted/protocol/aby3/aby3.py:1022-1066]()

## Supported Operations

ABY3 supports a comprehensive set of secure operations across both arithmetic and boolean domains:

### Arithmetic Operations

| Operation | Method | Description |
|-----------|---------|-------------|
| Addition | `add()`, `+` | Private-private and private-public addition |
| Subtraction | `sub()`, `-` | Secure subtraction operations |
| Multiplication | `mul()`, `*` | Private multiplication with truncation |
| Matrix Multiplication | `matmul()` | Secure matrix operations |
| Polynomial Evaluation | `polynomial()` | Efficient polynomial computation |

### Boolean Operations

| Operation | Method | Description |
|-----------|---------|-------------|
| XOR | `__xor__()`, `^` | Boolean XOR operation |
| AND | `__and__()`, `&` | Boolean AND operation |
| NOT | `__invert__()`, `~` | Boolean negation |
| Bit Extraction | `bit_extract()` | Extract specific bits |
| Parallel Prefix Addition | `ppa()` | Efficient addition in boolean domain |

### Comparison Operations

| Operation | Method | Description |
|-----------|---------|-------------|
| Greater Than | `__gt__()`, `>` | Secure comparison |
| Less Than | `__lt__()`, `<` | Secure comparison |
| Equal | `equal()`, `==` | Equality testing |
| Zero Test | `equal_zero()` | Test if value equals zero |
| Sign Bit | `msb()` | Extract most significant bit |

Sources: [tf_encrypted/protocol/aby3/aby3_test.py:52-304](), [tf_encrypted/protocol/aby3/aby3_test.py:351-541](), [tf_encrypted/protocol/aby3/aby3_test.py:1055-1117]()

## Protocol Usage Patterns

### Basic Private Variable Definition

```python
# Initialize ABY3 protocol
prot = ABY3()
tfe.set_protocol(prot)

# Define private variables
x = tfe.define_private_variable(tf.ones(shape=(2, 2)))
y = tfe.define_private_variable(np.array([[1, 2], [3, 4]]))
```

### Share Type Specification

```python
# Arithmetic sharing (default)
x_arith = tfe.define_private_variable(
    tf.constant([[1, 2, 3]]), 
    share_type=ShareType.ARITHMETIC
)

# Boolean sharing
x_bool = tfe.define_private_variable(
    tf.constant([[1, 2, 3]]), 
    share_type=ShareType.BOOLEAN
)
```

### Private Input from Specific Player

```python
@tfe.local_computation("input-provider")
def provide_input():
    return tf.ones(shape=(2, 2)) * 1.3

x = provide_input()
result = x.reveal().to_native()
```

Sources: [tf_encrypted/protocol/aby3/aby3_test.py:22-51](), [tf_encrypted/protocol/aby3/aby3_test.py:351-377]()

## Share Conversion Operations

ABY3 provides efficient conversion between arithmetic and boolean sharings:

### Arithmetic-to-Boolean Conversion

```mermaid
graph LR
    ArithShare["Arithmetic Shares<br/>ShareType.ARITHMETIC"] --> A2B["a2b()"]
    A2B --> BoolShare["Boolean Shares<br/>ShareType.BOOLEAN"]
    
    BoolShare --> B2A["b2a()"]
    B2A --> ArithShare2["Arithmetic Shares<br/>ShareType.ARITHMETIC"]
```

Sources: [tf_encrypted/protocol/aby3/aby3_test.py:736-777]()

## Tensor Factory Integration

ABY3 integrates with tf-encrypted's tensor factory system to support different precision levels:

| Factory Type | Precision | Usage |
|--------------|-----------|-------|
| `factories[64]` | 64-bit | Default arithmetic operations |
| `factories[128]` | 128-bit | High-precision computations |
| `factories[tf.bool]` | Boolean | Boolean sharing operations |

Sources: [tf_encrypted/protocol/aby3/aby3.py:94-96](), [tf_encrypted/protocol/aby3/aby3_test.py:328-349]()

## Advanced Features

### Truncation Methods

ABY3 supports multiple truncation methods for fixed-point arithmetic:

- `heuristic`: Probabilistic truncation with high accuracy
- `cheetah`: Deterministic truncation method
- `secureq8`: Secure quantization-based truncation

### Oblivious Transfer Integration

The protocol includes oblivious transfer operations for secure bit selection and conditional operations.

Sources: [tf_encrypted/protocol/aby3/aby3_test.py:799-886](), [tf_encrypted/protocol/aby3/aby3_test.py:888-927]()

---

# Page: Tensor System

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/protocol/aby3/__init__.py](tf_encrypted/protocol/aby3/__init__.py)
- [tf_encrypted/protocol/aby3/aby3.py](tf_encrypted/protocol/aby3/aby3.py)
- [tf_encrypted/protocol/aby3/aby3_test.py](tf_encrypted/protocol/aby3/aby3_test.py)
- [tf_encrypted/protocol/securenn/odd_tensor.py](tf_encrypted/protocol/securenn/odd_tensor.py)
- [tf_encrypted/protocol/securenn/odd_tensor_test.py](tf_encrypted/protocol/securenn/odd_tensor_test.py)
- [tf_encrypted/tensor/__init__.py](tf_encrypted/tensor/__init__.py)
- [tf_encrypted/tensor/boolfactory.py](tf_encrypted/tensor/boolfactory.py)
- [tf_encrypted/tensor/factory.py](tf_encrypted/tensor/factory.py)
- [tf_encrypted/tensor/fixed.py](tf_encrypted/tensor/fixed.py)
- [tf_encrypted/tensor/int100.py](tf_encrypted/tensor/int100.py)
- [tf_encrypted/tensor/native.py](tf_encrypted/tensor/native.py)
- [tf_encrypted/tensor/shared.py](tf_encrypted/tensor/shared.py)

</details>



The tensor system provides a unified abstraction layer for different numerical representations and data types used across tf-encrypted's secure multi-party computation protocols. This system enables the framework to work with various precision levels, modular arithmetic, and specialized tensor types optimized for cryptographic operations.

For information about how tensors are used within specific MPC protocols, see [MPC Protocols](#3.1). For details about configuration management that affects tensor behavior, see [Configuration Management](#3.3).

## Architecture Overview

The tensor system is built around an abstract factory pattern that provides a consistent interface across different numerical representations while allowing each type to optimize its implementation for specific use cases.

### Factory Hierarchy

```mermaid
classDiagram
    class AbstractFactory {
        +modulus() int
        +native_type()
        +tensor(value)
        +constant(value)
        +variable(initial_value)
        +sample_uniform(shape)
        +sample_bounded(shape, bitlength)
        +stack(xs, axis)
        +concat(xs, axis)
    }
    
    class AbstractTensor {
        +factory
        +shape
        +identity()
    }
    
    class AbstractConstant {
    }
    
    class AbstractVariable {
    }
    
    AbstractTensor <|-- AbstractConstant
    AbstractTensor <|-- AbstractVariable
    
    class NativeFactory["native_factory()"] {
        +native_type
        +modulus
    }
    
    class CRTFactory["crt_factory()"] {
        +MODULI
        +MODULUS
        +BITSIZE
    }
    
    class BoolFactory["bool_factory()"] {
        +modulus: 2
        +native_type: tf.bool
    }
    
    class OddFactory["odd_factory()"] {
        +modulus: 2^N-1
        +native_type
    }
    
    AbstractFactory <|-- NativeFactory
    AbstractFactory <|-- CRTFactory  
    AbstractFactory <|-- BoolFactory
    AbstractFactory <|-- OddFactory
```

Sources: [tf_encrypted/tensor/factory.py:10-87](), [tf_encrypted/tensor/native.py:36-101](), [tf_encrypted/tensor/int100.py:178-392](), [tf_encrypted/tensor/boolfactory.py:24-75](), [tf_encrypted/protocol/securenn/odd_tensor.py:25-75]()

### Tensor Type Relationships

```mermaid
graph TB
    subgraph "Factory Types"
        int64factory["int64factory"]
        int32factory["int32factory"] 
        int100factory["int100factory"]
        int1factory["int1factory"]
        oddint64_factory["oddint64_factory"]
    end
    
    subgraph "Tensor Classes"
        NativeTensor["Native.Tensor"]
        CRTTensor["CRT.Tensor"]
        BoolTensor["Bool.Tensor"]
        OddTensor["Odd.OddTensor"]
    end
    
    subgraph "Use Cases"
        StandardOps["Standard Operations"]
        HighPrecision["High-Precision Arithmetic"]
        BooleanOps["Boolean Operations"]
        SecureNNOps["SecureNN Protocol"]
    end
    
    int64factory --> NativeTensor
    int32factory --> NativeTensor
    int100factory --> CRTTensor
    int1factory --> BoolTensor
    oddint64_factory --> OddTensor
    
    NativeTensor --> StandardOps
    CRTTensor --> HighPrecision
    BoolTensor --> BooleanOps
    OddTensor --> SecureNNOps
```

Sources: [tf_encrypted/tensor/__init__.py:17-44](), [tf_encrypted/protocol/securenn/odd_tensor.py:334-335]()

## Tensor Factory Types

### Native Tensors

Native tensors wrap TensorFlow's built-in integer types (`tf.int32`, `tf.int64`) and provide the foundation for most arithmetic operations.

| Factory | Native Type | Modulus | Use Case |
|---------|-------------|---------|----------|
| `int32factory` | `tf.int32` | 2^32 | Standard 32-bit operations |
| `int64factory` | `tf.int64` | 2^64 | Standard 64-bit operations |

The `native_factory()` function creates factories that can optionally enforce an explicit modulus for modular arithmetic operations.

Sources: [tf_encrypted/tensor/native.py:30-101](), [tf_encrypted/tensor/__init__.py:18-22]()

### High-Precision CRT Tensors  

The CRT (Chinese Remainder Theorem) tensor system provides high-precision arithmetic by representing large integers across multiple smaller moduli.

```mermaid
graph LR
    subgraph "CRT Representation"
        Value["Large Integer Value"]
        Mod1["Value mod m1"] 
        Mod2["Value mod m2"]
        Mod3["Value mod m3"]
        ModN["Value mod mN"]
    end
    
    Value --> Mod1
    Value --> Mod2  
    Value --> Mod3
    Value --> ModN
    
    subgraph "TensorFlow Tensors"
        TF1["tf.Tensor(int32)"]
        TF2["tf.Tensor(int32)"]
        TF3["tf.Tensor(int32)"]
        TFN["tf.Tensor(int32)"]
    end
    
    Mod1 --> TF1
    Mod2 --> TF2
    Mod3 --> TF3
    ModN --> TFN
```

The `int100factory` uses 10 moduli: `[1201, 1433, 1217, 1237, 1321, 1103, 1129, 1367, 1093, 1039]` to achieve approximately 100-bit precision.

Key CRT operations:
- `_crt_decompose()`: Split values across moduli
- `_crt_recombine_lagrange()`: Reconstruct using Lagrange interpolation  
- `_crt_recombine_explicit()`: Reconstruct for bounded ranges
- `_crt_mod()`: Modular reduction

Sources: [tf_encrypted/tensor/int100.py:32-147](), [tf_encrypted/tensor/int100.py:837-840]()

### Boolean Tensors

Boolean tensors use TensorFlow's native `tf.bool` type and provide logical operations optimized for boolean secret sharing.

```python
# Factory configuration
modulus: 2
native_type: tf.bool
```

Supported operations include logical XOR, AND, OR, and NOT operations through Python operators (`^`, `&`, `|`, `~`).

Sources: [tf_encrypted/tensor/boolfactory.py:69-79](), [tf_encrypted/tensor/boolfactory.py:241-270]()

### Odd Tensors

Odd tensors support the SecureNN protocol by implementing arithmetic over an odd modulus (`2^N - 1`). This is achieved by mapping the value `-1` to `0`, creating a modified integer type.

```mermaid
graph TB
    subgraph "Standard int64"
        StandardRange["-2^63 to 2^63-1"]
    end
    
    subgraph "Odd int64"  
        OddRange["-2^63 to 2^63-2"]
        Mapping["-1 → 0"]
    end
    
    StandardRange --> OddRange
    StandardRange --> Mapping
```

The odd modulus ensures certain mathematical properties required by SecureNN's subprotocols for secure comparisons and other operations.

Sources: [tf_encrypted/protocol/securenn/odd_tensor.py:18-75](), [tf_encrypted/protocol/securenn/odd_tensor.py:326-330]()

## Fixed-Point Configuration

The tensor system integrates with fixed-point arithmetic configurations that define precision and scaling parameters for protocols.

### Fixed-Point Parameters

```mermaid
graph LR
    subgraph "FixedpointConfig"
        ScalingBase["scaling_base"]
        NBits["nbits"] 
        PrecisionInt["precision_integral"]
        PrecisionFrac["precision_fractional"]
        MatmulThresh["matmul_threshold"]
        TruncGap["truncation_gap"]
    end
    
    subgraph "Derived Properties"
        ScalingFactor["scaling_factor = base^frac_bits"]
        BoundSingle["bound_single_precision"]
        BoundDouble["bound_double_precision"]
    end
    
    ScalingBase --> ScalingFactor
    PrecisionFrac --> ScalingFactor
    PrecisionInt --> BoundSingle
    PrecisionFrac --> BoundSingle
    BoundSingle --> BoundDouble
```

### Predefined Configurations

| Configuration | Bits | Integral | Fractional | Scaling Base | Use Case |
|---------------|------|----------|------------|--------------|----------|
| `fixed64_heuristic` | 64 | 11 | 16 | 2 | Default 64-bit |
| `fixed128_heuristic` | 128 | 20 | 32 | 2 | High-precision 128-bit |
| `fixed100` | 100 | 14 | 16 | 2 | CRT-based precision |

Sources: [tf_encrypted/tensor/fixed.py:55-115](), [tf_encrypted/tensor/fixed.py:12-53]()

## Tensor Operations

### Common Interface

All tensor types implement a consistent interface for basic operations:

```python
# Arithmetic operations
tensor.add(other)
tensor.sub(other) 
tensor.mul(other)
tensor.matmul(other)

# Shape operations  
tensor.reshape(axes)
tensor.transpose(perm)
tensor.expand_dims(axis)
tensor.squeeze(axis)

# Utility operations
tensor.identity()
tensor.to_native()
tensor.cast(factory)
```

### Specialized Operations

Different tensor types provide specialized operations:

**CRT Tensors:**
- `bits()`: Convert to bit representation
- `to_bigint()`: Convert to arbitrary precision
- `truncate()`: Fixed-point truncation
- `right_shift()`: Bit shifting

**Boolean Tensors:**  
- `logical_xor()`, `logical_and()`, `logical_or()`
- `logical_not()`

**Odd Tensors:**
- Modular arithmetic with overflow/underflow correction
- `bits()`: Bit extraction for SecureNN protocols

Sources: [tf_encrypted/tensor/int100.py:411-786](), [tf_encrypted/tensor/native.py:269-592](), [tf_encrypted/tensor/boolfactory.py:170-270](), [tf_encrypted/protocol/securenn/odd_tensor.py:106-214]()

## Integration with Protocols

The factory system enables protocols to select appropriate tensor types based on their requirements:

```python
# Protocol selects appropriate factory
protocol.default_factory = factories[protocol.default_nbits]

# Protocol-specific tensor creation
x = protocol.define_private_variable(value, factory=int100factory)
y = protocol.define_constant(value, factory=bool_factory)
```

The `factories` dictionary maps bit sizes to appropriate factory instances, allowing protocols to dynamically select tensor types based on precision requirements.

Sources: [tf_encrypted/tensor/__init__.py:24-44](), [tf_encrypted/protocol/aby3/aby3.py:94-95]()

---

# Page: High-Precision Tensors

# High-Precision Tensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/protocol/securenn/odd_tensor.py](tf_encrypted/protocol/securenn/odd_tensor.py)
- [tf_encrypted/protocol/securenn/odd_tensor_test.py](tf_encrypted/protocol/securenn/odd_tensor_test.py)
- [tf_encrypted/tensor/factory.py](tf_encrypted/tensor/factory.py)
- [tf_encrypted/tensor/int100.py](tf_encrypted/tensor/int100.py)

</details>



## Purpose and Scope

This document covers the high-precision tensor implementations in tf-encrypted that support arithmetic beyond the range of standard TensorFlow data types. The primary focus is on the Chinese Remainder Theorem (CRT) based `int100` tensors that provide approximately 100-bit integer precision using multiple smaller moduli. For information about standard native TensorFlow tensor wrappers and boolean tensors, see [Native and Boolean Tensors](#3.2.2).

The high-precision tensor system enables secure multi-party computation protocols to handle larger numeric ranges while maintaining efficiency through modular arithmetic decomposition.

## Architecture Overview

High-precision tensors in tf-encrypted are built using two main approaches: CRT-based tensors for general high-precision arithmetic and specialized odd tensors for the SecureNN protocol.

### High-Precision Tensor Type Hierarchy

```mermaid
graph TD
    AbstractFactory["AbstractFactory<br/>(factory.py)"]
    AbstractTensor["AbstractTensor<br/>(factory.py)"]
    
    CRTFactory["crt_factory()<br/>(int100.py:32)"]
    OddFactory["odd_factory()<br/>(odd_tensor.py:18)"]
    
    Int100Factory["int100factory<br/>(int100.py:837)"]
    OddInt32Factory["oddint32_factory<br/>(odd_tensor.py:334)"]
    OddInt64Factory["oddint64_factory<br/>(odd_tensor.py:335)"]
    
    CRTTensor["Tensor<br/>(int100.py:411)"]
    CRTConstant["Constant<br/>(int100.py:787)"]
    CRTVariable["Variable<br/>(int100.py:799)"]
    
    OddTensor["OddTensor<br/>(odd_tensor.py:106)"]
    OddDenseTensor["OddDenseTensor<br/>(odd_tensor.py:216)"]
    OddUniformTensor["OddUniformTensor<br/>(odd_tensor.py:244)"]
    
    AbstractFactory --> CRTFactory
    AbstractFactory --> OddFactory
    
    CRTFactory --> Int100Factory
    OddFactory --> OddInt32Factory
    OddFactory --> OddInt64Factory
    
    AbstractTensor --> CRTTensor
    AbstractTensor --> OddTensor
    
    CRTTensor --> CRTConstant
    CRTTensor --> CRTVariable
    OddTensor --> OddDenseTensor
    OddTensor --> OddUniformTensor
    
    Int100Factory -.-> CRTTensor
    OddInt32Factory -.-> OddDenseTensor
    OddInt64Factory -.-> OddDenseTensor
```

Sources: [tf_encrypted/tensor/int100.py:1-841](), [tf_encrypted/protocol/securenn/odd_tensor.py:1-336](), [tf_encrypted/tensor/factory.py:1-87]()

## Chinese Remainder Theorem Implementation

The CRT-based tensor system enables high-precision arithmetic by representing large integers as arrays of smaller residues modulo different primes.

### CRT Factory Construction

```mermaid
graph LR
    subgraph "Factory Creation"
        CrtFactory["crt_factory(INT_TYPE, MODULI)"]
        IntType["INT_TYPE: tf.int32"]
        Moduli["MODULI: [1201, 1433, 1217,<br/>1237, 1321, 1103,<br/>1129, 1367, 1093, 1039]"]
    end
    
    subgraph "Generated Components"
        Factory["Factory class"]
        CrtDecompose["_crt_decompose()"]
        CrtAdd["_crt_add()"]
        CrtMul["_crt_mul()"]
        CrtMatmul["_crt_matmul()"]
    end
    
    subgraph "Precomputed Methods"
        CrtRecombineLagrange["crt_recombine_lagrange<br/>(int100.py:50)"]
        CrtRecombineExplicit["crt_recombine_explicit<br/>(int100.py:65)"]
        CrtMod["crt_mod<br/>(int100.py:118)"]
    end
    
    CrtFactory --> Factory
    IntType --> CrtFactory
    Moduli --> CrtFactory
    
    Factory --> CrtDecompose
    Factory --> CrtAdd
    Factory --> CrtMul
    Factory --> CrtMatmul
    
    Factory --> CrtRecombineLagrange
    Factory --> CrtRecombineExplicit
    Factory --> CrtMod
```

The `int100factory` instance is created with 10 prime moduli that together provide approximately 100 bits of precision. The modulus product is calculated as `MODULUS = prod(MODULI)` [tf_encrypted/tensor/int100.py:37]().

Sources: [tf_encrypted/tensor/int100.py:32-147](), [tf_encrypted/tensor/int100.py:837-841]()

### CRT Arithmetic Operations

| Operation | Method | Implementation | Modular Reduction |
|-----------|---------|----------------|-------------------|
| Addition | `_crt_add(x, y)` | `[(xi + yi) % mi for xi, yi, mi in zip(x, y, MODULI)]` | Per-component |
| Subtraction | `_crt_sub(x, y)` | `[(xi - yi) % mi for xi, yi, mi in zip(x, y, MODULI)]` | Per-component |
| Multiplication | `_crt_mul(x, y)` | `[(xi * yi) % mi for xi, yi, mi in zip(x, y, MODULI)]` | Per-component |
| Matrix Multiplication | `_crt_matmul(x, y)` | `[tf.matmul(xi, yi) % mi for xi, yi, mi in zip(x, y, MODULI)]` | Threshold-based splitting |

The matrix multiplication operation includes a threshold mechanism at `MATMUL_THRESHOLD = 1024` [tf_encrypted/tensor/int100.py:36]() to prevent overflow during large matrix operations by splitting computations.

Sources: [tf_encrypted/tensor/int100.py:156-166](), [tf_encrypted/tensor/int100.py:581-615]()

### CRT Reconstruction Methods

```mermaid
graph TD
    subgraph "Reconstruction Algorithms"
        Lagrange["Lagrange Interpolation<br/>crt_recombine_lagrange<br/>(int100.py:50)"]
        Explicit["Explicit CRT<br/>crt_recombine_explicit<br/>(int100.py:65)"]
        ModOperation["Modular Reduction<br/>crt_mod<br/>(int100.py:118)"]
    end
    
    subgraph "Lagrange Method"
        LagrangePrecomp["Precompute n_i and λ_i<br/>n = [MODULUS // mi for mi in MODULI]<br/>lambdas = [ni * inverse(ni, mi) % MODULUS]"]
        LagrangeRecons["res = sum(xi * li for xi, li in zip(x, lambdas)) % MODULUS"]
    end
    
    subgraph "Explicit Method"
        ExplicitPrecomp["Precompute q = [inverse(MODULUS // mi, mi) for mi in MODULI]"]
        ExplicitRecons["t = [(xi * qi) % mi for xi, qi, mi in zip(x, q, MODULI)]<br/>alpha = tf.round(tf.reduce_sum([tf.cast(ti, tf.float32) / mi]))"]
    end
    
    Lagrange --> LagrangePrecomp
    LagrangePrecomp --> LagrangeRecons
    
    Explicit --> ExplicitPrecomp
    ExplicitPrecomp --> ExplicitRecons
```

The explicit reconstruction method [tf_encrypted/tensor/int100.py:70-116]() is used for bounded reconstruction, while Lagrange interpolation [tf_encrypted/tensor/int100.py:56-63]() provides exact reconstruction to the full modulus range.

Sources: [tf_encrypted/tensor/int100.py:50-147]()

## CRT Tensor Operations

### Core Tensor Class Structure

The `Tensor` class [tf_encrypted/tensor/int100.py:411-826]() provides the main interface for CRT-based high-precision arithmetic:

| Property/Method | Purpose | Implementation Detail |
|-----------------|---------|----------------------|
| `backing` | Stores array of tensors for each modulus | `self._backing` |
| `shape` | Returns shape from first backing tensor | `self.backing[0].shape` |
| `modulus` | Returns combined modulus | `MODULUS` |
| `to_native()` | Converts to standard TensorFlow tensor | `self.factory._decode(self.backing)` |
| `bits()` | Extracts bit representation | Chunks into 16-bit segments |

### Advanced Operations

```mermaid
graph LR
    subgraph "Tensor Operations"
        BasicOps["Basic Arithmetic<br/>add, sub, mul, matmul"]
        ShapeOps["Shape Operations<br/>reshape, transpose, split"]
        ConvOps["Convolution<br/>conv2d, im2col, im2patches"]
        ReductionOps["Reductions<br/>reduce_sum, cumsum"]
        ComparisonOps["Comparisons<br/>equal, equal_zero"]
    end
    
    subgraph "Implementation Strategy"
        PerComponent["Per-Component Processing<br/>Apply operation to each backing tensor"]
        ModularReduction["Modular Reduction<br/>Results reduced mod respective moduli"]
        Threshold["Threshold Management<br/>Split large operations to prevent overflow"]
    end
    
    BasicOps --> PerComponent
    ShapeOps --> PerComponent
    ConvOps --> Threshold
    ReductionOps --> ModularReduction
    ComparisonOps --> PerComponent
    
    PerComponent --> ModularReduction
```

The convolution operation [tf_encrypted/tensor/int100.py:692-723]() uses `im2col` transformation and matrix multiplication, while comparison operations like `equal_zero` [tf_encrypted/tensor/int100.py:637-649]() check consistency across all modular components.

Sources: [tf_encrypted/tensor/int100.py:411-826]()

## Specialized Odd Tensors

For the SecureNN protocol, tf-encrypted implements specialized "odd tensors" that modify the standard integer modulus to ensure odd values.

### Odd Tensor Modulus Modification

```mermaid
graph TD
    subgraph "Standard vs Odd Modulus"
        Standard["Standard Modulus<br/>tf.int32: 2^32<br/>tf.int64: 2^64"]
        Odd["Odd Modulus<br/>tf.int32: 2^32 - 1<br/>tf.int64: 2^64 - 1"]
        Mapping["Value Mapping<br/>-1 → 0"]
    end
    
    subgraph "Odd Tensor Types"
        OddDense["OddDenseTensor<br/>Explicit values"]
        OddUniform["OddUniformTensor<br/>Seed-based implicit values"]
    end
    
    subgraph "Arithmetic Operations"
        Addition["Addition with wrap correction<br/>wrapped_around = _lessthan_as_unsigned(-2 - y_value, x_value, bitlength)"]
        Subtraction["Subtraction with wrap correction<br/>wrapped_around = _lessthan_as_unsigned(x_value, y_value, bitlength)"]
    end
    
    Standard --> Mapping
    Mapping --> Odd
    
    Odd --> OddDense
    Odd --> OddUniform
    
    OddDense --> Addition
    OddDense --> Subtraction
    OddUniform --> Addition
    OddUniform --> Subtraction
```

The odd tensor system ensures arithmetic operations remain within the modified modulus by applying wrap-around corrections [tf_encrypted/protocol/securenn/odd_tensor.py:175-178]() and [tf_encrypted/protocol/securenn/odd_tensor.py:201-202]().

Sources: [tf_encrypted/protocol/securenn/odd_tensor.py:18-331]()

### Odd Tensor Factories

| Factory | Native Type | Modulus | Use Case |
|---------|-------------|---------|----------|
| `oddint32_factory` | `tf.int32` | `2^32 - 1` | SecureNN 32-bit operations |
| `oddint64_factory` | `tf.int64` | `2^64 - 1` | SecureNN 64-bit operations |

Both factories implement the abstract factory interface while providing the specialized odd modulus arithmetic required by SecureNN subprotocols.

Sources: [tf_encrypted/protocol/securenn/odd_tensor.py:334-336]()

---

# Page: Native and Boolean Tensors

# Native and Boolean Tensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/protocol/aby3/__init__.py](tf_encrypted/protocol/aby3/__init__.py)
- [tf_encrypted/protocol/aby3/aby3.py](tf_encrypted/protocol/aby3/aby3.py)
- [tf_encrypted/protocol/aby3/aby3_test.py](tf_encrypted/protocol/aby3/aby3_test.py)
- [tf_encrypted/tensor/__init__.py](tf_encrypted/tensor/__init__.py)
- [tf_encrypted/tensor/boolfactory.py](tf_encrypted/tensor/boolfactory.py)
- [tf_encrypted/tensor/fixed.py](tf_encrypted/tensor/fixed.py)
- [tf_encrypted/tensor/native.py](tf_encrypted/tensor/native.py)
- [tf_encrypted/tensor/shared.py](tf_encrypted/tensor/shared.py)

</details>



This document covers tf-encrypted's native and boolean tensor factories, which provide wrappers around TensorFlow's native data types (`tf.int32`, `tf.int64`, `tf.bool`) while maintaining compatibility with the tf-encrypted tensor system. These factories serve as the foundation for basic computation and provide efficient implementations for scenarios where high-precision arithmetic is not required.

For information about high-precision tensor implementations using Chinese Remainder Theorem, see [High-Precision Tensors](#3.2.1). For the overall tensor system architecture, see [Tensor System](#3.2).

## Native Tensor Factory System

The native tensor factory system provides wrappers around TensorFlow's built-in integer types while implementing the tf-encrypted `AbstractFactory` interface. The `native_factory()` function creates parameterized factories that can work with different native types.

### Factory Architecture

```mermaid
graph TB
    subgraph "Abstract Layer"
        AbstractFactory["AbstractFactory"]
        AbstractTensor["AbstractTensor"]
        AbstractVariable["AbstractVariable"]
        AbstractConstant["AbstractConstant"]
    end
    
    subgraph "Native Factory Implementation"
        native_factory["native_factory(NATIVE_TYPE, EXPLICIT_MODULUS)"]
        Factory["Factory Class"]
        Tensor["Tensor Class"]
        Variable["Variable Class"]
        Constant["Constant Class"]
    end
    
    subgraph "TensorFlow Integration"
        tf_int32["tf.int32"]
        tf_int64["tf.int64"]
        tf_tensor["tf.Tensor"]
        tf_variable["tf.Variable"]
    end
    
    AbstractFactory --> Factory
    AbstractTensor --> Tensor
    AbstractVariable --> Variable
    AbstractConstant --> Constant
    
    native_factory --> Factory
    Factory --> Tensor
    Factory --> Variable
    Factory --> Constant
    
    Tensor --> tf_tensor
    Variable --> tf_variable
    Constant --> tf_tensor
    
    Factory -.-> tf_int32
    Factory -.-> tf_int64
```

Sources: [tf_encrypted/tensor/native.py:30-628]()

### Native Type Support

The native factory system supports multiple TensorFlow integer types through parameterization:

| Factory | Native Type | Bit Width | Usage |
|---------|-------------|-----------|-------|
| `int8factory` | `tf.int8` | 8 bits | Small integer operations |
| `int16factory` | `tf.int16` | 16 bits | Medium precision |
| `int32factory` | `tf.int32` | 32 bits | Standard operations |
| `int64factory` | `tf.int64` | 64 bits | High precision native |

The factory creation follows this pattern:

```python
int32factory = native_factory(tf.int32)
int64factory = native_factory(tf.int64)
```

Sources: [tf_encrypted/tensor/__init__.py:18-22](), [tf_encrypted/tensor/native.py:30-34]()

### Core Operations

Native tensors support a comprehensive set of operations including arithmetic, bitwise, and tensor manipulation operations:

```mermaid
graph LR
    subgraph "Arithmetic Operations"
        add["add/sub/mul"]
        matmul["matmul"]
        mod["mod"]
    end
    
    subgraph "Bitwise Operations"
        bitwise_and["bitwise_and"]
        bitwise_or["bitwise_or"]
        bitwise_xor["bitwise_xor"]
        left_shift["left_shift"]
        right_shift["right_shift"]
        logical_rshift["logical_rshift"]
    end
    
    subgraph "Tensor Operations"
        reshape["reshape"]
        transpose["transpose"]
        gather["gather"]
        split["split"]
        concat["concat"]
        conv2d["conv2d"]
    end
    
    subgraph "Specialized Operations"
        bit_gather["bit_gather"]
        bit_split_and_gather["bit_split_and_gather"]
        truncate["truncate"]
        im2col["im2col"]
    end
```

Sources: [tf_encrypted/tensor/native.py:309-593]()

## Boolean Tensor Factory

The boolean tensor factory provides specialized support for boolean operations using TensorFlow's `tf.bool` type. It implements logical operations essential for secure multi-party computation protocols.

### Boolean Factory Structure

```mermaid
graph TB
    subgraph "Boolean Factory Implementation"
        bool_factory["bool_factory()"]
        BoolFactory["Factory Class"]
        BoolTensor["Tensor Class"]
        BoolVariable["Variable Class"]
        BoolConstant["Constant Class"]
    end
    
    subgraph "TensorFlow Bool Support"
        tf_bool["tf.bool"]
        tf_logical_ops["tf.math.logical_*"]
    end
    
    subgraph "Properties"
        modulus["modulus = 2"]
        nbits["nbits = 0"]
        native_type["native_type = tf.bool"]
    end
    
    bool_factory --> BoolFactory
    BoolFactory --> BoolTensor
    BoolFactory --> BoolVariable
    BoolFactory --> BoolConstant
    
    BoolTensor --> tf_bool
    BoolTensor --> tf_logical_ops
    
    BoolFactory --> modulus
    BoolFactory --> nbits
    BoolFactory --> native_type
```

Sources: [tf_encrypted/tensor/boolfactory.py:21-304]()

### Logical Operations

Boolean tensors implement logical operations using TensorFlow's logical operation primitives:

| Operation | Python Operator | Method | TensorFlow Function |
|-----------|----------------|--------|-------------------|
| XOR | `^` | `logical_xor` | `tf.math.logical_xor` |
| AND | `&` | `logical_and` | `tf.math.logical_and` |
| OR | `\|` | `logical_or` | `tf.math.logical_or` |
| NOT | `~` | `logical_not` | `tf.math.logical_not` |

Sources: [tf_encrypted/tensor/boolfactory.py:241-270]()

### Sampling and Randomness

Boolean tensors support cryptographically secure random sampling for protocol implementations:

```mermaid
graph LR
    subgraph "Random Sampling Methods"
        sample_uniform["sample_uniform()"]
        sample_seeded_uniform["sample_seeded_uniform()"]
    end
    
    subgraph "Crypto Support"
        crypto_seeded["crypto.seeded_random_uniform"]
        crypto_secure["crypto.random_uniform"]
        tf_random["tf.random.uniform"]
    end
    
    subgraph "Output"
        bool_tensor["Boolean Tensor<br/>values in {0, 1}"]
    end
    
    sample_uniform --> crypto_seeded
    sample_uniform --> crypto_secure
    sample_uniform --> tf_random
    sample_seeded_uniform --> crypto_seeded
    
    crypto_seeded --> bool_tensor
    crypto_secure --> bool_tensor
    tf_random --> bool_tensor
```

Sources: [tf_encrypted/tensor/boolfactory.py:81-135]()

## Factory Integration and Mapping

The tensor system integrates native and boolean factories through a centralized mapping system that associates bit widths and TensorFlow types with appropriate factories.

### Factory Mapping System

```mermaid
graph TB
    subgraph "Bit Width Mapping"
        bit0["0 bits → int1factory (bool)"]
        bit8["8 bits → int8factory"]
        bit16["16 bits → int16factory"]
        bit32["32 bits → int32factory"]
        bit64["64 bits → int64factory"]
    end
    
    subgraph "TensorFlow Type Mapping"
        tf_bool_map["tf.bool → int1factory"]
        tf_int8_map["tf.int8 → int8factory"]
        tf_int32_map["tf.int32 → int32factory"]
        tf_int64_map["tf.int64 → int64factory"]
    end
    
    subgraph "Factories Dictionary"
        factories_dict["factories = {<br/>0: int1factory,<br/>8: int8factory,<br/>32: int32factory,<br/>64: int64factory,<br/>tf.bool: int1factory,<br/>tf.int32: int32factory<br/>}"]
    end
    
    bit0 --> factories_dict
    bit8 --> factories_dict
    bit32 --> factories_dict
    bit64 --> factories_dict
    
    tf_bool_map --> factories_dict
    tf_int8_map --> factories_dict
    tf_int32_map --> factories_dict
    tf_int64_map --> factories_dict
```

Sources: [tf_encrypted/tensor/__init__.py:17-44]()

### Protocol Integration

Native and boolean tensors integrate with MPC protocols through the factory system:

```mermaid
graph TB
    subgraph "Protocol Layer"
        ABY3["ABY3 Protocol"]
        ShareType["ShareType.BOOLEAN<br/>ShareType.ARITHMETIC"]
    end
    
    subgraph "Factory Selection"
        default_factory["protocol.default_factory"]
        bool_factory_select["factories[tf.bool]"]
        native_factory_select["factories[protocol.default_nbits]"]
    end
    
    subgraph "Tensor Creation"
        private_var["define_private_variable()"]
        constant["define_constant()"]
        public_var["define_public_variable()"]
    end
    
    ABY3 --> default_factory
    ABY3 --> ShareType
    
    ShareType --> bool_factory_select
    ShareType --> native_factory_select
    
    default_factory --> private_var
    bool_factory_select --> private_var
    native_factory_select --> private_var
    
    private_var --> constant
    private_var --> public_var
```

Sources: [tf_encrypted/protocol/aby3/aby3_test.py:389-393](), [tf_encrypted/protocol/aby3/aby3.py:289-336]()

## Encoding and Type Conversion

Both native and boolean factories implement encoding mechanisms to convert between Python/NumPy types and TensorFlow tensors while maintaining type safety.

### Encoding Pipeline

```mermaid
graph LR
    subgraph "Input Types"
        python_int["int/float"]
        numpy_array["np.ndarray"]
        tf_tensor["tf.Tensor"]
    end
    
    subgraph "Factory Encoding"
        encode_method["factory._encode()"]
        decode_method["factory._decode()"]
    end
    
    subgraph "TensorFlow Conversion"
        tf_convert["tf.convert_to_tensor()"]
        tf_cast["tf.cast()"]
    end
    
    subgraph "Output"
        native_tensor["Native/Bool Tensor"]
    end
    
    python_int --> encode_method
    numpy_array --> encode_method
    tf_tensor --> encode_method
    
    encode_method --> tf_convert
    encode_method --> tf_cast
    
    tf_convert --> native_tensor
    tf_cast --> native_tensor
    
    native_tensor --> decode_method
```

Sources: [tf_encrypted/tensor/native.py:60-79](), [tf_encrypted/tensor/boolfactory.py:48-67]()

### Modular Arithmetic Support

Native factories support optional explicit modulus for modular arithmetic operations:

```python
# Standard native factory
int64factory = native_factory(tf.int64)

# Native factory with explicit modulus
prime_factory = native_factory(tf.int64, EXPLICIT_MODULUS=2**61-1)
```

When an explicit modulus is set, all arithmetic operations automatically apply modular reduction:

Sources: [tf_encrypted/tensor/native.py:32-33](), [tf_encrypted/tensor/native.py:345-347](), [tf_encrypted/tensor/native.py:433-437]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/__init__.py](tf_encrypted/__init__.py)
- [tf_encrypted/config.py](tf_encrypted/config.py)
- [tf_encrypted/protocol/__init__.py](tf_encrypted/protocol/__init__.py)
- [tf_encrypted/protocol/protocol.py](tf_encrypted/protocol/protocol.py)

</details>



This document covers tf-encrypted's configuration management system, which handles protocol selection, player setup, and execution environment configuration. The configuration system provides abstractions for both local development (using threads) and distributed deployment (using network hosts), along with global state management for protocols and debugging modes.

For information about the specific MPC protocols that are configured through this system, see [MPC Protocols](#3.1). For details about the tensor system that operates within these configurations, see [Tensor System](#3.2).

## Configuration Architecture

The configuration system is built around an abstract `Config` base class with two primary implementations: `LocalConfig` for development and testing, and `RemoteConfig` for distributed deployments. The system maintains global state for both the current configuration and the active protocol.

```mermaid
graph TB
    subgraph "Global State Management"
        GlobalConfig["__config__<br/>(tf_encrypted/config.py:258)"]
        GlobalProtocol["__protocol__<br/>(tf_encrypted/__init__.py:39)"]
        SetConfig["set_config()<br/>(tf_encrypted/__init__.py:86)"]
        SetProtocol["set_protocol()<br/>(tf_encrypted/__init__.py:63)"]
    end
    
    subgraph "Configuration Classes"
        ConfigABC["Config (ABC)<br/>(tf_encrypted/config.py:51)"]
        LocalConfig["LocalConfig<br/>(tf_encrypted/config.py:84)"]
        RemoteConfig["RemoteConfig<br/>(tf_encrypted/config.py:151)"]
    end
    
    subgraph "Player Management"
        Player["Player<br/>(tf_encrypted/player.py)"]
        PlayerList["players property"]
        GetPlayer["get_player() methods"]
    end
    
    subgraph "Protocol Integration"
        ProtocolClass["Protocol classes<br/>(ABY3, Pond, SecureNN)"]
        GetConfigFunc["get_config()<br/>(tf_encrypted/config.py:261)"]
        DebugMode["debug property<br/>(tf_encrypted/config.py:71)"]
    end
    
    ConfigABC --> LocalConfig
    ConfigABC --> RemoteConfig
    
    LocalConfig --> Player
    RemoteConfig --> Player
    ConfigABC --> PlayerList
    ConfigABC --> GetPlayer
    
    SetConfig --> GlobalConfig
    SetProtocol --> GlobalProtocol
    SetConfig --> SetProtocol
    
    ProtocolClass --> GetConfigFunc
    GetConfigFunc --> GlobalConfig
    GlobalConfig --> DebugMode
    
    style ConfigABC fill:#f9f9f9
    style GlobalConfig fill:#e1f5fe
    style SetConfig fill:#fff3e0
```

Sources: [tf_encrypted/__init__.py:39-98](), [tf_encrypted/config.py:51-83](), [tf_encrypted/config.py:258-272]()

## Configuration Types

### Abstract Config Base Class

The `Config` class defines the interface that all configuration implementations must follow, with abstract methods for player management and a debug mode property.

| Method/Property | Purpose | Implementation Required |
|-----------------|---------|------------------------|
| `players` | Returns list of Player objects | Abstract property |
| `get_player(name_or_player)` | Retrieve specific Player by name | Abstract method |
| `debug` | Returns debug mode status | Concrete property |
| `set_debug_mode(debug_mode)` | Sets debug mode | Concrete method |

Sources: [tf_encrypted/config.py:51-82]()

### LocalConfig

`LocalConfig` simulates secure multi-party computation using local threads, where each thread represents a different player. This configuration is primarily used for development, testing, and debugging scenarios.

```mermaid
graph LR
    subgraph "LocalConfig Structure"
        LocalConfigClass["LocalConfig<br/>(tf_encrypted/config.py:84)"]
        JobName["_job_name<br/>(default: 'localhost')"]
        AutoAdd["_auto_add_unknown_players<br/>(default: True)"]
        PlayersList["_players list"]
    end
    
    subgraph "Player Creation"
        AddPlayer["add_player(name)<br/>(tf_encrypted/config.py:115)"]
        PlayerIndex["index = len(_players)"]
        DeviceStr["device: /job:{job}/replica:0/task:0/device:CPU:0"]
        NewPlayer["Player(name, index, device_name)"]
    end
    
    subgraph "Player Lookup"
        GetPlayerMethod["get_player(name_or_player)<br/>(tf_encrypted/config.py:130)"]
        ExistingCheck["Check if Player object"]
        NameLookup["Search by name in _players"]
        AutoCreate["Auto-create if not found<br/>(when auto_add enabled)"]
    end
    
    LocalConfigClass --> JobName
    LocalConfigClass --> AutoAdd
    LocalConfigClass --> PlayersList
    
    AddPlayer --> PlayerIndex
    AddPlayer --> DeviceStr
    AddPlayer --> NewPlayer
    NewPlayer --> PlayersList
    
    GetPlayerMethod --> ExistingCheck
    GetPlayerMethod --> NameLookup
    NameLookup --> AutoCreate
    AutoCreate --> AddPlayer
    
    style LocalConfigClass fill:#f9f9f9
    style AddPlayer fill:#e8f5e8
    style GetPlayerMethod fill:#fff3e0
```

Sources: [tf_encrypted/config.py:84-149]()

### RemoteConfig

`RemoteConfig` manages distributed deployments where players run on separate network hosts. It maintains host mappings and provides TensorFlow server management capabilities.

Key features:
- **Host Mapping**: Maps player names to IP addresses or domain names
- **Ordered Players**: Maintains player order using `OrderedDict` for consistent task assignment
- **Server Management**: Creates and manages TensorFlow distributed servers
- **Cluster Configuration**: Handles TensorFlow cluster specifications

```mermaid
graph TB
    subgraph "RemoteConfig Components"
        RemoteConfigClass["RemoteConfig<br/>(tf_encrypted/config.py:151)"]
        Hostmap["hostmap parameter<br/>(name -> host mapping)"]
        JobName["_job_name<br/>(default: 'tfe')"]
        PlayersDict["_players OrderedDict<br/>(name -> Player)"]
    end
    
    subgraph "Player Initialization"
        HostmapInput["hostmap input"]
        DeviceTemplate["device: /job:{job}/replica:0/task:{task_id}/device:CPU:0"]
        PlayerCreation["Player(name, index, device_name, host)"]
    end
    
    subgraph "Server Management"
        StartServer["start_server(name)<br/>(tf_encrypted/config.py:230)"]
        ClusterSpec["tf.train.ClusterSpec"]
        TFServer["tf.distribute.Server"]
        ConnectServers["connect_servers()<br/>(tf_encrypted/config.py:251)"]
    end
    
    subgraph "File Operations"
        LoadMethod["load(filename)<br/>(tf_encrypted/config.py:184)"]
        SaveMethod["save(filename)<br/>(tf_encrypted/config.py:193)"]
        JSONFile["JSON hostmap file"]
    end
    
    RemoteConfigClass --> Hostmap
    RemoteConfigClass --> JobName
    RemoteConfigClass --> PlayersDict
    
    Hostmap --> HostmapInput
    HostmapInput --> DeviceTemplate
    DeviceTemplate --> PlayerCreation
    PlayerCreation --> PlayersDict
    
    StartServer --> ClusterSpec
    ClusterSpec --> TFServer
    ConnectServers --> ClusterSpec
    
    LoadMethod --> JSONFile
    SaveMethod --> JSONFile
    JSONFile --> Hostmap
    
    style RemoteConfigClass fill:#f9f9f9
    style StartServer fill:#e8f5e8
    style LoadMethod fill:#fff3e0
```

Sources: [tf_encrypted/config.py:151-256]()

## Global State Management

tf-encrypted maintains global state for both configuration and protocol objects, providing a unified interface for accessing these throughout the framework.

### Configuration State

The global configuration is managed through module-level variables and functions:

```mermaid
graph LR
    subgraph "Global Configuration State"
        DefaultConfig["__config__ = LocalConfig()<br/>(tf_encrypted/config.py:258)"]
        GetConfigFunc["get_config()<br/>(tf_encrypted/config.py:261)"]
        SetConfigFunc["set_config(config)<br/>(tf_encrypted/config.py:266)"]
    end
    
    subgraph "Configuration Access"
        GlobalConfigVar["__config__ module variable"]
        ConfigProperty["Returns current config"]
        ConfigUpdate["Updates global __config__"]
    end
    
    subgraph "Integration Points"
        ProtocolAccess["Protocols call get_config()"]
        DebugAccess["Access debug mode"]
        PlayerAccess["Access player configuration"]
    end
    
    DefaultConfig --> GlobalConfigVar
    GetConfigFunc --> ConfigProperty
    ConfigProperty --> GlobalConfigVar
    SetConfigFunc --> ConfigUpdate
    ConfigUpdate --> GlobalConfigVar
    
    ProtocolAccess --> GetConfigFunc
    DebugAccess --> GetConfigFunc
    PlayerAccess --> GetConfigFunc
    
    style DefaultConfig fill:#e1f5fe
    style GetConfigFunc fill:#fff3e0
    style SetConfigFunc fill:#e8f5e8
```

Sources: [tf_encrypted/config.py:258-272]()

### Protocol State Management

The protocol state is managed through the main tf-encrypted module, with automatic method injection into the global namespace:

```mermaid
graph TB
    subgraph "Protocol State Variables"
        GlobalProtocol["__protocol__ = None<br/>(tf_encrypted/__init__.py:39)"]
        AllProtFuncs["__all_prot_funcs__<br/>(tf_encrypted/__init__.py:40)"]
    end
    
    subgraph "Protocol Management Functions"
        SetProtocol["set_protocol(prot)<br/>(tf_encrypted/__init__.py:63)"]
        GetProtocol["get_protocol()<br/>(tf_encrypted/__init__.py:54)"]
        UpdateProtocol["_update_protocol(prot)<br/>(tf_encrypted/__init__.py:48)"]
    end
    
    subgraph "Method Injection Process"
        ResetNames["Reset all protocol function names<br/>(tf_encrypted/__init__.py:72)"]
        InspectMethods["inspect.getmembers(prot)<br/>(tf_encrypted/__init__.py:77)"]
        PublicMethods["Filter public methods<br/>(tf_encrypted/__init__.py:78)"]
        GlobalsUpdate["globals()[name] = func<br/>(tf_encrypted/__init__.py:80)"]
    end
    
    subgraph "Default Protocol"
        DefaultABY3["set_protocol(ABY3())<br/>(tf_encrypted/__init__.py:98)"]
    end
    
    SetProtocol --> ResetNames
    SetProtocol --> InspectMethods
    InspectMethods --> PublicMethods
    PublicMethods --> GlobalsUpdate
    SetProtocol --> UpdateProtocol
    UpdateProtocol --> GlobalProtocol
    
    GetProtocol --> GlobalProtocol
    AllProtFuncs --> ResetNames
    
    DefaultABY3 --> SetProtocol
    
    style SetProtocol fill:#e8f5e8
    style GlobalProtocol fill:#e1f5fe
    style DefaultABY3 fill:#fff3e0
```

Sources: [tf_encrypted/__init__.py:39-98]()

## Player Management

Players represent the different parties in secure multi-party computation protocols. The configuration system manages player creation, lookup, and device assignment.

### Player Properties

Each `Player` object contains:
- **Name**: String identifier for the player
- **Index**: Numeric position in the player list
- **Device Name**: TensorFlow device specification
- **Host**: Network address (RemoteConfig only)

### Player Lookup Patterns

Both configuration types implement player lookup with different behaviors:

| Configuration | Lookup Behavior | Auto-creation |
|---------------|-----------------|---------------|
| LocalConfig | Search by name, auto-create if enabled | Yes (default) |
| RemoteConfig | Dictionary lookup by name | No |

Sources: [tf_encrypted/config.py:130-142](), [tf_encrypted/config.py:215-222]()

## Debug Configuration

The debug mode affects protocol behavior and performance optimizations throughout the framework:

### Debug Mode Effects

```mermaid
graph LR
    subgraph "Debug Mode Impact"
        DebugProperty["debug property<br/>(tf_encrypted/config.py:71)"]
        DebugModeVar["debug_mode instance variable"]
    end
    
    subgraph "Protocol Behavior Changes"
        TFFunction["@tf.function decorator<br/>disabled when debug=True"]
        MemoizeCache["@memoize decorator<br/>caching disabled when debug=True"]
        FunctionDecorator["function() decorator<br/>(tf_encrypted/protocol/protocol.py:184)"]
        MemoizeDecorator["memoize() decorator<br/>(tf_encrypted/protocol/protocol.py:106)"]
    end
    
    subgraph "Development Benefits"
        EasierDebugging["Easier Python debugging"]
        MemoryUsage["Reduced memory usage"]
        DirectExecution["Direct function execution"]
    end
    
    DebugProperty --> DebugModeVar
    DebugModeVar --> TFFunction
    DebugModeVar --> MemoizeCache
    
    FunctionDecorator --> TFFunction
    MemoizeDecorator --> MemoizeCache
    
    TFFunction --> EasierDebugging
    TFFunction --> DirectExecution
    MemoizeCache --> MemoryUsage
    
    style DebugProperty fill:#f9f9f9
    style TFFunction fill:#e8f5e8
    style MemoizeCache fill:#fff3e0
```

Sources: [tf_encrypted/config.py:71-81](), [tf_encrypted/protocol/protocol.py:106-107](), [tf_encrypted/protocol/protocol.py:184-185]()

## Integration with Protocols

The configuration system integrates tightly with protocol execution through several mechanisms:

### Configuration Access in Protocols

Protocols access configuration through the global `get_config()` function, primarily for:
- **Debug Mode**: Controlling decorator behavior
- **Player Information**: Accessing player lists and device assignments
- **Execution Environment**: Understanding local vs. distributed setup

### Protocol Context Management

Protocols can temporarily override the global protocol state using context managers:

```mermaid
graph TB
    subgraph "Protocol Context Management"
        ProtocolEnter["Protocol.__enter__()<br/>(tf_encrypted/protocol/protocol.py:28)"]
        SaveLastProtocol["self.last_protocol = tfe.get_protocol()"]
        SetNewProtocol["tfe.set_protocol(self)"]
        ProtocolExit["Protocol.__exit__()<br/>(tf_encrypted/protocol/protocol.py:33)"]
        RestoreProtocol["tfe.set_protocol(self.last_protocol)"]
    end
    
    subgraph "Usage Pattern"
        WithStatement["with Protocol() as prot:"]
        ProtocolOperations["# protocol operations"]
        AutoRestore["# automatic restoration"]
    end
    
    WithStatement --> ProtocolEnter
    ProtocolEnter --> SaveLastProtocol
    ProtocolEnter --> SetNewProtocol
    ProtocolOperations --> ProtocolExit
    ProtocolExit --> RestoreProtocol
    
    style ProtocolEnter fill:#e8f5e8
    style WithStatement fill:#fff3e0
    style RestoreProtocol fill:#e1f5fe
```

Sources: [tf_encrypted/protocol/protocol.py:28-39]()

### Configuration-to-Protocol Linkage

When `set_config()` is called, it automatically resets the protocol to ensure consistency between configuration and protocol state:

```python
def set_config(config: Config) -> None:
    set_global_config(config)
    set_protocol(None)  # Reset protocol when config changes
```

Sources: [tf_encrypted/__init__.py:86-93]()

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/convert/convert.py](tf_encrypted/convert/convert.py)

</details>



## Purpose and Scope

This document covers tf-encrypted's model conversion system, which transforms TensorFlow and ONNX models into tf-encrypted's secure computation format. The conversion pipeline enables existing plaintext models to be executed under secure multi-party computation protocols without requiring model retraining.

For information about the resulting Keras-compatible API after conversion, see [Keras Integration](#5). For details about the underlying MPC protocols that execute the converted models, see [MPC Protocols](#3.1).

## Conversion Pipeline Overview

The tf-encrypted model conversion system follows a multi-stage pipeline that standardizes different input formats through ONNX before generating secure computation graphs:

```mermaid
graph TB
    subgraph "Input Models"
        TFModel["TensorFlow Model (.pb)"]
        KerasModel["tf.keras.Model"]
        ONNXModel["ONNX Model (.onnx)"]
        ModelProto["onnx.ModelProto"]
    end
    
    subgraph "Conversion Pipeline"
        tf2onnx["tf2onnx.convert.from_keras"]
        ONNXLoader["onnx.load"]
        ModelProtoStage["ONNX ModelProto"]
    end
    
    subgraph "TFE Conversion"
        Converter["tf_encrypted.convert.Converter"]
        InitializerBuilder["_build_initializer"]
        NodeBuilder["_build_node"]
        ForwardBuilder["_build_forward"]
        BackwardBuilder["_build_backward"]
    end
    
    subgraph "Output"
        DefinedModel["DefinedModel (BaseModel)"]
        TFENodes["TFE Nodes"]
        ForwardFunc["Forward Function"]
        BackwardFunc["Backward Function"]
    end
    
    TFModel --> tf2onnx
    KerasModel --> tf2onnx
    ONNXModel --> ONNXLoader
    ModelProto --> ModelProtoStage
    
    tf2onnx --> ModelProtoStage
    ONNXLoader --> ModelProtoStage
    
    ModelProtoStage --> Converter
    Converter --> InitializerBuilder
    Converter --> NodeBuilder
    Converter --> ForwardBuilder
    Converter --> BackwardBuilder
    
    InitializerBuilder --> DefinedModel
    NodeBuilder --> TFENodes
    ForwardBuilder --> ForwardFunc
    BackwardBuilder --> BackwardFunc
    
    TFENodes --> DefinedModel
    ForwardFunc --> DefinedModel
    BackwardFunc --> DefinedModel
```

Sources: [tf_encrypted/convert/convert.py:51-109]()

## Supported Input Formats

The `Converter` class accepts multiple input model formats:

| Format | File Extension | Processing Method |
|--------|----------------|------------------|
| TensorFlow SavedModel | `.pb` | `tf.keras.load_model` → `tf2onnx.convert.from_keras` |
| Keras Model | N/A (object) | `tf2onnx.convert.from_keras` |
| ONNX Model | `.onnx` | `onnx.load` |
| ONNX ModelProto | N/A (object) | Direct processing |

All input formats are normalized to ONNX `ModelProto` format before TFE conversion begins. The system uses `tf2onnx` optimizers by default, with the ability to disable specific optimizations like batch normalization fusion.

Sources: [tf_encrypted/convert/convert.py:76-108]()

## The Converter Class

The `Converter` class manages the entire conversion process and maintains state during model transformation:

```mermaid
graph TB
    subgraph "Converter State"
        Config["config: Config"]
        Protocol["protocol: Protocol"]
        Initializers["initializers: dict"]
        TrainableWeights["trainable_weights: list"]
        NodeOp["node_op: dict"]
    end
    
    subgraph "Conversion Methods"
        Convert["convert()"]
        BuildInitializer["_build_initializer()"]
        BuildNode["_build_node()"]
        BuildForward["_build_forward()"]
        BuildBackward["_build_backward()"]
    end
    
    subgraph "Dependencies"
        GetConfig["get_config()"]
        SetProtocol["tfe.set_protocol()"]
        BuildNodeFunc["build_node()"]
        ModelProvider["model_provider: Player"]
    end
    
    Config --> Convert
    Protocol --> Convert
    GetConfig --> Config
    SetProtocol --> Protocol
    
    Convert --> BuildInitializer
    Convert --> BuildNode
    Convert --> BuildForward
    Convert --> BuildBackward
    
    BuildNodeFunc --> BuildNode
    ModelProvider --> BuildNode
    
    BuildInitializer --> Initializers
    BuildNode --> TrainableWeights
    BuildNode --> NodeOp
```

The constructor accepts optional `config` and `protocol` parameters, defaulting to global TFE settings. The `model_provider` parameter specifies which player will provide the model weights during secure computation.

Sources: [tf_encrypted/convert/convert.py:31-50](), [tf_encrypted/convert/convert.py:68-75]()

## Conversion Process Details

### Initializer Extraction

The `_build_initializer` method extracts model weights from ONNX initializers:

```mermaid
graph LR
    subgraph "ONNX Initializer"
        InitName["initializer.name"]
        InitDims["initializer.dims"]
        InitDataType["initializer.data_type"]
        InitRawData["initializer.raw_data"]
    end
    
    subgraph "Processing"
        MapDataType["TENSOR_TYPE_TO_NP_TYPE"]
        NumpyFromBuffer["np.frombuffer()"]
        Reshape["data.reshape()"]
        TensorConvert["tf.convert_to_tensor()"]
    end
    
    subgraph "Output"
        TFTensor["tf.Tensor"]
        InitializersDict["initializers[name]"]
    end
    
    InitDataType --> MapDataType
    InitRawData --> NumpyFromBuffer
    InitDims --> Reshape
    
    MapDataType --> NumpyFromBuffer
    NumpyFromBuffer --> Reshape
    Reshape --> TensorConvert
    TensorConvert --> TFTensor
    TFTensor --> InitializersDict
```

Sources: [tf_encrypted/convert/convert.py:171-182]()

### Node Building

The `_build_node` method constructs TFE computation nodes from ONNX graph nodes:

- Maps ONNX node inputs to either initializers or input shapes
- Calls `build_node` function from the nodes module to create TFE nodes
- Tracks output shapes for subsequent nodes

Sources: [tf_encrypted/convert/convert.py:184-208]()

### Forward Function Generation

The `_build_forward` method creates a closure that executes the model's forward pass:

```python
def forward_function(x):
    node_outputs = {}
    # Map inputs
    for index, input in enumerate(model_proto.graph.input):
        node_outputs[input.name] = x[index]
    # Execute nodes sequentially
    for node in nodes:
        # ... process each node
    # Return outputs
    return res
```

Sources: [tf_encrypted/convert/convert.py:210-231]()

## DefinedModel Output

The conversion process produces a `DefinedModel` class that extends `BaseModel` and provides the interface for secure computation:

```mermaid
graph TB
    subgraph "DefinedModel Components"
        TFENodes["tfe_nodes: dict"]
        ForwardFunc["forward_func: callable"]
        BackwardBuilder["backward_builder: callable"]
        Weights["weights: list"]
        BackwardFunc["backward_func: callable"]
    end
    
    subgraph "BaseModel Interface"
        Call["call(inputs)"]
        Backward["backward(d_y)"]
        Compile["compile(optimizer, loss)"]
    end
    
    subgraph "Runtime Dependencies"
        TFETensor["TFETensor inputs"]
        Optimizer["optimizer"]
        Loss["loss function"]
    end
    
    TFENodes --> Call
    ForwardFunc --> Call
    BackwardFunc --> Backward
    BackwardBuilder --> Compile
    
    TFETensor --> Call
    Optimizer --> Compile
    Loss --> Compile
    
    Call --> TFETensor
    Backward --> TFETensor
```

Key characteristics:
- **Lazy backward function creation**: The backward function is only built when `compile()` is called
- **TFETensor compatibility**: All inputs and outputs must be `TFETensor` instances
- **Weight aggregation**: Collects weights from all TFE nodes for optimization

Sources: [tf_encrypted/convert/convert.py:110-169]()

## Integration with MPC Protocols

The converted model integrates with tf-encrypted's protocol system through several mechanisms:

- **Protocol specification**: The `Converter` accepts a protocol parameter or uses the global protocol
- **Model provider**: Weights are associated with a specific player in the MPC setup
- **TFETensor operations**: All computations use protocol-specific tensor operations
- **Secure gradients**: The backward pass uses secure gradient computation

The conversion process is protocol-agnostic, allowing the same converted model to work with different MPC protocols (Pond, ABY3, SecureNN) by changing the global protocol configuration.

Sources: [tf_encrypted/convert/convert.py:42-46](), [tf_encrypted/convert/convert.py:68-75]()

---

# Page: Keras Integration

# Keras Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/keras/engine/base_layer.py](tf_encrypted/keras/engine/base_layer.py)
- [tf_encrypted/keras/layers/__init__.py](tf_encrypted/keras/layers/__init__.py)
- [tf_encrypted/keras/layers/dense.py](tf_encrypted/keras/layers/dense.py)
- [tf_encrypted/keras/layers/normalization.py](tf_encrypted/keras/layers/normalization.py)
- [tf_encrypted/keras/layers/normalization_test.py](tf_encrypted/keras/layers/normalization_test.py)
- [tf_encrypted/keras/layers/pooling.py](tf_encrypted/keras/layers/pooling.py)
- [tf_encrypted/keras/layers/pooling_test.py](tf_encrypted/keras/layers/pooling_test.py)
- [tf_encrypted/keras/models/sequential.py](tf_encrypted/keras/models/sequential.py)
- [tf_encrypted/keras/models/sequential_test.py](tf_encrypted/keras/models/sequential_test.py)

</details>



This document covers tf-encrypted's Keras-compatible API for building and training neural networks under secure multi-party computation. The Keras integration provides familiar layer abstractions, model construction patterns, and training workflows that operate on encrypted data while maintaining compatibility with standard TensorFlow Keras models.

For information about the underlying MPC protocols that power these operations, see [MPC Protocols](#3.1). For details about model conversion from TensorFlow/ONNX formats, see [Model Conversion](#4).

## Architecture Overview

The tf-encrypted Keras integration mirrors the structure of TensorFlow Keras but operates on encrypted tensors through MPC protocols. The system consists of three main components: a base layer framework, specific layer implementations, and model orchestration.

### System Architecture

```mermaid
graph TB
    subgraph "TF Encrypted Keras API"
        BaseLayer["Layer (Abstract Base)"]
        Sequential["Sequential Model"]
        
        subgraph "Layer Types"
            Dense["Dense Layer"]
            Conv2D["Conv2D Layer"]
            Pooling["Pooling Layers"]
            BatchNorm["BatchNormalization"]
            Activation["Activation Layers"]
        end
        
        subgraph "Model Operations"
            ModelFromConfig["model_from_config()"]
            CloneModel["clone_model()"]
            SetWeights["set_weights()"]
            Compile["compile()"]
        end
        
        subgraph "Training Components"
            Optimizers["TFE Optimizers"]
            Losses["TFE Loss Functions"]
            Backward["backward() methods"]
        end
    end
    
    subgraph "External Integration"
        TFKeras["tf.keras Models"]
        TFEProtocols["MPC Protocols"]
        TFETensors["Encrypted Tensors"]
    end
    
    BaseLayer --> Dense
    BaseLayer --> Conv2D
    BaseLayer --> Pooling
    BaseLayer --> BatchNorm
    BaseLayer --> Activation
    
    Sequential --> BaseLayer
    Sequential --> ModelFromConfig
    Sequential --> CloneModel
    Sequential --> SetWeights
    Sequential --> Compile
    
    Compile --> Optimizers
    Compile --> Losses
    BaseLayer --> Backward
    
    ModelFromConfig --> TFKeras
    CloneModel --> TFKeras
    
    Dense --> TFETensors
    Conv2D --> TFETensors
    Pooling --> TFETensors
    
    TFETensors --> TFEProtocols
    
    style BaseLayer fill:#e1f5fe
    style Sequential fill:#fff3e0
    style TFETensors fill:#e8f5e8
```

Sources: [tf_encrypted/keras/engine/base_layer.py:1-156](), [tf_encrypted/keras/models/sequential.py:1-252](), [tf_encrypted/keras/layers/__init__.py:1-33]()

## Base Layer Framework

The foundation of the Keras integration is the abstract `Layer` class that defines the interface all layers must implement. This class handles weight management, layer building, and provides the calling mechanism that orchestrates forward and backward passes.

### Layer Lifecycle

```mermaid
graph TD
    Init["__init__()"]
    Call["__call__()"]
    Build["build()"]
    Forward["call()"]
    Backward["backward()"]
    
    Init --> Call
    Call --> BuildCheck{"built?"}
    BuildCheck -->|No| Build
    BuildCheck -->|Yes| Forward
    Build --> Forward
    Forward --> Backward
    
    subgraph "Weight Management"
        AddWeight["add_weight()"]
        SetWeights["set_weights()"]
        WeightsList["self.weights[]"]
    end
    
    Build --> AddWeight
    AddWeight --> WeightsList
    SetWeights --> WeightsList
    
    subgraph "MPC Integration"
        PrivateVars["TFEPrivateVariable"]
        PublicVars["TFEPublicVariable"]
        DefinePrivate["tfe.define_private_variable()"]
    end
    
    AddWeight --> DefinePrivate
    DefinePrivate --> PrivateVars
    SetWeights --> PrivateVars
    
    style Build fill:#e1f5fe
    style Forward fill:#fff3e0
    style Backward fill:#e8f5e8
```

The `Layer` base class provides several key methods:

- **`build(input_shape)`**: Creates layer weights based on input dimensions
- **`call(inputs)`**: Implements the forward pass computation  
- **`backward(d_y)`**: Implements gradient computation for training
- **`add_weight(variable, make_private=True)`**: Registers weights as private or public variables

Sources: [tf_encrypted/keras/engine/base_layer.py:17-156]()

## Layer Implementations

tf-encrypted provides implementations for common neural network layer types, each adapted to work with encrypted tensors and MPC operations.

### Available Layer Types

| Layer Type | Class Name | Purpose |
|------------|------------|---------|
| Dense | `Dense` | Fully connected layer with matrix multiplication |
| Convolutional | `Conv2D`, `DepthwiseConv2D` | 2D convolution operations |
| Pooling | `MaxPooling2D`, `AveragePooling2D` | Spatial downsampling |
| Global Pooling | `GlobalMaxPooling2D`, `GlobalAveragePooling2D` | Global spatial reduction |
| Normalization | `BatchNormalization` | Batch normalization with moving statistics |
| Activation | `ReLU`, `Activation` | Non-linear activation functions |
| Utility | `Flatten`, `Reshape` | Tensor shape manipulation |

### Dense Layer Architecture

```mermaid
graph LR
    Input["inputs"]
    Kernel["self.kernel"]
    Bias["self.bias"]
    Matmul["tfe.matmul()"]
    Add["+ bias"]
    Activation["activation()"]
    Output["outputs"]
    
    Input --> Matmul
    Kernel --> Matmul
    Matmul --> Add
    Bias --> Add
    Add --> Activation
    Activation --> Output
    
    subgraph "Weight Initialization"
        KernelInit["kernel_initializer"]
        BiasInit["bias_initializer"]
        AddWeightKernel["add_weight(kernel)"]
        AddWeightBias["add_weight(bias)"]
    end
    
    KernelInit --> AddWeightKernel
    BiasInit --> AddWeightBias
    AddWeightKernel --> Kernel
    AddWeightBias --> Bias
    
    subgraph "Backward Pass"
        GradWeights["grad_weights"]
        GradInput["d_x"]
        BackwardCompute["Dense.backward()"]
    end
    
    Output --> BackwardCompute
    BackwardCompute --> GradWeights
    BackwardCompute --> GradInput
    
    style Matmul fill:#e1f5fe
    style Activation fill:#fff3e0
```

The `Dense` layer demonstrates the typical pattern for layer implementation:

- **Initialization**: Configure units, activation, and weight initializers
- **Build phase**: Create kernel and bias weights based on input shape  
- **Forward pass**: Perform `tfe.matmul(inputs, kernel) + bias` and apply activation
- **Backward pass**: Compute gradients for weights and inputs using chain rule

Sources: [tf_encrypted/keras/layers/dense.py:1-144]()

### Pooling Layer Implementation

The pooling layers show how tf-encrypted handles spatial operations with proper data format management and gradient computation.

```mermaid
graph TD
    PoolInput["inputs"]
    DataFormatCheck{"data_format == 'channels_first'?"}
    Transpose1["tfe.transpose([0,3,1,2])"]
    PoolOp["pool_function()"]
    Transpose2["tfe.transpose([0,2,3,1])"]
    PoolOutput["outputs"]
    
    PoolInput --> DataFormatCheck
    DataFormatCheck -->|No| Transpose1
    DataFormatCheck -->|Yes| PoolOp
    Transpose1 --> PoolOp
    PoolOp --> Transpose2
    Transpose2 --> PoolOutput
    
    subgraph "MaxPool Specific"
        MaxPoolWithArgmax["tfe.maxpool2d_with_argmax()"]
        Argmax["argmax indices"]
        MaxBackward["MaxPooling2D.backward()"]
    end
    
    subgraph "AvgPool Specific"  
        AvgPoolOp["tfe.avgpool2d()"]
        AvgBackward["AveragePooling2D.backward()"]
        Scalar["1 / pool_size"]
    end
    
    PoolOp --> MaxPoolWithArgmax
    PoolOp --> AvgPoolOp
    MaxPoolWithArgmax --> Argmax
    Argmax --> MaxBackward
    AvgPoolOp --> AvgBackward
    Scalar --> AvgBackward
    
    style PoolOp fill:#e1f5fe
    style MaxPoolWithArgmax fill:#fff3e0
    style AvgPoolOp fill:#e8f5e8
```

Sources: [tf_encrypted/keras/layers/pooling.py:1-450]()

## Sequential Model System

The `Sequential` model provides the primary interface for building and training neural networks by stacking layers in sequence.

### Model Construction Flow

```mermaid
graph TD
    CreateSeq["Sequential()"]
    AddLayer["add(layer)"]
    LayerCheck{"isinstance(layer, Layer)?"}
    InputCheck{"first layer?"}
    CreateInput["Input(batch_shape)"]
    BuildLayer["layer(input)"]
    AppendLayer["_layers.append(layer)"]
    
    CreateSeq --> AddLayer
    AddLayer --> LayerCheck
    LayerCheck -->|Yes| InputCheck
    LayerCheck -->|No| TypeError["TypeError"]
    InputCheck -->|Yes| CreateInput
    InputCheck -->|No| BuildLayer
    CreateInput --> BuildLayer
    BuildLayer --> AppendLayer
    
    subgraph "Model Operations"
        CallModel["model(inputs)"]
        CompileModel["compile(optimizer, loss)"]
        FitBatch["fit_batch(x, y)"]
        SetModelWeights["set_weights(weights)"]
    end
    
    AppendLayer --> CallModel
    AppendLayer --> CompileModel
    AppendLayer --> SetModelWeights
    CompileModel --> FitBatch
    
    subgraph "Model Conversion"
        ModelFromConfig["model_from_config()"]
        CloneModel["clone_model()"]
        InstantiateTFELayer["_instantiate_tfe_layer()"]
    end
    
    ModelFromConfig --> InstantiateTFELayer
    CloneModel --> ModelFromConfig
    
    style BuildLayer fill:#e1f5fe
    style CompileModel fill:#fff3e0
    style ModelFromConfig fill:#e8f5e8
```

### Training Integration

The Sequential model integrates with tf-encrypted optimizers and loss functions to enable secure training:

```mermaid
graph LR
    Model["Sequential Model"]
    Compile["compile()"]
    Optimizer["TFE Optimizer"]
    Loss["TFE Loss Function"]
    
    FitBatch["fit_batch(x, y)"]
    Forward["Forward Pass"]
    LossCompute["Loss Computation"]
    Backward["Backward Pass"]
    ApplyGradients["Apply Gradients"]
    
    Model --> Compile
    Compile --> Optimizer
    Compile --> Loss
    
    Model --> FitBatch
    FitBatch --> Forward
    Forward --> LossCompute
    LossCompute --> Backward
    Backward --> ApplyGradients
    
    Loss --> LossCompute
    Optimizer --> ApplyGradients
    
    subgraph "Layer-wise Backward"
        LayerBackward["layer.backward(d_y)"]
        GradWeights["grad_weights"]
        OptimizerApply["optimizer.apply_gradients()"]
    end
    
    Backward --> LayerBackward
    LayerBackward --> GradWeights
    GradWeights --> OptimizerApply
    ApplyGradients --> OptimizerApply
    
    style Forward fill:#e1f5fe
    style LossCompute fill:#fff3e0
    style Backward fill:#e8f5e8
```

Sources: [tf_encrypted/keras/models/sequential.py:13-252]()

## Model Conversion and Compatibility

tf-encrypted provides utilities to convert existing TensorFlow Keras models into tf-encrypted equivalents, enabling easy migration of existing models to secure computation.

### Conversion Process

```mermaid
graph TD
    TFModel["tf.keras.Model"]
    GetConfig["model.get_config()"]
    GetWeights["model.get_weights()"]
    
    ModelFromConfig["model_from_config()"]
    ParseLayers["Parse layer configs"]
    InstantiateLayers["_instantiate_tfe_layer()"]
    CreateTFEModel["TFE Sequential"]
    SetWeights["set_weights()"]
    
    TFModel --> GetConfig
    TFModel --> GetWeights
    GetConfig --> ModelFromConfig
    ModelFromConfig --> ParseLayers
    ParseLayers --> InstantiateLayers
    InstantiateLayers --> CreateTFEModel
    CreateTFEModel --> SetWeights
    GetWeights --> SetWeights
    
    subgraph "Layer Mapping"
        LayerType["keras_layer_config['class_name']"]
        TFELayerClass["tfe.keras.layers.{LayerType}"]
        LayerConfig["keras_layer_config['config']"]
        InstantiateLayer["TFELayerClass(**config)"]
    end
    
    InstantiateLayers --> LayerType
    LayerType --> TFELayerClass
    ParseLayers --> LayerConfig
    LayerConfig --> InstantiateLayer
    TFELayerClass --> InstantiateLayer
    
    subgraph "Clone Model"
        CloneModel["clone_model()"]
        DirectConversion["config + weights"]
    end
    
    TFModel --> CloneModel
    CloneModel --> DirectConversion
    DirectConversion --> CreateTFEModel
    
    style ModelFromConfig fill:#e1f5fe
    style InstantiateLayers fill:#fff3e0
    style CloneModel fill:#e8f5e8
```

The conversion system supports mapping standard Keras layer types to their tf-encrypted equivalents:

| Keras Layer | TFE Layer | Notes |
|-------------|-----------|-------|
| `tf.keras.layers.Dense` | `tfe.keras.layers.Dense` | Direct mapping |
| `tf.keras.layers.Conv2D` | `tfe.keras.layers.Conv2D` | Supports standard conv parameters |
| `tf.keras.layers.BatchNormalization` | `tfe.keras.layers.BatchNormalization` | Uses pre-computed statistics |
| `tf.keras.layers.ReLU` | `tfe.keras.layers.ReLU` | Secure approximation |

Sources: [tf_encrypted/keras/models/sequential.py:182-252]()

## Testing and Validation

The Keras integration includes comprehensive testing utilities to ensure correctness and compatibility with standard Keras operations.

### Testing Framework

```mermaid
graph TD
    TestSuite["Keras Test Suite"]
    
    subgraph "Test Types"
        AgreementTest["agreement_test()"]
        LayerTest["layer_test()"]
        ModelTest["Sequential Tests"]
    end
    
    subgraph "Validation Methods"
        TFComparison["TF Keras Comparison"]
        ShapeValidation["Output Shape Validation"]
        WeightValidation["Weight Setting Validation"]
        BackwardValidation["Gradient Computation Tests"]
    end
    
    TestSuite --> AgreementTest
    TestSuite --> LayerTest
    TestSuite --> ModelTest
    
    AgreementTest --> TFComparison
    LayerTest --> ShapeValidation
    ModelTest --> WeightValidation
    ModelTest --> BackwardValidation
    
    subgraph "Protocol Testing"
        PondTest["Pond Protocol Tests"]
        ABY3Test["ABY3 Protocol Tests"]
        TrainingTest["Training Validation"]
    end
    
    ModelTest --> PondTest
    ModelTest --> ABY3Test
    ModelTest --> TrainingTest
    
    style AgreementTest fill:#e1f5fe
    style TFComparison fill:#fff3e0
    style TrainingTest fill:#e8f5e8
```

Sources: [tf_encrypted/keras/models/sequential_test.py:1-211](), [tf_encrypted/keras/layers/pooling_test.py:1-124](), [tf_encrypted/keras/layers/normalization_test.py:1-71]()

---

# Page: Layers

# Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/keras/engine/base_layer.py](tf_encrypted/keras/engine/base_layer.py)
- [tf_encrypted/keras/layers/__init__.py](tf_encrypted/keras/layers/__init__.py)
- [tf_encrypted/keras/layers/convolutional.py](tf_encrypted/keras/layers/convolutional.py)
- [tf_encrypted/keras/layers/convolutional_test.py](tf_encrypted/keras/layers/convolutional_test.py)
- [tf_encrypted/keras/layers/dense.py](tf_encrypted/keras/layers/dense.py)
- [tf_encrypted/keras/layers/normalization.py](tf_encrypted/keras/layers/normalization.py)
- [tf_encrypted/keras/layers/normalization_test.py](tf_encrypted/keras/layers/normalization_test.py)
- [tf_encrypted/keras/layers/pooling.py](tf_encrypted/keras/layers/pooling.py)
- [tf_encrypted/keras/layers/pooling_test.py](tf_encrypted/keras/layers/pooling_test.py)
- [tf_encrypted/keras/models/sequential.py](tf_encrypted/keras/models/sequential.py)
- [tf_encrypted/keras/models/sequential_test.py](tf_encrypted/keras/models/sequential_test.py)

</details>



This document covers the tf-encrypted Keras layer system, which provides neural network layer implementations that operate on encrypted tensors. These layers form the building blocks for constructing privacy-preserving neural networks using secure multi-party computation protocols.

For information about complete model construction and training workflows, see [Models and Training](#5.2). For details about loss functions and optimizers used with these layers, see [Loss Functions and Optimizers](#5.3).

## Architecture Overview

The tf-encrypted layer system follows the Keras API design pattern, with all layers inheriting from a common base class. The system supports both forward and backward passes for training, weight management, and automatic shape inference.

```mermaid
graph TD
    subgraph "Layer Inheritance Hierarchy"
        BaseLayer["Layer<br/>(base_layer.py)"]
        
        subgraph "Core Layers"
            Dense["Dense"]
            Input["Input"]
            Flatten["Flatten"]
            Reshape["Reshape"]
        end
        
        subgraph "Convolutional Layers"
            Conv2D["Conv2D"]
            DepthwiseConv2D["DepthwiseConv2D"]
        end
        
        subgraph "Pooling Layers"
            Pooling2D["Pooling2D<br/>(abstract)"]
            MaxPooling2D["MaxPooling2D"]
            AveragePooling2D["AveragePooling2D"]
            GlobalPooling2D["GlobalPooling2D<br/>(abstract)"]
            GlobalMaxPooling2D["GlobalMaxPooling2D"]
            GlobalAveragePooling2D["GlobalAveragePooling2D"]
        end
        
        subgraph "Activation & Normalization"
            Activation["Activation"]
            ReLU["ReLU"]
            BatchNormalization["BatchNormalization"]
        end
    end
    
    BaseLayer --> Dense
    BaseLayer --> Input
    BaseLayer --> Flatten
    BaseLayer --> Reshape
    BaseLayer --> Conv2D
    BaseLayer --> DepthwiseConv2D
    BaseLayer --> Pooling2D
    BaseLayer --> GlobalPooling2D
    BaseLayer --> Activation
    BaseLayer --> ReLU
    BaseLayer --> BatchNormalization
    
    Pooling2D --> MaxPooling2D
    Pooling2D --> AveragePooling2D
    GlobalPooling2D --> GlobalMaxPooling2D
    GlobalPooling2D --> GlobalAveragePooling2D
    Conv2D --> DepthwiseConv2D
```

Sources: [tf_encrypted/keras/layers/__init__.py:1-33](), [tf_encrypted/keras/engine/base_layer.py:17-156]()

## Base Layer Class

The `Layer` class in [tf_encrypted/keras/engine/base_layer.py:17-156]() provides the foundation for all neural network layers. It implements the core lifecycle methods and weight management functionality.

### Layer Lifecycle

```mermaid
graph LR
    subgraph "Layer Lifecycle"
        Init["__init__()<br/>Configure parameters"]
        Call["__call__()<br/>Entry point"]
        Build["build()<br/>Create weights"]
        Forward["call()<br/>Forward pass"]
        Backward["backward()<br/>Gradient computation"]
    end
    
    Init --> Call
    Call --> Build
    Build --> Forward
    Forward --> Backward
    
    subgraph "Weight Management"
        AddWeight["add_weight()<br/>Register parameters"]
        SetWeights["set_weights()<br/>Update from numpy/tensors"]
        WeightList["self.weights<br/>List of variables"]
    end
    
    Build --> AddWeight
    AddWeight --> WeightList
    SetWeights --> WeightList
```

The base layer supports key configuration options through its constructor:

| Parameter | Type | Description |
|-----------|------|-------------|
| `trainable` | bool | Whether layer parameters should be updated during training |
| `name` | str | Layer identifier for debugging and visualization |
| `input_shape` | tuple | Expected input tensor shape including batch dimension |
| `lazy_normalization` | bool | Defer gradient normalization by batch size |

Sources: [tf_encrypted/keras/engine/base_layer.py:34-68](), [tf_encrypted/keras/engine/base_layer.py:94-112]()

## Core Layer Types

### Dense Layer

The `Dense` layer implements fully-connected linear transformations with optional bias and activation functions. It performs the operation: `output = activation(dot(input, kernel) + bias)`.

```python
# Key parameters from dense.py
units: int                    # Output dimensionality
activation: str or callable   # Activation function
use_bias: bool               # Whether to include bias term
kernel_initializer: str      # Weight initialization method
```

The layer uses `tfe.matmul()` for matrix multiplication and supports backward pass computation for training.

Sources: [tf_encrypted/keras/layers/dense.py:11-144]()

### Convolutional Layers

#### Conv2D Layer

The `Conv2D` layer performs 2D convolution operations on 4D input tensors. It supports both `channels_first` and `channels_last` data formats with automatic transposition.

Key implementation details:
- Uses `tfe.conv2d()` for the convolution operation
- Supports only square kernels (height == width)
- Implements complex backward pass for gradient computation
- Handles padding calculations for `SAME` and `VALID` modes

#### DepthwiseConv2D Layer

Extends `Conv2D` to implement depthwise separable convolutions, where each input channel is convolved separately with its own set of filters.

Sources: [tf_encrypted/keras/layers/convolutional.py:19-314](), [tf_encrypted/keras/layers/convolutional.py:316-634]()

### Pooling Layers

The pooling layer hierarchy provides spatial downsampling operations:

```mermaid
graph TD
    subgraph "Pooling Implementation"
        Pooling2D["Pooling2D<br/>Abstract base class"]
        MaxPool["MaxPooling2D<br/>tfe.maxpool2d"]
        AvgPool["AveragePooling2D<br/>tfe.avgpool2d"]
        
        GlobalPool["GlobalPooling2D<br/>Abstract base class"]
        GlobalMax["GlobalMaxPooling2D<br/>reduce_max_with_argmax"]
        GlobalAvg["GlobalAveragePooling2D<br/>reduce_sum + scalar"]
    end
    
    Pooling2D --> MaxPool
    Pooling2D --> AvgPool
    GlobalPool --> GlobalMax
    GlobalPool --> GlobalAvg
    
    subgraph "Common Parameters"
        PoolSize["pool_size: (int, int)<br/>Pooling window dimensions"]
        Strides["strides: (int, int)<br/>Step size"]
        Padding["padding: 'valid'|'same'<br/>Border handling"]
        DataFormat["data_format: str<br/>Channel order"]
    end
```

**MaxPooling2D** tracks argmax indices for gradient computation during backpropagation, while **AveragePooling2D** uses a simple averaging operation that can be reversed by distributing gradients uniformly.

Sources: [tf_encrypted/keras/layers/pooling.py:11-450]()

### Normalization Layer

The `BatchNormalization` layer implements batch normalization using pre-computed moving statistics. Unlike standard batch normalization, it operates with fixed mean and variance values rather than computing them from the current batch.

Key characteristics:
- Uses public variables for normalization parameters (gamma, beta, moving_mean, moving_variance)
- Pre-computes denominator `1/sqrt(variance + epsilon)` to avoid repeated sqrt operations
- Supports both `center` and `scale` options
- Axis parameter supports channels at positions 1 or 3

Sources: [tf_encrypted/keras/layers/normalization.py:13-246]()

## Weight Management System

The layer system provides sophisticated weight management that bridges numpy arrays, TensorFlow tensors, and encrypted private variables.

```mermaid
graph TD
    subgraph "Weight Lifecycle"
        NumpyWeights["Numpy Arrays<br/>Initial weights"]
        PrivateVars["TFE Private Variables<br/>Encrypted weights"]
        PublicVars["TFE Public Variables<br/>BN parameters"]
        
        AddWeight["add_weight()<br/>Create and register"]
        SetWeights["set_weights()<br/>Update from external"]
        ReadValue["weight.read_value()<br/>Access for computation"]
    end
    
    NumpyWeights --> AddWeight
    AddWeight --> PrivateVars
    AddWeight --> PublicVars
    
    NumpyWeights --> SetWeights
    SetWeights --> PrivateVars
    SetWeights --> PublicVars
    
    PrivateVars --> ReadValue
    PublicVars --> ReadValue
    
    subgraph "Weight Types by Layer"
        DenseWeights["Dense: kernel, bias<br/>(private)"]
        ConvWeights["Conv2D: kernel, bias<br/>(private)"]
        BNWeights["BatchNorm: gamma, beta,<br/>moving_mean, moving_variance<br/>(public)"]
    end
```

The `add_weight()` method automatically converts weights to private variables unless explicitly marked as public (used for BatchNormalization parameters).

Sources: [tf_encrypted/keras/engine/base_layer.py:114-123](), [tf_encrypted/keras/engine/base_layer.py:124-143]()

## Data Format Handling

Most layers support both `channels_first` (NCHW) and `channels_last` (NHWC) data formats. The layers automatically handle format conversion using `tfe.transpose()` operations.

| Layer Type | Internal Format | Conversion Logic |
|------------|----------------|------------------|
| Conv2D | channels_first | Transpose if input is channels_last |
| Pooling | channels_first | Transpose input and output if needed |
| BatchNorm | matches input | No conversion required |
| Dense | N/A | Operates on 2D tensors |

Sources: [tf_encrypted/keras/layers/convolutional.py:174-185](), [tf_encrypted/keras/layers/pooling.py:59-67]()

## Testing and Validation

The layer system includes comprehensive testing utilities that validate layer implementations against their TensorFlow Keras equivalents.

Key testing functions:
- `agreement_test()`: Compares TFE layer output with TensorFlow Keras
- `layer_test()`: Validates layer instantiation and basic functionality

Sources: [tf_encrypted/keras/layers/convolutional_test.py:1-139](), [tf_encrypted/keras/layers/pooling_test.py:1-124](), [tf_encrypted/keras/layers/normalization_test.py:1-71]()

# Layers

This document covers the tf-encrypted Keras layer system, which provides neural network layer implementations that operate on encrypted tensors. These layers form the building blocks for constructing privacy-preserving neural networks using secure multi-party computation protocols.

For information about complete model construction and training workflows, see [Models and Training](#5.2). For details about loss functions and optimizers used with these layers, see [Loss Functions and Optimizers](#5.3).

## Architecture Overview

The tf-encrypted layer system follows the Keras API design pattern, with all layers inheriting from a common base class. The system supports both forward and backward passes for training, weight management, and automatic shape inference.

```mermaid
graph TD
    subgraph "Layer Inheritance Hierarchy"
        BaseLayer["Layer<br/>(base_layer.py)"]
        
        subgraph "Core Layers"
            Dense["Dense"]
            Input["Input"]
            Flatten["Flatten"]
            Reshape["Reshape"]
        end
        
        subgraph "Convolutional Layers"
            Conv2D["Conv2D"]
            DepthwiseConv2D["DepthwiseConv2D"]
        end
        
        subgraph "Pooling Layers"
            Pooling2D["Pooling2D<br/>(abstract)"]
            MaxPooling2D["MaxPooling2D"]
            AveragePooling2D["AveragePooling2D"]
            GlobalPooling2D["GlobalPooling2D<br/>(abstract)"]
            GlobalMaxPooling2D["GlobalMaxPooling2D"]
            GlobalAveragePooling2D["GlobalAveragePooling2D"]
        end
        
        subgraph "Activation & Normalization"
            Activation["Activation"]
            ReLU["ReLU"]
            BatchNormalization["BatchNormalization"]
        end
    end
    
    BaseLayer --> Dense
    BaseLayer --> Input
    BaseLayer --> Flatten
    BaseLayer --> Reshape
    BaseLayer --> Conv2D
    BaseLayer --> DepthwiseConv2D
    BaseLayer --> Pooling2D
    BaseLayer --> GlobalPooling2D
    BaseLayer --> Activation
    BaseLayer --> ReLU
    BaseLayer --> BatchNormalization
    
    Pooling2D --> MaxPooling2D
    Pooling2D --> AveragePooling2D
    GlobalPooling2D --> GlobalMaxPooling2D
    GlobalPooling2D --> GlobalAveragePooling2D
    Conv2D --> DepthwiseConv2D
```

Sources: [tf_encrypted/keras/layers/__init__.py:1-33](), [tf_encrypted/keras/engine/base_layer.py:17-156]()

## Base Layer Class

The `Layer` class in [tf_encrypted/keras/engine/base_layer.py:17-156]() provides the foundation for all neural network layers. It implements the core lifecycle methods and weight management functionality.

### Layer Lifecycle

```mermaid
graph LR
    subgraph "Layer Lifecycle"
        Init["__init__()<br/>Configure parameters"]
        Call["__call__()<br/>Entry point"]
        Build["build()<br/>Create weights"]
        Forward["call()<br/>Forward pass"]
        Backward["backward()<br/>Gradient computation"]
    end
    
    Init --> Call
    Call --> Build
    Build --> Forward
    Forward --> Backward
    
    subgraph "Weight Management"
        AddWeight["add_weight()<br/>Register parameters"]
        SetWeights["set_weights()<br/>Update from numpy/tensors"]
        WeightList["self.weights<br/>List of variables"]
    end
    
    Build --> AddWeight
    AddWeight --> WeightList
    SetWeights --> WeightList
```

The base layer supports key configuration options through its constructor:

| Parameter | Type | Description |
|-----------|------|-------------|
| `trainable` | bool | Whether layer parameters should be updated during training |
| `name` | str | Layer identifier for debugging and visualization |
| `input_shape` | tuple | Expected input tensor shape including batch dimension |
| `lazy_normalization` | bool | Defer gradient normalization by batch size |

Sources: [tf_encrypted/keras/engine/base_layer.py:34-68](), [tf_encrypted/keras/engine/base_layer.py:94-112]()

## Core Layer Types

### Dense Layer

The `Dense` layer implements fully-connected linear transformations with optional bias and activation functions. It performs the operation: `output = activation(dot(input, kernel) + bias)`.

```python
# Key parameters from dense.py
units: int                    # Output dimensionality
activation: str or callable   # Activation function
use_bias: bool               # Whether to include bias term
kernel_initializer: str      # Weight initialization method
```

The layer uses `tfe.matmul()` for matrix multiplication and supports backward pass computation for training.

Sources: [tf_encrypted/keras/layers/dense.py:11-144]()

### Convolutional Layers

#### Conv2D Layer

The `Conv2D` layer performs 2D convolution operations on 4D input tensors. It supports both `channels_first` and `channels_last` data formats with automatic transposition.

Key implementation details:
- Uses `tfe.conv2d()` for the convolution operation
- Supports only square kernels (height == width)
- Implements complex backward pass for gradient computation
- Handles padding calculations for `SAME` and `VALID` modes

#### DepthwiseConv2D Layer

Extends `Conv2D` to implement depthwise separable convolutions, where each input channel is convolved separately with its own set of filters.

Sources: [tf_encrypted/keras/layers/convolutional.py:19-314](), [tf_encrypted/keras/layers/convolutional.py:316-634]()

### Pooling Layers

The pooling layer hierarchy provides spatial downsampling operations:

```mermaid
graph TD
    subgraph "Pooling Implementation"
        Pooling2D["Pooling2D<br/>Abstract base class"]
        MaxPool["MaxPooling2D<br/>tfe.maxpool2d"]
        AvgPool["AveragePooling2D<br/>tfe.avgpool2d"]
        
        GlobalPool["GlobalPooling2D<br/>Abstract base class"]
        GlobalMax["GlobalMaxPooling2D<br/>reduce_max_with_argmax"]
        GlobalAvg["GlobalAveragePooling2D<br/>reduce_sum + scalar"]
    end
    
    Pooling2D --> MaxPool
    Pooling2D --> AvgPool
    GlobalPool --> GlobalMax
    GlobalPool --> GlobalAvg
    
    subgraph "Common Parameters"
        PoolSize["pool_size: (int, int)<br/>Pooling window dimensions"]
        Strides["strides: (int, int)<br/>Step size"]
        Padding["padding: 'valid'|'same'<br/>Border handling"]
        DataFormat["data_format: str<br/>Channel order"]
    end
```

**MaxPooling2D** tracks argmax indices for gradient computation during backpropagation, while **AveragePooling2D** uses a simple averaging operation that can be reversed by distributing gradients uniformly.

Sources: [tf_encrypted/keras/layers/pooling.py:11-450]()

### Normalization Layer

The `BatchNormalization` layer implements batch normalization using pre-computed moving statistics. Unlike standard batch normalization, it operates with fixed mean and variance values rather than computing them from the current batch.

Key characteristics:
- Uses public variables for normalization parameters (gamma, beta, moving_mean, moving_variance)
- Pre-computes denominator `1/sqrt(variance + epsilon)` to avoid repeated sqrt operations
- Supports both `center` and `scale` options
- Axis parameter supports channels at positions 1 or 3

Sources: [tf_encrypted/keras/layers/normalization.py:13-246]()

## Weight Management System

The layer system provides sophisticated weight management that bridges numpy arrays, TensorFlow tensors, and encrypted private variables.

```mermaid
graph TD
    subgraph "Weight Lifecycle"
        NumpyWeights["Numpy Arrays<br/>Initial weights"]
        PrivateVars["TFE Private Variables<br/>Encrypted weights"]
        PublicVars["TFE Public Variables<br/>BN parameters"]
        
        AddWeight["add_weight()<br/>Create and register"]
        SetWeights["set_weights()<br/>Update from external"]
        ReadValue["weight.read_value()<br/>Access for computation"]
    end
    
    NumpyWeights --> AddWeight
    AddWeight --> PrivateVars
    AddWeight --> PublicVars
    
    NumpyWeights --> SetWeights
    SetWeights --> PrivateVars
    SetWeights --> PublicVars
    
    PrivateVars --> ReadValue
    PublicVars --> ReadValue
    
    subgraph "Weight Types by Layer"
        DenseWeights["Dense: kernel, bias<br/>(private)"]
        ConvWeights["Conv2D: kernel, bias<br/>(private)"]
        BNWeights["BatchNorm: gamma, beta,<br/>moving_mean, moving_variance<br/>(public)"]
    end
```

The `add_weight()` method automatically converts weights to private variables unless explicitly marked as public (used for BatchNormalization parameters).

Sources: [tf_encrypted/keras/engine/base_layer.py:114-123](), [tf_encrypted/keras/engine/base_layer.py:124-143]()

## Data Format Handling

Most layers support both `channels_first` (NCHW) and `channels_last` (NHWC) data formats. The layers automatically handle format conversion using `tfe.transpose()` operations.

| Layer Type | Internal Format | Conversion Logic |
|------------|----------------|------------------|
| Conv2D | channels_first | Transpose if input is channels_last |
| Pooling | channels_first | Transpose input and output if needed |
| BatchNorm | matches input | No conversion required |
| Dense | N/A | Operates on 2D tensors |

Sources: [tf_encrypted/keras/layers/convolutional.py:174-185](), [tf_encrypted/keras/layers/pooling.py:59-67]()

## Testing and Validation

The layer system includes comprehensive testing utilities that validate layer implementations against their TensorFlow Keras equivalents.

Key testing functions:
- `agreement_test()`: Compares TFE layer output with TensorFlow Keras
- `layer_test()`: Validates layer instantiation and basic functionality

Sources: [tf_encrypted/keras/layers/convolutional_test.py:1-139](), [tf_encrypted/keras/layers/pooling_test.py:1-124](), [tf_encrypted/keras/layers/normalization_test.py:1-71]()

---

# Page: Models and Training

# Models and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/keras/engine/base_layer.py](tf_encrypted/keras/engine/base_layer.py)
- [tf_encrypted/keras/layers/dense.py](tf_encrypted/keras/layers/dense.py)
- [tf_encrypted/keras/layers/normalization.py](tf_encrypted/keras/layers/normalization.py)
- [tf_encrypted/keras/layers/normalization_test.py](tf_encrypted/keras/layers/normalization_test.py)
- [tf_encrypted/keras/models/sequential.py](tf_encrypted/keras/models/sequential.py)
- [tf_encrypted/keras/models/sequential_test.py](tf_encrypted/keras/models/sequential_test.py)

</details>



This section covers the construction, compilation, and training of neural network models using tf-encrypted's Keras-compatible API. The focus is on the `Sequential` model class and its integration with the secure multi-party computation protocols.

For information about individual layer implementations, see [Layers](#5.1). For details about loss functions and optimizers, see [Loss Functions and Optimizers](#5.3).

## Sequential Model Architecture

The tf-encrypted Keras API centers around the `Sequential` class, which provides a familiar interface for building neural networks while maintaining compatibility with secure computation protocols.

### Sequential Model Class Hierarchy

```mermaid
graph TD
    BaseModel["BaseModel<br/>base_model.py"]
    Sequential["Sequential<br/>sequential.py"]
    Layer["Layer<br/>base_layer.py"]
    
    Dense["Dense<br/>dense.py"]
    BatchNorm["BatchNormalization<br/>normalization.py"]
    Conv2D["Conv2D"]
    
    Sequential --> BaseModel
    Dense --> Layer
    BatchNorm --> Layer
    Conv2D --> Layer
    
    Sequential -.-> Dense
    Sequential -.-> BatchNorm
    Sequential -.-> Conv2D
    
    BaseModel --> |"compile()"| Optimizer["optimizers"]
    BaseModel --> |"compile()"| Loss["losses"]
```

Sources: [tf_encrypted/keras/models/sequential.py:13-25](), [tf_encrypted/keras/engine/base_layer.py:17-33]()

## Model Construction

### Basic Sequential Model Creation

The `Sequential` class follows the standard Keras pattern of sequential layer stacking:

```mermaid
graph LR
    Init["Sequential()"] --> AddLayer1["add(Dense(2))"]
    AddLayer1 --> AddLayer2["add(Dense(3))"]
    AddLayer2 --> Ready["Model Ready"]
    
    subgraph "Internal Process"
        CheckInputLayer["Check if InputLayer needed"]
        CreateInputLayer["Create Input layer"]
        ConnectLayers["Connect layers via call()"]
        UpdateWeights["Append layer.weights to model.weights"]
    end
    
    AddLayer1 --> CheckInputLayer
    CheckInputLayer --> CreateInputLayer
    CreateInputLayer --> ConnectLayers
    ConnectLayers --> UpdateWeights
```

The model construction process involves several key steps in the `add()` method:

| Step | Method | Purpose |
|------|---------|---------|
| Layer validation | `isinstance(layer, Layer)` | Ensures only valid layers are added |
| Input layer creation | `Input(batch_shape=batch_shape)` | Auto-creates input layer for first layer |
| Layer connection | `layer(x)` or `layer(self.outputs[0])` | Connects layers in sequence |
| Weight aggregation | `self.weights.append(layer.weights)` | Collects all trainable parameters |

Sources: [tf_encrypted/keras/models/sequential.py:26-93]()

### Model Configuration and Cloning

tf-encrypted provides utilities for converting standard Keras models:

```mermaid
graph TD
    TFModel["tf.keras.Sequential"] --> GetConfig["model.get_config()"]
    TFModel --> GetWeights["model.get_weights()"]
    
    GetConfig --> ModelFromConfig["model_from_config()"]
    GetWeights --> SetWeights["tfe_model.set_weights()"]
    
    ModelFromConfig --> InstantiateLayer["_instantiate_tfe_layer()"]
    InstantiateLayer --> GetTFELayer["getattr(tfe.keras.layers, class_name)"]
    
    ModelFromConfig --> TFEModel["tfe.keras.Sequential"]
    SetWeights --> TFEModel
    
    subgraph "Alternative Path"
        TFModel2["tf.keras.Model"] --> CloneModel["clone_model()"]
        CloneModel --> TFEModel2["tfe.keras.Sequential"]
    end
```

Sources: [tf_encrypted/keras/models/sequential.py:182-222](), [tf_encrypted/keras/models/sequential.py:224-251]()

## Model Compilation

The compilation process configures the model for training by setting the optimizer and loss function:

### Compilation Workflow

```mermaid
graph LR
    CompileCall["model.compile(optimizer, loss)"] --> GetOptimizer["optimizers.get(optimizer)"]
    GetOptimizer --> SetOptimizer["self._optimizer = optimizer"]
    CompileCall --> SetLoss["self._loss = loss"]
    
    SetOptimizer --> ValidateOptimizer["assert optimizer is not None"]
    SetLoss --> ValidateLoss["assert loss is not None"]
    
    ValidateOptimizer --> CompileWeights["optimizer.compile(self.weights)"]
    ValidateLoss --> CompileWeights
```

The `compile()` method performs these operations:
- Resolves optimizer from string or instance using `optimizers.get()`
- Validates that both optimizer and loss are specified
- Calls `optimizer.compile(self.weights)` to prepare the optimizer for the model's parameter structure

Sources: [tf_encrypted/keras/models/sequential.py:132-144]()

## Training Process

### Forward and Backward Pass Implementation

The training process in tf-encrypted follows a manual gradient computation approach due to the secure computation requirements:

```mermaid
graph TB
    subgraph "Forward Pass"
        ForwardInput["inputs"] --> Layer1Call["layer1.call(inputs)"]
        Layer1Call --> Layer2Call["layer2.call(layer1_output)"]
        Layer2Call --> ForwardOutput["model_output"]
    end
    
    subgraph "Training Step"
        FitBatch["fit_batch(x, y)"] --> Forward["Forward pass"]
        Forward --> ComputeLoss["loss(y_pred, y_true)"]
        ComputeLoss --> Backward["backward(d_loss)"]
    end
    
    subgraph "Backward Pass"
        Backward --> LayerNBackward["layers[n].backward(d_y)"]
        LayerNBackward --> ApplyGrads["optimizer.apply_gradients()"]
        ApplyGrads --> LayerN1Backward["layers[n-1].backward(d_y)"]
        LayerN1Backward --> ApplyGrads2["optimizer.apply_gradients()"]
    end
    
    Forward --> ForwardInput
    Backward --> LayerNBackward
```

### Layer-Level Backward Pass

Each layer implements its own `backward()` method. For example, the `Dense` layer:

| Component | Computation | Implementation |
|-----------|-------------|----------------|
| Activation derivative | `d_y = activation_deriv(y, d_y)` | Applied if activation function exists |
| Input gradient | `d_x = matmul(d_y, kernel.transpose())` | Gradient w.r.t. input for next layer |
| Weight gradient | `d_weights = matmul(x.transpose(), d_y)` | Gradient w.r.t. kernel weights |
| Bias gradient | `d_bias = d_y.reduce_sum(axis=0)` | Gradient w.r.t. bias (if used) |

Sources: [tf_encrypted/keras/models/sequential.py:125-130](), [tf_encrypted/keras/layers/dense.py:119-143]()

## Weight Management

### Weight Types and Conversion

tf-encrypted handles different weight representations for secure computation:

```mermaid
graph LR
    subgraph "Input Types"
        NumpyWeights["np.ndarray"]
        TFEPrivateVar["TFEPrivateVariable"]
        TFEPrivateTensor["TFEPrivateTensor"]
    end
    
    subgraph "Conversion Process"
        CheckType["isinstance(weights[0], weights_types)"]
        ConvertPrivate["tfe.define_private_variable(weight)"]
        ReadValue["weights[i].read_value()"]
    end
    
    subgraph "Assignment"
        Reshape["weights[i].reshape(shape)"]
        Assign["tfe.assign(w, reshaped_weight)"]
    end
    
    NumpyWeights --> ConvertPrivate
    TFEPrivateVar --> ReadValue
    TFEPrivateTensor --> ReadValue
    
    ConvertPrivate --> Reshape
    ReadValue --> Reshape
    Reshape --> Assign
```

### Layer Weight Initialization

The base `Layer` class provides `add_weight()` for weight management:

```python
def add_weight(self, variable, make_private=True):
    if make_private:
        variable = tfe.define_private_variable(variable)
        self.weights.append(variable)
    else:
        variable = tfe.define_public_variable(variable)
        self.weights.append(variable)
    return variable
```

Sources: [tf_encrypted/keras/engine/base_layer.py:114-122](), [tf_encrypted/keras/engine/base_layer.py:124-143]()

## Training Example Workflow

The complete training workflow integrates model construction, compilation, and iterative training:

```mermaid
graph TD
    CreateModel["model = Sequential()"] --> AddLayers["model.add(Dense(...))"]
    AddLayers --> DefineData["x = tfe.define_private_variable(data)"]
    DefineData --> Compile["model.compile(optimizer, loss)"]
    
    Compile --> TrainingLoop["Training Loop"]
    
    subgraph "Training Loop"
        Forward["y_pred = model(x)"]
        ComputeLoss["loss_value = loss(y_pred, y)"]
        BackwardPass["model.fit_batch(x, y)"]
    end
    
    TrainingLoop --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> BackwardPass
    BackwardPass --> TrainingLoop
```

This workflow demonstrates the integration between tf-encrypted's secure computation protocols and the familiar Keras training interface, enabling privacy-preserving machine learning with minimal changes to existing code patterns.

Sources: [tf_encrypted/keras/models/sequential_test.py:135-157](), [tf_encrypted/keras/models/sequential_test.py:15-25]()

---

# Page: Loss Functions and Optimizers

# Loss Functions and Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/keras/losses.py](tf_encrypted/keras/losses.py)
- [tf_encrypted/keras/losses_test.py](tf_encrypted/keras/losses_test.py)

</details>



This document covers the loss functions available in tf-encrypted's Keras-compatible API for training neural networks in secure multi-party computation environments. The implementation provides secure equivalents of common loss functions used in machine learning, with built-in gradient computation for backpropagation.

For information about Keras layer implementations, see [5.1](#5.1). For model construction and training workflows, see [5.2](#5.2).

## Loss Function Architecture

The tf-encrypted loss function system follows a class-based architecture similar to TensorFlow Keras, with a base `Loss` class that wraps individual loss computation functions. Each loss class also implements gradient computation methods required for secure training.

```mermaid
classDiagram
    class Loss {
        +loss_fn
        +_fn_kwargs
        +call(y_true, y_pred)
        +__call__(y_true, y_pred)
    }
    
    class BinaryCrossentropy {
        +from_logits: bool
        +lazy_normalization: bool
        +grad(y_true, y_pred)
    }
    
    class MeanSquaredError {
        +grad(y_true, y_pred)
    }
    
    class CategoricalCrossentropy {
        +from_logits: bool
        +lazy_normalization: bool
        +grad(y_true, y_pred)
    }
    
    Loss <|-- BinaryCrossentropy
    Loss <|-- MeanSquaredError
    Loss <|-- CategoricalCrossentropy
    
    BinaryCrossentropy --> binary_crossentropy : "uses"
    BinaryCrossentropy --> binary_crossentropy_from_logits : "uses"
    MeanSquaredError --> mean_squared_error : "uses"
    CategoricalCrossentropy --> categorical_crossentropy : "uses"
    CategoricalCrossentropy --> categorical_crossentropy_from_logits : "uses"
```

**Sources:** [tf_encrypted/keras/losses.py:1-138]()

## Available Loss Functions

tf-encrypted currently implements three main types of loss functions, each designed to work with secure multi-party computation protocols:

| Loss Function | Class Name | Purpose | Logits Support |
|---------------|------------|---------|----------------|
| Binary Cross-entropy | `BinaryCrossentropy` | Binary classification tasks | Yes |
| Mean Squared Error | `MeanSquaredError` | Regression tasks | N/A |
| Categorical Cross-entropy | `CategoricalCrossentropy` | Multi-class classification | Yes |

### Binary Cross-entropy Loss

The `BinaryCrossentropy` class implements secure binary cross-entropy computation with support for both probability and logit inputs.

```mermaid
flowchart TD
    input[["y_true, y_pred"]] --> from_logits{"from_logits?"}
    from_logits -->|Yes| sigmoid["tfe.sigmoid(y_pred)"]
    from_logits -->|No| direct["Direct computation"]
    sigmoid --> bce_logits["binary_crossentropy_from_logits"]
    direct --> bce["binary_crossentropy"]
    bce_logits --> output[["Loss value"]]
    bce --> output
```

**Sources:** [tf_encrypted/keras/losses.py:33-74]()

### Mean Squared Error Loss

The `MeanSquaredError` class provides secure MSE computation commonly used for regression tasks:

```mermaid
flowchart LR
    y_true[["y_true"]] --> diff["y_true - y_pred"]
    y_pred[["y_pred"]] --> diff
    diff --> square["out.square()"]
    square --> sum["out.reduce_sum(axis=0)"]
    sum --> normalize["* batch_size_inv"]
    normalize --> mse[["MSE Loss"]]
```

**Sources:** [tf_encrypted/keras/losses.py:76-95]()

### Categorical Cross-entropy Loss

The `CategoricalCrossentropy` class handles multi-class classification with optional softmax computation:

```mermaid
flowchart TD
    input[["y_true, y_pred"]] --> from_logits{"from_logits?"}
    from_logits -->|Yes| softmax["tfe.keras.activations.softmax(y_pred)"]
    from_logits -->|No| direct["Direct computation"]
    softmax --> cce_logits["categorical_crossentropy_from_logits"]
    direct --> cce["categorical_crossentropy"]
    cce_logits --> output[["Loss value"]]
    cce --> output
```

**Sources:** [tf_encrypted/keras/losses.py:97-138]()

## Implementation Details

### Base Loss Class Structure

The base `Loss` class provides a consistent interface for all loss functions:

- `loss_fn`: The underlying loss computation function
- `_fn_kwargs`: Additional keyword arguments for the loss function
- `call()`: Primary method for computing loss values
- `__call__()`: Python callable interface

**Sources:** [tf_encrypted/keras/losses.py:5-31]()

### Secure Computation Features

All loss functions are implemented using tf-encrypted's secure tensor operations:

- **Batch Normalization**: Loss values are normalized by batch size using secure division
- **Lazy Normalization**: Optional parameter to defer normalization for gradient computation
- **Secure Logarithms**: Uses `tfe.log()` for secure logarithmic operations
- **Secure Activation Functions**: Integrates with `tfe.sigmoid()` and `tfe.keras.activations.softmax()`

**Sources:** [tf_encrypted/keras/losses.py:61-95]()

## Gradient Computation

Each loss class implements a `grad()` method that computes gradients with respect to predictions, essential for backpropagation in secure training:

### Binary Cross-entropy Gradients

```python
# Gradient computation for binary cross-entropy
grad = y_pred - y_true
if not self.lazy_normalization:
    grad = grad * batch_size_inv
```

### Mean Squared Error Gradients

```python
# Gradient computation for MSE
grad = 2 * (y_pred - y_true) * batch_size_inv
```

### Categorical Cross-entropy Gradients

```python
# Gradient computation for categorical cross-entropy
if self.from_logits:
    y_pred = tfe.keras.activations.softmax(y_pred)
grad = y_pred - y_true
if not self.lazy_normalization:
    grad = grad * batch_size_inv
```

**Sources:** [tf_encrypted/keras/losses.py:50-125]()

## Usage Patterns

### Basic Loss Function Usage

```python
# Binary classification example
loss_fn = tfe.keras.losses.BinaryCrossentropy()
loss_value = loss_fn(y_true, y_pred)

# Regression example
mse_loss = tfe.keras.losses.MeanSquaredError()
loss_value = mse_loss(y_true, y_pred)

# Multi-class classification with logits
categorical_loss = tfe.keras.losses.CategoricalCrossentropy(from_logits=True)
loss_value = categorical_loss(y_true, y_pred)
```

### Gradient Computation for Training

```python
# Computing gradients for backpropagation
loss_fn = tfe.keras.losses.BinaryCrossentropy()
loss_value = loss_fn(y_true, y_pred)
gradients = loss_fn.grad(y_true, y_pred)
```

**Sources:** [tf_encrypted/keras/losses_test.py:13-104]()

## Testing and Validation

The loss functions are extensively tested against TensorFlow's equivalent implementations to ensure correctness:

```mermaid
flowchart LR
    numpy_data[["NumPy Arrays"]] --> tfe_vars["tfe.define_private_variable()"]
    numpy_data --> tf_tensors["tf.convert_to_tensor()"]
    tfe_vars --> tfe_loss["TFE Loss Function"]
    tf_tensors --> tf_loss["TF Loss Function"]
    tfe_loss --> tfe_result["TFE Result"]
    tf_loss --> tf_result["TF Result"]
    tfe_result --> comparison["np.testing.assert_allclose()"]
    tf_result --> comparison
    comparison --> validation[["Validation Complete"]]
```

The test suite validates:
- **Loss Value Accuracy**: Comparing secure loss computation with TensorFlow equivalents
- **Gradient Correctness**: Verifying gradient computation matches expected mathematical derivatives
- **Protocol Compatibility**: Testing with different MPC protocols (ABY3 for categorical cross-entropy)

**Sources:** [tf_encrypted/keras/losses_test.py:1-108]()

## Optimizer Support

Currently, tf-encrypted does not include dedicated optimizer implementations in the provided codebase. Optimization is typically handled at the model training level through manual gradient application or integration with the broader training workflow described in [5.2](#5.2).

Future optimizer implementations would likely follow a similar pattern to the loss functions, providing secure equivalents of common optimizers like SGD, Adam, and RMSprop with appropriate gradient clipping and parameter update mechanisms for secure computation.

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/keras/layers/flatten.py](tf_encrypted/keras/layers/flatten.py)
- [tf_encrypted/keras/layers/flatten_test.py](tf_encrypted/keras/layers/flatten_test.py)
- [tf_encrypted/keras/layers/relu.py](tf_encrypted/keras/layers/relu.py)
- [tf_encrypted/keras/layers/relu_test.py](tf_encrypted/keras/layers/relu_test.py)
- [tf_encrypted/keras/testing_utils.py](tf_encrypted/keras/testing_utils.py)

</details>



This document covers the testing and validation infrastructure for tf-encrypted's Keras integration, focusing on ensuring correctness of layer implementations and compatibility with TensorFlow's standard behavior. The testing framework provides utilities to validate that secure multi-party computation layers produce the same results as their plaintext TensorFlow counterparts.

For information about the broader testing framework used across the entire tf-encrypted codebase, see [Testing Framework](#8.2). For details about Keras layer implementations themselves, see [Layers](#5.1).

## Testing Framework Architecture

The tf-encrypted Keras testing system is built around comparing secure computation results with standard TensorFlow operations to ensure correctness. The framework provides specialized utilities for testing both forward and backward passes of neural network layers.

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        TestingUtils["testing_utils.py<br/>Main testing functions"]
        AgreementTest["agreement_test()<br/>TF vs TFE comparison"]
        LayerTest["layer_test()<br/>Single layer validation"]
        SanitizeArgs["_sanitize_testing_args()<br/>Input preparation"]
    end
    
    subgraph "Test Cases"
        FlattenTest["flatten_test.py<br/>Flatten layer tests"]
        ReLUTest["relu_test.py<br/>ReLU activation tests"]
        OtherTests["...<br/>Other layer tests"]
    end
    
    subgraph "Layer Implementations"
        FlattenLayer["flatten.py<br/>Flatten layer"]
        ReLULayer["relu.py<br/>ReLU layer"]
        OtherLayers["...<br/>Other layers"]
    end
    
    subgraph "External Dependencies"
        TFKeras["tf.keras.layers<br/>Reference implementation"]
        NumPyTesting["numpy.testing<br/>Assertion utilities"]
        PyTest["pytest<br/>Test runner"]
    end
    
    TestingUtils --> AgreementTest
    TestingUtils --> LayerTest
    TestingUtils --> SanitizeArgs
    
    AgreementTest --> FlattenTest
    AgreementTest --> ReLUTest
    AgreementTest --> OtherTests
    
    FlattenTest --> FlattenLayer
    ReLUTest --> ReLULayer
    OtherTests --> OtherLayers
    
    AgreementTest --> TFKeras
    AgreementTest --> NumPyTesting
    FlattenTest --> PyTest
    ReLUTest --> PyTest
    
    style TestingUtils fill:#e1f5fe
    style AgreementTest fill:#fff3e0
    style FlattenTest fill:#e8f5e8
```

**Sources:** [tf_encrypted/keras/testing_utils.py:1-112](), [tf_encrypted/keras/layers/flatten_test.py:1-37](), [tf_encrypted/keras/layers/relu_test.py:1-26]()

## Agreement Testing Methodology

The core validation approach uses the `agreement_test` function to ensure that tf-encrypted layers produce identical results to their TensorFlow counterparts. This methodology validates both forward passes and backward passes (gradients) when available.

### Agreement Test Workflow

```mermaid
sequenceDiagram
    participant Test as "Test Case"
    participant AgreementTest as "agreement_test()"
    participant TFELayer as "tfe.keras Layer"
    participant TFLayer as "tf.keras Layer"
    participant Validation as "Validation"
    
    Test->>AgreementTest: "Call with layer class & parameters"
    AgreementTest->>AgreementTest: "_sanitize_testing_args()"
    
    par TFE Execution
        AgreementTest->>TFELayer: "Create layer instance"
        AgreementTest->>TFELayer: "Forward pass with private data"
        AgreementTest->>TFELayer: "Backward pass (if implemented)"
        TFELayer->>AgreementTest: "Returns encrypted results"
        AgreementTest->>AgreementTest: "reveal().to_native()"
    and TF Execution
        AgreementTest->>TFLayer: "Create reference layer"
        AgreementTest->>TFLayer: "Forward pass with same data"
        AgreementTest->>TFLayer: "GradientTape for gradients"
        TFLayer->>AgreementTest: "Returns plaintext results"
    end
    
    AgreementTest->>Validation: "np.testing.assert_allclose()"
    Validation->>Test: "Pass/Fail result"
```

**Sources:** [tf_encrypted/keras/testing_utils.py:9-65]()

### Key Testing Parameters

The agreement test accepts several important parameters for customization:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `tfe_layer_cls` | tf-encrypted layer class to test | Required |
| `kwargs` | Layer initialization arguments | `None` |
| `batch_input_shape` | Input tensor shape | Generated if not provided |
| `batch_input_data` | Input data array | Random data if not provided |
| `rtol` | Relative tolerance for comparison | `1e-1` |
| `atol` | Absolute tolerance for comparison | `1e-8` |

**Sources:** [tf_encrypted/keras/testing_utils.py:9-17]()

## Testing Utilities Implementation

### Input Data Sanitization

The `_sanitize_testing_args` function ensures that test cases have appropriate input data and shapes, generating random test data when needed:

- If `batch_input_data` is `None`, generates random data based on `batch_input_shape`
- If `batch_input_shape` is `None`, infers shape from provided data
- Replaces `None` dimensions with default size of 2
- Uses `10 * np.random.random()` for generating test data

**Sources:** [tf_encrypted/keras/testing_utils.py:98-111]()

### Layer Test Function

The `layer_test` function provides a simpler testing interface for basic layer functionality:

- Creates a `Sequential` model with the target layer
- Feeds private input data through the model
- Validates basic forward pass execution
- Returns output for additional custom validation

**Sources:** [tf_encrypted/keras/testing_utils.py:67-96]()

## Test Case Patterns

### Flatten Layer Testing

The `TestFlatten` class demonstrates the standard testing pattern:

```mermaid
graph LR
    subgraph "Test Methods"
        RankFour["test_flatten_rank_four()<br/>[4, 5, 2, 2] input"]
        RankOne["test_flatten_rank_one()<br/>[4] input"]
        ChannelsFirst["test_flatten_channels_first()<br/>data_format parameter"]
    end
    
    subgraph "Core Implementation"
        CoreFlatten["_core_flatten()<br/>Shared test logic"]
        AgreementTest["agreement_test()<br/>TF vs TFE validation"]
    end
    
    subgraph "Layer Under Test"
        FlattenLayer["tfe.keras.layers.Flatten<br/>Actual implementation"]
    end
    
    RankFour --> CoreFlatten
    RankOne --> CoreFlatten
    ChannelsFirst --> CoreFlatten
    
    CoreFlatten --> AgreementTest
    AgreementTest --> FlattenLayer
    
    style CoreFlatten fill:#e1f5fe
    style AgreementTest fill:#fff3e0
```

**Sources:** [tf_encrypted/keras/layers/flatten_test.py:13-33]()

### ReLU Layer Testing

The `TestActivation` class follows a similar pattern with activation-specific considerations:

- Tests basic ReLU functionality with default parameters
- Uses higher relative tolerance (`rtol=0.1`) due to secure computation approximations
- Focuses on fixed input shape `[4, 5]` for consistent testing

**Sources:** [tf_encrypted/keras/layers/relu_test.py:10-22]()

## Validation Approaches

### Forward Pass Validation

Forward pass validation ensures that the secure computation produces the same results as plaintext computation:

1. **Data Preparation**: Input data is wrapped using `tfe.define_private_variable()`
2. **Execution**: Both tf-encrypted and TensorFlow layers process the same input
3. **Result Extraction**: tf-encrypted results are revealed using `.reveal().to_native()`
4. **Comparison**: Results are compared using `np.testing.assert_allclose()`

**Sources:** [tf_encrypted/keras/testing_utils.py:38-49](), [tf_encrypted/keras/testing_utils.py:53-62]()

### Backward Pass Validation

Backward pass validation tests gradient computation when implemented:

1. **Gradient Setup**: Creates dummy gradient input `d_y` with ones
2. **tf-encrypted Gradients**: Calls layer's `backward()` method if implemented
3. **TensorFlow Gradients**: Uses `GradientTape` for automatic differentiation
4. **Comparison**: Validates that gradients match within tolerance

The system gracefully handles layers that don't implement backward passes by catching `NotImplementedError`.

**Sources:** [tf_encrypted/keras/testing_utils.py:44-47](), [tf_encrypted/keras/testing_utils.py:57-64]()

### Tolerance Configuration

Different layers require different tolerance levels due to the nature of secure computation:

- **Default**: `rtol=1e-1, atol=1e-8` for most operations
- **ReLU**: `rtol=0.1` due to secure comparison approximations
- **Flatten**: `atol=0.1` for reshape operations

**Sources:** [tf_encrypted/keras/layers/flatten_test.py:31](), [tf_encrypted/keras/layers/relu_test.py:20]()

## Test Execution Integration

### PyTest Integration

Tests use pytest markers for organization and selective execution:

- `@pytest.mark.layers` marks layer-specific tests
- Standard `unittest.TestCase` inheritance for compatibility
- `if __name__ == "__main__": unittest.main()` for direct execution

**Sources:** [tf_encrypted/keras/layers/flatten_test.py:13](), [tf_encrypted/keras/layers/relu_test.py:10]()

### Layer Implementation Requirements

For proper testing, tf-encrypted layers must implement:

1. **Forward Pass**: `call()` method that processes inputs
2. **Backward Pass**: `backward()` method for gradient computation (optional)
3. **Shape Inference**: `compute_output_shape()` for shape validation
4. **State Management**: Store intermediate results needed for backward pass

**Sources:** [tf_encrypted/keras/layers/relu.py:37-48](), [tf_encrypted/keras/layers/flatten.py:31-58]()

---

# Page: Cryptographic Primitives

# Cryptographic Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/inference/README.md](examples/benchmark/inference/README.md)
- [examples/benchmark/inference/convert.py](examples/benchmark/inference/convert.py)
- [examples/benchmark/training/README.md](examples/benchmark/training/README.md)
- [operations/secure_random/generators.h](operations/secure_random/generators.h)
- [operations/secure_random/secure_random.cc](operations/secure_random/secure_random.cc)
- [operations/secure_random/test_secure_random.py](operations/secure_random/test_secure_random.py)
- [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc](primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc)
- [primitives/tf_encrypted/primitives/sodium/cc/ops.cc](primitives/tf_encrypted/primitives/sodium/cc/ops.cc)
- [primitives/tf_encrypted/primitives/sodium/python/easy_box.py](primitives/tf_encrypted/primitives/sodium/python/easy_box.py)
- [primitives/tf_encrypted/primitives/sodium/python/easy_box_test.py](primitives/tf_encrypted/primitives/sodium/python/easy_box_test.py)
- [tf_encrypted/operations/__init__.py](tf_encrypted/operations/__init__.py)
- [tf_encrypted/operations/secure_random/__init__.py](tf_encrypted/operations/secure_random/__init__.py)
- [tf_encrypted/operations/secure_random/secure_random.py](tf_encrypted/operations/secure_random/secure_random.py)
- [tf_encrypted/protocol/aby3/aby3_tensors.py](tf_encrypted/protocol/aby3/aby3_tensors.py)

</details>



This document covers the low-level cryptographic operations that form the foundation of tf-encrypted's privacy-preserving computations. These primitives provide secure random number generation, authenticated encryption, and other cryptographic building blocks required by the multi-party computation protocols.

For information about how these primitives are used within MPC protocols, see [MPC Protocols](#3.1). For higher-level model operations, see [Keras Integration](#5).

## Overview

tf-encrypted implements several categories of cryptographic primitives:

- **Secure Random Number Generation**: Cryptographically secure random sampling using libsodium
- **Authenticated Encryption**: Public-key authenticated encryption via sodium's "easy box" interface
- **Custom TensorFlow Operations**: Native C++ implementations for performance-critical operations

These primitives are designed as custom TensorFlow operations that integrate seamlessly with the computation graph while providing cryptographic security guarantees.

```mermaid
graph TB
    subgraph "Cryptographic Primitives Layer"
        SecureRandom["secure_random<br/>Module"]
        SodiumBox["sodium.easy_box<br/>Module"]
        LibSodium["libsodium<br/>C Library"]
    end
    
    subgraph "TensorFlow Integration"
        CustomOps["Custom TF Ops<br/>.so libraries"]
        TFOps["TensorFlow Operations"]
    end
    
    subgraph "MPC Protocol Layer"
        Pond["Pond Protocol"]
        ABY3["ABY3 Protocol"]
        SecureNN["SecureNN Protocol"]
    end
    
    SecureRandom --> CustomOps
    SodiumBox --> CustomOps
    LibSodium --> SecureRandom
    LibSodium --> SodiumBox
    CustomOps --> TFOps
    
    TFOps --> Pond
    TFOps --> ABY3
    TFOps --> SecureNN
    
    SecureRandom --> Pond
    SodiumBox --> ABY3
```

Sources: [tf_encrypted/operations/secure_random/secure_random.py:1-173](), [primitives/tf_encrypted/primitives/sodium/python/easy_box.py:1-81](), [operations/secure_random/secure_random.cc:1-406]()

## Secure Random Number Generation

The secure random number generation system provides cryptographically strong random numbers through custom TensorFlow operations backed by libsodium. This is essential for generating shares, masks, and other random values in MPC protocols.

### Architecture

```mermaid
graph TD
    subgraph "Python API Layer"
        RandomAPI["secure_random.py<br/>random_uniform()"]
        SeededAPI["secure_random.py<br/>seeded_random_uniform()"]
        SeedAPI["secure_random.py<br/>secure_seed()"]
    end
    
    subgraph "TensorFlow Custom Ops"
        SecureRandomOp["SecureRandomUniform<br/>TF Operation"]
        SeededRandomOp["SecureSeededRandomUniform<br/>TF Operation"]
        SeedOp["SecureSeed<br/>TF Operation"]
        I128Ops["I128 Random Ops<br/>128-bit support"]
    end
    
    subgraph "C++ Implementation"
        Generator["Generator<T><br/>Base class"]
        SeededGenerator["SeededGenerator<T><br/>Deterministic"]
        ChaCha20["ChaCha20 Stream<br/>libsodium"]
    end
    
    RandomAPI --> SecureRandomOp
    SeededAPI --> SeededRandomOp
    SeedAPI --> SeedOp
    
    SecureRandomOp --> Generator
    SeededRandomOp --> SeededGenerator
    SeedOp --> ChaCha20
    I128Ops --> Generator
    
    Generator --> ChaCha20
    SeededGenerator --> ChaCha20
```

Sources: [tf_encrypted/operations/secure_random/secure_random.py:119-158](), [operations/secure_random/secure_random.cc:109-206](), [operations/secure_random/generators.h:34-144]()

### Key Components

**Module Loading and Fallback**
The system attempts to load platform-specific compiled modules and gracefully falls back to insecure randomness if unavailable:

[tf_encrypted/operations/secure_random/secure_random.py:17-62]()

**Random Generation Functions**
- `random_uniform()`: Generates cryptographically secure random integers within a specified range
- `seeded_random_uniform()`: Deterministic random generation from a seed
- `secure_seed()`: Generates cryptographically secure seeds

[tf_encrypted/operations/secure_random/secure_random.py:119-173]()

**C++ Implementation Details**
The C++ implementation uses libsodium's ChaCha20 stream cipher for random number generation with rejection sampling to ensure uniform distribution:

[operations/secure_random/generators.h:62-93]()

### Supported Data Types

| Type | Description | Op Registration |
|------|-------------|-----------------|
| `int8`, `int16`, `int32`, `int64` | Standard integer types | [operations/secure_random/secure_random.cc:350-369]() |
| `i128` | 128-bit integers | [operations/secure_random/secure_random.cc:371-400]() |
| Seeded variants | Deterministic generation | [operations/secure_random/secure_random.cc:354-374]() |

Sources: [operations/secure_random/secure_random.cc:60-107](), [tf_encrypted/operations/secure_random/secure_random.py:73-117]()

## Authenticated Encryption

The sodium easy box module provides public-key authenticated encryption through libsodium's `crypto_box` interface. This enables secure communication between parties in distributed MPC protocols.

### Easy Box API

```mermaid
graph LR
    subgraph "Key Management"
        GenKeypair["gen_keypair()<br/>→ (PublicKey, SecretKey)"]
        PublicKey["PublicKey<br/>32 bytes"]
        SecretKey["SecretKey<br/>32 bytes"]
    end
    
    subgraph "Encryption Process"
        Plaintext["tf.Tensor<br/>Any dtype"]
        GenNonce["gen_nonce()<br/>→ Nonce (24 bytes)"]
        SealDetached["seal_detached()<br/>→ (Ciphertext, Mac)"]
        Ciphertext["Ciphertext<br/>Encrypted data"]
        Mac["Mac<br/>16 bytes"]
    end
    
    subgraph "Decryption Process"
        OpenDetached["open_detached()<br/>→ tf.Tensor"]
        Plaintext2["tf.Tensor<br/>Recovered data"]
    end
    
    GenKeypair --> PublicKey
    GenKeypair --> SecretKey
    Plaintext --> SealDetached
    GenNonce --> SealDetached
    PublicKey --> SealDetached
    SecretKey --> SealDetached
    SealDetached --> Ciphertext
    SealDetached --> Mac
    
    Ciphertext --> OpenDetached
    Mac --> OpenDetached
    OpenDetached --> Plaintext2
```

Sources: [primitives/tf_encrypted/primitives/sodium/python/easy_box.py:27-81](), [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc:16-196]()

### Python Interface

The Python interface provides type-safe wrappers around the underlying TensorFlow operations:

**Key Types**
- `PublicKey`: Wrapper around 32-byte public key tensor
- `SecretKey`: Wrapper around 32-byte secret key tensor  
- `Nonce`: Wrapper around 24-byte nonce tensor
- `Ciphertext`: Wrapper around encrypted data tensor
- `Mac`: Wrapper around 16-byte authentication tag

[primitives/tf_encrypted/primitives/sodium/python/easy_box.py:17-50]()

**Core Operations**
- `gen_keypair()`: Generate a new key pair
- `gen_nonce()`: Generate a random nonce
- `seal_detached()`: Encrypt with detached MAC
- `open_detached()`: Decrypt and verify

[primitives/tf_encrypted/primitives/sodium/python/easy_box.py:27-81]()

### C++ Implementation

The C++ kernels implement the core cryptographic operations using libsodium:

**Operation Registration**
[primitives/tf_encrypted/primitives/sodium/cc/ops.cc:14-129]()

**Kernel Implementation**
- `SodiumEasyBoxGenKeypair`: Key pair generation
- `SodiumEasyBoxGenNonce`: Nonce generation  
- `SodiumEasyBoxSealDetached`: Authenticated encryption
- `SodiumEasyBoxOpenDetached`: Decryption and verification

[primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc:16-244]()

### Supported Data Types

The easy box implementation supports encryption of various TensorFlow data types:

| Category | Types | Size (bytes) |
|----------|-------|--------------|
| Integer | `int8`, `int16`, `int32`, `int64` | 1, 2, 4, 8 |
| Unsigned | `uint8`, `uint16`, `uint32`, `uint64` | 1, 2, 4, 8 |
| Float | `bfloat16`, `float32`, `float64` | 2, 4, 8 |

Sources: [primitives/tf_encrypted/primitives/sodium/cc/ops.cc:37-38](), [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc:201-244]()

## Integration with MPC Protocols

The cryptographic primitives integrate with tf-encrypted's MPC protocols through several mechanisms:

### Protocol Usage Patterns

```mermaid
graph TD
    subgraph "ABY3 Protocol Usage"
        ABY3Keys["Key Management<br/>Pairwise keys"]
        ABY3Comm["Secure Communication<br/>Between parties"]
        ABY3Random["Random Generation<br/>For shares"]
    end
    
    subgraph "Pond Protocol Usage"  
        PondTriples["Beaver Triple<br/>Generation"]
        PondMasks["Random Masking<br/>Values"]
        PondShares["Share Generation<br/>Random splits"]
    end
    
    subgraph "Primitive Layer"
        SecureRand["secure_random<br/>Operations"]
        EasyBox["easy_box<br/>Operations"]
    end
    
    ABY3Keys --> EasyBox
    ABY3Comm --> EasyBox
    ABY3Random --> SecureRand
    
    PondTriples --> SecureRand
    PondMasks --> SecureRand
    PondShares --> SecureRand
```

Sources: [tf_encrypted/protocol/aby3/aby3_tensors.py:1-646]()

### Security Properties

The cryptographic primitives provide the following security guarantees:

1. **Cryptographic Randomness**: Uses libsodium's ChaCha20-based CSPRNG
2. **Authenticated Encryption**: Provides both confidentiality and authenticity
3. **Forward Security**: Each operation uses fresh nonces
4. **Constant-Time Operations**: Resistant to timing attacks through libsodium

### Error Handling and Fallbacks

The system includes robust error handling for missing or incompatible cryptographic modules:

[tf_encrypted/operations/secure_random/secure_random.py:17-59]()

When secure operations are unavailable, the system logs warnings and falls back to TensorFlow's standard (non-cryptographic) random operations, allowing development and testing to continue while highlighting the security implications.

Sources: [tf_encrypted/operations/secure_random/secure_random.py:65-71](), [operations/secure_random/test_secure_random.py:17-24]()

---

# Page: Secure Random Number Generation

# Secure Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/inference/README.md](examples/benchmark/inference/README.md)
- [examples/benchmark/inference/convert.py](examples/benchmark/inference/convert.py)
- [examples/benchmark/training/README.md](examples/benchmark/training/README.md)
- [operations/secure_random/generators.h](operations/secure_random/generators.h)
- [operations/secure_random/secure_random.cc](operations/secure_random/secure_random.cc)
- [operations/secure_random/test_secure_random.py](operations/secure_random/test_secure_random.py)
- [tf_encrypted/operations/__init__.py](tf_encrypted/operations/__init__.py)
- [tf_encrypted/operations/secure_random/__init__.py](tf_encrypted/operations/secure_random/__init__.py)
- [tf_encrypted/operations/secure_random/secure_random.py](tf_encrypted/operations/secure_random/secure_random.py)
- [tf_encrypted/protocol/aby3/aby3_tensors.py](tf_encrypted/protocol/aby3/aby3_tensors.py)

</details>



This document covers tf-encrypted's cryptographically secure random number generation system, which provides high-quality randomness essential for secure multi-party computation protocols. The system uses libsodium's ChaCha20 stream cipher to generate random numbers with cryptographic security guarantees.

For information about other cryptographic primitives like authenticated encryption, see [Authenticated Encryption](#6.2). For details about homomorphic encryption, see [Homomorphic Encryption](#6.3).

## Purpose and Architecture

The secure random number generation system provides a foundation for generating cryptographically secure random numbers required by MPC protocols. It replaces TensorFlow's default pseudorandom number generators with implementations backed by libsodium, ensuring that secret shares, masks, and other sensitive values are generated with appropriate security properties.

### System Architecture

```mermaid
graph TB
    subgraph "Python API Layer"
        PyAPI["secure_random.py"]
        RandomUniform["random_uniform()"]
        SeededRandomUniform["seeded_random_uniform()"]
        SecureSeed["secure_seed()"]
        I128Functions["i128_random_uniform()"]
    end
    
    subgraph "TensorFlow Custom Operations"
        SecureRandomOp["SecureRandomUniform"]
        SeededRandomOp["SecureSeededRandomUniform"] 
        SeedOp["SecureSeed"]
        I128RandomOp["I128SecureRandomUniform"]
        I128SeededOp["I128SecureSeededRandomUniform"]
    end
    
    subgraph "C++ Generator Classes"
        BaseGenerator["Generator<T>"]
        SeededGenerator["SeededGenerator<T>"]
        UniformDist["Uniform Distribution"]
        RejectionSampling["Rejection Sampling"]
    end
    
    subgraph "Cryptographic Backend"
        LibSodium["libsodium"]
        ChaCha20["ChaCha20 Stream Cipher"]
        RandomBytes["randombytes_buf()"]
        DeterministicBytes["randombytes_buf_deterministic()"]
    end
    
    PyAPI --> RandomUniform
    PyAPI --> SeededRandomUniform  
    PyAPI --> SecureSeed
    PyAPI --> I128Functions
    
    RandomUniform --> SecureRandomOp
    SeededRandomUniform --> SeededRandomOp
    SecureSeed --> SeedOp
    I128Functions --> I128RandomOp
    I128Functions --> I128SeededOp
    
    SecureRandomOp --> BaseGenerator
    SeededRandomOp --> SeededGenerator
    SeedOp --> LibSodium
    I128RandomOp --> BaseGenerator
    I128SeededOp --> SeededGenerator
    
    BaseGenerator --> UniformDist
    SeededGenerator --> UniformDist
    UniformDist --> RejectionSampling
    
    BaseGenerator --> RandomBytes
    SeededGenerator --> DeterministicBytes
    RandomBytes --> LibSodium
    DeterministicBytes --> ChaCha20
    ChaCha20 --> LibSodium
```

Sources: [tf_encrypted/operations/secure_random/secure_random.py:1-173](), [operations/secure_random/secure_random.cc:1-406](), [operations/secure_random/generators.h:1-145]()

## Core Components

### Python API

The main Python interface provides functions for generating secure random numbers with different characteristics:

| Function | Purpose | Seeded |
|----------|---------|---------|
| `random_uniform()` | Generate random integers in range | No |
| `seeded_random_uniform()` | Generate deterministic random integers | Yes |
| `secure_seed()` | Generate cryptographic seed | N/A |
| `i128_random_uniform()` | Generate 128-bit random integers | No |
| `i128_seeded_random_uniform()` | Generate deterministic 128-bit integers | Yes |

The system includes fallback mechanisms when the custom operations are not available:

```mermaid
graph LR
    LoadAttempt["_try_load_secure_random_module()"]
    ModuleFound{"Module Found?"}
    SecureRandom["Secure Random Available"]
    Fallback["Insecure Fallback Warning"]
    
    LoadAttempt --> ModuleFound
    ModuleFound -->|Yes| SecureRandom
    ModuleFound -->|No| Fallback
```

Sources: [tf_encrypted/operations/secure_random/secure_random.py:17-62](), [tf_encrypted/operations/secure_random/secure_random.py:65-71]()

### C++ Generator Implementation

The core random generation is implemented through templated C++ classes that handle different integer types:

```mermaid
graph TB
    GeneratorBase["Generator&lt;T&gt;"]
    SeededGen["SeededGenerator&lt;T&gt;"]
    
    subgraph "Generator Methods"
        GenerateData["GenerateData(minval, maxval)"]
        Uniform["Uniform(low, high)"]
        GetNext["GetNextValidData()"]
    end
    
    subgraph "Seeded Generator Features"
        ChaChaBlocks["ChaCha20 Block Management"]
        BlockCounter["block_counter_"]
        ExtraBlocks["extra_block_[CHACHABLOCKSIZE]"]
    end
    
    subgraph "Uniform Distribution"
        RangeCalc["Range Calculation"]
        ZoneCalc["Rejection Zone"]
        RejectionLoop["Rejection Sampling Loop"]
    end
    
    GeneratorBase --> GenerateData
    GenerateData --> Uniform
    Uniform --> RangeCalc
    RangeCalc --> ZoneCalc
    ZoneCalc --> RejectionLoop
    RejectionLoop --> GetNext
    
    SeededGen --> GeneratorBase
    SeededGen --> ChaChaBlocks
    ChaChaBlocks --> BlockCounter
    ChaChaBlocks --> ExtraBlocks
```

Sources: [operations/secure_random/generators.h:34-101](), [operations/secure_random/generators.h:104-145]()

### TensorFlow Operation Registration

The system registers several custom TensorFlow operations with type constraints and shape functions:

| Operation | Input Types | Output | Purpose |
|-----------|-------------|--------|---------|
| `SecureRandomUniform` | `int8`-`int64` | Same type | Generate random tensor |
| `SecureSeededRandomUniform` | `int8`-`int64` + seed | Same type | Generate deterministic random tensor |
| `I128SecureRandomUniform` | `int64` inputs | `int64[2]` | Generate 128-bit random tensor |
| `SecureSeed` | None | `int32[8]` | Generate cryptographic seed |

Sources: [operations/secure_random/secure_random.cc:60-108]()

## Implementation Details

### ChaCha20 Stream Cipher Integration

The seeded random generation uses ChaCha20 for deterministic output:

```mermaid
graph LR
    Seed["32-byte Seed"]
    Nonce["Fixed Nonce"]
    Counter["Block Counter"]
    ChaCha20["crypto_stream_chacha20_ietf_xor_ic()"]
    RandomData["Random Data Stream"]
    
    Seed --> ChaCha20
    Nonce --> ChaCha20
    Counter --> ChaCha20
    ChaCha20 --> RandomData
```

The implementation uses a fixed nonce `"LibsodiumDRG"` and maintains block counters for efficient stream generation without excessive memory allocation.

Sources: [operations/secure_random/generators.h:15-28](), [operations/secure_random/generators.h:124-137]()

### Rejection Sampling for Uniform Distribution

To ensure uniform distribution, the system implements rejection sampling based on the Rust `rand` crate algorithm:

1. Calculate the range: `range = high - low + 1`
2. Determine rejection zone: `zone = max_value - (max_value - range + 1) % range`
3. Generate random value and reject if `value > zone`
4. Return `low + (value % range)`

This approach eliminates modulo bias that would occur with simple modular arithmetic.

Sources: [operations/secure_random/generators.h:58-92]()

### 128-bit Integer Support

The system provides specialized support for 128-bit integers by representing them as pairs of `int64` values:

- Input: Either scalar `int64` (sign-extended) or `int64[2]` array
- Output: Always `int64[2]` array representing one `__int128_t` value
- Processing: Direct manipulation of 128-bit values in C++

Sources: [operations/secure_random/secure_random.cc:208-332]()

## Integration with tf-encrypted

### Module Loading and Fallbacks

The secure random system integrates with tf-encrypted's build system and provides graceful degradation:

```mermaid
graph TB
    TFEInit["tf_encrypted.__init__"]
    ModuleLoad["secure_random_module loading"]
    BuildCheck{"Custom ops built?"}
    SecureMode["Cryptographically secure"]
    FallbackMode["Warning + TF default RNG"]
    
    TFEInit --> ModuleLoad
    ModuleLoad --> BuildCheck
    BuildCheck -->|Yes| SecureMode
    BuildCheck -->|No| FallbackMode
```

The module path follows the pattern: `secure_random_module_tf_{tensorflow_version}.so`

Sources: [tf_encrypted/operations/secure_random/secure_random.py:14-31]()

### Protocol Integration

MPC protocols use secure random generation for:
- Secret share generation
- Beaver triple generation  
- Mask generation for privacy
- Cryptographic seed distribution

The `supports_secure_randomness()` and `supports_seeded_randomness()` functions allow protocols to verify cryptographic capabilities before execution.

Sources: [tf_encrypted/operations/secure_random/secure_random.py:65-71](), [tf_encrypted/operations/secure_random/__init__.py:1-18]()

### Testing and Validation

The test suite validates:
- Deterministic output with fixed seeds
- Range constraints for generated values
- Support for negative ranges
- Large tensor generation
- Error handling for invalid parameters

Sources: [operations/secure_random/test_secure_random.py:26-133]()

---

# Page: Authenticated Encryption

# Authenticated Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc](primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc)
- [primitives/tf_encrypted/primitives/sodium/cc/ops.cc](primitives/tf_encrypted/primitives/sodium/cc/ops.cc)
- [primitives/tf_encrypted/primitives/sodium/python/easy_box.py](primitives/tf_encrypted/primitives/sodium/python/easy_box.py)
- [primitives/tf_encrypted/primitives/sodium/python/easy_box_test.py](primitives/tf_encrypted/primitives/sodium/python/easy_box_test.py)

</details>



This document covers tf-encrypted's authenticated encryption primitives, which provide secure communication capabilities using libsodium's crypto_box functionality. These primitives enable parties in multi-party computation protocols to securely exchange data with both confidentiality and authenticity guarantees.

For secure random number generation, see [Secure Random Number Generation](#6.1). For homomorphic encryption capabilities, see [Homomorphic Encryption](#6.3).

## Overview

The authenticated encryption system implements libsodium's "easy box" interface as TensorFlow custom operations. This provides public-key authenticated encryption where messages are encrypted using the receiver's public key and sender's secret key, ensuring both confidentiality and authentication.

The implementation follows a detached mode where the Message Authentication Code (MAC) is returned separately from the ciphertext, allowing for flexible handling of authentication data.

## Architecture

```mermaid
graph TB
    subgraph "Python Interface"
        EasyBoxPy["easy_box.py<br/>Python Wrapper"]
        PublicKey["PublicKey<br/>Class"]
        SecretKey["SecretKey<br/>Class"]
        Nonce["Nonce<br/>Class"]
        Ciphertext["Ciphertext<br/>Class"]
        Mac["Mac<br/>Class"]
    end
    
    subgraph "TensorFlow Operations"
        GenKeypairOp["SodiumEasyBoxGenKeypair<br/>TF Operation"]
        GenNonceOp["SodiumEasyBoxGenNonce<br/>TF Operation"]
        SealOp["SodiumEasyBoxSealDetached<br/>TF Operation"]
        OpenOp["SodiumEasyBoxOpenDetached<br/>TF Operation"]
    end
    
    subgraph "C++ Kernels"
        GenKeypairKernel["SodiumEasyBoxGenKeypair<br/>OpKernel"]
        GenNonceKernel["SodiumEasyBoxGenNonce<br/>OpKernel"]
        SealKernel["SodiumEasyBoxSealDetached<br/>OpKernel"]
        OpenKernel["SodiumEasyBoxOpenDetached<br/>OpKernel"]
    end
    
    subgraph "libsodium"
        CryptoBox["crypto_box_keypair<br/>crypto_box_detached<br/>crypto_box_open_detached"]
        RandomBytes["randombytes_buf"]
    end
    
    EasyBoxPy --> PublicKey
    EasyBoxPy --> SecretKey
    EasyBoxPy --> Nonce
    EasyBoxPy --> Ciphertext
    EasyBoxPy --> Mac
    
    EasyBoxPy --> GenKeypairOp
    EasyBoxPy --> GenNonceOp
    EasyBoxPy --> SealOp
    EasyBoxPy --> OpenOp
    
    GenKeypairOp --> GenKeypairKernel
    GenNonceOp --> GenNonceKernel
    SealOp --> SealKernel
    OpenOp --> OpenKernel
    
    GenKeypairKernel --> CryptoBox
    GenNonceKernel --> RandomBytes
    SealKernel --> CryptoBox
    OpenKernel --> CryptoBox
```

Sources: [primitives/tf_encrypted/primitives/sodium/python/easy_box.py:1-81](), [primitives/tf_encrypted/primitives/sodium/cc/ops.cc:1-130](), [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc:1-245]()

## Key Management

### Key Pair Generation

The system generates Curve25519 key pairs using libsodium's `crypto_box_keypair` function. Each key pair consists of a 32-byte public key and a 32-byte secret key.

```mermaid
graph LR
    GenKeypair["gen_keypair()"]
    SodiumOp["sodium_easy_box_gen_keypair"]
    Kernel["SodiumEasyBoxGenKeypair"]
    LibSodium["crypto_box_keypair"]
    
    GenKeypair --> SodiumOp
    SodiumOp --> Kernel
    Kernel --> LibSodium
    
    LibSodium --> PublicKey32["PublicKey<br/>32 bytes"]
    LibSodium --> SecretKey32["SecretKey<br/>32 bytes"]
```

| Component | Size | Type | Description |
|-----------|------|------|-------------|
| Public Key | 32 bytes | `tf.uint8` | Curve25519 public key |
| Secret Key | 32 bytes | `tf.uint8` | Curve25519 secret key |

Sources: [primitives/tf_encrypted/primitives/sodium/python/easy_box.py:27-29](), [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc:16-46]()

### Nonce Generation

Nonces are 24-byte random values generated using libsodium's cryptographically secure random number generator. Each encryption operation requires a unique nonce.

Sources: [primitives/tf_encrypted/primitives/sodium/python/easy_box.py:37-39](), [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc:48-71]()

## Encryption and Decryption

### Seal Operation

The `seal_detached` function encrypts plaintext using the receiver's public key and sender's secret key, producing separate ciphertext and MAC outputs.

```mermaid
graph TD
    Inputs["Inputs"]
    Plaintext["plaintext: tf.Tensor<br/>Any supported dtype"]
    Nonce24["nonce: Nonce<br/>24 bytes"]
    PkReceiver["pk_receiver: PublicKey<br/>32 bytes"]
    SkSender["sk_sender: SecretKey<br/>32 bytes"]
    
    SealOp["seal_detached()"]
    
    Outputs["Outputs"]
    CiphertextOut["ciphertext: Ciphertext<br/>plaintext.shape + (dtype_size,)"]
    MacOut["mac: Mac<br/>16 bytes"]
    
    Inputs --> Plaintext
    Inputs --> Nonce24
    Inputs --> PkReceiver
    Inputs --> SkSender
    
    Plaintext --> SealOp
    Nonce24 --> SealOp
    PkReceiver --> SealOp
    SkSender --> SealOp
    
    SealOp --> Outputs
    Outputs --> CiphertextOut
    Outputs --> MacOut
```

### Supported Data Types

The system supports encryption of multiple TensorFlow data types:

| Data Type | Size (bytes) | Signed | Floating Point |
|-----------|--------------|--------|----------------|
| `tf.uint8` | 1 | No | No |
| `tf.uint16` | 2 | No | No |
| `tf.uint32` | 4 | No | No |
| `tf.uint64` | 8 | No | No |
| `tf.int8` | 1 | Yes | No |
| `tf.int16` | 2 | Yes | No |
| `tf.int32` | 4 | Yes | No |
| `tf.int64` | 8 | Yes | No |
| `tf.bfloat16` | 2 | Yes | Yes |
| `tf.float32` | 4 | Yes | Yes |
| `tf.float64` | 8 | Yes | Yes |

Sources: [primitives/tf_encrypted/primitives/sodium/cc/ops.cc:38-39](), [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc:201-244]()

### Open Operation

The `open_detached` function decrypts ciphertext and verifies the MAC using the sender's public key and receiver's secret key.

```mermaid
graph TD
    OpenInputs["Inputs"]
    CiphertextIn["ciphertext: Ciphertext"]
    MacIn["mac: Mac<br/>16 bytes"]
    NonceIn["nonce: Nonce<br/>24 bytes"]
    PkSender["pk_sender: PublicKey<br/>32 bytes"]
    SkReceiver["sk_receiver: SecretKey<br/>32 bytes"]
    DtypeAttr["plaintext_dtype: tf.DType"]
    
    OpenOp["open_detached()"]
    
    OpenOutput["Output"]
    PlaintextOut["plaintext: tf.Tensor<br/>Original plaintext shape and dtype"]
    
    OpenInputs --> CiphertextIn
    OpenInputs --> MacIn
    OpenInputs --> NonceIn
    OpenInputs --> PkSender
    OpenInputs --> SkReceiver
    OpenInputs --> DtypeAttr
    
    CiphertextIn --> OpenOp
    MacIn --> OpenOp
    NonceIn --> OpenOp
    PkSender --> OpenOp
    SkReceiver --> OpenOp
    DtypeAttr --> OpenOp
    
    OpenOp --> OpenOutput
    OpenOutput --> PlaintextOut
```

Sources: [primitives/tf_encrypted/primitives/sodium/python/easy_box.py:64-80](), [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc:134-196]()

## Data Classes

### Core Data Types

The Python interface defines wrapper classes for the raw TensorFlow tensors:

| Class | Purpose | Tensor Shape | Tensor Type |
|-------|---------|--------------|-------------|
| `PublicKey` | Wraps public key tensor | `(32,)` | `tf.uint8` |
| `SecretKey` | Wraps secret key tensor | `(32,)` | `tf.uint8` |
| `Nonce` | Wraps nonce tensor | `(24,)` | `tf.uint8` |
| `Ciphertext` | Wraps encrypted data | `plaintext.shape + (dtype_size,)` | `tf.uint8` |
| `Mac` | Wraps authentication tag | `(16,)` | `tf.uint8` |

Sources: [primitives/tf_encrypted/primitives/sodium/python/easy_box.py:17-50]()

## Integration with TensorFlow

### Custom Operations

The system registers four custom TensorFlow operations:

```mermaid
graph LR
    subgraph "TensorFlow Operations"
        GenKeypairTF["SodiumEasyBoxGenKeypair<br/>Stateful Operation"]
        GenNonceTF["SodiumEasyBoxGenNonce<br/>Stateful Operation"]
        SealTF["SodiumEasyBoxSealDetached<br/>Templated Operation"]
        OpenTF["SodiumEasyBoxOpenDetached<br/>Templated Operation"]
    end
    
    subgraph "Shape Functions"
        GenKeypairShape["Fixed shapes:<br/>pk: (32,), sk: (32,)"]
        GenNonceShape["Fixed shape:<br/>nonce: (24,)"]
        SealShape["Dynamic shapes:<br/>ciphertext: plaintext + (dtype_size,)<br/>mac: (16,)"]
        OpenShape["Dynamic shape:<br/>plaintext: ciphertext[:-1]"]
    end
    
    GenKeypairTF --> GenKeypairShape
    GenNonceTF --> GenNonceShape
    SealTF --> SealShape
    OpenTF --> OpenShape
```

Sources: [primitives/tf_encrypted/primitives/sodium/cc/ops.cc:14-129]()

### Module Loading

The system dynamically loads the compiled sodium module as a TensorFlow operation library:

```python
SO_FILE = "{current_dir}/_sodium_module.so"
sodium_module = tf.load_op_library(SO_FILE)
```

Sources: [primitives/tf_encrypted/primitives/sodium/python/easy_box.py:6-14]()

## Error Handling

The C++ kernels implement comprehensive error checking:

- **Initialization**: Verifies libsodium initialization succeeds
- **Input Validation**: Ensures all input tensors have correct shapes
- **Operation Results**: Checks libsodium function return codes
- **Memory Management**: Proper tensor allocation and deallocation

Sources: [primitives/tf_encrypted/primitives/sodium/cc/easy_box_kernels.cc:21-194]()

## Testing

The test suite verifies functionality across different execution modes and data types:

| Test Category | Coverage |
|---------------|----------|
| Key Generation | Both eager and graph execution |
| Nonce Generation | Both eager and graph execution |
| Encryption/Decryption | All supported data types |
| Round-trip Verification | Data integrity validation |
| Shape Verification | Tensor shape correctness |

Sources: [primitives/tf_encrypted/primitives/sodium/python/easy_box_test.py:12-98]()

---

# Page: Homomorphic Encryption

# Homomorphic Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [primitives/setup.py](primitives/setup.py)
- [primitives/tf_encrypted/primitives/__init__.py](primitives/tf_encrypted/primitives/__init__.py)
- [primitives/tf_encrypted/primitives/paillier/BUILD](primitives/tf_encrypted/primitives/paillier/BUILD)
- [primitives/tf_encrypted/primitives/paillier/__init__.py](primitives/tf_encrypted/primitives/paillier/__init__.py)
- [primitives/tf_encrypted/primitives/paillier/primitives.py](primitives/tf_encrypted/primitives/paillier/primitives.py)
- [primitives/tf_encrypted/primitives/paillier/primitives_test.py](primitives/tf_encrypted/primitives/paillier/primitives_test.py)

</details>



This document covers tf-encrypted's Paillier homomorphic encryption implementation, which enables computation on encrypted data without requiring decryption. The Paillier cryptosystem supports additive homomorphic operations and scalar multiplication on encrypted values.

For secure random number generation used in cryptographic operations, see [Secure Random Number Generation](#6.1). For authenticated encryption primitives, see [Authenticated Encryption](#6.2).

## Overview

The Paillier homomorphic encryption implementation is located in the `primitives` package and provides a complete cryptosystem for performing computations on encrypted data. The implementation uses the tf-big library for arbitrary precision arithmetic required for cryptographic operations.

### Paillier Cryptosystem Architecture

```mermaid
graph TB
    subgraph "Key Management"
        gen_keypair["gen_keypair()"]
        EncryptionKey["EncryptionKey"]
        DecryptionKey["DecryptionKey"]
    end
    
    subgraph "Encryption Process"
        gen_randomness["gen_randomness()"]
        Randomness["Randomness"]
        encrypt["encrypt()"]
        Ciphertext["Ciphertext"]
    end
    
    subgraph "Homomorphic Operations"
        add_op["add()"]
        mul_op["mul()"]
        refresh_op["refresh()"]
    end
    
    subgraph "Decryption"
        decrypt_op["decrypt()"]
        plaintext["Plaintext Result"]
    end
    
    subgraph "Backend"
        tf_big["tf_big library"]
        tensorflow["TensorFlow"]
    end
    
    gen_keypair --> EncryptionKey
    gen_keypair --> DecryptionKey
    
    EncryptionKey --> gen_randomness
    gen_randomness --> Randomness
    
    EncryptionKey --> encrypt
    Randomness --> encrypt
    encrypt --> Ciphertext
    
    Ciphertext --> add_op
    Ciphertext --> mul_op
    add_op --> refresh_op
    mul_op --> refresh_op
    refresh_op --> Ciphertext
    
    DecryptionKey --> decrypt_op
    Ciphertext --> decrypt_op
    decrypt_op --> plaintext
    
    EncryptionKey --> tf_big
    DecryptionKey --> tf_big
    Randomness --> tf_big
    Ciphertext --> tf_big
    tf_big --> tensorflow
```

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:1-168](), [primitives/tf_encrypted/primitives/paillier/__init__.py:1-26]()

## Core Classes

### EncryptionKey

The `EncryptionKey` class represents a Paillier public key and stores the modulus `n` and its square `nn`. The generator `g` is fixed to `1 + n` for efficiency.

| Property | Type | Description |
|----------|------|-------------|
| `n` | `tf_big.Tensor` | RSA modulus (p × q) |
| `nn` | `tf_big.Tensor` | Modulus squared (n²) |

Key methods:
- `export(dtype)` - Export key to specified TensorFlow dtype

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:27-41]()

### DecryptionKey

The `DecryptionKey` class represents a Paillier private key, storing the prime factors and precomputed values for efficient decryption.

| Property | Type | Description |
|----------|------|-------------|
| `p`, `q` | `tf_big.Tensor` | Prime factors of n |
| `n`, `nn` | `tf_big.Tensor` | Modulus and its square |
| `d1`, `d2`, `e` | `tf_big.Tensor` | Precomputed decryption parameters |

Key methods:
- `export(dtype)` - Export prime factors to specified dtype

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:43-61]()

### Ciphertext

The `Ciphertext` class encapsulates encrypted data and provides operator overloading for homomorphic operations.

| Property | Type | Description |
|----------|------|-------------|
| `ek` | `EncryptionKey` | Associated encryption key |
| `raw` | `tf_big.Tensor` | Encrypted ciphertext values |

Supported operations:
- `__add__` - Homomorphic addition with another ciphertext
- `__mul__` - Scalar multiplication with plaintext

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:82-96]()

### Randomness

The `Randomness` class manages cryptographic randomness required for probabilistic encryption.

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:70-79]()

## Cryptographic Operations

### Key Generation and Data Flow

```mermaid
graph LR
    subgraph "Key Generation"
        rsa_gen["tf_big.random_rsa_modulus()"]
        primes["p, q, n"]
        keys["EncryptionKey, DecryptionKey"]
    end
    
    subgraph "Encryption Workflow"
        plaintext["Plaintext Tensor"]
        random_gen["gen_randomness()"]
        encrypt_func["encrypt()"]
        ciphertext_out["Ciphertext"]
    end
    
    subgraph "Homomorphic Operations"
        add_homo["Homomorphic Add"]
        mul_homo["Scalar Multiply"]
        refresh_func["refresh()"]
    end
    
    subgraph "Decryption Workflow"
        decrypt_func["decrypt()"]
        result["Decrypted Result"]
    end
    
    rsa_gen --> primes
    primes --> keys
    
    plaintext --> encrypt_func
    keys --> random_gen
    random_gen --> encrypt_func
    encrypt_func --> ciphertext_out
    
    ciphertext_out --> add_homo
    ciphertext_out --> mul_homo
    add_homo --> refresh_func
    mul_homo --> refresh_func
    refresh_func --> ciphertext_out
    
    ciphertext_out --> decrypt_func
    keys --> decrypt_func
    decrypt_func --> result
```

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:63-67](), [primitives/tf_encrypted/primitives/paillier/primitives.py:98-112](), [primitives/tf_encrypted/primitives/paillier/primitives.py:115-127]()

### Encryption Process

The `encrypt` function implements probabilistic Paillier encryption:

1. Import plaintext using `tf_big.import_tensor`
2. Generate or use provided randomness
3. Compute `gx = 1 + (n × x) mod n²`
4. Compute `rn = r^n mod n²`
5. Final ciphertext: `c = gx × rn mod n²`

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:98-112]()

### Decryption Process

The `decrypt` function reverses the encryption:

1. Compute `gxd = c^d1 mod n²`
2. Extract `xd = (gxd - 1) / n`
3. Recover plaintext: `x = (xd × d2) mod n`

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:115-127]()

## Homomorphic Operations

### Addition

Homomorphic addition is implemented as ciphertext multiplication modulo n²:
- `Enc(x) + Enc(y) = Enc(x) × Enc(y) mod n²`

The `add` function includes optional refreshing to maintain security by re-randomizing the result.

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:138-151]()

### Scalar Multiplication

Scalar multiplication is implemented as ciphertext exponentiation:
- `k × Enc(x) = Enc(x)^k mod n²`

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:154-167]()

### Ciphertext Refreshing

The `refresh` function re-randomizes ciphertexts to maintain semantic security by multiplying with a fresh encryption of zero.

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:130-135]()

## Integration with tf-big

The implementation relies heavily on the tf-big library for arbitrary precision arithmetic:

| Function | Purpose |
|----------|---------|
| `tf_big.random_rsa_modulus()` | Generate RSA primes |
| `tf_big.random_uniform()` | Generate random values |
| `tf_big.pow()` | Modular exponentiation |
| `tf_big.inv()` | Modular inverse |
| `tf_big.import_tensor()` | Convert TensorFlow tensors |
| `tf_big.export_tensor()` | Export to TensorFlow dtypes |

The system automatically handles conversion between TensorFlow tensors and tf-big tensors through helper functions `_import_maybe_limbs` and `_export_maybe_limbs`.

Sources: [primitives/tf_encrypted/primitives/paillier/primitives.py:10-24]()

## Usage Patterns

### Basic Encryption/Decryption

```python
# Generate keypair
ek, dk = paillier.gen_keypair(bitlength=2048)

# Encrypt data
plaintext = tf.constant([[123, 456]])
ciphertext = paillier.encrypt(ek, plaintext)

# Decrypt result
result = paillier.decrypt(dk, ciphertext, dtype=tf.int32)
```

### Homomorphic Computation

```python
# Encrypt two values
c1 = paillier.encrypt(ek, x1)
c2 = paillier.encrypt(ek, x2)

# Homomorphic addition
c_sum = paillier.add(ek, c1, c2)

# Scalar multiplication
c_scaled = paillier.mul(ek, c1, scalar_value)
```

Sources: [primitives/tf_encrypted/primitives/paillier/primitives_test.py:103-114](), [primitives/tf_encrypted/primitives/paillier/primitives_test.py:123-142]()

## Package Structure

The Paillier implementation is organized as a subpackage within the primitives module:

```mermaid
graph TD
    primitives["tf_encrypted.primitives"]
    paillier_pkg["tf_encrypted.primitives.paillier"]
    primitives_py["primitives.py"]
    init_py["__init__.py"]
    test_py["primitives_test.py"]
    
    primitives --> paillier_pkg
    paillier_pkg --> primitives_py
    paillier_pkg --> init_py
    paillier_pkg --> test_py
    
    primitives_py --> EncryptionKey
    primitives_py --> DecryptionKey
    primitives_py --> Ciphertext
    primitives_py --> Randomness
```

The package exports all core functionality through its `__init__.py` file, making classes and functions available at the package level.

Sources: [primitives/tf_encrypted/primitives/paillier/__init__.py:1-26](), [primitives/tf_encrypted/primitives/__init__.py:1-7]()

---

# Page: Deployment and Serving

# Deployment and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/run](bin/run)
- [bin/serve](bin/serve)
- [bin/serve_local_cluster](bin/serve_local_cluster)
- [docker-compose.yml](docker-compose.yml)
- [tools/gcp/README.md](tools/gcp/README.md)

</details>



This document covers the deployment and serving infrastructure for tf-encrypted models in production environments. It details the distributed architecture, node configuration, and deployment strategies for running secure multi-party computation protocols across multiple servers.

For information about model conversion before deployment, see [Model Conversion](#4). For details about the underlying MPC protocols, see [MPC Protocols](#3.1).

## Architecture Overview

The tf-encrypted serving architecture uses a distributed multi-node system where different nodes have specialized roles in the secure computation protocol. The system supports both local simulation and remote distributed deployment across multiple machines or cloud instances.

### Node Architecture

```mermaid
graph TB
    subgraph "TFE Serving Cluster"
        Master[Master<br/>"master"<br/>Orchestrates computation]
        Server0[Server0<br/>"server0"<br/>MPC participant]
        Server1[Server1<br/>"server1"<br/>MPC participant]
        Producer[CryptoProducer<br/>"crypto-producer"<br/>Generates random values]
        Provider[WeightsProvider<br/>"weights-provider"<br/>Provides model weights]
    end
    
    subgraph "External Components"
        Client[Client<br/>Sends prediction requests]
        ModelFile["model.pb"<br/>TensorFlow GraphDef]
    end
    
    Client --> Master
    ModelFile --> Master
    Master --> Server0
    Master --> Server1
    Master --> Producer
    Master --> Provider
    
    Server0 <--> Server1
    Producer --> Server0
    Producer --> Server1
    Provider --> Master
```

Sources: [bin/serve:17-27](), [docker-compose.yml:4-80]()

### Serving Workflow

```mermaid
sequenceDiagram
    participant Client
    participant Master
    participant Server0
    participant Server1
    participant Producer
    participant Provider
    
    Note over Master,Provider: Cluster Initialization
    Master->>Provider: Request model weights
    Master->>Producer: Initialize crypto primitives
    Master->>Server0: Setup MPC protocol
    Master->>Server1: Setup MPC protocol
    
    Note over Master,Provider: Model Loading
    Master->>Master: Load GraphDef from model.pb
    Master->>Master: Convert to secure computation
    Master->>Master: Initialize variables
    
    Note over Client,Provider: Prediction Request
    Client->>Master: Send input data
    Master->>Server0: Distribute secret shares
    Master->>Server1: Distribute secret shares
    Server0->>Server1: Execute MPC operations
    Server1->>Server0: Exchange intermediate results
    Server0->>Master: Return result shares
    Server1->>Master: Return result shares
    Master->>Master: Reveal final result
    Master->>Client: Return prediction
```

Sources: [bin/serve:157-198](), [bin/run:170-206]()

## Node Types and Roles

### Master Node
The master node (`TFE_NODE_NAME=master`) orchestrates the entire serving process. It loads the model, coordinates the secure computation, and handles client requests.

**Key responsibilities:**
- Load TensorFlow GraphDef from `model.pb` file
- Convert model to secure computation using `tfe.convert.convert.Converter`
- Initialize variables and warm up the graph
- Handle prediction requests and return results

**Configuration:**
```bash
TFE_NODE_NAME=master
TFE_MASTER_ADDRESS=0.0.0.0:4440
TFE_API_PORT=8080
```

Sources: [bin/serve:51-86](), [bin/serve:110-198]()

### MPC Server Nodes
The `server0` and `server1` nodes participate in the multi-party computation protocol. They execute secret-shared operations without seeing the plaintext data.

**Key responsibilities:**
- Participate in secret sharing protocols (Pond, SecureNN, ABY3)
- Execute secure arithmetic and comparison operations
- Exchange intermediate computation results

**Configuration:**
```bash
# Server 0
TFE_NODE_NAME=server0
TFE_SERVER0_ADDRESS=0.0.0.0:4441

# Server 1  
TFE_NODE_NAME=server1
TFE_SERVER1_ADDRESS=0.0.0.0:4442
```

Sources: [bin/serve:111-112](), [docker-compose.yml:4-26]()

### Crypto Producer
The crypto producer (`crypto-producer`) generates cryptographic randomness and preprocessing material like Beaver triples for multiplication protocols.

**Configuration:**
```bash
TFE_NODE_NAME=crypto-producer
TFE_CRYPTO_PRODUCER_ADDRESS=0.0.0.0:4443
```

Sources: [bin/serve:20](), [docker-compose.yml:28-38]()

### Weights Provider
The weights provider (`weights-provider`) supplies the trained model parameters to the serving cluster.

**Configuration:**
```bash
TFE_NODE_NAME=weights-provider
TFE_WEIGHTS_PROVIDER_ADDRESS=0.0.0.0:4444
```

Sources: [bin/serve:21](), [docker-compose.yml:40-51]()

## Configuration Management

### Environment Variables
The serving system uses environment variables for node configuration:

| Variable | Purpose | Required |
|----------|---------|-----------|
| `TFE_NODE_NAME` | Identifies the role of this node | Yes |
| `TFE_SERVER0_ADDRESS` | Address of server0 | Yes |
| `TFE_SERVER1_ADDRESS` | Address of server1 | Yes |
| `TFE_CRYPTO_PRODUCER_ADDRESS` | Address of crypto producer | Yes |
| `TFE_WEIGHTS_PROVIDER_ADDRESS` | Address of weights provider | Yes |
| `TFE_MASTER_ADDRESS` | Address of master node | Yes |
| `TFE_PROTOCOL_NAME` | Protocol to use (`securenn`, `pond`) | No (default: `securenn`) |
| `TFE_BATCH_SIZE` | Batch size for predictions | No (default: 1) |
| `TFE_API_PORT` | Port for client API | No (default: 8080) |

Sources: [bin/serve:17-34]()

### Remote Configuration
For distributed deployment, tf-encrypted uses `RemoteConfig` to manage cluster topology:

```python
remote_config = tfe.RemoteConfig(
    OrderedDict([
        ('master', master_address),
        ('server0', server0_address), 
        ('server1', server1_address),
        ('crypto-producer', producer_address),
        ('weights-provider', provider_address)
    ])
)
```

Sources: [bin/serve:90-98]()

## Local Deployment

### Local Cluster Script
The `bin/serve_local_cluster` script sets up a complete local cluster for testing:

```bash
#!/bin/bash
# Start all nodes locally with different ports
TFE_NODE_NAME=server0 TFE_SERVER0_ADDRESS=0.0.0.0:4441 ... ./serve &
TFE_NODE_NAME=server1 TFE_SERVER1_ADDRESS=0.0.0.0:4442 ... ./serve &
TFE_NODE_NAME=crypto-producer TFE_CRYPTO_PRODUCER_ADDRESS=0.0.0.0:4443 ... ./serve &
TFE_NODE_NAME=weights-provider TFE_WEIGHTS_PROVIDER_ADDRESS=0.0.0.0:4444 ... ./serve &
TFE_NODE_NAME=master TFE_MASTER_ADDRESS=0.0.0.0:4000 ... ./serve
```

Sources: [bin/serve_local_cluster:4-18]()

### Docker Compose Deployment
The `docker-compose.yml` provides containerized local deployment:

```yaml
services:
  server0:
    image: tfencrypted/tf-encrypted:latest
    environment:
      TFE_NODE_NAME: server0
      TFE_SERVER0_ADDRESS: 0.0.0.0:4440
  # ... other services
```

**Starting the cluster:**
```bash
docker-compose up
```

Sources: [docker-compose.yml:1-80]()

## Distributed Deployment

### Manual Distributed Setup
For production distributed deployment, each node runs on a separate machine:

1. **Configure network addresses:** Set environment variables pointing to actual IP addresses/hostnames
2. **Start nodes in order:** Launch supporting nodes (servers, producer, provider) before master
3. **Verify connectivity:** Ensure all nodes can communicate on configured ports

### Model Serving Process
The master node follows this initialization sequence:

```python
# 1. Load model from GraphDef
with gfile.GFile(model_file, 'rb') as f:
    graph_def = tf.GraphDef()
    graph_def.ParseFromString(f.read())

# 2. Convert to secure computation  
c = tfe.convert.convert.Converter(
    tfe.convert.registry(),
    config=remote_config,
    protocol=prot,
    model_provider=remote_config.get_player('weights-provider'),
)
y = c.convert(graph_def, remote_config.get_player('master'), inputs)

# 3. Initialize and warm up
sess.run(tfe.global_variables_initializer(), tag='init')
predict(warmup_data)  # Warm up the graph
```

Sources: [bin/serve:121-188]()

## Cloud Deployment

### Google Cloud Platform
The `tools/gcp/` directory provides scripts for GCP deployment:

**Base image creation:**
```bash
gcloud compute instances create tfe-template \
    --machine-type=n1-standard-4 \
    --image=ubuntu-minimal-1804-bionic-v20180814 \
    --boot-disk-size=20GB

gcloud compute images create tfe-image --source-disk tfe-template
```

**Instance management:**
```bash
export INSTANCE_NAMES="master server0 server1 server2 model-owner prediction-client"

# Create instances
./tools/gcp/create $INSTANCE_NAMES

# Link and configure
./tools/gcp/link $INSTANCE_NAMES

# Start serving
./tools/gcp/serve $INSTANCE_NAMES
```

Sources: [tools/gcp/README.md:15-84]()

### Cloud Configuration
For cloud deployment, the system automatically discovers instance IP addresses and generates appropriate configuration files distributed to each node.

**Instance roles:**
- `master`: Orchestration and client API
- `server0`, `server1`: MPC computation nodes  
- `model-owner`: Provides trained model weights
- `prediction-client`: Sends prediction requests

Sources: [tools/gcp/README.md:40-84]()

## CLI Tools

### bin/run
The `bin/run` script provides a command-line interface for running predictions:

**Basic usage:**
```bash
python bin/run \
    --protocol_name securenn \
    --model_name model.pb \
    --batch_size 1 \
    --iterations 10
```

**Remote model loading:**
```bash
python bin/run \
    --model_url https://example.com/model.pb \
    --input_file input_data.npy
```

**Plaintext mode for testing:**
```bash
python bin/run --plaintext --iterations 100
```

Sources: [bin/run:28-53](), [bin/run:150-206]()

### Data Preprocessing
The CLI supports data preprocessing pipelines using saved TensorFlow models:

```bash
python bin/run \
    --data_prep_path /path/to/preprocessing_model \
    --data_dir /path/to/tfrecords \
    --data_prep_start_node "serialized_example:0" \
    --data_prep_end_node "DatasetToSingleElement:0"
```

Sources: [bin/run:43-52](), [bin/run:101-120]()

---

# Page: Local and Remote Serving

# Local and Remote Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/run](bin/run)
- [bin/serve](bin/serve)
- [bin/serve_local_cluster](bin/serve_local_cluster)
- [docker-compose.yml](docker-compose.yml)

</details>



This document covers tf-encrypted's serving infrastructure for deploying secure multi-party computation models in both local development and distributed production environments. It focuses on the `bin/serve` and `bin/run` scripts, configuration management, and cluster orchestration for model inference.

For information about cloud deployment on specific platforms, see [Cloud Deployment](#7.2). For general deployment concepts and Docker configuration, see [Deployment and Serving](#7).

## Overview

tf-encrypted provides two primary serving modes:

- **Local Serving**: Single-machine simulation using `LocalConfig` for development and testing
- **Remote Serving**: Distributed cluster execution using `RemoteConfig` for production workloads

The serving infrastructure consists of specialized player roles that collaborate to perform secure inference without revealing private inputs or model weights.

## Serving Architecture

```mermaid
flowchart TD
    subgraph "Client Layer"
        Client["Client Application"]
        API["REST/gRPC API"]
    end
    
    subgraph "Master Node"
        Master["master"]
        ModelLoader["Model Loader"]
        Coordinator["Inference Coordinator"]
    end
    
    subgraph "Computation Nodes"
        Server0["server0<br/>(MPC Party 0)"]
        Server1["server1<br/>(MPC Party 1)"]
    end
    
    subgraph "Support Nodes"
        CryptoProducer["crypto-producer<br/>(Triple Generation)"]
        WeightsProvider["weights-provider<br/>(Model Storage)"]
    end
    
    Client --> API
    API --> Master
    Master --> ModelLoader
    Master --> Coordinator
    
    Coordinator --> Server0
    Coordinator --> Server1
    
    Server0 <--> CryptoProducer
    Server1 <--> CryptoProducer
    
    WeightsProvider --> Server0
    WeightsProvider --> Server1
    
    ModelLoader --> WeightsProvider
```

Sources: [bin/serve:90-98](), [docker-compose.yml:3-80]()

## Player Roles and Configuration

tf-encrypted clusters consist of five distinct player types, each with specific responsibilities:

| Player Role | Purpose | Network Communication |
|-------------|---------|----------------------|
| `master` | Orchestrates inference, handles client requests | Communicates with all players |
| `server0` | MPC computation party 0 | Secure communication with server1 |
| `server1` | MPC computation party 1 | Secure communication with server0 |
| `crypto-producer` | Generates cryptographic primitives (Beaver triples) | Provides randomness to servers |
| `weights-provider` | Stores and distributes model weights | Serves model parameters |

### Remote Configuration Setup

The `RemoteConfig` class manages distributed cluster configuration through environment variables:

```mermaid
flowchart LR
    subgraph "Environment Variables"
        NodeName["TFE_NODE_NAME"]
        MasterAddr["TFE_MASTER_ADDRESS"]
        Server0Addr["TFE_SERVER0_ADDRESS"]
        Server1Addr["TFE_SERVER1_ADDRESS"]
        ProducerAddr["TFE_CRYPTO_PRODUCER_ADDRESS"]
        ProviderAddr["TFE_WEIGHTS_PROVIDER_ADDRESS"]
    end
    
    subgraph "RemoteConfig Construction"
        RemoteConfig["tfe.RemoteConfig()"]
        OrderedDict["OrderedDict with player addresses"]
    end
    
    NodeName --> RemoteConfig
    MasterAddr --> OrderedDict
    Server0Addr --> OrderedDict
    Server1Addr --> OrderedDict
    ProducerAddr --> OrderedDict
    ProviderAddr --> OrderedDict
    
    OrderedDict --> RemoteConfig
```

Sources: [bin/serve:17-26](), [bin/serve:90-98]()

## bin/serve Script

The `bin/serve` script is the primary serving entry point that establishes a distributed tf-encrypted cluster for model inference.

### Environment Configuration

The script requires six environment variables to define the cluster topology:

- `TFE_NODE_NAME`: Identifies the current node's role
- `TFE_MASTER_ADDRESS`: Master node network address
- `TFE_SERVER0_ADDRESS`: Server 0 network address  
- `TFE_SERVER1_ADDRESS`: Server 1 network address
- `TFE_CRYPTO_PRODUCER_ADDRESS`: Crypto producer network address
- `TFE_WEIGHTS_PROVIDER_ADDRESS`: Weights provider network address

Additional configuration options include:
- `TFE_PROTOCOL_NAME`: MPC protocol selection (`securenn` or `pond`)
- `TFE_BATCH_SIZE`: Inference batch size
- `TFE_TRUNCATION_TYPE`: Fixed-point truncation mode

Sources: [bin/serve:17-33](), [bin/serve:51-85]()

### Model Loading and Conversion

The master node loads and converts TensorFlow GraphDef models for secure execution:

```mermaid
sequenceDiagram
    participant Master
    participant ModelFile as "model.pb"
    participant Converter as "tfe.convert.Converter"
    participant WeightsProvider as "weights-provider"
    
    Master->>ModelFile: Load GraphDef
    Master->>ModelFile: Parse input specifications
    Master->>Converter: Initialize with RemoteConfig
    Master->>Converter: Convert GraphDef to secure computation
    Converter->>WeightsProvider: Request model weights
    WeightsProvider-->>Converter: Provide encrypted weights
    Converter-->>Master: Return secure computation graph
```

The conversion process extracts placeholder specifications and transforms the computation graph for secure multi-party execution.

Sources: [bin/serve:120-138](), [bin/serve:162-174]()

### Inference Serving Loop

After initialization, the master node serves predictions through a request-response cycle:

1. **Graph Securing**: Convert TensorFlow model to secure computation ([bin/serve:162-174]())
2. **Variable Initialization**: Initialize all protocol variables ([bin/serve:176-180]())
3. **Warmup**: Execute initial prediction to optimize graph ([bin/serve:182-188]())
4. **Serving**: Handle inference requests ([bin/serve:191-198]())

Sources: [bin/serve:157-198]()

## bin/run Script

The `bin/run` script provides a command-line interface for executing tf-encrypted models with flexible configuration options.

### Command Line Arguments

| Argument | Default | Purpose |
|----------|---------|---------|
| `--protocol_name` | `securenn` | MPC protocol selection |
| `--model_name` | `''` | Path to model file |
| `--batch_size` | `1` | Inference batch size |
| `--model_url` | `''` | Remote model download URL |
| `--input_file` | `''` | NumPy input data file |
| `--plaintext` | `False` | Execute in plaintext mode |
| `--iterations` | `10` | Number of prediction iterations |

### Execution Modes

The script supports two execution modes:

#### Plaintext Mode
Executes the model using standard TensorFlow without MPC protection:

```mermaid
flowchart TD
    Model["Load GraphDef"] --> Session["tf.Session()"]
    Session --> Import["tf.import_graph_def()"]
    Import --> Init["Initialize variables"]
    Init --> Execute["Execute predictions"]
```

#### Secure Mode  
Converts the model for secure multi-party execution:

```mermaid
flowchart TD
    Model["Load GraphDef"] --> Converter["tfe.convert.Converter"]
    Converter --> SecureGraph["Convert to secure computation"]
    SecureGraph --> TFESession["tfe.Session()"]
    TFESession --> SecureInit["Initialize secure variables"]
    SecureInit --> SecureExecute["Execute secure predictions"]
    SecureExecute --> Reveal["Reveal output"]
```

Sources: [bin/run:151-168](), [bin/run:170-206]()

## Local Cluster Development

### bin/serve_local_cluster Script

For development and testing, the `bin/serve_local_cluster` script launches all cluster nodes on localhost with different ports:

```mermaid
flowchart TD
    Script["bin/serve_local_cluster"] --> Server0["server0:4441"]
    Script --> Server1["server1:4442"]  
    Script --> Producer["crypto-producer:4443"]
    Script --> Provider["weights-provider:4444"]
    Script --> Master["master:4000"]
    
    Server0 --> Background["Background Process PID1"]
    Server1 --> Background2["Background Process PID2"] 
    Producer --> Background3["Background Process PID3"]
    Provider --> Background4["Background Process PID4"]
    Master --> Foreground["Foreground API Process"]
```

The script starts four background processes for the supporting nodes, then launches the master node in the foreground to handle API requests.

Sources: [bin/serve_local_cluster:4-18]()

### Docker Compose Configuration

The `docker-compose.yml` file defines a complete distributed cluster using Docker containers:

- **Port Mapping**: Each service exposes port 4440 internally, mapped to unique external ports
- **Environment Configuration**: Each container receives appropriate `TFE_*` environment variables
- **Service Dependencies**: Master node depends on all other services being available
- **Volume Mounting**: Optional TensorBoard volume mounting for monitoring

The master service uses the `bin/serve` script as its entry point with a default model configuration.

Sources: [docker-compose.yml:1-80]()

## Protocol Integration

Both serving scripts integrate with tf-encrypted's MPC protocols through the protocol selection mechanism:

```mermaid
flowchart LR
    ProtocolName["TFE_PROTOCOL_NAME / --protocol_name"]
    
    subgraph "Protocol Selection"
        SecureNN["tfe.protocol.SecureNN()"]
        Pond["tfe.protocol.Pond()"]
    end
    
    subgraph "Global Configuration"
        SetProtocol["tfe.set_protocol()"]
        SetConfig["tfe.set_config()"]
    end
    
    ProtocolName --> SecureNN
    ProtocolName --> Pond
    SecureNN --> SetProtocol
    Pond --> SetProtocol
    SetProtocol --> SetConfig
```

The protocol configuration affects how tensors are shared, computations are performed, and cryptographic primitives are generated during inference.

Sources: [bin/serve:102-107](), [bin/run:55-58]()

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/gcp/README.md](tools/gcp/README.md)

</details>



This document covers deploying tf-encrypted applications on cloud platforms, specifically Google Cloud Platform (GCP). It focuses on multi-instance deployments for secure multi-party computation scenarios where different parties run on separate cloud instances.

For information about local development and single-machine serving, see [Local and Remote Serving](#7.1). For general deployment concepts and the `bin/serve` infrastructure, see [Deployment and Serving](#7).

## Deployment Architecture

tf-encrypted cloud deployments typically involve multiple compute instances representing different parties in the secure computation protocol. The framework supports distributed deployments where each MPC party runs on a separate cloud instance.

### GCP Instance Roles

```mermaid
graph TB
    subgraph "GCP Project"
        subgraph "Control Plane"
            Master["master<br/>(Orchestration)"]
        end
        
        subgraph "MPC Computation Nodes"
            Server0["server0<br/>(MPC Party 0)"]
            Server1["server1<br/>(MPC Party 1)"] 
            Server2["server2<br/>(MPC Party 2)"]
        end
        
        subgraph "Client Nodes"
            ModelOwner["model-owner<br/>(Model Provider)"]
            PredictionClient["prediction-client<br/>(Query Client)"]
        end
        
        subgraph "Infrastructure"
            BaseImage["tfe-image<br/>(Base VM Image)"]
            ConfigJson["config.json<br/>(Network Configuration)"]
        end
    end
    
    Master --> Server0
    Master --> Server1  
    Master --> Server2
    Master --> ModelOwner
    Master --> PredictionClient
    
    BaseImage --> Server0
    BaseImage --> Server1
    BaseImage --> Server2
    BaseImage --> Master
    BaseImage --> ModelOwner
    BaseImage --> PredictionClient
    
    ConfigJson --> Server0
    ConfigJson --> Server1
    ConfigJson --> Server2
```

Sources: [tools/gcp/README.md:40-44]()

## Base Image Creation

The deployment process begins with creating a standardized base image containing all necessary tf-encrypted dependencies. This image serves as the foundation for all compute instances in the deployment.

### Image Build Process

```mermaid
graph LR
    subgraph "Image Creation Pipeline"
        Template["tfe-template<br/>(Template Instance)"]
        InstallScript["debian-install.sh<br/>(Dependency Installation)"]
        BaseImage["tfe-image<br/>(Final Base Image)"]
    end
    
    subgraph "GCP Resources"
        UbuntuImage["ubuntu-minimal-1804-bionic-v20180814<br/>(Base OS)"]
        Disk["20GB Boot Disk"]
    end
    
    UbuntuImage --> Template
    Disk --> Template
    Template --> InstallScript
    InstallScript --> BaseImage
```

The base image creation involves these steps:

| Step | Command | Purpose |
|------|---------|---------|
| 1. Create template | `gcloud compute instances create tfe-template` | Provision template instance |
| 2. Install software | `gcloud compute ssh tfe-template < debian-install.sh` | Install tf-encrypted dependencies |
| 3. Stop instance | `gcloud compute instances stop tfe-template` | Prepare for image creation |
| 4. Create image | `gcloud compute images create tfe-image --source-disk tfe-template` | Generate reusable base image |

Sources: [tools/gcp/README.md:10-36]()

## Instance Management

The cloud deployment uses a set of management scripts to handle the lifecycle of compute instances. These scripts operate on instance groups defined by the `INSTANCE_NAMES` environment variable.

### Instance Lifecycle Workflow

```mermaid
graph TD
    subgraph "Instance Management Scripts"
        Create["./tools/gcp/create<br/>(Instance Creation)"]
        Start["./tools/gcp/start<br/>(Instance Startup)"]
        Link["./tools/gcp/link<br/>(Configuration Distribution)"]
        Serve["./tools/gcp/serve<br/>(TensorFlow Server Launch)"]
        Stop["./tools/gcp/stop<br/>(Instance Shutdown)"]
        Delete["./tools/gcp/delete<br/>(Instance Termination)"]
    end
    
    subgraph "Instance States"
        NotExists["Not Created"]
        Stopped["Stopped"]
        Running["Running"]
        Configured["Configured"]
        Serving["Serving"]
        Terminated["Terminated"]
    end
    
    NotExists --> Create
    Create --> Stopped
    Stopped --> Start
    Start --> Running
    Running --> Link
    Link --> Configured
    Configured --> Serve
    Serve --> Serving
    Serving --> Stop
    Stop --> Stopped
    Stopped --> Delete
    Delete --> Terminated
```

### Environment Configuration

Instance management requires setting the `INSTANCE_NAMES` environment variable to specify which instances to manage:

```bash
export INSTANCE_NAMES="master server0 server1 server2 model-owner prediction-client"
```

Sources: [tools/gcp/README.md:40-67](), [tools/gcp/README.md:70-84]()

## Configuration and Linking

The `link` script creates and distributes network configuration files that enable instances to communicate with each other. This step is critical for establishing the secure multi-party computation network topology.

### Configuration Distribution Process

```mermaid
graph TB
    subgraph "Link Script Process"
        LinkScript["./tools/gcp/link"]
        ConfigGen["Configuration Generation"]
        ConfigDist["Configuration Distribution"]
    end
    
    subgraph "Instance Network Topology"
        ConfigJson["config.json<br/>(Network Configuration)"]
        
        Master2["master<br/>~/config.json"]
        Server0_2["server0<br/>~/config.json"]
        Server1_2["server1<br/>~/config.json"]
        Server2_2["server2<br/>~/config.json"]
        ModelOwner2["model-owner<br/>~/config.json"]
        PredictionClient2["prediction-client<br/>~/config.json"]
    end
    
    LinkScript --> ConfigGen
    ConfigGen --> ConfigDist
    ConfigDist --> ConfigJson
    
    ConfigJson --> Master2
    ConfigJson --> Server0_2
    ConfigJson --> Server1_2
    ConfigJson --> Server2_2
    ConfigJson --> ModelOwner2
    ConfigJson --> PredictionClient2
```

The configuration file enables:
- Network discovery between MPC parties
- TensorFlow server cluster coordination  
- Secure communication channel establishment
- Role-based access control

Sources: [tools/gcp/README.md:72-78]()

## Server Lifecycle Management

After configuration distribution, the `serve` script launches TensorFlow servers on all instances, enabling them to participate in secure multi-party computation.

### Operations Overview

| Operation | Script | Function |
|-----------|--------|----------|
| Launch servers | `./tools/gcp/serve $INSTANCE_NAMES` | Start TensorFlow servers on all instances |
| Stop instances | `./tools/gcp/stop $INSTANCE_NAMES` | Gracefully shutdown instances (preserves data) |
| Delete instances | `./tools/gcp/delete $INSTANCE_NAMES` | Permanently destroy instances and data |

### Server Architecture

```mermaid
graph TB
    subgraph "Serve Script Execution"
        ServeScript["./tools/gcp/serve"]
        TFServers["TensorFlow Server Launch"]
    end
    
    subgraph "Running Instances"
        MasterTF["master<br/>TensorFlow Server"]
        Server0TF["server0<br/>TensorFlow Server"] 
        Server1TF["server1<br/>TensorFlow Server"]
        Server2TF["server2<br/>TensorFlow Server"]
        ModelOwnerTF["model-owner<br/>TensorFlow Server"]
        PredictionClientTF["prediction-client<br/>TensorFlow Server"]
    end
    
    ServeScript --> TFServers
    TFServers --> MasterTF
    TFServers --> Server0TF
    TFServers --> Server1TF  
    TFServers --> Server2TF
    TFServers --> MasterTF
    TFServers --> ModelOwnerTF
    TFServers --> PredictionClientTF
```

Sources: [tools/gcp/README.md:80-84](), [tools/gcp/README.md:87-98]()

## Cleanup and Cost Management

Proper resource cleanup is essential for managing cloud costs. The deployment provides multiple cleanup strategies depending on whether resources need to be temporarily stopped or permanently removed.

### Cleanup Hierarchy

```mermaid
graph TD
    subgraph "Cleanup Operations"
        StopInstances["Stop Instances<br/>./tools/gcp/stop"]
        DeleteInstances["Delete Instances<br/>./tools/gcp/delete"] 
        DeleteTemplate["Delete Template<br/>gcloud compute instances delete tfe-template"]
        DeleteDisk["Delete Template Disk<br/>gcloud compute disks delete tfe-template"]
        DeleteImage["Delete Base Image<br/>gcloud compute images delete tfe-image"]
    end
    
    subgraph "Cost Impact"
        LowCost["Low Cost<br/>(Storage only)"]
        NoCost["No Cost<br/>(Resources freed)"]
        FullCleanup["Complete Cleanup<br/>(All resources removed)"]
    end
    
    StopInstances --> LowCost
    DeleteInstances --> NoCost
    DeleteTemplate --> NoCost
    DeleteDisk --> NoCost  
    DeleteImage --> FullCleanup
```

### Cleanup Commands

| Resource | Command | When to Use |
|----------|---------|-------------|
| Running instances | `./tools/gcp/stop $INSTANCE_NAMES` | Temporary pause, preserve instance configuration |
| Stopped instances | `./tools/gcp/delete $INSTANCE_NAMES` | Permanent removal, free all compute costs |
| Template instance | `gcloud compute instances delete tfe-template --quiet` | After base image creation |
| Template disk | `gcloud compute disks delete tfe-template --quiet` | After base image creation |
| Base image | `gcloud compute images delete tfe-image --quiet` | Complete project cleanup |

Sources: [tools/gcp/README.md:100-115]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [requirements.txt](requirements.txt)
- [tf_encrypted/operations/secure_random/secure_random_test.py](tf_encrypted/operations/secure_random/secure_random_test.py)

</details>



This document covers the development workflow, build system, testing framework, and contribution guidelines for tf-encrypted. It provides technical details on how to set up a development environment, compile custom operations, run tests, and contribute code to the project.

For information about installation and basic setup, see [Getting Started](#2). For details about deployment and serving infrastructure, see [Deployment and Serving](#7).

## Build System Architecture

The tf-encrypted build system is centered around a comprehensive Makefile that handles compilation of custom TensorFlow operations, dependency management, and platform-specific builds. The system supports multiple TensorFlow versions and handles platform differences between Linux and macOS.

### Build System Overview

```mermaid
graph TD
    subgraph "Build System Components"
        Makefile["Makefile<br/>Central build orchestration"]
        Requirements["requirements.txt<br/>Python dependencies"]
        Setup["setup.py<br/>Package configuration"]
    end
    
    subgraph "Custom Operations Build"
        LibSodium["libsodium<br/>Cryptographic library"]
        SecureRandom["secure_random<br/>Secure RNG ops"]
        Int128["int128<br/>High-precision ops"]
        Aux["aux<br/>Auxiliary ops"]
        Dataset["dataset<br/>Dataset ops"]
    end
    
    subgraph "TensorFlow Integration"
        TFFlags["TF_CFLAGS/TF_LFLAGS<br/>Compiler flags"]
        TFVersion["CURRENT_TF_VERSION<br/>Version detection"]
        CPPVersion["CPP_VERSION<br/>C++ standard selection"]
    end
    
    subgraph "Build Targets"
        Bootstrap["bootstrap<br/>Initial setup"]
        Build["build<br/>Compile all ops"]
        BuildAll["build-all<br/>Multi-version build"]
        Clean["clean<br/>Cleanup artifacts"]
    end
    
    Makefile --> Requirements
    Makefile --> Setup
    Makefile --> LibSodium
    Makefile --> TFFlags
    Makefile --> TFVersion
    
    LibSodium --> SecureRandom
    TFFlags --> SecureRandom
    TFFlags --> Int128
    TFFlags --> Aux
    TFFlags --> Dataset
    
    Bootstrap --> Build
    Build --> SecureRandom
    Build --> Int128
    Build --> Aux
    Build --> Dataset
    
    BuildAll --> Build
    Clean --> LibSodium
```

Sources: [Makefile:1-406](), [requirements.txt:1-17](), [setup.py]()

### Custom TensorFlow Operations Compilation

The build system compiles several custom TensorFlow operations written in C++. These operations provide cryptographic primitives and high-precision arithmetic not available in standard TensorFlow.

#### Operation Compilation Flow

```mermaid
graph LR
    subgraph "Source Files"
        SecureRandomCC["operations/secure_random/secure_random.cc"]
        SecureRandomH["operations/secure_random/generators.h"]
        Int128CC["operations/tf_i128/*.cc"]
        Int128H["operations/tf_i128/*.h"]
        AuxCC["operations/aux/*.cc"]
        DatasetCC["operations/dataset/*.cc"]
    end
    
    subgraph "Dependencies"
        LibSodiumLib["build/lib/libsodium.a"]
        TensorFlowFlags["TF_CFLAGS/TF_LFLAGS"]
        CompilerFlags["C++ standard flags"]
    end
    
    subgraph "Build Process"
        GCC["g++ compiler"]
        LinkerFlags["-fPIC -shared -O2"]
        VersionSuffix["_tf_$(CURRENT_TF_VERSION).so"]
    end
    
    subgraph "Output Libraries"
        SecureRandomSO["tf_encrypted/operations/secure_random/secure_random_module_tf_*.so"]
        Int128SO["tf_encrypted/operations/tf_i128/tf_i128_module_tf_*.so"]
        AuxSO["tf_encrypted/operations/aux/aux_module_tf_*.so"]
        DatasetSO["tf_encrypted/operations/dataset/tf_dataset_module_tf_*.so"]
    end
    
    SecureRandomCC --> GCC
    SecureRandomH --> GCC
    LibSodiumLib --> GCC
    TensorFlowFlags --> GCC
    CompilerFlags --> GCC
    LinkerFlags --> GCC
    
    GCC --> SecureRandomSO
    
    Int128CC --> GCC
    Int128H --> GCC
    GCC --> Int128SO
    
    AuxCC --> GCC
    GCC --> AuxSO
    
    DatasetCC --> GCC
    GCC --> DatasetSO
    
    VersionSuffix --> SecureRandomSO
    VersionSuffix --> Int128SO
    VersionSuffix --> AuxSO
    VersionSuffix --> DatasetSO
```

Sources: [Makefile:316-381](), [operations/secure_random/secure_random.cc](), [operations/tf_i128/](), [operations/aux/](), [operations/dataset/]()

### Build Targets and Dependencies

The Makefile provides several key targets for different aspects of the build process:

| Target | Purpose | Dependencies |
|--------|---------|--------------|
| `bootstrap` | Initial environment setup | `pythoncheck`, `pipcheck` |
| `build` | Compile all custom operations | `secure_random`, `aux`, `int128`, `dataset` |
| `build-all` | Multi-version TensorFlow build | TensorFlow 2.9.1 installation |
| `libsodium` | Compile libsodium dependency | `$(LIBSODIUM_OUT)` |
| `secure_random` | Compile secure random operations | `$(LIBSODIUM_OUT)`, source files |
| `int128` | Compile 128-bit integer operations | TensorFlow flags, OpenMP |
| `aux` | Compile auxiliary operations | TensorFlow flags |
| `dataset` | Compile dataset operations | TensorFlow flags |
| `clean` | Remove build artifacts | None |

Sources: [Makefile:56-61](), [Makefile:387-394](), [Makefile:326-340](), [Makefile:362-378]()

## Testing Framework

The testing framework uses pytest with parallel execution and marker-based test categorization. Tests are organized by protocol type and functionality, enabling selective test execution during development and CI.

### Test Organization and Execution

```mermaid
graph TD
    subgraph "Test Framework Structure"
        Pytest["pytest<br/>Test runner"]
        XDist["pytest-xdist<br/>Parallel execution"]
        Markers["Test markers<br/>Protocol categorization"]
    end
    
    subgraph "Test Categories"
        ABY3Tests["aby3 tests<br/>ABY3 protocol"]
        PondTests["pond tests<br/>Pond protocol"] 
        SecureNNTests["securenn tests<br/>SecureNN protocol"]
        LayersTests["layers tests<br/>Keras layers"]
        OtherTests["other tests<br/>Remaining functionality"]
    end
    
    subgraph "Test Execution Flow"
        MakeTest["make test"]
        ParallelRuns["Parallel test runs<br/>-n 8 -x"]
        TestResults["Test results<br/>Exit on first failure"]
    end
    
    subgraph "Quality Checks"
        Lint["make lint<br/>flake8 linting"]
        Fmt["make fmt<br/>isort + black formatting"]
        TypeCheck["make typecheck<br/>mypy type checking"]
    end
    
    Pytest --> XDist
    Pytest --> Markers
    
    Markers --> ABY3Tests
    Markers --> PondTests
    Markers --> SecureNNTests
    Markers --> LayersTests
    Markers --> OtherTests
    
    MakeTest --> ParallelRuns
    ParallelRuns --> ABY3Tests
    ParallelRuns --> PondTests
    ParallelRuns --> SecureNNTests
    ParallelRuns --> LayersTests
    ParallelRuns --> OtherTests
    
    ParallelRuns --> TestResults
    
    Lint --> TestResults
    Fmt --> TestResults
    TypeCheck --> TestResults
```

Sources: [Makefile:67-73](), [Makefile:74-83](), [requirements.txt:9-10]()

### Test Execution Strategy

The test suite is divided into five sequential runs to isolate protocol-specific tests and prevent interference:

```bash
pytest -n 8 -x -m "aby3" tf_encrypted
pytest -n 8 -x -m "pond" tf_encrypted  
pytest -n 8 -x -m "securenn" tf_encrypted
pytest -n 8 -x -m "layers" tf_encrypted
pytest -n 8 -x -m "not aby3 and not pond and not securenn and not layers" tf_encrypted
```

Each run uses 8 parallel workers (`-n 8`) and stops on first failure (`-x`) for faster feedback during development.

Sources: [Makefile:68-72]()

## Continuous Integration Pipeline

The CI/CD pipeline uses CircleCI with separate jobs for Linux and macOS builds, supporting both development and release workflows.

### CI/CD Architecture

```mermaid
graph TD
    subgraph "CircleCI Workflow"
        BuildLinux["build<br/>Linux Python 3.8"]
        BuildMacOS["build-macos<br/>macOS Xcode 13.0.0"]
        DeployLinux["deploy<br/>Linux artifacts"]
        DeployMacOS["deploy-macos<br/>macOS artifacts"]
    end
    
    subgraph "Build Steps"
        Bootstrap["Bootstrap environment<br/>venv + make bootstrap"]
        Lint["Linting<br/>make lint"]
        Test["Testing<br/>make test"]
        Docs["Documentation<br/>make docs"]
    end
    
    subgraph "Deploy Steps"
        DockerBuild["Docker build<br/>make docker"]
        PyPIBuild["PyPI build<br/>make pypi-push"]
        ReleaseCheck["Release validation<br/>RELEASE_CONFIRM=yes"]
    end
    
    subgraph "Triggers"
        MasterBranch["master branch"]
        TaggedRelease["Tagged release<br/>semver pattern"]
        PullRequest["Pull requests"]
    end
    
    BuildLinux --> Bootstrap
    BuildLinux --> Lint
    BuildLinux --> Test
    BuildLinux --> Docs
    
    BuildMacOS --> Bootstrap
    BuildMacOS --> Lint
    BuildMacOS --> Test
    BuildMacOS --> Docs
    
    DeployLinux --> DockerBuild
    DeployLinux --> PyPIBuild
    DeployLinux --> ReleaseCheck
    
    DeployMacOS --> PyPIBuild
    DeployMacOS --> ReleaseCheck
    
    MasterBranch --> BuildLinux
    MasterBranch --> BuildMacOS
    MasterBranch --> DeployLinux
    MasterBranch --> DeployMacOS
    
    TaggedRelease --> BuildLinux
    TaggedRelease --> BuildMacOS
    TaggedRelease --> DeployLinux
    TaggedRelease --> DeployMacOS
    
    PullRequest --> BuildLinux
    PullRequest --> BuildMacOS
```

Sources: [.circleci/config.yml:1-181](), [.circleci/config.yml:59-115](), [.circleci/config.yml:144-181]()

### Environment Setup and Caching

The CI system uses different bootstrap strategies for Linux and macOS:

**Linux Environment:**
- Uses `circleci/python:3.8` Docker image
- Python virtual environment creation
- Dependency caching based on `requirements.txt` checksum
- Resource class: `large` for sufficient memory

**macOS Environment:**
- Uses Xcode 13.0.0 environment
- Miniconda installation and conda environment setup
- Homebrew package installation (`libtool`, `automake`, `libomp`)
- Extended caching including Miniconda installation

Sources: [.circleci/config.yml:4-26](), [.circleci/config.yml:61-115](), [.circleci/config.yml:128-142]()

## Development Workflow

### Setting Up Development Environment

1. **Initial Setup:**
   ```bash
   git clone https://github.com/tf-encrypted/tf-encrypted.git
   cd tf-encrypted
   pip install -e .
   make bootstrap
   ```

2. **Build Custom Operations:**
   ```bash
   make build
   ```

3. **Run Tests:**
   ```bash
   make test
   ```

4. **Code Quality Checks:**
   ```bash
   make lint
   make fmt
   make typecheck
   ```

Sources: [docs/INSTALL.md:15-47](), [Makefile:56-61](), [Makefile:67-84]()

### Code Standards and Quality

The project enforces code quality through multiple tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | Line length, style consistency |
| `isort` | Import sorting | Atomic, recursive processing |
| `flake8` | Linting | Multiple plugins for style, docs, imports |
| `mypy` | Type checking | Static type analysis |

The formatting and linting tools are configured to work together and are enforced in CI.

Sources: [requirements.txt:1-7](), [Makefile:74-83](), [docs/CONTRIBUTING.md:50-53]()

### Pull Request Process

1. **Pre-submission Checklist:**
   - Run `make test` and `make lint` locally
   - Add unit tests for new functionality
   - Update documentation and docstrings
   - Add entry to CHANGELOG.md for major changes

2. **Commit Standards:**
   - Maintain logical, intelligible commit history
   - Separate semantic changes from code movement
   - Squash progression commits without logical justification
   - Use descriptive commit messages

3. **Review Process:**
   - Provide context and overview in PR description
   - Use GitHub keywords to link related issues
   - Allow maintainer push access for collaborative fixes
   - Address reviewer feedback promptly

Sources: [docs/CONTRIBUTING.md:20-54](), [docs/CONTRIBUTING.md:26-40](), [docs/CONTRIBUTING.md:42-54]()

### Release Process

The project uses semantic versioning with automated release workflows:

| Release Type | Trigger | Actions |
|--------------|---------|---------|
| `master` | Push to master branch | Build artifacts only |
| `release-candidate` | Tag with `-rc` suffix | Build + push to PyPI test |
| `release` | Version tag without `-rc` | Full release to PyPI and Docker Hub |

Release validation requires `RELEASE_CONFIRM=yes` environment variable to prevent accidental releases.

Sources: [Makefile:112-133](), [Makefile:269-275](), [.circleci/config.yml:163-180]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Makefile](Makefile)
- [requirements.txt](requirements.txt)
- [tf_encrypted/operations/secure_random/secure_random_test.py](tf_encrypted/operations/secure_random/secure_random_test.py)

</details>



## Purpose and Scope

The tf-encrypted build system orchestrates compilation of custom TensorFlow operations, dependency management, testing, and package distribution. This document covers the Makefile-based build infrastructure, custom C++ operation compilation, and CI/CD pipeline integration.

For information about deployment and serving infrastructure, see [Deployment and Serving](#7). For testing framework details beyond build integration, see [Testing Framework](#8.2).

## Build System Architecture

The build system centers around a comprehensive Makefile that manages multiple compilation targets, dependency resolution, and release automation.

```mermaid
graph TD
    subgraph "Build System Core"
        Makefile["Makefile<br/>Primary build orchestrator"]
        RequirementsTxt["requirements.txt<br/>Python dependencies"]
        SetupPy["setup.py<br/>Package configuration"]
    end
    
    subgraph "Custom Operations"
        SecureRandomOp["secure_random<br/>libsodium-based crypto"]
        AuxOp["aux<br/>Auxiliary operations"]
        Int128Op["int128<br/>High-precision arithmetic"]
        DatasetOp["dataset<br/>Data pipeline operations"]
    end
    
    subgraph "Dependencies"
        LibSodium["libsodium-1.0.17<br/>Crypto library"]
        TensorFlow["TensorFlow 2.x<br/>ML framework"]
        CompilerFlags["TF_CFLAGS/TF_LFLAGS<br/>Compilation flags"]
    end
    
    subgraph "Build Artifacts"
        SharedObjects[".so files<br/>Compiled operations"]
        WheelPackages["wheel packages<br/>Distribution artifacts"]
        DockerImages["Docker images<br/>Container artifacts"]
    end
    
    Makefile --> SecureRandomOp
    Makefile --> AuxOp
    Makefile --> Int128Op
    Makefile --> DatasetOp
    
    LibSodium --> SecureRandomOp
    TensorFlow --> CompilerFlags
    CompilerFlags --> SecureRandomOp
    CompilerFlags --> AuxOp
    CompilerFlags --> Int128Op
    CompilerFlags --> DatasetOp
    
    SecureRandomOp --> SharedObjects
    AuxOp --> SharedObjects
    Int128Op --> SharedObjects
    DatasetOp --> SharedObjects
    
    Makefile --> WheelPackages
    Makefile --> DockerImages
    RequirementsTxt --> Makefile
    SetupPy --> WheelPackages
```

*Sources: [Makefile:1-406](), [requirements.txt:1-17](), [.circleci/config.yml:1-181]()*

## Core Build Targets

The Makefile defines several primary build targets that coordinate different aspects of the build process:

| Target | Purpose | Dependencies |
|--------|---------|-------------|
| `all` | Default target, runs tests | `test` |
| `bootstrap` | Initial setup and dependency installation | `pythoncheck`, `pipcheck` |
| `build` | Compile all custom operations | `secure_random`, `aux`, `int128`, `dataset` |
| `test` | Execute test suite with parallel execution | Custom operations |
| `clean` | Remove build artifacts and dependencies | N/A |

```mermaid
graph LR
    subgraph "Primary Targets"
        All["all"]
        Bootstrap["bootstrap"]
        Build["build"]
        Test["test"]
        Clean["clean"]
    end
    
    subgraph "Operation Targets"
        SecureRandom["secure_random"]
        Aux["aux"]
        Int128["int128"]
        Dataset["dataset"]
    end
    
    subgraph "Quality Targets"
        Lint["lint"]
        Fmt["fmt"]
        Typecheck["typecheck"]
        Docs["docs"]
    end
    
    All --> Test
    Bootstrap --> Build
    Build --> SecureRandom
    Build --> Aux
    Build --> Int128
    Build --> Dataset
    
    Test --> Lint
    Test --> Fmt
    Test --> Typecheck
    
    Bootstrap --> Docs
```

*Sources: [Makefile:4-5](), [Makefile:56-61](), [Makefile:387-394]()*

## Custom TensorFlow Operations Compilation

The build system compiles four main categories of custom TensorFlow operations, each with specific compilation requirements and dependencies.

### Secure Random Operations

The secure random module provides cryptographically secure random number generation using libsodium:

```mermaid
graph TD
    subgraph "Secure Random Build"
        LibSodiumSource["libsodium-1.0.17.tar.gz<br/>Downloaded source"]
        LibSodiumBuild["build/libsodium-1.0.17<br/>Compiled library"]
        SecureRandomSource["operations/secure_random/secure_random.cc<br/>C++ implementation"]
        GeneratorsHeader["operations/secure_random/generators.h<br/>Header file"]
        SecureRandomSo["tf_encrypted/operations/secure_random/<br/>secure_random_module_tf_*.so"]
    end
    
    LibSodiumSource --> LibSodiumBuild
    LibSodiumBuild --> SecureRandomSo
    SecureRandomSource --> SecureRandomSo
    GeneratorsHeader --> SecureRandomSo
```

The compilation process involves:
- Downloading and building libsodium from source at version 1.0.17
- Compiling with TensorFlow C++ flags and libsodium linking
- Version-specific shared object naming based on TensorFlow version

*Sources: [Makefile:281-326](), [tf_encrypted/operations/secure_random/secure_random_test.py:1-156]()*

### High-Precision Integer Operations

The int128 module provides 128-bit integer arithmetic with OpenMP parallelization:

```mermaid
graph TD
    subgraph "Int128 Build Process"
        Int128Sources["operations/tf_i128/*.cc<br/>Source files"]
        Int128Headers["operations/tf_i128/*.h<br/>Header files"]
        OpenMPFlags["OPENMP_FLAGS<br/>Platform-specific"]
        Int128So["tf_encrypted/operations/tf_i128/<br/>tf_i128_module_tf_*.so"]
    end
    
    subgraph "Platform Detection"
        LinuxFlags["-fopenmp<br/>Linux OpenMP"]
        DarwinFlags["-Xclang -fopenmp -lomp<br/>macOS OpenMP"]
    end
    
    Int128Sources --> Int128So
    Int128Headers --> Int128So
    OpenMPFlags --> Int128So
    LinuxFlags --> OpenMPFlags
    DarwinFlags --> OpenMPFlags
```

*Sources: [Makefile:343-364]()*

### Auxiliary and Dataset Operations

Additional operation modules provide specialized functionality:

- **Aux Operations**: General-purpose auxiliary operations compiled from `operations/aux/*.cc`
- **Dataset Operations**: Data pipeline operations compiled from `operations/dataset/*.cc`

Both use standard TensorFlow compilation flags without additional dependencies.

*Sources: [Makefile:329-342](), [Makefile:366-381]()*

## Dependency Management and Version Detection

The build system automatically detects TensorFlow versions and adjusts compilation parameters accordingly:

```mermaid
graph LR
    subgraph "Version Detection"
        TfVersion["CURRENT_TF_VERSION<br/>Python tf.__version__"]
        TfMinor["TF_VER_MINOR<br/>Extract minor version"]
        CppVersion["CPP_VERSION<br/>14 or 17"]
    end
    
    subgraph "Compilation Flags"
        TfCFlags["TF_CFLAGS<br/>tf.sysconfig.get_compile_flags()"]
        TfLFlags["TF_LFLAGS<br/>tf.sysconfig.get_link_flags()"]
        FinalFlags["FINAL_TF_LFLAGS<br/>Platform-adjusted"]
    end
    
    subgraph "Platform Handling"
        LinuxLFlags["Linux: Use TF_LFLAGS directly"]
        DarwinLFlags["macOS: Add -ltensorflow_framework"]
    end
    
    TfVersion --> TfMinor
    TfMinor --> CppVersion
    TfCFlags --> FinalFlags
    TfLFlags --> LinuxLFlags
    TfLFlags --> DarwinLFlags
    LinuxLFlags --> FinalFlags
    DarwinLFlags --> FinalFlags
```

*Sources: [Makefile:19-26](), [Makefile:299-308]()*

## Testing and Quality Assurance Integration

The build system integrates multiple quality assurance tools with parallel test execution:

### Test Execution Strategy

Tests are organized by protocol and run in parallel using pytest-xdist:

```mermaid
graph TD
    subgraph "Test Categories"
        ABY3Tests["pytest -n 8 -m 'aby3'<br/>ABY3 protocol tests"]
        PondTests["pytest -n 8 -m 'pond'<br/>Pond protocol tests"]
        SecureNNTests["pytest -n 8 -m 'securenn'<br/>SecureNN protocol tests"]
        LayerTests["pytest -n 8 -m 'layers'<br/>Keras layer tests"]
        OtherTests["pytest -n 8 -m 'not aby3 and...'<br/>Remaining tests"]
    end
    
    subgraph "Quality Tools"
        Flake8["flake8<br/>Code linting"]
        Black["black<br/>Code formatting"]
        Isort["isort<br/>Import sorting"]
        MyPy["mypy<br/>Type checking"]
    end
    
    ABY3Tests --> Flake8
    PondTests --> Black
    SecureNNTests --> Isort
    LayerTests --> MyPy
    OtherTests --> MyPy
```

*Sources: [Makefile:67-84]()*

## Package Distribution and Release Management

The build system supports multi-platform package distribution with automated version management:

### Release Workflow

```mermaid
graph TD
    subgraph "Version Detection"
        GitTag["git describe --tags<br/>Version from Git"]
        ExactTag["git describe --exact-match<br/>Release detection"]
        PushType["PUSHTYPE<br/>master/release-candidate/release"]
    end
    
    subgraph "Build Artifacts"
        PyPiBuild["pypi-build<br/>Source and wheel packages"]
        DockerBuild["docker-build<br/>Container images"]
        Documentation["docs<br/>Sphinx documentation"]
    end
    
    subgraph "Distribution Targets"
        PyPiPush["pypi-push-*<br/>Package upload"]
        DockerPush["docker-push-*<br/>Image registry"]
    end
    
    GitTag --> PushType
    ExactTag --> PushType
    PushType --> PyPiBuild
    PushType --> DockerBuild
    PyPiBuild --> PyPiPush
    DockerBuild --> DockerPush
```

*Sources: [Makefile:112-133](), [Makefile:207-275]()*

### Platform-Specific Packaging

The system supports multiple platform targets with different wheel configurations:

| Platform | Build Configuration | Usage |
|----------|-------------------|--------|
| `manylinux1_x86_64` | Source + binary wheel | Default PyPI distribution |
| `macosx_10_11_x86_64` | Binary wheel only | macOS-specific builds |
| Custom platforms | Binary wheel only | Platform-specific distributions |

*Sources: [Makefile:27-32](), [Makefile:219-233]()*

## CI/CD Pipeline Integration

The CircleCI configuration coordinates with the Makefile to provide comprehensive continuous integration:

```mermaid
graph LR
    subgraph "CI Jobs"
        BuildLinux["build<br/>Linux Python 3.8"]
        BuildMacOS["build-macos<br/>macOS Xcode 13"]
        DeployLinux["deploy<br/>Linux release"]
        DeployMacOS["deploy-macos<br/>macOS release"]
    end
    
    subgraph "Build Steps"
        Bootstrap["make bootstrap<br/>Environment setup"]
        Lint["make lint<br/>Code quality"]
        Test["make test<br/>Test execution"]
        Docs["make docs<br/>Documentation"]
    end
    
    subgraph "Deploy Steps"
        Push["make push<br/>Artifact publication"]
        PyPiPush["make pypi-push<br/>Package upload"]
    end
    
    BuildLinux --> Bootstrap
    BuildMacOS --> Bootstrap
    Bootstrap --> Lint
    Lint --> Test
    Test --> Docs
    
    DeployLinux --> Push
    DeployMacOS --> PyPiPush
```

*Sources: [.circleci/config.yml:59-181]()*

The CI system uses caching strategies for both Python dependencies and platform-specific tools like Miniconda on macOS, optimizing build times across the development workflow.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Makefile](Makefile)
- [requirements.txt](requirements.txt)
- [tf_encrypted/keras/layers/flatten.py](tf_encrypted/keras/layers/flatten.py)
- [tf_encrypted/keras/layers/flatten_test.py](tf_encrypted/keras/layers/flatten_test.py)
- [tf_encrypted/keras/layers/relu.py](tf_encrypted/keras/layers/relu.py)
- [tf_encrypted/keras/layers/relu_test.py](tf_encrypted/keras/layers/relu_test.py)
- [tf_encrypted/keras/testing_utils.py](tf_encrypted/keras/testing_utils.py)
- [tf_encrypted/operations/secure_random/secure_random_test.py](tf_encrypted/operations/secure_random/secure_random_test.py)

</details>



## Purpose and Scope

This document covers the testing framework used in tf-encrypted, including unit testing, integration testing, test organization, and continuous integration setup. The testing framework ensures correctness of MPC protocols, tensor operations, Keras layer implementations, and cryptographic primitives.

For information about the build system and compilation of custom operations, see [Build System](#8.1). For contributing guidelines and development workflows, see [Contributing Guidelines](#8.3).

## Test Organization and Structure

The tf-encrypted testing framework uses pytest as the primary test runner with a structured approach to organizing tests across different system components.

### Test Categorization

Tests are organized using pytest markers to enable selective execution of different test suites:

```mermaid
graph TD
    TestSuite["Test Suite Organization"]
    
    TestSuite --> ProtocolTests["Protocol Tests"]
    TestSuite --> LayerTests["Layer Tests"] 
    TestSuite --> ComponentTests["Component Tests"]
    TestSuite --> IntegrationTests["Integration Tests"]
    
    ProtocolTests --> ABY3["@pytest.mark.aby3"]
    ProtocolTests --> Pond["@pytest.mark.pond"] 
    ProtocolTests --> SecureNN["@pytest.mark.securenn"]
    
    LayerTests --> Layers["@pytest.mark.layers"]
    
    ComponentTests --> SecureRandom["secure_random_test.py"]
    ComponentTests --> TensorOps["tensor operation tests"]
    ComponentTests --> CryptoOps["cryptographic primitive tests"]
    
    IntegrationTests --> ModelTests["model conversion tests"]
    IntegrationTests --> E2ETests["end-to-end tests"]
```

Sources: [Makefile:67-72](), [tf_encrypted/keras/layers/flatten_test.py:13](), [tf_encrypted/keras/layers/relu_test.py:10]()

### Test Execution Strategy

The test execution is parallelized and organized into distinct phases:

| Test Phase | Marker | Command | Purpose |
|------------|--------|---------|---------|
| ABY3 Protocol | `aby3` | `pytest -n 8 -x -m "aby3"` | ABY3 three-party protocol tests |
| Pond Protocol | `pond` | `pytest -n 8 -x -m "pond"` | Pond two-party protocol tests |
| SecureNN Protocol | `securenn` | `pytest -n 8 -x -m "securenn"` | SecureNN protocol tests |
| Keras Layers | `layers` | `pytest -n 8 -x -m "layers"` | Keras layer implementation tests |
| Other Components | (unmarked) | `pytest -n 8 -x -m "not aby3 and not pond and not securenn and not layers"` | Remaining component tests |

Sources: [Makefile:67-72]()

## Test Execution Framework

### Core Testing Dependencies

The testing framework relies on several key dependencies defined in the requirements:

```mermaid
graph LR
    TestFramework["Testing Framework"]
    
    TestFramework --> pytest["pytest==7.1.2"]
    TestFramework --> xdist["pytest-xdist==2.5.0"]
    TestFramework --> numpy["numpy==1.22.4"]
    TestFramework --> tensorflow["tensorflow==2.9.1"]
    
    pytest --> ParallelExecution["Parallel Test Execution"]
    xdist --> ParallelExecution
    numpy --> NumericalTesting["Numerical Assertions"]
    tensorflow --> LayerComparison["TF vs TFE Comparison"]
```

Sources: [requirements.txt:9-10](), [requirements.txt:8](), [requirements.txt:15]()

### Parallel Test Execution

Tests are executed in parallel using pytest-xdist with 8 workers (`-n 8` flag) and fail-fast behavior (`-x` flag) to quickly identify failures.

Sources: [Makefile:68-72]()

## Testing Utilities

### Agreement Testing Framework

The core testing utility for Keras layers is the `agreement_test` function, which compares tf.keras and tfe.keras layer implementations:

```mermaid
graph TD
    AgreementTest["agreement_test()"]
    
    AgreementTest --> Setup["Test Setup"]
    AgreementTest --> Execution["Parallel Execution"]
    AgreementTest --> Comparison["Result Comparison"]
    
    Setup --> TFELayer["TFE Layer Instance"]
    Setup --> TFLayer["TF Layer Instance"]
    Setup --> InputData["Batch Input Data"]
    
    Execution --> TFEForward["TFE Forward Pass"]
    Execution --> TFForward["TF Forward Pass"]
    Execution --> TFEBackward["TFE Backward Pass"]
    Execution --> TFBackward["TF Backward Pass"]
    
    Comparison --> ForwardCheck["np.testing.assert_allclose(actual_y, expected_y)"]
    Comparison --> BackwardCheck["np.testing.assert_allclose(actual_dx, expected_dx)"]
```

Sources: [tf_encrypted/keras/testing_utils.py:9-65]()

### Layer Testing Framework

The `layer_test` function provides basic layer functionality testing:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `agreement_test` | Compare TF vs TFE layers | Forward/backward pass comparison, numerical tolerance |
| `layer_test` | Basic layer functionality | Input/output shape validation, instantiation testing |
| `_sanitize_testing_args` | Input validation | Handle missing input shapes or data |

Sources: [tf_encrypted/keras/testing_utils.py:67-96](), [tf_encrypted/keras/testing_utils.py:98-111]()

## Continuous Integration

### CI Pipeline Architecture

The continuous integration pipeline runs on CircleCI with support for both Linux and macOS platforms:

```mermaid
graph TD
    CI["CI Pipeline"]
    
    CI --> LinuxBuild["Linux Build"]
    CI --> MacOSBuild["macOS Build"]
    
    LinuxBuild --> LinuxSteps["Linux Steps"]
    MacOSBuild --> MacOSSteps["macOS Steps"]
    
    LinuxSteps --> Bootstrap1["Bootstrap Environment"]
    LinuxSteps --> Lint1["make lint"]
    LinuxSteps --> Test1["make test"]
    LinuxSteps --> Docs1["make docs"]
    
    MacOSSteps --> Bootstrap2["Bootstrap Environment"]
    MacOSSteps --> Lint2["make lint"]
    MacOSSteps --> Test2["make test"]
    MacOSSteps --> Docs2["make docs"]
    
    LinuxBuild --> Deploy["Deploy Job"]
    MacOSBuild --> DeployMacOS["Deploy macOS Job"]
    
    Deploy --> DockerPush["Docker Push"]
    Deploy --> PyPIPush["PyPI Push"]
    
    DeployMacOS --> PyPIMacOS["PyPI macOS Push"]
```

Sources: [.circleci/config.yml:59-180]()

### Environment Setup

The CI environment setup differs between platforms:

**Linux Environment:**
- Uses `circleci/python:3.8` Docker image
- Python virtual environment with `python3 -m venv venv`
- Standard `make bootstrap` process

**macOS Environment:**
- Uses Xcode 13.0.0
- Miniconda-based Python 3.8 environment
- Additional dependencies: `libtool`, `automake`, `libomp`

Sources: [.circleci/config.yml:4-26](), [.circleci/config.yml:62-64](), [.circleci/config.yml:92-94]()

## Test Categories and Examples

### Protocol-Specific Tests

Each MPC protocol has dedicated test suites that verify protocol correctness:

```mermaid
graph LR
    ProtocolTests["Protocol Tests"]
    
    ProtocolTests --> ABY3Tests["ABY3 Tests"]
    ProtocolTests --> PondTests["Pond Tests"]
    ProtocolTests --> SecureNNTests["SecureNN Tests"]
    
    ABY3Tests --> ABY3Sharing["Replicated Secret Sharing"]
    ABY3Tests --> ABY3Ops["Arithmetic Operations"]
    ABY3Tests --> ABY3Keys["Key Management"]
    
    PondTests --> PondSharing["2-party Secret Sharing"]
    PondTests --> PondTriples["Beaver Triple Generation"]
    PondTests --> PondConv["Convolution Operations"]
    
    SecureNNTests --> SecureNNRelu["Secure ReLU"]
    SecureNNTests --> SecureNNMaxpool["Secure MaxPool"]
    SecureNNTests --> SecureNNComparisons["Secure Comparisons"]
```

Sources: [Makefile:68-70]()

### Keras Layer Tests

Keras layer tests use the `agreement_test` framework to ensure compatibility with TensorFlow:

**Example: Flatten Layer Test**
```python
@pytest.mark.layers
class TestFlatten(unittest.TestCase):
    def test_flatten_rank_four(self):
        self._core_flatten(batch_input_shape=[4, 5, 2, 2])
```

**Example: ReLU Layer Test**
```python
@pytest.mark.layers  
class TestActivation(unittest.TestCase):
    def test_activation_relu(self):
        agreement_test(
            tfe.keras.layers.ReLU,
            kwargs=layer_kwargs,
            batch_input_shape=[4, 5],
            rtol=0.1,
        )
```

Sources: [tf_encrypted/keras/layers/flatten_test.py:13-16](), [tf_encrypted/keras/layers/relu_test.py:10-21]()

### Cryptographic Primitive Tests

Cryptographic operations include dedicated test suites with conditional execution based on availability:

**Secure Random Tests:**
- Seeded randomness testing with known outputs
- Boundary condition testing (min/max values)
- Invalid argument validation
- Rejection sampling verification

Sources: [tf_encrypted/operations/secure_random/secure_random_test.py:24-107]()

## Development Workflow Integration

### Quality Assurance Pipeline

The testing framework integrates with code quality tools in the development workflow:

| Tool | Purpose | Command | Integration |
|------|---------|---------|-------------|
| `pytest` | Unit testing | `make test` | Core test execution |
| `flake8` | Code linting | `make lint` | Style and error checking |
| `black` | Code formatting | `make fmt` | Automatic formatting |
| `isort` | Import sorting | `make fmt` | Import organization |
| `mypy` | Type checking | `make typecheck` | Static type validation |

Sources: [Makefile:74-82](), [requirements.txt:1-7]()

### Bootstrap and Dependencies

The development environment setup ensures consistent testing environments:

```mermaid
graph TD
    Bootstrap["make bootstrap"]
    
    Bootstrap --> VersionCheck["Python/Pip Version Check"]
    Bootstrap --> Dependencies["Install Dependencies"]
    Bootstrap --> Build["Custom Op Build"]
    
    VersionCheck --> Python38["Python 3.8+ Required"]
    VersionCheck --> PipCheck["Pip Installation Check"]
    
    Dependencies --> RequirementsTxt["pip install -r requirements.txt"]
    Dependencies --> EditableInstall["pip install -e ."]
    
    Build --> SecureRandom["Secure Random Module"]
    Build --> AuxOps["Auxiliary Operations"]
    Build --> Int128["Int128 Operations"]
    Build --> Dataset["Dataset Operations"]
```

Sources: [Makefile:56-60](), [Makefile:42-54](), [Makefile:387]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/INSTALL.md](docs/INSTALL.md)

</details>



This document outlines the processes, standards, and workflows for contributing to the tf-encrypted project. It covers the practical aspects of submitting code, following development standards, and participating in the community development process.

For information about setting up a development environment, see [Build System](#8.1). For details about the testing infrastructure, see [Testing Framework](#8.2).

## Development Workflow

The tf-encrypted project follows a structured development workflow that integrates code quality checks, automated testing, and collaborative review processes.

### Contribution Process Flow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Source Code"]
    B --> C["Create Feature Branch"]
    C --> D["Install Development Dependencies"]
    D --> E["Make Code Changes"]
    E --> F["Run Local Tests"]
    F --> G{"Tests Pass?"}
    G -->|No| E
    G -->|Yes| H["Run Linting"]
    H --> I{"Linting Pass?"}
    I -->|No| E
    I -->|Yes| J["Build Custom Ops"]
    J --> K["Update Documentation"]
    K --> L["Commit Changes"]
    L --> M["Push to Fork"]
    M --> N["Create Pull Request"]
    N --> O["CI Pipeline Execution"]
    O --> P["Code Review Process"]
    P --> Q{"Review Approved?"}
    Q -->|Changes Requested| E
    Q -->|Approved| R["Merge to Master"]
```

**Sources:** [docs/CONTRIBUTING.md:20-57](), [README.md:192-197]()

### Git Workflow and Commit Standards

The project maintains strict standards for commit history and branch management to ensure code traceability and review quality.

```mermaid
flowchart LR
    subgraph "Local Development"
        A["git_add_-p"] --> B["git_commit_--amend"]
        B --> C["git_rebase_-i"]
    end
    
    subgraph "Branch Management"
        D["feature_branch"] --> E["git_rebase_master"]
        E --> F["sanitize_commits"]
    end
    
    subgraph "Remote Integration"
        G["push_to_fork"] --> H["create_pull_request"]
        H --> I["squash_or_rebase_merge"]
    end
    
    C --> D
    F --> G
```

**Sources:** [docs/CONTRIBUTING.md:26-41](), [docs/CONTRIBUTING.md:84-105]()

## Quality Assurance Pipeline

### Testing and Validation Framework

The project employs a comprehensive quality assurance pipeline that runs automatically on all pull requests through CircleCI.

| Component | Command | Purpose | Blocking |
|-----------|---------|---------|----------|
| Unit Tests | `make test` | Execute test suite | Yes |
| Code Linting | `make lint` | Style and syntax validation | Yes |
| Documentation Build | `make docs` | Generate and validate docs | No |
| Custom Ops Build | `make build` | Compile TensorFlow extensions | No |

**Sources:** [docs/CONTRIBUTING.md:50-51](), [docs/CONTRIBUTING.md:55-57]()

### Continuous Integration Process

```mermaid
flowchart TD
    A["Pull Request Created"] --> B["CircleCI Triggered"]
    B --> C["Environment Setup"]
    C --> D["Dependency Installation"]
    D --> E["make test"]
    E --> F["make lint"]
    F --> G{"All Checks Pass?"}
    G -->|No| H["Block PR Merge"]
    G -->|Yes| I["Enable Merge"]
    H --> J["Notify Developer"]
    I --> K["Code Review Process"]
```

**Sources:** [docs/CONTRIBUTING.md:55-57](), [README.md:7]()

## Code Review Standards

### Pull Request Requirements

Before submitting a pull request, contributors must satisfy several requirements to ensure code quality and maintainability.

```mermaid
flowchart LR
    subgraph "Pre-Submission Checklist"
        A["tests_passing"] --> B["lint_checks_clean"]
        B --> C["documentation_updated"]
        C --> D["changelog_entry"]
    end
    
    subgraph "Review Process"
        E["context_provided"] --> F["keywords_used"]
        F --> G["push_rights_granted"]
    end
    
    subgraph "Merge Criteria"
        H["logical_commit_history"] --> I["semantic_changes_clear"]
        I --> J["ci_suite_passed"]
    end
    
    D --> E
    G --> H
```

**Sources:** [docs/CONTRIBUTING.md:42-54](), [docs/CONTRIBUTING.md:22-25]()

### Documentation Integration

Documentation updates are mandatory for API changes and must be built and validated as part of the development process.

| Documentation Type | Location | Build Command | Validation |
|-------------------|----------|---------------|------------|
| API Reference | Code docstrings | `make docs` | Sphinx validation |
| Usage Examples | `docs/` folder | `make docs` | Build verification |
| Contribution Guide | `docs/CONTRIBUTING.md` | Manual review | Community review |
| Installation Guide | `docs/INSTALL.md` | Manual testing | Platform verification |

**Sources:** [docs/CONTRIBUTING.md:59-81]()

## Development Environment Integration

### Build System Components

The development workflow integrates with multiple build system components that must be properly configured for effective contribution.

```mermaid
flowchart TB
    subgraph "Development Environment"
        A["pip_install_-e_."] --> B["dependency_resolution"]
        B --> C["tensorflow_integration"]
    end
    
    subgraph "Custom Operations"
        D["make_build"] --> E["cpp_compilation"]
        E --> F["tensorflow_custom_ops"]
        F --> G["libsodium_integration"]
    end
    
    subgraph "Testing Infrastructure"
        H["make_test"] --> I["unit_test_execution"]
        I --> J["integration_testing"]
        J --> K["protocol_validation"]
    end
    
    C --> D
    G --> H
```

**Sources:** [docs/INSTALL.md:22-38](), [docs/INSTALL.md:40-81]()

### Platform-Specific Considerations

Different platforms require specific setup procedures for successful development environment configuration.

| Platform | Key Requirements | Build Method | Special Considerations |
|----------|-----------------|--------------|----------------------|
| macOS | `libtool`, `automake` | `make build` | Homebrew dependencies |
| Debian/Ubuntu | Docker container | `tensorflow/tensorflow:custom-op` | ABI compatibility |
| Raspberry Pi | System numpy | `apt` installation | TensorFlow 1.11 limitation |

**Sources:** [docs/INSTALL.md:98-125](), [docs/INSTALL.md:126-154](), [docs/INSTALL.md:155-197]()

## Community Participation

### Issue Tracking and Project Management

The project uses ZenHub for coordinating development work and tracking progress across multiple contributors.

```mermaid
flowchart LR
    subgraph "Issue Management"
        A["github_issues"] --> B["zenhub_extension"]
        B --> C["project_tracking"]
    end
    
    subgraph "Communication Channels"
        D["pull_requests"] --> E["code_review"]
        E --> F["collaborative_editing"]
    end
    
    subgraph "Support Channels"
        G["github_issues"] --> H["slack_channel"]
        H --> I["email_contact"]
    end
    
    C --> D
    F --> G
```

**Sources:** [docs/CONTRIBUTING.md:16-18](), [docs/CONTRIBUTING.md:114-116]()

### Security and Bug Reporting

The project maintains specific protocols for handling security issues and bug reports to ensure responsible disclosure and community safety.

| Issue Type | Reporting Channel | Response Process | Labels |
|------------|------------------|------------------|---------|
| Security Issues | `contact@tf-encrypted.io` | Private disclosure | Internal tracking |
| General Bugs | GitHub Issues | Public tracking | "bug" label |
| Feature Requests | GitHub Issues | Community discussion | Enhancement labels |
| Help Requests | Slack/GitHub | Community support | Question labels |

**Sources:** [docs/CONTRIBUTING.md:106-113](), [docs/CONTRIBUTING.md:114-116]()