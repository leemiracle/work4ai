<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · extra page Layer, Edit and Animation Commands · fetched 2026-11-16 -->

# Layer, Edit and Animation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/anim.rs](crates/engine/src/commands/anim.rs)
- [crates/engine/src/commands/animation.rs](crates/engine/src/commands/animation.rs)
- [crates/engine/src/commands/comp.rs](crates/engine/src/commands/comp.rs)
- [crates/engine/src/commands/comp_more.rs](crates/engine/src/commands/comp_more.rs)
- [crates/engine/src/commands/edit.rs](crates/engine/src/commands/edit.rs)
- [crates/engine/src/commands/file.rs](crates/engine/src/commands/file.rs)
- [crates/engine/src/commands/file_more.rs](crates/engine/src/commands/file_more.rs)
- [crates/engine/src/commands/keys_more.rs](crates/engine/src/commands/keys_more.rs)
- [crates/engine/src/commands/layer.rs](crates/engine/src/commands/layer.rs)
- [crates/engine/src/commands/layer_time.rs](crates/engine/src/commands/layer_time.rs)
- [crates/engine/src/commands/nav_more.rs](crates/engine/src/commands/nav_more.rs)
- [crates/engine/src/commands/prop.rs](crates/engine/src/commands/prop.rs)
- [crates/engine/src/commands/quick_offset.rs](crates/engine/src/commands/quick_offset.rs)
- [crates/engine/src/commands/time.rs](crates/engine/src/commands/time.rs)
- [crates/engine/src/shortcuts.rs](crates/engine/src/shortcuts.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_fidelity.rs](crates/engine/src/tests_fidelity.rs)
- [crates/engine/src/tests_key_metadata_order.rs](crates/engine/src/tests_key_metadata_order.rs)
- [crates/engine/src/tests_menu_cmds.rs](crates/engine/src/tests_menu_cmds.rs)
- [crates/engine/src/tests_quick_offset.rs](crates/engine/src/tests_quick_offset.rs)
- [crates/engine/src/tests_shortcut_cmds.rs](crates/engine/src/tests_shortcut_cmds.rs)
- [crates/engine/src/tests_timeline.rs](crates/engine/src/tests_timeline.rs)
- [crates/engine/tests/parenting_3d_position.rs](crates/engine/tests/parenting_3d_position.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)
- [crates/ui-egui/tests/ui_azerty_shortcuts.rs](crates/ui-egui/tests/ui_azerty_shortcuts.rs)
- [crates/ui-egui/tests/ui_timeline_switches.rs](crates/ui-egui/tests/ui_timeline_switches.rs)

</details>



## Purpose and Scope
This page details the implementation and data flow of the `layer.*`, `edit.*`, `keys.*`, and `time.*` command families within `effectcraft-engine`. These command handlers provide the programmatic core for layer hierarchy manipulation (parenting, precomposition, track mattes), document buffer operations (undo/redo, clipboard, duplicate, delete), keyframe interpolation, easing, velocity editing, and Current Time Indicator (CTI) navigation, mapping closely to After Effects' layer and animation paradigms.

---

## 1. Layer Command Family (`layer.*`)

The `layer.*` command family handles creation and management of layers, parenting, precompose layers, track mattes, and layer switches (visibility, lock, shy, etc.). It links project item entities (solids, footage, text) to compositional layers and manages their properties and stack order.

### Implementation and Data Flow

- **Layer Creation:** Commands such as `layer.newSolid` invoke helper functions like `new_solid_like` which create a new solid or adjustment layer item and a corresponding layer object. This includes sizing, color parsing, and pixel aspect ratio handling. The newly created layer is inserted into the active composition's layers at a chosen index, determined by either selection or an explicit parameter (`insert_layer`, `insert_layer_at`) ([crates/engine/src/commands/layer.rs:27-85]()).

- **Parenting and Track Mattes:** Parent-child relationships between layers are stored by referencing parent `LayerId`s. When layers are deleted or reordered, the system computes `parent_fixes` to maintain proper parenting or fallback to `None` if the original parent is gone. Track matte relationships are similarly maintained and adjusted via the `TrackMatte` structure, which encapsulates matte targets and blending mode (`crates/project/src/lib.rs`, `crates/engine/src/commands/edit.rs:85-91`()).

- **Layer Switches:** Switches like `video`, `solo`, `lock`, `shy`, and sampling modes are handled by commands such as `layer.setSwitch` and `layer.sampling`, toggling layer visibility and configuration, allowing 'exclusive' modes that affect other layers (e.g., soloing or hiding others). Switching logic respects track mattes and parenting to keep layer states consistent (`crates/engine/src/tests_menu_cmds.rs:41-134`()).

