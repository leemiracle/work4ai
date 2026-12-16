<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [aloha/README.md](aloha/README.md)
- [aloha/aloha.xml](aloha/aloha.xml)
- [aloha/filtered_cartesian_actuators.xml](aloha/filtered_cartesian_actuators.xml)
- [aloha/joint_position_actuators.xml](aloha/joint_position_actuators.xml)
- [aloha/keyframe_ctrl.xml](aloha/keyframe_ctrl.xml)
- [aloha/mjx_aloha.patch](aloha/mjx_aloha.patch)
- [aloha/mjx_filtered_cartesian_actuators.patch](aloha/mjx_filtered_cartesian_actuators.patch)
- [aloha/mjx_scene.patch](aloha/mjx_scene.patch)
- [aloha/scene.xml](aloha/scene.xml)
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [build_registry.py](build_registry.py)
- [leap_hand/CHANGELOG.md](leap_hand/CHANGELOG.md)
- [leap_hand/README.md](leap_hand/README.md)
- [leap_hand/assets/palm_left.obj](leap_hand/assets/palm_left.obj)
- [leap_hand/assets/palm_right.obj](leap_hand/assets/palm_right.obj)
- [leap_hand/assets/thumb_mp_left.obj](leap_hand/assets/thumb_mp_left.obj)
- [leap_hand/left_hand.xml](leap_hand/left_hand.xml)
- [leap_hand/right_hand.png](leap_hand/right_hand.png)
- [leap_hand/right_hand.xml](leap_hand/right_hand.xml)
- [leap_hand/scene_left.xml](leap_hand/scene_left.xml)
- [leap_hand/scene_right.xml](leap_hand/scene_right.xml)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)
- [sharpa_wave/CHANGELOG.md](sharpa_wave/CHANGELOG.md)
- [sharpa_wave/README.md](sharpa_wave/README.md)
- [sharpa_wave/left_hand.xml](sharpa_wave/left_hand.xml)
- [sharpa_wave/make_right.py](sharpa_wave/make_right.py)
- [sharpa_wave/right_hand.xml](sharpa_wave/right_hand.xml)

</details>



## Purpose and Scope
This page defines codebase-specific terms, terminology conventions, MJCF modeling constructs, and physical parameters used throughout the MuJoCo Menagerie repository, its Python package (`mujoco_menagerie`), and associated simulation tooling. Code pointers are provided for each term to link documentation to concrete implementation files and XML definitions.

---

## 1. MJCF, MJX, and MJLab

### MJCF (MuJoCo XML Format)
MJCF is the native XML-based model description language for MuJoCo (`mujoco`). It defines kinematic trees, inertial properties, geometry, assets, constraints, defaults, and sensors in a structured hierarchical format.
- **Scope**: Used by all primary robot descriptions across the menagerie [README.md:77-80]().
- **Example**: `aloha/aloha.xml` [aloha/aloha.xml:1-131]().

### MJX
MJX is the hardware-accelerated backend of MuJoCo written in JAX, designed for massively parallel simulation on GPUs and TPUs (e.g., for reinforcement learning training). 
- **Modifications**: MJX-compatible variants (`*_mjx.xml` and patch files like `aloha/mjx_aloha.patch`) adapt standard MJCF models by replacing complex mesh-mesh collision geometries with primitives, configuring `max_contact_points`, and tuning solvers for accelerator compatibility [aloha/mjx_aloha.patch:1-132]().

### MJLab
MJLab is a robotics simulation and RL framework built on top of MuJoCo and MJX, leveraging menagerie model variants for benchmark tasks.

```mermaid
graph TD
    A["MJCF source (<model>.xml)"] -->|Standard Simulation| B[mujoco CPU Viewer/Simulator]
    A -->|MJX Patch (*_mjx.patch)| C["MJX Variant (<model>_mjx.xml)"]
    C -->|JAX JIT / GPU Pipeline| D[MJLab / Reinforcement Learning]
    
    classDef default stroke:#000,fill:#fff;
```

