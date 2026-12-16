<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 16 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_operators/node.py
- scripts/startup/bl_ui/node_add_menu.py
- scripts/startup/bl_ui/node_add_menu_compositor.py
- scripts/startup/bl_ui/node_add_menu_geometry.py
- scripts/startup/bl_ui/node_add_menu_shader.py
- scripts/startup/bl_ui/space_node.py
- scripts/startup/bl_ui/space_time.py
- source/blender/blenkernel/BKE_lib_id.hh
- source/blender/blenkernel/BKE_lib_override.hh
- source/blender/blenkernel/BKE_lib_remap.hh
- source/blender/blenkernel/BKE_main.hh
- source/blender/blenkernel/BKE_node.hh
- source/blender/blenkernel/BKE_node_tree_interface.hh
- source/blender/blenkernel/BKE_node_tree_interface_convert.hh
- source/blender/blenkernel/BKE_scene.hh
- source/blender/blenkernel/BKE_screen.hh
- source/blender/blenkernel/BKE_workspace.hh
- source/blender/blenkernel/CMakeLists.txt
- source/blender/blenkernel/intern/lib_id.cc
- source/blender/blenkernel/intern/lib_id_delete.cc
- source/blender/blenkernel/intern/lib_override.cc
- source/blender/blenkernel/intern/main.cc
- source/blender/blenkernel/intern/main_test.cc
- source/blender/blenkernel/intern/node.cc
- source/blender/blenkernel/intern/node_tree_interface.cc
- source/blender/blenkernel/intern/node_tree_structure_type_inferencing.cc
- source/blender/blenkernel/intern/scene.cc
- source/blender/blenkernel/intern/scene_test.cc
- source/blender/blenkernel/intern/screen.cc
- source/blender/blenloader/intern/blend_validate.cc
- source/blender/editors/include/ED_node.hh
- source/blender/editors/include/ED_screen.hh
- source/blender/editors/include/UI_interface_c.hh
- source/blender/editors/include/UI_interface_layout.hh
- source/blender/editors/interface/CMakeLists.txt
- source/blender/editors/interface/buttons/interface_textbox.cc
- source/blender/editors/interface/buttons/interface_textbox.hh
- source/blender/editors/interface/interface.cc
- source/blender/editors/interface/interface_context_menu.cc
- source/blender/editors/interface/interface_handlers.cc
- source/blender/editors/interface/interface_intern.hh
- source/blender/editors/interface/interface_layout.cc
- source/blender/editors/interface/interface_ops.cc
- source/blender/editors/interface/interface_panel.cc
- source/blender/editors/interface/interface_query.cc
- source/blender/editors/interface/interface_widgets.cc
- source/blender/editors/interface/regions/interface_region_color_picker.cc
- source/blender/editors/interface/regions/interface_region_menu_pie.cc
- source/blender/editors/interface/regions/interface_region_menu_popup.cc
- source/blender/editors/interface/regions/interface_region_popover.cc
- source/blender/editors/interface/regions/interface_region_popup.cc
- source/blender/editors/interface/templates/interface_template_color_picker.cc
- source/blender/editors/interface/templates/interface_template_filepath.cc
- source/blender/editors/interface/templates/interface_template_id.cc
- source/blender/editors/interface/templates/interface_template_node_tree_interface.cc
- source/blender/editors/interface/templates/interface_template_status.cc
- source/blender/editors/screen/area.cc
- source/blender/editors/screen/screen_edit.cc
- source/blender/editors/screen/screen_geometry.cc
- source/blender/editors/screen/screen_intern.hh
- source/blender/editors/screen/screen_ops.cc
- source/blender/editors/screen/workspace_layout_edit.cc
- source/blender/editors/space_node/node_add.cc
- source/blender/editors/space_node/node_copy_util.cc
- source/blender/editors/space_node/node_group.cc
- source/blender/editors/space_node/node_intern.hh
- source/blender/editors/space_node/node_ops.cc
- source/blender/editors/space_node/node_relationships.cc
- source/blender/editors/space_node/node_tree_interface_ui.cc
- source/blender/editors/space_outliner/tree/tree_element_overrides.cc
- source/blender/editors/space_outliner/tree/tree_element_overrides.hh
- source/blender/editors/transform/transform_convert_node.cc
- source/blender/makesdna/DNA_ID.h
- source/blender/makesdna/DNA_node_tree_interface_types.h
- source/blender/makesdna/DNA_node_types.h
- source/blender/makesdna/DNA_scene_types.h
- source/blender/makesrna/intern/rna_ID.cc
- source/blender/makesrna/intern/rna_access_compare_override.cc
- source/blender/makesrna/intern/rna_main.cc
- source/blender/makesrna/intern/rna_node_socket.cc
- source/blender/makesrna/intern/rna_node_tree_interface.cc
- source/blender/makesrna/intern/rna_nodetree.cc
- source/blender/makesrna/intern/rna_scene.cc
- source/blender/makesrna/intern/rna_screen.cc
- source/blender/makesrna/intern/rna_ui.cc
- source/blender/makesrna/intern/rna_ui_api.cc
- source/blender/makesrna/intern/rna_wm.cc
- source/blender/nodes/CMakeLists.txt
- source/blender/nodes/NOD_register.hh
- source/blender/nodes/NOD_socket.hh
- source/blender/nodes/composite/node_composite_tree.cc
- source/blender/nodes/function/CMakeLists.txt
- source/blender/nodes/geometry/CMakeLists.txt
- source/blender/nodes/intern/node_common.cc
- source/blender/nodes/intern/node_register.cc
- source/blender/nodes/intern/node_socket.cc
- source/blender/windowmanager/intern/wm_draw.cc
- tests/files/node_group/node_copy_operators.blend
- tests/python/bl_node_copy_operators.py

