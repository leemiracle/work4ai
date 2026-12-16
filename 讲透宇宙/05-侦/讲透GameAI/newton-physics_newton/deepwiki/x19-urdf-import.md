<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page URDF Import · fetched 2026-11-12 -->

# URDF Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py

</details>



This page documents Newton's URDF (Unified Robot Description Format) import system, which parses URDF XML files and constructs simulation models. For MJCF import, see [3.1.1](). For USD import, see [3.1.2](). For general model construction concepts, see [2.1]().

## Overview

The URDF import system converts robot descriptions from URDF XML format into Newton's internal representation via the `ModelBuilder` API. URDF organizes robots as a tree of rigid bodies (links) connected by joints, with associated geometry, inertial properties, and material definitions.

**Entry Point**: `parse_urdf()` function in `[newton/_src/utils/import_urdf.py:62-84]().`

**Primary Use Cases**:
- Importing robot models from ROS/ROS2 ecosystems.
- Loading standard robot descriptions (URDF is widely supported).
- Hierarchical model composition using the `parent_body` parameter.

Sources: `[newton/_src/utils/import_urdf.py:62-168]()`, `[newton/_src/sim/builder.py:100-180]()`

## URDF Structure and Newton Mapping

The following diagram illustrates how URDF XML elements are mapped to Newton `ModelBuilder` API calls.

### URDF to Newton Entity Mapping
```mermaid
graph TB
    subgraph "URDF XML Structure"
        Robot["<robot> Root element"]
        Link1["<link name='base'> Rigid body definition"]
        Link2["<link name='arm'> Rigid body definition"]
        Joint["<joint name='j1' type='revolute'> Kinematic connection"]
        
        Inertial["<inertial> mass, COM, inertia"]
        Visual["<visual> appearance geometry"]
        Collision["<collision> physics geometry"]
        
        Geometry["<geometry> box, sphere, cylinder, mesh"]
        Material["<material> color, texture"]
        Origin["<origin xyz='...' rpy='...'> local transform"]
        
        Robot --> Link1
        Robot --> Link2
        Robot --> Joint
        Link1 --> Inertial
        Link1 --> Visual
        Link1 --> Collision
        Visual --> Geometry
        Visual --> Material
        Visual --> Origin
        Collision --> Geometry
    end
    
    subgraph "Newton ModelBuilder"
        Builder["ModelBuilder"]
        Body["add_body() / add_link()"]
        JointAPI["add_joint_revolute() / add_joint_prismatic() / add_joint_fixed()"]
        Shape["add_shape_box() / add_shape_sphere() / add_shape_mesh()"]
        Articulation["add_articulation()"]
        
        Builder --> Body
        Builder --> JointAPI
        Builder --> Shape
        Builder --> Articulation
    end
    
    Link1 -.-> Body
    Link2 -.-> Body
    Joint -.-> JointAPI
    Geometry -.-> Shape
    Inertial -.-> Body
```

Sources: `[newton/_src/utils/import_urdf.py:62-168]().`

**Mapping Details**:

| URDF Element | Newton API | Notes |
|--------------|-----------|-------|
| `<link>` | `add_body()` / `add_link()` | Creates rigid body with mass and inertia |
| `<joint type="revolute">` | `add_joint_revolute()` | 1-DOF rotational joint |
| `<joint type="prismatic">` | `add_joint_prismatic()` | 1-DOF translational joint |
| `<joint type="continuous">` | `add_joint_revolute()` | Unlimited rotation (no limits) |
| `<joint type="fixed">` | `add_joint_fixed()` | 0-DOF weld |
| `<joint type="floating">` | `add_joint_free()` | 6-DOF free motion |
| `<visual><geometry>` | `add_shape_*()` | Visual geometry (no collision) |
| `<collision><geometry>` | `add_shape_*()` | Collision geometry |
| `<inertial>` | Body mass/COM/inertia | Inertial properties |

Sources: `[newton/_src/utils/import_urdf.py:62-168]()`, `[newton/_src/sim/builder.py:2840-2882]().`

## Function Signature and Parameters

The primary interface is `parse_urdf`, which handles the orchestration of the parsing pipeline.

```python
def parse_urdf(
    builder: ModelBuilder,
    source: str,
    *,
    xform: Transform | None = None,
    floating: bool | None = None,
    base_joint: dict | None = None,
    parent_body: int = -1,
    # ... additional parameters
)
```

### Base Joint Configuration

The `floating`, `base_joint`, and `parent_body` parameters control how the root link connects to the world or parent body. Newton validates these parameters via `_validate_base_joint_params`.

