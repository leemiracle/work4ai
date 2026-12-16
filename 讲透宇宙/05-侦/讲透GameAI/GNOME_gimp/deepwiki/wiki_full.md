# Page: Overview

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

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- INSTALL.in
- app-tools/meson.build
- app/core/gimppalettemru.c
- app/meson.build
- app/plug-in/plug-in-rc.c
- app/sanity.c
- app/tests/meson.build
- app/tests/test-save-and-export.py
- app/widgets/gimpcolorhistory.c
- app/widgets/gimpdockbook.c
- app/widgets/gimpfgbgeditor.c
- app/widgets/gimplanguagestore.c
- app/widgets/gimptoolbox.c
- docs/meson.build
- libgimp/gimpgpparams-body.c
- libgimp/gimpparamspecs-desc.c
- libgimp/gimpprocedure-params.h
- libgimpbase/gimpbase.def
- libgimpbase/gimpchoice.c
- libgimpbase/gimpchoice.h
- libgimpbase/gimpparamspecs.c
- libgimpbase/gimpparamspecs.h
- libgimpbase/gimpprotocol.c
- libgimpbase/gimpprotocol.h
- libgimpbase/gimpvaluearray.c
- libgimpbase/gimpvaluearray.h
- libgimpbase/meson.build
- libgimpcolor/gimpcolor-parse.c
- libgimpcolor/gimpcolor.c
- libgimpcolor/gimpcolor.def
- libgimpcolor/gimpcolor.h
- libgimpcolor/gimpcolortypes.h
- libgimpcolor/meson.build
- libgimpconfig/gimpconfig-deserialize.c
- libgimpconfig/gimpconfig-params.c
- libgimpconfig/gimpconfig-serialize.c
- libgimpconfig/gimpconfig.def
- libgimpconfig/gimpscanner.c
- libgimpconfig/meson.build
- libgimpmath/meson.build
- libgimpmodule/meson.build
- libgimpthumb/meson.build
- libgimpwidgets/meson.build
- meson.build
- meson_options.txt
- pdb/app.pl
- pdb/pdb.pl
- plug-ins/script-fu/interpreter/meson.build
- plug-ins/script-fu/libscriptfu/meson.build
- plug-ins/script-fu/server/meson.build
- tools/gen-languages.c
- tools/man2md.py
- tools/meson.build

</details>



This page explains the GIMP build system configuration, how dependencies are managed, and the shared library ecosystem. It covers the project's core build infrastructure, version management, platform detection, and compilation settings.

## Build System Overview

GIMP uses the Meson build system to configure, build, and install the application. The main configuration file is `meson.build` in the project root, which defines build options, dependency requirements, platform detection, and compiler flags.

```mermaid
flowchart TD
    subgraph "Configuration (Code Entity: meson.build)"
        A["meson.build"] --> B["Version Parsing (gimp_version)"]
        A --> C["Host Machine Detection (host_machine.system)"]
        A --> D["Dependency Checks (dependency)"]
        A --> E["Compiler Config (cc.get_id)"]
        A --> F["Option Handling (get_option)"]
    end

    subgraph "Building (Code Entity: ninja)"
        G["ninja"] --> H["Library Compilation (shared_library)"]
        H --> I["Plugin Compilation (executable)"]
        I --> J["Installation (install_dir)"]
    end

    F --> G
```

The configuration process involves defining version information, detecting the host platform, checking dependencies, and configuring compiler flags.

Sources: [meson.build:1-138](), [INSTALL.in:1-40]()

## Version Management

GIMP uses a versioning system with major, minor, and micro components. The build system calculates several derived versions for binary names, API stability, and shared library versioning.

- **Stable vs. Unstable**: Determined by the minor version. Even numbers are stable; odd numbers (e.g., 2.99, 3.1) are development branches where `GIMP_UNSTABLE` is set to 1 [meson.build:98-99]().
- **API Version**: Calculated to provide a stable target for plugins. If the minor version is 99, the API major version increments [meson.build:56-64]().
- **Libtool Versioning**: The build system manually calculates the `so_version` for shared libraries using `gimp_interface_age` and `gimp_binary_age` [meson.build:68-77]().

Sources: [meson.build:18-111]()

## Shared Library Ecosystem

GIMP is built upon a set of core shared libraries that provide fundamental data structures, math utilities, and configuration handling. These are located in the `libgimp*/` directories.

### Library Overview

| Library | Role | Key File |
| :--- | :--- | :--- |
| `libgimpbase` | Fundamental enums, types, and protocol definitions. | [libgimpbase/gimpbase.h]() |
| `libgimpcolor` | Color management and `GeglColor` manipulation. | [libgimpcolor/gimpcolor.c]() |
| `libgimpconfig` | Serialization/Deserialization of object properties. | [libgimpconfig/gimpconfig-serialize.c]() |
| `libgimpmath` | Mathematical utilities and matrix operations. | [libgimpmath/meson.build]() |
| `libgimpmodule` | Dynamic module loading and management. | [libgimpmodule/meson.build]() |
| `libgimpthumb` | Thumbnail handling and standard compliance. | [libgimpthumb/meson.build]() |

### GimpConfig Serialization
`libgimpconfig` provides a GObject-based configuration system. It allows serializing properties to a config file (like `gimprc`) using `gimp_config_serialize_properties()` [libgimpconfig/gimpconfig-serialize.c:68-104]() and deserializing them using a `GScanner` [libgimpconfig/gimpconfig-deserialize.c:142-160]().

Sources: [libgimpbase/meson.build](), [libgimpcolor/gimpcolor.c:37-43](), [libgimpconfig/gimpconfig-serialize.c:68-104](), [libgimpconfig/gimpconfig-deserialize.c:142-160]()

## Dependencies and Sanity Checks

GIMP requires numerous dependencies. The build system checks for these using `pkg-config`, while the application performs runtime "sanity checks" to ensure the environment matches the build-time assumptions.

### Core Dependency Map
```mermaid
graph TD
    subgraph "Core Stack"
        GLib["GLib (>= 2.70.0)"]
        GTK["GTK (>= 3.24.0)"]
        GEGL["GEGL (>= 0.4.58)"]
        Babl["Babl (>= 0.1.112)"]
    end
    
    subgraph "GIMP Libraries (libgimp*/)"
        Base["libgimpbase"]
        Color["libgimpcolor"]
        Config["libgimpconfig"]
    end
    
    GIMP_App["GIMP Application (app/)"] --> Base
    GIMP_App --> Color
    GIMP_App --> Config
    
    Base --> GLib
    Color --> Babl
    Color --> GEGL
    Config --> GLib
```

### Runtime Sanity Checks
Implemented in `app/sanity.c`, these checks are divided into two phases:
1.  **Early Stage**: Checks library versions (GLib, Cairo, Pango, etc.) before `app_run()` [app/sanity.c:57-99]().
2.  **Late Stage**: Performed after user configuration is loaded; specifically checks if required GEGL operations are available [app/sanity.c:104-119]().

Sources: [app/sanity.c:56-119](), [INSTALL.in:49-115]()

## Platform Detection and Compiler Configuration

The build system detects the `host_machine` to set architecture-specific flags (e.g., `ARCH_X86`, `ARCH_PPC`) [meson.build:155-175]().

### Platform Specialization
- **Windows**: Handles resource file definition formatting (`rc_define_fmt`) and specific linker arguments [meson.build:197-212]().
- **macOS**: Configures Objective-C (`objc`) language support and links against `Foundation` and `AppKit` frameworks [meson.build:216-224]().
- **SIMD**: Detects support for SSE, AVX, and NEON instructions to enable optimized code paths [meson.build:141]().

Sources: [meson.build:144-224](), [meson_options.txt:1-32]()

## Build Options

GIMP's build can be customized via `meson_options.txt`. Key categories include:

- **Binary Features**: `enable-console-bin` (builds a non-GUI version) [meson_options.txt:3]().
- **Platform Bundling**: `relocatable-bundle` for AppImage/Flatpak/macOS builds [meson_options.txt:10]().
- **Debugging**: `win-debugging` (native vs dwarf) and `libunwind` for backtraces [meson_options.txt:28-31]().
- **Optional Plugins**: Features like `webp`, `heif`, `jpeg-xl`, and `ghostscript` can be toggled [meson_options.txt:42-55]().

Sources: [meson_options.txt:1-73]()

---

# Page: Release Management

# Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- INSTALL.in
- NEWS
- NEWS.pre-3-0
- NEWS.pre-3-2
- NEWS.pre-3-4
- README.i18n
- app-tools/meson.build
- app/core/gimpitem-exclusive.c
- app/meson.build
- app/sanity.c
- app/tests/meson.build
- app/tests/test-save-and-export.py
- app/widgets/gimplanguagestore.c
- desktop/org.gimp.GIMP.appdata.xml.in.in
- devel-docs/README.md
- docs/meson.build
- meson.build
- meson_options.txt
- plug-ins/script-fu/interpreter/meson.build
- plug-ins/script-fu/server/meson.build
- tools/gen-languages.c
- tools/man2md.py
- tools/meson.build

</details>



This page documents GIMP's release management system, including versioning logic implemented in the build system, changelog management, and application metadata integration.

## Versioning System

GIMP uses a structured versioning scheme managed primarily through the Meson build configuration. The versioning logic distinguishes between stable, unstable, and release candidate states.

### Version Components and Logic
The version is defined in the top-level `meson.build` and decomposed into components to calculate various build flags and binary names.

| Component | Logic / Calculation | Code Reference |
| :--- | :--- | :--- |
| **Major** | `gimp_app_version_arr[0]` | [meson.build:30-30]() |
| **Minor** | `gimp_app_version_arr[1]` | [meson.build:31-31]() |
| **Micro** | `gimp_app_version_arr[2]` (before `-RC`) | [meson.build:33-33]() |
| **Stable** | `minor % 2 == 0` | [meson.build:98-98]() |
| **Release** | `micro % 2 == 0` | [meson.build:102-102]() |
| **RC Version** | Extracted from `-RC<num>` suffix | [meson.build:34-46]() |

### Code-to-Entity Mapping: Versioning
The following diagram illustrates how version strings in `meson.build` map to internal C defines and binary names.

```mermaid
flowchart TD
    subgraph "Meson Logic"
        M_VER["meson.project_version() '3.3.1'"]
        M_STABLE["stable = (minor % 2 == 0)"]
        M_REL["release = (micro % 2 == 0)"]
    end

    subgraph "C Preprocessor Space (config.h)"
        C_UNSTABLE["GIMP_UNSTABLE"]
        C_RELEASE["GIMP_RELEASE"]
        C_VER["GIMP_VERSION"]
    end

    subgraph "Filesystem / Binary Space"
        B_MAIN["gimp-3.3"]
        B_CONS["gimp-console-3.3"]
    end

    M_VER --> C_VER
    M_STABLE -- "If false, set 1" --> C_UNSTABLE
    M_REL -- "If true, set 1" --> C_RELEASE
    M_VER --> B_MAIN
    M_VER --> B_CONS
```
Sources: [meson.build:25-103](), [meson.build:82-87]()

### Libtool and Interface Age
GIMP calculates libtool-style versioning for shared libraries based on the application version:
* `gimp_binary_age`: `100 * minor + micro` [meson.build:70-70]()
* `gimp_interface_age`: Fixed at 1 for current development [meson.build:68-68]()
* `so_version`: Derived as `(binary_age - interface_age).interface_age.revision` [meson.build:71-77]()

## Release Metadata and Integration

GIMP utilizes AppStream metadata and desktop files to integrate with Linux distributions and software centers.

### AppData Management
The primary metadata file is `desktop/org.gimp.GIMP.appdata.xml.in.in`. It contains:
* **Project Identity**: Developer name, licenses, and URLs [desktop/org.gimp.GIMP.appdata.xml.in.in:13-43]()
* **Branding**: Primary colors for light and dark schemes (e.g., `#293a56` for dark) [desktop/org.gimp.GIMP.appdata.xml.in.in:62-65]()
* **Release History**: A chronological list of `<release>` tags containing version numbers, dates, and user-facing changelogs in HTML format [desktop/org.gimp.GIMP.appdata.xml.in.in:86-120]()

### Desktop Integration
The build system generates versioned and unversioned desktop files.
* **Executables**: GIMP installs versioned binaries like `gimp-3.3` [meson.build:87-87]().
* **Symlinks**: If `enable_default_bin` is set, unversioned symlinks (e.g., `gimp`) are created pointing to the versioned executable [app/meson.build:231-238]().

## Changelog Management

GIMP maintains a `NEWS` file at the root of the repository. This file serves as the definitive human-readable history of the project.

### NEWS Structure
Changes are categorized by subsystem to facilitate easy scanning:
1. **Core**: Internal engine changes, API shifts, or architectural updates [NEWS:11-25]().
2. **GUI**: User interface improvements and widget changes [NEWS:26-34]().
3. **Plug-ins**: Updates to file format support and security fixes (e.g., ZDI-CAN vulnerability patches) [NEWS:35-47]().
4. **API**: Changes to `libgimpbase`, `libgimpwidgets`, etc. [NEWS:48-57]().
5. **Build**: Updates to dependency baselines (e.g., Debian Trixie) and CI pipeline changes [NEWS:58-64]().

Sources: [NEWS:1-64]()

## Sanity Checks

To ensure release stability, GIMP performs runtime version verification in `app/sanity.c`.

### Implementation Flow
The function `sanity_check_early()` is called before `app_run()` to verify that the linked libraries meet the minimum requirements defined at compile time.

```mermaid
graph TD
    subgraph "sanity.c"
        START["sanity_check_early()"]
        S_GIMP["sanity_check_gimp()"]
        S_GLIB["sanity_check_glib()"]
        S_GEGL["sanity_check_gegl()"]
        
        START --> S_GIMP
        S_GIMP --> S_GLIB
        S_GLIB --> S_GEGL
    end

    subgraph "Logic"
        V_COMP["Check GIMP_MAJOR_VERSION == gimp_major_version"]
        L_COMP["Check glib_check_version(2.70.0)"]
    end

    S_GIMP --- V_COMP
    S_GLIB --- L_COMP
```
Sources: [app/sanity.c:57-99](), [app/sanity.c:151-168](), [app/sanity.c:172-180]()

### Key Checks
* **Library Mismatch**: Ensures the GIMP binary is running against the exact version of `libgimp` it was compiled with [app/sanity.c:153-165]().
* **Dependency Minimums**: Validates versions for GLib (>= 2.70.0), Cairo (>= 1.14.0), and other core dependencies [app/sanity.c:173-212]().

## Release Options
Developers can tune release behavior via `meson_options.txt`:
* `windows-installer`: Generates Inno Setup files [meson_options.txt:6-6]().
* `ms-store`: Prepares files for `.msix` packaging [meson_options.txt:7-7]().
* `revision`: Allows incrementing a package-specific revision number without changing the micro version [meson_options.txt:18-18]().
* `check-update`: Controls whether GIMP checks for new versions on startup [meson_options.txt:19-21]().

Sources: [meson_options.txt:1-21]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/core/gimp.c
- app/core/gimp.h
- app/core/gimpdrawable-preview.c
- app/core/gimpdrawable-preview.h
- app/core/gimpdrawable-private.h
- app/core/gimpdrawable.c
- app/core/gimpdrawable.h
- app/core/gimpgrouplayer.c
- app/core/gimpimage-color-profile.c
- app/core/gimpimage-color-profile.h
- app/core/gimpimage-merge.c
- app/core/gimpimage-merge.h
- app/core/gimpimage-preview.c
- app/core/gimpimage-preview.h
- app/core/gimpimageproxy.c
- app/core/gimpitem.c
- app/core/gimpitem.h
- app/core/gimplayer.c
- app/core/gimplayer.h
- app/core/gimppickable.c
- app/core/gimppickable.h
- app/core/gimpprojection.c
- app/paint/gimppaintcore.c
- app/paint/paint-enums.h
- app/plug-in/gimpplugin.c
- app/tools/gimppainttool-paint.c
- app/widgets/gimpdevicemanager.c
- app/widgets/gimpdevices.c
- libgimpbase/gimpwire.c
- libgimpbase/gimpwire.h

</details>



This page documents the fundamental data structures and systems that form the core of GIMP. It explains how the central image data structure connects with layers, channels, and paths, and how these components interact through the Procedure Database (PDB) and the GEGL graph.

## Image System

The `GimpImage` class is the central object representing an image in GIMP. It acts as a container for layers, channels, and vectors (paths), and manages the image's lifecycle, including color space management and undo history.

```mermaid
classDiagram
    class GimpImage {
        +Gimp gimp
        +GimpImagePrivate priv
        +gimp_image_new()
        +gimp_image_get_layers()
        +gimp_image_get_selected_layers()
    }
    class GimpImagePrivate {
        +gint ID
        +GimpImageBaseType base_type
        +GimpPrecision precision
        +GimpItemTree layers_tree
        +GimpItemTree channels_tree
        +GimpItemTree vectors_tree
        +GimpProjection projection
    }
    GimpImage *-- GimpImagePrivate : "composition"
    GimpImagePrivate *-- GimpProjection : "renders result"
    GimpImagePrivate *-- GimpItemTree : "manages hierarchy"
```

