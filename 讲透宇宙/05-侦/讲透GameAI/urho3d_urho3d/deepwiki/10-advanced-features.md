<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 10 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp
- Source/Samples/39_CrowdNavigation/CrowdNavigation.h
- Source/Samples/Sample.inl
- Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp
- Source/Tools/Urho3DPlayer/Urho3DPlayer.h
- Source/Urho3D/Engine/Engine.cpp
- Source/Urho3D/Navigation/CrowdAgent.cpp
- Source/Urho3D/Navigation/CrowdAgent.h
- Source/Urho3D/Navigation/CrowdManager.cpp
- Source/Urho3D/Navigation/CrowdManager.h
- Source/Urho3D/Navigation/DynamicNavigationMesh.cpp
- Source/Urho3D/Navigation/DynamicNavigationMesh.h
- Source/Urho3D/Navigation/NavigationEvents.h
- Source/Urho3D/Navigation/NavigationMesh.cpp
- Source/Urho3D/Navigation/NavigationMesh.h
- Source/Urho3D/Navigation/Obstacle.cpp
- Source/Urho3D/Navigation/Obstacle.h
- SourceAssets/FishBoneLogo.svg
- bin/Data/Scripts/15_Navigation.as
- bin/Data/Scripts/39_CrowdNavigation.as
- bin/Data/Scripts/Utilities/Sample.as
- bin/Data/Textures/FishBoneLogo.png
- bin/Data/Textures/FishBoneLogo.xml

</details>



This page documents the additional specialized capabilities of the Urho3D engine beyond its core systems. These advanced features extend the engine's functionality for specific use cases such as agent navigation, physics simulation, networking, and more. For information about the core engine architecture, refer to [Core Engine Architecture](#3).

## Navigation System

The Navigation system provides pathfinding and crowd simulation capabilities for 3D environments. It's built on the Detour and Recast libraries, offering a comprehensive set of tools for character movement in complex scenes.

```mermaid
classDiagram
    Component <|-- NavigationMesh
    NavigationMesh <|-- DynamicNavigationMesh
    Component <|-- CrowdManager
    Component <|-- CrowdAgent
    Component <|-- Obstacle
    Component <|-- NavArea
    Component <|-- OffMeshConnection
    CrowdManager --> "0..*" CrowdAgent
    NavigationMesh --> "0..*" NavArea
    DynamicNavigationMesh --> "0..*" Obstacle
    
    class NavigationMesh {
        +Build()
        +FindPath()
        +GetRandomPoint()
        +Raycast()
        +DrawDebugGeometry()
    }
    
    class DynamicNavigationMesh {
        +AddObstacle()
        +RemoveObstacle()
        +BuildTile()
    }
    
    class CrowdManager {
        +AddAgent()
        +RemoveAgent()
        +SetCrowdTarget()
    }
    
    class CrowdAgent {
        +SetTargetPosition()
        +SetTargetVelocity()
        +GetAgentState()
        +HasArrived()
    }
    
    class Obstacle {
        +SetRadius()
        +SetHeight()
    }
    
    class NavArea {
        +SetAreaID()
        +SetCost()
    }
    
    class OffMeshConnection {
        +SetEndPoint()
        +SetBidirectional()
        +SetRadius()
    }
```

Sources: [Source/Urho3D/Navigation/NavigationMesh.h](), [Source/Urho3D/Navigation/CrowdAgent.h](), [Source/Urho3D/Navigation/CrowdManager.h](), [Source/Urho3D/Navigation/DynamicNavigationMesh.h](), [Source/Urho3D/Navigation/Obstacle.h]()

### NavigationMesh

The `NavigationMesh` component is the foundation of the navigation system, providing pathfinding capabilities in 3D environments. It can be built for a scene, allowing agents to navigate through complex environments.

Key features:
- Built on Detour/Recast navigation libraries
- Tile-based architecture for efficient memory usage
- Customizable agent parameters (height, radius, climbing ability)
- Supports pathfinding queries, raycasts, and spatial queries
- Visualization of navigation data for debugging

```mermaid
flowchart TD
    subgraph "NavigationMesh API"
        Build["Build()"]
        BuildArea["Build(BoundingBox)"]
        FindPath["FindPath()"]
        FindNearest["FindNearestPoint()"]
        MoveAlong["MoveAlongSurface()"]
        GetRandom["GetRandomPoint()"]
    end
    
    subgraph "Integration Points"
        DrawDebug["DrawDebugGeometry()"]
        Events["NavigationEvents"]
        QueryFilter["QueryFilter Parameters"]
    end
    
    Build --> Events
    BuildArea --> Events
    FindPath --> QueryFilter
    FindNearest --> QueryFilter
    MoveAlong --> QueryFilter
    GetRandom --> QueryFilter
```

