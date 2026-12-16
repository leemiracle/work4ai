<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · extra page Effect, Mask, Text and 3D Commands · fetched 2026-11-16 -->

# Effect, Mask, Text and 3D Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/paint/tests.rs](crates/effects/src/paint/tests.rs)
- [crates/effects/src/puppet/arap.rs](crates/effects/src/puppet/arap.rs)
- [crates/effects/src/puppet/mesh.rs](crates/effects/src/puppet/mesh.rs)
- [crates/effects/src/puppet/mod.rs](crates/effects/src/puppet/mod.rs)
- [crates/effects/src/puppet/tests.rs](crates/effects/src/puppet/tests.rs)
- [crates/engine/src/commands/effect.rs](crates/engine/src/commands/effect.rs)
- [crates/engine/src/commands/focus.rs](crates/engine/src/commands/focus.rs)
- [crates/engine/src/commands/mask.rs](crates/engine/src/commands/mask.rs)
- [crates/engine/src/commands/puppet.rs](crates/engine/src/commands/puppet.rs)
- [crates/engine/src/commands/query.rs](crates/engine/src/commands/query.rs)
- [crates/engine/src/commands/three_d.rs](crates/engine/src/commands/three_d.rs)
- [crates/engine/src/tests_3d.rs](crates/engine/src/tests_3d.rs)
- [crates/engine/src/tests_effects.rs](crates/engine/src/tests_effects.rs)
- [crates/engine/src/tests_paint.rs](crates/engine/src/tests_paint.rs)
- [crates/keyframe/src/lib.rs](crates/keyframe/src/lib.rs)
- [crates/keyframe/src/value.rs](crates/keyframe/src/value.rs)
- [crates/render/src/tests_roi.rs](crates/render/src/tests_roi.rs)
- [crates/render/src/three_d/camera.rs](crates/render/src/three_d/camera.rs)
- [crates/render/src/three_d/tests.rs](crates/render/src/three_d/tests.rs)
- [crates/render/src/three_d/tests_orient.rs](crates/render/src/three_d/tests_orient.rs)
- [crates/ui-egui/src/panels/effect_controls.rs](crates/ui-egui/src/panels/effect_controls.rs)
- [crates/ui-egui/src/panels/fx_widgets.rs](crates/ui-egui/src/panels/fx_widgets.rs)
- [crates/ui-egui/src/panels/puppet_tool.rs](crates/ui-egui/src/panels/puppet_tool.rs)
- [crates/ui-egui/src/pointer_wrap.rs](crates/ui-egui/src/pointer_wrap.rs)
- [crates/ui-egui/tests/ui_3d.rs](crates/ui-egui/tests/ui_3d.rs)
- [crates/ui-egui/tests/ui_effect_controls.rs](crates/ui-egui/tests/ui_effect_controls.rs)

</details>



This page documents the LEAF section **2.2.3** of the EffectCraft engine command registry, covering effect application and plugin management (`effect.*`), mask manipulation (`mask.*`), text composition and on-canvas editing (`text.*`), 3D transformation and camera/light management (`three_d.*`), as well as specialized tool command families like Puppet, Roto, Liquify, and Tracking handlers together with their comprehensive test suites.

---

## 1. Effect Commands (`effect.*`)

Effect commands handle the application, customization, property adjustments, and WebAssembly plugin loading of effects in layers. They operate by mutating effect property groups in the layer's property tree under transactional editing in `Session`.

### Key Functionality

- **`effect.apply`**:  
  Applies an effect by looking up its specification (`effectcraft_effects::lookup`) and instantiating effect properties with fresh UIDs on the target layer's `effects` property group. It calculates the effect bounds (based on layer and comp) to pass to the effect instantiation for size-dependent initialization. The Session edit transaction records undo/redo history and selects the newly applied effect for UI focus.  
  [crates/engine/src/commands/effect.rs:73-111]()

- **`effect.plugins.list` and `effect.plugins.load`**:  
  Manage the registry of loaded effect plug-ins, including WebAssembly binaries. Loading supports single file or directory bulk loading, error reporting, and notifying the user through the session toast.  
  [crates/engine/src/commands/effect.rs:11-71]()

- **Color Picking (`effect.pickColor`)**:  
  Samples the color from the composited layer at given coordinates (a point or small neighborhood average). This simulates the eyedropper color pick used by effects like color keys or correction effects.  
  [crates/engine/src/commands/effect.rs:129-144]()

### Data Flow and Lifecycle

