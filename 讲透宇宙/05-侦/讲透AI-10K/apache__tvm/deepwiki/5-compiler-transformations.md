<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · page 5 Compiler Transformations · fetched 2026-11-19 -->

# Compiler Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/transform.h](include/tvm/relax/transform.h)
- [python/tvm/relax/transform/__init__.py](python/tvm/relax/transform/__init__.py)
- [python/tvm/relax/transform/fuse_transpose_matmul.py](python/tvm/relax/transform/fuse_transpose_matmul.py)
- [python/tvm/relax/transform/transform.py](python/tvm/relax/transform/transform.py)
- [src/relax/transform/eliminate_common_subexpr.cc](src/relax/transform/eliminate_common_subexpr.cc)
- [src/relax/transform/meta_schedule.cc](src/relax/transform/meta_schedule.cc)
- [tests/python/relax/test_transform_cse.py](tests/python/relax/test_transform_cse.py)
- [tests/python/relax/test_transform_fuse_transpose_matmul.py](tests/python/relax/test_transform_fuse_transpose_matmul.py)
- [tests/python/relax/test_transform_meta_schedule_apply_database.py](tests/python/relax/test_transform_meta_schedule_apply_database.py)
- [tests/python/relax/test_transform_meta_schedule_tuning.py](tests/python/relax/test_transform_meta_schedule_tuning.py)

</details>



This page provides an overview of optimization and transformation passes in TVM across the Relax high-level functional IR and the S-TIR schedulable tensor program layer. Compiler transformations are organized as modular passes operating on `IRModule` instances, managed through pass contexts and execution pipelines.

For detailed information on specific subsystems, see the child pages:
- [Relax Transformations](#5.1) — Document the Relax pass catalog: normalization, canonicalization, CSE, dead code elimination, constant folding, lift/bundle transform params, lazy params.
- [Dataflow Pattern Language](#5.2) — Document the Relax DPL: pattern nodes, the dataflow matcher, rewrite API and pattern contexts used by fusion and BYOC.
- [S-TIR Transformations](#5.3) — Document S-TIR passes: lower_opaque_block, loop partition, software pipelining, storage access/shared memory merging, cross-thread reduction, tensorcore rewrites.
- [MetaSchedule and DLight Auto-Tuning](#5.4) — Document the MetaSchedule search framework, databases/trace application, and the DLight default GPU schedule rules (gemv, matmul, low-batch gemv).
- [Automatic Differentiation and Training](#5.5) — Document the Gradient pass, op gradient registry, grad ops, optimizers and the Trainer/SetupTrainer utilities.

Sources: [python/tvm/relax/transform/transform.py:19-55](), [include/tvm/relax/transform.h:20-58]()

---

## Transformation Architecture Overview

TVM structures compiler optimizations into hierarchical pass types: `ModulePass`, `FunctionPass`, and `DataflowBlockPass` [python/tvm/relax/transform/transform.py:44-54](). These passes communicate via shared IR structures and are controlled by pass contexts.

```mermaid
graph TB
    subgraph "Relax Infrastructure"
        FP[FunctionPass]
        DBP[DataflowBlockPass]
        CSE[EliminateCommonSubexpr]
        FTP[FuseTransposeMatmul]
    end

    subgraph "MetaSchedule & S-TIR"
        MSAD[MetaScheduleApplyDatabase]
        MST[MetaScheduleTuner]
    end

    FP --> CSE
    FP --> FTP
    DBP -.operates.-> RelaxIR["Relax IRModule"]
    RelaxIR --> MSAD
    RelaxIR --> MST
```
Sources: [python/tvm/relax/transform/transform.py:44-54](), [python/tvm/relax/transform/__init__.py:40-91](), [src/relax/transform/eliminate_common_subexpr.cc:93-110]()

---

## 5.1 Relax Transformations

Relax transformations operate on the high-level functional graph IR. Passes include structural cleanup, common subexpression elimination, constant folding, operator fusion, layout transformations, and memory planning [include/tvm/relax/transform.h:100-191]().

For detailed documentation, see [Relax Transformations](#5.1).

Sources: [include/tvm/relax/transform.h:21-193](), [python/tvm/relax/transform/__init__.py:20-88]()

---

## 5.2 Dataflow Pattern Language (DPL)

The Relax Dataflow Pattern Language provides pattern nodes and matching infrastructure (`DFPattern`, dataflow matcher) to perform graph rewrites, operator fusion, and bring-your-own-codegen (BYOC) pattern matching [python/tvm/relax/transform/transform.py:34-34]().

For detailed documentation, see [Dataflow Pattern Language](#5.2).

Sources: [python/tvm/relax/transform/transform.py:34-34](), [python/tvm/relax/transform/fuse_transpose_matmul.py:28-78]()

---

## 5.3 S-TIR Transformations

S-TIR transformations optimize schedulable block-based TensorIR programs (`tvm.s_tir`). This layer handles block lowering, loop transformations, software pipelining, and hardware-specific rewrites.

For detailed documentation, see [S-TIR Transformations](#5.3).

Sources: [src/relax/transform/meta_schedule.cc:28-35](), [tests/python/relax/test_transform_meta_schedule_tuning.py:40-50]()

---

## 5.4 MetaSchedule and DLight Auto-Tuning

MetaSchedule and DLight provide automated search frameworks and default GPU scheduling rules (such as for `gemv`, `matmul`, and low-batch `gemv`). They interface with IR modules through tuning passes and database applications [src/relax/transform/meta_schedule.cc:39-150]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        MetaScheduleTuner["MetaScheduleTuner"]
        MetaScheduleApplyDatabase["MetaScheduleApplyDatabase"]
        JSONDatabase["s_tir::meta_schedule::Database"]
    end

    MetaScheduleTuner -->|"tunes and commits"| JSONDatabase
    JSONDatabase -->|"queries and applies trace"| MetaScheduleApplyDatabase
```
Sources: [src/relax/transform/meta_schedule.cc:39-150](), [tests/python/relax/test_transform_meta_schedule_apply_database.py:74-84]()

For detailed documentation, see [MetaSchedule and DLight Auto-Tuning](#5.4).

Sources: [src/relax/transform/meta_schedule.cc:20-151](), [tests/python/relax/test_transform_meta_schedule_tuning.py:94-169]()

---

## 5.5 Automatic Differentiation and Training

Automatic differentiation in Relax is implemented via the `Gradient` pass, which performs reverse-mode differentiation on Relax functions with dataflow blocks, generating corresponding adjoint functions for training workflows [python/tvm/relax/transform/transform.py:56-108]().

For detailed documentation, see [Automatic Differentiation and Training](#5.5).

Sources: [python/tvm/relax/transform/transform.py:56-108]()

---

