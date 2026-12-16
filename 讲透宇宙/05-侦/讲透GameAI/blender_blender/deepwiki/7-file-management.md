<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 7 File Management · fetched 2026-11-12 -->

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/doxygen/Doxyfile
- doc/python_api/sphinx_changelog_gen.py
- scripts/addons_core/ui_translate/settings.py
- scripts/addons_core/ui_translate/update_ui.py
- scripts/modules/_animsys_refactor.py
- scripts/modules/_bl_console_utils/__init__.py
- scripts/modules/_bl_console_utils/autocomplete/__init__.py
- source/blender/blenkernel/BKE_volume_grid_process.hh
- source/blender/blenkernel/intern/attribute_storage.cc
- source/blender/blenkernel/intern/curves.cc
- source/blender/blenkernel/intern/pointcloud.cc
- source/blender/blenkernel/intern/volume_grid.cc
- source/blender/blenloader/BLO_read_write.hh
- source/blender/blenloader/CMakeLists.txt
- source/blender/blenloader/intern/readfile.cc
- source/blender/blenloader/intern/readfile.hh
- source/blender/blenloader/intern/versioning_504.cc
- source/blender/blenloader/intern/versioning_xxx_template.cc
- source/blender/blenloader/intern/writefile.cc
- source/blender/nodes/geometry/nodes/node_geo_grid_deactivate_voxels.cc
- tests/files/modeling/geometry_nodes/volume/deactivate_voxels.blend
- tests/files/modeling/geometry_nodes/volume/grid_deactivate_voxels.blend
- tools/check_source/static_check_cppcheck.py
- tools/utils_maintenance/code_clean.py

</details>



## Purpose and Scope

This page provides a high-level overview of Blender's file management system, which handles reading and writing `.blend` files, the primary file format for storing Blender data. The system encompasses file format structure, serialization/deserialization pipelines, versioning for backward compatibility, and an optimized memory-based undo system.

