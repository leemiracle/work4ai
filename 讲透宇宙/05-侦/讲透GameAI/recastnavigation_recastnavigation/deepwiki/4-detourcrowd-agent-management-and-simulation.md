<!-- source: DeepWiki mcp.deepwiki.com · repo recastnavigation/recastnavigation · page 4 DetourCrowd: Agent Management and Simulation · fetched 2026-11-12 -->

# DetourCrowd: Agent Management and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DetourCrowd/Include/DetourCrowd.h
- DetourCrowd/Include/DetourLocalBoundary.h
- DetourCrowd/Include/DetourPathCorridor.h
- DetourCrowd/Source/DetourCrowd.cpp
- DetourCrowd/Source/DetourLocalBoundary.cpp
- DetourCrowd/Source/DetourPathCorridor.cpp
- DetourCrowd/Source/DetourPathQueue.cpp

</details>



## Purpose and Scope

The **DetourCrowd** library provides multi-agent simulation with local steering and collision avoidance. It manages groups of agents navigating on a navigation mesh, coordinating their movement to prevent collisions while following paths to their targets. DetourCrowd sits on top of the Detour pathfinding system and automates path following, dynamic obstacle avoidance, and local steering behaviors.

This page covers the crowd manager (`dtCrowd`), agent lifecycle, and the core update loop. For path management details, see [Path Corridors and Local Steering](#4.2). For obstacle avoidance algorithms, see [Velocity Planning and Collision Avoidance](#4.3). For general pathfinding concepts, see [Pathfinding and Query Operations](#3.2).

**Sources:** [DetourCrowd/Include/DetourCrowd.h:375-423]()

## Core Architecture

### The dtCrowd Manager

The `dtCrowd` class is the central manager that orchestrates all agent simulation. It maintains a pool of agents, handles asynchronous pathfinding requests, manages spatial queries, and executes the multi-phase update loop each frame.

```mermaid
graph TB
    subgraph "dtCrowd Manager"
        Crowd[dtCrowd]
        
        subgraph "Agent Pool"
            Agents["m_agents<br/>dtCrowdAgent[]"]
            ActiveAgents["m_activeAgents<br/>dtCrowdAgent**"]
            Anims["m_agentAnims<br/>dtCrowdAgentAnimation[]"]
        end
        
        subgraph "Pathfinding"
            PathQueue["m_pathq<br/>dtPathQueue"]
            NavQuery["m_navquery<br/>dtNavMeshQuery*"]
        end
        
        subgraph "Collision Detection"
            Grid["m_grid<br/>dtProximityGrid*"]
            ObstQuery["m_obstacleQuery<br/>dtObstacleAvoidanceQuery*"]
        end
        
        subgraph "Configuration"
            Filters["m_filters<br/>dtQueryFilter[16]"]
            AvoidParams["m_obstacleQueryParams<br/>dtObstacleAvoidanceParams[8]"]
        end
    end
    
    Crowd --> Agents
    Crowd --> ActiveAgents
    Crowd --> Anims
    Crowd --> PathQueue
    Crowd --> NavQuery
    Crowd --> Grid
    Crowd --> ObstQuery
    Crowd --> Filters
    Crowd --> AvoidParams
```

**dtCrowd Key Members:**

| Member | Type | Purpose |
|--------|------|---------|
| `m_agents` | `dtCrowdAgent*` | Pool of all agents (active and inactive) |
| `m_activeAgents` | `dtCrowdAgent**` | Array of pointers to active agents |
| `m_pathq` | `dtPathQueue` | Asynchronous pathfinding request queue |
| `m_navquery` | `dtNavMeshQuery*` | Shared query object for local searches |
| `m_grid` | `dtProximityGrid*` | Spatial hash for fast neighbor queries |
| `m_obstacleQuery` | `dtObstacleAvoidanceQuery*` | Velocity planning system |
| `m_filters` | `dtQueryFilter[16]` | Query filters for different agent types |
| `m_obstacleQueryParams` | `dtObstacleAvoidanceParams[8]` | Avoidance configurations |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:203-228](), [DetourCrowd/Source/DetourCrowd.cpp:331-349]()

### Initialization

The `dtCrowd::init()` method allocates the agent pool and initializes all subsystems:

