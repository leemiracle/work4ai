<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · extra page Blender Format Support · fetched 2026-11-12 -->

# 4.4.4 Blender Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/Blender/BlenderLoader.cpp
- code/AssetLib/Blender/BlenderLoader.h
- code/AssetLib/Blender/BlenderModifier.cpp
- code/AssetLib/Blender/BlenderScene.cpp
- code/AssetLib/Blender/BlenderScene.h
- code/AssetLib/Blender/BlenderSceneGen.h
- code/AssetLib/X/XFileImporter.h
- code/AssetLib/X/XFileParser.cpp
- code/AssetLib/X/XFileParser.h
- code/AssetLib/XGL/XGLLoader.cpp
- code/AssetLib/XGL/XGLLoader.h
- code/Common/Compression.cpp
- code/Common/Compression.h
- scripts/BlenderImporter/BlenderScene.cpp.template
- scripts/BlenderImporter/BlenderSceneGen.h.template
- scripts/BlenderImporter/genblenddna.py
- test/models/BLEND/AreaLight_269.blend
- test/models/BLEND/BlenderDefault_276.blend
- test/models/BLEND/BlenderMaterial_269.blend
- test/models/BLEND/box.blend
- test/models/BLEND/subdivision_test_277.blend
- test/models/BLEND/test_279.blend
- test/models/FBX/spider.fbx
- test/models/glTF2/2CylinderEngine-glTF-Binary/2CylinderEngine.glb
- test/unit/utBlendImportAreaLight.cpp
- test/unit/utBlenderImportExport.cpp
- test/unit/utBlenderIntermediate.cpp
- test/unit/utBlenderWork.cpp

</details>



This section describes the detailed implementation of Blender .blend file format support in Assimp. The Blender importer handles the complex Blender DNA structure, parses .blend file data blocks, converts them into Assimp's intermediate `Scene` structures, applies modifiers and tessellation, and finally generates the final `aiScene`. The support includes sophisticated automatic code generation for reading Blender DNA and mapping to internal structures.

---

## Purpose and Scope

Assimp's Blender importer targets robust support for the native binary `.blend` file format used by Blender 3D software. It fully parses the Blender DNA schemas embedded in .blend files and translates the Blender-specific data structures into Assimp's `aiScene` format.

Key focus areas include:

- **DNA parsing**: Reading Blender file DNA metadata (structure definitions packed inside the file), allowing Assimp to interpret binary data blocks correctly.
- **BlenderScene generated structures**: Machine-generated C++ structures that accurately represent Blender scene objects, enabling convenient data extraction.
- **Modifiers system**: Processing Blender's mesh-modifiers (e.g., subdivision, mirror, lattice) to generate the resulting mesh data.
- **Tessellation and mesh construction**: Building valid geometry from Blender's mesh data, including UV layers, normals, and topology corrections.
- **Generated code scripts**: Python scripts in `scripts/BlenderImporter/genblenddna.py` generate the Blender DNA bindings and structure converters from the `.blend` DNA definitions for extensibility and maintainability.

---

## Overview of Blender Importer Implementation

### `BlenderImporter` class

The primary importer class is `BlenderImporter`, defined and implemented in `code/AssetLib/Blender/BlenderLoader.cpp` [code/AssetLib/Blender/BlenderLoader.cpp:42-159](). It derives from Assimp's `BaseImporter`.

Key responsibilities and workflow:

- **Format detection**: `CanRead()` inspects the file header for Blender-specific magic tokens (`"BLENDER"`) with careful checks for compression [code/AssetLib/Blender/BlenderLoader.cpp:114-117]().
- **Reading file**: `InternReadFile()` opens the Blender file (compressed `.blend` files handled transparently via zlib), reads the file header to determine version, endianness, and pointer size (32/64-bit) [code/AssetLib/Blender/BlenderLoader.cpp:133-159]().
- **Parsing the file**:
  - Calls `ParseBlendFile()` which reads the file blocks and locates the vital DNA1 block containing Blender DNA definitions [code/AssetLib/Blender/BlenderLoader.cpp:161-192]().
  - Uses `DNAParser` to parse Blender DNA schemas embedded inside the file.
- **Scene extraction and conversion**:
  - Calls `ExtractScene()` to organize all parsed file blocks into an intermediate `Scene` object.
  - Calls `ConvertBlendFile()` to translate the intermediate scene into Assimp's `aiScene` format.
  
