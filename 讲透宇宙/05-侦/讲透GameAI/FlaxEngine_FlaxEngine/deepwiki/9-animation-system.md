<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 9 Animation System · fetched 2026-11-12 -->

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Surface/Archetypes/Animation.MultiBlend.cs
- Source/Editor/Surface/Archetypes/Animation.cs
- Source/Editor/Surface/Elements/EnumValue.cs
- Source/Editor/Surface/SurfaceControl.cs
- Source/Editor/Surface/Undo/EditNodeConnections.cs
- Source/Editor/Surface/VisjectSurfaceContext.Serialization.cs
- Source/Engine/Animations/Graph/AnimGraph.Base.cpp
- Source/Engine/Animations/Graph/AnimGraph.Custom.cpp
- Source/Engine/Animations/Graph/AnimGraph.cpp
- Source/Engine/Animations/Graph/AnimGraph.h
- Source/Engine/Animations/Graph/AnimGroup.Animation.cpp

</details>



The Animation System in Flax Engine provides a robust framework for character and object animation through a flexible, graph-based approach. It handles animation sampling, blending, state machines, and root motion extraction to create dynamic character movement and animation behaviors.

## Architecture Overview

The Animation System is built on several key components that work together to evaluate and apply animations to skeletal meshes. The system operates through a node-based graph evaluation model where `AnimGraphExecutor` processes `AnimGraph` assets to update `AnimGraphInstanceData`, which stores per-instance animation state.

### Core Class Hierarchy

Titles: Animation System Class Relationships
```mermaid
classDiagram
    class AnimGraph {
        +AssetReference~SkinnedModel~ BaseModel
        +uint32 Version
        +AnimGraphExecutor GraphExecutor
        +Array~AnimGraphParameter~ Parameters
        +AnimGraphNode* _rootNode
        +bool IsReady()
        +Load(ReadStream*)
    }
    
    class AnimGraphExecutor {
        +AnimGraph& _graph
        +RootMotionExtraction _rootMotionMode
        +int32 _skeletonNodesCount
        +void Update(AnimGraphInstanceData&, float)
        +Variant SampleAnimation()
        +Variant Blend()
        +void ProcessAnimation()
        +AnimGraphImpulse* GetEmptyNodes()
    }
    
    class AnimGraphNode {
        +int32 BucketIndex
        +AnimGraph* Graph
        +uint32 ID
        +uint16 TypeID
        +uint16 GroupID
        +Array~Variant~ Values
        +Array~AnimGraphBox~ Boxes
        +AdditionalData Data
        +AnimGraphImpulse* GetNodes()
    }
    
    class AnimGraphImpulse {
        +Array~Transform~ Nodes
        +Transform RootMotion
        +float Position
        +float Length
        +Transform GetNodeLocalTransformation()
        +Transform GetNodeModelTransformation()
    }
    
    class AnimGraphInstanceData {
        +uint32 Version
        +Transform RootTransform
        +Transform RootMotion
        +Array~AnimGraphParameter~ Parameters
        +Array~Bucket~ State
        +Array~Matrix~ NodesPose
        +ScriptingObject* Object
        +void Clear()
        +void ClearState()
        +void InvokeAnimEvents()
    }
    
    class AnimatedModel {
        +AssetReference~AnimationGraph~ AnimationGraph
        +AssetReference~SkinnedModel~ SkinnedModel
        +AnimGraphInstanceData GraphInstance
        +SkinnedMeshDrawData _skinningData
        +void UpdateAnimation()
        +void OnAnimationUpdated_Async()
        +void OnAnimationUpdated_Sync()
    }
    
    AnimGraph *-- AnimGraphNode
    AnimGraph --o AnimGraphExecutor
    AnimGraphExecutor --> AnimGraphInstanceData
    AnimGraphNode --> AnimGraphImpulse
    AnimGraphInstanceData o-- AnimGraphImpulse
    AnimatedModel --> AnimGraphInstanceData
    AnimatedModel --> AnimGraph
```

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:38-74]()
- [Source/Engine/Animations/Graph/AnimGraph.h:418-563]()
- [Source/Engine/Animations/Graph/AnimGraph.h:675-742]()
- [Source/Engine/Animations/Graph/AnimGraph.h:768-851]()
- [Source/Engine/Animations/Graph/AnimGraph.h:212-406]()
- [Source/Engine/Level/Actors/AnimatedModel.h:16-108]()

