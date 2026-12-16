<!-- source: DeepWiki mcp.deepwiki.com · repo firmadyne/firmadyne · page 4 Firmware Processing Pipeline · fetched 2026-11-16 -->

# Firmware Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example_analysis.sh](example_analysis.sh)

</details>



## Purpose and Scope

This document provides an overview of FIRMADYNE's core firmware processing pipeline, which transforms raw firmware images into emulation-ready QEMU disk images with proper network configuration. The pipeline consists of sequential stages that extract, analyze, and prepare firmware for dynamic analysis.

For detailed information about specific pipeline components, see [Architecture Detection and Database Storage](#4.1), [Image Creation and Management](#4.2), and [Network Configuration](#4.3). For information about running the emulated firmware, see [Firmware Emulation](#5).

## Pipeline Overview

The FIRMADYNE processing pipeline follows a linear workflow with clear dependencies between stages. Each stage produces artifacts that are consumed by subsequent stages, with the PostgreSQL database serving as the central metadata repository.

### Core Pipeline Stages

```mermaid
graph TD
    FW[firmware_image.zip] --> EXT["extractor.py"]
    EXT --> TAR["images/N.tar.gz"]
    TAR --> ARCH["getArch.sh"]
    ARCH --> DB[("PostgreSQL<br/>firmware database")]
    TAR --> TAR2DB["tar2db.py"]
    TAR2DB --> DB
    DB --> MAKEIMG["makeImage.sh"]
    MAKEIMG --> QEMU_IMG["scratch/N/image.raw"]
    QEMU_IMG --> INFNET["inferNetwork.sh"]
    INFNET --> NETLOG["qemu.initial.serial.log"]
    NETLOG --> MAKENET["makeNetwork.py"]
    MAKENET --> RUNSH["scratch/N/run.sh"]
    RUNSH --> EMULATION["QEMU Emulation Ready"]
    
    DB --> MAKEIMG
    MAKEIMG --> MOUNT["mount.sh/umount.sh"]
```

Sources: [README.md:135-146](), [example_analysis.sh:15-29]()

### Pipeline Execution Sequence

The pipeline must be executed in the correct order due to dependencies between stages:

| Stage | Script | Input | Output | Purpose |
|-------|--------|--------|--------|---------|
| 1 | `extractor.py` | Firmware ZIP/binary | `images/N.tar.gz` | Extract filesystem from firmware |
| 2 | `getArch.sh` | TAR archive | Database entry | Detect target architecture |
| 3 | `tar2db.py` | TAR archive + image ID | Database entries | Store filesystem metadata |
| 4 | `makeImage.sh` | Image ID | `scratch/N/image.raw` | Create QEMU disk image |
| 5 | `inferNetwork.sh` | Image ID | Serial log | Analyze network interfaces |
| 6 | `makeNetwork.py` | Image ID + network data | `run.sh` script | Generate emulation script |

Sources: [README.md:135-146](), [example_analysis.sh:17-29]()

## Data Flow Architecture

The pipeline transforms firmware through several data representations, with the PostgreSQL database serving as the central coordination point.

### Data Transformation Flow

```mermaid
flowchart LR
    subgraph "Input Data"
        FW_ZIP["firmware.zip<br/>(Binary firmware)"]
        CONFIG["firmadyne.config<br/>(System configuration)"]
    end
    
    subgraph "Extracted Data"
        FILESYSTEM["Extracted filesystem<br/>(TAR archive)"]
        METADATA["Architecture metadata<br/>(Database entries)"]
    end
    
    subgraph "Database Storage"
        IMAGE_TBL[("image table<br/>(Firmware metadata)")]
        OBJECT_TBL[("object table<br/>(File hashes)")]
        OBJ2IMG_TBL[("object_to_image table<br/>(File mappings)")]
    end
    
    subgraph "QEMU Artifacts"
        DISK_IMG["image.raw<br/>(QEMU disk image)"]
        KERNEL_LOG["qemu.initial.serial.log<br/>(Boot analysis)"]
        RUN_SCRIPT["run.sh<br/>(Emulation script)"]
    end
    
    FW_ZIP --> FILESYSTEM
    FILESYSTEM --> IMAGE_TBL
    FILESYSTEM --> OBJECT_TBL
    FILESYSTEM --> OBJ2IMG_TBL
    CONFIG --> DISK_IMG
    IMAGE_TBL --> DISK_IMG
    OBJECT_TBL --> DISK_IMG
    OBJ2IMG_TBL --> DISK_IMG
    DISK_IMG --> KERNEL_LOG
    KERNEL_LOG --> RUN_SCRIPT
```

Sources: [README.md:294-326](), [README.md:135-146]()

## Pipeline Script Integration

The pipeline scripts are tightly integrated through shared configuration and database state. Each script performs specific validation and error handling.

### Script Dependencies and Interfaces

```mermaid
graph TB
    subgraph "Configuration Layer"
        FCONFIG["firmadyne.config<br/>FIRMWARE_DIR, DB settings"]
    end
    
    subgraph "Extraction Stage"
        EXTRACTOR["sources/extractor/extractor.py<br/>-b brand -sql host -np -nk"]
        GETARCH["scripts/getArch.sh<br/>./images/N.tar.gz"]
        TAR2DB["scripts/tar2db.py<br/>-i N -f ./images/N.tar.gz"]
    end
    
    subgraph "Image Creation Stage"
        MAKEIMAGE["scripts/makeImage.sh<br/>N (image_id)"]
        MOUNT_SCRIPTS["scripts/mount.sh<br/>scripts/umount.sh"]
    end
    
    subgraph "Network Stage"
        INFERNET["scripts/inferNetwork.sh<br/>N (image_id)"]
        MAKENETWORK["scripts/makeNetwork.py<br/>(automatic execution)"]
    end
    
    subgraph "Shared Resources"
        IMAGES_DIR["images/<br/>N.tar.gz files"]
        SCRATCH_DIR["scratch/N/<br/>Working directory"]
        POSTGRES[("PostgreSQL<br/>firmware database")]
    end
    
    FCONFIG --> EXTRACTOR
    FCONFIG --> MAKEIMAGE
    FCONFIG --> MOUNT_SCRIPTS
    
    EXTRACTOR --> IMAGES_DIR
    IMAGES_DIR --> GETARCH
    IMAGES_DIR --> TAR2DB
    
    GETARCH --> POSTGRES
    TAR2DB --> POSTGRES
    
    POSTGRES --> MAKEIMAGE
    MAKEIMAGE --> SCRATCH_DIR
    MAKEIMAGE --> MOUNT_SCRIPTS
    
    SCRATCH_DIR --> INFERNET
    INFERNET --> MAKENETWORK
    MAKENETWORK --> SCRATCH_DIR
```

Sources: [README.md:132-146](), [example_analysis.sh:15-26]()

## Error Handling and Validation

The pipeline includes several validation checkpoints and common failure modes that administrators should understand.

### Common Pipeline Failures

| Stage | Common Issue | Symptom | Resolution |
|-------|-------------|---------|-----------|
| Extraction | Unsupported firmware format | `extractor.py` fails | Check binwalk compatibility |
| Architecture | Unknown architecture | No database entry created | Manual architecture specification |
| Image Creation | Filesystem corruption | `makeImage.sh` fails | Re-extract or use different firmware |
| Network Inference | No network interfaces found | No `run.sh` generated | Check initial boot log |
| Network Inference | Init process crashes | NVRAM errors in log | Add missing NVRAM defaults |

Sources: [README.md:155-171]()

### Pipeline State Validation

The pipeline creates several artifacts that can be used to validate successful completion:

1. **Database Entries**: Verify `image`, `object`, and `object_to_image` tables are populated
2. **QEMU Image**: Check `scratch/N/image.raw` exists and has correct size
3. **Boot Log**: Examine `scratch/N/qemu.initial.serial.log` for successful boot
4. **Run Script**: Confirm `scratch/N/run.sh` is generated with proper network configuration

Sources: [README.md:135-146](), [README.md:155-171]()

## Integration with Analysis Tools

The pipeline prepares firmware for subsequent analysis phases by creating standardized artifacts that analysis tools expect.

### Pipeline Output Interfaces

```mermaid
graph LR
    subgraph "Pipeline Outputs"
        RUNSH["scratch/N/run.sh<br/>(Emulation launcher)"]
        IMGRAW["scratch/N/image.raw<br/>(QEMU disk image)"]
        SERIALLOG["scratch/N/qemu.final.serial.log<br/>(Runtime log)"]
        DBENTRIES[("Database entries<br/>(Metadata)")]
    end
    
    subgraph "Analysis Tools"
        SNMPWALK["analyses/snmpwalk.sh<br/>(SNMP analysis)"]
        WEBACCESS["analyses/webAccess.py<br/>(Web interface analysis)"]
        RUNEXPLOITS["analyses/runExploits.py<br/>(Vulnerability testing)"]
        NMAP["nmap<br/>(Network discovery)"]
    end
    
    RUNSH --> SNMPWALK
    RUNSH --> WEBACCESS
    RUNSH --> RUNEXPLOITS
    RUNSH --> NMAP
    
    IMGRAW --> WEBACCESS
    SERIALLOG --> WEBACCESS
    DBENTRIES --> WEBACCESS
```

Sources: [README.md:148-151]()

---

