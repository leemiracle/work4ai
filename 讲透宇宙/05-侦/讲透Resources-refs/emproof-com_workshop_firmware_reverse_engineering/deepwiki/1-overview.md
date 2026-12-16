<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · page 1 Overview · fetched 2026-11-16 -->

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

