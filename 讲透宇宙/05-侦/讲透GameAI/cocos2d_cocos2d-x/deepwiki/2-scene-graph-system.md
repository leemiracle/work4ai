<!-- source: DeepWiki mcp.deepwiki.com · repo cocos2d/cocos2d-x · page 2 Scene Graph System · fetched 2026-11-12 -->

# Scene Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCAtlasNode.cpp
- cocos/2d/CCAtlasNode.h
- cocos/2d/CCLayer.cpp
- cocos/2d/CCLayer.h
- cocos/2d/CCMotionStreak.cpp
- cocos/2d/CCMotionStreak.h
- cocos/2d/CCNode.cpp
- cocos/2d/CCNode.h
- cocos/2d/CCParallaxNode.h
- cocos/2d/CCParticleBatchNode.cpp
- cocos/2d/CCParticleBatchNode.h
- cocos/2d/CCParticleExamples.h
- cocos/2d/CCParticleSystem.cpp
- cocos/2d/CCParticleSystem.h
- cocos/2d/CCParticleSystemQuad.cpp
- cocos/2d/CCParticleSystemQuad.h
- cocos/2d/CCProgressTimer.cpp
- cocos/2d/CCProgressTimer.h
- cocos/2d/CCProtectedNode.cpp
- cocos/2d/CCScene.cpp
- cocos/2d/CCScene.h
- cocos/2d/CCSprite.cpp
- cocos/2d/CCSprite.h
- cocos/2d/CCSpriteBatchNode.cpp
- cocos/2d/CCSpriteBatchNode.h
- cocos/2d/CCTransition.cpp
- cocos/2d/CCTransition.h
- cocos/2d/CCTransitionPageTurn.cpp
- cocos/2d/CCTransitionPageTurn.h
- cocos/2d/CCTransitionProgress.cpp
- cocos/2d/CCTransitionProgress.h
- cocos/base/CCDirector.cpp
- cocos/base/CCDirector.h
- cocos/base/ccUtils.cpp
- cocos/base/ccUtils.h
- cocos/physics/CCPhysicsBody.cpp
- cocos/physics/CCPhysicsBody.h
- cocos/physics/CCPhysicsContact.cpp
- cocos/physics/CCPhysicsContact.h
- cocos/physics/CCPhysicsHelper.h
- cocos/physics/CCPhysicsJoint.cpp
- cocos/physics/CCPhysicsJoint.h
- cocos/physics/CCPhysicsShape.cpp
- cocos/physics/CCPhysicsShape.h
- cocos/physics/CCPhysicsWorld.cpp
- cocos/physics/CCPhysicsWorld.h
- cocos/renderer/CCQuadCommand.cpp
- cocos/renderer/CCQuadCommand.h
- cocos/renderer/CCRenderCommand.cpp
- cocos/renderer/CCRenderCommand.h
- cocos/renderer/CCRenderer.cpp
- cocos/renderer/CCRenderer.h
- cocos/renderer/CCTextureCube.cpp
- cocos/renderer/CCTextureUtils.cpp
- cocos/renderer/CCTextureUtils.h
- cocos/renderer/CCTrianglesCommand.cpp
- cocos/renderer/CCTrianglesCommand.h
- cocos/renderer/backend/CommandBuffer.h
- cocos/renderer/backend/Program.cpp
- cocos/renderer/backend/Program.h
- cocos/renderer/backend/ProgramCache.cpp
- cocos/renderer/backend/ProgramCache.h
- cocos/renderer/backend/ProgramState.cpp
- cocos/renderer/backend/ProgramState.h
- cocos/renderer/backend/RenderPipeline.h
- cocos/renderer/backend/RenderPipelineDescriptor.h
- cocos/renderer/backend/ShaderCache.cpp
- cocos/renderer/backend/ShaderModule.h
- cocos/renderer/backend/Texture.cpp
- cocos/renderer/backend/Texture.h
- cocos/renderer/backend/Types.h
- cocos/renderer/backend/VertexLayout.cpp
- cocos/renderer/backend/VertexLayout.h
- cocos/renderer/backend/metal/CommandBufferMTL.h
- cocos/renderer/backend/metal/CommandBufferMTL.mm
- cocos/renderer/backend/metal/DepthStencilStateMTL.h
- cocos/renderer/backend/metal/ProgramMTL.h
- cocos/renderer/backend/metal/ProgramMTL.mm
- cocos/renderer/backend/metal/RenderPipelineMTL.h
- cocos/renderer/backend/metal/RenderPipelineMTL.mm
- cocos/renderer/backend/metal/ShaderModuleMTL.h
- cocos/renderer/backend/metal/ShaderModuleMTL.mm
- cocos/renderer/backend/metal/TextureMTL.h
- cocos/renderer/backend/metal/TextureMTL.mm
- cocos/renderer/backend/metal/Utils.h
- cocos/renderer/backend/metal/Utils.mm
- cocos/renderer/backend/opengl/CommandBufferGL.cpp
- cocos/renderer/backend/opengl/CommandBufferGL.h
- cocos/renderer/backend/opengl/DepthStencilStateGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.h
- cocos/renderer/backend/opengl/TextureGL.cpp
- cocos/renderer/backend/opengl/TextureGL.h
- cocos/renderer/shaders/lineColor.vert
- cocos/renderer/shaders/ui_Gray.frag
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.cpp
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.h
- tests/cpp-tests/Classes/NodeTest/NodeTest.cpp
- tests/cpp-tests/Classes/NodeTest/NodeTest.h
- tests/cpp-tests/Classes/SceneTest/SceneTest.cpp
- tests/cpp-tests/Classes/SceneTest/SceneTest.h

