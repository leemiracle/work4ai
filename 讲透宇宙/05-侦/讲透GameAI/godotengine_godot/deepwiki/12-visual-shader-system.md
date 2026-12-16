<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 12 Visual Shader System · fetched 2026-11-12 -->

# Visual Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/classes/GraphEdit.xml
- doc/classes/GraphNode.xml
- scene/gui/graph_edit.cpp
- scene/gui/graph_edit.h
- scene/gui/graph_node.cpp
- scene/gui/graph_node.h

</details>



This page provides an overview of the visual node-based shader system: the `VisualShader` resource, the `VisualShaderNode` hierarchy, the graph data model, and how the graph is compiled to GLSL. For information on the text-based shader language and its compiler, see [Shader Language & Compiler](#7.4). For the rendering pipelines that consume the resulting `Shader` code, see [Scene Rendering Pipelines](#7.3).

---

## Purpose and Scope

The Visual Shader System allows users to construct shaders by connecting nodes in a directed acyclic graph (DAG) rather than writing GLSL by hand. The graph is stored in a `VisualShader` resource. When the graph changes, `VisualShader` generates a complete GLSL text shader and submits it to the rendering backend.

The system comprises:
- The `VisualShader` resource (graph container and code generator).
- The `VisualShaderNode` base class and all concrete node types.
- The `VisualShaderNodeCustom` extension point for scripted nodes.
- Specialized node sets for particles and signed-distance field (SDF) logic.

Sources: [scene/gui/graph_edit.cpp:31-52](), [scene/gui/graph_node.cpp:42-92]()

---

## Architecture Overview

The system bridges high-level graph resources with the low-level rendering server. The editor uses `GraphEdit` (`[scene/gui/graph_edit.h:113-137]()`) and `GraphNode` (`[scene/gui/graph_node.h:37-56]()`) components to provide the user interface for manipulating these resources.

**Figure: High-level system structure**

```mermaid
graph TD
  subgraph "Resource Space"
    VS["VisualShader"]
    SG["Graph Data"]
    VSN["VisualShaderNode"]
  end

  subgraph "Editor UI Space"
    GE["GraphEdit\n(scene/gui/graph_edit.h)"]
    GN["GraphNode\n(scene/gui/graph_node.h)"]
  end

  subgraph "Code Entity Space"
    RS["RenderingServer"]
    SC["ShaderCompiler"]
  end

  VS -->|"manages"| SG
  SG -->|"contains"| VSN
  GE -->|"represents"| SG
  GN -->|"represents"| VSN
  VS -->|"generates code"| SC
  SC -->|"GLSL source"| RS
```

Sources: [scene/gui/graph_edit.h:113-137](), [scene/gui/graph_node.h:37-56]()

---

## The `VisualShader` Resource

`VisualShader` inherits from `Shader`. It is the top-level object that holds the entire graph state and triggers code generation when modified. 

### Shader Mode and Type Stages

A `VisualShader` operates in a specific mode, determining available stages and the template used for GLSL generation. For details on shader modes and graph code generation pipelines, see [VisualShader Architecture](#12.1).

Sources: [scene/gui/graph_edit.cpp:1-50]()

---

## `VisualShaderNode` System

Every node in the graph is a resource that inherits from `VisualShaderNode`. The class defines the interface for port declaration and code emission, while UI representation is handled by `GraphNode` (`[scene/gui/graph_node.cpp:42-92]()`).

**Figure: VisualShaderNode interface mapped to UI code**

```mermaid
classDiagram
  class VisualShaderNode {
    +get_input_port_count()
    +get_output_port_count()
  }
  class GraphNode {
    +set_slot()
    +is_slot_enabled_left()
  }
  class GraphEdit {
    +connect_node()
    +disconnect_node()
  }
  VisualShaderNode ..> GraphNode : "Visual Representation"
  GraphEdit --> GraphNode : "Manages"
```

Sources: [scene/gui/graph_node.cpp:42-92](), [scene/gui/graph_node.h:37-56]()

For details, see [VisualShaderNode System](#12.2).

---

## Shader Code Generation

The generation pipeline converts the node graph into a flat GLSL string, which is then passed to the shader compiler. For details on graph traversal and GLSL translation, see [Shader Code Generation](#12.3).

Sources: [scene/gui/graph_edit.cpp:113-140]()

---

## Particle & SDF Nodes

Specialized nodes exist for non-spatial domains like particle simulation and signed distance fields. For details, see [Particle & SDF Nodes](#12.4).

Sources: [scene/gui/graph_edit.h:113-145]()

---

## Summary of Key Files

| File | Role |
|---|---|
| `scene/gui/graph_edit.cpp` | UI container for graph editing [scene/gui/graph_edit.cpp:1]() |
| `scene/gui/graph_node.cpp` | UI container for individual graph nodes [scene/gui/graph_node.cpp:1]() |
| `scene/gui/graph_edit.h` | Header defining `GraphEdit` [scene/gui/graph_edit.h:1]() |
| `scene/gui/graph_node.h` | Header defining `GraphNode` and slot structures [scene/gui/graph_node.h:1]() |

For further details, refer to the child pages:
- [VisualShader Architecture](#12.1)
- [VisualShaderNode System](#12.2)
- [Shader Code Generation](#12.3)
- [Particle & SDF Nodes](#12.4)

---

