<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 7 Maps and Terrain · fetched 2026-11-13 -->

# Maps and Terrain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/debug_mode.ipynb](documentation/source/debug_mode.ipynb)
- [metadrive/component/map/base_map.py](metadrive/component/map/base_map.py)
- [metadrive/component/pgblock/pg_block.py](metadrive/component/pgblock/pg_block.py)
- [metadrive/component/road_network/base_road_network.py](metadrive/component/road_network/base_road_network.py)
- [metadrive/component/road_network/edge_road_network.py](metadrive/component/road_network/edge_road_network.py)
- [metadrive/component/road_network/node_road_network.py](metadrive/component/road_network/node_road_network.py)
- [metadrive/engine/core/terrain.py](metadrive/engine/core/terrain.py)
- [metadrive/envs/scenario_env.py](metadrive/envs/scenario_env.py)
- [metadrive/examples/drive_in_real_env.py](metadrive/examples/drive_in_real_env.py)
- [metadrive/shaders/terrain.frag.glsl](metadrive/shaders/terrain.frag.glsl)
- [metadrive/shaders/terrain_effect.yaml](metadrive/shaders/terrain_effect.yaml)
- [metadrive/shaders/terrain_semantics.frag.glsl](metadrive/shaders/terrain_semantics.frag.glsl)
- [metadrive/tests/test_component/test_lane_line_detector.py](metadrive/tests/test_component/test_lane_line_detector.py)
- [metadrive/tests/test_export_record_scenario/test_connectivity.py](metadrive/tests/test_export_record_scenario/test_connectivity.py)
- [metadrive/tests/test_functionality/_test_load_carla_town.py](metadrive/tests/test_functionality/_test_load_carla_town.py)
- [metadrive/tests/test_functionality/test_memory_leak_engine.py](metadrive/tests/test_functionality/test_memory_leak_engine.py)
- [metadrive/tests/test_functionality/test_memory_leak_pg_map.py](metadrive/tests/test_functionality/test_memory_leak_pg_map.py)
- [metadrive/tests/test_functionality/test_read_data.py](metadrive/tests/test_functionality/test_read_data.py)
- [metadrive/tests/vis_functionality/vis_point_cloud.py](metadrive/tests/vis_functionality/vis_point_cloud.py)
- [metadrive/tests/vis_functionality/vis_semantic_cam.py](metadrive/tests/vis_functionality/vis_semantic_cam.py)
- [metadrive/utils/config.py](metadrive/utils/config.py)

</details>



**Purpose:** This page documents the map and terrain subsystems in MetaDrive, which are responsible for constructing the physical world where vehicles navigate. The system provides two main paradigms: **procedural generation** using modular blocks for infinite random environments, and **scenario-based loading** from real-world datasets. This document covers road network representations, terrain rendering, collision mesh generation, and the shader-based visualization system.