```mermaid
graph LR
    Init["dtCrowd::init()"]
    
    Init --> AllocGrid["Allocate dtProximityGrid<br/>m_grid->init()"]
    Init --> AllocObst["Allocate dtObstacleAvoidanceQuery<br/>m_obstacleQuery->init()"]
    Init --> InitParams["Initialize 8 avoidance<br/>parameter sets"]
    Init --> AllocPath["Allocate path result buffer<br/>m_pathResult[256]"]
    Init --> InitPathQ["Initialize dtPathQueue<br/>m_pathq.init()"]
    Init --> AllocAgents["Allocate agent pool<br/>m_agents[maxAgents]"]
    Init --> InitCorridors["Initialize dtPathCorridor<br/>for each agent"]
    Init --> AllocQuery["Allocate dtNavMeshQuery<br/>m_navquery->init()"]
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:381-462]()

## Agent Structure and Lifecycle

### dtCrowdAgent Structure

Each agent is represented by a `dtCrowdAgent` struct containing its state, configuration, path corridor, and movement data:

```mermaid
graph TB
    subgraph "dtCrowdAgent"
        State["State Data<br/>active, state, partial<br/>targetState, targetRef"]
        
        Path["Path Management<br/>corridor: dtPathCorridor<br/>boundary: dtLocalBoundary"]
        
        Neighbors["Neighbor Data<br/>neis[6]: dtCrowdNeighbour<br/>nneis: int"]
        
        Corners["Steering Corners<br/>cornerVerts[12]<br/>cornerFlags[4]<br/>cornerPolys[4]<br/>ncorners: int"]
        
        Velocity["Velocity Data<br/>npos[3]: current position<br/>vel[3]: actual velocity<br/>dvel[3]: desired velocity<br/>nvel[3]: planned velocity<br/>desiredSpeed: float"]
        
        Target["Target Data<br/>targetPos[3]<br/>targetPathqRef<br/>targetReplan: bool<br/>targetReplanTime: float"]
        
        Config["Configuration<br/>params: dtCrowdAgentParams"]
        
        Timing["Timing<br/>topologyOptTime: float"]
    end
    
    State --> Path
    Path --> Neighbors
    Neighbors --> Corners
    Corners --> Velocity
    Velocity --> Target
    Target --> Config
    Config --> Timing
```

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `active` | `bool` | Whether agent is in use (agents are pooled) |
| `state` | `unsigned char` | Current state: INVALID, WALKING, or OFFMESH |
| `corridor` | `dtPathCorridor` | Sliding window path corridor |
| `boundary` | `dtLocalBoundary` | Local collision boundaries |
| `neis` | `dtCrowdNeighbour[6]` | Nearby agents for avoidance |
| `cornerVerts` | `float[12]` | Next 4 corners to steer toward |
| `npos` | `float[3]` | Current position |
| `vel` | `float[3]` | Current velocity |
| `dvel` | `float[3]` | Desired velocity (from steering) |
| `nvel` | `float[3]` | New velocity (after obstacle avoidance) |
| `params` | `dtCrowdAgentParams` | Agent configuration parameters |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:116-172]()

### Agent State Machine

Agents transition through several states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Inactive: Agent pool slot unused
    Inactive --> Invalid: addAgent()<br/>fails to find navmesh
    Inactive --> Walking: addAgent()<br/>success
    
    Invalid --> Inactive: removeAgent()
    
    Walking --> OffMesh: Reaching off-mesh<br/>connection
    Walking --> Invalid: Lost navmesh<br/>position
    Walking --> Inactive: removeAgent()
    
    OffMesh --> Walking: Off-mesh traversal<br/>complete
    OffMesh --> Invalid: Off-mesh traversal<br/>failed
    OffMesh --> Inactive: removeAgent()
```

**State Descriptions:**

| State | Enum Value | Description |
|-------|------------|-------------|
| Inactive | N/A | Agent slot available for reuse (`active == false`) |
| Invalid | `DT_CROWDAGENT_STATE_INVALID` | Agent not on valid navmesh |
| Walking | `DT_CROWDAGENT_STATE_WALKING` | Agent traversing normal polygons |
| Off-Mesh | `DT_CROWDAGENT_STATE_OFFMESH` | Agent traversing off-mesh connection |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:65-70](), [DetourCrowd/Source/DetourCrowd.cpp:511-566](), [DetourCrowd/Source/DetourCrowd.cpp:1138-1176]()

### Agent Lifecycle

