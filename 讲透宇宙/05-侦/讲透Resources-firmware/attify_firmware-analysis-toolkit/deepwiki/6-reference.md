<!-- source: DeepWiki mcp.deepwiki.com · repo attify/firmware-analysis-toolkit · page 6 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fat.config](fat.config)
- [fat.py](fat.py)
- [reset.py](reset.py)

</details>



This section provides complete reference documentation for the Firmware Analysis Toolkit's configuration options, command-line interfaces, file formats, and system integration points. This reference covers the technical specifications needed for advanced usage and integration scenarios.

For step-by-step usage instructions, see [User Guide](#3). For detailed configuration examples, see [Configuration File Reference](#6.1). For complete command-line documentation, see [Command Line Reference](#6.2).

## System Components Overview

The FAT system consists of three main executable components and one configuration file that work together to orchestrate firmware analysis:

```mermaid
graph TB
    subgraph "Executable Components"
        fat_py["fat.py<br/>Main Analysis Script"]
        reset_py["reset.py<br/>Cleanup Utility"] 
        setup_sh["setup.sh<br/>Installation Script"]
    end
    
    subgraph "Configuration"
        fat_config["fat.config<br/>System Configuration"]
    end
    
    subgraph "Key Variables"
        firmadyne_path["firmadyne_path"]
        sudo_password["sudo_password"]
    end
    
    fat_py --> fat_config
    reset_py --> fat_config
    fat_config --> firmadyne_path
    fat_config --> sudo_password
    
    fat_py -.->|"args.firm_path<br/>args.qemu"| fat_py
    setup_sh -.->|"modifies"| fat_config
```

Sources: [fat.py:11-14](), [reset.py:7-10](), [fat.config:1-4]()

## Configuration Schema

The configuration system uses Python's `ConfigParser` format with a `DEFAULT` section containing system-wide settings:

| Configuration Key | Type | Required | Purpose | Code Reference |
|------------------|------|----------|---------|----------------|
| `sudo_password` | string | Yes | Password for sudo operations | [fat.py:14](), [reset.py:10]() |
| `firmadyne_path` | path | Yes | Absolute path to Firmadyne installation | [fat.py:13](), [reset.py:9]() |

```mermaid
graph LR
    subgraph "fat.config Structure"
        DEFAULT["[DEFAULT]"]
        sudo_pass["sudo_password=value"]
        firmadyne["firmadyne_path=value"]
    end
    
    subgraph "Code Usage"
        config_reader["ConfigParser.read()"]
        sudo_var["sudo_pass variable"]
        path_var["firmadyne_path variable"]
    end
    
    DEFAULT --> sudo_pass
    DEFAULT --> firmadyne
    config_reader --> sudo_var
    config_reader --> path_var
    sudo_pass -.-> sudo_var
    firmadyne -.-> path_var
```

Sources: [fat.config:1-4](), [fat.py:11-14](), [reset.py:7-10]()

## File System Layout

The system operates with a specific directory structure that integrates with the Firmadyne framework:

```mermaid
graph TB
    subgraph "FAT Root Directory"
        fat_py_file["fat.py"]
        reset_py_file["reset.py"]
        fat_config_file["fat.config"]
        qemu_builds["qemu-builds/"]
    end
    
    subgraph "Firmadyne Directory Structure"
        firmadyne_root["firmadyne_path/"]
        images_dir["images/"]
        scratch_dir["scratch/"]
        sources_dir["sources/"]
        scripts_dir["scripts/"]
    end
    
    subgraph "Generated Files"
        image_files["*.tar.gz files"]
        scratch_subdirs["numbered subdirectories"]
        run_sh["run.sh scripts"]
    end
    
    firmadyne_root --> images_dir
    firmadyne_root --> scratch_dir
    firmadyne_root --> sources_dir
    firmadyne_root --> scripts_dir
    
    images_dir --> image_files
    scratch_dir --> scratch_subdirs
    scratch_subdirs --> run_sh
```

Sources: [fat.py:34-35](), [fat.py:50](), [fat.py:120](), [reset.py:13](), [reset.py:17]()

### Key Directory Functions

| Directory | Purpose | Cleanup | Code Reference |
|-----------|---------|---------|----------------|
| `{firmadyne_path}/images/` | Stores extracted firmware images as `{image_id}.tar.gz` | `reset.py` removes `*.tar.gz` | [fat.py:50](), [reset.py:13]() |
| `{firmadyne_path}/scratch/` | Temporary processing for each image ID | `reset.py` removes all contents | [fat.py:34](), [reset.py:17]() |
| `{firmadyne_path}/scratch/{image_id}/` | Per-analysis workspace containing `run.sh` | Auto-created during analysis | [fat.py:120]() |
| `qemu-builds/` | Static QEMU binary distributions | Manual management | [fat.py:154]() |

## Command Line Interface Specifications

### fat.py Arguments

The main analysis script uses `argparse` for command line processing:

```mermaid
graph LR
    subgraph "Required Arguments"
        firm_path["firm_path<br/>Firmware file path"]
    end
    
    subgraph "Optional Arguments"
        qemu_arg["-q, --qemu<br/>QEMU version"]
    end
    
    subgraph "Processing Logic"
        path_validation["File existence check"]
        qemu_validation["qemu-builds/ directory check"]
    end
    
    firm_path --> path_validation
    qemu_arg --> qemu_validation
    
    qemu_validation -.->|"fallback"| system_qemu["System QEMU"]
```

Sources: [fat.py:146-149](), [fat.py:151-158]()

### reset.py Interface

The cleanup utility has no command line arguments and operates on configuration only:

| Operation | Target | Method | Code Reference |
|-----------|--------|--------|----------------|
| Remove firmware images | `{firmadyne_path}/images/*.tar.gz` | `sudo rm -rf` | [reset.py:13]() |
| Remove scratch data | `{firmadyne_path}/scratch/*` | `sudo rm -rf` | [reset.py:17]() |

## Integration Points

### Firmadyne Script Integration

FAT orchestrates multiple Firmadyne scripts in sequence:

```mermaid
sequenceDiagram
    participant fat_py as "fat.py"
    participant extractor as "extractor.py"
    participant getArch as "getArch.sh"
    participant makeImage as "makeImage.sh"
    participant inferNetwork as "inferNetwork.sh"
    participant run_sh as "run.sh"
    
    fat_py->>extractor: "firmware_file images_dir"
    extractor-->>fat_py: "Tag: {hash}"
    
    fat_py->>getArch: "image_id.tar.gz"
    getArch-->>fat_py: "Architecture: {arch}"
    
    fat_py->>makeImage: "image_id arch"
    makeImage-->>fat_py: "disk image created"
    
    fat_py->>inferNetwork: "image_id arch"
    inferNetwork-->>fat_py: "Interfaces: {interfaces}"
    
    fat_py->>run_sh: "execute with sudo"
    run_sh-->>fat_py: "QEMU interactive session"
```

Sources: [fat.py:43-71](), [fat.py:74-89](), [fat.py:92-99](), [fat.py:101-117](), [fat.py:119-142]()

### Image ID Management

The system uses a simple integer-based Image ID allocation scheme:

| Function | Purpose | Range | Code Reference |
|----------|---------|-------|----------------|
| `get_next_unused_iid()` | Find next available Image ID | 1-999 | [fat.py:32-36]() |
| Image ID validation | Check for directory conflicts | Scratch directory existence | [fat.py:34]() |
| File naming | Map Image ID to file paths | `{image_id}.tar.gz` format | [fat.py:67]() |

## Return Codes and Error Handling

### Exit Conditions

| Condition | Behavior | Code Location |
|-----------|----------|---------------|
| Successful analysis | Interactive QEMU session | [fat.py:141]() |
| Extraction failure | Print error message, continue | [fat.py:162-163]() |
| Too many stale images | Print cleanup instructions, return empty | [fat.py:63-65]() |
| Missing run.sh | Print error message, return | [fat.py:121-123]() |

### Error Messages

The system provides specific error messages for common failure scenarios:

```mermaid
flowchart TD
    start["fat.py execution"] --> extract["run_extractor()"]
    extract --> check_image{"Image extracted?"}
    check_image -->|No| error1["Image extraction failed"]
    check_image -->|Yes| check_stale{"Too many stale images?"}
    check_stale -->|Yes| error2["Please run reset.py"]
    check_stale -->|No| check_runsh{"run.sh exists?"}
    check_runsh -->|No| error3["Cannot emulate firmware"]
    check_runsh -->|Yes| success["Interactive QEMU"]
```

Sources: [fat.py:63-65](), [fat.py:121-123](), [fat.py:162-163]()

---

