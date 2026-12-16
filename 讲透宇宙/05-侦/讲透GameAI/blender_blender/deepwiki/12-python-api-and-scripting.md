<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 12 Python API and Scripting · fetched 2026-11-12 -->

# Python API and Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/blenlib/intern/mesh_boolean.cc
- source/blender/imbuf/movie/CMakeLists.txt
- source/blender/makesrna/RNA_access.hh
- source/blender/makesrna/RNA_define.hh
- source/blender/makesrna/RNA_path.hh
- source/blender/makesrna/RNA_types.hh
- source/blender/makesrna/intern/CMakeLists.txt
- source/blender/makesrna/intern/makesrna.cc
- source/blender/makesrna/intern/rna_access.cc
- source/blender/makesrna/intern/rna_define.cc
- source/blender/makesrna/intern/rna_internal_types.hh
- source/blender/makesrna/intern/rna_path.cc
- source/blender/makesrna/intern/rna_path_test.cc
- source/blender/makesrna/intern/rna_rna.cc
- source/blender/python/intern/bpy_props.cc
- source/blender/python/intern/bpy_rna.cc
- source/blender/python/intern/bpy_rna.hh
- tests/python/bl_pyapi_idprop.py
- tests/python/bl_pyapi_prop.py
- tests/python/bl_pyapi_prop_array.py

</details>



Blender offers comprehensive Python integration, allowing users and developers to automate tasks, build custom tools, and extend core features. The Python API bridges user scripts with Blender's underlying data structures via the RNA (Runtime New API) system, and provides specialized high-performance modules for mathematics, mesh manipulation, and GPU operations [source/blender/python/intern/bpy_rna.cc:8-13]().

This page provides a high-level overview of Blender's Python architecture. Child pages cover the technical details of individual subsystems.

---

## RNA System and bpy

The `bpy` module serves as the primary bridge between Python scripts and Blender's internal data structures [source/blender/python/intern/bpy_rna.cc:8-13](). At its core, the RNA system maps C structs and properties into runtime descriptors represented by `StructRNA` and `PropertyRNA` [source/blender/makesrna/intern/rna_access.cc:90-108](). In Python, these are exposed through wrapper types such as `BPy_StructRNA` and `BPy_PropertyRNA` [source/blender/python/intern/bpy_rna.cc:11-13]().

Through `bpy`, scripts can access the active scene context (`bContext`), evaluate animation paths, register custom operators or panels, and define custom properties using `bpy.props` [source/blender/python/intern/bpy_props.cc:8-11](). The RNA system is initialized at startup via `RNA_init`, which builds global hash maps of all available public structures [source/blender/makesrna/intern/rna_access.cc:88-108]().

