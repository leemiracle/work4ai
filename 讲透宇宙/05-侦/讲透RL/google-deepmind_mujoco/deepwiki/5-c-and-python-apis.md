<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco · page 5 C and Python APIs · fetched 2026-11-13 -->

# C and Python APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/APIreference/functions.rst](doc/APIreference/functions.rst)
- [doc/APIreference/functions_override.rst](doc/APIreference/functions_override.rst)
- [include/mujoco/mujoco.h](include/mujoco/mujoco.h)
- [python/mujoco/bindings_test.py](python/mujoco/bindings_test.py)
- [python/mujoco/functions.cc](python/mujoco/functions.cc)
- [python/mujoco/introspect/functions.py](python/mujoco/introspect/functions.py)

</details>



This page provides an overview of MuJoCo's core C API and Python bindings architecture. The C API provides low-level access to the simulation engine, while the Python bindings offer a Pythonic interface built on top of it. For information about the model editing API (`mjSpec`), see [mjSpec C++ API](#2.2). For details about MJX (JAX-accelerated physics), see [MJX: JAX-Accelerated Physics](#6).

## Purpose and Scope

MuJoCo exposes two primary programming interfaces:

1. **C API**: The native interface defined in `mujoco.h`, providing direct access to the simulation engine through a collection of functions prefixed with `mj_`, `mju_`, `mjv_`, `mjr_`, and `mjui_` [include/mujoco/mujoco.h:18-37]().
2. **Python Bindings**: A `pybind11`-based wrapper that exposes the C API to Python, adding Pythonic conveniences like NumPy integration, named indexing, and exception-based error handling [python/mujoco/functions.cc:38-53]().

Both interfaces operate on the same core data structures (`mjModel` and `mjData`) but differ in how they handle memory management, error reporting, and data access patterns.

As this is a parent page, this document outlines high-level concepts and links to detailed child pages for each sub-topic.

---

## C API Structure

The C API is defined in a collection of header files, with `mujoco.h` serving as the main entry point. The API is organized into functional groups, each with a distinct naming prefix.

### Header Organization

```mermaid
graph TB
    subgraph CHeaderHierarchy["C Header Hierarchy"]
    mjH["include/mujoco/mujoco.h"] --> dataH["include/mujoco/mjdata.h"]
    mjH --> modelH["include/mujoco/mjmodel.h"]
    mjH --> specH["include/mujoco/mjspec.h"]
    mjH --> renderH["include/mujoco/mjrender.h"]
    mjH --> visH["include/mujoco/mjvisualize.h"]
    mjH --> uiH["include/mujoco/mjui.h"]
    
    dataH --> mjDataStruct["mjData struct"]
    modelH --> mjModelStruct["mjModel struct"]
    specH --> mjSpecStruct["mjSpec struct"]
    renderH --> mjrContextStruct["mjrContext struct"]
    visH --> mjvSceneStruct["mjvScene struct"]
    uiH --> mjUIStruct["mjUI struct"]
    end
```
Sources: [include/mujoco/mujoco.h:25-37]()

### Function Categories

The C API functions are organized by prefix, indicating their purpose:

| Prefix | Purpose | Example Functions |
| :--- | :--- | :--- |
| `mj_` | Core simulation and model management | `mj_step`, `mj_forward`, `mj_loadXML`, `mj_compile` |
| `mju_` | Utility functions (math, memory, etc.) | `mju_error`, `mju_warning`, `mju_malloc`, `mju_zero` |
| `mjv_` | Visualization scene management | `mjv_updateScene`, `mjv_defaultCamera`, `mjv_addGeoms` |
| `mjr_` | OpenGL rendering | `mjr_render`, `mjr_readPixels`, `mjr_makeContext` |
| `mjui_` | UI framework | `mjui_add`, `mjui_update`, `mjui_event` |

Sources: [include/mujoco/mujoco.h:79-185](), [doc/APIreference/functions.rst:5-196]()