```mermaid
graph TD
  A["Client Request: effect.apply"] --> B["effect::apply() in engine/src/commands/effect.rs"]
  B --> C["effectcraft_effects::lookup()"]
  B --> D["Calculate source bounds (size, comp, layer)"]
  C --> E["effectcraft_effects::instantiate() -> PropGroup"]
  E --> F["Session::edit() Transaction - appends PropGroup to layer.effects"]
  F --> G["Update selected_props to effect UID for UI focus"]
  F --> H["Record history entry for undo/redo"]
  
  click A href "" "entry point for effect.apply command"
  click B href "" "apply implementation"
  click E href "" "effect instantiation creates effect property group"
  
  classDef code fill:#f9f,stroke:#333,stroke-width:1px;
  class B,C,E,F,G,H code;
  
  %% Legend
  subgraph Legend
    direction LR
    L1[Client] --> L2[Engine Commands]
    L2 --> L3[Effect Registry & Props]
    L3 --> L4[Session & Undo History]
  end
```

---

## 2. Mask Commands (`mask.*`)

Mask commands manipulate Bezier path masks drawn and edited in the viewer:

- Creation of new masks, vertex addition, Bezier tangent adjustment, and path closing.
- Selection and deletion of vertices.
- Toggle and set mask modes (`Add`, `Subtract`, `Intersect`, `Difference`, `Lighten`, `Darken`) and inversion flags.
- Animated mask paths support inserting/removing vertices and keyframe synchronization respecting "Preserve Constant Vertex Count" preferences.

Masks correspond to property groups of `GroupKind::Mask` within a layer's property tree.

### Core methods

- `new_mask`: Creates new mask group with Bezier path from points given as `[[x,y], …]`. Uses `ShapePath` to represent paths including tangents and closed state.  
- `edit_path`: Applies vertex edits on the mask path at the current composition time as keyframe edits, with undo support.  
- `apply_count_op`: Handles vertex count mutations across all keys of a mask path for consistent animation vertex counts.

### Diagram: Mask Path Edit Flow

```mermaid
graph TD
  A["mask.new"] --> B["edit_path_counted() in engine/src/commands/mask.rs"]
  B --> C["Mutate ShapePath (vertices, tangents)"]
  C --> D["Set keyframe value at current time"]
  D --> E["Sync vertex count across all keyframes if preserve enabled"]
  E --> F["Session::edit() applies mask path keyframe change"]

  style A fill:#ddf,stroke:#333
  style F fill:#dfd,stroke:#333
```

Sources: [crates/engine/src/commands/mask.rs:1-163]()

---

## 3. Text Commands (`text.*`) and On-Canvas Editing

Text command handlers and accompanying viewer UI hooks (`viewer_text.rs`) provide facilities to:

- Create and edit point or paragraph text layers.
- Handle caret navigation, word and character selection.
- Compute text layout and animated transformations.
- Bind to Character and Paragraph panels for style adjustments.

All changes are routed through engine commands (`text.*`, `layer.setText`, `edit.*`) ensuring undo/redo and headless automation support.

### Typical flow on text tool interaction

```mermaid
graph TD
  A["User clicks or drags with Type Tool"] --> B["viewer_text::hook()"]
  B --> C["Determine text layer at position or create new text layer"]
  C --> D["layout_doc() computes glyph positions"]
  D --> E["caret_maps() generate caret/selection maps"]
  E --> F["Dispatch commands text.*, layer.setText for edits"]
  F --> G["Session applies property tree mutations"]
```

Sources: [crates/ui-egui/src/panels/viewer_text.rs:1-164](), [crates/engine/src/commands/query.rs:1-210]()

---

## 4. 3D Commands (`three_d.*`)

The `three_d.*` command namespace allows manipulation of:

- 3D enabling/disabling on layers.
- Camera transform settings: point of interest, zoom, focus distance, aperture, orientation.
- Light objects: ambient, point, spot, directional lights.
- Renderer selection (Classic 3D or Advanced 3D).

These commands validate comp and layer contexts and modify transform property groups related to 3D properties (`transform/orientation`, `transform/xRotation`, etc.).

Sources: [crates/engine/src/commands/three_d.rs:1-1](), [crates/render/src/three_d/camera.rs:1-1]()

---

## 5. Puppet, Roto, Liquify, and Tracking Commands

Specialized tools that operate on mesh deformation, animated strokes, and motion tracking.

### Puppet Commands (`puppet.*`)