```mermaid
sequenceDiagram
    participant App as Application
    participant Crowd as dtCrowd
    participant Agent as dtCrowdAgent
    participant NavQuery as dtNavMeshQuery
    
    App->>Crowd: addAgent(pos, params)
    Crowd->>Crowd: Find empty slot in m_agents
    Crowd->>NavQuery: findNearestPoly(pos)
    NavQuery-->>Crowd: polyRef, nearest position
    Crowd->>Agent: corridor.reset(polyRef, pos)
    Crowd->>Agent: Set state = WALKING
    Crowd->>Agent: active = true
    Crowd-->>App: Return agent index
    
    Note over App,Crowd: Agent is now active
    
    App->>Crowd: requestMoveTarget(idx, ref, pos)
    Crowd->>Agent: targetState = REQUESTING
    
    App->>Crowd: update(dt)
    Note over Crowd,Agent: See Update Loop section
    
    App->>Crowd: removeAgent(idx)
    Crowd->>Agent: active = false
    Note over Agent: Slot available for reuse
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:511-578](), [DetourCrowd/Source/DetourCrowd.cpp:607-662]()

### dtCrowdAgentParams Configuration

Agent behavior is controlled through `dtCrowdAgentParams`:

```mermaid
graph LR
    Params[dtCrowdAgentParams]
    
    Params --> Physical["Physical Properties<br/>radius: float<br/>height: float<br/>maxAcceleration: float<br/>maxSpeed: float"]
    
    Params --> Query["Query Parameters<br/>collisionQueryRange: float<br/>pathOptimizationRange: float<br/>queryFilterType: unsigned char"]
    
    Params --> Behavior["Behavior Flags<br/>updateFlags: unsigned char<br/>obstacleAvoidanceType: unsigned char<br/>separationWeight: float"]
    
    Params --> User["User Data<br/>userData: void*"]
```

**Update Flags:**

| Flag | Value | Purpose |
|------|-------|---------|
| `DT_CROWD_ANTICIPATE_TURNS` | 1 | Use smooth steering instead of direct corners |
| `DT_CROWD_OBSTACLE_AVOIDANCE` | 2 | Enable velocity-based obstacle avoidance |
| `DT_CROWD_SEPARATION` | 4 | Apply separation force from neighbors |
| `DT_CROWD_OPTIMIZE_VIS` | 8 | Optimize path with visibility raycasts |
| `DT_CROWD_OPTIMIZE_TOPO` | 16 | Optimize path topology periodically |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:74-101](), [DetourCrowd/Include/DetourCrowd.h:185-192]()

## Movement Request State Machine

Each agent's movement request progresses through several states:

```mermaid
stateDiagram-v2
    [*] --> NONE: Initial state
    
    NONE --> REQUESTING: requestMoveTarget()
    NONE --> VELOCITY: requestMoveVelocity()
    
    REQUESTING --> VALID: Quick path found<br/>(partial search)
    REQUESTING --> WAITING_FOR_QUEUE: Need full pathfinding
    REQUESTING --> FAILED: Invalid target
    
    WAITING_FOR_QUEUE --> WAITING_FOR_PATH: Path request submitted<br/>to dtPathQueue
    
    WAITING_FOR_PATH --> VALID: Path computation<br/>succeeded
    WAITING_FOR_PATH --> REQUESTING: Path computation<br/>failed, retry
    WAITING_FOR_PATH --> FAILED: Path failed,<br/>invalid target
    
    VALID --> REQUESTING: Replan needed<br/>(path invalid)
    VALID --> NONE: resetMoveTarget()
    
    VELOCITY --> NONE: resetMoveTarget()
    
    FAILED --> REQUESTING: requestMoveTarget()<br/>(new target)
    FAILED --> NONE: resetMoveTarget()