</details>



The Scene Graph System is the core architecture for organizing and rendering visual elements in Cocos2d-x. It provides a hierarchical structure for game objects, efficiently handling transformations, rendering order, event propagation, and visual state inheritance.

## Core Concepts

The Scene Graph in Cocos2d-x is implemented as a tree structure where each node can have multiple children but only one parent. This hierarchy controls how objects are positioned, scaled, rotated, and rendered relative to each other.

```mermaid
graph TD
    subgraph "Scene Graph Hierarchy"
        Scene["Scene (Root)"]
        Layer1["Layer"]
        Layer2["Layer"]
        Sprite1["Sprite"]
        Sprite2["Sprite"]
        Sprite3["Sprite"]
        Sprite4["Sprite"]
        
        Scene --> Layer1
        Scene --> Layer2
        Layer1 --> Sprite1
        Layer1 --> Sprite2
        Layer2 --> Sprite3
        Layer2 --> Sprite4
    end
```

Sources: [cocos/2d/CCNode.h:84-109](), [cocos/2d/CCScene.h:1-50](), [cocos/2d/CCLayer.h:1-50](), [cocos/2d/CCSprite.h:65-93]()

## Key Components

### Node

`Node` is the fundamental building block of the Scene Graph. All visual elements in Cocos2d-x inherit from `Node`, including sprites, layers, and scenes.

Key characteristics of `Node`:
- Can contain other nodes as children
- Has transform properties (position, rotation, scale, skew)
- Has rendering properties (z-order, visibility, opacity)
- Provides lifecycle management through events
- Can execute actions and schedule callbacks

```mermaid
classDiagram
    class Node {
        +Vec2 position
        +float rotationX/Y/Z
        +float scaleX/Y/Z
        +Vec2 anchorPoint
        +Size contentSize
        +int localZOrder
        +float globalZOrder
        +bool visible
        +Vector~Node*~ children
        +addChild(Node*)
        +removeChild(Node*)
        +setPosition(Vec2)
        +setRotation(float)
        +setScale(float)
        +visit(Renderer*)
        +draw(Renderer*)
    }
```

Sources: [cocos/2d/CCNode.h:111-133](), [cocos/2d/CCNode.cpp:63-134]()

### Scene

`Scene` is the root container of the Scene Graph. It represents a complete screen or level in your game.

Key characteristics:
- Entry point for the rendering process
- Contains at least one default camera
- Can integrate with physics systems
- Managed by the `Director` class

Sources: [cocos/2d/CCScene.h:50-100](), [cocos/2d/CCScene.cpp:52-91]()

### Director

The `Director` manages the Scene Graph's lifecycle and rendering process. It's implemented as a singleton and serves as the bridge between the Scene Graph and the rendering system.

Key responsibilities:
- Controls the active scene
- Manages the main game loop
- Coordinates rendering and updates
- Handles window and viewport configuration

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Director as "Director"
    participant Scene as "Current Scene"
    participant Renderer as "Renderer"
    
    App->>Director: drawScene()
    Director->>Director: calculateDeltaTime()
    Director->>Director: dispatchEvents()
    
    alt Scene is not paused
        Director->>Scene: update(deltaTime)
    end
    
    Director->>Renderer: beginFrame()
    Director->>Scene: visit(renderer)
    
    Scene->>Scene: sortAllChildren()
    Scene->>Scene: draw()
    
    Director->>Renderer: render()
    Director->>Renderer: endFrame()