- Allow placing various pin types (`Position`, `Advanced`, `Bend`, `Starch`, `Overlap`) on deformable meshes.
- Handles mesh options such as density, expansion, and triangle count.
- Map a user's click back through current mesh deformation to rest mesh for correct pin attachment.
- Use Renderer context for input pixel buffers and evaluated parameters at a comp time for overlays and interaction.

```mermaid
graph TD
  A["puppet.addPin command"]
  A --> B["Find Puppet effect on layer"]
  B --> C["puppet_eval(): Render input and evaluate parameters"]
  C --> D["puppet::overlay(): Generate current mesh positions"]
  D --> E["Inverse deformation: unmap click coordinate to rest mesh position"]
  E --> F["Session::edit() transaction to add pin property group"]
```

### Paint Strokes

- Using `paint.*` command handlers to create undoable brush/eraser strokes as effect groups inside the layer's properties.
- Manage duration modes (`writeOn`, `singleFrame`), eraser targeting, cloning offsets.
- Supported by unit tests validating stroke rendering, undo chains, and clone source handling.

### Testing Puppet Commands

- UI overlays are handled in `crates/ui-egui/src/panels/puppet_tool.rs` for mesh wireframes, rotation rings, and scaling handles.

Sources: [crates/engine/src/commands/puppet.rs:1-147](), [crates/ui-egui/src/panels/puppet_tool.rs:1-189](), [crates/engine/src/tests_paint.rs:1-130]()

---

## 6. Testing Strategy and Validation

Command handlers for effects, masks, text editing, painting, puppet tools, and 3D commands include robust automated tests to ensure correctness and UI integration:

- **Effect Controls Tests (`ui_effect_controls.rs`)**:  
  Tests widget registration of AE-style parameter controls, on-canvas crosshair and eyedropper controls for point and color parameters.  
  [crates/ui-egui/tests/ui_effect_controls.rs:93-152]()

- **3D Viewer UI Tests (`ui_3d.rs`)**:  
  Verify 3D view controls, renderer menu functioning, and dialogs creating cameras and lights.  
  [crates/ui-egui/tests/ui_3d.rs:1-142]()

- **Paint and Puppet Tests (`tests_paint.rs`)**:  
  Confirm undo/redo of paint strokes, eraser targeting, clone stroke alignment, and duration mode behavior.  
  [crates/engine/src/tests_paint.rs:27-126]()

- **Effect Commands Tests (`tests_effects.rs`)**:  
  Ensure copy/paste, duplicate, reorder, reset, and delete operations on effect property groups function correctly with undo.  
  [crates/engine/src/tests_effects.rs:1-139]()

### Diagram: Command Test Coverage Overview

```mermaid
graph TD
  Effects["effect.* commands tests\n(ui_effect_controls.rs, tests_effects.rs)"] --> Undo["Undo/Redo Validation"]
  Effects --> UI["Parameter Widget Registration"]

  Puppet["puppet.* commands tests\n(tests_paint.rs, puppet_tool.rs)"] --> Undo
  Puppet --> Mesh["Mesh deformation application & evaluation"]

  Mask["mask.* command tests\n(mask.rs)"] --> Paths["Bezier path edit & sync"]

  ThreeD["three_d.* tests\n(ui_3d.rs)"] --> UI

  Undo --> Coverage["Full command invocation & state validation"]
  UI --> Coverage
  Mesh --> Coverage
  Paths --> Coverage
```

---

## Summary

This leaf page presents an in-depth technical overview of the EffectCraft engine command handlers related to effects, masks, text, 3D, puppet tools, and tracking. It details key command implementations, data flows between commands and property trees, and integration into the session's transactional editing and undo system. It also documents comprehensive automated testing strategies enhancing code reliability and UI correctness.

---

Sources:

- crates/engine/src/commands/effect.rs:1-144  
- crates/engine/src/commands/mask.rs:1-163  
- crates/ui-egui/src/panels/viewer_text.rs:1-164  
- crates/engine/src/commands/query.rs:1-210  
- crates/engine/src/commands/three_d.rs:1-1  
- crates/render/src/three_d/camera.rs:1-1  
- crates/engine/src/commands/puppet.rs:1-147  
- crates/ui-egui/src/panels/puppet_tool.rs:1-189  
- crates/engine/src/tests_paint.rs:1-130  
- crates/ui-egui/tests/ui_effect_controls.rs:93-152  
- crates/ui-egui/tests/ui_3d.rs:1-142  
- crates/engine/src/tests_effects.rs:1-139

---

