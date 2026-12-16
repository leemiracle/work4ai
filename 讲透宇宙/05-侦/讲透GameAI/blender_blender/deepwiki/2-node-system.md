<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 2 Node System · fetched 2026-11-12 -->

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_operators/node.py
- scripts/startup/bl_ui/node_add_menu.py
- scripts/startup/bl_ui/node_add_menu_compositor.py
- scripts/startup/bl_ui/node_add_menu_geometry.py
- scripts/startup/bl_ui/node_add_menu_shader.py
- scripts/startup/bl_ui/space_node.py
- source/blender/blenkernel/BKE_node.hh
- source/blender/blenkernel/BKE_node_tree_interface.hh
- source/blender/blenkernel/BKE_node_tree_interface_convert.hh
- source/blender/blenkernel/CMakeLists.txt
- source/blender/blenkernel/intern/node.cc
- source/blender/blenkernel/intern/node_tree_interface.cc
- source/blender/blenkernel/intern/node_tree_structure_type_inferencing.cc
- source/blender/editors/include/ED_node.hh
- source/blender/editors/interface/templates/interface_template_node_tree_interface.cc
- source/blender/editors/space_node/node_add.cc
- source/blender/editors/space_node/node_copy_util.cc
- source/blender/editors/space_node/node_group.cc
- source/blender/editors/space_node/node_intern.hh
- source/blender/editors/space_node/node_ops.cc
- source/blender/editors/space_node/node_relationships.cc
- source/blender/editors/space_node/node_tree_interface_ui.cc
- source/blender/editors/transform/transform_convert_node.cc
- source/blender/makesdna/DNA_node_tree_interface_types.h
- source/blender/makesdna/DNA_node_types.h
- source/blender/makesrna/intern/rna_node_socket.cc
- source/blender/makesrna/intern/rna_node_tree_interface.cc
- source/blender/makesrna/intern/rna_nodetree.cc
- source/blender/nodes/CMakeLists.txt
- source/blender/nodes/NOD_register.hh
- source/blender/nodes/NOD_socket.hh
- source/blender/nodes/composite/node_composite_tree.cc
- source/blender/nodes/function/CMakeLists.txt
- source/blender/nodes/geometry/CMakeLists.txt
- source/blender/nodes/intern/node_common.cc
- source/blender/nodes/intern/node_register.cc
- source/blender/nodes/intern/node_socket.cc
- tests/files/node_group/node_copy_operators.blend
- tests/python/bl_node_copy_operators.py

</details>



This page provides an overview of Blender's node-based systems, covering the fundamental architecture, data structures, and evaluation mechanisms shared by all node tree types (Shader, Compositor, Geometry Nodes, and Texture). For details on core data structures and versioning, see [Node Tree Core and Versioning](#2.1). For information on the node editor UI and execution engines, see [Node Editor and Execution](#2.2).

## Overview

Blender's node system provides a graph-based dataflow programming interface used across multiple domains: shader networks (materials, world, lights), compositing, geometry procedural generation, and texture generation. The system consists of persistent DNA data structures, runtime caches for performance, a change propagation system, and domain-specific evaluation engines.

## Node Tree Types

Blender supports four primary node tree types, each with domain-specific functionality. These are defined by the `bNodeTreeType` structure.

| Tree Type | Identifier | Purpose | Evaluation Context |
|-----------|-----------|---------|-------------------|
| Shader | `NTREE_SHADER` | Material/world/light shading | GPU compilation via `GPU_material.h` |
| Compositor | `NTREE_COMPOSIT` | Image compositing | CPU/GPU via Realtime Compositor |
| Geometry | `NTREE_GEOMETRY` | Procedural geometry generation | Lazy function evaluation |
| Texture | `NTREE_TEXTURE` | Procedural texture generation | Legacy texture evaluation |

Sources: [source/blender/makesdna/DNA_node_types.h:268-277](), [source/blender/makesrna/intern/rna_nodetree.cc:49-75](), [source/blender/editors/space_node/node_add.cc:135-154]()