- **Precompose and Solid Folder:** Special handling places solids in a dedicated "Solids" folder and supports precompose operations that group layers into nested compositions. Layer text setting supports attributes and partial replacements by applying key-value pairs to the `TextDoc` model (`crates/engine/src/commands/layer.rs:88-156`()).

```mermaid
graph TD
    subcode["Code Entity Space"]
        CL["layer.rs: insert_layer(), insert_layer_at(), new_solid_like()"]
        CP["edit.rs: relink_copies(), parent_fixes"]
        PR["project/src/lib.rs: LayerId, TrackMatte"]
        TM["layer.rs: setSwitch(), sampling toggles"]
        TD["layer.rs: apply_text_params()"]
    end

    subnl["Natural Language Space"]
        NLayer["New Layer (Solid, Text, Adjustment)"]
        Parent["Parenting Fixes on Delete/Reorder"]
        TMt["Track Matte Setup and Adjust"]
        Switch["Layer Switches (Solo, Video, Lock, Sampling)"]
        TextSet["Text Attributes Application"]

    NLayer -->|creates and inserts| CL
    Parent -->|compute fixes| CP
    TMt -->|mutate| PR
    Switch -->|toggle logic| TM
    TextSet -->|apply attributes| TD

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `crates/engine/src/commands/layer.rs:27-156`, `crates/engine/src/commands/edit.rs:85-91`, `crates/engine/src/tests_menu_cmds.rs:41-134`, `crates/project/src/lib.rs`()

---

## 2. Edit Command Family (`edit.*`)

The `edit.*` command family governs document buffer operations and history management, including undo/redo, clipboard interactions, duplication, deletion, and selection manipulation.

### Implementation and Data Flow

- **Undo/Redo:** The session's undo and redo stacks record immutable snapshots of project and editor state. Commands `edit.undo` and `edit.redo` pop and apply these snapshots, updating the editor state and notifying listeners. Undo stack emptiness gates command enablement (`edit.rs:11-16`, `edit.rs:50-59`).

- **Selection and Clipboard:** Commands like `edit.selectAll` and `edit.deselectAll` operate on the editor's selection vectors for layers, properties, keyframes, and vertices. Rich clipboard management covers multiple clipboard types (layers, keys, effects, text). Clipboard contents are filtered and maintained in session state (`edit.rs:61-81`).

- **Duplicate:** Duplication clones selected layers, assigning new unique `LayerId`s and property UIDs (`reid`), preserving references by recalculating them with `relink_copies`. Other duplicatable entities include selected effect groups and property group contents (`edit.rs:79-137`).

- **Delete:** Deletion commands smartly remove selected keys, vertices, masks, or entire layers, toggling time remapping off if active keyframes are selected. Special handling prevents illegal deletions and respects text editing state (`edit.rs:142-162`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        E["edit.rs"]
        REID["reid(): fresh IDs for layers and properties"]
        RLC["relink_copies(): adjust parent & matte references"]
        Undo["undo()/redo()"]
    end

    subnl["Natural Language Space"]
        Dup["Duplicate Selected Layers"]
        UndoRedo["Undo and Redo History"]
        SelClip["Selection and Clipboard Operations"]
        Delete["Delete Layers, Keys or Properties"]

    Dup --> REID
    Dup --> RLC
    REID --> E
    RLC --> E
    Undo --> UndoRedo
    UndoRedo --> E
    SelClip --> E
    Delete --> E

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `crates/engine/src/commands/edit.rs:11-162`()

---

## 3. Animation and Keyframe Commands (`keys.*`)

The animation command family manages keyframe insertion, copying/pasting, easing, interpolation modes, and retiming of keyframe sequences.

### Implementation and Data Flow

- **Keyframe Timing and Reference Resolution:** Commands working on keys resolve `{layer, path}` pairs into `(comp, layer, property)` tuples via `prop_ref`, supporting uid or path lookups (`prop.rs:12-34`). Key times are interpreted relative to layer or composition time, with snapping to frame grid as configured, handling layer stretch factors (`prop.rs:85-125`).

- **Keyframe Interpolation and Easing:** Keyframe interpolation types include linear, hold, and bezier, with easing shapes affecting velocity and acceleration. Commands like `keys.easyEase`, `keys.easyEaseIn`, and `keys.easyEaseOut` set bezier influences and zero speed at ease points, producing smooth animation curves (`crates/engine/src/tests_timeline.rs:43-71`). Roving keys interpolated in space/time are retimed using cubic bezier inversion (`crates/engine/src/commands/anim.rs:59-135`, `crates/keyframe/src/lib.rs:176-205`).

- **Copy-Paste and Cross-Property Support:** Keyframe copy/paste preserves relative timing and interpolation curves, supports pasting keyframes into properties of compatible types (e.g., scalar to scalar, vector to vector), and clamps pasted keys within comp duration. Pastes offset keys relative to the current time indicator in the session state (`crates/engine/src/tests_timeline.rs:73-109`).

- **Keyframe Velocity and Curve Adjustment:** Velocity easing adjustments change the influence and speed handles on keyframe bezier curves, respecting user commands and allowing weighted temporal interpolation.

```mermaid
graph TD
    subcode["Code Entity Space"]
        PROP["prop.rs: prop_ref(), key_time()"]
        ANIM["anim.rs: keys.paste(), retime_roving()"]
        KF["keyframe/src/lib.rs: Keyframe, Interp, Ease"]
        SOLVE["keyframe/src/lib.rs: solve_u()"]
    end

    subnl["Natural Language Space"]
        Ref["Resolve Property Reference"]
        Insert["Insert and Paste Keyframes"]
        Ease["Set Keyframe Easing (Easy Ease)"]
        Retime["Retime Roving Keys with Bezier Inversion"]

    Ref --> PROP
    Insert --> ANIM
    Ease --> KF
    Retime --> SOLVE
    ANIM --> KF
    KF --> SOLVE

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `crates/engine/src/commands/prop.rs:12-153`, `crates/engine/src/commands/animation.rs:1-151`, `crates/engine/src/tests_timeline.rs:43-109` (partial), `crates/keyframe/src/lib.rs:176-205`()

