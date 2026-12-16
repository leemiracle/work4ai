<!-- source: DeepWiki mcp.deepwiki.com · repo verilator/verilator · page 6 Code Generation · fetched 2026-11-19 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3ConstPool.cpp](src/V3ConstPool.cpp)
- [src/V3ConstPool.h](src/V3ConstPool.h)
- [src/V3EmitCBase.cpp](src/V3EmitCBase.cpp)
- [src/V3EmitCBase.h](src/V3EmitCBase.h)
- [src/V3EmitCConstInit.h](src/V3EmitCConstInit.h)
- [src/V3EmitCConstPool.cpp](src/V3EmitCConstPool.cpp)
- [src/V3EmitCHeaders.cpp](src/V3EmitCHeaders.cpp)
- [src/V3EmitCImp.cpp](src/V3EmitCImp.cpp)
- [src/V3EmitCModel.cpp](src/V3EmitCModel.cpp)
- [src/V3EmitMkJson.cpp](src/V3EmitMkJson.cpp)
- [src/V3Hasher.cpp](src/V3Hasher.cpp)
- [src/V3HierBlock.cpp](src/V3HierBlock.cpp)
- [src/V3HierBlock.h](src/V3HierBlock.h)
- [src/V3Os.cpp](src/V3Os.cpp)
- [src/V3Os.h](src/V3Os.h)
- [test_regress/t/t_const_pool.py](test_regress/t/t_const_pool.py)
- [test_regress/t/t_const_pool.v](test_regress/t/t_const_pool.v)
- [test_regress/t/t_dfg_constpool_unused.py](test_regress/t/t_dfg_constpool_unused.py)
- [test_regress/t/t_hier_block_libdir_pkg.py](test_regress/t/t_hier_block_libdir_pkg.py)
- [test_regress/t/t_hier_block_libdir_pkg.v](test_regress/t/t_hier_block_libdir_pkg.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk.v](test_regress/t/t_hier_block_libdir_pkg/blk.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk_param.v](test_regress/t/t_hier_block_libdir_pkg/blk_param.v)
- [test_regress/t/t_hier_block_libdir_pkg/hier.vlt](test_regress/t/t_hier_block_libdir_pkg/hier.vlt)
- [test_regress/t/t_hier_block_libdir_pkg/pkg.vh](test_regress/t/t_hier_block_libdir_pkg/pkg.vh)
- [test_regress/t/t_hier_block_libdir_pkg_cmake.py](test_regress/t/t_hier_block_libdir_pkg_cmake.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the code generation subsystem in Verilator, which takes the optimized and scheduled Abstract Syntax Tree (AST) and emits target C++ source files, build system integration files, and auxiliary manifests. Code generation is the final compiler stage before compilation and simulation execution.

For detailed technical specifications, see the child pages:
- [C++ Code Generation](#6.1)
- [Build File Generation](#6.2)
- [Hierarchical Verilator](#6.3)
- [Verilog and JSON Emission](#6.4)

For information on the preceding transformation passes, see [Optimization and Transformation](#4). For details on the runtime support library, see [Runtime System](#7).

Sources: `[src/V3EmitCImp.cpp:1-51]`, `[src/V3EmitCModel.cpp:1-66]`

---

## Overview

Once the AST has undergone width inference, gate-level optimization, dataflow graph transformations, and execution scheduling, Verilator invokes its emitters to produce the output files. The code generation process translates nodes into C++ classes, functions, variable declarations, and constant pools (`[src/V3EmitCConstPool.cpp:117-120]()`). Additionally, it constructs build manifests and build scripts (`[src/V3EmitMkJson.cpp:36-41]()`) to facilitate compiling the resulting simulation model.

```mermaid
graph TB
    subgraph "Input AST"
        AST["Optimized & Scheduled AST"]
    end
    
    subgraph "Code Generation Subsystem"
        EMITC["C++ Emitters<br/>V3EmitC Suite"]
        EMITMK["Build File Emitters<br/>V3EmitMk / V3EmitCMake"]
        EMITJSON["Manifest Emitter<br/>V3EmitMkJson"]
        HIER["Hierarchical Block Emitter<br/>V3HierBlock"]
        EMITV["Verilog/JSON Emitter<br/>V3EmitV"]
    end
    
    subgraph "Output Artifacts"
        CPP["C++ Source & Header Files<br/>.h, .cpp"]
        BUILD["Makefiles & CMakeLists.txt<br/>.mk, CMakeLists.txt"]
        MANIFEST["JSON Build Manifest<br/>.json"]
    end
    
    AST --> EMITC
    AST --> EMITMK
    AST --> EMITJSON
    AST --> HIER
    AST --> EMITV
    
    EMITC --> CPP
    EMITMK --> BUILD
    EMITJSON --> MANIFEST
    HIER --> CPP
    EMITV --> CPP
```

Sources: `[src/V3EmitCConstPool.cpp:117-120]`, `[src/V3EmitMkJson.cpp:36-41]`

---

## 6.1. C++ Code Generation

The C++ code generation suite (`V3EmitC`) is responsible for converting the AST into structured C++ files that implement the Verilog model. This includes generating the primary model entry class (`EmitCModel` in `[src/V3EmitCModel.cpp:29-37]()`), class declarations (`EmitCHeader` in `[src/V3EmitCHeaders.cpp:36-42]()`), implementation files (`EmitCImp` in `[src/V3EmitCImp.cpp:35-46]()`), function bodies (`EmitCFunc`), symbol tables (`EmitCSyms`), and constant pools (`EmitCConstPool` in `[src/V3EmitCConstPool.cpp:33-42]()`).

Files are partitioned and split based on size thresholds and helper strategies to maintain build parallelism and optimize compiler cache behavior. For comprehensive coverage of the emitter classes, PCH management, constructor/destructor splitting, and constant pool initialization, see [C++ Code Generation](#6.1).

Sources: `[src/V3EmitCImp.cpp:35-46]`, `[src/V3EmitCModel.cpp:29-37]`, `[src/V3EmitCHeaders.cpp:36-42]`, `[src/V3EmitCConstPool.cpp:33-42]`

---

## 6.2. Build File Generation

To compile the generated C++ sources into a working simulation executable or library, Verilator generates build descriptions. These include GNU Makefiles (`V3EmitMk`), CMake build descriptions (`V3EmitCMake`), and JSON manifest files (`V3EmitMkJson` in `[src/V3EmitMkJson.cpp:36-41]()`).

The build generator computes dependency graphs across generated C++ compilation units (`support_fast`, `classes_slow`, etc.) and links against the Verilator runtime library (`[src/V3EmitMkJson.cpp:50-70]()`). For details on build targets, compiler flag forwarding, and dependency tracking, see [Build File Generation](#6.2).

Sources: `[src/V3EmitMkJson.cpp:36-70]`

---

## 6.3. Hierarchical Verilator

For massive designs, compiling the entire AST as a single monolithic C++ model creates memory bottlenecks and long compilation times. The hierarchical Verilation subsystem (`V3HierBlock` in `[src/V3HierBlock.cpp:21-36]()`) identifies designated submodules (`/*verilator hier_block*/`), generates isolated parameter files (`[src/V3HierBlock.cpp:111-114]()`), and compiles blocks separately into static libraries.

The top-level model then links against these precompiled hierarchical libraries (`[src/V3HierBlock.cpp:26-30]()`). For detailed information on separate compilation workflows, wrapper generation, and secure library encapsulation (`V3ProtectLib`), see [Hierarchical Verilator](#6.3).

Sources: `[src/V3HierBlock.cpp:21-36]`, `[src/V3HierBlock.cpp:111-114]`

---

## 6.4. Verilog and JSON Emission

In addition to C++ emission, Verilator includes alternative emitters such as `V3EmitV` for re-emitting Verilog code (useful for debugging transformations) and structural JSON AST dumpers (`--json-only`) consumed by downstream analysis tools and python scripts under `examples/json_py` (`[src/V3EmitMkJson.cpp:40-41]()`).

For information on AST re-serialization and machine-readable output formats, see [Verilog and JSON Emission](#6.4).

Sources: `[src/V3EmitMkJson.cpp:40-41]`

---

