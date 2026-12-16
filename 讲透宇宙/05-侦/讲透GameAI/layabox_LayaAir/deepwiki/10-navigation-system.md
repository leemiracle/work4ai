<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 10 Navigation System · fetched 2026-11-12 -->

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/jsBytecodeTargets.mjs
- scripts/navigation-agent.test.cjs
- scripts/navigation-regression.test.cjs
- src/layaAir/jsLibs/recast-navigation-wasm.js
- src/layaAir/jsLibs/recast-navigation-wasm.wasm
- src/layaAir/jsLibs/recast-navigation.js
- src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts
- src/layaAir/laya/navigation/3D/component/BaseNav3DModifle.ts
- src/layaAir/laya/navigation/3D/component/NavAgent.ts
- src/layaAir/laya/navigation/3D/component/NavMeshLink.ts
- src/layaAir/laya/navigation/3D/component/NavMeshModifierVolume.ts
- src/layaAir/laya/navigation/3D/component/NavMeshModifileSurface.ts
- src/layaAir/laya/navigation/3D/component/NavMeshObstacles.ts
- src/layaAir/laya/navigation/common/BaseNavMesh.ts
- src/layaAir/laya/navigation/common/BaseNavigationManager.ts
- src/layaAir/laya/navigation/common/NavigationUtils.ts
- src/layaAir/laya/navigation/common/component/BaseNavAgent.ts
- src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts
- src/layaAir/laya/trail/trail3D/TrailFilter.ts
- tests/physics/README.md
- tests/physics/recast-behavior.json
- tests/physics/recast-regression.cjs

</details>



The LayaAir navigation system provides automated pathfinding and spatial reasoning for both 2D and 3D environments. It leverages the industry-standard **Recast/Detour** library, compiled to WebAssembly (WASM), to handle complex tasks such as mesh generation (voxelization), path smoothing, and dynamic obstacle avoidance.

## System Architecture

The navigation system is divided into two primary domains: 3D (`NavMesh`) and 2D (`NavMesh2D`). Both share a common backend logic based on the Recast/Detour WASM library but expose different component sets tailored to their respective coordinate systems and scene graph structures.

### Core Backend Integration
The engine initializes the navigation backend via `BaseNavigationManager._initialize()`, which loads the Recast WASM module asynchronously during startup [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:27-49](). The WASM binaries (`recast-navigation.js` and `recast-navigation-wasm.js`) supply the underlying pathfinding queries, crowd simulation, and tile cache management [src/layaAir/jsLibs/recast-navigation.js:1-4]().

| Component Type | 3D Entity | 2D Entity | Purpose |
| :--- | :--- | :--- | :--- |
| **Manager** | `NavigationManager` | `Navigation2DManage` | Global orchestration of nav-mesh updates and queries. |
| **Surface** | `NavMeshSurface` | `NavMesh2DSurface` | Defines the geometry used to bake the navigation mesh [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:20-23](). |
| **Agent** | `NavAgent` | `Nav2DAgent` | The moving entity that calculates and follows paths [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-20](). |
| **Obstacle** | `NavMeshObstacles` | `NavMesh2DObstacles` | Dynamic objects that carve holes in the mesh at runtime. |
| **Link** | `NavMeshLink` | `NavMesh2DLink` | Connects disjoint mesh islands (e.g., jump points) [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:73-89](). |

### Navigation System Data Flow
The following diagram illustrates how high-level components interact with the underlying WASM drivers.

```mermaid
graph TD
    subgraph "High-Level API (Natural Language Space)"
        Surface["BaseNavMeshSurface"]
        Agent["BaseNavAgent"]
    end

    subgraph "Engine Core (Code Entity Space)"
        NavMgr["BaseNavigationManager"]
        WasmUtil["NavigationUtils"]
    end

    subgraph "WASM Backend (recast-navigation-wasm.js)"
        RecastWASM["recast-navigation-wasm.wasm"]
        Detour["Detour Pathfinding Logic"]
    end

    Surface -->|Bake| NavMgr
    Agent -->|FindPath| NavMgr
    NavMgr -->|Initialize| WasmUtil
    WasmUtils -->|WebAssembly.instantiate| RecastWASM
    RecastWASM --> Detour
```

**Sources:**
- [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:27-49]()
- [src/layaAir/jsLibs/recast-navigation.js:1-4]()
- [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:20-23]()
- [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-20]()
- [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:73-89]()

---

## 3D Navigation (NavMesh)

The 3D navigation system is integrated into the `Scene3D` environment. It uses `NavigationManager` to handle 3D spatial queries, agent crowds, and tile generation. Key features include voxel-based baking, dynamic re-baking via `NavMeshObstacles`, and modifier volumes for custom cost assignment.

For implementation details, component properties, and WASM backend initialization in 3D scenes, see **[3D Navigation (NavMesh)](#10.1)**.

**Sources:**
- [src/layaAir/jsLibs/recast-navigation.js:1-4]()

---

## 2D Navigation (NavMesh2D)

The 2D navigation system provides pathfinding for 2D sprites and TileMaps using `NavMesh2D` and `NavMesh2DSurface` [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:17-132](). It shares the underlying Recast/Detour mesh architecture, offering arbitrary polygon pathfinding, automatic TileMap integration, and agent steering via `Nav2DAgent`.

For details on 2D integration, modifier areas, and chunk-based navigation grids, see **[2D Navigation (NavMesh2D)](#10.2)**.

**Sources:**
- [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:17-132]()
- [src/layaAir/jsLibs/recast-navigation.js:1-4]()

---

## Initialization and Configuration

The navigation system relies on `RecastConfig` and `NavAreaFlag` instances managed by `BaseNavigationManager` to establish world rules such as cell size, agent height, maximum climb, and area movement costs [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:107-135](). 

### Class Association Diagram

This diagram maps system concepts to the specific classes and memory structures in the Recast WASM library.

```mermaid
classDiagram
    class BaseNavigationManager {
        +Map _navConfigMap
        +Map _areaFlagMap
        +Init(data)
        +update(dt)
    }
    class BaseNavMeshSurface {
        +String agentType
        +TextResource datas
        +getPolyFlags(pos, filter)
        +findNearestPoly(pos, extents, filter)
    }
    class BaseNavAgent {
        +Number radius
        +Number height
        +Number speed
        +set speed(value)
    }
    class RecastConfig {
        +String agentName
        +Number cellSize
        +Number cellHeight
        +Number agentMaxSlope
    }
    
    BaseNavigationManager o-- BaseNavMeshSurface : manages
    BaseNavigationManager o-- RecastConfig : configures
    BaseNavMeshSurface --> BaseNavAgent : guides
```

**Sources:**
- [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:107-135]()
- [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:23-156]()
- [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-134]()
- [src/layaAir/jsLibs/recast-navigation-wasm.js:1-4]()

---

