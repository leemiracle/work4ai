<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page Collision Monitor · fetched 2026-11-19 -->

# Collision Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_collision_monitor/CMakeLists.txt](nav2_collision_monitor/CMakeLists.txt)
- [nav2_collision_monitor/README.md](nav2_collision_monitor/README.md)
- [nav2_collision_monitor/include/nav2_collision_monitor/circle.hpp](nav2_collision_monitor/include/nav2_collision_monitor/circle.hpp)
- [nav2_collision_monitor/include/nav2_collision_monitor/collision_detector_node.hpp](nav2_collision_monitor/include/nav2_collision_monitor/collision_detector_node.hpp)
- [nav2_collision_monitor/include/nav2_collision_monitor/collision_monitor_node.hpp](nav2_collision_monitor/include/nav2_collision_monitor/collision_monitor_node.hpp)
- [nav2_collision_monitor/include/nav2_collision_monitor/pointcloud.hpp](nav2_collision_monitor/include/nav2_collision_monitor/pointcloud.hpp)
- [nav2_collision_monitor/include/nav2_collision_monitor/polygon.hpp](nav2_collision_monitor/include/nav2_collision_monitor/polygon.hpp)
- [nav2_collision_monitor/include/nav2_collision_monitor/range.hpp](nav2_collision_monitor/include/nav2_collision_monitor/range.hpp)
- [nav2_collision_monitor/include/nav2_collision_monitor/scan.hpp](nav2_collision_monitor/include/nav2_collision_monitor/scan.hpp)
- [nav2_collision_monitor/include/nav2_collision_monitor/source.hpp](nav2_collision_monitor/include/nav2_collision_monitor/source.hpp)
- [nav2_collision_monitor/include/nav2_collision_monitor/types.hpp](nav2_collision_monitor/include/nav2_collision_monitor/types.hpp)
- [nav2_collision_monitor/package.xml](nav2_collision_monitor/package.xml)
- [nav2_collision_monitor/params/collision_monitor_params.yaml](nav2_collision_monitor/params/collision_monitor_params.yaml)
- [nav2_collision_monitor/src/circle.cpp](nav2_collision_monitor/src/circle.cpp)
- [nav2_collision_monitor/src/collision_detector_node.cpp](nav2_collision_monitor/src/collision_detector_node.cpp)
- [nav2_collision_monitor/src/collision_monitor_node.cpp](nav2_collision_monitor/src/collision_monitor_node.cpp)
- [nav2_collision_monitor/src/pointcloud.cpp](nav2_collision_monitor/src/pointcloud.cpp)
- [nav2_collision_monitor/src/polygon.cpp](nav2_collision_monitor/src/polygon.cpp)
- [nav2_collision_monitor/src/range.cpp](nav2_collision_monitor/src/range.cpp)
- [nav2_collision_monitor/src/scan.cpp](nav2_collision_monitor/src/scan.cpp)
- [nav2_collision_monitor/src/source.cpp](nav2_collision_monitor/src/source.cpp)
- [nav2_collision_monitor/src/velocity_polygon.cpp](nav2_collision_monitor/src/velocity_polygon.cpp)
- [nav2_collision_monitor/test/CMakeLists.txt](nav2_collision_monitor/test/CMakeLists.txt)
- [nav2_collision_monitor/test/collision_detector_node_test.cpp](nav2_collision_monitor/test/collision_detector_node_test.cpp)
- [nav2_collision_monitor/test/collision_monitor_node_test.cpp](nav2_collision_monitor/test/collision_monitor_node_test.cpp)
- [nav2_collision_monitor/test/polygons_test.cpp](nav2_collision_monitor/test/polygons_test.cpp)
- [nav2_collision_monitor/test/sources_test.cpp](nav2_collision_monitor/test/sources_test.cpp)
- [nav2_collision_monitor/test/velocity_polygons_test.cpp](nav2_collision_monitor/test/velocity_polygons_test.cpp)

</details>



The `nav2_collision_monitor` package provides two ROS 2 lifecycle nodes — `CollisionMonitor` and `CollisionDetector` — that implement reactive, sensor-driven collision avoidance and detection operating independently of the costmap and trajectory planner stack. This document covers both nodes, their polygon zone types, sensor source types, action types, and configuration parameters.

