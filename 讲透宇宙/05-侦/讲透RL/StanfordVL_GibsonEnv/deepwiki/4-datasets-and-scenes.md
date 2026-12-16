<!-- source: DeepWiki mcp.deepwiki.com · repo StanfordVL/GibsonEnv · page 4 Datasets and Scenes · fetched 2026-11-13 -->

# Datasets and Scenes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gibson/data/README.md](gibson/data/README.md)
- [gibson/data/data.json](gibson/data/data.json)
- [gibson/data/visualize_path.py](gibson/data/visualize_path.py)
- [misc/spaces.png](misc/spaces.png)

</details>



This document covers the Gibson dataset structure, scene data organization, and navigation scenarios used within GibsonEnv. The Gibson dataset provides the foundational 3D environments for simulation, consisting of 572 real-world scanned spaces with 1440 floors total. For information about scene loading and physics integration, see [Scene Processing and Management](#4.1). For details about semantic annotation support, see [Semantic Rendering](#7.1).

## Dataset Overview and Composition

The Gibson dataset consists of 572 diverse indoor spaces captured from real environments, providing a comprehensive foundation for embodied AI research. The dataset covers households, offices, hotels, venues, museums, hospitals, and construction sites, totaling 1440 individual floors across all models.

```mermaid
graph TD
    A["Gibson Dataset<br/>572 Models, 1440 Floors"] --> B["Household Spaces"]
    A --> C["Office Buildings"] 
    A --> D["Hotels & Venues"]
    A --> E["Museums & Public"]
    A --> F["Hospitals & Medical"]
    A --> G["Construction Sites"]
    
    B --> H["Single Family Homes"]
    B --> I["Apartments"]
    C --> J["Corporate Offices"]
    C --> K["Small Businesses"]
    D --> L["Hotel Rooms"]
    D --> M["Event Venues"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Dataset Access and Licensing**

The complete dataset is available through a license agreement, with separate download processes for different components:

| Component | Size | Access Method |
|-----------|------|---------------|
| Full Gibson Database | 89 GiB | License agreement form |
| Stanford 2D-3D-Semantics | Included | Same license form |
| Matterport3D Integration | 39.09 GiB | Separate Terms of Use |

Sources: [gibson/data/README.md:18-27]()

## Dataset Splits and Organization

The dataset provides four standardized partitions to accommodate different computational requirements and research needs. Each partition includes train/validation/test splits for systematic evaluation.

```mermaid
graph LR
    A["Dataset Partitions"] --> B["Tiny<br/>35 models<br/>8 GiB"]
    A --> C["Medium<br/>140 models<br/>21 GiB"]
    A --> D["Full<br/>500 models<br/>65 GiB"]
    A --> E["Full+<br/>572 models<br/>89 GiB"]
    
    B --> F["Train: 25<br/>Val: 5<br/>Test: 5"]
    C --> G["Train: 100<br/>Val: 20<br/>Test: 20"]
    D --> H["Train: 360<br/>Val: 70<br/>Test: 70"]
    E --> I["Train: 412<br/>Val: 80<br/>Test: 80"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Split Selection Criteria**

Models are sorted by a linear combination of architectural complexity metrics:
- `floor`: Number of floors in the space
- `area`: Total metric floor area  
- `ssa`: Specific Surface Area (clutter measure)
- `navigation_complexity`: Path complexity metric

The `Tiny` subset contains models with the highest complexity scores, with `Medium` inclusive of `Tiny`, and `Full` inclusive of `Medium`.

**Hole Filling Quality**

| Split | Hole Filled Percentage | Quality Level |
|-------|----------------------|---------------|
| Tiny, Medium, Full | 100% | Manual + automatic techniques |
| Full+ | 90.9% | Automatic techniques only |

Sources: [gibson/data/README.md:69-81]()

## Scene Data Structure and File Formats

Each space in the dataset follows a standardized directory structure containing multiple data modalities and metadata files.

```mermaid
graph TD
    A["Model Directory<br/>(e.g., 'Allensville')"] --> B["mesh.obj<br/>3D Mesh"]
    A --> C["mesh_z_up.obj<br/>Physics Engine Mesh"]
    A --> D["camera_poses.csv<br/>Camera Locations"]
    A --> E["semantic.obj<br/>(Optional Semantic Mesh)"]
    A --> F["pano/ Directory"]
    
    F --> G["pano/points/<br/>Camera Metadata"]
    F --> H["pano/rgb/<br/>RGB Images"]
    F --> I["pano/mist/<br/>Depth Images"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#e8f4fd,stroke:#1976d2,stroke-width:1px
```

**Model Metadata Structure**

Each model's metadata is stored in `data.json` with the following schema:

```mermaid
graph LR
    A["data.json Entry"] --> B["id: 'Allensville'"]
    A --> C["name: 'model-489'"]
    A --> D["split_* Fields"]
    A --> E["stats Object"]
    
    D --> F["split_full: 'train'"]
    D --> G["split_medium: 'train'"]
    D --> H["split_tiny: 'train'"]
    
    E --> I["area: 80.306"]
    E --> J["floor: 1"]
    E --> K["navigation_complexity: 5.35"]
    E --> L["room: 7"]
    E --> M["ssa: 0.885"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [gibson/data/README.md:56-67](), [gibson/data/data.json:108-121]()

## Navigation Scenarios and Waypoints

The dataset includes standardized point-to-point navigation episodes for benchmarking navigation algorithms. Each space provides 100 navigation episodes with ground truth optimal paths and waypoints.

```mermaid
graph TD
    A["Navigation Scenarios"] --> B["Episode Definition"]
    A --> C["Waypoint System"]
    A --> D["Visualization Tools"]
    
    B --> E["split: train/val/test"]
    B --> F["task: 'p' (point_goal)"]
    B --> G["sceneId: Model ID"]
    B --> H["level: Floor Number"]
    B --> I["Start Position<br/>(startX, startY, startZ, startAngle)"]
    B --> J["Goal Position<br/>(goalX, goalY, goalZ)"]
    B --> K["Distance Metrics<br/>(dist, pathDist)"]
    
    C --> L["JSON Waypoint Files"]
    C --> M["A* Navigation Paths"]
    
    D --> N["visualize_path.py"]
    D --> O["Blender Integration"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Navigation Episode Schema**

Each navigation episode contains:

| Field | Type | Description |
|-------|------|-------------|
| `split` | string | Dataset split (train/val/test) |
| `task` | string | Task type identifier ('p' for point_goal) |
| `sceneId` | string | Model identifier |
| `level` | integer | Floor level (starting from 0) |
| `startX`, `startY`, `startZ` | float | Agent starting coordinates |
| `startAngle` | float | Starting azimuth angle |
| `goalX`, `goalY`, `goalZ` | float | Goal position coordinates |
| `dist` | float | Euclidean distance to goal |
| `pathDist` | float | Geodesic distance along optimal path |

**Waypoint Visualization System**

The `visualize_path.py` script provides Blender-based visualization of navigation paths:

```mermaid
graph LR
    A["visualize_path.py"] --> B["import_obj()"]
    A --> C["visualize()"]
    A --> D["capture_top()"]
    
    B --> E["Load mesh_z_up.obj"]
    C --> F["Create Path Spheres"]
    C --> G["Apply Materials"]
    D --> H["Set Camera Position"]
    D --> I["Render Scene"]
    
    F --> J["Start: Green Sphere"]
    F --> K["End: Default Sphere"]
    F --> L["Waypoints: Red Spheres"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [gibson/data/README.md:82-98](), [gibson/data/README.md:123-147](), [gibson/data/visualize_path.py:37-55]()

## Dataset Metrics and Evaluation

The dataset includes comprehensive metrics for characterizing the complexity and navigability of each environment.

**Architectural Metrics**

| Metric | Calculation Method | Purpose |
|--------|-------------------|---------|
| **Floor Number** | DBSCAN clustering by height | Capture multi-level spaces |
| **Area** | ConvexHull of floor samples | Total navigable space |
| **SSA (Specific Surface Area)** | Inner surface / convex hull volume | Clutter measurement |
| **Navigation Complexity** | max(A* distance / straight distance) | Path difficulty |

**Navigation Complexity Calculation**

The navigation complexity metric quantifies the difficulty of navigating between arbitrary points within the same floor:

```mermaid
graph TD
    A["Navigation Complexity"] --> B["Sample Point Pairs"]
    A --> C["Calculate A* Distance"]
    A --> D["Calculate Euclidean Distance"]
    A --> E["Compute Ratio"]
    
    B --> F["Random Points on Same Floor"]
    C --> G["Shortest Navigable Path"]
    D --> H["Straight Line Distance"]
    E --> I["A* Distance / Euclidean Distance"]
    E --> J["Take Maximum Across All Pairs"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Dataset Quality Metrics**

The complexity distribution across dataset splits ensures appropriate challenge levels:

| Split | Min Complexity | Max Complexity | Mean Area (m²) |
|-------|----------------|----------------|----------------|
| Tiny | 5.35 | 10.038 | 350-400 |
| Medium | 3.2 | 8.813 | 250-500 |
| Full | 1.0 | 8.813 | 150-600 |
| Full+ | 1.0 | 10.038 | 100-4000 |

Sources: [gibson/data/README.md:100-122]()

---