This multi-step approach decouples low-level data parsing from high-level scene construction.

---

### Blender DNA and Data Blocks

Blender's file format stores its data as a set of "file blocks" each corresponding to an instance of a Blender data structure. A DNA block defines the exact structure layout, names, and sizes, which allows for parsing arbitrary Blender versions.

- **DNAParser**: Parses the DNA1 block to decode all structure definitions.
- **FileDatabase**: Holds all parsed file blocks and metadata (endianness, pointer size).
- **SectionParser**: Sequentially reads blocks from the file stream.

The DNA layout drives the dynamic reading of each file block into the machine-generated BlenderScene structures.

---

### BlenderScene Intermediate Representation

The `BlenderScene` subsystem provides C++ structures mirroring Blender runtime data, generated automatically from BlenderScene.h using the Python script `scripts/BlenderImporter/genblenddna.py`. These structures include common Blender scene elements such as `Object`, `Group`, `Collection`, `MTex` (texture mapping), `MVert` (mesh vertices), `MEdge`, `MLoop`, etc.

- **Generated code**: `BlenderSceneGen.h` and `BlenderScene.cpp` contain binding and conversion routines supporting runtime parsing of Blender DNA blocks to these structures [code/AssetLib/Blender/BlenderScene.cpp]() and [code/AssetLib/Blender/BlenderScene.h]() via machine-generated converters.
- **Reading fields**: The `Convert<>` template specialization functions read fields from the binary buffer according to DNA and populate C++ structure members with error policies for missing fields.

This mechanism abstracts Blender version mismatches by converting any Blender DNA version to a common internal representation.

---

### Modifiers and Tessellation

After the raw Blender scene data is loaded, mesh data is often incomplete or only in base form, since Blender stores modifier stacks for non-destructive mesh changes (e.g., subdivision surface, mirror, lattice).

- The `BlenderModifier` system (located in `code/AssetLib/Blender/BlenderModifier.cpp`) is used to:
  - Apply modifiers to base mesh data.
  - Tessellate or subdivide meshes as needed.
  - Generate the final triangular mesh geometry.
- `BlenderModifierShowcase` caches modifier objects to efficiently reuse applied modifiers.
  
These operations ensure the final loaded mesh in `aiScene` matches the visual Blender output.

---

## Data Flow and Key Classes

```mermaid
flowchart TD
    A[Input .blend File] -->|Open/Read| B[BlenderImporter]
    B --> C[ParseMagicToken]:::process --> D[Compression Support (gzip)]
    D --> E[SectionParser: Read File Blocks]
    E --> F[DNAParser: Parse DNA1 block (Structures Definitions)]
    F --> G[FileDatabase: Store Blocks & Metadata]
    G --> H[Scene: Intermediate Blender Scene]
    H --> I[BlenderModifier: Apply Modifiers & Tessellation]
    I --> J[ConvertBlendFile: to aiScene]
    J --> K[aiScene: Assimp Output Scene]

    classDef process fill:none,stroke-width:1px,stroke-dasharray: 3 3;
```

**Explanation**:

- The importer opens and reads the Blender file, decompressing if necessary.
- The `SectionParser` reads all file blocks, identifying one containing Blender DNA (`DNA1`).
- The `DNAParser` parses Blender's structure definitions, enabling reading raw data blocks into memory.
- The `FileDatabase` stores all blocks and parsing metadata.
- The parsed data is converted to an intermediate representation known as `Scene` (BlenderScene).
- Mesh modifiers are processed to apply all Blender mesh changes.
- Finally, the processed data is converted into an `aiScene` which is the standard Assimp data model for meshes, materials, animations, cameras, etc.

Sources: [code/AssetLib/Blender/BlenderLoader.cpp:115-193](), [code/AssetLib/Blender/BlenderScene.cpp:41-172]()

---

## Key Functions and Classes