Sources: [Source/Urho3D/Navigation/NavigationMesh.cpp](), [Source/Urho3D/Navigation/NavigationMesh.h]()

The `NavigationMesh` supports various configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| Tile Size | Size of navigation mesh tiles | 128 |
| Cell Size | Size of voxel cells used during mesh building | 0.3 |
| Cell Height | Height of voxel cells | 0.2 |
| Agent Height | Minimum ceiling height for the agent | 2.0 |
| Agent Radius | Horizontal radius of the agent | 0.6 |
| Agent Max Climb | Maximum height the agent can climb | 0.9 |
| Agent Max Slope | Maximum walkable slope angle in degrees | 45.0 |
| Region Min Size | Minimum region size for navigation mesh | 8.0 |
| Region Merge Size | Regions smaller than this are merged | 20.0 |
| Edge Max Error | Maximum error for edge simplification | 1.3 |

Sources: [Source/Urho3D/Navigation/NavigationMesh.cpp:52-63]()

### Dynamic Navigation Mesh

The `DynamicNavigationMesh` extends the base navigation mesh with runtime update capabilities, allowing for dynamic obstacles and environment changes.

Key features:
- Real-time updates to the navigation mesh
- Support for adding/removing obstacles dynamically
- Tile streaming for large environments
- Integration with the physics system for automatic mesh updates

```mermaid
sequenceDiagram
    participant App as Application
    participant DNM as DynamicNavigationMesh
    participant TileCache as DetourTileCache
    participant Obs as Obstacle
    
    App->>DNM: Build()
    DNM->>TileCache: Initialize
    
    App->>Obs: Create obstacle
    Obs->>DNM: AddObstacle()
    DNM->>TileCache: AddObstacle()
    TileCache-->>DNM: Mark tiles dirty
    
    App->>DNM: Update()
    DNM->>TileCache: BuildNavMeshTilesAt()
    TileCache-->>DNM: Rebuild affected tiles
    
    Note over App,TileCache: Navigation mesh updates dynamically
```

Sources: [Source/Urho3D/Navigation/DynamicNavigationMesh.cpp](), [Source/Urho3D/Navigation/DynamicNavigationMesh.h]()

### Crowd Navigation

The crowd navigation system, built on DetourCrowd, provides high-level pathfinding and local steering for groups of agents.

#### CrowdManager

The `CrowdManager` component centralizes crowd simulation functionality:
- Manages multiple agents in a shared environment
- Handles obstacle avoidance between agents
- Provides query filter types for different agent capabilities
- Optimizes pathfinding operations for multiple agents

#### CrowdAgent

The `CrowdAgent` component represents an individual agent in the crowd:
- Follows paths calculated by the crowd manager
- Supports different navigation qualities (LOW, MEDIUM, HIGH)
- Offers multiple navigation pushiness options (LOW, MEDIUM, HIGH, NONE)
- Provides events for position updates, state changes, and failures

Agent states:
- INVALID: Agent is not in a valid state
- WALKING: Agent is traversing a normal navigation mesh
- OFFMESH: Agent is traversing an off-mesh connection

Target states:
- NONE: No target set
- FAILED: Failed to reach target
- VALID: Valid target set
- REQUESTING: Requesting a path
- WAITINGFORQUEUE: Waiting in the request queue
- WAITINGFORPATH: Waiting for path computation
- VELOCITY: Using velocity for movement

```mermaid
flowchart LR
    subgraph "CrowdManager"
        CM["CrowdManager"]
        Crowd["DetourCrowd"]
        NavMesh["NavigationMesh"]
        Filter["QueryFilter"]
        AvoidParams["ObstacleAvoidanceParams"]
    end
    
    subgraph "Agents"
        Agent1["CrowdAgent"]
        Agent2["CrowdAgent"]
        Agent3["CrowdAgent"]
    end
    
    CM --> Crowd
    CM --> NavMesh
    Crowd --> Filter
    Crowd --> AvoidParams
    
    Agent1 --> CM
    Agent2 --> CM
    Agent3 --> CM
    
    CM -- "UpdateNodePosition" --> Agent1
    CM -- "UpdateNodePosition" --> Agent2
    CM -- "UpdateNodePosition" --> Agent3
```

Sources: [Source/Urho3D/Navigation/CrowdManager.cpp](), [Source/Urho3D/Navigation/CrowdAgent.cpp](), [Source/Urho3D/Navigation/CrowdAgent.h:14-52]()

### Navigation Obstacles

The `Obstacle` component allows dynamic modification of the navigation mesh:
- Cylindrical shape defined by radius and height
- Can be added/removed at runtime
- Automatically updates affected navigation tiles
- Integrates with scene node transformations

Sources: [Source/Urho3D/Navigation/Obstacle.cpp](), [Source/Urho3D/Navigation/Obstacle.h]()

### OffMesh Connections