```

Sources: [cocos/base/CCDirector.cpp:248-334](), [cocos/base/CCDirector.h:100-150]()

## Node Hierarchy and Transformations

### Parent-Child Relationship

In the Scene Graph, when a node is added as a child of another node:
1. The child's position/rotation/scale is relative to its parent
2. The child inherits opacity and visibility properties from its parent
3. The child's transformations are concatenated with its parent's transformations
4. When a parent is removed, all its children are also removed

```mermaid
graph TD
    subgraph "Transform Inheritance"
        Parent["Parent Node<br>(pos: 100,100)<br>(scale: 2.0)<br>(rotation: 45°)"]
        Child["Child Node<br>(pos: 50,50)<br>(scale: 0.5)<br>(rotation: 30°)"]
        World["World Position:<br>(100,100) + (50,50) * 2.0 with rotation<br>= (175.36, 152.68)<br>World Scale: 2.0 * 0.5 = 1.0<br>World Rotation: 45° + 30° = 75°"]
        
        Parent --> Child
        Child -.-> World
    end
```

Sources: [cocos/2d/CCNode.cpp:904-971](), [cocos/2d/CCNode.cpp:1264-1267]()

### Coordinate Systems

The Scene Graph uses two main coordinate systems:
1. **Local Coordinates**: Relative to the parent node
2. **World Coordinates**: Absolute positions in the scene

When a node's properties change, the transformations are applied in this order:
1. Scale
2. Rotation
3. Position translation

Sources: [cocos/2d/CCNode.cpp:500-531](), [cocos/2d/CCNode.cpp:1264-1267]()

## Rendering Process

The rendering process of the Scene Graph follows these steps:

1. The `Director` calls `drawScene()` in the main game loop
2. Each node's `visit()` method is called recursively
3. Nodes are rendered according to their z-order
4. During visitation, rendering commands are collected by the `Renderer`
5. The `Renderer` executes all commands at the end of the frame

```mermaid
flowchart TD
    subgraph "Scene Graph Rendering Pipeline"
        Start["Start Frame"]
        DispatchEvents["Dispatch Events"]
        Update["Update Logic"]
        VisitScene["Visit Scene"]
        SortChildren["Sort Children by Z-Order"]
        DrawNegZ["Draw Children with Z < 0"]
        DrawSelf["Draw Self"]
        DrawPosZ["Draw Children with Z > 0"]
        CollectCommands["Collect Render Commands"]
        ExecuteCommands["Execute Render Commands"]
        End["End Frame"]
        
        Start --> DispatchEvents
        DispatchEvents --> Update
        Update --> VisitScene
        VisitScene --> SortChildren
        SortChildren --> DrawNegZ
        DrawNegZ --> DrawSelf
        DrawSelf --> DrawPosZ
        DrawPosZ --> CollectCommands
        CollectCommands --> ExecuteCommands
        ExecuteCommands --> End
    end
```

Sources: [cocos/renderer/CCRenderer.cpp:359-375](), [cocos/2d/CCNode.cpp:1211-1256](), [cocos/base/CCDirector.cpp:248-334]()

## Z-Order and Rendering Priority

Nodes in the Scene Graph are rendered based on their z-order. There are two types of z-ordering:

1. **Local Z-Order**: Determines the rendering order among siblings
2. **Global Z-Order**: Used to override the rendering order across the entire scene

The Scene Graph organizes rendering in these queues:
- GLOBALZ_NEG: Nodes with negative global Z
- OPAQUE_3D: 3D objects with zero global Z
- TRANSPARENT_3D: Transparent 3D objects
- GLOBALZ_ZERO: 2D objects with zero global Z
- GLOBALZ_POS: Nodes with positive global Z

Sources: [cocos/renderer/CCRenderer.cpp:97-97](), [cocos/renderer/CCRenderer.h:74-87](), [cocos/2d/CCNode.h:155-228]()

## Node Lifecycle

Nodes in the Scene Graph have a well-defined lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Created: create()
    Created --> Running: addChild()
    Running --> Paused: Director::pause()
    Paused --> Running: Director::resume()
    Running --> Removed: removeFromParent()
    Removed --> [*]
    
    Created: Node is initialized
    Running: onEnter() called
    Running: onEnterTransitionDidFinish() called
    Paused: All updates paused
    Removed: onExitTransitionDidStart() called 
    Removed: onExit() called
    Removed: cleanup() called
```

