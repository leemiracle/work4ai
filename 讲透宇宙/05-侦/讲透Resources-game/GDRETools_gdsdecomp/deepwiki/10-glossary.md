<!-- source: DeepWiki mcp.deepwiki.com · repo GDRETools/gdsdecomp · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecode/bytecode_base.cpp](bytecode/bytecode_base.cpp)
- [bytecode/bytecode_base.h](bytecode/bytecode_base.h)
- [bytecode/bytecode_tester.cpp](bytecode/bytecode_tester.cpp)
- [bytecode/bytecode_tester.h](bytecode/bytecode_tester.h)
- [compat/file_access_encrypted_v3.cpp](compat/file_access_encrypted_v3.cpp)
- [compat/file_access_encrypted_v3.h](compat/file_access_encrypted_v3.h)
- [compat/resource_compat_binary.cpp](compat/resource_compat_binary.cpp)
- [compat/resource_compat_binary.h](compat/resource_compat_binary.h)
- [compat/resource_compat_text.cpp](compat/resource_compat_text.cpp)
- [compat/resource_compat_text.h](compat/resource_compat_text.h)
- [compat/resource_loader_compat.cpp](compat/resource_loader_compat.cpp)
- [compat/resource_loader_compat.h](compat/resource_loader_compat.h)
- [compat/texture_loader_compat.cpp](compat/texture_loader_compat.cpp)
- [compat/texture_loader_compat.h](compat/texture_loader_compat.h)
- [crypto/crypto_core_gdre.cpp](crypto/crypto_core_gdre.cpp)
- [crypto/crypto_core_gdre.h](crypto/crypto_core_gdre.h)
- [crypto/crypto_core_gdre_contexts.cpp](crypto/crypto_core_gdre_contexts.cpp)
- [crypto/crypto_core_gdre_contexts.h](crypto/crypto_core_gdre_contexts.h)
- [crypto/custom_decryptor.cpp](crypto/custom_decryptor.cpp)
- [crypto/custom_decryptor.h](crypto/custom_decryptor.h)
- [crypto/file_access_encrypted_custom.cpp](crypto/file_access_encrypted_custom.cpp)
- [crypto/file_access_encrypted_custom.h](crypto/file_access_encrypted_custom.h)
- [exporters/gdextension_exporter.cpp](exporters/gdextension_exporter.cpp)
- [exporters/obj_exporter.cpp](exporters/obj_exporter.cpp)
- [exporters/obj_exporter.h](exporters/obj_exporter.h)
- [exporters/scene_exporter.cpp](exporters/scene_exporter.cpp)
- [exporters/scene_exporter.h](exporters/scene_exporter.h)
- [exporters/texture_exporter.cpp](exporters/texture_exporter.cpp)
- [exporters/texture_exporter.h](exporters/texture_exporter.h)
- [plugin_manager/asset_library_source.cpp](plugin_manager/asset_library_source.cpp)
- [plugin_manager/asset_library_source.h](plugin_manager/asset_library_source.h)
- [plugin_manager/github_source.cpp](plugin_manager/github_source.cpp)
- [plugin_manager/github_source.h](plugin_manager/github_source.h)
- [plugin_manager/gitlab_source.cpp](plugin_manager/gitlab_source.cpp)
- [plugin_manager/gitlab_source.h](plugin_manager/gitlab_source.h)
- [plugin_manager/plugin_info.cpp](plugin_manager/plugin_info.cpp)
- [plugin_manager/plugin_info.h](plugin_manager/plugin_info.h)
- [plugin_manager/plugin_manager.cpp](plugin_manager/plugin_manager.cpp)
- [plugin_manager/plugin_manager.h](plugin_manager/plugin_manager.h)
- [plugin_manager/plugin_source.cpp](plugin_manager/plugin_source.cpp)
- [plugin_manager/plugin_source.h](plugin_manager/plugin_source.h)
- [prepop_cache.py](prepop_cache.py)
- [register_types.cpp](register_types.cpp)
- [standalone/gdre_main.gd](standalone/gdre_main.gd)
- [standalone/gdre_static_plugin_cache.json](standalone/gdre_static_plugin_cache.json)
- [utility/common.cpp](utility/common.cpp)
- [utility/common.h](utility/common.h)
- [utility/file_access_apk.cpp](utility/file_access_apk.cpp)
- [utility/file_access_apk.h](utility/file_access_apk.h)
- [utility/file_access_gdre.cpp](utility/file_access_gdre.cpp)
- [utility/file_access_gdre.h](utility/file_access_gdre.h)
- [utility/gdre_packed_source.cpp](utility/gdre_packed_source.cpp)
- [utility/gdre_packed_source.h](utility/gdre_packed_source.h)
- [utility/gdre_settings.cpp](utility/gdre_settings.cpp)
- [utility/gdre_settings.h](utility/gdre_settings.h)
- [utility/import_exporter.cpp](utility/import_exporter.cpp)
- [utility/import_exporter.h](utility/import_exporter.h)
- [utility/import_info.cpp](utility/import_info.cpp)
- [utility/import_info.h](utility/import_info.h)
- [utility/macros.h](utility/macros.h)
- [utility/shader_material_converter.cpp](utility/shader_material_converter.cpp)
- [utility/shader_material_converter.h](utility/shader_material_converter.h)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the GDRE toolkit. It is intended to help onboarding engineers navigate the architectural layers that bridge standard Godot Engine concepts with reverse-engineering requirements.

## Core Concepts