| Configuration | Result |
|--------------|--------|
| `floating=None, parent_body=-1` | FIXED joint to world (URDF default) `[newton/_src/utils/import_urdf.py:102]()` |
| `floating=True, parent_body=-1` | FREE joint to world (6 DOF) `[newton/_src/utils/import_urdf.py:103]()` |
| `floating=False, parent_body=-1` | FIXED joint to world (explicit) `[newton/_src/utils/import_urdf.py:105]()` |
| `base_joint={...}, parent_body=-1` | Custom joint to world `[newton/_src/utils/import_urdf.py:108]()` |
| `floating=False, parent_body=<idx>` | FIXED joint to parent body `[newton/_src/utils/import_urdf.py:151]()` |
| `base_joint={...}, parent_body=<idx>` | Custom joint to parent body `[newton/_src/utils/import_urdf.py:154]()` |

Sources: `[newton/_src/utils/import_urdf.py:62-164]().`

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `source` | `str` | Required | URDF file path or XML string content `[newton/_src/utils/import_urdf.py:89]()` |
| `scale` | `float` | `1.0` | Uniform scale factor applied to all lengths `[newton/_src/utils/import_urdf.py:165]()` |
| `up_axis` | `AxisType` | `Axis.Z` | URDF up-axis (for capsule/cylinder orientation) `[newton/_src/utils/import_urdf.py:173]()` |
| `parse_visuals_as_colliders` | `bool` | `False` | Use `<visual>` geometry for collision `[newton/_src/utils/import_urdf.py:167]()` |
| `ignore_inertial_definitions` | `bool` | `False` | Compute inertia from geometry instead `[newton/_src/utils/import_urdf.py:176]()` |
| `joint_ordering` | `str \| None` | `"dfs"` | Joint tree traversal: `"dfs"`, `"bfs"`, or `None` `[newton/_src/utils/import_urdf.py:177]()` |
| `collapse_fixed_joints` | `bool` | `False` | Merge fixed joints into parent bodies `[newton/_src/utils/import_urdf.py:179]()` |

Sources: `[newton/_src/utils/import_urdf.py:62-184]().`

## Parsing Pipeline

The pipeline follows a structured data flow from raw XML to a finalized `Articulation` in Newton.

### URDF Import Data Flow
```mermaid
graph TD
    Start["parse_urdf()"]
    ValidateParams["_validate_base_joint_params"]
    LoadXML["Load URDF XML"]
    
    ResolveURIs["_resolve_robotics_uri"]
    ParseRobot["Parse <robot>"]
    
    subgraph "Link Processing"
        ExtractLinks["Extract <link>"]
        ParseInertial["Parse <inertial>"]
        ParseVisual["Parse <visual>"]
        ParseCollision["Parse <collision>"]
        CreateBodies["builder.add_body()"]
    end
    
    subgraph "Joint Processing"
        ExtractJoints["Extract <joint>"]
        BuildGraph["Build parent-child graph"]
        TopoSort["topological_sort"]
        CreateJoints["builder.add_joint_*()"]
    end
    
    subgraph "Finalization"
        CustomAttrs["parse_custom_attributes"]
        BaseJoint["Add base joint"]
        SelfCollision["Configure collision filtering"]
        CollapseFixed["collapse_fixed_joints"]
        CreateArtic["builder.add_articulation()"]
    end
    
    Start --> ValidateParams
    ValidateParams --> LoadXML
    LoadXML --> ResolveURIs
    ResolveURIs --> ParseRobot
    ParseRobot --> ExtractLinks
    ParseRobot --> ExtractJoints
    
    ExtractLinks --> ParseInertial
    ParseInertial --> ParseVisual
    ParseVisual --> ParseCollision
    ParseCollision --> CreateBodies
    
    ExtractJoints --> BuildGraph
    BuildGraph --> TopoSort
    TopoSort --> CreateJoints
    
    CreateBodies --> CustomAttrs
    CreateJoints --> CustomAttrs
    CustomAttrs --> BaseJoint
    BaseJoint --> SelfCollision
    SelfCollision --> CollapseFixed
    CollapseFixed --> CreateArtic
    CreateArtic --> End["Return"]
```

Sources: `[newton/_src/utils/import_urdf.py:62-84]().`, `[newton/_src/utils/topology.py:31]().`, `[newton/_src/utils/import_utils.py:24-25]().`

## Link Import (Rigid Bodies)

### Inertial Properties