---

## 4. Time Command Family (`time.*`)

The `time.*` command family manages Current Time Indicator (CTI) positioning, stepping through frames or keyframes, and navigation to composition or layer time boundaries.

### Implementation and Data Flow

- **CTI Report and Display:** The `time.report` command returns current CTI time in seconds, frame index, and a formatted display string based on project settings for timecode, frames, or film feet + frames (`crates/engine/src/commands/time.rs:10-29`).

- **CTI Set and Step:** `time.set` interprets parameters for absolute time via seconds, frame number, or timecode string and updates the CTI accordingly. `time.step` moves the CTI by a specified number of frames, advancing or rewinding the timeline (`time.rs:65-88`).

- **Navigation (`time.go`):** Allows the CTI to jump to various logical points such as composition start/end, work area start/end, in/out points of selected layers, or to the next/previous keyframe or marker. It aggregates candidate times from relevant layers and comp markers, then selects the closest match forward or backward (`crates/engine/src/commands/time.rs:90-141`). 

- **Work Area Navigation:** The work area defines a subrange within the composition for focused editing or rendering. The time navigation commands respect the work area boundaries to assist presets and playback control.

```mermaid
graph TD
    subcode["Code Entity Space"]
        TIME["time.rs"]
        STEPTO["step_to()"]
    end

    subnl["Natural Language Space"]
        CTIReport["Report Current Time Indicator"]
        CTISet["Set CTI (by timecode, frame, or seconds)"]
        Step["Step CTI by Frames"]
        GoTo["Navigate to Start/End/WorkArea/Keyframes"]

    CTIReport --> TIME
    CTISet --> TIME
    Step --> TIME
    GoTo --> TIME
    TIME --> STEPTO
    STEPTO --> GoTo

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `crates/engine/src/commands/time.rs:10-141`()

---

# Summary

This leaf page documented four key command families in effectcraft-engine:

- `layer.*` managing layers, parenting, track mattes, and layer switches,
- `edit.*` encompassing undo/redo, clipboard, duplication, and deletion,
- `keys.*` handling keyframe editing, copying, easing, and retiming,
- `time.*` enabling CTI management and timeline navigation.

The implementation ties closely to core data structures like `Layer`, `LayerId`, `Property`, and time models based on `Tick`. Command handlers leverage session edit transactions (`Session::edit`) to maintain immutable undo snapshots and uphold project consistency. The diagrams map natural user operations to their corresponding code entity implementations, clarifying data flow and how commands interoperate at runtime.

Sources:  
`crates/engine/src/commands/layer.rs:27-156`  
`crates/engine/src/commands/edit.rs:11-162`  
`crates/engine/src/commands/prop.rs:12-153`  
`crates/engine/src/commands/animation.rs:1-151`  
`crates/engine/src/tests_timeline.rs:43-109`  
`crates/keyframe/src/lib.rs:176-205`  
`crates/engine/src/commands/time.rs:10-141`  
`crates/engine/src/tests_menu_cmds.rs:41-134`  
`crates/project/src/lib.rs`

---