```

**Movement Request States:**

| State | Enum | Description |
|-------|------|-------------|
| `NONE` | `DT_CROWDAGENT_TARGET_NONE` | No active movement request |
| `FAILED` | `DT_CROWDAGENT_TARGET_FAILED` | Movement request failed |
| `VALID` | `DT_CROWDAGENT_TARGET_VALID` | Valid path to target |
| `REQUESTING` | `DT_CROWDAGENT_TARGET_REQUESTING` | Quick path search in progress |
| `WAITING_FOR_QUEUE` | `DT_CROWDAGENT_TARGET_WAITING_FOR_QUEUE` | Waiting for pathfinding slot |
| `WAITING_FOR_PATH` | `DT_CROWDAGENT_TARGET_WAITING_FOR_PATH` | Pathfinding in progress |
| `VELOCITY` | `DT_CROWDAGENT_TARGET_VELOCITY` | Direct velocity control |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:103-112](), [DetourCrowd/Source/DetourCrowd.cpp:677-903]()

## The Update Loop

The `dtCrowd::update()` method executes a multi-phase simulation loop each frame. Each phase processes all active agents:

```mermaid
graph TB
    Start[dtCrowd::update dt]
    
    Start --> GetActive["Get active agents<br/>getActiveAgents()"]
    
    GetActive --> Phase1["Phase 1: Path Validity<br/>checkPathValidity()"]
    Phase1 --> Phase2["Phase 2: Move Requests<br/>updateMoveRequest()"]
    Phase2 --> Phase3["Phase 3: Topology Opt<br/>updateTopologyOptimization()"]
    
    Phase3 --> Phase4["Phase 4: Register Agents<br/>m_grid->addItem()"]
    Phase4 --> Phase5["Phase 5: Update Boundaries<br/>boundary.update()"]
    Phase5 --> Phase6["Phase 6: Find Neighbors<br/>getNeighbours()"]
    
    Phase6 --> Phase7["Phase 7: Find Corners<br/>corridor.findCorners()"]
    Phase7 --> Phase8["Phase 8: Path Visibility<br/>corridor.optimizePathVisibility()"]
    Phase8 --> Phase9["Phase 9: Off-Mesh Check<br/>overOffmeshConnection()"]
    
    Phase9 --> Phase10["Phase 10: Calculate Steering<br/>calcSmoothSteerDirection()"]
    Phase10 --> Phase11["Phase 11: Separation Forces<br/>Apply separation weight"]
    Phase11 --> Phase12["Phase 12: Velocity Planning<br/>m_obstacleQuery->sampleVelocity()"]
    
    Phase12 --> Phase13["Phase 13: Integration<br/>integrate() - Update position"]
    Phase13 --> Phase14["Phase 14: Collision Resolution<br/>4 iterations of agent-agent"]
    Phase14 --> Phase15["Phase 15: Move Corridors<br/>corridor.movePosition()"]
    
    Phase15 --> Phase16["Phase 16: Off-Mesh Animation<br/>Update dtCrowdAgentAnimation"]
    
    Phase16 --> End[End Update]
```

**Update Loop Phases:**

| Phase | Function | Purpose |
|-------|----------|---------|
| 1 | `checkPathValidity()` | Validate agent and target positions on navmesh |
| 2 | `updateMoveRequest()` | Process path requests and async pathfinding |
| 3 | `updateTopologyOptimization()` | Periodically optimize path topology |
| 4 | Grid Registration | Register agents to `dtProximityGrid` |
| 5 | Boundary Update | Update `dtLocalBoundary` for each agent |
| 6 | Neighbor Query | Find nearby agents using proximity grid |
| 7 | Corner Finding | Extract steering corners from path corridor |
| 8 | Visibility Optimization | Shortcut path with raycasts (optional) |
| 9 | Off-Mesh Detection | Check if agent reached off-mesh connection |
| 10 | Steering Calculation | Compute desired velocity toward corners |
| 11 | Separation | Apply separation forces from neighbors |
| 12 | Velocity Planning | Sample collision-free velocity |
| 13 | Integration | Update position based on velocity |
| 14 | Collision Resolution | Resolve agent-agent penetrations |
| 15 | Corridor Movement | Move corridor position on navmesh |
| 16 | Off-Mesh Animation | Animate agents on off-mesh connections |

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1046-1430]()

### Phase 1: Path Validity Checking

The first phase validates that both the agent's current position and target remain on valid navmesh:

```mermaid
graph TB
    Start[checkPathValidity]
    
    Start --> CheckCurrent["Check agent position<br/>isValidPolyRef(agentRef)"]
    
    CheckCurrent -->|Invalid| Reposition["Find nearest poly<br/>findNearestPoly()"]
    CheckCurrent -->|Valid| CheckTarget
    
    Reposition -->|Found| FixStart["corridor.fixPathStart()<br/>Update position"]
    Reposition -->|Not found| SetInvalid["state = INVALID<br/>corridor.reset()"]
    
    FixStart --> Replan1[Mark for replan]
    
    CheckTarget["Check target position<br/>isValidPolyRef(targetRef)"]
    
    CheckTarget -->|Invalid| RepositionTarget["Find nearest poly for target<br/>findNearestPoly()"]
    CheckTarget -->|Valid| CheckCorridor
    
    RepositionTarget -->|Found| Replan2[Mark for replan]
    RepositionTarget -->|Not found| FailTarget["targetState = NONE"]
    
    CheckCorridor["Check corridor validity<br/>corridor.isValid()"]
    
    CheckCorridor -->|Invalid| Replan3[Mark for replan]
    CheckCorridor -->|Valid| CheckDistance
    
    CheckDistance["Check distance to target<br/>corridor.getPathCount()"]
    
    CheckDistance -->|Too close but not at target| Replan4[Mark for replan]
    CheckDistance -->|OK| Continue
    
    Replan1 --> RequestReplan
    Replan2 --> RequestReplan
    Replan3 --> RequestReplan
    Replan4 --> RequestReplan
    
    RequestReplan["requestMoveTargetReplan()"]
    RequestReplan --> Continue[Continue]
    
    SetInvalid --> End
    FailTarget --> End
    Continue --> End[End]
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:940-1044]()

