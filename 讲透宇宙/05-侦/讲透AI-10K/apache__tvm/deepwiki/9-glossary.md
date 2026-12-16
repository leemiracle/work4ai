<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [docs/_static/img/e2e_fashionmnist_mlp_model.png](docs/_static/img/e2e_fashionmnist_mlp_model.png)
- [docs/arch/external_library_dispatch.rst](docs/arch/external_library_dispatch.rst)
- [docs/arch/fusion.rst](docs/arch/fusion.rst)
- [docs/arch/index.rst](docs/arch/index.rst)
- [docs/arch/pass_infra.rst](docs/arch/pass_infra.rst)
- [docs/arch/relax_vm.rst](docs/arch/relax_vm.rst)
- [docs/arch/runtime.rst](docs/arch/runtime.rst)
- [docs/contribute/error_handling.rst](docs/contribute/error_handling.rst)
- [docs/get_started/overview.rst](docs/get_started/overview.rst)
- [include/tvm/relax/expr.h](include/tvm/relax/expr.h)
- [jvm/core/src/test/scripts/prepare_test_libs.py](jvm/core/src/test/scripts/prepare_test_libs.py)
- [python/tvm/relax/expr.py](python/tvm/relax/expr.py)
- [python/tvm/runtime/vm/vm.py](python/tvm/runtime/vm/vm.py)
- [python/tvm/s_tir/meta_schedule/builder/local_builder.py](python/tvm/s_tir/meta_schedule/builder/local_builder.py)
- [src/relax/distributed/type.cc](src/relax/distributed/type.cc)
- [src/relax/ir/dependent_type.cc](src/relax/ir/dependent_type.cc)
- [src/relax/ir/expr.cc](src/relax/ir/expr.cc)
- [src/runtime/timer.cc](src/runtime/timer.cc)
- [tests/python/relax/test_expr.py](tests/python/relax/test_expr.py)
- [tests/python/relax/test_utils.py](tests/python/relax/test_utils.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and domain concepts used throughout the Apache TVM project, complete with data structures, implementation details, and code pointers.

## Core Compilation Concepts

### IRModule
The primary container for all intermediate representation (IR) entities in TVM. An `IRModule` can contain multiple functions, including both high-level `Relax` functions and low-level `TIR` `PrimFuncs` [docs/arch/index.rst:39-40](). Transformations typically take an `IRModule` as input and return a modified `IRModule` [docs/arch/pass_infra.rst:116-118]().
Sources: [docs/arch/index.rst:39-40](), [docs/arch/pass_infra.rst:116-118]()

### Pass / Transformation
A discrete optimization or analysis step that operates on an `IRModule`. TVM organizes passes into a hierarchy via `PassObj` and `PassContext` [docs/arch/pass_infra.rst:45-71]() and [docs/arch/pass_infra.rst:114-118]().
*   **ModulePass**: Operates on the entire `IRModule` globally [docs/arch/pass_infra.rst:142-147]().
*   **FunctionPass**: Operates on individual functions within a module.
Sources: [docs/arch/pass_infra.rst:45-71](), [docs/arch/pass_infra.rst:114-118](), [docs/arch/pass_infra.rst:142-147]()

### Struct Info (Structural Information)
A type-like system in Relax (`StructInfo`) that tracks static and dynamic shapes, data types, and device placements (such as `TensorStructInfo` or `ShapeStructInfo`) attached to expressions, enabling compile-time type and shape inference without full evaluation [src/relax/ir/expr.cc:34-42]().
Sources: [src/relax/ir/expr.cc:34-42]()

### PackedFunc
TVM's universal runtime calling convention (`tvm::runtime::PackedFunc`) that enables cross-language function dispatch (e.g., invoking compiled C++ kernel implementations seamlessly from Python) [docs/arch/relax_vm.rst:138-140]().
Sources: [docs/arch/relax_vm.rst:138-140]()

---

## Relax (High-level IR)

### Dataflow Block
A specific region within a Relax function (`DataflowBlock` and `DataflowVar`) where all operations are side-effect-free and can be analyzed using a Directed Acyclic Graph (DAG) [include/tvm/relax/expr.h:74-83](). These blocks allow for advanced optimizations like common subexpression elimination and dead code removal.
Sources: [include/tvm/relax/expr.h:74-83]()

### Normalized Form
A canonical state of Relax IR where expressions are in A-Normal Form (ANF). Normalization ensures that every intermediate result is bound to a variable via `VarBinding` or `MatchCast`, simplifying subsequent analysis and transformation passes [include/tvm/relax/expr.h:146-166]() and [include/tvm/relax/expr.h:180-189]().
Sources: [include/tvm/relax/expr.h:146-166](), [include/tvm/relax/expr.h:180-189]()

### Lambda Lifting
A transformation that extracts nested functions into the global scope of the `IRModule`, assigning them unique global symbols [tests/python/relax/test_utils.py:90-130]().
Sources: [tests/python/relax/test_utils.py:90-130]()

### Call TIR (`call_tir`)
A Relax intrinsic expression (`R.call_tir`) that invokes a low-level `tirx::PrimFunc` from within a high-level Relax graph function, passing tensor arguments and output buffers explicitly [docs/arch/index.rst:70-72]() and [docs/arch/relax_vm.rst:106-107]().
Sources: [docs/arch/index.rst:70-72](), [docs/arch/relax_vm.rst:106-107]()

### DPL (Dataflow Pattern Language)
A domain-specific pattern matching infrastructure used in Relax to match graph patterns (e.g., fusion patterns, quantization matchers) over `Expr` nodes using a declarative API [tests/python/relax/test_expr.py:153-174]().
Sources: [tests/python/relax/test_expr.py:153-174]()

---

## S-TIR and TIRx (Low-Level IR)

### S-TIR (Schedulable TensorIR)
The schedulable block-based TensorIR layer (`tvm.s_tir`) that provides schedule primitives (such as tiling, reordering, vectorization, and thread binding) to optimize loop nests for specific hardware targets [docs/arch/index.rst:86-92]().
Sources: [docs/arch/index.rst:86-92]()

### TIRx (apache-tvm-tirx)
The next-generation core kernel DSL and underlying dependency (`tvm_tirx.ir`) that provides fundamental expression nodes, primitive types, and builder utilities shared across TVM core components [python/tvm/relax/expr.py:31-35]() and [tests/python/relax/test_expr.py:25-30]().
Sources: [python/tvm/relax/expr.py:31-35](), [tests/python/relax/test_expr.py:25-30]()

---

## Operator Libraries & Legalization

### TOPI (TVM Operator Inventory)
A collection of optimized tensor operators and generic compute/schedule definitions written in TE (Tensor Expression) that serve as reference implementations for low-level kernels [docs/arch/index.rst:70-72]().
Sources: [docs/arch/index.rst:70-72]()

### Legalization
The process of converting high-level Relax composite or abstract operators (like `R.nn.conv2d`) into lower-level graph representations containing explicit `call_tir` invocations backed by TOPI or TE templates [docs/arch/relax_vm.rst:84-86]().
Sources: [docs/arch/relax_vm.rst:84-86]()

---

## Code Generation & Backends

### Codegen
The backend compilation phase that converts TVM's internal IR into executable runtime artifacts, such as VM bytecode via `CodeGenVM` or native device kernels via target compilers [docs/arch/relax_vm.rst:32-38]() and [docs/arch/relax_vm.rst:99-109]().
Sources: [docs/arch/relax_vm.rst:32-38](), [docs/arch/relax_vm.rst:99-109]()

### BYOC (Bring Your Own Codegen)
A framework enabling external graph compilers or hardware accelerators to handle partitioned subgraphs of an `IRModule` by registering custom codegen annotations and lowering hooks [docs/arch/index.rst:104-105]() and [docs/contribute/error_handling.rst:67-72]().
Sources: [docs/arch/index.rst:104-105](), [docs/contribute/error_handling.rst:67-72]()

### Target
A description object (`tvm.target.Target`) specifying the hardware architecture, target kind (e.g., `"llvm"`, `"cuda"`), and compilation flags used to guide optimizations and code generation [docs/arch/relax_vm.rst:80-81]().
Sources: [docs/arch/relax_vm.rst:80-81]()

---

## Runtime & Infrastructure

### Virtual Machine (VM)
The register-based execution engine (`relax.VirtualMachine`) that interprets bytecode instructions (`Call`, `Ret`, `Goto`, `If`), manages execution contexts, and dispatches compiled kernels [docs/arch/relax_vm.rst:37-38]() and [docs/arch/relax_vm.rst:115-137]().
Sources: [docs/arch/relax_vm.rst:37-38](), [docs/arch/relax_vm.rst:115-137]()

### Disco
TVM's distributed runtime framework supporting multi-GPU and multi-node execution, managing worker process pools, device meshes (`DeviceMesh`), placements (`Placement`), and collective communication primitives [src/relax/distributed/type.cc:35-43]() and [src/relax/distributed/type.cc:99-112]().
Sources: [src/relax/distributed/type.cc:35-43](), [src/relax/distributed/type.cc:99-112]()

### TVMScript
A Python-embedded domain-specific language and parsing system allowing bidirectional round-tripping between text scripts and in-memory IR objects across `R` (Relax), `T` (S-TIR), and `I` namespaces [tests/python/relax/test_utils.py:23-28]() and [docs/arch/index.rst:39-40]().
Sources: [tests/python/relax/test_utils.py:23-28](), [docs/arch/index.rst:39-40]()

---

## Technical Mapping: Frontend to IR Entities

This diagram bridges natural language concepts of frontends and high-level representations to concrete code entities in the codebase.

**Diagram: Frontend-to-IR Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_IRModule["IRModuleContainer"]
        NL_Function["RelaxFunction"]
        NL_Importer["FXGraphImporter"]
    end

    subgraph "CodeEntitySpace"
        CE_IRModule["tvm::IRModule" --> docs/arch/index.rst:39-40]
        CE_Function["relax::Function" --> include/tvm/relax/expr.h:34-40]
        CE_Importer["BaseFXGraphImporter" --> python/tvm/relax/expr.py:31-35]
        CE_BlockBuilder["relax::BlockBuilder" --> src/relax/ir/expr.cc:23-25]
    end

    NL_IRModule ==> CE_IRModule
    NL_Function ==> CE_Function
    NL_Importer ==> CE_Importer
    CE_Importer --> CE_BlockBuilder
    CE_BlockBuilder --> CE_Function
    CE_Function --> CE_IRModule
```
Sources: [docs/arch/index.rst:39-40](), [include/tvm/relax/expr.h:34-40](), [python/tvm/relax/expr.py:31-35](), [src/relax/ir/expr.cc:23-25]()

---

## Technical Mapping: Operator Legalization and TIR Lowering

This diagram bridges high-level operator calls to low-level target code generation entities.

**Diagram: Operator Legalization and Call TIR Code Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Legalize["OperatorLegalization"]
        NL_CallTIR["CallTIRIntrinsic"]
        NL_PrimFunc["LowLevelKernel"]
    end

    subgraph "CodeEntitySpace"
        CE_Legalize["legalize_ops" --> python/tvm/relax/expr.py:37-38]
        CE_CallTIR["R.call_tir" --> docs/arch/relax_vm.rst:106-107]
        CE_PrimFunc["tirx::PrimFunc" --> docs/arch/index.rst:67-69]
        CE_CodeGen["CodeGenVM" --> docs/arch/relax_vm.rst:99-100]
    end

    NL_Legalize ==> CE_Legalize
    CE_Legalize --> CE_CallTIR
    NL_CallTIR ==> CE_CallTIR
    CE_CallTIR --> CE_PrimFunc
    NL_PrimFunc ==> CE_PrimFunc
    CE_PrimFunc --> CE_CodeGen
```
Sources: [python/tvm/relax/expr.py:37-38](), [docs/arch/relax_vm.rst:106-107](), [docs/arch/index.rst:67-69](), [docs/arch/relax_vm.rst:99-100]()

---

## Summary of Key Abbreviations

| Abbreviation | Full Term | Code / Context Pointer |
| :--- | :--- | :--- |
| **TIR** | Tensor Intermediate Representation | [docs/arch/index.rst:67-69]() |
| **TIRx** | Next-Gen Kernel DSL Core | [python/tvm/relax/expr.py:31-35]() |
| **TOPI** | TVM Operator Inventory | [docs/arch/index.rst:70-72]() |
| **FFI** | Foreign Function Interface | [src/relax/ir/expr.cc:19-21]() |
| **ANF** | A-Normal Form | [include/tvm/relax/expr.h:146-166]() |
| **CSE** | Common Subexpression Elimination | [docs/arch/pass_infra.rst:157-164]() |
| **BYOC** | Bring Your Own Codegen | [docs/arch/index.rst:104-105]() |
| **DPL** | Dataflow Pattern Language | [tests/python/relax/test_expr.py:153-174]() |
| **VM** | Virtual Machine | [docs/arch/relax_vm.rst:37-38]() |

Sources: [docs/arch/index.rst:67-72](), [python/tvm/relax/expr.py:31-35](), [src/relax/ir/expr.cc:19-21](), [include/tvm/relax/expr.h:146-166](), [docs/arch/pass_infra.rst:157-164](), [docs/arch/index.rst:104-105](), [tests/python/relax/test_expr.py:153-174](), [docs/arch/relax_vm.rst:37-38]()