<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page MJCF Import · fetched 2026-11-12 -->

# MJCF Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/+mjcf-materials-7d2a9c41.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py
- newton/tests/test_menagerie_mujoco.py

</details>



## Purpose and Scope

This page documents Newton's MuJoCo XML (MJCF) import system, which converts MuJoCo scene descriptions into Newton `Model` objects via `ModelBuilder.add_mjcf()` [newton/_src/utils/import_mjcf.py:1-52](), [newton/_src/sim/builder.py:1662-1710](). MJCF is the native XML format used by the MuJoCo physics engine. For general information about importing models from external formats, see [Importing Models from External Formats](#3.1).

The MJCF importer supports:
- Recursive `<include>` expansion and asset path resolution using `meshdir` and `texturedir` [newton/_src/utils/import_mjcf.py:74-174]()
- Class-based default inheritance hierarchy and merging [newton/_src/utils/import_mjcf.py:200-250]()
- Asset resolution including binary `.msh` mesh loading (`_load_mujoco_msh()`), reference poses (`_parse_mesh_ref_pose()`), and inline vertex/face/normal data [newton/_src/utils/import_mjcf.py:86-142](), [changelog.md:21]()
- Material properties, base-color texture layers, mesh roughness, and metallic parameters [changelog/+mjcf-materials-7d2a9c41.fixed.md:1-2]()
- Compiler options for bounds and inertia balancing (`boundmass`, `boundinertia`, `balanceinertia`) [newton/tests/test_import_mjcf.py:64-169](), [changelog/3741.fixed.md:1]()
- Actuator shortcut defaults (`_ACTUATOR_SHORTCUT_DEFAULTS`), gain/bias types, and `ctrl_direct` mapping [newton/_src/utils/import_mjcf.py:63-77](), [newton/_src/solvers/mujoco/solver_mujoco.py:153-181]()
- Equality constraints (Weld, Connect, Joint, Mimic) and custom attribute routing [newton/_src/solvers/mujoco/utils.py:109-193](), [newton/_src/solvers/mujoco/equality.py:45-202]()

Sources: [newton/_src/utils/import_mjcf.py:1-174](), [newton/_src/solvers/mujoco/solver_mujoco.py:153-324]()

## MJCF Parsing Entry Point and Data Flow

The MJCF import functionality is exposed through `ModelBuilder.add_mjcf()`, which invokes `parse_mjcf()` to parse the XML hierarchy [newton/_src/utils/import_mjcf.py:1-52]().

### Parsing Pipeline
Title: "MJCF Import Pipeline (`parse_mjcf` / `ModelBuilder.add_mjcf`)"
```mermaid
graph TB
    UserCode["UserCode"] --> AddMJCF["ModelBuilder.add_mjcf"]
    AddMJCF --> ParseMJCF["parse_mjcf"]
    ParseMJCF --> LoadExpand["_load_and_expand_mjcf"]
    LoadExpand --> ParseRoot["ParseRootElement"]
    
    ParseRoot --> Compiler["CompilerSettings"]
    ParseRoot --> Assets["AssetDefinitions"]
    ParseRoot --> Defaults["ClassDefaults"]
    ParseRoot --> WorldBody["WorldBodyTree"]
    
    Compiler --> AngleUnits["angle: degree/radian"]
    Compiler --> Bounds["boundmass/boundinertia/balanceinertia"]
    
    Assets --> Meshes["mesh elements and binary .msh loader"]
    Assets --> Textures["texture layers and materials"]
    
    Defaults --> ClassTree["BuildClassHierarchy"]
    ClassTree --> MergeDefaults["MergeInheritedDefaults"]
    
    WorldBody --> Bodies["ParseBodyElements"]
    Bodies --> Geoms["ParseGeomElements"]
    Bodies --> Joints["ParseJointElements"]
    Bodies --> Actuators["ParseActuators"]
```
Sources: [newton/_src/utils/import_mjcf.py:74-250](), [newton/_src/sim/builder.py:1662-1710]()

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `source` | `str` | Required | MJCF filename or XML string content |
| `xform` | `Transform \| None` | `None` | Root transform to apply |
| `floating` | `bool \| None` | `None` | If `True`, creates floating base. If `None`, uses free joint if found in MJCF |
| `scale` | `float` | `1.0` | Uniform scaling factor |
| `up_axis` | `AxisType` | `Axis.Z` | Up axis of MJCF scene |
| `parse_meshes` | `bool` | `True` | Whether to load mesh geometries |
| `parse_sites` | `bool` | `True` | Whether to load site elements |
| `ctrl_direct` | `bool` | `False` | If `True`, maps actuators to MuJoCo-native control arrays |

Sources: [newton/_src/utils/import_mjcf.py:180-217]()

## Includes, Defaults, and Asset Resolution

MJCF files support modular organization through recursive inclusion and default class hierarchies.

### Recursive Include Expansion and Compiler Settings
The helper `_load_and_expand_mjcf()` processes `<include>` elements recursively, resolving relative paths against the base directory or `meshdir`/`texturedir` compiler settings [newton/_src/utils/import_mjcf.py:74-174](). The compiler block also governs validation rules:
- `balanceinertia`: When enabled, balances invalid or non-positive principal inertia components to match native MuJoCo compilation [newton/tests/test_import_mjcf.py:64-85]().
- `boundmass` and `boundinertia`: Applies lower bounds on authored mass and inertia tensors prior to validation [newton/tests/test_import_mjcf.py:157-169](), [changelog/3741.fixed.md:1]().

