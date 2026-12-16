# Page: MuJoCo Menagerie Overview

# MuJoCo Menagerie Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [FAQ.md](FAQ.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [agility_cassie/README.md](agility_cassie/README.md)
- [anybotics_anymal_b/README.md](anybotics_anymal_b/README.md)
- [anybotics_anymal_c/README.md](anybotics_anymal_c/README.md)
- [anybotics_anymal_c/anymal_c_mjx.xml](anybotics_anymal_c/anymal_c_mjx.xml)
- [anybotics_anymal_c/scene_mjx.xml](anybotics_anymal_c/scene_mjx.xml)
- [apptronik_apollo/scene.xml](apptronik_apollo/scene.xml)
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [berkeley_humanoid/scene.xml](berkeley_humanoid/scene.xml)
- [bitcraze_crazyflie_2/scene.xml](bitcraze_crazyflie_2/scene.xml)
- [build_registry.py](build_registry.py)
- [franka_emika_panda/README.md](franka_emika_panda/README.md)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)
- [robotiq_2f85/README.md](robotiq_2f85/README.md)
- [shadow_hand/README.md](shadow_hand/README.md)
- [unitree_a1/README.md](unitree_a1/README.md)
- [unitree_go1/README.md](unitree_go1/README.md)
- [universal_robots_ur5e/README.md](universal_robots_ur5e/README.md)

</details>



MuJoCo Menagerie is a curated collection of high-quality robot models for the [MuJoCo](https://github.com/google-deepmind/mujoco) physics engine, maintained by Google DeepMind [README.md:20-22](). The repository addresses the challenge that simulator fidelity depends heavily on model design by providing robust, well-tested MJCF models that work reliably out of the box [README.md:24-28]().

For details on obtaining and loading models, see [Installation and Usage](#1.1). For information on model directory layouts and conventions, see [Model Organization and Structure](#1.2). For details on JAX-accelerated simulation variants, see [MJX Compatibility](#1.3).

Sources: [README.md:20-28]()

## Repository Architecture & Components

The repository integrates individual robot model directories, a standalone Python package (`python/`), build tooling, and automated CI test suites that ensure structural and physical validity [CHANGELOG.md:9-12](), [.github/workflows/build.yml:1-36]().

```mermaid
graph TD
    Repo["MuJoCo Menagerie Repo"] --> Models["Model Directories\ne.g., unitree_go2/"]
    Repo --> PyPkg["Python Package\npython/"]
    Repo --> Tooling["Tooling and Scripts\nbuild_registry.py"]
    Repo --> CI["CI Workflows\n.github/workflows/build.yml"]

    PyPkg --> Registry["registry.json"]
    Tooling --> Registry
    Models --> Registry
    CI --> TestSuite["pytest Simulation Suite"]
```
Sources: [README.md:60-86](), [.github/workflows/build.yml:1-36](), [CHANGELOG.md:9-12]()

Sources: [README.md:60-86](), [.github/workflows/build.yml:1-36](), [CHANGELOG.md:9-12]()

## Child Pages Overview

The documentation for MuJoCo Menagerie is organized into the following child pages:

- **1.1. Installation and Usage**: Covers local cloning, third-party `robot_descriptions` integration, the `mujoco-menagerie` PyPI package, cache management, and interactive scene viewing [README.md:92-111](), [python/DOC.md:3-95]().
- **1.2. Model Organization and Structure**: Details the standardized layout of model directories (`<model>.xml`, `scene.xml`, `assets/`, `LICENSE`, `README.md`, `CHANGELOG.md`), preview images, and MJCF styling conventions [README.md:60-91](), [CONTRIBUTING.md:59-92]().
- **1.3. MJX Compatibility**: Describes how MJX-optimized variants (`*_mjx.xml`, `scene_mjx.xml`) adapt models for JAX-based parallel simulation via primitive colliders, contact limits, and solver tuning [README.md:83-85](), [franka_emika_panda/README.md:48-59](), [anybotics_anymal_c/anymal_c_mjx.xml:1-29]().

Sources: [README.md:60-111](), [python/DOC.md:3-95](), [CONTRIBUTING.md:59-92]()

---

# Page: Installation and Usage

# Installation and Usage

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
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [build_registry.py](build_registry.py)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)
- [tutorial.ipynb](tutorial.ipynb)

</details>



This document details how to obtain, load, and interact with robot models from the MuJoCo Menagerie repository. It covers multiple consumption channels—including the official `mujoco-menagerie` PyPI package, the third-party `robot_descriptions` library, and direct `git clone` repository checkouts—as well as programmatic loading via Python, interactive viewing, and tutorials.

---

## 1. Installation Methods

Users can access MuJoCo Menagerie models through three primary channels depending on their workflow requirements.

```mermaid
flowchart TD
    Start[""Choose Access Channel""] --> |"Python Package"| PyPI[""mujoco-menagerie PyPI Package""]
    Start --> |"Robot Descriptions"| RD[""robot_descriptions Python Package""]
    Start --> |"Source Checkout"| Git[""Git Clone Repository""]
    
    PyPI --> PyPIAction[""pip install mujoco-menagerie / uvx mujoco-menagerie view""]
    RD --> RDAction[""pip install robot_descriptions""]
    Git --> GitAction[""git clone https://github.com/google-deepmind/mujoco_menagerie.git""]
    
    PyPIAction --> PythonAPI[""import mujoco_menagerie as mm""]
    RDAction --> LoaderAPI[""load_robot_description()""]
    GitAction --> DirectXML[""Direct MJCF XML File Loading""]
```
Sources: [README.md:92-132](), [python/DOC.md:3-10]()

### The `mujoco-menagerie` Python Package
The recommended method for Python environments is the official package, which includes automatic per-user caching and content-addressed archive resolution:
```bash
pip install mujoco-menagerie
```
You can also run models immediately from the command line without a local installation using `uvx`:
```bash
uvx mujoco-menagerie view unitree_go2
```
Sources: [README.md:113-132](), [python/DOC.md:3-10]()

### The `robot_descriptions` Package
Menagerie models are mirrored and accessible via the third-party `robot_descriptions` library:
```bash
pip install robot_descriptions
```
```python
from robot_descriptions.loaders.mujoco import load_robot_description
model = load_robot_description("panda_mj_description")
```
Sources: [README.md:107-109]()

### Direct Git Clone
For developers contributing new models or modifying existing MJCF files, clone the repository directly:
```bash
git clone https://github.com/google-deepmind/mujoco_menagerie.git
```
Sources: [README.md:97-99]()

---

## 2. Python API and Data Flow

The `mujoco_menagerie` Python package provides high-level APIs (`mm.load`, `mm.get`, `mm.names`) to fetch, extract, and compile models.

```mermaid
flowchart LR
    UserInvoke[""mm.load('unitree_go2')""] --> CacheQuery[""Cache Lookup / Fetch Archive""]
    CacheQuery --> FileClosure[""Compute File Closure closure()""]
    FileClosure --> BuildAssets[""Build assets_dict()""]
    BuildAssets --> CompileModel[""mujoco.MjModel.from_xml_string()""]
    CompileModel --> ReturnObj[""Return mujoco.MjModel""]
```
Sources: [README.md:120-124](), [python/DOC.md:15-30](), [python/tests/test_closure.py:33-106]()

### Core Package Functions
* `mm.names()`: Lists all registered robot identifiers [python/DOC.md:15]().
* `mm.robots(category)`: Filters robots by category (e.g., `'humanoid'`, `'arm'`, `'quadruped'`) [python/DOC.md:16]().
* `mm.get(name)`: Retrieves a model handle without immediate download [python/DOC.md:17]().
* `mm.load(name)`: Downloads (if necessary), compiles, and returns the default scene model [README.md:122]().

### Caching and Environment Variables
Downloaded model archives are stored in a per-user cache directory. Configuration options can be overridden using environment variables or explicit parameters:
* `MENAGERIE_CACHE_DIR` / `mm.Cache(dir=)`: Custom cache directory location [python/DOC.md:86-88]().
* `MENAGERIE_BASE_URL` / `mm.Cache(base_url=)`: Alternative archive source URL [python/DOC.md:89]().
* `MENAGERIE_ROOT` / `mm.Cache(root=)`: Points directly to a local repository checkout rather than downloading archives [python/DOC.md:90]().

Sources: [python/DOC.md:77-92]()

---

## 3. Interactive Viewing and Rendering

### Interactive Viewer
To inspect models interactively using the built-in MuJoCo viewer from a cloned repository checkout:
```bash
python -m mujoco.viewer --mjcf mujoco_menagerie/unitree_go2/scene.xml
```
Sources: [README.md:103-105]()

### Tutorial Workflow (`tutorial.ipynb`)
The `tutorial.ipynb` notebook demonstrates how to programmatically load scenes, configure offscreen rendering, iterate through model keyframes, and simulate control loops with noise perturbations [tutorial.ipynb:105-231]().

```mermaid
flowchart TD
    NotebookLoad[""mujoco.MjModel.from_xml_path()""] --> OffscreenConfig[""Configure offheight / offwidth""]
    OffscreenConfig --> RendererInit[""mujoco.Renderer()""]
    RendererInit --> KeyframeCheck[""Iterate m.nkey & mj_resetDataKeyframe()""]
    KeyframeCheck --> SimLoop[""Control perturbation & mujoco.mj_step()""]
    SimLoop --> RenderOutput[""renderer.update_scene() & media.show_image()""]
```
Sources: [tutorial.ipynb:129-231]()

---

## 4. Model Directory Layout and Local Development

Each model directory follows a strict layout enforced by test suites and CI checks [CHANGELOG.md:26]().

```mermaid
graph TD
    subgraph "Model Directory (e.g., unitree_go2)"
        XML[""<model>.xml — Pure MJCF model definition""]
        Scene[""scene.xml — Scene with plane, lights, and model""]
        MJXXML[""<model>_mjx.xml — MJX-optimized variant""]
        SceneMJX[""scene_mjx.xml — MJX scene wrapper""]
        Assets[""assets/ — Visual and collision meshes (.stl/.obj)""]
        Docs[""README.md, LICENSE, CHANGELOG.md""]
    end
    
    Scene -->|"includes"| XML
    SceneMJX -->|"includes"| MJXXML
    XML -->|"references"| Assets
    MJXXML -->|"references"| Assets
```
Sources: [README.md:60-91](), [CHANGELOG.md:26]()

### Local Developer Tools (`Makefile`)
Contributors use a standardized `Makefile` to run checks locally before pushing changes [CONTRIBUTING.md:28-34]().
* `make install`: Sets up pre-commit hooks and git hooks [Makefile:21-23]().
* `make check`: Runs fast linter, formatter (`format_xml.py`), and license validation [Makefile:25-26]().
* `make test`: Executes `pytest` simulation and structural checks across all model directories [Makefile:28-29]().
* `make all`: Executes full check, test, and package test suites mirroring CI pipelines [Makefile:49]().

Sources: [Makefile:9-49](), [CONTRIBUTING.md:28-48]()

---

# Page: Model Organization and Structure

# Model Organization and Structure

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
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [build_registry.py](build_registry.py)
- [dynamixel_2r/CHANGELOG.md](dynamixel_2r/CHANGELOG.md)
- [format_xml.py](format_xml.py)
- [franka_fr3/CHANGELOG.md](franka_fr3/CHANGELOG.md)
- [franka_fr3/README.md](franka_fr3/README.md)
- [franka_fr3/fr3.xml](franka_fr3/fr3.xml)
- [franka_fr3_v2/CHANGELOG.md](franka_fr3_v2/CHANGELOG.md)
- [franka_fr3_v2/fr3v2.xml](franka_fr3_v2/fr3v2.xml)
- [iit_softfoot/CHANGELOG.md](iit_softfoot/CHANGELOG.md)
- [low_cost_robot_arm/CHANGELOG.md](low_cost_robot_arm/CHANGELOG.md)
- [pndbotics_adam_lite/CHANGELOG.md](pndbotics_adam_lite/CHANGELOG.md)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)
- [rainbow_robotics_rby1/CHANGELOG.md](rainbow_robotics_rby1/CHANGELOG.md)
- [rainbow_robotics_rby1/LICENSE](rainbow_robotics_rby1/LICENSE)
- [regenerate_license.py](regenerate_license.py)
- [robot_soccer_kit/CHANGELOG.md](robot_soccer_kit/CHANGELOG.md)
- [test/model_dir_test.py](test/model_dir_test.py)
- [trossen_wxai/CHANGELOG.md](trossen_wxai/CHANGELOG.md)

</details>



## Purpose and Scope

This document specifies the standard organization, file layout, and structural conventions for model directories within the MuJoCo Menagerie repository. Every robot model or specialty asset is housed in a dedicated self-contained directory that adheres to strict layout and layout-validation rules [test/model_dir_test.py:34-81](). This page details the standard files (`<model>.xml`, `scene.xml`, `assets/`, `README.md`, `CHANGELOG.md`, `LICENSE`, preview images) and internal MJCF conventions (such as visual and collision default classes, element ordering, and compiler options).

Sources: [README.md:60-91](), [test/model_dir_test.py:34-81]()

---

## Standard Directory Structure

Each model directory in the repository follows a uniform layout pattern. Structural integrity across model directories is automatically enforced by repository tests, which verify the presence of mandatory documentation and scene files [test/model_dir_test.py:48-81]().

```mermaid
graph TD
    Root["mujoco_menagerie/"] --> ModelDir["<model_dir>/"]
    
    ModelDir --> ModelXML["<model>.xml"]
    ModelDir --> SceneXML["scene.xml"]
    ModelDir --> MJXXML["<model>_mjx.xml (optional)"]
    ModelDir --> MJXScene["scene_mjx.xml (optional)"]
    ModelDir --> AssetsDir["assets/"]
    ModelDir --> ReadmeMD["README.md"]
    ModelDir --> ChangelogMD["CHANGELOG.md"]
    ModelDir --> LicenseFile["LICENSE"]
    ModelDir --> PreviewPNG["<model>.png"]
    
    AssetsDir --> Meshes["Mesh Files (.obj, .stl)"]
    AssetsDir --> Textures["Texture Files (.png)"]
```

### Mandatory and Optional Files

- **`<model>.xml`**: The core MJCF definition containing the kinematic tree, inertial properties, geometry, default classes, and actuators without environment elements [README.md:79-90]().
- **`scene.xml`**: Wraps `<model>.xml` inside a standard simulation environment complete with a ground plane, lighting, and visual options [README.md:80-81]().
- **`assets/`**: A subdirectory holding all 3D surface meshes (`.obj`, `.stl`) and textures referenced by the model [README.md:74-75]().
- **`README.md`**: Model documentation describing real-world lineage, URDF-to-MJCF derivation steps, and version requirements [franka_fr3/README.md:1-35]().
- **`CHANGELOG.md`**: Model-local log tracking parameter updates, limit corrections, and schema migrations [franka_fr3/CHANGELOG.md:1-20]().
- **`LICENSE`**: The standalone copyright and licensing terms governing the model directory. These individual licenses are automatically aggregated into the root `LICENSE` file via `regenerate_license.py` [regenerate_license.py:16-94]().
- **`<model>.png`**: A standardized visual preview rendering of the model loaded inside `scene.xml` [README.md:82]().
- **`*_mjx.xml` & `scene_mjx.xml`**: Optional MJX-optimized variants tuned for hardware-accelerated simulation in JAX [README.md:83-85]().

Sources: [README.md:60-91](), [test/model_dir_test.py:48-81](), [regenerate_license.py:16-94]()

---

## Code Entity Mapping: Directory Layout Validation

The following diagram bridges the abstract model directory specification to the concrete validation checks implemented in the repository's test harness (`test/model_dir_test.py`) and license aggregation script (`regenerate_license.py`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        TestScript["test/model_dir_test.py"]
        LayoutTest["ModelDirLayoutTest.test_has_readme"]
        LicenseTest["ModelDirLayoutTest.test_has_license"]
        ChangelogTest["ModelDirLayoutTest.test_has_changelog"]
        SceneTest["ModelDirLayoutTest.test_has_scene_xml"]
        RegenerateScript["regenerate_license.py: generate_license()"]
    end
    
    subgraph "File System Entity Space"
        Readme["README.md"]
        License["LICENSE"]
        Changelog["CHANGELOG.md"]
        SceneXML["scene.xml / scene*.xml"]
        RootLicense["top-level LICENSE"]
    end
    
    LayoutTest -->|asserts is_file| Readme
    LicenseTest -->|asserts is_file| License
    ChangelogTest -->|asserts is_file| Changelog
    SceneTest -->|asserts glob| SceneXML
    RegenerateScript -->|glob */LICENSE| License
    RegenerateScript -->|concatenates into| RootLicense
```

Sources: [test/model_dir_test.py:48-81](), [regenerate_license.py:65-94]()

---

## MJCF Conventions and Internal Structure

Model XML files follow strict formatting guidelines enforced by `format_xml.py` (2-space indentation, 120-character line wrapping, and double-quoted attributes) [CONTRIBUTING.md:59-92](). 

### Core XML Sections

An MJCF file such as `fr3.xml` is structured into well-defined sequential blocks:

```mermaid
graph TD
    MJCF["<mujoco model='...'>"] --> Compiler["<compiler>"]
    MJCF --> Option["<option>"]
    MJCF --> Default["<default>"]
    MJCF --> Asset["<asset>"]
    MJCF --> Worldbody["<worldbody>"]
    MJCF --> Actuator["<actuator> (optional)"]
    
    Default --> DefaultClass["<default class='...'>"]
    DefaultClass --> JointDefaults["<joint damping armature frictionloss>"]
    DefaultClass --> VisualDefault["<default class='visual'>"]
    DefaultClass --> CollisionDefault["<default class='collision'>"]
    
    Asset --> Materials["<material>"]
    Asset --> Meshes["<mesh file='...'/>"]
    
    Worldbody --> BaseBody["<body name='base'>"]
    BaseBody --> Links["<body name='link1'>"]
    Links --> Joints["<joint>"]
    Links --> Inertial["<inertial>"]
    Links --> Geoms["Visual & Collision <geom>"]
```

### Visual and Collision Separation

To maintain clean separation between rendering fidelity and physics computation, models make extensive use of `<default>` class scoping:
- **Visual Geometries**: Assigned to `class="visual"`, referencing high-detail meshes with `group="2"` and explicitly disabling physics collision (`contype="0" conaffinity="0"`).
- **Collision Geometries**: Assigned to `class="collision"`, referencing simplified convex meshes or primitives with `group="3"`, zero density override, and active contact masks [franka_fr3/fr3.xml:11-16]().

Sources: [franka_fr3/fr3.xml:1-19](), [CONTRIBUTING.md:59-92]()

---

## Code Entity Mapping: Model XML Schema Hierarchy

The diagram below maps the logical components of a robot model description to their corresponding XML elements and attributes as seen in `fr3.xml`.

```mermaid
graph TD
    subgraph "Code Entity Space: fr3.xml"
        CompilerElem["<compiler angle='radian' meshdir='assets'/>"]
        OptionElem["<option integrator='implicitfast'/>"]
        DefaultElem["<default>"]
        AssetElem["<asset>"]
        WorldbodyElem["<worldbody>"]
    end
    
    subgraph "Physics & Structure Representation"
        CompilerElem --> MeshDir["Resolves relative mesh paths"]
        OptionElem --> Integrator["Configures default implicitfast time-stepping"]
        DefaultElem --> ClassScope["Sets shared joint damping, armature, and geom classes"]
        AssetElem --> MeshDefs["Defines visual materials and .obj/.stl mesh assets"]
        WorldbodyElem --> KinTree["Establishes inertial matrix, joints, and geom hierarchies"]
    end
```

Sources: [franka_fr3/fr3.xml:1-69]()

---

# Page: MJX Compatibility

# MJX Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aloha/README.md](aloha/README.md)
- [aloha/aloha.xml](aloha/aloha.xml)
- [aloha/filtered_cartesian_actuators.xml](aloha/filtered_cartesian_actuators.xml)
- [aloha/joint_position_actuators.xml](aloha/joint_position_actuators.xml)
- [aloha/keyframe_ctrl.xml](aloha/keyframe_ctrl.xml)
- [aloha/mjx_aloha.patch](aloha/mjx_aloha.patch)
- [aloha/mjx_filtered_cartesian_actuators.patch](aloha/mjx_filtered_cartesian_actuators.patch)
- [aloha/mjx_scene.patch](aloha/mjx_scene.patch)
- [aloha/scene.xml](aloha/scene.xml)
- [franka_emika_panda/CHANGELOG.md](franka_emika_panda/CHANGELOG.md)
- [franka_emika_panda/mjx_panda.xml](franka_emika_panda/mjx_panda.xml)
- [franka_emika_panda/mjx_panda_nohand.xml](franka_emika_panda/mjx_panda_nohand.xml)
- [franka_emika_panda/mjx_scene.xml](franka_emika_panda/mjx_scene.xml)
- [franka_emika_panda/mjx_single_cube.xml](franka_emika_panda/mjx_single_cube.xml)
- [google_barkour_v0/barkour_v0.xml](google_barkour_v0/barkour_v0.xml)
- [google_barkour_v0/scene_barkour.xml](google_barkour_v0/scene_barkour.xml)
- [google_barkour_vb/README.md](google_barkour_vb/README.md)
- [google_barkour_vb/assets/hfield.png](google_barkour_vb/assets/hfield.png)
- [google_barkour_vb/barkour_vb.png](google_barkour_vb/barkour_vb.png)
- [google_barkour_vb/barkour_vb.xml](google_barkour_vb/barkour_vb.xml)
- [google_barkour_vb/barkour_vb_mjx.xml](google_barkour_vb/barkour_vb_mjx.xml)
- [google_barkour_vb/scene.xml](google_barkour_vb/scene.xml)
- [google_barkour_vb/scene_hfield_mjx.xml](google_barkour_vb/scene_hfield_mjx.xml)
- [google_barkour_vb/scene_mjx.xml](google_barkour_vb/scene_mjx.xml)
- [google_robot/robot.xml](google_robot/robot.xml)
- [unitree_go2/CHANGELOG.md](unitree_go2/CHANGELOG.md)
- [unitree_go2/README.md](unitree_go2/README.md)
- [unitree_go2/go2.xml](unitree_go2/go2.xml)
- [unitree_go2/go2_mjx.png](unitree_go2/go2_mjx.png)
- [unitree_go2/go2_mjx.xml](unitree_go2/go2_mjx.xml)
- [unitree_go2/scene_mjx.xml](unitree_go2/scene_mjx.xml)

</details>



This page documents how models in the MuJoCo Menagerie repository are adapted for compatibility with MJX, the JAX-based implementation of MuJoCo. It details how MJX-optimized variants (`*_mjx.xml`, patch files, and `scene_mjx.xml`) differ from their standard counterparts regarding primitive colliders, contact limits, solver tuning, and actuator configurations.

Sources: [test/model_test.py:21-24](), [unitree_go2/README.md:37-46]()

## Model File Structure and Naming Conventions

MuJoCo Menagerie maintains specialized MJX variants to exploit hardware acceleration and automatic differentiation in JAX. These variants are structured via dedicated scene files, patch files, or complete standalone XML descriptions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StandardModel["StandardModelDefinition"]
        MJXVariant["MJXOptimizedVariant"]
    end
    
    subgraph "CodeEntitySpace"
        XMLStd["model.xml / scene.xml"]
        XMLMJX["model_mjx.xml / scene_mjx.xml"]
        PatchFile["mjx_model.patch"]
    end
    
    StandardModel --> XMLStd
    MJXVariant --> XMLMJX
    MJXVariant --> PatchFile
```

### Naming Conventions and Artifacts
- **Standalone MJX XML**: Files named `*_mjx.xml` (e.g., `go2_mjx.xml` [unitree_go2/go2_mjx.xml:1-1](), `barkour_vb_mjx.xml` [google_barkour_vb/barkour_vb_mjx.xml:1-1]()) or `scene_mjx.xml` [unitree_go2/README.md:39-39]().
- **Patch Files**: File diffs such as `mjx_aloha.patch` [aloha/mjx_aloha.patch:1-1]() and `mjx_scene.patch` [aloha/mjx_scene.patch:1-1]() that record deterministic transformations from standard models to MJX-compatible files.
- **Test Discovery**: The testing framework automatically discovers and validates any scene matching the `scene*mjx.xml` pattern.

Sources: [unitree_go2/README.md:39-44](), [google_barkour_vb/README.md:24-29](), [aloha/mjx_aloha.patch:1-5]()

## Common Modifications for MJX Compatibility

MJX imposes specific constraints on contact formulations, solver stiffness, and geometry types to preserve numerical stability under GPU parallelization.

```mermaid
graph TD
    subgraph "StandardPhysicsConfiguration"
        EllipticCone["cone = elliptic"]
        ComplexMeshes["Mesh Colliders & Hulls"]
        FrictionLoss["joint frictionloss"]
    end
    
    subgraph "MJXOptimizedConfiguration"
        PyramidalCone["cone = pyramidal"]
        PrimitiveSpheres["Primitive Spheres & Capsules"]
        ZeroFrictionLoss["Removed frictionloss"]
    end
    
    EllipticCone --> PyramidalCone
    ComplexMeshes --> PrimitiveSpheres
    FrictionLoss --> ZeroFrictionLoss
```

### Physics Simulation Parameters
1. **Solver Settings**: Iteration counts are heavily reduced for GPU throughput (e.g., `iterations="1" ls_iterations="5"` in `[google_barkour_vb/barkour_vb_mjx.xml:4-6]()` and `[unitree_go2/go2_mjx.xml:4-6]()`).
2. **Friction Cones**: Cones are shifted from `elliptic` to `pyramidal` (`[unitree_go2/go2_mjx.xml:4-4]()`) to simplify linear complementarity problem (LCP) solves in JAX.
3. **Damping & Friction**: Euler damping flags and joint `frictionloss` terms are frequently stripped or altered to prevent constraint explosion.

Sources: [unitree_go2/go2_mjx.xml:4-6](), [google_barkour_vb/barkour_vb_mjx.xml:4-6](), [aloha/mjx_aloha.patch:7-8]()

### Primitive Colliders and Contact Limits
Because complex mesh-mesh intersections are computationally expensive or unsupported in MJX:
- **Primitive Substitutions**: Mesh collision geoms are replaced or augmented with spheres and capsules (e.g., adding `type="capsule"` primitive colliders in `[aloha/mjx_aloha.patch:57-57]()`).
- **Convex Hull Limits**: Meshes utilize `<default><mesh maxhullvert="32"/></default>` to bound vertex complexity (`[aloha/mjx_aloha.patch:21-21]()`).
- **Contact Buffer Limits**: Custom numeric metadata like `<numeric data="12" name="max_contact_points"/>` is injected into `scene_mjx.xml` variants to bound memory allocations per contact island (`[aloha/mjx_scene.patch:10-12]()`).

Sources: [aloha/mjx_aloha.patch:20-50](), [aloha/mjx_scene.patch:10-12](), [unitree_go2/README.md:44-46]()

### Actuator and Control Tuning
Actuator gains and biases are adjusted for stability under implicitfast integrators or simplified control loops:
- General actuator parameters (`gainprm`, `biasprm`) are modified.
- Filter dynamics (`dyntype="filterexact"`, `dynprm`) are adapted for smoother execution (e.g., in `[aloha/mjx_filtered_cartesian_actuators.patch:12-16]()`).

Sources: [aloha/mjx_filtered_cartesian_actuators.patch:7-33]()

## Case Studies

### Unitree Go2 MJX
The Unitree Go2 MJX model (`go2_mjx.xml`) implements specialized foot collision geoms:
- Changes cone to `pyramidal` and increases `impratio="100"` (`[unitree_go2/go2_mjx.xml:4-4]()`).
- Substitutes non-sphere collision geoms across the torso and legs with dedicated spheres placed at joint positions (`[unitree_go2/README.md:41-45]()`, `[unitree_go2/go2_mjx.xml:82-84]()`).

Sources: [unitree_go2/README.md:39-50](), [unitree_go2/go2_mjx.xml:4-10]()

### Google Barkour vB MJX
The Barkour vB MJX scene (`scene_mjx.xml`) simplifies dynamics by:
- Disabling the `eulerdamp` flag (`[google_barkour_vb/barkour_vb_mjx.xml:4-6]()`).
- Restricting collision geometries exclusively to foot-plane interactions while setting `contype="0" conaffinity="1"` on structural collision groups (`[google_barkour_vb/barkour_vb_mjx.xml:10-12]()`).

Sources: [google_barkour_vb/README.md:22-30](), [google_barkour_vb/barkour_vb_mjx.xml:4-17]()

### ALOHA Bimanual System MJX
ALOHA's MJX patch (`mjx_aloha.patch` and `mjx_scene.patch`) modifies:
- Table collision geometries from box meshes to analytical planes (`[aloha/mjx_scene.patch:35-37]()`).
- Finger collision classes (`finger_collision`, `primitive_collision`) with customized `solref` and `friction` parameters (`[aloha/mjx_aloha.patch:40-49]()`).

Sources: [aloha/mjx_aloha.patch:1-50](), [aloha/mjx_scene.patch:1-37]()

## Testing Framework Integration

The repository integrates MJX validation checks directly into its automated test suite.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    MJXModelCheck["ValidateMJXModelStability"]
    end

    subgraph "CodeEntitySpace"
    TestModule["test/model_test.py"]
    StandardTestClass["class ModelsTest"]
    MJXTestClass["class MjxModelsTest"]
    RunSimulation["def test_mjx_simulation"]
    end

    MJXModelCheck --> TestModule
    TestModule --> StandardTestClass
    TestModule --> MJXTestClass
    MJXTestClass --> RunSimulation
```

### Execution
The test runner scans for models containing `scene*mjx.xml`, loads them via MuJoCo/MJX bindings, executes a short simulation rollout, and asserts numerical stability (checking for NaN values).

```bash
python test/model_test.py
```

Sources: [test/model_test.py:21-43](), [test/model_test.py:89-101]()

## Summary Table: Common MJX Adaptations

| Adaptation Category | Standard MuJoCo Configuration | MJX-Optimized Configuration | Primary Rationale |
|---------------------|-------------------------------|-----------------------------|-------------------|
| Friction Cone | `cone="elliptic"` | `cone="pyramidal"` | Simplifies linear complementarity solves |
| Solver Iterations | Default (e.g., `iterations="100"`) | `iterations="1" ls_iterations="5"` | Maximizes GPU parallel throughput |
| Euler Damping | Enabled (`eulerdamp` active) | `<flag eulerdamp="disable"/>` | Prevents numerical instability in JAX |
| Joint Friction | Non-zero `frictionloss` | Removed or zeroed `frictionloss` | Avoids constraint discontinuities |
| Collision Primitives| Complex meshes and hulls | Primitive spheres and capsules | Accelerates narrow-phase collision queries |
| Contact Limits | Unbounded or default pools | `<numeric name="max_contact_points" data="12"/>` | Bounds static GPU memory buffers |

Sources: [unitree_go2/go2_mjx.xml:4-6](), [google_barkour_vb/barkour_vb_mjx.xml:4-6](), [aloha/mjx_aloha.patch:7-50](), [aloha/mjx_scene.patch:10-12]()

---

# Page: Humanoid Robots

# Humanoid Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apptronik_apollo/CHANGELOG.md](apptronik_apollo/CHANGELOG.md)
- [apptronik_apollo/README.md](apptronik_apollo/README.md)
- [apptronik_apollo/apptronik_apollo.xml](apptronik_apollo/apptronik_apollo.xml)
- [berkeley_humanoid/CHANGELOG.md](berkeley_humanoid/CHANGELOG.md)
- [berkeley_humanoid/berkeley_humanoid.xml](berkeley_humanoid/berkeley_humanoid.xml)
- [booster_t1/CHANGELOG.md](booster_t1/CHANGELOG.md)
- [booster_t1/t1.xml](booster_t1/t1.xml)
- [fourier_n1/CHANGELOG.md](fourier_n1/CHANGELOG.md)
- [fourier_n1/n1.xml](fourier_n1/n1.xml)
- [pal_talos/CHANGELOG.md](pal_talos/CHANGELOG.md)
- [pal_tiago/CHANGELOG.md](pal_tiago/CHANGELOG.md)
- [pal_tiago_dual/CHANGELOG.md](pal_tiago_dual/CHANGELOG.md)
- [unitree_g1/CHANGELOG.md](unitree_g1/CHANGELOG.md)
- [unitree_g1/README.md](unitree_g1/README.md)
- [unitree_g1/g1.png](unitree_g1/g1.png)
- [unitree_g1/g1.xml](unitree_g1/g1.xml)
- [unitree_g1/g1_mjlab.xml](unitree_g1/g1_mjlab.xml)
- [unitree_g1/g1_mjx.xml](unitree_g1/g1_mjx.xml)
- [unitree_g1/g1_mjx_colliders.png](unitree_g1/g1_mjx_colliders.png)
- [unitree_g1/g1_with_hands.xml](unitree_g1/g1_with_hands.xml)
- [unitree_g1/scene.xml](unitree_g1/scene.xml)
- [unitree_g1/scene_mjx.xml](unitree_g1/scene_mjx.xml)

</details>



This page provides an overview of the humanoid and musculoskeletal humanoid models available in the MuJoCo Menagerie. Humanoid robots share common architectural patterns, including a 6-DOF floating base joint (`type="free"`), integrated IMU sensors for orientation and motion feedback, and standardized position or motor actuator classes configured for stable PD control under the `implicitfast` integrator [apptronik_apollo/apptronik_apollo.xml:1-91](), [unitree_g1/g1.xml:1-70](), [fourier_n1/n1.xml:1-81]().

```mermaid
graph TD
    Humanoids["Humanoid Robots Category"] --> Apollo["Apptronik Apollo"]
    Humanoids --> G1["Unitree G1"]
    Humanoids --> Others["Other Humanoids & Bipeds"]
    Humanoids --> MSHuman["MS-Human-700 Musculoskeletal"]
```

Sources: [apptronik_apollo/apptronik_apollo.xml:1-91](), [unitree_g1/g1.xml:1-70](), [fourier_n1/n1.xml:1-81]()

---

## 2.1. Apptronik Apollo

The **Apptronik Apollo** model is a full-size humanoid robot featuring over 35 degrees of freedom, detailed kinematic chains for the torso, arms, and legs, and integrated Ability Hand assets [apptronik_apollo/apptronik_apollo.xml:1-73](). It uses precise inertial properties and collision geometries paired with explicit joint limits and damping parameters [apptronik_apollo/apptronik_apollo.xml:6-112]().

For detailed documentation, kinematics, and configuration, see [Apptronik Apollo](#2.1).

Sources: [apptronik_apollo/apptronik_apollo.xml:1-112]()

---

## 2.2. Unitree G1

The **Unitree G1** is a compact 29-DOF humanoid robot [unitree_g1/g1.xml:1-70]() available in several variants, including the standard model (`g1.xml`) [unitree_g1/g1.xml:1-30](), the hand-equipped version (`g1_with_hands.xml`) [unitree_g1/g1_with_hands.xml:1-25](), the reinforcement learning optimized MJX version (`g1_mjx.xml`) [unitree_g1/g1_mjx.xml:1-27](), and the programmatic `mjlab` variant (`g1_mjlab.xml`) [unitree_g1/g1_mjlab.xml:1-18]().

For detailed documentation of variants, colliders, and keyframes, see [Unitree G1](#2.2).

Sources: [unitree_g1/g1.xml:1-70](), [unitree_g1/g1_mjx.xml:1-27](), [unitree_g1/g1_mjlab.xml:1-18]()

---

## 2.3. Other Humanoids and Bipeds

The menagerie includes a wide selection of alternative bipedal and humanoid systems spanning research platforms and commercial robots. This includes the Unitree H1, Booster T1 [booster_t1/t1.xml](), Fourier N1 [fourier_n1/n1.xml:1-35](), Berkeley Humanoid, PAL Talos, PNDbotics Adam Lite, Robotis OP3, Agility Cassie, and the ToddlerBot 2XC/2XM families.

For detailed breakdowns of these systems, see [Other Humanoids and Bipeds](#2.3).

Sources: [fourier_n1/n1.xml:1-35]()

---

## 2.4. MS-Human-700 Musculoskeletal Model

The `ms_human_700` model provides a biomechanically detailed musculoskeletal human representation. It leverages modular assets for muscle-tendon units, equality constraints, complex geometries, and specialized base, locomotion, and manipulation variants complete with dedicated simulation scenes.

For comprehensive details on muscle definitions and scene variants, see [MS-Human-700 Musculoskeletal Model](#2.4).

Sources: [apptronik_apollo/apptronik_apollo.xml:1-25]()

---

# Page: Apptronik Apollo

# Apptronik Apollo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apptronik_apollo/CHANGELOG.md](apptronik_apollo/CHANGELOG.md)
- [apptronik_apollo/README.md](apptronik_apollo/README.md)
- [apptronik_apollo/apptronik_apollo.xml](apptronik_apollo/apptronik_apollo.xml)
- [berkeley_humanoid/CHANGELOG.md](berkeley_humanoid/CHANGELOG.md)
- [berkeley_humanoid/berkeley_humanoid.xml](berkeley_humanoid/berkeley_humanoid.xml)
- [booster_t1/CHANGELOG.md](booster_t1/CHANGELOG.md)
- [booster_t1/t1.xml](booster_t1/t1.xml)
- [fourier_n1/CHANGELOG.md](fourier_n1/CHANGELOG.md)
- [fourier_n1/n1.xml](fourier_n1/n1.xml)
- [pal_talos/CHANGELOG.md](pal_talos/CHANGELOG.md)
- [pal_tiago/CHANGELOG.md](pal_tiago/CHANGELOG.md)
- [pal_tiago_dual/CHANGELOG.md](pal_tiago_dual/CHANGELOG.md)
- [unitree_g1/CHANGELOG.md](unitree_g1/CHANGELOG.md)
- [unitree_g1/g1_mjlab.xml](unitree_g1/g1_mjlab.xml)
- [unitree_g1/g1_mjx.xml](unitree_g1/g1_mjx.xml)

</details>



This document provides technical details about the Apptronik Apollo humanoid robot model included in the MuJoCo Menagerie repository. It covers the model structure, joint system, actuation, Ability Hand integration, sensor configuration, and simulation properties of this full-body humanoid robot.

Sources: [apptronik_apollo/README.md:1-22](), [apptronik_apollo/apptronik_apollo.xml:1-26]()

## Model Overview and Code Architecture

The Apptronik Apollo is a full-size humanoid robot model defined in `apptronik_apollo/apptronik_apollo.xml`. It incorporates 34 degrees of freedom, an advanced floating base representation, articulated torso and neck assemblies, multi-joint arms equipped with Ability Hand end-effectors, and articulated legs with dedicated foot links. 

The model requires MuJoCo 3.0.0 or later and uses the `implicitfast` integrator with a 0.005s timestep.

```mermaid
graph TD
    subgraph "Code Entity Space: apptronik_apollo.xml Hierarchy"
        mujoco["mujoco model=\"apptronik_apollo\""] --> compiler["compiler (angle=radian, eulerseq=zyx)"]
        mujoco --> option["option (timestep=0.005, integrator=implicitfast)"]
        mujoco --> defaults["default class definitions"]
        mujoco --> asset["asset (STL meshes in assets/)"]
        mujoco --> worldbody["worldbody"]
        
        worldbody --> base_link["body name=\"base_link\""]
        base_link --> floating_joint["joint name=\"floating_base\" (type=free)"]
        base_link --> pelvis_geom["geom name=\"collision_capsule_body_pelvis\""]
        base_link --> torso_roll_body["body name=\"torso_roll_link\""]
        
        torso_roll_body --> torso_yaw_joint["joint name=\"torso_yaw\""]
        torso_yaw_joint --> torso_pitch_body["body name=\"torso_pitch_link\""]
        torso_pitch_body --> torso_roll_joint["joint name=\"torso_roll\""]
        torso_roll_joint --> torso_link_body["body name=\"torso_link\""]
        
        torso_link_body --> imu_site["site name=\"imu\""]
        torso_link_body --> neck_yaw_body["body name=\"neck_yaw_link\""]
    end

    classDef codeStyle fill:#fff,stroke:#333,stroke-width:1px;
    class mujoco,compiler,option,defaults,asset,worldbody,base_link,floating_joint,pelvis_geom,torso_roll_body,torso_yaw_joint,torso_pitch_body,torso_roll_joint,torso_link_body,imu_site,neck_yaw_body codeStyle;
```

Sources: [apptronik_apollo/apptronik_apollo.xml:1-122]()

## Physical Configuration and Defaults

The global simulation options and default geom/joint parameters are configured within the `<default>` block of the model XML.

| Parameter | XML Element / Attribute | Value |
|-----------|-------------------------|-------|
| Timestep | `<option timestep>` | `0.005` |
| Integrator | `<option integrator>` | `implicitfast` |
| Default Geom Margin | `<default><geom margin>` | `0.0005` |
| Default Geom Solref | `<default><geom solref>` | `0.005 1` |
| Equality Solref/Solimp | `<default><equality>` | `solref="0.005 1" solimp="0.99 0.999 0.00001"` |

The model defines three primary geom classes:
- `visual`: High-fidelity mesh representations separated into `visual_dark` (`rgba="0.098 0.098 0.098 1"`) and `visual_light` (`rgba="0.960 0.960 0.952 1"`) [apptronik_apollo/apptronik_apollo.xml:13-21]().
- `collision`: Simplified collision primitives (`group="3"`, `rgba="0 1 0 0.4"`) [apptronik_apollo/apptronik_apollo.xml:22-24]().
- `active_adhesion`: Specialized geom class for adhesion mechanics (`rgba=".8 .5 .5 1"`, `margin="0.01"`, `gap="0.01"`) [apptronik_apollo/apptronik_apollo.xml:10-12]().

Sources: [apptronik_apollo/apptronik_apollo.xml:1-26]()

## Joint System and Kinematic Tree

The kinematic tree spans from the floating root node (`base_link`) out to the extremities. The joint configurations feature explicit damping, friction loss, and armature parameters to facilitate sim-to-real transfer.

```mermaid
graph TD
    subgraph "Kinematic Chain & Joint Entities"
        base["base_link\npos=\"0 0 1.0813\""] --> f_joint["floating_base (type=free)"]
        base --> torso_roll_link["torso_roll_link"]
        torso_roll_link --> t_yaw["torso_yaw\n(damping=200, frictionloss=0.7)"]
        t_yaw --> torso_pitch_link["torso_pitch_link"]
        torso_pitch_link --> t_roll["torso_roll\n(damping=165, frictionloss=4.53)"]
        t_roll --> torso_link["torso_link"]
        torso_link --> t_pitch["torso_pitch\n(damping=142, frictionloss=13.15)"]
        t_pitch --> neck_yaw_link["neck_yaw_link"]
        neck_yaw_link --> n_yaw["neck_yaw\n(damping=15, armature=0.0368)"]
    end

    classDef ent fill:#fff,stroke:#333,stroke-width:1px;
    class base,f_joint,torso_roll_link,t_yaw,torso_pitch_link,t_roll,torso_link,t_pitch,neck_yaw_link,n_yaw ent;
```

Key joint attributes from code:
- `torso_yaw`: Axis `0 0 -1`, range `[-0.829, 0.829]`, damping `200`, frictionloss `0.7`, armature `0.231` [apptronik_apollo/apptronik_apollo.xml:98-99]().
- `torso_roll`: Axis `1 0 0`, range `[-0.209, 0.209]`, damping `165`, frictionloss `4.53`, armature `1.565` [apptronik_apollo/apptronik_apollo.xml:104-105]().
- `torso_pitch`: Axis `0 1 0`, range `[-0.305, 1.353]`, damping `142`, frictionloss `13.15`, armature `0.971` [apptronik_apollo/apptronik_apollo.xml:110-111]().
- `neck_yaw`: Axis `0 0 1`, range `[-1.658, 1.658]`, damping `15`, frictionloss `0`, armature `0.0368` [apptronik_apollo/apptronik_apollo.xml:120-121]().

Sources: [apptronik_apollo/apptronik_apollo.xml:91-127]()

## Sensor Integration (IMU and Cameras)

The model includes simulation sites for inertial measurement units and depth/RGB visual frames mounted on the torso.

- **IMU Site**: Defined on `torso_link` at local coordinates `pos="0.067 5.547e-16 0.124874"` with rotation `euler="0.0 1.5708 3.14159"` [apptronik_apollo/apptronik_apollo.xml:112]().
- **Cameras**: Two Intel RealSense-style depth/RGB camera frames (`torso_oak_d_pro_w_rear_frame_link` and `torso_oak_d_pro_w_front_frame_link`) are attached to the torso with pre-calculated rigid offsets and fixed orientations (`fovy="70.0"`) [apptronik_apollo/apptronik_apollo.xml:77-88]().

Sources: [apptronik_apollo/apptronik_apollo.xml:77-112]()

## Ability Hand Integration and Assets

The model integrates the **Ability Hand** end-effector system, utilizing dedicated mesh assets located in the `assets/ability_hand/` directory.

- **Mesh Assets**: Includes components such as `ability_hand/wrist_adapter.STL`, `ability_hand/FB_palm_ref.STL`, `ability_hand/idx-F1.STL`, `ability_hand/thumb-F1.STL`, and mirrored variants for the right side (`ability_hand/FB_palm_ref_MIR.STL`, `ability_hand/thumb-F1-MIR.STL`) [apptronik_apollo/apptronik_apollo.xml:43-59]().
- **Kinematic Structure**: The hands attach to the `l_wrist_pitch_link` and `r_wrist_pitch_link` kinematic terminals, providing multi-phalanx articulation for dexterous manipulation research.

Sources: [apptronik_apollo/apptronik_apollo.xml:43-59]()

## Version History and Changelog

Notable updates to the Apptronik Apollo model structure and assets:

| Date | Description |
|------|-------------|
| 2026-11-02 | Migrated legacy joint `actuatorfrcrange` attributes to actuator `forcerange`. |
| 2026-11-01 | Relocated scene lighting definitions from robot XML to scene XML. |
| 2025-09-19 | Reordered `stand` keyframe controls to match the active actuator order. |
| 2025-05-02 | Aligned actuator sequence with joint sequence and renamed `kv` parameters to `damping`. |
| 2025-04-17 | Performed IMU position correction per Apptronik engineering requests. |
| 2025-03-15 | Corrected finger distal link orientations. |
| 2024-12-20 | Initial release of the Apptronik Apollo MJCF model. |

Sources: [apptronik_apollo/CHANGELOG.md:1-33]()

---

# Page: Unitree G1

# Unitree G1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apptronik_apollo/CHANGELOG.md](apptronik_apollo/CHANGELOG.md)
- [apptronik_apollo/README.md](apptronik_apollo/README.md)
- [apptronik_apollo/apptronik_apollo.xml](apptronik_apollo/apptronik_apollo.xml)
- [berkeley_humanoid/CHANGELOG.md](berkeley_humanoid/CHANGELOG.md)
- [berkeley_humanoid/berkeley_humanoid.xml](berkeley_humanoid/berkeley_humanoid.xml)
- [booster_t1/CHANGELOG.md](booster_t1/CHANGELOG.md)
- [booster_t1/t1.xml](booster_t1/t1.xml)
- [fourier_n1/CHANGELOG.md](fourier_n1/CHANGELOG.md)
- [fourier_n1/n1.xml](fourier_n1/n1.xml)
- [pal_talos/CHANGELOG.md](pal_talos/CHANGELOG.md)
- [pal_tiago/CHANGELOG.md](pal_tiago/CHANGELOG.md)
- [pal_tiago_dual/CHANGELOG.md](pal_tiago_dual/CHANGELOG.md)
- [unitree_g1/CHANGELOG.md](unitree_g1/CHANGELOG.md)
- [unitree_g1/README.md](unitree_g1/README.md)
- [unitree_g1/g1.png](unitree_g1/g1.png)
- [unitree_g1/g1.xml](unitree_g1/g1.xml)
- [unitree_g1/g1_mjlab.xml](unitree_g1/g1_mjlab.xml)
- [unitree_g1/g1_mjx.xml](unitree_g1/g1_mjx.xml)
- [unitree_g1/g1_mjx_colliders.png](unitree_g1/g1_mjx_colliders.png)
- [unitree_g1/g1_with_hands.xml](unitree_g1/g1_with_hands.xml)
- [unitree_g1/scene.xml](unitree_g1/scene.xml)
- [unitree_g1/scene_mjx.xml](unitree_g1/scene_mjx.xml)

</details>



This page provides detailed technical documentation of the Unitree G1 humanoid robot model family within the MuJoCo Menagerie repository. It covers the standard 29-DoF model (`g1.xml`), the hand-equipped variant (`g1_with_hands.xml`), the high-performance MJX-optimized physics variant (`g1_mjx.xml`), and the programmatic MJLab variant (`g1_mjlab.xml`).

Sources: [unitree_g1/README.md:1-45](), [unitree_g1/CHANGELOG.md:1-36](), [unitree_g1/g1.xml:1-21]()

## Overview

The Unitree G1 is a bipedal humanoid robot developed by Unitree Robotics. The MuJoCo Menagerie implementation maps the official robot description into optimized MJCF specifications. The variants target standard simulation (`g1.xml`), dexterous manipulation (`g1_with_hands.xml`), hardware-in-the-loop and reinforcement learning via MJX (`g1_mjx.xml`), and programmatic control via MJLab (`g1_mjlab.xml`).

Sources: [unitree_g1/README.md:10-40](), [unitree_g1/CHANGELOG.md:1-20]()

## Model Variants and XML Layout

The directory contains four primary robot definitions alongside scene files and assets:

| Variant File | Description | Key Differences |
|--------------|-------------|-----------------|
| `g1.xml` | Standard 29-DoF model | Uses mesh colliders, `kp=500`, default joint/actuator parameters |
| `g1_with_hands.xml` | 43-DoF model with hands | Adds 7-DoF articulated fingers per hand |
| `g1_mjx.xml` | MJX Reinforcement Learning model | Simplified capsule colliders, `kp=75`/`kv=2`, disabled default contacts with explicit contact pairs |
| `g1_mjlab.xml` | MJLab framework model | Derived from `g1_mjx.xml`, features capsule foot colliders, active self-collisions, and stripped-down actuator/solver declarations |

Sources: [unitree_g1/README.md:12-40](), [unitree_g1/CHANGELOG.md:5-16](), [unitree_g1/g1.xml:1-20](), [unitree_g1/g1_mjx.xml:1-27](), [unitree_g1/g1_mjlab.xml:1-17]()

## Kinematic Structure and Code Entities

The root body for all variants is `pelvis`, attached to the world via a 6-DoF free joint `floating_base_joint`.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        pelvis["pelvis (freejoint: floating_base_joint)"]
        
        pelvis --> left_hip_pitch_link["left_hip_pitch_link (joint: left_hip_pitch_joint)"]
        pelvis --> right_hip_pitch_link["right_hip_pitch_link (joint: right_hip_pitch_joint)"]
        pelvis --> waist_yaw_link["waist_yaw_link (joint: waist_yaw_joint)"]
        
        left_hip_pitch_link --> left_hip_roll_link["left_hip_roll_link"]
        left_hip_roll_link --> left_hip_yaw_link["left_hip_yaw_link"]
        left_hip_yaw_link --> left_knee_link["left_knee_link"]
        left_knee_link --> left_ankle_pitch_link["left_ankle_pitch_link"]
        left_ankle_pitch_link --> left_ankle_roll_link["left_ankle_roll_link (site: left_foot)"]
        
        waist_yaw_link --> waist_roll_link["waist_roll_link"]
        waist_roll_link --> torso_link["torso_link (site: imu_in_pelvis)"]
        
        torso_link --> left_shoulder_pitch_link["left_shoulder_pitch_link"]
        torso_link --> right_shoulder_pitch_link["right_shoulder_pitch_link"]
    end
```

Sources: [unitree_g1/g1.xml:64-117](), [unitree_g1/g1_mjx.xml:150-165]()

### Root Body and Base

The pelvis contains mass properties and sensor mounting points for inertial measurement:
- Position: `[0, 0, 0.793]`
- Mass: `3.813 kg`
- IMU Site: `imu_in_pelvis`

Sources: [unitree_g1/g1.xml:65-71]()

### Leg and Ankle Implementation

Each leg comprises a 6-DoF kinematic chain handling pitch, roll, and yaw at the hip, a knee pitch, and pitch/roll at the ankle. In `g1.xml`, foot contact is managed via priority sphere geoms (`class="foot"`), whereas `g1_mjx.xml` and `g1_mjlab.xml` transition to box or capsule foot definitions for stable gradient-based optimization in MJX.

Sources: [unitree_g1/g1.xml:72-112](), [unitree_g1/g1_mjx.xml:15-20](), [unitree_g1/g1_mjlab.xml:10-14]()

## Joint Control System and Actuators

The standard model (`g1.xml`) initializes position actuators with high stiffness, whereas the MJX variant (`g1_mjx.xml`) implements lower PD gains and explicit `forcerange` limits tailored for reinforcement learning and hardware transfer via MuJoCo Playground.

```mermaid
graph LR
    subgraph "ControlMappingSpace"
        PositionActuator["position (class='g1')"] --> |"Controls"| JointEntity["Joint (e.g. left_hip_pitch_joint)"]
        DefaultParams["Default Parameters<br/>kp=75, kv=2<br/>armature=0.01<br/>frictionloss=0.1"] --> PositionActuator
        ForceLimits["forcerange (-88 88)"] --> PositionActuator
    end
```

Sources: [unitree_g1/g1.xml:6-11](), [unitree_g1/g1_mjx.xml:8-45]()

## MJX and MJLab Optimizations

The `g1_mjx.xml` file incorporates performance optimizations for GPU-accelerated simulation:
- **Solver Options**: `timestep="0.004"`, `iterations="5"`, `ls_iterations="8"`, and `eulerdamp="disable"`.
- **Contact Filtering**: Disables default automatic broadphase contacts (`contype="0" conaffinity="0"` on geoms) to rely on explicit contact pairs optimized for GPU memory layout.
- **Colliders**: Replaces complex mesh collision geometries with primitive capsules (`type="capsule"`).

The `g1_mjlab.xml` variant strips away hardcoded actuator elements and solver tags to allow programmatic generation and policy training within the MJLab framework, adding `autolimits="true"`.

Sources: [unitree_g1/g1_mjx.xml:1-27](), [unitree_g1/g1_mjlab.xml:1-17](), [unitree_g1/CHANGELOG.md:13-16]()

Sources: [unitree_g1/g1.xml:1-21](), [unitree_g1/g1_with_hands.xml:1-21](), [unitree_g1/g1_mjx.xml:1-30](), [unitree_g1/g1_mjlab.xml:1-18](), [unitree_g1/README.md:1-64](), [unitree_g1/CHANGELOG.md:1-36]()

---

# Page: Other Humanoids and Bipeds

# Other Humanoids and Bipeds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agility_cassie/cassie.png](agility_cassie/cassie.png)
- [agility_cassie/scene.xml](agility_cassie/scene.xml)
- [anybotics_anymal_b/scene.xml](anybotics_anymal_b/scene.xml)
- [anybotics_anymal_c/scene.xml](anybotics_anymal_c/scene.xml)
- [apptronik_apollo/CHANGELOG.md](apptronik_apollo/CHANGELOG.md)
- [apptronik_apollo/README.md](apptronik_apollo/README.md)
- [apptronik_apollo/apptronik_apollo.xml](apptronik_apollo/apptronik_apollo.xml)
- [berkeley_humanoid/CHANGELOG.md](berkeley_humanoid/CHANGELOG.md)
- [berkeley_humanoid/berkeley_humanoid.xml](berkeley_humanoid/berkeley_humanoid.xml)
- [booster_t1/CHANGELOG.md](booster_t1/CHANGELOG.md)
- [booster_t1/t1.xml](booster_t1/t1.xml)
- [fourier_n1/CHANGELOG.md](fourier_n1/CHANGELOG.md)
- [fourier_n1/n1.xml](fourier_n1/n1.xml)
- [franka_emika_panda/scene.xml](franka_emika_panda/scene.xml)
- [pal_talos/CHANGELOG.md](pal_talos/CHANGELOG.md)
- [pal_talos/talos.xml](pal_talos/talos.xml)
- [pal_talos/talos_motor.xml](pal_talos/talos_motor.xml)
- [pal_talos/talos_position.xml](pal_talos/talos_position.xml)
- [pal_tiago/CHANGELOG.md](pal_tiago/CHANGELOG.md)
- [pal_tiago_dual/CHANGELOG.md](pal_tiago_dual/CHANGELOG.md)
- [pndbotics_adam_lite/adam_lite.xml](pndbotics_adam_lite/adam_lite.xml)
- [shadow_hand/scene_left.xml](shadow_hand/scene_left.xml)
- [shadow_hand/scene_right.xml](shadow_hand/scene_right.xml)
- [toddlerbot_2xc/scene.xml](toddlerbot_2xc/scene.xml)
- [toddlerbot_2xc/scene_mjx.xml](toddlerbot_2xc/scene_mjx.xml)
- [toddlerbot_2xc/scene_pos.xml](toddlerbot_2xc/scene_pos.xml)
- [toddlerbot_2xc/toddlerbot_2xc.xml](toddlerbot_2xc/toddlerbot_2xc.xml)
- [toddlerbot_2xc/toddlerbot_2xc_mjx.xml](toddlerbot_2xc/toddlerbot_2xc_mjx.xml)
- [toddlerbot_2xc/toddlerbot_2xc_pos.xml](toddlerbot_2xc/toddlerbot_2xc_pos.xml)
- [toddlerbot_2xm/scene.xml](toddlerbot_2xm/scene.xml)
- [toddlerbot_2xm/scene_mjx.xml](toddlerbot_2xm/scene_mjx.xml)
- [toddlerbot_2xm/scene_pos.xml](toddlerbot_2xm/scene_pos.xml)
- [toddlerbot_2xm/toddlerbot_2xm.xml](toddlerbot_2xm/toddlerbot_2xm.xml)
- [toddlerbot_2xm/toddlerbot_2xm_mjx.xml](toddlerbot_2xm/toddlerbot_2xm_mjx.xml)
- [toddlerbot_2xm/toddlerbot_2xm_pos.xml](toddlerbot_2xm/toddlerbot_2xm_pos.xml)
- [unitree_a1/scene.xml](unitree_a1/scene.xml)
- [unitree_g1/CHANGELOG.md](unitree_g1/CHANGELOG.md)
- [unitree_g1/g1_mjlab.xml](unitree_g1/g1_mjlab.xml)
- [unitree_g1/g1_mjx.xml](unitree_g1/g1_mjx.xml)
- [unitree_h1/h1.xml](unitree_h1/h1.xml)
- [unitree_h1/scene.xml](unitree_h1/scene.xml)
- [universal_robots_ur5e/scene.xml](universal_robots_ur5e/scene.xml)

</details>



## Purpose and Scope
This leaf page provides technical documentation for the auxiliary humanoid and biped robot models included in the MuJoCo Menagerie repository. These models span heavy industrial research humanoids, lightweight open-source platforms, bird-like bipeds, and modular educational kits. Specifically, this page covers:
- **Unitree H1** (`unitree_h1/h1.xml`)
- **Booster T1** (`booster_t1/t1.xml`) [booster_t1/CHANGELOG.md:1-13]()
- **Fourier N1** (`fourier_n1/n1.xml`)
- **Berkeley Humanoid** (`berkeley_humanoid/berkeley_humanoid.xml`)
- **PAL Talos** (`pal_talos/talos.xml`, `talos_motor.xml`, `talos_position.xml`)
- **PNDbotics Adam Lite** (`pndbotics_adam_lite/adam_lite.xml`)
- **Robotis OP3**
- **Agility Cassie** (`agility_cassie/scene.xml`)
- **ToddlerBot 2XC & 2XM Families** (`toddlerbot_2xc/`, `toddlerbot_2xm/`) [toddlerbot_2xm/toddlerbot_2xm.xml:1-35]()

---

## 1. Full-Size and Research Humanoids

The repository includes several full-size or torso-equipped humanoid robots designed for torque-controlled locomotion and upper-body manipulation research.

### Structural Conventions
All full-size humanoid models adhere to the standard Menagerie humanoid layout:
- **Floating Base**: Root bodies are connected to the world via a 6-DoF free joint (`type="free"`), allowing unconstrained spatial movement.
- **Collision and Visual separation**: Geometries are partitioned into visual meshes (`group="2"` or `group="1"`) and primitive collision shapes (`group="3"` capsules/boxes) to maximize simulation throughput.
- **Sensors**: Inertial Measurement Units (IMUs) are attached to the torso body to provide orientation, angular velocity, and linear acceleration feedback.

### Key Model Variants
- **Unitree H1**: Features high-torque electric actuators optimized for dynamic running and jumping. The scene description separates the robot from lighting and floor assets (`unitree_h1/scene.xml`).
- **Booster T1**: Incorporates lightweight structural design with integrated joint dampings and actuator force ranges updated for modern MuJoCo integration [booster_t1/CHANGELOG.md:5-7]().
- **Fourier N1 & Berkeley Humanoid**: Compact torque-dense humanoids configured with explicit joint limits and motor armature parameters to facilitate sim-to-real reinforcement learning transfer.
- **PAL Talos**: A heavy-duty torque-controlled humanoid available in multiple control interface variants (`talos.xml`, `talos_motor.xml`, `talos_position.xml`) allowing evaluation under torque, motor, or position control regimes.
- **PNDbotics Adam Lite**: Lightweight biped configuration focusing on compliant lower-limb mechanics.

```mermaid
graph TD
    A["World Body Root"] --> B["Floating Base Joint (free)"]
    B --> C["Pelvis / Torso Link"]
    C --> D["IMU Sensor Site"]
    C --> E["Left/Right Arm Chains"]
    C --> F["Waist / Torso Actuation Chain"]
    C --> G["Left/Right Leg Chains"]
    
    sub:FullSizeHumanoids["Full-Size Humanoids Architecture"]
    style sub:FullSizeHumanoids fill:none,stroke:none
```
*Figure 1: Common kinematic topology for full-size humanoids (Unitree H1, Booster T1, Fourier N1, Berkeley Humanoid, PAL Talos, Adam Lite).*

**Sources:**
- `unitree_h1/h1.xml`
- `unitree_h1/scene.xml`
- `booster_t1/t1.xml`
- `booster_t1/CHANGELOG.md` [booster_t1/CHANGELOG.md:1-13]()
- `fourier_n1/n1.xml`
- `berkeley_humanoid/berkeley_humanoid.xml`
- `pal_talos/talos.xml`

---

## 2. Bipeds and Special Morphology: Agility Cassie & Robotis OP3

### Agility Cassie
Agility Cassie represents a distinct bipedal morphology inspired by avian locomotion, lacking an upper torso and arms.
- **File Structure**: Located under `agility_cassie/` with `scene.xml` serving as the primary simulation entry point.
- **Kinematics**: Features a floating base connected to a pelvis, dual multi-segment legs with spring-loaded compliant elements, and point-feet.
- **Actuation**: Modeled with specialized transmission and joint constraints to accurately reflect the multi-articular pantograph leg linkage of the hardware.

### Robotis OP3
- **Morphology**: A miniature humanoid robot widely used for education and RoboCup competitions.
- **Implementation**: Utilizes position-controlled Dynamixel actuators with lightweight plastic and metal bracket meshes, emphasizing low inertia and fast position tracking.

```mermaid
graph TD
    A["Cassie Scene (agility_cassie/scene.xml)"] --> B["Pelvis Root Body"]
    B --> C["Left Leg Mechanism"]
    B --> D["Right Leg Mechanism"]
    C --> E["Spring-Loaded Pantograph Joints"]
    D --> F["Spring-Loaded Pantograph Joints"]
    E --> G["Point Foot Contact"]
    F --> H["Point Foot Contact"]

    sub:CassieTopo["Agility Cassie Kinematic Layout"]
    style sub:CassieTopo fill:none,stroke:none
```
*Figure 2: Component breakdown of the Agility Cassie biped model.*

**Sources:**
- `agility_cassie/scene.xml`

---

## 3. Modular Research Bipeds: ToddlerBot 2XC and 2XM Families

The ToddlerBot project provides modular, low-cost bipedal robot descriptions separated into the **2XC** and **2XM** families, with variants for direct position control (`_pos.xml`), motor control (`.xml`), and MJX acceleration (`_mjx.xml`).

### Actuator and Joint Classes
The Toddlerbot models define a comprehensive `<default>` block mapping specific Dynamixel smart servo models to physical joint properties (damping, armature, and friction loss) [toddlerbot_2xm/toddlerbot_2xm.xml:14-32]():

```xml
<default class="XC330">
  <joint damping="0.001" armature="0.0048" frictionloss="0.006"/>
</default>
<default class="XC430">
  <joint damping="0.0072" armature="0.0044" frictionloss="0.014"/>
</default>
<default class="XM430-W350">
  <joint damping="0.0133" armature="0.0025" frictionloss="0.105"/>
</default>
<default class="XM430-W210">
  <joint damping="0.0064" armature="0.0022" frictionloss="0.038"/>
</default>
<default class="2XL430">
  <joint damping="0.0013" armature="0.0083" frictionloss="0.069"/>
</default>
<default class="2XC430">
  <joint damping="0.0028" armature="0.0044" frictionloss="0.06"/>
</default>
```
*Reference: Actuator default profiles [toddlerbot_2xm/toddlerbot_2xm.xml:14-32]().*

### Model Variant Matrix
- **`toddlerbot_2xm.xml` & `toddlerbot_2xc.xml`**: Standard motor-controlled configurations [toddlerbot_2xm/toddlerbot_2xm.xml:1-35](), [toddlerbot_2xc/toddlerbot_2xc.xml:1-35]().
- **`*_pos.xml`**: Position-servo variant inheriting range and force limits (`forcerange="-10 10"`) for direct kinematic trajectory tracking [toddlerbot_2xm/toddlerbot_2xm_pos.xml:1-8](), [toddlerbot_2xc/toddlerbot_2xc_pos.xml:1-8]().
- **`*_mjx.xml`**: Optimized for hardware-accelerated simulation in MuJoCo XLA (MJX), tuning contact dimensions (`condim="1"`), collision groups (`group="3"`), and solver iterations [toddlerbot_2xc/toddlerbot_2xc_mjx.xml:1-34]().

```mermaid
graph TD
    A["ToddlerBot Root Model"] --> B["toddlerbot_2xm.xml"]
    A --> C["toddlerbot_2xc.xml"]
    
    B --> D["toddlerbot_2xm_pos.xml"]
    B --> E["toddlerbot_2xm_mjx.xml"]
    
    C --> F["toddlerbot_2xc_pos.xml"]
    C --> G["toddlerbot_2xc_mjx.xml"]

    sub:ToddlerBotVariants["ToddlerBot Model Variant Hierarchy"]
    style sub:ToddlerBotVariants fill:none,stroke:none
```
*Figure 3: ToddlerBot variant derivation graph showing base, position, and MJX configurations.*

```mermaid
graph LR
    A["Servo Class Specification"] --> B["XC330"]
    A --> C["XC430"]
    A --> D["XM430-W350"]
    A --> E["XM430-W210"]
    A --> F["2XL430"]
    A --> G["2XC430"]
    
    B --> H["Joint Damping & Armature Properties"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H

    sub:DynamixelMapping["Dynamixel Servo Parameter Flow"]
    style sub:DynamixelMapping fill:none,stroke:none
```
*Figure 4: Code entity relationship mapping Dynamixel hardware classes to simulation joint parameters in ToddlerBot configurations [toddlerbot_2xm/toddlerbot_2xm.xml:14-32]().*

**Sources:**
- `toddlerbot_2xm/toddlerbot_2xm.xml` [toddlerbot_2xm/toddlerbot_2xm.xml:1-35]()
- `toddlerbot_2xm/toddlerbot_2xm_pos.xml` [toddlerbot_2xm/toddlerbot_2xm_pos.xml:1-34]()
- `toddlerbot_2xm/toddlerbot_2xm_mjx.xml` [toddlerbot_2xm/toddlerbot_2xm_mjx.xml:1-34]()
- `toddlerbot_2xc/toddlerbot_2xc.xml` [toddlerbot_2xc/toddlerbot_2xc.xml:1-35]()
- `toddlerbot_2xc/toddlerbot_2xc_pos.xml` [toddlerbot_2xc/toddlerbot_2xc_pos.xml:1-34]()
- `toddlerbot_2xc/toddlerbot_2xc_mjx.xml` [toddlerbot_2xc/toddlerbot_2xc_mjx.xml:1-34]()

---

# Page: MS-Human-700 Musculoskeletal Model

# MS-Human-700 Musculoskeletal Model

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
- [assets/ms_human_render_front.png](assets/ms_human_render_front.png)
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [build_registry.py](build_registry.py)
- [ms_human_700/ms_human_render_front.png](ms_human_700/ms_human_render_front.png)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)

</details>



## Purpose and Scope

The `ms_human_700` model is an advanced musculoskeletal human simulation model contributed by the LNS Group [CHANGELOG.md:28-31](). Designed for high-fidelity biomechanical simulation within MuJoCo, it incorporates detailed musculotendon dynamics, skeletal geometry, joint equality constraints, and specialized variants optimized for base mechanics, locomotion, and manipulation tasks [python/tests/test_closure.py:70-80](). 

This page documents the structural organization of `ms_human_700`, its modular asset breakdown (including geometry meshes, muscle definitions, path tendons, and equality relationships), its operational variants, and its integration with the MuJoCo Menagerie Python closure and testing pipelines [python/tests/test_closure.py:70-80]().

Sources:
- `CHANGELOG.md:28-31`
- `python/tests/test_closure.py:70-80`

---

## Modular Asset Organization

The `ms_human_700` model directory deviates from flat asset layouts by utilizing deeply nested configuration and mesh assets located under the `assets/` subdirectory [python/tests/test_closure.py:70-80](). The MJCF architecture modularizes the anatomical components into distinct XML sub-files included via standard MJCF `<include>` directives.

```
ms_human_700/
├── README.md
├── CHANGELOG.md
├── LICENSE
├── scene.xml
├── ms_human.xml
└── assets/
    ├── geometry/
    ├── muscles/
    ├── tendons/
    └── equalities/
```

### Component Breakdown
1. **Geometry (`assets/geometry/`)**: Defines collision and visual meshes representing skeletal segments, bones, and body envelopes.
2. **Muscles (`assets/muscles/`)**: Implements Hill-type or custom musculotendon actuator units mapped across skeletal attachment sites.
3. **Tendons (`assets/tendons/`)**: Specifies spatial and wrapping tendon paths that transmit forces across multiple joints.
4. **Equalities (`assets/equalities/`)**: Enforces kinematic couplings, tendon-tendon connections, and joint constraints.

### Natural-to-Code Architecture Mapping

The following diagram bridges the natural language concepts of the musculoskeletal architecture to the concrete file paths and code entities processed by MuJoCo's parser and the Menagerie closure engine [python/tests/test_closure.py:70-80]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        SkeletalGeometry["Skeletal Geometry & Meshes"]
        MuscleDynamics["Musculotendon Actuators"]
        TendonPaths["Spatial & Wrapping Tendons"]
        JointConstraints["Equality Constraints"]
    end

    subgraph Code_Entity_Space ["Code Entity Space (ms_human_700/)"]
        SceneXML["scene.xml"]
        RootXML["ms_human.xml"]
        GeomFolder["assets/geometry/"]
        MuscleFolder["assets/muscles/"]
        TendonFolder["assets/tendons/"]
        EqualityFolder["assets/equalities/"]
    end

    Natural_Language_Space --> Code_Entity_Space
    SkeletalGeometry -->|Loaded by| GeomFolder
    MuscleDynamics -->|Defined in| MuscleFolder
    TendonPaths -->|Routed via| TendonFolder
    JointConstraints -->|Enforced by| EqualityFolder
    
    GeomFolder --> RootXML
    MuscleFolder --> RootXML
    TendonFolder --> RootXML
    EqualityFolder --> RootXML
    RootXML -->|Included by| SceneXML
```

Sources:
- `CHANGELOG.md:28-31`
- `python/tests/test_closure.py:70-80`

---

## Model Variants and Scene Integration

`ms_human_700` provides multiple top-level entry points and scene variants to support diverse research workflows, including unconstrained base posture evaluation, locomotion tracking, and upper-limb or full-body manipulation tasks [python/tests/test_closure.py:70-80]().

| Variant Entry Point | Target Use Case | Description |
| :--- | :--- | :--- |
| `ms_human.xml` | Core Biomechanics | The isolated musculoskeletal model without environmental scaffolding. |
| `scene.xml` | General Simulation | Standard environment containing the musculoskeletal model, floor plane, lighting, and camera setups [README.md:80-82](). |
| Locomotion / Task Scenes | Dynamic Studies | Specialized wrapper scenes configured for gait tracking, balancing, or task-space manipulation. |

Sources:
- `README.md:80-82`
- `python/tests/test_closure.py:70-80`

---

## Python Closure and Validation Pipeline

Within the MuJoCo Menagerie ecosystem, `ms_human_700` serves as a primary test case for complex nested asset closures due to its hierarchical `<include>` structures located within the `assets/` tree [python/tests/test_closure.py:70-80]().

### Closure Resolution Workflow

The Python package's closure engine (`mujoco_menagerie._closure`) recursively parses XML include trees to build complete file dependency graphs. For `ms_human_700`, the validation pipeline ensures that all nested asset references resolve correctly without path traversal violations or missing dependencies [python/tests/test_closure.py:33-52]().

```mermaid
graph TD
    subgraph Python_Testing_Space ["Python Testing & Closure Space"]
        TestFunc["test_real_closure_compiles_in_isolation"]
        ClosureEngine["closure(src / entry, src)"]
        AssetsDict["assets_dict(files, src)"]
        Compiler["mujoco.MjModel.from_xml_path()"]
    end

    subgraph Target_Model ["Target Model Entity"]
        MsHumanEntry["ms_human_700/scene.xml"]
        NestedIncludes["Nested Includes under assets/"]
    end

    Target_Model -->|Parsed by| ClosureEngine
    MsHumanEntry --> ClosureEngine
    NestedIncludes --> ClosureEngine
    ClosureEngine -->|Generates File List| AssetsDict
    AssetsDict -->|Validates Basenames| TestFunc
    TestFunc -->|Compiles Spec| Compiler
    Compiler -->|Verifies nbody & mesh_vert| TestFunc
```

### Isolation and Compilation Test

The test suite verifies that `ms_human_700` compiles identically when copied to an isolated temporary directory, ensuring that relative asset paths remain valid across caching and distribution layers [python/tests/test_closure.py:81-96](). Specifically, the test asserts body count equality (`a.nbody == b.nbody`) and vertex array consistency (`np.testing.assert_array_equal(a.mesh_vert, b.mesh_vert)`) between the repository source and the isolated compilation target [python/tests/test_closure.py:91-92]().

Sources:
- `python/tests/test_closure.py:33-96`

---

# Page: Quadruped Robots

# Quadruped Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [google_barkour_v0/barkour_v0.xml](google_barkour_v0/barkour_v0.xml)
- [google_barkour_v0/scene_barkour.xml](google_barkour_v0/scene_barkour.xml)
- [google_barkour_vb/README.md](google_barkour_vb/README.md)
- [google_barkour_vb/assets/hfield.png](google_barkour_vb/assets/hfield.png)
- [google_barkour_vb/barkour_vb.png](google_barkour_vb/barkour_vb.png)
- [google_barkour_vb/barkour_vb.xml](google_barkour_vb/barkour_vb.xml)
- [google_barkour_vb/barkour_vb_mjx.xml](google_barkour_vb/barkour_vb_mjx.xml)
- [google_barkour_vb/scene.xml](google_barkour_vb/scene.xml)
- [google_barkour_vb/scene_hfield_mjx.xml](google_barkour_vb/scene_hfield_mjx.xml)
- [google_barkour_vb/scene_mjx.xml](google_barkour_vb/scene_mjx.xml)
- [google_robot/robot.xml](google_robot/robot.xml)
- [unitree_go2/CHANGELOG.md](unitree_go2/CHANGELOG.md)
- [unitree_go2/README.md](unitree_go2/README.md)
- [unitree_go2/go2.xml](unitree_go2/go2.xml)
- [unitree_go2/go2_mjx.png](unitree_go2/go2_mjx.png)
- [unitree_go2/go2_mjx.xml](unitree_go2/go2_mjx.xml)
- [unitree_go2/scene_mjx.xml](unitree_go2/scene_mjx.xml)

</details>



This page provides an overview of the quadruped robot models available in the MuJoCo Menagerie repository. These models represent four-legged robotic systems from various manufacturers, standardized for simulation in the MuJoCo physics engine and optimized for JAX-based acceleration via MJX. 

For detailed technical specifications, derivation pipelines, and scene configurations, refer to the child pages linked below.

---

## Overview of Quadruped Architecture and Conventions

Most quadruped models in the repository share a common kinematic and dynamic layout. They consist of a floating base (`freejoint`) representing the torso, connected to four limbs (Front Left, Front Right, Rear Left, Rear Right). Each limb typically features three degrees of freedom: hip abduction/adduction, hip flexion/extension, and knee flexion/extension.

**Diagram: Quadruped Kinematic Hierarchy and Code Entities**

```mermaid
graph TD
    subgraph "Root and Limb Hierarchy"
        base["base / torso (freejoint)"] --> FL_hip["FL_hip (body)"]
        base --> FR_hip["FR_hip (body)"]
        base --> RL_hip["RL_hip (body)"]
        base --> RR_hip["RR_hip (body)"]

        FL_hip --> FL_hip_joint["FL_hip_joint (abduction)"]
        FL_hip_joint --> FL_thigh["FL_thigh (body)"]
        FL_thigh --> FL_thigh_joint["FL_thigh_joint (hip)"]
        FL_thigh_joint --> FL_calf["FL_calf (body)"]
        FL_calf --> FL_calf_joint["FL_calf_joint (knee)"]
        FL_calf_joint --> FL_foot["FL (geom / site)"]
    end
```

Sources: [unitree_go2/go2.xml:64-104](), [google_barkour_vb/barkour_vb_mjx.xml:78-133]()

### Actuation, Sensors, and MJX Variants

Quadruped models use either general or position-controlled actuators configured with appropriate force ranges, damping, and armature [unitree_go2/go2.xml:9-10](), [google_barkour_vb/barkour_vb_mjx.xml:27-40](). Standard inertial measurement units (IMUs) are attached to the torso via `<site>` elements to provide orientation, gyro, and accelerometer feedback [unitree_go2/go2_mjx.xml:85](), [google_barkour_vb/barkour_vb_mjx.xml:89]().

To support fast reinforcement learning and hardware-in-the-loop simulation, many models provide dedicated MJX variants (`*_mjx.xml`) featuring simplified collision spheres, pyramidal friction cones, and adjusted solver parameters [unitree_go2/README.md:37-49](), [google_barkour_vb/README.md:22-30]().

---

## Child Pages

- ## 3.1 Unitree Go2
  The Unitree Go2 package provides models for the modern Go2 quadruped robot [unitree_go2/README.md:10-16](). It includes `go2.xml`, `scene.xml`, and the optimized `go2_mjx.xml` variant [unitree_go2/README.md:37-39](). For complete details on its URDF-to-MJCF conversion, foot contact parameter tuning, and MJX modifications, see [Unitree Go2](#3.1).

- ## 3.2 Google Barkour vB
  The Google Barkour vB package models the agile quadruped developed by Google, along with its earlier v0 variant [google_barkour_vb/README.md:1-12](), [google_barkour_v0/barkour_v0.xml:1-5](). It features detailed camera sensors, Vicon marker sites [google_barkour_vb/barkour_vb_mjx.xml:80-118](), and specialized terrain integration scenes like heightfields (`scene_hfield_mjx.xml`) [google_barkour_vb/scene_hfield_mjx.xml:1-18](). For details on its sensor suite and MJX integration, see [Google Barkour vB](#3.2).

- ## 3.3 ANYbotics ANYmal C
  The ANYbotics ANYmal models provide robust descriptions for the ANYmal B and C quadrupeds [anybotics_anymal_c/anymal_c_mjx.xml:1-10](). These industrial quadrupeds feature specialized position-controlled series elastic actuators and rugged collision meshes optimized for wheeled-legged or quadrupedal locomotion research. For details, see [ANYbotics ANYmal C](#3.3).

- ## 3.4 Boston Dynamics Spot and Unitree A1/Go1
  This section covers classic and commercial quadruped platforms, including the Boston Dynamics Spot model (with and without its manipulator arm attachment) as well as Unitree's earlier research platforms, the A1 and Go1 [unitree_a1/README.md](), [unitree_go1/README.md](). For kinematic trees, joint limits, and controller setups for these platforms, see [Boston Dynamics Spot and Unitree A1/Go1](#3.4).

Sources: [unitree_go2/README.md](), [google_barkour_vb/README.md](), [anybotics_anymal_c/anymal_c_mjx.xml]()

---

# Page: Unitree Go2

# Unitree Go2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unitree_go2/CHANGELOG.md](unitree_go2/CHANGELOG.md)
- [unitree_go2/README.md](unitree_go2/README.md)
- [unitree_go2/go2.xml](unitree_go2/go2.xml)
- [unitree_go2/go2_mjx.png](unitree_go2/go2_mjx.png)
- [unitree_go2/go2_mjx.xml](unitree_go2/go2_mjx.xml)
- [unitree_go2/scene_mjx.xml](unitree_go2/scene_mjx.xml)

</details>



## Purpose and Scope

This page provides comprehensive technical documentation for the Unitree Go2 quadruped robot model (`unitree_go2/go2.xml`) and its JAX-optimized MJX variant (`unitree_go2/go2_mjx.xml`) within the MuJoCo Menagerie repository. It covers kinematic structures, joint and actuator parameterizations, physical inertial properties, contact model specifications, and differences between the standard MuJoCo and MJX implementations.

Sources: [unitree_go2/README.md:1-57](), [unitree_go2/go2.xml:1-219](), [unitree_go2/go2_mjx.xml:1-253]()

---

## Overview and Derivation Pipeline

The Unitree Go2 model is derived from the official open-source URDF description provided in the Unitree ROS repository. The conversion pipeline adapts the mechanical design into a clean MuJoCo MJCF representation:

1. **Mesh Conversion**: Exported DAE meshes to OBJ format using Blender, setting the up axis to `+Z` and forward axis to `+Y` [unitree_go2/README.md:24-26]().
2. **MJCF Generation**: Processed meshes with `obj2mjcf` while retaining visual geometry flags [unitree_go2/README.md:27-29]().
3. **Structure Refinement**: Injected a `<freejoint/>` into the base body, extracted common properties into `<default>` classes, softened foot contacts to emulate rubber compliance, and increased `impratio` to mitigate slippage [unitree_go2/README.md:30-34]().
4. **Scene Composition**: Provided standard and MJX scene wrappers (`scene.xml`, `scene_mjx.xml`) featuring textured groundplanes, skyboxes, and lighting [unitree_go2/README.md:35]().

Sources: [unitree_go2/README.md:10-36](), [unitree_go2/CHANGELOG.md:1-15]()

---

## Model Architecture and Kinematic Structure

The Go2 features 12 actuated degrees of freedom (3 per leg) plus a 6-DoF floating base. The kinematic tree originates from the root `base` body and branches into four symmetric legs (`FL`, `FR`, `RL`, `RR`).

```mermaid
graph TD
    subgraph "Natural Space: Go2 Robot"
        Root["Floating Base"] --> IMU["IMU Sensor"]
        Root --> FrontLeft["Front Left Leg"]
        Root --> FrontRight["Front Right Leg"]
        Root --> RearLeft["Rear Left Leg"]
        Root --> RearRight["Rear Right Leg"]
    end

    subgraph "Code Entity Space: MJCF Tree"
        base["body name='base'"] --> imu["site name='imu'"]
        base --> FL_hip["body name='FL_hip'"]
        FL_hip --> FL_thigh["body name='FL_thigh'"]
        FL_thigh --> FL_calf["body name='FL_calf'"]
        FL_calf --> FL_foot["geom name='FL'"]
        FL_calf --> FL_site["site name='FL_foot'"]
    end

    Root --> base
    FrontLeft --> FL_hip

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [unitree_go2/go2.xml:63-140](), [unitree_go2/go2_mjx.xml:71-140]()

### Naming Conventions and Body Hierarchy

Each leg follows a strict naming pattern using prefixes (`FL`, `FR`, `RL`, `RR`) combined with link types (`hip`, `thigh`, `calf`) and joints (`_joint`).

Sources: [unitree_go2/go2.xml:77-184](), [unitree_go2/go2_mjx.xml:86-196]()

---

## Joint and Actuator Configurations

Joint limits, damping, armature, and control parameters are structured using MJCF `<default>` classes (`abduction`, `front_hip`, `back_hip`, `knee`).

| Joint Class | Axis | Position Range (rad) | Control Range (rad) | Damping | Armature |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `abduction` | `[1 0 0]` (`go2_mjx`) / `[1 0 0]` | `-1.0472` to `1.0472` | `-0.9472` to `0.9472` | `2.0` | `0.01` |
| `front_hip` | `[0 1 0]` | `-1.5708` to `3.4907` | `-1.4` to `2.5` (`go2.xml`) | `2.0` | `0.01` |
| `back_hip` | `[0 1 0]` | `-0.5236` to `4.5379` | `-0.4236` to `2.5` (`go2_mjx`) | `2.0` | `0.01` |
| `knee` | `[0 1 0]` | `-2.7227` to `-0.83776` | `-2.6227` to `-0.84776` | `2.0` | `0.01` |

In `go2.xml`, actuators are defined as standard motors:
```xml
<motor ctrlrange="-23.7 23.7"/>
<default class="knee">
  <motor ctrlrange="-45.43 45.43"/>
</default>
```
[unitree_go2/go2.xml:10-24]()

In `go2_mjx.xml`, actuators use general affine parameters for MJX performance:
```xml
<general forcerange="-24 24" biastype="affine" gainprm="50 0 0" biasprm="0 -50 -0.5"/>
```
[unitree_go2/go2_mjx.xml:12-28]()

Sources: [unitree_go2/go2.xml:6-37](), [unitree_go2/go2_mjx.xml:8-45](), [unitree_go2/CHANGELOG.md:5-7]()

---

## Physical Properties and Contact Modeling

### Inertial Properties
- **Base Mass**: `6.921 kg` with diagonal inertia `[0.107027, 0.0980771, 0.0244531]` [unitree_go2/go2.xml:65-66]()
- **Hip Mass**: `0.678 kg` per module [unitree_go2/go2.xml:78-79]()
- **Thigh Mass**: `1.152 kg` per module [unitree_go2/go2.xml:85-86]()
- **Calf Mass**: `0.241352 kg` per module [unitree_go2/go2.xml:92-93]()

### Contact Properties
Foot contacts are softened to mimic rubber elasticity and reduce high-frequency oscillations during locomotion:
- **Friction**: Primary `0.8`, torsional `0.02`, rolling `0.01` [unitree_go2/go2.xml:32-33]()
- **Contact Parameters (`solimp`)**: `0.015 1 0.022` (standard), `0.015 1 0.031` (MJX) [unitree_go2/go2.xml:32](), [unitree_go2/go2_mjx.xml:40]()
- **Condition Dimensions (`condim`)**: `6` for foot geoms [unitree_go2/go2.xml:32](), [unitree_go2/go2_mjx.xml:40]()

```mermaid
graph TD
    subgraph "Collision Geometry Mapping"
        std_geom["go2.xml geom type=box/cylinder"] -->|"Simplified for GPU pipeline"| mjx_geom["go2_mjx.xml geom type=sphere"]
        std_foot["Foot geom size=0.022"] -->|"Radius adjusted"| mjx_foot["Foot geom size=0.0175"]
    end

    subgraph "Code Entity Space: Collision classes"
        class_col["class='collision' group=3"] --> class_foot["class='foot' priority=1"]
    end

    mjx_geom --> class_col
```

Sources: [unitree_go2/README.md:37-50](), [unitree_go2/go2.xml:29-35](), [unitree_go2/go2_mjx.xml:37-43]()

---

## Model Variants: Standard vs MJX

The repository provides two main model variants optimized for different simulation backends:

1. **Standard Model (`go2.xml`)**: Designed for CPU-based MuJoCo execution. Features elliptic friction cones, geometric primitives (boxes and cylinders for collision), and nonzero joint `frictionloss="0.2"` [unitree_go2/go2.xml:4-9,73-75]().
2. **MJX Model (`go2_mjx.xml`)**: Designed for GPU-accelerated JAX execution via MJX. Key modifications include:
   - Pyramidal friction cones (`cone="pyramidal"`) [unitree_go2/go2_mjx.xml:4]()
   - Removal of joint `frictionloss` [unitree_go2/README.md:42]()
   - Reduction of solver iterations (`iterations="1"`, `ls_iterations="5"`) [unitree_go2/go2_mjx.xml:4]()
   - Pure sphere-based collision primitives placed at critical articulation points [unitree_go2/README.md:43-45]()

Sources: [unitree_go2/README.md:37-50](), [unitree_go2/go2.xml:1-219](), [unitree_go2/go2_mjx.xml:1-253]()

---

## Sensors and State Observation

The model includes sensor definitions for state estimation and reinforcement learning policies, located primarily within the MJX specification:

- **Proprioception**: Joint position (`*_pos`) and velocity (`*_vel`) sensors for all 12 joints.
- **IMU Sensors**: Base gyroscope (`gyro`), accelerometer (`accelerometer`), and orientation quaternion (`orientation`) attached to the `imu` site [unitree_go2/go2_mjx.xml:85]() (`pos="-0.02557 0 0.04232"`).
- **Global State**: Global position, linear velocity, and angular velocity sensors for tracking base movement.

Sources: [unitree_go2/go2_mjx.xml:212-252]()

---

# Page: Google Barkour vB

# Google Barkour vB

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [google_barkour_v0/LICENSE](google_barkour_v0/LICENSE)
- [google_barkour_v0/README.md](google_barkour_v0/README.md)
- [google_barkour_v0/assets/30degree_aframe__1default.stl](google_barkour_v0/assets/30degree_aframe__1default.stl)
- [google_barkour_v0/assets/abduction.stl](google_barkour_v0/assets/abduction.stl)
- [google_barkour_v0/assets/aframe_side__1default.stl](google_barkour_v0/assets/aframe_side__1default.stl)
- [google_barkour_v0/assets/aframe_side__2default.stl](google_barkour_v0/assets/aframe_side__2default.stl)
- [google_barkour_v0/assets/body.stl](google_barkour_v0/assets/body.stl)
- [google_barkour_v0/assets/broadjump_texture.png](google_barkour_v0/assets/broadjump_texture.png)
- [google_barkour_v0/assets/cone1__1default.stl](google_barkour_v0/assets/cone1__1default.stl)
- [google_barkour_v0/barkour_v0.xml](google_barkour_v0/barkour_v0.xml)
- [google_barkour_v0/barkour_v0_mjx.xml](google_barkour_v0/barkour_v0_mjx.xml)
- [google_barkour_v0/scene_barkour.xml](google_barkour_v0/scene_barkour.xml)
- [google_barkour_v0/scene_mjx.xml](google_barkour_v0/scene_mjx.xml)
- [google_barkour_vb/README.md](google_barkour_vb/README.md)
- [google_barkour_vb/assets/hfield.png](google_barkour_vb/assets/hfield.png)
- [google_barkour_vb/barkour_vb.png](google_barkour_vb/barkour_vb.png)
- [google_barkour_vb/barkour_vb.xml](google_barkour_vb/barkour_vb.xml)
- [google_barkour_vb/barkour_vb_mjx.xml](google_barkour_vb/barkour_vb_mjx.xml)
- [google_barkour_vb/scene.xml](google_barkour_vb/scene.xml)
- [google_barkour_vb/scene_hfield_mjx.xml](google_barkour_vb/scene_hfield_mjx.xml)
- [google_barkour_vb/scene_mjx.xml](google_barkour_vb/scene_mjx.xml)
- [google_robot/robot.xml](google_robot/robot.xml)

</details>



## Overview

This document provides detailed information about the Google Barkour vB quadruped robot model implemented in MuJoCo XML format (MJCF). The Barkour vB is a quadruped robot developed by Google for research in agile locomotion, designed to benchmark animal-level agility capabilities. This model is part of the MuJoCo Menagerie collection and requires MuJoCo 3.0.0 or later.

For information about the earlier version of this robot, see the Google Barkour v0 documentation.

Sources: [google_barkour_vb/README.md:1-8]()

## Model Structure

The Barkour vB model consists of a central torso with four articulated legs. Each leg has three joints (abduction, hip, and knee), giving the robot a total of 12 actuated degrees of freedom plus 6 degrees of freedom for the floating base (`freejoint`).

### Robot Architecture

```mermaid
graph TD
    subgraph "Robot_Structure"
        torso["torso (freejoint)"]
        torso --> leg_fl["leg_front_left"]
        torso --> leg_fr["leg_front_right"]
        torso --> leg_hl["leg_hind_left"]
        torso --> leg_hr["leg_hind_right"]
        
        %% Front Left Leg
        leg_fl --> joint_afl["abduction_front_left"]
        joint_afl --> upper_leg_fl["upper_leg_front_left"]
        upper_leg_fl --> joint_hfl["hip_front_left"]
        joint_hfl --> lower_leg_fl["lower_leg_front_left"]
        lower_leg_fl --> joint_kfl["knee_front_left"]
        
        %% Front Right Leg
        leg_fr --> joint_afr["abduction_front_right"]
        joint_afr --> upper_leg_fr["upper_leg_front_right"]
        upper_leg_fr --> joint_hfr["hip_front_right"]
        joint_hfr --> lower_leg_fr["lower_leg_front_right"]
        lower_leg_fr --> joint_kfr["knee_front_right"]
        
        %% Hind Left Leg
        leg_hl --> joint_ahl["abduction_hind_left"]
        joint_ahl --> upper_leg_hl["upper_leg_hind_left"]
        upper_leg_hl --> joint_hhl["hip_hind_left"]
        joint_hhl --> lower_leg_hl["lower_leg_hind_left"]
        lower_leg_hl --> joint_khl["knee_hind_left"]
        
        %% Hind Right Leg
        leg_hr --> joint_ahr["abduction_hind_right"]
        joint_ahr --> upper_leg_hr["upper_leg_hind_right"]
        upper_leg_hr --> joint_hhr["hip_hind_right"]
        joint_hhr --> lower_leg_hr["lower_leg_hind_right"]
        lower_leg_hr --> joint_khr["knee_hind_right"]
    end
```

Sources: [google_barkour_vb/barkour_vb.xml:66-128](), [google_barkour_vb/barkour_vb_mjx.xml:77-133]()

### Inertial Properties

The robot model's key inertial properties defined in the XML:

| Component | Mass (kg) | Diagonal Inertia |
|-----------|-----------|------------------|
| Torso | 6.04352 | diag(0.144664, 0.12027, 0.0511405) |
| Abduction links | 0.787 | diag(0.00143831, 0.00117023, 0.00100011) |
| Upper leg | 1.155 | diag(0.00562022, 0.00519471, 0.0012633) |
| Lower leg | 0.171238 | diag(0.00137406, 0.00135746, 3.05521e-05) |

Sources: [google_barkour_vb/barkour_vb_mjx.xml:81-82](), [google_barkour_vb/barkour_vb_mjx.xml:120-121](), [google_barkour_vb/barkour_vb_mjx.xml:125-126](), [google_barkour_vb/barkour_vb_mjx.xml:131-132]()

## Joint Configuration and Actuation

### Joint Properties

The robot has three types of joints per leg, each with specific configuration limits:

```mermaid
graph LR
    subgraph "Joint_Configuration"
        abduction["Abduction Joints"]
        hip["Hip Joints"]
        knee["Knee Joints"]
        
        abduction --"range: -1.0472 to 1.0472 rad"--> limits1["±60°"]
        hip --"range: -1.54706 to 3.02902 rad"--> limits2["-88.7° to 173.6°"]
        knee --"range: 0 to 2.44346 rad"--> limits3["0° to 140°"]
    end
```

Common joint defaults in `barkour_vb.xml`:
- Damping: `0.024`
- Frictionloss: `0.13` (removed in MJX variant)
- Armature: `0.011`

Sources: [google_barkour_vb/barkour_vb.xml:14-28](), [google_barkour_vb/barkour_vb_mjx.xml:26-40]()

### Actuator Configuration

Each joint is controlled via a general actuator configured with an affine bias:

| Joint Type | Force Range | Control Range | Gain (kp) | Bias Parameters |
|------------|-------------|---------------|-----------|-----------------|
| Abduction | -18 to 18 N | -0.9472 to 0.9472 rad | 50 | 0, -50, -0.5 |
| Hip | -18 to 18 N | -1.44706 to 2.92902 rad | 50 | 0, -50, -0.5 |
| Knee | -18 to 18 N | 0.1 to 2.34346 rad | 50 | 0, -50, -0.5 |

Sources: [google_barkour_vb/barkour_vb_mjx.xml:26-40]()

## Sensors and Perception

The model includes simulation sites and cameras for telemetry and perception:

```mermaid
graph TD
    torso["torso"]
    imu["imu_frame"]
    cameras["Cameras"]
    joint_sensors["Joint Sensors"]
    vicon["Vicon Markers"]
    
    torso --> imu
    torso --> cameras
    torso --> joint_sensors
    torso --> vicon
    
    cameras --> realsense["realsense/depth & rgb"]
    cameras --> oak_cam["oak/rgb"]
    
    vicon --> vicon_sites["vicon_0 to vicon_9"]
```

Sources: [google_barkour_vb/barkour_vb_mjx.xml:89-118]()

## Visual Components and Geometry

The model utilizes detailed STL meshes for rendering and collision detection:

```mermaid
graph TD
    subgraph "Visual_Components"
        torso_visual["Torso Meshes"]
        leg_visual["Leg Meshes"]
        
        torso_visual --> neck["neck"]
        torso_visual --> camera_cover["camera_cover"]
        torso_visual --> handle["handle"]
        torso_visual --> realsense["intel_realsense_depth_camera_d435"]
        torso_visual --> markers["vicon_markers"]
        
        leg_visual --> abduction["abduction"]
        leg_visual --> upper_leg["upper_leg"]
        leg_visual --> lower_leg["lower_leg"]
        leg_visual --> foot["foot"]
    end
```

The foot contact points use sphere geometry with defined friction and solimp properties:
- Radius: `0.0175`
- Friction: `[0.8, 0.02, 0.01]`
- Solimp: `[0.015, 1, 0.031]`

Sources: [google_barkour_vb/barkour_vb_mjx.xml:13-17](), [google_barkour_vb/barkour_vb_mjx.xml:63-75]()

## MJX Compatibility

The model includes an MJX-optimized version (`barkour_vb_mjx.xml`) with the following adjustments:
1. Solver `iterations` set to `1` and `ls_iterations` set to `5` for performance.
2. Euler damping disabled via `<flag eulerdamp="disable"/>`.
3. `frictionloss` omitted from joint defaults.
4. Collision geometries restricted to feet against the floor (`contype="0" conaffinity="1"` for collision class).

Sources: [google_barkour_vb/README.md:22-30](), [google_barkour_vb/barkour_vb_mjx.xml:4-17]()

## Scene Configurations

Three primary scene descriptions are provided:

1. **Standard Scene (`scene.xml`)**: Flat ground plane, default camera, home keyframe.
2. **MJX Flat Scene (`scene_mjx.xml`)**: Includes `barkour_vb_mjx.xml` for accelerated simulation.
3. **Heightfield Scene (`scene_hfield_mjx.xml`)**: Uses an elevation heightfield asset (`assets/hfield.png`) for rough terrain testing.

```mermaid
graph TD
    subgraph "Scene_Configurations"
        model["barkour_vb_mjx.xml"]
        
        model --> scene1["scene.xml"]
        model --> scene2["scene_mjx.xml"]
        model --> scene3["scene_hfield_mjx.xml"]
        
        scene1 --> floor1["flat plane geom"]
        scene2 --> floor2["flat plane geom"]
        scene3 --> hfield["hfield geom (assets/hfield.png)"]
    end
```

Sources: [google_barkour_vb/scene.xml:1-29](), [google_barkour_vb/scene_mjx.xml:1-27](), [google_barkour_vb/scene_hfield_mjx.xml:1-30]()

## File Structure

| File | Description |
|------|-------------|
| `barkour_vb.xml` | Primary model definition file |
| `barkour_vb_mjx.xml` | MJX-optimized version of the model |
| `scene.xml` | Standard simulation scene with flat ground |
| `scene_mjx.xml` | MJX-optimized scene with flat ground |
| `scene_hfield_mjx.xml` | MJX heightfield terrain scene |
| `assets/*.stl` | Mesh files for robot geometry |
| `assets/hfield.png` | Heightfield texture map |
| `barkour_vb.png` | Reference render image |

Sources: [google_barkour_vb/README.md:18-25](), [google_barkour_vb/scene_hfield_mjx.xml:1-18]()

## Key Differences from Barkour v0

1. **Structure and Inertia**: vB features refined mass distribution and updated STL geometries.
2. **Joint Limits**: Revised joint ranges and actuation defaults.
3. **Sensors**: Expanded onboard sensor configuration including specialized Vicon marker layouts.

Sources: [google_barkour_v0/barkour_v0.xml:1-41](), [google_barkour_vb/barkour_vb.xml:1-49]()

## References

- Paper: *Barkour: Benchmarking Animal-level Agility with Quadruped Robots* (arXiv:2305.14654)
- License: Apache-2.0

Sources: [google_barkour_vb/README.md:31-48]()

---

# Page: ANYbotics ANYmal C

# ANYbotics ANYmal C

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [agility_cassie/README.md](agility_cassie/README.md)
- [agility_cassie/cassie.xml](agility_cassie/cassie.xml)
- [anybotics_anymal_b/README.md](anybotics_anymal_b/README.md)
- [anybotics_anymal_b/anymal_b.xml](anybotics_anymal_b/anymal_b.xml)
- [anybotics_anymal_c/README.md](anybotics_anymal_c/README.md)
- [anybotics_anymal_c/anymal_c.xml](anybotics_anymal_c/anymal_c.xml)
- [anybotics_anymal_c/anymal_c_mjx.xml](anybotics_anymal_c/anymal_c_mjx.xml)
- [anybotics_anymal_c/scene_mjx.xml](anybotics_anymal_c/scene_mjx.xml)
- [apptronik_apollo/scene.xml](apptronik_apollo/scene.xml)
- [berkeley_humanoid/scene.xml](berkeley_humanoid/scene.xml)
- [bitcraze_crazyflie_2/scene.xml](bitcraze_crazyflie_2/scene.xml)
- [franka_emika_panda/README.md](franka_emika_panda/README.md)
- [franka_emika_panda/hand.xml](franka_emika_panda/hand.xml)
- [franka_emika_panda/panda.xml](franka_emika_panda/panda.xml)
- [franka_emika_panda/panda_nohand.xml](franka_emika_panda/panda_nohand.xml)
- [robotiq_2f85/2f85.xml](robotiq_2f85/2f85.xml)
- [robotiq_2f85/README.md](robotiq_2f85/README.md)
- [robotiq_2f85/scene.xml](robotiq_2f85/scene.xml)
- [shadow_hand/README.md](shadow_hand/README.md)
- [shadow_hand/left_hand.xml](shadow_hand/left_hand.xml)
- [shadow_hand/right_hand.xml](shadow_hand/right_hand.xml)
- [shadow_hand/shadow_hand.png](shadow_hand/shadow_hand.png)
- [unitree_a1/README.md](unitree_a1/README.md)
- [unitree_a1/a1.xml](unitree_a1/a1.xml)
- [unitree_go1/README.md](unitree_go1/README.md)
- [universal_robots_ur5e/README.md](universal_robots_ur5e/README.md)

</details>



## 1. Overview

This document provides technical details about the ANYbotics ANYmal B and C quadruped robot model implementations in the MuJoCo Menagerie repository. The ANYmal C is a versatile, all-terrain quadruped robot developed by ANYbotics for industrial inspection, research, and other applications requiring robust mobility.

This documentation covers the model structure, joint configuration, actuation system, and implementation details for both standard MuJoCo and MJX-compatible versions.

Sources: [anybotics_anymal_c/README.md:6-11]()

## 2. Model Origin and Derivation

The ANYmal C model in the MuJoCo Menagerie is derived from the publicly available URDF description by ANYbotics (`anymal_c_simple_description`). The conversion process involved several steps:

1. Converting mesh files from DAE to OBJ format using Blender [anybotics_anymal_c/README.md:29-31]().
2. Processing OBJ files with `obj2mjcf` [anybotics_anymal_c/README.md:32]().
3. Adding `<mujoco> <compiler discardvisual="false"/> </mujoco>` to the URDF to preserve visual geometries [anybotics_anymal_c/README.md:33-35]().
4. Loading the URDF into MuJoCo and saving the corresponding MJCF [anybotics_anymal_c/README.md:36]().
5. Adding a `<freejoint/>` to the base and a tracking light [anybotics_anymal_c/README.md:37]().
6. Structuring common properties into the `<default>` section [anybotics_anymal_c/README.md:38]().
7. Adding `<exclude>` clauses to prevent collisions between the base and thighs [anybotics_anymal_c/README.md:39]().
8. Configuring position-controlled actuators corresponding to motor specifications [anybotics_anymal_c/README.md:40-41]().
9. Adding joint damping, friction loss, and softened foot contacts to simulate rubber [anybotics_anymal_c/README.md:42-44]().
10. Creating `scene.xml` containing the robot, textured groundplane, skybox, and haze [anybotics_anymal_c/README.md:45]().

Sources: [anybotics_anymal_c/README.md:22-46]()

## 3. Physical Structure

### 3.1 Robot Body Components

The ANYmal C model consists of a main body (`base`) and four identical legs (LF, RF, LH, RH). Each leg is composed of three segments:
- Hip segment (`HIP`)
- Thigh segment (`THIGH`)
- Shank segment (`SHANK`) with a spherical foot

The model includes detailed visual meshes for all components, with a total of 12 actuated degrees of freedom.

```mermaid
graph TD
    subgraph "ANYmal C Physical Structure"
        Base["base (Freejoint 6 DoF)"] --> LF["LF_HIP"]
        Base --> RF["RF_HIP"]
        Base --> LH["LH_HIP"]
        Base --> RH["RH_HIP"]
        
        LF --> LF_THIGH["LF_THIGH"]
        LF_THIGH --> LF_SHANK["LF_SHANK"] --> LF_Foot["foot (geom)"]
        
        RF --> RF_THIGH["RF_THIGH"]
        RF_THIGH --> RF_SHANK["RF_SHANK"] --> RF_Foot["foot (geom)"]
        
        LH --> LH_THIGH["LH_THIGH"]
        LH_THIGH --> LH_SHANK["LH_SHANK"] --> LH_Foot["foot (geom)"]
        
        RH --> RH_THIGH["RH_THIGH"]
        RH_THIGH --> RH_SHANK["RH_SHANK"] --> RH_Foot["foot (geom)"]
    end
```

Sources: [anybotics_anymal_c/anymal_c_mjx.xml:103-214]()

### 3.2 Joint Configuration

Each leg has three joints, providing a total of 12 actuated degrees of freedom:

| Leg | Joint Name | Description | Axis | Range (radians) |
|-----|------------|-------------|------|----------------|
| LF (Left Front) | `LF_HAA` | Hip Abduction/Adduction | [1,0,0] | -0.72 to 0.49 [anybotics_anymal_c/anymal_c_mjx.xml:126]() |
| LF (Left Front) | `LF_HFE` | Hip Flexion/Extension | [1,0,0] | -9.42478 to 9.42478 [anybotics_anymal_c/anymal_c_mjx.xml:133]() |
| LF (Left Front) | `LF_KFE` | Knee Flexion/Extension | [1,0,0] | -9.42478 to 9.42478 [anybotics_anymal_c/anymal_c_mjx.xml:139]() |
| RF (Right Front) | `RF_HAA` | Hip Abduction/Adduction | [1,0,0] | -0.49 to 0.72 |
| RF (Right Front) | `RF_HFE` | Hip Flexion/Extension | [1,0,0] | -9.42478 to 9.42478 |
| RF (Right Front) | `RF_KFE` | Knee Flexion/Extension | [1,0,0] | -9.42478 to 9.42478 |
| LH (Left Hind) | `LH_HAA` | Hip Abduction/Adduction | [1,0,0] | -0.72 to 0.49 |
| LH (Left Hind) | `LH_HFE` | Hip Flexion/Extension | [1,0,0] | -9.42478 to 9.42478 |
| LH (Left Hind) | `LH_KFE` | Knee Flexion/Extension | [1,0,0] | -9.42478 to 9.42478 |
| RH (Right Hind) | `RH_HAA` | Hip Abduction/Adduction | [1,0,0] | -0.49 to 0.72 |
| RH (Right Hind) | `RH_HFE` | Hip Flexion/Extension | [1,0,0] | -9.42478 to 9.42478 |
| RH (Right Hind) | `RH_KFE` | Knee Flexion/Extension | [1,0,0] | -9.42478 to 9.42478 |

Additionally, the base has a `<freejoint/>`, allowing it to move freely in space [anybotics_anymal_c/anymal_c_mjx.xml:106]().

Sources: [anybotics_anymal_c/anymal_c_mjx.xml:103-214]()

## 4. MJCF Implementation Details

### 4.1 Model Structure

The MJCF model is organized into compiler, option, default, asset, and worldbody blocks:

```mermaid
graph TD
    subgraph "Code Entity Space: anybotics_anymal_c/anymal_c_mjx.xml"
        mujoco["mujoco"] --> compiler["compiler"]
        mujoco --> option["option"]
        mujoco --> default["default"]
        mujoco --> asset["asset"]
        mujoco --> worldbody["worldbody"]
        
        default --> anymal_c_class["class='anymal_c'"]
        anymal_c_class --> visual["class='visual'"]
        anymal_c_class --> collision["class='collision'"]
        collision --> foot["class='foot'"]
        anymal_c_class --> affine["class='affine'"]
        
        worldbody --> base_body["body name='base'"]
        base_body --> freejoint["freejoint"]
        base_body --> lf_hip["body name='LF_HIP'"]
        lf_hip --> lf_thigh["body name='LF_THIGH'"]
        lf_thigh --> lf_shank["body name='LF_SHANK'"]
    end
```

Sources: [anybotics_anymal_c/anymal_c_mjx.xml:1-253]()

### 4.2 Default Properties

The model uses a hierarchical default class structure (`class="anymal_c"`) to organize common properties:
- `visual`: Renders meshes without collision (`contype="0" conaffinity="0" group="2"`) [anybotics_anymal_c/anymal_c_mjx.xml:12-13]()
- `collision`: Uses capsule primitives (`group="3" type="capsule"`) [anybotics_anymal_c/anymal_c_mjx.xml:18-19]()
- `foot`: Defines specialized sphere contact properties (`size="0.03"`) [anybotics_anymal_c/anymal_c_mjx.xml:20-23]()
- `affine`: Sets actuator defaults (`kp="100" ctrlrange="-6.28 6.28" forcerange="-80 80"`) [anybotics_anymal_c/anymal_c_mjx.xml:25-27]()

Sources: [anybotics_anymal_c/anymal_c_mjx.xml:8-28]()

## 5. Actuation System

The actuators are configured as position-controlled units with a position gain (`kp`) of 100, control range of $\pm 6.28$ rad, and force limits of $\pm 80$ N·m [anybotics_anymal_c/anymal_c_mjx.xml:25-27]().

```mermaid
graph LR
    subgraph "Actuation and Control Mapping"
        Ctrl["ctrl input"] --> Actuator["position actuator (class='affine')"]
        Actuator --> Joint["joint (HAA, HFE, KFE)"]
        Joint --> Physics["MuJoCo Physics Engine"]
    end
```

Sources: [anybotics_anymal_c/anymal_c_mjx.xml:25-27](), [anybotics_anymal_c/anymal_c_mjx.xml:233-246]()

## 6. Contact Properties

### 6.1 Foot Contact Configuration

The foot geoms utilize custom contact parameters to emulate rubber compliance and prevent excessive sliding:
```xml
<geom type="sphere" size="0.03" pos="0 0 0.02325" priority="1" solimp="0.015 1 0.031" solref="0.02 1" condim="3" friction="0.8 0.02 0.01"/>
```
[anybotics_anymal_c/anymal_c_mjx.xml:20-23]()

Sources: [anybotics_anymal_c/anymal_c_mjx.xml:20-23]()

## 7. MJX-Compatible Version (`anymal_c_mjx.xml` & `scene_mjx.xml`)

The repository provides specialized MJX configurations optimized for JAX-based hardware acceleration:
- Solver parameters modified to use `solver="Newton"`, `iterations="1"`, and `ls_iterations="4"` [anybotics_anymal_c/anymal_c_mjx.xml:4]()
- Friction cone changed from elliptic to pyramidal [anybotics_anymal_c/anymal_c_mjx.xml:4]()
- Friction loss removed [anybotics_anymal_c/README.md:52]()
- Contact dimensionality reduced to `condim="3"`, disabling all non-foot contacts and pairwise foot contacts [anybotics_anymal_c/README.md:55-56]()
- Euler damping disabled via `<flag eulerdamp="disable"/>` [anybotics_anymal_c/anymal_c_mjx.xml:5]()

Sources: [anybotics_anymal_c/README.md:47-59](), [anybotics_anymal_c/anymal_c_mjx.xml:1-6]()

## 8. Usage

To load the ANYmal C model in Python, load the scene configuration rather than the standalone robot file:

```python
import mujoco

model = mujoco.MjModel.from_xml_path('anybotics_anymal_c/scene_mjx.xml')
data = mujoco.MjData(model)
```
[anybotics_anymal_c/README.md:60]()

Sources: [anybotics_anymal_c/README.md:60]()

## 9. License

The ANYmal C model is released under the BSD-3-Clause License.

Sources: [anybotics_anymal_c/README.md:62-64]()

---

# Page: Boston Dynamics Spot and Unitree A1/Go1

# Boston Dynamics Spot and Unitree A1/Go1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agility_cassie/cassie.xml](agility_cassie/cassie.xml)
- [anybotics_anymal_b/anymal_b.xml](anybotics_anymal_b/anymal_b.xml)
- [anybotics_anymal_c/anymal_c.xml](anybotics_anymal_c/anymal_c.xml)
- [boston_dynamics_spot/CHANGELOG.md](boston_dynamics_spot/CHANGELOG.md)
- [boston_dynamics_spot/README.md](boston_dynamics_spot/README.md)
- [boston_dynamics_spot/scene.xml](boston_dynamics_spot/scene.xml)
- [boston_dynamics_spot/scene_arm.xml](boston_dynamics_spot/scene_arm.xml)
- [boston_dynamics_spot/spot.xml](boston_dynamics_spot/spot.xml)
- [boston_dynamics_spot/spot_arm.xml](boston_dynamics_spot/spot_arm.xml)
- [franka_emika_panda/hand.xml](franka_emika_panda/hand.xml)
- [franka_emika_panda/panda.xml](franka_emika_panda/panda.xml)
- [franka_emika_panda/panda_nohand.xml](franka_emika_panda/panda_nohand.xml)
- [robotiq_2f85/2f85.xml](robotiq_2f85/2f85.xml)
- [robotiq_2f85/scene.xml](robotiq_2f85/scene.xml)
- [robotis_op3/op3.xml](robotis_op3/op3.xml)
- [shadow_hand/left_hand.xml](shadow_hand/left_hand.xml)
- [shadow_hand/right_hand.xml](shadow_hand/right_hand.xml)
- [shadow_hand/shadow_hand.png](shadow_hand/shadow_hand.png)
- [unitree_a1/a1.xml](unitree_a1/a1.xml)
- [unitree_go1/go1.png](unitree_go1/go1.png)
- [unitree_go1/go1.xml](unitree_go1/go1.xml)

</details>



## Purpose and Scope

This page provides full technical documentation for the quadruped robot models included in the MuJoCo Menagerie repository: the Boston Dynamics Spot (both base and arm configurations) and the Unitree Go1 (and structurally similar Unitree A1). It details their kinematic trees, MJCF compilation choices, actuator configurations, contact parameters, and structural organization derived from original URDF sources.

---

## 1. Boston Dynamics Spot (Base and Arm Models)

The Boston Dynamics Spot models (`spot.xml` and `spot_arm.xml`) are derived from the official open-source ROS 2 package (`spot_ros2`) released by the BD AI Institute [boston_dynamics_spot/README.md:1-15](). The conversion pipeline involves processing `.obj` meshes using `obj2mjcf`, preserving visual geometries, introducing a free floating base joint (`<freejoint/>`), and manually refactoring joint defaults and collision exclusions [boston_dynamics_spot/README.md:21-37]().

### Kinematic Structure and Actuation

The base model defines a total mass of `32.86 kg` on the main trunk body (`body`), which houses a free joint and an inertial tensor centered near its geometric centroid [boston_dynamics_spot/spot.xml:57-61](). Each of the four legs (`fl`, `fr`, `hl`, `hr`) consists of:
- An **hip abduction/adduction** joint (`_hx`) operating along the x-axis with a range of `[-0.785, 0.785]` radians [boston_dynamics_spot/spot.xml:66]().
- A **hip flexion/extension** joint (`_hy`) along the y-axis [boston_dynamics_spot/spot.xml:70]().
- A **knee flexion/extension** joint (`_kn`) along the y-axis with physical joint stops [boston_dynamics_spot/spot.xml:77]().

The `spot_arm.xml` variant appends a multi-link manipulator chain onto the front of the trunk. It categorizes joints into dedicated classes with specific heuristic PD gains and armature properties within the `<default>` block:
- **Base/Shoulder Actuators**: Configured with `kp="500"`, `kv="40"`, and `forcerange="-1000 1000"` [boston_dynamics_spot/spot_arm.xml:73]().
- **Arm Joints**: Grouped under `class="arm"` with `kp="100"`, `kv="10"`, `forcerange="-90 90"`, and joint `armature="0.01"` [boston_dynamics_spot/spot_arm.xml:74-76]().
- **Wrist Joints**: Configured under `class="wrist"` with `kp="40"`, `kv="4"`, and `forcerange="-30 30"` [boston_dynamics_spot/spot_arm.xml:77-79]().
- **Gripper Joints**: Configured under `class="gripper"` with `kp="40"`, `kv="4"`, `forcerange="-30 30"`, and `armature="0.005"` [boston_dynamics_spot/spot_arm.xml:80-83]().

### Contact Physics and Solver Options

Both Spot models use the `implicitfast` integrator with elliptic friction cones (`cone="elliptic"`, `impratio="100"`) [boston_dynamics_spot/spot.xml:4](). Foot contacts are modeled via spherical geoms (`type="sphere"`, `size="0.036"`) located at the lower leg extremities (`FL`, `FR`, `HL`, `HR`), configured with high priority (`priority="1"`), 6-dimensional contact constraints (`condim="6"`), and anisotropic friction parameters (`friction="0.8 0.02 0.01"`) [boston_dynamics_spot/spot.xml:48-51]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["SpotFloatingBase"]
    B["SpotLegChain"]
    C["SpotManipulatorArm"]
  end
  subgraph "CodeEntitySpace"
    D["boston_dynamics_spot/spot.xml"] --> E["body[name='body']"]
    E --> F["freejoint[name='freejoint']"]
    E --> G["body[name='fl_hip']"]
    G --> H["body[name='fl_uleg']"]
    H --> I["body[name='fl_lleg']"]
    I --> J["geom[name='FL']"]
    K["boston_dynamics_spot/spot_arm.xml"] --> L["default[class='arm']"]
  end
  A --> E
  B --> G
  C --> L
```
*Figure 1: Mapping between conceptual Spot robot components and underlying MJCF code structures.*

Sources: `boston_dynamics_spot/README.md:1-41`, `boston_dynamics_spot/spot.xml:1-135`, `boston_dynamics_spot/spot_arm.xml:1-96`

---

## 2. Unitree A1 and Go1 Quadrupeds

The Unitree Go1 model (`go1.xml`) and its structural predecessor A1 (`a1.xml`) implement quadrupedal locomotion dynamics optimized for high-frequency control and reinforcement learning environments. 

### Joint Hierarchy and Control Layout

The Go1 chassis (`trunk`) weighs `5.204 kg` and incorporates an inertial tensor defined via full diagonal inertia parameters [unitree_go1/go1.xml:79-83](). An internal IMU site (`<site name="imu"/>`) is situated at the origin of the trunk body to facilitate state estimation pipelines [unitree_go1/go1.xml:94]().

Each leg uses a 3-DoF configuration categorized into three distinct default classes:
- **Abduction**: Controlled by `class="abduction"` with an x-axis joint range of `[-0.863, 0.863]` rad, damping of `1`, and position control gains [unitree_go1/go1.xml:11-14]().
- **Hip (Thigh)**: Controlled by `class="hip"` with a y-axis joint range of `[-0.686, 4.501]` rad [unitree_go1/go1.xml:15-18]().
- **Knee (Calf)**: Controlled by `class="knee"` with a y-axis joint range of `[-2.818, -0.888]` rad, tighter force limits (`forcerange="-35.55 35.55"`), and motor parameter defaults [unitree_go1/go1.xml:19-22]().

### Collision Primitives and Foot Contacts

To ensure rapid evaluation times without mesh-mesh intersection overhead, the Go1 collision model relies heavily on primitive geometric shapes (`capsule`, `cylinder`, `box`, and `sphere`) assigned to group `3` [unitree_go1/go1.xml:26-65](). 
- The trunk combines a central box collider with dual longitudinal cylinders [unitree_go1/go1.xml:86-88]().
- The feet (`FR`, `FL`, `RR`, `RL`) are modeled as spheres of radius `0.023 m` with `condim="6"` and slip-resistant friction coefficients (`friction="0.8 0.02 0.01"`) [unitree_go1/go1.xml:61-64]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["UnitreeTrunkAndIMU"]
    B["LegKinematicChain"]
    C["SphericalFootContact"]
  end
  subgraph "CodeEntitySpace"
    D["unitree_go1/go1.xml"] --> E["body[name='trunk']"]
    E --> F["site[name='imu']"]
    E --> G["body[name='FR_hip']"]
    G --> H["body[name='FR_thigh']"]
    H --> I["body[name='FR_calf']"]
    I --> J["geom[name='FR']"]
    I --> K["site[name='FR']"]
  end
  A --> E
  B --> G
  C --> J
```
*Figure 2: Architectural mapping of the Unitree Go1 MJCF definitions.*

Sources: `unitree_go1/go1.xml:1-149`

---

## 3. Comparative Physics and Actuator Parameters

The table below summarizes the key solver options, integration strategies, and default control gains configured across the Spot and Unitree quadruped models in the Menagerie.

| Model | Integrator | Friction Cone | Default Actuator `kp` | Foot Collider Type | `condim` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Boston Dynamics Spot** | `implicitfast` [boston_dynamics_spot/spot.xml:4]() | Elliptic (`impratio="100"`) [boston_dynamics_spot/spot.xml:4]() | `500` (Legs) / `100` (Arm) [boston_dynamics_spot/spot_arm.xml:73-76]() | Sphere (`r=0.036m`) [boston_dynamics_spot/spot_arm.xml:91]() | `6` [boston_dynamics_spot/spot_arm.xml:91]() |
| **Unitree Go1** | Default Euler [unitree_go1/go1.xml:1]() | Elliptic (`impratio="100"`) [unitree_go1/go1.xml:4]() | `100` [unitree_go1/go1.xml:10]() | Sphere (`r=0.023m`) [unitree_go1/go1.xml:62]() | `6` [unitree_go1/go1.xml:62]() |

Sources: `boston_dynamics_spot/spot.xml:1-5`, `boston_dynamics_spot/spot_arm.xml:1-96`, `unitree_go1/go1.xml:1-67`

---

# Page: Manipulator Arms

# Manipulator Arms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flexiv_rizon4/CHANGELOG.md](flexiv_rizon4/CHANGELOG.md)
- [flexiv_rizon4/LICENSE](flexiv_rizon4/LICENSE)
- [flexiv_rizon4/README.md](flexiv_rizon4/README.md)
- [flexiv_rizon4/compute_gains.py](flexiv_rizon4/compute_gains.py)
- [flexiv_rizon4/flexiv_rizon4.png](flexiv_rizon4/flexiv_rizon4.png)
- [flexiv_rizon4/flexiv_rizon4.xml](flexiv_rizon4/flexiv_rizon4.xml)
- [flexiv_rizon4/scene.xml](flexiv_rizon4/scene.xml)
- [franka_fr3/CHANGELOG.md](franka_fr3/CHANGELOG.md)
- [franka_fr3/README.md](franka_fr3/README.md)
- [franka_fr3/fr3.xml](franka_fr3/fr3.xml)
- [franka_fr3_v2/CHANGELOG.md](franka_fr3_v2/CHANGELOG.md)
- [franka_fr3_v2/fr3v2.xml](franka_fr3_v2/fr3v2.xml)

</details>



This page provides an overview of the robot arm models in the MuJoCo Menagerie repository, detailing their shared architectural patterns, actuator and gain conventions, and gain-computation utilities. For exhaustive details on specific arm models, consult the linked child pages.

## Architecture and Shared Conventions

Manipulator arms in MuJoCo Menagerie follow consistent MJCF structuring principles, utilizing kinematic chains of links connected by rotational joints (`<joint>`), separating visual meshes from collision geometries via `<default>` classes, and defining standard attachment points for grippers [franka_fr3/fr3.xml:6-19](), [flexiv_rizon4/flexiv_rizon4.xml:6-20]().

```mermaid
graph TD
    Root["World Body / Base"] --> J1["Joint 1 (Base Rotation)"]
    J1 --> L1["Link 1"]
    L1 --> J2["Joint 2 (Shoulder)"]
    J2 --> L2["Link 2"]
    L2 --> J3["Joint 3 (Elbow)"]
    J3 --> L3["Link 3"]
    L3 --> J4["Joint 4-7 (Wrist / End-Effector Chain)"]
    J4 --> Attachment["attachment_site"]
```
Sources: [franka_fr3/fr3.xml:70-130](), [flexiv_rizon4/flexiv_rizon4.xml:43-93]()

### Actuator Conventions and PD Gain Derivation

Arms use position-based actuators (`<position>`) or general actuators with affine bias, configured with parameters such as damping, armature, and friction loss [franka_fr3/fr3.xml:6-10](), [flexiv_rizon4/flexiv_rizon4.xml:95-103](). Advanced arms like the Flexiv Rizon 4 use explicit PD gain derivation workflows based on the joint-space mass matrix diagonal (`compute_gains.py`) [flexiv_rizon4/compute_gains.py:36-86](), [flexiv_rizon4/README.md:27-37]().

```mermaid
graph LR
    subgraph "Gain Derivation Workflow [flexiv_rizon4/compute_gains.py]"
        Model["mj_forward(model, data)"] --> MassMatrix["mj_fullM -> M"]
        MassMatrix --> Diag["Effective Inertia M_ii = diag(M)"]
        Diag --> Saturation["Saturation Angle & Frc Max"]
        Saturation --> Freq["Class Natural Frequency w_n"]
        Freq --> KP["kp = M_ii * w_n^2"]
        Freq --> KD["kd = 2 * zeta * M_ii * w_n"]
    end
```
Sources: [flexiv_rizon4/compute_gains.py:36-86](), [flexiv_rizon4/README.md:27-37]()

## Franka Emika Panda and FR3
For detailed documentation on the Franka Panda (`panda.xml`, `hand.xml`, MJX variants) and Franka Research 3 v1/v2 arm models [franka_fr3/fr3.xml:1-166](), [franka_fr3_v2/fr3v2.xml:1-169](), see [Franka Emika Panda and FR3](#4.1).

Sources: [franka_fr3/fr3.xml:1-166](), [franka_fr3_v2/fr3v2.xml:1-169]()

## AgileX PiPER
For detailed documentation on the AgileX PiPER 6-DOF arm model with integrated gripper, see [AgileX PiPER](#4.2).

Sources: [flexiv_rizon4/README.md:1-45]()

## uFactory Arms
For detailed documentation on the uFactory xArm7 and Lite6 arms along with their modular gripper options, see [uFactory Arms](#4.3).

Sources: [flexiv_rizon4/README.md:1-45]()

## Flexiv Rizon 4 and 4S
For documentation on the Flexiv Rizon 4 and 4S models, their joint actuator classes (`joint1`, `joint2`, `joint3`), and the `compute_gains.py` workflow [flexiv_rizon4/flexiv_rizon4.xml:1-108](), [flexiv_rizon4/compute_gains.py:1-89](), see [Flexiv Rizon 4 and 4S](#4.4).

Sources: [flexiv_rizon4/flexiv_rizon4.xml:1-108](), [flexiv_rizon4/compute_gains.py:1-89]()

## Universal Robots, KUKA, Kinova, FANUC and Sawyer
For industrial arm models including UR5e/UR10e, KUKA iiwa 14, Kinova Gen3, FANUC CRX-5iA, Rethink Sawyer, and Robotis OM-Y 3M, see [Universal Robots, KUKA, Kinova, FANUC and Sawyer](#4.5).

Sources: [flexiv_rizon4/README.md:1-45]()

## Low-Cost and Research Arms
For low-cost and research arms including SO-ARM100 variants, low_cost_robot_arm, ARX L5, I2RT YAM, Trossen WX250s/VX300s/WXAI, Unitree Z1, and Dynamixel 2R, see [Low-Cost and Research Arms](#4.6).

Sources: [flexiv_rizon4/README.md:1-45]()

---

# Page: Franka Emika Panda and FR3

# Franka Emika Panda and FR3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agility_cassie/cassie.xml](agility_cassie/cassie.xml)
- [anybotics_anymal_b/anymal_b.xml](anybotics_anymal_b/anymal_b.xml)
- [anybotics_anymal_c/anymal_c.xml](anybotics_anymal_c/anymal_c.xml)
- [franka_emika_panda/CHANGELOG.md](franka_emika_panda/CHANGELOG.md)
- [franka_emika_panda/hand.xml](franka_emika_panda/hand.xml)
- [franka_emika_panda/mjx_panda.xml](franka_emika_panda/mjx_panda.xml)
- [franka_emika_panda/mjx_panda_nohand.xml](franka_emika_panda/mjx_panda_nohand.xml)
- [franka_emika_panda/mjx_scene.xml](franka_emika_panda/mjx_scene.xml)
- [franka_emika_panda/mjx_single_cube.xml](franka_emika_panda/mjx_single_cube.xml)
- [franka_emika_panda/panda.xml](franka_emika_panda/panda.xml)
- [franka_emika_panda/panda_nohand.xml](franka_emika_panda/panda_nohand.xml)
- [franka_fr3/CHANGELOG.md](franka_fr3/CHANGELOG.md)
- [franka_fr3/README.md](franka_fr3/README.md)
- [franka_fr3/fr3.xml](franka_fr3/fr3.xml)
- [franka_fr3_v2/CHANGELOG.md](franka_fr3_v2/CHANGELOG.md)
- [franka_fr3_v2/fr3v2.xml](franka_fr3_v2/fr3v2.xml)
- [robotiq_2f85/2f85.xml](robotiq_2f85/2f85.xml)
- [robotiq_2f85/scene.xml](robotiq_2f85/scene.xml)
- [shadow_hand/left_hand.xml](shadow_hand/left_hand.xml)
- [shadow_hand/right_hand.xml](shadow_hand/right_hand.xml)
- [shadow_hand/shadow_hand.png](shadow_hand/shadow_hand.png)
- [unitree_a1/a1.xml](unitree_a1/a1.xml)

</details>



## 1. Overview

This page documents the Franka Emika Panda and Franka Research 3 (FR3 v1/v2) robot arm models implemented in MuJoCo Menagerie. It covers their kinematic structures, component hierarchies, implementation details, actuation systems, and differences between the standard Panda, FR3 v1, and FR3 v2 variants.

Sources: [franka_fr3/README.md:1-12]()

## 2. Model Structure and File Variants

The models are provided in multiple configurations to support both standard simulation and high-performance JAX/MJX workflows, along with modular hand assets.

```mermaid
graph TD
    subgraph "Franka Models in Menagerie"
        panda["panda.xml (Panda + Hand)"]
        panda_nohand["panda_nohand.xml (Arm Only)"]
        hand["hand.xml (Modular Gripper)"]
        fr3["fr3.xml (FR3 v1 Arm)"]
        fr3v2["fr3v2.xml (FR3 v2 Arm)"]
        mjx_panda["mjx_panda.xml (MJX Optimized)"]
        
        panda --> hand
        panda_nohand --> hand
        fr3 --> assets["assets/ (Mesh files)"]
        fr3v2 --> assets
        mjx_panda --> mjx_scene["mjx_scene.xml"]
    end
```

Sources: [franka_emika_panda/panda.xml:1-37](), [franka_emika_panda/panda_nohand.xml:1-22](), [franka_emika_panda/hand.xml:1-37](), [franka_fr3/fr3.xml:1-19](), [franka_fr3_v2/fr3v2.xml:1-17]()

## 3. Kinematic Structure and Joint Configuration

Both the Panda and FR3 arms feature 7 revolute joints configured in a serial chain from base to end-effector.

### 3.1 Kinematic Chain Diagram

```mermaid
graph TD
    subgraph "Franka Arm Chain"
        base["base / link0"]
        link1["link1"]
        link2["link2"]
        link3["link3"]
        link4["link4"]
        link5["link5"]
        link6["link6"]
        link7["link7"]
        
        base -->|"joint1"| link1
        link1 -->|"joint2"| link2
        link2 -->|"joint3"| link3
        link3 -->|"joint4"| link4
        link4 -->|"joint5"| link5
        link5 -->|"joint6"| link6
        link6 -->|"joint7"| link7
    end
```

Sources: [franka_emika_panda/panda_nohand.xml:112-150](), [franka_fr3/fr3.xml:70-130](), [franka_fr3_v2/fr3v2.xml:69-130]()

### 3.2 Joint Parameters (FR3 Default Class)

The FR3 model defines default dynamic properties in its `<default>` block, which are selectively overridden for specific joints (e.g., joints 5, 6, and 7) [franka_fr3/fr3.xml:6-18]().

| Joint Name | Axis | Range (radians) (FR3) | Default Damping | Default Armature | Default Frictionloss |
|------------|------|-----------------------|-----------------|------------------|----------------------|
| `fr3_joint1` | 0 0 1 | -2.9007 to 2.9007 | 0.21 | 0.195 | 1.137 |
| `fr3_joint2` | 0 0 1 | -1.8361 to 1.8361 | 0.21 | 0.195 | 1.137 |
| `fr3_joint3` | 0 0 1 | -2.9007 to 2.9007 | 0.21 | 0.195 | 1.137 |
| `fr3_joint4` | 0 0 1 | -3.0770 to -0.1169 | 0.21 | 0.195 | 1.137 |
| `fr3_joint5` | 0 0 1 | -2.8763 to 2.8763 | 0.21 (0.003 in v2) | 0.074 | 0.763 (0.2 in v2) |
| `fr3_joint6` | 0 0 1 | 0.4398 to 4.6216 | 0.21 (0.003 in v2) | 0.074 | 0.44 (0.2 in v2) |
| `fr3_joint7` | 0 0 1 | -3.0508 to 3.0508 | 0.21 (0.003 in v2) | 0.074 | 0.763 (0.2 in v2) |

Sources: [franka_fr3/fr3.xml:6-18](), [franka_fr3/fr3.xml:80-130](), [franka_fr3_v2/fr3v2.xml:4-17](), [franka_fr3_v2/fr3v2.xml:80-130]()

## 4. Actuation and Gripper Systems

### 4.1 Panda Hand (`hand.xml`)
The Franka hand model utilizes two prismatic sliding fingers (`finger_joint1` and `finger_joint2`) [franka_emika_panda/hand.xml:68-80](). Synchronization between the fingers is handled via equality constraints and a tendon split [franka_emika_panda/hand.xml:98-107]():

```mermaid
graph TD
    subgraph "Gripper Actuation Architecture"
        actuator["actuator8 (General Actuator)"]
        tendon["tendon: split (coef 0.5)"]
        eq["equality: joint joint1 vs joint2"]
        f1["finger_joint1"]
        f2["finger_joint2"]
        
        actuator --> tendon
        tendon --> f1
        tendon --> f2
        f1 --- eq
        f2 --- eq
    end
```

Sources: [franka_emika_panda/hand.xml:98-113]()

### 4.2 FR3 Arm Actuation
The FR3 models (`fr3.xml` and `fr3v2.xml`) employ position actuators with `inheritrange="1"`, inheriting control and force limits directly from the joint specifications [franka_fr3/fr3.xml:6-10](), [franka_fr3_v2/fr3v2.xml:4-8]().

Sources: [franka_fr3/fr3.xml:6-18](), [franka_fr3_v2/fr3v2.xml:4-17]()

## 5. Franka Research 3 (FR3) v1 and v2 Differences

The repository provides two generations of the Franka Research 3 arm: `fr3.xml` (v1) and `fr3v2.xml` (v2). 

1. **Meshes & Geometry**: Version 2 (`fr3v2.xml`) introduces updated visual mesh assets (`link1_3.obj`, `link2_3.obj`, etc.) and revised inertial matrices reflecting the physical hardware updates [franka_fr3_v2/fr3v2.xml:34-39]().
2. **Joint Dynamics**: Default damping and frictionloss parameters are adjusted in v2 (`damping="0.003"`, `frictionloss="0.2"` on actuated joints) compared to the identified torque control parameters in v1 [franka_fr3/CHANGELOG.md:16-18](), [franka_fr3_v2/fr3v2.xml:83-91]().
3. **Collision Exclusions**: Both versions explicitly exclude self-collisions between the base and the first link (`fr3_link1`) to maintain numerical stability in simulation [franka_fr3/CHANGELOG.md:13-15]().

Sources: [franka_fr3/CHANGELOG.md:1-20](), [franka_fr3_v2/CHANGELOG.md:1-14](), [franka_fr3_v2/fr3v2.xml:28-66]()

## 6. Usage Patterns

### Loading and Scene Inclusion
To simulate the arm with an environment, include the specific XML model within a scene configuration that defines lighting, skybox, and ground plane assets [franka_fr3/README.md:18-32]():

```xml
<mujoco model="fr3 scene">
  <include file="fr3.xml"/>
  <!-- Scene lighting, floor, and objects defined here -->
</mujoco>
```

Sources: [franka_fr3/README.md:18-32]()

---

# Page: AgileX PiPER

# AgileX PiPER

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilex_piper/README.md](agilex_piper/README.md)
- [agilex_piper/piper.xml](agilex_piper/piper.xml)
- [agilex_piper/scene.xml](agilex_piper/scene.xml)

</details>



## Purpose and Scope

This document provides technical documentation for the AgileX PiPER robot arm model implemented in MuJoCo Menagerie. It covers the model's kinematic structure, actuation system, collision geometry, and implementation details as defined in the MJCF model files. This page focuses specifically on the MuJoCo implementation and simulation aspects of the model.

Sources: [agilex_piper/README.md:1-12]()

## Model Overview

The AgileX PiPER is a 6-DOF robotic manipulator with a parallel gripper end effector. The model is derived from the publicly available URDF model in the AgileX ROS repository and converted to MuJoCo's MJCF format with specific physics and visual optimizations.

The model features:
- 6 revolute joints (`joint1` through `joint6`) for main arm articulation
- 2 prismatic gripper fingers (`joint7` and `joint8`) managed via an equality constraint
- Position-controlled actuators configured via `<default class="piper">`
- Optimized collision geoms and visual meshes

Sources: [agilex_piper/README.md:10-16](), [agilex_piper/piper.xml:1-21]()

## Kinematic Structure

The AgileX PiPER is structured as a serial kinematic chain originating from `base_link`. The diagram below bridges the natural language component names to the exact code entities defined in `agilex_piper/piper.xml`.

### Kinematic Chain Code Mapping

```mermaid
graph TD
    title "AgileX PiPER Kinematic Chain Entity Mapping"
    Root["World Body"] --> Base["body name='base_link'"]
    Base --> J1["joint name='joint1' (axis: 0 0 1)"]
    J1 --> L1["body name='link1'"]
    L1 --> J2["joint name='joint2' (axis: 0 0 1)"]
    J2 --> L2["body name='link2'"]
    L2 --> J3["joint name='joint3' (axis: 0 0 1)"]
    J3 --> L3["body name='link3'"]
    L3 --> J4["joint name='joint4' (axis: 0 0 1)"]
    J4 --> L4["body name='link4'"]
    L4 --> J5["joint name='joint5' (axis: 0 0 1)"]
    J5 --> L5["body name='link5'"]
    L5 --> J6["joint name='joint6' (axis: 0 0 1)"]
    J6 --> L6["body name='link6'"]
    L6 --> J7["joint name='joint7' (class='finger')"]
    L6 --> J8["joint name='joint8' (class='finger')"]
```

Sources: [agilex_piper/piper.xml:118-159]()

### Joint Configuration Table

| Joint Name | Type | Range (rad/m) | Axis | Parent Link | Child Link |
|------------|------|---------------|------|-------------|------------|
| `joint1` | Revolute | `-2.618` to `2.618` | `[0 0 1]` | `base_link` | `link1` |
| `joint2` | Revolute | `0` to `3.14` | `[0 0 1]` | `link1` | `link2` |
| `joint3` | Revolute | `-2.697` to `0` | `[0 0 1]` | `link2` | `link3` |
| `joint4` | Revolute | `-1.832` to `1.832` | `[0 0 1]` | `link3` | `link4` |
| `joint5` | Revolute | `-1.22` to `1.22` | `[0 0 1]` | `link4` | `link5` |
| `joint6` | Revolute | `-3.14` to `3.14` | `[0 0 1]` | `link5` | `link6` |
| `joint7` | Prismatic | `0` to `0.035` | `[0 0 -1]` | `link6` | `link7` |
| `joint8` | Prismatic | `-0.035` to `0` | `[0 0 1]` | `link6` | `link8` |

Sources: [agilex_piper/piper.xml:120-159]()

## Actuation System and Constraints

The PiPER model utilizes position-controlled actuators governed by default classes (`piper` and `finger`) with specified friction loss and armature parameters. 

### Actuation and Equality Constraint Mapping

```mermaid
graph LR
    title "Actuation and Equality Mapping in Code Space"
    DefaultConfig["default class='piper'\njoint frictionloss='0.3' armature='0.005'"] --> Act1["position actuator\njoint1-6"]
    DefaultConfig --> Act2["position actuator class='finger'\njoint7"]
    Act1 --> J1to6["Joints 1 to 6"]
    Act2 --> J7["Joint 7 (Left Finger)"]
    Equality["equality tag\njoint1='joint8' joint2='joint7' polycoef='0 -1 0 0 0'"] --> J8["Joint 8 (Right Finger)"]
    J7 -.->|"mimics position via polycoef"| J8
```

The gripper uses an equality constraint where `joint8` mirrors `joint7` with a polynomial coefficient (`polycoef="0 -1 0 0 0"`), achieving synchronized parallel gripper operation using a single active actuator command.

Sources: [agilex_piper/piper.xml:6-21](), [agilex_piper/README.md:25-27]()

## Physical and Collision Properties

### Collision Geometry and Exclusion
- **Main Arm:** Uses mesh-based visual geoms assigned to `class="visual"` (group `2`, no collision) and capsule geoms assigned to `class="collision"` (group `3`).
- **Gripper:** Custom box collision geometries provide stable contact handling.
- **Contact Exclusion:** An explicit contact exclusion prevents collision checks between adjacent base components:
  ```xml
  <contact>
    <exclude body1="base_link" body2="link1"/>
  </contact>
  ```

### Solver and Integration Options
The model relies on MuJoCo option configurations for stability:
```xml
<option integrator="implicitfast" cone="elliptic" impratio="10"/>
```
Additionally, `gravcomp="1"` is applied across bodies to offset gravitational sag during simulation steps.

Sources: [agilex_piper/piper.xml:4](), [agilex_piper/piper.xml:17-19](), [agilex_piper/README.md:27-30]()

## Scene Configuration

The simulation environment is defined in `scene.xml`, which imports `piper.xml` and configures the visual presentation, lighting, textured ground plane, and skybox parameters.

```mermaid
graph TD
    title "Scene Asset Integration Hierarchy"
    Scene["piper_scene (scene.xml)"] --> Include["include: piper.xml"]
    Scene --> Visual["visual (headlight, haze, azimuth, elevation)"]
    Scene --> Assets["asset (skybox texture, groundplane texture & material)"]
    Scene --> World["worldbody (directional lights, floor geom)"]
```

Sources: [agilex_piper/scene.xml:1-22]()

---

# Page: uFactory Arms

# uFactory Arms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ufactory_lite6/README.md](ufactory_lite6/README.md)
- [ufactory_lite6/assets/collision/gripper_lite_body.stl](ufactory_lite6/assets/collision/gripper_lite_body.stl)
- [ufactory_lite6/assets/collision/vacuum_gripper_lite.stl](ufactory_lite6/assets/collision/vacuum_gripper_lite.stl)
- [ufactory_lite6/assets/visual/gripper_lite_body.stl](ufactory_lite6/assets/visual/gripper_lite_body.stl)
- [ufactory_lite6/lite6.xml](ufactory_lite6/lite6.xml)
- [ufactory_lite6/lite6_gripper_narrow.xml](ufactory_lite6/lite6_gripper_narrow.xml)
- [ufactory_lite6/lite6_gripper_wide.xml](ufactory_lite6/lite6_gripper_wide.xml)
- [ufactory_xarm7/hand.xml](ufactory_xarm7/hand.xml)
- [ufactory_xarm7/xarm7.xml](ufactory_xarm7/xarm7.xml)
- [ufactory_xarm7/xarm7_nohand.xml](ufactory_xarm7/xarm7_nohand.xml)

</details>



## Purpose and Scope

This document provides technical documentation for the uFactory robotic arm models in the MuJoCo Menagerie repository. It covers two specific robotic manipulator families:

1. **uFactory xArm7**: A 7 degrees of freedom (DoF) robotic manipulator with integrated parallel gripper options (`ufactory_xarm7/xarm7.xml`, `ufactory_xarm7/xarm7_nohand.xml`).
2. **uFactory Lite6**: A 6 DoF robotic manipulator with multiple gripper configurations (`ufactory_lite6/lite6.xml`, `ufactory_lite6/lite6_gripper_wide.xml`, `ufactory_lite6/lite6_gripper_narrow.xml`).

Both models are provided as MuJoCo XML (MJCF) files configured for physical simulation using the `implicitfast` integrator.

Sources: [ufactory_xarm7/xarm7.xml:1-5](), [ufactory_lite6/lite6.xml:1-5]()

## Model Overview and Code Entity Mapping

The uFactory Menagerie package supplies variants for both arms depending on end-effector requirements. The mapping between natural language descriptions and the underlying MJCF file entities is illustrated below.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_XARM7["xArm7 Arm with Gripper"]
        NL_XARM7_NOHAND["xArm7 Arm Only"]
        NL_LITE6["Lite6 Base Arm"]
        NL_LITE6_WIDE["Lite6 Wide Gripper"]
        NL_LITE6_NARROW["Lite6 Narrow Gripper"]
    end
    subgraph "Code Entity Space (Files)"
        CF_XARM7["ufactory_xarm7/xarm7.xml"]
        CF_XARM7_NOHAND["ufactory_xarm7/xarm7_nohand.xml"]
        CF_LITE6["ufactory_lite6/lite6.xml"]
        CF_LITE6_WIDE["ufactory_lite6/lite6_gripper_wide.xml"]
        CF_LITE6_NARROW["ufactory_lite6/lite6_gripper_narrow.xml"]
    end
    NL_XARM7 --> CF_XARM7
    NL_XARM7_NOHAND --> CF_XARM7_NOHAND
    NL_LITE6 --> CF_LITE6
    NL_LITE6_WIDE --> CF_LITE6_WIDE
    NL_LITE6_NARROW --> CF_LITE6_NARROW
```

Sources: [ufactory_xarm7/xarm7.xml:1](), [ufactory_xarm7/xarm7_nohand.xml:1](), [ufactory_lite6/lite6.xml:1](), [ufactory_lite6/lite6_gripper_wide.xml:1](), [ufactory_lite6/lite6_gripper_narrow.xml:1]()

### uFactory xArm7
- **Configurations**: Available with an integrated parallel gripper (`ufactory_xarm7/xarm7.xml`) or without a hand (`ufactory_xarm7/xarm7_nohand.xml`, `ufactory_xarm7/hand.xml`).
- **Physical properties**: Modeled using mesh geometries for visual (`group="2"`) and collision (`group="3"`) representation [ufactory_xarm7/xarm7.xml:55-70]().

### uFactory Lite6
- **Configurations**: Provided in three variants: no gripper (`ufactory_lite6/lite6.xml`), wide gripper (`ufactory_lite6/lite6_gripper_wide.xml`), and narrow gripper (`ufactory_lite6/lite6_gripper_narrow.xml`) [ufactory_lite6/README.md:12-16]().
- **Gripper Design**: Features split wide fingers with base/tip collision decomposition or narrow fingers that close completely [ufactory_lite6/README.md:16,46-48]().

Sources: [ufactory_xarm7/xarm7.xml:1-113](), [ufactory_lite6/README.md:1-57]()

## Kinematic Structure

### xArm7 Kinematic Chain

```mermaid
graph TD
    subgraph "xArm7 Structure"
        link_base["link_base"] --> |"joint1"| link1["link1"]
        link1 --> |"joint2"| link2["link2"]
        link2 --> |"joint3"| link3["link3"]
        link3 --> |"joint4"| link4["link4"]
        link4 --> |"joint5"| link5["link5"]
        link5 --> |"joint6"| link6["link6"]
        link6 --> |"joint7"| link7["link7"]
        
        link7 --> gripper_base["xarm_gripper_base_link"]
        
        gripper_base --> left_outer["left_outer_knuckle"] 
        gripper_base --> right_outer["right_outer_knuckle"]
        gripper_base --> left_inner["left_inner_knuckle"]
        gripper_base --> right_inner["right_inner_knuckle"]
        
        left_outer --> |"left_finger_joint"| left_finger["left_finger"]
        right_outer --> |"right_finger_joint"| right_finger["right_finger"]
    end
```

Sources: [ufactory_xarm7/xarm7.xml:74-135]()

### Lite6 Kinematic Chain

```mermaid
graph TD
    subgraph "Lite6 Structure"
        link_base["link_base"] --> |"joint1"| link1["link1"]
        link1 --> |"joint2"| link2["link2"]
        link2 --> |"joint3"| link3["link3"]
        link3 --> |"joint4"| link4["link4"]
        link4 --> |"joint5"| link5["link5"]
        link5 --> |"joint6"| link6["link6"]
        
        link6 --> |"Optional"| gripper_body["gripper_body"]
        
        gripper_body --> |"gripper_left_finger (slide joint)"| left_finger["left_finger"]
        gripper_body --> |"gripper_right_finger (slide joint)"| right_finger["right_finger"]
    end
```

Sources: [ufactory_lite6/lite6.xml:51-98](), [ufactory_lite6/lite6_gripper_wide.xml:60-123]()

## Joint Parameters, Actuation, and Code Entity Mapping

Joint classes define damping, armature, and general gain structures across joint groups. The association between natural language sizing categories and XML class elements is shown below.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_SIZE1["Large Joints (1-2)"]
        NL_SIZE2["Medium Joints (3-5)"]
        NL_SIZE3["Small Joints (6-7)"]
    end
    subgraph "Code Entity Space (Classes & Elements)"
        CE_SIZE1["class=\"size1\" <general> / <position>"]
        CE_SIZE2["class=\"size2\" <general> / <position>"]
        CE_SIZE3["class=\"size3\" <general> / <position>"]
        CE_J1["joint1, joint2"]
        CE_J3["joint3, joint4, joint5"]
        CE_J6["joint6, joint7"]
    end
    NL_SIZE1 --> CE_SIZE1
    NL_SIZE2 --> CE_SIZE2
    NL_SIZE3 --> CE_SIZE3
    CE_SIZE1 --> CE_J1
    CE_SIZE2 --> CE_J3
    CE_SIZE3 --> CE_J6
```

Sources: [ufactory_xarm7/xarm7.xml:29-45](), [ufactory_lite6/lite6.xml:11-19]()

### xArm7 Joint Specifications

```mermaid
graph TD
    subgraph "xArm7 Joint Classes"
        xarm7["xarm7 base class"] --> size1["size1 class<br>joints 1-2<br>damping=10<br>gainprm=1500"]
        xarm7 --> size2["size2 class<br>joints 3-5<br>damping=5<br>gainprm=1000"] 
        xarm7 --> size3["size3 class<br>joints 6-7<br>damping=2<br>gainprm=800"]
        
        size1 --> act1["act1: joint1<br>range: ±360°<br>forcerange: ±50"]
        size1 --> act2["act2: joint2<br>range: -118° to 120°<br>forcerange: ±50"]
        
        size2 --> act3["act3: joint3<br>range: ±360°<br>forcerange: ±30"]
        size2 --> act4["act4: joint4<br>range: -11° to 225°<br>forcerange: ±30"]
        size2 --> act5["act5: joint5<br>range: ±360°<br>forcerange: ±30"]
        
        size3 --> act6["act6: joint6<br>range: -97° to 180°<br>forcerange: ±20"]
        size3 --> act7["act7: joint7<br>range: ±360°<br>forcerange: ±20"]
    end
```

Sources: [ufactory_xarm7/xarm7.xml:29-46](), [ufactory_xarm7/xarm7_nohand.xml:93-101]()

### Lite6 Joint Specifications

```mermaid
graph TD
    subgraph "Lite6 Joint Classes"
        lite6["lite6 base class"] --> size1["size1 class<br>joints 1-2<br>forcerange: ±50"]
        lite6 --> size2["size2 class<br>joints 3-5<br>forcerange: ±32"] 
        lite6 --> size3["size3 class<br>joint 6<br>forcerange: ±20"]
        
        size1 --> pos1["joint1<br>range: ±360°"]
        size1 --> pos2["joint2<br>range: ±150°"]
        
        size2 --> pos3["joint3<br>range: -3.5° to 300°"]
        size2 --> pos4["joint4<br>range: ±360°"]
        size2 --> pos5["joint5<br>range: ±124°"]
        
        size3 --> pos6["joint6<br>range: ±360°"]
    end
```

Sources: [ufactory_lite6/lite6.xml:6-27](), [ufactory_lite6/lite6.xml:101-108]()

## Gripper Mechanisms

### xArm7 Gripper

The xArm7 gripper is a parallel linkage gripper structured around driver joints and equality constraints:

1. **Finger coordination**: Uses a fixed tendon (`split`) linking driver joints with coefficient `0.5` [ufactory_xarm7/hand.xml:110-115]().
2. **Contact handling**: Excludes internal collisions between fingers, inner knuckles, and base links [ufactory_xarm7/hand.xml:99-108]().
3. **Actuation**: Controlled via a general actuator (`fingers_actuator`) referencing the split tendon [ufactory_xarm7/hand.xml:123-125]().

```mermaid
graph TD
    subgraph "xArm7 Gripper Mechanism"
        gripper_actuator["fingers_actuator"] --> tendon["split tendon"]
        
        tendon --> left_driver["left_driver_joint<br>coef: 0.5"]
        tendon --> right_driver["right_driver_joint<br>coef: 0.5"]
        
        equality1["joint equality:<br>left_driver = right_driver"] --- left_driver
        equality1 --- right_driver
        
        left_driver --> left_finger["left_finger"]
        right_driver --> right_finger["right_finger"]
        
        equality2["connect equality:<br>right_finger to right_inner_knuckle"] --- right_finger
        equality3["connect equality:<br>left_finger to left_inner_knuckle"] --- left_finger
    end
```

Sources: [ufactory_xarm7/hand.xml:52-126]()

### Lite6 Grippers

The Lite6 gripper models utilize slide joints with equality constraints to mirror movement:

1. **Sliding motion**: Slide joints (`type="slide"`) mounted on `gripper_body` [ufactory_lite6/lite6_gripper_wide.xml:101-122]().
2. **Contact Properties**: Configured with custom friction parameters (`friction="6 0.5 0.1"` or `friction="1 0.005 0.0001"`) and contact dimension settings (`condim="1"` or `condim="4"`) [ufactory_lite6/lite6_gripper_wide.xml:114-116](), [ufactory_lite6/lite6_gripper_narrow.xml:105-116]().

```mermaid
graph TD
    subgraph "Lite6 Gripper Variants"
        gripper_motor["position actuator: gripper"] --> left_slide["gripper_left_finger<br>(slide joint)"]
        
        equality["joint equality / mirrored range"] --- left_slide
        equality --- right_slide["gripper_right_finger<br>(slide joint)"]
        
        subgraph "Narrow Configuration"
            narrow["Narrow finger mesh<br>Closes fully<br>Range: ±0.0081m"]
        end
        
        subgraph "Wide Configuration"
            wide["Wide finger mesh<br>For wider objects<br>Range: ±0.0081m<br>Separated base/tip collision meshes"]
        end
    end
```

Sources: [ufactory_lite6/README.md:16-48](), [ufactory_lite6/lite6_gripper_wide.xml:101-124](), [ufactory_lite6/lite6_gripper_narrow.xml:102-117]()

## Technical Specifications & Parameters

### xArm7 Specifications

| Component | Parameter | Value |
|-----------|-----------|-------|
| Integrator | | `implicitfast` |
| Joint 1 | Range | `±6.28319` rad (`±360°`) |
| | Actuation | `general`, `gainprm=1500`, `forcerange=±50` |
| Joint 2 | Range | `-2.059` to `2.0944` rad (`-118°` to `120°`) |
| | Actuation | `general`, `gainprm=1500`, `forcerange=±50` |
| Joint 3 | Range | `±6.28319` rad (`±360°`) |
| | Actuation | `general`, `gainprm=1000`, `forcerange=±30` |
| Joint 4 | Range | `-0.19198` to `3.927` rad (`-11°` to `225°`) |
| | Actuation | `general`, `gainprm=1000`, `forcerange=±30` |
| Joint 5 | Range | `±6.28319` rad (`±360°`) |
| | Actuation | `general`, `gainprm=1000`, `forcerange=±30` |
| Joint 6 | Range | `-1.69297` to `3.14159` rad (`-97°` to `180°`) |
| | Actuation | `general`, `gainprm=800`, `forcerange=±20` |
| Joint 7 | Range | `±6.28319` rad (`±360°`) |
| | Actuation | `general`, `gainprm=800`, `forcerange=±20` |
| Gripper Hand | Control range | `0` to `255` (`ctrlrange`) |
| | Force range | `±50` |
| | Joint range | `0` to `0.85` rad |

Sources: [ufactory_xarm7/xarm7.xml:4-45](), [ufactory_xarm7/hand.xml:24]()

### Lite6 Specifications

| Component | Parameter | Value |
|-----------|-----------|-------|
| Integrator | | `implicitfast` |
| Joint 1 | Range | `±6.28319` rad (`±360°`) |
| | Actuation | `position`, `forcerange=±50`, `kp=2000`, `kv=200` |
| Joint 2 | Range | `±2.61799` rad (`±150°`) |
| | Actuation | `position`, `forcerange=±50`, `kp=2000`, `kv=200` |
| Joint 3 | Range | `-0.061087` to `5.23599` rad (`-3.5°` to `300°`) |
| | Actuation | `position`, `forcerange=±32`, `kp=2000`, `kv=200` |
| Joint 4 | Range | `±6.28319` rad (`±360°`) |
| | Actuation | `position`, `forcerange=±32`, `kp=2000`, `kv=200` |
| Joint 5 | Range | `±2.1642` rad (`±124°`) |
| | Actuation | `position`, `forcerange=±32`, `kp=2000`, `kv=200` |
| Joint 6 | Range | `±6.28319` rad (`±360°`) |
| | Actuation | `position`, `forcerange=±20`, `kp=2000`, `kv=200` |
| Gripper (optional) | Joint range | `±0.0081` m (slide) |

Sources: [ufactory_lite6/lite6.xml:4-27](), [ufactory_lite6/lite6.xml:101-108]()

## Predefined Keyframes

Both robotic arm models define default keyframe configurations (`<keyframe>`) for initialization:

- **xArm7 Home (`xarm7.xml`)**: `qpos` / `ctrl` set to `0 -.247 0 .909 0 1.15644 0` [ufactory_xarm7/xarm7_nohand.xml:103-105]()
- **Lite6 Home (`lite6.xml`)**: `qpos` / `ctrl` set to `0 0 1.57 0 1.57 0` [ufactory_lite6/lite6.xml:110-112]()

Sources: [ufactory_xarm7/xarm7_nohand.xml:103-105](), [ufactory_lite6/lite6.xml:110-112]()

## URDF-to-MJCF Derivation and Usage Notes

### Conversion Pipeline
The Lite6 and xArm7 models originate from vendor-supplied URDF files with the following manual refinement steps:
1. `<mujoco><compiler discardvisual="false" strippath="false" fusestatic="false"/></mujoco>` compiler options configured during URDF import [ufactory_lite6/README.md:37-38]().
2. Extraction of repeated joint and geom attributes into centralized `<default>` classes [ufactory_lite6/README.md:39-40]().
3. Decomposition of fused gripper meshes into discrete fingers and base components to resolve MuJoCo convex hull collision restrictions [ufactory_lite6/README.md:46-47]().
4. Definition of custom mass distributions and moments of inertia derived from CAD models [ufactory_lite6/README.md:50]().

Sources: [ufactory_lite6/README.md:35-51]()

---

# Page: Flexiv Rizon 4 and 4S

# Flexiv Rizon 4 and 4S

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flexiv_rizon4/CHANGELOG.md](flexiv_rizon4/CHANGELOG.md)
- [flexiv_rizon4/LICENSE](flexiv_rizon4/LICENSE)
- [flexiv_rizon4/README.md](flexiv_rizon4/README.md)
- [flexiv_rizon4/compute_gains.py](flexiv_rizon4/compute_gains.py)
- [flexiv_rizon4/flexiv_rizon4.png](flexiv_rizon4/flexiv_rizon4.png)
- [flexiv_rizon4/flexiv_rizon4.xml](flexiv_rizon4/flexiv_rizon4.xml)
- [flexiv_rizon4/scene.xml](flexiv_rizon4/scene.xml)
- [flexiv_rizon4s/CHANGELOG.md](flexiv_rizon4s/CHANGELOG.md)
- [flexiv_rizon4s/LICENSE](flexiv_rizon4s/LICENSE)
- [flexiv_rizon4s/README.md](flexiv_rizon4s/README.md)
- [flexiv_rizon4s/assets/link0/link0.obj](flexiv_rizon4s/assets/link0/link0.obj)
- [flexiv_rizon4s/assets/link0/material.mtl](flexiv_rizon4s/assets/link0/material.mtl)
- [flexiv_rizon4s/assets/link1/link1_0.obj](flexiv_rizon4s/assets/link1/link1_0.obj)
- [flexiv_rizon4s/assets/link1/link1_1.obj](flexiv_rizon4s/assets/link1/link1_1.obj)
- [flexiv_rizon4s/assets/link1/material.mtl](flexiv_rizon4s/assets/link1/material.mtl)
- [flexiv_rizon4s/assets/link2/link2_0.obj](flexiv_rizon4s/assets/link2/link2_0.obj)

</details>



## Purpose and Scope

This page provides technical documentation for the Flexiv Rizon 4 (`flexiv_rizon4`) and Rizon 4S (`flexiv_rizon4s`) robotic manipulator models included in MuJoCo Menagerie. It covers the model definitions, MJCF hierarchies, asset organization, actuator configurations, and the automated proportional-derivative (PD) gain derivation workflow implemented in `compute_gains.py`.

Sources: `flexiv_rizon4/README.md:1-46` [flexiv_rizon4/README.md](), `flexiv_rizon4/flexiv_rizon4.xml:1-108` [flexiv_rizon4/flexiv_rizon4.xml]()

---

## Model Architecture and MJCF Layout

The Flexiv Rizon 4 model is defined in `flexiv_rizon4/flexiv_rizon4.xml` [flexiv_rizon4/flexiv_rizon4.xml:1-108](). It utilizes the `implicitfast` integrator for numerical stability during contact-rich or stiff simulations and relies on mesh-based collision and visual geometry located in `flexiv_rizon4/assets/`.

### Kinematic Hierarchy and Inertial Parameters
The model consists of 7 degrees of freedom (DoF) spanning from `base` through `link7`. Gravity compensation is enabled (`gravcomp="1"`) on the moving links to mirror real-world robotic controller behavior.

| Link Name | Parent Joint | Mass (kg) | Actuator Class | Force Range (Nm) |
| :--- | :--- | :--- | :--- | :--- |
| `link1` | `joint1` | 3.596 | `joint1` | $\pm 123$ |
| `link2` | `joint2` | 2.690 | `joint1` | $\pm 64$ |
| `link3` | `joint3` | 2.354 | `joint2` | $\pm 39$ |
| `link4` | `joint4` | 2.354 | `joint2` | $\pm 39$ |
| `link5` | `joint5` | 2.310 | `joint3` | $\pm 39$ (class-limited) |
| `link6` | `joint6` | 2.223 | `joint3` | $\pm 39$ (class-limited) |
| `link7` | `joint7` | 0.768 | `joint3` | $\pm 39$ (class-limited) |

Sources: `flexiv_rizon4/flexiv_rizon4.xml:42-93` [flexiv_rizon4/flexiv_rizon4.xml:42-93](), `flexiv_rizon4/README.md:18-38` [flexiv_rizon4/README.md:18-38]()

### Scene Composition
The simulation environment is wrapped by `flexiv_rizon4/scene.xml`, which includes the robot model, a textured checkerboard groundplane, custom lighting elements, and a gradient skybox configuration.

```mermaid
graph TD
    SceneXML["scene.xml"] --> Include["flexiv_rizon4.xml"]
    Include --> Compiler["<compiler> (radian, autolimits)"]
    Include --> Defaults["<default class=Rizon4>"]
    Defaults --> JointClass1["<default class=joint1>"]
    Defaults --> JointClass2["<default class=joint2>"]
    Defaults --> JointClass3["<default class=joint3>"]
    Include --> WorldBody["<worldbody>"]
    WorldBody --> Base["body: base"]
    Base --> Link1["body: link1"]
    Link1 --> Link2["body: link2"]
    Link2 --> Link3["body: link3"]
    Link3 --> Link4["body: link4"]
    Link4 --> Link5["body: link5"]
    Link5 --> Link6["body: link6"]
    Link6 --> Link7["body: link7"]
    Include --> Actuators["<actuator> (position kp/kv)"]
    
    sub5["Natural Language Space to Code Entity Space"]
    style sub5 fill:none,stroke:none
```
Sources: `flexiv_rizon4/scene.xml:1-22` [flexiv_rizon4/scene.xml:1-22](), `flexiv_rizon4/flexiv_rizon4.xml:1-108` [flexiv_rizon4/flexiv_rizon4.xml:1-108]()

---

## Actuator Configuration and Gain Assignment

Actuators in `flexiv_rizon4.xml` are modeled as position servos with explicit proportional (`kp`) and derivative (`kv`) gains. The actuators are categorized into three default classes reflecting physical motor sizing:

```xml
<actuator>
  <position name="joint1" joint="joint1" class="joint1" kp="289" kv="61"/>
  <position name="joint2" joint="joint2" class="joint1" kp="673" kv="143"/>
  <position name="joint3" joint="joint3" class="joint2" kp="224" kv="36"/>
  <position name="joint4" joint="joint4" class="joint2" kp="373" kv="59"/>
  <position name="joint5" joint="joint5" class="joint3" kp="237" kv="13"/>
  <position name="joint6" joint="joint6" class="joint3" kp="232" kv="12"/>
  <position name="joint7" joint="joint7" class="joint3" kp="186" kv="9.9"/>
</actuator>
```

Sources: `flexiv_rizon4/flexiv_rizon4.xml:95-103` [flexiv_rizon4/flexiv_rizon4.xml:95-103]()

---

## PD-Gain Derivation Workflow (`compute_gains.py`)

To ensure robust and realistic tracking behavior, the PD gains are not chosen arbitrarily. They are derived programmatically via `flexiv_rizon4/compute_gains.py` [flexiv_rizon4/compute_gains.py:1-89]() using the joint-space mass matrix diagonal as an effective inertia heuristic.

### Mathematical Formulation
1. **Effective Inertia Extraction**: Compute the full joint-space mass matrix $M$ at the default configuration (`qpos0`) using `mujoco.mj_fullM` [flexiv_rizon4/compute_gains.py:41-44](). The effective inertia $M_{ii}$ for degree of freedom $i$ is taken from the diagonal of $M$.
2. **Saturation Angle Mapping**: Define a maximum position error threshold (saturation angle) $\Delta\theta_{\text{sat}} = 10^\circ$ (`SATURATION_ANGLE_DEG`) [flexiv_rizon4/compute_gains.py:32]().
3. **Natural Frequency Derivation**: For each actuator class, the natural frequency $f_{\text{hz}}$ is computed using the maximum effective inertia $M_{ii,\text{max}}$ and maximum force limit $F_{\text{max}}$ within that class:
   $$f_{\text{hz}} = \frac{1}{2\pi} \sqrt{\frac{F_{\text{max}}}{M_{ii,\text{max}} \Delta\theta_{\text{sat}}}}$$
4. **Gain Calculation**: Using a damping ratio $\zeta = 1.0$ (`DAMPING_RATIO`, critically damped) [flexiv_rizon4/compute_gains.py:33](), the controller gains are evaluated as:
   - $k_p = M_{ii} \omega_n^2$
   - $k_d = 2 \zeta M_{ii} \omega_n$
   where $\omega_n = 2\pi f_{\text{hz}}$.

```mermaid
graph TD
    Start["compute_gains.py"] --> LoadModel["mujoco.MjModel.from_xml_path"]
    LoadModel --> Forward["mujoco.mj_forward"]
    Forward --> FullM["mujoco.mj_fullM (Mass Matrix M)"]
    FullM --> ExtractDiag["effective_inertia = np.diag(M)"]
    ExtractDiag --> GroupClasses["Group joints by forcerange class"]
    GroupClasses --> CalcFreq["Compute f_hz using SATURATION_ANGLE_DEG"]
    CalcFreq --> DeriveGains["kp = M_ii * w_n^2, kd = 2 * zeta * M_ii * w_n"]
    DeriveGains --> Output["Print derived kp and kd values"]

    sub5["Natural Language Space to Code Entity Space"]
    style sub5 fill:none,stroke:none
```
Sources: `flexiv_rizon4/compute_gains.py:1-90` [flexiv_rizon4/compute_gains.py:1-89](), `flexiv_rizon4/README.md:27-38` [flexiv_rizon4/README.md:27-38]()

---

## Key Functions and Code Entities in Derivation Script

The script `flexiv_rizon4/compute_gains.py` [flexiv_rizon4/compute_gains.py:1-89]() defines the following logic flow:

- `compute_gains(model_path: Path)`: Main entry function [flexiv_rizon4/compute_gains.py:36]() that initializes the MuJoCo model and data structures, executes forward kinematics, computes the full mass matrix, and prints the generated gain profile.
- `model.actuator_trnid` [flexiv_rizon4/compute_gains.py:51](): Maps actuators to their controlled joints and DOF addresses.
- `model.jnt_actfrcrange` [flexiv_rizon4/compute_gains.py:53](): Retrieves force limits used to categorize actuator classes.

Sources: `flexiv_rizon4/compute_gains.py:36-63` [flexiv_rizon4/compute_gains.py:36-63]()

---

# Page: Universal Robots, KUKA, Kinova, FANUC and Sawyer

# Universal Robots, KUKA, Kinova, FANUC and Sawyer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fanuc_crx5ia/CHANGELOG.md](fanuc_crx5ia/CHANGELOG.md)
- [fanuc_crx5ia/LICENSE](fanuc_crx5ia/LICENSE)
- [fanuc_crx5ia/README.md](fanuc_crx5ia/README.md)
- [fanuc_crx5ia/assets/base_0.obj](fanuc_crx5ia/assets/base_0.obj)
- [fanuc_crx5ia/assets/base_1.obj](fanuc_crx5ia/assets/base_1.obj)
- [fanuc_crx5ia/assets/base_2.obj](fanuc_crx5ia/assets/base_2.obj)
- [fanuc_crx5ia/assets/base_3.obj](fanuc_crx5ia/assets/base_3.obj)
- [fanuc_crx5ia/assets/base_4.obj](fanuc_crx5ia/assets/base_4.obj)
- [flybody/CHANGELOG.md](flybody/CHANGELOG.md)
- [google_barkour_v0/CHANGELOG.md](google_barkour_v0/CHANGELOG.md)
- [google_barkour_v0/scene.xml](google_barkour_v0/scene.xml)
- [google_barkour_vb/CHANGELOG.md](google_barkour_vb/CHANGELOG.md)
- [google_robot/CHANGELOG.md](google_robot/CHANGELOG.md)
- [google_robot/scene.xml](google_robot/scene.xml)
- [hello_robot_stretch/CHANGELOG.md](hello_robot_stretch/CHANGELOG.md)
- [hello_robot_stretch/scene.xml](hello_robot_stretch/scene.xml)
- [hello_robot_stretch_3/CHANGELOG.md](hello_robot_stretch_3/CHANGELOG.md)
- [kinova_gen3/CHANGELOG.md](kinova_gen3/CHANGELOG.md)
- [kinova_gen3/LICENSE](kinova_gen3/LICENSE)
- [kinova_gen3/README.md](kinova_gen3/README.md)
- [kinova_gen3/assets/base_link.stl](kinova_gen3/assets/base_link.stl)
- [kinova_gen3/assets/bracelet_no_vision_link.stl](kinova_gen3/assets/bracelet_no_vision_link.stl)
- [kinova_gen3/assets/bracelet_with_vision_link.stl](kinova_gen3/assets/bracelet_with_vision_link.stl)
- [kinova_gen3/assets/forearm_link.stl](kinova_gen3/assets/forearm_link.stl)
- [kinova_gen3/assets/half_arm_1_link.stl](kinova_gen3/assets/half_arm_1_link.stl)
- [kinova_gen3/assets/half_arm_2_link.stl](kinova_gen3/assets/half_arm_2_link.stl)
- [kinova_gen3/assets/shoulder_link.stl](kinova_gen3/assets/shoulder_link.stl)
- [kinova_gen3/gen3.xml](kinova_gen3/gen3.xml)
- [kuka_iiwa_14/CHANGELOG.md](kuka_iiwa_14/CHANGELOG.md)
- [kuka_iiwa_14/iiwa14.xml](kuka_iiwa_14/iiwa14.xml)
- [kuka_iiwa_14/scene.xml](kuka_iiwa_14/scene.xml)
- [rethink_robotics_sawyer/scene.xml](rethink_robotics_sawyer/scene.xml)
- [robotis_omy_3m/omy_3m.xml](robotis_omy_3m/omy_3m.xml)
- [robotis_op3/scene.xml](robotis_op3/scene.xml)
- [universal_robots_ur10e/README.md](universal_robots_ur10e/README.md)
- [universal_robots_ur10e/scene.xml](universal_robots_ur10e/scene.xml)
- [universal_robots_ur10e/ur10e.png](universal_robots_ur10e/ur10e.png)
- [universal_robots_ur10e/ur10e.xml](universal_robots_ur10e/ur10e.xml)
- [universal_robots_ur5e/ur5e.xml](universal_robots_ur5e/ur5e.xml)

</details>



## Purpose and Scope

This page documents the industrial and collaborative robot manipulator arm models provided in section 4.5 of the MuJoCo Menagerie repository. These models include the Universal Robots UR5e and UR10e, KUKA iiwa 14, Kinova Gen3, FANUC CRX-5iA, Rethink Sawyer, and Robotis OM-Y 3M. Each model is provided as an MJCF XML file complete with visual meshes, customized collision geoms, joint and actuator parameters, default classes, and preset keyframes. They are optimized for modern MuJoCo features such as the `implicitfast` integrator and hierarchical default inheritance.

Sources: `universal_robots_ur10e/ur10e.xml:1-144` [universal_robots_ur10e/ur10e.xml](), `kinova_gen3/gen3.xml:1-112` [kinova_gen3/gen3.xml](), `robotis_omy_3m/omy_3m.xml:1-133` [robotis_omy_3m/omy_3m.xml]()

---

## Universal Robots (UR5e and UR10e)

The Universal Robots models (`ur5e` and `ur10e`) represent industry-standard 6-DOF collaborative arms. They are defined with an `implicitfast` integrator option and structural defaults organized by joint size classes.

### Implementation and Actuation
The `ur10e.xml` file specifies classes (`size4`, `size3`, `size3_limited`, `size2`) that inherit from the root `ur10e` default class [universal_robots_ur10e/ur10e.xml:6-38]().
- Joint limits span `-6.28319` to `6.28319` radians for continuous rotation joints, with `size3_limited` clamping the elbow joint to `-3.1415` to `3.1415` radians [universal_robots_ur10e/ur10e.xml:9-22]().
- General actuators utilize `biastype="affine"` with preset `gainprm` and `biasprm` configurations [universal_robots_ur10e/ur10e.xml:11]().
- Visual meshes are categorized under `class="visual"` with `contype="0" conaffinity="0"` to disable self-collisions on visual elements, while capsule and cylinder geoms handle collision checking under `class="collision"` [universal_robots_ur10e/ur10e.xml:28-36]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Robot Series"]
        UR10e["UR10e Arm"]
        UR5e["UR5e Arm"]
    end

    subgraph CodeEntitySpace["MJCF Definitions & Defaults"]
        RootClass["<default class='ur10e'>"]
        Size4["<default class='size4'> Joint Damping=10"]
        Size3["<default class='size3_limited'> Joint Range=+-3.14"]
        Actuators["<actuator> general elements"]
    end

    UR10e --> RootClass
    UR5e --> RootClass
    RootClass --> Size4
    RootClass --> Size3
    Size4 --> Actuators
    Size3 --> Actuators
```
Sources: `universal_robots_ur10e/ur10e.xml:1-144` [universal_robots_ur10e/ur10e.xml](), `universal_robots_ur10e/scene.xml:1-22` [universal_robots_ur10e/scene.xml]()

---

## Kinova Gen3

The Kinova Gen3 manipulator model (`gen3.xml`) is derived from the public ROS Kortex URDF description and configured specifically for MuJoCo [kinova_gen3/README.md:1-50](). 

### Architecture and Derivation
- **Compiler and Options**: Uses `<compiler meshdir="assets"/>` and `<option integrator="implicitfast"/>` [kinova_gen3/gen3.xml:2-4]().
- **Actuator Layout**: The arm uses position actuators grouped into `large_actuator` (`kp="2000" kv="100"`) for joints 1-4 and `small_actuator` (`kp="500" kv="50"`) for joints 5-7 [kinova_gen3/gen3.xml:14-19, 95-103]().
- **End-Effector and Sensors**: The explicit end-effector link from the URDF is replaced by a `<site name="pinch_site"/>` and a wrist-mounted camera (`<camera name="wrist"/>`) [kinova_gen3/gen3.xml:82-84](), [kinova_gen3/README.md:41-48]().
- **Keyframes**: Preset configurations are provided for `"home"` and `"retract"` joint states [kinova_gen3/gen3.xml:105-110]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Kinova Gen3 System"]
        Gen3Model["Kinova Gen3 MJCF"]
    end

    subgraph CodeEntitySpace["XML Entity Hierarchy"]
        Compiler["<compiler meshdir='assets'>"]
        World["<worldbody> base_link"]
        Joints["<joint> joint_1 to joint_7"]
        Actuators["<actuator> large/small_actuator"]
        Keys["<keyframe> home & retract"]
    end

    Gen3Model --> Compiler
    Gen3Model --> World
    World --> Joints
    Joints --> Actuators
    Gen3Model --> Keys
```
Sources: `kinova_gen3/gen3.xml:1-112` [kinova_gen3/gen3.xml](), `kinova_gen3/README.md:1-75` [kinova_gen3/README.md](), `kinova_gen3/CHANGELOG.md:1-10` [kinova_gen3/CHANGELOG.md]()

---

## KUKA iiwa 14

The KUKA LBR iiwa 14 model (`iiwa14.xml`) represents a 7-DoF lightweight sensitive industrial manipulator.

### Key Characteristics
- **Defaults and Joint Constraints**: Uses nested default classes (`joint1`, `joint2`, `joint3`) to define varying range limits and control spans for each link segment [kuka_iiwa_14/iiwa14.xml:6-22]().
- **Gains**: Employs fixed-gain position/velocity actuation defaults (`gainprm="2000" biasprm="0 -2000 -200"`) [kuka_iiwa_14/iiwa14.xml:10]().
- **Collision Geoms**: Detailed multi-sphere/capsule approximations are nested within each body alongside visual mesh definitions to ensure robust collision checks without performance degradation [kuka_iiwa_14/iiwa14.xml:54-130]().

Sources: `kuka_iiwa_14/iiwa14.xml:1-130` [kuka_iiwa_14/iiwa14.xml]()

---

## Robotis OM-Y 3M

The Robotis OM-Y 3M arm (`omy_3m.xml`) models an articulated industrial/research manipulator driven by dynamic motor modules (`DY-80` and `DY-70`).

### Implementation Details
- **Motor Classes**:
  - `DY-80`: Powers `joint1` and `joint2` with higher force ranges (`forcerange="-61.4 61.4"`) [robotis_omy_3m/omy_3m.xml:11-18]().
  - `DY-70`: Powers joints 3 through 6 with force ranges (`forcerange="-31.7 31.7"`) [robotis_omy_3m/omy_3m.xml:21-34]().
- **Contact Exclusion Matrix**: Adjacent and intersecting body pairs are explicitly excluded in the `<contact>` block to prevent internal self-collision locking [robotis_omy_3m/omy_3m.xml:109-118]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Robotis OM-Y 3M"]
        OMY["OM-Y 3M Manipulator"]
    end

    subgraph CodeEntitySpace["OM-Y Entities"]
        DefaultOMY["<default class='omy'>"]
        DY80["<default class='DY-80'> joints 1-2"]
        DY70["<default class='DY-70'> joints 3-6"]
        ContactExcl["<contact> exclude body pairs"]
    end

    OMY --> DefaultOMY
    DefaultOMY --> DY80
    DefaultOMY --> DY70
    OMY --> ContactExcl
```
Sources: `robotis_omy_3m/omy_3m.xml:1-133` [robotis_omy_3m/omy_3m.xml]()

---

## FANUC CRX-5iA and Rethink Sawyer

Additional industrial collaborative robots in this tier include the FANUC CRX-5iA and Rethink Sawyer arms.
- **FANUC CRX-5iA**: Defined via high-fidelity mesh assets (`base_0.obj` through `base_4.obj`) representing its characteristic white-and-green industrial housing [fanuc_crx5ia/assets/base_0.obj:1-211](), [fanuc_crx5ia/assets/base_4.obj:1-211]().
- **Rethink Sawyer**: Included with companion scene configurations (`rethink_robotics_sawyer/scene.xml`) featuring 7-DOF single-arm kinematics designed for research and light assembly tasks.

Sources: `fanuc_crx5ia/assets/base_0.obj:1-211` [fanuc_crx5ia/assets/base_0.obj](), `fanuc_crx5ia/assets/base_4.obj:1-211` [fanuc_crx5ia/assets/base_4.obj]()

---

# Page: Low-Cost and Research Arms

# Low-Cost and Research Arms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [arx_l5/LICENSE](arx_l5/LICENSE)
- [arx_l5/README.md](arx_l5/README.md)
- [arx_l5/arx_l5.png](arx_l5/arx_l5.png)
- [arx_l5/arx_l5.xml](arx_l5/arx_l5.xml)
- [arx_l5/assets/base_link.obj](arx_l5/assets/base_link.obj)
- [arx_l5/assets/camera.obj](arx_l5/assets/camera.obj)
- [arx_l5/assets/link1.obj](arx_l5/assets/link1.obj)
- [arx_l5/assets/link2.obj](arx_l5/assets/link2.obj)
- [arx_l5/assets/link3.obj](arx_l5/assets/link3.obj)
- [arx_l5/assets/link4.obj](arx_l5/assets/link4.obj)
- [arx_l5/assets/link5.obj](arx_l5/assets/link5.obj)
- [arx_l5/assets/link6.obj](arx_l5/assets/link6.obj)
- [arx_l5/assets/link7.obj](arx_l5/assets/link7.obj)
- [arx_l5/assets/link8.obj](arx_l5/assets/link8.obj)
- [dynamixel_2r/README.md](dynamixel_2r/README.md)
- [dynamixel_2r/assets/base_mx106.stl](dynamixel_2r/assets/base_mx106.stl)
- [dynamixel_2r/assets/dc05_m01_dummy.stl](dynamixel_2r/assets/dc05_m01_dummy.stl)
- [dynamixel_2r/assets/dc08_m01_dummy.stl](dynamixel_2r/assets/dc08_m01_dummy.stl)
- [dynamixel_2r/assets/first_segment_mix.stl](dynamixel_2r/assets/first_segment_mix.stl)
- [dynamixel_2r/assets/hn05_i101.stl](dynamixel_2r/assets/hn05_i101.stl)
- [dynamixel_2r/assets/mid_part.stl](dynamixel_2r/assets/mid_part.stl)
- [dynamixel_2r/assets/sw_mx64_segment.stl](dynamixel_2r/assets/sw_mx64_segment.stl)
- [dynamixel_2r/assets/weight_985.stl](dynamixel_2r/assets/weight_985.stl)
- [franka_emika_panda/mjx_hand.xml](franka_emika_panda/mjx_hand.xml)
- [franka_fr3_v2/LICENSE](franka_fr3_v2/LICENSE)
- [i2rt_yam/CHANGELOG.md](i2rt_yam/CHANGELOG.md)
- [i2rt_yam/README.md](i2rt_yam/README.md)
- [i2rt_yam/assets/linear_4310/d405_wrist_linear_4310.stl](i2rt_yam/assets/linear_4310/d405_wrist_linear_4310.stl)
- [i2rt_yam/assets/linear_4310/gripper.stl](i2rt_yam/assets/linear_4310/gripper.stl)
- [i2rt_yam/assets/linear_4310/tip_left.stl](i2rt_yam/assets/linear_4310/tip_left.stl)
- [i2rt_yam/assets/linear_4310/tip_right.stl](i2rt_yam/assets/linear_4310/tip_right.stl)
- [i2rt_yam/scene_linear_4310.xml](i2rt_yam/scene_linear_4310.xml)
- [i2rt_yam/yam.xml](i2rt_yam/yam.xml)
- [i2rt_yam/yam_linear_4310.png](i2rt_yam/yam_linear_4310.png)
- [i2rt_yam/yam_linear_4310.xml](i2rt_yam/yam_linear_4310.xml)
- [low_cost_robot_arm/low_cost_robot_arm.xml](low_cost_robot_arm/low_cost_robot_arm.xml)
- [low_cost_robot_arm/scene.xml](low_cost_robot_arm/scene.xml)
- [robotstudio_so101/CHANGELOG.md](robotstudio_so101/CHANGELOG.md)
- [robotstudio_so101/LICENSE](robotstudio_so101/LICENSE)
- [robotstudio_so101/README.md](robotstudio_so101/README.md)
- [robotstudio_so101/assets/base_motor_holder_so101_v1.stl](robotstudio_so101/assets/base_motor_holder_so101_v1.stl)
- [robotstudio_so101/assets/base_so101_v2.stl](robotstudio_so101/assets/base_so101_v2.stl)
- [robotstudio_so101/assets/motor_holder_so101_base_v1.stl](robotstudio_so101/assets/motor_holder_so101_base_v1.stl)
- [robotstudio_so101/assets/motor_holder_so101_wrist_v1.stl](robotstudio_so101/assets/motor_holder_so101_wrist_v1.stl)
- [robotstudio_so101/assets/moving_jaw_so101_gripper_part0_v1.stl](robotstudio_so101/assets/moving_jaw_so101_gripper_part0_v1.stl)
- [robotstudio_so101/assets/moving_jaw_so101_gripper_part1_v1.stl](robotstudio_so101/assets/moving_jaw_so101_gripper_part1_v1.stl)
- [robotstudio_so101/assets/moving_jaw_so101_gripper_v1.stl](robotstudio_so101/assets/moving_jaw_so101_gripper_v1.stl)
- [robotstudio_so101/so101.xml](robotstudio_so101/so101.xml)
- [toddlerbot_2xc/README.md](toddlerbot_2xc/README.md)
- [toddlerbot_2xm/README.md](toddlerbot_2xm/README.md)
- [trossen_vx300s/LICENSE](trossen_vx300s/LICENSE)
- [trossen_vx300s/README.md](trossen_vx300s/README.md)
- [trossen_vx300s/assets/interbotix_black.png](trossen_vx300s/assets/interbotix_black.png)
- [trossen_vx300s/assets/vx300s_10_gripper_finger.stl](trossen_vx300s/assets/vx300s_10_gripper_finger.stl)
- [trossen_vx300s/assets/vx300s_1_base.stl](trossen_vx300s/assets/vx300s_1_base.stl)
- [trossen_vx300s/assets/vx300s_2_shoulder.stl](trossen_vx300s/assets/vx300s_2_shoulder.stl)
- [trossen_vx300s/assets/vx300s_3_upper_arm.stl](trossen_vx300s/assets/vx300s_3_upper_arm.stl)
- [trossen_vx300s/assets/vx300s_4_upper_forearm.stl](trossen_vx300s/assets/vx300s_4_upper_forearm.stl)
- [trossen_vx300s/assets/vx300s_5_lower_forearm.stl](trossen_vx300s/assets/vx300s_5_lower_forearm.stl)
- [trossen_wx250s/LICENSE](trossen_wx250s/LICENSE)
- [trossen_wx250s/README.md](trossen_wx250s/README.md)
- [trossen_wx250s/assets/interbotix_black.png](trossen_wx250s/assets/interbotix_black.png)
- [trossen_wx250s/assets/wx250s_10_gripper_finger.stl](trossen_wx250s/assets/wx250s_10_gripper_finger.stl)
- [trossen_wx250s/assets/wx250s_11_ar_tag.stl](trossen_wx250s/assets/wx250s_11_ar_tag.stl)
- [trossen_wx250s/assets/wx250s_1_base.stl](trossen_wx250s/assets/wx250s_1_base.stl)
- [trossen_wx250s/assets/wx250s_2_shoulder.stl](trossen_wx250s/assets/wx250s_2_shoulder.stl)
- [trossen_wx250s/assets/wx250s_3_upper_arm.stl](trossen_wx250s/assets/wx250s_3_upper_arm.stl)
- [trossen_wx250s/assets/wx250s_4_upper_forearm.stl](trossen_wx250s/assets/wx250s_4_upper_forearm.stl)
- [trossen_wxai/README.md](trossen_wxai/README.md)
- [trossen_wxai/create_biarm.py](trossen_wxai/create_biarm.py)
- [trossen_wxai/scene.xml](trossen_wxai/scene.xml)
- [trossen_wxai/wxai_follower.xml](trossen_wxai/wxai_follower.xml)
- [trossen_wxai/wxai_follower_biarm.xml](trossen_wxai/wxai_follower_biarm.xml)
- [trs_so_arm100/CHANGELOG.md](trs_so_arm100/CHANGELOG.md)
- [trs_so_arm100/scene.xml](trs_so_arm100/scene.xml)
- [trs_so_arm100/so_arm100.png](trs_so_arm100/so_arm100.png)
- [trs_so_arm100/so_arm100.xml](trs_so_arm100/so_arm100.xml)
- [unitree_z1/README.md](unitree_z1/README.md)
- [unitree_z1/scene.xml](unitree_z1/scene.xml)
- [unitree_z1/z1.png](unitree_z1/z1.png)
- [unitree_z1/z1.xml](unitree_z1/z1.xml)

</details>



This page covers the implementation details, XML configurations, and derivation workflows for the low-cost hobbyist and lightweight research manipulator arms in the MuJoCo Menagerie repository. This category includes open-source 3D-printed/servo-driven arms (such as the SO-ARM100 variants and generic low-cost arms), testbench setups (Dynamixel 2R), and advanced lightweight research arms (I2RT YAM, Trossen WXAI, ARX L5, and Unitree Z1).

---

## 1. SO-ARM100 Variants (`robotstudio_so101`, `trs_so_arm100`)

The SO-ARM100 open-source arm is represented by variants such as `robotstudio_so101` (`robotstudio_so101/so101.xml`) and `trs_so_arm100`. These models simulate low-cost hobby servos (specifically Waveshare STS3215 serial bus servos) used heavily in imitation learning and teleoperation data-collection frameworks (e.g., LeRobot).

### Simulation Options and Servo Classes
The model configures the `implicitfast` integrator with an elliptical friction cone and custom damping profiles to handle the compliance and backlash typical of cheap gearboxes [robotstudio_so101/so101.xml:1-45]():

```xml
<mujoco model="so101">
  <option integrator="implicitfast" timestep="0.005" cone="elliptic" iterations="10" ls_iterations="20" impratio="10"/>
  <compiler angle="radian" meshdir="assets" autolimits="true"/>
  ...
</mujoco>
```

Joints use the `sts3215` default class, assigning specific damping, friction loss, and position gains (`kp`, `kv`, `forcerange`) [robotstudio_so101/so101.xml:31-39]():

```xml
<default class="sts3215">
  <geom contype="0" conaffinity="0"/>
  <joint damping="0.60" frictionloss="0.052" armature="0.028"/>
  <position kp="998.22" kv="2.731" forcerange="-2.94 2.94"/>
</default>
```

Sources: [robotstudio_so101/so101.xml:1-45](), [robotstudio_so101/CHANGELOG.md:1-15]()

---

## 2. Trossen WXAI and Bi-Arm Generation (`trossen_wxai`)

The Trossen WXAI package models the Interbotix/Trossen research arms. It provides a single-arm XML (`trossen_wxai/wxai_follower.xml`) and a Python utility to programmatically synthesize a dual-arm setup (`trossen_wxai/create_biarm.py`).

### Bi-Arm Pipeline (`create_biarm.py`)
The bi-arm generator loads the single-arm model via `mujoco.MjSpec`, strips out non-transferable constraints, duplicates the spec with designated spatial offsets, and injects custom equality constraints for the gripper parallel linkage.

```mermaid
graph TD
  A["SingleArmSpec: wxai_follower.xml"] --> B["mujoco.MjSpec.from_file"]
  B --> C["Extract and Strip Excludes/Equalities"]
  C --> D["Clone into left_spec and right_spec"]
  D --> E["Attach to biarm_spec with Prefixes ('left/', 'right/')"]
  E --> F["Inject Gripper Joint Equality Constraints"]
  F --> G["Output: wxai_follower_biarm.xml"]

  sub-sections
    style A fill:none
    style G fill:none
```

### Key Python Logic for Bi-Arm Assembly
The script uses `mujoco.MjSpec.attach` to merge two independent arm specifications onto spatial attachment sites [trossen_wxai/create_biarm.py:50-80]():

```python
  # Create bi-arm spec
  biarm_spec = mujoco.MjSpec()
  biarm_spec.modelname = 'wxai_biarm'
  ...
  # Add sites for attachment
  left_site = biarm_spec.worldbody.add_site(
      name='left_attach', pos=LEFT_POS, quat=LEFT_QUAT
  )
  right_site = biarm_spec.worldbody.add_site(
      name='right_attach', pos=RIGHT_POS, quat=RIGHT_QUAT
  )

  # Attach arms
  biarm_spec.attach(arm_spec_left, site=left_site, prefix='left/')
  biarm_spec.attach(arm_spec_right, site=right_site, prefix='right/')
```

Sources: [trossen_wxai/wxai_follower.xml:1-20](), [trossen_wxai/create_biarm.py:1-121](), [trossen_wxai/README.md:1-34]()

---

## 3. I2RT YAM (`i2rt_yam`)

The I2RT YAM model (`i2rt_yam/yam_linear_4310.xml`) features high-performance brushless actuators (CubeMars DM4340 and DM4310) and a linear gripper (`linear_4310`) equipped with an Intel RealSense D405 wrist camera [i2rt_yam/CHANGELOG.md:1-19](), [i2rt_yam/yam_linear_4310.xml:1-42]():

```xml
<default class="yam">
  <position inheritrange="1"/>
  <joint frictionloss="0.1" axis="0 0 1"/>
  <default class="dm4340">
    <joint armature="0.032"/>
    <position kp="80" kv="5" forcerange="-28 28"/>
  </default>
  <default class="dm4310">
    <joint armature="0.0018"/>
    <position kp="10" kv="1.5" forcerange="-10 10"/>
  </default>
  <default class="finger">
    <!-- Rail travel: 0 to 0.0475 m, with 5 mm squeeze extension past closed -->
    <joint type="slide" axis="0 0 -1" range="-0.005 0.0475" armature="0.1" frictionloss="0.1"/>
    <position ctrlrange="-0.005 0.0475" kp="2000" kv="150" forcerange="-100 100" inheritrange="0"/>
  </default>
</default>
```

Sources: [i2rt_yam/CHANGELOG.md:1-19](), [i2rt_yam/yam_linear_4310.xml:1-42]()

---

## 4. Dynamixel 2R and Generic Low-Cost Arms

The `dynamixel_2r` package provides a 2R testbench arm featuring MX-106 and MX-64 Dynamixel actuators [dynamixel_2r/README.md:1-27](). Derived via `onshape-to-robot` from an Onshape CAD assembly, it serves as a testbed for advanced friction identification and motor parameter tuning.

Similarly, `low_cost_robot_arm` (`low_cost_robot_arm/low_cost_robot_arm.xml`) provides a lightweight hobbyist arm model intended for imitation learning research.

Sources: [dynamixel_2r/README.md:1-27]()

---

## 5. Natural Language to Code Entity Mapping

The following diagram maps natural language descriptions of the low-cost and research arm variants to their underlying code entities (XML files, build scripts, and configurations) in the repository.

```mermaid
graph TD
  sub-name["Natural Language Names"]
  sub-code["Code Entities"]

  SOARM["SO-ARM100 / SO101"] --> SOXML["robotstudio_so101/so101.xml"]
  WXAI["Trossen WXAI Single & Bi-Arm"] --> WXFILES["trossen_wxai/wxai_follower.xml & create_biarm.py"]
  YAM["I2RT YAM Pro"] --> YAMXML["i2rt_yam/yam_linear_4310.xml"]
  DYN["Dynamixel 2R Testbench"] --> DYNREADME["dynamixel_2r/README.md & config.json"]
  LCR["Low Cost Robot Arm"] --> LCRXML["low_cost_robot_arm/low_cost_robot_arm.xml"]
  ARX["ARX L5 Arm"] --> ARXXML["arx_l5/arx_l5.xml"]
  Z1["Unitree Z1 Arm"] --> Z1XML["unitree_z1/z1.xml"]

  style SOARM fill:none
  style WXAI fill:none
  style YAM fill:none
  style DYN fill:none
  style LCR fill:none
  style ARX fill:none
  style Z1 fill:none
```

Sources: [robotstudio_so101/so101.xml:1-10](), [trossen_wxai/wxai_follower.xml:1-10](), [trossen_wxai/create_biarm.py:1-25](), [i2rt_yam/yam_linear_4310.xml:1-10](), [dynamixel_2r/README.md:1-20]()

---

# Page: Grippers and Hands

# Grippers and Hands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [robotiq_2f85_v4/2f85.png](robotiq_2f85_v4/2f85.png)
- [robotiq_2f85_v4/2f85.xml](robotiq_2f85_v4/2f85.xml)
- [robotiq_2f85_v4/LICENSE](robotiq_2f85_v4/LICENSE)
- [robotiq_2f85_v4/README.md](robotiq_2f85_v4/README.md)
- [robotiq_2f85_v4/assets/base.stl](robotiq_2f85_v4/assets/base.stl)
- [robotiq_2f85_v4/assets/base_coupling.stl](robotiq_2f85_v4/assets/base_coupling.stl)
- [robotiq_2f85_v4/assets/c-a01-85-open.stl](robotiq_2f85_v4/assets/c-a01-85-open.stl)
- [robotiq_2f85_v4/assets/coupler.stl](robotiq_2f85_v4/assets/coupler.stl)
- [robotiq_2f85_v4/assets/driver.stl](robotiq_2f85_v4/assets/driver.stl)
- [robotiq_2f85_v4/assets/follower.stl](robotiq_2f85_v4/assets/follower.stl)

</details>



This page provides a high-level overview of the end-effector models available in the MuJoCo Menagerie repository, ranging from simple parallel industrial grippers to complex anthropomorphic multi-finger dexterous hands. Because this is a parent documentation page, detailed descriptions of specific robot platforms are delegated to dedicated child pages. 

For technical details regarding individual systems, see the child pages:
- [ALOHA Bimanual System](#5.1)
- [Shadow Hand and Shadow DexEE](#5.2)
- [LEAP Hand](#5.3)
- [Robotiq 2F85 Gripper](#5.4)
- [Sharpa Wave Tactile Hand](#5.5)
- [Other Hands and Grippers](#5.6)

---

## End-Effector Taxonomy and Code Mapping

The repository organizes end-effectors by their mechanical architecture and control complexity. Parallel grippers typically utilize a 1-DOF linkage or direct linear drive coupled via equality constraints or tendons, whereas dexterous hands feature high-dimensional joint hierarchies requiring specialized solvers and implicit integrators.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ParallelGripper["Parallel Industrial Grippers"]
        DexterousHand["Multi-Finger Dexterous Hands"]
        BimanualSystem["Bimanual End-Effector Set"]
    end

    subgraph "Code Entity Space"
        RobotiqModel["robotiq_2f85_v4/2f85.xml"]
        LeapModel["leap_hand/right_hand.xml"]
        ShadowModel["shadow_hand/right_hand.xml"]
        AlohaModel["aloha/aloha.xml"]
    end

    ParallelGripper --> RobotiqModel
    DexterousHand --> LeapModel
    DexterousHand --> ShadowModel
    BimanualSystem --> AlohaModel

    classDef default stroke-width:1px
```
Sources: [robotiq_2f85_v4/2f85.xml](), [leap_hand/right_hand.xml](), [shadow_hand/right_hand.xml]()

---

## Summary of End-Effector Models

### ALOHA Bimanual System
The ALOHA bimanual setup integrates custom single-DoF parallel grippers at the end of dual 6-DoF arms. Finger motion is synchronized using equality constraints and tendon definitions within the system architecture.
For details, see [ALOHA Bimanual System](#5.1).
Sources: [aloha/aloha.xml]()

### Shadow Hand and Shadow DexEE
The Shadow Hand models provide highly articulated anthropomorphic end-effectors with 22 degrees of freedom, featuring complex tendon routings and detailed contact geometries for dexterous manipulation.
For details, see [Shadow Hand and Shadow DexEE](#5.2).
Sources: [shadow_hand/right_hand.xml]()

### LEAP Hand
The LEAP Hand models (`right_hand.xml` and `left_hand.xml`) provide anthropomorphic 16-DoF configurations derived from public URDF files. They implement specialized joint classes (`mcp`, `rot`, `pip`, `dip`) and position actuators [leap_hand/right_hand.xml:46-133]().
For details, see [LEAP Hand](#5.3).
Sources: [leap_hand/right_hand.xml](), [leap_hand/README.md]()

### Robotiq 2F85 Gripper
The Robotiq 2F85 v4 gripper uses a 4-bar linkage mechanism driven by a single motor tendon. It defines default classes for driver, follower, and spring link elements, alongside custom collision boxes (`pad_box1`, `pad_box2`) for finger pads [robotiq_2f85_v4/2f85.xml:23-54]().
For details, see [Robotiq 2F85 Gripper](#5.4).
Sources: [robotiq_2f85_v4/2f85.xml](), [robotiq_2f85_v4/README.md]()

### Sharpa Wave Tactile Hand
The Sharpa Wave hand models a 22-DoF anthropomorphic system equipped with elastomer tactile pads, supported by automated asset mirroring pipelines (`make_right.py`).
For details, see [Sharpa Wave Tactile Hand](#5.5).
Sources: [leap_hand/README.md]()

### Other Hands and Grippers
Includes alternative end-effectors such as the Wonik Allegro, Tetheria Aero Hand Open, UMI gripper, Unitree Z1 gripper, and the Franka hand module.
For details, see [Other Hands and Grippers](#5.6).
Sources: [robotiq_2f85_v4/2f85.xml]()

---

## Shared Contact, Friction, and Simulation Modeling

Accurate simulation of end-effectors requires careful tuning of constraint parameters, friction cones, and integrators. Most complex hands and grippers configure elliptic friction cones and high impedance ratios (`impratio`) to handle multi-contact grasping stability.

```mermaid
graph TD
    subgraph "Physics Options & Solvers"
        Option["mujoco option\n- cone=elliptic\n- impratio=100\n- integrator=implicitfast"]
        Defaults["mujoco default\n- geom solimp/solref\n- joint damping/frictionloss\n- position kp/kv"]
        Geom["Geom Classes\n- collision (group 3)\n- visual (group 2)\n- high friction fingertips"]
    end

    Option --> Defaults
    Defaults --> Geom

    classDef default stroke-width:1px
```
Sources: [leap_hand/right_hand.xml:3-44](), [robotiq_2f85_v4/2f85.xml:4-54]()

---

# Page: ALOHA Bimanual System

# ALOHA Bimanual System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aloha/README.md](aloha/README.md)
- [aloha/aloha.xml](aloha/aloha.xml)
- [aloha/filtered_cartesian_actuators.xml](aloha/filtered_cartesian_actuators.xml)
- [aloha/joint_position_actuators.xml](aloha/joint_position_actuators.xml)
- [aloha/keyframe_ctrl.xml](aloha/keyframe_ctrl.xml)
- [aloha/keyframe_no_act.xml](aloha/keyframe_no_act.xml)
- [aloha/mjx_aloha.patch](aloha/mjx_aloha.patch)
- [aloha/mjx_filtered_cartesian_actuators.patch](aloha/mjx_filtered_cartesian_actuators.patch)
- [aloha/mjx_scene.patch](aloha/mjx_scene.patch)
- [aloha/scene.xml](aloha/scene.xml)

</details>



This document provides detailed technical documentation of the ALOHA Bimanual System as implemented in the MuJoCo Menagerie repository (`aloha/`) [aloha/README.md:1-12](). It covers the bimanual robot model structure, components, actuation systems, and simulation configurations.

Sources: [aloha/README.md:1-12]()

## 1. System Overview

The ALOHA Bimanual System is a dual-arm robotic platform consisting of two Trossen ViperX 300 6DOF arms arranged in a face-to-face configuration, with custom grippers for manipulation tasks [aloha/README.md:10-13](). The model requires MuJoCo 3.1.1 or later [aloha/README.md:3-4]() and includes:

- Two identical 6-DOF robot arms (`left/` and `right/`) derived from `trossen_vx300s` [aloha/README.md:19-21]()
- Custom grippers with specialized finger designs [aloha/README.md:21-23]()
- Multiple simulated cameras (`teleoperator_pov`, `collaborator_pov`, `wrist_cam_left`, `wrist_cam_right`, `overhead_cam`, `worms_eye_cam`) matching Intel RealSense D405 specifications [aloha/README.md:28-29](), [aloha/aloha.xml:96-97](), [aloha/scene.xml:38-41]()
- Multiple actuation files (`joint_position_actuators.xml`, `filtered_cartesian_actuators.xml`) [aloha/joint_position_actuators.xml:1-19](), [aloha/filtered_cartesian_actuators.xml:37-65]()
- Modeled mounting frame and table environment (`scene.xml`) [aloha/README.md:27-28](), [aloha/scene.xml:1-92]()

### System Architecture Diagram

```mermaid
graph TD
    subgraph "ALOHA_System_Architecture"
        alohaXML["aloha/aloha.xml"] --> leftBase["left/base_link"]
        alohaXML --> rightBase["right/base_link"]
        alohaXML --> actSys["Actuation XMLs"]
        sceneXML["aloha/scene.xml"] --> env["Table and Extrusion Frame"]
        
        leftBase --> leftJoints["Waist, Shoulder, Elbow, Roll, Wrist Joints"]
        rightBase --> rightJoints["Waist, Shoulder, Elbow, Roll, Wrist Joints"]
        
        actSys --> posAct["aloha/joint_position_actuators.xml"]
        actSys --> cartAct["aloha/filtered_cartesian_actuators.xml"]
        
        sceneXML --> cams["overhead_cam & worms_eye_cam"]
    end
```

Sources: [aloha/aloha.xml:1-296](), [aloha/scene.xml:1-92](), [aloha/README.md:1-29]()

## 2. Model Components and Structure

The ALOHA model consists of two mirrored ViperX 300 robot arms with a kinematic chain defined in `aloha/aloha.xml` [aloha/README.md:19-21]().

### 2.1 Kinematic Chain & Code Entities

```mermaid
graph TD
    subgraph "Kinematic_Tree_Code_Mapping"
        root["aloha.xml worldbody"] --> leftBaseBody["body name=left/base_link"]
        leftBaseBody --> shoulderLink["body name=left/shoulder_link"]
        shoulderLink --> upperArmLink["body name=left/upper_arm_link"]
        upperArmLink --> upperForearm["body name=left/upper_forearm_link"]
        upperForearm --> lowerForearm["body name=left/lower_forearm_link"]
        lowerForearm --> wristLink["body name=left/wrist_link"]
        wristLink --> gripperBase["body name=left/gripper_base"]
        gripperBase --> leftFingerLink["body name=left/left_finger_link"]
        gripperBase --> rightFingerLink["body name=left/right_finger_link"]
    end
```

Sources: [aloha/aloha.xml:99-195]()

### 2.2 Joint Configuration

The ALOHA system defines default joint classes and limits in `aloha/aloha.xml`:

| Joint Class / Type | Joint Name Pattern | Axis | Range | Actuator Force Range | Description |
|--------------------|-------------------|------|-------|----------------------|-------------|
| `waist` | `{left/right}/waist` | `0 0 1` | `-3.14158 3.14158` | `-35 35` | Base rotation |
| `shoulder` | `{left/right}/shoulder` | `0 1 0` | `-1.85005 1.25664` | `-144 144` | Shoulder pitch |
| `elbow` | `{left/right}/elbow` | `0 1 0` | `-1.76278 1.6057` | `-59 59` | Elbow pitch |
| `forearm_roll` | `{left/right}/forearm_roll` | `1 0 0` | `-3.14158 3.14158` | `-22 22` | Forearm roll |
| `wrist_angle` | `{left/right}/wrist_angle` | `0 1 0` | `-1.8675 2.23402` | `-35 35` | Wrist pitch |
| `wrist_rotate` | `{left/right}/wrist_rotate` | `1 0 0` | `-3.14158 3.14158` | `-35 35` | Wrist roll |
| `finger` | `{left/right}/{left/right}_finger` | `0 0 -1` | `0 0.041` (joint) / `0.002 0.037` (ctrl) | — | Linear slide fingers |

Sources: [aloha/aloha.xml:23-82]()

### 2.3 Gripper Mechanism

The ALOHA system features custom grippers where fingers move along a linear rail (`type="slide"` with `armature="0.243"` and `damping="40"`):
- Joint range `0 0.041` meters represents physical rail limits [aloha/aloha.xml:64-67]().
- Control range `0.002 0.037` meters represents software-enforced limits from real robot calibration [aloha/aloha.xml:71-73]().
- Equality constraints or synchronization are managed via model configuration.

Sources: [aloha/aloha.xml:51-82]()

## 3. Actuation Systems

The repository provides modular actuation files that can be included alongside `aloha/aloha.xml`.

### 3.1 Joint Position Actuators

Defined in `aloha/joint_position_actuators.xml`, this file sets up direct position control for all 14 joints (7 per arm) [aloha/joint_position_actuators.xml:1-19]():
- Maps `<position>` elements directly to joint names such as `left/waist`, `left/shoulder`, and `left/gripper` [aloha/joint_position_actuators.xml:3-17]().

Sources: [aloha/joint_position_actuators.xml:1-19]()

### 3.2 Filtered Cartesian Actuators

Defined in `aloha/filtered_cartesian_actuators.xml`, this file configures Cartesian space control using MuJoCo's `dyntype="filterexact"` general actuators [aloha/filtered_cartesian_actuators.xml:1-66]():
- Uses actuation center sites `left/actuation_center` and `right/actuation_center` [aloha/filtered_cartesian_actuators.xml:33-34]().
- Defines Cartesian axes (`X`, `Y`, `Z`, `RX`, `RY`, `RZ`) and gripper actuation (`finger`) for each arm [aloha/filtered_cartesian_actuators.xml:37-64]().

Sources: [aloha/filtered_cartesian_actuators.xml:1-66]()

## 4. Sensor Configuration

Camera intrinsics match the Intel RealSense D405 specification (focal length `1.93e-3`, sensor size `3896e-6` by `2140e-6`) [aloha/README.md:28-29]():
- `teleoperator_pov` and `collaborator_pov` in `aloha.xml` [aloha/aloha.xml:96-97]()
- `wrist_cam_left` and `wrist_cam_right` mounted on gripper bodies [aloha/aloha.xml:58-59](), [aloha/aloha.xml:94-95]()
- `overhead_cam` and `worms_eye_cam` defined in `scene.xml` [aloha/scene.xml:38-41]()

Sources: [aloha/aloha.xml:96-99](), [aloha/scene.xml:38-41](), [aloha/README.md:28-29]()

## 5. MJX Compatibility and Patches

MJX-optimized variants are supplied through patch files (`aloha/mjx_aloha.patch`, `aloha/mjx_scene.patch`, and `aloha/mjx_filtered_cartesian_actuators.patch`).

### 5.1 Patch Details & Code Mapping

```mermaid
graph TD
    subgraph "MJX_Patch_Workflow"
        patchAloha["aloha/mjx_aloha.patch"] --> modAloha["mjx_aloha.xml\n- Primitive capsule colliders\n- Adjusted PD gains\n- Modified mesh hull vertex limit"]
        patchScene["aloha/mjx_scene.patch"] --> modScene["mjx_scene.xml\n- max_contact_points = 12\n- timestep = 0.005\n- Simplified table plane collision"]
        patchCart["aloha/mjx_filtered_cartesian_actuators.patch"] --> modCart["mjx_filtered_cartesian_actuators.xml\n- Adjusted filter parameters\n- Tuned gainprm"]
    end
```

Sources: [aloha/mjx_aloha.patch:1-132](), [aloha/mjx_scene.patch:1-40](), [aloha/mjx_filtered_cartesian_actuators.patch:1-35]()

## 6. Usage Examples and Keyframes

Keyframes are provided to initialize simulation poses without requiring external control scripts:
- `aloha/keyframe_ctrl.xml` and `aloha/keyframe_no_act.xml` define the `neutral_pose` keyframe with preset `qpos` and `ctrl` values for both arms [aloha/keyframe_ctrl.xml:1-6](), [aloha/keyframe_no_act.xml:1-5]().

Sources: [aloha/keyframe_ctrl.xml:1-6](), [aloha/keyframe_no_act.xml:1-5]()

## 7. Licensing and Citation

The model is released under the BSD-3-Clause License [aloha/README.md:31-33](). Academic usage should cite the ALOHA 2 technical overview [aloha/README.md:35-46]().

Sources: [aloha/README.md:31-46]()

---

# Page: Shadow Hand and Shadow DexEE

# Shadow Hand and Shadow DexEE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agility_cassie/cassie.xml](agility_cassie/cassie.xml)
- [anybotics_anymal_b/anymal_b.xml](anybotics_anymal_b/anymal_b.xml)
- [anybotics_anymal_c/anymal_c.xml](anybotics_anymal_c/anymal_c.xml)
- [franka_emika_panda/hand.xml](franka_emika_panda/hand.xml)
- [franka_emika_panda/panda.xml](franka_emika_panda/panda.xml)
- [franka_emika_panda/panda_nohand.xml](franka_emika_panda/panda_nohand.xml)
- [robotiq_2f85/2f85.xml](robotiq_2f85/2f85.xml)
- [robotiq_2f85/scene.xml](robotiq_2f85/scene.xml)
- [shadow_dexee/README.md](shadow_dexee/README.md)
- [shadow_dexee/shadow_dexee.xml](shadow_dexee/shadow_dexee.xml)
- [shadow_hand/keyframes.xml](shadow_hand/keyframes.xml)
- [shadow_hand/left_hand.xml](shadow_hand/left_hand.xml)
- [shadow_hand/right_hand.xml](shadow_hand/right_hand.xml)
- [shadow_hand/shadow_hand.png](shadow_hand/shadow_hand.png)
- [unitree_a1/a1.xml](unitree_a1/a1.xml)

</details>



## Purpose and Scope

This document provides detailed technical documentation for the Shadow Hand family of models and the Shadow DexEE model included in the MuJoCo Menagerie. It covers model structures, joint systems, actuation methods, collision handling, keyframes, and extension-based PID control configurations for both the classic Shadow Hand (left and right variants) and the modern Shadow DexEE model.

Sources: [shadow_hand/left_hand.xml:1-316](), [shadow_hand/right_hand.xml:1-317](), [shadow_dexee/README.md:1-35](), [shadow_dexee/shadow_dexee.xml:1-397]()

---

## 1. Shadow Hand (Left and Right Variants)

The Shadow Hand is a highly dexterous anthropomorphic robotic hand with 24 degrees of freedom (DoF) closely mimicking human hand capabilities. It is available in right (`right_hand.xml`) and left (`left_hand.xml`) variants.

### Body Hierarchy

The model follows a biomimetic structure with a hierarchical arrangement of bodies, linking the forearm, wrist, palm, and five digits (thumb, index, middle, ring, and little finger).

```mermaid
graph TD
    subgraph "Shadow Hand Hierarchy"
        Forearm["lh_forearm / rh_forearm"] --> Wrist["lh_wrist / rh_wrist"]
        Wrist --> Palm["lh_palm / rh_palm"]
        
        Palm --> FF["ffknuckle (Index)"]
        Palm --> MF["mfknuckle (Middle)"]
        Palm --> RF["rfknuckle (Ring)"]
        Palm --> LF["lfmetacarpal (Little)"]
        Palm --> TH["thbase (Thumb)"]
        
        FF --> FFP["ffproximal"]
        FFP --> FFM["ffmiddle"]
        FFM --> FFD["ffdistal"]
        
        TH --> THP["thproximal"]
        THP --> THH["thhub"]
        THH --> THM["thmiddle"]
        THM --> THD["thdistal"]
    end
```

Sources: [shadow_hand/left_hand.xml:96-140](), [shadow_hand/right_hand.xml:96-140]()

### Joint System and Tendons

The Shadow Hand features 24 DoF managed across wrist, thumb, and finger joints, augmented by tendon coupling for the middle and distal phalanges (`FFJ0`, `MFJ0`, `RFJ0`, `LFJ0`).

```mermaid
graph TD
    subgraph "Joint and Tendon Architecture"
        Wrist["Wrist Joints: WRJ1, WRJ2"] --> ActW["Position Actuators (kp=8 to 10)"]
        Thumb["Thumb Joints: THJ1-THJ5"] --> ActT["Thumb Position Actuators"]
        Fingers["Finger Joints: J4, J3, J2, J1"] --> ActF["Finger Actuators"]
        Fingers --> Tendons["Tendon Coupling: FFJ0, MFJ0, RFJ0, LFJ0"]
        Tendons --> Coupled["Couples J2 (middle) and J1 (distal)"]
    end
```

Sources: [shadow_hand/left_hand.xml:6-74](), [shadow_hand/left_hand.xml:275-316]()

### Keyframes

The model definition includes predefined keyframes (such as home or rest poses) to initialize simulation states cleanly.

Sources: [shadow_hand/keyframes.xml:1-28]()

---

## 2. Shadow DexEE Model

The Shadow DexEE (`shadow_dexee.xml`) is a simplified, highly optimized robot description of the modern Shadow Dexterous End-Effector (DEX-EE) developed by the Shadow Robot Company. It requires MuJoCo 3.1.7 or later.

### Overview and Architecture

The DexEE model features specialized collision classes (`finger/collision_soft` and `finger/collision_hard`) and integrates external PID controller plugins via MuJoCo's `<extension>` mechanism.

```mermaid
graph TD
    subgraph "Shadow DexEE Architecture"
        Root["hand_base (gravcomp=1)"] --> F0["F0/finger_base"]
        F0 --> J0["F0/J0 (Axis 0 0 -1)"]
        F0 --> Plugins["Extension Plugins: mujoco.pid"]
        
        Plugins --> InstJ0["actuator_J0 (kp=2.8, ki=4.0, kd=0.03)"]
        Plugins --> InstJ1["actuator_J1 (kp=2.5, ki=3.0, kd=0.02)"]
        Plugins --> InstJ2["actuator_J2 (kp=1.1, ki=3.0, kd=0.01)"]
        Plugins --> InstJ3["actuator_J3 (kp=0.6, ki=3.0, kd=0.008)"]
    end
```

Sources: [shadow_dexee/README.md:1-35](), [shadow_dexee/shadow_dexee.xml:56-93]()

### Soft and Hard Collision Classes

The default collision properties define specific contact parameters (`solref`, `friction`, `condim`) for soft and hard tactile contact regions on the fingers:

- `finger/collision_soft`: Uses `condim="6"`, `friction="1 0.005 0.0001"`, and `solref="-2500 -100"`.
- `finger/collision_hard`: Uses `condim="4"`, `friction="1 0.001 2e-05"`, and `solref="-7000 -167"`.

Sources: [shadow_dexee/shadow_dexee.xml:11-19]()

---

## 3. Comparison of Shadow Models

| Feature | Shadow Hand (Left/Right) | Shadow DexEE |
|---------|-------------------------|--------------|
| DoF | 24 | Simplified multi-finger architecture |
| Actuation | Standard Position Actuators | Extension Plugins (`mujoco.pid`) |
| Tactile / Collision | Plastic collision meshes and boxes | Soft (`condim=6`) & Hard (`condim=4`) classes |
| MuJoCo Version | Standard compatibility | Requires MuJoCo >= 3.1.7 |

Sources: [shadow_hand/left_hand.xml:1-316](), [shadow_dexee/shadow_dexee.xml:1-93]()

---

# Page: LEAP Hand

# LEAP Hand

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leap_hand/CHANGELOG.md](leap_hand/CHANGELOG.md)
- [leap_hand/LICENSE](leap_hand/LICENSE)
- [leap_hand/README.md](leap_hand/README.md)
- [leap_hand/assets/palm_left.obj](leap_hand/assets/palm_left.obj)
- [leap_hand/assets/palm_right.obj](leap_hand/assets/palm_right.obj)
- [leap_hand/assets/thumb_mp_left.obj](leap_hand/assets/thumb_mp_left.obj)
- [leap_hand/left_hand.xml](leap_hand/left_hand.xml)
- [leap_hand/right_hand.png](leap_hand/right_hand.png)
- [leap_hand/right_hand.xml](leap_hand/right_hand.xml)
- [leap_hand/scene_left.xml](leap_hand/scene_left.xml)
- [leap_hand/scene_right.xml](leap_hand/scene_right.xml)

</details>



This page documents the LEAP Hand robotic hand model implemented in MuJoCo. The LEAP Hand (Low-cost, Efficient, and Anthropomorphic Hand) is a simplified robot description derived from the publicly available URDF files developed at Carnegie Mellon University. Both left and right hand models are included in the implementation.

## Overview

The LEAP Hand is a dexterous, anthropomorphic robotic hand designed for robot learning applications. The MuJoCo implementation provides a physics-based simulation model that enables realistic interaction with objects in a virtual environment. The hand consists of a palm, three fingers (index, middle, and ring), and a thumb, with a total of 16 joints and articulated actuators.

```mermaid
graph TD
    subgraph "LEAP Hand Model Structure"
        Palm["palm"]
        
        subgraph "Fingers"
            IF["Index Finger"]
            MF["Middle Finger"]
            RF["Ring Finger"]
            TH["Thumb"]
        end
        
        Palm --> IF
        Palm --> MF
        Palm --> RF
        Palm --> TH
        
        IF --> IF_Joints["4 Joints:\nmcp, rot, pip, dip"]
        MF --> MF_Joints["4 Joints:\nmcp, rot, pip, dip"]
        RF --> RF_Joints["4 Joints:\nmcp, rot, pip, dip"]
        TH --> TH_Joints["4 Joints:\ncmc, axl, mcp, ipl"]
    end
```

Sources: [leap_hand/README.md:1-14](), [leap_hand/right_hand.xml:1-63]()

## Model Specifications

### Naming Conventions

The LEAP Hand uses specific naming conventions for its body parts and joints:

- **Finger phalanges**: `{bs, px, md, ds}` denote base, proximal, middle, and distal phalanges
- **Thumb phalanges**: `{mp, bs, px, ds}` denote metacarpal, base, proximal, and distal phalanges
- **Finger joints**: `{mcp, rot, pip, dip}` denote metacarpophalangeal, rotational, proximal interphalangeal, and distal interphalangeal joints
- **Thumb joints**: `{cmc, axl, mcp, ipl}` denote carpometacarpal, axial, metacarpophalangeal, and interphalangeal joints

Each body and joint also follows a prefix naming convention that identifies which finger it belongs to:
- `if_` - index finger
- `mf_` - middle finger
- `rf_` - ring finger
- `th_` - thumb

Sources: [leap_hand/right_hand.xml:1-63]()

### Body Structure

The LEAP Hand consists of 16 distinct bodies organized hierarchically:

```mermaid
graph TD
    subgraph "LEAP Hand Body Hierarchy"
        Palm["palm"]
        
        IF_BS["if_bs (Index Base)"]
        IF_PX["if_px (Index Proximal)"]
        IF_MD["if_md (Index Middle)"]
        IF_DS["if_ds (Index Distal)"]
        
        MF_BS["mf_bs (Middle Base)"]
        MF_PX["mf_px (Middle Proximal)"]
        MF_MD["mf_md (Middle Middle)"]
        MF_DS["mf_ds (Middle Distal)"]
        
        RF_BS["rf_bs (Ring Base)"]
        RF_PX["rf_px (Ring Proximal)"]
        RF_MD["rf_md (Ring Middle)"]
        RF_DS["rf_ds (Ring Distal)"]
        
        TH_MP["th_mp (Thumb Metacarpal)"]
        TH_BS["th_bs (Thumb Base)"]
        TH_PX["th_px (Thumb Proximal)"]
        TH_DS["th_ds (Thumb Distal)"]
        
        Palm --> IF_BS
        Palm --> MF_BS
        Palm --> RF_BS
        Palm --> TH_MP
        
        IF_BS --> IF_PX
        IF_PX --> IF_MD
        IF_MD --> IF_DS
        
        MF_BS --> MF_PX
        MF_PX --> MF_MD
        MF_MD --> MF_DS
        
        RF_BS --> RF_PX
        RF_PX --> RF_MD
        RF_MD --> RF_DS
        
        TH_MP --> TH_BS
        TH_BS --> TH_PX
        TH_PX --> TH_DS
    end
```

Sources: [leap_hand/right_hand.xml:10-20](), [leap_hand/right_hand.xml:162-172]()

## Joint System

The LEAP Hand contains 16 actuated joints, each with specific movement ranges and parameters defined via joint class defaults:

### Finger Joints

Each finger (index, middle, ring) has four joints with the following parameters:

| Joint Type | Prefix | Axis | Range (radians) | Class Default |
|------------|--------|------|-----------------|---------------|
| MCP | `*_mcp` | `0 0 -1` | `-0.314` to `2.23` | `mcp` |
| Rotational | `*_rot` | `0 0 -1` | `-1.047` to `1.047` | `rot` |
| PIP | `*_pip` | `0 0 -1` | `-0.506` to `1.885` | `pip` |
| DIP | `*_dip` | `0 0 -1` | `-0.366` to `2.042` | `dip` |

### Thumb Joints

The thumb has a specific joint configuration, where the left hand `thumb_cmc` axis is configured oppositely (`0 0 1`) compared to the right hand (`0 0 -1`):

| Joint Type | Prefix | Axis (Right / Left) | Range (radians) | Class Default |
|------------|--------|---------------------|-----------------|---------------|
| CMC | `th_cmc` | `0 0 -1` / `0 0 1` | `-0.349` to `2.094` | `thumb_cmc` |
| Axial | `th_axl` | `0 0 -1` | `-0.349` to `2.094` | `thumb_axl` |
| MCP | `th_mcp` | `0 0 -1` | `-0.47` to `2.443` | `thumb_mcp` |
| IPL | `th_ipl` | `0 0 -1` | `-1.34` to `1.88` | `thumb_ipl` |

Sources: [leap_hand/right_hand.xml:45-78](), [leap_hand/left_hand.xml:45-78]()

## Actuators and Sensors

The LEAP Hand implementation includes position actuators and joint position sensors for each joint.

### Actuators

Position actuators are defined for each joint using default proportional gains (`kp = 3.0`) and damping (`kv = 0.01`):

```mermaid
graph LR
    subgraph "Actuator System"
        IndexAct["Index Finger Actuators"]
        MiddleAct["Middle Finger Actuators"]
        RingAct["Ring Finger Actuators"]
        ThumbAct["Thumb Actuators"]
        
        IndexAct --> IF_A1["if_mcp_act"]
        IndexAct --> IF_A2["if_rot_act"]
        IndexAct --> IF_A3["if_pip_act"]
        IndexAct --> IF_A4["if_dip_act"]
        
        MiddleAct --> MF_A1["mf_mcp_act"]
        MiddleAct --> MF_A2["mf_rot_act"]
        MiddleAct --> MF_A3["mf_pip_act"]
        MiddleAct --> MF_A4["mf_dip_act"]
        
        RingAct --> RF_A1["rf_mcp_act"]
        RingAct --> RF_A2["rf_rot_act"]
        RingAct --> RF_A3["rf_pip_act"]
        RingAct --> RF_A4["rf_dip_act"]
        
        ThumbAct --> TH_A1["th_cmc_act"]
        ThumbAct --> TH_A2["th_axl_act"]
        ThumbAct --> TH_A3["th_mcp_act"]
        ThumbAct --> TH_A4["th_ipl_act"]
    end
```

### Sensors

Joint position sensors are provided for each joint to monitor the hand's state:

```mermaid
graph LR
    subgraph "Sensor System"
        IndexSen["Index Finger Sensors"]
        MiddleSen["Middle Finger Sensors"]
        RingSen["Ring Finger Sensors"]
        ThumbSen["Thumb Sensors"]
        
        IndexSen --> IF_S1["if_mcp_sensor"]
        IndexSen --> IF_S2["if_rot_sensor"]
        IndexSen --> IF_S3["if_pip_sensor"]
        IndexSen --> IF_S4["if_dip_sensor"]
        
        MiddleSen --> MF_S1["mf_mcp_sensor"]
        MiddleSen --> MF_S2["mf_rot_sensor"]
        MiddleSen --> MF_S3["mf_pip_sensor"]
        MiddleSen --> MF_S4["mf_dip_sensor"]
        
        RingSen --> RF_S1["rf_mcp_sensor"]
        RingSen --> RF_S2["rf_rot_sensor"]
        RingSen --> RF_S3["rf_pip_sensor"]
        RingSen --> RF_S4["rf_dip_sensor"]
        
        ThumbSen --> TH_S1["th_cmc_sensor"]
        ThumbSen --> TH_S2["th_axl_sensor"]
        ThumbSen --> TH_S3["th_mcp_sensor"]
        ThumbSen --> TH_S4["th_ipl_sensor"]
    end
```

Sources: [leap_hand/right_hand.xml:108-133](), [leap_hand/right_hand.xml:135-160]()

## Physical Properties

### Collision System

The LEAP Hand model includes a sophisticated collision system that prevents unrealistic self-intersections while allowing interactions with external objects. Key exclusions filter the palm from finger bodies and prevent base fingertip interferences:

```mermaid
graph TD
    subgraph "Collision Exclusion System"
        Palm["palm"]
        Fingers["Finger Bodies"]
        Tips["Fingertips"]
        
        Palm -- "excluded" --> Fingers
        Fingers -- "collision enabled" --> Tips
        Tips -- "collision enabled" --> Palm
        
        subgraph "Base Fingertip Exclusions"
            IF_BS["if_bs"]
            MF_BS["mf_bs"]
            RF_BS["rf_bs"]
            TH_MP["th_mp"]
            
            IF_BS -- "excluded" --> MF_BS
            IF_BS -- "excluded" --> RF_BS
            MF_BS -- "excluded" --> RF_BS
            
            TH_MP -- "excluded" --> IF_BS
            TH_MP -- "excluded" --> MF_BS
            TH_MP -- "excluded" --> RF_BS
        end
    end
```

Sources: [leap_hand/right_hand.xml:80-106]()

### Friction and Contact Properties

The model uses specific friction settings and solver options to achieve realistic behavior:

- Default friction coefficient: `0.2`
- Fingertip friction coefficient (`tip`, `thumb_tip` classes): `0.5` (higher for better grasping)
- Constraint parameters: `solimp="0.999 0.999 0.001 0.0001 1"`, `solref="0.0001 1"`
- Simulation option settings: `integrator="implicitfast"`, `cone="elliptic"`, `impratio="100"`

Sources: [leap_hand/right_hand.xml:2-3](), [leap_hand/right_hand.xml:23-43]()

## Using the LEAP Hand

The LEAP Hand can be integrated into MuJoCo simulations using the scene files provided. The model requires MuJoCo 3.1.3 or later.

### Basic Usage

To use the LEAP Hand in a MuJoCo simulation:

1. Include either `right_hand.xml` or `left_hand.xml` in your model file
2. Alternatively, use the provided scene files (`scene_right.xml` or `scene_left.xml`) for quick visualization

### Example Scene File

```xml
<mujoco model="right leap hand scene">
  <include file="right_hand.xml"/>

  <visual>
    <headlight diffuse="0.6 0.6 0.6" ambient="0.3 0.3 0.3" specular="0 0 0"/>
    <rgba haze="0.15 0.25 0.35 1"/>
    <global azimuth="35" elevation="-50"/>
  </visual>

  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.3 0.5 0.7" rgb2="0 0 0" width="512" height="3072"/>
    <texture type="2d" name="groundplane" builtin="checker" mark="edge" rgb1="0.2 0.3 0.4" rgb2="0.1 0.2 0.3"
      markrgb="0.8 0.8 0.8" width="300" height="300"/>
    <material name="groundplane" texture="groundplane" texuniform="true" texrepeat="5 5" reflectance="0.2"/>
  </asset>

  <worldbody>
    <light pos="0 0 1" dir="0 0 -1" directional="true"/>
    <geom name="floor" size="0 0 0.05" type="plane" material="groundplane"/>
  </worldbody>
</mujoco>
```

Sources: [leap_hand/scene_right.xml:1-21](), [leap_hand/scene_left.xml:1-21]()

## Implementation Details

### URDF to MJCF Conversion Pipeline

The LEAP Hand was derived from publicly available URDF descriptions through a structured pipeline:

1. Start with the right/left-handed LEAP hand URDF from `dexsuite` (hashes: `2ee2f70cfd549857f56ffe13c61fa939f4cb50ba` for right; `6eeda17435d46dde5915a16fd37b248bd8bb468e` for left).
2. Process inertia matrices using Drake's `fix_inertia` tool (v. 1.30.0).
3. Inject the `<mujoco><compiler balanceinertia="true" discardvisual="false" fusestatic="false"/></mujoco>` block.
4. Load in the MuJoCo viewer and export via the "Save xml" workflow.
5. Clean up auxiliary bodies, rename body/joint tags (`palm_lower` to `palm`, `mcp_joint` to `base`, `pip` to `proximal`, `dip` to `medial`, `fingertip` to `distal`, `white_tip` to `tip`), and classify geoms, default classes, actuators, collision filters, and sensors.
6. Simplify fingertip meshes using Open3D quadric decimation (`target_number_of_triangles=100`):
    ```python
    import open3d as o3d

    mesh = o3d.io.read_triangle_mesh("tip.obj")
    mesh_smp = mesh.simplify_quadric_decimation(target_number_of_triangles=100)
    o3d.io.write_triangle_mesh("tip_smp.obj", mesh_smp)

    mesh = o3d.io.read_triangle_mesh("thumb_tip.obj")
    mesh_smp = mesh.simplify_quadric_decimation(target_number_of_triangles=100)
    o3d.io.write_triangle_mesh("thumb_tip_smp.obj", mesh_smp)
    ```

Sources: [leap_hand/README.md:18-73]()

### Asset Organization

The model's visual appearance is defined by mesh files stored in the `assets/` directory:

- Palm mesh: `palm_right.obj` or `palm_left.obj`
- Finger meshes: `base.obj`, `proximal.obj`, `medial.obj`, `distal.obj`, `tip.obj`
- Thumb meshes: `thumb_base.obj`, `thumb_proximal.obj`, `thumb_distal.obj`, `thumb_tip.obj`, and `thumb_mp_left.obj` (left variant)

These meshes are referenced in the XML assets and loaded by MuJoCo at runtime.

Sources: [leap_hand/right_hand.xml:6-20](), [leap_hand/left_hand.xml:5-20]()

## License and Attribution

The LEAP Hand model is released under the MIT License. It was originally described in the following publication:

```bibtex
@article{shaw2023leaphand,
    title = {LEAP Hand: Low-Cost, Efficient, and Anthropomorphic Hand for Robot Learning},
    author = {Shaw, Kenneth and Agarwal, Ananye and Pathak, Deepak},
    journal = {Robotics: Science and Systems (RSS)},
    year = {2023}
}
```

Sources: [leap_hand/README.md:78-93](), [leap_hand/LICENSE:1-7]()

---

# Page: Robotiq 2F85 Gripper

# Robotiq 2F85 Gripper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robotiq_2f85_v4/2f85.png](robotiq_2f85_v4/2f85.png)
- [robotiq_2f85_v4/2f85.xml](robotiq_2f85_v4/2f85.xml)
- [robotiq_2f85_v4/CHANGELOG.md](robotiq_2f85_v4/CHANGELOG.md)
- [robotiq_2f85_v4/LICENSE](robotiq_2f85_v4/LICENSE)
- [robotiq_2f85_v4/README.md](robotiq_2f85_v4/README.md)
- [robotiq_2f85_v4/assets/base.stl](robotiq_2f85_v4/assets/base.stl)
- [robotiq_2f85_v4/assets/base_coupling.stl](robotiq_2f85_v4/assets/base_coupling.stl)
- [robotiq_2f85_v4/assets/c-a01-85-open.stl](robotiq_2f85_v4/assets/c-a01-85-open.stl)
- [robotiq_2f85_v4/assets/coupler.stl](robotiq_2f85_v4/assets/coupler.stl)
- [robotiq_2f85_v4/assets/driver.stl](robotiq_2f85_v4/assets/driver.stl)
- [robotiq_2f85_v4/assets/follower.stl](robotiq_2f85_v4/assets/follower.stl)
- [robotiq_2f85_v4/mjx_2f85.xml](robotiq_2f85_v4/mjx_2f85.xml)

</details>



This document provides detailed technical documentation for the Robotiq 2F85 Gripper model (v4 revision) and its optimized MJX variant included in the MuJoCo Menagerie repository. The Robotiq 2F85 is an 85mm adaptive two-finger gripper widely used in robotics simulation and hardware deployment. This page covers the model's structural implementation, kinematic hierarchy, contact modeling, MJX adaptations, and revision history.

## Overview

The Robotiq 2F85 Gripper is a parallel gripper featuring an 85mm stroke. The MuJoCo Menagerie model (`robotiq_2f85_v4/`) implements a physics-enabled representation derived from public CAD assemblies and URDF descriptions [robotiq_2f85_v4/README.md:12-18](). It uses an explicit 4-bar linkage mechanism on both the left and right sides to simulate the adaptive grasping behavior of the physical gripper.

Sources: [robotiq_2f85_v4/README.md:10-18]()

## Model Architecture and Kinematic Structure

### Component Hierarchy and Code Entities

The gripper is rooted at the `base` body, which includes coupling geometry to attach to robot wrists [robotiq_2f85_v4/2f85.xml:59-65](). From the base, symmetric left and right 4-bar linkages branch out through driver, coupler, spring link, and follower elements.

The diagram below bridges natural language descriptions of the gripper's mechanism to the exact MJCF code entities (`body`, `joint`, and `geom` names) defined in `robotiq_2f85_v4/2f85.xml`:

```mermaid
graph TD
    subgraph "Natural Language Space"
        BaseBody["Base Body"]
        LeftDriver["Left Driver Link"]
        LeftCoupler["Left Coupler Link"]
        LeftSpringLink["Left Spring Link"]
        LeftFollower["Left Follower & Finger Pad"]
    end

    subgraph "Code Entity Space (2f85.xml)"
        XMLBase["body name='base'"]
        XMLDriver["body name='left_driver'<br/>joint name='left_driver_joint'"]
        XMLCoupler["body name='left_coupler'"]
        XMLSpring["body name='left_spring_link'<br/>joint name='left_spring_link_joint'"]
        XMLFollower["body name='left_follower'<br/>joint name='left_follower'<br/>geom name='left_pad1', 'left_pad2'"]

        XMLBase --> XMLDriver
        XMLBase --> XMLSpring
        XMLDriver --> XMLCoupler
        XMLSpring --> XMLFollower
    end

    BaseBody -.-> XMLBase
    LeftDriver -.-> XMLDriver
    LeftCoupler -.-> XMLCoupler
    LeftSpringLink -.-> XMLSpring
    LeftFollower -.-> XMLFollower
```

Sources: [robotiq_2f85_v4/2f85.xml:59-99]()

### Joint Configurations and Default Classes

The compiler and default options establish joint ranges, armatures, dampings, and limit solvers for each linkage class [robotiq_2f85_v4/2f85.xml:2-40]():

- **Driver Class**: Managed by `<default class="driver">` with joint ranges `[0, 0.9]` rad, armature `0.005`, and damping `0.1` [robotiq_2f85_v4/2f85.xml:28-30]().
- **Follower Class**: Managed by `<default class="follower">` with joint ranges `[-0.872664, 0.9]` and armature `0.001` [robotiq_2f85_v4/2f85.xml:31-33]().
- **Spring Link Class**: Managed by `<default class="spring_link">` incorporating a stiffness of `0.05`, `springref="2.62"`, and damping `0.00125` [robotiq_2f85_v4/2f85.xml:34-36]().
- **Coupler Class**: Managed by `<default class="coupler">` with joint range `[-1.57, 0]` [robotiq_2f85_v4/2f85.xml:37-39]().

Sources: [robotiq_2f85_v4/2f85.xml:2-40]()

## Contact Modeling and Collision Geometries

Contact stability in simulation relies on specialized collision classes defined under `<default class="collision">` [robotiq_2f85_v4/2f85.xml:44-54](). 

The mapping between physical contact regions and their XML definitions is outlined below:

```mermaid
graph TD
    subgraph "Contact Elements"
        VisualGeoms["Visual Meshes (Group 2)"]
        CollisionGeoms["Collision Meshes (Group 3)"]
        PrimaryPad["Primary Fingertip Pad (pad_box1)"]
        SecondaryPad["Secondary Fingertip Pad (pad_box2)"]
    end

    subgraph "MJCF Collision Parameters"
        ClassVisual["class='visual'<br/>contype='0' conaffinity='0'"]
        ClassColl["class='collision'<br/>type='mesh' group='3'"]
        ClassPad1["class='pad_box1'<br/>mass='0.00175' friction='0.7' priority='1'"]
        ClassPad2["class='pad_box2'<br/>mass='0.00175' friction='0.6' priority='1'"]

        VisualGeoms --> ClassVisual
        CollisionGeoms --> ClassColl
        PrimaryPad --> ClassPad1
        SecondaryPad --> ClassPad2
    end
```

Sources: [robotiq_2f85_v4/2f85.xml:41-54]()

## MJX Compatibility (`mjx_2f85.xml`)

To enable high-throughput GPU-accelerated simulation via MuJoCo XLA (MJX), the repository provides an optimized variant (`mjx_2f85.xml`) [robotiq_2f85_v4/mjx_2f85.xml:1-160](). 

Key differences in the MJX variant include:
- **Primitive Colliders**: Mesh-heavy collision structures are replaced or augmented with primitive shapes such as capsules (`hand_capsule`, `left_coupler_col_1`, `left_follower_pad2`) to accelerate contact resolution [robotiq_2f85_v4/mjx_2f85.xml:57-100]().
- **Mass Scaling**: Fingertip pad masses are tuned to smaller values (e.g., `mass="1e-6"`) to improve numerical conditioning in the GPU solver [robotiq_2f85_v4/mjx_2f85.xml:44-51]().
- **Friction and Solver Parameters**: Contact impedance parameters (`solimp`, `solref`) and friction coefficients are explicitly tuned for stability under batched operations [robotiq_2f85_v4/mjx_2f85.xml:44-51]().

Sources: [robotiq_2f85_v4/mjx_2f85.xml:1-160]()

## Model Derivation and Revision History

The model is derived from official Robotiq STEP files and processed via Onshape and `onshape-to-robot` [robotiq_2f85_v4/README.md:23-35](). 

Recent updates are recorded in `CHANGELOG.md`:
- **[2026-04-13]**: Fixed base collision geometry alignment (missing `pos` and `quat` attributes); corrected pad geom masses (set each pad geom to 1.75g, totaling 3.5g per pad body) [robotiq_2f85_v4/CHANGELOG.md:5-8]().
- **[2024-12-02]**: Initial release of the v4 description [robotiq_2f85_v4/CHANGELOG.md:9-10]().

Sources: [robotiq_2f85_v4/CHANGELOG.md:1-10](), [robotiq_2f85_v4/README.md:23-35]()

## Technical Specifications Summary

| Parameter | Value | Source |
|-----------|-------|--------|
| Gripper Type | Parallel 2-Finger Adaptive (85mm stroke) | [robotiq_2f85_v4/README.md:12-14]() |
| License | BSD-2-Clause | [robotiq_2f85_v4/README.md:36-37]() |
| Required MuJoCo Version | MuJoCo 2.2.2 or later | [robotiq_2f85_v4/README.md:3-4]() |
| Base Mass | 0.777 kg | [robotiq_2f85_v4/2f85.xml:60]() |
| Actuation | Single actuator with affine bias | [robotiq_2f85_v4/2f85.xml:25]() |

Sources: [robotiq_2f85_v4/README.md:3-37](), [robotiq_2f85_v4/2f85.xml:25-60]()

---

# Page: Sharpa Wave Tactile Hand

# Sharpa Wave Tactile Hand

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sharpa_wave/CHANGELOG.md](sharpa_wave/CHANGELOG.md)
- [sharpa_wave/README.md](sharpa_wave/README.md)
- [sharpa_wave/left_hand.xml](sharpa_wave/left_hand.xml)
- [sharpa_wave/make_right.py](sharpa_wave/make_right.py)
- [sharpa_wave/right_hand.xml](sharpa_wave/right_hand.xml)

</details>



## Purpose and Scope

This page documents the MuJoCo model of the **Sharpa Wave** five-fingered tactile hand developed by Sharpa Robotics, available under `sharpa_wave/` in the MuJoCo Menagerie repository `[sharpa_wave/README.md:13-20]()`. It covers the 22-degree-of-freedom kinematic structure, joint classes, physical parameters, elastomer tactile pad contact modeling, and the automated `make_right.py` mirroring pipeline used to generate the right-hand variant from the left-hand configuration `[sharpa_wave/CHANGELOG.md:25-29](), [sharpa_wave/README.md:13-20]()`.

Sources: `[sharpa_wave/README.md:1-119](), [sharpa_wave/CHANGELOG.md:1-29]()`

---

## System Architecture and Joint Specifications

The Sharpa Wave hand features 22 degrees of freedom distributed across five digits: the thumb has 5 DoF, the index, middle, and ring fingers each have 4 DoF, and the pinky has 5 DoF `[sharpa_wave/README.md:15-17]()`. The simulation environment relies on the `implicitfast` integrator with an impulse ratio `impratio="10"` and elliptic friction cones `[sharpa_wave/right_hand.xml:4]()`.

Joint parameters are organized into specific default classes (`CMC_joint`, `PCMC_joint`, `MCP_joint`, `PIP_joint`, `DIP_joint`) that reflect the manufacturer's design specifications for armature, damping, and friction loss `[sharpa_wave/right_hand.xml:22-36](), [sharpa_wave/README.md:58-62]()`.

| Joint Class | Armature ($\text{kg}\cdot\text{m}^2$) | Damping ($\text{N}\cdot\text{s}/\text{rad}$) | Friction Loss ($\text{N}\cdot\text{m}$) |
| :--- | :--- | :--- | :--- |
| `CMC_joint` | `0.00451` | `4.2e-05` | `0.132` |
| `PCMC_joint` | `0.000136` | `4.2e-05` | `0.012` |
| `MCP_joint` | `0.00129` | `2.38e-05` | `0.07456` |
| `PIP_joint` | `0.000415` | `4.06e-06` | `0.01276` |
| `DIP_joint` | `2.42e-05` | `1.21e-06` | `0.00378738` |

### System-to-Code Mapping

```mermaid
graph TD
    A["SharpaWaveHandSystem"] --> B["right_hand.xml"]
    A --> C["left_hand.xml"]
    B --> D["CMC_joint_DefaultClass"]
    B --> E["MCP_joint_DefaultClass"]
    B --> F["ElastomerContact_Class"]
    B --> G["PalmCollision_VHACD"]
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
```

*Figure 1: Natural Language Space to Code Entity Space mapping for the Sharpa Wave hand model.*

Sources: `[sharpa_wave/right_hand.xml:1-38](), [sharpa_wave/README.md:13-64]()`

---

## Elastomer Tactile Pads and Contact Modeling

Each distal phalange integrates Sharpa's fingertip tactile sensors, modeled explicitly using green elastomer visual and collision geometries `[sharpa_wave/README.md:17-19]()`. 

The contact properties differentiate standard rigid structures from compliant tactile surfaces:
* **Visual Representation:** Uses the `elastomer_visual` default class which assigns a green material (`rgba="0.2 1 0.2 1"`) to the distal mesh `[sharpa_wave/right_hand.xml:12-14, 42]()`.
* **Collision Representation:** Uses the `elastomer_collision` default class with a softer solver reference parameter `solref="0.06 0.9"` to approximate the physical compliance of silicone elastomer pads `[sharpa_wave/right_hand.xml:18-20, 55-57]()`. Standard collision geoms utilize `solref="0.01"` `[sharpa_wave/right_hand.xml:17]()`.
* **Palm Decomposition:** The palm geometry is decomposed into 32 convex pieces (`palm000` through `palm031`) via VHACD to ensure robust self-collision and environment interaction handling `[sharpa_wave/right_hand.xml:65-96](), [sharpa_wave/README.md:73-74]()`.

Sources: `[sharpa_wave/right_hand.xml:6-38](), [sharpa_wave/README.md:52-76]()`

---

## The `make_right.py` Mirroring Pipeline

Because upstream right-hand URDF assets use divergent body-frame conventions, the right-hand MJCF (`right_hand.xml`) is programmatically derived from the left-hand MJCF using `make_right.py` `[sharpa_wave/make_right.py:14-35](), [sharpa_wave/README.md:91-95]()`.

### Pipeline Execution Flow

```mermaid
graph TD
    Start["CLIExecution_make_right.py"] --> Preprocess["preprocess_meshes_src_dir_dst_dir"]
    Preprocess --> LoadSpec["mujoco.MjSpec_from_file_left_hand.xml"]
    LoadSpec --> MirrorBody["mirror_body_body_tree"]
    MirrorBody --> MirrorDefaults["mirror_defaults_spec"]
    MirrorDefaults --> RenameIdentifiers["Global_left_to_right_StringReplace"]
    RenameIdentifiers --> Output["Write_right_hand.xml"]
    
    style Start fill:#fff,stroke:#000,stroke-width:2px
    style Preprocess fill:#fff,stroke:#000,stroke-width:2px
    style LoadSpec fill:#fff,stroke:#000,stroke-width:2px
    style MirrorBody fill:#fff,stroke:#000,stroke-width:2px
    style MirrorDefaults fill:#fff,stroke:#000,stroke-width:2px
    style RenameIdentifiers fill:#fff,stroke:#000,stroke-width:2px
    style Output fill:#fff,stroke:#000,stroke-width:2px
```

*Figure 2: Data Flow and Code Architecture of `make_right.py`.*

### Key Functions and Transformations

1. **Mesh Preprocessing (`preprocess_meshes`)**: Loads `.stl` and `.obj` assets via `trimesh`, scales vertex positions along the Y-axis (`verts[:, 1] *= -1.0`), reverses face winding (`faces[:, [0, 2, 1]]`), and renames files containing `left_` to `right_` `[sharpa_wave/make_right.py:126-154]()`.
2. **Y-Plane Reflection (`mirror_body`)**: Applies the reflection matrix $\mathbf{M}_y = \text{diag}(1, -1, 1)$ across body positions, orientations (`quat`), inertial frames (`ipos`, `iquat`), geoms, and sites `[sharpa_wave/make_right.py:58-60, 157-183]()`.
3. **Axis and Range Relabeling (`mirror_axis`)**: Instead of geometric motion mirroring (which would actuate joints backwards relative to physical encoders), joint axes are reflected and negated (`-mirror_pos(a)`), while joint ranges remain identical (`q \to -q`). This preserves the shared upstream joint convention where positive control signals correspond to flexion on both hands `[sharpa_wave/make_right.py:104-124]()`.
4. **Identifier Rewriting**: Performs a uniform string replacement of `left_` with `right_` across all element tags, names, references, and the model definition name itself `[sharpa_wave/make_right.py:23-26]()`.

Sources: `[sharpa_wave/make_right.py:1-297](), [sharpa_wave/README.md:89-109]()`

---

# Page: Other Hands and Grippers

# Other Hands and Grippers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tetheria_aero_hand_open/CHANGELOG.md](tetheria_aero_hand_open/CHANGELOG.md)
- [tetheria_aero_hand_open/LICENSE](tetheria_aero_hand_open/LICENSE)
- [tetheria_aero_hand_open/README.md](tetheria_aero_hand_open/README.md)
- [tetheria_aero_hand_open/aero_hand_open.png](tetheria_aero_hand_open/aero_hand_open.png)
- [tetheria_aero_hand_open/right_hand.xml](tetheria_aero_hand_open/right_hand.xml)
- [tetheria_aero_hand_open/scene_right.xml](tetheria_aero_hand_open/scene_right.xml)
- [umi_gripper/LICENSE](umi_gripper/LICENSE)
- [umi_gripper/README.md](umi_gripper/README.md)
- [umi_gripper/assets/left_aruco_sticker.png](umi_gripper/assets/left_aruco_sticker.png)
- [umi_gripper/assets/left_finger.stl](umi_gripper/assets/left_finger.stl)
- [umi_gripper/assets/left_finger_holder.stl](umi_gripper/assets/left_finger_holder.stl)
- [umi_gripper/assets/right_aruco_sticker.png](umi_gripper/assets/right_aruco_sticker.png)
- [umi_gripper/assets/right_finger.stl](umi_gripper/assets/right_finger.stl)
- [umi_gripper/assets/right_finger_holder.stl](umi_gripper/assets/right_finger_holder.stl)
- [umi_gripper/scene.xml](umi_gripper/scene.xml)
- [umi_gripper/umi_gripper.xml](umi_gripper/umi_gripper.xml)
- [unitree_z1/z1_gripper.xml](unitree_z1/z1_gripper.xml)
- [wonik_allegro/left_hand.xml](wonik_allegro/left_hand.xml)
- [wonik_allegro/right_hand.xml](wonik_allegro/right_hand.xml)
- [wonik_allegro/scene_left.xml](wonik_allegro/scene_left.xml)
- [wonik_allegro/scene_right.xml](wonik_allegro/scene_right.xml)

</details>



## Purpose and Scope

This page provides comprehensive technical documentation for the miscellaneous research hands, teleoperation end-effectors, and specialty grippers featured in MuJoCo Menagerie. This includes the multi-finger dexterous **Wonik Allegro Hand**, the tendon-driven **Tetheria Aero Hand Open**, the teleoperation-focused **Universal Manipulation Interface (UMI) Gripper**, the **Unitree Z1 Gripper**, and the **Franka Hand**. 

These models exhibit diverse mechanical transmissions—ranging from direct-drive multi-joint architectures and cable-driven tendon networks to Cartesian slide-rail assemblies—requiring specific MuJoCo simulation options like `implicitfast`, spatial tendon routing, and custom contact filtering.

---

## 1. Wonik Allegro Hand

The **Wonik Allegro Hand** is a 16-degree-of-freedom (DoF) four-fingered anthropomorphic hand model available in both left and right-hand configurations (`wonik_allegro/right_hand.xml`, `wonik_allegro/left_hand.xml`). Each finger features 4 independent actuated joints (proximal, middle, distal, and abduction/adduction), while the thumb incorporates an out-of-plane opposition mechanism.

### Key Simulation & Scene Setup
The scene files (`wonik_allegro/scene_right.xml` and `wonik_allegro/scene_left.xml`) configure high-resolution shadow maps and instantiate a free-floating ellipsoidal manipulation object (`object`) with customized contact properties (`condim="6"`, `priority="1"`, `friction="0.7 0.002 0.002"`) to evaluate multi-finger dexterous grasping [wonik_allegro/scene_right.xml:21-25]().

```mermaid
graph TD
    A["scene_right.xml / scene_left.xml"] --> B["right_hand.xml / left_hand.xml"]
    B --> C["Index Finger (4 DoF)"]
    B --> D["Middle Finger (4 DoF)"]
    B --> E["Ring Finger (4 DoF)"]
    B --> F["Thumb (4 DoF)"]
    A --> G["Free-Floating Ellipsoid Object (condim=6)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Natural Language to Code Entity Space mapping for the Wonik Allegro Hand integration hierarchy.*

Sources: `wonik_allegro/scene_right.xml:1-27`, `wonik_allegro/scene_left.xml:1-27`

---

## 2. Tetheria Aero Hand Open

The **Tetheria Aero Hand Open** (`tetheria_aero_hand_open/right_hand.xml`) is a sophisticated tendon-driven robotic hand model that replicates cable-routing mechanics, spatial springs, and pulleys found in the physical hardware [tetheria_aero_hand_open/README.md:1-10]().

### Mechanical Derivation & Actuation
Derived from an original URDF via `mjcf.from_path`, the model incorporates explicit pulley routing and tendon definitions under `<tendon>` [tetheria_aero_hand_open/README.md:16-24]().

- **Joint and Armature Tuning:** Joints are configured with explicit armature calculations accounting for rotor inertia and gear ratios (`armature="0.001559127"` for the base class `tetheria_rh`) [tetheria_aero_hand_open/right_hand.xml:47-63]().
- **Tendon Classes:** Separate default classes define spatial spring behaviors (`cmc_spring`, `distal_spring`, `mcp_spring`) and transmission cables (`mcp_tendon`, `flex_tendon`) with stiffness values reaching up to `4000` N/m [tetheria_aero_hand_open/right_hand.xml:94-114]().
- **Contact Filtering:** To prevent spurious self-collisions, extensive `<exclude>` directives filter out contacts between the `palm`, the `tetheria_mount`, and intermediate phalanges while preserving contact interactions at the fingertip geoms (`right_index_f_link`, etc.) [tetheria_aero_hand_open/right_hand.xml:117-142]().

```mermaid
graph TD
    Root["Tetheria_Aero_Hand_Open_RightHand"] --> Opt["Option (timestep=0.01, Euler, iterations=5)"]
    Root --> Def["Default Class: tetheria_rh"]
    Def --> Geom["Geom Group 3 (friction=0.2, solref=0.02 1.5)"]
    Def --> Joint["Joint Actuation (armature=0.001559127)"]
    Def --> Tendon["Tendon Classes (cmc_spring, distal_spring, flex_tendon)"]
    Root --> Contact["Contact Exclusions (palm vs links)"]

    style Root fill:none,stroke:#000,stroke-width:2px
    style Def fill:none,stroke:#000,stroke-width:2px
    style Tendon fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Code Entity Space mapping for `tetheria_aero_hand_open/right_hand.xml` structural layout.*

Sources: `tetheria_aero_hand_open/right_hand.xml:1-142`, `tetheria_aero_hand_open/README.md:1-29`

---

## 3. UMI Gripper

The **Universal Manipulation Interface (UMI) Gripper** (`umi_gripper/umi_gripper.xml`) is a teleoperation end-effector model featuring a parallel finger mechanism, mirrored visual elements, and an integrated GoPro camera [umi_gripper/README.md:1-37]().

### MJCF Implementation Details
- **Solver & Options:** Uses the `implicitfast` integrator with an increased constraint-to-inertia ratio (`impratio="10"`) and elliptic friction cones (`cone="elliptic"`) to enhance non-slip grasp stability [umi_gripper/umi_gripper.xml:1-6]().
- **Kinematic Base:** The gripper root includes 6 degrees of freedom via slide (`gripper_slide`) and hinge (`gripper_hinge`) joints, enabling unconstrained spatial placement in teleoperation simulation scenes [umi_gripper/umi_gripper.xml:38-45, 82-90]().
- **Mirrors & Cameras:** Two flat box geoms (`left_mirror`, `right_mirror`) with reflective texture mapping (`material="mirror" reflectance="1.0"`) replicate physical calibration mirrors, alongside an onboard fixed camera (`camera name="gripper_gopro"`) with a wide `155` degree field of view [umi_gripper/README.md:29-31] [umi_gripper/umi_gripper.xml:16-21, 80, 96-100]().
- **Synchronization Tendon:** A fixed tendon named `split` (not explicitly shown in the first 142 lines, but cited in documentation) synchronizes the motion of both fingers [umi_gripper/README.md:32]().

```mermaid
graph TD
    Scene["scene.xml"] --> Gripper["umi_gripper.xml"]
    Gripper --> Base["Worldbody Body (qpos=-1 1 0 0, pos=0 0 0.11)"]
    Base --> Cam["camera name='gripper_gopro' (fovy=155)"]
    Base --> Joints["Spatial 6-DoF Joints (gripper_joint_x/y/z/rx/ry/rz)"]
    Base --> Mirrors["Mirrors (left_mirror, right_mirror)"]
    Base --> LeftF["body name='left_finger_holder'"]
    Base --> RightF["body name='right_finger_holder'"]

    style Scene fill:none,stroke:#000,stroke-width:2px
    style Gripper fill:none,stroke:#000,stroke-width:2px
    style Base fill:none,stroke:#000,stroke-width:2px
```
*Diagram 3: Kinematic hierarchy and component layout for `umi_gripper/umi_gripper.xml`.*

Sources: `umi_gripper/README.md:1-41`, `umi_gripper/umi_gripper.xml:1-142`, `umi_gripper/scene.xml:1-27`

---

## 4. Unitree Z1 Gripper

The **Unitree Z1 Gripper** (`unitree_z1/z1_gripper.xml`) is integrated at the terminal link (`link06`) of the Unitree Z1 arm [unitree_z1/z1_gripper.xml:97-111]().

### Actuation & Collision Modeling
- **General Actuators:** Uses affine bias types (`biastype="affine"`) with gain parameters (`gainprm="1000"`, `biasprm="0 -1000 -100"`) and force limits (`forcerange="-30 30"`) [unitree_z1/z1_gripper.xml:6-9]().
- **Collision Groups:** Group `2` is assigned to visual meshes (`z1_GripperStator`, `z1_GripperMover`), while group `3` manages collision primitives comprising complex mesh unions (`z1_gripper_stator_collision`) and precise box pads (`z1_gripper_stator_pad_collision_1`, `z1_gripper_stator_pad_collision_2`) to simulate parallel-jaw contact [unitree_z1/z1_gripper.xml:10-33, 103-122]().

Sources: `unitree_z1/z1_gripper.xml:1-122`

---

## Summary of Gripper and Hand Characteristics

| Model | DoF | Actuation Type | Primary Integrator / Options | Key Features |
| :--- | :--- | :--- | :--- | :--- |
| **Wonik Allegro Hand** | 16 | Direct position/torque | Euler / Standard | 4 fingers, opposable thumb, fine dexterous manipulation |
| **Tetheria Aero Hand Open** | 16+ | Tendon-driven (cables & springs) | Euler (`iterations=5`) | Spatial pulleys, tendon stiffness up to 4000 N/m |
| **UMI Gripper** | 6 (base) + 2 (fingers) | Position slide actuators | `implicitfast` (`impratio="10"`) | Onboard GoPro, ArUco stickers, dual calibration mirrors |
| **Unitree Z1 Gripper** | 1 | General affine actuator | `implicitfast` | Specialized pad collision boxes, 30 N force limit |

Sources: `wonik_allegro/right_hand.xml`, `tetheria_aero_hand_open/right_hand.xml`, `umi_gripper/umi_gripper.xml`, `unitree_z1/z1_gripper.xml`

---

# Page: Mobile Platforms and Specialty Models

# Mobile Platforms and Specialty Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hello_robot_stretch/README.md](hello_robot_stretch/README.md)
- [hello_robot_stretch/stretch.xml](hello_robot_stretch/stretch.xml)
- [hello_robot_stretch_3/README.md](hello_robot_stretch_3/README.md)
- [hello_robot_stretch_3/stretch.xml](hello_robot_stretch_3/stretch.xml)
- [robot_soccer_kit/README.md](robot_soccer_kit/README.md)
- [robot_soccer_kit/config.json](robot_soccer_kit/config.json)
- [robot_soccer_kit/robot_soccer_kit.xml](robot_soccer_kit/robot_soccer_kit.xml)
- [robot_soccer_kit/scene.xml](robot_soccer_kit/scene.xml)
- [ufactory_xarm7/README.md](ufactory_xarm7/README.md)

</details>



## Purpose and Scope

This page provides an overview of mobile manipulation platforms, wheeled mobile robots, and non-standard biomechanical or specialty models available in the MuJoCo Menagerie repository. These systems combine mobile bases, multi-DoF arms, omnidirectional wheels, compliant foot structures, and specialized sensor modules. 

Because this is a parent page, it covers high-level concepts and structural relationships. For detailed configuration parameters, URDF-to-MJCF derivation steps, joint limits, and actuator maps, refer to the child pages:
- [Hello Robot Stretch](#6.1)
- [PAL TIAGo, Tidybot and Rainbow RB-Y1](#6.2)
- [Specialty Models: flybody, IIT SoftFoot, Robot Soccer Kit, RealSense D435i](#6.3)

Sources: [hello_robot_stretch/README.md:1-32](), [hello_robot_stretch_3/README.md:1-32](), [robot_soccer_kit/README.md:1-21]()

---

## 6.1 Hello Robot Stretch

The `hello_robot_stretch` and `hello_robot_stretch_3` packages model the Hello Robot Stretch 2 and Stretch 3 mobile manipulators [hello_robot_stretch/README.md:1-13](), [hello_robot_stretch_3/README.md:1-13](). These systems feature a differential drive mobile base, a vertical lift joint, a telescoping arm, a multi-DoF wrist (in version 3), and an end-effector/gripper [hello_robot_stretch/stretch.xml:12-46](), [hello_robot_stretch_3/stretch.xml:12-62]().

The models utilize implicit fast integrators, elliptic friction cones, and specialized contact exclusions to handle tight telescoping mechanisms and caster wheels [hello_robot_stretch/stretch.xml:4-6](), [hello_robot_stretch_3/stretch.xml:4-6](). For deep technical coverage of joint hierarchies, tendon-coupled extension, actuator configurations, and camera sensors, see [Hello Robot Stretch](#6.1).

Sources: [hello_robot_stretch/stretch.xml:1-59](), [hello_robot_stretch_3/stretch.xml:1-77]()

---

## 6.2 PAL TIAGo, Tidybot and Rainbow RB-Y1

This category encompasses sophisticated wheeled mobile manipulators designed for indoor service, logistics, and mobile manipulation research. It includes the `pal_tiago` and `pal_tiago_dual` models (with motor, position, and velocity actuator variants), Stanford's `stanford_tidybot`, the `rainbow_robotics_rby1` dual-arm platform, and the `google_robot` mobile manipulator.

These models bridge the gap between wheeled base navigation and articulated manipulation, requiring robust contact modeling, torso elevation joints, and complex kinematic trees. For full details on their actuator variants and scene configurations, see [PAL TIAGo, Tidybot and Rainbow RB-Y1](#6.2).

Sources: [robot_soccer_kit/README.md:1-7]()

---

## 6.3 Specialty Models: flybody, IIT SoftFoot, Robot Soccer Kit, RealSense D435i

The repository also houses non-standard specialty entries that do not fit neatly into humanoid, quadruped, or traditional arm categories. Notable models include:
- **flybody**: A detailed biomechanical fruit-fly simulation model.
- **IIT SoftFoot**: A compliant, underactuated robotic foot design.
- **Robot Soccer Kit**: An omnidirectional robot platform featuring passive rollers on each wheel [robot_soccer_kit/README.md:1-5](), configured via `config.json` [robot_soccer_kit/config.json:1-29]() and loaded within `scene.xml` [robot_soccer_kit/scene.xml:1-21]().
- **RealSense D435i**: A standalone depth-sensor and IMU module.

```mermaid
graph TD
    subgraph "Specialty_Models_Space"
        RSK["robot_soccer_kit/robot_soccer_kit.xml"]
        SCN["robot_soccer_kit/scene.xml"]
        CFG["robot_soccer_kit/config.json"]
        
        RSK -->|Included in| SCN
        CFG -->|Generated via| RSK
        
        SFT["IIT SoftFoot"]
        FLY["flybody Model"]
        CAM["RealSense D435i"]
    end
```

For complete descriptions of these specialty hardware models, derivation pipelines, and sensor definitions, see [Specialty Models: flybody, IIT SoftFoot, Robot Soccer Kit, RealSense D435i](#6.3).

Sources: [robot_soccer_kit/README.md:1-21](), [robot_soccer_kit/config.json:1-29](), [robot_soccer_kit/scene.xml:1-21](), [robot_soccer_kit/robot_soccer_kit.xml:1-15]()

---

## Summary of Mobile and Specialty Models

| Model Directory | Category | Key Components / Actuators | Primary Reference |
|-----------------|----------|-----------------------------|-------------------|
| `hello_robot_stretch` | Mobile Manipulator | Differential drive, lift, telescoping arm, gripper | [hello_robot_stretch/stretch.xml:1-59]() |
| `hello_robot_stretch_3` | Mobile Manipulator | Updated wrist (pitch/roll), D405/nav cameras, IMU | [hello_robot_stretch_3/stretch.xml:1-77]() |
| `robot_soccer_kit` | Specialty Mobile Base | Omnidirectional wheels, passive roller joints | [robot_soccer_kit/robot_soccer_kit.xml:1-15]() |

Sources: [hello_robot_stretch/stretch.xml:1-59](), [hello_robot_stretch_3/stretch.xml:1-77](), [robot_soccer_kit/robot_soccer_kit.xml:1-15]()

---

# Page: Hello Robot Stretch

# Hello Robot Stretch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hello_robot_stretch/README.md](hello_robot_stretch/README.md)
- [hello_robot_stretch/stretch.xml](hello_robot_stretch/stretch.xml)
- [hello_robot_stretch_3/README.md](hello_robot_stretch_3/README.md)
- [hello_robot_stretch_3/stretch.xml](hello_robot_stretch_3/stretch.xml)
- [ufactory_xarm7/README.md](ufactory_xarm7/README.md)

</details>



This page provides detailed technical documentation for the Hello Robot Stretch 2 and Stretch 3 mobile manipulators included in the MuJoCo Menagerie repository `[hello_robot_stretch/README.md:1-26]`, `[hello_robot_stretch_3/README.md:1-28]()`. The Stretch platform is a lightweight mobile manipulator featuring a telescoping arm, differential drive base, and a lift mechanism, tailored for research, domestic robotics, and human-robot interaction.

Sources: [hello_robot_stretch/README.md:1-26](), [hello_robot_stretch_3/README.md:1-28]()

---

## Model Versions and Licensing

The repository provides two major generations of the Hello Robot Stretch platform:

1. **Stretch 2 (`hello_robot_stretch/`)**: Licensed under the Clear BSD License `[hello_robot_stretch/README.md:12-31]()`. Requires MuJoCo 3.3.0 or later `[hello_robot_stretch/README.md:4]()`.
2. **Stretch 3 (`hello_robot_stretch_3/`)**: Licensed under the Apache 2.0 License `[hello_robot_stretch_3/README.md:12-32]()`. Requires MuJoCo 3.3.0 or later `[hello_robot_stretch_3/README.md:4]()`.

Sources: [hello_robot_stretch/README.md:1-31](), [hello_robot_stretch_3/README.md:1-32]()

---

## Mechanical Structure and Component Hierarchy

The robot models are defined using MJCF (`stretch.xml`) and rely on several body links and mesh assets located in the corresponding `assets/` directory.

```mermaid
graph TD
    base_link["base_link"] --> link_mast["link_mast"]
    base_link --> link_head["link_head"]
    base_link --> link_lift["link_lift"]
    link_lift --> link_arm_l4["link_arm_l4"]
    link_arm_l4 --> link_wrist_yaw["link_wrist_yaw"]
    link_wrist_yaw --> gripper["gripper mechanism"]
    base_link --> link_head_pan["link_head_pan"]
    link_head_pan --> link_head_tilt["link_head_tilt"]
    link_head_tilt --> realsense["realsense / camera_rgb"]
```
*Figure 1: Component hierarchy mapping natural language entities to MJCF body names in `hello_robot_stretch/stretch.xml`.*

Sources: [hello_robot_stretch/README.md:10-27](), [hello_robot_stretch/stretch.xml:1-154]()

---

## Joint System and Configuration

The joint configurations differ slightly between Stretch 2 and Stretch 3, particularly in wrist articulation and damping parameters. 

```mermaid
graph LR
    subgraph "Joint Classes"
        wheel["wheel class"] --> joint_left_wheel["joint_left_wheel"]
        wheel --> joint_right_wheel["joint_right_wheel"]
        lift["lift class"] --> joint_lift["joint_lift"]
        telescope["telescope class"] --> joint_arm["joint_arm_l0-l3"]
        head_pan["head_pan class"] --> joint_head_pan["joint_head_pan"]
        head_tilt["head_tilt class"] --> joint_head_tilt["joint_head_tilt"]
    end
```
*Figure 2: Joint class associations and naming conventions in `hello_robot_stretch/stretch.xml`.*

### Joint Parameters Table

| Joint Name | Type | Axis | Range (Stretch 2 / 3) | Default Class |
|------------|------|------|-------|---------------|
| `joint_right_wheel` | hinge | `0 0 -1` | Unbounded | `wheel` [hello_robot_stretch/stretch.xml:13]() |
| `joint_left_wheel` | hinge | `0 0 -1` | Unbounded | `wheel` [hello_robot_stretch/stretch.xml:13]() |
| `joint_lift` | slide | `0 0 1` | `-0.5` to `0.6` (v2) / `0.0` to `1.1` (v3) | `lift` [hello_robot_stretch/stretch.xml:17]() |
| `joint_arm_l0-l3` | slide | `0 0 1` | `0` to `0.13` | `telescope` [hello_robot_stretch/stretch.xml:21]() |
| `joint_head_pan` | hinge | `0 0 1` | `-3.9` to `1.5` (v2) / `-4.04` to `1.73` (v3) | `head_pan` [hello_robot_stretch/stretch.xml:28]() |
| `joint_head_tilt` | hinge | `0 0 1` | `-1.53` to `0.79` | `head_tilt` [hello_robot_stretch/stretch.xml:32]() |
| `joint_wrist_yaw` | hinge | `0 0 -1` (v2) / `0 0 1` (v3) | `-1.75` to `4` (v2) / `-1.39` to `4.42` (v3) | `wrist` [hello_robot_stretch/stretch.xml:37]() |

Sources: [hello_robot_stretch/stretch.xml:12-46](), [hello_robot_stretch_3/stretch.xml:12-62]()

---

## Actuator System

The actuator configuration employs affine bias types (`biastype="affine"`) and general/motor actuator configurations to map control signals to physical forces.

```mermaid
graph TD
    subgraph "Actuators in stretch.xml"
        ctrl_forward["ctrl[0]: forward"] --> tendon_fwd["forward tendon"]
        ctrl_turn["ctrl[1]: turn"] --> tendon_turn["turn tendon"]
        ctrl_lift["ctrl[2]: lift"] --> joint_lift["joint_lift"]
        ctrl_arm["ctrl[3]: arm_extend"] --> tendon_ext["extend tendon"]
        ctrl_wrist["ctrl[4]: wrist_yaw"] --> joint_wrist["joint_wrist_yaw"]
        ctrl_grip["ctrl[5]: grip"] --> joint_grip["joint_gripper_slide"]
        ctrl_pan["ctrl[6]: head_pan"] --> joint_pan["joint_head_pan"]
        ctrl_tilt["ctrl[7]: head_tilt"] --> joint_tilt["joint_head_tilt"]
    end
```
*Figure 3: Actuator mapping to joints and tendons defined in `hello_robot_stretch/stretch.xml`.*

Sources: [hello_robot_stretch/stretch.xml:8-11](), [hello_robot_stretch/README.md:24-25]()

---

## Contact Physics and Simulation Options

Both models are configured for high-stability constraint solving using the `implicitfast` integrator with elliptic friction cones and multi-contacts enabled:

```xml
<option integrator="implicitfast" impratio="1" cone="elliptic" noslip_iterations="2">
  <flag multiccd="enable"/>
</option>
```
*(Source: [hello_robot_stretch/stretch.xml:4-6]())*

- **Visual vs. Collision Geometries**: Visual meshes reside in group `2` (`contype="0" conaffinity="0"`), while collision geometries reside in group `3` `[hello_robot_stretch/stretch.xml:47-51]()`.
- **Telescoping Arm Exclusions**: Explicit `<exclude>` clauses are used within the model specification to prevent self-collision artifacts among overlapping telescoping arm segments `[hello_robot_stretch/README.md:26]()`.

Sources: [hello_robot_stretch/stretch.xml:4-6](), [hello_robot_stretch/stretch.xml:47-58](), [hello_robot_stretch/README.md:26]()

---

## Stretch 3 Enhancements

Stretch 3 introduces several mechanical and sensor upgrades over Stretch 2:

1. **Expanded Wrist Degrees of Freedom**: Adds explicit `wrist_pitch` and `wrist_roll` joints alongside `wrist_yaw` with configured `kp` and `kv` servo parameters `[hello_robot_stretch_3/stretch.xml:39-53]()`.
2. **Improved Gripper and Tactile Sensing**: Refined finger sliding dynamics, higher position gains (`kp="4000"`), and added ArUco markers on fingers and camera modules `[hello_robot_stretch_3/stretch.xml:54-62]`, `[hello_robot_stretch_3/stretch.xml:88-90]()`.
3. **Enhanced Camera Suite**: Includes additional onboard cameras such as the Intel RealSense D405 on the gripper.

Sources: [hello_robot_stretch_3/stretch.xml:39-62](), [hello_robot_stretch_3/stretch.xml:88-90]()

---

## Usage Examples

Loading and simulating the Stretch model in Python:

```python
import mujoco

# Load Stretch 2 model and data
model = mujoco.MjModel.from_xml_path("hello_robot_stretch/scene.xml")
data = mujoco.MjData(model)

# Set base forward control and lift height
data.ctrl[0] = 0.5  # forward velocity / motor command
data.ctrl[2] = 0.3  # lift height command

# Step simulation
mujoco.mj_step(model, data)
```

Sources: [hello_robot_stretch/scene.xml:1-30](), [test/model_test.py:68-86]()

---

## URDF to MJCF Conversion Pipeline

The models were generated via an automated and manual conversion pipeline:
1. URDF mesh processing via [`obj2mjcf`](https://github.com/kevinzakka/obj2mjcf) `[hello_robot_stretch/README.md:18-20]()`.
2. Preservation of visual geometries and inertial balancing via `<mujoco> <compiler balanceinertia="true"/> </mujoco>` `[hello_robot_stretch/README.md:21-22]()`.
3. Manual extraction of common attributes into `<default>` classes and addition of custom tendons, actuators, and exclusion clauses `[hello_robot_stretch/README.md:23-27]()`.

Sources: [hello_robot_stretch/README.md:18-28](), [hello_robot_stretch_3/README.md:18-29]()

---

# Page: PAL TIAGo, Tidybot and Rainbow RB-Y1

# PAL TIAGo, Tidybot and Rainbow RB-Y1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [google_barkour_v0/scene.xml](google_barkour_v0/scene.xml)
- [google_robot/scene.xml](google_robot/scene.xml)
- [hello_robot_stretch/scene.xml](hello_robot_stretch/scene.xml)
- [kuka_iiwa_14/scene.xml](kuka_iiwa_14/scene.xml)
- [pal_tiago/tiago.xml](pal_tiago/tiago.xml)
- [pal_tiago/tiago_motor.xml](pal_tiago/tiago_motor.xml)
- [pal_tiago/tiago_position.xml](pal_tiago/tiago_position.xml)
- [pal_tiago/tiago_velocity.xml](pal_tiago/tiago_velocity.xml)
- [pal_tiago_dual/tiago_dual.xml](pal_tiago_dual/tiago_dual.xml)
- [pal_tiago_dual/tiago_dual_motor.xml](pal_tiago_dual/tiago_dual_motor.xml)
- [pal_tiago_dual/tiago_dual_position.xml](pal_tiago_dual/tiago_dual_position.xml)
- [pal_tiago_dual/tiago_dual_velocity.xml](pal_tiago_dual/tiago_dual_velocity.xml)
- [rainbow_robotics_rby1/README.md](rainbow_robotics_rby1/README.md)
- [rainbow_robotics_rby1/assets/EE_BODY.obj](rainbow_robotics_rby1/assets/EE_BODY.obj)
- [rainbow_robotics_rby1/assets/EE_FINGER_0.obj](rainbow_robotics_rby1/assets/EE_FINGER_0.obj)
- [rainbow_robotics_rby1/assets/EE_FINGER_1.obj](rainbow_robotics_rby1/assets/EE_FINGER_1.obj)
- [rainbow_robotics_rby1/assets/EE_GR_TF.obj](rainbow_robotics_rby1/assets/EE_GR_TF.obj)
- [rainbow_robotics_rby1/assets/LINK_1.obj](rainbow_robotics_rby1/assets/LINK_1.obj)
- [rainbow_robotics_rby1/assets/LINK_10_0.obj](rainbow_robotics_rby1/assets/LINK_10_0.obj)
- [rainbow_robotics_rby1/assets/LINK_10_1.obj](rainbow_robotics_rby1/assets/LINK_10_1.obj)
- [rainbow_robotics_rby1/assets/LINK_11.obj](rainbow_robotics_rby1/assets/LINK_11.obj)
- [rethink_robotics_sawyer/scene.xml](rethink_robotics_sawyer/scene.xml)
- [robotis_op3/scene.xml](robotis_op3/scene.xml)
- [stanford_tidybot/CHANGELOG.md](stanford_tidybot/CHANGELOG.md)
- [stanford_tidybot/base.xml](stanford_tidybot/base.xml)
- [stanford_tidybot/tidybot.xml](stanford_tidybot/tidybot.xml)

</details>



## Purpose and Scope

This page provides technical documentation for the wheeled mobile manipulator models located in the `mujoco_menagerie` repository, specifically covering the **PAL TIAGo** (single and dual arm variants), **Stanford TidyBot**, and **Rainbow Robotics RB-Y1** (RBY1-A and RBY1-M) families. These models combine mobile wheeled bases with articulated arms, torso lifts, pan-tilt heads, and end-effectors, utilizing the `implicitfast` integrator and specialized actuator wrappers.

Sources: `pal_tiago/tiago.xml`, `pal_tiago_dual/tiago_dual.xml`, `stanford_tidybot/tidybot.xml`, `rainbow_robotics_rby1/README.md` [pal_tiago/tiago.xml:1-5](), [pal_tiago_dual/tiago_dual.xml:1-6](), [stanford_tidybot/tidybot.xml:1-6](), [rainbow_robotics_rby1/README.md:1-10]()

---

## PAL TIAGo and TIAGo Dual

The PAL TIAGo robot models represent research mobile manipulators with a differential drive base (`pal_tiago`) or an omnidirectional mecanum wheel base (`pal_tiago_dual`), a linear elevating torso, a 2-DoF head, and 7-DoF robotic arms.

### Actuator and Control Variants

Both single-arm and dual-arm TIAGo packages provide multiple XML entry points that define different actuation paradigms:

*   **Motor Models**: Include pure torque control via `<motor>` elements for the arm joints, alongside position control for grippers, head, and torso, and velocity control for wheels [pal_tiago/tiago_motor.xml:1-29](), [pal_tiago_dual/tiago_dual_motor.xml:1-43]().
*   **Position Models**: Wrap joints with proportional-derivative (`<position dampratio="1">`) controllers for precise joint-space trajectory tracking [pal_tiago/tiago_position.xml:1-50](), [pal_tiago_dual/tiago_dual_position.xml:1-71]().
*   **Velocity Models**: Use velocity servos (`<velocity kv="...">`) for both the base wheels and the arm joints [pal_tiago/tiago_velocity.xml:1-34](), [pal_tiago_dual/tiago_dual_velocity.xml:1-44]().

```mermaid
graph TD
  A["tiago.xml / tiago_dual.xml"] --> B["tiago_motor.xml"]
  A --> C["tiago_position.xml"]
  A --> D["tiago_velocity.xml"]
  B --> E["Motor Arm Torques & Position Grippers"]
  C --> F["PD Position Servos Across All Joints"]
  D --> G["Velocity Servos on Wheels & Arms"]

  sub-graph "Code Files"
    A
    B
    C
    D
  end
```
*Sources: `pal_tiago/tiago_motor.xml`, `pal_tiago/tiago_position.xml`, `pal_tiago/tiago_velocity.xml`, `pal_tiago_dual/tiago_dual_motor.xml`, `pal_tiago_dual/tiago_dual_position.xml`, `pal_tiago_dual/tiago_dual_velocity.xml`*

### Kinematic Structure and Joint Hierarchies

The base link of `pal_tiago` includes a free joint (`type="free"`) named `reference`, followed by LiDAR sensors (`sick_tim551`), ultrasonic sensors (`srf05`), and castor wheels [pal_tiago/tiago.xml:51-117](). The torso link uses a sliding joint (`type="slide"`) named `torso_lift_joint` with a range of `[0, 0.35]` meters [pal_tiago/tiago.xml:118-120](). 

In `pal_tiago_dual`, the base features four mecanum wheels (`wheel_front_right_joint`, `wheel_front_left_joint`, `wheel_rear_right_joint`, `wheel_rear_left_joint`) and dual arms (`arm_left_*` and `arm_right_*`) attached to a widened torso lift element [pal_tiago_dual/tiago_dual.xml:55-120]().

```mermaid
graph TD
  Root["reference (free joint)"] --> Base["base_link"]
  Base --> Torso["torso_lift_joint (slide)"]
  Torso --> Head1["head_1_joint"]
  Head1 --> Head2["head_2_joint"]
  Torso --> ArmLeft["arm_left_1_joint ... arm_left_7_joint"]
  Torso --> ArmRight["arm_right_1_joint ... arm_right_7_joint"]
  Base --> WheelR["wheel_right_joint"]
  Base --> WheelL["wheel_left_joint"]

  sub-graph "Entity Map"
    Root
    Base
    Torso
    ArmLeft
    ArmRight
  end
```
*Sources: `pal_tiago/tiago.xml`, `pal_tiago_dual/tiago_dual.xml`*

---

## Stanford TidyBot

Stanford TidyBot integrates an omnidirectional mobile base, a 7-DoF Kinova Gen3 arm (`gen3`), and a Robotiq 2F-85 gripper (`2f85`) into a unified MJCF description.

### Model Composition

*   `stanford_tidybot/base.xml`: Defines the mobile base frame (`base_link`), sliding and rotational joints (`joint_x`, `joint_y`, `joint_th`), mesh assets for bumpers and plates, and position actuators [stanford_tidybot/base.xml:1-50]().
*   `stanford_tidybot/tidybot.xml`: Combines the base, Kinova Gen3 arm links (`shoulder_link`, `half_arm_1_link`, etc.), and the Robotiq 2F-85 gripper with default classes for visual and collision geoms [stanford_tidybot/tidybot.xml:1-101]().

```mermaid
graph TD
  Tidy["tidybot.xml"] --> BaseInc["base.xml (Mobile Base)"]
  Tidy --> Gen3["Kinova Gen3 Arm links"]
  Tidy --> Gripper["Robotiq 2F-85 Gripper"]
  BaseInc --> Joints["joint_x, joint_y, joint_th"]
  Gen3 --> Actuators["large_actuator & small_actuator defaults"]
  Gripper --> Fing["driver, follower, spring_link, coupler"]

  sub-graph "Code Module Space"
    Tidy
    BaseInc
  end
```
*Sources: `stanford_tidybot/tidybot.xml`, `stanford_tidybot/base.xml`*

### Simulation Options and Solvers

The model configures the `implicitfast` integrator with an elliptic friction cone (`cone="elliptic"`, `impratio="10"`) to ensure stable contact handling during manipulation tasks [stanford_tidybot/tidybot.xml:4-5](). Gripper contacts use specialized box primitives (`pad_box1`, `pad_box2`) with tuned friction (`0.7` and `0.6`) and solver parameters (`solimp`, `solref`) [stanford_tidybot/tidybot.xml:57-64]().

*Sources: `stanford_tidybot/tidybot.xml`*

---

## Rainbow Robotics RB-Y1

The Rainbow Robotics RB-Y1 family features dual-arm mobile manipulators available in multiple base configurations and revision versions [rainbow_robotics_rby1/README.md:1-10]().

### Variants Matrix

| File | Base Type | Gripper Included | Joint Count | Actuator Count |
| --- | --- | --- | ---: | ---: |
| `rby1a_1.2.xml` | RBY1-A (`a_base_*`, 2 wheels) | Yes | 31 | 26 |
| `rby1a_1.2_no_gripper.xml` | RBY1-A | No | 25 | 24 |
| `rby1m_1.2.xml` | RBY1-M (`m_base_*`, 4 mecanum wheels) | Yes | 33 | 28 |
| `rby1m_1.2_no_gripper.xml` | RBY1-M | No | 27 | 26 |
| `rby1m_1.3.xml` | RBY1-M v1.3 (updated wrists/EE) | Yes | 33 | 28 |

*Sources: `rainbow_robotics_rby1/README.md`*

### Implementation Conventions

*   **Free Base**: All RBY1 models attach to the world via a free joint: `<joint name="world_j" type="free"/>` [rainbow_robotics_rby1/README.md:28]().
*   **Finger Coupling**: Gripper-equipped variants use `<equality>` constraints to enforce mirrored finger motion between coupled phalanges [rainbow_robotics_rby1/README.md:29]().
*   **Scene Files**: Recommended entry points are wrapped in `scene_*.xml` files which declare simulation settings (`timestep=0.002`, Newton solver, `implicitfast`), skyboxes, ground planes, and default visual/collision groups [rainbow_robotics_rby1/README.md:32-47]().

```mermaid
graph TD
  Scene["scene_rby1m_1.3.xml"] --> Include["rby1m_1.3.xml"]
  Include --> FreeJoint["world_j (free)"]
  Include --> BaseM["m_base (4 mecanum wheels)"]
  Include --> DualArms["Dual Arms & Wrists (V1.3 meshes)"]
  Include --> Grippers["Grippers with Equality Constraints"]

  sub-graph "Scene and Model Entity Space"
    Scene
    Include
  end
```
*Sources: `rainbow_robotics_rby1/README.md`*

---

# Page: Specialty Models: flybody, IIT SoftFoot, Robot Soccer Kit, RealSense D435i

# Specialty Models: flybody, IIT SoftFoot, Robot Soccer Kit, RealSense D435i

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arx_l5/scene.xml](arx_l5/scene.xml)
- [assets/agility_cassie-cassie.png](assets/agility_cassie-cassie.png)
- [assets/bitcraze_crazyflie_2-cf2.png](assets/bitcraze_crazyflie_2-cf2.png)
- [assets/flybody-fruitfly.png](assets/flybody-fruitfly.png)
- [assets/franka_emika_panda-hand.png](assets/franka_emika_panda-hand.png)
- [assets/franka_emika_panda-panda.png](assets/franka_emika_panda-panda.png)
- [assets/google_robot-robot.png](assets/google_robot-robot.png)
- [dynamixel_2r/config.json](dynamixel_2r/config.json)
- [dynamixel_2r/dynamixel_2r.xml](dynamixel_2r/dynamixel_2r.xml)
- [dynamixel_2r/scene.xml](dynamixel_2r/scene.xml)
- [iit_softfoot/LICENSE](iit_softfoot/LICENSE)
- [iit_softfoot/README.md](iit_softfoot/README.md)
- [iit_softfoot/meshes/cube_connection_back.stl](iit_softfoot/meshes/cube_connection_back.stl)
- [iit_softfoot/meshes/cube_connection_frontal.stl](iit_softfoot/meshes/cube_connection_frontal.stl)
- [iit_softfoot/meshes/phalanx_distal_dito.stl](iit_softfoot/meshes/phalanx_distal_dito.stl)
- [iit_softfoot/meshes/phalanx_distal_injection.stl](iit_softfoot/meshes/phalanx_distal_injection.stl)
- [iit_softfoot/meshes/phalanx_inv.stl](iit_softfoot/meshes/phalanx_inv.stl)
- [iit_softfoot/meshes/phalanx_short_injection.stl](iit_softfoot/meshes/phalanx_short_injection.stl)
- [iit_softfoot/meshes/phalanx_short_injection2.stl](iit_softfoot/meshes/phalanx_short_injection2.stl)
- [iit_softfoot/meshes/phlalanx_inv_bijoint.stl](iit_softfoot/meshes/phlalanx_inv_bijoint.stl)
- [iit_softfoot/meshes/qb_move_advanced_for_mate.stl](iit_softfoot/meshes/qb_move_advanced_for_mate.stl)
- [iit_softfoot/scene.xml](iit_softfoot/scene.xml)
- [iit_softfoot/softfoot.xml](iit_softfoot/softfoot.xml)
- [pndbotics_adam_lite/scene.xml](pndbotics_adam_lite/scene.xml)
- [robot_soccer_kit/README.md](robot_soccer_kit/README.md)
- [robot_soccer_kit/config.json](robot_soccer_kit/config.json)
- [robot_soccer_kit/robot_soccer_kit.xml](robot_soccer_kit/robot_soccer_kit.xml)
- [robot_soccer_kit/scene.xml](robot_soccer_kit/scene.xml)

</details>



## Purpose and Scope
This page details non-standard entries within the MuJoCo Menagerie repository. These include biomechanical simulation models (`flybody`), compliant multi-articular end-effectors (`iit_softfoot`), modular robotic kits (`robot_soccer_kit`), and sensor integration modules (`realsense_d435i`). These models deviate from standard robotic arms and quadrupeds, requiring specialized MJCF structuring, tendon routing, or CAD-to-MJCF translation pipelines.

---

## 6.3.1. Flybody Fruit-Fly Model (`flybody`)

The `flybody` package provides a detailed biomechanical and musculoskeletal model of a fruit-fly (*Drosophila melanogaster*). It models complex insect flight dynamics, multi-segment appendages, and internal muscle actuation systems.

### Implementation and Structure
- **Model Representation:** Built for high-fidelity biomechanical simulation, integrating rigid body kinematics with specialized muscle-tendon actuator models.
- **Visual Assets:** Relies on high-detail meshes rendered via `flybody-fruitfly.png` [assets/flybody-fruitfly.png:1-1]() to accurately represent insect morphology.
- **Scope:** Used primarily for neuro-control studies, neuromuscular simulation, and insect flight physics.

```mermaid
graph TD
    A["WorldBody"] --> B["FruitFlyBody"]
    B --> C["ThoraxAndHead"]
    B --> D["WingsAndMuscles"]
    D --> E["MuscleActuators"]
```
*Diagram 1: Structural hierarchy of the `flybody` insect biomechanical model.*

**Sources:**
- `assets/flybody-fruitfly.png:1-1`

---

## 6.3.2. IIT SoftFoot (`iit_softfoot`)

The IIT SoftFoot is an adaptive, compliant robot foot developed by the IIT Soft Robotics group [iit_softfoot/README.md:1-12] for walking over irregular terrains and obstacles.

### Architecture & Tendon Routing
The SoftFoot relies on an underactuated tendon-driven architecture comprising multiple phalanges, virtual pulleys, and passive joints with specific stiffness and damping parameters [iit_softfoot/softfoot.xml:28-48]. 

Key MJCF structures in `iit_softfoot/softfoot.xml`:
- **Attachment Base:** The root of the foot is defined by the `attachment_cube` body [iit_softfoot/softfoot.xml:50-57], which serves as the mounting interface for legged robot integration via the `<attach/>` element [iit_softfoot/README.md:19-24].
- **Posterior Arch & Heel:** Connected through hinge joints with custom stiffness and armature settings [iit_softfoot/softfoot.xml:58-86].
- **Virtual Pulleys and Tendons:** Tendon routing uses `<default class="tendon">` and virtual pulley geoms (`class="virtual_pulley"`) to simulate compliant cable transmission across phalanges [iit_softfoot/softfoot.xml:39-48].

### Usage and Scene Integration
The provided scene (`iit_softfoot/scene.xml`) demonstrates how to attach the SoftFoot model to a sliding load generator:
- Includes `softfoot.xml` as an asset model [iit_softfoot/scene.xml:10-16].
- Implements a vertical slide joint (`load`) with a position actuator controlling the vertical load applied to the foot [iit_softfoot/scene.xml:21-30].

```mermaid
graph TD
    SceneXML["scene.xml"] -->|Includes Asset| SoftFootXML["softfoot.xml"]
    SoftFootXML --> AttachCube["body: attachment_cube"]
    AttachCube --> PostArch["body: posterior_arch"]
    PostArch --> Heel["body: heel"]
    Heel --> Tendons["tendon & virtual_pulley classes"]
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for `iit_softfoot` model hierarchy.*

**Sources:**
- `iit_softfoot/README.md:1-28`
- `iit_softfoot/scene.xml:1-31`
- `iit_softfoot/softfoot.xml:28-117`

---

## 6.3.3. Robot Soccer Kit (`robot_soccer_kit`)

The Robot Soccer Kit omnidirectional mobile robot [robot_soccer_kit/README.md:1-8] is designed for robotic soccer platforms. It features an omnidirectional wheel layout where multiple passive rollers per wheel are simulated as passive joints [robot_soccer_kit/README.md:5-6].

### CAD to MJCF Pipeline
The model was translated from an Onshape CAD assembly [robot_soccer_kit/README.md:13-16] using `onshape-to-robot` [robot_soccer_kit/config.json:2]. The conversion parameters are preserved in `robot_soccer_kit/config.json`:
- **Actuation and Joints:** Passive wheels are marked with `"actuated": false` [robot_soccer_kit/config.json:10-14], while drive wheels are configured as velocity-controlled joints with specified limits and damping constants (`kv`) [robot_soccer_kit/config.json:15-23].
- **Kicker Mechanism:** Modeled with position limits and a high proportional gain (`kp: 500`) [robot_soccer_kit/config.json:24-27].

### Model Configuration
The root body is defined as a free-floating base in `robot_soccer_kit/robot_soccer_kit.xml`:
- `<freejoint name="base_freejoint"/>` enables full 6-DoF floating-base mobility [robot_soccer_kit/robot_soccer_kit.xml:17-19].
- Inertial properties, mesh assets, and visual/collision geometries are grouped under the `robot_soccer_kit` default class [robot_soccer_kit/robot_soccer_kit.xml:4-15].

```mermaid
graph TD
    Config["config.json"] -->|Export Specification| ModelXML["robot_soccer_kit.xml"]
    ModelXML --> FreeJoint["freejoint: base_freejoint"]
    ModelXML --> Wheels["velocity-actuated wheels"]
    ModelXML --> PassiveRollers["passive joints (20 per wheel)"]
    ModelXML --> Kicker["position actuator (kp=500)"]
```
*Diagram 3: Natural Language Space to Code Entity Space mapping for `robot_soccer_kit` configuration and MJCF entities.*

**Sources:**
- `robot_soccer_kit/README.md:1-22`
- `robot_soccer_kit/config.json:1-29`
- `robot_soccer_kit/robot_soccer_kit.xml:1-19`

---

## 6.3.4. RealSense D435i Sensor Module

The Intel RealSense D435i module provides stereo depth sensing combined with an Inertial Measurement Unit (IMU). Within MuJoCo Menagerie architectures, sensor modules like the D435i are integrated into larger robotic systems (such as mobile manipulators and humanoids) using standard MJCF `<sensor>` elements and camera definitions.

### Integration Patterns
- **Camera Definition:** Configured using `<camera>` tags with specified field of view, resolution, and local poses relative to the robot's end-effector or head.
- **IMU Integration:** Accelerometer and gyro sensors are attached to the sensor body to stream linear acceleration and rotational velocity data during simulation steps.

**Sources:**
- *General architecture pattern across MuJoCo Menagerie sensor modules.*

---

# Page: Aerial Robots

# Aerial Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitcraze_crazyflie_2/LICENSE](bitcraze_crazyflie_2/LICENSE)
- [bitcraze_crazyflie_2/README.md](bitcraze_crazyflie_2/README.md)
- [bitcraze_crazyflie_2/cf2.png](bitcraze_crazyflie_2/cf2.png)
- [bitcraze_crazyflie_2/cf2.xml](bitcraze_crazyflie_2/cf2.xml)
- [skydio_x2/LICENSE](skydio_x2/LICENSE)
- [skydio_x2/README.md](skydio_x2/README.md)
- [skydio_x2/assets/X2_lowpoly.obj](skydio_x2/assets/X2_lowpoly.obj)
- [skydio_x2/assets/X2_lowpoly_texture_SpinningProps_1024.png](skydio_x2/assets/X2_lowpoly_texture_SpinningProps_1024.png)
- [skydio_x2/scene.xml](skydio_x2/scene.xml)
- [skydio_x2/x2.png](skydio_x2/x2.png)
- [skydio_x2/x2.xml](skydio_x2/x2.xml)

</details>



## Purpose and Scope

This document provides an overview of aerial robot models available in the MuJoCo Menagerie repository, specifically covering unmanned aerial vehicles (UAVs) like quadrotors. Currently, the collection includes models such as the Bitcraze Crazyflie 2 [bitcraze_crazyflie_2/README.md:12]() and the Skydio X2 [skydio_x2/README.md:12](). This parent page gives a high-level overview of their rotor and thrust actuator modeling, scene layouts, and shared simulation conventions. 

For detailed technical specifications, model files, and scenes, see the child pages:
- [Bitcraze Crazyflie 2](#7.1) — Detailed documentation of the Crazyflie 2 quadrotor model.
- [Skydio X2](#7.2) — Detailed documentation of the Skydio X2 drone model and its scene.

For other robot categories, refer to:
- Legged Robots: [Quadruped Robots](#3)
- Arm Manipulators: [Manipulator Arms](#4)
- Mobile Ground Robots: [Mobile Platforms and Specialty Models](#6)

Sources: [bitcraze_crazyflie_2/README.md:1-27](), [skydio_x2/README.md:1-20]()

## Overview of Aerial Models

Aerial robots in MuJoCo Menagerie represent UAV systems with realistic physics settings, inertia parameters, visual/collision geometries, and specialized motor/thrust control mappings. 

```mermaid
graph TD
    subgraph "Aerial Robots Overview"
        CF2["Bitcraze Crazyflie 2\n[bitcraze_crazyflie_2/cf2.xml]()"]
        X2["Skydio X2\n[skydio_x2/x2.xml]()"]
        
        CF2 --> CF2Act["Body Thrust + Body Moments\n[bitcraze_crazyflie_2/cf2.xml:117-122]()"]
        X2 --> X2Act["Individual Rotor Motors\n[skydio_x2/x2.xml:54-59]()"]
    end
```

Sources: [bitcraze_crazyflie_2/cf2.xml:1-133](), [skydio_x2/x2.xml:1-70]()

## Models in Collection

### Bitcraze Crazyflie 2

The Bitcraze Crazyflie 2 is a compact, lightweight research quadrotor. Its MJCF model is defined in `bitcraze_crazyflie_2/cf2.xml` and features combined body thrust and rotational moments acting on an inertial frame site [bitcraze_crazyflie_2/cf2.xml:117-122](). For detailed information, see [Bitcraze Crazyflie 2](#7.1).

Sources: [bitcraze_crazyflie_2/README.md:10-18](), [bitcraze_crazyflie_2/cf2.xml:1-133]()

### Skydio X2

The Skydio X2 drone model is defined in `skydio_x2/x2.xml` with assets provided under the Apache 2.0 license [skydio_x2/README.md:12](). It uses explicit individual rotor geoms and motor actuators mapped to four thrust sites (`thrust1` through `thrust4`) [skydio_x2/x2.xml:47-59](). For detailed information, see [Skydio X2](#7.2).

Sources: [skydio_x2/README.md:10-20](), [skydio_x2/x2.xml:1-70]()

## Rotor and Thrust Actuator Modeling

Aerial models in the collection adopt different abstraction levels for propulsion:

1. **Body-Frame Aggregate Actuation (`cf2.xml`)**: Combines total vertical thrust and 3-axis moments into a single actuation site (`actuation`) using configuration gear matrices [bitcraze_crazyflie_2/cf2.xml:117-122]().
2. **Individual Rotor Actuation (`x2.xml`)**: Maps separate motor instances directly to individual propeller sites (`thrust1` to `thrust4`) with explicit torque coefficients via the `gear` attribute [skydio_x2/x2.xml:54-59]().

```mermaid
graph TD
    subgraph "Actuation Paradigms"
        CF2_Approach["Aggregate Body Actuation\n[bitcraze_crazyflie_2/cf2.xml:117-122]()"]
        X2_Approach["Distributed Rotor Actuation\n[skydio_x2/x2.xml:54-59]()"]
        
        CF2_Approach --> CF2_Motors["Motors for body_thrust,\nx_moment, y_moment, z_moment"]
        X2_Approach --> X2_Motors["Motors for thrust1,\nthrust2, thrust3, thrust4"]
    end
```

Sources: [bitcraze_crazyflie_2/cf2.xml:117-122](), [skydio_x2/x2.xml:54-59]()

---

# Page: Bitcraze Crazyflie 2

# Bitcraze Crazyflie 2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitcraze_crazyflie_2/LICENSE](bitcraze_crazyflie_2/LICENSE)
- [bitcraze_crazyflie_2/README.md](bitcraze_crazyflie_2/README.md)
- [bitcraze_crazyflie_2/cf2.png](bitcraze_crazyflie_2/cf2.png)
- [bitcraze_crazyflie_2/cf2.xml](bitcraze_crazyflie_2/cf2.xml)

</details>



## Purpose and Scope

This document provides detailed technical information about the Bitcraze Crazyflie 2 quadrotor model implemented in MuJoCo Menagerie. It covers the model's structure, physical properties, actuation system, and sensing capabilities, specifically focusing on the MJCF representation used for simulation in MuJoCo. This documentation is intended for users who want to understand or utilize the Crazyflie 2 model for robotics research and simulation.

Sources: [bitcraze_crazyflie_2/README.md:1-14]()

## Model Overview

The Bitcraze Crazyflie 2 is a small, lightweight quadrotor drone model that has been converted from the publicly available ROS description to MuJoCo's MJCF format. The model requires MuJoCo 2.2.2 or later for proper operation. It features a detailed visual representation with collision meshes, accurate inertial properties, and a simplified actuation system.

Key specifications:
- Mass: 0.027 kg (27 grams)
- Inertia tensor (diagonal): [2.3951e-5, 2.3951e-5, 3.2347e-5] kg⋅m²
- Origin-centered inertial frame

The model uses the RK4 integrator with standard atmospheric properties:
- Air density: 1.225 kg/m³
- Air viscosity: 1.8e-5 Pa⋅s

Sources: [bitcraze_crazyflie_2/README.md:5-9](), [bitcraze_crazyflie_2/cf2.xml:1-4](), [bitcraze_crazyflie_2/cf2.xml:71]()

## Model Structure

### Physical Components

The Crazyflie 2 model consists of a single rigid body with detailed visual and collision meshes. The model includes:
- 7 visual mesh components with different materials for realistic appearance
- 32 collision mesh components for accurate physical interaction
- A free joint allowing full 6-DOF motion
- Attachment sites for sensors and actuators

The model's physical structure is defined as follows:

```mermaid
graph TD
    subgraph "Crazyflie 2 Model Structure"
        CF2["cf2 body"]
        FJ["freejoint"]
        VM["Visual Meshes (7)"]
        CM["Collision Meshes (32)"]
        IMU["imu site"]
        ACT["actuation site"]
        
        CF2 --> FJ
        CF2 --> VM
        CF2 --> CM
        CF2 --> IMU
        CF2 --> ACT
    end
```
Sources: [bitcraze_crazyflie_2/cf2.xml:68-114]()

### Mesh Components

The model uses multiple mesh files to represent both visual appearance and collision geometry:
- Visual meshes (7 components): Represent different parts of the drone with various materials
- Collision meshes (32 components): Used for physical interaction simulation

Materials used in the visual representation include:
- `propeller_plastic`: For the propellers
- `medium_gloss_plastic`: For certain body components 
- `polished_gold`: For metallic-appearing elements
- `body_frame_plastic`: For the main frame
- And others for detailed visual fidelity

Sources: [bitcraze_crazyflie_2/cf2.xml:17-66](), [bitcraze_crazyflie_2/cf2.xml:73-79]()

## Actuation System

The Crazyflie 2 model uses a simplified actuation approach, with four actuators representing the combined effects of the four propellers:

1. `body_thrust`: Represents the total thrust force along the z-axis (0 to 0.35 N)
2. `x_moment`: Controls roll rotation (-1 to 1, scaled by 1e-5 Nm)
3. `y_moment`: Controls pitch rotation (-1 to 1, scaled by 1e-5 Nm)
4. `z_moment`: Controls yaw rotation (-1 to 1, scaled by 1e-5 Nm)

All actuators are attached to the "actuation" site located at the drone's center of mass.

```mermaid
graph TD
    subgraph "Crazyflie 2 Actuation System"
        ACT["actuation site"]
        
        BT["body_thrust motor
        (z-axis force)"]
        
        XM["x_moment motor
        (roll control)"]
        
        YM["y_moment motor
        (pitch control)"]
        
        ZM["z_moment motor
        (yaw control)"]
        
        ACT --> BT
        ACT --> XM
        ACT --> YM
        ACT --> ZM
    end
```
Sources: [bitcraze_crazyflie_2/cf2.xml:117-122](), [bitcraze_crazyflie_2/README.md:22]()

## Sensing Capabilities

The model includes three sensor types attached to the "imu" site:

1. `body_gyro`: Gyroscope sensor for angular velocity measurement
2. `body_linacc`: Accelerometer for linear acceleration measurement
3. `body_quat`: Quaternion sensor for orientation measurement

These sensors simulate the IMU (Inertial Measurement Unit) capabilities of the physical Crazyflie 2 drone, providing feedback necessary for stabilization and control algorithms.

```mermaid
graph TD
    subgraph "Crazyflie 2 Sensing System"
        IMU["imu site"]
        GYRO["body_gyro
        (angular velocity)"]
        ACC["body_linacc
        (linear acceleration)"]
        QUAT["body_quat
        (orientation)"]
        
        IMU --> GYRO
        IMU --> ACC
        IMU --> QUAT
    end
```
Sources: [bitcraze_crazyflie_2/cf2.xml:124-128]()

## Model Usage and Keyframes

The model includes a predefined "hover" keyframe that positions the drone at a height of 0.1 meters with appropriate control inputs to maintain stable hovering:
- Position: [0, 0, 0.1]
- Orientation: [1, 0, 0, 0] (quaternion)
- Control values: [0.26487, 0, 0, 0]

This keyframe can be used as a starting point for simulation or to reset the drone to a stable hovering state.

Sources: [bitcraze_crazyflie_2/cf2.xml:130-132]()

## Model Conversion Process

The Crazyflie 2 model was converted from URDF to MJCF format through the following process:

1. Converting DAE mesh files to OBJ format using Blender
2. Processing the OBJ files with obj2mjcf tool
3. Adding a freejoint and lighting elements
4. Setting inertial properties based on the manufacturer's datasheet and MIT's system identification research
5. Adding thrust and moment actuators at the inertial frame
6. Creating a scene file with environmental elements

```mermaid
graph LR
    subgraph "URDF to MJCF Conversion Process"
        URDF["ROS URDF Description"]
        DAE["DAE Mesh Files"]
        OBJ["OBJ Mesh Files"]
        MJCF["MuJoCo MJCF Model"]
        SCENE["Scene XML"]
        
        URDF --> DAE
        DAE -->|"Blender"| OBJ
        OBJ -->|"obj2mjcf"| MJCF
        MJCF -->|"Add freejoint,
        inertia, actuators"| MJCF
        MJCF --> SCENE
    end
```
Sources: [bitcraze_crazyflie_2/README.md:15-24]()

## Complete Model Diagram

```mermaid
graph TD
    subgraph "Bitcraze Crazyflie 2 Model"
        CF2["cf2 body"]
        
        subgraph "Physical Components"
            FJ["freejoint"]
            INERTIA["inertial
            mass=0.027kg
            diaginertia=[2.4e-5,2.4e-5,3.2e-5]"]
            VM["Visual Meshes (7)"]
            CM["Collision Meshes (32)"]
        end
        
        subgraph "Attachment Sites"
            IMU["imu site"]
            ACT["actuation site"]
        end
        
        subgraph "Actuators"
            BT["body_thrust
            (0 to 0.35N)"]
            XM["x_moment
            (-1 to 1)"]
            YM["y_moment
            (-1 to 1)"]
            ZM["z_moment
            (-1 to 1)"]
        end
        
        subgraph "Sensors"
            GYRO["body_gyro"]
            ACC["body_linacc"]
            QUAT["body_quat"]
        end
        
        CF2 --> FJ
        CF2 --> INERTIA
        CF2 --> VM
        CF2 --> CM
        CF2 --> IMU
        CF2 --> ACT
        
        ACT --> BT
        ACT --> XM
        ACT --> YM
        ACT --> ZM
        
        IMU --> GYRO
        IMU --> ACC
        IMU --> QUAT
    end
```
Sources: [bitcraze_crazyflie_2/cf2.xml:1-133]()

## License

The Bitcraze Crazyflie 2 model is released under the MIT License, allowing for free use, modification, and distribution with proper attribution.

Sources: [bitcraze_crazyflie_2/LICENSE:1-9](), [bitcraze_crazyflie_2/README.md:25-27]()

---

# Page: Skydio X2

# Skydio X2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skydio_x2/LICENSE](skydio_x2/LICENSE)
- [skydio_x2/README.md](skydio_x2/README.md)
- [skydio_x2/assets/X2_lowpoly.obj](skydio_x2/assets/X2_lowpoly.obj)
- [skydio_x2/assets/X2_lowpoly_texture_SpinningProps_1024.png](skydio_x2/assets/X2_lowpoly_texture_SpinningProps_1024.png)
- [skydio_x2/scene.xml](skydio_x2/scene.xml)
- [skydio_x2/x2.png](skydio_x2/x2.png)
- [skydio_x2/x2.xml](skydio_x2/x2.xml)

</details>



## Purpose and Scope

This section documents the Skydio X2 quadrotor model provided within the MuJoCo Menagerie repository [skydio_x2/README.md:1-12](). The model provides a simulation-ready MJCF description of the Skydio X2 reconnaissance and inspection drone [skydio_x2/README.md:1-12](). It defines the physical dimensions, mass distribution, collision geometries, rotor specifications, actuation mappings, sensors, and default hover keyframes required for aerial robotics simulations under MuJoCo 2.2.2 or later [skydio_x2/README.md:1-4]().

Sources: [skydio_x2/README.md:1-12]()

---

## 1. Model Architecture & MJCF Structure (`x2.xml`)

The main robot description file `skydio_x2/x2.xml` sets up compilation flags, default styling classes, mesh assets, and world body components for the drone [skydio_x2/x2.xml:1-70](). 

### Compiler and Global Options
* **Compiler**: Uses `autolimits="true"` to automatically resolve joint and actuator limits, with assets resolved relative to the `assets` directory [skydio_x2/x2.xml:2]().
* **Simulation Options**: Configured with a default timestep of `0.01` seconds, atmospheric density `density="1.225"` $\text{kg/m}^3$, and fluid viscosity `viscosity="1.8e-5"` Pa·s to approximate standard sea-level air properties [skydio_x2/x2.xml:4]().

### Default Classes
The `<default>` section defines a primary class hierarchy under class `x2` [skydio_x2/x2.xml:6-22]():
* **Base Defaults**: Sets default `geom` mass to `0`, motor control range to `0` to `13`, and mesh scale to `0.01 0.01 0.01` [skydio_x2/x2.xml:7-10]().
* **Visual Class (`visual`)**: Assigned to geom group `2`, rendered using mesh geometry with contact filtering disabled (`contype="0"`, `conaffinity="0"`) [skydio_x2/x2.xml:11-13]().
* **Collision Class (`collision`)**: Assigned to geom group `3` using box primitives, containing a nested `rotor` sub-class configured as ellipsoids of size `.13 .13 .01` [skydio_x2/x2.xml:14-19]().
* **Sites**: Defaults all sites to group `5` [skydio_x2/x2.xml:20]().

### Asset Declarations
The model loads textures and 3D meshes from the local assets directory [skydio_x2/x2.xml:24-30]():
* `X2_lowpoly_texture_SpinningProps_1024.png`: Low-poly texture map [skydio_x2/x2.xml:25]()
* `phong3SG`: Phong material linking the texture [skydio_x2/x2.xml:26]()
* `invisible`: Transparent material (`rgba="0 0 0 0"`) used for hidden collision or visual elements [skydio_x2/x2.xml:27]()
* `X2_lowpoly.obj`: The primary 3D mesh for the drone body [skydio_x2/x2.xml:29]()

```mermaid
graph TD
    subcode["skydio_x2/x2.xml"]
    compiler["compiler (autolimits=true)"] --> options["option (timestep=0.01)"]
    options --> defaults["default (class=x2)"]
    defaults --> visual["default (class=visual)"]
    defaults --> collision["default (class=collision)"]
    collision --> rotorClass["default (class=rotor)"]
    
    subcode --> assets["asset"]
    assets --> meshAsset["mesh (file=X2_lowpoly.obj)"]
    assets --> matAsset["material (name=phong3SG)"]
```

Sources: [skydio_x2/x2.xml:1-30]()

---

## 2. Body Kinematics, Inertia & Rotor Layout

The root body `x2` represents the main chassis of the drone, connected to the world via a `<freejoint/>` at initial position `pos="0 0 0.1"` [skydio_x2/x2.xml:33-34]().

### Sensors and Tracking
* **Camera**: A tracking camera named `track` is positioned at `-1 0 .5` with mode `trackcom` [skydio_x2/x2.xml:35]().
* **IMU Site**: A site named `imu` is located at `pos="0 0 .02"` to serve as the attachment point for inertial sensors [skydio_x2/x2.xml:36]().

### Geometries and Rotors
The chassis integrates multiple visual and collision primitives [skydio_x2/x2.xml:37-51]():
* **Visual Geometry**: Uses the `X2_lowpoly` mesh with `phong3SG` material and an orientation quaternion `quat="0 0 1 1"` [skydio_x2/x2.xml:37](). An invisible ellipsoid body geom (`size=".16 .04 .02"`, mass `.325`) provides additional distributed mass [skydio_x2/x2.xml:46]().
* **Collision Boxes**: Four distinct box geoms (`class="collision"`) approximate the frame's physical footprint [skydio_x2/x2.xml:38-41]().
* **Rotors**: Four rotor geoms (`rotor1` through `rotor4`) of class `rotor` are positioned at distinct corners of the frame, each assigned a mass of `.25` kg [skydio_x2/x2.xml:42-45]().
* **Thrust Sites**: Corresponding thrust application sites (`thrust1` to `thrust4`) share identical coordinate locations with the rotors [skydio_x2/x2.xml:47-50]().

```mermaid
graph TD
    World["worldbody"] --> X2Body["body (name=x2)"]
    X2Body --> FJ["freejoint"]
    X2Body --> Cam["camera (name=track)"]
    X2Body --> IMUSite["site (name=imu)"]
    X2Body --> VisGeom["geom (class=visual)"]
    X2Body --> ColGeoms["geom (class=collision) x4"]
    X2Body --> Rotors["geom (name=rotor1..4, mass=0.25)"]
    X2Body --> ThrustSites["site (name=thrust1..4)"]
```

Sources: [skydio_x2/x2.xml:32-52]()

---

## 3. Actuation, Sensors and Keyframes

### Actuators
The drone uses four motor actuators mapped to the respective thrust sites [skydio_x2/x2.xml:54-59]():
* Each motor references class `x2` with control range `0 13` [skydio_x2/x2.xml:9,54-59]().
* **Gear Matrix**: The gear attribute `gear="0 0 1 0 0 -.0201"` (and alternate sign `.0201` for opposing rotors) couples vertical force generation with proportional reaction torque around the yaw axis, simulating aerodynamic propeller drag [skydio_x2/x2.xml:55-58]().

### Sensors
Inertial measurement data is sampled via three sensor primitives linked to the `imu` site [skydio_x2/x2.xml:61-65]():
* `body_gyro`: Measures angular velocity via `<gyro>` [skydio_x2/x2.xml:62]()
* `body_linacc`: Measures linear acceleration via `<accelerometer>` [skydio_x2/x2.xml:63]()
* `body_quat`: Measures orientation via `<framequat>` [skydio_x2/x2.xml:64]()

### Keyframes
A pre-defined keyframe named `hover` specifies the nominal configuration for stable hovering [skydio_x2/x2.xml:67-69]():
* `qpos`: `0 0 .3 1 0 0 0` (position and unit quaternion orientation) [skydio_x2/x2.xml:68]()
* `ctrl`: `3.2495625 3.2495625 3.2495625 3.2495625` (equal thrust allocation across all four motors to balance the ~1.25 kg total vehicle mass) [skydio_x2/x2.xml:42-45,68]()

```mermaid
graph LR
    Ctrl["Control Inputs (ctrl)"] --> Motors["motor (name=thrust1..4)"]
    Motors --> Gears["gear (0 0 1 0 0 +/-0.0201)"]
    Gears --> ThrustSites["site (thrust1..4)"]
    ThrustSites --> X2Body["body (name=x2)"]
    X2Body --> IMUSensor["site (name=imu)"]
    IMUSensor --> Sensors["sensor (body_gyro, body_linacc, body_quat)"]
```

Sources: [skydio_x2/x2.xml:54-70]()

---

## 4. Simulation Scene (`scene.xml`)

The standalone scene configuration `skydio_x2/scene.xml` wraps `x2.xml` in an environment suitable for rendering and interactive simulation [skydio_x2/scene.xml:1-24]().

* **Inclusion**: Imports the robot definition using `<include file="x2.xml"/>` [skydio_x2/scene.xml:2]().
* **Statistics & Visuals**: Sets `meansize=".05"` and configures global rendering parameters, including headlight diffusion, ambient light levels, atmospheric haze, and elevation/azimuth orientation [skydio_x2/scene.xml:4-10]().
* **Assets**: Defines a procedural gradient skybox texture and a checkerboard floor texture (`groundplane`) with a uniform material repeat [skydio_x2/scene.xml:12-17]().
* **Worldbody Elements**: Places directional and point lights alongside a horizontal plane geom (`name="floor"`) [skydio_x2/scene.xml:19-24]().

```mermaid
graph TD
    Scene["scene.xml"] --> Include["include (file=x2.xml)"]
    Scene --> VisualOpts["visual (headlight, haze, global)"]
    Scene --> SceneAssets["asset (skybox texture, groundplane material)"]
    Scene --> SceneWorld["worldbody"]
    SceneWorld --> Lights["light x2"]
    SceneWorld --> Floor["geom (name=floor, type=plane)"]
```

Sources: [skydio_x2/scene.xml:1-24]()

---

# Page: Python Package and Repository Tooling

# Python Package and Repository Tooling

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
- [assets/dynamixel_2r-dynamixel_2r.png](assets/dynamixel_2r-dynamixel_2r.png)
- [assets/franka_fr3_v2-fr3v2.png](assets/franka_fr3_v2-fr3v2.png)
- [assets/rainbow_robotics_rby1-rby1a_1.2.png](assets/rainbow_robotics_rby1-rby1a_1.2.png)
- [assets/robotiq_2f85_v4-2f85.png](assets/robotiq_2f85_v4-2f85.png)
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [assets/robotstudio_so101-so101.png](assets/robotstudio_so101-so101.png)
- [assets/tetheria_aero_hand_open-right_hand.png](assets/tetheria_aero_hand_open-right_hand.png)
- [assets/trossen_wxai-wxai_follower.png](assets/trossen_wxai-wxai_follower.png)
- [build_registry.py](build_registry.py)
- [catalog.py](catalog.py)
- [generate_gallery.py](generate_gallery.py)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)
- [robotis_omy_3m/CHANGELOG.md](robotis_omy_3m/CHANGELOG.md)
- [robotis_omy_3m/LICENSE](robotis_omy_3m/LICENSE)
- [robotis_omy_3m/README.md](robotis_omy_3m/README.md)
- [robotis_omy_3m/assets/base_unit.stl](robotis_omy_3m/assets/base_unit.stl)
- [robotis_omy_3m/assets/link1.stl](robotis_omy_3m/assets/link1.stl)
- [robotis_omy_3m/assets/link2.stl](robotis_omy_3m/assets/link2.stl)
- [robotis_omy_3m/assets/link3.stl](robotis_omy_3m/assets/link3.stl)
- [robotis_omy_3m/assets/link4.stl](robotis_omy_3m/assets/link4.stl)

</details>



This wiki page provides an overview of the non-model code infrastructure in `mujoco_menagerie`. This includes the `mujoco-menagerie` Python package (`python/`), registry and gallery generation scripts (`build_registry.py`, `generate_gallery.py`, `catalog.py`), formatting and validation utilities (`format_xml.py`), testing frameworks (`test/`, `python/tests/`), and CI/release workflows (`Makefile`, `.github/workflows/`).

For deep technical details, please refer to the child pages:
- [mujoco_menagerie Python Package](#8.1)
- [Catalog, Registry and Gallery Generation](#8.2)
- [Testing Framework](#8.3)
- [CI, Formatting and Release Workflows](#8.4)

---

## Architecture and Tooling Overview

The repository combines model directories with a robust Python package ecosystem and automation scripts that validate assets, compile MJCF closures, render gallery thumbnails, and publish releases to PyPI.

```mermaid
graph TD
    subgraph "Natural Language / User Space"
        UserReq["User Requests Model"] --> PythonAPI["Python mm.load() API"]
        Contributor["Contributor Commit"] --> MakefileCmd["Makefile Commands"]
    end

    subgraph "Code Entity Space"
        PythonAPI --> PackageCore["mujoco_menagerie/__init__.py"]
        PackageCore --> ClosureFunc["_closure.py: closure() / assets_dict()"]
        ClosureFunc --> RegistryJSON["mujoco_menagerie/registry.json"]
        
        MakefileCmd --> BuildRegScript["build_registry.py"]
        MakefileCmd --> GenGalleryScript["generate_gallery.py"]
        BuildRegScript --> RegistryJSON
        GenGalleryScript --> CatalogPy["catalog.py: MODEL_MAP / PREVIEW_OVERRIDES"]
    end

    Sources: [python/DOC.md:1-122](), [Makefile:1-49](), [catalog.py:1-172]()
```

---

## 8.1 mujoco_menagerie Python Package

The `mujoco-menagerie` Python package located under `python/` provides programmatic access to all curated models, handling content-addressed caching, file closures, dependency tracking, and dynamic loading via `mujoco.MjSpec` [README.md:119-134](), [python/DOC.md:1-85]().

For detailed APIs (`mm.load()`, `mm.get()`, `mm.names()`, cache management, CLI commands, and error handling), see [mujoco_menagerie Python Package](#8.1).

Sources: [README.md:113-134](), [python/DOC.md:1-85]()

---

## 8.2 Catalog, Registry and Gallery Generation

Metadata management across the repository relies on shared catalog definitions and automated generation scripts:
- `catalog.py` defines model taxonomy (`ModelType`), display name overrides, and preview paths [catalog.py:23-167]().
- `build_registry.py` compiles model directory closures into content-addressed archives and generates `registry.json`.
- `generate_gallery.py` renders thumbnail previews using `mujoco` and injects categorized model tables directly into `README.md` [generate_gallery.py:1-45]().

```mermaid
graph TD
    subgraph "Catalog & Generation Scripts"
        Catalog["catalog.py: MODEL_MAP"] --> BuildReg["build_registry.py"]
        Catalog --> GenGal["generate_gallery.py"]
        ModelDirs["Model Directories (e.g., unitree_go2/)"] --> BuildReg
        ModelDirs --> GenGal
        BuildReg --> RegJSON["mujoco_menagerie/registry.json"]
        GenGal --> ReadmeGallery["README.md Gallery Tables"]
    end

    Sources: [catalog.py:74-147](), [generate_gallery.py:1-45](), [CHANGELOG.md:9-12]()
```

For full details on taxonomy, archive registries, and thumbnail generation, see [Catalog, Registry and Gallery Generation](#8.2).

Sources: [catalog.py:1-172](), [generate_gallery.py:1-45](), [CHANGELOG.md:9-12]()

---

## 8.3 Testing Framework

Repository validation is split across structural, simulation, and package tests:
- `test/model_test.py` and `model_dir_test.py` check MJCF compilation, keyframe stability, and directory-structure conformance.
- `python/tests/` verifies closure computation, asset dictionary collision detection, and package smoke tests [python/tests/test_closure.py:33-80]().

For details on test fixtures, isolation tests, and simulation stability checks, see [Testing Framework](#8.3).

Sources: [python/tests/test_closure.py:33-80](), [.github/workflows/build.yml:1-36]()

---

## 8.4 CI, Formatting and Release Workflows

Local development and continuous integration are orchestrated via a top-level `Makefile` and GitHub Actions workflows (`build.yml`, `pre-commit.yml`, `release.yml`) [.github/workflows/build.yml:1-36](), [.github/workflows/pre-commit.yml:1-21](), [Makefile:1-49]().

```mermaid
graph TD
    subgraph "Code Entity Space - Workflows & Targets"
        MakeInstall["Makefile: install / check / test / all"] --> PreCommit["pre-commit hooks"]
        PreCommit --> FormatXML["format_xml.py"]
        PreCommit --> LicenseCheck["regenerate_license.py"]
        
        GHBuild[".github/workflows/build.yml"] --> PytestRun["pytest -n auto"]
        GHPreCommit[".github/workflows/pre-commit.yml"] --> PreCommitRun["pre-commit run --all-files"]
        GHRelease[".github/workflows/release.yml"] --> PublishPyPI["PyPI Trusted Publisher"]
    end

    Sources: [Makefile:1-49](), [.github/workflows/build.yml:1-36](), [.github/workflows/pre-commit.yml:1-21]()
```

For detailed build targets, pre-commit integration rules, XML formatting enforcement (`format_xml.py`), and release pipelines, see [CI, Formatting and Release Workflows](#8.4).

Sources: [Makefile:1-49](), [.github/workflows/build.yml:1-36](), [.github/workflows/pre-commit.yml:1-21](), [CHANGELOG.md:17-27]()

---

# Page: mujoco_menagerie Python Package

# mujoco_menagerie Python Package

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
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [build_registry.py](build_registry.py)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)

</details>



The `python/` package provides a programmatic Python interface and command-line tool to discover, download, cache, and load MuJoCo Menagerie models as native `mujoco.MjModel` instances or editable `mujoco.MjSpec` objects [README.md:113-134](), [python/DOC.md:1-31](). It isolates consumers from manual Git checkouts by packing models into content-addressed archives backed by a static `registry.json` manifest [CHANGELOG.md:9-12]().

---

## 1. Core APIs (`load`, `get`, `names`) and Data Flow

The package exposes a high-level API for model discovery and instantiation [python/DOC.md:12-30]():
- `mm.names()`: Returns a sorted tuple of all registered model names in the collection.
- `mm.robots(category)`: Filters models by functional category (e.g., `'humanoid'`, `'arm'`, `'quadruped'`, `'mobile_manipulator'`) [python/DOC.md:16]().
- `mm.get(name)`: Returns a model handle object containing metadata (`display_name`, `license`, `oid`, `entry_names`, `default_scene`, `default_model`) without downloading raw assets yet [python/DOC.md:17-21]().
- `mm.load(name, cache=...)`: Resolves, downloads (if cold), extracts, and compiles the default scene or model into an `MjModel` instance [README.md:122](), [python/DOC.md:26](), [python/DOC.md:83]().

```mermaid
title "Natural-to-Code Map: Model Discovery and Loading Data Flow"
graph TD
    A["User Request: mm.load('unitree_go2')"] --> B["Python API: mm.get(name)"]
    B --> C["Registry Manifest: registry.json"]
    C --> D["Cache Manager: Cache.get_or_download()"]
    D --> E["Archive Extractor: _archive.extract()"]
    E --> F["File Closure Engine: _closure.closure()"]
    F --> G["MuJoCo Compilation: mujoco.MjModel.from_xml_path()"]
    G --> H["Returned Model: MjModel"]

    subclass A,B,C,D,E,F,G,H nodeStyle
```

Sources: `python/DOC.md:12-31](), [build_registry.py:35-107]()`

---

## 2. Caching, Archives, and Content-Addressed Storage

Models are distributed as compressed content-addressed tarballs (`<name>-<oid_prefix>.tar.xz`) hosted on GitHub releases [CHANGELOG.md:9-12](), [python/DOC.md:89](). The `Cache` class handles local storage, cache verification, prefetching, and pruning [python/DOC.md:77-84]().

### Cache Configuration Parameters

| Parameter | Argument / Method | Environment Variable | Default Path / Value |
| :--- | :--- | :--- | :--- |
| **Cache Directory** | `mm.Cache(dir=)` | `MENAGERIE_CACHE_DIR` | `~/.cache/mujoco_menagerie` (Linux/macOS), `%LOCALAPPDATA%\mujoco_menagerie\cache` (Windows) [python/DOC.md:88]() |
| **Archive Source** | `mm.Cache(base_url=)` | `MENAGERIE_BASE_URL` | GitHub Release URL for the current pinned package tag [python/DOC.md:89]() |
| **Local Override** | `mm.Cache(root=)` | `MENAGERIE_ROOT` | Unset (bypasses cache and reads directly from a local Git checkout directory) [python/DOC.md:90-91]() |

Cache utility functions include `mm.prefetch()` (downloading selected models or the entire suite) [python/DOC.md:80](), `mm.prune()` (deleting models unreferenced by the current package version) [python/DOC.md:81](), and `mm.clear()` (wiping the cache directory) [python/DOC.md:82](). Concurrent cold starts are safe as model directories are written atomically (either complete or absent) [python/DOC.md:92]().

Sources: `python/DOC.md:77-95]()`

---

## 3. File Closure Computation and Asset Management

To build self-contained archives and allow memory-based loading via `mujoco.MjModel.from_xml_string()`, the package computes exact *file closures* for every XML entry point [python/DOC.md:71-73](), [python/tests/test_closure.py:33-40]().

The closure engine (`_closure.closure()`) parses MJCF XML trees recursively, following `<include>` elements and respecting compiler asset directives (`meshdir`, `texturedir`) [python/tests/test_closure.py:33-40](). It guarantees that all referenced meshes, heightfields, texture maps, and nested submodels are included without leaking path references outside the model root directory [python/tests/test_closure.py:42-51]().

```mermaid
title "Natural-to-Code Map: File Closure & Asset Dictionary Resolution"
graph TD
    A["XML Entry Point: scene.xml"] --> B["Closure Scanner: _closure.closure(xml_path, root_dir)"]
    B --> C["XML Parser & Include Traverser: ET.iter('include')"]
    C --> D["Path Verifier: assert file_path.is_relative_to(root_dir)"]
    D --> E["Asset Map Builder: _closure.assets_dict(files, root_dir)"]
    E --> F{"Basename Collision Check"}
    F -- "Collision Detected" --> G["Raise AssetCollisionError"]
    F -- "Unique Basenames" --> H["Bytes Dictionary: dict[str, bytes]"]
    H --> I["In-Memory Compilation: mujoco.MjModel.from_xml_string()"]

    subclass A,B,C,D,E,F,G,H,I nodeStyle
```

### Basename Collisions and Exceptions
Some model directories (such as `pal_talos`, `robotis_op3`, and `ufactory_lite6`) contain asset files with identical basenames in different subdirectories [python/DOC.md:75](), [python/tests/test_closure.py:120](). Because MuJoCo's in-memory XML loader indexes assets by their filename basenames, `assets_dict()` validates uniqueness and raises an `AssetCollisionError` if collisions occur [python/tests/test_closure.py:54-68]().

Sources: `python/DOC.md:71-75](), [python/tests/test_closure.py:23-120]()`

---

## 4. Registry Generation (`registry.json`)

The static manifest `python/src/mujoco_menagerie/registry.json` maps every model to its entry points, content hashes, sizes, and default configurations [build_registry.py:35-107](). It is automatically derived from the Git repository state by running `build_registry.py` [CHANGELOG.md:9-12](), [python/DOC.md:113]().

```python
# Conceptual layout of entry point resolution in build_registry.py
entry_points = {
    x.stem: {
        'kind': 'scene' if 'scene' in x.stem else 'robot',
        'file': x.name,
    }
    for x in sorted(d.glob('*.xml'))
    if compile_error(x) is None
}
```
[build_registry.py:59-66]()

The script inspects `HEAD` commit trees to extract object IDs (`oid`), computes file closures for every valid XML file, compiles them in a temporary directory to verify isolation, writes out `tar.xz` archives into `python/dist-assets/`, and calculates SHA-256 digests and file sizes [build_registry.py:55-107]().

Sources: `build_registry.py:1-210](), [CHANGELOG.md:9-12]()`

---

## 5. Command Line Interface (CLI) and Error Handling

The package provides a command-line interface accessible via `python -m mujoco_menagerie` or `uvx mujoco-menagerie` [README.md:131](), [python/DOC.md:96-100]().

### CLI Commands Reference

| Subcommand | Arguments | Description |
| :--- | :--- | :--- |
| `names` | None | Prints all available model names [python/DOC.md:99]() |
| `info` | `NAME` | Displays metadata, license, OID, and entry points for a model [python/DOC.md:99]() |
| `path` | `NAME [ENTRY]` | Outputs the local file system path to the model files [python/DOC.md:99]() |
| `view` | `NAME [ENTRY]` | Launches the interactive MuJoCo viewer for the specified model/scene [python/DOC.md:99]() |
| `prefetch` | `[NAME...]` | Downloads and caches specified models (or all models if omitted) [python/DOC.md:99]() |
| `verify` | `[NAME...]` | Verifies integrity and compilation of cached models [python/DOC.md:99]() |
| `prune` | None | Deletes cached models no longer referenced by the current package version [python/DOC.md:99]() |
| `clear` | `[-y]` | Wipes the entire local Menagerie cache directory [python/DOC.md:99]() |

### Error Hierarchy
- `MenagerieError`: Base exception class raised for missing models, invalid paths, or broken closure references [python/tests/test_closure.py:23-24](), [python/tests/test_closure.py:42-51]().
- `AssetCollisionError`: Subclass of `MenagerieError` raised when asset file closures contain conflicting filename basenames that would confuse MuJoCo's asset loader [python/tests/test_closure.py:23](), [python/tests/test_closure.py:54-68]().

Sources: `python/DOC.md:96-100](), [python/tests/test_closure.py:23-68]()`

---

# Page: Catalog, Registry and Gallery Generation

# Catalog, Registry and Gallery Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/aloha-aloha.png](assets/aloha-aloha.png)
- [assets/anybotics_anymal_b-anymal_b.png](assets/anybotics_anymal_b-anymal_b.png)
- [assets/anybotics_anymal_c-anymal_c.png](assets/anybotics_anymal_c-anymal_c.png)
- [assets/banner.png](assets/banner.png)
- [assets/booster_t1-t1.png](assets/booster_t1-t1.png)
- [assets/boston_dynamics_spot-spot_arm.png](assets/boston_dynamics_spot-spot_arm.png)
- [assets/dynamixel_2r-dynamixel_2r.png](assets/dynamixel_2r-dynamixel_2r.png)
- [assets/flexiv_rizon4-flexiv_rizon4.png](assets/flexiv_rizon4-flexiv_rizon4.png)
- [assets/franka_fr3-fr3.png](assets/franka_fr3-fr3.png)
- [assets/franka_fr3_v2-fr3v2.png](assets/franka_fr3_v2-fr3v2.png)
- [assets/google_barkour_v0-barkour_v0.png](assets/google_barkour_v0-barkour_v0.png)
- [assets/google_barkour_vb-barkour_vb.png](assets/google_barkour_vb-barkour_vb.png)
- [assets/kinova_gen3-gen3.png](assets/kinova_gen3-gen3.png)
- [assets/leap_hand-left_hand.png](assets/leap_hand-left_hand.png)
- [assets/pal_talos-talos.png](assets/pal_talos-talos.png)
- [assets/rainbow_robotics_rby1-rby1a_1.2.png](assets/rainbow_robotics_rby1-rby1a_1.2.png)
- [assets/robotiq_2f85_v4-2f85.png](assets/robotiq_2f85_v4-2f85.png)
- [assets/robotis_op3-op3.png](assets/robotis_op3-op3.png)
- [assets/robotstudio_so101-so101.png](assets/robotstudio_so101-so101.png)
- [assets/shadow_dexee-shadow_dexee.png](assets/shadow_dexee-shadow_dexee.png)
- [assets/tetheria_aero_hand_open-right_hand.png](assets/tetheria_aero_hand_open-right_hand.png)
- [assets/trossen_vx300s-vx300s.png](assets/trossen_vx300s-vx300s.png)
- [assets/trossen_wxai-wxai_follower.png](assets/trossen_wxai-wxai_follower.png)
- [assets/ufactory_lite6-lite6.png](assets/ufactory_lite6-lite6.png)
- [assets/ufactory_xarm7-hand.png](assets/ufactory_xarm7-hand.png)
- [assets/ufactory_xarm7-xarm7.png](assets/ufactory_xarm7-xarm7.png)
- [assets/unitree_a1-a1.png](assets/unitree_a1-a1.png)
- [catalog.py](catalog.py)
- [generate_gallery.py](generate_gallery.py)
- [robotis_omy_3m/CHANGELOG.md](robotis_omy_3m/CHANGELOG.md)
- [robotis_omy_3m/LICENSE](robotis_omy_3m/LICENSE)
- [robotis_omy_3m/README.md](robotis_omy_3m/README.md)
- [robotis_omy_3m/assets/base_unit.stl](robotis_omy_3m/assets/base_unit.stl)
- [robotis_omy_3m/assets/link1.stl](robotis_omy_3m/assets/link1.stl)
- [robotis_omy_3m/assets/link2.stl](robotis_omy_3m/assets/link2.stl)
- [robotis_omy_3m/assets/link3.stl](robotis_omy_3m/assets/link3.stl)
- [robotis_omy_3m/assets/link4.stl](robotis_omy_3m/assets/link4.stl)

</details>



This document provides a technical specification of the cataloging, archive registration, and gallery generation infrastructure within the `mujoco_menagerie` codebase. These utilities manage model taxonomy, derive visual previews, compute content-addressed registry archives, and automate README documentation updates.

---

## 1. Model Taxonomy and Metadata (`catalog.py`)

The repository maintains a structured taxonomy of all loaded robots and assets using `catalog.py`. This module defines the core categorization enums, display name overrides, global model mappings, preview path configurations, and licensing detection utilities.

### Model Categories (`ModelType`)
All models are classified into discrete operational categories via the `ModelType` integer enumeration class [catalog.py:23-35]():
* `ARM` (0)
* `DUAL_ARM` (1)
* `END_EFFECTOR` (2)
* `MOBILE_MANIPULATOR` (3)
* `MOBILE_BASE` (4)
* `QUADRUPED` (5)
* `BIPED` (6)
* `HUMANOID` (7)
* `DRONE` (8)
* `BIOMECHANICAL` (9)
* `MISC` (10)

### Mapping and Resolution Functions
* `MODEL_MAP`: A global dictionary mapping repository-relative model descriptors (`<maker>/<model>`) to their respective `ModelType` enum values [catalog.py:74-147]().
* `DISPLAY_NAME_OVERRIDE`: A dictionary holding explicit display name overrides for models whose directory-level README titles are overly verbose or non-standard [catalog.py:41-46]().
* `display_name(robot)`: Extracts the human-readable model name. If the robot key exists in `DISPLAY_NAME_OVERRIDE`, it returns that value; otherwise, it parses the first markdown header line from `<maker>/README.md`, strips trailing suffix noise via `_README_TITLE_SUFFIX`, and falls back to the raw directory name [catalog.py:55-71]().
* `PREVIEW_OVERRIDES`: Specifies alternative XML entrypoints for preview rendering when `<maker>/scene.xml` does not exist or targets a composite scene instead of a standalone component [catalog.py:153-167]().
* `preview_path(robot, robot_maker)`: Resolves the target MJCF file path for rendering previews, consulting `PREVIEW_OVERRIDES` before defaulting to `f'{robot_maker}/scene.xml'` [catalog.py:170-171]().
* `detect_license(license_path)`: Scans a given license file to classify its terms [catalog.py:174-186]().

### Diagram: Model Taxonomy and Metadata Architecture
```mermaid
graph TD
    A["UserRequest"] --> B["catalog.py:display_name()"]
    A --> C["catalog.py:preview_path()"]
    
    subgraph Metadata_Overrides
        B --> D["catalog.py:DISPLAY_NAME_OVERRIDE"]
        C --> E["catalog.py:PREVIEW_OVERRIDES"]
    end
    
    subgraph Core_Taxonomy
        F["catalog.py:MODEL_MAP"] --> G["catalog.py:ModelType"]
    end
    
    B --> F
    C --> F
```
*Sources: [catalog.py:23-186]()*

---

## 2. Thumbnail Rendering and Gallery Pipeline (`generate_gallery.py`)

The `generate_gallery.py` script automates the rendering of model preview thumbnails and injects a categorized markdown table directly into `README.md` [generate_gallery.py:18-27]().

### Key Data Structures and Configuration
* `CAMERA_MAP`: Stores manual camera placement overrides for models where automatic bounding-box framing produces substandard viewing angles [generate_gallery.py:55]().
* `KEYFRAME_MAP`: Maps robot identifiers to specific joint-position configuration strings applied before rendering, ensuring models are displayed in realistic, non-singular poses [generate_gallery.py:58-88]().
* `VIEW_ANGLES`: Associates each `ModelType` with default azimuth and elevation viewing angles optimized for that robot class [generate_gallery.py:130-144]().
* `VIEW_ANGLE_OVERRIDE`: Provides specific per-robot azimuth/elevation adjustments that supersede `VIEW_ANGLES` [generate_gallery.py:123-127]().

### Core Rendering Logic
* `live_url(xml_path)`: Generates a web viewer link pointing to `live.mujoco.org` using a content-addressed or branch-pinned reference path [generate_gallery.py:102-106]().
* `posed_bounds(model, data)`: Evaluates the forward kinematics and computes the world-frame Axis-Aligned Bounding Box (AABB) across all visible geoms (excluding group 3 visual-only aids) [generate_gallery.py:152-170]().
* `auto_camera(lo, hi, model_type, robot)`: Computes an optimal camera position and orientation by framing the model's AABB from the designated view angles with a margin padding factor (`AUTO_PADDING = 1.08`) [generate_gallery.py:116-197]().

### Diagram: Gallery Generation and Rendering Pipeline
data flow from MJCF model loading through bounding-box calculation to rendered asset output.

```mermaid
graph TD
    subgraph MJCF_Input
        A["ModelXML"] --> B["mujic.MjModel.from_xml_path()"]
    end

    subgraph Pose_Evaluation
        B --> C["generate_gallery.py:KEYFRAME_MAP"]
        C --> D["mujoco.mj_forward()"]
        D --> E["generate_gallery.py:posed_bounds()"]
    end

    subgraph Camera_Framing
        E --> F["generate_gallery.py:auto_camera()"]
        F --> G["generate_gallery.py:VIEW_ANGLES"]
        F --> H["generate_gallery.py:CAMERA_MAP"]
    end

    subgraph Output_Artifacts
        F --> I["Offscreen Renderer"]
        I --> J["assets/<model>-<variant>.png"]
        I --> K["README.md Table Injection"]
    end
```
*Sources: [generate_gallery.py:102-197]()*

---

## 3. Content-Addressed Archive Registry and Assets

### Archive Registry (`build_registry.py`)
The registry generation infrastructure packages model directories into content-addressed archives (`registry.json`). This process guarantees reproducible asset distribution by tracking cryptographic hashes of files belonging to each closure set.

### Preview Assets (`assets/`)
Rendered preview images are stored centrally under the `assets/` directory. Each preview follows the naming convention `<maker>_<model>-<stem>.png` (e.g., `assets/franka_fr3_v2-fr3v2.png`, `assets/tetheria_aero_hand_open-right_hand.png`) and links directly to interactive simulations via `live_url()`.

| Asset File Path | Target Model | Category |
| :--- | :--- | :--- |
| `assets/banner.png` | Repository Banner | Misc |
| `assets/franka_fr3_v2-fr3v2.png` | Franka FR3 v2 | Arm |
| `assets/tetheria_aero_hand_open-right_hand.png` | Tetheria Aero Hand | End Effector |
| `assets/robotiq_2f85_v4-2f85.png` | Robotiq 2F-85 v4 | End Effector |
| `assets/robotstudio_so101-so101.png` | RobotStudio SO101 | Arm |

*Sources: [generate_gallery.py:18-27](), [catalog.py:74-147]()*

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamixel_2r/CHANGELOG.md](dynamixel_2r/CHANGELOG.md)
- [format_xml.py](format_xml.py)
- [iit_softfoot/CHANGELOG.md](iit_softfoot/CHANGELOG.md)
- [low_cost_robot_arm/CHANGELOG.md](low_cost_robot_arm/CHANGELOG.md)
- [pndbotics_adam_lite/CHANGELOG.md](pndbotics_adam_lite/CHANGELOG.md)
- [rainbow_robotics_rby1/CHANGELOG.md](rainbow_robotics_rby1/CHANGELOG.md)
- [rainbow_robotics_rby1/LICENSE](rainbow_robotics_rby1/LICENSE)
- [regenerate_license.py](regenerate_license.py)
- [robot_soccer_kit/CHANGELOG.md](robot_soccer_kit/CHANGELOG.md)
- [test/README.md](test/README.md)
- [test/model_dir_test.py](test/model_dir_test.py)
- [test/model_test.py](test/model_test.py)
- [test/requirements.txt](test/requirements.txt)
- [trossen_wxai/CHANGELOG.md](trossen_wxai/CHANGELOG.md)

</details>



## Purpose and Scope

The testing framework provides automated validation for all robot models and directory structures in the MuJoCo Menagerie repository. It ensures that model XML files compile successfully, simulation runs stably without warnings, base models do not embed scene lights, and model directories adhere to strict layout standards.

Sources: [test/model_test.py:14-15](), [test/model_dir_test.py:14-14]()

## Framework Overview

The testing framework is implemented using `absl.testing` and consists of two main test suites located in the `test/` directory:
1. `test/model_test.py`: Handles MuJoCo model compilation, simulation stepping with pseudorandom control noise, warning detection, and base XML light checks.
2. `test/model_dir_test.py`: Enforces directory layout rules (presence of `README.md`, `LICENSE`, `CHANGELOG.md`, `scene*.xml`) and validates `CONTRIBUTORS.md` sorting.

```mermaid
graph TD
    subgraph "TestingFramework"
        Root["_ROOT_DIR<br>test/model_test.py:27"] --> ModelTest["model_test.py"]
        Root --> DirTest["model_dir_test.py"]
        
        ModelTest --> ModelXMLs["_MODEL_XMLS<br>scene*.xml"]
        ModelTest --> BaseXMLs["_BASE_XMLS<br>*.xml"]
        
        ModelXMLs --> CompilesAndSteps["ModelsTest.test_compiles_and_steps"]
        BaseXMLs --> NoLights["ModelsTest.test_no_lights_in_base_xml"]
        
        DirTest --> LayoutTest["ModelDirLayoutTest"]
        DirTest --> ContribTest["ContributorsTest"]
    end
```

Sources: [test/model_test.py:27-41](), [test/model_dir_test.py:24-48]()

## Model Discovery and Parameters

Model discovery scans the repository root directory `_ROOT_DIR` to collect model directories (`_MODEL_DIRS`), excluding non-model top-level paths such as `assets`, `test`, `.git`, `.github`, and `opensource`.

```mermaid
flowchart TD
    A["RepositoryRoot<br>_ROOT_DIR"] --> B["IterateDirectories<br>_MODEL_DIRS"]
    B --> C["_get_xmls pattern matcher"]
    C --> D["scene*.xml<br>_MODEL_XMLS"]
    C --> E["*.xml excluding scene<br>_BASE_XMLS"]
```

Sources: [test/model_test.py:27-41](), [test/model_dir_test.py:24-28]()

Global simulation parameters govern the execution of simulation tests in `test/model_test.py`:
- `_MAX_SIM_TIME`: `0.1` seconds, the total duration for simulation sanity checks.
- `_NOISE_SCALE`: `1.0`, scaling factor for pseudorandom control noise.

Sources: [test/model_test.py:43-46]()

## Simulation Stability and Warning Checks (`ModelsTest`)

The `ModelsTest` class tests every scene XML file (`scene*.xml`) by instantiating `mujoco.MjModel` and `mujoco.MjData`, and stepping through the simulation while applying pseudorandom control noise generated via the Halton sequence (`mujoco.mju_Halton`).

```mermaid
sequenceDiagram
    participant Test as "ModelsTest.test_compiles_and_steps"
    participant Mujoco as "mujoco module"
    participant Model as "MjModel"
    participant Data as "MjData"

    Test->>Mujoco: mujoco.MjModel.from_xml_path(xml_path)
    Mujoco-->>Test: model
    Test->>Mujoco: mujoco.MjData(model)
    Mujoco-->>Test: data
    loop while data.time < _MAX_SIM_TIME
        Test->>Test: _pseudorandom_ctrlnoise(model, data, i, _NOISE_SCALE)
        Test->>Mujoco: mujoco.mj_step(model, data)
    end
    Test->>Data: check data.warning.number == 0
    alt Warnings encountered
        Test->>Test: self.fail()
    end
```

Sources: [test/model_test.py:49-90]()

## Base XML Light Validation

To maintain separation between robot definitions and scene lighting, `ModelsTest.test_no_lights_in_base_xml` parses all non-scene base XML files (`*.xml`) using `xml.etree.ElementTree` and asserts that no `<light>` elements are defined. Lights must be placed in `scene*.xml` files instead.

Sources: [test/model_test.py:39-41](), [test/model_test.py:91-97]()

## Directory Structure and Layout Validation (`ModelDirLayoutTest`)

The `ModelDirLayoutTest` class in `test/model_dir_test.py` validates that every model directory contains the mandatory set of files:
- `README.md`: Model documentation (`test/model_dir_test.py:52-56`).
- `LICENSE`: Exact filename `LICENSE` containing the model's license terms (`test/model_dir_test.py:59-64`).
- `CHANGELOG.md`: History of changes (`test/model_dir_test.py:67-71`).
- `scene*.xml`: Scene integration file (exempted for specific sensor packages like `realsense_d435i`) (`test/model_dir_test.py:74-80`).

Sources: [test/model_dir_test.py:27-81]()

## Contributors Sorting Validation (`ContributorsTest`)

`ContributorsTest` ensures that entries within `CONTRIBUTORS.md` sections (contiguous blocks starting with `- `) are strictly sorted alphabetically using case-insensitive comparison (`str.casefold`).

Sources: [test/model_dir_test.py:83-116]()

## Dependencies

The testing framework dependencies are specified in `test/requirements.txt`:
- `mujoco>=3.2.0`: Physics engine runtime and Python bindings (`test/requirements.txt:1-1`).
- `absl-py`: Google Abseil testing framework (`absltest` and `parameterized`) (`test/requirements.txt:2-2`).
- `pytest-xdist`: Parallel test execution runner (`test/requirements.txt:3-3`).

Sources: [test/requirements.txt:1-3]()

---

# Page: CI, Formatting and Release Workflows

# CI, Formatting and Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/live-pr-preview.yml](.github/workflows/live-pr-preview.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [build_registry.py](build_registry.py)
- [dynamixel_2r/CHANGELOG.md](dynamixel_2r/CHANGELOG.md)
- [format_xml.py](format_xml.py)
- [iit_softfoot/CHANGELOG.md](iit_softfoot/CHANGELOG.md)
- [low_cost_robot_arm/CHANGELOG.md](low_cost_robot_arm/CHANGELOG.md)
- [pndbotics_adam_lite/CHANGELOG.md](pndbotics_adam_lite/CHANGELOG.md)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)
- [rainbow_robotics_rby1/CHANGELOG.md](rainbow_robotics_rby1/CHANGELOG.md)
- [rainbow_robotics_rby1/LICENSE](rainbow_robotics_rby1/LICENSE)
- [regenerate_license.py](regenerate_license.py)
- [robot_soccer_kit/CHANGELOG.md](robot_soccer_kit/CHANGELOG.md)
- [test/model_dir_test.py](test/model_dir_test.py)
- [trossen_wxai/CHANGELOG.md](trossen_wxai/CHANGELOG.md)

</details>



This document details the automation infrastructure, developer tooling, XML formatting rules, license consolidation scripts, and GitHub Actions continuous integration (CI) and release pipelines for the `mujoco_menagerie` codebase.

---

## 1. Makefile Targets and Developer Setup

The repository standardizes local developer operations using a top-level `Makefile` wrapped around `uv` [CONTRIBUTING.md:26-28](). The workflow provides incremental checks as well as full CI parity checks.

The key targets exposed to developers are:
- `make install`: One-time setup that installs `pre-commit` and configures the local Git hooks [CONTRIBUTING.md:32]().
- `make check`: Executes code linting and formatting via `ruff`, MJCF XML validation and re-formatting checks via `format_xml.py`, and top-level `LICENSE` consistency checks via `regenerate_license.py` [CONTRIBUTING.md:43]().
- `make test`: Runs `pytest` across all model directories, validating MJCF compilation, structure, and simulation stability [CONTRIBUTING.md:44]().
- `make all`: Chains `make check` followed by `make test` to execute every check performed by CI [CONTRIBUTING.md:45]().
- `make registry`: Derives `python/src/mujoco_menagerie/registry.json` dynamically from the current repository checkout [python/DOC.md:113]().

```mermaid
graph TD
    Developer["Developer"] -->|Runs| MakeAll["make all"]
    MakeAll --> MakeCheck["make check"]
    MakeAll --> MakeTest["make test"]
    
    sub5["Code Entity Space"]
    MakeCheck --> Ruff["ruff lint & format"]
    MakeCheck --> FormatXML["python/format_xml.py"]
    MakeCheck --> RegLicense["python/regenerate_license.py"]
    
    MakeTest --> ModelTest["test/model_test.py"]
    MakeTest --> ModelDirTest["test/model_dir_test.py"]
```

Sources: `CONTRIBUTING.md:26-48`, `CHANGELOG.md:19-20`, `python/DOC.md:110-116`

---

## 2. MJCF XML Formatting (`format_xml.py`)

To maintain clean and uniform MJCF files across all robot models, the repository enforces strict styling rules via `format_xml.py` [CHANGELOG.md:23](). 

### Formatting Rules
- **Indentation**: Exactly 2 spaces per level [CONTRIBUTING.md:64]().
- **Quotes**: Double quotes (`"`) exclusively for all attribute values [CONTRIBUTING.md:74]().
- **Self-Closing Elements**: Empty elements are formatted as `<foo/>` with no space preceding the slash [CONTRIBUTING.md:75]().
- **Line Wrapping**: Lines wrap at 120 characters. Overflow attributes continue with an indentation of `(depth + 1) * 2` spaces [CONTRIBUTING.md:76]().
- **Attribute Normalization**: Multi-line attribute values are collapsed to single lines [CONTRIBUTING.md:78]().

Developers can run the script directly on demand [CONTRIBUTING.md:81-86]():
```bash
uv run format_xml.py --write path/to/file.xml
uv run format_xml.py --check path/to/file.xml
```

Sources: `CONTRIBUTING.md:59-92`, `CHANGELOG.md:23-24`

---

## 3. License Regeneration (`regenerate_license.py`)

Because each model directory carries its own `LICENSE` file reflecting its individual provenance, the repository maintains a consolidated, top-level `LICENSE` file at the root [regenerate_license.py:16-20](). This is managed automatically by `regenerate_license.py`.

### Implementation and Data Flow
The script performs the following steps:
1. Locates all individual model licenses via `root.glob('*/LICENSE')`, excluding internal paths like `opensource/` [regenerate_license.py:74-78]().
2. Extracts the base project license by reading `opensource/LICENSE` or falling back to the trailing block of the existing root `LICENSE` file [regenerate_license.py:34-62]().
3. Concatenates all model licenses separated by 80-character header rules (`HLINE`) denoting the model directory path [regenerate_license.py:82-94]().
4. Appends the base project license text at the tail [regenerate_license.py:89-92]().

When invoked with `--check`, it validates whether the existing root `LICENSE` file matches the freshly generated output, exiting with a non-zero status code if out of sync [regenerate_license.py:101-128]().

```mermaid
graph TD
    Start["python/regenerate_license.py"] --> Scan["root.glob('*/LICENSE')"]
    Scan --> GetBase["get_base_license()"]
    GetBase --> ReadOpensource["Read opensource/LICENSE"]
    Scan --> Concatenate["Concatenate with HLINE"]
    GetBase --> Concatenate
    Concatenate --> Output["Write or Check root/LICENSE"]
```

Sources: `regenerate_license.py:1-136`

---

## 4. GitHub Actions Workflows

Continuous integration, formatting enforcement, live visualization previews, and automated package releases are orchestrated through GitHub Actions workflows under `.github/workflows/`.

### Build & Test Workflow (`build.yml`)
Triggered on pushes and pull requests to `main`, this workflow runs two concurrent jobs [.github/workflows/build.yml:1-12]():
- **`build`**: Sets up Python 3.12 with `astral-sh/setup-uv`, caches dependencies from `test/requirements.txt`, and runs pytest across the suite via `uv run --with-requirements test/requirements.txt pytest -n auto` [.github/workflows/build.yml:13-25]().
- **`package`**: Dynamically derives the model registry via `build_registry.py` and runs the Python package test suite inside `python/` [.github/workflows/package.py:26-37]().

### Pre-commit Workflow (`pre-commit.yml`)
Runs formatting, linting, and structural assertions across all files on every push and pull request [.github/workflows/pre-commit.yml:1-21](). It installs `pre-commit` via `uv tool install pre-commit` and executes `pre-commit run --all-files --show-diff-on-failure` [.github/workflows/pre-commit.yml:20-21]().

### Live PR Preview Workflow (`live-pr-preview.yml`)
Triggered on pull requests modifying any XML file, this workflow queries the GitHub API for changed files, constructs [live.mujoco.org](https://live.mujoco.org) preview links using the PR head reference, and injects them directly into the GitHub Actions step summary [.github/workflows/live-pr-preview.yml:1-38]().

```mermaid
graph TD
    PR["Pull Request Modified XML"] --> LiveWorkflow[".github/workflows/live-pr-preview.yml"]
    LiveWorkflow --> GHAPI["gh api pulls files"]
    GHAPI --> GenLinks["Generate live.mujoco.org URLs"]
    GenLinks --> StepSummary["Append to $GITHUB_STEP_SUMMARY"]
```

Sources: `.github/workflows/build.yml:1-37`, `.github/workflows/pre-commit.yml:1-22`, `.github/workflows/live-pr-preview.yml:1-39`

### Release Workflow (`release.yml`)
The package publishing pipeline is handled by `release.yml`. Every merge to `main` touching a model directory or the `python/` package triggers an automated release tagged as `YYYY.M.N` [python/DOC.md:120](). 
- The workflow builds and uploads model archives, re-verifies them, builds the Python wheel, executes smoke tests, and publishes to PyPI using trusted publishers and a dedicated `pypi` GitHub environment [python/DOC.md:120]().

Sources: `python/DOC.md:118-121`, `CHANGELOG.md:11-12`

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [FAQ.md](FAQ.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [agility_cassie/README.md](agility_cassie/README.md)
- [anybotics_anymal_b/README.md](anybotics_anymal_b/README.md)
- [anybotics_anymal_c/README.md](anybotics_anymal_c/README.md)
- [anybotics_anymal_c/anymal_c_mjx.xml](anybotics_anymal_c/anymal_c_mjx.xml)
- [anybotics_anymal_c/scene_mjx.xml](anybotics_anymal_c/scene_mjx.xml)
- [apptronik_apollo/scene.xml](apptronik_apollo/scene.xml)
- [assets/robotis_omy_3m-omy_3m.png](assets/robotis_omy_3m-omy_3m.png)
- [berkeley_humanoid/scene.xml](berkeley_humanoid/scene.xml)
- [bitcraze_crazyflie_2/scene.xml](bitcraze_crazyflie_2/scene.xml)
- [build_registry.py](build_registry.py)
- [franka_emika_panda/README.md](franka_emika_panda/README.md)
- [python/DOC.md](python/DOC.md)
- [python/tests/test_closure.py](python/tests/test_closure.py)
- [robotiq_2f85/README.md](robotiq_2f85/README.md)
- [robotstudio_so101/CHANGELOG.md](robotstudio_so101/CHANGELOG.md)
- [robotstudio_so101/LICENSE](robotstudio_so101/LICENSE)
- [robotstudio_so101/README.md](robotstudio_so101/README.md)
- [robotstudio_so101/assets/base_motor_holder_so101_v1.stl](robotstudio_so101/assets/base_motor_holder_so101_v1.stl)
- [robotstudio_so101/assets/base_so101_v2.stl](robotstudio_so101/assets/base_so101_v2.stl)
- [robotstudio_so101/assets/motor_holder_so101_base_v1.stl](robotstudio_so101/assets/motor_holder_so101_base_v1.stl)
- [robotstudio_so101/assets/motor_holder_so101_wrist_v1.stl](robotstudio_so101/assets/motor_holder_so101_wrist_v1.stl)
- [robotstudio_so101/assets/moving_jaw_so101_gripper_part0_v1.stl](robotstudio_so101/assets/moving_jaw_so101_gripper_part0_v1.stl)
- [robotstudio_so101/assets/moving_jaw_so101_gripper_part1_v1.stl](robotstudio_so101/assets/moving_jaw_so101_gripper_part1_v1.stl)
- [robotstudio_so101/assets/moving_jaw_so101_gripper_v1.stl](robotstudio_so101/assets/moving_jaw_so101_gripper_v1.stl)
- [robotstudio_so101/so101.xml](robotstudio_so101/so101.xml)
- [shadow_hand/README.md](shadow_hand/README.md)
- [unitree_a1/README.md](unitree_a1/README.md)
- [unitree_go1/README.md](unitree_go1/README.md)
- [universal_robots_ur5e/README.md](universal_robots_ur5e/README.md)

</details>



This page provides guidelines for contributing to the MuJoCo Menagerie repository. It covers the contribution process, development setup, XML formatting standards, quality grading, licensing, changelog conventions, pull request checklists, and `CONTRIBUTORS.md` maintenance. MuJoCo Menagerie is a curated collection of high-quality models for the [MuJoCo](https://github.com/google-deepmind/mujoco) physics engine, maintained by Google DeepMind and open-source contributors [CONTRIBUTORS.md:1-16]().

## Purpose and Scope of Contributions

MuJoCo Menagerie aims to provide the community with a robust library of models that work reliably out of the box [README.md:20-28](). We welcome contributions that:
- Fix issues or bugs with an existing model [CONTRIBUTING.md:7]()
- Improve model realism (e.g., via [system identification](https://en.wikipedia.org/wiki/System_identification)) [CONTRIBUTING.md:8-9]()
- Add entirely new models [CONTRIBUTING.md:10]()

All contributions must adhere to [Google's Open Source Community Guidelines](https://opensource.google/conduct/) [CONTRIBUTING.md:12]().

Sources: [CONTRIBUTING.md:1-12](), [README.md:20-28]()

## Contribution Workflow

Before starting work on major contributions, please open an issue on the [GitHub repository](https://github.com/google-deepmind/mujoco_menagerie/issues) to coordinate and avoid duplication [CONTRIBUTING.md:14-20]().

### Diagram: Contribution Process and Code Entities

```mermaid
flowchart TD
    A["Initial Contact"/.github/issues/] -->|"Open issue"| B["Coordinate Effort"]
    B -->|"Reach agreement"| C["Implementation"/\<model\>.xml/]
    C -->|"Run local checks"| D["make all" / Makefile]
    D -->|"Submit PR"| E["Pull Request Template"/.github/pull_request_template.md/]
    E -->|"CI validation"| F["CI Workflows"/.github/workflows/build.yml/]
    F -->|"Merge & auto-release"| G["Release Tagging"/.github/workflows/release.yml/]

    subgraph "Development Space"
        C
        D
    end

    subgraph "Verification Space"
        E
        F
    end
```

Sources: [CONTRIBUTING.md:14-24](), [Makefile:1-49](), [.github/workflows/build.yml:1-36](), [.github/workflows/release.yml:1-40]()

Sources: [CONTRIBUTING.md:14-24]()

## Development Setup & Makefile Commands

Development relies on a top-level `Makefile` wrapped around `uv` and pre-commit hooks [CHANGELOG.md:19](), [CONTRIBUTING.md:26-34](). The only prerequisite is installing [`uv`](https://docs.astral.sh/uv/) [CONTRIBUTING.md:29]().

```bash
make install   # one-time: installs pre-commit and the git hook
make all       # run every check CI runs (lint + format + license + XML + tests)
```

### Table: Makefile Targets

| Target | Command / Execution | Description |
| :--- | :--- | :--- |
| `make install` | `uv tool install pre-commit && pre-commit install` | Installs pre-commit hooks locally for commit-time validation. |
| `make check` | `ruff`, `format_xml.py`, license checker | Lints/formats python code and MJCF XML files, validates top-level LICENSE. |
| `make test` | `pytest test/` | Executes model simulation stability and structure test suites. |
| `make all` | `make check` followed by `make test` | Runs all checks that GitHub Actions CI executes. |

Sources: [CHANGELOG.md:19](), [CONTRIBUTING.md:26-48]()

Sources: [CONTRIBUTING.md:26-48]()

## Required Model Files & Directory Structure

Every model directory must follow a standard file layout and registry mapping (`catalog.py`) [README.md:55-86](), [CONTRIBUTING.md:55-58]().

### Diagram: Model Directory Layout

```mermaid
graph TD
    ModelDir["<model_name>/"] --> ModelXML["<model>.xml"]
    ModelDir --> SceneXML["scene.xml"]
    ModelDir --> ModelPng["<model>.png"]
    ModelDir --> ReadmeMD["README.md"]
    ModelDir --> ChangelogMD["CHANGELOG.md"]
    ModelDir --> License["LICENSE"]
    ModelDir --> AssetsDir["assets/"]
    ModelDir --> MjxXml["<model>_mjx.xml (optional)"]
    ModelDir --> MjxScene["scene_mjx.xml (optional)"]

    AssetsDir --> Meshes[".stl / .obj meshes"]

    ModelXML --> KinematicTree["Pure robot kinematic tree"]
    SceneXML --> Environment["Includes model + plane + lights"]
```

Sources: [README.md:55-86](), [CHANGELOG.md:26]()

Sources: [README.md:55-86](), [CHANGELOG.md:26]()

## XML Formatting Style and Tooling

MJCF files must comply with clean formatting standards enforced by `format_xml.py` (integrated into pre-commit and CI) [CHANGELOG.md:23](), [CONTRIBUTING.md:59-92]().

### Diagram: XML Formatting Rules

```mermaid
flowchart TD
    XML["MJCF XML File"] --> Indent["2-space indentation"]
    XML --> Quotes["Double-quoted attribute values"]
    XML --> EmptyElem["Self-closing elements: <foo/> (no space before slash)"]
    XML --> Wrap["Line wrap at 120 characters"]
    XML --> AttrOrder["Order: compiler, asset, default, worldbody, actuator"]
    
    FormatScript["format_xml.py"] --> WriteOpt["--write: rewrite in place"]
    FormatScript --> CheckOpt["--check: exit 1 if unformatted"]
```

Sources: [CONTRIBUTING.md:59-92]()

Sources: [CONTRIBUTING.md:59-92]()

## Model Quality Grading

To set proper user expectations, models are categorized according to system identification and behavioral stability [README.md:143-161]().

### Table: Quality Grading System

| Grade | Description |
| :--- | :--- |
| **A+** | Values are the product of proper system identification [README.md:148-150]() |
| **A** | Values are realistic, but have not been properly identified [README.md:151]() |
| **B** | Stable, but some values are unrealistic [README.md:152]() |
| **C** | Conditionally stable, can be significantly improved [README.md:153]() |

Sources: [README.md:143-161]()

## Licensing and Attribution

Each model directory must ship its own `LICENSE` file [README.md:76](), [CHANGELOG.md:26](). The package codebase is licensed under Apache-2.0 [python/DOC.md:122](). Third-party robot models carry their respective original licenses (e.g., MIT, custom commercial-friendly research licenses).

Sources: [LICENSE:1-150](), [python/DOC.md:122]()

## CHANGELOG Conventions

Documentation of updates must follow precise scope separation [CONTRIBUTING.md:94-104]().
- **Repo-wide changes** (CI, tooling, documentation, shared package infrastructure): update the global root `CHANGELOG.md` [CONTRIBUTING.md:98-99]().
- **Model-specific changes**: update the local `CHANGELOG.md` inside that model's directory (e.g., `robotstudio_so101/CHANGELOG.md`) [CONTRIBUTING.md:100-101](), [robotstudio_so101/CHANGELOG.md:1-15]().

Sources: [CHANGELOG.md:1-54](), [CONTRIBUTING.md:94-104](), [robotstudio_so101/CHANGELOG.md:1-15]()

## Pull Request Checklist

When submitting a pull request via [.github/pull_request_template.md](), verify the following items:

- [ ] `make all` passes locally (`make check` and `make test`) [.github/pull_request_template.md:12]()
- [ ] Added your name to `CONTRIBUTORS.md` sorted alphabetically by first name [.github/pull_request_template.md:13](), [CONTRIBUTORS.md:1-57]()
- [ ] Updated the relevant `CHANGELOG.md` (global or model-local) [.github/pull_request_template.md:14]()
- [ ] Signed the Contributor License Agreement (CLA) at [https://cla.developers.google.com/](https://cla.developers.google.com/) [.github/pull_request_template.md:15](), [CONTRIBUTING.md:106-116]()

Sources: [.github/pull_request_template.md:1-15](), [CONTRIBUTORS.md:1-57](), [CONTRIBUTING.md:106-116]()

## Contributors (`CONTRIBUTORS.md`)

Community contributions are tracked in `CONTRIBUTORS.md`. When adding your name to the **Community Contributors** section, maintain strict alphabetical sorting by first name [CONTRIBUTING.md:103-104](), [CONTRIBUTORS.md:17-57]().

Sources: [CONTRIBUTORS.md:1-60](), [CONTRIBUTING.md:103-104]()

---

# Page: Glossary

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