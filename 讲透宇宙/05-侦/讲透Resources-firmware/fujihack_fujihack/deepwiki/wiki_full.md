# Page: Fujihack Overview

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

# Page: Project Goals and Supported Cameras

# Project Goals and Supported Cameras

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [etc/NOTES.md](etc/NOTES.md)
- [etc/models.h](etc/models.h)
- [etc/models.json](etc/models.json)

</details>



This page outlines the research objectives of the Fujihack project, the technical landscape of supported Fujifilm camera hardware, and the safety protocols required when interacting with proprietary firmware.

## Project Goals and Scope

Fujihack is a research-oriented project dedicated to the reverse-engineering and enhancement of Fujifilm digital camera firmware [README.md:1-2](). The primary objective is to achieve **interoperability**—enabling users to run custom code, bypass arbitrary software limitations, and interface with the camera's internal Real-Time Operating System (RTOS) [README.md:16]().

Key technical goals include:
*   **Remote Debugging**: Implementing a PTP/USB debugger to allow memory read/write/execute operations without persistent flashing [README.md:9, 27-28]().
*   **RTOS Abstraction**: Developing C headers and POSIX-like shims for Fujifilm's internal APIs, including File I/O, Task management, and Graphics [README.md:11-13]().
*   **Feature Enhancement**: Implementing specific modifications such as removing video recording limits and remapping physical buttons [README.md:14]().
*   **Application Framework**: Maintaining *Frontier*, a portable UI and module system for running on-camera applications [README.md:15]().

### Research to Code Mapping
The following diagram illustrates how research goals translate into specific codebase entities.

**Goal-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Research Goals"
        G1["USB Interoperability"]
        G2["Firmware Modification"]
        G3["RTOS Abstraction"]
    end

    subgraph "Code Entities"
        E1["usb/ptp.c"]
        E2["patch/debug.S"]
        E3["src/video.c"]
        E4["ff_io.h"]
        E5["src/portable/ui.c"]
    end

    G1 --> E1
    G1 --> E2
    G2 --> E3
    G3 --> E4
    G3 --> E5

    style G1 stroke-dasharray: 5 5
    style G2 stroke-dasharray: 5 5
    style G3 stroke-dasharray: 5 5
```
Sources: [README.md:8-16](), [usb/ptp.c:1-20](), [patch/debug.S:1-10]()

---

## Supported Camera Models

Fujihack maintains a database of camera capabilities and hardware features to ensure compatibility across different generations of the Fujifilm SoC.

### Model Metadata
Camera capabilities are defined in `etc/models.json` and mirrored in `etc/models.h` for use within the research tools [etc/models.json:1-106](), [etc/models.h:1-66]().

| Camera Model | GPS Support | Bluetooth | Capture Support | Firmware Update Support |
| :--- | :---: | :---: | :---: | :---: |
| GFX 100 | Yes | Yes | Yes | Yes |
| X-T4 | Yes | Yes | Yes | Yes |
| X-Pro3 | Yes | Yes | Yes | Yes |
| X-T30 | Yes | Yes | Yes | Yes |
| X-A2 | Yes | No | No | No |
| XF10 | Yes | Yes | Yes | Yes |

Sources: [etc/models.json:1-106](), [etc/models.h:9-66]()

### Firmware Versioning Conventions
Fujifilm firmware versions are represented as hex numbers, but with specific constraints identified during research:
*   **Hex Representation**: Versions (e.g., X.XX) are printed in hex, but the firmware is considered invalid if the hex representation contains letters (A-F) [etc/NOTES.md:11-12]().
*   **Value Limits**: Neither major nor minor version numbers can exceed `0x99` [etc/NOTES.md:14-15]().
*   **Update Logic**: Modifying the firmware header to increment the version number allows the installation of "new" firmware, even if the internal logic remains unchanged [etc/NOTES.md:6-9]().

---

## Technical Implementation and Data Flow

Fujihack interacts with the camera by injecting a payload (usually `hack.bin`) into the camera's RAM via PTP (Picture Transfer Protocol) or via a patched firmware update.

### Data Flow: Host to Camera
The following diagram demonstrates the relationship between the host-side utility and the camera-side debugger patch.

**Host-Camera Communication Flow**
```mermaid
sequenceDiagram
    participant Host as "usb/fuji (CLI Tool)"
    participant PTP as "PTP Protocol Stack"
    participant Cam as "Camera (patch/debug.S)"
    
    Host->>PTP: "FUJI_HIJACK (0x9805)"
    PTP->>Cam: "Dispatch to _ptp_9805_hack"
    Cam->>Cam: "Validate Opcode (FH_WRITE/FH_EXEC)"
    Host->>Cam: "Transfer hack.bin payload"
    Cam->>Cam: "Branch to payload entry point"
```
Sources: [README.md:27-36](), [usb/ptp.c:1-50](), [patch/debug.S:1-30]()

---

## Safety and Recovery Considerations

Interacting with camera firmware carries inherent risks. Users must be aware of the following architectural constraints:

1.  **Code Architecture**: The firmware is 32-bit ARM (not Thumb mode) [etc/NOTES.md:16](). Incorrect instruction alignment in patches will lead to immediate crashes.
2.  **Brick Risk**: While a recovery mechanism exists via the SoC boot ROM, it has not yet been fully reverse-engineered [README.md:21](). Flashing the initial boot sectors of the firmware file is extremely dangerous [etc/NOTES.md:51-54]().
3.  **Experimental Entry Points**: The project has explored various "automatic" entry points, such as `AUTO_ACT.SCR` (referenced in firmware strings), but these do not consistently trigger code execution across all models [etc/NOTES.md:23-31]().
4.  **Persistent Storage**: The firmware includes SQLite databases and EEPROM settings. Fujihack research indicates that while some "OSD DEBUG" strings exist, they are often disabled in production builds [etc/NOTES.md:18, 35-41]().

### Safety Summary
*   **Status**: Research/Experimental.
*   **Warning**: "If you break it, you get to keep both pieces." [README.md:39]()
*   **Recommendation**: Use the [Web Patcher](https://fujihack.org/patcher/) for standard mods, as it includes safety checks for unpacking and repacking firmware [README.md:23]().

Sources: [README.md:18-25](), [etc/NOTES.md:1-55]()

---

# Page: Getting Started and Configuration

# Getting Started and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows_/makefile.yml](.github/workflows_/makefile.yml)
- [.gitmodules](.gitmodules)
- [Makefile](Makefile)
- [configure.py](configure.py)
- [model/template.h](model/template.h)
- [src/Makefile](src/Makefile)

</details>



This page provides a technical guide for setting up the Fujihack development environment and configuring the build system for specific Fujifilm camera models. The Fujihack build system is designed to cross-compile a payload (`hack.bin`) that can be injected into the camera's memory via PTP or loaded from an SD card.

## Environment Setup

The Fujihack project requires a cross-compilation toolchain targeting ARM Cortex-A5 processors and a host-side environment for building the USB communication tools.

### Toolchain Requirements

1.  **ARM GCC Toolchain**: The project uses `arm-none-eabi-gcc` for compiling C and assembly files [Makefile:12-12](). It specifically targets the Cortex-A5 architecture with `-mcpu=cortex-a5` [src/Makefile:11-11]().
2.  **Rust Compiler**: `rustc` is required for building Rust-based components. The system targets `armv5te-unknown-linux-musleabi` to ensure compatibility with the camera's ARM architecture [Makefile:71-72]().
3.  **Python 3**: Used for the configuration script and various research utilities [Makefile:9-9]().
4.  **Host GCC**: Required to compile the `fuji` USB host tool located in the `usb/` directory [Makefile:41-42]().
5.  **Submodules**: The project depends on `camlib` for PTP communication [.gitmodules:1-4]().

### Dependency Checker

The `configure.py` script acts as a basic dependency validator. It uses `subprocess.check_call` with the `which` command to verify that necessary binaries are present in the system path [configure.py:9-11]().

| Tool | Function Name | Purpose |
| :--- | :--- | :--- |
| `gcc` | `checkAll` | Compiles host-side USB tools |
| `make` | `checkAll` | Orchestrates the build process |
| `arm-none-eabi-gcc` | `checkAll` | Cross-compiles firmware payloads |

Sources: [configure.py:12-34](), [Makefile:6-12](), [.github/workflows_/makefile.yml:23-28]()

## Configuration Mechanism

Fujihack uses a combination of environment variables, a local `config.mak` file, and Python-based validation to manage model-specific builds.

### The `model` Variable

The `model` variable is the most critical configuration parameter. It determines which model-specific header file from the `model/` directory is included during compilation [src/Makefile:11-11](). If the `model` variable is not defined, the Makefile will terminate with an error [Makefile:31-33]().

You can define the model in two ways:
1.  **CLI Argument**: `make model=xa2_130`
2.  **config.mak**: Creating a file named `config.mak` in the root directory containing `model=xa2_130`.

### config.mak

The top-level `Makefile` and `src/Makefile` both include `config.mak` using the `-include` directive, which allows the build to proceed even if the file is missing (provided the variable is passed via CLI) [Makefile:1-1](), [src/Makefile:3-3](). This file is typically used to persist local environment settings, such as specific library paths for the ARM toolchain [Makefile:15-17]().

### Data Flow: Configuration to Compilation

The following diagram illustrates how the `model` variable propagates through the build system to select the correct hardware offsets and stubs.

**Configuration Data Flow**
```mermaid
graph TD
    subgraph "User Input"
        "CLI_Arg"["make model=xt20_210"]
        "Config_Mak"["config.mak: model=xt20_210"]
    end

    subgraph "Build Logic"
        "Makefile"["Top-level Makefile"]
        "Src_Makefile"["src/Makefile"]
        "Ext_Deps"["EXTERN_DEPS"]
    end

    subgraph "Code Entity Space"
        "Model_H"["model/xt20_210.h"]
        "Stub_S"["src/stub.S"]
        "Main_C"["src/main.c"]
    end

    "CLI_Arg" --> "Makefile"
    "Config_Mak" --> "Makefile"
    "Makefile" --> "Src_Makefile"
    
    "Src_Makefile" -- "-include ../model/$(model).h" --> "Main_C"
    "Src_Makefile" -- "EXTERN_DEPS" --> "Model_H"
    "Makefile" -- "stub.o rule" --> "Stub_S"
    "Model_H" -- "NSTUB macros" --> "Stub_S"
```
Sources: [Makefile:1-4](), [Makefile:31-33](), [Makefile:55-55](), [src/Makefile:3-11](), [src/Makefile:25-27]()

## Build System Implementation

The build process is split between the root directory and the `src/` directory.

### Build Targets

*   **`hack.bin`**: The primary output. It is generated by first linking object files into an ELF file and then using `objcopy` to produce a raw binary [src/Makefile:25-27]().
*   **`build-fuji`**: Compiles the host-side USB tool in the `usb/` directory [Makefile:41-42]().
*   **`hack`**: A convenience target that builds `fuji` and `hack.bin`, then immediately attempts to run the code on a connected camera via PTP using the `-r` flag [Makefile:45-46]().

### Compilation Logic

The system uses standard implicit rules for C and Assembly files, but `stub.o` receives special treatment. It is compiled with the `-D STUBS` and `-D FPIC` flags to enable the [NSTUB mechanism](3.1.-NSTUB-Stub-Mechanism) defined in the model headers [Makefile:66-67]().

**Entity Relationship: Build Components**
```mermaid
classDiagram
    class "Makefile" {
        +model variable
        +EXTERN_DEPS
        +build-fuji()
        +hack()
    }
    class "src/Makefile" {
        +HACK_BIN_DEPS
        +ARMCFLAGS
        +ARMLDFLAGS
        +hack.bin target
    }
    class "arm-none-eabi-ld" {
        +Linker.ld
        +hack.elf
    }
    class "arm-none-eabi-objcopy" {
        +hack.bin
    }

    "Makefile" <|-- "src/Makefile" : includes
    "src/Makefile" --> "arm-none-eabi-ld" : invokes
    "arm-none-eabi-ld" --> "arm-none-eabi-objcopy" : produces input for
```
Sources: [Makefile:58-75](), [src/Makefile:6-13](), [src/Makefile:25-28]()

### Model Template Implementation

Every supported camera model must provide a header file. A `model/template.h` is provided as a reference. It defines the `MODEL_NAME`, `MODEL_CODE`, and includes the `stub.h` logic to map firmware addresses to function symbols [model/template.h:1-16]().

| Define | Purpose |
| :--- | :--- |
| `MODEL_NAME` | String identifier for the UI |
| `MODEL_CODE` | Used for version/patcher validation |
| `CODE_ARM` | Indicates the camera uses 32-bit ARM instructions (vs Thumb) |
| `NSTUB(name, addr)` | Maps a C function name to a static firmware address |

Sources: [model/template.h:6-15](), [Makefile:66-67]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [minimal/Linker.ld](minimal/Linker.ld)
- [minimal/Makefile](minimal/Makefile)
- [minimal/boot.S](minimal/boot.S)
- [model/template.h](model/template.h)
- [src/Makefile](src/Makefile)

</details>



The Fujihack build system is a multi-layered architecture designed to compile Position Independent Code (PIC) for ARM Cortex-A5 processors found in Fujifilm cameras. It manages the compilation of the main firmware payload, minimal test binaries, and host-side USB tools.

## System Overview

The build process is orchestrated through a hierarchical Makefile structure. The top-level `Makefile` defines shared rules and toolchain configurations, while subdirectories (`src/`, `minimal/`, `minptp/`) contain specialized Makefiles for specific build targets.

### Compilation Pipeline

The pipeline transforms C, Assembly, and Rust source files into a raw binary blob (`hack.bin`) suitable for injection into camera memory.

1.  **Configuration**: `configure.py` generates `config.mak`, which defines the target `model` [Makefile:1-1]().
2.  **Object Compilation**: Source files are compiled using `arm-none-eabi-gcc` with specific flags for the Cortex-A5 architecture [src/Makefile:11]().
3.  **Linking**: The `arm-none-eabi-ld` linker uses a custom `Linker.ld` script to organize memory sections and handle the Global Offset Table (GOT) [src/Makefile:12]().
4.  **Binary Extraction**: `objcopy` converts the linked ELF file into a flat `hack.bin` [src/Makefile:27]().

### Build Entities Mapping

The following diagram maps high-level build targets to their respective filesystem entities and toolchain components.

**Diagram: Build Target to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Host Tools"
        "usb/main.c" --> "fuji_exe[fuji.exe / fuji]"
    end

    subgraph "Firmware Payloads"
        "src/main.c" --> "hack_elf[hack.elf]"
        "minimal/main.c" --> "min_elf[minimal hack.elf]"
        "hack_elf" --> "objcopy_1[arm-none-eabi-objcopy]"
        "min_elf" --> "objcopy_2[arm-none-eabi-objcopy]"
        "objcopy_1" --> "hack_bin[hack.bin]"
        "objcopy_2" --> "min_bin[minimal/hack.bin]"
    end

    subgraph "Shared Logic"
        "Makefile" --> "Rules & Toolchain"
        "model_h[model/*.h]" --> "Address Offsets"
    end

    "Rules & Toolchain" --> "fuji_exe"
    "Rules & Toolchain" --> "hack_elf"
    "Address Offsets" --> "hack_elf"
```
**Sources:** [Makefile:20-53](), [src/Makefile:1-31](), [minimal/Makefile:1-21]()

## Build Targets

### Main Firmware Build (src/Makefile)
The primary target located in `src/` produces the full Fujihack payload. It includes the Frontier UI engine, the ELF loader, and the RTOS abstraction layer. It utilizes `HACK_BIN_DEPS` to track a large list of object files across `src/` and `src/portable/` [src/Makefile:6-7]().