For information about how maps are loaded and managed by environments, see [Environment Types](#4). For details on physics simulation with terrain collision, see [Objects and Physics](#5). For camera and semantic rendering, see [Sensors and Observations](#6).

---

## System Overview

The map and terrain system consists of three main layers:

**Diagram: Maps and Terrain System Architecture**
```mermaid
graph TB
    subgraph "Road Network Layer"
        BaseRoadNetwork["BaseRoadNetwork<br/>(Abstract Interface)"]
        NodeRoadNet["NodeRoadNetwork<br/>(Procedural: Node-based)"]
        EdgeRoadNet["EdgeRoadNetwork<br/>(Scenario: Edge-based)"]
        OpenDriveNet["OpenDriveRoadNetwork<br/>(OpenDRIVE Format)"]
    end
    
    subgraph "Map Generation Layer"
        BaseMap["BaseMap<br/>(get_semantic_map<br/>get_height_map)"]
        PGMap["PGMap<br/>(Block Assembly)"]
        ScenarioMap["ScenarioMap<br/>(Dataset Loading)"]
        PGBlock["PGBlock<br/>(Modular Segments)"]
        PGSocket["PGBlockSocket<br/>(Connection Points)"]
    end
    
    subgraph "Physical World Layer"
        Terrain["Terrain<br/>(Collision + Visual)"]
        CollisionMesh["BulletHeightfieldShape<br/>(Physics)"]
        VisualMesh["ShaderTerrainMesh<br/>(3D Rendering)"]
        TerrainShader["terrain.frag.glsl<br/>(Texture Splatting)"]
    end
    
    BaseRoadNetwork --> NodeRoadNet
    BaseRoadNetwork --> EdgeRoadNet
    EdgeRoadNet --> OpenDriveNet
    
    NodeRoadNet --> PGBlock
    PGBlock --> PGSocket
    PGBlock --> PGMap
    
    EdgeRoadNet --> ScenarioMap
    
    BaseMap --> PGMap
    BaseMap --> ScenarioMap
    
    BaseMap --> Terrain
    Terrain --> CollisionMesh
    Terrain --> VisualMesh
    VisualMesh --> TerrainShader
```

**Sources:** [metadrive/component/map/base_map.py:17-343](), [metadrive/engine/core/terrain.py:29-727](), [metadrive/component/road_network/node_road_network.py:68-349](), [metadrive/component/road_network/edge_road_network.py:14-148]()

---

## Road Network Representations

Road networks provide an abstract graph structure for querying lane connectivity, pathfinding, and navigation. MetaDrive supports three representations:

**Diagram: Road Network Class Hierarchy**
```mermaid
classDiagram
    class BaseRoadNetwork {
        +graph
        +bounding_box
        +get_bounding_box()
        +get_center_point()
        +add_lane()
        +get_lane(index)
        +get_closest_lane_index(position)
        +shortest_path(start, goal)
        +get_map_features()
    }
    
    class NodeRoadNetwork {
        +graph: Dict[str, Dict[str, List[Lane]]]
        +indices: List[LaneIndex]
        +after_init()
        +add_road(road, lanes)
        +bfs_paths(start, goal)
        +get_positive_lanes()
        +get_negative_lanes()
    }
    
    class EdgeRoadNetwork {
        +graph: Dict[str, lane_info]
        +add_lane(lane)
        +get_peer_lanes_from_index()
        +bfs_paths(start, goal)
    }
    
    class OpenDriveRoadNetwork {
    }
    
    BaseRoadNetwork <|-- NodeRoadNetwork
    BaseRoadNetwork <|-- EdgeRoadNetwork
    EdgeRoadNetwork <|-- OpenDriveRoadNetwork
```

**Sources:** [metadrive/component/road_network/base_road_network.py:12-124](), [metadrive/component/road_network/node_road_network.py:68-349](), [metadrive/component/road_network/edge_road_network.py:14-148]()

### NodeRoadNetwork (Procedural)

`NodeRoadNetwork` represents roads as **edges between nodes**, where each node is a road segment junction. This is used for procedural generation with `PGBlock`.

**Key Features:**
- Graph structure: `Dict[start_node, Dict[end_node, List[Lane]]]`
- A road from node A to B contains multiple lanes (e.g., 3-lane highway)
- Efficient BFS pathfinding with `bfs_paths(start, goal)`
- Lazy initialization with `after_init()` to build lookup tables

**Example graph structure:**
```
"0C0_1_" -> "1S0_0_" : [Lane0, Lane1, Lane2]  # 3 lanes from Curve to Straight
"1S0_0_" -> "2I0_1_" : [Lane0, Lane1]         # 2 lanes from Straight to Intersection
```

**Sources:** [metadrive/component/road_network/node_road_network.py:68-123](), [metadrive/component/road_network/node_road_network.py:242-278]()

### EdgeRoadNetwork (Scenario-Based)

`EdgeRoadNetwork` represents **each lane as a node**, with edges showing lane connectivity. This is used for real-world scenarios from Waymo/nuScenes datasets.

**Key Features:**
- Graph structure: `Dict[lane_id, lane_info(lane, entry_lanes, exit_lanes, left_lanes, right_lanes)]`
- Each lane knows its neighbors and successors
- More natural for real-world data where lane topology is explicit

**Example graph structure:**
```python
lane_info(
    lane=Lane("lane_1"),
    entry_lanes=["lane_0"],
    exit_lanes=["lane_2", "lane_3"],
    left_lanes=["lane_4"],
    right_lanes=[]
)
```

**Sources:** [metadrive/component/road_network/edge_road_network.py:14-48](), [metadrive/component/road_network/edge_road_network.py:114-129]()

### LaneIndex and Pathfinding

Both network types support:
- **`get_lane(index)`**: Retrieve lane by index (tuple format varies by type)
- **`get_closest_lane_index(position)`**: Find nearest lane to a 2D position
- **`shortest_path(start, goal)`**: BFS-based pathfinding
- **`get_map_features(interval)`**: Export polylines/polygons for visualization

**Sources:** [metadrive/component/road_network/node_road_network.py:219-241](), [metadrive/component/road_network/edge_road_network.py:60-88]()

---

## Procedural Block System

Procedural generation constructs infinite random maps by assembling modular `PGBlock` components connected via `PGBlockSocket` interfaces.

**Diagram: Procedural Block Connection System**
```mermaid
graph LR
    subgraph Block1["PGBlock: Straight"]
        Socket1_Out["PGBlockSocket<br/>positive: Road(A→B)<br/>negative: Road(B→A)"]
    end
    
    subgraph Block2["PGBlock: Curve"]
        Socket2_In["PGBlockSocket<br/>positive: Road(B→C)<br/>negative: Road(C→B)"]
        Socket2_Out["PGBlockSocket<br/>positive: Road(C→D)<br/>negative: Road(D→C)"]
    end
    
    subgraph Block3["PGBlock: Intersection"]
        Socket3_In["PGBlockSocket<br/>positive: Road(D→E)<br/>negative: Road(E→D)"]
    end
    
    Socket1_Out -.connects.-> Socket2_In
    Socket2_Out -.connects.-> Socket3_In
    
    style Socket1_Out fill:#f0f0f0
    style Socket2_In fill:#f0f0f0
    style Socket2_Out fill:#f0f0f0
    style Socket3_In fill:#f0f0f0
```

**Sources:** [metadrive/component/pgblock/pg_block.py:19-60](), [metadrive/component/pgblock/pg_block.py:62-127]()

### PGBlockSocket

A `PGBlockSocket` represents a bidirectional connection point containing:
- **`positive_road`**: Road in the forward direction (e.g., right lane)
- **`negative_road`**: Road in the reverse direction (e.g., left lane)
- **`index`**: Unique identifier like `"0C0-socket0"`

**Connection logic:**
1. Previous block's output socket `positive_road` end node = Current block input socket `positive_road` start node
2. Negative roads flow in opposite direction for bidirectional traffic

**Sources:** [metadrive/component/pgblock/pg_block.py:19-60]()

### PGBlock Base Class

`PGBlock` is the abstract base for all block types (Straight, Curve, Intersection, Roundabout, etc.). Key responsibilities:

| Method/Attribute | Purpose |
|------------------|---------|
| `_sample_topology()` | Sample a new topology and validate no road intersections |
| `_try_plug_into_previous_block()` | Connect this block to previous block's socket |
| `add_sockets(socket)` | Register output sockets for next blocks |
| `add_respawn_roads(road)` | Mark roads where vehicles can spawn |
| `create_in_world()` | Construct lanes, lane lines, sidewalks in physics/render world |

**Block naming convention:**
- Block ID: `"{block_index}{ID}"` (e.g., `"5C0"` = 5th block, Curve type 0)
- Road nodes: `"{block_index}{ID}{part_idx}-{road_idx}-"` (e.g., `"5C0_1_-2-"`)
- Socket index: `"{block_name}-socket{idx}"` (e.g., `"5C0-socket0"`)

**Sources:** [metadrive/component/pgblock/pg_block.py:62-127](), [metadrive/component/pgblock/pg_block.py:218-234](), [metadrive/component/pgblock/pg_block.py:248-266]()

### Lane Line and Sidewalk Construction

When `create_in_world()` is called, `PGBlock` constructs:

1. **Lanes**: Drivable surfaces with collision detection
2. **Lane Lines**: Broken (dashed) or continuous (solid) markings
3. **Sidewalks**: Elevated surfaces adjacent to roads

**Lane line types:**
- `PGLineType.CONTINUOUS`: Solid white/yellow lines (no lane change)
- `PGLineType.BROKEN`: Dashed lines (lane change allowed)
- `PGLineType.SIDE`: Boundary with sidewalk generation
- `PGLineType.GUARDRAIL`: Boundary with elevated guardrail

**Sources:** [metadrive/component/pgblock/pg_block.py:248-359]()

---

## Map Generation and Management

### BaseMap Interface

`BaseMap` is the abstract interface all maps implement:

**Key methods:**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_semantic_map(center, size, pixels_per_meter)` | `np.ndarray` | Generate color-coded semantic map for terrain |
| `get_height_map(center, size, pixels_per_meter)` | `np.ndarray` | Generate height map for terrain collision |
| `get_map_features(interval)` | `dict` | Export all polylines/polygons for lanes/lines |
| `get_center_point()` | `(float, float)` | Calculate map center from bounding box |
| `attach_to_world(parent_np, physics_world)` | `None` | Attach all blocks to rendering/physics |

**Sources:** [metadrive/component/map/base_map.py:17-142](), [metadrive/component/map/base_map.py:183-278]()

### Semantic Map Generation

The `get_semantic_map()` method generates a pixel map where each pixel's color encodes terrain type:

**Diagram: Semantic Map Generation Pipeline**
```mermaid
graph TB
    GetFeatures["get_map_features(interval=2)<br/>Returns polylines + polygons"]
    
    ProcessLanes["Process Lanes<br/>Fill lane polygons<br/>with lane color"]
    
    ProcessLines["Process Lane Lines<br/>Draw polylines<br/>(broken: dashed, continuous: solid)"]
    
    ProcessCrosswalk["Process Crosswalks<br/>Fill polygon + encode angle<br/>in color value"]
    
    OutputArray["Output: np.ndarray<br/>(size*ppm, size*ppm, 1)<br/>uint8 semantic colors"]
    
    GetFeatures --> ProcessLanes
    ProcessLanes --> ProcessLines
    ProcessLines --> ProcessCrosswalk
    ProcessCrosswalk --> OutputArray
```

**Color encoding scheme** (defined in `MapTerrainSemanticColor`):
- Ground: 5
- Lane surface: 21 (road)
- White lane line: 11
- Yellow lane line: 31
- Crosswalk: 40-220 (value encodes rotation angle)

**Sources:** [metadrive/component/map/base_map.py:183-278]()

### Height Map Generation

The `get_height_map()` method creates a binary height field:

```python
# Pseudo-code flow
mask = np.zeros([size * pixels_per_meter, size * pixels_per_meter, 1])
for polygon in lane_polygons + sidewalk_polygons:
    cv2.fillPoly(mask, polygon, color=[height])  # height typically 1
if extension > 1:
    mask = cv2.dilate(mask, kernel)  # Extend drivable area
return mask
```

**Parameters:**
- `extension`: Margin around drivable area (default 2m)
- `height`: Height value for drivable area (default 1)
- Result is dilated to smooth edges and extend boundaries

**Sources:** [metadrive/component/map/base_map.py:281-334]()

---

## Terrain System

The `Terrain` class in [metadrive/engine/core/terrain.py]() is responsible for:
1. **Collision mesh**: Physics heightfield for vehicle-terrain interaction
2. **Visual mesh**: High-quality 3D rendering with textures and shaders
3. **Coordinate management**: Position terrain relative to map center

**Diagram: Terrain Generation Flow**
```mermaid
graph TB
    LoadHeightfield["Load base heightfield<br/>heightfield.png (2048x2048)"]
    
    GetDrivableRegion["get_drivable_region(center)<br/>Boolean mask of roads"]
    
    ModifyHeightfield["Modify heightfield:<br/>Roads → flat (offset)<br/>Off-road → terrain height"]
    
    subgraph "If use_mesh_terrain"
        GenCollision["Generate collision mesh<br/>BulletHeightfieldShape<br/>from modified heightfield"]
    end
    
    subgraph "If render"
        LoadTextures["Load textures:<br/>grass, rock, asphalt, crosswalk"]
        GenSemantic["Generate semantic map<br/>get_terrain_semantics(center)"]
        CreateShaderMesh["Create ShaderTerrainMesh<br/>+ set shader inputs"]
        LoadShader["Load terrain.frag.glsl<br/>for texture splatting"]
    end
    
    LoadHeightfield --> GetDrivableRegion
    GetDrivableRegion --> ModifyHeightfield
    ModifyHeightfield --> GenCollision
    ModifyHeightfield --> LoadTextures
    LoadTextures --> GenSemantic
    GenSemantic --> CreateShaderMesh
    CreateShaderMesh --> LoadShader
```

**Sources:** [metadrive/engine/core/terrain.py:40-169]()

### Configuration Parameters

Key terrain configuration from `Terrain.__init__`:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `use_mesh_terrain` | `True` | Enable 3D collision mesh (vs flat plane) |
| `full_size_mesh` | `False` | Use full 2048m terrain (vs just road region) |
| `height_scale` | computed | Vertical scale factor for heightfield |
| `drivable_area_extension` | configurable | Margin around roads in meters |
| `map_region_size` | `1024` | Size of map region in meters |

**Sources:** [metadrive/engine/core/terrain.py:40-73]()

### Collision Mesh Generation

The `_generate_collision_mesh()` method creates a physics shape for terrain:

```python
# Key steps (simplified)
mesh = heightfield_img  # uint16 array
mesh = np.flipud(mesh)  # Flip for Panda3D coordinate system
mesh = cv2.resize(mesh, (shape[0]+1, shape[1]+1))  # Add 1 pixel border
# Save to temporary PNG
cv2.imwrite(temp_path, mesh)
p = PNMImage(Filename(temp_path))
shape = BulletHeightfieldShape(p, height_scale * 2, ZUp)
shape.setUseDiamondSubdivision(True)
node = BulletRigidBodyNode(MetaDriveType.GROUND)
node.addShape(shape)
# Attach to physics world
```

**Important notes:**
- Heightfield must be power-of-2 + 1 size for `ShaderTerrainMesh` compatibility
- Diamond subdivision improves triangle mesh quality
- Collision mesh is static (infinite mass, no dynamics)

**Sources:** [metadrive/engine/core/terrain.py:314-346]()

### Visual Mesh Generation

The `_generate_mesh_vis_terrain()` method creates the rendered terrain:

**Key components:**

1. **ShaderTerrainMesh**: Panda3D's LOD terrain system
   - Automatically adjusts triangle density based on camera distance
   - `target_triangle_width=10`: Each triangle ~10 pixels on screen
   - `chunk_size=128`: Divides terrain into 128x128 chunks

2. **Texture inputs:**
   - `heightfield_tex`: 16-bit height texture
   - `attribute_tex`: Semantic map (1-channel uint8)
   - Multiple material textures (grass, rock, asphalt) with normals and roughness

3. **Shader tags:**
   - Set `CameraTagStateKey.Semantic`, `RGB`, `Depth` tags
   - Enables multi-pass rendering for different camera types

**Sources:** [metadrive/engine/core/terrain.py:191-238]()

### Texture Loading and Management

Terrain uses multiple texture layers for realistic rendering:

| Texture Type | Purpose | Files |
|--------------|---------|-------|
| **Grass** | Natural ground | `grass_tex`, `grass_normal`, `grass_rough` |
| **Rock** | Steep slopes | `rock_tex`, `rock_normal`, `rock_rough` |
| **Rock 2** | Alternative ground | `rock_tex_2`, `rock_normal_2`, `rock_rough_2` |
| **Asphalt** | Road surface | `road_tex`, `road_normal`, `road_rough` |
| **Crosswalk** | Pedestrian crossing | Generated from `road_tex` with stripes |

**Texture wrapping:**
- U-wrap: `WMMirror` (mirror at boundaries)
- V-wrap: `WMRepeat` (repeat seamlessly)
- Anisotropic filtering: 1x (performance optimization)

**Texture ratios** (texture repeats per terrain):
- `grass_tex_ratio = 64 * terrain_size / 512`
- `rock_tex_ratio = 512 * terrain_size / 2048`
- `road_tex_ratio = 128 * terrain_size / 2048`

**Sources:** [metadrive/engine/core/terrain.py:412-546]()

---

## Terrain Shaders

The terrain rendering uses custom GLSL shaders for texture splatting and semantic-based coloring.

**Diagram: Shader Rendering Pipeline**
```mermaid
graph TB
    VertexShader["terrain.vert.glsl<br/>(if not using render pipeline)"]
    
    TerrainEffect["terrain_effect.yaml<br/>(Render Pipeline config)"]
    
    FragmentShader["terrain.frag.glsl<br/>Main fragment shader"]
    
    subgraph "Shader Inputs"
        Heightfield["ShaderTerrainMesh.heightfield<br/>16-bit height texture"]
        AttributeTex["attribute_tex<br/>Semantic map"]
        MaterialTextures["Material textures:<br/>grass, rock, road, crosswalk"]
        LightInputs["Light sources<br/>Camera position<br/>PSSM shadow atlas"]
    end
    
    subgraph "Shader Stages"
        ComputeNormal["Compute terrain normal<br/>from heightfield derivatives"]
        CheckSemantic["Check attribute_tex value<br/>Road vs Natural terrain"]
        RoadPath["If Road:<br/>Sample road/line/crosswalk<br/>textures"]
        NaturalPath["If Natural:<br/>Texture splatting based<br/>on slope + height"]
        Lighting["Apply lighting:<br/>Static diffuse<br/>Dynamic shadows (PSSM)"]
        Fog["Apply distance fog"]
    end
    
    Output["Output: vec4 color"]
    
    TerrainEffect --> FragmentShader
    Heightfield --> ComputeNormal
    AttributeTex --> CheckSemantic
    ComputeNormal --> CheckSemantic
    CheckSemantic --> RoadPath
    CheckSemantic --> NaturalPath
    MaterialTextures --> RoadPath
    MaterialTextures --> NaturalPath
    RoadPath --> Lighting
    NaturalPath --> Lighting
    LightInputs --> Lighting
    Lighting --> Fog
    Fog --> Output
```

**Sources:** [metadrive/shaders/terrain.frag.glsl:1-264](), [metadrive/shaders/terrain_effect.yaml:1-219]()

### Fragment Shader: Semantic-Based Rendering

The fragment shader ([terrain.frag.glsl:89-264]()) implements a two-path rendering system:

**Road path** (if `attribute_tex.r > 0.01`):
```glsl
float value = attri.r * 255;
if (value > 5) {
    if (value < 16) {
        diffuse = vec3(1.0, 1.0, 1.0);  // White lane line
    } else if (value < 26) {
        diffuse = texture(road_tex, terrain_uv * road_tex_ratio).rgb;  // Road
    } else if (value < 34) {
        diffuse = vec3(1.0, 0.78, 0.0);  // Yellow lane line
    } else if (value > 39 && value < 222) {
        // Crosswalk: decode rotation angle from value
        float theta = (value - 40) * 2 / 180.0 * 3.1415926535;
        vec2 rotated_uv = rotate(terrain_uv, theta);
        diffuse = texture(crosswalk_tex, rotated_uv * road_tex_ratio).rgb;
    }
}
```

**Natural terrain path** (if no semantic override):
```glsl
float slope = 1.0 - terrain_normal.z;
float height = average_heightfield_samples / height_scale;

// Texture splatting weights
float grass = saturate(1.0 - rock - rock_2);
float rock = saturate(pow(slope, 1.2) * 15);
float rock_2 = saturate(0.8 * (height - 0.07)) * saturate(pow(1.0 - slope, 2)) * 2.0;

// Blend textures
diffuse = texture(grass_tex, uv * grass_tex_ratio).rgb * grass
        + texture(rock_tex, uv * rock_tex_ratio).rgb * rock
        + texture(rock_tex_2, uv * rock_tex_ratio_2).rgb * rock_2;
```

**Sources:** [metadrive/shaders/terrain.frag.glsl:89-168]()

### Normal Map Computation

Terrain normals are computed from heightfield derivatives:

```glsl
vec3 pixel_size = vec3(1.0, -1.0, 0) / textureSize(ShaderTerrainMesh.heightfield, 0).xxx;
float h_u0 = texture(ShaderTerrainMesh.heightfield, terrain_uv + pixel_size.yz).x * height_scale;
float h_u1 = texture(ShaderTerrainMesh.heightfield, terrain_uv + pixel_size.xz).x * height_scale;
float h_v0 = texture(ShaderTerrainMesh.heightfield, terrain_uv + pixel_size.zy).x * height_scale;
float h_v1 = texture(ShaderTerrainMesh.heightfield, terrain_uv + pixel_size.zx).x * height_scale;

vec3 tangent = normalize(vec3(1, 0, h_u1 - h_u0));
vec3 binormal = normalize(vec3(0, 1, h_v1 - h_v0));
vec3 terrain_normal = normalize(cross(tangent, binormal));
```

This creates a TBN (Tangent-Bitangent-Normal) matrix used to transform texture-space normals to world space.

**Sources:** [metadrive/shaders/terrain.frag.glsl:92-107]()

### Shadow Rendering (PSSM)

The shader implements Parallel-Split Shadow Mapping (PSSM) with 2 splits for dynamic shadows:

1. **Split selection**: Find which shadow map cascade contains the fragment
2. **Shadow sampling**: 3x3 PCF (Percentage Closer Filtering) for soft shadows
3. **Shadow factor**: Multiply lighting by shadow factor (0.0 = full shadow, 1.0 = no shadow)

```glsl
// Simplified PSSM logic
for (int i = 0; i < split_count; ++i) {
    vec3 projected = project(pssm_mvps[i], vtx_pos);
    if (projected in bounds) {
        split = i;
        break;
    }
}
// PCF sampling
for (int x = -1; x <= 1; x++) {
    for (int y = -1; y <= 1; y++) {
        shadow_factor += step(ref_depth, texture(PSSMShadowAtlas, coord + offset).r);
    }
}
shadow_factor /= 9.0;
shading *= shadow_factor;
```

**Sources:** [metadrive/shaders/terrain.frag.glsl:197-239]()

### Semantic Camera Shader

For semantic camera rendering, a simplified shader ([terrain_semantics.frag.glsl:1-102]()) outputs semantic colors directly:

```glsl
// Semantic colors passed as uniforms
uniform vec3 crosswalk_semantics;
uniform vec3 lane_line_semantics;
uniform vec3 road_semantics;
uniform vec3 ground_semantics;

// Output semantic color based on attribute_tex value
if (value < 14) {
    diffuse = lane_line_semantics;  // Yellow line
} else if (value < 23) {
    diffuse = road_semantics;
} else if (value < 31) {
    diffuse = lane_line_semantics;  // White line
} else if (value > 39 && value < 221) {
    diffuse = crosswalk_semantics;
} else {
    diffuse = ground_semantics;
}
```

**Sources:** [metadrive/shaders/terrain_semantics.frag.glsl:61-102]()

---

## Integration Examples

### Scenario Environment Map Loading

When `ScenarioEnv` resets, the terrain system is updated with the current map:

```python
# metadrive/envs/scenario_env.py flow (simplified)
def reset(self, seed):
    # Data manager loads scenario
    self.engine.data_manager.set_scenario(scenario_id)
    
    # Map manager creates EdgeRoadNetwork from scenario data
    self.engine.map_manager.reset(scenario_data)
    
    # Terrain queries map for semantic/height data
    center = self.engine.current_map.get_center_point()
    self.engine.terrain.reset(center)
    
    # Inside terrain.reset():
    drivable_region = self.get_drivable_region(center)  # From map
    heightfield = modify_heightfield(self.heightfield_img, drivable_region)
    self._generate_collision_mesh(heightfield)
    
    semantic_map = self.get_terrain_semantics(center)  # From map
    self._generate_mesh_vis_terrain(size, heightfield_tex, semantic_map)
```

**Sources:** [metadrive/envs/scenario_env.py:107-169](), [metadrive/engine/core/terrain.py:107-169]()

### Debugging Terrain and Maps

Several debugging options are available:

| Config Key | Effect |
|------------|--------|
| `show_coordinates=True` | Display lane coordinate systems (longitudinal/lateral axes) |
| `debug_static_world=True` | Visualize static physics objects (lanes, sidewalks) |
| `use_mesh_terrain=False` | Use flat plane collision (faster, less realistic) |
| `use_render=True` | Enable visual rendering (required for terrain visualization) |

**Shader reloading** (for development):
```python
env.engine.accept("9", env.engine.terrain.reload_terrain_shader)
# Press "9" key to reload terrain.frag.glsl without restarting
```

**Sources:** [documentation/source/debug_mode.ipynb:59-63](), [metadrive/engine/core/terrain.py:302-312]()

---

## Summary Table: Map and Terrain Components

| Component | File Path | Primary Purpose |
|-----------|-----------|-----------------|
| `BaseRoadNetwork` | [metadrive/component/road_network/base_road_network.py]() | Abstract interface for road graph queries |
| `NodeRoadNetwork` | [metadrive/component/road_network/node_road_network.py]() | Node-based graph for procedural generation |
| `EdgeRoadNetwork` | [metadrive/component/road_network/edge_road_network.py]() | Edge-based graph for scenario loading |
| `BaseMap` | [metadrive/component/map/base_map.py]() | Map interface with semantic/height map generation |
| `PGBlock` | [metadrive/component/pgblock/pg_block.py]() | Modular road segments for procedural generation |
| `PGBlockSocket` | [metadrive/component/pgblock/pg_block.py:19-60]() | Connection interface between blocks |
| `Terrain` | [metadrive/engine/core/terrain.py]() | Physics collision mesh + visual rendering |
| `terrain.frag.glsl` | [metadrive/shaders/terrain.frag.glsl]() | Fragment shader for texture splatting |
| `terrain_effect.yaml` | [metadrive/shaders/terrain_effect.yaml]() | Render pipeline configuration |

---