URDF `<inertial>` elements define mass, center of mass, and inertia tensor. Newton constructs a 3x3 inertia matrix from the six unique components (`ixx`, `ixy`, `ixz`, `iyy`, `iyz`, `izz`) and applies any rotational offset from the `<origin>` element.

If `ignore_inertial_definitions` is set to `True`, Newton will compute inertia from geometry instead `[newton/_src/utils/import_urdf.py:176]().`

Sources: `[newton/_src/utils/import_urdf.py:176]().`

### Geometry Import

URDF supports primitives (Box, Sphere, Cylinder, Capsule) and Meshes.

| URDF Type | Newton Call | Parameter Mapping |
|-----------|------------|-------------------|
| `<box size="x y z">` | `add_shape_box()` | `hx=x/2, hy=y/2, hz=z/2` |
| `<sphere radius="r">` | `add_shape_sphere()` | `radius=r` |
| `<cylinder radius="r" length="l">` | `add_shape_cylinder()` | `radius=r, half_height=l/2` |
| `<capsule radius="r" length="l">` | `add_shape_capsule()` | `radius=r, half_height=l/2` |
| `<mesh filename="..." scale="...">` | `add_shape_mesh()` | Load from file, apply scale |

**Mesh Loading**: Newton uses `load_meshes_from_file` to handle external mesh assets like `.obj`, `.stl`, or `.dae` `[newton/_src/utils/import_urdf.py:29]().`

Sources: `[newton/_src/utils/import_urdf.py:29]().`, `[newton/_src/utils/import_urdf.py:167-172]().`

## Joint Import

### Joint Configuration

URDF joints specify parent-child relationships and local frames. Newton parses these to set `parent_xform` and joint axes.

**Parsed Attributes**:
- **Parent/Child**: Resolved from link names.
- **Dynamics**: Damping and friction are mapped to the joint's physical properties.
- **Limits**: Lower, upper, effort, and velocity limits are parsed from the `<limit>` tag.

Sources: `[newton/_src/utils/import_urdf.py:62-184]().`

### Joint Actuation

Newton infers actuator mode from gains and limits:
- **POSITION_VELOCITY**: Can be forced using `force_position_velocity_actuation=True` `[newton/_src/utils/import_urdf.py:182]().`
- **EFFORT**: Default mode if limits are present but gains are zero.

Sources: `[newton/_src/utils/import_urdf.py:62-184]().`

## URI Resolution

URDF files reference external resources (meshes, textures) via URIs. Newton uses a resolution logic to find these files on disk or download them.

- **Package URIs**: Require `resolve_robotics_uri_py` package `[newton/_src/utils/import_urdf.py:37-39]().`
- **HTTP URIs**: Downloaded to temporary files via `download_asset_tmpfile()` `[newton/_src/utils/import_urdf.py:51-59]().`
- **Relative Paths**: Resolved relative to the directory containing the URDF file.

Sources: `[newton/_src/utils/import_urdf.py:37-59]().`

## Joint Tree Traversal

Newton reorders joints for efficient simulation using topological sorting `[newton/_src/utils/topology.py:31]().`

| Mode | Description |
|------|-------------|
| `"dfs"` (default) | Depth-first search traversal `[newton/_src/utils/import_urdf.py:77]().` |
| `"bfs"` | Breadth-first search traversal `[newton/_src/utils/import_urdf.py:77]().` |
| `None` | Preserve the order as defined in the XML file `[newton/_src/utils/import_urdf.py:77]().` |

Sources: `[newton/_src/utils/import_urdf.py:77]()`, `[newton/_src/utils/topology.py:31]().`

## Advanced Features

### Fixed Joint Collapsing

When `collapse_fixed_joints=True`, Newton merges child bodies into parent bodies if they are connected by a fixed joint. This reduces the number of degrees of freedom in the simulation `[newton/_src/utils/import_urdf.py:79]().`

Sources: `[newton/_src/utils/import_urdf.py:79]().`

### Collision Filtering

- **Self-Collisions**: Controlled by `enable_self_collisions`. If `True`, self-collisions are enabled for the imported articulation `[newton/_src/utils/import_urdf.py:75]().`

Sources: `[newton/_src/utils/import_urdf.py:75]().`

### Custom Attributes

URDF import supports custom attributes through the `parse_custom_attributes()` utility. This allows users to include solver-specific or user-defined properties in the URDF XML that Newton will recognize and store `[newton/_src/utils/import_utils.py:25]().`

Sources: `[newton/_src/utils/import_urdf.py:75-80]()`, `[newton/_src/utils/import_utils.py:25]().`

---

