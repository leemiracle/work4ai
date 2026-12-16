<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · page 2 Core IRs and Languages · fetched 2026-11-19 -->

# Core IRs and Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/expr.h](include/tvm/relax/expr.h)
- [include/tvm/s_tir/stmt.h](include/tvm/s_tir/stmt.h)
- [include/tvm/s_tir/transform.h](include/tvm/s_tir/transform.h)
- [python/tvm/relax/expr.py](python/tvm/relax/expr.py)
- [python/tvm/s_tir/backend/adreno/pipeline.py](python/tvm/s_tir/backend/adreno/pipeline.py)
- [python/tvm/s_tir/pipeline.py](python/tvm/s_tir/pipeline.py)
- [python/tvm/s_tir/transform/transform.py](python/tvm/s_tir/transform/transform.py)
- [src/relax/distributed/type.cc](src/relax/distributed/type.cc)
- [src/relax/ir/dependent_type.cc](src/relax/ir/dependent_type.cc)
- [src/relax/ir/expr.cc](src/relax/ir/expr.cc)
- [tests/python/relax/test_expr.py](tests/python/relax/test_expr.py)
- [tests/python/relax/test_utils.py](tests/python/relax/test_utils.py)
- [tests/python/s_tir/transform/test_s_tir_transform_inject_software_pipeline.py](tests/python/s_tir/transform/test_s_tir_transform_inject_software_pipeline.py)
- [tests/python/s_tir/transform/test_s_tir_transform_loop_partition.py](tests/python/s_tir/transform/test_s_tir_transform_loop_partition.py)
- [tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py](tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py)

</details>



## Purpose and Scope
TVM implements a multi-level IR architecture designed for deep learning compilation, gradually lowering high-level neural network constructs down to hardware-specific execution code. This page provides a high-level overview of TVM's core intermediate representations and domain-specific languages, covering Relax IR, Schedulable TensorIR (S-TIR), TVMScript, and TIRx.

As a parent page, this section introduces each sub-topic concisely and links to dedicated child pages for deep technical details.

Sources:
- [include/tvm/relax/expr.h:19-45]()
- [python/tvm/relax/expr.py:41-43]()

## Core IR Layers and Relationships

```mermaid
graph TB
    subgraph "Relax_Layer[Relax Graph IR Layer]"
        RelaxFunc["relax::Function<br/>include/tvm/relax/expr.h"]
        DataflowBlock["relax::DataflowBlock<br/>include/tvm/relax/expr.h"]
        RelaxCall["relax::Call<br/>include/tvm/relax/expr.h"]
    end
    
    subgraph "STIR_Layer[Schedulable TIR Layer]"
        SBlock["s_tir::SBlock<br/>include/tvm/s_tir/stmt.h"]
        ScheduleTransform["s_tir::transform<br/>include/tvm/s_tir/transform.h"]
    end
    
    subgraph "TIRx_Layer[TIRx Kernel DSL Layer]"
        TirxFunc["tirx::Function<br/>python/tvm/s_tir/pipeline.py"]
        TirxPipeline["tirx::transform<br/>python/tvm/s_tir/pipeline.py"]
    end
    
    subgraph "Script_Layer[TVMScript DSL]"
        IRBuilder["ir_builder<br/>python/tvm/script/ir_builder"]
    end
    
    IRBuilder -.emits.-> RelaxFunc
    IRBuilder -.emits.-> SBlock
    RelaxFunc --> DataflowBlock
    DataflowBlock --> RelaxCall
    RelaxCall -.call_tir.-> SBlock
    SBlock --> ScheduleTransform
    ScheduleTransform -.lowers.-> TirxFunc
    TirxFunc --> TirxPipeline
```

Sources:
- [include/tvm/relax/expr.h:19-45]()
- [include/tvm/s_tir/stmt.h:20-158]()
- [include/tvm/s_tir/transform.h:20-50]()
- [python/tvm/s_tir/pipeline.py:19-95]()

## 2.1. Relax IR
Relax IR is TVM's high-level functional graph intermediate representation designed for modern machine learning workloads, including large language models and dynamic-shape networks [include/tvm/relax/expr.h:19-30](). It models programs as collections of first-class functions containing dataflow blocks, explicit variable bindings, conditional control flow, and operator calls [include/tvm/relax/expr.h:425-440](), [src/relax/ir/expr.cc:30-45]().

For detailed coverage of the node hierarchy (`Expr`, `Var`, `Call`, `DataflowBlock`), struct info typing, normalization, and expression functors, see [Relax IR](#2.1).

### 2.1.1. BlockBuilder and IR Construction
`relax::BlockBuilder` provides the programmatic infrastructure for building Relax IR nodes, handling scope management, binding emission via `emit`, integration with Tensor Expression (TE) via `emit_te`, and structural normalization [src/relax/ir/expr.cc:90-97](). For details, see [Relax IR](#2.1).

### 2.1.2. Relax Analysis and Well-Formedness
TVM provides comprehensive analysis passes for Relax IR, including well-formedness checking, use-def chain extraction, variable-to-value tracking (`var2value`), TIR operator pattern annotations, and structural equality/hashing [src/relax/ir/expr.cc:22](), [tests/python/relax/test_expr.py:32-45](). For details, see [Relax IR](#2.1).

Sources:
- [include/tvm/relax/expr.h:19-120]()
- [src/relax/ir/expr.cc:22-45]()
- [python/tvm/relax/expr.py:41-160]()

## 2.2. S-TIR — Schedulable TensorIR
`tvm.s_tir` provides schedulable, block-based TensorIR (S-TIR) extending the core TIR infrastructure with explicit block scopes (`SBlock`), iterators, read/write region annotations, and schedule primitives [include/tvm/s_tir/stmt.h:20-35](). S-TIR bridges high-level tensor operators and hardware kernels by enabling loop transformations, multi-level memory planning, and transformation passes before lowering to the `tvm-tirx` core TIR [include/tvm/s_tir/transform.h:20-35](), [python/tvm/s_tir/pipeline.py:19-35]().

For detailed coverage of schedule primitives, statement/sblock scope structures, and lowering pipelines, see [S-TIR — Schedulable TensorIR](#2.2).

Sources:
- [include/tvm/s_tir/stmt.h:20-158]()
- [include/tvm/s_tir/transform.h:20-50]()
- [python/tvm/s_tir/pipeline.py:19-62]()

## 2.3. TVMScript
TVMScript is a Python-embedded domain-specific language and IRBuilder suite that allows developers to author, inspect, and round-trip Relax IR, S-TIR, and TIRx programs using native Python syntax with decorators like `@R.function` and `@Ts.function` [tests/python/relax/test_utils.py:25-35](), [tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py:23-28](). Printers and parsers enable seamless round-tripping between script text and internal IR structures.

For detailed coverage of the IRBuilder, parser infrastructure, and printers, see [TVMScript](#2.3).

Sources:
- [tests/python/relax/test_utils.py:25-35]()
- [tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py:23-28]()

## 2.4. TIRx — Next-Generation Kernel DSL
`tirx` (`apache-tvm-tirx`) is TVM's hardware-native core TIR and kernel DSL dependency, providing low-level primitives, vectorization, storage rewrite rules, and hardware target compilation pipelines [python/tvm/s_tir/pipeline.py:23-35](). It handles low-level loop unrolling, synchronization insertion, and register-level optimizations.

For details on tile primitives, the core lowering pipeline, and tile dispatch, see [TIRx — Next-Generation Kernel DSL](#2.4).

Sources:
- [python/tvm/s_tir/pipeline.py:23-95]()

---

