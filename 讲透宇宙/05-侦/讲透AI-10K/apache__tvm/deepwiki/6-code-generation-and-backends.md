<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · page 6 Code Generation and Backends · fetched 2026-11-19 -->

# Code Generation and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/relax/transform/decompose_ops.cc](src/relax/transform/decompose_ops.cc)
- [src/relax/transform/run_codegen.cc](src/relax/transform/run_codegen.cc)
- [tests/python/relax/test_transform_codegen_pass.py](tests/python/relax/test_transform_codegen_pass.py)
- [tests/python/relax/test_transform_decompose_ops.py](tests/python/relax/test_transform_decompose_ops.py)

</details>



This page provides an overview of TVM's code generation systems, compilation backends, and external library integrations. The code generation infrastructure translates high-level Relax expressions and optimized TensorIR (S-TIR) programs into executable VM bytecode, target-specific machine code, or source representations for hardware accelerators, CPUs, and web environments.

For deeper technical details, refer to the child pages linked throughout this document.

## VM Codegen and Shape Lowering

The Virtual Machine (VM) code generation path bridges high-level Relax programs with runtime execution by lowering dynamic shapes, lowering tensor metadata, and emitting VM bytecode instructions. Passes like `VMShapeLower` and functions handling `ComputePrimValue` transform symbolic expressions into concrete runtime operations, packaging them into an executable format handled by `codegen_vm`.

For details, see [VM Codegen and Shape Lowering](#6.1).

```mermaid
graph TB
    RelaxModule["Relax IRModule"]
    VMShapeLower["VMShapeLower<br/>src/relax/transform/vm_shape_lower.cc"]
    ComputePrimValue["ComputePrimValue<br/>src/relax/transform/compute_prim_value.cc"]
    CodegenVM["CodeGenVM<br/>src/relax/backend/vm/codegen_vm.cc"]
    VMExecutable["VM Executable<br/>Bytecode & Constants"]

    RelaxModule --> VMShapeLower
    VMShapeLower --> ComputePrimValue
    ComputePrimValue --> CodegenVM
    CodegenVM --> VMExecutable
```
Sources: [src/relax/transform/run_codegen.cc:44-109]()

## BYOC Framework

The Bring-Your-Own-Codegen (BYOC) framework allows entire subgraphs or composite operations to be offloaded to external hardware vendor compilers and specialized runtimes. Using `RunCodegen`, composite function annotations, and decomposition passes like `DecomposeOps`, the compiler identifies patterned blocks, routes them to external codegen plugins, and replaces them with packed function invocation nodes.

For details, see [BYOC Framework](#6.2).

```mermaid
graph TB
    AnnotatedModule["IRModule with annotated functions<br/>src/relax/transform/run_codegen.cc"]
    DecomposeOps["DecomposeOps<br/>src/relax/transform/decompose_ops.cc"]
    RunCodegen["RunCodegenPass<br/>CodeGenRunner"]
    ExternalModule["External Runtime Module<br/>& CallDPSPacked"]

    AnnotatedModule --> DecomposeOps
    DecomposeOps --> RunCodegen
    RunCodegen --> ExternalModule
```
Sources: [src/relax/transform/run_codegen.cc:44-169](), [src/relax/transform/decompose_ops.cc:58-83]()

## CUTLASS Integration

TVM integrates with NVIDIA CUTLASS to provide highly optimized, template-instantiated kernels for operations such as GEMM, convolutions, and multi-head attention. The partitioner (`partition_for_cutlass`) analyzes operator graphs, matches compatible patterns, and invokes CUTLASS profiling and code generation pipelines to emit high-performance CUDA extensions.

For details, see [CUTLASS Integration](#6.3).

Sources: [tests/python/relax/test_transform_codegen_pass.py:1-63]()

## Vendor Library Backends

Beyond native code generation, TVM interfaces with prominent vendor acceleration libraries including cuBLAS, cuDNN, TensorRT, oneDNN (DNNL), CLML, vLLM, and FlashInfer. These integrations are wired through CMake contribution modules and runtime registration layers that allow smooth fallback between TVM-compiled kernels and highly tuned vendor primitives.

For details, see [Vendor Library Backends](#6.4).

Sources: [tests/python/relax/test_transform_codegen_pass.py:41-51]()

## Backend Dispatch and GPU Generic Kernels

For operations whose optimal implementation depends heavily on runtime tensor dimensions or target features, TVM utilizes runtime backend dispatch mechanisms such as `DispatchSortScan` and `DispatchSampling`. These routines select appropriate GPU generic kernel variants—such as custom cumulative sum or sampling implementations—ensuring high performance across diverse hardware configurations.

For details, see [Backend Dispatch and GPU Generic Kernels](#6.5).

Sources: [tests/python/relax/test_transform_codegen_pass.py:89-130]()

## WebGPU and WebAssembly Codegen

To support browser-based and edge deployments, TVM includes code generators and build toolchains targeting WebAssembly via `emcc` and WebGPU via specialized shader translation passes. The web build pipeline packages compiled shaders and runtime components into artifacts compatible with JavaScript and TypeScript execution environments.

For details, see [WebGPU and WebAssembly Codegen](#6.6).

Sources: [tests/python/relax/test_transform_codegen_pass.py:71-87]()

---

