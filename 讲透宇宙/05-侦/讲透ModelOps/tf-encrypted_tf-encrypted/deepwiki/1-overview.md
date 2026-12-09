<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · page 1 Overview · fetched 2026-11-28 -->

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

