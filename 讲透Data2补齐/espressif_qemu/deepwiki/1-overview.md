<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [VERSION](VERSION)
- [block/meson.build](block/meson.build)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/conf.py](docs/conf.py)
- [docs/meson.build](docs/meson.build)
- [docs/sphinx/depfile.py](docs/sphinx/depfile.py)
- [include/qemu/help-texts.h](include/qemu/help-texts.h)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [net/clients.h](net/clients.h)
- [net/meson.build](net/meson.build)
- [scripts/meson-buildoptions.py](scripts/meson-buildoptions.py)
- [scripts/meson-buildoptions.sh](scripts/meson-buildoptions.sh)
- [scripts/modinfo-collect.py](scripts/modinfo-collect.py)
- [scripts/modinfo-generate.py](scripts/modinfo-generate.py)
- [scripts/probe-gdb-support.py](scripts/probe-gdb-support.py)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/avocado/boot_linux.py](tests/avocado/boot_linux.py)
- [tests/avocado/boot_linux_console.py](tests/avocado/boot_linux_console.py)
- [tests/avocado/intel_iommu.py](tests/avocado/intel_iommu.py)
- [tests/avocado/replay_kernel.py](tests/avocado/replay_kernel.py)
- [tests/avocado/reverse_debugging.py](tests/avocado/reverse_debugging.py)
- [tests/avocado/smmu.py](tests/avocado/smmu.py)
- [tests/functional/meson.build](tests/functional/meson.build)
- [tests/functional/qemu_test/utils.py](tests/functional/qemu_test/utils.py)
- [tests/functional/test_aarch64_aspeed.py](tests/functional/test_aarch64_aspeed.py)
- [tests/functional/test_aarch64_sbsaref.py](tests/functional/test_aarch64_sbsaref.py)
- [tests/functional/test_aarch64_sbsaref_alpine.py](tests/functional/test_aarch64_sbsaref_alpine.py)
- [tests/functional/test_aarch64_sbsaref_freebsd.py](tests/functional/test_aarch64_sbsaref_freebsd.py)
- [tests/functional/test_aarch64_tuxrun.py](tests/functional/test_aarch64_tuxrun.py)
- [tests/functional/test_arm_aspeed.py](tests/functional/test_arm_aspeed.py)
- [tests/functional/test_arm_bflt.py](tests/functional/test_arm_bflt.py)
- [tests/functional/test_arm_bpim2u.py](tests/functional/test_arm_bpim2u.py)
- [tests/functional/test_arm_orangepi.py](tests/functional/test_arm_orangepi.py)
- [tests/functional/test_mips64el_tuxrun.py](tests/functional/test_mips64el_tuxrun.py)
- [tests/functional/test_ppc_tuxrun.py](tests/functional/test_ppc_tuxrun.py)
- [tests/functional/test_riscv64_tuxrun.py](tests/functional/test_riscv64_tuxrun.py)
- [tests/functional/test_riscv_opensbi.py](tests/functional/test_riscv_opensbi.py)
- [tests/functional/test_rx_gdbsim.py](tests/functional/test_rx_gdbsim.py)
- [tests/functional/test_s390x_ccw_virtio.py](tests/functional/test_s390x_ccw_virtio.py)
- [tests/functional/test_s390x_topology.py](tests/functional/test_s390x_topology.py)
- [tests/functional/test_sh4_tuxrun.py](tests/functional/test_sh4_tuxrun.py)
- [tests/include/meson.build](tests/include/meson.build)
- [tests/meson.build](tests/meson.build)
- [trace-events](trace-events)
- [ui/meson.build](ui/meson.build)

</details>



The **Espressif QEMU fork** is a specialized version of the upstream QEMU emulator designed to provide high-fidelity hardware emulation for Espressif Systems' SoCs, including the **ESP32**, **ESP32-S3**, and **ESP32-C3** families. It allows developers to run, debug, and test firmware—including ESP-IDF applications—on a virtualized representation of the hardware.

Built upon the standard QEMU architecture, this fork integrates custom CPU models (Xtensa LX6/LX7 and Espressif RISC-V) and a rich set of peripheral models to match the memory maps and hardware behavior of physical silicon.

### System Architecture and Code Mapping

QEMU bridges the gap between a "Guest" (the firmware being emulated) and the "Host" (the machine running QEMU). In this fork, the Guest is typically an Espressif SoC. The emulation is driven by the **Tiny Code Generator (TCG)**, which translates Guest instructions into Host machine code at runtime.

#### Architecture Components to Code Entities
The following diagram illustrates how high-level architectural concepts map to specific entities within the codebase.

