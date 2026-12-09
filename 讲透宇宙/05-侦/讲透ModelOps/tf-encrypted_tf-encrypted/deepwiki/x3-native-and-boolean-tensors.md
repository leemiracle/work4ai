<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · extra page Native and Boolean Tensors · fetched 2026-11-28 -->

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

