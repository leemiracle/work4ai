<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · extra page Pond Protocol · fetched 2026-11-28 -->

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

