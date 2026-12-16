<!-- source: DeepWiki mcp.deepwiki.com · repo GDRETools/gdsdecomp · page 6 Compatibility Systems · fetched 2026-11-16 -->

# Compatibility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/fake_csharp_script.cpp](compat/fake_csharp_script.cpp)
- [compat/fake_csharp_script.h](compat/fake_csharp_script.h)
- [compat/fake_gdscript.cpp](compat/fake_gdscript.cpp)
- [compat/fake_gdscript.h](compat/fake_gdscript.h)
- [compat/fake_script.cpp](compat/fake_script.cpp)
- [compat/fake_script.h](compat/fake_script.h)
- [compat/resource_compat_binary.cpp](compat/resource_compat_binary.cpp)
- [compat/resource_compat_binary.h](compat/resource_compat_binary.h)
- [compat/resource_compat_text.cpp](compat/resource_compat_text.cpp)
- [compat/resource_compat_text.h](compat/resource_compat_text.h)
- [compat/resource_loader_compat.cpp](compat/resource_loader_compat.cpp)
- [compat/resource_loader_compat.h](compat/resource_loader_compat.h)
- [compat/script_loader.cpp](compat/script_loader.cpp)
- [compat/script_loader.h](compat/script_loader.h)

</details>



The Compatibility Systems in GDRE provide the foundational layer that enables the toolkit to work seamlessly across different versions of the Godot Engine. These systems handle the parsing, writing, and loading of resources and scripts from Godot projects created with engine versions ranging from Godot 2.x through 4.x and modern development builds.

For detailed information about variant data handling, see [Variant Compatibility](#6.1). For script loading and fake script implementations, see [Script Compatibility](#6.2). For encryption and custom decryption logic, see [Encryption and Custom Decryptors](#6.3).

## Architecture Overview

The compatibility systems form a layered architecture that abstracts version differences. The `ResourceCompatLoader` serves as the primary entry point, coordinating between binary parsers, text parsers, and script loaders to reconstruct resources regardless of the original engine version.

**Compatibility System Entity Map**
```mermaid
graph TB
    subgraph "Entry & Coordination"
        RCL["ResourceCompatLoader"]
        RINFO["ResourceInfo"]
    end
    
    subgraph "Format Specific Parsers"
        RLCB["ResourceLoaderCompatBinary"]
        RLCT["ResourceLoaderCompatText"]
        RFGSL["ResourceFormatGDScriptLoader"]
    end
    
    subgraph "Data & Script Objects"
        FS["FakeScript"]
        FGS["FakeGDScript"]
        FCS["FakeCSharpScript"]
        MR["MissingResource"]
    end
    
    RCL -->|identifies| RINFO
    RCL -->|dispatches to| RLCB
    RCL -->|dispatches to| RLCT
    RCL -->|dispatches to| RFGSL
    
    RLCB -->|creates| MR
    RLCT -->|creates| MR
    RFGSL -->|creates| FGS
    RFGSL -->|creates| FCS
    FGS -->|inherits| FS
    FCS -->|inherits| FS
```
Sources: [compat/resource_loader_compat.h:12-80](), [compat/resource_loader_compat.cpp:15-21](), [compat/script_loader.cpp:42-83]()

## Resource Compatibility Loading

The `ResourceCompatLoader` acts as a version-aware replacement for Godot's standard `ResourceLoader`. It maintains a registry of `CompatFormatLoader` and `ResourceCompatConverter` instances to handle cross-version data transformation.

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| **Fake Loading** | Loads resource headers and metadata without full instantiation to save memory during scanning. | [compat/resource_loader_compat.cpp:111-131]() |
| **Real Loading** | Performs full resource reconstruction, including dependency resolution across versions. | [compat/resource_loader_compat.cpp:156-176]() |
| **Format Conversion** | Provides `to_text()` and `to_binary()` utilities to convert resources between formats. | [compat/resource_loader_compat.cpp:255-300]() |
| **Extension Mapping** | Maintains a massive mapping of extensions to internal Godot types (e.g., `.oggstr` to `AudioStreamOGGVorbis`). | [compat/resource_loader_compat.cpp:32-108]() |

Sources: [compat/resource_loader_compat.cpp:1-300](), [compat/resource_loader_compat.h:12-80]()

## Variant and Binary Compatibility

The binary compatibility layer, primarily implemented in `ResourceLoaderCompatBinary`, handles the evolution of Godot's binary serialization format. This includes changes in `Variant` type IDs, `NodePath` encoding, and `real_t` precision (float vs double).

**Binary Resource Parsing Logic**
```mermaid
flowchart TD
    START["RLCB::load()"] --> HEAD["_recognize_file_header_and_decompress"]
    HEAD --> VER["Check FORMAT_VERSION (1-6)"]
    VER --> STR["Load String Map"]
    STR --> EXT["Load External Resources"]
    EXT --> SUB["Parse Internal Sub-resources"]
    
    SUB --> PV["parse_variant()"]
    PV --> TYPE{"Variant Type?"}
    TYPE -->|VARIANT_IMAGE| IP2["ImageParserV2"]
    TYPE -->|VARIANT_OBJECT| OBJ["Handle Internal/External Ref"]
    TYPE -->|DEFAULT| VDC["VariantDecoderCompat"]
```
Sources: [compat/resource_compat_binary.cpp:188-300](), [compat/resource_compat_binary.h:43-145]()

## Script Compatibility System

The script compatibility system allows GDRE to treat scripts as data objects. Instead of executing code, it uses `FakeScript` and its derivatives to store decompiled source, property states, and inheritance information.

- **`FakeScript`**: Base class providing a `Script` interface that records property changes without a live VM [compat/fake_script.h:13-116]().
- **`FakeGDScript`**: Specifically handles GDScript bytecode and source, integrating with `GDScriptDecomp` for version-specific decompilation [compat/fake_gdscript.cpp:143-190]().
- **`FakeCSharpScript`**: Interfaces with the `GodotMonoDecompWrapper` to provide metadata for .NET assemblies [compat/fake_csharp_script.cpp:32-59]().
- **`MissingResource`**: A fallback placeholder used when a specific resource class cannot be instantiated, preserving its properties for export [compat/resource_loader_compat.h:130-150]().

Sources: [compat/fake_script.cpp:1-176](), [compat/fake_gdscript.cpp:1-190](), [compat/script_loader.cpp:12-83]()

## Encryption and Decryption

GDRE includes a specialized encryption handling system to deal with protected PCK files and encrypted scripts (`.gde`). This system supports standard AES-256-CBC as well as custom decryption hooks for non-standard engine forks.

- **`AESContextGDRE`**: Extended AES implementation for engine-specific padding and chaining.
- **Custom Decryptors**: An API allowing users to provide script-based or DLL-based decryption logic for obfuscated projects.

For implementation details, see [Encryption and Custom Decryptors](#6.3).

Sources: [compat/fake_gdscript.cpp:52-55](), [compat/resource_compat_binary.cpp:37-51]()

---

