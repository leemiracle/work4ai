<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · page 3 Operator Libraries · fetched 2026-11-19 -->

# Operator Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/topi/transform.h](include/tvm/topi/transform.h)
- [python/tvm/__init__.py](python/tvm/__init__.py)
- [python/tvm/relax/op/base.py](python/tvm/relax/op/base.py)
- [python/tvm/relax/op/index.py](python/tvm/relax/op/index.py)
- [python/tvm/relax/script/ir_builder/op.py](python/tvm/relax/script/ir_builder/op.py)
- [python/tvm/relax/transform/legalize_ops/index.py](python/tvm/relax/transform/legalize_ops/index.py)
- [python/tvm/runtime/__init__.py](python/tvm/runtime/__init__.py)
- [python/tvm/s_tir/script/ir_builder/ir.py](python/tvm/s_tir/script/ir_builder/ir.py)
- [python/tvm/te/tensor.py](python/tvm/te/tensor.py)
- [python/tvm/topi/transform.py](python/tvm/topi/transform.py)
- [src/relax/op/op.cc](src/relax/op/op.cc)
- [src/relax/op/tensor/index.cc](src/relax/op/tensor/index.cc)
- [src/relax/op/tensor/index.h](src/relax/op/tensor/index.h)
- [src/topi/transform.cc](src/topi/transform.cc)
- [tests/python/relax/test_e2e_op_dynamic.py](tests/python/relax/test_e2e_op_dynamic.py)
- [tests/python/relax/test_op_index.py](tests/python/relax/test_op_index.py)
- [tests/python/relax/test_op_misc.py](tests/python/relax/test_op_misc.py)
- [tests/python/relax/test_op_take.py](tests/python/relax/test_op_take.py)
- [tests/python/relax/test_transform_legalize_ops_index_linear_algebra.py](tests/python/relax/test_transform_legalize_ops_index_linear_algebra.py)
- [tests/python/te/test_te_tensor.py](tests/python/te/test_te_tensor.py)

</details>



## Purpose and Scope

Operator libraries in TVM provide reusable implementations of computational operations, high-level operator semantics, and hardware-optimized schedules. This document provides a high-level overview of TVM's operator library architecture and the primary operator families, linking to dedicated child pages for deep technical details.

For details on specific operator families and lowering mechanisms, see:
- [Tensor Manipulation and Indexing Ops](#3.1)
- [Elementwise, Reduction and Linear Algebra Ops](#3.2)
- [Neural Network Operators](#3.3)
- [Image and Vision Operators](#3.4)
- [TOPI — TVM Operator Inventory](#3.5)
- [Legalization of Relax Ops](#3.6)

Sources: [include/tvm/topi/transform.h:20-23](), [python/tvm/topi/transform.py:18-32]()

## Operator Library Architecture

TVM organizes operator logic into a multi-layered compilation stack. High-level Relax operators (`relax.op`) manage IR-level semantics and compile-time type inference. During compilation, these high-level nodes are lowered via legalization passes into TensorCompute (TE) / TOPI compute declarations (`topi`) and ultimately compiled into schedulable TensorIR (S-TIR) primitives.

Diagram: Operator Execution and Lowering Stack
```mermaid
graph TB
    subgraph "Relax IR Space"
        RelaxOp["relax.op.take<br/>python/tvm/relax/op/index.py"]
        InferType["InferTypeTake<br/>src/relax/op/tensor/index.cc"]
    end
    
    subgraph "Legalization Space"
        Legalize["LegalizeOps Pass<br/>python/tvm/relax/transform/legalize_ops/index.py"]
    end
    
    subgraph "TOPI Space"
        TOPICompute["topi.take<br/>include/tvm/topi/transform.h"]
        TOPIReg["topi.take FFI Binding<br/>src/topi/transform.cc"]
    end
    
    RelaxOp --> InferType
    InferType --> Legalize
    Legalize --> TOPIReg
    TOPIReg --> TOPICompute
```
Sources: [src/relax/op/tensor/index.cc:68-83](), [include/tvm/topi/transform.h:114-141](), [src/topi/transform.cc:40-47]()

Diagram: Entity to File Mapping for Operators
```mermaid
graph LR
    subgraph "Entity Space"
        TakeOp["Op: relax.take"]
        TakeAttrs["TakeAttrs"]
        InferFunc["InferTypeTake()"]
    end

    subgraph "File Space"
        ImplCC["src/relax/op/tensor/index.cc"]
    end

    TakeOp -- "uses" --> TakeAttrs
    TakeOp -- "registered in" --> ImplCC
    InferFunc -- "implemented in" --> ImplCC
    TakeOp -- "uses" --> InferFunc
```
Sources: [src/relax/op/tensor/index.cc:45-66](), [src/relax/op/tensor/index.cc:84-150]()

## Tensor Manipulation and Indexing Ops

Tensor manipulation and indexing operators handle shape adjustments, transpositions, slicing, and embedding lookups. Key primitives include `reshape`, `transpose`, `concat`, `expand_dims`, `take`, and `strided_slice`. These operators perform structural info inference at compile time and lower into injective or index-based TOPI operations.

For details, see [Tensor Manipulation and Indexing Ops](#3.1).
Sources: [include/tvm/topi/transform.h:75-141](), [python/tvm/topi/transform.py:32-48](), [src/relax/op/tensor/index.cc:21-25]()

## Elementwise, Reduction and Linear Algebra Ops

This family encompasses unary and binary elementwise mathematical operations, statistical reduction operators (such as sum, mean, variance, and argmax), and matrix multiplication (`matmul`). These operations implement automatic broadcasting rules, dtype coercion, and reduction axis management.

For details, see [Elementwise, Reduction and Linear Algebra Ops](#3.2).
Sources: [python/tvm/relax/op/base.py:1-35](), [tests/python/relax/test_op_misc.py:70-115]()

## Neural Network Operators

The `relax.op.nn` namespace provides deep learning primitives including convolutions (`conv2d`), pooling layers (`max_pool2d`), normalization primitives (`batch_norm`, `layer_norm`), and attention mechanisms. These operators rely on C++ type inference routines and legalize directly to hardware-tuned TOPI implementations.

For details, see [Neural Network Operators](#3.3).
Sources: [src/relax/op/op.cc:108-126]()

## Image and Vision Operators

Image and vision operators provide spatial transformation and object detection routines such as `resize2d`/`3d`, `grid_sample`, `affine_grid`, Non-Maximum Suppression (NMS), multibox transform location, and ROI pooling. They build directly on specialized TOPI vision implementations.

For details, see [Image and Vision Operators](#3.4).
Sources: [include/tvm/topi/transform.h:58-141]()

## TOPI — TVM Operator Inventory

TOPI (TVM Operator Inventory) serves as the core library of compute declarations and hardware-specific schedules. It provides generic reference implementations alongside optimized schedules for accelerators, covering sorting, scanning, searchsorted, scatter/gather routines, and reference test checks.

For details, see [TOPI — TVM Operator Inventory](#3.5).
Sources: [src/topi/transform.cc:20-28](), [include/tvm/topi/transform.h:20-25]()

## Legalization of Relax Ops

The legalization infrastructure bridges high-level Relax operators and low-level TensorIR functions. Using the `LegalizeOps` pass and the `legalize_ops` registry, high-level operator expressions are rewritten into `call_tir` nodes invoking TE or TOPI compute implementations.

For details, see [Legalization of Relax Ops](#3.6).
Sources: [tests/python/relax/test_transform_legalize_ops_index_linear_algebra.py:31-60]()

---