For complete details on core C functions, loading, stepping, and sample programs, see [C API Reference](#5.1).

---

## Python Bindings Architecture

The Python bindings are implemented using `pybind11`, providing automatic conversion between C types and Python types while maintaining performance through direct memory access.

### Implementation Overview

The bindings are split into several sub-modules that are aggregated in the main `mujoco` package:
* `_structs`: Bindings for MuJoCo structures like `MjModel` and `MjData` [python/mujoco/structs.cc:104-104]().
* `_functions`: Bindings for C API functions [python/mujoco/functions.cc:40-40]().
* `_specs`: Bindings for the `mjSpec` editing API [python/mujoco/specs.cc:1-45]().

### Wrapper Classes and Memory Management

Python bindings use wrapper classes (e.g., `MjModelWrapper`, `MjDataWrapper`) to manage the lifetime of MuJoCo structures. These wrappers ensure that memory is correctly allocated and deallocated, often using custom memory handlers like `mju_malloc` and `mju_free` [python/mujoco/structs.cc:78-79](), [python/mujoco/functions.cc:159-172]().

### GIL Management

Expensive C functions like `mj_step` and `mj_recompile` are wrapped with `py::gil_scoped_release` to release the Global Interpreter Lock, allowing other Python threads to run during simulation or compilation [python/mujoco/functions.cc:126-126](), [python/mujoco/structs.cc:85-90]().

For a detailed breakdown of wrapper classes, NumPy integration, indexers, metadata introspection, error conversion, and GIL handling, see [Python Bindings Architecture](#5.2).

---

## Python API Usage and Practical Guides

The Python package offers high-level ergonomics over the raw C bindings:

* **Named Indexing**: Access elements by name directly on model or data objects.
* **NumPy Integration**: Array fields like `qpos`, `qvel`, and `ctrl` act as zero-copy views into the underlying C buffers [python/mujoco/bindings_test.py:181-191]().
* **Virtual File System (VFS)**: Load models with embedded assets via an `assets` dictionary mapping filename keys to binary buffers [python/mujoco/bindings_test.py:160-162]().
* **Exception-Based Error Handling**: C error outputs are intercepted and raised as standard Python exceptions [python/mujoco/functions.cc:84-88]().

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
    SimStep["Simulation Step"]
    ModelView["Model View"]
    DataView["Data View"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    SimStep --> mjStep["mj_step()"]
    ModelView --> MjModel["MjModel class"]
    DataView --> MjData["MjData class"]
    mjStep --> funcsCC["python/mujoco/functions.cc"]
    MjModel --> structsCC["python/mujoco/structs.cc"]
    MjData --> structsCC
    end
```
Sources: [python/mujoco/functions.cc:113-114](), [python/mujoco/structs.cc:104-108]()

For a comprehensive practical guide on loading models, stepping, callbacks, and tutorial notebooks, see [Python API Usage](#5.3).

---

## Rollout, Optimization, and System Identification

Beyond standard interactive loops, MuJoCo's Python ecosystem includes specialized toolsets for batch execution and model fitting:

* **Rollout and Optimization**: The `rollout` module facilitates batched parallel simulation rollouts, and the `minimize` module provides least-squares optimization utilities. For details, see [Python Rollout and Optimization](#5.4).
* **System Identification Toolbox**: The `mujoco.sysid` package supplies `ParameterDict`, `ModelSequences`, optimization routines, residual functions, and HTML report generators to fit physics parameters to measured data. For details, see [System Identification Toolbox](#5.5).

---

## Child Pages

* [C API Reference](#5.1) — Core C functions for loading, data creation, stepping, state, dynamics; sample programs
* [Python Bindings Architecture](#5.2) — pybind11 implementation, wrapper classes, NumPy integration, indexers, introspect metadata, errors, GIL, packaging
* [Python API Usage](#5.3) — Practical guide: loading models, stepping, accessing data, callbacks, tutorial notebooks
* [Python Rollout and Optimization](#5.4) — rollout module for batched simulation, minimize module, persistent thread pools, batch API
* [System Identification Toolbox](#5.5) — mujoco.sysid package: ParameterDict, ModelSequences, optimize, residuals, HTML reports

---