</details>



This page provides a comprehensive reference for Blender-specific terminology, architectural concepts, and jargon used throughout the C/C++ codebase. It is intended to help onboarding engineers map common domain terms, UI concepts, and data structures to relevant implementation details in the codebase.

---

## 1. Core Data & Versioning

### BLENDER_VERSION
The primary versioning macro used to identify the current Blender release, typically a three-digit integer representing major/minor versions concatenated (e.g., `502` for Blender 5.2).

- **File format versioning:** `BLENDER_FILE_VERSION` and `BLENDER_FILE_SUBVERSION` macros track the .blend file format version, ensuring backward compatibility.  
- **Version cycle/suffix:** Captures build stages (alpha, beta, rc) and optional tags (LTS) affecting compatibility checks.  
- **Key functions:** Runtime version query utilities like `BKE_blender_version_string()`.  
- **References:** [source/blender/blenkernel/BKE_blender_version.h:22-70]()

### DNA (Data Network Architecture)
The serialization system defining Blender's in-memory data layout saved into .blend files, ensuring cross-platform compatibility and versioning.

- **SDNA:** Serialized DNA data structures embedded in .blend files describing data layout.  
- **Versioning and migration:** Managed during file loading by versioning callbacks to migrate old data to current formats.  
- **References:** [source/blender/blenloader/intern/readfile.cc:130-170](), [source/blender/blenloader/intern/versioning_500.cc:90-186]()

### RNA (Runtime New API)
The dynamic API system exposing Blender’s internal data to the UI and Python. RNA offers reflection, property access, enums, type-safety, and dynamic UI generation.

- **PointerRNA:** Generic handle to any Blender data structure or property.  
- **Enums and properties:** RNA defines comprehensive enum items for node socket types, math operations, and more.  
- **References:** [source/blender/makesrna/intern/rna_nodetree.cc:49-165]()

---

## 2. Node System Terminology

Blender's node system is a graph-based data-processing architecture used across shading, compositing, and geometry nodes.

| Term       | Implementation        | Description                                                |
|------------|-----------------------|------------------------------------------------------------|
| **Node Tree** | `bNodeTree`             | Container for a node graph, with runtime data and update propagation. [DNA_node_types.h:425-425]() |
| **Node**    | `bNode`                 | Individual functional unit performing a specific operation. [DNA_node_types.h:352-352]()           |
| **Socket**  | `bNodeSocket`           | Node input/output interface points; define data flow ports. [DNA_node_types.h:269-269]()          |
| **Link**   | `bNodeLink`             | Connections between output and input sockets. [DNA_node_types.h:341-341]()                         |
| **Muting** | `NODE_MUTED` flag       | A flag to disable node evaluation, bypassing the node logic. [DNA_node_types.h:215-215]()         |

### Node Data and Runtime

- Each `bNodeTree` includes a `bNodeTreeRuntime` structure maintaining mappings and evaluation state.  
- Nodes have persistent unique identifiers (`identifier`) to facilitate safe copy and remapping of sockets and links.  
- Copying a node tree involves mapping corresponding sockets and updating links to maintain graph integrity.  
- The node runtime maintains bidirectional maps between node IDs and nodes for efficient lookups.  

### Mapping Diagram: Nodes — From Natural Language to Code Entities