**Sources**:
- `README.md`: [77-85]()
- `aloha/mjx_aloha.patch`: [1-133]()
- `aloha/mjx_scene.patch`: [1-41]()

---

## 2. Codebase Python Package Concepts: Closure, Registry, and OID Archive

### Closure
File closure refers to the complete set of dependent files (XML includes, STL/OBJ meshes, textures, PNG previews) required to fully resolve and compile a model.
- **Implementation**: Computed by Python tooling to package or validate self-contained model dependencies.
- **Code Pointer**: `python/tests/test_closure.py` [python/tests/test_closure.py:1-50]()

### Registry & OID Archive
- **Registry**: `registry.json` is a generated, content-addressed archive catalog mapping model names to file hashes and relative locations.
- **OID Archive**: Content-addressed tarballs or compressed files stored in user caches or remote servers upon invocation via `mm.load()`.
- **Code Pointer**: `build_registry.py` [build_registry.py:1-100]()

```mermaid
graph LR
    A["Model Directory (e.g., unitree_go2/)"] -->|build_registry.py| B["registry.json"]
    B -->|mm.load('unitree_go2')| C["User Cache Directory"]
    C -->|Content-Addressed OID| D[mujoco.MjModel Compilation]
    
    classDef default stroke:#000,fill:#fff;
```

**Sources**:
- `CHANGELOG.md`: [11-12]()
- `build_registry.py`: [1-50]()
- `python/tests/test_closure.py`: [1-50]()

---

## 3. Modeling Parameters: geom groups, condim, solref, armature, frictionloss, implicitfast

### Geom Groups
Geoms in MJCF are assigned visual, collision, or operational categories using the `group` attribute (integers 0–5):
- `group="2"`: Visual meshes (`aloha/aloha.xml` [aloha/aloha.xml:83-85](), `sharpa_wave/right_hand.xml` [sharpa_wave/right_hand.xml:10-15]()).
- `group="3"`: Collision meshes (`aloha/aloha.xml` [aloha/aloha.xml:86-91]()).
- `group="4"` or `group="5"`: Operational sites or auxiliary debug geometries (`aloha/aloha.xml` [aloha/aloha.xml:26](), `sharpa_wave/right_hand.xml` [sharpa_wave/right_hand.xml:8]()).

### Condim (Contact Dimension)
Defines the dimensionality of the contact frictional force space (e.g., `condim="3"` for point contact with friction, `condim="6"` for full 6D frictional wrench including torsional and rolling friction).
- **Code Pointer**: `aloha/aloha.xml` [aloha/aloha.xml:87]()

### Solref (Solver Reference)
A pair of parameters `(timeconst, dampratio)` that determine the time constant and damping ratio of constraint and contact softening.
- **Code Pointer**: `aloha/aloha.xml` [aloha/aloha.xml:87]() (`solref=".01 1"`), `sharpa_wave/right_hand.xml` [sharpa_wave/right_hand.xml:17-20]()

### Armature & Frictionloss
- **Armature**: Equivalent rotor inertia reflected back through the gear ratio to the joint axis (`armature="0.395"` in `aloha/aloha.xml` [aloha/aloha.xml:32](), `sharpa_wave/right_hand.xml` [sharpa_wave/right_hand.xml:23]()):
  $$\text{Inertia}_{\text{total}} = \text{Inertia}_{\text{link}} + \text{armature} \cdot N^2$$
- **Frictionloss**: Coulomb friction torque or force opposing joint motion (`frictionloss="2.0"` in `aloha/aloha.xml` [aloha/aloha.xml:32](), `sharpa_wave/right_hand.xml` [sharpa_wave/right_hand.xml:23]()).

### Integrator: `implicitfast`
A stabilized, semi-implicit backward Euler integration scheme that improves numerical stability for stiff systems with high damping or tight constraints at larger time steps.
- **Code Pointer**: `sharpa_wave/right_hand.xml` [sharpa_wave/right_hand.xml:4](), `leap_hand/README.md` [leap_hand/README.md:49]()

