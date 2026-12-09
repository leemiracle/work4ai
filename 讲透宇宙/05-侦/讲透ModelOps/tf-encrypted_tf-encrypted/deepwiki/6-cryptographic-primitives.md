<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · page 6 Cryptographic Primitives · fetched 2026-11-28 -->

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

