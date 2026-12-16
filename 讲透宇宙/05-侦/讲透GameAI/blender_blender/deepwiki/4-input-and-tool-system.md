<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 4 Input and Tool System · fetched 2026-11-12 -->

# Input and Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/icons_svg/download_done.svg
- release/datafiles/icons_svg/import_export.svg
- scripts/presets/keyconfig/keymap_data/blender_default.py
- scripts/presets/keyconfig/keymap_data/industry_compatible_data.py
- scripts/startup/bl_ui/space_toolsystem_toolbar.py
- source/blender/blenkernel/BKE_preview_image.hh
- source/blender/blenkernel/BKE_wm_runtime.hh
- source/blender/blenkernel/intern/light.cc
- source/blender/blenkernel/intern/multires_reshape_subdivide.cc
- source/blender/blenkernel/intern/preview_image.cc
- source/blender/blenkernel/intern/texture.cc
- source/blender/blenkernel/intern/wm_runtime.cc
- source/blender/blenkernel/intern/world.cc
- source/blender/editors/curve/CMakeLists.txt
- source/blender/editors/datafiles/CMakeLists.txt
- source/blender/editors/include/ED_render.hh
- source/blender/editors/include/ED_undo.hh
- source/blender/editors/include/UI_icons.hh
- source/blender/editors/interface/eyedroppers/eyedropper_colorband.cc
- source/blender/editors/interface/interface_icons.cc
- source/blender/editors/render/render_preview.cc
- source/blender/editors/screen/CMakeLists.txt
- source/blender/editors/screen/screen_draw.cc
- source/blender/editors/space_node/node_shader_preview.cc
- source/blender/editors/space_sequencer/sequencer_ops.cc
- source/blender/editors/undo/CMakeLists.txt
- source/blender/editors/undo/ed_undo.cc
- source/blender/editors/undo/memfile_undo.cc
- source/blender/imbuf/intern/thumbs_blend.cc
- source/blender/makesdna/DNA_meshdata_types.h
- source/blender/makesdna/DNA_windowmanager_types.h

</details>



## Purpose and Scope

This page provides an architectural overview of Blender's Input and Tool System. This subsystem is responsible for translating low-level platform input events into structured user actions, managing active tools across different editors, and driving the brush data structures and asset workflows used in painting, sculpting, and modeling.

For deep technical details on keymap binding creation, default configurations, and template-based generators, see [Keymap Configuration](#4.1). For details on tool system integration, brush metadata, icons, and asset shelf management, see [Tool and Brush Management](#4.2).

---

## System Architecture

The Input and Tool System bridges user input to domain-specific operations through three main subsystems: the GHOST event layer, the Python-driven keymap configuration layer, and the C++ tool/brush management layer.

Title: Input and Tool System Architecture
```mermaid
graph TD
    subgraph "Input Layer"
        KeyPress["User Input Event<br/>(LEFTMOUSE, G, etc)"]
        GHOST["GHOST Input System"]
    end
    
    subgraph "Keymap Layer"
        Params["Params Configuration<br/>(scripts/presets/keyconfig/keymap_data/blender_default.py)"]
        KeymapGen["generate_keymaps()"]
        KeymapData["Keymap Items<br/>(type, value, properties)"]
    end
    
    subgraph "Tool Layer"
        ToolDef["ToolDef<br/>(scripts/startup/bl_ui/space_toolsystem_toolbar.py)"]
        ToolActive["ToolSelectPanelHelper<br/>(Active Tool State)"]
        ToolKeymap["Tool-Specific Keymap"]
    end
    
    subgraph "Brush Layer"
        BrushData["Brush DNA<br/>(DNA_brush_types.h)"]
        BrushAsset["BrushAssetShelf<br/>(bl_ui/properties_paint_common.py)"]
        PaintSettings["UnifiedPaintPanel<br/>(Paint Settings)"]
    end
    
    subgraph "Execution Layer"
        Operator["WM Operator<br/>(wm.tool_set_by_id, etc)"]
        BrushOp["Brush Operations<br/>(paint, sculpt, etc)"]
    end
    
    KeyPress --> GHOST
    GHOST --> KeymapGen
    Params --> KeymapGen
    KeymapGen --> KeymapData
    
    KeymapData --> Operator
    KeymapData --> ToolActive
    
    ToolDef --> ToolActive
    ToolActive --> ToolKeymap
    ToolKeymap --> BrushOp
    
    ToolActive --> BrushAsset
    BrushAsset --> BrushData
    PaintSettings --> BrushData
    
    Operator --> ToolActive
    BrushData --> BrushOp
```

**System Flow**: User input events from GHOST are matched against keymap items generated from configuration parameters (`Params`). Keymap items either invoke window manager operators directly or activate tools via `ToolSelectPanelHelper`. Active tools determine which brush operations are executed and configure brush settings via the asset system.

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:5-102](), [scripts/startup/bl_ui/space_toolsystem_toolbar.py:1-20](), [scripts/startup/bl_ui/properties_paint_common.py:16-164]()

