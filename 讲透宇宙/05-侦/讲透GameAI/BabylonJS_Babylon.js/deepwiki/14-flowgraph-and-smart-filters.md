<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 14 FlowGraph and Smart Filters · fetched 2026-11-12 -->

# FlowGraph and Smart Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/FlowGraph/Blocks/Data/flowGraphConditionalDataBlock.ts
- packages/dev/core/src/FlowGraph/Blocks/Data/flowGraphGetVariableBlock.ts
- packages/dev/core/src/FlowGraph/Blocks/Event/flowGraphMeshPickEventBlock.ts
- packages/dev/core/src/FlowGraph/Blocks/Event/flowGraphSceneReadyEventBlock.ts
- packages/dev/core/src/FlowGraph/Blocks/Execution/flowGraphSetPropertyBlock.ts
- packages/dev/core/src/FlowGraph/Blocks/Execution/flowGraphSetVariableBlock.ts
- packages/dev/core/src/FlowGraph/flowGraph.ts
- packages/dev/core/src/FlowGraph/flowGraphBlock.ts
- packages/dev/core/src/FlowGraph/flowGraphConnection.ts
- packages/dev/core/src/FlowGraph/flowGraphContext.ts
- packages/dev/core/src/FlowGraph/flowGraphDataConnection.ts
- packages/dev/core/src/FlowGraph/flowGraphEventBlock.ts
- packages/dev/core/src/FlowGraph/flowGraphExecutionBlock.ts
- packages/dev/core/src/FlowGraph/flowGraphRichTypes.ts
- packages/dev/core/src/FlowGraph/flowGraphSignalConnection.ts

</details>



This section covers two advanced systems within Babylon.js that enable sophisticated scene interaction and post-processing capabilities:

- **FlowGraph**: A visual scripting system that composes event-driven interactive logic for scenes.
- **Smart Filters**: A post-processing composition framework that leverages visual graphs to build and customize screen-space shader effects.

These systems provide both runtime engines and editing tools to author and debug complex behaviors and visual effects. This page offers a high-level overview and links to detailed child pages.

Sources:
- [packages/dev/core/src/FlowGraph/flowGraph.ts:1-184]()

---

## FlowGraph Visual Scripting

FlowGraph is a modular, block-based visual scripting framework designed to author interactive scene behaviors without needing traditional code. It supports event-driven programming by connecting various blocks representing actions, events, and data operations.

### Core Concepts

- **FlowGraph**: Represents a container of blocks and connections that define scripted logic. Each graph has a unique identifier and can be started, paused, or stopped via a runtime API [packages/dev/core/src/FlowGraph/flowGraph.ts:109-184]().
- **FlowGraphCoordinator**: Acts as a global manager for all graphs within a scene, coordinating event distribution and lifecycle management of the graphs [packages/dev/core/src/FlowGraph/flowGraph.ts:183-191]().
- **FlowGraphContext**: Encapsulates the runtime state and execution environment for an instance of a running graph, including variable storage, connection values, and debugging features such as breakpoints and stepping [packages/dev/core/src/FlowGraph/flowGraphContext.ts:83-163]().
- **FlowGraphBlock**: The building blocks of the graph represent encapsulated functionality. These include:
  - **Event Blocks**: Listen for scene events (e.g. scene ready, mesh pick) and trigger execution flows [packages/dev/core/src/FlowGraph/flowGraphEventBlock.ts:10-93]().
  - **Execution Blocks**: Perform logic or side effects in reaction to signals [packages/dev/core/src/FlowGraph/flowGraphExecutionBlock.ts:10-27]().
  - **Data Blocks**: Manage data inputs/outputs and flow calculations [packages/dev/core/src/FlowGraph/flowGraphBlock.ts:56-101]().
