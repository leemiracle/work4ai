<!-- source: DeepWiki mcp.deepwiki.com · repo meklort/bcm5719-fw · page 1 Overview · fetched 2026-11-16 -->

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

