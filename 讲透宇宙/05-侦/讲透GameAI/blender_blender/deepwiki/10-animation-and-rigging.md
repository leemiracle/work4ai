<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 10 Animation and Rigging · fetched 2026-11-12 -->

# Animation and Rigging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/animrig/ANIM_action.hh
- source/blender/animrig/ANIM_action_iterators.hh
- source/blender/animrig/ANIM_action_legacy.hh
- source/blender/animrig/ANIM_animdata.hh
- source/blender/animrig/intern/action.cc
- source/blender/animrig/intern/action_iterators.cc
- source/blender/animrig/intern/action_iterators_test.cc
- source/blender/animrig/intern/action_legacy.cc
- source/blender/animrig/intern/action_legacy_test.cc
- source/blender/animrig/intern/action_test.cc
- source/blender/animrig/intern/animdata.cc
- source/blender/animrig/intern/keyframing.cc
- source/blender/animrig/intern/pose.cc
- source/blender/blenkernel/BKE_animsys.hh
- source/blender/blenkernel/BKE_fcurve.hh
- source/blender/blenkernel/BKE_fcurve_driver.h
- source/blender/blenkernel/intern/action_bones.cc
- source/blender/blenkernel/intern/action_mirror.cc
- source/blender/blenkernel/intern/anim_data.cc
- source/blender/blenkernel/intern/anim_sys.cc
- source/blender/blenkernel/intern/fcurve.cc
- source/blender/blenkernel/intern/fcurve_driver.cc
- source/blender/blenkernel/intern/fmodifier.cc
- source/blender/blenlib/BLI_listbase.hh
- source/blender/editors/animation/anim_draw_test.cc
- source/blender/editors/animation/fmodifier_ui.cc
- source/blender/editors/animation/keyingsets.cc
- source/blender/editors/armature/armature_add.cc
- source/blender/editors/armature/armature_naming.cc
- source/blender/editors/armature/armature_ops.cc
- source/blender/editors/armature/armature_relations.cc
- source/blender/editors/curve/editcurve.cc
- source/blender/editors/interface/interface_ops_test.cc
- source/blender/editors/interface/templates/interface_template_preview.cc
- source/blender/editors/space_graph/graph_buttons.cc
- source/blender/editors/space_graph/graph_draw.cc
- source/blender/makesdna/DNA_anim_enums.h
- source/blender/makesdna/DNA_anim_types.h
- source/blender/python/intern/bpy_rna_driver.cc

</details>



This page provides a high-level overview of Blender's animation and rigging subsystems. It covers the data structures that store animation (`bAction`, `FCurve`), the evaluation pipeline driven by the dependency graph (`Depsgraph`), and the rigging systems (`Armature`, `bPoseChannel`) that allow for complex character deformation and movement.

