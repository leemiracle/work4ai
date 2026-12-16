<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- INSTALL.in
- NEWS
- NEWS.pre-3-0
- NEWS.pre-3-2
- NEWS.pre-3-4
- README.i18n
- app-tools/gimp-debug-tool.c
- app-tools/meson.build
- app/core/gimpitem-exclusive.c
- app/main.c
- app/meson.build
- app/sanity.c
- app/signals.c
- app/tests/meson.build
- app/tests/test-save-and-export.py
- app/widgets/gimplanguagestore.c
- desktop/org.gimp.GIMP.appdata.xml.in.in
- devel-docs/README.md
- docs/meson.build
- libgimp/gimp.c
- libgimpbase/gimpenv-private.h
- libgimpbase/gimpenv.c
- libgimpbase/gimpenv.h
- meson.build
- meson_options.txt
- modules/color-selector-cmyk.c
- modules/color-selector-water.c
- modules/color-selector-wheel.c
- modules/gimpcolorwheel.c
- modules/gimpcolorwheel.h
- modules/gimpinputdevicestore.h
- plug-ins/script-fu/interpreter/meson.build
- plug-ins/script-fu/server/meson.build
- tools/gen-languages.c
- tools/generate-welcome-dialog-data.py
- tools/kernelgen.c
- tools/man2md.py
- tools/meson.build

</details>



This page provides a high-level introduction to the GIMP (GNU Image Manipulation Program) codebase repository structure, architecture, and core systems. GIMP is a free and open-source raster graphics editor designed for high-end image creation, photo retouching, and image composition [desktop/org.gimp.GIMP.appdata.xml.in.in:19-28]().

## Repository Structure

The GIMP repository is organized into distinct directories separating the core application, shared libraries, and external extensions.

| Folder | Description |
| :--- | :--- |
| `app/` | Source code of the main GIMP application [devel-docs/README.md:18-18]() |
| `libgimp/` | Library for plug-ins (core does not link against) [devel-docs/README.md:28-28]() |
| `libgimpbase/` | Basic functions shared by core and plug-ins [devel-docs/README.md:29-29]() |
| `plug-ins/` | Source code for plug-ins distributed with GIMP [devel-docs/README.md:39-39]() |
| `pdb/` | Scripts for PDB (Procedure Database) source code generation [devel-docs/README.md:38-38]() |
| `data/` | Data files: dynamics, gradients, palettes, etc. [devel-docs/README.md:21-21]() |
| `menus/` | XML/XSL files used to generate the UI menu structure [devel-docs/README.md:36-36]() |
| `po/` | Translations of strings used in the core application [devel-docs/README.md:40-40]() |

Sources: [devel-docs/README.md:16-50]()

## High-Level Architecture

GIMP uses a modular architecture where the `app/` core manages the image data and provides a `GimpPDB` (Procedure Database) that acts as the primary interface for internal and external functionality [app/main.c:69-71]().

### System to Code Mapping

The following diagram bridges high-level systems to their primary C implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Core["Core Application"]
        PluginAPI["Plugin API"]
        Ext["Extensions"]
    end

    subgraph "Code Entity Space"
        Main["app/main.c"]
        GimpObj["Gimp (app/core/gimp.h)"]
        PDB["GimpPDB (app/pdb/gimppdb.h)"]
        PlugIn["GimpPlugIn (libgimp/gimpplugin.h)"]
        
        Main -- "Initializes" --> GimpObj
        GimpObj -- "Contains" --> PDB
        PDB -- "Invokes" --> PlugIn
    end
```

Sources: [app/main.c:66-71](), [libgimp/gimp.c:124-125]()

## Major Subsystems

### Project Configuration and Build
GIMP uses the Meson build system [meson.build:1-9](). The build process involves rigorous sanity checks for library versions like GLib, Cairo, and GEGL to ensure stability [app/sanity.c:58-99]().
For details, see [Project Configuration](#1.1).

### Release Management
Releases are tracked via `GIMP_VERSION` and follow a specific versioning scheme where the minor version determines stability (even for stable, odd for development) [meson.build:95-103](). Metadata for app stores is maintained in AppStream format [desktop/org.gimp.GIMP.appdata.xml.in.in:3-17]().
For details, see [Release Management](#1.2).

### Procedure Database (PDB)
The PDB is the backbone of GIMP's extensibility. It allows the core and plugins to register procedures (`GimpProcedure`) that can be called by other components [app/main.c:69-71](). This system enables GIMP to be scripted in multiple languages like Scheme (Script-Fu) and Python [desktop/org.gimp.GIMP.appdata.xml.in.in:32-34]().

### Image and Core Data
The core handles complex image data structures including layers, channels, and vectors [devel-docs/README.md:73-76](). Non-destructive editing is supported through GEGL (Generic Graphics Library) integration [INSTALL.in:49-54]().

### User Interface
The UI is built using GTK+ [app/main.c:48-51](). It includes a sophisticated action system (`GimpAction`) and a flexible display shell (`GimpDisplayShell`) for rendering the image canvas [devel-docs/README.md:56-60]().

## Dependency Ecosystem

GIMP relies on several critical libraries to function:

```mermaid
graph LR
    subgraph "GIMP Executable"
        GIMP["gimp-3.0"]
    end

    subgraph "Hard Dependencies"
        GEGL["GEGL"]
        Babl["Babl"]
        GTK["GTK+"]
        GExiv2["GExiv2"]
    end

    subgraph "Internal Shared Libraries"
        Base["libgimpbase"]
        Color["libgimpcolor"]
        Math["libgimpmath"]
    end

    GIMP --> GEGL
    GIMP --> Babl
    GIMP --> GTK
    GIMP --> GExiv2
    GIMP --> Base
    GIMP --> Color
    GIMP --> Math
```

Sources: [INSTALL.in:49-108](), [devel-docs/README.md:29-35]()

---

