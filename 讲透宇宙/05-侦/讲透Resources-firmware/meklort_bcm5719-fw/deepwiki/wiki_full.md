# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins.groovy](.jenkins.groovy)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [ape/uswid.ini.in](ape/uswid.ini.in)
- [build.sh](build.sh)
- [cmake/arm.cmake](cmake/arm.cmake)
- [cmake/compiler.cmake](cmake/compiler.cmake)
- [cmake/compiler.uswid.ini.in](cmake/compiler.uswid.ini.in)
- [cmake/mips.cmake](cmake/mips.cmake)

</details>



## Purpose and Scope

The `meklort/bcm5719-fw` project is a clean-room reimplementation of the firmware for the Broadcom BCM5719 quad-port Gigabit Ethernet controller [README.md:1-3]. The project is designed around the Ortega open specification [README.md:3] and targets enterprise-grade POWER9/POWER10 systems, specifically the **Talos II** and **Blackbird** mainboards manufactured by Raptor Computer Systems [README.md:5]. 

The repository provides fully functional source code, build infrastructure, host utilities, and simulation layers required to build, flash, and debug both the MIPS-based Stage1 boot firmware and the ARM Cortex-M3 APE (Management Processor) firmware [README.md:13-31].

Sources: `README.md:1-10`, `CMakeLists.txt:1-53`

---

## Supported Hardware and Environment

The firmware executes on embedded microcontrollers within the BCM5719 ASIC:
* **Stage1 Bootloader**: Runs on the MIPS RX RISC processor core.
* **APE (Advanced Power and Environmental) Firmware**: Runs on the ARM Cortex-M3 processor core, managing NC-SI (Network Controller Sideband Interface) traffic, RMU (Remote Management Unit) packets, and watchdog functions [README.md:23-27].

Host interaction and deployment are validated on Talos II and Blackbird systems, where individual PCIe functions map directly to physical network ports [README.md:5, 123-128]:
* Port 0: `0004:01:00.0` [README.md:125]
* Port 1: `0004:01:00.1` [README.md:126]
* Port 2: `0004:01:00.2` [README.md:127]

Sources: `README.md:5-7`, `README.md:123-128`

---

## Repository Layout and Architecture

The project is structured around a top-level CMake build system (`[CMakeLists.txt:1-70]()`) that dispatches builds across target architectures using custom toolchain integrations (`[cmake/arm.cmake:1-114]()`, `[cmake/mips.cmake:1-104]()`).

Title: Repository Layout to Build Pipeline
```mermaid
graph TD
    Root["Top-Level CMakeLists.txt"] --> BuildScript["build.sh"]
    Root --> Stage1["stage1/ (MIPS RX RISC Bootloader)"]
    Root --> Ape["ape/ (ARM Cortex-M3 Management)"]
    Root --> Libs["libs/ (MII, NVRam, APE, Timer)"]
    Root --> Utils["utils/ (bcmflash, bcmregtool, apeconsole)"]
    Root --> Sim["simulator/ (CXXRegister HAL)"]
    
    BuildScript --> |"Invokes CMake"| Root
    Stage1 --> |"Uses Helper"| MipsCMake["cmake/mips.cmake"]
    Ape --> |"Uses Helper"| ArmCMake["cmake/arm.cmake"]
```
Sources: `CMakeLists.txt:1-71`, `build.sh:1-115`, `cmake/arm.cmake:1-115`, `cmake/mips.cmake:1-105`

---

## Child Pages

For detailed information on specific subsystems, consult the following child pages:

