<!-- source: DeepWiki mcp.deepwiki.com · repo firmadyne/firmadyne · page 8 Examples and Tutorials · fetched 2026-11-16 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example_analysis.sh](example_analysis.sh)

</details>



This page provides step-by-step tutorials and practical examples for common FIRMADYNE workflows. It demonstrates how to analyze firmware images from initial extraction through dynamic emulation and security analysis.

For detailed information about system configuration, see [System Configuration](#3). For comprehensive coverage of analysis capabilities, see [Analysis and Testing Tools](#6).

## Basic Firmware Analysis Tutorial

This tutorial walks through the complete firmware analysis process using a Netgear WNAP320 firmware image as an example. The workflow demonstrates the core FIRMADYNE pipeline from firmware extraction to security analysis.

### Complete Analysis Workflow

```mermaid
sequenceDiagram
    participant U as "User"
    participant E as "extractor.py"
    participant GA as "getArch.sh"
    participant T2D as "tar2db.py"
    participant MI as "makeImage.sh"
    participant IN as "inferNetwork.sh"
    participant RS as "run.sh"
    participant AN as "Analysis Tools"
    participant DB as "PostgreSQL"

    U->>E: "Extract firmware"
    E->>DB: "Store image metadata"
    U->>GA: "Detect architecture"
    GA->>DB: "Update arch field"
    U->>T2D: "Load filesystem to DB"
    T2D->>DB: "Populate object tables"
    U->>MI: "Create QEMU image"
    MI->>MI: "Build bootable disk"
    U->>IN: "Infer network config"
    IN->>IN: "Generate run.sh"
    U->>RS: "Start emulation"
    RS->>AN: "Firmware running"
    AN->>U: "Analysis results"
```

### Step-by-Step Process

#### Step 1: Download and Extract Firmware

Download the target firmware image and extract its filesystem:

```bash
# Download firmware
wget http://www.downloads.netgear.com/files/GDC/WNAP320/WNAP320%20Firmware%20Version%202.0.3.zip

# Extract filesystem (no kernel, no parallel processing)
./sources/extractor/extractor.py -b Netgear -sql 127.0.0.1 -np -nk "WNAP320 Firmware Version 2.0.3.zip" images
```

The `extractor.py` script extracts the firmware filesystem and stores metadata in the PostgreSQL database. The `-nk` flag skips kernel extraction, `-np` disables parallel processing, and `-sql` specifies the database server.

Sources: [README.md:134-136]()

#### Step 2: Architecture Detection

Identify the firmware's target architecture:

```bash
./scripts/getArch.sh ./images/1.tar.gz
```

The `getArch.sh` script analyzes the extracted filesystem to determine the processor architecture (ARM, MIPS, etc.) and updates the database.

Sources: [README.md:137-138]()

#### Step 3: Database Population

Load the filesystem contents into the database:

```bash
./scripts/tar2db.py -i 1 -f ./images/1.tar.gz
```

The `tar2db.py` script populates the `object` and `object_to_image` database tables with file metadata from the extracted filesystem.

Sources: [README.md:139-140]()

#### Step 4: QEMU Image Creation

Generate a bootable QEMU disk image:

```bash
sudo ./scripts/makeImage.sh 1
```

The `makeImage.sh` script creates a QEMU-compatible disk image containing the firmware filesystem and necessary boot components.

Sources: [README.md:141-142]()

#### Step 5: Network Configuration Inference

Automatically determine network settings:

```bash
./scripts/inferNetwork.sh 1
```

The `inferNetwork.sh` script boots the firmware in QEMU to detect network interfaces and generate appropriate configuration. Results are logged to `./scratch/1/qemu.initial.serial.log`.

Sources: [README.md:143-144]()

#### Step 6: Firmware Emulation

Start the emulated firmware:

```bash
./scratch/1/run.sh
```

The dynamically generated `run.sh` script launches the firmware in QEMU with the inferred network configuration. The system creates TAP devices and network routes on the host.

Sources: [README.md:145-147]()

## Analysis Examples

Once the firmware is running, various analysis tools can examine the emulated system:

### Analysis Tools Workflow

```mermaid
graph TD
    FW["Emulated Firmware<br/>192.168.0.100"] --> SNMP["snmpwalk.sh<br/>SNMP Analysis"]
    FW --> WEB["webAccess.py<br/>Web Interface Analysis"]
    FW --> EXPLOIT["runExploits.py<br/>Vulnerability Testing"]
    FW --> NMAP["nmap<br/>Network Scanning"]
    
    SNMP --> SNMPOUT["SNMP Community Dumps"]
    WEB --> WEBOUT["Accessible Web Pages"]
    EXPLOIT --> EXPLOITOUT["Vulnerability Reports"]
    NMAP --> NMAPOUT["Service Fingerprints"]
```

### SNMP Analysis

Dump SNMP community information:

```bash
./analyses/snmpwalk.sh 192.168.0.100
```

This script extracts data from `public` and `private` SNMP v2c communities without authentication.

Sources: [README.md:148]()

### Web Interface Analysis

Analyze accessible web pages:

```bash
./analyses/webAccess.py 1 192.168.0.100 log.txt
```

The `webAccess.py` script enumerates web server files and categorizes them by authentication requirements.

Sources: [README.md:149]()

### Vulnerability Testing

Run automated exploit testing:

```bash
mkdir exploits
./analyses/runExploits.py -t 192.168.0.100 -o exploits/exploit -e x
```

The `runExploits.py` script tests for 60 known vulnerabilities using Metasploit Framework exploits, plus 14 previously-unknown vulnerabilities discovered by the FIRMADYNE team.

Sources: [README.md:150]()

### Network Service Discovery

Perform comprehensive network scanning:

```bash
sudo nmap -O -sV 192.168.0.100
```

Standard network reconnaissance tools can analyze the emulated firmware's network services and fingerprint the operating system.

Sources: [README.md:151]()

## Automated Analysis Script Example

The repository includes a complete automated analysis script that demonstrates the entire workflow:

### Script Overview

```mermaid
flowchart TD
    START["example_analysis.sh"] --> DOWNLOAD["Download WNAP320 Firmware"]
    DOWNLOAD --> EXTRACT["python3 extractor.py"]
    EXTRACT --> ARCH["getArch.sh"]
    ARCH --> TAR2DB["tar2db.py"]
    TAR2DB --> MAKEIMG["makeImage.sh"]
    MAKEIMG --> INFNET["inferNetwork.sh"]
    INFNET --> RUN["run.sh"]
    RUN --> END["Firmware Running"]
    
    MAKEIMG --> ERROR{{"makeImage.sh returns error"}}
    ERROR --> CONTINUE["Continue with set +e"]
```

### Key Script Components

The [example_analysis.sh:1-30]() script demonstrates several important aspects:

**Docker Environment Setup**: The script is designed to run in a privileged Docker container with network access:
```bash
# docker run --privileged --rm -v $PWD:/work -w /work -it --net=host firmadyne
```

**Error Handling**: The script includes error handling for known issues with `makeImage.sh`:
```bash
# FIXME: Why does the following command return error status?
set +e
echo "firmadyne" | sudo -SE ./scripts/makeImage.sh 1
set -e
```

**Automated Workflow**: The script chains all major processing steps without user intervention.

Sources: [example_analysis.sh:1-30]()

## Debugging and Troubleshooting Tutorial

### Common Issues and Solutions

#### Issue: `run.sh` Not Generated

This occurs when network configuration inference fails. The troubleshooting process follows a systematic approach:

```mermaid
flowchart TD
    ISSUE["run.sh not generated"] --> CHECK1["Check inferNetwork.sh output"]
    CHECK1 --> FOUND{"Interfaces found?"}
    FOUND -->|Yes| BUG["Report bug"]
    FOUND -->|No| CHECK2["Examine qemu.initial.serial.log"]
    CHECK2 --> MOUNT{"Ends with 'Unable to mount root fs'?"}
    MOUNT -->|Yes| KPARTX["kpartx issue<br/>Delete scratch dir<br/>Restart at makeImage.sh"]
    MOUNT -->|No| TIMEOUT["Increase timeout in inferNetwork.sh<br/>from 60 to 120 seconds"]
    CHECK2 --> NVRAM{"NVRAM operation failed?"}
    NVRAM -->|Yes| NVRAMFIX["Add NVRAM entries<br/>to libnvram config"]
```

Sources: [README.md:155-161]()

#### Issue: Kernel Panic - No Working Init

When the firmware uses a non-standard initialization process:

1. Manually inspect the filesystem to identify the correct init process
2. Modify the boot parameters by appending `init=<path>` to QEMU
3. The init path must be the full path to the initialization binary

Sources: [README.md:162-163]()

#### Issue: Process Crashes with SIGSEGV

This typically indicates missing NVRAM entries:

1. Identify the failed NVRAM operation in the logs
2. Add the missing NVRAM entry to `NVRAM_DEFAULTS_PATH`
3. Update `NVRAM_DEFAULTS` in the libnvram configuration
4. Recompile libnvram if modifying `config.h`

Sources: [README.md:165-166]()

### Debug Methods

#### Full-System Debugging

For comprehensive debugging with GDB:

1. Compile a statically-linked `gdbserver` for the target architecture
2. Copy `gdbserver` into the firmware filesystem
3. Attach to the process of interest
4. Connect remotely using `gdb-multiarch`

#### QEMU GDB Stub

For kernel-level debugging:

1. Pass `-s -S` parameters to QEMU
2. Connect using `target remote localhost:1234` from `gdb-multiarch`
3. Manually add symbol files with `add-symbol-file` in GDB
4. Set breakpoints around `try_to_run_init_process()` in the kernel

#### User-Mode Emulation

For simplified debugging:

1. `chroot` into the firmware image (optional)
2. Set `LD_LIBRARY_PATH` to include FIRMADYNE libnvram
3. Use QEMU user-mode with `-L` parameter pointing to firmware `/lib`
4. Attach directly with `gdb-multiarch`

Sources: [README.md:168-171]()

## Console Access and System Management

### Default Access

The emulated firmware provides console access with default credentials:
- Username: `root`
- Password: `password`

### QEMU Monitor Commands

Important QEMU monitor key combinations:
- `Ctrl-c`: Send interrupt to guest
- `Ctrl-a + x`: Terminate emulation
- Console automatically connects to terminal

### Filesystem Mounting

Mount and unmount the firmware filesystem for inspection:

```bash
# Mount filesystem
./scripts/mount.sh 1

# Access files at scratch/1/image

# Unmount filesystem  
./scripts/umount.sh 1
```

Sources: [README.md:147-152]()

---

