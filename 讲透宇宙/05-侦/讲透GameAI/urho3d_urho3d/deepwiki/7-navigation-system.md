<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 7 Navigation System · fetched 2026-11-12 -->

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp
- Source/Samples/39_CrowdNavigation/CrowdNavigation.h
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
- bin/Data/Scripts/15_Navigation.as
- bin/Data/Scripts/39_CrowdNavigation.as

</details>



The Navigation System in Urho3D provides pathfinding and agent-based navigation capabilities, allowing game entities to intelligently navigate complex environments. This system is built on top of the Recast and Detour libraries, providing a higher-level interface for navigation mesh generation, pathfinding, and crowd simulation.

This document describes the core navigation components including the navigation mesh, crowd management, agents, and obstacles. For information about physics-based movement, see [Physics System](#10).

## Overview

The Navigation System consists of several interrelated components:

1. **Navigation Mesh** - The foundation that defines walkable surfaces
2. **Crowd Management** - Handles coordinated movement of groups of agents
3. **Agents** - Individual entities that move through the environment
4. **Obstacles** - Dynamic or static objects that block navigation
5. **Off-mesh Connections** - Special links that connect otherwise disconnected areas

```mermaid
graph TD
    A["NavigationMesh"] --> B["DynamicNavigationMesh"]
    A --> C["Pathfinding"]
    C --> D["FindPath()"]
    C --> E["FindNearestPoint()"]
    C --> F["Raycast()"]
    
    G["CrowdManager"] --> H["Crowd Simulation"]
    H --> I["Pathfinding"]
    H --> J["Obstacle Avoidance"]
    H --> K["Agent Movement"]
    
    L["CrowdAgent"] --> M["Individual Navigation"]
    M --> N["Target Position"]
    M --> O["Target Velocity"]
    
    P["Obstacles"] --> Q["Navigation Blocking"]
    
    R["OffMeshConnection"] --> S["Special Navigation Links"]
```

Sources: Source/Urho3D/Navigation/NavigationMesh.h:74-383, Source/Urho3D/Navigation/CrowdManager.h:40-190, Source/Urho3D/Navigation/CrowdAgent.h:54-252, Source/Urho3D/Navigation/Obstacle.h:14-80

## Navigation Mesh

The navigation mesh is a representation of walkable surfaces in the scene. It is created by analyzing the scene geometry and generating a simplified mesh that defines where characters can walk.

### NavigationMesh Component

The `NavigationMesh` class is a scene component that collects navigation geometry from child nodes with the `Navigable` component and provides pathfinding services.

Key properties:
- **Tile Size** - Size of navigation mesh tiles
- **Cell Size/Height** - The base size of navigation mesh cells
- **Agent Height/Radius** - The dimensions of agents that will use the mesh
- **Agent Max Climb/Slope** - The maximum height and slope agents can traverse

Key methods:
- **Build()** - Build the entire navigation mesh
- **Build(BoundingBox)** - Rebuild a specific area of the mesh
- **FindPath()** - Find a path between two points
- **FindNearestPoint()** - Find the nearest point on the mesh to a given position
- **Raycast()** - Cast a ray along the navigation mesh

```mermaid
classDiagram
    class NavigationMesh {
        +Build()
        +FindPath()
        +FindNearestPoint()
        +Raycast()
        +MoveAlongSurface()
        +GetRandomPoint()
    }
    
    class DynamicNavigationMesh {
        +AddObstacle()
        +RemoveObstacle()
        +UpdateTile()
    }
    
    NavigationMesh <|-- DynamicNavigationMesh
```

Sources: Source/Urho3D/Navigation/NavigationMesh.h:74-383, Source/Urho3D/Navigation/NavigationMesh.cpp:74-1060

### Dynamic Navigation Mesh

The `DynamicNavigationMesh` extends `NavigationMesh` with support for runtime modifications such as adding and removing obstacles.

```mermaid
graph TD
    A["DynamicNavigationMesh"] --> B["NavigationMesh"]
    A --> C["TileCache"]
    A --> D["Obstacles Management"]
    D --> E["AddObstacle()"]
    D --> F["RemoveObstacle()"]
    D --> G["ObstacleChanged()"]
    A --> H["Streaming Support"]
    H --> I["AddTile()"]
    H --> J["RemoveTile()"]
```

Sources: Source/Urho3D/Navigation/DynamicNavigationMesh.h:24-146, Source/Urho3D/Navigation/DynamicNavigationMesh.cpp:194-463

## Crowd Management

The crowd management system allows for efficient simulation of multiple agents navigating the environment.

### CrowdManager Component

The `CrowdManager` component manages a collection of `CrowdAgent` components, handling their movement and obstacle avoidance.

Key features:
- Query filter types for customizing agent navigation
- Obstacle avoidance parameters for fine-tuning agent behavior
- Path following for all crowd agents

Key methods:
- **SetCrowdTarget()** - Set a destination for a group of agents
- **SetCrowdVelocity()** - Set a velocity for a group of agents
- **ResetCrowdTarget()** - Clear the target for a group of agents
- **GetAgents()** - Get all crowd agents in a node hierarchy

```mermaid
graph TD
    A["CrowdManager"] --> B["DetourCrowd"]
    A --> C["NavigationMesh"]
    A --> D["CrowdAgent Management"]
    D --> E["AddAgent()"]
    D --> F["RemoveAgent()"]
    D --> G["SetCrowdTarget()"]
    A --> H["QueryFilters"]
    A --> I["ObstacleAvoidance"]
    I --> J["ObstacleAvoidanceParams"]
```

Sources: Source/Urho3D/Navigation/CrowdManager.h:40-190, Source/Urho3D/Navigation/CrowdManager.cpp:58-190

## Crowd Agents

Crowd agents are individual entities that navigate through the environment using the navigation mesh and crowd simulation.

### CrowdAgent Component

The `CrowdAgent` component represents an individual agent in the crowd. It can be given destinations or velocities and will automatically navigate while avoiding obstacles and other agents.

Key properties:
- **Target Position/Velocity** - The destination or velocity of the agent
- **Max Speed/Accel** - Maximum movement speed and acceleration
- **Radius/Height** - Physical dimensions of the agent
- **Navigation Quality** - Quality setting for pathfinding (low/medium/high)
- **Navigation Pushiness** - How much the agent pushes other agents

Key methods:
- **SetTargetPosition()** - Set a destination for the agent
- **SetTargetVelocity()** - Set a velocity for the agent
- **ResetTarget()** - Clear the agent's target
- **HasArrived()** - Check if the agent has reached its destination

```mermaid
classDiagram
    class CrowdAgent {
        -Vector3 targetPosition_
        -Vector3 targetVelocity_
        -CrowdAgentRequestedTarget requestedTargetType_
        -float maxSpeed_
        -float maxAccel_
        -float radius_
        -float height_
        +SetTargetPosition(Vector3)
        +SetTargetVelocity(Vector3)
        +ResetTarget()
        +GetPosition()
        +GetVelocity()
        +HasArrived()
    }
    
    class CrowdManager {
        -dtCrowd* crowd_
        +AddAgent(CrowdAgent*, Vector3)
        +RemoveAgent(CrowdAgent*)
        +SetCrowdTarget(Vector3, Node*)
    }
    
    CrowdAgent --> CrowdManager : uses
```

Sources: Source/Urho3D/Navigation/CrowdAgent.h:54-252, Source/Urho3D/Navigation/CrowdAgent.cpp:61-250

### Agent States and Events

Crowd agents have various states and emit events during navigation:

| State | Description |
|-------|-------------|
| `CA_STATE_INVALID` | The agent is not in a valid state |
| `CA_STATE_WALKING` | The agent is traversing a normal navigation mesh polygon |
| `CA_STATE_OFFMESH` | The agent is traversing an off-mesh connection |

| Target State | Description |
|--------------|-------------|
| `CA_TARGET_NONE` | The agent has no target |
| `CA_TARGET_FAILED` | The agent's target cannot be reached |
| `CA_TARGET_VALID` | The agent has a valid target |
| `CA_TARGET_REQUESTING` | The agent is requesting a path to the target |
| `CA_TARGET_VELOCITY` | The agent is following a velocity vector |

Key Events:
- `E_CROWD_AGENT_REPOSITION` - Agent has moved to a new position
- `E_CROWD_AGENT_FAILURE` - Agent has failed to find a path
- `E_CROWD_AGENT_STATE_CHANGED` - Agent's state has changed
- `E_CROWD_AGENT_FORMATION` - Used for positioning agents in formation

Sources: Source/Urho3D/Navigation/CrowdAgent.h:14-52, Source/Urho3D/Navigation/NavigationEvents.h:50-134

## Obstacles

Obstacles are objects that block navigation and can be added or removed dynamically.

### Obstacle Component

The `Obstacle` component represents a physical barrier that agents must navigate around. It can be added, modified, and removed at runtime, and the navigation mesh will update accordingly.

Key properties:
- **Radius** - The radius of the obstacle
- **Height** - The height of the obstacle

```mermaid
graph TD
    A["Obstacle"] --> B["Component"]
    A --> C["Properties"]
    C --> D["radius_"]
    C --> E["height_"]
    A --> F["Methods"]
    F --> G["SetRadius()"]
    F --> H["SetHeight()"]
    A -- "used by" --> I["DynamicNavigationMesh"]
    I --> J["AddObstacle()"]
    I --> K["RemoveObstacle()"]
    I --> L["ObstacleChanged()"]
```

Sources: Source/Urho3D/Navigation/Obstacle.h:14-80, Source/Urho3D/Navigation/Obstacle.cpp:21-142

## Off-mesh Connections

Off-mesh connections are special links that connect parts of the navigation mesh that are not directly connected, such as jumping points, elevator connections, or areas separated by gaps.

### OffMeshConnection Component

The `OffMeshConnection` component creates a connection between two points in the navigation mesh.

Key properties:
- **EndPoint** - The target node for the connection
- **Radius** - The radius of the connection
- **Bidirectional** - Whether the connection can be used in both directions
- **Mask** - A bitmask that can be used to filter connections
- **AreaID** - The area ID of the connection

Sources: Source/Urho3D/Navigation/NavigationMesh.cpp:1062-1080, Source/Urho3D/Navigation/DynamicNavigationMesh.cpp:102-122

## Integration with Scene System

The navigation system integrates closely with the Urho3D Scene system:

```mermaid
graph TD
    A["Scene"] --> B["Nodes"]
    B --> C["NavigationMesh Component"]
    B --> D["CrowdManager Component"]
    B --> E["CrowdAgent Components"]
    B --> F["Obstacle Components"]
    B --> G["OffMeshConnection Components"]
    B --> H["Navigable Component"]
    
    C --> I["Building Navigation Mesh"]
    I --> J["Collects Geometry"]
    I --> K["Processes Geometry"]
    I --> L["Creates Navigation Mesh"]
    
    D --> M["Managing Agents"]
    M --> N["Moving Agents"]
    M --> O["Avoiding Obstacles"]
    M --> P["Path Following"]
```

Sources: Source/Urho3D/Navigation/NavigationMesh.cpp:934-1060, Source/Urho3D/Navigation/CrowdManager.cpp:95-120

## Common Usage Patterns

### Building a Navigation Mesh

```cpp
// Add a NavigationMesh component to the scene
NavigationMesh* navMesh = scene_->CreateComponent<NavigationMesh>();

// Configure the NavigationMesh
navMesh->SetCellSize(0.3f);
navMesh->SetCellHeight(0.2f);
navMesh->SetAgentHeight(2.0f);
navMesh->SetAgentRadius(0.6f);
navMesh->SetAgentMaxClimb(0.9f);
navMesh->SetAgentMaxSlope(45.0f);

// Add a Navigable component to mark geometry for inclusion
scene_->CreateComponent<Navigable>();

// Build the navigation mesh
navMesh->Build();
```

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:97-116

### Creating and Using CrowdAgents

```cpp
// Create a CrowdManager component
CrowdManager* crowdManager = scene_->CreateComponent<CrowdManager>();

// Configure obstacle avoidance parameters
CrowdObstacleAvoidanceParams params = crowdManager->GetObstacleAvoidanceParams(0);
params.velBias = 0.5f;
params.adaptiveDivs = 7;
params.adaptiveRings = 3;
params.adaptiveDepth = 3;
crowdManager->SetObstacleAvoidanceParams(0, params);

// Create a CrowdAgent
Node* agentNode = scene_->CreateChild("Agent");
CrowdAgent* agent = agentNode->CreateComponent<CrowdAgent>();
agent->SetHeight(2.0f);
agent->SetRadius(0.6f);
agent->SetMaxSpeed(3.0f);
agent->SetMaxAccel(5.0f);

// Set a destination for the agent
agent->SetTargetPosition(Vector3(10.0f, 0.0f, 10.0f));
```

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:146-153, Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:239-253

### Adding and Removing Obstacles

```cpp
// Create an obstacle
Node* obstacleNode = scene_->CreateChild("Obstacle");
obstacleNode->SetPosition(Vector3(0.0f, 0.0f, 0.0f));
Obstacle* obstacle = obstacleNode->CreateComponent<Obstacle>();
obstacle->SetRadius(2.0f);
obstacle->SetHeight(4.0f);

// Remove an obstacle
obstacleNode->Remove();
```

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:256-272

### Creating Off-mesh Connections

```cpp
// Create nodes for the start and end points
Node* startNode = scene_->CreateChild("ConnectionStart");
startNode->SetPosition(Vector3(0.0f, 0.0f, 0.0f));
Node* endNode = scene_->CreateChild("ConnectionEnd");
endNode->SetPosition(Vector3(5.0f, 2.0f, 0.0f));

// Create the OffMeshConnection component
OffMeshConnection* connection = startNode->CreateComponent<OffMeshConnection>();
connection->SetEndPoint(endNode);
connection->SetRadius(0.5f);
connection->SetBidirectional(true);
```

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:275-291

## Event Handling

The navigation system generates various events that can be subscribed to:

```cpp
// Subscribe to crowd agent events
SubscribeToEvent(E_CROWD_AGENT_REPOSITION, URHO3D_HANDLER(MyClass, HandleCrowdAgentReposition));
SubscribeToEvent(E_CROWD_AGENT_FAILURE, URHO3D_HANDLER(MyClass, HandleCrowdAgentFailure));
SubscribeToEvent(E_CROWD_AGENT_STATE_CHANGED, URHO3D_HANDLER(MyClass, HandleCrowdAgentStateChanged));
SubscribeToEvent(E_CROWD_AGENT_FORMATION, URHO3D_HANDLER(MyClass, HandleCrowdAgentFormation));
```

Source: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:227-235

## Advanced Features

### Navigation Mesh Streaming

The navigation system supports streaming of navigation mesh tiles, which can be useful for large environments where the entire navigation mesh doesn't need to be loaded at once.

```cpp
// Enable navigation mesh streaming
NavigationMesh* navMesh = scene_->GetComponent<NavigationMesh>();
int maxTiles = (2 * streamingDistance + 1) * (2 * streamingDistance + 1);
BoundingBox boundingBox = navMesh->GetBoundingBox();
navMesh->Allocate(boundingBox, maxTiles);

// Update tiles based on agent position
IntVector2 currentTile = navMesh->GetTileIndex(agentPosition);
// Load tiles around the current position
// Unload distant tiles
```

Sources: bin/Data/Scripts/39_CrowdNavigation.as:355-366, bin/Data/Scripts/39_CrowdNavigation.as:369-402

### Navigation Quality and Performance

The navigation system provides options to balance between performance and quality:

| Navigation Quality | Description |
|-------------------|-------------|
| `NAVIGATIONQUALITY_LOW` | Basic pathfinding with minimal CPU usage |
| `NAVIGATIONQUALITY_MEDIUM` | Improved pathfinding with obstacle avoidance |
| `NAVIGATIONQUALITY_HIGH` | Full pathfinding with advanced obstacle avoidance |

Sources: Source/Urho3D/Navigation/CrowdAgent.h:39-44, Source/Urho3D/Navigation/CrowdAgent.cpp:182-207

## Debugging Navigation

The navigation system provides debug visualization capabilities:

```cpp
// Enable debug drawing
navMesh->DrawDebugGeometry(true);
crowdManager->DrawDebugGeometry(true);
```

This will visualize:
- The navigation mesh surfaces
- Obstacles
- Off-mesh connections
- Agent paths
- Agent movement vectors

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:528-530

## Technical Implementation Notes

The Urho3D navigation system is built on top of the following third-party libraries:

- **Recast** - Used for navigation mesh generation
- **Detour** - Used for pathfinding
- **DetourCrowd** - Used for crowd simulation

Internally, the system uses several key data structures:

- `dtNavMesh` - The Detour navigation mesh
- `dtNavMeshQuery` - Used for pathfinding queries
- `dtCrowd` - Used for crowd simulation
- `dtTileCache` - Used for dynamic navigation mesh tile management

Sources: Source/Urho3D/Navigation/NavigationMesh.cpp:31-36, Source/Urho3D/Navigation/CrowdManager.cpp:17-20, Source/Urho3D/Navigation/DynamicNavigationMesh.cpp:23-29

---