- **Connections**:
  - Data flow is managed using `FlowGraphDataConnection` objects which carry typed values between blocks [packages/dev/core/src/FlowGraph/flowGraphDataConnection.ts:1-8]().
  - Execution flow is handled by `FlowGraphSignalConnection` which triggers the activation of connected blocks [packages/dev/core/src/FlowGraph/flowGraphSignalConnection.ts:1-8]().

### Integration with glTF and Scene Objects

FlowGraph provides tight integration with Babylon.js scenes and the glTF ecosystem, especially supporting the `KHR_interactivity` extension, enabling interactive logic embedded directly inside glTF assets [packages/dev/core/src/FlowGraph/flowGraph.ts:101-107](). It supports a path-based object resolution approach to access scene elements dynamically during execution.

### Runtime and Editing

The system exposes an observable that tracks graph state changes and supports rich debugging interfaces including breakpoints and step execution. A dedicated visual editor can be launched from within Babylon.js environments or embedded web applications [packages/dev/core/src/FlowGraph/flowGraph.ts:30-151]().

### FlowGraph System Overview Diagram

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Event["'When I click this mesh'"]
        Logic["'If health < 0 then Set Property'"]
        State["'Current Variable Value'"]
    end

    subgraph "Code_Entity_Space"
        FGMEB["FlowGraphMeshPickEventBlock"]
        FGSPB["FlowGraphSetPropertyBlock"]
        FGC["FlowGraphContext"]
        FGDC["FlowGraphDataConnection"]
        FGSC["FlowGraphSignalConnection"]
        FGCoord["FlowGraphCoordinator"]
    end

    Event --> FGMEB
    Logic --> FGSPB
    State --> FGC
    FGMEB -- "triggers" --> FGSC
    FGSPB -- "reads/writes" --> FGDC
    FGCoord -- "manages" --> FGC
    FGCoord -- "manages" --> FGMEB
    FGCoord -- "manages" --> FGSPB
