<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · page 4 Workshop Tasks · fetched 2026-11-16 -->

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