### Phase 2: Movement Request Processing

This phase handles pathfinding requests, including quick searches and asynchronous full pathfinding:

```mermaid
graph TB
    Start[updateMoveRequest]
    
    Start --> CheckState["For each agent<br/>Check targetState"]
    
    CheckState -->|REQUESTING| QuickSearch["Quick sliced search<br/>initSlicedFindPath()<br/>updateSlicedFindPath(20)"]
    
    QuickSearch --> Finalize["finalizeSlicedFindPath()"]
    
    Finalize -->|Path reaches target| SetValid["targetState = VALID<br/>corridor.setCorridor()"]
    Finalize -->|Partial path| QueueFull["targetState = WAITING_FOR_QUEUE"]
    
    QueueFull --> AddQueue["Add to path queue<br/>m_pathq.request()"]
    
    AddQueue --> SetWaiting["targetState = WAITING_FOR_PATH"]
    
    CheckState -->|WAITING_FOR_PATH| PollQueue["Poll path queue<br/>m_pathq.getRequestStatus()"]
    
    PollQueue -->|Success| GetResult["m_pathq.getPathResult()"]
    PollQueue -->|Failed| Retry["targetState = REQUESTING"]
    PollQueue -->|In progress| Continue
    
    GetResult --> MergePath["Merge with existing corridor<br/>Handle path changes"]
    
    MergePath --> SetValid2["targetState = VALID<br/>corridor.setCorridor()"]
    
    Start --> UpdateQueue["m_pathq.update(100)<br/>Process async requests"]
    
    SetValid --> End[End]
    SetWaiting --> End
    SetValid2 --> End
    Retry --> End
    Continue --> End
    UpdateQueue --> End
```

**Key Implementation Details:**

- Quick search attempts to find path in 20 iterations using sliced pathfinding
- If quick search doesn't reach target, request is queued for full async pathfinding
- `dtPathQueue` processes up to 100 iterations of pathfinding per update
- Completed paths are merged with the agent's existing corridor
- Path merging handles cases where agent moved during pathfinding

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:677-904]()

### Phase 10-11: Steering and Separation

Steering calculates the desired velocity toward the target, with optional separation forces:

```mermaid
graph LR
    Start[For each agent]
    
    Start --> CheckTarget{targetState?}
    
    CheckTarget -->|VELOCITY| CopyVel["dvel = targetPos<br/>Direct velocity control"]
    
    CheckTarget -->|Other| CalcSteer{Update flags?}
    
    CalcSteer -->|ANTICIPATE_TURNS| Smooth["calcSmoothSteerDirection()<br/>Blend toward next 2 corners"]
    
    CalcSteer -->|Default| Straight["calcStraightSteerDirection()<br/>Direct to first corner"]
    
    Smooth --> Speed["Calculate speed scale<br/>Slow down near goal"]
    Straight --> Speed
    
    Speed --> SetSpeed["dvel = direction * maxSpeed * scale"]
    
    SetSpeed --> CheckSep{SEPARATION flag?}
    CopyVel --> CheckSep
    
    CheckSep -->|No| End[Continue]
    
    CheckSep -->|Yes| CalcSep["For each neighbor:<br/>Calculate repulsion force"]
    
    CalcSep --> ApplySep["dvel += separation forces<br/>Clamp to maxSpeed"]
    
    ApplySep --> End
```