`OffMeshConnection` components create custom connections in the navigation mesh:
- Connect areas that aren't automatically connected
- Support for one-way or bidirectional connections
- Useful for ladders, jumps, teleports, etc.
- Can be visualized in debug mode

Sources: [bin/Data/Scripts/39_CrowdNavigation.as:246-265]()

### Navigation Events

The navigation system provides a rich set of events to respond to changes:

| Event | Description |
|-------|-------------|
| E_NAVIGATION_MESH_REBUILT | Navigation mesh has been completely rebuilt |
| E_NAVIGATION_AREA_REBUILT | A specific area of the navigation mesh has been rebuilt |
| E_NAVIGATION_TILE_ADDED | A new tile has been added to the navigation mesh |
| E_NAVIGATION_TILE_REMOVED | A tile has been removed from the navigation mesh |
| E_CROWD_AGENT_FORMATION | Called when positioning agents in a formation |
| E_CROWD_AGENT_REPOSITION | Called when an agent has been repositioned |
| E_CROWD_AGENT_STATE_CHANGED | Called when an agent's state has changed |
| E_CROWD_AGENT_FAILURE | Called when an agent fails to reach its target |

Sources: [Source/Urho3D/Navigation/NavigationEvents.h]()

## Physics System

Urho3D offers a comprehensive physics system with both 3D and 2D capabilities. The physics system is modular and can be disabled during build if not needed.

```mermaid
flowchart TD
    subgraph "Physics3D"
        PW["PhysicsWorld"]
        RB["RigidBody"]
        CS["CollisionShape"]
        RV["RaycastVehicle"]
    end
    
    subgraph "Physics2D"
        P2["Physics2D"]
        RB2["RigidBody2D"]
        CS2["CollisionShape2D"]
    end
    
    subgraph "Integration"
        Component["Component"]
        Scene["Scene"]
        Event["EventSystem"]
    end
    
    Component --> PW
    Component --> RB
    Component --> CS
    Component --> RV
    Component --> P2
    Component --> RB2
    Component --> CS2
    
    Scene --> PW
    Scene --> P2
    
    PW --> Event
    P2 --> Event
    
    PW --> RB
    RB --> CS
    PW --> RV
    
    P2 --> RB2
    RB2 --> CS2
```

Key features:
- Built on Bullet Physics for 3D simulation
- Box2D integration for 2D physics
- Rigid body dynamics with multiple body types
- Various collision shapes (box, sphere, cylinder, etc.)
- Constraints and joints
- Raycast vehicle simulation
- Event-based collision callbacks

Sources: [Source/Urho3D/Engine/Engine.cpp:34-40]()

## Networking

The engine includes a networking system that supports client-server architecture and various network operations.

Key features:
- Client-server model with support for multiple clients
- Network message serialization
- Remote event system
- Network prioritization for bandwidth optimization
- Network state replication
- Support for package caching to optimize downloads

Sources: [Source/Urho3D/Engine/Engine.cpp:28-30](), [Source/Urho3D/Engine/Engine.cpp:322-325]()

## Database Support

Urho3D includes database functionality for persistent data storage.

Features:
- ODBC database connectivity
- SQL query execution
- Database result handling
- Transaction support

Sources: [Source/Urho3D/Engine/Engine.cpp:31-33]()

## Inverse Kinematics (IK)

The engine provides inverse kinematics functionality for character animation.

Features:
- Solver-based IK for skeletal animations
- Effector and constraint systems
- Integration with the animation system
- Support for humanoid and non-humanoid skeletons

Sources: [Source/Urho3D/Engine/Engine.cpp:22-24](), [Source/Urho3D/Engine/Engine.cpp:131-132]()

## 2D Graphics and Physics

Urho3D includes dedicated 2D functionality via the Urho2D module.

Features:
- Sprite and sprite sheet rendering
- 2D physics via Box2D integration
- Tile maps and particle systems
- 2D animation support
- 2D path finding

Sources: [Source/Urho3D/Engine/Engine.cpp:46-48](), [Source/Urho3D/Engine/Engine.cpp:209-211]()

## Conditional Feature Compilation

Advanced features in Urho3D can be selectively enabled or disabled during compilation using preprocessor definitions.

```mermaid
flowchart TD
    subgraph "Engine Optional Features"
        direction TB
        Engine["Engine Core"]
        
        subgraph "URHO3D_NAVIGATION"
            NavMesh["NavigationMesh"]
            DynNavMesh["DynamicNavigationMesh"]
            CrowdManager["CrowdManager"]
        end
        
        subgraph "URHO3D_PHYSICS"
            Physics["PhysicsWorld"]
            RigidBody["RigidBody"]
            Vehicle["RaycastVehicle"]
        end
        
        subgraph "URHO3D_NETWORK"
            Network["Network"]
        end
        
        subgraph "URHO3D_DATABASE"
            Database["Database"]
        end
        
        subgraph "URHO3D_IK"
            IK["IK"]
        end
        
        subgraph "URHO3D_URHO2D"
            Urho2D["Urho2D"]
        end
    end
    
    Engine --> NavMesh
    Engine --> Physics
    Engine --> Network
    Engine --> Database
    Engine --> IK
    Engine --> Urho2D
```