```mermaid
graph TD
  "Node Graph" --> "bNodeTree [DNA_node_types.h]"
  "Node" --> "bNode [DNA_node_types.h]"
  "Input/Output Port" --> "bNodeSocket [DNA_node_types.h]"
  "Connection (Wire)" --> "bNodeLink [DNA_node_types.h]"
  "bNodeTree" --> "bNodeTreeRuntime [BKE_node_runtime.hh]"
  "bNode" --> "bNodeSocket"
```

Sources: [DNA_node_types.h:269-425](), [source/blender/blenkernel/intern/node.cc:140-220]()

---

## 3. User Interface & Layout

### User Preferences (`UserDef`)
The `UserDef` struct stores global configuration including UI preferences, themes, interface settings, keymaps, and system paths.

- Organized into sections like Interface, Themes, System, defined with RNA enums `rna_enum_preference_section_items` for UI tabbing.  
- Themes are defined by `bTheme` structs controlling UI visual style (colors, sizes, fonts).  
- Versioning functions (`do_versions_theme`) handle changes in theme structure across versions.

### Layout (`uiLayout`)
The UI system uses a flexible layout abstraction to arrange widgets hierarchically.

- Supports various layout types: rows, columns, boxes, splits, radial (pie menus). The `ItemType` enum differentiates them.  
- `property_split` controls spacing behavior splitting label and property widget.  
- Navigation bars and tabs (e.g. in preferences) rely on enum-driven property tabs.  

### Mapping Diagram: UI Concepts to Code Entities

```mermaid
graph LR
  "User Interface Layout" --> "Layout (uiLayout) [interface_layout.cc]"
  "UI Widget" --> "Button [UI_interface_c.hh]"
  "UX Preferences" --> "UserDef [DNA_userdef_types.h]"
  "UI Theme" --> "bTheme [DNA_userdef_types.h]"
  "Button Draw State" --> "WidgetStateInfo [interface_widgets.cc]"
```

Sources: [source/blender/makesrna/intern/rna_userdef.cc:42-77](), [source/blender/editors/interface/interface_layout.cc:103-140]()

---

## 4. GHOST (Generic Handy Operating System Toolkit)

GHOST is Blender's cross-platform abstraction layer managing windows, context, and input events across OSes and window servers.

- **System Backend:** Separate implementations for different platforms, e.g., `GHOST_SystemWayland` to handle Wayland windowing and input. It handles Wayland protocols, seat/input devices, and compositor interaction.  
- **Event Handling:** Translates low-level OS events into Blender’s common event types (`GHOST_EventKey`, `GHOST_EventButton`, etc.).  
- **Graphics Context:** Manages creation and lifecycle of GPU context for OpenGL, Vulkan, Metal backends.  
- **Wayland Compositor Workarounds:** Specific hacks for compositor bugs in GNOME (`USE_GNOME_CONFINE_HACK`) and KDE (`USE_KDE_TABLET_HIDDEN_CURSOR_HACK`).  
- **Vulkan Backend (`GHOST_ContextVK`):** Handles Vulkan device creation, checking for extensions, device features, queues, and swapchain management including surface formats and swapchain recreation.  

### Mapping Diagram: UI, OS, and Graphics Abstraction

```mermaid
graph LR
  "OS Windowing System" --> "GHOST_Window (e.g. GHOST_WindowWayland.cc)"
  "OS Input Events" --> "GHOST_Event (GHOST_Event.hh)"
  "UI Layout System" --> "uiLayout and Button (interface_layout.cc/interface_c.hh)"
  "User Preferences" --> "UserDef (DNA_userdef_types.h)"
  "UI Theme Data" --> "bTheme (DNA_userdef_types.h)"
  "Graphics Backend" --> "GHOST_ContextVK (GHOST_ContextVK.cc)"
  "Vulkan Context" --> "VkPhysicalDevice"
  "Vulkan Device" --> "VkDevice"
```

Sources: [intern/ghost/intern/GHOST_SystemWayland.cc:9-21](), [intern/ghost/intern/GHOST_ContextVK.cc:202-243](), [DNA_userdef_types.h:1115-1115]()

---

## 5. Sequencer Terminology

Blender's Video Sequence Editor (VSE) is a timeline-based editor for video/audio editing and compositing.

