<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · extra page ABY3 Protocol · fetched 2026-11-28 -->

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