The features that can be conditionally compiled include:
- `URHO3D_NAVIGATION`: Navigation system (NavigationMesh, CrowdAgent, etc.)
- `URHO3D_PHYSICS`: 3D physics support
- `URHO3D_PHYSICS2D`: 2D physics support (part of Urho2D)
- `URHO3D_NETWORK`: Networking capabilities
- `URHO3D_DATABASE`: Database functionality
- `URHO3D_IK`: Inverse kinematics
- `URHO3D_URHO2D`: 2D rendering and physics

Sources: [Source/Urho3D/Engine/Engine.cpp:22-48](), [Source/Urho3D/Engine/Engine.cpp:127-144]()

## Usage Examples

### Navigation System Example

Here's a simplified example of setting up a navigation system based on the provided sample code:

1. Create a navigation mesh:
```cpp
auto* navMesh = scene_->CreateComponent<DynamicNavigationMesh>();
navMesh->SetCellSize(0.3f);
navMesh->SetCellHeight(0.2f);
navMesh->SetAgentHeight(2.0f);
navMesh->SetAgentRadius(0.6f);
scene_->CreateComponent<Navigable>();  // Mark all geometry as navigable
navMesh->Build();  // Build the navigation mesh
```

2. Set up a crowd manager and agent:
```cpp
auto* crowdManager = scene_->CreateComponent<CrowdManager>();
Node* agentNode = scene_->CreateChild("Agent");
auto* agent = agentNode->CreateComponent<CrowdAgent>();
agent->SetHeight(2.0f);
agent->SetRadius(0.5f);
agent->SetMaxSpeed(3.0f);
```

3. Move an agent to a destination:
```cpp
Vector3 destination = /* target position */;
agent->SetTargetPosition(destination);
```

4. Handle agent events:
```cpp
SubscribeToEvent(E_CROWD_AGENT_REPOSITION, URHO3D_HANDLER(MyClass, HandleAgentReposition));
SubscribeToEvent(E_CROWD_AGENT_FAILURE, URHO3D_HANDLER(MyClass, HandleAgentFailure));

void HandleAgentReposition(StringHash eventType, VariantMap& eventData)
{
    Node* node = static_cast<Node*>(eventData[CrowdAgentReposition::P_NODE].GetPtr());
    Vector3 position = eventData[CrowdAgentReposition::P_POSITION].GetVector3();
    Vector3 velocity = eventData[CrowdAgentReposition::P_VELOCITY].GetVector3();
    // Update character animation based on velocity
}
```

Sources: [bin/Data/Scripts/39_CrowdNavigation.as](), [Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp]()

### Dynamic Obstacles Example

Adding and removing obstacles at runtime:

```cpp
// Create an obstacle
Node* obstacleNode = scene_->CreateChild("Obstacle");
obstacleNode->SetPosition(Vector3(10.0f, 0.0f, 10.0f));
auto* obstacle = obstacleNode->CreateComponent<Obstacle>();
obstacle->SetRadius(2.0f);
obstacle->SetHeight(4.0f);

// Remove an obstacle later
obstacleNode->Remove();  // The navigation mesh updates automatically
```

Sources: [bin/Data/Scripts/39_CrowdNavigation.as:212-227](), [Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:142-144]()

### Off-Mesh Connections Example

Creating connections between different areas of the navigation mesh:

```cpp
// Create start and end points for the connection
Node* startNode = scene_->CreateChild("ConnectionStart");
startNode->SetPosition(Vector3(10.0f, 0.0f, 0.0f));
Node* endNode = scene_->CreateChild("ConnectionEnd");
endNode->SetPosition(Vector3(10.0f, 5.0f, 0.0f));  // Higher elevation

// Create the connection component
auto* connection = startNode->CreateComponent<OffMeshConnection>();
connection->SetEndPoint(endNode);
connection->SetRadius(1.0f);
connection->SetBidirectional(true);  // Can be traversed in both directions
```

Sources: [bin/Data/Scripts/39_CrowdNavigation.as:246-265]()

## Conclusion

Urho3D provides a rich set of advanced features that extend the core engine functionality for specialized purposes. The navigation system is particularly comprehensive, offering solutions for pathfinding, crowd simulation, and dynamic environment updates. Other advanced features like physics, networking, and database support further enhance the engine's capabilities for different types of applications.

These advanced features are designed to be modular, allowing developers to include only what they need for their specific projects. Many features can be conditionally compiled, optimizing the engine's footprint for different use cases.