<!-- source: DeepWiki mcp.deepwiki.com · repo fujihack/fujihack · page 1 Fujihack Overview · fetched 2026-11-16 -->

# Fujihack Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/models.h](etc/models.h)
- [etc/models.json](etc/models.json)
- [model/template.h](model/template.h)
- [src/fujihack.h](src/fujihack.h)

</details>



Fujihack is a research-oriented reverse-engineering project for Fujifilm cameras. Its primary goal is to understand the proprietary RTOS used in these devices and provide a framework for interoperability, allowing users to extend camera functionality through custom code injection and firmware patching [README.md:1-16]().

The project provides a comprehensive stack ranging from low-level ARM assembly hijacks to a high-level UI framework called Frontier [README.md:8-16]().

### System Architecture

The Fujihack ecosystem is divided into three main environments: the host machine (CLI tools), the firmware patcher (web-based), and the camera runtime (injected payloads).

**Fujihack Subsystem Inter-relationships**

```mermaid
graph TD
    subgraph "Host Space"
        [USB_CLI_fuji] --> |"PTP 0x9805"| [PTP_Debugger_Patch]
    end

    subgraph "Firmware Space (Camera)"
        [PTP_Debugger_Patch] --> |"Write/Exec"| [hack.bin]
        [hack.bin] --> [Frontier_UI]
        [hack.bin] --> [RTOS_Abstraction_ff_h]
        [RTOS_Abstraction_ff_h] --> [Fujifilm_RTOS]
    end

    subgraph "Model Abstraction"
        [model_h] --> [hack.bin]
        [stub_h] --> [hack.bin]
    end
```
Sources: [README.md:8-16](), [Makefile:45-46](), [src/fujihack.h:9-14]()

### Core Components

| Component | Description | Primary Code Entities |
|:---|:---|:---|
| **Firmware Patches** | Low-level assembly hooks to enable USB debugging. | `patch/debug.S`, `patch/ptp.S` |
| **Model Headers** | Camera-specific constants and memory addresses. | `model/xa2_130.h`, `model/stub.h` |
| **RTOS Shims** | Wrappers for proprietary Fujifilm OS functions. | `src/ff_task.h`, `src/ff_io.h` |
| **Frontier** | Portable UI and application framework. | `src/portable/ui.c`, `src/portable/bmp.c` |
| **USB Tool** | Host-side utility to communicate with the camera. | `usb/main.c`, `usb/ptp.c` |

### Project Goals and Supported Cameras
Fujihack aims to achieve interoperability through research [README.md:1-2](). It supports a wide range of Fujifilm models, though the level of support varies between basic metadata knowledge and full code execution capabilities. Model metadata is tracked in `etc/models.json` [etc/models.json:1-66]() and `etc/models.h` [etc/models.h:1-66]().

For details on model compatibility and safety, see [Project Goals and Supported Cameras](#1.1).

### Build System and Configuration
The project uses a cross-compilation pipeline based on `arm-none-eabi-gcc` and `rustc` [Makefile:6-12](). Configuration is managed via `configure.py`, which generates `config.mak` to define the target `model` [Makefile:1-33](). The build system produces `hack.bin`, a bare ARM binary that is uploaded to the camera's RAM [README.md:32-36]().

**Build Process Mapping**

```mermaid
graph LR
    [configure.py] --> [config.mak]
    [config.mak] --> [Makefile]
    [model_h] --> [stub.o]
    [src_files] --> [hack.elf]
    [hack.elf] --> |"objcopy"| [hack.bin]
    
    subgraph "Build Entities"
        [Makefile]
        [model/$(model).h]
        [src/stub.S]
    end
```
Sources: [Makefile:1-75](), [README.md:32-36]()

For details on setting up the toolchain and building for specific models, see [Getting Started and Configuration](#1.2).

### Runtime Execution
Once injected, Fujihack maintains a global state via `struct FujihackState` [src/fujihack.h:9-14](). It can perform various runtime modifications:
* **Video Limit**: Bypassing recording duration restrictions [src/fujihack.h:19]().
* **Shutter Remapping**: Modifying GPIO-triggered behaviors [src/fujihack.h:18]().
* **RAM Dumping**: Extracting firmware and memory to the SD card for analysis [src/fujihack.h:21]().

### Research and Analysis Tools
The `etc/` directory contains various utilities for firmware analysis, including decryption tools, pattern finders, and a Unicorn-based emulator harness for testing code in isolation.

Sources: [README.md:8-16](), [src/fujihack.h:1-35](), [Makefile:55-75]()

---

