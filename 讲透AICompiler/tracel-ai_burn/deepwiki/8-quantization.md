<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 8 Quantization · fetched 2026-11-17 -->

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/performance/quantization.md](burn-book/src/performance/quantization.md)
- [crates/burn-backend-tests/tests/tensor/float/quantization/accuracy.rs](crates/burn-backend-tests/tests/tensor/float/quantization/accuracy.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/mod.rs](crates/burn-backend-tests/tests/tensor/float/quantization/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/display.rs](crates/burn-backend-tests/tests/tensor/float/stats/display.rs)
- [crates/burn-backend/src/quantization/mod.rs](crates/burn-backend/src/quantization/mod.rs)
- [crates/burn-flex/src/ops/qtensor.rs](crates/burn-flex/src/ops/qtensor.rs)
- [crates/burn-flex/src/quant_codes.rs](crates/burn-flex/src/quant_codes.rs)
- [crates/burn-pack/src/tensor.rs](crates/burn-pack/src/tensor.rs)
- [crates/burn-std/src/data/tensor/base.rs](crates/burn-std/src/data/tensor/base.rs)
- [crates/burn-std/src/data/tensor/conversion.rs](crates/burn-std/src/data/tensor/conversion.rs)
- [crates/burn-std/src/tensor/quantization/base.rs](crates/burn-std/src/tensor/quantization/base.rs)
- [crates/burn-std/src/tensor/quantization/mod.rs](crates/burn-std/src/tensor/quantization/mod.rs)
- [crates/burn-std/src/tensor/quantization/packing.rs](crates/burn-std/src/tensor/quantization/packing.rs)
- [crates/burn-store/src/bridge.rs](crates/burn-store/src/bridge.rs)

</details>



This wiki page provides a high-level overview of quantized tensor support in the Burn deep learning framework. Quantization reduces memory footprints and accelerates computations by storing tensors and executing operations in lower-precision data types (such as 8-bit, 4-bit, or 2-bit integers or floating-point representations) alongside scaling parameters. Burn supports post-training quantization (PTQ) with flexible granularities, multi-level scaling, and various calibration methods.