**Smooth Steering vs Straight Steering:**

- **Straight:** Steers directly toward first corner
- **Smooth:** Blends between first and second corners based on distance, producing smoother turns

**Separation Force Calculation:**

```
For each neighbor within collisionQueryRange:
    diff = agentPos - neighborPos
    dist = length(diff)
    weight = separationWeight * (1 - (dist / collisionQueryRange)²)
    disp += (diff / dist) * weight
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1178-1255](), [DetourCrowd/Source/DetourCrowd.cpp:104-145]()

### Phase 12: Velocity Planning

When `DT_CROWD_OBSTACLE_AVOIDANCE` is enabled, the system samples multiple velocities to find the safest option:

```mermaid
graph TB
    Start[For each agent]
    
    Start --> CheckFlag{OBSTACLE_AVOIDANCE?}
    
    CheckFlag -->|No| DirectCopy["nvel = dvel<br/>Use desired velocity directly"]
    
    CheckFlag -->|Yes| Reset["m_obstacleQuery->reset()"]
    
    Reset --> AddNeighbors["For each neighbor:<br/>addCircle(pos, radius, vel, dvel)"]
    
    AddNeighbors --> AddSegments["For each boundary segment:<br/>addSegment(start, end)"]
    
    AddSegments --> Sample["sampleVelocityAdaptive()<br/>Test velocity samples"]
    
    Sample --> StoreBest["nvel = best safe velocity"]
    
    StoreBest --> End[Continue]
    DirectCopy --> End
```

The velocity planning system:
1. Adds all nearby agents as circular obstacles
2. Adds nearby navmesh boundaries as line segments
3. Samples velocities in a grid or adaptive pattern
4. Evaluates each sample for:
   - Time to collision with obstacles
   - Alignment with desired velocity
   - Alignment with current velocity
5. Selects the velocity with the best weighted score

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1257-1312]()

### Phase 13: Integration

Position integration applies the planned velocity with acceleration constraints:

```mermaid
graph LR
    Start[integrate]
    
    Start --> CalcDelta["dv = nvel - vel<br/>Calculate velocity change"]
    
    CalcDelta --> Clamp["Clamp dv to maxAcceleration * dt"]
    
    Clamp --> ApplyDelta["vel += dv"]
    
    ApplyDelta --> CheckVel{vel > 0.0001?}
    
    CheckVel -->|Yes| Move["npos += vel * dt<br/>Update position"]
    
    CheckVel -->|No| Zero["vel = 0<br/>Agent stopped"]
    
    Move --> End[End]
    Zero --> End
```

**Key Point:** Acceleration is constrained by `dtCrowdAgentParams::maxAcceleration`, preventing instant velocity changes and creating smooth motion.

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:58-74](), [DetourCrowd/Source/DetourCrowd.cpp:1314-1321]()

### Phase 14-15: Collision Resolution and Corridor Movement

After integration, agents may overlap. The system resolves these collisions and updates path corridors:

```mermaid
graph TB
    Start[4 collision iterations]
    
    Start --> CheckOverlap["For each agent pair:<br/>Check if overlapping"]
    
    CheckOverlap -->|Overlapping| CalcDisp["Calculate displacement<br/>based on overlap depth"]
    
    CalcDisp --> AccumDisp["Accumulate in agent.disp"]
    
    AccumDisp --> Next1[Next pair]
    CheckOverlap -->|Not overlapping| Next1
    
    Next1 --> AllChecked{All pairs?}
    
    AllChecked -->|No| CheckOverlap
    AllChecked -->|Yes| ApplyDisp["For each agent:<br/>npos += disp * 0.7"]
    
    ApplyDisp --> NextIter{More iterations?}
    
    NextIter -->|Yes| Start
    NextIter -->|No| MoveCorridor["For each agent:<br/>corridor.movePosition(npos)"]
    
    MoveCorridor --> End[End]