* **[Getting Started & Building](#1.1)** — Details on setting up the custom LLVM/Clang toolchain (`[cmake/compiler.cmake:1-75]()`), submodules, executing `[build.sh:1-115]`, leveraging architecture CMake modules (`[cmake/arm.cmake:1-115]`, `[cmake/mips.cmake:1-104]()`), and generating uSWID SBOM tagging (`[cmake/uswid.cmake]()`).
* **[Firmware Architecture at a Glance](#1.2)** — High-level walkthrough of the boot flow transitioning from Stage1 (MIPS) into APE (Cortex-M3), NVRAM partitioning, and shared memory (SHM) inter-processor communication channels.

Sources: `README.md:80-117`, `CMakeLists.txt:45-71`

---

# Page: Getting Started & Building

# Getting Started & Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.jenkins.groovy](.jenkins.groovy)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [ape/uswid.ini.in](ape/uswid.ini.in)
- [build.sh](build.sh)
- [cmake/arm.cmake](cmake/arm.cmake)
- [cmake/compiler.cmake](cmake/compiler.cmake)
- [cmake/compiler.uswid.ini.in](cmake/compiler.uswid.ini.in)
- [cmake/mips.cmake](cmake/mips.cmake)
- [cmake/uswid.cmake](cmake/uswid.cmake)
- [libs/CMakeLists.txt](libs/CMakeLists.txt)
- [utils/uswidtool.py](utils/uswidtool.py)

</details>



## Purpose and Scope
This page details the build infrastructure, dependency layout, custom toolchain requirements, and architecture-specific CMake compilation helpers (`arm.cmake` and `mips.cmake`) required to compile the `bcm5719-fw` firmware. It bridges source configuration, host build orchestration via `build.sh`, and target-specific post-processing pipelines such as `uSWID` software identification tagging.

Sources: [README.md:1-118](), [CMakeLists.txt:1-70]()

---

## Toolchain and Prerequisites
Due to instruction set constraints and hardware requirements of the MIPS RX RISC and ARM Cortex-M3 (APE) cores within the BCM5719, the project requires a specialized LLVM/Clang toolchain branch (`meklort-14.0.6`). The build system expects this compiler to be installed in a predictable prefix (`~/llvm-bcm5719`).

The compiler configuration module (`cmake/compiler.cmake`) locates the compiler binaries (`flint_bcm5719-clang` or standard `clang`) from the environment, extracts version metrics, and generates a unique software identification UUID (`COMPILER_TAG_ID`) for software bill of materials (SBOM) tracking.

```mermaid
graph TD
    subgraph HostSystem["Host System Environment"]
        Env[("$HOME/llvm-bcm5719")]
    end
    subgraph CompilerConfig["cmake/compiler.cmake"]
        Find["FIND_PROGRAM(CMAKE_C_COMPILER)"]
        Ver["EXECUTE_PROCESS(--version)"]
        UUID["USWID_UUID(COMPILER_TAG_ID)"]
    end
    Env --> Find
    Find --> Ver
    Ver --> UUID
```
*Figure 1: Custom Compiler Discovery and Tag Generation Flow*

Sources: [README.md:85-104](), [cmake/compiler.cmake:45-75]()

---

## Git Submodules and Repository Layout
The repository consumes several third-party libraries and utilities via git submodules, mapped under `tests/`, `libs/`, and `utils/`. 

| Submodule Path | Repository URL | Purpose |
|----------------|----------------|---------|
| `tests/googletest` | `https://github.com/google/googletest.git` | Unit test framework for host-side tests |
| `libs/OptParse/cpp-optparse` | `https://github.com/weisslj/cpp-optparse.git` | Command-line argument parsing for utilities |
| `utils/python-uswid` | `https://github.com/hughsie/python-uswid.git` | Python library for uSWID container creation |
| `utils/cbor2` | `https://github.com/agronholm/cbor2.git` | CBOR serialization used by uSWID tooling |
| `utils/pefile` | `https://github.com/erocarrera/pefile.git` | PE file parsing helper used by utilities |

Sources: [.gitmodules:1-16]()

---

## Build Orchestration (`build.sh`)
The top-level orchestration script `build.sh` automates the configuration, compilation, formatting checks, test execution, and packaging stages. It detects available CMake and Ninja binaries, handles directory cleanups, and invokes CPack.

```mermaid
graph TD
    subgraph BuildScript["build.sh Execution Flow"]
        Detect["Detect cmake / ninja"] --> Clean["Remove/Create build directory"]
        Clean --> Config["cmake .. -G Ninja"]
        Config --> Compile["cmake --build ."]
        Compile --> Format["cmake --build . --target check-format"]
        Format --> Test["cmake --build . --target test"]
        Test --> Package["cmake --build . --target package"]
    end
```
*Figure 2: Top-level Build Orchestration Workflow*

Sources: [build.sh:1-114]()

---

## CMake Architecture Helpers (`arm.cmake` and `mips.cmake`)
Because the firmware targets two entirely different architectures—ARM Cortex-M3 for the APE subsystem and MIPS for Stage1 boot code—the build system abstracts compilation flags, linker options, and post-build binary conversion routines into architecture-specific CMake modules.

### ARM Configuration (`cmake/arm.cmake`)
`arm.cmake` establishes compilation flags targeting `thumbv7-none-eabi`, `-mcpu=cortex-m3`, and enforces strict constraints such as `-nostdlib`, `-nodefaultlibs`, and inclusion of `banned.h` to prevent unsafe libc functions.

The helper function `arm_add_executable` defines custom target properties, applies ARM-specific compile options via `target_compile_options`, injects uSWID metadata, converts the linked ELF into a raw binary via `elf2ape`, and prepares a C byte array wrapper via `bin2c`.

```mermaid
graph TD
    subgraph ArmModule["cmake/arm.cmake"]
        Exec["arm_add_executable"] --> Compile["Apply ARM_COMPILE_OPTIONS"]
        Compile --> Link["Link via lld.lld"]
        Link --> USWID["GENERATE_USWID(target)"]
        USWID --> Elf2Ape["Post-build: elf2ape"]
        Elf2Ape --> Bin2C["Output target.c via bin2c"]
    end
```
*Figure 3: ARM Executable Build and Post-Processing Pipeline*

Sources: [cmake/arm.cmake:45-100]()

### MIPS Configuration (`cmake/mips.cmake`)
`mips.cmake` defines compilation options targeting raw MIPS (`-target mips -mcpu=mips2 -Os`), disables standard libraries, and sets up `llvm-objcopy` to extract raw binary images from the ELF targets.

The `mips_add_executable` function handles target creation, applies `MIPS_COMPILE_OPTIONS`, invokes `GENERATE_USWID`, and runs `llvm-objcopy` to produce the final `.bin` outputs required by Stage1 boot code.

Sources: [cmake/mips.cmake:45-91]()

---

## uSWID Tagging and SBOM Generation
Micro-Software Identification (`uSWID`) tagging embeds provenance and dependency metadata directly into firmware deliverables. The build system integrates Python-based uSWID tooling via `cmake/uswid.cmake` and `utils/uswidtool.py`.

During target definition for ARM or MIPS executables, `GENERATE_USWID` searches for `.uswid.ini` configuration files (such as `ape/uswid.ini.in`) associated with the target sources. It generates a compressed CBOR-based binary tag via `uswidtool.py`, which is then concatenated or embedded into the final firmware artifact.

```mermaid
graph TD
    subgraph UswidPipeline["uSWID Tagging Pipeline"]
        Ini["uswid.ini source"] --> Gen["GENERATE_USWID()"]
        Gen --> Tool["utils/uswidtool.py"]
        Tool --> Comp["Compress via zlib"]
        Comp --> Output["Target .uswid Binary Tag"]
    end
```
*Figure 4: uSWID Tag Generation Pipeline*

Sources: [cmake/uswid.cmake:45-82](), [utils/uswidtool.py:1-14](), [ape/uswid.ini.in:1-25]()

---

# Page: Firmware Architecture at a Glance

# Firmware Architecture at a Glance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ape/CMakeLists.txt](ape/CMakeLists.txt)
- [ape/include/ape_main.h](ape/include/ape_main.h)
- [ape/main.c](ape/main.c)
- [ape/rmu.c](ape/rmu.c)
- [ape/vectors.c](ape/vectors.c)
- [include/bcm5719_eeprom.h](include/bcm5719_eeprom.h)
- [stage1/CMakeLists.txt](stage1/CMakeLists.txt)
- [stage1/crt.s](stage1/crt.s)
- [stage1/init_hw.c](stage1/init_hw.c)
- [stage1/main.c](stage1/main.c)
- [stage1/stage1.h](stage1/stage1.h)
- [utils/bcmflash/main.cpp](utils/bcmflash/main.cpp)
- [utils/bcmregtool/main.cpp](utils/bcmregtool/main.cpp)

</details>



## Purpose and Scope

This document details the architectural layers of the `bcm5719-fw` clean-room firmware implementation for the Broadcom BCM5719 Gigabit Ethernet controller. The firmware stack is partitioned into two primary execution domains: the MIPS RX RISC processor executing Stage1 boot code per network function, and the ARM Cortex-M3 APE (Alternate Processor Engine) running management firmware (NC-SI, RMU, and shared memory communication). Non-volatile memory (NVRAM) layout and shared memory (SHM) IPC mechanisms coordinate handshakes between host drivers, BMC layers, and embedded cores.

---

## Stage1 Boot Flow and Execution Model

The BCM5719 boots via the MIPS RX RISC processor executing Stage1 code. Execution begins at the entry point defined in `stage1/crt.s` [stage1/CMakeLists.txt:59](), which transitions control into `main()` located in `stage1/main.c:173-195` [stage1/main.c:173](). 

The boot sequence follows these phases:
1. **Early Hardware Initialization**: Zeros the BSS segment via `zero_bss()` in `stage1/init_hw.c:169-178` and executes early register setup via `early_init_hw()` in `stage1/init_hw.c:180` [stage1/main.c:182-189]().
2. **Status Reporting**: Reports execution milestones to device registers using `reportStatus()` (`stage1/main.c:74-77`) [stage1/main.c:179]().
3. **NVRAM & VPD Configuration**: Parses NVRAM structures and loads Vital Product Data (VPD) via `find_vpd()` (`stage1/main.c:137-171`) and `handle_vpd()` (`stage1/main.c:121-135`) [stage1/main.c:121,137]().
4. **Initialization Once**: Initializes shared memory control blocks (`SHM`) on function 0 via `init_once()` (`stage1/main.c:79-89`) [stage1/main.c:193-195]().

On the APE management processor side (ARM Cortex-M3), startup vectors are defined in `ape/vectors.c:76-129` [ape/vectors.c:76](), branching to `__start`. The APE initialization routine (`RMU_init` in `ape/rmu.c:58-114`) sets up memory ECC, receive/transmit state machines, and arbitration controls [ape/rmu.c:58](). Host utilities such as `bcmregtool` can inject and execute payloads via `boot_ape_loader()` (`utils/bcmregtool/main.cpp:92-127`) [utils/bcmregtool/main.cpp:92]().

### Diagram: Boot Flow and Code Entities

```mermaid
graph TD
    S1CRT["stage1/crt.s"] --> S1Main["stage1/main.c:main"]
    S1Main --> EarlyInit["stage1/init_hw.c:early_init_hw"]
    S1Main --> ZeroBSS["stage1/init_hw.c:zero_bss"]
    S1Main --> ReportStatus["stage1/main.c:reportStatus"]
    S1Main --> FindVPD["stage1/main.c:find_vpd"]
    S1Main --> InitOnce["stage1/main.c:init_once"]
    
    BootTool["utils/bcmregtool/main.cpp:boot_ape_loader"] --> APEMode["APE.Mode"]
    APEMode --> APEVectors["ape/vectors.c:gVectors"]
    APeVectors --> RMUInit["ape/rmu.c:RMU_init"]
    RMUInit --> APEMain["ape/main.c:main"]
```

Sources: `stage1/crt.s`, `stage1/main.c:74-195`, `stage1/init_hw.c:169-180`, `ape/vectors.c:76-129`, `ape/rmu.c:58-114`, `utils/bcmregtool/main.cpp:92-127`

---

## NVRAM Layout and Code Directories

Non-volatile storage formatting is defined in `include/bcm5719_eeprom.h` [include/bcm5719_eeprom.h:1](). The image begins with a header identified by `BCM_NVRAM_MAGIC` (`0x669955AAu`) [include/bcm5719_eeprom.h:63](). 

The layout contains a directory of code images (`NVRAMCodeDirectory_t`) [include/bcm5719_eeprom.h:97-111](). Each directory entry specifies:
- `codeAddress`: Target SRAM address relative to the destination CPU [include/bcm5719_eeprom.h:98]().
- `codeInfo`: Encoded metadata containing length, target CPU (`BCM_CODE_DIRECTORY_CPU_*`), and image type (`BCM_CODE_DIRECTORY_TYPE_*`) [include/bcm5719_eeprom.h:85-91,99]().
- `directoryOffset`: Absolute offset within the NVRAM image [include/bcm5719_eeprom.h:110]().

Host tools parse and validate these structures. For instance, `dump_stage1()` (`utils/bcmflash/main.cpp:124-169`) and `dump_stage2()` (`utils/bcmflash/main.cpp:171-186`) verify CRCs and extract version metadata [utils/bcmflash/main.cpp:124,171]().

### Diagram: NVRAM Parsing and Directory Structure

```mermaid
graph TD
    FlashImage["NVRAM Binary Image"] --> NVRAMHeader["NVRAMContents_t Header"]
    NVRAMHeader --> MagicCheck["include/bcm5719_eeprom.h:BCM_NVRAM_MAGIC"]
    NVRAMHeader --> CodeDir["NVRAMCodeDirectory_t include/bcm5719_eeprom.h:97"]
    
    CodeDir --> GetCPU["BCM_CODE_DIRECTORY_GET_CPU include/bcm5719_eeprom.h:90"]
    CodeDir --> GetType["BCM_CODE_DIRECTORY_GET_TYPE include/bcm5719_eeprom.h:91"]
    CodeDir --> GetLen["BCM_CODE_DIRECTORY_GET_LENGTH include/bcm5719_eeprom.h:89"]
    
    CodeDir --> DumpStage1["utils/bcmflash/main.cpp:dump_stage1"]
    CodeDir --> DumpStage2["utils/bcmflash/main.cpp:dump_stage2"]
```

Sources: `include/bcm5719_eeprom.h:45-111`, `utils/bcmflash/main.cpp:124-186`

---

## Shared Memory (SHM) Communication Paths

Communication between host drivers, the MIPS RX RISC processor, and the APE Cortex-M3 processor occurs via Shared Memory (`SHM`) regions [bcm5719_SHM.h](). 

Key communication paths include:
1. **Loader Commands**: The host or remote debugger writes command tokens into `SHM.LoaderCommand` (`ape/main.c:117`) accompanied by arguments `SHM.LoaderArg0` (`ape/main.c:123`) and `SHM.LoaderArg1` (`ape/main.c:124`) [ape/main.c:115-156](). Supported operations include `SHM_LOADER_COMMAND_COMMAND_READ_MEM`, `SHM_LOADER_COMMAND_COMMAND_WRITE_MEM`, and `SHM_LOADER_COMMAND_COMMAND_CALL` [ape/main.c:131,138,145]().
2. **Driver Event Handling**: Driver status changes and notifications are processed asynchronously via `handleDriverEvent()` (`ape/main.c:84-113`) reading `shm->EventStatus` [ape/main.c:84]().
3. **RX CPU Synchronization**: APE waits for RX RISC initialization completion using `wait_for_rx()` (`ape/main.c:158-183`), verifying `device->RxRiscStatus.bits.Halted` or `shm->RcpuSegSig.bits.Sig == SHM_RCPU_SEG_SIG_SIG_RCPU_MAGIC` [ape/main.c:158]().

### Diagram: Shared Memory IPC Pathways

```mermaid
graph TD
    subgraph "Host / Tool Control"
        HostTool["utils/bcmregtool/main.cpp:loader_read_mem"] --> WriteCmd["SHM.LoaderCommand ape/main.c:117"]
        HostTool --> WriteArg["SHM.LoaderArg0 / Arg1 ape/main.c:123"]
    end

    subgraph "APE Execution Loop"
        WriteCmd --> HandleCmd["ape/main.c:handleCommand"]
        HandleCmd --> ReadMem["SHM_LOADER_COMMAND_COMMAND_READ_MEM"]
        HandleCmd --> WriteMem["SHM_LOADER_COMMAND_COMMAND_WRITE_MEM"]
        HandleCmd --> CallFunc["SHM_LOADER_COMMAND_COMMAND_CALL"]
    end

    subgraph "Driver / Firmware Synchronization"
        DriverEvent["Host Driver Event"] --> EventStatus["SHM.EventStatus ape/main.c:86"]
        EventStatus --> HandleEvent["ape/main.c:handleDriverEvent"]
        RCPUInit["Stage1 Initialization"] --> RcpuSig["SHM.RcpuSegSig ape/main.c:171"]
        RcpuSig --> WaitForRx["ape/main.c:wait_for_rx"]
    end
```

Sources: `ape/main.c:76-191`, `utils/bcmregtool/main.cpp:129-150`

---

# Page: Stage1 Firmware (MIPS RX RISC)

# Stage1 Firmware (MIPS RX RISC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stage1/CMakeLists.txt](stage1/CMakeLists.txt)
- [stage1/crt.s](stage1/crt.s)
- [stage1/init_hw.c](stage1/init_hw.c)
- [stage1/main.c](stage1/main.c)
- [stage1/stage1.h](stage1/stage1.h)

</details>



## Purpose and Scope

The Stage1 firmware executes on the MIPS Receive RISC (RX RISC) processor within the Broadcom BCM5719 Ethernet controller [stage1/main.c:1-7]. As the initial bootcode stage, its primary responsibility is performing early hardware bring-up, initializing the shared memory (`SHM`) interface with the host and APE, loading NVRAM configuration parameters, and responding to PCI Vital Product Data (`VPD`) requests [stage1/main.c:79-135, stage1/init_hw.c:180-183]. 

This is a parent page providing a high-level overview of the MIPS-side execution flow. For in-depth technical details, refer to the child pages:
- [Stage1 Boot and Hardware Initialization](#2.1)
- [VPD Handling and NVM Configuration](#2.2)

---

## High-Level Execution Flow

The Stage1 firmware starts execution via the startup assembly routine defined in `crt.s`, which sets up the stack pointer and branches into the C entry point (`main`) [stage1/crt.s:45-62]. During execution, status codes are periodically written to register fields to aid in debugging and boot progress tracking [stage1/main.c:74-77].

```mermaid
graph TD
    A["__start (crt.s)"] --> B["_main stack setup (crt.s)"]
    B --> C["main() (main.c)"]
    C --> D["early_init_hw() (init_hw.c)"]
    C --> E["init_once() (main.c)"]
    C --> F["find_vpd() (main.c)"]
    C --> G["Main Loop / handle_vpd() (main.c)"]

    sub:Sources["Sources: stage1/crt.s:45-64, stage1/main.c:79-195, stage1/init_hw.c:169-183"]
    style sub:Sources fill:none,stroke:none
```
Sources: `stage1/crt.s:45-64`, `stage1/main.c:79-195`, `stage1/init_hw.c:169-183`

---

## Child Pages Overview

### 2.1 Stage1 Boot and Hardware Initialization
The initialization pipeline handles low-level processor bring-up, BSS zeroing, stack allocation, and device configuration. 
- **Entry Point**: `__start` in `crt.s` initializes the stack pointer `_sp` to `_estack` and jumps to `main` [stage1/crt.s:60-62].
- **BSS Zeroing**: `zero_bss` clears uninitialized data sections between `_fbss` and `_ebss` [stage1/init_hw.c:169-178].
- **Hardware Init**: `early_init_hw` and subsequent hardware configuration steps configure core peripherals and report progress via `reportStatus` [stage1/main.c:74-77, stage1/init_hw.c:180-183].
- **Linker Configuration**: Built using `stage1.ld` and compiled via CMake target helpers [stage1/CMakeLists.txt:49-74].

For full details, see [Stage1 Boot and Hardware Initialization](#2.1).

Sources: `stage1/crt.s:45-64`, `stage1/init_hw.c:169-183`, `stage1/CMakeLists.txt:46-74`, `stage1/stage1.h:64-74`

---

### 2.2 VPD Handling and NVM Configuration
Stage1 is responsible for discovering, validating, and serving Vital Product Data (VPD) and applying NVRAM configurations to device registers.
- **VPD Discovery**: `find_vpd` scans the NVRAM directory structure for extended VPD code entries, validates CRCs, and caches valid pointers [stage1/main.c:137-171].
- **VPD Request Handling**: `handle_vpd` monitors `DEVICE.RxCpuEvent.bits.VPDAttention` and responds to host VPD read requests using the cached data buffer [stage1/main.c:121-135].

For full details, see [VPD Handling and NVM Configuration](#2.2).

Sources: `stage1/main.c:121-171`

---

# Page: Stage1 Boot and Hardware Initialization

# Stage1 Boot and Hardware Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ape/ape.ld](ape/ape.ld)
- [cmake/clang-analyzer.cmake](cmake/clang-analyzer.cmake)
- [stage1/CMakeLists.txt](stage1/CMakeLists.txt)
- [stage1/crt.s](stage1/crt.s)
- [stage1/init_hw.c](stage1/init_hw.c)
- [stage1/main.c](stage1/main.c)
- [stage1/stage1.h](stage1/stage1.h)
- [stage1/stage1.ld](stage1/stage1.ld)
- [utils/bcmregtool/apeloader/ape.ld](utils/bcmregtool/apeloader/ape.ld)

</details>



This page documents the Stage1 bootloader and hardware initialization sequence for the BCM5719 firmware running on the MIPS RX RISC processor. Stage1 is the primary first-stage firmware executed upon hardware reset or via host driver initialization. It handles low-level register configuration, BSS clearing, stack setup, NVRAM configuration loading, VPD handling, and initial status reporting.

---

## Purpose and Scope

The scope of Stage1 covers:
- Entry point execution and assembly-level initialization (`crt.s`).
- Linker script memory layout (`stage1.ld`).
- Hardware early initialization routines (`early_init_hw` in `init_hw.c`).
- Loading NVRAM configurations and managing Vital Product Data (`main.c`).
- Status reporting mechanisms using hardware general-purpose registers (`GEN.GenDataSig`).

---

## Entry Point and Startup (`crt.s`)

Execution on the MIPS RX RISC processor starts at the `__start` symbol located within the `.init` section [stage1/crt.s:45-48](). 

The entry vector distinguishes between calling conventions expected by standard host drivers (such as Linux's `tg3` driver) via branch instructions (`jal` vs `j`) [stage1/crt.s:49-51](). It embeds version pointers and version metadata (`VERSION_MAJOR`, `VERSION_MINOR`, `VERSION_PATCH`) directly into the initialization block so that host utilities and drivers can inspect the running firmware version [stage1/crt.s:55-58]().

Following version declarations, `_main` sets up the stack pointer (`$sp`) to point to the top of the stack (`_estack`) defined by the linker script, and jumps into the C `main()` function [stage1/crt.s:60-62]().

```mermaid
graph TD
    A["Reset / Driver Entry"] --> B["__start (crt.s)"]
    B --> C["Embed Version Pointers & Metadata"]
    C --> D["_main: Load Stack Pointer ($sp)"]
    D --> E["Jump to main()"]

    subgraph Code Space
        B
        D
        E
    end

    Sources: stage1/crt.s
```

Sources: `stage1/crt.s`

---

## Linker Script (`stage1.ld`)

The Stage1 linker script configures the layout of the MIPS executable to run from internal RX RISC memory windows starting at address `0x08003800` [stage1/stage1.ld:45-79]().

```mermaid
graph TD
    subgraph Memory Map stage1.ld
        A[".init (0x08003800)"] --> B[".text"]
        B --> C[".data / .rodata"]
        C --> D[".bss (_fbss to _ebss)"]
        D --> E[".stack (_fstack to 0x08007000)"]
    end

    Sources: stage1/stage1.ld
```

- **`.init`**: Placed explicitly at `0x08003800` to align with the hardware boot vector [stage1/stage1.ld:49-52]().
- **`.text`, `.data`, `.rodata`**: Sequentially allocated code and initialized data sections [stage1/stage1.ld:54-64]().
- **`.bss`**: Uninitialized data variables bounded by `_fbss` and `_ebss` symbols for zero-initialization at boot [stage1/stage1.ld:66-71]().
- **`.stack`**: Reserves stack space ending at `0x08007000` [stage1/stage1.ld:74-78]().
- **`/DISCARD/`**: Strips out unnecessary debug/ABI annotations like `.comment`, `.MIPS.abiflags`, and `.reginfo` [stage1/stage1.ld:81-91]().

Sources: `stage1/stage1.ld`, `stage1/CMakeLists.txt`

---

## Early Hardware Initialization (`early_init_hw`)

When `main()` executes, it immediately initializes status tracking, prints version strings if running on function 0, and invokes `early_init_hw(&DEVICE)` [stage1/main.c:173-190]().

```mermaid
graph TD
    A["main()"] --> B["reportStatus(STATUS_MAIN, 0)"]
    B --> C{"FunctionNumber == 0?"}
    C -->|Yes| D["Print Version via em100_puts"]
    C -->|No| E["early_init_hw(&DEVICE)"]
    D --> E
    E --> F["zero_bss()"]
    F --> G["Report STATUS_EARLY_INIT"]

    subgraph Code Space
        A
        B
        E
        F
        _zero_bss["zero_bss()"]
    end

    Sources: stage1/main.c, stage1/init_hw.c
```

`early_init_hw` calls `zero_bss()` to iterate through the `.bss` region bounded by `_fbss` and `_ebss`, clearing all uninitialized variables to zero [stage1/init_hw.c:169-178]().

Sources: `stage1/main.c`, `stage1/init_hw.c`

---

## NVRAM Configuration and VPD Handling

Stage1 parses configuration data from NVRAM and handles Vital Product Data (VPD) requests from the host via PCI registers.

### Status Reporting
Status codes are continuously updated throughout execution using `reportStatus(code, step)` [stage1/main.c:74-77](), which writes combined status words to `GEN.GenDataSig.r32`. Defined status bases include:
- `STATUS_MAIN` (`0x8234700u`) [stage1/stage1.h:68]()
- `STATUS_EARLY_INIT` (`0x8234800u`) [stage1/stage1.h:69]()
- `STATUS_NVM_CONFIG` (`0x8234900u`) [stage1/stage1.h:70]()
- `STATUS_INIT_HW` (`0x8234A00u`) [stage1/stage1.h:71]()

### VPD Handling Flow
When the host requests VPD information (`DEVICE.RxCpuEvent.bits.VPDAttention`), `handle_vpd()` extracts the requested offset from `DEVICE.PciVpdRequest.bits.RequestedVPDOffset`, fetches the data from the cached VPD buffer, and responds via `DEVICE.PciVpdResponse` [stage1/main.c:121-135](). `find_vpd()` scans the NVRAM directory for extended VPD sections, validates CRCs, and caches valid blocks [stage1/main.c:137-171]().

```mermaid
graph TD
    A["PCI VPD Request Interrupt (VPDAttention)"] --> B["handle_vpd()"]
    B --> C["Read RequestedVPDOffset"]
    C --> D{"Offset < gVPDLength?"}
    D -->|Yes| E["Fetch word from gVPD buffer"]
    D -->|No| F["Return 0"]
    E --> G["vpd_swap() endianness conversion"]
    F --> G
    G --> H["Write to DEVICE.PciVpdResponse"]

    subgraph Code Space
        B
        _handle_vpd["handle_vpd()"]
        _find_vpd["find_vpd()"]
    end

    Sources: stage1/main.c
```

Sources: `stage1/main.c`, `stage1/stage1.h`

---

# Page: VPD Handling and NVM Configuration

# VPD Handling and NVM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/VPD/include/vpd.h](libs/VPD/include/vpd.h)
- [libs/VPD/vpd.c](libs/VPD/vpd.c)
- [stage1/CMakeLists.txt](stage1/CMakeLists.txt)
- [stage1/crt.s](stage1/crt.s)
- [stage1/init_hw.c](stage1/init_hw.c)
- [stage1/main.c](stage1/main.c)
- [stage1/stage1.h](stage1/stage1.h)

</details>



This page details the Vital Product Data (VPD) handling mechanisms, VPD library routines, and Non-Volatile Memory (NVM) configuration applications within the BCM5719 firmware (specifically Stage1 executing on the MIPS RX RISC processor). 

---

## 1. VPD Discovery and Runtime Request Handling

Stage1 manages VPD data by initially falling back to the default VPD block embedded within the NVM header structure (`gNVMContents.vpd.bytes`), then scanning the NVM code directory for any extended VPD segments.

### Key Functions
- `find_vpd(void)`: Scans the NVM code directory (`gNVMContents.directory`) looking for code entries where the CPU field matches `BCM_CODE_DIRECTORY_CPU_VPD`. If a valid extended VPD region is found, it reads the data using `NVRam_read`, verifies its cryptographic checksum via `NVRam_crc`, and caches the pointer and length (`stage1/main.c:137-171`()).
- `handle_vpd(void)`: Listens for host-driven VPD attention events (`DEVICE.RxCpuEvent.bits.VPDAttention`). Upon activation, it retrieves the requested byte offset from `DEVICE.PciVpdRequest.bits.RequestedVPDOffset`, fetches the corresponding word from the cached VPD buffer, byte-swaps it using `vpd_swap()`, and writes the response into `DEVICE.PciVpdResponse.r32` (`stage1/main.c:121-135`()).

```mermaid
graph TD
    A["HostPCIeRequest"] -->|VPDAttention| B["handle_vpd"]
    B -->|CheckOffset| C{"Offset < gVPDLength?"}
    C -->|Yes| D["FetchWordFromgVPD"]
    C -->|No| E["ReturnZero"]
    D --> F["vpd_swap"]
    E --> F
    F --> G["DEVICE.PciVpdResponse"]

    style A fill:#none,stroke:#000,stroke-width:2px
    style B fill:#none,stroke:#000,stroke-width:2px
    style G fill:#none,stroke:#000,stroke-width:2px
```
*Diagram 1: VPD Request Data Flow during Host Interaction*

Sources: `stage1/main.c:121-171`()

---

## 2. VPD Library and Data Structures

The VPD support library (`libs/VPD/`) provides parsing, validation, and structure lookup helpers for host tools and simulation environments. 

### Core Structures
- `vpd_resource_typet_t`: A union representing the initial resource header byte, supporting both small and large resource data types (`libs/VPD/include/vpd.h:53-66`()).
- `vpd_field_t`: A packed structure defining individual VPD keyword fields containing a 16-bit name, length byte, and start of data (`libs/VPD/include/vpd.h:68-73`()).
- Keyword definitions: Standard identifiers like Product Name (`VPD_PRODUCT_NAME`), Engineering Change (`VPD_ENGINEERING_CHANGE`), Serial Number (`VPD_SERIAL_NUMBER`), and Checksum (`VPD_CHECKSUM`) (`libs/VPD/include/vpd.h:79-84`()).

### Parsing Helpers (Simulator / Host)
- `vpd_get_resource_by_index`: Iterates through VPD tags within a buffer to locate a field by its sequential index (`libs/VPD/vpd.c:139-166`()).
- `vpd_is_valid`: Verifies the presence of a valid VPD identifier tag and structure boundaries (`libs/VPD/vpd.c:172-186`()).

```mermaid
graph TD
    A["vpd_is_valid"] -->|CheckLength| B{"len != 0?"}
    B -->|Yes| C["vpd_get_identifier"]
    B -->|No| D["ReturnFalse"]
    C -->|ValidTag| E["ReturnTrue"]
    C -->|Invalid| D

    style A fill:#none,stroke:#000,stroke-width:2px
    style E fill:#none,stroke:#000,stroke-width:2px
    style D fill:#none,stroke:#000,stroke-width:2px
```
*Diagram 2: VPD Validation Workflow (`vpd_is_valid`)*

Sources: `libs/VPD/include/vpd.h:45-96`(), `libs/VPD/vpd.c:51-186`()

---

## 3. NVRAM Configuration Application

Stage1 configures hardware registers using values parsed from the NVM configuration structure. 

### Integration and Compilation
The Stage1 firmware targets are compiled with MII, NVRAM, APE, Timer, and printf support libraries, linking against generated device header definitions (`stage1/CMakeLists.txt:51-74`()):
- `load_nvm_config`: Applied during early hardware bring-up to configure MAC addresses, PHY parameters, and configuration blocks into device registers (`stage1/stage1.h:65`()).
- Global structures: `gNVMContents` holds the active image configuration parsed from NVRAM (`stage1/main.c:69`()).

```mermaid
graph TD
    sub-graph-CodeEntitySpace["Code Entity Space"]
    A["main"] -->|Call| B["early_init_hw"]
    B -->|Read NVRAM| C["gNVMContents"]
    C -->|Parse Directory| D["find_vpd"]
    D -->|Cache VPD| E["gVPD / gVPDLength"]
    A -->|Event Loop| F["handle_vpd"]
    F -->|Read Request| G["DEVICE.RxCpuEvent"]

    style sub-graph-CodeEntitySpace fill:#none,stroke:#000,stroke-width:1px
    style A fill:#none,stroke:#000,stroke-width:2px
    style B fill:#none,stroke:#000,stroke-width:2px
    style D fill:#none,stroke:#000,stroke-width:2px
    style F fill:#none,stroke:#000,stroke-width:2px
```
*Diagram 3: Natural Language to Code Entity Space Mapping for VPD & NVM Initialization*

Sources: `stage1/main.c:69-173`(), `stage1/CMakeLists.txt:51-74`(), `stage1/stage1.h:65`()

---

# Page: APE Firmware

# APE Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ape/CMakeLists.txt](ape/CMakeLists.txt)
- [ape/include/ape_main.h](ape/include/ape_main.h)
- [ape/main.c](ape/main.c)
- [ape/rmu.c](ape/rmu.c)
- [ape/vectors.c](ape/vectors.c)

</details>



The Alternate Processor Engine (APE) firmware is a management subsystem executing on an ARM Cortex-M3 core embedded within the BCM5719 controller. It operates independently of the host system, providing out-of-band network management, Baseboard Management Controller (BMC) communication via the Network Controller-Sideband Interface (NC-SI), and Remote Management Unit (RMU) packet processing. 

The APE firmware is structured into modular components handling system initialization, interrupt vectors, packet routing, and network port controls as defined in `ape/CMakeLists.txt` [ape/CMakeLists.txt:49-74]().

Sources: `ape/CMakeLists.txt` [ape/CMakeLists.txt:49-74]()

---

## Firmware Architecture Overview

```mermaid
graph TD
    subgraph "APE Core Architecture"
        Startup["APE Startup & Vectors<br/>vectors.c"] --> MainLoop["Main Event Loop & Commands<br/>main.c"]
        MainLoop --> RMU["RMU & BMC Packet Handler<br/>rmu.c"]
        MainLoop --> NCSI["NC-SI Protocol Stack<br/>NCSI.h"]
        MainLoop --> Ports["Network Port Library<br/>Network.h"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.1: High-level architectural relationships among APE firmware subsystems.*

Sources: `ape/CMakeLists.txt` [ape/CMakeLists.txt:51-54](), `ape/vectors.c` [ape/vectors.c:76-129](), `ape/rmu.c` [ape/rmu.c:58-114]()

---

## 3.1. APE Startup, Vectors and Main Loop

The APE boot sequence begins when the processor jumps to the entry point defined by the linker script (`ape.ld`). The vector table (`gVectors`) configures the ARM Cortex-M3 exception and interrupt handlers, mapping hardware events such as timer ticks, RMU events, and packet arrivals to specific callback functions. 

The main loop (`loaderLoop` / `main`) processes incoming loader commands from shared memory (`SHM`), handles driver event notifications via `handleDriverEvent`, and coordinates CPU resets (`wait_for_rx`) as seen in `ape/main.c` [ape/main.c:84-191]().

For deep technical details on startup routines, linker scripts, and vector redirection, see [APE Startup, Vectors and Main Loop](#3.1).

Sources: `ape/vectors.c` [ape/vectors.c:76-129](), `ape/main.c` [ape/main.c:84-191]()

---

## 3.2. RMU and BMC Packet Handling

The Remote Management Unit (RMU) subsystem manages traffic between the BMC and the network controller. During initialization (`RMU_init`), the firmware configures mode registers, sets up memory error-correction coding (ECC), and enables the RMU transmit and receive state machines (`ape/rmu.c` [ape/rmu.c:58-114]()).

```mermaid
graph TD
    subgraph "RMU Packet Flow"
        Init["RMU_init()<br/>rmu.c"] --> CheckRx["BmcToNcRxStatus.New<br/>main.c"]
        CheckRx -->|"Bad Packet"| BadPkt["RMU_resetBadPacket()<br/>rmu.c"]
        CheckRx -->|"Valid Packet"| ProcPkt["handleBMCPacket()<br/>main.c"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.2: RMU initialization and packet error-recovery workflow.*

If packet corruption or state-machine wedges occur, `RMU_resetBadPacket` asserts the `ResetBad` bit and polls until the controller recovers [ape/rmu.c:116-130](). 

For full details on packet buffers, flow control thresholds, and watchdog timers, see [RMU and BMC Packet Handling](#3.2).

Sources: `ape/rmu.c` [ape/rmu.c:58-130](), `ape/main.c` [ape/main.c:193-218]()

---

## 3.3. NC-SI Protocol Stack

The NC-SI (Network Controller-Sideband Interface) protocol stack processes management control frames received from the BMC. It dispatches commands through the `gNCSIHandlers` table, manages package and channel states, and generates Asynchronous Event Notifications (AEN) to report link status changes or hardware errors.

For implementation details on command parsing, response codes, and protocol unit tests, see [NC-SI Protocol Stack](#3.3).

Sources: `ape/main.c` [ape/main.c:57-57]()

---

## 3.4. Network Port Library

The Network Port Library abstracts physical network interfaces via the `NetworkPort_t` structure. It manages port initialization, hardware resets, link state polling, and allocates transmit/receive block pools for passthrough and management traffic.

For information regarding port-specific register windows and link management routines, see [Network Port Library](#3.4).

Sources: `ape/main.c` [ape/main.c:71-74]()

---

# Page: APE Startup, Vectors and Main Loop

# APE Startup, Vectors and Main Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ape/CMakeLists.txt](ape/CMakeLists.txt)
- [ape/ape.ld](ape/ape.ld)
- [ape/include/ape_main.h](ape/include/ape_main.h)
- [ape/main.c](ape/main.c)
- [ape/rmu.c](ape/rmu.c)
- [ape/vectors.c](ape/vectors.c)
- [cmake/clang-analyzer.cmake](cmake/clang-analyzer.cmake)
- [stage1/stage1.ld](stage1/stage1.ld)
- [utils/bcmregtool/apeloader/ape.ld](utils/bcmregtool/apeloader/ape.ld)

</details>



## Purpose and Scope
This page details the startup sequence, memory layout, vector table definition, interrupt handling architecture, and main execution routines for the BCM5719 APE (Attached Processor Environment) ARM Cortex-M3 firmware. It covers the linker configuration (`ape.ld`), the vector table structure (`vectors.c`), and core event/command loops (`main.c`).

Sources: `ape/main.c`, `ape/vectors.c`, `ape/ape.ld`, `ape/include/ape_main.h`

---

## APE Linker Script and Memory Map

The APE firmware layout is defined by the GNU linker script `ape/ape.ld`, which targets the ARM Cortex-M3 memory map within the BCM5719 chip. The entry point is defined as `__start` [ape/ape.ld:45]().

### Memory Regions and Sections
* **`SCRATCH`**: Allocated at `0x00100000` with a length of 3 KB [ape/ape.ld:49]().
* **`RAM`**: Allocated at `0x00100C00` with a length of 77 KB [ape/ape.ld:50](). Holds `.text`, `.data`, and `.bss` sections [ape/ape.ld:56-78]().
* **`STACK`**: Allocated at `0x00114000` with a length of 16 KB, defining the stack region where `_estack` is set to `0x00118000` [ape/ape.ld:51,84]().

The `.init` section is forced to the beginning of the `.text` segment using `KEEP(*(.init))` to ensure the vector table and reset entry point remain aligned at the base of execution memory [ape/ape.ld:58]().

Title: APE Memory Layout and Linker Symbols

```mermaid
graph TD
    subgraph LinkerScript ["ape/ape.ld"]
        Entry["ENTRY(__start)"] --> TextSection[".text"]
        MemScratch["SCRATCH: 0x00100000 (3K)"]
        MemRam["RAM: 0x00100C00 (77K)"]
        MemStack["STACK: 0x00114000 (16K)"]
        
        TextSection --> InitBlock["KEEP(*(.init))"]
        MemRam --> TextSection
        MemRam --> DataSection[".data"]
        MemRam --> BssSection[".bss"]
        MemStack --> StackSection[".stack"]
        StackSection --> EStack["_estack = 0x00118000"]
    end
```

Sources: `ape/ape.ld:45-100()`

---

## Startup Sequence and Reset Handling

Execution begins at the `__start` symbol, which is provided by the startup assembly routines (such as `crt1.s`) and referenced by the vector table [ape/vectors.c:50]() and linker script entry point [ape/ape.ld:45](). 

Upon reset, the processor loads the initial stack pointer (`sp`) and reset vector (`__start`) from the vector table located at the base of the `.init` section [ape/vectors.c:76-78]().

Sources: `ape/vectors.c:46-51()`, `ape/ape.ld:45()`

---

## Vector Table and Interrupt Service Routines

The APE interrupt and exception vector table is declared as `vector_table_t gVectors` and placed in the `.init` section [ape/vectors.c:76](). It contains the initial stack pointer (`sp`), the reset handler (`__start`), and an array of 46 exception and interrupt vectors (`vectors`) [ape/include/ape_main.h:65-70]().

### Default Interrupt Handler
All unassigned or weakly-aliased exception and interrupt routines point to `IRQ_Default` [ape/vectors.c:52-73](). This default handler reads the active vector number from `NVIC.InterruptControlState.bits.VECTACTIVE` and prints diagnostic information [ape/vectors.c:54-55]().

### Key Interrupt Vectors
* **System Exceptions**: `IRQ_NMI`, `IRQ_HardFault`, `IRQ_MemoryManagmentFault`, `IRQ_BusFault`, `IRQ_UsageFault`, `IRQ_SVCall`, `IRQ_Debug`, `IRQ_PendSV`, `IRQ_Systick` [ape/vectors.c:59-67]()
* **Packet & RMU Interrupts**: `IRQ_RxPacketEven`, `IRQ_RxPacketOdd`, `IRQ_RMU` [ape/vectors.c:69-71]()
* **Status & Power Events**: `IRQ_VoltageSource`, `IRQ_PowerStatusChanged` [ape/vectors.c:72-73]()

Title: Vector Table Dispatch Flow

```mermaid
graph TD
    subgraph VectorImplementation ["ape/vectors.c"]
        VectorsInstance["vector_table_t gVectors"] --> TableEntries["vectors[46]"]
        TableEntries --> WeakAliases["IRQ_NMI / IRQ_HardFault / IRQ_RxPacketEven / IRQ_RMU"]
        WeakAliases --> DefaultHandler["IRQ_Default"]
    end
    subgraph NvicRegs ["APE_NVIC.h"]
        DefaultHandler --> VectActive["NVIC.InterruptControlState.bits.VECTACTIVE"]
    end
```

Sources: `ape/vectors.c:45-130()`, `ape/include/ape_main.h:60-90()`

---

## Main Loop, Commands, and Event Handlers

The main execution flow manages driver communication events, shared memory loader commands, and RX CPU synchronization [ape/main.c:76-191]().

### Driver Event Handling
`handleDriverEvent` checks if an event is pending in `shm->EventStatus.bits.Pending` [ape/main.c:86-88](). If asserted, it acquires the memory lock via `APE_aquireMemLock()` [ape/main.c:90](), evaluates the command type (such as `SHM_EVENT_STATUS_COMMAND_STATE_CHANGE`) [ape/main.c:92-96](), clears the event status register [ape/main.c:109](), and releases the lock via `APE_releaseMemLock()` [ape/main.c:111]().

### Loader Command Processing
`handleCommand` processes remote loader requests placed in shared memory (`shm->LoaderCommand.bits.Command`) [ape/main.c:115-117]():
* `SHM_LOADER_COMMAND_COMMAND_READ_MEM`: Reads a 32-bit word address specified in `arg0` and returns it in `LoaderArg0` [ape/main.c:131-136]().
* `SHM_LOADER_COMMAND_COMMAND_WRITE_MEM`: Writes `arg1` to the 32-bit word address specified in `arg0` [ape/main.c:138-144]().
* `SHM_LOADER_COMMAND_COMMAND_CALL`: Casts `arg0` to a function pointer and executes it with `arg1` [ape/main.c:145-151]().

### RX CPU Synchronization
`wait_for_rx` and `wait_for_all_rx` poll the RX RISC engines (`DEVICE`, `DEVICE1`, `DEVICE2`, `DEVICE3`) and shared memory signature registers (`shm->RcpuSegSig.bits.Sig`) to ensure initialization completes before proceeding, timing out if necessary [ape/main.c:158-191]().

Sources: `ape/main.c:76-191()`

---

# Page: RMU and BMC Packet Handling

# RMU and BMC Packet Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ape/CMakeLists.txt](ape/CMakeLists.txt)
- [ape/include/ape_main.h](ape/include/ape_main.h)
- [ape/main.c](ape/main.c)
- [ape/rmu.c](ape/rmu.c)
- [ape/vectors.c](ape/vectors.c)
- [include/APE_APE.h](include/APE_APE.h)
- [include/APE_APE_PERI.h](include/APE_APE_PERI.h)
- [include/bcm5719_APE.h](include/bcm5719_APE.h)
- [include/bcm5719_APE_PERI.h](include/bcm5719_APE_PERI.h)
- [ipxact/APE_component.xml](ipxact/APE_component.xml)

</details>



## Purpose and Scope

This page details the implementation of the Resource Management Unit (RMU) and Baseboard Management Controller (BMC) to Network Controller (NC) packet handling mechanisms in the APE (Arm Processor Engine) firmware. It covers subsystem initialization, bad packet recovery procedures, data path routing between the BMC and network channels, and watchdog/interrupt management.

Sources: [ape/rmu.c:1-130](), [ape/main.c:193-218]()

---

## 3.2.1 RMU Initialization (`RMU_init`)

The RMU initialization routine configures the core APE operational modes, hardware control registers for the RMU and packet buffers, and sets up arbitration logic for network communication.

The initialization sequence performed by `RMU_init` in `ape/rmu.c` consists of the following steps:
1. **APE Mode Configuration**: Enables Memory ECC, DWORD swapping for ATB and ARB, instruction pipeline read disable, and event signaling [ape/rmu.c:58-68] via `APE.Mode`.
2. **RMU Control Reset**: Temporarily asserts `ResetTX` and `ResetRX` in `APE_PERI.RmuControl` to unwedge data state machines [ape/rmu.c:70-76].
3. **RMU Control Enable**: Configures `APE_PERI.RmuControl` with `AutoDrv`, `RX`, `TX`, and vendor-specific bit fields [ape/rmu.c:78-85].
4. **BMC-to-NC RX Control**: Sets up flow control (`FlowControl = 1`), High Water Mark (`HWM = 0x240`), and XON threshold (`0x201F`) in `APE_PERI.BmcToNcRxControl` [ape/rmu.c:92-97].
5. **BMC-to-NC TX Control**: Clears `APE_PERI.BmcToNcTxControl` [ape/rmu.c:99-102].
6. **Arb Control**: Configures `APE_PERI.ArbControl` with `PackageID`, `TKNREL`, `Start`, and control flags [ape/rmu.c:104-111].
7. **Bad Packet Reset**: Invokes `RMU_resetBadPacket()` to clear any stale or corrupted ingress states [ape/rmu.c:113-114].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["RMU_init"] --> B["APE.Mode"]
        A --> C["APE_PERI.RmuControl"]
        A --> D["APE_PERI.BmcToNcRxControl"]
        A --> E["APE_PERI.BmcToNcTxControl"]
        A --> F["APE_PERI.ArbControl"]
        A --> G["RMU_resetBadPacket"]
    end
```

Sources: [ape/rmu.c:58-114]()

---

## 3.2.2 Bad Packet Recovery (`RMU_resetBadPacket`)

When corrupt or truncated frames arrive over the BMC-to-NC interface, the RMU hardware flags error conditions. `RMU_resetBadPacket` manages the clearing and recovery sequence.

```mermaid
graph TD
    subgraph "Code Entity Space"
        H["RMU_resetBadPacket"] --> I["Timer_getCurrentTime1KHz"]
        H --> J["APE_PERI.BmcToNcRxControl.bits.ResetBad = 1"]
        J --> K{"Bit Cleared by HW?"}
        K -- No --> L{"Timeout Elapsed? 2000ms"}
        L -- No --> K
        L -- Yes --> M["Printf Error & Break"]
        K -- Yes --> N["Exit Recovery"]
    end
```

The function asserts `ResetBad` inside `APE_PERI.BmcToNcRxControl` and polls the bit until cleared by hardware, bounded by a 2-second timeout (`RMU_RESET_TIMEOUT_MS`) utilizing the timer library [ape/rmu.c:116-130].

Sources: [ape/rmu.c:116-130](), [libs/Timer/timer.h]()

---

## 3.2.3 BMC-to-NC RX/TX Path and Packet Processing (`handleBMCPacket`)

Packets originating from the BMC destined for the network interface (or passthrough) are monitored via `APE_PERI.BmcToNcRxStatus`.

| Register Field / Variable | Role / Description |
|---------------------------|--------------------|
| `APE_PERI.BmcToNcRxStatus.bits.New` | Indicates a newly received packet is ready for inspection [ape/main.c:202] |
| `APE_PERI.BmcToNcRxStatus.bits.Bad` | Flag set if the incoming packet contains framing or CRC errors [ape/main.c:205] |
| `APE_PERI.BmcToNcRxStatus.bits.Passthru` | Indicates if the packet is destined for passthrough processing [ape/main.c:213] |
| `APE_PERI.BmcToNcRxStatus.bits.PacketLength` | Length of the incoming packet in bytes [ape/main.c:212] |

```mermaid
graph TD
    subgraph "Code Entity Space"
        P["handleBMCPacket"] --> Q["APE_PERI.BmcToNcRxStatus"]
        Q --> R{"stat.bits.New"}
        R -- Yes --> S{"stat.bits.Bad"}
        S -- Yes --> T["RMU_resetBadPacket"]
        S -- No --> U{"stat.bits.Passthru"}
        U -- No --> V["Read Packet Words into buffer"]
        U -- Yes --> W["Handle Passthrough Frame"]
    end
```

If `New` is set and `Bad` is false, `handleBMCPacket` calculates the required word count (`DIVIDE_RND_UP`) and reads the payload into local processing buffers [ape/main.c:202-218]. If `Bad` is asserted, `RMU_resetBadPacket` is immediately triggered [ape/main.c:205-209].

Sources: [ape/main.c:193-218](), [ape/rmu.c:116-130]()

---

## 3.2.4 Watchdog Logic and Interrupts (`IRQ_RMU`)

RMU and packet egress events generate interrupts handled through the APE vector table. Specifically, `IRQ_RMU` maps to vector offset `0x1F` [ape/vectors.c:113]. 

Background watchdog polling relies on a 10 ms timeout definition (`RMU_WATCHDOG_TIMEOUT_MS`) to inspect peripheral health, check RX CPU responsiveness (`wait_for_rx`), and monitor pending driver communication events (`handleDriverEvent`) [ape/main.c:67, 84-113, 158-183].

Sources: [ape/main.c:67-113](), [ape/vectors.c:113]()

---

# Page: NC-SI Protocol Stack

# NC-SI Protocol Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/types.h](include/types.h)
- [libs/Compress/compress.c](libs/Compress/compress.c)
- [libs/Compress/decompress.c](libs/Compress/decompress.c)
- [libs/Compress/include/Compress.h](libs/Compress/include/Compress.h)
- [libs/NCSI/include/Ethernet.h](libs/NCSI/include/Ethernet.h)
- [libs/NCSI/include/NCSI.h](libs/NCSI/include/NCSI.h)
- [libs/NCSI/ncsi.c](libs/NCSI/ncsi.c)
- [libs/NCSI/tests/tests.cpp](libs/NCSI/tests/tests.cpp)
- [libs/NCSI/tests/valid_commands.c](libs/NCSI/tests/valid_commands.c)
- [libs/elfio/elf_examples/hello.c](libs/elfio/elf_examples/hello.c)

</details>



## Purpose and Scope

This page details the implementation of the Network Controller Sideband Interface (NC-SI) protocol stack within the APE management firmware for the BCM5719 clean-room firmware project. The NC-SI protocol stack processes incoming management control frames from the Baseboard Management Controller (BMC), maintains package and channel states, dispatches commands via handler tables, formats responses, generates Asynchronous Event Notifications (AEN), and interfaces with the network port library.

Sources: `libs/NCSI/include/NCSI.h` [libs/NCSI/include/NCSI.h:1-87](), `libs/NCSI/ncsi.c` [libs/NCSI/ncsi.c:1-91]()

---

## NC-SI Frame Handling and Dispatch

Incoming NC-SI frames are received by the APE packet processor and passed to the protocol stack entry point `handleNCSIFrame(const NetworkFrame_t* frame)` defined in `libs/NCSI/ncsi.c`. The stack evaluates the Ethernet header (checking for `ETHER_TYPE_NCSI` `0x88f8`) and inspects the control packet header (`ControlPacketHeader_t`) to determine the command type, target channel, and instance ID.

```mermaid
graph TD
    A["IncomingNetworkFrame"] --> B["handleNCSIFrame"]
    B --> C["ExtractControlPacketHeader"]
    C --> D["LookupCommandInTable"]
    D --> E["ExecuteHandlerFunction"]
    E --> F["NCSI_TxPacket / NCSI_TxBePacket"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: NC-SI Frame Reception and Dispatch Flow*

Sources: `libs/NCSI/ncsi.c` [libs/NCSI/ncsi.c:45-91](), `libs/NCSI/include/NCSI.h` [libs/NCSI/include/NCSI.h:45-55](), `libs/NCSI/include/Ethernet.h` [libs/NCSI/include/Ethernet.h:52-96]()

---

## Command Table and Handlers

The NC-SI stack maps control packet types to specific handler routines using an internal command lookup mechanism (`gNCSIHandlers`). Supported control packet types include package selection, channel configuration, filtering, link status queries, and statistics gathering.

| Control Packet Type Macro | Value | Description |
| :--- | :--- | :--- |
| `CONTROL_PACKET_TYPE_CLEAR_INITIAL_STATE` | `0x00` | Clears initial state on channel |
| `CONTROL_PACKET_TYPE_SELECT_PACKAGE` | `0x01` | Selects a specific NC-SI package |
| `CONTROL_PACKET_TYPE_DESELECT_PACKAGE` | `0x02` | Deselects an NC-SI package |
| `CONTROL_PACKET_TYPE_ENABLE_CHANNEL` | `0x03` | Enables a network channel |
| `CONTROL_PACKET_TYPE_DISABLE_CHANNEL` | `0x04` | Disables a network channel |
| `CONTROL_PACKET_TYPE_RESET_CHANNEL` | `0x05` | Resets a network channel |
| `CONTROL_PACKET_TYPE_ENABLE_CHANNEL_NETWORK_TX` | `0x06` | Enables network transmission on channel |
| `CONTROL_PACKET_TYPE_DISABLE_CHANNEL_NETWORK_TX` | `0x07` | Disables network transmission on channel |
| `CONTROL_PACKET_TYPE_AEN_ENABLE` | `0x08` | Configures Asynchronous Event Notifications |
| `CONTROL_PACKET_TYPE_SET_LINK` | `0x09` | Configures link settings |
| `CONTROL_PACKET_TYPE_GET_LINK_STATUS` | `0x0A` | Retrieves current link status |
| `CONTROL_PACKET_TYPE_GET_VERSION_ID` | `0x15` | Retrieves version identification info |
| `CONTROL_PACKET_TYPE_GET_CAPABILITIES` | `0x16` | Retrieves channel capabilities |

Sources: `libs/NCSI/include/Ethernet.h` [libs/NCSI/include/Ethernet.h:100-128]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Package Selection"]
        B["Get Link Status"]
        C["Get Capabilities"]
        D["Get Version ID"]
    end

    subgraph "Code Entity Space"
        E["CONTROL_PACKET_TYPE_SELECT_PACKAGE"]
        F["CONTROL_PACKET_TYPE_GET_LINK_STATUS"]
        G["CONTROL_PACKET_TYPE_GET_CAPABILITIES"]
        H["CONTROL_PACKET_TYPE_GET_VERSION_ID"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Natural Language Concepts Mapped to NC-SI Packet Type Constants*

Sources: `libs/NCSI/include/Ethernet.h` [libs/NCSI/include/Ethernet.h:100-128]()

---

## Package and Channel State Management

The stack tracks package-level and channel-level states (`NUM_CHANNELS`, `MAX_CHANNELS`) to ensure commands are processed only when channels are ready. Bit masks and constants such as `PACKAGE_ID_SHIFT` (`5`), `CHANNEL_ID_MASK` (`0x1F`), and `CHANNEL_ID_PACKAGE` (`0x1F`) handle package addressing and broadcast/multicast filtering rules.

Global pre-formatted response frames like `gResponseFrame`, `gLinkStatusResponseFrame`, `gCapabilitiesFrame`, and `gVersionFrame` optimize response generation for standard queries [libs/NCSI/ncsi.c:67-186]().

Sources: `libs/NCSI/ncsi.c` [libs/NCSI/ncsi.c:45-186]()

---

## Asynchronous Event Notification (AEN)

Asynchronous Event Notifications allow the firmware to push status updates (such as link status changes or hardware resets) to the BMC without a preceding poll command. The `AENEnable_t` structure defines the payload configuration for enabling and routing AEN messages from specific event classes [libs/NCSI/include/Ethernet.h:163-174]().

```mermaid
graph TD
    subgraph "Firmware Event Source"
        A["LinkStateChange"]
        B["HardwareReset"]
    end

    subgraph "AEN Stack Layer"
        C["aen_enable Handler"]
        D["AENEnable_t Payload"]
        E["NCSI_TxPacket"]
    end

    A --> C
    B --> C
    C --> D
    D --> E

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3: AEN Generation and Transmission Pipeline*

Sources: `libs/NCSI/include/Ethernet.h` [libs/NCSI/include/Ethernet.h:163-174](), `libs/NCSI/ncsi.c` [libs/NCSI/ncsi.c:80-89]()

---

## Response and Reason Codes

When responding to BMC control packets, handlers populate standard response codes and reason codes defined in `libs/NCSI/include/NCSI.h`:

### Response Codes
- `NCSI_RESPONSE_CODE_COMMAND_COMPLETE` (`0`): Command executed successfully [libs/NCSI/include/NCSI.h:56]().
- `NCSI_RESPONSE_CODE_COMMAND_FAILED` (`1`): Command execution failed [libs/NCSI/include/NCSI.h:57]().
- `NCSI_RESPONSE_CODE_COMMAND_UNAVAILABLE` (`2`): Command currently unavailable [libs/NCSI/include/NCSI.h:58]().
- `NCSI_RESPONSE_CODE_COMMAND_UNSUPPORTED` (`3`): Command type is not supported [libs/NCSI/include/NCSI.h:59]().

### Reason Codes
- `NCSI_REASON_CODE_NONE` (`0`): No additional reason / normal completion [libs/NCSI/include/NCSI.h:61]().
- `NCSI_REASON_CODE_INITIALIZATION_REQUIRED` (`1`): Channel requires `Clear Initial State` [libs/NCSI/include/NCSI.h:62]().
- `NCSI_REASON_CODE_INVALID_PARAM` (`2`): Parameter out of acceptable range [libs/NCSI/include/NCSI.h:63]().
- `NCSI_REASON_CODE_CHANNEL_NOT_READY` (`3`): Channel in transient state [libs/NCSI/include/NCSI.h:64]().
- `NCSI_REASON_CODE_PACKAGE_NOT_READY` (`4`): Package in transient state [libs/NCSI/include/NCSI.h:65]().
- `NCSI_REASON_CODE_INVALID_PAYLOAD_LENGTH` (`5`): Incorrect payload length [libs/NCSI/include/NCSI.h:66]().
- `NCSI_REASON_CODE_UNKNOWN_UNSUPPORTED` (`0x7FFF`): Unknown command type [libs/NCSI/include/NCSI.h:67]().

Sources: `libs/NCSI/include/NCSI.h` [libs/NCSI/include/NCSI.h:56-67]()

---

## Testing Infrastructure

The NC-SI subsystem includes a comprehensive unit testing suite located in `libs/NCSI/tests/` built on Google Test. Valid command byte arrays (such as `select_package1`, `clear_initial_state`, `set_mac_addr`, `get_link_status_ch0`) are fed into simulated packet handlers (`tests.cpp`) to verify correct parsing, state transitions, and response packet formatting.

```mermaid
graph TD
    subgraph "Test Inputs"
        A["select_package1"]
        B["clear_initial_state"]
        C["get_link_status_ch0"]
    end

    subgraph "Test Execution Engine"
        D["libs/NCSI/tests/tests.cpp"]
        E["read_packet / write_packet"]
    end

    subgraph "Verification"
        F["gtest Assertions"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 4: NC-SI Unit Testing Architecture*

Sources: `libs/NCSI/tests/tests.cpp` [libs/NCSI/tests/tests.cpp:1-177](), `libs/NCSI/tests/valid_commands.c` [libs/NCSI/tests/valid_commands.c:1-150]()

---

# Page: Network Port Library

# Network Port Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/config.cmake](cmake/config.cmake)
- [libs/Network/CMakeLists.txt](libs/Network/CMakeLists.txt)
- [libs/Network/generic.c](libs/Network/generic.c)
- [libs/Network/include/Network.h](libs/Network/include/Network.h)
- [libs/Network/ports.c](libs/Network/ports.c)
- [libs/Network/rx.c](libs/Network/rx.c)
- [libs/Network/tx.c](libs/Network/tx.c)

</details>



The Network Port Library (`libs/Network`) abstracts network communication for the BCM5719 firmware. It provides structures and helper routines for port initialization, link state polling and monitoring, TX/RX block pool allocations, endianness conversions, packet transmission/reception, and passthrough packet handling between the BMC and network controllers.

---

## 3.4.1 `NetworkPort_t` Data Structure and Port Instances

The core abstraction of the library is the `NetworkPort_t` structure defined in `libs/Network/include/Network.h`. It aggregates references to device registers, packet filters, shared memory channels, transmission/reception ports, allocators, doorbells, rings, and link state flags for each physical port [libs/Network/include/Network.h:58-89]().

Four global port instances (`gPort0`, `gPort1`, `gPort2`, `gPort3`) are defined in `libs/Network/ports.c`, linking hardware-specific register blocks (`DEVICE`, `FILTERS0`–`3`, `SHM_CHANNEL0`–`3`, `TX_PORT0`–`3`, and `RX_PORT0`–`3`) to each port context [libs/Network/ports.c:75-220]().

```mermaid
graph TD
    subgraph "Code Entity Space: libs/Network/ports.c"
        P0["gPort0 (NetworkPort_t)"]
        P1["gPort1 (NetworkPort_t)"]
        P2["gPort2 (NetworkPort_t)"]
        P3["gPort3 (NetworkPort_t)"]
    end

    subgraph "Hardware Register Blocks"
        DEV["DEVICE / DEVICE1..3"]
        FILT["FILTERS0..3"]
        SHMC["SHM_CHANNEL0..3"]
        TXP["TX_PORT0..3"]
        RXP["RX_PORT0..3"]
    end

    P0 --> DEV
    P0 --> FILT
    P0 --> SHMC
    P0 --> TXP
    P0 --> RXP

    P1 --> DEV
    P2 --> DEV
    P3 --> DEV
```

*Sources: `libs/Network/include/Network.h`, `libs/Network/ports.c`*

---

## 3.4.2 Port Initialization and Link State Polling

Ports are initialized via `Network_InitPort()` and managed through link state checking routines. Link status updates and resets handle physical layer configurations based on `reload_type_t` parameters (`NEVER_RESET`, `AS_NEEDED`, `ALWAYS_RESET`) [libs/Network/include/Network.h:103-122]().

```mermaid
sequenceDiagram
    participant APE as APE Main Loop
    participant LIB as Network Port Library (ports.c / generic.c)
    participant HW as BCM5719 Registers / PHY

    APE->>LIB: Network_InitPort(port, force_reset)
    LIB->>HW: Check / Configure APEModeEnable & APEStatus
    APE->>LIB: Network_checkPortState(port)
    LIB->>HW: Network_isLinkUp(port)
    alt Link Down & Reset Needed
        LIB->>HW: Network_resetLink(port)
    end
```

*Sources: `libs/Network/include/Network.h`, `libs/Network/ports.c`*

---

## 3.4.3 TX / RX Block Pools and Management

Network transmission and reception rely on block-based buffers managed via allocators, doorbells, and rings. 

### Transmission (`tx.c`)
- **Block Allocation:** `Network_TX_allocateBlock()` requests buffer blocks via `RegAPETxToNetBufferAllocator_t` and waits for completion [libs/Network/tx.c:74-102]().
- **Frame Splitting:** `Network_TX_numBlocksNeeded()` calculates the required blocks based on `FIRST_FRAME_MAX` and `ADDITIONAL_FRAME_MAX` [libs/Network/tx.c:60-72]().
- **Packet Transmission:** Functions like `Network_TX_transmitBePacket()`, `Network_TX_transmitLePacket()`, and `Network_TX_transmitPassthroughPacket()` format control words and copy payload data into TX port buffers [libs/Network/include/Network.h:129-132]().

### Reception (`rx.c`)
- **Packet Retrieval:** `Network_RxBePacket()` and `Network_RxLePacket()` parse incoming RX port offset registers (`RegAPERxbufoffset_t`), iterate through linked descriptor blocks, convert endianness, and retire pools using `RegAPERxPoolRetire_t` [libs/Network/rx.c:116-200]().
- **Dropping Packets:** `Network_DropRxPacket()` discards invalid or unhandled RX packets and increments error counters in shared memory [libs/Network/rx.c:57-82]().

```mermaid
flowchart TD
    StartTx["Network_TX_transmit...Packet()"] --> Calc["Network_TX_numBlocksNeeded()"]
    Calc --> Alloc["Network_TX_allocateBlock()"]
    Alloc --> Init1["Network_TX_initFirstBlock()"]
    Init1 --> CheckMore{"More Blocks?"}
    CheckMore -- Yes --> InitAdd["Network_TX_initAdditionalBlock()"]
    CheckMore -- No --> Doorbell["Ring TX Doorbell / Send"]
    InitAdd --> Doorbell
```

*Sources: `libs/Network/tx.c`, `libs/Network/rx.c`, `libs/Network/include/Network.h`*

---

## 3.4.4 Passthrough Packets and MAC Address Filtering

Passthrough packets between the BMC and the network controller are managed via MAC address matching configurations. `Network_SetMACAddr()` configures source MAC match registers (`BmcToNcSourceMacMatch0High/Low`) in `APE_PERI` and updates shared memory channel fields (`NcsiChannelMac0High/Mid/Low`) alongside device perfect match filters [libs/Network/generic.c:48-90]().

```mermaid
graph LR
    subgraph "Code Entity Space: generic.c"
        SMAC["Network_SetMACAddr()"]
    end

    subgraph "Hardware & Shared Memory"
        PERI["APE_PERI MAC Match Registers"]
        SHMC["SHM_CHANNELx MAC Fields"]
        DEV["DEVICE PerfectMatch Registers"]
    end

    SMAC --> PERI
    SMAC --> SHMC
    SMAC --> DEV
```

*Sources: `libs/Network/generic.c`, `libs/Network/include/Network.h`*

---

# Page: Support Libraries

# Support Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/headers.cmake](cmake/headers.cmake)
- [include/bcm5719-endian.h](include/bcm5719-endian.h)
- [libs/CMakeLists.txt](libs/CMakeLists.txt)
- [libs/Compress/CMakeLists.txt](libs/Compress/CMakeLists.txt)
- [libs/NCSI/CMakeLists.txt](libs/NCSI/CMakeLists.txt)
- [libs/NCSI/tests/CMakeLists.txt](libs/NCSI/tests/CMakeLists.txt)
- [libs/Timer/CMakeLists.txt](libs/Timer/CMakeLists.txt)
- [libs/VPD/CMakeLists.txt](libs/VPD/CMakeLists.txt)

</details>



## Purpose and Scope

The `libs/` directory contains shared functional modules, hardware abstractions, and utility routines used across the BCM5719 firmware components (Stage1 MIPS bootcode, APE Cortex-M3 firmware) as well as host-side utilities and simulation tests. These libraries abstract low-level peripheral access (such as MDIO/MII transactions, SPI non-volatile RAM programming, and APE shared memory handshakes) and provide common utilities like timers, compression algorithms, formatting functions, and command-line parsing.

As a parent page, this section provides a high-level overview of the library subsystems. Detailed technical specifications, register layouts, and API references are maintained in the respective child pages.

```mermaid
graph TD
    subgraph "Support Libraries libs/"
        MII["MII libs/MII"]
        NVRam["NVRam libs/NVRam"]
        APE["APE libs/APE"]
        Timer["Timer libs/Timer"]
        Compress["Compress libs/Compress"]
        OptParse["OptParse libs/OptParse"]
        elfio["elfio libs/elfio"]
    end
    
    subgraph "Consuming Components"
        Stage1["Stage1 MIPS Bootcode"]
        APEFW["APE Cortex-M3 Firmware"]
        HostTools["Host Tools utils/"]
    end

    MII --> Stage1
    NVRam --> Stage1
    NVRam --> HostTools
    APE --> APEFW
    Timer --> Stage1
    Timer --> APEFW
    Compress --> HostTools
    elfio --> HostTools
    OptParse --> HostTools
```
Sources: `[libs/CMakeLists.txt:46-63]()`

---

## 4.1 MII / PHY Library

The MII library provides foundational primitives for communicating with physical layer (PHY) transceivers connected to the BCM5719 ethernet controllers. It handles standard MDIO register reads and writes, PHY identification, and link negotiation helper routines.

For detailed information, see [MII / PHY Library](#4.1).

Sources: `[libs/CMakeLists.txt:48-48]()`

---

## 4.2 NVRam Library

The NVRam library implements non-volatile storage access, supporting direct SPI flash read/write operations, bitbang SPI signaling, and specialized support for the EM100 hardware emulator. It also includes checksum validation routines and robust unit tests for flash image integrity.

For detailed information, see [NVRam Library](#4.2).

Sources: `[libs/CMakeLists.txt:46-46]()`

---

## 4.3 APE Shared Memory & Console Libraries

The APE support libraries manage the shared memory (SHM) interface between the host, the BMC, and the APE microcontroller. This category also aggregates supporting runtime modules including printf formatting backends (`ape_putchar`, `em100_putchar`, `mips_putchar`), strict compilation guards (`banned.h`), high-resolution hardware timers, and firmware compression routines.

For detailed information, see [APE Shared Memory & Console Libraries](#4.3).

Sources: `[libs/CMakeLists.txt:47-51](), [libs/CMakeLists.txt:60-62]()`

---

## 4.4 Third-Party Libraries (elfio, OptParse, googletest)

To support host-side build tools, firmware packaging, and simulation testing, the repository embeds standard third-party utility libraries. These include `elfio` for parsing and modifying ELF binaries, `OptParse` for command-line option processing, and Google Test (`googletest`) for running unit tests within the simulation framework.

For detailed information, see [Third-Party Libraries (elfio, OptParse, googletest)](#4.4).

Sources: `[libs/CMakeLists.txt:56-56](), [libs/CMakeLists.txt:63-63]()`

---

# Page: MII / PHY Library

# MII / PHY Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/APE/CMakeLists.txt](libs/APE/CMakeLists.txt)
- [libs/MII/CMakeLists.txt](libs/MII/CMakeLists.txt)
- [libs/MII/include/MII.h](libs/MII/include/MII.h)
- [libs/MII/include/bcm5719_MII.h](libs/MII/include/bcm5719_MII.h)
- [libs/MII/mii.c](libs/MII/mii.c)
- [libs/NVRam/bcm5719_NVM.h](libs/NVRam/bcm5719_NVM.h)
- [libs/bcm5719/CMakeLists.txt](libs/bcm5719/CMakeLists.txt)

</details>



### Purpose and Scope

The MII (Media Independent Interface) / PHY Library located in `libs/MII/` provides low-level communication routines, register read/write primitives, shadow register access procedures, and link negotiation helpers for interacting with physical layer (PHY) devices attached to the BCM5719 controller. It supports both GPHY (Gigabit PHY) and SERDES media selection modes across MIPS (Stage1) and ARM (APE) execution contexts.

Sources: [libs/MII/include/MII.h:1-101](), [libs/MII/mii.c:1-198](), [libs/MII/CMakeLists.txt:1-67]()

---

### Core API and Data Types

The library defines abstraction types for MII register addressing and exposes a public function interface for querying and modifying PHY state.

- `mii_reg_t`: Defined as a pointer to `BCM5719_MII_H_VOLATILE BCM5719_MII_H_uint16_t`, where the lower 8 bits represent the physical register address and the upper 8 bits specify the shadow register index when applicable [libs/MII/mii.c:52-80](), [libs/MII/include/MII.h:56]().
- `MII_getPhy(volatile DEVICE_t* device)`: Determines the appropriate PHY address based on whether the device is operating in SERDES or GPHY mode, factoring in the current function number (`Status.bits.FunctionNumber`) [libs/MII/mii.c:95-107](), [libs/MII/include/MII.h:65]().
- `MII_readRegister(volatile DEVICE_t* device, uint8_t phy, mii_reg_t reg)`: Reads a 16-bit value from the specified PHY register [libs/MII/include/MII.h:70]().
- `MII_writeRegister(volatile DEVICE_t* device, uint8_t phy, mii_reg_t reg, uint16_t data)`: Writes a 16-bit value to the specified PHY register [libs/MII/include/MII.h:75]().
- `MII_selectBlock(volatile DEVICE_t* device, uint8_t phy, uint16_t block)` / `MII_getBlock(volatile DEVICE_t* device, uint8_t phy)`: Manages extended register block selections [libs/MII/include/MII.h:80-85]().
- `MII_reset(volatile DEVICE_t* device, uint8_t phy)`: Issues a reset command to the target PHY [libs/MII/include/MII.h:90]().
- `MII_UpdateAdvertisement(volatile DEVICE_t* device, uint8_t phy)`: Updates the PHY capabilities advertisement mask [libs/MII/include/MII.h:99]().

Sources: [libs/MII/include/MII.h:56-101](), [libs/MII/mii.c:52-107]()

---

### Internal Register Transaction Mechanics

All MII communication relies on the hardware `MiiCommunication` register within the `DEVICE_t` block. The internal routines `MII_readRegisterInternal` and `MII_writeRegisterInternal` manage transaction execution and status polling via `MII_wait`.

```mermaid
graph TD
    Start["MII_readRegisterInternal"] --> CheckBusy["MII_wait(device)"]
    CheckBusy -->|"Busy / Timeout"| ReturnErr["Return -1"]
    CheckBusy -->|"Ready"| SetReg["Populate RegDEVICEMiiCommunication_t"]
    SetReg --> WriteComm["device->MiiCommunication = regcontents"]
    WriteComm --> WaitComplete["MII_wait(device)"]
    WaitComplete -->|"Timeout"| ReturnErr
    WaitComplete -->|"Complete"| ReturnData["Return TransactionData"]

    sub:CodeEntities["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Start,CheckBusy,ReturnErr,SetReg,WriteComm,WaitComplete,ReturnData default;
```
*Diagram 1: MII Read Transaction Flow linking natural language operations to `MII_readRegisterInternal` and `MII_wait`.*

Sources: [libs/MII/mii.c:82-166]()

---

### Shadow Registers and Advanced Configuration

Certain PHY registers (such as register `0x18`) require specialized sequences to access internal shadow registers. `MII_readShadowRegister18` implements the procedure for selecting shadow registers via the Miscellaneous Control register [libs/MII/mii.c:168-198]().

```mermaid
graph TD
    Call["MII_readShadowRegister18"] --> Extract["MII_ShadowRegister(reg)"]
    Extract --> Prep["RegMIIMiscellaneousControl_t shadow_select"]
    Prep --> Write18["MII_writeRegisterInternal(device, phy, 0x18, shadow_select.r16)"]
    Write18 -->|"Success"| Read18["MII_readRegisterInternal(device, phy, 0x18)"]
    Write18 -->|"Failure"| Fail["Return -1"]
    Read18 --> Done["Return Register Value"]

    sub:CodeSpace["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Call,Extract,Prep,Write18,Read18,Fail,Done default;
```
*Diagram 2: Shadow Register Access Flow mapping `MII_readShadowRegister18` logic steps.*

Sources: [libs/MII/mii.c:52-65](), [libs/MII/mii.c:168-198]()

---

# Page: NVRam Library

# NVRam Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ipxact/NVM.xml](ipxact/NVM.xml)
- [libs/NVRam/CMakeLists.txt](libs/NVRam/CMakeLists.txt)
- [libs/NVRam/EM100.c](libs/NVRam/EM100.c)
- [libs/NVRam/bitbang.c](libs/NVRam/bitbang.c)
- [libs/NVRam/include/EM100.h](libs/NVRam/include/EM100.h)
- [libs/NVRam/include/NVRam.h](libs/NVRam/include/NVRam.h)
- [libs/NVRam/nvm.c](libs/NVRam/nvm.c)
- [libs/NVRam/tests/CMakeLists.txt](libs/NVRam/tests/CMakeLists.txt)
- [libs/NVRam/tests/tests.cpp](libs/NVRam/tests/tests.cpp)
- [libs/printf/CMakeLists.txt](libs/printf/CMakeLists.txt)

</details>



## Purpose and Scope
The `NVRam` library (`libs/NVRam/`) provides hardware abstraction, multi-core software arbitration, read/write primitives, bitbang SPI protocol control, EM100 hardware emulator debugging support, and cyclic redundancy check (CRC) utilities for the BCM5719 non-volatile memory (NVM/SPI flash) subsystem [libs/NVRam/CMakeLists.txt:45-54](), [libs/NVRam/include/NVRam.h:44-80](). It supports host simulation, MIPS (Stage1 boot), and ARM Cortex-M3 (APE) build targets [libs/NVRam/CMakeLists.txt:57-73]().

---

## 1. Core Read/Write and Arbitration APIs
The core NVRam interface handles direct register interaction with the device's `NVM` block (defined in `ipxact/NVM.xml`) [ipxact/NVM.xml:1-101](). Because multiple execution contexts (Host, MIPS Stage1, and APE firmware) share access to the physical flash device, hardware-assisted software arbitration (`NVM.SoftwareArbitration`) is used to serialize requests [libs/NVRam/nvm.c:48-145]().

### Software Arbitration and Locks
- `NVRam_acquireLock()`: Asserts the request bit (`REQ`) in `NVM.SoftwareArbitration` and spins until the arbitration won bit (`WON`) is asserted by the hardware state machine [libs/NVRam/nvm.c:111-125]().
- `NVRam_releaseLock()`: Clears the current context's arbitration ownership by asserting the clear bit (`CLR`) [libs/NVRam/nvm.c:127-134]().
- `NVRam_releaseAllLocks()`: Forcefully clears all four software arbitration locks (`ReqClr0` through `ReqClr3`) [libs/NVRam/nvm.c:136-145]().

### Read and Write Operations
- `NVRam_readWord(uint32_t address)` / `NVRam_read(...)`: Executes word reads by configuring `NVM.Addr` and `NVM.Command` with `First`, `Last`, and `Doit` control flags, then waiting for `NVM.Command.bits.Done` [libs/NVRam/nvm.c:152-221]().
- `NVRam_writeWord(uint32_t address, uint32_t data)` / `NVRam_write(...)`: Validates whether the target address already matches the requested data before issuing write commands with the `Wr` and `Doit` bits set [libs/NVRam/nvm.c:223-247]().

```mermaid
graph TD
    A["NVRam_acquireLock"] --> B["NVM.SoftwareArbitration.bits.REQ = 1"]
    B --> C{{"NVM.SoftwareArbitration.bits.WON == 1?"}}
    C -- "No" --> C
    C -- "Yes" --> D["Lock Acquired"]
    D --> E["NVRam_readWord / NVRam_writeWord"]
    E --> F["NVRam_releaseLock"]
    F --> G["NVM.SoftwareArbitration.bits.CLR = 1"]

    subgraph "Code Entities"
        A
        B
        C
        D
        E
        F
        G
    end
```
*Sources: [libs/NVRam/nvm.c:111-145](), [libs/NVRam/nvm.c:178-239](), [libs/NVRam/include/NVRam.h:49-58]() *

---

## 2. Bitbang SPI Mode and Protocol Emulation
When direct hardware flash state machines are insufficient or custom SPI transaction sequences are required, the library provides a bitbang SPI layer (`libs/NVRam/bitbang.c`) [libs/NVRam/bitbang.c:1-213]().

### Key Bitbang Functions
- `NVRam_sendBytes(const uint8_t bytes[], uint32_t num_bytes)`: Acquires the NVRam software lock, sets `NvmCfg1.bits.BitbangMode = 1`, configures GPIO overrides in `NVM.Addr` to drive `SCLK`, `CSb`, and `SI` (MOSI) lines directly, and clocks out bytes serially [libs/NVRam/bitbang.c:100-144]().
- `NVRam_sendAndGetBytes(...)`: Simultaneously transmits command/data bytes while sampling input bits from `NVM.Read.bits.SOInputValue` [libs/NVRam/bitbang.c:71-98](), [libs/NVRam/bitbang.c:146-191]().
- `NVRam_bitbang_readWord(uint32_t address)`: Constructs raw SPI read instructions (such as `0x03` read commands for AT45DB-family flashes) over the bitbang interface [libs/NVRam/bitbang.c:193-212]().

```mermaid
graph TD
    H1["NVRam_sendBytes"] --> H2["NVRam_acquireLock"]
    H2 --> H3["NVRam_enable"]
    H3 --> H4["NVM.NvmCfg1.bits.BitbangMode = 1"]
    H4 --> H5["NVRAM_sendByte"]
    H5 --> H6["NVM.Write.r32 SCLK/SI toggling"]
    H6 --> H7["Restore NvmCfg1"]
    H7 --> H8["NVRam_disable"]
    H8 --> H9["NVRam_releaseLock"]

    subgraph "Code Entities"
        H1
        H2
        H3
        H4
        H5
        H6
        H7
        H8
        H9
    end
```
*Sources: [libs/NVRam/bitbang.c:48-191](), [libs/NVRam/include/NVRam.h:70-78]() *

---

## 3. EM100 Debug Support
The EM100 library (`libs/NVRam/EM100.c`) leverages the bitbang SPI mechanisms to stream console logging data out through the SPI flash interface to a connected LeCroy/Teledyne EM100 emulator [libs/NVRam/EM100.c:45-136](), [libs/NVRam/include/EM100.h:45-55]().

- `NVRam_EM100_putchar(char c)`: Buffers characters into `gEM100Packet` until a newline character (`\n`) is encountered or the buffer reaches `EM100_MAX_BUFFER_LEN`. It then dispatches the packet using `NVRam_sendBytes()` with command header `EM100_CONSOLE_WRITE_COMMAND` (`0x11`) and `EM100_CMD_WRITE_UFIFO` (`0xC0`) [libs/NVRam/EM100.c:57-113]().

*Sources: [libs/NVRam/EM100.c:1-136](), [libs/NVRam/include/EM100.h:1-57]() *

---

## 4. CRC and Build Configuration
- **CRC Utilities**: Provided via `NVRam_crc` for validating NVM configuration structures and firmware image integrity [libs/NVRam/include/NVRam.h:66-68]().
- **CMake Integration**: The library builds target-specific archives (`NVRam`, `NVRam-mips`, `NVRam-arm`) through `libs/NVRam/CMakeLists.txt`, automatically applying endianness definitions (`ADD_ENDIANNESS_DEFINES`) [libs/NVRam/CMakeLists.txt:45-73]().

*Sources: [libs/NVRam/CMakeLists.txt:1-76](), [libs/NVRam/include/NVRam.h:64-68]() *

---

## 5. Unit Testing & Simulation Binding
The NVRam library includes a comprehensive host-side unit test suite (`libs/NVRam/tests/tests.cpp`) built with Google Test [libs/NVRam/tests/tests.cpp:45-145](), [libs/NVRam/tests/CMakeLists.txt:45-53]().

- `NVRamTests`: A Google Test test fixture that installs a custom write callback onto `NVM.SoftwareArbitration.r32` to simulate hardware priority encoding, arbitration lock acquisition, and clearance behavior during unit tests [libs/NVRam/tests/tests.cpp:53-106]().
- Test cases such as `NVRam_acquireLock`, `NVRam_releaseAllLocks`, and `NVRam_releaseAllLocks_allReqs` verify multi-master lock contention handling [libs/NVRam/tests/tests.cpp:108-142]().

*Sources: [libs/NVRam/tests/tests.cpp:1-145](), [libs/NVRam/tests/CMakeLists.txt:1-53]() *

---

# Page: APE Shared Memory & Console Libraries

# APE Shared Memory & Console Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [cmake/clang-format.cmake](cmake/clang-format.cmake)
- [include/banned.h](include/banned.h)
- [libs/APE/ape.c](libs/APE/ape.c)
- [libs/APE/include/APE.h](libs/APE/include/APE.h)
- [libs/Compress/compress.c](libs/Compress/compress.c)
- [libs/Compress/decompress.c](libs/Compress/decompress.c)
- [libs/Compress/include/Compress.h](libs/Compress/include/Compress.h)
- [libs/NCSI/tests/tests.cpp](libs/NCSI/tests/tests.cpp)
- [libs/Timer/include/Timer.h](libs/Timer/include/Timer.h)
- [libs/Timer/timer.c](libs/Timer/timer.c)
- [libs/printf/ape_console.h](libs/printf/ape_console.h)
- [libs/printf/ape_putchar.c](libs/printf/ape_putchar.c)
- [libs/printf/em100_putchar.c](libs/printf/em100_putchar.c)
- [libs/printf/em100_putchar.h](libs/printf/em100_putchar.h)
- [libs/printf/mips_putchar.c](libs/printf/mips_putchar.c)
- [libs/printf/printf.c](libs/printf/printf.c)
- [libs/printf/printf.h](libs/printf/printf.h)

</details>



## Purpose and Scope
This document provides full technical detail on the support libraries housed under `libs/` for the BCM5719 firmware project. Specifically, it covers APE shared memory and peripheral locking helpers (`libs/APE/ape.c`), console printing backends (`libs/printf/`), high-resolution and tick-based timing functions (`libs/Timer/`), compression and decompression routines (`libs/Compress/`), and compile-time security filters (`include/banned.h`). These libraries are shared across the ARM Cortex-M3 APE firmware and the MIPS Stage1 bootcode.

Sources: [`libs/APE/ape.c:1-176]()`, [`libs/printf/ape_putchar.c:1-110]()`, [`libs/Timer/timer.c:1-95]()`, [`libs/Compress/decompress.c:1-165]()`

---

## 1. APE Shared Memory and Locking (`libs/APE/ape.c`)

To coordinate access to shared hardware resources (such as PHYs, GPIOs, and memory spaces) between the MIPS host/bootcode and the ARM APE processor, the firmware utilizes hardware-backed lock registers exposed via the `APE_PERI` block. 

The API provides mutual exclusion via request-and-grant polling loops:
* `APE_aquireLock(void)`: Selects the appropriate PHY lock register based on the active function number (`DEVICE.Status.bits.FunctionNumber`), asserts the request bit depending on compilation architecture (`__arm__` for APE, or bootcode otherwise), and spins until the grant register matches the request [libs/APE/ape.c:50-96]().
* `APE_releaseLock(void)`: Clears the lock grant request for the current PHY function [libs/APE/ape.c:98-128]().
* `APE_aquireMemLock(void)` / `APE_releaseMemLock(void)`: Acquires and releases global shared memory locks via `APE_PERI.PerLockRequestMem` and `APE_PERI.PerLockGrantMem` [libs/APE/ape.c:130-159]().
* `APE_releaseAllLocks(void)`: Forcefully clears all peripheral, memory, and PHY locks from the GRC down to individual ports [libs/APE/ape.c:161-175]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        A[APE_aquireLock] --> B{Determine Function Number}
        B -->|Function 0-3| C[Set APE_PERI.PerLockRequestPhyX]
        C --> D[Spin until PerLockRequestPhyX == PerLockGrantPhyX]
        D --> E[Lock Acquired]
        
        F[APE_releaseLock] --> G[Clear APE_PERI.PerLockGrantPhyX]
        
        H[APE_aquireMemLock] --> I[Set APE_PERI.PerLockRequestMem]
        I --> J[Spin until PerLockRequestMem == PerLockGrantMem]
        J --> K[Memory Lock Acquired]
    end
```

Sources: [`libs/APE/ape.c:50-175]()`, [`libs/APE/include/APE.h:45-58]()`

---

## 2. Console and Printf Backends (`libs/printf/`)

The firmware implements a lightweight, reentrant, thread-safe `printf` engine (derived from Marco Paland's tiny printf) coupled with multiple output routing backends:

* **APE Console (`libs/printf/ape_putchar.c`)**: Implements `_putchar` which invokes `ape_putchar` targeting both primary (`SHM`) and secondary (`SHM1`) shared memory console buffers. Characters are written byte-by-byte into `RcpuPrintfBuffer` words, updating `RcpuWritePointer` with automatic wrap-around [libs/printf/ape_putchar.c:84-109](). `reset_ape_console` validates pointer bounds and resets malformed indices [libs/printf/ape_putchar.c:50-81]().
* **EM100 Console (`libs/printf/em100_putchar.c`)**: Directs character streams to the Dediprog EM100 SPI emulator via `NVRam_EM100_putchar` [libs/printf/em100_putchar.c:48-61]().
* **MIPS Console (`libs/printf/mips_putchar.c`)**: Provides bootcode-side character output routing.

```mermaid
graph TD
    subcode["Code Entity Space"]
        PF[_putchar] --> AP1[ape_putchar to SHM]
        PF --> AP2[ape_putchar to SHM1]
        AP1 --> WP[Update RcpuWritePointer & RcpuPrintfBuffer]
        AP2 --> WP
        EM[em100_putchar] --> NVI[NVRam_EM100_putchar]
    end
```

Sources: [`libs/printf/ape_putchar.c:50-110]()`, [`libs/printf/em100_putchar.c:48-61]()`, [`libs/printf/printf.c:1-167]()`

---

## 3. Timer Library (`libs/Timer/`)

The Timer library abstracts hardware tick counters maintained by the APE hardware block, offering multi-granularity tick extraction and delay primitives.

Key functions defined in `libs/Timer/include/Timer.h` and implemented in `libs/Timer/timer.c`:
* `Timer_getCurrentTime10Hz(void)` / `Timer_didTimeElapsed10Hz(...)`: Operates on `APE.Tick10hz` [libs/Timer/timer.c:57-65]().
* `Timer_getCurrentTime1KHz(void)` / `Timer_didTimeElapsed1KHz(...)`: Operates on `APE.Tick1khz` [libs/Timer/timer.c:67-75]().
* `Timer_getCurrentTime1MHz(void)` / `Timer_didTimeElapsed1MHz(...)`: Operates on `APE.Tick1mhz` [libs/Timer/timer.c:77-85]().
* `Timer_delayMs(uint32_t milliseconds)`: Implements a busy-wait delay loop checking the 1KHz tick delta [libs/Timer/timer.c:87-94]().

Sources: [`libs/Timer/timer.c:57-94]()`, [`libs/Timer/include/Timer.h:44-121]()`

---

## 4. Compression and Decompression Library (`libs/Compress/`)

For handling compressed APE firmware payloads or metadata blocks, the codebase embeds an LZSS compression/decompression implementation:
* **Decompression (`libs/Compress/decompress.c`)**: Initialises a 2048-byte sliding dictionary pre-filled with initialization bytes (`DICTIONARY_INIT_0x20` and `DICTIONARY_INIT_0x00`). Parses control bits to determine whether incoming stream tokens represent literal bytes or sliding-window dictionary references (`offset` and `length`), reconstructing the original buffer [libs/Compress/decompress.c:56-164]().
* **Compression (`libs/Compress/compress.c`)**: Utilizes a binary search tree structure (`compressor_state` with `lson`, `rson`, and `parent` arrays) to discover longest matches within a sliding window of size `N = 2048` and maximum match length `F = 34` [libs/Compress/compress.c:56-152]().

Sources: [`libs/Compress/decompress.c:56-164]()`, [`libs/Compress/compress.c:56-237]()`, [`libs/Compress/include/Compress.h:1-50]()`

---

## 5. Security and Compilation Guards (`include/banned.h`)

The `include/banned.h` header enforces secure coding standards across the firmware build. By redefining dangerous or non-reentrant standard library functions (such as `strcpy`, `sprintf`, `malloc`, etc.) to compile-time errors or warnings, it ensures that embedded components maintain strict memory safety and deterministic execution profiles suitable for constrained APE runtime environments.

Sources: [`include/banned.h:1-50]()`

---

# Page: Third-Party Libraries (elfio, OptParse, googletest)

# Third-Party Libraries (elfio, OptParse, googletest)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/OptParse/CMakeLists.txt](libs/OptParse/CMakeLists.txt)
- [libs/elfio/elfio/elfio.hpp](libs/elfio/elfio/elfio.hpp)

</details>



## Purpose and Scope
This page details the vendored third-party dependencies utilized by the host-side utilities, conversion tools, and unit test suites in the `meklort/bcm5719-fw` repository. These libraries provide essential capabilities such as ELF file parsing and manipulation (`elfio`), command-line option parsing (`OptParse`), and unit testing (`googletest`). Because firmware components run on bare-metal MIPS (Stage1) and ARM Cortex-M3 (APE) cores, these third-party libraries are compiled exclusively for the host environment and test harnesses.

---

## 1. ELFIO (ELF Binary Manipulation)

`elfio` is a header-only C++ library used for reading, modifying, and generating files in ELF (Executable and Linkable Format) format. Within the codebase, it is integrated to allow host tools to inspect and translate firmware binaries (such as converting ELF sections into flat binaries or embedding symbols for APE boot images).

The core `elfio` class is defined in `libs/elfio/elfio/elfio.hpp`, which provides methods to load and save streams, manage sections and segments, and inspect ELF headers [libs/elfio/elfio/elfio.hpp:74-193]().

### Key Data Structures and Functions
* `ELFIO::elfio`: The primary class managing ELF header metadata, sections, and segments [libs/elfio/elfio/elfio.hpp:74-89]().
* `load(std::istream &stream)`: Parses an incoming ELF stream, validating magic bytes (`EI_MAG0` through `EI_MAG3`), class (`ELFCLASS32`/`ELFCLASS64`), and data encoding before populating headers and sections [libs/elfio/elfio/elfio.hpp:113-147]().
* `save(std::ostream &stream)`: Calculates segment alignments, layout configurations, and serializes the modified ELF structure back to an output stream [libs/elfio/elfio/elfio.hpp:162-193]().

Sources:
- `libs/elfio/elfio/elfio.hpp`

---

## 2. OptParse (Command-Line Option Parsing)

`OptParse` (`cpp-optparse`) is a lightweight C++ port of Python's `optparse` command-line parsing library. It is used extensively by host-side utilities (such as flashing and debugging tools) to handle command-line arguments, flags, and option validation in a standardized way.

The library is integrated into the build system via its CMake configuration [libs/OptParse/CMakeLists.txt:45-49](), which compiles `cpp-optparse/OptionParser.cpp` and exposes `cpp-optparse/OptionParser.h` as a public include directory for host targets.

### Integration Details
* Target Definition: Defined as a static host library (`add_library(${PROJECT_NAME} STATIC ...)`) [libs/OptParse/CMakeLists.txt:48]().
* Include Paths: Exposes `cpp-optparse` via `target_include_directories` [libs/OptParse/CMakeLists.txt:49]().

Sources:
- `libs/OptParse/CMakeLists.txt`

---

## 3. GoogleTest (Testing Framework)

`googletest` serves as the underlying C++ unit testing framework for verifying host-side libraries, register wrappers, NVRAM routines, and hardware abstraction layer (HAL) behaviors. 

Because the BCM5719 firmware codebase simulates hardware registers on the host via C++ wrapper templates and HAL bindings, `googletest` allows developers to run automated regression tests against state machines, packet handling logic (such as NC-SI protocol parsing), and storage/CRC utilities without physical hardware present.

Sources:
- Project test suites and CMake configurations.

---

## 4. Host Tool and Test Integration Architecture

The following diagrams illustrate how third-party libraries are consumed by host utilities and testing frameworks within the build system.

### Diagram 1: Host Tool Dependency Architecture

```mermaid
graph TD
  subgraph "Host Environment"
    A["OptParse"] --> B["Host Utilities (utils/)"]
    C["elfio"] --> B
    B --> D["bcmflash"]
    B --> E["elf2ape / bcmregtool"]
  end

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources:
- `libs/OptParse/CMakeLists.txt`
- `libs/elfio/elfio/elfio.hpp`

### Diagram 2: Test Framework Architecture

```mermaid
graph TD
  subgraph "Testing Pipeline"
    F["googletest"] --> G["Unit Test Binaries"]
    H["HAL / Simulator"] --> G
    I["Support Libraries (NVRam, MII, APE)"] --> G
  end

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources:
- `libs/OptParse/CMakeLists.txt`
- `libs/elfio/elfio/elfio.hpp`

---

# Page: Hardware Register Definitions & IP-XACT

# Hardware Register Definitions & IP-XACT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bcm5719_GEN.h](include/bcm5719_GEN.h)
- [ipxact/APE.xml](ipxact/APE.xml)
- [ipxact/FILTERS.xml](ipxact/FILTERS.xml)
- [ipxact/bcm5719.xml](ipxact/bcm5719.xml)
- [ipxact/regen.sh](ipxact/regen.sh)
- [libs/bcm5719/APE_sym.s](libs/bcm5719/APE_sym.s)
- [simulator/bcm5719_GEN.cpp](simulator/bcm5719_GEN.cpp)
- [simulator/bcm5719_GEN_sim.cpp](simulator/bcm5719_GEN_sim.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of how the BCM5719 firmware codebase defines and interacts with hardware registers, peripheral memory maps, and shared communication structures. The single source of truth for all register layouts, bitfields, offsets, and enumerations is a collection of Accellera IP-XACT XML component files located in the `ipxact/` directory [ipxact/regen.sh:1-63](). Through a custom generation script, these XML definitions are translated into C headers for firmware, C++ register wrappers for the host simulator, assembly symbol definitions for linkers, and simulation binding files [ipxact/regen.sh:1-63]().

For deep technical details, memory offset calculations, and register bitfield breakdowns, please refer to the child pages:
- [DEVICE and GEN Register Blocks](#5.1)
- [APE, APE_PERI, NVIC and Filters Registers](#5.2)
- [Shared Memory (SHM) and Channels](#5.3)
- [Header Regeneration Pipeline](#5.4)

---

## 5.1 DEVICE and GEN Register Blocks

The `DEVICE` register blocks correspond to core PCI function control registers, MAC/EMAC configuration, and physical layer interface controls located across functional blocks (`DEVICE`, `DEVICE1`, `DEVICE2`, `DEVICE3`). The `GEN` (General Communication) block resides at base address `0xB50` and provides essential mailboxes, bootcode ready signatures, and driver state exchange fields [ipxact/bcm5719.xml:9-40](), [include/bcm5719_GEN.h:82-82]().

The GEN block defines key synchronization mailboxes such as `GEN_FW_MBOX` (firmware ready signature `0xB49A89AB`) and `GEN_DATA_SIG` (driver ready state `0x4B657654` and error codes like `0xBAD0000`) [ipxact/bcm5719.xml:21-68](), [include/bcm5719_GEN.h:85-141](). These registers allow Stage1 bootcode, APE management firmware, and host drivers to coordinate state transitions without race conditions.

For details, see [DEVICE and GEN Register Blocks](#5.1).

Sources: `ipxact/bcm5719.xml`, `include/bcm5719_GEN.h`, `simulator/bcm5719_GEN_sim.cpp`

---

## 5.2 APE, APE_PERI, NVIC and Filters Registers

The ARM Cortex-M3 APE (Alternate Processor Engine) core relies on a dedicated set of control, peripheral, and interrupt management registers. These include the ARM Nested Vectored Interrupt Controller (`NVIC` at `0xE000E000`), APE core configuration (`APE` at `0x60200000`), APE peripherals (`APE_PERI` at `0x60240000`), and hardware packet `FILTERS` blocks (`FILTERS0` through `FILTERS3`) [libs/bcm5719/APE_sym.s:45-143](), [ipxact/APE.xml:8-61]().

Additionally, network packet input and output window buffers (`RX_PORT0` through `RX_PORT3` at `0xA0000000`, and `TX_PORT0` through `TX_PORT3` at `0xA0020000`) provide memory-mapped windows through which frames are routed between physical ports and management firmware [libs/bcm5719/APE_sym.s:89-119](), [ipxact/APE.xml:62-125]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["NVIC"] --> B["ipxact/APE.xml"]
        C["APE"] --> B
        D["APE_PERI"] --> B
        E["FILTERS0"] --> F["ipxact/FILTERS.xml"]
        G["RX_PORT0"] --> B
        H["TX_PORT0"] --> B
    end
    
    subgraph "Natural Language Space"
        I["Interrupt Controller"] --> A
        J["APE Core Registers"] --> C
        K["Packet Filtering Rules"] --> E
        L["Network RX/TX Windows"] --> G
    end
```
*Figure 1: Mapping APE peripheral entities from IP-XACT XML specifications.*

Sources: `ipxact/APE.xml`, `ipxact/FILTERS.xml`, `libs/bcm5719/APE_sym.s`

For details, see [APE, APE_PERI, NVIC and Filters Registers](#5.2).

---

## 5.3 Shared Memory (SHM) and Channels

Shared memory (`SHM`) blocks facilitate inter-processor communication between the MIPS bootcode, the ARM APE processor, and the host driver. The main SHM regions (`SHM`, `SHM1`, `SHM2`, `SHM3`) are accompanied by per-channel communication blocks (`SHM_CHANNEL0` through `SHM_CHANNEL3`) located in the `0x60220000` memory window [libs/bcm5719/APE_sym.s:57-76](), [libs/bcm5719/APE_sym.s:145-155]().

These structures house handshake flags, configuration parameters, and status indicators that define driver-firmware interaction contracts.

For details, see [Shared Memory (SHM) and Channels](#5.3).

Sources: `libs/bcm5719/APE_sym.s`

---

## 5.4 Header Regeneration Pipeline

The build system relies on an automated regeneration pipeline managed by `ipxact/regen.sh`. This script invokes an external IP-XACT tool (`ipxact`) to process XML component files (`bcm5719.xml`, `APE_xml`, `DEVICE.xml`, `SHM.xml`, `NVM.xml`, `FILTERS.xml`, `NVIC.xml`) and produce output headers, simulator binding source files (`.cpp`), and assembly symbol tables (`bcm5719_sym.s`, `APE_sym.s`) [ipxact/regen.sh:1-63]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["ipxact/regen.sh"] --> XML["ipxact/*.xml"]
        XML --> H["include/bcm5719_*.h"]
        XML --> CPP["simulator/*_sim.cpp"]
        XML --> ASM["libs/bcm5719/*_sym.s"]
    end

    subgraph "Natural Language Space"
        T1["Regeneration Pipeline"] --> S1
        T2["Register Component XMLs"] --> XML
        T3["C Header Outputs"] --> H
        T4["Simulator Bindings"] --> CPP
        T5["Assembly Symbol Stubs"] --> ASM
    end
```
*Figure 2: The IP-XACT header regeneration pipeline linking XML definitions to firmware headers and simulator code.*

Sources: `ipxact/regen.sh`, `ipxact/bcm5719.xml`, `ipxact/APE.xml`

For details, see [Header Regeneration Pipeline](#5.4).

---

# Page: DEVICE and GEN Register Blocks

# DEVICE and Gene Register Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/APE_DEVICE.h](include/APE_DEVICE.h)
- [include/APE_DEVICE1.h](include/APE_DEVICE1.h)
- [include/APE_DEVICE2.h](include/APE_DEVICE2.h)
- [include/APE_DEVICE3.h](include/APE_DEVICE3.h)
- [include/bcm5719_BOOTCODE.h](include/bcm5719_BOOTCODE.h)
- [include/bcm5719_DEVICE.h](include/bcm5719_DEVICE.h)
- [include/bcm5719_GEN.h](include/bcm5719_GEN.h)
- [include/bcm5719_RXMBUF.h](include/bcm5719_RXMBUF.h)
- [include/bcm5719_SDBCACHE.h](include/bcm5719_SDBCACHE.h)
- [include/bcm5719_TXMBUF.h](include/bcm5719_TXMBUF.h)
- [ipxact/DEVICE.xml](ipxact/DEVICE.xml)
- [ipxact/bcm5719.xml](ipxact/bcm5719.xml)
- [simulator/bcm5719_DEVICE.cpp](simulator/bcm5719_DEVICE.cpp)
- [simulator/bcm5719_DEVICE_sim.cpp](simulator/bcm5719_DEVICE_sim.cpp)
- [simulator/bcm5719_GEN.cpp](simulator/bcm5719_GEN.cpp)
- [simulator/bcm5719_GEN_sim.cpp](simulator/bcm5719_GEN_sim.cpp)

</details>



## Purpose and Scope

This page documents the `DEVICE` and `GEN` (General Communication) hardware register blocks for the BCM5719 firmware project. These blocks form the foundation of host-to-NIC and inter-processor communication, memory mapping, device configuration, and mailbox handshakes. The definitions are programmatically generated from IP-XACT XML specifications into C headers (`bcm5719_DEVICE.h`, `bcm5719_GEN.h`, and function-specific `APE_DEVICE*.h` files) supporting both bare-metal firmware execution and host-side C++ simulation.

---

## 1. DEVICE Register Block and Base Addresses

The `DEVICE` register block governs core PCIe target interfaces, host control settings, indirect register/memory access windows, and MAC/PHY status controls. Depending on the processor context (MIPS bootcode/firmware vs. APE Cortex-M3 firmware across multiple PCIe functions), the base address of the `DEVICE` block varies.

### Memory Map and Base Addresses

| Context / Processor | Base Address Macro | Address Range | Description |
| :--- | :--- | :--- | :--- |
| MIPS View | `REG_DEVICE_BASE` [include/bcm5719_DEVICE.h:82]() | `0xC0000000 - 0xC0007FFF` [ipxact/DEVICE.xml:8]() | MIPS direct access device registers |
| APE Function 0 | `REG_DEVICE_BASE` [include/APE_DEVICE.h:82]() | `0xA0040000 - 0xA0047FFF` [ipxact/DEVICE.xml:9]() | APE view of Function 0 device registers |
| APE Function 1 | `REG_DEVICE1_BASE` [include/APE_DEVICE1.h:83]() | `0xA0050000 - 0xA0057FFF` [ipxact/DEVICE.xml:10]() | APE view of Function 1 device registers |
| APE Function 2 | `REG_DEVICE2_BASE` [include/APE_DEVICE2.h:83]() | `0xA0060000 - 0xA0067FFF` [ipxact/DEVICE.xml:11]() | APE view of Function 2 device registers |
| APE Function 3 | `REG_DEVICE3_BASE` [include/APE_DEVICE3.h:83]() | `0xA0070000 - 0xA0077FFF` [ipxact/DEVICE.xml:12]() | APE view of Function 3 device registers |

### Key Control Registers

- **Miscellaneous Host Control (`MISCELLANEOUS_HOST_CONTROL`)**: Located at offset `0x68` from the device base [include/bcm5719_DEVICE.h:85] (`0xC0000068` for MIPS [include/bcm5719_DEVICE.h:85], `0xA0040068` for APE function 0 [include/APE_DEVICE.h:85]). Manages interrupt clearing, masking, endian byte/word swapping, and indirect access enablement [ipxact/DEVICE.xml:33-87].
- **Register and Memory Windows (`REGISTER_BASE`, `MEMORY_BASE`, `REGISTER_DATA`)**: Facilitate indirect addressing models for accessing internal controller memories and auxiliary registers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MIPS Core Bus"] -->|Accesses| B["Device Registers"]
        C["APE Cortex-M3 Bus"] -->|Accesses| D["Function-Specific APE Device Blocks"]
    end

    subgraph "Code Entity Space"
        B -->|"REG_DEVICE_BASE (0xC0000000)"| E["include/bcm5719_DEVICE.h"]
        D -->|"REG_DEVICE_BASE (0xA0040000)"| F["include/APE_DEVICE.h"]
        D -->|"REG_DEVICE1_BASE (0xA0050000)"| G["include/APE_DEVICE1.h"]
        D -->|"REG_DEVICE2_BASE (0xA0060000)"| H["include/APE_DEVICE2.h"]
        D -->|"REG_DEVICE3_BASE (0xA0070000)"| I["include/APE_DEVICE3.h"]
    end
```

Sources: `include/bcm5719_DEVICE.h`, `include/APE_DEVICE.h`, `include/APE_DEVICE1.h`, `include/APE_DEVICE2.h`, `include/APE_DEVICE3.h`, `ipxact/DEVICE.xml`

---

## 2. GEN Register Block and Mailboxes

The General Communication (`GEN`) register block is mapped at base address `0xB50` (`REG_GEN_BASE`) [include/bcm5719_GEN.h:82] and spans up to offset `0xFFF` [ipxact/bcm5719.xml:8]. It acts as the primary synchronization conduit between bootcode, firmware stages, and host drivers.

### GEN Registers and Mailbox Layout

| Register Name | Offset | Macro Definition | Description / Enumerated Values |
| :--- | :--- | :--- | :--- |
| `GEN_FW_MBOX` | `0x0` [ipxact/bcm5719.xml:23]() | `REG_GEN_GEN_FW_MBOX` [include/bcm5719_GEN.h:85]() | Firmware Mailbox. `0xB49A89AB` indicates **Bootcode Ready** [ipxact/bcm5719.xml:36] |
| `GEN_DATA_SIG` | `0x4` [ipxact/bcm5719.xml:44]() | `REG_GEN_GEN_DATA_SIG` [include/bcm5719_GEN.h:133]() | Data Signature / Status. `0x4B657654` (**Driver Ready**), `0xBAD0000` (**Stage2 Magic Invalid**), `0xBAD0001` (**Stage2 CRC Invalid**) [ipxact/bcm5719.xml:56-65] |
| `GEN_CFG` | `0x8` [ipxact/bcm5719.xml:73]() | *N/A* | General Configuration (LED Mode, PHY Type) [ipxact/bcm5719.xml:78-100] |

```mermaid
graph TD
    subgraph "Natural Language Space"
        HN["Host Driver / Bootcode"] -->|Writes Signature| MB["GEN Mailbox Registers"]
        MB -->|Reads State| FW["Stage1 / Stage2 Firmware"]
    end

    subgraph "Code Entity Space"
        MB -->|"REG_GEN_GEN_FW_MBOX (0xB50)"| G1["include/bcm5719_GEN.h"]
        MB -->|"REG_GEN_GEN_DATA_SIG (0xB54)"| G2["include/bcm5719_GEN.h"]
        G1 -->|Enum| E1["GEN_GEN_FW_MBOX_MBOX_BOOTCODERESADY (0xB49A89AB)"]
        G2 -->|Enum| E2["GEN_GEN_DATA_SIG_SIG_DRIVERREADY (0x4B657654)"]
    end
```

Sources: `include/bcm5719_GEN.h`, `ipxact/bcm5719.xml`

---

## 3. Simulator Integration and CXXRegister Wrappers

When compiled under the host simulator (`CXX_SIMULATOR`), register definitions switch from standard volatile pointers to C++ wrapper objects (`CXXRegister`) defined in `CXXRegister.h`. This allows interception of read and write operations via callback functions [simulator/bcm5719_DEVICE_sim.cpp:49-57].

### Initialization Flow

- **Device Simulation Initialization**: `init_bcm5719_DEVICE_sim()` assigns custom read/write callback hooks (`DEVICE.mIndexReadCallback`, `DEVICE.mIndexWriteCallback`) to the register structures [simulator/bcm5719_DEVICE_sim.cpp:53-57].
- **Register Binding**: Individual fields such as `MiscellaneousHostControl` and `PciState` install callback handlers across their respective memory regions [simulator/bcm5719_DEVICE_sim.cpp:66-76].

Sources: `include/bcm5719_DEVICE.h`, `include/bcm5719_GEN.h`, `simulator/bcm5719_DEVICE_sim.cpp`

---

# Page: APE, APE_PERI, NVIC and Filters Registers

# APE, APE_PERI, NVIC and Filters Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/APE_APE.h](include/APE_APE.h)
- [include/APE_APE_PERI.h](include/APE_APE_PERI.h)
- [include/APE_FILTERS0.h](include/APE_FILTERS0.h)
- [include/APE_FILTERS1.h](include/APE_FILTERS1.h)
- [include/APE_FILTERS2.h](include/APE_FILTERS2.h)
- [include/APE_FILTERS3.h](include/APE_FILTERS3.h)
- [include/APE_NVIC.h](include/APE_NVIC.h)
- [include/APE_RX_PORT0.h](include/APE_RX_PORT0.h)
- [include/APE_RX_PORT1.h](include/APE_RX_PORT1.h)
- [include/APE_RX_PORT2.h](include/APE_RX_PORT2.h)
- [include/APE_RX_PORT3.h](include/APE_RX_PORT3.h)
- [include/APE_TX_PORT0.h](include/APE_TX_PORT0.h)
- [include/APE_TX_PORT1.h](include/APE_TX_PORT1.h)
- [include/APE_TX_PORT2.h](include/APE_TX_PORT2.h)
- [include/APE_TX_PORT3.h](include/APE_TX_PORT3.h)
- [include/bcm5719_APE.h](include/bcm5719_APE.h)
- [include/bcm5719_APE_PERI.h](include/bcm5719_APE_PERI.h)
- [ipxact/APE_component.xml](ipxact/APE_component.xml)
- [ipxact/NVIC.xml](ipxact/NVIC.xml)
- [simulator/APE_NVIC.cpp](simulator/APE_NVIC.cpp)
- [simulator/APE_NVIC_sim.cpp](simulator/APE_NVIC_sim.cpp)

</details>



## Purpose and Scope
This page details the hardware register blocks associated with the Attached Processor Engine (APE) core, APE peripherals (`APE_PERI`), the ARM Cortex-M3 Nested Vectored Interrupt Controller (`NVIC`), packet classification and management filters (`FILTERS0` through `FILTERS3`), and the network Receive/Transmit port window bindings (`RX_PORT` / `TX_PORT` for functions 0–3). These register maps form the interface through which the APE firmware manages out-of-band networking, NC-SI protocol handling, and BMC packet routing on BCM5719 controllers.

Sources: [`include/bcm5719_APE.h:1-50`(), `include/bcm5719_APE_PERI.h:1-50`(), `include/APE_NVIC.h:1-50`(), `include/APE_FILTERS0.h:1-50`()]

---

## 1. APE Core and Peripheral Register Maps

The APE core and its associated peripheral block reside at designated memory-mapped input/output (MMIO) regions. Depending on the build target (firmware execution context vs. host simulator), base addresses point to either direct device windows or simulated spaces.

* **APE Core Base (`REG_APE_BASE`)**: `0xc0010000` (Device) / `0x60200000` (Simulator) `[include/bcm5719_APE.h:82-83](), [include/APE_APE.h:82-83]()`
* **APE Peripheral Base (`REG_APE_PERI_BASE`)**: `0xc0018000` (Device) / `0x60240000` (Simulator) `[include/bcm5719_APE_PERI.h:82-83](), [include/APE_APE_PERI.h:82-83]()`

### Core Mode Register (`REG_APE_MODE`)
The `MODE` register controls core-level operational states, including resets, halts, and channel enables.

| Bit Range | Field Name | Description |
| :--- | :--- | :--- |
| `0` | `Reset` | Used to reset the APE block (`APE_MODE_RESET`) `[ipxact/APE_component.xml:29-34]()`. |
| `1` | `Halt` | Halts the APE core when set (`APE_MODE_HALT`) `[ipxact/APE_component.xml:36-41]()`. |
| `2` | `Fast Boot` | Boots from RAM instead of NVM (`APE_MODE_FAST_BOOT`) `[ipxact/APE_component.xml:43-48]()`. |
| `5` | `Event 1` | Signals the APE that a host event is ready in Shared Memory (`APE_MODE_EVENT_1`) `[ipxact/APE_component.xml:57-62]()`. |
| `14` | `Channel 0 Enable` | Enables channel 0 operation (`APE_MODE_CHANNEL_0_ENABLE`) `[ipxact/APE_component.xml:92-97]()`. |
| `15` | `Channel 2 Enable` | Enables channel 2 operation (`APE_MODE_CHANNEL_2_ENABLE`) `[ipxact/APE_component.xml:98-103]()`. |

### Peripheral Status Registers
The peripheral map includes packet status conduits such as `REG_APE_PERI_BMC_TO_NC_RX_STATUS` (`0xc0018300`), which tracks packet reception flags between the BMC and the Network Controller (`NC`) `[include/bcm5719_APE_PERI.h:85-125]()`:
* `NEW` (Bit 0): New packet available.
* `BAD` (Bit 1): Packet error detected, invoking bad packet recovery routines.
* `PASSTHRU` (Bit 2): Pass-through mode active.
* `ENDOFFRAME` (Bit 6): End of frame indicator.

```mermaid
graph TD
    subgraph Code_Space["Code Entity Space"]
        A["REG_APE_BASE (0xc0010000)"] --> B["REG_APE_MODE"]
        C["REG_APE_PERI_BASE (0xc0018000)"] --> D["REG_APE_PERI_BMC_TO_NC_RX_STATUS"]
        B --> E["APE_MODE_RESET"]
        B --> F["APE_MODE_HALT"]
        D --> G["APE_PERI_BMC_TO_NC_RX_STATUS_NEW"]
    end
```

Sources: [`include/bcm5719_APE.h:82-137`(), `include/bcm5719_APE_PERI.h:82-125`(), `ipxact/APE_component.xml:21-117`()]

---

## 2. ARM Cortex-M3 NVIC (Nested Vectored Interrupt Controller)

The APE processor core integrates an ARM Cortex-M3 NVIC located at base address `0xe000e000` (`REG_NVIC_BASE`) `[include/APE_NVIC.h:82-83]()`. It handles internal exceptions, SysTick timing, and external peripheral interrupts.

### Key NVIC Registers
* **Interrupt Control Type (`REG_NVIC_INTERRUPT_CONTROL_TYPE`)** at offset `0x4`: Exposes the number of supported interrupt lines (`INTLINESNUM`) via enumeration values (`0 to 32`, `33 to 64`, `65 to 96`) `[include/APE_NVIC.h:85-130](), [ipxact/NVIC.xml:20-47]()`.
* **SysTick Control and Status (`REG_NVIC_SYSTICK_CONTROL_AND_STATUS`)** at offset `0x10`: Controls the internal SysTick timer via `ENABLE`, `TICKINT`, `CLKSOURCE`, and `COUNTFLAG` `[include/APE_NVIC.h:141-148](), [ipxact/NVIC.xml:50-84]()`.
* **SysTick Reload Value (`REG_NVIC_SYSTICK_RELOAD_VALUE`)** at offset `0x14`: Specifies the 24-bit reload countdown value (`RELOAD`) `[ipxact/NVIC.xml:86-98]()`.

### Simulation Bindings
In the host simulator environment, NVIC registers are instantiated and bound through `init_APE_NVIC()` and companion simulation handlers `[simulator/APE_NVIC.cpp:47-111]()`.

```mermaid
graph TD
    subgraph NVIC_Space["Code Entity Space: NVIC"]
        N1["REG_NVIC_BASE (0xe000e000)"] --> N2["REG_NVIC_INTERRUPT_CONTROL_TYPE"]
        N1 --> N3["REG_NVIC_SYSTICK_CONTROL_AND_STATUS"]
        N1 --> N4["REG_NVIC_SYSTICK_RELOAD_VALUE"]
        N2 --> N5["INTLINESNUM"]
        N3 --> N6["ENABLE / TICKINT / CLKSOURCE"]
        N4 --> N7["RELOAD"]
        N3 -.-> S["init_APE_NVIC()"]
    end
```

Sources: [`include/APE_NVIC.h:82-148`(), `ipxact/NVIC.xml:20-98`(), `simulator/APE_NVIC.cpp:47-111`()]

---

## 3. Management Packet Filters (`FILTERS0` - `FILTERS3`)

The management packet filter blocks (e.g., `FILTERS0` at base `0xa0048000`) configure packet parsing and rule matching for network traffic destined for management functions `[include/APE_FILTERS0.h:82-83]()`.

### Element Configuration Register (`REG_FILTERS0_ELEMENT_CONFIG`)
The configuration register establishes rule parameters across packet headers:

* **Rule Header Fields (`RULE_HEADER`)**:
  * `FILTERS_ELEMENT_CONFIG_RULE_HEADER_SOF` (`0x0`) — Start of Frame
  * `FILTERS_ELEMENT_CONFIG_RULE_HEADER_IP` (`0x1`) — IP Header
  * `FILTERS_ELEMENT_CONFIG_RULE_HEADER_TCP` (`0x2`) — TCP Header
  * `FILTERS_ELEMENT_CONFIG_RULE_HEADER_UDP` (`0x3`) — UDP Header
  * `FILTERS_ELEMENT_CONFIG_RULE_HEADER_ICMPV4` (`0x5`) / `ICMPV6` (`0x6`) / `VLAN` (`0x7`) `[include/APE_FILTERS0.h:94-105]()`.
* **Rule Operations (`RULE_OP`)**:
  * `EQ` (`0x0`), `NE` (`0x1`), `GT` (`0x2`), `LT` (`0x3`) `[include/APE_FILTERS0.h:107-114]()`.
* **Action Flags**:
  * `RULE_MAP` (Bit 24), `RULE_DISCARD` (Bit 25), `RULE_MASK` (Bit 26) `[include/APE_FILTERS0.h:116-127]()`.

Additional filter blocks are mapped in `APE_FILTERS1.h`, `APE_FILTERS2.h`, and `APE_FILTERS3.h`.

Sources: [`include/APE_FILTERS0.h:82-130`()]

---

## 4. RX and TX Network Port Windows (Port 0 - 3)

The APE firmware communicates with network ports through dedicated memory-mapped window blocks for receive (`RX_PORT0`–`3`) and transmit (`TX_PORT0`–`3`) paths.

### Transmit Port Windows
Each transmit port window occupies an 8KB (`8192` bytes) region enforced by static assertions in the headers:

```c
#define REG_TX_PORT3_BASE ((volatile void*)0xa0026000) /* TX to network port, function 3 */
_Static_assert(sizeof(TX_PORT_t) == 8192, "sizeof(TX_PORT_t) must be 8192");
```

| Port Index | Base Address | Header File Reference |
| :--- | :--- | :--- |
| **Port 0** | `0xa0020000` (implied) | `include/APE_TX_PORT0.h` |
| **Port 1** | `0xa0022000` | `include/APE_TX_PORT1.h` `[include/APE_TX_PORT1.h:83-84]()` |
| **Port 2** | `0xa0024000` | `include/APE_TX_PORT2.h` `[include/APE_TX_PORT2.h:83-84]()` |
| **Port 3** | `0xa0026000` | `include/APE_TX_PORT3.h` `[include/APE_TX_PORT3.h:83-84]()` |

```mermaid
graph TD
    subgraph Port_Data_Flow["Code Entity Space: Port Windows"]
        P0["REG_TX_PORT0_BASE (0xa0020000)"] --> T0["TX_PORT0"]
        P1["REG_TX_PORT1_BASE (0xa0022000)"] --> T1["TX_PORT1"]
        P2["REG_TX_PORT2_BASE (0xa0024000)"] --> T2["TX_PORT2"]
        P3["REG_TX_PORT3_BASE (0xa0026000)"] --> T3["TX_PORT3"]
        T3 --> SZ["sizeof(TX_PORT_t) == 8192"]
    end
```

Sources: [`include/APE_TX_PORT1.h:83-99`(), `include/APE_TX_PORT2.h:83-99`(), `include/APE_TX_PORT3.h:83-99`()]

---

# Page: Shared Memory (SHM) and Channels

# Shared Memory (SHM) and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/APE_DEBUG.h](include/APE_DEBUG.h)
- [include/APE_SHM.h](include/APE_SHM.h)
- [include/APE_SHM1.h](include/APE_SHM1.h)
- [include/APE_SHM2.h](include/APE_SHM2.h)
- [include/APE_SHM3.h](include/APE_SHM3.h)
- [include/APE_SHM_CHANNEL0.h](include/APE_SHM_CHANNEL0.h)
- [include/APE_SHM_CHANNEL1.h](include/APE_SHM_CHANNEL1.h)
- [include/APE_SHM_CHANNEL2.h](include/APE_SHM_CHANNEL2.h)
- [include/APE_SHM_CHANNEL3.h](include/APE_SHM_CHANNEL3.h)
- [include/bcm5719_SHM.h](include/bcm5719_SHM.h)
- [include/bcm5719_SHM_CHANNEL0.h](include/bcm5719_SHM_CHANNEL0.h)
- [include/bcm5719_SHM_CHANNEL1.h](include/bcm5719_SHM_CHANNEL1.h)
- [include/bcm5719_SHM_CHANNEL2.h](include/bcm5719_SHM_CHANNEL2.h)
- [include/bcm5719_SHM_CHANNEL3.h](include/bcm5719_SHM_CHANNEL3.h)
- [ipxact/SHM.xml](ipxact/SHM.xml)
- [simulator/bcm5719_SHM.cpp](simulator/bcm5719_SHM.cpp)
- [simulator/bcm5719_SHM_sim.cpp](simulator/bcm5719_SHM_sim.cpp)

</details>



## 1. Overview and Scope

The Shared Memory (SHM) subsystem provides the primary communication mechanism between the host driver, the Stage1 MIPS bootloader/RX RISC processor, and the APE (Arm Management Processor Engine) Cortex-M3 firmware. It is mapped into both the host/MIPS memory map (at base address `0xc0014000`) and the APE internal memory map (at base address `0x60220000`). 

This page details the global SHM layout, driver/firmware handshake registers, per-channel NC-SI/channel configuration blocks, and their integration with the C++ host simulator.

Sources: [`include/APE_SHM.h:1-84`](), [`include/bcm5719_SHM.h:1-84`](), [`ipxact/SHM.xml:1-20`]()

---

## 2. Global APE SHM Layout and Base Addresses

The SHM block contains status fields, feature flags, loader command interfaces, and debug/heartbeat structures. Because different subsystems access SHM from different bus perspectives, distinct base address macros are defined:

* **Host / MIPS Perspective:** Base address `0xc0014000` (`REG_SHM_BASE` in `bcm5719_SHM.h`) [include/bcm5719_SHM.h:82-82()].
* **APE Cortex-M3 Perspective:** Base address `0x60220000` (`REG_SHM_BASE` in `APE_SHM.h`) [include/APE_SHM.h:82-82()].

### Key Global Registers

| Offset | Register Macro | Description |
| :--- | :--- | :--- |
| `0x00` | `REG_SHM_SEG_SIG` | Segment signature (`APE_APE_MAGIC` or loader signature `0x10ad10ad`) [include/APE_SHM.h:85-90()] |
| `0x04` | `REG_SHM_APE_SEG_LENGTH` | Length of the APE segment (typically `0x34`) [include/APE_SHM.h:133-133()] |
| `0x0C` | `REG_SHM_FW_STATUS` | Firmware status flags, including the `Ready` bit [include/APE_SHM.h:158-160()] |
| `0x10` | `REG_SHM_FW_FEATURES` | Firmware capability bitmask (e.g., NC-SI support) [ipxact/SHM.xml:76-88()] |
| `0x18` | `REG_SHM_FW_VERSION` | Firmware version (Patch, Minor, Major fields) [ipxact/SHM.xml:99-119()] |

```mermaid
graph TD
    subgraph "Natural Language Space"
        HostDriver["Host Driver / MIPS Core"] -->|Accesses via 0xc0014000| GlobalSHM["Global SHM Region"]
        APECore["APE Cortex-M3 Firmware"] -->|Accesses via 0x60220000| GlobalSHM
    end

    subgraph "Code Entity Space"
        GlobalSHM --> SHMStruct["SHM_t (bcm5719_SHM.h)"]
        SHMStruct --> RegSig["RegSHMSegSig_t r32"]
        SHMStruct --> RegStatus["FW_STATUS Ready Bit"]
    end

    Sources: ["include/APE_SHM.h:82-167", "include/bcm5719_SHM.h:82-164", "ipxact/SHM.xml:13-74"]
```

Sources: [`include/APE_SHM.h:82-167`](), [`include/bcm5719_SHM.h:82-164`](), [`ipxact/SHM.xml:13-74`]()

---

## 3. Driver and Firmware Handshake Fields

The SHM region implements several synchronization and command registers to coordinate operations between the host OS driver and the APE runtime:

* **Firmware Status (`FW_STATUS`)**: Contains the `Ready` bit (`SHM_FW_STATUS_READY_MASK`, bit 8), indicating that the APE firmware has completed initialization and is ready to process requests [include/APE_SHM.h:158-162()]. It also exposes unknown/halt indicators in bits 31:28 [include/APE_SHM.h:163-166()].
* **Loader Commands (`LOADER_COMMAND`, `LOADER_ARG0`, `LOADER_ARG1`)**: Used during APE payload flashing or debugging via the APE loader utility. The host writes a command code, sets arguments, and polls until the command field returns zero [include/APE_SHM2.h:97-99()].
* **RCPU / Host Heartbeats**: Track operational liveness between the receive processor (RCPU) and host driver instances.

Sources: [`include/APE_SHM.h:158-166`](), [`include/APE_SHM2.h:96-99`](), [`ipxact/SHM.xml:54-89`]()

---

## 4. Per-Channel SHM Blocks (NC-SI and Channel Registers)

In addition to global SHM status, the BCM5719 provides per-function and per-channel memory windows for NC-SI (Network Controller Sideband Interface) management traffic and MAC address filtering.

### Channel Base Addresses
* **Channel 0 (APE):** `0x60220900` (`REG_SHM_CHANNEL0_BASE`) [include/APE_SHM_CHANNEL0.h:82-82()]
* **Channel 0 (Host/MIPS):** `0xc0014900` (`REG_SHM_CHANNEL0_BASE`) [include/bcm5719_SHM_CHANNEL0.h:82-82()]
* **Channel 1 (Host/MIPS):** `0xc0014a00` (`REG_SHM_CHANNEL1_BASE`) [include/bcm5719_SHM_CHANNEL1.h:83-83()]

### Channel Configuration Fields (`NCSI_CHANNEL_INFO`)
Each channel maintains an info register (`REG_SHM_CHANNEL0_NCSI_CHANNEL_INFO`) tracking operational states:
* `ENABLED` (bit 0) [include/APE_SHM_CHANNEL0.h:86-89()]
* `TX_PASSTHROUGH` (bit 1) [include/APE_SHM_CHANNEL0.h:90-93()]
* `READY` (bit 2) [include/APE_SHM_CHANNEL0.h:94-97()]
* `INIT` (bit 3) [include/APE_SHM_CHANNEL0.h:98-101()]
* `MFILT` / `BFILT` (bits 4–5) [include/APE_SHM_CHANNEL0.h:102-109()]
* `VLAN` (bit 8) [include/APE_SHM_CHANNEL0.h:114-117()]

Additional channel registers store Management Controller IDs (`NCSI_CHANNEL_MCID`), link settings (`NCSI_CHANNEL_SETTING_1`), OEM settings (`NCSI_CHANNEL_SETTING_2`), and primary/alternate host MAC addresses [include/bcm5719_SHM_CHANNEL1.h:86-101()].

```mermaid
graph TD
    subgraph "Natural Language Space"
        NCSIStack["NC-SI Protocol Stack (APE Firmware)"] -->|Reads/Writes| ChannelSHM["Per-Channel SHM Block"]
        BMC["Baseboard Management Controller"] -->|Sends NC-SI Command| NCSIStack
    end

    subgraph "Code Entity Space"
        ChannelSHM --> Channel0Base["REG_SHM_CHANNEL0_BASE (0xc0014900 / 0x60220900)"]
        Channel0Base --> ChannelInfo["REG_SHM_CHANNEL0_NCSI_CHANNEL_INFO"]
        ChannelSHM --> Channel1MAC["REG_SHM_CHANNEL1_NCSI_CHANNEL_MAC0_HIGH / LOW"]
    end

    Sources: ["include/APE_SHM_CHANNEL0.h:82-124", "include/bcm5719_SHM_CHANNEL0.h:82-123", "include/bcm5719_SHM_CHANNEL1.h:86-101"]
```

Sources: [`include/APE_SHM_CHANNEL0.h:82-124`](), [`include/bcm5719_SHM_CHANNEL0.h:82-123`](), [`include/bcm5719_SHM_CHANNEL1.h:86-101`](), [`include/bcm5719_SHM_CHANNEL2.h:1-50`](), [`include/bcm5719_SHM_CHANNEL3.h:1-50`]()

---

## 5. Simulator Integration and Register Wrappers

In host-side simulation and testing environments, the SHM blocks are backed by C++ wrapper templates (`CXXRegister`) that intercept read and write accesses [include/bcm5719_SHM.h:54-80()].

* **Global Instance:** `simulator/bcm5719_SHM.cpp` instantiates the global `SHM` structure (`SHM_t SHM`) [simulator/bcm5719_SHM.cpp:47-47()].
* **Callback Installation:** `simulator/bcm5719_SHM_sim.cpp` defines `init_bcm5719_SHM_sim`, which binds read and write callbacks (`mIndexReadCallback`, `mIndexWriteCallback`) to every register field within the `SHM` container [simulator/bcm5719_SHM_sim.cpp:49-62()].

Sources: [`simulator/bcm5719_SHM.cpp:47-141`](), [`simulator/bcm5719_SHM_sim.cpp:49-154`]()

---

# Page: Header Regeneration Pipeline

# Header Regeneration Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/headers.cmake](cmake/headers.cmake)
- [include/bcm5719-endian.h](include/bcm5719-endian.h)
- [ipxact/APE.xml](ipxact/APE.xml)
- [ipxact/FILTERS.xml](ipxact/FILTERS.xml)
- [ipxact/regen.sh](ipxact/regen.sh)
- [libs/Compress/CMakeLists.txt](libs/Compress/CMakeLists.txt)
- [libs/NCSI/CMakeLists.txt](libs/NCSI/CMakeLists.txt)
- [libs/NCSI/tests/CMakeLists.txt](libs/NCSI/tests/CMakeLists.txt)
- [libs/Timer/CMakeLists.txt](libs/Timer/CMakeLists.txt)
- [libs/VPD/CMakeLists.txt](libs/VPD/CMakeLists.txt)
- [libs/bcm5719/APE_sym.s](libs/bcm5719/APE_sym.s)
- [libs/bcm5719/bcm5719_sym.s](libs/bcm5719/bcm5719_sym.s)
- [simulator/bcm5719_APE.cpp](simulator/bcm5719_APE.cpp)
- [simulator/bcm5719_APE_sim.cpp](simulator/bcm5719_APE_sim.cpp)

</details>



## Purpose and Scope
This section covers the header regeneration pipeline responsible for transforming IP-XACT XML component descriptions into concrete C/C++ header files, simulation bindings, and assembly symbol stubs (`[ipxact/regen.sh:1-63]()`). The pipeline acts as the single source of truth bridge between hardware register layout definitions and the firmware codebase, ensuring consistency across MIPS stage1, APE firmware, host tools, and the C++ simulator HAL.

---

## Pipeline Architecture & Execution Flow (`regen.sh`)

The header generation process is fully automated via the shell script `[ipxact/regen.sh:1-64]`. It invokes an external IP-XACT parsing tool (`ipxact`) across multiple component definitions for both the main BCM5719 device (`[ipxact/regen.sh:8-35]()`) and the ARM Cortex-M3 APE subsystem (`[ipxact/regen.sh:43-63]()`).

Title: IP-XACT Regeneration Pipeline Data Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["XML & Script Definitions"]
        XMLInputs["ipxact/bcm5719.xml & APE_component.xml"]
        RegenScript["ipxact/regen.sh"]
    end

    subgraph CodeEntitySpace ["Generated Artifacts"]
        FullXML["bcm5719_full.xml & APE_full.xml"]
        Headers["bcm5719_DEVICE.h & APE_APE.h"]
        SimCpp["bcm5719_APE.cpp & bcm5719_APE_sim.cpp"]
        SymAsm["libs/bcm5719/bcm5719_sym.s & libs/bcm5719/APE_sym.s"]
    end

    XMLInputs --> RegenScript
    RegenScript --> FullXML
    FullXML --> Headers
    FullXML --> SimCpp
    FullXML --> SymAsm
```
*Sources: [ipxact/regen.sh:1-63](), [ipxact/APE.xml:1-22]() *

---

## IP-XACT XML Component Sources

Component definitions such as `[ipxact/APE.xml:1-125]()` define memory maps, address blocks, register offsets, field widths, and enumerated values. For instance, the Nested Vectored Interrupt Controller (NVIC) and APE peripherals are mapped with explicit base addresses and volatile register structures:

| Memory Map Name | Base Address | Description | Source XML / Header |
| :--- | :--- | :--- | :--- |
| `NVIC` | `0xE000E000` | Nested Vectored Interrupt Controller | `[ipxact/APE.xml:10-20]()` |
| `APE` | `0x60200000` | Device APE Registers | `[ipxact/APE.xml:25-34]()` |
| `NVM` | `0x60240000` | Non-Volatile Memory Registers | `[ipxact/APE.xml:37-49]()` |
| `RX_PORT0` | `0xA0000000` | RX from network port, function 0 | `[ipxact/APE.xml:63-115]()` |

*Sources: [ipxact/APE.xml:1-125]() *

---

## Assembly Symbol Stubs Generation (`bcm5719_sym.s` & `APE_sym.s`)

The regeneration script invokes the IP-XACT tool with the `-t asym` flag to emit assembly symbol stubs (`[ipxact/regen.sh:34]`, `[ipxact/regen.sh:56]()`). These stubs export global symbols, base addresses, and size directives utilized by linker scripts and low-level code initialization (`[libs/bcm5719/bcm5719_sym.s:45-104]()`, `[libs/bcm5719/APE_sym.s:45-156]()`).

Title: Symbol Stub Generation and Linkage Map
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Pipeline Generation"]
        FullXMLInput["bcm5719_full.xml"]
        AsymFlag["ipxact -t asym"]
    end

    subgraph CodeEntitySpace ["Symbol Stubs & Linker Integration"]
        BcmSym["libs/bcm5719/bcm5719_sym.s"]
        ApeSym["libs/bcm5719/APE_sym.s"]
        GlobalDefs[".global APE / .equ APE, 0xc0010000"]
    end

    FullXMLInput --> AsymFlag
    AsymFlag --> BcmSym
    AsymFlag --> ApeSym
    BcmSym --> GlobalDefs
    ApeSym --> GlobalDefs
```
*Sources: [ipxact/regen.sh:33-36](), [ipxact/regen.sh:55-58](), [libs/bcm5719/bcm5719_sym.s:45-104](), [libs/bcm5719/APE_sym.s:45-156]() *

---

## Simulation Bindings and Header Integration

In addition to static headers, the pipeline produces C++ simulation wrappers (`[simulator/bcm5719_APE.cpp:45-167]()`, `[simulator/bcm5719_APE_sim.cpp:49-152]()`). These files install read/write callbacks for every register field within structures like `APE_t` to allow host-based validation and register simulation.

Build integration is supplemented by CMake helper functions in `[cmake/headers.cmake:45-70]()`, which auto-detect host compiler capabilities, configure endianness wrappers (`[include/bcm5719-endian.h:48-95]()`), and define compilation macros.

*Sources: [simulator/bcm5719_APE.cpp:45-167](), [simulator/bcm5719_APE_sim.cpp:49-152](), [cmake/headers.cmake:45-70](), [include/bcm5719-endian.h:48-95]() *

---

# Page: Host Tools (utils/)

# Host Tools (utils/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bcm5719_eeprom.h](include/bcm5719_eeprom.h)
- [utils/CMakeLists.txt](utils/CMakeLists.txt)
- [utils/bcmflash/main.cpp](utils/bcmflash/main.cpp)
- [utils/bcmregtool/main.cpp](utils/bcmregtool/main.cpp)
- [utils/cat/CMakeLists.txt](utils/cat/CMakeLists.txt)
- [utils/cat/main.cpp](utils/cat/main.cpp)

</details>



The `utils/` directory houses host-side command-line utilities used for flashing NVRAM images, debugging firmware via register inspection and runtime command injection, and converting binary or ELF formats during the build process [utils/CMakeLists.txt:45-54](). These tools bridge the gap between the host operating system and the BCM5719 hardware controller (or its C++ simulation layer), facilitating firmware deployment and developer diagnostics.

```mermaid
graph TD
    subgraph HostTools["Host Tools (utils/)"]
        BF[bcmflash]
        BR[bcmregtool]
        BC[Build Converters & apeconsole]
    end

    subgraph Backends["Storage & Targets"]
        RAW[Raw/Eth/File Storage]
        DEV[BCM5719 Controller / SIM]
    end

    BF -->|Read/Write NVRAM| RAW
    BR -->|Register Inspection & APE Loader| DEV
    BC -->|ELF/Binary Transformation| DEV

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [utils/CMakeLists.txt:45-54](), [utils/bcmflash/main.cpp:92-122](), [utils/bcmregtool/main.cpp:92-150]()*

---

## 6.1 bcmflash

`bcmflash` is the primary host utility for parsing, validating, backing up, and modifying BCM5719 NVRAM flash images [utils/bcmflash/main.cpp:7](). It abstracts storage access through pluggable backends (`raw` physical access, `eth` via ethtool, and local `file` operations) [utils/bcmflash/main.cpp:92-122](). It handles manufacturing block configurations, MAC address updates, and the replacement of individual stage bootcode and APE management images.

For detailed information on image parsing layouts, backup/restore procedures, board-specific configuration files (`nvm_*.c`), and storage backends, see [bcmflash](#6.1).

*Sources: [utils/bcmflash/main.cpp:7](), [utils/bcmflash/main.cpp:92-122]()*

---

## 6.2 bcmregtool and APE Loader

`bcmregtool` provides live register inspection, RX RISC processor stepping and debugging, and context printing resolved against ELF symbol tables [utils/bcmregtool/main.cpp:7](). It features an embedded APE loader (`boot_ape_loader`) capable of injecting payloads into shared memory (`SHM`) and executing management commands over the BCM5719 control interface [utils/bcmregtool/main.cpp:92-150]().

For detailed information on register dumps, symbol resolution routines (`symbol_for_address`), and the `--apeboot` mechanism, see [bcmregtool and APE Loader](#6.2).

*Sources: [utils/bcmregtool/main.cpp:7](), [utils/bcmregtool/main.cpp:92-150]()*

---

## 6.3 Build-Time Converters and apeconsole

The build system incorporates several specialized utilities for format conversion and runtime monitoring:
- **`elf2ape` / `ape2elf`**: Translate between standard ELF binaries and raw binary formats required by the APE and MIPS microcontrollers.
- **`bin2c`**: Embeds compiled binary blobs into C source arrays for header inclusion.
- **`cat`**: Performs binary concatenation to construct combined firmware images [utils/cat/main.cpp:7]().
- **`apeconsole`**: Connects to the device to stream and display runtime logging output generated by the APE firmware.

For detailed descriptions of conversion pipelines and console log streaming, see [Build-Time Converters and apeconsole](#6.3).

*Sources: [utils/CMakeLists.txt:48-54](), [utils/cat/main.cpp:7]()*

---

# Page: bcmflash

# bcmflash

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bcm5719_eeprom.h](include/bcm5719_eeprom.h)
- [simulator/pci.cpp](simulator/pci.cpp)
- [utils/ape2elf/main.cpp](utils/ape2elf/main.cpp)
- [utils/bcmflash/CMakeLists.txt](utils/bcmflash/CMakeLists.txt)
- [utils/bcmflash/bcmflash.h](utils/bcmflash/bcmflash.h)
- [utils/bcmflash/create_header.cpp](utils/bcmflash/create_header.cpp)
- [utils/bcmflash/ethtool.c](utils/bcmflash/ethtool.c)
- [utils/bcmflash/ethtool.h](utils/bcmflash/ethtool.h)
- [utils/bcmflash/fileio.cpp](utils/bcmflash/fileio.cpp)
- [utils/bcmflash/main.cpp](utils/bcmflash/main.cpp)
- [utils/bcmflash/nvm.cpp](utils/bcmflash/nvm.cpp)
- [utils/bcmflash/nvm_blackbird.c](utils/bcmflash/nvm_blackbird.c)
- [utils/bcmflash/nvm_kh08p.c](utils/bcmflash/nvm_kh08p.c)
- [utils/bcmflash/nvm_talos2.c](utils/bcmflash/nvm_talos2.c)
- [utils/bcmregtool/CMakeLists.txt](utils/bcmregtool/CMakeLists.txt)
- [utils/bcmregtool/main.cpp](utils/bcmregtool/main.cpp)
- [utils/elf2ape/main.cpp](utils/elf2ape/main.cpp)

</details>



## Purpose and Scope

`bcmflash` is a host-side utility designed for parsing, backup, restore, MAC address updates, and firmware stage/APE image replacement within BCM5719 non-volatile RAM (NVRAM) images [utils/bcmflash/main.cpp:7-8](). It provides a unified abstraction layer over multiple storage backends, allowing firmware engineers to manipulate flash contents whether working with raw PCI memory mapped registers, live network interfaces via ethtool, or local binary files.

Sources: `utils/bcmflash/main.cpp:1-50()`

---

## Storage Backends

The utility defines a polymorphic storage interface via the `storage_t` structure [utils/bcmflash/main.cpp:79-90](). This structure maps backend types (`raw`, `eth`, and `file`) to specific initialization, read, write, lock, unlock, and size callback routines [utils/bcmflash/main.cpp:92-122]().

```mermaid
graph TD
    A["CLI Arguments"] --> B["storage_t gStorage"]
    B --> C["raw Backend (bcmflash_nvram_init)"]
    B --> D["eth Backend (bcmflash_ethtool_init)"]
    B --> E["file Backend (bcmflash_file_init)"]
    
    C --> F["HAL_init / NVRam APIs"]
    D --> G["SIOCETHTOOL ioctl"]
    E --> H["std::fstream / FILE io"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
    style H fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Storage Backend Dispatch Architecture*

Sources: `utils/bcmflash/main.cpp:79-122()`, `utils/bcmflash/bcmflash.h:45-63()`

### Raw Device Backend (`raw`)
The `raw` backend accesses the attached physical PCI device directly. It relies on the Hardware Access Layer (`HAL`) and the `NVRam` support library [utils/bcmflash/nvm.cpp:45-73]() to acquire flash locks, enable write states, and execute direct EEPROM read and write transfers (`bcmflash_nvram_read` and `bcmflash_nvram_write`) [utils/bcmflash/nvm.cpp:90-124](). It also implements software arbitration clearing (`bcmflash_nvram_unlock`) and recovery procedures (`bcmflash_nvram_recovery`) which configure NVRAM timing registers (`NvmCfg1`, `NvmCfg2`, `NvmCfg3`, and `AutoSenseStatus`) [utils/bcmflash/nvm.cpp:126-153]().

Sources: `utils/bcmflash/nvm.cpp:45-153()`

### Network Interface Backend (`eth`)
When compiled with Linux ethtool support (`CONFIG_HAVE_LINUX_ETHTOOL_H`), the `eth` backend utilizes socket ioctls (`SIOCETHTOOL`) to read and write EEPROM contents through a loaded driver (such as `tg3`) [utils/bcmflash/ethtool.c:45-193](). Functions like `bcmflash_ethtool_read` and `bcmflash_ethtool_write` package data into `ethtool_eeprom` structures to query driver information and transfer flash blocks [utils/bcmflash/ethtool.c:91-193]().

Sources: `utils/bcmflash/ethtool.c:45-193()`, `utils/bcmflash/main.cpp:47-50()`

### File Backend (`file`)
The `file` backend provides standard file-system operations (`bcmflash_file_read`, `bcmflash_file_write`, and `bcmflash_file_size`) using `std::fstream` and standard C I/O (`fopen`, `fwrite`) to manipulate local binary dump files [utils/bcmflash/fileio.cpp:45-107]().

Sources: `utils/bcmflash/fileio.cpp:45-108()`

---

## NVRAM Image Parsing and Verification

`bcmflash` inspects image headers, verifies magic numbers (`BCM_NVRAM_MAGIC`), and validates checksums using cyclic redundancy check routines (`NVRam_crc`) [utils/bcmflash/main.cpp:124-186](), [include/bcm5719_eeprom.h:63-63](). 

```mermaid
graph TD
    A["NVRAM Image Buffer"] --> B["dump_stage1"]
    A --> C["dump_stage2"]
    B --> D["Check BCM_NVRAM_MAGIC"]
    B --> E["Calculate NVRam_crc"]
    C --> F["Parse Stage 2 Length & CRC"]
    D --> G["Report Version & Phys Addr"]
    E --> G

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: NVRAM Image Parsing Data Flow*

Sources: `utils/bcmflash/main.cpp:124-186()`, `include/bcm5719_eeprom.h:60-111()`

---

## Board-Specific NVM Configurations

The build configuration incorporates board-specific initialization and parameters for hardware platforms such as Talos II (`nvm_talos2.c`), Blackbird (`nvm_blackbird.c`), and KH08P (`nvm_kh08p.c`) [utils/bcmflash/CMakeLists.txt:13-15](). These source files provide board-specific board profile structures, manufacturing default data, and header creation routines (`create_header.cpp`) used when generating valid bootable images for specific OpenPOWER mainboards [utils/bcmflash/CMakeLists.txt:12-16]().

Sources: `utils/bcmflash/CMakeLists.txt:1-34()`

---

# Page: bcmregtool and APE Loader

# bcmregtool and APE Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bcm5719_eeprom.h](include/bcm5719_eeprom.h)
- [libs/NVRam/crc.c](libs/NVRam/crc.c)
- [utils/bcmflash/CMakeLists.txt](utils/bcmflash/CMakeLists.txt)
- [utils/bcmflash/main.cpp](utils/bcmflash/main.cpp)
- [utils/bcmregtool/CMakeLists.txt](utils/bcmregtool/CMakeLists.txt)
- [utils/bcmregtool/apeloader/CMakeLists.txt](utils/bcmregtool/apeloader/CMakeLists.txt)
- [utils/bcmregtool/apeloader/main.c](utils/bcmregtool/apeloader/main.c)
- [utils/bcmregtool/main.cpp](utils/bcmregtool/main.cpp)
- [utils/bin2c/main.cpp](utils/bin2c/main.cpp)

</details>



## Purpose and Scope
`bcmregtool` is a host-side diagnostic, debugging, and control utility for the BCM5719 controller. It interacts directly with device registers via the CXXRegister Hardware Access Layer (HAL) or simulation bindings, allowing developers to inspect hardware state, manipulate the MIPS RX RISC processor, resolve program counters to ELF symbols, and deploy an in-memory management processor utility known as the **APE Loader** (`--apeboot`). 

---

## 1. bcmregtool Architecture & Register Operations

`bcmregtool` is built as a host executable under `utils/bcmregtool/` [utils/bcmregtool/CMakeLists.txt:1-19](). It links against core support libraries including `NVRam`, `VPD`, `MII`, `APE`, `NCSI`, `Network`, and `elfio` [utils/bcmregtool/CMakeLists.txt:12-13](). 

The tool initializes the HAL environment to map device registers, permitting granular reads and writes across major IP blocks such as `DEVICE`, `GEN`, `APE`, and shared memory (`SHM`).

Sources:
- `utils/bcmregtool/CMakeLists.txt` [utils/bcmregtool/CMakeLists.txt:1-19]()
- `utils/bcmregtool/main.cpp` [utils/bcmregtool/main.cpp:45-76]()

---

## 2. RX RISC Control and Context Printing with ELF Symbols

A core capability of `bcmregtool` is debugging the MIPS RX RISC processor on the BCM5719. It reads the 32 general-purpose MIPS registers (mapped with standard ABI names from `$zero` to `$ra`) [utils/bcmregtool/main.cpp:79-90](), the Program Counter (`DEVICE.RxRiscProgramCounter`), and the current instruction opcode (`DEVICE.RxRiscCurrentInstruction`) [utils/bcmregtool/main.cpp:189-197]().

### ELF Symbol Resolution
When an ELF file is loaded, `symbol_for_address` iterates through the ELF sections to locate symbol tables (`SHT_SYMTAB`), matching addresses against symbol value ranges to compute offsets and return human-readable function or variable names [utils/bcmregtool/main.cpp:152-187]().

```cpp
const string symbol_for_address(uint32_t address, uint32_t &offset)
{
    Elf_Half sec_num = gELFIOReader.sections.size();

    for (int i = 0; i < sec_num; ++i)
    {
        section *psec = gELFIOReader.sections[i];
        // Check section type
        if (psec->get_type() == SHT_SYMTAB)
        {
            const symbol_section_accessor symbols(gELFIOReader, psec);
            for (unsigned int j = 0; j < symbols.get_symbols_num(); ++j)
            {
                // ... symbol property evaluation and address range checking ...
                if (value <= address && value + size > address)
                {
                    offset = address - value;
                    return name;
                }
            }
        }
    }
    return string("unknown");
}
```

Sources:
- `utils/bcmregtool/main.cpp` [utils/bcmregtool/main.cpp:79-197]()

---

## 3. APE Loader Mechanism & Data Flow

When invoked with `--apeboot`, `bcmregtool` injects a lightweight bootstrap payload (`apeloader.bin`) into the ARM Cortex-M3 APE (Attached Processing Engine) SRAM via shared memory (`SHM`). 

### Host-Side Control Functions
The host controls the APE processor and communicates with the running loader using helper functions:
- `boot_ape_loader()`: Halts the APE processor, writes `apeloader_bin` into SHM memory starting at offset `0x0B00`, clears the `FwStatus.Ready` flag, triggers the GPIO message register, resets the APE mode to fast-boot, and polls until `SHM.FwStatus.Ready` is set [utils/bcmregtool/main.cpp:92-127]().
- `loader_read_mem(uint32_t addr)`: Issues a read command over SHM mailboxes (`SHM.LoaderArg0` and `SHM.LoaderCommand`) and blocks until the APE loader fulfills the request [utils/bcmregtool/main.cpp:129-139]().
- `loader_write_mem(uint32_t addr, uint32_t value)`: Issues a write command via `SHM.LoaderArg0` and `SHM.LoaderArg1` [utils/bcmregtool/main.cpp:141-150]().

```mermaid
sequenceDiagram
    title "bcmregtool Host-to-APE Loader Data Flow"
    participant Host as "bcmregtool"
    participant SHM as "SHM (Shared Memory)"
    participant APE as "apeloader (__start)"

    Host->>APE: "boot_ape_loader()" (Halts APE & writes apeloader_bin)
    Host->>SHM: Write command to SHM.LoaderCommand (READ_MEM/WRITE_MEM)
    Note over SHM,APE: "APE Loader poll loop detects command"
    APE->>SHM: Process command & update SHM.LoaderArg0
    Host->>SHM: Poll and retrieve result from SHM.LoaderArg0
    Host->>APE: "loader_read_mem()" / "loader_write_mem()" complete
```

Sources:
- `utils/bcmregtool/main.cpp` [utils/bcmregtool/main.cpp:92-150]()

---

## 4. APE Loader Firmware Implementation

The APE loader firmware resides in `utils/bcmregtool/apeloader/` and is built using the ARM toolchain (`arm_add_executable`) with a custom linker script (`ape.ld`) [utils/bcmregtool/apeloader/CMakeLists.txt:46-62]().

### Firmware Entry and Command Loop
Upon execution, `__start()` initializes the shared memory structures (`SHM`, `SHM1`, `SHM2`, `SHM3`) by marking segment signatures and setting `FwStatus.Ready = 1` [utils/bcmregtool/apeloader/main.c:50-55](). It then enters an infinite loop processing commands (`SHM_LOADER_COMMAND_COMMAND_READ_MEM`, `SHM_LOADER_COMMAND_COMMAND_WRITE_MEM`, and `SHM_LOADER_COMMAND_COMMAND_CALL`) [utils/bcmregtool/apeloader/main.c:57-115]().

```mermaid
graph TD
    title "APE Loader Firmware Execution Flow"
    Start["__start()"] --> Init["init_shm()"]
    Init --> Loop["for(;;) handle_command()"]
    Loop --> Check{"Command != 0?"}
    Check -- No --> Loop
    Check -- Yes --> Switch{"Command Type"}
    Switch -->|"SHM_LOADER_COMMAND_COMMAND_READ_MEM"| ReadMem["Read memory from arg0"]
    Switch -->|"SHM_LOADER_COMMAND_COMMAND_WRITE_MEM"| WriteMem["Write arg1 to address arg0"]
    Switch -->|"SHM_LOADER_COMMAND_COMMAND_CALL"| CallFunc["Call function pointer at arg0"]
    ReadMem --> Clr["Clear shm->LoaderCommand"]
    WriteMem --> Clr
    CallFunc --> Clr
    Clr --> Loop
```

Sources:
- `utils/bcmregtool/apeloader/main.c` [utils/bcmregtool/apeloader/main.c:1-115]()
- `utils/bcmregtool/apeloader/CMakeLists.txt` [utils/bcmregtool/apeloader/CMakeLists.txt:1-63]()

---

# Page: Build-Time Converters and apeconsole

# Build-Time Converters and apeconsole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulator/APE_HAL.cpp](simulator/APE_HAL.cpp)
- [simulator/include/HAL.hpp](simulator/include/HAL.hpp)
- [simulator/pci.cpp](simulator/pci.cpp)
- [utils/CMakeLists.txt](utils/CMakeLists.txt)
- [utils/ape2elf/CMakeLists.txt](utils/ape2elf/CMakeLists.txt)
- [utils/ape2elf/main.cpp](utils/ape2elf/main.cpp)
- [utils/apeconsole/CMakeLists.txt](utils/apeconsole/CMakeLists.txt)
- [utils/apeconsole/main.cpp](utils/apeconsole/main.cpp)
- [utils/bcmflash/create_header.cpp](utils/bcmflash/create_header.cpp)
- [utils/bcmflash/nvm.cpp](utils/bcmflash/nvm.cpp)
- [utils/bin2c/CMakeLists.txt](utils/bin2c/CMakeLists.txt)
- [utils/cat/CMakeLists.txt](utils/cat/CMakeLists.txt)
- [utils/cat/main.cpp](utils/cat/main.cpp)
- [utils/elf2ape/CMakeLists.txt](utils/elf2ape/CMakeLists.txt)
- [utils/elf2ape/main.cpp](utils/elf2ape/main.cpp)

</details>



## Purpose and Scope

This page covers the host-side utilities used during the build process and for firmware diagnostics in the `bcm5719-fw` project. Specifically, it details the implementation and operation of build-time binary conversion tools (`elf2ape`, `ape2elf`, `bin2c`, `cat`) and the run-time diagnostic utility (`apeconsole`).

Sources: [utils/CMakeLists.txt:1-67]()

---

## 1. elf2ape Conversion Utility

The `elf2ape` utility transforms a compiled and linked ARM Cortex-M3 ELF executable into the proprietary APE binary format (`APEHeader_t`) required by the Broadcom BCM5719 non-volatile memory and firmware loader.

### Implementation and Data Flow

The tool loads the input ELF file using the `elfio` library, validates that it is a 32-bit little-endian ARM executable (`ELFCLASS32`, `ELFDATA2LSB`, `EM_ARM`, `ET_EXEC`) [utils/elf2ape/main.cpp:201-205](), parses program segments, compresses or packages sections, and writes out a byte-swapped big-endian output image if required by the target environment [utils/elf2ape/main.cpp:120-136]().

```mermaid
graph TD
    A["ELF Input File"] -->|read| B["elfio reader"]
    B -->|validate headers| C["utils/elf2ape/main.cpp"]
    C -->|extract symbols| D["get_symbol_value"]
    C -->|process segments| E["save_to_file"]
    E -->|byte swap & write| F["APE Binary Output"]

    subgraph CodeSpace
        C
        D
        E
    end
```
Sources: [utils/elf2ape/main.cpp:60-211](), [utils/elf2ape/CMakeLists.txt:1-59]()

### Key Functions

*   `get_symbol_value`: Iterates through ELF symbol table sections (`SHT_SYMTAB`) to resolve specific symbols like entry points or version identifiers [utils/elf2ape/main.cpp:60-103]().
*   `save_to_file`: Normalizes endianness using `htobe32` when matching `APE_HEADER_MAGIC` and writes the resulting binary payload to disk [utils/elf2ape/main.cpp:105-151]().
*   `main`: Parses command-line options via `OptionParser`, loads the input ELF, and orchestrates the conversion workflow [utils/elf2ape/main.cpp:154-211]().

Sources: [utils/elf2ape/main.cpp:60-211]()

---

## 2. ape2elf Reverse-Conversion Utility

The `ape2elf` utility performs the inverse operation of `elf2ape`: it ingests a raw APE binary firmware image, parses its header structure (`APEHeader_t`), and reconstructs a standard ELF executable containing `.text`, `.bss`, and `.data` sections for debugging and symbol inspection.

### Implementation and Data Flow

The tool reads the binary file, checks and corrects byte-ordering if the magic bytes are big-endian, calculates and validates the header CRC using `NVRam_crc`, and builds an ELF file utilizing `elfio` [utils/ape2elf/main.cpp:65-184]().

```mermaid
graph TD
    A["APE Binary File"] -->|fread buffer| B["utils/ape2elf/main.cpp"]
    B -->|check magic & endianness| C["NVRam_crc"]
    B -->|parse sections| D["elfio writer"]
    D -->|create .text .bss .data| E["ELF Output File"]

    subgraph CodeSpace
        B
        C
        D
    end
```
Sources: [utils/ape2elf/main.cpp:65-184](), [utils/ape2elf/CMakeLists.txt:1-61]()

### Key Functions

*   `main`: Handles command line parsing, reads binary inputs, verifies `APE_HEADER_MAGIC`, computes checksum verification, and instantiates sections (`.text`, `.bss`, `.data`) via `elfio` [utils/ape2elf/main.cpp:65-184]().

Sources: [utils/ape2elf/main.cpp:65-184]()

---

## 3. bin2c and cat Utilities

*   `bin2c`: A small build-time utility that converts arbitrary binary files into C source arrays, allowing firmware payloads or NVRAM blobs to be linked directly into host utilities (such as `bcmflash`).
*   `cat`: A standard stream concatenation utility adapted within the build system to combine binary blocks or firmware stages into unified images.

Sources: [utils/CMakeLists.txt:53-54](), [utils/bin2c/CMakeLists.txt:1-60]()

---

## 4. apeconsole Live Log Viewer

`apeconsole` connects to a running BCM5719 device via the host PCI access layer (`HAL`) and streams debug print logs generated by the APE firmware in real time.

### Implementation and Data Flow

The utility initializes hardware access for a given PCI function (`HAL_init`), validates the shared memory pointers (`SHM.RcpuPrintfBuffer`, `SHM.RcpuWritePointer`, `SHM.RcpuHostReadPointer`), and enters a polling loop that reads characters out of the circular shared memory buffer and flushes them to `stdout` [utils/apeconsole/main.cpp:72-129]().

```mermaid
graph TD
    A["PCI Device Function"] -->|HAL_init| B["utils/apeconsole/main.cpp"]
    B -->|validate pointers| C["SHM.RcpuWritePointer"]
    B -->|compare pointers| D["SHM.RcpuHostReadPointer"]
    C -->|read character| E["SHM.RcpuPrintfBuffer"]
    E -->|stdout output| F["Console Log Stream"]
    B -->|update pointer| D

    subgraph CodeSpace
        B
        C
        D
        E
    end
```
Sources: [utils/apeconsole/main.cpp:72-129](), [utils/apeconsole/CMakeLists.txt:1-16]()

### Key Functions

*   `main`: Initializes PCI access via `HAL_init`, bounds-checks the circular buffer pointers (`RcpuWritePointer`, `RcpuReadPointer`, `RcpuHostReadPointer`) against `SHM.RcpuPrintfBuffer`, and continuously echoes new characters to the host terminal [utils/apeconsole/main.cpp:72-129]().

Sources: [utils/apeconsole/main.cpp:72-129]()

---

# Page: Simulator / HAL

# Simulator / HAL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulator/CMakeLists.txt](simulator/CMakeLists.txt)
- [simulator/HAL.cpp](simulator/HAL.cpp)
- [simulator/include/CXXRegister.h](simulator/include/CXXRegister.h)
- [simulator/pci_config.h](simulator/pci_config.h)

</details>



The Hardware Access Layer (`simulator/`) provides a C++ register simulation and hardware abstraction environment used by host-side tools (such as `bcmregtool` and `bcmflash`) to interact with physical BCM5719 hardware via PCI or emulate register blocks in software. 

This page serves as an overview of the HAL architecture. For detailed information, see the child pages:
- [CXXRegister and HAL Initialization](#7.1)
- [Generated Simulation Bindings](#7.2)

Sources: [simulator/HAL.cpp:1-173](), [simulator/CMakeLists.txt:1-84]()

---

## Architecture Overview

```mermaid
graph TD
    subgraph "Host Tools"
        A["bcmregtool / bcmflash"]
    end
    subgraph "Hardware Access Layer"
        B["HAL_init (simulator/HAL.cpp)"]
        C["HAL_probePCI (simulator/pci.cpp)"]
        D["CXXRegisterBase (simulator/include/CXXRegister.h)"]
    end
    subgraph "Simulation Bindings"
        E["init_bcm5719_DEVICE_sim"]
        F["init_bcm5719_APE_sim"]
        G["init_bcm5719_SHM_sim"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
```
*Diagram 1: HAL Initialization and Simulation Binding Flow*

Sources: [simulator/HAL.cpp:129-173](), [simulator/include/CXXRegister.h:54-72](), [simulator/CMakeLists.txt:11-75]()

---

## 7.1. CXXRegister and HAL Initialization

The HAL initialization routine (`HAL_init`) coordinates device discovery, PCI configuration mapping, and the instantiation of register wrapper objects [simulator/HAL.cpp:129-173](). It relies on `HAL_probePCI` to locate supported vendor and device IDs (such as `0x14e4` and `0x1657`) [simulator/HAL.cpp:80-96]().

Register fields are wrapped using the `CXXRegisterBase` class template (`simulator/include/CXXRegister.h`), which manages bit positions, masks, enum string mappings, and read/write callback execution [simulator/include/CXXRegister.h:54-218](). PCI configuration structures are defined via `pci_config_t` [simulator/pci_config.h:32-66]().

For detailed information on initialization sequences, PCI probing, and register wrapper templates, see [CXXRegister and HAL Initialization](#7.1).

Sources: [simulator/HAL.cpp:80-173](), [simulator/include/CXXRegister.h:54-218](), [simulator/pci_config.h:32-66]()

---

## 7.2. Generated Simulation Bindings

```mermaid
graph LR
    subgraph "Simulation Handlers"
        H["loader_read_mem"] --> I["SHM.LoaderCommand"]
        J["loader_write_mem"] --> K["SHM.LoaderArg1"]
    end
    subgraph "Block Initializers"
        L["init_bcm5719_DEVICE_sim"]
        M["init_bcm5719_APE_sim"]
        N["init_bcm5719_SHM_sim"]
    end
    
    I --> L
    K --> M
```
*Diagram 2: Memory-Mapped Simulation Handlers and Block Initializers*

The simulator relies on a collection of generated `*_sim.cpp` source files to register read and write callback hooks for each hardware component block [simulator/CMakeLists.txt:11-75](). These include DEVICE registers, APE management cores, shared memory (`SHM`), MII/PHY interfaces, NVM blocks, packet filters, and TX/RX port windows [simulator/HAL.cpp:142-171]().

Specialized helper functions like `loader_read_mem` and `loader_write_mem` use shared memory mailbox commands (`SHM.LoaderCommand`) to communicate with running firmware contexts [simulator/HAL.cpp:98-127]().

For detailed information on per-block simulation bindings and callback registration, see [Generated Simulation Bindings](#7.2).

Sources: [simulator/HAL.cpp:98-171](), [simulator/CMakeLists.txt:11-75]()

---

# Page: CXXRegister and HAL Initialization

# CXXRegister and HAL Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulator/APE_HAL.cpp](simulator/APE_HAL.cpp)
- [simulator/CMakeLists.txt](simulator/CMakeLists.txt)
- [simulator/HAL.cpp](simulator/HAL.cpp)
- [simulator/bcm5719.cpp](simulator/bcm5719.cpp)
- [simulator/include/CXXRegister.h](simulator/include/CXXRegister.h)
- [simulator/include/HAL.hpp](simulator/include/HAL.hpp)
- [simulator/pci_config.h](simulator/pci_config.h)
- [utils/apeconsole/main.cpp](utils/apeconsole/main.cpp)

</details>



## Purpose and Scope
This page details the Hardware Abstraction Layer (HAL) initialization sequence, PCI configuration structures (`pci_config_t`), and the C++ register wrapper architecture (`CXXRegisterBase`) used by host-side tools and simulators in the `meklort/bcm5719-fw` project. The HAL bridges host-side utilities (such as `bcmflash`, `bcmregtool`, and `apeconsole`) with simulated or physical BCM5719 PCIe devices, mapping memory windows, setting up register read/write callbacks, and dispatching initialization hooks for device blocks and the APE coprocessor.

---

## 1. PCI Configuration and Probing Structures
Host tools interact with the BCM5719 device through standard PCI configuration spaces and memory-mapped I/O (MMIO) BARs. The layout of the PCI configuration header is defined in `simulator/pci_config.h`.

### `pci_config_t` Structure
The packed `pci_config_t` structure models standard and device-specific PCI configuration registers:
* `vendor_id` and `device_id` (`0x14e4`, `0x1657` for the BCM5719) [simulator/HAL.cpp:80-82]().
* Base Address Registers (`BAR[6]`) mapping device memory and register windows.
* Subsystem Vendor and Device IDs (`subsystem_vendor_id`, `subsystem_id`).
* Interrupt routing fields (`int_line`, `int_pin`).

```c
typedef struct
{
    uint16_t vendor_id;
    uint16_t device_id;
    uint16_t command;
    uint16_t device;
    uint8_t revision_id;
    uint8_t prog_if;
    uint8_t subdevclass;
    uint8_t devclass;
    uint8_t cache_line_size;
    uint8_t latency_timer;
    uint8_t header_type;
    uint8_t BIST;
    uint32_t BAR[6];
    uint32_t aus;
    uint16_t subsystem_vendor_id;
    uint16_t subsystem_id;
    uint32_t expansion_base;
    uint8_t capabilities;
    uint8_t rsvd[7];
    uint8_t int_line;
    uint8_t int_pin;
    uint8_t min_grant;
    uint8_t max_latency;
} __attribute__((packed)) pci_config_t;
```
*(Source: `simulator/pci_config.h:32-66`)*

### `hal_config_t` Structure
The HAL configuration structure (`hal_config_t`) holds base memory pointers for the device and APE blocks, along with function pointers for read and write callbacks [simulator/include/HAL.hpp:51-56]():

```c
typedef struct {
    uint8_t *DEVICEBase;
    uint8_t *APEBase;
    uint32_t (*read)(uint32_t val, uint32_t offset, void *args);
    uint32_t (*write)(uint32_t val, uint32_t offset, void *args);
} hal_config_t;
```
*(Source: `simulator/include/HAL.hpp:51-56`)*

Sources: `simulator/pci_config.h`, `simulator/include/HAL.hpp`, `simulator/HAL.cpp`

---

## 2. HAL Initialization Flow
The function `HAL_init()` [simulator/HAL.cpp:129-173]() orchestrates device discovery, memory mapping, and simulation hook registration. It calls `HAL_probePCI()` to locate the targeted BCM5719 function and retrieve a `hal_config_t` pointer.

```mermaid
graph TD
    A["MainEntry"] -->|Calls| B["HAL_init"]
    B -->|Calls| C["HAL_probePCI"]
    C -->|Returns| D["hal_config_t"]
    D -->|Configures| E["init_bcm5719_DEVICE_sim"]
    D -->|Configures| F["init_bcm5719_NVM_sim"]
    D -->|Configures| G["init_bcm5719_APE_sim"]
    D -->|Configures| H["init_bcm5719_SHM_sim"]
    D -->|Configures| I["init_APE_NVIC_sim"]
    B -->|Calls| J["HAL_initAPE"]
```
*Diagram: HAL Initialization and Probing Architecture*

### Initialization Sequence (`HAL_init`)
1. **PCI Probing**: `HAL_probePCI(path, wanted_function)` identifies the device [simulator/HAL.cpp:131]().
2. **Device Register Binding**: Initializes base register blocks and simulation wrappers for DEVICE, GEN, and NVM [simulator/HAL.cpp:142-149]().
3. **APE Register Binding**: Initializes APE, APE peripherals, shared memory (SHM), and individual communication channels (Channels 0–3) [simulator/HAL.cpp:151-167]().
4. **NVIC & Loader Hooks**: Initializes the APE NVIC simulation with loader memory access callbacks (`loader_read_mem`, `loader_write_mem`) [simulator/HAL.cpp:169-170]().

Similarly, `HAL_initAPE()` [simulator/APE_HAL.cpp:94-143]() sets up indirect APE registers, filters (`APE_FILTERS0-3`), and RX/TX port windows (`APE_RX_PORT0-3`, `APE_TX_PORT0-3`) using loader memory helpers.

Sources: `simulator/HAL.cpp`, `simulator/APE_HAL.cpp`, `simulator/include/HAL.hpp`

---

## 3. Register Wrapper Templates (`CXXRegister`)
The C++ simulation environment represents hardware registers and bitfields via wrapper classes derived from `CXXRegisterBase` [simulator/include/CXXRegister.h:54](). This abstraction allows host tools to read, write, print, and intercept register operations cleanly.

### `CXXRegisterBase` Key Fields and Methods
* **Bit Width & Position**: Tracks offset and width to generate bit masks (`mMask`) [simulator/include/CXXRegister.h:59-71]().
* **Base Registers**: Links bitfield sub-registers to a parent control register (`setBaseRegister`) [simulator/include/CXXRegister.h:73-79]().
* **Enumerations**: Associates numeric register values with symbolic strings (`addEnum`, `getEnum`) [simulator/include/CXXRegister.h:89-108]().
* **Callbacks**: Pure virtual hooks (`doReadCallbacks`, `doWriteCallbacks`, `getRawValue`, `setRawValue`) implemented by generated simulation bindings [simulator/include/CXXRegister.h:193-199]().

```mermaid
graph TD
    A["CXXRegisterBase"] -->|Parent Register| B["Bitfield Register Subclass"]
    B -->|Calls| C["doReadCallbacks"]
    B -->|Calls| D["doWriteCallbacks"]
    B -->|Updates| E["Raw Memory / Offset"]
    B -->|Prints via| F["print / printAll"]
```
*Diagram: CXXRegister Value and Callback Flow*

Sources: `simulator/include/CXXRegister.h`

---

## 4. Read/Write Callbacks and Host Interaction
Host utilities interact with simulated hardware by routing memory reads and writes through callback handlers. 

### Loader Memory Callbacks
When interacting with the APE core through shared memory command registers, helper routines such as `loader_read_mem` and `loader_write_mem` use `SHM.LoaderCommand` to execute memory operations across the host-firmware boundary [simulator/HAL.cpp:98-127]():

```c
static uint32_t loader_read_mem(uint32_t val, uint32_t offset, void *args)
{
    uint32_t addr = (uint32_t)((uint64_t)args);
    addr += offset;

    SHM.LoaderArg0.r32 = addr;
    SHM.LoaderCommand.bits.Command = SHM_LOADER_COMMAND_COMMAND_READ_MEM;

    // Wait for command to be handled.
    while (0 != SHM.LoaderCommand.bits.Command)
        ;

    return (uint32_t)SHM.LoaderArg0.r32;
}
```
*(Source: `simulator/HAL.cpp:98-111`)*

### Integration with `apeconsole`
Utilities like `apeconsole` [utils/apeconsole/main.cpp:72-129]() invoke `HAL_init()` and poll shared memory (`SHM.RcpuPrintfBuffer`) using memory barriers and read/write pointers to stream debug logs from the BCM5719 firmware in real time.

Sources: `simulator/HAL.cpp`, `utils/apeconsole/main.cpp`

---

# Page: Generated Simulation Bindings

# Generated Simulation Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/simulator.cmake](cmake/simulator.cmake)
- [libs/elfio/elfio/elfio_section.hpp](libs/elfio/elfio/elfio_section.hpp)
- [libs/elfio/elfio/elfio_segment.hpp](libs/elfio/elfio/elfio_segment.hpp)
- [simulator/APE_DEVICE.cpp](simulator/APE_DEVICE.cpp)
- [simulator/APE_DEVICE1.cpp](simulator/APE_DEVICE1.cpp)
- [simulator/APE_DEVICE1_sim.cpp](simulator/APE_DEVICE1_sim.cpp)
- [simulator/APE_DEVICE2.cpp](simulator/APE_DEVICE2.cpp)
- [simulator/APE_DEVICE2_sim.cpp](simulator/APE_DEVICE2_sim.cpp)
- [simulator/APE_DEVICE3.cpp](simulator/APE_DEVICE3.cpp)
- [simulator/APE_DEVICE3_sim.cpp](simulator/APE_DEVICE3_sim.cpp)
- [simulator/APE_DEVICE_sim.cpp](simulator/APE_DEVICE_sim.cpp)
- [simulator/APE_RX_PORT1.cpp](simulator/APE_RX_PORT1.cpp)
- [simulator/APE_RX_PORT1_sim.cpp](simulator/APE_RX_PORT1_sim.cpp)
- [simulator/APE_RX_PORT2.cpp](simulator/APE_RX_PORT2.cpp)
- [simulator/APE_RX_PORT2_sim.cpp](simulator/APE_RX_PORT2_sim.cpp)
- [simulator/APE_RX_PORT3.cpp](simulator/APE_RX_PORT3.cpp)
- [simulator/APE_RX_PORT3_sim.cpp](simulator/APE_RX_PORT3_sim.cpp)
- [simulator/bcm5719_APE_PERI.cpp](simulator/bcm5719_APE_PERI.cpp)
- [simulator/bcm5719_APE_PERI_sim.cpp](simulator/bcm5719_APE_PERI_sim.cpp)
- [simulator/bcm5719_MII.cpp](simulator/bcm5719_MII.cpp)
- [simulator/bcm5719_MII_sim.cpp](simulator/bcm5719_MII_sim.cpp)
- [simulator/bcm5719_SHM_CHANNEL0_sim.cpp](simulator/bcm5719_SHM_CHANNEL0_sim.cpp)
- [simulator/bcm5719_SHM_CHANNEL1_sim.cpp](simulator/bcm5719_SHM_CHANNEL1_sim.cpp)
- [simulator/bcm5719_SHM_CHANNEL2_sim.cpp](simulator/bcm5719_SHM_CHANNEL2_sim.cpp)
- [simulator/bcm5719_SHM_CHANNEL3_sim.cpp](simulator/bcm5719_SHM_CHANNEL3_sim.cpp)

</details>



## Purpose and Scope
This page details the generated simulation binding files (`*_sim.cpp`) located in the `simulator/` directory. These files form a critical bridge between abstract C++ register models (generated from IP-XACT hardware descriptions) and the host-side simulator execution environment. They register memory-mapped read and write callbacks for hardware blocks including `DEVICE`, `APE`, `SHM`, `MII`, `NVM`, `FILTERS`, and network ports, enabling host utilities and unit tests to emulate hardware register interactions without physical silicon.

---

## Simulation Binding Architecture

The simulation bindings operate by intercepting read and write accesses to specific hardware register structures. For each hardware block, a corresponding initialization function—such as `init_APE_DEVICE_sim` or `init_bcm5719_MII_sim`—assigns base memory addresses and registers callback hooks (`installReadCallback` and `installWriteCallback`) for every register field within that block.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["HostSimulationRuntime"] -->|"invokes"| B["init_APE_DEVICE_sim"]
        B -->|"assigns base 0xa0040000"| C["DEVICE_t DEVICE"]
        B -->|"registers read/write"| D["MiscellaneousHostControl.r32"]
        D -->|"installReadCallback"| E["read"]
        D -->|"installWriteCallback"| F["write"]
    end
```
*Sources: `simulator/APE_DEVICE_sim.cpp:50-66` [simulator/APE_DEVICE_sim.cpp:50-66]()*

---

## Block-Specific Simulation Bindings

### Device and Multi-Port Device Blocks (`DEVICE`, `DEVICE1-3`)
The BCM5719 features multiple device and port contexts. The simulation bindings for `DEVICE`, `DEVICE1`, `DEVICE2`, and `DEVICE3` configure block-specific base addresses (e.g., `0xa0040000` for `DEVICE`, `0xa0050000` for `DEVICE1`, `0xa0060000` for `DEVICE2`, and `0xa0070000` for `DEVICE3`) and bind the index read/write callback arguments.

Each register in the `DEVICE_t` structure—such as `MiscellaneousHostControl`, `PciState`, `EmacMode`, and `LinkStatusControl`—has its underlying `r32` wrapper bound to the simulator engine.

```mermaid
graph LR
    subcode["Component Mapping Space"]
        API1["init_APE_DEVICE_sim"] -->|Base: 0xa0040000| DEV["DEVICE"]
        API2["init_APE_DEVICE1_sim"] -->|Base: 0xa0050000| DEV1["DEVICE1"]
        API3["init_APE_DEVICE2_sim"] -->|Base: 0xa0060000| DEV2["DEVICE2"]
        API4["init_APE_DEVICE3_sim"] -->|Base: 0xa0070000| DEV3["DEVICE3"]
    end
```
*Sources: `simulator/APE_DEVICE_sim.cpp:50-66` [simulator/APE_DEVICE_sim.cpp:50-66](), `simulator/APE_DEVICE1_sim.cpp:50-66` [simulator/APE_DEVICE1_sim.cpp:50-66](), `simulator/APE_DEVICE2_sim.cpp:50-66` [simulator/APE_DEVICE2_sim.cpp:50-66](), `simulator/APE_DEVICE3_sim.cpp:50-66` [simulator/APE_DEVICE3_sim.cpp:50-66]()*

### MII / PHY Registers (`bcm5719_MII_sim.cpp`)
The Media Independent Interface (MII) block simulation bindings map 16-bit register fields (`r16`) representing PHY control, status, auto-negotiation, and extended counters. The `init_bcm5719_MII_sim` function wires up `MII.Control`, `MII.Status`, and vendor-specific blocks like `_1000baseTControl` and `PhyExtendedControl`.

```cpp
void init_bcm5719_MII_sim(void *base,
    uint32_t (*read)(uint32_t val, uint32_t offset, void *args),
    uint32_t (*write)(uint32_t val, uint32_t offset, void *args))
{
    MII.mIndexReadCallback = read;
    MII.mIndexReadCallbackArgs = base;

    MII.mIndexWriteCallback = write;
    MII.mIndexWriteCallbackArgs = base;

    MII.Control.r16.installReadCallback(read, (uint8_t *)base);
    MII.Control.r16.installWriteCallback(write, (uint8_t *)base);
    // ...
}
```
*Sources: `simulator/bcm5719_MII_sim.cpp:49-63` [simulator/bcm5719_MII_sim.cpp:49-63]()*

---

## Compilation and Build Integration

Simulation bindings are compiled under host-specific configurations defined in `cmake/simulator.cmake`. The build system applies specific compile options (`-DCXX_SIMULATOR`, `-fno-rtti`, `-fno-exceptions`) to ensure compatibility with the host test harness and register wrapper templates.

*Sources: `cmake/simulator.cmake:45-47` [cmake/simulator.cmake:45-47]()*

---

# Page: Build, Packaging, CI and Quality

# Build, Packaging, CI and Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins.groovy](.jenkins.groovy)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [ape/uswid.ini.in](ape/uswid.ini.in)
- [build.sh](build.sh)
- [cmake/arm.cmake](cmake/arm.cmake)
- [cmake/compiler.cmake](cmake/compiler.cmake)
- [cmake/compiler.uswid.ini.in](cmake/compiler.uswid.ini.in)
- [cmake/mips.cmake](cmake/mips.cmake)

</details>



## Purpose and Scope

This page provides a high-level overview of the build orchestration, toolchain integration, packaging, continuous integration (CI), and code quality enforcement for the `bcm5719-fw` project. The build system is anchored by CMake [CMakeLists.txt:1-70]() and orchestrated via shell automation [build.sh:1-114]() to support cross-compilation for MIPS (Stage1) and ARM Cortex-M3 (APE) targets, alongside host-side utilities and simulators. 

For deep technical details on versioning, fwupd packaging, and LVFS distribution, see [Versioning, fwupd and Packaging](#8.1). For details on static analysis, linting, formatting rules, and Jenkins pipeline stages, see [Code Quality, Lint and CI Pipeline](#8.2).

```mermaid
graph TD
    subgraph "Build Orchestration"
        BS[("build.sh")] --> CM["CMakeLists.txt"]
        CM --> CC["cmake/compiler.cmake"]
        CM --> AC["cmake/arm.cmake"]
        CM --> MC["cmake/mips.cmake"]
    end
    subgraph "Targets & Packages"
        AC -->|"arm_add_executable"| APE["APE Firmware"]
        MC -->|"mips_add_executable"| ST1["Stage1 Firmware"]
        CM --> PKG["CPack / fwupd .cab"]
    end
    BS -->|"check-format & test"| QA["Quality Gates"]
```
*Figure 1: High-level build and packaging flow showing core CMake modules and orchestration scripts.*

Sources: `CMakeLists.txt:45-71`, `build.sh:46-115`, `cmake/arm.cmake:45-101`, `cmake/mips.cmake:60-91`, `cmake/compiler.cmake:45-58`

---

## 8.1 Versioning, fwupd and Packaging

The project utilizes automated version discovery, software identification tagging (`uSWID`), and packaging modules to generate release artifacts, source tarballs, and firmware update packages (`.cab`) compatible with `fwupd` and the Linux Vendor Firmware Service (LVFS) [README.md:33-65](). 

Version variables are initialized through CMake modules like `cmake/version.cmake` [CMakeLists.txt:48](), feeding into CPack configuration files and fwupd metadata generators. Executables are embedded with uSWID metadata blocks via helper functions defined in `cmake/uswid.cmake` [CMakeLists.txt:49]() and target-specific configuration templates (e.g., `ape/uswid.ini.in`).

For comprehensive information regarding version scheme injection, CPack archive rules, `fwupd` metainfo/changelog generation, and LVFS distribution workflows, refer to the child page:
*   [Versioning, fwupd and Packaging](#8.1)

Sources: `README.md:33-65`, `CMakeLists.txt:48-53`, `cmake/arm.cmake:72-88`, `ape/uswid.ini.in:1-26`

---

## 8.2 Code Quality, Lint and CI Pipeline

Code standards, formatting compliance, and static analysis are strictly enforced across the codebase using dedicated CMake modules and automated CI stages [.jenkins.groovy:45-129](). 

The build pipeline leverages `clang-format` and static analysis hooks initialized in top-level files such as `cmake/clang-format.cmake` and `cmake/clang-analyzer.cmake` [CMakeLists.txt:55-56](). Target-specific linter configuration files (e.g., `.clang-arm.lnt` and `.clang-mips.lnt`) are dynamically generated during CMake configuration to validate architecture-specific code constraints [cmake/arm.cmake:61](), [cmake/mips.cmake:59](). Continuous integration is managed via `.jenkins.groovy` [.jenkins.groovy:1-129](), executing parallel builds across multiple host environments (`ubuntu-23.10-ppc64le`, `ubuntu-24.04-arm64`, and `freebsd14-arm64`) [.jenkins.groovy:122-129]().

```mermaid
graph TD
    subgraph "CI Pipeline [.jenkins.groovy]"
        ND["node()"] --> PL["parallel()"]
        PL --> UPP["ubuntu-23.10-ppc64le"]
        PL --> UAP["ubuntu-24.04-arm64"]
        PL --> FBP["freebsd14-arm64"]
    end
    subgraph "Quality & Test Stages"
        UPP --> BS["do_build()"]
        BS --> SH["build.sh"]
        SH --> CF["check-format"]
        SH --> CA["clang-analyzer"]
        SH --> TST["cmake --build . --target test"]
    end
```
*Figure 2: Jenkins CI execution pipeline and quality gates.*

For comprehensive documentation on linter integration, banned function headers (`include/banned.h`), test target definitions, and Jenkins stage breakdowns, refer to the child page:
*   [Code Quality, Lint and CI Pipeline](#8.2)

Sources: `.jenkins.groovy:45-130`, `CMakeLists.txt:45-58`, `build.sh:105-110`, `cmake/arm.cmake:61-61`, `cmake/mips.cmake:59-59`

---

# Page: Versioning, fwupd and Packaging

# Versioning, fwupd and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/cpack.cmake](cmake/cpack.cmake)
- [cmake/source_install.cmake.in](cmake/source_install.cmake.in)
- [cmake/uswid.cmake](cmake/uswid.cmake)
- [cmake/version.cmake](cmake/version.cmake)
- [fwupd/CMakeLists.txt](fwupd/CMakeLists.txt)
- [fwupd/changelog.cmake](fwupd/changelog.cmake)
- [fwupd/metainfo.xml.in](fwupd/metainfo.xml.in)
- [stage1/uswid.ini.in](stage1/uswid.ini.in)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [utils/bcmflash/create_header.h](utils/bcmflash/create_header.h)
- [utils/uswidtool.py](utils/uswidtool.py)

</details>



## Purpose and Scope
This page details the build-time version calculation, release packaging, firmware metainfo generation, and distribution pipeline for the BCM5719 firmware repository. It covers the CMake version module (`cmake/version.cmake`), CPack distribution configurations (`cmake/cpack.cmake`), `fwupd`/LVFS cabinet (`.cab`) archive creation (`fwupd/CMakeLists.txt`, `fwupd/changelog.cmake`, `fwupd/metainfo.xml.in`), and uSWID software identification tagging (`cmake/uswid.cmake`, `stage1/uswid.ini.in`).

---

## 1. Version Calculation and Management

The build system determines semantic versioning parameters dynamically from Git repository metadata or a static `version` file included in release archives [cmake/version.cmake:53-116](). 

When inside an active Git repository, `cmake/version.cmake` executes `git describe --abbrev=0 --tags HEAD~1` to locate the previous release tag matching `SEMVER_REGEX` (`v?(0|[1-9]*)\.(0|[0-9]*)\.(0|[0-9]*)`) [cmake/version.cmake:49-75](). It then calculates the patch version increment by counting commits since that tag using `git rev-list --count` [cmake/version.cmake:86-88](), extracts the current commit hash via `git rev-parse HEAD` [cmake/version.cmake:82-84](), and retrieves the commit date and timestamp [cmake/version.cmake:109-115]().

```mermaid
graph TD
    A["Git Repository"] -->|"git describe --tags"| B["cmake/version.cmake"]
    A -->|"git rev-list --count"| B
    C["Release version file"] -->|"FILE(STRINGS)"| B
    B -->|"SET(VERSION_STRING)"| D["VERSION_MAJOR . VERSION_MINOR . VERSION_PATCH"]
    B -->|"add_compile_options"| E["Compiler Definitions (-DVERSION_MAJOR)"]
    B -->|"FILE(WRITE)"| F["Build Directory version & changelog"]
    
    subgraph "Code Entity Space"
        B
        D
        E
        F
    end

    Sources: cmake/version.cmake:45-127
```

### Sources
* `cmake/version.cmake` [cmake/version.cmake:45-127]()

---

## 2. CPack Packaging

Release tarballs and zip archives are configured through `cmake/cpack.cmake` [cmake/cpack.cmake:45-69](). CPack utilizes project version variables established during version calculation to define archive identifiers and vendor details [cmake/cpack.cmake:46-54]().

Binary and source generators are set to `TGZ` and `ZIP` formats [cmake/cpack.cmake:56-58](). Source packaging ignores version-control directories, build trees, and temporary OS files via `CPACK_SOURCE_IGNORE_FILES` [cmake/cpack.cmake:59-64](). Additionally, `cmake/source_install.cmake.in` is configured to install generated `version` and `changelog` artifacts into source release distributions [cmake/cpack.cmake:66-67](), [cmake/source_install.cmake.in:45-54]().

```mermaid
graph TD
    A["Project Version & Metadata"] -->|"cmake/cpack.cmake"| B["CPack Configuration"]
    B -->|"CPack Generator TGZ/ZIP"| C["Binary Archive Output"]
    B -->|"CPack Source Generator"| D["Source Archive Output"]
    B -->|"configure_file"| E["cmake/source_install.cmake.in"]
    E -->|"file(INSTALL)"| F["Installed version & changelog files"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
    end

    Sources: cmake/cpack.cmake:45-70, cmake/source_install.cmake.in:45-54
```

### Sources
* `cmake/cpack.cmake` [cmake/cpack.cmake:45-69]()
* `cmake/source_install.cmake.in` [cmake/source_install.cmake.in:45-54]()

---

## 3. fwupd Metainfo, Changelog Generation and LVFS Distribution

Firmware packages for the Linux Firmware Vendor Service (LVFS) are built using `fwupd/CMakeLists.txt` [fwupd/CMakeLists.txt:1-127]() in conjunction with `gcab`. 

### Cabinet Generation Pipeline
The `CREATE_FWUPD_CAB` function automates the creation of `.fw` payloads and `.cab` archives:
1. Configures `fwupd/metainfo.xml.in` into an AppStream XML metainfo file [fwupd/CMakeLists.txt:58-64]().
2. Invokes `bcmflash` to generate the firmware binary (`.fw`) combining stage1 and APE image resources [fwupd/CMakeLists.txt:66-73]().
3. Packs the metainfo XML and firmware binary into a cabinet file (`.cab`) using `gcab -c -z` [fwupd/CMakeLists.txt:75-83]().

```mermaid
graph TD
    A["fwupd/CMakeLists.txt"] -->|"CREATE_FWUPD_CAB"| B["fwupd/metainfo.xml.in"]
    A -->|"bcmflash tool"| C["Firmware Binary .fw"]
    B -->|"gcab -c -z"| D["Cabinet Archive .cab"]
    C -->|"gcab -c -z"| D
    
    subgraph "Code Entity Space"
        A
        B
        C
        D
    end

    Sources: fwupd/CMakeLists.txt:46-93, fwupd/metainfo.xml.in:1-60
```

### Changelog Parsing
`fwupd/changelog.cmake` parses git logs for specific topics (`LVFS`, `APE`, `Stage1`) [fwupd/changelog.cmake:46-46](). It matches log lines against regular expressions to extract subjects and GitHub issue references, structuring them into HTML list snippets for the `fwupd` release description [fwupd/changelog.cmake:55-93]().

### Metainfo and Board Targets
The metainfo template (`fwupd/metainfo.xml.in`) defines AppStream components, device requirements (requiring `fwupd` >= 1.5.2), and LVFS custom metadata properties (`LVFS::UpdateProtocol`, `LVFS::VersionFormat`) [fwupd/metainfo.xml.in:1-60](). The build system defines targets for supported boards:
* `talos2` (Port 0, restricted to specific IBM/Raptor hardware IDs) [fwupd/CMakeLists.txt:102-106]()
* `blackbird` (Port 2, restricted to Blackbird hardware IDs) [fwupd/CMakeLists.txt:107-113]()
* `kh08p` (Test target without hardware restrictions) [fwupd/CMakeLists.txt:123-127]()

### Sources
* `fwupd/CMakeLists.txt` [fwupd/CMakeLists.txt:1-127]()
* `fwupd/metainfo.xml.in` [fwupd/metainfo.xml.in:1-60]()
* `fwupd/changelog.cmake` [fwupd/changelog.cmake:1-93]()

---

## 4. uSWID Software Identification Tagging

Software Identification (SWID) tags are generated to embed provenance and dependency metadata into firmware builds. `cmake/uswid.cmake` provides helper functions (`USWID_UUID` and `GENERATE_USWID`) to locate `.uswid.ini` configuration files and build compressed uSWID payloads [cmake/uswid.cmake:45-82]().

The utility script `utils/uswidtool.py` wraps the Python uSWID client, ensuring vendored submodules (`python-uswid`, `cbor2`, and `pefile`) are included in the module search path [.gitmodules:8-16](), [utils/uswidtool.py:1-14]().

```mermaid
graph TD
    A[".uswid.ini Configuration"] -->|"GENERATE_USWID"| B["cmake/uswid.cmake"]
    B -->|"utils/uswidtool.py"| C["python-uswid Submodule"]
    C -->|"cbor2 / pefile"| D["Compressed uSWID Payload .uswid"]
    
    subgraph "Code Entity Space"
        B
        C
        D
    end

    Sources: cmake/uswid.cmake:45-82, utils/uswid.cli, utils/uswidtool.py:1-15, stage1/uswid.ini.in:1-26
```

### Sources
* `cmake/uswid.cmake` [cmake/uswid.cmake:45-82]()
* `stage1/uswid.ini.in` [stage1/uswid.ini.in:1-25]()
* `utils/uswidtool.py` [utils/uswidtool.py:1-14]()
* `.gitmodules` [.gitmodules:8-16]()

---

# Page: Code Quality, Lint and CI Pipeline

# Code Quality, Lint and CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang.h.in](.clang.h.in)
- [.clang.lnt.in](.clang.lnt.in)
- [.jenkins.groovy](.jenkins.groovy)
- [README.md](README.md)
- [build.sh](build.sh)
- [cmake/clang-format.cmake](cmake/clang-format.cmake)
- [cmake/lint-dummy.c](cmake/lint-dummy.c)
- [cmake/lint.cmake](cmake/lint.cmake)
- [libs/APE/ape.c](libs/APE/ape.c)
- [libs/APE/include/APE.h](libs/APE/include/APE.h)
- [libs/NVRam/CMakeLists.txt](libs/NVRam/CMakeLists.txt)
- [libs/NVRam/tests/CMakeLists.txt](libs/NVRam/tests/CMakeLists.txt)
- [libs/NVRam/tests/tests.cpp](libs/NVRam/tests/tests.cpp)
- [libs/printf/CMakeLists.txt](libs/printf/CMakeLists.txt)

</details>



## Purpose and Scope
This page details the code quality enforcement, static analysis, formatting rules, linting configurations, testing targets, and continuous integration (CI) pipeline used in the `bcm5719-fw` codebase. It covers the CMake integration for `clang-format`, the PC-lint/FlexeLint template configuration (`.clang.lnt.in`), the automated test suite execution, and the Jenkins multi-architecture pipeline (`.jenkins.groovy`).

Sources: [build.sh:1-114](), [._jenkins.groovy:1-130](), [cmake/clang-format.cmake:1-109](), [._clang-format:1-116]()

---

## 1. Code Formatting with Clang-Format
Code formatting across all C and C++ source files is strictly enforced using `clang-format`. The configuration is defined centrally in `[._clang-format:1-116]()`, which sets style rules such as a column limit of `160` [._clang-format:47-47] and custom brace wrapping behavior [._clang-format:21-39].

CMake integration is implemented in `[cmake/clang-format.cmake:1-109]()`. When `CMAKE_SCRIPT_MODE_FILE` is active, the script parses source files to evaluate formatting compliance or apply modifications in-place [cmake/clang-format.cmake:45-73]. Two custom build targets are registered:
* `clang-format`: Applies formatting in-place across all registered target sources [cmake/clang-format.cmake:77-80].
* `check-format`: Runs in check mode (`-DCHECK=True`), outputting formatting errors and failing the build if any deviations are found [cmake/clang-format.cmake:82-85].

Functions such as `format_sources()` and `format_target_sources()` inspect target source properties, filtering for `.c`, `.cpp`, and `.h` files to append them to the `FORMAT_SOURCES` target property [cmake/clang-format.cmake:87-108].

```mermaid
graph TD
    A["Developer Source Files (.c/.cpp/.h)"] --> B["format_target_sources() / format_sources()"]
    B --> C["clang-format Target Property"]
    C --> D["Custom Target: check-format"]
    C --> E["Custom Target: clang-format"]
    D --> F["cmake/clang-format.cmake (Check Mode)"]
    E --> G["cmake/clang-format.cmake (In-Place Edit)"]
    F --> H[".clang-format Style Spec"]
    G --> H
```
Sources: [cmake/clang-format.cmake:1-109](), [._clang-format:1-116]()

---

## 2. Static Analysis and Linting (`lint.cmake` & `.clang.lnt.in`)
Static analysis and linting configurations bridge GCC-specific syntax extensions with linting tools (such as PC-lint and FlexeLint). The template file `[._clang.lnt.in:1-166]()` acts as the seed file for configuring lint rules [._clang.lnt.in:10-23]. 

It configures preprocessor directives [._clang.lnt.in:28-40], disables obsolete assertion warnings [._clang.lnt.in:44-48], maps file extensions for C++ headers and sources [._clang.lnt.in:66-70], and introduces keyword remappings (`__inline`, `__signed`, `__volatile`, `restrict`, `asm`, `_Static_assert`) to allow FlexeLint to parse GNU C/C++ constructs without generating false positives [._clang.lnt.in:96-146].

Sources: [._clang.lnt.in:1-166]()

---

## 3. Jenkins CI Pipeline (`.jenkins.groovy`)
Automated continuous integration is defined in `[._jenkins.groovy:1-130]`. The pipeline coordinates multi-architecture builds, artifact archiving, static analysis invocation, and artifact verification checks.

The central build helper function `do_build(nodeName, archive, archiveCab, analyze, testArchive)` handles the workspace lifecycle:
1. Cleans the workspace [._jenkins.groovy:49-49].
2. Checks out the repository and assigns the current build description from the latest Git commit subject [._jenkins.groovy:51-60].
3. Invokes `[build.sh:1-114]()`, optionally disabling the clang-analyzer via CMake arguments (`-DDISABLE_CLANG_ANALYZER=True`) depending on the `analyze` flag [._jenkins.groovy:62-72].
4. Archives generated `.zip` and `.tar.gz` build outputs, and optionally `.cab` firmware packages [._jenkins.groovy:74-92].
5. Executes `testArchive` validation steps by unpacking source tarballs and verifying that release packages compile identically [._jenkins.groovy:94-116].

The top-level `node()` block runs multiple target environments in parallel: `ubuntu-23.10-ppc64le`, `ubuntu-24.04-arm64`, and `freebsd14-arm64` [._jenkins.groovy:122-129].

```mermaid
graph TD
    A["Jenkins Pipeline Entry: node()"] --> B["Parallel Execution Matrix"]
    B --> C["ubuntu-23.10-ppc64le"]
    B --> D["ubuntu-24.04-arm64"]
    B --> E["freebsd14-arm64"]
    C --> F["do_build() Function"]
    F --> G["Stage: checkout"]
    G --> H["Stage: build (invokes build.sh)"]
    H --> I{"Analyze Flag Set?"}
    I -->|Yes| J["Run build.sh"]
    I -->|No| K["Run build.sh -DDISABLE_CLANG_ANALYZER=True"]
    J --> L["Stage: archive (.zip, .tar.gz, .cab)"]
    K --> L
    L --> M["Stage: build-release validation"]
    M --> N["Clean Workspace"]
```
Sources: [._jenkins.groovy:1-130](), [build.sh:1-114]()

---

## 4. Test Targets and Verification (`build.sh`)
The top-level compilation and test entry point is `[build.sh:1-114]()`. It automatically detects available CMake and CPack binaries, locates Ninja or falls back to default Makefiles [build.sh:49-89], cleans and recreates the `build/` directory, and invokes CMake configuration and build steps [build.sh:93-103].

Following the primary build target compilation, `build.sh` enforces quality checks sequentially:
* **Format Check**: Executes `cmake --build . --target check-format` to guarantee all sources conform to `[._clang-format:1-116]()` guidelines [build.sh:105-107].
* **Test Execution**: Runs the test suite via `cmake --build . --target test` [build.sh:108-110]. Unit tests (such as those defined for the NVRAM library in `[libs/NVRam/tests/tests.cpp:1-145]()` and registered via `[libs/NVRam/tests/CMakeLists.txt:1-53]()` using Google Test) execute during this phase.
* **Packaging**: Generates binary distribution packages via `cmake --build . --target package` and source archives via `cpack --config ./CPackSourceConfig.cmake` [build.sh:111-114].

Sources: [build.sh:1-114](), [libs/NVRam/tests/tests.cpp:1-145](), [libs/NVRam/tests/CMakeLists.txt:1-53]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins.groovy](.jenkins.groovy)
- [README.md](README.md)
- [ape/CMakeLists.txt](ape/CMakeLists.txt)
- [ape/include/ape_main.h](ape/include/ape_main.h)
- [ape/main.c](ape/main.c)
- [ape/rmu.c](ape/rmu.c)
- [ape/vectors.c](ape/vectors.c)
- [build.sh](build.sh)
- [include/APE_APE.h](include/APE_APE.h)
- [include/APE_APE_PERI.h](include/APE_APE_PERI.h)
- [include/bcm5719_APE.h](include/bcm5719_APE.h)
- [include/bcm5719_APE_PERI.h](include/bcm5719_APE_PERI.h)
- [include/bcm5719_eeprom.h](include/bcm5719_eeprom.h)
- [include/types.h](include/types.h)
- [ipxact/APE_component.xml](ipxact/APE_component.xml)
- [libs/NCSI/include/Ethernet.h](libs/NCSI/include/Ethernet.h)
- [libs/NCSI/include/NCSI.h](libs/NCSI/include/NCSI.h)
- [libs/NCSI/ncsi.c](libs/NCSI/ncsi.c)
- [utils/bcmflash/main.cpp](utils/bcmflash/main.cpp)
- [utils/bcmregtool/main.cpp](utils/bcmregtool/main.cpp)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions for domain-specific terms, hardware blocks, software subsystems, communication protocols, and host utilities used across the `bcm5719-fw` codebase. Each entry details its architectural role, implementation characteristics, and primary code pointers.

---

## Term Definitions

### AEN (Asynchronous Event Notification)
An NC-SI protocol feature that allows the BCM5719 network controller to spontaneously transmit unsolicited event messages (such as link status changes or media disconnects) to the BMC without an explicit preceding request command.
* **Code Pointers:** Implemented within the NC-SI protocol stack [libs/NCSI/ncsi.c:1]() and associated header definitions [libs/NCSI/include/NCSI.h:1]().

### APE (Alternate Processor Engine)
The internal 32-bit ARM Cortex-M3 management processor embedded within the BCM5719. It operates asynchronously from the host CPU and main network data paths, executing out-of-band management firmware such as NC-SI protocol handling and RMU packet processing.
* **Code Pointers:** Defined in register maps [include/bcm5719_APE.h:82](), [include/APE_APE.h:82](), and main execution loop [ape/main.c:7]().

### BMC (Baseboard Management Controller)
An external management controller on the motherboard that communicates with the BCM5719 via sideband interfaces (NC-SI) to perform out-of-band server monitoring and remote administration.
* **Code Pointers:** BMC packet processing and RX/TX handling logic [ape/main.c:193]().

### bcmflash
A host-side utility (`utils/bcmflash/`) responsible for parsing, backing up, restoring, and flashing BCM5719 NVRAM images, updating MAC addresses, and replacing Stage1, Stage2, or APE firmware binaries.
* **Code Pointers:** Main image parsing and storage backend definitions [utils/bcmflash/main.cpp:7]().

### CPMU (Clock Power Management Unit)
The hardware block responsible for managing internal system clocks, power states, and power-saving features across the BCM5719 device.

### CXXRegister
A C++ template wrapper class used by the host simulation and Hardware Access Layer (`utils/cxx-sim/`) to emulate memory-mapped registers, intercepting read and write operations to simulate hardware behavior on a host machine.
* **Code Pointers:** Register template wrapping [include/bcm5719_APE.h:58]().

### elf2ape
A build-time conversion utility that translates standard ELF executable files into specialized APE binary formats required for fast-boot mechanisms and RAM loading (`--apeboot`).

### EM100Pro
A hardware SPI flash emulator tool (LeCroy/Frontline) connected directly to the BCM5719's SPI bus during development. It streams debug printouts and allows rapid firmware iteration without repeatedly reprogramming physical flash chips.
* **Code Pointers:** Console logging support [README.md:173]().

### EMAC (Ethernet MAC)
The Media Access Control hardware blocks within the BCM5719 responsible for Ethernet framing, flow control, checksum offloading, and packet transmission/reception across multiple network ports.

### GRC (Global Register Control)
A centralized hardware control block managing global device resets, clock gating, and configuration registers across the BCM5719 chip.
* **Code Pointers:** Reset timeout definitions [ape/main.c:69]().

### IP-XACT
An IEEE 1685 standard XML-based metadata format used as the single source of truth for BCM5719 hardware register definitions. It drives the automated header regeneration pipeline.
* **Code Pointers:** Component XML structure [ipxact/APE_component.xml:1]().

### MII (Media Independent Interface)
A support library (`libs/MII/`) providing register read/write abstractions (`MII_readRegister`/`MII_writeRegister`) to configure physical layer (PHY) transceivers and manage link auto-negotiation.

### NC-SI (Network Controller Sideband Interface)
An industry-standard management protocol stack implemented in `libs/NCSI/` that handles out-of-band communication between the BMC and the BCM5719 network controller via control command handlers (`gNCSIHandlers`).
* **Code Pointers:** Protocol stack core implementation [libs/NCSI/ncsi.c:67]().

### NVRAM (Non-Volatile RAM)
Serial flash memory attached to the BCM5719 storing persistent configuration parameters, VPD data, code directories, Stage1, Stage2, and APE firmware images.
* **Code Pointers:** EEPROM/NVRAM layout definitions [include/bcm5719_eeprom.h:45]().

### RMU (Remote Management Unit)
The APE subsystem responsible for routing and managing network traffic between the BMC and the external network interface via NC-SI. It includes mechanisms for bad packet recovery and watchdog timers.
* **Code Pointers:** Initialization and control routines [ape/rmu.c:58]().

### RX RISC
MIPS-based receive processor cores embedded in each BCM5719 network function channel. They handle packet receive pre-processing and are initialized, monitored, and synchronized by the APE firmware.
* **Code Pointers:** RX CPU status polling and wait routines [ape/main.c:158]().

### SHM (Shared Memory)
A dual-port shared memory region (`bcm5719_SHM.h`) located within the APE address space that facilitates inter-processor communication, event notifications, command handshakes, and status reporting between the host driver, APE, and MIPS cores.
* **Code Pointers:** Shared memory event handling [ape/main.c:84]().

### Stage1 / Stage2
The multi-phase bootloader architecture of the BCM5719. Stage1 consists of the MIPS-side primary bootcode (`crt.s`, `early_init_hw`) executed immediately out of reset, while Stage2 represents secondary boot images and auxiliary configuration data loaded from NVRAM code directories.
* **Code Pointers:** Image dumping and verification logic [utils/bcmflash/main.cpp:124]().

### uSWID (Micro Software Identification Tag)
Standardized software identification tags embedded into compiled firmware binaries at build time using configuration templates (`uswid.ini.in`) and Python scripts to track software provenance.
* **Code Pointers:** Firmware tagging rules [ape/CMakeLists.txt:76]().

### VPD (Vital Product Data)
Manufacturer-specific configuration and identification data stored within NVRAM (including device serial numbers, assigned MAC addresses, and board layout specifications).
* **Code Pointers:** Data structures and parsing helpers [include/bcm5719_eeprom.h:61]().

---

## Architectural Mapping Diagrams

### Diagram: Domain Subsystems to Code Entities (APE & RMU)

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        APE["Alternate Processor Engine (APE)"]
        RMU["Remote Management Unit (RMU)"]
        NCSI["NC-SI Protocol Stack"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ApeMain["ape/main.c"]
        RmuCode["ape/rmu.c"]
        NcsiCode["libs/NCSI/ncsi.c"]
        ApeHeader["include/bcm5719_APE.h"]
    end

    APE -->|"Initialized by"| ApeMain
    APE -->|"Controlled via"| ApeHeader
    RMU -->|"Configured in"| RmuCode
    NCSI -->|"Processed by"| NcsiCode
```
*Sources: [ape/main.c:7](), [ape/rmu.c:58](), [libs/NCSI/ncsi.c:67](), [include/bcm5719_APE.h:82]()*

### Diagram: Bootloader Phases to Code Entities (Stage1, Stage2, NVRAM)

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        Stage1["Stage1 Bootcode (MIPS RX RISC)"]
        Stage2["Stage2 Bootcode Directory"]
        NVRAM["NVRAM Flash Storage"]
    end

    subgraph CodeSpace["Code Entity Space"]
        BcmFlash["utils/bcmflash/main.cpp"]
        EepromHeader["include/bcm5719_eeprom.h"]
        CrtFile["Stage1 Entry (crt.s)"]
    end

    Stage1 -->|"Initialized via"| CrtFile
    Stage2 -->|"Parsed by"| BcmFlash
    NVRAM -->|"Layout defined in"| EepromHeader
```
*Sources: [utils/bcmflash/main.cpp:124](), [include/bcm5719_eeprom.h:45]()*