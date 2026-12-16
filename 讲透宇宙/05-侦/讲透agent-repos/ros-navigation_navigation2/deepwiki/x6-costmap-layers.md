<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page Costmap Layers · fetched 2026-11-19 -->

# Costmap Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_amcl/CMakeLists.txt](nav2_amcl/CMakeLists.txt)
- [nav2_amcl/include/nav2_amcl/amcl_node.hpp](nav2_amcl/include/nav2_amcl/amcl_node.hpp)
- [nav2_amcl/src/amcl_node.cpp](nav2_amcl/src/amcl_node.cpp)
- [nav2_amcl/src/main.cpp](nav2_amcl/src/main.cpp)
- [nav2_amcl/test/CMakeLists.txt](nav2_amcl/test/CMakeLists.txt)
- [nav2_amcl/test/test_dynamic_parameters.cpp](nav2_amcl/test/test_dynamic_parameters.cpp)
- [nav2_amcl/test/test_pose_persistence.cpp](nav2_amcl/test/test_pose_persistence.cpp)
- [nav2_costmap_2d/CMakeLists.txt](nav2_costmap_2d/CMakeLists.txt)
- [nav2_costmap_2d/costmap_plugins.xml](nav2_costmap_2d/costmap_plugins.xml)
- [nav2_costmap_2d/include/nav2_costmap_2d/costmap_2d_ros.hpp](nav2_costmap_2d/include/nav2_costmap_2d/costmap_2d_ros.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/costmap_layer.hpp](nav2_costmap_2d/include/nav2_costmap_2d/costmap_layer.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/footprint.hpp](nav2_costmap_2d/include/nav2_costmap_2d/footprint.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/footprint_collision_checker.hpp](nav2_costmap_2d/include/nav2_costmap_2d/footprint_collision_checker.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/inflation_layer.hpp](nav2_costmap_2d/include/nav2_costmap_2d/inflation_layer.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/layer.hpp](nav2_costmap_2d/include/nav2_costmap_2d/layer.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/layered_costmap.hpp](nav2_costmap_2d/include/nav2_costmap_2d/layered_costmap.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/obstacle_layer.hpp](nav2_costmap_2d/include/nav2_costmap_2d/obstacle_layer.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/static_layer.hpp](nav2_costmap_2d/include/nav2_costmap_2d/static_layer.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/voxel_layer.hpp](nav2_costmap_2d/include/nav2_costmap_2d/voxel_layer.hpp)
- [nav2_costmap_2d/plugins/inflation_layer.cpp](nav2_costmap_2d/plugins/inflation_layer.cpp)
- [nav2_costmap_2d/plugins/obstacle_layer.cpp](nav2_costmap_2d/plugins/obstacle_layer.cpp)
- [nav2_costmap_2d/plugins/range_sensor_layer.cpp](nav2_costmap_2d/plugins/range_sensor_layer.cpp)
- [nav2_costmap_2d/plugins/static_layer.cpp](nav2_costmap_2d/plugins/static_layer.cpp)
- [nav2_costmap_2d/plugins/voxel_layer.cpp](nav2_costmap_2d/plugins/voxel_layer.cpp)
- [nav2_costmap_2d/src/costmap_2d_node.cpp](nav2_costmap_2d/src/costmap_2d_node.cpp)
- [nav2_costmap_2d/src/costmap_2d_ros.cpp](nav2_costmap_2d/src/costmap_2d_ros.cpp)
- [nav2_costmap_2d/src/costmap_layer.cpp](nav2_costmap_2d/src/costmap_layer.cpp)
- [nav2_costmap_2d/src/footprint.cpp](nav2_costmap_2d/src/footprint.cpp)
- [nav2_costmap_2d/src/footprint_collision_checker.cpp](nav2_costmap_2d/src/footprint_collision_checker.cpp)
- [nav2_costmap_2d/src/layer.cpp](nav2_costmap_2d/src/layer.cpp)
- [nav2_costmap_2d/src/layered_costmap.cpp](nav2_costmap_2d/src/layered_costmap.cpp)
- [nav2_costmap_2d/test/integration/CMakeLists.txt](nav2_costmap_2d/test/integration/CMakeLists.txt)
- [nav2_costmap_2d/test/integration/costmap_tests_launch.py](nav2_costmap_2d/test/integration/costmap_tests_launch.py)
- [nav2_costmap_2d/test/integration/dyn_params_tests.cpp](nav2_costmap_2d/test/integration/dyn_params_tests.cpp)
- [nav2_costmap_2d/test/integration/inflation_tests.cpp](nav2_costmap_2d/test/integration/inflation_tests.cpp)
- [nav2_costmap_2d/test/integration/obstacle_tests.cpp](nav2_costmap_2d/test/integration/obstacle_tests.cpp)
- [nav2_costmap_2d/test/integration/plugin_container_tests.cpp](nav2_costmap_2d/test/integration/plugin_container_tests.cpp)
- [nav2_costmap_2d/test/integration/range_tests.cpp](nav2_costmap_2d/test/integration/range_tests.cpp)
- [nav2_costmap_2d/test/integration/test_costmap_topic_collision_checker.cpp](nav2_costmap_2d/test/integration/test_costmap_topic_collision_checker.cpp)
- [nav2_costmap_2d/test/unit/CMakeLists.txt](nav2_costmap_2d/test/unit/CMakeLists.txt)
- [nav2_costmap_2d/test/unit/footprint_collision_checker_test.cpp](nav2_costmap_2d/test/unit/footprint_collision_checker_test.cpp)
- [nav2_costmap_2d/test/unit/obstacle_layer_test.cpp](nav2_costmap_2d/test/unit/obstacle_layer_test.cpp)
- [nav2_planner/test/test_plan_through_poses.cpp](nav2_planner/test/test_plan_through_poses.cpp)

