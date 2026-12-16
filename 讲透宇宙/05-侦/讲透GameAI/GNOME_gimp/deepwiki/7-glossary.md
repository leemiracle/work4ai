<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · page 7 Glossary · fetched 2026-11-12 -->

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