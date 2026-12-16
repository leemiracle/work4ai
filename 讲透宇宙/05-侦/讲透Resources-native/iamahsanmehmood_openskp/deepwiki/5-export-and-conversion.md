<!-- source: DeepWiki mcp.deepwiki.com · repo iamahsanmehmood/openskp · page 5 Export and Conversion · fetched 2026-11-16 -->

# Export and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dotnet/OpenSkp/InstancedGlb.cs](packages/dotnet/OpenSkp/InstancedGlb.cs)
- [packages/python/src/openskp/_curves.py](packages/python/src/openskp/_curves.py)
- [packages/python/src/openskp/export/glb.py](packages/python/src/openskp/export/glb.py)
- [packages/python/src/openskp/export/instanced_glb.py](packages/python/src/openskp/export/instanced_glb.py)
- [packages/python/src/openskp/export/json_export.py](packages/python/src/openskp/export/json_export.py)
- [packages/python/tests/test_instanced_scene.py](packages/python/tests/test_instanced_scene.py)
- [packages/typescript/tests/json-export.test.ts](packages/typescript/tests/json-export.test.ts)

</details>



The export subsystem in OpenSKP transforms parsed SketchUp models (`SkpModel`) and baked scenes into standard 3D graphics, CAD, BIM, and data interchange formats. It acts as the bridge between internal binary/TLV structures and external industry standards, maintaining cross-language parity across Python, TypeScript, .NET, C++, and Rust [packages/python/src/openskp/export/glb.py:1-29]().

```mermaid
graph TD
    A["SkpFile"] --> B["SkpModel"]
    B --> C["Scene / InstancedScene"]
    C --> D["glb.py / instanced_glb.py"]
    C --> E["json_export.py"]
    C --> F["BIM / CAD Exporters"]
    D --> G["Output .glb"]
    E --> H["Output .json"]
    F --> I["Output .ifc / .obj / .stl"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [packages/python/src/openskp/export/glb.py:1-29](), [packages/python/src/openskp/export/json_export.py:1-32]()*

---

## 5.1. glTF/GLB Export

The glTF 2.0 export pipeline supports both baked [packages/python/src/openskp/export/glb.py:1-29]() and instanced binary GLB generation [packages/python/src/openskp/export/instanced_glb.py:1-26](). By building directly on top of shared scene representation layers like `build_scene()` and `build_instanced_scene()`, the exporters guarantee consistent material handling, PBR factors, and coordinate system conventions without redundant geometric processing. Textures can optionally be embedded using image decoding runtimes (such as Pillow in Python) [packages/python/src/openskp/export/glb.py:45-59]().

For details, see [glTF/GLB Export](#5.1).

```mermaid
graph TD
    SubScene["build_scene()"] --> GlbPy["export/glb.py"]
    SubInst["build_instanced_scene()"] --> InstGlbPy["export/instanced_glb.py"]
    InstGlbPy --> Trimesh["trimesh.Scene"]
    GlbPy --> Trimesh
    Trimesh --> TargetGLB["Binary .glb File"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [packages/python/src/openskp/export/glb.py:1-29](), [packages/python/src/openskp/export/instanced_glb.py:1-26]() *

---

## 5.2. Mesh and CAD Exporters (OBJ, STL, PLY, DXF)

OpenSKP provides lightweight exporters for traditional mesh and CAD formats. These handle vertex deduplication, polygon triangulation, normal generation, and unit conversions (such as converting internal metric or inch representations to millimetres or metres depending on format specifications). Material color assignments and texture coordinates are translated where the target format permits.

For details, see [Mesh and CAD Exporters (OBJ, STL, PLY, DXF)](#5.2).

---

## 5.3. BIM Export: IFC4 and Fragments

For Building Information Modeling (BIM) workflows, OpenSKP converts SketchUp hierarchies into IFC4 STEP files and ThatOpen Fragments (`.frag`) structures via FlatBuffers. This maps SketchUp components, layers, and attribute dictionaries to valid IFC entities (e.g., `IfcProduct`, `IfcBuildingElementProxy`) and preserves instance trees for spatial coordination.

For details, see [BIM Export: IFC4 and Fragments](#5.3).

---

## 5.4. JSON Export and Code Generation

The JSON export subsystem serializes the complete parsed model structure—including definitions, vertex/edge/face arrays, layers, materials, and optional resolved scene hierarchies—into a canonical, cross-language JSON schema [packages/python/src/openskp/export/json_export.py:1-32](). Additionally, it supports code generation routines (`to_python_code`, `ToCSharpCode`) to emit reproducible procedural build scripts from existing models.

For details, see [JSON Export and Code Generation](#5.4).

```mermaid
graph TD
    Model["SkpModel"] --> JsonExp["json_export.py to_dict()"]
    Scene["Scene / InstanceNode"] --> JsonExp
    JsonExp --> CanonicalJSON["Canonical JSON Schema"]
    Model --> Codegen["Transcript Generators"]
    Codegen --> PythonCode["to_python_code()"]
    Codegen --> CSharpCode["ToCSharpCode()"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [packages/python/src/openskp/export/json_export.py:1-135]() *

---