</details>



## Purpose and Scope

This page documents every costmap **layer plugin** and **filter plugin** registered in the `nav2_costmap_2d` package: the `Layer` base interface, how each plugin type is initialized, what data it consumes, its configuration parameters, and how `LayeredCostmap` aggregates all layers into a master cost grid at runtime.

For information about the `Costmap2DROS` lifecycle node, map publishing, and the footprint/topic infrastructure that hosts these layers, see [Environment Representation](#2.2). For the collision-checking utilities that consume the resulting costmap, see [Collision Checking](#2.2.2).

---

## Plugin Model

All layer and filter plugins derive from the `Layer` abstract base class defined in [nav2_costmap_2d/include/nav2_costmap_2d/layer.hpp]().

**Core virtual interface of `Layer`:**

| Method | Called by | Purpose |
|---|---|---|
| `onInitialize()` | `Layer::initialize()` | Plugin-specific setup after node/costmap references are available |
| `updateBounds()` | `LayeredCostmap::updateMap()` | Expand the dirty region (bounding box) that needs updating |
| `updateCosts()` | `LayeredCostmap::updateMap()` | Write cost values into the master grid within the dirty region |
| `activate()` / `deactivate()` | `Costmap2DROS::start()` / `stop()` | Subscribe / unsubscribe from sensor topics; register dynamic parameter callbacks |
| `reset()` | `Costmap2DROS::resetLayers()` | Clear internal state |
| `matchSize()` | `LayeredCostmap::resizeMap()` | Resize the layer's internal grid to match the master grid |
| `isClearable()` | Clear-costmap service | Whether this layer is erased when the clear-costmap service fires |
| `isCurrent()` | `LayeredCostmap::isCurrent()` | Whether sensor data is fresh enough to be considered valid |

`CostmapLayer` (defined in [nav2_costmap_2d/include/nav2_costmap_2d/costmap_layer.hpp]()) extends `Layer` with its own internal `costmap_` grid and helper merge methods used in `updateCosts()`:

| Merge method | Behaviour |
|---|---|
| `updateWithTrueOverwrite()` | Copy every cell unconditionally |
| `updateWithOverwrite()` | Copy only non-`FREE_SPACE` cells |
| `updateWithMax()` | Write `max(existing, new)` |
| `updateWithMaxWithoutUnknownOverwrite()` | `max()` but `NO_INFORMATION` never overwrites existing values |

Sources: [nav2_costmap_2d/include/nav2_costmap_2d/layer.hpp](), [nav2_costmap_2d/src/costmap_layer.cpp]()

---

**Class hierarchy diagram**

```mermaid
classDiagram
    class Layer {
        +initialize()
        +onInitialize()
        +updateBounds()
        +updateCosts()
        +activate()
        +deactivate()
        +reset()
        +matchSize()
        +isClearable() bool
        +isCurrent() bool
        +onFootprintChanged()
    }
    class CostmapLayer {
        +costmap_[]
        +updateWithTrueOverwrite()
        +updateWithOverwrite()
        +updateWithMax()
        +updateWithMaxWithoutUnknownOverwrite()
        +touch()
        +matchSize()
    }
    class StaticLayer["StaticLayer\nnav2_costmap_2d::StaticLayer"]
    class ObstacleLayer["ObstacleLayer\nnav2_costmap_2d::ObstacleLayer"] {
        +observation_buffers_
        +marking_buffers_
        +clearing_buffers_
        +raytraceFreespace()
        +combination_method_
    }
    class VoxelLayer["VoxelLayer\nnav2_costmap_2d::VoxelLayer"] {
        +voxel_grid_
        +size_z_
        +unknown_threshold_
        +mark_threshold_
    }
    class RangeSensorLayer["RangeSensorLayer\nnav2_costmap_2d::RangeSensorLayer"]
    class DenoiseLayer["DenoiseLayer\nnav2_costmap_2d::DenoiseLayer"]
    class PluginContainerLayer["PluginContainerLayer\nnav2_costmap_2d::PluginContainerLayer"]
    class InflationLayer["InflationLayer\nnav2_costmap_2d::InflationLayer"] {
        +inflation_radius_
        +cost_scaling_factor_
        +cached_costs_
        +computeCaches()
    }
    class CostmapFilter["CostmapFilter (base)"] {
        +filter_mask_topic_
        +process()
    }
    class KeepoutFilter["KeepoutFilter\nnav2_costmap_2d::KeepoutFilter"]
    class SpeedFilter["SpeedFilter\nnav2_costmap_2d::SpeedFilter"]
    class BinaryFilter["BinaryFilter\nnav2_costmap_2d::BinaryFilter"]

    Layer <|-- CostmapLayer
    Layer <|-- InflationLayer
    Layer <|-- CostmapFilter
    CostmapLayer <|-- StaticLayer
    CostmapLayer <|-- ObstacleLayer
    CostmapLayer <|-- RangeSensorLayer
    CostmapLayer <|-- DenoiseLayer
    CostmapLayer <|-- PluginContainerLayer
    ObstacleLayer <|-- VoxelLayer
    CostmapFilter <|-- KeepoutFilter
    CostmapFilter <|-- SpeedFilter
    CostmapFilter <|-- BinaryFilter
```

Sources: [nav2_costmap_2d/include/nav2_costmap_2d/layer.hpp](), [nav2_costmap_2d/include/nav2_costmap_2d/static_layer.hpp](), [nav2_costmap_2d/include/nav2_costmap_2d/obstacle_layer.hpp](), [nav2_costmap_2d/include/nav2_costmap_2d/inflation_layer.hpp](), [nav2_costmap_2d/include/nav2_costmap_2d/voxel_layer.hpp](), [nav2_costmap_2d/CMakeLists.txt:67-113]()

---

## Cost Value Semantics

The master `Costmap2D` grid stores `unsigned char` values per cell. The reserved values are:

| Constant | Value | Meaning |
|---|---|---|
| `FREE_SPACE` | 0 | Navigable, no obstacle |
| `INSCRIBED_INFLATED_OBSTACLE` | 253 | Within robot's inscribed radius of an obstacle |
| `LETHAL_OBSTACLE` | 254 | Directly on an obstacle |
| `NO_INFORMATION` | 255 | Unknown, not yet observed |
| 1–252 | — | Inflated cost gradient (set by `InflationLayer`) |

Sources: [nav2_costmap_2d/plugins/static_layer.cpp:54-57](), [nav2_costmap_2d/plugins/obstacle_layer.cpp:56-58](), [nav2_costmap_2d/plugins/inflation_layer.cpp:53-55]()

---

## LayeredCostmap Composition

`Costmap2DROS` creates one `LayeredCostmap` instance and loads plugins into it in two distinct lists: **plugins** (layer plugins) and **filters** (filter plugins). The default plugin set is `StaticLayer → ObstacleLayer → InflationLayer` [nav2_costmap_2d/src/costmap_2d_ros.cpp:64-68]().

Plugins are loaded and initialized in `on_configure()` [nav2_costmap_2d/src/costmap_2d_ros.cpp:159-203](). The update loop runs in a dedicated thread at `update_frequency` Hz [nav2_costmap_2d/src/costmap_2d_ros.cpp:316-317]().

**Per-update cycle in `LayeredCostmap::updateMap()`:**

```mermaid
sequenceDiagram
    participant MUL as "Costmap2DROS::mapUpdateLoop"
    participant LC as "LayeredCostmap::updateMap"
    participant PB as "Plugin[i]::updateBounds"
    participant PC as "Plugin[i]::updateCosts"
    participant FB as "Filter[j]::updateBounds"
    participant FC as "Filter[j]::updateCosts"

    MUL->>LC: "updateMap(robot_x, robot_y, robot_yaw)"
    loop "for each plugin in plugins_"
        LC->>PB: "updateBounds(x,y,yaw, &minx,&miny,&maxx,&maxy)"
        PB-->>LC: "dirty region expanded"
    end
    LC->>LC: "reset combined_costmap_ inside dirty region"
    loop "for each plugin in plugins_"
        LC->>PC: "updateCosts(combined_costmap_, bx0,by0,bxn,byn)"
        PC-->>LC: "costs written to master grid"
    end
    loop "for each filter in filters_"
        LC->>FB: "updateBounds(x,y,yaw, &minx,&miny,&maxx,&maxy)"
        FB-->>LC: "dirty region expanded"
        LC->>FC: "updateCosts(combined_costmap_, bx0,by0,bxn,byn)"
        FC-->>LC: "costs modified on master grid"
    end
```

Sources: [nav2_costmap_2d/src/layered_costmap.cpp:136-240]()

> **Key ordering constraint:** Plugins run in declaration order. `InflationLayer` must always be last in `plugins` so it inflates the combined output of all preceding layers. Filters always execute after all plugins have written to the master grid.

---

## Layer Plugins

### StaticLayer — `nav2_costmap_2d::StaticLayer`

Reads a pre-built occupancy grid (e.g., from a map server or SLAM) and writes it into the costmap as a fixed background.

**Data sources:**
- Subscribes to `nav_msgs/OccupancyGrid` on the `map_topic` (default: `map`).
- Optionally subscribes to `map_msgs/OccupancyGridUpdate` on `{map_topic}_updates` for incremental updates.

**Value interpretation via `interpretValue()`** [nav2_costmap_2d/plugins/static_layer.cpp:267-285]():

| Condition | Output cost |
|---|---|
| `track_unknown_space=true` and value == `unknown_cost_value` | `NO_INFORMATION` |
| `track_unknown_space=false` and value == `unknown_cost_value` | `FREE_SPACE` |
| value == `inscribed_obstacle_cost_value` | `INSCRIBED_INFLATED_OBSTACLE` |
| value >= `lethal_threshold` | `LETHAL_OBSTACLE` |
| `trinary_costmap=true`, none of the above | `FREE_SPACE` |
| `trinary_costmap=false`, none of the above | `(value / lethal_threshold) * LETHAL_OBSTACLE` |

**Parameters** (declared under `{name}.` namespace):

| Parameter | Default | Description |
|---|---|---|
| `enabled` | `true` | Enable this layer |
| `map_topic` | `"map"` | Topic for the static map |
| `map_subscribe_transient_local` | `true` | Use transient-local QoS for map subscription |
| `subscribe_to_updates` | `false` | Also subscribe to `{map_topic}_updates` |
| `footprint_clearing_enabled` | `false` | Clear robot footprint area in this layer |
| `restore_cleared_footprint` | `true` | Restore static values under footprint after clearing |

**Inherited from `Costmap2DROS` node params:** `track_unknown_space`, `use_maximum`, `lethal_cost_threshold`, `inscribed_obstacle_cost_value`, `unknown_cost_value`, `trinary_costmap`, `transform_tolerance`.

`isClearable()` returns `false` — the static layer is not affected by the clear-costmap service.

Sources: [nav2_costmap_2d/plugins/static_layer.cpp](), [nav2_costmap_2d/include/nav2_costmap_2d/static_layer.hpp]()

---

### ObstacleLayer — `nav2_costmap_2d::ObstacleLayer`

Marks and clears dynamic obstacles from live sensor data. Supports multiple sensor sources simultaneously.

**Data sources:**
- `sensor_msgs/LaserScan` converted to point clouds via `laser_geometry::LaserProjection`
- `sensor_msgs/PointCloud2` (directly or via `point_cloud_transport`)

Each source listed in `observation_sources` gets its own `ObservationBuffer`. Sources can independently enable **marking** (writing `LETHAL_OBSTACLE`) and/or **clearing** (raytracing free space from the sensor origin to the hit point via `raytraceFreespace()`).

**Layer-level parameters** (under `{name}.`):

| Parameter | Default | Description |
|---|---|---|
| `enabled` | `true` | Enable this layer |
| `observation_sources` | `""` | Space-separated list of source names |
| `footprint_clearing_enabled` | `true` | Set robot footprint cells to `FREE_SPACE` |
| `min_obstacle_height` | `0.0` | Minimum z-height to consider a point an obstacle |
| `max_obstacle_height` | `2.0` | Maximum z-height to consider a point an obstacle |
| `combination_method` | `1` | How to merge this layer into the master grid (see below) |
| `tf_filter_tolerance` | `0.05` | TF tolerance for message filter (seconds) |

**Per-source parameters** (under `{name}.{source_name}.`):

| Parameter | Default | Description |
|---|---|---|
| `topic` | `{source_name}` | Sensor topic |
| `data_type` | `"LaserScan"` | `"LaserScan"` or `"PointCloud2"` |
| `sensor_frame` | `""` | Frame of the sensor (empty = use message header) |
| `observation_persistence` | `0.0` | How long (s) to keep observations (0 = latest only) |
| `expected_update_rate` | `0.0` | Expected rate; if violated, layer becomes not current |
| `marking` | `true` | Use this source for obstacle marking |
| `clearing` | `false` | Use this source for raytrace clearing |
| `obstacle_max_range` | `2.5` | Maximum range (m) to mark an obstacle |
| `obstacle_min_range` | `0.0` | Minimum range (m) to mark an obstacle |
| `raytrace_max_range` | `3.0` | Maximum range (m) to raytrace free space |
| `raytrace_min_range` | `0.0` | Minimum range (m) to raytrace free space |
| `inf_is_valid` | `false` | Treat `inf` range readings as `range_max` (LaserScan only) |
| `min_obstacle_height` | `0.0` | Per-source height filter |
| `max_obstacle_height` | `0.0` | Per-source height filter (0 = use layer default) |
| `transport_type` | `"raw"` | Point cloud transport hint |

**`combination_method` values** [nav2_costmap_2d/plugins/obstacle_layer.cpp:616-628]():

| Value | Enum | Behaviour |
|---|---|---|
| 0 | `Overwrite` | Copy all values including `FREE_SPACE` |
| 1 | `Max` | `max(existing, new)` — default |
| 2 | `MaxWithoutUnknownOverwrite` | `max()` but `NO_INFORMATION` never overwrites |

`isClearable()` returns `true`.

Sources: [nav2_costmap_2d/plugins/obstacle_layer.cpp](), [nav2_costmap_2d/include/nav2_costmap_2d/obstacle_layer.hpp]()

---

### VoxelLayer — `nav2_costmap_2d::VoxelLayer`

Extends `ObstacleLayer` with a 3D voxel grid (`nav2_voxel_grid`). Sensor points are placed in 3D voxel columns; each column is then projected onto a single 2D cell. Useful for sensors that see overhanging or below-ground obstacles.

**Additional parameters** (beyond `ObstacleLayer`, under `{name}.`):

| Parameter | Default | Description |
|---|---|---|
| `z_voxels` | `10` | Number of voxels per column (height slices) |
| `origin_z` | `0.0` | Z-origin of the voxel grid (meters) |
| `z_resolution` | `0.2` | Height per voxel (meters) |
| `unknown_threshold` | `15` | Voxels in a column that are unknown before cell → `NO_INFORMATION` |
| `mark_threshold` | `0` | Voxels that must be marked before cell → `LETHAL_OBSTACLE` |
| `publish_voxel_map` | `false` | Publish `nav2_msgs/VoxelGrid` on `voxel_grid` topic |
| `combination_method` | `1` | Same meaning as `ObstacleLayer` |

Publishes clearing endpoints as `sensor_msgs/PointCloud2` on the `clearing_endpoints` topic.

Sources: [nav2_costmap_2d/plugins/voxel_layer.cpp](), [nav2_costmap_2d/include/nav2_costmap_2d/voxel_layer.hpp]()

---

### InflationLayer — `nav2_costmap_2d::InflationLayer`

Expands lethal obstacles outward by `inflation_radius` using a BFS over the master grid. Assigns an exponentially decaying cost to each cell based on its distance to the nearest lethal cell. This is the only standard layer that operates directly on the master grid in `updateCosts()` rather than maintaining a separate internal grid.

The cost at distance `d` from the nearest lethal cell is computed and cached by `computeCaches()` [nav2_costmap_2d/plugins/inflation_layer.cpp:136-145](). Cells within the inscribed radius of the robot receive `INSCRIBED_INFLATED_OBSTACLE` (253).

**Parameters** (under `{name}.`):

| Parameter | Default | Description |
|---|---|---|
| `enabled` | `true` | Enable this layer |
| `inflation_radius` | `0.55` | Maximum distance (m) to inflate from lethal obstacles |
| `cost_scaling_factor` | `10.0` | Exponential decay rate of cost with distance |
| `inflate_unknown` | `false` | Inflate into `NO_INFORMATION` cells |
| `inflate_around_unknown` | `false` | Treat `NO_INFORMATION` cells as obstacles for inflation |

> **Warning:** If `inflation_radius` is smaller than the robot's inscribed radius, `onFootprintChanged()` logs an error because the robot can navigate through nominally lethal zones without being blocked by the `INSCRIBED_INFLATED_OBSTACLE` band [nav2_costmap_2d/plugins/inflation_layer.cpp:188-197]().

`InflationLayer` does not have a separate internal grid — it reads from and writes directly to `master_grid` in `updateCosts()`. It does not implement `isClearable()` (defaults to `false`).

Sources: [nav2_costmap_2d/plugins/inflation_layer.cpp](), [nav2_costmap_2d/include/nav2_costmap_2d/inflation_layer.hpp]()

---

### RangeSensorLayer — `nav2_costmap_2d::RangeSensorLayer`

Handles `sensor_msgs/Range` messages from ultrasonic or infrared sensors. Models each reading as a cone: marks cells within the cone at or near the returned range as obstacles and may clear cells in front of them. Useful for short-range proximity sensors not covered by laser or point-cloud sources.

Implemented in [nav2_costmap_2d/plugins/range_sensor_layer.cpp]().

---

### DenoiseLayer — `nav2_costmap_2d::DenoiseLayer`

Post-processes the cost grid to remove isolated obstacle cells that are likely sensor noise. Groups connected obstacle cells; groups smaller than a configurable minimum size are cleared to `FREE_SPACE`. This layer runs after obstacle-marking layers to clean up spurious single-cell spikes.

Implemented in [nav2_costmap_2d/plugins/denoise_layer.cpp]().

---

### PluginContainerLayer — `nav2_costmap_2d::PluginContainerLayer`

A meta-layer that holds a nested list of `Layer` plugins. It delegates `updateBounds()` and `updateCosts()` to each contained plugin in order. This allows grouping related layers under a single entry in the top-level `plugins` list, which is useful for organizing complex configurations or for conditional enabling/disabling of a group.

Implemented in [nav2_costmap_2d/plugins/plugin_container_layer.cpp]().

---

## Filter Plugins

Filters run **after all layer plugins** have merged into the combined costmap (see the update cycle diagram above). They are declared separately under the `filters` parameter in `Costmap2DROS` [nav2_costmap_2d/src/costmap_2d_ros.cpp:414-416]().

All filter plugins inherit from `CostmapFilter`, defined in [nav2_costmap_2d/plugins/costmap_filters/costmap_filter.cpp](). `CostmapFilter` subscribes to a **filter mask** — an `nav_msgs/OccupancyGrid` published on a configurable topic — and provides a `process()` hook that maps mask cell values to filter actions.

**Common `CostmapFilter` parameters** (under `{name}.`):

| Parameter | Description |
|---|---|
| `filter_info_topic` | Topic for `CostmapFilterInfo` message that identifies the mask topic and type |
| `transform_tolerance` | TF tolerance for transforming mask poses |

---

### KeepoutFilter — `nav2_costmap_2d::KeepoutFilter`

Reads a keepout mask (OccupancyGrid) and marks corresponding cells in the master costmap as `LETHAL_OBSTACLE`. Used to define permanent no-go zones (e.g., restricted areas, glass walls not detected by sensors) that are enforced regardless of sensor input.

Implemented in [nav2_costmap_2d/plugins/costmap_filters/keepout_filter.cpp]().

---

### SpeedFilter — `nav2_costmap_2d::SpeedFilter`

Reads a speed limit mask. When the robot enters a masked region, publishes a `nav2_msgs/SpeedLimit` message indicating the maximum allowed speed as either an absolute value (m/s) or a percentage of the robot's maximum speed. The `ControllerServer` subscribes to this topic to enforce the limit.

Implemented in [nav2_costmap_2d/plugins/costmap_filters/speed_filter.cpp]().

---

### BinaryFilter — `nav2_costmap_2d::BinaryFilter`

Reads a binary mask and publishes a `std_msgs/Bool` message indicating whether the robot is currently inside the masked region. Used to trigger binary mode switches (e.g., enable a special behaviour) based on location.

Implemented in [nav2_costmap_2d/plugins/costmap_filters/binary_filter.cpp]().

Sources: [nav2_costmap_2d/CMakeLists.txt:98-113]()

---

## Configuration

Plugins and filters are declared in two separate parameter lists on the `Costmap2DROS` node. Each entry is resolved to a plugin type via a `{name}.plugin` parameter.

**Plugin loading in `Costmap2DROS::on_configure()`:**

```mermaid
flowchart TD
    A["Costmap2DROS::on_configure()"] --> B["Read plugins param\n(default: static_layer, obstacle_layer, inflation_layer)"]
    A --> C["Read filters param\n(default: empty)"]
    B --> D["plugin_loader_.createSharedInstance(plugin_type)"]
    C --> E["plugin_loader_.createSharedInstance(filter_type)"]
    D --> F["layered_costmap_->addPlugin(plugin)"]
    E --> G["layered_costmap_->addFilter(filter)"]
    F --> H["plugin->initialize(layered_costmap_,\nname, tf_buffer, node, callback_group)"]
    G --> I["filter->initialize(layered_costmap_,\nname, tf_buffer, node, callback_group)"]
    H --> J["plugin->onInitialize()"]
    I --> K["filter->onInitialize()"]
```

Sources: [nav2_costmap_2d/src/costmap_2d_ros.cpp:159-203]()

**Minimal YAML configuration example:**

```yaml
local_costmap:
  local_costmap:
    ros__parameters:
      update_frequency: 5.0
      publish_frequency: 2.0
      global_frame: odom
      robot_base_frame: base_link
      rolling_window: true
      width: 3
      height: 3
      resolution: 0.05
      plugins: ["obstacle_layer", "voxel_layer", "inflation_layer"]
      filters: ["speed_filter"]

      obstacle_layer:
        plugin: "nav2_costmap_2d::ObstacleLayer"
        enabled: true
        observation_sources: scan
        scan:
          topic: /scan
          data_type: LaserScan
          marking: true
          clearing: true
          obstacle_max_range: 2.5
          raytrace_max_range: 3.0

      voxel_layer:
        plugin: "nav2_costmap_2d::VoxelLayer"
        enabled: true
        observation_sources: pointcloud
        z_voxels: 10
        z_resolution: 0.2
        unknown_threshold: 15
        mark_threshold: 0
        pointcloud:
          topic: /depth/points
          data_type: PointCloud2
          marking: true
          clearing: true

      inflation_layer:
        plugin: "nav2_costmap_2d::InflationLayer"
        inflation_radius: 0.55
        cost_scaling_factor: 10.0

      speed_filter:
        plugin: "nav2_costmap_2d::SpeedFilter"
        filter_info_topic: "/speed_filter_info"
        speed_limit_topic: "/speed_limit"
```

> **Plugin registration:** All plugins are exported via `PLUGINLIB_EXPORT_CLASS` macros and declared in `costmap_plugins.xml`, which is installed to `share/nav2_costmap_2d/` [nav2_costmap_2d/CMakeLists.txt:184-186](). The base class used for plugin lookup by `pluginlib::ClassLoader` is `nav2_costmap_2d::Layer`.

Sources: [nav2_costmap_2d/plugins/static_layer.cpp:52](), [nav2_costmap_2d/plugins/obstacle_layer.cpp:54](), [nav2_costmap_2d/plugins/inflation_layer.cpp:51](), [nav2_costmap_2d/plugins/voxel_layer.cpp:51](), [nav2_costmap_2d/CMakeLists.txt:184-229]()

---