### Asset Loading and Mesh Management
Meshes can reference external Wavefront `.obj` files, binary MuJoCo `.msh` files via `_load_mujoco_msh()`, or be defined inline [newton/_src/utils/import_mjcf.py:86-120](). Mesh reference poses are parsed and applied via `_parse_mesh_ref_pose()` and `_apply_mesh_ref_pose()`, accounting for `refpos`, `refquat`, and scaling [newton/_src/utils/import_mjcf.py:122-162](). The `maxhullvert` attribute limits convex hull vertex complexity during decomposition [newton/_src/utils/import_mjcf.py:164-165]().

Sources: [newton/_src/utils/import_mjcf.py:74-174](), [newton/tests/test_import_mjcf.py:64-169]()

## Materials, Textures, and Contact Dynamics

Newton maps MJCF material definitions and contact parameters to solver-specific attributes.

### Materials and Textures
Materials preserve base-color texture layers, roughness, and metallic properties while maintaining lazy texture loading [changelog/+mjcf-materials-7d2a9c41.fixed.md:1-2](). If an MJCF mesh asset supplies neither a color nor a base-color texture, mesh-file appearance is preserved [changelog/+mjcf-materials-7d2a9c41.fixed.md:2]().

### Solref, Solimp, and Friction Translation
- **solref**: Parsed as a 2-element vector `[timeconst, dampratio]`, converted to contact stiffness (`ke`) and damping (`kd`) [newton/_src/utils/import_mjcf.py:311-315]().
- **solimp**: Parsed as a 5-element vector `[dmin, dmax, width, midpoint, power]` stored under the `mujoco:geom_solimp` custom attribute [newton/_src/solvers/mujoco/utils.py:42-44]().
- **Friction**: Three-component sliding, torsional, and rolling friction map directly to `shape_material_mu`, `shape_material_mu_torsional`, and `shape_material_mu_rolling` [newton/_src/utils/import_mjcf.py:321-323]().

Sources: [newton/_src/utils/import_mjcf.py:311-323](), [changelog/+mjcf-materials-7d2a9c41.fixed.md:1-2]()

## Inertia and Validation

Inertial properties are parsed from `<inertial>` tags supporting `diaginertia` or `fullinertia` specifications [newton/_src/utils/import_mjcf.py:425-460](). When a quaternion is provided, the inertia tensor is rotated via the sandwich product $R I R^T$ [newton/_src/utils/import_mjcf.py:441-458](). Newton's builder validates principal moments against physical triangle inequalities [newton/_src/sim/builder.py:483-486](), respecting compiler balance flags [newton/tests/test_import_mjcf.py:64-85]().

Sources: [newton/_src/utils/import_mjcf.py:425-460](), [newton/tests/test_import_mjcf.py:64-85]()

## Actuators and Custom Attributes System

Newton's custom attributes system registers MuJoCo solver parameters using `SolverMuJoCo.register_custom_attributes()` [newton/_src/solvers/mujoco/solver_mujoco.py:155-324](). Actuators apply shortcut defaults defined in `_ACTUATOR_SHORTCUT_DEFAULTS` (such as position, velocity, and muscle shortcuts) [newton/_src/utils/import_mjcf.py:63-77]().

### Code Entity Association: Actuators and Custom Attributes
Title: "Actuator and Custom Attribute Mapping (`SolverMuJoCo` & `ModelBuilder`)"
```mermaid
graph LR
    Reg["SolverMuJoCo.register_custom_attributes"] --> Builder["ModelBuilder"]
    Builder --> Model["Model"]
    
    subgraph "CustomAttributes"
        Geom["mujoco:geom_solimp"]
        Body["mujoco:gravcomp"]
        Eq["mujoco:eq_solref"]
    end
    
    Model --> Geom
    Model --> Body
    Model --> Eq
    
    subgraph "Actuator Mapping"
        Act["MJCF Actuator"] -- "ctrl_direct=False" --> JT["control.joint_target_pos"]
        Act -- "ctrl_direct=True" --> CD["control.mujoco.ctrl"]
    end
```
Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:153-324](), [newton/_src/utils/import_mjcf.py:63-77](), [newton/_src/sim/model.py:48-105]()

### Control Modes
- **JOINT_TARGET**: Maps actuation commands to Newton's standard target arrays like `joint_target_pos` [newton/_src/solvers/mujoco/solver_mujoco.py:162]().
- **CTRL_DIRECT**: Maps directly to MuJoCo-native `ctrl` buffers for motors or general actuators [newton/_src/solvers/mujoco/solver_mujoco.py:163]().

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:153-181](), [newton/_src/utils/import_mjcf.py:63-77]()

## Equality Constraints and Tendons

Equality constraints (Connect, Weld, Joint, Mimic) parsed from MJCF are mapped through helper utilities such as `mjc_add_equality_loop_joint()` and `mjc_add_equality_mimic()` [newton/_src/solvers/mujoco/utils.py:109-193](). 
- **Joint/Mimic Equalities**: Omitted polynomial terms default to MuJoCo's `0 1 0 0 0` standard [newton/_src/solvers/mujoco/utils.py:63-70](), [changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md:1](). Equalities between scalar joints become Newton mimic constraints, while other configurations remain as authoritative MuJoCo equality rows with associated custom metadata [newton/_src/solvers/mujoco/utils.py:178-193](), [newton/_src/solvers/mujoco/equality.py:45-202]().
- **Tendons**: Spatial and fixed tendon structures are parsed and converted into Newton's tendon subsystem representations, enabling tendon routing and constraint tracking across supported solvers [newton/_src/sim/builder.py:114]().

Sources: [newton/_src/solvers/mujoco/utils.py:63-193](), [newton/_src/solvers/mujoco/equality.py:45-202](), [changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md:1]()

---