```mermaid
graph TD
    A["MJCF Physics Options (<option>)"] -->|condim| B["Contact Friction Space (3 or 6)"]
    A -->|solref| C["Contact Stiffness / Damping Timeconstant"]
    A -->|integrator| D["implicitfast (Stiff System Stability)"]
    
    classDef default stroke:#000,fill:#fff;
```

**Sources**:
- `aloha/aloha.xml`: [32-87]()
- `sharpa_wave/right_hand.xml`: [4-36]()
- `leap_hand/README.md`: [49]()

---

## 4. Structure Assets: keyframe, scene.xml, and System Identification Grades

### Keyframe (`<keyframe>`)
Stores predefined states (joint positions `qpos`, velocities `qvel`, and control inputs `ctrl`) representing rest poses, zero configurations, or initialization postures.
- **Code Pointer**: `aloha/keyframe_ctrl.xml` [aloha/keyframe_ctrl.xml:1-6]()

### Scene (`scene.xml`)
Encapsulates a core model file (`<include file="<model>.xml"/>`) within a physical environment featuring a floor plane, lighting, camera configurations, and external table or fixture geometry.
- **Code Pointer**: `aloha/scene.xml` [aloha/scene.xml:1-92]()

### System Identification Grades
Quality metrics defined in the menagerie to grade model parameter fidelity against real-world hardware:
- **Grade A+**: Values derived from rigorous system identification.
- **Grade A**: Realistic values without formal identification.
- **Grade B**: Stable simulation, but contains unrealistic values.
- **Grade C**: Conditionally stable, requiring substantial tuning.
- **Code Pointer**: `README.md` [README.md:147-154]()

```mermaid
graph TD
    A["scene.xml"] -->|Includes| B["<model>.xml (Robot Kinematic Tree)"]
    A -->|Adds| C["Lighting, Floor Plane, Cameras, Environment"]
    B -->|Initializes via| D["<keyframe> (qpos, qvel, ctrl)"]
    B -->|Evaluated by| E["Quality Grading System (A+ to C)"]
    
    classDef default stroke:#000,fill:#fff;
```

**Sources**:
- `README.md`: [147-154]()
- `aloha/scene.xml`: [1-15]()
- `aloha/keyframe_ctrl.xml`: [1-10]()

---

## 5. Geometric and Anatomical Terms: VHACD, MCP/PIP/DIP

### VHACD (Volumetric Hierarchical Approximate Convex Decomposition)
An algorithm used to decompose complex non-convex 3D meshes (such as multi-fingered robot hand palms) into a collection of convex hulls for fast and accurate collision detection.
- **Code Pointer**: `sharpa_wave/CHANGELOG.md` [sharpa_wave/CHANGELOG.md:28]() (`VHACD palm collision decomposition (32 pieces)`).

### MCP / PIP / DIP
Standard anatomical joint naming conventions for multi-finger robotic hands and anthropomorphic fingers:
- **MCP**: Metacarpophalangeal joint (knuckle).
- **PIP**: Proximal interphalangeal joint (middle joint).
- **DIP**: Distal interphalangeal joint (tip joint).
- **Code Pointer**: `leap_hand/README.md` [leap_hand/README.md:37-40](), `sharpa_wave/right_hand.xml` [sharpa_wave/right_hand.xml:28-36]()

```mermaid
graph LR
    A["Raw CAD Mesh (Non-convex)"] -->|VHACD Algorithm| B["Convex Decomposition Pieces (e.g. 32 Palm Geoms)"]
    C["Anthropomorphic Finger"] -->|Joint Hierarchy| D["MCP (Metacarpophalangeal)"]
    D --> E["PIP (Proximal Interphalangeal)"]
    E --> F["DIP (Distal Interphalangeal)"]
    
    classDef default stroke:#000,fill:#fff;
```

**Sources**:
- `leap_hand/README.md`: [37-40]()
- `sharpa_wave/right_hand.xml`: [28-36]()
- `sharpa_wave/CHANGELOG.md`: [28-29]()