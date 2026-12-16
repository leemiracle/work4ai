<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · page 2 Core Architecture · fetched 2026-11-12 -->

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

