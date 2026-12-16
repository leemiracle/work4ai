<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · extra page Geometry, Coordinates and Calibration · fetched 2026-11-13 -->

# Geometry, Coordinates and Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/keypoint-tracking.png](docs/assets/keypoint-tracking.png)
- [eval/behavior/behavior_interface/coordinate_contract.py](eval/behavior/behavior_interface/coordinate_contract.py)
- [eval/behavior/behavior_interface/coordinate_contract.py.admin600.current-20260913](eval/behavior/behavior_interface/coordinate_contract.py.admin600.current-20260913)
- [eval/behavior/behavior_interface/geometry_localization.py](eval/behavior/behavior_interface/geometry_localization.py)
- [eval/behavior/behavior_interface/gripper_geometry_calibration.py](eval/behavior/behavior_interface/gripper_geometry_calibration.py)
- [eval/behavior/behavior_interface/pose_graph.py](eval/behavior/behavior_interface/pose_graph.py)
- [eval/behavior/behavior_interface/rgbd_odometry.py](eval/behavior/behavior_interface/rgbd_odometry.py)

</details>



### Purpose and Scope
This document covers the technical implementation of geometric representations, coordinate space contracts, depth back-projections, RGB-D odometry, spatial localization, pose graph optimization, and gripper sensor calibration within the RoboHarness evaluation stack. The modules documented here (`coordinate_contract.py`, `geometry_localization.py`, `gripper_geometry_calibration.py`, `pose_graph.py`, and `rgbd_odometry.py`) form the geometric backbone enabling translation between vision-language model relative pixel spaces and metric 3D simulator frames.

Sources: `eval/behavior/behavior_interface/coordinate_contract.py:1-10`, `eval/behavior/behavior_interface/geometry_localization.py:1-10`, `eval/behavior/behavior_interface/pose_graph.py:1-15`, `eval/behavior/behavior_interface/rgbd_odometry.py:1-10`

---

## 1. Coordinate Contracts & 2D Image Normalization

To decouple upstream vision-language models from arbitrary simulator resolution changes, all public skill inputs and outputs operate on normalized Qwen3-VL relative coordinates where the top-left is `(0, 0)` and the bottom-right is `(1000, 1000)` [eval/behavior/behavior_interface/coordinate_contract.py:1-6](). 

The `coordinate_contract.py` module supplies conversion utilities that translate between these normalized coordinates and native image pixels:

* `relative_to_pixel(value: Any, image_size: int) -> int`: Maps a `0..1000` coordinate to a native pixel index using linear interpolation and rounding [eval/behavior/behavior_interface/coordinate_contract.py:69-84]().
* `pixel_to_relative(value: Any, image_size: int) -> int`: Maps a native pixel index back to the `0..1000` range [eval/behavior/behavior_interface/coordinate_contract.py:87-100]().
* `relative_pair_to_pixels()` and `pixel_pair_to_relative()`: Vectorized helper utilities for coordinate pairs `(u, v)` [eval/behavior/behavior_interface/coordinate_contract.py:102-108]().

```mermaid
graph TD
    NLSpace["Natural Language Space: Qwen3-VL Relative Coordinates (0..1000)"] -->|Calls| CodeFn1["relative_to_pixel()"]
    CodeFn1 -->|Evaluates via| CodeFile1["coordinate_contract.py"]
    CodeFile1 -->|Produces| NativePix["Native Image Pixels (Width x Height)"]
    NativePix -->|Calls| CodeFn2["pixel_to_relative()"]
    CodeFn2 -->|In Code Space| CodeFile1
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Coordinate Contracts.*

Sources: `eval/behavior/behavior_interface/coordinate_contract.py:1-108`

---

## 2. Depth Back-Projection & RGB-D Odometry

The `rgbd_odometry.py` module manages relative motion estimation between consecutive frames and handles self-occlusion filtering. Robot arms and grippers appearing in the upper head camera are masked out to avoid false-positive visual matches [eval/behavior/behavior_interface/rgbd_odometry.py:115-121]().

The self-clear mask is defined by spatial bounds in the robot's local coordinate system:
* `SELF_CLEAR_FORWARD_M = 0.95` [eval/behavior/behavior_interface/rgbd_odometry.py:118]()
* `SELF_CLEAR_HALF_WIDTH_M = 0.55` [eval/behavior/behavior_interface/rgbd_odometry.py:119]()
* `SELF_CLEAR_MIN_Z_M = 0.08` [eval/behavior/behavior_interface/rgbd_odometry.py:120]()

```python
def _self_point_mask(points: np.ndarray) -> np.ndarray:
    points = np.asarray(points)
    return (
        (points[:, 0] <= SELF_CLEAR_FORWARD_M)
        & (np.abs(points[:, 1]) <= SELF_CLEAR_HALF_WIDTH_M)
        & (points[:, 2] > SELF_CLEAR_MIN_Z_M)
    )