| Class / Function         | File & Lines           | Description |
|-------------------------|-----------------------|-------------|
| `BlenderImporter`       | `BlenderLoader.cpp:100-159` | Core Blender importer class implementing Assimp `BaseImporter` interface, manages file reading and scene extraction. |
| `ParseBlendFile`        | `BlenderLoader.cpp:161-192` | Reads Blender file blocks, parses DNA data, and populates `FileDatabase`. |
| `DNAParser`             | Used by `BlenderImporter` for reading Blender DNA1 block to understand the file's data structures. ([BlenderLoader.cpp:165-181]) | Parses DNA1 block embedded in .blend files to define structure layouts. |
| `ExtractScene`           | `BlenderLoader.cpp:194-195` (and onwards) | Organizes file blocks into intermediate Blender `Scene` structure. |
| `ConvertBlendFile`       | `BlenderLoader.cpp` (calls not fully shown) | Converts Blender intermediate scene into Assimp `aiScene`. |
| `BlenderScene` structs   | `BlenderScene.h` & `BlenderScene.cpp` | Machine-generated C++ structures that represent Blender objects and data blocks. |
| `genblenddna.py` script  | `scripts/BlenderImporter/genblenddna.py` | Python code generator that parses `BlenderScene.h` and generates converters and bindings for DNA parsing. |
| `BlenderModifier`        | `BlenderModifier.cpp` | Supports applying modifiers such as subdivision, mirror, and lattice to blender meshes after initial import. |

---

### `BlenderImporter` Detailed Workflow

```mermaid
sequenceDiagram
    participant User as User API (Assimp Importer)
    participant BlenderImp as BlenderImporter
    participant FileDB as FileDatabase
    participant DNA as DNAParser
    participant SceneInter as Scene (Blender intermediate)
    participant Modifiers as BlenderModifier
    participant AssimpScene as aiScene

    User->>BlenderImp: Call ReadFile(.blend)
    BlenderImp->>BlenderImp: CanRead() checks magic token "BLENDER"
    BlenderImp->>FileDB: ParseBlendFile() read DNA and blocks
    FileDB->>DNA: Parse DNA1 block
    DNA-->>FileDB: DNA parsed metadata
    FileDB-->>BlenderImp: File blocks stored and sorted
    BlenderImp->>SceneInter: ExtractScene() from FileDatabase
    SceneInter-->>BlenderImp: Intermediate scene created
    BlenderImp->>Modifiers: Apply modifiers and tessellation
    Modifiers-->>BlenderImp: Processed mesh data
    BlenderImp->>AssimpScene: ConvertBlendFile()
    AssimpScene-->>User: Final aiScene returned
```

This describes the stepwise processing from file input to final aiScene assembly.

Sources: [code/AssetLib/Blender/BlenderLoader.cpp:115-159,162-195](), [scripts/BlenderImporter/genblenddna.py]() 

---

## Blender DNA Parsing and Generated Code Scripts

Blender DNA is a mechanism to encode Blender's internal data structures in the `.blend` file itself, making the binary file self-describing.

- The DNA1 block in a .blend file contains structure names, field names, type information, and size information to allow robust version-independent parsing.
- Assimp's importer uses a **generic DNA parser** (`DNAParser` in BlenderLoader.cpp) to read this data and know how to interpret each file block.
- The **generated structures and converters** for these data blocks are created from the `BlenderScene.h` header by a Python generator script `genblenddna.py` located in `scripts/BlenderImporter/genblenddna.py`.

### `genblenddna.py`

- This script scans `BlenderScene.h`, which includes simplified Blender structures and layout information.
- It generates two files:
  - `BlenderSceneGen.h` – declarations of converters and allocators for Blender structures.
  - `BlenderScene.cpp` – implementations of conversion from binary data to C++ structures, obeying the DNA.
- It supports handling recursive linked lists and weak/strong pointers carefully.
- The generated code is included by `BlenderScene.cpp` and is used at runtime to read Blender file blocks [scripts/BlenderImporter/genblenddna.py]().

---

## Intermediate Structures: BlenderScene

Assimp includes a detailed C++ representation of Blender data structures as they appear in a `.blend`:

- These structures are defined in `BlenderScene.h` and `BlenderScene.cpp` (generated).
- Examples include `Object`, `Group`, `Collection`, mesh vertex structures (`MVert`), edges (`MEdge`), loops (`MLoop`), UV maps (`MLoopUV`), materials, and textures (`MTex`).
- Each structure has specialized `Convert<>` template functions to read fields with error policies (`ErrorPolicy_Fail`, `ErrorPolicy_Warn`, `ErrorPolicy_Igno`) ensuring robustness in case of missing data or versions mismatches.
- For instance, the `Object` structure's conversion reads identifiers, transformation matrices (`obmat`), pointers to parent objects, and modifiers [code/AssetLib/Blender/BlenderScene.cpp:55-81]().