### Core Components

| Component | Purpose | Key Data |
|-----------|---------|----------|
| `AnimGraph` | Defines the structure of animations as a node graph | `BaseModel`, `Parameters`, `_rootNode`, `Version` |
| `AnimGraphExecutor` | Evaluates the graph to produce animated poses | `_graph`, `_rootMotionMode`, `_skeletonNodesCount` |
| `AnimGraphNode` | Individual processing nodes (samples, blends, state machines) | `TypeID`, `GroupID`, `Values`, `Boxes`, `BucketIndex` |
| `AnimGraphImpulse` | Container for skeleton node transformations | `Nodes` (Transform array), `RootMotion`, `Position`, `Length` |
| `AnimGraphInstanceData` | Per-instance runtime animation state | `Parameters`, `State` (buckets), `NodesPose`, `Version` |
| `AnimatedModel` | Actor that uses animation graphs | `AnimationGraph`, `GraphInstance`, `_skinningData` |

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:675-742]()
- [Source/Engine/Animations/Graph/AnimGraph.h:769-826]()
- [Source/Engine/Animations/Graph/AnimGraph.h:419-563]()
- [Source/Engine/Animations/Graph/AnimGraph.h:38-74]()
- [Source/Engine/Animations/Graph/AnimGraph.h:212-406]()
- [Source/Engine/Level/Actors/AnimatedModel.h:16-138]()

## Animation Graph

Animation Graphs define how animations are sampled, blended, and processed. They're structured as directed acyclic graphs where animation data flows from sources (animation clips) through processing nodes to outputs (final pose).

For details on the execution pipeline, see [Animation Graph Execution](#9.1).

### Animation Graph Nodes

Animation Graphs support various node types organized by GroupID and TypeID. The key groups are:

| GroupID | Group Name | Purpose |
|---------|------------|---------|
| 6 | Parameters | Get/set graph parameters |
| 7 | Tools | Utilities (time, curve sampling) |
| 9 | Animation | Core animation nodes |
| 13 | Custom | User-defined C# nodes |
| 16 | Function | Animation graph function calls |

#### Group 9: Animation Nodes

The main animation processing nodes:

| TypeID | Node Type | Purpose | Bucket Type |
|--------|-----------|---------|-------------|
| 1 | Output | Graph output node | None |
| 2 | Animation | Sample animation clip | `AnimationBucket` |
| 3 | Transform Bone (Local) | Modify bone in local space | None |
| 7 | Blend | Linear blend between poses | None |
| 12 | Multi Blend 1D | 1D blend space | `MultiBlendBucket` |
| 13 | Multi Blend 2D | 2D blend space | `MultiBlendBucket` |
| 20 | State | Animation state | `StateMachineBucket` |
| 21 | State Machine | State machine container | `StateMachineBucket` |

#### Node Bucket System

Many nodes require persistent state storage across frames. This is handled by the **Bucket System** ([Source/Engine/Animations/Graph/AnimGraph.h:212-287]()):

1. During graph load, nodes that require state allocate a bucket in the instance data.
2. Buckets are stored in `AnimGraphInstanceData::State` array.
3. For example, `MultiBlendBucket` stores time positions for multiple animations in a blend space ([Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:41-89]()).

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:212-287]()
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-89]()
- [Source/Editor/Surface/Archetypes/Animation.cs:16-29]()

## Blend Spaces and State Machines

Blend Spaces and State Machines provide high-level control over animation transitions and variations. For a deep dive into these systems, see [State Machines and Blending](#9.2).

### MultiBlend Implementation

The MultiBlend nodes use parameter inputs to interpolate between multiple animation clips. 
- **1D MultiBlend**: Interpolates based on a single scalar. The `MultiBlendInputs` struct ([Source/Engine/Animations/Graph/AnimGraph.h:144-155]()) and `AnimSampleData` ([Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-50]()) are used to manage the input animations and their properties. Sorting of blend points for 1D blending is handled by `SortMultiBlend1D` ([Source/Engine/Animations/Graph/AnimGraph.Base.cpp:132-137]()).
- **2D MultiBlend**: Uses triangulation to blend between points in a 2D plane ([Source/Engine/Animations/Graph/AnimGraph.Base.cpp:209-213]()).

### Animation State Machines

State Machines organize animations into states with transitions between them based on conditions. Transitions support various `AlphaBlendMode` types and durations ([Source/Engine/Animations/Graph/AnimGraph.h:121-164]()). The `AnimGraphStateTransition` class ([Source/Engine/Animations/Graph/AnimGraph.h:158-203]()) defines the properties of a transition, including its destination state, rule graph, flags, blend mode, and duration.

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:121-164]()
- [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:209-213]()
- [Source/Engine/Animations/Graph/AnimGraph.h:144-155]()
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-50]()
- [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:132-137]()
- [Source/Engine/Animations/Graph/AnimGraph.h:158-203]()

