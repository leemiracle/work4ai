<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · extra page High-Precision Tensors · fetched 2026-11-28 -->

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

