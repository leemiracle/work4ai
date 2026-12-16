<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · page 7 SimHive Asset Management · fetched 2026-11-13 -->

# SimHive Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.gitmodules](.gitmodules)
- [robohive/__init__.py](robohive/__init__.py)
- [robohive/envs/arms/fetch/assets/fetch_reach_v0.xml](robohive/envs/arms/fetch/assets/fetch_reach_v0.xml)
- [robohive/envs/hands/assets/DAPG_assets.xml](robohive/envs/hands/assets/DAPG_assets.xml)
- [robohive/tests/test_multitask.py](robohive/tests/test_multitask.py)
- [robohive/utils/import_utils.py](robohive/utils/import_utils.py)
- [robohive_init.py](robohive_init.py)

</details>



SimHive is the external asset management system for RoboHive, designed to decouple the heavy simulation assets (meshes, textures, and MJCF fragments) from the core Python logic. This allows for lightweight versioning of the code while maintaining a rich library of high-fidelity simulation models.

## SimHive Lifecycle

The SimHive system follows a strict initialization and validation lifecycle to ensure that the simulation assets are synchronized with the version of the `robohive` package currently in use.

### Initialization and Validation
When `robohive` is imported, it performs an availability check using `simhive_isavailable` [[robohive/__init__.py:14-16]](). This function verifies the existence of the `simhive` directory and checks for a `simhive-version` file [[robohive/utils/import_utils.py:93-102]](). If the version in this file does not match the `robohive.__version__`, an assertion is raised, prompting the user to reinitialize [[robohive/utils/import_utils.py:104-105]]().

### The `robohive_init` Module
The `robohive_init.py` script is the primary entry point for managing these assets. It provides two main operations:
1.  **`fetch_simhive()`**: Orchestrates the downloading of all sub-repositories into the `robohive/simhive` directory [[robohive_init.py:57-138]]().
2.  **`clean_simhive()`**: Removes the cached `simhive` directory to allow for a fresh installation [[robohive_init.py:45-54]]().

### Lifecycle Data Flow
The following diagram illustrates the lifecycle from initialization to asset usage.

**SimHive Initialization and Validation Flow**
```mermaid
graph TD
    subgraph "Setup Phase"
        A["python -m robohive_init"] --> B["fetch_simhive()"]
        B --> C["fetch_git() for each sub-repo"]
        C --> D["Write 'simhive-version' file"]
    end

    subgraph "Runtime Phase"
        E["import robohive"] --> F["simhive_isavailable()"]
        F --> G{"Check simhive-version"}
        G -- "Match" --> H["Load Environments"]
        G -- "Mismatch/Missing" --> I["Raise ModuleNotFoundError"]
    end

    subgraph "Asset Resolution"
        H --> J["MJCF <include> tags"]
        J --> K["simhive/sub_repo/assets/..."]
    end
```
Sources: [[robohive_init.py:57-142]](), [[robohive/utils/import_utils.py:84-107]](), [[robohive/__init__.py:14-16]]()

## Sub-Repository Structure

SimHive is composed of multiple independent repositories, each pinned to a specific commit hash to ensure reproducibility. This modularity allows different robots and objects to be updated independently.

| Sub-Repository | Purpose | Primary Assets |
| :--- | :--- | :--- |
| `Adroit` | Dexterous Hand models | Shadow Hand meshes, DAPG textures [[robohive_init.py:68-71]]() |
| `franka_sim` | Franka Emika Panda | Arm meshes, gripper assets [[robohive_init.py:78-81]]() |
| `fetch_sim` | Fetch Mobile Manipulator | Fetch robot meshes, actuators [[robohive_init.py:93-96]]() |
| `myo_sim` | Musculoskeletal models | Humanoid muscles, bones, tendon paths [[robohive_init.py:128-131]]() |
| `YCB_sim` | YCB Object Set | Standardized manipulation objects [[robohive_init.py:103-106]]() |
| `scene_sim` | Environmental contexts | Rooms, floors, lighting rigs [[robohive_init.py:83-86]]() |
| `furniture_sim`| Interactive furniture | Tables, cabinets, kitchen units [[robohive_init.py:73-76]]() |
| `robel_sim` | ROBEL platform assets | D'Kitty and D'Claw models [[robohive_init.py:118-121]]() |
| `object_sim` | General primitives | Boxes, spheres, custom task objects [[robohive_init.py:108-111]]() |

Sources: [[robohive_init.py:68-131]](), [[.gitmodules:1-41]]()

## Git Fetching with Commit Pinning

The core mechanism for retrieving assets is the `fetch_git` function. It ensures that the local environment exactly matches the expected state by checking out specific commit hashes.

**Implementation Details (`fetch_git`):**
- **Cloning**: If the directory does not exist, it performs a full clone [[robohive_init.py:26-28]]().
- **Fetching**: If the directory exists, it fetches updates from `origin` [[robohive_init.py:31-32]]().
- **Pinning**: It compares the `current_commit_hash` of the local repo with the required `commit_hash`. If they differ, it executes `repo.git.checkout(commit_hash)` [[robohive_init.py:35-38]]().

**Asset Fetching Logic**
```mermaid
flowchart TD
    Start["fetch_git(repo_url, commit_hash, clone_dir)"] --> DirExist{"Directory exists?"}
    DirExist -- "No" --> Clone["git.Repo.clone_from(repo_url)"]
    DirExist -- "Yes" --> Fetch["repo.remote('origin').fetch()"]
    Clone --> CheckHash
    Fetch --> CheckHash
    CheckHash{"Current Hash == commit_hash?"}
    CheckHash -- "No" --> Checkout["repo.git.checkout(commit_hash)"]
    CheckHash -- "Yes" --> Finish["Return clone_directory"]
    Checkout --> Finish
```
Sources: [[robohive_init.py:13-42]](), [[robohive/utils/import_utils.py:108-135]]()

## MJCF Include Patterns

RoboHive environments utilize relative paths to reference SimHive assets within their XML definitions. This is typically managed via the `<compiler>` tag and `<include>` tags.

### Mesh and Texture Directories
The `<compiler>` tag sets the base directory for meshes and textures, pointing to the specific sub-repo in SimHive:
```xml
<compiler angle="radian" meshdir="../../../../simhive/fetch_sim" texturedir="../../../../simhive/fetch_sim"/>
```
[[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:9]]()

### Modular XML Composition
Environment XMLs are built by including fragments from SimHive. This allows for a "mix-and-match" approach where a scene, a piece of furniture, and a robot are combined into a single task:
1.  **Scene**: `<include file="../../../../simhive/scene_sim/topfloor_scene.xml"/>` [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:13]]()
2.  **Furniture**: `<include file="../../../../simhive/furniture_sim/simpleTable/simpleTable_asset.xml"/>` [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:14]]()
3.  **Robot Assets**: `<include file="../../../../simhive/fetch_sim/assets/asset.xml"/>` [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:15]]()
4.  **Actuators**: `<include file="../../../../simhive/fetch_sim/assets/jnt_pos_act.xml"/>` [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:16]]()

### Global Asset Sharing
Some files, like `DAPG_assets.xml`, define global defaults, materials (e.g., `MatWood`, `MatFoil`), and meshes that are shared across multiple dexterous manipulation tasks [[robohive/envs/hands/assets/DAPG_assets.xml:37-74]]().

Sources: [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:9-20]](), [[robohive/envs/hands/assets/DAPG_assets.xml:1-74]]()

---

