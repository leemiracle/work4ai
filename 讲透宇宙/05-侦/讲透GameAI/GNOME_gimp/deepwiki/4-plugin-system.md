<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · page 4 Plugin System · fetched 2026-11-12 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/core/gimp.c
- app/core/gimp.h
- app/pdb/gimpprocedure.c
- app/pdb/gimpprocedure.h
- app/plug-in/gimpinterpreterdb.c
- app/plug-in/gimpplugin.c
- app/widgets/gimpdevicemanager.c
- app/widgets/gimpdevices.c
- data/interpreters/meson.build
- extensions/lua.interp.in
- extensions/meson.build
- libgimp/gimpbatchprocedure.c
- libgimp/gimpexportprocedure.c
- libgimp/gimpexportprocedure.h
- libgimp/gimpfileprocedure.c
- libgimp/gimpfileprocedure.h
- libgimp/gimpimageprocedure.c
- libgimp/gimpimageprocedure.h
- libgimp/gimploadprocedure.c
- libgimp/gimploadprocedure.h
- libgimp/gimppdb-private.h
- libgimp/gimppdb.c
- libgimp/gimppdb.h
- libgimp/gimppdbprocedure.c
- libgimp/gimppdbprocedure.h
- libgimp/gimppixbuf.h
- libgimp/gimpplugin-private.h
- libgimp/gimpplugin.c
- libgimp/gimpplugin.h
- libgimp/gimpprocedure.c
- libgimp/gimpprocedure.h
- libgimp/gimpprocedureconfig-private.h
- libgimp/gimpprocedureconfig.c
- libgimp/gimpthumbnailprocedure.c
- libgimp/gimpthumbnailprocedure.h
- libgimp/gimpvectorloadprocedure.c
- libgimp/tests/libgimp-run-c-test.py
- libgimp/tests/libgimp-run-python-test.py
- libgimp/tests/meson.build
- libgimpbase/gimpwire.c
- libgimpbase/gimpwire.h
- plug-ins/common/file-macpaint.c
- plug-ins/common/file-pvr.c
- plug-ins/common/meson.build
- plug-ins/common/wia.c
- plug-ins/python/meson.build
- plug-ins/python/pygimp.interp.in
- plug-ins/python/pygimp_win.interp
- plug-ins/script-fu/gimp-script-fu-interpreter.interp.in

</details>



This page provides an overview of GIMP's plugin architecture, focusing on the core mechanisms that allow third-party code to extend GIMP's functionality. The plugin system enables developers to add new capabilities such as file format support, filters, tools, and more, without modifying GIMP's core code.

## Overview

GIMP's plugin system is built around the Procedure Database (PDB), which acts as the communication bridge between the core application and plugins. Plugins register procedures with the PDB and can call other registered procedures, enabling a modular architecture that supports extensibility. Plugins in GIMP 3.0 are primarily based on the `GimpPlugIn` and `GimpProcedure` classes.

```mermaid
flowchart TD
    subgraph "GIMP Core Process"
        PM["GimpPlugInManager"]
        PDB["GimpPDB (Procedural Database)"]
        WireCore["GimpWire (Protocol)"]
    end
    
    subgraph "Plugin Process (External)"
        GPL["GimpPlugIn (Subclass)"]
        GProc["GimpProcedure"]
        LibG["libgimp"]
        WirePlug["GimpWire (Protocol)"]
    end
    
    PM <--> PDB
    PM <--> WireCore
    WireCore <-->|"Inter-process Communication (IPC)"| WirePlug
    WirePlug <--> LibG
    LibG <--> GPL
    GPL --> GProc
```

Sources: [libgimp/gimpplugin.c:40-95](), [app/plug-in/gimppluginmanager.h:20-50](), [libgimp/gimpprocedure.c:45-55]()

## Plugin Registration and Lifecycle

Every GIMP plugin is implemented as a subclass of `GimpPlugIn` [libgimp/gimpplugin.c:41-52](). The plugin lifecycle consists of three main modes:

1.  **Query**: Called once after installation or when `pluginrc` is cleared. The plugin returns a list of implemented procedures via `query_procedures()` [libgimp/gimpplugin.c:61-67]().
2.  **Init**: Called at every GIMP startup. Used for procedures that depend on volatile conditions (e.g., hardware presence) via `init_procedures()` [libgimp/gimpplugin.c:68-75]().
3.  **Run**: Called when a procedure is invoked. The plugin creates the specific `GimpProcedure` and executes its `run()` function [libgimp/gimpplugin.c:84-90]().

The `GIMP_MAIN` macro registers the `GType` of the plugin subclass and handles the platform-specific entry point [libgimp/gimpplugin.c:50-57]().

Sources: [libgimp/gimpplugin.c:40-95](), [libgimp/gimpplugin.h:1-50]()

## Procedure Database (PDB)

The PDB is the central registry for all functions available across the GIMP ecosystem. Procedures can be internal (core) or provided by plugins [libgimp/gimpprocedure.c:45-55]().

```mermaid
classDiagram
    class GimpPDB {
        +lookup_procedure(procedure_name) GimpProcedure
        +procedure_exists(procedure_name) gboolean
        +temp_procedure_name() gchar*
    }
    
    class GimpProcedure {
        +name: gchar*
        +proc_type: GimpPDBProcType
        +run(args) GimpValueArray
        +create_config() GimpProcedureConfig
    }
    
    class GimpProcedureConfig {
        +procedure: GimpProcedure
        +load_last() gboolean
        +save_last() gboolean
    }

    GimpPDB "1" --> "*" GimpProcedure : manages
    GimpProcedure "1" --> "0..1" GimpProcedureConfig : creates
```

Sources: [libgimp/gimppdb.c:37-41](), [libgimp/gimppdb.c:166-188](), [libgimp/gimpprocedure.c:67-106](), [libgimp/gimpprocedureconfig.c:30-46]()

## Specialized Plugin Procedures

GIMP 3.0 introduces specialized subclasses of `GimpProcedure` to simplify common plugin tasks by automatically handling standard arguments (like `GimpRunMode`, `GimpImage`, and `GimpDrawable`).

| Class | Purpose | Standard Arguments |
| :--- | :--- | :--- |
| `GimpImageProcedure` | Standard image filters/ops | `RunMode`, `Image`, `Drawables` [libgimp/gimpimageprocedure.c:33-49]() |
| `GimpLoadProcedure` | File importing | `RunMode`, `File` [libgimp/gimploadprocedure.c:34-45]() |
| `GimpExportProcedure` | File exporting | `RunMode`, `Image`, `Drawables`, `File` [libgimp/gimpexportprocedure.c:33-47]() |
| `GimpVectorLoadProcedure` | Vector format loading | `RunMode`, `File`, `width`, `height` [libgimp/gimpvectorloadprocedure.c:41-57]() |
| `GimpBatchProcedure` | Non-interactive automation | Specialized for batch processing [libgimp/gimpbatchprocedure.c:32-42]() |

Sources: [libgimp/gimpimageprocedure.c:33-49](), [libgimp/gimploadprocedure.c:34-45](), [libgimp/gimpexportprocedure.c:33-47](), [libgimp/gimpvectorloadprocedure.c:41-57]()

## Interpreter Support

GIMP supports plugins written in various languages (Python, Lua, Scheme) through an interpreter registration system.

- **Interp Files**: `.interp` files define how to execute scripts for a given language [plug-ins/python/meson.build:41-68]().
- **Interpreter Database**: `GimpInterpreterDB` manages the mapping between file extensions/shebangs and the required binary [app/plug-in/gimpinterpreterdb.c:1-100]().

For details on specific language support, see [Script-Fu Scripting](#4.2) and [Python and Other Language Plugins](#4.3).

Sources: [plug-ins/python/meson.build:41-68](), [app/plug-in/gimpinterpreterdb.c:40-100]()

## Sub-pages

- **[File Format Plugins](#4.1)** — Architecture for load/export procedures, including common formats like JPEG, PNG, and specialized PSD support.
- **[Script-Fu Scripting](#4.2)** — Details on the Scheme-based scripting engine and the TinyScheme interpreter.
- **[Python and Other Language Plugins](#4.3)** — Documentation for Python-Fu, the interpreter registration system, and modern language bindings.

---