## Core Data Architecture

The node system uses a dual-layer architecture: persistent DNA structures for file storage and runtime structures for cached computed state.

Title: DNA to Runtime Relationship
```mermaid
graph TB
    subgraph "DNA Layer - Persistent (DNA_node_types.h)"
        bNodeTree["bNodeTree<br/>- nodes: ListBase<br/>- links: ListBase<br/>- tree_interface"]
        bNode["bNode<br/>- identifier<br/>- inputs/outputs<br/>- storage<br/>- location[2]"]
        bNodeSocket["bNodeSocket<br/>- type: eNodeSocketDatatype<br/>- default_value<br/>- link: bNodeLink*"]
        bNodeLink["bNodeLink<br/>- fromnode/fromsock<br/>- tonode/tosock"]
    end
    
    subgraph "Runtime Layer - Computed (BKE_node_runtime.hh)"
        bNodeTreeRuntime["bNodeTreeRuntime<br/>- nodes_by_id<br/>- topology_cache<br/>- field_inferencing_interface<br/>- previews"]
        bNodeRuntime["bNodeRuntime<br/>- index_in_tree<br/>- declaration<br/>- changed_flags"]
        bNodeSocketRuntime["bNodeSocketRuntime<br/>- location[2]<br/>- total_inputs<br/>- declaration"]
    end
    
    bNodeTree --> bNode
    bNodeTree --> bNodeLink
    bNode --> bNodeSocket
    bNodeLink --> bNodeSocket
    
    bNodeTree -. "runtime" .-> bNodeTreeRuntime
    bNode -. "runtime" .-> bNodeRuntime
    bNodeSocket -. "runtime" .-> bNodeSocketRuntime
```

Sources: [source/blender/makesdna/DNA_node_types.h:442-1083](), [source/blender/blenkernel/intern/node.cc:144-151](), [source/blender/blenkernel/BKE_node.hh:1-50]()

### Socket Data Types

Sockets support diverse data types for different node tree domains, defined in the `eNodeSocketDatatype` enum. These are used to determine visual representation (colors/shapes) and execution compatibility.

Title: Socket Type System
```mermaid
graph LR
    subgraph "Generic Types (eNodeSocketDatatype)"
        SOCK_FLOAT["SOCK_FLOAT"]
        SOCK_VECTOR["SOCK_VECTOR"]
        SOCK_RGBA["SOCK_RGBA"]
        SOCK_INT["SOCK_INT"]
        SOCK_BOOLEAN["SOCK_BOOLEAN"]
        SOCK_STRING["SOCK_STRING"]
    end
    
    subgraph "Geometry Types"
        SOCK_GEOMETRY["SOCK_GEOMETRY"]
        SOCK_OBJECT["SOCK_OBJECT"]
        SOCK_COLLECTION["SOCK_COLLECTION"]
        SOCK_MATERIAL["SOCK_MATERIAL"]
    end
    
    subgraph "Shader Types"
        SOCK_SHADER["SOCK_SHADER"]
        SOCK_CLOSURE["SOCK_CLOSURE"]
    end
    
    subgraph "Special Types"
        SOCK_ROTATION["SOCK_ROTATION"]
        SOCK_MATRIX["SOCK_MATRIX"]
        SOCK_MENU["SOCK_MENU"]
        SOCK_BUNDLE["SOCK_BUNDLE"]
    end
```

Sources: [source/blender/makesdna/DNA_node_types.h:88-115](), [source/blender/makesrna/intern/rna_nodetree.cc:54-79]()

## Update and Change Propagation System

The node system uses a deferred tag-and-update approach for efficient recalculation. Changes are tagged via `BKE_ntree_update_tag_*` and processed in batches during `BKE_ntree_update_main()`.