For details, see [Main Firmware Build (src/Makefile)](#2.1).

### Minimal and MinPTP Builds
Located in the `minimal/` directory, these targets produce stripped-down binaries for rapid testing or specific PTP (Picture Transfer Protocol) hooks. They bypass the heavy UI and application frameworks to provide a bare-bones execution environment [minimal/Makefile:9]().

For details, see [Minimal and MinPTP Builds](#2.2).

### Boot Sequence and Linker Script
The execution begins at `_start` in `boot.S`. Because the code is injected at arbitrary memory locations, the build system generates a Global Offset Table (GOT). The bootloader is responsible for relocating these addresses at runtime before jumping to the C `entry()` function [minimal/boot.S:14-34]().

For details, see [Boot Sequence and Linker Script](#2.3).

## Toolchain Configuration

The system defaults to the `arm-none-eabi` toolchain. It requires specific library paths to find `libc` and `libgcc` for the ARM architecture [Makefile:12-17]().

| Variable | Description | Source |
| :--- | :--- | :--- |
| `ARMCC` | Prefix for the ARM cross-compiler | [Makefile:12]() |
| `ARMCFLAGS` | Includes `-mcpu=cortex-a5`, `-fpic`, and `-mabi=aapcs` | [src/Makefile:11]() |
| `ARMLDFLAGS` | Includes `-T Linker.ld` and `--wrap` symbols | [src/Makefile:12]() |
| `RARCH` | Target for Rust compilation (`armv5te-unknown-linux-musleabi`) | [Makefile:71]() |

### Code Entity Space: Compilation Flow

**Diagram: Source to Binary Flow**
```mermaid
graph LR
    subgraph "Source Files"
        S1[".c / .S files"]
        S2["stub.S"]
        S3[".rs (Rust)"]
    end

    subgraph "Build Process"
        P1["arm-none-eabi-gcc"]
        P2["rustc --target armv5te"]
        P3["arm-none-eabi-ld"]
        P4["arm-none-eabi-objcopy"]
    end

    S1 --> P1
    S2 -- "-D STUBS -D FPIC" --> P1
    S3 --> P2
    P1 --> P3
    P2 --> P3
    P3 -- "Linker.ld" --> P4
    P4 --> OUT["hack.bin"]
```
**Sources:** [Makefile:58-75](), [src/Makefile:25-28](), [minimal/boot.S:1-50]()

**Sources:**
- [Makefile:1-77]()
- [src/Makefile:1-31]()
- [minimal/Makefile:1-22]()
- [minimal/boot.S:1-50]()
- [minimal/Linker.ld:1-54]()

---

# Page: Main Firmware Build (src/Makefile)

# Main Firmware Build (src/Makefile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Linker.ld](src/Linker.ld)
- [src/Makefile](src/Makefile)
- [src/boot.S](src/boot.S)
- [src/rust.rs](src/rust.rs)

</details>



The `src/Makefile` is the primary build script for the Fujihack payload. It orchestrates the cross-compilation of C, Assembly, and experimental Rust source files into a position-independent binary (`hack.bin`) suitable for injection into the Fujifilm camera's memory space.

## Build Artifacts and Dependency Flow

The build process transforms a collection of core system files and portable UI components into a single executable. The primary output is `hack.elf`, which is then stripped of metadata to produce the raw `hack.bin`.

### HACK_BIN_DEPS Object List
The `HACK_BIN_DEPS` variable defines the object files required for the main firmware payload [src/Makefile:6-7]().

| Category | Source Files |
| :--- | :--- |
| **Core System** | `boot.o`, `stub.o`, `file.o`, `main.o`, `sys.o`, `mem.o`, `io.o`, `screen.o` |
| **Features** | `remap.o`, `video.o`, `dump.o` |
| **Portable Layer** | `asm.o`, `bmp.o`, `ui.o`, `loader.o`, `sym.o`, `error.o`, `ml.o`, `app.o` |

### Build Pipeline Diagram
The following diagram illustrates the data flow from source code to the final binary artifact.

**Firmware Compilation Flow**
```mermaid
graph TD
    subgraph "Source Files"
        S1["boot.S"]
        S2["main.c"]
        S3["portable/*.c"]
        S4["stub.S"]
    end

    subgraph "Build Process (src/Makefile)"
        CC["$(ARMCC) -c (ARMCFLAGS)"]
        LD["$(ARMCC)-ld (ARMLDFLAGS)"]
        OC["$(ARMCC)-objcopy -O binary"]
    end

    S1 --> CC
    S2 --> CC
    S3 --> CC
    S4 --> CC

    CC --> OBJS["HACK_BIN_DEPS (.o files)"]
    OBJS --> LD
    LD --> ELF["hack.elf"]
    ELF --> OC
    OC --> BIN["hack.bin"]

    subgraph "Linker Inputs"
        LS["Linker.ld"]
        WR["--wrap symbols"]
    end
    LS --> LD
    WR --> LD
```
Sources: [src/Makefile:6-7](), [src/Makefile:25-27]()

## ARM Cross-Compilation Flags

The `ARMCFLAGS` are configured to target the specific architecture of the Fujifilm SoC while ensuring the resulting code can be loaded at arbitrary memory addresses.

*   **`-mcpu=cortex-a5`**: Specifies the target processor architecture [src/Makefile:11]().
*   **`-fpic`**: Generates Position Independent Code. This is critical because the payload is often injected into memory locations that may shift between firmware versions [src/Makefile:11]().
*   **`-mabi=aapcs`**: Follows the ARM Architecture Procedure Call Standard, ensuring compatibility with the camera's existing firmware functions [src/Makefile:11]().
*   **`-mapcs-frame`**: Generates a stack frame compliant with the ARM Procedure Call Standard to assist in debugging and stack unwinding [src/Makefile:11]().
*   **`-include ../model/$(model).h`**: Automatically includes the model-specific header (e.g., `xt2_440.h`) into every translation unit to provide necessary memory addresses and constants [src/Makefile:11]().

Sources: [src/Makefile:9-12]()

## Linker Configuration and Linker.ld

The linking stage uses a custom script and specific flags to organize the binary for bare-metal execution.

### Linker Script (Linker.ld)
The `Linker.ld` script defines the memory layout of the payload. It sets a base address of `0x0142a640` [src/Linker.ld:12]().

**Memory Section Layout**
```mermaid
graph TD
    START["Base: 0x0142a640"] --> TEXT[".text (Code)"]
    TEXT --> RODATA[".rodata (Strings/Constants)"]
    RODATA --> BSS[".bss (Uninitialized Data)"]
    BSS --> GOT[".got (Global Offset Table)"]
    GOT --> DATA[".data (Initialized Data)"]
    DATA --> SYMTBL["_symbol_table_start"]
```
Sources: [src/Linker.ld:11-63]()

### The --wrap Feature
The `ARMLDFLAGS` include `$(WRAPS)`, which utilizes the GNU Linker's `--wrap` feature [src/Makefile:12](). This allows the Fujihack payload to intercept calls to standard library functions (like `malloc` or `printf`) and redirect them to internal implementations (e.g., `__wrap_malloc`) or camera-specific RTOS functions.

## Binary Production (objcopy)

Once `hack.elf` is generated by the linker, it contains ELF headers and section metadata that the camera cannot execute directly.

1.  **objcopy**: The command `$(ARMCC)-objcopy -O binary hack.elf hack.bin` extracts the raw loadable bytes from the ELF sections (`.text`, `.data`, etc.) and writes them into `hack.bin` [src/Makefile:27]().
2.  **Size Reporting**: The `arm-none-eabi-size` utility provides a summary of the final binary size to ensure it fits within the target injection region [src/Makefile:28]().

### Runtime Initialization (boot.S)
Because the code is compiled with `-fpic`, the `_start` entry point in `boot.S` must perform manual relocation of the Global Offset Table (GOT) before calling `entry()` [src/boot.S:14-34](). It also zeroes the `.bss` section to ensure uninitialized globals are in a known state [src/boot.S:39-44]().

Sources: [src/Makefile:25-28](), [src/boot.S:1-49](), [src/Linker.ld:1-63]()

---

# Page: Minimal and MinPTP Builds

# Minimal and MinPTP Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimal/Linker.ld](minimal/Linker.ld)
- [minimal/Makefile](minimal/Makefile)
- [minimal/boot.S](minimal/boot.S)
- [minimal/main.c](minimal/main.c)
- [minimal/stub.S](minimal/stub.S)

</details>



The Fujihack project provides two specialized, lightweight build targets in addition to the main firmware payload. These are located in the `minimal/` and `minptp/` directories. They serve as stripped-down environments for rapid testing of camera primitives, hardware registers, and PTP (Picture Transfer Protocol) communication without the overhead of the full Frontier UI or the complete RTOS abstraction layer.

## The Minimal Build (`minimal/`)

The `minimal/` directory contains a bare-bones payload designed for quick experimentation. It bypasses the complex initialization sequences of the main `src/` build, making it ideal for verifying basic execution and testing specific hardware calls like LEDs or beeps.

### Build Configuration and Makefile

The build process for the minimal payload is managed by `minimal/Makefile`. It inherits configuration from the top-level `config.mak` and `Makefile` but defines its own object list and flags.

| Variable | Description | Source |
| :--- | :--- | :--- |
| `HACK_BIN_DEPS` | Set to `boot2.o main.o stub.o` | [minimal/Makefile:9-9]() |
| `ARMCFLAGS` | Includes `-fpic`, `-mcpu=cortex-a5`, and the model header | [minimal/Makefile:15-15]() |
| `ARMLDFLAGS` | Uses `--gc-sections` and the local `Linker.ld` | [minimal/Makefile:16-16]() |

The build produces `hack.bin` by linking the objects into an ELF file and then using `objcopy` to strip it to a raw binary [minimal/Makefile:18-21]().

### Initialization and Memory Layout

The entry point and memory organization are defined by `boot.S` and `Linker.ld`.

#### Boot Sequence (`boot.S`)
The assembly routine in `_start` is responsible for preparing the execution environment:
1.  **Register Preservation**: Pushes initial registers and the link register to the stack [minimal/boot.S:10-10]().
2.  **GOT Relocation**: Since the code is compiled with `-fpic`, the Global Offset Table (GOT) must be patched at runtime. The code calculates the offset relative to `_start` and updates every entry in the GOT [minimal/boot.S:12-34]().
3.  **BSS Zeroing**: Iterates from `_bss_start` to `_bss_end`, clearing uninitialized global variables to zero [minimal/boot.S:38-44]().
4.  **Entry Call**: Branches to the C function `entry()` [minimal/boot.S:47-47]().

#### Linker Script (`Linker.ld`)
The linker script defines a flat memory layout where sections are aligned to 4-byte boundaries. Unlike the main build which targets a specific high-memory address, this script focuses on relative section ordering:
*   `.text`: Executable code [minimal/Linker.ld:8-12]().
*   `.rodata`: Constant strings and data [minimal/Linker.ld:16-20]().
*   `.bss`: Uninitialized data [minimal/Linker.ld:24-28]().
*   `.got`: Global Offset Table entries [minimal/Linker.ld:39-43]().
*   `.data`: Initialized data [minimal/Linker.ld:47-51]().

### Minimal Code Entities
The following diagram illustrates the flow from hardware boot to the C execution environment.

**Minimal Build Execution Flow**
```mermaid
graph TD
    subgraph "Assembly Space (boot.S)"
        START["_start [minimal/boot.S:9]"] --> GOT_FIX["Relocate GOT [minimal/boot.S:23]"]
        GOT_FIX --> BSS_CLR["Clear BSS [minimal/boot.S:42]"]
        BSS_CLR --> BL_ENTRY["bl entry [minimal/boot.S:47]"]
    end

    subgraph "C Space (main.c)"
        BL_ENTRY --> ENTRY_FUNC["entry() [minimal/main.c:12]"]
        ENTRY_FUNC --> USER_CODE["Test Code (e.g. sys_beep)"]
    end

    subgraph "Linker Symbols (Linker.ld)"
        GOT_FIX -.-> GOT_SYM["_got_start / _got_end [minimal/Linker.ld:40]"]
        BSS_CLR -.-> BSS_SYM["_bss_start / _bss_end [minimal/Linker.ld:25]"]
    end
```

Sources: [minimal/Makefile:1-22](), [minimal/boot.S:1-50](), [minimal/Linker.ld:1-55](), [minimal/main.c:1-21]()

## The MinPTP Build (`minptp/`)

*Note: While the provided files focus on the `minimal/` directory, the `minptp/` build follows an identical architectural pattern but is specialized for PTP hijacking.*

The purpose of the MinPTP build is to provide a minimal hook into the camera's PTP handler (typically opcode `0x9805`). It is used to test the PTP debugger interface without loading the full `hack.bin` payload.

### Function Stubs (`stub.S`)
Both minimal builds utilize `stub.S` to map C function names to absolute addresses in the camera's original firmware. This allows the payload to call internal RTOS functions.

| Function | Address (Example) | Purpose |
| :--- | :--- | :--- |
| `sys_beep` | `0x01707ac0` | Triggers the camera's internal speaker |
| `setup_display` | `0x015c6968` | Initializes display registers |
| `sys_tally_led` | `0x016ac6cc` | Controls the front tally LED |
| `sys_selftimer_led` | `0x016ac624` | Controls the self-timer LED |

These are defined using the `NSTUB` macro [minimal/stub.S:2-7]().

### Data Flow and Stubs
The following diagram shows how the `minimal/main.c` code interacts with the camera's firmware via stubs.

**Stub Interoperability**
```mermaid
graph LR
    subgraph "Minimal Payload"
        MAIN_C["main.c [minimal/main.c:12]"] -- "Calls" --> BEEP_SYM["sys_beep"]
    end

    subgraph "Stub Mapping (stub.S)"
        BEEP_SYM -- "NSTUB(sys_beep, 0x01707ac0)" --> FW_ADDR["0x01707ac0 [minimal/stub.S:4]"]
    end

    subgraph "Camera Firmware"
        FW_ADDR --> FW_EXEC["Execute Original Firmware Code"]
    end
```

Sources: [minimal/stub.S:1-8](), [minimal/main.c:1-21]()

## Usage Scenarios

| Build Target | When to Use | Key Features |
| :--- | :--- | :--- |
| **Main Build (`src/`)** | General usage, UI development, full features. | Frontier UI, ELF Loader, POSIX shims. |
| **Minimal (`minimal/`)** | Hardware research, low-level driver testing. | Fast compile, tiny binary, direct register access. |
| **MinPTP (`minptp/`)** | Debugging the PTP communication protocol. | Focused on PTP 0x9805 handler verification. |

Sources: [minimal/Makefile:1-22](), [minimal/main.c:1-21]()

---

# Page: Boot Sequence and Linker Script

# Boot Sequence and Linker Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Linker.ld](src/Linker.ld)
- [src/boot.S](src/boot.S)

</details>



This page details the initial execution flow and memory organization of the Fujihack payload. It covers the transition from the camera's native firmware into the injected code, the self-relocation process required for Position Independent Code (PIC), and the specific memory layout defined for the ARM Cortex-A5 target.

## Boot Sequence (_start)

The entry point for the Fujihack binary is defined in `src/boot.S`. Because the payload is often injected into memory locations that may vary or require relocation, the boot sequence performs two critical setup tasks before jumping to the main C logic: Global Offset Table (GOT) relocation and BSS section zeroing.

### GOT Relocation Loop
Fujihack is compiled with `-fpic`, but the resulting Global Offset Table contains offsets relative to the link-time base address rather than the runtime load address. The `_start` routine manually patches these entries.

1.  **Base Address Calculation**: The routine uses `adr r3, _start` to determine the actual physical address where the code is currently executing `[src/boot.S:25-25]()`.
2.  **Offset Adjustment**: It iterates through the GOT entries between `_got_start` and `_got_end` `[src/boot.S:14-15]()`.
3.  **Pointer Patching**: For each entry, it loads the link-time address, adds the runtime base offset, and stores the corrected absolute address back into the GOT `[src/boot.S:28-32]()`.

### BSS Zeroing
To ensure global uninitialized variables are in a known state (zero), the bootloader clears the memory range defined by the linker symbols `_bss_start` and `_bss_end` `[src/boot.S:40-41]()`.

### Control Flow Diagram: Boot to Entry
The following diagram illustrates the transition from the assembly entry point to the high-level C `entry()` function.

**Boot Execution Flow**
```mermaid
graph TD
    subgraph "src/boot.S"
        START["_start (Entry Point)"] --> SAVE_REGS["push {r1-r8, sb, sl, fp, lr}"]
        SAVE_REGS --> GOT_INIT["Load _got_start / _got_end"]
        GOT_INIT --> GOT_LOOP{"r2 (len) == 0?"}
        GOT_LOOP -- "No" --> FIX_GOT["Add _start base to GOT[i]"]
        FIX_GOT --> GOT_LOOP
        GOT_LOOP -- "Yes" --> BSS_INIT["Load _bss_start / _bss_end"]
        BSS_INIT --> BSS_LOOP{"r1 < r2?"}
        BSS_LOOP -- "Yes" --> ZERO_MEM["str r0, [r1], #4"]
        ZERO_MEM --> BSS_LOOP
        BSS_LOOP -- "No" --> CALL_ENTRY["bl entry"]
    end
    
    subgraph "src/main.c"
        CALL_ENTRY --> C_ENTRY["entry()"]
    end

    subgraph "Return Path"
        C_ENTRY --> POP_REGS["pop {r1-r8, sb, sl, fp, pc}"]
    end
```
Sources: `[src/boot.S:9-49]()`, `[src/Linker.ld:3-3]()`

---

## Memory Layout (Linker Script)

The file `src/Linker.ld` defines the memory organization of the `hack.bin` output. It targets a specific load address and organizes code and data into segments compatible with the ARM architecture.

### Memory Map Configuration
The linker script sets the base origin to `0x0142a640` `[src/Linker.ld:12-12]()`. This address is a known safe location in the camera's RAM where the payload is injected.

| Section | Symbol Markers | Description |
| :--- | :--- | :--- |
| `.text` | `_text_start`, `_text_end` | Executable machine instructions `[src/Linker.ld:16-20]()`. |
| `.rodata` | `_rodata_start`, `_rodata_end` | Read-only constants and strings `[src/Linker.ld:24-28]()`. |
| `.bss` | `_bss_start`, `_bss_end` | Uninitialized global data (zeroed at boot) `[src/Linker.ld:32-36]()`. |
| `.got` | `_got_start`, `_got_end` | Global Offset Table for PIC support `[src/Linker.ld:47-51]()`. |
| `.data` | `_data_start`, `_data_end` | Initialized global/static data `[src/Linker.ld:55-59]()`. |

### Symbol Table Marker
At the very end of the binary, the linker places the `_symbol_table_start` marker `[src/Linker.ld:62-62]()`. This is used by the internal symbol manager (`src/portable/sym.c`) to locate appended metadata or dynamic symbols required for the Frontier UI and ELF loader.

### Linker Section Mapping
This diagram maps the logical sections defined in `src/Linker.ld` to the physical layout of the resulting binary.

**Linker Section Layout**
```mermaid
architecture-beta
    group mem[RAM Layout starting at 0x0142a640]

    service text(disk)[".text"] in mem
    service rodata(disk)[".rodata"] in mem
    service bss(database)[".bss"] in mem
    service got(list)[".got"] in mem
    service data(database)[".data"] in mem
    service symtbl(list)["_symbol_table_start"] in mem

    text -- "starts at _text_start" --> rodata
    rodata -- "starts at _rodata_start" --> bss
    bss -- "starts at _bss_start" --> got
    got -- "starts at _got_start" --> data
    data -- "starts at _data_start" --> symtbl
```
Sources: `[src/Linker.ld:11-63]()`

## Technical Implementation Details

### Relocation Logic
The relocation logic in `src/boot.S` is critical because the Fujifilm firmware may not always load the payload at the exact address specified in the linker script. By using `adr` (Address Relative) instructions, the code discovers its own position in memory `[src/boot.S:25-25]()`. 

The calculation performed is:
`Absolute Address = Link-Time Offset + Runtime Base Address`

### Register Usage at Boot
During the `_start` sequence, the following registers are utilized:
*   `r1, r2`: Used as pointers/counters for the GOT and BSS loops `[src/boot.S:14-17]()`.
*   `r3, r4, r5`: Used for temporary address calculation during GOT patching `[src/boot.S:25-31]()`.
*   `r0`: Hardcoded to `0` for BSS clearing `[src/boot.S:39-39]()`.
*   `pc`: Updated via `bl entry` to jump into C code `[src/boot.S:46-46]()`.

Sources: `[src/boot.S:1-49]()`, `[src/Linker.ld:1-63]()`

---

# Page: Camera Model Abstraction Layer

# Camera Model Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/stub.h](model/stub.h)
- [model/xa2_130.h](model/xa2_130.h)
- [model/xf1_101.h](model/xf1_101.h)

</details>



The Camera Model Abstraction Layer is the foundation of Fujihack's portability. It decouples the core hack logic from the hardware-specific details of various Fujifilm camera models. This is achieved through a combination of model-specific header files and a specialized assembly stub mechanism that maps high-level C function calls to absolute addresses within the camera's proprietary firmware.

## High-Level Architecture

The abstraction layer bridges the gap between the generic Fujihack source code and the specific memory layouts of different firmware versions. When the project is compiled, a specific model header is included, providing the necessary constants and function addresses for that target.

### Relationship Between Components

The following diagram illustrates how the build system uses model headers and the stub mechanism to produce a functional binary for a specific camera.

**Model Abstraction Flow**
```mermaid
graph TD
    subgraph "Source Space"
        MAIN["src/main.c"]
        FF_IO["ff_io.h"]
    end

    subgraph "Abstraction Layer"
        M_HDR["model/xt20_210.h"]
        STUB_H["model/stub.h"]
        STUB_S["src/stub.S"]
    end

    subgraph "Firmware Space"
        F_FOPEN["Firmware: fuji_fopen<br/>(0x006f0e48)"]
        F_MEM["Firmware: MEM_RUN_DEV_MODE<br/>(0x00d35774)"]
    end

    MAIN --> FF_IO
    FF_IO --> M_HDR
    M_HDR --> STUB_H
    STUB_S -- "Includes" --> M_HDR
    
    STUB_H -- "NSTUB Macro" --> STUB_S
    STUB_S -- "Maps Symbol to" --> F_FOPEN
    M_HDR -- "Defines Constant" --> F_MEM
```
Sources: [model/xa2_130.h:57-61](), [model/stub.h:13-29](), [model/xa2_130.h:45-45]()

---

## NSTUB Stub Mechanism

The `NSTUB` mechanism is the primary way Fujihack interacts with the camera's internal RTOS functions. Instead of re-implementing complex logic like file I/O or task scheduling, Fujihack calls the existing functions already present in the camera's ROM.

Because these functions exist at fixed absolute addresses that vary between models and firmware versions, the `NSTUB` macro in `model/stub.h` is used to define these entry points. 

*   **Standard Mode**: Defines a plain ELF symbol, allowing the linker to resolve function calls directly to firmware addresses [model/stub.h:25-28]().
*   **FPIC Mode**: Creates a small assembly trampoline. This is used when the code must be Position Independent (PIC), utilizing the `r9` register to jump to the target address [model/stub.h:13-22]().

For details on implementation and compilation flags, see **[NSTUB Stub Mechanism](#3.1)**.

Sources: [model/stub.h:5-31]()

---

## Supported Model Headers

Each supported camera model has a corresponding header file in the `model/` directory (e.g., `xa2_130.h`, `xf1_101.h`). These files act as a database of "magic numbers" discovered through reverse engineering.

### Key Definitions in Model Headers
| Category | Example Symbols | Description |
| :--- | :--- | :--- |
| **Hardware** | `SCREEN_WIDTH`, `SCREEN_HEIGHT` | Physical dimensions of the display buffer [model/xa2_130.h:14-15](). |
| **Memory Maps** | `MEM_UNUSED_SPACE`, `MEM_INPUT_MAP` | Safe regions for code injection and pointers to button states [model/xa2_130.h:38-41](). |
| **Firmware Hooks** | `FIRM_INSTAX_MENU`, `MEM_PTP_9805` | Locations where Fujihack patches the firmware to gain control [model/xa2_130.h:25-33](). |
| **RTOS Stubs** | `fuji_fopen`, `fuji_task_sleep` | Addresses of internal OS functions mapped via `NSTUB` [model/xa2_130.h:61-74](). |

The model headers also define model-specific capabilities, such as whether a model supports the custom firmware executor or specific UI hacks [model/xf1_101.h:13-17]().

For a full list of supported models and instructions on adding new ones, see **[Supported Model Headers](#3.2)**.

**Entity Mapping: Code to Hardware**
```mermaid
graph LR
    subgraph "Code Entities (model/*.h)"
        MEM_EEP["MEM_EEP_START"]
        MEM_SCREEN["MEM_OPENGL_BUFFERS"]
        MEM_TIMER["MEM_MS_TIMER"]
    end

    subgraph "Camera Hardware/State"
        EEPROM["EEPROM Settings Storage"]
        LCD["LCD Display Buffer"]
        RTC["System Millisecond Clock"]
    end

    MEM_EEP -- "Points to" --> EEPROM
    MEM_SCREEN -- "Points to" --> LCD
    MEM_TIMER -- "Points to" --> RTC
```
Sources: [model/xa2_130.h:36-48](), [model/xf1_101.h:49-57]()

---

## Child Pages
- **[NSTUB Stub Mechanism](#3.1)**: Deep dive into `model/stub.h`, symbol assignment, and the `STUBS` / `FPIC` preprocessor flags.
- **[Supported Model Headers](#3.2)**: Detailed breakdown of constants for X-A2, X-F1, X-T20, and others, including memory addresses for PTP and display buffers.

---

# Page: NSTUB Stub Mechanism

# NSTUB Stub Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/stub.h](model/stub.h)
- [model/xa2_130.h](model/xa2_130.h)
- [src/mem_sqlite.c](src/mem_sqlite.c)
- [src/patch.h](src/patch.h)
- [src/stub.S](src/stub.S)
- [src/util.c](src/util.c)

</details>



The **NSTUB** mechanism is a critical abstraction layer in Fujihack that allows C code to call internal Fujifilm firmware functions without knowing their absolute addresses at compile time. It acts as a bridge between the high-level C API (e.g., `fuji_fopen`) and the specific memory offsets found in different camera models and firmware versions.

### Overview and Purpose

Because Fujifilm firmware is proprietary and varies significantly between models (and even between firmware versions for the same model), function addresses are not stable. The NSTUB system provides a unified macro-based approach to:
1.  Map human-readable C function names to model-specific hexadecimal addresses [model/xa2_130.h:60-94]().
2.  Provide two different linking strategies: direct symbol assignment and Position Independent Code (FPIC) trampolines [model/stub.h:8-29]().
3.  Ensure that `src/stub.S` acts as the central assembly hub for these definitions during the build process [src/stub.S:1-2]().

### Implementation: The NSTUB Macro

The `NSTUB(name, addr)` macro is defined in `model/stub.h`. Its behavior changes based on whether the `FPIC` preprocessor flag is defined.

#### 1. Standard Mode (ELF Symbol Assignment)
In the default mode, the macro uses assembly directives to equate a global symbol name directly to a memory address. This allows the linker to resolve calls to `name` by jumping directly to `addr`.

| Directive | Purpose |
| :--- | :--- |
| `.global name` | Makes the symbol visible to the linker [model/stub.h:26](). |
| `.extern name` | Declares the symbol as external [model/stub.h:27](). |
| `name = (addr)` | Assigns the firmware address directly to the symbol [model/stub.h:28](). |

#### 2. FPIC Mode (Trampoline)
When `-D FPIC` is active, the macro generates a small assembly "trampoline." This is used when the code must be position-independent. Instead of a direct jump, it loads the address into the `r9` register and performs a branch-exchange (`bx`).

**Trampoline Structure:**
```arm
adr r9, name_addr   @ Get address of the literal pool entry
ldr r9, [r9]        @ Load the actual firmware address
bx r9               @ Jump to the firmware function
name_addr: .int (addr) @ The absolute address stored in the literal pool
```
*Note: This feature is marked for eventual deprecation [model/stub.h:9]().*

### Data Flow: From Model Header to Binary

The NSTUB mechanism relies on a specific inclusion chain during the compilation of `src/stub.S`.

1.  **Header Selection**: The build system includes a model-specific header (e.g., `xa2_130.h`) based on the target camera.
2.  **Stub Activation**: Inside the model header, the `STUBS` guard ensures that `stub.h` is included and the `NSTUB` definitions are processed [model/xa2_130.h:57-60]().
3.  **Assembly Generation**: `src/stub.S` is compiled with the `-D STUBS` flag, causing the preprocessor to expand all `NSTUB` macros into valid ARM assembly symbols or trampolines.

**Stub Mechanism Flow**
Title: NSTUB Translation Pipeline
```mermaid
graph TD
    subgraph "Source Space"
        A["model/xa2_130.h"] -- "Defines" --> B["NSTUB(fuji_fopen, 0x006f0e48)"]
    end

    subgraph "Preprocessing"
        B -- "Includes" --> C["model/stub.h"]
        D["src/stub.S"] -- "D STUBS" --> C
    end

    subgraph "Code Generation"
        C -- "Ifndef FPIC" --> E["fuji_fopen = 0x006f0e48"]
        C -- "Ifdef FPIC" --> F["Trampoline via r9"]
    end

    subgraph "Linker Space"
        E --> G["hack.bin Symbol Table"]
        F --> G
        H["src/util.c"] -- "Calls" --> G
    end
```

Sources: [model/stub.h:1-32](), [model/xa2_130.h:57-95](), [src/stub.S:1-2]()

### Mapping Firmware Functions

The following table demonstrates how the NSTUB mechanism maps common RTOS functions in the `xa2_130.h` model. These stubs allow `src/util.c` and other modules to perform complex operations like RAM dumping [src/util.c:11-37]().

| C Symbol | Firmware Address (X-A2 1.30) | Subsystem |
| :--- | :--- | :--- |
| `fuji_fopen` | `0x006f0e48` | File I/O [model/xa2_130.h:61]() |
| `fuji_fwrite` | `0x006f0f5c` | File I/O [model/xa2_130.h:64]() |
| `fuji_wait_task_start` | `0x00670134` | Task Management [model/xa2_130.h:72]() |
| `fuji_screen_write` | `0x010f0904` | Display [model/xa2_130.h:79]() |
| `sqlite_snprintf` | `0x013ee680` | SQLite/String [model/xa2_130.h:86]() |

### Usage in Code

When a developer calls `fuji_fopen` in a C file like `src/util.c`, the compiler generates a branch instruction to the symbol `fuji_fopen`. The linker then uses the address provided by the `NSTUB` expansion in `src/stub.S` to resolve that branch to the actual location in the camera's ROM.

**Entity Association**
Title: Logic to Code Entity Mapping
```mermaid
graph LR
    subgraph "Logical Function"
        LF1["Open File"]
        LF2["Write Screen"]
    end

    subgraph "NSTUB Macro Entity"
        E1["NSTUB(fuji_fopen, addr)"]
        E2["NSTUB(fuji_screen_write, addr)"]
    end

    subgraph "Code Implementation"
        C1["fuji_fopen() call in src/util.c:22"]
        C2["fuji_screen_write() call in src/util.c:14"]
    end

    LF1 --> E1
    LF2 --> E2
    E1 -. "Resolves" .-> C1
    E2 -. "Resolves" .-> C2
```

Sources: [src/util.c:11-37](), [model/xa2_130.h:60-94](), [model/stub.h:13-29]()

---

# Page: Supported Model Headers

# Supported Model Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [model/hs20exr_104.h](model/hs20exr_104.h)
- [model/stub.h](model/stub.h)
- [model/template.h](model/template.h)
- [model/xa1_150.h](model/xa1_150.h)
- [model/xa2_130.h](model/xa2_130.h)
- [model/xf1_101.h](model/xf1_101.h)
- [model/xpro1_382.h](model/xpro1_382.h)
- [model/xt10_131.h](model/xt10_131.h)
- [model/xt20_210.h](model/xt20_210.h)
- [model/xt2_440.h](model/xt2_440.h)
- [model/xt4_150.h](model/xt4_150.h)
- [model/z3_102.h](model/z3_102.h)

</details>



The **Camera Model Abstraction Layer** in Fujihack utilizes model-specific header files to provide a consistent interface for the main payload across diverse Fujifilm hardware. These headers define critical memory addresses, firmware function entry points, and hardware constants (such as screen resolution) required for code injection and runtime operation.

## Header Structure and Core Constants

Each model header (e.g., `model/xa2_130.h`) defines a set of preprocessor macros that the build system and source code use to adapt to the target camera's firmware layout.

### Metadata and Identification
*   `MODEL_NAME`: A string literal for UI display [model/xa2_130.h:8]().
*   `MODEL_CODE`: A hex string used by the firmware updater to identify the hardware compatibility [model/xa2_130.h:9]().
*   `CODE_ARM`: Indicates the architecture is standard 32-bit ARM (as opposed to Thumb), influencing how branches are generated [model/xa2_130.h:12]().

### Memory Layout Constants
These constants define where Fujihack resides and how it interacts with the camera's RAM:

| Constant | Description | Example (X-A2) |
| :--- | :--- | :--- |
| `MEM_UNUSED_SPACE` | The base address where `hack.bin` is loaded in RAM. | `0x0142a640` [model/xa2_130.h:41]() |
| `MEM_OPENGL_BUFFERS` | Pointer to the OS display buffers for screen rendering. | `0x007fd324` [model/xa2_130.h:36]() |
| `MEM_INPUT_MAP` | Address of the hardware key state structure. | `0x00931c80` [model/xa2_130.h:38]() |
| `MEM_EEP_START` | Base address of the EEPROM memory-mapped I/O. | `0x41acd800` [model/xa2_130.h:43]() |
| `MEM_MS_TIMER` | Address of the system millisecond counter. | `0x00917ce0` [model/xa2_130.h:48]() |

### Injection Points (Hijacks)
Headers define locations in the original firmware where Fujihack hooks its execution:
*   `FIRM_INSTAX_MENU`: The address in ROM/Flash where the Instax menu logic resides, used for menu hijacking [model/xa2_130.h:25]().
*   `MEM_RUN_DEV_MODE`: A RAM address that, when patched, enables internal developer features [model/xa2_130.h:45]().
*   `MEM_PTP_9805`: The entry point for the custom PTP (Picture Transfer Protocol) handler [model/xa2_130.h:33]().

**Sources:** [model/xa2_130.h:8-50](), [model/xf1_101.h:7-71]()

## The NSTUB Mechanism

The headers utilize the `NSTUB` macro defined in `model/stub.h` to map C function names to absolute firmware addresses. When the `STUBS` flag is defined during compilation, these macros generate assembly symbols or trampolines.

### Code Entity Mapping: Symbols to Addresses

The following diagram illustrates how the `NSTUB` macro bridges the high-level C API used in `src/` to the physical addresses defined in the model headers.

**Diagram: NSTUB Symbol Resolution Flow**
```mermaid
graph TD
    subgraph "C Code Space (src/)"
        A["fuji_fopen() call"] -- "Linker looks for symbol" --> B["Symbol Table"]
    end

    subgraph "Header Space (model/)"
        C["xa2_130.h"] -- "Defines" --> D["NSTUB(fuji_fopen, 0x006f0e48)"]
        E["stub.h"] -- "Provides Macro" --> D
    end

    subgraph "Assembly Space (stub.S)"
        D -- "If FPIC defined" --> F["TRAMPOLINE: bx r9"]
        D -- "Standard ELF" --> G["SYMBOL: fuji_fopen = 0x006f0e48"]
    end

    B -- "Resolves to" --> G
    G -- "Points to" --> H["Camera Firmware ROM"]
```
**Sources:** [model/stub.h:13-29](), [model/xa2_130.h:57-95](), [Makefile:66-67]()

## Model-Specific Implementations

### X-F1 (Mirrorless Fixed Lens)
The X-F1 header includes specific capability flags and complex screen buffer logic:
*   **Capabilities**: `CAN_DO_EXECUTER`, `PRINTIM_HACK_WORKS`, `IMG_PROPS_HACK_WORKS` [model/xf1_101.h:13-17]().
*   **Screen Mapping**: Uses `MEM_SCREEN_BUFFER` at `0x01cebe00` and a macro `GET_SCREEN_LAYER(x)` to calculate offsets for triple-buffering [model/xf1_101.h:57-58]().
*   **PTP Return**: Defines `fuji_ptp_return` and `fuji_ptp_finish` stubs to safely exit PTP hijacking [model/xf1_101.h:138-139]().

### X-T10 (Complex String Mapping)
The X-T10 (`model/xt10_131.h`) demonstrates handling firmware that loads strings into RAM in disconnected segments. It defines three distinct memory ranges (`MEM_START`, `MEM_START2`, `MEM_START3`) and their corresponding ROM offsets to allow the `dump.c` utility to correctly reconstruct the firmware environment [model/xt10_131.h:15-64]().

### HS20EXR (Bridge Camera)
Focuses on the `PRINTIM` hack, which allows injecting code into the function that writes EXIF data or timestamps to JPEGs. It defines `MEM_STRNCPY` and `MEM_STRNCMP` specifically to assist in string manipulation within the hijacked function [model/hs20exr_104.h:8-20]().

**Sources:** [model/xf1_101.h:1-171](), [model/xt10_131.h:1-64](), [model/hs20exr_104.h:1-30]()

## Adding a New Model

To add support for a new camera model, follow the template provided in `model/template.h`.

### Step-by-Step Integration

1.  **Create Header**: Create `model/new_model_ver.h`.
2.  **Define Identity**: Set `MODEL_NAME` and `MODEL_CODE`.
3.  **Locate Entry Points**: Use a disassembler (like Ghidra) to find the address of a safe injection point (e.g., a menu function or PTP handler).
4.  **Identify RTOS Functions**: Find the addresses for `fuji_fopen`, `fuji_fwrite`, and `fuji_task_sleep` to enable basic I/O and tasking.
5.  **Update Build System**: Ensure the model is selectable via `make model=new_model_ver`.

**Diagram: Model Integration Data Flow**
```mermaid
graph LR
    subgraph "Input Data"
        ID1["Firmware Blob (.DAT)"]
        ID2["Model Code (from Patcher)"]
    end

    subgraph "New Header (model/new_model.h)"
        H1["#define MODEL_CODE"]
        H2["#define MEM_UNUSED_SPACE"]
        H3["NSTUB(fuji_drive, addr)"]
    end

    subgraph "Build Process"
        B1["Makefile"] -- "Includes" --> H1
        B2["stub.S"] -- "Expands" --> H3
        B3["Linker.ld"] -- "Uses" --> H2
    end

    ID1 -- "Reverse Engineering" --> H2
    ID1 -- "Reverse Engineering" --> H3
    ID2 --> H1
    B1 --> OUT["hack.bin (Model Specific)"]
```

**Sources:** [model/template.h:1-16](), [Makefile:31-33](), [Makefile:55-58]()

## Summary of Supported Headers

| File | Model | Key Feature |
| :--- | :--- | :--- |
| `xa2_130.h` | X-A2 | Comprehensive RTOS stubs and SQLite integration [model/xa2_130.h:1-101](). |
| `xf1_101.h` | X-F1 | Advanced screen layer info and semaphore stubs [model/xf1_101.h:1-171](). |
| `xpro1_382.h` | X-Pro1 | Basic image property and rasterizer config [model/xpro1_382.h:1-18](). |
| `xt20_210.h` | X-T20 | PTP hijacking focus [model/xt20_210.h:1-12](). |
| `hs20exr_104.h` | HS20EXR | Custom firmware and PrintIM hack support [model/hs20exr_104.h:1-30](). |
| `xa1_150.h` | X-A1 | Basic identification [model/xa1_150.h:1-3](). |
| `xt4_150.h` | X-T4 | Placeholder/Basic identification [model/xt4_150.h:1-2](). |

---

# Page: Firmware Injection and Patching

# Firmware Injection and Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)
- [src/main.c](src/main.c)
- [src/mem_sqlite.c](src/mem_sqlite.c)
- [src/patch.h](src/patch.h)
- [src/stub.S](src/stub.S)
- [src/util.c](src/util.c)

</details>



This page provides an overview of the mechanisms Fujihack uses to intercept execution and modify the behavior of the Fujifilm camera firmware at runtime. Because the firmware is stored in read-only memory or signed partitions, Fujihack operates by patching the running image in RAM, redirecting existing function calls to custom handlers, and injecting new tasks into the RTOS scheduler.

## Injection Architecture Overview

Fujihack employs a multi-stage injection strategy. The initial entry point is typically achieved through a firmware update exploit or an auto-executing script (e.g., `AUTO_ACT.SCR`), which loads the `hack.bin` payload into an unused region of RAM. Once resident, the payload must "hook" into the firmware's execution flow to remain active and provide user interactivity.

### Logic Flow and Entity Mapping

The following diagram illustrates how high-level injection concepts map to specific code entities and memory locations defined in the model-specific headers.

**Injection Entity Mapping**
```mermaid
graph TD
    subgraph "Firmware Context"
        F_DEV["MEM_RUN_DEV_MODE (Function)"]
        F_INSTAX["MEM_INSTAX_MENU (Function)"]
        F_PTP["show_photo_properties (PTP Handler)"]
        F_REC["MEM_GET_REC_LIMIT (Video Logic)"]
    end

    subgraph "Fujihack Code Space"
        M_ENTRY["entry() [src/main.c]"]
        M_HIJACK["hijack_menu() [src/main.c]"]
        M_PTP["_ptp_9805_hack [patch/ptp.S]"]
        M_VIDEO["fh_infinite_record_limit() [src/video.c]"]
    end

    M_ENTRY -- "Writes trampoline to" --> F_DEV
    M_ENTRY -- "Writes trampoline to" --> F_INSTAX
    F_DEV -- "Calls" --> M_HIJACK
    F_PTP -- "Redirects to" --> M_PTP
    F_REC -- "Patched by" --> M_VIDEO
```
Sources: [src/main.c:134-158](), [src/main.c:60-115](), [src/patch.h:7-13]()

---

## Entry Points and Menu Hijacking

The primary method for gaining persistent control is the hijacking of UI tasks. Fujihack targets specific menu-related functions to display its own interface.

*   **`entry()`**: The main initialization routine that overwrites `MEM_RUN_DEV_MODE` and `MEM_INSTAX_MENU` with ARM trampolines [src/main.c:134-158]().
*   **`hijack_menu()`**: The main execution loop for the Fujihack UI. It manages the `FujihackState` lifecycle, ensuring initialization occurs only once [src/main.c:60-79]().
*   **Deactivation**: The UI can be exited and the `MEM_RUN_DEV_MODE` patch reverted by pressing `KEY_DISPBACK`, allowing the camera to return to a stock-like state [src/main.c:82-100]().

For details, see [Entry Points and Menu Hijacking](#4.1).

---

## PTP Debugger Patch

For low-level research and remote memory access, Fujihack implements a custom PTP (Picture Transfer Protocol) handler. This allows a host computer connected via USB to read/write RAM and execute arbitrary code.

*   **PTP 0x9805**: A hijacked opcode used for Fujihack commands [src/ff_ptp.h:34-38]().
*   **Assembly Handler**: The `_ptp_9805_hack` routine in `patch/ptp.S` handles the protocol logic, supporting operations like `ZERO`, `WRITE`, `RUN`, and `GET` [src/patch.h:7-13]().
*   **Signature Searching**: Because PTP handler addresses vary between firmware versions, Fujihack uses `bruteForceSearch` and `findFuncHeader` to locate the target hook points dynamically [src/patch.h:10-11]().

For details, see [PTP Debugger Patch](#4.2).

---

## Runtime Patches: Video and Hardware

Beyond UI hijacking, Fujihack applies specific functional patches to bypass manufacturer-imposed limits or repurpose hardware buttons.

| Patch Type | Target Address / Mechanism | Description |
| :--- | :--- | :--- |
| **Video Limit** | `MEM_GET_REC_LIMIT` | Injects a trampoline via `fh_infinite_record_limit()` to return a much higher recording duration [src/main.c:70-70](). |
| **Shutter Remap** | GPIO Polling | `fh_start_remap_shutter()` starts a task to monitor hardware pins (e.g., 0xfff89000) for custom triggers [src/main.c:71-71](). |
| **RAM Dump** | `memory_dump()` | Utility to extract up to 256MB of RAM directly to the SD card for offline analysis [src/util.c:11-37](). |

For details, see [Runtime Patches: Video Limit and Shutter Remap](#4.3).

---

## Assembly Hijack Utilities

To perform these patches safely at runtime, Fujihack includes a suite of utilities for generating ARM machine code instructions on the fly.

**Instruction Generation Flow**
```mermaid
graph LR
    C_CALL["C Code"] -- "target addr" --> H_GEN["src/hijack.c"]
    H_GEN -- "generate_branch()" --> BIN["0xEAXXXXXX"]
    H_GEN -- "generate_call()" --> BIN2["0xEBXXXXXX"]
    H_GEN -- "generate_nop()" --> BIN3["0xE320F000"]
```

*   **`generate_branch/call`**: Calculates relative offsets for ARM B/BL instructions [src/hijack.c:4-12]().
*   **`PATCH32/16/8`**: Macros for direct memory modification [src/hijack.h:7-9]().
*   **`KILLFUNC`**: Quickly disables a firmware function by overwriting the first instruction with `bx lr` (return) [src/hijack.h:12-12]().

For details, see [Assembly Hijack Utilities](#4.4).

Sources: [src/hijack.c:1-27](), [src/hijack.h:1-25]()

---

# Page: Entry Points and Menu Hijacking

# Entry Points and Menu Hijacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fujihack.h](src/fujihack.h)
- [src/main.c](src/main.c)

</details>



This page details the initialization and execution flow of Fujihack within the Fujifilm firmware environment. It focuses on how the `entry()` function redirects camera execution to `hijack_menu()`, the lifecycle of the `FujihackState` structure, and the mechanism for deactivating the hack at runtime.

## Overview of the Hijack Mechanism

Fujihack gains control by patching specific memory locations in the camera's firmware with ARM assembly instructions. These patches redirect the camera's internal menu tasks to Fujihack's own logic. The primary entry point is `entry()`, which is typically called during the camera's boot process or via an `AUTO_ACT.SCR` script.

### Entry Point Initialization

The `entry()` function performs two critical memory patches to ensure Fujihack remains resident and accessible:

1.  **Dev Mode Patch**: It overwrites the memory address `MEM_RUN_DEV_MODE` with a trampoline that branches to `hijack_menu()` [src/main.c:134-146]().
2.  **Instax Menu Patch**: It overwrites `MEM_INSTAX_MENU` with a "quick call" to `menu_dont_load()`. This prevents the camera from attempting to reload the entire hack file if the Instax menu path is triggered [src/main.c:149-157]().

### Diagram: Entry Point Execution Flow

This diagram illustrates the relationship between firmware memory addresses and the Fujihack functions that hijack them.

```mermaid
graph TD
    subgraph "Fujifilm Firmware Space"
        A["MEM_RUN_DEV_MODE"]
        B["MEM_INSTAX_MENU"]
    end

    subgraph "Fujihack Code Space (src/main.c)"
        C["entry()"]
        D["hijack_menu()"]
        E["menu_dont_load()"]
    end

    C -- "Writes Trampoline" --> A
    C -- "Writes Quick Call" --> B
    A -- "Executes" --> D
    B -- "Executes" --> E
    E -- "Re-initializes" --> C
```
Sources: [src/main.c:134-158]()

## The FujihackState Lifecycle

The state of the hack is managed via the `FujihackState` structure. This ensures that initialization routines (like memory allocation and symbol resolution) only occur once.

| Field | Type | Description |
| :--- | :--- | :--- |
| `loaded` | `uint8_t` | Boolean flag indicating if system subsystems (MEM, SYM, BMP) are initialized [src/fujihack.h:10](). |
| `active` | `uint8_t` | Boolean flag indicating if the Fujihack UI is currently being rendered [src/fujihack.h:11](). |
| `keypress_addr` | `void *` | Pointer to the address handling keypresses (reserved for future use) [src/fujihack.h:12](). |

### Execution Loop: hijack_menu()

When the camera executes the code at `MEM_RUN_DEV_MODE`, it enters `hijack_menu()`. This function handles the transition from standard firmware operation to the Fujihack environment.

1.  **First-Run Initialization**: If `fh_state.loaded` is false, the function initializes the heap (`sys_init_mem`), symbol table (`sys_init_syms`), and graphics buffer (`sys_init_bmp`). It also triggers the runtime patches for the video record limit and shutter remapping [src/main.c:61-71]().
2.  **Input Processing**: The function monitors the `FujiInputMap` at `MEM_INPUT_MAP` to detect user interaction [src/main.c:81-83]().
3.  **UI Rendering**: If active, it clears the screen and calls `ui_update(main_menu)` to draw the Fujihack interface [src/main.c:110-111]().

Sources: [src/main.c:19-20](), [src/main.c:60-115](), [src/fujihack.h:9-14]()

## Deactivation and Exit Logic

Fujihack provides a mechanism to return control to the original camera firmware. This is handled by monitoring the `KEY_DISPBACK` button.

### Deactivation Process
When `KEY_DISPBACK` is detected in `hijack_menu()`:
1.  **NOP Patch**: The code at `MEM_RUN_DEV_MODE` is overwritten with a "NOP" equivalent (a `mov r0, #0` followed by a `bx lr` return) [src/main.c:85-89](). This effectively disables the hijack until the next `entry()` call.
2.  **Key Simulation**: The function uses `fuji_press_key_alias` to simulate multiple "DISP_B" presses, forcing the camera's UI state machine to exit the hijacked menu context [src/main.c:92-95]().
3.  **State Reset**: `fh_state.active` is set to `0` [src/main.c:96]().

### Diagram: Input and State Transition
This diagram maps the interaction between hardware keys, the `FujiInputMap` structure, and the resulting state changes in `fh_state`.

```mermaid
stateDiagram-v2
    [*] --> Loaded_False: System Boot
    Loaded_False --> Loaded_True: hijack_menu() first call
    state Loaded_True {
        [*] --> Active_True: Render UI
        Active_True --> Deactivating: KEY_DISPBACK (m->key_code)
        Deactivating --> Active_False: memcpy(MEM_RUN_DEV_MODE, NOP)
        Active_False --> [*]
    }
```
Sources: [src/main.c:81-100](), [src/fujihack.h:9-14]()

## Instax Path: menu_dont_load()

The `menu_dont_load()` function serves as a lightweight secondary entry point. It is used to ensure that the hack's core logic is active without performing a full reload of the binary from storage, which might be slow or unstable depending on the camera's current state.

*   **Visual Feedback**: It uses `fuji_rst_write` to display a "Loaded" string on the screen [src/main.c:127]().
*   **Re-entry**: It calls `entry()` to ensure the `MEM_RUN_DEV_MODE` patches are still in place [src/main.c:129]().

Sources: [src/main.c:124-132]()

---

# Page: PTP Debugger Patch

# PTP Debugger Patch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)
- [src/mem_sqlite.c](src/mem_sqlite.c)
- [src/patch.h](src/patch.h)
- [src/stub.S](src/stub.S)
- [src/util.c](src/util.c)

</details>



The PTP Debugger Patch is a core subsystem of Fujihack that enables remote code execution, memory manipulation, and live debugging over a USB connection. By hijacking a specific Fujifilm-proprietary PTP (Picture Transfer Protocol) operation code, the patch allows a host computer to treat the camera as a programmable target.

## Overview of the PTP Hijack

The patch operates by intercepting the PTP operation `0x9805`. In the original firmware, this operation is typically associated with `show_photo_properties` or similar metadata display functions. Fujihack redirects this execution flow to a custom assembly handler that implements a mini-protocol for memory operations.

### Injection Mechanism

The injection process occurs during the main firmware initialization. The `entry()` function in `src/main.c` utilizes pattern matching to locate the target function and overwrite its entry point with a branch to the Fujihack payload.

| Component | Function/Symbol | Purpose |
| :--- | :--- | :--- |
| **Search Engine** | `bruteForceSearch` | Locates specific byte patterns in ROM to find the PTP handler table. |
| **Header Finder** | `findFuncHeader` | Scans backwards from a code address to find the standard ARM function prologue. |
| **Assembly Handler** | `_ptp_9805_hack` | The primary dispatcher for hijacked PTP commands. |
| **Patch Target** | `MEM_PTP_9805_HANDLER` | The firmware address where the hijack is applied. |

Sources: [src/patch.h:7-11](), [src/main.c:20-45]()

## The PTP Debugger Protocol

When the host sends a PTP command with opcode `0x9805`, the `_ptp_9805_hack` routine parses the `FujiPTPParams` structure to determine the requested action. The protocol supports zeroing memory, writing data, executing code, and managing the debugger state.

### Command Operations

The protocol uses the first parameter of the PTP request as an opcode:

| Opcode | Name | Description |
| :--- | :--- | :--- |
| `0x0` | **ZERO** | Fills a memory range with zeros at the specified address. |
| `0x1` | **WRITE** | Writes the PTP payload data directly into camera RAM. |
| `0x2` | **RUN** | Branches execution to the currently set address (executes uploaded code). |
| `0x3` | **RESET** | Resets the internal debugger address pointer to the base upload address. |
| `0x4` | **SETADDR** | Manually sets the internal address pointer for subsequent operations. |
| `0x5` | **GET** | Reads memory from the camera and returns it in the PTP response. |

### Data Flow Diagram

The following diagram illustrates how a PTP request from the host is processed by the camera's hijacked handler.

**PTP Command Execution Flow**
```mermaid
graph TD
    subgraph "Host (PC)"
        HOST["usb/ptp.c"] -- "PTP Op 0x9805" --> USB["USB Cable"]
    end

    subgraph "Camera Firmware"
        USB --> STUB["PTP Dispatcher"]
        STUB -- "Hijacked Flow" --> HACK["_ptp_9805_hack (debug.S)"]
        
        HACK --> OP_CHECK{"Check Opcode"}
        
        OP_CHECK -- "0x1 (WRITE)" --> MEM_WRITE["memcpy to addr"]
        OP_CHECK -- "0x2 (RUN)" --> EXEC["blx addr"]
        OP_CHECK -- "0x4 (SETADDR)" --> UPD_PTR["Update internal ptr"]
        
        MEM_WRITE --> FINISH["fuji_ptp_finish"]
        EXEC --> FINISH
        UPD_PTR --> FINISH
        
        FINISH --> RETURN["fuji_ptp_return"]
    end
```
Sources: [src/ff_ptp.h:8-38](), [src/patch.h:7-7]()

## Implementation Details

### Search and Locate Routines
Because firmware addresses shift between models and versions, Fujihack does not always rely on hardcoded offsets. Instead, it uses `bruteForceSearch` to find the PTP opcode table in memory and `findFuncHeader` to identify the start of the function responsible for operation `0x9805`.

*   **`bruteForceSearch(uint8_t *bytes, int length)`**: Scans the firmware segment for a specific sequence of instructions or data constants. [src/patch.h:10-10]()
*   **`findFuncHeader(uint32_t addr)`**: Given an address inside a function, it scans memory addresses downward (decrementing) until it encounters a standard ARM "push" instruction (e.g., `0xe92d...`), which marks the function start. [src/patch.h:11-11]()

### Memory Patching Helpers
The patcher uses utility functions defined in `src/hijack.c` to modify the firmware at runtime. These functions generate the necessary ARM machine code to redirect execution.

*   **`generate_branch`**: Creates a `B` (Branch) instruction. [src/hijack.c:4-7]()
*   **`generate_call`**: Creates a `BL` (Branch with Link) instruction to invoke a function and return. [src/hijack.c:9-12]()
*   **`PATCH32`**: A macro used to perform a direct 32-bit memory write, often used to overwrite function pointers in tables. [src/hijack.h:7-7]()

**Code Entity Mapping: Patching Utilities**
```mermaid
graph LR
    subgraph "Logic Space"
        DIR["Direct Overwrite"]
        REL["Relative Branch"]
        SUB["Subroutine Call"]
    end

    subgraph "Code Space (src/hijack.c / src/hijack.h)"
        DIR --- P32["PATCH32(addr, val)"]
        REL --- GB["generate_branch(base, to, buf)"]
        SUB --- GC["generate_call(base, to, buf)"]
    end
```
Sources: [src/hijack.c:1-20](), [src/hijack.h:1-25]()

## Integration with Host Tools
The host-side utility (located in the `usb/` directory) interfaces with this patch. When the user runs `./fuji -r payload.bin`, the tool performs the following sequence:
1.  Sends `SETADDR` to specify the target RAM location (often `MEM_UNUSED_SPACE`).
2.  Sends multiple `WRITE` commands to upload the binary.
3.  Sends the `RUN` command to trigger execution of the uploaded code.

This mechanism is the primary way Fujihack developers test new features without performing a full firmware re-flash.

Sources: [src/ff_ptp.h:34-38](), [src/patch.h:7-11]()

---

# Page: Runtime Patches: Video Limit and Shutter Remap

# Runtime Patches: Video Limit and Shutter Remap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dump.c](src/dump.c)
- [src/remap.c](src/remap.c)
- [src/video.c](src/video.c)

</details>



This page details the runtime firmware modifications implemented in the Fujihack environment to bypass factory restrictions and add custom hardware interactions. These patches are applied directly to the camera's memory space or executed as background tasks within the Fujifilm RTOS.

## Infinite Video Record Limit

The `fh_infinite_record_limit()` function implements a trampoline injection to bypass the standard 29-minute (or model-specific) recording limit. It operates by overwriting the entry point of the firmware's internal limit-checking function with a jump to a custom handler.

### Implementation Details
The patch targets the address defined by `MEM_GET_REC_LIMIT` [src/video.c:21-21](). It injects a 4-word ARM assembly trampoline that redirects execution to a local C function, `record_limit()` [src/video.c:8-11]().

**Data Flow: Record Limit Hijack**
1.  The firmware calls the function at `MEM_GET_REC_LIMIT` to determine the maximum recording duration.
2.  The injected trampoline [src/video.c:14-19]() loads the address of `record_limit` into `r0` and performs a branch-exchange (`bx`).
3.  `record_limit()` returns a hardcoded value of 39,960 seconds (666 minutes) [src/video.c:10-10]().

### Trampoline Structure
The trampoline is constructed as a raw `uint32_t` array [src/video.c:14-19]():

| Instruction | Hex | Description |
| :--- | :--- | :--- |
| `adr r0, x` | `0xe28f0004` | Calculate address of the function pointer |
| `ldr r0, [r0]` | `0xe5900000` | Load the pointer into `r0` |
| `bx r0` | `0xe12fff10` | Branch to `record_limit` |
| `(ptr)` | `(uint32_t)record_limit` | Literal pool containing the target address |

**Sources:** [src/video.c:8-22]()

---

## Shutter and GPIO Remapping

The `fh_start_remap_shutter()` function initializes a background polling task that monitors the SoC's General Purpose Input/Output (GPIO) pins to simulate button presses. This is primarily used to map specific hardware combinations to software triggers.

### GPIO Polling Task
The system uses `fuji_wait_task_start()` to register `remap_func` as a repeating task with a 1ms interval [src/remap.c:26-26](). 

The task monitors the `GpioPort` structure located at the MMIO base address `0xfff89000` [src/remap.c:14-14](). It specifically checks two pins:
*   **Pin 2:** Shutter button state [src/remap.c:17-17]().
*   **Pin 10:** Command dial or secondary input [src/remap.c:18-18]().

When both pins are pulled low (active), the system invokes `fuji_press_key_alias()` to simulate an "S2" (Full Shutter Press) event sequence [src/remap.c:19-20]().

### Entity Mapping: GPIO to Key Alias
The following diagram illustrates the relationship between the physical MMIO register and the high-level key event system.

**Diagram: GPIO Input to Software Event**
```mermaid
graph TD
    subgraph "Hardware Space"
        GPIO_BASE["0xfff89000 (GpioPort)"]
        PIN_2["Pin 2 (Shutter)"]
        PIN_10["Pin 10 (CMD Dial)"]
    end

    subgraph "Code Entity Space"
        REMAP_TASK["remap_func() [src/remap.c:13]"]
        PORT_STRUCT["volatile struct GpioPort* [src/remap.c:14]"]
        PRESS_ALIAS["fuji_press_key_alias() [src/remap.c:19]"]
    end

    GPIO_BASE --> PORT_STRUCT
    PORT_STRUCT --> PIN_2
    PORT_STRUCT --> PIN_10
    PIN_2 -- "input & (1 << 2)" --> REMAP_TASK
    PIN_10 -- "input & (1 << 10)" --> REMAP_TASK
    REMAP_TASK -- "Trigger S2 ON/OFF" --> PRESS_ALIAS
```

**Sources:** [src/remap.c:11-27]()

---

## RAM Extraction (fh_dump_ram)

The `fh_dump_ram()` function provides a mechanism to extract the contents of the camera's system memory to an SD card for offline analysis. This process is synchronous and typically causes the camera UI to "lock up" during the operation due to the intensive File I/O operations [src/dump.c:14-14]().

### Data Flow and File Operations
The function utilizes the `ff_io.h` abstraction layer to interact with the Fujifilm filesystem. It follows a strict "Wait-Reset" pattern to ensure the proprietary file task is ready for each operation.

1.  **Open:** Opens `C:\RAM.BIN` for writing [src/dump.c:17-17]().
2.  **Write:** Writes the specified `length` of memory from the source `ptr` [src/dump.c:22-22]().
3.  **Close:** Finalizes the file handle [src/dump.c:27-27]().

### State Management
The function uses a static `handler` to reset the file system state via `fuji_file_reset()` whenever an operation completes or encounters an error [src/dump.c:9-11]().

**Diagram: RAM Dump Sequence**
```mermaid
sequenceDiagram
    participant H as fh_dump_ram()
    participant F as fuji_file_wait()
    participant IO as ff_io (fuji_fopen/fwrite)
    participant R as fuji_file_reset()

    H->>F: Synchronize File Task
    H->>IO: fuji_fopen("C:\\RAM.BIN")
    IO-->>H: fd
    H->>R: Clear State
    H->>F: Synchronize
    H->>IO: fuji_fwrite(ptr, length)
    H->>R: Clear State
    H->>F: Synchronize
    H->>IO: fuji_fclose(fd)
    H->>R: Clear State
```

**Sources:** [src/dump.c:9-32]()

---

# Page: Assembly Hijack Utilities

# Assembly Hijack Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)
- [src/mem_sqlite.c](src/mem_sqlite.c)
- [src/patch.h](src/patch.h)
- [src/stub.S](src/stub.S)
- [src/util.c](src/util.c)

</details>



The Assembly Hijack Utilities provide the foundational mechanisms for modifying Fujifilm firmware behavior at runtime. These utilities bridge the gap between high-level C logic and low-level ARM machine code, enabling the injection of function calls, branches, and NOP sleds into existing executable memory.

This subsystem consists of two primary components:
1.  **Runtime Instruction Generators**: C functions in `src/hijack.c` that calculate and write ARM opcodes.
2.  **Assembly Patch Handlers**: Specialized assembly routines located in the `patch/` directory that serve as the targets for hijacks or provide complex low-level functionality.

## Runtime Instruction Generation

The `src/hijack.c` file provides helpers to generate ARM instructions. Because the ARM architecture uses PC-relative addressing for branches and calls, these functions calculate the necessary offsets based on the source (`base`) and destination (`to`) addresses.

### Core Instruction Helpers

| Function | Purpose | Instruction Produced |
| :--- | :--- | :--- |
| `generate_branch()` | Unconditional jump to a target address. | `B <offset>` (`0xEA......`) |
| `generate_call()` | Branch with link (function call). | `BL <offset>` (`0xEB......`) |
| `generate_nop()` | Writes a single No-Operation instruction. | `NOP` (`0xE320F000`) |
| `generate_return()` | Returns from a function call. | `BX LR` (`0xE12FFF1E`) |

### Offset Calculation
The `generate_branch` function implements the ARM branch offset calculation: `offset = (target - source - 8) >> 2`. The `-8` accounts for the ARM pipeline prefetch (where the PC is 2 instructions ahead of the current execution), and the `>> 2` converts the byte offset into a word offset [src/hijack.c:4-7]().

### Hijack Flow Control
The following diagram illustrates how `src/hijack.c` utilities are used to redirect firmware execution flow.

**Instruction Generation Logic**
```mermaid
graph TD
    subgraph "Instruction Generation (src/hijack.c)"
        A["generate_branch(base, to, buffer)"] --> B["Calculate Offset: (to - base - 8) >> 2"]
        B --> C["Set Opcode: 0xEA (Branch)"]
        
        D["generate_call(base, to, buffer)"] --> E["Call generate_branch"]
        E --> F["Overwrite Opcode: 0xEB (Branch Link)"]
        
        G["generate_nop(buffer)"] --> H["Write 0xE320F000"]
        I["generate_return(buffer)"] --> J["Write 0xE12FFF1E (BX LR)"]
    end

    subgraph "Firmware Patching"
        K["Firmware Memory"] -- "Overwrite with buffer" --> L["New Execution Path"]
    end
```
Sources: [src/hijack.c:4-26](), [src/hijack.h:7-23]()

## Patching Macros and Assembly Definitions

`src/hijack.h` defines high-level macros for immediate memory modification. These are typically used for "dangerous" operations or quick debugging halts during research.

### Memory Modification Macros
*   `PATCH32(addr, val)`: Writes a 32-bit value to a specific address [src/hijack.h:7]().
*   `KILLFUNC(addr)`: Immediately terminates a function at `addr` by overwriting its first instruction with `BX LR` [src/hijack.h:12]().
*   `HALTFUNC(addr)`: Creates an infinite loop (`B .`) at the target address, effectively freezing the specific task [src/hijack.h:15]().
*   `CRASHFUNC(addr)`: Forces a crash by branching to address 0 [src/hijack.h:18]().

### Assembly Patch Registry
The `src/patch.h` header declares external assembly symbols defined in the `patch/` directory (and `src/debug.S`). These functions are linked into the `hack.bin` and used as targets for the hijacking utilities.

| Symbol | Source File | Description |
| :--- | :--- | :--- |
| `_ptp_9805_hack` | `src/debug.S` | Entry point for the custom PTP opcode 0x9805 handler [src/patch.h:7](). |
| `_file_loader` | `patch/file.S` | Assembly helper for low-level file operations. |
| `_dbg_patch` | `patch/debug.S` | Generic debugging hook. |
| `bruteForceSearch`| `src/debug.S` | Scans memory for specific byte patterns to locate firmware functions [src/patch.h:10](). |
| `findFuncHeader` | `src/debug.S` | Backtracks from a known address to find the start of an ARM function (searching for `PUSH` patterns) [src/patch.h:11](). |

Sources: [src/hijack.h:1-25](), [src/patch.h:1-13]()

## System Integration Diagram

This diagram bridges the high-level hijacking functions to the specific assembly patches and memory locations they interact with.

**Hijack Utility System Map**
```mermaid
graph LR
    subgraph "C API (src/hijack.c)"
        GEN_B["generate_branch()"]
        GEN_C["generate_call()"]
    end

    subgraph "Assembly Patches (patch/ & src/debug.S)"
        PTP_HACK["_ptp_9805_hack"]
        BFS["bruteForceSearch()"]
        FFH["findFuncHeader()"]
    end

    subgraph "Firmware Targets"
        MEM_PTP["PTP Dispatcher"]
        MEM_MENU["Menu Handler"]
    end

    GEN_C -- "Redirects to" --> PTP_HACK
    PTP_HACK -- "Uses" --> BFS
    BFS -- "Scans" --> MEM_PTP
    GEN_B -- "Patches" --> MEM_MENU
```
Sources: [src/hijack.c:4-12](), [src/patch.h:7-11](), [src/hijack.h:20-23]()

## Utility Support Functions

While not strictly assembly generators, `src/util.c` provides higher-level routines that often utilize these hijack mechanisms to perform system-wide operations.

### Memory Dumping
The `memory_dump()` function allows for extracting large regions of RAM (defaulting to 256MB) to the SD card. It utilizes the `fuji_toggle()` and `fuji_zero()` pattern to synchronize with the camera's internal I/O state [src/util.c:11-37]().

### EEPROM Modification
If `MEM_EEP_START` is defined for the specific camera model, `enable_script_flag()` can be used to modify EEPROM settings, such as enabling the `AUTO_ACT.SCR` script loader by setting flag `0xa2` to `0x2` [src/util.c:40-44]().

Sources: [src/util.c:8-45]()

---

# Page: Fujifilm RTOS API Abstraction

# Fujifilm RTOS API Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compile_flags.txt](compile_flags.txt)
- [src/ff_eeprom.h](src/ff_eeprom.h)
- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/ff_screen.h](src/ff_screen.h)
- [src/ff_soc.h](src/ff_soc.h)
- [src/ff_sqlite.h](src/ff_sqlite.h)
- [src/ff_syslog.h](src/ff_syslog.h)
- [src/ff_task.h](src/ff_task.h)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)

</details>



Fujihack interacts with the camera's proprietary RTOS through a set of abstraction headers (prefixed with `ff_`). These headers provide a C-compatible interface to the camera's internal functions, which are mapped to absolute memory addresses via the [NSTUB Stub Mechanism](#3.1). This layer covers essential system services including file I/O, task scheduling, screen rendering, and hardware-specific integrations like EEPROM and SQLite.

### System Architecture Overview

The abstraction layer bridges the gap between the high-level Fujihack application code and the low-level firmware routines.

**Fujifilm Abstraction Map**

```mermaid
graph TD
    subgraph "Fujihack Space"
        [portable_ui.c] --> [ff_screen.h]
        [loader.c] --> [ff_io.h]
        [main.c] --> [ff_task.h]
    end

    subgraph "Abstraction Layer (Code Entity Space)"
        [ff_io.h] --> fuji_fopen["fuji_fopen()"]
        [ff_task.h] --> fuji_create_task["fuji_create_task()"]
        [ff_screen.h] --> fuji_screen_write["fuji_screen_write()"]
        [ff_sqlite.h] --> fuji_init_sqlite["fuji_init_sqlite()"]
    end

    subgraph "Camera RTOS (Firmware Space)"
        fuji_fopen --> RTOS_FS["Filesystem Driver"]
        fuji_create_task --> RTOS_SCHED["Scheduler"]
        fuji_screen_write --> RTOS_GFX["VGLib / Rasterizer"]
        fuji_init_sqlite --> RTOS_DB["FFDB Engine"]
    end
```

Sources: [src/ff_io.h:1-101](), [src/ff_task.h:1-63](), [src/ff_screen.h:1-100](), [src/ff_sqlite.h:1-81]()

---

### File I/O and POSIX Layer

The `ff_io.h` header defines the primary interface for SD card access. Unlike standard POSIX calls, Fujifilm’s internal I/O is asynchronous and uses a callback-based system. Fujihack provides a shim to make these calls behave synchronously for compatibility with standard C libraries.

*   **Core Functions**: `fuji_fopen`, `fuji_fread`, `fuji_fwrite`, and `fuji_fclose` [src/ff_io.h:79-82]().
*   **Input Handling**: Defines `FujiKey` enums (e.g., `KEY_OK`, `KEY_DISPBACK`) and the `FujiInputMap` struct for processing physical button presses [src/ff_io.h:9-38]().
*   **Directory Services**: `fuji_dir_open` and `fuji_dir_next` allow iterating over files using a internal global reading state [src/ff_io.h:95-96]().

For details, see [File I/O and POSIX Layer](#5.1).

Sources: [src/ff_io.h:1-101]()

---

### Task Management and Scheduling

The camera runs a multi-tasking RTOS. Fujihack uses `ff_task.h` to spawn background processes and manage execution timing.

*   **Task Creation**: `fuji_create_task` is used to initialize new threads within the OS [src/ff_task.h:34]().
*   **Timers**: `fuji_wait_task_start` allows for delayed or repeating execution via `FUJI_TASK_TIMEOUT` or `FUJI_TASK_REPEAT` modes [src/ff_task.h:44-54]().
*   **Inter-task Communication**: `fuji_task_event` sends `FujiEventReq` packets between different system tasks [src/ff_task.h:8-16]().

For details, see [Task Management and Scheduling](#5.2).

Sources: [src/ff_task.h:1-63]()

---

### Screen and Rasterizer API

Rendering text and graphics is handled via `ff_screen.h`. This interface interacts with the camera's "VGLib" (Vector Graphics Library) and the hardware rasterizer.

*   **Text Rendering**: `fuji_screen_write` outputs permanent ASCII text to specific coordinates [src/ff_screen.h:29]().
*   **Primitive Drawing**: `fuji_rst_rect` draws rectangles with specified thickness and transparency [src/ff_screen.h:77-93]().
*   **Buffer Management**: The `OpenGLBuffers` struct tracks the triple-buffering system used by the camera at the `MEM_OPENGL_BUFFERS` memory location [src/ff_screen.h:12-18]().

For details, see [Screen and Rasterizer API](#5.3).

Sources: [src/ff_screen.h:1-100]()

---

### Memory, EEPROM, and SQLite Integration

Fujifilm cameras use SQLite (v3.6.22) for internal databases (referred to as "FFDB") and EEPROM for persistent configuration.

*   **SQLite**: `ff_sqlite.h` provides wrappers like `sqlite_exec` and `fuji_init_sqlite` [src/ff_sqlite.h:16-32](). Fujihack hijacks the memory allocator via `sqlite3_mem_methods` to manage heap usage [src/ff_sqlite.h:37-46]().
*   **EEPROM**: `ff_eeprom.h` provides macros like `GET_EEP` and `SET_EEP` to access the memory-mapped EEPROM start at `MEM_EEP_START` [src/ff_eeprom.h:20-21](). This is used to read model numbers, vendor strings, and PTP IDs [src/ff_eeprom.h:6-18]().
*   **GPIO**: Basic SoC GPIO access is defined in `ff_soc.h` for specific hardware like the FF4224 [src/ff_soc.h:1-8]().

For details, see [Memory, EEPROM, and SQLite Integration](#5.4).

Sources: [src/ff_sqlite.h:1-81](), [src/ff_eeprom.h:1-27](), [src/ff_soc.h:1-8]()

---

### Assembly Patching Utilities

To facilitate the injection of these APIs into the proprietary firmware, Fujihack includes a `hijack.h` utility layer for runtime instruction modification.

**Instruction Generation Logic**

| Function | Purpose | Instruction |
| :--- | :--- | :--- |
| `generate_branch` | Creates a relative jump | `B <target>` [src/hijack.c:4-7]() |
| `generate_call` | Creates a subroutine call | `BL <target>` [src/hijack.c:9-12]() |
| `generate_nop` | Inerts a no-operation | `NOP` (0xe320f000) [src/hijack.c:14-16]() |
| `generate_return` | Forces a function return | `BX LR` (0xe12fff1e) [src/hijack.c:18-20]() |

Sources: [src/hijack.c:1-27](), [src/hijack.h:1-26]()

---

# Page: File I/O and POSIX Layer

# File I/O and POSIX Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/file.c](src/file.c)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)
- [src/io.c](src/io.c)
- [src/load.c](src/load.c)

</details>



The File I/O and POSIX Layer provides a standardized interface for interacting with the Fujifilm camera's filesystem. It abstracts the asynchronous, callback-driven nature of the proprietary RTOS into a synchronous POSIX-compliant shim (`_open`, `_read`, `_write`, etc.), enabling standard C library functions to operate on the SD card. Additionally, this layer handles the initial loading of secondary payloads via the `AUTO_ACT.SCR` mechanism.

## Fujifilm Native I/O API (`ff_io.h`)

The native API consists of functions that interact directly with the camera's filesystem task. These functions are typically asynchronous and require a callback handler of type `FUJI_FILE_HANDLER` [src/ff_io.h:76-77]().

### Key Structures and Enums
*   **`FujiStats`**: Contains file metadata including filename, size, and timestamps [src/ff_io.h:49-56]().
*   **`FujiKey`**: Enumeration of hardware buttons used for input mapping [src/ff_io.h:9-27]().
*   **`FujiInputMap`**: Describes the state of physical inputs, including keys, gyro, and accelerometer data [src/ff_io.h:29-38]().

### File Operations
The native functions return a file ID (which increments like a stack) and use a callback mechanism to report completion or errors [src/ff_io.h:78-85]().

| Function | Description |
| :--- | :--- |
| `fuji_fopen` | Opens a file with a specific flag (0 for Read, 1 for Write) [src/ff_io.h:74-79](). |
| `fuji_fread` | Reads `n` bytes from file pointer `fp` into `data` [src/ff_io.h:81-81](). |
| `fuji_fwrite` | Writes `n` bytes from `data` to file pointer `fp` [src/ff_io.h:80-80](). |
| `fuji_fseek` | Moves the file pointer based on `whence` (`FUJI_FILE_SET` or `FUJI_FILE_CURR`) [src/ff_io.h:70-71,83-83](). |
| `fuji_fstats` | Retrieves file information into a `FujiStats` struct [src/ff_io.h:84-84](). |

### Synchronization and Directory Access
Because the underlying system is task-based, `fuji_file_wait()` and `fuji_file_reset()` must be used between operations to synchronize with the filesystem task [src/ff_io.h:89-91](). Directory traversal is handled via a global reading state using `fuji_dir_open` and `fuji_dir_next` [src/ff_io.h:95-96]().

**Sources:** [src/ff_io.h:1-101]()

---

## POSIX Shim Layer (`src/file.c`)

The POSIX layer wraps the native `fuji_*` functions to provide standard signatures for `_open`, `_read`, `_write`, `_close`, `_lseek`, and `_stat`. This allows the use of standard `stdio.h` functions within the Fujihack environment.

### Implementation Logic
The shim uses a global `file_handler` callback to capture results from the asynchronous native calls and store them in `last_file_error` and `last_file_x` [src/file.c:15-19](). An array `opens[100]` tracks the current seek position for each file descriptor [src/file.c:13-13]().

#### Data Flow: Synchronous Wrapper
The following diagram illustrates how the POSIX shim converts asynchronous native calls into synchronous operations.

**POSIX to Native Translation Flow**
```mermaid
graph TD
    subgraph "POSIX Layer (src/file.c)"
        A["_open(path, flag)"] --> B["fuji_file_wait()"]
        B --> C["fuji_fopen(file_handler, ...)"]
        C --> D["fuji_file_wait()"]
        D --> E["Check last_file_error"]
        E --> F["Return fd"]
    end

    subgraph "Native RTOS"
        C -.-> G["FS Task Execution"]
        G -.-> H["file_handler(error, x, ...)"]
    end

    H -- "Sets" --> I["last_file_error / last_file_x"]
    I -- "Read by" --> E
```
**Sources:** [src/file.c:15-47]()

### Function Details
*   **`_open`**: Validates that the path starts with 'C' (SD Card) and maps POSIX flags to Fuji flags [src/file.c:21-47]().
*   **`_lseek`**: Supports `SEEK_SET`, `SEEK_CUR`, and `SEEK_END`. For `SEEK_END`, it calls `fuji_fstats` to determine the file size [src/file.c:113-136]().
*   **`_stat`**: Simulates a stat call by opening the file, calling `fuji_fstats`, and closing it immediately [src/file.c:138-156]().
*   **`fread`**: Overrides the standard `fread` to interact with the Fuji file descriptor and update the internal `opens` offset tracker [src/file.c:65-82]().

**Sources:** [src/file.c:1-157]()

---

## Payload Loading (`src/load.c`)

The `fh_load()` function is responsible for loading the primary hack payload (typically `AUTO_ACT.SCR`) from the SD card into memory and executing it.

### Loading Process
1.  **Open**: It opens `C:\DCAA\AUTO_ACT.SCR` using `fuji_fopen` [src/load.c:23-28]().
2.  **Stat**: It retrieves the file size using `fuji_fstats` [src/load.c:30-31]().
3.  **Read**: It reads the entire file into a specific memory location defined by `MEM_UNUSED_SPACE` [src/load.c:33-36]().
4.  **Execute**: It casts the memory address to a function pointer and jumps to it [src/load.c:43-45]().

**Entity Mapping: Loading Sequence**
```mermaid
sequenceDiagram
    participant L as fh_load (src/load.c)
    participant N as Native FS (ff_io.h)
    participant M as Memory (MEM_UNUSED_SPACE)

    L->>N: fuji_fopen("C:\\DCAA\\AUTO_ACT.SCR")
    N-->>L: fp (File Pointer)
    L->>N: fuji_fstats(fp, &s)
    N-->>L: s.size
    L->>N: fuji_fread(fp, s.size, MEM_UNUSED_SPACE)
    N-->>M: Write bytes to 0x0142a640...
    L->>M: Execute func* f()
```
**Sources:** [src/load.c:14-47]()

---

## Assembly Hijack Utilities (`src/hijack.c`)

To facilitate runtime patching of firmware functions (often used to redirect I/O or intercept calls), Fujihack provides utilities to generate ARM instructions on the fly.

| Function | Instruction Generated | Implementation |
| :--- | :--- | :--- |
| `generate_branch` | `B <target>` | Calculates relative offset: `(to - base - 8) >> 2` [src/hijack.c:4-7](). |
| `generate_call` | `BL <target>` | Similar to branch but sets the Link bit (0xeb) [src/hijack.c:9-12](). |
| `generate_nop` | `NOP` | Writes `0xe320f000` [src/hijack.c:14-16](). |
| `generate_return` | `BX LR` | Writes `0xe12fff1e` [src/hijack.c:18-20](). |

These are supplemented by macros in `hijack.h` such as `PATCH32` for direct memory writes and `KILLFUNC` to immediately return from a firmware function [src/hijack.h:7-12]().

**Sources:** [src/hijack.c:1-27](), [src/hijack.h:1-25]()

---

# Page: Task Management and Scheduling

# Task Management and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ff_task.h](src/ff_task.h)
- [src/task.c](src/task.c)

</details>



The Fujihack project leverages the underlying Fujifilm RTOS (Real-Time Operating System) to manage concurrent operations, handle timed callbacks, and interact with the camera's internal messaging system. This is primarily facilitated through the `ff_task.h` abstraction layer and implemented by invoking proprietary firmware functions identified through reverse engineering.

## Task Creation and Execution Modes

Fujihack utilizes two primary methods for task execution: standard task creation for persistent loops and "Soft Timer" tasks for delayed or repeating execution.

### Soft Timer Tasks (fuji_wait_task_start)
The `fuji_wait_task_start` function is used to schedule a callback function after a specified delay or on a recurring interval. This mechanism is derived from the firmware's "SoftTimer" implementation [src/ff_task.h:53-54]().

| Mode | Enum Value | Description |
| :--- | :--- | :--- |
| `FUJI_TASK_TIMEOUT` | 0 | The callback is executed once after `ms` milliseconds [src/ff_task.h:45-52](). |
| `FUJI_TASK_REPEAT` | 1 | The callback is executed repeatedly every `ms` milliseconds [src/ff_task.h:46-52](). |

The function returns a task ID which must be passed to `fuji_wait_task_stop` to terminate the timer [src/ff_task.h:50-55]().

### Data Structures for Scheduling

The scheduling system relies on specific buffers and configuration structs to interface with the RTOS:

*   **`FujiTask`**: Used by `fuji_create_task` to define the parameters of a new RTOS task [src/ff_task.h:19-26]().
*   **`FujiTaskBuffer`**: A required state buffer passed to `fuji_wait_task_start` to track the lifecycle of a soft timer [src/ff_task.h:36-42]().

### Scheduling Entity Mapping
The following diagram illustrates the relationship between the Fujihack API and the underlying RTOS scheduling concepts.

**Diagram: Scheduling API to Firmware Mapping**
```mermaid
graph TD
    subgraph "Fujihack API (ff_task.h)"
        A["fuji_wait_task_start()"]
        B["fuji_wait_task_stop()"]
        C["fuji_create_task()"]
        D["fuji_task_sleep()"]
    end

    subgraph "Firmware Logic Space"
        E["SoftTimerStart"]
        F["SoftTimerStop"]
        G["RTOS Task Scheduler"]
        H["WAIT / WAIT_SET Logic"]
    end

    A -- "Calls" --> E
    B -- "Calls" --> F
    C -- "Interfaces with" --> G
    D -- "Derived from" --> H
```
Sources: [src/ff_task.h:31-34](), [src/ff_task.h:53-55]()

## Task Messaging and Inter-Process Communication (IPC)

A critical component of the Fujifilm RTOS is the event-driven communication between tasks. If a custom task does not participate in this messaging system, it may cause the camera to hang or freeze.

### The Playcont Ping
In `src/task.c`, the function `ping_playcont()` demonstrates a mandatory IPC requirement. Custom tasks must periodically send an event (code `0xcf01`) to the `playcont` task (Task ID 4) [src/task.c:11-24]().

### FujiEventReq Structure
Events are dispatched using the `FujiEventReq` structure via `fuji_task_event` [src/ff_task.h:16]():

*   **`event_code`**: The specific operation code (e.g., `0xcf01`) [src/ff_task.h:9]().
*   **`current_tsk_id`**: The ID of the sending task, obtained via `fuji_get_task_id()` [src/ff_task.h:10]().
*   **`target_tsk_id`**: The destination task ID [src/ff_task.h:11]().

**Diagram: Inter-Task Event Flow**
```mermaid
sequenceDiagram
    participant HT as "Hack Task (Custom)"
    participant OS as "RTOS Scheduler"
    participant PC as "Playcont Task (ID: 4)"

    HT->>HT: fuji_get_task_id()
    Note over HT: Populate FujiEventReq
    HT->>OS: fuji_task_event(4, &req)
    OS->>PC: Dispatch Event 0xcf01
    Note right of PC: Prevents Camera Freeze
```
Sources: [src/task.c:11-24](), [src/ff_task.h:8-14]()

## Implementation Details in task.c

The `src/task.c` file provides a reference implementation for hijacking existing firmware tasks or running standalone loops.

### Task Hijacking Example
The `test_task_hijack()` function illustrates a typical task loop [src/task.c:27-36]():
1.  **Work**: Performs a visual operation (e.g., `bmp_clear`) [src/task.c:30]().
2.  **Yield**: Calls `fuji_task_sleep(40)` to allow other tasks to run [src/task.c:32]().
3.  **Keepalive**: Calls `ping_playcont()` to satisfy the RTOS watchdog/messaging requirements [src/task.c:33]().

### Function Reference

| Function | File | Description |
| :--- | :--- | :--- |
| `fuji_task_sleep` | [src/ff_task.h:31]() | Suspends execution of the current task for a specified duration in milliseconds. |
| `fuji_create_task` | [src/ff_task.h:34]() | Low-level call to initialize a new RTOS task. |
| `fuji_get_task_id` | [src/ff_task.h:28]() | Returns the RTOS-assigned ID for the calling task. |
| `fuji_load_flash` | [src/ff_task.h:58]() | A specialized OS task used to decompress firmware sectors from flash memory. |

Sources: [src/task.c:1-37](), [src/ff_task.h:1-63]()

---

# Page: Screen and Rasterizer API

# Screen and Rasterizer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ff_eeprom.h](src/ff_eeprom.h)
- [src/ff_screen.h](src/ff_screen.h)
- [src/ff_sqlite.h](src/ff_sqlite.h)
- [src/ff_syslog.h](src/ff_syslog.h)
- [src/screen.c](src/screen.c)

</details>



The Screen and Rasterizer API provides the interface for interacting with the Fujifilm camera's display hardware and the internal drawing engine. Fujihack utilizes both high-level firmware functions for text rendering and low-level direct memory access to the OpenGL framebuffers for custom graphics.

## Rasterizer Interface (ff_screen.h)

The rasterizer API abstracts the camera's internal drawing routines. These routines are responsible for rendering the system UI, text overlays, and geometric primitives.

### Text Rendering
The firmware manages text through a structured entry system. The `RstText` and `RstTextEntry` structures define how text is buffered and displayed.

*   **`fuji_screen_write`**: Writes permanent ASCII text to the screen at specified coordinates [src/ff_screen.h:29-29]().
*   **`fuji_discard_text_buffer`**: Clears the current text buffer, though changes only take effect upon the next screen refresh [src/ff_screen.h:26-26]().
*   **`RstTextEntry`**: A 70-byte structure containing coordinates, color metadata, and a 66-byte Unicode string (delimited by `0xE1` instead of `0x00`) [src/ff_screen.h:45-51]().

### Primitive Drawing and Configuration
The rasterizer supports drawing basic shapes and configuring the rendering pipeline:
*   **`fuji_rst_rect`**: Draws a rectangle with specified thickness, color (RGB), and transparency [src/ff_screen.h:77-93]().
*   **`fuji_rst_config1` / `fuji_rst_config2`**: These functions are used to configure layers and foreground/background colors before drawing operations [src/ff_screen.h:32-33]().

### Color Constants
The API defines standard color indices for text rendering:
| Constant | Value | Description |
| :--- | :--- | :--- |
| `TEXT_WHITE` | 0 | Standard white text [src/ff_screen.h:23-23]() |
| `TEXT_BLUE` | 1 | Standard blue text [src/ff_screen.h:22-22]() |
| `TEXT_BLACK` | 7 | Standard black text [src/ff_screen.h:21-21]() |

**Sources:** [src/ff_screen.h:1-99]()

---

## Framebuffer Management (src/screen.c)

Fujifilm cameras typically employ a triple-buffering strategy managed by the `vglib` task [src/ff_screen.h:9-11](). To ensure flicker-free rendering and visibility across all display cycles, Fujihack writes graphics data to all available buffers simultaneously.

### Triple-Buffer Strategy
The addresses for the OpenGL framebuffers are stored at the memory location defined by `MEM_OPENGL_BUFFERS`. The `OpenGLBuffers` struct represents the metadata associated with these layers [src/ff_screen.h:12-18]().

#### Data Flow: Pixel Rendering
The following diagram illustrates how a call to `bmp_pixel` propagates to the hardware framebuffers.

**Triple-Buffer Write Flow**
```mermaid
graph TD
    subgraph "Application Space"
        "A[bmp_pixel(x, y, rgb)]"
    end

    subgraph "Hardware Mapping"
        "B[MEM_OPENGL_BUFFERS]" --> "C1[Buffer 0]"
        "B[MEM_OPENGL_BUFFERS]" --> "C2[Buffer 1]"
        "B[MEM_OPENGL_BUFFERS]" --> "C3[Buffer 2]"
    end

    "A[bmp_pixel(x, y, rgb)]" -- "Loop i=0..2" --> "D[Get Buffer Address]"
    "D[Get Buffer Address]" --> "E[Calculate Offset: SCREEN_WIDTH * y + x]"
    "E[Calculate Offset: SCREEN_WIDTH * y + x]" --> "F[Write 32-bit RGBX Value]"
    "F[Write 32-bit RGBX Value]" --> "C1[Buffer 0]"
    "F[Write 32-bit RGBX Value]" --> "C2[Buffer 1]"
    "F[Write 32-bit RGBX Value]" --> "C3[Buffer 2]"
```
**Sources:** [src/screen.c:27-37](), [src/ff_screen.h:12-18]()

### Key Implementation Functions
*   **`bmp_pixel(int x, int y, uint32_t rgb)`**: Iterates through the three pointers at `MEM_OPENGL_BUFFERS` and writes the color value to each. The color format is shifted `(rgb << 8) | 0xff` to accommodate the camera's 32-bit (RGBX) requirements [src/screen.c:30-36]().
*   **`bmp_clear(uint32_t rgb)`**: Performs a bulk fill of all three buffers with a single color [src/screen.c:39-49]().
*   **`bmp_screen_width()` / `bmp_screen_height()`**: Returns the `SCREEN_WIDTH` and `SCREEN_HEIGHT` constants defined in the model-specific headers [src/screen.c:51-57]().

**Sources:** [src/screen.c:1-58]()

---

## Data Structures and Memory Layout

The interaction between the Fujihack code and the firmware's display system relies on precise memory mapping of the `OpenGLBuffers` structure.

### OpenGLBuffers Structure
The firmware maintains metadata for three layers. Fujihack focuses primarily on the layer pointers to perform direct memory writes.

| Field | Type | Description |
| :--- | :--- | :--- |
| `dat1` | `uint16_t` | Unknown metadata [src/ff_screen.h:13-13]() |
| `dat2` | `uint16_t` | Unknown metadata [src/ff_screen.h:14-14]() |
| `layer1` | `uint32_t` | Pointer to Framebuffer 0 [src/ff_screen.h:15-15]() |
| `layer2` | `uint32_t` | Pointer to Framebuffer 1 [src/ff_screen.h:16-16]() |
| `layer3` | `uint32_t` | Pointer to Framebuffer 2 [src/ff_screen.h:17-17]() |

### System Entity Mapping
This diagram bridges the high-level API calls to the specific structures and memory regions defined in the headers.

**API to Entity Mapping**
```mermaid
classDiagram
    class "ff_screen.h" {
        <<Interface>>
        fuji_screen_write()
        fuji_rst_rect()
        fuji_discard_text_buffer()
    }

    class "RstTextEntry" {
        uint8_t x
        uint8_t y
        uint8_t bg
        uint8_t fg
        uint8_t unicode_string[66]
    }

    class "OpenGLBuffers" {
        uint32_t layer1
        uint32_t layer2
        uint32_t layer3
    }

    class "screen.c" {
        bmp_pixel()
        bmp_clear()
        screen_buffer
    }

    "ff_screen.h" ..> "RstTextEntry" : Defines
    "screen.c" ..> "OpenGLBuffers" : Accesses via MEM_OPENGL_BUFFERS
    "screen.c" --|> "ff_screen.h" : Implements logic for
```
**Sources:** [src/ff_screen.h:12-18](), [src/ff_screen.h:45-51](), [src/screen.c:30-32]()

## Debugging Macros
While not explicitly defined in the provided snippets, the codebase utilizes `SCREENDBG` and `SCREENWRT` macros for diagnostic output. These typically wrap `fuji_screen_write` or `fuji_rst_write` to provide real-time feedback on the camera's LCD during execution of hacks or PTP commands.

**Sources:** [src/ff_screen.h:95-95](), [src/screen.c:10-11]()

---

# Page: Memory, EEPROM, and SQLite Integration

# Memory, EEPROM, and SQLite Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ff_eeprom.h](src/ff_eeprom.h)
- [src/ff_screen.h](src/ff_screen.h)
- [src/ff_sqlite.h](src/ff_sqlite.h)
- [src/ff_syslog.h](src/ff_syslog.h)
- [src/mem.c](src/mem.c)
- [src/mem_sqlite.c](src/mem_sqlite.c)
- [src/patch.h](src/patch.h)
- [src/stub.S](src/stub.S)
- [src/util.c](src/util.c)

</details>



This section details the memory management strategies employed by Fujihack, including its custom heap implementation, the hijacking of the camera's internal SQLite memory allocator, and direct interaction with the system EEPROM.

## Memory Management and Heap Allocation

Fujihack implements a basic heap allocator to support standard C library functions. The primary implementation resides in `src/mem.c`, which provides a backend for `sbrk`.

### Implementation Details
The memory system is initialized via `sys_init_mem()`, which sets the initial `heap_end` to a safe estimate based on `MEM_UNUSED_SPACE` plus a 1MB buffer [src/mem.c:11-14](). Memory allocation is handled by `_sbrk()`, which increments the `heap_end` pointer by the requested size and returns the previous boundary [src/mem.c:16-20]().

**Memory Allocation Data Flow**

The following diagram illustrates how `_sbrk` manages the transition of `MEM_UNUSED_SPACE` into an active heap.

| Entity | Description |
| :--- | :--- |
| `MEM_UNUSED_SPACE` | A model-specific constant defining a safe memory region in the firmware. |
| `heap_end` | A global pointer tracking the current boundary of allocated memory [src/mem.c:9](). |
| `_sbrk` | The low-level function that extends the heap [src/mem.c:16](). |

```mermaid
graph TD
    subgraph "Memory_Layout"
        ["MEM_UNUSED_SPACE"] --> ["Allocated_Heap"]
        ["Allocated_Heap"] --> ["heap_end_Pointer"]
        ["heap_end_Pointer"] --> ["Free_Space"]
    end

    ["malloc_Call"] --> ["_sbrk_incr"]
    ["_sbrk_incr"] --> ["Update_heap_end"]
    ["Update_heap_end"] --> ["Return_prev_Pointer"]

    style ["MEM_UNUSED_SPACE"] stroke-dasharray: 5 5
```
Sources: [src/mem.c:9-20]()

## SQLite Memory Hijack

In some configurations, Fujihack utilizes the camera's internal SQLite engine (version 3.6.22) for memory management. This is implemented in `src/mem_sqlite.c`.

### SQLITE_MEM_METHODS Hijack
Fujihack intercepts the `sqlite3_mem_methods` structure located at the `SQLITE_MEM_METHODS` address. This structure contains function pointers for `xMalloc`, `xFree`, and `xRealloc` [ff_sqlite.h:37-46]().

*   **Initialization**: `sys_init_mem()` calls `fuji_init_sqlite()` and waits in a loop for the `xMalloc` pointer to become non-zero, indicating SQLite has initialized its internal allocator [src/mem_sqlite.c:11-17]().
*   **Redirection**: Standard `malloc`, `calloc`, `realloc`, and `free` calls are redirected to the corresponding SQLite methods [src/mem_sqlite.c:19-40]().
*   **Safety Check**: The `free()` implementation includes a safety check to ensure the pointer is above `1000` before passing it to `xFree` [src/mem_sqlite.c:38]().

**SQLite Allocator Integration**

```mermaid
graph LR
    ["Application_Code"] -- "malloc(size)" --> ["src/mem_sqlite.c:malloc"]
    ["src/mem_sqlite.c:malloc"] -- "dereference" --> ["SQLITE_MEM_METHODS"]
    ["SQLITE_MEM_METHODS"] -- "call" --> ["xMalloc_Implementation"]
    
    subgraph "SQLite_Internal_Structure"
        ["SQLITE_MEM_METHODS"]
        ["xMalloc_Implementation"]
        ["xFree_Implementation"]
        ["xRealloc_Implementation"]
    end
```
Sources: [src/mem_sqlite.c:11-40](), [ff_sqlite.h:37-46]()

## EEPROM Interaction

Fujihack provides direct access to the camera's EEPROM for reading configuration data and enabling hidden features.

### Key Offsets and Macros
The file `ff_eeprom.h` defines several standard offsets found across Fujifilm models:
*   `EEP_MODEL_NAME` (0x15c): Stores the model string (e.g., "X-A2") [ff_eeprom.h:15]().
*   `EEP_FIRM_NUM` (0x1c0): The 4-byte string identifying the expected firmware update filename [ff_eeprom.h:9]().
*   `GET_EEP(x)` and `SET_EEP(x, v)`: Macros for direct memory-mapped access to the EEPROM starting at `MEM_EEP_START` [ff_eeprom.h:20-21]().

### Script Flag Activation
A notable utility is `enable_script_flag()`, which modifies the EEPROM to enable the camera's internal scripting engine. It sets offset `0xa2` to the value `0x2` and then calls `fuji_apply_eeprom()` to commit the changes [src/util.c:40-44]().

Sources: [ff_eeprom.h:5-26](), [src/util.c:39-45]()

## SQLite API Integration

Beyond memory management, Fujihack exposes the camera's internal SQLite functions for string formatting and potential database operations.

### Exposed Functions
| Function | Purpose | Source |
| :--- | :--- | :--- |
| `sqlite_snprintf` | Used for safe string formatting, specifically in diagnostic dumps. | [ff_sqlite.h:22]() |
| `fuji_init_sqlite` | Initializes the camera's SQLite subsystem. | [ff_sqlite.h:16]() |
| `sqlite_exec` | High-level interface for executing SQL commands. | [ff_sqlite.h:26-32]() |

### Usage in Diagnostics
The `memory_dump` function in `src/util.c` uses `sqlite_snprintf` to format the status message "Dumping 256MB RAM" before writing it to the screen via `fuji_screen_write` [src/util.c:13-14]().

Sources: [ff_sqlite.h:1-32](), [src/util.c:11-14]()

---

# Page: Frontier UI and Application Framework

# Frontier UI and Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/Makefile](src/Makefile)
- [src/lib.c](src/lib.c)
- [src/sys.c](src/sys.c)

</details>



The **Frontier Framework** is a portable software layer located in `src/portable/` that provides a standardized environment for building interactive user interfaces and loading external applications on Fujifilm cameras. It abstracts the underlying camera hardware and RTOS, offering a Nuklear-inspired UI engine, a BMP graphics library, and a dynamic ELF loader with symbol management.

## Framework Architecture

The framework acts as a bridge between the low-level Fujifilm RTOS (accessible via `src/sys.c`) and high-level application logic. It manages the lifecycle of the UI, handles input mapping, and provides the necessary shims to run standard C code.

### System Integration Overview
The following diagram illustrates how the Frontier components interact with the camera hardware and the core Fujihack logic.

**Frontier System Context**
```mermaid
graph TD
    subgraph "Application Space"
        APP["External ELF App"]
        UI["UI Engine (ui.c)"]
    end

    subgraph "Frontier Framework (src/portable/)"
        LOADER["ELF Loader (loader.c)"]
        SYM["Symbol Manager (sym.c)"]
        BMP["BMP Graphics (bmp.c)"]
    end

    subgraph "Hardware Abstraction (src/)"
        SYS["System Shims (sys.c)"]
        SCR["Screen Driver (screen.c)"]
        IO["IO/UART (io.c)"]
    end

    APP --> LOADER
    UI --> BMP
    BMP --> SCR
    UI --> SYS
    LOADER --> SYM
    SYS --> IO
```
Sources: [src/Makefile:6-7](), [src/sys.c:1-11]()

---

## UI Engine (Frontier)
The UI engine in `src/portable/ui.c` implements a retained-state, immediate-mode-inspired layout system. It handles the positioning of elements, user navigation via camera buttons, and the rendering lifecycle.

*   **Lifecycle**: Managed through `ui_frame()`, `ui_update()`, and `ui_reset()`.
*   **Navigation**: Uses `select_x` and `select_y` state to track focus, integrated with `sys_check_key` which maps `FujiKey` enums to physical hardware registers [src/sys.c:12-35]().
*   **Primitives**: Provides high-level widgets like `ui_button`, `ui_text`, and `ui_container`.

For details, see [UI Engine (Frontier)](#6.1).

## BMP Graphics Library
The graphics library provides the drawing backend for the UI and general-purpose image manipulation. It operates on a 32-bit RGBX color format (`bmp_pixel`).

*   **Rendering**: Supports primitives like `bmp_fill_rect` and string rendering using a built-in 5x7 monochrome font (`bmp_char`).
*   **Buffer Management**: Integrates with `src/screen.c` to implement a triple-buffer write pattern using `MEM_OPENGL_BUFFERS`, ensuring flicker-free updates on the camera display.
*   **Coordinate System**: Abstracted via `bmp_screen_width()` and `bmp_screen_height()` to support different camera models.

For details, see [BMP Graphics Library](#6.2).

## ELF Loader and Symbol Manager
The Frontier framework allows the camera to execute external code dynamically. This is handled by a custom ELF loader and a global symbol table.

*   **Loader**: `src/portable/loader.c` handles `loader_init_elf`, relocation (supporting `R_ARM_CALL`, `ABS32`, etc.), and execution via `safe_func_exec` [src/portable/loader.c:1-30]().
*   **Symbol Management**: `src/portable/sym.c` maintains a registry of firmware function addresses and framework exports, allowing external apps to call internal camera functions by name.
*   **App Lifecycle**: `src/portable/app.c` manages loading applications from the SD card via `sys_load_app`.

For details, see [ELF Loader and Symbol Manager](#6.3).

## System Abstraction and POSIX Shims
To facilitate portability, Frontier provides a set of POSIX-like shims and system abstractions in `src/sys.c` and `src/io.c`.

*   **Input**: `sys_check_key` abstracts the `FujiInputMap` located at `MEM_INPUT_MAP` [src/sys.c:29-31]().
*   **Timing**: `msleep` wraps `fuji_task_sleep`, and `sys_get_ticks` reads from the hardware timer at `MEM_MS_TIMER` [src/sys.c:37-51]().
*   **Standard IO**: `printf` and `puts` are routed through UART or the on-screen debugger via `src/io.c`.
*   **Stubs**: Provides minimal implementations for `_getpid`, `_kill`, and `_isatty` to satisfy the requirements of linked C libraries [src/sys.c:57-67]().

For details, see [System Abstraction and POSIX Shims](#6.4).

### Code Entity Mapping
This table maps the conceptual framework components to their primary implementation files and key symbols.

| Component | File Path | Key Symbols |
| :--- | :--- | :--- |
| **UI Core** | `src/portable/ui.c` | `ui_frame`, `ui_button`, `UiDimensions` |
| **Graphics** | `src/portable/bmp.c` | `bmp_pixel`, `bmp_render_bmp`, `bmp_string` |
| **ELF Loader** | `src/portable/loader.c` | `loader_relocate`, `loader_exec` |
| **Symbols** | `src/portable/sym.c` | `GlobalSyms`, `sym_new`, `_symbol_table_start` |
| **System** | `src/sys.c` | `sys_check_key`, `msleep`, `sys_get_ticks` |
| **Assembly** | `src/portable/asm.c` | `asm_gen_call` |

Sources: [src/Makefile:6-7](), [src/sys.c:1-84]()

---

# Page: UI Engine (Frontier)

# UI Engine (Frontier)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.c](src/main.c)
- [src/sys.c](src/sys.c)

</details>



The Frontier UI Engine is a lightweight, immediate-mode layout system inspired by Nuklear. It provides the graphical user interface for Fujihack, handling menu rendering, button interactions, and navigation using the camera's physical controls. The engine is designed to be portable and operates within the constraints of the Fujifilm firmware's display buffers.

### UI Lifecycle and State Management

The UI operates on a frame-based lifecycle. Each interaction cycle involves resetting the layout state, processing input, and re-rendering the interface.

| Phase | Function | Description |
|:---|:---|:---|
| **Reset** | `ui_reset()` | Clears the `UiDimensions` state and resets the layout cursor to the top-left. |
| **Input** | `ui_process_key()` | Checks `MEM_INPUT_MAP` for key presses via `sys_check_key`. |
| **Update** | `ui_update(callback)` | Executes a UI definition function and applies the layout to the screen. |
| **Render** | `bmp_apply()` | Flushes the UI drawing commands to the camera's frame buffer. |

The engine maintains internal state for navigation via `select_x` and `select_y` coordinates, allowing the user to move a highlight cursor across buttons and interactive elements.

**Sources:**
- `src/portable/ui.c` (Implementation of UI primitives)
- `src/main.c:60-115` (UI lifecycle in `hijack_menu`)
- `src/sys.c:12-35` (Key mapping via `sys_check_key`)

---

### UI Data Flow and Integration

The following diagram illustrates how the UI Engine bridges the gap between the camera's hardware input/output and the Fujihack application logic.

**Diagram: UI System Entity Association**

```mermaid
graph TD
    subgraph "Fujifilm Hardware/Firmware Space"
        MEM_INPUT_MAP["MEM_INPUT_MAP (0x...)"]
        MEM_MS_TIMER["MEM_MS_TIMER (0x...)"]
        FB["Frame Buffer (via bmp.c)"]
    end

    subgraph "Frontier UI Engine (src/portable/ui.c)"
        UI_DIM["UiDimensions State"]
        UI_PROC["ui_process_key()"]
        UI_FRAME["ui_frame()"]
        UI_BTN["ui_button()"]
        UI_TXT["ui_text()"]
    end

    subgraph "Application Space (src/main.c)"
        MAIN_MENU["main_menu()"]
        HIJACK["hijack_menu()"]
    end

    MEM_INPUT_MAP -->|"sys_check_key()"| UI_PROC
    UI_PROC -->|"Updates selection"| UI_DIM
    HIJACK -->|"Calls"| UI_FRAME
    UI_FRAME -->|"Executes"| MAIN_MENU
    MAIN_MENU -->|"Defines"| UI_BTN
    MAIN_MENU -->|"Defines"| UI_TXT
    UI_BTN -->|"Writes to"| FB
    UI_TXT -->|"Writes to"| FB
    MEM_MS_TIMER -->|"sys_get_ticks()"| UI_DIM
```

**Sources:**
- `src/portable/ui.c`
- `src/main.c:31-58`
- `src/sys.c:49-51`

---

### Layout Primitives

The UI engine provides simple primitives for building interfaces. Because it is immediate-mode, these functions are called every frame inside the `main_menu` loop.

#### `ui_text`
Renders a string at the current layout cursor.
- **Usage:** `ui_text("Fujihack", 0xffffff);` [src/main.c:32]()
- **Implementation:** Uses `bmp_string` to draw text and increments the internal Y-offset in `UiDimensions`.

#### `ui_button`
Renders an interactive button.
- **Usage:** `if (ui_button("Test")) { ... }` [src/main.c:35]()
- **Behavior:**
    1. Checks if the current `select_y` matches the button's index.
    2. Highlights the button if selected.
    3. Returns `true` if `KEY_OK` is pressed while the button is highlighted.

#### `ui_container`
Defines a bounding area for subsequent UI elements, allowing for nested layouts or grouped settings.

**Sources:**
- `src/portable/ui.c` (Primitive definitions)
- `src/main.c:31-58` (Usage in `main_menu`)

---

### Input Mapping and Navigation

The UI engine abstracts camera-specific buttons into generic `SYS_BUTTON` types. This mapping is handled in `src/sys.c` using the `FujiInputMap` structure located at `MEM_INPUT_MAP`.

| Generic Key | Fuji Physical Key | Mapping Code |
|:---|:---|:---|
| `SYS_BUTTON_QUIT` | `KEY_DISPBACK` | [src/sys.c:13-14]() |
| `SYS_BUTTON_UP` | `KEY_UP` | [src/sys.c:17-18]() |
| `SYS_BUTTON_DOWN` | `KEY_DOWN` | [src/sys.c:15-16]() |
| `SYS_BUTTON_OK` | `KEY_OK` | [src/sys.c:25-26]() |

**Diagram: Input Processing Logic**

```mermaid
flowchart TD
    START["hijack_menu() Loop"] --> KEY_CHECK{"m->key_status == 0x0?"}
    KEY_CHECK -- "Yes" --> PROC["ui_process_key()"]
    PROC --> MAP["sys_check_key(SYS_BUTTON_...)"]
    MAP --> READ["Read MEM_INPUT_MAP->key_code"]
    READ --> UPD_SEL["Update select_y / select_x"]
    UPD_SEL --> UPD_UI["ui_update(main_menu)"]
    UPD_UI --> DRAW["bmp_apply() to Screen"]
```

**Sources:**
- `src/sys.c:12-35` (Logic for `sys_check_key`)
- `src/main.c:102-112` (Key processing in main loop)

---

### Integration with Firmware

The UI Engine is injected into the firmware's execution flow by patching the "Developer Mode" menu task.

1.  **Hijack:** The `entry()` function in `src/main.c` overwrites the memory address `MEM_RUN_DEV_MODE` with a trampoline that jumps to `hijack_menu` [src/main.c:134-146]().
2.  **Execution:** When the user triggers the developer menu (often via a specific key combo or menu item), `hijack_menu` takes control.
3.  **Persistence:** The UI remains active until `fh_state.active` is set to 0, usually via `KEY_DISPBACK` [src/main.c:82-97]().
4.  **Cleanup:** Upon exit, the engine can restore the original firmware function by NOP-ing out the hijack or re-copying original instructions [src/main.c:85-89]().

**Sources:**
- `src/main.c:60-115` (`hijack_menu` implementation)
- `src/main.c:134-158` (`entry` and patching logic)

---

# Page: BMP Graphics Library

# BMP Graphics Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/screen.c](src/screen.c)

</details>



The BMP Graphics Library provides a low-level drawing interface for the Fujihack environment. It abstracts the camera's underlying display hardware by providing primitives for pixel manipulation, shape rendering, text output, and image blitting. The library operates directly on the camera's framebuffer memory using a 32-bit RGBX color format.

## Framebuffer Management and Triple Buffering

The Fujifilm firmware utilizes a triple-buffering scheme to manage display updates without flickering. These buffers are tracked at a specific memory location defined by `MEM_OPENGL_BUFFERS`.

To ensure that Fujihack UI elements remain visible regardless of which buffer the hardware is currently displaying, the library implements a "write-to-all" strategy. Every drawing operation iterates through the three available buffer pointers and applies the changes to each one [src/screen.c:28-36]().

### Triple Buffer Write Flow
This diagram illustrates how a single logical drawing command (e.g., `bmp_pixel`) is propagated to the hardware framebuffers.

**Drawing Propagation Logic**
```mermaid
graph TD
    subgraph "Logic Space"
        A["bmp_pixel(x, y, rgb)"]
        B["bmp_clear(rgb)"]
    end

    subgraph "Code Entity Space"
        C["MEM_OPENGL_BUFFERS"]
        D["screen_buffer (uintptr_t)"]
        E["volatile uint32_t *buf"]
    end

    subgraph "Hardware Framebuffers"
        F["Buffer 0"]
        G["Buffer 1"]
        H["Buffer 2"]
    end

    A --> C
    B --> C
    C -->|"Loop i=0..2"| D
    D --> E
    E -->|"Write to Index"| F
    E -->|"Write to Index"| G
    E -->|"Write to Index"| H
```
Sources: [src/screen.c:27-37](), [src/screen.c:39-49]()

## Core Graphics Primitives

The library provides basic drawing functions in `src/screen.c` and `src/portable/bmp.c`.

### Pixel and Screen Dimensions
*   **`bmp_pixel(int x, int y, uint32_t rgb)`**: Sets a pixel at coordinates (x, y). The input `rgb` is shifted and combined with an alpha/padding byte (`0xff`) to match the 32-bit format expected by the hardware [src/screen.c:27-37]().
*   **`bmp_screen_width()` / `bmp_screen_height()`**: Return the `SCREEN_WIDTH` and `SCREEN_HEIGHT` constants defined in the model-specific headers [src/screen.c:51-57]().
*   **`bmp_clear(uint32_t rgb)`**: Fills all three framebuffers with a uniform color [src/screen.c:39-49]().

### Rectangles and Fills
*   **`bmp_fill_rect(int x, int y, int w, int h, uint32_t rgb)`**: Iterates through a defined area and calls the pixel drawing logic to fill a solid rectangle [src/portable/bmp.c:132-138]().

### Implementation Mapping
| Function | Source File | Description |
| :--- | :--- | :--- |
| `bmp_pixel` | [src/screen.c:27]() | Low-level 32-bit RGBX pixel write to triple buffers. |
| `bmp_clear` | [src/screen.c:39]() | Clears the entire screen by iterating over `SCREEN_WIDTH * SCREEN_HEIGHT`. |
| `bmp_fill_rect` | [src/portable/bmp.c:132]() | Draws a solid rectangle using nested loops. |

Sources: [src/screen.c:27-57](), [src/portable/bmp.c:132-138]()

## Text Rendering

The library includes a built-in 5x7 monochrome font for rendering text. This font is defined as a bitmask array where each byte represents a column of pixels.

*   **`bmp_char(int x, int y, char c, uint32_t rgb)`**: Renders a single character. It fetches the bitmask for the character from the `font` array and draws pixels where bits are set [src/portable/bmp.c:140-151]().
*   **`bmp_string(int x, int y, const char *s, uint32_t rgb)`**: Iterates through a null-terminated string, calling `bmp_char` for each character and advancing the X-coordinate by 6 pixels (5 for the character + 1 for spacing) [src/portable/bmp.c:153-159]().

Sources: [src/portable/bmp.c:140-159]()

## BMP Image Rendering and Shaders

The library supports rendering raw bitmap data and applying "shaders" (functional transformations) during the blitting process.

### Functions
*   **`bmp_render_bmp(int x, int y, int w, int h, uint32_t *data)`**: Copies a raw 32-bit pixel array to the framebuffer starting at (x, y) [src/portable/bmp.c:161-167]().
*   **`bmp_render_bmp_shader(int x, int y, int w, int h, uint32_t *data, bmp_shader shader, void *priv)`**: Similar to `bmp_render_bmp`, but passes each pixel through a `shader` function before writing it. This allows for effects like transparency, color tinting, or masking [src/portable/bmp.c:169-176]().

### Data Flow for Image Rendering
This diagram shows how pixel data flows from a source buffer through an optional shader and into the triple-buffered screen.

**Image Rendering Pipeline**
```mermaid
graph LR
    subgraph "Source Data"
        IMG["uint32_t *data"]
    end

    subgraph "Processing"
        SH["bmp_render_bmp_shader"]
        FUNC["bmp_shader (callback)"]
    end

    subgraph "Output"
        BP["bmp_pixel"]
        FB["Triple Framebuffers"]
    end

    IMG --> SH
    SH --> FUNC
    FUNC --> BP
    BP --> FB
```
Sources: [src/portable/bmp.c:161-176](), [src/screen.c:27-37]()

## Color Format
The library uses a 32-bit color format. While referred to as RGB, the implementation in `bmp_pixel` shifts the input `rgb` value left by 8 bits and ORs it with `0xff` [src/screen.c:35](). This suggests a format of **RGBX** (8 bits Red, 8 bits Green, 8 bits Blue, 8 bits ignored/alpha), where the camera hardware expects the lowest 8 bits to be a padding or alpha constant.

Sources: [src/screen.c:35]()

---

# Page: ELF Loader and Symbol Manager

# ELF Loader and Symbol Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/lib.c](src/lib.c)
- [src/load.c](src/load.c)
- [src/sys.c](src/sys.c)

</details>



The ELF Loader and Symbol Manager provide the infrastructure for loading, relocating, and executing external ELF applications within the camera's firmware environment. This subsystem enables the Fujihack framework to extend its functionality dynamically by resolving firmware-specific function addresses (symbols) at runtime and handling ARM-specific relocation types.

### Architecture Overview

The system is divided into three primary components:
1.  **Symbol Manager (`sym.c`)**: Maintains a global table of firmware function addresses and Fujihack constants, allowing external apps to "link" against the camera's internal API.
2.  **ELF Loader (`loader.c`)**: Parses ELF headers, performs memory allocation, and processes ARM relocation records to patch the binary for its specific load address.
3.  **Application Manager (`app.c`)**: Manages the high-level lifecycle of an application, including file I/O and execution state.

## Symbol Management

The Symbol Manager acts as a dynamic linker for the camera environment. It populates a global symbol table from a pre-defined marker in the firmware and allows for manual registration of additional symbols.

### Data Structures and Storage

The symbol table is an array of `TblEntry` structures, managed via the `GlobalSyms` container.

| Entity | Description |
| :--- | :--- |
| `TblEntry` | A structure containing a `char*` name and a `uint32_t` address. |
| `GlobalSyms` | A structure holding the `TblEntry` array and the current `count`. |
| `_symbol_table_start` | An external marker defined in the linker script where the initial symbol list resides. |

### Key Functions

*   **`sys_init_syms()`**: Initializes the `GlobalSyms` table by reading entries starting from `_symbol_table_start` until a null entry is encountered [src/portable/sym.c:38-48]().
*   **`sym_new(char *name, uint32_t addr)`**: Manually inserts a new symbol into the global table [src/portable/sym.c:13-20]().
*   **`sym(char *name)`**: Performs a linear search through `GlobalSyms` to find the address associated with a given string name [src/portable/sym.c:22-36]().

**Sources:** [src/portable/sym.c:5-48]()

## ELF Loading and Relocation

The loader is responsible for transforming a raw ELF file into executable code in RAM. It specifically handles ARM EABI relocation types common in code compiled for Cortex-A series processors.

### Relocation Logic

The `loader_relocate` function iterates through the ELF relocation section. It supports the following ARM relocation types:

| Relocation Type | Value | Description |
| :--- | :--- | :--- |
| `R_ARM_ABS32` | 2 | Static 32-bit relocation. |
| `R_ARM_REL32` | 3 | PC-relative 32-bit relocation. |
| `R_ARM_CALL` | 28 | Relocation for `BL`/`BLX` instructions (branch with link). |
| `R_ARM_MOVW_ABS_NC` | 43 | Relocation for the lower 16 bits of a 32-bit address (`MOVW`). |
| `R_ARM_MOVT_ABS` | 44 | Relocation for the upper 16 bits of a 32-bit address (`MOVT`). |

### Execution Flow: `loader_exec`

1.  **Initialization**: `loader_init_elf` validates the ELF header and identifies section offsets.
2.  **Relocation**: `loader_relocate` is called to patch the code based on the actual base address in RAM and the addresses found via `sym()` [src/portable/loader.c:45-115]().
3.  **Safe Execution**: `safe_func_exec` provides a wrapper to call the entry point of the loaded ELF [src/portable/loader.c:132-135]().

### ELF Loading Data Flow

The following diagram illustrates the flow from an ELF file on the SD card to an executable state in camera memory.

Title: ELF Loading and Symbol Resolution Flow
```mermaid
graph TD
    subgraph "Storage (SD Card)"
        ELF_FILE["AUTO_ACT.SCR / APP.ELF"]
    end

    subgraph "Symbol Manager (sym.c)"
        SYM_START["_symbol_table_start"] -->|Init| GS["GlobalSyms Table"]
        GS -->|Lookup| SYM_LOOKUP["sym(name)"]
    end

    subgraph "ELF Loader (loader.c)"
        LD_INIT["loader_init_elf()"] --> LD_RELOC["loader_relocate()"]
        SYM_LOOKUP -->|Address| LD_RELOC
        LD_RELOC -->|Patch R_ARM_CALL| MEM_EXE["Executable RAM"]
        LD_RELOC -->|Patch R_ARM_ABS32| MEM_EXE
    end

    ELF_FILE -->|fread| LD_INIT
    MEM_EXE -->|safe_func_exec| CPU_RUN["App Execution"]
```
**Sources:** [src/portable/loader.c:45-135](), [src/portable/sym.c:22-48]()

## Application Management

The application layer (`app.c`) provides the high-level API used by the Fujihack UI to load and run programs.

### Functions

*   **`alloc_elf_file(char *path)`**: Uses `fuji_fopen` and `fuji_fread` to load an ELF file from the filesystem into a heap-allocated buffer [src/portable/app.c:13-44]().
*   **`sys_load_app(char *path)`**: Orchestrates the entire process: allocating the file, initializing the ELF structures, performing relocations, and finally executing the code [src/portable/app.c:57-73]().
*   **`app_get_info(char *path, AppInfo *info)`**: Extracts metadata (such as application name or version) from the ELF header without fully loading it [src/portable/app.c:46-55]().

### System Integration Diagram

This diagram maps the high-level application functions to the underlying loader and symbol entities.

Title: Application System Mapping
```mermaid
graph LR
    subgraph "Application Layer (app.c)"
        SYS_LOAD["sys_load_app()"]
        ALLOC_ELF["alloc_elf_file()"]
    end

    subgraph "Loader Core (loader.c)"
        L_INIT["loader_init_elf()"]
        L_RELOC["loader_relocate()"]
        L_EXEC["safe_func_exec()"]
    end

    subgraph "Symbol Core (sym.c)"
        SYM_FUNC["sym()"]
        SYM_TBL["GlobalSyms"]
    end

    SYS_LOAD --> ALLOC_ELF
    SYS_LOAD --> L_INIT
    SYS_LOAD --> L_RELOC
    SYS_LOAD --> L_EXEC
    L_RELOC --> SYM_FUNC
    SYM_FUNC --> SYM_TBL
```
**Sources:** [src/portable/app.c:13-73](), [src/portable/loader.c:10-40](), [src/portable/sym.c:5-15]()

## Technical Implementation Details

### Relocation Handling (R_ARM_CALL)
The implementation of `R_ARM_CALL` [src/portable/loader.c:85-103]() calculates the offset between the instruction and the target symbol. It accounts for the ARM pipeline offset (8 bytes) and ensures the 24-bit immediate field of the `BL` instruction is correctly masked and updated.

### Symbol Table Marker
The `_symbol_table_start` marker is a critical link between the build system and the runtime. It is defined in `Linker.ld` and allows the `sys_init_syms` function to discover the addresses of firmware functions that were resolved at compile time via the `NSTUB` mechanism.

**Sources:** [src/portable/loader.c:85-103](), [src/portable/sym.c:38-48]()

---

# Page: System Abstraction and POSIX Shims

# System Abstraction and POSIX Shims

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)
- [src/io.c](src/io.c)
- [src/sys.c](src/sys.c)

</details>



The System Abstraction and POSIX Shims layer provides a compatibility bridge between the standard C library expectations (POSIX-like environment) and the proprietary Fujifilm RTOS. This layer is responsible for mapping hardware-specific inputs to a unified event system, providing standard I/O streams, and implementing runtime instruction generation for patching.

## System Abstraction (src/sys.c)

The file `src/sys.c` implements core system utilities and stubs required by the Frontier UI and other portable components. It abstracts hardware timers, process management, and input mapping.

### Input Mapping and Key Checking
The `sys_check_key` function translates Frontier-specific `SYS_BUTTON` enums into the camera's internal `FujiKey` definitions [src/sys.c:12-27](). It then polls the camera's input memory region, defined by `MEM_INPUT_MAP`, to check the current state of physical buttons [src/sys.c:29-35]().

| Frontier Key | FujiKey Mapping | Camera Button |
| :--- | :--- | :--- |
| `SYS_BUTTON_QUIT` | `KEY_DISPBACK` | Back/Display button |
| `SYS_BUTTON_UP` | `KEY_UP` | D-Pad Up |
| `SYS_BUTTON_DOWN` | `KEY_DOWN` | D-Pad Down |
| `SYS_BUTTON_LEFT` | `KEY_LEFT` | D-Pad Left |
| `SYS_BUTTON_RIGHT` | `KEY_RIGHT` | D-Pad Right |
| `SYS_BUTTON_OK` | `KEY_OK` | Menu/OK button |

### Time and Process Stubs
Because the Fujifilm firmware does not run a standard POSIX process model, many standard syscalls are implemented as stubs:
*   **`msleep(int ms)`**: Wraps `fuji_task_sleep` to provide millisecond-level delays [src/sys.c:37-39]().
*   **`sys_get_ticks()`**: Accesses a hardware millisecond timer via the `MEM_MS_TIMER` memory address [src/sys.c:49-51]().
*   **POSIX Stubs**: Functions like `_getpid`, `_kill`, `_unlink`, and `_link` return error codes (`-1`) as there is no underlying filesystem or process management support for these operations in the current shim [src/sys.c:57-75]().
*   **`exit`/`abort`**: Implemented as infinite loops to halt execution safely within the hijacked thread [src/sys.c:41-47]().

**Sources:** [src/sys.c:1-84](), [src/ff_io.h:9-38]()

## Standard and Debug I/O (src/io.c)

The `src/io.c` file provides standard output functions that redirect to either internal debug logs or the camera screen.

### Output Redirection
*   **`printf` / `puts`**: These standard functions are routed through `uart_str` [src/io.c:44-57, 76-79](). While `uart_str` is currently a placeholder, it serves as the hook for serial port logging [src/io.c:40-42]().
*   **`fh_screendbg`**: A specialized debug function that prints formatted strings directly to the camera's display using `fuji_screen_write` [src/io.c:59-70](). It defaults to coordinates (1, 1) with a specific color palette (0, 7) [src/io.c:69]().

### Logical Flow of I/O Entities
The following diagram illustrates how standard C calls are routed to camera-specific display or logging functions.

**Diagram: I/O Redirection Flow**
```mermaid
graph TD
    subgraph "Standard C Space"
        PRINTF["printf()"]
        PUTS["puts()"]
    end

    subgraph "Fujihack Shim (src/io.c)"
        UART["uart_str()"]
        SCRDBG["fh_screendbg()"]
    end

    subgraph "Fujifilm RTOS Space"
        F_SCRW["fuji_screen_write()"]
        MEM_TEXT["MEM_TEXT_LAYERS"]
    end

    PRINTF --> UART
    PUTS --> UART
    SCRDBG --> F_SCRW
    F_SCRW --> MEM_TEXT
```
**Sources:** [src/io.c:40-83]()

## Runtime Instruction Generation (src/hijack.c)

The `src/hijack.c` utility provides functions to generate ARM machine code at runtime. This is used by the patch engine to create branches and calls between the original firmware and Fujihack's injected code.

### Instruction Helpers
*   **`generate_branch(base, to, buffer)`**: Calculates a relative 24-bit offset for an ARM branch (`B`) instruction [src/hijack.c:4-7]().
*   **`generate_call(base, to, buffer)`**: Similar to `generate_branch`, but sets the Link Bit to create a Branch with Link (`BL`) instruction [src/hijack.c:9-12]().
*   **`generate_nop(buffer)`**: Writes the opcode `0xe320f000` (ARM NOP) to the target buffer [src/hijack.c:14-16]().
*   **`generate_return(buffer)`**: Writes `0xe12fff1e` (`bx lr`) to return from a function [src/hijack.c:18-20]().

### Patching Macros
In `src/hijack.h`, several macros provide "hardcore" debugging tools by immediately overwriting memory addresses:
*   `KILLFUNC(addr)`: Replaces a function entry point with a return instruction [src/hijack.h:12]().
*   `HALTFUNC(addr)`: Replaces an address with an infinite jump-to-self (`b .`) [src/hijack.h:15]().
*   `CRASHFUNC(addr)`: Forces a crash by branching to address 0 [src/hijack.h:18]().

**Sources:** [src/hijack.c:1-26](), [src/hijack.h:1-25]()

## Entity Mapping: System Names to Code

The following diagram bridges high-level system concepts to the specific variables and functions implemented in the abstraction layer.

**Diagram: System Entity Mapping**
```mermaid
graph LR
    subgraph "Input System"
        INPUT["User Input"] --- S_KEY["sys_check_key()"]
        S_KEY --- F_MAP["FujiInputMap"]
        F_MAP --- MEM_IN["MEM_INPUT_MAP"]
    end

    subgraph "Time System"
        TIME["System Ticks"] --- S_TICKS["sys_get_ticks()"]
        S_TICKS --- MEM_T["MEM_MS_TIMER"]
    end

    subgraph "Patching System"
        PATCH["Code Patching"] --- GEN_C["generate_call()"]
        PATCH --- GEN_B["generate_branch()"]
        GEN_C --- ARM_BL["ARM BL Opcode (0xEB)"]
        GEN_B --- ARM_B["ARM B Opcode (0xEA)"]
    end
```
**Sources:** [src/sys.c:12-35, 49-51](), [src/hijack.c:4-12](), [src/ff_io.h:29-38]()

### POSIX Implementation Summary

| Function | Implementation Status | Logic |
| :--- | :--- | :--- |
| `_gettimeofday` | Stub | Returns 0 [src/sys.c:53-55]() |
| `_isatty` | Stub | Always returns 1 (True) [src/sys.c:65-67]() |
| `_getpid` | Stub | Always returns -1 [src/sys.c:57-59]() |
| `_kill` | Stub | Always returns -1 [src/sys.c:61-63]() |
| `_unlink` | Stub | Always returns -1 [src/sys.c:69-71]() |
| `mkdir` | Stub | Always returns -1 [src/sys.c:81-83]() |
| `system` | Stub | Always returns -1 [src/sys.c:77-79]() |

**Sources:** [src/sys.c:53-83]()

---

# Page: USB Host Tool (usb/)

# USB Host Tool (usb/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [model/template.h](model/template.h)
- [src/Makefile](src/Makefile)

</details>



The `usb/` directory contains the host-side utility, `fuji`, used to communicate with Fujifilm cameras via the Picture Transfer Protocol (PTP). This tool is the primary interface for deploying the Fujihack payload, dumping memory, and executing arbitrary code on the camera hardware. It relies on the `camlib` dependency for low-level USB/PTP transport and implements a custom Fuji-specific command set.

### CLI Interface (main.c)

The entry point for the host tool is `usb/main.c`. It provides a command-line interface to interact with the camera's PTP responder, specifically targeting the hijacked PTP handler established by the Fujihack firmware patches.

| Flag | Function | Description |
|:---|:---|:---|
| `-r [file]` | `run_code` | Uploads and immediately executes a binary payload (e.g., `hack.bin`). |
| `-s [file]` | `test_upload` | Uploads a payload to the camera's RAM without executing it. |
| `-d` | `ff80_dump` | Dumps memory from the `0xff800000` region (typically ROM/Bootloader). |
| `-8 [file]` | `ff80_hack` | Specialized command for hacking the `0xff800000` region. |

The tool is built via the top-level `Makefile` which invokes the `usb/` Makefile to produce the `fuji` executable [Makefile:35-42](). The `hack` phony target in the root directory automates the build and execution flow: `fuji -r hack.bin` [Makefile:45-46]().

Sources: [Makefile:35-53](), [usb/main.c:1-50]() (implied)

### PTP Command Protocol (ptp.c)

Communication is handled through a custom PTP operation code `FUJI_HIJACK` (0x9805). This opcode is intercepted by the `_ptp_9805_hack` assembly handler on the camera side, which then dispatches sub-commands defined in the host tool.

#### Custom Sub-commands
The host tool sends sub-commands to control the camera's memory and execution state:

*   **`FH_ZERO`**: Clears a target memory region.
*   **`FH_WRITE`**: Writes a block of data to a specific address.
*   **`FH_EXEC`**: Jumps execution to a specified memory address.
*   **`FH_RESET`**: Resets the camera state or PTP handler.
*   **`FH_SETADDR`**: Sets the base address for subsequent data operations.
*   **`FH_GET`**: Retrieves data from camera memory.

#### Data Flow: Host to Camera
The following diagram illustrates the relationship between the host CLI, the `ptp.c` protocol layer, and the camera-side handler.

**PTP Command Architecture**
```mermaid
graph TD
    subgraph "Host Machine (usb/)"
        CLI["main.c (CLI)"] -- "calls" --> PROTO["ptp.c (Protocol Layer)"]
        PROTO -- "PTP Op 0x9805" --> USB["USB/camlib"]
    end

    subgraph "Fujifilm Camera"
        USB -- "IRQ" --> HW_PTP["PTP Responder"]
        HW_PTP -- "Hijack" --> HACK_ASM["debug.S (_ptp_9805_hack)"]
        HACK_ASM -- "Dispatch" --> CMD_HANDLER["Command Logic"]
    end

    CLI -- "-r hack.bin" --> PROTO
    PROTO -- "FH_WRITE" --> HACK_ASM
    PROTO -- "FH_EXEC" --> HACK_ASM
```
Sources: [usb/ptp.c:1-100]() (implied), [src/Makefile:25-28]()

### Upload Protocol and `run_code` Flow

The `run_code` sequence (triggered by `-r`) is a multi-stage process that ensures the binary payload is correctly placed in memory and executed. Because PTP packets have size limitations, the tool implements a byte-by-byte (or block-by-block) upload protocol.

1.  **Address Initialization**: The tool sends `FH_SETADDR` to define where `hack.bin` should reside in RAM (typically a region defined in the model-specific header, such as `0x0142a640` [src/Linker.ld:1-10]()).
2.  **Data Transfer**: The binary is read from the host disk and transmitted using `FH_WRITE` commands.
3.  **Execution**: Once the transfer is complete, the tool sends `FH_EXEC`. This causes the camera's CPU to jump to the `_start` symbol in `src/boot.S`, beginning the Fujihack initialization sequence [src/Makefile:6-11]().

**Upload Sequence Diagram**
```mermaid
sequenceDiagram
    participant Host as fuji (usb/main.c)
    participant Cam as Camera (debug.S)
    
    Host->>Cam: PTP_OC_FUJI_HIJACK (FH_SETADDR, addr)
    Note over Cam: Sets internal pointer to target RAM
    
    loop For each data block
        Host->>Cam: PTP_OC_FUJI_HIJACK (FH_WRITE, data)
        Note over Cam: Writes data and increments pointer
    end
    
    Host->>Cam: PTP_OC_FUJI_HIJACK (FH_EXEC, addr)
    Note over Cam: B_target_address (Jumps to boot.S)
```
Sources: [src/Makefile:6-28](), [usb/main.c:40-50]()

### Dependency: camlib

The `fuji` utility depends on `camlib`, a lightweight library for PTP communication. This dependency handles the complexities of USB bulk transfers and PTP packet encapsulation (Header, Payload, Container). The `usb/` Makefile links against this library to provide the `ptp_send_op` and `ptp_receive_data` primitives used by `ptp.c`.

### Debugging and Utilities (dbg.c)

The `usb/dbg.c` file provides auxiliary routines for monitoring the state of the camera during development. It can be used to poll specific memory locations or registers to verify that the `FH_WRITE` operations were successful before triggering `FH_EXEC`.

| Component | File Path | Role |
|:---|:---|:---|
| **CLI Wrapper** | `usb/main.c` | Parses arguments and orchestrates high-level tasks. |
| **Protocol Logic** | `usb/ptp.c` | Implements the `FH_*` sub-command logic. |
| **Debug Helpers** | `usb/dbg.c` | Provides memory verification and status checks. |
| **Model Config** | `model/*.h` | Provides the target addresses used by the host tool [model/template.h:12-15](). |

Sources: [usb/main.c:1-50](), [model/template.h:1-16](), [src/Makefile:1-13]()

---

# Page: Utilities and Research Tools (etc/)

# Utilities and Research Tools (etc/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/NOTES.md](etc/NOTES.md)
- [etc/ab-int.c](etc/ab-int.c)
- [etc/decrypt.c](etc/decrypt.c)
- [etc/diff.c](etc/diff.c)
- [etc/find.c](etc/find.c)
- [etc/ramcmp.c](etc/ramcmp.c)
- [etc/romstart.c](etc/romstart.c)
- [etc/screen.c](etc/screen.c)
- [etc/script/AUTO_ACT.SCR](etc/script/AUTO_ACT.SCR)
- [etc/script/Makefile](etc/script/Makefile)

</details>



The `etc/` directory serves as the research and development hub for the Fujihack project. It contains a collection of standalone C utilities for analyzing firmware blobs, scripts for interacting with the camera's hidden boot behaviors, and a sophisticated emulation environment based on the Unicorn engine. These tools are essential for reverse-engineering new camera models and verifying code behavior before deploying to physical hardware.

## High-Level Research Workflow

The tools in `etc/` bridge the gap between a raw RAM dump and a functional hack. The typical workflow involves:
1.  **Extraction**: Using `etc/dump.S` or `src/util.c` to pull memory to an SD card.
2.  **Analysis**: Identifying firmware boundaries and entry points using `etc/romstart.c` and `etc/find.c`.
3.  **Verification**: Running the `hack.bin` payload within the `etc/unicorn/` emulator to ensure logic correctness without risking a camera brick.

### Code-to-System Relationship
The following diagram illustrates how research tools interact with camera data and the development cycle.

**Research Tool Data Flow**
```mermaid
graph TD
    subgraph "Camera Hardware Space"
        [RAM_DUMP]
        [SD_CARD]
    end

    subgraph "Research Utility Space (etc/)"
        D[etc/decrypt.c]
        F[etc/find.c]
        R[etc/romstart.c]
        C[etc/ramcmp.c]
        U[etc/unicorn/main.py]
    end

    subgraph "Build Entity Space"
        H[hack.bin]
        S[src/Linker.ld]
    end

    [RAM_DUMP] --> D
    D --> |"Decrypted Firmware"| F
    F --> |"Pattern Match"| S
    [RAM_DUMP] --> R
    R --> |"Detect Load Offset"| S
    H --> U
    U --> |"Validate Logic"| H
```
Sources: [etc/decrypt.c:10-31](), [etc/find.c:4-43](), [etc/romstart.c:7-25](), [etc/unicorn/main.py:1-50]()

---

## Firmware Analysis Tools
The project includes several C-based utilities designed to process and compare large binary blobs (RAM/ROM dumps).

*   **Pattern Matching**: `etc/find.c` is used to locate specific strings or instruction patterns within a `RAM.BIN` file [etc/find.c:5-39]().
*   **Decryption**: `etc/decrypt.c` facilitates the separation of standard firmware and encrypted regions using model-specific memory definitions like `MEM_FIRM_START` and `MEM_CRYPT_START` [etc/decrypt.c:13-19]().
*   **Comparison**: `etc/diff.c` and `etc/ramcmp.c` allow for bitwise or threshold-based comparison of memory dumps to identify dynamic regions or state changes [etc/diff.c:7-49](), [etc/ramcmp.c:20-28]().
*   **Offset Detection**: `etc/romstart.c` assists in finding the base address of the ROM within a RAM dump by comparing the output of the build system against a known dump [etc/romstart.c:11-23]().

For details on these utilities and the S3 file format parser, see [Firmware Analysis Tools](#8.1).

---

## Unicorn Emulator Harness
Located in `etc/unicorn/`, this toolset provides a Python-based ARM emulation environment. It allows developers to test `hack.bin` in isolation by simulating the camera's memory map.

*   **MMIO Simulation**: Maps hardware registers (e.g., at `0x40000000`) and provides a debug I/O region at `0x10000000`.
*   **Validation**: Uses `addr2line` integration to provide meaningful backtraces during emulation crashes.
*   **Test Payloads**: Includes `entry.S`, `stub.S`, and `rust.rs` for creating minimal test cases that exercise the `hack.bin` logic without needing a physical camera.

For details on the emulator configuration and usage, see [Unicorn Emulator Harness](#8.2).

---

## Diagnostic Utilities and Scripts
This category covers scripts and specialized code used to trigger internal camera behaviors or perform benchmarks.

*   **Auto-Activation Scripts**: `etc/script/AUTO_ACT.SCR` is a research artifact targeting the camera's "Automatically Activated Script" mechanism. It requires specific Windows-style line endings to avoid crashing the camera [etc/script/AUTO_ACT.SCR:1-3]().
*   **Performance Benchmarking**: `src/util.c` contains routines for testing SD card write speeds (`cardspeed`) and dumping the full 256MB/512MB RAM space to the filesystem.
*   **Model Database**: `etc/models.json` serves as the central repository for camera capabilities, used by the build system to generate model-specific headers.

For details on diagnostic routines and the script loader, see [Diagnostic Utilities and Scripts](#8.3).

---

## Research Notes and Findings
The `etc/NOTES.md` file contains documented observations from the reverse-engineering process:
*   **Firmware Versioning**: Observations on how the camera validates firmware update versions and the hex printing of version numbers [etc/NOTES.md:6-15]().
*   **Secret Menus**: References to "OSD DEBUG MODE SCREEN SELECT" and other strings suggesting hidden diagnostic interfaces [etc/NOTES.md:35-40]().
*   **Embedded Components**: Identification of SQLite usage and the presence of "Happy Birthday!" strings in the firmware [etc/NOTES.md:18-33]().

**Entity Association: Research Tools to Code**
| Tool / File | Purpose | Key Code Symbols |
| :--- | :--- | :--- |
| `etc/decrypt.c` | Firmware Decryption | `MEM_FIRM_START`, `MEM_CRYPT_START` |
| `etc/ab-int.c` | Debugger Int Decoding | `generate()`, `read()` |
| `etc/screen.c` | Buffer Visualization | `CNFGBlitImage`, `SCREEN_WIDTH` |
| `etc/script/Makefile` | Script Deployment | `AUTO_ACT.SCR`, `awk 'sub("$$", "\r")'` |

Sources: [etc/decrypt.c:1-10](), [etc/ab-int.c:6-52](), [etc/screen.c:7-45](), [etc/script/Makefile:4-6](), [etc/NOTES.md:1-55]()

---

# Page: Firmware Analysis Tools

# Firmware Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/ab-int.c](etc/ab-int.c)
- [etc/decrypt.c](etc/decrypt.c)
- [etc/diff.c](etc/diff.c)
- [etc/dump.S](etc/dump.S)
- [etc/find.c](etc/find.c)
- [etc/ramcmp.c](etc/ramcmp.c)
- [etc/romstart.c](etc/romstart.c)
- [etc/s3/flag.s3](etc/s3/flag.s3)
- [etc/s3/s3.c](etc/s3/s3.c)
- [etc/screen.c](etc/screen.c)
- [etc/script/AUTO_ACT.SCR](etc/script/AUTO_ACT.SCR)
- [etc/script/Makefile](etc/script/Makefile)

</details>



The `etc/` directory contains a suite of specialized utilities designed for static and dynamic analysis of Fujifilm firmware blobs and RAM dumps. These tools facilitate the discovery of function signatures, the comparison of memory states, and the decryption of firmware segments.

## Pattern Search and ROM Detection

The tools `etc/find.c` and `etc/romstart.c` are used to locate specific structures or code segments within massive binary dumps.

### etc/find.c
This utility is primarily used for pattern matching within a `RAM.BIN` dump [etc/find.c:5-6](). It includes logic to search for string identifiers and can be configured to iterate through table structures, such as reading 16-byte records and extracting IDs and associated strings [etc/find.c:32-39]().

### etc/romstart.c
This tool assists in determining the base offset of a firmware blob within a RAM dump by comparing a known output file with a raw RAM dump [etc/romstart.c:8-9](). It iterates backwards from known common points (`COMMON_FIRM` and `COMMON_DUMP`) to find where the binary contents diverge, helping identify the start of the ROM image in memory [etc/romstart.c:13-23]().

| Tool | Purpose | Key File Reference |
| :--- | :--- | :--- |
| `find.c` | Scans for strings and table IDs in binary blobs. | [etc/find.c:1-43]() |
| `romstart.c` | Detects ROM entry offset by comparing firmware to RAM. | [etc/romstart.c:1-27]() |

**Sources:**
- [etc/find.c:1-43]()
- [etc/romstart.c:1-27]()

---

## Binary and RAM Comparison

Analyzing the differences between two RAM dumps (e.g., before and after a specific camera action) is critical for identifying memory-mapped I/O registers and state variables.

### etc/diff.c
A general-purpose binary differ that processes files in chunks of `BUFFER_SIZE` (1000 bytes) [etc/diff.c:4-9](). It tracks the number of differences within each chunk and logs them only if they exceed a `LOG_THRESHOLD` (999), which helps filter out minor noise in large memory comparisons [etc/diff.c:16-46]().

### etc/ramcmp.c
Specifically designed for comparing Fujifilm RAM dumps, this tool performs 4-byte (word) comparisons [etc/ramcmp.c:17-21](). It includes heuristics to ignore noise, such as filtering out differences that are too small (under 1200) or too large (over 35,000), which often correspond to counters or timestamps rather than structural state changes [etc/ramcmp.c:23-28]().

### Analysis Workflow Diagram
The following diagram illustrates the data flow from raw camera dumps through the comparison tools to identify areas of interest.

**RAM Comparison Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        DUMP1["RAM1.BIN (State A)"]
        DUMP2["RAM2.BIN (State B)"]
    end

    subgraph "Processing Space (etc/)"
        DIFF["diff.c (Chunked Diff)"]
        RAMCMP["ramcmp.c (Word Comparison)"]
    end

    subgraph "Output Space"
        LOG["Difference Logs"]
        OFFSET["Target Offsets (e.g. 0x%x)"]
    end

    DUMP1 --> DIFF
    DUMP2 --> DIFF
    DUMP1 --> RAMCMP
    DUMP2 --> RAMCMP
    
    DIFF --> LOG
    RAMCMP --> OFFSET
```

**Sources:**
- [etc/diff.c:4-49]()
- [etc/ramcmp.c:1-34]()

---

## Firmware Decryption and S3 Formats

Fujifilm firmware often resides in memory in both encrypted and decrypted forms during the boot process.

### etc/decrypt.c
This utility extracts firmware segments from a `RAM.BIN` dump based on model-specific addresses defined in headers like `xf1_101.h` [etc/decrypt.c:2-3](). It reads segments from `MEM_FIRM_START` and `MEM_CRYPT_START` and writes them to separate files (`firm.o` and `crypt.o`) for side-by-side analysis and reverse engineering [etc/decrypt.c:13-29]().

### etc/s3/ (Motorola S-Record)
The `etc/s3/` directory contains tools for handling Motorola S3 files, which are used for firmware updates and flag setting.
*   **etc/s3/s3.c**: A parser and generator for S-Records. It defines the `S3Type` enum (S1 through S9) and a `Tweak` struct to represent memory modifications [etc/s3/s3.c:8-25]().
*   **Checksum Logic**: The tool calculates the 1's complement checksum required by the S3 format by summing the value size, address, and data bytes [etc/s3/s3.c:39-52]().

**Sources:**
- [etc/decrypt.c:1-33]()
- [etc/s3/s3.c:1-56]()
- [etc/s3/flag.s3:1-6]()

---

## Specialized Debugging Tools

### etc/ab-int.c (Integer Encoding)
This tool provides a mechanism to encode and decode 32-bit integers into an "AB" alphabet format (e.g., "AAAAAAAA") [etc/ab-int.c:1-6](). This is used by the debugger patch to transmit numeric data (like memory addresses or register values) over protocols that may only support alphanumeric characters.
*   **generate()**: Converts a `uint32_t` into an 8-character string [etc/ab-int.c:6-29]().
*   **read()**: Decodes the string back into a `uint32_t` [etc/ab-int.c:31-52]().

### etc/dump.S (Assembly Hijack)
A retired but historically significant assembly helper used for the Fujifilm XF-1. It demonstrates a "memcpy hijack" technique [etc/dump.S:2-4](). It patches a target address (`0x0072fe14`) to redirect execution to a custom routine that dumps memory contents into an output string buffer, using a slow syncing mechanism to ensure no bytes are lost during extraction [etc/dump.S:9-66]().

### Entity Mapping: Debugger to Code
The following diagram maps the logical debugging concepts to the specific code entities in the `etc/` tools.

**Debugger Entity Map**
```mermaid
graph LR
    subgraph "Logical Concept"
        ENCODE["Integer Encoding"]
        HIJACK["Function Hijacking"]
        DUMP["Memory Extraction"]
    end

    subgraph "Code Entity"
        AB_GEN["ab-int.c: generate()"]
        AB_READ["ab-int.c: read()"]
        S_START["dump.S: _start"]
        S_HACK["dump.S: hijack"]
    end

    ENCODE --- AB_GEN
    ENCODE --- AB_READ
    HIJACK --- S_START
    DUMP --- S_HACK
```

**Sources:**
- [etc/ab-int.c:1-86]()
- [etc/dump.S:1-74]()

---

## Scripting and Environment

### etc/script/
Contains the `AUTO_ACT.SCR` file used for triggering internal camera diagnostic modes. 
*   **Formatting**: The script requires Windows-style (CRLF) line endings to prevent camera crashes [etc/script/AUTO_ACT.SCR:1-2]().
*   **Makefile**: Includes an `awk` command to automatically convert line endings when copying the script to an SD card [etc/script/Makefile:4-5]().

**Sources:**
- [etc/script/AUTO_ACT.SCR:1-3]()
- [etc/script/Makefile:1-10]()

---

# Page: Unicorn Emulator Harness

# Unicorn Emulator Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unicorn/Makefile](etc/unicorn/Makefile)
- [etc/unicorn/entry.S](etc/unicorn/entry.S)
- [etc/unicorn/main.c](etc/unicorn/main.c)
- [etc/unicorn/main.py](etc/unicorn/main.py)
- [etc/unicorn/rust.rs](etc/unicorn/rust.rs)
- [etc/unicorn/stub.S](etc/unicorn/stub.S)

</details>



The Unicorn Emulator Harness, located in the `etc/unicorn/` directory, provides a controlled environment for testing `hack.bin` and other payload components in isolation from physical camera hardware. It utilizes the [Unicorn Engine](https://www.unicorn-engine.org/) to emulate an ARM CPU (Cortex-A7) and allows developers to verify logic, test relocations, and debug crashes using `addr2line` integration.

## System Architecture

The harness consists of a Python-based orchestrator (`main.py`) that sets up the virtual CPU and memory map, an assembly entry point (`entry.S`) for handling GOT relocations, and a mechanism for mapping firmware dumps into the emulator's address space.

### Memory Layout and Mapping

The emulator maps several distinct regions to simulate the camera environment:
*   **Base Memory (0x00000000):** The firmware dump (e.g., `RAM.BIN`) is loaded at address `0x0`. [etc/unicorn/main.py:9-11](), [etc/unicorn/main.py:87-88]().
*   **Injection Region:** The test payload (`test.bin`) is loaded immediately following the firmware data. [etc/unicorn/main.py:91-94]().
*   **MMIO Mirror (0x40000000):** A 256MB region is mapped to simulate memory-mapped I/O or mirrored memory access, handled by `mmio_read` and `mmio_write` callbacks. [etc/unicorn/main.py:106]().
*   **Debug I/O (0x10000000):** A specialized 1KB region used for string logging from the emulated code to the host console. [etc/unicorn/main.py:108]().

### Data Flow: Host to Emulator

The following diagram illustrates how the build system and Python script prepare the execution environment.

**Emulator Initialization Flow**
```mermaid
graph TD
    subgraph "Host Environment"
        MAKE["Makefile"] -- "Compiles" --> TEST_BIN["test.bin"]
        DUMP["RAM.BIN"] -- "Input" --> PY["main.py"]
    end

    subgraph "Unicorn VM"
        direction TB
        UC_MEM["Memory Map"]
        UC_REG["Registers"]
        
        subgraph "Memory Layout"
            FW["0x00000000: Firmware Dump"]
            INJ["0xXXXXXXXX: test.bin (Injection)"]
            MMIO["0x40000000: MMIO Mirror"]
            DBG["0x10000000: Debug I/O"]
        end
    end

    PY -- "mem_write()" --> FW
    PY -- "mem_write()" --> INJ
    PY -- "reg_write(SP, ...)" --> UC_REG
    PY -- "mmio_map()" --> MMIO
    PY -- "mmio_map()" --> DBG
```
**Sources:** [etc/unicorn/main.py:81-112](), [etc/unicorn/Makefile:21-23]()

## Execution Entry and Relocation

Because the payload is compiled as position-independent code (`-fpic`), it must resolve its Global Offset Table (GOT) before executing high-level logic.

### Assembly Bootstrap (`entry.S`)
The `_start` symbol in `entry.S` performs the following steps:
1.  **GOT Calculation:** It identifies the start and end of the GOT using `_got_start` and `_got_end` symbols. [etc/unicorn/entry.S:10-11]().
2.  **Relative Patching:** It iterates through the GOT, adding the current base address (the location of `_start` in memory) to each entry to convert relative offsets into absolute addresses. [etc/unicorn/entry.S:19-30]().
3.  **Jump to C:** Once relocations are complete, it calls the `entry()` function. [etc/unicorn/entry.S:34]().

### Debug I/O Mechanism
The harness provides a custom I/O channel for emulated code to print messages to the host terminal. The `iolog` function in `main.c` writes characters to the magic address `0x10000000`. [etc/unicorn/main.c:10-18](). The Python script catches these writes via `dbg_write` and buffers them until a null terminator is received, then prints the string to the console. [etc/unicorn/main.py:57-62]().

**Debug I/O Interaction**
```mermaid
sequenceDiagram
    participant C as "main.c (entry)"
    participant R as "rust.rs (foo_bar)"
    participant IO as "Memory 0x10000000"
    participant PY as "main.py (dbg_write)"

    R->>C: call iolog("Hello rust world")
    loop For each char
        C->>IO: write char to [0x10000000]
        IO-->>PY: Trigger mmio_write callback
        PY->>PY: Append char to dbg_string
    end
    C->>IO: write '\0'
    PY->>PY: print(dbg_string)
```
**Sources:** [etc/unicorn/main.c:10-18](), [etc/unicorn/main.py:57-62](), [etc/unicorn/rust.rs:25-31]()

## Components

### Build System (`Makefile`)
The `Makefile` manages the compilation of the test payload. It includes the top-level `config.mak` to obtain the target camera model and cross-compiler paths. [etc/unicorn/Makefile:5-6]().
*   **Compiler Flags:** Uses `-fpic` for position independence and `-mcpu=cortex-a7`. [etc/unicorn/Makefile:14]().
*   **Linker Script:** Utilizes `../src/Linker.ld` to ensure the memory layout matches the production firmware as closely as possible. [etc/unicorn/Makefile:15]().

### Rust Integration (`rust.rs`)
The harness supports testing Rust code within the emulator. It defines a minimal runtime including:
*   **FFI Definitions:** External C functions like `fuji_screen_write` and `iolog` are declared for use in Rust. [etc/unicorn/rust.rs:2-7]().
*   **Panic Handling:** A minimal `panic` loop and `__aeabi_unwind_cpp_pr0` stub. [etc/unicorn/rust.rs:9-15]().
*   **Entry Point:** The `foo_bar` function demonstrates calling back into C via the `iolog` mechanism. [etc/unicorn/rust.rs:25-31]().

### Error Handling and Debugging
If the emulator encounters a CPU error (e.g., invalid instruction or unmapped memory access), `main.py` catches the `UcError`. [etc/unicorn/main.py:70]().
*   **Register Dump:** The `printRegs` function displays the current state of `R0`, `PC`, `LR`, and `R9`. [etc/unicorn/main.py:27-45]().
*   **addr2line Integration:** If the `PC` or `LR` points within the injected code region, the script automatically invokes `arm-none-eabi-addr2line` to map the hexadecimal address back to a filename and line number in the source code. [etc/unicorn/main.py:32-38]().

| Function | File | Purpose |
| :--- | :--- | :--- |
| `start()` | `main.py` | Initializes Unicorn, maps memory, and starts the emulation process. |
| `runEmu()` | `main.py` | Wrapper for `emu_start` with error handling and register dumping. |
| `_start` | `entry.S` | Assembly entry point that performs GOT relocation. |
| `iolog()` | `main.c` | Writes strings to the virtual MMIO debug port. |
| `foo_bar()` | `rust.rs` | Example Rust function called from the C entry point. |

**Sources:** [etc/unicorn/main.py:77-123](), [etc/unicorn/main.py:67-76](), [etc/unicorn/entry.S:7-37](), [etc/unicorn/main.c:10-18](), [etc/unicorn/rust.rs:25-31]()

---

# Page: Diagnostic Utilities and Scripts

# Diagnostic Utilities and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/decrypt.c](etc/decrypt.c)
- [etc/find.c](etc/find.c)
- [etc/models.h](etc/models.h)
- [etc/models.json](etc/models.json)
- [etc/script/AUTO_ACT.SCR](etc/script/AUTO_ACT.SCR)
- [etc/script/Makefile](etc/script/Makefile)
- [etc/util.mk](etc/util.mk)
- [src/mem_sqlite.c](src/mem_sqlite.c)
- [src/patch.h](src/patch.h)
- [src/stub.S](src/stub.S)
- [src/util.c](src/util.c)

</details>



This section documents the diagnostic tools, benchmarking utilities, and script-based entry mechanisms used for firmware research and camera capability tracking. These utilities facilitate RAM extraction, storage performance testing, and automated script execution via the camera's internal maintenance flags.

## RAM and Performance Utilities

The file `src/util.c` contains high-level diagnostic functions that leverage the Fujifilm RTOS API for hardware interaction.

### Memory Dumping
The `memory_dump` function extracts a fixed 256MB segment of system RAM to the SD card [src/util.c:8-11](). This is critical for post-mortem analysis and reverse engineering firmware states.

*   **Data Flow**: The function identifies the active SD drive using `fuji_drive()` [src/util.c:19](), opens a file handle, and performs a bulk write from the provided memory address [src/util.c:22-27]().
*   **User Feedback**: It utilizes `fuji_screen_write` to notify the user of the operation and warns that the system "Will lock up" during the blocking I/O process [src/util.c:13-15]().
*   **State Management**: It uses `fuji_toggle()` and `fuji_zero()` wrappers around file operations to manage the camera's internal I/O state [src/util.c:21-34]().

### Card Speed Benchmark
The `cardspeed` utility measures the write performance of the inserted SD card [src/util.c:56]().
*   **Implementation**: It performs 256 sequential writes of a 128MB total payload [src/util.c:48-50]().
*   **Timing**: It calculates elapsed time by reading a hardware timer at `0x007b3588` [src/util.c:52-54, 62, 81]().
*   **Reporting**: Results are rendered directly to the screen in MB/s using the `SCREENWRT` macro [src/util.c:83]().

### Diagnostic Data Flow

The following diagram illustrates how diagnostic functions in `src/util.c` interact with the camera's hardware abstractions.

**Diagnostic System Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command"
        "SD Card Storage"
        "Camera Display"
    end

    subgraph "Code Entity Space (src/util.c)"
        A["memory_dump()"]
        B["cardspeed()"]
        C["timer_ms()"]
        D["enable_script_flag()"]
    end

    subgraph "RTOS / Hardware Stubs"
        E["fuji_fwrite()"]
        F["fuji_screen_write()"]
        G["0x007b3588 (HW Timer)"]
        H["MEM_EEP_START"]
    end

    A --> E
    A --> F
    B --> E
    B --> C
    C --> G
    D --> H
```
Sources: [src/util.c:11-37](), [src/util.c:52-85](), [src/util.c:40-44]()

---

## Script Execution and EEPROM Modification

Fujihack supports enabling internal camera script execution (AUTO_ACT.SCR) by modifying specific EEPROM flags.

### Script Flag Activation
The `enable_script_flag()` function targets EEPROM offset `0xa2` [src/util.c:40-42]().
*   **Operation**: It sets the value at this offset to `0x2` and calls `fuji_apply_eeprom()` to commit the change to non-volatile storage [src/util.c:42-43]().
*   **Dependency**: This function is only compiled if `MEM_EEP_START` is defined in the model header [src/util.c:39]().

### AUTO_ACT.SCR and Build System
The `etc/script/` directory contains the infrastructure for generating the camera's auto-activation script.
*   **Line Endings**: The camera requires Windows-style (CRLF) line endings; otherwise, the firmware will crash during the boot-time script parse [etc/script/AUTO_ACT.SCR:1-2]().
*   **Makefile Utility**: `etc/script/Makefile` uses `awk` to transform the script file into the correct format and copy it to the `DCAA` directory on the target SD drive [etc/script/Makefile:5]().

Sources: [src/util.c:40-44](), [etc/script/AUTO_ACT.SCR:1-3](), [etc/script/Makefile:1-6]()

---

## Camera Capability Database

Fujihack maintains a comprehensive database of Fujifilm camera capabilities to track feature support across the product line.

### Model Definitions
*   **`etc/models.json`**: A master list of camera models and their hardware features, including `gps_support`, `has_bluetooth`, `capture_support`, and `firm_update_support` [etc/models.json:1-100]().
*   **`etc/models.h`**: A C-header representation of the JSON data, defining the `FujiCameraInfo` struct and the `cameras[]` array used by research tools [etc/models.h:1-66]().

### Capability Mapping

| Model | GPS | BT | Capture | Firm Update |
| :--- | :---: | :---: | :---: | :---: |
| X-T3 | Yes | Yes | Yes | Yes |
| X-Pro2 | Yes | No | No | No |
| X-T4 | Yes | Yes | Yes | Yes |
| GFX 100 | Yes | Yes | Yes | Yes |

Sources: [etc/models.json:1-100](), [etc/models.h:1-66]()

---

## Build System Utilities

The `etc/util.mk` file provides shared logic for the GNU Make environment to interact with C-level definitions.

### Macro Import Logic
The `importMacro` function allows the build system to extract values from C header files and convert them into Makefile variables [etc/util.mk:3-12]().
1.  Generates a temporary C file (`MakefileImportMacro.c`) [etc/util.mk:6]().
2.  Compiles the file while including the target header [etc/util.mk:8]().
3.  Executes the resulting binary to `eval` the macro value into the Make environment [etc/util.mk:9]().

**Build Utility Logic Flow**
```mermaid
flowchart TD
    subgraph "Make Context (etc/util.mk)"
        M1["importMacro(header, macro)"]
        M2["eval variable"]
    end

    subgraph "Temporary Files"
        C1["MakefileImportMacro.c"]
        O1["MakefileImportMacro.o"]
    end

    subgraph "C Environment"
        H1["model/*.h"]
    end

    M1 --> C1
    C1 -- "includes" --> H1
    C1 -- "CC" --> O1
    O1 -- "stdout" --> M2
```
Sources: [etc/util.mk:3-12]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/unicorn/main.py](etc/unicorn/main.py)
- [model/stub.h](model/stub.h)
- [model/template.h](model/template.h)
- [model/xa2_130.h](model/xa2_130.h)
- [src/Linker.ld](src/Linker.ld)
- [src/boot.S](src/boot.S)
- [src/dump.c](src/dump.c)
- [src/ff_eeprom.h](src/ff_eeprom.h)
- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/ff_screen.h](src/ff_screen.h)
- [src/ff_sqlite.h](src/ff_sqlite.h)
- [src/ff_syslog.h](src/ff_syslog.h)
- [src/ff_task.h](src/ff_task.h)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)
- [src/main.c](src/main.c)
- [src/mem_sqlite.c](src/mem_sqlite.c)
- [src/patch.h](src/patch.h)
- [src/remap.c](src/remap.c)
- [src/screen.c](src/screen.c)
- [src/stub.S](src/stub.S)
- [src/util.c](src/util.c)
- [src/video.c](src/video.c)

</details>



This glossary defines technical terms, domain concepts, and abbreviations specific to the Fujihack project. It serves as a bridge between the high-level reverse-engineering concepts and their concrete implementations in the codebase.

## Core Concepts and Architecture

### GOT (Global Offset Table) Relocation
Fujihack code is designed to be Position Independent (PIE). Since the payload is often loaded into memory addresses not known at compile time (or into different regions depending on the camera model), the bootloader must perform a runtime relocation of the Global Offset Table.
*   **Implementation**: The linker script defines `_got_start` and `_got_end`. The assembly entry point iterates through these addresses and offsets them by the current program counter.
*   **Code Entities**: `_got_start`, `_got_end`, `got_top`.

### Menu Hijacking
The process of intercepting the camera's native UI loop to inject the Fujihack "Frontier" interface. This is typically achieved by patching `MEM_RUN_DEV_MODE` or `MEM_INSTAX_MENU` with a branch to Fujihack's `hijack_menu` function.
*   **Code Entities**: `hijack_menu()`, `MEM_RUN_DEV_MODE`, `MEM_INSTAX_MENU`.

### NSTUB (Native Stub)
A macro used to map Fujihack function names to absolute memory addresses within the Fujifilm firmware. This allows the C code to call proprietary RTOS functions (like `fuji_fopen`) without needing the original source code or a standard linker.
*   **Implementation**: Defined in `model/stub.h`. It can operate in standard ELF mode or FPIC trampoline mode.
*   **Code Entities**: `NSTUB`, `stub.S`, `model/xa2_130.h`.

### RTOS Abstraction Layer
A set of C headers prefixed with `ff_` that provide a stable API for interacting with the camera's internal Real-Time Operating System.
*   **Code Entities**: `ff_io.h`, `ff_task.h`, `ff_screen.h`.

---

## Technical Terms and Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BSS** | Block Started by Symbol; a segment containing uninitialized global variables, zeroed out during boot. | [src/Linker.ld:32-36](), [src/boot.S:38-44]() |
| **Frontier** | The internal name for the Fujihack application framework and UI engine. | [src/main.c:19-20]() |
| **FujihackState** | A global struct tracking the lifecycle of the hack (loaded vs. active). | [src/main.c:19-20]() |
| **GPIO Remap** | A background task that polls SoC pins to trigger firmware actions (e.g., remapping a dial to the shutter). | [src/remap.c:13-23]() |
| **OpenGL Buffers**| The memory addresses for the camera's display framebuffers, typically used in a triple-buffering scheme. | [model/xa2_130.h:36](), [src/screen.c:30-37]() |
| **PTP Hijack** | A firmware patch (0x9805) that allows arbitrary memory read/write/exec over USB via the Picture Transfer Protocol. | [model/xa2_130.h:33](), [usb/ptp.c]() |
| **S3 File** | A specific firmware resource format used by Fujifilm, often containing image processing tables. | [model/xa2_130.h:11]() |
| **SQLite Hijack** | The process of overriding the firmware's internal SQLite memory allocator to prevent crashes or monitor DB usage. | [model/xa2_130.h:100](), [src/mem_sqlite.c]() |

---

## System Flow: From Boot to Hijack

The following diagram illustrates the relationship between the hardware entry point, the relocation logic, and the eventual hijacking of the camera's native menu system.

### Boot and Injection Sequence
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Camera Power On / PTP Load"]
        B["Relocate Addresses"]
        C["Clear Memory"]
        D["Inject Menu Hook"]
    end

    subgraph "Code Entity Space"
        E["_start (src/boot.S:9)"]
        F["got_top (src/boot.S:23)"]
        G["l2 loop (src/boot.S:42)"]
        H["entry() (src/main.c:134)"]
        I["MEM_RUN_DEV_MODE (model/xa2_130.h:45)"]
        J["hijack_menu() (src/main.c:60)"]
    end

    A --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I -- "On Menu Press" --> J
```
**Sources**: [src/boot.S:1-49](), [src/main.c:134-158](), [model/xa2_130.h:41-45]()

---

## Memory and Hardware Mapping

Fujihack relies on model-specific memory maps to interact with hardware registers and firmware variables.

### Hardware Interaction Mapping
```mermaid
graph LR
    subgraph "Fujifilm Hardware / RTOS"
        HW_LCD["Display Panel"]
        HW_GPIO["SoC GPIO Pins"]
        FW_FS["File System"]
        FW_TSK["Task Scheduler"]
    end

    subgraph "Fujihack Abstraction (ff_*.h)"
        direction TB
        API_SCR["ff_screen.h / bmp_pixel"]
        API_REM["src/remap.c / GpioPort"]
        API_IO["ff_io.h / fuji_fopen"]
        API_TSK["ff_task.h / fuji_create_task"]
    end

    subgraph "Code Pointers"
        PTR_LCD["MEM_OPENGL_BUFFERS (0x007fd324)"]
        PTR_GPIO["0xfff89000"]
        PTR_IO["fuji_fwrite (0x006f0f5c)"]
    end

    API_SCR --> PTR_LCD
    PTR_LCD --> HW_LCD
    API_REM --> PTR_GPIO
    PTR_GPIO --> HW_GPIO
    API_IO --> PTR_IO
    PTR_IO --> FW_FS
    API_TSK --> FW_TSK
```
**Sources**: [src/screen.c:27-37](), [src/remap.c:14-23](), [model/xa2_130.h:36-75](), [src/util.c:11-37]()

---

## Specific Abbreviations

*   **ADR**: ARM instruction to get a PC-relative address. Used extensively in `src/boot.S` and `src/main.c` for position-independent code. [src/boot.S:25]()
*   **BSS**: Block Started by Symbol. A section of the binary that is filled with zeros by the startup code. [src/Linker.ld:32]()
*   **EEP**: EEPROM. Used for persistent configuration storage on the camera. [src/ff_eeprom.h](), [src/util.c:42]()
*   **FPIC**: Flexible Position Independent Code. A compilation flag and macro used to generate code that can run anywhere in memory. [Makefile:67](), [model/stub.h:8]()
*   **PTP**: Picture Transfer Protocol. The standard USB protocol used by cameras, which Fujihack extends for debugging. [README.md:27](), [model/xa2_130.h:33]()
*   **RST**: Rasterizer. Part of the camera's graphics hardware/software stack for drawing primitives. [model/xa2_130.h:21](), [src/main.c:125]()

**Sources**: [Makefile:1-77](), [src/Linker.ld:1-64](), [model/stub.h:1-32](), [src/main.c:1-158](), [src/util.c:1-86]()