This is a parent page. For detailed technical information, refer to the following child pages:
- [Blend File I/O and Versioning](#7.1) — Document the blend file format (`BHead` blocks), reading/writing pipelines, the `SDNA`/`makesdna` system, and versioning for backward compatibility.
- [Data-Block and ID System](#7.2) — Explain the `ID` data-block system (`Main` database, `lib_id`, `lib_override`), linking/appending, and the library override mechanism.

Sources: [source/blender/blenloader/intern/readfile.cc:1-122](), [source/blender/blenloader/intern/writefile.cc:1-60]()

## .blend File Format Structure

The `.blend` file format uses an IFF-style (Interchange File Format) structure, consisting of a header followed by data blocks. Each block has a header (`BHead`) that describes the layout and size of the data that follows [source/blender/blenloader/intern/writefile.cc:13-23]().

### File Header Format

Blender supports two header formats:
- **Historic Format (pre-5.0)**: Fixed 12-byte length beginning with `BLENDER_V100` [source/blender/blenloader/intern/writefile.cc:17-19]().
- **Current Format (5.0+)**: Variable-length header beginning with `BLENDER17-01v0500` [source/blender/blenloader/intern/writefile.cc:20-21]().

### Block Structure Mapping

```mermaid
graph TD
    FileHeader["BlendFileHeader<br/>source/blender/blenloader/intern/writefile.cc"] --> BHeadStruct["BHead<br/>source/blender/blenloader/BLO_core_bhead.hh"]
    BHeadStruct --> CodeField["bhead.code<br/>Block type identifier"]
    BHeadStruct --> LenField["bhead.len<br/>Data size in bytes"]
    BHeadStruct --> OldField["bhead.old<br/>Original address"]
    BHeadStruct --> SDNAField["bhead.SDNAnr<br/>Struct index in DNA"]
```
Sources: [source/blender/blenloader/intern/writefile.cc:10-33]()

## File Reading Pipeline

The reading process is managed via the `FileData` context, which tracks `SDNA` information and address mapping for pointer resolution [source/blender/blenloader/intern/readfile.cc:196-198](). Modern geometry types like `Mesh` and `Curves` utilize `AttributeStorage` for efficient attribute loading [source/blender/blenkernel/intern/attribute_storage.cc:148-197]() [source/blender/blenkernel/intern/curves.cc:134-145]().

### Reading Flow Architecture

```mermaid
graph TD
    ReadEntry["BLO_read_from_file()<br/>source/blender/blenloader/intern/readfile.cc"] --> FileDataStruct["FileData<br/>source/blender/blenloader/intern/readfile.hh"]
    FileDataStruct --> ReadSDNA["read_SDNA()<br/>source/blender/blenloader/intern/readfile.cc"]
    ReadSDNA --> ReadStruct["read_struct()<br/>source/blender/blenloader/intern/readfile.cc"]
    ReadStruct --> LinkData["link_direct_data()<br/>source/blender/blenloader/intern/readfile.cc"]
    LinkData --> JoinMains["join_all_Mains()<br/>source/blender/blenloader/intern/readfile.cc"]
```

Sources: [source/blender/blenloader/intern/readfile.cc:129-172](), [source/blender/blenloader/intern/readfile.hh:82-213]()

### Address Translation (`OldNewMap`)

When reading a file, pointers in the serialized data reference old memory addresses. The system translates these to new runtime addresses using maps stored in `FileData` [source/blender/blenloader/intern/readfile.hh:152-162]().
- `datamap`: For regular data blocks [source/blender/blenloader/intern/readfile.hh:152-152]().
- `globmap`: For global/shared data [source/blender/blenloader/intern/readfile.hh:153-153]().
- `libmap`: For library-linked IDs [source/blender/blenloader/intern/readfile.hh:162-162]().

Sources: [source/blender/blenloader/intern/readfile.cc:129-176](), [source/blender/blenloader/intern/readfile.hh:152-162]()

## File Writing Pipeline

The `BlendWriter` struct provides the interface for serializing structs and arrays [source/blender/blenloader/BLO_read_write.hh:132-155](). It abstracts low-level file operations and handles compression, such as ZSTD [source/blender/blenloader/intern/writefile.cc:223-239]().

Sources: [source/blender/blenloader/intern/writefile.cc:39-60](), [source/blender/blenloader/BLO_read_write.hh:89-155]()

## Versioning and Compatibility

Blender's versioning system ensures files from older versions can be read and automatically upgraded to current data structures.

### SDNA (Structure DNA)
The `SDNA` system provides runtime type information that enables reading files created by different Blender versions with differing struct layouts [source/blender/blenloader/intern/writefile.cc:35-38](). It compares the file's `filesdna` with the runtime `memsdna` to handle field offsets and size changes [source/blender/blenloader/intern/readfile.hh:109-110]().

### Versioning Mechanisms
Versioning logic is invoked during the read process to patch data structures (`do_versions`) [source/blender/blenloader/intern/readfile.cc:129-172](). Specialized systems like `CustomData` and `AttributeStorage` also implement data migration for internal attributes [source/blender/blenkernel/intern/attribute_storage.cc:148-197]().

Sources: [source/blender/blenloader/intern/readfile.cc:129-172](), [source/blender/blenloader/intern/readfile.hh:109-121]()

## Implicit Sharing and Undo

To optimize memory usage, especially for undo/redo, Blender uses an **Implicit Sharing** system for large data blocks [source/blender/blenloader/BLO_read_write.hh:41-46](). This is heavily used by the attribute system in `AttributeStorage` [source/blender/blenkernel/intern/attribute_storage.cc:40-70]().

- **Sharing**: When data is unmodified between undo steps, reference counts are incremented instead of duplicating raw memory buffers.
- **Undo Detection**: The `FileData` struct tracks `undo_direction` to choose the correct flag for detecting unchanged data from memfiles [source/blender/blenloader/intern/readfile.hh:92-97]().

Sources: [source/blender/blenloader/intern/readfile.hh:92-97](), [source/blender/blenloader/BLO_read_write.hh:160-166](), [source/blender/blenkernel/intern/attribute_storage.cc:40-93]()

## Data Management and Linking

Blender manages data through the `Main` structure, which acts as the root database for a running context. For details on how data-blocks are referenced, linked from external files, and overridden, see [Data-Block and ID System](#7.2).

Sources: [source/blender/blenloader/intern/readfile.cc:129-176]()

---