For detailed technical information on quantization configurations, schemes, strategies, and calibration, see the child page [Quantization Schemes and Strategies](#8.1). For backend-specific trait implementations, kernel execution details, and integration approaches, see [Backend Quantization Implementations](#8.2).

---

## Overview and Architecture

Burn's quantization framework separates the concerns of quantization scheme representation (`QuantScheme`) and quantized tensor operations (`QTensorOps`). The `QuantScheme` encapsulates how tensors are quantized, including the value range, quantization granularity (per-tensor or per-block), scaling data types, and storage format [crates/burn-std/src/tensor/quantization/base.rs:3-4]().

Quantized tensors carry the quantized integer or low-bit data plus associated quantization parameters such as block and global scales. These parameters are managed by `QuantizedBytes` [crates/burn-std/src/data/tensor/base.rs:202]() and `QParams` [crates/burn-std/src/tensor/quantization/base.rs:77](). The flexible two-level scaling model allows Burn to use block-level scales normalized by a global per-tensor scale to avoid precision loss or underflow in narrow scale formats [crates/burn-std/src/tensor/quantization/base.rs:123-129]().

Quantized tensor trait implementations (`QTensorOps`) provide core methods to create quantized tensors from raw data, perform dynamic quantization using calibration, and dequantize for inference or evaluation [crates/burn-flex/src/ops/qtensor.rs:43-176](). These operations are implemented per backend, allowing optimization and device-specific kernels (such as CubeCL JIT kernels or pure-Rust CPU SIMD routines).

### Quantization Core Components and Code Entities
```mermaid
graph TB
    subgraph "burn_std"
        QS["QuantScheme\ncrate:burn-std/src/tensor/quantization/base.rs"]
        QB["QuantizedBytes\ncrate:burn-backend/src/quantization/mod.rs"]
        QP["QParams<S>\ncrate:burn-std/src/tensor/quantization/base.rs"]
        TD["TensorData\ncrate:burn-std/src/data/tensor/base.rs"]
    end
    
    subgraph "burn_backend"
        QTO["QTensorOps<B>\ncrate:burn-backend/src/ops/qtensor.rs"]
    end
    
    subgraph "Backend_Implementations"
        FLX_QT["FlexQTensor\ncrate:burn-flex/src/ops/qtensor.rs"]
        CUBE_QT["CubeQTensor\ncrate:burn-cubecl/src/compute/qtensor.rs"]
    end
    
    QS -- "defines" --> QB
    QS -- "defines" --> QP
    TD -- "can contain" --> QB
    QB -- "used by" --> QTO
    QP -- "used by" --> QTO
    QTO -- "implemented by" --> FLX_QT
    QTO -- "implemented by" --> CUBE_QT
```

Sources:
- [crates/burn-std/src/tensor/quantization/base.rs:3-4]()
- [crates/burn-std/src/data/tensor/base.rs:202]()
- [crates/burn-std/src/tensor/quantization/base.rs:77]()
- [crates/burn-std/src/tensor/quantization/base.rs:123-129]()
- [crates/burn-flex/src/ops/qtensor.rs:43-176]()
- [crates/burn-backend/src/quantization/mod.rs:9]()

---

## Quantization Schemes and Strategies

A `QuantScheme` defines the core behavior of quantization: the range and representation of quantized values (`QuantValue`), scale types (`ScaleDtype`), block sizes (`BlockSize`), and storage scheme (`QuantStore`) [crates/burn-std/src/tensor/quantization/base.rs:3-4](). Burn supports:

- **Per-tensor quantization**, applying a single scale to the entire tensor.
- **Per-block quantization**, where the tensor is divided into blocks (1D, 2D, or higher) each having independent scales [crates/burn-std/src/tensor/quantization/base.rs:134-138]().
- Multi-level scaling where block scales are normalized by a global per-tensor scale to maintain precision for narrow scale types [crates/burn-std/src/tensor/quantization/base.rs:123-129]().

Calibration computes the floating-point range that maps to the quantized integer domain. Burn supports methods such as `MinMax` calibration and `AbsMean` calibration for BitNet b1.58-style quantization [crates/burn-std/src/tensor/quantization/base.rs:52-60]().

For comprehensive coverage of `QuantScheme`, quantization parameter design, calibration techniques, and accuracy considerations, see the detailed child page: [Quantization Schemes and Strategies](#8.1).

Sources:
- [crates/burn-std/src/tensor/quantization/base.rs:3-4]()
- [crates/burn-std/src/tensor/quantization/base.rs:52-60]()
- [crates/burn-std/src/tensor/quantization/base.rs:123-129]()
- [crates/burn-std/src/tensor/quantization/base.rs:134-138]()

---

## Backend Quantization Implementations

Each Burn backend implements the `QTensorOps` trait, which defines operations for:

- Constructing quantized tensors from serialized data (`q_from_data`) [crates/burn-flex/src/ops/qtensor.rs:43-62]().
- Dynamically quantizing floating-point tensors at runtime (`quantize_dynamic`) [crates/burn-flex/src/ops/qtensor.rs:64-123]().
- Quantizing using precomputed quantization parameters (`quantize`) [crates/burn-flex/src/ops/qtensor.rs:125-173]().
- Dequantizing tensors back to floating-point (`dequantize`) [crates/burn-flex/src/ops/qtensor.rs:175-176]().

Backends like `burn-flex` use pure-Rust implementations that handle block scaling, scale normalization, and validity checks on scale values [crates/burn-flex/src/ops/qtensor.rs:64-173](). GPU backends (such as CubeCL-based implementations) provide JIT-compiled kernels for quantize and dequantize operations. Fusion and routing backends handle quantized tensor dispatch and kernel fusion for performance.

### Quantized Tensor Operation Dispatch Flow
```mermaid
graph TD
    subgraph "burn_std"
        TD_NEW_Q["TensorData::quantized\ncrate:burn-std/src/data/tensor/base.rs"]
        DTYPE_QFLOAT["DType::QFloat\ncrate:burn-std/src/data/tensor/base.rs"]
        QB_NEW["QuantizedBytes::new\ncrate:burn-backend/src/quantization/mod.rs"]
    end

    subgraph "burn_backend"
        QTOPS_Q_FROM_DATA["QTensorOps::q_from_data\ncrate:burn-backend/src/ops/qtensor.rs"]
        QTOPS_QUANTIZE_DYNAMIC["QTensorOps::quantize_dynamic\ncrate:burn-backend/src/ops/qtensor.rs"]
        QTOPS_QUANTIZE["QTensorOps::quantize\ncrate:burn-backend/src/ops/qtensor.rs"]
        QTOPS_DEQUANTIZE["QTensorOps::dequantize\ncrate:burn-backend/src/ops/qtensor.rs"]
    end

    subgraph "burn_flex"
        FLEX_Q_FROM_DATA["Flex::q_from_data\ncrate:burn-flex/src/ops/qtensor.rs"]
        FLEX_QUANTIZE_DYNAMIC["Flex::quantize_dynamic\ncrate:burn-flex/src/ops/qtensor.rs"]
        FLEX_QUANTIZE["Flex::quantize\ncrate:burn-flex/src/ops/qtensor.rs"]
        FLEX_DEQUANTIZE["Flex::dequantize\ncrate:burn-flex/src/ops/qtensor.rs"]
        FLEX_QTENSOR_NEW["FlexQTensor::new\ncrate:burn-flex/src/ops/qtensor.rs"]
        QUANT_CODES_ENCODE["QuantCodes::encode_all\ncrate:burn-flex/src/quant_codes.rs"]
        QUANT_CODES_DECODE["QuantCodes::decode_all\ncrate:burn-flex/src/quant_codes.rs"]
    end

    TD_NEW_Q --> QB_NEW
    QB_NEW --> DTYPE_QFLOAT
    DTYPE_QFLOAT --> QTOPS_Q_FROM_DATA
    QTOPS_Q_FROM_DATA --> FLEX_Q_FROM_DATA
    QTOPS_QUANTIZE_DYNAMIC --> FLEX_QUANTIZE_DYNAMIC
    QTOPS_QUANTIZE --> FLEX_QUANTIZE
    QTOPS_DEQUANTIZE --> FLEX_DEQUANTIZE

    FLEX_QUANTIZE_DYNAMIC -- "uses" --> QUANT_CODES_ENCODE
    FLEX_QUANTIZE -- "uses" --> QUANT_CODES_ENCODE
    FLEX_DEQUANTIZE -- "uses" --> QUANT_CODES_DECODE

    FLEX_Q_FROM_DATA --> FLEX_QTENSOR_NEW
    FLEX_QUANTIZE_DYNAMIC --> FLEX_QTENSOR_NEW
    FLEX_QUANTIZE --> FLEX_QTENSOR_NEW
```

These bindings ensure that quantized tensor creation and transformation are handled efficiently per device backend. For detailed backend implementations of these operations, including CubeCL kernel design, flex optimizations, and router handling, see the child page: [Backend Quantization Implementations](#8.2).

Sources:
- [crates/burn-flex/src/ops/qtensor.rs:64-173]()
- [crates/burn-flex/src/ops/qtensor.rs:43-62]()
- [crates/burn-flex/src/ops/qtensor.rs:64-123]()
- [crates/burn-flex/src/ops/qtensor.rs:125-173]()
- [crates/burn-flex/src/ops/qtensor.rs:175-176]()
- [crates/burn-std/src/data/tensor/base.rs:192-209]()
- [crates/burn-std/src/tensor/quantization/base.rs:3-4]()
- [crates/burn-flex/src/quant_codes.rs:10-17]()
- [crates/burn-backend/src/quantization/mod.rs:9]()

---

This page provides the structural context and conceptual mappings of Burn's quantization infrastructure. For in-depth learning and development, users should consult the linked child pages specializing in scheme design and backend implementation details.

---