```

**Collision Resolution Details:**

- 4 iterations of iterative collision resolution
- Displacement scaled by `COLLISION_RESOLVE_FACTOR = 0.7`
- After resolution, `dtPathCorridor::movePosition()` updates the corridor along the navmesh
- `movePosition()` uses `moveAlongSurface()` to project the new position onto valid navmesh

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1323-1387](), [DetourCrowd/Source/DetourPathCorridor.cpp:439-462]()

## Integration with Detour Pathfinding

DetourCrowd uses several Detour components to operate on the navigation mesh:

```mermaid
graph TB
    subgraph "DetourCrowd"
        Crowd[dtCrowd]
        Agent[dtCrowdAgent]
        Corridor[dtPathCorridor]
        PathQueue[dtPathQueue]
    end
    
    subgraph "Detour Core"
        NavMesh[dtNavMesh]
        NavQuery[dtNavMeshQuery]
        Filter[dtQueryFilter]
    end
    
    subgraph "Operations"
        FindPath[findPath /<br/>slicedFindPath]
        MoveAlong[moveAlongSurface]
        RayCast[raycast]
        FindNearest[findNearestPoly]
        GetHeight[getPolyHeight]
        FindCorners[findStraightPath]
    end
    
    Crowd --> NavQuery
    PathQueue --> NavQuery
    Corridor --> NavQuery
    Agent --> Filter
    
    NavQuery --> NavMesh
    NavQuery --> FindPath
    NavQuery --> MoveAlong
    NavQuery --> RayCast
    NavQuery --> FindNearest
    NavQuery --> GetHeight
    NavQuery --> FindCorners
    
    Filter --> NavQuery
```

**Key Integration Points:**

| Operation | Method | Purpose |
|-----------|--------|---------|
| Agent Placement | `findNearestPoly()` | Find valid navmesh position for new agents |
| Path Request | `initSlicedFindPath()` | Start quick or async path search |
| Path Result | `finalizeSlicedFindPath()` | Complete path search and get results |
| Corridor Movement | `moveAlongSurface()` | Project agent position onto navmesh |
| Height Adjustment | `getPolyHeight()` | Get correct height on polygon |
| Corner Extraction | `findStraightPath()` | Get steering points from path |
| Visibility Opt | `raycast()` | Check if target is visible for shortcuts |
| Validity Check | `isValidPolyRef()` | Verify polygon still valid |

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:426-427](), [DetourCrowd/Source/DetourCrowd.cpp:534](), [DetourCrowd/Source/DetourCrowd.cpp:707-718](), [DetourCrowd/Source/DetourPathCorridor.cpp:261-262](), [DetourCrowd/Source/DetourPathCorridor.cpp:336]()

## Asynchronous Pathfinding with dtPathQueue

Long-distance pathfinding is expensive. DetourCrowd uses `dtPathQueue` to process path requests incrementally over multiple frames:

```mermaid
graph TB
    subgraph "Path Request Lifecycle"
        Request[Agent requests path]
        Request --> Submit["dtPathQueue::request()<br/>Returns dtPathQueueRef"]
        Submit --> Queue["Added to m_queue<br/>status = 0"]
        
        Queue --> Update1["dtCrowd::update() calls<br/>dtPathQueue::update(100)"]
        
        Update1 --> Process["For each request:<br/>initSlicedFindPath()"]
        Process --> Iterate["updateSlicedFindPath()<br/>Process up to 100 iters"]
        
        Iterate --> Complete{Complete?}
        
        Complete -->|No| Update2["Next dtCrowd::update()"]
        Update2 --> Iterate
        
        Complete -->|Yes| Finalize["finalizeSlicedFindPath()<br/>Store result in m_queue[i].path"]
        
        Finalize --> Poll["Agent polls:<br/>getRequestStatus()"]
        Poll --> Retrieve["Agent retrieves:<br/>getPathResult()"]
        
        Retrieve --> Free["Free request slot<br/>ref = DT_PATHQ_INVALID"]
    end