For details, see [RNA System and bpy](#12.1).

Title: RNA-to-Python Bridge Architecture
```mermaid
graph TD
    subgraph "C++ Core"
        DNA["DNA Data Structures (DNA_*.h)"]
        RNA_System["RNA System (RNA_access.cc)"]
        Context["Context Management (BKE_context.hh)"]
        DNA --- RNA_System
    end

    subgraph "Python Integration Layer"
        BPy_Struct["BPy_StructRNA (bpy_rna.cc)"]
        BPy_Prop["BPy_PropertyRNA (bpy_rna.cc)"]
        BPy_Props["bpy.props Module (bpy_props.cc)"]
        RNA_Init["RNA_init() (rna_access.cc)"]
    end

    subgraph "Python Scripting Space"
        Python_API["bpy.data / bpy.context / bpy.ops"]
    end

    RNA_System -- "Registers StructRNA" --> BPy_Struct
    RNA_System -- "Registers PropertyRNA" --> BPy_Prop
    Context -- "Exposed via" --> Python_API
    BPy_Struct -- "Wraps PointerRNA" --> Python_API
    BPy_Props -- "Defines Custom Properties" --> BPy_Struct
    RNA_Init -- "Populates structs_map" --> RNA_System
```
Sources: [source/blender/python/intern/bpy_rna.cc:8-13](), [source/blender/makesrna/intern/rna_access.cc:88-108](), [source/blender/python/intern/bpy_props.cc:8-11]()

---

## Python Modules and Add-ons

In addition to core data access via `bpy`, Blender bundles several specialized Python modules implemented in C++ for maximum performance during numerical and geometric operations [source/blender/python/intern/bpy_rna.cc:81-83](). 

Key modules include:
* **`mathutils`**: High-performance vector, matrix, quaternion, and euler arithmetic operations [source/blender/python/mathutils/mathutils.hh:1-10]().
* **`bmesh`**: Low-level topological mesh editing kernel exposing vertices, edges, and faces to Python scripts [source/blender/python/bmesh/bmesh_py_api.hh:1-10]().
* **`gpu`**: Direct access to Blender's GPU drawing abstraction, shader compilation, and buffer management [source/blender/python/gpu/gpu_py_api.hh:1-10]().

Add-ons and extensions are integrated using package management utilities (`bl_pkg`) that handle registration, dependencies, and user preferences.

For details, see [Python Modules and Add-ons](#12.2).

Title: Python Extension Modules to C++ Subsystems
```mermaid
graph TD
    subgraph "C++ Backend Engines"
        MathLib["BLI Math Subsystem (BLI_math_base_c.hh)"]
        BMeshKernel["BMesh Editing Kernel (bmesh.hh)"]
        GPUBackend["GPU Abstraction Layer (gpu_py_api.hh)"]
    end

    subgraph "Python Module Space"
        MathUtils["mathutils Module (mathutils.hh)"]
        BMeshPy["bmesh Module (bmesh_py_api.hh)"]
        GPUPy["gpu Module (gpu_py_api.hh)"]
    end

    subgraph "Python User Script"
        Script["User Add-on / Script"]
    end

    MathLib -- "Accelerates" --> MathUtils
    BMeshKernel -- "Exposes API" --> BMeshPy
    GPUBackend -- "Wraps context" --> GPUPy
    MathUtils --> Script
    BMeshPy --> Script
    GPUPy --> Script
```
Sources: [source/blender/python/intern/bpy_rna.cc:81-83](), [source/blender/python/mathutils/mathutils.hh:1-10](), [source/blender/python/bmesh/bmesh_py_api.hh:1-10](), [source/blender/python/gpu/gpu_py_api.hh:1-10]()

---

## Documentation and Code Generation

Blender's Python API definitions and associated documentation are largely maintained and verified via automated build tools. The `makesrna` utility parses structural C++ definitions during the build process to generate the necessary registration code and header files (such as `rna_prototypes_gen.hh`) [source/blender/makesrna/intern/CMakeLists.txt:147-155]() [source/blender/makesrna/intern/makesrna.cc:1-10](). This guarantees complete synchronization between internal C data types and the attributes exposed in `bpy.types`.

| Module / Tool | Purpose | Primary Code Entity / File |
| :--- | :--- | :--- |
| `makesrna` | Code generator for RNA types | `source/blender/makesrna/intern/makesrna.cc` [source/blender/makesrna/intern/makesrna.cc:1-10]() |
| `bpy.rna` | Runtime Python-to-RNA bridge | `source/blender/python/intern/bpy_rna.cc` [source/blender/python/intern/bpy_rna.cc:8-13]() |
| `bpy.props` | Custom property definitions | `source/blender/python/intern/bpy_props.cc` [source/blender/python/intern/bpy_props.cc:8-11]() |
| `mathutils` | Matrix and vector math types | `source/blender/python/mathutils/mathutils.hh` [source/blender/python/mathutils/mathutils.hh:1-10]() |

Sources: [source/blender/makesrna/intern/makesrna.cc:1-10](), [source/blender/makesrna/intern/CMakeLists.txt:147-155](), [source/blender/python/intern/bpy_rna.cc:8-13](), [source/blender/python/intern/bpy_props.cc:8-11](), [source/blender/python/mathutils/mathutils.hh:1-10]()

---