**Diagram: System Architecture to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Host Environment"
        "Build_System"["Build System"]
        "CLI_Entry"["CLI Entry Point"]
    end

    subgraph "QEMU Core Engine"
        "TCG_JIT"["TCG JIT Engine (accel/tcg/)"]
        "QOM"["QEMU Object Model (qom/)"]
        "SoftMMU"["Memory Subsystem (system/physmem.c)"]
    end

    subgraph "Espressif Target Emulation"
        "ESP32_Machine"["ESP32 Machine (hw/xtensa/esp32.c)"]
        "ESP32C3_Machine"["ESP32-C3 Machine (hw/riscv/esp32c3.c)"]
        "Xtensa_CPU"["Xtensa LX6/LX7 CPU (target/xtensa/)"]
        "RISCV_CPU"["EspRISCV CPU (target/riscv/esp_cpu.c)"]
        "ESP_Peripherals"["ESP Peripherals (hw/char/esp32_uart.c, etc)"]
    end

    "Build_System" -->|"Generates"| "config-host.mak"
    "CLI_Entry" -->|"Instantiates"| "QOM"
    "QOM" -->|"Defines"| "ESP32_Machine"
    "QOM" -->|"Defines"| "ESP32C3_Machine"
    "ESP32_Machine" -->|"Uses"| "Xtensa_CPU"
    "ESP32C3_Machine" -->|"Uses"| "RISCV_CPU"
    "TCG_JIT" -->|"Translates"| "Xtensa_CPU"
    "TCG_JIT" -->|"Translates"| "RISCV_CPU"
    "SoftMMU" -->|"Maps"| "ESP_Peripherals"
```
**Sources:**
- `accel/tcg/`: TCG JIT Engine [MAINTAINERS:158-158]()
- `qom/`: QEMU Object Model framework [MAINTAINERS:2848-2848]()
- `system/physmem.c`: Core memory management [MAINTAINERS:2721-2721]()
- `target/xtensa/`: Xtensa CPU architecture support [MAINTAINERS:371-371]()
- `target/riscv/`: RISC-V CPU architecture support [MAINTAINERS:323-323]()
- `hw/`: Hardware peripheral and machine definitions [MAINTAINERS:1292-1292]()

---

### Supported Targets

This fork supports three primary SoC families, each with distinct CPU architectures and peripheral sets.

| SoC Family | CPU Architecture | Core Count | QEMU Machine Type | Key Files |
| :--- | :--- | :--- | :--- | :--- |
| **ESP32** | Xtensa LX6 | Dual-Core | `esp32` | `target/xtensa/`, `hw/xtensa/esp32.c` |
| **ESP32-S3** | Xtensa LX7 | Dual-Core | `esp32s3` | `target/xtensa/`, `hw/xtensa/esp32s3.c` |
| **ESP32-C3** | RISC-V (Custom) | Single-Core | `esp32c3` | `target/riscv/esp_cpu.c`, `hw/riscv/esp32c3.c` |

For detailed hardware specifications and emulation status, see [Espressif SoC Emulation](#2).

---

### Build and Configuration Lifecycle

The build process involves a multi-stage pipeline using a shell-based `configure` script that wraps the **Meson** build system.

**Diagram: Build Process Flow**
```mermaid
graph LR
    "User" -- "./configure" --> "Configure_Script"["configure (Shell)"]
    "Configure_Script" -- "Generate" --> "Config_Host"["config-host.mak"]
    "Configure_Script" -- "Invoke" --> "Meson_Setup"["meson setup (Python)"]
    "Meson_Setup" -- "Parse" --> "Meson_Build"["meson.build"]
    "Meson_Build" -- "Generate" --> "Ninja_Rules"["build.ninja"]
    "User" -- "make" --> "Makefile_Wrapper"["Makefile"]
    "Makefile_Wrapper" -- "Run" --> "Ninja"["ninja (C++)"]
    "Ninja" -- "Link" --> "QEMU_Binary"["qemu-system-xtensa / qemu-system-riscv32"]
```

#### Key Build Entities:
- **`configure`**: The entry point for build configuration. It detects host capabilities and sets up the build directory [configure:1-60]().
- **`meson.build`**: The primary build definition file, managing dependencies, compiler flags, and source sets [meson.build:1-20]().
- **`Makefile`**: A compatibility wrapper that delegates the actual build work to `ninja` [Makefile:162-171]().

For a step-by-step guide, see [Getting Started: Building and Configuration](#1.1).

---

### CI/CD and Quality Assurance

The codebase includes extensive infrastructure for automated testing and continuous integration to ensure the stability of both the core engine and the Espressif-specific additions.

- **Unit Testing**: Tests individual components in isolation [tests/unit/]().
- **QTest**: A protocol for testing hardware device models without running a full guest OS [tests/qtest/]().
- **Functional Testing**: Python-based tests that boot kernels and verify system-level behavior [tests/functional/meson.build:1-5]().

For more information on the release process and automated pipelines, see [CI/CD and Release Infrastructure](#1.2).

**Sources:**
- `configure`: Shell script for build initialization [configure:1-60]()
- `meson.build`: Main build system definition [meson.build:1-100]()
- `Makefile`: Build system wrapper [Makefile:1-171]()
- `tests/Makefile.include`: Test suite definitions [tests/Makefile.include:1-35]()
- `VERSION`: Project versioning [VERSION:1-1]()

---

