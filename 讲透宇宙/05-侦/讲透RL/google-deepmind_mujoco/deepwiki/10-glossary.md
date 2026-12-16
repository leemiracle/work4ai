<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/APIreference/APIglobals.rst](doc/APIreference/APIglobals.rst)
- [doc/APIreference/functions.rst](doc/APIreference/functions.rst)
- [doc/APIreference/functions_override.rst](doc/APIreference/functions_override.rst)
- [doc/includes/references.h](doc/includes/references.h)
- [include/mujoco/mjdata.h](include/mujoco/mjdata.h)
- [include/mujoco/mjmodel.h](include/mujoco/mjmodel.h)
- [include/mujoco/mjspec.h](include/mujoco/mjspec.h)
- [include/mujoco/mjxmacro.h](include/mujoco/mjxmacro.h)
- [include/mujoco/mujoco.h](include/mujoco/mujoco.h)
- [python/mujoco/bindings_test.py](python/mujoco/bindings_test.py)
- [python/mujoco/functions.cc](python/mujoco/functions.cc)
- [python/mujoco/introspect/functions.py](python/mujoco/introspect/functions.py)
- [python/mujoco/introspect/structs.py](python/mujoco/introspect/structs.py)
- [src/engine/engine_io.c](src/engine/engine_io.c)
- [src/engine/engine_io.h](src/engine/engine_io.h)
- [src/engine/engine_print.c](src/engine/engine_print.c)
- [src/user/user_api.cc](src/user/user_api.cc)
- [src/user/user_api.h](src/user/user_api.h)
- [src/user/user_flexcomp.cc](src/user/user_flexcomp.cc)
- [src/user/user_flexcomp.h](src/user/user_flexcomp.h)
- [src/user/user_mesh.cc](src/user/user_mesh.cc)
- [src/user/user_model.cc](src/user/user_model.cc)
- [src/user/user_model.h](src/user/user_model.h)
- [src/user/user_objects.cc](src/user/user_objects.cc)
- [src/user/user_objects.h](src/user/user_objects.h)
- [test/engine/engine_io_test.cc](test/engine/engine_io_test.cc)
- [test/user/user_api_test.cc](test/user/user_api_test.cc)
- [test/user/user_flex_test.cc](test/user/user_flex_test.cc)
- [test/user/user_mesh_test.cc](test/user/user_mesh_test.cc)
- [unity/Runtime/Bindings/MjBindings.cs](unity/Runtime/Bindings/MjBindings.cs)

</details>



This wiki page provides definitions and technical details for core terms, abbreviations, and domain-specific concepts used throughout the MuJoCo codebase. It serves as a bridge between high-level physical concepts and their specific implementations in C, C++, and Python.

Sources: [include/mujoco/mjspec.h:1-30](), [include/mujoco/mjmodel.h:1-20]()

## Core Data Structures

MuJoCo's architecture is built around the separation of model definition, runtime constants, and simulation state.

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **mjSpec** | The high-level model specification used for editing and procedural generation. It contains a tree of `mjCBase` objects. | [include/mujoco/mjspec.h:20-40]() |
| **mjModel** | The compiled, read-only (at runtime) structure containing physical constants, geometry data, and solver parameters. | [include/mujoco/mjmodel.h:670-690]() |
| **mjData** | The mutable simulation state, including positions, velocities, forces, and workspace buffers. | [include/mujoco/mjdata.h:470-479]() |
| **mjVFS** | Virtual File System used to load assets (meshes, textures) from memory rather than disk. | [include/mujoco/mujoco.h:79-108]() |
| **mjCModel** | The C++ internal representation of a model during the compilation phase, managing the hierarchy of `mjCBody`, `mjCGeom`, etc. | [src/user/user_model.cc:132-182]() |
| **mjResource** | An abstraction for loading data from files or VFS, supporting custom decoders (e.g., USD). | [src/user/user_api.cc:100-110]() |

Sources: [include/mujoco/mjspec.h:20-40](), [include/mujoco/mjmodel.h:670-690](), [include/mujoco/mjdata.h:470-479](), [include/mujoco/mujoco.h:79-108](), [src/user/user_model.cc:132-182](), [src/user/user_api.cc:100-110]()

## System Architecture: Data Flow

The following diagram illustrates how high-level specifications are transformed into runtime structures and how the `mjSpec` API integrates into the pipeline.

### Model Compilation Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        XML["MJCF/URDF XML"]
        API["Programmatic API mjSpec"]
        USD["USD/Other Assets"]
    end

    subgraph "CodeEntitySpace"
        Parser["mj_parseXML"]
        Resource["mjResource / mju_decodeResource"]
        Spec["mjSpec C/Python"]
        Compiler["mj_compile / mjs_compile"]
        Model["mjModel Constants"]
        DataInit["mj_makeData"]
        Data["mjData State"]
        Recompile["mj_recompile"]
    end

    XML --> Parser
    USD --> Resource
    Resource --> Spec
    Parser --> Spec
    API --> Spec
    Spec --> Compiler
    Compiler --> Model
    Model --> DataInit
    DataInit --> Data
    
    Spec -.-> Recompile
    Data -.-> Recompile
    Recompile -.-> Model
    Recompile -.-> Data
