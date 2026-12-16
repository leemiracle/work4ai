<!-- source: DeepWiki mcp.deepwiki.com · repo pr0v3rbs/FirmAE · page 3 Firmware Analysis Workflow · fetched 2026-11-16 -->

# Firmware Analysis Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.sh](run.sh)

</details>



## Purpose and Scope

This page explains the end-to-end process for analyzing firmware images using FirmAE. The firmware analysis workflow consists of a series of stages from firmware extraction to emulation and optional vulnerability analysis. This page focuses specifically on the workflow itself; for details about individual components like firmware extraction or network configuration, see their respective dedicated pages ([Firmware Extraction Process](#3.1), [QEMU Image Creation](#3.2), [Network Configuration System](#3.3), and [Emulation Testing](#3.4)).

## Workflow Overview

The FirmAE firmware analysis workflow follows a linear pipeline architecture that progressively transforms a raw firmware image into an emulated system that can be analyzed. The process is highly automated, implementing multiple arbitration techniques to achieve a high emulation success rate.

```mermaid
flowchart TD
    firmware["Firmware Image"] --> extract["1. Firmware Extraction"]
    extract --> arch["2. Architecture Detection"]
    arch --> image["3. QEMU Image Creation"]
    image --> network["4. Network Configuration"]
    network --> emulation["5. Emulation Testing"]
    emulation --> result{Successful?}
    result -->|Yes| analysis["6. Vulnerability Analysis (Optional)"]
    result -->|No| debug["Debugging (Optional)"]
```

Sources: [run.sh:75-302](), [README.md:27-53]()

## Core Workflow Stages

### 1. Firmware Extraction

The first stage extracts both the filesystem and kernel from the firmware image. This extraction is performed using `extractor.py`, which creates a unique identifier (IID) for the firmware image and stores the extracted filesystem and kernel in the `images` directory.

Key activities:
- Extract filesystem from firmware image
- Extract kernel from firmware image
- Generate unique image identifier (IID)
- Create working directory in scratch space

Sources: [run.sh:104-124]()

### 2. Architecture Determination and Setup

Once the filesystem is extracted, FirmAE determines the architecture of the firmware to select the appropriate QEMU emulator. 

Key activities:
- Identify CPU architecture using `getArch.py`
- Validate that the architecture is supported
- Infer kernel version if kernel is available
- Create necessary metadata files

Sources: [run.sh:157-179]()

### 3. QEMU Image Creation

This stage prepares the filesystem for emulation by converting it to a format that QEMU can use.

Key activities:
- Import filesystem data into database using `tar2db.py`
- Create QEMU disk image using `makeImage.sh`
- Apply filesystem patches and modifications as needed

Sources: [run.sh:185-197]()

### 4. Network Configuration

FirmAE configures the network environment for the emulated firmware to ensure proper connectivity.

Key activities:
- Infer network interfaces using `makeNetwork.py`
- Configure network settings for emulation
- Set up TAP interfaces and bridges
- Prepare for connectivity testing

Sources: [run.sh:203-215]()

### 5. Emulation Testing

Once the image and network are prepared, FirmAE tests the emulation to verify that it works correctly.

Key activities:
- Run the emulation using appropriate QEMU binary
- Test network connectivity (ping test)
- Test web service availability
- Report success or failure

Sources: [run.sh:219-237]()

### 6. Vulnerability Analysis (Optional)

If emulation is successful and analysis mode is selected, FirmAE performs vulnerability analysis on the firmware.

Key activities:
- Wait for web services to start
- Run vulnerability analyses using `analyses_all.sh`
- Collect and report results
- Clean up resources after analysis

Sources: [run.sh:243-263]()

## Workflow Implementation

The firmware analysis workflow is implemented primarily in `run.sh`, which orchestrates the entire process. The script uses a modular approach where each stage is handled by specialized scripts and tools.

```mermaid
flowchart TD
    run_sh["run.sh (Main Orchestrator)"] --> extractor["extractor.py"]
    run_sh --> getArch["getArch.py"]
    run_sh --> inferKernel["inferKernel.py"]
    run_sh --> tar2db["tar2db.py"]
    run_sh --> makeImage["makeImage.sh"]
    run_sh --> makeNetwork["makeNetwork.py"]
    run_sh --> test_emulation["test_emulation.sh (implied)"]
    run_sh --> analyses_all["analyses_all.sh"]
    
    subgraph "Data Storage"
        images["images/ directory"]
        scratch["scratch/ directory"]
        postgres["PostgreSQL DB"]
    end
    
    extractor -->|"stores extracted files"| images
    extractor -->|"stores metadata"| postgres
    tar2db -->|"imports filesystem"| postgres
    getArch -->|"queries"| images
    makeImage -->|"creates"| scratch
    makeNetwork -->|"configures"| scratch
```

Sources: [run.sh:75-302]()

## Operational Modes

FirmAE supports several operational modes that affect how the workflow executes:

| Mode | Flag | Description | Exit Behavior |
|------|------|-------------|---------------|
| Check Mode | `-c` or `--check` | Checks if firmware can be emulated successfully | Exits after checking |
| Analyze Mode | `-a` or `--analyze` | Runs vulnerability analysis on successfully emulated firmware | Exits after analysis |
| Run Mode | `-r` or `--run` | Just runs the emulation without analysis | Keeps running until manually stopped |
| Debug Mode | `-d` or `--debug` | Enables debugging tools for the emulation | Keeps running until debugging complete |
| Boot Debug Mode | `-b` or `--boot` | Enables kernel boot debugging using QEMU | Keeps running until manually stopped |

Example usage:
```bash
# Check if firmware can be emulated
sudo ./run.sh -c <brand> <firmware>

# Analyze firmware for vulnerabilities
sudo ./run.sh -a <brand> <firmware>

# Run emulation without analysis
sudo ./run.sh -r <brand> <firmware>

# Debug emulation
sudo ./run.sh -d <brand> <firmware>

# Debug kernel boot process
sudo ./run.sh -b <brand> <firmware>
```

Sources: [run.sh:1-12](), [run.sh:30-48](), [README.md:39-48]()

## Workflow Monitoring and Metrics

FirmAE tracks various metrics during the workflow execution to help assess performance and diagnose issues:

1. **Time Measurements**: The duration of each stage is recorded in the scratch directory for the firmware:
   - Extraction time: `time_extract`
   - Architecture detection time: `time_arch`
   - Database import time: `time_tar`
   - Image creation time: `time_image`
   - Network configuration time: `time_network`
   - Analysis time (if applicable): `time_analyze`

2. **Status Indicators**:
   - `ping`: Whether network connectivity was achieved
   - `web`: Whether web service was accessible
   - `result`: Overall success or failure of emulation
   - `ip`: IP address of the emulated firmware

3. **Log Files**:
   - `tar2db.log`: Log of the database import process
   - `makeImage.log`: Log of the image creation process
   - `makeNetwork.log`: Log of the network configuration process

```mermaid
flowchart LR
    run_sh["run.sh"] --> metrics["Metrics Collection"]
    
    subgraph "Time Metrics"
        time_extract["time_extract"]
        time_arch["time_arch"]
        time_tar["time_tar"]
        time_image["time_image"]
        time_network["time_network"]
        time_analyze["time_analyze"]
    end
    
    subgraph "Status Indicators"
        ping["ping (boolean)"]
        web["web (boolean)"]
        result["result (boolean)"]
        ip["ip (string)"]
    end
    
    subgraph "Log Files"
        tar2db_log["tar2db.log"]
        makeImage_log["makeImage.log"]
        makeNetwork_log["makeNetwork.log"]
    end
    
    metrics --> time_extract
    metrics --> time_arch
    metrics --> time_tar
    metrics --> time_image
    metrics --> time_network
    metrics --> time_analyze
    
    metrics --> ping
    metrics --> web
    metrics --> result
    metrics --> ip
    
    metrics --> tar2db_log
    metrics --> makeImage_log
    metrics --> makeNetwork_log
```

Sources: [run.sh:151-152](), [run.sh:177-179](), [run.sh:189-190](), [run.sh:196-197](), [run.sh:214-215](), [run.sh:262-263]()

## Arbitration Techniques

FirmAE employs five key arbitration techniques to significantly increase the emulation success rate. These techniques can be enabled or disabled in the `firmae.config` file.

| Technique | Environment Variable | Description |
|-----------|----------------------|-------------|
| Boot Arbitration | `FIRMAE_BOOT` | Addresses issues in the boot process |
| Network Arbitration | `FIRMAE_NETWORK` | Resolves network configuration issues |
| NVRAM Arbitration | `FIRMAE_NVRAM` | Handles NVRAM emulation challenges |
| Kernel Arbitration | `FIRMAE_KERNEL` | Addresses kernel-level issues |
| /etc Arbitration | `FIRMAE_ETC` | Resolves configuration file issues |

Sources: [README.md:71-86]()

## Performance Considerations

The firmware analysis workflow is designed to be robust but has some built-in safeguards:

1. **Timeouts**: Various stages have timeouts to prevent hanging:
   - Extraction has a 300-second timeout
   - Network configuration has a configurable timeout (default: 240 seconds when `/etc` arbitration is enabled)

2. **Parallel Execution**: When using Docker, multiple firmware analyses can be executed in parallel using `docker-helper.py`

3. **Resource Cleanup**: The workflow includes cleanup steps to release resources after completion

Sources: [run.sh:107-109](), [run.sh:123-124](), [run.sh:205-208](), [README.md:95-101]()

---