Title: Update System Flow
```mermaid
graph TD
    Change["User Modification<br/>(via RNA/Operators)"] --> Tag["BKE_ntree_update_tag_*<br/>Set changed flags"]
    Tag --> FlagNode["NODE_UPDATE_ID<br/>NODE_UPDATE"]
    FlagNode --> MainUpdate["BKE_ntree_update_main<br/>(BKE_node_tree_update.hh)"]
    
    MainUpdate --> IterTrees["Iterate tagged trees<br/>ntree_update_single"]
    
    IterTrees --> SyncSockets["Sync socket declarations<br/>node_verify_sockets"]
    SyncSockets --> UpdateLinks["Update link validity<br/>ntree_update_link_socket"]
    UpdateLinks --> RebuildCaches["Rebuild topology cache<br/>ensure_topology_cache"]
    RebuildCaches --> Inferencing["Field/structure type<br/>inferencing"]
    Inferencing --> RefLifetimes["Reference lifetimes<br/>calculation"]
    RefLifetimes --> Notify["Send notifiers<br/>WM_main_add_notifier"]
    
    Notify --> Evaluation["Evaluation Systems<br/>(Geometry/Compositor/Shader)"]
```

Sources: [source/blender/blenkernel/intern/node_tree_update.cc:1-1500](), [source/blender/blenkernel/intern/node.cc:77-78]()

## Runtime Caching Systems

The node system maintains several runtime caches for performance optimization, stored primarily within `bNodeTreeRuntime`.

Title: Runtime Cache Architecture
```mermaid
graph TB
    subgraph "bNodeTreeRuntime Caches (intern/node.cc)"
        NodesById["nodes_by_id<br/>Map<int, bNode*><br/>Fast node lookup"]
        TopologyCache["topology_cache<br/>Parent/child relationships<br/>Direct links"]
        FieldInference["field_inferencing_interface<br/>Field input/output dependencies"]
        StructureType["structure_type_interface<br/>Bundle type information"]
        Previews["previews<br/>Map<bNode*, PreviewImage*>"]
        RefLifetimes["reference_lifetimes_info<br/>Memory management data"]
    end
    
    subgraph "Geometry Nodes Specific"
        LazyFunction["lazy_function_graph<br/>Compiled execution graph"]
        GizmoDeps["gizmo_dependencies<br/>Active gizmos"]
        GeoDeps["geometry_nodes_eval_dependencies<br/>ID dependencies"]
    end
    
    TopologyCache --> FieldInference
    TopologyCache --> StructureType
    FieldInference --> LazyFunction
    StructureType --> LazyFunction
```

Sources: [source/blender/blenkernel/intern/node.cc:148-151](), [source/blender/blenkernel/intern/node_tree_update.cc:200-800]()

## Node Declaration System

Nodes use a declaration system to define their interface programmatically. The `bNodeType` contains a `build_declaration_fn` that populates a `NodeDeclaration`.

Title: Node Declaration Architecture
```mermaid
graph LR
    NodeType["bNodeType<br/>Static node type info"] --> BuildDecl["build_declaration_fn<br/>Called once per type"]
    BuildDecl --> NodeDeclaration["NodeDeclaration<br/>- inputs/outputs<br/>- panels<br/>- is_function_node"]
    
    NodeDeclaration --> SocketDecl["SocketDeclaration<br/>- name, identifier<br/>- in_out, hide_value<br/>- custom_draw_fn"]
    
    NodeDeclaration --> PanelDecl["PanelDeclaration<br/>- identifier<br/>- collapsed default<br/>- items"]
    
    NodeInstance["bNode instance"] -. "uses" .-> NodeDeclaration
    NodeInstance --> RuntimeSockets["Runtime bNodeSocket list<br/>Synced from declaration"]
```

Sources: [source/blender/blenkernel/intern/node.cc:104-124](), [source/blender/blenkernel/intern/node_tree_update.cc:400-600]()

## Evaluation Systems Overview

Each node tree type has a specialized evaluation system:

### Shader Nodes
- Compiled to GPU shaders via `GPU_material_from_nodetree()`.
- Uses `GPUMaterial` and `GPUNodeStack` for shader graph compilation.
- Previews can be enabled experimentally via `use_shader_node_previews`. For details, see [Node Editor and Execution](#2.2).

Sources: [source/blender/makesrna/intern/rna_nodetree.cc:93-100](), [scripts/startup/bl_ui/node_add_menu_shader.py:19-29]()

### Compositor Nodes
- Realtime compositor uses `RE_compositor_execute()` with render backend.
- Per-node execution profiling via `compositor::Profiler` is tracked in `TreeDrawContext`. For details, see [Node Editor and Execution](#2.2).

Sources: [scripts/startup/bl_ui/node_add_menu_compositor.py:12-35](), [source/blender/nodes/composite/node_composite_tree.cc:1-100]()

### Geometry Nodes
- Lazy function graph evaluation via `NOD_geometry_nodes_lazy_function.hh`.
- Supports simulation zones, repeat zones, and field evaluation.
- Viewer nodes are active based on the specific path in the node group hierarchy. For details, see [Node Editor and Execution](#2.2).

Sources: [source/blender/blenkernel/intern/node.cc:91-102](), [source/blender/nodes/geometry/CMakeLists.txt:32-192](), [scripts/startup/bl_ui/node_add_menu_geometry.py:13-170]()

## RNA Interface and Scripting

The RNA system provides Python API access and UI property exposure. All node modifications through Python or the UI trigger RNA update callbacks.

Title: RNA Integration
```mermaid
graph TB
    RNANodeTree["RNA_NodeTree (rna_nodetree.cc)<br/>- nodes collection<br/>- links collection<br/>- interface"] --> PropertyGet["Property getters/setters<br/>rna_Node_*"]
    
    PropertyGet --> UpdateCallback["Update callbacks<br/>rna_Node_update<br/>rna_NodeTree_update"]
    
    UpdateCallback --> TagUpdate["BKE_ntree_update_tag_*"]
    
    Python["Python API<br/>bpy.data.node_groups"] --> RNANodeTree
    UI["UI Property Widgets<br/>layout.prop()"] --> RNANodeTree
    
    RNANodeTree --> DNAData["DNA bNodeTree<br/>Persistent data"]
```

Sources: [source/blender/makesrna/intern/rna_nodetree.cc:1-100](), [source/blender/makesrna/intern/rna_node_tree_interface.cc:1-100](), [source/blender/makesrna/intern/rna_node_socket.cc:1-100]()

## Node Editor Integration

The `SpaceNode` editor provides visual node graph editing. It maintains a tree path stack for navigating into and out of node groups. For details, see [Node Editor and Execution](#2.2).

| Component | Purpose |
|-----------|---------|
| `SpaceNode` | Editor space data, tree path stack (`treepath`) |
| `bNodeTreePath` | Navigation breadcrumbs for nested groups |
| `TreeDrawContext` | Cached info for drawing (previews, labels, logs) |
| `node_draw.cc` | Node/socket rendering and UI layout |

Sources: [scripts/startup/bl_ui/space_node.py:41-177](), [source/blender/editors/space_node/node_group.cc:62-129](), [source/blender/makesdna/DNA_node_types.h:203-245]()

## Versioning System

Node tree versioning handles file format changes across Blender versions. This includes splitting system properties from user properties and handling attribute renames. For details, see [Node Tree Core and Versioning](#2.1).

- **Subversioning**: Blender uses `BLENDER_FILE_VERSION` and `BLENDER_FILE_SUBVERSION` to track format changes.
- **System Properties**: Recent versions implement a split between `node.prop` and `node.system_properties` to separate user data from engine-managed properties.
- **Node Specifics**: Versioning code handles specific node updates, such as Glare node clamp inputs or Star node option changes.

Sources: [source/blender/blenkernel/intern/node.cc:21-22](), [source/blender/blenkernel/intern/node.cc:152-215]()

---