---

## Keymap Configuration System

### Params Class
The `Params` class defined in `scripts/presets/keyconfig/keymap_data/blender_default.py` and `scripts/presets/keyconfig/keymap_data/industry_compatible_data.py` centralizes user-facing configuration options that control keymap generation. It defines high-level preferences such as selection button mapping, emulation modes, and navigation modifiers.

| Parameter | Code Entity | Purpose |
|-----------|-------------|---------|
| Select Mouse | `self.select_mouse` | Primary selection button (`LEFTMOUSE` / `RIGHTMOUSE`) [scripts/presets/keyconfig/keymap_data/blender_default.py:137-161]() |
| Tool Mouse | `self.tool_mouse` | Button used for active tool interaction [scripts/presets/keyconfig/keymap_data/blender_default.py:140-164]() |
| Space Action | `self.spacebar_action` | Maps Spacebar to `TOOL`, `PLAY`, or `SEARCH` [scripts/presets/keyconfig/keymap_data/blender_default.py:112]() |
| Fallback Tool | `self.use_fallback_tool` | Enables tool fallback logic for RMB select [scripts/presets/keyconfig/keymap_data/blender_default.py:117]() |

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:25-102](), [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:8-28]()

### Keymap Generation
Keymaps are compiled dynamically using template functions that iterate over configuration parameters to build binding collections. Templates such as `_template_items_basic_tools` enforce uniform shortcuts across distinct editor modes.

Title: Keymap Item Generation Flow
```mermaid
graph LR
    Params["Params Instance"] --> Templates["Template Functions<br/>(_template_items_*)"]
    Templates --> KMIGen["Keymap Item Generation"]
    
    KMIGen --> OpTool["op_tool()<br/>wm.tool_set_by_id"]
    KMIGen --> OpMenu["op_menu()<br/>wm.call_menu"]
    
    OpTool --> KMList["Keymap Items List"]
    OpMenu --> KMList
    
    KMList --> KeymapTuple["(name, space_type, items)"]
```

For details, see [Keymap Configuration](#4.1).

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:135-173](), [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:43-65](), [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:115-125]()

---

## Tool and Brush Management

### Tool System Architecture
Blender relies on an active tool paradigm where tools define their own keymaps, cursor representations, and property panels. Tools are registered using `ToolDef` instances and managed by `ToolSelectPanelHelper` [scripts/startup/bl_ui/space_toolsystem_toolbar.py:29-32]().

Tools can bind directly to operators or manage brushes. Workspace toolbars query the active context to render appropriate tool settings and popup asset shelves.

### Brush Asset System
Brushes are data-blocks managed through the Asset System. The `BrushAssetShelf` UI component provides visual selection and filtering of brushes based on the active tool type and workspace mode [scripts/startup/bl_ui/properties_paint_common.py:33-35]().

Title: Tool to Brush Asset Association
```mermaid
graph TD
    subgraph "UI Layer"
        ActiveTool["ToolSelectPanelHelper<br/>tool_active_from_context()"]
        AssetShelf["BrushAssetShelf<br/>bl_activate_operator"]
    end
    
    subgraph "Data Layer"
        ToolData["ToolDef<br/>idname: builtin.brush.draw"]
        BrushID["Brush (DNA_brush_types.h)<br/>sculpt_brush_type: DRAW"]
        AssetMeta["AssetMetaData<br/>brush_type_prop: 'sculpt_brush_type'"]
    end
    
    ActiveTool --> ToolData
    ToolData --> AssetShelf
    AssetShelf --> AssetMeta
    AssetMeta --> BrushID
```

For details, see [Tool and Brush Management](#4.2).

Sources: [scripts/startup/bl_ui/properties_paint_common.py:16-164](), [scripts/startup/bl_ui/space_view3d.py:77-81](), [source/blender/makesrna/intern/rna_brush.cc:148-183]()

---

## Brush Data Structures

The core `Brush` DNA structure encapsulates parameters for all painting, sculpting, and shading operations, utilizing specialized substructures for distinct modes.

| Sub-Structure | Code Entity | Role |
|---------------|-------------|------|
| `Brush` | `struct Brush` | Primary data-block for all brush types. |
| `GpencilSettings` | `BrushGpencilSettings` | Settings specific to Grease Pencil workflows. |
| `SculptSettings` | `BrushCurvesSculptSettings` | Settings for Curves Sculpt mode. |
| `AutoMasking` | `MeshAutomaskingSettings` | Topology and face set masking parameters. |

Brush initialization routines set up default falloff curves, cavity profiles, and unified paint randomization settings upon creation.

Sources: [source/blender/blenkernel/intern/scene.cc:141-207](), [source/blender/makesrna/intern/rna_brush.cc:148-183](), [source/blender/makesrna/intern/rna_brush.cc:95-146]()

---