## Animation Sampling and Blending

The animation system samples animations at specific time positions and can blend multiple animations together with various techniques. 

### Animation Sampling Flow

Titles: Animation Sampling and Transformation Pipeline
```mermaid
flowchart TD
    Start["AnimGraphExecutor::Update"] --> CalcPos["AnimSampleData::BeforeSample"]
    CalcPos --> ProcessAnim["AnimGraphExecutor::ProcessAnimation"]
    ProcessAnim --> GetMapping["SkinnedModel::SkeletonMapping"]
    GetMapping --> SampleChannels["Evaluate Animation Channels"]
    SampleChannels --> BlendMode{"Blend Mode?"}
    BlendMode -->|Override| Replace["dstNode = srcNode * weight"]
    BlendMode -->|Add| Add["BlendAdditiveWeightedRotation"]
    Replace --> RootMotion["RootMotionExtraction"]
    Add --> RootMotion
    RootMotion --> Events["AnimGraphInstanceData::InvokeAnimEvents"]
    Events --> Normalize["NormalizeRotations"]
```

Sources:
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:41-62]()
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:93-113]()
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:116-184]()
- [Source/Engine/Animations/Graph/AnimGraph.cpp:87-110]()

### Root Motion

Root motion allows animations to drive character movement. The system supports `NoExtraction`, `Ignore`, and `Enable` modes ([Source/Engine/Animations/Graph/AnimGraph.h:100-116]()). The `RootMotionExtraction` enum defines these modes. The `AnimGraphImpulse` struct ([Source/Engine/Animations/Graph/AnimGraph.h:38-74]()) stores the extracted root motion.

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:100-116]()
- [Source/Engine/Animations/Graph/AnimGraph.h:38-74]()

## Animated Model and Components

The `AnimatedModel` actor is the primary component for rendering skinned meshes with animations. For details on skinning, components, and root motion application, see [Animated Model and Components](#9.3).

### Skinning Data Update

Skinning data is updated via `AnimatedModelRenderListExtension`, which batches bone matrix updates to the GPU using `GPUMemoryPass` ([Source/Engine/Level/Actors/AnimatedModel.cpp:28-91]()).

### Animated Model Pipeline

1. **UpdateAnimation()**: Triggered per-frame to request graph evaluation ([Source/Engine/Level/Actors/AnimatedModel.cpp:121-138]()).
2. **SetupSkinningData()**: Prepares bone buffers for the current skeleton ([Source/Engine/Level/Actors/AnimatedModel.cpp:140-151]()).
3. **PreInitSkinningData()**: Initializes the T-pose or default pose ([Source/Engine/Level/Actors/AnimatedModel.cpp:153-195]()).

Sources:
- [Source/Engine/Level/Actors/AnimatedModel.cpp:28-91]()
- [Source/Engine/Level/Actors/AnimatedModel.cpp:121-195]()
- [Source/Engine/Level/Actors/AnimatedModel.h:102-138]()

## Custom Animation Nodes

The animation system supports custom nodes written in C# to extend functionality. `AnimGraph` tracks these through `_customNodes` and registers for script reloading events to maintain graph integrity ([Source/Engine/Animations/Graph/AnimGraph.cpp:187-226]()). The `AnimGraph::InitCustomNode` function ([Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:152-213]()) handles the initialization of managed custom nodes, including fetching the C# type, methods (`Load`, `Evaluate`), and creating a managed instance. The `AnimGraphInternal_HasConnection` and `AnimGraphInternal_GetInputValue` internal calls ([Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:48-71]()) provide C# nodes access to graph connections and input values.

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.cpp:187-226]()
- [Source/Engine/Animations/Graph/AnimGraph.h:172-175]()
- [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:152-213]()
- [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:48-71]()

---