This intermediate `BlenderScene` allows isolated manipulation and extension of Blender data before producing the final `aiScene`.

---

## Modifiers and Mesh Processing

- Modifier handling is implemented in `BlenderModifier.cpp` (not fully shown here).
- Modifiers are stacked computational changes like subdivision surfaces, mirror modifiers, etc.
- After raw mesh parsing, these modifiers are applied sequentially to generate the final editable mesh.
- Modifier caching is used (`BlenderModifierShowcase`) for performance.
- Tessellation (into triangles compatible with `aiMesh`) happens after modifiers are resolved.
- This system provides an accurate mesh geometry as displayed within Blender.

---

## Testing and Validation

- Assimp includes unit tests for Blender import correctness in `test/unit/utBlenderImportExport.cpp`.
- Tests load various `.blend` files with different Blender versions (2.48 through 2.93 and compressed blends).
- Tests verify basic scene integrity, mesh vertex and face counts, and material assignments [test/unit/utBlenderImportExport.cpp:40-166]().

---

## Summary Diagram: Natural Language to Code Entities

```mermaid
graph TD
    Start["Blender File (.blend)"] -->|"Read magic token"| CanRead[BlenderImporter::CanRead()]
    CanRead -->|File Open| InternReadFile[BlenderImporter::InternReadFile()]
    InternReadFile --> ParseBlendFile[BlenderImporter::ParseBlendFile()]
    ParseBlendFile --> DNAParser[DNAParser (parse DNA1 block)]
    DNAParser --> FileDatabase["FileDatabase (entries + reader)"]
    FileDatabase --> ExtractScene[BlenderImporter::ExtractScene()]
    ExtractScene --> Scene["BlenderScene intermediate structs (generated)"]
    Scene --> Modifiers["BlenderModifier system"]
    Modifiers --> ConvertBlendFile[BlenderImporter::ConvertBlendFile()]
    ConvertBlendFile --> aiSceneOutput["aiScene (Assimp native)"]

    Start -.->|Script| genblenddna[Python Script: genblenddna.py]
    genblenddna --> BlenderSceneGen["BlenderSceneGen.h / BlenderScene.cpp"]
    BlenderSceneGen --> Scene
    genblenddna -.-> BlenderSceneHeader[BlenderScene.h]

    style CanRead fill:#eee,stroke:#aaa,stroke-width:1px
    style InternReadFile fill:#eee,stroke:#aaa,stroke-width:1px
    style ParseBlendFile fill:#eee,stroke:#aaa,stroke-width:1px
    style DNAParser fill:#eee,stroke:#aaa,stroke-width:1px
    style FileDatabase fill:#eee,stroke:#aaa,stroke-width:1px
    style ExtractScene fill:#eee,stroke:#aaa,stroke-width:1px
    style Scene fill:#eee,stroke:#aaa,stroke-width:1px
    style Modifiers fill:#eee,stroke:#aaa,stroke-width:1px
    style ConvertBlendFile fill:#eee,stroke:#aaa,stroke-width:1px
    style aiSceneOutput fill:#eee,stroke:#aaa,stroke-width:1px
    style genblenddna fill:#ddd,stroke:#ccc,stroke-width:1px,stroke-dasharray: 2 2
    style BlenderSceneGen fill:#ddd,stroke:#ccc,stroke-width:1px,stroke-dasharray: 2 2
    style BlenderSceneHeader fill:#ddd,stroke:#ccc,stroke-width:1px,stroke-dasharray: 2 2
```

---

## References

- `code/AssetLib/Blender/BlenderLoader.cpp` lines 42-195
- `code/AssetLib/Blender/BlenderScene.cpp` lines 41-172
- `code/AssetLib/Blender/BlenderScene.h` lines 40-203
- `scripts/BlenderImporter/genblenddna.py`
- `test/unit/utBlenderImportExport.cpp` lines 40-166

---

This concludes the detailed technical overview of Blender format support in Assimp, detailing the intricate handling of Blender's binary file internals via DNA parsing, generated code mapping, data flow through intermediate representations, modifier application, and final scene conversion.

---

