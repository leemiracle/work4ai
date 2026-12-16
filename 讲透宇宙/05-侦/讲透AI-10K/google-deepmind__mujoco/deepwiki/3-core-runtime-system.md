<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco · page 3 Core Runtime System · fetched 2026-11-19 -->

# Core Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/APIreference/APIglobals.rst](doc/APIreference/APIglobals.rst)
- [doc/includes/references.h](doc/includes/references.h)
- [include/mujoco/mjdata.h](include/mujoco/mjdata.h)
- [include/mujoco/mjmodel.h](include/mujoco/mjmodel.h)
- [include/mujoco/mjspec.h](include/mujoco/mjspec.h)
- [include/mujoco/mjxmacro.h](include/mujoco/mjxmacro.h)
- [python/mujoco/introspect/structs.py](python/mujoco/introspect/structs.py)
- [src/engine/engine_io.c](src/engine/engine_io.c)
- [src/engine/engine_io.h](src/engine/engine_io.h)
- [src/engine/engine_print.c](src/engine/engine_print.c)
- [test/engine/engine_io_test.cc](test/engine/engine_io_test.cc)
- [unity/Runtime/Bindings/MjBindings.cs](unity/Runtime/Bindings/MjBindings.cs)

</details>



The Core Runtime System provides the fundamental data structures and C API functions that enable MuJoCo simulation. At its heart are two primary structures: `mjModel` (compiled static model data) and `mjData` (dynamic simulation state). The C API provides functions for model lifecycle management, data allocation, state serialization, and simulation execution.

