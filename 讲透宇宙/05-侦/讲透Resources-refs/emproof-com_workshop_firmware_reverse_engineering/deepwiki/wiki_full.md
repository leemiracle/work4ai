# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to the `workshop_firmware_reverse_engineering` repository, describing its purpose, structure, target audience, and the technologies employed to deliver hands-on firmware reverse engineering education.

For detailed setup instructions, see [Getting Started](#2). For documentation of individual tasks, see [Workshop Tasks](#4). For Docker infrastructure details, see [Docker Infrastructure](#3).

**Sources:** [README.md:1-99]()

## Purpose and Scope

The `workshop_firmware_reverse_engineering` repository contains educational materials for Emproof's firmware reverse engineering workshop, originally presented at ScapyCon Automotive 2025. The workshop teaches foundational security analysis skills through 15 self-contained, practical tasks that progressively introduce reverse engineering concepts.

The repository is designed for technical audiences with minimal security experience, providing a structured learning environment that includes:

- Pre-built ARM binary samples (AArch64 and ARMv7 architectures)
- Docker-based execution environment for cross-platform consistency
- Step-by-step task instructions with hints and solutions
- Support for both free and commercial reverse engineering tools

**Sources:** [README.md:1-16]()

## Workshop Goals and Target Audience

### Target Audience

The workshop targets technical professionals with programming or systems knowledge but limited security experience. Participants should be comfortable with:

- Basic command-line operations
- Understanding compiled code concepts
- Reading technical documentation

No prior reverse engineering or assembly language experience is required.

### Learning Outcomes

Participants who complete the workshop will gain practical skills in:

| Skill Category | Specific Techniques |
|----------------|---------------------|
| Binary Analysis | ELF file structure, metadata extraction, disassembly interpretation |
| Software Cracking | Hardcoded secret extraction, license validation bypass, binary patching |
| Keygenning | Serial validation algorithm reversal, keygen development |
| String Analysis | Encrypted string identification, decryption routine analysis |
| Firmware Analysis | Embedded Linux filesystem unpacking, bare-metal memory map reconstruction |
| Cryptography Detection | EVP API call identification, key/IV parameter backtracking |
| Anti-Analysis Bypass | Code checksumming, control flow obfuscation normalization |

**Sources:** [README.md:3-12]()

## Repository Structure

### Directory Layout

```mermaid
graph TB
    root["workshop_firmware_reverse_engineering/"]
    
    root --> readme["README.md"]
    root --> license["LICENSE"]
    root --> slides["slides.pdf"]
    root --> docker_run["docker_run.sh"]
    root --> compose["compose.yaml"]
    root --> dockerfile["Dockerfile"]
    root --> tasks["tasks/"]
    
    tasks --> hello["hello_world/"]
    tasks --> license_c["license_check/"]
    tasks --> game["game/"]
    tasks --> keygen1["keygenning_1/"]
    tasks --> keygen2["keygenning_2/"]
    tasks --> string["string_encryption/"]
    tasks --> mirai["mirai/"]
    tasks --> emb1["embedded_linux_1/"]
    tasks --> emb2["embedded_linux_2/"]
    tasks --> car["car_demo/"]
    tasks --> iot["iot_diag/"]
    tasks --> crypto["crypto_detection/"]
    tasks --> anti["license_check_anti_patching/"]
    tasks --> fib["fibonacci_obfuscation/"]
    tasks --> other["... (15 tasks total)"]
    
    hello --> h_samples["samples/"]
    hello --> h_task["task.md"]
    
    license_c --> l_samples["samples/"]
    license_c --> l_task["task.md"]
```

### Core Components

| Component | Purpose | Reference |
|-----------|---------|-----------|
| `README.md` | Workshop introduction, setup guide, task ordering | [Getting Started](#2) |
| `docker_run.sh` | Build orchestration and container launch script | [Build Orchestration](#3.1) |
| `compose.yaml` | Docker Compose service definition | [Container Service Definition](#3.2) |
| `Dockerfile` | Kali Linux-based image with ARM toolchain | [Kali Image Contents](#3.3) |
| `tasks/` | 15 independent task directories | [Workshop Tasks](#4) |
| `slides.pdf` | Presentation materials | [Workshop Presentation Materials](#6) |
| `LICENSE` | GPL-2.0 license with third-party exclusions | [Licensing and Legal](#5) |

**Sources:** [README.md:20-99]()

### Task Directory Structure

Each task follows a consistent organization pattern:

```mermaid
graph LR
    task["tasks/<task_name>/"]
    task --> samples["samples/"]
    task --> taskmd["task.md"]
    
    samples --> binaries["Binary executables<br/>(*.aarch64, *.armv7)"]
    samples --> source["Source code<br/>(optional, *.c)"]
    samples --> firmware["Firmware images<br/>(task-specific)"]
    
    taskmd --> instructions["Step-by-step instructions"]
    taskmd --> hints["Analysis hints"]
    taskmd --> solutions["Expected outcomes"]
```

**Sources:** [README.md:52-56]()

## Technology Stack and Tool Ecosystem

### Execution Environment

The workshop employs a Docker-based ARM64 execution environment to ensure consistency across different host platforms:

```mermaid
graph TB
    subgraph host["Host System (Any Architecture)"]
        tools["Static Analysis Tools"]
        ghidra["Ghidra<br/>(Free, all architectures)"]
        binja_free["Binary Ninja Free<br/>(ARMv7 only)"]
        binja_full["Binary Ninja Licensed<br/>(All architectures)"]
        
        tools --> ghidra
        tools --> binja_free
        tools --> binja_full
    end
    
    subgraph docker["Docker Container (linux/arm64)"]
        kali["Kali Linux Rolling Base"]
        
        subgraph runtime["Runtime Support"]
            qemu["QEMU binfmt handlers"]
            aarch64_rt["AArch64 execution"]
            armv7_rt["ARMv7 (armhf) execution"]
        end
        
        subgraph toolchain["Development Tools"]
            binutils["GNU Binutils<br/>(objdump, readelf, etc.)"]
            gcc_arm["gcc-arm-linux-gnueabihf"]
            build_ess["build-essential"]
        end
        
        subgraph sec_tools["Security Tools"]
            binwalk["Binwalk<br/>(firmware extraction)"]
            john["John the Ripper"]
            wordlists["Password wordlists"]
        end
        
        kali --> runtime
        kali --> toolchain
        kali --> sec_tools
    end
    
    subgraph samples["Task Samples"]
        aarch64_bin["*.aarch64 binaries"]
        armv7_bin["*.armv7 binaries"]
    end
    
    ghidra -.-> aarch64_bin
    ghidra -.-> armv7_bin
    binja_free -.-> armv7_bin
    binja_full -.-> aarch64_bin
    binja_full -.-> armv7_bin
    
    qemu --> aarch64_rt
    qemu --> armv7_rt
    aarch64_rt --> aarch64_bin
    armv7_rt --> armv7_bin
```

**Sources:** [README.md:27-48](), [Dockerfile:1-50]()

### Tool Compatibility Matrix

The workshop provides binary samples in two architectures to accommodate different tool capabilities:

| Tool | AArch64 Support | ARMv7 Support | License | Decompiler |
|------|-----------------|---------------|---------|------------|
| Ghidra | ✓ Full | ✓ Full | Free (NSA) | ✓ Yes |
| Binary Ninja Free | ✗ Not supported | ✓ Full | Free (limited) | ✓ Basic |
| Binary Ninja Licensed | ✓ Full | ✓ Full | Commercial | ✓ Advanced |

Due to Binary Ninja Free's lack of AArch64 support, many tasks provide companion `*.armv7` binaries alongside default `*.aarch64` versions.

**Sources:** [README.md:40-48]()

## Learning Pathway and Content Organization

### Task Categories

The 15 workshop tasks are organized into conceptual groups that progressively build skills:

```mermaid
graph TD
    start["Workshop Entry"]
    
    start --> intro["Introduction Tasks"]
    intro --> hello_world["hello_world<br/>ELF basics, tool familiarization"]
    
    intro --> basic["Basic Reverse Engineering"]
    basic --> license_check["license_check<br/>Hardcoded secrets, patching"]
    basic --> game_task["game<br/>Logic analysis, mode bypass"]
    
    basic --> intermediate["Intermediate Techniques"]
    intermediate --> keygenning_1["keygenning_1<br/>Serial validation reversal"]
    intermediate --> keygenning_2["keygenning_2<br/>Advanced keygen (salts/encoding)"]
    intermediate --> string_encryption["string_encryption<br/>Decryption routine identification"]
    intermediate --> mirai_task["mirai<br/>Malware triage, obfuscated strings"]
    
    intermediate --> firmware["Firmware Analysis Track"]
    firmware --> embedded_linux_1["embedded_linux_1<br/>Firmware unpacking, login cracking"]
    firmware --> embedded_linux_2["embedded_linux_2<br/>Hidden binary discovery"]
    firmware --> car_demo["car_demo<br/>Bare-metal analysis, memory maps"]
    firmware --> iot_diag["iot_diag<br/>Datasheet-driven reconstruction"]
    
    intermediate --> advanced["Advanced Topics Track"]
    advanced --> crypto_detection["crypto_detection<br/>EVP call ID, key/IV extraction"]
    advanced --> license_check_anti_patching["license_check_anti_patching<br/>CRC guard bypass"]
    advanced --> fibonacci_obfuscation["fibonacci_obfuscation<br/>Control flow deobfuscation"]
```

### Recommended Progression

While tasks are self-contained and can be attempted independently, the suggested learning path is:

**Phase 1: Foundations**
1. `hello_world` - Introduction to ELF analysis and reverse engineering tools

**Phase 2: Basic Techniques**
2. `license_check` - Binary patching fundamentals
3. `game` - Logic analysis and trial mode bypass

**Phase 3: Intermediate Skills**
4. `keygenning_1` - Basic serial generation
5. `keygenning_2` - Advanced keygen techniques
6. `string_encryption` - Static string recovery
7. `mirai` - Malware analysis workflow

**Phase 4: Specialized Tracks**

*Firmware Analysis:*
8. `embedded_linux_1` - Linux firmware unpacking
9. `embedded_linux_2` - Hidden component analysis
10. `car_demo` - Bare-metal architecture identification
11. `iot_diag` - Memory layout reconstruction

*Advanced Topics:*
12. `crypto_detection` - Cryptographic API analysis
13. `license_check_anti_patching` - Anti-tampering bypass
14. `fibonacci_obfuscation` - Obfuscation normalization

**Sources:** [README.md:50-86]()

## Multi-Architecture Support

### Execution Model

The workshop runs ARM binaries on any host architecture through Docker's multi-platform capabilities:

```mermaid
graph LR
    subgraph host_types["Host Architectures"]
        x86["x86_64 Hosts<br/>(Intel/AMD)"]
        arm64["ARM64 Hosts<br/>(Apple Silicon, ARM servers)"]
    end
    
    subgraph docker_layer["Docker Layer"]
        buildx["docker buildx<br/>(Multi-platform builder)"]
        qemu_system["QEMU User Emulation<br/>(x86_64 → ARM64)"]
    end
    
    subgraph container["linux/arm64 Container"]
        binfmt["binfmt_misc handlers"]
        arm64_exec["Native AArch64 execution"]
        armv7_exec["ARMv7 execution via armhf libs"]
    end
    
    x86 -->|"Emulated execution"| qemu_system
    arm64 -->|"Native execution"| buildx
    
    qemu_system --> binfmt
    buildx --> binfmt
    
    binfmt --> arm64_exec
    binfmt --> armv7_exec
```

The `docker_run.sh` script orchestrates this setup by:

1. Installing QEMU binfmt handlers if not present ([docker_run.sh:15-25]())
2. Configuring Docker buildx for multi-platform builds ([docker_run.sh:28-35]())
3. Building or retrieving cached ARM64 image ([docker_run.sh:45-65]())
4. Launching interactive shell with volume mounts ([docker_run.sh:70-75]())

### Performance Characteristics

| Host Architecture | Container Execution | Build Time | Runtime Performance |
|-------------------|---------------------|------------|---------------------|
| ARM64 (Apple Silicon, ARM servers) | Native | Fast | Native speed |
| x86_64 (Intel/AMD systems) | QEMU emulation | Slower initial build | Acceptable for workshop tasks |

**Sources:** [README.md:27-39](), [docker_run.sh:1-80]()

## Licensing Structure

The repository employs a dual licensing model:

### GPL-2.0 Licensed Content

The majority of workshop materials are available under GPL-2.0:
- Infrastructure code (`docker_run.sh`, `compose.yaml`, `Dockerfile`)
- Documentation (`README.md`, `task.md` files)
- Custom-built binary samples
- Source code examples

### Third-Party Exclusions

The following directories contain externally-sourced materials restricted to educational use only:
- `tasks/mirai/samples/` - Real malware samples
- `tasks/embedded_linux_1/samples/` - Vendor firmware images
- `tasks/embedded_linux_2/samples/` - Vendor firmware images

These materials are provided for analysis and education only, without redistribution rights.

For complete licensing details, see [Licensing and Legal](#5).

**Sources:** [README.md:88-99](), [LICENSE:1-674]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker_run.sh](docker_run.sh)

</details>



This page guides users through the initial setup required to begin working with the workshop materials. It covers repository cloning, understanding the dual-environment architecture (host-based analysis tools and Docker-based execution environment), and verifying the installation. For detailed tool installation instructions, see [Prerequisites and Tool Installation](#2.1). For step-by-step Docker execution instructions, see [Running the Docker Environment](#2.2).

## Purpose and Scope

The workshop employs a split-architecture design where reverse engineering analysis occurs on the host machine using graphical tools (Ghidra, Binary Ninja), while binary execution happens inside a Docker container running ARM64 Linux. This section explains this architecture and walks through the initial setup steps required to prepare both environments.

---

## Setup Architecture Overview

The workshop infrastructure separates static analysis from dynamic execution to maximize compatibility across different host operating systems and CPU architectures.

**Diagram: Workshop Environment Architecture**

```mermaid
graph TB
    subgraph HostMachine["Host Machine (Windows/Linux/macOS)"]
        RepoClone["Repository Clone<br/>(git clone)"]
        HostTools["Analysis Tools"]
        Ghidra["Ghidra<br/>(ghidra-sre.org)"]
        BinaryNinja["Binary Ninja Free<br/>(binary.ninja/free)"]
        DockerEngine["Docker Engine"]
    end
    
    subgraph Container["Docker Container<br/>(platform: linux/arm64)"]
        KaliImage["kali-re-tools:arm64"]
        BinUtils["GNU Binutils<br/>(objdump, readelf)"]
        Binwalk["Binwalk"]
        Runtime["ARM64/ARMv7 Runtime<br/>(binfmt handlers)"]
        TaskFiles["Mounted /work<br/>(maps to ./*)"]
    end
    
    RepoClone -->|"provides"| HostTools
    RepoClone -->|"contains"| DockerRunScript["docker_run.sh"]
    RepoClone -->|"contains"| Dockerfile["Dockerfile"]
    RepoClone -->|"contains"| ComposeYAML["compose.yaml"]
    
    HostTools --> Ghidra
    HostTools --> BinaryNinja
    
    DockerRunScript -->|"orchestrates"| DockerEngine
    Dockerfile -->|"defines"| KaliImage
    ComposeYAML -->|"configures"| Container
    
    DockerEngine -->|"builds/runs"| Container
    
    KaliImage --> BinUtils
    KaliImage --> Binwalk
    KaliImage --> Runtime
    
    RepoClone -.->|"volume mount"| TaskFiles
    
    Ghidra -.->|"analyzes"| TaskFiles
    BinaryNinja -.->|"analyzes"| TaskFiles
    Runtime -.->|"executes"| TaskFiles
```

**Sources:** [README.md:18-48](), [docker_run.sh:1-30]()

---

## Repository Structure

The repository follows a standardized layout with infrastructure files at the root and task-specific materials in subdirectories.

| Path | Purpose |
|------|---------|
| `README.md` | Workshop overview and setup instructions |
| `docker_run.sh` | Docker environment orchestration script |
| `Dockerfile` | Kali Linux ARM64 image definition |
| `compose.yaml` | Docker Compose service configuration |
| `slides.pdf` | Workshop presentation materials |
| `tasks/*/` | Individual task directories |
| `tasks/*/samples/` | Binary samples and source code for each task |
| `tasks/*/task.md` | Task instructions and hints |

**Sources:** [README.md:52-56]()

---

## Initial Setup Steps

### Step 1: Clone the Repository

Execute the following commands to clone the repository and navigate to its root directory:

```bash
git clone https://github.com/emproof-com/workshop_firmware_reverse_engineering
cd workshop_firmware_reverse_engineering
```

**Sources:** [README.md:20-25]()

### Step 2: Install Host-Based Analysis Tools

Install the following graphical reverse engineering tools on the host machine (not in the Docker container):

| Tool | Support | Notes |
|------|---------|-------|
| **Ghidra** | AArch64, ARMv7, all architectures | Recommended; free and open-source |
| **Binary Ninja Free** | ARMv7 only | AArch64 **not supported** in free version |
| **Binary Ninja Licensed** | AArch64, ARMv7 | Full commercial version supports all architectures |

These tools are available for Windows, Linux, and macOS. See [Prerequisites and Tool Installation](#2.1) for detailed installation instructions and capability matrices.

**Sources:** [README.md:40-47]()

### Step 3: Build and Run the Docker Environment

Execute the Docker orchestration script:

```bash
./docker_run.sh
```

This script performs the following operations:

1. Installs QEMU binfmt handlers if not present ([docker_run.sh:4-8]())
2. Configures Docker buildx for multi-architecture builds ([docker_run.sh:10-12]())
3. Builds or retrieves cached ARM64 Kali Linux image ([docker_run.sh:14-24]())
4. Launches an interactive container shell ([docker_run.sh:29-30]())

The first execution may take several minutes to build the image. Subsequent runs use cached images identified by the Dockerfile SHA256 hash.

For detailed information about the build process and container contents, see [Running the Docker Environment](#2.2) and [Docker Infrastructure](#3).

**Sources:** [README.md:27-38](), [docker_run.sh:1-30]()

---

## Environment Architecture Details

**Diagram: Dual-Environment Execution Model**

```mermaid
flowchart TB
    subgraph Analysis["Static Analysis Workflow (Host)"]
        OpenBinary["Open binary in<br/>Ghidra/Binary Ninja"]
        Disassemble["Disassemble/Decompile"]
        IdentifyTarget["Identify target logic<br/>(e.g., license validation)"]
        CreatePatch["Apply patch or<br/>extract keygen logic"]
        ExportBinary["Export modified binary"]
    end
    
    subgraph Execution["Dynamic Execution Workflow (Container)"]
        ContainerShell["Container shell<br/>(bash in /work)"]
        RunOriginal["Execute original binary<br/>(./samples/binary)"]
        ObserveBehavior["Observe behavior"]
        RunPatched["Execute patched binary"]
        VerifySuccess["Verify bypass/crack"]
    end
    
    OpenBinary --> Disassemble
    Disassemble --> IdentifyTarget
    IdentifyTarget --> CreatePatch
    CreatePatch --> ExportBinary
    
    ContainerShell --> RunOriginal
    RunOriginal --> ObserveBehavior
    ObserveBehavior -.->|"informs"| IdentifyTarget
    
    ExportBinary -.->|"test"| RunPatched
    RunPatched --> VerifySuccess
    VerifySuccess -.->|"iterate if needed"| OpenBinary
```

The workflow follows an iterative cycle:
1. Execute the binary in the container to observe its behavior
2. Analyze the binary statically on the host using Ghidra or Binary Ninja
3. Create modifications (patches or keygens)
4. Test the modifications in the container
5. Repeat until the objective is achieved

**Sources:** [README.md:40-47]()

---

## Architecture Compatibility

The Docker container runs with `platform: "linux/arm64"` to provide a consistent ARM64 execution environment regardless of the host CPU architecture.

| Host Architecture | Execution Mode | Performance Characteristics |
|-------------------|----------------|----------------------------|
| x86_64 (Intel/AMD) | QEMU emulation | Slower initial build and runtime; expected behavior |
| ARM64 (Apple Silicon, ARM servers) | Native execution | Faster build and runtime; native performance |

The container also supports ARMv7 (armhf) binaries through binfmt handlers registered by `docker_run.sh`. This enables Binary Ninja Free users to analyze the `*.armv7` companion binaries provided with several tasks.

**Sources:** [README.md:35-38](), [docker_run.sh:4-8]()

---

## Verification Workflow

After completing the setup steps, verify the environment is functioning correctly.

**Diagram: Environment Verification Process**

```mermaid
sequenceDiagram
    participant User
    participant Host as "Host Terminal"
    participant Script as "docker_run.sh"
    participant Container as "Container Shell"
    
    User->>Host: ./docker_run.sh
    Host->>Script: Execute orchestration
    
    Script->>Script: Check /proc/sys/fs/binfmt_misc/qemu-aarch64
    
    alt binfmt missing
        Script->>Script: docker run tonistiigi/binfmt --install all
    end
    
    Script->>Script: Calculate SHA256(Dockerfile)
    Script->>Script: Check for cached image
    
    alt image not cached
        Script->>Script: docker buildx build --platform linux/arm64
        Note over Script: Building kali-re-tools:arm64<br/>(may take several minutes)
    end
    
    Script->>Script: docker tag HASH_TAG kali-re-tools:arm64
    Script->>Container: docker compose run --rm kali
    
    Container-->>User: root@container:/work#
    
    User->>Container: file tasks/hello_world/samples/hello_world
    Container-->>User: ELF 64-bit LSB executable, ARM aarch64
    
    User->>Container: ./tasks/hello_world/samples/hello_world
    Container-->>User: Hello, World!
    
    User->>Container: exit
    Container-->>Host: Container stops
```

### Verification Commands

Inside the container shell (after running `./docker_run.sh`), execute:

```bash
# Verify file identification tools
file tasks/hello_world/samples/hello_world

# Expected output: ELF 64-bit LSB executable, ARM aarch64

# Verify binary execution
./tasks/hello_world/samples/hello_world

# Expected output: Hello, World!
```

If both commands produce the expected output, the environment is correctly configured.

**Sources:** [docker_run.sh:4-30](), [README.md:59]()

---

## Task Directory Structure

Each task follows a consistent organizational pattern to facilitate independent exploration.

**Diagram: Task Directory Layout**

```mermaid
graph LR
    TasksDir["tasks/"]
    
    TasksDir --> HelloWorld["hello_world/"]
    TasksDir --> LicenseCheck["license_check/"]
    TasksDir --> Game["game/"]
    TasksDir --> DotDotDot["..."]
    
    HelloWorld --> HWSamples["samples/"]
    HelloWorld --> HWTask["task.md"]
    
    HWSamples --> HWBinary["hello_world (aarch64)"]
    HWSamples --> HWSource["hello_world.c"]
    
    LicenseCheck --> LCSamples["samples/"]
    LicenseCheck --> LCTask["task.md"]
    
    LCSamples --> LCBinary["license_check (aarch64)"]
    LCSamples --> LCBinaryARM["license_check.armv7"]
    LCSamples --> LCSource["license_check.c"]
```

Each task directory contains:
- `samples/`: Binary executables (`.aarch64` default, `.armv7` when provided for Binary Ninja Free compatibility) and sometimes source code
- `task.md`: Step-by-step instructions, hints, and learning objectives

**Sources:** [README.md:52-56]()

---

## Next Steps

After verifying the environment:

1. **Install analysis tools on host**: See [Prerequisites and Tool Installation](#2.1) for Ghidra and Binary Ninja setup details
2. **Understand Docker execution**: See [Running the Docker Environment](#2.2) for container usage patterns
3. **Start with introductory tasks**: See [Introduction: ELF Basics](#4.1) for the first recommended task
4. **Review task progression**: See [Workshop Tasks](#4) for the complete task order and difficulty progression

The recommended starting point is the `hello_world` task ([README.md:59]()), which introduces ELF file analysis and basic usage of Ghidra and Binary Ninja.

**Sources:** [README.md:50-86]()

---

# Page: Prerequisites and Tool Installation

# Prerequisites and Tool Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page details the **host-based reverse engineering tools** required for the workshop. These tools perform static analysis and binary modification tasks and are installed on your host operating system (Windows, Linux, or macOS), not within the Docker container.

For information about the Docker execution environment and container setup, see [Running the Docker Environment](#2.2). For comprehensive details about the Docker infrastructure, see [Docker Infrastructure](#3).

**Sources:** [README.md:40-48]()

---

## Overview: Host vs Container Separation

The workshop employs a **dual-environment architecture** that separates execution from analysis:

```mermaid
graph TB
    subgraph Host["Host System (Windows/Linux/macOS)"]
        Student["Student/Developer"]
        Ghidra["Ghidra<br/>Static Analysis Tool"]
        BinaryNinja["Binary Ninja<br/>Static Analysis Tool"]
        Files["Repository Files<br/>tasks/*/samples/"]
    end
    
    subgraph Container["Docker Container (ARM64 Linux)"]
        Shell["Bash Shell<br/>/work directory"]
        Runtime["Binary Execution<br/>via binfmt"]
        Tools["Container Tools<br/>objdump, binwalk, etc"]
    end
    
    Student -->|"Uses for Analysis"| Ghidra
    Student -->|"Uses for Analysis"| BinaryNinja
    Student -->|"Modifies/Patches"| Files
    
    Ghidra -->|"Analyzes"| Files
    BinaryNinja -->|"Analyzes"| Files
    
    Student -->|"Executes ./docker_run.sh"| Shell
    Files -->|"Mounted at /work"| Shell
    Shell -->|"Runs Binaries"| Runtime
    Shell -->|"Uses"| Tools
    
    Runtime -.->|"Behavior Observed"| Student
    Ghidra -.->|"Exports Patches"| Files
    BinaryNinja -.->|"Exports Patches"| Files
```
**Diagram: Dual-Environment Architecture**

This separation enables:
- **Static analysis** (Ghidra/Binary Ninja) on the host with native GUI performance
- **Dynamic execution** (container) in a consistent ARM64 Linux environment
- **File exchange** via shared volume mount at `/work`
- **Cross-platform support** without requiring host-native ARM toolchains

**Sources:** [README.md:27-39](), [README.md:40-48]()

---

## Ghidra: Recommended Primary Tool

### Installation

**Ghidra** is a free, open-source reverse engineering suite developed by the NSA. Download from the official website:

- **Official Site:** https://ghidra-sre.org
- **Platforms:** Windows, Linux, macOS
- **License:** Apache 2.0 (free for all uses)
- **Requirements:** Java 17+ runtime

### Capabilities

Ghidra provides comprehensive support for all workshop architectures:

| Feature | Support |
|---------|---------|
| **AArch64 (ARM64)** | ✓ Full support |
| **ARMv7 (ARM32/Thumb)** | ✓ Full support |
| **Decompiler** | ✓ Included for all architectures |
| **Binary Patching** | ✓ Via "Patch Instruction" and export |
| **Scripting** | ✓ Python/Java API |
| **String Search** | ✓ Built-in string analysis |
| **Cross-References** | ✓ Full XREFs for functions/data |

### Usage in Workshop Tasks

Ghidra is the **recommended tool** for all tasks because it supports both AArch64 and ARMv7 binaries without restrictions. Tasks utilizing Ghidra include:

- **hello_world**: Introduction to Ghidra UI, disassembly, decompiler ([task.md](#4.1.1))
- **crypto_detection**: Identifying `EVP_*` function calls in AArch64 binaries ([task.md](#4.4.1))
- **fibonacci_obfuscation**: Analyzing obfuscated control flow ([task.md](#4.4.3))
- **license_check**: Basic binary patching ([task.md](#4.2.1))

**Sources:** [README.md:42](), [README.md:47]()

---

## Binary Ninja: Alternative Tool with Architecture Constraints

### Binary Ninja Free Edition

**Binary Ninja Free** is a limited-capability version of the Binary Ninja disassembler:

- **Official Site:** https://binary.ninja/free/
- **Platforms:** Windows, Linux, macOS
- **License:** Proprietary (free for personal use)
- **Architecture Limitation:** **Does NOT support AArch64**

#### Free Edition Capabilities

| Feature | Support |
|---------|---------|
| **AArch64 (ARM64)** | ✗ **NOT supported** |
| **ARMv7 (ARM32/Thumb)** | ✓ Full support |
| **Decompiler** | ✓ Basic HLIL (High-Level IL) |
| **Binary Patching** | ✓ Via "Patch" menu |
| **Linear Disassembly** | ✓ Supported |
| **Graph View** | ✓ Supported |

**Important:** Due to the AArch64 limitation, Binary Ninja Free users must use the **ARMv7 companion binaries** provided in the workshop samples.

### Binary Ninja Licensed Edition

The commercial version removes all architecture restrictions:

| Feature | Support |
|---------|---------|
| **AArch64 (ARM64)** | ✓ Full support |
| **ARMv7 (ARM32/Thumb)** | ✓ Full support |
| **Decompiler** | ✓ Advanced HLIL with optimizations |
| **Advanced Features** | ✓ Taint analysis, type inference, etc. |

**Sources:** [README.md:43](), [README.md:47-48]()

---

## ARMv7 Companion Binaries for Binary Ninja Free

### Naming Convention

To accommodate Binary Ninja Free users, tasks provide **ARMv7 companion binaries** alongside default AArch64 samples. These files follow a consistent naming pattern:

```mermaid
graph LR
    subgraph "Sample Directory Structure"
        TaskDir["tasks/&lt;task_name&gt;/samples/"]
        
        AArch64["&lt;binary&gt;<br/>(AArch64 default)"]
        ARMv7["&lt;binary&gt;.armv7<br/>(ARMv7 companion)"]
        
        TaskDir --> AArch64
        TaskDir --> ARMv7
    end
    
    subgraph "Tool Compatibility"
        Ghidra2["Ghidra"]
        BNFree["Binary Ninja Free"]
        BNLic["Binary Ninja Licensed"]
        
        AArch64 -->|"Analyzed by"| Ghidra2
        AArch64 -->|"Analyzed by"| BNLic
        ARMv7 -->|"Analyzed by"| Ghidra2
        ARMv7 -->|"Analyzed by"| BNFree
        ARMv7 -->|"Analyzed by"| BNLic
    end
```
**Diagram: Binary Naming Convention and Tool Compatibility**

### Example File Paths

The following tasks demonstrate the companion binary pattern:

| Task | AArch64 Binary | ARMv7 Companion |
|------|----------------|-----------------|
| `license_check` | `tasks/license_check/samples/license_check` | `tasks/license_check/samples/license_check.armv7` |
| `game` | `tasks/game/samples/game` | `tasks/game/samples/game.armv7` |
| `keygenning_1` | `tasks/keygenning_1/samples/keygenning` | `tasks/keygenning_1/samples/keygenning.armv7` |
| `crypto_detection` | `tasks/crypto_detection/samples/aes_detect` | `tasks/crypto_detection/samples/aes_detect.armv7` |

**Note:** Both binary variants are **functionally identical** and can be executed in the Docker container via binfmt handlers. Choose based on your analysis tool's capabilities.

**Sources:** [README.md:47-48]()

---

## Architecture Compatibility Reference

### Complete Tool vs Architecture Matrix

```mermaid
graph TB
    subgraph Binaries["Workshop Binary Types"]
        AArch64Bins["AArch64 Binaries<br/>Default architecture<br/>All tasks"]
        ARMv7Bins["ARMv7 Binaries<br/>*.armv7 suffix<br/>Binary Ninja Free compatible"]
    end
    
    subgraph Tools["Reverse Engineering Tools"]
        GhidraNode["Ghidra<br/>Free & Open Source"]
        BNFreeNode["Binary Ninja Free<br/>Limited Version"]
        BNLicNode["Binary Ninja Licensed<br/>Full Version"]
    end
    
    subgraph Execution["Execution Environment"]
        DockerEnv["Docker Container<br/>ARM64 Linux + binfmt"]
    end
    
    GhidraNode -->|"✓ Full Support"| AArch64Bins
    GhidraNode -->|"✓ Full Support"| ARMv7Bins
    
    BNFreeNode -->|"✗ NOT Supported"| AArch64Bins
    BNFreeNode -->|"✓ Full Support"| ARMv7Bins
    
    BNLicNode -->|"✓ Full Support"| AArch64Bins
    BNLicNode -->|"✓ Full Support"| ARMv7Bins
    
    DockerEnv -->|"Executes Both"| AArch64Bins
    DockerEnv -->|"Executes Both"| ARMv7Bins
```
**Diagram: Tool and Architecture Compatibility Matrix**

### Decision Matrix

Use this table to select the appropriate tool and binary combination:

| Your Situation | Recommended Binary | Recommended Tool |
|----------------|-------------------|------------------|
| **Have Ghidra installed** | AArch64 (default) or ARMv7 | Ghidra |
| **Have Binary Ninja Free only** | ARMv7 (`.armv7` files) | Binary Ninja Free |
| **Have Binary Ninja Licensed** | AArch64 (default) or ARMv7 | Binary Ninja Licensed |
| **Want to compare architectures** | Both AArch64 and ARMv7 | Ghidra or Binary Ninja Licensed |

**Sources:** [README.md:47-48]()

---

## Installation Verification Workflow

After installing your chosen tools, verify the setup using the `hello_world` task:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Host as "Host System"
    participant Tool as "Ghidra/Binary Ninja"
    participant Sample as "tasks/hello_world/samples/"
    
    User->>Host: "Clone repository"
    User->>Host: "Install Ghidra or Binary Ninja"
    
    User->>Tool: "Launch application"
    User->>Tool: "Create new project"
    
    alt Using Ghidra
        User->>Sample: "Open hello_world (AArch64)"
        Sample->>Tool: "Load ELF binary"
        Tool->>Tool: "Analyze (AArch64 processor)"
        Tool-->>User: "Show disassembly + decompiler"
    else Using Binary Ninja Free
        User->>Sample: "Open hello_world.armv7 (ARMv7)"
        Sample->>Tool: "Load ELF binary"
        Tool->>Tool: "Analyze (ARMv7 processor)"
        Tool-->>User: "Show disassembly + HLIL"
    end
    
    User->>User: "Verify strings are visible"
    User->>User: "Verify main() decompiles correctly"
    User->>User: "Proceed to task.md instructions"
```
**Diagram: Tool Installation Verification Workflow**

Follow the detailed walkthrough in [Hello World Task](#4.1.1) to confirm your tools are working correctly before attempting other tasks.

**Sources:** [README.md:59](), [tasks/hello_world directory structure]

---

## Tool Feature Comparison for Common Workshop Operations

The following table compares how Ghidra and Binary Ninja handle operations frequently used in workshop tasks:

| Operation | Ghidra | Binary Ninja Free | Binary Ninja Licensed |
|-----------|--------|-------------------|----------------------|
| **Load AArch64 ELF** | Auto-detect processor | Not supported | Auto-detect processor |
| **Load ARMv7 ELF** | Auto-detect processor | Auto-detect processor | Auto-detect processor |
| **View Strings** | Window → Defined Strings | View → Strings | View → Strings |
| **Navigate to Function** | Symbol Tree or `G` hotkey | Functions pane or `G` hotkey | Functions pane or `G` hotkey |
| **Decompile Function** | Right-click → Decompile | Automatic in HLIL view | Automatic in HLIL view |
| **Patch Instruction** | Right-click → Patch Instruction | Right-click → Patch → Assemble | Right-click → Patch → Assemble |
| **Export Patched Binary** | File → Export Program | File → Save As | File → Save As |
| **Search for Bytes** | Search → For Byte Patterns | Search → Binary Text | Search → Binary Text |
| **Cross-References** | Right-click → References to | `X` hotkey | `X` hotkey |

**Sources:** [README.md:42-47]()

---

## Summary

### Required Setup

1. **Choose a tool** based on your budget and architecture needs:
   - **Ghidra** (recommended): Free, supports all architectures
   - **Binary Ninja Free**: Free, ARMv7 only (use `.armv7` binaries)
   - **Binary Ninja Licensed**: Paid, supports all architectures

2. **Install the tool** on your host operating system (Windows/Linux/macOS)

3. **Verify installation** using the `hello_world` task ([Hello World Task](#4.1.1))

4. **Proceed to Docker setup** ([Running the Docker Environment](#2.2)) to enable binary execution

### Key Takeaways

- **Ghidra is recommended** for beginners and users without Binary Ninja licenses
- **ARMv7 companion binaries** (`.armv7` suffix) are provided for Binary Ninja Free compatibility
- **Both tools are required on the host**, not in the container
- **Docker container** (covered in [2.2](#2.2)) handles binary execution, not static analysis

**Sources:** [README.md:18-48]()

---

# Page: Running the Docker Environment

# Running the Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose.yaml](compose.yaml)
- [docker_run.sh](docker_run.sh)

</details>



## Purpose and Scope

This document provides step-by-step instructions for executing the Docker-based ARM64 runtime environment for workshop tasks. It covers the `docker_run.sh` script execution process, accessing the interactive container shell, and verifying the environment setup.

For information about installing host-based analysis tools (Ghidra, Binary Ninja), see [Prerequisites and Tool Installation](#2.1). For detailed technical documentation of the Docker infrastructure components and their implementation, see [Docker Infrastructure](#3).

## Quick Start

After cloning the repository and installing host-based tools, execute the Docker environment with a single command:

```bash
./docker_run.sh
```

This script handles all setup automatically and drops you into an interactive ARM64 bash shell with all tools pre-configured.

**Sources:** [docker_run.sh:1-30]()

## Execution Flow Overview

The following diagram illustrates the complete execution sequence when running `docker_run.sh`:

### docker_run.sh Execution Pipeline

```mermaid
flowchart TD
    Start["User executes ./docker_run.sh"]
    
    BinfmtCheck{"Check /proc/sys/fs/binfmt_misc/qemu-aarch64"}
    BinfmtInstall["docker run --privileged tonistiigi/binfmt --install all"]
    BinfmtSkip["Skip: binfmt already present"]
    
    BuildxSetup["docker buildx create/use multi"]
    BuildxBootstrap["docker buildx inspect --bootstrap"]
    
    HashCalc["Calculate DOCKERFILE_SHA = sha256sum Dockerfile"]
    HashTag["Set HASH_TAG = kali-re-tools:arm64-{SHA}"]
    
    ImageCheck{"docker image inspect HASH_TAG"}
    ImageBuild["docker buildx build --platform linux/arm64 -t HASH_TAG --load ."]
    ImageSkip["Skip: cached image found"]
    
    TagAlias["docker tag HASH_TAG kali-re-tools:arm64"]
    ComposeRun["docker compose run --rm kali"]
    
    Shell["Interactive bash shell at /work"]
    
    Start --> BinfmtCheck
    BinfmtCheck -->|"Not found"| BinfmtInstall
    BinfmtCheck -->|"Exists"| BinfmtSkip
    BinfmtInstall --> BuildxSetup
    BinfmtSkip --> BuildxSetup
    
    BuildxSetup --> BuildxBootstrap
    BuildxBootstrap --> HashCalc
    HashCalc --> HashTag
    HashTag --> ImageCheck
    
    ImageCheck -->|"Missing"| ImageBuild
    ImageCheck -->|"Found"| ImageSkip
    
    ImageBuild --> TagAlias
    ImageSkip --> TagAlias
    
    TagAlias --> ComposeRun
    ComposeRun --> Shell
```

**Sources:** [docker_run.sh:1-30]()

## Step-by-Step Execution Process

### Step 1: QEMU binfmt Handler Installation

The script first ensures the host system can execute ARM64 binaries via QEMU emulation:

| Check | File Path | Condition | Action |
|-------|-----------|-----------|--------|
| binfmt handler exists | `/proc/sys/fs/binfmt_misc/qemu-aarch64` | File not found | Install QEMU handlers |
| binfmt handler exists | `/proc/sys/fs/binfmt_misc/qemu-aarch64` | File exists | Skip installation (idempotent) |

When installation is required, the script executes:

```bash
docker run --rm --privileged tonistiigi/binfmt --install all
```

This operation requires privileged Docker access and registers kernel-level binary format handlers for multiple architectures.

**Note:** On native ARM64 hosts (e.g., Apple Silicon), this step still executes but has minimal overhead since binaries run natively without emulation.

**Sources:** [docker_run.sh:4-8]()

### Step 2: Docker Buildx Configuration

The script establishes a multi-architecture build environment:

```mermaid
graph LR
    CreateBuilder["docker buildx create --use --name multi"]
    UseBuilder["docker buildx use multi"]
    Bootstrap["docker buildx inspect --bootstrap"]
    
    CreateBuilder -->|"If builder doesn't exist"| Bootstrap
    UseBuilder -->|"If builder exists"| Bootstrap
```

These commands are idempotent - they succeed whether the `multi` builder already exists or needs to be created.

**Sources:** [docker_run.sh:10-12]()

### Step 3: Image Caching via Content Hashing

The script implements intelligent caching based on `Dockerfile` content:

| Variable | Calculation | Purpose |
|----------|-------------|---------|
| `DOCKERFILE_SHA` | `sha256sum Dockerfile \| awk '{print $1}'` | Detect Dockerfile changes |
| `IMAGE_TAG` | `kali-re-tools:arm64` | Base image identifier |
| `HASH_TAG` | `${IMAGE_TAG}-${DOCKERFILE_SHA}` | Content-addressed image tag |

The hashing mechanism works as follows:

```mermaid
graph TD
    CalcHash["Calculate sha256sum of Dockerfile"]
    CreateTag["HASH_TAG = kali-re-tools:arm64-{hash}"]
    Inspect["docker image inspect HASH_TAG"]
    
    Found["Image found: Reuse cached image"]
    NotFound["Image missing: Trigger build"]
    Build["docker buildx build --platform linux/arm64 -t HASH_TAG --load ."]
    
    Tag["docker tag HASH_TAG kali-re-tools:arm64"]
    
    CalcHash --> CreateTag
    CreateTag --> Inspect
    Inspect -->|"Success"| Found
    Inspect -->|"Failure"| NotFound
    NotFound --> Build
    Build --> Tag
    Found --> Tag
```

This approach ensures:
- Builds only occur when `Dockerfile` changes
- Multiple Dockerfile versions can coexist locally
- The `compose.yaml` reference remains stable

**Sources:** [docker_run.sh:14-27]()

### Step 4: Container Launch

Finally, the script launches the interactive container using Docker Compose:

```bash
docker compose run --rm kali
```

The `compose.yaml` service definition specifies:

| Property | Value | Effect |
|----------|-------|--------|
| `platform` | `linux/arm64` | Force ARM64 architecture |
| `working_dir` | `/work` | Set initial directory |
| `volumes` | `./ → /work` | Bind-mount repository root |
| `stdin_open` | `true` | Enable interactive input |
| `tty` | `true` | Allocate pseudo-TTY |
| `entrypoint` | `/bin/bash` | Launch bash shell |

**Sources:** [docker_run.sh:29-30](), [compose.yaml:1-11]()

## Container Environment Structure

When the container launches, the following directory mapping is active:

### Volume Mount Architecture

```mermaid
graph LR
    subgraph "Host Filesystem"
        RepoRoot["Repository Root ./"]
        Tasks["./tasks/"]
        Scripts["./docker_run.sh, Dockerfile"]
    end
    
    subgraph "Container Filesystem /work"
        WorkDir["/work (working_dir)"]
        WorkTasks["/work/tasks/"]
        WorkScripts["/work/docker_run.sh, Dockerfile"]
    end
    
    RepoRoot -.->|"Bind Mount"| WorkDir
    Tasks -.->|"Mirrored"| WorkTasks
    Scripts -.->|"Mirrored"| WorkScripts
```

Any files created or modified within `/work` in the container persist on the host filesystem. This enables the workflow:

1. Analyze binaries using host-based tools (Ghidra/Binary Ninja)
2. Execute/test binaries in the container
3. Create patches/keygens in the container
4. Analyze results using host-based tools

**Sources:** [compose.yaml:6-8]()

## Accessing the Interactive Shell

Upon successful execution, you will see output similar to:

```
[binfmt] installing qemu handlers on host.
[build] building kali-re-tools:arm64-a3f8e9b2c1d4...
```

or (if cached):

```
[build] up to date (kali-re-tools:arm64-a3f8e9b2c1d4...)
```

followed by the container prompt:

```
root@<container-id>:/work#
```

You are now in an ARM64 environment with access to all workshop files and tools.

**Sources:** [docker_run.sh:6](), [docker_run.sh:20](), [docker_run.sh:23]()

## Verifying the Environment

After accessing the shell, verify the environment configuration:

### Architecture Verification

```bash
uname -m
```

**Expected output:** `aarch64`

### Tool Availability Check

| Tool | Verification Command | Expected Presence |
|------|---------------------|-------------------|
| `objdump` | `which objdump` | `/usr/bin/objdump` |
| `readelf` | `which readelf` | `/usr/bin/readelf` |
| `binwalk` | `which binwalk` | `/usr/bin/binwalk` |
| `file` | `which file` | `/usr/bin/file` |
| `strings` | `which strings` | `/usr/bin/strings` |
| `arm-linux-gnueabihf-gcc` | `which arm-linux-gnueabihf-gcc` | `/usr/bin/arm-linux-gnueabihf-gcc` |

### Binary Execution Test

Navigate to a task directory and execute a sample binary:

```bash
cd tasks/hello_world
./hello_world
```

**Expected output:** The program should execute successfully, indicating proper binfmt configuration.

**Sources:** N/A (verification procedures)

## Common Workflows

### Typical Analysis Session

```mermaid
sequenceDiagram
    participant User
    participant Host as "Host Machine"
    participant Container as "Container Shell"
    participant HostTool as "Ghidra/Binary Ninja"
    
    User->>Host: ./docker_run.sh
    Host->>Container: Launch interactive shell
    
    Container->>User: Prompt at /work
    
    User->>Container: cd tasks/license_check
    User->>Container: ./license_check
    Container->>User: Display runtime behavior
    
    User->>HostTool: Open ./tasks/license_check/license_check
    HostTool->>User: Show disassembly/decompilation
    
    User->>HostTool: Identify validation function
    User->>HostTool: Export patched binary
    
    User->>Container: ./license_check_patched
    Container->>User: Verify bypass success
    
    User->>Container: exit
    Container->>Host: Container removed (--rm flag)
```

**Sources:** [compose.yaml:10-11](), [docker_run.sh:30]()

### Exiting the Container

To exit the container shell:

```bash
exit
```

The `--rm` flag in the `docker compose run` command ensures the container is automatically removed upon exit, preventing container accumulation.

**Sources:** [docker_run.sh:30]()

### Re-entering After Exit

Simply re-run the script:

```bash
./docker_run.sh
```

Since the image is cached (assuming no `Dockerfile` changes), the launch is nearly instantaneous.

**Sources:** [docker_run.sh:1-30]()

## Troubleshooting

### Issue: "permission denied" when executing docker_run.sh

**Cause:** Script lacks execute permissions.

**Solution:**
```bash
chmod +x docker_run.sh
./docker_run.sh
```

### Issue: "Cannot connect to the Docker daemon"

**Cause:** Docker daemon not running or user lacks Docker permissions.

**Solution:**
- Verify Docker is running: `docker ps`
- On Linux, add user to `docker` group: `sudo usermod -aG docker $USER`
- Log out and back in for group changes to take effect

### Issue: binfmt installation fails on Linux

**Cause:** Insufficient privileges for `/proc/sys/fs/binfmt_misc` modification.

**Solution:** Run `docker_run.sh` with sufficient Docker daemon access. The script uses `docker run --privileged`, which requires appropriate Docker configuration.

**Sources:** [docker_run.sh:7]()

### Issue: Build process extremely slow on x86_64 hosts

**Cause:** QEMU emulation overhead during ARM64 package installation.

**Expected behavior:** Initial build on x86_64 may take 10-30 minutes depending on system performance. Subsequent runs use the cached image and launch in seconds.

**Optimization:** Consider running on native ARM64 hardware (Apple Silicon, ARM servers) for faster build times.

### Issue: Image build always triggers despite no Dockerfile changes

**Cause:** Docker daemon pruned the hash-tagged image.

**Solution:** Normal behavior - the build will execute once and cache again. To prevent future pruning, avoid aggressive `docker image prune` commands.

**Sources:** [docker_run.sh:19-24]()

## Platform-Specific Considerations

### x86_64 (Intel/AMD) Hosts

- All ARM64 binaries execute via QEMU user-mode emulation
- Performance penalty (typically 2-10x slower than native)
- Sufficient for workshop tasks (most binaries complete in milliseconds)

### ARM64 (Apple Silicon, ARM Servers) Hosts

- Binaries execute natively without emulation
- Near-zero performance overhead
- binfmt installation still occurs but has minimal impact

### Windows with Docker Desktop

- Works via WSL2 backend
- Ensure WSL2 has sufficient disk space for image storage
- `docker_run.sh` must be executed from WSL2 shell, not PowerShell

### macOS with Docker Desktop

- Works on both Intel and Apple Silicon
- On Intel Macs, expect QEMU emulation overhead
- On Apple Silicon, benefits from native ARM64 execution

**Sources:** [compose.yaml:3](), [docker_run.sh:4-8]()

## Script Output Reference

### Normal Execution (Cached Image)

```
[build] up to date (kali-re-tools:arm64-a3f8e9b2c1d4...)
root@abc123:/work#
```

### First-Time Execution or After Dockerfile Changes

```
[binfmt] installing qemu handlers on host.
[build] building kali-re-tools:arm64-a3f8e9b2c1d4...
[+] Building 456.7s (12/12) FINISHED
...
root@abc123:/work#
```

### Buildx Already Configured

```
[build] up to date (kali-re-tools:arm64-a3f8e9b2c1d4...)
root@abc123:/work#
```

**Sources:** [docker_run.sh:6](), [docker_run.sh:20](), [docker_run.sh:23]()

## Next Steps

Once inside the container shell, you can:

- Navigate to task directories: `cd tasks/hello_world`
- Execute ARM binaries directly: `./hello_world`
- Use analysis tools: `objdump -d binary`, `readelf -h binary`, `strings binary`
- Cross-compile code: `arm-linux-gnueabihf-gcc -o program program.c`

For task-specific guidance, see [Workshop Tasks](#4). For detailed information about the tools and libraries available in the container, see [Kali Image Contents (Dockerfile)](#3.3).

**Sources:** [compose.yaml:6]()

---

# Page: Docker Infrastructure

# Docker Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [compose.yaml](compose.yaml)
- [docker_run.sh](docker_run.sh)

</details>



## Purpose and Scope

This page provides detailed technical documentation of the multi-architecture Docker setup that enables the workshop's ARM binary execution environment. The infrastructure consists of three primary components: the build orchestration script (`docker_run.sh`), the service definition (`compose.yaml`), and the container image specification (`Dockerfile`). This system ensures students can execute AArch64 and ARMv7 binaries regardless of their host machine architecture.

For step-by-step usage instructions, see [Running the Docker Environment](#2.2). For information about the tools used for static analysis (which run on the host, not in the container), see [Prerequisites and Tool Installation](#2.1).

## Overview

The Docker infrastructure solves a critical challenge: enabling reverse engineering students to execute ARM binaries on x86_64 host machines. Without this infrastructure, students would need physical ARM hardware or manually configure QEMU emulation. The system provides:

- **Cross-architecture execution**: ARM64/ARMv7 binary execution on x86_64 hosts via QEMU binfmt
- **Consistent tooling**: Kali Linux environment with reverse engineering tools
- **Efficient rebuilds**: SHA256-based image caching to avoid unnecessary rebuilds
- **Seamless file access**: Bidirectional volume mounting between host and container

The infrastructure operates transparently—students run a single script (`docker_run.sh`) which handles all setup, caching, and execution.

Sources: [docker_run.sh:1-30](), [compose.yaml:1-11](), [Dockerfile:1-40]()

## Component Architecture

The Docker infrastructure consists of three files that work together to create the runtime environment:

### Component Relationships

```mermaid
graph TB
    subgraph "Host System"
        USER["Student"]
        REPO["Repository Files<br/>(./*)"]
        BINFMT["/proc/sys/fs/binfmt_misc/<br/>qemu-aarch64"]
    end
    
    subgraph "Orchestration Layer"
        SCRIPT["docker_run.sh"]
        BUILDX["Docker Buildx<br/>builder: multi"]
    end
    
    subgraph "Service Definition"
        COMPOSE["compose.yaml"]
        SERVICE["service: kali"]
        PLATFORM["platform: linux/arm64"]
        VOLUMES["volumes:<br/>./:/work"]
    end
    
    subgraph "Image Definition"
        DOCKERFILE["Dockerfile"]
        BASE["FROM kalilinux/kali-rolling"]
        PACKAGES["APT packages:<br/>binutils, binwalk, gcc-arm-*"]
        ARMHF["armhf architecture:<br/>dpkg --add-architecture"]
    end
    
    subgraph "Runtime"
        IMAGE["kali-re-tools:arm64"]
        HASH_IMAGE["kali-re-tools:arm64-<br/>${DOCKERFILE_SHA}"]
        CONTAINER["Container Instance<br/>working_dir: /work"]
    end
    
    USER -->|"./docker_run.sh"| SCRIPT
    SCRIPT -->|"check"| BINFMT
    SCRIPT -->|"docker run tonistiigi/binfmt"| BINFMT
    SCRIPT -->|"buildx create --name multi"| BUILDX
    SCRIPT -->|"sha256sum Dockerfile"| DOCKERFILE
    SCRIPT -->|"buildx build"| DOCKERFILE
    SCRIPT -->|"docker tag"| IMAGE
    SCRIPT -->|"docker compose run"| COMPOSE
    
    COMPOSE -->|"references"| SERVICE
    SERVICE -->|"specifies"| PLATFORM
    SERVICE -->|"mounts"| VOLUMES
    SERVICE -->|"uses image"| IMAGE
    
    DOCKERFILE -->|"defines base"| BASE
    DOCKERFILE -->|"installs"| PACKAGES
    DOCKERFILE -->|"configures"| ARMHF
    
    BUILDX -->|"builds to"| HASH_IMAGE
    HASH_IMAGE -->|"tagged as"| IMAGE
    IMAGE -->|"instantiated as"| CONTAINER
    
    VOLUMES -->|"mounts"| REPO
    CONTAINER -->|"accesses"| REPO
```

Sources: [docker_run.sh:1-30](), [compose.yaml:1-11](), [Dockerfile:1-40]()

### File Responsibilities

| File | Primary Responsibility | Key Operations |
|------|------------------------|----------------|
| `docker_run.sh` | Build orchestration and execution | binfmt installation, buildx setup, image caching, compose invocation |
| `compose.yaml` | Service configuration | Platform specification, volume mounting, entrypoint definition |
| `Dockerfile` | Image contents | Package installation, cross-compilation setup, multi-architecture support |

Sources: [docker_run.sh:1-30](), [compose.yaml:1-11](), [Dockerfile:1-40]()

## Multi-Architecture Execution Strategy

The infrastructure enables ARM binary execution on x86_64 hosts through QEMU user-mode emulation registered via the Linux kernel's binfmt_misc mechanism.

### binfmt_misc Registration Flow

```mermaid
sequenceDiagram
    participant Script as docker_run.sh
    participant Host as Host Kernel
    participant Binfmt as /proc/sys/fs/binfmt_misc/
    participant Docker as Docker Engine
    participant Installer as tonistiigi/binfmt
    
    Script->>Binfmt: Check qemu-aarch64 existence
    Binfmt-->>Script: File exists or not
    
    alt binfmt not registered
        Script->>Docker: docker run --rm --privileged<br/>tonistiigi/binfmt --install all
        Docker->>Installer: Execute binfmt installer
        Installer->>Host: Register QEMU handlers
        Host->>Binfmt: Create /qemu-aarch64<br/>/qemu-arm entries
    end
    
    Note over Script,Binfmt: Host can now execute<br/>ARM binaries transparently
```

Sources: [docker_run.sh:5-8]()

### Architecture Support Matrix

The infrastructure provides two levels of ARM support:

| Architecture | Binary Extension | Execution Method | binfmt Entry | Primary Use Case |
|--------------|------------------|------------------|--------------|------------------|
| AArch64 (ARM64) | `*.aarch64` | Native on ARM64 hosts, QEMU on x86_64 | `/proc/sys/fs/binfmt_misc/qemu-aarch64` | Default task binaries, Ghidra/Binary Ninja (full) |
| ARMv7 (32-bit) | `*.armv7` | QEMU on all hosts | `/proc/sys/fs/binfmt_misc/qemu-arm` | Binary Ninja Free compatibility |

The container platform is always `linux/arm64` ([compose.yaml:3]()), ensuring AArch64 execution. ARMv7 binaries execute via the `armhf` libraries installed in the image ([Dockerfile:28-36]()).

Sources: [compose.yaml:3](), [Dockerfile:28-36](), [docker_run.sh:5-8]()

## Build and Execution Workflow

The `docker_run.sh` script orchestrates a multi-step process that handles setup, caching, and execution:

### Execution Flow with Code Entities

```mermaid
flowchart TD
    START["./docker_run.sh invoked"]
    
    CHECK_BINFMT{"Check<br/>/proc/sys/fs/binfmt_misc/<br/>qemu-aarch64"}
    INSTALL_BINFMT["docker run --privileged<br/>tonistiigi/binfmt --install all"]
    
    BUILDX_CREATE["docker buildx create<br/>--use --name multi"]
    BUILDX_USE["docker buildx use multi"]
    BUILDX_INSPECT["docker buildx inspect<br/>--bootstrap"]
    
    CALC_HASH["DOCKERFILE_SHA=<br/>sha256sum Dockerfile | awk '{print $1}'"]
    SET_TAGS["IMAGE_TAG=kali-re-tools:arm64<br/>HASH_TAG=${IMAGE_TAG}-${DOCKERFILE_SHA}"]
    
    CHECK_IMAGE{"docker image inspect<br/>$HASH_TAG"}
    
    BUILD["docker buildx build<br/>--platform linux/arm64<br/>-t $HASH_TAG --load ."]
    
    TAG["docker tag $HASH_TAG $IMAGE_TAG"]
    COMPOSE["docker compose run --rm kali"]
    
    SHELL["Interactive bash shell<br/>in /work directory"]
    
    START --> CHECK_BINFMT
    CHECK_BINFMT -->|"not found"| INSTALL_BINFMT
    CHECK_BINFMT -->|"exists"| BUILDX_CREATE
    INSTALL_BINFMT --> BUILDX_CREATE
    
    BUILDX_CREATE --> BUILDX_USE
    BUILDX_USE --> BUILDX_INSPECT
    
    BUILDX_INSPECT --> CALC_HASH
    CALC_HASH --> SET_TAGS
    SET_TAGS --> CHECK_IMAGE
    
    CHECK_IMAGE -->|"missing"| BUILD
    CHECK_IMAGE -->|"exists"| TAG
    BUILD --> TAG
    
    TAG --> COMPOSE
    COMPOSE --> SHELL
```

Sources: [docker_run.sh:1-30]()

### Key Variables and Commands

The script uses several critical variables for image management:

| Variable | Definition | Purpose |
|----------|------------|---------|
| `IMAGE_TAG` | `kali-re-tools:arm64` | Stable image name for compose.yaml reference |
| `DOCKERFILE_SHA` | `sha256sum Dockerfile \| awk '{print $1}'` | Content-based hash for cache invalidation |
| `HASH_TAG` | `${IMAGE_TAG}-${DOCKERFILE_SHA}` | Unique tag for cached images |

The caching strategy works as follows:

1. **Hash calculation**: [docker_run.sh:15]() computes `DOCKERFILE_SHA` from Dockerfile contents
2. **Cache check**: [docker_run.sh:19]() uses `docker image inspect "$HASH_TAG"` to verify cache validity
3. **Conditional build**: [docker_run.sh:19-24]() only builds if hash-tagged image is missing
4. **Tag aliasing**: [docker_run.sh:27]() creates stable `kali-re-tools:arm64` alias for compose.yaml

This approach ensures rebuilds only occur when the Dockerfile actually changes, avoiding expensive multi-architecture builds on every invocation.

Sources: [docker_run.sh:14-27]()

## Container Service Configuration

The `compose.yaml` file defines the `kali` service that students interact with:

### Service Configuration Details

```mermaid
graph LR
    subgraph "compose.yaml"
        SERVICE["services:<br/>  kali:"]
        
        PLATFORM["platform:<br/>linux/arm64"]
        BUILD["build: ."]
        IMAGE_REF["image:<br/>kali-re-tools:arm64"]
        WORKDIR["working_dir:<br/>/work"]
        VOLUME["volumes:<br/>- ./:/work"]
        STDIN["stdin_open: true"]
        TTY["tty: true"]
        ENTRY["entrypoint:<br/>[/bin/bash]"]
    end
    
    subgraph "Runtime Behavior"
        ARM_EXEC["ARM64 container<br/>execution"]
        HOST_MOUNT["Host repository<br/>mounted at /work"]
        INTERACTIVE["Interactive bash<br/>session"]
    end
    
    SERVICE --> PLATFORM
    SERVICE --> BUILD
    SERVICE --> IMAGE_REF
    SERVICE --> WORKDIR
    SERVICE --> VOLUME
    SERVICE --> STDIN
    SERVICE --> TTY
    SERVICE --> ENTRY
    
    PLATFORM --> ARM_EXEC
    VOLUME --> HOST_MOUNT
    STDIN --> INTERACTIVE
    TTY --> INTERACTIVE
    ENTRY --> INTERACTIVE
```

Sources: [compose.yaml:1-11]()

### Configuration Properties

| Property | Value | Effect |
|----------|-------|--------|
| `platform` | `"linux/arm64"` | Forces ARM64 architecture regardless of host |
| `image` | `kali-re-tools:arm64` | References image created by docker_run.sh |
| `working_dir` | `/work` | Sets initial directory to repository root |
| `volumes` | `./:/work` | Mounts host repository into container |
| `stdin_open` | `true` | Enables interactive input |
| `tty` | `true` | Allocates pseudo-TTY for terminal interaction |
| `entrypoint` | `["/bin/bash"]` | Launches interactive bash shell |

The volume mount (`./:/work`) enables bidirectional file access—students can create, modify, and execute files in the container, and changes persist on the host filesystem. This allows external tools (Ghidra, Binary Ninja) running on the host to analyze binaries that execute in the container.

Sources: [compose.yaml:1-11]()

## Image Contents and Tooling

The `Dockerfile` defines a Kali Linux-based image with reverse engineering tools and ARM cross-compilation support:

### Package Installation Strategy

```mermaid
graph TD
    BASE["FROM kalilinux/kali-rolling:latest"]
    
    subgraph "Native ARM64 Packages"
        TOOLCHAIN["Development Toolchain:<br/>build-essential, gcc"]
        LIBS["Development Libraries:<br/>libssl-dev, zlib1g-dev,<br/>libzstd-dev"]
        BINTOOLS["Binary Analysis:<br/>binutils, binwalk,<br/>strace, ltrace, patchelf"]
        CROSS["ARM Cross-Compiler:<br/>gcc-arm-linux-gnueabihf<br/>binutils-arm-linux-gnueabihf"]
        UTILS["Utilities:<br/>git, vim, ipython3,<br/>unzip, pkg-config"]
        SECURITY["Security Tools:<br/>john, wordlists"]
    end
    
    subgraph "ARMv7 (armhf) Support"
        ADD_ARCH["dpkg --add-architecture armhf"]
        ARMHF_LIBS["ARMv7 Libraries:<br/>libssl-dev:armhf<br/>zlib1g-dev:armhf<br/>libzstd-dev:armhf<br/>libc6:armhf<br/>libgcc-s1:armhf<br/>libstdc++6:armhf"]
    end
    
    BASE --> TOOLCHAIN
    BASE --> LIBS
    BASE --> BINTOOLS
    BASE --> CROSS
    BASE --> UTILS
    BASE --> SECURITY
    
    BASE --> ADD_ARCH
    ADD_ARCH --> ARMHF_LIBS
```

Sources: [Dockerfile:1-40]()

### Installed Tool Categories

The Dockerfile installs packages in two phases:

**Phase 1: Native ARM64 packages** ([Dockerfile:5-26]()):

| Category | Packages | Purpose |
|----------|----------|---------|
| Build Tools | `build-essential`, `gcc`, `pkg-config` | Compiling C code for AArch64 |
| Development Libraries | `libssl-dev`, `zlib1g-dev`, `libzstd-dev` | Crypto and compression support |
| Binary Analysis | `binutils`, `strace`, `ltrace`, `patchelf` | Binary inspection and modification |
| ARM Cross-Compilation | `gcc-arm-linux-gnueabihf`, `binutils-arm-linux-gnueabihf` | Building ARMv7 binaries |
| Firmware Tools | `binwalk` | Extracting firmware images |
| Security Tools | `john`, `wordlists` | Password cracking |
| Utilities | `git`, `vim`, `ipython3`, `unzip` | General development |

**Phase 2: ARMv7 (armhf) libraries** ([Dockerfile:28-36]()):

The second phase adds `armhf` architecture support via `dpkg --add-architecture armhf`, then installs ARMv7 versions of critical libraries. This enables execution of 32-bit ARM binaries within the ARM64 container:

- `libc6:armhf`, `libgcc-s1:armhf`, `libstdc++6:armhf` - Core runtime libraries
- `libssl-dev:armhf`, `zlib1g-dev:armhf`, `libzstd-dev:armhf` - Crypto and compression

The dual-architecture setup allows students to execute both AArch64 (64-bit) and ARMv7 (32-bit) binaries in the same container.

Sources: [Dockerfile:5-36]()

## Integration with Workshop Workflow

The Docker infrastructure integrates with the broader workshop ecosystem:

```mermaid
graph TB
    subgraph "Student Workflow"
        STUDENT["Student"]
        STATIC["Static Analysis<br/>(Ghidra/Binary Ninja)<br/>on Host"]
        DYNAMIC["Dynamic Analysis<br/>(execute binaries)<br/>in Container"]
        PATCH["Binary Patching<br/>(export from tool)"]
        VERIFY["Verification<br/>(test in container)"]
    end
    
    subgraph "Docker Infrastructure"
        SCRIPT["docker_run.sh<br/>orchestration"]
        CONTAINER["Container<br/>working_dir: /work"]
        VOLUME["Volume Mount<br/>./:/work"]
    end
    
    subgraph "Host Filesystem"
        TASKS["tasks/*/samples/<br/>binary files"]
    end
    
    STUDENT -->|"1. Run"| SCRIPT
    SCRIPT -->|"starts"| CONTAINER
    CONTAINER -->|"mounts"| VOLUME
    VOLUME -->|"provides access to"| TASKS
    
    STUDENT -->|"2. Load binary"| STATIC
    STATIC -->|"reads from"| TASKS
    STATIC -->|"3. Patch"| PATCH
    PATCH -->|"writes to"| TASKS
    
    STUDENT -->|"4. Execute binary"| CONTAINER
    CONTAINER -->|"runs"| TASKS
    TASKS -->|"results"| VERIFY
    VERIFY -->|"informs"| STUDENT
```

Sources: [compose.yaml:7-8](), [docker_run.sh:30]()

The volume mount ([compose.yaml:7-8]()) creates a seamless bridge between host-based static analysis tools and container-based execution. Students can:

1. Analyze binaries in Ghidra/Binary Ninja on the host
2. Modify and export patched binaries to the repository
3. Execute binaries in the container (via `/work` directory)
4. Observe runtime behavior to verify patches

This separation of concerns allows the workshop to support diverse host architectures while maintaining consistent ARM binary execution.

Sources: [compose.yaml:7-8](), [docker_run.sh:30]()

## Related Documentation

For detailed information about specific components:

- **[Build Orchestration (docker_run.sh)](#3.1)**: In-depth analysis of binfmt setup, buildx configuration, and caching logic
- **[Container Service Definition (compose.yaml)](#3.2)**: Complete service configuration reference
- **[Kali Image Contents (Dockerfile)](#3.3)**: Comprehensive package listing and multi-architecture setup

For usage instructions and getting started:

- **[Running the Docker Environment](#2.2)**: Step-by-step guide for students
- **[Prerequisites and Tool Installation](#2.1)**: Host-based tool setup (Ghidra, Binary Ninja)

Sources: [docker_run.sh:1-30](), [compose.yaml:1-11](), [Dockerfile:1-40]()

---

# Page: Build Orchestration (docker_run.sh)

# Build Orchestration (docker_run.sh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker_run.sh](docker_run.sh)

</details>



## Purpose and Scope

This page documents the `docker_run.sh` script, which serves as the primary entry point for the workshop environment. The script orchestrates four critical setup operations: QEMU binfmt handler installation for ARM emulation, Docker buildx builder configuration for multi-platform image builds, content-addressable image caching to avoid unnecessary rebuilds, and container launch via Docker Compose. 

For details about the service definition that this script ultimately invokes, see [Container Service Definition (compose.yaml)](#3.2). For information about the image contents being built, see [Kali Image Contents (Dockerfile)](#3.3).

**Sources:** [docker_run.sh:1-30]()

---

## Script Execution Overview

The `docker_run.sh` script executes as a linear sequence with conditional branches. It is designed to be idempotent, allowing repeated executions without performing redundant work.

```mermaid
flowchart TD
    Start["#!/usr/bin/env bash<br/>set -euo pipefail"] --> CheckBinfmt["Check /proc/sys/fs/binfmt_misc/<br/>qemu-aarch64 exists"]
    
    CheckBinfmt -->|"File missing"| InstallBinfmt["docker run --privileged<br/>tonistiigi/binfmt --install all"]
    CheckBinfmt -->|"File exists"| SkipBinfmt["Skip binfmt installation<br/>(already configured)"]
    
    InstallBinfmt --> CreateBuildx["docker buildx create --use<br/>--name multi"]
    SkipBinfmt --> CreateBuildx
    
    CreateBuildx --> UseBuildx["docker buildx use multi<br/>(fallback if create fails)"]
    UseBuildx --> Bootstrap["docker buildx inspect<br/>--bootstrap"]
    
    Bootstrap --> CalcHash["DOCKERFILE_SHA=<br/>sha256sum Dockerfile"]
    CalcHash --> DefineVars["IMAGE_TAG=kali-re-tools:arm64<br/>HASH_TAG=IMAGE_TAG-DOCKERFILE_SHA"]
    
    DefineVars --> InspectImage["docker image inspect<br/>HASH_TAG"]
    
    InspectImage -->|"Image missing"| BuildImage["docker buildx build<br/>--platform linux/arm64<br/>-t HASH_TAG --load ."]
    InspectImage -->|"Image exists"| SkipBuild["Skip build<br/>(using cached image)"]
    
    BuildImage --> TagImage["docker tag<br/>HASH_TAG IMAGE_TAG"]
    SkipBuild --> TagImage
    
    TagImage --> RunCompose["docker compose run<br/>--rm kali"]
    RunCompose --> End["Container shell started"]
    
    style Start fill:#f9f9f9
    style End fill:#f9f9f9
    style InstallBinfmt fill:#e1f5ff
    style BuildImage fill:#e1f5ff
    style SkipBinfmt fill:#fff3e0
    style SkipBuild fill:#fff3e0
```

**Execution Flow Phases:**
| Phase | Lines | Conditional | Purpose |
|-------|-------|-------------|---------|
| Binfmt Check | 5-8 | Yes | Verify QEMU ARM64 emulation support |
| Buildx Setup | 10-12 | No | Ensure multi-platform builder exists |
| Hash Calculation | 14-16 | No | Compute Dockerfile content hash |
| Image Inspection | 18-24 | Yes | Build only if hash-tagged image missing |
| Stable Tagging | 26-27 | No | Create `kali-re-tools:arm64` alias |
| Compose Execution | 29-30 | No | Launch interactive container |

**Sources:** [docker_run.sh:1-30]()

---

## Binfmt Handler Setup

The script begins by checking for the presence of `/proc/sys/fs/binfmt_misc/qemu-aarch64`, which indicates that the host kernel can execute ARM64 binaries via QEMU user-mode emulation. This is essential for running ARM64 binaries on x86_64 host systems.

```mermaid
graph TB
    subgraph "Host Kernel State"
        BinfmtDir["/proc/sys/fs/binfmt_misc/"]
        QemuFile["qemu-aarch64<br/>(registered handler)"]
    end
    
    subgraph "docker_run.sh:5-8"
        TestCondition["[[ ! -e /proc/sys/fs/binfmt_misc/<br/>qemu-aarch64 ]]"]
        EchoMsg["echo '[binfmt] installing<br/>qemu handlers on host.'"]
        DockerRun["docker run --rm --privileged<br/>tonistiigi/binfmt --install all"]
    end
    
    TestCondition -->|"True (missing)"| EchoMsg
    EchoMsg --> DockerRun
    DockerRun -->|"Registers handlers"| QemuFile
    
    TestCondition -->|"False (exists)"| Skip["Skip installation<br/>(idempotent)"]
    
    BinfmtDir -->|"Contains"| QemuFile
```

### Implementation Details

- **File Path Test:** [docker_run.sh:5]() uses Bash's `[[ ! -e ]]` operator to test for file non-existence
- **Privileged Execution:** [docker_run.sh:7]() requires `--privileged` flag to modify kernel binfmt_misc configuration
- **Handler Image:** Uses `tonistiigi/binfmt` maintained by Tonis Tiigi (Docker/BuildKit maintainer)
- **Registration Scope:** `--install all` registers handlers for all supported architectures, not just ARM64

The binfmt_misc subsystem allows the kernel to automatically invoke QEMU user-mode emulation when attempting to execute ARM64 binaries. This is transparent to Docker containers and enables the workshop to run identically on both x86_64 and native ARM64 hosts.

**Sources:** [docker_run.sh:4-8]()

---

## Buildx Multi-Architecture Configuration

Docker buildx is Docker's CLI plugin for extended build capabilities, including multi-platform image builds. The script ensures a builder named `multi` exists and is active.

```mermaid
sequenceDiagram
    participant Script as docker_run.sh:10-12
    participant BuildxCLI as docker buildx
    participant BuilderState as Builder 'multi'
    
    Script->>BuildxCLI: docker buildx create<br/>--use --name multi
    
    alt Builder creation succeeds
        BuildxCLI->>BuilderState: Create new builder 'multi'
        BuildxCLI->>BuilderState: Set as active builder
        BuildxCLI-->>Script: Exit 0
    else Builder already exists
        BuildxCLI-->>Script: Exit 1
        Script->>BuildxCLI: docker buildx use multi
        BuildxCLI->>BuilderState: Switch to 'multi'
        BuildxCLI-->>Script: Exit 0
    end
    
    Script->>BuildxCLI: docker buildx inspect<br/>--bootstrap
    BuildxCLI->>BuilderState: Start builder container
    BuildxCLI->>BuilderState: Verify functionality
    BuildxCLI-->>Script: Exit 0
```

### Builder Lifecycle Management

| Command | Line | Success Path | Failure Path |
|---------|------|--------------|--------------|
| `docker buildx create --use --name multi` | 11 | Creates builder, sets as active | Falls through to `||` |
| `docker buildx use multi` | 11 | N/A | Activates existing builder |
| `docker buildx inspect --bootstrap` | 12 | Starts builder daemon | Fails silently (`|| true`) |

**Key Design Decisions:**

- **Fallback Logic:** [docker_run.sh:11]() uses shell `||` operator to attempt `create` first, falling back to `use` if creation fails
- **Name Persistence:** The builder name `multi` is hardcoded to avoid conflicts with Docker's default builder
- **Output Suppression:** Both stdout and stderr are redirected to `/dev/null` to reduce noise during normal operation
- **Bootstrap Tolerance:** [docker_run.sh:12]() appends `|| true` to prevent script failure if inspection fails

The `--bootstrap` flag ensures the builder container is started and ready before proceeding to the build phase. Without this, the first build attempt might fail while the builder initializes.

**Sources:** [docker_run.sh:10-12]()

---

## Content-Addressable Image Caching

The script implements a content-addressable caching strategy by computing a SHA256 hash of the Dockerfile and using it as part of the image tag. This ensures that image rebuilds only occur when the Dockerfile contents change.

```mermaid
graph LR
    subgraph "Hash Calculation (lines 14-16)"
        Dockerfile["Dockerfile<br/>(full contents)"]
        Sha256["sha256sum Dockerfile"]
        Awk["awk '{print $1}'"]
        HashVar["DOCKERFILE_SHA<br/>(64-char hex)"]
        
        Dockerfile --> Sha256
        Sha256 --> Awk
        Awk --> HashVar
    end
    
    subgraph "Tag Construction"
        BaseTag["IMAGE_TAG<br/>kali-re-tools:arm64"]
        HashTag["HASH_TAG<br/>kali-re-tools:arm64-{SHA}"]
        
        BaseTag --> Concat["String concatenation<br/>with hyphen separator"]
        HashVar --> Concat
        Concat --> HashTag
    end
    
    subgraph "Cache Lookup (lines 18-24)"
        Inspect["docker image inspect<br/>HASH_TAG"]
        CacheMiss["Build new image<br/>docker buildx build"]
        CacheHit["Use cached image<br/>echo 'up to date'"]
        
        Inspect -->|"Exit 0"| CacheHit
        Inspect -->|"Exit 1"| CacheMiss
    end
    
    HashTag --> Inspect
```

### Caching Mechanics

**Variable Definitions:**
```
IMAGE_TAG="kali-re-tools:arm64"
DOCKERFILE_SHA="$(sha256sum Dockerfile | awk '{print $1}')"
HASH_TAG="${IMAGE_TAG}-${DOCKERFILE_SHA}"
```

**Example Values:**
| Variable | Example Value |
|----------|---------------|
| `DOCKERFILE_SHA` | `7a3f5b2c9d8e1f6a4b0c5e3d2a1f9b8c7e6d5a4f3b2c1a0d9e8f7a6b5c4d3e2f1` |
| `IMAGE_TAG` | `kali-re-tools:arm64` |
| `HASH_TAG` | `kali-re-tools:arm64-7a3f5b2c9d8e1f6a...` |

**Cache Decision Logic:**

1. [docker_run.sh:19]() attempts to inspect the hash-tagged image
2. If inspection succeeds (exit code 0), the image exists and [docker_run.sh:23]() prints "up to date"
3. If inspection fails (exit code 1), [docker_run.sh:21]() triggers a new build

This approach provides several advantages:

- **Deterministic Builds:** Identical Dockerfile contents always produce the same tag
- **Parallel Safety:** Multiple users/machines can cache independently without coordination
- **Build Skipping:** Repeated executions are fast when Dockerfile hasn't changed
- **Version Tracking:** Tag history provides audit trail of Dockerfile changes

**Sources:** [docker_run.sh:14-24]()

---

## Image Build Process

When a cache miss occurs, the script invokes Docker buildx to build a multi-architecture image targeting `linux/arm64`.

```mermaid
graph TB
    subgraph "Build Command Structure"
        BuildCmd["docker buildx build"]
        Platform["--platform linux/arm64"]
        Tag["-t HASH_TAG"]
        Load["--load"]
        Context[". (current directory)"]
        
        BuildCmd --> Platform
        BuildCmd --> Tag
        BuildCmd --> Load
        BuildCmd --> Context
    end
    
    subgraph "Build Context"
        ContextDir[". (repo root)"]
        DockerfileFile["Dockerfile"]
        ComposeFile["compose.yaml"]
        TasksDir["tasks/ directory"]
        
        ContextDir -->|"Includes"| DockerfileFile
        ContextDir -->|"Includes"| ComposeFile
        ContextDir -->|"Includes"| TasksDir
    end
    
    subgraph "Build Output"
        LocalImage["Local image registry"]
        HashTaggedImg["Image: HASH_TAG"]
        
        Load -->|"Saves to"| LocalImage
        LocalImage -->|"Contains"| HashTaggedImg
    end
    
    Platform --> TargetArch["ARM64 architecture<br/>(aarch64)"]
```

### Build Command Analysis

**Full Command:** [docker_run.sh:21]()
```bash
docker buildx build --platform linux/arm64 -t "$HASH_TAG" --load .
```

**Flag Breakdown:**
| Flag | Argument | Purpose |
|------|----------|---------|
| `--platform` | `linux/arm64` | Target architecture for build |
| `-t` | `$HASH_TAG` | Tag for resulting image |
| `--load` | *(none)* | Import image into local registry |
| *(positional)* | `.` | Build context path (repo root) |

**Platform Selection Rationale:**

- `linux/arm64` is the Docker platform identifier for AArch64 architecture
- All workshop binaries are compiled for ARM64 (with ARMv7 variants available)
- On x86_64 hosts, buildx uses QEMU emulation (via binfmt handlers) during build
- On native ARM64 hosts (e.g., Apple Silicon), build executes natively

**Context Path Implications:**

The `.` context includes all files in the repository root, making them available to `COPY` and `ADD` instructions in the Dockerfile. However, the Dockerfile itself only installs packages and doesn't copy repository contents; the `compose.yaml` service definition handles mounting the repository via volumes.

**Sources:** [docker_run.sh:18-24]()

---

## Image Tagging Strategy

After ensuring the hash-tagged image exists (either from cache or fresh build), the script creates a stable alias for use by Docker Compose.

```mermaid
graph LR
    subgraph "Hash-Tagged Image"
        HashImg["kali-re-tools:arm64-<br/>7a3f5b2c9d8e1f6a..."]
    end
    
    subgraph "Tagging Operation (line 27)"
        TagCmd["docker tag<br/>HASH_TAG IMAGE_TAG"]
    end
    
    subgraph "Stable Alias"
        StableImg["kali-re-tools:arm64<br/>(mutable reference)"]
    end
    
    subgraph "compose.yaml Reference"
        ComposeImage["image: kali-re-tools:arm64"]
    end
    
    HashImg --> TagCmd
    TagCmd --> StableImg
    StableImg -.->|"Referenced by"| ComposeImage
```

### Dual-Tag Architecture

The script maintains two tags pointing to the same image:

1. **Content-Addressable Tag (HASH_TAG):** `kali-re-tools:arm64-{SHA256}`
   - Immutable reference to specific Dockerfile version
   - Used for cache lookup
   - Never deleted or overwritten

2. **Stable Alias (IMAGE_TAG):** `kali-re-tools:arm64`
   - Mutable reference, updated each run
   - Used by `compose.yaml` service definition
   - Always points to "current" image

**Execution:** [docker_run.sh:27]()
```bash
docker tag "$HASH_TAG" "$IMAGE_TAG"
```

This tagging strategy decouples the compose service definition from the caching implementation. The `compose.yaml` file can reference a simple tag name (`kali-re-tools:arm64`) without knowing about the underlying hash-based caching mechanism.

**Sources:** [docker_run.sh:26-27]()

---

## Container Execution Handoff

The script's final operation delegates control to Docker Compose, which reads the `compose.yaml` service definition and starts an interactive container.

```mermaid
sequenceDiagram
    participant Script as docker_run.sh:30
    participant Compose as docker compose
    participant YAML as compose.yaml
    participant DockerEngine as Docker Engine
    participant Container as Kali Container
    participant User as Student Shell
    
    Script->>Compose: docker compose run --rm kali
    Compose->>YAML: Read service definition
    YAML-->>Compose: Service config:<br/>image, platform,<br/>volumes, working_dir
    
    Compose->>DockerEngine: Create container from<br/>kali-re-tools:arm64
    DockerEngine->>Container: Start container
    
    Container->>Container: Mount ./:/work
    Container->>Container: Set working_dir=/work
    Container->>Container: Execute /bin/bash
    
    Container->>User: Interactive shell ready
    
    Note over User: Student runs workshop tasks
    
    User->>Container: exit
    Container->>DockerEngine: Container stops
    DockerEngine->>DockerEngine: Remove container (--rm)
```

### Command Components

**Full Command:** [docker_run.sh:30]()
```bash
docker compose run --rm kali
```

| Component | Type | Description |
|-----------|------|-------------|
| `docker compose` | Base command | Docker Compose V2 (integrated into Docker CLI) |
| `run` | Subcommand | Execute one-time command in new container |
| `--rm` | Flag | Automatically remove container on exit |
| `kali` | Service name | References service in `compose.yaml` |

**Behavior Differences:**

- **`docker compose run`** (used here): Creates new container, runs command, exits when command completes
- **`docker compose up`**: Starts services, keeps running in background until explicitly stopped

The `run` subcommand is appropriate for interactive workshop sessions where the student manually exits the shell when finished.

**Sources:** [docker_run.sh:29-30]()

---

## Complete Execution Sequence

The following table summarizes the entire script execution with exit condition handling:

| Step | Lines | Operation | Success Condition | Failure Behavior |
|------|-------|-----------|-------------------|------------------|
| 1 | 2 | Set strict error handling | Always succeeds | N/A |
| 2 | 5-8 | Check/install binfmt handlers | Handler registered | Script exits (set -e) |
| 3 | 11 | Create buildx builder | Builder created or exists | Continues to fallback |
| 4 | 11 | Use buildx builder (fallback) | Builder activated | Script exits |
| 5 | 12 | Bootstrap builder | Builder running | Silently ignored (|| true) |
| 6 | 15 | Calculate Dockerfile hash | Hash computed | Script exits |
| 7 | 19-24 | Inspect/build image | Image exists or built | Script exits |
| 8 | 27 | Tag image with stable alias | Tag created | Script exits |
| 9 | 30 | Execute compose run | Container starts | Script exits |

**Error Handling Strategy:**

- **Line 2:** `set -euo pipefail` enables strict error handling:
  - `-e`: Exit on any command failure
  - `-u`: Exit on undefined variable reference
  - `-o pipefail`: Exit if any command in a pipeline fails

- **Deliberate Exceptions:**
  - [docker_run.sh:11](): `||` operator allows create to fail without script exit
  - [docker_run.sh:12](): `|| true` ensures inspect failure doesn't abort script

**Output Messages:**

| Condition | Line | Message |
|-----------|------|---------|
| Binfmt installation required | 6 | `[binfmt] installing qemu handlers on host.` |
| Image build triggered | 20 | `[build] building $HASH_TAG` |
| Image cached | 23 | `[build] up to date ($HASH_TAG)` |

**Sources:** [docker_run.sh:1-30]()

---

## Environment Variable Dependencies

The script does not explicitly export environment variables, but it relies on several implicit dependencies:

```mermaid
graph TB
    subgraph "Script-Defined Variables"
        ImageTag["IMAGE_TAG<br/>kali-re-tools:arm64"]
        DockerfileSha["DOCKERFILE_SHA<br/>(computed)"]
        HashTag["HASH_TAG<br/>(concatenation)"]
    end
    
    subgraph "External Dependencies"
        DockerHost["DOCKER_HOST<br/>(optional)"]
        DockerConfig["DOCKER_CONFIG<br/>(optional)"]
        Path["PATH<br/>(docker, sha256sum, awk)"]
    end
    
    subgraph "File System Paths"
        Dockerfile["./Dockerfile"]
        ComposeYaml["./compose.yaml"]
        BinfmtPath["/proc/sys/fs/binfmt_misc/<br/>qemu-aarch64"]
    end
    
    ImageTag --> HashTag
    DockerfileSha --> HashTag
    
    Path --> ImageTag
    DockerHost -.->|"Optional"| ImageTag
    DockerConfig -.->|"Optional"| ImageTag
    
    Dockerfile --> DockerfileSha
    ComposeYaml -.->|"Read by compose"| ImageTag
    BinfmtPath -.->|"Checked by script"| ImageTag
```

**Required in PATH:**
- `docker`: Docker CLI with buildx plugin
- `sha256sum`: GNU coreutils hash utility
- `awk`: Text processing (hash extraction)
- `bash`: Script interpreter

**Sources:** [docker_run.sh:1-30]()

---

# Page: Container Service Definition (compose.yaml)

# Container Service Definition (compose.yaml)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose.yaml](compose.yaml)

</details>



## Purpose and Scope

This document provides technical documentation for the Docker Compose service definition file `compose.yaml`, which specifies the runtime configuration for the workshop's ARM64 execution environment. The file defines a single service named `kali` that provides an interactive shell within a Kali Linux container for executing and analyzing ARM binaries.

For information about the build orchestration that invokes this service, see [Build Orchestration (docker_run.sh)](#3.1). For details about the container image contents, see [Kali Image Contents (Dockerfile)](#3.3).

## Service Configuration Overview

The `compose.yaml` file defines a minimal but complete service specification focused on providing an interactive ARM64 environment with bidirectional file access between host and container.

**Service Definition Structure**

```mermaid
graph TB
    ComposeFile["compose.yaml"]
    
    Service["services.kali"]
    
    Platform["platform: linux/arm64"]
    Build["build: ."]
    Image["image: kali-re-tools:arm64"]
    WorkDir["working_dir: /work"]
    Volume["volumes: ./:/work"]
    StdIn["stdin_open: true"]
    TTY["tty: true"]
    Entry["entrypoint: /bin/bash"]
    
    ComposeFile --> Service
    Service --> Platform
    Service --> Build
    Service --> Image
    Service --> WorkDir
    Service --> Volume
    Service --> StdIn
    Service --> TTY
    Service --> Entry
    
    Platform -.-> PlatformNote["Forces ARM64 architecture<br/>regardless of host"]
    Volume -.-> VolumeNote["Mounts repository root<br/>at /work in container"]
    Entry -.-> EntryNote["Launches interactive<br/>bash shell"]
```

Sources: [compose.yaml:1-11]()

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `platform` | `linux/arm64` | Forces ARM64 architecture for native execution or QEMU emulation |
| `build` | `.` | Specifies build context as current directory (references Dockerfile) |
| `image` | `kali-re-tools:arm64` | Tags built image with consistent name for caching |
| `working_dir` | `/work` | Sets container's initial working directory |
| `volumes` | `./:/work` | Mounts repository root to `/work` for file access |
| `stdin_open` | `true` | Enables stdin stream for interactive input |
| `tty` | `true` | Allocates pseudo-TTY for terminal emulation |
| `entrypoint` | `["/bin/bash"]` | Launches bash shell instead of default command |

Sources: [compose.yaml:3-11]()

## Platform Specification

The `platform` directive [compose.yaml:3]() explicitly specifies `linux/arm64` as the target architecture, ensuring consistent behavior across different host systems.

**Platform Architecture Selection**

```mermaid
graph LR
    Host["Host System"]
    
    Compose["compose.yaml<br/>platform: linux/arm64"]
    
    ARM64Native["ARM64 Host<br/>Apple Silicon / ARM Servers"]
    X86Host["x86_64 Host<br/>Intel / AMD"]
    
    Container["kali Service Container<br/>ARM64 Environment"]
    
    QEMUBinfmt["QEMU binfmt Handler<br/>Emulation Layer"]
    
    Host --> ARM64Native
    Host --> X86Host
    
    Compose --> Container
    
    ARM64Native -->|"Native Execution"| Container
    X86Host -->|"Via"| QEMUBinfmt
    QEMUBinfmt -->|"Emulated Execution"| Container
    
    Container -.-> Note["Platform directive forces ARM64<br/>Docker handles architecture translation"]
```

Sources: [compose.yaml:3]()

### Architecture Enforcement

The platform specification serves three critical functions:

1. **Host Independence**: Ensures ARM64 environment regardless of whether the host is x86_64 or ARM64
2. **QEMU Coordination**: Signals Docker to use QEMU binfmt handlers on non-ARM hosts (configured by `docker_run.sh`)
3. **Image Selection**: Directs Docker to pull or build ARM64-specific base images and layers

This configuration enables the workshop to provide identical runtime behavior on Apple Silicon Macs, ARM servers, and x86_64 Linux/Windows systems.

Sources: [compose.yaml:3]()

## Build and Image Configuration

The service defines both build context and image tag to support the caching mechanism implemented by `docker_run.sh`.

**Build and Image Relationship**

```mermaid
graph TD
    BuildContext["build: ."]
    ImageTag["image: kali-re-tools:arm64"]
    
    Dockerfile["Dockerfile<br/>in repository root"]
    
    BuildProcess["Docker Buildx<br/>Multi-platform Builder"]
    
    HashedImage["Image Tag:<br/>kali-re-tools:HASH_TAG<br/>SHA256 of Dockerfile"]
    
    FinalImage["Image Tag:<br/>kali-re-tools:arm64<br/>Latest Version"]
    
    BuildContext --> Dockerfile
    Dockerfile --> BuildProcess
    BuildProcess --> HashedImage
    HashedImage --> FinalImage
    
    ImageTag -.-> FinalImage
    
    FinalImage --> Service["kali Service<br/>Uses Tagged Image"]
```

Sources: [compose.yaml:4-5]()

### Build Context

The `build: .` directive [compose.yaml:4]() specifies the current directory as the build context. This instructs Docker to:

- Look for `Dockerfile` in the repository root
- Include repository contents in the build context
- Enable `COPY` and `ADD` operations during image construction

### Image Tagging

The `image: kali-re-tools:arm64` directive [compose.yaml:5]() serves dual purposes:

1. **Tag Assignment**: After building, Docker tags the resulting image as `kali-re-tools:arm64`
2. **Reference**: The `docker compose run` command uses this tag to identify the service's image

The `docker_run.sh` script first tags images with a Dockerfile content hash, then aliases them to `kali-re-tools:arm64` for compose to reference. See [Build Orchestration (docker_run.sh)](#3.1) for details on the caching mechanism.

Sources: [compose.yaml:4-5]()

## Volume Mount Strategy

The volume configuration [compose.yaml:7-8]() implements a bidirectional file synchronization between host and container.

**Volume Mount Mapping**

```mermaid
graph LR
    HostRoot["Host System<br/>Repository Root<br/>./"]
    
    VolumeDef["volumes:<br/>- ./:/work"]
    
    ContainerMount["Container Filesystem<br/>/work"]
    
    TaskDirs["tasks/<br/>hello_world/<br/>license_check/<br/>..."]
    
    DockerFiles["Docker Infrastructure<br/>docker_run.sh<br/>compose.yaml<br/>Dockerfile"]
    
    READMEs["Documentation<br/>README.md<br/>task.md files"]
    
    HostRoot --> TaskDirs
    HostRoot --> DockerFiles
    HostRoot --> READMEs
    
    VolumeDef -->|"Maps"| Mapping["Host ./ ⟷ Container /work"]
    
    Mapping --> ContainerMount
    
    ContainerMount --> TaskAccess["Access Sample Binaries<br/>./tasks/*/samples/*"]
    ContainerMount --> Execution["Execute Binaries<br/>./hello_world, etc."]
    ContainerMount --> Output["Write Modified Files<br/>Patches, Notes, Scripts"]
    
    Output -.->|"Persisted to"| HostRoot
```

Sources: [compose.yaml:7-8]()

### Mount Configuration Details

| Component | Host Path | Container Path | Access Mode |
|-----------|-----------|----------------|-------------|
| Mount Source | `./` (repository root) | N/A | Read/Write |
| Mount Target | N/A | `/work` | Read/Write |
| Scope | Entire repository | Entire repository | Bidirectional |

The mount enables:

- **Binary Execution**: Container can execute binaries from `tasks/*/samples/*` directories
- **File Modification**: Changes made in container (e.g., patched binaries) persist to host
- **Tool Output**: Analysis artifacts (notes, scripts, extracted files) are immediately visible on host
- **Synchronization**: No manual file copying between host and container environments

### Working Directory Integration

The `working_dir: /work` directive [compose.yaml:6]() sets the container's initial directory to match the volume mount point. When users enter the container shell, they immediately have access to all repository contents at the current directory.

```
# Container starts at:
/work$ ls
README.md  compose.yaml  docker_run.sh  Dockerfile  tasks/  ...

# Can directly execute samples:
/work$ ./tasks/hello_world/samples/hello_world.aarch64
```

Sources: [compose.yaml:6-8]()

## Interactive Shell Configuration

The service configures an interactive terminal environment through three directives that enable human interaction with the container.

**Interactive Terminal Flow**

```mermaid
sequenceDiagram
    participant User
    participant DockerEngine as Docker Engine
    participant ComposeConfig as compose.yaml
    participant Container as kali Service
    participant Bash as /bin/bash
    
    User->>DockerEngine: docker compose run --rm kali
    DockerEngine->>ComposeConfig: Read service configuration
    
    ComposeConfig->>Container: stdin_open: true
    Note over Container: Keeps stdin stream open
    
    ComposeConfig->>Container: tty: true
    Note over Container: Allocates pseudo-TTY
    
    ComposeConfig->>Container: entrypoint: ["/bin/bash"]
    Note over Container: Override default entrypoint
    
    Container->>Bash: Execute interactive shell
    Bash->>User: Display prompt: /work$
    
    loop Interactive Session
        User->>Bash: Input commands
        Bash->>Bash: Execute (objdump, ./binary, etc.)
        Bash->>User: Output results
    end
    
    User->>Bash: exit
    Bash->>Container: Terminate
    Container->>DockerEngine: Container removed (--rm flag)
```

Sources: [compose.yaml:9-11]()

### Terminal Configuration Directives

**stdin_open: true** [compose.yaml:9]()
- Keeps standard input stream open after container starts
- Enables typing commands into the container
- Equivalent to `docker run -i` flag

**tty: true** [compose.yaml:10]()
- Allocates a pseudo-terminal (PTY)
- Enables terminal control codes (colors, cursor movement)
- Provides proper line editing and signal handling
- Equivalent to `docker run -t` flag

**entrypoint: ["/bin/bash"]** [compose.yaml:11]()
- Overrides the default image entrypoint
- Launches bash shell directly instead of executing a command
- Provides interactive command-line environment
- Uses array syntax to prevent shell string parsing issues

The combination of these three settings creates an interactive terminal session equivalent to SSH-ing into a remote system.

Sources: [compose.yaml:9-11]()

## Integration with Build Orchestration

The `compose.yaml` file is invoked by `docker_run.sh` after completing the build and caching operations.

**Orchestration Flow**

```mermaid
graph TD
    User["User Executes<br/>./docker_run.sh"]
    
    BinfmtCheck["Check binfmt Support<br/>/proc/sys/fs/binfmt_misc/"]
    
    BuildxSetup["Configure Buildx<br/>docker buildx create/use multi"]
    
    HashCalc["Calculate SHA256<br/>sha256sum Dockerfile"]
    
    ImageCheck["Check for Cached Image<br/>kali-re-tools:HASH_TAG"]
    
    BuildImage["Build Image<br/>docker buildx build --platform linux/arm64"]
    
    TagImage["Tag Image<br/>kali-re-tools:arm64"]
    
    ComposeRun["Execute Compose<br/>docker compose run --rm kali"]
    
    ComposeYAML["compose.yaml<br/>Defines kali Service"]
    
    Container["Interactive Container<br/>Bash Shell at /work"]
    
    User --> BinfmtCheck
    BinfmtCheck --> BuildxSetup
    BuildxSetup --> HashCalc
    HashCalc --> ImageCheck
    
    ImageCheck -->|"Not Cached"| BuildImage
    ImageCheck -->|"Cached"| TagImage
    BuildImage --> TagImage
    
    TagImage --> ComposeRun
    ComposeRun --> ComposeYAML
    ComposeYAML --> Container
    
    ComposeYAML -.-> PlatformNote["platform: linux/arm64"]
    ComposeYAML -.-> VolumeNote["volumes: ./:/work"]
    ComposeYAML -.-> InteractiveNote["stdin_open + tty + bash"]
```

Sources: [compose.yaml:1-11]()

### Execution Command

The `docker_run.sh` script executes:
```bash
docker compose run --rm kali
```

This command:
- Invokes Docker Compose to manage the service
- `run` creates a new container instance (unlike `up` which manages long-running services)
- `--rm` removes the container after exit (prevents container accumulation)
- `kali` specifies the service name defined in `compose.yaml`

The `--rm` flag is provided by `docker_run.sh`, not defined in `compose.yaml`. This keeps the compose file focused on service definition while the orchestration script handles cleanup policy.

Sources: [compose.yaml:1-11]()

## Service Lifecycle

Unlike traditional Docker Compose services that run continuously in the background, the `kali` service follows a single-use, ephemeral lifecycle pattern.

**Container Lifecycle States**

```mermaid
stateDiagram-v2
    [*] --> ImageReady: docker_run.sh builds/tags image
    
    ImageReady --> ContainerCreated: docker compose run --rm kali
    
    ContainerCreated --> ShellRunning: entrypoint: /bin/bash launches
    
    ShellRunning --> UserInput: stdin_open + tty enable interaction
    
    UserInput --> CommandExecution: User runs commands
    CommandExecution --> UserInput: Results displayed
    
    UserInput --> ShellExiting: User types 'exit' or Ctrl+D
    
    ShellExiting --> ContainerRemoved: --rm flag triggers cleanup
    
    ContainerRemoved --> [*]: Container and temporary data deleted
    
    note right of ShellRunning
        Working directory: /work
        Volume mount active: ./:/work
        Platform: linux/arm64
    end note
    
    note right of ContainerRemoved
        Only volume-mounted files persist
        Container filesystem discarded
        Image remains cached
    end note
```

Sources: [compose.yaml:1-11]()

### Lifecycle Characteristics

**Ephemeral Execution**
- Each `docker_run.sh` execution creates a new container instance
- Container exists only for the duration of the interactive session
- No persistent container state between sessions

**Data Persistence Model**
- **Preserved**: Files in volume mount (`/work` → host `./`)
- **Discarded**: Files outside `/work`, package installations, shell history
- **Cached**: Docker image layers remain for fast subsequent launches

**Clean-Up Behavior**
- `--rm` flag ensures automatic container removal on exit
- Prevents accumulation of stopped containers
- Requires re-running `docker_run.sh` to start a new session

This lifecycle model prioritizes simplicity and reproducibility over persistent development environments, aligning with the workshop's educational focus.

Sources: [compose.yaml:1-11]()

## Configuration Reference Table

Complete specification of all `compose.yaml` directives and their effect on the container runtime.

| Line | Directive | Value | Runtime Effect |
|------|-----------|-------|----------------|
| 2 | `services.kali` | Service name | Identifier for `docker compose run kali` |
| 3 | `platform` | `linux/arm64` | Forces ARM64 architecture; triggers QEMU on x86_64 hosts |
| 4 | `build` | `.` | Build context is repository root; finds Dockerfile |
| 5 | `image` | `kali-re-tools:arm64` | Tags built image; used by compose to locate image |
| 6 | `working_dir` | `/work` | Sets `PWD` to `/work` on container start |
| 7-8 | `volumes` | `./:/work` | Bidirectional mount: host repository ↔ container `/work` |
| 9 | `stdin_open` | `true` | Keeps stdin open for user input (`-i` flag) |
| 10 | `tty` | `true` | Allocates pseudo-TTY for terminal features (`-t` flag) |
| 11 | `entrypoint` | `["/bin/bash"]` | Launches interactive bash shell instead of default CMD |

Sources: [compose.yaml:1-11]()

### Relationship to Other Infrastructure Components

| Component | Role | Relationship to compose.yaml |
|-----------|------|------------------------------|
| `docker_run.sh` | Build orchestrator | Executes `docker compose run --rm kali` after setup |
| `Dockerfile` | Image definition | Referenced by `build: .` directive; defines container contents |
| Task samples | Analysis targets | Accessed via volume mount at `/work/tasks/*/samples/*` |
| Host RE tools | Static analysis | Operate on files accessible through shared volume mount |

Sources: [compose.yaml:1-11]()

---

**Summary**: The `compose.yaml` file provides a minimal, focused service definition that creates an interactive ARM64 execution environment with full repository access. Its configuration emphasizes simplicity (single service), portability (platform specification), accessibility (volume mount), and interactivity (terminal configuration), enabling students to execute and analyze ARM binaries without complex Docker knowledge.

---

# Page: Kali Image Contents (Dockerfile)

# Kali Image Contents (Dockerfile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the Kali Linux container image defined in the Dockerfile. It catalogs all installed packages, libraries, and toolchains that enable ARM binary analysis and execution within the workshop environment.

For information about how this image is built and cached, see [Build Orchestration (docker_run.sh)](#3.1). For details on how the container is launched and configured at runtime, see [Container Service Definition (compose.yaml)](#3.2).

**Sources:** [Dockerfile:1-40]()

## Base Image and Configuration

The container is built on `kalilinux/kali-rolling:latest` [Dockerfile:1](), which provides a Debian-based Linux distribution with security-focused tools. The build process sets `DEBIAN_FRONTEND=noninteractive` [Dockerfile:3]() to prevent interactive prompts during package installation.

The working directory is set to `/work` [Dockerfile:38](), which is mounted to the host repository directory via the compose configuration (see [Container Service Definition](#3.2)). The entrypoint is configured as `/bin/bash` [Dockerfile:39](), providing an interactive shell for manual task execution.

**Sources:** [Dockerfile:1-3](), [Dockerfile:38-39]()

## Package Installation Overview

The Dockerfile executes two primary package installation phases:

1. **Native AArch64 packages and cross-compilation toolchain** [Dockerfile:5-26]()
2. **ARMv7 (armhf) architecture libraries for multi-architecture runtime support** [Dockerfile:28-36]()

This dual-phase approach enables the container to both execute AArch64 binaries natively (when running on ARM64 hosts) or via QEMU binfmt (on x86_64 hosts), while also providing the ability to execute ARMv7 binaries and cross-compile for that architecture.

**Sources:** [Dockerfile:5-36]()

## Installed Packages by Category

The following table categorizes all installed packages by their primary function within the workshop environment:

| Category | Packages | Purpose | File Reference |
|----------|----------|---------|----------------|
| **Build System** | `build-essential`, `gcc`, `pkg-config` | Compiling C/C++ source code, building native tools | [Dockerfile:7,17,11]() |
| **Development Libraries** | `libssl-dev`, `zlib1g-dev`, `libzstd-dev` | Native AArch64 development headers for SSL, compression | [Dockerfile:8-10]() |
| **Binary Analysis** | `binutils`, `strace`, `ltrace`, `patchelf` | Disassembly (`objdump`, `readelf`), syscall tracing, dynamic library manipulation | [Dockerfile:13-16]() |
| **ARM Cross-Compilation** | `gcc-arm-linux-gnueabihf`, `binutils-arm-linux-gnueabihf` | Compiling and linking ARMv7 binaries from AArch64 environment | [Dockerfile:18-19]() |
| **Firmware Analysis** | `binwalk` | Firmware image extraction and filesystem unpacking | [Dockerfile:23]() |
| **Password Cracking** | `john`, `wordlists` | John the Ripper password cracker with bundled wordlists | [Dockerfile:24-25]() |
| **Utilities** | `git`, `vim`, `ipython3`, `unzip` | Version control, text editing, Python REPL, archive extraction | [Dockerfile:20-22,12]() |

**Sources:** [Dockerfile:5-26]()

### ARMv7 Runtime Libraries

After installing native AArch64 packages, the Dockerfile adds armhf architecture support via `dpkg --add-architecture armhf` [Dockerfile:28](). This enables installation of ARMv7-compatible libraries:

| Package | Architecture | Purpose | File Reference |
|---------|--------------|---------|----------------|
| `libssl-dev:armhf` | ARMv7 | SSL/TLS library development headers | [Dockerfile:30]() |
| `zlib1g-dev:armhf` | ARMv7 | Compression library development headers | [Dockerfile:31]() |
| `libzstd-dev:armhf` | ARMv7 | Zstandard compression library headers | [Dockerfile:32]() |
| `libc6:armhf` | ARMv7 | GNU C Library runtime | [Dockerfile:33]() |
| `libgcc-s1:armhf` | ARMv7 | GCC runtime support library | [Dockerfile:34]() |
| `libstdc++6:armhf` | ARMv7 | GNU Standard C++ Library | [Dockerfile:35]() |

These libraries enable execution of ARMv7 binaries that link against standard system libraries, which is critical for running the `*.armv7` binary variants provided for Binary Ninja Free compatibility.

**Sources:** [Dockerfile:28-36]()

## Package Dependency and Task Support Matrix

The following diagram illustrates how installed packages support different workshop task categories:

```mermaid
graph TB
    subgraph "Dockerfile Package Installation"
        BUILD_ESSENTIAL["build-essential<br/>gcc, make, libc-dev"]
        BINUTILS["binutils<br/>objdump, readelf, nm"]
        DEV_LIBS["Development Libraries<br/>libssl-dev, zlib1g-dev, libzstd-dev"]
        TRACE["Tracing Tools<br/>strace, ltrace"]
        PATCHELF["patchelf"]
        
        ARM_CROSS["ARM Cross-Compilation<br/>gcc-arm-linux-gnueabihf<br/>binutils-arm-linux-gnueabihf"]
        ARM_LIBS["ARMv7 Runtime Libraries<br/>libc6:armhf, libssl-dev:armhf<br/>libgcc-s1:armhf, libstdc++6:armhf"]
        
        BINWALK["binwalk"]
        JOHN["john + wordlists"]
        UTILS["Utilities<br/>git, vim, ipython3, unzip"]
    end
    
    subgraph "Workshop Task Support"
        BASIC_RE["Basic RE Tasks<br/>hello_world, license_check, game"]
        KEYGEN["Keygenning Tasks<br/>keygenning_1, keygenning_2"]
        CRYPTO["Crypto Detection<br/>crypto_detection"]
        OBFUSC["Obfuscation Analysis<br/>fibonacci_obfuscation"]
        FIRMWARE["Firmware Tasks<br/>embedded_linux_1/2, car_demo"]
        ANTI_PATCH["Anti-Patching<br/>license_check_anti_patching"]
    end
    
    BINUTILS -->|"Static analysis with<br/>objdump -d, readelf -a"| BASIC_RE
    BINUTILS -->|"Function identification"| KEYGEN
    BINUTILS -->|"EVP call location"| CRYPTO
    BINUTILS -->|"Control flow inspection"| OBFUSC
    
    TRACE -->|"Runtime behavior observation"| BASIC_RE
    TRACE -->|"Syscall/library call tracing"| KEYGEN
    
    PATCHELF -->|"Binary modification"| BASIC_RE
    PATCHELF -->|"Section manipulation"| ANTI_PATCH
    
    DEV_LIBS -->|"Cryptographic verification"| CRYPTO
    BUILD_ESSENTIAL -->|"Compile analysis tools"| CRYPTO
    BUILD_ESSENTIAL -->|"Build test programs"| OBFUSC
    
    ARM_CROSS -->|"Cross-compile ARMv7 variants"| BASIC_RE
    ARM_LIBS -->|"Execute ARMv7 binaries"| BASIC_RE
    ARM_LIBS -->|"Run *.armv7 samples"| KEYGEN
    
    BINWALK -->|"Firmware extraction"| FIRMWARE
    BINWALK -->|"Filesystem unpacking"| FIRMWARE
    
    JOHN -->|"Password cracking"| FIRMWARE
    
    UTILS -->|"General development support"| BASIC_RE
    UTILS -->|"Script development"| CRYPTO
    UTILS -->|"Note-taking and navigation"| FIRMWARE
```

**Sources:** [Dockerfile:5-36]()

## Multi-Architecture Support Mechanism

The Dockerfile implements a sophisticated multi-architecture strategy to support both AArch64 and ARMv7 binaries:

```mermaid
graph TB
    subgraph "Host Architecture Detection"
        HOST_X86["x86_64 Host<br/>Intel/AMD CPU"]
        HOST_ARM["ARM64 Host<br/>Apple Silicon, ARM servers"]
    end
    
    subgraph "Container Platform (compose.yaml)"
        PLATFORM["platform: linux/arm64<br/>Forces AArch64 image"]
    end
    
    subgraph "Dockerfile Build Process"
        BASE["FROM kalilinux/kali-rolling:latest<br/>Line 1"]
        
        PHASE1["Phase 1: Native AArch64 Packages<br/>Lines 5-26"]
        NATIVE_GCC["gcc (AArch64)"]
        NATIVE_BINUTILS["binutils (AArch64)"]
        CROSS_GCC["gcc-arm-linux-gnueabihf<br/>ARMv7 cross-compiler"]
        CROSS_BINUTILS["binutils-arm-linux-gnueabihf<br/>ARMv7 toolchain"]
        
        PHASE2["Phase 2: Add armhf Architecture<br/>Lines 28-36"]
        DPKG_ADD["dpkg --add-architecture armhf<br/>Line 28"]
        ARMHF_LIBS["ARMv7 Runtime Libraries<br/>libc6:armhf, libssl-dev:armhf, etc."]
    end
    
    subgraph "Execution Environment"
        BINFMT_AARCH64["binfmt_misc Handler<br/>AArch64 execution"]
        BINFMT_ARMV7["binfmt_misc Handler<br/>ARMv7 execution"]
        
        BIN_AARCH64["*.aarch64 Binaries<br/>Native execution"]
        BIN_ARMV7["*.armv7 Binaries<br/>Emulated execution"]
    end
    
    HOST_X86 -->|"QEMU user-mode emulation"| BINFMT_AARCH64
    HOST_ARM -->|"Native execution"| BINFMT_AARCH64
    
    PLATFORM -->|"Selects"| BASE
    BASE --> PHASE1
    PHASE1 --> NATIVE_GCC
    PHASE1 --> NATIVE_BINUTILS
    PHASE1 --> CROSS_GCC
    PHASE1 --> CROSS_BINUTILS
    
    PHASE1 --> PHASE2
    PHASE2 --> DPKG_ADD
    DPKG_ADD --> ARMHF_LIBS
    
    NATIVE_GCC -->|"Compiles AArch64 code"| BIN_AARCH64
    CROSS_GCC -->|"Cross-compiles ARMv7 code"| BIN_ARMV7
    
    ARMHF_LIBS -->|"Linked by"| BIN_ARMV7
    
    BINFMT_AARCH64 -->|"Executes"| BIN_AARCH64
    BINFMT_ARMV7 -->|"Executes"| BIN_ARMV7
```

**Sources:** [Dockerfile:1](), [Dockerfile:5-26](), [Dockerfile:28-36]()

### Architecture Selection Logic

The container always runs as `linux/arm64` due to the platform specification in `compose.yaml` (see [Container Service Definition](#3.2)). The execution mechanism varies by host:

- **On x86_64 hosts:** The `docker_run.sh` script installs QEMU binfmt handlers (see [Build Orchestration](#3.1)), enabling transparent emulation of AArch64 binaries
- **On ARM64 hosts:** Binaries execute natively without emulation overhead

Regardless of host architecture, the ARMv7 binaries always execute via QEMU user-mode emulation, as the container OS is AArch64 but ARMv7 is a different architecture that requires translation.

**Sources:** [Dockerfile:28-36]()

## Tool-Specific Package Mappings

The following table maps specific reverse engineering tools and use cases to the packages that enable them:

| Tool/Command | Package Source | Primary Use Cases | File Reference |
|--------------|----------------|-------------------|----------------|
| `objdump -d` | `binutils` | Disassemble binary sections | [Dockerfile:13]() |
| `readelf -a` | `binutils` | Inspect ELF headers, sections, segments | [Dockerfile:13]() |
| `nm` | `binutils` | List symbols (functions, variables) | [Dockerfile:13]() |
| `strings` | `binutils` | Extract printable strings | [Dockerfile:13]() |
| `strace` | `strace` | Trace system calls during execution | [Dockerfile:14]() |
| `ltrace` | `ltrace` | Trace library function calls | [Dockerfile:15]() |
| `patchelf --set-interpreter` | `patchelf` | Modify ELF interpreter path | [Dockerfile:16]() |
| `patchelf --replace-needed` | `patchelf` | Replace shared library dependencies | [Dockerfile:16]() |
| `gcc` | `gcc` | Compile C code for AArch64 | [Dockerfile:17]() |
| `arm-linux-gnueabihf-gcc` | `gcc-arm-linux-gnueabihf` | Cross-compile C code for ARMv7 | [Dockerfile:18]() |
| `arm-linux-gnueabihf-objdump` | `binutils-arm-linux-gnueabihf` | Disassemble ARMv7 binaries | [Dockerfile:19]() |
| `binwalk -e` | `binwalk` | Extract embedded filesystems from firmware | [Dockerfile:23]() |
| `binwalk --signature` | `binwalk` | Scan for file signatures in binary blobs | [Dockerfile:23]() |
| `john --wordlist` | `john` + `wordlists` | Crack password hashes (used in firmware tasks) | [Dockerfile:24-25]() |
| `ipython3` | `ipython3` | Interactive Python REPL for scripting | [Dockerfile:22]() |

**Sources:** [Dockerfile:13-25]()

## Task-Specific Package Requirements

The following diagram maps workshop tasks to their required Dockerfile packages:

```mermaid
graph LR
    subgraph "Introduction Tasks"
        HELLO["hello_world<br/>★ 0.80"]
    end
    
    subgraph "Basic RE Tasks"
        LICENSE["license_check<br/>★ 0.61"]
        GAME["game<br/>★ 0.61"]
    end
    
    subgraph "Intermediate Tasks"
        KEYGEN1["keygenning_1<br/>★ 0.61"]
        KEYGEN2["keygenning_2<br/>★ 0.61"]
        STRING["string_encryption<br/>★ 0.61"]
    end
    
    subgraph "Advanced Tasks"
        CRYPTO["crypto_detection<br/>★ 0.80"]
        ANTI["license_check_anti_patching<br/>★ 0.61"]
        FIB["fibonacci_obfuscation<br/>★ 0.80"]
    end
    
    subgraph "Firmware Tasks"
        EMB1["embedded_linux_1<br/>★ 0.16"]
        EMB2["embedded_linux_2<br/>★ 0.16"]
        CAR["car_demo<br/>★ 0.16"]
    end
    
    subgraph "Critical Packages"
        PKG_BINUTILS["binutils<br/>Line 13"]
        PKG_TRACE["strace + ltrace<br/>Lines 14-15"]
        PKG_PATCH["patchelf<br/>Line 16"]
        PKG_BUILD["build-essential<br/>Line 7"]
        PKG_SSL["libssl-dev<br/>Line 8"]
        PKG_BINWALK["binwalk<br/>Line 23"]
        PKG_JOHN["john + wordlists<br/>Lines 24-25"]
        PKG_ARM["gcc-arm-linux-gnueabihf<br/>binutils-arm-linux-gnueabihf<br/>Lines 18-19"]
        PKG_ARMHF["ARMv7 libs (armhf)<br/>Lines 30-35"]
    end
    
    HELLO --> PKG_BINUTILS
    HELLO --> PKG_TRACE
    
    LICENSE --> PKG_BINUTILS
    LICENSE --> PKG_PATCH
    GAME --> PKG_BINUTILS
    GAME --> PKG_TRACE
    
    KEYGEN1 --> PKG_BINUTILS
    KEYGEN2 --> PKG_BINUTILS
    KEYGEN2 --> PKG_BUILD
    STRING --> PKG_BINUTILS
    
    CRYPTO --> PKG_BINUTILS
    CRYPTO --> PKG_BUILD
    CRYPTO --> PKG_SSL
    ANTI --> PKG_BINUTILS
    ANTI --> PKG_PATCH
    FIB --> PKG_BINUTILS
    FIB --> PKG_TRACE
    
    EMB1 --> PKG_BINWALK
    EMB1 --> PKG_JOHN
    EMB2 --> PKG_BINWALK
    EMB2 --> PKG_BINUTILS
    CAR --> PKG_BINUTILS
    
    LICENSE --> PKG_ARMHF
    GAME --> PKG_ARMHF
    KEYGEN1 --> PKG_ARMHF
    KEYGEN2 --> PKG_ARMHF
```

**Sources:** [Dockerfile:5-36]()

## Package Cleanup and Layer Optimization

Both package installation phases conclude with cleanup operations to minimize image size:

```bash
apt-get clean && rm -rf /var/lib/apt/lists/*
```

This pattern appears at [Dockerfile:26]() and [Dockerfile:36](), removing the APT package cache after installation. This is a Docker best practice that reduces the final image size without affecting functionality, as package metadata can be regenerated via `apt-get update` if needed at runtime.

**Sources:** [Dockerfile:26](), [Dockerfile:36]()

## Relationship to Workshop Components

The packages installed in this Dockerfile directly enable the workflow described in the workshop:

1. **Binary execution:** The multi-architecture library support (`libc6:armhf`, etc.) allows students to run both `*.aarch64` and `*.armv7` sample binaries
2. **Static analysis:** Tools like `objdump` and `readelf` from `binutils` complement host-based Ghidra/Binary Ninja usage
3. **Dynamic analysis:** `strace` and `ltrace` enable runtime behavior observation
4. **Binary modification:** `patchelf` supports the binary patching techniques taught in tasks like `license_check` (see [License Check Task](#4.2.1))
5. **Firmware analysis:** `binwalk` enables filesystem extraction for `embedded_linux_1` and `embedded_linux_2` tasks (see [Embedded Linux 1 Task](#4.5.1))
6. **Cryptographic analysis:** `libssl-dev` and `build-essential` allow compilation of verification tools in the `crypto_detection` task (see [Cryptography Detection Task](#4.4.1))

**Sources:** [Dockerfile:5-36]()

---

# Page: Workshop Tasks

# Workshop Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the 15 independent reverse engineering tasks included in the workshop. Each task is self-contained within the `tasks/` directory and includes sample binaries, source code (where applicable), and detailed instructions. This document describes the overall task structure, recommended progression pathways, difficulty levels, and architecture-specific considerations.

For detailed information about specific task groups, see [Introduction: ELF Basics](#4.1), [Basic Reverse Engineering](#4.2), [Intermediate Techniques](#4.3), [Advanced Topics](#4.4), and [Firmware Analysis](#4.5). For individual task walkthroughs, refer to the numbered sub-sections under each group (e.g., [Hello World Task](#4.1.1)).

For setup instructions and tool installation, see [Getting Started](#2). For licensing information about third-party samples, see [Licensing and Legal](#5).

## Task Repository Structure

Each task follows a standardized directory layout within the `tasks/` directory. The consistent structure enables students to quickly navigate between exercises and understand where to find relevant materials.

### Directory Layout

Every task directory (`tasks/<task_name>/`) contains:

| Component | Description | File Path Pattern |
|-----------|-------------|-------------------|
| `samples/` | Binary executables, firmware images, source code | `tasks/<task_name>/samples/*` |
| `task.md` | Assignment instructions, hints, learning objectives | `tasks/<task_name>/task.md` |
| Architecture variants | ARMv7 binaries for Binary Ninja Free compatibility | `tasks/<task_name>/samples/*.armv7` |
| Source code | C source files (select tasks) | `tasks/<task_name>/samples/*.c` |

**Directory Structure Diagram**

```mermaid
graph TB
    TASKS["tasks/"]
    
    subgraph HELLO["hello_world/"]
        HELLO_TASK["task.md"]
        HELLO_SAMPLES["samples/"]
        HELLO_BIN["samples/hello_world"]
        HELLO_ARMv7["samples/hello_world.armv7"]
    end
    
    subgraph LICENSE["license_check/"]
        LICENSE_TASK["task.md"]
        LICENSE_SAMPLES["samples/"]
        LICENSE_BIN["samples/license_check"]
        LICENSE_ARMv7["samples/license_check.armv7"]
        LICENSE_SRC["samples/license_check.c"]
    end
    
    subgraph CRYPTO["crypto_detection/"]
        CRYPTO_TASK["task.md"]
        CRYPTO_SAMPLES["samples/"]
        CRYPTO_BIN["samples/aes_detect"]
        CRYPTO_SRC["samples/aes_detect.c"]
    end
    
    subgraph EMB1["embedded_linux_1/"]
        EMB1_TASK["task.md"]
        EMB1_SAMPLES["samples/"]
        EMB1_FW["samples/firmware.bin"]
    end
    
    subgraph CAR["car_demo/"]
        CAR_TASK["task.md"]
        CAR_SAMPLES["samples/"]
        CAR_FW["samples/firmware.bin"]
    end
    
    TASKS --> HELLO
    TASKS --> LICENSE
    TASKS --> CRYPTO
    TASKS --> EMB1
    TASKS --> CAR
    
    HELLO --> HELLO_TASK
    HELLO --> HELLO_SAMPLES
    HELLO_SAMPLES --> HELLO_BIN
    HELLO_SAMPLES --> HELLO_ARMv7
    
    LICENSE --> LICENSE_TASK
    LICENSE --> LICENSE_SAMPLES
    LICENSE_SAMPLES --> LICENSE_BIN
    LICENSE_SAMPLES --> LICENSE_ARMv7
    LICENSE_SAMPLES --> LICENSE_SRC
    
    CRYPTO --> CRYPTO_TASK
    CRYPTO --> CRYPTO_SAMPLES
    CRYPTO_SAMPLES --> CRYPTO_BIN
    CRYPTO_SAMPLES --> CRYPTO_SRC
    
    EMB1 --> EMB1_TASK
    EMB1 --> EMB1_SAMPLES
    EMB1_SAMPLES --> EMB1_FW
    
    CAR --> CAR_TASK
    CAR --> CAR_SAMPLES
    CAR_SAMPLES --> CAR_FW
```

Sources: [README.md:52-56]()

### Architecture Variants

Most tasks provide binaries in multiple architectures to accommodate different analysis tools:

- **AArch64** (default): All tasks include AArch64 binaries, supported by Ghidra and Binary Ninja Licensed
- **ARMv7** (`*.armv7` files): Many tasks include ARMv7 companion binaries for Binary Ninja Free, which does not support AArch64

The Docker environment ([Container Service Definition](#3.2)) supports execution of both architectures via binfmt handlers configured by [docker_run.sh](#3.1).

Sources: [README.md:47](), [README.md:38]()

## Complete Task Catalog

The workshop includes 15 tasks organized by topic and difficulty. The table below provides an at-a-glance reference for all available exercises.

| Task Name | Directory | Architecture | Difficulty | Primary Topic |
|-----------|-----------|--------------|------------|---------------|
| `hello_world` | `tasks/hello_world/` | AArch64, ARMv7 | Entry | ELF analysis, tool introduction |
| `license_check` | `tasks/license_check/` | AArch64, ARMv7 | Basic | Hardcoded secrets, patching |
| `game` | `tasks/game/` | AArch64, ARMv7 | Basic | Game logic, trial mode bypass |
| `keygenning_1` | `tasks/keygenning_1/` | AArch64, ARMv7 | Intermediate | Serial validation, keygen writing |
| `keygenning_2` | `tasks/keygenning_2/` | AArch64, ARMv7 | Intermediate | Salts, keys, hex encoding |
| `string_encryption` | `tasks/string_encryption/` | AArch64, ARMv7 | Intermediate | String decryption, static recovery |
| `mirai` | `tasks/mirai/` | AArch64, ARMv7 | Intermediate | Malware triage, obfuscated strings |
| `embedded_linux_1` | `tasks/embedded_linux_1/` | Filesystem | Firmware | Unpacking, exploration, login cracking |
| `embedded_linux_2` | `tasks/embedded_linux_2/` | Filesystem | Firmware | Hidden binary discovery |
| `car_demo` | `tasks/car_demo/` | Bare-metal | Firmware | Architecture ID, memory map, MCU ID |
| `iot_diag` | `tasks/iot_diag/` | Bare-metal | Firmware | Memory layout, diagnostics unlock |
| `crypto_detection` | `tasks/crypto_detection/` | AArch64 | Advanced | EVP AES calls, key/IV recovery |
| `license_check_anti_patching` | `tasks/license_check_anti_patching/` | AArch64, ARMv7 | Advanced | Code checksumming, CRC bypass |
| `fibonacci_obfuscation` | `tasks/fibonacci_obfuscation/` | AArch64, ARMv7 | Advanced | Control flow obfuscation, VM |

Sources: [README.md:59-86]()

## Recommended Learning Progression

While tasks are independent and can be attempted in any order, the recommended sequence below gradually introduces concepts and builds upon previously learned techniques.

### Progression Pathway Diagram

```mermaid
flowchart TD
    START(["Workshop Start"]) --> SETUP["Environment Setup"]
    
    SETUP --> PHASE1["Phase 1: Introduction"]
    
    subgraph INTRO [" "]
        T1["tasks/hello_world/<br/>ELF basics<br/>Ghidra/Binary Ninja"]
    end
    
    PHASE1 --> INTRO
    INTRO --> PHASE2["Phase 2: Basic Reverse Engineering"]
    
    subgraph BASIC [" "]
        T2["tasks/license_check/<br/>Hardcoded secrets<br/>Patching"]
        T3["tasks/game/<br/>Game logic<br/>Trial mode bypass"]
    end
    
    PHASE2 --> BASIC
    BASIC --> PHASE3["Phase 3: Intermediate Techniques"]
    
    subgraph INTER [" "]
        T4["tasks/keygenning_1/<br/>License validation<br/>Keygen writing"]
        T5["tasks/keygenning_2/<br/>Salts/keys<br/>Hex encoding"]
        T6["tasks/string_encryption/<br/>String decryption<br/>Static recovery"]
        T7["tasks/mirai/<br/>Malware triage<br/>Obfuscated strings"]
    end
    
    PHASE3 --> INTER
    INTER --> SPLIT{{"Choose Track"}}
    
    SPLIT --> TRACK_FW["Track A: Firmware Analysis"]
    SPLIT --> TRACK_ADV["Track B: Advanced Topics"]
    
    subgraph FIRMWARE [" "]
        T8["tasks/embedded_linux_1/<br/>Firmware unpacking<br/>Login cracking"]
        T9["tasks/embedded_linux_2/<br/>Hidden binary<br/>Embedded analysis"]
        T10["tasks/car_demo/<br/>Bare-metal<br/>Memory map"]
        T11["tasks/iot_diag/<br/>Bare-metal<br/>Diagnostics unlock"]
    end
    
    subgraph ADVANCED [" "]
        T12["tasks/crypto_detection/<br/>EVP AES calls<br/>Key/IV recovery"]
        T13["tasks/license_check_anti_patching/<br/>CRC guards<br/>Anti-patch bypass"]
        T14["tasks/fibonacci_obfuscation/<br/>Control flow obfuscation<br/>VM analysis"]
    end
    
    TRACK_FW --> FIRMWARE
    TRACK_ADV --> ADVANCED
    
    FIRMWARE --> END(["Complete"])
    ADVANCED --> END
```

Sources: [README.md:50-86]()

### Phase Descriptions

**Phase 1: Introduction** - Entry-level task introducing ELF file structure, metadata analysis, and reverse engineering tools (Ghidra, Binary Ninja). Students learn to use `file`, `strings`, `readelf`, `objdump`, and basic disassembly/decompilation.

**Phase 2: Basic Reverse Engineering** - Simple cracking tasks involving hardcoded secrets and binary patching. Students learn to identify validation logic, modify code to bypass checks, and understand trial vs. full mode implementations.

**Phase 3: Intermediate Techniques** - More sophisticated challenges requiring keygen development and string decryption. Students reverse license validation algorithms, write serial generators, and identify encrypted string decryptors in malware samples.

**Track A: Firmware Analysis** - Specialized tasks for embedded systems reverse engineering. Students unpack firmware images, explore filesystems, analyze bare-metal binaries, reconstruct memory maps, and identify MCU architectures.

**Track B: Advanced Topics** - Complex challenges involving cryptography detection and anti-analysis techniques. Students locate EVP library calls, recover encryption keys, bypass CRC integrity checks, and normalize heavily obfuscated code.

Sources: [README.md:50-86]()

## Task Characteristics Matrix

Different tasks target different architectures, tools, and skill levels. The following table maps these characteristics for planning learning paths.

### Architecture and Tool Compatibility

| Task | Primary Binary | ARMv7 Variant | Ghidra | Binary Ninja Free | Binary Ninja Licensed |
|------|----------------|---------------|--------|-------------------|----------------------|
| `hello_world` | AArch64 | ✓ | ✓ | ✓ (armv7) | ✓ |
| `license_check` | AArch64 | ✓ | ✓ | ✓ (armv7) | ✓ |
| `game` | AArch64 | ✓ | ✓ | ✓ (armv7) | ✓ |
| `keygenning_1` | AArch64 | ✓ | ✓ | ✓ (armv7) | ✓ |
| `keygenning_2` | AArch64 | ✓ | ✓ | ✓ (armv7) | ✓ |
| `string_encryption` | AArch64 | ✓ | ✓ | ✓ (armv7) | ✓ |
| `mirai` | AArch64 | ✓ | ✓ | ✓ (armv7) | ✓ |
| `embedded_linux_1` | Firmware image | N/A | ✓ | ✓ | ✓ |
| `embedded_linux_2` | Firmware image | N/A | ✓ | ✓ | ✓ |
| `car_demo` | Bare-metal | N/A | ✓ | Manual | ✓ |
| `iot_diag` | Bare-metal | N/A | ✓ | Manual | ✓ |
| `crypto_detection` | AArch64 only | ✗ | ✓ | ✗ | ✓ |
| `license_check_anti_patching` | AArch64 | ✓ | ✓ | ✓ (armv7) | ✓ |
| `fibonacci_obfuscation` | AArch64 | ✓ | ✓ | ✓ (armv7) | ✓ |

Sources: [README.md:47](), [README.md:38](), [README.md:57]()

### Difficulty and Time Estimates

| Difficulty Level | Tasks | Estimated Time per Task |
|------------------|-------|-------------------------|
| Entry | `hello_world` | 30-60 minutes |
| Basic | `license_check`, `game` | 45-90 minutes |
| Intermediate | `keygenning_1`, `keygenning_2`, `string_encryption`, `mirai` | 1-2 hours |
| Firmware | `embedded_linux_1`, `embedded_linux_2`, `car_demo`, `iot_diag` | 1.5-3 hours |
| Advanced | `crypto_detection`, `license_check_anti_patching`, `fibonacci_obfuscation` | 2-4 hours |

Time estimates are approximate and vary based on prior experience. Students new to reverse engineering should expect to spend more time on initial tasks while learning tool workflows.

## Task Topic Classification

Tasks can be grouped by the primary reverse engineering concepts they teach. This classification helps students focus on specific skill areas.

**Topic Taxonomy Diagram**

```mermaid
graph TB
    ROOT["Workshop Tasks"]
    
    subgraph FOUNDATIONS ["Foundational Skills"]
        ELF["ELF Analysis"]
        TOOLS["Tool Familiarization"]
        STATIC["Static Analysis"]
    end
    
    subgraph CRACKING ["Software Cracking"]
        PATCH["Binary Patching"]
        VALIDATION["Validation Bypass"]
        KEYGEN["Keygen Development"]
    end
    
    subgraph OBFUSCATION ["Anti-Analysis"]
        STRINGS["String Encryption"]
        INTEGRITY["Integrity Checks"]
        CONTROL["Control Flow Obfuscation"]
    end
    
    subgraph FIRMWARE_TOP ["Firmware"]
        LINUX_FW["Embedded Linux"]
        BAREMETAL["Bare-Metal"]
        UNPACKING["Unpacking/Extraction"]
    end
    
    subgraph CRYPTO_TOP ["Cryptography"]
        DETECTION["Library Detection"]
        PARAM["Parameter Recovery"]
    end
    
    ROOT --> FOUNDATIONS
    ROOT --> CRACKING
    ROOT --> OBFUSCATION
    ROOT --> FIRMWARE_TOP
    ROOT --> CRYPTO_TOP
    
    ELF --> T_HELLO["tasks/hello_world/"]
    TOOLS --> T_HELLO
    STATIC --> T_HELLO
    
    PATCH --> T_LICENSE["tasks/license_check/"]
    PATCH --> T_GAME["tasks/game/"]
    PATCH --> T_ANTI["tasks/license_check_anti_patching/"]
    
    VALIDATION --> T_LICENSE
    VALIDATION --> T_GAME
    VALIDATION --> T_KEYGEN1["tasks/keygenning_1/"]
    VALIDATION --> T_KEYGEN2["tasks/keygenning_2/"]
    
    KEYGEN --> T_KEYGEN1
    KEYGEN --> T_KEYGEN2
    
    STRINGS --> T_STRING["tasks/string_encryption/"]
    STRINGS --> T_MIRAI["tasks/mirai/"]
    
    INTEGRITY --> T_ANTI
    
    CONTROL --> T_FIB["tasks/fibonacci_obfuscation/"]
    
    LINUX_FW --> T_EMB1["tasks/embedded_linux_1/"]
    LINUX_FW --> T_EMB2["tasks/embedded_linux_2/"]
    
    BAREMETAL --> T_CAR["tasks/car_demo/"]
    BAREMETAL --> T_IOT["tasks/iot_diag/"]
    
    UNPACKING --> T_EMB1
    UNPACKING --> T_EMB2
    
    DETECTION --> T_CRYPTO["tasks/crypto_detection/"]
    PARAM --> T_CRYPTO
```

Sources: [README.md:3-11](), [README.md:59-86]()

## Third-Party Content and Licensing

Three tasks contain externally sourced materials that are **excluded from GPL-2.0 licensing** and provided for analysis/education only, without redistribution rights:

| Task Directory | Content Type | License Status |
|----------------|--------------|----------------|
| `tasks/mirai/samples/` | Real malware sample | Third-party, no redistribution |
| `tasks/embedded_linux_1/samples/` | Real firmware image | Third-party, no redistribution |
| `tasks/embedded_linux_2/samples/` | Real firmware image | Third-party, no redistribution |

Students may use these materials locally for educational and analysis purposes. Subdirectories may contain their own LICENSE files that take precedence. See [Licensing and Legal](#5) for complete details.

Sources: [README.md:88-98]()

## Execution Environment Requirements

All tasks require the Docker-based ARM execution environment described in [Docker Infrastructure](#3). The container provides:

- **AArch64 runtime**: Native execution via binfmt handlers
- **ARMv7 runtime**: armhf dynamic loader and libraries, binfmt support
- **Analysis tools**: GNU Binutils (`objdump`, `readelf`), Binwalk, cross-compilation toolchain
- **Security tools**: John the Ripper, password wordlists

Start the environment by executing `./docker_run.sh` from the repository root. The container mounts the current directory at `/work`, providing access to all task directories and samples.

For static analysis, install [Ghidra](https://ghidra-sre.org) or [Binary Ninja](https://binary.ninja/free/) on the host system as described in [Prerequisites and Tool Installation](#2.1). These graphical tools are not included in the container.

Sources: [README.md:27-48]()

## Task File References

The following table maps task names to their file paths for quick navigation:

| Task | Task Description | Sample Binaries | Source Code |
|------|------------------|-----------------|-------------|
| `hello_world` | `tasks/hello_world/task.md` | `tasks/hello_world/samples/` | - |
| `license_check` | `tasks/license_check/task.md` | `tasks/license_check/samples/` | `tasks/license_check/samples/license_check.c` |
| `game` | `tasks/game/task.md` | `tasks/game/samples/` | - |
| `keygenning_1` | `tasks/keygenning_1/task.md` | `tasks/keygenning_1/samples/` | - |
| `keygenning_2` | `tasks/keygenning_2/task.md` | `tasks/keygenning_2/samples/` | - |
| `string_encryption` | `tasks/string_encryption/task.md` | `tasks/string_encryption/samples/` | - |
| `mirai` | `tasks/mirai/task.md` | `tasks/mirai/samples/` | - |
| `embedded_linux_1` | `tasks/embedded_linux_1/task.md` | `tasks/embedded_linux_1/samples/` | - |
| `embedded_linux_2` | `tasks/embedded_linux_2/task.md` | `tasks/embedded_linux_2/samples/` | - |
| `car_demo` | `tasks/car_demo/task.md` | `tasks/car_demo/samples/` | - |
| `iot_diag` | `tasks/iot_diag/task.md` | `tasks/iot_diag/samples/` | - |
| `crypto_detection` | `tasks/crypto_detection/task.md` | `tasks/crypto_detection/samples/` | `tasks/crypto_detection/samples/aes_detect.c` |
| `license_check_anti_patching` | `tasks/license_check_anti_patching/task.md` | `tasks/license_check_anti_patching/samples/` | - |
| `fibonacci_obfuscation` | `tasks/fibonacci_obfuscation/task.md` | `tasks/fibonacci_obfuscation/samples/` | - |

All task directories follow the pattern `tasks/<task_name>/` with standardized subdirectory structure.

Sources: [README.md:52-56](), [README.md:59-86]()

---

# Page: Introduction: ELF Basics

# Introduction: ELF Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section introduces the foundational concepts required for analyzing compiled ARM binaries distributed in the Executable and Linkable Format (ELF). The material covered here applies to all subsequent workshop tasks, as every binary sample in this repository is an ELF file targeting either AArch64 or ARMv7 architectures.

This section provides an overview of ELF structure, analysis tooling, and the introductory `hello_world` task. For detailed step-by-step instructions on analyzing the hello_world binary, see [Hello World Task](#4.1.1). For more advanced reverse engineering techniques, see [Basic Reverse Engineering](#4.2) and subsequent sections.

**Sources:** [README.md:1-99]()

---

## ELF Format Overview

The Executable and Linkable Format (ELF) is the standard binary format for executable files, object code, shared libraries, and core dumps on Linux and other Unix-like systems. Every task binary in this workshop is delivered as an ELF file, making understanding this format essential.

### ELF Structure Components

An ELF file consists of several key structures that can be inspected without disassembly:

| Component | Purpose | Analysis Value |
|-----------|---------|----------------|
| **ELF Header** | Identifies file type, architecture, entry point | Confirms target architecture (AArch64 vs ARMv7), validates file integrity |
| **Program Headers** | Defines memory segments for loading | Shows runtime memory layout, segment permissions (RWX) |
| **Section Headers** | Organizes code and data into logical sections | Locates code (`.text`), strings (`.rodata`), symbols, debug info |
| **Symbol Tables** | Maps names to addresses (if not stripped) | Reveals function names, global variables, imported libraries |
| **String Tables** | Stores string literals and symbol names | Identifies hardcoded strings, error messages, function names |
| **Dynamic Section** | Lists shared library dependencies | Shows which libraries the binary requires (`libc.so`, `libssl.so`, etc.) |

**Sources:** [README.md:5-5](), [README.md:59-59]()

---

### ELF File Structure Diagram

```mermaid
graph TB
    ELF["ELF Binary File"]
    
    subgraph "File Header"
        MAGIC["Magic Number<br/>0x7f 45 4c 46"]
        CLASS["Class<br/>32-bit / 64-bit"]
        ARCH["Machine Type<br/>EM_AARCH64 / EM_ARM"]
        ENTRY["Entry Point Address"]
    end
    
    subgraph "Program Headers (Runtime View)"
        PHDR_LOAD1["LOAD Segment 1<br/>R-X: .text, .rodata"]
        PHDR_LOAD2["LOAD Segment 2<br/>RW-: .data, .bss"]
        PHDR_DYN["DYNAMIC Segment<br/>Shared library info"]
        PHDR_INTERP["INTERP Segment<br/>Path to dynamic linker"]
    end
    
    subgraph "Section Headers (Linking View)"
        SECT_TEXT[".text Section<br/>Executable code"]
        SECT_RODATA[".rodata Section<br/>Read-only strings"]
        SECT_DATA[".data Section<br/>Initialized globals"]
        SECT_BSS[".bss Section<br/>Uninitialized data"]
        SECT_SYMTAB[".symtab Section<br/>Symbol table"]
        SECT_DYNSYM[".dynsym Section<br/>Dynamic symbols"]
        SECT_STRTAB[".strtab Section<br/>String table"]
    end
    
    ELF --> MAGIC
    ELF --> CLASS
    ELF --> ARCH
    ELF --> ENTRY
    
    ELF --> PHDR_LOAD1
    ELF --> PHDR_LOAD2
    ELF --> PHDR_DYN
    ELF --> PHDR_INTERP
    
    ELF --> SECT_TEXT
    ELF --> SECT_RODATA
    ELF --> SECT_DATA
    ELF --> SECT_BSS
    ELF --> SECT_SYMTAB
    ELF --> SECT_DYNSYM
    ELF --> SECT_STRTAB
    
    PHDR_LOAD1 -.->|"Contains"| SECT_TEXT
    PHDR_LOAD1 -.->|"Contains"| SECT_RODATA
    PHDR_LOAD2 -.->|"Contains"| SECT_DATA
    PHDR_LOAD2 -.->|"Contains"| SECT_BSS
```

**Sources:** [README.md:59-59]()

---

## ELF Analysis Tool Ecosystem

The workshop provides multiple complementary tools for ELF analysis, each serving different purposes. These tools are categorized by where they execute and what type of analysis they perform.

### Tool Categories

#### Container-Based Command-Line Tools

The Docker environment [Dockerfile:1-99]() provides native Linux utilities pre-installed:

| Tool | Binary Path | Primary Function | Output Format |
|------|-------------|------------------|---------------|
| `file` | `/usr/bin/file` | Identifies file type and architecture | Human-readable text |
| `strings` | `/usr/bin/strings` | Extracts printable ASCII/Unicode sequences | Plain text list |
| `readelf` | `/usr/bin/readelf` | Displays ELF headers, sections, symbols | Structured text |
| `objdump` | `/usr/bin/objdump` | Disassembles code, shows sections | Assembly listing |
| `binwalk` | `/usr/bin/binwalk` | Scans for embedded files/signatures | Detection report |

#### Host-Based Graphical Disassemblers

These tools must be installed on the host machine [README.md:40-47]():

| Tool | AArch64 Support | ARMv7 Support | Decompiler | License |
|------|-----------------|---------------|------------|---------|
| **Ghidra** | Yes | Yes | Yes | Free (Open Source) |
| **Binary Ninja Free** | **No** | Yes | Limited | Free (Community) |
| **Binary Ninja Licensed** | Yes | Yes | Full | Commercial |

**Sources:** [README.md:27-38](), [README.md:40-47](), [Dockerfile:1-99]()

---

### Tool Analysis Pipeline

```mermaid
graph LR
    subgraph "Binary Samples (tasks/hello_world/samples/)"
        BIN_A64["hello_world.aarch64<br/>(AArch64 ELF)"]
        BIN_A32["hello_world.armv7<br/>(ARMv7 ELF)"]
    end
    
    subgraph "Container Tools (/usr/bin/)"
        FILE_CMD["file<br/>Type identification"]
        STRINGS_CMD["strings<br/>String extraction"]
        READELF_CMD["readelf<br/>Header analysis"]
        OBJDUMP_CMD["objdump<br/>Disassembly"]
    end
    
    subgraph "Host Tools (Student's Machine)"
        GHIDRA_TOOL["Ghidra<br/>Full analysis<br/>Both architectures"]
        BINJA_FREE["Binary Ninja Free<br/>ARMv7 only"]
        BINJA_FULL["Binary Ninja Licensed<br/>Both architectures"]
    end
    
    subgraph "Analysis Outputs"
        META["Metadata<br/>Architecture, entry point,<br/>shared libraries"]
        STRS["String Catalog<br/>Hardcoded text,<br/>error messages"]
        SYMS["Symbol Information<br/>Function names,<br/>imports/exports"]
        CODE["Disassembly/Decompilation<br/>Control flow,<br/>pseudocode"]
    end
    
    BIN_A64 --> FILE_CMD
    BIN_A64 --> STRINGS_CMD
    BIN_A64 --> READELF_CMD
    BIN_A64 --> OBJDUMP_CMD
    BIN_A64 --> GHIDRA_TOOL
    BIN_A64 --> BINJA_FULL
    
    BIN_A32 --> FILE_CMD
    BIN_A32 --> STRINGS_CMD
    BIN_A32 --> READELF_CMD
    BIN_A32 --> OBJDUMP_CMD
    BIN_A32 --> GHIDRA_TOOL
    BIN_A32 --> BINJA_FREE
    BIN_A32 --> BINJA_FULL
    
    FILE_CMD --> META
    READELF_CMD --> META
    READELF_CMD --> SYMS
    STRINGS_CMD --> STRS
    OBJDUMP_CMD --> CODE
    GHIDRA_TOOL --> CODE
    GHIDRA_TOOL --> SYMS
    BINJA_FREE --> CODE
    BINJA_FULL --> CODE
```

**Sources:** [README.md:40-47](), [README.md:57-59]()

---

## Architecture Considerations

The workshop provides binaries for two ARM architectures, each with distinct characteristics that affect analysis and execution.

### AArch64 vs ARMv7 Comparison

| Aspect | AArch64 (ARM64) | ARMv7 (ARM32) |
|--------|-----------------|---------------|
| **Register Width** | 64-bit (`X0-X30`, `SP`, `PC`) | 32-bit (`R0-R15`, `SP`, `PC`, `LR`) |
| **Instruction Sets** | A64 only (fixed-width) | ARM (32-bit), Thumb (16-bit), Thumb-2 (mixed) |
| **File Extension Convention** | `.aarch64` | `.armv7` |
| **Default Architecture** | Yes - all tasks include AArch64 binary | Optional - provided for Binary Ninja Free compatibility |
| **Docker Execution** | Native on ARM64 hosts, QEMU emulation on x86_64 | Requires `armhf` runtime + binfmt handler |
| **Ghidra Support** | Full support | Full support |
| **Binary Ninja Free** | **Not supported** | Supported |
| **Binary Ninja Licensed** | Supported | Supported |

### Execution Environment

The Docker container [compose.yaml:1-99]() is configured with `platform: "linux/arm64"`, meaning:

- On **ARM64 hosts** (Apple Silicon, ARM servers): Native execution, no emulation overhead
- On **x86_64 hosts** (Intel/AMD): QEMU user-mode emulation via binfmt handlers [docker_run.sh:1-99]()

Both AArch64 and ARMv7 binaries can execute within the same container through the binfmt registration performed by `docker_run.sh` [README.md:38-38]().

**Sources:** [README.md:35-38](), [README.md:47-47](), [README.md:57-57]()

---

### Binary Naming and Tool Compatibility

```mermaid
graph TD
    TASK["tasks/hello_world/samples/"]
    
    BIN_A64["hello_world.aarch64"]
    BIN_A32["hello_world.armv7"]
    
    TASK --> BIN_A64
    TASK --> BIN_A32
    
    subgraph "Analysis Tool Routing"
        GHIDRA["Ghidra<br/>Recommended"]
        BN_FREE["Binary Ninja Free<br/>Requires .armv7"]
        BN_LIC["Binary Ninja Licensed"]
    end
    
    BIN_A64 -->|"64-bit ARM analysis"| GHIDRA
    BIN_A64 -->|"64-bit ARM analysis"| BN_LIC
    BIN_A64 -.->|"NOT SUPPORTED"| BN_FREE
    
    BIN_A32 -->|"32-bit ARM analysis"| GHIDRA
    BIN_A32 -->|"32-bit ARM analysis"| BN_FREE
    BIN_A32 -->|"32-bit ARM analysis"| BN_LIC
    
    subgraph "Docker Container (linux/arm64)"
        EXEC_A64["AArch64 Execution<br/>via binfmt_misc"]
        EXEC_A32["ARMv7 Execution<br/>via armhf runtime + binfmt"]
    end
    
    BIN_A64 -->|"Runtime testing"| EXEC_A64
    BIN_A32 -->|"Runtime testing"| EXEC_A32
```

**Sources:** [README.md:47-47](), [README.md:57-57]()

---

## Learning Objectives

Upon completing the ELF Basics section, students will be able to:

1. **Identify ELF file properties** using `file`, `readelf`, and ELF header inspection
2. **Extract static information** from binaries without execution:
   - Hardcoded strings via `strings` command
   - Function names and symbols via `readelf -s` or disassembler symbol tables
   - Shared library dependencies via `readelf -d` or `ldd` (if available)
3. **Differentiate between architectures** (AArch64 vs ARMv7) and select appropriate analysis tools
4. **Navigate disassemblers** (Ghidra or Binary Ninja) to locate entry points, identify functions, and view decompiled pseudocode
5. **Correlate static analysis with runtime behavior** by executing binaries in the Docker environment and comparing observed output with discovered strings/logic

### Workflow Integration

The skills learned here apply to every subsequent task in the workshop. The general analysis pattern established is:

```mermaid
flowchart TD
    START["Receive binary sample<br/>(e.g., tasks/*/samples/*.aarch64)"]
    
    META_PHASE["Phase 1: Metadata Collection"]
    META_FILE["Run: file <binary>"]
    META_READELF["Run: readelf -h <binary>"]
    META_STRINGS["Run: strings <binary>"]
    
    START --> META_PHASE
    META_PHASE --> META_FILE
    META_PHASE --> META_READELF
    META_PHASE --> META_STRINGS
    
    STATIC_PHASE["Phase 2: Static Analysis"]
    LOAD_DISASM["Load in Ghidra/Binary Ninja"]
    FIND_ENTRY["Locate entry point / main()"]
    ANALYZE_CODE["Analyze control flow & data"]
    
    META_PHASE --> STATIC_PHASE
    STATIC_PHASE --> LOAD_DISASM
    LOAD_DISASM --> FIND_ENTRY
    FIND_ENTRY --> ANALYZE_CODE
    
    DYNAMIC_PHASE["Phase 3: Dynamic Verification"]
    EXEC_CONTAINER["Execute in Docker container"]
    OBSERVE_OUTPUT["Observe runtime behavior"]
    CORRELATE["Correlate with static findings"]
    
    STATIC_PHASE --> DYNAMIC_PHASE
    DYNAMIC_PHASE --> EXEC_CONTAINER
    EXEC_CONTAINER --> OBSERVE_OUTPUT
    OBSERVE_OUTPUT --> CORRELATE
    
    SOLUTION["Solution: Extract flag/secret,<br/>patch binary, write keygen, etc."]
    
    CORRELATE --> SOLUTION
```

**Sources:** [README.md:50-86]()

---

## Task Structure

Each task in this workshop, starting with `hello_world`, follows a consistent directory structure:

```
tasks/<task_name>/
├── samples/          # Binary files and optionally source code
│   ├── *.aarch64    # AArch64 binary (all tasks)
│   ├── *.armv7      # ARMv7 binary (most tasks, for Binary Ninja Free)
│   └── *.c          # Source code (some tasks, for reference)
└── task.md          # Assignment instructions and hints
```

The `samples/` directory contains the analysis targets, while `task.md` provides:
- Learning objectives for that specific task
- Step-by-step instructions
- Expected outputs or flags to extract
- Hints for common stumbling points

**Sources:** [README.md:52-55]()

---

## Next Steps

This overview establishes the foundational knowledge for ELF binary analysis. The next page, [Hello World Task](#4.1.1), provides a complete hands-on walkthrough of applying these concepts to the `tasks/hello_world/` exercise, including:

- Detailed command-line examples for each tool
- Screenshot-equivalent descriptions of Ghidra/Binary Ninja workflows
- Expected outputs at each analysis step
- How to execute the binary and verify findings

For tasks involving more complex reverse engineering challenges beyond basic ELF inspection, see [Basic Reverse Engineering](#4.2) and subsequent sections.

**Sources:** [README.md:59-86]()

---

# Page: Hello World Task

# Hello World Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/hello_world/samples/hello_world.armv7](tasks/hello_world/samples/hello_world.armv7)
- [tasks/hello_world/task.md](tasks/hello_world/task.md)
- [tasks/keygenning_1/samples/keygenning.armv7](tasks/keygenning_1/samples/keygenning.armv7)

</details>



## Purpose and Scope

This page documents the `hello_world` task, the introductory exercise in the workshop's "ELF Basics" section. This task teaches students fundamental binary analysis techniques using command-line tools and introduces graphical reverse engineering environments (Ghidra and Binary Ninja). It serves as the foundation for all subsequent workshop tasks by establishing core skills in ELF file analysis, symbol table interpretation, and disassembly navigation.

For information about setting up the workshop environment required to complete this task, see [Getting Started](#2). For details on the specific reverse engineering tools mentioned in this task, see [Prerequisites and Tool Installation](#2.1).

**Sources:** [tasks/hello_world/task.md:1-63]()

## Learning Objectives

The hello_world task progressively builds competency across three analysis domains:

| Domain | Skills Developed | Task Steps |
|--------|-----------------|------------|
| **Metadata Extraction** | File type identification, string analysis, import/export tables, ELF headers, build metadata | Steps 1-10 |
| **Symbol-Based Analysis** | Function disassembly, control flow understanding, calling conventions | Steps 11-12 |
| **Symbol-Independent Analysis** | Working with stripped binaries, pattern recognition, tool-based recovery | Steps 13-14 |
| **Unified RE Tools** | Ghidra and Binary Ninja workflows, decompilation, cross-referencing | Steps 15-16 |

**Sources:** [tasks/hello_world/task.md:3-62]()

## Task Structure and Workflow

The task follows a structured progression from simple metadata extraction to sophisticated tool-based analysis:

```mermaid
flowchart TD
    START["Student receives hello_world binary"]
    
    subgraph PHASE1["Phase 1: Command-Line Metadata Analysis"]
        FILE["file command<br/>Architecture identification"]
        STRINGS["strings command<br/>Extract readable text"]
        READELF_W["readelf -Ws<br/>Symbol table & imports"]
        READELF_L["readelf -l<br/>Program headers & INTERP"]
        READELF_H["readelf -h<br/>ELF header & entry point"]
        READELF_S["readelf -S<br/>Section headers"]
        READELF_D["readelf -d<br/>Dynamic section"]
        READELF_P["readelf -p .comment<br/>Build metadata"]
        XXD["xxd command<br/>Raw section inspection"]
    end
    
    subgraph PHASE2["Phase 2: Disassembly with Symbols"]
        OBJDUMP_MAIN["objdump -d --disassemble=main<br/>Disassemble main function"]
        OBJDUMP_COMPUTE["objdump -d --disassemble=compute<br/>Disassemble compute function"]
    end
    
    subgraph PHASE3["Phase 3: Stripped Binary Analysis"]
        STRIP["strip command<br/>Remove symbols"]
        COMPARE["Compare symbol tables<br/>before/after stripping"]
        OBJDUMP_TEXT["objdump -d -j .text<br/>Disassemble entire .text section"]
        IDENTIFY["Manual function identification<br/>by PLT references"]
    end
    
    subgraph PHASE4["Phase 4: Unified RE Tools"]
        GHIDRA["Ghidra Analysis<br/>Import, analyze, decompile"]
        BINJA["Binary Ninja Analysis<br/>Use .armv7 for Free version"]
        COMPARE_TOOLS["Compare workflows<br/>& decompiler output"]
    end
    
    START --> PHASE1
    FILE --> STRINGS
    STRINGS --> READELF_W
    READELF_W --> READELF_L
    READELF_L --> READELF_H
    READELF_H --> READELF_S
    READELF_S --> XXD
    XXD --> READELF_D
    READELF_D --> READELF_P
    
    PHASE1 --> PHASE2
    OBJDUMP_MAIN --> OBJDUMP_COMPUTE
    
    PHASE2 --> PHASE3
    STRIP --> COMPARE
    COMPARE --> OBJDUMP_TEXT
    OBJDUMP_TEXT --> IDENTIFY
    
    PHASE3 --> PHASE4
    GHIDRA --> BINJA
    BINJA --> COMPARE_TOOLS
```

**Sources:** [tasks/hello_world/task.md:1-63]()

## Command-Line Tools and Their Roles

The task employs specific Unix utilities to extract different aspects of the ELF binary:

```mermaid
graph TB
    BINARY["hello_world<br/>AArch64 ELF binary"]
    
    subgraph TOOLS["Analysis Tools"]
        FILE_CMD["file<br/>Magic number identification"]
        STRINGS_CMD["strings -a<br/>Printable string extraction"]
        READELF_CMD["readelf<br/>ELF structure parser"]
        OBJDUMP_CMD["objdump<br/>Disassembler"]
        XXD_CMD["xxd<br/>Hex dump utility"]
        STRIP_CMD["strip<br/>Symbol table remover"]
    end
    
    subgraph READELF_FLAGS["readelf Flag Variations"]
        WS["-Ws: Wide symbol table"]
        L["-l: Program headers"]
        H["-h: ELF header"]
        S["-S: Section headers"]
        D["-d: Dynamic section"]
        P["-p: String dump"]
    end
    
    subgraph OBJDUMP_FLAGS["objdump Flag Variations"]
        D_FLAG["-d: Disassemble"]
        T_FLAG["-T: Dynamic symbols"]
        J_FLAG["-j .text: Section filter"]
        DISASM["--disassemble=SYMBOL"]
    end
    
    BINARY --> FILE_CMD
    BINARY --> STRINGS_CMD
    BINARY --> READELF_CMD
    BINARY --> OBJDUMP_CMD
    BINARY --> XXD_CMD
    BINARY --> STRIP_CMD
    
    READELF_CMD --> WS
    READELF_CMD --> L
    READELF_CMD --> H
    READELF_CMD --> S
    READELF_CMD --> D
    READELF_CMD --> P
    
    OBJDUMP_CMD --> D_FLAG
    OBJDUMP_CMD --> T_FLAG
    OBJDUMP_CMD --> J_FLAG
    OBJDUMP_CMD --> DISASM
```

**Sources:** [tasks/hello_world/task.md:5-46]()

## ELF File Structure Explored

The task guides students through a systematic exploration of the ELF file format:

```mermaid
graph LR
    subgraph ELF_FILE["hello_world ELF Structure"]
        MAGIC["ELF Magic<br/>0x7f 'E' 'L' 'F'"]
        
        subgraph HEADERS["Headers"]
            ELF_HEADER["ELF Header<br/>e_type, e_machine,<br/>e_entry, e_phoff"]
            PROG_HEADERS["Program Headers<br/>PT_LOAD, PT_INTERP,<br/>PT_DYNAMIC"]
            SECT_HEADERS["Section Headers<br/>.text, .data, .dynsym,<br/>.dynstr, .comment"]
        end
        
        subgraph SECTIONS["Key Sections"]
            INTERP[".interp<br/>Dynamic loader path"]
            DYNSYM[".dynsym<br/>Dynamic symbol table"]
            DYNSTR[".dynstr<br/>Symbol name strings"]
            TEXT[".text<br/>Executable code"]
            RODATA[".rodata<br/>Read-only data"]
            DYNAMIC[".dynamic<br/>DT_NEEDED entries"]
            COMMENT[".comment<br/>Compiler metadata"]
        end
        
        subgraph SYMBOLS["Symbol Table"]
            MAIN_SYM["main symbol"]
            COMPUTE_SYM["compute symbol"]
            PLT_SYMS["atoi, printf<br/>PLT entries"]
        end
    end
    
    subgraph ANALYSIS_STEPS["Task Step Mapping"]
        STEP1["Step 1: file → e_machine"]
        STEP2["Step 2: strings → .rodata"]
        STEP3["Step 3: readelf -Ws → .dynsym"]
        STEP4["Step 4: readelf -l → PT_INTERP"]
        STEP5["Step 5: readelf -h → e_type"]
        STEP6["Step 6: readelf -h → e_entry"]
        STEP7["Step 7: readelf -S → section offsets"]
        STEP8["Step 8: readelf -d → DT_NEEDED"]
        STEP9["Step 9: readelf -p → .comment"]
        STEP11["Step 11: objdump → main"]
        STEP12["Step 12: objdump → compute"]
    end
    
    MAGIC --> ELF_HEADER
    ELF_HEADER --> PROG_HEADERS
    ELF_HEADER --> SECT_HEADERS
    
    PROG_HEADERS --> INTERP
    SECT_HEADERS --> DYNSYM
    SECT_HEADERS --> DYNSTR
    SECT_HEADERS --> TEXT
    SECT_HEADERS --> RODATA
    SECT_HEADERS --> DYNAMIC
    SECT_HEADERS --> COMMENT
    
    DYNSYM --> MAIN_SYM
    DYNSYM --> COMPUTE_SYM
    DYNSYM --> PLT_SYMS
    
    ELF_HEADER -.-> STEP1
    RODATA -.-> STEP2
    DYNSYM -.-> STEP3
    INTERP -.-> STEP4
    ELF_HEADER -.-> STEP5
    ELF_HEADER -.-> STEP6
    SECT_HEADERS -.-> STEP7
    DYNAMIC -.-> STEP8
    COMMENT -.-> STEP9
    MAIN_SYM -.-> STEP11
    COMPUTE_SYM -.-> STEP12
```

**Sources:** [tasks/hello_world/task.md:5-23]()

## Symbol Stripping and Recovery

Steps 13-14 introduce the challenge of analyzing binaries without symbol information:

```mermaid
sequenceDiagram
    participant Student
    participant Original as hello_world<br/>(with symbols)
    participant Stripped as hello_world_stripped<br/>(no symbols)
    participant Analysis as Analysis Process
    
    Student->>Original: readelf -Ws
    Original-->>Student: Symbol table:<br/>main, compute, atoi@plt, printf@plt
    
    Student->>Student: cp hello_world hello_world_stripped
    Student->>Stripped: strip command
    Note over Stripped: Symbol table removed
    
    Student->>Stripped: readelf -Ws
    Stripped-->>Student: Empty/minimal symbol table
    
    Student->>Stripped: objdump -d --disassemble=main
    Stripped-->>Student: ERROR: Symbol 'main' not found
    
    Student->>Stripped: objdump -d -j .text
    Stripped-->>Student: Complete .text disassembly
    
    Student->>Analysis: Identify functions by:<br/>- PLT call patterns<br/>- Function prologues<br/>- Code structure
    Analysis-->>Student: main at 0xXXXX<br/>compute at 0xYYYY
```

**Sources:** [tasks/hello_world/task.md:33-45]()

## Reverse Engineering Tool Integration

The final phase transitions from command-line utilities to integrated reverse engineering environments:

| Tool | Binary Variant | Architecture Support | Key Features Used |
|------|---------------|---------------------|-------------------|
| **Ghidra** | `hello_world` (AArch64) | Full AArch64 support | Project creation, auto-analysis (AARCH64:LE:64), decompiler, string browser, cross-references |
| **Binary Ninja** | `hello_world.armv7` (ARMv7) | Free: ARMv7 only<br/>Licensed: All | Function navigation, IL/HLIL views, API imports analysis, decompiler comparison |

The task explicitly notes the architecture constraint for Binary Ninja Free users:

```mermaid
flowchart LR
    subgraph BINARIES["Available Binaries"]
        AARCH64["hello_world<br/>AArch64 (64-bit ARM)"]
        ARMV7["hello_world.armv7<br/>ARMv7 (32-bit ARM)"]
    end
    
    subgraph TOOLS["Analysis Tools"]
        GHIDRA_TOOL["Ghidra<br/>Free & Open Source"]
        BINJA_FREE["Binary Ninja Free<br/>Limited architectures"]
        BINJA_FULL["Binary Ninja Licensed<br/>All architectures"]
    end
    
    AARCH64 --> GHIDRA_TOOL
    AARCH64 --> BINJA_FULL
    ARMV7 --> GHIDRA_TOOL
    ARMV7 --> BINJA_FREE
    ARMV7 --> BINJA_FULL
    
    GHIDRA_TOOL -.->|Step 15| ANALYSIS1["Navigate to main/compute<br/>Use decompiler<br/>Compare to source"]
    BINJA_FREE -.->|Step 16| ANALYSIS2["Navigate to main/compute<br/>Use HLIL view<br/>Compare workflows"]
    
    AARCH64 x--x|Not supported| BINJA_FREE
```

**Sources:** [tasks/hello_world/task.md:50-63]()

## Task Deliverables and Assessment

The task is structured around 16 specific questions that require students to:

1. **Extract and report metadata** (Steps 1-10): Architecture, strings, imports, loader, executable type, entry point, section locations, shared libraries, compiler version
2. **Demonstrate disassembly skills** (Steps 11-12): Show disassembly of specific functions using symbols
3. **Work without symbols** (Steps 13-14): Explain the effect of stripping, locate functions by pattern recognition
4. **Use professional tools** (Steps 15-16): Navigate and explain program behavior using Ghidra and Binary Ninja decompilers

The task emphasizes understanding over memorization by requiring students to explain what they observe and justify their analytical choices (e.g., "briefly justify your choice" in Step 14).

**Sources:** [tasks/hello_world/task.md:5-62]()

## Connection to Workshop Progression

This task serves as the foundation for the entire workshop curriculum:

```mermaid
graph TD
    HELLO["4.1.1: Hello World Task<br/>ELF basics, tooling fundamentals"]
    
    subgraph BASIC["4.2: Basic Reverse Engineering"]
        LICENSE["4.2.1: License Check<br/>Uses: strings, readelf, patching"]
        GAME["4.2.2: Game Cracking<br/>Uses: symbol navigation, logic analysis"]
    end
    
    subgraph INTERMEDIATE["4.3: Intermediate Techniques"]
        KEYGEN1["4.3.1: Keygenning 1<br/>Uses: function analysis, algorithm reversal"]
        KEYGEN2["4.3.2: Keygenning 2<br/>Uses: advanced symbol interpretation"]
        STRING_ENC["4.3.3: String Encryption<br/>Uses: .rodata analysis, decryption identification"]
    end
    
    subgraph ADVANCED["4.4: Advanced Topics"]
        CRYPTO["4.4.1: Crypto Detection<br/>Uses: library call identification"]
        ANTI["4.4.2: Anti-Patching<br/>Uses: code integrity analysis"]
        OBFUSC["4.4.3: Obfuscation<br/>Uses: control flow reconstruction"]
    end
    
    HELLO -->|Teaches foundational skills| BASIC
    HELLO -->|Enables| INTERMEDIATE
    HELLO -->|Required for| ADVANCED
    
    HELLO -.->|ELF structure knowledge| LICENSE
    HELLO -.->|Disassembly skills| GAME
    HELLO -.->|Symbol table understanding| KEYGEN1
    HELLO -.->|Tool proficiency| OBFUSC
```

Students who cannot complete the hello_world task will struggle with all subsequent exercises, as this task establishes:
- The vocabulary of ELF analysis (sections, symbols, PLT, GOT)
- The workflow of iterative analysis (metadata → disassembly → decompilation)
- The muscle memory of tool invocation and output interpretation

**Sources:** [tasks/hello_world/task.md:1-3]()

---

# Page: Basic Reverse Engineering

# Basic Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section covers fundamental reverse engineering techniques for extracting hardcoded secrets and performing simple binary modifications. The focus is on analyzing compiled binaries to understand their validation logic, locate embedded credentials, and bypass protection mechanisms through strategic code patching.

The two tasks in this section ([license_check](#4.2.1) and [game](#4.2.2)) demonstrate these techniques on ARMv7 and AArch64 binaries. For introductory material on ELF file structure and tool basics, see [Introduction: ELF Basics](#4.1). For more advanced keygenning techniques that involve recreating validation algorithms, see [Intermediate Techniques](#4.3).

**Sources:** [README.md:61-63]()

---

## Common Objectives in Basic Reverse Engineering

Basic reverse engineering tasks typically involve one or more of the following objectives:

| Objective | Description | Common Techniques |
|-----------|-------------|-------------------|
| **Secret Extraction** | Locate hardcoded credentials, serial numbers, or unlock codes embedded in the binary | String analysis, data section examination, cross-reference tracing |
| **Logic Understanding** | Comprehend how validation or protection mechanisms work | Control flow analysis, conditional branch inspection, decompilation |
| **Bypass Implementation** | Modify the binary to circumvent checks or alter behavior | Instruction patching, conditional jump modification, return value forcing |
| **Behavioral Modification** | Change program features (e.g., trial → full mode) | Feature flag patching, function replacement, data modification |

These objectives are achieved through an iterative process of static analysis (examining the binary without execution) and dynamic analysis (observing runtime behavior in the Docker container).

**Sources:** [README.md:61-63]()

---

## Analysis Workflow

The typical workflow for basic reverse engineering follows a cyclical pattern of observation, analysis, hypothesis formation, and verification.

### Workflow Diagram: Basic Reverse Engineering Process

```mermaid
graph TB
    Start["Binary Sample<br/>(ARMv7 or AArch64)"]
    
    Static1["Initial Static Recon"]
    Static1a["file command<br/>readelf -h<br/>strings output"]
    
    Dynamic1["Runtime Execution"]
    Dynamic1a["./sample in container<br/>Observe behavior<br/>Test inputs"]
    
    Ghidra["Load in Ghidra or<br/>Binary Ninja"]
    
    Analysis["Static Analysis Phase"]
    Analysis1["Locate main function"]
    Analysis2["Find validation logic"]
    Analysis3["Identify hardcoded data"]
    Analysis4["Trace cross-references"]
    
    Hypothesis["Form Hypothesis"]
    Hyp1["Secret value found?"]
    Hyp2["Patch target identified?"]
    
    Patch["Apply Binary Patch"]
    Patch1["Modify instructions"]
    Patch2["Export patched binary"]
    
    Verify["Verification"]
    Verify1["./patched_sample<br/>Test bypass success"]
    
    Success{"Success?"}
    
    Start --> Static1
    Static1 --> Static1a
    Static1a --> Dynamic1
    Dynamic1 --> Dynamic1a
    Dynamic1a --> Ghidra
    
    Ghidra --> Analysis
    Analysis --> Analysis1
    Analysis1 --> Analysis2
    Analysis2 --> Analysis3
    Analysis3 --> Analysis4
    
    Analysis4 --> Hypothesis
    Hypothesis --> Hyp1
    Hypothesis --> Hyp2
    
    Hyp1 --> Verify
    Hyp2 --> Patch
    
    Patch --> Patch1
    Patch1 --> Patch2
    Patch2 --> Verify
    Verify --> Verify1
    Verify1 --> Success
    
    Success -->|No| Analysis
    Success -->|Yes| End["Task Complete"]
```

**Sources:** [README.md:27-48](), [README.md:61-63]()

---

## Technique 1: Extracting Hardcoded Secrets

Hardcoded secrets are credentials, serial numbers, or unlock codes compiled directly into the binary's data sections or instruction stream. These are common in software protection schemes and embedded systems.

### Discovery Methods

| Method | Tool/Command | Purpose | Output Location |
|--------|--------------|---------|-----------------|
| **String Scanning** | `strings sample` | Extract printable ASCII/UTF sequences | stdout |
| **String Scanning** | `strings -el sample` | Extract UTF-16LE sequences | stdout |
| **Disassembler Strings** | Ghidra: Window → Defined Strings | View all strings with addresses and cross-references | Strings window |
| **Data Section Inspection** | `readelf -S sample` | Locate `.rodata`, `.data` sections | Section headers |
| **Cross-Reference Tracing** | Ghidra: Right-click → References → Show References to Address | Find code that uses a string/value | Listing view |

### Common String Storage Patterns

```mermaid
graph LR
    subgraph "Binary Structure"
        Text[".text section<br/>(executable code)"]
        Rodata[".rodata section<br/>(read-only data)"]
        Data[".data section<br/>(initialized data)"]
        Bss[".bss section<br/>(uninitialized)"]
    end
    
    subgraph "String Types"
        Literal["String literals<br/>e.g., 'Enter password:'"]
        Secret["Hardcoded secrets<br/>e.g., 'ABC-123-XYZ'"]
        Config["Configuration values<br/>e.g., '/etc/config'"]
    end
    
    Literal --> Rodata
    Secret --> Rodata
    Secret --> Data
    Config --> Rodata
    
    Text -->|"ldr/adr instructions"| Rodata
    Text -->|"ldr instructions"| Data
```

**Typical Analysis Steps:**

1. **Initial string dump**: Run `strings sample` in the Docker container to get a quick overview
2. **Load in disassembler**: Open binary in Ghidra or Binary Ninja
3. **View organized strings**: Use the Strings window to see all strings with their memory addresses
4. **Identify candidates**: Look for strings that resemble secrets (alphanumeric patterns, specific formats)
5. **Trace usage**: Right-click on a candidate string and select "Show References to Address"
6. **Examine validation**: Follow cross-references to the validation function
7. **Extract secret**: Note the exact value used in comparisons

**Sources:** [README.md:61]()

---

## Technique 2: Binary Patching

Binary patching involves modifying the compiled executable to alter its behavior. Common targets include conditional branches, return values, and feature flags.

### Patch Target Identification

```mermaid
graph TB
    subgraph "Common Patch Targets"
        Branch["Conditional Branches"]
        Branch1["beq, bne, blt, etc.<br/>ARM: 0xXA000XXX"]
        Branch2["cbz, cbnz<br/>Thumb: varies"]
        
        Compare["Comparison Results"]
        Comp1["cmp + conditional branch"]
        Comp2["strcmp/strncmp calls"]
        
        Return["Return Values"]
        Ret1["mov r0, #0<br/>Function returns"]
        
        Flag["Feature Flags"]
        Flag1["Global variables<br/>Trial vs Full mode"]
    end
    
    Branch --> Branch1
    Branch --> Branch2
    
    Compare --> Comp1
    Compare --> Comp2
    
    Return --> Ret1
    
    Flag --> Flag1
    
    subgraph "Patch Strategies"
        NOP["NOP out instructions<br/>ARM: 0xE1A00000<br/>Thumb: 0xBF00"]
        
        Jump["Invert/Modify jumps<br/>beq → b<br/>bne → nop"]
        
        Force["Force return values<br/>mov r0, #1"]
        
        Direct["Direct data modification<br/>Change flag bytes"]
    end
    
    Branch1 --> Jump
    Branch2 --> Jump
    Comp1 --> Jump
    Comp2 --> NOP
    Ret1 --> Force
    Flag1 --> Direct
```

### Patching Workflow in Ghidra

| Step | Action | Ghidra Operation | Notes |
|------|--------|------------------|-------|
| 1 | Locate target instruction | Navigate in Listing window | Use Decompiler to understand context |
| 2 | Enter patch mode | Right-click → Patch Instruction | Opens patch dialog |
| 3 | Modify instruction | Type new assembly or hex | Ghidra validates syntax |
| 4 | Verify change | Review Listing window | Modified bytes shown in red |
| 5 | Export patched binary | File → Export Program | Choose "Binary" format |
| 6 | Set permissions | `chmod +x patched_sample` | In Docker container |
| 7 | Test | `./patched_sample` | Verify bypass works |

### Common Patch Patterns

**Pattern 1: Bypass String Comparison**
- **Original**: `bl strcmp` followed by `cmp r0, #0` and `beq fail_branch`
- **Patch**: Replace `beq` with `b success_branch` or NOP out the entire check

**Pattern 2: Force Success Return**
- **Original**: Validation function returns 0 on failure
- **Patch**: At function entry, insert `mov r0, #1` followed by `bx lr` (return)

**Pattern 3: Invert Conditional Logic**
- **Original**: `cbnz r0, fail_label` (branch if not zero)
- **Patch**: Change to `cbz r0, fail_label` (branch if zero) to invert logic

**Sources:** [README.md:61-63]()

---

## Tool Ecosystem for Basic Tasks

### Multi-Tool Analysis Pipeline

```mermaid
graph TB
    Sample["Binary Sample<br/>license_check or game"]
    
    Container["Docker Container<br/>(linux/arm64 platform)"]
    Container_Tools["Built-in Tools"]
    File["file command"]
    Strings["strings command"]
    Readelf["readelf command"]
    Objdump["objdump command"]
    Runtime["./sample execution"]
    
    Host["Host Machine"]
    Host_Tools["Analysis Tools"]
    Ghidra["Ghidra"]
    Ghidra_F["- Load binary<br/>- Auto-analysis<br/>- Decompiler view<br/>- Patch instruction<br/>- Export binary"]
    
    BinjaFree["Binary Ninja Free"]
    BinjaFree_F["- ARMv7 only<br/>- Load *.armv7<br/>- Decompiler<br/>- Patch bytes<br/>- Save"]
    
    BinjaFull["Binary Ninja Licensed"]
    BinjaFull_F["- ARMv7 + AArch64<br/>- Advanced features<br/>- Full decompiler"]
    
    Sample --> Container
    Container --> Container_Tools
    Container_Tools --> File
    Container_Tools --> Strings
    Container_Tools --> Readelf
    Container_Tools --> Objdump
    Container_Tools --> Runtime
    
    Sample --> Host
    Host --> Host_Tools
    Host_Tools --> Ghidra
    Ghidra --> Ghidra_F
    
    Host_Tools --> BinjaFree
    BinjaFree --> BinjaFree_F
    
    Host_Tools --> BinjaFull
    BinjaFull --> BinjaFull_F
    
    Runtime -.->|"Observe behavior"| Ghidra
    Ghidra -.->|"Export patch"| Runtime
```

**Architecture Compatibility:**

| Binary Type | Docker Container | Ghidra | Binary Ninja Free | Binary Ninja Licensed |
|-------------|------------------|--------|-------------------|----------------------|
| **AArch64** | ✓ (native or QEMU) | ✓ | ✗ | ✓ |
| **ARMv7** (*.armv7) | ✓ (armhf runtime) | ✓ | ✓ | ✓ |

The tasks in this section provide both AArch64 and ARMv7 versions where necessary to ensure compatibility with Binary Ninja Free users.

**Sources:** [README.md:40-48]()

---

## Task Structure and Files

Each basic reverse engineering task follows a standardized directory structure:

```
tasks/<task_name>/
├── samples/
│   ├── <binary>          # Main AArch64 executable
│   ├── <binary>.armv7    # ARMv7 companion (if provided)
│   └── source files      # Sometimes included for reference
└── task.md               # Assignment with instructions and hints
```

### File Locations for Basic RE Tasks

```mermaid
graph TB
    Repo["workshop_firmware_reverse_engineering/"]
    
    Tasks["tasks/"]
    
    License["tasks/license_check/"]
    License_Samples["samples/"]
    License_Binary["license_check"]
    License_Binary_ARMv7["license_check.armv7"]
    License_Task["task.md"]
    
    Game["tasks/game/"]
    Game_Samples["samples/"]
    Game_Binary["game"]
    Game_Binary_ARMv7["game.armv7"]
    Game_Task["task.md"]
    
    Repo --> Tasks
    Tasks --> License
    Tasks --> Game
    
    License --> License_Samples
    License --> License_Task
    License_Samples --> License_Binary
    License_Samples --> License_Binary_ARMv7
    
    Game --> Game_Samples
    Game --> Game_Task
    Game_Samples --> Game_Binary
    Game_Samples --> Game_Binary_ARMv7
```

**Sources:** [README.md:52-56](), [README.md:61-63]()

---

## Tasks in This Section

### Overview Table

| Task | Difficulty | Key Concepts | Primary Technique | Architecture |
|------|-----------|--------------|-------------------|--------------|
| **license_check** ([4.2.1](#4.2.1)) | Beginner | Hardcoded secrets, validation bypass | String extraction, conditional patching | ARMv7/AArch64 |
| **game** ([4.2.2](#4.2.2)) | Beginner | Game logic, feature flags | Logic analysis, mode patching | ARMv7/AArch64 |

### Task Descriptions

**license_check** ([4.2.1](#4.2.1))
- **Objective**: Extract hardcoded serial numbers and bypass license validation
- **Techniques**: String analysis, cross-reference tracing, conditional branch patching
- **Learning Outcomes**: Understand how to locate validation logic, identify comparison targets, and strategically patch to bypass checks

**game** ([4.2.2](#4.2.2))
- **Objective**: Analyze a number-guessing game and crack trial vs. full mode restrictions
- **Techniques**: Game logic reverse engineering, feature flag identification, behavioral modification
- **Learning Outcomes**: Understand program flow, locate mode switches, and modify feature flags to unlock functionality

Both tasks include `task.md` files with step-by-step instructions and progressive hints to guide students through the analysis process.

**Sources:** [README.md:61-63]()

---

## Expected Skill Progression

By completing the tasks in this section, students should be able to:

1. **Navigate disassembler interfaces** (Ghidra Listing view, Decompiler pane, Symbol Tree)
2. **Identify validation functions** through string cross-references and function call graphs
3. **Extract hardcoded credentials** from data sections using multiple techniques
4. **Understand conditional logic** in ARM/Thumb instruction sets (branches, comparisons)
5. **Apply targeted patches** to bypass checks or modify behavior
6. **Verify modifications** through runtime testing in the Docker environment
7. **Document findings** with clear explanations of discovered secrets and patch locations

Students should spend approximately 30-60 minutes per task, depending on prior experience with disassemblers.

**Sources:** [README.md:50-63]()

---

## Recommended Workflow

For maximum learning efficiency when approaching these tasks:

1. **Read task.md completely** before starting analysis
2. **Run the binary first** to understand its normal behavior
3. **Use `strings`** for a quick reconnaissance pass
4. **Load into disassembler** and let auto-analysis complete
5. **Start from main()** and trace execution flow
6. **Follow cross-references** from interesting strings
7. **Document your findings** as you go (function addresses, secret values, patch targets)
8. **Apply patches incrementally** and test after each change
9. **Compare** your approach with hints if stuck

**Next Steps**: After mastering basic reverse engineering, proceed to [Intermediate Techniques](#4.3) for keygenning challenges that require recreating validation algorithms rather than just extracting secrets.

**Sources:** [README.md:50-87]()

---

# Page: License Check Task

# License Check Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/license_check/samples/license_check.armv7](tasks/license_check/samples/license_check.armv7)
- [tasks/license_check/task.md](tasks/license_check/task.md)

</details>



## Purpose and Scope

This document provides technical documentation for the `license_check` task, a basic reverse engineering exercise focused on understanding and bypassing software license validation mechanisms. The task demonstrates fundamental techniques for analyzing hardcoded secrets and modifying binary behavior through patching.

For information about more advanced anti-patching techniques, see [Anti-Patching Techniques Task](#4.4.2). For exercises involving algorithmic serial validation, see [Keygenning 1 Task](#4.3.1) and [Keygenning 2 Task](#4.3.2).

**Sources:** [tasks/license_check/task.md:1-22]()

## Task Overview

The `license_check` task presents a simple program that validates a license key to unlock premium functionality. Students are expected to either recover the valid serial or bypass the validation check entirely using static analysis and/or binary patching techniques.

### Learning Objectives

| Objective | Description |
|-----------|-------------|
| String analysis | Using tools like `strings` to extract embedded data |
| Cross-reference navigation | Following string references to locate validation code |
| Control flow analysis | Understanding conditional branching in license checks |
| Binary patching | Modifying executable code to alter program behavior |
| Tool proficiency | Hands-on experience with Ghidra and Binary Ninja |

**Sources:** [tasks/license_check/task.md:1-5]()

## Binary Architecture and Files

The task provides ARM binaries for analysis:

```mermaid
graph TD
    task["license_check Task"]
    aarch64["license_check (AArch64)"]
    armv7["license_check.armv7 (ARMv7)"]
    
    task --> aarch64
    task --> armv7
    
    aarch64 --> ghidra["Analyzable in Ghidra"]
    aarch64 --> binja_paid["Analyzable in Binary Ninja (Paid)"]
    
    armv7 --> ghidra
    armv7 --> binja_free["Analyzable in Binary Ninja (Free)"]
    
    note1["ARMv7 variant provided for<br/>Binary Ninja Free compatibility"]
    armv7 -.-> note1
```

**Architecture Compatibility**

| File | Architecture | Ghidra Support | Binary Ninja Free | Binary Ninja Paid |
|------|-------------|----------------|-------------------|-------------------|
| `license_check` | AArch64 | ✓ | ✗ | ✓ |
| `license_check.armv7` | ARMv7 | ✓ | ✓ | ✓ |

**Sources:** [tasks/license_check/task.md:13-22](), [tasks/license_check/samples/license_check.armv7:1-8]()

## Program Behavior and Embedded Strings

### Execution Flow

```mermaid
flowchart TD
    start(["Program Start"]) --> prompt["printf('Enter your license key: ')"]
    prompt --> read["scanf('%49s', user_input)"]
    read --> compare["strcmp(user_input, 'ABC123-XYZ789')"]
    compare -->|"result == 0"| success["puts('Access granted! The premium feature is now unlocked.')"]
    compare -->|"result != 0"| failure["puts('Invalid license key. Access denied.')"]
    success --> exit1(["Exit"])
    failure --> abort["abort()"]
    abort --> exit2(["Exit"])
```

### Embedded String Constants

The binary contains the following critical strings that can be identified using `strings` or through disassembly:

| String | Purpose | Location Context |
|--------|---------|------------------|
| `"ABC123-XYZ789"` | Hardcoded valid license key | Used in `strcmp` comparison |
| `"Enter your license key: "` | User prompt | Passed to `printf` |
| `"%49s"` | Format specifier for `scanf` | Limits input to 49 characters |
| `"Access granted! The premium feature is now unlocked."` | Success message | Passed to `puts` on valid key |
| `"Invalid license key. Access denied."` | Failure message | Passed to `puts` on invalid key |

**Sources:** [tasks/license_check/samples/license_check.armv7:7]()

## Solution Approaches

### Approach 1: String Extraction

The simplest solution involves using the `strings` utility to extract printable strings from the binary:

```mermaid
flowchart LR
    binary["license_check.armv7"] --> strings_cmd["strings command"]
    strings_cmd --> output["String output"]
    output --> identify["Identify 'ABC123-XYZ789'"]
    identify --> test["Test key against program"]
    test --> verify["Verify access granted"]
```

**Process:**
1. Run `strings license_check.armv7`
2. Locate the string `ABC123-XYZ789` in output
3. Execute the program and enter the discovered key
4. Observe "Access granted!" message

**Sources:** [tasks/license_check/task.md:5-6]()

### Approach 2: Static Analysis with Ghidra

```mermaid
graph TD
    subgraph "Ghidra Analysis Workflow"
        load["Load license_check into Ghidra"]
        analyze["Auto-analyze binary"]
        strings["Navigate to Defined Strings window"]
        xref["Find 'Access granted!' string"]
        follow["Follow cross-references (XREF)"]
        function["Navigate to validation function"]
        decompile["Review decompiled C code"]
        identify["Identify strcmp call"]
        trace["Trace hardcoded key argument"]
    end
    
    load --> analyze
    analyze --> strings
    strings --> xref
    xref --> follow
    follow --> function
    function --> decompile
    decompile --> identify
    identify --> trace
```

**Analysis Steps:**

1. **Import Binary**: Load binary into Ghidra and allow auto-analysis to complete
2. **Locate Success String**: Search for `"Access granted!"` in the Defined Strings window
3. **Cross-Reference Navigation**: Right-click the string and select "Show References to Address"
4. **Examine Code Context**: Navigate to the function containing the string reference
5. **Identify Comparison**: Locate the `strcmp` function call
6. **Extract Key**: Identify the second argument to `strcmp` which contains `"ABC123-XYZ789"`

**Sources:** [tasks/license_check/task.md:8-11]()

### Approach 3: Static Analysis with Binary Ninja

```mermaid
graph TD
    subgraph "Binary Ninja Analysis Workflow"
        load["Load license_check.armv7 into Binary Ninja"]
        analyze["Wait for analysis completion"]
        strings["View Strings tab"]
        xref_bn["Find 'Access granted!' and view XREF"]
        navigate["Navigate to referencing function"]
        graph["Examine Medium Level IL or High Level IL"]
        strcmp_bn["Locate comparison operation"]
        extract["Extract hardcoded comparison value"]
    end
    
    load --> analyze
    analyze --> strings
    strings --> xref_bn
    xref_bn --> navigate
    navigate --> graph
    graph --> strcmp_bn
    strcmp_bn --> extract
    
    note["Note: Use .armv7 variant for<br/>Binary Ninja Free"]
    load -.-> note
```

**Key Differences from Ghidra:**
- Binary Ninja Free only supports ARMv7, requiring use of `license_check.armv7`
- Multiple IL (Intermediate Language) levels available for analysis
- String cross-references integrated into main view

**Sources:** [tasks/license_check/task.md:13-14]()

### Approach 4: Binary Patching

Binary patching modifies the executable to bypass the license check entirely, eliminating the need to know the valid key.

```mermaid
graph TD
    subgraph "Patching Strategy"
        locate["Locate conditional branch after strcmp"]
        analyze_branch["Analyze branch conditions"]
        
        subgraph "Patch Options"
            nop["NOP out comparison"]
            flip["Flip branch condition"]
            force["Force unconditional jump to success path"]
        end
        
        apply["Apply patch using tool"]
        export["Export patched binary"]
        test["Test execution"]
        verify["Verify bypass works"]
    end
    
    locate --> analyze_branch
    analyze_branch --> nop
    analyze_branch --> flip
    analyze_branch --> force
    nop --> apply
    flip --> apply
    force --> apply
    apply --> export
    export --> test
    test --> verify
```

#### Patching Techniques

**Common Patch Points:**

1. **Conditional Branch Modification**: After the `strcmp` call, a conditional branch determines program flow. Inverting this condition or replacing it with an unconditional branch bypasses validation.

2. **Comparison Result Forcing**: Modify instructions to force the comparison result to always indicate equality.

3. **NOP Injection**: Replace validation code with NOP (No Operation) instructions and jump directly to success path.

**Implementation in Ghidra:**
1. Navigate to the validation function
2. Locate the conditional branch instruction following `strcmp`
3. Right-click instruction → Patch Instruction
4. Modify opcode to change branch behavior
5. File → Export Program → Binary format

**Implementation in Binary Ninja:**
1. Navigate to validation function
2. Right-click on branch instruction
3. Select "Patch" → "Never" (or equivalent for your target)
4. Tools → Save Binary
5. Export modified binary

**Sources:** [tasks/license_check/task.md:16-22]()

## Technical Implementation Details

### Library Dependencies

The binary links against the following shared libraries:

| Library | Version Requirement | Used Functions |
|---------|---------------------|----------------|
| `libc.so.6` | GLIBC_2.4 | `puts`, `printf`, `__isoc99_scanf` |
| `libc.so.6` | GLIBC_2.7 | `strcmp` |
| `libc.so.6` | GLIBC_2.34 | `__libc_start_main`, `__cxa_finalize` |
| `/lib/ld-linux-armhf.so.3` | - | Dynamic linker |

**Sources:** [tasks/license_check/samples/license_check.armv7:7]()

### Function Call Chain

```mermaid
sequenceDiagram
    participant Loader as "ld-linux-armhf"
    participant Main as "main()"
    participant Printf as "printf()"
    participant Scanf as "scanf()"
    participant Strcmp as "strcmp()"
    participant Puts as "puts()"
    participant Abort as "abort()"
    
    Loader->>Main: __libc_start_main()
    Main->>Printf: "Enter your license key: "
    Printf-->>Main: return
    Main->>Scanf: "%49s", &buffer
    Scanf-->>Main: return
    Main->>Strcmp: buffer, "ABC123-XYZ789"
    Strcmp-->>Main: comparison result
    
    alt strcmp returns 0
        Main->>Puts: "Access granted!..."
        Puts-->>Main: return
        Main->>Loader: exit
    else strcmp returns non-zero
        Main->>Puts: "Invalid license key..."
        Puts-->>Main: return
        Main->>Abort: terminate
        Abort->>Loader: exit
    end
```

**Sources:** [tasks/license_check/samples/license_check.armv7:7]()

### Build Information

The binary contains metadata indicating its build environment:

```
Compiler: GCC 14.3.0 (Debian 14.3.0-8)
Build Package: cross-toolchain-base version 77 (amd64)
Target ABI: ARM EABI (aeabi)
Architecture: ARMv7-A
```

**Sources:** [tasks/license_check/samples/license_check.armv7:9]()

## Verification and Testing

After recovering the license key or applying a patch, verify the solution:

1. **Execute the binary** in the Docker container environment
2. **For key recovery**: Enter `ABC123-XYZ789` when prompted
3. **For patching**: Enter any arbitrary string
4. **Expected output**: `"Access granted! The premium feature is now unlocked."`

```mermaid
graph LR
    exec["./license_check.armv7"] --> prompt["Prompt displayed"]
    prompt --> input["Enter key"]
    
    subgraph "Success Criteria"
        input --> valid_key["Input: ABC123-XYZ789"]
        input --> any_key["Input: (anything) with patch"]
        
        valid_key --> success1["Output: Access granted!"]
        any_key --> success2["Output: Access granted!"]
    end
    
    style success1 fill:#90EE90
    style success2 fill:#90EE90
```

**Sources:** [tasks/license_check/task.md:18-19]()

## Related Tasks

This task serves as a foundation for more advanced exercises:

- **[Keygenning 1 Task](#4.3.1)**: Algorithmic license validation requiring keygen development
- **[Keygenning 2 Task](#4.3.2)**: Advanced keygen with salts, keys, and hex encoding
- **[Anti-Patching Techniques Task](#4.4.2)**: Code checksumming and CRC guards that detect patches
- **[Game Cracking Task](#4.2.2)**: Similar workflow applied to game trial/full mode bypass

**Sources:** [tasks/license_check/task.md:1-22]()

---

# Page: Game Cracking Task

# Game Cracking Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/game/samples/game.armv7](tasks/game/samples/game.armv7)
- [tasks/game/task.md](tasks/game/task.md)

</details>



## Purpose and Scope

This page documents the Game Cracking Task, a basic reverse engineering exercise focused on analyzing and modifying a simple number-guessing game binary. The task teaches fundamental concepts of game logic analysis, license key extraction, and binary patching through hands-on manipulation of a trial/full mode system.

For higher-level context on the Basic Reverse Engineering category, see [4.2](#4.2). For more advanced license validation bypass techniques involving anti-patching mechanisms, see [4.4.2](#4.4.2).

**Sources:** [tasks/game/task.md:1-14]()

## Task Objectives

The Game Cracking Task consists of five sequential learning objectives:

| Step | Objective | Skill Focus |
|------|-----------|-------------|
| 1 | Play the game and understand its behavior | Runtime analysis, UI/UX comprehension |
| 2 | Reverse engineer game logic in disassembler | Static analysis, control flow understanding |
| 3 | Extract the full game serial key | String analysis, comparison logic identification |
| 4 | Patch trial mode to increase attempts (3→10) | Binary patching, immediate value modification |
| 5 | Crack the game to always start in full mode | Control flow modification, conditional bypass |

**Sources:** [tasks/game/task.md:3-13]()

## Game Binary Overview

### Binary Architecture

```mermaid
graph TD
    Binary["game.armv7<br/>ARMv7 ELF Binary"]
    
    Binary --> Sections["Binary Sections"]
    Binary --> Imports["External Dependencies"]
    Binary --> Strings["Embedded Strings"]
    
    Sections --> text[".text<br/>Code Segment"]
    Sections --> rodata[".rodata<br/>Read-only Data"]
    Sections --> data[".data<br/>Initialized Data"]
    Sections --> bss[".bss<br/>Uninitialized Data"]
    
    Imports --> libc["libc.so.6"]
    libc --> puts["puts()"]
    libc --> printf["printf()"]
    libc --> scanf["__isoc99_scanf()"]
    libc --> strcmp["strcmp()"]
    libc --> time["__time64()"]
    libc --> srand["srand()"]
    
    Strings --> GameStrings["Game Messages"]
    Strings --> LicenseStrings["License Strings"]
    
    GameStrings --> welcome["Welcome to the number guessing game!"]
    GameStrings --> guess_prompt["Enter your guess: "]
    GameStrings --> too_low["Too low!"]
    GameStrings --> too_high["Too high!"]
    GameStrings --> congrats["Congratulations! You've guessed..."]
    GameStrings --> game_over["Sorry, you've used all your attempts..."]
    
    LicenseStrings --> license_prompt["Enter your license key..."]
    LicenseStrings --> trial_key["TRIAL"]
    LicenseStrings --> full_key["GAMEUNLOCK-2024"]
    LicenseStrings --> full_granted["Full access granted!"]
    LicenseStrings --> trial_mode["Trial mode: You have only..."]
    LicenseStrings --> invalid["Invalid license key. Access denied."]
```

**Title:** Game Binary Structure and Dependencies

The `game.armv7` binary is a 32-bit ARM ELF executable compiled for the ARMv7 architecture, compatible with Binary Ninja Free edition. The binary contains standard ELF sections and depends on standard C library functions for I/O, string comparison, and random number generation.

**Sources:** [tasks/game/samples/game.armv7:1-17](), [tasks/game/task.md:7]()

## Game Execution Flow

```mermaid
flowchart TD
    Start([Program Start]) --> Init["Initialize RNG<br/>srand(__time64())"]
    Init --> LicensePrompt["Display License Prompt<br/>printf(license_prompt)"]
    LicensePrompt --> ReadLicense["Read User Input<br/>scanf('%49s', buffer)"]
    
    ReadLicense --> CheckLicense{"strcmp(buffer,<br/>'GAMEUNLOCK-2024')"}
    
    CheckLicense -->|"== 0"| FullMode["Full Mode Activated<br/>printf(full_granted)<br/>max_attempts = -1"]
    CheckLicense -->|"!= 0"| CheckTrial{"strcmp(buffer,<br/>'TRIAL')"}
    
    CheckTrial -->|"== 0"| TrialMode["Trial Mode Activated<br/>printf(trial_mode)<br/>max_attempts = 3"]
    CheckTrial -->|"!= 0"| InvalidKey["Invalid License<br/>printf(invalid)<br/>abort()"]
    
    FullMode --> GameInit["Generate Random Number<br/>target = rand() % 100 + 1<br/>attempt_count = 0"]
    TrialMode --> GameInit
    
    GameInit --> GameLoop["Game Loop Start"]
    
    GameLoop --> CheckAttempts{"Full Mode OR<br/>attempt_count < max_attempts"}
    CheckAttempts -->|False| GameOver["Game Over<br/>printf(game_over, target)"]
    CheckAttempts -->|True| GetGuess["Prompt for Guess<br/>printf(guess_prompt)<br/>scanf('%d', &guess)"]
    
    GetGuess --> IncAttempt["attempt_count++"]
    
    IncAttempt --> Compare{"Compare guess<br/>to target"}
    Compare -->|"< target"| TooLow["printf(too_low)"]
    Compare -->|"> target"| TooHigh["printf(too_high)"]
    Compare -->|"== target"| Win["printf(congrats,<br/>attempt_count)"]
    
    TooLow --> GameLoop
    TooHigh --> GameLoop
    Win --> End([Program End])
    GameOver --> End
    InvalidKey --> End
```

**Title:** Game Execution Flow with License Validation

This diagram illustrates the complete execution path from program start through license validation to game completion. The critical bifurcation occurs at license validation, where the comparison against hardcoded strings determines the game mode and attempt limit.

**Sources:** [tasks/game/samples/game.armv7:13-17](), [tasks/game/task.md:3-5]()

## License Validation Mechanism

### String Comparison Logic

The game uses a simple but effective license validation system based on `strcmp()` comparisons:

```mermaid
graph LR
    UserInput["User Input Buffer<br/>(49 bytes max)"]
    
    UserInput --> FirstCheck["strcmp() #1"]
    FirstCheck --> Serial["Hardcoded Serial:<br/>'GAMEUNLOCK-2024'"]
    
    FirstCheck -->|"Return 0<br/>(Match)"| FullAccess["Full Mode:<br/>Unlimited attempts"]
    FirstCheck -->|"Return != 0<br/>(No Match)"| SecondCheck["strcmp() #2"]
    
    SecondCheck --> TrialStr["Hardcoded String:<br/>'TRIAL'"]
    SecondCheck -->|"Return 0<br/>(Match)"| TrialAccess["Trial Mode:<br/>Limited to 3 attempts"]
    SecondCheck -->|"Return != 0<br/>(No Match)"| Denied["Access Denied:<br/>abort() called"]
```

**Title:** License Key Validation Decision Tree

The validation logic uses cascading string comparisons to determine access level. The full game serial `GAMEUNLOCK-2024` is embedded in the binary's read-only data section and can be extracted through static string analysis.

**Sources:** [tasks/game/samples/game.armv7:15-16]()

## Reverse Engineering Workflow

### Analysis Tool Selection

Per the task instructions, students should use the ARMv7 variant for Binary Ninja Free compatibility:

| Tool | Architecture Support | Recommendation |
|------|---------------------|----------------|
| Ghidra | AArch64 + ARMv7 | Recommended (supports all variants) |
| Binary Ninja Free | ARMv7 only | Use `game.armv7` binary |
| Binary Ninja Licensed | AArch64 + ARMv7 | Supports all variants |

**Sources:** [tasks/game/task.md:7]()

### Static Analysis Approach

To identify the license validation mechanism:

1. **String Location**: Search for the string `"GAMEUNLOCK-2024"` in the `.rodata` section
2. **Cross-Reference Analysis**: Identify all code references to this string
3. **Function Tracing**: Navigate to the function containing the `strcmp()` call
4. **Control Flow Mapping**: Document the conditional branches following the comparison
5. **Attempt Counter Location**: Find the immediate value `3` used to initialize trial mode attempts

The serial key is hardcoded at a fixed offset in the binary and can be directly read from the `.rodata` section without needing to execute the program.

**Sources:** [tasks/game/task.md:9](), [tasks/game/samples/game.armv7:16]()

## Trial Mode Patching

### Increasing Attempt Limit

```mermaid
graph TD
    Original["Original Binary:<br/>Trial mode sets<br/>max_attempts = 3"]
    
    Original --> Identify["Locate MOV/LDR instruction<br/>loading immediate value 3"]
    
    Identify --> Before["Assembly (Before):<br/>MOV r0, #3<br/>or<br/>LDR r0, [pc, #offset]"]
    
    Before --> Modify["Modify immediate value<br/>or data constant"]
    
    Modify --> After["Assembly (After):<br/>MOV r0, #10<br/>or<br/>Update data value to 10"]
    
    After --> Save["Export patched binary"]
    
    Save --> Test["Execute in Docker container<br/>Verify 10 attempts available"]
```

**Title:** Trial Mode Patch Workflow

The trial attempt limit can be modified by:

1. Identifying the instruction that loads the value `3` into a register
2. Changing the immediate value from `3` to `10` 
3. Recalculating any checksums if present (not applicable in this basic task)
4. Saving the modified binary
5. Testing with `TRIAL` mode to confirm 10 attempts are granted

**Note**: Unlike the anti-patching task ([4.4.2](#4.4.2)), this binary does not implement integrity checks, making direct value modification straightforward.

**Sources:** [tasks/game/task.md:11]()

## Full Mode Crack

### Bypassing License Validation

There are multiple approaches to force full mode activation:

**Approach 1: NOP the abort() call**
- Locate the `abort()` call after invalid license detection
- Replace with NOP instructions
- Fall through to full mode initialization

**Approach 2: Modify comparison result**
- Find the conditional branch after `strcmp()` comparison
- Change the branch condition (e.g., BEQ → B, BNE → B)
- Force execution to the full mode path

**Approach 3: Patch the comparison**
- Modify the `strcmp()` call to always return 0
- Replace with `MOV r0, #0` followed by appropriate branch

```mermaid
graph LR
    Original["Original:<br/>CMP r0, #0<br/>BNE invalid_label"]
    
    Original --> Patched1["Patch Option 1:<br/>CMP r0, #0<br/>B full_mode_label"]
    
    Original --> Patched2["Patch Option 2:<br/>MOV r0, #0<br/>BEQ full_mode_label"]
    
    Original --> Patched3["Patch Option 3:<br/>NOP<br/>NOP<br/>(fall through)"]
```

**Title:** Full Mode Crack Strategies

All approaches achieve the same result: ensuring the full mode code path executes regardless of user input. Students should verify the crack by entering an arbitrary license key and confirming unlimited attempts are granted.

**Sources:** [tasks/game/task.md:13]()

## Verification Steps

After completing each modification:

| Modification | Verification Command | Expected Output |
|--------------|---------------------|-----------------|
| Trial patch (3→10) | Run binary, enter `TRIAL` | "Trial mode" message, 10 guess attempts available |
| Full mode crack | Run binary, enter random string (e.g., `INVALID`) | "Full access granted!" message, unlimited attempts |

Execute the patched binaries within the Docker container environment for ARM emulation:

```bash
# Inside Docker container
./game.armv7_patched
```

**Sources:** [tasks/game/task.md:11-13]()

## Key Learning Outcomes

This task introduces fundamental reverse engineering concepts:

1. **String Analysis**: Locating and extracting embedded strings to discover secrets
2. **Control Flow Understanding**: Mapping conditional branches and execution paths
3. **Binary Patching**: Modifying immediate values and instruction opcodes
4. **Validation Bypass**: Circumventing license checks through multiple techniques
5. **Verification**: Testing modifications to confirm intended behavior

These skills form the foundation for more complex tasks involving obfuscation ([4.4.3](#4.4.3)), anti-patching ([4.4.2](#4.4.2)), and cryptographic validation ([4.4.1](#4.4.1)).

**Sources:** [tasks/game/task.md:1-14]()

---

# Page: Intermediate Techniques

# Intermediate Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section covers intermediate-level reverse engineering tasks that bridge the gap between basic binary analysis and advanced obfuscation/anti-analysis techniques. The three tasks in this category focus on **algorithmic reverse engineering** (understanding and reimplementing validation logic) and **static data recovery** (extracting encrypted strings without runtime execution).

These tasks build upon the foundational skills from [Introduction: ELF Basics](#4.1) and [Basic Reverse Engineering](#4.2), introducing more sophisticated analysis challenges that require deeper understanding of control flow, data transformations, and cryptographic primitives. They prepare students for the complex scenarios encountered in [Advanced Topics](#4.4) and [Firmware Analysis](#4.5).

**Key distinction**: Unlike basic tasks that focus on *finding* hardcoded secrets, intermediate tasks require *understanding* algorithms and *reconstructing* logic to generate valid outputs or decrypt hidden data.

For detailed walkthroughs of individual tasks, see:
- [Keygenning 1 Task](#4.3.1) - Basic serial validation reversal
- [Keygenning 2 Task](#4.3.2) - Advanced keygen with encoding/hashing
- [String Encryption Task](#4.3.3) - Static string decryption

Sources: [README.md:3-11](), [README.md:50-86]()

---

## Task Overview

The intermediate techniques category comprises three distinct challenge types, each rated at importance ★0.61:

| Task | Directory | Primary Skill | Deliverable | Architectures |
|------|-----------|---------------|-------------|---------------|
| **Keygenning 1** | `tasks/keygenning_1/` | Serial validation reversal | Minimal keygen program | ARMv7/AArch64 |
| **Keygenning 2** | `tasks/keygenning_2/` | Complex validation with encoding | Advanced keygen | ARMv7/AArch64 |
| **String Encryption** | `tasks/string_encryption/` | Decryption routine identification | Extracted plaintext strings | ARMv7/AArch64 |

Each task includes a `samples/` directory with target binaries and a `task.md` file with step-by-step instructions and hints.

Sources: [README.md:52-56](), [README.md:65-69]()

---

## Conceptual Progression

### Skill Evolution: From Cracking to Keygen Development

**Diagram: Progression from Basic to Intermediate Techniques**

```mermaid
graph LR
    subgraph "Basic Techniques (4.2)"
        LC["license_check<br/>Find hardcoded serial"]
        GM["game<br/>Patch validation logic"]
    end
    
    subgraph "Intermediate Techniques (4.3)"
        KG1["keygenning_1<br/>Reverse validation algorithm"]
        KG2["keygenning_2<br/>Handle encoding/hashing"]
        SE["string_encryption<br/>Identify decryption routine"]
    end
    
    subgraph "Advanced Topics (4.4)"
        CD["crypto_detection<br/>EVP API backtracking"]
        AP["anti_patching<br/>CRC bypass"]
        OB["obfuscation<br/>Control flow normalization"]
    end
    
    LC -->|"Extract static data"| KG1
    GM -->|"Understand logic"| KG1
    
    KG1 -->|"Add complexity"| KG2
    KG1 -->|"Algorithm understanding"| SE
    KG2 -->|"Cryptographic primitives"| CD
    SE -->|"Function identification"| CD
    
    SE -->|"Static analysis"| OB
    KG2 -->|"Integrity checks"| AP
```

**Key transitions**:
- **Basic → Keygenning**: Move from finding hardcoded values to reverse-engineering algorithmic transformations
- **Keygenning → String Decryption**: Apply algorithm understanding to identify and replicate decryption functions
- **Intermediate → Advanced**: Cryptographic detection and obfuscation bypass build on these foundational analytical skills

Sources: [README.md:59-86]()

---

## Task Categories

### Keygenning (License Generation)

**Definition**: Keygenning involves reverse-engineering software license validation routines to create a program (keygen) that generates valid serial numbers or license keys without access to the original validation server or key database.

#### Keygenning 1: Basic Serial Validation

The first keygenning task ([see detailed guide](#4.3.1)) introduces the fundamental workflow:

1. **Locate validation function** - Identify where user input is checked
2. **Trace validation logic** - Understand the mathematical/string operations performed
3. **Reverse the algorithm** - Determine what inputs produce valid outputs
4. **Implement keygen** - Write a program that generates valid serials

**Typical validation patterns**:
- Character-by-character comparisons
- Checksum/hash verification
- Mathematical constraints (e.g., modulo operations)
- Length requirements

Sources: [README.md:65-65]()

#### Keygenning 2: Advanced Techniques

The second task ([see detailed guide](#4.3.2)) introduces additional complexity:

- **Salts and keys**: Validation uses secret constants combined with user input
- **Hex encoding**: Serial format uses base16 encoding requiring decode/encode steps
- **Multi-stage validation**: Multiple checks that must all pass

This progression teaches students to handle real-world license schemes that incorporate cryptographic primitives beyond simple string matching.

Sources: [README.md:67-67]()

**Diagram: Keygenning Workflow Pattern**

```mermaid
flowchart TD
    START["Binary with license validation<br/>(tasks/keygenning_1 or keygenning_2)"]
    
    EXEC["Execute binary<br/>Observe validation behavior"]
    
    LOAD["Load in Ghidra/Binary Ninja<br/>Locate main() or entry point"]
    
    STRINGS["Check strings<br/>Find prompts/error messages"]
    
    XREFS["Find cross-references<br/>to validation strings"]
    
    FUNC["Analyze validation function<br/>Understand algorithm"]
    
    EXTRACT["Extract constants<br/>salts, keys, magic numbers"]
    
    REVERSE["Reverse mathematical operations<br/>Determine input constraints"]
    
    KEYGEN["Write keygen program<br/>Generate valid serials"]
    
    TEST["Test generated serials<br/>Verify acceptance"]
    
    START --> EXEC
    EXEC --> LOAD
    LOAD --> STRINGS
    STRINGS --> XREFS
    XREFS --> FUNC
    FUNC --> EXTRACT
    EXTRACT --> REVERSE
    REVERSE --> KEYGEN
    KEYGEN --> TEST
    
    TEST -->|"Failed"| FUNC
    TEST -->|"Success"| DONE["Task complete"]
```

Sources: [README.md:65-67]()

---

### String Decryption

The string encryption task ([see detailed guide](#4.3.3)) addresses a common malware obfuscation technique where important strings (URLs, command strings, file paths) are stored encrypted and decrypted at runtime.

**Analysis objectives**:
1. **Identify encrypted data** - Locate non-printable or unusual string buffers
2. **Find decryption routine** - Trace code that transforms encrypted → plaintext
3. **Extract decryption parameters** - Keys, initialization vectors, algorithm constants
4. **Replicate decryption** - Implement the algorithm to recover all strings statically

**Why static analysis?**: While dynamic analysis (running the binary and observing decrypted strings) works, static recovery allows:
- Analysis without execution (safer for malware)
- Batch extraction of all strings at once
- Understanding of the decryption mechanism itself

Sources: [README.md:69-69]()

---

## Common Analysis Techniques

### Control Flow Tracing

Both keygenning and string decryption require understanding how data flows through the program:

**Diagram: Data Flow Analysis Pattern**

```mermaid
graph TD
    INPUT["User input or encrypted buffer"]
    
    ENTRY["Entry function<br/>main(), _start, etc."]
    
    VALIDATE["Validation/decryption function<br/>Identified via xrefs"]
    
    CONST["Constants/secrets<br/>Loaded from .rodata/.data"]
    
    OPS["Mathematical operations<br/>XOR, addition, hashing, etc."]
    
    COMPARE["Comparison or storage<br/>strcmp(), memcpy(), etc."]
    
    RESULT["Success/failure output<br/>or decrypted string"]
    
    INPUT --> ENTRY
    ENTRY --> VALIDATE
    CONST --> VALIDATE
    VALIDATE --> OPS
    OPS --> COMPARE
    COMPARE --> RESULT
    
    style INPUT fill:#fff
    style RESULT fill:#fff
```

**Key analysis steps**:
1. **Identify entry points** - Where user data enters the program
2. **Follow data transformations** - Track registers and memory through function calls
3. **Extract constants** - Note all immediate values and loaded data
4. **Understand operations** - What transformations are applied (XOR, rotation, etc.)
5. **Trace to decision point** - Where success/failure is determined

Sources: [README.md:65-69]()

---

## Required Tools and Environment

### Execution Environment

All intermediate task binaries run in the ARM64 Docker container. From your host terminal:

```bash
./docker_run.sh
cd tasks/keygenning_1/samples  # or keygenning_2, string_encryption
./binary_name.aarch64          # Execute target binary
```

The container provides both AArch64 and ARMv7 runtime support via binfmt handlers.

Sources: [README.md:27-38]()

### Static Analysis Tools

**Primary tools** (installed on host, not in container):
- **Ghidra** - Recommended, supports both AArch64 and ARMv7
- **Binary Ninja** - Free version supports ARMv7 only; companion `*.armv7` binaries provided

**Workflow**:
1. Load binary in Ghidra/Binary Ninja
2. Auto-analyze to identify functions and strings
3. Navigate to interesting functions via string cross-references
4. Use decompiler to understand high-level logic
5. Export patched binaries or extract constants for keygen implementation

Sources: [README.md:40-47]()

---

## Intermediate Task Workflow

**Diagram: Typical Solution Workflow for Intermediate Tasks**

```mermaid
sequenceDiagram
    actor Student
    participant Container as "Docker Container"
    participant RE_Tool as "Ghidra/Binary Ninja"
    participant Editor as "Code Editor"
    
    Student->>Container: Execute binary (observe behavior)
    Container-->>Student: Prompts, validation messages
    
    Student->>RE_Tool: Load binary
    RE_Tool->>RE_Tool: Auto-analysis
    RE_Tool-->>Student: Function list, strings, imports
    
    Student->>RE_Tool: Search strings (e.g., "Invalid serial")
    RE_Tool-->>Student: Cross-references to validation code
    
    Student->>RE_Tool: Navigate to validation function
    RE_Tool->>RE_Tool: Decompile function
    RE_Tool-->>Student: Pseudocode showing algorithm
    
    Student->>Student: Analyze algorithm logic
    Note over Student: Identify operations:<br/>XOR, hash, encode, compare
    
    Student->>RE_Tool: Extract constants from .rodata/.data
    RE_Tool-->>Student: Keys, salts, magic numbers
    
    Student->>Editor: Implement keygen or decryptor
    Note over Editor: Python, C, or preferred language
    
    Student->>Container: Run keygen/decryptor
    Container-->>Student: Generated serial or decrypted strings
    
    Student->>Container: Test output against original binary
    Container-->>Student: Validation success/failure
    
    alt Success
        Student->>Student: Document solution
    else Failure
        Student->>RE_Tool: Re-analyze algorithm
    end
```

Sources: [README.md:52-69]()

---

## Relationship to Other Workshop Sections

### Prerequisites

Before attempting intermediate tasks, students should complete:
- **[Hello World Task](#4.1.1)** - ELF structure understanding, basic tool usage
- **[License Check Task](#4.2.1)** - String analysis, simple patching
- **[Game Cracking Task](#4.2.2)** - Control flow understanding, validation bypass

These provide foundational skills in binary navigation and basic reverse engineering workflows.

Sources: [README.md:59-63]()

### Preparation for Advanced Topics

Intermediate tasks prepare students for:
- **[Cryptography Detection](#4.4.1)** - Builds on algorithm identification skills from string decryption
- **[Anti-Patching Techniques](#4.4.2)** - Understanding validation logic prepares for integrity checks
- **[Obfuscation Analysis](#4.4.3)** - Static analysis skills transfer to obfuscated code

The algorithmic thinking developed in keygenning directly applies to reversing more complex cryptographic operations and control flow transformations.

Sources: [README.md:82-85]()

---

## Learning Outcomes

Upon completing the intermediate techniques tasks, students will be able to:

| Skill | Application | Related Tasks |
|-------|-------------|---------------|
| **Algorithm Reversal** | Understand and reimplement validation logic | Keygenning 1, 2 |
| **Data Flow Analysis** | Track variables through transformations | All intermediate tasks |
| **Constant Extraction** | Identify and extract embedded secrets | Keygenning 2, String Encryption |
| **Function Identification** | Locate specific functionality in larger binaries | String Encryption |
| **Static Decryption** | Replicate runtime operations offline | String Encryption |
| **Keygen Development** | Write programs that generate valid inputs | Keygenning 1, 2 |

These skills form the foundation for professional reverse engineering work, including malware analysis, vulnerability research, and security auditing.

Sources: [README.md:3-11]()

---

## Task Completion Indicators

Students should proceed to [Advanced Topics](#4.4) or [Firmware Analysis](#4.5) after successfully:

1. **For Keygenning Tasks**:
   - Generated multiple valid serials that the target binary accepts
   - Understood the mathematical/cryptographic operations used
   - Documented the validation algorithm clearly

2. **For String Encryption Task**:
   - Identified the decryption routine in the disassembly
   - Extracted all encrypted strings statically (without runtime execution)
   - Explained the encryption/decryption mechanism

Each task's `task.md` file provides specific success criteria and hints for validation.

Sources: [README.md:52-56]()

---

# Page: Keygenning 1 Task

# Keygenning 1 Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/hello_world/samples/hello_world.armv7](tasks/hello_world/samples/hello_world.armv7)
- [tasks/keygenning_1/samples/keygenning.armv7](tasks/keygenning_1/samples/keygenning.armv7)
- [tasks/keygenning_1/task.md](tasks/keygenning_1/task.md)

</details>



## Purpose and Scope

This page documents the Keygenning 1 task, which introduces students to serial key generation through reverse engineering. Students learn to analyze runtime license validation algorithms, understand their mathematical or logical properties, and implement equivalent key generators (keygens). This task focuses on basic serial validation schemes that verify username/serial pairs without relying on hardcoded values.

For simpler license validation based on hardcoded serials, see [License Check Task](#4.2.1). For more complex keygen development involving salts and encoding, see [Keygenning 2 Task](#4.3.2).

**Sources:** [tasks/keygenning_1/task.md:1-14]()

## Task Overview

The Keygenning 1 task provides a binary executable that validates username/serial pairs using a runtime algorithm. Unlike hardcoded serial checks, this validation computes whether a given serial is mathematically or logically valid for a specific username. Students must reverse engineer this validation function and write a keygen that can generate valid serials for any username.

The task follows a progression from behavioral analysis (testing the binary with sample inputs) to static analysis (understanding the validation algorithm through disassembly/decompilation) to synthesis (implementing a keygen that replicates the algorithm's logic).

**Sources:** [tasks/keygenning_1/task.md:1-14]()

## Task Structure

```mermaid
graph TD
    TaskDir["tasks/keygenning_1/"]
    TaskMd["task.md<br/>Task Instructions"]
    SamplesDir["samples/"]
    Binary["keygenning_1<br/>AArch64 Binary"]
    BinaryArmv7["keygenning_1.armv7<br/>ARMv7 Binary"]
    
    TaskDir --> TaskMd
    TaskDir --> SamplesDir
    SamplesDir --> Binary
    SamplesDir --> BinaryArmv7
    
    TaskMd -.->|"Describes"| Binary
    TaskMd -.->|"Binary Ninja Free Compatible"| BinaryArmv7
```

**Task Directory Components:**

| Component | Purpose |
|-----------|---------|
| `task.md` | Task instructions and objectives |
| `samples/keygenning_1` | Main AArch64 executable for analysis |
| `samples/keygenning_1.armv7` | ARMv7 version for Binary Ninja Free users |

**Sources:** [tasks/keygenning_1/task.md:1-14]()

## Task Objectives

```mermaid
graph LR
    Obj1["1. Behavioral<br/>Analysis"]
    Obj2["2. Reverse<br/>Engineering"]
    Obj3["3. Target<br/>Serial"]
    Obj4["4. Keygen<br/>Implementation"]
    Obj5["5. Verification"]
    
    Obj1 --> Obj2
    Obj2 --> Obj3
    Obj3 --> Obj4
    Obj4 --> Obj5
```

**Objective Breakdown:**

1. **Behavioral Analysis**: Execute the binary with various username/serial combinations to observe validation behavior and output messages
2. **Reverse Engineering**: Use Ghidra or Binary Ninja to disassemble and decompile the binary, identifying the validation function and algorithm
3. **Target Serial**: Find a valid serial specifically for the username "procracker" by analyzing the validation logic
4. **Keygen Implementation**: Write a standalone program (recommended: Python) that implements the validation algorithm to generate valid serials
5. **Verification**: Test the keygen-generated serials with the original binary to confirm "License accepted!" output

**Sources:** [tasks/keygenning_1/task.md:6-14]()

## Analysis Workflow

```mermaid
flowchart TD
    Start["Start Task"]
    Run["Run Binary<br/>./keygenning_1 &lt;username&gt; &lt;serial&gt;"]
    Observe["Observe Output<br/>'License accepted!' or rejection"]
    LoadTool["Load Binary in<br/>Ghidra/Binary Ninja"]
    FindMain["Locate main() function"]
    FindValidation["Identify validation function"]
    AnalyzeAlgo["Analyze algorithm:<br/>- Input processing<br/>- Computations<br/>- Comparison logic"]
    ExtractLogic["Extract validation logic"]
    TestSerial["Test serial for 'procracker'"]
    WriteKeygen["Implement keygen"]
    Verify["Verify with binary"]
    Complete["Task Complete"]
    
    Start --> Run
    Run --> Observe
    Observe --> LoadTool
    LoadTool --> FindMain
    FindMain --> FindValidation
    FindValidation --> AnalyzeAlgo
    AnalyzeAlgo --> ExtractLogic
    ExtractLogic --> TestSerial
    TestSerial --> WriteKeygen
    WriteKeygen --> Verify
    Verify --> Complete
```

**Sources:** [tasks/keygenning_1/task.md:6-14]()

## Binary Execution and Behavioral Analysis

### Execution Format

The binary accepts command-line arguments in the following format:

```
./keygenning_1 <username> <serial>
```

Students should test multiple username/serial combinations to understand the validation behavior:
- Different usernames with the same serial
- Same username with different serials
- Various input lengths and character types

### Expected Output Patterns

| Condition | Output |
|-----------|--------|
| Valid serial for username | `License accepted!` |
| Invalid serial | Error message or rejection notice |
| Invalid arguments | Usage message |

**Sources:** [tasks/keygenning_1/task.md:6]()

## Reverse Engineering Process

```mermaid
graph TB
    Binary["keygenning_1 Binary"]
    Tool["Ghidra or Binary Ninja"]
    MainFunc["main() function"]
    ArgParsing["Argument parsing"]
    ValidationFunc["Validation function"]
    Algorithm["Serial validation algorithm"]
    
    Binary -->|"Load into"| Tool
    Tool -->|"Analyze"| MainFunc
    MainFunc -->|"Calls"| ArgParsing
    ArgParsing -->|"Passes to"| ValidationFunc
    ValidationFunc -->|"Implements"| Algorithm
    
    Algorithm -->|"Inputs"| Username["Username string"]
    Algorithm -->|"Inputs"| Serial["Serial string"]
    Algorithm -->|"Outputs"| Result["Boolean result"]
```

### Analysis Steps

**1. Load Binary in Analysis Tool**

For Ghidra users:
- Import the AArch64 binary
- Allow auto-analysis to complete
- Navigate to the symbol tree to find `main`

For Binary Ninja Free users:
- Use the `.armv7` variant (AArch64 not supported in free version)
- Load the binary and let analysis complete
- Locate the `main` function in the symbol list

**2. Locate Validation Logic**

The validation function typically exhibits these characteristics:
- Called from `main()` after argument parsing
- Takes two string parameters (username and serial)
- Returns an integer/boolean result
- Contains comparison operations or mathematical computations

**3. Analyze Algorithm Components**

Key elements to identify:
- String processing operations (length checks, character iteration)
- Mathematical operations (addition, multiplication, modulo)
- Comparison logic (equality checks, threshold comparisons)
- Return values indicating success/failure

**Sources:** [tasks/keygenning_1/task.md:8]()

## Target Serial Discovery

Once the validation algorithm is understood, students must manually compute a valid serial for the username "procracker":

1. Trace through the decompiled validation function
2. Apply the algorithm's logic to the input "procracker"
3. Calculate the expected serial value
4. Test the computed serial with the binary

This step verifies understanding of the algorithm before implementing the keygen.

**Sources:** [tasks/keygenning_1/task.md:10]()

## Keygen Implementation

```mermaid
flowchart LR
    ValidAlgo["Reverse-engineered<br/>Validation Algorithm"]
    KeygenAlgo["Keygen Algorithm<br/>(Inverse or Equivalent)"]
    Input["Username Input"]
    Output["Generated Serial"]
    
    ValidAlgo -.->|"Understand and replicate"| KeygenAlgo
    Input --> KeygenAlgo
    KeygenAlgo --> Output
    Output -.->|"Validate with"| ValidAlgo
```

### Keygen Structure

A typical keygen implementation follows this pattern:

**Input Processing:**
- Accept username as command-line argument or interactive input
- Validate input format if necessary

**Algorithm Implementation:**
- Replicate the validation logic identified during reverse engineering
- Implement any required mathematical operations or string manipulations
- Generate serial that satisfies validation conditions

**Output:**
- Print the generated serial
- Format output for easy copy/paste into binary test

### Recommended Implementation Language

Python is recommended for keygen development due to:
- Simple string manipulation
- Built-in mathematical operations
- Easy command-line argument handling
- Rapid prototyping and testing

**Sources:** [tasks/keygenning_1/task.md:12]()

## Verification Process

```mermaid
sequenceDiagram
    participant Student
    participant Keygen as Keygen Program
    participant Binary as keygenning_1 Binary
    
    Student->>Keygen: Execute with username
    Keygen->>Keygen: Apply algorithm
    Keygen->>Student: Output serial
    Student->>Binary: ./keygenning_1 username serial
    Binary->>Binary: Validate serial
    Binary->>Student: "License accepted!" or error
    
    alt Success
        Student->>Student: Task complete
    else Failure
        Student->>Keygen: Debug algorithm
        Keygen->>Keygen: Fix implementation
    end
```

### Verification Steps

1. **Generate Serial**: Run keygen with test username
2. **Test with Binary**: Execute original binary with generated username/serial pair
3. **Confirm Output**: Verify "License accepted!" message appears
4. **Test Multiple Users**: Generate serials for different usernames to ensure correctness
5. **Verify "procracker"**: Specifically test the required target username

### Success Criteria

The task is complete when:
- Keygen produces valid serials for arbitrary usernames
- Generated serial for "procracker" passes validation
- Binary outputs "License accepted!" consistently
- Keygen algorithm demonstrably replicates validation logic

**Sources:** [tasks/keygenning_1/task.md:14]()

## Common Validation Algorithm Patterns

While the specific algorithm varies by binary, common patterns in basic keygenning tasks include:

| Pattern | Description | Example |
|---------|-------------|---------|
| Checksum | Sum of character values modulo constant | `sum(ord(c) for c in username) % 1000` |
| XOR chain | XOR operations across username bytes | `reduce(lambda a,b: a^b, username.encode())` |
| Simple hash | Basic hashing function | `hash(username) & 0xFFFF` |
| Length-based | Serial derived from username length | `len(username) * magic_constant` |
| Character mapping | Position-based character transformations | `sum(ord(c) * i for i,c in enumerate(username))` |

**Note:** The actual algorithm in this task must be determined through reverse engineering.

**Sources:** [tasks/keygenning_1/task.md:3]()

## Tool Compatibility

```mermaid
graph TB
    subgraph "Binary Variants"
        AArch64["keygenning_1<br/>(AArch64)"]
        ARMv7["keygenning_1.armv7<br/>(ARMv7)"]
    end
    
    subgraph "Analysis Tools"
        Ghidra["Ghidra<br/>(Free)"]
        BNFull["Binary Ninja<br/>(Licensed)"]
        BNFree["Binary Ninja Free"]
    end
    
    subgraph "Execution Environment"
        Docker["Docker Container<br/>(ARM64 emulation)"]
    end
    
    AArch64 -.->|"Supported"| Ghidra
    AArch64 -.->|"Supported"| BNFull
    AArch64 -.->|"Not supported"| BNFree
    
    ARMv7 -.->|"Supported"| Ghidra
    ARMv7 -.->|"Supported"| BNFull
    ARMv7 -.->|"Supported"| BNFree
    
    AArch64 -->|"Execute in"| Docker
    ARMv7 -->|"Execute in"| Docker
```

### Tool Selection Guide

**For Ghidra users:**
- Use the AArch64 binary (better architecture support)
- Full decompilation capabilities available

**For Binary Ninja Licensed users:**
- Use the AArch64 binary
- Access to all features and architectures

**For Binary Ninja Free users:**
- **Must use the `.armv7` binary** (AArch64 not supported in free version)
- Limited to ARMv7 architecture analysis
- Basic decompilation available

**Sources:** [tasks/keygenning_1/task.md:8]()

## Learning Outcomes

Upon completing this task, students will have demonstrated:

1. **Dynamic Analysis Skills**: Ability to test binary behavior through systematic input variation
2. **Static Analysis Skills**: Proficiency in using disassemblers/decompilers to understand binary logic
3. **Algorithm Reconstruction**: Capability to extract and document validation algorithms from compiled code
4. **Code Synthesis**: Ability to implement equivalent algorithms in high-level languages
5. **Verification Methodology**: Understanding of how to validate reverse-engineered logic against original binary

This task serves as a foundation for more complex keygenning challenges that involve cryptographic operations, anti-debugging measures, and obfuscated validation logic.

**Sources:** [tasks/keygenning_1/task.md:1-14]()

---

# Page: Keygenning 2 Task

# Keygenning 2 Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/keygenning_2/samples/keygenning.armv7](tasks/keygenning_2/samples/keygenning.armv7)
- [tasks/keygenning_2/task.md](tasks/keygenning_2/task.md)

</details>



## Purpose and Scope

This document describes the **Keygenning 2** task, an intermediate-level reverse engineering exercise that teaches advanced serial key generation techniques. Unlike the simpler keygenning exercises (see [4.3.1](#4.3.1)), this task requires understanding a more complex license validation algorithm that incorporates user-specific input, salts, keys, and hexadecimal encoding.

The document covers the binary analysis process, algorithm reconstruction, and keygen implementation strategies. For basic reverse engineering concepts, see [4.1](#4.1). For other intermediate techniques, see [4.3](#4.3).

**Sources:** [tasks/keygenning_2/task.md:1-13]()

## Task Objectives

The Keygenning 2 task presents a license validation binary that validates username/serial pairs using a cryptographic-style algorithm with the following characteristics:

| Objective | Description |
|-----------|-------------|
| **Behavioral Analysis** | Run the program with test username/serial pairs to understand input/output behavior |
| **Binary Reverse Engineering** | Disassemble and decompile the validation logic using Ghidra or Binary Ninja |
| **Algorithm Reconstruction** | Identify the mathematical operations, salt values, and key material used in validation |
| **Serial Discovery** | Find a valid serial for the specific username `procracker` |
| **Keygen Development** | Implement a working keygen (typically in Python) that generates valid serials for any username |
| **Validation** | Verify the keygen produces serials accepted by the original binary |

**Sources:** [tasks/keygenning_2/task.md:3-12]()

## Task Workflow

```mermaid
flowchart TD
    Start["Start Task"] --> Run["Run Binary with<br/>Test Inputs"]
    Run --> Observe["Observe Behavior:<br/>- Usage format<br/>- Accept/reject messages"]
    Observe --> Load["Load in Disassembler:<br/>Ghidra or Binary Ninja"]
    Load --> Analyze["Static Analysis:<br/>- Locate main()<br/>- Find validation function<br/>- Identify hardcoded data"]
    Analyze --> Extract["Extract Algorithm:<br/>- Salt values<br/>- Key material<br/>- Hash/encoding operations"]
    Extract --> Solve["Find Serial for<br/>'procracker'"]
    Solve --> Implement["Write Keygen:<br/>Python implementation"]
    Implement --> Test["Test with Binary"]
    Test --> Complete["Task Complete"]
```

**Sources:** [tasks/keygenning_2/task.md:5-12]()

## Binary Format and Architecture

The task provides an ARMv7 binary specifically for compatibility with Binary Ninja Free edition:

| Property | Value |
|----------|-------|
| **File Path** | `tasks/keygenning_2/samples/keygenning.armv7` |
| **Architecture** | ARMv7 (32-bit ARM) |
| **Format** | ELF executable |
| **Toolchain** | GCC (Debian 14.3.0-8) |
| **ABI** | `aeabi` ARM EABI |
| **Dynamic Linker** | `/lib/ld-linux-armhf.so.3` |

The binary is compiled for the ARMv7 architecture, which is supported by:
- Binary Ninja Free (ARMv7 only, no AArch64)
- Ghidra (full ARM support)
- QEMU user-mode emulation (via Docker container)

**Sources:** [tasks/keygenning_2/samples/keygenning.armv7:1-9](), [tasks/keygenning_2/task.md:7]()

## Program Structure

```mermaid
flowchart LR
    subgraph "Binary Components"
        main["main()"]
        usage["print_usage()"]
        validate["validate_license()"]
        compute["compute_serial()"]
        compare["compare_result()"]
    end
    
    subgraph "Data Section"
        salt["Salt Values"]
        key["Key Material"]
        fmt_str["Format Strings:<br/>- usage: %s<br/>- %2x<br/>- License accepted!<br/>- License invalid!"]
    end
    
    main --> usage
    main --> validate
    validate --> compute
    compute --> salt
    compute --> key
    validate --> compare
    compare --> fmt_str
```

The binary follows a standard crackme structure with argument parsing, validation logic, and success/failure messages embedded in the `.rodata` section.

**Sources:** [tasks/keygenning_2/samples/keygenning.armv7:7-8]()

## License Validation Flow

The validation mechanism implements a multi-stage algorithm that combines the username with hardcoded secrets:

```mermaid
flowchart TD
    Start["User Input:<br/>username + serial"] --> Parse["Parse Arguments<br/>argc == 3"]
    Parse -->|Invalid| Usage["Print Usage Message"]
    Parse -->|Valid| Extract["Extract Username<br/>Extract Serial"]
    Extract --> Decode["Decode Serial<br/>from Hex String"]
    Decode --> Salt1["Apply Salt #1<br/>to Username"]
    Salt1 --> Transform["Mathematical Transform:<br/>- XOR operations<br/>- Rotations<br/>- Additions"]
    Transform --> Salt2["Apply Salt #2"]
    Salt2 --> Key["Mix with Key Material"]
    Key --> Compute["Compute Expected Hash"]
    Compute --> Compare["Compare with<br/>Provided Serial"]
    Compare -->|Match| Accept["Print:<br/>'License accepted!'"]
    Compare -->|Mismatch| Reject["Print:<br/>'License invalid!'"]
    Usage --> Exit["Exit"]
    Accept --> Exit
    Reject --> Exit
```

**Key characteristics of the validation algorithm:**
- The username string directly participates in the computation
- At least two distinct salt values are applied
- The serial is expected in hexadecimal format (indicated by `%2x` format string)
- The algorithm is deterministic: same username always produces same valid serial
- Multiple cryptographic-style operations (XOR, rotation, addition) are combined

**Sources:** [tasks/keygenning_2/task.md:3](), [tasks/keygenning_2/samples/keygenning.armv7:7-8]()

## Reverse Engineering Process

### Step 1: Runtime Behavior Analysis

Execute the binary in the Docker container to understand its behavior:

```bash
# Test with invalid arguments
./keygenning.armv7
# Expected: usage message

# Test with sample username/serial
./keygenning.armv7 testuser 1234567890abcdef
# Expected: "License invalid!" (unless serial is correct)

# Test with different username lengths
./keygenning.armv7 a 0000000000000000
./keygenning.armv7 longusername 1234567890abcdef
```

Observations to document:
- Expected serial format (length, hex encoding)
- Whether serial length is fixed or variable
- Error messages and their conditions

**Sources:** [tasks/keygenning_2/task.md:5]()

### Step 2: Static Analysis Setup

Load the binary in a disassembler:

| Tool | Configuration |
|------|---------------|
| **Binary Ninja Free** | Use `keygenning.armv7` file<br/>Architecture: ARMv7<br/>Platform: linux-armv7 |
| **Ghidra** | Use `keygenning.armv7` or `.aarch64` variant<br/>Auto-analyze with default settings |

**Sources:** [tasks/keygenning_2/task.md:7]()

### Step 3: Function Identification

```mermaid
flowchart LR
    subgraph "Entry Points"
        entry["_start"]
        libc["__libc_start_main"]
    end
    
    subgraph "Main Logic"
        main["main()<br/>- Argument parsing<br/>- Call validation"]
        validation["License validation<br/>function"]
    end
    
    subgraph "String References"
        usage_str["'usage: %s &lt;username&gt;<br/>&lt;serial&gt;'"]
        accept_str["'License accepted!'"]
        invalid_str["'License invalid!'"]
    end
    
    entry --> libc
    libc --> main
    main --> validation
    main --> usage_str
    validation --> accept_str
    validation --> invalid_str
```

**Analysis strategy:**
1. Start at `main()` function (referenced by `__libc_start_main`)
2. Locate string references to find validation logic
3. Follow cross-references from "License accepted!" message
4. Identify the comparison operation that determines success
5. Trace backwards from comparison to understand serial computation

**Sources:** [tasks/keygenning_2/samples/keygenning.armv7:7-8]()

### Step 4: Algorithm Extraction

The validation function typically contains:

| Component | Purpose | Identification Method |
|-----------|---------|----------------------|
| **Username processing** | Iterate over username characters | Loop with `strlen()` or pointer arithmetic |
| **Salt values** | Hardcoded constants in code or data section | Immediate values or data references |
| **Key material** | Symmetric key used in computation | Array or multi-byte constant in `.rodata` |
| **Hash operations** | Mathematical transformations | XOR, ADD, ROL/ROR instructions |
| **Hex encoding** | Convert binary to hex string | `sprintf()` with `"%2x"` or manual conversion |
| **Comparison** | Match computed vs provided serial | `strcmp()`, `memcmp()`, or manual loop |

**Sources:** [tasks/keygenning_2/task.md:3]()

## Serial Generation Algorithm

Once the validation algorithm is reversed, the serial generation follows this general structure:

```mermaid
flowchart TD
    Username["Input: Username String"] --> Init["Initialize State<br/>with Salt #1"]
    Init --> Loop["For each character<br/>in username"]
    Loop --> Mix1["Mix character value<br/>with current state"]
    Mix1 --> Transform1["Apply Transform:<br/>XOR with key bytes"]
    Transform1 --> Transform2["Apply Transform:<br/>Rotation"]
    Transform2 --> Transform3["Apply Transform:<br/>Addition with Salt #2"]
    Transform3 --> LoopCheck{More chars?}
    LoopCheck -->|Yes| Loop
    LoopCheck -->|No| Finalize["Finalize Hash State"]
    Finalize --> Encode["Encode to Hex String"]
    Encode --> Output["Output: Serial"]
```

**Common patterns to look for:**
- Initial state is derived from salt or constant
- Username bytes are processed sequentially or with specific indexing
- Multiple rounds of mixing may occur per character
- Final state may undergo additional transformation before encoding
- Hex encoding typically produces 16-32 character strings

**Sources:** [tasks/keygenning_2/task.md:3-4]()

## Keygen Implementation

### Python Keygen Template

A typical keygen implementation structure:

```python
# Pseudo-code structure (actual values must be extracted from binary)

def compute_serial(username):
    # Constants extracted from binary
    SALT_1 = 0x????????  # Extract from disassembly
    SALT_2 = 0x????????  # Extract from disassembly
    KEY = [0x??, 0x??, ...]  # Extract from .rodata
    
    # Initialize state
    state = SALT_1
    
    # Process username
    for i, char in enumerate(username):
        # Apply transformations (order matters!)
        state = state ^ KEY[i % len(KEY)]
        state = rotate_left(state, n_bits)
        state = (state + ord(char)) & 0xFFFFFFFF
        state = state ^ SALT_2
    
    # Encode to hex
    serial = format(state, '08x')  # Adjust format as needed
    return serial

def rotate_left(value, shift):
    return ((value << shift) | (value >> (32 - shift))) & 0xFFFFFFFF
```

**Implementation checklist:**
- [ ] Extract all salt/key constants with correct byte order
- [ ] Identify correct operation order (XOR before rotation vs after)
- [ ] Handle username length variations correctly
- [ ] Match hex encoding format (uppercase/lowercase, leading zeros)
- [ ] Test with known username if validation passes with any test input

**Sources:** [tasks/keygenning_2/task.md:11]()

### Verification Strategy

Test the keygen systematically:

| Test Case | Purpose |
|-----------|---------|
| **Target username** | `procracker` - required for task completion |
| **Short username** | Single character: `a` |
| **Long username** | Extended string: `verylongusername123` |
| **Special characters** | Usernames with `_`, `-`, numbers |
| **Known valid pair** | If discovered during analysis |

Verification commands:
```bash
# Generate serial with keygen
python3 keygen.py procracker

# Test with binary
./keygenning.armv7 procracker <generated_serial>

# Expected output: "License accepted!"
```

**Sources:** [tasks/keygenning_2/task.md:12]()

## Common Pitfalls and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Endianness mismatch** | Serial works in disassembler but not at runtime | ARM is typically little-endian; adjust byte order in keygen |
| **Integer overflow** | Results differ from binary's computation | Use proper bit masking (`& 0xFFFFFFFF`) for 32-bit values |
| **Incorrect hex format** | Serial length wrong or contains non-hex chars | Match the `"%2x"` format string pattern from binary |
| **Salt extraction error** | All generated serials invalid | Re-verify salt values in disassembler with correct data types |
| **Username length dependency** | Serial valid for some usernames, invalid for others | Check if algorithm has username length limit or special handling |

**Sources:** [tasks/keygenning_2/task.md:3-12]()

## Key Learning Outcomes

This task teaches:

1. **Advanced algorithm reverse engineering** - Multi-stage transformations with multiple secrets
2. **Cryptographic operation identification** - Recognizing XOR, rotation, mixing operations
3. **Data extraction** - Locating and interpreting hardcoded constants
4. **Keygen programming** - Implementing exact binary algorithm in high-level language
5. **Hex encoding handling** - Understanding binary-to-text encoding schemes
6. **Testing methodology** - Systematic verification of keygen correctness

The complexity level is significantly higher than [Keygenning 1 Task](#4.3.1) due to:
- Multiple salt values increasing search space
- User-specific computation preventing simple serial discovery
- Hex encoding requiring format matching
- More complex mathematical transformations

**Sources:** [tasks/keygenning_2/task.md:1-13]()

---

# Page: String Encryption Task

# String Encryption Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/string_encryption/samples/strxdecrypt.armv7](tasks/string_encryption/samples/strxdecrypt.armv7)
- [tasks/string_encryption/task.md](tasks/string_encryption/task.md)

</details>



## Purpose and Scope

This document describes the String Encryption task, an intermediate-level reverse engineering exercise focused on identifying, analyzing, and defeating runtime string obfuscation techniques. Students learn to locate string decryption routines in compiled binaries and recover encrypted strings through static analysis, without relying on dynamic execution.

For basic binary patching and string extraction, see [License Check Task](#4.2.1). For more advanced obfuscation techniques including control flow obfuscation, see [Obfuscation Analysis Task](#4.4.3).

**Sources:** [tasks/string_encryption/task.md:1-15]()

## Learning Objectives

This task teaches students to:

- Identify encrypted string artifacts in binary executables using tools like `strings`
- Locate string decryption functions through static analysis in disassemblers
- Reverse engineer simple encryption algorithms (e.g., XOR-based schemes)
- Re-implement decryption routines in scripting languages (Python)
- Understand common anti-static-analysis techniques used in malware

**Sources:** [tasks/string_encryption/task.md:3-15]()

## Technical Background

### String Encryption in Binaries

Malware authors and software protectors commonly encrypt strings to increase analysis effort and hide indicators of compromise (IOCs). The typical implementation involves:

1. **Encrypted Storage**: Sensitive strings stored as byte arrays in the binary's `.rodata` or `.data` sections
2. **Runtime Decryption**: A small decryption function called at runtime before string usage
3. **Immediate Use**: Decrypted strings passed directly to functions like `printf()` or `strcmp()`

Common encryption schemes include:
- **XOR with hardcoded key**: Simple single-byte or multi-byte XOR operations
- **Substitution ciphers**: Character mapping tables
- **Custom algorithms**: Lightweight proprietary encryption

**Sources:** [tasks/string_encryption/task.md:1-4]()

### Encrypted vs. Plaintext Strings

```mermaid
graph LR
    subgraph "Binary Structure"
        PlainStrings["Plaintext Strings<br/>(Visible to strings)"]
        EncStrings["Encrypted Strings<br/>(Gibberish bytes)"]
        DecryptFunc["Decryption Function"]
    end
    
    subgraph "Runtime Behavior"
        Call["Function Call Site"]
        Decrypt["decrypt(enc_data)"]
        Use["printf/strcmp/etc"]
    end
    
    PlainStrings -->|"Easily found"| Analysis["Static Analysis"]
    EncStrings -->|"Hidden from"| Analysis
    
    Call --> Decrypt
    Decrypt -->|"Returns pointer"| Use
    EncStrings -.->|"Input"| Decrypt
    DecryptFunc -.->|"Implements"| Decrypt
```

**Title:** String Encryption Pattern in Malware Binaries

**Sources:** [tasks/string_encryption/task.md:3-4]()

## Task Workflow

### Overview of Analysis Steps

```mermaid
flowchart TD
    Start["Start Analysis"] --> Execute["Step 1: Execute Binary<br/>Observe runtime output"]
    Execute --> Strings["Step 2: Run strings command<br/>Check for plaintext messages"]
    Strings --> Disasm["Step 3: Load in Ghidra/Binary Ninja<br/>Use *.armv7 for Binary Ninja Free"]
    
    Disasm --> Identify["Step 4: Locate Decryption Function<br/>- Called multiple times<br/>- Takes byte array arguments<br/>- Returns string pointer"]
    
    Identify --> Reverse["Step 5: Reverse Engineer Algorithm<br/>- Analyze assembly code<br/>- Identify encryption scheme<br/>- Note key values"]
    
    Reverse --> Implement["Step 6: Re-implement in Python<br/>- Port algorithm<br/>- Extract encrypted strings<br/>- Decrypt all strings"]
    
    Implement --> Verify["Step 7: Verify Results<br/>Compare with runtime output"]
    Verify --> End["Analysis Complete"]
    
    style Start fill:#e1f5e1
    style End fill:#e1f5e1
    style Identify fill:#fff4e1
    style Reverse fill:#fff4e1
    style Implement fill:#ffe1e1
```

**Title:** String Encryption Task Analysis Workflow

**Sources:** [tasks/string_encryption/task.md:5-15]()

## Sample Binary Structure

The task provides an ARMv7 binary (`strxdecrypt.armv7`) that demonstrates string encryption. This binary variant is compatible with Binary Ninja Free edition, which only supports ARMv7 architecture.

### Binary Artifacts

| Component | Description | Location |
|-----------|-------------|----------|
| **Encrypted Strings** | Obfuscated byte arrays appearing as gibberish | `.rodata` section |
| **Decryption Function** | Small routine implementing the cipher | `.text` section |
| **Call Sites** | Multiple references to decryption function | Throughout `.text` |
| **Plaintext Strings** | Limited plaintext (e.g., `"%s"`, library names) | `.rodata` section |

**Sources:** [tasks/string_encryption/task.md:11](), [tasks/string_encryption/samples/strxdecrypt.armv7:1-11]()

## Identifying the Decryption Function

### Recognition Patterns

```mermaid
graph TD
    subgraph "Identification Heuristics"
        Pattern1["Small Function Size<br/>(Typically 20-100 instructions)"]
        Pattern2["Multiple Call Sites<br/>(Called from many locations)"]
        Pattern3["Array Parameter<br/>(Takes pointer to byte data)"]
        Pattern4["String Return Type<br/>(Returns char pointer)"]
    end
    
    subgraph "Analysis Tools"
        XRefs["Cross-references Analysis<br/>in Ghidra/Binary Ninja"]
        Decompiler["Decompiler Output<br/>Review C-like pseudocode"]
        CallGraph["Call Graph View<br/>Visualize function relationships"]
    end
    
    Pattern1 --> XRefs
    Pattern2 --> XRefs
    Pattern3 --> Decompiler
    Pattern4 --> Decompiler
    
    XRefs --> Candidate["Candidate Function"]
    Decompiler --> Candidate
    CallGraph --> Candidate
    
    Candidate --> Analyze["Analyze Algorithm"]
```

**Title:** Decryption Function Identification Process

**Sources:** [tasks/string_encryption/task.md:11-13]()

### Common Call Patterns

In the disassembler, look for sequences like:

```
LDR     R0, =encrypted_string_1    ; Load address of encrypted data
BL      decrypt_function           ; Call decryption routine
MOV     R1, R0                     ; Use returned pointer
BL      printf                     ; Pass to string function
```

The function called repeatedly before string operations is likely the decryption routine.

**Sources:** [tasks/string_encryption/task.md:11]()

## Reverse Engineering the Algorithm

### Analysis Process

1. **Examine Assembly Code**: Review the decryption function's implementation
2. **Identify Operations**: Look for common patterns:
   - XOR operations (`EOR` in ARM)
   - Loop structures (byte-by-byte processing)
   - Key material (hardcoded constants)
   - Length calculations

3. **Understand Data Flow**: Trace how input bytes are transformed to output

4. **Note Special Cases**: Check for null terminators, length prefixes, or other metadata

**Sources:** [tasks/string_encryption/task.md:13-14]()

### Example Algorithm Patterns

```mermaid
graph LR
    subgraph "Common Encryption Schemes"
        XOR["XOR Cipher<br/>byte ^ key"]
        ROT["ROT-N Cipher<br/>byte + offset"]
        SUB["Substitution<br/>lookup_table[byte]"]
        MULTI["Multi-byte XOR<br/>byte ^ key[i % keylen]"]
    end
    
    Input["Encrypted Byte"] --> XOR
    Input --> ROT
    Input --> SUB
    Input --> MULTI
    
    XOR --> Output["Decrypted Byte"]
    ROT --> Output
    SUB --> Output
    MULTI --> Output
```

**Title:** Common String Encryption Algorithms

**Sources:** [tasks/string_encryption/task.md:13-14]()

## Implementation Strategy

### Decryption Script Development

After understanding the algorithm, implement a Python script to decrypt all strings:

1. **Extract Encrypted Data**: Locate encrypted byte arrays in the binary
   - Use tools like `objdump`, `readelf`, or hex editors
   - Parse `.rodata` section for suspicious byte sequences

2. **Port Algorithm**: Translate assembly operations to Python
   ```python
   def decrypt(encrypted_bytes):
       decrypted = bytearray()
       for byte in encrypted_bytes:
           decrypted.append(byte ^ KEY)  # Example: simple XOR
       return decrypted.decode('utf-8')
   ```

3. **Batch Processing**: Decrypt all identified encrypted strings

4. **Validation**: Compare output with runtime behavior observed in Step 1

**Sources:** [tasks/string_encryption/task.md:14-15]()

## Analysis Workflow Detail

```mermaid
sequenceDiagram
    participant Student
    participant Container as "Docker Container"
    participant Binary as "strxdecrypt.armv7"
    participant Strings as "strings Command"
    participant RE_Tool as "Ghidra/Binary Ninja"
    participant Script as "Python Decryption Script"
    
    Student->>Container: Execute binary
    Container->>Binary: Run
    Binary-->>Student: Observe runtime output
    
    Student->>Strings: strings strxdecrypt.armv7
    Strings-->>Student: Show plaintext artifacts only
    Note over Student: Encrypted strings appear as gibberish
    
    Student->>RE_Tool: Load strxdecrypt.armv7
    RE_Tool-->>Student: Disassembly + Decompilation
    
    Student->>RE_Tool: Search for decryption function
    Note over RE_Tool: Look for:<br/>- Multiple xrefs<br/>- Small function<br/>- Array parameter
    
    Student->>RE_Tool: Analyze algorithm
    RE_Tool-->>Student: Understand encryption scheme
    
    Student->>Script: Implement decryption routine
    Script->>Binary: Extract encrypted strings
    Script-->>Student: Decrypted plaintext
    
    Student->>Student: Verify against runtime output
```

**Title:** Detailed String Encryption Analysis Sequence

**Sources:** [tasks/string_encryption/task.md:5-15]()

## Tool Compatibility

### Binary Ninja Free Limitation

Binary Ninja Free edition does not support AArch64 architecture. The task provides both versions:

| Binary Variant | Architecture | Tool Compatibility |
|----------------|--------------|-------------------|
| `strxdecrypt` (default) | AArch64 | Ghidra, Binary Ninja Licensed |
| `strxdecrypt.armv7` | ARMv7 | Ghidra, Binary Ninja Free |

Students using Binary Ninja Free must use the `*.armv7` variant for this task.

**Sources:** [tasks/string_encryption/task.md:11]()

## Key Learning Outcomes

Upon completion, students will be able to:

1. **Recognize** string encryption artifacts in binaries through static analysis
2. **Locate** decryption functions using cross-reference analysis and call patterns
3. **Reverse engineer** simple encryption algorithms from assembly code
4. **Implement** decryption routines in high-level languages
5. **Understand** why dynamic analysis alone is insufficient for comprehensive malware analysis

This task bridges basic reverse engineering (patching, string extraction) with advanced techniques (cryptography detection, obfuscation analysis), preparing students for real-world malware analysis scenarios.

**Sources:** [tasks/string_encryption/task.md:1-15]()

## Related Concepts

```mermaid
graph TB
    StringEnc["String Encryption Task<br/>(This Task)"]
    
    Basic["Basic Tasks"]
    License["License Check Task<br/>Hardcoded strings"]
    Game["Game Cracking Task<br/>Simple strings"]
    
    Intermediate["Intermediate Tasks"]
    Keygen1["Keygenning 1<br/>Algorithm reversal"]
    Keygen2["Keygenning 2<br/>Complex validation"]
    
    Advanced["Advanced Tasks"]
    Crypto["Crypto Detection<br/>AES/EVP analysis"]
    AntiPatch["Anti-Patching<br/>Code checksums"]
    Obfuscation["Obfuscation Analysis<br/>Control flow flattening"]
    
    Basic --> License
    Basic --> Game
    
    Intermediate --> Keygen1
    Intermediate --> Keygen2
    Intermediate --> StringEnc
    
    Advanced --> Crypto
    Advanced --> AntiPatch
    Advanced --> Obfuscation
    
    StringEnc -.->|"Builds on"| License
    StringEnc -.->|"Leads to"| Crypto
    StringEnc -.->|"Related"| Keygen1
```

**Title:** String Encryption Task in Workshop Progression

**Sources:** [tasks/string_encryption/task.md:1-15]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section covers the most technically sophisticated reverse engineering challenges in the workshop. These tasks introduce advanced defensive techniques commonly encountered in real-world firmware and security-critical software: cryptographic operations with hardcoded secrets, anti-tampering mechanisms, and various code obfuscation methods.

The three advanced tasks are:
- **Cryptography Detection** - Identifying cryptographic library calls and extracting key material
- **Anti-Patching Techniques** - Understanding and bypassing integrity checks
- **Obfuscation Analysis** - Deobfuscating control flow and arithmetic transformations

For basic reverse engineering tasks focused on simple cracking and patching, see [Basic Reverse Engineering](#4.2). For intermediate keygenning and string decryption, see [Intermediate Techniques](#4.3). For specialized firmware analysis techniques, see [Firmware Analysis](#4.5).

**Sources:** [README.md:80-85]()

---

## Advanced Tasks Overview

The following table summarizes the three advanced tasks, their primary techniques, and recommended analysis tools:

| Task | Directory | Architecture | Primary Techniques | Difficulty |
|------|-----------|--------------|-------------------|------------|
| Cryptography Detection | `tasks/crypto_detection/` | AArch64 | EVP API analysis, key/IV backtracking, AES decryption verification | High (★0.80) |
| Anti-Patching | `tasks/license_check_anti_patching/` | AArch64/ARMv7 | CRC checksumming, code integrity guards, bypass strategies | Medium-High (★0.61) |
| Obfuscation Analysis | `tasks/fibonacci_obfuscation/` | AArch64/ARMv7 | Switch flattening, computed goto, opaque predicates, arithmetic obfuscation, VM obfuscation | High (★0.80) |

All three tasks require proficiency with Ghidra or Binary Ninja and assume familiarity with basic reverse engineering workflows from earlier tasks. The tasks are independent and can be attempted in any order, though **cryptography detection** provides useful background for identifying library functions, while **obfuscation analysis** represents the most complex challenge in the workshop.

**Sources:** [README.md:50-86]()

---

## Task Architecture and Relationships

The diagram below shows how the three advanced tasks relate to common real-world defensive techniques and their analysis requirements:

**Diagram: Advanced Task Taxonomy and Defensive Techniques**

```mermaid
graph TB
    subgraph DefensiveTechniques["Real-World Defensive Techniques"]
        CRYPTO["Cryptographic Protection<br/>Encrypted data/communications"]
        INTEGRITY["Integrity Verification<br/>Anti-tampering checks"]
        OBFUSC["Code Obfuscation<br/>Anti-analysis transformations"]
    end
    
    subgraph AdvancedTasks["Workshop Advanced Tasks"]
        CRYPTO_TASK["tasks/crypto_detection/<br/>EVP AES implementation<br/>Hardcoded key/IV"]
        ANTI_TASK["tasks/license_check_anti_patching/<br/>CRC32 checksumming<br/>License validation"]
        OBFUSC_TASK["tasks/fibonacci_obfuscation/<br/>Multiple obfuscation techniques<br/>Fibonacci computation"]
    end
    
    subgraph AnalysisApproach["Analysis Approaches"]
        LIBID["Library Function Identification<br/>Recognize stdlib/OpenSSL patterns"]
        DATAFLOW["Data Flow Analysis<br/>Backtrack parameters"]
        VERIFY["External Verification<br/>OpenSSL CLI, test vectors"]
        
        STATIC["Static Integrity Analysis<br/>Locate checksum computation"]
        PATCH_STRAT["Bypass Strategies<br/>NOP, conditional flip, data modification"]
        
        DEOBFUSC["Deobfuscation Techniques<br/>Simplification, pattern recognition"]
        NORMALIZE["Code Normalization<br/>Reconstruct original logic"]
    end
    
    CRYPTO -->|"Teaches"| CRYPTO_TASK
    INTEGRITY -->|"Teaches"| ANTI_TASK
    OBFUSC -->|"Teaches"| OBFUSC_TASK
    
    CRYPTO_TASK -->|"Requires"| LIBID
    CRYPTO_TASK -->|"Requires"| DATAFLOW
    CRYPTO_TASK -->|"Requires"| VERIFY
    
    ANTI_TASK -->|"Requires"| STATIC
    ANTI_TASK -->|"Requires"| PATCH_STRAT
    
    OBFUSC_TASK -->|"Requires"| DEOBFUSC
    OBFUSC_TASK -->|"Requires"| NORMALIZE
    
    LIBID -.->|"Also useful for"| ANTI_TASK
    STATIC -.->|"Foundation for"| OBFUSC_TASK
```

**Sources:** [README.md:80-85]()

---

## Cryptography Detection Task

The `tasks/crypto_detection/` task focuses on identifying and analyzing cryptographic operations in compiled binaries. This task teaches students to recognize cryptographic library APIs (specifically OpenSSL's EVP interface), backtrack key and initialization vector (IV) parameters, and verify cryptographic operations externally.

### Task Structure

```
tasks/crypto_detection/
├── samples/
│   ├── aes_detect.aarch64     # Main AArch64 binary
│   └── (source code)          # C source showing EVP usage
└── task.md                    # Assignment and hints
```

### Key Techniques

The cryptography detection workflow involves:

1. **Library Function Identification** - Recognizing EVP API calls (`EVP_EncryptInit_ex`, `EVP_EncryptUpdate`, `EVP_EncryptFinal_ex`)
2. **Parameter Backtracking** - Tracing key and IV values from their initialization to usage
3. **Algorithm Recognition** - Identifying cipher type (e.g., `EVP_aes_256_cbc`)
4. **External Verification** - Using OpenSSL command-line tools to reproduce encryption/decryption independently

### Analysis Workflow

**Diagram: Cryptographic Analysis Pipeline**

```mermaid
flowchart TD
    START["Binary: aes_detect.aarch64"]
    
    STRINGS["Identify Crypto Indicators<br/>strings, function imports"]
    EVP_CALLS["Locate EVP Function Calls<br/>EVP_EncryptInit_ex<br/>EVP_EncryptUpdate<br/>EVP_EncryptFinal_ex"]
    
    CIPHER["Determine Cipher Type<br/>EVP_aes_256_cbc parameter"]
    KEY_IV["Backtrack Key/IV Parameters<br/>Follow data references"]
    
    EXTRACT["Extract Key Material<br/>Hardcoded buffers in .rodata"]
    
    VERIFY_INTERNAL["Observe Internal Behavior<br/>Run in Docker container"]
    VERIFY_EXTERNAL["External Verification<br/>openssl enc -aes-256-cbc -K ... -iv ..."]
    
    SUCCESS["Successfully Decrypted<br/>Verify plaintext matches"]
    
    START --> STRINGS
    STRINGS --> EVP_CALLS
    EVP_CALLS --> CIPHER
    EVP_CALLS --> KEY_IV
    
    CIPHER --> EXTRACT
    KEY_IV --> EXTRACT
    
    EXTRACT --> VERIFY_INTERNAL
    EXTRACT --> VERIFY_EXTERNAL
    
    VERIFY_INTERNAL --> SUCCESS
    VERIFY_EXTERNAL --> SUCCESS
```

### Common OpenSSL EVP Patterns

The following table shows typical EVP API call patterns found in AArch64/ARM binaries:

| API Function | Purpose | Key Parameters | Typical Usage |
|--------------|---------|----------------|---------------|
| `EVP_EncryptInit_ex` | Initialize encryption | `EVP_CIPHER_CTX *ctx`, `EVP_CIPHER *type`, `key`, `iv` | Sets up cipher context with algorithm |
| `EVP_EncryptUpdate` | Encrypt data chunk | `ctx`, `out`, `outlen`, `in`, `inlen` | Process plaintext blocks |
| `EVP_EncryptFinal_ex` | Finalize encryption | `ctx`, `out`, `outlen` | Handle padding, final block |
| `EVP_aes_256_cbc` | AES-256-CBC selector | None (returns cipher struct) | Passed to Init function |
| `EVP_aes_128_ctr` | AES-128-CTR selector | None | Alternative cipher mode |

In Ghidra/Binary Ninja, these appear as external function calls with specific parameter patterns. Key and IV data are often stored in `.rodata` or passed as stack/register arguments.

**Sources:** [README.md:81]()

---

## Anti-Patching Mechanisms Task

The `tasks/license_check_anti_patching/` task demonstrates integrity verification mechanisms used to detect binary modification. This task extends basic patching knowledge (from [License Check Task](#4.2.1)) by introducing **code checksumming** defensive techniques.

### Task Structure

```
tasks/license_check_anti_patching/
├── samples/
│   ├── license_check_crc.aarch64    # AArch64 with CRC guard
│   ├── license_check_crc.armv7      # ARMv7 companion binary
│   └── (source code)                # Shows CRC implementation
└── task.md                          # Assignment and bypass strategies
```

### CRC Guard Mechanisms

Anti-patching techniques typically involve:

1. **Code Checksum Computation** - Calculate CRC32/hash of critical code sections
2. **Integrity Verification** - Compare computed checksum against expected value
3. **Tamper Response** - Alter behavior or exit if mismatch detected

**Diagram: Anti-Patching Control Flow**

```mermaid
flowchart TD
    ENTRY["Program Entry"]
    
    LICENSE_CHECK["License Validation Function<br/>Check serial number"]
    
    CRC_REGION["Protected Code Region<br/>License check implementation"]
    
    CRC_COMPUTE["Compute CRC32<br/>crc32() over code bytes"]
    CRC_EXPECTED["Expected CRC Value<br/>Hardcoded constant"]
    
    CRC_COMPARE["Compare CRC Values<br/>computed == expected"]
    
    TAMPER_DETECTED["Tamper Detected Path<br/>Reject license / exit"]
    NORMAL_PATH["Normal Execution Path<br/>Proceed with validation"]
    
    SUCCESS["License Valid<br/>Unlock features"]
    FAIL["License Invalid<br/>Restricted mode"]
    
    ENTRY --> CRC_COMPUTE
    CRC_COMPUTE --> CRC_EXPECTED
    CRC_EXPECTED --> CRC_COMPARE
    
    CRC_COMPARE -->|"Mismatch"| TAMPER_DETECTED
    CRC_COMPARE -->|"Match"| NORMAL_PATH
    
    NORMAL_PATH --> LICENSE_CHECK
    
    LICENSE_CHECK -->|"Valid"| SUCCESS
    LICENSE_CHECK -->|"Invalid"| FAIL
    
    CRC_REGION -.->|"Checksummed"| CRC_COMPUTE
```

### Bypass Strategies

Students learn multiple approaches to defeating anti-patching:

| Strategy | Method | Complexity | Pros | Cons |
|----------|--------|------------|------|------|
| **NOP the CRC check** | Overwrite comparison/branch with NOPs | Low | Simple, direct | May trigger secondary checks |
| **Flip conditional** | Change branch condition (e.g., `BEQ` → `BNE`) | Low | Minimal modification | Detection depends on single instruction |
| **Patch expected value** | Update hardcoded CRC constant | Medium | Maintains check logic | Requires recomputing CRC |
| **Hook CRC function** | Replace `crc32()` to return expected value | High | Elegant, reusable | Requires function identification |

The task encourages students to try multiple approaches and understand trade-offs between simplicity and stealth.

**Sources:** [README.md:83]()

---

## Code Obfuscation Techniques Task

The `tasks/fibonacci_obfuscation/` task presents the most complex challenge in the workshop: analyzing heavily obfuscated implementations of a simple algorithm (Fibonacci sequence computation). This task demonstrates multiple obfuscation techniques simultaneously and teaches deobfuscation methodologies.

### Task Structure

```
tasks/fibonacci_obfuscation/
├── samples/
│   ├── fibonacci_clean.aarch64         # Reference implementation
│   ├── fibonacci_obfuscated.aarch64    # Combined obfuscations
│   ├── fibonacci_*.armv7               # ARMv7 variants
│   └── (source code)                   # Clean + obfuscated sources
└── task.md                             # Technique explanations
```

### Obfuscation Technique Taxonomy

The task covers five major obfuscation categories:

**Diagram: Obfuscation Techniques in Fibonacci Task**

```mermaid
graph TB
    CLEAN["fibonacci_clean.aarch64<br/>Straightforward implementation<br/>Simple loop/recursion"]
    
    subgraph ObfuscationTypes["Obfuscation Techniques"]
        FLATTEN["Control Flow Flattening<br/>Switch-based dispatcher<br/>State machine pattern"]
        
        COMPUTED["Computed Goto<br/>Indirect jumps via function pointers<br/>Dynamic control transfer"]
        
        OPAQUE["Opaque Predicates<br/>Always-true/false conditions<br/>Dead code insertion"]
        
        ARITH["Arithmetic Obfuscation<br/>MBA (Mixed Boolean-Arithmetic)<br/>Complex equivalent expressions"]
        
        VM["VM Obfuscation<br/>Custom bytecode interpreter<br/>Instruction dispatch loop"]
    end
    
    OBFUSC["fibonacci_obfuscated.aarch64<br/>Combined techniques<br/>Heavily transformed"]
    
    CLEAN -.->|"Baseline for comparison"| FLATTEN
    CLEAN -.->|"Baseline for comparison"| COMPUTED
    CLEAN -.->|"Baseline for comparison"| OPAQUE
    CLEAN -.->|"Baseline for comparison"| ARITH
    CLEAN -.->|"Baseline for comparison"| VM
    
    FLATTEN -->|"Applied to"| OBFUSC
    COMPUTED -->|"Applied to"| OBFUSC
    OPAQUE -->|"Applied to"| OBFUSC
    ARITH -->|"Applied to"| OBFUSC
    VM -->|"Applied to"| OBFUSC
```

### Detailed Technique Analysis

#### Switch Flattening (Control Flow Flattening)

Transforms structured control flow into a state machine with dispatcher:

**Original Pattern:**
```
if (condition) {
    block_A();
} else {
    block_B();
}
block_C();
```

**Flattened Pattern:**
```
state = STATE_INIT;
while (true) {
    switch (state) {
        case STATE_INIT:
            state = condition ? STATE_A : STATE_B;
            break;
        case STATE_A:
            block_A();
            state = STATE_C;
            break;
        case STATE_B:
            block_B();
            state = STATE_C;
            break;
        case STATE_C:
            block_C();
            return;
    }
}
```

**Recognition in Ghidra/Binary Ninja:**
- Large switch statement at function start
- State variable updated in each case
- Infinite loop wrapper (`while (1)`)

#### Computed Goto (Indirect Jumps)

Uses function pointer tables or register-indirect jumps:

**Recognition Pattern:**
- Jump tables loaded from `.rodata`
- Indirect branch instructions: `BR` (AArch64), `BX` (ARMv7)
- Address computation before jump

**Example Assembly (AArch64):**
```
adrp  x8, jump_table@PAGE
add   x8, x8, jump_table@PAGEOFF
ldr   x8, [x8, x9, lsl #3]
br    x8
```

#### Opaque Predicates

Conditions whose outcome is known at compile-time but obscured:

**Common Patterns:**
- `if ((x * x) >= 0)` - Always true for integers
- `if ((x & 1) == 0 || (x & 1) == 1)` - Always true
- Complex arithmetic that reduces to constant

**Dead Code Insertion:**
- Branches that never execute in practice
- Inflate code size and confuse analysis

#### Arithmetic Obfuscation (MBA)

Replaces simple operations with complex equivalent expressions:

**Example Transformations:**

| Original | MBA Equivalent |
|----------|---------------|
| `x + y` | `(x ^ y) + 2 * (x & y)` |
| `x - y` | `(x ^ y) - 2 * (~x & y)` |
| `x * 2` | `(x ^ (x << 1)) + (x << 1)` |

**Recognition:**
- Unusually complex arithmetic for simple operations
- Excessive bitwise operations (`&`, `|`, `^`, `~`)
- No clear semantic purpose

#### VM Obfuscation

Implements custom virtual machine to execute bytecode:

**VM Components:**
```
- Bytecode buffer (instruction stream)
- Virtual registers/stack
- Instruction decoder
- Dispatch loop
- Instruction handlers
```

**Recognition in Binary:**
- Fetch-decode-execute loop pattern
- Large switch on opcode value
- Virtual program counter update
- Handler functions for each instruction type

**Sources:** [README.md:85]()

---

## Common Analysis Workflow for Advanced Tasks

Regardless of the specific technique, advanced tasks follow a systematic analysis methodology:

**Diagram: Generalized Advanced Task Analysis Workflow**

```mermaid
flowchart TD
    START["Receive Binary Sample<br/>tasks/*/samples/*.aarch64"]
    
    BASIC["Basic Reconnaissance<br/>file, strings, readelf"]
    EXECUTE["Runtime Observation<br/>Execute in Docker container<br/>Observe behavior"]
    
    STATIC["Static Analysis<br/>Load in Ghidra/Binary Ninja"]
    ENTRY["Identify Entry Points<br/>main(), _start, exported functions"]
    
    TECHNIQUE_ID["Technique Identification<br/>Recognize patterns"]
    
    CRYPTO_PATH["Cryptographic Functions<br/>Library imports, EVP patterns"]
    INTEGRITY_PATH["Integrity Checks<br/>Checksum computations"]
    OBFUSC_PATH["Obfuscation Patterns<br/>Switch, indirect jumps, complex arithmetic"]
    
    CRYPTO_ANALYSIS["Crypto Analysis<br/>Backtrack key/IV<br/>External verification"]
    
    INTEGRITY_ANALYSIS["Integrity Analysis<br/>Map checksum regions<br/>Identify expected values"]
    
    OBFUSC_ANALYSIS["Deobfuscation<br/>Simplify control flow<br/>Normalize arithmetic"]
    
    BYPASS["Develop Bypass Strategy<br/>Patch, hook, or modify"]
    
    VERIFY["Verification<br/>Test modified binary"]
    
    SUCCESS["Task Complete<br/>Document findings"]
    
    START --> BASIC
    BASIC --> EXECUTE
    EXECUTE --> STATIC
    STATIC --> ENTRY
    ENTRY --> TECHNIQUE_ID
    
    TECHNIQUE_ID --> CRYPTO_PATH
    TECHNIQUE_ID --> INTEGRITY_PATH
    TECHNIQUE_ID --> OBFUSC_PATH
    
    CRYPTO_PATH --> CRYPTO_ANALYSIS
    INTEGRITY_PATH --> INTEGRITY_ANALYSIS
    OBFUSC_PATH --> OBFUSC_ANALYSIS
    
    CRYPTO_ANALYSIS --> BYPASS
    INTEGRITY_ANALYSIS --> BYPASS
    OBFUSC_ANALYSIS --> BYPASS
    
    BYPASS --> VERIFY
    VERIFY --> SUCCESS
```

**Sources:** [README.md:80-85]()

---

## Tool Selection for Advanced Tasks

Different tools provide advantages for specific advanced techniques:

| Technique | Ghidra Advantages | Binary Ninja Advantages | Recommended Tool |
|-----------|-------------------|-------------------------|------------------|
| **Cryptography Detection** | Strong library recognition, decompiler shows EVP patterns clearly | Cleaner decompilation, type inference | Either (Ghidra for free) |
| **Anti-Patching** | Built-in hex editor, patch analysis plugins | Patch analysis, binary patching workflow | Either |
| **Control Flow Flattening** | Graph view, automatic switch recovery | Control flow graph clarity, medium-level IL | Binary Ninja (if licensed) |
| **Arithmetic Obfuscation** | Built-in simplification, decompiler | MLIL/HLIL simplification, expression folding | Binary Ninja (if licensed) |
| **VM Obfuscation** | Manual analysis, scripting API | Cleaner handler identification, IL analysis | Ghidra (free, scriptable) |

**Note:** All tasks provide both AArch64 (`.aarch64`) and ARMv7 (`.armv7`) variants where applicable. Binary Ninja Free only supports ARMv7, so free users should analyze the `.armv7` files. Ghidra supports both architectures.

**Sources:** [README.md:40-48]()

---

## Prerequisites and Preparation

Before attempting advanced tasks, students should have completed:

1. **Basic Tasks** ([Section 4.2](#4.2)) - Understanding binary patching workflow
2. **Intermediate Tasks** ([Section 4.3](#4.3)) - Experience with data flow analysis and string decryption
3. **Docker Environment** ([Section 2.2](#2.2)) - Comfortable executing ARM binaries in container
4. **Tool Proficiency** - Familiarity with Ghidra or Binary Ninja decompiler, graph views, and basic scripting

Advanced tasks assume working knowledge of:
- ARM/AArch64 assembly fundamentals
- Function calling conventions (AAPCS)
- Standard library functions
- Control flow graphs and basic program analysis concepts

**Sources:** [README.md:50-86]()

---

## Summary

The advanced topics section represents the culmination of workshop material, challenging students with realistic defensive techniques encountered in production firmware and security-sensitive software. These tasks develop skills directly applicable to:

- Malware analysis (crypto usage patterns, obfuscation)
- Vulnerability research (bypassing integrity checks)
- Firmware security assessment (identifying sensitive operations)
- Software protection evaluation (understanding and defeating anti-tampering)

Completion of all three advanced tasks demonstrates proficiency in sophisticated reverse engineering techniques and prepares students for real-world firmware analysis challenges.

**Sources:** [README.md:1-13](), [README.md:80-85]()

---

# Page: Cryptography Detection Task

# Cryptography Detection Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/crypto_detection/samples/aes_detect](tasks/crypto_detection/samples/aes_detect)
- [tasks/crypto_detection/samples/aes_detect.armv7](tasks/crypto_detection/samples/aes_detect.armv7)
- [tasks/crypto_detection/samples/aes_detect.c](tasks/crypto_detection/samples/aes_detect.c)
- [tasks/crypto_detection/samples/secret.bin](tasks/crypto_detection/samples/secret.bin)
- [tasks/crypto_detection/task.md](tasks/crypto_detection/task.md)
- [tasks/fibonacci_obfuscation/samples/fib_obfuscated.armv7](tasks/fibonacci_obfuscation/samples/fib_obfuscated.armv7)

</details>



## Purpose and Scope

This page documents the **Cryptography Detection Task** (`tasks/crypto_detection/`), an advanced reverse engineering exercise focused on identifying and extracting hardcoded cryptographic keys from compiled binaries. Students learn to locate OpenSSL EVP API calls, backtrack function parameters to their origins in `.rodata`, and reconstruct obfuscated key material.

For other advanced reverse engineering topics, see [Anti-Patching Techniques Task](#4.4.2) and [Obfuscation Analysis Task](#4.4.3). For introductory reverse engineering concepts, see [ELF Basics](#4.1).

**Sources:** [tasks/crypto_detection/task.md:1-14]()

---

## Task Overview

The task provides a dynamically-linked Linux binary that performs AES-128-CBC decryption on an input file using hardcoded cryptographic parameters. Students must reverse engineer the binary to extract the 16-byte encryption key and 16-byte initialization vector (IV), then verify their findings using OpenSSL command-line tools.

### Available Binaries

| Binary Variant | Architecture | Purpose |
|---|---|---|
| `aes_detect` | AArch64 | Default target for Ghidra and Binary Ninja Licensed |
| `aes_detect.armv7` | ARMv7 (32-bit) | Compatible with Binary Ninja Free |
| `secret.bin` | N/A (data) | Encrypted test input |

**Sources:** [tasks/crypto_detection/task.md:1-14](), [tasks/crypto_detection/samples/]()

---

## Program Architecture

### High-Level Component Flow

```mermaid
graph TD
    Main["main()<br/>(CLI argument parsing)"]
    OpenFiles["File I/O<br/>fopen() calls"]
    DoDecrypt["do_decrypt()<br/>(AES orchestration)"]
    EVPInit["EVP_DecryptInit_ex()<br/>(Setup cipher context)"]
    EVPUpdate["EVP_DecryptUpdate()<br/>(Process ciphertext)"]
    EVPFinal["EVP_DecryptFinal_ex()<br/>(Finalize & padding)"]
    KeyIV["Key/IV Data<br/>(.rodata section)"]
    
    Main --> OpenFiles
    Main --> DoDecrypt
    DoDecrypt --> EVPInit
    DoDecrypt --> EVPUpdate
    DoDecrypt --> EVPFinal
    EVPInit --> KeyIV
    
    KeyIV -.->|"XOR obfuscated"| EVPInit
```

**Diagram: Program execution flow from command-line parsing through EVP API decryption**

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:83-167]()

### Command-Line Interface

The binary expects two mandatory arguments:

```
./aes_detect --in <ciphertext_file> --out <plaintext_file>
```

Argument parsing occurs in `main()` via `strcmp()` calls on `argv[]` elements. Missing or incorrect arguments trigger a usage message and call to `abort()`.

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:140-167]()

---

## Cryptographic Implementation Details

### OpenSSL EVP API Call Chain

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant DD as "do_decrypt()"
    participant CTX as "EVP_CIPHER_CTX"
    participant EVP as "OpenSSL EVP API"
    participant RO as ".rodata<br/>(key_xor[], iv_xor[])"
    
    Main->>DD: Call do_decrypt(in_fp, out_fp)
    DD->>EVP: EVP_CIPHER_CTX_new()
    EVP-->>DD: Return ctx pointer
    DD->>RO: Load key_xor[16]
    DD->>RO: Load iv_xor[16]
    DD->>DD: XOR deobfuscation loop
    DD->>EVP: EVP_DecryptInit_ex(ctx, EVP_aes_128_cbc(), NULL, key, iv)
    DD->>EVP: EVP_DecryptUpdate(ctx, out_buf, &out_len, in_buf, in_len)
    DD->>EVP: EVP_DecryptFinal_ex(ctx, out_buf+out_len, &final_len)
    EVP-->>DD: Return decryption status
    DD->>EVP: EVP_CIPHER_CTX_free(ctx)
```

**Diagram: Cryptographic API interaction sequence showing key/IV flow from .rodata**

The critical reverse engineering target is `EVP_DecryptInit_ex()`, which receives pointers to the deobfuscated key and IV buffers as its 4th and 5th arguments.

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:83-138]()

### Key and IV Obfuscation Scheme

The actual cryptographic parameters stored in `.rodata` are XOR-obfuscated with a single-byte mask (`MASK = 0x56`):

| Parameter | Cleartext (hex) | Obfuscated Storage (hex) |
|---|---|---|
| **AES-128 Key** | `2b7e151628aed2a6abf7158809cf4f3c` | Each byte XOR 0x56 |
| **IV** | `000102030405060708090a0b0c0d0e0f` | Each byte XOR 0x56 |

```mermaid
graph LR
    RO[".rodata Arrays<br/>key_xor[16]<br/>iv_xor[16]"]
    Loop["Deobfuscation Loop<br/>for(i=0; i<16; i++)<br/>key[i] = key_xor[i] ^ 0x56"]
    Stack["Stack Buffers<br/>unsigned char key[16]<br/>unsigned char iv[16]"]
    EVP["EVP_DecryptInit_ex()<br/>Parameter 4: key*<br/>Parameter 5: iv*"]
    
    RO --> Loop
    Loop --> Stack
    Stack --> EVP
```

**Diagram: Key material transformation from .rodata through XOR deobfuscation to EVP API**

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:37-45](), [tasks/crypto_detection/samples/aes_detect.c:96-106]()

---

## Analysis Workflow

### Step 1: Binary Execution and Behavior Observation

```bash
# Inside Docker container
cd /work/tasks/crypto_detection/samples
./aes_detect --in secret.bin --out plain.txt
cat plain.txt
```

Expected output: `ok: wrote plain.txt` followed by readable plaintext content.

**Sources:** [tasks/crypto_detection/task.md:5-6]()

### Step 2: Disassembly and Function Identification

Open `aes_detect` (or `aes_detect.armv7` for Binary Ninja Free) in your reverse engineering tool:

**Key functions to locate:**
- `main` - Entry point, argument parsing
- `do_decrypt` - Contains EVP API calls
- Imported functions: `EVP_aes_128_cbc`, `EVP_DecryptInit_ex`, `EVP_DecryptUpdate`, `EVP_DecryptFinal_ex`

```mermaid
graph TD
    Import["Imports Section<br/>(PLT/GOT references)"]
    EVP_aes["EVP_aes_128_cbc@plt"]
    EVP_Init["EVP_DecryptInit_ex@plt"]
    EVP_Update["EVP_DecryptUpdate@plt"]
    EVP_Final["EVP_DecryptFinal_ex@plt"]
    
    DoDecrypt["do_decrypt() function<br/>(xrefs to EVP functions)"]
    
    Import --> EVP_aes
    Import --> EVP_Init
    Import --> EVP_Update
    Import --> EVP_Final
    
    DoDecrypt --> EVP_aes
    DoDecrypt --> EVP_Init
    DoDecrypt --> EVP_Update
    DoDecrypt --> EVP_Final
```

**Diagram: Symbol resolution strategy - locate EVP imports, find cross-references**

**Sources:** [tasks/crypto_detection/task.md:7-9]()

### Step 3: Parameter Backtracking

At the `EVP_DecryptInit_ex()` call site, identify the registers/stack locations holding the key and IV pointers (typically 4th and 5th parameters in the calling convention). Trace these pointers backward to:

1. **Stack buffer allocations** (local variables in `do_decrypt`)
2. **Loop operations** performing XOR with constant `0x56`
3. **Memory loads** from `.rodata` section (obfuscated key/IV arrays)

**Sources:** [tasks/crypto_detection/task.md:9-10](), [tasks/crypto_detection/samples/aes_detect.c:96-106]()

### Step 4: Data Extraction from .rodata

Navigate to the `.rodata` section addresses referenced by the XOR deobfuscation loop. Extract 16 bytes for the key and 16 bytes for the IV. Apply XOR with `0x56` to each byte:

```
deobfuscated_byte = obfuscated_byte XOR 0x56
```

**Expected results:**
- **Key**: `2b 7e 15 16 28 ae d2 a6 ab f7 15 88 09 cf 4f 3c`
- **IV**: `00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f`

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:37-45]()

---

## Verification with OpenSSL

### Command-Line Decryption

Use the extracted key and IV to decrypt `secret.bin` manually:

```bash
openssl enc -aes-128-cbc -d \
  -K 2b7e151628aed2a6abf7158809cf4f3c \
  -iv 000102030405060708090a0b0c0d0e0f \
  -in secret.bin \
  -out plain_decrypted.txt
```

Compare `plain_decrypted.txt` with the output from running `./aes_detect`. They should be identical.

**Sources:** [tasks/crypto_detection/task.md:11-14](), [tasks/crypto_detection/samples/aes_detect.c:14-24]()

### Verification Test Vector

The source code documents the test vector for reference:

```c
// Plaintext (16 bytes): "The quick brown "
// AES-128-CBC key:      2b7e151628aed2a6abf7158809cf4f3c
// IV:                   000102030405060708090a0b0c0d0e0f
```

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:14-24]()

---

## Technical Implementation Notes

### Static vs Dynamic Linking

The build instructions in the source file show both static and dynamic linking options:

**Static build** (all dependencies embedded):
```bash
gcc -O2 -static aes_detect.c -o aes_detect \
  -Wl,--start-group -lcrypto -lzstd -lz -ldl -lpthread -Wl,--end-group
```

**Dynamic build** (links against system OpenSSL):
```bash
gcc -O2 aes_detect.c -o aes_detect $(pkg-config --cflags --libs openssl)
```

The provided binaries use dynamic linking, visible via imported symbols in the PLT/GOT.

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:6-12]()

### XOR Obfuscation Pattern

The deobfuscation code in `do_decrypt()` follows a simple pattern easily recognizable in disassembly:

```c
unsigned char key[16], iv[16];
for (int i = 0; i < 16; i++) {
    key[i] = key_xor[i] ^ MASK;  // MASK = 0x56
    iv[i]  = iv_xor[i]  ^ MASK;
}
```

In ARM64 disassembly, look for:
- Loop counter from 0 to 15
- Load byte from `.rodata` + offset
- XOR with immediate value `0x56`
- Store byte to stack buffer

**Sources:** [tasks/crypto_detection/samples/aes_detect.c:96-106]()

---

## Learning Objectives

Upon completing this task, students should be able to:

1. **Identify cryptographic library usage** by recognizing EVP API function calls in import tables
2. **Trace function parameters** through ARM calling conventions (registers X0-X7 for AArch64, R0-R3 for ARMv7)
3. **Locate hardcoded secrets** in read-only data sections
4. **Reverse simple obfuscation schemes** such as XOR masking
5. **Validate findings** using external tools (OpenSSL CLI)
6. **Understand the security implications** of hardcoded cryptographic keys in binaries

**Sources:** [tasks/crypto_detection/task.md:1-14]()

---

## Related Source Files

| File Path | Description |
|---|---|
| `tasks/crypto_detection/task.md` | Student-facing task instructions |
| `tasks/crypto_detection/samples/aes_detect` | AArch64 binary (default) |
| `tasks/crypto_detection/samples/aes_detect.armv7` | ARMv7 binary (Binary Ninja Free compatible) |
| `tasks/crypto_detection/samples/aes_detect.c` | Full source code implementation |
| `tasks/crypto_detection/samples/secret.bin` | Encrypted test data (16 bytes) |

**Sources:** [tasks/crypto_detection/]()

---

# Page: Anti-Patching Techniques Task

# Anti-Patching Techniques Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/license_check_anti_patching/samples/license_check_crc.armv7](tasks/license_check_anti_patching/samples/license_check_crc.armv7)
- [tasks/license_check_anti_patching/task.md](tasks/license_check_anti_patching/task.md)

</details>



## Purpose and Scope

This document describes the anti-patching techniques task located in [tasks/license_check_anti_patching/](). The task demonstrates how software can protect itself against binary modification using code checksumming (specifically CRC32). Students learn to identify, analyze, and bypass integrity checks that defend license validation logic from simple patching attacks.

For basic license checking without anti-patching protections, see [License Check Task](#4.2.1). For advanced obfuscation techniques, see [Obfuscation Analysis Task](#4.4.3).

**Sources:** [tasks/license_check_anti_patching/task.md:1-17]()

---

## Overview of Code Checksumming

Code checksumming is a runtime self-protection technique where a program computes a cryptographic or non-cryptographic hash over a protected code region and verifies it matches an expected constant value. The general pattern is:

```
if compute_checksum(code_start, size) != EXPECTED_CHECKSUM {
    exit()
}
```

This prevents attackers from simply patching conditional jumps or NOPing out security checks, as any modification to the protected region will cause the checksum mismatch and program termination.

The `license_check_crc` binary implements this using CRC32 to protect the `check_license` function, making it resistant to naive patching attempts.

**Sources:** [tasks/license_check_anti_patching/task.md:3-6]()

---

## Binary Structure and Components

### File Information

| Property | Value |
|----------|-------|
| Binary Name | `license_check_crc` |
| Architecture | ARMv7 (32-bit ARM) |
| Format | ELF |
| Compiler | GCC 14.3.0 (Debian) |
| Libc | GLIBC 2.4/2.7/2.34 |

### Key Functions

```mermaid
graph TB
    main["main()"]
    check_license["check_license()"]
    crc_verify["CRC Verification Logic"]
    
    main -->|"calls"| crc_verify
    crc_verify -->|"verifies"| check_license
    crc_verify -->|"on mismatch"| abort["abort()"]
    main -->|"calls"| check_license
    check_license -->|"uses"| strcmp["strcmp()"]
    check_license -->|"on success"| puts_success["puts(success_msg)"]
    check_license -->|"on failure"| puts_failure["puts(failure_msg)"]
```

**Sources:** [tasks/license_check_anti_patching/samples/license_check_crc.armv7:1-17]()

### String Constants

The binary contains several identifiable strings that reveal its behavior:

| String | Purpose |
|--------|---------|
| `"--print-crc"` | Debug flag to display CRC value |
| `"CRC32(check_license) = 0x%08X (len=%zu bytes)\n"` | CRC debug output format |
| `"Integrity check failed (got 0x%08X, expected 0x%08X)\n"` | CRC mismatch error message |
| `"Enter your license key: "` | License prompt |
| `"%63s"` | scanf format string (63 char limit) |
| `"Access granted! The premium feature is now unlocked."` | Success message |
| `"Invalid license key. Access denied."` | Failure message |
| `"ABC123-XYZ789"` | Hardcoded correct license key |

**Sources:** [tasks/license_check_anti_patching/samples/license_check_crc.armv7:1-17]()

---

## License Validation Logic

### Program Flow

```mermaid
flowchart TD
    start["Program Start"]
    check_flag{"argc == 2 &&<br/>strcmp(argv[1], '--print-crc') == 0"}
    print_crc["Print CRC value<br/>and exit"]
    run_crc["Run CRC verification<br/>on check_license()"]
    crc_ok{"CRC matches<br/>expected value?"}
    abort_call["fprintf(stderr, 'Integrity check failed...')<br/>abort()"]
    prompt["puts('Enter your license key: ')<br/>scanf('%63s', user_input)"]
    call_check["check_license(user_input)"]
    
    start --> check_flag
    check_flag -->|"Yes"| print_crc
    check_flag -->|"No"| run_crc
    run_crc --> crc_ok
    crc_ok -->|"No"| abort_call
    crc_ok -->|"Yes"| prompt
    prompt --> call_check
```

### check_license Function

The `check_license` function performs the actual license validation:

```mermaid
flowchart LR
    input["User Input"]
    compare["strcmp(input,<br/>'ABC123-XYZ789')"]
    success["puts('Access granted!...')"]
    failure["puts('Invalid license key...')"]
    
    input --> compare
    compare -->|"== 0"| success
    compare -->|"!= 0"| failure
```

This is the target that an attacker would want to patch - making it always take the success branch regardless of input. However, the CRC check protects against this.

**Sources:** [tasks/license_check_anti_patching/task.md:9-12]()

---

## CRC Integrity Check Mechanism

### CRC Calculation Process

The binary implements a CRC32 checksum over the `check_license` function code. The verification happens in `main()` before calling `check_license()`.

```mermaid
sequenceDiagram
    participant M as main()
    participant C as CRC32 Algorithm
    participant CL as check_license
    participant A as abort()
    
    M->>M: Get address of check_license
    M->>M: Calculate function size
    M->>C: compute_crc32(check_license, size)
    C->>CL: Read bytes from function
    C-->>M: computed_crc
    M->>M: Compare with EXPECTED_CRC
    alt CRC mismatch
        M->>A: fprintf(stderr, "Integrity check failed...")<br/>abort()
    else CRC matches
        M->>CL: Proceed to call check_license()
    end
```

### Protected Region

The CRC calculation covers:
- **Start Address**: Beginning of `check_license` function
- **End Address**: End of `check_license` function  
- **Size**: Total bytes of the `check_license` function code
- **Algorithm**: CRC32 (standard polynomial)
- **Expected Value**: Hardcoded constant embedded in binary

This means any modification to the `check_license` function - including patching conditional branches, NOPing instructions, or changing string references - will invalidate the CRC.

**Sources:** [tasks/license_check_anti_patching/task.md:13-14]()

---

## Analysis Workflow

### Step 1: Initial Binary Analysis

```mermaid
flowchart TD
    binary["license_check_crc.armv7"]
    file_cmd["file command"]
    strings_cmd["strings command"]
    readelf_cmd["readelf -a"]
    objdump_cmd["objdump -d"]
    
    binary --> file_cmd
    binary --> strings_cmd
    binary --> readelf_cmd
    binary --> objdump_cmd
    
    file_cmd --> arch["Architecture: ARMv7"]
    strings_cmd --> str_info["Key strings:<br/>- License messages<br/>- CRC debug output<br/>- Correct key"]
    readelf_cmd --> symbols["Symbol table:<br/>- main<br/>- check_license<br/>- correct_license"]
    objdump_cmd --> disasm["Disassembly:<br/>Function boundaries<br/>CRC calculation code"]
```

### Step 2: Disassembly in Ghidra/Binary Ninja

Use Ghidra or Binary Ninja to:
1. Load `license_check_crc.armv7` (use ARMv7 variant for Binary Ninja Free)
2. Auto-analyze the binary
3. Locate `main` function
4. Locate `check_license` function
5. Identify CRC verification code in `main`
6. Identify the license comparison in `check_license`

**Sources:** [tasks/license_check_anti_patching/task.md:9]()

### Step 3: Attempted Patch and Observation

```mermaid
flowchart LR
    identify["Identify branch in<br/>check_license"]
    patch["Patch to always<br/>jump to success"]
    run["Execute patched<br/>binary"]
    observe["Observe:<br/>'Integrity check failed'<br/>abort()"]
    
    identify --> patch
    patch --> run
    run --> observe
```

The binary will detect the modification and abort before reaching the patched code.

**Sources:** [tasks/license_check_anti_patching/task.md:11-12]()

### Step 4: CRC Verification Analysis

Analyze the CRC calculation in `main()`:

1. **Locate CRC function**: Find the CRC32 implementation or library call
2. **Find protected region**: Identify start address (usually `check_license` function address) and size
3. **Find expected value**: Locate the hardcoded expected CRC constant
4. **Understand comparison**: See where computed vs expected CRC are compared
5. **Find abort path**: Identify what happens on mismatch (typically `fprintf` + `abort`)

**Sources:** [tasks/license_check_anti_patching/task.md:13-14]()

---

## Bypass Strategies

### Strategy 1: Patch Outside Protected Region

```mermaid
graph TB
    subgraph "Protected by CRC"
        check_license["check_license()<br/>function code"]
    end
    
    subgraph "Unprotected"
        main["main() function"]
        crc_check["CRC verification code"]
    end
    
    main -->|"calls"| crc_check
    crc_check -->|"verifies"| check_license
    
    patch1["Patch Option 1:<br/>NOP out CRC check in main()"]
    patch2["Patch Option 2:<br/>Force CRC comparison<br/>to always succeed"]
    
    patch1 -.->|"modifies"| crc_check
    patch2 -.->|"modifies"| crc_check
```

**Approach**: Instead of patching `check_license`, patch the CRC verification logic in `main()`:
- NOP out the CRC calculation and comparison
- Force the comparison result to always indicate success
- Patch the conditional branch after CRC check to always skip `abort()`

**Sources:** [tasks/license_check_anti_patching/task.md:15]()

### Strategy 2: Update Expected CRC Value

```mermaid
flowchart LR
    patch_func["1. Patch check_license<br/>function"]
    calc_new["2. Calculate new CRC<br/>using --print-crc"]
    find_const["3. Find hardcoded<br/>expected CRC in binary"]
    update_const["4. Update expected CRC<br/>to new value"]
    
    patch_func --> calc_new
    calc_new --> find_const
    find_const --> update_const
```

**Approach**: 
1. Patch `check_license` as desired
2. Use the `--print-crc` debug flag to calculate the new CRC of modified function
3. Locate the expected CRC constant in the binary
4. Update it to match the new CRC value

**Sources:** [tasks/license_check_anti_patching/task.md:15]()

### Strategy 3: Relocate Patch

```mermaid
graph TB
    orig_check["Original check_license<br/>(protected by CRC)"]
    new_func["New patched function<br/>(at different address)"]
    main_call["Call site in main()"]
    
    main_call -->|"original target"| orig_check
    main_call -.->|"redirect to"| new_func
    
    patch["Patch: Modify call target<br/>in main() to point to<br/>new function"]
    
    patch -.-> main_call
```

**Approach**: 
1. Leave `check_license` unmodified (CRC remains valid)
2. Create a new function with desired behavior elsewhere in binary
3. Patch the call to `check_license` in `main()` to call the new function instead
4. The CRC check passes, but execution flows to modified code

**Sources:** [tasks/license_check_anti_patching/task.md:15]()

### Strategy 4: Runtime Memory Patching

**Approach**: Use a debugger or runtime instrumentation to:
1. Let the binary pass CRC verification
2. After CRC check completes, patch `check_license` in memory
3. Binary continues with modified code

This works because the CRC is only checked once at startup, not continuously.

**Sources:** [tasks/license_check_anti_patching/task.md:15]()

---

## Key Learning Outcomes

Upon completing this task, students should understand:

1. **Self-Protection Mechanisms**: How binaries can defend themselves against modification
2. **CRC32 Algorithm**: Practical application of checksums for integrity verification
3. **Attack Surface Analysis**: Identifying which parts of code are protected vs vulnerable
4. **Bypass Methodology**: Multiple approaches to defeating integrity checks
5. **Defense-in-Depth**: Why single protection mechanisms can be circumvented

**Sources:** [tasks/license_check_anti_patching/task.md:1-17]()

---

## Related Tasks

- **Prerequisites**: [License Check Task](#4.2.1) - Basic binary patching without protections
- **Advanced Topics**: [Obfuscation Analysis Task](#4.4.3) - More sophisticated anti-analysis techniques
- **Complementary**: [Cryptography Detection Task](#4.4.1) - Identifying and bypassing cryptographic validation

**Sources:** [tasks/license_check_anti_patching/task.md:1-17]()

---

# Page: Obfuscation Analysis Task

# Obfuscation Analysis Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/crypto_detection/samples/aes_detect.armv7](tasks/crypto_detection/samples/aes_detect.armv7)
- [tasks/fibonacci_obfuscation/samples/fib_obfuscated.armv7](tasks/fibonacci_obfuscation/samples/fib_obfuscated.armv7)
- [tasks/fibonacci_obfuscation/task.md](tasks/fibonacci_obfuscation/task.md)

</details>



## Purpose and Scope

This page documents the **fibonacci_obfuscation** task, which teaches students how to recognize and analyze common code obfuscation techniques used to hinder reverse engineering. The task presents a Fibonacci number calculator implemented in six different ways: one clean reference implementation and five increasingly complex obfuscated variants. Students learn to identify obfuscation patterns, understand their impact on static analysis, and develop strategies for normalizing or bypassing these protections.

For cryptographic analysis techniques, see [Cryptography Detection Task](#4.4.1). For anti-debugging and integrity checks, see [Anti-Patching Techniques Task](#4.4.2).

**Sources:** [tasks/fibonacci_obfuscation/task.md:1-18]()

## Overview

Code obfuscation transforms program syntax to increase analysis difficulty while preserving semantics. Without obfuscation, decompilers can often reconstruct clean pseudocode from binaries, making algorithms easy to understand. Obfuscation techniques rewrite code to obscure control flow, hide computations behind algebraic identities, and add layers of indirection that must be analyzed iteratively. This task demonstrates how these techniques appear in real binaries and teaches practical de-obfuscation strategies.

**Sources:** [tasks/fibonacci_obfuscation/task.md:1-4]()

## Binary Structure

The task binary `fib_obfuscated` (available in both AArch64 and ARMv7 variants) contains six distinct Fibonacci implementations as separate functions. Each function accepts an integer parameter `n` and returns the nth Fibonacci number using the same algorithm but with different obfuscation techniques applied.

```mermaid
graph TB
    Binary["fib_obfuscated<br/>(AArch64/ARMv7)"]
    
    subgraph "Function Implementations"
        RefFunc["fib_ref()<br/>Reference Implementation<br/>Clean, unobfuscated"]
        FlatSwitch["fib_flat_switch()<br/>Switch-Based Flattening"]
        FlatGoto["fib_flat_goto()<br/>Computed Goto Dispatcher"]
        Opaque["fib_opaque()<br/>Opaque Predicates"]
        Arith["fib_arithmetic()<br/>Arithmetic Obfuscation"]
        VM["fib_vm()<br/>Virtual Machine"]
    end
    
    Binary --> RefFunc
    Binary --> FlatSwitch
    Binary --> FlatGoto
    Binary --> Opaque
    Binary --> Arith
    Binary --> VM
    
    RefFunc --> Baseline["Baseline for<br/>Comparison"]
    FlatSwitch --> CFO1["Control Flow<br/>Obfuscation"]
    FlatGoto --> CFO2["Control Flow<br/>Obfuscation"]
    Opaque --> DeadCode["Dead Code<br/>Insertion"]
    Arith --> DataObf["Data Flow<br/>Obfuscation"]
    VM --> Layered["Multi-Layer<br/>Obfuscation"]
```

**Sources:** [tasks/fibonacci_obfuscation/task.md:7-17]()

## Obfuscation Techniques

### Reference Implementation (fib_ref)

The `fib_ref` function provides a clean, straightforward implementation of the Fibonacci algorithm. This serves as the baseline for understanding what the obfuscated versions are computing. Students should analyze this function first to understand the expected algorithm structure, variable usage patterns, and control flow.

**Analysis Focus:**
- Identify loop structure or recursive pattern
- Note variable initialization and update logic
- Understand the mathematical computation being performed
- Use this as ground truth when analyzing obfuscated variants

**Sources:** [tasks/fibonacci_obfuscation/task.md:7]()

### Control Flow Flattening: Switch-Based (fib_flat_switch)

Switch-based control flow flattening replaces natural loop and conditional structures with a dispatcher loop controlled by state variables. The flattened code uses a `switch` statement inside a loop, where each `case` represents one basic block from the original control flow graph. A state variable determines which basic block executes next.

```mermaid
graph TB
    subgraph "Normal Control Flow"
        N1["Init: a=0, b=1"]
        N2["Check: i < n"]
        N3["Compute: temp=a+b"]
        N4["Update: a=b, b=temp"]
        N5["Increment: i++"]
        N6["Return b"]
        
        N1 --> N2
        N2 -->|true| N3
        N2 -->|false| N6
        N3 --> N4
        N4 --> N5
        N5 --> N2
    end
    
    subgraph "Flattened Control Flow"
        F1["state = 0"]
        F2["while (true)"]
        F3["switch (state)"]
        
        C0["case 0:<br/>a=0, b=1<br/>state=1"]
        C1["case 1:<br/>if (i<n) state=2<br/>else state=5"]
        C2["case 2:<br/>temp=a+b<br/>state=3"]
        C3["case 3:<br/>a=b, b=temp<br/>state=4"]
        C4["case 4:<br/>i++<br/>state=1"]
        C5["case 5:<br/>return b"]
        
        F1 --> F2
        F2 --> F3
        F3 --> C0
        F3 --> C1
        F3 --> C2
        F3 --> C3
        F3 --> C4
        F3 --> C5
        
        C0 -.-> F2
        C1 -.-> F2
        C2 -.-> F2
        C3 -.-> F2
        C4 -.-> F2
    end
```

**De-obfuscation Strategy:**
1. Identify the dispatcher loop and state variable
2. Map each `case` to its corresponding basic block
3. Track state variable assignments to reconstruct control flow edges
4. Rebuild the natural control flow graph
5. Rewrite code with normal loop/conditional structures

**Sources:** [tasks/fibonacci_obfuscation/task.md:9]()

### Control Flow Flattening: Computed Goto (fib_flat_goto)

The computed goto variant uses an indirect jump dispatcher instead of a `switch` statement. A dispatch table (array of function pointers or label addresses) maps state indices to basic block addresses. The dispatcher loads the next target from the table and performs an indirect jump.

```mermaid
graph LR
    subgraph "Dispatcher Mechanism"
        State["state variable"]
        Table["dispatch_table[]<br/>{&block0, &block1,<br/>&block2, ...}"]
        Indirect["goto *dispatch_table[state]"]
        
        State --> Indirect
        Table --> Indirect
    end
    
    subgraph "Basic Blocks"
        B0["block0:<br/>init code<br/>state=1"]
        B1["block1:<br/>condition check<br/>state=2 or 5"]
        B2["block2:<br/>computation<br/>state=3"]
        B3["block3:<br/>update<br/>state=4"]
        B4["block4:<br/>increment<br/>state=1"]
        B5["block5:<br/>return"]
        
        Indirect -.-> B0
        Indirect -.-> B1
        Indirect -.-> B2
        Indirect -.-> B3
        Indirect -.-> B4
        Indirect -.-> B5
        
        B0 -.-> Indirect
        B1 -.-> Indirect
        B2 -.-> Indirect
        B3 -.-> Indirect
        B4 -.-> Indirect
    end
```

**De-obfuscation Strategy:**
1. Locate the dispatch table in data section
2. Identify all basic blocks referenced by the table
3. Analyze state variable updates in each block
4. Reconstruct control flow from state transitions
5. Note: Harder to analyze than switch-based due to indirect jumps

**Sources:** [tasks/fibonacci_obfuscation/task.md:11]()

### Opaque Predicates (fib_opaque)

Opaque predicates are conditional branches whose outcome is always known (always true or always false) but appears complex to static analysis. They inject dead code branches that never execute at runtime but complicate the control flow graph visible to reverse engineers.

**Common Opaque Predicate Patterns:**

| Type | Example | Property |
|------|---------|----------|
| Always True | `(x * x) >= 0` | True for all integers |
| Always False | `(x * x) < 0` | False for all integers |
| Always True | `(x \| 1) != 0` when x != -1 | True for most values |
| Always False | `(x & (x+1)) < 0` | False for positive x |
| Complex | `(7*x*x - 7*x) % 7 == 0` | Always true (mathematical identity) |

**De-obfuscation Strategy:**
1. Identify predicates that don't depend on meaningful program state
2. Evaluate predicate expressions mathematically
3. Determine which branches are dead code
4. Remove unreachable blocks and simplify conditions
5. Focus on branches that depend on actual input/state variables

**Sources:** [tasks/fibonacci_obfuscation/task.md:13]()

### Arithmetic and Bitwise Obfuscation (fib_arithmetic)

Arithmetic obfuscation replaces simple operations with mathematically equivalent but complex expressions using bitwise operations, algebraic identities, and multiple intermediate steps.

**Example Transformations:**

```
Original:           s = a + b

Obfuscated:         s = (a ^ b) + ((a & b) << 1)
Explanation:        Addition via XOR and carry propagation

Original:           x = y * 2

Obfuscated:         x = (y << 1) ^ (y & (y ^ (y << 1)))
Explanation:        Shift with redundant XOR operations

Original:           if (x > 0)

Obfuscated:         if (((x >> 31) + 1) & 1)
Explanation:        Sign bit manipulation
```

**De-obfuscation Strategy:**
1. Identify sequences of bitwise operations (AND, OR, XOR, shifts)
2. Recognize common algebraic identities:
   - Addition: `(a ^ b) + 2 * (a & b)`
   - Subtraction: `(a ^ b) - 2 * ((~a) & b)`
   - Multiplication by constant: shift-and-add patterns
3. Simplify expressions symbolically
4. Replace complex expressions with equivalent simple operations

**Sources:** [tasks/fibonacci_obfuscation/task.md:15]()

### Virtual Machine Obfuscation (fib_vm)

VM obfuscation implements a custom virtual machine that interprets bytecode instructions instead of executing native code directly. The original algorithm is compiled to bytecode, and a bytecode interpreter (VM dispatcher) executes these instructions at runtime. This adds multiple layers of indirection.

```mermaid
graph TB
    subgraph "VM Structure"
        Bytecode["Bytecode Program<br/>(instruction array)"]
        PC["Program Counter<br/>(current instruction)"]
        VMStack["VM Stack<br/>(operand stack)"]
        VMRegs["VM Registers<br/>(virtual registers)"]
        
        Dispatcher["VM Dispatcher Loop"]
        
        subgraph "Instruction Handlers"
            LOAD["LOAD r, imm"]
            STORE["STORE r, addr"]
            ADD["ADD r1, r2"]
            CMP["CMP r1, r2"]
            JMP["JMP offset"]
            CALL["CALL addr"]
            RET["RETURN"]
        end
        
        Dispatcher --> |"decode"| Bytecode
        Bytecode --> |"opcode"| Dispatcher
        
        Dispatcher --> LOAD
        Dispatcher --> STORE
        Dispatcher --> ADD
        Dispatcher --> CMP
        Dispatcher --> JMP
        Dispatcher --> CALL
        Dispatcher --> RET
        
        LOAD -.-> VMRegs
        STORE -.-> VMStack
        ADD -.-> VMRegs
        CMP -.-> VMRegs
        JMP -.-> PC
        
        PC -.-> Bytecode
    end
```

**VM Components:**
- **Bytecode**: Custom instruction set encoding the Fibonacci algorithm
- **Dispatcher**: Fetch-decode-execute loop interpreting bytecode
- **VM State**: Virtual registers, stack, program counter
- **Instruction Handlers**: Functions implementing each VM operation

**De-obfuscation Strategy:**
1. Locate the bytecode array (usually in data section)
2. Identify the dispatcher loop structure
3. Reverse engineer the VM instruction set:
   - Map opcodes to operations
   - Understand operand encoding
   - Document instruction semantics
4. Disassemble bytecode to VM assembly
5. Trace bytecode execution to understand algorithm
6. Reconstruct high-level algorithm from VM operations

**Sources:** [tasks/fibonacci_obfuscation/task.md:17]()

## Analysis Workflow

The recommended approach for analyzing the obfuscated variants follows a systematic progression:

```mermaid
graph TD
    Start["Load fib_obfuscated<br/>in Ghidra/Binary Ninja"]
    
    AnalyzeRef["Analyze fib_ref()<br/>Establish Baseline"]
    
    Documentation["Document:<br/>- Expected algorithm<br/>- Variable roles<br/>- Control flow structure"]
    
    SelectObf["Select Obfuscated Function"]
    
    IdentifyTech["Identify Obfuscation<br/>Technique(s)"]
    
    subgraph "Recognition Patterns"
        CheckSwitch["Dispatcher with<br/>switch statement?"]
        CheckGoto["Indirect jumps<br/>via table?"]
        CheckPred["Complex predicates<br/>on constants?"]
        CheckArith["Excessive bitwise<br/>operations?"]
        CheckVM["Bytecode array +<br/>interpreter loop?"]
    end
    
    ApplyStrategy["Apply Appropriate<br/>De-obfuscation Strategy"]
    
    subgraph "Strategies"
        CFG["Reconstruct CFG"]
        MathSimp["Simplify Math"]
        DeadElim["Eliminate Dead Code"]
        VMTrace["Trace VM Execution"]
    end
    
    Compare["Compare with fib_ref<br/>Verify Same Algorithm"]
    
    Document["Document:<br/>- Obfuscation type<br/>- De-obfuscation steps<br/>- Lessons learned"]
    
    MoreFuncs{"More functions<br/>to analyze?"}
    
    Complete["Task Complete"]
    
    Start --> AnalyzeRef
    AnalyzeRef --> Documentation
    Documentation --> SelectObf
    SelectObf --> IdentifyTech
    
    IdentifyTech --> CheckSwitch
    IdentifyTech --> CheckGoto
    IdentifyTech --> CheckPred
    IdentifyTech --> CheckArith
    IdentifyTech --> CheckVM
    
    CheckSwitch --> ApplyStrategy
    CheckGoto --> ApplyStrategy
    CheckPred --> ApplyStrategy
    CheckArith --> ApplyStrategy
    CheckVM --> ApplyStrategy
    
    ApplyStrategy --> CFG
    ApplyStrategy --> MathSimp
    ApplyStrategy --> DeadElim
    ApplyStrategy --> VMTrace
    
    CFG --> Compare
    MathSimp --> Compare
    DeadElim --> Compare
    VMTrace --> Compare
    
    Compare --> Document
    Document --> MoreFuncs
    
    MoreFuncs -->|Yes| SelectObf
    MoreFuncs -->|No| Complete
```

**Sources:** [tasks/fibonacci_obfuscation/task.md:7-17]()

## Task Questions

The task presents six specific analysis questions, each targeting a different obfuscation technique:

### Question 1: Reference Implementation

**Task:** Analyze `fib_ref` and document what it computes.

**Key Points:**
- Use this as the ground truth
- Understand variable names and purposes
- Note the algorithm structure (iterative vs recursive)
- Establish expected behavior for verification

### Question 2: Switch-Based Flattening

**Task:** Analyze `fib_flat_switch` - how does it work, what does it compute, how to bypass the obfuscation?

**Analysis Steps:**
- Locate the main dispatcher loop
- Identify the `switch` statement and state variable
- Map each `case` to its basic block operations
- Track state transitions between blocks
- Reconstruct natural control flow graph
- Verify it computes the same result as `fib_ref`

### Question 3: Computed Goto Dispatcher

**Task:** Analyze `fib_flat_goto` - how does the computed-goto dispatcher work, what does it compute, how to de-flatten?

**Analysis Steps:**
- Find the dispatch table (array of addresses/pointers)
- Locate the indirect jump instruction
- Identify all basic blocks in the dispatch table
- Trace state variable updates through blocks
- Reconstruct control flow from state machine
- Note increased difficulty vs switch-based approach

### Question 4: Opaque Predicates

**Task:** Analyze `fib_opaque` - what makes branches always true/false, how to simplify?

**Analysis Steps:**
- Identify conditional branches in the code
- Evaluate predicate expressions:
  - Do they depend on runtime input?
  - Are they mathematical identities?
  - Can outcome be determined statically?
- Mark dead code branches
- Simplify control flow by removing unreachable blocks

### Question 5: Arithmetic Obfuscation

**Task:** Analyze `fib_arithmetic` - where is arithmetic obfuscation used, how to normalize?

**Analysis Steps:**
- Locate sequences of bitwise operations (`&`, `|`, `^`, `<<`, `>>`)
- Identify which simple operation is being replaced
- Recognize algebraic identity patterns
- Simplify expressions to basic arithmetic
- Example: `(a ^ b) + ((a & b) << 1)` → `a + b`

### Question 6: VM Obfuscation

**Task:** Analyze `fib_vm` - how does it work, what does it compute, how to bypass?

**Analysis Steps:**
- Locate bytecode array (check data sections)
- Find VM dispatcher loop
- Reverse engineer instruction set:
  - Identify opcode field
  - Determine operand encoding
  - Document each instruction type
- Disassemble bytecode manually or with script
- Trace execution to understand algorithm
- Reconstruct original algorithm from bytecode semantics

**Sources:** [tasks/fibonacci_obfuscation/task.md:7-17]()

## Analysis Techniques Summary

| Obfuscation Type | Recognition Pattern | Primary Challenge | De-obfuscation Approach |
|------------------|-------------------|-------------------|------------------------|
| **Switch Flattening** | Dispatcher loop with `switch(state)` | Hidden control flow structure | Rebuild CFG from state transitions |
| **Computed Goto** | Indirect jump via address table | Dynamic control flow targets | Enumerate table entries, trace jumps |
| **Opaque Predicates** | Complex conditions on constants | Dead code inflation | Mathematical evaluation of predicates |
| **Arithmetic** | Bitwise ops replacing arithmetic | Obscured data operations | Recognize algebraic identities |
| **VM** | Bytecode array + interpreter | Multi-layer abstraction | Reverse engineer instruction set |

**Sources:** [tasks/fibonacci_obfuscation/task.md:1-18]()

## Tool Usage Notes

**Binary Variants:**
- **AArch64**: Default variant, use with Ghidra or Binary Ninja (licensed)
- **ARMv7**: Use for Binary Ninja Free (`.armv7` suffix), as free version doesn't support AArch64

**Recommended Tools:**
- **Ghidra**: Full support for both architectures, free decompiler
- **Binary Ninja**: Better control flow visualization, but free version limited to ARMv7
- **objdump/readelf**: Useful for initial reconnaissance and disassembly verification

**Analysis Aids:**
- Decompiler output helps identify patterns but may struggle with heavy obfuscation
- Disassembly view often clearer for VM and flattened code
- Control flow graphs (CFG) essential for understanding flattened variants
- Taking notes on state variable values helps reconstruct logic

**Sources:** [tasks/fibonacci_obfuscation/task.md:7]()

## Learning Objectives

By completing this task, students will:

1. **Recognize** common obfuscation patterns in real binaries
2. **Understand** how each technique transforms code structure
3. **Apply** de-obfuscation strategies systematically
4. **Develop** pattern recognition for obfuscated code
5. **Practice** iterative analysis of multi-layer protections
6. **Build** mental models of code transformation techniques

This task prepares students for analyzing real-world protected software, malware with anti-analysis features, and commercial software protection schemes.

**Sources:** [tasks/fibonacci_obfuscation/task.md:1-4]()

---

# Page: Firmware Analysis

# Firmware Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section covers the specialized firmware reverse engineering tasks in the workshop repository, focusing on two distinct categories: **embedded Linux firmware** with complete filesystems and **bare-metal firmware** running directly on microcontrollers without an operating system. These tasks introduce techniques for unpacking firmware images, exploring filesystem contents, reconstructing memory maps from datasheets, and extracting embedded credentials.

For basic reverse engineering techniques applicable to standard executables, see [Basic Reverse Engineering](#4.2). For cryptographic analysis within firmware, see [Advanced Topics](#4.4).

**Sources:** [README.md:73-79]()

---

## Overview

The firmware analysis track consists of four distinct tasks organized into two technical categories:

| Task Name | Category | Architecture | Key Techniques | Difficulty |
|-----------|----------|--------------|----------------|-----------|
| `embedded_linux_1` | Embedded Linux | ARMv7 | Firmware unpacking, filesystem traversal, credential cracking | ★ 0.16 |
| `embedded_linux_2` | Embedded Linux | ARMv7 | Hidden binary discovery, process analysis | ★ 0.16 |
| `car_demo` | Bare-Metal | ARMv7-M (Cortex-M4) | Architecture identification, memory map reconstruction | ★ 0.16 |
| `iot_diag` | Bare-Metal | ARMv7-M (Cortex-M3) | Datasheet-driven analysis, memory layout recreation | ★ 0.16 |

These tasks are listed in the recommended progression in [README.md:73-79]() and represent specialized applications of reverse engineering principles introduced in earlier workshop modules.

**Sources:** [README.md:73-79]()

---

## Firmware Categories

### Embedded Linux Firmware

Embedded Linux firmware images contain complete filesystem hierarchies, typically packaged using compression formats (SquashFS, JFFS2, cramfs) or raw tar archives. These images run a Linux kernel and userspace, making them amenable to standard Linux analysis techniques once unpacked.

**Key characteristics:**
- Contains `/bin`, `/etc`, `/usr`, `/lib` directory structures
- Includes dynamic libraries (`.so` files) and configuration files
- May contain init scripts, network configuration, and credential stores
- Supports standard Linux utilities and shells

Tasks `embedded_linux_1` and `embedded_linux_2` target this category, using real-world firmware samples excluded from GPL licensing (see [Licensing and Legal](#5)).

### Bare-Metal Firmware

Bare-metal firmware consists of raw binary dumps intended for direct execution on microcontrollers without an operating system. These binaries lack standard file formats and require manual memory map reconstruction based on hardware datasheets.

**Key characteristics:**
- No ELF headers or standard file format markers
- Contains interrupt vector tables and reset handlers
- Includes memory-mapped peripheral registers
- Requires architecture identification from instruction patterns
- Needs datasheet consultation for memory layout

Tasks `car_demo` and `iot_diag` provide real automotive and IoT firmware dumps targeting ARM Cortex-M processors.

**Sources:** [README.md:73-79]()

---

## Firmware Analysis Workflow

The following diagram illustrates the complete analysis pipeline from firmware acquisition through credential extraction:

**Firmware Analysis Pipeline**

```mermaid
flowchart TD
    FW_BLOB["Firmware Binary Blob<br/>(samples/*.bin)"]
    
    subgraph IDENTIFICATION ["Identification Phase"]
        FILE_CMD["file command<br/>Magic number detection"]
        BINWALK_SCAN["binwalk -e<br/>Signature scanning"]
        STRINGS_SCAN["strings<br/>Text content analysis"]
        ARCH_ID["Architecture Detection<br/>IVT pattern, opcodes"]
    end
    
    subgraph EMBEDDED_LINUX ["Embedded Linux Path"]
        EXTRACT_FS["Filesystem Extraction<br/>binwalk unpack"]
        FS_TREE["Directory Tree<br/>/bin, /etc, /lib, /usr"]
        SHADOW_FILE["/etc/shadow<br/>Password hashes"]
        BIN_ANALYSIS["Binary Analysis<br/>Custom executables"]
        JOHN["john --wordlist<br/>Hash cracking"]
    end
    
    subgraph BARE_METAL ["Bare-Metal Path"]
        DATASHEET["MCU Datasheet<br/>Memory map, peripherals"]
        GHIDRA_LOAD["Ghidra Project<br/>Manual base address"]
        IVT_PARSE["Interrupt Vector Table<br/>Reset handler, exceptions"]
        MEM_REGIONS["Memory Regions<br/>Flash, RAM, peripherals"]
        STRING_SEARCH["String Search<br/>Credentials, endpoints"]
    end
    
    FW_BLOB --> FILE_CMD
    FW_BLOB --> BINWALK_SCAN
    FW_BLOB --> STRINGS_SCAN
    
    BINWALK_SCAN -->|"Filesystem found"| EXTRACT_FS
    BINWALK_SCAN -->|"No signature"| ARCH_ID
    
    EXTRACT_FS --> FS_TREE
    FS_TREE --> SHADOW_FILE
    FS_TREE --> BIN_ANALYSIS
    SHADOW_FILE --> JOHN
    
    ARCH_ID --> DATASHEET
    DATASHEET --> GHIDRA_LOAD
    GHIDRA_LOAD --> IVT_PARSE
    IVT_PARSE --> MEM_REGIONS
    MEM_REGIONS --> STRING_SEARCH
    
    JOHN --> CREDS["Extracted Credentials"]
    BIN_ANALYSIS --> SECRETS["Hidden Secrets"]
    STRING_SEARCH --> WIFI["WiFi/Protocol Data"]
    
    CREDS --> SUCCESS["Analysis Complete"]
    SECRETS --> SUCCESS
    WIFI --> SUCCESS
```

**Sources:** [README.md:73-79]()

---

## Tool Ecosystem

The firmware analysis tasks utilize both container-based tools and host-based reverse engineering platforms:

**Firmware Analysis Tools**

```mermaid
graph TB
    subgraph CONTAINER ["Kali Container Environment"]
        BINWALK_TOOL["binwalk<br/>Firmware extraction tool"]
        BINUTILS["GNU Binutils<br/>readelf, objdump"]
        FILE_TOOL["file<br/>Magic identification"]
        STRINGS_TOOL["strings<br/>Text extraction"]
        JOHN_TOOL["john<br/>Password cracking"]
        WORDLISTS["/usr/share/wordlists/<br/>rockyou.txt, etc."]
    end
    
    subgraph HOST ["Host Analysis Tools"]
        GHIDRA_FW["Ghidra<br/>Manual memory mapping"]
        BINJA_FW["Binary Ninja<br/>ARMv7/Cortex-M support"]
        HEX_EDITOR["Hex Editor<br/>Raw binary inspection"]
    end
    
    subgraph SAMPLES ["Firmware Samples"]
        EMB1["embedded_linux_1/samples/<br/>Linux firmware image"]
        EMB2["embedded_linux_2/samples/<br/>Linux firmware image"]
        CAR["car_demo/samples/<br/>Bare-metal .bin"]
        IOT["iot_diag/samples/<br/>Bare-metal .bin"]
    end
    
    BINWALK_TOOL -->|"Unpacks"| EMB1
    BINWALK_TOOL -->|"Unpacks"| EMB2
    
    FILE_TOOL -->|"Identifies"| CAR
    FILE_TOOL -->|"Identifies"| IOT
    
    EMB1 -->|"Contains /etc/shadow"| JOHN_TOOL
    EMB2 -->|"Contains /etc/shadow"| JOHN_TOOL
    
    JOHN_TOOL -->|"Uses"| WORDLISTS
    
    CAR -->|"Loaded into"| GHIDRA_FW
    IOT -->|"Loaded into"| GHIDRA_FW
    CAR -->|"Loaded into"| BINJA_FW
    IOT -->|"Loaded into"| BINJA_FW
    
    GHIDRA_FW -->|"Requires"| HEX_EDITOR
    STRINGS_TOOL -->|"Scans"| CAR
    STRINGS_TOOL -->|"Scans"| IOT
```

The container provides `binwalk` (installed via [Dockerfile:18]()) for automated firmware unpacking, `john` (installed via [Dockerfile:20]()) with wordlists for credential cracking, and standard Unix utilities. Host tools enable interactive analysis of extracted binaries and bare-metal dumps.

**Sources:** [Dockerfile:18-20](), [README.md:27-28](), [README.md:42-43]()

---

## Embedded Linux Analysis Patterns

### Firmware Unpacking with Binwalk

The `binwalk` utility performs signature-based scanning to identify embedded filesystems, compressed archives, and other data structures within firmware blobs. The typical workflow:

```
binwalk -e firmware.bin
```

This command:
1. Scans the binary for magic signatures (SquashFS, JFFS2, gzip headers)
2. Extracts identified filesystems to `_firmware.bin.extracted/`
3. Creates a directory tree mirroring the embedded filesystem

### Filesystem Traversal

Once extracted, the filesystem contains standard Linux directories:

```
_firmware.extracted/
├── bin/          # Executables and shell scripts
├── etc/          # Configuration files
│   ├── passwd    # User account information
│   ├── shadow    # Password hashes (target for cracking)
│   └── init.d/   # Startup scripts
├── lib/          # Shared libraries (.so files)
├── usr/          # Additional binaries and data
└── ...
```

Critical files for analysis:
- `/etc/shadow`: Contains password hashes for user accounts
- `/etc/passwd`: Username and UID mappings
- `/bin/*`: Custom executables requiring reverse engineering
- Configuration files with embedded credentials or keys

### Credential Cracking

Password hashes from `/etc/shadow` are cracked using `john`:

```bash
john --wordlist=/usr/share/wordlists/rockyou.txt shadow_file
```

The wordlists are pre-installed in the Kali container at `/usr/share/wordlists/` as specified in [Dockerfile:20]().

**Sources:** [README.md:73-75](), [Dockerfile:18-20]()

---

## Bare-Metal Analysis Patterns

### Architecture Identification

Bare-metal firmware dumps lack file format headers. Architecture identification relies on:

1. **Interrupt Vector Table (IVT) Pattern**: ARM Cortex-M devices place stack pointer and reset handler at offset `0x00`:
   ```
   Offset  Description
   0x00    Initial SP (stack pointer)
   0x04    Reset Handler address
   0x08    NMI Handler
   0x0C    HardFault Handler
   ...
   ```

2. **Opcode Analysis**: Examining first instructions for Thumb-2 patterns (16/32-bit mixed encoding)

3. **String Markers**: Vendor names, debug strings, or compile timestamps

### Memory Map Reconstruction

Bare-metal firmware requires manual memory mapping in Ghidra or Binary Ninja:

1. **Identify Base Address**: Typical ARM Cortex-M flash base is `0x08000000` (STM32) or `0x00000000`
2. **Consult Datasheet**: Locate MCU reference manual for exact memory layout
3. **Configure Disassembler**:
   - Set base address in Ghidra: File → Add To Program → select binary, specify base
   - Set processor: ARM Cortex (little-endian, Thumb mode)
4. **Define Regions**:
   - Flash: Read-execute
   - SRAM: Read-write
   - Peripherals: Memory-mapped registers

### Credential Extraction

Target locations for embedded secrets:

- **WiFi SSID/Password**: Often stored as plaintext strings near network initialization code
- **API Endpoints**: URL strings for cloud communication
- **Protocol Keys**: Encryption keys for proprietary protocols
- **Debug Passwords**: Backdoor credentials for diagnostic modes

Search techniques:
1. Use `strings` command on raw binary
2. Cross-reference string locations in disassembler
3. Trace backwards to find initialization routines
4. Examine data section for structured credential stores

**Sources:** [README.md:77-79]()

---

## Task Progression and Dependencies

**Firmware Task Dependencies**

```mermaid
graph LR
    subgraph PREREQ ["Prerequisites"]
        HELLO["hello_world<br/>4.1.1"]
        LICENSE["license_check<br/>4.2.1"]
    end
    
    subgraph FIRMWARE ["Firmware Analysis"]
        EMB1_TASK["embedded_linux_1<br/>4.5.1<br/>Filesystem unpacking"]
        EMB2_TASK["embedded_linux_2<br/>4.5.2<br/>Hidden binary hunting"]
        CAR_TASK["car_demo<br/>4.5.3<br/>Bare-metal basics"]
        IOT_TASK["iot_diag<br/>4.5.3<br/>Datasheet analysis"]
    end
    
    subgraph SKILLS ["Skills Introduced"]
        SKILL_BINWALK["binwalk extraction"]
        SKILL_JOHN["Password cracking"]
        SKILL_ARCH["Architecture ID"]
        SKILL_MEMMAP["Memory mapping"]
        SKILL_DATASHEET["Datasheet consultation"]
    end
    
    HELLO -->|"ELF basics"| EMB1_TASK
    LICENSE -->|"String searching"| EMB1_TASK
    
    EMB1_TASK --> EMB2_TASK
    EMB1_TASK --> CAR_TASK
    
    CAR_TASK --> IOT_TASK
    
    EMB1_TASK -.-> SKILL_BINWALK
    EMB1_TASK -.-> SKILL_JOHN
    CAR_TASK -.-> SKILL_ARCH
    CAR_TASK -.-> SKILL_MEMMAP
    IOT_TASK -.-> SKILL_DATASHEET
```

The recommended progression:
1. **embedded_linux_1** (4.5.1): First firmware task, introduces `binwalk` and filesystem analysis
2. **embedded_linux_2** (4.5.2): Builds on Linux firmware skills, adds binary discovery techniques
3. **car_demo** (4.5.3): Transitions to bare-metal, teaches architecture identification
4. **iot_diag** (4.5.3): Advanced bare-metal requiring datasheet-driven memory reconstruction

**Sources:** [README.md:73-79]()

---

## Common Challenges and Solutions

### Challenge: Unknown Firmware Format

**Symptoms:**
- `binwalk` finds no signatures
- `file` command returns "data"
- No obvious filesystem structure

**Solutions:**
1. Run `strings` to identify text patterns (vendor names, error messages)
2. Check for entropy analysis: `binwalk -E firmware.bin`
3. Search for magic bytes manually using hex editor
4. Consider encryption or proprietary compression

### Challenge: Base Address Uncertainty

**Symptoms:**
- Disassembly shows invalid instructions
- String cross-references point to wrong locations
- IVT addresses seem incorrect

**Solutions:**
1. Check ARM Cortex-M datasheets: typically `0x08000000` (STM32), `0x00000000` (others)
2. Examine first 8 bytes: SP should be RAM address, reset handler should be flash address
3. Try common base addresses: `0x00000000`, `0x08000000`, `0x20000000`
4. Look for repeated patterns indicating alignment

### Challenge: Stripped Symbols

**Symptoms:**
- No function names in disassembly
- Difficult to identify entry points

**Solutions:**
1. Start from IVT reset handler
2. Trace initialization sequence (`_start`, `SystemInit`)
3. Search for `main()` call (often follows initialization)
4. Use string cross-references to locate interesting functions
5. Rename functions based on behavior

**Sources:** [README.md:73-79]()

---

## Binary Ninja Free Compatibility

All firmware samples include ARMv7 companion binaries (`.armv7` extension) for compatibility with Binary Ninja Free, which does not support AArch64. The ARMv7 variants can be executed in the same Docker container via binfmt handlers:

```bash
# In container
./car_demo.armv7
./embedded_binary.armv7
```

The container installs the ARMv7 runtime and dynamic loader via [Dockerfile:23-24](), with binfmt registration performed by [docker_run.sh:13-15]().

**Sources:** [README.md:47](), [Dockerfile:23-24]()

---

## Licensing Considerations

The firmware samples in `embedded_linux_1` and `embedded_linux_2` are **third-party artifacts** excluded from the GPL-2.0 license. These materials are:

- Provided **for analysis and education only**
- **Cannot be redistributed** outside the repository
- Subject to original vendors' licensing terms

See [README.md:92-96]() and [Licensing and Legal](#5) for complete details.

**Sources:** [README.md:92-96]()

---

## Relationship to Other Workshop Sections

Firmware analysis builds upon techniques from:

- **ELF Basics** ([4.1](#4.1)): Understanding binary formats and metadata
- **Basic Reverse Engineering** ([4.2](#4.2)): String searching and credential extraction
- **Intermediate Techniques** ([4.3](#4.3)): Understanding validation logic in custom binaries

Skills learned here apply to:

- **Advanced Topics** ([4.4](#4.4)): Cryptographic operations in firmware
- Real-world embedded device security assessments
- IoT and automotive security research

**Sources:** [README.md:50-86]()

---

# Page: Embedded Linux 1 Task

# Embedded Linux 1 Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tasks/embedded_linux_1/samples/Firm-1.bin](tasks/embedded_linux_1/samples/Firm-1.bin)

</details>



## Purpose and Scope

This page documents the Embedded Linux 1 task, which introduces firmware unpacking, filesystem exploration, and credential extraction techniques for embedded Linux systems. Students learn to extract firmware images, navigate embedded Linux filesystem structures, and recover authentication credentials from standard Linux configuration files.

This task focuses specifically on **embedded Linux firmware images** containing complete filesystems. For analysis of hidden binaries within firmware, see [Embedded Linux 2 Task](#4.5.2). For bare-metal firmware without operating systems, see [Bare-Metal Firmware Analysis Task](#4.5.3).

**Sources:** [README.md:73]()

---

## Task Overview

The Embedded Linux 1 task provides students with a firmware image from an embedded Linux device. The objective is to unpack the firmware, explore the extracted filesystem, and recover login credentials using standard Linux security analysis techniques.

### Learning Objectives

| Objective | Skill Area | Tools Used |
|-----------|------------|------------|
| Extract firmware filesystem | Firmware unpacking | `binwalk`, `dd`, `unsquashfs` |
| Navigate embedded Linux structure | Filesystem analysis | `tree`, `find`, `grep` |
| Locate credential storage | Security configuration | `/etc/passwd`, `/etc/shadow` |
| Crack password hashes | Password recovery | `john`, wordlists |
| Understand embedded Linux security | System hardening | Manual analysis |

### Task Location

All task materials are located in `tasks/embedded_linux_1/`:
- `samples/` — firmware image file(s)
- `task.md` — detailed assignment instructions

**Note:** This task contains third-party firmware samples excluded from GPL-2.0 licensing. The samples are provided for educational analysis only and may not be redistributed.

**Sources:** [README.md:52-56](), [README.md:73](), [README.md:92-96]()

---

## Prerequisites and Environment

### Required Tools

The Docker container provides the necessary extraction and analysis tools:

```
binwalk              - Firmware analysis and extraction framework
build-essential      - Compilation tools (if needed)
john                 - John the Ripper password cracker
wordlists            - Common password dictionaries
file                 - File type identification
strings              - Extract printable strings
hexdump/xxd          - Binary inspection
```

All tools are pre-installed in the Kali Linux ARM64 container accessible via `docker_run.sh`.

### Recommended Workflow Environment

```bash
# Start container
./docker_run.sh

# Navigate to task
cd /work/tasks/embedded_linux_1/samples/

# Work directory is mounted from host
# Analysis can be done in container or on host filesystem
```

**Sources:** [README.md:27-38](), [Dockerfile]()

---

## Firmware Structure and Formats

### Typical Embedded Linux Firmware Layout

```mermaid
graph TD
    FW["Firmware Image File<br/>(e.g., firmware.bin)"]
    
    FW --> HEADER["Header Section<br/>Magic bytes, version info"]
    FW --> KERNEL["Linux Kernel<br/>Compressed image"]
    FW --> FS["Root Filesystem<br/>(SquashFS, JFFS2, etc.)"]
    FW --> OTHER["Other Partitions<br/>U-Boot, config, etc."]
    
    FS --> SQFS["SquashFS Archive<br/>Read-only compressed FS"]
    FS --> JFFS["JFFS2 Image<br/>Flash filesystem"]
    FS --> CPIO["CPIO Archive<br/>initramfs"]
    
    SQFS --> EXTRACT1["unsquashfs extraction"]
    JFFS --> EXTRACT2["jefferson/binwalk extraction"]
    CPIO --> EXTRACT3["cpio extraction"]
    
    EXTRACT1 --> ROOTFS["Root Filesystem Tree"]
    EXTRACT2 --> ROOTFS
    EXTRACT3 --> ROOTFS
    
    ROOTFS --> BIN["/bin - Binaries"]
    ROOTFS --> ETC["/etc - Configuration"]
    ROOTFS --> LIB["/lib - Libraries"]
    ROOTFS --> SBIN["/sbin - System binaries"]
    ROOTFS --> USR["/usr - User programs"]
    ROOTFS --> VAR["/var - Variable data"]
    
    ETC --> PASSWD["/etc/passwd<br/>User accounts"]
    ETC --> SHADOW["/etc/shadow<br/>Password hashes"]
    ETC --> INITTAB["/etc/inittab<br/>Init configuration"]
    ETC --> RCFILES["/etc/rc.d/*<br/>Startup scripts"]
```

**Sources:** [README.md:73]()

---

## Analysis Workflow

### Firmware Extraction Process

```mermaid
flowchart TD
    START["Firmware Image<br/>(firmware.bin)"]
    
    START --> IDENT["Identify File Type<br/>file firmware.bin"]
    IDENT --> BINWALK["Scan for Embedded Data<br/>binwalk firmware.bin"]
    
    BINWALK --> ANALYSIS["Analyze Output<br/>Look for filesystem signatures"]
    
    ANALYSIS --> MANUAL{"Manual Extraction<br/>Needed?"}
    
    MANUAL -->|"Yes - Known offset"| DD["Extract with dd<br/>dd if=firmware.bin of=fs.squashfs<br/>skip=OFFSET bs=1"]
    MANUAL -->|"No - Auto detect"| AUTO["Automatic Extraction<br/>binwalk -e firmware.bin"]
    
    DD --> UNSQUASH["Extract Filesystem<br/>unsquashfs fs.squashfs"]
    AUTO --> EXTRACT_DIR["Check _firmware.bin.extracted/"]
    
    EXTRACT_DIR --> UNSQUASH
    
    UNSQUASH --> FS_ROOT["Root Filesystem<br/>squashfs-root/"]
    
    FS_ROOT --> EXPLORE["Explore Directory Structure<br/>tree -L 2 squashfs-root/<br/>ls -la squashfs-root/etc/"]
    
    EXPLORE --> FIND_CREDS["Locate Credential Files<br/>cat squashfs-root/etc/passwd<br/>cat squashfs-root/etc/shadow"]
    
    FIND_CREDS --> HASH_CHECK{"Shadow File<br/>Exists?"}
    
    HASH_CHECK -->|"Yes"| EXTRACT_HASH["Extract Password Hash<br/>Identify hash format"]
    HASH_CHECK -->|"No"| PASSWD_ONLY["Check passwd file<br/>for embedded passwords"]
    
    EXTRACT_HASH --> CRACK["Crack Hash<br/>john shadow_file<br/>john --wordlist=rockyou.txt shadow_file"]
    
    CRACK --> RECOVERED["Recovered Credentials<br/>username:password"]
    PASSWD_ONLY --> RECOVERED
    
    RECOVERED --> VERIFY["Verify Success<br/>Document findings"]
```

**Sources:** [README.md:73]()

---

## Detailed Extraction Techniques

### Using Binwalk for Firmware Analysis

Binwalk is the primary tool for identifying and extracting embedded filesystems from firmware images. It scans for file signatures and can automatically extract known formats.

#### Basic Binwalk Usage

```bash
# Scan firmware for embedded files and filesystems
binwalk firmware.bin

# Example output shows offsets and detected types:
# DECIMAL       HEXADECIMAL     DESCRIPTION
# --------------------------------------------------------------------------------
# 0             0x0             uImage header
# 64            0x40            Linux kernel version 4.9.118
# 131072        0x20000         Squashfs filesystem, little endian

# Automatic extraction
binwalk -e firmware.bin

# Manual extraction if needed
dd if=firmware.bin of=filesystem.squashfs bs=1 skip=131072
```

#### Filesystem Extraction Commands

| Filesystem Type | Extraction Command | Tool |
|----------------|-------------------|------|
| SquashFS | `unsquashfs filesystem.squashfs` | `unsquashfs` |
| JFFS2 | `jefferson filesystem.jffs2` | `jefferson` |
| CPIO | `cpio -idv < filesystem.cpio` | `cpio` |
| cramfs | `cramfsck -x /output/dir filesystem.cramfs` | `cramfsck` |

**Sources:** [README.md:27](), [Dockerfile]()

---

## Filesystem Exploration

### Linux Filesystem Structure in Embedded Devices

Once extracted, the firmware reveals a standard Linux directory hierarchy, though embedded systems often have minimal configurations.

#### Key Directories for Security Analysis

```mermaid
graph TD
    ROOT["Root Filesystem<br/>squashfs-root/"]
    
    ROOT --> ETC["/etc<br/>Configuration files"]
    ROOT --> BIN["/bin<br/>Essential binaries"]
    ROOT --> SBIN["/sbin<br/>System administration"]
    ROOT --> LIB["/lib<br/>Shared libraries"]
    ROOT --> USR["/usr<br/>User applications"]
    ROOT --> VAR["/var<br/>Variable data"]
    ROOT --> HOME["/home<br/>User directories"]
    
    ETC --> PASSWD["/etc/passwd<br/>User account database"]
    ETC --> SHADOW["/etc/shadow<br/>Encrypted passwords"]
    ETC --> GROUP["/etc/group<br/>Group definitions"]
    ETC --> INITTAB["/etc/inittab<br/>Init process config"]
    ETC --> NETWORK["/etc/network/<br/>Network configuration"]
    ETC --> INIT["/etc/init.d/<br/>Service scripts"]
    
    PASSWD --> CRED_ANALYSIS["Credential Analysis<br/>Target"]
    SHADOW --> CRED_ANALYSIS
    
    BIN --> CUSTOM_BIN["Custom Binaries<br/>Device-specific tools"]
    SBIN --> DAEMONS["System Daemons<br/>Background services"]
    
    INIT --> STARTUP["Startup Scripts<br/>Auto-run services"]
    
    style PASSWD fill:#ffe4b5
    style SHADOW fill:#ffe4b5
    style CRED_ANALYSIS fill:#ffb6c1
```

#### Exploration Commands

```bash
# Overview of filesystem structure
tree -L 2 squashfs-root/

# List configuration files
ls -la squashfs-root/etc/

# Find setuid binaries (potential privilege escalation)
find squashfs-root/ -perm -4000 -type f -ls

# Search for interesting strings
grep -r "password" squashfs-root/etc/

# Identify custom binaries
file squashfs-root/bin/*
file squashfs-root/sbin/*
```

**Sources:** [README.md:73]()

---

## Credential Extraction and Recovery

### Linux Password Storage Mechanisms

#### /etc/passwd Structure

The `/etc/passwd` file contains user account information in the following format:

```
username:password_field:UID:GID:comment:home_directory:shell
```

In modern systems, the `password_field` is typically `x`, indicating the actual hash is stored in `/etc/shadow`.

**Example:**
```
root:x:0:0:root:/root:/bin/sh
admin:x:1000:1000:Administrator:/home/admin:/bin/bash
nobody:x:65534:65534:nobody:/nonexistent:/bin/false
```

#### /etc/shadow Structure

The `/etc/shadow` file contains encrypted password hashes:

```
username:hash:lastchange:minimum:maximum:warn:inactive:expire:reserved
```

**Hash Format Examples:**

| Prefix | Hash Type | Example |
|--------|-----------|---------|
| `$1$` | MD5 | `$1$salt$hash` |
| `$5$` | SHA-256 | `$5$salt$hash` |
| `$6$` | SHA-512 | `$6$salt$hash` |
| `$y$` | yescrypt | `$y$salt$hash` |

**Example shadow entry:**
```
root:$6$salt$hashvalue:18000:0:99999:7:::
admin:$1$Ab3dE$xYzHash123:18000:0:99999:7:::
```

### Password Cracking Workflow

```mermaid
flowchart LR
    SHADOW["Extract /etc/shadow<br/>from filesystem"]
    
    SHADOW --> FORMAT["Identify Hash Format<br/>Check $ prefix"]
    
    FORMAT --> MD5["MD5 Hash<br/>$1$"]
    FORMAT --> SHA256["SHA-256 Hash<br/>$5$"]
    FORMAT --> SHA512["SHA-512 Hash<br/>$6$"]
    
    MD5 --> JOHN["John the Ripper"]
    SHA256 --> JOHN
    SHA512 --> JOHN
    
    JOHN --> DICT["Dictionary Attack<br/>john --wordlist=rockyou.txt shadow"]
    JOHN --> INCREMENTAL["Incremental Mode<br/>john --incremental shadow"]
    
    DICT --> SHOW["Show Results<br/>john --show shadow"]
    INCREMENTAL --> SHOW
    
    SHOW --> CREDS["Recovered Credentials<br/>username:password"]
```

#### John the Ripper Usage

```bash
# Basic dictionary attack
john squashfs-root/etc/shadow

# With specific wordlist
john --wordlist=/usr/share/wordlists/rockyou.txt squashfs-root/etc/shadow

# Show cracked passwords
john --show squashfs-root/etc/shadow

# Format-specific attack (if needed)
john --format=md5crypt squashfs-root/etc/shadow
```

**Sources:** [README.md:27](), [Dockerfile]()

---

## Common Embedded Linux Security Weaknesses

### Typical Findings in Embedded Devices

| Weakness | Description | Impact |
|----------|-------------|--------|
| Default credentials | Factory passwords not changed | Immediate access |
| Weak password hashes | MD5 instead of SHA-512 | Fast cracking |
| Hardcoded passwords | Passwords in plaintext in configs | Direct recovery |
| No password complexity | Simple passwords (admin, 1234) | Trivial dictionary attack |
| Shared credentials | Same password across multiple accounts | Lateral movement |
| Debug accounts | Development accounts left enabled | Backdoor access |

### Investigation Strategy

```mermaid
graph TD
    START["Begin Analysis"]
    
    START --> CHECK1["Check /etc/passwd<br/>for password field"]
    
    CHECK1 --> LEGACY{"Password in<br/>passwd file?"}
    
    LEGACY -->|"Yes (legacy)"| PLAIN["Extract plaintext<br/>or DES hash"]
    LEGACY -->|"No (modern)"| SHADOW_CHECK["Check /etc/shadow<br/>exists"]
    
    SHADOW_CHECK --> HASHES["Extract hash entries"]
    
    PLAIN --> EASY["Direct access<br/>or weak DES crack"]
    HASHES --> ANALYZE["Analyze hash strength<br/>$1$ MD5 vs $6$ SHA-512"]
    
    ANALYZE --> WEAK{"Weak hash<br/>algorithm?"}
    
    WEAK -->|"Yes"| QUICK["Quick dictionary attack<br/>Common passwords"]
    WEAK -->|"No"| THOROUGH["Thorough attack<br/>Extended wordlist"]
    
    QUICK --> SUCCESS["Credentials recovered"]
    THOROUGH --> SUCCESS
    EASY --> SUCCESS
    
    SUCCESS --> VERIFY["Verify against<br/>task requirements"]
```

**Sources:** [README.md:73]()

---

## Task Deliverables

Students should document the following for task completion:

### Required Outputs

1. **Firmware Extraction Evidence**
   - Binwalk scan output showing detected filesystems
   - Successfully extracted root filesystem directory structure

2. **Filesystem Analysis**
   - Tree view or listing of key directories (`/etc`, `/bin`, `/sbin`)
   - Identification of interesting binaries or configurations

3. **Credential Recovery**
   - Contents of `/etc/passwd` showing user accounts
   - Contents of `/etc/shadow` showing password hashes
   - Hash format identification
   - Cracked passwords with recovery method documented

4. **Technical Summary**
   - Firmware format and extraction method used
   - Filesystem type (SquashFS, JFFS2, etc.)
   - Security weaknesses identified
   - Lessons learned about embedded Linux security

### Example Documentation Format

```
Task: Embedded Linux 1 - Firmware Analysis
Date: [DATE]

1. Firmware Identification
   - File: firmware.bin
   - Size: [SIZE]
   - Type: [DETECTED TYPE]

2. Extraction Process
   - Tool: binwalk -e firmware.bin
   - Filesystem offset: 0x20000
   - Filesystem type: SquashFS 4.0

3. Filesystem Structure
   - Root: squashfs-root/
   - Key directories: /etc, /bin, /sbin, /lib
   - Custom binaries: /bin/custom_daemon

4. Credential Analysis
   - User accounts found: root, admin, user
   - Password storage: /etc/shadow (SHA-512)
   - Hash cracking: John the Ripper with rockyou.txt
   - Recovered: admin:password123

5. Security Assessment
   - Weak passwords used
   - Default credentials present
   - Recommendations: [...]
```

**Sources:** [README.md:73]()

---

## Integration with Workshop Progression

This task represents the entry point into firmware analysis within the workshop curriculum. It builds upon skills from earlier tasks while introducing new firmware-specific techniques.

### Prerequisite Skills (from earlier tasks)

- File format identification ([Hello World Task](#4.1.1))
- String extraction and analysis ([String Encryption Task](#4.3.3))
- Understanding of Linux system structure
- Basic command-line proficiency

### Skills Developed

- Firmware unpacking and extraction
- Filesystem navigation in embedded contexts
- Password hash identification and cracking
- CTF-style security challenges

### Progression to Advanced Firmware Tasks

- **Next:** [Embedded Linux 2 Task](#4.5.2) — Finding hidden binaries in firmware
- **Advanced:** [Bare-Metal Firmware Analysis Task](#4.5.3) — Analysis without operating system

**Sources:** [README.md:50-86]()

---

## Troubleshooting Common Issues

### Extraction Problems

| Issue | Cause | Solution |
|-------|-------|----------|
| Binwalk finds no filesystems | Encrypted or compressed firmware | Check for encryption headers, try manual offset analysis |
| `unsquashfs` fails | Wrong filesystem type or corrupted | Verify with `file` command, try alternative tools |
| Incomplete extraction | Truncated image | Verify firmware file integrity, check file size |
| Permission errors | Container user permissions | Use `sudo` if needed, check volume mount permissions |

### Password Cracking Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| John shows no progress | Hash format not recognized | Specify format with `--format=` |
| Dictionary attack finds nothing | Password not in wordlist | Try incremental mode or larger wordlists |
| Shadow file unreadable | File permissions or format | Copy to container, verify file format |

**Sources:** [README.md:27-38]()

---

## Legal and Ethical Considerations

**Important:** This task uses third-party firmware samples excluded from the repository's GPL-2.0 license. These materials are provided solely for educational analysis within this workshop context.

### Usage Restrictions

- ✓ Analyze within workshop environment
- ✓ Use for learning firmware analysis techniques
- ✓ Practice credential recovery in safe environment
- ✗ Redistribute firmware samples
- ✗ Apply techniques to unauthorized targets
- ✗ Extract for use outside educational context

**Note:** Always ensure you have authorization before analyzing any firmware or attempting credential recovery on real systems.

**Sources:** [README.md:88-98]()

---

# Page: Embedded Linux 2 Task

# Embedded Linux 2 Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tasks/embedded_linux_2/samples/Firm-2.bin](tasks/embedded_linux_2/samples/Firm-2.bin)

</details>



## Purpose and Scope

This page documents the `embedded_linux_2` task, which focuses on discovering and analyzing hidden or undocumented binaries within embedded Linux firmware images. This task builds upon firmware unpacking and filesystem exploration techniques, emphasizing forensic investigation of embedded systems for unauthorized or malicious code.

For basic firmware unpacking and credential extraction, see [Embedded Linux 1 Task](#4.5.1). For bare-metal firmware without Linux filesystems, see [Bare-Metal Firmware Analysis Task](#4.5.3). For general Docker environment setup, see [Running the Docker Environment](#2.2).

**Sources:** [README.md:1-99]()

---

## Overview

The `embedded_linux_2` task provides students with a real-world embedded Linux firmware image containing a hidden binary that should not be present in the system. Unlike typical firmware analysis tasks that focus on documented components, this exercise simulates a security audit scenario where the analyst must identify unexpected executables, backdoors, or malicious implants within a legitimate firmware package.

This task is categorized as a specialized firmware analysis exercise with lower importance score (0.16) compared to foundational tasks, as it targets a niche but critical security analysis skillset.

**Key Characteristics:**
- **Architecture:** ARMv7 or AArch64 (depending on firmware sample)
- **Task Type:** Firmware forensics and binary discovery
- **Difficulty:** Intermediate
- **Prerequisites:** Understanding of Linux filesystem structures, basic reverse engineering skills

**Sources:** [README.md:75](), [README.md:57]()

---

## Task Directory Structure

The task follows the standard workshop structure with samples and documentation organized in a self-contained directory.

```mermaid
graph TD
    TASK["tasks/embedded_linux_2/"]
    
    SAMPLES["samples/<br/>Firmware images and<br/>extracted artifacts"]
    TASKMD["task.md<br/>Assignment instructions,<br/>hints, objectives"]
    
    FIRMWARE["*.bin / *.img<br/>Embedded Linux<br/>firmware image"]
    EXTRACTED["extracted/<br/>Unpacked filesystem<br/>(student-generated)"]
    HIDDEN["hidden_binary<br/>Target executable<br/>to discover"]
    
    TASK --> SAMPLES
    TASK --> TASKMD
    
    SAMPLES --> FIRMWARE
    SAMPLES -.->|"After extraction"| EXTRACTED
    
    EXTRACTED --> HIDDEN
    
    style TASK fill:#f9f9f9
    style SAMPLES fill:#e8f4f8
    style TASKMD fill:#fff4e6
    style FIRMWARE fill:#e6f3ff
    style EXTRACTED fill:#f0f0f0
    style HIDDEN fill:#ffe6e6
```

**Directory Components:**

| Component | Description | Generated By |
|-----------|-------------|--------------|
| `samples/` | Contains firmware image and reference materials | Task author |
| `task.md` | Assignment description, objectives, and step-by-step guidance | Task author |
| `extracted/` | Unpacked filesystem hierarchy | Student (via binwalk/unsquashfs) |
| Hidden binary | Target executable to locate and analyze | Embedded in firmware |

**Sources:** [README.md:52-55]()

---

## Learning Objectives

Students completing this task will develop the following competencies:

**Firmware Analysis Skills:**
- Extracting and exploring embedded Linux filesystem images
- Identifying non-standard or suspicious binaries in Linux systems
- Recognizing common hiding locations for unauthorized executables
- Distinguishing between legitimate system components and anomalies

**Reverse Engineering Techniques:**
- Static analysis of ARM/AArch64 ELF binaries
- Identifying binary functionality through strings, imports, and cross-references
- Understanding embedded system startup mechanisms and init scripts

**Security Investigation:**
- Forensic analysis of embedded systems
- Backdoor and implant detection methodologies
- Correlation of filesystem artifacts with security implications

**Sources:** [README.md:75]()

---

## Required Tools and Environment

### Container-Based Tools

The Docker environment provides runtime execution and firmware extraction capabilities:

```mermaid
graph LR
    DOCKER["Docker Container<br/>(Kali Linux ARM64)"]
    
    BINWALK["binwalk<br/>Firmware extraction"]
    SQUASH["unsquashfs<br/>SquashFS unpacking"]
    FILE["file<br/>Type identification"]
    STRINGS["strings<br/>String extraction"]
    FIND["find / grep<br/>File discovery"]
    EXEC["Binary execution<br/>via binfmt"]
    
    DOCKER --> BINWALK
    DOCKER --> SQUASH
    DOCKER --> FILE
    DOCKER --> STRINGS
    DOCKER --> FIND
    DOCKER --> EXEC
    
    style DOCKER fill:#e8f4f8
```

**Container Tools:**
- `binwalk` — Automated firmware analysis and extraction [Dockerfile]()
- `unsquashfs` / `7z` — Filesystem image extraction
- `file` — Binary type and architecture identification
- `strings` — Extract human-readable strings from binaries
- `find` / `grep` — Recursive file and content search
- `readelf` / `objdump` — ELF file structure inspection
- ARM/AArch64 runtime — Execute discovered binaries via QEMU binfmt

### Host-Based Analysis Tools

For detailed static analysis, use host-installed reverse engineering tools:

| Tool | Supported Architectures | Use Case |
|------|------------------------|----------|
| **Ghidra** | AArch64, ARMv7, all architectures | Recommended for disassembly and decompilation |
| **Binary Ninja Free** | ARMv7 only (no AArch64 support) | Alternative for ARMv7 binaries |
| **Binary Ninja Licensed** | AArch64, ARMv7, all architectures | Full-featured commercial option |

> **Note:** If the hidden binary is AArch64, use Ghidra or licensed Binary Ninja. The task may provide an ARMv7 companion binary (`.armv7`) for Binary Ninja Free users.

**Sources:** [README.md:40-47](), [README.md:27-31]()

---

## Analysis Workflow

The following diagram illustrates the complete investigation process from firmware acquisition to binary analysis:

```mermaid
sequenceDiagram
    participant Student
    participant Container as "Docker Container"
    participant Binwalk
    participant FS as "Filesystem"
    participant Hidden as "Hidden Binary"
    participant RE_Tool as "Ghidra/Binary Ninja"
    
    Student->>Container: Enter container shell
    Note over Student,Container: ./docker_run.sh
    
    Student->>Binwalk: binwalk -e firmware.bin
    Binwalk->>FS: Extract filesystem
    Note over Binwalk,FS: SquashFS, cramfs, or<br/>initramfs extraction
    
    Student->>FS: Explore directory structure
    Note over Student,FS: ls -la, find, tree
    
    Student->>FS: Search for anomalies
    Note over Student,FS: Non-standard locations<br/>Hidden files (. prefix)<br/>Unusual permissions
    
    FS-->>Student: Discover suspicious binary
    
    Student->>Container: file hidden_binary
    Container-->>Student: ELF ARM/AArch64 executable
    
    Student->>Container: strings hidden_binary
    Container-->>Student: Hardcoded strings, paths
    
    Student->>Container: ./hidden_binary
    Container->>Hidden: Execute via binfmt
    Hidden-->>Student: Runtime behavior
    
    Student->>RE_Tool: Load hidden_binary
    RE_Tool->>RE_Tool: Disassemble and decompile
    RE_Tool-->>Student: Function call graph,<br/>decompiled code
    
    Student->>Student: Analyze functionality
    Note over Student: Identify purpose:<br/>Backdoor? Data exfiltration?<br/>Configuration bypass?
    
    Student->>Student: Document findings
```

**Sources:** [README.md:27-38]()

---

## Step-by-Step Investigation Process

### Phase 1: Firmware Extraction

**Objective:** Unpack the firmware image to access the embedded filesystem.

```bash
# In the Docker container
cd /work/tasks/embedded_linux_2/samples/

# Identify firmware structure
binwalk firmware.bin

# Extract all embedded filesystems
binwalk -e firmware.bin

# Navigate to extracted directory
cd _firmware.bin.extracted/

# If SquashFS was detected
unsquashfs squashfs-root.img
cd squashfs-root/
```

**Common Filesystem Types:**
- **SquashFS** — Read-only compressed filesystem (common in routers, IoT devices)
- **JFFS2** — Flash-optimized journaling filesystem
- **initramfs** — Initial RAM filesystem (cpio archive)
- **ext2/ext3/ext4** — Standard Linux filesystems

### Phase 2: Filesystem Reconnaissance

**Objective:** Map the filesystem structure and identify deviations from expected Linux layout.

```bash
# Survey the extracted filesystem
tree -L 3

# Standard Linux directories to inspect
ls -la /bin /sbin /usr/bin /usr/sbin /lib /etc /opt /tmp /var

# Look for hidden files (. prefix)
find . -name ".*" -type f

# Search for recently modified files
find . -type f -exec stat --format '%Y %n' {} \; | sort -nr | head -20

# Identify non-standard directories
find . -maxdepth 1 -type d
```

### Phase 3: Binary Discovery

**Objective:** Locate the hidden executable through systematic searching.

**Common Hiding Locations:**

| Location | Rationale | Detection Method |
|----------|-----------|------------------|
| `/tmp/` | Temporary files, often not scrutinized | `find /tmp -type f -executable` |
| `/var/` | Variable data, logs — less attention | `find /var -type f -perm -111` |
| `/opt/` | Optional software, non-standard packages | `ls -laR /opt/` |
| Hidden files | `.filename` prefix conceals from `ls` | `find . -name ".*" -executable` |
| Non-standard directories | Custom paths outside FHS | Compare to reference system |
| System directories | Masquerading as legitimate binaries | Check file sizes, strings |

**Automated Search:**
```bash
# Find all executable files
find . -type f -executable

# Find ELF binaries
find . -type f -exec file {} \; | grep ELF

# Search for suspicious strings in all binaries
find . -type f -executable -exec strings {} \; | grep -i "password\|backdoor\|secret\|debug"
```

### Phase 4: Binary Characterization

**Objective:** Determine the architecture, type, and basic properties of the discovered binary.

```bash
# Identify file type and architecture
file hidden_binary
# Output: ELF 32-bit LSB executable, ARM, EABI5 version 1 (SYSV), ...

# Check ELF headers
readelf -h hidden_binary

# Extract embedded strings
strings hidden_binary | less

# Inspect dynamic dependencies
readelf -d hidden_binary

# Check for symbols (if not stripped)
readelf -s hidden_binary
```

### Phase 5: Runtime Analysis

**Objective:** Execute the binary in the container to observe its behavior.

```bash
# Ensure execute permissions
chmod +x hidden_binary

# Run the binary
./hidden_binary

# Capture network activity (if applicable)
strace ./hidden_binary 2>&1 | grep -E "socket|connect|bind"

# Monitor file access
strace ./hidden_binary 2>&1 | grep -E "open|read|write"
```

### Phase 6: Static Reverse Engineering

**Objective:** Understand the binary's functionality through disassembly and decompilation.

**In Ghidra or Binary Ninja:**
1. Import the binary (select ARM or AArch64 architecture as appropriate)
2. Analyze the entry point and `main()` function
3. Identify key functions through cross-references from strings
4. Map out the control flow graph
5. Decompile critical functions to understand logic
6. Document the binary's purpose and capabilities

**Key Analysis Questions:**
- What does the binary do when executed?
- Does it listen on network ports?
- Does it read/write specific files or configurations?
- Are there hardcoded credentials or cryptographic keys?
- Does it communicate with external servers?
- Is it a backdoor, diagnostic tool, or malicious implant?

**Sources:** [README.md:75]()

---

## Common Discovery Techniques

### Technique 1: Filesystem Delta Analysis

Compare the extracted filesystem against a reference embedded Linux distribution to identify additions:

```bash
# Generate file list
find . -type f | sort > current_files.txt

# Compare against reference (if available)
diff reference_files.txt current_files.txt | grep "^>" | cut -d' ' -f2-
```

### Technique 2: String-Based Hunting

Search for suspicious patterns across all executables:

```bash
# Search for hardcoded IP addresses
find . -type f -executable -exec strings {} \; | grep -E "[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}"

# Search for backdoor keywords
find . -type f -executable -exec strings {} \; | grep -i "backdoor\|telnet\|root"

# Search for debug/development strings
find . -type f -executable -exec strings {} \; | grep -i "debug\|test\|dev"
```

### Technique 3: Size Anomaly Detection

Identify binaries with unusual sizes compared to similar utilities:

```bash
# List all executables with sizes
find /bin /sbin /usr/bin /usr/sbin -type f -executable -exec ls -lh {} \; | sort -k5 -h

# Identify outliers (unusually large for simple utilities)
```

### Technique 4: Import/Export Analysis

Examine library dependencies to infer functionality:

```bash
# List all imported symbols
readelf -d hidden_binary | grep NEEDED

# If networking libraries (libsocket, libssl):
# → Network communication capability

# If crypto libraries (libcrypto, libssl):
# → Encryption/decryption operations

# If database libraries (libsqlite3):
# → Data storage operations
```

**Sources:** [README.md:27-38]()

---

## Relationship to Other Tasks

```mermaid
graph TD
    E1["embedded_linux_1<br/>Firmware Unpacking<br/>Credential Extraction"]
    E2["embedded_linux_2<br/>Hidden Binary Discovery<br/>Forensic Analysis"]
    CAR["car_demo<br/>Bare-Metal Firmware<br/>Memory Map Reconstruction"]
    STR["string_encryption<br/>Encrypted Strings<br/>Static Recovery"]
    MIRAI["mirai<br/>Malware Analysis<br/>Obfuscated Strings"]
    
    E1 -->|"Builds upon"| E2
    E2 -->|"Similar techniques"| E1
    E2 -.->|"Different approach"| CAR
    
    E2 -->|"May require"| STR
    E2 -.->|"Similar to"| MIRAI
    
    style E2 fill:#ffe6e6
    style E1 fill:#e6f3ff
    style CAR fill:#e6f3ff
    style STR fill:#fff4e6
    style MIRAI fill:#fff4e6
```

**Task Relationships:**

| Task | Relationship | Description |
|------|-------------|-------------|
| [Embedded Linux 1](#4.5.1) | Prerequisite | Introduces firmware extraction and filesystem exploration |
| [Bare-Metal Firmware Analysis](#4.5.3) | Contrast | Analyzes firmware without Linux filesystem structures |
| [String Encryption Task](#4.3.3) | May apply | Hidden binary may use string encryption/obfuscation |
| [Mirai Task](#4.2.2) | Similar domain | Both involve analyzing embedded malware/suspicious binaries |

**Sources:** [README.md:73-77]()

---

## Licensing Considerations

**Important:** This task is excluded from the repository's GPL-2.0 license because it contains third-party firmware samples provided for educational analysis only.

**Restrictions:**
- ❌ **No redistribution** of firmware samples
- ✅ **Local analysis and education** permitted
- ✅ **Use within workshop context** allowed

The `tasks/embedded_linux_2/samples/` directory may contain its own `LICENSE` file specifying third-party terms that take precedence over the repository default.

**Sources:** [README.md:88-98]()

---

## Expected Outcomes

Upon completion, students should be able to:

1. **Extract and navigate** embedded Linux firmware images using `binwalk` and filesystem tools
2. **Identify anomalies** in filesystem structure indicating unauthorized binaries
3. **Characterize discovered binaries** using `file`, `readelf`, `strings`, and runtime execution
4. **Reverse engineer ARM/AArch64 executables** to determine their functionality and purpose
5. **Document security findings** in a structured forensic investigation report

This task simulates real-world security audits of embedded devices, where analysts must identify backdoors, unauthorized remote access tools, or malicious implants hidden within legitimate firmware packages.

**Sources:** [README.md:75]()

---

# Page: Bare-Metal Firmware Analysis Task

# Bare-Metal Firmware Analysis Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/car_demo/samples/car_demo.elf](tasks/car_demo/samples/car_demo.elf)
- [tasks/car_demo/task.md](tasks/car_demo/task.md)

</details>



## Purpose and Scope

This document describes the bare-metal firmware analysis task located in [tasks/car_demo/](), which presents students with a firmware image that runs directly on microcontroller hardware without an operating system. Unlike the embedded Linux tasks (see [4.5.1](#4.5.1) and [4.5.2](#4.5.2)), this challenge involves analyzing a single ELF binary containing startup code, drivers, and application logic in a unified memory space. Students learn to reconstruct memory maps from vendor documentation, identify hardware components through code analysis, and extract hardcoded credentials from bare-metal firmware.

**Sources:** [tasks/car_demo/task.md:1-24]()

---

## Bare-Metal Firmware Characteristics

Bare-metal firmware differs fundamentally from operating system-based firmware in its structure and execution model. The binary contains no filesystem, no process isolation, and no standard library—just raw machine code that executes directly on the microcontroller's CPU from reset.

### Key Differences from Embedded Linux Firmware

| Aspect | Bare-Metal Firmware | Embedded Linux Firmware |
|--------|---------------------|-------------------------|
| **Structure** | Single ELF binary | Filesystem with multiple binaries |
| **Memory Layout** | Linker script defines all regions | OS manages virtual memory |
| **Startup** | Custom reset handler, vector table | Bootloader → Kernel → Init |
| **Dependencies** | Vendor HAL/SDK libraries | Standard C library, shared libraries |
| **Analysis Entry Point** | Vector table at fixed address | `/bin/`, `/sbin/`, init scripts |
| **Secrets Location** | Compiled into `.rodata` or `.data` | Configuration files, databases |

The absence of filesystem boundaries means all code and data exist in a single address space shaped by the hardware's memory map and the project's linker script.

**Sources:** [tasks/car_demo/task.md:3-5]()

---

## Task Overview

The [tasks/car_demo/]() directory contains `car_demo.elf`, a firmware image for a remote-controlled model car. Students must reverse engineer this binary to answer eight questions that progressively build understanding from basic identification to detailed protocol analysis.

### Task Objectives

```mermaid
graph TB
    START["car_demo.elf<br/>Bare-Metal Firmware"] --> ARCH["Q1: Architecture Identification<br/>CPU type, ISA variant"]
    ARCH --> TOOLCHAIN["Q2: Build Toolchain Detection<br/>IDE/compiler signatures"]
    TOOLCHAIN --> MCU["Q3: Microcontroller Identification<br/>Hardware component matching"]
    MCU --> MEMMAP["Q4: Memory Map Reconstruction<br/>.data, .bss, heap, stack, vectors"]
    MEMMAP --> TIMESTAMP["Q5: Build Timestamp Extraction<br/>Compilation date/time"]
    TIMESTAMP --> WIFI["Q6: Wi-Fi Credential Recovery<br/>SSID + PSK extraction"]
    WIFI --> SERVER["Q7: Server Connection Analysis<br/>IP, port, protocol identification"]
    SERVER --> HTTP["Q8: Protocol Reconstruction<br/>HTTP request format"]
    
    HTTP --> COMPLETE["Complete Analysis"]
    
    subgraph "Analysis Phase 1: Hardware Context"
        ARCH
        TOOLCHAIN
        MCU
    end
    
    subgraph "Analysis Phase 2: Memory Understanding"
        MEMMAP
        TIMESTAMP
    end
    
    subgraph "Analysis Phase 3: Credential Extraction"
        WIFI
        SERVER
        HTTP
    end
```

**Sources:** [tasks/car_demo/task.md:7-24]()

---

## Analysis Methodology

### Phase 1: Hardware Context Establishment

#### Architecture Identification

The first step determines the target CPU architecture by examining the ELF header's machine type field. This can be performed using standard tools within the Docker container:

```
$ readelf -h car_demo.elf | grep Machine
$ file car_demo.elf
```

The architecture dictates which disassembler to use in Ghidra or Binary Ninja, and which vendor documentation to consult.

**Sources:** [tasks/car_demo/task.md:9]()

#### Toolchain Fingerprinting

Compiler and IDE signatures appear in several locations within bare-metal firmware:

- **Build system metadata**: Tool version strings compiled into `.rodata`
- **Debug sections**: DWARF info containing compiler invocation paths
- **Symbol naming conventions**: Vendor-specific prefixes (e.g., `HAL_`, `LL_`, `STM32_`)
- **Library code patterns**: Vendor SDK function implementations

Students must search for string literals and examine symbol tables to identify the build environment.

**Sources:** [tasks/car_demo/task.md:11]()

#### Microcontroller Identification

The binary contains hardware-specific clues that narrow down the exact MCU model:

```mermaid
graph LR
    BINARY["car_demo.elf"] --> VECTORS["Vector Table<br/>Interrupt handler addresses"]
    BINARY --> SYMBOLS["Symbol Names<br/>MCU-specific prefixes"]
    BINARY --> PERIPH["Peripheral Registers<br/>Memory-mapped I/O addresses"]
    
    VECTORS --> DATASHEET["Vendor Datasheet Lookup"]
    SYMBOLS --> DATASHEET
    PERIPH --> DATASHEET
    
    DATASHEET --> MCU_ID["Confirmed MCU Model<br/>Family + Part Number"]
    
    MCU_ID --> REFMAN["Reference Manual<br/>Complete memory map"]
```

Cross-referencing peripheral base addresses (e.g., `0x40000000` for APB1 on many ARM Cortex-M devices) with vendor documentation confirms the hardware platform.

**Sources:** [tasks/car_demo/task.md:13]()

### Phase 2: Memory Map Reconstruction

#### ELF Section Analysis

The ELF file structure provides the initial memory layout through program headers and section headers. Students must identify:

| Section | Purpose | Location Clues |
|---------|---------|----------------|
| `.text` | Executable code | High address, RX permissions |
| `.rodata` | Read-only data (strings, constants) | After `.text`, R permissions |
| `.data` | Initialized variables | SRAM address, RW permissions |
| `.bss` | Uninitialized variables | After `.data`, RW permissions, NOBITS |
| Vector Table | Exception/interrupt handlers | Start of flash, 0x00000000 or 0x08000000 |
| Stack | Call stack, local variables | Top of SRAM, grows downward |
| Heap | Dynamic allocation | Between `.bss` and stack |

```mermaid
graph TB
    ELF["car_demo.elf"] --> READELF["readelf -l -S -a"]
    
    READELF --> FLASH["Flash Memory Region<br/>.text, .rodata, .data init values"]
    READELF --> SRAM["SRAM Memory Region<br/>.data, .bss, heap, stack"]
    
    FLASH --> VERIFY["Cross-Check Against<br/>MCU Datasheet"]
    SRAM --> VERIFY
    
    VERIFY --> MMAP["Documented Memory Map<br/>Flash: 0xXXXXXXXX - size<br/>SRAM: 0xYYYYYYYY - size"]
    
    subgraph "Validation Sources"
        VERIFY
        DATASHEET_FLASH["Datasheet Flash Size"]
        DATASHEET_SRAM["Datasheet SRAM Size"]
        LINKER["Linker Script Boundaries"]
    end
    
    DATASHEET_FLASH --> VERIFY
    DATASHEET_SRAM --> VERIFY
    LINKER -.-> VERIFY
```

The linker script determines the precise boundaries, but students can infer these from section addresses and sizes. The reference manual for the identified MCU provides ground truth for validation.

**Sources:** [tasks/car_demo/task.md:15]()

#### Timestamp Extraction

Build timestamps in bare-metal firmware often come from:

- **`__DATE__` and `__TIME__` macros**: Compiled as string literals in `.rodata`
- **Version structures**: Structs containing build metadata
- **Debug sections**: Compilation unit timestamps in DWARF info

Students must locate these strings in the binary and reference their exact addresses.

**Sources:** [tasks/car_demo/task.md:17]()

### Phase 3: Credential and Protocol Analysis

#### Wi-Fi Credential Recovery

```mermaid
graph TB
    TASK["Locate Wi-Fi Configuration"] --> STRINGS["Search String Table<br/>Strings tool, .rodata analysis"]
    
    STRINGS --> SSID_STR["Potential SSID Candidates<br/>Human-readable names"]
    STRINGS --> PSK_STR["Potential PSK Candidates<br/>Password-like strings"]
    
    SSID_STR --> XREF["Cross-Reference Analysis<br/>Ghidra/Binary Ninja"]
    PSK_STR --> XREF
    
    XREF --> WIFI_FUNC["Wi-Fi Driver Function Calls<br/>e.g., wifi_connect(), set_ssid()"]
    
    WIFI_FUNC --> PARAMS["Parameter Passing<br/>Registers/stack analysis"]
    
    PARAMS --> CONFIRM["Confirmed Credentials<br/>SSID = X, PSK = Y"]
    
    CONFIRM --> CODE_LOC["Document Exact Code Location<br/>Function name + offset"]
```

The workflow involves:

1. **String enumeration**: Use `strings` or examine `.rodata` section
2. **Cross-reference tracing**: Find where credential strings are loaded
3. **Function identification**: Locate calls to Wi-Fi initialization routines
4. **Parameter tracking**: Verify string pointers are passed as SSID/PSK arguments

Students must pinpoint the exact instruction address where credentials are passed to driver functions.

**Sources:** [tasks/car_demo/task.md:19]()

#### Server Connection Analysis

Network communication code reveals:

- **IP address literals**: Often stored as strings or uint32_t values
- **Port numbers**: Immediate values in socket/connect calls
- **Protocol identifiers**: String constants like `"http"`, `"https"`, or protocol-specific headers

```mermaid
graph LR
    CODE["Network Code Analysis"] --> IP["IP Address<br/>String or binary representation"]
    CODE --> PORT["Port Number<br/>Immediate value in connect()"]
    CODE --> PROTO["Protocol Detection<br/>HTTP/HTTPS/Custom"]
    
    IP --> FUNC["Connection Function<br/>e.g., connect_to_server()"]
    PORT --> FUNC
    PROTO --> FUNC
    
    FUNC --> PURPOSE["Function Purpose<br/>Update check / telemetry"]
```

Students trace backwards from socket operations (or vendor-specific network APIs) to identify the server endpoint and determine the function's role in the firmware.

**Sources:** [tasks/car_demo/task.md:21]()

#### HTTP Request Reconstruction

By examining string literals and code that constructs network payloads, students reconstruct the HTTP request format:

```
GET /path/to/resource HTTP/1.1
Host: <server_ip>
User-Agent: <custom_agent>
...
```

This requires:

- **Method identification**: String constants like `"GET"`, `"POST"`
- **Path construction**: Concatenation of path components
- **Header enumeration**: Key-value pairs added to request buffer

**Sources:** [tasks/car_demo/task.md:23]()

---

## Required Tools and Techniques

### Static Analysis Tools

| Tool | Primary Use | Relevant Features |
|------|-------------|-------------------|
| **readelf** | ELF structure inspection | Headers, sections, segments, symbols |
| **objdump** | Disassembly preview | Quick instruction viewing |
| **strings** | Literal extraction | Credential and metadata discovery |
| **Ghidra** | Full reverse engineering | Decompiler, cross-references, memory map |
| **Binary Ninja** | Alternative RE platform | Disassembly, function analysis |

### Analysis Techniques

1. **Vendor Documentation Research**: Match peripheral addresses and symbol names against official datasheets
2. **Cross-Reference Analysis**: Trace data flow from string literals to function calls
3. **Control Flow Analysis**: Understand initialization sequences and driver interactions
4. **Memory Map Validation**: Compare ELF layout against hardware specifications

**Sources:** [tasks/car_demo/task.md:1-24]()

---

## Learning Objectives

By completing this task, students gain competency in:

- **Bare-metal firmware structure**: Understanding how firmware operates without an OS
- **Hardware identification**: Using code artifacts to determine target hardware
- **Memory map reconstruction**: Inferring and validating memory layouts
- **Vendor SDK recognition**: Identifying common embedded development frameworks
- **Credential extraction**: Locating hardcoded secrets in compiled binaries
- **Protocol analysis**: Reconstructing network communication from disassembled code
- **Documentation correlation**: Cross-referencing code with vendor technical manuals

This task complements the embedded Linux exercises by demonstrating that firmware analysis techniques apply across the spectrum from bare-metal MCUs to full operating systems.

**Sources:** [tasks/car_demo/task.md:1-24]()

---

## Task File Structure

The task directory contains:

```
tasks/car_demo/
├── task.md          # Task description with 8 questions
└── car_demo.elf     # Bare-metal firmware sample (implied)
```

Students work entirely with the ELF file using tools installed on their host machine (Ghidra/Binary Ninja) and within the Docker container (binutils, strings).

**Sources:** [tasks/car_demo/task.md:7]()

---

# Page: Licensing and Legal

# Licensing and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the licensing structure of the workshop_firmware_reverse_engineering repository. The repository uses a dual licensing model: the majority of content is released under GPL-2.0 to ensure free use and modification, while specific third-party materials are explicitly excluded from GPL licensing due to their external origins. This page details which content is covered by which license, the rights and restrictions for each category, and practical guidance for educational use, redistribution, and derivative works.

For information about workshop content and task structure, see [Overview](#1). For setup instructions and environment configuration, see [Getting Started](#2).

---

## Licensing Architecture

The repository implements a two-tier licensing structure documented in [README.md:88-99]() and the full GPL-2.0 license text in [LICENSE:1-340]().

### License Distribution Diagram

```mermaid
graph TB
    REPO["workshop_firmware_reverse_engineering<br/>Repository Root"]
    
    subgraph GPL["GPL-2.0 Licensed Content"]
        INFRA["Infrastructure Code"]
        DOCS["Documentation"]
        CUSTOM["Custom Samples"]
        SOURCE["Source Code"]
    end
    
    subgraph EXCLUDED["Third-Party Excluded Content"]
        MIRAI["tasks/mirai/samples/"]
        EMB1["tasks/embedded_linux_1/samples/"]
        EMB2["tasks/embedded_linux_2/samples/"]
    end
    
    REPO -->|"Default License (README.md:90)"| GPL
    REPO -->|"Explicit Exclusion (README.md:92-96)"| EXCLUDED
    
    GPL -->|"Covered"| INFRA
    GPL -->|"Covered"| DOCS
    GPL -->|"Covered"| CUSTOM
    GPL -->|"Covered"| SOURCE
    
    INFRA -->|"Includes"| docker_run["docker_run.sh"]
    INFRA -->|"Includes"| compose["compose.yaml"]
    INFRA -->|"Includes"| dockerfile["Dockerfile"]
    
    DOCS -->|"Includes"| readme["README.md"]
    DOCS -->|"Includes"| tasks_md["tasks/*/task.md files"]
    
    CUSTOM -->|"Includes"| elf_bins["Custom-built ELF binaries"]
    CUSTOM -->|"Includes"| task_samples["Original task samples"]
    
    SOURCE -->|"Includes"| c_files["*.c source files"]
    SOURCE -->|"Includes"| build_scripts["Makefiles, build scripts"]
    
    EXCLUDED -->|"Not redistributable"| MIRAI
    EXCLUDED -->|"Not redistributable"| EMB1
    EXCLUDED -->|"Not redistributable"| EMB2
```

**Sources:** [README.md:88-99](), [LICENSE:1-340]()

### License Application Flow

```mermaid
flowchart TD
    START["File or Directory<br/>in Repository"]
    
    CHECK1{"Path matches<br/>tasks/mirai/samples/ ?"}
    CHECK2{"Path matches<br/>tasks/embedded_linux_1/samples/ ?"}
    CHECK3{"Path matches<br/>tasks/embedded_linux_2/samples/ ?"}
    CHECK4{"Subdirectory contains<br/>own LICENSE file?"}
    
    GPL_APPLY["Apply GPL-2.0<br/>LICENSE:1-340"]
    THIRD_PARTY["Third-Party Content<br/>Analysis/Education Only<br/>No Redistribution"]
    SUBDIR["Apply Subdirectory<br/>License"]
    
    START --> CHECK1
    CHECK1 -->|"Yes"| THIRD_PARTY
    CHECK1 -->|"No"| CHECK2
    CHECK2 -->|"Yes"| THIRD_PARTY
    CHECK2 -->|"No"| CHECK3
    CHECK3 -->|"Yes"| THIRD_PARTY
    CHECK3 -->|"No"| CHECK4
    CHECK4 -->|"Yes (README.md:98)"| SUBDIR
    CHECK4 -->|"No"| GPL_APPLY
    
    GPL_APPLY --> RIGHTS["Rights:<br/>✓ Use, modify, distribute<br/>✓ Commercial use<br/>✓ Fork repository<br/>Must: Preserve GPL-2.0"]
    
    THIRD_PARTY --> RESTRICT["Restrictions:<br/>✗ Cannot redistribute<br/>✓ Local analysis OK<br/>✓ Educational use OK"]
```

**Sources:** [README.md:88-99]()

---

## GPL-2.0 Licensed Content

The default license for all workshop materials is the GNU General Public License, version 2 (GPL-2.0), as stated in [README.md:90](). The full license text is available in [LICENSE:1-340]().

### Covered Materials

The following repository content is licensed under GPL-2.0:

| Category | Examples | File Paths |
|----------|----------|------------|
| **Infrastructure** | Docker orchestration, container definitions | `docker_run.sh`, `compose.yaml`, `Dockerfile` |
| **Documentation** | Workshop guide, task descriptions | `README.md`, `tasks/*/task.md` |
| **Custom Binaries** | Workshop-created samples | `tasks/hello_world/samples/*`, `tasks/license_check/samples/*`, etc. |
| **Source Code** | C implementations for tasks | `tasks/crypto_detection/samples/aes_detect.c`, task source files |
| **Build Scripts** | Compilation and packaging tools | `tasks/*/Makefile`, build automation scripts |

**Sources:** [README.md:88-91]()

### GPL-2.0 Rights and Obligations

The GPL-2.0 license grants users four fundamental freedoms, defined in [LICENSE:11-26]():

#### Permitted Actions

```mermaid
graph LR
    GPL["GPL-2.0 License"]
    
    subgraph FREEDOMS["Four Freedoms"]
        F0["Freedom 0:<br/>Run the program<br/>for any purpose"]
        F1["Freedom 1:<br/>Study and modify<br/>source code"]
        F2["Freedom 2:<br/>Redistribute copies<br/>to help others"]
        F3["Freedom 3:<br/>Distribute modified<br/>versions"]
    end
    
    GPL --> F0
    GPL --> F1
    GPL --> F2
    GPL --> F3
    
    F0 --> USE["Educational workshops<br/>Commercial training<br/>Self-study"]
    F1 --> MOD["Adapt tasks<br/>Create variants<br/>Improve samples"]
    F2 --> DIST["Share with students<br/>Distribute at events<br/>Host on platforms"]
    F3 --> DERIV["Custom workshop versions<br/>Extended task sets<br/>Derivative materials"]
```

**Sources:** [LICENSE:11-26](), [LICENSE:79-88](), [LICENSE:90-113]()

#### Copyleft Requirements

The GPL-2.0 license imposes specific obligations when distributing copies or derivatives, as defined in [LICENSE:90-113]():

1. **Source Code Availability** ([LICENSE:136-164]()): When distributing binaries, you must:
   - Provide complete source code, OR
   - Include a written offer valid for 3+ years to provide source, OR
   - Pass along source distribution information received

2. **License Preservation** ([LICENSE:79-88]()): All copies must:
   - Retain GPL-2.0 license terms
   - Include copyright notices
   - Display warranty disclaimer
   - Provide access to full license text

3. **Derivative Works** ([LICENSE:90-113]()): Modified versions must:
   - Carry prominent modification notices
   - Be licensed under GPL-2.0 as a whole
   - Be available to all third parties at no charge

**Sources:** [LICENSE:79-113](), [LICENSE:136-164]()

### Warranty Disclaimer

GPL-2.0 provides the software "AS IS" without warranty, as stated in [LICENSE:260-278]():

- No warranty for quality or performance ([LICENSE:260-268]())
- No liability for damages or data loss ([LICENSE:270-278]())
- Risk assumed entirely by the user

**Sources:** [LICENSE:260-278]()

---

## Third-Party Excluded Content

Three specific directories contain materials sourced from external origins and are **explicitly excluded** from GPL-2.0 licensing, as documented in [README.md:92-96]().

### Excluded Directories Mapping

```mermaid
graph TB
    EXCLUDED["Third-Party Excluded Content<br/>(README.md:92-96)"]
    
    subgraph MIRAI_DIR["tasks/mirai/samples/"]
        MIRAI_DESC["Real Mirai malware samples"]
        MIRAI_USE["Purpose: String decryption analysis<br/>Navigate obfuscated malware"]
    end
    
    subgraph EMB1_DIR["tasks/embedded_linux_1/samples/"]
        EMB1_DESC["Real embedded Linux firmware image"]
        EMB1_USE["Purpose: Firmware unpacking<br/>Filesystem exploration"]
    end
    
    subgraph EMB2_DIR["tasks/embedded_linux_2/samples/"]
        EMB2_DESC["Real embedded Linux firmware image"]
        EMB2_USE["Purpose: Hidden binary discovery<br/>Embedded analysis"]
    end
    
    EXCLUDED --> MIRAI_DIR
    EXCLUDED --> EMB1_DIR
    EXCLUDED --> EMB2_DIR
    
    MIRAI_DIR --> MIRAI_DESC
    MIRAI_DIR --> MIRAI_USE
    
    EMB1_DIR --> EMB1_DESC
    EMB1_DIR --> EMB1_USE
    
    EMB2_DIR --> EMB2_DESC
    EMB2_DIR --> EMB2_USE
```

**Sources:** [README.md:92-96]()

### Usage Restrictions

Materials in excluded directories are subject to the following constraints:

| Action | Permission | Notes |
|--------|------------|-------|
| **Local Analysis** | ✓ Permitted | Educational examination of samples |
| **Workshop Use** | ✓ Permitted | Teaching reverse engineering techniques |
| **Redistribution** | ✗ Prohibited | Cannot share, re-host, or distribute |
| **Modification** | ⚠ Restricted | Changes for local analysis only |
| **Commercial Use** | ⚠ Restricted | May violate third-party terms |
| **Derivative Works** | ✗ Prohibited | Cannot create public derivatives |

**Sources:** [README.md:92-96]()

### Legal Rationale

The exclusion of these materials serves multiple purposes:

1. **Malware Samples** (`tasks/mirai/samples/`):
   - Real-world IoT malware specimens
   - Unknown or incompatible original licensing
   - Redistribution could violate anti-malware regulations
   - Educational analysis permitted under fair use

2. **Vendor Firmware** (`tasks/embedded_linux_1/samples/`, `tasks/embedded_linux_2/samples/`):
   - Proprietary firmware from hardware vendors
   - Contains licensed third-party components
   - Vendor terms typically prohibit redistribution
   - Analysis protected as reverse engineering research

**Sources:** [README.md:92-96]()

---

## Subdirectory-Specific Licenses

The repository allows subdirectories to override the default GPL-2.0 license by including their own license files, as noted in [README.md:98]().

### License Precedence Hierarchy

```mermaid
graph TD
    FILE["File in Repository"]
    
    CHECK_SUBDIR["Check for LICENSE file<br/>in same directory"]
    CHECK_PARENT["Check parent directory<br/>up to repository root"]
    CHECK_EXCLUDED["Check if path matches<br/>excluded directories"]
    
    SUBDIR_LIC["Apply Subdirectory LICENSE"]
    DEFAULT_GPL["Apply Default GPL-2.0<br/>LICENSE:1-340"]
    THIRD_PARTY_LIC["Third-Party Terms<br/>Analysis/Education Only"]
    
    FILE --> CHECK_SUBDIR
    CHECK_SUBDIR -->|"LICENSE exists"| SUBDIR_LIC
    CHECK_SUBDIR -->|"No LICENSE"| CHECK_EXCLUDED
    
    CHECK_EXCLUDED -->|"Matches exclusion<br/>(README.md:94-96)"| THIRD_PARTY_LIC
    CHECK_EXCLUDED -->|"Not excluded"| DEFAULT_GPL
    
    SUBDIR_LIC -->|"Precedence Rule<br/>(README.md:98)"| OVERRIDE["Subdirectory license<br/>takes precedence"]
```

**Sources:** [README.md:98]()

### Verification Process

To determine the license for a specific file:

1. Navigate to the file's directory
2. Check for a `LICENSE` file in that directory
3. If found, that license applies ([README.md:98]())
4. If not found, check if path matches exclusions ([README.md:94-96]())
5. Otherwise, apply repository-level GPL-2.0 ([README.md:90]())

**Sources:** [README.md:88-99]()

---

## Practical Guidance for Users

### Educational and Personal Use

All repository content, including excluded materials, may be used for educational purposes:

```mermaid
graph LR
    USER["Student/Instructor"]
    
    subgraph ALLOWED["Permitted Activities"]
        CLONE["Clone Repository<br/>git clone ..."]
        ANALYZE["Analyze Samples<br/>Ghidra, Binary Ninja"]
        EXECUTE["Run in Docker<br/>./docker_run.sh"]
        LEARN["Study Techniques<br/>Complete Tasks"]
        TEACH["Teach Workshops<br/>Educational Context"]
    end
    
    USER --> CLONE
    CLONE --> ANALYZE
    ANALYZE --> EXECUTE
    EXECUTE --> LEARN
    LEARN --> TEACH
```

**Sources:** [README.md:20-31](), [README.md:92-96]()

### Redistribution Scenarios

When sharing or redistributing repository content, apply the following decision tree:

```mermaid
flowchart TD
    START["Want to Redistribute Content"]
    
    CHECK_EXCLUDED{"Content from<br/>excluded directories?"}
    
    STOP["✗ PROHIBITED<br/>Cannot redistribute<br/>third-party samples"]
    
    CHECK_MOD{"Modified the content?"}
    
    INCLUDE_SOURCE["✓ Include complete source<br/>LICENSE:136-164"]
    PRESERVE_GPL["✓ Preserve GPL-2.0 license<br/>LICENSE:79-88"]
    ADD_NOTICE["✓ Add modification notice<br/>LICENSE:95-96"]
    
    SHARE_ORIGINAL["✓ Share original repository<br/>with GPL-2.0"]
    
    START --> CHECK_EXCLUDED
    CHECK_EXCLUDED -->|"Yes (README.md:94-96)"| STOP
    CHECK_EXCLUDED -->|"No"| CHECK_MOD
    
    CHECK_MOD -->|"Yes"| INCLUDE_SOURCE
    CHECK_MOD -->|"No"| SHARE_ORIGINAL
    
    INCLUDE_SOURCE --> PRESERVE_GPL
    PRESERVE_GPL --> ADD_NOTICE
    ADD_NOTICE --> DISTRIBUTE["✓ May Distribute"]
    
    SHARE_ORIGINAL --> DISTRIBUTE
```

**Sources:** [README.md:88-99](), [LICENSE:79-113](), [LICENSE:136-164]()

### Creating Derivative Works

For instructors or organizations creating derivative workshops:

#### Compliant Derivative Workflow

| Step | Requirement | GPL-2.0 Reference |
|------|-------------|-------------------|
| 1. Fork Repository | Permitted under GPL-2.0 | [LICENSE:90-113]() |
| 2. Modify GPL Content | Add modification notices to changed files | [LICENSE:95-96]() |
| 3. Remove Excluded Samples | Delete `tasks/mirai/samples/`, `tasks/embedded_linux_1/samples/`, `tasks/embedded_linux_2/samples/` | [README.md:94-96]() |
| 4. Add Custom Samples | Ensure your samples are GPL-compatible | [LICENSE:90-113]() |
| 5. License Derivative | Must use GPL-2.0 for entire work | [LICENSE:98-101]() |
| 6. Publish Source | Provide complete source code | [LICENSE:136-164]() |

**Sources:** [README.md:88-99](), [LICENSE:90-164]()

#### Non-Compliant Actions to Avoid

```mermaid
graph TB
    VIOLATIONS["GPL-2.0 Violations"]
    
    V1["✗ Redistribute without source code<br/>LICENSE:136-164"]
    V2["✗ Change license to proprietary<br/>LICENSE:98-101"]
    V3["✗ Remove copyright notices<br/>LICENSE:83-84"]
    V4["✗ Redistribute excluded samples<br/>README.md:92-96"]
    V5["✗ Sublicense to third parties<br/>LICENSE:172-178"]
    
    VIOLATIONS --> V1
    VIOLATIONS --> V2
    VIOLATIONS --> V3
    VIOLATIONS --> V4
    VIOLATIONS --> V5
    
    V1 --> CONSEQUENCE["Automatic License Termination<br/>LICENSE:172-178"]
    V2 --> CONSEQUENCE
    V3 --> CONSEQUENCE
    V5 --> CONSEQUENCE
    
    V4 --> LEGAL["Potential Legal Action<br/>Third-Party Rights Violation"]
```

**Sources:** [README.md:88-99](), [LICENSE:79-88](), [LICENSE:98-101](), [LICENSE:136-164](), [LICENSE:172-178]()

---

## Summary Table: License Quick Reference

| Repository Component | License | Redistribution | Modification | Commercial Use |
|---------------------|---------|----------------|--------------|----------------|
| Infrastructure (`docker_run.sh`, `compose.yaml`, `Dockerfile`) | GPL-2.0 | ✓ Yes (with source) | ✓ Yes (GPL-2.0) | ✓ Yes |
| Documentation (`README.md`, `tasks/*/task.md`) | GPL-2.0 | ✓ Yes (with source) | ✓ Yes (GPL-2.0) | ✓ Yes |
| Custom Samples (most `tasks/*/samples/*`) | GPL-2.0 | ✓ Yes (with source) | ✓ Yes (GPL-2.0) | ✓ Yes |
| Source Code (`*.c`, `Makefile`) | GPL-2.0 | ✓ Yes (with source) | ✓ Yes (GPL-2.0) | ✓ Yes |
| `tasks/mirai/samples/` | Third-Party | ✗ No | ⚠ Local only | ✗ No |
| `tasks/embedded_linux_1/samples/` | Third-Party | ✗ No | ⚠ Local only | ✗ No |
| `tasks/embedded_linux_2/samples/` | Third-Party | ✗ No | ⚠ Local only | ✗ No |

**Sources:** [README.md:88-99](), [LICENSE:1-340]()

---

# Page: Workshop Presentation Materials

# Workshop Presentation Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [slides.pdf](slides.pdf)

</details>



## Purpose and Scope

This document describes the `slides.pdf` presentation materials included in the workshop repository. These slides provide theoretical context and conceptual foundations for the hands-on reverse engineering tasks. For detailed information about the individual hands-on exercises, see [Workshop Tasks](#4). For setup and environment configuration, see [Getting Started](#2).

Sources: [README.md:1-16]()

---

## Overview

The workshop presentation materials are contained in a single PDF file located at the repository root:

| File | Description | Target Audience |
|------|-------------|-----------------|
| `slides.pdf` | Complete workshop presentation deck for ScapyCon Automotive 2025 | Technical audience with minimal security experience |

The slides were designed to accompany hands-on exercises presented at ScapyCon Automotive 2025, an automotive security conference. They serve as instructional materials that introduce reverse engineering concepts before students apply them in the self-contained tasks.

Sources: [README.md:3-3]()

---

## Relationship to Repository Components

The presentation materials function as the theoretical foundation for the practical task collection. The following diagram illustrates how `slides.pdf` integrates with other workshop components:

### Workshop Component Integration

```mermaid
graph TB
    SLIDES["slides.pdf"]
    README["README.md"]
    TASKS["tasks/ Directory"]
    DOCKER["Docker Environment"]
    TOOLS["Analysis Tools<br/>(Ghidra/Binary Ninja)"]
    
    subgraph "Learning Flow"
        THEORY["Theoretical Concepts"]
        PRACTICE["Hands-On Application"]
        VERIFICATION["Result Verification"]
    end
    
    SLIDES --> THEORY
    THEORY --> PRACTICE
    PRACTICE --> VERIFICATION
    
    README --> SLIDES
    README --> TASKS
    README --> DOCKER
    
    SLIDES -.->|"Teaches concepts for"| TASKS
    
    TASKS --> PRACTICE
    DOCKER --> VERIFICATION
    TOOLS --> PRACTICE
    
    subgraph "15 Task Categories"
        T_BASIC["Basic RE<br/>(license_check, game)"]
        T_INTER["Intermediate<br/>(keygenning_1/2, string_encryption)"]
        T_FIRMWARE["Firmware<br/>(embedded_linux_1/2, car_demo)"]
        T_ADVANCED["Advanced<br/>(crypto_detection, fibonacci_obfuscation)"]
    end
    
    TASKS --> T_BASIC
    TASKS --> T_INTER
    TASKS --> T_FIRMWARE
    TASKS --> T_ADVANCED
```

Sources: [README.md:1-99]()

---

## Presentation Context

The workshop materials were created for a specific conference presentation:

| Attribute | Value |
|-----------|-------|
| **Event** | ScapyCon Automotive 2025 |
| **Presenter Organization** | Emproof (https://emproof.com) |
| **Primary Designer** | Tim Blazytko |
| **Supporting Contributor** | Simran Kathpalia |
| **Target Audience** | Technical professionals with minimal security experience |
| **Format** | Presentation + hands-on laboratory exercises |

The slides are designed to be self-contained teaching materials that can be used independently or as part of a guided workshop session.

Sources: [README.md:3-3](), [README.md:15-15]()

---

## Content Topics Covered

While the exact slide content is not directly accessible in the repository code, the topics can be inferred from the corresponding hands-on tasks and the workshop description. The presentation materials cover the following subject areas:

### Topic to Task Mapping

```mermaid
graph LR
    subgraph "Presentation Topics (slides.pdf)"
        TOPIC_ELF["ELF File Structure<br/>& Metadata"]
        TOPIC_CRACK["Software Cracking<br/>& Patching"]
        TOPIC_KEYGEN["License Validation<br/>& Keygenning"]
        TOPIC_STRINGS["String Encryption<br/>& Malware Triage"]
        TOPIC_EMBEDDED["Embedded Linux<br/>Firmware Unpacking"]
        TOPIC_BAREMETAL["Bare-Metal<br/>Analysis"]
        TOPIC_CRYPTO["Cryptography<br/>Detection"]
        TOPIC_OBFUSC["Obfuscation<br/>& Anti-Analysis"]
    end
    
    subgraph "Corresponding Tasks"
        TASK_HELLO["hello_world"]
        TASK_LICENSE["license_check"]
        TASK_GAME["game"]
        TASK_KEY1["keygenning_1"]
        TASK_KEY2["keygenning_2"]
        TASK_STR["string_encryption"]
        TASK_MIRAI["mirai"]
        TASK_EMB1["embedded_linux_1"]
        TASK_EMB2["embedded_linux_2"]
        TASK_CAR["car_demo"]
        TASK_IOT["iot_diag"]
        TASK_CRYPTO["crypto_detection"]
        TASK_ANTI["license_check_anti_patching"]
        TASK_FIB["fibonacci_obfuscation"]
    end
    
    TOPIC_ELF --> TASK_HELLO
    
    TOPIC_CRACK --> TASK_LICENSE
    TOPIC_CRACK --> TASK_GAME
    
    TOPIC_KEYGEN --> TASK_KEY1
    TOPIC_KEYGEN --> TASK_KEY2
    
    TOPIC_STRINGS --> TASK_STR
    TOPIC_STRINGS --> TASK_MIRAI
    
    TOPIC_EMBEDDED --> TASK_EMB1
    TOPIC_EMBEDDED --> TASK_EMB2
    
    TOPIC_BAREMETAL --> TASK_CAR
    TOPIC_BAREMETAL --> TASK_IOT
    
    TOPIC_CRYPTO --> TASK_CRYPTO
    
    TOPIC_OBFUSC --> TASK_ANTI
    TOPIC_OBFUSC --> TASK_FIB
```

Sources: [README.md:3-11](), [README.md:59-85]()

### Core Subject Areas

The workshop presentation covers the following technical areas:

| Subject Area | Key Concepts | Applicable Tasks |
|--------------|--------------|------------------|
| **ELF Analysis** | File format structure, metadata extraction, basic tools (`file`, `strings`, `readelf`, `objdump`) | hello_world |
| **Software Cracking** | Hardcoded secret extraction, binary patching, validation bypass | license_check, game |
| **Keygenning** | License validation algorithm reversal, serial number generation, encoding schemes | keygenning_1, keygenning_2 |
| **String Decryption** | Encrypted string identification, decryptor routine analysis, static recovery | string_encryption, mirai |
| **Embedded Linux RE** | Firmware unpacking, filesystem exploration, credential extraction | embedded_linux_1, embedded_linux_2 |
| **Bare-Metal Analysis** | Architecture identification, memory map reconstruction, MCU identification | car_demo, iot_diag |
| **Crypto Detection** | EVP API recognition, key/IV parameter backtracking, cryptographic operation identification | crypto_detection |
| **Anti-Analysis Bypass** | Code checksumming, obfuscation techniques (control flow flattening, opaque predicates, virtual machines) | license_check_anti_patching, fibonacci_obfuscation |

Sources: [README.md:5-11](), [README.md:59-85]()

---

## Usage in Workshop Flow

The presentation materials are designed to be consumed in coordination with the hands-on tasks. The recommended learning flow is:

### Recommended Learning Sequence

```mermaid
sequenceDiagram
    participant Student
    participant slides.pdf
    participant Tasks as tasks/ Directory
    participant Environment as Docker + Analysis Tools
    
    Student->>slides.pdf: Read theoretical introduction
    Note over slides.pdf: Concepts: ELF structure,<br/>basic tooling, analysis workflow
    
    slides.pdf->>Student: Understanding of fundamentals
    
    Student->>Environment: Setup Docker + Ghidra/Binary Ninja
    Note over Environment: See Getting Started (#2)
    
    Student->>slides.pdf: Review specific topic section
    Note over slides.pdf: e.g., Binary Patching concepts
    
    slides.pdf->>Student: Methodology and techniques
    
    Student->>Tasks: Attempt corresponding task
    Note over Tasks: e.g., license_check task
    
    Tasks->>Student: Hands-on application
    
    Student->>Environment: Execute and analyze samples
    Environment->>Student: Results and verification
    
    Student->>slides.pdf: Review advanced topic
    Note over slides.pdf: e.g., Obfuscation techniques
    
    slides.pdf->>Student: Pattern recognition skills
    
    Student->>Tasks: Attempt advanced task
    Note over Tasks: e.g., fibonacci_obfuscation
    
    Tasks->>Student: Challenge completion
```

Sources: [README.md:1-99]()

---

## File Location and Access

The presentation materials are accessible directly from the repository root:

```
workshop_firmware_reverse_engineering/
├── slides.pdf          # Workshop presentation deck
├── README.md           # References slides on line 3
├── LICENSE             # GPL-2.0 license
├── docker_run.sh       # Environment setup
├── compose.yaml        # Docker service definition
├── Dockerfile          # Kali Linux image
└── tasks/              # 15 hands-on exercises
    ├── hello_world/
    ├── license_check/
    ├── game/
    ├── keygenning_1/
    ├── keygenning_2/
    ├── string_encryption/
    ├── mirai/
    ├── embedded_linux_1/
    ├── embedded_linux_2/
    ├── car_demo/
    ├── iot_diag/
    ├── crypto_detection/
    ├── license_check_anti_patching/
    └── fibonacci_obfuscation/
```

The file can be viewed using any standard PDF reader. No special software or environment setup is required to access the presentation materials.

Sources: [README.md:3-3]()

---

## Complementary Resources

The workshop materials are part of a broader educational ecosystem maintained by Emproof:

### Extended Learning Resources

```mermaid
graph TB
    WORKSHOP["Workshop:<br/>Firmware Reverse Engineering"]
    SLIDES["slides.pdf"]
    TASKS["15 Hands-On Tasks"]
    
    WEBINARS["Emproof Technical<br/>Webinar Series"]
    WEBINAR_EXERCISES["Additional Exercises"]
    WEBINAR_RECORDINGS["Recorded Sessions"]
    
    WORKSHOP --> SLIDES
    WORKSHOP --> TASKS
    
    WORKSHOP -.->|"See also"| WEBINARS
    WEBINARS --> WEBINAR_EXERCISES
    WEBINARS --> WEBINAR_RECORDINGS
    
    SLIDES -.->|"Foundational concepts"| WEBINAR_EXERCISES
    TASKS -.->|"Similar methodology"| WEBINAR_EXERCISES
```

Students who complete this workshop may benefit from the Emproof technical webinar series, which provides additional exercises and recorded instructional sessions. See: https://github.com/emproof-com/webinars

Sources: [README.md:13-13]()

---

## Licensing Considerations

The licensing status of `slides.pdf` is distinct from other repository components:

### License Application Scope

| Content Type | License | Redistribution Rights | Modification Rights |
|--------------|---------|----------------------|-------------------|
| **Infrastructure code** (docker_run.sh, compose.yaml, Dockerfile) | GPL-2.0 | ✓ Permitted | ✓ Permitted |
| **Documentation** (README.md, task.md files) | GPL-2.0 | ✓ Permitted | ✓ Permitted |
| **Original sample binaries** (custom-built) | GPL-2.0 | ✓ Permitted | ✓ Permitted |
| **Source code** (e.g., aes_detect.c) | GPL-2.0 | ✓ Permitted | ✓ Permitted |
| **slides.pdf** | Not explicitly specified | Unspecified | Unspecified |
| **Third-party samples** (mirai, embedded_linux_1/2) | Excluded from GPL | ✗ No redistribution | Analysis only |

The README.md states that "Unless noted otherwise, all workshop materials in this repository are licensed under the GNU General Public License, version 2 (GPL-2.0)" [README.md:88-90](). However, `slides.pdf` does not contain explicit licensing metadata within the repository.

Given that:
1. The slides are part of "workshop materials"
2. No specific exclusion is noted in the LICENSE file
3. The default repository license is GPL-2.0

It is reasonable to assume `slides.pdf` falls under the default GPL-2.0 license unless explicitly stated otherwise by the copyright holder. Users should review the slides themselves for any embedded copyright notices or licensing statements.

Sources: [README.md:88-98]()

---

## Integration with Task Structure

Each task directory contains a `task.md` file with step-by-step instructions. The presentation slides provide the conceptual framework that these instructions build upon:

### Slides-to-Task Knowledge Transfer

```mermaid
graph LR
    subgraph "slides.pdf Sections"
        S1["Section: ELF Basics"]
        S2["Section: Binary Patching"]
        S3["Section: Algorithm Reversal"]
        S4["Section: Firmware Formats"]
        S5["Section: Obfuscation Patterns"]
    end
    
    subgraph "Task Instructions"
        T1["tasks/hello_world/task.md"]
        T2["tasks/license_check/task.md"]
        T3["tasks/keygenning_1/task.md"]
        T4["tasks/embedded_linux_1/task.md"]
        T5["tasks/fibonacci_obfuscation/task.md"]
    end
    
    subgraph "Analysis Workflow"
        W1["Identify file type<br/>Extract metadata"]
        W2["Locate validation code<br/>Apply patches"]
        W3["Reverse algorithm<br/>Write keygen"]
        W4["Unpack firmware<br/>Extract filesystem"]
        W5["Recognize patterns<br/>Normalize control flow"]
    end
    
    S1 -->|"Provides theory"| W1
    W1 -->|"Applied in"| T1
    
    S2 -->|"Provides theory"| W2
    W2 -->|"Applied in"| T2
    
    S3 -->|"Provides theory"| W3
    W3 -->|"Applied in"| T3
    
    S4 -->|"Provides theory"| W4
    W4 -->|"Applied in"| T4
    
    S5 -->|"Provides theory"| W5
    W5 -->|"Applied in"| T5
```

Each `task.md` file assumes familiarity with concepts introduced in the slides, then provides specific steps to apply those concepts to the sample binaries in the corresponding `samples/` directory.

Sources: [README.md:52-55]()

---

## Summary

The `slides.pdf` file serves as the theoretical backbone of the workshop, providing conceptual frameworks that are then reinforced through 15 hands-on tasks. The presentation materials are designed for technical professionals new to security, offering a progressive learning path from basic ELF analysis through advanced anti-analysis bypass techniques. While the slides can be studied independently, they are most effective when used in conjunction with the practical exercises and Docker-based execution environment described in other sections of this wiki.

For environment setup, see [Getting Started](#2). For detailed task walkthroughs, see [Workshop Tasks](#4). For licensing details, see [Licensing and Legal](#5).

Sources: [README.md:1-99]()