The lifecycle events:
- `onEnter`: Called when a node enters the active scene
- `onEnterTransitionDidFinish`: Called after the transition to a scene completes
- `onExitTransitionDidStart`: Called before transitioning away from a scene
- `onExit`: Called when a node exits the scene
- `cleanup`: Called to clean up resources

Sources: [cocos/2d/CCNode.cpp:1271-1393]()

## Physics Integration

The Scene Graph can integrate with a physics engine through the `PhysicsBody` class:

```mermaid
classDiagram
    class Node {
        +addChild()
        +removeChild()
    }
    
    class PhysicsBody {
        +setDynamic(bool)
        +addShape(PhysicsShape*)
        +applyForce(Vec2)
        +applyImpulse(Vec2)
        +setVelocity(Vec2)
    }
    
    class PhysicsWorld {
        +setGravity(Vec2)
        +setSpeed(float)
        +addBody(PhysicsBody*)
        +removeBody(PhysicsBody*)
    }
    
    class Scene {
        +createWithPhysics()
        +getPhysicsWorld()
    }
    
    class PhysicsShape {
        +createCircle(float)
        +createBox(Size)
        +createPolygon(Vec2*, int)
    }
    
    Node --> "0..1" PhysicsBody: has
    PhysicsBody --> "1..*" PhysicsShape: contains
    Scene --> "0..1" PhysicsWorld: manages
    PhysicsWorld --> "*" PhysicsBody: contains
```

When a physics body is attached to a node:
1. The node's position, rotation, and scale affect the physics body
2. The physics simulation can update the node's position and rotation
3. Collision detection and response is handled by the physics engine

Sources: [cocos/physics/CCPhysicsBody.cpp:82-175](), [cocos/physics/CCPhysicsWorld.cpp:300-396](), [cocos/2d/CCScene.cpp:242-301]()

## Common Operations

### Adding and Removing Children

```cpp
// Adding a child
node->addChild(childNode);
node->addChild(childNode, zOrder);
node->addChild(childNode, zOrder, tag);
node->addChild(childNode, zOrder, name);

// Removing children
node->removeChild(childNode);
node->removeChildByTag(tag);
node->removeChildByName(name);
node->removeAllChildren();
```

Sources: [cocos/2d/CCNode.cpp:904-984](), [cocos/2d/CCNode.cpp:1003-1083]()

### Transformations

```cpp
// Position
node->setPosition(Vec2(x, y));
node->setPositionX(x);
node->setPositionY(y);
node->setPositionZ(z);  // 3D position

// Rotation
node->setRotation(degrees);  // Around Z axis
node->setRotation3D(Vec3(x, y, z));  // 3D rotation

// Scale
node->setScale(scale);  // Uniform scale
node->setScale(scaleX, scaleY);  // Non-uniform scale
node->setScaleX(scaleX);
node->setScaleY(scaleY);
node->setScaleZ(scaleZ);  // 3D scale
```

Sources: [cocos/2d/CCNode.cpp:500-607](), [cocos/2d/CCNode.cpp:300-418](), [cocos/2d/CCNode.cpp:418-491]()

## Best Practices

1. **Optimize the scene graph hierarchy**: Keep it as shallow as possible
2. **Use batch nodes**: Use `SpriteBatchNode` to batch similar sprites for better performance
3. **Manage z-order carefully**: Set appropriate z-order for proper rendering
4. **Use appropriate anchor points**: Set anchor points to make positioning and rotation more intuitive
5. **Reuse nodes**: Create node pools for frequently created/destroyed objects
6. **Use scheduling carefully**: Don't create too many scheduled callbacks
7. **Minimize scene changes**: Scene transitions can be expensive

Sources: [cocos/2d/CCSpriteBatchNode.cpp:1-80](), [cocos/2d/CCNode.h:514-542]()

## Conclusion

The Scene Graph System is the backbone of Cocos2d-x's visual architecture. Understanding how nodes are organized, transformed, and rendered is crucial for developing efficient and visually consistent games. By properly utilizing the scene graph's parent-child relationships, coordinate systems, and rendering capabilities, developers can create complex visual hierarchies while maintaining good performance.

For more information about specific integration with physics, see [Physics Integration](#2.3).

---