This is a parent page. For detailed technical breakdowns, see the following child pages:
- [mjModel Structure](#3.1) — Detailed breakdown of memory layout, model properties, and pointer initialization.
- [mjData Structure](#3.2) — Dynamic state vectors, workspace arrays, arena memory, and stack allocation.
- [Model I/O and Serialization](#3.3) — Loading models, saving, binary MJB format, and validation.
- [State Management](#3.4) — State signatures, `mj_getState`/`setState`, copy/extract, and keyframes.
- [Sparse Matrix Structures](#3.5) — CSR format for M, B, C, D matrices and sparse construction functions.

## Architecture Overview

MuJoCo strictly separates static model information from dynamic simulation state (`mjModel` vs `mjData`) [include/mujoco/mjmodel.h:1-22](), [include/mujoco/mjdata.h:1-25](). This separation enables efficient simulation where multiple parallel instances (`mjData`) share a single read-only model definition (`mjModel`), supporting safe multi-threaded rollouts.

```mermaid
graph TB
    subgraph "ModelDefinitionLayer"
        XML["XMLFile"]
        mjSpec["mjSpecStruct"]
        Compiler["mjs_compile"]
    end
    
    subgraph "RuntimeSystemLayer"
        mjModel["mjModel_StaticData"]
        mjData1["mjData_DynamicState1"]
        mjData2["mjData_DynamicState2"]
    end
    
    subgraph "CoreAPIFunctions"
        LoadAPI["mj_loadModelBuffer"]
        DataAPI["mj_makeData"]
        SimAPI["mj_step"]
    end
    
    XML --> LoadAPI
    LoadAPI --> mjModel
    mjSpec --> Compiler
    Compiler --> mjModel
    
    mjModel --> mjData1
    mjModel --> mjData2
    
    DataAPI --> mjData1
    SimAPI --> mjData1
```
*Figure 1: Core runtime data architecture mapping XML definitions, compiler pipelines, and execution structures.*

Sources: [include/mujoco/mjmodel.h:1-22](), [include/mujoco/mjdata.h:98-110](), [src/engine/engine_io.c:149-175]()

---

## 3.1. mjModel Structure

The `mjModel` structure holds all compiled static data describing the physical properties of the system, including body hierarchies, joint types, geom shapes, and sizes [include/mujoco/mjmodel.h:1-124](). Once compiled, `mjModel` is read-only during simulation. Its internal arrays are packed into a single contiguous memory block referenced by `buffer` [src/engine/engine_io.c:135-175]().

The function `mj_setPtrModel` initializes pointers within this buffer, utilizing the `SKIP` macro to enforce strict alignment requirements (64-byte alignment) for high-performance SIMD operations [src/engine/engine_io.c:135-175]().

```mermaid
graph LR
    subgraph "mj_setPtrModel"
        Start["ptr_buffer"]
        Align["SKIP_offset"]
        Assign["m_name_pointer"]
        Advance["ptr_plus_type_size"]
    end
    
    Start --> Align
    Align --> Assign
    Assign --> Advance
    Advance --> Align
```
*Figure 2: Pointer assignment and alignment verification inside `mj_setPtrModel`.*

For details, see [mjModel Structure](#3.1).

Sources: [include/mujoco/mjmodel.h:1-124](), [src/engine/engine_io.c:135-175]()

---

## 3.2. mjData Structure

`mjData` maintains all dynamic simulation state and temporary computation buffers required by the physics pipeline [include/mujoco/mjdata.h:98-147](). Every simulation instance requires its own allocated `mjData` structure [src/engine/engine_io.c:115-151]().

Key components include generalized coordinates (`qpos`, `qvel`), control inputs (`ctrl`), applied forces (`qfrc_applied`), and variable-size constraint arrays (`efc_...`) [doc/includes/references.h:85-140](). Memory management within `mjData` relies on an arena allocator and stack pointer (`pstack`, `parena`) for temporary workspaces during forward dynamics [include/mujoco/mjdata.h:100-115]().

For details, see [mjData Structure](#3.2).

Sources: [include/mujoco/mjdata.h:98-147](), [doc/includes/references.h:85-140](), [src/engine/engine_io.c:115-151]()

---

## 3.3. Model I/O and Serialization

MuJoCo provides robust mechanisms for loading, saving, and validating models through binary MJB files or memory buffers [src/engine/engine_io.c:75-93](). 

Functions such as `mj_saveModel` and `mj_loadModelBuffer` handle binary serialization, ensuring cross-platform compatibility of compiled model states [src/engine/engine_io.c:75-93](). Additionally, `mj_validateReferences` checks internal index references and integrity constraints within an `mjModel` instance [src/engine/engine_io.h:88-93]().

For details, see [Model I/O and Serialization](#3.3).

Sources: [src/engine/engine_io.c:75-93](), [src/engine/engine_io.h:88-93]()

---

## 3.4. State Management

State management facilities enable capturing, restoring, and copying complete or partial simulation states using bitmask specifications (`mjtState`) [include/mujoco/mujoco.h:130-165](). 

Functions like `mj_getState` and `mj_setState` serialize specific components (such as time, positions, velocities, and activations) into flat numerical buffers [include/mujoco/mujoco.h:130-165](). Keyframe integration via `mj_resetDataKeyframe` allows initializing models to preset configurations defined in MJCF [src/engine/engine_io.h:143-144]().

For details, see [State Management](#3.4).

Sources: [include/mujoco/mujoco.h:130-165](), [src/engine/engine_io.h:143-144]()

---

## 3.5. Sparse Matrix Structures

To maintain high efficiency in systems with numerous degrees of freedom, MuJoCo implements Compressed Sparse Row (CSR) formats for large system matrices, including the inertia mass matrix ($M$), constraint Jacobian matrices ($J$), and effective stiffness matrices [include/mujoco/mjdata.h:130-147]().

Utility functions such as `mj_makeDofDofSparse` and `mj_makeBSparse` construct sparse index structures and row-non-zero mappings (`rownnz`, `rowadr`, `colind`) required by the constraint solver and factorization routines [src/engine/engine_io.h:95-104]().

For details, see [Sparse Matrix Structures](#3.5).

Sources: [include/mujoco/mjdata.h:130-147](), [src/engine/engine_io.h:95-104]()

---