As a PARENT page, this document outlines the high-level architecture and links to child pages for deep technical details:
- For data models, keyframing, and channel filtering, see [Animation Data and Actions](#10.1).
- For dependency graph evaluation and DAG construction, see [Dependency Graph](#10.2).
- For armature data, pose evaluation, and transform tools, see [Armatures, Posing and Objects](#10.3).

---

## Core Animation Data Model

Blender's animation system is built around the `AnimData` (`adt`) structure. Any ID data-block that can be animated (Objects, Materials, Lights, etc.) contains a pointer to an `AnimData` block [source/blender/blenkernel/intern/anim_data.cc:93-105](). This block serves as the central hub for an ID's animation, linking it to Actions, Drivers, and NLA tracks.

### Key Entities

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Animation Data** | `AnimData` | The container for all animation-related data for a specific ID [source/blender/blenkernel/intern/anim_data.cc:115-128](). |
| **Action** | `bAction` | A reusable data-block containing animation channels (`FCurve`) or layered strip data [source/blender/blenkernel/intern/anim_data.cc:135-162](). |
| **F-Curve** | `FCurve` | Represents the animation of a single RNA property over time using keyframes [source/blender/blenkernel/intern/fcurve.cc:66-71](). |
| **Keyframe** | `BezTriple` | A point in time with a value and handles for interpolation. |
| **F-Modifier** | `FModifier` | Modifiers applied to F-Curves for procedural repetition, noise, or extrapolation [source/blender/blenkernel/BKE_fcurve.hh:147-159](). |

For details on the data structures and the keyframing API, see [Animation Data and Actions](#10.1).

Sources: [source/blender/blenkernel/intern/anim_data.cc:69-131](), [source/blender/blenkernel/intern/fcurve.cc:66-118](), [source/blender/blenkernel/BKE_fcurve.hh:147-159]().

---

## Evaluation Pipeline

The animation evaluation pipeline calculates the state of the scene at any given time. This process is driven by the **Dependency Graph (Depsgraph)**, which ensures that data-blocks are updated in the correct order based on their relationships. Evaluation is triggered by changes in the scene frame or data edits via tagging [source/blender/blenkernel/intern/anim_data.cc:157-160]().

### Code-to-Entity Mapping: Evaluation Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        Time["Current Frame / Scrubbing"]
        AnimEval["Animation Evaluation"]
        RigEval["Rigging/Pose Evaluation"]
    end

    subgraph "Code Entity Space"
        DEG["DEG_id_tag_update(ID_RECALC_ANIMATION)"]
        Animsys["BKE_animsys_eval_context_construct()"]
        DriverMap["BKE_animdata_build_driver_target_map()"]
        ActionFix["BKE_action_fix_paths_rename()"]
    end

    Time --> DEG
    DEG --> Animsys
    AnimEval --> Animsys
    Animsys --> DriverMap
    RigEval --> ActionFix
```

For details on how Blender builds the dependency graph and schedules updates, see [Dependency Graph](#10.2).

Sources: [source/blender/blenkernel/intern/anim_data.cc:153-161](), [source/blender/blenkernel/BKE_animsys.hh:50-64](), [source/blender/editors/armature/armature_relations.cc:160-163]().

---

## Rigging and Armatures

Rigging revolves around the `bArmature` object and its associated pose data. Armatures consist of `EditBone` (static definition used in Edit Mode) and `bPoseChannel` (runtime animated state) [source/blender/editors/armature/armature_add.cc:65-104]().

### Armature and Pose Components

*   **Bones:** Defined as `Bone` for the rest state and `bPoseChannel` for the evaluated pose state.
*   **Edit Bones:** `EditBone` structures are used exclusively in Edit Mode for defining the rig hierarchy and rest positions [source/blender/editors/armature/armature_add.cc:65-104]().
*   **Constraints:** Logic layers that modify bone transforms (e.g., IK, Action constraints). Constraints are evaluated during the pose update cycle and handle path remapping on rename [source/blender/editors/armature/armature_relations.cc:74-128]().
*   **Bone Collections:** Groups for organizing and controlling visibility and assignments of edit bones [source/blender/editors/armature/armature_add.cc:125-127]().

For details on pose evaluation, bone tools, object relations, and transforms, see [Armatures, Posing and Objects](#10.3).

Sources: [source/blender/editors/armature/armature_add.cc:65-130](), [source/blender/editors/armature/armature_relations.cc:74-128]().

---

## Animation Editors and UI

The animation system is exposed through specialized editors such as the Graph Editor (`SPACE_GRAPH`), Dopesheet (`SPACE_ACTION`), and NLA Editor (`SPACE_NLA`) [source/blender/editors/animation/fmodifier_ui.cc:61-78]().

### Code-to-Entity Mapping: Animation Context and Modifiers

```mermaid
graph LR
    subgraph "UI Space"
        Graph["SpaceGraph (Graph Editor)"]
        Nla["SpaceNla (NLA Editor)"]
    end

    subgraph "Abstraction Layer"
        GraphContext["ANIM_graph_context_fcurve()"]
        NlaContext["ANIM_nla_context_strip()"]
    end

    subgraph "Data Layer"
        FCurve["FCurve"]
        Modifiers["ListBaseT<FModifier>"]
        Strip["NlaStrip"]
    end

    Graph --> GraphContext
    Nla --> NlaContext
    GraphContext --> FCurve
    FCurve --> Modifiers
    NlaContext --> Strip
    Strip --> Modifiers
```

Sources: [source/blender/editors/animation/fmodifier_ui.cc:61-78](), [source/blender/editors/space_graph/graph_buttons.cc:97-105]().

---

## Python API Integration

The animation system is heavily exposed to Python via RNA:
*   **Action Management:** Scripts manage Actions through data collections and assignment helpers [source/blender/blenkernel/intern/anim_data.cc:135-162]().
*   **Path Resolution:** Animation data uses RNA paths parsed via `ParsedRNAPath` to identify properties [source/blender/blenkernel/intern/fcurve.cc:174-200]().
*   **Keying Sets:** The `KeyingSet` and `KS_Path` systems allow grouping multiple properties for batch keyframe insertion [source/blender/blenkernel/intern/anim_sys.cc:87-133]().

Sources: [source/blender/blenkernel/intern/anim_data.cc:135-162](), [source/blender/blenkernel/intern/fcurve.cc:174-200](), [source/blender/blenkernel/intern/anim_sys.cc:87-133]().

---

