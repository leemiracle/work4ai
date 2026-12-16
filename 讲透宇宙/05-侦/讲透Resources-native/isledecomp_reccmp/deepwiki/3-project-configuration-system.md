<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 3 Project Configuration System · fetched 2026-11-16 -->

# Project Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/project/config.py](reccmp/project/config.py)
- [reccmp/project/detect.py](reccmp/project/detect.py)
- [reccmp/tools/decomplint.py](reccmp/tools/decomplint.py)
- [tests/test_project_yml.py](tests/test_project_yml.py)

</details>



The Project Configuration System in `reccmp` manages project metadata, binary discovery, and target resolution by bridging shared project definitions with environment-specific paths. It implements a three-tier YAML configuration strategy.

## System Architecture

The configuration system aggregates data from three distinct file types into a unified view via `RecCmpProject` [reccmp/project/detect.py:208-220]().

| Entity | Role | Configuration File |
| :--- | :--- | :--- |
| **Project Metadata** | Shared target definitions, expected SHA-256 hashes, source roots, and Ghidra/report settings. | `reccmp-project.yml` |
| **User Environment** | Local machine paths to original binaries. | `reccmp-user.yml` |
| **Build Artifacts** | Paths to recompiled binaries and PDB debug files. | `reccmp-build.yml` |

### Code-to-Logic Mapping

Project Configuration Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ProjectRootDiscovery"]
        B["ConfigurationMerging"]
        C["TargetValidation"]
    end

    subgraph "Code Entity Space"
        D["RecCmpProject.from_directory"]
        E["RecCmpProject._load_files"]
        F["RecCmpProject.targets"]
        G["RecCmpTarget"]
        H["RecCmpPartialTarget"]
    end

    A --> D
    B --> E
    E --> F
    C --> G
    F --> H
    H -- "Validation" --> G
```
Sources: [reccmp/project/detect.py:208-210](), [reccmp/project/detect.py:246-260](), [reccmp/project/detect.py:170-175]()

## Configuration Files and Models

`reccmp` uses Pydantic models inheriting from `YmlFileModel` to parse and validate configuration files.

*   `ProjectFile`: Represents `reccmp-project.yml`, mapping `target_id` keys to `ProjectFileTarget` entries containing source roots, hashes, data sources, and ghidra configurations [reccmp/project/config.py:100-104]().
*   `UserFile`: Represents `reccmp-user.yml`, mapping target identifiers to `UserFileTarget` path references [reccmp/project/config.py:113-117]().
*   `BuildFile`: Represents `reccmp-build.yml`, defining the parent project path and `BuildFileTarget` mappings for binary and PDB output paths [reccmp/project/config.py:127-131]().

For detailed schemas, Pydantic field validators, and custom YAML extensions, see [Configuration Files and Models](#3.1).

Sources: [reccmp/project/config.py:13-131]()

## Target Detection and Resolution

Target resolution converts partial metadata into fully validated `RecCmpTarget` instances containing resolved paths for binaries, PDBs, and source directories.

### Target Resolution Pipeline
1.  **Discovery**: `find_filename_recursively` locates configuration files across parent directories [reccmp/project/detect.py:68-77]().
2.  **Merging**: Target dictionaries are merged and verified using `verify_target_names` [reccmp/project/detect.py:29-65]().
3.  **Validation**: Binaries are verified against SHA-256 checksums (`Hash`, `get_path_sha256`) [reccmp/project/detect.py:153-154](), [reccmp/project/util.py:1-20]().
4.  **Instantiation**: Partial records (`RecCmpPartialTarget`) graduate to full targets (`RecCmpTarget`) once all required paths are confirmed [reccmp/project/detect.py:133-205]().

For details on configuration discovery, hash validation, and partial-to-full target resolution, see [Target Detection and Resolution](#3.2).

### Target State Transition
```mermaid
graph LR
    subgraph "Input Files"
        P["ProjectFile"]
        U["UserFile"]
        B["BuildFile"]
    end

    subgraph "Internal Models"
        PT["RecCmpPartialTarget"]
        T["RecCmpTarget"]
    end

    P & U & B --> PT
    PT -- "verify_target_names" --> PT
    PT -- "Validation Check" --> T
```
Sources: [reccmp/project/detect.py:29-65](), [reccmp/project/detect.py:133-207]()

## Project Initialization

CLI commands assist with bootstrapping projects and detecting local artifacts:
*   `create_project`: Generates initial project structure and configuration skeletons.
*   `detect_project`: Scans directories for matching binaries to populate user configuration files.

Sources: [reccmp/project/create.py:1-200](), [reccmp/tools/project.py:1-133]()

---

