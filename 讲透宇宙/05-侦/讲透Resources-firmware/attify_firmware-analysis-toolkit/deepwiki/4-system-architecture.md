<!-- source: DeepWiki mcp.deepwiki.com · repo attify/firmware-analysis-toolkit · page 4 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fat.py](fat.py)
- [setup.sh](setup.sh)

</details>



This document provides a technical overview of the Firmware Analysis Toolkit (FAT) system architecture, detailing the core components, their relationships, and the integration points with external tools. It covers the orchestration layer, data flow pipeline, and file system organization that enables automated firmware emulation.

For installation and setup procedures, see [Installation and Setup](#2). For detailed component implementation, see [Core Components](#4.1). For data flow specifics, see [Data Flow and State Management](#4.2).

## System Overview

FAT is architected as a Python-based orchestration layer that wraps and simplifies the Firmadyne firmware emulation framework. The system eliminates Firmadyne's PostgreSQL database dependency while maintaining full emulation capabilities through a file-system-based approach using Image IDs for state management.

```mermaid
graph TB
    subgraph "FAT_Core" ["FAT Core Layer"]
        fat_py["fat.py<br/>Main Orchestrator"]
        reset_py["reset.py<br/>Cleanup Manager"]
        fat_config["fat.config<br/>Configuration Store"]
        setup_sh["setup.sh<br/>Installation Script"]
    end
    
    subgraph "Firmadyne_Integration" ["Firmadyne Integration Layer"]
        extractor_py["extractor.py<br/>Firmware Extraction"]
        getArch_sh["getArch.sh<br/>Architecture Detection"]
        makeImage_sh["makeImage.sh<br/>Disk Image Creation"]
        inferNetwork_sh["inferNetwork.sh<br/>Network Configuration"]
        run_sh["run.sh<br/>QEMU Launch Script"]
    end
    
    subgraph "External_Tools" ["External Tool Dependencies"]
        binwalk["binwalk<br/>Firmware Analysis"]
        qemu_builds["qemu-builds/<br/>Static QEMU Binaries"]
        system_qemu["System QEMU<br/>Default Emulator"]
    end
    
    subgraph "File_System" ["File System Storage"]
        images_dir["images/<br/>Extracted Firmware"]
        scratch_dir["scratch/<br/>Runtime Artifacts"]
    end
    
    fat_py --> extractor_py
    fat_py --> getArch_sh
    fat_py --> makeImage_sh
    fat_py --> inferNetwork_sh
    fat_py --> run_sh
    fat_py --> fat_config
    
    setup_sh --> binwalk
    setup_sh --> qemu_builds
    setup_sh --> fat_config
    
    reset_py --> images_dir
    reset_py --> scratch_dir
    reset_py --> fat_config
    
    extractor_py --> binwalk
    extractor_py --> images_dir
    
    run_sh --> qemu_builds
    run_sh --> system_qemu
    run_sh --> scratch_dir
```

Sources: [README.md:1-183](), [fat.py:1-173](), [setup.sh:1-76]()

## Core Processing Pipeline

The system implements a sequential processing pipeline managed by the `main()` function in `fat.py`. Each stage corresponds to specific Firmadyne script integration points and maintains state through the Image ID mechanism.

```mermaid
flowchart TD
    start["User Executes<br/>./fat.py firmware.bin"]
    
    subgraph "Extraction_Phase" ["Extraction Phase"]
        run_extractor["run_extractor()<br/>fat.py:39-71"]
        extractor_py_call["extractor.py<br/>Firmadyne Script"]
        get_next_unused_iid["get_next_unused_iid()<br/>fat.py:32-36"]
        image_tgz["Image ID Assignment<br/>images/{iid}.tar.gz"]
    end
    
    subgraph "Analysis_Phase" ["Analysis Phase"]
        identify_arch["identify_arch()<br/>fat.py:74-89"]
        getArch_sh_call["getArch.sh<br/>Firmadyne Script"]
        arch_result["Architecture Detection<br/>(mips, arm, etc.)"]
    end
    
    subgraph "Build_Phase" ["Build Phase"]
        make_image["make_image()<br/>fat.py:92-99"]
        makeImage_sh_call["makeImage.sh<br/>Firmadyne Script"]
        qemu_disk["QEMU Disk Image<br/>scratch/{iid}/"]
    end
    
    subgraph "Network_Phase" ["Network Phase"]
        infer_network["infer_network()<br/>fat.py:101-117"]
        inferNetwork_sh_call["inferNetwork.sh<br/>Firmadyne Script"]
        network_config["Network Interfaces<br/>br0, br1, etc."]
    end
    
    subgraph "Execution_Phase" ["Execution Phase"]
        final_run["final_run()<br/>fat.py:119-142"]
        run_sh_generation["run.sh Generation<br/>scratch/{iid}/run.sh"]
        qemu_launch["QEMU System Launch<br/>Interactive Session"]
    end
    
    start --> run_extractor
    run_extractor --> extractor_py_call
    extractor_py_call --> get_next_unused_iid
    get_next_unused_iid --> image_tgz
    
    image_tgz --> identify_arch
    identify_arch --> getArch_sh_call
    getArch_sh_call --> arch_result
    
    arch_result --> make_image
    make_image --> makeImage_sh_call
    makeImage_sh_call --> qemu_disk
    
    qemu_disk --> infer_network
    infer_network --> inferNetwork_sh_call
    inferNetwork_sh_call --> network_config
    
    network_config --> final_run
    final_run --> run_sh_generation
    run_sh_generation --> qemu_launch
```

Sources: [fat.py:144-172](), [fat.py:39-142]()

## External Tool Integration Architecture

FAT integrates multiple external tools through subprocess management and environment manipulation. The system handles version compatibility and dependency management through the `setup.sh` installation process.

| Tool | Integration Point | Version Management | Configuration |
|------|------------------|-------------------|---------------|
| `binwalk` | [setup.sh:13-32]() | Git clone with patches | deps.sh modifications |
| `firmadyne` | [setup.sh:34-49]() | Git submodule recursive | firmadyne.config editing |
| `QEMU` | [fat.py:106-110](), [fat.py:125-132]() | Multiple static builds | PATH manipulation |
| `extractor.py` | [fat.py:43-56]() | Firmadyne integration | Sudo password handling |

```mermaid
graph TB
    subgraph "Installation_Layer" ["Installation Layer (setup.sh)"]
        binwalk_install["Binwalk Installation<br/>setup.sh:13-32"]
        firmadyne_install["Firmadyne Installation<br/>setup.sh:34-49"]
        qemu_download["QEMU Downloads<br/>setup.sh:58-68"]
        python_fixes["Python 2/3 Compatibility<br/>setup.sh:17-20, 47-48"]
    end
    
    subgraph "Runtime_Integration" ["Runtime Integration (fat.py)"]
        pexpect_spawn["pexpect.spawn()<br/>Process Management"]
        sudo_auth["Sudo Authentication<br/>sudo_pass variable"]
        env_path["Environment PATH<br/>QEMU version selection"]
        config_parser["ConfigParser<br/>fat.config reading"]
    end
    
    subgraph "External_Processes" ["External Processes"]
        extractor_process["extractor.py Process<br/>Firmware Extraction"]
        getarch_process["getArch.sh Process<br/>Architecture Detection"]
        makeimage_process["makeImage.sh Process<br/>Image Building"]
        qemu_process["QEMU Process<br/>System Emulation"]
    end
    
    binwalk_install --> extractor_process
    firmadyne_install --> getarch_process
    firmadyne_install --> makeimage_process
    qemu_download --> qemu_process
    python_fixes --> extractor_process
    
    pexpect_spawn --> extractor_process
    pexpect_spawn --> getarch_process
    pexpect_spawn --> makeimage_process
    pexpect_spawn --> qemu_process
    
    sudo_auth --> extractor_process
    sudo_auth --> makeimage_process
    sudo_auth --> qemu_process
    
    env_path --> qemu_process
    config_parser --> sudo_auth
```

Sources: [setup.sh:1-76](), [fat.py:9-14](), [fat.py:52-53](), [fat.py:96-97](), [fat.py:139-140]()

## File System Organization and State Management

The system uses a file-system-based state management approach centered around Image IDs. This eliminates the PostgreSQL database dependency while maintaining full traceability of firmware analysis artifacts.

```mermaid
graph TB
    subgraph "FAT_Root" ["FAT Root Directory"]
        fat_py_file["fat.py"]
        reset_py_file["reset.py"] 
        fat_config_file["fat.config"]
        setup_sh_file["setup.sh"]
        qemu_builds_dir["qemu-builds/"]
    end
    
    subgraph "Firmadyne_Structure" ["Firmadyne Directory Structure"]
        firmadyne_images["images/<br/>Firmware Archives"]
        firmadyne_scratch["scratch/<br/>Runtime Data"]
        firmadyne_scripts["scripts/<br/>Processing Scripts"]
        firmadyne_sources["sources/<br/>Extractor Tools"]
    end
    
    subgraph "Image_Lifecycle" ["Image ID Lifecycle"]
        unused_iid["get_next_unused_iid()<br/>fat.py:32-36"]
        tag_rename["Tag → Image ID Rename<br/>fat.py:67"]
        scratch_creation["Scratch Directory<br/>{iid}/ creation"]
        run_sh_generation["run.sh Generation<br/>scratch/{iid}/run.sh"]
    end
    
    subgraph "QEMU_Versions" ["QEMU Version Management"]
        qemu_200["2.0.0/<br/>Static Binaries"]
        qemu_250["2.5.0/<br/>Static Binaries"]
        qemu_300["3.0.0/<br/>Static Binaries"]
        system_qemu_fallback["System QEMU<br/>Fallback Option"]
    end
    
    fat_config_file -.-> firmadyne_images
    unused_iid --> tag_rename
    tag_rename --> firmadyne_images
    tag_rename --> scratch_creation
    scratch_creation --> firmadyne_scratch
    scratch_creation --> run_sh_generation
    
    qemu_builds_dir --> qemu_200
    qemu_builds_dir --> qemu_250
    qemu_builds_dir --> qemu_300
    
    run_sh_generation --> qemu_200
    run_sh_generation --> qemu_250
    run_sh_generation --> qemu_300
    run_sh_generation --> system_qemu_fallback
```

Sources: [fat.py:32-67](), [fat.py:120-133](), [setup.sh:55-68]()

## Configuration and State Flow

The system maintains configuration state through the `fat.config` file and runtime state through the Image ID mechanism. Configuration parsing occurs at startup while runtime state evolves through the processing pipeline.

```mermaid
stateDiagram-v2
    [*] --> ConfigLoad
    ConfigLoad --> firmadyne_path_read: ConfigParser.read()
    ConfigLoad --> sudo_password_read: fat.config parsing
    
    firmadyne_path_read --> ImageIDGeneration
    sudo_password_read --> ImageIDGeneration
    
    ImageIDGeneration --> ImageExtraction: get_next_unused_iid()
    ImageExtraction --> ArchitectureDetection: run_extractor()
    ArchitectureDetection --> ImageBuilding: identify_arch()
    ImageBuilding --> NetworkInference: make_image()
    NetworkInference --> QEMUExecution: infer_network()
    QEMUExecution --> InteractiveSession: final_run()
    
    InteractiveSession --> [*]: User terminates
    
    note right of ConfigLoad
        fat.py:11-14
        ConfigParser instance
        Reads fat.config file
    end note
    
    note right of ImageIDGeneration
        fat.py:32-36
        Searches scratch/ directory
        Returns next available ID
    end note
    
    note right of QEMUExecution
        fat.py:119-142
        Modifies run.sh if custom QEMU
        Launches interactive session
    end note
```

Sources: [fat.py:9-14](), [fat.py:32-36](), [fat.py:119-142]()

---