```
Sources: [src/user/user_api.cc:78-161](), [src/user/user_model.cc:152-201](), [src/engine/engine_io.c:149-176]()

## Physics and Simulation Jargon

### State Vectors
*   **qpos**: Generalized positions. The dimension is `nq`. For a free joint, this includes a 3D position and a 4D unit quaternion. [include/mujoco/mjdata.h:470-479]()
*   **qvel**: Generalized velocities. The dimension is `nv`. Note that `nv` may be smaller than `nq` (e.g., 3D angular velocity vs 4D quaternion). [include/mujoco/mjdata.h:470-479]()
*   **qacc**: Generalized accelerations. [include/mujoco/mjdata.h:470-479]()
*   **ctrl**: Control inputs for actuators. [include/mujoco/mjdata.h:470-479]()

### Constraints and Solver
*   **efc**: "Extended Finite Constraints." Internal arrays in `mjData` that store Jacobian rows and solver parameters for active constraints. [include/mujoco/mjdata.h:119-126]()
*   **Island**: A subset of bodies and joints connected by constraints but independent of other bodies. Island decomposition allows for parallel constraint solving via thread pools. [include/mujoco/mjdata.h:110-112]()
*   **Warmstart**: Using the acceleration solution from the previous time step to initialize the solver, accelerating convergence. [doc/includes/references.h:51-52]()
*   **Margin and Gap**: Parameters controlling contact detection. `margin` is geometric inflation; `gap` is a detection buffer. [doc/includes/references.h:37-42]()

### Geometry and Collision
*   **Geom**: A geometric primitive (sphere, box, etc.) or mesh attached to a body for collision and rendering. [include/mujoco/mjmodel.h:160-180]()
*   **Mocap Body**: A "motor-capture" body that is kinematically controlled rather than subject to forces. [doc/includes/references.h:30-31]()
*   **Flex**: Deformable objects (soft bodies, cloths) represented by nodes and elements, created via `mjs_makeFlex`. [src/user/user_flexcomp.cc:66-94]()

Sources: [include/mujoco/mjdata.h:110-126](), [include/mujoco/mjmodel.h:160-180](), [doc/includes/references.h:30-52](), [src/user/user_flexcomp.cc:66-94]()

## Implementation-Specific Terms

### Memory Management
*   **Arena**: A fast, stack-based memory allocator used within `mjData` for temporary workspace. [include/mujoco/mjdata.h:88-98]()
*   **SKIP Macro**: A utility used during `mjModel` construction to ensure 64-byte alignment for pointers. [src/engine/engine_io.c:135-144]()
*   **mj_markStack / mj_freeStack**: Functions for managing the temporary memory stack within the `mjData` arena. [include/mujoco/mujoco.h:1-2182]()

### Compilation and Utilities
*   **mj_recompile**: A function that updates an `mjModel` in-place while attempting to preserve the simulation state in `mjData`. [include/mujoco/mujoco.h:162-164]()
*   **mjtNum**: The basic floating-point type used in MuJoCo, typically `double`. [include/mujoco/mujoco.h:1-2182]()
*   **X-Macros**: Preprocessor macros (e.g., `MJMODEL_POINTERS`, `MJMODEL_SIZES`) used to automate structure field generation and serialization. [src/engine/engine_io.c:75-96](), [src/engine/engine_io.c:149-163]()

Sources: [include/mujoco/mjdata.h:88-98](), [include/mujoco/mujoco.h:162-164](), [src/engine/engine_io.c:75-144]()

## Code Entity Association

This diagram maps common physical simulation tasks to the specific C and MJX functions that implement them.

### Simulation Step Logic
```mermaid
graph LR
    subgraph "NaturalLanguageTask"
        Advance["AdvanceSimulation"]
        ComputeForces["ComputeForwardDynamics"]
        Contact["CollisionDetection"]
        Solve["SolveConstraints"]
    end

    subgraph "CodeEntityFunction"
        Step["mj_step"]
        Forward["mj_forward"]
        Collide["mj_collideGeoms"]
        Solver["mj_solve"]
    end

    Advance --> Step
    ComputeForces --> Forward
    Contact --> Collide
    Solve --> Solver

    Step --> Forward
    Forward --> Collide
    Forward --> Solver
```
Sources: [include/mujoco/mujoco.h:1-2182](), [src/engine/engine_io.c:29-41]()

## Abbreviations Table

| Abbreviation | Full Name | Context |
| :--- | :--- | :--- |
| **MJCF** | MuJoCo Format | The native XML modeling format. [src/user/user_api.cc:85-89]() |
| **URDF** | Unified Robot Description Format | External format supported via translation. [src/user/user_api.cc:85-89]() |
| **CSR** | Compressed Sparse Row | Format used for sparse matrices (M, B, C, D). [doc/includes/references.h:1-131]() |
| **GJK** | Gilbert-Johnson-Keerthi | Algorithm used for narrow-phase collision detection. [src/user/user_objects.h:1-185]() |
| **PGS** | Projected Gauss-Seidel | A type of constraint solver. [include/mujoco/mjmodel.h:1-690]() |
| **MJX** | MuJoCo JAX | The JAX-accelerated implementation of MuJoCo. [include/mujoco/mujoco.h:1-2182]() |
| **VFS** | Virtual File System | Memory-based file management. [include/mujoco/mujoco.h:79-108]() |

Sources: [src/user/user_api.cc:85-89](), [include/mujoco/mujoco.h:79-108](), [doc/includes/references.h:1-131]()