| Term        | Implementation   | Description                                                  |
|-------------|------------------|--------------------------------------------------------------|
| **Strip**   | `Strip`          | Basic element representing media (video, audio, effect, etc.) on the timeline. [DNA_sequence_types.h]() |
| **Editing** | `Editing`        | Container for all strips and sequencer-specific settings per scene. [DNA_sequence_types.h]() |
| **SpaceSeq**| `SpaceSeq`       | Editor space data storing display modes, overlays, and UI state for the sequencer. [DNA_space_types.h]() |
| **Preview** | `SEQ_VIEW_PREVIEW` | Display mode showing rendered output preview of the sequence.  
| **Channels**| `RGN_TYPE_CHANNELS` | Region type showing strip channels UI.  
| **Overlay** | `preview_overlay` | Visual overlays on preview (waveform, metadata, outlines).  

### Sequencer Data Flow and UI

- Operates on a `Scene`'s `sequence_editor` data pointer containing the editing data.  
- Operators use polling functions (`sequencer_edit_poll`, `sequencer_strip_editable_poll`) to check context validity.  
- UI elements include headers (`SEQUENCER_HT_header`) and overlay panels (`SEQUENCER_PT_overlay`).  

### Mapping Diagram: Sequencer UI and Data Model

```mermaid
graph TD
  "Sequencer Editor UI" --> "SpaceSeq [DNA_space_types.h]"
  "SpaceSeq" --> "view_type (SEQ_VIEW_PREVIEW, SEQ_VIEW_SEQUENCE)"
  "SpaceSeq" --> "show_overlays"
  "SpaceSeq" --> "preview_overlay"
  "Scene Data" --> "Editing [DNA_sequence_types.h]"
  "Editing" --> "Strip [DNA_sequence_types.h]"
  "Editing" --> "act_strip"
  "UI Header" --> "SEQUENCER_HT_header [bl_ui/space_sequencer.py]"
  "UI Panel" --> "SEQUENCER_PT_overlay [bl_ui/space_sequencer.py]"
  "Operator Poll Context" --> "sequencer_edit_poll [sequencer_edit.cc]"
  "Operator Poll Context" --> "sequencer_strip_editable_poll [sequencer_edit.cc]"
```

Sources: [DNA_sequence_types.h:10-10](), [DNA_space_types.h:10-10](), [scripts/startup/bl_ui/space_sequencer.py:79-219](), [source/blender/editors/space_sequencer/sequencer_edit.cc:168-240]()

---

## 6. Common Abbreviations & Acronyms

| Abbreviation | Full Name           | Context / Description                                             |
|--------------|---------------------|------------------------------------------------------------------|
| **BKE**      | Blender Kernel      | Core logic and data management layer providing access to Blender data structures and functionality. [source/blender/blenkernel/BKE_blender_version.h:12-12]() |
| **DNA**      | Data Network Architecture | Serialization system for Blender's file format (.blend). [source/blender/blenloader/intern/readfile.cc:136-136]() |
| **RNA**      | Runtime New API     | Reflective API exposing Blender data to UI and Python. [source/blender/makesrna/intern/rna_nodetree.cc:6-6]() |
| **WM**       | Window Manager      | Manages windows, event handling, and operators. [source/blender/makesrna/intern/rna_userdef.cc:36-36]() |
| **BLO**      | Blender Loader      | File I/O and versioning subsystem. [source/blender/blenloader/intern/readfile.cc:6-6]() |
| **ID**       | Identifier          | Base struct for all top-level data-blocks like Mesh, Material. [source/blender/blenloader/intern/versioning_500.cc:105-106]() |
| **SEQ**      | Sequencer           | Related to the Video Sequence Editor and its data structures. [source/blender/sequencer/intern/render.cc:6-6]() |
| **ED**       | Editor subsystem    | Prefix used for editor module functions (e.g., `ED_screen`). [source/blender/editors/screen/screen_ops.cc:72-72]() |

Sources: [source/blender/blenkernel/BKE_blender_version.h:12-12](), [source/blender/blenloader/intern/readfile.cc:6-136](), [source/blender/makesrna/intern/rna_nodetree.cc:6-6](), [source/blender/sequencer/intern/render.cc:6-6](), [source/blender/editors/screen/screen_ops.cc:72-72]()

---

This glossary page consolidates key Blender domain concepts and their code counterparts, enabling efficient navigation and understanding of the source. For details on each subsystem, please refer to their dedicated documentation pages within this wiki. 

Sources:  
[source/blender/blenkernel/intern/node.cc:130-205](),  
[source/blender/makesrna/intern/rna_nodetree.cc:45-165](),  
[source/blender/editors/interface/interface_layout.cc:103-140](),  
[intern/ghost/intern/GHOST_SystemWayland.cc:9-86](),  
[intern/ghost/intern/GHOST_ContextVK.cc:202-243](),  
[source/blender/editors/space_sequencer/sequencer_edit.cc:168-240]()