The `GimpImage` structure maintains the overall state of the canvas, including resolution and color profiles [app/core/gimpimage.h:35-139](). For details on the image model, native XCF handling, and canvas operations, see **[Image System](#2.1)**.

Sources: [app/core/gimpimage.c:1-100](), [app/core/gimpimage.h:35-139](), [app/core/gimpimage-private.h:25-100]()

## Item and Drawable Hierarchy

GIMP uses a hierarchical object model for all canvas elements. The base class is `GimpItem`, which provides identity (ID and Tattoo), positioning, and visibility [app/core/gimpitem.h:24-120]().

```mermaid
graph TD
    GimpObject["GimpObject"] --> GimpViewable["GimpViewable"]
    GimpViewable --> GimpFilter["GimpFilter"]
    GimpFilter --> GimpItem["GimpItem (ID, Position, Locks)"]
    GimpItem --> GimpDrawable["GimpDrawable (Pixel Data, Filter Stack)"]
    GimpItem --> GimpPath["GimpPath (Vectors)"]
    GimpDrawable --> GimpLayer["GimpLayer (Opacity, Mode)"]
    GimpDrawable --> GimpChannel["GimpChannel (Selection, Masks)"]
    GimpLayer --> GimpGroupLayer["GimpGroupLayer (Tree of Layers)"]
    GimpLayer --> GimpTextLayer["GimpTextLayer"]
```

Key features of this hierarchy:
- **GimpItem**: Manages the unique `ID` and `tattoo` (persistent ID), as well as coordinate offsets [app/core/gimpitem.c:88-112]().
- **GimpDrawable**: The bridge to **GEGL**. It holds a `GeglBuffer` for pixel storage and a `GimpFilterStack` for non-destructive effects [app/core/gimpdrawable.c:68-150]().
- **GimpLayer**: Extends drawables with compositing properties like `GimpLayerMode` and `opacity` [app/core/gimplayer.c:62-91]().

For details on manipulating these objects, see **[Layer and Channel Operations](#2.3)**.

Sources: [app/core/gimpitem.h:24-120](), [app/core/gimpitem.c:88-112](), [app/core/gimpdrawable.c:1-150](), [app/core/gimplayer.c:1-100]()

## Procedure Database (PDB)

The PDB is the central registry for GIMP's internal and external API. It allows different parts of the core and plugins to communicate using a uniform calling convention.

| Component | Role | File Pointer |
|:---|:---|:---|
| **GimpPDB** | The registry object managing all procedures. | [app/pdb/gimppdb.h]() |
| **GimpProcedure** | Representation of a single callable function. | [app/pdb/gimpprocedure.h]() |
| **internal-procs** | Hardcoded core functions registered at startup. | [app/pdb/internal-procs.c]() |

The PDB system is highly automated; many procedures are generated from definitions in `pdb/groups/` using a tool called `pdbgen`. For details on the PDB architecture and the code generation pipeline, see **[Procedure Database (PDB)](#2.2)**.

Sources: [app/core/gimp.c:37-40](), [app/core/gimp.h:113-113]()

## GEGL Integration and Rendering

GIMP relies on **GEGL** (Generic Graphics Library) for all pixel processing and rendering.

- **GimpProjection**: Manages the compositing of the layer stack into a single viewing buffer [app/core/gimpprojection.c:1-50]().
- **GimpPickableInterface**: An interface implemented by images and drawables to provide pixel data to tools and the UI [app/core/gimppickable.h:24-80]().
- **Non-destructive Filters**: Drawables maintain a stack of `GimpDrawableFilter` objects, which are converted into a GEGL node graph at runtime [app/core/gimpdrawable-filters.c:1-100]().

Rendering is typically asynchronous. The `GimpDisplayShell` (see [User Interface System](#3)) requests updates, which triggers `GimpProjection` to re-evaluate the GEGL graph.

Sources: [app/core/gimpprojection.c:1-50](), [app/core/gimpdrawable.c:111-111](), [app/core/gimppickable.h:24-80]()

## Data Resources

GIMP manages a variety of runtime assets such as brushes, patterns, and gradients through "Data Factories".

```mermaid
graph LR
    Gimp["Gimp Object"] --> BF["brush_factory"]
    Gimp --> DF["dynamics_factory"]
    Gimp --> PF["pattern_factory"]
    Gimp --> GF["gradient_factory"]
    BF --> BR["GimpBrush"]
    PF --> PAT["GimpPattern"]
```

These resources are loaded from the user's profile and system directories during the `gimp_restore()` phase [app/core/gimp.c:129-132](). For details on how these assets are managed, see **[Data Resources and Assets](#2.4)**.

Sources: [app/core/gimp.h:102-111](), [app/core/gimp.c:51-80]()

## Subsystem Links

- **[Image System](#2.1)**: Core image model, XCF format, and canvas logic.
- **[Procedure Database (PDB)](#2.2)**: API registration, marshaling, and plugin communication.
- **[Layer and Channel Operations](#2.3)**: Compositing, grouping, and non-destructive filtering.
- **[Data Resources and Assets](#2.4)**: Brushes, gradients, and pattern management.

---

# Page: Image System

# Image System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/actions/buffers-commands.c
- app/actions/edit-commands.c
- app/actions/file-actions.c
- app/actions/file-commands.c
- app/actions/windows-actions.c
- app/core/gimp-edit.c
- app/core/gimp-edit.h
- app/core/gimpdrawable-preview.c
- app/core/gimpdrawable-preview.h
- app/core/gimpdrawable-private.h
- app/core/gimpdrawable-transform.c
- app/core/gimpdrawable-transform.h
- app/core/gimpdrawable.c
- app/core/gimpdrawable.h
- app/core/gimpgrouplayer.c
- app/core/gimpimage-color-profile.c
- app/core/gimpimage-color-profile.h
- app/core/gimpimage-duplicate.c
- app/core/gimpimage-merge.c
- app/core/gimpimage-merge.h
- app/core/gimpimage-new.c
- app/core/gimpimage-preview.c
- app/core/gimpimage-preview.h
- app/core/gimpimage-private.h
- app/core/gimpimage-quick-mask.c
- app/core/gimpimage.c
- app/core/gimpimage.h
- app/core/gimpimagefile.c
- app/core/gimpimagefile.h
- app/core/gimpimageproxy.c
- app/core/gimpitem.c
- app/core/gimpitem.h
- app/core/gimplayer.c
- app/core/gimplayer.h
- app/core/gimplink.c
- app/core/gimplink.h
- app/core/gimplinklayer.c
- app/core/gimplinklayer.h
- app/core/gimplinklayerundo.c
- app/core/gimplinklayerundo.h
- app/core/gimppickable.c
- app/core/gimppickable.h
- app/core/gimpprojection.c
- app/dialogs/layer-options-dialog.c
- app/display/gimpdisplayshell-dnd.c
- app/file/file-open.c
- app/file/file-open.h
- app/file/file-save.c
- app/paint/gimppaintcore.c
- app/paint/paint-enums.h
- app/pdb/edit-cmds.c
- app/tests/test-xcf.c
- app/tools/gimppainttool-paint.c
- app/widgets/gimpimageview.c
- app/widgets/gimpimageview.h
- app/widgets/gimpviewrendererlayer.c
- app/xcf/xcf-load.c
- app/xcf/xcf-load.h
- app/xcf/xcf-private.h
- app/xcf/xcf-save.c
- app/xcf/xcf.c
- libgimp/gimpedit_pdb.c
- libgimp/gimpselection_pdb.c
- pdb/groups/edit.pdb

</details>



The Image System is the core architecture of GIMP that defines how images are represented, manipulated, and stored. This document describes the structure and organization of the Image System, including the core `GimpImage` object, its components (layers, channels, paths), and how these elements interact with each other and the XCF file format.

## 1. Overview of the Image System

The Image System is built around the `GimpImage` object, which serves as the central representation of an image in GIMP. Each `GimpImage` contains a hierarchy of components, manages internal state, and provides mechanisms for manipulating image data.

### Image System Architecture

```mermaid
graph TD
    subgraph "GimpImage"
        ImageProps["Image Properties<br>(width, height, resolution,<br>precision, base type)"]
        ItemTrees["Item Trees<br>(layers, channels, vectors)"]
        Parasites["Parasites<br>(metadata)"]
        UndoSystem["Undo System"]
        ColorProfiles["Color Management"]
    end
    
    subgraph "Components"
        Layers["Layers"]
        Channels["Channels"]
        Paths["Vectors/Paths"]
        Guides["Guides"]
        Grid["Grid"]
        SamplePoints["Sample Points"]
        Selection["Selection"]
    end
    
    subgraph "File Format"
        XCF["XCF Format"]
        XCFLoad["XCF Loading"]
        XCFSave["XCF Saving"]
    end
    
    GimpImage --- ImageProps
    GimpImage --- ItemTrees
    GimpImage --- Parasites
    GimpImage --- UndoSystem
    GimpImage --- ColorProfiles
    
    ItemTrees --- Layers
    ItemTrees --- Channels
    ItemTrees --- Paths
    GimpImage --- Guides
    GimpImage --- Grid
    GimpImage --- SamplePoints
    GimpImage --- Selection
    
    GimpImage --- XCF
    XCF --- XCFLoad
    XCF --- XCFSave
```

Sources:
- [app/core/gimpimage.c:1-139]()
- [app/xcf/xcf-load.c:51-60]()
- [app/xcf/xcf-save.c:49-56]()

## 2. GimpImage Object

The `GimpImage` object is the fundamental structure that represents an image in GIMP. It maintains all properties and components of an image and serves as the container for all operations performed on an image.

### 2.1 Core Properties

Key properties of `GimpImage` include:

| Property | Description |
|----------|-------------|
| ID | Unique identifier for the image |
| Width, Height | Dimensions in pixels |
| Resolution | X and Y resolution (typically in DPI) |
| Base Type | RGB, Grayscale, or Indexed |
| Precision | Bit depth and color encoding (e.g., 8-bit, 16-bit, 32-bit) |
| Metadata | Exif, XMP, and IPTC data |
| Color Profile | ICC profile for color management |

Sources:
- [app/core/gimpimage.c:141-154]()
- [app/core/gimpimage.h:1-50]()

### 2.2 Object Structure Diagram (Code Entity Space)

This diagram maps GObject properties and internal pointers to the system structure.

```mermaid
classDiagram
    class GimpImage {
        +gint ID
        +gint width
        +gint height
        +GimpImageBaseType base_type
        +GimpPrecision precision
        +GimpItemTree* layers
        +GimpItemTree* channels
        +GimpItemTree* vectors
        +GimpProjection* projection
        +GimpUndoStack* undo_stack
        +gimp_image_get_width()
        +gimp_image_set_resolution()
    }
    
    class GimpItemTree {
        +GimpContainer* container
        +GList* selected_items
    }
    
    class GimpLayer {
        +gdouble opacity
        +GimpLayerMode mode
        +GeglBuffer* buffer
    }
    
    GimpImage --> GimpItemTree : layers/channels/vectors
    GimpImage --> GimpLayer : floating_selection
    GimpItemTree --> GimpLayer : contains
```

Sources:
- [app/core/gimpimage.c:141-154]()
- [app/core/gimpimage.h:1-50]()
- [app/core/gimpimage-private.h:1-100]()

## 3. Item System

The Item System is a hierarchical organization of visual elements within an image, such as layers, channels, and paths. These elements all derive from the `GimpItem` base class.

### 3.1 GimpItem Hierarchy

```mermaid
classDiagram
    class GimpObject {
        +name : string
    }
    
    class GimpViewable {
        +get_preview()
    }
    
    class GimpItem {
        +gint ID
        +guint32 tattoo
        +GimpImage* image
        +gint width
        +gint height
        +gint offset_x
        +gint offset_y
        +gboolean visible
    }
    
    class GimpDrawable {
        +GeglBuffer* buffer
        +gimp_drawable_get_buffer()
    }
    
    class GimpLayer {
        +gdouble opacity
        +GimpLayerMode mode
    }
    
    class GimpChannel {
        +GeglColor* color
    }
    
    GimpObject <|-- GimpViewable
    GimpViewable <|-- GimpItem
    GimpItem <|-- GimpDrawable
    GimpDrawable <|-- GimpLayer
    GimpDrawable <|-- GimpChannel
    GimpItem <|-- GimpPath
```

Sources:
- [app/core/gimpitem.c:88-112]()
- [app/core/gimpitem.h:1-60]()
- [app/core/gimpdrawable.c:68-82]()
- [app/core/gimplayer.c:62-91]()

## 4. XCF File Format

The XCF format is GIMP's native file format, preserving layers, transparency, paths, and guides.

### 4.1 Save and Load Implementation

The XCF system uses a property-based serialization. `xcf_save_image_props` writes global image state, while `xcf_save_layer` handles individual layer serialization.

```mermaid
graph LR
    subgraph "XCF Save Flow"
        SaveStart["xcf_save_image()"] --> WriteProps["xcf_save_image_props()"]
        WriteProps --> WriteLayers["xcf_save_layer()"]
        WriteLayers --> WriteHierarchy["xcf_save_hierarchy()"]
        WriteHierarchy --> Compress["xcf_save_level() / RLE"]
    end
    
    subgraph "XCF Load Flow"
        LoadStart["xcf_load_image()"] --> ReadProps["xcf_load_image_props()"]
        ReadProps --> ReadLayers["xcf_load_layer_props()"]
        ReadLayers --> ReadHierarchy["xcf_load_hierarchy()"]
    end
```

Sources:
- [app/xcf/xcf-save.c:119-172]()
- [app/xcf/xcf-load.c:164-192]()
- [app/xcf/xcf-load.c:206-321]()

### 4.2 Link Layers

Linked layers (`GimpLinkLayer`) allow for external image resources to be referenced rather than embedded. This is managed via `GimpLink` objects and specialized XCF properties.

Sources:
- [app/core/gimplinklayer.c:72-87]()
- [app/core/gimplinklayer.h:1-40]()
- [app/xcf/xcf-load.c:183-183]()

## 5. Image Operations

### 5.1 Transformations (Rotate, Scale, Crop)

Transformations are handled by the `GimpItem` and `GimpDrawable` classes, often utilizing GEGL nodes for the actual pixel manipulation.

| Operation | Implementation Function | Description |
|-----------|-------------------------|-------------|
| Rotate | `gimp_drawable_rotate()` | Rotates a drawable by 90/180/270 degrees |
| Scale | `gimp_item_scale()` | Resizes an item using interpolation |
| Resize | `gimp_image_resize()` | Changes image canvas size |
| Flip | `gimp_drawable_flip()` | Mirrors the drawable horizontally or vertically |

Sources:
- [app/core/gimpdrawable.c:119-151]()
- [app/core/gimpitem.c:158-175]()
- [app/core/gimpimage-merge.c:1-50]()

### 5.2 Merge and Flatten

Merging combines multiple layers into one. Flattening removes transparency by merging all visible layers onto a background.

*   `gimp_image_merge_visible_layers()`: Combines all layers with `visible == TRUE`.
*   `gimp_image_flatten()`: Merges all layers and removes the alpha channel.

Sources:
- [app/core/gimpimage-merge.c:1-100]()
- [app/file/file-open.c:83-85]()

### 5.3 Edit Operations (Cut/Copy/Paste)

The edit system interacts with the global GIMP clipboard. `gimp_edit_copy` extracts pixel data from selected drawables into a `GimpBuffer`.

```mermaid
sequenceDiagram
    participant UI as Edit Actions
    participant Core as gimp-edit.c
    participant Image as GimpImage
    participant Clipboard as GimpClipboard

    UI->>Core: gimp_edit_copy(image, drawables)
    Core->>Image: gimp_image_get_mask()
    Core->>Core: gimp_edit_extract()
    Core->>Clipboard: gimp_set_clipboard_buffer(buffer)
```

Sources:
- [app/core/gimp-edit.c:180-205]()
- [app/core/gimp-edit.h:1-40]()
- [app/actions/edit-commands.c:1-50]()

## 6. Data Flow: Opening an Image

When a file is opened, the `file_open_image` function determines the appropriate plugin or internal loader.

1.  `file_open_image()` is called with a `GFile`. [app/file/file-open.c:101-116]()
2.  `file_open_pre_check()` validates permissions and identifies the file type. [app/file/file-open.c:129-131]()
3.  If it is an XCF, `xcf_load_image()` is invoked. [app/file/file-open.c:52-52]()
4.  The `GimpImage` is constructed and its properties populated from the file stream. [app/xcf/xcf-load.c:167-168]()
5.  Layers and channels are added to the image's internal `GimpContainer` structures. [app/core/gimpimage.c:796-804]()

Sources:
- [app/file/file-open.c:101-165]()
- [app/xcf/xcf-load.c:164-192]()
- [app/core/gimpimage.c:163-174]()

---

# Page: Procedure Database (PDB)

# Procedure Database (PDB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/paint/gimppaintcore-stroke.c
- app/paint/gimppaintcore-stroke.h
- app/pdb/display-cmds.c
- app/pdb/drawable-color-cmds.c
- app/pdb/image-cmds.c
- app/pdb/image-select-cmds.c
- app/pdb/item-cmds.c
- app/pdb/paint-tools-cmds.c
- app/pdb/path-cmds.c
- app/pdb/pdb-cmds.c
- app/plug-in/gimpplugin-proc.c
- app/plug-in/gimpplugin-proc.h
- app/plug-in/gimppluginmanager-restore.c
- app/plug-in/gimppluginmanager-restore.h
- app/plug-in/gimppluginprocedure.c
- app/plug-in/gimppluginprocedure.h
- app/plug-in/plug-in-rc.c
- libgimp/gimpdisplay.c
- libgimp/gimpdisplay_pdb.c
- libgimp/gimpdrawablecolor_pdb.c
- libgimp/gimpdrawablecolor_pdb.h
- libgimp/gimpgpparams-body.c
- libgimp/gimpimage.c
- libgimp/gimpimage.h
- libgimp/gimpimage_pdb.c
- libgimp/gimpimage_pdb.h
- libgimp/gimpimageselect_pdb.c
- libgimp/gimpimageselect_pdb.h
- libgimp/gimpitem.c
- libgimp/gimpitem.h
- libgimp/gimpitem_pdb.c
- libgimp/gimpitem_pdb.h
- libgimp/gimppainttools_pdb.c
- libgimp/gimppainttools_pdb.h
- libgimp/gimpparamspecs-desc.c
- libgimp/gimppath_pdb.c
- libgimp/gimppath_pdb.h
- libgimp/gimppdb_pdb.c
- libgimp/gimppdb_pdb.h
- libgimp/gimpprocedure-params.c
- libgimp/gimpprocedure-params.h
- libgimpbase/gimpbase.def
- libgimpbase/gimpchoice.c
- libgimpbase/gimpchoice.h
- libgimpbase/gimpparamspecs.c
- libgimpbase/gimpparamspecs.h
- libgimpbase/gimpprotocol.c
- libgimpbase/gimpprotocol.h
- libgimpconfig/gimpconfig-params.c
- pdb/app.pl
- pdb/groups/display.pdb
- pdb/groups/drawable_color.pdb
- pdb/groups/image.pdb
- pdb/groups/image_select.pdb
- pdb/groups/item.pdb
- pdb/groups/paint_tools.pdb
- pdb/groups/path.pdb
- pdb/groups/pdb.pdb
- pdb/lib.pl
- pdb/pdb.pl
- pdb/pdbgen.pl

</details>



The Procedure Database (PDB) is GIMP's central registry for exposing functionality to the core application and external plugins. It acts as a language-agnostic API layer, enabling a unified interface for operations ranging from simple image queries to complex filter applications.

## Architecture and Data Flow

The PDB operates as a request-response system where procedures are identified by unique string names (e.g., `gimp-image-new`). The system handles the marshaling of arguments across the "wire" between the GIMP core process and plugin processes.

### PDB Pipeline: From Definition to Execution

```mermaid
graph TD
    subgraph "Development Space (pdbgen)"
        PDB_Def["*.pdb Definition File<br>(Perl-based)"]
        PdbGen_pl["pdbgen.pl<br>(Generator)"]
        App_pl["app.pl / lib.pl<br>(Templates)"]
    end

    subgraph "Code Entity Space (Core)"
        Core_Cmds["app/pdb/*-cmds.c<br>(Invokers)"]
        GimpPDB["GimpPDB Class<br>(Registry)"]
        GimpProc["GimpProcedure<br>(Object)"]
    end

    subgraph "Code Entity Space (LibGIMP)"
        Lib_PDB["libgimp/gimp*_pdb.c<br>(C Wrappers)"]
    end

    PDB_Def --> PdbGen_pl
    App_pl --> PdbGen_pl
    PdbGen_pl -- generates --> Core_Cmds
    PdbGen_pl -- generates --> Lib_PDB
    Core_Cmds -- registers --> GimpPDB
    GimpPDB -- contains --> GimpProc
    Lib_PDB -- calls --> GimpPDB
```
Sources: [pdb/pdbgen.pl:1-50](), [pdb/app.pl:17-40](), [app/pdb/image-cmds.c:18-25]()

### Implementation Components

1.  **pdbgen**: A Perl-based code generation pipeline that transforms high-level procedure definitions (`.pdb` files) into C code for both the core invokers and the LibGIMP wrapper API. [pdb/pdbgen.pl:1-100]()
2.  **GimpPDB**: The core object responsible for maintaining the hash table of all registered `GimpProcedure` objects. [app/pdb/gimppdb.h]()
3.  **GimpProcedure**: Represents a single entry in the PDB, containing metadata, parameter specifications (`GParamSpec`), and the function pointer to the execution "invoker". [app/pdb/gimpprocedure.h]()
4.  **Invokers**: Auto-generated functions in the core that unpack `GimpValueArray` arguments, call the internal C functions, and pack results back into a return array. [app/pdb/image-cmds.c:79-105]()

## Procedure Definition and Generation

Procedures are defined in functional groups within the `pdb/groups/` directory. These definitions use a Perl-based DSL to specify documentation, input/output arguments, and the C code fragment for the implementation.

### Example: image_new Definition
The `image_new` procedure definition in `pdb/groups/image.pdb` specifies the constraints for width and height and the base type.

```perl
sub image_new {
    $blurb = 'Creates a new image with the specified width, height, and type.';
    @inargs = (
        { name => 'width', type => '1 <= int32 <= GIMP_MAX_IMAGE_SIZE',
          desc => 'The width of the image' },
        { name => 'height', type => '1 <= int32 <= GIMP_MAX_IMAGE_SIZE',
          desc => 'The height of the image' },
        { name => 'type', type => 'enum GimpImageBaseType',
          desc => 'The type of image' }
    );
    @outargs = (
        { name => 'image', type => 'image',
          desc => 'The newly created image' }
    );
    %invoke = (
        code => <<'CODE'
{
  image = gimp_create_image (gimp, width, height, type,
                             GIMP_PRECISION_U8_NON_LINEAR, FALSE);
  if (! image) success = FALSE;
}
CODE
    );
}
```
Sources: [pdb/groups/image.pdb:79-123]()

### The Generation Pipeline
The `pdbgen` tool uses templates in `pdb/app.pl` and `pdb/lib.pl` to generate:
*   **Core Invokers**: Found in `app/pdb/`, these functions (e.g., `image_new_invoker`) handle the transition from PDB values to core objects. [app/pdb/image-cmds.c:134-169]()
*   **LibGIMP Wrappers**: Found in `libgimp/`, these provide the public C API (e.g., `gimp_image_new`) that plugins call. [libgimp/gimpimage_pdb.c:132-158]()

## Parameter System and Marshaling

The PDB uses a specialized parameter system built on top of `GParamSpec`. Because GIMP often deals with complex types (Images, Drawables, Arrays) across process boundaries, it uses a protocol to serialize these types.

### Type Mapping and Marshaling

| PDB Type | GType / C Type | Serialization Logic |
| :--- | :--- | :--- |
| `int32` | `G_TYPE_INT` | `g_value_get_int` [pdb/pdb.pl:30-38]() |
| `image` | `GIMP_TYPE_IMAGE` | Map Image ID to `GimpImage*` [libgimp/gimpgpparams-body.c:28-29]() |
| `int32array`| `GIMP_TYPE_INT32_ARRAY` | `gimp_value_get_int32_array` [pdb/pdb.pl:84-95]() |
| `choice` | `GIMP_TYPE_CHOICE` | `gimp_param_spec_choice` [libgimp/gimpgpparams-body.c:101-122]() |

### PDB Wire Protocol
When a plugin calls a PDB procedure, the arguments are converted into `GPParam` structures for transmission over a `GIOChannel`.

```mermaid
sequenceDiagram
    participant Plugin as "Plugin (libgimp)"
    participant Wire as "GimpWire (Protocol)"
    participant Core as "GIMP Core (app)"

    Plugin->>Plugin: gimp_image_new(w, h, type)
    Plugin->>Wire: _gimp_pdb_run_procedure_array()
    Wire->>Wire: serialize to GPParamDef [libgimp/gimpgpparams-body.c]
    Wire->>Core: GP_PROC_RUN message [libgimpbase/gimpprotocol.c]
    Core->>Core: gimp_pdb_execute()
    Core->>Core: image_new_invoker() [app/pdb/image-cmds.c]
    Core->>Wire: GP_PROC_RETURN message
    Wire->>Plugin: GimpValueArray
```
Sources: [libgimp/gimpimage_pdb.c:147-150](), [libgimpbase/gimpprotocol.c:74-80](), [app/plug-in/gimppluginprocedure.c:132-133]()

## Registration and Internal Procedures

Core procedures are registered during the application startup via `internal_procs_init`.

### Registration Process
1.  **Internal Procedures**: The core calls registration functions for each group (e.g., `register_image_procs`). [app/pdb/internal-procs.c:73]()
2.  **Plugin Procedures**: When a plugin starts, it sends a `GP_PROC_INSTALL` message. The core creates a `GimpPlugInProcedure` object and adds it to the PDB. [app/plug-in/gimppluginprocedure.c:142-146]()

### Procedure Sensitivity
Procedures can define a `sensitivity_mask` which dictates when they are valid (e.g., only if an image is open or a drawable is selected).
*   `GIMP_PROCEDURE_SENSITIVE_DRAWABLE`: Requires an active drawable. [app/plug-in/gimppluginprocedure.c:145]()
*   `GIMP_PROCEDURE_SENSITIVE_NO_IMAGE`: Can run without any open images.

## Key Classes and Functions

### Core (app/pdb/)
*   `GimpPDB`: The main registry. [app/pdb/gimppdb.h]()
*   `GimpProcedure`: The base class for all PDB entries. [app/pdb/gimpprocedure.h]()
*   `GimpPDBContext`: Maintains the state (active image, brush, etc.) during procedure execution. [app/pdb/gimppdbcontext.h]()

### Library (libgimp/)
*   `_gimp_pdb_run_procedure_array`: The low-level entry point for PDB calls from plugins. [libgimp/gimpimage_pdb.c:64-66]()
*   `_gimp_gp_param_def_to_param_spec`: Converts protocol definitions back into usable GParamSpecs. [libgimp/gimpgpparams-body.c:41-42]()

Sources: [app/pdb/image-cmds.c](), [libgimp/gimpgpparams-body.c](), [pdb/groups/image.pdb](), [libgimp/gimpimage_pdb.c](), [libgimpbase/gimpprotocol.c]()

---

# Page: Layer and Channel Operations

# Layer and Channel Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/actions/actions-types.h
- app/actions/layers-actions.c
- app/actions/layers-commands.c
- app/actions/layers-commands.h
- app/actions/palettes-commands.c
- app/actions/paths-actions.c
- app/actions/paths-commands.c
- app/actions/paths-commands.h
- app/core/gimpdrawable-filters.c
- app/core/gimpdrawable-filters.h
- app/core/gimpdrawable-private.h
- app/core/gimpdrawable.c
- app/core/gimpdrawable.h
- app/core/gimpdrawablefilter.c
- app/core/gimpdrawablefilter.h
- app/core/gimpgrouplayer.c
- app/core/gimpitem.c
- app/core/gimpitem.h
- app/dialogs/path-export-dialog.c
- app/dialogs/path-import-dialog.c
- app/dialogs/path-options-dialog.c
- app/paint/gimppaintcore.c
- app/paint/paint-enums.h
- app/path/gimpvectorlayer.c
- app/path/gimpvectorlayer.h
- app/path/gimpvectorlayeroptions.c
- app/pdb/drawable-filter-cmds.c
- app/pdb/internal-procs.c
- app/tools/gimpfiltertool.c
- app/tools/gimppainttool-paint.c
- app/tools/gimppathoptions.c
- app/tools/gimppathoptions.h
- app/tools/gimppathtool.c
- app/tools/gimppathtool.h
- app/widgets/gimpchanneltreeview.c
- app/widgets/gimpcontainerbox.c
- app/widgets/gimpcontainertreeview-private.h
- app/widgets/gimpcontainertreeview.c
- app/widgets/gimpcontainertreeview.h
- app/widgets/gimpdrawabletreeview-filters.c
- app/widgets/gimpdrawabletreeview.c
- app/widgets/gimpdrawabletreeview.h
- app/widgets/gimpitemtreeview.c
- app/widgets/gimpitemtreeview.h
- app/widgets/gimplayertreeview.c
- app/widgets/gimppathtreeview.c
- etc/toolrc
- libgimp/gimp.def
- libgimp/gimp.h
- libgimp/gimpdrawablefilter.c
- libgimp/gimpdrawablefilter.h
- libgimp/gimpdrawablefilter_pdb.c
- libgimp/gimpdrawablefilter_pdb.h
- libgimp/meson.build
- menus/image-menu.ui.in.in
- menus/layers-menu.ui
- menus/paths-menu.ui
- pdb/groups/drawable_filter.pdb
- tools/defcheck.py

</details>



This page documents the actions and commands for manipulating layers and channels in GIMP. It covers the core implementation of layer modes, group layers, vector layers, and the non-destructive drawable filter system.

## Overview of Layer and Channel Architecture

GIMP's layer and channel system is built upon the `GimpItem` and `GimpDrawable` base classes. Layers (`GimpLayer`) and Channels (`GimpChannel`) are both drawables that can be manipulated through the Procedure Database (PDB) or the UI action system.

```mermaid
graph TD
    subgraph "Code Entity Space: core/"
        GimpObject["GimpObject"] --> GimpViewable["GimpViewable"]
        GimpViewable --> GimpItem["GimpItem [gimpitem.c]"]
        GimpItem --> GimpDrawable["GimpDrawable [gimpdrawable.c]"]
        
        GimpDrawable --> GimpLayer["GimpLayer [gimplayer.c]"]
        GimpDrawable --> GimpChannel["GimpChannel [gimpchannel.c]"]
        
        GimpLayer --> GimpGroupLayer["GimpGroupLayer [gimpgrouplayer.c]"]
        GimpLayer --> GimpTextLayer["GimpTextLayer [gimptextlayer.c]"]
        GimpLayer --> GimpVectorLayer["GimpVectorLayer [gimpvectorlayer.c]"]
    end

    subgraph "Natural Language Space"
        "Stackable Element" -.-> GimpLayer
        "Selection Mask" -.-> GimpChannel
        "Folder of Layers" -.-> GimpGroupLayer
        "Non-Destructive Filter" -.-> GimpDrawableFilter
    end
```

Sources:
- [app/core/gimpitem.c:1-100]()
- [app/core/gimpdrawable.c:1-150]()
- [app/core/gimplayer.c:1-50]()
- [app/core/gimpgrouplayer.c:1-40]()
- [app/path/gimpvectorlayer.c:47-100]()

## Drawable Filter System

The `GimpDrawableFilter` system enables non-destructive manipulation of drawable data with live on-canvas previews. It utilizes GEGL operations to process pixels without permanently altering the underlying buffer until the filter is merged.

### Data Flow for Non-Destructive Filters

```mermaid
sequenceDiagram
    participant Tool as "GimpFilterTool [gimpfiltertool.c]"
    participant Filter as "GimpDrawableFilter [gimpdrawablefilter.c]"
    participant Drawable as "GimpDrawable [gimpdrawable.c]"
    participant GEGL as "GEGL Graph"

    Tool->>Filter: gimp_drawable_filter_new()
    Filter->>Filter: gimp_drawable_filter_sync_operation()
    Filter->>GEGL: Connect operation to GimpApplicator
    Drawable->>Filter: gimp_drawable_append_filter() [gimpdrawable.c:222]
    Filter->>Drawable: Emit "filters-changed" signal
    GEGL-->>Tool: Render preview on GimpDisplayShell
```

Key functions:
- `gimp_drawable_append_filter()`: Adds a filter to a drawable's stack [libgimp/gimp.def:222]().
- `gimp_drawable_filter_apply()`: Executes the GEGL operation on the drawable's buffer.
- `gimp_drawable_filter_commit()`: Permanently applies the filter effects to the drawable.

Sources:
- [app/core/gimpdrawablefilter.c:18-124]()
- [app/core/gimpdrawable.c:42-50]()
- [app/tools/gimpfiltertool.c:18-23]()

## Specialized Layer Types

### Group Layers
`GimpGroupLayer` allows for hierarchical organization of layers. Operations performed on a group (like opacity or layer modes) are applied to the combined result of its children.
- Defined in `app/core/gimpgrouplayer.c`.
- PDB registration via `register_group_layer_procs` [app/pdb/internal-procs.c:65]().

### Vector Layers
`GimpVectorLayer` integrates path-based drawing into the layer stack. Unlike standard raster layers, these maintain vector data that can be rasterized on-the-fly.
- Implementation: `app/path/gimpvectorlayer.c`.
- Key operation: `gimp_vector_layer_set_rasterized()` [app/path/gimpvectorlayer.c:77-79]().
- PDB registration: `register_vector_layer_procs` [app/pdb/internal-procs.c:99]().

### Text Layers
`GimpTextLayer` handles dynamic text rendering. It inherits from `GimpLayer` but maintains a `GimpText` object for properties like font and size.
- PDB registration: `register_text_layer_procs` [app/pdb/internal-procs.c:96]().

Sources:
- [app/core/gimpgrouplayer.c:1-40]()
- [app/path/gimpvectorlayer.c:1-134]()
- [app/pdb/internal-procs.c:65-99]()

## Layer and Channel UI Integration

The `GimpItemTreeView` and its subclasses manage the display and interaction for layers, channels, and paths in the dockable dialogs.

### Tree View Hierarchy

```mermaid
graph TD
    GimpContainerTreeView["GimpContainerTreeView [gimpcontainertreeview.c]"] --> GimpItemTreeView["GimpItemTreeView [gimpitemtreeview.c]"]
    GimpItemTreeView --> GimpLayerTreeView["GimpLayerTreeView [gimplayertreeview.c]"]
    GimpItemTreeView --> GimpChannelTreeView["GimpChannelTreeView [gimpchanneltreeview.c]"]
    GimpItemTreeView --> GimpPathTreeView["GimpPathTreeView [gimppathtreeview.c]"]
    
    subgraph "UI Logic"
        GimpLayerTreeView -->|"Layer Mode"| GimpLayerModeBox["GimpLayerModeBox"]
        GimpItemTreeView -->|"Visibility"| EyeCell["GtkCellRenderer (Eye Icon)"]
        GimpItemTreeView -->|"Locks"| LockCell["GtkCellRenderer (Lock Icon)"]
    end
```

Sources:
- [app/widgets/gimpitemtreeview.c:54-111]()
- [app/widgets/gimplayertreeview.c:68-96]()
- [app/widgets/gimplayermodebox.c:1-50]()

## Layer Mode Implementation

Layer modes (Blending modes) determine how pixels from a layer are combined with the layers beneath it.
- **Enumeration**: `GimpLayerMode` is defined in the generated `gimpenums.h` [libgimp/meson.build:5-46]().
- **Logic**: Blending is handled by GEGL operations, with specific GIMP-side configurations for color spaces (linear vs. perceptual).
- **UI**: The `GimpLayerModeBox` widget allows users to select modes like Normal, Multiply, Screen, etc. [app/widgets/gimplayertreeview.c:79]().

Sources:
- [libgimp/meson.build:5-53]()
- [app/widgets/gimplayertreeview.c:77-80]()

## PDB and Action Callbacks

Operations are exposed via the Procedure Database (PDB) and the Action system. 

### PDB Registration
Internal procedures are registered during initialization:
- `register_layer_procs(pdb)` [app/pdb/internal-procs.c:79]()
- `register_channel_procs(pdb)` [app/pdb/internal-procs.c:44]()
- `register_drawable_filter_procs(pdb)` [app/pdb/internal-procs.c:50]()

### Action Mapping
User actions (e.g., clicking "New Layer") are mapped to command callbacks:
- `layers-new` -> `layers_new_cmd_callback` [app/actions/layers-actions.c:78-82]()
- `layers-duplicate` -> `layers_duplicate_cmd_callback` [app/actions/layers-actions.c:103-108]()
- `layers-merge-down` -> `layers_merge_down_cmd_callback` [app/actions/layers-actions.c:146-150]()

Sources:
- [app/pdb/internal-procs.c:35-100]()
- [app/actions/layers-actions.c:52-186]()
- [app/actions/layers-commands.c:101-150]()

---

# Page: Data Resources and Assets

# Data Resources and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/actions/gradient-editor-commands.c
- app/config/gimpconfig-file.c
- app/config/gimpconfig-file.h
- app/core/gimp-user-install.c
- app/core/gimpbrush.c
- app/core/gimpbrushgenerated.c
- app/core/gimpbrushgenerated.h
- app/core/gimpbuffer.c
- app/core/gimpdrawablefiltermask.c
- app/core/gimpdrawablefiltermask.h
- app/core/gimpgradient-save.c
- app/core/gimpgradient.c
- app/core/gimpgradient.h
- app/core/gimpobject.c
- app/core/gimpobject.h
- app/core/gimppalette-import.c
- app/core/gimppalette-load.c
- app/core/gimppalette-load.h
- app/core/gimppattern.c
- app/core/gimpviewable.c
- app/core/gimpviewable.h
- app/dialogs/palette-import-dialog.c
- app/tools/gimpfilteroptions.c
- app/tools/gimpfilteroptions.h
- app/widgets/gimpbrusheditor.c
- app/widgets/gimpgradienteditor.c
- app/widgets/gimpgradienteditor.h
- app/widgets/gimpview.c
- app/widgets/gimpviewrenderergradient.c
- build/windows/gimp.rc.in
- etc/sessionrc
- libgimpwidgets/gimpicons.h
- menus/tool-options-menu.ui
- tools/in-build-gimp.py
- tools/performance-log-coalesce.py
- tools/performance-log-deduce.py
- tools/performance-log-expand.py
- tools/performance-log-progressive-coalesce.py
- tools/performance-log-viewer.py

</details>



GIMP manages a wide variety of data resources including brushes, gradients, palettes, patterns, dynamics, and tool presets. These assets are handled by a specialized infrastructure that manages their discovery on disk, loading into memory, and presentation within the user interface.

## Resource Management Architecture

Resources in GIMP are typically subclasses of `GimpData`, which itself inherits from `GimpViewable` and `GimpObject`. This hierarchy allows resources to be serialized, tagged, and rendered as previews in the UI.

### Data Factory and Containers
The core of resource management is the `GimpDataFactory`. It is responsible for monitoring directories, handling the loading process, and maintaining `GimpContainer` instances that hold the active resources.

*   **`GimpData`**: Base class for all loadable resources [app/core/gimpgradient.c:100-102]().
*   **`GimpViewable`**: Provides the interface for generating previews and icons for resources [app/core/gimpviewable.h:33-36]().
*   **`GimpTagged`**: An interface implemented by resources to support the tagging system, allowing users to filter assets by keywords [app/core/gimpgradient.c:101-102]().

### Directory Structure and User Install
When GIMP starts for the first time, or after an upgrade, it performs a "user install" to set up the local resource directories. These directories are defined in `gimp-user-install.c` [app/core/gimp-user-install.c:93-118]().

| Resource Type | User Directory | System Directory |
| :--- | :--- | :--- |
| Brushes | `~/.config/GIMP/2.99/brushes` | `/usr/share/gimp/2.0/brushes` |
| Dynamics | `~/.config/GIMP/2.99/dynamics` | `/usr/share/gimp/2.0/dynamics` |
| Gradients | `~/.config/GIMP/2.99/gradients` | `/usr/share/gimp/2.0/gradients` |
| Palettes | `~/.config/GIMP/2.99/palettes` | `/usr/share/gimp/2.0/palettes` |
| Patterns | `~/.config/GIMP/2.99/patterns` | `/usr/share/gimp/2.0/patterns` |
| Tool Presets | `~/.config/GIMP/2.99/tool-presets` | `/usr/share/gimp/2.0/tool-presets` |

**Sources:** [app/core/gimp-user-install.c:93-118](), [app/core/gimpviewable.h:33-36]()

## Brushes and Patterns

Brushes (`GimpBrush`) and Patterns (`GimpPattern`) are image-based resources. 

### Patterns
`GimpPattern` objects contain a `GimpTempBuf` which holds the pixel data used for filling [app/core/gimppattern.c:104-105](). 
*   **Loading**: Handled via `gimppattern-load.c`.
*   **Previews**: The `gimp_pattern_get_new_preview` function scales the pattern's buffer to fit the requested UI size [app/core/gimppattern.c:143-154]().

### Brushes
Brushes can be simple bitmaps (`.gbr`), animated pipes (`.gih`), or parametric/generated brushes (`.vbr`).
*   **Parametric Brushes**: Represented by `GimpBrushGenerated`, which calculates the brush shape mathematically (hardness, aspect ratio, spikes) rather than storing pixels [app/core/gimpbrushgenerated.c:1-50]().

**Sources:** [app/core/gimppattern.c:104-154](), [app/core/gimppattern.h:1-30]()

## Gradients

Gradients in GIMP are represented by the `GimpGradient` class. They consist of a linked list of `GimpGradientSegment` structures [app/core/gimpgradient.c:77-80]().

### Segment Logic
Each segment defines:
1.  **Endpoints**: Left and right color.
2.  **Blending Function**: Linear, Curved, Sine, Sphere (Increasing/Decreasing), or Step [app/core/gimpgradient.c:86-97]().
3.  **Color Space**: RGB, sRGB, or CIE Lab [app/core/gimpgradient.c:106-110]().

### Data Flow: Gradient Rendering
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User selects Gradient Tool"]
        UI["Gradient Editor View"]
    end

    subgraph "Code Entity Space"
        Editor["gimp_gradient_editor_update()"]
        Obj["GimpGradient Object"]
        Seg["GimpGradientSegment"]
        Calc["gimp_gradient_get_color_at()"]
        Preview["gimp_gradient_get_new_preview()"]
    end

    User --> Editor
    Editor --> Preview
    Preview --> Calc
    Calc --> Seg
    Seg --> Obj
    Obj -- "Iterates Segments" --> Calc
```

**Sources:** [app/core/gimpgradient.c:77-110](), [app/widgets/gimpgradienteditor.c:128-130]()

## Palettes

GIMP supports a wide array of palette formats beyond its native `.gpl` format. The palette system is highly extensible, allowing for the import of assets from other creative suites.

### Supported Formats
The system detects and loads several third-party formats in `gimppalette-load.c` [app/core/gimppalette-load.h:24-37]():
*   **GPL**: GIMP Palette (Text-based).
*   **ACT/ACO/ASE/ACB**: Adobe Photoshop formats.
*   **PAL**: RIFF and JASC (Paint Shop Pro) formats.
*   **SBZ**: Swatchbooker.
*   **CSS**: Cascading Style Sheets.

### Palette Import Pipeline
GIMP can generate palettes from existing images or gradients via `gimppalette-import.c`.

```mermaid
graph LR
    subgraph "Import Sources"
        Img["GimpImage"]
        Grad["GimpGradient"]
        ExtFile["External File"]
    end

    subgraph "Logic: app/core/gimppalette-import.c"
        ImportGrad["gimp_palette_import_from_gradient()"]
        ImportImg["gimp_palette_import_create_image_palette()"]
        StoreCol["gimp_palette_import_store_colors()"]
    end

    subgraph "Result"
        PalObj["GimpPalette Object"]
    end

    Grad --> ImportGrad
    Img --> ImportImg
    ImportImg --> StoreCol
    StoreCol --> PalObj
    ImportGrad --> PalObj
    ExtFile --> PalObj
```

*   **Color Quantization**: When importing from an image, GIMP uses a hash table to count color occurrences (`ImgColors` struct) and limits the palette to a maximum number of entries (default 256, max 10,000) [app/core/gimppalette-import.c:43-102]().

**Sources:** [app/core/gimppalette-load.h:24-37](), [app/core/gimppalette-import.c:43-102](), [app/dialogs/palette-import-dialog.c:51-56]()

## Tool Presets and Dynamics

Tool presets (`GimpToolPreset`) store the state of a tool's options (e.g., brush size, opacity, flow) so they can be recalled. Paint dynamics (`GimpDynamics`) map input device variables (pressure, tilt, velocity) to tool outputs (opacity, size, color).

*   **Filter Options**: Managed via `GimpFilterOptions`, which allows resources like brushes to be applied to non-destructive filters [app/tools/gimpfilteroptions.h:1-40]().

## Resource Lifecycle

1.  **Discovery**: `GimpDataFactory` scans the paths defined in `gimprc`.
2.  **Validation**: For each file, the factory checks the magic header (e.g., "GIMP Palette" for `.gpl`) [app/core/gimppalette-load.c:116-122]().
3.  **Loading**: The specific load function (e.g., `gimp_palette_load`) parses the file and populates a `GimpData` object [app/core/gimppalette-load.c:90-95]().
4.  **UI Integration**: The resource is added to a `GimpContainer`, which triggers updates in `GimpContainerView` widgets (like the Brushes or Gradients dockable) [app/widgets/gimpgradienteditor.c:61-66]().
5.  **Persistence**: If a user modifies a resource (and it is not read-only), the `GimpDataClass->save` virtual function is called to write the changes back to the user's config directory [app/core/gimpgradient.c:130-131]().

**Sources:** [app/core/gimppalette-load.c:90-122](), [app/core/gimpgradient.c:130-131](), [app/widgets/gimpgradienteditor.c:61-66]()

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/display/display-enums.c
- app/display/display-enums.h
- app/display/gimpdisplay-foreach.c
- app/display/gimpdisplay-foreach.h
- app/display/gimpdisplayshell-grab.c
- app/display/gimpdisplayshell-grab.h
- app/display/gimpdisplayshell-tool-events.c
- app/display/gimpdisplayshell-tool-events.h
- app/display/gimpdisplayshell.c
- app/display/gimpdisplayshell.h
- app/display/gimpimagewindow.c
- app/display/gimpmodifiersmanager.c
- app/display/gimpmodifiersmanager.h
- app/gui/gui-unique.c
- app/gui/gui.c
- app/gui/meson.build
- app/gui/splash.c
- app/gui/themes.c
- app/gui/themes.h
- app/widgets/gimpcriticaldialog.c
- app/widgets/gimpwidgets-utils.c
- app/widgets/gimpwidgets-utils.h
- libgimpwidgets/gimpdialog.c

</details>



This document provides an overview of GIMP's User Interface (UI) system, detailing the core components that enable the creation, management, and interaction with GIMP's graphical interface. This page focuses on the framework that powers menus, actions, windows, and theme integration.

## Overview

GIMP's UI system is built on GTK (GIMP Toolkit) and consists of several interconnected subsystems:

1.  **Action and Menu System**: Framework for defining commands (GimpAction) and presenting them via XML-defined menus. For details, see [Action and Menu System](#3.1).
2.  **Widget System**: A library of custom widgets (libgimpwidgets) and specialized tree views for layers/channels. For details, see [Widget System](#3.2).
3.  **Theming System**: CSS-based styling mechanism for consistent visual appearance across light and dark variants. For details, see [Theming System](#3.3).
4.  **Preferences System**: Management of runtime configuration (gimprc) and the preferences dialog. For details, see [Preferences System](#3.4).
5.  **Display and Canvas**: The `GimpDisplayShell` which handles image rendering, tool events, and rulers. For details, see [Display and Canvas](#3.5).

## Architecture

### Component Hierarchy

```mermaid
graph TD
    subgraph "UI Framework"
        UIManager["GimpUIManager"]
        MenuModel["GimpMenuModel"]
        ActionGroups["GimpActionGroup"]
        Action["GimpAction"]
        
        subgraph "Menu Components"
            MenuShell["GimpMenuShell"]
            Menu["GimpMenu"]
            MenuBar["GimpMenuBar"]
        end
        
        subgraph "Action Types"
            ToggleAction["GimpToggleAction"]
            RadioAction["GimpRadioAction"]
            EnumAction["GimpEnumAction"]
        end
        
        subgraph "Window Components"
            ImageWindow["GimpImageWindow"]
            DisplayShell["GimpDisplayShell"]
            StatusBar["GimpStatusbar"]
        end
    end
    
    UIManager --> MenuModel
    UIManager --> ActionGroups
    ActionGroups --> Action
    
    Action --> ToggleAction
    Action --> EnumAction
    ToggleAction --> RadioAction
    
    MenuShell --> Menu
    MenuShell --> MenuBar
    
    MenuModel --> MenuShell
    
    UIManager --> ImageWindow
    ImageWindow --> DisplayShell
    DisplayShell --> StatusBar
```

Sources:
- [app/widgets/gimpuimanager.c:50-90]()
- [app/display/gimpimagewindow.c:118-150]()
- [app/display/gimpdisplayshell.h:48-118]()
- [app/widgets/gimpaction.c:50-80]()

### Information Flow: Input to Execution

```mermaid
sequenceDiagram
    participant User
    participant Shell as "GimpDisplayShell"
    participant Tool as "ToolManager"
    participant Action as "GimpAction"
    participant PDB as "ProcedureDB"
    
    User->>Shell: Mouse/Keyboard Event
    Shell->>Shell: gimp_display_shell_canvas_tool_events()
    Shell->>Tool: tool_manager_button_press_active()
    User->>Action: Menu/Shortcut Activation
    Action->>PDB: gimp_pdb_execute_procedure()
    PDB-->>Action: Result
    Action-->>User: UI Update
```

Sources:
- [app/display/gimpdisplayshell-tool-events.c:141-160]()
- [app/display/gimpdisplayshell-tool-events.c:450-500]()
- [app/widgets/gimpuimanager.c:750-780]()

## Action and Menu System

The action system provides the foundation for all user commands. Actions are organized into `GimpActionGroup` objects and managed by a `GimpUIManager`. GIMP uses an XML-based UI definition system to map these actions into `GimpMenuModel` structures.

- **GimpAction**: Represents a command with a label, icon, and sensitive state. [app/widgets/gimpaction.c:53-100]()
- **GimpUIManager**: The central hub for UI construction and action lookup. [app/widgets/gimpuimanager.c:70-100]()

For details, see [Action and Menu System](#3.1).

## Widget System

GIMP utilizes a specialized set of widgets beyond standard GTK controls to handle image-specific data.

- **libgimpwidgets**: A shared library containing color selectors, unit menus, and specialized dialogs like `GimpDialog`. [libgimpwidgets/gimpdialog.c:103-120]()
- **GimpDisplayShell**: The most complex widget, providing the canvas, rulers, and scrollbars. [app/display/gimpdisplayshell.c:120-160]()
- **GimpImageWindow**: The top-level window that manages the notebook of image displays and dockable areas. [app/display/gimpimagewindow.c:118-150]()

For details, see [Widget System](#3.2).

## Theming System

GIMP's theme engine is based on GTK's CSS infrastructure. It supports dynamic switching between light and dark variants and provides specific overrides for platform-specific behaviors (e.g., Windows immersive dark mode).

- **Theme Management**: Handled in `app/gui/themes.c`, which loads CSS providers for the screen. [app/gui/themes.c:101-108]()
- **Platform Integration**: Specialized code for Windows (`DWMWA_USE_IMMERSIVE_DARK_MODE`) and macOS title bar colors. [app/widgets/gimpwidgets-utils.c:28-48]()

For details, see [Theming System](#3.3).

## Preferences System

The preferences system manages user configuration via the `gimprc` file and provides a GUI for modifying `GimpCoreConfig` and `GimpGuiConfig`.

- **Initialization**: Preferences are loaded during the GUI startup sequence. [app/gui/gui.c:123-140]()
- **Configuration**: The `GimpGuiConfig` object tracks UI-specific settings like theme names and icon sizes. [app/gui/themes.c:93-100]()

For details, see [Preferences System](#3.4).

## Display and Canvas

The display system is responsible for rendering the image projectable onto the screen and handling user interaction via tools.

- **GimpDisplayShell**: Manages the viewport, zoom levels (`GimpZoomModel`), and coordinate transformations (image-to-display). [app/display/gimpdisplayshell.h:64-88]()
- **Event Handling**: `gimp_display_shell_tool_events.c` processes proximity, button, and motion events, delegating them to the active tool. [app/display/gimpdisplayshell-tool-events.c:94-115]()
- **Canvas Rendering**: Uses GEGL and Cairo to draw the image, selection (marching ants), and canvas items (guides, grids). [app/display/gimpdisplayshell.h:120-132]()

For details, see [Display and Canvas](#3.5).

## Multi-Instance Management

GIMP provides a "unique" GUI system to handle single-instance behavior, allowing files opened via the command line to be redirected to an already running GIMP process.

- **Win32**: Uses a hidden proxy window and `WM_COPYDATA`. [app/gui/gui-unique.c:170-185]()
- **Linux/DBus**: Uses a `GDBusObjectManagerServer`. [app/gui/gui-unique.c:82-88]()
- **macOS**: Uses `NSApplicationDelegate`. [app/gui/gui-unique.c:67-73]()

Sources:
- [app/gui/gui-unique.c:91-114]()

---

# Page: Action and Menu System

# Action and Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/actions/actions.c
- app/actions/actions.h
- app/actions/dialogs-actions.c
- app/actions/gradient-editor-actions.c
- app/actions/meson.build
- app/actions/palette-editor-actions.c
- app/actions/quick-mask-actions.c
- app/actions/text-editor-actions.c
- app/actions/tool-path-actions.c
- app/actions/tool-path-actions.h
- app/actions/tool-path-commands.c
- app/actions/tool-path-commands.h
- app/menus/menus.c
- app/menus/menus.h
- app/widgets/gimpaction.c
- app/widgets/gimpaction.h
- app/widgets/gimpactiongroup.c
- app/widgets/gimpactionimpl.c
- app/widgets/gimpactionimpl.h
- app/widgets/gimpmenu.c
- app/widgets/gimpmenu.h
- app/widgets/gimpmenubar.c
- app/widgets/gimpmenumodel.c
- app/widgets/gimpmenumodel.h
- app/widgets/gimpmenushell.c
- app/widgets/gimpmenushell.h
- app/widgets/gimpradioaction.c
- app/widgets/gimpradioaction.h
- app/widgets/gimptoggleaction.c
- app/widgets/gimptoggleaction.h
- app/widgets/gimptoolbar.c
- app/widgets/gimptoolbar.h
- app/widgets/gimpuimanager.c
- app/widgets/gimpuimanager.h
- menus/gradient-editor-menu.ui
- menus/meson.build
- menus/text-editor-toolbar.ui

</details>



This page documents GIMP's action and menu system, which provides the framework for user commands, keyboard shortcuts, and menu structures. This system handles the creation, organization, and management of all user-triggerable actions and their presentation in menus throughout the application.

For integration with plugins, see the [Procedure Database (PDB)](#2.2). For details about widgets used to build dialogs, see the [Widget System](#3.2).

## Overview

GIMP's action and menu system provides a comprehensive framework for defining executable commands and presenting them to users through menus. It's designed to:

1.  Define user-activatable commands with consistent properties.
2.  Organize actions into logical groups and hierarchical menus.
3.  Support keyboard shortcuts and UI sensitivity management.
4.  Allow for dynamic updates based on application state.

### System Architecture Overview

The following diagram illustrates the relationship between Natural Language concepts (like "Menus" and "Actions") and the specific Code Entities that implement them.

**Action and Menu Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        MenuDef["XML Menu Definition"]
        UserCmd["User Command"]
        Shortcut["Keyboard Shortcut"]
        Group["Action Grouping"]
    end

    subgraph "Code Entity Space"
        GimpUIManager["GimpUIManager"]
        GimpAction["GimpAction (Interface)"]
        GimpActionImpl["GimpActionImpl"]
        GimpActionGroup["GimpActionGroup"]
        GimpMenuModel["GimpMenuModel"]
        UI_Files["menus/*.ui"]
    end

    MenuDef -.-> UI_Files
    UI_Files --> GimpUIManager
    GimpUIManager --> GimpMenuModel
    UserCmd -.-> GimpAction
    GimpAction --> GimpActionImpl
    Shortcut -.-> GimpAction
    Group -.-> GimpActionGroup
    GimpActionGroup --> GimpAction
    GimpUIManager --> GimpActionGroup
```

Sources:
- [app/widgets/gimpaction.h:26-30]()
- [app/widgets/gimpactiongroup.h:26-30]()
- [app/widgets/gimpuimanager.h:46-50]()
- [app/widgets/gimpmenumodel.h:35-39]()

## Action System Architecture

### GimpAction Interface

The `GimpAction` interface defines the common API for all actions in GIMP. It inherits from `GimpObject` and provides methods for managing action properties, states, and activation. Unlike standard `GAction`, `GimpAction` carries additional metadata such as tooltips and color labels.

```mermaid
classDiagram
    class GimpAction {
        <<interface>>
        +activate(GVariant* value)
        +set_sensitive(gboolean sensitive, const gchar* reason)
        +set_visible(gboolean visible)
        +set_label(const gchar* label)
        +set_accels(const gchar** accels)
    }
    GimpObject <|-- GimpAction
    GimpAction <|-- GimpActionImpl
    GimpActionImpl <|-- GimpToggleAction
    GimpToggleAction <|-- GimpRadioAction
    GimpActionImpl <|-- GimpProcedureAction
```

Sources:
- [app/widgets/gimpaction.h:53-64]()
- [app/widgets/gimpaction.c:109-115]()
- [app/widgets/gimpactionimpl.c:91-94]()

Each `GimpAction` implementation provides the following core properties:

| Property | Type | Description |
| :--- | :--- | :--- |
| `label` | string | Human-readable label shown in menus [app/widgets/gimpaction.c:154-158]() |
| `short-label` | string | Shorter alternative label [app/widgets/gimpaction.c:160-164]() |
| `tooltip` | string | Explanatory text shown on hover [app/widgets/gimpaction.c:166-169]() |
| `icon-name` | string | Icon identifier to display in menus [app/widgets/gimpaction.c:171-175]() |
| `sensitive` | boolean | Whether the action is currently enabled [app/widgets/gimpaction.c:142-146]() |
| `visible` | boolean | Whether the action is currently visible [app/widgets/gimpaction.c:148-152]() |
| `context` | GimpContext | The execution context for the action [app/widgets/gimpaction.c:136-140]() |

### Toggle and Radio Actions

GIMP provides specialized action types for state-based functionality:

*   **GimpToggleAction**: Represents a boolean state that can be toggled on/off.
*   **GimpRadioAction**: Represents a member of a group where only one action can be active. The "state" of the group is the `value` associated with the active action [app/widgets/gimpradioaction.c:43-45]().

Sources:
- [app/widgets/gimptoggleaction.c:92-95]()
- [app/widgets/gimpradioaction.c:93-96]()

## Menu System Components

### GimpMenuModel

`GimpMenuModel` implements the `GMenuModel` interface. It auto-fills with data from `GimpAction` that isn't present in the standard `GAction` API (e.g., specific labels or visibility) [app/widgets/gimpmenumodel.c:46-49](). It synchronizes automatically with `GimpUIManager` for dynamic content and triggers `items-changed` signals when necessary [app/widgets/gimpmenumodel.c:51-55]().

Sources:
- [app/widgets/gimpmenumodel.c:43-55]()
- [app/widgets/gimpmenumodel.h:35-39]()

### Menu Widgets

GIMP implements custom menu widgets because standard `gtk_menu_new_from_model()` lacks tooltip support [app/widgets/gimpmenu.c:51-53]().

1.  **GimpMenuShell**: An interface for menu containers like `GimpMenu` and `GimpMenuBar` [app/widgets/gimpmenushell.c:70-72]().
2.  **GimpMenu**: The custom menu widget [app/widgets/gimpmenu.c:124-126]().
3.  **GimpMenuBar**: A custom menu bar [app/widgets/gimpmenubar.c:76-78]().

Sources:
- [app/widgets/gimpmenushell.c:70-72]()
- [app/widgets/gimpmenu.c:47-59]()

## UI Manager and Integration

### GimpUIManager

The `GimpUIManager` is the central component that coordinates actions, menus, and UI updates. It manages `GimpActionGroup` objects and parses UI definitions to build the menu hierarchy.

**UI Manager Data Flow**
```mermaid
graph LR
    subgraph "Initialization"
        XML["XML UI Files (menus/*.ui)"] --> GimpUIManager
    end
    
    subgraph "Execution"
        GimpUIManager -- "manages" --> GimpActionGroup
        GimpActionGroup -- "contains" --> GimpAction
        GimpAction -- "triggers" --> Callback["Action Callback"]
    end
    
    subgraph "Presentation"
        GimpUIManager -- "populates" --> GimpMenuModel
        GimpMenuModel -- "backs" --> GimpMenu
    end
```

Sources:
- [app/widgets/gimpuimanager.c:137-142]()
- [app/widgets/gimpuimanager.h:46-50]()

### Menu Definition and Loading

Menus are defined in `.ui` files located in the `menus/` directory. These are processed using `xsltproc` during the build to handle XIncludes and conditional logic (e.g., unstable menus) [menus/meson.build:74-90]().

The `menus_init()` function in `app/menus/menus.c` registers the primary menu managers, such as:
*   `<Image>`: The main image menubar [app/menus/menus.c:80-102]().
*   `<Layers>`: The layers dockable context menu [app/menus/menus.c:160-167]().
*   `<Toolbox>`: The toolbox menu [app/menus/menus.c:119-138]().

Sources:
- [app/menus/menus.c:68-184]()
- [menus/meson.build:3-37]()

## Action Registration

Actions are defined in static arrays and added to the system via `GimpActionGroup`. For example, `dialogs-actions.c` defines `dialogs_dockable_actions`, which maps action names like `dialogs-layers` to their icons, labels, and shortcuts [app/actions/dialogs-actions.c:44-82]().

### Action Entry Types

| Entry Type | Usage |
| :--- | :--- |
| `GimpActionEntry` | Standard stateless actions. |
| `GimpStringActionEntry` | Actions that pass a string parameter (e.g., opening a specific dialog) [app/actions/dialogs-actions.c:44](). |
| `GimpEnumActionEntry` | Actions based on an enum value. |
| `GimpProcedureActionEntry` | Actions that invoke a PDB procedure. |

Sources:
- [app/actions/dialogs-actions.c:44-210]()
- [app/widgets/gimpactiongroup.c:37-45]()

### Keyboard Accelerators

Accelerators are managed through `GimpAction`. The system supports:
*   `gimp_action_get_accels()`: Retrieves current shortcuts [app/widgets/gimpaction.c:619-623]().
*   `gimp_action_get_default_accels()`: Retrieves factory defaults [app/widgets/gimpaction.c:612-617]().
*   `accels-changed` signal: Emitted when shortcuts are modified [app/widgets/gimpaction.c:126-134]().

Sources:
- [app/widgets/gimpaction.c:126-134]()
- [app/widgets/gimpaction.h:114-122]()

## Implementation Details

### Action Sensitivity

Sensitivity is managed via `gimp_action_set_sensitive()`. A unique feature in GIMP is the ability to provide a `disable_reason`, which can be displayed to the user to explain why an action is unavailable [app/widgets/gimpaction.c:475-478]().

Sources:
- [app/widgets/gimpaction.c:475-515]()
- [app/widgets/gimpaction.h:107-112]()

### Menu Shell Updates

When the underlying `GMenuModel` changes, `GimpMenuShell` (implemented by `GimpMenu`) handles the `items-changed` signal to rebuild the widget hierarchy [app/widgets/gimpmenushell.c:149-152]().

Sources:
- [app/widgets/gimpmenushell.c:123-153]()
- [app/widgets/gimpmenu.c:74-83]()

---

# Page: Widget System

# Widget System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/actions/items-actions.c
- app/actions/quick-mask-commands.c
- app/actions/window-commands.c
- app/dialogs/channel-options-dialog.c
- app/dialogs/channel-options-dialog.h
- app/dialogs/item-options-dialog.c
- app/dialogs/item-options-dialog.h
- app/dialogs/layer-options-dialog.h
- app/dialogs/quit-dialog.c
- app/dialogs/stroke-dialog.c
- app/widgets/gimpcolordisplaytype.c
- app/widgets/gimpcolordisplaytype.h
- app/widgets/gimpimagesaveview.c
- app/widgets/gimppivotselector.c
- app/widgets/gimprow-utils.c
- app/widgets/gimprow-utils.h
- app/widgets/gimprow.c
- app/widgets/gimprow.h
- app/widgets/gimprowimage.c
- app/widgets/gimprowimage.h
- app/widgets/gimprowimagesave.c
- app/widgets/gimprowimagesave.h
- app/widgets/gimprowseparator.c
- app/widgets/gimprowseparator.h
- app/widgets/gimprowsettings.c
- app/widgets/gimprowsettings.h
- app/widgets/gimpsettingseditor.c
- app/widgets/gimpstrokeeditor.c
- app/widgets/meson.build
- app/widgets/widgets-types.h
- libgimpwidgets/gimpcairo-utils.h
- libgimpwidgets/gimpfilechooser.c
- libgimpwidgets/gimpfilechooser.h
- libgimpwidgets/gimppropwidgets.c
- libgimpwidgets/gimppropwidgets.h
- libgimpwidgets/gimpspinscale.c
- libgimpwidgets/gimpspinscale.h
- libgimpwidgets/gimpwidgets.def
- libgimpwidgets/gimpwidgets.h
- libgimpwidgets/gimpwidgetstypes.h
- libgimpwidgets/gimpwidgetsutils.c
- libgimpwidgets/gimpwidgetsutils.h
- themes/Default/common-dark.css
- themes/Default/common-light.css
- themes/Default/common.css
- themes/Default/gimp-dark.css
- themes/Default/meson.build
- themes/System/gimp.css

</details>



The GIMP Widget System is a comprehensive framework that provides specialized UI components for both GIMP's internal application interface and for plugins to create consistent user interfaces. This system extends GTK with GIMP-specific widgets, views, and dialogs while maintaining a unified appearance and behavior throughout the application.

For information about custom dialogs for plugins, see [Dialog System](#3.2.2).

## Overview of the Widget System

GIMP's widget system consists of several major components:

1.  **libgimpwidgets**: A shared library providing core custom widgets like `GimpSpinScale`, `GimpColorButton`, and `GimpChainButton`.
2.  **Prop Widgets**: Automatic bindings between `GObject` properties and UI widgets, defined in `gimppropwidgets.c`.
3.  **Container Views**: Interface components that display collections of GIMP objects (layers, channels, brushes, etc.).
4.  **The GimpRow System**: A modern `GtkListBoxRow`-based system for displaying items in lists with rich interaction.
5.  **Item Tree Views**: Specialized views for layers, channels, and other document items.

### Widget System Architecture

```mermaid
graph TD
    subgraph "GTK Foundation"
        GTK["GTK Widget System"]
    end
    
    subgraph "GIMP Widget System"
        subgraph "libgimpwidgets (Shared)"
            PropWidgets["GimpPropWidgets"]
            SpinScale["GimpSpinScale"]
            ColorSelector["GimpColorSelector"]
        end

        subgraph "App-Side Widgets"
            GimpRow["GimpRow System"]
            ContainerView["GimpContainerView Interface"]
            TreeView["GimpContainerTreeView"]
            ItemTreeView["GimpItemTreeView"]
        end
        
        subgraph "Plugin UI"
            ProcDialog["GimpProcedureDialog"]
        end
    end
    
    GTK --> PropWidgets
    GTK --> GimpRow
    GTK --> SpinScale
    GTK --> ContainerView
    
    PropWidgets --> ProcDialog
    ContainerView --> TreeView
    TreeView --> ItemTreeView
```

Sources:
- [libgimpwidgets/gimppropwidgets.c:38-43]()
- [app/widgets/gimprow.c:138-142]()
- [libgimpwidgets/gimpspinscale.c:138-140]()
- [app/widgets/gimpcontainerview.c:77-80]()

## The PropWidgets System

The `GimpPropWidgets` system (found in `libgimpwidgets/gimppropwidgets.c`) provides a set of constructor functions that create GTK widgets and automatically bind them to `GObject` properties using `GBinding`.

| Widget Constructor | Property Type | Description |
| :--- | :--- | :--- |
| `gimp_prop_check_button_new()` | `G_TYPE_PARAM_BOOLEAN` | Creates a `GtkCheckButton` bound to a boolean property. |
| `gimp_prop_spin_scale_new()` | `G_TYPE_PARAM_DOUBLE` | Creates a `GimpSpinScale` for numeric ranges. |
| `gimp_prop_entry_new()` | `G_TYPE_PARAM_STRING` | Creates a `GtkEntry` bound to a string property. |
| `gimp_prop_enum_combo_box_new()` | `G_TYPE_PARAM_ENUM` | Creates a combo box for selecting enum values. |

When a property value changes in the underlying configuration object (e.g., `GimpCoreConfig`), the widget updates automatically, and vice-versa.

Sources:
- [libgimpwidgets/gimppropwidgets.c:117-171]()
- [libgimpwidgets/gimppropwidgets.c:195-199]()

## The GimpRow System

The `GimpRow` system is a newer addition to the GIMP UI, replacing older tree-view based lists in several areas (like the Quit/Close All dialog). It inherits from `GtkListBoxRow` and is designed to display a `GimpViewable` object with an icon and label.

### Row Mapping Logic

The function `gimp_row_type_from_viewable` determines which specific row subclass to use based on the data type:

```mermaid
graph LR
    Viewable["GimpViewable Object"] --> Logic{"gimp_row_type_from_viewable"}
    Logic -->|GIMP_IS_IMAGE| R_Img["GimpRowImage"]
    Logic -->|GIMP_IS_DRAWABLE_FILTER| R_DF["GimpRowDrawableFilter"]
    Logic -->|GIMP_IS_SETTINGS| R_Set["GimpRowSettings"]
    Logic -->|GIMP_IS_DEVICE_INFO| R_Dev["GimpRowDeviceInfo"]
```

### Key Components:
- **GimpRow**: Base class handling the icon, view, and label [app/widgets/gimprow.c:63-79]().
- **GimpRowImageSave**: A specialized row used in the `QuitDialog` to show dirty images and their save status [app/widgets/gimprowimagesave.c]().
- **GimpRowUtils**: Helper functions like `gimp_row_create_for_container_view()` to instantiate rows for specific UI contexts [app/widgets/gimprow-utils.c:94-111]().

Sources:
- [app/widgets/gimprow.h:25-28]()
- [app/widgets/gimprow-utils.c:43-81]()
- [app/dialogs/quit-dialog.c:41-45]()

## Specialized Custom Widgets

### GimpSpinScale
A hybrid widget combining a numeric entry with a horizontal scale (slider) drawn inside the entry's background. It is used extensively in tool options for properties like Opacity and Size.
- It uses a `PangoLayout` to render labels and values [libgimpwidgets/gimpspinscale.c:76]().
- It supports "relative change" (dragging) and "pointer warping" [libgimpwidgets/gimpspinscale.c:78-85]().
- Styled via CSS selectors like `GimpSpinScale entry progress` [themes/System/gimp.css:127-138]().

### Color Selectors
GIMP provides a complex color selection system including:
- **GimpColorSelection**: The main container for color choosing [libgimpwidgets/gimpwidgets.def:125]().
- **GimpColorNotebook**: A tabbed interface for different color models (RGB, CMYK, etc.) [themes/System/gimp.css:28-30]().
- **GimpColorScales**: Specialized sliders for individual color channels [themes/System/gimp.css:43-44]().

Sources:
- [libgimpwidgets/gimpspinscale.c:158-164]()
- [themes/Default/common.css:179-183]()

## Container View and Item Tree Views

GIMP uses a hierarchical system for managing lists of complex items (layers, brushes, etc.).

- **GimpContainerView**: An interface for widgets that display a `GimpContainer` [app/widgets/gimpcontainerview.c]().
- **GimpItemTreeView**: A specialized tree view for GIMP items (Layers, Channels, Paths). It manages visibility (the "eye" icon), locking, and color tags.

For details on the specific implementations for layers and channels, see [Tree View Widgets](#3.2.1).

Sources:
- [app/widgets/gimpitemtreeview.h:75-128]()
- [app/widgets/widgets-types.h:93-99]()

## Theming and CSS

The widget system is deeply integrated with GTK's CSS theming. GIMP defines custom CSS properties and style classes to control the appearance of its specialized widgets.

- **Global Styles**: Defined in `themes/System/gimp.css`.
- **Theme Variants**: Light and dark specific styles are found in `themes/Default/common-light.css` and `common-dark.css`.
- **Widget Specific CSS**: CSS targets like `GimpDock .view:drop(active)` handle visual feedback for drag-and-drop operations [themes/Default/common.css:80-83]().

Sources:
- [themes/Default/common.css:1-7]()
- [themes/System/gimp.css:3-22]()

---

# Page: Tree View Widgets

# Tree View Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/actions/actions-types.h
- app/actions/items-actions.c
- app/actions/palettes-commands.c
- app/actions/quick-mask-commands.c
- app/core/gimpdrawable-filters.c
- app/core/gimpdrawable-filters.h
- app/dialogs/channel-options-dialog.c
- app/dialogs/channel-options-dialog.h
- app/dialogs/item-options-dialog.c
- app/dialogs/item-options-dialog.h
- app/dialogs/layer-options-dialog.h
- app/dialogs/path-export-dialog.c
- app/dialogs/path-import-dialog.c
- app/dialogs/path-options-dialog.c
- app/widgets/gimpchanneltreeview.c
- app/widgets/gimpcontainerbox.c
- app/widgets/gimpcontainertreeview-private.h
- app/widgets/gimpcontainertreeview.c
- app/widgets/gimpcontainertreeview.h
- app/widgets/gimpdrawabletreeview-filters.c
- app/widgets/gimpdrawabletreeview.c
- app/widgets/gimpdrawabletreeview.h
- app/widgets/gimpitemtreeview.c
- app/widgets/gimpitemtreeview.h
- app/widgets/gimplayertreeview.c
- app/widgets/gimppathtreeview.c
- libgimpwidgets/gimpcairo-utils.h
- libgimpwidgets/gimpfilechooser.c
- libgimpwidgets/gimpfilechooser.h
- libgimpwidgets/gimppropwidgets.c
- libgimpwidgets/gimppropwidgets.h
- libgimpwidgets/gimpwidgets.def
- libgimpwidgets/gimpwidgets.h
- libgimpwidgets/gimpwidgetstypes.h
- libgimpwidgets/gimpwidgetsutils.c
- libgimpwidgets/gimpwidgetsutils.h

</details>



This page documents the GIMP tree view widget system, which provides hierarchical list views for layers, channels, and paths in the GIMP interface. These specialized tree views are central components in GIMP's dockable panel system, allowing users to visualize, select, and manipulate image components through a consistent interface.

For information about containers in general, see [Core Architecture](#2) and for detailed information about the Item system, see [Image System](#2.1).

## Architecture Overview

The tree view widget system in GIMP follows a layered architecture with interfaces, base implementations, and specialized views. It heavily utilizes the `GimpContainerView` interface to abstract data source management.

### Class Hierarchy and Interfaces

```mermaid
classDiagram
    class GimpContainerView {
        <<interface>>
        +set_container(container)
        +set_context(context)
        +insert_item(viewable, index)
        +remove_item(viewable)
    }
    
    class GimpContainerTreeView {
        -GtkTreeView view
        -GimpContainerTreeStore model
        +drop_possible()
        +drop_viewables()
    }
    
    class GimpItemTreeView {
        -GimpImage image
        -GtkWidget options_box
        -GtkCellRenderer eye_cell
        -GtkCellRenderer lock_cell
        +set_image(image)
        +get_lock_box()
    }
    
    class GimpDrawableTreeView {
        -GtkCellRenderer filters_cell
        +filters_changed()
    }
    
    class GimpLayerTreeView {
        -GtkWidget layer_mode_box
        -GtkAdjustment opacity_adjustment
        -GtkCellRenderer mask_cell
    }
    
    class GimpChannelTreeView {
        -GtkWidget color_tag_combo
    }

    class GimpPathTreeView {
        -GtkWidget to_selection_button
    }
    
    GimpContainerView <|.. GimpContainerTreeView : implements
    GimpContainerTreeView <|-- GimpItemTreeView : extends
    GimpItemTreeView <|-- GimpDrawableTreeView : extends
    GimpDrawableTreeView <|-- GimpLayerTreeView : extends
    GimpItemTreeView <|-- GimpChannelTreeView : extends
    GimpItemTreeView <|-- GimpPathTreeView : extends
```

Sources:
- [app/widgets/gimpcontainerview.h:39-92]()
- [app/widgets/gimpcontainertreeview.h:38-55]()
- [app/widgets/gimpitemtreeview.h:42-65]()
- [app/widgets/gimpdrawabletreeview.h:38-54]()
- [app/widgets/gimplayertreeview.h:38-54]()
- [app/widgets/gimppathtreeview.c:69-72]()

## GimpItemTreeView: The Core Item Manager

`GimpItemTreeView` is the primary base class for managing `GimpItem` objects (Layers, Channels, and Paths). It handles the synchronization between the `GimpImage` state and the UI.

### Key Data Flow: Image Flush
When an image changes (e.g., visibility toggled), the tree view must synchronize. This is handled via `gimp_item_tree_view_image_flush`.

```mermaid
sequenceDiagram
    participant Core as GimpImage
    participant View as GimpItemTreeView
    participant Model as GimpContainerTreeStore

    Core->>View: "flush" signal
    View->>View: gimp_item_tree_view_image_flush()
    View->>View: gimp_item_tree_view_image_flush_idle()
    View->>Model: update cell renderers (eye, lock, color tags)
```

Sources:
- [app/widgets/gimpitemtreeview.c:153-158]()
- [app/widgets/gimpitemtreeview.c:1158-1188]()
- [app/widgets/gimpitemtreeview.c:1200-1234]()

### Model Columns
`GimpItemTreeView` defines several internal columns within the `GtkTreeModel` to track item state independently of the thumbnail.

| Variable Name | Role | File Reference |
| :--- | :--- | :--- |
| `model_column_visible` | Boolean for item visibility (eye icon) | [app/widgets/gimpitemtreeview.c:95]() |
| `model_column_locked` | Boolean for item lock status | [app/widgets/gimpitemtreeview.c:97]() |
| `model_column_color_tag` | Color tag associated with the item | [app/widgets/gimpitemtreeview.c:99]() |

## Specialized Implementations

### GimpLayerTreeView
Specializes in managing `GimpLayer` objects. It introduces specific UI elements for layer compositing.

- **Layer Mode & Opacity**: Managed via `layer_mode_box` and `opacity_adjustment` [app/widgets/gimplayertreeview.c:79-80]().
- **Layer Masks**: Uses `model_column_mask` to display a secondary thumbnail for masks [app/widgets/gimplayertreeview.c:84]().
- **Floating Selections**: Automatically handles the "Anchor" button state based on whether the active layer is a floating selection [app/widgets/gimplayertreeview.c:81]().

### GimpDrawableTreeView & Filter Management
`GimpDrawableTreeView` serves as the base for items that can have non-destructive filters (Layers and Channels).

- **Filter Stack**: It manages the connection to `gimp_drawable_get_filters()` [app/core/gimpdrawable-filters.c:66-71]().
- **Filter Editor Popover**: A specialized UI for managing the GEGL filter stack on a drawable, triggered by clicking the filter column [app/widgets/gimpdrawabletreeview-filters.c:122-180]().

```mermaid
graph LR
    subgraph "Filter Interaction"
        Cell[GtkCellRendererToggle] -- "clicked" --> Callback[gimp_drawable_tree_view_filters_cell_clicked]
        Callback --> Editor[_gimp_drawable_tree_view_filter_editor_show]
        Editor --> Popover[GtkPopover]
    end
    
    subgraph "Core Update"
        Popover -- "Raise/Lower" --> CoreFunc[gimp_drawable_raise_filter]
        CoreFunc -- "Undo Push" --> Undo[gimp_image_undo_push_filter_reorder]
    end
```

Sources:
- [app/widgets/gimpdrawabletreeview.c:115-119]()
- [app/widgets/gimpdrawabletreeview-filters.c:122-134]()
- [app/core/gimpdrawable-filters.c:199-231]()

### GimpPathTreeView
Handles `GimpPath` (vectors). It differs from drawables as it lacks opacity/modes but includes specialized selection logic.

- **Selection Buttons**: Adds `to_selection_button` and `to_path_button` to the editor footer [app/widgets/gimppathtreeview.c:151-172]().
- **SVG Drag and Drop**: Implements `gimp_path_tree_view_drop_svg` to allow importing paths from external SVG data [app/widgets/gimppathtreeview.c:58-62]().

## UI Infrastructure: GimpPropWidgets

The tree view options areas (like layer opacity or lock toggles) use the `GimpPropWidgets` system to bind UI widgets directly to `GObject` properties.

- **Property Binding**: Functions like `gimp_prop_check_button_new` create a widget and use `g_object_bind_property` to keep the UI and core object in sync bidirectionally [libgimpwidgets/gimppropwidgets.c:103-171]().
- **Tooltips**: Automatically fetches tooltips from the property's "blurb" [libgimpwidgets/gimppropwidgets.c:160-162]().

Sources:
- [libgimpwidgets/gimppropwidgets.c:103-171]()
- [libgimpwidgets/gimppropwidgets.h:34-36]()

## Summary of Button Actions

The `GimpItemTreeViewClass` defines a set of action names that are mapped to the buttons in the dockable footer.

| Action Type | Path Tree View Action | Layer Tree View Action |
| :--- | :--- | :--- |
| **New** | `paths-new` | `layers-new` |
| **Raise** | `paths-raise` | `layers-raise` |
| **Lower** | `paths-lower` | `layers-lower` |
| **Duplicate** | `paths-duplicate` | `layers-duplicate` |
| **Delete** | `paths-delete` | `layers-delete` |

Sources:
- [app/widgets/gimppathtreeview.c:97-104]()
- [app/widgets/gimplayertreeview.c:215-225]()
- [app/widgets/gimpitemtreeview.c:89-93]()

---

# Page: Dialog System

# Dialog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/app.c
- app/app.h
- app/config/gimpconfig-dump.c
- app/config/gimpcoreconfig.c
- app/config/gimpcoreconfig.h
- app/config/gimpguiconfig.c
- app/config/gimpguiconfig.h
- app/config/gimprc-blurbs.h
- app/core/gimp-batch.h
- app/dialogs/preferences-dialog.c
- app/dialogs/welcome-dialog.c
- app/display/gimpdisplayshell-callbacks.c
- app/gimp-update.c
- app/gimp-update.h
- app/operations/gimpoperationsettings.c
- app/operations/gimpoperationsettings.h
- app/plug-in/gimppluginmanager-call.c
- app/widgets/gimpcoloreditor.c
- app/widgets/gimpcoloreditor.h
- etc/gimprc.in
- libgimp/gimpexportproceduredialog.c
- libgimp/gimpexportproceduredialog.h
- libgimp/gimpproceduredialog.c
- libgimp/gimpproceduredialog.h
- libgimp/gimpui.c
- libgimp/gimpui.def
- libgimp/gimpui.h
- libgimp/gimpuitypes.h
- libgimp/gimpvectorloadproceduredialog.c
- libgimp/gimpvectorloadproceduredialog.h
- libgimpwidgets/gimpcolorarea.c
- libgimpwidgets/gimpcolorhexentry.c
- libgimpwidgets/gimpcolorhexentry.h
- libgimpwidgets/gimpcolornotebook.c
- libgimpwidgets/gimpcolornotebook.h
- libgimpwidgets/gimpcolorscale.c
- libgimpwidgets/gimpcolorscale.h
- libgimpwidgets/gimpcolorscales.c
- libgimpwidgets/gimpcolorselect.c
- libgimpwidgets/gimpcolorselection.c
- libgimpwidgets/gimpcolorselection.h
- libgimpwidgets/gimpcolorselector.c
- libgimpwidgets/gimpcolorselector.h
- libgimpwidgets/gimpdialog.h
- libgimpwidgets/gimplabelspin.c

</details>



## Purpose and Scope

The Dialog System in GIMP provides a standardized framework for creating and managing dialogs. It encompasses the core preferences system, specialized application dialogs (like the Welcome and About dialogs), and the infrastructure for plugin interfaces. For plugins, the `GimpProcedureDialog` system automatically generates appropriate widgets based on procedure parameters, providing common features like help buttons, reset functionality, and settings management.

## Core Dialog Infrastructure

GIMP dialogs are built upon a hierarchy of specialized classes, extending GTK's native dialog functionality to provide GIMP-specific behaviors like help integration and transient window management.

### Class Hierarchy

```mermaid
classDiagram
    class GtkDialog {
        <<GTK Entity>>
    }
    class GimpDialog {
        <<libgimpwidgets>>
        +gimp_dialog_new()
        +gimp_dialog_run()
    }
    class GimpProcedureDialog {
        <<libgimp>>
        -GimpProcedureDialogPrivate* priv
        +gimp_procedure_dialog_new()
        +gimp_procedure_dialog_run()
        +gimp_procedure_dialog_fill()
    }
    class GimpExportProcedureDialog {
        <<libgimp>>
        +gimp_export_procedure_dialog_new()
    }
    class GimpVectorLoadProcedureDialog {
        <<libgimp>>
        +gimp_vector_load_procedure_dialog_new()
    }

    GtkDialog <|-- GimpDialog
    GimpDialog <|-- GimpProcedureDialog
    GimpProcedureDialog <|-- GimpExportProcedureDialog
    GimpProcedureDialog <|-- GimpVectorLoadProcedureDialog
```

**Sources:**
- [libgimpwidgets/gimpdialog.h:34-52]()
- [libgimp/gimpproceduredialog.h:33-62]()
- [libgimp/gimpexportproceduredialog.h:33-34]()
- [libgimp/gimpvectorloadproceduredialog.h:33-34]()

## GimpProcedureDialog System

The `GimpProcedureDialog` is the primary interface for GIMP plugins. It maps `GimpProcedure` parameters to UI widgets via a `GimpProcedureConfig` object.

### Internal Data Structures

The dialog maintains internal state to manage widget mappings, mnemonics, and sensitivity rules.

```mermaid
classDiagram
    class GimpProcedureDialogPrivate {
        +GimpProcedure* procedure
        +GimpProcedureConfig* config
        +GimpProcedureConfig* initial_config
        +GHashTable* widgets
        +GHashTable* mnemonics
        +GHashTable* sensitive_data
        +GtkSizeGroup* label_group
        +gboolean fill_started
    }
    GimpProcedureDialog *-- GimpProcedureDialogPrivate
```

**Sources:**
- [libgimp/gimpproceduredialog.c:55-74]()
- [libgimp/gimpproceduredialog.c:145-146]()

### Widget Generation and Mapping

The system uses `gimp_procedure_dialog_get_widget()` to automatically instantiate widgets based on the `GParamSpec` of the procedure's properties.

| Parameter Type | Logic Handler | Primary Widget Type |
| :--- | :--- | :--- |
| `GParamBoolean` | `gimp_prop_check_button_new` | `GtkCheckButton` |
| `GParamInt` / `Double` | `gimp_prop_spin_scale_new` | `GimpSpinScale` |
| `GParamEnum` | `gimp_prop_int_combo_box_new` | `GimpIntComboBox` |
| `GimpParamColor` | `gimp_prop_color_button_new` | `GimpColorButton` |
| `GimpParamResource` | `gimp_prop_resource_chooser_new` | `GimpResourceChooser` |

**Sources:**
- [libgimp/gimpproceduredialog.c:681-918]()
- [libgimp/gimpproceduredialog.c:1040-1070]()

## Core Application Dialogs

GIMP includes several complex internal dialogs that manage global state and user onboarding.

### Preferences Dialog
The preferences dialog ([app/dialogs/preferences-dialog.c]()) is a massive multi-page interface generated from `GimpGuiConfig` and `GimpCoreConfig`. It uses `GimpPrefsBox` as the primary container.

- **Data Flow:** When a user changes a setting, it is applied to a copy of the configuration. Upon "OK", the settings are merged into the main `Gimprc` object and saved to disk.
- **Reset Logic:** Supports resetting individual pages (Folders, Color Management) or all defaults via `RESPONSE_RESET`.

**Sources:**
- [app/dialogs/preferences-dialog.c:89-166]()
- [app/dialogs/preferences-dialog.c:96-103]()
- [app/config/gimprc-blurbs.h:1-150]()

### Welcome Dialog
Introduced in GIMP 3.0, the Welcome Dialog ([app/dialogs/welcome-dialog.c]()) provides a landing page for new users.

- **Pages:**
  - **Welcome:** General introduction and splash.
  - **Personalize:** Quick access to theme and icon settings.
  - **Contribute:** Links to documentation and donation pages.
  - **Create:** Recent files and new image templates.
  - **Release Notes:** Highlights of the current version.

**Sources:**
- [app/dialogs/welcome-dialog.c:79-95]()
- [app/dialogs/welcome-dialog.c:133-161]()

## Layout and Sensitivity Management

### Automated Layouts
The system provides "Fill" functions to organize widgets without manual GTK container management.

| Function | Container Created |
| :--- | :--- |
| `gimp_procedure_dialog_fill_box()` | `GtkBox` |
| `gimp_procedure_dialog_fill_notebook()` | `GtkNotebook` |
| `gimp_procedure_dialog_fill_frame()` | `GtkFrame` |
| `gimp_procedure_dialog_fill_expander()` | `GtkExpander` |

**Sources:**
- [libgimp/gimpproceduredialog.h:119-145]()
- [libgimp/gimpproceduredialog.c:1158-1200]()

### Property Sensitivity
Dialogs can define dependencies between properties. For example, a "Compression" slider can be automatically disabled if "Enable Compression" is unchecked.

```c
// Example logic in gimpproceduredialog.c
gimp_procedure_dialog_set_sensitive (dialog, "compression-level", 
                                    TRUE, config, "use-compression", FALSE);
```

**Sources:**
- [libgimp/gimpproceduredialog.c:1382-1400]()
- [libgimp/gimpproceduredialog.h:163-175]()

## Update and Versioning Integration

The dialog system integrates with `gimp-update.c` to notify users of new releases. This logic often triggers the "Release Notes" page in the Welcome Dialog or the "About" dialog.

```mermaid
flowchart TD
    startup["app_run()"] --> check["gimp_update_known()"]
    check --> json["Parse gimp.org/tars/gimp_versions.json"]
    json --> config["Update GimpCoreConfig last-known-release"]
    config --> ui["Trigger Welcome/About Dialog"]
```

**Sources:**
- [app/gimp-update.c:99-162]()
- [app/gimp-update.c:165-200]()
- [app/app.c:196-240]()

## Specialized Plugin Dialogs

### Export Procedure Dialog
Used by file export plugins (e.g., JPEG, PNG). It includes a standard "Metadata" section handled by `gimp_export_procedure_dialog_add_metadata()`.

**Sources:**
- [libgimp/gimpexportproceduredialog.c:109-150]()
- [libgimp/gimpexportproceduredialog.h:43-55]()

### Vector Load Procedure Dialog
Specialized for SVG and other vector formats. It provides a resolution/size entry and preview logic specifically for scaling vector data during import.

**Sources:**
- [libgimp/gimpvectorloadproceduredialog.c:77-120]()
- [libgimp/gimpvectorloadproceduredialog.h:38-45]()

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/actions/window-commands.c
- app/dialogs/stroke-dialog.c
- app/widgets/gimppivotselector.c
- app/widgets/gimpstrokeeditor.c
- libgimpwidgets/gimpspinscale.c
- libgimpwidgets/gimpspinscale.h
- themes/Default/common-dark.css
- themes/Default/common-light.css
- themes/Default/common.css
- themes/Default/gimp-dark.css
- themes/Default/meson.build
- themes/System/gimp.css

</details>



This document describes GIMP's theming system, which controls the visual appearance of the application interface. For information about the Widget System, see [Widget System](#3.2). For information about Preferences including theme selection, see [Preferences System](#3.4).

## Overview of the Theming System

GIMP's theming system uses CSS to style the GTK interface, allowing for consistent visual appearance across the application while supporting different theme variants (light, dark, etc.). The theming system consists of CSS files, color definitions, and UI assets, organized in a hierarchical structure.

The GIMP theming system provides:
- Multiple built-in theme variants (Light, Dark, Gray) via the `Default` theme [themes/Default/meson.build:3-6]().
- A `System` theme that follows OS-level styling while applying GIMP-specific widget adjustments [themes/System/gimp.css:1-22]().
- Integration with GTK's CSS styling mechanism, including support for symbolic icons [themes/System/gimp.css:4]().

Sources: [themes/Default/common.css:1-10](), [themes/Default/gimp-dark.css:1-8](), [themes/System/gimp.css:1-22]()

## Theme Architecture

The GIMP theming system uses a layered approach where styling is organized into different CSS files with clear inheritance patterns.

```mermaid
flowchart TD
    subgraph "Theme Architecture"
        System["System Theme (Base)"]
        Common["Common CSS (shared styles)"]
        Variants["Theme Variants (Light/Dark/Gray)"]
        SpecificCSS["Element-specific Styling"]
        Assets["Theme Assets (SVGs, etc.)"]
    
        System --> Common
        Common --> Variants
        Variants --> SpecificCSS
        Assets --> SpecificCSS
    end
```

Sources: [themes/Default/common.css:17-18](), [themes/Default/common-dark.css:11](), [themes/Default/common-light.css:11](), [themes/Default/gimp-dark.css:64]()

### Theme Directory Structure

The theme files are organized in a specific directory structure that separates different themes and their components.

```mermaid
graph TD
    subgraph "Theming Directory Structure"
        Themes["themes/"]
        Default["Default/"]
        System["System/"]
        UI["ui/"]
        CSS["CSS Files"]
        UIAssets["UI Assets (SVGs)"]
        
        Themes --> Default
        Themes --> System
        Default --> UI
        Default --> CSS
        UI --> UIAssets
        System --> CSS
    end
```

Sources: [themes/Default/meson.build:1-9](), [themes/Default/ui/meson.build:1-7]() (implied by directory structure)

## CSS Structure and Inheritance

GIMP's theming system uses a hierarchical CSS structure with base styles that are extended by theme-specific CSS files.

```mermaid
flowchart TD
    subgraph "CSS Inheritance"
        SystemBase["System/gimp.css (Base Styles)"]
        CommonCSS["common.css (Shared Styles)"]
        CommonDark["common-dark.css"]
        CommonLight["common-light.css"]
        GimpDark["gimp-dark.css (Dark Theme Colors)"]
        GimpLight["gimp-light.css (Light Theme Colors)"]
        
        SystemBase --"imported by"--> CommonCSS
        CommonCSS --"imported by"--> CommonDark
        CommonCSS --"imported by"--> CommonLight
        GimpDark --"imports"--> CommonDark
        GimpLight --"imports"--> CommonLight
    end
```

The CSS inheritance works as follows:
1. `themes/System/gimp.css` provides base styles and GIMP-specific GTK property overrides (e.g., `-GimpToolPalette-tool-icon-size`) [themes/System/gimp.css:1-22]().
2. `themes/Default/common.css` imports the system CSS and defines shared styles across all Default variants [themes/Default/common.css:18]().
3. `common-dark.css` and `common-light.css` import `common.css` and add variant-specific overrides like separator handle SVGs [themes/Default/common-dark.css:11-22]().
4. `gimp-dark.css` and `gimp-light.css` define the actual color variables and import the matching common file [themes/Default/gimp-dark.css:10-64]().

Sources: [themes/Default/common.css:17-18](), [themes/Default/common-dark.css:11](), [themes/Default/common-light.css:11](), [themes/Default/gimp-dark.css:64](), [themes/System/gimp.css:1-22]()

## CSS Color Variables

GIMP's theming system uses CSS variables to define colors. In `gimp-dark.css`, these variables provide the palette for the dark variant:

| Variable Name | Purpose | Example |
|---------------|---------|---------|
| `@fg-color` | Main text color | `rgb(220,220,220)` [themes/Default/gimp-dark.css:11]() |
| `@bg-color` | Main background color | `rgb(60,60,60)` [themes/Default/gimp-dark.css:12]() |
| `@border-color` | Standard border color | `rgb(26,26,26)` [themes/Default/gimp-dark.css:13]() |
| `@dimmed-fg-color` | Less contrasted text | `rgb(155,155,155)` [themes/Default/gimp-dark.css:18]() |
| `@hover-color` | Background for hovered items | `rgb(100,100,100)` [themes/Default/gimp-dark.css:28]() |
| `@widget-bg-color` | Background for internal widgets | `rgb(42,42,42)` [themes/Default/gimp-dark.css:33]() |
| `@selected-color` | Background for selected items | `rgb(30,30,30)` [themes/Default/gimp-dark.css:38]() |
| `@extreme-bg-color` | Darker/Lighter background for views | `rgb(36,36,36)` [themes/Default/gimp-dark.css:42]() |

Sources: [themes/Default/gimp-dark.css:10-63]()

## Custom Themed Widgets

GIMP implements specialized widgets that require specific CSS hooks to maintain the theme's visual integrity.

### GimpSpinScale

`GimpSpinScale` is a high-precision numerical input that combines a spin button with a horizontal scale/progress bar [libgimpwidgets/gimpspinscale.c:138]().

- **Implementation**: It inherits from `GimpSpinButton` [libgimpwidgets/gimpspinscale.h:34]().
- **Styling**: It uses the `entry progress` CSS selector to style the "fill" level of the slider [themes/System/gimp.css:133-138]().
- **Theme Integration**: The dark theme specifically overrides the progress background to `@hover-color` for better visibility [themes/Default/common-dark.css:37-39]().

### GimpPivotSelector

Used in transformation tools, this widget displays a 3x3 grid of toggle buttons [app/widgets/gimppivotselector.c:66]().

- **Styling**: It uses the `.toggle` CSS class [themes/System/gimp.css:123-125]().
- **CSS Name**: The class is registered via `gtk_widget_class_set_css_name (widget_class, "GimpPivotSelector")` [app/widgets/gimppivotselector.c:175]().

### Code-to-CSS Association

```mermaid
graph LR
    subgraph "Code Entities"
        C1["GimpSpinScale"]
        C2["GimpPivotSelector"]
        C3["GimpBlobEditor"]
    end
    
    subgraph "CSS Selectors"
        S1["GimpSpinScale entry progress"]
        S2["GimpPivotSelector .toggle"]
        S3["GimpBlobEditor"]
    end
    
    C1 --"styled by"--> S1
    C2 --"styled by"--> S2
    C3 --"styled by"--> S3
```

Sources: [libgimpwidgets/gimpspinscale.c:138](), [app/widgets/gimppivotselector.c:175](), [themes/System/gimp.css:123-143]()

## Theme Assets

Themes reference external SVG assets for complex UI elements like pane separators.

- **Dark Variant**: References `ui/separator-handle-v-dark.svg` [themes/Default/common-dark.css:17]().
- **Light Variant**: References `ui/separator-handle-v.svg` [themes/Default/common-light.css:17]().

Sources: [themes/Default/common-dark.css:16-22](), [themes/Default/common-light.css:16-22]()

## Debug and Development Tools

Theme developers can use the GTK Inspector to debug CSS selectors and property values at runtime.

1. Enable the inspector via GSettings or GIMP's UI (`File > Debug > Start GtkInspector`) [themes/Default/common.css:12-14]().
2. Use `Ctrl+Shift+I` to trigger the inspector [themes/Default/common.css:13]().

Sources: [themes/Default/common.css:10-15]()

## Installation and Build Integration

The build system handles the installation of CSS files and UI assets into the GIMP data directory.

- **Default Theme**: Files are installed to `gimpdatadir / 'themes' / 'Default'` [themes/Default/meson.build:9]().
- **Files List**: Includes `gimp-light.css`, `gimp-gray.css`, `gimp-dark.css`, and the common CSS components [themes/Default/meson.build:3-6]().

Sources: [themes/Default/meson.build:1-10]()

---

# Page: Preferences System

# Preferences System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/app.c
- app/app.h
- app/config/gimpconfig-dump.c
- app/config/gimpconfig-file.c
- app/config/gimpconfig-file.h
- app/config/gimpcoreconfig.c
- app/config/gimpcoreconfig.h
- app/config/gimpguiconfig.c
- app/config/gimpguiconfig.h
- app/config/gimprc-blurbs.h
- app/core/gimp-batch.h
- app/core/gimp-user-install.c
- app/core/gimpdrawablefiltermask.c
- app/core/gimpdrawablefiltermask.h
- app/core/gimppalettemru.c
- app/dialogs/preferences-dialog.c
- app/dialogs/welcome-dialog.c
- app/gimp-update.c
- app/gimp-update.h
- app/operations/gimpoperationsettings.c
- app/operations/gimpoperationsettings.h
- app/plug-in/gimppluginmanager-call.c
- app/tools/gimpfilteroptions.c
- app/tools/gimpfilteroptions.h
- app/widgets/gimpcolorhistory.c
- app/widgets/gimpdockbook.c
- app/widgets/gimpfgbgeditor.c
- app/widgets/gimptoolbox.c
- etc/gimprc.in
- etc/sessionrc
- libgimpbase/gimpvaluearray.c
- libgimpbase/gimpvaluearray.h
- libgimpconfig/gimpconfig-deserialize.c
- libgimpconfig/gimpconfig-serialize.c
- libgimpconfig/gimpconfig.def

</details>



The GIMP Preferences System manages user-configurable settings, handles the preferences dialog UI, and provides mechanisms for saving, loading, and applying user preferences throughout the application. It is built upon the `libgimpconfig` infrastructure, which provides serialization and deserialization for GObject properties.

## Overview

The preferences system consists of a hierarchical configuration architecture that stores settings, a preferences dialog for user interaction, and mechanisms for loading, saving, and migrating settings from previous versions.

### Configuration Data Flow

```mermaid
flowchart TD
    subgraph "Storage Space"
        GimprcFile["gimprc (User/System)"]
        Sessionrc["sessionrc"]
        Toolrc["toolrc"]
    end

    subgraph "Code Entity Space"
        GimpConfigIface["GimpConfig Interface"]
        GimpCoreConfig["GimpCoreConfig"]
        GimpGuiConfig["GimpGuiConfig"]
        GimpUserInstall["GimpUserInstall"]
        GimpScanner["GimpScanner (Parser)"]
        GimpConfigWriter["GimpConfigWriter (Serializer)"]
    end

    GimprcFile -->|"gimp_config_deserialize_properties()"| GimpScanner
    GimpScanner --> GimpCoreConfig
    GimpCoreConfig --> GimpGuiConfig
    
    GimpGuiConfig -->|"gimp_config_serialize_properties()"| GimpConfigWriter
    GimpConfigWriter --> GimprcFile
    
    GimpUserInstall -->|"user_install_migrate_files()"| GimprcFile
```

Sources: [libgimpconfig/gimpconfig-serialize.c:68-104](), [libgimpconfig/gimpconfig-deserialize.c:142-158](), [app/core/gimp-user-install.c:157-158]()

## Configuration Classes

The configuration system uses a hierarchy of config objects. Each level adds configuration options for different parts of the application.

### Class Hierarchy

```mermaid
classDiagram
    class GimpConfig {
        <<interface>>
        +serialize()
        +deserialize()
    }
    class GimpGeglConfig {
        +use-opencl: boolean
        +swap-compression: string
    }
    class GimpCoreConfig {
        +language: string
        +plug-in-path: string
        +brush-path: string
        +check-updates: boolean
        +last-known-release: string
    }
    class GimpDisplayConfig {
        +transparency-type: enum
        +snap-to-guides: boolean
    }
    class GimpGuiConfig {
        +theme: string
        +icon-theme: string
        +single-window-mode: boolean
        +show-welcome-dialog: boolean
    }

    GimpConfig <|.. GimpGeglConfig
    GimpGeglConfig <|-- GimpCoreConfig
    GimpCoreConfig <|-- GimpDisplayConfig
    GimpDisplayConfig <|-- GimpGuiConfig
```

Sources: [app/config/gimpcoreconfig.c:163-165](), [app/config/gimpguiconfig.c:127-129]()

### GimpCoreConfig
`GimpCoreConfig` contains fundamental application settings, including paths for resources (brushes, patterns, dynamics) and update tracking metadata.

- **Paths**: Defined using `GIMP_CONFIG_PROP_PATH`. For example, the brush path is defined in [app/config/gimpcoreconfig.c:287-293]().
- **Update Metadata**: Properties like `last-known-release` and `check-update-timestamp` track background update checks [app/config/gimpcoreconfig.c:595-618]().

### GimpGuiConfig
`GimpGuiConfig` extends the core configuration with GUI-specific settings such as themes, session management, and toolbox appearance.

- **Theme**: The `theme` property defines the active UI skin [app/config/gimpguiconfig.c:403-408]().
- **Toolbox**: Properties like `toolbox-color-area` and `toolbox-wilber` control the visibility of elements in the main toolbox [app/config/gimpguiconfig.c:364-386]().

## Preferences Dialog

The preferences dialog (`app/dialogs/preferences-dialog.c`) is the primary interface for modifying settings. It uses a "sandbox" approach where changes are applied to a copy of the configuration before being committed.

### UI Interaction Logic

1.  **Creation**: `preferences_dialog_create()` creates a copy of the current configuration using `gimp_config_copy()` [app/dialogs/preferences-dialog.c:160-195]().
2.  **Mapping**: Widgets are linked to config properties using "PropWidgets" (e.g., `gimppropwidgets.h`), which handle two-way synchronization between UI elements and GObject properties.
3.  **Response**:
    -   **OK**: The temporary config is copied back to the main application config, and `gimprc` is saved to disk [app/dialogs/preferences-dialog.c:201-393]().
    -   **Reset**: Calls `gimp_config_reset()` on the config object to restore default values [app/dialogs/preferences-dialog.c:215-225]().

Sources: [app/dialogs/preferences-dialog.c:160-195](), [app/dialogs/preferences-dialog.c:201-393]()

## User Installation and Migration

When GIMP starts, it ensures a user configuration directory exists. If it's a new installation or an upgrade, `GimpUserInstall` handles the process.

### Migration Logic

`GimpUserInstall` detects old configuration directories (e.g., from GIMP 2.8 or 2.10) and migrates settings to the new version's directory.

- **Detection**: `user_install_detect_old()` looks for existing GIMP directories in standard locations [app/core/gimp-user-install.c:121-124]().
- **File Copying**: `user_install_migrate_files()` copies and updates files like `gimprc`, `menurc`, and `toolrc` [app/core/gimp-user-install.c:157-158]().
- **Directory Creation**: The system creates the standard subfolder structure (brushes, dynamics, plug-ins, etc.) defined in the `gimp_user_install_items` array [app/core/gimp-user-install.c:93-118]().

Sources: [app/core/gimp-user-install.c:93-118](), [app/core/gimp-user-install.c:172-200]()

## Runtime Configuration (gimprc)

The `gimprc` file is the primary storage for preferences. It uses a Lisp-like syntax parsed by `GimpScanner`.

### Serialization and Deserialization

| Function | Role | Source |
| :--- | :--- | :--- |
| `gimp_config_serialize_properties` | Iterates through GObject properties and writes them to a `GimpConfigWriter`. | [libgimpconfig/gimpconfig-serialize.c:68-104]() |
| `gimp_config_deserialize_properties` | Parses a file using `GScanner` and sets corresponding GObject properties. | [libgimpconfig/gimpconfig-deserialize.c:142-158]() |
| `gimp_config_serialize_property` | Handles type-specific serialization (e.g., colors, paths, units). | [libgimpconfig/gimpconfig-serialize.c:178-232]() |

### System Defaults
GIMP loads system-wide defaults from `etc/gimprc`. These are overridden by the user's local `gimprc`. The default `gimprc` file is generated from `etc/gimprc.in`.

Sources: [app/app.c:175-176](), [libgimpconfig/gimpconfig-serialize.c:178-232]()

## Update Checking System

GIMP periodically queries `https://www.gimp.org` for new versions. This is managed in `app/gimp-update.c` and configured via `GimpCoreConfig`.

- **Frequency**: Controlled by `check-update-timestamp` in `GimpCoreConfig` [app/config/gimpcoreconfig.c:603-608]().
- **Logic**: `gimp_update_known()` compares the `last_known_release` string with the current `GIMP_VERSION` [app/gimp-update.c:99-162]().
- **Storage**: When a new version is found, properties like `last-release-timestamp` and `last-release-comment` are updated in the config and persisted to `gimprc` [app/gimp-update.c:153-158]().

Sources: [app/gimp-update.c:99-162](), [app/config/gimpcoreconfig.c:603-618]()

## Welcome Dialog

Introduced in GIMP 3.0, the Welcome Dialog (`app/dialogs/welcome-dialog.c`) provides a "Personalize" page that allows users to set major preferences (Theme, Icon Theme, UI Language) immediately upon startup.

- **Configuration Sync**: The dialog takes a `GimpConfig` object and applies changes directly to it as the user interacts with the personalization widgets [app/dialogs/welcome-dialog.c:82-85]().
- **Visibility**: Controlled by the `show-welcome-dialog` property in `GimpGuiConfig` [app/config/gimpguiconfig.c:102]().

Sources: [app/dialogs/welcome-dialog.c:133-145](), [app/config/gimpguiconfig.c:102]()

---

# Page: Display and Canvas

# Display and Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/actions/view-actions.c
- app/actions/view-commands.c
- app/actions/view-commands.h
- app/config/gimpdisplayoptions.c
- app/config/gimpdisplayoptions.h
- app/core/gimpimage-snap.c
- app/core/gimpimage-snap.h
- app/display/display-enums.c
- app/display/display-enums.h
- app/display/gimpdisplay-foreach.c
- app/display/gimpdisplay-foreach.h
- app/display/gimpdisplayshell-appearance.c
- app/display/gimpdisplayshell-appearance.h
- app/display/gimpdisplayshell-grab.c
- app/display/gimpdisplayshell-grab.h
- app/display/gimpdisplayshell-tool-events.c
- app/display/gimpdisplayshell-tool-events.h
- app/display/gimpdisplayshell.c
- app/display/gimpdisplayshell.h
- app/display/gimpmodifiersmanager.c
- app/display/gimpmodifiersmanager.h
- app/display/gimpstatusbar.c
- app/display/gimpstatusbar.h
- app/display/gimptoolrectangle.c
- app/pdb/image-undo-cmds.c
- app/unique.c
- app/widgets/gimphelp-ids.h
- libgimp/gimpimageundo_pdb.c
- libgimpbase/test-cpu-accel.c
- libgimpwidgets/gimpcolorbutton.c
- libgimpwidgets/gimpcolorprofilecombobox.c
- libgimpwidgets/gimpcolorprofilecombobox.h
- libgimpwidgets/gimpcolorprofilestore-private.h
- libgimpwidgets/gimpcolorprofilestore.c
- libgimpwidgets/gimpruler.c
- libgimpwidgets/gimpruler.h
- libgimpwidgets/gimpscrolledpreview.c
- plug-ins/help/gimphelpdomain.c
- plug-ins/help/gimphelplocale.c
- plug-ins/help/gimphelplocale.h

</details>



The Display and Canvas system in GIMP manages the visual representation of images and provides the infrastructure for user interaction. It is centered around the `GimpDisplayShell`, which acts as the primary container for the image canvas, rulers, scrollbars, and status bar. This system handles complex coordinate transformations, input event routing to tools, and real-time color-managed rendering.

## GimpDisplayShell Architecture

The `GimpDisplayShell` is a `GtkEventBox` subclass that coordinates the various components of an image window [app/display/gimpdisplayshell.h:48-50](). It maintains the state of the viewport, including zoom levels, rotation angles, and offsets [app/display/gimpdisplayshell.h:64-75]().

### Key Components
| Component | Class/Widget | Responsibility |
| :--- | :--- | :--- |
| **Canvas** | `GimpCanvas` | The drawing area where the image and tool overlays are rendered [app/display/gimpdisplayshell.h:101](). |
| **Status Bar** | `GimpStatusbar` | Displays coordinates, zoom, color profiles, and progress [app/display/gimpdisplayshell.h:118](). |
| **Rulers** | `GimpRuler` | Horizontal and vertical measurement guides [app/display/gimpdisplayshell.h:110-111](). |
| **Scrollbars** | `GtkAdjustment` | Manage the visible region of the image [app/display/gimpdisplayshell.h:105-108](). |
| **Zoom Model** | `GimpZoomModel` | Centralizes zoom calculations and logic [app/display/gimpdisplayshell.h:80](). |

### Canvas Rendering and Items
Rendering is performed using GEGL projections. The shell manages a hierarchy of `GimpCanvasItem` objects that represent non-destructive overlays such as:
*   Selection (marching ants) [app/display/gimpdisplayshell.h:96]()
*   Grid and Guides [app/display/gimpdisplayshell.h:125-126]()
*   Layer and Canvas boundaries [app/display/gimpdisplayshell.h:128-129]()
*   Tool-specific vectors and handles [app/display/gimpdisplayshell.h:130]()

**Sources:** [app/display/gimpdisplayshell.h:48-154](), [app/display/gimpdisplayshell.c:63-90]()

## Coordinate Transformations

GIMP uses several coordinate spaces: **Image** (pixel coordinates), **Display** (viewport coordinates), and **Screen** (GTK widget coordinates). The shell provides macros and functions to transform between these spaces, accounting for zoom (`scale_x`, `scale_y`), rotation (`rotate_angle`), and flipping [app/display/gimpdisplayshell.h:21-35]().

### Transformation Flow
1.  **Input Event:** Captured in Screen space.
2.  **Untransform:** Converted to Image space for tool processing via `gimp_display_shell_untransform_event_coords()` [app/display/gimpdisplayshell-tool-events.c:146-149]().
3.  **Rendering:** Image data is scaled and rotated into Display space for the `GimpCanvas` [app/display/gimpdisplayshell.h:67-75]().

**Sources:** [app/display/gimpdisplayshell.h:21-35](), [app/display/gimpdisplayshell-tool-events.c:141-150]()

## Tool Event Handling

The `GimpDisplayShell` is responsible for routing GTK events (mouse, keyboard, touch) to the active tool managed by the `ToolManager`.

### Event Routing Diagram
This diagram shows how a raw GDK event is processed by the shell and passed to the tool system.

```mermaid
graph TD
    subgraph "GtkEventBox (GimpDisplayShell)"
        A["gimp_display_shell_events()"] --> B{"Event Type?"}
        B -- "Motion/Button" --> C["gimp_display_shell_get_event_coords()"]
        B -- "Key" --> D["gimp_display_shell_key_press()"]
        C --> E["gimp_display_shell_untransform_event_coords()"]
        E --> F["tool_manager_oper_update_active()"]
        D --> G["gimp_modifiers_manager_key_press()"]
    end
    subgraph "Tool System"
        F --> H["gimp_tool_oper_update()"]
        G --> I["gimp_tool_modifier_key()"]
    end
```

**Sources:** [app/display/gimpdisplayshell-tool-events.c:109-150](), [app/display/gimpdisplayshell-tool-events.c:63-82]()

## Status Bar and Progress

The `GimpStatusbar` [app/display/gimpstatusbar.h:34]() implements the `GimpProgress` interface, allowing it to display progress bars for long-running operations [app/display/gimpstatusbar.c:80]().

### Features:
*   **Coordinate Display:** Real-time cursor position tracking [app/display/gimpstatusbar.c:54-55]().
*   **Unit/Scale Selectors:** Combo boxes for changing image units and zoom levels [app/display/gimpstatusbar.h:68-69]().
*   **Color Profile Management:** A popover for soft-proofing and color profile selection [app/display/gimpstatusbar.h:83-92]().
*   **Message Stack:** Context-based messaging using `gimp_statusbar_push()` [app/display/gimpstatusbar.h:118-122]().

**Sources:** [app/display/gimpstatusbar.h:25-95](), [app/display/gimpstatusbar.c:89-105]()

## Modifiers Manager

The `GimpModifiersManager` [app/display/gimpmodifiersmanager.h:32]() handles the mapping of modifier keys (Shift, Ctrl, Alt) to specific tool behaviors or actions.

### Data Structure Mapping
The manager uses a hash table to store `GimpModifierMapping` entries, which link a set of `GdkModifierType` to a `GimpModifierAction` [app/display/gimpmodifiersmanager.c:43-54]().

```mermaid
classDiagram
    class GimpModifiersManager {
        +GHashTable* actions
        +GList* buttons
        +serialize()
        +deserialize()
    }
    class GimpModifierMapping {
        +GdkModifierType modifiers
        +GimpModifierAction mod_action
        +gchar* action_desc
    }
    GimpModifiersManager --> GimpModifierMapping : "stores"
```

**Sources:** [app/display/gimpmodifiersmanager.c:36-54](), [app/display/gimpmodifiersmanager.c:121-157]()

## Display Filters

Display filters are modules applied during the final rendering stage to the canvas. They do not modify the image data but alter how it is presented.

### Filter Modules:
1.  **Color-blind Simulation:** Simulates Protanopia, Deuteranopia, or Tritanopia.
2.  **Gamma:** Adjusts the display gamma.
3.  **ACES RRT:** Applies the Academy Color Encoding System Reference Rendering Transform for HDR-to-SDR mapping.
4.  **Clip Warning:** Highlights pixels that are out of gamut or clipped.

These are managed via the "Display Filters" dialog [app/actions/view-actions.c:138-142]() and implemented as `GimpColorManaged` objects [app/display/gimpdisplayshell.c:142-178]().

**Sources:** [app/actions/view-actions.c:138-142](), [app/display/gimpdisplayshell.c:142-178]()

---

# Page: Plugin System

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

# Page: File Format Plugins

# File Format Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/core/gimpimage-crop.c
- app/core/gimpimage-flip.c
- app/core/gimpimage-resize.c
- app/core/gimpimage-rotate.c
- app/core/gimpimage-scale.c
- app/core/gimpimage-transform.c
- app/dialogs/metadata-rotation-import-dialog.c
- app/display/gimpcanvasitem-utils.h
- app/file-data/file-data.c
- app/tools/gimpcroptool.c
- libgimp/gimpimagemetadata-save.c
- libgimp/gimpimagemetadata.c
- libgimp/gimpimagemetadata.h
- libgimp/gimpvectorloadprocedure.h
- libgimpbase/gimpmetadata.c
- libgimpbase/gimpmetadata.h
- libgimpbase/gimpversion-private.h
- libgimpwidgets/gimplabelintwidget.c
- libgimpwidgets/gimpmemsizeentry.c
- libgimpwidgets/gimppageselector.c
- libgimpwidgets/gimpsizeentry.c
- plug-ins/common/busy-dialog.c
- plug-ins/common/file-aa.c
- plug-ins/common/file-cel.c
- plug-ins/common/file-csource.c
- plug-ins/common/file-dicom.c
- plug-ins/common/file-farbfeld.c
- plug-ins/common/file-gbr.c
- plug-ins/common/file-gegl.c
- plug-ins/common/file-gif-load.c
- plug-ins/common/file-gih.c
- plug-ins/common/file-header.c
- plug-ins/common/file-heif.c
- plug-ins/common/file-html-table.c
- plug-ins/common/file-jpegxl.c
- plug-ins/common/file-mng.c
- plug-ins/common/file-pat.c
- plug-ins/common/file-pcx.c
- plug-ins/common/file-pdf-load.c
- plug-ins/common/file-pix.c
- plug-ins/common/file-png.c
- plug-ins/common/file-pnm.c
- plug-ins/common/file-ps.c
- plug-ins/common/file-psp.c
- plug-ins/common/file-qoi.c
- plug-ins/common/file-raw-data.c
- plug-ins/common/file-sunras.c
- plug-ins/common/file-svg.c
- plug-ins/common/file-tga.c
- plug-ins/common/file-wmf.c
- plug-ins/common/file-xbm.c
- plug-ins/common/file-xmc.c
- plug-ins/common/file-xpm.c
- plug-ins/common/file-xwd.c
- plug-ins/file-bmp/bmp.c
- plug-ins/file-fits/fits.c
- plug-ins/file-fli/fli-gimp.c
- plug-ins/file-fli/fli.c
- plug-ins/file-fli/fli.h
- plug-ins/file-sgi/sgi-lib.c
- plug-ins/file-sgi/sgi.c
- plug-ins/file-webp/file-webp.c
- plug-ins/metadata/metadata-editor.c
- plug-ins/metadata/metadata-editor.h
- plug-ins/metadata/metadata-impexp.c
- plug-ins/metadata/metadata-misc.h
- plug-ins/metadata/metadata-tag-object.c
- plug-ins/metadata/metadata-tag-object.h
- plug-ins/metadata/metadata-tags.c
- plug-ins/metadata/metadata-tags.h
- plug-ins/metadata/metadata-viewer.c
- plug-ins/metadata/metadata-xml.c
- plug-ins/metadata/metadata-xml.h

</details>



This document explains GIMP's file format plugin architecture—the subsystem responsible for reading and writing various image file formats. The file format plugins provide a standardized way to extend GIMP's capabilities for supporting different image file formats through a modular approach.

## Architecture Overview

File format plugins in GIMP follow a consistent architecture where each plugin registers one or more procedures for loading, exporting, and sometimes thumbnail generation. These plugins inherit from the base `GimpPlugIn` class and implement standard interfaces.

```mermaid
classDiagram
    class GimpPlugIn {
        +query_procedures()
        +create_procedure()
    }
    
    class FormatPlugin {
        +load()
        +export()
        +load_thumbnail()
    }
    
    GimpPlugIn <|-- FormatPlugin
    FormatPlugin <|-- RawPlugin
    FormatPlugin <|-- SvgPlugin
    FormatPlugin <|-- PngPlugin
    FormatPlugin <|-- HeifPlugin
    FormatPlugin <|-- JpegXLPlugin
    
    class RawPlugin {
        +raw_load()
        +raw_export()
    }
    
    class SvgPlugin {
        +svg_load()
        +svg_export()
    }
    
    class PngPlugin {
        +png_load()
        +png_export()
    }
    
    class HeifPlugin {
        +heif_load()
        +heif_export()
    }

    class JpegXLPlugin {
        +jpegxl_load()
        +jpegxl_export()
    }
```

Sources: [plug-ins/common/file-raw-data.c:162-185](), [plug-ins/common/file-svg.c:88-125](), [plug-ins/common/file-png.c:111-141](), [plug-ins/common/file-heif.c:72-95](), [plug-ins/common/file-jpegxl.c:53-76]().

## Plugin Registration Process

Each file format plugin follows a similar registration process. The plugin first registers its procedures with GIMP via `query_procedures`, then creates these procedures with appropriate parameters and capabilities in `create_procedure`.

```mermaid
sequenceDiagram
    participant GIMP as "GIMP Core"
    participant Plugin as "GimpPlugIn Instance"
    participant Proc as "GimpProcedure"
    
    GIMP->>Plugin: init_procedures() / query_procedures()
    Plugin->>GIMP: GList of procedure names
    
    loop For each procedure
        GIMP->>Plugin: create_procedure(name)
        Plugin->>Proc: gimp_load_procedure_new() / gimp_export_procedure_new()
        Proc->>Plugin: Set mime-types, extensions, and help
        Plugin->>GIMP: Return GimpProcedure*
    end
```

Sources: [plug-ins/common/file-raw-data.c:167-170](), [plug-ins/common/file-png.c:116-118](), [plug-ins/common/file-heif.c:77-79](), [plug-ins/common/file-gif-load.c:108-110]().

## Loading and Exporting Pipeline

### Loading Pipeline
Load procedures typically utilize `GimpLoadProcedure`. For vector formats like SVG or PostScript, a specialized extraction step determines dimensions before the actual rasterization.

*   **Standard Load:** Opens the file, reads headers, creates a `GimpImage`, and populates `GeglBuffer`.
*   **Vector Load:** Uses `GimpVectorLoadProcedure` to handle scaling and resolution before loading.

Sources: [plug-ins/common/file-svg.c:107-117](), [plug-ins/common/file-ps.c:142-152](), [libgimp/gimpvectorloadprocedure.h:1-20]().

### Exporting Pipeline
Export procedures utilize `GimpExportProcedure`. They often include a `run_mode` check to determine if a settings dialog should be displayed to the user.

Sources: [plug-ins/common/file-png.c:134-141](), [plug-ins/common/file-heif.c:88-95](), [plug-ins/common/file-jpegxl.c:69-76]().

## Metadata Handling

Metadata handling is a critical part of the file format infrastructure, managed primarily through `libgimpbase/gimpmetadata.c` and `libgimp/gimpimagemetadata-save.c`. GIMP uses `GExiv2` (a GObject wrapper for Exiv2) to parse and write Exif, XMP, and IPTC data.

*   **Preparation:** `gimp_image_metadata_save_prepare()` determines which metadata tags should be exported based on user preferences and image content [libgimp/gimpimagemetadata-save.c:101-113]().
*   **Filtering:** Specific tags like `Exif.Photo.MakerNote` or `Exif.Image.ImageResources` are often excluded or handled carefully to avoid data corruption or privacy leaks [libgimpbase/gimpmetadata.c:108-148]().

For details on specific format implementations, see [Common Image Formats](#4.1.1).

Sources: [libgimpbase/gimpmetadata.c:48-77](), [libgimp/gimpimagemetadata-save.c:67-100](), [plug-ins/metadata/metadata-editor.c:167-180]().

## Key File Format Plugins

GIMP includes a wide array of file format plugins, ranging from standard web formats to specialized data types.

| Plugin | Formats | Features |
|--------|---------|----------|
| `file-png` | PNG, APNG | Interlacing, transparency, animation [plug-ins/common/file-png.c:43-47]() |
| `file-heif` | HEIC, AVIF | HEVC/AV1 encoding, high bit depth [plug-ins/common/file-heif.c:34-41]() |
| `file-jpegxl` | JXL | Lossless/lossy JPEG XL support [plug-ins/common/file-jpegxl.c:35-37]() |
| `file-psd` | PSD, PSB | Layered Photoshop files. For details, see [PSD Format Support](#4.1.2). |
| `file-raw-data` | RAW, HGT | Direct binary pixel data loading [plug-ins/common/file-raw-data.c:52-56]() |
| `file-svg` | SVG | Scalable Vector Graphics rasterization [plug-ins/common/file-svg.c:38-41]() |
| `file-gif-load` | GIF | Indexed animation loading [plug-ins/common/file-gif-load.c:79-82]() |
| `file-psp` | PSP | Paint Shop Pro format support [plug-ins/common/file-psp.c:28-31]() |

## Common Infrastructure

Plugins leverage shared utilities in `libgimp` for common tasks:
*   **Standard Dialogs:** `GimpProcedureDialog` provides a consistent UI for export options [plug-ins/common/file-heif.c:133-135]().
*   **Color Management:** Integration with `lcms2` for profile embedding [plug-ins/common/file-png.c:33](), [plug-ins/common/file-heif.c:22]().
*   **Thumbnailing:** Procedures like `file-gif-load-thumb` allow GIMP to generate previews without loading the full image [plug-ins/common/file-gif-load.c:119-123]().

Sources: [plug-ins/common/file-heif.c:21-31](), [plug-ins/common/file-png.c:35-40](), [libgimpbase/gimpmetadata.c:23-41]().

***

### Related Pages
- [Common Image Formats](#4.1.1) — Detail the implementation of TIFF, JPEG, PNG, HEIF, WebP, and other common format plugins.
- [PSD Format Support](#4.1.2) — Explain the PSD plugin implementation for Photoshop file compatibility.

Sources:
- [plug-ins/common/file-raw-data.c]()
- [plug-ins/common/file-svg.c]()
- [plug-ins/common/file-png.c]()
- [plug-ins/common/file-heif.c]()
- [plug-ins/common/file-jpegxl.c]()
- [libgimp/gimpimagemetadata-save.c]()
- [libgimpbase/gimpmetadata.c]()
- [plug-ins/common/file-gif-load.c]()

---

# Page: Common Image Formats

# Common Image Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/text/gimptextlayout.c
- plug-ins/common/animation-optimize.c
- plug-ins/common/file-csource.c
- plug-ins/common/file-farbfeld.c
- plug-ins/common/file-gegl.c
- plug-ins/common/file-heif.c
- plug-ins/common/file-html-table.c
- plug-ins/common/file-jpegxl.c
- plug-ins/common/file-lnk.c
- plug-ins/common/file-mng.c
- plug-ins/common/file-pdf-export.c
- plug-ins/common/file-png.c
- plug-ins/common/file-pnm.c
- plug-ins/common/file-psp.c
- plug-ins/common/file-qoi.c
- plug-ins/common/file-raw-data.c
- plug-ins/common/file-tga.c
- plug-ins/common/file-xbm.c
- plug-ins/common/file-xmc.c
- plug-ins/file-bmp/bmp.c
- plug-ins/file-dds/bc7.c
- plug-ins/file-dds/bc7.h
- plug-ins/file-dds/bc7enc_rdo/bc7enc.c
- plug-ins/file-dds/bc7enc_rdo/bc7enc.h
- plug-ins/file-dds/dds.c
- plug-ins/file-dds/dds.h
- plug-ins/file-dds/ddsread.c
- plug-ins/file-dds/ddsread.h
- plug-ins/file-dds/ddswrite.c
- plug-ins/file-dds/ddswrite.h
- plug-ins/file-dds/dxt.c
- plug-ins/file-dds/formats.c
- plug-ins/file-dds/formats.h
- plug-ins/file-dds/meson.build
- plug-ins/file-faxg3/faxg3.c
- plug-ins/file-icns/file-icns-export.c
- plug-ins/file-icns/file-icns-export.h
- plug-ins/file-icns/file-icns-load.c
- plug-ins/file-icns/file-icns.c
- plug-ins/file-ico/ico-dialog.c
- plug-ins/file-ico/ico-dialog.h
- plug-ins/file-ico/ico-export.c
- plug-ins/file-ico/ico-export.h
- plug-ins/file-ico/ico-load.c
- plug-ins/file-ico/ico-load.h
- plug-ins/file-ico/ico.c
- plug-ins/file-ico/ico.h
- plug-ins/file-jpeg/jpeg-load.c
- plug-ins/file-jpeg/jpeg-load.h
- plug-ins/file-jpeg/jpeg.c
- plug-ins/file-jpeg/jpeg.h
- plug-ins/file-sgi/sgi-lib.c
- plug-ins/file-sgi/sgi.c
- plug-ins/file-tiff/file-tiff-load.c
- plug-ins/file-tiff/file-tiff-load.h
- plug-ins/file-tiff/file-tiff.c
- plug-ins/file-tiff/file-tiff.h
- plug-ins/file-webp/file-webp.c

</details>



This page documents the implementation of common image format support in GIMP. It explains how GIMP loads and exports various raster image formats through its plugin system. The focus is on TIFF, JPEG, PNG, HEIF/AVIF, WebP, DDS, and other commonly used formats, their capabilities, and how they're integrated into GIMP's architecture.

## File Format Plugin Architecture

All image format plugins in GIMP follow a common structure that enables consistent handling of different file formats. Most plugins now use the `GimpPlugIn` class-based registration system introduced in GIMP 3.0.

### Plugin Structure Diagram
This diagram maps the natural language concepts of "Loading" and "Exporting" to the specific code entities used in the plugin system.

```mermaid
graph TD
    subgraph "Plugin Registration (Code Entities)"
        GimpPlugIn["GimpPlugIn Subclass"]
        QueryProcs["query_procedures()"]
        CreateProc["create_procedure()"]
        LoadProc["GimpLoadProcedure"]
        ExportProc["GimpExportProcedure"]
        
        GimpPlugIn -->|overrides| QueryProcs
        GimpPlugIn -->|overrides| CreateProc
        CreateProc -->|instantiates| LoadProc
        CreateProc -->|instantiates| ExportProc
    end

    subgraph "Execution Flow"
        LoadFunc["load_image() / read_func()"]
        ExportFunc["export_image() / write_func()"]
        
        LoadProc -->|runs| LoadFunc
        ExportProc -->|runs| ExportFunc
    end
```
Sources: [plug-ins/file-tiff/file-tiff.c:127-135](), [plug-ins/common/file-png.c:101-108](), [plug-ins/common/file-heif.c:58-69](), [plug-ins/file-dds/dds.c:46-57]()

## Supported Image Formats

### TIFF Format
TIFF support is implemented using `libtiff`. It supports advanced features like multi-page loading (where each page becomes a GIMP layer or a separate image) and Sketchbook/Alias layer metadata.

- **Loading**: Handled by `tiff_load()` which calls `load_image()` in [plug-ins/file-tiff/file-tiff-load.c:265-376]().
- **Color Modes**: Supports `GIMP_TIFF_INDEXED`, `GIMP_TIFF_GRAY`, and `GIMP_TIFF_GRAY_MINISWHITE` [plug-ins/file-tiff/file-tiff-load.c:86-92]().
- **Compression**: Supports None, LZW, PackBits, Deflate, JPEG, and CCITT Fax 3/4 [plug-ins/file-tiff/file-tiff.c:140-147]().

### PNG and APNG
PNG support uses `libpng`. GIMP also supports APNG (Animated PNG) via a specialized load procedure.

- **Procedures**: `file-png-load`, `file-apng-load`, and `file-png-export` [plug-ins/common/file-png.c:43-45]().
- **Export Formats**: Supports Auto, RGB8, GRAY8, RGBA8, GRAYA8, and 16-bit variants [plug-ins/common/file-png.c:63-74]().
- **APNG Handling**: Uses `APNGFrame` structures to manage animation delays and offsets [plug-ins/common/file-png.c:84-96]().

### HEIF / AVIF / HEIC
The HEIF plugin utilizes `libheif` and supports multiple bit depths and modern compression formats like AV1 (AVIF).

- **Export Variants**: Includes specific procedures for `file-heif-av1-export` and `file-heif-hej2-export` [plug-ins/common/file-heif.c:38-40]().
- **Chroma Subsampling**: Users can choose between RGB, YUV444, YUV422, and YUV420 [plug-ins/common/file-heif.c:50-56]().

### DDS (DirectDraw Surface)
DDS is primarily used in game development. GIMP's implementation supports BCn compression (DXT) and complex surface types.

- **Surface Types**: Supports Cubemaps, Volume Maps, and Texture Arrays [plug-ins/file-dds/ddswrite.c:82-87]().
- **Header Parsing**: Uses `dds_load_info_t` to store version-agnostic header data from standard and DX10 headers [plug-ins/file-dds/ddsread.c:61-84]().
- **Mipmaps**: Can automatically generate or load existing mipmap chains [plug-ins/file-dds/ddswrite.c:118-203]().

## Metadata and Color Profile Handling

GIMP uses a unified metadata system to ensure that EXIF, XMP, and IPTC data are preserved across formats where supported.

```mermaid
graph LR
    subgraph "Metadata Flow (Code Entities)"
        File["Disk File"]
        GimpMetadata["GimpMetadata Object"]
        GimpImage["GimpImage Object"]
        
        File --"gimp_image_metadata_load_prepare"--> GimpMetadata
        GimpMetadata --"gimp_image_metadata_load_finish"--> GimpImage
        GimpImage --"gimp_image_metadata_save_prepare"--> GimpMetadata
        GimpMetadata --"gimp_image_metadata_save_finish"--> File
    end
```
Sources: [plug-ins/file-tiff/file-tiff-load.c:280-310](), [plug-ins/common/file-png.c:120-141](), [plug-ins/common/file-heif.c:81-95]()

### Implementation Details
- **TIFF Profiles**: Uses `load_profile()` to extract ICC profiles directly from the TIFF tags [plug-ins/file-tiff/file-tiff-load.c:96]().
- **JPEG Metadata**: Handles EXIF and XMP through `gexiv2` or format-specific markers.
- **HEIF Metadata**: Integrates with `gexiv2` for high-level metadata manipulation [plug-ins/common/file-heif.c:23]().

## Export Options and Dialogs

Most common formats implement a `save_dialog` or `export_dialog` to provide users with control over compression and metadata embedding.

| Format | Key Export Options | Implementation |
| :--- | :--- | :--- |
| **TIFF** | Compression (LZW/JPEG/etc), Layers as Pages, BigTIFF | `tiff_export_rec` [plug-ins/file-tiff/file-tiff.c:103]() |
| **PNG** | Compression Level, Interlacing, Save Transparency | `export_dialog` [plug-ins/common/file-png.c:168]() |
| **HEIF** | Quality, Encoder Speed, Lossless, Bit Depth | `save_dialog` [plug-ins/common/file-heif.c:133]() |
| **DDS** | Compression Format (DXT1-5/BC7), Mipmaps, Flip | `save_dialog` [plug-ins/file-dds/ddswrite.c:51]() |

## Raw Data Handling
For formats without a formal structure, GIMP provides a `file-raw-data` plugin. This allows loading arbitrary binary data by specifying offsets, planar configuration, and endianness.

- **Planar Config**: Supports `RAW_PLANAR_CONTIGUOUS` and `RAW_PLANAR_SEPARATE` [plug-ins/common/file-raw-data.c:82-86]().
- **Data Types**: Supports unsigned/signed integers and floating point [plug-ins/common/file-raw-data.c:88-93]().
- **Endianness**: Explicit toggle between Little and Big Endian [plug-ins/common/file-raw-data.c:95-99]().

Sources: [plug-ins/common/file-raw-data.c:63-131]()

---

# Page: PSD Format Support

# PSD Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plug-ins/common/file-gif-export.c
- plug-ins/file-jpeg/jpeg-export.c
- plug-ins/file-psd/psd-export.c
- plug-ins/file-psd/psd-export.h
- plug-ins/file-psd/psd-image-res-load.c
- plug-ins/file-psd/psd-layer-res-load.c
- plug-ins/file-psd/psd-load.c
- plug-ins/file-psd/psd-load.h
- plug-ins/file-psd/psd-thumb-load.c
- plug-ins/file-psd/psd-util.c
- plug-ins/file-psd/psd-util.h
- plug-ins/file-psd/psd.c
- plug-ins/file-psd/psd.h
- plug-ins/file-tiff/file-tiff-export.c
- plug-ins/file-webp/file-webp-export.c

</details>



This page documents GIMP's implementation of the Photoshop Document (PSD) file format support. The plugin provides compatibility for loading and exporting Adobe Photoshop native files, including support for layers, groups, paths, and various metadata resources.

## Overview of PSD Format

The PSD format is structured into five distinct sections. GIMP's implementation follows this block-based architecture to parse and reconstruct images.

Title: PSD File Block Architecture
```mermaid
flowchart TD
    subgraph "PSD File Structure"
        header["Header Block<br/>Dimensions, BPC, Mode"]
        colorMode["Color Mode Data Block<br/>Indexed Palettes / Duotone"]
        imageRes["Image Resources Block<br/>Metadata, Paths, Profiles"]
        layerMask["Layer & Mask Information Block<br/>Layer Records & Pixel Data"]
        imageData["Image Data Block<br/>Merged Fallback Image"]
    
        header --> colorMode
        colorMode --> imageRes
        imageRes --> layerMask
        layerMask --> imageData
    end
```

Sources: [plug-ins/file-psd/psd-load.c:50-72](), [plug-ins/file-psd/psd.h:60-159]()

## Loading PSD Files

The loading process is managed primarily in `psd-load.c`. The core entry point is `load_image()`, which orchestrates the sequential reading of the PSD blocks.

Title: PSD Loading Sequence (Code Entities)
```mermaid
sequenceDiagram
    participant P as psd.c
    participant L as psd-load.c:load_image
    participant R as Block Readers
    participant G as GimpImage

    P->>L: Invokes load_image()
    L->>R: read_header_block()
    Note over R: Validates "8BPS" signature
    L->>R: read_color_mode_block()
    L->>R: read_image_resource_block()
    Note over R: Delegates to psd-image-res-load.c
    L->>R: read_layer_block()
    Note over R: Delegates to psd-layer-res-load.c
    L->>L: create_gimp_image()
    L->>G: gimp_image_new()
    L->>L: add_layers()
    Note over L: Processes PSDlayer array
    L-->>P: Returns GimpImage*
```

Sources: [plug-ins/file-psd/psd-load.c:25-30](), [plug-ins/file-psd/psd-load.c:50-75](), [plug-ins/file-psd/psd-thumb-load.c:59-150]()

### Header and Color Mode
The `read_header_block` function extracts the basic image geometry and bit depth. Supported depths include 1, 8, 16, and 32 bits per channel [plug-ins/file-psd/psd-load.c:507-639](). The `read_color_mode_block` specifically handles indexed color tables for `PSD_INDEXED` images [plug-ins/file-psd/psd-load.c:641-727]().

### Image Resources Block
Handled in `psd-image-res-load.c`, this block contains metadata identified by unique IDs.

| Resource ID | Constant | Description |
|-------------|----------|-------------|
| 1005 | `PSD_RESN_INFO` | Resolution and units [plug-ins/file-psd/psd-image-res-load.c:29]() |
| 1039 | `PSD_ICC_PROFILE` | ICC Color Profile [plug-ins/file-psd/psd-image-res-load.c:62]() |
| 1058 | `PSD_EXIF_DATA` | Exif metadata [plug-ins/file-psd/psd-image-res-load.c:78]() |
| 1060 | `PSD_XMP_DATA` | XMP metadata [plug-ins/file-psd/psd-image-res-load.c:80]() |
| 2000-2998 | `PSD_PATH_INFO` | Vector paths [plug-ins/file-psd/psd-image-res-load.c:104]() |

Sources: [plug-ins/file-psd/psd-image-res-load.c:21-123]()

### Layer and Mask Parsing
GIMP converts PSD layer records into `GimpLayer` objects. A significant portion of compatibility logic resides in `psd-layer-res-load.c`, which parses "Additional Layer Information" blocks.

- **Layer Groups**: Identified via `lsct` (Section Divider) or `lsdk` (Nested Section Divider) keys [plug-ins/file-psd/psd-layer-res-load.c:78-79]().
- **Names**: Unicode names are preferred via the `luni` key [plug-ins/file-psd/psd-layer-res-load.c:58]().
- **Clipping**: GIMP handles clipping groups by identifying base layers and their associated clipped layers in `mark_clipping_groups()` [plug-ins/file-psd/psd-load.c:103-107]().

Sources: [plug-ins/file-psd/psd-layer-res-load.c:25-123](), [plug-ins/file-psd/psd-load.c:87-95]()

## Exporting to PSD

Exporting is handled by `psd-export.c`. The plugin attempts to preserve GIMP's layer structure and metadata while conforming to the PSD specification.

Title: PSD Export Data Flow
```mermaid
flowchart LR
    subgraph "psd-export.c"
        Entry["psd_export()"]
        Header["save_header()"]
        CMap["save_color_mode_data()"]
        Res["save_resources()"]
        LMsk["save_layer_and_mask()"]
        Merged["save_data()"]
        
        Entry --> Header
        Header --> CMap
        CMap --> Res
        Res --> LMsk
        LMsk --> Merged
    end
    
    subgraph "GIMP Core API"
        GImg["GimpImage"]
        GLyr["GimpLayer"]
        GPath["GimpPath"]
    end
    
    GImg -- "Iterate Layers" --> Entry
    GPath -- "Iterate Paths" --> Res
```

Sources: [plug-ins/file-psd/psd-export.c:171-205](), [plug-ins/file-psd/psd.c:71-78]()

### Layer Mode Mapping
The utility file `psd-util.c` maintains the `layer_mode_map[]`, which translates between PSD four-character mode codes and `GimpLayerMode` enums.

| PSD Code | GIMP Mode | Exact Match? |
|----------|-----------|--------------|
| `norm` | `GIMP_LAYER_MODE_NORMAL` | TRUE [plug-ins/file-psd/psd-util.c:62]() |
| `mul ` | `GIMP_LAYER_MODE_MULTIPLY` | TRUE [plug-ins/file-psd/psd-util.c:69]() |
| `scrn` | `GIMP_LAYER_MODE_SCREEN` | TRUE [plug-ins/file-psd/psd-util.c:73]() |
| `lddg` | `GIMP_LAYER_MODE_ADDITION` | FALSE [plug-ins/file-psd/psd-util.c:84]() |
| `pass` | `GIMP_LAYER_MODE_PASS_THROUGH` | TRUE [plug-ins/file-psd/psd-util.c:166]() |

Sources: [plug-ins/file-psd/psd-util.c:57-167]()

## Technical Implementation Details

### Compression
The plugin supports RLE (Run-Length Encoding) and RAW data.
- **Loading**: `read_RLE_channel()` decodes PackBits-style compression [plug-ins/file-psd/psd-load.c:129-133]().
- **Exporting**: `save_data()` writes the final merged image data, often utilizing RLE for space efficiency [plug-ins/file-psd/psd-export.c:204]().

### Path Conversion
PSD paths are stored as a series of 26-byte Bezier knot records. GIMP's TIFF plugin also shares some logic for "Photoshop-style" path conversion via `double_to_psd_fixed()` to map GIMP's normalized path coordinates to PSD's fixed-point format [plug-ins/file-tiff/file-tiff-export.c:79-100]().

### Metadata Handling
Metadata is treated as "parasites" if not directly supported by GIMP's internal structures. This ensures that unknown PSD resources are preserved across a load/save cycle [plug-ins/file-psd/psd-image-res-load.c:21-23]().

## Code Architecture Summary

| File | Responsibility |
|------|----------------|
| `psd.c` | Plugin registration and PDB procedure management [plug-ins/file-psd/psd.c:88-122]() |
| `psd-load.c` | Orchestration of the PSD loading pipeline [plug-ins/file-psd/psd-load.c:25-30]() |
| `psd-export.c` | Implementation of the PSD/PSB export logic [plug-ins/file-psd/psd-export.c:1-122]() |
| `psd-image-res-load.c` | Parsing of Image Resource Blocks (Metadata, Paths) [plug-ins/file-psd/psd-image-res-load.c:1-123]() |
| `psd-layer-res-load.c` | Parsing of Additional Layer Information (Groups, Effects) [plug-ins/file-psd/psd-layer-res-load.c:1-123]() |
| `psd-util.c` | Shared utilities: RLE, endian conversion, layer mode mapping [plug-ins/file-psd/psd-util.c:1-167]() |

Sources: [plug-ins/file-psd/psd.h:34-40](), [plug-ins/file-psd/psd-load.h:25-30]()

---

# Page: Script-Fu Scripting

# Script-Fu Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plug-ins/script-fu/libscriptfu/scheme-marshal-return.c
- plug-ins/script-fu/libscriptfu/scheme-marshal-return.h
- plug-ins/script-fu/libscriptfu/scheme-marshal.c
- plug-ins/script-fu/libscriptfu/scheme-marshal.h
- plug-ins/script-fu/libscriptfu/scheme-wrapper.c
- plug-ins/script-fu/libscriptfu/scheme-wrapper.h
- plug-ins/script-fu/libscriptfu/script-fu-arg.c
- plug-ins/script-fu/libscriptfu/script-fu-arg.h
- plug-ins/script-fu/libscriptfu/script-fu-color.c
- plug-ins/script-fu/libscriptfu/script-fu-color.h
- plug-ins/script-fu/libscriptfu/script-fu-command.c
- plug-ins/script-fu/libscriptfu/script-fu-command.h
- plug-ins/script-fu/libscriptfu/script-fu-dialog.c
- plug-ins/script-fu/libscriptfu/script-fu-dialog.h
- plug-ins/script-fu/libscriptfu/script-fu-enums.h
- plug-ins/script-fu/libscriptfu/script-fu-interface.c
- plug-ins/script-fu/libscriptfu/script-fu-register.c
- plug-ins/script-fu/libscriptfu/script-fu-register.h
- plug-ins/script-fu/libscriptfu/script-fu-resource.c
- plug-ins/script-fu/libscriptfu/script-fu-resource.h
- plug-ins/script-fu/libscriptfu/script-fu-run-func.c
- plug-ins/script-fu/libscriptfu/script-fu-run-func.h
- plug-ins/script-fu/libscriptfu/script-fu-script.c
- plug-ins/script-fu/libscriptfu/script-fu-script.h
- plug-ins/script-fu/libscriptfu/script-fu-scripts.h
- plug-ins/script-fu/libscriptfu/script-fu-types.h
- plug-ins/script-fu/libscriptfu/tinyscheme/meson.build
- plug-ins/script-fu/libscriptfu/tinyscheme/opdefines.h
- plug-ins/script-fu/libscriptfu/tinyscheme/scheme-private.h
- plug-ins/script-fu/libscriptfu/tinyscheme/scheme.c
- plug-ins/script-fu/libscriptfu/tinyscheme/scheme.h
- plug-ins/script-fu/libscriptfu/tinyscheme/string-port.c
- plug-ins/script-fu/libscriptfu/tinyscheme/string-port.h
- plug-ins/script-fu/scripts/README
- plug-ins/script-fu/scripts/blend-anim.scm
- plug-ins/script-fu/scripts/burn-in-anim.scm
- plug-ins/script-fu/scripts/carve-it.scm
- plug-ins/script-fu/scripts/chrome-it.scm
- plug-ins/script-fu/scripts/circuit.scm
- plug-ins/script-fu/scripts/fuzzyborder.scm
- plug-ins/script-fu/scripts/lava.scm
- plug-ins/script-fu/scripts/meson.build
- plug-ins/script-fu/scripts/old-photo.scm
- plug-ins/script-fu/scripts/slide.scm
- plug-ins/script-fu/scripts/spinning-globe.scm
- plug-ins/script-fu/scripts/test-sphere-v3.scm
- plug-ins/script-fu/scripts/test/contactsheet.scm
- plug-ins/script-fu/scripts/test/meson.build
- plug-ins/script-fu/scripts/test/test-bytes.scm
- plug-ins/script-fu/scripts/test/test-sphere.scm
- plug-ins/script-fu/scripts/unsharp-mask.scm
- plug-ins/script-fu/scripts/waves-anim.scm
- plug-ins/script-fu/test/frameworks/testing.scm
- plug-ins/script-fu/test/meson.build
- plug-ins/script-fu/test/tests/PDB/channel/channel-attributes.scm
- plug-ins/script-fu/test/tests/PDB/channel/channel-new.scm
- plug-ins/script-fu/test/tests/PDB/color/color.scm
- plug-ins/script-fu/test/tests/PDB/context/context-get-set.scm
- plug-ins/script-fu/test/tests/PDB/context/context-resource.scm
- plug-ins/script-fu/test/tests/PDB/drawable/drawable-attributes.scm
- plug-ins/script-fu/test/tests/PDB/drawable/drawable-ops.scm
- plug-ins/script-fu/test/tests/PDB/drawable/drawable.scm
- plug-ins/script-fu/test/tests/PDB/edit/buffer.scm
- plug-ins/script-fu/test/tests/PDB/edit/edit-crash.scm
- plug-ins/script-fu/test/tests/PDB/edit/edit-cut.scm
- plug-ins/script-fu/test/tests/PDB/edit/edit.scm
- plug-ins/script-fu/test/tests/PDB/file/file-export.scm
- plug-ins/script-fu/test/tests/PDB/file/file.scm
- plug-ins/script-fu/test/tests/PDB/filter/filter-ops.scm
- plug-ins/script-fu/test/tests/PDB/filter/filter.scm
- plug-ins/script-fu/test/tests/PDB/gimp/PDB.scm
- plug-ins/script-fu/test/tests/PDB/gimp/refresh.scm
- plug-ins/script-fu/test/tests/PDB/image/image-color-profile.scm
- plug-ins/script-fu/test/tests/PDB/image/image-grayscale.scm
- plug-ins/script-fu/test/tests/PDB/image/image-indexed.scm
- plug-ins/script-fu/test/tests/PDB/image/image-mode.scm
- plug-ins/script-fu/test/tests/PDB/image/image-new.scm
- plug-ins/script-fu/test/tests/PDB/image/image-ops.scm
- plug-ins/script-fu/test/tests/PDB/image/image-precision.scm
- plug-ins/script-fu/test/tests/PDB/image/image-set-selected.scm
- plug-ins/script-fu/test/tests/PDB/item/item-layer-group.scm
- plug-ins/script-fu/test/tests/PDB/item/item.scm
- plug-ins/script-fu/test/tests/PDB/layer/layer-ops.scm
- plug-ins/script-fu/test/tests/PDB/named-args.scm
- plug-ins/script-fu/test/tests/PDB/paint/dynamics.scm
- plug-ins/script-fu/test/tests/PDB/paint/paint-methods.scm
- plug-ins/script-fu/test/tests/PDB/paint/paint.scm
- plug-ins/script-fu/test/tests/PDB/pdb.scm
- plug-ins/script-fu/test/tests/PDB/pixel.scm
- plug-ins/script-fu/test/tests/PDB/resource/palette.scm
- plug-ins/script-fu/test/tests/PDB/resource/resource.scm
- plug-ins/script-fu/test/tests/PDB/selection/selection-by-shape.scm
- plug-ins/script-fu/test/tests/PDB/selection/selection.scm
- plug-ins/script-fu/test/tests/PDB/text-layer/text-layer-new.scm
- plug-ins/script-fu/test/tests/PDB/vectors/vectors-new.scm
- plug-ins/script-fu/test/tests/PDB/vectors/vectors-stroke.scm
- plug-ins/script-fu/test/tests/Plugins/gegl.scm
- plug-ins/script-fu/test/tests/Plugins/noninteractive.scm
- plug-ins/script-fu/test/tests/TS/file-port.scm
- po-script-fu/POTFILES.in

</details>



Script-Fu is GIMP's primary scripting system, providing a Scheme-based interface to the Procedure Database (PDB). It allows users to automate complex workflows and create new filters using the TinyScheme interpreter.

## System Architecture

The Script-Fu system is built around an embedded TinyScheme interpreter, wrapped by a marshaling layer that translates between Scheme data types and GIMP's GObject-based PDB types.

### Data Flow and Execution

The following diagram illustrates the path of a script execution, from the GIMP core through the Script-Fu plugin to the Scheme interpreter.

**Script Execution Flow**
```mermaid
graph TD
    subgraph "GIMP Core"
        G["GimpCore"] -- "gimp_procedure_run()" --> PDB["Procedure Database"]
    end

    subgraph "Script-Fu Plugin (extension-script-fu)"
        PDB -- "script_fu_run_image_procedure" --> R["script-fu-run-func.c"]
        R -- "script_fu_interpret_image_proc" --> CMD["script-fu-command.c"]
        CMD -- "ts_interpret_string" --> SW["scheme-wrapper.c"]
    end

    subgraph "TinyScheme Engine"
        SW -- "scheme_load_string" --> TS["scheme.c"]
        TS -- "Foreign Function Call" --> M["scheme-marshal.c"]
    end

    M -- "gimp_pdb_run_procedure" --> PDB
```
Sources: [plug-ins/script-fu/libscriptfu/script-fu-run-func.c:64-133](), [plug-ins/script-fu/libscriptfu/scheme-wrapper.c:1-100](), [plug-ins/script-fu/libscriptfu/tinyscheme/scheme.c:1-100]()

## TinyScheme Interpreter

GIMP uses a modified version of **TinyScheme 1.42** [plug-ins/script-fu/libscriptfu/tinyscheme/scheme.c:1-13](). Key modifications include:
*   **UTF-8 Support**: Modified to handle multibyte character strings correctly [plug-ins/script-fu/libscriptfu/tinyscheme/scheme.c:16-23]().
*   **GIMP Integration**: Hooks for output redirection to GIMP's console or error ports [plug-ins/script-fu/libscriptfu/tinyscheme/scheme.c:50-98]().
*   **Extended Types**: Support for GIMP-specific types like `T_ARG_SLOT` for PDB argument handling [plug-ins/script-fu/libscriptfu/tinyscheme/scheme.c:188-206]().

## Scheme-Wrapper and Marshaling

The `scheme-wrapper.c` and `scheme-marshal.c` files form the bridge between the Scheme environment and the C-based GIMP API.

### Argument Marshaling
When a Scheme script calls a PDB procedure, Script-Fu must convert Scheme pointers into `GValue` objects.

| Scheme Type | C/GIMP Type | Marshaling Logic |
| :--- | :--- | :--- |
| `numeric` | `gint`, `gdouble` | Handled in `script_fu_marshal_arg_to_value` |
| `string` | `gchar*` | Extracted via `strvalue(p)` |
| `list` | `GimpObjectArray` | Converted to C arrays for PDB |
| `boolean` | `gboolean` | `#t` / `#f` mapping (v3 dialect) |

Sources: [plug-ins/script-fu/libscriptfu/scheme-wrapper.c:68-74](), [plug-ins/script-fu/libscriptfu/scheme-marshal.c:1-50](), [plug-ins/script-fu/libscriptfu/scheme-marshal-return.c:160-185]()

### PDB Procedure Registration
Scripts register themselves with the GIMP PDB using `script-fu-register-filter` or `script-fu-register-procedure`. This creates a `SFScript` object which stores the script's metadata and arguments (`SFArg`).

**Marshaling Entity Map**
```mermaid
classDiagram
    class SFScript {
        +gchar* name
        +gchar* menu_label
        +SFArg* args
        +gint n_args
    }
    class SFArg {
        +SFArgType type
        +SFArgValue value
        +gchar* label
    }
    class "scheme-wrapper.c" {
        +ts_define_procedure()
        +script_fu_marshal_procedure_call()
    }
    class "scheme-marshal.c" {
        +marshal_PDB_return()
        +script_fu_marshal_arg_to_value()
    }

    SFScript "1" *-- "many" SFArg : contains
    "scheme-wrapper.c" ..> SFScript : lookups
    "scheme-marshal.c" ..> SFArg : populates
```
Sources: [plug-ins/script-fu/libscriptfu/script-fu-types.h:1-50](), [plug-ins/script-fu/libscriptfu/script-fu-arg.c:30-74](), [plug-ins/script-fu/libscriptfu/scheme-wrapper.c:56-65]()

## Script-Fu Interface

Script-Fu provides two ways to present a UI for scripts:
1.  **Legacy Interface**: Implemented in `script-fu-interface.c`, this uses a custom GTK grid to display widgets based on `SFArgType` [plug-ins/script-fu/libscriptfu/script-fu-interface.c:197-230]().
2.  **Modern Interface (v3)**: Uses `GimpProcedureDialog` and `GimpProcedureConfig` to automatically generate UI from the script's registered parameters [plug-ins/script-fu/libscriptfu/script-fu-dialog.c:203-215]().

### SFArg and Widgets
`SFArg` acts as a bridge between `GParamSpec` and UI widgets. For example, `SF_ADJUSTMENT` can render as either a spinner or a slider depending on the parameters provided in the Scheme `list` during registration [plug-ins/script-fu/libscriptfu/script-fu-arg.c:56-74]().

## Script-Fu Server and Console

*   **Console**: An interactive REPL (Read-Eval-Print Loop) for testing Scheme commands in real-time.
*   **Server**: Allows external programs to send Scheme commands to GIMP over a TCP socket.

## Built-in Scripts

GIMP includes a wide variety of scripts located in `plug-ins/script-fu/scripts/`.
*   **Utilities**: `script-fu-util.scm` provides helper functions [plug-ins/script-fu/scripts/meson.build:39]().
*   **Filters**: Examples include `drop-shadow.scm`, `unsharp-mask.scm`, and `chrome-it.scm` [plug-ins/script-fu/scripts/meson.build:7-48]().
*   **V3 Examples**: `test-sphere-v3.scm` demonstrates the modern GIMP 3.0 scripting API, including `script-fu-use-v3` to opt-in to modern return value marshaling [plug-ins/script-fu/scripts/test-sphere-v3.scm:1-46]().

## Test Framework

The Script-Fu testing framework is located in `plug-ins/script-fu/test/`. It consists of:
*   **Testing Core**: `frameworks/testing.scm` provides assertions and reporting [plug-ins/script-fu/test/meson.build:7-9]().
*   **PDB Tests**: Comprehensive tests for image, layer, channel, and drawable operations (e.g., `image-new.scm`, `layer-ops.scm`) [plug-ins/script-fu/test/tests/PDB/pdb.scm:1-120]().
*   **Interpreter Tests**: Tests specific to TinyScheme behavior like UTF-8 (unichar) support and numeric precision [plug-ins/script-fu/test/meson.build:100-119]().

Sources: [plug-ins/script-fu/test/meson.build:1-145](), [plug-ins/script-fu/test/tests/PDB/pdb.scm:1-133]()

---

# Page: Python and Other Language Plugins

# Python and Other Language Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/plug-in/gimpinterpreterdb.c
- data/interpreters/meson.build
- extensions/lua.interp.in
- extensions/meson.build
- libgimp/test/test_palette.py
- libgimp/tests/libgimp-run-c-test.py
- libgimp/tests/libgimp-run-python-test.py
- libgimp/tests/meson.build
- plug-ins/common/file-macpaint.c
- plug-ins/common/file-pvr.c
- plug-ins/common/meson.build
- plug-ins/common/wia.c
- plug-ins/python/colorxhtml.py
- plug-ins/python/file-openraster.py
- plug-ins/python/foggify.py
- plug-ins/python/gradients-save-as-css.py
- plug-ins/python/histogram-export.py
- plug-ins/python/meson.build
- plug-ins/python/palette-export-as-kpl.py
- plug-ins/python/palette-offset.py
- plug-ins/python/palette-sort.py
- plug-ins/python/palette-to-gradient.py
- plug-ins/python/pygimp.interp.in
- plug-ins/python/pygimp_win.interp
- plug-ins/python/python-console/pyconsole.py
- plug-ins/python/python-console/python-console.py
- plug-ins/python/spyro-plus.py
- plug-ins/python/test-dialog.py
- plug-ins/script-fu/gimp-script-fu-interpreter.interp.in
- po-python/POTFILES.in

</details>



This page details GIMP's support for non-native plugins, primarily focusing on the Python 3 infrastructure (Python-Fu), the interactive Python console, and the generalized interpreter registration system that enables support for languages like Lua and Scheme.

## Python-Fu Infrastructure

GIMP 3.0 utilizes Python 3 via GObject Introspection (`gi`). Python plugins are no longer restricted to a specialized "GimpFu" module but instead interact directly with the GIMP API through the `Gimp` and `Gegl` namespaces [plug-ins/python/spyro-plus.py:18-25]().

### Plugin Structure and Registration
Python plugins are implemented as classes inheriting from `Gimp.PlugIn` [plug-ins/python/gradients-save-as-css.py:119](). They must implement virtual methods to define their behavior and PDB (Procedure Database) presence.

| Method | Purpose |
| :--- | :--- |
| `do_query_procedures` | Returns a list of procedure names the plugin provides [plug-ins/python/foggify.py:105-106](). |
| `do_create_procedure` | Configures the `Gimp.Procedure`, including arguments, menu paths, and documentation [plug-ins/python/foggify.py:108-138](). |
| `do_set_i18n` | Sets the translation domain for the plugin [plug-ins/python/foggify.py:102-103](). |

### Execution Flow
When a Python plugin is invoked, the `Gimp.main` function entry point starts the plugin process, passing the plugin's GType and arguments [plug-ins/python/spyro-plus.py:140]().

**Data Flow: Python Plugin Execution**
```mermaid
graph TD
    subgraph "GIMP Core Process"
        A["PDB Call"] --> B["GimpInterpreterDB"]
    end
    
    subgraph "External Process (Python)"
        B --> C["Interpreter (python3)"]
        C --> D["Plugin Script (.py)"]
        D --> E["Gimp.PlugIn.do_create_procedure()"]
        E --> F["Procedure Run Callback"]
        F --> G["Gimp.get_pdb().run_procedure()"]
    end
    
    G -- "API Call" --> A
```
**Sources:** [plug-ins/python/foggify.py:31-140](), [plug-ins/python/spyro-plus.py:18-140](), [app/plug-in/gimpinterpreterdb.c:41-42]()

## Python Console

The Python Console provides an interactive environment for executing GIMP commands in real-time. It is implemented using a `Gtk.TextView` widget and the standard Python `code` module [plug-ins/python/python-console/pyconsole.py:41-48]().

### Key Components
*   **`pyconsole.py`**: A reusable Gtk-based Python console widget. It handles syntax highlighting (via tags), command history, and output redirection for `stdout` and `stderr` [plug-ins/python/python-console/pyconsole.py:15-34]().
*   **`python-console.py`**: The GIMP plugin wrapper that initializes the console with GIMP-specific namespaces like `Gimp`, `Gegl`, `Babl`, and `GimpUi` [plug-ins/python/python-console/python-console.py:47-60]().
*   **Procedure Browser Integration**: The console can generate Python code templates for PDB procedures selected via the browser [plug-ins/python/python-console/python-console.py:146-165]().

**Sources:** [plug-ins/python/python-console/pyconsole.py:1-134](), [plug-ins/python/python-console/python-console.py:44-124]()

## Example Python Plugins

The repository contains several reference implementations of Python plugins demonstrating different GIMP capabilities.

| Plugin | Key Features Demonstrated | File |
| :--- | :--- | :--- |
| `spyro-plus` | Complex math-based drawing, interactive Gtk dialogs, and path creation [plug-ins/python/spyro-plus.py:3-50](). | [plug-ins/python/spyro-plus.py]() |
| `foggify` | ImageProcedure, layer creation, and GEGL filter application (`gegl:plasma`) [plug-ins/python/foggify.py:58-87](). | [plug-ins/python/foggify.py]() |
| `histogram-export` | CSV file I/O and iterating over histogram data via the PDB [plug-ins/python/histogram-export.py:88-148](). | [plug-ins/python/histogram-export.py]() |
| `palette-sort` | Complex data manipulation, custom sorting algorithms, and palette entry management [plug-ins/python/palette-sort.py:183-210](). | [plug-ins/python/palette-sort.py]() |
| `file-openraster` | Implementation of a complex file format (ORA) using `zipfile` and XML parsing [plug-ins/python/file-openraster.py:128-150](). | [plug-ins/python/file-openraster.py]() |

**Sources:** [plug-ins/python/meson.build:1-13]()

## Interpreter Registration System

GIMP uses a generalized system to handle scripts written in various languages. This is managed by `GimpInterpreterDB`, which reads `.interp` files to associate file extensions with specific binary interpreters.

### Interp File Format
An `.interp` file defines how to execute a specific script type. For example, the Python interpreter configuration defines the path to the python executable and the arguments required to run a script [plug-ins/python/pygimp.interp.in:63-67]().

### Supported Interpreters
*   **Python**: Configured via `pygimp.interp`. On Windows, it distinguishes between `python.exe` (console) and `pythonw.exe` (windowed) [plug-ins/python/meson.build:42-61]().
*   **Lua**: Supported via `lua.interp` for Lua-based plugins [extensions/lua.interp.in:1-5]().
*   **Script-Fu**: Handled as a specialized interpreter for Scheme scripts [plug-ins/script-fu/gimp-script-fu-interpreter.interp.in:1-5]().

**Interpreter Mapping Architecture**
```mermaid
classDiagram
    class GimpInterpreterDB {
        +load_interp_file()
        +get_interpreter()
    }
    class InterpreterConfig {
        +String language
        +String executable_path
        +String extension
    }
    GimpInterpreterDB "1" -- "*" InterpreterConfig : manages
    
    note for InterpreterConfig "Defined in .interp files\n(e.g., pygimp.interp)"
```
**Sources:** [app/plug-in/gimpinterpreterdb.c:41-42](), [plug-ins/python/meson.build:41-68](), [extensions/lua.interp.in:1-5]()

## Build and Installation

Python plugins are installed into the `plug-ins` directory within subfolders matching their script name [plug-ins/python/meson.build:28-29]().

*   **Meson Configuration**: The `python_plugins` list in `plug-ins/python/meson.build` defines which scripts are included in the build [plug-ins/python/meson.build:1-13]().
*   **Development Trick**: During development, GIMP uses a helper script `cp-plug-in-subfolder.py` to copy scripts into the build directory's subfolders, allowing them to be run without a full installation [plug-ins/python/meson.build:36-38]().
*   **Testing**: Python-based unit tests for `libgimp` are executed using `libgimp-run-python-test.py` [libgimp/tests/meson.build:32-36]().

**Sources:** [plug-ins/python/meson.build:1-40](), [libgimp/tests/meson.build:26-36]()

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- INSTALL.in
- app-tools/meson.build
- app/meson.build
- app/operations/gimpoperationborder.c
- app/operations/gimpoperationshrink.c
- app/sanity.c
- app/tests/meson.build
- app/tests/test-save-and-export.py
- app/widgets/gimplanguagestore.c
- build/linux/appimage/3_dist-gimp-goappimage.sh
- build/linux/appimage/AppRun
- build/linux/flatpak/1_build-deps-flatpakbuilder.sh
- build/linux/flatpak/2_build-gimp-flatpakbuilder.sh
- build/linux/flatpak/3_dist-gimp-flatpakbuilder.sh
- build/linux/flatpak/README.md
- build/linux/flatpak/org.gimp.GIMP-nightly.json
- build/linux/snap/1_build-deps-snapcraft.sh
- build/linux/snap/2_build-gimp-snapcraft.sh
- build/linux/snap/3_dist-gimp-snapcraft.sh
- build/linux/snap/README.md
- build/linux/snap/snapcraft.yaml
- build/windows/1_build-deps-msys2.ps1
- build/windows/2_build-gimp-msys2.ps1
- build/windows/2_bundle-gimp-uni_base.py
- build/windows/all-deps-uni.txt
- build/windows/installer/3_dist-gimp-inno.ps1
- build/windows/patches/0001-Disable-poppler-which-requires-C-23.patch
- build/windows/patches/0001-Disable-some-things-due-to-lack-of-packages.patch
- build/windows/store/3_dist-gimp-winsdk.ps1
- build/windows/store/README.md
- docs/meson.build
- meson.build
- meson_options.txt
- plug-ins/script-fu/interpreter/meson.build
- plug-ins/script-fu/server/meson.build
- tools/gen-languages.c
- tools/man2md.py
- tools/meson.build

</details>



This document describes the systems and processes used to build GIMP from source code and package it for distribution across different platforms. It covers the Meson build system, the GitLab CI/CD pipeline, and platform-specific packaging workflows for Windows, Linux, and macOS.

## CI/CD Pipeline

GIMP uses GitLab CI/CD for continuous integration, automated testing, and delivery. The pipeline is defined in `.gitlab-ci.yml` and manages a multi-stage workflow from dependency resolution to final installer creation.

### Pipeline Stages

The pipeline consists of four sequential stages:

```mermaid
flowchart LR
    "dependencies"["dependencies (Docker images & core deps)"] 
    "build"["build (GIMP & plugins)"]
    "analysis"["analysis (Static/Dynamic tests)"]
    "distribution"["distribution (Installers & Bundles)"]

    "dependencies" --> "build"
    "build" --> "analysis"
    "analysis" --> "distribution"
```

Sources: [.gitlab-ci.yml:104-109]()

### Pipeline Types and Triggers

The CI system identifies five distinct pipeline types based on the source of the event:

| Pipeline Type | Trigger Condition | Primary Tasks |
|:---|:---|:---|
| **Merge Request** | `$CI_PIPELINE_SOURCE == "merge_request_event"` | Abbreviated Linux build, static analysis, `clang-format`. |
| **Commit** | Push to branch (no MR, no tag) | Full Linux build, source tarball, developer documentation. |
| **Release** | `$CI_COMMIT_TAG != null` | Source tarball, AppImage, Windows Installer, MS Store upload. |
| **Custom/Scheduled** | Web GUI, API, or Cron | Regular distribution builds and slow test suites. |
| **Labeled MR** | Specific GitLab labels | Trigger platform-specific packaging for testing. |

Sources: [.gitlab-ci.yml:32-78]()

For details on Docker image management and specific job definitions, see [CI/CD Pipeline](#5.1).

## Build System Architecture

GIMP uses the **Meson** build system [meson.build:1-9](). The build process detects the host environment and configures the project accordingly.

### Host Detection and Platform Flags

The build system identifies the architecture and OS to set preprocessor definitions:

```mermaid
graph TD
    subgraph "Code Entities (meson.build)"
        host_os["host_machine.system()"]
        platform_win["platform_windows"]
        platform_osx["platform_osx"]
        platform_lin["platform_linux"]
        conf_data["configuration_data()"]
    end

    host_os -- "contains 'mingw'/'windows'" --> platform_win
    host_os -- "contains 'darwin'" --> platform_osx
    host_os -- "contains 'linux'" --> platform_lin

    platform_win -- "set" --> win_flag["PLATFORM_WINDOWS"]
    platform_osx -- "set" --> osx_flag["PLATFORM_OSX"]
    conf_data -- "GIMP_UNSTABLE" --> stable_logic["(minor % 2 != 0)"]
```

Sources: [meson.build:153-224](), [meson.build:97-104]()

### Dependency Management

GIMP requires several core libraries to be present or built first:
1. **babl**: Pixel format library.
2. **GEGL**: Graph-based image processing engine.
3. **GTK+ 3**: UI toolkit.
4. **GExiv2**: Metadata handling.

The Windows build system handles these via `vcpkg` or `MSYS2` packages [build/windows/1_build-deps-msys2.ps1:55-68](), while Linux builds rely on `apt-get` within Debian-based CI runners [.gitlab-ci.yml:173-188]().

## Platform-Specific Distribution

### Windows Build and Distribution
The Windows pipeline uses MSYS2/Clang environments to build GIMP. It supports creating both traditional installers and modern MSIX packages.
- **Installer**: Built using **Inno Setup** via `3_dist-gimp-inno.ps1` [build/windows/installer/3_dist-gimp-inno.ps1:51-53]().
- **MS Store**: Built using the **Windows SDK** and `msstore-cli` via `3_dist-gimp-winsdk.ps1` [build/windows/store/3_dist-gimp-winsdk.ps1:39-50]().
- **Bundling**: The `2_bundle-gimp-uni_base.py` script gathers DLLs from the MSYS2 prefix and GIMP prefix into a relocatable folder [build/windows/2_bundle-gimp-uni_base.py:43-47]().

For details, see [Windows Build System](#5.2).

### Linux Packaging
Linux distribution is handled via three primary formats:
- **Flatpak**: Defined by `org.gimp.GIMP-nightly.json`, using the GNOME SDK [build/linux/flatpak/org.gimp.GIMP-nightly.json:4-6]().
- **AppImage**: Created using `go-appimagetool`, bundling dependencies into an `AppDir` [build/linux/appimage/3_dist-gimp-goappimage.sh:43-50]().
- **Snap**: Configured via `snapcraft.yaml`, utilizing the `core24` base [build/linux/snap/snapcraft.yaml:1-6]().

For details, see [Linux Packaging](#5.3).

### macOS Build and Distribution
The macOS build utilizes `apple-clang` and standard macOS frameworks (Foundation, AppKit) [meson.build:216-224](). The process involves creating a `.app` bundle, signing the code, and packaging it into a DMG.

For details, see [macOS Build and Distribution](#5.4).

## Versioning and Release Management

GIMP's versioning logic is calculated within `meson.build`:
- **Stable vs Unstable**: Determined by the minor version (even is stable, odd is unstable) [meson.build:98-99]().
- **Release vs Git**: Determined by the micro version (even is release, odd is development) [meson.build:102-103]().
- **Interface Age**: Used for Libtool/SOVERSION calculations to maintain binary compatibility [meson.build:68-80]().

### Release Identification

```mermaid
flowchart TD
    "GIMP_VERSION"["GIMP_VERSION (e.g. 3.3.1)"]
    "GIMP_APP_VERSION_MINOR"["GIMP_APP_VERSION_MINOR"]
    "GIMP_APP_VERSION_MICRO"["GIMP_APP_VERSION_MICRO"]

    "GIMP_VERSION" --> "GIMP_APP_VERSION_MINOR"
    "GIMP_VERSION" --> "GIMP_APP_VERSION_MICRO"

    "GIMP_APP_VERSION_MINOR" -- "is even?" --> "STABLE"["GIMP_UNSTABLE = false"]
    "GIMP_APP_VERSION_MINOR" -- "is odd?" --> "UNSTABLE"["GIMP_UNSTABLE = 1"]

    "GIMP_APP_VERSION_MICRO" -- "is even?" --> "RELEASE"["GIMP_RELEASE = 1"]
    "GIMP_APP_VERSION_MICRO" -- "is odd?" --> "GIT"["GIMP_RELEASE = false"]
```

Sources: [meson.build:29-104]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- .gitlab/issue_templates/Default.md
- .gitlab/issue_templates/feature.md
- .gitlab/issue_templates/performance.md
- .gitlab/issue_templates/security.md
- .gitlab/merge_request_templates/default.md
- app/operations/gimpoperationborder.c
- app/operations/gimpoperationshrink.c
- build/linux/appimage/3_dist-gimp-goappimage.sh
- build/linux/appimage/AppRun
- build/linux/flatpak/1_build-deps-flatpakbuilder.sh
- build/linux/flatpak/2_build-gimp-flatpakbuilder.sh
- build/linux/flatpak/3_dist-gimp-flatpakbuilder.sh
- build/linux/flatpak/README.md
- build/linux/flatpak/org.gimp.GIMP-nightly.json
- build/linux/snap/1_build-deps-snapcraft.sh
- build/linux/snap/2_build-gimp-snapcraft.sh
- build/linux/snap/3_dist-gimp-snapcraft.sh
- build/linux/snap/README.md
- build/linux/snap/snapcraft.yaml
- build/windows/1_build-deps-msys2.ps1
- build/windows/2_build-gimp-msys2.ps1
- build/windows/2_bundle-gimp-uni_base.py
- build/windows/all-deps-uni.txt
- build/windows/installer/3_dist-gimp-inno.ps1
- build/windows/patches/0001-Disable-poppler-which-requires-C-23.patch
- build/windows/patches/0001-Disable-some-things-due-to-lack-of-packages.patch
- build/windows/store/3_dist-gimp-winsdk.ps1
- build/windows/store/README.md

</details>



This page documents GIMP's Continuous Integration and Continuous Delivery pipeline, which is implemented using GitLab CI. The CI/CD pipeline is responsible for building, testing, and packaging GIMP for various platforms, enabling automated quality checks and distribution.

## Pipeline Overview

GIMP uses GitLab CI/CD to automate the build and distribution process. The pipeline is configured in the `.gitlab-ci.yml` file in the root of the repository. It is structured into four primary stages: `dependencies`, `build`, `analysis`, and `distribution` [.gitlab-ci.yml:104-108]().

```mermaid
flowchart TD
    subgraph "Pipeline Stages [.gitlab-ci.yml]"
        dependencies["dependencies stage"]
        build["build stage"]
        analysis["analysis stage"]
        distribution["distribution stage"]
    end
    
    dependencies -->|"Build babl, GEGL"| build
    build -->|"Static/Dynamic Analysis"| analysis
    build -->|"Packaging & Publishing"| distribution
```

Sources: [.gitlab-ci.yml:104-108]()

## Pipeline Types

There are five main types of pipeline triggers defined in the CI workflow, categorized by the source of the event [.gitlab-ci.yml:32-34]():

1.  **Merge Request Pipelines**: Triggered on `merge_request_event`. Runs abbreviated Linux builds and quality tests [.gitlab-ci.yml:36-44]().
2.  **Labeled Merge Requests**: Triggered when specific labels (e.g., `.*Package`) are added to an MR to run heavy distribution jobs [.gitlab-ci.yml:46-48]().
3.  **Commit Pipelines**: Triggered on `push` events (excluding tags). Runs full Linux builds, execution tests, and generates source tarballs [.gitlab-ci.yml:50-59]().
4.  **Release Pipelines**: Triggered by git tags (`$CI_COMMIT_TAG != null`). Executes non-interruptible jobs to produce final installers and store uploads [.gitlab-ci.yml:61-70]().
5.  **Custom/Scheduled Pipelines**: Triggered via Web GUI, API, or schedules. These allow manual selection of `distribution_pipeline` or `test_pipeline` inputs [.gitlab-ci.yml:1-24](), [.gitlab-ci.yml:73-77]().

Sources: [.gitlab-ci.yml:1-77]()

## Build Environments and Docker Management

The CI system uses a multi-stage Docker-based workflow to manage build environments.

### Debian Environment (Linux)
The standard build environment is based on Debian (currently "trixie") [.gitlab-ci.yml:87-89](). 
- **Docker Image Management**: The `deps-debian-nonreloc` job uses `buildah` to dynamically generate a Docker image containing all build-time dependencies like `meson`, `bison`, `flex`, and `libgtk-3-bin` [.gitlab-ci.yml:159-188]().
- **Environment Setup**: The `ENVIRON` anchor sets up critical variables such as `PKG_CONFIG_PATH`, `LD_LIBRARY_PATH`, and `GI_TYPELIB_PATH` to point to the local installation prefix `_install-x86_64_v3` [.gitlab-ci.yml:142-157]().

### Windows Environment (MSYS2)
Windows builds utilize PowerShell scripts to manage MSYS2 and `vcpkg` environments.
- **Dependency Installation**: `build/windows/1_build-deps-msys2.ps1` detects the system architecture and installs packages from `build/windows/all-deps-uni.txt` [.build/windows/1_build-deps-msys2.ps1:40-68]().
- **Clang/LLVM**: The Windows CI specifically targets `clang64` or `clangarm64` environments for modern toolchain support [.build/windows/1_build-deps-msys2.ps1:49-52]().

Sources: [.gitlab-ci.yml:87-188](), [build/windows/1_build-deps-msys2.ps1:40-68](), [build/windows/all-deps-uni.txt:1-61]()

## Distribution Workflow

The CI produces multiple installable formats. The logic is split between YAML job definitions and platform-specific scripts.

### Linux Formats: AppImage, Flatpak, and Snap
- **AppImage**: Built via `build/linux/appimage/3_dist-gimp-goappimage.sh`. It requires a relocatable build (`-Drelocatable-bundle=yes`) and uses `go-appimagetool` to bundle dependencies [.build/linux/appimage/3_dist-gimp-goappimage.sh:43-52](), [.build/linux/appimage/3_dist-gimp-goappimage.sh:135-139]().
- **Flatpak**: Defined by `build/linux/flatpak/org.gimp.GIMP-nightly.json`. It uses the `org.gnome.Sdk` and bundles specific modules like `gexiv2` and `openexr` [.build/linux/flatpak/org.gimp.GIMP-nightly.json:4-134]().
- **Snap**: Configured in `build/linux/snap/snapcraft.yaml`. It uses `core24` as a base and defines complex layouts to bind `/etc/gimp` and library paths for 3rd-party plugins [.build/linux/snap/snapcraft.yaml:4-56]().

### Windows Formats: Inno Setup and MSIX
- **Inno Setup**: `build/windows/installer/3_dist-gimp-inno.ps1` automates the creation of the `.exe` installer. It handles translation of installer strings via `iso_639_custom.xml` and compiles the final binary using `iscc.exe` [.build/windows/installer/3_dist-gimp-inno.ps1:51-53](), [.build/windows/installer/3_dist-gimp-inno.ps1:136-143]().
- **MSIX (MS Store)**: `build/windows/store/3_dist-gimp-winsdk.ps1` uses the Windows SDK. It detects the `win_sdk_version` from the registry and uses `msstore-cli` for automated submission during release pipelines [.build/windows/store/3_dist-gimp-winsdk.ps1:39-53]().

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        yml[".gitlab-ci.yml"]
        ps1_inno["3_dist-gimp-inno.ps1"]
        ps1_store["3_dist-gimp-winsdk.ps1"]
        sh_app["3_dist-gimp-goappimage.sh"]
        json_flat["org.gimp.GIMP-nightly.json"]
    end

    subgraph "System Names"
        stage_dist["Distribution Stage"]
        win_exe["Windows .exe Installer"]
        win_msix["MS Store .msixbundle"]
        lin_app["Linux AppImage"]
        lin_flat["Linux Flatpak"]
    end

    yml --> stage_dist
    stage_dist --> ps1_inno --> win_exe
    stage_dist --> ps1_store --> win_msix
    stage_dist --> sh_app --> lin_app
    stage_dist --> json_flat --> lin_flat
```

Sources: [build/linux/appimage/3_dist-gimp-goappimage.sh:43-139](), [build/linux/flatpak/org.gimp.GIMP-nightly.json:1-134](), [build/linux/snap/snapcraft.yaml:1-56](), [build/windows/installer/3_dist-gimp-inno.ps1:51-143](), [build/windows/store/3_dist-gimp-winsdk.ps1:39-53]()

## Static Analysis and Quality Gates

The `analysis` stage includes several specialized jobs:
- **cppcheck**: Triggered by `GIMP_CI_CPPCHECK`. Performs static analysis on the C/C++ codebase [.gitlab-ci.yml:21]() [.gitlab-ci.yml:94-95]().
- **Tartan**: A Debian Clang build using the Tartan static analysis plugin [.gitlab-ci.yml:22]().
- **Clang-Format**: Automated check for code style compliance during Merge Requests [.gitlab-ci.yml:39]().
- **Werror**: Many CI jobs set `-Dwerror=true` via the `WARN_AS_ERROR_ON_CI` variable to ensure that compiler warnings are treated as fatal errors [.gitlab-ci.yml:125](), [.gitlab-ci.yml:138]().

Sources: [.gitlab-ci.yml:21-39](), [.gitlab-ci.yml:125-138]()

## Multi-Stage Build Logic

The pipeline heavily leverages GitLab's `needs` and `artifacts` keywords to pass data between stages.

```mermaid
flowchart TD
    subgraph "Stage: dependencies"
        deps_deb["deps-debian-nonreloc"]
    end

    subgraph "Stage: build"
        gimp_deb["gimp-debian [.debian-nonreloc]"]
    end

    subgraph "Stage: distribution"
        dist_app["dist-appimage-weekly"]
    end

    deps_deb -- "Docker Image" --> gimp_deb
    gimp_deb -- "Artifacts: _install-x86_64_v3" --> dist_app
```

### Data Flow Implementation
1.  **Dependencies**: `deps-debian-nonreloc` builds the base image and pushes it to the GitLab Container Registry `$CI_REGISTRY_IMAGE` [.gitlab-ci.yml:87](), [.gitlab-ci.yml:169]().
2.  **Compilation**: `gimp-debian` (extending `.debian-nonreloc`) pulls the image, runs `meson setup` and `ninja install`, then exports the `_install` directory as an artifact [.gitlab-ci.yml:112-144]().
3.  **Bundling**: Distribution jobs like `dist-appimage-weekly` download these artifacts to avoid recompiling the entire core during the packaging phase [.gitlab-ci.yml:142]().

Sources: [.gitlab-ci.yml:87-169](), [.gitlab-ci.yml:112-144]()

---

# Page: Windows Build System

# Windows Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- app/operations/gimpoperationborder.c
- app/operations/gimpoperationshrink.c
- build/linux/appimage/3_dist-gimp-goappimage.sh
- build/linux/appimage/AppRun
- build/linux/flatpak/1_build-deps-flatpakbuilder.sh
- build/linux/flatpak/2_build-gimp-flatpakbuilder.sh
- build/linux/flatpak/3_dist-gimp-flatpakbuilder.sh
- build/linux/flatpak/README.md
- build/linux/flatpak/org.gimp.GIMP-nightly.json
- build/linux/snap/1_build-deps-snapcraft.sh
- build/linux/snap/2_build-gimp-snapcraft.sh
- build/linux/snap/3_dist-gimp-snapcraft.sh
- build/linux/snap/README.md
- build/linux/snap/snapcraft.yaml
- build/macos/1_build-deps-macports.sh
- build/macos/2_build-gimp-macports.sh
- build/macos/2_bundle-gimp-uni_base.py
- build/macos/Info.plist
- build/macos/all-deps-uni.txt
- build/macos/dmg/3_dist-gimp-apple.sh
- build/macos/dmg/gimp-hardening.entitlements
- build/macos/dmg/python.coderequirement
- build/macos/patches/0001-build-macos-Do-not-require-gexiv2-0.14-on-homebrew.patch
- build/macos/patches/xdg-email
- build/windows/1_build-deps-msys2.ps1
- build/windows/2_build-gimp-msys2.ps1
- build/windows/2_bundle-gimp-uni_base.py
- build/windows/all-deps-uni.txt
- build/windows/installer/3_dist-gimp-inno.ps1
- build/windows/installer/gimp-setup.iss
- build/windows/installer/lang/its/gimp-ms-installer-config.its.in
- build/windows/installer/lang/its/meson.build
- build/windows/installer/lang/list-installer-langs.py
- build/windows/installer/lang/meson.build
- build/windows/installer/lang/setup.isl.xml.in
- build/windows/patches/0001-Disable-poppler-which-requires-C-23.patch
- build/windows/patches/0001-Disable-some-things-due-to-lack-of-packages.patch
- build/windows/store/3_dist-gimp-winsdk.ps1
- build/windows/store/AppxManifest.xml
- build/windows/store/README.md
- desktop/gimp.desktop.in.in
- desktop/meson.build
- desktop/test-appdata.py
- devel-docs/os-support.txt
- plug-ins/generate_mime_ext.py
- plug-ins/twain/meson.build
- tools/lib_bundle.py

</details>



The Windows Build System is responsible for compiling GIMP, creating Windows installers, and generating Microsoft Store packages. This process relies on **MSYS2** for the development environment, **Meson** for the build configuration, and **PowerShell** scripts to orchestrate the bundling and packaging pipeline.

## Overview

The GIMP Windows build process supports multiple architectures (x64 and ARM64) and distribution methods. It is integrated into the GitLab CI/CD pipeline, allowing for automated creation of installers and store bundles.

### Architecture and Distribution Matrix

| Architecture | Windows Installer (Inno) | Microsoft Store (MSIX) |
|--------------|-------------------|-----------------|
| x64 (64-bit) | ✓ | ✓ |
| ARM64        | ✓ | ✓ |

### Build Pipeline

The build pipeline consists of three main stages: dependency resolution, GIMP compilation, and distribution packaging.

**Build Pipeline Diagram**
```mermaid
flowchart TD
    subgraph "Dependencies Stage"
        SOURCE["Source Code"] --> DEPS_SCRIPT["1_build-deps-msys2.ps1"]
        DEPS_SCRIPT --> BABL["Build Babl"]
        BABL --> GEGL["Build GEGL"]
    end
    
    subgraph "GIMP Build Stage"
        GEGL --> GIMP_SCRIPT["2_build-gimp-msys2.ps1"]
        GIMP_SCRIPT --> GIMP_BUILD["Build GIMP"]
        GIMP_BUILD --> BUNDLE_64["Bundle: gimp-clang64"]
        GIMP_BUILD --> BUNDLE_ARM64["Bundle: gimp-clangarm64"]
    end
    
    subgraph "Distribution Stage"
        BUNDLE_64 & BUNDLE_ARM64 --> INNO_SCRIPT["3_dist-gimp-inno.ps1"]
        BUNDLE_64 & BUNDLE_ARM64 --> MSIX_SCRIPT["3_dist-gimp-winsdk.ps1"]
        
        INNO_SCRIPT --> INSTALLER[".exe Installer"]
        MSIX_SCRIPT --> MSIX[".msixbundle Package"]
    end
```
Sources: [.gitlab-ci.yml:9-10](), [build/windows/1_build-deps-msys2.ps1](), [build/windows/2_build-gimp-msys2.ps1](), [build/windows/installer/3_dist-gimp-inno.ps1](), [build/windows/store/3_dist-gimp-winsdk.ps1]()

## Build Environment

The Windows build environment is primarily based on **MSYS2**, providing a MINGW-w64 toolchain. Alternatively, the system supports **vcpkg** for certain dependency scenarios.

### MSYS2 Environment Setup

The build system detects the MSYS2 installation path and selects the appropriate subsystem prefix based on the host architecture: `clang64` for x86_64 and `clangarm64` for ARM64.

**MSYS2 Environment Diagram**
```mermaid
flowchart TD
    subgraph "MSYS2_Installation"
        MSYS["MSYS2_ROOT"] --> CLANG64["MSYSTEM: clang64"]
        MSYS --> CLANGARM64["MSYSTEM: clangarm64"]
    end
    
    subgraph "Package_Management"
        CLANG64 & CLANGARM64 --> PACMAN["pacman -S --needed"]
        PACMAN --> ALL_DEPS["build/windows/all-deps-uni.txt"]
    end
    
    subgraph "Build_Entities"
        ALL_DEPS --> BABL_ENT["babl (Library)"]
        ALL_DEPS --> GEGL_ENT["gegl (Library)"]
        BABL_ENT & GEGL_ENT --> GIMP_ENT["gimp (Application)"]
    end
```
Sources: [build/windows/1_build-deps-msys2.ps1:40-52](), [build/windows/all-deps-uni.txt]()

### Dependencies Installation

The script `1_build-deps-msys2.ps1` parses `build/windows/all-deps-uni.txt` to install required packages. It handles both build-time tools (gettext, meson, perl) and runtime libraries (GTK3, cairo, poppler).

Sources: [build/windows/1_build-deps-msys2.ps1:66-67](), [build/windows/all-deps-uni.txt:1-58]()

## Build Process

### Building Dependencies (Babl and GEGL)

Core dependencies `babl` and `gegl` are built from source to ensure they match the latest requirements of the GIMP master branch. The function `self_build` in `1_build-deps-msys2.ps1` clones the repositories and executes the Meson build.

Sources: [build/windows/1_build-deps-msys2.ps1:85-125]()

### Building GIMP

The script `2_build-gimp-msys2.ps1` handles the GIMP compilation. It configures the build using `meson setup` with specific Windows flags like `-Dbuild-id='org.gimp.GIMP_official'`.

Sources: [build/windows/2_build-gimp-msys2.ps1:45-47]()

## Bundling and Distribution

GIMP on Windows requires a "relocatable bundle"—a self-contained directory containing the executable and all necessary DLLs and data files.

### The Bundling Pipeline

The Python script `build/windows/2_bundle-gimp-uni_base.py` creates this bundle by copying files from the MSYS2 prefix and the GIMP installation prefix.

**Bundling Logic**
1. **Base DLLs**: Copies `gdbus.exe`, `gspawn-helper.exe`, and GLIB schemas.
2. **Core Features**: Copies `libbabl`, `libgegl`, and GIMP core DLLs.
3. **GObject Introspection**: Uses `g-ir-inspect` to recursively find and bundle `.typelib` dependencies.
4. **Icons/Themes**: Bundles Adwaita and hicolor icon sets to prevent UI crashes.

Sources: [build/windows/2_bundle-gimp-uni_base.py:107-144](), [build/windows/2_bundle-gimp-uni_base.py:65-79]()

### Windows Installer (Inno Setup)

The Inno Setup script `3_dist-gimp-inno.ps1` generates the `.exe` installer. It dynamically creates translation files by parsing `iso_639_custom.xml`.

**Inno Setup Data Flow**
```mermaid
flowchart LR
    XML["iso_639_custom.xml"] --> PS_SCRIPT["3_dist-gimp-inno.ps1"]
    PS_SCRIPT --> ISL["Generated .isl Files"]
    ISL --> ISCC["iscc.exe (Inno Compiler)"]
    GIMP_BUNDLE["GIMP Bundle Dir"] --> ISCC
    ISCC --> EXE["gimp-version-setup.exe"]
```
Sources: [build/windows/installer/3_dist-gimp-inno.ps1:139-160](), [build/windows/installer/3_dist-gimp-inno.ps1:53]()

### Microsoft Store (MSIX)

The MSIX packaging process is handled by `3_dist-gimp-winsdk.ps1`. It uses the Windows SDK tools (`MakeAppx.exe`, `SignTool.exe`) to create a `.msixbundle`.

**Key MSIX Steps:**
1. **Manifest Configuration**: Modifies `AppxManifest.xml` with the correct identity (e.g., `GIMP.GIMPInsider` for dev builds).
2. **Version Mapping**: Converts GIMP versioning to a 4-part Windows compliant version (`major.minor.micro.revision`).
3. **Bundling**: Combines x64 and ARM64 MSIX packages into a single bundle for the store.

Sources: [build/windows/store/3_dist-gimp-winsdk.ps1:116-127](), [build/windows/store/3_dist-gimp-winsdk.ps1:132-150]()

## CI/CD Integration

The `.gitlab-ci.yml` file defines the triggers for these Windows builds.
- **GIMP_CI_WIN_INSTALLER**: Triggers native MSYS2 builds followed by Inno Setup.
- **GIMP_CI_MS_STORE**: Triggers ARM64 and x64 builds followed by MSIX bundling.

Sources: [.gitlab-ci.yml:9-10](), [.gitlab-ci.yml:67-70]()

---

# Page: Linux Packaging

# Linux Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- app/operations/gimpoperationborder.c
- app/operations/gimpoperationshrink.c
- build/linux/appimage/3_dist-gimp-goappimage.sh
- build/linux/appimage/AppRun
- build/linux/flatpak/1_build-deps-flatpakbuilder.sh
- build/linux/flatpak/2_build-gimp-flatpakbuilder.sh
- build/linux/flatpak/3_dist-gimp-flatpakbuilder.sh
- build/linux/flatpak/README.md
- build/linux/flatpak/org.gimp.GIMP-nightly.json
- build/linux/snap/1_build-deps-snapcraft.sh
- build/linux/snap/2_build-gimp-snapcraft.sh
- build/linux/snap/3_dist-gimp-snapcraft.sh
- build/linux/snap/README.md
- build/linux/snap/snapcraft.yaml
- build/windows/1_build-deps-msys2.ps1
- build/windows/2_build-gimp-msys2.ps1
- build/windows/2_bundle-gimp-uni_base.py
- build/windows/all-deps-uni.txt
- build/windows/installer/3_dist-gimp-inno.ps1
- build/windows/patches/0001-Disable-poppler-which-requires-C-23.patch
- build/windows/patches/0001-Disable-some-things-due-to-lack-of-packages.patch
- build/windows/store/3_dist-gimp-winsdk.ps1
- build/windows/store/README.md

</details>



This document explains how GIMP is packaged and distributed for Linux systems through AppImage, Flatpak, and Snap formats. These formats allow GIMP to be distributed consistently across various Linux distributions while ensuring all necessary dependencies are included.

## Overview

The GIMP repository contains configuration and scripts for the three major Linux distribution formats. The CI/CD pipeline in `.gitlab-ci.yml` defines specific triggers for these builds:
*   `GIMP_CI_APPIMAGE`: Triggers the AppImage construction.
*   `GIMP_CI_FLATPAK`: Triggers Flatpak build and publishing.
*   `GIMP_CI_SNAP`: Triggers the Snap build process.

Sources: [.gitlab-ci.yml:6-8]()

## AppImage Packaging

### AppImage Structure
AppImage packages are standalone, portable applications. GIMP's AppImage follows a standard structure where `AppRun` sets up the environment before executing the main binary.

```mermaid
graph TD
    subgraph "GIMP AppImage Structure"
        AppImage["GIMP.AppImage"] --> AppRun["AppRun (Entry Script)"]
        AppImage --> AppDir["AppDir/ (Root)"]
        
        AppDir --> Usr["usr/"]
        Usr --> Bin["bin/ (Executables)"]
        Usr --> Lib["lib/ (Libraries)"]
        Usr --> Share["share/ (Data/Icons)"]
        
        Bin --> GimpMain["gimp-3.0"]
        Lib --> Babl["libbabl-0.1.so"]
        Lib --> Gegl["libgegl-0.4.so"]
        Lib --> GimpLib["libgimp-3.0.so"]
    end
```
Sources: [build/linux/appimage/3_dist-gimp-goappimage.sh:151-153](), [build/linux/appimage/AppRun:12-26]()

### Construction and Bundling
The creation process is handled by `3_dist-gimp-goappimage.sh`. It requires a GIMP build configured with `-Drelocatable-bundle=yes`.

1.  **Environment Setup**: The script detects the architecture and installs `go-appimagetool` and `standard-appimagetool`.
2.  **Relocatability Check**: It verifies the build by checking for `relocatable-bundle=yes` in `meson-log.txt`.
3.  **Dependency Bundling**: The function `bund_usr` copies binaries and libraries from the build prefix into the `AppDir`.
4.  **Runtime Integration**: It includes a static `type2-runtime` to handle the squashfs mounting.

Sources: [build/linux/appimage/3_dist-gimp-goappimage.sh:48-62](), [build/linux/appimage/3_dist-gimp-goappimage.sh:135-139](), [build/linux/appimage/3_dist-gimp-goappimage.sh:164-180]()

### AppRun Logic
The `AppRun` script is the execution entry point. It performs critical path adjustments:
*   **LD_PRELOAD**: It explicitly preloads `libbabl`, `libgegl`, and `libgimp` to ensure the bundled versions are used over system libraries.
*   **XDG_DATA_DIRS**: Appends `${APPDIR}/usr/share/` to ensure GIMP finds its icons and data.
*   **Path Mapping**: It converts relative CLI arguments to absolute paths relative to the Original Working Directory (`OWD`) because the AppImage execution context changes the working directory to the mount point.

Sources: [build/linux/appimage/AppRun:14-26](), [build/linux/appimage/AppRun:32-44]()

## Flatpak Packaging

### Flatpak Manifest and Modules
GIMP's Flatpak is defined in `org.gimp.GIMP-nightly.json`. It uses the `org.gnome.Platform` runtime.

```mermaid
classDiagram
    class FlatpakManifest {
        +app-id: org.gimp.GIMP.Nightly
        +runtime: org.gnome.Platform
        +sdk: org.gnome.Sdk
        +command: gimp
    }
    class Module_Babl {
        +name: babl
        +buildsystem: meson
    }
    class Module_Gegl {
        +name: gegl
        +after: [babl]
    }
    class Module_Gimp {
        +name: gimp
        +after: [babl, gegl]
        +config-opts: -Drelocatable-bundle=yes
    }
    FlatpakManifest *-- Module_Babl
    FlatpakManifest *-- Module_Gegl
    FlatpakManifest *-- Module_Gimp
```
Sources: [build/linux/flatpak/org.gimp.GIMP-nightly.json:2-7](), [build/linux/flatpak/org.gimp.GIMP-nightly.json:58-132]()

### Permissions and Sandboxing
The Flatpak manifest defines strict sandbox boundaries using `finish-args`:
*   `--socket=fallback-x11` and `--socket=wayland` for display.
*   `--filesystem=host` for user file access.
*   `--talk-name=org.gnome.Shell.Screenshot` for the screenshot plugin.
*   `--device=all` to support hardware acceleration and input devices.

Sources: [build/linux/flatpak/org.gimp.GIMP-nightly.json:21-39]()

### Build Pipeline
The `3_dist-gimp-flatpakbuilder.sh` script manages the conversion of the built Flatpak repository into a `.flatpak` bundle for distribution. It uses `flatpak build-bundle` to create the final artifact.

Sources: [build/linux/flatpak/3_dist-gimp-flatpakbuilder.sh:70-74]()

## Snap Packaging

### Snapcraft Configuration
The Snap package is defined in `build/linux/snap/snapcraft.yaml`. It uses the `core24` base and the `gnome` extension to simplify GTK integration.

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `confinement` | `strict` | Ensures full sandboxing. |
| `base` | `core24` | The underlying Ubuntu-based runtime. |
| `apps.gimp.extensions` | `[gnome]` | Automatically connects GNOME-related interfaces. |

Sources: [build/linux/snap/snapcraft.yaml:4-6](), [build/linux/snap/snapcraft.yaml:46]()

### Layout and Interface Binding
Snap uses `layout` to map paths inside the read-only snap to standard Linux locations required by plugins:
*   `/etc/gimp` is bound to `$SNAP/etc/gimp`.
*   Babl and GEGL library paths are bound to support third-party plugins that expect libraries in standard architecture-specific paths (e.g., `/usr/lib/$CRAFT_ARCH_TRIPLET_BUILD_FOR/babl-0.1`).

Sources: [build/linux/snap/snapcraft.yaml:48-56]()

### Parts and Build Environment
The `snapcraft.yaml` defines parts for `babl`, `gegl`, and `gimp`. It uses a shared `SNAP_ENVIRON` to ensure consistent build flags like `-fdiagnostics-color=always`. The `gimp` part is built with `-Drelocatable-bundle=yes`.

Sources: [build/linux/snap/snapcraft.yaml:87-100](), [build/linux/snap/snapcraft.yaml:179]()

## Distribution Comparison

| Feature | AppImage | Flatpak | Snap |
| :--- | :--- | :--- | :--- |
| **Sandbox** | No (Host-level) | Yes (Bubblewrap) | Yes (AppArmor/Seccomp) |
| **Relocatable** | Required | Required | Required |
| **Build System** | Script-based (`go-appimagetool`) | Manifest-based (`flatpak-builder`) | YAML-based (`snapcraft`) |
| **CI Trigger** | `GIMP_CI_APPIMAGE` | `GIMP_CI_FLATPAK` | `GIMP_CI_SNAP` |

Sources: [.gitlab-ci.yml:6-8](), [build/linux/appimage/3_dist-gimp-goappimage.sh:135-139](), [build/linux/flatpak/org.gimp.GIMP-nightly.json:176-179](), [build/linux/snap/snapcraft.yaml:179]()

---

# Page: macOS Build and Distribution

# macOS Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/macos/1_build-deps-macports.sh
- build/macos/2_build-gimp-macports.sh
- build/macos/2_bundle-gimp-uni_base.py
- build/macos/Info.plist
- build/macos/all-deps-uni.txt
- build/macos/dmg/3_dist-gimp-apple.sh
- build/macos/dmg/gimp-hardening.entitlements
- build/macos/dmg/python.coderequirement
- build/macos/patches/0001-build-macos-Do-not-require-gexiv2-0.14-on-homebrew.patch
- build/macos/patches/xdg-email
- build/windows/installer/gimp-setup.iss
- desktop/gimp.desktop.in.in
- desktop/meson.build
- desktop/test-appdata.py
- plug-ins/generate_mime_ext.py
- tools/lib_bundle.py

</details>



This page documents the macOS-specific build pipeline for GIMP, covering dependency management, the construction of the `.app` bundle, and the final packaging into a Disk Image (`.dmg`). The process is designed to support both Intel (`x86_64`) and Apple Silicon (`arm64`) architectures, utilizing MacPorts or Homebrew for base dependencies.

## Build Process Overview

The macOS build is orchestrated through a series of shell scripts and Python utilities located in `build/macos/`. The workflow transitions from environment preparation and dependency resolution to compilation, followed by bundle relocation and signing.

### Dependency Management
GIMP relies on `build/macos/1_build-deps-macports.sh` to initialize the build environment. This script detects the package manager (MacPorts preferred, Homebrew supported) and installs the necessary libraries defined in `build/macos/all-deps-uni.txt` [build/macos/1_build-deps-macports.sh:25-59]().

Key dependencies like `babl` and `gegl` are built from source within this script to ensure they are linked against the correct prefix and utilize the latest development versions [build/macos/1_build-deps-macports.sh:103-104]().

### Compilation and Relocation
The core GIMP build is triggered by `build/macos/2_build-gimp-macports.sh`. It configures the Meson build system with specific macOS flags, such as `-Drelocatable-bundle=yes` (when building for distribution) to ensure the application can run from any directory [build/macos/2_build-gimp-macports.sh:41-44]().

**Sources:**
- [build/macos/1_build-deps-macports.sh:25-59]()
- [build/macos/all-deps-uni.txt:1-59]()
- [build/macos/2_build-gimp-macports.sh:41-44]()

---

## Bundle Construction

Once GIMP is compiled, it must be organized into a standard macOS Application Bundle (`.app`). This is handled by `build/macos/2_bundle-gimp-uni_base.py`.

### The `bundle()` Function
The script uses a core `bundle()` function to move files from the installation prefix into the bundle structure [build/macos/2_bundle-gimp-uni_base.py:47-131]().

| Source Path | Bundle Destination | Purpose |
|:---|:---|:---|
| `bin/` | `Contents/MacOS/` | Executables and entry points |
| `lib/` | `Contents/lib/` | Shared libraries and GObject introspection typelibs |
| `share/` | `Contents/Resources/` | Data files, icons, and themes |
| `etc/` | `Contents/etc/` | Configuration files |

### Relocation Logic
Because macOS bundles must be self-contained, the script performs several critical relocation tasks:
1.  **Symlink Mapping**: Creates symlinks like `Contents/share` pointing to `Contents/Resources` to satisfy hardcoded paths in GLib/GTK [build/macos/2_bundle-gimp-uni_base.py:73-76]().
2.  **Typelib Processing**: Recompiles `.typelib` files using `g-ir-compiler` to ensure internal paths use `@rpath` instead of absolute system paths [build/macos/2_bundle-gimp-uni_base.py:102-113]().
3.  **Library Dependency Tracking**: Utilizes `tools/lib_bundle.py` to recursively find and copy all required `.dylib` dependencies from the system prefix into the bundle [tools/lib_bundle.py:97-192]().

### Build-to-Bundle Data Flow
The following diagram illustrates how entities from the build system are mapped into the macOS Bundle structure.

**macOS Bundle Assembly Map**
```mermaid
graph TD
    subgraph "Source/Build Space"
        CONFIG_H["config.h"]
        GIMP_EXE["gimp-3.0"]
        LIB_GEGL["libgegl-0.4.dylib"]
        PLIST_IN["Info.plist"]
    end

    subgraph "Code Entities"
        BUNDLE_PY["2_bundle-gimp-uni_base.py"]
        LIB_BUNDLE["lib_bundle.py"]
        FIND_DEPS["find_dependencies()"]
    end

    subgraph "macOS Bundle Structure"
        B_EXE["Contents/MacOS/gimp-3.0"]
        B_LIB["Contents/lib/"]
        B_PLIST["Contents/Info.plist"]
    end

    BUNDLE_PY -- "reads" --> CONFIG_H
    BUNDLE_PY -- "copies" --> GIMP_EXE
    GIMP_EXE --> B_EXE
    
    BUNDLE_PY -- "calls" --> LIB_BUNDLE
    LIB_BUNDLE -- "executes" --> FIND_DEPS
    FIND_DEPS -- "scans" --> LIB_GEGL
    LIB_GEGL -- "relocated to" --> B_LIB
    
    PLIST_IN -- "configured by 3_dist" --> B_PLIST
```

**Sources:**
- [build/macos/2_bundle-gimp-uni_base.py:47-131]()
- [tools/lib_bundle.py:97-192]()
- [build/macos/Info.plist:1-70]()

---

## Packaging and Distribution

The final stage converts the `.app` bundle into a distributable `.dmg` file and applies Apple's security requirements. This is managed by `build/macos/dmg/3_dist-gimp-apple.sh`.

### DMG Creation and Styling
The script creates a temporary disk image using `hdiutil` and applies visual styling [build/macos/dmg/3_dist-gimp-apple.sh:86-94]().
*   **Background**: A custom background image is applied to the DMG window [build/macos/dmg/3_dist-gimp-apple.sh:111-116]().
*   **DS_Store**: A Python snippet uses the `ds_store` and `mac_alias` libraries to programmatically set icon positions and the background image alias within the DMG [build/macos/dmg/3_dist-gimp-apple.sh:139-181]().

### Code Signing and Notarization
To run on modern macOS versions, the bundle must be signed with a Developer ID certificate and notarized by Apple.
1.  **Entitlements**: GIMP uses `build/macos/dmg/gimp-hardening.entitlements` to request specific permissions, such as `com.apple.security.cs.disable-library-validation` (to allow loading third-party plugins) and `com.apple.security.cs.allow-jit` [build/macos/dmg/gimp-hardening.entitlements:1-22]().
2.  **Signing**: Every binary and library in the bundle is signed using `codesign`.
3.  **Notarization**: The final DMG is submitted to Apple's notary service via `xcrun notarytool`.

### Distribution Pipeline Logic
The following diagram maps the distribution script functions to the resulting artifacts.

**Distribution and Security Workflow**
```mermaid
graph LR
    subgraph "Script Logic (3_dist-gimp-apple.sh)"
        CONF_PLIST["conf_plist()"]
        GEN_DS["Python: ds_store logic"]
        SIGN_STEP["codesign --entitlements"]
    end

    subgraph "Resources"
        ENTITLEMENTS["gimp-hardening.entitlements"]
        BG_IMG["gimp-dmg.png"]
        INFO_PLIST["Info.plist"]
    end

    subgraph "Output Artifact"
        DMG[".dmg Installer"]
        APP_B["GIMP.app"]
    end

    INFO_PLIST -- "template for" --> CONF_PLIST
    CONF_PLIST -- "updates" --> APP_B
    
    BG_IMG -- "referenced by" --> GEN_DS
    GEN_DS -- "creates .DS_Store in" --> DMG
    
    ENTITLEMENTS -- "applied during" --> SIGN_STEP
    SIGN_STEP -- "seals" --> APP_B
    APP_B -- "packaged into" --> DMG
```

**Sources:**
- [build/macos/dmg/3_dist-gimp-apple.sh:86-181]()
- [build/macos/dmg/gimp-hardening.entitlements:1-22]()
- [build/macos/Info.plist:7-37]()

## Architecture Support
The build system supports universal distribution by detecting the host architecture via `uname -m` and naming the intermediate bundles accordingly (e.g., `gimp-arm64.app` or `gimp-x86_64.app`) [build/macos/dmg/3_dist-gimp-apple.sh:65-79](). During the DMG creation, the script identifies which architectures are available and can package them into a single or separate installers based on the `supported_archs` variable [build/macos/dmg/3_dist-gimp-apple.sh:71-77]().

**Sources:**
- [build/macos/dmg/3_dist-gimp-apple.sh:65-79]()
- [build/macos/1_build-deps-macports.sh:41-43]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/gimpcore.def
- app/widgets/gimpimagepropview.c
- app/widgets/gimpthumbbox.c
- libgimp/gimpprocview.c
- libgimpthumb/gimp-thumbnail-list.c
- libgimpthumb/gimpthumbnail.c
- libgimpthumb/gimpthumbnail.h
- libgimpwidgets/gimpbrowser.h
- libgimpwidgets/gimpcellrenderertoggle.c
- libgimpwidgets/gimpcellrenderertoggle.h
- libgimpwidgets/gimpchainbutton.c
- libgimpwidgets/gimpchainbutton.h
- libgimpwidgets/gimpcolorarea.h
- libgimpwidgets/gimpcolordisplaystack.c
- libgimpwidgets/gimpcolordisplaystack.h
- libgimpwidgets/gimpcontroller.c
- libgimpwidgets/gimpfileentry.c
- libgimpwidgets/gimpfileentry.h
- libgimpwidgets/gimplabelstringwidget.c
- libgimpwidgets/gimppatheditor.c
- libgimpwidgets/gimpunitstore.c
- po-libgimp/POTFILES.in
- po-libgimp/ca.po
- po-libgimp/ru.po
- po-plug-ins/ca.po
- po-plug-ins/ru.po
- po-python/ca.po
- po-python/ru.po
- po-script-fu/ca.po
- po-script-fu/ru.po
- po-tips/ca.po
- po-tips/ru.po
- po-windows-installer/ca.po
- po-windows-installer/ru.po
- po/POTFILES.in
- po/ca.po
- po/ru.po

</details>



## Overview

The internationalization (i18n) system in GIMP enables localization of the user interface and various program assets into multiple languages. This system is built upon the GNU `gettext` framework, allowing GIMP to be translated into dozens of languages by a global community of contributors. The architecture is modular, split across multiple translation domains to manage the core application, libraries, and various scripting engines independently.

For details on the specific domains and their management, see:
* [Core Translation System](#6.1)
* [Plugin Translation](#6.2)

## Translation Domain Structure

GIMP divides its internationalization into multiple translation domains. Each domain corresponds to a specific functional area or component, ensuring that translations for the core engine are separated from those for specialized plugins or installers.

```mermaid
graph TD
    subgraph "Natural Language Space (PO Domains)"
        domain_core["Domain: gimp30 (po/)"]
        domain_lib["Domain: libgimp30 (po-libgimp/)"]
        domain_plugins["Domain: gimp30-std-plugins (po-plug-ins/)"]
        domain_scriptfu["Domain: gimp30-script-fu (po-script-fu/)"]
        domain_python["Domain: gimp30-python (po-python/)"]
        domain_tips["Domain: gimp30-tips (po-tips/)"]
    end
    
    subgraph "Code Entity Space (Components)"
        comp_app["app/ (Core Application)"]
        comp_lib["libgimp/ (Libraries)"]
        comp_common["plug-ins/common/ (C Plugins)"]
        comp_sf["plug-ins/script-fu/ (Scheme)"]
        comp_py["plug-ins/python/ (Python)"]
    end
    
    domain_core -.->|translates| comp_app
    domain_lib -.->|translates| comp_lib
    domain_plugins -.->|translates| comp_common
    domain_scriptfu -.->|translates| comp_sf
    domain_python -.->|translates| comp_py
```

Sources: [po/ca.po:1-30](), [po-libgimp/ca.po:1-25](), [po-plug-ins/ca.po:1-28](), [po-script-fu/ca.po:1-24](), [po-python/ca.po:1-25]()

## Core and Library Localization

The core of GIMP's UI is localized through the `po/` directory, while the shared libraries used by both GIMP and its plugins are localized via `po-libgimp/`.

*   **Core UI (`po/`)**: Handles the main application menus, tool options, and core dialogs like the "About" dialog [app/about.h:23-40](). It uses `POTFILES.in` to track source files containing translatable strings [po/POTFILES.in:1-14]().
*   **LibGIMP (`po-libgimp/`)**: Localizes strings embedded in the GIMP libraries (e.g., `libgimpwidgets`, `libgimpconfig`). This includes standard button labels like "Browse..." [libgimp/gimpbrushchooser.c:30-32]() and common file export options [libgimp/gimpexportoptions.c:38-46]().

For details, see [Core Translation System](#6.1).

Sources: [po/POTFILES.in:1-20](), [po-libgimp/POTFILES.in:1-10](), [libgimp/gimpexportoptions.c:38-46]()

## Plugin and Script Localization

GIMP's extensibility requires a distributed translation model. Plugins and scripts maintain their own message catalogs to allow for independent development and third-party contributions.

*   **C/C++ Plugins (`po-plug-ins/`)**: Covers standard plugins located in `plug-ins/common/` and various extensions like `goat-exercises` [po-plug-ins/ca.po:29-60]().
*   **Script-Fu (`po-script-fu/`)**: Specifically localizes the Scheme-based scripting engine, its console, and the scripts themselves [po-script-fu/ca.po:25-50]().
*   **Python (`po-python/`)**: Handles strings for Python-based plugins like `foggify.py` or `colorxhtml.py` [po-python/ca.po:26-90]().

For details, see [Plugin Translation](#6.2).

Sources: [po-plug-ins/ca.po:29-60](), [po-script-fu/ca.po:25-50](), [po-python/ca.po:26-90]()

## Language Selection and Initialization

GIMP initializes its localization system during application startup, typically checking system environment variables or user preferences.

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Main as app/main.c
    participant Lang as app/language.c
    participant Gettext as GNU gettext
    
    Main->>Lang: gimp_language_init()
    Lang->>OS: Get LC_MESSAGES / LANG
    Note over Lang: Check System Language vs Preferences
    Lang->>Gettext: bindtextdomain("gimp30", locale_dir)
    Lang->>Gettext: textdomain("gimp30")
    Gettext-->>Main: Localization Ready
```

Sources: [app/language.c:11](), [po/ca.po:185-192]() (referencing "System Language" strings).

## Translation File Format (PO/MO)

GIMP uses standard `.po` files for human-readable translations and `.mo` files for machine-readable runtime lookups.

| Feature | Description | Example from Codebase |
| :--- | :--- | :--- |
| **Plural Forms** | Logic for handling singular/plural counts. | `"Plural-Forms: nplurals=2; plural=n != 1;"` [po/ca.po:27]() |
| **Context (msgctxt)** | Disambiguates identical strings in different contexts. | `msgctxt "undo-type"` [po/ca.po:1004-1108]() |
| **Metadata** | Tracks translators, dates, and bug report URLs. | `Report-Msgid-Bugs-To: https://gitlab.gnome.org/GNOME/gimp/issues` [po/ca.po:18]() |
| **C-Format** | Placeholders for variables injected at runtime. | `msgid "Procedure '%s' only works with one drawable."` [po-plug-ins/ca.po:59]() |

Sources: [po/ca.po:15-30](), [po-plug-ins/ca.po:58-60](), [po-libgimp/ca.po:15-28]()

---

# Page: Core Translation System

# Core Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/gimpcore.def
- app/widgets/gimpimagepropview.c
- app/widgets/gimpthumbbox.c
- libgimp/gimpprocview.c
- libgimpthumb/gimp-thumbnail-list.c
- libgimpthumb/gimpthumbnail.c
- libgimpthumb/gimpthumbnail.h
- libgimpwidgets/gimpbrowser.h
- libgimpwidgets/gimpcellrenderertoggle.c
- libgimpwidgets/gimpcellrenderertoggle.h
- libgimpwidgets/gimpchainbutton.c
- libgimpwidgets/gimpchainbutton.h
- libgimpwidgets/gimpcolorarea.h
- libgimpwidgets/gimpcolordisplaystack.c
- libgimpwidgets/gimpcolordisplaystack.h
- libgimpwidgets/gimpcontroller.c
- libgimpwidgets/gimpfileentry.c
- libgimpwidgets/gimpfileentry.h
- libgimpwidgets/gimplabelstringwidget.c
- libgimpwidgets/gimppatheditor.c
- libgimpwidgets/gimpunitstore.c
- po-libgimp/POTFILES.in
- po-libgimp/ca.po
- po-libgimp/ru.po
- po-plug-ins/ca.po
- po-plug-ins/ru.po
- po-python/ca.po
- po-python/ru.po
- po-script-fu/ca.po
- po-script-fu/ru.po
- po-tips/ca.po
- po-tips/ru.po
- po-windows-installer/ca.po
- po-windows-installer/ru.po
- po/POTFILES.in
- po/ca.po
- po/ru.po
- po/sl.po
- po/uk.po

</details>



## Purpose and Scope

This document describes the Core Translation System of GIMP, which handles the internationalization (i18n) and localization (l10n) of the application's user interface. It explains how translations are managed across multiple domains, the role of `POTFILES.in` in string extraction, and the integration of binary translation catalogs into the build and runtime systems.

## Overview of the Translation Architecture

GIMP uses the GNU gettext framework for translations. Translatable strings are organized into several domains based on the repository structure. The system bridges the gap between developers writing code with English strings (marked for extraction) and users requiring a localized interface.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        PO["PO Files (e.g., po/uk.po)"]
        POT["POT Templates"]
        Trans["Translators"]
    end

    subgraph "Code Entity Space"
        POTFILES["POTFILES.in"]
        Src["C/Python/Scheme Source"]
        Marked["_() / N_() / gettext()"]
        MS["msgid / msgstr"]
    end

    subgraph "Build System"
        Meson["Meson Build"]
        Msgfmt["msgfmt"]
        MO["MO Binary Catalogs"]
    end

    Src -->|"strings marked with"| Marked
    POTFILES -->|"tracks files with"| Marked
    Marked -->|"extracted to"| POT
    POT -->|"merged into"| PO
    Trans -->|"provides translations for"| MS
    PO -->|"compiled by"| Msgfmt
    Msgfmt -->|"produces"| MO
    Meson -->|"installs"| MO
```

Sources: [po/POTFILES.in:1-13](), [po/uk.po:8-22](), [po-plug-ins/ca.po:13-28]()

## Translation Domains

GIMP is divided into several translation domains. This modularity allows libraries like `libgimp` to be translated independently of the main application or specific scripting extensions.

| Domain | Directory | Description | Key Source Files |
| :--- | :--- | :--- | :--- |
| **gimp** | `po/` | Core application UI, actions, and dialogs. | [po/POTFILES.in:1-14]() |
| **libgimp** | `po-libgimp/` | Strings used in the GIMP libraries and standard widgets. | [po-libgimp/POTFILES.in:1-25]() |
| **gimp-plug-ins** | `po-plug-ins/` | Strings for C-based plugins. | [po-plug-ins/ca.po:2-3]() |
| **gimp-python** | `po-python/` | Strings for Python-based plugins and the Python console. | [po-python/ca.po:2-3]() |
| **gimp-script-fu** | `po-script-fu/` | Strings for the Script-Fu interpreter and Scheme scripts. | [po-script-fu/ca.po:2-3]() |
| **gimp-tips** | `po-tips/` | Startup tips shown in the "Tip of the Day" dialog. | (Implicit in repository structure) |

Sources: [po/POTFILES.in:1-250](), [po-libgimp/POTFILES.in:1-89](), [po-plug-ins/ca.po:1-12](), [po-python/ca.po:1-11](), [po-script-fu/ca.po:1-10]()

## String Extraction and `POTFILES.in`

The extraction process relies on `POTFILES.in` files located in each translation directory. These files list every source file that contains translatable strings.

### Maintenance of `POTFILES.in`
When a developer adds a new source file containing strings wrapped in `_()`, the file path must be added to the relevant `POTFILES.in`. 
- **Core App**: [po/POTFILES.in:1-13]() tracks files like `app/main.c`, `app/sanity.c`, and various action handlers in `app/actions/`.
- **Libraries**: [po-libgimp/POTFILES.in:1-89]() tracks files in `libgimp/`, `libgimpwidgets/`, and modules like `modules/display-filter-aces-rrt.c`.

### Metadata Extraction
The system also extracts strings from non-code files, such as:
- **Desktop Integration**: `desktop/gimp.desktop.in.in` [po/POTFILES.in:5]()
- **AppData**: `desktop/org.gimp.GIMP.appdata.xml.in.in` [po/POTFILES.in:4]()

Sources: [po/POTFILES.in:1-14](), [po-libgimp/POTFILES.in:1-25]()

## Implementation Details

### Runtime Translation Lookup
The core uses `app/language.c` to initialize the gettext environment and handle user-selected locales. 

```mermaid
sequenceDiagram
    participant App as app/main.c
    participant Lang as app/language.c
    participant GT as Gettext (Libc)
    participant MO as .mo Binary File

    App->>Lang: gimp_language_init()
    Lang->>GT: setlocale(LC_ALL, "")
    Lang->>GT: bindtextdomain("gimp", locale_dir)
    Lang->>GT: textdomain("gimp")
    Note over App, MO: When a widget is created:
    App->>GT: _("GNU Image Manipulation Program")
    GT->>MO: Search for msgid hash
    MO-->>GT: Return "Програма GNU для маніпулювання зображеннями"
    GT-->>App: Translated string
```

Sources: [app/language.c:11]() (referenced via [po/POTFILES.in:11]()), [po/uk.po:28-31]()

### Plural Forms and Context
GIMP utilizes advanced gettext features to handle complex linguistic requirements:
- **Plural Forms**: Defined in the PO header (e.g., Ukrainian has 4 forms [po/uk.po:20-21](), while Catalan has 2 [po/ca.po:27]()).
- **Context (msgctxt)**: Used to disambiguate identical English strings that require different translations based on context (e.g., "Remove %d Channels" in an undo context [po/ca.po:15-27]()).

### Libgimp Integration
Plugins and the core both link against `libgimp`, which has its own domain. This ensures that standard dialogs (like the Export dialog) have consistent translations regardless of which plugin invokes them.
- **Export Options**: Strings like "Merge Visible Layers" or "Flatten Image" are managed in the `libgimp` domain [po-libgimp/ca.po:43-67]().
- **Standard Widgets**: Choosers for brushes and patterns use the `libgimp` domain for buttons like "_Browse..." [po-libgimp/ca.po:30-32]().

Sources: [po-libgimp/ca.po:30-96](), [po/uk.po:20-21](), [po/ca.po:27]()

## Build System Integration

GIMP uses the Meson build system to manage the translation pipeline:
1. **Extraction**: Meson runs `xgettext` on files listed in `POTFILES.in` to generate `.pot` templates.
2. **Merging**: `msgmerge` updates existing `.po` files with new strings from the templates.
3. **Compilation**: `msgfmt` converts `.po` files into binary `.mo` files.
4. **Installation**: `.mo` files are installed to `$PREFIX/share/locale/$LANG/LC_MESSAGES/`.

Sources: [po/uk.po:10-22](), [po-libgimp/ru.po:11-23]()

---

# Page: Plugin Translation

# Plugin Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plug-ins/file-cin/cineon-lib.c
- plug-ins/file-cin/cineon-lib.h
- plug-ins/file-cin/dpx-lib.c
- plug-ins/file-cin/dpx-lib.h
- plug-ins/file-cin/file-cin.c
- plug-ins/file-cin/meson.build
- plug-ins/meson.build
- po-libgimp/ca.po
- po-plug-ins/POTFILES.in
- po-plug-ins/ca.po
- po-plug-ins/sl.po
- po-plug-ins/uk.po
- po-python/ca.po
- po-script-fu/ca.po
- po-tips/ca.po
- po-windows-installer/ca.po
- po/ca.po

</details>



This document explains GIMP's plugin translation system, which enables localization of plugin user interfaces and messages across multiple domains including standard plugins, Script-Fu, Python extensions, and the Windows installer.

## Overview

The GIMP plugin translation system allows plugins to have their user interfaces and messages translated into multiple languages. This is separate from but complementary to the core GIMP translation system. Plugins can be written in multiple programming languages (C, Python, JavaScript, Lua, Vala, etc.), but they all use a common translation infrastructure to ensure consistent localization.

```mermaid
flowchart TD
    subgraph "Translation Domains"
        POPlugins["po-plug-ins/ (C/Vala/JS)"]
        POScriptFu["po-script-fu/ (Scheme)"]
        POPython["po-python/ (Python)"]
        POWin["po-windows-installer/"]
        POLibGimp["po-libgimp/ (API Strings)"]
    end
    
    subgraph "Build System (Meson)"
        POTFiles["POTFILES.in"]
        Extract["String Extraction"]
    end
    
    subgraph "Runtime Localization"
        MOFiles["Compiled .mo files"]
        Gettext["GNU gettext / bindtextdomain()"]
        LocalizedUI["Localized Plugin UI"]
    end
    
    POPlugins --> Extract
    POScriptFu --> Extract
    POPython --> Extract
    POWin --> Extract
    
    Extract --> POTFiles
    POTFiles --> MOFiles
    MOFiles --> Gettext
    Gettext --> LocalizedUI
```

Sources: [po-plug-ins/POTFILES.in:1-10](), [plug-ins/meson.build:1-41](), [po-plug-ins/sl.po:1-25]()

## Translation Domains

GIMP divides plugin translations into specific domains to manage the variety of extension types:

| Domain | Directory | Purpose |
| :--- | :--- | :--- |
| **Plug-ins** | `po-plug-ins/` | Translations for standard C, Vala, JS, and Lua plugins. |
| **Script-Fu** | `po-script-fu/` | Translations for the TinyScheme interpreter and Scheme scripts. |
| **Python** | `po-python/` | Translations for Python-based plugins (e.g., Foggify, Gradients). |
| **LibGimp** | `po-libgimp/` | Strings used by the plugin library (e.g., export dialogs). |
| **Installer** | `po-windows-installer/` | Localization for the Inno Setup Windows installer. |

Sources: [po-plug-ins/sl.po:1-20](), [po-script-fu/ca.po:25-50](), [po-python/ca.po:80-100](), [po-libgimp/ca.po:38-70](), [po-windows-installer/ca.po:112-140]()

## Translation File Structure

### POTFILES.in
The `po-plug-ins/POTFILES.in` file is a manifest used by the build system to identify which source files contain translatable strings. It includes paths to C files, JavaScript files, and even UI definition files.

Example entries:
- `extensions/goat-exercises/goat-exercise-c.c` [po-plug-ins/POTFILES.in:4]()
- `plug-ins/common/file-heif.c` [po-plug-ins/POTFILES.in:42]()
- `plug-ins/gfig/gfig-menu.ui` [po-plug-ins/POTFILES.in:155]()

### PO Files
PO (Portable Object) files contain the actual translations. Each language has its own file (e.g., `sl.po` for Slovenian, `uk.po` for Ukrainian).

A PO file consists of entries containing:
- `msgid`: The original untranslated string in English.
- `msgstr`: The translated string for the target language.

Example from the Slovenian (sl) translation file:
```po
#: extensions/goat-exercises/goat-exercise-c.c:113
msgid "Plug-In Example in _C"
msgstr "Primer vstavka v _C"
```
Sources: [po-plug-ins/sl.po:27-29](), [po-plug-ins/POTFILES.in:1-10]()

## Implementation by Language

### C and Vala Plugins
Standard C plugins initialize translation using `gimp_plugin_set_i18n`. This typically sets up the `GETTEXT_PACKAGE` and calls `bindtextdomain`.

Example from `file-cin.c`:
- Defines `PLUG_IN_BINARY` as "file-cin" [plug-ins/file-cin/file-cin.c:41]()
- Uses `DEFINE_STD_SET_I18N` to automate translation setup [plug-ins/file-cin/file-cin.c:94]()
- Calls `_("Kodak Cineon")` to mark strings for extraction [plug-ins/file-cin/file-cin.c:136]()

### Python Plugins
Python plugins use the `gettext` module. Strings are marked with `_()`.

Example from `foggify.py`:
- `msgid "Add a layer of fog"` [po-python/ca.po:80-81]()
- `msgid "_Fog color"` [po-python/ca.po:105-106]()

### Script-Fu (Scheme)
Script-Fu translations are handled by the Script-Fu core. The strings are extracted from the `.scm` files and the C-based interpreter wrappers.

Example from `script-fu.c`:
- `msgid "Script-Fu _Console"` [po-script-fu/ca.po:25-27]()
- `msgid "Interactive console for Script-Fu development"` [po-script-fu/ca.po:29-31]()

Sources: [plug-ins/file-cin/file-cin.c:91-105](), [po-python/ca.po:80-120](), [po-script-fu/ca.po:25-45]()

## Translation Workflow and Data Flow

```mermaid
sequenceDiagram
    participant Code as "Source Code (.c, .py, .js)"
    participant XGettext as "xgettext (Extraction)"
    participant PO as "PO File (sl.po, ca.po)"
    participant MO as "MO File (Binary)"
    participant Runtime as "GIMP Runtime"

    Code->>XGettext: Marked with _("string")
    XGettext->>PO: Generate/Update msgid
    PO->>PO: Translator adds msgstr
    PO->>MO: Meson/msgfmt compiles
    Runtime->>MO: bindtextdomain() / dgettext()
    MO->>Runtime: Returns translated string
```

Sources: [po-plug-ins/sl.po:1-25](), [plug-ins/meson.build:105-112](), [plug-ins/file-cin/file-cin.c:135-140]()

## Special Translation Considerations

### Format Specifiers
When strings contain format specifiers (e.g., `%s`), they must be preserved across translations. PO files use flags like `c-format` or `python-format` to validate this.

Example from `sl.po`:
```po
#, c-format, python-format, lua-format
msgid ""
"This plug-in is an exercise in '%s' to demo plug-in creation.\n"
"Check out the last version of the source code online by clicking the "
"\"Source\" button."
msgstr ""
"Ta vstavek je vaja v »%s« za demonstracijo izdelave vstavkov.\n"
"Prevzemite zadnjo različico izvorne kode s spleta s klikom gumba »Izvorna "
"koda«."
```
Sources: [po-plug-ins/sl.po:116-128]()

### Keyboard Accelerators
GIMP uses the underscore (`_`) to denote keyboard mnemonics. Translators position these based on their language's conventions.
- English: `_Cancel` [po-plug-ins/sl.po:97]()
- Slovenian: `Pre_kliči` [po-plug-ins/sl.po:98]()
- Ukrainian: `_Скасувати` [po-plug-ins/uk.po:95]()

### Plural Forms
Plural logic is defined in the PO header. For example, Slovenian has 4 plural forms:
`Plural-Forms: nplurals=4; plural=(n%100==1 ? 1 : n%100==2 ? 2 : n%100==3 || n%100==4 ? 3 : 0);`
Sources: [po-plug-ins/sl.po:21-22]()

## Integration with libgimp
The `po-libgimp` domain handles strings that appear in standard dialogs provided by the GIMP library, such as the `GimpExportProcedure` dialogs.

Commonly translated library strings:
- `msgid "%s plug-in can't handle layers"` [po-libgimp/ca.po:40-41]()
- `msgid "Merge Visible Layers"` [po-libgimp/ca.po:45]()
- `msgid "Save _Exif"` [po-libgimp/ca.po:186-187]()

Sources: [po-libgimp/ca.po:38-50](), [po-libgimp/ca.po:185-200]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- INSTALL.in
- NEWS
- NEWS.pre-3-0
- NEWS.pre-3-2
- NEWS.pre-3-4
- README.i18n
- app-tools/meson.build
- app/actions/window-commands.c
- app/core/gimpdrawablefilter.c
- app/core/gimpdrawablefilter.h
- app/core/gimpimage-private.h
- app/core/gimpimage-quick-mask.c
- app/core/gimpimage.c
- app/core/gimpimage.h
- app/core/gimpitem-exclusive.c
- app/dialogs/stroke-dialog.c
- app/meson.build
- app/operations/gimpoperationborder.c
- app/operations/gimpoperationshrink.c
- app/pdb/drawable-filter-cmds.c
- app/pdb/internal-procs.c
- app/plug-in/plug-in-rc.c
- app/sanity.c
- app/tests/meson.build
- app/tests/test-save-and-export.py
- app/tools/gimpfiltertool.c
- app/widgets/gimpimageview.c
- app/widgets/gimpimageview.h
- app/widgets/gimplanguagestore.c
- app/widgets/gimppivotselector.c
- app/widgets/gimpstrokeeditor.c
- app/xcf/xcf-load.c
- app/xcf/xcf-load.h
- app/xcf/xcf-private.h
- app/xcf/xcf-save.c
- app/xcf/xcf.c
- build/linux/appimage/3_dist-gimp-goappimage.sh
- build/linux/appimage/AppRun
- build/linux/flatpak/1_build-deps-flatpakbuilder.sh
- build/linux/flatpak/2_build-gimp-flatpakbuilder.sh
- build/linux/flatpak/3_dist-gimp-flatpakbuilder.sh
- build/linux/flatpak/README.md
- build/linux/flatpak/org.gimp.GIMP-nightly.json
- build/linux/snap/1_build-deps-snapcraft.sh
- build/linux/snap/2_build-gimp-snapcraft.sh
- build/linux/snap/3_dist-gimp-snapcraft.sh
- build/linux/snap/README.md
- build/linux/snap/snapcraft.yaml
- build/windows/1_build-deps-msys2.ps1
- build/windows/2_build-gimp-msys2.ps1
- build/windows/2_bundle-gimp-uni_base.py
- build/windows/all-deps-uni.txt
- build/windows/installer/3_dist-gimp-inno.ps1
- build/windows/patches/0001-Disable-poppler-which-requires-C-23.patch
- build/windows/patches/0001-Disable-some-things-due-to-lack-of-packages.patch
- build/windows/store/3_dist-gimp-winsdk.ps1
- build/windows/store/README.md
- desktop/org.gimp.GIMP.appdata.xml.in.in
- devel-docs/README.md
- docs/meson.build
- libgimp/gimp.def
- libgimp/gimp.h
- libgimp/gimpdrawablefilter.c
- libgimp/gimpdrawablefilter.h
- libgimp/gimpdrawablefilter_pdb.c
- libgimp/gimpdrawablefilter_pdb.h
- libgimp/gimpgpparams-body.c
- libgimp/gimpparamspecs-desc.c
- libgimp/gimpprocedure-params.h
- libgimp/meson.build
- libgimpbase/gimpbase.def
- libgimpbase/gimpchoice.c
- libgimpbase/gimpchoice.h
- libgimpbase/gimpparamspecs.c
- libgimpbase/gimpparamspecs.h
- libgimpbase/gimpprotocol.c
- libgimpbase/gimpprotocol.h
- libgimpconfig/gimpconfig-params.c
- libgimpwidgets/gimpspinscale.c
- libgimpwidgets/gimpspinscale.h
- meson.build
- meson_options.txt
- pdb/app.pl
- pdb/groups/drawable_filter.pdb
- pdb/pdb.pl
- plug-ins/script-fu/interpreter/meson.build
- plug-ins/script-fu/libscriptfu/scheme-marshal-return.c
- plug-ins/script-fu/libscriptfu/scheme-marshal-return.h
- plug-ins/script-fu/libscriptfu/scheme-marshal.c
- plug-ins/script-fu/libscriptfu/scheme-marshal.h
- plug-ins/script-fu/libscriptfu/scheme-wrapper.c
- plug-ins/script-fu/libscriptfu/scheme-wrapper.h
- plug-ins/script-fu/libscriptfu/tinyscheme/meson.build
- plug-ins/script-fu/libscriptfu/tinyscheme/opdefines.h
- plug-ins/script-fu/libscriptfu/tinyscheme/scheme-private.h
- plug-ins/script-fu/libscriptfu/tinyscheme/scheme.c
- plug-ins/script-fu/libscriptfu/tinyscheme/scheme.h
- plug-ins/script-fu/libscriptfu/tinyscheme/string-port.c
- plug-ins/script-fu/libscriptfu/tinyscheme/string-port.h
- plug-ins/script-fu/server/meson.build
- plug-ins/script-fu/test/tests/TS/file-port.scm
- themes/Default/common-dark.css
- themes/Default/common-light.css
- themes/Default/common.css
- themes/Default/gimp-dark.css
- themes/Default/meson.build
- themes/System/gimp.css
- tools/defcheck.py
- tools/gen-languages.c
- tools/man2md.py
- tools/meson.build

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the GIMP repository. It serves as a technical reference for onboarding engineers to understand how abstract concepts map to specific C classes and system implementations.

## Core Domain Concepts

### XCF (eXperimental Computing Facility)
The native, lossless file format for GIMP. It stores all image data including layers, channels, paths, parasites, and non-destructive filter stacks.
*   **Implementation**: Handled by the `app/xcf/` subsystem.
*   **Key Functions**: `xcf_load_image()` in [app/xcf/xcf-load.c:164-195]() and `xcf_save_image()` in [app/xcf/xcf-save.c]().
*   **Data Flow**: The loader reads properties (e.g., `PROP_COMPRESSION`, `PROP_RESOLUTION`) and constructs `GimpImage` components.

### PDB (Procedure Database)
The central registry for all GIMP functionality. It allows the core, plugins, and scripts to discover and call procedures via a unified API.
*   **Implementation**: `GimpPDB` class and the `pdbgen` tool.
*   **Internal Registration**: Core procedures are registered in [app/pdb/internal-procs.c]().
*   **Cmds**: Auto-generated command wrappers for specific subsystems (e.g., [app/pdb/drawable-filter-cmds.c]()).

### Parasite
Arbitrary pieces of data that can be attached to a `GimpImage`, `GimpLayer`, or the GIMP core itself. They are used by plugins to persist metadata that GIMP doesn't natively understand.
*   **Structure**: Defined in `libgimpbase/gimpparasite.h`.
*   **Persistence**: Loaded/Saved during XCF operations via `xcf_load_prop` [app/xcf/xcf-load.c:193-195]().

### Drawable
An abstract base class for anything that can be drawn upon (Layers, Channels, Masks).
*   **Class**: `GimpDrawable`.
*   **Filters**: Modern GIMP uses `GimpDrawableFilter` to apply non-destructive GEGL operations to drawables [app/core/gimpdrawablefilter.c]().

---

## Codebase Entities & Abbreviations

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **Babl** | `babl` | A pixel format conversion library used for color space management. |
| **GEGL** | `gegl` | The "Generic Graphics Library" graph-based image processing engine powering GIMP's core. |
| **GimpImage** | `GimpImage` | The top-level object representing an open document [app/core/gimpimage.c:1-50](). |
| **GimpDisplay** | `GimpDisplayShell` | The UI component responsible for rendering the canvas [themes/Default/common.css:102-104](). |
| **Script-Fu** | `scheme-wrapper.c` | The Scheme-based scripting engine [plug-ins/script-fu/libscriptfu/scheme-wrapper.c](). |
| **Tattoo** | `GimpTattoo` | A unique, permanent serial number assigned to items (layers, paths) to track them across sessions [app/xcf/xcf-load.c:134-135](). |

---

## System Architecture Diagrams

### From Natural Language to Code: Image Loading
This diagram maps the high-level "Open File" action to the specific code entities responsible for XCF parsing.

**XCF Loading Sequence**
```mermaid
sequenceDiagram
    participant U as User/UI
    participant L as xcf-load.c
    participant R as xcf-read.c
    participant I as GimpImage
    participant GE as GEGL

    U->>L: xcf_load_image()
    L->>R: xcf_read_int32()
    Note over R: Reads "gimp xcf" magic
    L->>L: xcf_load_image_props()
    L->>I: gimp_image_new()
    L->>L: xcf_load_layer_props()
    L->>GE: gegl_node_new_child(operation="gimp:layer")
    L->>I: gimp_image_add_layer()
```
**Sources**: [app/xcf/xcf-load.c:164-195](), [app/core/gimpimage.c:1-50]()

### From Natural Language to Code: Build & Distribution
This diagram maps the various distribution formats to their respective configuration and CI triggers.

**Distribution Pipeline Mapping**
```mermaid
graph TD
    subgraph "CI Pipeline (.gitlab-ci.yml)"
        A["GIMP_CI_APPIMAGE"] --> B["3_dist-gimp-goappimage.sh"]
        C["GIMP_CI_FLATPAK"] --> D["org.gimp.GIMP-nightly.json"]
        E["GIMP_CI_WIN_INSTALLER"] --> F["3_dist-gimp-inno.ps1"]
        G["GIMP_CI_MS_STORE"] --> H["3_dist-gimp-winsdk.ps1"]
    end

    subgraph "Build Definitions"
        B --> B1["AppDir-HOST_ARCH/usr"]
        D --> D1["flatpak-builder"]
        F --> F1["Inno Setup (iscc.exe)"]
        H --> H1["AppxManifest.xml"]
    end
```
**Sources**: [.gitlab-ci.yml:1-25](), [build/linux/appimage/3_dist-gimp-goappimage.sh:100-110](), [build/windows/installer/3_dist-gimp-inno.ps1:51-53](), [build/windows/store/3_dist-gimp-winsdk.ps1:115-125]()

---

## Build System Terms

### Relocatable Bundle
A build configuration where GIMP does not depend on hardcoded prefix paths (like `/usr/bin`). This is mandatory for AppImage and Windows installers.
*   **Meson Option**: `-Drelocatable-bundle=yes` [build/linux/snap/snapcraft.yaml:179]().
*   **Detection**: Checked during bundling via `meson-log.txt` [build/linux/appimage/3_dist-gimp-goappimage.sh:135-137]().

### API vs. Binary Age
GIMP uses Libtool-style versioning to manage compatibility.
*   **GIMP_INTERFACE_AGE**: Incremented for every release. Reset to 0 when API changes.
*   **GIMP_BINARY_AGE**: Calculated as `100 * minor + micro` [meson.build:70-73]().

### Sanity Checks
Code executed at startup to ensure the environment (GLib version, color management, etc.) is valid.
*   **File**: [app/sanity.c]().

---

## UI and Theming Terms

### GimpSpinScale
A custom widget combining a numeric entry with a horizontal scale, used extensively for tool options (e.g., Opacity, Size).
*   **Implementation**: [libgimpwidgets/gimpspinscale.c]().

### CSS Variables
GIMP's theme system uses GtkCSS with custom variables defined in `gimp.css`.
*   **@bg-color**: Standard widget background [themes/Default/common.css:32-34]().
*   **@extreme-bg-color**: Used for canvas or list views [themes/Default/common.css:37-40]().
*   **@fg-color**: Standard text color [themes/Default/common.css:20-25]().

**Sources**:
- [.gitlab-ci.yml:1-110]()
- [meson.build:1-100]()
- [app/xcf/xcf-load.c:1-200]()
- [build/linux/appimage/3_dist-gimp-goappimage.sh:130-150]()
- [themes/Default/common.css:1-150]()
- [build/windows/store/3_dist-gimp-winsdk.ps1:1-130]()