For collision checking utilities used within the planner/controller pipeline (`FootprintCollisionChecker`, `IsPathValid`), see [Collision Checking](#2.2.2). For the costmap layers that model the environment for planning, see [Costmap Layers](#2.2.1).

---

## Node Overview

The two nodes serve distinct roles:

| Node | Class | Trigger | Output |
|------|-------|---------|--------|
| `collision_monitor` | `CollisionMonitor` | Incoming `cmd_vel_in` topic | Modified `cmd_vel_out` topic |
| `collision_detector` | `CollisionDetector` | Fixed-frequency timer | Detection state on `collision_detector_state` |

`CollisionMonitor` intercepts velocity commands and emits the most restrictive safe velocity derived from all configured zones. `CollisionDetector` only reports which zones contain obstacles; it does not modify velocities and is intended for integrating detection results into external logic such as behavior trees.

Both nodes share the same polygon zone and sensor source configuration system.

---

## System Data Flow

**Diagram: CollisionMonitor ROS Interface**

```mermaid
flowchart LR
    subgraph "Inputs"
        C1["sensor_msgs/LaserScan"]
        C2["sensor_msgs/PointCloud2"]
        C3["sensor_msgs/Range"]
        C4["geometry_msgs/PolygonInstanceStamped"]
        C5["nav2_msgs/Costmap"]
        V["cmd_vel_in (Twist/TwistStamped)"]
        T["~/toggle (nav2_msgs/srv/Toggle)"]
    end

    subgraph "CollisionMonitor"
        CM["CollisionMonitor\ncollision_monitor_node.cpp"]
        P["Polygon / Circle /\nVelocityPolygon"]
        S["Scan / PointCloud /\nRange / PolygonSource /\nCostmapSource"]
    end

    subgraph "Outputs"
        O1["cmd_vel_out (Twist/TwistStamped)"]
        O2["state_topic\n(CollisionMonitorState)"]
        O3["~/collision_points_marker\n(MarkerArray)"]
        O4["polygon_pub_topic\n(PolygonStamped)"]
    end

    C1 & C2 & C3 & C4 & C5 --> S --> CM
    V --> CM
    T --> CM
    P --> CM
    CM --> O1 & O2 & O3 & O4
```

Sources: [nav2_collision_monitor/src/collision_monitor_node.cpp:59-90](), [nav2_collision_monitor/include/nav2_collision_monitor/collision_monitor_node.hpp:215-257]()

---

## Polygon Zone Types

Zones define the spatial regions around the robot. Each zone is backed by one of three classes, all inheriting from `Polygon`.

**Diagram: Polygon Class Hierarchy**

```mermaid
classDiagram
    class Polygon {
        +configure() bool
        +activate()
        +deactivate()
        +updatePolygon(cmd_vel_in)
        +getPointsInside(points) int
        +getCollisionTime(points, vel) double
        +publish()
        +getActionType() ActionType
        +getMinPoints() int
        +getSlowdownRatio() double
        +getLinearLimit() double
        +getAngularLimit() double
        +getTimeBeforeCollision() double
    }
    class Circle {
        -radius_ double
        -radius_squared_ double
        +getPolygon(poly)
        +getPointsInside(points) int
        +isShapeSet() bool
    }
    class VelocityPolygon {
        -sub_polygons_ SubPolygonParameter[]
        -holonomic_ bool
        +updatePolygon(cmd_vel_in)
        +isShapeSet() bool
    }
    Polygon <|-- Circle
    Polygon <|-- VelocityPolygon
```

Sources: [nav2_collision_monitor/include/nav2_collision_monitor/polygon.hpp](), [nav2_collision_monitor/include/nav2_collision_monitor/circle.hpp](), [nav2_collision_monitor/src/velocity_polygon.cpp]()

### Polygon

`Polygon` ([nav2_collision_monitor/include/nav2_collision_monitor/polygon.hpp]()) is the base type for arbitrary convex or concave shapes. Vertices are specified as a static `points` string in the format `"[[x1,y1],[x2,y2],...]"`, or dynamically via a `polygon_sub_topic` subscription (`geometry_msgs/PolygonStamped`).

For the `APPROACH` action type, the polygon represents the **robot footprint** rather than a zone. The footprint may be tracked dynamically via `footprint_topic`, which uses `nav2_costmap_2d::FootprintSubscriber` internally.

### Circle

`Circle` ([nav2_collision_monitor/include/nav2_collision_monitor/circle.hpp]()) is a performance-optimized circular zone. Point-in-circle testing uses a squared-distance comparison to avoid a square root. The radius is set statically via the `radius` parameter or dynamically via a `Float32` subscription on `polygon_sub_topic`.

### VelocityPolygon

`VelocityPolygon` ([nav2_collision_monitor/src/velocity_polygon.cpp]()) selects one of several named sub-polygons based on the current commanded velocity. Each sub-polygon defines:

- Static `points` vertices
- `linear_min` / `linear_max` — linear speed range that activates this sub-polygon
- `theta_min` / `theta_max` — angular speed range
- For `holonomic: true`: `direction_start_angle` / `direction_end_angle` — direction of motion range (in radians, robot frame)

At each `updatePolygon()` call, the first matching sub-polygon becomes the active zone. This lets the robot use a different danger zone shape when moving forward vs. backward vs. rotating.

---

## Sensor Source Types

Sources convert raw sensor data into a flat list of 2D `Point` values in the robot's base frame. All sources inherit from `Source`.

**Diagram: Source Class Hierarchy**

```mermaid
classDiagram
    class Source {
        +getData(curr_time, data) bool
        +getEnabled() bool
        +getSourceName() string
        +getSourceTimeout() Duration
        #sourceValid(source_time, curr_time) bool
        #getTransform(curr_time, header, tf) bool
        #getCommonParameters(topic)
    }
    class Scan {
        -data_ LaserScan
        -data_sub_
    }
    class PointCloud {
        -data_ PointCloud2
        -min_height_ double
        -max_height_ double
        -min_range_ double
        -use_global_height_ bool
        -transport_type_ string
    }
    class Range {
        -data_ Range
        -obstacles_angle_ double
    }
    class PolygonSource {
        -data_ PolygonInstanceStamped
        -sampling_distance_ double
    }
    class CostmapSource {
        -data_ Costmap
        -cost_threshold_ int
    }
    Source <|-- Scan
    Source <|-- PointCloud
    Source <|-- Range
    Source <|-- PolygonSource
    Source <|-- CostmapSource
```

Sources: [nav2_collision_monitor/include/nav2_collision_monitor/source.hpp](), [nav2_collision_monitor/src/scan.cpp](), [nav2_collision_monitor/src/pointcloud.cpp](), [nav2_collision_monitor/src/range.cpp]()

| Source Type | Class | ROS Message | Notes |
|-------------|-------|-------------|-------|
| `scan` | `Scan` | `sensor_msgs/LaserScan` | Converts range readings to 2D points |
| `pointcloud` | `PointCloud` | `sensor_msgs/PointCloud2` | Filters by height (`min_height`, `max_height`) and range (`min_range`) |
| `range` | `Range` | `sensor_msgs/Range` | Expands single range reading across `field_of_view`, sampled at `obstacles_angle` intervals |
| `polygon` | `PolygonSource` | `geometry_msgs/PolygonInstanceStamped` | Samples the perimeter of incoming polygon obstacles |
| `costmap` | `CostmapSource` | `nav2_msgs/Costmap` | Converts cells with cost ≥ `cost_threshold` to points |

**Base shift correction**: when `base_shift_correction: true`, the transform from the sensor frame to `base_frame_id` accounts for robot movement between the sensor data timestamp and the current processing time. This uses the `odom_frame_id` as an intermediate fixed frame via `nav2_util::getTransform`.

**Source timeout**: each source has a `source_timeout` (per-source or global default). If the latest received message is older than this threshold, `getData()` returns `false`. In `CollisionMonitor`, a timeout on any enabled source with a non-zero timeout triggers an immediate **STOP** action.

---

## Action Types

Each polygon zone is assigned one `action_type`. When multiple zones trigger simultaneously, the most restrictive result is used.

**Diagram: Action Type Processing**

```mermaid
flowchart TD
    A["cmd_vel_in received"] --> B["Collect points per source"]
    B --> C{"Any source\ntimeout?"}
    C -->|"yes (source_timeout != 0)"| D["action = STOP\nreq_vel = 0"]
    C -->|"no"| E["For each Polygon in order"]
    E --> F{"action_type?"}
    F -->|"STOP / SLOWDOWN / LIMIT"| G["processStopSlowdownLimit()"]
    F -->|"APPROACH"| H["processApproach()"]
    G --> I{"points_inside\n>= min_points?"}
    I -->|"no"| E
    I -->|"STOP"| D
    I -->|"SLOWDOWN"| J["safe_vel = cmd_vel * slowdown_ratio"]
    I -->|"LIMIT"| K["ratio = min(linear_limit/|v|, angular_limit/|tw|)\nsafe_vel = cmd_vel * ratio"]
    H --> L["getCollisionTime():\nsimulate robot path"]
    L --> M{"collision_time >= 0?"}
    M -->|"no"| E
    M -->|"yes"| N["safe_vel = cmd_vel * (collision_time / time_before_collision)"]
    J & K & N --> O{"safe_vel < current\nbest action?"}
    O -->|"yes"| P["Update robot_action"]
    O -->|"no"| E
    P --> E
    D --> Q["publishVelocity()"]
    E -->|"done"| Q
    Q --> R["publishPolygons()"]
```

Sources: [nav2_collision_monitor/src/collision_monitor_node.cpp:406-515](), [nav2_collision_monitor/src/collision_monitor_node.cpp:517-603]()

| Action Type | `ActionType` Value | Behavior |
|-------------|-------------------|----------|
| `stop` | `STOP` | Sets `req_vel` to `{0, 0, 0}` immediately |
| `slowdown` | `SLOWDOWN` | Multiplies all velocity components by `slowdown_ratio` |
| `limit` | `LIMIT` | Scales velocity to satisfy both `linear_limit` and `angular_limit` while preserving curvature |
| `approach` | `APPROACH` | Simulates forward movement; scales velocity so time-to-collision equals `time_before_collision` |
| `none` | `DO_NOTHING` | No action; used in `CollisionDetector` polygons |

**Action priority**: when multiple zones trigger, the action with the lowest resulting speed magnitude wins. `Velocity::operator<` compares the squared sum `x² + y² + tw²`. STOP (zero velocity) always wins.

**`stop_pub_timeout`**: after the robot is commanded to stop, `CollisionMonitor` continues publishing zero velocity for `stop_pub_timeout` seconds before ceasing publication. This prevents the downstream controller from resuming movement if it times out on receiving commands.

---

## CollisionMonitor Processing Loop

`CollisionMonitor` is event-driven. It processes a velocity command each time a message arrives on `cmd_vel_in_topic`. The main logic lives in `CollisionMonitor::process()`.

**Key steps** ([nav2_collision_monitor/src/collision_monitor_node.cpp:406-515]()):

1. Return immediately if `process_active_` is `false`.
2. For each enabled source, call `source->getData()` to collect 2D points into a per-source map (`std::unordered_map<std::string, std::vector<Point>>`).
3. If any source returns `false` (timeout/invalid), immediately set STOP action.
4. For each polygon (in declaration order):
   - Skip if already at STOP.
   - Call `polygon->updatePolygon(cmd_vel_in)` to refresh the zone shape.
   - Dispatch to `processStopSlowdownLimit()` or `processApproach()`.
5. If the resulting action changed from the previous cycle, call `notifyActionState()` (logs + publishes `CollisionMonitorState`).
6. Call `publishVelocity()` to emit `cmd_vel_out`.
7. Call `publishPolygons()` for visualization.

**Per-polygon source filtering**: each polygon can be restricted to a subset of sources via `sources_names`. By default it uses all observation sources. This allows, for example, a close-stop zone to use only a safety-rated laser scan, while a slow-down zone considers all sensors.

### Toggle Service

`CollisionMonitor` exposes a `~/toggle` service (`nav2_msgs/srv/Toggle`) that enables or disables collision monitoring at runtime without lifecycle transitions. When disabled, velocity commands pass through unmodified.

---

## CollisionDetector

`CollisionDetector` ([nav2_collision_monitor/src/collision_detector_node.cpp]()) runs at a fixed frequency rather than being event-driven. It uses the same polygon and source configuration as `CollisionMonitor`, with two key constraints:

- All polygons **must** have `action_type: "none"` (`DO_NOTHING`). Configuring any other action type is a configuration error.
- There are no `cmd_vel_in` or `cmd_vel_out` topics.

Each processing cycle:
1. Collect all collision points from all sources.
2. For each polygon, compute `getPointsInside() >= min_points` as a boolean.
3. Publish `nav2_msgs::msg::CollisionDetectorState` with two parallel arrays: `polygons` (names) and `detections` (booleans).

The `frequency` parameter (default `10.0` Hz) controls the timer rate.

---

## Configuration Parameters

### CollisionMonitor Node Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enabled` | bool | `true` | Enable/disable on startup |
| `base_frame_id` | string | `"base_footprint"` | Robot base frame |
| `odom_frame_id` | string | `"odom"` | Odometry/global frame for base shift correction |
| `cmd_vel_in_topic` | string | `"cmd_vel_smoothed"` | Input velocity topic |
| `cmd_vel_out_topic` | string | `"cmd_vel"` | Output (possibly modified) velocity topic |
| `state_topic` | string | `""` | Topic for `CollisionMonitorState`; empty disables |
| `transform_tolerance` | double | `0.1` | TF lookup tolerance (seconds) |
| `source_timeout` | double | `2.0` | Global sensor data validity window (seconds) |
| `base_shift_correction` | bool | `true` | Compensate for base frame movement during source transform |
| `stop_pub_timeout` | double | `1.0` | How long to publish zero velocity after a stop (seconds) |
| `polygons` | string[] | — | **Required.** Names of polygon zones to configure |
| `observation_sources` | string[] | — | **Required.** Names of sensor sources to configure |
| `use_realtime_priority` | bool | `false` | Attempt to set real-time scheduling priority |

### CollisionDetector Node Parameters

All polygon and source parameters are shared. Additional node-level parameter:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `frequency` | double | `10.0` | Processing rate in Hz |

### Per-Polygon Parameters

These parameters are prefixed with the polygon name (e.g., `PolygonStop.type`).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `type` | string | — | **Required.** `"polygon"`, `"circle"`, or `"velocity_polygon"` |
| `action_type` | string | — | **Required.** `"stop"`, `"slowdown"`, `"limit"`, `"approach"`, or `"none"` |
| `enabled` | bool | `true` | Enable/disable this zone |
| `min_points` | int | `4` | Minimum obstacle points inside zone to trigger action |
| `visualize` | bool | `false` | Publish zone shape on `polygon_pub_topic` |
| `polygon_pub_topic` | string | polygon name | Topic for visualization |
| `sources_names` | string[] | all sources | Subset of `observation_sources` to check for this zone |
| `polygon_subscribe_transient_local` | bool | `false` | Use transient-local QoS for dynamic polygon subscription |

**Shape-specific:**

| Parameter | Applies To | Description |
|-----------|-----------|-------------|
| `points` | `polygon` | Static vertices: `"[[x1,y1],[x2,y2],...]"` |
| `polygon_sub_topic` | `polygon`, `circle` | Topic for dynamic shape updates |
| `footprint_topic` | `polygon` (approach) | Topic for robot footprint (`PolygonStamped`) |
| `radius` | `circle` | Static radius (meters) |
| `holonomic` | `velocity_polygon` | Enable direction-of-motion sub-polygon selection |
| `velocity_polygons` | `velocity_polygon` | **Required.** Ordered list of sub-polygon names |

**Action-specific:**

| Parameter | Action | Default | Description |
|-----------|--------|---------|-------------|
| `slowdown_ratio` | `slowdown` | `0.5` | Speed multiplier (0.0–1.0) when zone is triggered |
| `linear_limit` | `limit` | `0.5` | Maximum linear speed (m/s) |
| `angular_limit` | `limit` | `0.5` | Maximum angular speed (rad/s) |
| `time_before_collision` | `approach` | `2.0` | Target time-to-collision (seconds) |
| `simulation_time_step` | `approach` | `0.1` | Simulation step size for collision time estimation (seconds) |

**VelocityPolygon sub-polygon parameters** (prefix: `<polygon_name>.<sub_name>`):

| Parameter | Description |
|-----------|-------------|
| `points` | Vertex string |
| `linear_min` / `linear_max` | Linear speed range activating this sub-polygon |
| `theta_min` / `theta_max` | Angular speed range |
| `direction_start_angle` / `direction_end_angle` | Direction of motion range (holonomic only, radians) |

### Per-Source Parameters

These parameters are prefixed with the source name (e.g., `scan.topic`).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `type` | string | `"scan"` | `"scan"`, `"pointcloud"`, `"range"`, `"polygon"`, or `"costmap"` |
| `topic` | string | `"scan"` | ROS topic to subscribe to |
| `enabled` | bool | `true` | Enable/disable this source |
| `source_timeout` | double | node default | Per-source data validity window (overrides global) |

**PointCloud-specific:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `min_height` | `0.05` | Minimum z-height of points to include (meters) |
| `max_height` | `0.5` | Maximum z-height of points to include (meters) |
| `min_range` | `0.0` | Minimum range from sensor origin to include (meters) |
| `use_global_height` | `false` | Use custom `height` field instead of `z` for height filtering |
| `transport_type` | `"raw"` | Point cloud transport encoding (`"raw"`, `"zlib"`, `"draco"`, `"zstd"`) |

**Range-specific:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `obstacles_angle` | `π/180` | Angular step when distributing points across field of view |

**PolygonSource-specific:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `sampling_distance` | — | Distance between sampled points on polygon perimeter |
| `polygon_similarity_threshold` | — | Threshold for polygon deduplication |

**CostmapSource-specific:**

| Parameter | Description |
|-----------|-------------|
| `cost_threshold` | Minimum cell cost to treat as an obstacle (e.g., `254` for lethal) |
| `treat_unknown_as_obstacle` | Whether unknown-cost cells trigger collision |

---

## Example Configuration

The following is a condensed excerpt from [nav2_collision_monitor/params/collision_monitor_params.yaml]() showing a typical multi-zone setup:

```yaml
collision_monitor:
  ros__parameters:
    base_frame_id: "base_footprint"
    odom_frame_id: "odom"
    cmd_vel_in_topic: "cmd_vel_smoothed"
    cmd_vel_out_topic: "cmd_vel"
    source_timeout: 5.0
    stop_pub_timeout: 2.0
    polygons: ["PolygonStop", "PolygonSlow", "PolygonLimit", "FootprintApproach"]
    PolygonStop:
      type: "polygon"
      points: "[[0.3, 0.3], [0.3, -0.3], [0.0, -0.3], [0.0, 0.3]]"
      action_type: "stop"
      min_points: 4
    PolygonSlow:
      type: "polygon"
      points: "[[0.4, 0.4], [0.4, -0.4], [-0.4, -0.4], [-0.4, 0.4]]"
      action_type: "slowdown"
      slowdown_ratio: 0.3
      min_points: 4
    PolygonLimit:
      type: "polygon"
      points: "[[0.5, 0.5], [0.5, -0.5], [-0.5, -0.5], [-0.5, 0.5]]"
      action_type: "limit"
      linear_limit: 0.4
      angular_limit: 0.5
      min_points: 4
    FootprintApproach:
      type: "polygon"
      action_type: "approach"
      footprint_topic: "/local_costmap/published_footprint"
      time_before_collision: 2.0
      simulation_time_step: 0.1
      min_points: 6
    observation_sources: ["scan"]
    scan:
      type: "scan"
      topic: "scan"
```

Sources: [nav2_collision_monitor/params/collision_monitor_params.yaml]()

---