### PCK (Packed Data)
The primary archive format used by the Godot Engine to store project assets. GDRE interacts with these via specialized dumper and creator classes.
*   **PckDumper**: Responsible for extracting files from a `.pck` or embedded executable. [register_types.cpp:91]()
*   **PckCreator**: Handles the creation of new PCK files, including support for encryption and watermarking. [standalone/gdre_main.gd:96-106]()

### Import Info (IInfo)
A metadata structure that tracks how a resource was originally imported into the Godot project. This is crucial for reversing the import process (e.g., converting a `.stex` back to a `.png`).
*   **ImportInfo**: The base class for import metadata. [utility/import_info.h:20]()
*   **IInfoType**: An enum defining the metadata version: `MODERN` (Godot 3.x/4.x `.import` files), `V2` (Godot 2.x `tex` metadata), or `DUMMY` (for non-imported assets). [utility/import_info.cpp:213-228]()

### Resource Compatibility (ResourceCompat)
A system designed to load Godot resources across different engine versions, even when the underlying `Variant` or class structures have changed.
*   **ResourceCompatLoader**: A wrapper around the standard loader that handles version detection and compatibility patching. [compat/resource_loader_compat.cpp:15]()
*   **FakeLoad**: A process where a resource is loaded into a `MissingResource` placeholder to extract metadata without requiring the original script or class definitions to be present. [utility/import_exporter.cpp:83]()

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Bytecode Revision** | A specific iteration of the GDScript bytecode format, often tied to a specific engine commit. | [utility/gdre_settings.h:35]() |
| **Remap** | A Godot mechanism where a source path (e.g., `res://icon.png`) is redirected to an imported binary (e.g., `res://.import/icon.png-xyz.stex`). | [utility/import_exporter.cpp:114-120]() |
| **Standalone Mode** | Running GDRE as a separate application rather than as a Godot Editor plugin. | [standalone/gdre_main.gd:1]() |
| **VRAM Compression** | Textures compressed for GPU memory (e.g., S3TC, ETC2). GDRE must decompress these during export. | [exporters/texture_exporter.cpp:1]() |

## System Architecture Diagrams

### From Natural Language to Code: The Export Pipeline
This diagram maps the conceptual process of "Recovering a Project" to the specific classes and methods that handle the data flow.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["'Recover Project'"]
        B["'Decompress Texture'"]
        C["'Reconstruct Scene'"]
    end

    subgraph "Code Entity Space"
        A1["ImportExporter::export_imports()"]
        A2["GDRESettings::load_project()"]
        B1["TextureExporter::export_texture()"]
        B2["ResourceConverterTexture2D"]
        C1["SceneExporter::export_scene()"]
        C2["GLTFDocument"]
    end

    A --> A2
    A2 --> A1
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
```
**Sources:** [utility/import_exporter.cpp:155-165](), [utility/gdre_settings.cpp:190](), [exporters/scene_exporter.cpp:1-15](), [register_types.cpp:137-157]()

### Resource Loading Flow
The following diagram illustrates how `ResourceCompatLoader` intercepts standard Godot loading calls to provide cross-version support.

```mermaid
sequenceDiagram
    participant U as User/CLI
    participant RCL as ResourceCompatLoader
    participant RB as ResourceLoaderCompatBinary
    participant RT as ResourceLoaderCompatText
    participant GS as GDRESettings

    U->>RCL: custom_load(path)
    RCL->>GS: get_ver_major()
    GS-->>RCL: returns 2, 3, or 4
    alt is Binary (.res, .scn)
        RCL->>RB: parse_variant()
        RB-->>RCL: Compatible Variant
    else is Text (.tres, .tscn)
        RCL->>RT: _parse_sub_resource()
        RT-->>RCL: Compatible Object
    end
    RCL-->>U: Ref<Resource>
```
**Sources:** [compat/resource_loader_compat.cpp:1-20](), [compat/resource_compat_binary.cpp:188-200](), [compat/resource_compat_text.cpp:132-151]()

## Abbreviations

*   **FAE**: `FileAccessEncrypted` - The Godot class for handling encrypted file streams. [bytecode/bytecode_base.cpp:98]()
*   **GDE**: `GDScript Encrypted` - A file extension for encrypted GDScript bytecode. [bytecode/bytecode_base.cpp:112]()
*   **OBDB**: `Old Binary Data Base` - A legacy format for resources used in very early Godot versions. [register_types.cpp:113]()
*   **STEX/CTEX**: `StreamTexture` / `CompressedTexture` - Godot 3.x and 4.x imported texture formats, respectively. [utility/gdre_settings.cpp:96-106]()

## Implementation Details

### The Singleton: `GDRESettings`
The `GDRESettings` class acts as the central hub for the application's state, including the currently loaded project's version, encryption keys, and path mappings.
*   **Version Detection**: It uses heuristics (like checking for `.stex` vs `.ctex`) to determine the engine version of a loaded PCK. [utility/gdre_settings.cpp:94-122]()
*   **Path Sanitization**: It handles stripping PII (Personally Identifiable Information) from log paths. [utility/gdre_settings.h:152]()

### The Registry: `register_types.cpp`
This file serves as the initialization point for the C++ module, registering all exporters, loaders, and converters into Godot's `ClassDB`.
*   **Exporters**: Includes `SceneExporter`, `TextureExporter`, and `GDScriptExporter`. [register_types.cpp:146-155]()
*   **Compatibility Loaders**: Includes `ResourceFormatLoaderCompatBinary` and `ResourceFormatLoaderCompatText`. [register_types.cpp:111-112]()

**Sources:** [utility/gdre_settings.cpp:1-200](), [utility/gdre_settings.h:20-100](), [register_types.cpp:1-165]()