```

Sources: `eval/behavior/behavior_interface/rgbd_odometry.py:1-152`

---

## 3. GPU Geometry Localization

Cross-scene validation and global loop closure checks rely on depth-based geometric verification implemented in `geometry_localization.py`. Rather than relying solely on appearance descriptors, the system constructs rolling temporal windows and executes parallelized CUDA batch searches to ensure stable rigid-body corrections [eval/behavior/behavior_interface/geometry_localization.py:1-6].

Key configuration dataclasses include:
* `GridSpec`: Defines the resolution and half-span of the occupancy grid canvas in world coordinates [eval/behavior/behavior_interface/geometry_localization.py:92-102]().
* `GeometryConfig`: Stores sensor tolerances, ICP iteration caps, search spans, and batch sizes [eval/behavior/behavior_interface/geometry_localization.py:104-158]().
* `TemporalPoseConfig`: Governs multi-episode observation independence thresholds [eval/behavior/behavior_interface/geometry_localization.py:160-171]().

Sources: `eval/behavior/behavior_interface/geometry_localization.py:1-2250`

---

## 4. Pose Graph Optimization

To eliminate drift accumulated during odometry estimation, `pose_graph.py` implements a 2D pose graph optimization procedure using the Gauss-Newton algorithm with Levenberg-Marquardt damping and Huber loss scaling [eval/behavior/behavior_interface/pose_graph.py:1-30].

```mermaid
graph TD
    NLGraph["Natural Language Space: Loop Closure Discrepancy"] -->|Calls| CodeOpt["optimize_graph()"]
    CodeOpt -->|Uses Residuals| CodeRes["_residual()"]
    CodeRes -->|Applies Huber Weighting| CodeHuber["_huber_scale()"]
    CodeHuber -->|Solves Normal Equations via| CodeFile["pose_graph.py"]
    CodeFile -->|Returns Corrected Poses| OptimizedPoses["Optimized SE(2) Trajectory Array"]
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for Pose Graph Optimization.*

### Key Functions and Data Structures
* `PoseEdge`: Represents a relative pose observation of node `j` within the local coordinate system of node `i`, holding translational deltas, heading changes, information matrix weights, and a robust outlier flag [eval/behavior/behavior_interface/pose_graph.py:36-50]().
* `_residual()`: Computes local coordinate errors and returns rotation components [eval/behavior/behavior_interface/pose_graph.py:52-73]().
* `_huber_scale()`: Applies robust scaling to downweight edge residuals that exceed `HUBER_M` or `HUBER_DEG`, preventing corrupted loop closures from tearing the map [eval/behavior/behavior_interface/pose_graph.py:75-87]().
* `optimize_graph()`: Iteratively solves for state updates, anchoring the specified `fixed` node index and applying damping factor `DAMPING = 1e-6` [eval/behavior/behavior_interface/pose_graph.py:89-160]().

Sources: `eval/behavior/behavior_interface/pose_graph.py:1-209`

---

## 5. Gripper Geometry Calibration

The `gripper_geometry_calibration.py` module defines the canonical kinematic parameters and fixed transformations for the R1Pro robot gripper relative to the end-effector (EEF) frame in the simulator [eval/behavior/behavior_interface/gripper_geometry_calibration.py:1-5].

* `R1PRO_GRIPPER_LINK_Z_EEF_M = -0.06000`: Simulator forward kinematic distance from gripper link to EEF link along the negative Z-axis [eval/behavior/behavior_interface/gripper_geometry_calibration.py:8]().
* `R1PRO_FINGER_JOINT_Z_GRIPPER_M = -0.03689`: Finger joint offset along the gripper Z-axis [eval/behavior/behavior_interface/gripper_geometry_calibration.py:9]().
* `R1PRO_GRIPPER_TO_EEF_FIXED_TRANSFORM`: The unified 7-element transformation tuple `(x, y, z, qx, qy, qz, qw)` describing the static offset [eval/behavior/behavior_interface/gripper_geometry_calibration.py:13-21]().

Sources: `eval/behavior/behavior_interface/gripper_geometry_calibration.py:1-21`

---