```

Sources:
- [packages/dev/core/src/FlowGraph/flowGraph.ts:30-191]()
- [packages/dev/core/src/FlowGraph/flowGraphContext.ts:83-163]()
- [packages/dev/core/src/FlowGraph/flowGraphBlock.ts:56-101]()
- [packages/dev/core/src/FlowGraph/flowGraphExecutionBlock.ts:10-27]()
- [packages/dev/core/src/FlowGraph/flowGraphEventBlock.ts:10-93]()
- [packages/dev/core/src/FlowGraph/flowGraphDataConnection.ts:1-8]()
- [packages/dev/core/src/FlowGraph/flowGraphSignalConnection.ts:1-8]()

| Concept | Code Entity | Description |
|---|---|---|
| Execution Entry | `FlowGraphMeshPickEventBlock` | Event block listening to mesh pick events to trigger flow logic [packages/dev/core/src/FlowGraph/Blocks/Event/flowGraphMeshPickEventBlock.ts:1-8]() |
| Property Modification | `FlowGraphSetPropertyBlock` | Execution block to set properties on scene objects [packages/dev/core/src/FlowGraph/Blocks/Execution/flowGraphSetPropertyBlock.ts:1-8]() |
| Runtime State | `FlowGraphContext` | Executes graph, holds variables, connection values, supports debugging [packages/dev/core/src/FlowGraph/flowGraphContext.ts:83-163]() |
| Data Flow Management | `FlowGraphDataConnection` | Handles data inputs/outputs with support for types and defaults [packages/dev/core/src/FlowGraph/flowGraphDataConnection.ts:1-8]() |
| Event Coordination | `FlowGraphCoordinator` | Manages lifecycle and event dispatch for all graphs in scene [packages/dev/core/src/FlowGraph/flowGraph.ts:183-191]() |
| Scene Lifecycle Events | `FlowGraphSceneReadyEventBlock` | Event block triggered when scene becomes ready [packages/dev/core/src/FlowGraph/Blocks/Event/flowGraphSceneReadyEventBlock.ts:1-8]() |

For technical details and API usage, see [FlowGraph Visual Scripting](#14.1).

Sources:
- [packages/dev/core/src/FlowGraph/Blocks/Event/flowGraphMeshPickEventBlock.ts:1-8]()
- [packages/dev/core/src/FlowGraph/Blocks/Execution/flowGraphSetPropertyBlock.ts:1-8]()
- [packages/dev/core/src/FlowGraph/flowGraphContext.ts:83-163]()
- [packages/dev/core/src/FlowGraph/flowGraphDataConnection.ts:1-8]()
- [packages/dev/core/src/FlowGraph/flowGraph.ts:183-191]()
- [packages/dev/core/src/FlowGraph/Blocks/Event/flowGraphSceneReadyEventBlock.ts:1-8]()

---

## Smart Filters

Smart Filters are a specialized system in Babylon.js built on top of the Node Material framework, optimized for defining and composing post-processing effects on rendered scenes.

### Purpose and Architecture

They enable developers and artists to visually author post-processing filter chains such as color grading, grain, blurs, or stylized effects via a node-based graph that compiles to efficient GPU shaders. This system is accessed via `@babylonjs/smart-filters` [packages/public/@babylonjs/smart-filters/package.json:1-5]().

- **Smart Filter Runtime**: Executes the visual shader graph as a full-screen pass, managing inputs (scene textures) and outputs (post-processed framebuffers).
- **Blocks Foundation**: Contains blocks designed particularly for image and texture manipulations such as texture samplers, color operations, and fragment output specification.
- **Shader Code Generation**: The visual graph compiles through the underlying Node Material compilation pipeline, generating GLSL or WGSL code for modern GPU APIs.
- **Editor and Debugger Tools**: A dedicated Smart Filters Editor offers a live interface for compositing effects, previewing results, and debugging shader behavior dynamically [packages/dev/core/src/FlowGraph/flowGraph.ts:127-151]().

### Conceptual Pipeline Diagram

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["'Apply Cinematic Grain'"]
        B["'To Linear Space'"]
    end

    subgraph "Code_Entity_Space"
        SFTB["SmartFilterTextureBlock"]
        FOB["FragmentOutputBlock"]
        NMBS["NodeMaterialBuildState"]
        SL["ShaderLanguage_GLSL_WGSL"]
        SFEditor["SmartFiltersEditor"]
    end

    A --> SFTB
    B --> FOB
    SFTB -- "provides sampler" --> NMBS
    FOB -- "defines final color" --> NMBS
    NMBS -- "emits shader code" --> SL
    SFEditor -- "visual authoring" --> SFTB
    SFEditor -- "visual authoring" --> FOB
```

Sources:
- [packages/public/@babylonjs/smart-filters/package.json:1-5]()
- [packages/dev/core/src/FlowGraph/flowGraph.ts:127-151]()

### Relationship with Node Material System

Smart Filters leverage the same robust Node Material infrastructure used for surface materials but configured specifically for screen-space image effects. They work in a mode centered around full-screen coordinates, input textures from the previous render pass, and generate final color outputs using specialized image-processing nodes.

For implementation details, blocks available, runtime usage, and editor tooling, see [Smart Filters](#14.2).

Sources:
- [packages/public/@babylonjs/smart-filters/package.json:1-5]()

---

# Summary

Together, FlowGraph and Smart Filters empower Babylon.js users to add complex interactivity and stunning visual post-processing without writing verbose code. Each system includes runtime libraries, data-driven block graphs, and dedicated graphical editors built for extensibility and debugging.

- **FlowGraph** facilitates composing interactive scene logic using events, signals, and data flow.
- **Smart Filters** allow flexible, GPU-accelerated image effects via node-based shader graphs.

For comprehensive technical details and APIs, refer to their respective child pages:

- [FlowGraph Visual Scripting](#14.1)
- [Smart Filters](#14.2)

Sources:
- [packages/dev/core/src/FlowGraph/flowGraph.ts:1-184]()
- [packages/public/@babylonjs/smart-filters/package.json:1-5]()

---

