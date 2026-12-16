<!-- source: DeepWiki mcp.deepwiki.com · repo ERGO-Code/HiGHS · page 4 Interfaces and APIs · fetched 2026-11-19 -->

# Interfaces and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestCAPI.c](check/TestCAPI.c)
- [check/TestFortranAPI.f90](check/TestFortranAPI.f90)
- [check/TestIpm.cpp](check/TestIpm.cpp)
- [examples/call_highs_from_c.c](examples/call_highs_from_c.c)
- [examples/call_highs_from_csharp.cs](examples/call_highs_from_csharp.cs)
- [examples/call_highs_from_fortran.f90](examples/call_highs_from_fortran.f90)
- [highs/interfaces/highs_c_api.cpp](highs/interfaces/highs_c_api.cpp)
- [highs/interfaces/highs_c_api.h](highs/interfaces/highs_c_api.h)
- [highs/interfaces/highs_csharp_api.cs](highs/interfaces/highs_csharp_api.cs)
- [highs/interfaces/highs_fortran_api.f90](highs/interfaces/highs_fortran_api.f90)
- [highs/lp_data/HighsCallback.cpp](highs/lp_data/HighsCallback.cpp)
- [highs/lp_data/HighsCallback.h](highs/lp_data/HighsCallback.h)
- [highs/lp_data/HighsCallbackStruct.h](highs/lp_data/HighsCallbackStruct.h)
- [highs/lp_data/HighsInfoDebug.cpp](highs/lp_data/HighsInfoDebug.cpp)
- [highspy/highs_bindings.cpp](highspy/highs_bindings.cpp)
- [highspy/highspy/highs.py](highspy/highspy/highs.py)
- [highspy/tests/test_highspy.py](highspy/tests/test_highspy.py)

</details>



This section documents the programming interfaces and APIs that provide access to HiGHS optimization functionality from different programming languages. HiGHS offers multiple interface layers ranging from simple function calls to comprehensive object-oriented APIs, supporting C, C++, Python, Fortran, C#, and Julia.