```

**dtPathQueue Configuration:**

- Maximum queue size: `MAX_QUEUE = 8` [DetourCrowd/Include/DetourPathQueue.h:32]()
- Maximum path size: 256 polygons (configurable)
- Node pool size: 4096 nodes (configurable)
- Iterations per update: 100 (fixed in `dtCrowd::update()`)

**Keep-Alive Mechanism:**

- Completed paths remain in queue for retrieval
- If not retrieved within `MAX_KEEP_ALIVE = 2` update ticks, slot is freed
- Prevents memory leaks from abandoned requests

**Sources:** [DetourCrowd/Source/DetourPathQueue.cpp:53-75](), [DetourCrowd/Source/DetourPathQueue.cpp:77-133](), [DetourCrowd/Source/DetourPathQueue.cpp:135-200](), [DetourCrowd/Source/DetourCrowd.cpp:48-51]()

## Proximity Grid and Neighbor Queries

The `dtProximityGrid` enables fast spatial queries for neighbor detection:

```mermaid
graph LR
    subgraph "Proximity Grid"
        Grid[dtProximityGrid]
        Cells["2D spatial hash grid<br/>Cell size = maxAgentRadius * 3"]
    end
    
    subgraph "Per Update"
        Clear[Clear grid]
        Clear --> Register["For each agent:<br/>addItem(agentIdx, bounds)"]
        Register --> Query["For each agent:<br/>queryItems(range) -> neighbors"]
    end
    
    subgraph "Neighbor Processing"
        Query --> Filter["Filter by height<br/>Check vertical overlap"]
        Filter --> Sort["Sort by distance"]
        Sort --> Limit["Keep nearest 6 neighbors"]
    end
    
    Grid --> Cells
    Grid --> Clear
    Limit --> Agent[Store in agent.neis]
```

**Neighbor Query Process:**

1. **Grid Registration** (Phase 4):
   ```
   For each active agent:
       bounds = [npos.x - radius, npos.z - radius, 
                 npos.x + radius, npos.z + radius]
       m_grid->addItem(agentIndex, bounds)
   ```

2. **Neighbor Query** (Phase 6):
   ```
   queryItems(pos.x - range, pos.z - range,
              pos.x + range, pos.z + range)
   ```

3. **Filtering**:
   - Check vertical height overlap: `|pos.y - neighbor.y| < (height + neighbor.height) / 2`
   - Calculate 2D distance: `sqrt((pos.x - neighbor.x)² + (pos.z - neighbor.z)²)`
   - Keep only neighbors within `collisionQueryRange`

4. **Sorting and Limiting**:
   - Sort by distance
   - Keep at most `DT_CROWDAGENT_MAX_NEIGHBOURS = 6` closest

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1064-1096](), [DetourCrowd/Source/DetourCrowd.cpp:187-218]()

## Performance Characteristics

DetourCrowd performance depends on several factors:

**Computational Complexity per Update:**

| Operation | Complexity | Notes |
|-----------|------------|-------|
| Path Validity | O(N * 10) | 10 polygons checked per agent |
| Move Requests | O(M * 100) | M agents with active requests, 100 path iters |
| Topology Opt | O(1 * 32) | Max 1 agent, 32 iterations |
| Grid Registration | O(N) | All active agents |
| Neighbor Query | O(N * K) | K = grid cell occupancy |
| Corner Finding | O(N * 4) | 4 corners max per agent |
| Visibility Opt | O(N_opt) | Only agents with OPTIMIZE_VIS |
| Steering | O(N) | All walking agents |
| Velocity Sampling | O(N_avoid * S) | N_avoid with OBSTACLE_AVOIDANCE, S samples |
| Integration | O(N) | All walking agents |
| Collision Resolution | O(N² * 4) | 4 iterations, all agent pairs |
| Corridor Movement | O(N) | All walking agents |

**Scalability Guidelines:**

- **Recommended max agents:** 20-30 active agents
- **Target frame budget:** 0.5ms per update at 25 agents
- **Primary bottlenecks:**
  - Collision resolution: O(N²) with all agent pairs
  - Velocity sampling: Can test 33×33 = 1089 samples per agent with grid sampling
  - Asynchronous pathfinding: Shared 100 iteration budget

**Optimization Strategies:**

1. Disable features per agent based on needs:
   - Remove `DT_CROWD_OBSTACLE_AVOIDANCE` for simple agents
   - Remove `DT_CROWD_SEPARATION` if not needed
   - Disable visibility/topology optimization if path quality sufficient

2. Use lower obstacle avoidance quality settings
3. Increase `collisionQueryRange` less for less important agents
4. Spatial partitioning limits neighbor queries to nearby agents

**Sources:** [DetourCrowd/Include/DetourCrowd.h:416-420](), [DetourCrowd/Source/DetourCrowd.cpp:1046-1430]()

---

