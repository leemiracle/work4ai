<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 6 Painting System · fetched 2026-11-12 -->

# Painting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



The Painting System manages paint operations, brush presets, and painting resources in Krita. It provides the infrastructure for selecting, configuring, and executing painting strokes with various brush engines. This system creates immutable snapshots of painting resources at stroke start to ensure consistency throughout stroke execution, regardless of user settings changes during painting.

For resource management details (storage, database, UI models), see [Resource Management](#5). For canvas rendering, see [Canvas and Rendering](#3). For tool integration, see [Tool System](#4.1).

## Architecture Overview

The Painting System consists of three primary layers: resource metadata (presets/settings), resource snapshotting, and UI configuration.

```mermaid
graph TB
    subgraph "UI Layer"
        PAINTOPBOX["KisPaintopBox<br/>Main configuration widget"]
        EDITOR["KisPaintOpPresetsEditor<br/>Preset editor"]
        PREVIEW["KisPresetLivePreviewView<br/>Stroke preview"]
        SLIDERS["Sliders/Controls<br/>Opacity, Flow, Size, etc."]
    end
    
    subgraph "Preset & Settings Layer"
        PRESET["KisPaintOpPreset<br/>Serialized preset metadata"]
        SETTINGS["KisPaintOpSettings<br/>Paint op configuration"]
        UPDATEPROXY["KisPaintOpPresetUpdateProxy<br/>Change notifications"]
        MASKING["Masking Preset<br/>Secondary brush"]
    end
    
    subgraph "Resource Interfaces"
        RESINT["KisResourcesInterface<br/>Linked resources (brushes, patterns)"]
        CANVASRES["KoCanvasResourcesInterface<br/>Canvas resources (fg/bg color)"]
        CACHE["KoResourceCacheInterface<br/>Preset caches"]
    end
    
    subgraph "Snapshot Layer"
        SNAPSHOT["KisResourcesSnapshot<br/>Immutable stroke resources"]
        PAINTER["KisPainter<br/>Configured for stroke"]
    end
    
    subgraph "Provider Layer"
        RESPROV["KisCanvasResourceProvider<br/>Current canvas state"]
        PRESETSHADOW["KisPresetShadowUpdater<br/>Cache invalidation"]
    end
    
    PAINTOPBOX --> PRESET
    PAINTOPBOX --> SLIDERS
    EDITOR --> PRESET
    EDITOR --> SETTINGS
    PREVIEW --> SNAPSHOT
    
    PRESET --> SETTINGS
    PRESET --> UPDATEPROXY
    PRESET --> MASKING
    
    SETTINGS --> RESINT
    SETTINGS --> CANVASRES
    SETTINGS --> CACHE
    
    RESPROV --> SNAPSHOT
    RESPROV --> PRESETSHADOW
    PRESET --> SNAPSHOT
    
    SNAPSHOT --> PAINTER
    
    UPDATEPROXY -.notifies.-> PAINTOPBOX
    UPDATEPROXY -.notifies.-> EDITOR
    PRESETSHADOW -.invalidates.-> CACHE
```

**Sources**: [libs/ui/kis_paintop_box.cc:84-100](), [libs/image/brushengine/kis_paintop_preset.cpp:39-100](), [libs/ui/tool/kis_resources_snapshot.cpp:66-100](), [libs/ui/kis_canvas_resource_provider.cpp:37-100]()

## Paint Operations and Presets

`KisPaintOpPreset` is the primary resource for brush configurations. It is a serialized representation that stores metadata and property XML rather than live C++ objects. Presets are stored as PNG files with embedded XML metadata, where the PNG image serves as the preset thumbnail.

For details, see [Paint Operations and Presets](#6.1).

```mermaid
graph LR
    subgraph "Code Entity Space"
        PRESET_CLASS["KisPaintOpPreset"]
        KPP_FILE["*.kpp (PNG + XML)"]
        PROP_CONF["KisPropertiesConfiguration"]
    end

    subgraph "System Names"
        PRESET_SYS["Brush Preset"]
        METADATA_SYS["Preset Metadata"]
        THUMBNAIL_SYS["Preset Icon"]
    end

    PRESET_SYS --- PRESET_CLASS
    METADATA_SYS --- PROP_CONF
    THUMBNAIL_SYS --- KPP_FILE
    PRESET_CLASS --- KPP_FILE
```

**Sources**: [libs/image/brushengine/kis_paintop_preset.h:26-224](), [libs/image/brushengine/kis_paintop_preset.cpp:168-256]()

## Brush Settings and Configuration

`KisPaintOpSettings` manages the specific properties of a brush engine. This includes standard properties like size and opacity, as well as dynamic sensors (pressure, tilt, speed) managed via `KisCurveOption`. The `KisPaintopBox` provides the primary UI for these settings, including the toolbar sliders and the brush editor popup.

For details, see [Brush Settings and Configuration](#6.2).

```mermaid
graph TB
    subgraph "Brush Config UI"
        PB["KisPaintopBox"]
        SLIDER["KisDoubleSliderSpinBox"]
        CURVE["KisCurveOption"]
    end

    subgraph "Logic & State"
        SET["KisPaintOpSettings"]
        DEV_MAP["m_tabletToolMap"]
        ERASE_MODE["m_eraseModeButton"]
    end

    PB --> SLIDER
    PB --> DEV_MAP
    SET --> CURVE
    DEV_MAP --> SET
```

**Sources**: [libs/image/brushengine/kis_paintop_settings.h:68-236](), [libs/ui/kis_paintop_box.cc:84-582]()

## Colors and Palettes

Color management within the painting workflow is handled by `KoColorSet` (palettes) and the `KisCanvasResourceProvider`. The system supports swatch groups, palette editing via `KisPaletteEditor`, and asynchronous color sampling to ensure the UI remains responsive during complex color picks.

For details, see [Colors and Palettes](#6.3).

**Sources**: [libs/resources/KoCanvasResourcesIds.h:9-104](), [libs/ui/kis_canvas_resource_provider.cpp:37-527]()

## Brush Engine Internals

The core of the painting pipeline is the `KisPaintOp` base class and its various implementations (pixel, smudge, spray, etc.). This layer handles the low-level generation of "dabs" on the canvas, utilizing `KisDabCache` for performance and SIMD-optimized mask applicators for high-speed rendering. The pipeline flows from user input through `KisToolFreehand` to `KisPainter`.

For details, see [Brush Engine Internals](#6.4).

```mermaid
graph LR
    subgraph "Input Processing"
        TF["KisToolFreehand"]
        FSI["KisFreehandStrokeInfo"]
    end

    subgraph "Engine Execution"
        KP["KisPainter"]
        KPO["KisPaintOp"]
        DC["KisDabCache"]
    end

    subgraph "Data Storage"
        TDM["KisTiledDataManager"]
    end

    TF --> FSI
    FSI --> KP
    KP --> KPO
    KPO --> DC
    KPO --> TDM
```

**Sources**: [libs/image/brushengine/kis_paintop.h:30-150](), [libs/ui/tool/kis_tool_freehand.cpp:40-200]()

## Resource Snapshotting

`KisResourcesSnapshot` captures an immutable snapshot of all resources needed for a stroke at its commencement. This prevents mid-stroke changes (like a user changing the foreground color via a shortcut) from affecting the consistency of the current stroke.

Key characteristics:
- Captures Foreground/Background colors, Patterns, and Gradients.
- Deep clones the `KisPaintOpPreset` with its own resource and cache interfaces.
- Bakes dynamic gradients into static color stops for the duration of the stroke.

**Sources**: [libs/ui/tool/kis_resources_snapshot.cpp:66-160](), [libs/image/brushengine/kis_paintop_preset.cpp:510-537]()

---