For information about the core solver components that these interfaces access, see [Core Components](#2). For details about specific solver algorithms, see [Solver Components](#3).

## Interface Architecture

HiGHS provides a layered interface architecture with the C++ `Highs` class at its core, wrapped by language-specific bindings. The C API serves as the primary bridge for many higher-level language bindings like C# and Fortran.

Title: HiGHS Interface Architecture
```mermaid
graph TB
    subgraph "ApplicationLayer"
        ["USER_CPP"] -- "C++ Applications" --> ["CPP_API"]
        ["USER_C"] -- "C Applications" --> ["C_API"]
        ["USER_PY"] -- "Python (highspy)" --> ["PY_BIND"]
        ["USER_F90"] -- "Fortran Applications" --> ["F90_API"]
        ["USER_CS"] -- "C# Applications" --> ["CS_API"]
    end
    
    subgraph "InterfaceLayer"
        ["CPP_API"] -- "Highs Class" --> ["HIGHS_CORE"]
        ["C_API"] -- "highs_c_api.h" --> ["CPP_API"]
        ["PY_BIND"] -- "highs_bindings.cpp" --> ["CPP_API"]
        ["F90_API"] -- "highs_fortran_api" --> ["C_API"]
        ["CS_API"] -- "Highs.Native" --> ["C_API"]
    end
    
    subgraph "CoreEngine"
        ["HIGHS_CORE"] -- "Highs.h" --> ["SOLVER_COMPONENTS"]
        ["SOLVER_COMPONENTS"] -- "Simplex/IPM/MIP" --> ["RESULT"]
    end
```
**Sources:** [highs/interfaces/highs_c_api.h:18-22](), [highspy/highs_bindings.cpp:9-12](), [highs/interfaces/highs_c_api.cpp:10-12]()

## API Function Categories

The HiGHS interfaces provide functions organized into several categories based on their purpose, allowing users to choose between a "one-shot" call or a persistent solver instance.

Title: Functional Mapping of C API to Engine Actions
```mermaid
graph LR
    subgraph "SimpleCallAPIs"
        ["LP_CALL"] -- "Highs_lpCall" --> ["INTERNAL_RUN"]
        ["MIP_CALL"] -- "Highs_mipCall" --> ["INTERNAL_RUN"]
        ["QP_CALL"] -- "Highs_qpCall" --> ["INTERNAL_RUN"]
    end
    
    subgraph "InstanceManagement"
        ["CREATE"] -- "Highs_create" --> ["INSTANCE"]
        ["DESTROY"] -- "Highs_destroy" --> ["CLEANUP"]
    end
    
    subgraph "ModelBuilding"
        ["PASS_LP"] -- "Highs_passLp" --> ["MODEL_DATA"]
        ["ADD_ROWS"] -- "Highs_addRows" --> ["MODEL_DATA"]
        ["READ_MODEL"] -- "Highs_readModel" --> ["MODEL_DATA"]
    end
    
    subgraph "Execution"
        ["INTERNAL_RUN"] -- "Highs_run" --> ["GET_SOL"]
        ["GET_SOL"] -- "Highs_getSolution" --> ["OUTPUT"]
        ["GET_INFO"] -- "Highs_getInfoValue" --> ["OUTPUT"]
    end
```
**Sources:** [highs/interfaces/highs_c_api.cpp:12-113](), [highs/interfaces/highs_c_api.cpp:115-124](), [check/TestCAPI.c:100-104]()

## C and C++ APIs

### C++ Native Interface
The primary interface is the `Highs` class located in `highs/Highs.h`. It provides the most comprehensive access to HiGHS functionality, including model modification, analytic centering via `run_centring` [check/TestIpm.cpp:23-25](), and advanced model passing.

### C API Wrapper
The C API is implemented in `highs/interfaces/highs_c_api.h` and `highs/interfaces/highs_c_api.cpp`. It provides:
- **Simple Call Interface**: `Highs_lpCall`, `Highs_mipCall`, and `Highs_qpCall` allow solving problems in a single function call by passing all data arrays directly [highs/interfaces/highs_c_api.cpp:12-21](), [highs/interfaces/highs_c_api.cpp:70-78](), [highs/interfaces/highs_c_api.cpp:115-124]().
- **Instance Management**: Functions for creating and destroying solver pointers, allowing C programs to maintain state across multiple solver calls [highs/interfaces/highs_c_api.h:18-23]().

For details, see [C and C++ API](#4.1).

**Sources:** [highs/interfaces/highs_c_api.h:1-109](), [highs/interfaces/highs_c_api.cpp:12-160](), [examples/call_highs_from_c.c:100-104]()

## Python Interface

The Python interface, distributed as the `highspy` package, provides a high-level, "Pythonic" way to interact with the solver while maintaining performance through `pybind11` bindings.

- **NumPy Integration**: The interface uses `pybind11` to map C++ vectors to NumPy arrays without unnecessary copying via `dense_array_t` and buffer requests [highspy/highs_bindings.cpp:28-56]().
- **Model Builder**: Supports a high-level builder API (e.g., `h.addVariable`, `h.addConstr`) allowing constraints to be defined using standard Python comparison operators [highspy/tests/test_highspy.py:93-99]().
- **Thread Management**: The Python side manages model passing through specialized wrappers like `highs_passModelPointers` which handle data marshaling between Python buffers and HiGHS [highspy/highs_bindings.cpp:62-109]().

For details, see [Python Interface](#4.2).

**Sources:** [highspy/highs_bindings.cpp:1-142](), [highspy/tests/test_highspy.py:10-150](), [highspy/highspy/highs.py:87-184]()

## Language Bindings

### .NET (C#) Interface
The C# interface provides classes like `HighsLpSolver` and `HighsModel` to wrap the underlying C API calls [examples/call_highs_from_csharp.cs:26-34](). It uses `DllImport` to access native functions such as `Highs_create`, `Highs_passLp`, and `Highs_run` [highs/interfaces/highs_csharp_api.cs:210-250](). It supports both LP and QP (Hessian) model passing [examples/call_highs_from_csharp.cs:54-61]().

### Fortran Interface
A native Fortran module `highs_fortran_api` wraps the C API using `iso_c_binding` [highs/interfaces/highs_fortran_api.f90:1-10](). It handles the mapping of Fortran's 1-based indexing to HiGHS's internal 0-based indexing for sparse matrix `astart` and `aindex` vectors [examples/call_highs_from_fortran.f90:174-194]().

### Julia Interface
HiGHS is a core solver for the Julia optimization ecosystem via the C API, enabling usage within `JuMP.jl`.

For details, see [Language Bindings](#4.3).

**Sources:** [examples/call_highs_from_csharp.cs:1-83](), [highs/interfaces/highs_csharp_api.cs:188-281](), [examples/call_highs_from_fortran.f90:1-215](), [check/TestFortranAPI.f90:1-65]()

## Callback System

The callback system allows users to inject custom logic into the solver's execution loop for monitoring or interruption.

- **Callback Types**: Supports logging (`kHighsCallbackLogging`), Simplex/IPM interrupts, and MIP progress notifications like `kHighsCallbackMipImprovingSolution` [highs/interfaces/highs_c_api.h:99-108]().
- **Data Exchange**: Uses `HighsCallbackDataOut` to provide solver metrics (e.g., `running_time`, `objective_function_value`, `mip_node_count`) [highs/interfaces/highs_c_api.h:110-128]().
- **Implementation**: The core logic is handled by the `HighsCallback` class, which manages the `user_callback` function pointer and provides C-compatible operators for data structures [highs/lp_data/HighsCallback.cpp:55-152]().
- **Accessor Functions**: The C API provides `Highs_getCallbackDataOutItem` to safely retrieve specific data points from the opaque callback structures [check/TestCAPI.c:15-29]().

For details, see [Callback System](#4.4).

**Sources:** [highs/interfaces/highs_c_api.h:99-146](), [highs/lp_data/HighsCallback.cpp:21-152](), [check/TestCAPI.c:103-199](), [highspy/highs_bindings.cpp:10-11]()

---

