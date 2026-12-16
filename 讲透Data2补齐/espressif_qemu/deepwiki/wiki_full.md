# Page: Overview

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

# Page: Getting Started: Building and Configuration

# Getting Started: Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [block/meson.build](block/meson.build)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/conf.py](docs/conf.py)
- [docs/meson.build](docs/meson.build)
- [docs/sphinx/depfile.py](docs/sphinx/depfile.py)
- [hw/arm/Kconfig](hw/arm/Kconfig)
- [hw/mips/boston.c](hw/mips/boston.c)
- [hw/misc/Kconfig](hw/misc/Kconfig)
- [hw/misc/meson.build](hw/misc/meson.build)
- [hw/misc/stm32l4x5_rcc.c](hw/misc/stm32l4x5_rcc.c)
- [hw/misc/trace-events](hw/misc/trace-events)
- [hw/xen/xen_pt_load_rom.c](hw/xen/xen_pt_load_rom.c)
- [include/hw/misc/stm32l4x5_rcc.h](include/hw/misc/stm32l4x5_rcc.h)
- [include/hw/misc/stm32l4x5_rcc_internals.h](include/hw/misc/stm32l4x5_rcc_internals.h)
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
- [tests/include/meson.build](tests/include/meson.build)
- [tests/meson.build](tests/meson.build)
- [trace-events](trace-events)
- [ui/meson.build](ui/meson.build)

</details>



This page provides a technical guide to the build system of the Espressif QEMU fork. It describes the interaction between the legacy `configure` shell script, the Meson build engine, and the Makefile wrapper used for day-to-day development.

## 1. Build System Architecture

The QEMU build process is a multi-stage pipeline. It begins with a shell-based configuration script that probes the host environment and ends with a Ninja-based execution of the build graph.

### Build Pipeline Data Flow
The following diagram illustrates how configuration state flows from the user's command line through the various build entities.

**Diagram: Configuration and Build Flow**
```mermaid
graph TD
    User["User/Developer"] -- "1. ./configure --target-list=..." --> Config["configure (Shell Script)"]
    Config -- "2. Generate config-host.mak" --> HostMak["config-host.mak"]
    Config -- "3. Generate config.status" --> ConfigStatus["config.status"]
    Config -- "4. Invoke" --> MesonSetup["meson setup"]
    
    MesonSetup -- "5. Read" --> MesonBuild["meson.build"]
    MesonSetup -- "6. Read" --> MesonOpt["meson_options.txt"]
    
    MesonBuild -- "7. Generate" --> NinjaFile["build.ninja"]
    
    User -- "8. make" --> Makefile["Makefile (Wrapper)"]
    Makefile -- "9. Invoke" --> Ninja["ninja"]
    Ninja -- "10. Read" --> NinjaFile
    Ninja -- "11. Compile" --> Binaries["qemu-system-xtensa / qemu-system-riscv32"]

    subgraph "Code Entity Space"
        Config
        MesonBuild
        Makefile
        MesonOpt
    end
```
**Sources:** [configure:1-60](), [Makefile:81-134](), [meson.build:1-24]()

---

## 2. The Configure Script

The `configure` script is the primary entry point. While QEMU has migrated much of its logic to Meson, `configure` remains responsible for:
1.  **Environment Sanitization:** Unsetting variables like `CLICOLOR_FORCE` or `CDPATH` that might interfere with tool behavior [configure:8-11]().
2.  **In-Tree Build Redirection:** If run inside the source tree, it automatically creates a `build/` directory and generates a `GNUmakefile` to redirect all subsequent `make` calls to that directory [configure:16-60]().
3.  **Feature Probing:** Parsing command-line arguments (e.g., `--cc`, `--extra-cflags`, `--cross-prefix`) and performing basic compiler checks via `do_cc` and `compile_object` [configure:104-125](), [configure:198-241]().
4.  **Meson Invocation:** Translating QEMU-style options into Meson-compatible arguments and triggering the Meson setup phase [configure:81-89]().

### Key Configure Options for Espressif Targets
| Option | Description | Recommended for Espressif |
| :--- | :--- | :--- |
| `--target-list` | Comma-separated list of architectures to build. | `xtensa-softmmu,riscv32-softmmu` |
| `--enable-debug` | Enables debug symbols and disables optimizations. | Useful for peripheral development. |
| `--extra-cflags` | Passes additional flags to the C compiler. | Used for specific host optimizations. |
| `--cross-prefix` | Prefix for cross-compilation toolchains. | Used when building for non-x86 hosts. |

**Sources:** [configure:198-241](), [scripts/meson-buildoptions.sh:2-90]()

---

## 3. Meson Build System

Meson is the core build engine. It defines the dependency graph and handles the logic for conditional compilation based on Kconfig and system-level features.

### Project Definition and Global State
The root `meson.build` initializes the project, requiring Meson version >= 1.5.0 [meson.build:1](). It defines global variables such as `host_os`, `cpu`, and the target directories parsed from the configuration [meson.build:22-54]().

### Source Sets and Conditional Compilation
QEMU uses a "source set" abstraction (via the `ss` module) to manage code [meson.build:19]().
*   `system_ss`: Sources for system emulation (SoftMMU).
*   `specific_ss`: Sources that must be compiled per-target (e.g., CPU translation logic).
*   `hw_ss`: Hardware device models.

For Espressif SoCs, peripheral models are added to `system_ss` based on Kconfig symbols:
```meson
# Example from hw/misc/meson.build
system_ss.add(when: 'CONFIG_XTENSA_ESP32', if_true: files(
  'esp32_dport.c',
  'esp32_rng.c',
  'esp32_rtc_cntl.c'
))
```
**Sources:** [meson.build:19](), [hw/misc/meson.build:139-149]()

---

## 4. The Makefile Wrapper

The top-level `Makefile` is a wrapper that bridges GNU Make to Ninja. It ensures that `config-host.mak` is up to date and triggers a re-run of `configure` if the environment changes [Makefile:81-89]().

### Key Targets
*   `all`: The default target, which invokes `ninja` to build all binaries [Makefile:33]().
*   `clean`: Removes build artifacts via `ninja -t clean` [Makefile:198]().
*   `distclean`: Completely removes the build directory and generated makefiles [Makefile:201]().
*   `check`: Runs the test suite, including `qtest` and functional tests [tests/Makefile.include:170-172]().

### Ninja Integration
The Makefile calculates `NINJAFLAGS` based on the `-j` (jobs) and `-k` (keep-going) flags passed to `make` [Makefile:145-152](). It then uses the `run-ninja` target to execute the build [Makefile:166-171]().

**Sources:** [Makefile:81-108](), [Makefile:138-171](), [tests/Makefile.include:3-35]()

---

## 5. Build Patterns

### Out-of-Tree Builds
The recommended pattern for development is an out-of-tree build. This keeps the source tree clean and allows multiple configurations (e.g., one for debug, one for release) from the same source.

```bash
mkdir build-debug
cd build-debug
../configure --enable-debug --target-list=xtensa-softmmu
make -j$(nproc)
```
The `Makefile` includes a check to prevent building in an out-of-tree directory if the source tree has already been used for an in-tree build [Makefile:52-58]().

### Cross-Compilation
To build QEMU for a different host (e.g., building Windows binaries on Linux), use the `--cross-prefix` option. This informs `configure` to use specific cross-compilers for the host [configure:177-184]().

**Sources:** [configure:13-60](), [Makefile:52-58](), [configure:201-203]()

---

## 6. Implementation Summary

### Build Entity Map
The following table maps high-level build concepts to the specific files and logic implementing them.

| Concept | Code Entity / File | Role |
| :--- | :--- | :--- |
| **Option Definition** | `meson_options.txt` | Defines the schema for build-time features [meson_options.txt:44-117](). |
| **Option Help** | `scripts/meson-buildoptions.sh` | Generated script providing the help text for `configure --help` [scripts/meson-buildoptions.sh:2-91](). |
| **Machine Config** | `hw/arm/Kconfig` | Defines hardware dependencies (e.g., `ARM_VIRT` selects `PL011`) [hw/arm/Kconfig:1-23](). |
| **Trace Gen** | `trace-events` | Defines instrumentation points processed by `tracetool` [trace-events:1-27](). |
| **Object Model** | `meson.build` | Logic for linking libraries like `pixman` or `glib` [meson.build:1-16](). |

**Sources:** [meson_options.txt:1-117](), [scripts/meson-buildoptions.sh:1-91](), [hw/arm/Kconfig:1-40](), [trace-events:1-27]()

---

# Page: CI/CD and Release Infrastructure

# CI/CD and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.d/base.yml](.gitlab-ci.d/base.yml)
- [.gitlab-ci.d/buildtest-template.yml](.gitlab-ci.d/buildtest-template.yml)
- [.gitlab-ci.d/buildtest.yml](.gitlab-ci.d/buildtest.yml)
- [.gitlab-ci.d/cirrus.yml](.gitlab-ci.d/cirrus.yml)
- [.gitlab-ci.d/container-core.yml](.gitlab-ci.d/container-core.yml)
- [.gitlab-ci.d/container-cross.yml](.gitlab-ci.d/container-cross.yml)
- [.gitlab-ci.d/container-template.yml](.gitlab-ci.d/container-template.yml)
- [.gitlab-ci.d/containers.yml](.gitlab-ci.d/containers.yml)
- [.gitlab-ci.d/crossbuild-template.yml](.gitlab-ci.d/crossbuild-template.yml)
- [.gitlab-ci.d/crossbuilds.yml](.gitlab-ci.d/crossbuilds.yml)
- [.gitlab-ci.d/opensbi.yml](.gitlab-ci.d/opensbi.yml)
- [.gitlab-ci.d/opensbi/Dockerfile](.gitlab-ci.d/opensbi/Dockerfile)
- [.gitlab-ci.d/qemu-project.yml](.gitlab-ci.d/qemu-project.yml)
- [.gitlab-ci.d/windows.yml](.gitlab-ci.d/windows.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [.travis.yml](.travis.yml)
- [migration/vmstate-types.c](migration/vmstate-types.c)
- [rust/meson.build](rust/meson.build)
- [rust/qemu-api-macros/README.md](rust/qemu-api-macros/README.md)
- [rust/qemu-api-macros/meson.build](rust/qemu-api-macros/meson.build)
- [scripts/analyze-migration.py](scripts/analyze-migration.py)
- [scripts/archive-source.sh](scripts/archive-source.sh)
- [scripts/ci/gitlab-ci-section](scripts/ci/gitlab-ci-section)
- [scripts/make-release](scripts/make-release)
- [scripts/undefsym.py](scripts/undefsym.py)
- [subprojects/.gitignore](subprojects/.gitignore)
- [subprojects/dtc.wrap](subprojects/dtc.wrap)
- [subprojects/keycodemapdb.wrap](subprojects/keycodemapdb.wrap)
- [tests/docker/Makefile.include](tests/docker/Makefile.include)
- [tests/docker/docker.py](tests/docker/docker.py)
- [tests/lcitool/mappings.yml](tests/lcitool/mappings.yml)
- [tests/lcitool/refresh](tests/lcitool/refresh)
- [tests/qemu-iotests/277](tests/qemu-iotests/277)
- [tests/qemu-iotests/277.out](tests/qemu-iotests/277.out)
- [tests/qemu-iotests/nbd-fault-injector.py](tests/qemu-iotests/nbd-fault-injector.py)

</details>



The Espressif QEMU fork utilizes a multi-tiered continuous integration and release infrastructure to ensure the stability of emulated ESP32, ESP32-S3, and ESP32-C3 targets. This system integrates GitLab CI for primary pipelines, Docker for reproducible build environments, and specialized scripts for generating production-ready archives and firmware bundles.

## CI/CD Pipeline Architecture

The project primarily uses GitLab CI, defined in [.gitlab-ci.yml:1-5](), organized into three major stages: `generate_version`, `build`, and `deploy`.

### 1. Version Generation
The `generate_version` job dynamically creates a version string based on Git tags or short SHAs. This version is exported as a `version.env` artifact used by subsequent stages to name release binaries [.gitlab-ci.yml:6-21]().

### 2. Build Infrastructure
Builds are executed within specialized Docker containers. The pipeline includes:
*   **Native Linux Builds**: Targets like `xtensa-softmmu` and `riscv32-softmmu` are built using the `.build_linux_template` [.gitlab-ci.yml:25-44]().
*   **Cross-Platform Builds**: QEMU is cross-compiled for various architectures (ARM, MIPS, PowerPC, etc.) and Operating Systems (Windows via MSYS2, macOS, and FreeBSD) [.gitlab-ci.d/crossbuilds.yml:1-203]().
*   **Windows (MSYS2)**: A dedicated job `msys2-64bit` runs on Windows runners, installing dependencies via `pacman` and building with `mingw-w64-x86_64-gcc` [.gitlab-ci.d/windows.yml:1-107]().

### 3. Deployment and Release
The `upload_to_http` job handles the publication of build artifacts. It generates SHA256 checksums for all archives and uploads them to Espressif's internal or public servers [.gitlab-ci.yml:72-101]().

**Sources:**
* [.gitlab-ci.yml:1-130]()
* [.gitlab-ci.d/windows.yml:1-107]()
* [.gitlab-ci.d/crossbuilds.yml:1-203]()

---

## Docker-Based Build Environment

QEMU uses a sophisticated Docker infrastructure to provide consistent build environments across different distributions.

### Image Management
Images are managed via `tests/docker/Makefile.include`. The system supports:
*   **Standard Distributions**: Alpine, Fedora, Debian, and Ubuntu images [.gitlab-ci.d/containers.yml:5-25]().
*   **Lcitool Integration**: The `tests/lcitool/refresh` script automates the generation of Dockerfiles and Cirrus CI variables by pulling metadata from the `libvirt-ci` project [tests/lcitool/refresh:1-170]().
*   **Cross-Build Containers**: Specialized containers (e.g., `debian-xtensa-cross`) are built to include cross-compilers for guest architecture testing [tests/docker/Makefile.include:113-119]().

### Execution Flow
The `tests/docker/docker.py` script acts as a wrapper around `docker` or `podman` [tests/docker/docker.py:19-21](). It handles:
1.  **Engine Selection**: Automatically detects if `docker` or `podman` is available [tests/docker/docker.py:74-93]().
2.  **Binfmt_misc Support**: Allows running foreign architecture containers by checking for `binfmt_misc` interpreters [tests/docker/docker.py:163-195]().
3.  **Caching**: Uses `DOCKER_BUILDKIT=1` for efficient layer caching during image construction [tests/docker/Makefile.include:41-45]().

**Sources:**
* [tests/docker/Makefile.include:1-180]()
* [tests/docker/docker.py:1-235]()
* [tests/lcitool/refresh:1-170]()

---

## Release and Archiving Infrastructure

The release process ensures that the source code and its submodules are correctly bundled for external distribution.

### Source Archiving
The `scripts/archive-source.sh` script is responsible for creating a deterministic tarball of the repository. It includes submodules by iterating through the git tree, ensuring that a "standalone" build is possible without internet access [tests/docker/Makefile.include:31-32]().

### Release Artifact Data Flow
The following diagram illustrates how code moves from the repository to a final release archive.

**Release Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        GitRepo["Git Repository"]
        Submodules["Git Submodules"]
    end

    subgraph "Processing Space (scripts/)"
        ArchiveScript["archive-source.sh"]
        ConfigureScript["configure-native.sh"]
        MakeRelease["make-release"]
    end

    subgraph "Build Space (Docker)"
        BuildContainer["qemu-build:7"]
        Ninja["ninja -C build install"]
    end

    GitRepo --> ArchiveScript
    Submodules --> ArchiveScript
    ArchiveScript --> BuildContainer
    ConfigureScript --> BuildContainer
    BuildContainer --> Ninja
    Ninja --> Tarball["qemu-TARGET-VERSION.tar.xz"]
    Tarball --> Checksum["sha256sum"]
```

**Sources:**
* [.gitlab-ci.yml:42-52]()
* [tests/docker/Makefile.include:26-34]()
* [scripts/archive-source.sh]()

---

## Testing Integration in CI

The CI infrastructure runs multiple test suites to prevent regressions in the Espressif-specific hardware models.

### Test Categories
| Test Type | Implementation | Description |
| :--- | :--- | :--- |
| **Check-Unit** | `make check-unit` | Tests core utility libraries and QAPI [.gitlab-ci.d/buildtest.yml:23]() |
| **QTest** | `make check-qtest` | Drives device models via a socket protocol [.gitlab-ci.d/buildtest.yml:23]() |
| **Functional** | `make check-functional` | Full system boot tests using Python/Avocado [.gitlab-ci.d/buildtest.yml:32]() |
| **TCG Tests** | `make check-tcg` | Validates CPU instruction translation [.travis.yml:113]() |

### CI Job Matrix
The `buildtest.yml` file defines a matrix of builds across different OS distributions to ensure compatibility:
*   **Fedora**: Used for testing Rust-enabled builds and crypto backends (Nettle/Gcrypt) [.gitlab-ci.d/buildtest.yml:110-121]().
*   **Debian**: Used for cross-compilation testing and crash-testing devices [.gitlab-ci.d/buildtest.yml:66-108]().
*   **CentOS**: Focuses on module support and dtrace backends [.gitlab-ci.d/buildtest.yml:169-181]().

**Sources:**
* [.gitlab-ci.d/buildtest.yml:1-181]()
* [.travis.yml:82-240]()

---

## External CI Providers

While GitLab CI is the primary driver, other providers are used for specific environments:

### Travis CI
Used primarily for non-x86 host testing (AArch64, PPC64, S390x). It utilizes `ccache` for build acceleration and performs `check-tcg` to validate the Tiny Code Generator [.travis.yml:1-116]().

### Cirrus CI
Delegated for tasks requiring non-Linux kernels.
*   **FreeBSD**: Validates the build on FreeBSD 14 using the `pkg` manager [.gitlab-ci.d/cirrus.yml:49-61]().
*   **macOS**: Builds on Apple Silicon (M1/M2) runners using `brew` [.gitlab-ci.d/cirrus.yml:63-76]().

The Cirrus configuration is generated dynamically by replacing template variables in `.gitlab-ci.d/cirrus/build.yml` with values from `.vars` files generated by `lcitool` [.gitlab-ci.d/cirrus.yml:23-45]().

**Sources:**
* [.travis.yml:1-152]()
* [.gitlab-ci.d/cirrus.yml:1-76]()
* [tests/lcitool/refresh:81-85]()

---

## Code Entity Mapping

The following diagram bridges the high-level CI stages to the specific scripts and configuration files that implement them.

**CI/CD Code Entity Map**
```mermaid
graph LR
    subgraph "GitLab CI Entities"
        CI_YML[".gitlab-ci.yml"]
        BUILD_TEMPLATE[".build_linux_template"]
        STAGE_DEPLOY["upload_to_http"]
    end

    subgraph "Docker Entities"
        DOCKER_PY["tests/docker/docker.py"]
        DOCKER_MK["tests/docker/Makefile.include"]
        LCITOOL["tests/lcitool/refresh"]
    end

    subgraph "Script Entities"
        ARCHIVE["scripts/archive-source.sh"]
        CONFIG_SH[".github/workflows/scripts/configure-native.sh"]
    end

    CI_YML -- "Extends" --> BUILD_TEMPLATE
    BUILD_TEMPLATE -- "Calls" --> CONFIG_SH
    BUILD_TEMPLATE -- "Uses" --> DOCKER_MK
    DOCKER_MK -- "Executes" --> DOCKER_PY
    DOCKER_MK -- "Generates src with" --> ARCHIVE
    LCITOOL -- "Generates recipes for" --> DOCKER_MK
    STAGE_DEPLOY -- "Uploads artifacts from" --> CI_YML
```

**Sources:**
* [.gitlab-ci.yml:25-85]()
* [tests/docker/Makefile.include:1-50]()
* [tests/docker/docker.py:1-100]()
* [tests/lcitool/refresh:1-100]()

---

# Page: Espressif SoC Emulation

# Espressif SoC Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/xtensa/pic_cpu.c](hw/xtensa/pic_cpu.c)
- [include/exec/breakpoint.h](include/exec/breakpoint.h)
- [target/alpha/translate.c](target/alpha/translate.c)
- [target/mips/tcg/fpu_helper.c](target/mips/tcg/fpu_helper.c)
- [target/mips/tcg/sysemu/lcsr_helper.c](target/mips/tcg/sysemu/lcsr_helper.c)
- [target/riscv/bitmanip_helper.c](target/riscv/bitmanip_helper.c)
- [target/riscv/cpu-qom.h](target/riscv/cpu-qom.h)
- [target/riscv/cpu.c](target/riscv/cpu.c)
- [target/riscv/cpu.h](target/riscv/cpu.h)
- [target/riscv/cpu_bits.h](target/riscv/cpu_bits.h)
- [target/riscv/cpu_cfg.h](target/riscv/cpu_cfg.h)
- [target/riscv/cpu_helper.c](target/riscv/cpu_helper.c)
- [target/riscv/cpu_vendorid.h](target/riscv/cpu_vendorid.h)
- [target/riscv/csr.c](target/riscv/csr.c)
- [target/riscv/debug.c](target/riscv/debug.c)
- [target/riscv/debug.h](target/riscv/debug.h)
- [target/riscv/fpu_helper.c](target/riscv/fpu_helper.c)
- [target/riscv/gdbstub.c](target/riscv/gdbstub.c)
- [target/riscv/helper.h](target/riscv/helper.h)
- [target/riscv/insn32.decode](target/riscv/insn32.decode)
- [target/riscv/insn_trans/trans_privileged.c.inc](target/riscv/insn_trans/trans_privileged.c.inc)
- [target/riscv/insn_trans/trans_rva.c.inc](target/riscv/insn_trans/trans_rva.c.inc)
- [target/riscv/insn_trans/trans_rvb.c.inc](target/riscv/insn_trans/trans_rvb.c.inc)
- [target/riscv/insn_trans/trans_rvbf16.c.inc](target/riscv/insn_trans/trans_rvbf16.c.inc)
- [target/riscv/insn_trans/trans_rvd.c.inc](target/riscv/insn_trans/trans_rvd.c.inc)
- [target/riscv/insn_trans/trans_rvf.c.inc](target/riscv/insn_trans/trans_rvf.c.inc)
- [target/riscv/insn_trans/trans_rvh.c.inc](target/riscv/insn_trans/trans_rvh.c.inc)
- [target/riscv/insn_trans/trans_rvi.c.inc](target/riscv/insn_trans/trans_rvi.c.inc)
- [target/riscv/insn_trans/trans_rvm.c.inc](target/riscv/insn_trans/trans_rvm.c.inc)
- [target/riscv/insn_trans/trans_rvv.c.inc](target/riscv/insn_trans/trans_rvv.c.inc)
- [target/riscv/insn_trans/trans_rvvk.c.inc](target/riscv/insn_trans/trans_rvvk.c.inc)
- [target/riscv/insn_trans/trans_rvzacas.c.inc](target/riscv/insn_trans/trans_rvzacas.c.inc)
- [target/riscv/insn_trans/trans_rvzfh.c.inc](target/riscv/insn_trans/trans_rvzfh.c.inc)
- [target/riscv/insn_trans/trans_svinval.c.inc](target/riscv/insn_trans/trans_svinval.c.inc)
- [target/riscv/insn_trans/trans_xthead.c.inc](target/riscv/insn_trans/trans_xthead.c.inc)
- [target/riscv/internals.h](target/riscv/internals.h)
- [target/riscv/kvm/kvm-cpu.c](target/riscv/kvm/kvm-cpu.c)
- [target/riscv/kvm/kvm_riscv.h](target/riscv/kvm/kvm_riscv.h)
- [target/riscv/kvm/meson.build](target/riscv/kvm/meson.build)
- [target/riscv/machine.c](target/riscv/machine.c)
- [target/riscv/op_helper.c](target/riscv/op_helper.c)
- [target/riscv/pmp.c](target/riscv/pmp.c)
- [target/riscv/pmp.h](target/riscv/pmp.h)
- [target/riscv/pmu.c](target/riscv/pmu.c)
- [target/riscv/pmu.h](target/riscv/pmu.h)
- [target/riscv/tcg/tcg-cpu.c](target/riscv/tcg/tcg-cpu.c)
- [target/riscv/tcg/tcg-cpu.h](target/riscv/tcg/tcg-cpu.h)
- [target/riscv/trace-events](target/riscv/trace-events)
- [target/riscv/translate.c](target/riscv/translate.c)
- [target/riscv/vcrypto_helper.c](target/riscv/vcrypto_helper.c)
- [target/riscv/vector_helper.c](target/riscv/vector_helper.c)
- [target/riscv/vector_internals.c](target/riscv/vector_internals.c)
- [target/riscv/vector_internals.h](target/riscv/vector_internals.h)
- [target/riscv/xthead.decode](target/riscv/xthead.decode)
- [target/sh4/cpu.c](target/sh4/cpu.c)
- [target/sh4/cpu.h](target/sh4/cpu.h)
- [target/sh4/gdbstub.c](target/sh4/gdbstub.c)
- [target/sh4/helper.c](target/sh4/helper.c)
- [target/sh4/helper.h](target/sh4/helper.h)
- [target/sh4/op_helper.c](target/sh4/op_helper.c)
- [target/sh4/translate.c](target/sh4/translate.c)
- [target/xtensa/cpu.c](target/xtensa/cpu.c)
- [target/xtensa/cpu.h](target/xtensa/cpu.h)
- [target/xtensa/dbg_helper.c](target/xtensa/dbg_helper.c)
- [target/xtensa/exc_helper.c](target/xtensa/exc_helper.c)
- [target/xtensa/fpu_helper.c](target/xtensa/fpu_helper.c)
- [target/xtensa/gdbstub.c](target/xtensa/gdbstub.c)
- [target/xtensa/helper.c](target/xtensa/helper.c)
- [target/xtensa/helper.h](target/xtensa/helper.h)
- [target/xtensa/mmu_helper.c](target/xtensa/mmu_helper.c)
- [target/xtensa/op_helper.c](target/xtensa/op_helper.c)
- [target/xtensa/overlay_tool.h](target/xtensa/overlay_tool.h)
- [target/xtensa/translate.c](target/xtensa/translate.c)
- [target/xtensa/win_helper.c](target/xtensa/win_helper.c)
- [tests/tcg/sh4/Makefile.target](tests/tcg/sh4/Makefile.target)
- [tests/tcg/sh4/test-addv.c](tests/tcg/sh4/test-addv.c)
- [tests/tcg/sh4/test-macl.c](tests/tcg/sh4/test-macl.c)
- [tests/tcg/sh4/test-macw.c](tests/tcg/sh4/test-macw.c)
- [tests/tcg/sh4/test-subv.c](tests/tcg/sh4/test-subv.c)

</details>



This page provides a high-level overview of the Espressif Systems SoC (System-on-Chip) families supported in this QEMU fork. The emulation focuses on providing accurate CPU models and peripheral subsystems to support firmware development and testing for the ESP32, ESP32-S3, and ESP32-C3 series.

## Supported SoC Families

The emulation is divided into three primary families based on their CPU architectures and peripheral generations. While they share some common logic, each is implemented as a distinct machine type in QEMU.

| SoC Family | CPU Architecture | Core Count | Primary CPU Type |
|---|---|---|---|
| **ESP32** | Xtensa LX6 | Dual-Core | `TYPE_ESP32_CPU` |
| **ESP32-S3** | Xtensa LX7 | Dual-Core | `TYPE_ESP32S3_CPU` |
| **ESP32-C3** | RISC-V (RV32IMC) | Single-Core | `TYPE_RISCV_CPU_BASE32` |

### ESP32 (Xtensa LX6)
The ESP32 is the legacy dual-core Xtensa machine. It features a complex interrupt controller (`esp32_intc`) and a wide array of peripherals including dual UARTs, SPI, I2C, and hardware crypto accelerators.
For details, see [ESP32 Machine (Xtensa LX6 Dual-Core)](#2.1).

### ESP32-S3 (Xtensa LX7)
The ESP32-S3 upgrades the architecture to Xtensa LX7 and introduces Tensilica Instruction Extensions (TIE) for AI acceleration. The QEMU implementation includes support for these custom instructions via `translate_tie_esp32s3.c`. It also features an updated DMA model (GDMA).
For details, see [ESP32-S3 Machine (Xtensa LX7 Dual-Core)](#2.2).

### ESP32-C3 (RISC-V)
The ESP32-C3 marks the transition to the RISC-V architecture. The QEMU model uses the `EspRISCVCPU` which extends the standard RISC-V core to support Espressif-specific interrupt matrix logic and custom CSRs for cycle counting and debugging.
For details, see [ESP32-C3 Machine (RISC-V Single-Core)](#2.3).

---

## Architectural Overview

The following diagram illustrates how the Espressif-specific CPU types integrate with the standard QEMU CPU hierarchies.

### CPU Entity Relationship
```mermaid
graph TD
    subgraph "Standard QEMU Base"
        [CPUState] --> [ArchCPU]
    end

    subgraph "Xtensa Target Space"
        [ArchCPU] --> [XtensaCPU]
        [XtensaCPU] --> [TYPE_ESP32_CPU]
        [XtensaCPU] --> [TYPE_ESP32S3_CPU]
    end

    subgraph "RISC-V Target Space"
        [ArchCPU] --> [RISCVCPU]
        [RISCVCPU] --> [EspRISCVCPU]
    end

    [CPUXtensaState] --- [XtensaCPU]
    [CPURISCVState] --- [RISCVCPU]
```
**Sources:**
- `target/riscv/cpu.h:197-246` (Definition of `CPURISCVState`)
- `target/riscv/cpu.c:38-44` (RISC-V CPU type definitions)
- `target/xtensa/cpu.h:1-100` (Xtensa CPU state and structure)

---

## Shared Peripheral Model

Espressif SoCs utilize a "Peripheral Matrix" approach where many hardware blocks (UART, SPI, Timers) share similar register layouts across generations, with minor version-specific differences.

### Common Components
*   **UART:** Implemented via `esp32_uart` and its variants.
*   **Interrupts:** Handled via architecture-specific controllers (Xtensa `intc` vs RISC-V `intmatrix`).
*   **Memory Map:** Each SoC defines its own `MemoryRegion` layout, including Internal SRAM, ROM, and Flash mapping via the SPI controller.
*   **GDMA:** A shared DMA engine used in S3 and C3 models to offload data transfers from the CPU.

### Peripheral Bus Mapping
```mermaid
graph LR
    subgraph "CPU Core"
        [CPU_Exec_Loop]
    end

    [CPU_Exec_Loop] -- "AddressSpace" --> [MemoryRegion]

    subgraph "Shared Peripheral Space"
        [MemoryRegion] -- "0x60000000" --> [esp32_uart]
        [MemoryRegion] -- "0x60002000" --> [esp32_spi]
        [MemoryRegion] -- "0x6001F000" --> [esp32_timer]
    end

    [esp32_uart] --- [Chardev_Backend]
    [esp32_spi] --- [m25p80_Flash]
```
**Sources:**
- `target/riscv/cpu_helper.c:38-65` (MMU index and address space handling)
- `target/riscv/translate.c:59-124` (DisasContext and memory index mapping)
- `target/xtensa/translate.c:128-194` (Xtensa global memory and register initialization)

For a deep dive into individual peripheral implementations, see [Shared ESP Peripheral Implementations](#2.4).

---

## CPU Execution and Translation

All Espressif targets utilize QEMU's Tiny Code Generator (TCG).
*   **Xtensa:** Translation is handled in `target/xtensa/translate.c`.
*   **RISC-V:** Translation is handled in `target/riscv/translate.c` using a `decodetree` approach defined in `target/riscv/insn32.decode`.

### Translation Pipeline
1.  **Fetch:** Instructions are fetched from the emulated memory regions.
2.  **Decode:** 
    *   Xtensa uses a manual decoder for LX6/LX7.
    *   RISC-V uses `decode_insn32` [target/riscv/translate.c:214-220]().
3.  **Translate:** Instructions are converted to TCG Ops. For complex operations (like RISC-V Vectors), "Helpers" are invoked.
    *   Example: `gen_helper_vsetvl` [target/riscv/vector_helper.c:34-88]().

**Sources:**
- `target/riscv/translate.c:1-150` (Main RISC-V translation routines)
- `target/riscv/insn32.decode:1-130` (RISC-V instruction patterns)
- `target/xtensa/translate.c:1-100` (Main Xtensa translation routines)

---

# Page: ESP32 Machine (Xtensa LX6 Dual-Core)

# ESP32 Machine (Xtensa LX6 Dual-Core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/block/Kconfig](hw/block/Kconfig)
- [hw/block/m25p80.c](hw/block/m25p80.c)
- [hw/block/m25p80_sfdp.c](hw/block/m25p80_sfdp.c)
- [hw/block/m25p80_sfdp.h](hw/block/m25p80_sfdp.h)
- [hw/block/meson.build](hw/block/meson.build)
- [hw/block/nand.c](hw/block/nand.c)
- [hw/block/pflash_cfi01.c](hw/block/pflash_cfi01.c)
- [hw/block/pflash_cfi02.c](hw/block/pflash_cfi02.c)
- [hw/char/omap_uart.c](hw/char/omap_uart.c)
- [hw/dma/omap_dma.c](hw/dma/omap_dma.c)
- [hw/gpio/omap_gpio.c](hw/gpio/omap_gpio.c)
- [hw/gpio/zaurus.c](hw/gpio/zaurus.c)
- [hw/misc/aspeed_xdma.c](hw/misc/aspeed_xdma.c)
- [hw/misc/sbsa_ec.c](hw/misc/sbsa_ec.c)
- [hw/sd/Kconfig](hw/sd/Kconfig)
- [hw/sd/allwinner-sdhost.c](hw/sd/allwinner-sdhost.c)
- [hw/sd/aspeed_sdhci.c](hw/sd/aspeed_sdhci.c)
- [hw/sd/bcm2835_sdhost.c](hw/sd/bcm2835_sdhost.c)
- [hw/sd/cadence_sdhci.c](hw/sd/cadence_sdhci.c)
- [hw/sd/core.c](hw/sd/core.c)
- [hw/sd/dwc_sdmmc.c](hw/sd/dwc_sdmmc.c)
- [hw/sd/meson.build](hw/sd/meson.build)
- [hw/sd/npcm7xx_sdhci.c](hw/sd/npcm7xx_sdhci.c)
- [hw/sd/omap_mmc.c](hw/sd/omap_mmc.c)
- [hw/sd/pl181.c](hw/sd/pl181.c)
- [hw/sd/sd.c](hw/sd/sd.c)
- [hw/sd/sdhci-internal.h](hw/sd/sdhci-internal.h)
- [hw/sd/sdhci-pci.c](hw/sd/sdhci-pci.c)
- [hw/sd/sdhci.c](hw/sd/sdhci.c)
- [hw/sd/sdmmc-internal.h](hw/sd/sdmmc-internal.h)
- [hw/sd/ssi-sd.c](hw/sd/ssi-sd.c)
- [hw/sd/trace-events](hw/sd/trace-events)
- [hw/xtensa/pic_cpu.c](hw/xtensa/pic_cpu.c)
- [include/hw/arm/sharpsl.h](include/hw/arm/sharpsl.h)
- [include/hw/block/flash.h](include/hw/block/flash.h)
- [include/hw/misc/aspeed_xdma.h](include/hw/misc/aspeed_xdma.h)
- [include/hw/sd/allwinner-sdhost.h](include/hw/sd/allwinner-sdhost.h)
- [include/hw/sd/aspeed_sdhci.h](include/hw/sd/aspeed_sdhci.h)
- [include/hw/sd/cadence_sdhci.h](include/hw/sd/cadence_sdhci.h)
- [include/hw/sd/dwc_sdmmc.h](include/hw/sd/dwc_sdmmc.h)
- [include/hw/sd/sd.h](include/hw/sd/sd.h)
- [include/hw/sd/sdcard_legacy.h](include/hw/sd/sdcard_legacy.h)
- [include/hw/sd/sdhci.h](include/hw/sd/sdhci.h)
- [target/alpha/translate.c](target/alpha/translate.c)
- [target/sh4/cpu.c](target/sh4/cpu.c)
- [target/sh4/cpu.h](target/sh4/cpu.h)
- [target/sh4/gdbstub.c](target/sh4/gdbstub.c)
- [target/sh4/helper.c](target/sh4/helper.c)
- [target/sh4/helper.h](target/sh4/helper.h)
- [target/sh4/op_helper.c](target/sh4/op_helper.c)
- [target/sh4/translate.c](target/sh4/translate.c)
- [target/xtensa/cpu.c](target/xtensa/cpu.c)
- [target/xtensa/cpu.h](target/xtensa/cpu.h)
- [target/xtensa/dbg_helper.c](target/xtensa/dbg_helper.c)
- [target/xtensa/exc_helper.c](target/xtensa/exc_helper.c)
- [target/xtensa/fpu_helper.c](target/xtensa/fpu_helper.c)
- [target/xtensa/gdbstub.c](target/xtensa/gdbstub.c)
- [target/xtensa/helper.c](target/xtensa/helper.c)
- [target/xtensa/helper.h](target/xtensa/helper.h)
- [target/xtensa/mmu_helper.c](target/xtensa/mmu_helper.c)
- [target/xtensa/op_helper.c](target/xtensa/op_helper.c)
- [target/xtensa/overlay_tool.h](target/xtensa/overlay_tool.h)
- [target/xtensa/translate.c](target/xtensa/translate.c)
- [target/xtensa/win_helper.c](target/xtensa/win_helper.c)
- [tests/tcg/sh4/Makefile.target](tests/tcg/sh4/Makefile.target)
- [tests/tcg/sh4/test-addv.c](tests/tcg/sh4/test-addv.c)
- [tests/tcg/sh4/test-macl.c](tests/tcg/sh4/test-macl.c)
- [tests/tcg/sh4/test-macw.c](tests/tcg/sh4/test-macw.c)
- [tests/tcg/sh4/test-subv.c](tests/tcg/sh4/test-subv.c)

</details>



This page provides technical documentation for the ESP32 SoC emulation in QEMU. The ESP32 is a dual-core system based on the Tensilica Xtensa LX6 microprocessor architecture, featuring a rich set of peripherals, integrated memory, and wireless connectivity (simulated via virtual interfaces).

## Architecture and CPU Model

The ESP32 machine emulates the dual-core Xtensa LX6 architecture. In QEMU, this is represented by the `TYPE_ESP32_CPU` class, which inherits from the base Xtensa CPU model.

### CPU Configuration
The CPU cores are instantiated using the `XtensaCPU` structure. Each core maintains its own register file, special-purpose registers (SRs), and user-defined registers (URs).

*   **Registers**: Each core has 16 general-purpose physical registers (`cpu_R`), 16 floating-point registers (`cpu_FR`), and various special registers including `PC`, `PS` (Processor Status), and `VECBASE` [target/xtensa/translate.c:52-65](), [target/xtensa/cpu.h:152-167]().
*   **Windowed Registers**: The LX6 uses a windowed register mechanism, managed via `WINDOW_BASE` and `WINDOW_START` SRs [target/xtensa/cpu.h:121-122]().
*   **Execution State**: The CPU state includes `runstall` (used for core synchronization and power management) and `pending_irq_level` [target/xtensa/cpu.c:71]().

### Dual-Core Synchronization
The dual-core nature is handled by instantiating two `XtensaCPU` objects. Interrupts and shared memory access are coordinated through the system bus and the `esp32_intc` (Interrupt Controller).

| Code Entity | Role |
| :--- | :--- |
| `XtensaCPU` | Main CPU object structure [target/xtensa/cpu.h:31]() |
| `CPUXtensaState` | Internal CPU state (registers, TLB, etc.) [target/xtensa/cpu.h:216]() |
| `xtensa_cpu_reset_hold` | Handles CPU reset, initializing `PC` to the reset vector [target/xtensa/cpu.c:96-108]() |

**Sources:** [target/xtensa/cpu.c:43-212](), [target/xtensa/cpu.h:37-231](), [target/xtensa/translate.c:52-194]()

## Memory Map and Storage

The ESP32 utilizes a complex memory map that aliases internal SRAM, Flash (via Instruction/Data Cache), and external PSRAM into the Xtensa address space.

### SPI Flash Emulation (`m25p80`)
External storage is typically an SPI Flash chip. QEMU uses the `m25p80` model to emulate these devices.
*   **Implementation**: `FlashPartInfo` structures define the characteristics of supported chips (e.g., `w25q32fv`, `gd25q32`) [hw/block/m25p80.c:55-80]().
*   **Data Flow**: The flash is connected via the SPI controller. Commands like `ERASE_SECTOR` (0xd8) or `READ` are processed in `m25p80.c` [hw/block/m25p80.c:68-69]().

### SDMMC Controller
The ESP32 includes an SD/MMC Host Controller based on the SDHCI standard.
*   **Class**: `TYPE_SYSBUS_SDHCI` handles the register interface and DMA [hw/sd/sdhci.c:43-46]().
*   **SD Card**: The controller interacts with an `SDState` object representing the memory card, supporting the SD Physical Layer Specification v2.00 [hw/sd/sd.c:1-3]().

### Data Flow: SD/MMC Command Execution
The following diagram illustrates the interaction between the SDHCI controller and the SD card model.

Title: SDMMC Command Path
```mermaid
graph TD
    subgraph "SDHCI Controller (hw/sd/sdhci.c)"
        A["sdhci_write()"] -- "Command Reg" --> B["sdhci_send_command()"]
        B -- "Transfer Data" --> C["sdhci_do_adma()"]
    end
    subgraph "SD Card Model (hw/sd/sd.c)"
        B -- "SDRequest" --> D["sd_do_command()"]
        C -- "Read/Write" --> E["sd_read_byte() / sd_write_byte()"]
        D -- "Lookup" --> F["SDProto (sd_proto_spi/emmc)"]
    end
    F -- "Handler" --> G["sd_cmd_handler"]
```
**Sources:** [hw/sd/sd.c:120-186](), [hw/sd/sdhci.c:50-193](), [hw/block/m25p80.c:47-179]()

## Peripherals and I/O

The ESP32 machine implements a suite of peripherals essential for IoT applications.

### Interrupt Controller (`esp32_intc`)
The interrupt matrix allows mapping 71 internal peripheral interrupt sources to 32 CPU interrupts.
*   **Logic**: Managed via `INTSET`, `INTCLEAR`, and `INTENABLE` special registers [target/xtensa/cpu.h:153-155]().
*   **Level Handling**: Supports high-priority interrupts and edge/level triggered logic [target/xtensa/cpu.h:65-68]().

### Peripheral Set
*   **UART**: Standard serial communication for console I/O.
*   **Timers**: Includes the 64-bit General Purpose Timers (TIMG) and the System Timer.
*   **GPIO**: Emulates the GPIO matrix and pin multiplexing.
*   **Crypto**: Accelerators for AES, SHA, and RSA are modeled as memory-mapped I/O (MMIO) devices.
*   **eFuse**: Permanent storage for system configuration and MAC addresses.

### Virtual RGB Framebuffer (`esp_rgb`)
A virtual display peripheral allows the ESP32 to output graphical data. This is typically mapped to a specific memory region where the guest writes pixel data, which QEMU then renders via its UI frontends (GTK/SDL).

## System Initialization and Reset

The machine initialization process sets up the address space and attaches the dual cores to the shared bus.

Title: ESP32 Machine Initialization and Code Entities
```mermaid
graph LR
    subgraph "Machine Init"
        M["esp32_machine_init()"] --> C1["xtensa_cpu_create_with_clock()"]
        M --> FLASH["m25p80_realize()"]
        M --> INTC["esp32_intc_realize()"]
    end
    subgraph "CPU Realization (target/xtensa/cpu.c)"
        C1 --> R["xtensa_cpu_realizefn()"]
        R --> I["xtensa_irq_init()"]
        R --> V["qemu_init_vcpu()"]
    end
    subgraph "Reset Path"
        RST["xtensa_cpu_reset_hold()"] --> VEC["env->pc = ResetVector"]
        VEC -- "Source" --> CFG["XtensaConfig->exception_vector"]
    end
```

### Key Functions
*   `xtensa_cpu_initfn`: Initializes the `CPUXtensaState` and attaches the input clock [target/xtensa/cpu.c:183-201]().
*   `xtensa_cpu_realizefn`: Completes CPU setup, including GDB register mapping and VCPU thread creation [target/xtensa/cpu.c:160-181]().
*   `xtensa_translate_init`: Initializes the TCG (Tiny Code Generator) global memory locations for registers [target/xtensa/translate.c:103-194]().

**Sources:** [target/xtensa/cpu.c:96-138](), [target/xtensa/cpu.c:160-212](), [target/xtensa/translate.c:103-157]()

---

# Page: ESP32-S3 Machine (Xtensa LX7 Dual-Core)

# ESP32-S3 Machine (Xtensa LX7 Dual-Core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/display/macfb.c](hw/display/macfb.c)
- [hw/display/trace-events](hw/display/trace-events)
- [hw/display/vhost-user-gpu-pci.c](hw/display/vhost-user-gpu-pci.c)
- [hw/display/vhost-user-gpu.c](hw/display/vhost-user-gpu.c)
- [hw/display/vhost-user-vga.c](hw/display/vhost-user-vga.c)
- [hw/display/virtio-gpu-base.c](hw/display/virtio-gpu-base.c)
- [hw/display/virtio-gpu-gl.c](hw/display/virtio-gpu-gl.c)
- [hw/display/virtio-gpu-pci-gl.c](hw/display/virtio-gpu-pci-gl.c)
- [hw/display/virtio-gpu-pci.c](hw/display/virtio-gpu-pci.c)
- [hw/display/virtio-gpu-udmabuf.c](hw/display/virtio-gpu-udmabuf.c)
- [hw/display/virtio-gpu-virgl.c](hw/display/virtio-gpu-virgl.c)
- [hw/display/virtio-gpu.c](hw/display/virtio-gpu.c)
- [hw/display/virtio-vga-gl.c](hw/display/virtio-vga-gl.c)
- [hw/display/virtio-vga.c](hw/display/virtio-vga.c)
- [hw/xtensa/pic_cpu.c](hw/xtensa/pic_cpu.c)
- [include/hw/display/macfb.h](include/hw/display/macfb.h)
- [include/hw/virtio/virtio-gpu-bswap.h](include/hw/virtio/virtio-gpu-bswap.h)
- [include/hw/virtio/virtio-gpu.h](include/hw/virtio/virtio-gpu.h)
- [target/alpha/translate.c](target/alpha/translate.c)
- [target/sh4/cpu.c](target/sh4/cpu.c)
- [target/sh4/cpu.h](target/sh4/cpu.h)
- [target/sh4/gdbstub.c](target/sh4/gdbstub.c)
- [target/sh4/helper.c](target/sh4/helper.c)
- [target/sh4/helper.h](target/sh4/helper.h)
- [target/sh4/op_helper.c](target/sh4/op_helper.c)
- [target/sh4/translate.c](target/sh4/translate.c)
- [target/xtensa/cpu.c](target/xtensa/cpu.c)
- [target/xtensa/cpu.h](target/xtensa/cpu.h)
- [target/xtensa/dbg_helper.c](target/xtensa/dbg_helper.c)
- [target/xtensa/exc_helper.c](target/xtensa/exc_helper.c)
- [target/xtensa/fpu_helper.c](target/xtensa/fpu_helper.c)
- [target/xtensa/gdbstub.c](target/xtensa/gdbstub.c)
- [target/xtensa/helper.c](target/xtensa/helper.c)
- [target/xtensa/helper.h](target/xtensa/helper.h)
- [target/xtensa/mmu_helper.c](target/xtensa/mmu_helper.c)
- [target/xtensa/op_helper.c](target/xtensa/op_helper.c)
- [target/xtensa/overlay_tool.h](target/xtensa/overlay_tool.h)
- [target/xtensa/translate.c](target/xtensa/translate.c)
- [target/xtensa/win_helper.c](target/xtensa/win_helper.c)
- [tests/tcg/sh4/Makefile.target](tests/tcg/sh4/Makefile.target)
- [tests/tcg/sh4/test-addv.c](tests/tcg/sh4/test-addv.c)
- [tests/tcg/sh4/test-macl.c](tests/tcg/sh4/test-macl.c)
- [tests/tcg/sh4/test-macw.c](tests/tcg/sh4/test-macw.c)
- [tests/tcg/sh4/test-subv.c](tests/tcg/sh4/test-subv.c)

</details>



This page documents the emulation of the Espressif ESP32-S3 SoC within QEMU. The ESP32-S3 is a dual-core system based on the Xtensa LX7 architecture, featuring advanced AI instructions (TIE), a rich set of security peripherals, and high-performance DMA (GDMA).

## Xtensa LX7 CPU Core

The ESP32-S3 uses two Xtensa LX7 cores (Pro CPU and App CPU). In QEMU, these are represented by the `TYPE_ESP32S3_CPU` class, which extends the base Xtensa CPU model.

### Instruction Set Extensions (TIE)
The LX7 core in the ESP32-S3 includes significant Tensilica Instruction Extensions (TIE) for AI and signal processing.
*   **Translation**: Instruction translation is handled in `translate.c` [target/xtensa/translate.c:1-50](), with specific S3-related TIE support implemented in `translate_tie_esp32s3.c`.
*   **Register Files**: The LX7 core defines several register files beyond the standard AR (Address Registers), including floating-point and boolean registers [target/xtensa/translate.c:105-156]().
*   **Windowed Registers**: Supports the Xtensa windowed register option, managed via `WINDOW_BASE` and `WINDOW_START` Special Registers (SRs) [target/xtensa/cpu.h:121-122]().

### CPU State and Initialization
The `CPUXtensaState` structure maintains the register state, including 256 Special Registers (SRs) and 256 User Registers (URs) [target/xtensa/translate.c:60-61]().

| Entity | Code Identifier | Role |
| :--- | :--- | :--- |
| **CPU Class** | `TYPE_ESP32S3_CPU` | QOM Type for the S3 core |
| **State Struct** | `CPUXtensaState` | Holds PC, GPRs, SRs, and URs [target/xtensa/cpu.h:141-180]() |
| **Reset Handler** | `xtensa_cpu_reset_hold` | Initializes PC to `EXC_RESET0` and sets default PS [target/xtensa/cpu.c:96-138]() |
| **Clocking** | `cpu->clock` | Input clock managed via `clk-in` [target/xtensa/cpu.c:198-199]() |

**Sources**: [target/xtensa/cpu.c:1-212](), [target/xtensa/cpu.h:1-254](), [target/xtensa/translate.c:1-196]()

## System Architecture and Data Flow

The ESP32-S3 machine coordinates the dual cores, the interrupt matrix, and the peripheral bus.

### Code-to-System Mapping: Dual-Core Execution
The following diagram illustrates how the QEMU translation loop interacts with the Xtensa LX7 state for the ESP32-S3.

```mermaid
graph TD
    subgraph "CPU Core (TYPE_ESP32S3_CPU)"
        A["translator_loop()"] --> B["xtensa_tr_translate_insn()"]
        B --> C["translate_tie_esp32s3.c"]
        B --> D["translate.c"]
        C & D --> E["TCG Opcode Generation"]
    end

    subgraph "State Management (CPUXtensaState)"
        E --> F["cpu_pc"]
        E --> G["cpu_SR[PS]"]
        E --> H["cpu_R[16] (Windowed)"]
    end

    I["xtensa_cpu_reset_hold()"] --> F
    J["xtensa_cpu_realizefn()"] --> K["xtensa_irq_init()"]
```
**Sources**: [target/xtensa/cpu.c:160-181](), [target/xtensa/translate.c:128-196](), [target/xtensa/cpu.h:141-167]()

## Peripheral Subsystem

The ESP32-S3 introduces several new peripheral models compared to the original ESP32.

### Interrupt Controller (INTC)
The S3 utilizes an Interrupt Matrix that allows mapping any of the internal peripheral interrupt sources to any of the CPU's 32 interrupts.
*   **Internal IRQs**: Managed via `INTSET`, `INTCLEAR`, and `INTENABLE` Special Registers [target/xtensa/cpu.h:153-155]().
*   **CPU Interaction**: The `xtensa_irq_init` function sets up the interface between the peripheral bus and the core's interrupt lines [target/xtensa/cpu.c:167]().

### Security and Acceleration
The ESP32-S3 machine emulates the following hardware accelerators:
1.  **XTS-AES**: Flash encryption support.
2.  **SHA/RSA/HMAC/DS**: Cryptographic hardware offload.
3.  **PMS (Permission Management System)**: Security filtering for memory access.

### General DMA (GDMA)
Unlike previous chips, the S3 uses a centralized GDMA engine.
*   **Implementation**: Channels are shared across peripherals (SPI, UART, etc.).
*   **Data Flow**: Peripherals request DMA transfers through a standardized interface, allowing high-speed movement between internal SRAM and peripheral FIFOs.

### Memory Map Highlights
| Region | Address Range | Purpose |
| :--- | :--- | :--- |
| **Instruction RAM** | `0x40370000` | Internal IRAM0 |
| **Data RAM** | `0x3FC88000` | Internal DRAM0 |
| **Peripheral Bus** | `0x60000000` | Hardware registers (UART, SPI, etc.) |
| **External Flash** | `0x3C000000` | Mapped via Cache/MMU |

**Sources**: [target/xtensa/cpu.h:37-100](), [target/xtensa/cpu.c:183-201]()

## Clock and Reset
The clock subsystem for the ESP32-S3 is more complex than its predecessors, involving a `System Control` (SYSCON) block that manages various clock gates.
*   **Clock Input**: The CPU core receives a clock signal via the `clk-in` clock port [target/xtensa/cpu.c:198]().
*   **Frequency**: Default frequency is typically derived from the `XtensaConfig` provided during machine initialization [target/xtensa/cpu.c:199]().

## Code Entity Relationships

The following diagram maps the logical hardware components to their specific implementation classes and files in the codebase.

```mermaid
graph LR
    subgraph "Machine Logic"
        M["ESP32-S3 Machine"] --> CPUP["Pro CPU (Xtensa LX7)"]
        M --> CPUA["App CPU (Xtensa LX7)"]
    end

    subgraph "Core Implementation"
        CPUP & CPUA -- "Class" --> T["TYPE_ESP32S3_CPU"]
        T -- "State" --> S["CPUXtensaState"]
        T -- "ISA" --> I["xtensa-isa.c"]
    end

    subgraph "Peripherals"
        GDMA["GDMA Controller"] --> SRAM["Internal SRAM"]
        INTC["Interrupt Matrix"] --> CPUP
        INTC --> CPUA
    end

    subgraph "Files"
        S -- "Defined in" --> H["target/xtensa/cpu.h"]
        T -- "Realized in" --> C["target/xtensa/cpu.c"]
    end
```
**Sources**: [target/xtensa/cpu.c:33-55](), [target/xtensa/cpu.h:28-35](), [target/xtensa/cpu.c:183-212]()

## Memory Management (MMU/MPU)
The ESP32-S3 supports Region Protection and Translation.
*   **Options**: Managed through `XTENSA_OPTION_REGION_PROTECTION` and `XTENSA_OPTION_MMU` [target/xtensa/cpu.h:85-88]().
*   **Cache**: The S3 includes `CACHEATTR` and `MEMCTL` registers to control cacheability and memory attributes for specific address ranges [target/xtensa/cpu.h:133-134]().
*   **Privilege Levels**: Controlled via the `PS` (Processor Status) register's Ring bits [target/xtensa/cpu.h:175-176]().

**Sources**: [target/xtensa/cpu.h:169-181](), [target/xtensa/cpu.c:109-115]()

---

# Page: ESP32-C3 Machine (RISC-V Single-Core)

# ESP32-C3 Machine (RISC-V Single-Core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/devices/riscv32-softmmu/default.mak](configs/devices/riscv32-softmmu/default.mak)
- [configs/devices/riscv64-softmmu/default.mak](configs/devices/riscv64-softmmu/default.mak)
- [hw/char/riscv_htif.c](hw/char/riscv_htif.c)
- [hw/intc/riscv_aclint.c](hw/intc/riscv_aclint.c)
- [hw/intc/riscv_aplic.c](hw/intc/riscv_aplic.c)
- [hw/intc/riscv_imsic.c](hw/intc/riscv_imsic.c)
- [hw/intc/sifive_plic.c](hw/intc/sifive_plic.c)
- [hw/misc/mchp_pfsoc_ioscb.c](hw/misc/mchp_pfsoc_ioscb.c)
- [hw/misc/mchp_pfsoc_sysreg.c](hw/misc/mchp_pfsoc_sysreg.c)
- [hw/riscv/Kconfig](hw/riscv/Kconfig)
- [hw/riscv/boot.c](hw/riscv/boot.c)
- [hw/riscv/esp32c3.c](hw/riscv/esp32c3.c)
- [hw/riscv/meson.build](hw/riscv/meson.build)
- [hw/riscv/microchip_pfsoc.c](hw/riscv/microchip_pfsoc.c)
- [hw/riscv/opentitan.c](hw/riscv/opentitan.c)
- [hw/riscv/shakti_c.c](hw/riscv/shakti_c.c)
- [hw/riscv/sifive_e.c](hw/riscv/sifive_e.c)
- [hw/riscv/sifive_u.c](hw/riscv/sifive_u.c)
- [hw/riscv/spike.c](hw/riscv/spike.c)
- [hw/riscv/virt.c](hw/riscv/virt.c)
- [hw/timer/ibex_timer.c](hw/timer/ibex_timer.c)
- [include/exec/breakpoint.h](include/exec/breakpoint.h)
- [include/hw/char/riscv_htif.h](include/hw/char/riscv_htif.h)
- [include/hw/intc/riscv_aclint.h](include/hw/intc/riscv_aclint.h)
- [include/hw/intc/riscv_aplic.h](include/hw/intc/riscv_aplic.h)
- [include/hw/intc/riscv_imsic.h](include/hw/intc/riscv_imsic.h)
- [include/hw/intc/sifive_plic.h](include/hw/intc/sifive_plic.h)
- [include/hw/misc/esp32c3_reg.h](include/hw/misc/esp32c3_reg.h)
- [include/hw/misc/mchp_pfsoc_ioscb.h](include/hw/misc/mchp_pfsoc_ioscb.h)
- [include/hw/misc/mchp_pfsoc_sysreg.h](include/hw/misc/mchp_pfsoc_sysreg.h)
- [include/hw/riscv/boot.h](include/hw/riscv/boot.h)
- [include/hw/riscv/boot_opensbi.h](include/hw/riscv/boot_opensbi.h)
- [include/hw/riscv/microchip_pfsoc.h](include/hw/riscv/microchip_pfsoc.h)
- [include/hw/riscv/opentitan.h](include/hw/riscv/opentitan.h)
- [include/hw/riscv/shakti_c.h](include/hw/riscv/shakti_c.h)
- [include/hw/riscv/sifive_cpu.h](include/hw/riscv/sifive_cpu.h)
- [include/hw/riscv/sifive_e.h](include/hw/riscv/sifive_e.h)
- [include/hw/riscv/sifive_u.h](include/hw/riscv/sifive_u.h)
- [include/hw/riscv/spike.h](include/hw/riscv/spike.h)
- [include/hw/riscv/virt.h](include/hw/riscv/virt.h)
- [include/hw/timer/ibex_timer.h](include/hw/timer/ibex_timer.h)
- [pc-bios/esp32c3-rom.bin](pc-bios/esp32c3-rom.bin)
- [target/mips/tcg/fpu_helper.c](target/mips/tcg/fpu_helper.c)
- [target/mips/tcg/sysemu/lcsr_helper.c](target/mips/tcg/sysemu/lcsr_helper.c)
- [target/riscv/bitmanip_helper.c](target/riscv/bitmanip_helper.c)
- [target/riscv/cpu-qom.h](target/riscv/cpu-qom.h)
- [target/riscv/cpu.c](target/riscv/cpu.c)
- [target/riscv/cpu.h](target/riscv/cpu.h)
- [target/riscv/cpu_bits.h](target/riscv/cpu_bits.h)
- [target/riscv/cpu_cfg.h](target/riscv/cpu_cfg.h)
- [target/riscv/cpu_helper.c](target/riscv/cpu_helper.c)
- [target/riscv/cpu_vendorid.h](target/riscv/cpu_vendorid.h)
- [target/riscv/csr.c](target/riscv/csr.c)
- [target/riscv/debug.c](target/riscv/debug.c)
- [target/riscv/debug.h](target/riscv/debug.h)
- [target/riscv/fpu_helper.c](target/riscv/fpu_helper.c)
- [target/riscv/gdbstub.c](target/riscv/gdbstub.c)
- [target/riscv/helper.h](target/riscv/helper.h)
- [target/riscv/insn32.decode](target/riscv/insn32.decode)
- [target/riscv/insn_trans/trans_privileged.c.inc](target/riscv/insn_trans/trans_privileged.c.inc)
- [target/riscv/insn_trans/trans_rva.c.inc](target/riscv/insn_trans/trans_rva.c.inc)
- [target/riscv/insn_trans/trans_rvb.c.inc](target/riscv/insn_trans/trans_rvb.c.inc)
- [target/riscv/insn_trans/trans_rvbf16.c.inc](target/riscv/insn_trans/trans_rvbf16.c.inc)
- [target/riscv/insn_trans/trans_rvd.c.inc](target/riscv/insn_trans/trans_rvd.c.inc)
- [target/riscv/insn_trans/trans_rvf.c.inc](target/riscv/insn_trans/trans_rvf.c.inc)
- [target/riscv/insn_trans/trans_rvh.c.inc](target/riscv/insn_trans/trans_rvh.c.inc)
- [target/riscv/insn_trans/trans_rvi.c.inc](target/riscv/insn_trans/trans_rvi.c.inc)
- [target/riscv/insn_trans/trans_rvm.c.inc](target/riscv/insn_trans/trans_rvm.c.inc)
- [target/riscv/insn_trans/trans_rvv.c.inc](target/riscv/insn_trans/trans_rvv.c.inc)
- [target/riscv/insn_trans/trans_rvvk.c.inc](target/riscv/insn_trans/trans_rvvk.c.inc)
- [target/riscv/insn_trans/trans_rvzacas.c.inc](target/riscv/insn_trans/trans_rvzacas.c.inc)
- [target/riscv/insn_trans/trans_rvzfh.c.inc](target/riscv/insn_trans/trans_rvzfh.c.inc)
- [target/riscv/insn_trans/trans_svinval.c.inc](target/riscv/insn_trans/trans_svinval.c.inc)
- [target/riscv/insn_trans/trans_xthead.c.inc](target/riscv/insn_trans/trans_xthead.c.inc)
- [target/riscv/internals.h](target/riscv/internals.h)
- [target/riscv/kvm/kvm-cpu.c](target/riscv/kvm/kvm-cpu.c)
- [target/riscv/kvm/kvm_riscv.h](target/riscv/kvm/kvm_riscv.h)
- [target/riscv/kvm/meson.build](target/riscv/kvm/meson.build)
- [target/riscv/machine.c](target/riscv/machine.c)
- [target/riscv/op_helper.c](target/riscv/op_helper.c)
- [target/riscv/pmp.c](target/riscv/pmp.c)
- [target/riscv/pmp.h](target/riscv/pmp.h)
- [target/riscv/pmu.c](target/riscv/pmu.c)
- [target/riscv/pmu.h](target/riscv/pmu.h)
- [target/riscv/tcg/tcg-cpu.c](target/riscv/tcg/tcg-cpu.c)
- [target/riscv/tcg/tcg-cpu.h](target/riscv/tcg/tcg-cpu.h)
- [target/riscv/trace-events](target/riscv/trace-events)
- [target/riscv/translate.c](target/riscv/translate.c)
- [target/riscv/vcrypto_helper.c](target/riscv/vcrypto_helper.c)
- [target/riscv/vector_helper.c](target/riscv/vector_helper.c)
- [target/riscv/vector_internals.c](target/riscv/vector_internals.c)
- [target/riscv/vector_internals.h](target/riscv/vector_internals.h)
- [target/riscv/xthead.decode](target/riscv/xthead.decode)

</details>



The ESP32-C3 is a single-core, 32-bit, RISC-V-based MCU. In QEMU, this machine is implemented by extending the standard RISC-V target to support Espressif-specific features, including a custom interrupt matrix, specific CSRs, and a suite of hardware accelerators for cryptography and communication.

## CPU Architecture: EspRISCVCPU

The ESP32-C3 utilizes a custom CPU type, `EspRISCVCPU`, which builds upon the standard QEMU RISC-V implementation (`TYPE_RISCV_CPU`) [target/riscv/cpu.h:38-38](). It is configured as a 32-bit core (`MXL_RV32`) [target/riscv/cpu.c:58-61]().

### Custom Extensions and CSRs
While the core follows the RISC-V privileged specification [target/riscv/cpu.h:105-112](), it includes several specific configurations:
*   **ISA Extensions**: Supports `RV32IMC` (Integer, Multiplication/Division, Compressed) as the baseline [target/riscv/cpu.c:43-45]().
*   **Control and Status Registers (CSRs)**: Standard RISC-V CSRs like `mstatus`, `mie`, and `mtvec` are implemented in `target/riscv/csr.c` [target/riscv/csr.c:152-170](). 
*   **QEMU Detection**: The `SYSCON_ORIGIN_REG` is used by guest software to detect if it is running within the QEMU emulator environment.

### Instruction Translation
Instructions are decoded using the `decodetree` tool, which processes `target/riscv/insn32.decode` [target/riscv/insn32.decode:1-18](). The translation logic in `target/riscv/translate.c` converts these into TCG ops [target/riscv/translate.c:22-28]().

**Sources:** [target/riscv/cpu.c](), [target/riscv/cpu.h](), [target/riscv/csr.c](), [target/riscv/translate.c]()

## System Integration and Peripheral Mapping

The ESP32-C3 machine coordinates several complex subsystems through a central interrupt matrix and a General DMA (GDMA) engine.

### Interrupt Matrix (`esp32c3_intmatrix`)
Unlike standard RISC-V PLIC/CLINT, the ESP32-C3 uses a custom interrupt matrix that maps a large number of peripheral interrupt sources to a limited set of CPU interrupt lines. This allows software to dynamically prioritize and route hardware events.

### Clock Subsystem
The clock subsystem manages the various internal frequencies (CPU, APB, and peripheral clocks). In QEMU, this is primarily used to ensure that timers (like the `systimer` and `TIMG`) increment at rates consistent with the emulated hardware configuration.

### Hardware Components Data Flow

The following diagram illustrates the relationship between the CPU, the Interrupt Matrix, and the peripheral set.

**Diagram: ESP32-C3 System Architecture**
```mermaid
graph TD
    subgraph CPU_Complex ["target/riscv/"]
        CPU["EspRISCVCPU (TYPE_RISCV_CPU)"]
        CSR["CSR Storage (CPURISCVState)"]
    end

    subgraph Interrupt_Subsystem ["hw/intc/"]
        IM["Interrupt Matrix (esp32c3_intmatrix)"]
    end

    subgraph Peripherals ["hw/riscv/ & hw/misc/"]
        GDMA["GDMA Controller"]
        EFUSE["eFuse (esp32c3_efuse)"]
        TIMG["Timer Group (timg)"]
        UART["UART (esp32c3_uart)"]
        TWAI["TWAI/CAN Controller"]
    end

    subgraph Crypto_Accelerators ["hw/crypto/"]
        AES["AES/XTS-AES"]
        SHA["SHA Engine"]
        RSA["RSA/HMAC/DS"]
    end

    Peripherals -- "irq_lines" --> IM
    Crypto_Accelerators -- "irq_lines" --> IM
    IM -- "ext_irq" --> CPU
    GDMA -- "DMA_Requests" --> Peripherals
    GDMA -- "DMA_Requests" --> Crypto_Accelerators
    CPU -- "MMIO_Access" --> Peripherals
```
**Sources:** [target/riscv/cpu.h:197-246](), [target/riscv/cpu_bits.h:152-170](), [hw/riscv/virt.c:71-92]()

## Peripheral Implementation Details

### GDMA (General DMA)
The ESP32-C3 features a GDMA engine shared across multiple peripherals (SPI, UART, Crypto). It handles data transfer between memory and peripherals without CPU intervention.
*   **Implementation**: Manages multiple channels with independent descriptors.
*   **Integration**: Peripherals trigger DMA requests which the GDMA controller services by accessing the system bus.

### Crypto Accelerators
The machine provides full emulation for the ESP32-C3 security suite:
*   **AES / XTS-AES**: Supports standard encryption and flash encryption modes.
*   **SHA Engine**: Implements hardware-accelerated SHA-1 and SHA-256.
*   **RSA / HMAC / DS**: Provides acceleration for asymmetric cryptography and hardware security identity (Digital Signature).

### Communication and I/O
*   **TWAI (Two-Wire Automotive Interface)**: A CAN 2.0B compatible controller [hw/riscv/virt.c:83-90]().
*   **SPI / GPIO**: Standard Espressif SPI controllers and GPIO matrix for bit-banging and peripheral signal routing.
*   **eFuse**: Stores system configuration, MAC addresses, and security keys (`esp32c3_efuse`).

## Memory Map and Register Access

The memory map is defined to match the ESP32-C3 Technical Reference Manual. Key regions include:
*   **Internal ROM/SRAM**: Instruction and Data memory spaces.
*   **Peripheral MMIO**: Located typically in the `0x6000_0000` range.

### Code-to-System Mapping
The following table bridges the technical names to the QEMU code entities.

| System Component | QEMU Class / Type | File Path Reference |
| :--- | :--- | :--- |
| **CPU Core** | `TYPE_RISCV_CPU` | [target/riscv/cpu.h:38]() |
| **CPU State** | `CPURISCVState` | [target/riscv/cpu.h:36]() |
| **Translation** | `riscv_tr_translate_insn` | [target/riscv/translate.c:1145]() |
| **CSR Ops** | `riscv_csr_operations` | [target/riscv/csr.c:34]() |
| **Interrupts** | `esp32c3_intmatrix` | `hw/intc/esp32c3_intmatrix.c` |
| **Timers** | `esp_timer` / `timg` | `hw/timer/esp32_timg.c` |

**Diagram: Instruction Translation Flow**
```mermaid
sequenceDiagram
    participant HW as "Guest Binary"
    participant DT as "decodetree (insn32.decode)"
    participant TR as "Translator (translate.c)"
    participant TCG as "TCG Backend"

    HW->>DT: Fetch Instruction (32-bit)
    DT->>TR: Identify Opcode (e.g., addi)
    TR->>TR: Call trans_addi() [target/riscv/insn_trans/trans_rvi.c.inc]
    TR->>TCG: Emit tcg_gen_add_tl()
    TCG->>TCG: Generate Host Machine Code
```
**Sources:** [target/riscv/translate.c:1065-1100](), [target/riscv/insn32.decode:146-146](), [target/riscv/cpu_helper.c:123-130]()

---

# Page: Shared ESP Peripheral Implementations

# Shared ESP Peripheral Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chardev/char-console.c](chardev/char-console.c)
- [chardev/char-fd.c](chardev/char-fd.c)
- [chardev/char-fe.c](chardev/char-fe.c)
- [chardev/char-file.c](chardev/char-file.c)
- [chardev/char-io.c](chardev/char-io.c)
- [chardev/char-mux.c](chardev/char-mux.c)
- [chardev/char-pipe.c](chardev/char-pipe.c)
- [chardev/char-pty.c](chardev/char-pty.c)
- [chardev/char-serial.c](chardev/char-serial.c)
- [chardev/char-socket.c](chardev/char-socket.c)
- [chardev/char-stdio.c](chardev/char-stdio.c)
- [chardev/char-udp.c](chardev/char-udp.c)
- [chardev/char-win.c](chardev/char-win.c)
- [chardev/char.c](chardev/char.c)
- [chardev/chardev-internal.h](chardev/chardev-internal.h)
- [docs/pcie_sriov.txt](docs/pcie_sriov.txt)
- [hw/block/Kconfig](hw/block/Kconfig)
- [hw/block/m25p80.c](hw/block/m25p80.c)
- [hw/block/m25p80_sfdp.c](hw/block/m25p80_sfdp.c)
- [hw/block/m25p80_sfdp.h](hw/block/m25p80_sfdp.h)
- [hw/block/meson.build](hw/block/meson.build)
- [hw/block/nand.c](hw/block/nand.c)
- [hw/block/pflash_cfi01.c](hw/block/pflash_cfi01.c)
- [hw/block/pflash_cfi02.c](hw/block/pflash_cfi02.c)
- [hw/char/omap_uart.c](hw/char/omap_uart.c)
- [hw/dma/omap_dma.c](hw/dma/omap_dma.c)
- [hw/gpio/omap_gpio.c](hw/gpio/omap_gpio.c)
- [hw/gpio/zaurus.c](hw/gpio/zaurus.c)
- [hw/misc/aspeed_xdma.c](hw/misc/aspeed_xdma.c)
- [hw/misc/sbsa_ec.c](hw/misc/sbsa_ec.c)
- [hw/net/e1000.c](hw/net/e1000.c)
- [hw/net/e1000_common.h](hw/net/e1000_common.h)
- [hw/net/e1000_regs.h](hw/net/e1000_regs.h)
- [hw/net/e1000e.c](hw/net/e1000e.c)
- [hw/net/e1000e_core.c](hw/net/e1000e_core.c)
- [hw/net/e1000e_core.h](hw/net/e1000e_core.h)
- [hw/net/e1000x_common.c](hw/net/e1000x_common.c)
- [hw/net/e1000x_common.h](hw/net/e1000x_common.h)
- [hw/net/e1000x_regs.h](hw/net/e1000x_regs.h)
- [hw/net/igb.c](hw/net/igb.c)
- [hw/net/igb_common.h](hw/net/igb_common.h)
- [hw/net/igb_core.c](hw/net/igb_core.c)
- [hw/net/igb_core.h](hw/net/igb_core.h)
- [hw/net/igb_regs.h](hw/net/igb_regs.h)
- [hw/net/igbvf.c](hw/net/igbvf.c)
- [hw/net/net_rx_pkt.c](hw/net/net_rx_pkt.c)
- [hw/net/net_rx_pkt.h](hw/net/net_rx_pkt.h)
- [hw/net/net_tx_pkt.c](hw/net/net_tx_pkt.c)
- [hw/net/net_tx_pkt.h](hw/net/net_tx_pkt.h)
- [hw/net/trace-events](hw/net/trace-events)
- [hw/net/vmxnet3.c](hw/net/vmxnet3.c)
- [hw/sd/Kconfig](hw/sd/Kconfig)
- [hw/sd/allwinner-sdhost.c](hw/sd/allwinner-sdhost.c)
- [hw/sd/aspeed_sdhci.c](hw/sd/aspeed_sdhci.c)
- [hw/sd/bcm2835_sdhost.c](hw/sd/bcm2835_sdhost.c)
- [hw/sd/cadence_sdhci.c](hw/sd/cadence_sdhci.c)
- [hw/sd/core.c](hw/sd/core.c)
- [hw/sd/dwc_sdmmc.c](hw/sd/dwc_sdmmc.c)
- [hw/sd/meson.build](hw/sd/meson.build)
- [hw/sd/npcm7xx_sdhci.c](hw/sd/npcm7xx_sdhci.c)
- [hw/sd/omap_mmc.c](hw/sd/omap_mmc.c)
- [hw/sd/pl181.c](hw/sd/pl181.c)
- [hw/sd/sd.c](hw/sd/sd.c)
- [hw/sd/sdhci-internal.h](hw/sd/sdhci-internal.h)
- [hw/sd/sdhci-pci.c](hw/sd/sdhci-pci.c)
- [hw/sd/sdhci.c](hw/sd/sdhci.c)
- [hw/sd/sdmmc-internal.h](hw/sd/sdmmc-internal.h)
- [hw/sd/ssi-sd.c](hw/sd/ssi-sd.c)
- [hw/sd/trace-events](hw/sd/trace-events)
- [include/chardev/char-fd.h](include/chardev/char-fd.h)
- [include/chardev/char-fe.h](include/chardev/char-fe.h)
- [include/chardev/char.h](include/chardev/char.h)
- [include/hw/arm/sharpsl.h](include/hw/arm/sharpsl.h)
- [include/hw/block/flash.h](include/hw/block/flash.h)
- [include/hw/misc/aspeed_xdma.h](include/hw/misc/aspeed_xdma.h)
- [include/hw/sd/allwinner-sdhost.h](include/hw/sd/allwinner-sdhost.h)
- [include/hw/sd/aspeed_sdhci.h](include/hw/sd/aspeed_sdhci.h)
- [include/hw/sd/cadence_sdhci.h](include/hw/sd/cadence_sdhci.h)
- [include/hw/sd/dwc_sdmmc.h](include/hw/sd/dwc_sdmmc.h)
- [include/hw/sd/sd.h](include/hw/sd/sd.h)
- [include/hw/sd/sdcard_legacy.h](include/hw/sd/sdcard_legacy.h)
- [include/hw/sd/sdhci.h](include/hw/sd/sdhci.h)
- [include/net/checksum.h](include/net/checksum.h)
- [include/net/eth.h](include/net/eth.h)
- [include/qemu/qdist.h](include/qemu/qdist.h)
- [net/checksum.c](net/checksum.c)
- [net/eth.c](net/eth.c)
- [stubs/qmp-quit.c](stubs/qmp-quit.c)
- [tests/test-qht-par.c](tests/test-qht-par.c)
- [util/qdist.c](util/qdist.c)

</details>



This page documents the peripheral device models that are either shared across Espressif SoC families (ESP32, ESP32-S3, ESP32-C3) or follow common implementation patterns within the QEMU codebase. These models provide the hardware abstraction necessary for guest firmware (like ESP-IDF) to interact with serial ports, storage controllers, networking, and timing subsystems.

## Serial Communication (UART)

The ESP UART models (`esp32_uart`, `esp32c3_uart`, `esp32s3_uart`) provide asynchronous serial communication. They interface with QEMU's `Chardev` backend to bridge guest serial I/O to host terminals or sockets.

### Implementation and Data Flow
The UART implementation relies on the `chardev/char.c` infrastructure to handle character I/O. When the guest writes to the UART FIFO register, the model calls `qemu_chr_write` [chardev/char.c:162-196]() to send data to the host. Conversely, data arriving from the host is pushed into the guest via `qemu_chr_be_write` [chardev/char.c:218-228]().

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Backend** | Host-side I/O (Socket, PTY, Stdout) | `Chardev` [include/chardev/char.h]() |
| **Frontend** | Guest-facing UART registers | `esp32_uart` / `esp32c3_uart` |
| **Interface** | Glue between Front/Back | `CharBackend` [chardev/char.c:56-63]() |

**Sources:** [chardev/char.c:1-242](), [include/chardev/char.h](), [chardev/char-socket.c:108-141]()

## SPI and Flash Memory

Espressif SoCs heavily rely on SPI for external Flash and PSRAM access. The emulation uses the `m25p80` model for SPI flash and the `ssi` (Synchronous Serial Interface) bus for communication.

### SPI Flash Model (m25p80)
The `m25p80.c` file emulates a wide range of SPI flash devices using a command-state machine.
- **State Machine:** The `Flash` struct tracks the current command state (e.g., `STATE_IDLE`, `STATE_READING`).
- **Data Storage:** Flash contents are backed by a QEMU BlockBackend [hw/block/m25p80.c:147](), allowing the use of image files on the host.
- **Key Functions:**
    - `m25p80_transfer8`: Handles 8-bit data transfers and updates the internal state machine [hw/block/m25p80.c]().
    - `decode_new_cmd`: Interprets SPI opcodes (e.g., `0x03` for Read, `0x20` for Sector Erase).

### PSRAM (ssi_psram)
PSRAM is modeled as an SSI peripheral. It provides additional volatile memory mapped into the SoC's address space via the Cache/MMU mechanism.

**Sources:** [hw/block/m25p80.c:1-178](), [hw/block/flash.h]()

## SD/MMC Subsystem

The SD/MMC implementation is based on the DesignWare Cores (DWC) SDMMC controller pattern, interfaced with the standard QEMU SD card model.

### SD Card State Machine
The `SDState` struct [hw/sd/sd.c:120-186]() maintains the card's internal registers (OCR, CID, CSD, RCA) and the current state (e.g., `sd_transfer_state`, `sd_sendingdata_state`) [hw/sd/sd.c:88-104]().

### Data Flow Diagram: SDMMC to Block Layer
This diagram illustrates how a guest SDMMC command travels to the host block device.

```mermaid
graph TD
    subgraph "Guest Space"
        G_DRV["ESP-IDF SDMMC Driver"]
    end

    subgraph "QEMU Entity Space"
        SDHCI["TYPE_SDHCI (hw/sd/sdhci.c)"]
        SDBUS["SDBus (hw/sd/core.c)"]
        SDCARD["SDState (hw/sd/sd.c)"]
    end

    subgraph "Host Space"
        BLK_BE["BlockBackend (sysemu/block-backend.h)"]
        IMG["Flash Image (.bin)"]
    end

    G_DRV -->|"MMIO Write"| SDHCI
    SDHCI -->|"sdhci_send_command()"| SDBUS
    SDBUS -->|"sdbus_do_command()"| SDCARD
    SDCARD -->|"blk_pread() / blk_pwrite()"| BLK_BE
    BLK_BE -->|"I/O"| IMG
```

**Sources:** [hw/sd/sd.c:62-186](), [hw/sd/sdhci.c:50-150](), [include/hw/sd/sd.h]()

## Networking (TWAI/CAN and Ethernet)

While ESP32 uses TWAI (Two-Wire Automotive Interface) for CAN, the underlying QEMU infrastructure leverages the CAN bus model. For Ethernet, models like `e1000` or `vmxnet3` are often used as references or templates for Espressif-specific MAC implementations.

### Ethernet Core Patterns
High-performance networking in QEMU (used as a pattern for ESP GDMA-integrated MACs) follows a descriptor-ring architecture:
1. **Transmit (TX):** The guest populates a descriptor ring in RAM. The hardware model reads these descriptors via `dma_memory_read` [hw/net/e1000.c:37]() and fetches packet data.
2. **Receive (RX):** The host network backend calls `receive` [hw/net/e1000.c:163-165](). The model finds an empty descriptor, writes the data to guest RAM, and triggers an interrupt.

**Sources:** [hw/net/e1000.c:80-141](), [hw/net/e1000e_core.c:59-151](), [hw/net/vmxnet3.c:141-206]()

## Timers and GPIO

### Timers (TIMG, FRC, Systimer)
Espressif SoCs utilize multiple timer groups.
- **TIMG:** General Purpose Timers.
- **Systimer:** A 64-bit high-resolution timer used for OS ticks and system time.
- **Implementation:** These use `QEMUTimer` [hw/sd/sd.c:49]() to schedule callbacks on the host's virtual clock (`QEMU_CLOCK_VIRTUAL`).

### GPIO and Interrupt Matrix
GPIOs are modeled using `qemu_irq` [hw/sd/sd.c:38](). When a GPIO level changes, the model calls `qemu_set_irq()`, which propagates the signal to the SoC's Interrupt Matrix (e.g., `esp32_intmatrix`).

## eFuse Controller

The eFuse controller (`esp32_efuse`, etc.) emulates non-volatile storage for system parameters, MAC addresses, and security keys.
- **Data Structure:** eFuses are represented as a block of memory-mapped registers.
- **Persistence:** In many configurations, eFuse values are initialized from machine properties or a specific block backend to simulate factory-burned data.

## Virtual RGB Display (esp_rgb)

The `esp_rgb` device provides a virtual framebuffer for ESP SoCs.
- **Memory Mapping:** It maps a region of guest RAM as a framebuffer.
- **Display Update:** It utilizes the `DisplayChangeListener` and `GraphicHwUpdate` patterns from `ui/console.h`.
- **Flow:** Guest writes pixel data to RAM -> `esp_rgb` triggers a refresh -> QEMU UI (SDL/GTK) renders the buffer.

## Code Entity Map

This diagram maps natural language peripheral concepts to their specific C structures and files in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UART["Serial Port"]
        FLASH["SPI Flash"]
        SD["SD Card"]
        NET["Network Interface"]
    end

    subgraph "Code Entity Space"
        UART_C["Chardev (chardev/char.c)"]
        FLASH_C["FlashPartInfo (hw/block/m25p80.c)"]
        SD_C["SDState (hw/sd/sd.c)"]
        NET_C["NICState (hw/net/e1000.c)"]
    end

    UART --- UART_C
    FLASH --- FLASH_C
    SD --- SD_C
    NET --- NET_C

    UART_C -.->|"Uses"| CB["CharBackend"]
    FLASH_C -.->|"Uses"| BB["BlockBackend"]
    SD_C -.->|"Uses"| SDB["SDBus"]
```

**Sources:** [chardev/char.c:49-63](), [hw/block/m25p80.c:55-80](), [hw/sd/sd.c:120-186](), [hw/net/e1000.c:80-141]()

---

# Page: Core Emulation Engine (TCG)

# Core Emulation Engine (TCG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec-common.c](accel/tcg/cpu-exec-common.c)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/internal-common.h](accel/tcg/internal-common.h)
- [accel/tcg/internal-target.h](accel/tcg/internal-target.h)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/meson.build](accel/tcg/meson.build)
- [accel/tcg/monitor.c](accel/tcg/monitor.c)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-all.c](accel/tcg/tcg-all.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [hw/remote/iommu.c](hw/remote/iommu.c)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cpu_ldst.h](include/exec/cpu_ldst.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/translate-all.h](include/exec/translate-all.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/hw/core/tcg-cpu-ops.h](include/hw/core/tcg-cpu-ops.h)
- [include/hw/remote/iommu.h](include/hw/remote/iommu.h)
- [include/qemu/mprotect.h](include/qemu/mprotect.h)
- [include/sysemu/dirtylimit.h](include/sysemu/dirtylimit.h)
- [include/tcg/tcg-ldst.h](include/tcg/tcg-ldst.h)
- [include/tcg/tcg-op-common.h](include/tcg/tcg-op-common.h)
- [include/tcg/tcg-op.h](include/tcg/tcg-op.h)
- [include/tcg/tcg-opc.h](include/tcg/tcg-opc.h)
- [include/tcg/tcg-temp-internal.h](include/tcg/tcg-temp-internal.h)
- [include/tcg/tcg.h](include/tcg/tcg.h)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/region.c](tcg/region.c)
- [tcg/tcg-internal.h](tcg/tcg-internal.h)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg.c](tcg/tcg.c)
- [tests/qtest/qmp-cmd-test.c](tests/qtest/qmp-cmd-test.c)

</details>



The Core Emulation Engine in QEMU is powered by the **Tiny Code Generator (TCG)**. TCG is a Just-In-Time (JIT) compiler that transforms guest instructions (e.g., Xtensa or RISC-V for Espressif SoCs) into an intermediate representation (IR), optimizes it, and finally generates native host machine code (e.g., x86_64 or AArch64) for execution. This mechanism allows QEMU to achieve high performance while remaining portable across different host architectures.

## Execution Loop and JIT Lifecycle

The execution of guest code is managed by a high-level loop that oscillates between looking up existing translations and generating new ones. The primary unit of translation is the `TranslationBlock` (TB), which typically represents a basic block of guest instructions ending in a jump or branch [include/exec/translation-block.h:37-100]().

### The Main Loop
The entry point for TCG execution is `cpu_exec`, which resides in `accel/tcg/cpu-exec.c`. This function handles:
1.  **Interrupt Checking**: Checking if asynchronous interrupts or exit requests are pending [accel/tcg/cpu-exec.c:147-170]().
2.  **TB Lookup**: Searching the `tb_jmp_cache` and the global hash table for a previously translated TB matching the current PC and CPU state [accel/tcg/cpu-exec.c:225-260]().
3.  **Translation**: If no TB is found, calling `tb_gen_code` to initiate the translation pipeline [accel/tcg/translate-all.c:280-350]().
4.  **Execution**: Jumping into the generated host code via `tcg_qemu_prologue` [tcg/tcg.c:66-68]().

### TCG Component Interaction
The following diagram illustrates how the core TCG components interact to transform guest instructions into executable host code.

**TCG Execution Flow**
```mermaid
graph TD
    subgraph "Guest Space"
        G_PC["Guest PC (vaddr)"]
    end

    subgraph "Core Execution Loop (cpu-exec.c)"
        LOOP["cpu_exec() Loop"]
        LOOKUP["tb_lookup()"]
        GEN["tb_gen_code()"]
    end

    subgraph "TCG Engine (tcg.c)"
        TRANS["Translator Front-end"]
        OPT["TCG Optimizer"]
        BACKEND["Host Code Generator"]
    end

    subgraph "Code Cache"
        TB["TranslationBlock (TB)"]
        H_CODE["Host Native Code"]
    end

    G_PC --> LOOP
    LOOP --> LOOKUP
    LOOKUP -- "Cache Miss" --> GEN
    LOOKUP -- "Cache Hit" --> TB
    GEN --> TRANS
    TRANS --> OPT
    OPT --> BACKEND
    BACKEND --> TB
    TB --> H_CODE
    H_CODE --> LOOP
```
Sources: [accel/tcg/cpu-exec.c:225-280](), [accel/tcg/translate-all.c:280-350](), [tcg/tcg.c:1-133]()

## Translation Pipeline

The translation pipeline is responsible for converting guest ISA opcodes into host-executable binary. This process is split into several stages to decouple the guest architecture from the host architecture.

1.  **Front-end (Disassembly)**: Target-specific code (e.g., `target/xtensa/translate.c`) uses the `translator_loop` to fetch guest bytes and emit TCG Intermediate Representation (IR) ops [accel/tcg/translator.c:75-140]().
2.  **Intermediate Representation (TCG Ops)**: The IR consists of `TCGOp` structures representing simple operations like additions, loads, and stores [include/tcg/tcg.h:205-215]().
3.  **Optimization**: The `tcg_optimize` pass performs constant folding, sign/zero mask tracking (`z_mask`, `s_mask`), and redundancy elimination [tcg/optimize.c:48-71]().
4.  **Back-end (Code Generation)**: Host-specific backends (e.g., `tcg/i386/tcg-target.c.inc`) convert the optimized IR into native host instructions [tcg/tcg.c:131-144]().

For a deep dive into the IR and backend logic, see **[TCG Translation Pipeline (#3.1)]**.

## Memory Subsystem and SoftMMU

Because the guest's memory layout and MMU behavior differ from the host's, TCG uses a **Software MMU (SoftMMU)** to intercept guest memory accesses.

*   **CPUTLB**: A per-CPU fast-path cache that maps guest virtual addresses to host addresses or IO handlers [accel/tcg/cputlb.c:92-148]().
*   **MemoryRegion**: A hierarchical tree representing the guest's physical memory map, including RAM, ROM, and MMIO peripherals [include/exec/memory.h:37-109]().
*   **AddressSpace**: High-level views of memory (e.g., `address_space_memory`) used to route transactions [include/exec/memory.h:123-130]().

When a memory access misses the TLB, TCG triggers a "slow-path" helper that performs a guest page table walk and updates the TLB [accel/tcg/cputlb.c:157-200]().

For details on physical memory management and the TLB, see **[SoftMMU and Memory Subsystem (#3.2)]**.

## CPU Target Implementations

QEMU supports multiple CPU architectures by implementing target-specific front-ends. For Espressif SoCs, two primary targets are utilized:

### Xtensa (ESP32 / ESP32-S3)
The Xtensa target handles the LX6 and LX7 cores. It includes support for Tensilica Instruction Extensions (TIE), which are used in the ESP32-S3 for accelerated operations. The core state is defined in `CPUXtensaState` [target/xtensa/cpu.h]().
For details, see **[Xtensa CPU Target (#3.3)]**.

### RISC-V (ESP32-C3)
The RISC-V target supports the RV32IMC core of the ESP32-C3. It leverages a `decodetree` based decoder and manages state via `CPURISCVState` [target/riscv/cpu.h]().
For details, see **[RISC-V CPU Target (#3.4)]**.

## Data Structures and Mapping
The following table maps conceptual engine components to their primary C implementations.

| Component | Code Entity | File Path |
| :--- | :--- | :--- |
| **JIT Context** | `TCGContext` | [include/tcg/tcg.h:614]() |
| **Translation Unit** | `TranslationBlock` | [include/exec/translation-block.h:37]() |
| **Intermediate Op** | `TCGOp` | [include/tcg/tcg.h:205]() |
| **Virtual CPU State** | `CPUState` | [include/hw/core/cpu.h:235]() |
| **TLB Entry** | `CPUTLBEntry` | [include/exec/tlb-common.h:28]() |
| **Memory Map Node** | `MemoryRegion` | [include/exec/memory.h:37]() |

**Bridge: System Logic to Code Entities**
```mermaid
classDiagram
    class CPUState {
        +CPUJumpCache tb_jmp_cache
        +CPUTLB neg_tlb
        +tcg_cflags
    }
    class TranslationBlock {
        +vaddr pc
        +uint32_t flags
        +tcg_insn_unit* tc_ptr
    }
    class TCGContext {
        +TCGOp* ops
        +TCGTemp* temps
        +uint8_t* code_gen_ptr
    }
    class TCGOp {
        +TCGOpcode opc
        +TCGArg args[]
    }

    CPUState "1" --> "1" TCGContext : drives
    TCGContext "1" --> "*" TCGOp : generates
    TCGContext "1" --> "*" TranslationBlock : produces
    CPUState "1" --> "*" TranslationBlock : caches
```
Sources: [include/hw/core/cpu.h:235-300](), [include/tcg/tcg.h:614-700](), [include/exec/translation-block.h:37-100](), [include/tcg/tcg.h:205-220]()

---

# Page: TCG Translation Pipeline

# TCG Translation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec-common.c](accel/tcg/cpu-exec-common.c)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/internal-common.h](accel/tcg/internal-common.h)
- [accel/tcg/internal-target.h](accel/tcg/internal-target.h)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/meson.build](accel/tcg/meson.build)
- [accel/tcg/monitor.c](accel/tcg/monitor.c)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-all.c](accel/tcg/tcg-all.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [hw/remote/iommu.c](hw/remote/iommu.c)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cpu_ldst.h](include/exec/cpu_ldst.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/translate-all.h](include/exec/translate-all.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/hw/core/tcg-cpu-ops.h](include/hw/core/tcg-cpu-ops.h)
- [include/hw/remote/iommu.h](include/hw/remote/iommu.h)
- [include/qemu/mprotect.h](include/qemu/mprotect.h)
- [include/sysemu/dirtylimit.h](include/sysemu/dirtylimit.h)
- [include/tcg/tcg-ldst.h](include/tcg/tcg-ldst.h)
- [include/tcg/tcg-op-common.h](include/tcg/tcg-op-common.h)
- [include/tcg/tcg-op.h](include/tcg/tcg-op.h)
- [include/tcg/tcg-opc.h](include/tcg/tcg-opc.h)
- [include/tcg/tcg-temp-internal.h](include/tcg/tcg-temp-internal.h)
- [include/tcg/tcg.h](include/tcg/tcg.h)
- [tcg/aarch64/tcg-target.c.inc](tcg/aarch64/tcg-target.c.inc)
- [tcg/aarch64/tcg-target.h](tcg/aarch64/tcg-target.h)
- [tcg/arm/tcg-target.c.inc](tcg/arm/tcg-target.c.inc)
- [tcg/arm/tcg-target.h](tcg/arm/tcg-target.h)
- [tcg/i386/tcg-target-con-set.h](tcg/i386/tcg-target-con-set.h)
- [tcg/i386/tcg-target-con-str.h](tcg/i386/tcg-target-con-str.h)
- [tcg/i386/tcg-target.c.inc](tcg/i386/tcg-target.c.inc)
- [tcg/i386/tcg-target.h](tcg/i386/tcg-target.h)
- [tcg/i386/tcg-target.opc.h](tcg/i386/tcg-target.opc.h)
- [tcg/loongarch64/tcg-target-con-set.h](tcg/loongarch64/tcg-target-con-set.h)
- [tcg/loongarch64/tcg-target-con-str.h](tcg/loongarch64/tcg-target-con-str.h)
- [tcg/loongarch64/tcg-target.c.inc](tcg/loongarch64/tcg-target.c.inc)
- [tcg/loongarch64/tcg-target.h](tcg/loongarch64/tcg-target.h)
- [tcg/loongarch64/tcg-target.opc.h](tcg/loongarch64/tcg-target.opc.h)
- [tcg/mips/tcg-target.c.inc](tcg/mips/tcg-target.c.inc)
- [tcg/mips/tcg-target.h](tcg/mips/tcg-target.h)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/ppc/tcg-target.c.inc](tcg/ppc/tcg-target.c.inc)
- [tcg/ppc/tcg-target.h](tcg/ppc/tcg-target.h)
- [tcg/region.c](tcg/region.c)
- [tcg/riscv/tcg-target-con-set.h](tcg/riscv/tcg-target-con-set.h)
- [tcg/riscv/tcg-target-con-str.h](tcg/riscv/tcg-target-con-str.h)
- [tcg/riscv/tcg-target.c.inc](tcg/riscv/tcg-target.c.inc)
- [tcg/riscv/tcg-target.h](tcg/riscv/tcg-target.h)
- [tcg/riscv/tcg-target.opc.h](tcg/riscv/tcg-target.opc.h)
- [tcg/s390x/tcg-target-con-set.h](tcg/s390x/tcg-target-con-set.h)
- [tcg/s390x/tcg-target-con-str.h](tcg/s390x/tcg-target-con-str.h)
- [tcg/s390x/tcg-target.c.inc](tcg/s390x/tcg-target.c.inc)
- [tcg/s390x/tcg-target.h](tcg/s390x/tcg-target.h)
- [tcg/s390x/tcg-target.opc.h](tcg/s390x/tcg-target.opc.h)
- [tcg/sparc64/tcg-target.c.inc](tcg/sparc64/tcg-target.c.inc)
- [tcg/sparc64/tcg-target.h](tcg/sparc64/tcg-target.h)
- [tcg/tcg-internal.h](tcg/tcg-internal.h)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg.c](tcg/tcg.c)
- [tcg/tci.c](tcg/tci.c)
- [tcg/tci/tcg-target-con-set.h](tcg/tci/tcg-target-con-set.h)
- [tcg/tci/tcg-target.c.inc](tcg/tci/tcg-target.c.inc)
- [tcg/tci/tcg-target.h](tcg/tci/tcg-target.h)
- [tests/qtest/qmp-cmd-test.c](tests/qtest/qmp-cmd-test.c)

</details>



The Tiny Code Generator (TCG) is QEMU's Just-In-Time (JIT) compiler. It transforms guest instructions (e.g., Xtensa for ESP32 or RISC-V for ESP32-C3) into a target-independent Intermediate Representation (IR), optimizes it, and finally generates native host machine code (e.g., x86_64, AArch64).

## 1. TranslationBlock Lifecycle

The fundamental unit of translation in TCG is the `TranslationBlock` (TB) [include/exec/translation-block.h:34-118](). A TB typically represents a basic block of guest code—a sequence of instructions ending with a jump or branch.

### Execution Flow and TB Lookup
When the CPU execution loop (`cpu_exec`) needs to execute guest code, it first attempts to find a previously translated TB in the `tb_jmp_cache` [accel/tcg/cpu-exec.c:225-250](). If a cache miss occurs, it performs a more thorough search in the global hash table via `tb_htable_lookup` [accel/tcg/cpu-exec.c:225-276](). If the TB does not exist, the translation pipeline is triggered via `tb_gen_code` [accel/tcg/translate-all.c:285-500]().

### TB Chaining
To minimize returns to the main execution loop, TCG employs "TB Chaining." When one TB finishes, it can jump directly to the next TB in the host code. This is managed by `tb_add_jump` [accel/tcg/cpu-exec.c:150-175]() which patches the exit of one TB to point to the entry of another.

**Sources:** [accel/tcg/cpu-exec.c:225-276](), [accel/tcg/translate-all.c:285-500](), [include/exec/translation-block.h:34-118]()

---

## 2. The Translator Loop

The translation process is orchestrated by the `translator_loop` [accel/tcg/translator.c:45-140](). This generic loop interfaces with architecture-specific frontends (like Xtensa or RISC-V) through `TranslatorOps`.

### Translation Stages
1.  **Initialization**: `init_disas_context` prepares the frontend state.
2.  **TB Start**: `tb_start` handles architecture-specific setup for the block.
3.  **Instruction Loop**:
    *   **Insn Start**: `insn_start` records the guest PC for exception handling [accel/tcg/translator.c:90-95]().
    *   **Translate Insn**: The frontend decodes the guest instruction and emits `TCGOp` IR.
4.  **TB Stop**: `tb_stop` handles the end of the block (e.g., generating branch logic).

### Translation Pipeline Code Mapping
The following diagram bridges the high-level translation concepts to the specific C functions and structures.

**Diagram: Translation Pipeline Code Entities**
```mermaid
graph TD
    subgraph "Frontend (Arch-Specific)"
        A["xtensa_tr_translate_insn()"]
        B["riscv_tr_translate_insn()"]
    end

    subgraph "Generic Translator Loop"
        C["translator_loop()"]
        D["TranslatorOps"]
    end

    subgraph "TCG Core"
        E["tb_gen_code()"]
        F["tcg_gen_code()"]
        G["TCGContext"]
    end

    C -- "calls" --> D
    D -- "dispatches to" --> A
    D -- "dispatches to" --> B
    E -- "calls" --> C
    E -- "calls" --> F
    F -- "uses" --> G
```
**Sources:** [accel/tcg/translator.c:45-140](), [accel/tcg/translate-all.c:285-500](), [include/exec/translator.h:80-120]()

---

## 3. TCG Intermediate Representation (IR)

The IR consists of `TCGOp` structures [include/tcg/tcg.h:205-215](). These operations are target-independent and resemble a simple RISC instruction set (e.g., `INDEX_op_add_i32`, `INDEX_op_ld_i64`).

### TCGOp Components
*   **Opcode**: Defined in `tcg/tcg-opc.h` [tcg/tcg.c:172-177]().
*   **Arguments**: `TCGArg` values which can be temporaries (`TCGTemp`), constants, or labels.
*   **Temporaries**: `TCGTemp` structures represent virtual registers [include/tcg/tcg.h:430-460](). They are allocated as needed during translation and assigned to physical host registers during the backend pass.

**Sources:** [include/tcg/tcg.h:205-215](), [tcg/tcg.c:172-177](), [include/tcg/tcg-opc.h:1-50]()

---

## 4. Optimization Pass

Before host code generation, TCG performs a multi-pass optimization on the IR via `tcg_optimize` [tcg/optimize.c:58-240]().

### Key Optimization Techniques
*   **Constant Folding**: If operands are known constants, the operation is performed at translation time [tcg/optimize.c:120-140]().
*   **Bitmask Analysis**: Uses `z_mask` (zero bits) and `s_mask` (sign bits) to track the state of values [tcg/optimize.c:48-71]().
    *   `z_mask`: A bit is 0 if the value bit is guaranteed to be 0.
    *   `s_mask`: Tracks sign-extended bits.
*   **Copy Propagation**: Eliminates redundant moves by tracking which temporaries hold the same value [tcg/optimize.c:224-240]().

**Sources:** [tcg/optimize.c:48-71](), [tcg/optimize.c:58-240](), [tcg/optimize.c:112-132]()

---

## 5. Host Code Generation (Backends)

The final stage is the backend, where the optimized IR is converted into host-specific machine code. This is implemented in `tcg_gen_code` [tcg/tcg.c:4000-4500]().

### Backend Responsibilities
1.  **Register Allocation**: Mapping virtual `TCGTemp` to physical host registers (e.g., `RAX`, `X0`, `R1`).
2.  **Instruction Emission**: Converting `TCGOp` to native bytes. This uses host-specific files like `tcg/i386/tcg-target.c.inc` or `tcg/aarch64/tcg-target.c.inc`.
3.  **Prologue/Epilogue**: Generating the code that allows the host to transition into and out of the JIT-generated code [tcg/tcg.c:65-66]().

### Host Backend Architecture
The following diagram shows the relationship between the TCG core and the host-specific backends.

**Diagram: TCG Backend Interaction**
```mermaid
graph LR
    subgraph "TCG Core (tcg/tcg.c)"
        A["tcg_gen_code()"]
        B["Register Allocator"]
    end

    subgraph "Host Backends"
        C["tcg/i386/"]
        D["tcg/aarch64/"]
        E["tcg/riscv/"]
    end

    A -- "allocates via" --> B
    A -- "calls tcg_out_op()" --> C
    A -- "calls tcg_out_op()" --> D
    A -- "calls tcg_out_op()" --> E
    
    subgraph "Native Output"
        F["Host Binary Code"]
    end
    
    C --> F
    D --> F
    E --> F
```

### Key Backend Functions
*   `tcg_out_op`: The primary entry point for emitting host code for a specific `TCGOpcode` [tcg/i386/tcg-target.c.inc:2400-2800]().
*   `patch_reloc`: Handles patching jumps and branch offsets once the final code addresses are known [tcg/tcg.c:67-68]().

**Sources:** [tcg/tcg.c:63-69](), [tcg/tcg.c:4000-4500](), [tcg/i386/tcg-target.c.inc:130-160](), [tcg/loongarch64/tcg-target.c.inc:235-255]()

---

## 6. Summary of Data Flow

| Stage | Input | Logic | Output |
| :--- | :--- | :--- | :--- |
| **Frontend** | Guest Binary | `translator_loop` | `TCGOp` IR |
| **Optimizer** | `TCGOp` IR | `tcg_optimize` (z_mask, s_mask) | Optimized IR |
| **RegAlloc** | Optimized IR | `tcg_reg_alloc` | Physical Reg Mapping |
| **Backend** | Reg Mapped IR | `tcg_out_op` | Host Machine Code |

**Sources:** [tcg/tcg.c:1-100](), [accel/tcg/translator.c:45-140](), [tcg/optimize.c:58-71]()

---

# Page: SoftMMU and Memory Subsystem

# SoftMMU and Memory Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec-common.c](accel/tcg/cpu-exec-common.c)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/internal-common.h](accel/tcg/internal-common.h)
- [accel/tcg/internal-target.h](accel/tcg/internal-target.h)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/meson.build](accel/tcg/meson.build)
- [accel/tcg/monitor.c](accel/tcg/monitor.c)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-all.c](accel/tcg/tcg-all.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [backends/hostmem-epc.c](backends/hostmem-epc.c)
- [backends/hostmem-file.c](backends/hostmem-file.c)
- [backends/hostmem-memfd.c](backends/hostmem-memfd.c)
- [backends/hostmem-ram.c](backends/hostmem-ram.c)
- [backends/hostmem.c](backends/hostmem.c)
- [hw/dma/pl330.c](hw/dma/pl330.c)
- [hw/dma/xlnx_dpdma.c](hw/dma/xlnx_dpdma.c)
- [hw/remote/iommu.c](hw/remote/iommu.c)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cpu_ldst.h](include/exec/cpu_ldst.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/translate-all.h](include/exec/translate-all.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/hw/core/tcg-cpu-ops.h](include/hw/core/tcg-cpu-ops.h)
- [include/hw/i386/hostmem-epc.h](include/hw/i386/hostmem-epc.h)
- [include/hw/remote/iommu.h](include/hw/remote/iommu.h)
- [include/qemu/async-teardown.h](include/qemu/async-teardown.h)
- [include/qemu/cutils.h](include/qemu/cutils.h)
- [include/qemu/iov.h](include/qemu/iov.h)
- [include/qemu/mmap-alloc.h](include/qemu/mmap-alloc.h)
- [include/qemu/mprotect.h](include/qemu/mprotect.h)
- [include/qemu/osdep.h](include/qemu/osdep.h)
- [include/sysemu/dirtylimit.h](include/sysemu/dirtylimit.h)
- [include/sysemu/hostmem.h](include/sysemu/hostmem.h)
- [include/sysemu/os-posix.h](include/sysemu/os-posix.h)
- [include/sysemu/os-win32.h](include/sysemu/os-win32.h)
- [include/tcg/tcg-ldst.h](include/tcg/tcg-ldst.h)
- [include/tcg/tcg-op-common.h](include/tcg/tcg-op-common.h)
- [include/tcg/tcg-op.h](include/tcg/tcg-op.h)
- [include/tcg/tcg-opc.h](include/tcg/tcg-opc.h)
- [include/tcg/tcg-temp-internal.h](include/tcg/tcg-temp-internal.h)
- [include/tcg/tcg.h](include/tcg/tcg.h)
- [monitor/fds.c](monitor/fds.c)
- [os-posix.c](os-posix.c)
- [os-win32.c](os-win32.c)
- [stubs/fdset.c](stubs/fdset.c)
- [stubs/monitor-internal.c](stubs/monitor-internal.c)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/region.c](tcg/region.c)
- [tcg/tcg-internal.h](tcg/tcg-internal.h)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg.c](tcg/tcg.c)
- [tests/qtest/qmp-cmd-test.c](tests/qtest/qmp-cmd-test.c)
- [util/cutils.c](util/cutils.c)
- [util/hexdump.c](util/hexdump.c)
- [util/iov.c](util/iov.c)
- [util/memalign.c](util/memalign.c)
- [util/mmap-alloc.c](util/mmap-alloc.c)
- [util/osdep.c](util/osdep.c)
- [util/oslib-posix.c](util/oslib-posix.c)
- [util/oslib-win32.c](util/oslib-win32.c)

</details>



The SoftMMU (Software Memory Management Unit) and Memory Subsystem form the core infrastructure for emulating a guest's view of physical memory and the CPU's translation of virtual addresses. In the Espressif QEMU fork, this system ensures that Xtensa (ESP32/S3) and RISC-V (ESP32-C3) cores interact correctly with SoC-specific memory maps, including internal SRAM, SPI Flash, and MMIO-mapped peripherals.

## 1. Memory Hierarchy: AddressSpace, FlatView, and MemoryRegion

QEMU organizes memory using a multi-layered abstraction. At the top level, an `AddressSpace` represents a CPU's or DMA device's view of the system bus. Each `AddressSpace` points to a `FlatView`, which is a linear, non-overlapping representation of the memory map generated from a tree of `MemoryRegion` objects.

### Implementation Entities
*   **MemoryRegion**: The basic building block. Regions can be RAM, ROM, MMIO (via `MemoryRegionOps`), or containers for other regions [include/exec/memory.h:37-39]().
*   **AddressSpace**: A root for a memory hierarchy (e.g., `address_space_memory`). It contains a pointer to the current `FlatView` [include/exec/memory.h:1109-1118]().
*   **FlatView**: A "rendered" version of the `MemoryRegion` tree, used for fast lookups during address translation [include/exec/memory.h:88-109]().
*   **RAMBlock**: Represents the actual host memory backing a guest RAM `MemoryRegion` [include/exec/memory.h:197-211]().

### Memory Hierarchy Data Flow
The following diagram shows how a guest physical address is resolved through the hierarchy.

**Diagram: Memory Entity Relationship**
```mermaid
graph TD
    subgraph "Logic Space"
        CPU["CPUState"]
        AS["AddressSpace (e.g. address_space_memory)"]
        FV["FlatView"]
    end

    subgraph "Code Entities"
        MR_ROOT["MemoryRegion (Root Container)"]
        MR_RAM["MemoryRegion (RAM)"]
        MR_IO["MemoryRegion (MMIO)"]
        RB["RAMBlock"]
        OPS["MemoryRegionOps"]
    end

    CPU -->|uses| AS
    AS -->|points to| FV
    FV -->|references| MR_RAM
    FV -->|references| MR_IO
    MR_ROOT -->|contains| MR_RAM
    MR_ROOT -->|contains| MR_IO
    MR_RAM -->|backed by| RB
    MR_IO -->|handled by| OPS
```
Sources: `include/exec/memory.h`, `accel/tcg/cputlb.c`

## 2. SoftMMU and CPUTLB

The SoftMMU emulates the hardware MMU by maintaining a Software TLB (CPUTLB). This cache maps guest virtual addresses (GVA) to guest physical addresses (GPA) or host virtual addresses (HVA).

### Fast-Path vs. Slow-Path
1.  **Fast-Path**: When the TCG-generated code performs a load/store, it checks the `CPUTLBEntry` in `cpu->neg.tlb` [accel/tcg/cputlb.c:135-148](). If the GVA matches the entry and permissions are valid, the access proceeds directly using the HVA stored in the TLB.
2.  **Slow-Path**: If the TLB check fails (a TLB miss), the TCG code calls a SoftMMU helper (e.g., `helper_ld_slow_path`). This triggers `tlb_fill`, which invokes the target-specific MMU fault handler (Xtensa or RISC-V) to walk page tables and populate the TLB via `tlb_set_page` [accel/tcg/cputlb.c:1152-1160]().

### TLB Structure
The TLB is organized per `mmu_idx` (representing CPU modes like User/Kernel).
*   **CPUTLBDescFast**: Contains the actual lookup table and mask for fast indexing [accel/tcg/cputlb.c:92-100]().
*   **CPUTLBEntry**: Stores the `addr_read`, `addr_write`, and `addr_code` for GVAs, along with the `addend` to reach the HVA [include/exec/tlb-common.h:18-35]().

**Diagram: SoftMMU Translation Flow**
```mermaid
sequenceDiagram
    participant TCG as TCG Generated Code
    participant TLB as CPUTLB (Fast Path)
    participant SM as SoftMMU Helper (Slow Path)
    participant TGT as Target tlb_fill (Xtensa/RISC-V)

    TCG->>TLB: Check GVA in cpu->neg.tlb.f[mmu_idx]
    alt TLB Hit
        TLB-->>TCG: Return HVA (GVA + addend)
        TCG->>TCG: Perform direct host access
    else TLB Miss
        TLB-->>TCG: Miss
        TCG->>SM: Call helper_le_ld_mmu
        SM->>TGT: Invoke cpu->cc->tcg_ops->tlb_fill
        TGT->>TGT: Walk Guest Page Tables
        TGT->>SM: tlb_set_page_with_attrs()
        SM->>TLB: Update CPUTLBEntry
        SM-->>TCG: Resume instruction
    end
```
Sources: `accel/tcg/cputlb.c`, `include/exec/cpu_ldst.h`

## 3. Physical Memory Management

QEMU manages physical memory via `RAMBlock` and `ram_addr_t`. 

### Key Concepts
*   **ram_addr_t**: A global offset into the "ram_list", used to identify pages across all RAM blocks [include/exec/ram_addr.h:20-30]().
*   **RAMBlock**: A contiguous chunk of host memory allocated via `qemu_ram_alloc` [util/oslib-posix.c:192-210]().
*   **Dirty Tracking**: Used for migration and video buffer updates. The `cpu_physical_memory_set_dirty_range` function marks pages as modified in the global `ram_list.dirty_memory` [include/exec/ram_addr.h:380-400]().

### Memory Transaction API
For non-CPU accesses (like DMA or GDB stub), QEMU provides the `address_space_rw` family of functions:
*   `address_space_read(AddressSpace *as, hwaddr addr, ...)` [include/exec/memory.h:2450-2465]()
*   `address_space_write(AddressSpace *as, hwaddr addr, ...)` [include/exec/memory.h:2470-2485]()
*   `address_space_map()`: Provides a pointer for direct access to guest memory, handling bounce buffers if the region is not RAM [include/exec/memory.h:2550-2570]().

Sources: `include/exec/memory.h`, `include/exec/ram_addr.h`, `util/oslib-posix.c`

## 4. TCG Integration (qemu_ld/st)

During translation, the TCG frontend generates `INDEX_op_qemu_ld_i32` or `INDEX_op_qemu_st_i32` opcodes [tcg/tcg-op-ldst.c:10-30](). 

The TCG backend (e.g., `tcg/i386` or `tcg/aarch64`) translates these into:
1.  **TLB Lookup**: Code to extract the TLB index from the GVA and compare the tags [tcg/tcg.c:93-104]().
2.  **Conditional Branch**: If tags match, execute the load/store. If not, branch to a "stub".
3.  **Slow Path Stub**: Code located at the end of the `TranslationBlock` that saves registers and calls the SoftMMU C helper [accel/tcg/cputlb.c:1420-1450]().

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `CPUTLBEntry` | `include/exec/tlb-common.h` | The actual cache entry structure |
| `address_space_translate` | `accel/tcg/cputlb.c` | Resolves GPA to a `MemoryRegionSection` |
| `tlb_set_page` | `accel/tcg/cputlb.c` | Populates the TLB after a page walk |
| `MemoryRegionOps` | `include/exec/memory.h` | Callback table for MMIO read/write |

Sources: `tcg/tcg.c`, `accel/tcg/cputlb.c`, `include/exec/memory.h`

---

# Page: Xtensa CPU Target (ESP32/ESP32-S3)

# Xtensa CPU Target (ESP32/ESP32-S3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/xtensa/pic_cpu.c](hw/xtensa/pic_cpu.c)
- [include/exec/gdbstub.h](include/exec/gdbstub.h)
- [include/semihosting/console.h](include/semihosting/console.h)
- [include/semihosting/semihost.h](include/semihosting/semihost.h)
- [include/semihosting/syscalls.h](include/semihosting/syscalls.h)
- [include/semihosting/uaccess.h](include/semihosting/uaccess.h)
- [linux-user/exit.c](linux-user/exit.c)
- [linux-user/semihost.c](linux-user/semihost.c)
- [semihosting/arm-compat-semi.c](semihosting/arm-compat-semi.c)
- [semihosting/config.c](semihosting/config.c)
- [semihosting/console.c](semihosting/console.c)
- [semihosting/guestfd.c](semihosting/guestfd.c)
- [semihosting/meson.build](semihosting/meson.build)
- [semihosting/stubs-all.c](semihosting/stubs-all.c)
- [semihosting/stubs-system.c](semihosting/stubs-system.c)
- [semihosting/syscalls.c](semihosting/syscalls.c)
- [semihosting/uaccess.c](semihosting/uaccess.c)
- [target/alpha/translate.c](target/alpha/translate.c)
- [target/m68k/m68k-semi.c](target/m68k/m68k-semi.c)
- [target/mips/tcg/sysemu/mips-semi.c](target/mips/tcg/sysemu/mips-semi.c)
- [target/sh4/cpu.c](target/sh4/cpu.c)
- [target/sh4/cpu.h](target/sh4/cpu.h)
- [target/sh4/gdbstub.c](target/sh4/gdbstub.c)
- [target/sh4/helper.c](target/sh4/helper.c)
- [target/sh4/helper.h](target/sh4/helper.h)
- [target/sh4/op_helper.c](target/sh4/op_helper.c)
- [target/sh4/translate.c](target/sh4/translate.c)
- [target/xtensa/cpu.c](target/xtensa/cpu.c)
- [target/xtensa/cpu.h](target/xtensa/cpu.h)
- [target/xtensa/dbg_helper.c](target/xtensa/dbg_helper.c)
- [target/xtensa/exc_helper.c](target/xtensa/exc_helper.c)
- [target/xtensa/fpu_helper.c](target/xtensa/fpu_helper.c)
- [target/xtensa/gdbstub.c](target/xtensa/gdbstub.c)
- [target/xtensa/helper.c](target/xtensa/helper.c)
- [target/xtensa/helper.h](target/xtensa/helper.h)
- [target/xtensa/mmu_helper.c](target/xtensa/mmu_helper.c)
- [target/xtensa/op_helper.c](target/xtensa/op_helper.c)
- [target/xtensa/overlay_tool.h](target/xtensa/overlay_tool.h)
- [target/xtensa/translate.c](target/xtensa/translate.c)
- [target/xtensa/win_helper.c](target/xtensa/win_helper.c)
- [tests/tcg/sh4/Makefile.target](tests/tcg/sh4/Makefile.target)
- [tests/tcg/sh4/test-addv.c](tests/tcg/sh4/test-addv.c)
- [tests/tcg/sh4/test-macl.c](tests/tcg/sh4/test-macl.c)
- [tests/tcg/sh4/test-macw.c](tests/tcg/sh4/test-macw.c)
- [tests/tcg/sh4/test-subv.c](tests/tcg/sh4/test-subv.c)

</details>



This page documents the implementation of the Xtensa architecture in QEMU, with specific focus on the extensions and configurations used by Espressif's ESP32 and ESP32-S3 SoCs.

## Architecture Overview

The Xtensa implementation in QEMU is highly configurable to support the "extensible" nature of the Tensilica architecture. In the Espressif fork, this system is leveraged to model the LX6 (ESP32) and LX7 (ESP32-S3) cores.

### CPU State and Registration
The core state of an Xtensa CPU is defined in `CPUXtensaState` [target/xtensa/cpu.h:141-167](). This structure holds:
*   **General Purpose Registers**: 16 AR registers [target/xtensa/cpu.h:143]().
*   **Special Purpose Registers (SRs)**: A 256-entry array representing architecture-defined and user-defined SRs [target/xtensa/cpu.h:154]().
*   **User Registers (URs)**: A 256-entry array for user-level registers [target/xtensa/cpu.h:155]().
*   **Windowed Registers**: Support for the Xtensa register windowing mechanism, including `windowbase` and `windowstart` [target/xtensa/cpu.h:121-122]().

The `XtensaCPU` object [target/xtensa/cpu.h:582-588]() wraps this state and integrates with the QEMU Object Model (QOM).

### Core Configuration (Overlays)
Xtensa cores are defined by "overlays" that specify available instructions, register files, and memory maps.
*   **XtensaConfig**: This structure defines the specific instance of a core [target/xtensa/cpu.h:496-571]().
*   **ISA Initialization**: The `init_libisa` function [target/xtensa/helper.c:91-149]() initializes the instruction set architecture (ISA) based on the core's internal definitions, mapping opcodes to translation functions.

### Code Entity Map: CPU State
The following diagram bridges the architectural concepts to the C structures and variables used in the engine.

```mermaid
graph TD
    subgraph "Guest State (Code Entities)"
        CPUXtensaState["struct CPUXtensaState"]
        XtensaConfig["struct XtensaConfig"]
        CPUXtensaState --> |"config"| XtensaConfig
        CPUXtensaState --> |"regs[16]"| AR_Regs["AR Registers"]
        CPUXtensaState --> |"sregs[256]"| SR_Regs["Special Registers"]
        CPUXtensaState --> |"uregs[256]"| UR_Regs["User Registers"]
    end

    subgraph "TCG Translation Entities"
        cpu_R["cpu_R[16] (TCGv_i32)"]
        cpu_SR["cpu_SR[256] (TCGv_i32)"]
        cpu_pc["cpu_pc (TCGv_i32)"]
    end

    AR_Regs -.-> |"Mapped by xtensa_translate_init"| cpu_R
    SR_Regs -.-> |"Mapped by xtensa_translate_init"| cpu_SR
    CPUXtensaState --> |"pc"| cpu_pc
```
Sources: [target/xtensa/cpu.h:141-167](), [target/xtensa/translate.c:52-65](), [target/xtensa/translate.c:103-194]()

## Instruction Translation (TCG)

Translation is handled in `target/xtensa/translate.c`. The process converts Xtensa instructions into Tiny Code Generator (TCG) opcodes.

### Translation Pipeline
1.  **Initialization**: `xtensa_translate_init` [target/xtensa/translate.c:103-194]() allocates TCG global memory for registers so they can be accessed efficiently during execution.
2.  **Loop**: The `translator_loop` (via `xtensa_tr_translate_insn`) fetches bytes and decodes them using the `libisa` library.
3.  **Opcode Lookup**: The engine uses `xtensa_find_opcode_ops` [target/xtensa/helper.c:73-89]() to find the translation function for a specific instruction.

### TIE Support (ESP32-S3)
The ESP32-S3 includes Tensilica Instruction Extensions (TIE) for accelerated operations (e.g., AI and crypto). These are handled in specialized translation files:
*   **translate_tie_esp32s3.c**: Contains the logic for S3-specific instructions.
*   **Custom Opcode Tables**: These tables map the extended opcodes to TCG generation logic or helper functions.

Sources: [target/xtensa/translate.c:103-194](), [target/xtensa/helper.c:91-149]()

## Exception and Interrupt Handling

Xtensa uses a sophisticated exception model with multiple interrupt levels and vector bases.

### Key Components
*   **VECBASE**: The Special Register [target/xtensa/cpu.h:157]() that defines the base address for exception vectors.
*   **EXCCAUSE**: Register indicating the reason for the exception [target/xtensa/cpu.h:158]().
*   **Interrupt Levels**: Managed via the `PS` (Processor Status) register's `INTLEVEL` bits [target/xtensa/cpu.h:169]().

### Flow of an Exception
1.  An exception condition is detected (e.g., illegal instruction, window overflow).
2.  `HELPER(exception)` or `xtensa_deliver_interrupt` is called.
3.  The CPU saves the current PC and PS into `EPCx` and `EPSx` registers.
4.  The PC is set to the calculated vector address: `VECBASE + offset` [target/xtensa/cpu.c:108]().

### Code Entity Map: Exception Handling
```mermaid
sequenceDiagram
    participant G as Guest Code
    participant T as TCG Translator
    participant H as Exception Helper
    participant S as CPUState (Env)

    G->>T: Executes Illegal Instruction
    T->>H: Calls HELPER(exception_cause)
    H->>S: Sets env->sregs[EXCCAUSE]
    H->>S: Sets env->sregs[EPC1] = env->pc
    H->>S: env->pc = env->config->exception_vector[... ]
    S->>G: Resume execution at Vector
```
Sources: [target/xtensa/cpu.h:141-167](), [target/xtensa/cpu.c:96-138](), [target/xtensa/op_helper.c:39-72]()

## GDB Stub Integration

The Xtensa target provides a custom GDB stub implementation to handle the complex register mapping of the architecture.

### Register Mapping
Because Xtensa allows for a variable number of registers depending on the core configuration, the GDB stub uses a dynamic map:
*   **gdb_regmap**: Defined in `XtensaConfig` [target/xtensa/cpu.h:557]().
*   **gdb_read_register**: Logic to return the value of a register to GDB based on its index in the XML description [target/xtensa/gdbstub.c]().
*   **XML Generation**: QEMU generates a dynamic XML file representing the core's registers (AR, SR, UR, and TIE) which is sent to the GDB client.

### Debug Features
*   **Breakpoints/Watchpoints**: Implemented using the `IBREAKA`/`DBREAKA` registers [target/xtensa/cpu.h:143-144]().
*   **Step Support**: Handled via the `ICOUNT` (Instruction Count) register and `ICOUNTLEVEL` [target/xtensa/cpu.h:162-163]().

Sources: [target/xtensa/cpu.h:557](), [target/xtensa/cpu.c:176-181](), [include/exec/gdbstub.h:20-42]()

## Semihosting

Xtensa supports semihosting, allowing the guest to perform I/O operations (like `printf` or file access) by triggering a specific exception that QEMU intercepts.

*   **Mechanism**: Usually triggered by a `BREAK 1, 14` instruction.
*   **Handler**: The exception handler in QEMU checks the break operand; if it matches the semihosting code, it executes the host-side equivalent (e.g., `open`, `read`, `write`) [semihosting/syscalls.c:115-144]().

Sources: [target/xtensa/translate.c:38](), [semihosting/syscalls.c:1-20]()

---

# Page: RISC-V CPU Target (ESP32-C3)

# RISC-V CPU Target (ESP32-C3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/exec/breakpoint.h](include/exec/breakpoint.h)
- [target/mips/tcg/fpu_helper.c](target/mips/tcg/fpu_helper.c)
- [target/mips/tcg/sysemu/lcsr_helper.c](target/mips/tcg/sysemu/lcsr_helper.c)
- [target/riscv/bitmanip_helper.c](target/riscv/bitmanip_helper.c)
- [target/riscv/cpu-qom.h](target/riscv/cpu-qom.h)
- [target/riscv/cpu.c](target/riscv/cpu.c)
- [target/riscv/cpu.h](target/riscv/cpu.h)
- [target/riscv/cpu_bits.h](target/riscv/cpu_bits.h)
- [target/riscv/cpu_cfg.h](target/riscv/cpu_cfg.h)
- [target/riscv/cpu_helper.c](target/riscv/cpu_helper.c)
- [target/riscv/cpu_vendorid.h](target/riscv/cpu_vendorid.h)
- [target/riscv/csr.c](target/riscv/csr.c)
- [target/riscv/debug.c](target/riscv/debug.c)
- [target/riscv/debug.h](target/riscv/debug.h)
- [target/riscv/fpu_helper.c](target/riscv/fpu_helper.c)
- [target/riscv/gdbstub.c](target/riscv/gdbstub.c)
- [target/riscv/helper.h](target/riscv/helper.h)
- [target/riscv/insn32.decode](target/riscv/insn32.decode)
- [target/riscv/insn_trans/trans_privileged.c.inc](target/riscv/insn_trans/trans_privileged.c.inc)
- [target/riscv/insn_trans/trans_rva.c.inc](target/riscv/insn_trans/trans_rva.c.inc)
- [target/riscv/insn_trans/trans_rvb.c.inc](target/riscv/insn_trans/trans_rvb.c.inc)
- [target/riscv/insn_trans/trans_rvbf16.c.inc](target/riscv/insn_trans/trans_rvbf16.c.inc)
- [target/riscv/insn_trans/trans_rvd.c.inc](target/riscv/insn_trans/trans_rvd.c.inc)
- [target/riscv/insn_trans/trans_rvf.c.inc](target/riscv/insn_trans/trans_rvf.c.inc)
- [target/riscv/insn_trans/trans_rvh.c.inc](target/riscv/insn_trans/trans_rvh.c.inc)
- [target/riscv/insn_trans/trans_rvi.c.inc](target/riscv/insn_trans/trans_rvi.c.inc)
- [target/riscv/insn_trans/trans_rvm.c.inc](target/riscv/insn_trans/trans_rvm.c.inc)
- [target/riscv/insn_trans/trans_rvv.c.inc](target/riscv/insn_trans/trans_rvv.c.inc)
- [target/riscv/insn_trans/trans_rvvk.c.inc](target/riscv/insn_trans/trans_rvvk.c.inc)
- [target/riscv/insn_trans/trans_rvzacas.c.inc](target/riscv/insn_trans/trans_rvzacas.c.inc)
- [target/riscv/insn_trans/trans_rvzfh.c.inc](target/riscv/insn_trans/trans_rvzfh.c.inc)
- [target/riscv/insn_trans/trans_svinval.c.inc](target/riscv/insn_trans/trans_svinval.c.inc)
- [target/riscv/insn_trans/trans_xthead.c.inc](target/riscv/insn_trans/trans_xthead.c.inc)
- [target/riscv/internals.h](target/riscv/internals.h)
- [target/riscv/kvm/kvm-cpu.c](target/riscv/kvm/kvm-cpu.c)
- [target/riscv/kvm/kvm_riscv.h](target/riscv/kvm/kvm_riscv.h)
- [target/riscv/kvm/meson.build](target/riscv/kvm/meson.build)
- [target/riscv/machine.c](target/riscv/machine.c)
- [target/riscv/op_helper.c](target/riscv/op_helper.c)
- [target/riscv/pmp.c](target/riscv/pmp.c)
- [target/riscv/pmp.h](target/riscv/pmp.h)
- [target/riscv/pmu.c](target/riscv/pmu.c)
- [target/riscv/pmu.h](target/riscv/pmu.h)
- [target/riscv/tcg/tcg-cpu.c](target/riscv/tcg/tcg-cpu.c)
- [target/riscv/tcg/tcg-cpu.h](target/riscv/tcg/tcg-cpu.h)
- [target/riscv/trace-events](target/riscv/trace-events)
- [target/riscv/translate.c](target/riscv/translate.c)
- [target/riscv/vcrypto_helper.c](target/riscv/vcrypto_helper.c)
- [target/riscv/vector_helper.c](target/riscv/vector_helper.c)
- [target/riscv/vector_internals.c](target/riscv/vector_internals.c)
- [target/riscv/vector_internals.h](target/riscv/vector_internals.h)
- [target/riscv/xthead.decode](target/riscv/xthead.decode)

</details>



This page documents the RISC-V architecture implementation in QEMU, specifically focusing on the components relevant to the **ESP32-C3** SoC. The ESP32-C3 utilizes a custom single-core RISC-V implementation that extends the standard unprivileged and privileged RISC-V specifications with Espressif-specific features for interrupt management and performance monitoring.

## CPU State and Architecture (CPURISCVState)

The core of the RISC-V target is the `CPURISCVState` structure (aliased as `CPUArchState`), which maintains the architectural state of a hart.

### Key Components
*   **General Purpose Registers**: 32 registers (`gpr[32]`) and their high halves for 128-bit support (`gprh[32]`) [target/riscv/cpu.h:198-199]().
*   **Program Counter**: The `pc` field tracks the current execution point [target/riscv/cpu.h:211]().
*   **Control and Status Registers (CSRs)**: Managed via a functional table and predicate system [target/riscv/csr.c:34-42]().
*   **Privilege Modes**: Supports User (U), Supervisor (S), and Machine (M) modes, tracked in `env->priv` [target/riscv/cpu_helper.c:44]().

### RISC-V CPU State Layout
The following diagram bridges the logical CPU state to the code entities in `CPURISCVState`.

**Diagram: RISC-V CPU State Mapping**
```mermaid
graph TD
    subgraph "CPURISCVState (target/riscv/cpu.h)"
        GPR["gpr[32] (General Purpose Regs)"]
        FPR["fpr[32] (Floating Point Regs)"]
        VREG["vreg[] (Vector Regs)"]
        CSR["CSR Fields (mstatus, mtvec, etc.)"]
        PC["pc (Program Counter)"]
        PRIV["priv (Current Privilege Level)"]
    end

    subgraph "Execution Logic"
        TRANS["translator_loop (target/riscv/translate.c)"]
        HELPER["op_helper.c / csr.c"]
    end

    TRANS --> PC
    TRANS --> GPR
    HELPER --> CSR
    HELPER --> PRIV
```
Sources: [target/riscv/cpu.h:197-250](), [target/riscv/translate.c:59-124]()

## ISA Extension System

QEMU RISC-V uses a flexible configuration system to enable or disable ISA extensions (e.g., RV32I, RVM, RVC).

*   **MISA Bits**: Standard single-letter extensions are defined in the `misa_bits` array [target/riscv/cpu.c:44-45]().
*   **Multi-letter Extensions**: Extensions like `Zicsr` or `Zifencei` are tracked in the `RISCVCPUMultiExtConfig` structure and validated during CPU realization [target/riscv/cpu.c:100-160]().
*   **Implied Rules**: Some extensions automatically enable others (e.g., 'G' implies 'IMAFD'). This is managed by `RISCVCPUImpliedExtsRule` [target/riscv/cpu.h:132-148]().

Sources: [target/riscv/cpu.c:43-160](), [target/riscv/cpu.h:57-77]()

## Instruction Decoder (Decodetree)

The RISC-V target uses QEMU's `decodetree` tool to generate a highly efficient instruction dispatcher.

*   **Logic Flow**: The translator reads a 16-bit or 32-bit instruction, and the generated `decode_insn32` function matches it against patterns defined in `.decode` files [target/riscv/translate.c:1150-1170]().
*   **Definition Files**: 
    *   `insn32.decode`: Main 32-bit instruction set [target/riscv/insn32.decode:1-170]().
    *   `insn16.decode`: Compressed (RVC) instructions.
*   **Trans-functions**: Each instruction pattern maps to a C function (prefixed with `trans_`) that generates TCG ops. For example, `trans_addi` in `trans_rvi.c.inc`.

Sources: [target/riscv/insn32.decode:115-165](), [target/riscv/translate.c:1140-1180]()

## CSR Management (csr.c)

CSR access is governed by a table of `riscv_csr_operations`. Each CSR is associated with:
1.  **Predicate**: A function that checks if the CSR is accessible in the current state (e.g., privilege level, extension enabled) [target/riscv/csr.c:46-76]().
2.  **Read/Write/Read-Modify-Write**: Functional handlers for the actual register access [target/riscv/csr.c:34-42]().

### CSR Access Flow
```mermaid
sequenceDiagram
    participant T as TCG Generated Code
    participant H as helper_csrrw (op_helper.c)
    participant C as riscv_csrrw (csr.c)
    participant P as Predicate Function

    T->>H: call csr_helper
    H->>C: riscv_csrrw(env, csr_no, ...)
    C->>P: check predicate(env, csr_no)
    alt Access Allowed
        P-->>C: RISCV_EXCP_NONE
        C->>C: Execute read/write handler
        C-->>H: Success
    else Access Denied
        P-->>C: RISCV_EXCP_ILLEGAL_INST
        C-->>H: Raise Exception
    end
```
Sources: [target/riscv/csr.c:34-90](), [target/riscv/op_helper.c:62-82]()

## Physical Memory Protection (PMP)

The PMP unit allows Machine-mode software to restrict access to physical memory regions.
*   **State**: Tracked in `env->pmp_state` with up to 16 regions [target/riscv/cpu.h:157]().
*   **Validation**: Every memory access (TLB fill) calls `pmp_hart_has_privs` to verify if the access type (Read/Write/Exec) is permitted for the given address [target/riscv/pmp.c]().

Sources: [target/riscv/cpu.h:157-160](), [target/riscv/pmp.h]()

## Vector Extension (RVV)

The Vector extension implementation supports configurable vector lengths (`VLEN`).
*   **Storage**: Vector registers are stored in `env->vreg[]` as 64-bit host-endian chunks [target/riscv/cpu.h:202]().
*   **Helpers**: Complex vector operations (e.g., unit-stride loads, arithmetic) are implemented in `vector_helper.c` [target/riscv/vector_helper.c:34-88]().
*   **Translation**: `trans_rvv.c.inc` handles the generation of calls to vector helpers [target/riscv/insn_trans/trans_rvv.c.inc:162-190]().

Sources: [target/riscv/vector_helper.c:34-150](), [target/riscv/insn_trans/trans_rvv.c.inc:1-50]()

## Espressif-Specific Extensions (EspRISCVCPU)

For the ESP32-C3, the standard RISC-V model is extended via the `EspRISCVCPU` structure and specific configuration flags to support custom hardware.

### Custom Interrupt Handling
The ESP32-C3 uses a custom **Interrupt Matrix** to map hardware peripheral interrupts to CPU interrupts.
*   **CLIC/PLIC**: While standard RISC-V uses PLIC/CLIC, Espressif harts often use a simplified `intmatrix` controller that interfaces with the CPU's `mip`/`mie` bits.
*   **Execution Loop**: `riscv_cpu_exec_interrupt` checks for pending interrupts in the standard `mip` register and Espressif-specific interrupt lines [target/riscv/tcg/tcg-cpu.c:141]().

### Cycle Counting and Performance
Espressif-specific CSRs for cycle counting and internal performance monitoring are integrated into the CSR functional table.
*   **Custom CSRs**: Added to `csr_ops` table to allow guest access to ESP32-C3 specific registers.
*   **Cycle Accuracy**: TCG utilizes `icount` and `cpu_get_host_ticks()` to provide a consistent view of the `mcycle` CSR [target/riscv/csr.c:106-130]().

## KVM Acceleration Interface

While the ESP32-C3 is primarily emulated via TCG, the RISC-V target includes a KVM interface for supported host architectures.
*   **State Sync**: `riscv_cpu_get_regs` and `riscv_cpu_set_regs` synchronize the `CPURISCVState` with the KVM kernel module [target/riscv/kvm/kvm-cpu.c]().
*   **CSR Sync**: Standard CSRs are synchronized via the `kvm_riscv_reg_id` mapping.

Sources: [target/riscv/kvm/kvm_riscv.h](), [target/riscv/cpu.c:36-38]()

---

# Page: Hardware Device Models

# Hardware Device Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/core/bus.c](hw/core/bus.c)
- [hw/core/hotplug.c](hw/core/hotplug.c)
- [hw/core/qdev-prop-internal.h](hw/core/qdev-prop-internal.h)
- [hw/core/qdev-properties-system.c](hw/core/qdev-properties-system.c)
- [hw/core/qdev-properties.c](hw/core/qdev-properties.c)
- [hw/core/qdev.c](hw/core/qdev.c)
- [hw/virtio/virtio-stub.c](hw/virtio/virtio-stub.c)
- [include/hw/hotplug.h](include/hw/hotplug.h)
- [include/hw/qdev-core.h](include/hw/qdev-core.h)
- [include/hw/qdev-properties-system.h](include/hw/qdev-properties-system.h)
- [include/hw/qdev-properties.h](include/hw/qdev-properties.h)
- [include/monitor/hmp-target.h](include/monitor/hmp-target.h)
- [include/monitor/qdev.h](include/monitor/qdev.h)
- [include/qapi/forward-visitor.h](include/qapi/forward-visitor.h)
- [include/qemu/config-file.h](include/qemu/config-file.h)
- [include/qemu/keyval.h](include/qemu/keyval.h)
- [include/qemu/option.h](include/qemu/option.h)
- [include/qom/object.h](include/qom/object.h)
- [include/qom/object_interfaces.h](include/qom/object_interfaces.h)
- [monitor/hmp-cmds-target.c](monitor/hmp-cmds-target.c)
- [monitor/hmp-target.c](monitor/hmp-target.c)
- [monitor/meson.build](monitor/meson.build)
- [monitor/qemu-config-qmp.c](monitor/qemu-config-qmp.c)
- [qapi/qapi-forward-visitor.c](qapi/qapi-forward-visitor.c)
- [qapi/virtio.json](qapi/virtio.json)
- [qom/container.c](qom/container.c)
- [qom/object.c](qom/object.c)
- [qom/object_interfaces.c](qom/object_interfaces.c)
- [qom/qom-qmp-cmds.c](qom/qom-qmp-cmds.c)
- [scripts/clean-includes](scripts/clean-includes)
- [scripts/feature_to_c.py](scripts/feature_to_c.py)
- [stubs/gdbstub.c](stubs/gdbstub.c)
- [stubs/target-get-monitor-def.c](stubs/target-get-monitor-def.c)
- [stubs/target-monitor-defs.c](stubs/target-monitor-defs.c)
- [tests/unit/check-qom-proplist.c](tests/unit/check-qom-proplist.c)
- [tests/unit/test-forward-visitor.c](tests/unit/test-forward-visitor.c)
- [tests/unit/test-keyval.c](tests/unit/test-keyval.c)
- [util/keyval.c](util/keyval.c)
- [util/qemu-config.c](util/qemu-config.c)
- [util/qemu-option.c](util/qemu-option.c)

</details>



This page provides a high-level overview of the hardware emulation framework in QEMU, specifically focusing on the QEMU Object Model (QOM) and the device infrastructure (`qdev`) used to model Espressif SoCs and their peripherals.

## Infrastructure Overview

QEMU uses a layered approach to hardware modeling. At the base is **QOM**, providing object-oriented capabilities to C. Built upon QOM is **qdev**, which organizes devices into a tree structure connected by buses.

### QOM and Device Model Framework
The **QEMU Object Model (QOM)** is the foundational framework for all device emulation. It manages type registration, inheritance, and properties.
*   **Type Registration**: Devices are defined using `TypeInfo` [qom/object.c:103-138]() and registered via `type_register_static()` [qom/object.c:184-187]().
*   **Lifecycle**: Devices undergo a multi-stage lifecycle: `instance_init` (initializes C structs), property setting, and `realize` (allocates resources like memory regions or IRQs) [include/hw/qdev-core.h:21-49]().
*   **Properties**: Hardware state is exposed via properties defined in `Property` arrays [include/hw/qdev-properties.h:15-30]() and linked to C struct fields using macros like `DEFINE_PROP_UINT32` [include/hw/qdev-properties.h:158-158]().

For details, see [QOM and Device Model Framework](#4.1).

### Code Entity Relationship: QOM to qdev
The following diagram illustrates how the abstract QOM types translate into the concrete device infrastructure used by the Espressif target.

```mermaid
graph TD
    subgraph "QOM Core Space (qom/object.c)"
        [TYPE_OBJECT] --> [ObjectClass]
        [ObjectClass] --> [TypeImpl]
    end

    subgraph "Device Space (hw/core/qdev.c)"
        [TYPE_DEVICE] -- "Inherits" --> [TYPE_OBJECT]
        [DeviceState] -- "Instance of" --> [TYPE_DEVICE]
        [DeviceClass] -- "Class of" --> [TYPE_DEVICE]
    end

    subgraph "Espressif Implementation"
        [ESP32_UART] -- "Is a" --> [DeviceState]
        [DeviceClass] -- "Defines" --> [DeviceRealize_fn]
    end

    [DeviceRealize_fn] -- "Callback" --> [esp32_uart_realize]
```
Sources: [qom/object.c:48-75](), [include/hw/qdev-core.h:76-113](), [hw/core/qdev.c:147-150]()

---

## Major Device Categories

Hardware in QEMU is categorized to allow generic subsystems (like the networking stack or block layer) to interact with emulated controllers.

### Machine Initialization and ACPI/FDT
Machines (boards) serve as the containers for SoCs and peripherals. The `MachineClass` defines how the system is wired together. In Espressif targets, this involves setting up the CPU, mapping the internal SRAM/ROM, and attaching the peripheral bus.
For details, see [Machine Initialization and ACPI/FDT](#4.2).

### VirtIO Devices and Vhost
VirtIO provides high-performance "virtual" hardware. While not standard on physical ESP32 hardware, QEMU uses VirtIO for efficient communication between the guest and host (e.g., `virtio-net`, `virtio-serial`).
For details, see [VirtIO Devices and Vhost](#4.3).

### Storage Devices
This category covers controllers for non-volatile memory. In the Espressif fork, this primarily involves the SPI Flash emulation (`m25p80`) and the SD/MMC controller used for external storage.
For details, see [Storage Devices (IDE, SCSI, NVMe, SD)](#4.4).

### Network Devices and Networking Stack
QEMU separates the emulated NIC (Hardware Model) from the backend (Host Stack). For Espressif, this includes the Wi-Fi/Ethernet peripheral models and the TWAI (CAN bus) controller [hw/core/qdev-properties-system.c:34-34]().
For details, see [Network Devices and Networking Stack](#4.5).

### Display, UI, and Audio
Covers graphical output and user interaction. This includes the virtual RGB framebuffer used to visualize ESP32 display projects.
For details, see [Display, UI, and Audio](#4.6).

---

## Configuration and Instantiation

Devices can be instantiated via the command line (`-device`) or programmatically within a machine's initialization function.

### Command Line to Code Flow
When a user passes `-device esp32-uart,chardev=id`, QEMU performs a lookup in the type table and initializes the object.

```mermaid
sequenceDiagram
    participant CLI as "Command Line (-device)"
    participant QOPT as "QemuOpts (util/qemu-option.c)"
    participant QOM as "QOM (qom/object.c)"
    participant QDEV as "qdev (hw/core/qdev.c)"

    CLI->>QOPT: qemu_opts_parse()
    QOPT->>QOM: object_new("esp32-uart")
    QOM->>QOM: type_table_lookup()
    QOM->>QDEV: device_new()
    QDEV->>QDEV: qdev_realize()
    Note over QDEV: Calls DeviceClass->realize
```
Sources: [util/qemu-option.c:132-133](), [hw/core/qdev.c:147-150](), [include/hw/qdev-core.h:167-167]()

### Property Management
Properties bridge the gap between user configuration and the C internal state.
*   **Static Properties**: Defined in the device source code using `device_class_set_props()` [include/hw/qdev-core.h:134-139]().
*   **Global Properties**: Allow overriding default values for all instances of a device type [hw/core/qdev-properties-system.c:44-44]().

| Macro | Type | Description |
| :--- | :--- | :--- |
| `DEFINE_PROP_BOOL` | `bool` | Maps to a boolean C field [include/hw/qdev-properties.h:103-106]() |
| `DEFINE_PROP_UINT32` | `uint32_t` | Maps to a 32-bit integer [include/hw/qdev-properties.h:158-158]() |
| `DEFINE_PROP_LINK` | `Object*` | Creates a pointer to another QOM object [include/hw/qdev-properties.h:149-151]() |
| `DEFINE_PROP_DRIVE` | `BlockBackend*` | Links a device to a storage backend [hw/core/qdev-properties-system.c:237-242]() |

Sources: [include/hw/qdev-properties.h:67-165](), [hw/core/qdev-properties.c:14-26]()

---

# Page: QOM and Device Model Framework

# QOM and Device Model Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu-common.c](cpu-common.c)
- [cpu-target.c](cpu-target.c)
- [dump/dump-hmp-cmds.c](dump/dump-hmp-cmds.c)
- [dump/dump.c](dump/dump.c)
- [dump/meson.build](dump/meson.build)
- [dump/win_dump.c](dump/win_dump.c)
- [dump/win_dump.h](dump/win_dump.h)
- [hw/acpi/acpi-stub.c](hw/acpi/acpi-stub.c)
- [hw/core/bus.c](hw/core/bus.c)
- [hw/core/cpu-common.c](hw/core/cpu-common.c)
- [hw/core/cpu-sysemu.c](hw/core/cpu-sysemu.c)
- [hw/core/hotplug.c](hw/core/hotplug.c)
- [hw/core/qdev-prop-internal.h](hw/core/qdev-prop-internal.h)
- [hw/core/qdev-properties-system.c](hw/core/qdev-properties-system.c)
- [hw/core/qdev-properties.c](hw/core/qdev-properties.c)
- [hw/core/qdev.c](hw/core/qdev.c)
- [hw/virtio/virtio-stub.c](hw/virtio/virtio-stub.c)
- [include/hw/core/cpu.h](include/hw/core/cpu.h)
- [include/hw/core/sysemu-cpu-ops.h](include/hw/core/sysemu-cpu-ops.h)
- [include/hw/hotplug.h](include/hw/hotplug.h)
- [include/hw/qdev-core.h](include/hw/qdev-core.h)
- [include/hw/qdev-properties-system.h](include/hw/qdev-properties-system.h)
- [include/hw/qdev-properties.h](include/hw/qdev-properties.h)
- [include/monitor/hmp-target.h](include/monitor/hmp-target.h)
- [include/monitor/qdev.h](include/monitor/qdev.h)
- [include/qapi/forward-visitor.h](include/qapi/forward-visitor.h)
- [include/qemu/config-file.h](include/qemu/config-file.h)
- [include/qemu/keyval.h](include/qemu/keyval.h)
- [include/qemu/option.h](include/qemu/option.h)
- [include/qemu/typedefs.h](include/qemu/typedefs.h)
- [include/qemu/win_dump_defs.h](include/qemu/win_dump_defs.h)
- [include/qom/object.h](include/qom/object.h)
- [include/qom/object_interfaces.h](include/qom/object_interfaces.h)
- [include/sysemu/dump-arch.h](include/sysemu/dump-arch.h)
- [include/sysemu/dump.h](include/sysemu/dump.h)
- [include/sysemu/memory_mapping.h](include/sysemu/memory_mapping.h)
- [monitor/hmp-cmds-target.c](monitor/hmp-cmds-target.c)
- [monitor/hmp-target.c](monitor/hmp-target.c)
- [monitor/meson.build](monitor/meson.build)
- [monitor/qemu-config-qmp.c](monitor/qemu-config-qmp.c)
- [qapi/qapi-forward-visitor.c](qapi/qapi-forward-visitor.c)
- [qapi/virtio.json](qapi/virtio.json)
- [qom/container.c](qom/container.c)
- [qom/object.c](qom/object.c)
- [qom/object_interfaces.c](qom/object_interfaces.c)
- [qom/qom-qmp-cmds.c](qom/qom-qmp-cmds.c)
- [scripts/clean-includes](scripts/clean-includes)
- [scripts/feature_to_c.py](scripts/feature_to_c.py)
- [stubs/dump.c](stubs/dump.c)
- [stubs/gdbstub.c](stubs/gdbstub.c)
- [stubs/target-get-monitor-def.c](stubs/target-get-monitor-def.c)
- [stubs/target-monitor-defs.c](stubs/target-monitor-defs.c)
- [system/memory_mapping.c](system/memory_mapping.c)
- [target/i386/arch_memory_mapping.c](target/i386/arch_memory_mapping.c)
- [tests/unit/check-qom-proplist.c](tests/unit/check-qom-proplist.c)
- [tests/unit/test-forward-visitor.c](tests/unit/test-forward-visitor.c)
- [tests/unit/test-keyval.c](tests/unit/test-keyval.c)
- [util/keyval.c](util/keyval.c)
- [util/qemu-config.c](util/qemu-config.c)
- [util/qemu-option.c](util/qemu-option.c)

</details>



The QEMU Object Model (QOM) provides a framework for registering user-definable types and instantiating objects, facilitating a multi-inheritance class hierarchy in C. It is the foundation upon which the Device Model (`qdev`) is built, providing the lifecycle management, property system, and bus infrastructure required to emulate complex SoCs like the ESP32 series.

## 1. QEMU Object Model (QOM) Core

QOM implements a dynamic type system. Every QOM type is defined by a `TypeInfo` structure and registered into a global hash table.

### Type Registration and Hierarchy
Types are registered using `type_register_static()` [qom/object.c:184-187](). This creates a `TypeImpl` [qom/object.c:48-75]() which stores the class and instance sizes, initialization callbacks, and inheritance relationships.

| Structure | Role | Definition |
| :--- | :--- | :--- |
| `TypeInfo` | Temporary description used for registration. | [include/qom/object.h:471-496]() |
| `TypeImpl` | Internal representation of a registered type. | [qom/object.c:48-75]() |
| `ObjectClass` | The base structure for all class definitions. | [include/qom/object.h:127-139]() |
| `Object` | The base structure for all object instances. | [include/qom/object.h:153-161]() |

### Object Lifecycle
1.  **Instance Initialization**: `object_new()` allocates memory for the `Object` and calls `instance_init` recursively from the root parent down to the leaf [qom/object.c:62-64]().
2.  **Class Initialization**: `class_init` is called once per type to initialize the `ObjectClass` structure, typically setting up virtual function pointers [qom/object.c:57-58]().
3.  **Finalization**: When the reference count (`obj->ref`) reaches zero, `instance_finalize` is called to clean up resources [qom/object.c:64]().

**Sources:** [qom/object.c:40-200](), [include/qom/object.h:15-170]()

---

## 2. Device Model (qdev)

The `qdev` framework sits on top of QOM, specializing `Object` into `DeviceState` and `ObjectClass` into `DeviceClass`.

### Key Code Entities Bridge
This diagram maps the natural language concepts of "Hardware Devices" to the specific C structures and functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Dev["Hardware Device"]
        Prop["Configuration Parameter"]
        Bus["Communication Path"]
        Life["Lifecycle Stage"]
    end

    subgraph "Code Entity Space"
        TYPE_DEVICE["TYPE_DEVICE (String)"]
        DeviceState["struct DeviceState"]
        DeviceClass["struct DeviceClass"]
        Property["struct Property"]
        Realize["DeviceRealize (Function Pointer)"]
        BusState["struct BusState"]
    end

    Dev --> TYPE_DEVICE
    TYPE_DEVICE --> DeviceState
    TYPE_DEVICE --> DeviceClass
    Prop --> Property
    Bus --> BusState
    Life --> Realize

    style TYPE_DEVICE font-family:monospace
    style DeviceState font-family:monospace
    style DeviceClass font-family:monospace
    style Property font-family:monospace
    style Realize font-family:monospace
    style BusState font-family:monospace
```
**Sources:** [include/hw/qdev-core.h:76-182](), [include/hw/qdev-properties.h:15-30]()

### Device Realization Lifecycle
Unlike standard QOM objects, devices have a "realization" stage where they transition from a configuration state to an operational state.

1.  **`instance_init`**: Sets default values. Must not fail or have side effects that affect other devices [include/hw/qdev-core.h:26-32]().
2.  **Property Setting**: Parameters are set via `qdev_prop_set_*` functions [hw/core/qdev-properties.c:14-26]().
3.  **`realize`**: The `DeviceClass->realize` callback is invoked [include/hw/qdev-core.h:167](). This is where the device validates its properties, initializes memory regions, and connects IRQs.
4.  **`reset`**: Devices implement the `ResettableClass` interface to handle hardware reset signals [include/hw/qdev-core.h:11]().

**Sources:** [include/hw/qdev-core.h:13-70](), [hw/core/qdev.c:147-160]()

---

## 3. Properties and Configuration

Properties allow users to configure devices via the command line (`-device`) or QMP (`device_add`).

### Property Definitions
Properties are defined in a static array within the device's source file using macros like `DEFINE_PROP_UINT32` [include/hw/qdev-properties.h:158](). These associate a name with a specific offset in the `DeviceState` structure [include/hw/qdev-properties.h:67-73]().

| Property Type | Info Structure | Implementation |
| :--- | :--- | :--- |
| Bit/Bool | `qdev_prop_bit` | [hw/core/qdev-properties.c:178]() |
| Integer | `qdev_prop_uint32` | [hw/core/qdev-properties.c:415]() |
| Drive | `qdev_prop_drive` | [hw/core/qdev-properties-system.c:237]() |
| Chardev | `qdev_prop_chr` | [hw/core/qdev-properties-system.c:461]() |

### Data Flow: Command Line to Device State
The following diagram illustrates how a user-provided string becomes a typed value inside a device structure.

```mermaid
sequenceDiagram
    participant User as Command Line (-device)
    participant QemuOpts as QemuOpts (util/qemu-option.c)
    participant QOM as QOM Property System
    participant Dev as DeviceState (Instance)

    User->>QemuOpts: "uart,baud=115200"
    QemuOpts->>QOM: object_property_set_str("baud", "115200")
    QOM->>QOM: field_prop_set()
    Note over QOM: Uses PropertyInfo->set
    QOM->>Dev: *(uint32_t*)(dev + offset) = 115200
```
**Sources:** [util/qemu-option.c:50-120](), [hw/core/qdev-properties.c:78-88](), [qom/object.c:1310-1330]()

---

## 4. Busses and Tree Hierarchy

Devices are organized into a tree. Every device (except the root) sits on a `BusState` [include/hw/qdev-core.h:233]().

### Bus Implementation
*   **`BusState`**: Represents the bus instance. It maintains a list of `BusChild` structures [hw/core/qdev.c:52-56]().
*   **`BusClass`**: Defines bus-specific behavior, such as address checking [hw/core/qdev.c:102-106]().
*   **System Bus**: The `TYPE_SYS_BUS` is the most common bus for SoC peripherals (like those in ESP32), where devices are mapped directly into the system memory map [hw/core/qdev.c:38]().

### Parent/Child Relationships
When a device is created, it is assigned a parent bus via `qdev_set_parent_bus()` [hw/core/qdev.c:108](). This adds the device to the bus's `children` list [hw/core/qdev.c:81-100](). This hierarchy is used for recursive operations like reset and power management.

**Sources:** [hw/core/qdev.c:58-145](), [include/hw/qdev-core.h:212-260]()

---

## 5. Target-Specific: CPU as a Device

In QEMU, CPUs are also QOM objects, inheriting from `TYPE_CPU` [include/hw/core/cpu.h:50]().

*   **`CPUClass`**: Contains target-agnostic function pointers for TCG translation, such as `has_work`, `set_pc`, and `gdb_read_register` [include/hw/core/cpu.h:146-180]().
*   **`CPUState`**: The instance structure containing the common CPU state (interrupt queues, halted state, mem_io_vtime) [include/hw/core/cpu.h:435-550]().
*   **Espressif Targets**: ESP32 and ESP32-S3 extend the `XtensaCPU` type, while ESP32-C3 extends the `RISCVCPU` type, both of which are themselves `DeviceState` objects.

**Sources:** [include/hw/core/cpu.h:1-200](), [hw/core/cpu-common.c:20-100]()

---

# Page: Machine Initialization and ACPI/FDT

# Machine Initialization and ACPI/FDT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/acpi_cpu_hotplug.rst](docs/specs/acpi_cpu_hotplug.rst)
- [docs/system/arm/sbsa.rst](docs/system/arm/sbsa.rst)
- [docs/system/arm/virt.rst](docs/system/arm/virt.rst)
- [hw/acpi/Kconfig](hw/acpi/Kconfig)
- [hw/acpi/acpi-pci-hotplug-stub.c](hw/acpi/acpi-pci-hotplug-stub.c)
- [hw/acpi/aml-build.c](hw/acpi/aml-build.c)
- [hw/acpi/bios-linker-loader.c](hw/acpi/bios-linker-loader.c)
- [hw/acpi/core.c](hw/acpi/core.c)
- [hw/acpi/cpu.c](hw/acpi/cpu.c)
- [hw/acpi/hmat.c](hw/acpi/hmat.c)
- [hw/acpi/hmat.h](hw/acpi/hmat.h)
- [hw/acpi/ich9.c](hw/acpi/ich9.c)
- [hw/acpi/memory_hotplug.c](hw/acpi/memory_hotplug.c)
- [hw/acpi/meson.build](hw/acpi/meson.build)
- [hw/acpi/pci-bridge-stub.c](hw/acpi/pci-bridge-stub.c)
- [hw/acpi/pci-bridge.c](hw/acpi/pci-bridge.c)
- [hw/acpi/pci.c](hw/acpi/pci.c)
- [hw/acpi/pcihp.c](hw/acpi/pcihp.c)
- [hw/acpi/piix4.c](hw/acpi/piix4.c)
- [hw/acpi/trace-events](hw/acpi/trace-events)
- [hw/acpi/viot.c](hw/acpi/viot.c)
- [hw/acpi/viot.h](hw/acpi/viot.h)
- [hw/arm/sbsa-ref.c](hw/arm/sbsa-ref.c)
- [hw/arm/virt-acpi-build.c](hw/arm/virt-acpi-build.c)
- [hw/arm/virt.c](hw/arm/virt.c)
- [hw/core/machine.c](hw/core/machine.c)
- [hw/i386/acpi-build.c](hw/i386/acpi-build.c)
- [hw/i386/pc.c](hw/i386/pc.c)
- [hw/i386/pc_piix.c](hw/i386/pc_piix.c)
- [hw/i386/pc_q35.c](hw/i386/pc_q35.c)
- [hw/isa/lpc_ich9.c](hw/isa/lpc_ich9.c)
- [hw/s390x/s390-virtio-ccw.c](hw/s390x/s390-virtio-ccw.c)
- [include/hw/acpi/acpi-defs.h](include/hw/acpi/acpi-defs.h)
- [include/hw/acpi/acpi.h](include/hw/acpi/acpi.h)
- [include/hw/acpi/aml-build.h](include/hw/acpi/aml-build.h)
- [include/hw/acpi/bios-linker-loader.h](include/hw/acpi/bios-linker-loader.h)
- [include/hw/acpi/cpu.h](include/hw/acpi/cpu.h)
- [include/hw/acpi/ich9.h](include/hw/acpi/ich9.h)
- [include/hw/acpi/memory_hotplug.h](include/hw/acpi/memory_hotplug.h)
- [include/hw/acpi/pci.h](include/hw/acpi/pci.h)
- [include/hw/acpi/pcihp.h](include/hw/acpi/pcihp.h)
- [include/hw/acpi/piix4.h](include/hw/acpi/piix4.h)
- [include/hw/arm/virt.h](include/hw/arm/virt.h)
- [include/hw/boards.h](include/hw/boards.h)
- [include/hw/i386/pc.h](include/hw/i386/pc.h)
- [tests/qtest/bios-tables-test-allowed-diff.h](tests/qtest/bios-tables-test-allowed-diff.h)

</details>



This page documents the machine-level initialization processes within QEMU, focusing on the setup of core machine states, the generation of Advanced Configuration and Power Interface (ACPI) tables, and Flattened Device Tree (FDT) blobs. These mechanisms allow the guest operating system to discover and configure hardware resources.

## Machine Initialization

QEMU uses the `MachineClass` and `MachineState` structures to define and manage different hardware platforms. The initialization process involves setting up memory layouts, CPU topologies, and essential system peripherals.

### Core Machine Classes
*   **`MachineClass`**: The base class for all machines, defining capabilities like `max_cpus`, `default_cpu_type`, and the `init` function pointer [include/hw/boards.h:172-271]().
*   **`PCMachineState`**: Extends `X86MachineState` to represent standard x86 PC platforms (i440fx and Q35). It manages PC-specific state such as the PCI bus, ACPI devices, and firmware configuration [include/hw/i386/pc.h:24-61]().
*   **`VirtMachineState`**: Represents the ARM `virt` platform, which is designed to be flexible and driven primarily by FDT or ACPI [hw/arm/virt.c:1-29]().

### Initialization Flow (x86)
For x86 machines, initialization typically begins in `pc_init1` (for i440fx/PIIX) or `pc_q35_init` (for Q35).

1.  **Memory Split Calculation**: QEMU determines the split between RAM below 4GB and above 4GB to accommodate the PCI hole [hw/i386/pc_piix.c:151-181]().
2.  **CPU Initialization**: `x86_cpus_init` instantiates the VCPUs based on the machine configuration [hw/i386/pc_piix.c:184]().
3.  **Peripheral Setup**: Essential devices like the Interrupt Controller (GSI/IOAPIC), Pit (i8254), and RTC (mc146818) are created [hw/i386/pc.c:1260-1310]().
4.  **Firmware Loading**: The system BIOS (SeaBIOS or OVMF) is loaded into memory via `pc_system_firmware_init` [hw/i386/pc_piix.c:210]().

### Initialization Flow (ARM Virt)
The ARM `virt` machine relies on a memory map (`base_memmap`) to define the location of flash, GIC, UART, and RTC [hw/arm/virt.c:159-180]().

#### Machine Initialization Hierarchy
The following diagram illustrates the relationship between the base Machine classes and target-specific implementations.

```mermaid
graph TD
    subgraph "Machine Hierarchy"
        TYPE_MACHINE["MachineClass / MachineState"]
        TYPE_X86_MACHINE["X86MachineClass / X86MachineState"]
        TYPE_PC_MACHINE["PCMachineClass / PCMachineState"]
        TYPE_VIRT_MACHINE["VirtMachineClass / VirtMachineState"]
        TYPE_S390_MACHINE["S390CcwMachineClass / S390CcwMachineState"]
    end

    TYPE_MACHINE --> TYPE_X86_MACHINE
    TYPE_X86_MACHINE --> TYPE_PC_MACHINE
    TYPE_MACHINE --> TYPE_VIRT_MACHINE
    TYPE_MACHINE --> TYPE_S390_MACHINE

    PC_INIT["pc_init1() / pc_q35_init()"]
    VIRT_INIT["machvirt_init()"]
    
    TYPE_PC_MACHINE -.-> PC_INIT
    TYPE_VIRT_MACHINE -.-> VIRT_INIT
```
Sources: `[include/hw/boards.h:24-172]()`, `[include/hw/i386/pc.h:24-131]()`, `[hw/arm/virt.c:1-130]()`, `[hw/s390x/s390-virtio-ccw.c:1-92]()`

---

## ACPI Table Generation

ACPI allows the guest to perform power management and device discovery. QEMU generates these tables dynamically at runtime to match the specific configuration (e.g., number of CPUs, PCI devices).

### Key Components
*   **AML Builder**: A set of functions (`aml_append`, `aml_device`, `aml_method`) used to construct the ACPI Machine Language (AML) byte stream [hw/acpi/aml-build.c:197-250]().
*   **`bios-linker-loader`**: A protocol between QEMU and the guest firmware (BIOS/UEFI). QEMU provides a "linker" script in a `fw_cfg` file that tells the firmware how to allocate memory, patch addresses, and calculate checksums for the ACPI tables [hw/acpi/bios-linker-loader.c:25-50]().

### Table Types
1.  **DSDT (Differentiated System Description Table)**: Contains the main body of AML code describing system devices [hw/i386/acpi-build.c:1500-1600]().
2.  **FADT (Fixed ACPI Description Table)**: Defines fixed hardware features like the power button and SMI command port [hw/i386/acpi-build.c:134-192]().
3.  **MADT (Multiple APIC Description Table)**: Enumerates all VCPUs and interrupt controllers (APIC/GIC) [hw/i386/acpi-build.c:310-350]().

### ACPI Build Process
The ACPI build is triggered by a `machine_done` notifier. The function `acpi_build` (x86) or `virt_acpi_build` (ARM) orchestrates the generation:

```mermaid
sequenceDiagram
    participant M as MachineState
    participant B as acpi_build()
    participant A as aml_build.c
    participant L as bios_linker_loader
    participant F as fw_cfg

    M->>B: machine_done notifier
    B->>A: build_fadt(), build_dsdt(), build_madt()
    A-->>B: AML Byte Arrays
    B->>L: bios_linker_loader_add_pointer()
    B->>L: bios_linker_loader_add_checksum()
    B->>F: Store tables in "etc/acpi/tables"
    B->>F: Store linker script in "etc/table-loader"
```
Sources: `[hw/i386/acpi-build.c:1-200]()`, `[hw/arm/virt-acpi-build.c:1-139]()`, `[hw/acpi/aml-build.c:1-210]()`, `[hw/acpi/bios-linker-loader.c:1-100]()`

---

## FDT Generation

For architectures like ARM and RISC-V, the Flattened Device Tree (FDT) is the primary method for passing hardware information to the kernel.

### ARM Virt FDT Setup
In `hw/arm/virt.c`, the FDT is constructed in `create_fdt()`. It populates nodes for:
*   **CPUs**: Using `create_fdt_cpus()` [hw/arm/virt.c:300]().
*   **GIC**: Using `create_gic()` [hw/arm/virt.c:400]().
*   **Memory**: Using `create_fdt_memory()` [hw/arm/virt.c:500]().
*   **VirtIO**: Using `create_virtio_devices()` [hw/arm/virt.c:600]().

The FDT is eventually loaded into the guest memory space at an address passed to the kernel in a register (e.g., `x0` on AArch64) [hw/arm/boot.c:450-500]().

Sources: `[hw/arm/virt.c:1-600]()`, `[sysemu/device_tree.h]()`

---

## Versioned Machine Compatibility

QEMU maintains backward compatibility for live migration by using versioned machine types (e.g., `pc-q35-9.1`, `pc-q35-9.0`).

### Compatibility Properties
When a bug is fixed or a feature is added that changes the guest-visible hardware (e.g., PCI BAR sizes, CPUID bits), the change is gated behind a property. Older machine versions set these properties to their "legacy" values.

*   **`hw_compat_X_Y`**: Global properties applied to all architectures for version X.Y [hw/core/machine.c:39-168]().
*   **`pc_compat_X_Y`**: Properties specific to x86 PC machines [hw/i386/pc.c:82-190]().
*   **`arm_virt_compat`**: Properties specific to ARM virt machines [hw/arm/virt.c:89-103]().

### Example Compatibility Table

| Machine Version | Property | Value | Context |
| :--- | :--- | :--- | :--- |
| `pc-9.1` | `x-smi-swsmi-timer` | `off` | ICH9-LPC [hw/i386/pc.c:83]() |
| `pc-8.2` | `granule` | `4k` | virtio-iommu-pci [hw/core/machine.c:56]() |
| `pc-5.2` | `smm-compat` | `on` | ICH9-LPC / PIIX4_PM [hw/core/machine.c:123-124]() |

Sources: `[hw/core/machine.c:39-200]()`, `[hw/i386/pc.c:82-250]()`, `[hw/arm/virt.c:89-130]()`

---

# Page: VirtIO Devices and Vhost

# VirtIO Devices and Vhost

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/interop/vhost-user-gpu.rst](docs/interop/vhost-user-gpu.rst)
- [docs/interop/vhost-user.rst](docs/interop/vhost-user.rst)
- [docs/interop/vhost-vdpa.rst](docs/interop/vhost-vdpa.rst)
- [docs/system/generic-loader.rst](docs/system/generic-loader.rst)
- [hw/arm/smmu-common.c](hw/arm/smmu-common.c)
- [hw/arm/smmu-internal.h](hw/arm/smmu-internal.h)
- [hw/arm/smmuv3-internal.h](hw/arm/smmuv3-internal.h)
- [hw/arm/smmuv3.c](hw/arm/smmuv3.c)
- [hw/arm/trace-events](hw/arm/trace-events)
- [hw/block/dataplane/meson.build](hw/block/dataplane/meson.build)
- [hw/block/vhost-user-blk.c](hw/block/vhost-user-blk.c)
- [hw/block/virtio-blk-common.c](hw/block/virtio-blk-common.c)
- [hw/block/virtio-blk.c](hw/block/virtio-blk.c)
- [hw/char/cmsdk-apb-uart.c](hw/char/cmsdk-apb-uart.c)
- [hw/char/ibex_uart.c](hw/char/ibex_uart.c)
- [hw/char/nrf51_uart.c](hw/char/nrf51_uart.c)
- [hw/char/terminal3270.c](hw/char/terminal3270.c)
- [hw/char/virtio-console.c](hw/char/virtio-console.c)
- [hw/char/virtio-serial-bus.c](hw/char/virtio-serial-bus.c)
- [hw/display/vga_regs.h](hw/display/vga_regs.h)
- [hw/net/vhost_net-stub.c](hw/net/vhost_net-stub.c)
- [hw/net/vhost_net.c](hw/net/vhost_net.c)
- [hw/net/virtio-net.c](hw/net/virtio-net.c)
- [hw/s390x/3270-ccw.c](hw/s390x/3270-ccw.c)
- [hw/s390x/css-bridge.c](hw/s390x/css-bridge.c)
- [hw/s390x/css.c](hw/s390x/css.c)
- [hw/s390x/ipl.c](hw/s390x/ipl.c)
- [hw/s390x/ipl.h](hw/s390x/ipl.h)
- [hw/s390x/s390-ccw.c](hw/s390x/s390-ccw.c)
- [hw/s390x/virtio-ccw.c](hw/s390x/virtio-ccw.c)
- [hw/s390x/virtio-ccw.h](hw/s390x/virtio-ccw.h)
- [hw/scsi/meson.build](hw/scsi/meson.build)
- [hw/scsi/vhost-scsi-common.c](hw/scsi/vhost-scsi-common.c)
- [hw/scsi/vhost-scsi.c](hw/scsi/vhost-scsi.c)
- [hw/scsi/vhost-user-scsi.c](hw/scsi/vhost-user-scsi.c)
- [hw/scsi/virtio-scsi-dataplane.c](hw/scsi/virtio-scsi-dataplane.c)
- [hw/scsi/virtio-scsi.c](hw/scsi/virtio-scsi.c)
- [hw/virtio/Kconfig](hw/virtio/Kconfig)
- [hw/virtio/meson.build](hw/virtio/meson.build)
- [hw/virtio/trace-events](hw/virtio/trace-events)
- [hw/virtio/vdpa-dev.c](hw/virtio/vdpa-dev.c)
- [hw/virtio/vhost-backend.c](hw/virtio/vhost-backend.c)
- [hw/virtio/vhost-shadow-virtqueue.c](hw/virtio/vhost-shadow-virtqueue.c)
- [hw/virtio/vhost-shadow-virtqueue.h](hw/virtio/vhost-shadow-virtqueue.h)
- [hw/virtio/vhost-user-base.c](hw/virtio/vhost-user-base.c)
- [hw/virtio/vhost-user-blk-pci.c](hw/virtio/vhost-user-blk-pci.c)
- [hw/virtio/vhost-user-device-pci.c](hw/virtio/vhost-user-device-pci.c)
- [hw/virtio/vhost-user-device.c](hw/virtio/vhost-user-device.c)
- [hw/virtio/vhost-user-fs-pci.c](hw/virtio/vhost-user-fs-pci.c)
- [hw/virtio/vhost-user-fs.c](hw/virtio/vhost-user-fs.c)
- [hw/virtio/vhost-user-gpio.c](hw/virtio/vhost-user-gpio.c)
- [hw/virtio/vhost-user-i2c.c](hw/virtio/vhost-user-i2c.c)
- [hw/virtio/vhost-user-rng.c](hw/virtio/vhost-user-rng.c)
- [hw/virtio/vhost-user-vsock-pci.c](hw/virtio/vhost-user-vsock-pci.c)
- [hw/virtio/vhost-user-vsock.c](hw/virtio/vhost-user-vsock.c)
- [hw/virtio/vhost-user.c](hw/virtio/vhost-user.c)
- [hw/virtio/vhost-vdpa.c](hw/virtio/vhost-vdpa.c)
- [hw/virtio/vhost-vsock-common.c](hw/virtio/vhost-vsock-common.c)
- [hw/virtio/vhost-vsock-pci.c](hw/virtio/vhost-vsock-pci.c)
- [hw/virtio/vhost-vsock.c](hw/virtio/vhost-vsock.c)
- [hw/virtio/vhost.c](hw/virtio/vhost.c)
- [hw/virtio/virtio-9p-pci.c](hw/virtio/virtio-9p-pci.c)
- [hw/virtio/virtio-balloon-pci.c](hw/virtio/virtio-balloon-pci.c)
- [hw/virtio/virtio-balloon.c](hw/virtio/virtio-balloon.c)
- [hw/virtio/virtio-blk-pci.c](hw/virtio/virtio-blk-pci.c)
- [hw/virtio/virtio-bus.c](hw/virtio/virtio-bus.c)
- [hw/virtio/virtio-iommu-pci.c](hw/virtio/virtio-iommu-pci.c)
- [hw/virtio/virtio-iommu.c](hw/virtio/virtio-iommu.c)
- [hw/virtio/virtio-mmio.c](hw/virtio/virtio-mmio.c)
- [hw/virtio/virtio-pci.c](hw/virtio/virtio-pci.c)
- [hw/virtio/virtio-qmp.c](hw/virtio/virtio-qmp.c)
- [hw/virtio/virtio-qmp.h](hw/virtio/virtio-qmp.h)
- [hw/virtio/virtio.c](hw/virtio/virtio.c)
- [include/hw/arm/smmu-common.h](include/hw/arm/smmu-common.h)
- [include/hw/arm/smmuv3.h](include/hw/arm/smmuv3.h)
- [include/hw/char/ibex_uart.h](include/hw/char/ibex_uart.h)
- [include/hw/s390x/3270-ccw.h](include/hw/s390x/3270-ccw.h)
- [include/hw/s390x/css-bridge.h](include/hw/s390x/css-bridge.h)
- [include/hw/s390x/css.h](include/hw/s390x/css.h)
- [include/hw/s390x/ipl/qipl.h](include/hw/s390x/ipl/qipl.h)
- [include/hw/s390x/s390-ccw.h](include/hw/s390x/s390-ccw.h)
- [include/hw/s390x/s390-virtio-ccw.h](include/hw/s390x/s390-virtio-ccw.h)
- [include/hw/s390x/vfio-ccw.h](include/hw/s390x/vfio-ccw.h)
- [include/hw/virtio/vdpa-dev.h](include/hw/virtio/vdpa-dev.h)
- [include/hw/virtio/vhost-backend.h](include/hw/virtio/vhost-backend.h)
- [include/hw/virtio/vhost-scsi-common.h](include/hw/virtio/vhost-scsi-common.h)
- [include/hw/virtio/vhost-scsi.h](include/hw/virtio/vhost-scsi.h)
- [include/hw/virtio/vhost-user-base.h](include/hw/virtio/vhost-user-base.h)
- [include/hw/virtio/vhost-user-blk.h](include/hw/virtio/vhost-user-blk.h)
- [include/hw/virtio/vhost-user-fs.h](include/hw/virtio/vhost-user-fs.h)
- [include/hw/virtio/vhost-user-gpio.h](include/hw/virtio/vhost-user-gpio.h)
- [include/hw/virtio/vhost-user-i2c.h](include/hw/virtio/vhost-user-i2c.h)
- [include/hw/virtio/vhost-user-rng.h](include/hw/virtio/vhost-user-rng.h)
- [include/hw/virtio/vhost-user-scsi.h](include/hw/virtio/vhost-user-scsi.h)
- [include/hw/virtio/vhost-user.h](include/hw/virtio/vhost-user.h)
- [include/hw/virtio/vhost-vdpa.h](include/hw/virtio/vhost-vdpa.h)
- [include/hw/virtio/vhost-vsock-common.h](include/hw/virtio/vhost-vsock-common.h)
- [include/hw/virtio/vhost-vsock.h](include/hw/virtio/vhost-vsock.h)
- [include/hw/virtio/vhost.h](include/hw/virtio/vhost.h)
- [include/hw/virtio/virtio-balloon.h](include/hw/virtio/virtio-balloon.h)
- [include/hw/virtio/virtio-blk-common.h](include/hw/virtio/virtio-blk-common.h)
- [include/hw/virtio/virtio-blk.h](include/hw/virtio/virtio-blk.h)
- [include/hw/virtio/virtio-bus.h](include/hw/virtio/virtio-bus.h)
- [include/hw/virtio/virtio-iommu.h](include/hw/virtio/virtio-iommu.h)
- [include/hw/virtio/virtio-mmio.h](include/hw/virtio/virtio-mmio.h)
- [include/hw/virtio/virtio-net.h](include/hw/virtio/virtio-net.h)
- [include/hw/virtio/virtio-scsi.h](include/hw/virtio/virtio-scsi.h)
- [include/hw/virtio/virtio-serial.h](include/hw/virtio/virtio-serial.h)
- [include/hw/virtio/virtio.h](include/hw/virtio/virtio.h)
- [include/net/vhost_net.h](include/net/vhost_net.h)
- [net/vhost-vdpa.c](net/vhost-vdpa.c)
- [target/s390x/diag.c](target/s390x/diag.c)
- [target/s390x/gdbstub.c](target/s390x/gdbstub.c)
- [target/s390x/ioinst.c](target/s390x/ioinst.c)
- [target/s390x/machine.c](target/s390x/machine.c)

</details>



This page documents the VirtIO device framework in QEMU, covering the core VirtQueue/VRing mechanics, specific device implementations (net, blk, scsi, etc.), transport layers (PCI, MMIO, CCW), and the vhost acceleration framework for kernel and userspace backends.

## VirtIO Core Architecture

The VirtIO framework provides a standardized interface for virtual devices. It is built around the `VirtIODevice` structure and the `VirtQueue` mechanism for asynchronous data transfer between the guest and host.

### VirtQueue and VRing Mechanics
The `VirtQueue` is the primary data structure for guest-host communication [hw/virtio/virtio.c:120-156](). It manages a `VRing`, which consists of three main parts:
1.  **Descriptor Table**: An array of `VRingDesc` structures containing guest physical addresses and lengths of data buffers [hw/virtio/virtio.c:62-68]().
2.  **Available Ring**: A ring where the guest places descriptors it wants the host to process [hw/virtio/virtio.c:77-82]().
3.  **Used Ring**: A ring where the host places descriptors it has finished processing [hw/virtio/virtio.c:90-95]().

### Data Flow: Guest to Host
1.  The guest populates descriptors and updates the `VRingAvail` index.
2.  The guest "kicks" the host (usually via a register write in the transport layer).
3.  QEMU calls `virtqueue_pop()` to retrieve a `VirtQueueElement` containing the buffer pointers [hw/virtio/virtio.c:1612-1620]().
4.  The device model processes the data.
5.  QEMU calls `virtqueue_push()` to return the element to the used ring [hw/virtio/virtio.c:1682-1688]().
6.  QEMU calls `virtio_notify()` to signal the guest that the request is complete [hw/virtio/virtio.c:2451-2460]().

**Diagram: VirtIO Request Lifecycle**
```mermaid
graph TD
    subgraph "Guest Space"
        G_DRV["VirtIO Driver"] -- "1. Fill Descriptors" --> V_DESC["Descriptor Table"]
        G_DRV -- "2. Update Avail Index" --> V_AVAIL["Available Ring"]
        G_DRV -- "3. Kick (PIO/MMIO)" --> V_TRANS["Transport (PCI/MMIO)"]
    end

    subgraph "QEMU Host Space"
        V_TRANS -- "4. Handle Kick" --> V_CORE["virtio_queue_notify()"]
        V_CORE -- "5. Pop Element" --> V_POP["virtqueue_pop()"]
        V_POP -- "6. Process" --> DEV_MOD["Device Model (virtio-net/blk)"]
        DEV_MOD -- "7. Push Result" --> V_PUSH["virtqueue_push()"]
        V_PUSH -- "8. Notify Guest" --> V_NOTIFY["virtio_notify()"]
    end

    V_NOTIFY -- "9. Inject IRQ" --> G_DRV
```
Sources: [hw/virtio/virtio.c:62-156](), [hw/virtio/virtio.c:1612-1688](), [hw/virtio/virtio.c:2451-2460]()

## Device Implementations

### Virtio-Net
The `VirtIONet` device implements a virtual network interface [hw/net/virtio-net.c:143-170]().
*   **Queues**: Typically uses a pair of RX and TX queues. Multi-queue support is handled via `max_queue_pairs` [hw/net/virtio-net.c:151]().
*   **Packet Handling**: RX packets are received via `virtio_net_receive()` and TX packets are sent via `virtio_net_flush_tx()` [hw/net/virtio-net.c:1894-1910]().
*   **Features**: Supports offloading like `VIRTIO_NET_F_CSUM`, `VIRTIO_NET_F_GSO`, and RSS [hw/net/virtio-net.c:83-91]().

### Virtio-Blk
The `VirtIOBlock` device provides virtualized block storage [hw/block/virtio-blk.c:29-38]().
*   **Requests**: Handled via `virtio_blk_handle_output()`, which pops requests of type `VirtIOBlockReq` [hw/block/virtio-blk.c:175-183]().
*   **Dataplane**: Supports an optimized I/O path using `IOThread` to bypass the Big QEMU Lock (BQL).

### Virtio-SCSI
`VirtIOSCSI` allows multiple SCSI LUNs behind a single VirtIO controller [hw/scsi/virtio-scsi.c:19-32]().
*   **Queues**: Uses a control queue, an event queue, and one or more request queues [hw/scsi/virtio-scsi.c:238-250]().

Sources: [hw/net/virtio-net.c:30-50](), [hw/block/virtio-blk.c:42-51](), [hw/scsi/virtio-scsi.c:34-67]()

## Transports

VirtIO devices are abstract and must be bound to a transport bus to be visible to the guest.

| Transport | Implementation Class | Description |
| :--- | :--- | :--- |
| **PCI** | `VirtIOPCIProxy` | Modern and Legacy PCI interface [hw/virtio/virtio-pci.c:58-70](). |
| **MMIO** | `VirtIOMMIOProxy` | Memory-mapped I/O, common in ARM/RISC-V/ESP32 systems [hw/virtio/virtio-mmio.c:1-10](). |
| **CCW** | `VirtioCcwDevice` | Channel Command Word transport for s390x [hw/s390x/virtio-ccw.c:43-55](). |

**Diagram: Transport to Device Mapping**
```mermaid
classDiagram
    class DeviceState {
        <<QOM>>
    }
    class VirtIODevice {
        +uint16_t device_id
        +VirtQueue *vq
    }
    class VirtIOPCIProxy {
        +PCIDevice pci_dev
        +VirtioBusState bus
    }
    class VirtIONet {
        +NetClientState nc
        +NICState *nic
    }

    DeviceState <|-- VirtIODevice
    DeviceState <|-- VirtIOPCIProxy
    VirtIODevice <|-- VirtIONet
    VirtIOPCIProxy "1" *-- "1" VirtioBusState : contains
    VirtioBusState "1" -- "1" VirtIODevice : holds_child
```
Sources: [hw/virtio/virtio.h:107-170](), [hw/virtio/virtio-pci.h:1-20](), [hw/net/virtio-net.h:1-30]()

## Vhost Acceleration

Vhost offloads the VirtIO data plane (VirtQueue processing) from the QEMU process to another entity to reduce context switching overhead.

### Vhost Kernel
The `vhost-net` or `vhost-blk` kernel modules handle the VRing directly in the host kernel.
*   **Mechanism**: QEMU uses `ioctl` to pass guest memory maps and file descriptors (eventfds) for kicks and interrupts to the `/dev/vhost-net` device [hw/virtio/vhost.c:1250-1270]().

### Vhost-User
Vhost-user is a protocol for offloading VirtIO to a userspace process (e.g., DPDK).
*   **Protocol**: Communicates over a UNIX domain socket using the `VhostUserMsg` structure [hw/virtio/vhost-user.c:229-232]().
*   **Messages**: Includes commands like `VHOST_USER_SET_MEM_TABLE` to share guest RAM and `VHOST_USER_SET_VRING_KICK` [hw/virtio/vhost-user.c:62-108]().

### Vhost-vDPA
Vhost-vDPA (vDPA: vhost Data Path Acceleration) allows a hardware NIC to implement the VirtIO data plane while the control plane remains in the kernel/QEMU [net/vhost-vdpa.c:34-51]().
*   **Shadow Virtqueues (SVQ)**: QEMU can interpose an SVQ to facilitate live migration of vDPA devices by tracking dirty memory [hw/virtio/vhost-vdpa.c:21-25]().

**Diagram: Vhost-User Interaction**
```mermaid
sequenceDiagram
    participant G as Guest Driver
    participant Q as QEMU (Vhost-User Master)
    participant B as Backend (e.g. DPDK)

    Q->>B: VHOST_USER_SET_OWNER
    Q->>B: VHOST_USER_SET_MEM_TABLE (Share RAM FDs)
    Q->>B: VHOST_USER_SET_VRING_ADDR (Desc/Avail/Used)
    Q->>B: VHOST_USER_SET_VRING_KICK (EventFD)
    G->>B: Write to Kick FD (Direct)
    B->>G: Write to Call FD (Interrupt)
```
Sources: [hw/virtio/vhost.c:56-88](), [hw/virtio/vhost-user.c:62-108](), [net/vhost-vdpa.c:189-215]()

## Key Implementation Files

| File | Purpose |
| :--- | :--- |
| `hw/virtio/virtio.c` | Core VirtQueue and VRing logic [hw/virtio/virtio.c:1](). |
| `hw/virtio/vhost.c` | Generic vhost backend support [hw/virtio/vhost.c:1](). |
| `hw/virtio/vhost-user.c` | Vhost-user protocol implementation [hw/virtio/vhost-user.c:1](). |
| `hw/virtio/virtio-pci.c` | PCI transport layer [hw/virtio/virtio-pci.c:1](). |
| `hw/net/virtio-net.c` | Network device model [hw/net/virtio-net.c:1](). |
| `hw/block/virtio-blk.c` | Block device model [hw/block/virtio-blk.c:1](). |

Sources: [hw/virtio/virtio.c:1-50](), [hw/virtio/vhost.c:1-30](), [hw/virtio/vhost-user.c:1-30](), [hw/virtio/virtio-pci.c:1-40]()

---

# Page: Storage Devices (IDE, SCSI, NVMe, SD)

# Storage Devices (IDE, SCSI, NVMe, SD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/system/devices/nvme.rst](docs/system/devices/nvme.rst)
- [hw/block/Kconfig](hw/block/Kconfig)
- [hw/block/block.c](hw/block/block.c)
- [hw/block/m25p80.c](hw/block/m25p80.c)
- [hw/block/m25p80_sfdp.c](hw/block/m25p80_sfdp.c)
- [hw/block/m25p80_sfdp.h](hw/block/m25p80_sfdp.h)
- [hw/block/meson.build](hw/block/meson.build)
- [hw/block/nand.c](hw/block/nand.c)
- [hw/block/pflash_cfi01.c](hw/block/pflash_cfi01.c)
- [hw/block/pflash_cfi02.c](hw/block/pflash_cfi02.c)
- [hw/block/swim.c](hw/block/swim.c)
- [hw/block/trace-events](hw/block/trace-events)
- [hw/char/omap_uart.c](hw/char/omap_uart.c)
- [hw/dma/omap_dma.c](hw/dma/omap_dma.c)
- [hw/gpio/omap_gpio.c](hw/gpio/omap_gpio.c)
- [hw/gpio/zaurus.c](hw/gpio/zaurus.c)
- [hw/i386/xen/meson.build](hw/i386/xen/meson.build)
- [hw/i386/xen/xen_platform.c](hw/i386/xen/xen_platform.c)
- [hw/i386/xen/xen_pvdevice.c](hw/i386/xen/xen_pvdevice.c)
- [hw/ide/ahci-allwinner.c](hw/ide/ahci-allwinner.c)
- [hw/ide/ahci.c](hw/ide/ahci.c)
- [hw/ide/atapi.c](hw/ide/atapi.c)
- [hw/ide/cmd646.c](hw/ide/cmd646.c)
- [hw/ide/core.c](hw/ide/core.c)
- [hw/ide/ich.c](hw/ide/ich.c)
- [hw/ide/ide-bus.c](hw/ide/ide-bus.c)
- [hw/ide/ide-dev.c](hw/ide/ide-dev.c)
- [hw/ide/ide-internal.h](hw/ide/ide-internal.h)
- [hw/ide/isa.c](hw/ide/isa.c)
- [hw/ide/macio.c](hw/ide/macio.c)
- [hw/ide/mmio.c](hw/ide/mmio.c)
- [hw/ide/pci.c](hw/ide/pci.c)
- [hw/ide/piix.c](hw/ide/piix.c)
- [hw/ide/sii3112.c](hw/ide/sii3112.c)
- [hw/ide/trace-events](hw/ide/trace-events)
- [hw/ide/via.c](hw/ide/via.c)
- [hw/misc/aspeed_xdma.c](hw/misc/aspeed_xdma.c)
- [hw/misc/macio/mac_dbdma.c](hw/misc/macio/mac_dbdma.c)
- [hw/misc/sbsa_ec.c](hw/misc/sbsa_ec.c)
- [hw/nvme/ctrl.c](hw/nvme/ctrl.c)
- [hw/nvme/dif.c](hw/nvme/dif.c)
- [hw/nvme/dif.h](hw/nvme/dif.h)
- [hw/nvme/meson.build](hw/nvme/meson.build)
- [hw/nvme/nguid.c](hw/nvme/nguid.c)
- [hw/nvme/ns.c](hw/nvme/ns.c)
- [hw/nvme/nvme.h](hw/nvme/nvme.h)
- [hw/nvme/subsys.c](hw/nvme/subsys.c)
- [hw/nvme/trace-events](hw/nvme/trace-events)
- [hw/scsi/esp-pci.c](hw/scsi/esp-pci.c)
- [hw/scsi/esp.c](hw/scsi/esp.c)
- [hw/scsi/lsi53c895a.c](hw/scsi/lsi53c895a.c)
- [hw/scsi/megasas.c](hw/scsi/megasas.c)
- [hw/scsi/mpi.h](hw/scsi/mpi.h)
- [hw/scsi/mptconfig.c](hw/scsi/mptconfig.c)
- [hw/scsi/mptendian.c](hw/scsi/mptendian.c)
- [hw/scsi/mptsas.c](hw/scsi/mptsas.c)
- [hw/scsi/mptsas.h](hw/scsi/mptsas.h)
- [hw/scsi/scsi-bus.c](hw/scsi/scsi-bus.c)
- [hw/scsi/scsi-disk.c](hw/scsi/scsi-disk.c)
- [hw/scsi/scsi-generic.c](hw/scsi/scsi-generic.c)
- [hw/scsi/spapr_vscsi.c](hw/scsi/spapr_vscsi.c)
- [hw/scsi/trace-events](hw/scsi/trace-events)
- [hw/scsi/vmw_pvscsi.c](hw/scsi/vmw_pvscsi.c)
- [hw/sd/Kconfig](hw/sd/Kconfig)
- [hw/sd/allwinner-sdhost.c](hw/sd/allwinner-sdhost.c)
- [hw/sd/aspeed_sdhci.c](hw/sd/aspeed_sdhci.c)
- [hw/sd/bcm2835_sdhost.c](hw/sd/bcm2835_sdhost.c)
- [hw/sd/cadence_sdhci.c](hw/sd/cadence_sdhci.c)
- [hw/sd/core.c](hw/sd/core.c)
- [hw/sd/dwc_sdmmc.c](hw/sd/dwc_sdmmc.c)
- [hw/sd/meson.build](hw/sd/meson.build)
- [hw/sd/npcm7xx_sdhci.c](hw/sd/npcm7xx_sdhci.c)
- [hw/sd/omap_mmc.c](hw/sd/omap_mmc.c)
- [hw/sd/pl181.c](hw/sd/pl181.c)
- [hw/sd/sd.c](hw/sd/sd.c)
- [hw/sd/sdhci-internal.h](hw/sd/sdhci-internal.h)
- [hw/sd/sdhci-pci.c](hw/sd/sdhci-pci.c)
- [hw/sd/sdhci.c](hw/sd/sdhci.c)
- [hw/sd/sdmmc-internal.h](hw/sd/sdmmc-internal.h)
- [hw/sd/ssi-sd.c](hw/sd/ssi-sd.c)
- [hw/sd/trace-events](hw/sd/trace-events)
- [hw/usb/dev-storage.c](hw/usb/dev-storage.c)
- [hw/usb/dev-uas.c](hw/usb/dev-uas.c)
- [include/block/nvme.h](include/block/nvme.h)
- [include/hw/arm/sharpsl.h](include/hw/arm/sharpsl.h)
- [include/hw/block/block.h](include/hw/block/block.h)
- [include/hw/block/flash.h](include/hw/block/flash.h)
- [include/hw/block/swim.h](include/hw/block/swim.h)
- [include/hw/ide/ahci.h](include/hw/ide/ahci.h)
- [include/hw/ide/ide-dev.h](include/hw/ide/ide-dev.h)
- [include/hw/ide/pci.h](include/hw/ide/pci.h)
- [include/hw/misc/aspeed_xdma.h](include/hw/misc/aspeed_xdma.h)
- [include/hw/ppc/mac_dbdma.h](include/hw/ppc/mac_dbdma.h)
- [include/hw/scsi/esp.h](include/hw/scsi/esp.h)
- [include/hw/scsi/scsi.h](include/hw/scsi/scsi.h)
- [include/hw/sd/allwinner-sdhost.h](include/hw/sd/allwinner-sdhost.h)
- [include/hw/sd/aspeed_sdhci.h](include/hw/sd/aspeed_sdhci.h)
- [include/hw/sd/cadence_sdhci.h](include/hw/sd/cadence_sdhci.h)
- [include/hw/sd/dwc_sdmmc.h](include/hw/sd/dwc_sdmmc.h)
- [include/hw/sd/sd.h](include/hw/sd/sd.h)
- [include/hw/sd/sdcard_legacy.h](include/hw/sd/sdcard_legacy.h)
- [include/hw/sd/sdhci.h](include/hw/sd/sdhci.h)
- [include/sysemu/blockdev.h](include/sysemu/blockdev.h)

</details>



This page documents the emulated storage controllers and flash memory devices supported in the Espressif QEMU fork. These models range from standard PC interfaces (IDE, NVMe) to embedded-specific storage like SD/MMC and SPI flash, the latter being critical for ESP32 firmware execution.

## IDE and AHCI Emulation

The IDE subsystem provides emulation for legacy Parallel ATA (PATA) and modern Serial ATA (SATA) via the AHCI controller.

### Core IDE Logic
The core IDE logic is implemented in `hw/ide/core.c`. It handles the ATA command set, drive identification, and data transfer state machines.
*   **Identification**: The `ide_identify` function populates the 512-byte buffer with drive geometry, serial numbers, and capabilities [hw/ide/core.c:128-195]().
*   **Port I/O**: Access to IDE registers is managed via `ide_portio_list`, which maps standard offsets to handler functions like `ide_ioport_read` and `ide_ioport_write` [hw/ide/core.c:84-89]().
*   **DMA Operations**: Supports various DMA commands defined in `IDE_DMA_CMD_lookup`, including `IDE_DMA_READ` and `IDE_DMA_WRITE` [hw/ide/core.c:67-72]().

### AHCI Controller
The Advanced Host Controller Interface (AHCI) is the standard PCI programming interface for SATA.
*   **Registers**: AHCI implements Host Control Registers (e.g., `GHC`, `IS`, `PI`) and Port-specific registers (e.g., `PxCLB`, `PxFB`, `PxIS`) [hw/ide/ahci.c:57-93]().
*   **Command Handling**: Commands are processed through `handle_cmd`, which parses the Command List Structure in guest memory [hw/ide/ahci.c:46]().
*   **Interrupts**: AHCI manages interrupts via `ahci_check_irq`, supporting both legacy pin-based interrupts and MSI [hw/ide/ahci.c:182-213]().

**Sources:** [hw/ide/core.c:1-195](), [hw/ide/ahci.c:1-213]().

---

## SCSI Subsystem

QEMU provides a robust SCSI bus implementation (`SCSIBus`) that decouples the storage device (disk/CD-ROM) from the Host Bus Adapter (HBA).

### SCSI Bus and Devices
*   **`SCSIBus`**: Managed in `hw/scsi/scsi-bus.c`, it handles device discovery via `scsi_device_find` [hw/scsi/scsi-bus.c:71-75]() and request allocation [hw/scsi/scsi-bus.c:204-213]().
*   **`scsi-disk`**: The primary device model for SCSI hard drives and CD-ROMs. It translates SCSI Command Descriptor Blocks (CDBs) into Block Layer I/O [hw/scsi/scsi-disk.c:65-127]().

### Host Bus Adapters (HBAs)
1.  **ESP (Enhanced SCSI Processor)**: Emulates the NCR53C9x series. It uses a state machine to track SCSI phases (DATA IN/OUT, COMMAND, STATUS) [hw/scsi/esp.c:82-93]().
2.  **MegaRAID SAS**: Emulates the LSI MegaRAID 8708EM2. It uses a frame-based message interface (`mfi_frame`) to communicate with the guest driver [hw/scsi/megasas.c:60-123]().

### SCSI Data Flow
| Entity | Role | Code Reference |
| :--- | :--- | :--- |
| `SCSIDevice` | Abstract SCSI device | [include/hw/scsi/scsi.h]() |
| `SCSIDiskReq` | Tracks an in-flight SCSI request | [hw/scsi/scsi-disk.c:82-93]() |
| `ESPState` | Internal state of the ESP controller | [hw/scsi/esp.c:46-125]() |

**Sources:** [hw/scsi/scsi-bus.c:1-228](), [hw/scsi/scsi-disk.c:1-127](), [hw/scsi/esp.c:1-125](), [hw/scsi/megasas.c:1-123]().

---

## NVMe Controller

The NVMe emulation supports the NVM Express specification (v1.4 and earlier). It is implemented as a PCI device (`TYPE_NVME`).

*   **BARs**: The controller exposes register sets via `NvmeBar`, including Capabilities (`CAP`), Version (`VS`), and Admin Queue attributes (`AQA`) [include/block/nvme.h:6-34]().
*   **Namespaces**: Supports multiple namespaces via `nvme-ns` devices, allowing shared or private storage volumes [hw/nvme/ctrl.c:153-162]().
*   **Queues**: Implements Submission and Completion queues in guest memory. The controller fetches commands from Submission Queues and posts completions to Completion Queues [hw/nvme/ctrl.c:1-100]().

**Sources:** [hw/nvme/ctrl.c:1-162](), [include/block/nvme.h:1-61]().

---

## SD and SDHCI Emulation

This subsystem is highly relevant to Espressif SoCs, which use SD/MMC for external storage.

### SD Card Model
The `SDState` struct represents the internal state of an SD or eMMC card [hw/sd/sd.c:120-186]().
*   **Registers**: Emulates OCR, SCR, CID, CSD, and RCA registers [hw/sd/sd.c:128-132]().
*   **State Machine**: Tracks card states such as `sd_idle_state`, `sd_transfer_state`, and `sd_receivingdata_state` [hw/sd/sd.c:88-104]().
*   **Protocols**: Supports standard SD and SPI-mode protocols (`sd_proto_spi`, `sd_proto_emmc`) [hw/sd/sd.c:190-201]().

### SD Host Controller (SDHCI)
The SDHCI model (`TYPE_SDHCI`) implements the standard SD Host Controller Specification.
*   **Capabilities**: The `sdhci_check_capareg` function validates controller features like 64-bit bus support and ADMA2 [hw/sd/sdhci.c:74-195]().
*   **Data Transfer**: Supports PIO, SDMA, and ADMA2 transfer modes [hw/sd/sdhci.c:139-185]().

**Sources:** [hw/sd/sd.c:1-230](), [hw/sd/sdhci.c:1-195]().

---

## Flash Memory (SPI Flash and PFlash)

Flash emulation is critical for the Espressif fork as it hosts the bootloader and application firmware.

### m25p80 (SPI Flash)
The `m25p80` device emulates a wide range of SPI NOR flash chips used on ESP32 development boards.
*   **Device Table**: `known_devices` contains parameters (JEDEC ID, sector size, capacity) for chips from Atmel, Winbond, Micron, etc. [hw/block/m25p80.c:179-205]().
*   **Commands**: Decodes SPI opcodes like `READ` (0x03), `PAGE_PROGRAM` (0x02), and `CHIP_ERASE` (0xC7) [hw/block/m25p80.c:81-93]().
*   **State Tracking**: Uses `m25p80_transfer` to handle the bit-serial nature of SPI data flow [hw/block/m25p80.c:90]().

### PFlash (Parallel Flash)
Emulates CFI-compliant parallel flash (CFI01 and CFI02).
*   **Operations**: Supports sector/chip erase and block programming [hw/block/trace-events:12-20]().
*   **Programming**: Tracks write cycles (`wcycle`) to distinguish between data writes and command sequences [hw/block/trace-events:21-22]().

### Data Flow: Guest to SPI Flash
The following diagram illustrates how an ESP32 SPI controller interacts with the `m25p80` model.

**Diagram: SPI Flash Interaction**
```mermaid
graph TD
    subgraph "Guest Space (ESP32)"
        A["Firmware (SPI Driver)"] -- "Write Opcode/Addr" --> B["ESP32 SPI Peripheral"]
    end

    subgraph "QEMU Device Model"
        B -- "ssi_transfer()" --> C["m25p80.c (Flash Model)"]
        C -- "m25p80_transfer()" --> D{"State Machine"}
        D -- "STATE_COLLECTING" --> E["Buffer Address/Data"]
        D -- "STATE_READING" --> F["m25p80_read_byte()"]
    end

    subgraph "Block Backend"
        F -- "blk_pread()" --> G["Flash Image (.bin)"]
        E -- "blk_pwrite()" --> G
    end
```
**Sources:** [hw/block/m25p80.c:1-205](), [hw/block/trace-events:80-93]().

---

## Code Entity Mapping

The following table and diagram bridge the gap between high-level storage concepts and the specific C structures and functions in the codebase.

| System Name | QOM Type / Class | Primary Implementation File |
| :--- | :--- | :--- |
| IDE Drive | `TYPE_IDE_DEVICE` | `hw/ide/core.c` |
| AHCI Controller | `TYPE_AHCI` | `hw/ide/ahci.c` |
| SCSI Disk | `TYPE_SCSI_DISK` | `hw/scsi/scsi-disk.c` |
| NVMe Controller | `TYPE_NVME` | `hw/nvme/ctrl.c` |
| SD Card | `TYPE_SD_CARD` | `hw/sd/sd.c` |
| SPI Flash | `TYPE_M25P80` | `hw/block/m25p80.c` |

**Diagram: Storage Class Hierarchy**
```mermaid
classDiagram
    class "DeviceState" {
        <<QOM>>
    }
    class "IDEDevice" {
        +IDEState s
        +ide_identify()
    }
    class "SCSIDevice" {
        +SCSIBus *bus
        +SCSISense sense
    }
    class "SDState" {
        +uint32_t ocr
        +uint8_t state
        +sd_proto_spi
    }
    class "FlashPartInfo" {
        +char *part_name
        +uint8_t id[6]
        +uint32_t sector_size
    }

    "DeviceState" <|-- "IDEDevice"
    "DeviceState" <|-- "SCSIDevice"
    "DeviceState" <|-- "SDState"
    "IDEDevice" .. "hw/ide/core.c"
    "SCSIDevice" .. "hw/scsi/scsi-disk.c"
    "SDState" .. "hw/sd/sd.c"
    "FlashPartInfo" .. "hw/block/m25p80.c"
```

**Sources:** [hw/ide/core.c:1-132](), [hw/scsi/scsi-disk.c:60-127](), [hw/sd/sd.c:120-186](), [hw/block/m25p80.c:55-80]().

---

# Page: Network Devices and Networking Stack

# Network Devices and Networking Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/interop/vhost-vdpa.rst](docs/interop/vhost-vdpa.rst)
- [docs/pcie_sriov.txt](docs/pcie_sriov.txt)
- [hw/arm/smmu-common.c](hw/arm/smmu-common.c)
- [hw/arm/smmu-internal.h](hw/arm/smmu-internal.h)
- [hw/arm/smmuv3-internal.h](hw/arm/smmuv3-internal.h)
- [hw/arm/smmuv3.c](hw/arm/smmuv3.c)
- [hw/arm/trace-events](hw/arm/trace-events)
- [hw/char/cmsdk-apb-uart.c](hw/char/cmsdk-apb-uart.c)
- [hw/char/ibex_uart.c](hw/char/ibex_uart.c)
- [hw/char/nrf51_uart.c](hw/char/nrf51_uart.c)
- [hw/display/vga_regs.h](hw/display/vga_regs.h)
- [hw/net/e1000.c](hw/net/e1000.c)
- [hw/net/e1000_common.h](hw/net/e1000_common.h)
- [hw/net/e1000_regs.h](hw/net/e1000_regs.h)
- [hw/net/e1000e.c](hw/net/e1000e.c)
- [hw/net/e1000e_core.c](hw/net/e1000e_core.c)
- [hw/net/e1000e_core.h](hw/net/e1000e_core.h)
- [hw/net/e1000x_common.c](hw/net/e1000x_common.c)
- [hw/net/e1000x_common.h](hw/net/e1000x_common.h)
- [hw/net/e1000x_regs.h](hw/net/e1000x_regs.h)
- [hw/net/igb.c](hw/net/igb.c)
- [hw/net/igb_common.h](hw/net/igb_common.h)
- [hw/net/igb_core.c](hw/net/igb_core.c)
- [hw/net/igb_core.h](hw/net/igb_core.h)
- [hw/net/igb_regs.h](hw/net/igb_regs.h)
- [hw/net/igbvf.c](hw/net/igbvf.c)
- [hw/net/net_rx_pkt.c](hw/net/net_rx_pkt.c)
- [hw/net/net_rx_pkt.h](hw/net/net_rx_pkt.h)
- [hw/net/net_tx_pkt.c](hw/net/net_tx_pkt.c)
- [hw/net/net_tx_pkt.h](hw/net/net_tx_pkt.h)
- [hw/net/trace-events](hw/net/trace-events)
- [hw/net/vmxnet3.c](hw/net/vmxnet3.c)
- [hw/virtio/trace-events](hw/virtio/trace-events)
- [hw/virtio/vdpa-dev.c](hw/virtio/vdpa-dev.c)
- [hw/virtio/vhost-shadow-virtqueue.c](hw/virtio/vhost-shadow-virtqueue.c)
- [hw/virtio/vhost-shadow-virtqueue.h](hw/virtio/vhost-shadow-virtqueue.h)
- [hw/virtio/vhost-vdpa.c](hw/virtio/vhost-vdpa.c)
- [hw/virtio/virtio-iommu-pci.c](hw/virtio/virtio-iommu-pci.c)
- [hw/virtio/virtio-iommu.c](hw/virtio/virtio-iommu.c)
- [include/hw/arm/smmu-common.h](include/hw/arm/smmu-common.h)
- [include/hw/arm/smmuv3.h](include/hw/arm/smmuv3.h)
- [include/hw/char/ibex_uart.h](include/hw/char/ibex_uart.h)
- [include/hw/virtio/vhost-vdpa.h](include/hw/virtio/vhost-vdpa.h)
- [include/hw/virtio/virtio-iommu.h](include/hw/virtio/virtio-iommu.h)
- [include/net/checksum.h](include/net/checksum.h)
- [include/net/eth.h](include/net/eth.h)
- [include/net/net.h](include/net/net.h)
- [include/qemu/qdist.h](include/qemu/qdist.h)
- [net/checksum.c](net/checksum.c)
- [net/dump.c](net/dump.c)
- [net/eth.c](net/eth.c)
- [net/hub.c](net/hub.c)
- [net/hub.h](net/hub.h)
- [net/l2tpv3.c](net/l2tpv3.c)
- [net/net.c](net/net.c)
- [net/netmap.c](net/netmap.c)
- [net/slirp.c](net/slirp.c)
- [net/socket.c](net/socket.c)
- [net/tap-win32.c](net/tap-win32.c)
- [net/tap.c](net/tap.c)
- [net/vde.c](net/vde.c)
- [net/vhost-user.c](net/vhost-user.c)
- [net/vhost-vdpa.c](net/vhost-vdpa.c)
- [tests/test-qht-par.c](tests/test-qht-par.c)
- [util/qdist.c](util/qdist.c)

</details>



This page documents the QEMU networking architecture as implemented in the Espressif QEMU fork. It covers the core networking layer, emulated Network Interface Cards (NICs), host backends (SLIRP, TAP), and advanced features like vhost-vDPA and CAN/TWAI bus emulation.

## Networking Layer Architecture

The QEMU networking stack is divided into two main parts: **Net Clients** (the guest-facing NIC) and **Net Backends** (the host-facing connectivity). These are linked via `NetClientState` objects.

### Core Data Structures
- `NetClientState`: Represents an endpoint in the networking graph [include/net/net.h:97-116]().
- `NetClientInfo`: A function table defining the behavior of a net client (receive, cleanup, poll, etc.) [include/net/net.h:71-95]().
- `NICState`: Maintains the state of an emulated NIC, including a pointer to `NICConf` [include/net/net.h:120-126]().
- `NICConf`: Configuration for a NIC, such as MAC address and peer backend [include/net/net.h:32-36]().

### Packet Flow
Packets are transmitted between clients using the `qemu_send_packet` family of functions.

1. **Transmission**: A NIC model calls `qemu_send_packet()` [net/net.h:173]().
2. **Queueing**: The packet enters the `incoming_queue` of the peer [net/net.h:102]().
3. **Delivery**: The networking core calls the `receive` or `receive_iov` callback defined in the peer's `NetClientInfo` [net/net.h:74-75]().

### Code Entity Map: Networking Core
The following diagram maps the logical networking components to their C structures and primary files.

```mermaid
graph TD
    subgraph "Guest Space (NIC)"
        E1000["E1000State (hw/net/e1000.c)"]
        VNET["VirtIONet (hw/virtio/virtio-net.c)"]
    end

    subgraph "Networking Core (net/net.c)"
        NC_GUEST["NetClientState (Guest Side)"]
        NC_HOST["NetClientState (Host Side)"]
        N_QUEUE["NetQueue (net/queue.c)"]
    end

    subgraph "Host Space (Backends)"
        SLIRP["SlirpState (net/slirp.c)"]
        TAP["TAPState (net/tap.c)"]
    end

    E1000 -->|nic->ncs| NC_GUEST
    VNET -->|nic->ncs| NC_GUEST
    NC_GUEST <-->|peer| NC_HOST
    NC_HOST -->|opaque| SLIRP
    NC_HOST -->|opaque| TAP
    NC_GUEST -->|incoming_queue| N_QUEUE
    NC_HOST -->|incoming_queue| N_QUEUE
```
**Sources:** [net/net.c:67-82](), [include/net/net.h:97-126](), [hw/net/e1000.c:80-110](), [net/slirp.c:89-99]()

---

## Emulated Network Interfaces

### Intel e1000 and e1000e
The `e1000` driver emulates Intel 8254x Gigabit Ethernet controllers [hw/net/e1000.c:4-12]().
- **State Management**: `E1000State` tracks MAC/PHY registers and transmit/receive descriptors [hw/net/e1000.c:80-142]().
- **Interrupts**: Uses mitigation timers (`mit_timer`) to throttle interrupt frequency [hw/net/e1000.c:121-125]().
- **e1000e**: A more modern implementation targeting PCI Express, using `E1000ECore` for shared logic [hw/net/e1000e_core.c:48-51]().

### Virtio-Net
A paravirtualized NIC designed for high performance.
- **Vhost Offload**: Can offload packet processing to the host kernel (`vhost-net`) or a userspace process (`vhost-user`) [net/tap.c:48-62]().
- **RSS**: Supports Receive Side Scaling using eBPF programs for packet steering [include/net/net.h:68]().

---

## Network Backends

### User-Mode Networking (SLIRP)
The default backend (`-netdev user`). It implements a full TCP/IP stack in userspace using `libslirp`.
- **Implementation**: `net/slirp.c` manages the integration with the `Slirp` library [net/slirp.c:89-103]().
- **Data Path**: Guest packets are passed to `slirp_input()` [net/slirp.c:137](), and SLIRP sends packets back via `net_slirp_send_packet()` [net/slirp.c:116-131]().

### TAP Backend
Provides the highest performance by connecting the guest to a host TAP virtual ethernet device.
- **File Descriptor**: Manages a host FD (`TAPState->fd`) [net/tap.c:52]().
- **Async I/O**: Uses `qemu_set_fd_handler` to poll the TAP device for new packets [net/tap.c:75-79]().
- **Vnet Header**: Supports `virtio_net_hdr` for GSO/checksum offloading [net/tap.c:122-134]().

---

## vhost-vDPA
vDPA (vhost Data Path Acceleration) allows QEMU to interface with hardware that supports the VirtIO data plane directly.

- **State**: `VhostVDPAState` encapsulates the connection to the vDPA device [net/vhost-vdpa.c:34-51]().
- **DMA Mapping**: Uses `vhost_vdpa_dma_map` to synchronize guest memory regions with the vDPA hardware IOTLB [hw/virtio/vhost-vdpa.c:94-120]().
- **Shadow Virtqueue (SVQ)**: Provides a layer of indirection to intercept and translate VirtIO descriptors, enabling features like live migration for hardware devices [hw/virtio/vhost-vdpa.c:21]().

### vhost-vDPA Initialization Flow
```mermaid
sequenceDiagram
    participant U as User/CLI
    participant NC as net/net.c
    participant VDPA as net/vhost-vdpa.c
    participant VDEV as hw/virtio/vhost-vdpa.c

    U->>NC: -netdev vhost-vdpa,vhostdev=/dev/vhost-vdpa-0
    NC->>VDPA: net_init_vhost_vdpa()
    VDPA->>VDPA: vhost_vdpa_add()
    VDPA->>VDEV: vhost_vdpa_init()
    VDEV->>VDEV: vhost_vdpa_get_features()
    VDEV->>VDEV: vhost_vdpa_set_owner()
```
**Sources:** [net/vhost-vdpa.c:189-221](), [hw/virtio/vhost-vdpa.c:151-200](), [hw/virtio/trace-events:32-69]()

---

## CAN and TWAI Bus Emulation
Relevant to ESP32-S3 and ESP32-C3, the Two-Wire Automotive Interface (TWAI) is compatible with ISO11898-1 (CAN 2.0).

- **Bus Model**: QEMU provides a CAN bus abstraction where multiple controllers can be attached to a single `CanBusState`.
- **ESP Integration**: The ESP32 TWAI controller interfaces with this bus to send and receive CAN frames.
- **Data Flow**:
    1. The TWAI controller writes a frame to its hardware registers.
    2. The emulation logic calls `can_bus_client_send()` to broadcast the frame.
    3. All other `CanBusClientState` objects on the same bus receive the frame via their `receive` callback.

---

## IOMMU Integration
Networking devices, especially high-speed ones like `virtio-net` or `e1000e`, interact with the System MMU (SMMU) for DMA translations.

- **SMMUv3**: Implements the ARM SMMUv3 architecture [hw/arm/smmuv3.c:33]().
- **VirtIO-IOMMU**: A paravirtualized IOMMU device [hw/virtio/virtio-iommu.c:40]().
- **Mapping Process**:
    - The NIC requests a DMA access.
    - The memory subsystem triggers an IOMMU translation via `address_space_map` or `dma_memory_read` [hw/arm/smmuv3.c:113-114]().
    - The IOMMU device performs a page table walk (PTW) and returns the physical address [hw/arm/smmuv3.c:168-172]().

**Sources:**
- Networking Core: [net/net.c:1-182](), [include/net/net.h:1-189]()
- e1000/e1000e: [hw/net/e1000.c:80-142](), [hw/net/e1000e_core.c:1-240]()
- SLIRP/TAP: [net/slirp.c:89-176](), [net/tap.c:50-157]()
- vhost-vDPA: [net/vhost-vdpa.c:34-140](), [hw/virtio/vhost-vdpa.c:94-200]()
- IOMMU: [hw/arm/smmuv3.c:1-234](), [hw/virtio/virtio-iommu.c:48-151]()

---

# Page: Display, UI, and Audio

# Display, UI, and Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio/alsaaudio.c](audio/alsaaudio.c)
- [audio/audio.c](audio/audio.c)
- [audio/audio.h](audio/audio.h)
- [audio/audio_int.h](audio/audio_int.h)
- [audio/audio_template.h](audio/audio_template.h)
- [audio/coreaudio.m](audio/coreaudio.m)
- [audio/dsound_template.h](audio/dsound_template.h)
- [audio/dsoundaudio.c](audio/dsoundaudio.c)
- [audio/meson.build](audio/meson.build)
- [audio/noaudio.c](audio/noaudio.c)
- [audio/ossaudio.c](audio/ossaudio.c)
- [audio/paaudio.c](audio/paaudio.c)
- [audio/sdlaudio.c](audio/sdlaudio.c)
- [audio/spiceaudio.c](audio/spiceaudio.c)
- [audio/wavaudio.c](audio/wavaudio.c)
- [audio/wavcapture.c](audio/wavcapture.c)
- [chardev/baum.c](chardev/baum.c)
- [chardev/spice.c](chardev/spice.c)
- [chardev/testdev.c](chardev/testdev.c)
- [chardev/trace-events](chardev/trace-events)
- [hw/display/cirrus_vga.c](hw/display/cirrus_vga.c)
- [hw/display/cirrus_vga_internal.h](hw/display/cirrus_vga_internal.h)
- [hw/display/cirrus_vga_isa.c](hw/display/cirrus_vga_isa.c)
- [hw/display/cirrus_vga_rop.h](hw/display/cirrus_vga_rop.h)
- [hw/display/cirrus_vga_rop2.h](hw/display/cirrus_vga_rop2.h)
- [hw/display/macfb.c](hw/display/macfb.c)
- [hw/display/qxl-logger.c](hw/display/qxl-logger.c)
- [hw/display/qxl-render.c](hw/display/qxl-render.c)
- [hw/display/qxl.c](hw/display/qxl.c)
- [hw/display/qxl.h](hw/display/qxl.h)
- [hw/display/trace-events](hw/display/trace-events)
- [hw/display/vga-access.h](hw/display/vga-access.h)
- [hw/display/vga-helpers.h](hw/display/vga-helpers.h)
- [hw/display/vga-isa.c](hw/display/vga-isa.c)
- [hw/display/vga-mmio.c](hw/display/vga-mmio.c)
- [hw/display/vga-pci.c](hw/display/vga-pci.c)
- [hw/display/vga.c](hw/display/vga.c)
- [hw/display/vga_int.h](hw/display/vga_int.h)
- [hw/display/vhost-user-gpu-pci.c](hw/display/vhost-user-gpu-pci.c)
- [hw/display/vhost-user-gpu.c](hw/display/vhost-user-gpu.c)
- [hw/display/vhost-user-vga.c](hw/display/vhost-user-vga.c)
- [hw/display/virtio-gpu-base.c](hw/display/virtio-gpu-base.c)
- [hw/display/virtio-gpu-gl.c](hw/display/virtio-gpu-gl.c)
- [hw/display/virtio-gpu-pci-gl.c](hw/display/virtio-gpu-pci-gl.c)
- [hw/display/virtio-gpu-pci.c](hw/display/virtio-gpu-pci.c)
- [hw/display/virtio-gpu-udmabuf.c](hw/display/virtio-gpu-udmabuf.c)
- [hw/display/virtio-gpu-virgl.c](hw/display/virtio-gpu-virgl.c)
- [hw/display/virtio-gpu.c](hw/display/virtio-gpu.c)
- [hw/display/virtio-vga-gl.c](hw/display/virtio-vga-gl.c)
- [hw/display/virtio-vga.c](hw/display/virtio-vga.c)
- [hw/display/vmware_vga.c](hw/display/vmware_vga.c)
- [include/chardev/spice.h](include/chardev/spice.h)
- [include/hw/display/macfb.h](include/hw/display/macfb.h)
- [include/hw/display/vga.h](include/hw/display/vga.h)
- [include/hw/virtio/virtio-gpu-bswap.h](include/hw/virtio/virtio-gpu-bswap.h)
- [include/hw/virtio/virtio-gpu.h](include/hw/virtio/virtio-gpu.h)
- [include/ui/console.h](include/ui/console.h)
- [include/ui/egl-context.h](include/ui/egl-context.h)
- [include/ui/egl-helpers.h](include/ui/egl-helpers.h)
- [include/ui/gtk.h](include/ui/gtk.h)
- [include/ui/kbd-state.h](include/ui/kbd-state.h)
- [include/ui/pixman-minimal.h](include/ui/pixman-minimal.h)
- [include/ui/qemu-pixman.h](include/ui/qemu-pixman.h)
- [include/ui/qemu-spice-module.h](include/ui/qemu-spice-module.h)
- [include/ui/qemu-spice.h](include/ui/qemu-spice.h)
- [include/ui/sdl2.h](include/ui/sdl2.h)
- [include/ui/spice-display.h](include/ui/spice-display.h)
- [include/ui/surface.h](include/ui/surface.h)
- [qapi/audio.json](qapi/audio.json)
- [ui/cocoa.m](ui/cocoa.m)
- [ui/console.c](ui/console.c)
- [ui/curses.c](ui/curses.c)
- [ui/cursor.c](ui/cursor.c)
- [ui/egl-context.c](ui/egl-context.c)
- [ui/egl-headless.c](ui/egl-headless.c)
- [ui/egl-helpers.c](ui/egl-helpers.c)
- [ui/gtk-egl.c](ui/gtk-egl.c)
- [ui/gtk-gl-area.c](ui/gtk-gl-area.c)
- [ui/gtk.c](ui/gtk.c)
- [ui/kbd-state.c](ui/kbd-state.c)
- [ui/keymaps.c](ui/keymaps.c)
- [ui/keymaps.h](ui/keymaps.h)
- [ui/qemu-pixman.c](ui/qemu-pixman.c)
- [ui/sdl2-2d.c](ui/sdl2-2d.c)
- [ui/sdl2-gl.c](ui/sdl2-gl.c)
- [ui/sdl2-input.c](ui/sdl2-input.c)
- [ui/sdl2.c](ui/sdl2.c)
- [ui/spice-core.c](ui/spice-core.c)
- [ui/spice-display.c](ui/spice-display.c)
- [ui/spice-module.c](ui/spice-module.c)
- [ui/vnc-auth-sasl.c](ui/vnc-auth-sasl.c)
- [ui/vnc-auth-sasl.h](ui/vnc-auth-sasl.h)
- [ui/vnc-auth-vencrypt.c](ui/vnc-auth-vencrypt.c)
- [ui/vnc-enc-hextile.c](ui/vnc-enc-hextile.c)
- [ui/vnc-enc-tight.c](ui/vnc-enc-tight.c)
- [ui/vnc-enc-zlib.c](ui/vnc-enc-zlib.c)
- [ui/vnc-enc-zrle.c](ui/vnc-enc-zrle.c)
- [ui/vnc-jobs.c](ui/vnc-jobs.c)
- [ui/vnc-jobs.h](ui/vnc-jobs.h)
- [ui/vnc-ws.c](ui/vnc-ws.c)
- [ui/vnc-ws.h](ui/vnc-ws.h)
- [ui/vnc.c](ui/vnc.c)
- [ui/vnc.h](ui/vnc.h)

</details>



The Display, UI, and Audio subsystems in QEMU provide the interface between the emulated guest hardware and the host environment. This includes the emulation of graphics controllers (VGA, VirtIO-GPU, ESP RGB), the management of user interface frontends (GTK, SDL, VNC), and the abstraction of audio backends (PulseAudio, ALSA).

## Display Subsystem Architecture

The display architecture is divided into three layers:
1.  **Hardware Emulation**: Emulated devices like `VGACommonState` or `VirtIOGPU` that manage VRAM and registers.
2.  **Console Layer**: An abstraction layer (`QemuConsole`) that provides a common interface for hardware devices to push updates.
3.  **UI Frontends**: Display Change Listeners (`DisplayChangeListener`) that render the guest framebuffer to the host screen or network.

### Data Flow: Guest to Host Display
```mermaid
graph TD
    subgraph "Guest Space"
        GDRV["Guest Graphics Driver"]
    end

    subgraph "Hardware Emulation (Device Model)"
        VGA["VGA / VirtIO-GPU / ESP_RGB"]
        VRAM["VRAM / Guest RAM"]
    end

    subgraph "Console Abstraction (ui/console.c)"
        QC["QemuConsole"]
        DS["DisplaySurface (Pixman)"]
        DCL_MGR["DisplayChangeListener Management"]
    end

    subgraph "UI Frontends"
        GTK["ui/gtk.c"]
        SDL["ui/sdl2.c"]
        VNC["ui/vnc.c"]
    end

    GDRV -- "I/O / DMA" --> VGA
    VGA -- "graphic_hw_update()" --> QC
    QC -- "dpy_gfx_update()" --> DCL_MGR
    DCL_MGR -- "Callback" --> GTK
    DCL_MGR -- "Callback" --> SDL
    DCL_MGR -- "Callback" --> VNC
```
**Sources:** `[ui/console.c:44-72]()`, `[include/ui/console.h:205-230]()`, `[hw/display/virtio-gpu.c:78-114]()`.

## Console and Surface Abstraction

The core of the display system is the `QemuConsole` object. It acts as the bridge between the hardware and the UI.

*   **`DisplaySurface`**: Represents the actual pixel buffer. QEMU uses the **Pixman** library for pixel manipulation and format conversion `[ui/console.c:239-245]()`.
*   **`GraphicHwOps`**: A structure of function pointers provided by the hardware device (e.g., `gfx_update`, `invalidate`) so the console can request the hardware to refresh its state `[include/ui/console.h:425-440]()`.
*   **`DisplayChangeListener` (DCL)**: Frontends register a DCL to receive notifications when the guest screen changes. Key callbacks include `dpy_gfx_update` (partial area refresh) and `dpy_gfx_switch` (resolution/format change) `[include/ui/console.h:205-225]()`.

### Key Functions
| Function | Description | Location |
| :--- | :--- | :--- |
| `graphic_hw_update` | Triggers the device model to sync its internal VRAM to the `DisplaySurface`. | `[ui/console.c:136-149]()` |
| `dpy_gfx_update` | Notifies all registered UI frontends that a rectangular region needs redrawing. | `[ui/console.c:1632-1650]()` |
| `qemu_console_lookup_by_index` | Retrieves a console instance by its ID. | `[ui/console.c:2325-2335]()` |

**Sources:** `[ui/console.c:1-150]()`, `[include/ui/console.h:1-250]()`.

## Emulated Display Devices

### VirtIO-GPU
A modern, paravirtualized 2D/3D graphics device. It uses a command queue (`ctrl_vq`) to process requests from the guest driver.
*   **Resource Management**: The guest creates resources (`virtio_gpu_simple_resource`) which are backed by host memory or pixman images `[hw/display/virtio-gpu.c:116-158]()`.
*   **Cursor Support**: Dedicated cursor commands update the hardware cursor position and data independently of the main framebuffer `[hw/display/virtio-gpu.c:45-76]()`.

### VGA / PCI-VGA
Legacy VGA emulation supporting standard IBM VGA modes and Bochs VBE extensions.
*   **VRAM Handling**: Managed via `VGACommonState`. It handles bank switching and plane-based memory access `[hw/display/vga.c:140-184]()`.
*   **Retrace Emulation**: Provides precise timing for vertical/horizontal retrace signals to support legacy software `[hw/display/vga.c:191-240]()`.

**Sources:** `[hw/display/virtio-gpu.c:1-200]()`, `[hw/display/vga.c:1-100]()`, `[include/hw/virtio/virtio-gpu.h:1-100]()`.

## UI Frontends

### GTK Frontend
The default graphical frontend. It uses the GTK+ 3.x library to create a multi-tabbed window environment.
*   **Structure**: Uses `GtkDisplayState` to track the main window and `VirtualConsole` for each display output `[ui/gtk.c:144-180]()`.
*   **Input**: Intercepts keyboard/mouse events and translates them to QEMU's internal `InputEvent` format `[ui/gtk.c:57-60]()`.

### VNC (Virtual Network Computing)
Allows remote access to the guest display over the RFB protocol.
*   **Server Logic**: Managed in `ui/vnc.c`. It tracks "dirty" rectangles and sends updates to connected clients `[ui/vnc.c:28-60]()`.
*   **Authentication**: Supports multiple schemes including TLS, SASL, and simple passwords `[ui/vnc.c:188-225]()`.

### SDL2 Frontend
A cross-platform multimedia library frontend.
*   **Rendering**: Supports both 2D software rendering and OpenGL-accelerated hardware rendering via `SDL_GL_CreateContext` `[ui/sdl2.c:106-118]()`.

**Sources:** `[ui/gtk.c:1-260]()`, `[ui/vnc.c:1-250]()`, `[ui/sdl2.c:1-125]()`.

## Audio Subsystem

QEMU's audio subsystem abstracts host audio drivers through a common `AudioState` and `audio_driver` interface.

### Audio Data Flow
```mermaid
graph LR
    subgraph "Guest Device"
        AC97["AC97 / HDA / ESP_I2S"]
    end

    subgraph "Core Audio (audio/audio.c)"
        SW["SWVoiceOut / SWVoiceIn"]
        MIX["Mixing Engine"]
    end

    subgraph "Host Backend"
        PA["PulseAudio"]
        ALSA["ALSA"]
        CoreAudio["CoreAudio (macOS)"]
    end

    AC97 -- "PCM Data" --> SW
    SW -- "Resample/Mix" --> MIX
    MIX -- "Write" --> PA
    MIX -- "Write" --> ALSA
```

### Backend Implementation
*   **Drivers**: Backends register themselves using `audio_driver_register` `[audio/audio.c:76-79]()`.
*   **Mixing Engine**: Handles sample rate conversion and volume mixing for multiple guest audio streams `[audio/audio.c:109-118]()`.
*   **PulseAudio**: The `paaudio.c` backend communicates with the PulseAudio daemon via the asynchronous API.

**Sources:** `[audio/audio.c:1-100]()`, `[audio/audio_int.h:1-50]()`.

## Spice Integration

Spice provides an advanced remote desktop protocol with features like guest QXL driver support and audio streaming.
*   **QXL Device**: A dedicated graphics device (`hw/display/qxl.c`) that offloads drawing commands to the Spice server `[hw/display/qxl.c:146-164]()`.
*   **SimpleSpiceDisplay**: A simplified interface used by non-QXL devices to stream their framebuffers over the Spice protocol `[ui/spice-display.c:87-112]()`.

**Sources:** `[hw/display/qxl.c:1-150]()`, `[ui/spice-display.c:1-100]()`.

---

# Page: Block Layer and Storage Backends

# Block Layer and Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/coroutines.h](block/coroutines.h)
- [block/file-posix.c](block/file-posix.c)
- [block/file-win32.c](block/file-win32.c)
- [block/io.c](block/io.c)
- [block/mirror.c](block/mirror.c)
- [block/qapi.c](block/qapi.c)
- [block/raw-format.c](block/raw-format.c)
- [block/stream.c](block/stream.c)
- [block/vvfat.c](block/vvfat.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [hmp-commands.hx](hmp-commands.hx)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/qemu/job.h](include/qemu/job.h)
- [include/sysemu/block-backend-io.h](include/sysemu/block-backend-io.h)
- [include/sysemu/block-backend.h](include/sysemu/block-backend.h)
- [job.c](job.c)
- [qapi/block-core.json](qapi/block-core.json)
- [qapi/rocker.json](qapi/rocker.json)
- [qapi/trace.json](qapi/trace.json)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)

</details>



The QEMU block layer is a sophisticated subsystem responsible for managing disk images, providing hardware emulation with backend storage, and performing complex graph-based data manipulations. It abstracts the differences between physical storage (files, block devices) and logical formats (qcow2, vmdk).

## High-Level Architecture

The block layer is organized into three primary layers:
1.  **BlockBackend (BB):** The interface used by device emulators (e.g., a VirtIO-blk controller or ESP32 SPI Flash). It provides a stable handle even if the underlying storage nodes are swapped [block/block-backend.c:43-95]().
2.  **BlockDriverState (BDS):** The core "nodes" of the block graph. Each BDS represents a layer of storage, such as a protocol (file-posix) or a format (qcow2) [block.c:72-81]().
3.  **Block Drivers:** Modular implementations for specific protocols and formats [block.c:80-81]().

### Code Entity Map: Block Layer Overview

The following diagram illustrates how guest-facing devices connect to host-side storage through the block layer entities.

```mermaid
graph TD
    subgraph "Guest Space (Device Models)"
        Dev["Device (e.g., TYPE_VIRTIO_BLK)"]
    end

    subgraph "Block Layer (Code Entities)"
        BB["BlockBackend (blk)"]
        BDS_Format["BDS (Format: qcow2)"]
        BDS_Proto["BDS (Protocol: file)"]
    end

    subgraph "Host Space"
        File["/path/to/image.qcow2"]
    end

    Dev -->|Uses| BB
    BB -->|root| BDS_Format
    BDS_Format -->|backing| BDS_Backing["BDS (Backing File)"]
    BDS_Format -->|file| BDS_Proto
    BDS_Proto -->|Accesses| File

    style BB stroke-width:2px
    style BDS_Format stroke-width:2px
    style BDS_Proto stroke-width:2px
```
**Sources:** [block/block-backend.c:43-50](), [block.c:72-81](), [include/sysemu/block-backend.h:18-25]()

---

## Block Graph, I/O Pipeline, and Jobs

The block layer represents storage as a Directed Acyclic Graph (DAG) of `BlockDriverState` nodes. This flexibility allows for dynamic operations like inserting filters (e.g., for throttling or backup) without interrupting the guest.

*   **I/O Pipeline:** Requests are typically handled in `Coroutines` to allow non-blocking asynchronous I/O while maintaining a synchronous-looking code flow [block/io.c:45-50]().
*   **Drain & Quiesce:** Mechanisms to temporarily stop I/O to a specific node or subtree, essential for graph modifications [block/io.c:52-134]().
*   **Block Jobs:** Long-running background operations like `mirror`, `backup`, `commit`, and `stream` [blockjob.c:39-45]().

For details, see [Block Graph, I/O Pipeline, and Jobs](#5.1).

**Sources:** [block.c:95-100](), [block/io.c:1-50](), [blockjob.c:1-45]()

---

## Disk Image Formats

QEMU supports a wide variety of disk image formats through specialized drivers. These drivers translate guest block offsets into specific locations within a host file.

| Format | Driver Implementation | Key Features |
| :--- | :--- | :--- |
| **qcow2** | `block/qcow2.c` | Snapshots, compression, encryption, sparse allocation [qapi/block-core.json:66-109]() |
| **raw** | `block/raw-format.c` | Zero-overhead, direct mapping to host files [block/file-posix.c:1-20]() |
| **vmdk** | `block/vmdk.c` | VMware compatibility, multi-extent support [qapi/block-core.json:112-130]() |

The `qemu-img` tool serves as the primary interface for creating and converting these formats.

For details, see [Disk Image Formats (qcow2, vmdk, raw)](#5.2).

**Sources:** [qapi/block-core.json:66-268](), [block/file-posix.c:1-30]()

---

## Network Block Device (NBD) and Remote Storage

Beyond local files, the block layer can access storage over the network or via specialized protocols.

*   **NBD:** Allows exporting QEMU block devices over the network or connecting to remote NBD servers [block/nbd.c]().
*   **Protocol Drivers:** Drivers like `iscsi`, `rbd` (Ceph), and `gluster` allow QEMU to boot directly from Storage Area Networks (SAN) or distributed filesystems [qapi/block-core.json:159-168]().
*   **qemu-storage-daemon:** A standalone tool that provides the block layer functionality without full VM emulation, often used to export storage via NBD or vhost-user-blk.

For details, see [Network Block Device (NBD) and Remote Storage](#5.3).

**Sources:** [block.c:32-33](), [qapi/block-core.json:159-170]()

---

## Block Job Lifecycle and Management

Block jobs are managed via the `Job` abstraction. They transition through states such as `running`, `ready` (for mirroring), and `concluded`.

```mermaid
stateDiagram-v2
    [*] --> Created: block_job_create
    Created --> Running: job_start
    Running --> Paused: job_pause
    Paused --> Running: job_resume
    Running --> Ready: Mirror Sync Complete
    Ready --> Standby: job_pause
    Standby --> Ready: job_resume
    Ready --> Completed: job_complete / job_finalize
    Running --> Aborting: error / job_cancel
    Aborting --> Concluded
    Completed --> Concluded
    Concluded --> [*]: job_dismiss
```
**Sources:** [blockjob.c:47-85](), [include/qemu/job.h](), [block/mirror.c:41-97]()

### Core Block Job Types
*   **Mirror:** Synchronizes a source disk to a target, often used for live storage migration [block/mirror.c]().
*   **Backup:** Creates a point-in-time copy of a disk, often using `copy-before-write` filters [block/backup.c:32-52]().
*   **Stream/Commit:** Used to merge snapshots or flatten backing chains [block/stream.c](), [block/commit.c]().

**Sources:** [blockjob.c:39-45](), [block/backup.c:1-52](), [block/mirror.c:1-97]()

---

# Page: Block Graph, I/O Pipeline, and Jobs

# Block Graph, I/O Pipeline, and Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/blkdebug.c](block/blkdebug.c)
- [block/blklogwrites.c](block/blklogwrites.c)
- [block/blkreplay.c](block/blkreplay.c)
- [block/blkverify.c](block/blkverify.c)
- [block/block-backend.c](block/block-backend.c)
- [block/block-copy.c](block/block-copy.c)
- [block/commit.c](block/commit.c)
- [block/copy-before-write.c](block/copy-before-write.c)
- [block/copy-before-write.h](block/copy-before-write.h)
- [block/copy-on-read.c](block/copy-on-read.c)
- [block/coroutines.h](block/coroutines.h)
- [block/curl.c](block/curl.c)
- [block/file-posix.c](block/file-posix.c)
- [block/file-win32.c](block/file-win32.c)
- [block/filter-compress.c](block/filter-compress.c)
- [block/gluster.c](block/gluster.c)
- [block/io.c](block/io.c)
- [block/io_uring.c](block/io_uring.c)
- [block/iscsi.c](block/iscsi.c)
- [block/linux-aio.c](block/linux-aio.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/preallocate.c](block/preallocate.c)
- [block/qapi.c](block/qapi.c)
- [block/quorum.c](block/quorum.c)
- [block/raw-format.c](block/raw-format.c)
- [block/rbd.c](block/rbd.c)
- [block/replication.c](block/replication.c)
- [block/snapshot-access.c](block/snapshot-access.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/throttle.c](block/throttle.c)
- [block/vvfat.c](block/vvfat.c)
- [block/win32-aio.c](block/win32-aio.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [hmp-commands.hx](hmp-commands.hx)
- [include/block/aio.h](include/block/aio.h)
- [include/block/block-copy.h](include/block/block-copy.h)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/block/raw-aio.h](include/block/raw-aio.h)
- [include/qemu-io.h](include/qemu-io.h)
- [include/qemu/job.h](include/qemu/job.h)
- [include/qemu/main-loop.h](include/qemu/main-loop.h)
- [include/sysemu/block-backend-io.h](include/sysemu/block-backend-io.h)
- [include/sysemu/block-backend.h](include/sysemu/block-backend.h)
- [include/sysemu/iothread.h](include/sysemu/iothread.h)
- [iothread.c](iothread.c)
- [job.c](job.c)
- [qapi/block-core.json](qapi/block-core.json)
- [qapi/rocker.json](qapi/rocker.json)
- [qapi/trace.json](qapi/trace.json)
- [qemu-io-cmds.c](qemu-io-cmds.c)
- [qemu-io.c](qemu-io.c)
- [stubs/iothread-lock.c](stubs/iothread-lock.c)
- [tests/unit/iothread.c](tests/unit/iothread.c)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)
- [util/aio-posix.c](util/aio-posix.c)
- [util/aio-posix.h](util/aio-posix.h)
- [util/aio-win32.c](util/aio-win32.c)
- [util/async.c](util/async.c)
- [util/fdmon-epoll.c](util/fdmon-epoll.c)
- [util/fdmon-io_uring.c](util/fdmon-io_uring.c)
- [util/fdmon-poll.c](util/fdmon-poll.c)
- [util/main-loop.c](util/main-loop.c)

</details>



This page provides a deep dive into the QEMU block layer architecture, covering how disk images are represented as a directed acyclic graph (DAG) of `BlockDriverState` nodes, how I/O requests flow through this graph via coroutines, and how long-running background operations (Block Jobs) are managed.

## 1. The Block Driver State (BDS) Graph

The core of the block layer is the `BlockDriverState` (BDS) structure. Instead of a simple file descriptor, QEMU represents storage as a graph where nodes provide different services (protocol, format, or filter).

### Key Entities
*   **BlockBackend (BB)**: [block/block-backend.c:43-95](). The interface between the guest device emulation (e.g., `virtio-blk`) and the block layer. It holds the root of a BDS tree.
*   **BlockDriverState (BDS)**: [block.c:72-77](). A node in the graph representing a "disk". It can be a protocol (e.g., `file`, `iscsi`), a format (e.g., `qcow2`, `raw`), or a filter (e.g., `throttle`, `copy-before-write`).
*   **BdrvChild**: [block.c:95-97](). Represents an edge in the graph. A BDS can have multiple children (e.g., `qcow2` has a `file` child for data and a `backing` child for the template).

### Graph Manipulation
The graph is dynamic and can be modified at runtime using several key primitives:
*   `bdrv_open`: [block.c:83-90](). Creates a new BDS node.
*   `bdrv_append`: [block.c:28-29](). Inserts a new node (usually a filter) on top of an existing one.
*   `bdrv_replace_node`: [block.c:95-97](). Swaps one node for another in the graph, used during block job completion.

### BDS Graph Structure Diagram
The following diagram illustrates the relationship between the guest device and the backend storage graph.

```mermaid
graph TD
    subgraph "Guest Space"
        Dev["Device Model (e.g., TYPE_VIRTIO_BLK)"]
    end

    subgraph "Block Layer Core"
        BB["BlockBackend (blk)"]
        BDS_Format["BDS: qcow2 (Format)"]
        BDS_Proto["BDS: file (Protocol)"]
        BDS_Backing["BDS: raw (Backing)"]
    end

    Dev -->|Refers| BB
    BB -->|root| BDS_Format
    BDS_Format -->|file child| BDS_Proto
    BDS_Format -->|backing child| BDS_Backing
```
Sources: [block/block-backend.c:43-95](), [block.c:72-82](), [include/block/block_int-common.h:1-100]()

---

## 2. I/O Pipeline and Execution Model

QEMU uses a coroutine-based I/O pipeline to achieve high concurrency without the complexity of manual state machines.

### Coroutines and AioContext
Every I/O request is executed within a `Coroutine`. If an operation would block (e.g., waiting for disk I/O), the coroutine yields control back to the `AioContext` event loop.
*   **Main Loop**: Most graph changes occur here under the Big QEMU Lock (BQL).
*   **IOThreads**: Block devices can be assigned to specific `AioContext` instances running in dedicated threads to scale I/O performance [iothread.c:1-50]().

### Request Flow
1.  **Entry**: `blk_aio_preadv` or `blk_co_preadv` [block/block-backend.c:1150-1200]().
2.  **Permissions**: The system checks `perm` and `shared_perm` [block/block-backend.c:70-72]().
3.  **Recursion**: The request is passed down the graph via `bdrv_co_preadv` [block/io.c:1000-1050]().
4.  **Leaf**: The protocol driver (e.g., `file-posix.c`) submits the actual I/O to the OS [block/file-posix.c:190-210]().

### Permission System
To prevent data corruption, QEMU implements a mandatory access control system on BDS nodes:
*   **Permissions**: `WRITE`, `RESIZE`, `CONSISTENT_READ`.
*   **Shared Permissions**: Defines what other users are allowed to do simultaneously.
*   **Conflict Detection**: `bdrv_check_permission` [block.c:2500-2550]() ensures that if one node requires exclusive write access, no other node can open the same file with write permissions.

### I/O Request Pipeline Diagram

```mermaid
sequenceDiagram
    participant G as Guest Device
    participant BB as BlockBackend
    participant F as Format Driver (qcow2)
    participant P as Protocol Driver (file-posix)
    participant OS as Host OS

    G->>BB: blk_aio_preadv()
    BB->>BB: Coroutine Created
    BB->>F: bdrv_co_preadv(bs->root)
    F->>F: L2 Table Lookup (Offset Mapping)
    F->>P: bdrv_co_preadv(bs->file)
    P->>OS: laio_submit / pwritev()
    OS-->>P: I/O Complete
    P-->>F: Return to Coroutine
    F-->>BB: Return to Coroutine
    BB-->>G: Signal Completion (Interrupt/Callback)
```
Sources: [block/block-backend.c:1100-1250](), [block/io.c:1400-1500](), [block/file-posix.c:2000-2100]()

---

## 3. Block Jobs

Block jobs are long-running operations that manipulate the block graph or move data between nodes. They run as background coroutines.

### Standard Job Types
| Job Type | Implementation | Purpose |
| :--- | :--- | :--- |
| **Mirror** | [block/mirror.c:41-97]() | Efficiently copy a disk to a destination, switching to the destination upon completion. |
| **Backup** | [block/backup.c:30-60]() | Point-in-time snapshot of a disk, often using `copy-before-write` filters. |
| **Commit** | [block/commit.c:1-100]() | Merge data from a top layer back into its backing file. |
| **Stream** | [block/stream.c:1-50]() | Pull data from a backing file into the top layer to break the backing chain. |

### Lifecycle and Quiescence
Jobs must handle graph changes and pauses gracefully:
*   **Drain/Quiesce**: Before the graph is modified, `bdrv_drained_begin` [block/io.c:51-64]() is called. This forces all in-flight I/O to complete and pauses block job coroutines via `child_job_drained_begin` [blockjob.c:93-97]().
*   **Completion**: Jobs transition through states: `READY` -> `STANDBY` -> `COMPLETED` [qapi/block-core.json:10-15]().

### Mirror Job Internal State
The `MirrorBlockJob` structure manages the synchronization state between source and target.

```mermaid
classDiagram
    class MirrorBlockJob {
        +BlockBackend target
        +BlockDriverState mirror_top_bs
        +BdrvDirtyBitmap dirty_bitmap
        +MirrorCopyMode copy_mode
        +int64_t granularity
        +bool actively_synced
    }
    class BlockJob {
        +Job job
        +BlockBackend blk
        +GSList nodes
    }
    MirrorBlockJob --|> BlockJob
```
Sources: [block/mirror.c:41-97](), [blockjob.c:47-57](), [include/block/blockjob_int.h:25-50]()

---

## 4. Implementation Details: Quiescing the Pipeline

When a management command (like a snapshot) requires a consistent view of the disk, the "Drain" mechanism is used to pause the I/O pipeline.

1.  **bdrv_drained_begin(bs)**: [block/io.c:51-64]().
2.  **In-flight check**: It polls the `AioContext` until `bs->in_flight` is zero.
3.  **Parent Notification**: It calls `bdrv_parent_drained_begin` [block/io.c:51-64](), which propagates the pause up to the `BlockBackend` and any attached `BlockJobs`.
4.  **Job Pause**: `child_job_drained_begin` calls `job_pause` [blockjob.c:93-97](), ensuring the background worker stops submitting new requests.

### Data Flow for Draining

```mermaid
graph LR
    subgraph "Drain Trigger"
        CMD["QMP: blockdev-snapshot"]
    end
    
    subgraph "Propagation"
        BDS["BDS: bdrv_drained_begin"]
        P["Parent: bdrv_parent_drained_begin"]
        J["Job: child_job_drained_begin"]
    end

    CMD --> BDS
    BDS --> P
    P --> J
    J -->|job_pause| Worker["Job Coroutine"]
```
Sources: [block/io.c:51-91](), [blockjob.c:93-127](), [block/block-backend.c:132-134]()

---

# Page: Disk Image Formats (qcow2, vmdk, raw)

# Disk Image Formats (qcow2, vmdk, raw)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/crypto.c](block/crypto.c)
- [block/dirty-bitmap.c](block/dirty-bitmap.c)
- [block/parallels.c](block/parallels.c)
- [block/qcow.c](block/qcow.c)
- [block/qcow2-bitmap.c](block/qcow2-bitmap.c)
- [block/qcow2-cache.c](block/qcow2-cache.c)
- [block/qcow2-cluster.c](block/qcow2-cluster.c)
- [block/qcow2-refcount.c](block/qcow2-refcount.c)
- [block/qcow2-snapshot.c](block/qcow2-snapshot.c)
- [block/qcow2.c](block/qcow2.c)
- [block/qcow2.h](block/qcow2.h)
- [block/qed.c](block/qed.c)
- [block/vdi.c](block/vdi.c)
- [block/vhdx-endian.c](block/vhdx-endian.c)
- [block/vhdx-log.c](block/vhdx-log.c)
- [block/vhdx.c](block/vhdx.c)
- [block/vhdx.h](block/vhdx.h)
- [block/vmdk.c](block/vmdk.c)
- [block/vpc.c](block/vpc.c)
- [docs/qemu-option-trace.rst.inc](docs/qemu-option-trace.rst.inc)
- [docs/tools/qemu-img.rst](docs/tools/qemu-img.rst)
- [include/block/dirty-bitmap.h](include/block/dirty-bitmap.h)
- [include/qemu/hbitmap.h](include/qemu/hbitmap.h)
- [qemu-img-cmds.hx](qemu-img-cmds.hx)
- [qemu-img.c](qemu-img.c)
- [tests/qemu-iotests/080](tests/qemu-iotests/080)
- [tests/qemu-iotests/080.out](tests/qemu-iotests/080.out)
- [tests/qemu-iotests/122](tests/qemu-iotests/122)
- [tests/qemu-iotests/122.out](tests/qemu-iotests/122.out)
- [tests/qemu-iotests/146](tests/qemu-iotests/146)
- [tests/qemu-iotests/146.out](tests/qemu-iotests/146.out)
- [tests/qemu-iotests/154](tests/qemu-iotests/154)
- [tests/qemu-iotests/154.out](tests/qemu-iotests/154.out)
- [tests/qemu-iotests/179.out](tests/qemu-iotests/179.out)
- [tests/qemu-iotests/209](tests/qemu-iotests/209)
- [tests/qemu-iotests/209.out](tests/qemu-iotests/209.out)
- [tests/qemu-iotests/221](tests/qemu-iotests/221)
- [tests/qemu-iotests/221.out](tests/qemu-iotests/221.out)
- [tests/qemu-iotests/253](tests/qemu-iotests/253)
- [tests/qemu-iotests/253.out](tests/qemu-iotests/253.out)
- [tests/qemu-iotests/sample_images/d2v-zerofilled.vhd.bz2](tests/qemu-iotests/sample_images/d2v-zerofilled.vhd.bz2)
- [tests/qemu-iotests/sample_images/hyperv2012r2-dynamic.vhd.bz2](tests/qemu-iotests/sample_images/hyperv2012r2-dynamic.vhd.bz2)
- [tests/qemu-iotests/sample_images/virtualpc-dynamic.vhd.bz2](tests/qemu-iotests/sample_images/virtualpc-dynamic.vhd.bz2)
- [tests/qemu-iotests/tests/qemu-img-bitmaps](tests/qemu-iotests/tests/qemu-img-bitmaps)
- [tests/qemu-iotests/tests/qemu-img-bitmaps.out](tests/qemu-iotests/tests/qemu-img-bitmaps.out)
- [util/hbitmap.c](util/hbitmap.c)

</details>



This page documents the implementation of major disk image format drivers in QEMU. These drivers provide the abstraction layer between the guest's block I/O requests and the physical storage of data on the host filesystem.

## 1. qcow2 (QEMU Copy-On-Write v2)

The `qcow2` format is the primary native disk image format for QEMU. It supports dynamic cluster allocation, snapshots, reference counting for space management, and internal encryption.

### 1.1 Data Structures and Header
The format begins with a `QCowHeader` [block/qcow2.h:154-182](), identified by the magic `QCOW_MAGIC` [block/qcow2.h:37](). Extensions to the header (bitmaps, crypto, etc.) are handled via `QCowExtension` structures [block/qcow2.c:65-68]().

### 1.2 Cluster Allocation and Mapping
QCOW2 uses a two-level lookup table to map guest offsets to host offsets:
1.  **L1 Table**: An array of offsets to L2 tables.
2.  **L2 Table**: An array of offsets to the actual data clusters.

Key functions for managing these tables include:
*   `l2_load()`: Loads a slice of the L2 table into the cache [block/qcow2-cluster.c:210-213]().
*   `qcow2_grow_l1_table()`: Dynamically expands the L1 table when the image size increases [block/qcow2-cluster.c:86-88]().
*   `qcow2_alloc_clusters()`: Allocates new clusters in the host file [block/qcow2.h:926]().

### 1.3 Reference Counting
To manage snapshots and cluster deallocation, `qcow2` maintains reference counts for every cluster. 
*   **Refcount Table**: Points to refcount blocks.
*   **Refcount Block**: Contains the actual counters (1-bit to 64-bit depending on `refcount_order`) [block/qcow2-refcount.c:101-110]().
*   `update_refcount()`: Increments or decrements the count for a range of clusters [block/qcow2-refcount.c:39-41]().

### 1.4 Encryption
QCOW2 supports AES and LUKS encryption. The encryption header is stored as a cluster extension [block/qcow2.c:73]().
*   `qcow2_crypto_hdr_read_func()`: Reads the encryption metadata [block/qcow2.c:98-102]().
*   `qcow2_crypto_hdr_init_func()`: Allocates and initializes the encryption clusters [block/qcow2.c:122-125]().

**Sources:** [block/qcow2.c](), [block/qcow2.h](), [block/qcow2-cluster.c](), [block/qcow2-refcount.c]()

---

## 2. VMDK (Virtual Machine Disk)

The `vmdk` driver supports VMware's image format, including flat files, sparse (extents), and compressed variants.

### 2.1 Extents and Descriptors
A VMDK image can consist of multiple "extents" (files). The `BDRVVmdkState` [block/vmdk.c:166-178]() manages an array of `VmdkExtent` structures [block/vmdk.c:135-164]().
*   **Monolithic Flat**: A single raw-like file.
*   **Sparse**: Uses L1/L2 tables similar to qcow2 for dynamic allocation.

### 2.2 Header Probing
The driver detects VMDK images by checking for `VMDK3_MAGIC` ('COWD') or `VMDK4_MAGIC` ('KDMV') [block/vmdk.c:40-41](). It also parses text descriptors starting with `#` [block/vmdk.c:217-227]().

**Sources:** [block/vmdk.c]()

---

## 3. Other Formats (VPC, VDI, VHDX, QED)

QEMU provides broad compatibility with other virtualization platforms:

| Format | Driver File | Key Features |
| :--- | :--- | :--- |
| **VPC** | `block/vpc.c` | Connectix/Microsoft VHD. Uses a `VHDFooter` [block/vpc.c:64-98]() at the end of the file. |
| **VDI** | `block/vdi.c` | Oracle VirtualBox format. Uses a `VdiHeader` [block/vdi.c:150-175]() and a block map (`bmap`). |
| **VHDX** | `block/vhdx.c` | Hyper-V VHDX. Features a log for resiliency and GUID-based metadata [block/vhdx.c:55-107](). |
| **QED** | `block/qed.c` | QEMU Enhanced Disk. Designed for high performance with asynchronous I/O [block/qed.c:1-13](). |

**Sources:** [block/vpc.c](), [block/vdi.c](), [block/vhdx.c](), [block/qed.c]()

---

## 4. Image Manipulation: qemu-img

The `qemu-img` tool is the primary utility for creating and converting these formats.

### 4.1 Command Handling
The utility uses a command table `img_cmd_t` [block/qemu-img.c:61-64]() to dispatch functions like `img_create`, `img_convert`, and `img_info`.

### 4.2 Format Conversion Data Flow
The `convert` command reads from a source `BlockDriverState` and writes to a target. It supports compression via the `-c` flag (specific to qcow2) [block/qemu-img.c:173]().

### 4.3 Mapping Code to Logic
The following diagram illustrates how `qemu-img` interacts with the block layer to perform format-specific operations.

**Diagram: qemu-img to BlockDriver Interface**
```mermaid
graph TD
    "CLI_Entry[qemu-img.c]" --> "Command_Dispatch[img_cmd_t]"
    "Command_Dispatch" -- "create" --> "bdrv_create[block.c]"
    "Command_Dispatch" -- "convert" --> "bdrv_block_status[block_int.h]"
    
    subgraph "Format_Drivers"
        "bdrv_create" --> "qcow2_co_create[qcow2.c]"
        "bdrv_create" --> "vmdk_co_create[vmdk.c]"
        "bdrv_create" --> "raw_co_create[raw-format.c]"
    end

    subgraph "Internal_State"
        "qcow2_co_create" --> "BDRVQcow2State"
        "vmdk_co_create" --> "BDRVVmdkState"
    end
```
**Sources:** [qemu-img.c:61-184](), [block/qcow2.c](), [block/vmdk.c]()

---

## 5. Technical Implementation: qcow2 Cluster Access

The cluster access logic is the most performance-critical part of the block layer.

**Diagram: qcow2 Read Path (Logical to Physical)**
```mermaid
sequenceDiagram
    participant B as BlockBackend
    participant S as BDRVQcow2State
    participant C as L2_Cache
    participant F as File_System

    B->>S: qcow2_co_preadv(guest_offset)
    S->>S: offset_to_l1_index()
    S->>C: l2_load(l1_index)
    alt Cache Hit
        C-->>S: l2_slice
    else Cache Miss
        C->>F: bdrv_pread(l2_offset)
        F-->>C: l2_data
        C-->>S: l2_slice
    end
    S->>S: l2_entry = l2_slice[l2_index]
    S->>F: bdrv_co_preadv(l2_entry_offset + cluster_offset)
```

### Key Logic Symbols:
*   `L1E_OFFSET_MASK`: Mask to extract the L2 table offset from an L1 entry [block/qcow2-cluster.c:66]().
*   `QCOW_OFLAG_COPIED`: Bit 63 of an L2 entry indicating the cluster has a refcount of 1 and can be written to without COW [block/qcow2.h:75]().
*   `QCOW_OFLAG_COMPRESSED`: Bit 62 indicating the cluster is zlib-compressed [block/qcow2.h:77]().

**Sources:** [block/qcow2.h](), [block/qcow2-cluster.c](), [block/qcow2.c]()

---

# Page: Network Block Device (NBD) and Remote Storage

# Network Block Device (NBD) and Remote Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/blkio.c](block/blkio.c)
- [block/curl.c](block/curl.c)
- [block/export/export.c](block/export/export.c)
- [block/export/meson.build](block/export/meson.build)
- [block/export/vduse-blk.c](block/export/vduse-blk.c)
- [block/export/virtio-blk-handler.c](block/export/virtio-blk-handler.c)
- [block/export/virtio-blk-handler.h](block/export/virtio-blk-handler.h)
- [block/gluster.c](block/gluster.c)
- [block/io_uring.c](block/io_uring.c)
- [block/iscsi.c](block/iscsi.c)
- [block/linux-aio.c](block/linux-aio.c)
- [block/nbd.c](block/nbd.c)
- [block/nfs.c](block/nfs.c)
- [block/null.c](block/null.c)
- [block/nvme.c](block/nvme.c)
- [block/rbd.c](block/rbd.c)
- [block/ssh.c](block/ssh.c)
- [block/trace-events](block/trace-events)
- [block/win32-aio.c](block/win32-aio.c)
- [blockdev-nbd.c](blockdev-nbd.c)
- [docs/tools/qemu-storage-daemon.rst](docs/tools/qemu-storage-daemon.rst)
- [include/block/aio.h](include/block/aio.h)
- [include/block/export.h](include/block/export.h)
- [include/block/nbd.h](include/block/nbd.h)
- [include/block/raw-aio.h](include/block/raw-aio.h)
- [include/qemu/main-loop.h](include/qemu/main-loop.h)
- [include/sysemu/iothread.h](include/sysemu/iothread.h)
- [iothread.c](iothread.c)
- [nbd/client-connection.c](nbd/client-connection.c)
- [nbd/client.c](nbd/client.c)
- [nbd/common.c](nbd/common.c)
- [nbd/meson.build](nbd/meson.build)
- [nbd/nbd-internal.h](nbd/nbd-internal.h)
- [nbd/server.c](nbd/server.c)
- [nbd/trace-events](nbd/trace-events)
- [qapi/block-export.json](qapi/block-export.json)
- [qemu-nbd.c](qemu-nbd.c)
- [storage-daemon/qemu-storage-daemon.c](storage-daemon/qemu-storage-daemon.c)
- [stubs/blk-exp-close-all.c](stubs/blk-exp-close-all.c)
- [stubs/iothread-lock.c](stubs/iothread-lock.c)
- [subprojects/libvduse/include/atomic.h](subprojects/libvduse/include/atomic.h)
- [subprojects/libvduse/include/compiler.h](subprojects/libvduse/include/compiler.h)
- [subprojects/libvduse/libvduse.c](subprojects/libvduse/libvduse.c)
- [subprojects/libvduse/libvduse.h](subprojects/libvduse/libvduse.h)
- [subprojects/libvduse/meson.build](subprojects/libvduse/meson.build)
- [tests/unit/iothread.c](tests/unit/iothread.c)
- [util/aio-posix.c](util/aio-posix.c)
- [util/aio-posix.h](util/aio-posix.h)
- [util/aio-win32.c](util/aio-win32.c)
- [util/async.c](util/async.c)
- [util/block-helpers.c](util/block-helpers.c)
- [util/block-helpers.h](util/block-helpers.h)
- [util/fdmon-epoll.c](util/fdmon-epoll.c)
- [util/fdmon-io_uring.c](util/fdmon-io_uring.c)
- [util/fdmon-poll.c](util/fdmon-poll.c)
- [util/main-loop.c](util/main-loop.c)

</details>



This page documents QEMU's implementation of the Network Block Device (NBD) protocol and various remote storage drivers. These components allow QEMU to export block devices over the network or consume storage from remote servers using protocols like iSCSI, Ceph (RBD), NFS, SSH, and CURL.

## Network Block Device (NBD)

NBD is a protocol that allows a machine to use a block device that resides on a remote host. QEMU implements both an NBD server and an NBD client, enabling complex storage topologies.

### NBD Server Implementation
The NBD server is responsible for taking a QEMU block export and making it available over a socket. It is implemented primarily in `nbd/server.c`.

*   **`NBDExport`**: Represents a block device exported via NBD. It wraps a `BlockBackend` and maintains a list of connected clients [nbd/server.c:88-104]().
*   **`NBDClient`**: Manages the state of a single connection, including TLS credentials, negotiated meta-contexts, and the I/O channel [nbd/server.c:124-158]().
*   **Negotiation Phase**: The server handles option negotiation (e.g., `NBD_OPT_EXPORT_NAME`, `NBD_OPT_GO`) using `nbd_negotiate_send_rep` and related functions [nbd/server.c:218-221]().
*   **Transmission Phase**: Once negotiated, the server enters a loop receiving requests (`NBDRequest`) and dispatching them to the block layer [nbd/server.c:2654-2700]().

### NBD Client Implementation
The NBD client allows QEMU to use a remote NBD export as a `BlockDriverState`.

*   **`BDRVNBDState`**: The main opaque state for the `nbd` block driver, containing the I/O channel, connection parameters, and in-flight request tracking [block/nbd.c:68-109]().
*   **Connection Management**: Handled by `NBDClientConnection`, which manages asynchronous connection attempts and retries [block/nbd.c:117-118]().
*   **Request Flow**: Requests are sent via `nbd_client_co_pwritev` or `nbd_client_co_preadv`, which use coroutines to yield while waiting for server replies [block/nbd.c:1200-1250]().

### Data Flow: NBD Client-Server Interaction

The following diagram illustrates the interaction between a QEMU process acting as a client and another (or `qemu-nbd`) acting as a server.

**NBD Protocol Flow**
```mermaid
sequenceDiagram
    participant Client as BlockDriver(nbd)
    participant Socket as QIOChannel
    participant Server as NBDServer

    Note over Client, Server: Negotiation Phase
    Client->>Socket: nbd_receive_negotiate()
    Socket->>Server: NBD_OPT_STRUCTURED_REPLY
    Server-->>Socket: NBD_REP_ACK
    
    Note over Client, Server: Transmission Phase
    Client->>Socket: nbd_client_co_pwritev()
    Socket->>Server: NBD_CMD_WRITE (NBDRequest)
    Server->>Server: blk_pwrite() to Backend
    Server-->>Socket: NBD_STRUCTURED_REPLY_CHUNK
    Socket-->>Client: nbd_co_receive_reply()
```
Sources: [nbd/server.c:162-187](), [block/nbd.c:1200-1250](), [include/block/nbd.h:86-109]()

## Remote Storage Drivers

QEMU supports several other remote storage protocols via specialized block drivers.

### iSCSI (block/iscsi.c)
The iSCSI driver uses `libiscsi` to communicate with iSCSI targets.
*   **`IscsiLun`**: Tracks the state of the iSCSI Logical Unit, including block size, alignment, and whether it supports `WRITE_SAME` or `UNMAP` [block/iscsi.c:66-106]().
*   **AIO Path**: Uses `iscsi_aio_readv` and `iscsi_aio_writev` to dispatch asynchronous SCSI commands [block/iscsi.c:121-134]().

### Ceph/RBD (block/rbd.c)
The RADOS Block Device (RBD) driver interfaces with Ceph clusters.
*   **`BDRVRBDState`**: Stores the `rados_t` cluster handle and `rbd_image_t` image handle [block/rbd.c:93-102]().
*   **Snapshots**: Supports RBD snapshots via `qemu_rbd_snap_create` and `qemu_rbd_snap_list` [block/rbd.c:61-62]().

### CURL (block/curl.c)
Used for read-only access to images over HTTP/HTTPS/FTP.
*   **`CURLState`**: Manages a `CURL` easy handle and a transfer buffer [block/curl.c:92-104]().
*   **Multi Interface**: Uses `curl_multi_socket_action` to integrate libcurl's event loop with QEMU's `AioContext` [block/curl.c:107-110]().

### NVMe over VFIO (block/nvme.c)
A high-performance userspace NVMe driver that bypasses the host kernel's block layer using VFIO.
*   **`NVMeQueuePair`**: Manages the Submission Queue (SQ) and Completion Queue (CQ) directly in userspace [block/nvme.c:75-96]().
*   **Doorbell Registers**: Directly writes to NVMe doorbell registers mapped into QEMU's memory space [block/nvme.c:63-64]().

Sources: [block/iscsi.c:66-106](), [block/rbd.c:93-102](), [block/curl.c:106-125](), [block/nvme.c:98-142]()

## Storage Utilities

### qemu-nbd
A standalone utility to export any QEMU-supported block image over the NBD protocol.
*   **Main Loop**: Uses `qemu_init_main_loop` and `main_loop_wait` to handle network events and I/O [qemu-nbd.c:31]().
*   **Export Logic**: Uses `nbd_export_new` to create a server export for the specified file [qemu-nbd.c:1045-1060]().

### qemu-storage-daemon
A more powerful headless tool that provides a QMP interface to manage multiple block exports (NBD, VDUSE, Fuse) and block jobs without running a full VM.
*   **Headless Export**: Specifically designed for "storage-as-a-service" patterns where storage is detached from the compute node [storage-daemon/qemu-storage-daemon.c:1-50]().

## Implementation Architecture

The following diagram maps the logical components of remote storage to their specific C structures and files.

**Remote Storage Entity Mapping**
```mermaid
graph TD
    subgraph "NBD Subsystem"
        A["NBDExport (nbd/server.c)"] -->|exports| B["BlockBackend"]
        C["BDRVNBDState (block/nbd.c)"] -->|communicates with| A
    end

    subgraph "Remote Protocols"
        D["IscsiLun (block/iscsi.c)"] -->|libiscsi| E["iSCSI Target"]
        F["BDRVRBDState (block/rbd.c)"] -->|librados| G["Ceph Cluster"]
        H["BDRVNVMeState (block/nvme.c)"] -->|VFIO| I["Physical NVMe Device"]
    end

    subgraph "Common Infrastructure"
        J["AioContext (include/block/aio.h)"] -->|drives| C
        J -->|drives| D
        J -->|drives| F
        J -->|drives| H
    end
```
Sources: [nbd/server.c:88](), [block/nbd.c:68](), [block/iscsi.c:66](), [block/rbd.c:93](), [block/nvme.c:98](), [include/block/aio.h:126]()

### Key Functions and Call Sites

| Function | File | Description |
| :--- | :--- | :--- |
| `nbd_export_new` | `nbd/server.c` | Creates a new NBD export point [nbd/server.c:1700-1750](). |
| `nbd_client_new` | `nbd/server.c` | Handles a new incoming NBD client connection [nbd/server.c:2750-2800](). |
| `nbd_open` | `block/nbd.c` | Initializes the NBD client block driver [block/nbd.c:1800-1850](). |
| `iscsi_open` | `block/iscsi.c` | Connects to an iSCSI target and discovers LUNs [block/iscsi.c:1900-1950](). |
| `qemu_rbd_open` | `block/rbd.c` | Connects to a Ceph pool and opens an RBD image [block/rbd.c:700-750](). |

Sources: [nbd/server.c:1](), [block/nbd.c:1](), [block/iscsi.c:1](), [block/rbd.c:1]()

---

# Page: Migration and VM State

# Migration and VM State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/deprecated.rst](docs/about/deprecated.rst)
- [docs/about/removed-features.rst](docs/about/removed-features.rst)
- [hw/s390x/s390-stattrib.c](hw/s390x/s390-stattrib.c)
- [include/migration/client-options.h](include/migration/client-options.h)
- [include/migration/misc.h](include/migration/misc.h)
- [include/migration/qemu-file-types.h](include/migration/qemu-file-types.h)
- [include/migration/register.h](include/migration/register.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/sysemu/arch_init.h](include/sysemu/arch_init.h)
- [include/sysemu/sysemu.h](include/sysemu/sysemu.h)
- [migration/block-dirty-bitmap.c](migration/block-dirty-bitmap.c)
- [migration/migration-hmp-cmds.c](migration/migration-hmp-cmds.c)
- [migration/migration-stats.c](migration/migration-stats.c)
- [migration/migration-stats.h](migration/migration-stats.h)
- [migration/migration.c](migration/migration.c)
- [migration/migration.h](migration/migration.h)
- [migration/options.c](migration/options.c)
- [migration/options.h](migration/options.h)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/postcopy-ram.h](migration/postcopy-ram.h)
- [migration/qemu-file.c](migration/qemu-file.c)
- [migration/qemu-file.h](migration/qemu-file.h)
- [migration/ram.c](migration/ram.c)
- [migration/ram.h](migration/ram.h)
- [migration/rdma.c](migration/rdma.c)
- [migration/rdma.h](migration/rdma.h)
- [migration/savevm.c](migration/savevm.c)
- [migration/savevm.h](migration/savevm.h)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate.c](migration/vmstate.c)
- [migration/yank_functions.c](migration/yank_functions.c)
- [migration/yank_functions.h](migration/yank_functions.h)
- [qapi/migration.json](qapi/migration.json)
- [qemu-options.hx](qemu-options.hx)
- [system/dirtylimit.c](system/dirtylimit.c)
- [system/globals.c](system/globals.c)
- [system/vl.c](system/vl.c)

</details>



QEMU's migration framework allows the execution state of a virtual machine to be transferred from one instance (the source) to another (the destination), or saved to disk for later restoration. This process involves serializing the VM's RAM, device states, and configuration while maintaining guest execution continuity.

### Migration Lifecycle and State Management

The migration process is managed by the `MigrationState` object, which tracks the lifecycle of a migration operation from initialization to completion or failure. The state machine transitions through several phases defined in the `MigrationStatus` enumeration [qapi/migration.json:169-174]().

Key lifecycle stages include:
*   **Setup**: Initializing transport channels and bitmaps [migration/migration.c:233-240]().
*   **Active**: The iterative phase where RAM is transferred while the guest continues to run.
*   **Pre-switchover**: The point where the source VM is stopped to transfer the remaining non-iterative state [migration/migration.c:216-231]().
*   **Completed/Failed**: Finalization of the migration or cleanup after an error.

#### Migration State Transition
The following diagram maps the logical migration flow to the primary code entities responsible for the transition.

```mermaid
graph TD
    subgraph "Source (MigrationState)"
        A["MIG_STATE_SETUP"] -->|"migrate_fd_connect()"| B["MIG_STATE_ACTIVE"]
        B -->|"migration_thread()"| C["MIG_STATE_PRE_SWITCHOVER"]
        C -->|"migration_completion()"| D["MIG_STATE_COMPLETED"]
        B -->|"migrate_fd_cancel()"| E["MIG_STATE_CANCELLED"]
    end

    subgraph "Destination (MigrationIncomingState)"
        F["process_incoming_migration_co()"] --> G["qemu_loadvm_state()"]
        G --> H["loadvm_post_main()"]
    end

    B -.->|"QEMUFile Stream"| F
```
**Sources:** [migration/migration.c:99-100](), [migration/migration.h:91-177](), [qapi/migration.json:169-174]()

---

### VMState Serialization Framework

The `VMState` framework provides a declarative way to describe a device's state for serialization. Instead of writing manual save/load functions, developers define a `VMStateDescription` (VMSD) structure that lists the fields to be migrated.

*   **VMStateDescription**: Defines the versioning and fields of a device state [include/migration/vmstate.h:183-211]().
*   **VMStateField**: Individual entries within a VMSD, specifying the offset, size, and type of data [include/migration/vmstate.h:33-155]().
*   **Versioning**: Supports `minimum_version_id` to ensure backward compatibility during upgrades [include/migration/vmstate.h:188-190]().

#### Serialization Logic
```mermaid
classDiagram
    class VMStateDescription {
        +const char* name
        +int version_id
        +int minimum_version_id
        +VMStateField* fields
        +VMStateSubsection* subsections
        +int (*pre_save)(void *opaque)
        +int (*post_load)(void *opaque, int version_id)
    }
    class VMStateField {
        +const char* name
        +size_t offset
        +size_t size
        +VMStateInfo* info
        +int version_id
    }
    class VMStateInfo {
        +const char* name
        +int (*get)(QEMUFile *f, ...)
        +int (*put)(QEMUFile *f, ...)
    }
    VMStateDescription "1" *-- "many" VMStateField
    VMStateField "1" o-- "1" VMStateInfo
```
**Sources:** [include/migration/vmstate.h:42-49](), [include/migration/vmstate.h:183-211](), [migration/savevm.c:203-240]()

---

### Transport Channels and Protocols

QEMU abstracts the underlying transport (TCP, Unix Sockets, RDMA, or Files) using the `QIOChannel` and `QEMUFile` abstractions.

*   **QEMUFile**: A buffered stream wrapper that provides helper functions for writing integers, bitmaps, and buffers to the migration channel [migration/qemu-file.c:1-50]().
*   **Transport Support**:
    *   **Socket**: Standard migration over TCP/IP or Unix domains [migration/migration.c:140-145]().
    *   **RDMA**: High-performance migration utilizing Remote Direct Memory Access [migration/rdma.c:102-143]().
    *   **File**: Migration to a fixed offset on disk, often used for snapshots [migration/migration.c:170-172]().

**Sources:** [migration/migration.c:138-151](), [migration/rdma.c:102-143](), [migration/qemu-file.c:35-41]()

---

### Sub-Components and Advanced Features

The migration system is split into specialized sub-modules for performance and reliability:

| Feature | Description | Reference |
| :--- | :--- | :--- |
| **Iterative RAM** | Transfers memory pages in rounds, tracking dirty pages via bitmaps. | [Migration Core: RAM Transfer and Protocols](#6.1) |
| **Postcopy** | Switches execution to the destination before RAM transfer completes, fetching pages on demand. | [Advanced Migration: Postcopy, Multifd, and COLO](#6.2) |
| **Multifd** | Uses multiple parallel channels to saturate network bandwidth. | [Advanced Migration: Postcopy, Multifd, and COLO](#6.2) |
| **XBZRLE** | Compression technique for delta-encoded page transfers. | [migration/ram.c:113-149]() |
| **Dirty Limit** | Limits guest dirtying rate to ensure migration convergence. | [system/dirtylimit.c:1-30]() |

### Child Pages
*   **[Migration Core: RAM Transfer and Protocols](#6.1)**: Deep dive into `RAMState`, `QEMUFile` internals, and iterative migration loops.
*   **[Advanced Migration: Postcopy, Multifd, and COLO](#6.2)**: Detailed mechanics of `userfaultfd` integration, parallel transfer threads, and fault tolerance.

**Sources:** [migration/ram.c:71-112](), [migration/postcopy-ram.c:13-18](), [migration/migration.c:59-66]()

---

# Page: Migration Core: RAM Transfer and Protocols

# Migration Core: RAM Transfer and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/deprecated.rst](docs/about/deprecated.rst)
- [docs/about/removed-features.rst](docs/about/removed-features.rst)
- [hw/s390x/s390-stattrib.c](hw/s390x/s390-stattrib.c)
- [include/exec/ramblock.h](include/exec/ramblock.h)
- [include/migration/client-options.h](include/migration/client-options.h)
- [include/migration/colo.h](include/migration/colo.h)
- [include/migration/failover.h](include/migration/failover.h)
- [include/migration/misc.h](include/migration/misc.h)
- [include/migration/qemu-file-types.h](include/migration/qemu-file-types.h)
- [include/migration/register.h](include/migration/register.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/qemu/bitmap.h](include/qemu/bitmap.h)
- [include/qemu/bitops.h](include/qemu/bitops.h)
- [include/sysemu/dirtyrate.h](include/sysemu/dirtyrate.h)
- [include/sysemu/sysemu.h](include/sysemu/sysemu.h)
- [migration/block-dirty-bitmap.c](migration/block-dirty-bitmap.c)
- [migration/channel.c](migration/channel.c)
- [migration/channel.h](migration/channel.h)
- [migration/colo-failover.c](migration/colo-failover.c)
- [migration/colo.c](migration/colo.c)
- [migration/dirtyrate.c](migration/dirtyrate.c)
- [migration/dirtyrate.h](migration/dirtyrate.h)
- [migration/exec.c](migration/exec.c)
- [migration/exec.h](migration/exec.h)
- [migration/fd.c](migration/fd.c)
- [migration/fd.h](migration/fd.h)
- [migration/file.c](migration/file.c)
- [migration/file.h](migration/file.h)
- [migration/meson.build](migration/meson.build)
- [migration/migration-hmp-cmds.c](migration/migration-hmp-cmds.c)
- [migration/migration-stats.c](migration/migration-stats.c)
- [migration/migration-stats.h](migration/migration-stats.h)
- [migration/migration.c](migration/migration.c)
- [migration/migration.h](migration/migration.h)
- [migration/multifd-nocomp.c](migration/multifd-nocomp.c)
- [migration/multifd-qpl.c](migration/multifd-qpl.c)
- [migration/multifd-uadk.c](migration/multifd-uadk.c)
- [migration/multifd-zero-page.c](migration/multifd-zero-page.c)
- [migration/multifd-zlib.c](migration/multifd-zlib.c)
- [migration/multifd-zstd.c](migration/multifd-zstd.c)
- [migration/multifd.c](migration/multifd.c)
- [migration/multifd.h](migration/multifd.h)
- [migration/options.c](migration/options.c)
- [migration/options.h](migration/options.h)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/postcopy-ram.h](migration/postcopy-ram.h)
- [migration/qemu-file.c](migration/qemu-file.c)
- [migration/qemu-file.h](migration/qemu-file.h)
- [migration/ram.c](migration/ram.c)
- [migration/ram.h](migration/ram.h)
- [migration/rdma.c](migration/rdma.c)
- [migration/rdma.h](migration/rdma.h)
- [migration/savevm.c](migration/savevm.c)
- [migration/savevm.h](migration/savevm.h)
- [migration/socket.c](migration/socket.c)
- [migration/socket.h](migration/socket.h)
- [migration/tls.c](migration/tls.c)
- [migration/tls.h](migration/tls.h)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate.c](migration/vmstate.c)
- [migration/yank_functions.c](migration/yank_functions.c)
- [migration/yank_functions.h](migration/yank_functions.h)
- [qapi/migration.json](qapi/migration.json)
- [qemu-options.hx](qemu-options.hx)
- [system/dirtylimit.c](system/dirtylimit.c)
- [system/globals.c](system/globals.c)
- [system/vl.c](system/vl.c)
- [util/bitmap.c](util/bitmap.c)

</details>



The migration core is responsible for the serialized transfer of virtual machine state from a source QEMU instance to a destination. This process primarily involves the iterative transfer of RAM, which constitutes the bulk of the data, and the orchestration of device state serialization via the `savevm` protocol.

## Migration Lifecycle and Threading

Migration is managed by a dedicated migration thread on the source (`mig/src/main`) and an incoming migration coroutine on the destination. The state of this process is encapsulated in the `MigrationState` and `MigrationIncomingState` structures.

### Source Side Execution
The source migration starts in `qmp_migrate` and eventually spawns the migration thread via `migrate_fd_connect` [migration/migration.c:3714-3740](). The thread runs `migration_thread`, which iterates through different stages:
1.  **Setup**: Initializing protocols and capabilities.
2.  **Iterative Phase**: Transferring RAM while the guest is still running.
3.  **Pre-switchover**: Stopping the VM and transferring the remaining non-iterative state.
4.  **Completion**: Finalizing the stream and cleaning up.

### Migration Threading Model
| Thread Name | File | Role |
| :--- | :--- | :--- |
| `mig/src/main` | [migration/migration.c:3554]() | Main loop for source migration. |
| `mig/src/return` | [migration/migration.c:1663]() | Optional thread to handle destination-to-source messages. |
| `mig/dst/listen` | [migration/savevm.c:2650]() | Destination thread for postcopy listen mode. |
| `mig/src/send_%d` | [migration/multifd.c:1200]() | Parallel RAM transfer channels. |

**Sources:** [migration/migration.c:99-110](), [migration/migration.h:34-43](), [migration/migration.c:3554-3580]()

## RAM Transfer and Iterative State

RAM migration is iterative to minimize downtime. It relies on `RAMState` to track the progress of the transfer across `RAMBlock` structures.

### Dirty Bitmap Synchronization
QEMU uses a dirty bitmap to track which guest pages have been modified since the last iteration.
*   **Sync**: The `migration_bitmap_sync` function calls into the memory region's log synchronization [migration/ram.c:1130-1150]().
*   **Clear**: To prevent redundant transfers, the bitmap is cleared using `migration_bitmap_clear_dirty` after a page is queued for sending [migration/ram.c:1175-1190]().

### RAM Transfer Protocol (RAM_SAVE_FLAGS)
RAM data is prefixed with a header containing flags and the `RAMBlock` offset.
*   `RAM_SAVE_FLAG_MEM_SIZE`: Sent once at the start to synchronize RAM layout [migration/ram.c:86]().
*   `RAM_SAVE_FLAG_ZERO`: Indicates a page filled with zeros (compressed as a single byte) [migration/ram.c:84]().
*   `RAM_SAVE_FLAG_PAGE`: A standard raw page transfer [migration/ram.c:87]().
*   `RAM_SAVE_FLAG_XBZRLE`: A page compressed using XOR Based Zero Run Length Encoding [migration/ram.c:89]().

### RAM Migration Logic Flow
The following diagram describes the relationship between the `MigrationState`, the iterative `RAMState`, and the underlying `RAMBlock` entities.

**Migration Entity Relationship**
```mermaid
graph TD
    subgraph "Migration Control"
        MS["MigrationState (migration/migration.c)"]
        MIS["MigrationIncomingState (migration/migration.h)"]
    end

    subgraph "RAM Iteration Logic"
        RS["RAMState (migration/ram.c)"]
        PSS["PageSearchStatus (migration/ram.c)"]
    end

    subgraph "Memory Entities"
        RB["RAMBlock (exec/ramblock.h)"]
        DB["Dirty Bitmap (qemu/bitmap.h)"]
    end

    MS -->|"owns"| RS
    RS -->|"tracks"| PSS
    PSS -->|"iterates over"| RB
    RB -->|"associated with"| DB
    MS -->|"writes to"| QF["QEMUFile (migration/qemu-file.c)"]
```
**Sources:** [migration/ram.c:116-133](), [migration/ram.c:330-360](), [migration/migration.c:99-100]()

## Transport Protocols and QEMUFile

The `QEMUFile` abstraction provides a buffered stream interface over various transport backends.

### Transport Layer
QEMU supports multiple migration URIs, handled by specific backends:
*   **Socket (TCP/Unix/VSOCK)**: Managed via `migration/socket.c`.
*   **File**: Managed via `migration/file.c`, supports `mapped-ram` for snapshots [migration/file.c:50-80]().
*   **RDMA**: High-performance transport using `ibv_write` for direct memory access [migration/rdma.c:102-143]().

### QEMUFile Stream Abstraction
The `QEMUFile` structure manages a buffer (`buf`) and uses a `QIOChannel` for the actual I/O operations.
*   **Output**: `qemu_put_buffer` fills the internal buffer and flushes it to the channel when full [migration/qemu-file.c:190-210]().
*   **Input**: `qemu_get_buffer` reads from the channel into the buffer [migration/qemu-file.c:350-370]().

**Sources:** [migration/migration.c:138-181](), [migration/qemu-file.c:30-60](), [migration/rdma.c:106-143]()

## SaveVM Section Protocol

The migration stream is organized into sections, defined in `savevm.c`. Each section corresponds to a device or a specific iterative state (like RAM).

### Section Types
*   `QEMU_VM_SECTION_START`: Initial section for a device [migration/savevm.c:100-110]().
*   `QEMU_VM_SECTION_PART`: Subsequent iterative data for the same device.
*   `QEMU_VM_SECTION_END`: Final data for a device.
*   `QEMU_VM_SECTION_FULL`: Non-iterative device state (VMState).

### SaveVM Logic Flow
This diagram maps the protocol sequence to the implementation functions in `savevm.c`.

**SaveVM Protocol Implementation**
```mermaid
sequenceDiagram
    participant S as Source (migration_thread)
    participant QF as QEMUFile (Stream)
    participant D as Destination (process_incoming_migration)

    Note over S: qemu_savevm_state_setup()
    S->>QF: Send QEMU_VM_FILE_MAGIC
    S->>QF: Send QEMU_VM_FILE_VERSION
    
    rect loop
        Note over S: qemu_savevm_state_iterate()
        S->>QF: Section START/PART (Iterative RAM)
    end

    Note over S: qemu_savevm_state_complete_precopy()
    S->>QF: Section FULL (Device VMState)
    S->>QF: Send QEMU_VM_EOF

    Note over D: qemu_loadvm_state()
    D->>D: qemu_loadvm_state_main()
    D->>D: qemu_loadvm_section_start_full()
```
**Sources:** [migration/savevm.c:930-960](), [migration/savevm.c:1200-1250](), [migration/savevm.c:2500-2550](), [migration/trace-events:4-10]()

## XBZRLE Compression

XBZRLE (XOR Based Zero Run Length Encoding) reduces the data sent for pages that change only slightly between iterations.
*   **Cache**: A `PageCache` stores the last version of a sent page [migration/ram.c:137-149]().
*   **Encoding**: `xbzrle_encode_buffer` (external utility) computes the XOR difference and applies RLE [migration/ram.c:90]().
*   **Overflow**: If the encoded size exceeds the original page size, the page is sent raw to avoid overhead [migration/ram.c:115-116]().

**Sources:** [migration/ram.c:137-150](), [migration/ram.c:178-210](), [qapi/migration.json:78-101]()

## Multifd Protocol

Multifd allows parallelizing the RAM transfer by creating multiple migration channels.
*   **Channels**: Defined by `migrate_multifd_channels()` [migration/options.c:230]().
*   **Synchronization**: The main migration thread sends a "sync" packet to all multifd threads to ensure all pages for a specific iteration are received before moving to the next stage [migration/multifd.c:204-229]().
*   **Initial Packet**: Each multifd channel sends a `MultiFDInit_t` packet containing a UUID and channel ID to verify the connection [migration/multifd.c:140-157]().

**Sources:** [migration/multifd.c:38-48](), [migration/multifd.c:140-157](), [migration/multifd.c:204-229](), [migration/migration.h:35-40]()

---

# Page: Advanced Migration: Postcopy, Multifd, and COLO

# Advanced Migration: Postcopy, Multifd, and COLO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/deprecated.rst](docs/about/deprecated.rst)
- [docs/about/removed-features.rst](docs/about/removed-features.rst)
- [docs/system/i386/kvm-pv.rst](docs/system/i386/kvm-pv.rst)
- [docs/system/i386/nitro-enclave.rst](docs/system/i386/nitro-enclave.rst)
- [docs/system/i386/xenpvh.rst](docs/system/i386/xenpvh.rst)
- [docs/system/target-i386.rst](docs/system/target-i386.rst)
- [hw/s390x/s390-stattrib.c](hw/s390x/s390-stattrib.c)
- [include/exec/ramblock.h](include/exec/ramblock.h)
- [include/migration/client-options.h](include/migration/client-options.h)
- [include/migration/colo.h](include/migration/colo.h)
- [include/migration/failover.h](include/migration/failover.h)
- [include/migration/misc.h](include/migration/misc.h)
- [include/migration/qemu-file-types.h](include/migration/qemu-file-types.h)
- [include/migration/register.h](include/migration/register.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/qemu/bitmap.h](include/qemu/bitmap.h)
- [include/qemu/bitops.h](include/qemu/bitops.h)
- [include/sysemu/dirtyrate.h](include/sysemu/dirtyrate.h)
- [include/sysemu/sysemu.h](include/sysemu/sysemu.h)
- [migration/block-dirty-bitmap.c](migration/block-dirty-bitmap.c)
- [migration/channel.c](migration/channel.c)
- [migration/channel.h](migration/channel.h)
- [migration/colo-failover.c](migration/colo-failover.c)
- [migration/colo.c](migration/colo.c)
- [migration/dirtyrate.c](migration/dirtyrate.c)
- [migration/dirtyrate.h](migration/dirtyrate.h)
- [migration/exec.c](migration/exec.c)
- [migration/exec.h](migration/exec.h)
- [migration/fd.c](migration/fd.c)
- [migration/fd.h](migration/fd.h)
- [migration/file.c](migration/file.c)
- [migration/file.h](migration/file.h)
- [migration/meson.build](migration/meson.build)
- [migration/migration-hmp-cmds.c](migration/migration-hmp-cmds.c)
- [migration/migration-stats.c](migration/migration-stats.c)
- [migration/migration-stats.h](migration/migration-stats.h)
- [migration/migration.c](migration/migration.c)
- [migration/migration.h](migration/migration.h)
- [migration/multifd-nocomp.c](migration/multifd-nocomp.c)
- [migration/multifd-qpl.c](migration/multifd-qpl.c)
- [migration/multifd-uadk.c](migration/multifd-uadk.c)
- [migration/multifd-zero-page.c](migration/multifd-zero-page.c)
- [migration/multifd-zlib.c](migration/multifd-zlib.c)
- [migration/multifd-zstd.c](migration/multifd-zstd.c)
- [migration/multifd.c](migration/multifd.c)
- [migration/multifd.h](migration/multifd.h)
- [migration/options.c](migration/options.c)
- [migration/options.h](migration/options.h)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/postcopy-ram.h](migration/postcopy-ram.h)
- [migration/qemu-file.c](migration/qemu-file.c)
- [migration/qemu-file.h](migration/qemu-file.h)
- [migration/ram.c](migration/ram.c)
- [migration/ram.h](migration/ram.h)
- [migration/rdma.c](migration/rdma.c)
- [migration/rdma.h](migration/rdma.h)
- [migration/savevm.c](migration/savevm.c)
- [migration/savevm.h](migration/savevm.h)
- [migration/socket.c](migration/socket.c)
- [migration/socket.h](migration/socket.h)
- [migration/tls.c](migration/tls.c)
- [migration/tls.h](migration/tls.h)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate.c](migration/vmstate.c)
- [migration/yank_functions.c](migration/yank_functions.c)
- [migration/yank_functions.h](migration/yank_functions.h)
- [qapi/migration.json](qapi/migration.json)
- [qemu-options.hx](qemu-options.hx)
- [system/dirtylimit.c](system/dirtylimit.c)
- [system/globals.c](system/globals.c)
- [system/vl.c](system/vl.c)
- [tests/qtest/boot-serial-test.c](tests/qtest/boot-serial-test.c)
- [tests/qtest/libqmp.c](tests/qtest/libqmp.c)
- [tests/qtest/libqmp.h](tests/qtest/libqmp.h)
- [tests/qtest/libqos/libqos-pc.h](tests/qtest/libqos/libqos-pc.h)
- [tests/qtest/libqos/libqos-spapr.h](tests/qtest/libqos/libqos-spapr.h)
- [tests/qtest/libqos/libqos.c](tests/qtest/libqos/libqos.c)
- [tests/qtest/libqos/libqos.h](tests/qtest/libqos/libqos.h)
- [tests/qtest/libqos/virtio-9p-client.c](tests/qtest/libqos/virtio-9p-client.c)
- [tests/qtest/libqos/virtio-9p-client.h](tests/qtest/libqos/virtio-9p-client.h)
- [tests/qtest/libqos/virtio-9p.c](tests/qtest/libqos/virtio-9p.c)
- [tests/qtest/libqos/virtio-9p.h](tests/qtest/libqos/virtio-9p.h)
- [tests/qtest/libqtest-single.h](tests/qtest/libqtest-single.h)
- [tests/qtest/libqtest.c](tests/qtest/libqtest.c)
- [tests/qtest/libqtest.h](tests/qtest/libqtest.h)
- [tests/qtest/meson.build](tests/qtest/meson.build)
- [tests/qtest/migration-helpers.c](tests/qtest/migration-helpers.c)
- [tests/qtest/migration-helpers.h](tests/qtest/migration-helpers.h)
- [tests/qtest/migration-test.c](tests/qtest/migration-test.c)
- [tests/qtest/ppc-util.h](tests/qtest/ppc-util.h)
- [tests/qtest/prom-env-test.c](tests/qtest/prom-env-test.c)
- [tests/qtest/pxe-test.c](tests/qtest/pxe-test.c)
- [tests/qtest/qmp-test.c](tests/qtest/qmp-test.c)
- [tests/qtest/virtio-9p-test.c](tests/qtest/virtio-9p-test.c)
- [tests/qtest/vmgenid-test.c](tests/qtest/vmgenid-test.c)
- [util/bitmap.c](util/bitmap.c)

</details>



This page documents the high-performance and fault-tolerant migration features of QEMU. While standard precopy migration is suitable for many workloads, large memory footprints or strict availability requirements necessitate advanced techniques like postcopy (to guarantee migration completion), Multifd (for parallelized throughput), and COLO (for continuous hardware redundancy).

## 1. Postcopy Migration

Postcopy migration reverses the standard migration flow: the target VM starts executing before all memory has been transferred. When the guest accesses a missing page, QEMU fetches it from the source on-demand.

### 1.1 Implementation and Data Flow
Postcopy relies on the Linux `userfaultfd` (uffd) mechanism to trap guest memory accesses on the destination.

*   **Activation**: The migration starts in precopy mode. Once a threshold is met, the source sends a `MIG_CMD_POSTCOPY_ADVISE` command [migration/savevm.c:80-81]().
*   **Userfaultfd Setup**: The destination opens a `userfaultfd` handle and registers RAM blocks. The fault thread (`mig/dst/fault`) listens for page faults [migration/migration.h:41]().
*   **Page Requests**: When a fault occurs, the destination sends a `MIG_RP_MSG_REQ_PAGES` message via the **Return Path** to the source [migration/migration.c:87]().
*   **Preemption**: High-priority page requests can preempt the background background migration stream if `migrate_postcopy_preempt()` is enabled [migration/ram.c:212-215]().

### 1.2 Postcopy Lifecycle Diagram
The following diagram illustrates the transition from precopy to postcopy and the handling of a page fault.

**Postcopy Fault Handling**
```mermaid
sequenceDiagram
    participant S as Source (Main Thread)
    participant D_F as Dest (Fault Thread)
    participant D_L as Dest (Listen Thread)
    participant K as Destination Kernel (uffd)

    Note over S, D_L: Precopy Phase Active
    S->>D_L: MIG_CMD_POSTCOPY_ADVISE
    S->>D_L: MIG_CMD_POSTCOPY_LISTEN
    Note over D_L: Start mig/dst/fault thread
    
    D_L->>K: ioctl(UFFDIO_REGISTER)
    
    Note over D_L: Guest Starts Executing
    K->>D_F: Page Fault Notification (addr)
    D_F->>S: MIG_RP_MSG_REQ_PAGES (Return Path)
    
    S->>D_L: RAM_SAVE_FLAG_PAGE (Requested Page)
    D_L->>K: ioctl(UFFDIO_COPY)
    K->>D_F: Wake Up Guest Thread
```
**Sources:** [migration/savevm.c:75-94](), [migration/migration.c:81-93](), [migration/postcopy-ram.c:1-50]()

---

## 2. Multifd Parallel Migration

Multifd (Multiple File Descriptors) allows QEMU to use multiple network channels in parallel, significantly increasing migration throughput and supporting hardware/software compression.

### 2.1 Architecture
Multifd creates a configurable number of "channels" (defaulting to 2). Each channel is a separate thread.

*   **Threads**: Source threads are named `mig/src/send_%d` and destination threads are `mig/dst/recv_%d` [migration/migration.h:35,40]().
*   **Sync**: A synchronization packet is sent across all channels to ensure a consistent view of RAM at specific checkpoints [migration/multifd.c:208-209]().
*   **Compression**: Multifd supports pluggable methods via `MultiFDMethods` [migration/multifd.c:79](). Supported methods include:
    *   **zlib**: Standard compression [migration/multifd-zlib.c:1-20]().
    *   **zstd**: High-performance compression [migration/multifd-zstd.c:1-20]().

### 2.2 Multifd Data Structures
The relationship between the migration thread and the multifd channels is managed via global state structures.

| Structure | Role | File |
| :--- | :--- | :--- |
| `MultiFDSendParams` | Per-channel parameters for the sender | [migration/multifd.h:1-50]() |
| `MultiFDRecvParams` | Per-channel parameters for the receiver | [migration/multifd.h:1-50]() |
| `MultiFDPacket_t` | Wire format for multifd data packets | [migration/multifd.c:206-210]() |
| `multifd_send_state` | Global state for all sender threads | [migration/multifd.c:50-80]() |

**Multifd Channel Coordination**
```mermaid
graph TD
    subgraph "Source QEMU"
        MT["Migration Thread (migration/ram.c)"]
        MSS["multifd_send_state"]
        CH1["mig/src/send_0"]
        CH2["mig/src/send_1"]
    end

    subgraph "Network"
        SOCK1["Socket 0"]
        SOCK2["Socket 1"]
    end

    MT -->|multifd_send_pages| MSS
    MSS --> CH1
    MSS --> CH2
    CH1 -->|MultiFDPacket_t| SOCK1
    CH2 -->|MultiFDPacket_t| SOCK2
```
**Sources:** [migration/multifd.c:38-120](), [migration/multifd.h:1-100]()

---

## 3. Dirty Rate Limiting

To ensure migration convergence on write-heavy workloads, QEMU implements dirty rate limiting.

*   **Mechanism**: The `dirtylimit.c` subsystem monitors how fast the guest is dirtying pages. If the rate exceeds the migration bandwidth, QEMU throttles the vCPUs.
*   **Calculation**: QEMU uses `MIGRATION_THREAD_DIRTY_RATE` to sample page dirtiness over time [migration/migration.h:32]().
*   **Throttling**: vCPUs are penalized using `cpu_throttle_set()` to bring the dirty rate within manageable bounds [migration/ram.c:55]().

**Sources:** [migration/dirtyrate.c:1-100](), [migration/ram.c:62](), [include/sysemu/cpu-throttle.h:1-20]()

---

## 4. COLO (Continuous Object Live-migration)

COLO provides high availability by maintaining two identical VM instances (Primary and Secondary) in lock-step.

### 4.1 Theory of Operation
COLO divides time into "checkpoints." During a checkpoint:
1.  The Primary VM runs and its network output is buffered.
2.  The Primary and Secondary states are compared.
3.  If they diverge (e.g., due to non-deterministic guest behavior), the Primary state is synchronized to the Secondary.
4.  Network packets are released once the Secondary is in sync.

### 4.2 Key Components
*   **COLO Thread**: The `mig/dst/colo` thread manages the state synchronization loop [migration/migration.h:39]().
*   **ColoCompare**: A module that compares network packets from both VMs to detect divergence.
*   **Checkpoint Flow**: Handled in `migration/colo.c`. When a divergence is detected, it triggers a "checkpoint" which is essentially a mini-precopy migration of the modified state [migration/colo.c:1-100]().

**COLO State Machine**
```mermaid
stateDiagram-v2
    [*] --> COLO_INIT
    COLO_INIT --> COLO_RUNNING: Start Checkpointing
    COLO_RUNNING --> COLO_CHECKPOINT: Network Divergence
    COLO_CHECKPOINT --> COLO_RUNNING: State Synced
    COLO_RUNNING --> COLO_FAILOVER: Primary/Secondary Link Lost
    COLO_FAILOVER --> [*]: Single VM Mode
```
**Sources:** [migration/colo.c:1-200](), [migration/migration.c:54](), [migration/savevm.c:89]()

---

## 5. Summary of Advanced Migration Parameters

These features are toggled via QAPI or HMP.

| Parameter | QAPI Key | Function |
| :--- | :--- | :--- |
| **Postcopy** | `postcopy-ram` | Enables uffd-based background transfer [qapi/migration.json:540-545]() |
| **Multifd** | `multifd` | Enables parallel channels [qapi/migration.json:560-565]() |
| **Multifd Channels**| `multifd-channels` | Sets number of threads (default 2) [qapi/migration.json:750-755]() |
| **Compression** | `multifd-compression` | Sets zlib/zstd/none [qapi/migration.json:600-610]() |
| **COLO** | `colo` | Enables Continuous Live Migration [qapi/migration.json:570-575]() |

**Sources:** [qapi/migration.json:500-800](), [migration/options.c:1-150]()

---

# Page: QAPI, QMP, and Monitor

# QAPI, QMP, and Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/monitor/block-hmp-cmds.c](block/monitor/block-hmp-cmds.c)
- [docs/devel/qapi-code-gen.rst](docs/devel/qapi-code-gen.rst)
- [hmp-commands-info.hx](hmp-commands-info.hx)
- [include/block/block-hmp-cmds.h](include/block/block-hmp-cmds.h)
- [include/monitor/hmp.h](include/monitor/hmp.h)
- [include/monitor/monitor.h](include/monitor/monitor.h)
- [include/monitor/qmp-helpers.h](include/monitor/qmp-helpers.h)
- [include/qemu/id.h](include/qemu/id.h)
- [include/qemu/readline.h](include/qemu/readline.h)
- [monitor/hmp-cmds.c](monitor/hmp-cmds.c)
- [monitor/hmp.c](monitor/hmp.c)
- [monitor/monitor-internal.h](monitor/monitor-internal.h)
- [monitor/monitor.c](monitor/monitor.c)
- [monitor/qmp-cmds-control.c](monitor/qmp-cmds-control.c)
- [monitor/qmp-cmds.c](monitor/qmp-cmds.c)
- [monitor/qmp.c](monitor/qmp.c)
- [monitor/trace-events](monitor/trace-events)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/pragma.json](qapi/pragma.json)
- [qapi/replay.json](qapi/replay.json)
- [qapi/stats.json](qapi/stats.json)
- [qapi/transaction.json](qapi/transaction.json)
- [qapi/yank.json](qapi/yank.json)
- [qom/qom-qobject.c](qom/qom-qobject.c)
- [replay/replay-input.c](replay/replay-input.c)
- [scripts/qapi/commands.py](scripts/qapi/commands.py)
- [scripts/qapi/common.py](scripts/qapi/common.py)
- [scripts/qapi/events.py](scripts/qapi/events.py)
- [scripts/qapi/expr.py](scripts/qapi/expr.py)
- [scripts/qapi/gen.py](scripts/qapi/gen.py)
- [scripts/qapi/introspect.py](scripts/qapi/introspect.py)
- [scripts/qapi/parser.py](scripts/qapi/parser.py)
- [scripts/qapi/pylintrc](scripts/qapi/pylintrc)
- [scripts/qapi/schema.py](scripts/qapi/schema.py)
- [scripts/qapi/source.py](scripts/qapi/source.py)
- [scripts/qapi/types.py](scripts/qapi/types.py)
- [scripts/qapi/visit.py](scripts/qapi/visit.py)
- [stubs/monitor-core.c](stubs/monitor-core.c)
- [stubs/qdev.c](stubs/qdev.c)
- [stubs/qtest.c](stubs/qtest.c)
- [tests/qapi-schema/doc-good.json](tests/qapi-schema/doc-good.json)
- [tests/qapi-schema/doc-good.out](tests/qapi-schema/doc-good.out)
- [tests/qapi-schema/doc-good.txt](tests/qapi-schema/doc-good.txt)
- [tests/qapi-schema/qapi-schema-test.json](tests/qapi-schema/qapi-schema-test.json)
- [tests/qapi-schema/qapi-schema-test.out](tests/qapi-schema/qapi-schema-test.out)
- [tests/qapi-schema/test-qapi.py](tests/qapi-schema/test-qapi.py)
- [ui/ui-hmp-cmds.c](ui/ui-hmp-cmds.c)
- [ui/ui-qmp-cmds.c](ui/ui-qmp-cmds.c)
- [util/id.c](util/id.c)
- [util/readline.c](util/readline.c)

</details>



This section provides a high-level overview of the QEMU API (QAPI) framework, the JSON-based QEMU Monitor Protocol (QMP), and the Human Monitor Interface (HMP). These systems form the primary management and control plane for the emulator, allowing users and external tools to inspect and modify the state of the guest and the emulator itself.

## Architecture Overview

QEMU's management stack is built on a tiered architecture that separates the machine-readable interface (QMP) from the human-readable interface (HMP), both of which are grounded in a formal schema (QAPI).

### Natural Language to Code Entity Mapping

| System Name | Code Entity / File | Role |
|:---|:---|:---|
| **QAPI Schema** | `*.json` (e.g., `qapi/machine.json`) | Formal definition of types, commands, and events. |
| **QAPI Generator** | `scripts/qapi/` | Python scripts that translate JSON schema to C code. |
| **QMP Server** | `monitor/qmp.c` | Handles JSON-RPC style communication over sockets. |
| **HMP Implementation** | `monitor/hmp.c`, `monitor/hmp-cmds.c` | Human-friendly wrapper around QMP commands. |
| **Monitor Core** | `monitor/monitor.c` | Common infrastructure for both QMP and HMP. |

The following diagram illustrates the flow from a developer-defined schema to the runtime execution of a command.

**QAPI Command Execution Flow**
```mermaid
graph TD
    subgraph "Build Time (Code Generation)"
        Schema["QAPI JSON Schema"] --> Parser["scripts/qapi/parser.py"]
        Parser --> Gen["scripts/qapi/commands.py"]
        Gen --> Marshal["Generated: qmp_marshal_...()"]
    end

    subgraph "Run Time (Monitor Execution)"
        Client["External Client (JSON)"] --> QMP["monitor/qmp.c"]
        User["Human User (Text)"] --> HMP["monitor/hmp-cmds.c"]
        HMP --> QMP_Impl["qmp_...() C Implementation"]
        QMP --> Dispatch["qapi/qmp-dispatch.c"]
        Dispatch --> Marshal
        Marshal --> QMP_Impl
    end
```
Sources: [docs/devel/qapi-code-gen.rst:13-29](), [scripts/qapi/commands.py:1-20](), [monitor/qmp-cmds.c:192-210]()

## QAPI Schema and Code Generation

The QAPI framework is the foundation of the QEMU management layer. It uses a JSON-based schema language to define data types, commands, and asynchronous events. A set of Python scripts processes this schema to generate C structures, visitors for serialization, and dispatching logic.

*   **Schema Language**: Supports basic types (`int`, `str`, `bool`), complex structs, enums, and unions [docs/devel/qapi-code-gen.rst:31-46]().
*   **Code Generator**: The scripts in `scripts/qapi/` generate C headers and implementation files (e.g., `qapi-types.h`, `qapi-visit.h`) [scripts/qapi/schema.py:72-115]().
*   **Introspection**: Allows clients to query the supported features and commands of the running QEMU instance via a generated data structure [scripts/qapi/introspect.py:172-182]().

For details on schema syntax and the generation process, see **[QAPI Schema and Code Generation (#7.1)]**.

## QMP Server and HMP Monitor

QEMU provides two primary monitor interfaces for interacting with the engine at runtime.

### QEMU Monitor Protocol (QMP)
QMP is a JSON-based protocol used for automated control of QEMU. It is the interface used by management tools like `libvirt`.
*   **Transport**: Typically runs over Unix sockets or TCP, managed by the `Chardev` layer [include/monitor/monitor.h:22-25]().
*   **Command Dispatch**: QMP commands are registered in `qmp_commands` and dispatched via generated marshal functions [monitor/qmp-cmds.c:192-205]().

### Human Monitor Interface (HMP)
HMP is a text-based interface intended for direct human use.
*   **Implementation**: Most HMP commands are simple wrappers that call their corresponding QMP C implementation [monitor/hmp-cmds.c:85-89]().
*   **Readline**: Supports command history and tab completion via the `readline` utility [util/readline.c:1-20](), [monitor/hmp-cmds.c:231-249]().

**Monitor Entity Relationship**
```mermaid
classDiagram
    class Monitor {
        +Chardev chr
        +bool is_qmp
        +monitor_flush()
    }
    class MonitorHMP {
        +ReadLineState rs
        +handle_hmp_command()
    }
    class MonitorQMP {
        +QmpCommandList commands
        +handle_qmp_command()
    }
    Monitor <|-- MonitorHMP
    Monitor <|-- MonitorQMP
    MonitorHMP ..> QMP_Commands : "Wraps"
```
Sources: [include/monitor/monitor.h:9-25](), [monitor/monitor-internal.h:1-30](), [monitor/hmp-cmds.c:61-70]()

For details on monitor initialization and command implementation, see **[QMP Server and HMP Monitor (#7.2)]**.

## Monitor Core Infrastructure

The `monitor/` directory contains the core logic shared between QMP and HMP:
*   **Initialization**: `monitor_init_globals()` sets up the initial monitor state [monitor/monitor.c:1-50]().
*   **I/O Handling**: Manages buffers and output formatting through functions like `monitor_printf()` [include/monitor/monitor.h:34-39]().
*   **FD Passing**: Mechanisms for passing file descriptors from the host process to QEMU via the monitor [monitor/hmp-cmds.c:171-188]().

Sources: [monitor/monitor.c:1-100](), [include/monitor/monitor.h:1-65](), [monitor/hmp-cmds.c:1-100](), [scripts/qapi/schema.py:1-100](), [docs/devel/qapi-code-gen.rst:1-100]()

---

# Page: QAPI Schema and Code Generation

# QAPI Schema and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/devel/qapi-code-gen.rst](docs/devel/qapi-code-gen.rst)
- [hw/core/machine-hmp-cmds.c](hw/core/machine-hmp-cmds.c)
- [hw/core/machine-qmp-cmds.c](hw/core/machine-qmp-cmds.c)
- [hw/i386/sgx-epc.c](hw/i386/sgx-epc.c)
- [hw/i386/sgx-stub.c](hw/i386/sgx-stub.c)
- [hw/i386/sgx.c](hw/i386/sgx.c)
- [include/hw/i386/sgx-epc.h](include/hw/i386/sgx-epc.h)
- [net/stream.c](net/stream.c)
- [qapi/block.json](qapi/block.json)
- [qapi/char.json](qapi/char.json)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/machine.json](qapi/machine.json)
- [qapi/misc-target.json](qapi/misc-target.json)
- [qapi/misc.json](qapi/misc.json)
- [qapi/net.json](qapi/net.json)
- [qapi/qdev.json](qapi/qdev.json)
- [qapi/qom.json](qapi/qom.json)
- [qapi/run-state.json](qapi/run-state.json)
- [qapi/ui.json](qapi/ui.json)
- [qom/qom-qobject.c](qom/qom-qobject.c)
- [replay/replay-input.c](replay/replay-input.c)
- [scripts/qapi/commands.py](scripts/qapi/commands.py)
- [scripts/qapi/common.py](scripts/qapi/common.py)
- [scripts/qapi/events.py](scripts/qapi/events.py)
- [scripts/qapi/expr.py](scripts/qapi/expr.py)
- [scripts/qapi/gen.py](scripts/qapi/gen.py)
- [scripts/qapi/introspect.py](scripts/qapi/introspect.py)
- [scripts/qapi/parser.py](scripts/qapi/parser.py)
- [scripts/qapi/pylintrc](scripts/qapi/pylintrc)
- [scripts/qapi/schema.py](scripts/qapi/schema.py)
- [scripts/qapi/source.py](scripts/qapi/source.py)
- [scripts/qapi/types.py](scripts/qapi/types.py)
- [scripts/qapi/visit.py](scripts/qapi/visit.py)
- [target/i386/confidential-guest.c](target/i386/confidential-guest.c)
- [target/i386/confidential-guest.h](target/i386/confidential-guest.h)
- [target/i386/cpu-apic.c](target/i386/cpu-apic.c)
- [target/i386/cpu-sysemu.c](target/i386/cpu-sysemu.c)
- [target/i386/meson.build](target/i386/meson.build)
- [target/i386/monitor.c](target/i386/monitor.c)
- [target/i386/sev-sysemu-stub.c](target/i386/sev-sysemu-stub.c)
- [target/i386/sev.c](target/i386/sev.c)
- [target/i386/sev.h](target/i386/sev.h)
- [target/i386/trace-events](target/i386/trace-events)
- [tests/qapi-schema/doc-good.json](tests/qapi-schema/doc-good.json)
- [tests/qapi-schema/doc-good.out](tests/qapi-schema/doc-good.out)
- [tests/qapi-schema/doc-good.txt](tests/qapi-schema/doc-good.txt)
- [tests/qapi-schema/qapi-schema-test.json](tests/qapi-schema/qapi-schema-test.json)
- [tests/qapi-schema/qapi-schema-test.out](tests/qapi-schema/qapi-schema-test.out)
- [tests/qapi-schema/test-qapi.py](tests/qapi-schema/test-qapi.py)
- [tests/qtest/netdev-socket.c](tests/qtest/netdev-socket.c)

</details>



The QAPI (QEMU API) framework is the foundational system for defining the QEMU Machine Protocol (QMP) and internal data structures. It uses a JSON-based schema to describe types, commands, and events, which are then processed by a Python-based code generator to produce C types, serialization routines (visitors), and command dispatchers.

## QAPI Schema Language

The schema consists of several meta-types defined in `.json` files throughout the codebase (e.g., `qapi/machine.json`, `qapi/ui.json`). The parser [scripts/qapi/parser.py:70-91]() processes these files, supporting inclusion of other schema files via the `include` directive [scripts/qapi/parser.py:147-162]().

### Core Meta-types
*   **Enums**: Define a set of named constants. The generator maps these to C enums with a prefix (either default or specified) [scripts/qapi/common.py:67-79]().
*   **Structs**: Define a fixed set of members. Members can be mandatory or optional (prefixed with `*`) [qapi/machine.json:67-70]().
*   **Unions**: Provide polymorphism. QAPI primarily uses "Flat Unions" which use a discriminator field from a base structure to determine the active variant [qapi/machine.json:90-97]().
*   **Alternates**: Similar to unions but without a discriminator on the wire; the type is inferred from the JSON value [tests/qapi-schema/qapi-schema-test.json:110-112]().
*   **Commands**: Define RPC endpoints. They specify arguments (via a struct or inline) and return types [qapi/misc.json:39-41]().
*   **Events**: Define asynchronous messages sent from QEMU to the client [tests/qapi-schema/qapi-schema-test.out:215-218]().

### Schema Entities and Data Flow
The following diagram illustrates how a schema definition is transformed from a JSON expression into an internal Python representation.

**Diagram: From Schema JSON to Python Entities**
```mermaid
graph TD
    subgraph "Natural Language / Schema Space"
        JSON["JSON Definition (e.g., { 'struct': 'UserDefOne', ... })"]
    end

    subgraph "Code Entity Space (scripts/qapi/)"
        Parser["QAPISchemaParser (parser.py)"]
        ExprCheck["check_exprs (expr.py)"]
        SchemaObj["QAPISchema (schema.py)"]
        
        Entity["QAPISchemaEntity"]
        Def["QAPISchemaDefinition"]
        ObjType["QAPISchemaObjectType"]
    end

    JSON -->|"reads file"| Parser
    Parser -->|"produces QAPIExpression"| ExprCheck
    ExprCheck -->|"validates keys/names"| SchemaObj
    SchemaObj -->|"instantiates"| Entity
    Entity -->|"specializes"| Def
    Def -->|"specializes"| ObjType
```
**Sources:** [scripts/qapi/parser.py:116-180](), [scripts/qapi/expr.py:16-32](), [scripts/qapi/schema.py:72-115]().

## Python Code Generator

The generator (located in `scripts/qapi/`) uses the Visitor pattern to traverse the parsed schema and emit C code. The `QAPISchemaVisitor` class [scripts/qapi/schema.py:167-252]() defines the interface for different backend generators.

### Generation Subsystems
| Generator Script | Generated Artifacts | Purpose |
| :--- | :--- | :--- |
| `types.py` | `qapi-types-*.h/c` | C `struct` and `enum` definitions. |
| `visit.py` | `qapi-visit-*.h/c` | Visitor functions for (de)serialization. |
| `commands.py` | `qapi-commands-*.h/c` | Command marshalling and dispatch logic. |
| `events.py` | `qapi-events-*.h/c` | Event emission functions. |
| `introspect.py` | `qapi-introspect-*.h/c` | Metadata for QMP `query-qmp-schema`. |

### Name Mapping and Normalization
The generator ensures that QAPI names are converted to valid C identifiers using `c_name()` [scripts/qapi/common.py:82-129](). For example, it prepends `q_` to reserved C keywords and converts dashes to underscores.

**Sources:** [scripts/qapi/common.py:30-64](), [scripts/qapi/introspect.py:172-214]().

## Generated C Artifacts

The generated code bridges the high-level QAPI definitions with QEMU's internal C implementation.

### Data Flow for a QMP Command
When a QMP command is executed, the following flow occurs:
1.  The QMP monitor receives a JSON object.
2.  The generated Marshaller (from `commands.py`) uses a generated Visitor (from `visit.py`) to convert `QDict` data into a generated C `struct` (from `types.py`).
3.  The Marshaller calls the "User Implementation" function (e.g., `qmp_query_cpus_fast`).
4.  The return value is visited and converted back into a `QObject` for transmission.

**Diagram: QMP Command Execution Pipeline**
```mermaid
sequenceDiagram
    participant Monitor as "monitor/qmp.c"
    participant Dispatch as "qapi/qmp-dispatch.c"
    participant Marshaller as "qapi-commands-machine.c (Generated)"
    participant Visitor as "qapi-visit-machine.c (Generated)"
    participant Impl as "hw/core/machine-qmp-cmds.c (qmp_query_cpus_fast)"

    Monitor->>Dispatch: qmp_dispatch(QDict* req)
    Dispatch->>Marshaller: qmp_marshal_query_cpus_fast(QDict* args)
    Marshaller->>Visitor: visit_type_CpuInfoFast_members()
    Visitor-->>Marshaller: C Struct Populated
    Marshaller->>Impl: qmp_query_cpus_fast()
    Impl-->>Marshaller: Return CpuInfoFastList*
    Marshaller->>Visitor: visit_type_CpuInfoFastList()
    Visitor-->>Monitor: QObject* Result
```
**Sources:** [qapi/machine.json:137-137](), [hw/core/machine-qmp-cmds.c:135-150](), [scripts/qapi/commands.py:30-60]().

## QObject Data Model

QAPI relies on a dynamic data model called `QObject` to represent JSON values in C. This is a reference-counted hierarchy.

### Key QObject Types
*   **QDict**: A dictionary (key-value pairs). Used for JSON objects.
*   **QList**: A dynamic list. Used for JSON arrays.
*   **QString**: A UTF-8 string.
*   **QNum**: Represents integers and floating-point numbers.
*   **QBool**: Represents boolean values.

The `qom-qobject.c` file provides utilities for converting between QOM properties and QObjects [qom/qom-qobject.c:20-40]().

## Introspection

The `introspect.py` generator produces a condensed representation of the entire schema, which is compiled into the QEMU binary. This allows clients to query supported features and types at runtime via the `query-qmp-schema` command.

The metadata is stored using `QLitObject`, a C representation of literal QObjects [scripts/qapi/introspect.py:97-165](). The visitor `QAPISchemaGenIntrospectVisitor` builds a tree of `Annotated` schema info [scripts/qapi/introspect.py:172-182](), which is then serialized into the `qmp_schema_qlit` constant [scripts/qapi/introspect.py:198-209]().

**Sources:** [scripts/qapi/introspect.py:45-77](), [qapi/introspect.json:10-25]().

---

# Page: QMP Server and HMP Monitor

# QMP Server and HMP Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/monitor/block-hmp-cmds.c](block/monitor/block-hmp-cmds.c)
- [hmp-commands-info.hx](hmp-commands-info.hx)
- [include/block/block-hmp-cmds.h](include/block/block-hmp-cmds.h)
- [include/glib-compat.h](include/glib-compat.h)
- [include/monitor/hmp.h](include/monitor/hmp.h)
- [include/monitor/monitor.h](include/monitor/monitor.h)
- [include/monitor/qmp-helpers.h](include/monitor/qmp-helpers.h)
- [include/qapi/error.h](include/qapi/error.h)
- [include/qapi/qmp/dispatch.h](include/qapi/qmp/dispatch.h)
- [include/qemu/error-report.h](include/qemu/error-report.h)
- [include/qemu/id.h](include/qemu/id.h)
- [include/qemu/readline.h](include/qemu/readline.h)
- [monitor/hmp-cmds.c](monitor/hmp-cmds.c)
- [monitor/hmp.c](monitor/hmp.c)
- [monitor/monitor-internal.h](monitor/monitor-internal.h)
- [monitor/monitor.c](monitor/monitor.c)
- [monitor/qmp-cmds-control.c](monitor/qmp-cmds-control.c)
- [monitor/qmp-cmds.c](monitor/qmp-cmds.c)
- [monitor/qmp.c](monitor/qmp.c)
- [monitor/trace-events](monitor/trace-events)
- [qapi/pragma.json](qapi/pragma.json)
- [qapi/qmp-dispatch.c](qapi/qmp-dispatch.c)
- [qapi/qmp-registry.c](qapi/qmp-registry.c)
- [qapi/replay.json](qapi/replay.json)
- [qapi/stats.json](qapi/stats.json)
- [qapi/transaction.json](qapi/transaction.json)
- [qapi/yank.json](qapi/yank.json)
- [qga/channel-posix.c](qga/channel-posix.c)
- [qga/channel-win32.c](qga/channel-win32.c)
- [qga/channel.h](qga/channel.h)
- [qga/commands-bsd.c](qga/commands-bsd.c)
- [qga/commands-common-ssh.c](qga/commands-common-ssh.c)
- [qga/commands-common-ssh.h](qga/commands-common-ssh.h)
- [qga/commands-common.h](qga/commands-common.h)
- [qga/commands-linux.c](qga/commands-linux.c)
- [qga/commands-posix-ssh.c](qga/commands-posix-ssh.c)
- [qga/commands-posix.c](qga/commands-posix.c)
- [qga/commands-win32.c](qga/commands-win32.c)
- [qga/commands.c](qga/commands.c)
- [qga/guest-agent-command-state.c](qga/guest-agent-command-state.c)
- [qga/guest-agent-core.h](qga/guest-agent-core.h)
- [qga/installer/qemu-ga.wxs](qga/installer/qemu-ga.wxs)
- [qga/main.c](qga/main.c)
- [qga/meson.build](qga/meson.build)
- [qga/messages-win32.mc](qga/messages-win32.mc)
- [qga/qapi-schema.json](qga/qapi-schema.json)
- [qga/service-win32.c](qga/service-win32.c)
- [qga/service-win32.h](qga/service-win32.h)
- [qga/vss-win32.c](qga/vss-win32.c)
- [qga/vss-win32.h](qga/vss-win32.h)
- [qga/vss-win32/install.cpp](qga/vss-win32/install.cpp)
- [qga/vss-win32/install.h](qga/vss-win32/install.h)
- [qga/vss-win32/meson.build](qga/vss-win32/meson.build)
- [qga/vss-win32/provider.cpp](qga/vss-win32/provider.cpp)
- [qga/vss-win32/qga-vss.def](qga/vss-win32/qga-vss.def)
- [qga/vss-win32/qga-vss.idl](qga/vss-win32/qga-vss.idl)
- [qga/vss-win32/requester.cpp](qga/vss-win32/requester.cpp)
- [qga/vss-win32/requester.h](qga/vss-win32/requester.h)
- [qga/vss-win32/vss-common.h](qga/vss-win32/vss-common.h)
- [qga/vss-win32/vss-debug.cpp](qga/vss-win32/vss-debug.cpp)
- [qga/vss-win32/vss-debug.h](qga/vss-win32/vss-debug.h)
- [qga/vss-win32/vss-handles.h](qga/vss-win32/vss-handles.h)
- [scripts/coccinelle/errp-guard.cocci](scripts/coccinelle/errp-guard.cocci)
- [stubs/error-printf.c](stubs/error-printf.c)
- [stubs/monitor-core.c](stubs/monitor-core.c)
- [stubs/qdev.c](stubs/qdev.c)
- [stubs/qtest.c](stubs/qtest.c)
- [tests/unit/test-error-report.c](tests/unit/test-error-report.c)
- [ui/ui-hmp-cmds.c](ui/ui-hmp-cmds.c)
- [ui/ui-qmp-cmds.c](ui/ui-qmp-cmds.c)
- [util/error-report.c](util/error-report.c)
- [util/error.c](util/error.c)
- [util/id.c](util/id.c)
- [util/readline.c](util/readline.c)

</details>



This page documents the control interfaces of QEMU: the **QEMU Management Protocol (QMP)**, the **Human Monitor Interface (HMP)**, and the **QEMU Guest Agent (QGA)**. These systems provide the primary mechanism for external orchestration tools and users to interact with the emulated guest and the QEMU process state.

## 1. QMP: QEMU Management Protocol

QMP is a JSON-based protocol that allows applications to control a QEMU instance. It is defined by the QAPI schema and provides structured, machine-readable command execution and event notification.

### 1.1 Command Dispatch Pipeline
When a QMP command is received via a character device, it is parsed into a `QObject` and passed to the dispatcher. The dispatcher validates the request against the schema and invokes the generated C marshal functions.

*   **Entry Point**: `monitor_init_qmp` initializes the QMP monitor on a specific chardev [monitor/monitor.c:22-23]().
*   **Validation**: `qmp_dispatch_check_obj` ensures the input JSON contains the required `execute` or `exec-oob` keys [qapi/qmp-dispatch.c:44-91]().
*   **Execution**: `qmp_dispatch` handles the lookup and invocation of the command. It manages context switching between the main loop and coroutines if the command is marked with `coroutine: true` in the schema [qapi/qmp-dispatch.c:137-234]().
*   **Registry**: Commands are registered in a `QmpCommandList` (e.g., `qmp_commands`) during initialization via constructors [monitor/qmp-cmds.c:192-210]().

### 1.2 Data Flow: QMP Command Execution

The following diagram illustrates the flow from a JSON string to the execution of a C handler.

**QMP Command Dispatch Flow**
```mermaid
graph TD
    subgraph "External Space"
        JSON["JSON Input {'execute': 'stop'}"]
    end

    subgraph "Monitor Layer (monitor/qmp.c)"
        Parser["JSON Parser (json-parser.c)"]
        Dispatcher["qmp_dispatch (qmp-dispatch.c)"]
    end

    subgraph "QAPI Generated Space"
        Marshal["qmp_marshal_stop"]
    end

    subgraph "Implementation (monitor/qmp-cmds.c)"
        Handler["qmp_stop()"]
    end

    JSON --> Parser
    Parser --> Dispatcher
    Dispatcher --> Marshal
    Marshal --> Handler
    Handler --> Dispatcher
    Dispatcher --> JSON
```
Sources: [qapi/qmp-dispatch.c:137-234](), [monitor/qmp-cmds.c:49-63](), [monitor/monitor.c:22-23]()

## 2. HMP: Human Monitor Interface

HMP is a text-based interface intended for human interaction. Unlike QMP, it is not stable and its output is subject to change. Most HMP commands are wrappers around QMP commands.

### 2.1 Implementation and Readline
HMP utilizes a `ReadLineState` to provide command-line features like history and tab completion.

*   **Monitor State**: `MonitorHMP` extends the base `Monitor` struct, adding a `ReadLineState *rs` [include/monitor/monitor.h:9]().
*   **Command Definition**: Commands are defined in `.hx` files (e.g., `hmp-commands.hx`), which associate command strings with C functions [hmp-commands-info.hx:20-27]().
*   **HMP-to-QMP Bridge**: Many HMP handlers, such as `hmp_stop`, simply call the corresponding `qmp_` function and handle the `Error` object [monitor/hmp-cmds.c:91-94]().
*   **Passthrough**: The `human-monitor-command` QMP command allows executing HMP commands via QMP by capturing the output buffer [monitor/qmp-cmds.c:164-190]().

### 2.2 Core HMP Functions
| Function | File | Description |
| :--- | :--- | :--- |
| `monitor_init_hmp` | [monitor/monitor.c:23]() | Initializes an HMP monitor instance. |
| `handle_hmp_command` | [monitor/hmp.c]() | Parses the input string and dispatches to the handler. |
| `monitor_printf` | [include/monitor/monitor.h:37]() | Standard output function for HMP handlers. |
| `readline_get_history` | [util/readline.c]() | Retrieves previous commands for the `info history` command. |

Sources: [monitor/hmp-cmds.c:33-147](), [hmp-commands-info.hx:1-27](), [include/monitor/monitor.h:48-50]()

## 3. QEMU Guest Agent (QGA)

QGA is a daemon running inside the guest (Linux or Windows) that provides a QMP-like interface to the host. It allows the host to perform operations that require guest-side cooperation, such as filesystem freezing or password setting.

### 3.1 Architecture
QGA operates as a standalone binary `qemu-ga`. It communicates with the host typically via a VirtIO serial port or a serial device.

*   **Main Loop**: The agent uses a `GMainLoop` to handle I/O from the channel and dispatch commands [qga/main.c:97-126]().
*   **Command State**: `GACommandState` tracks the state of the agent, including whether it is "frozen" (e.g., during a backup) [qga/main.c:100-110]().
*   **Schema**: QGA has its own QAPI schema, separate from the main QEMU schema [qga/qapi-schema.json:1-111]().

### 3.2 Platform-Specific Implementations
QGA abstracts differences between POSIX and Windows for common operations.

*   **POSIX**: Implementation of shutdown, clock sync, and network interface querying using standard Linux/BSD syscalls and `/sbin/shutdown` [qga/commands-posix.c:216-265]().
*   **Windows**: Uses VSS (Volume Shadow Copy Service) for filesystem freezing and Win32 APIs for file operations and power management [qga/commands-win32.c:105-120]().

### 3.3 QGA Entity Map
The following diagram maps QGA system components to their implementation files and key structures.

**QGA Implementation Map**
```mermaid
graph LR
    subgraph "Core Infrastructure"
        GAState["GAState (qga/main.c)"]
        Channel["GAChannel (qga/channel-posix.c)"]
        Registry["ga_commands (qga/main.c)"]
    end

    subgraph "Command Implementations"
        PosixCmds["qmp_guest_shutdown (qga/commands-posix.c)"]
        WinCmds["qmp_guest_file_open (qga/commands-win32.c)"]
        CommonCmds["qmp_guest_ping (qga/commands.c)"]
    end

    subgraph "OS Services"
        VSS["VSS Requester (qga/vss-win32.c)"]
        FSFreeze["fsfreeze-hook (qga/main.c)"]
    end

    GAState --> Channel
    GAState --> Registry
    Registry --> PosixCmds
    Registry --> WinCmds
    Registry --> CommonCmds
    WinCmds --> VSS
    PosixCmds --> FSFreeze
```
Sources: [qga/main.c:95-129](), [qga/commands-posix.c:216-258](), [qga/commands-win32.c:196-224](), [qga/commands.c:57-60]()

## 4. Monitor Infrastructure Utilities

The monitor subsystem provides several utilities used across both QMP and HMP:

1.  **File Descriptor Passing**: Mechanisms to pass FDs from the host to QEMU via `getfd` or `add-fd`. These are stored in `Monitor`'s internal FD sets [include/monitor/monitor.h:52-55]().
2.  **Error Reporting**: `hmp_handle_error` provides a standard way to report QAPI `Error` objects to the HMP user [monitor/hmp-cmds.c:33-40]().
3.  **Completion**: Readline completion functions (e.g., `device_add_completion`) help users find valid arguments for HMP commands [include/monitor/hmp.h:116-130]().

Sources: [monitor/hmp-cmds.c:33-40](), [include/monitor/monitor.h:31-33](), [monitor/qmp-cmds.c:118-135]()

---

# Page: User-Mode Emulation

# User-Mode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/bsd-file.h](bsd-user/bsd-file.h)
- [bsd-user/bsd-mem.h](bsd-user/bsd-mem.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/os-misc.h](bsd-user/freebsd/os-misc.h)
- [bsd-user/freebsd/os-proc.c](bsd-user/freebsd/os-proc.c)
- [bsd-user/freebsd/os-proc.h](bsd-user/freebsd/os-proc.h)
- [bsd-user/freebsd/os-stat.h](bsd-user/freebsd/os-stat.h)
- [bsd-user/freebsd/os-syscall.c](bsd-user/freebsd/os-syscall.c)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal-common.h](bsd-user/signal-common.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/syscall_defs.h](bsd-user/syscall_defs.h)
- [bsd-user/uaccess.c](bsd-user/uaccess.c)
- [include/qemu/log.h](include/qemu/log.h)
- [include/user/abitypes.h](include/user/abitypes.h)
- [include/user/thunk.h](include/user/thunk.h)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal-common.h](linux-user/signal-common.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/thunk.c](linux-user/thunk.c)
- [linux-user/trace-events](linux-user/trace-events)
- [linux-user/uaccess.c](linux-user/uaccess.c)
- [linux-user/user-mmap.h](linux-user/user-mmap.h)
- [tests/unit/test-logging.c](tests/unit/test-logging.c)
- [util/log.c](util/log.c)

</details>



User-mode emulation allows QEMU to run single binaries compiled for a different "guest" architecture (e.g., Xtensa or RISC-V) directly on a "host" operating system (e.g., x86_64 Linux). Unlike full-system emulation, which simulates an entire hardware SoC and its peripherals, user-mode emulation only simulates the CPU and intercepts system calls to translate them into host-native operations.

This mode is divided into two primary implementations:
*   **linux-user**: Emulates the Linux kernel ABI for foreign binaries. [linux-user/main.c:1-18]().
*   **bsd-user**: Emulates BSD (FreeBSD, NetBSD, OpenBSD) kernel ABIs. [bsd-user/main.c:1-19]().

### Architectural Overview

The user-mode engine functions by loading a guest executable into the host's virtual address space, initializing a `TaskState` structure to track per-thread guest context, and entering an execution loop. When the guest CPU executes a supervisor call (syscall) instruction, QEMU intercepts the exception and dispatches it to a translation layer.

#### Code-to-System Mapping

The following diagram maps high-level user-mode concepts to their primary implementation entities in the codebase.

| System Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Process State** | `TaskState` | Holds per-thread metadata, signal masks, and TID. [linux-user/qemu.h:98-165]() |
| **Binary Metadata** | `image_info` | Tracks guest load addresses, stack location, and ELF flags. [linux-user/qemu.h:24-69]() |
| **Execution Loop** | `cpu_loop()` | Architecture-specific loop that handles traps and syscalls. [linux-user/main.c:234-245]() |
| **Syscall Entry** | `do_syscall()` | The central dispatcher for guest-to-host syscall translation. [linux-user/syscall.c:13200-13250]() |

```mermaid
graph TD
    subgraph "Code Entity Space"
        MAIN["linux-user/main.c: main()"]
        LOADER["linux-user/elfload.c: load_elf_binary()"]
        LOOP["linux-user/main.c: cpu_loop()"]
        DISPATCH["linux-user/syscall.c: do_syscall()"]
        TS["struct TaskState"]
        IMG["struct image_info"]
    end

    subgraph "Execution Flow"
        START["Start QEMU User"] --> PARSE["Parse ELF Header"]
        PARSE --> ALLOC["Reserve Guest VA Space"]
        ALLOC --> INIT_TS["Initialize TaskState"]
        INIT_TS --> JUMP["Jump to Guest Entry"]
        JUMP --> SYSCALL["Guest Syscall Instruction"]
        SYSCALL --> TRAP["CPU Trap / Exception"]
        TRAP --> DISPATCH
    end

    MAIN -- "instantiates" --> IMG
    LOADER -- "populates" --> IMG
    MAIN -- "starts" --> LOOP
    LOOP -- "calls" --> DISPATCH
    DISPATCH -- "reads/updates" --> TS
```
Sources: [linux-user/main.c:143-232](), [linux-user/qemu.h:98-165](), [linux-user/elfload.c:1-29]()

---

### Linux-User: Syscall and Signal Management

The `linux-user` implementation is the most mature, supporting a wide array of architectures. It handles the translation of data structures (thunking) between guest and host, as guest and host may have different endianness, word sizes, or structure alignments.

*   **Syscall Dispatch**: The `do_syscall()` function in `linux-user/syscall.c` acts as the primary switchboard. [linux-user/syscall.c:13200-13250]().
*   **Memory Management**: It manages guest memory using `target_mmap` and `target_mprotect`, ensuring the guest's view of memory does not conflict with QEMU's own memory usage. [linux-user/mmap.c:167-180]().
*   **Signal Handling**: Guest signals are intercepted by host signal handlers (`host_signal_handler`) and queued for delivery to the guest via `process_pending_signals()`. [linux-user/signal.c:44-60]().

For detailed technical documentation on thunking, signal frames, and the syscall dispatcher, see **[Linux-User: Syscall Translation and Signal Handling](#8.1)**.

Sources: [linux-user/syscall.c:1-145](), [linux-user/signal.c:178-200](), [linux-user/mmap.c:37-55]()

---

### Binary Loading and BSD-User

Before execution begins, QEMU must load the guest binary into memory. This involves parsing the ELF headers, mapping segments, and setting up the stack and auxiliary vector (`auxv`).

*   **ELF Loading**: The loader parses the ELF file and handles the interpreter (dynamic linker) if the binary is dynamically linked. [linux-user/elfload.c:1-29]().
*   **Address Space**: QEMU uses `reserved_va` to ensure that 32-bit guests running on 64-bit hosts have a contiguous block of memory. [linux-user/main.c:110-123]().
*   **BSD Support**: While similar to Linux-user, `bsd-user` provides specific syscall shims for FreeBSD, NetBSD, and OpenBSD. [bsd-user/freebsd/os-syscall.c:217-235]().

For details on the ELF loading process, TaskState initialization, and BSD-specific implementations, see **[ELF Binary Loading and BSD-User](#8.2)**.

#### Loading and Setup Logic

```mermaid
graph LR
    subgraph "Binary Loading (Code Space)"
        ELF["elfload.c"]
        BPRM["struct linux_binprm"]
        L_ELF["load_elf_binary()"]
        MAP["target_mmap()"]
    end

    subgraph "Memory Layout"
        GBASE["guest_base"]
        STACK["Guest Stack"]
        TEXT["Guest Text/Data"]
    end

    ELF --> BPRM
    BPRM --> L_ELF
    L_ELF --> MAP
    MAP --> TEXT
    MAP --> STACK
    GBASE -.-> TEXT
```
Sources: [linux-user/elfload.c:117-152](), [linux-user/qemu.h:174-192](), [linux-user/main.c:80-123]()

---

### Logging and Debugging

User-mode QEMU provides extensive logging facilities to trace guest execution.
*   **strace**: Enabled via `-strace`, this logs every guest syscall and its arguments in a format similar to the Linux `strace` utility. [linux-user/strace.c:26-36]().
*   **QEMU Log**: Standard `-d` options (like `cpu`, `in_asm`, `out_asm`) allow tracing the TCG translation and register state. [util/log.c:1-50]().

| Flag | File Pointer | Purpose |
| :--- | :--- | :--- |
| `-strace` | `linux-user/strace.c` | Traces guest syscalls. |
| `-d page` | `linux-user/mmap.c` | Logs guest memory mappings. |
| `-d cpu` | `linux-user/main.c` | Logs CPU state at syscall/trap entry. |

Sources: [linux-user/strace.c:1-25](), [linux-user/main.c:89-97](), [linux-user/syscall.c:134-145]()

---

# Page: Linux-User: Syscall Translation and Signal Handling

# Linux-User: Syscall Translation and Signal Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/bsd-file.h](bsd-user/bsd-file.h)
- [bsd-user/bsd-mem.h](bsd-user/bsd-mem.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/os-misc.h](bsd-user/freebsd/os-misc.h)
- [bsd-user/freebsd/os-proc.c](bsd-user/freebsd/os-proc.c)
- [bsd-user/freebsd/os-proc.h](bsd-user/freebsd/os-proc.h)
- [bsd-user/freebsd/os-stat.h](bsd-user/freebsd/os-stat.h)
- [bsd-user/freebsd/os-syscall.c](bsd-user/freebsd/os-syscall.c)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal-common.h](bsd-user/signal-common.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/syscall_defs.h](bsd-user/syscall_defs.h)
- [bsd-user/uaccess.c](bsd-user/uaccess.c)
- [include/qemu/log.h](include/qemu/log.h)
- [include/user/abitypes.h](include/user/abitypes.h)
- [include/user/thunk.h](include/user/thunk.h)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal-common.h](linux-user/signal-common.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/thunk.c](linux-user/thunk.c)
- [linux-user/trace-events](linux-user/trace-events)
- [linux-user/uaccess.c](linux-user/uaccess.c)
- [linux-user/user-mmap.h](linux-user/user-mmap.h)
- [tests/unit/test-logging.c](tests/unit/test-logging.c)
- [util/log.c](util/log.c)

</details>



The `linux-user` emulation mode in QEMU allows running foreign-architecture Linux binaries on a host system by intercepting and translating system calls and signals. Instead of emulating a full hardware system, QEMU acts as a translation layer between the guest process and the host kernel.

## 1. Syscall Dispatcher (`do_syscall`)

The heart of the `linux-user` mode is the `do_syscall` function. When the guest CPU executes a supervisor call instruction (e.g., `sc` on Xtensa or `ecall` on RISC-V), the execution loop catches the exception and invokes the syscall dispatcher.

### Implementation Details
- **Entry Point**: `do_syscall` is defined in `linux-user/syscall.c` [linux-user/syscall.c:13101-13101](). It takes the syscall number and up to eight arguments.
- **Error Handling**: QEMU uses a special range of error numbers to handle restarts. The `is_error` macro checks if a return value indicates a failure [bsd-user/freebsd/os-syscall.c:93-96]().
- **Path Translation**: For syscalls involving file paths (e.g., `open`, `stat`), QEMU translates guest paths to host paths using `path()` to allow redirection to a guest root filesystem (configured via `-L`) [linux-user/syscall.c:22-22]().

### Syscall Execution Flow
The following diagram illustrates the path from a guest instruction to the host kernel.

**Title: Syscall Dispatch Flow**
```mermaid
graph TD
    subgraph Guest_Space ["Guest Execution Space"]
        A["Guest Instruction (e.g., ecall/sc)"] --> B["CPU Loop Exception"]
    end

    subgraph QEMU_Core ["QEMU Syscall Layer"]
        B --> C["do_syscall() [linux-user/syscall.c]"]
        C --> D{"Syscall Type"}
        D -- "Simple" --> E["Direct Host Syscall"]
        D -- "Complex" --> F["Thunking/Translation"]
        F --> G["safe_syscall wrapper"]
    end

    subgraph Host_Kernel ["Host Kernel Space"]
        E --> H["Host Kernel"]
        G --> H
    end

    style Guest_Space stroke-dasharray: 5 5
    style Host_Kernel stroke-dasharray: 5 5
```
Sources: [linux-user/syscall.c:13101-13101](), [linux-user/main.c:143-150](), [bsd-user/freebsd/os-syscall.c:47-63]()

---

## 2. Argument Thunking and Types

Because the guest and host may have different data structures (alignment, size, and endianness), QEMU must "thunk" (convert) structures between guest and host formats.

### Key Components
- **`thunk.c`**: Contains the core engine for converting complex structures based on descriptors [linux-user/thunk.c:1-10]().
- **`syscall_types.h`**: Defines the layout of guest structures using macros like `STRUCT(name, ...)` to facilitate automatic conversion.
- **`syscall_defs.h`**: Contains the target-specific definitions for syscall numbers and constant values (e.g., `TARGET_O_CREAT`) [linux-user/syscall_defs.h:1-10]().
- **Endianness**: QEMU uses `tswap32`, `tswap64`, and `tswapal` (target swap absolute long) to handle byte-order differences between the guest and host [linux-user/elfload.c:140-144]().

Sources: [linux-user/thunk.c:1-10](), [linux-user/syscall_defs.h:1-10](), [linux-user/elfload.c:140-144]()

---

## 3. Safe-Syscall Mechanism

To handle signals correctly during blocking syscalls (like `read` or `poll`), QEMU uses a "safe-syscall" mechanism.

- **Problem**: If QEMU is interrupted by a signal while executing a host syscall on behalf of the guest, the host kernel might restart the syscall automatically, preventing QEMU from processing pending guest signals.
- **Solution**: The `safe_syscall` wrapper (implemented in assembly for each host architecture) provides a predictable landing pad. If a signal occurs, QEMU can check the instruction pointer; if it is within the safe-syscall region, it can rewind the execution to allow the signal handler to run first [linux-user/syscall.c:138-138]().

Sources: [linux-user/syscall.c:138-138](), [bsd-user/freebsd/os-syscall.c:47-50]()

---

## 4. Signal Handling and Delivery

Signal handling in `linux-user` involves mapping host signals to guest signals and managing the guest signal stack.

### Signal Life Cycle
1.  **Interception**: QEMU registers `host_signal_handler` for all supported host signals [linux-user/signal.c:44-45]().
2.  **Queueing**: When a host signal arrives, QEMU records it in the `TaskState` structure's `sigtab` [linux-user/qemu.h:135-135]().
3.  **Delivery**: Before returning to the guest execution loop, QEMU checks `ts->signal_pending` [linux-user/qemu.h:158-158]().
4.  **Frame Setup**: `setup_frame` (architecture-specific) pushes the `target_sigframe` onto the guest stack [linux-user/signal.c:34-34]().
5.  **Return**: When the guest finishes the signal handler, it calls `sigreturn` or `rt_sigreturn`, which QEMU intercepts to restore the previous CPU state from the stack frame [linux-user/signal.c:48-49]().

**Title: Signal Delivery Mechanism**
```mermaid
graph LR
    subgraph Host ["Host"]
        HS["Host Signal"] --> HSH["host_signal_handler()"]
    end

    subgraph TaskState_Entity ["TaskState [linux-user/qemu.h]"]
        HSH --> SP["signal_pending = 1"]
        HSH --> ST["sigtab[sig].pending = 1"]
    end

    subgraph Delivery ["Signal Delivery Loop"]
        SP --> PPS["process_pending_signals()"]
        PPS --> SF["setup_frame()"]
        SF --> GSP["Guest Stack Pointer Update"]
    end

    subgraph Guest ["Guest"]
        GSP --> GH["Guest Handler"]
        GH --> SR["sigreturn syscall"]
    end

    SR --> PPS
```
Sources: [linux-user/signal.c:42-60](), [linux-user/qemu.h:98-165](), [linux-user/signal.c:178-191]()

---

## 5. Memory Management (`mmap` and Page Flags)

QEMU maintains its own view of the guest address space, which may differ from the host's page size.

- **`user-mmap.h`**: Defines the interface for guest memory mapping [linux-user/user-mmap.h:1-5]().
- **Page Flags**: QEMU tracks permissions for every guest page using `page_get_flags` and `page_set_flags`. This includes `PAGE_READ`, `PAGE_WRITE`, `PAGE_EXEC`, and `PAGE_VALID` [linux-user/mmap.c:118-122]().
- **Address Validation**: `access_ok` checks if a guest address range is valid and has the required permissions before QEMU performs an operation on behalf of the guest [linux-user/qemu.h:188-192]().
- **Reserved VA**: The `-R` (or `reserved_va`) option allows QEMU to reserve a large contiguous block of host memory to emulate 32-bit guests on 64-bit hosts more efficiently [linux-user/main.c:123-123]().

Sources: [linux-user/mmap.c:118-148](), [linux-user/qemu.h:178-192](), [linux-user/main.c:80-81]()

---

## 6. Strace Logging

For debugging, QEMU provides an `strace`-like feature to log guest system calls.

- **Activation**: Enabled via the `-strace` command-line option [linux-user/main.c:89-89]().
- **Formatting**: The `syscallname` structure in `linux-user/strace.c` maps syscall numbers to printing functions that can decode arguments (e.g., converting a numeric flag to `O_RDONLY|O_CREAT`) [linux-user/strace.c:26-36]().
- **Implementation**: The list of syscalls and their formats is maintained in `linux-user/strace.list`.

Sources: [linux-user/strace.c:26-36](), [linux-user/main.c:89-89](), [linux-user/strace.c:157-161]()

---

# Page: ELF Binary Loading and BSD-User

# ELF Binary Loading and BSD-User

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/bsd-file.h](bsd-user/bsd-file.h)
- [bsd-user/bsd-mem.h](bsd-user/bsd-mem.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/os-misc.h](bsd-user/freebsd/os-misc.h)
- [bsd-user/freebsd/os-proc.c](bsd-user/freebsd/os-proc.c)
- [bsd-user/freebsd/os-proc.h](bsd-user/freebsd/os-proc.h)
- [bsd-user/freebsd/os-stat.h](bsd-user/freebsd/os-stat.h)
- [bsd-user/freebsd/os-syscall.c](bsd-user/freebsd/os-syscall.c)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal-common.h](bsd-user/signal-common.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/syscall_defs.h](bsd-user/syscall_defs.h)
- [bsd-user/uaccess.c](bsd-user/uaccess.c)
- [include/qemu/log.h](include/qemu/log.h)
- [include/user/abitypes.h](include/user/abitypes.h)
- [include/user/thunk.h](include/user/thunk.h)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal-common.h](linux-user/signal-common.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/thunk.c](linux-user/thunk.c)
- [linux-user/trace-events](linux-user/trace-events)
- [linux-user/uaccess.c](linux-user/uaccess.c)
- [linux-user/user-mmap.h](linux-user/user-mmap.h)
- [tests/unit/test-logging.c](tests/unit/test-logging.c)
- [util/log.c](util/log.c)

</details>



This page documents the mechanisms used by QEMU's user-mode emulation to load ELF binaries, manage per-thread state via `TaskState`, and the specific implementation of the BSD-user layer for cross-platform syscall compatibility.

## 1. ELF Binary Loading

The ELF loader is responsible for parsing the executable, mapping its segments into the guest address space, and setting up the initial stack frame.

### 1.1. Core Loading Flow
The primary entry point for loading an ELF binary is `load_elf_binary`. It performs the following steps:
1.  **Header Validation**: Checks the ELF magic number, architecture compatibility, and endianness [linux-user/elfload.c:57-136]().
2.  **Image Mapping**: Iterates through program headers (`PT_LOAD`) and uses `target_mmap` to reserve and map memory regions [linux-user/elfload.c:16-18]().
3.  **Interpreter Handling**: If a `PT_INTERP` section exists, QEMU loads the dynamic linker (e.g., `ld-linux.so`) instead of jumping directly to the executable's entry point [linux-user/elfload.c:24-60]().
4.  **Auxiliary Vector (auxv) Setup**: Populates the `auxv` with system information (e.g., `AT_PHDR`, `AT_ENTRY`, `AT_RANDOM`) required by the guest C library [linux-user/elfload.c:38-39]().

### 1.2. Auxiliary Vector and Stack Initialization
The function `loader_build_argptr` (or architecture-specific variants) prepares the guest stack. It pushes the environment variables, command-line arguments, and the auxiliary vector onto the stack before starting CPU execution [bsd-user/qemu.h:160-161]().

**Diagram: ELF Loading Data Flow**
```mermaid
graph TD
    subgraph "Host OS"
        A["main()"] --> B["loader_exec()"]
    end

    subgraph "Binary Parsing"
        B --> C["load_elf_binary()"]
        C --> D{"PT_INTERP?"}
        D -- "Yes" --> E["Load Interpreter (ld.so)"]
        D -- "No" --> F["Load Static Executable"]
    end

    subgraph "Memory Setup"
        E & F --> G["target_mmap() Segments"]
        G --> H["setup_arg_pages()"]
        H --> I["TaskState Initialization"]
    end

    subgraph "Execution"
        I --> J["cpu_loop()"]
    end

    style A fill:none
    style J fill:none
```
Sources: `[linux-user/elfload.c:1-136]()`, `[bsd-user/qemu.h:144-167]()`, `[linux-user/main.c:52-56]()`

---

## 2. TaskState: Per-Thread Context

In user-mode emulation, every guest thread is backed by a host thread. The `TaskState` structure holds the metadata for these threads that isn't stored in the standard `CPUArchState`.

### 2.1. Structure Definition
The `TaskState` includes:
*   **Thread IDs**: `ts_tid` stores the thread ID [linux-user/qemu.h:99]().
*   **Signal State**: Pending signals (`sigtab`), signal masks (`signal_mask`), and alternate signal stacks (`sigaltstack_used`) [linux-user/qemu.h:135-161]().
*   **Memory Metadata**: Pointers to `image_info` and `binprm` [linux-user/qemu.h:131-132]().
*   **Boot Time**: `start_boottime` for calculating process uptime [linux-user/qemu.h:164]().

### 2.2. Lifecycle
*   **Initialization**: `init_task_state` zeroes the structure and captures the start time relative to system boot [linux-user/main.c:210-232]().
*   **Forking**: During a `fork()` syscall, `fork_start()` locks the CPU list and mmap, while `fork_end()` reinitializes the `TaskState` for the child process [linux-user/main.c:143-179]().

Sources: `[linux-user/qemu.h:98-165]()`, `[linux-user/main.c:143-232]()`

---

## 3. Address Space Management (`reserved_va`)

To handle the difference between guest and host address spaces (especially 32-bit guests on 64-bit hosts), QEMU uses `reserved_va`.

| Variable | Purpose | Definition |
| :--- | :--- | :--- |
| `reserved_va` | Total size of the guest address space reserved in the host process. | [linux-user/main.c:123]() |
| `guest_base` | The host offset where the guest's virtual address 0 is mapped. | [linux-user/main.c:81]() |
| `mmap_min_addr` | The lowest address QEMU is allowed to map for the guest. | [linux-user/main.c:80]() |

### 3.1. Implementation
If `reserved_va` is set (via `-R` or automatically for 32-bit targets), QEMU uses `mmap` with `MAP_FIXED_NOREPLACE` to claim a contiguous block of memory. This prevents host libraries from being loaded into areas the guest expects to use [linux-user/main.c:109-121]().

Sources: `[linux-user/main.c:73-123]()`, `[linux-user/mmap.c:167-191]()`

---

## 4. BSD-User Emulation Layer

The `bsd-user` layer provides a translation interface between guest BSD syscalls (FreeBSD, NetBSD, OpenBSD) and the host OS.

### 4.1. Syscall Dispatcher
The dispatcher handles the conversion of calling conventions and argument types. Unlike `linux-user`, which has a monolithic `do_syscall`, `bsd-user` splits handling by OS:
*   **FreeBSD**: `do_freebsd_syscall` [bsd-user/qemu.h:177-180]()
*   **NetBSD**: `do_netbsd_syscall` [bsd-user/qemu.h:181-183]()
*   **OpenBSD**: `do_openbsd_syscall` [bsd-user/qemu.h:184-186]()

### 4.2. Implementation Details
The `bsd-user` implementation relies on "shims" located in OS-specific directories (e.g., `bsd-user/freebsd/`).
*   **File I/O**: Implemented in `bsd-file.h` using `safe_syscall` wrappers to handle interruptions correctly [bsd-user/freebsd/os-syscall.c:47-63]().
*   **Memory Management**: `bsd-mem.h` manages the mapping of guest pages to host pages [bsd-user/freebsd/os-syscall.c:38]().
*   **Errno Mapping**: BSDs generally have uniform error numbers across architectures, simplifying `host_to_target_errno` [bsd-user/freebsd/os-syscall.c:83-91]().

**Diagram: BSD-User Entity Mapping**
```mermaid
classDiagram
    class TaskState {
        +pid_t ts_tid
        +sigset_t signal_mask
        +image_info* info
    }
    class image_info {
        +abi_ulong load_addr
        +abi_ulong entry
        +abi_ulong start_stack
    }
    class bsd_binprm {
        +char buf[128]
        +int fd
        +char** argv
    }
    
    TaskState "1" -- "1" image_info : tracks
    TaskState "1" -- "1" bsd_binprm : uses during load
    
    class SyscallHandler {
        +do_freebsd_syscall()
        +freebsd_syscall()
        +get_errno()
    }
    
    SyscallHandler ..> TaskState : modifies state
```
Sources: `[bsd-user/qemu.h:83-121]()`, `[bsd-user/freebsd/os-syscall.c:217-236]()`, `[bsd-user/qemu.h:144-157]()`

---

## 5. Summary of Key Functions

| Component | Function | File | Description |
| :--- | :--- | :--- | :--- |
| **Loader** | `load_elf_binary` | `linux-user/elfload.c` | Maps ELF segments and sets up the interpreter. |
| **Loader** | `loader_exec` | `bsd-user/bsdload.c` | High-level entry for loading a binary into a new process. |
| **Memory** | `target_mmap` | `linux-user/mmap.c` | Guest-aware wrapper for the `mmap` syscall. |
| **State** | `get_task_state` | `linux-user/qemu.h` | Retrieves the `TaskState` for a given `CPUState`. |
| **Syscall** | `safe_syscall` | `user/safe-syscall.h` | Ensures syscalls are restartable and don't block QEMU signals. |

Sources: `[linux-user/elfload.c:1]()`, `[bsd-user/qemu.h:162-167]()`, `[linux-user/mmap.c:1]()`, `[linux-user/qemu.h:181-182]()`

---

# Page: Architecture-Specific CPU Targets

# Architecture-Specific CPU Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/kvm/kvm-all.c](accel/kvm/kvm-all.c)
- [accel/kvm/kvm-cpus.h](accel/kvm/kvm-cpus.h)
- [accel/kvm/meson.build](accel/kvm/meson.build)
- [accel/kvm/trace-events](accel/kvm/trace-events)
- [accel/stubs/kvm-stub.c](accel/stubs/kvm-stub.c)
- [docs/system/arm/emulation.rst](docs/system/arm/emulation.rst)
- [docs/system/i386/hyperv.rst](docs/system/i386/hyperv.rst)
- [hw/arm/armv7m.c](hw/arm/armv7m.c)
- [hw/i386/kvm/clock.c](hw/i386/kvm/clock.c)
- [hw/intc/armv7m_nvic.c](hw/intc/armv7m_nvic.c)
- [hw/misc/armv7m_ras.c](hw/misc/armv7m_ras.c)
- [hw/ppc/spapr_vhyp_mmu.c](hw/ppc/spapr_vhyp_mmu.c)
- [include/hw/arm/armv7m.h](include/hw/arm/armv7m.h)
- [include/hw/intc/armv7m_nvic.h](include/hw/intc/armv7m_nvic.h)
- [include/hw/misc/armv7m_ras.h](include/hw/misc/armv7m_ras.h)
- [include/hw/ppc/openpic_kvm.h](include/hw/ppc/openpic_kvm.h)
- [include/sysemu/kvm.h](include/sysemu/kvm.h)
- [include/sysemu/kvm_int.h](include/sysemu/kvm_int.h)
- [target/arm/cpregs.h](target/arm/cpregs.h)
- [target/arm/cpu-features.h](target/arm/cpu-features.h)
- [target/arm/cpu-param.h](target/arm/cpu-param.h)
- [target/arm/cpu.c](target/arm/cpu.c)
- [target/arm/cpu.h](target/arm/cpu.h)
- [target/arm/cpu64.c](target/arm/cpu64.c)
- [target/arm/debug_helper.c](target/arm/debug_helper.c)
- [target/arm/helper.c](target/arm/helper.c)
- [target/arm/helper.h](target/arm/helper.h)
- [target/arm/internals.h](target/arm/internals.h)
- [target/arm/kvm-consts.h](target/arm/kvm-consts.h)
- [target/arm/kvm.c](target/arm/kvm.c)
- [target/arm/kvm_arm.h](target/arm/kvm_arm.h)
- [target/arm/machine.c](target/arm/machine.c)
- [target/arm/meson.build](target/arm/meson.build)
- [target/arm/ptw.c](target/arm/ptw.c)
- [target/arm/syndrome.h](target/arm/syndrome.h)
- [target/arm/tcg/cpu-v7m.c](target/arm/tcg/cpu-v7m.c)
- [target/arm/tcg/cpu32.c](target/arm/tcg/cpu32.c)
- [target/arm/tcg/cpu64.c](target/arm/tcg/cpu64.c)
- [target/arm/tcg/meson.build](target/arm/tcg/meson.build)
- [target/arm/tcg/pauth_helper.c](target/arm/tcg/pauth_helper.c)
- [target/arm/trace-events](target/arm/trace-events)
- [target/arm/vfp_helper.c](target/arm/vfp_helper.c)
- [target/i386/cpu.c](target/i386/cpu.c)
- [target/i386/cpu.h](target/i386/cpu.h)
- [target/i386/helper.c](target/i386/helper.c)
- [target/i386/kvm/hyperv-proto.h](target/i386/kvm/hyperv-proto.h)
- [target/i386/kvm/kvm.c](target/i386/kvm/kvm.c)
- [target/i386/kvm/kvm_i386.h](target/i386/kvm/kvm_i386.h)
- [target/i386/kvm/meson.build](target/i386/kvm/meson.build)
- [target/i386/machine.c](target/i386/machine.c)
- [target/ppc/compat.c](target/ppc/compat.c)
- [target/ppc/cpu-models.c](target/ppc/cpu-models.c)
- [target/ppc/cpu-models.h](target/ppc/cpu-models.h)
- [target/ppc/cpu-qom.h](target/ppc/cpu-qom.h)
- [target/ppc/cpu.h](target/ppc/cpu.h)
- [target/ppc/cpu_init.c](target/ppc/cpu_init.c)
- [target/ppc/cpu_init.h](target/ppc/cpu_init.h)
- [target/ppc/dfp_helper.c](target/ppc/dfp_helper.c)
- [target/ppc/excp_helper.c](target/ppc/excp_helper.c)
- [target/ppc/fpu_helper.c](target/ppc/fpu_helper.c)
- [target/ppc/helper.h](target/ppc/helper.h)
- [target/ppc/helper_regs.c](target/ppc/helper_regs.c)
- [target/ppc/insn32.decode](target/ppc/insn32.decode)
- [target/ppc/insn64.decode](target/ppc/insn64.decode)
- [target/ppc/int_helper.c](target/ppc/int_helper.c)
- [target/ppc/internal.h](target/ppc/internal.h)
- [target/ppc/machine.c](target/ppc/machine.c)
- [target/ppc/mem_helper.c](target/ppc/mem_helper.c)
- [target/ppc/meson.build](target/ppc/meson.build)
- [target/ppc/misc_helper.c](target/ppc/misc_helper.c)
- [target/ppc/mmu-book3s-v3.c](target/ppc/mmu-book3s-v3.c)
- [target/ppc/mmu-book3s-v3.h](target/ppc/mmu-book3s-v3.h)
- [target/ppc/mmu-hash32.c](target/ppc/mmu-hash32.c)
- [target/ppc/mmu-hash32.h](target/ppc/mmu-hash32.h)
- [target/ppc/mmu-hash64.c](target/ppc/mmu-hash64.c)
- [target/ppc/mmu-hash64.h](target/ppc/mmu-hash64.h)
- [target/ppc/mmu-radix64.c](target/ppc/mmu-radix64.c)
- [target/ppc/mmu-radix64.h](target/ppc/mmu-radix64.h)
- [target/ppc/mmu_common.c](target/ppc/mmu_common.c)
- [target/ppc/mmu_helper.c](target/ppc/mmu_helper.c)
- [target/ppc/power8-pmu-regs.c.inc](target/ppc/power8-pmu-regs.c.inc)
- [target/ppc/power8-pmu.c](target/ppc/power8-pmu.c)
- [target/ppc/power8-pmu.h](target/ppc/power8-pmu.h)
- [target/ppc/ppc-qmp-cmds.c](target/ppc/ppc-qmp-cmds.c)
- [target/ppc/spr_common.h](target/ppc/spr_common.h)
- [target/ppc/translate.c](target/ppc/translate.c)
- [target/ppc/translate/branch-impl.c.inc](target/ppc/translate/branch-impl.c.inc)
- [target/ppc/translate/dfp-impl.c.inc](target/ppc/translate/dfp-impl.c.inc)
- [target/ppc/translate/fixedpoint-impl.c.inc](target/ppc/translate/fixedpoint-impl.c.inc)
- [target/ppc/translate/fp-impl.c.inc](target/ppc/translate/fp-impl.c.inc)
- [target/ppc/translate/fp-ops.c.inc](target/ppc/translate/fp-ops.c.inc)
- [target/ppc/translate/spe-impl.c.inc](target/ppc/translate/spe-impl.c.inc)
- [target/ppc/translate/storage-ctrl-impl.c.inc](target/ppc/translate/storage-ctrl-impl.c.inc)
- [target/ppc/translate/vmx-impl.c.inc](target/ppc/translate/vmx-impl.c.inc)
- [target/ppc/translate/vmx-ops.c.inc](target/ppc/translate/vmx-ops.c.inc)
- [target/ppc/translate/vsx-impl.c.inc](target/ppc/translate/vsx-impl.c.inc)
- [target/ppc/translate/vsx-ops.c.inc](target/ppc/translate/vsx-ops.c.inc)
- [tests/tcg/i386/test-i386-fbstp.c](tests/tcg/i386/test-i386-fbstp.c)
- [tests/tcg/i386/test-i386-fpatan.c](tests/tcg/i386/test-i386-fpatan.c)
- [tests/tcg/i386/test-i386-fscale.c](tests/tcg/i386/test-i386-fscale.c)
- [tests/tcg/i386/test-i386-fyl2x.c](tests/tcg/i386/test-i386-fyl2x.c)

</details>



QEMU's design allows it to emulate a wide variety of guest CPU architectures by separating the front-end (guest instruction translation) from the back-end (host code generation). Each architecture target implements a set of mandatory structures and functions that define the CPU's state, instruction set, and memory management behavior.

In the Espressif QEMU fork, while the primary focus is on **Xtensa** (for ESP32/S3) and **RISC-V** (for ESP32-C3), the codebase maintains full support for upstream QEMU targets like ARM, x86, and PowerPC.

### CPU Target Architecture

Every CPU target in QEMU follows a common pattern:
1.  **State Definition**: A structure (e.g., `CPUArmState`, `CPUX86State`) containing registers and internal processor state.
2.  **Translation Front-end**: A translator that converts guest binary instructions into TCG (Tiny Code Generator) opcodes.
3.  **Helper Functions**: C functions called by translated code for complex operations (e.g., floating point, exception handling).
4.  **Accelerator Integration**: Hooks for hardware acceleration like KVM.

#### Target Component Mapping
The following diagram maps high-level architectural components to their specific implementations in the codebase.

**Diagram: Architecture Translation Mapping**
```mermaid
graph TD
    subgraph "Guest Architecture Front-end"
        A["Instruction Decoder"] -- "translate.c" --> B["TCG Opcodes"]
        C["CPU State Struct"] -- "cpu.h" --> D["Env Pointer (TCG)"]
        E["System Registers"] -- "helper.c / cpregs.h" --> F["Access Helpers"]
    end

    subgraph "Target Entities"
        direction LR
        G["ARM: CPUARMState"] 
        H["x86: CPUX86State"]
        I["PPC: CPUPPCState"]
    end

    G -.-> C
    H -.-> C
    I -.-> C
```
**Sources:** [target/arm/cpu.h:200-220](), [target/i386/cpu.h:400-450](), [target/ppc/cpu.h:1000-1100]().

---

### Major CPU Targets

#### ARM / AArch64 Target
The ARM target supports both AArch32 and AArch64 execution states. It utilizes a highly modular system register description table (`ARMCPRegInfo`) to handle the thousands of registers defined by the ARM architecture. It also includes a complex Page Table Walker (PTW) to support various stages of memory translation.

*   **Core State**: `CPUARMState` [target/arm/cpu.h:196-220]().
*   **System Registers**: Managed via `ARMCPRegInfo` structures [target/arm/cpregs.h:1-50]().
*   **Memory Management**: Implemented in the page table walker [target/arm/ptw.c:76-110]().
*   **For details, see [ARM / AArch64 Target](#9.1).**

#### x86 / x86-64 Target
The x86 target emulates the complex CISC instruction set of Intel and AMD processors. It features a sophisticated TCG translator capable of handling legacy 16-bit real mode through 64-bit long mode, including SSE/AVX vector extensions.

*   **Core State**: `CPUX86State` [target/i386/cpu.h:49-140]().
*   **Feature Flags**: Managed through CPUID leaf definitions [target/i386/cpu.c:67-150]().
*   **Acceleration**: Deep integration with KVM for near-native performance [target/i386/kvm/kvm.c:1-100]().
*   **For details, see [x86 / x86-64 Target](#9.2).**

#### PowerPC Target and sPAPR Machine
The PowerPC target supports a broad range of CPUs, from embedded 4xx/e500 cores to server-class POWER8/9/10 processors. It includes specific support for the sPAPR hypervisor interface used in IBM pSeries emulation.

*   **Core State**: `CPUPPCState` [target/ppc/cpu.h:1180-1250]().
*   **Translation**: Uses `translate.c` and architecture-specific macro inclusions [target/ppc/translate.c:83-165]().
*   **Exception Handling**: Detailed in `excp_helper.c` [target/ppc/excp_helper.c:42-110]().
*   **For details, see [PowerPC Target and sPAPR Machine](#9.3).**

#### Other CPU Targets
QEMU supports many other architectures, each providing a unique implementation of the `CPUState` interface:
*   **MIPS**: Legacy and nanoMIPS support.
*   **s390x**: IBM Z-series mainframe emulation with channel subsystem support.
*   **LoongArch**: Modern RISC architecture support.
*   **MicroBlaze**: Xilinx soft-core processor emulation.
*   **For details, see [Other CPU Targets (MIPS, s390x, SPARC, m68k, HPPA, LoongArch, MicroBlaze)](#9.4).**

---

### Hardware Acceleration (KVM)
For targets running on compatible host hardware (e.g., x86 on x86, ARM on ARM), QEMU can use the Kernel-based Virtual Machine (KVM) to execute guest code directly on the host CPU. This bypasses TCG translation for significantly higher performance.

**Diagram: TCG vs KVM Execution Flow**
```mermaid
graph TD
    subgraph "QEMU Process"
        J["Guest Code"] --> K{"Accelerator?"}
        K -- "TCG" --> L["Translator Loop"]
        L --> M["Host Binary"]
        K -- "KVM" --> N["kvm_vcpu_ioctl(KVM_RUN)"]
    end

    subgraph "Host Kernel"
        N --> O["KVM Module"]
        O --> P["Hardware Virtualization (VT-x/SVM/EL2)"]
    end
```
**Sources:** [accel/kvm/kvm-all.c:83-110](), [include/sysemu/kvm.h:1-40]().

### Summary Table: CPU State and Files

| Architecture | State Structure | Primary Translation File | Header File |
| :--- | :--- | :--- | :--- |
| **ARM** | `CPUARMState` | `target/arm/tcg/translate.c` | [target/arm/cpu.h]() |
| **x86** | `CPUX86State` | `target/i386/tcg/translate.c` | [target/i386/cpu.h]() |
| **PowerPC** | `CPUPPCState` | `target/ppc/translate.c` | [target/ppc/cpu.h]() |
| **Xtensa** | `CPUXtensaState` | `target/xtensa/translate.c` | `target/xtensa/cpu.h` |
| **RISC-V** | `CPURISCVState` | `target/riscv/translate.c` | `target/riscv/cpu.h` |

**Sources:** [target/arm/cpu.h:196-200](), [target/i386/cpu.h:49-75](), [target/ppc/cpu.h:1180-1200]().

---

# Page: ARM / AArch64 Target

# ARM / AArch64 Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/system/arm/emulation.rst](docs/system/arm/emulation.rst)
- [hw/arm/armv7m.c](hw/arm/armv7m.c)
- [hw/intc/arm_gic.c](hw/intc/arm_gic.c)
- [hw/intc/arm_gic_common.c](hw/intc/arm_gic_common.c)
- [hw/intc/arm_gic_kvm.c](hw/intc/arm_gic_kvm.c)
- [hw/intc/arm_gicv3.c](hw/intc/arm_gicv3.c)
- [hw/intc/arm_gicv3_common.c](hw/intc/arm_gicv3_common.c)
- [hw/intc/arm_gicv3_cpuif.c](hw/intc/arm_gicv3_cpuif.c)
- [hw/intc/arm_gicv3_dist.c](hw/intc/arm_gicv3_dist.c)
- [hw/intc/arm_gicv3_its.c](hw/intc/arm_gicv3_its.c)
- [hw/intc/arm_gicv3_its_common.c](hw/intc/arm_gicv3_its_common.c)
- [hw/intc/arm_gicv3_its_kvm.c](hw/intc/arm_gicv3_its_kvm.c)
- [hw/intc/arm_gicv3_kvm.c](hw/intc/arm_gicv3_kvm.c)
- [hw/intc/arm_gicv3_redist.c](hw/intc/arm_gicv3_redist.c)
- [hw/intc/armv7m_nvic.c](hw/intc/armv7m_nvic.c)
- [hw/intc/gic_internal.h](hw/intc/gic_internal.h)
- [hw/intc/gicv3_internal.h](hw/intc/gicv3_internal.h)
- [hw/intc/trace-events](hw/intc/trace-events)
- [hw/misc/armv7m_ras.c](hw/misc/armv7m_ras.c)
- [include/hw/arm/armv7m.h](include/hw/arm/armv7m.h)
- [include/hw/intc/arm_gic.h](include/hw/intc/arm_gic.h)
- [include/hw/intc/arm_gic_common.h](include/hw/intc/arm_gic_common.h)
- [include/hw/intc/arm_gicv3_common.h](include/hw/intc/arm_gicv3_common.h)
- [include/hw/intc/arm_gicv3_its_common.h](include/hw/intc/arm_gicv3_its_common.h)
- [include/hw/intc/armv7m_nvic.h](include/hw/intc/armv7m_nvic.h)
- [include/hw/misc/armv7m_ras.h](include/hw/misc/armv7m_ras.h)
- [target/arm/cpregs.h](target/arm/cpregs.h)
- [target/arm/cpu-features.h](target/arm/cpu-features.h)
- [target/arm/cpu-param.h](target/arm/cpu-param.h)
- [target/arm/cpu.c](target/arm/cpu.c)
- [target/arm/cpu.h](target/arm/cpu.h)
- [target/arm/cpu64.c](target/arm/cpu64.c)
- [target/arm/debug_helper.c](target/arm/debug_helper.c)
- [target/arm/helper.c](target/arm/helper.c)
- [target/arm/helper.h](target/arm/helper.h)
- [target/arm/internals.h](target/arm/internals.h)
- [target/arm/kvm-consts.h](target/arm/kvm-consts.h)
- [target/arm/kvm.c](target/arm/kvm.c)
- [target/arm/kvm_arm.h](target/arm/kvm_arm.h)
- [target/arm/machine.c](target/arm/machine.c)
- [target/arm/meson.build](target/arm/meson.build)
- [target/arm/ptw.c](target/arm/ptw.c)
- [target/arm/syndrome.h](target/arm/syndrome.h)
- [target/arm/tcg/a64.decode](target/arm/tcg/a64.decode)
- [target/arm/tcg/cpu-v7m.c](target/arm/tcg/cpu-v7m.c)
- [target/arm/tcg/cpu32.c](target/arm/tcg/cpu32.c)
- [target/arm/tcg/cpu64.c](target/arm/tcg/cpu64.c)
- [target/arm/tcg/gengvec.c](target/arm/tcg/gengvec.c)
- [target/arm/tcg/gengvec64.c](target/arm/tcg/gengvec64.c)
- [target/arm/tcg/helper-a64.c](target/arm/tcg/helper-a64.c)
- [target/arm/tcg/helper-a64.h](target/arm/tcg/helper-a64.h)
- [target/arm/tcg/helper-mve.h](target/arm/tcg/helper-mve.h)
- [target/arm/tcg/helper-sme.h](target/arm/tcg/helper-sme.h)
- [target/arm/tcg/helper-sve.h](target/arm/tcg/helper-sve.h)
- [target/arm/tcg/hflags.c](target/arm/tcg/hflags.c)
- [target/arm/tcg/m_helper.c](target/arm/tcg/m_helper.c)
- [target/arm/tcg/meson.build](target/arm/tcg/meson.build)
- [target/arm/tcg/mte_helper.c](target/arm/tcg/mte_helper.c)
- [target/arm/tcg/mte_helper.h](target/arm/tcg/mte_helper.h)
- [target/arm/tcg/mve_helper.c](target/arm/tcg/mve_helper.c)
- [target/arm/tcg/neon-dp.decode](target/arm/tcg/neon-dp.decode)
- [target/arm/tcg/neon_helper.c](target/arm/tcg/neon_helper.c)
- [target/arm/tcg/op_helper.c](target/arm/tcg/op_helper.c)
- [target/arm/tcg/pauth_helper.c](target/arm/tcg/pauth_helper.c)
- [target/arm/tcg/sme_helper.c](target/arm/tcg/sme_helper.c)
- [target/arm/tcg/sve_helper.c](target/arm/tcg/sve_helper.c)
- [target/arm/tcg/tlb_helper.c](target/arm/tcg/tlb_helper.c)
- [target/arm/tcg/translate-a64.c](target/arm/tcg/translate-a64.c)
- [target/arm/tcg/translate-a64.h](target/arm/tcg/translate-a64.h)
- [target/arm/tcg/translate-m-nocp.c](target/arm/tcg/translate-m-nocp.c)
- [target/arm/tcg/translate-mve.c](target/arm/tcg/translate-mve.c)
- [target/arm/tcg/translate-neon.c](target/arm/tcg/translate-neon.c)
- [target/arm/tcg/translate-sme.c](target/arm/tcg/translate-sme.c)
- [target/arm/tcg/translate-sve.c](target/arm/tcg/translate-sve.c)
- [target/arm/tcg/translate-vfp.c](target/arm/tcg/translate-vfp.c)
- [target/arm/tcg/translate.c](target/arm/tcg/translate.c)
- [target/arm/tcg/translate.h](target/arm/tcg/translate.h)
- [target/arm/tcg/vec_helper.c](target/arm/tcg/vec_helper.c)
- [target/arm/tcg/vec_internal.h](target/arm/tcg/vec_internal.h)
- [target/arm/tcg/vfp.decode](target/arm/tcg/vfp.decode)
- [target/arm/trace-events](target/arm/trace-events)
- [target/arm/vfp_helper.c](target/arm/vfp_helper.c)
- [tests/tcg/aarch64/sme-smopa-1.c](tests/tcg/aarch64/sme-smopa-1.c)
- [tests/tcg/aarch64/sme-smopa-2.c](tests/tcg/aarch64/sme-smopa-2.c)

</details>



This page documents the implementation of the ARM and AArch64 CPU targets within QEMU. It covers the core CPU state, instruction translation via TCG, the system register framework, memory management (page table walking), and architecture-specific peripherals like the M-profile NVIC.

## Core CPU Architecture

The ARM target supports a wide range of profiles, including A-profile (Application), R-profile (Real-time), and M-profile (Microcontroller). The state of an ARM CPU is encapsulated in the `ARMCPU` object, with the execution context residing in `CPUARMState`.

### CPU State (`CPUARMState`)
The `CPUARMState` structure contains the architectural state for both AArch32 and AArch64:
*   **General Purpose Registers**: `regs[16]` for AArch32 (where `regs[15]` is the PC) and `xregs[32]` for AArch64 [target/arm/cpu.h:54-100]().
*   **Vector Registers**: `vfp.regs[]` stores the floating-point and SIMD state. For AArch64 SVE, this is extended via `ARMVectorReg` which supports up to 2048-bit vectors [target/arm/cpu.h:179-181]().
*   **System Registers**: Most system registers (CP15 for AArch32, EL1-3 for AArch64) are managed via a hash table of `ARMCPRegInfo` structures [target/arm/cpu.c:50-51]().

### Translation Block Flags (`TBFlags`)
QEMU uses cached flags to determine the state of the CPU at the start of a Translation Block (TB). These include the current Exception Level (EL), security state (Secure/Non-Secure), and enabled features like PAuth or MTE [target/arm/cpu.h:196-199]().

**Sources:** [target/arm/cpu.h:38-201](), [target/arm/cpu.c:54-78]()

---

## Instruction Translation (TCG)

ARM instructions are translated into TCG ops using a decodetree-based pipeline. AArch32 and AArch64 have distinct translators.

### AArch64 Translation
The AArch64 translator is primarily implemented in `translate-a64.c`. It uses the `a64.decode` file to generate the decoder [target/arm/tcg/translate-a64.c:75-76]().
*   **Global Variables**: `cpu_X[32]` and `cpu_pc` map TCG globals to the CPU state [target/arm/tcg/translate-a64.c:29-31]().
*   **PC Management**: In AArch64, the PC is updated via `gen_a64_update_pc`, which handles PC-relative addressing if `CF_PCREL` is enabled [target/arm/tcg/translate-a64.c:170-184]().

### AArch32 Translation
AArch32 translation (ARM and Thumb modes) is handled in `translate.c`. It manages the complex mapping of registers (e.g., banked registers for different modes) and the IT (If-Then) block state for Thumb.

### SIMD and Vector Extensions
*   **Neon/VFP**: Implemented via helpers in `vfp_helper.c` and `translate-neon.c`.
*   **SVE/SME**: Scalable Vector Extensions use a specific translation file `translate-sve.c` and vector helpers in `vec_helper.c`.

### Translation Data Flow
| Component | File | Responsibility |
| :--- | :--- | :--- |
| **Decoder** | `a64.decode` | Defines instruction patterns and formats [target/arm/tcg/a64.decode:1-42]() |
| **Translator** | `translate-a64.c` | Logic to convert guest insns to TCG ops [target/arm/tcg/translate-a64.c:1-28]() |
| **Helpers** | `helper.h` | Prototypes for complex C functions called by TCG [target/arm/helper.h:1-60]() |

**Sources:** [target/arm/tcg/translate-a64.c:29-105](), [target/arm/tcg/a64.decode:1-170](), [target/arm/helper.h:1-110]()

---

## System Register Framework (`ARMCPRegInfo`)

ARM system registers are not hard-coded into the translator. Instead, they are defined in tables and registered at runtime.

### Registration and Access
Registers are defined using `ARMCPRegInfo` structs which specify:
*   **Access functions**: `readfn` and `writefn` for architectural behavior [target/arm/helper.c:71-73]().
*   **Raw accessors**: `raw_readfn` and `raw_writefn` used for migration and KVM synchronization [target/arm/helper.c:69-90]().
*   **State mapping**: `fieldoffset` points to the location of the register value within `CPUARMState` [target/arm/helper.c:59-62]().

### Register Synchronization
For KVM acceleration, QEMU synchronizes the internal `cp_regs` hash table with the kernel's register list using `write_cpustate_to_list` and `write_list_to_cpustate` [target/arm/helper.c:120-195]().

**System Register Data Flow**
```mermaid
graph TD
    subgraph "CPUARMState (env)"
        REG_VAL["Register Field (e.g. env->cp15.sctlr_el1)"]
    end

    subgraph "CPReg Table (GHashTable)"
        RI["ARMCPRegInfo struct"]
    end

    TCG["TCG Translator"] -- "lookup_cp_reg" --> RI
    RI -- "fieldoffset" --> REG_VAL
    KVM["KVM ioctl"] -- "write_list_to_cpustate" --> RI
    RI -- "writefn / raw_write" --> REG_VAL
```
**Sources:** [target/arm/helper.c:39-208](), [target/arm/cpregs.h]()

---

## Memory Management and Page Table Walking

The ARM Page Table Walker (PTW) in `ptw.c` handles the translation of Virtual Addresses (VA) to Physical Addresses (PA) according to the ARM ARM.

### Translation Regimes
The PTW supports multiple regimes defined by `ARMMMUIdx`. These include:
*   **Stage 1**: VA to IPA (Intermediate Physical Address).
*   **Stage 2**: IPA to PA (used for virtualization).
*   **Combined**: Stage 1 + 2 translation [target/arm/ptw.c:147-160]().

### Key Functions
*   **`get_phys_addr`**: The main entry point for address translation. It selects the correct walk logic based on the `mmu_idx` [target/arm/ptw.c:76-86]().
*   **`ptw_idx_for_stage_2`**: Determines which physical MMU index to use for stage 2 descriptor loads, accounting for security state (Secure vs Non-Secure IPA) [target/arm/ptw.c:173-205]().

**Sources:** [target/arm/ptw.c:23-213]()

---

## M-Profile and NVIC

The Nested Vectored Interrupt Controller (NVIC) is a core peripheral for M-profile CPUs, implemented in `armv7m_nvic.c`.

### Exception Handling
The NVIC manages exception priorities and preemption. It is tightly coupled with the CPU core; when an interrupt is taken, the NVIC communicates with the CPU to trigger an exception entry sequence.
*   **Priority Calculation**: `nvic_gprio_mask` and `exc_group_prio` calculate effective priorities considering Group Priority and Subpriority [hw/intc/armv7m_nvic.c:166-222]().
*   **State Management**: The `NVICState` structure tracks the pending, active, and enabled state of all exceptions [hw/intc/armv7m_nvic.c:31-54]().

**NVIC to CPU Interaction**
```mermaid
graph LR
    subgraph "NVIC (armv7m_nvic.c)"
        PEND["vectpending"]
        PRIO["vectpending_prio"]
    end

    subgraph "CPU (cpu.c)"
        INT_REQ["cs->interrupt_request"]
        EXCP["EXCP_IRQ / EXCP_FIQ"]
    end

    PEND -- "Update" --> INT_REQ
    INT_REQ -- "arm_cpu_has_work" --> EXCP
    PRIO -- "nvic_pending_prio()" --> EXCP
```
**Sources:** [hw/intc/armv7m_nvic.c:31-223](), [target/arm/cpu.c:132-142]()

---

## Accelerators and Debugging

### KVM Acceleration
KVM support for ARM is located in `target/arm/kvm.c`.
*   **VCPU Initialization**: `kvm_arm_vcpu_init` uses the `KVM_ARM_VCPU_INIT` ioctl to set up the guest CPU type and features [target/arm/kvm.c:76-84]().
*   **Host Feature Probing**: `kvm_arm_get_host_cpu_features` queries the host kernel to determine the capabilities of the physical CPU [target/arm/kvm.c:249-258]().

### GDB Integration
The ARM target provides XML register descriptions to GDB via the `gdbstub`.
*   **Dynamic Features**: Registers that depend on the CPU configuration (like SVE or custom CP regs) are described using `DynamicGDBFeatureInfo` [target/arm/cpu.h:132-139]().

**Sources:** [target/arm/kvm.c:1-258](), [target/arm/cpu.h:124-140]()

---

# Page: x86 / x86-64 Target

# x86 / x86-64 Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/kvm/kvm-all.c](accel/kvm/kvm-all.c)
- [accel/kvm/kvm-cpus.h](accel/kvm/kvm-cpus.h)
- [accel/kvm/meson.build](accel/kvm/meson.build)
- [accel/kvm/trace-events](accel/kvm/trace-events)
- [accel/stubs/kvm-stub.c](accel/stubs/kvm-stub.c)
- [docs/system/i386/hyperv.rst](docs/system/i386/hyperv.rst)
- [hw/core/machine-hmp-cmds.c](hw/core/machine-hmp-cmds.c)
- [hw/core/machine-qmp-cmds.c](hw/core/machine-qmp-cmds.c)
- [hw/i386/kvm/clock.c](hw/i386/kvm/clock.c)
- [hw/i386/sgx-epc.c](hw/i386/sgx-epc.c)
- [hw/i386/sgx-stub.c](hw/i386/sgx-stub.c)
- [hw/i386/sgx.c](hw/i386/sgx.c)
- [include/hw/core/accel-cpu.h](include/hw/core/accel-cpu.h)
- [include/hw/i386/sgx-epc.h](include/hw/i386/sgx-epc.h)
- [include/qemu/accel.h](include/qemu/accel.h)
- [include/sysemu/kvm.h](include/sysemu/kvm.h)
- [include/sysemu/kvm_int.h](include/sysemu/kvm_int.h)
- [net/stream.c](net/stream.c)
- [qapi/block.json](qapi/block.json)
- [qapi/char.json](qapi/char.json)
- [qapi/machine.json](qapi/machine.json)
- [qapi/misc-target.json](qapi/misc-target.json)
- [qapi/misc.json](qapi/misc.json)
- [qapi/net.json](qapi/net.json)
- [qapi/qdev.json](qapi/qdev.json)
- [qapi/qom.json](qapi/qom.json)
- [qapi/run-state.json](qapi/run-state.json)
- [qapi/ui.json](qapi/ui.json)
- [target/i386/confidential-guest.c](target/i386/confidential-guest.c)
- [target/i386/confidential-guest.h](target/i386/confidential-guest.h)
- [target/i386/cpu-apic.c](target/i386/cpu-apic.c)
- [target/i386/cpu-sysemu.c](target/i386/cpu-sysemu.c)
- [target/i386/cpu.c](target/i386/cpu.c)
- [target/i386/cpu.h](target/i386/cpu.h)
- [target/i386/helper.c](target/i386/helper.c)
- [target/i386/helper.h](target/i386/helper.h)
- [target/i386/host-cpu.c](target/i386/host-cpu.c)
- [target/i386/host-cpu.h](target/i386/host-cpu.h)
- [target/i386/hvf/hvf-cpu.c](target/i386/hvf/hvf-cpu.c)
- [target/i386/kvm/hyperv-proto.h](target/i386/kvm/hyperv-proto.h)
- [target/i386/kvm/kvm-cpu.c](target/i386/kvm/kvm-cpu.c)
- [target/i386/kvm/kvm.c](target/i386/kvm/kvm.c)
- [target/i386/kvm/kvm_i386.h](target/i386/kvm/kvm_i386.h)
- [target/i386/kvm/meson.build](target/i386/kvm/meson.build)
- [target/i386/machine.c](target/i386/machine.c)
- [target/i386/meson.build](target/i386/meson.build)
- [target/i386/monitor.c](target/i386/monitor.c)
- [target/i386/ops_sse.h](target/i386/ops_sse.h)
- [target/i386/sev-sysemu-stub.c](target/i386/sev-sysemu-stub.c)
- [target/i386/sev.c](target/i386/sev.c)
- [target/i386/sev.h](target/i386/sev.h)
- [target/i386/svm.h](target/i386/svm.h)
- [target/i386/tcg/bpt_helper.c](target/i386/tcg/bpt_helper.c)
- [target/i386/tcg/cc_helper.c](target/i386/tcg/cc_helper.c)
- [target/i386/tcg/cc_helper_template.h.inc](target/i386/tcg/cc_helper_template.h.inc)
- [target/i386/tcg/decode-new.c.inc](target/i386/tcg/decode-new.c.inc)
- [target/i386/tcg/decode-new.h](target/i386/tcg/decode-new.h)
- [target/i386/tcg/emit.c.inc](target/i386/tcg/emit.c.inc)
- [target/i386/tcg/excp_helper.c](target/i386/tcg/excp_helper.c)
- [target/i386/tcg/helper-tcg.h](target/i386/tcg/helper-tcg.h)
- [target/i386/tcg/int_helper.c](target/i386/tcg/int_helper.c)
- [target/i386/tcg/misc_helper.c](target/i386/tcg/misc_helper.c)
- [target/i386/tcg/seg_helper.c](target/i386/tcg/seg_helper.c)
- [target/i386/tcg/sysemu/bpt_helper.c](target/i386/tcg/sysemu/bpt_helper.c)
- [target/i386/tcg/sysemu/excp_helper.c](target/i386/tcg/sysemu/excp_helper.c)
- [target/i386/tcg/sysemu/misc_helper.c](target/i386/tcg/sysemu/misc_helper.c)
- [target/i386/tcg/sysemu/seg_helper.c](target/i386/tcg/sysemu/seg_helper.c)
- [target/i386/tcg/sysemu/svm_helper.c](target/i386/tcg/sysemu/svm_helper.c)
- [target/i386/tcg/tcg-cpu.c](target/i386/tcg/tcg-cpu.c)
- [target/i386/tcg/translate.c](target/i386/tcg/translate.c)
- [target/i386/tcg/user/excp_helper.c](target/i386/tcg/user/excp_helper.c)
- [target/i386/trace-events](target/i386/trace-events)
- [tests/qtest/netdev-socket.c](tests/qtest/netdev-socket.c)
- [tests/tcg/i386/test-avx.c](tests/tcg/i386/test-avx.c)
- [tests/tcg/i386/test-avx.py](tests/tcg/i386/test-avx.py)
- [tests/tcg/i386/test-i386-fbstp.c](tests/tcg/i386/test-i386-fbstp.c)
- [tests/tcg/i386/test-i386-fpatan.c](tests/tcg/i386/test-i386-fpatan.c)
- [tests/tcg/i386/test-i386-fscale.c](tests/tcg/i386/test-i386-fscale.c)
- [tests/tcg/i386/test-i386-fyl2x.c](tests/tcg/i386/test-i386-fyl2x.c)
- [tests/tcg/x86_64/test-2175.c](tests/tcg/x86_64/test-2175.c)

</details>



The x86 target in QEMU provides full system and user-mode emulation for 32-bit (i386) and 64-bit (x86_64) architectures. It supports multiple acceleration backends, including TCG (Tiny Code Generator) for software emulation and KVM (Kernel-based Virtual Machine) for hardware-assisted virtualization. The implementation covers a vast array of CPUID features, instruction set extensions (SSE, AVX, etc.), and complex architectural features like segmentation, system management mode (SMM), and AMD SEV.

## Architectural State and CPU Models

The core state of an x86 CPU is encapsulated in the `CPUX86State` structure. This includes general-purpose registers, segment registers, EFLAGS, control registers, and floating-point/vector registers.

### Key Data Structures
*   **`CPUX86State`**: Defined in `target/i386/cpu.h`, this contains the architectural state, including the standard GPRs (`R_EAX` to `R_R15`), segment registers (`X86Seg`), and the `xmm_regs` for SSE/AVX state [target/i386/cpu.h:49-201]().
*   **`X86CPU`**: The QOM object representing the CPU, which contains the `CPUX86State` as its `env` field [target/i386/cpu.h:2038-2060]().
*   **CPUID Features**: Feature flags are managed through extensive arrays and bitmasks to match physical hardware capabilities [target/i386/cpu.c:640-1500]().

### Code Entity Mapping: CPU State
The following diagram maps the high-level x86 architectural concepts to their specific C structures and definitions.

Title: x86 CPU State Mapping
```mermaid
graph TD
    subgraph "Architectural State"
        GPRs["General Purpose Registers (GPRs)"]
        SegRegs["Segment Registers"]
        FPU_SSE["FPU / SSE / AVX State"]
        Flags["EFLAGS / HFLAGS"]
    end

    subgraph "Code Entities (target/i386/)"
        CPUX86State["struct CPUX86State"]
        X86CPU["struct X86CPU (QOM)"]
        RegEnum["enum R_EAX, R_ECX..."]
        SegEnum["enum X86Seg"]
    end

    X86CPU -->|contains| CPUX86State
    CPUX86State -->|regs| RegEnum
    CPUX86State -->|segs| SegEnum
    GPRs -.-> RegEnum
    SegRegs -.-> SegEnum
    FPU_SSE -.-> CPUX86State
    Flags -.-> CPUX86State
```
Sources: [target/i386/cpu.h:49-86](), [target/i386/cpu.h:2038-2060]()

## TCG Translation Pipeline

The x86 TCG frontend translates x86 instructions into TCG Intermediate Representation (IR). Recently, a "new-style" decoder was introduced to handle the complexity of AVX and modern extensions more cleanly.

### Instruction Decoding and Emission
*   **Decoder (`decode-new.c.inc`)**: Uses tables derived from the Intel SDM to parse opcodes, prefixes (REX, VEX, EVEX), and operands [target/i386/tcg/decode-new.c.inc:22-132]().
*   **Emitter (`emit.c.inc`)**: Contains the `gen_*` functions that generate TCG ops for specific instructions [target/i386/tcg/emit.c.inc:1-100]().
*   **Translation Loop**: The main entry point is `i386_tr_translate_insn` in `target/i386/tcg/translate.c`, which coordinates the decoder and emitter [target/i386/tcg/translate.c:1-146]().

### Vector Extensions (SSE/AVX)
Complex vector instructions are often implemented via helpers in `target/i386/ops_sse.h`. These helpers use C macros to generate specialized functions for different operand sizes (8-bit to 64-bit elements) and vector lengths [target/i386/ops_sse.h:1-100]().

Sources: [target/i386/tcg/translate.c:1-146](), [target/i386/tcg/decode-new.c.inc:1-132](), [target/i386/tcg/emit.c.inc:1-102]()

## KVM Acceleration

KVM support allows QEMU to execute guest code directly on the host CPU using hardware virtualization extensions (VT-x or AMD-V).

### Initialization and Execution
*   **`kvm_arch_init_vcpu`**: Sets up the VCPU in the kernel, including CPUID configuration and MSR initialization [target/i386/kvm/kvm.c:2000-2200]().
*   **`kvm_get_sregs` / `kvm_put_sregs`**: Synchronizes special registers (segment descriptors, control registers) between QEMU and the kernel [target/i386/kvm/kvm.c:2500-2700]().
*   **MSR Handling**: QEMU manages a list of supported Model Specific Registers (MSRs) and filters them based on the guest's CPU model [target/i386/kvm/kvm.c:100-190]().

### Acceleration Data Flow
Title: KVM Acceleration Flow
```mermaid
sequenceDiagram
    participant Q as QEMU (User Space)
    participant K as KVM Kernel Module
    participant H as Host CPU (VT-x/AMD-V)

    Q->>K: kvm_vcpu_ioctl(KVM_RUN)
    K->>H: VMLAUNCH / VMRUN
    Note over H: Guest Execution
    H->>K: VMEXIT (e.g. IO, EPT violation)
    K->>Q: Return from ioctl
    Q->>Q: Handle Exit (e.g. emulate PIO)
```
Sources: [target/i386/kvm/kvm.c:4000-4500](), [accel/kvm/kvm-all.c:1-100]()

## Segmentation and Exception Handling

The x86 architecture features complex segmentation and exception logic, which requires significant helper code in QEMU.

*   **Segmentation**: `target/i386/tcg/seg_helper.c` implements the logic for loading segment descriptors, checking permissions (CPL/DPL), and switching stacks during task gates or call gates [target/i386/tcg/seg_helper.c:1-500]().
*   **Exceptions**: `target/i386/tcg/sysemu/excp_helper.c` handles the delivery of interrupts and exceptions, including the IDT lookup and gate descriptor processing [target/i386/tcg/sysemu/excp_helper.c:1-200]().
*   **SVM/VMX Support**: QEMU provides helpers to emulate nested virtualization, specifically AMD's SVM in `target/i386/tcg/sysemu/svm_helper.c` [target/i386/tcg/sysemu/svm_helper.c:1-100]().

Sources: [target/i386/tcg/seg_helper.c:1-100](), [target/i386/tcg/sysemu/excp_helper.c:1-100]()

## Confidential Computing: AMD SEV

QEMU supports AMD Secure Encrypted Virtualization (SEV), which protects guest memory from the hypervisor.

*   **`SevGuestState`**: A QOM object that maintains the state of an SEV-enabled guest, including the encryption context and firmware handles [target/i386/sev.c:138-148]().
*   **Launch Flow**:
    1.  `sev_kvm_init`: Initializes the SEV context in KVM [target/i386/sev.c:900-1000]().
    2.  `sev_launch_start`: Begins the measurement process [target/i386/sev.c:122]().
    3.  `sev_launch_update_data`: Encrypts guest memory regions [target/i386/sev.c:124]().
    4.  `sev_launch_finish`: Finalizes the measurement and transitions the guest to a runnable state [target/i386/sev.c:123]().

### SEV Components
| Component | Role | File |
| :--- | :--- | :--- |
| `SevCommonState` | Base class for SEV and SEV-SNP | `target/i386/sev.c` [91-112]() |
| `sev_fd` | File descriptor for `/dev/sev` | `target/i386/sev.c` [106]() |
| `kvm_type` | KVM VM type (SEV vs SEV-ES vs SNP) | `target/i386/kvm/kvm.c` [192-198]() |

Sources: [target/i386/sev.c:45-180](), [target/i386/kvm/kvm.c:218-236]()

---

# Page: PowerPC Target and sPAPR Machine

# PowerPC Target and sPAPR Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/char/spapr_vty.c](hw/char/spapr_vty.c)
- [hw/intc/pnv_xive.c](hw/intc/pnv_xive.c)
- [hw/intc/pnv_xive2.c](hw/intc/pnv_xive2.c)
- [hw/intc/pnv_xive2_regs.h](hw/intc/pnv_xive2_regs.h)
- [hw/intc/spapr_xive.c](hw/intc/spapr_xive.c)
- [hw/intc/spapr_xive_kvm.c](hw/intc/spapr_xive_kvm.c)
- [hw/intc/xics.c](hw/intc/xics.c)
- [hw/intc/xics_kvm.c](hw/intc/xics_kvm.c)
- [hw/intc/xics_spapr.c](hw/intc/xics_spapr.c)
- [hw/intc/xive.c](hw/intc/xive.c)
- [hw/intc/xive2.c](hw/intc/xive2.c)
- [hw/net/spapr_llan.c](hw/net/spapr_llan.c)
- [hw/nvram/spapr_nvram.c](hw/nvram/spapr_nvram.c)
- [hw/pci-host/pnv_phb.c](hw/pci-host/pnv_phb.c)
- [hw/pci-host/pnv_phb.h](hw/pci-host/pnv_phb.h)
- [hw/pci-host/pnv_phb3.c](hw/pci-host/pnv_phb3.c)
- [hw/pci-host/pnv_phb3_msi.c](hw/pci-host/pnv_phb3_msi.c)
- [hw/pci-host/pnv_phb3_pbcq.c](hw/pci-host/pnv_phb3_pbcq.c)
- [hw/pci-host/pnv_phb4.c](hw/pci-host/pnv_phb4.c)
- [hw/pci-host/pnv_phb4_pec.c](hw/pci-host/pnv_phb4_pec.c)
- [hw/ppc/pnv.c](hw/ppc/pnv.c)
- [hw/ppc/pnv_adu.c](hw/ppc/pnv_adu.c)
- [hw/ppc/pnv_chiptod.c](hw/ppc/pnv_chiptod.c)
- [hw/ppc/pnv_core.c](hw/ppc/pnv_core.c)
- [hw/ppc/pnv_homer.c](hw/ppc/pnv_homer.c)
- [hw/ppc/pnv_lpc.c](hw/ppc/pnv_lpc.c)
- [hw/ppc/pnv_occ.c](hw/ppc/pnv_occ.c)
- [hw/ppc/pnv_pnor.c](hw/ppc/pnv_pnor.c)
- [hw/ppc/pnv_psi.c](hw/ppc/pnv_psi.c)
- [hw/ppc/pnv_sbe.c](hw/ppc/pnv_sbe.c)
- [hw/ppc/pnv_xscom.c](hw/ppc/pnv_xscom.c)
- [hw/ppc/prep_systemio.c](hw/ppc/prep_systemio.c)
- [hw/ppc/spapr.c](hw/ppc/spapr.c)
- [hw/ppc/spapr_caps.c](hw/ppc/spapr_caps.c)
- [hw/ppc/spapr_cpu_core.c](hw/ppc/spapr_cpu_core.c)
- [hw/ppc/spapr_drc.c](hw/ppc/spapr_drc.c)
- [hw/ppc/spapr_events.c](hw/ppc/spapr_events.c)
- [hw/ppc/spapr_hcall.c](hw/ppc/spapr_hcall.c)
- [hw/ppc/spapr_iommu.c](hw/ppc/spapr_iommu.c)
- [hw/ppc/spapr_irq.c](hw/ppc/spapr_irq.c)
- [hw/ppc/spapr_numa.c](hw/ppc/spapr_numa.c)
- [hw/ppc/spapr_nvdimm.c](hw/ppc/spapr_nvdimm.c)
- [hw/ppc/spapr_ovec.c](hw/ppc/spapr_ovec.c)
- [hw/ppc/spapr_pci.c](hw/ppc/spapr_pci.c)
- [hw/ppc/spapr_pci_vfio.c](hw/ppc/spapr_pci_vfio.c)
- [hw/ppc/spapr_rtas.c](hw/ppc/spapr_rtas.c)
- [hw/ppc/spapr_vhyp_mmu.c](hw/ppc/spapr_vhyp_mmu.c)
- [hw/ppc/spapr_vio.c](hw/ppc/spapr_vio.c)
- [hw/ppc/trace-events](hw/ppc/trace-events)
- [include/hw/pci-host/pnv_phb3.h](include/hw/pci-host/pnv_phb3.h)
- [include/hw/pci-host/pnv_phb4.h](include/hw/pci-host/pnv_phb4.h)
- [include/hw/pci-host/pnv_phb4_regs.h](include/hw/pci-host/pnv_phb4_regs.h)
- [include/hw/pci-host/spapr.h](include/hw/pci-host/spapr.h)
- [include/hw/ppc/openpic_kvm.h](include/hw/ppc/openpic_kvm.h)
- [include/hw/ppc/pnv.h](include/hw/ppc/pnv.h)
- [include/hw/ppc/pnv_adu.h](include/hw/ppc/pnv_adu.h)
- [include/hw/ppc/pnv_chip.h](include/hw/ppc/pnv_chip.h)
- [include/hw/ppc/pnv_chiptod.h](include/hw/ppc/pnv_chiptod.h)
- [include/hw/ppc/pnv_core.h](include/hw/ppc/pnv_core.h)
- [include/hw/ppc/pnv_homer.h](include/hw/ppc/pnv_homer.h)
- [include/hw/ppc/pnv_lpc.h](include/hw/ppc/pnv_lpc.h)
- [include/hw/ppc/pnv_occ.h](include/hw/ppc/pnv_occ.h)
- [include/hw/ppc/pnv_pnor.h](include/hw/ppc/pnv_pnor.h)
- [include/hw/ppc/pnv_psi.h](include/hw/ppc/pnv_psi.h)
- [include/hw/ppc/pnv_sbe.h](include/hw/ppc/pnv_sbe.h)
- [include/hw/ppc/pnv_xive.h](include/hw/ppc/pnv_xive.h)
- [include/hw/ppc/pnv_xscom.h](include/hw/ppc/pnv_xscom.h)
- [include/hw/ppc/spapr.h](include/hw/ppc/spapr.h)
- [include/hw/ppc/spapr_cpu_core.h](include/hw/ppc/spapr_cpu_core.h)
- [include/hw/ppc/spapr_drc.h](include/hw/ppc/spapr_drc.h)
- [include/hw/ppc/spapr_irq.h](include/hw/ppc/spapr_irq.h)
- [include/hw/ppc/spapr_numa.h](include/hw/ppc/spapr_numa.h)
- [include/hw/ppc/spapr_nvdimm.h](include/hw/ppc/spapr_nvdimm.h)
- [include/hw/ppc/spapr_ovec.h](include/hw/ppc/spapr_ovec.h)
- [include/hw/ppc/spapr_vio.h](include/hw/ppc/spapr_vio.h)
- [include/hw/ppc/spapr_xive.h](include/hw/ppc/spapr_xive.h)
- [include/hw/ppc/xics.h](include/hw/ppc/xics.h)
- [include/hw/ppc/xics_spapr.h](include/hw/ppc/xics_spapr.h)
- [include/hw/ppc/xive.h](include/hw/ppc/xive.h)
- [include/hw/ppc/xive2.h](include/hw/ppc/xive2.h)
- [include/hw/ppc/xive2_regs.h](include/hw/ppc/xive2_regs.h)
- [include/hw/ppc/xive_regs.h](include/hw/ppc/xive_regs.h)
- [include/sysemu/dma.h](include/sysemu/dma.h)
- [target/ppc/compat.c](target/ppc/compat.c)
- [target/ppc/cpu-models.c](target/ppc/cpu-models.c)
- [target/ppc/cpu-models.h](target/ppc/cpu-models.h)
- [target/ppc/cpu-qom.h](target/ppc/cpu-qom.h)
- [target/ppc/cpu.h](target/ppc/cpu.h)
- [target/ppc/cpu_init.c](target/ppc/cpu_init.c)
- [target/ppc/cpu_init.h](target/ppc/cpu_init.h)
- [target/ppc/dfp_helper.c](target/ppc/dfp_helper.c)
- [target/ppc/excp_helper.c](target/ppc/excp_helper.c)
- [target/ppc/fpu_helper.c](target/ppc/fpu_helper.c)
- [target/ppc/helper.h](target/ppc/helper.h)
- [target/ppc/helper_regs.c](target/ppc/helper_regs.c)
- [target/ppc/insn32.decode](target/ppc/insn32.decode)
- [target/ppc/insn64.decode](target/ppc/insn64.decode)
- [target/ppc/int_helper.c](target/ppc/int_helper.c)
- [target/ppc/internal.h](target/ppc/internal.h)
- [target/ppc/kvm.c](target/ppc/kvm.c)
- [target/ppc/kvm_ppc.h](target/ppc/kvm_ppc.h)
- [target/ppc/machine.c](target/ppc/machine.c)
- [target/ppc/mem_helper.c](target/ppc/mem_helper.c)
- [target/ppc/meson.build](target/ppc/meson.build)
- [target/ppc/misc_helper.c](target/ppc/misc_helper.c)
- [target/ppc/mmu-book3s-v3.c](target/ppc/mmu-book3s-v3.c)
- [target/ppc/mmu-book3s-v3.h](target/ppc/mmu-book3s-v3.h)
- [target/ppc/mmu-hash32.c](target/ppc/mmu-hash32.c)
- [target/ppc/mmu-hash32.h](target/ppc/mmu-hash32.h)
- [target/ppc/mmu-hash64.c](target/ppc/mmu-hash64.c)
- [target/ppc/mmu-hash64.h](target/ppc/mmu-hash64.h)
- [target/ppc/mmu-radix64.c](target/ppc/mmu-radix64.c)
- [target/ppc/mmu-radix64.h](target/ppc/mmu-radix64.h)
- [target/ppc/mmu_common.c](target/ppc/mmu_common.c)
- [target/ppc/mmu_helper.c](target/ppc/mmu_helper.c)
- [target/ppc/power8-pmu-regs.c.inc](target/ppc/power8-pmu-regs.c.inc)
- [target/ppc/power8-pmu.c](target/ppc/power8-pmu.c)
- [target/ppc/power8-pmu.h](target/ppc/power8-pmu.h)
- [target/ppc/ppc-qmp-cmds.c](target/ppc/ppc-qmp-cmds.c)
- [target/ppc/spr_common.h](target/ppc/spr_common.h)
- [target/ppc/timebase_helper.c](target/ppc/timebase_helper.c)
- [target/ppc/translate.c](target/ppc/translate.c)
- [target/ppc/translate/branch-impl.c.inc](target/ppc/translate/branch-impl.c.inc)
- [target/ppc/translate/dfp-impl.c.inc](target/ppc/translate/dfp-impl.c.inc)
- [target/ppc/translate/fixedpoint-impl.c.inc](target/ppc/translate/fixedpoint-impl.c.inc)
- [target/ppc/translate/fp-impl.c.inc](target/ppc/translate/fp-impl.c.inc)
- [target/ppc/translate/fp-ops.c.inc](target/ppc/translate/fp-ops.c.inc)
- [target/ppc/translate/spe-impl.c.inc](target/ppc/translate/spe-impl.c.inc)
- [target/ppc/translate/storage-ctrl-impl.c.inc](target/ppc/translate/storage-ctrl-impl.c.inc)
- [target/ppc/translate/vmx-impl.c.inc](target/ppc/translate/vmx-impl.c.inc)
- [target/ppc/translate/vmx-ops.c.inc](target/ppc/translate/vmx-ops.c.inc)
- [target/ppc/translate/vsx-impl.c.inc](target/ppc/translate/vsx-impl.c.inc)
- [target/ppc/translate/vsx-ops.c.inc](target/ppc/translate/vsx-ops.c.inc)

</details>



This page documents the emulation of the PowerPC architecture within QEMU, focusing on the core CPU translation, the sPAPR (pSeries) virtualized machine environment, and the PowerNV (Power Native) bare-metal machine model.

## 1. PowerPC CPU Target

The PowerPC target supports a wide range of 32-bit and 64-bit implementations. The core of the emulation resides in the instruction translation engine and the management of CPU state.

### 1.1 CPU State and Initialization
The CPU state is encapsulated in the `CPUPPCState` structure (often referred to as `env`). This includes General Purpose Registers (GPRs), Floating Point Registers (FPRs), Special Purpose Registers (SPRs), and the Machine State Register (MSR) [target/ppc/cpu.h:1200-1300]().

CPU models are initialized via `ppc_cpu_initfn`, which sets up the specific SPRs and features for the target processor type [target/ppc/cpu_init.c:55-100]().

### 1.2 Instruction Translation (TCG)
QEMU uses the Tiny Code Generator (TCG) to translate PowerPC instructions into host code.
*   **Decoder:** The modern PowerPC frontend uses a decodetree-based approach defined in `insn32.decode` [target/ppc/insn32.decode:1-100]().
*   **Translation Loop:** `ppc_tr_translate_insn` fetches instructions and dispatches them to specific translation helpers [target/ppc/translate.c:6000-6100]().
*   **Vector/VSX Support:** High-performance vector operations (Altivec/VMX and VSX) are implemented using TCG global vectors and helper functions [target/ppc/translate/vmx-impl.c.inc:1-50](), [target/ppc/translate/vsx-impl.c.inc:1-50]().

### 1.3 Memory Management (MMU)
PowerPC supports several MMU models, including Hash Page Tables (HPT) and Radix Tree translation.
*   **Hash MMU:** Implemented in `mmu-hash64.c` and `mmu-hash32.c`. It uses a Page Table Entry Group (PTEG) search mechanism [target/ppc/mmu-hash64.c:300-450]().
*   **Radix MMU:** Supported on POWER9 and later, implemented in `mmu-radix64.c` [target/ppc/mmu-radix64.c:1-100]().
*   **SoftMMU Integration:** The `ppc_cpu_tlb_fill` function handles TLB misses by walking the guest page tables [target/ppc/mmu_helper.c:1000-1100]().

### 1.4 Exception Handling
Exceptions are managed by `powerpc_excp`, which determines the vector address based on the exception type (e.g., `POWERPC_EXCP_DSI`, `POWERPC_EXCP_ISI`) and the current CPU state [target/ppc/excp_helper.c:400-600]().

**Sources:** [target/ppc/cpu.h](), [target/ppc/translate.c](), [target/ppc/cpu_init.c](), [target/ppc/excp_helper.c](), [target/ppc/insn32.decode]().

---

## 2. sPAPR Machine (pSeries)

The `spapr` machine (TYPE_SPAPR_MACHINE) emulates a logical partition (LPAR) running on a hypervisor. It relies on Hypercalls (H-calls) and the Run-Time Abstraction Services (RTAS) for OS-to-hypervisor communication.

### 2.1 Hypercalls and RTAS
Hypercalls are the primary mechanism for the guest to request services from QEMU (acting as the Phyp hypervisor).
*   **Dispatch:** H-calls are handled in `spapr_hypercall` [hw/ppc/spapr_hcall.c:1500-1600]().
*   **RTAS:** RTAS calls are dispatched via `spapr_rtas_call` and handle platform-specific tasks like sensor reading or PCI configuration [hw/ppc/spapr_rtas.c:1-100]().

### 2.2 VIO Bus and IOMMU
The sPAPR machine uses a specialized virtual I/O bus (`SpaprVioBus`).
*   **VIO Devices:** Includes `spapr-vlan`, `spapr-vscsi`, and `spapr-vty` [hw/ppc/spapr_vio.c:1-100]().
*   **TCE IOMMU:** Translation Control Entries (TCE) provide IOMMU functionality for both VIO and PCI devices, managed in `spapr_iommu.c` [hw/ppc/spapr_iommu.c:1-150]().

### 2.3 Dynamic Reconfiguration (DRC)
sPAPR supports hotplugging of CPUs, Memory, and PCI host bridges via the DRC mechanism.
*   **DRC State:** Managed by `SpaprDrc` objects which track the transition between "Unisolated" and "Configured" states [hw/ppc/spapr_drc.c:1-200]().

### 2.4 Diagram: sPAPR Hypercall Data Flow
The following diagram illustrates how a guest instruction triggers a Hypercall handled by the QEMU sPAPR engine.

Title: sPAPR Hypercall Execution Flow
```mermaid
graph TD
    subgraph "Guest Space"
        G_INST["Guest Instruction (sc 1)"]
    end

    subgraph "CPU Core (target/ppc/)"
        EXCP_H["powerpc_excp()"]
        H_CALL_DISP["helper_regs.c: hreg_compute_hflags()"]
    end

    subgraph "sPAPR Engine (hw/ppc/)"
        SPAPR_HC["spapr_hcall.c: spapr_hypercall()"]
        HC_TABLE["Hypercall Handler Table"]
        H_PUT_TCE["h_put_tce() handler"]
    end

    G_INST -->|"Raise Exception"| EXCP_H
    EXCP_H -->|"H-call Exception"| SPAPR_HC
    SPAPR_HC --> HC_TABLE
    HC_TABLE --> H_PUT_TCE
    H_PUT_TCE -->|"Update IOMMU"| TCE_MEM["spapr_iommu.c: spapr_tce_table"]
```
**Sources:** [hw/ppc/spapr.c](), [hw/ppc/spapr_hcall.c](), [hw/ppc/spapr_vio.c](), [hw/ppc/spapr_iommu.c](), [include/hw/ppc/spapr.h]().

---

## 3. PowerNV Machine (Bare-Metal)

The `pnv` machine (TYPE_PNV_MACHINE) emulates a bare-metal Power Systems server. Unlike sPAPR, it emulates the actual hardware controllers used by firmware like Skiboot.

### 3.1 Chip and Core Hierarchy
PowerNV models the system as a collection of "Chips" (e.g., POWER8, POWER9, POWER10), each containing multiple cores.
*   **PnvChip:** Represents the Processor SoC, managing XSCOM (Exchange Segment Communication) and interrupt controllers [hw/ppc/pnv.c:700-800]().
*   **PnvCore:** Represents the physical CPU cores [hw/ppc/pnv_core.c:1-100]().

### 3.2 Interrupt Controllers (XICS and XIVE)
PowerNV supports two major interrupt architectures:
*   **XICS:** (External Interrupt Control System) Used in POWER8. Consists of an ICP (Interrupt Control Presenter) and ICS (Interrupt Control Source) [hw/intc/xics.c:1-100]().
*   **XIVE:** (eXternal Interrupt Virtualization Engine) Used in POWER9/10. It uses a multi-stage routing table mechanism implemented in `pnv_xive.c` [hw/intc/pnv_xive.c:1-200]().

### 3.3 XSCOM Bus
The XSCOM bus is a sideband configuration bus used to access pervasive logic and engine registers within the chip. It is implemented via a specialized MemoryRegion in `pnv_xscom.c` [hw/ppc/pnv_xscom.c:1-100]().

### 3.4 Diagram: PowerNV System Architecture
This diagram maps the physical hardware entities to their corresponding QOM classes in the PowerNV implementation.

Title: PowerNV Hardware Entity Mapping
```mermaid
graph LR
    subgraph "Physical Hardware"
        SOC["Processor SoC"]
        CORE["CPU Core"]
        INTC["Interrupt Controller"]
        LPC["LPC Bus"]
    end

    subgraph "Code Entities (hw/ppc/ & hw/intc/)"
        SOC_CLASS["TYPE_PNV_CHIP"]
        CORE_CLASS["TYPE_PNV_CORE"]
        XIVE_CLASS["TYPE_PNV_XIVE"]
        LPC_CLASS["TYPE_PNV_LPC"]
    end

    SOC -.-> SOC_CLASS
    CORE -.-> CORE_CLASS
    INTC -.-> XIVE_CLASS
    LPC -.-> LPC_CLASS

    SOC_CLASS -->|"contains"| CORE_CLASS
    SOC_CLASS -->|"manages"| XIVE_CLASS
    SOC_CLASS -->|"attached to"| LPC_CLASS
```
**Sources:** [hw/ppc/pnv.c](), [hw/ppc/pnv_core.c](), [hw/intc/pnv_xive.c](), [hw/intc/xics.c](), [include/hw/ppc/pnv.h]().

---

## 4. Shared Infrastructure

### 4.1 Floating Point and Vector Helpers
Floating point operations are handled by `fpu_helper.c`, which utilizes the `softfloat` library [target/ppc/fpu_helper.c:1-100](). Vector instructions (VMX/VSX) are implemented in `int_helper.c` for integer operations and `fpu_helper.c` for floating-point vector operations [target/ppc/int_helper.c:1-100]().

### 4.2 PCI Host Bridges (PHB)
Both machines use versions of the PowerPC PCI Host Bridge.
*   **sPAPR PHB:** `SpaprPhbState` manages the PCI address space and MSI/MSI-X allocation for virtualized guests [hw/ppc/spapr_pci.c:1-150]().
*   **PowerNV PHB:** `PnvPhb` (e.g., PHB3 for P8, PHB4 for P9) emulates the actual hardware registers of the PCIe stack [hw/pci-host/pnv_phb4.c:1-200]().

**Sources:** [target/ppc/fpu_helper.c](), [target/ppc/int_helper.c](), [hw/ppc/spapr_pci.c](), [hw/pci-host/pnv_phb4.c]().

---

# Page: Other CPU Targets (MIPS, s390x, SPARC, m68k, HPPA, LoongArch, MicroBlaze)

# Other CPU Targets (MIPS, s390x, SPARC, m68k, HPPA, LoongArch, MicroBlaze)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/intc/s390_flic.c](hw/intc/s390_flic.c)
- [hw/intc/s390_flic_kvm.c](hw/intc/s390_flic_kvm.c)
- [hw/s390x/cpu-topology.c](hw/s390x/cpu-topology.c)
- [include/hw/s390x/cpu-topology.h](include/hw/s390x/cpu-topology.h)
- [include/hw/s390x/s390_flic.h](include/hw/s390x/s390_flic.h)
- [linux-user/alpha/cpu_loop.c](linux-user/alpha/cpu_loop.c)
- [linux-user/loongarch64/cpu_loop.c](linux-user/loongarch64/cpu_loop.c)
- [linux-user/loongarch64/target_cpu.h](linux-user/loongarch64/target_cpu.h)
- [linux-user/m68k/cpu_loop.c](linux-user/m68k/cpu_loop.c)
- [linux-user/microblaze/cpu_loop.c](linux-user/microblaze/cpu_loop.c)
- [linux-user/mips/cpu_loop.c](linux-user/mips/cpu_loop.c)
- [linux-user/s390x/cpu_loop.c](linux-user/s390x/cpu_loop.c)
- [linux-user/sh4/cpu_loop.c](linux-user/sh4/cpu_loop.c)
- [linux-user/sparc/cpu_loop.c](linux-user/sparc/cpu_loop.c)
- [qapi/machine-target.json](qapi/machine-target.json)
- [target/alpha/clk_helper.c](target/alpha/clk_helper.c)
- [target/alpha/cpu.c](target/alpha/cpu.c)
- [target/alpha/cpu.h](target/alpha/cpu.h)
- [target/alpha/helper.c](target/alpha/helper.c)
- [target/alpha/mem_helper.c](target/alpha/mem_helper.c)
- [target/alpha/meson.build](target/alpha/meson.build)
- [target/alpha/sys_helper.c](target/alpha/sys_helper.c)
- [target/avr/meson.build](target/avr/meson.build)
- [target/hppa/cpu.c](target/hppa/cpu.c)
- [target/hppa/cpu.h](target/hppa/cpu.h)
- [target/hppa/fpu_helper.c](target/hppa/fpu_helper.c)
- [target/hppa/gdbstub.c](target/hppa/gdbstub.c)
- [target/hppa/helper.c](target/hppa/helper.c)
- [target/hppa/helper.h](target/hppa/helper.h)
- [target/hppa/insns.decode](target/hppa/insns.decode)
- [target/hppa/int_helper.c](target/hppa/int_helper.c)
- [target/hppa/machine.c](target/hppa/machine.c)
- [target/hppa/mem_helper.c](target/hppa/mem_helper.c)
- [target/hppa/meson.build](target/hppa/meson.build)
- [target/hppa/op_helper.c](target/hppa/op_helper.c)
- [target/hppa/sys_helper.c](target/hppa/sys_helper.c)
- [target/hppa/trace-events](target/hppa/trace-events)
- [target/hppa/translate.c](target/hppa/translate.c)
- [target/loongarch/disas.c](target/loongarch/disas.c)
- [target/loongarch/helper.h](target/loongarch/helper.h)
- [target/loongarch/insns.decode](target/loongarch/insns.decode)
- [target/loongarch/translate.h](target/loongarch/translate.h)
- [target/loongarch/vec.h](target/loongarch/vec.h)
- [target/m68k/cpu.c](target/m68k/cpu.c)
- [target/m68k/cpu.h](target/m68k/cpu.h)
- [target/m68k/fpu_helper.c](target/m68k/fpu_helper.c)
- [target/m68k/gdbstub.c](target/m68k/gdbstub.c)
- [target/m68k/helper.c](target/m68k/helper.c)
- [target/m68k/helper.h](target/m68k/helper.h)
- [target/m68k/meson.build](target/m68k/meson.build)
- [target/m68k/monitor.c](target/m68k/monitor.c)
- [target/m68k/op_helper.c](target/m68k/op_helper.c)
- [target/m68k/semihosting-stub.c](target/m68k/semihosting-stub.c)
- [target/m68k/softfloat.c](target/m68k/softfloat.c)
- [target/m68k/softfloat.h](target/m68k/softfloat.h)
- [target/m68k/softfloat_fpsp_tables.h](target/m68k/softfloat_fpsp_tables.h)
- [target/m68k/translate.c](target/m68k/translate.c)
- [target/microblaze/cpu.c](target/microblaze/cpu.c)
- [target/microblaze/cpu.h](target/microblaze/cpu.h)
- [target/microblaze/gdbstub.c](target/microblaze/gdbstub.c)
- [target/microblaze/helper.c](target/microblaze/helper.c)
- [target/microblaze/helper.h](target/microblaze/helper.h)
- [target/microblaze/insns.decode](target/microblaze/insns.decode)
- [target/microblaze/machine.c](target/microblaze/machine.c)
- [target/microblaze/meson.build](target/microblaze/meson.build)
- [target/microblaze/mmu.c](target/microblaze/mmu.c)
- [target/microblaze/mmu.h](target/microblaze/mmu.h)
- [target/microblaze/op_helper.c](target/microblaze/op_helper.c)
- [target/microblaze/translate.c](target/microblaze/translate.c)
- [target/mips/cpu-defs.c.inc](target/mips/cpu-defs.c.inc)
- [target/mips/cpu.c](target/mips/cpu.c)
- [target/mips/cpu.h](target/mips/cpu.h)
- [target/mips/fpu.c](target/mips/fpu.c)
- [target/mips/fpu_helper.h](target/mips/fpu_helper.h)
- [target/mips/gdbstub.c](target/mips/gdbstub.c)
- [target/mips/helper.h](target/mips/helper.h)
- [target/mips/internal.h](target/mips/internal.h)
- [target/mips/kvm.c](target/mips/kvm.c)
- [target/mips/mips-defs.h](target/mips/mips-defs.h)
- [target/mips/msa.c](target/mips/msa.c)
- [target/mips/sysemu/cp0.c](target/mips/sysemu/cp0.c)
- [target/mips/sysemu/machine.c](target/mips/sysemu/machine.c)
- [target/mips/sysemu/meson.build](target/mips/sysemu/meson.build)
- [target/mips/sysemu/mips-qmp-cmds.c](target/mips/sysemu/mips-qmp-cmds.c)
- [target/mips/sysemu/physaddr.c](target/mips/sysemu/physaddr.c)
- [target/mips/tcg/exception.c](target/mips/tcg/exception.c)
- [target/mips/tcg/godson2.decode](target/mips/tcg/godson2.decode)
- [target/mips/tcg/ldst_helper.c](target/mips/tcg/ldst_helper.c)
- [target/mips/tcg/loong-ext.decode](target/mips/tcg/loong-ext.decode)
- [target/mips/tcg/loong_translate.c](target/mips/tcg/loong_translate.c)
- [target/mips/tcg/meson.build](target/mips/tcg/meson.build)
- [target/mips/tcg/micromips_translate.c.inc](target/mips/tcg/micromips_translate.c.inc)
- [target/mips/tcg/mips16e_translate.c.inc](target/mips/tcg/mips16e_translate.c.inc)
- [target/mips/tcg/msa.decode](target/mips/tcg/msa.decode)
- [target/mips/tcg/msa_helper.c](target/mips/tcg/msa_helper.c)
- [target/mips/tcg/msa_translate.c](target/mips/tcg/msa_translate.c)
- [target/mips/tcg/mxu_translate.c](target/mips/tcg/mxu_translate.c)
- [target/mips/tcg/nanomips_translate.c.inc](target/mips/tcg/nanomips_translate.c.inc)
- [target/mips/tcg/octeon.decode](target/mips/tcg/octeon.decode)
- [target/mips/tcg/octeon_translate.c](target/mips/tcg/octeon_translate.c)
- [target/mips/tcg/op_helper.c](target/mips/tcg/op_helper.c)
- [target/mips/tcg/rel6.decode](target/mips/tcg/rel6.decode)
- [target/mips/tcg/rel6_translate.c](target/mips/tcg/rel6_translate.c)
- [target/mips/tcg/sysemu/cp0_helper.c](target/mips/tcg/sysemu/cp0_helper.c)
- [target/mips/tcg/sysemu/meson.build](target/mips/tcg/sysemu/meson.build)
- [target/mips/tcg/sysemu/semihosting-stub.c](target/mips/tcg/sysemu/semihosting-stub.c)
- [target/mips/tcg/sysemu/special_helper.c](target/mips/tcg/sysemu/special_helper.c)
- [target/mips/tcg/sysemu/tlb_helper.c](target/mips/tcg/sysemu/tlb_helper.c)
- [target/mips/tcg/sysemu_helper.h.inc](target/mips/tcg/sysemu_helper.h.inc)
- [target/mips/tcg/tcg-internal.h](target/mips/tcg/tcg-internal.h)
- [target/mips/tcg/translate.c](target/mips/tcg/translate.c)
- [target/mips/tcg/translate.h](target/mips/tcg/translate.h)
- [target/mips/tcg/translate_addr_const.c](target/mips/tcg/translate_addr_const.c)
- [target/mips/tcg/tx79.decode](target/mips/tcg/tx79.decode)
- [target/mips/tcg/tx79_translate.c](target/mips/tcg/tx79_translate.c)
- [target/mips/tcg/vr54xx.decode](target/mips/tcg/vr54xx.decode)
- [target/mips/tcg/vr54xx_helper.c](target/mips/tcg/vr54xx_helper.c)
- [target/mips/tcg/vr54xx_translate.c](target/mips/tcg/vr54xx_translate.c)
- [target/s390x/cpu-dump.c](target/s390x/cpu-dump.c)
- [target/s390x/cpu.c](target/s390x/cpu.c)
- [target/s390x/cpu.h](target/s390x/cpu.h)
- [target/s390x/helper.c](target/s390x/helper.c)
- [target/s390x/helper.h](target/s390x/helper.h)
- [target/s390x/interrupt.c](target/s390x/interrupt.c)
- [target/s390x/kvm/kvm.c](target/s390x/kvm/kvm.c)
- [target/s390x/meson.build](target/s390x/meson.build)
- [target/s390x/mmu_helper.c](target/s390x/mmu_helper.c)
- [target/s390x/s390x-internal.h](target/s390x/s390x-internal.h)
- [target/s390x/tcg/cc_helper.c](target/s390x/tcg/cc_helper.c)
- [target/s390x/tcg/excp_helper.c](target/s390x/tcg/excp_helper.c)
- [target/s390x/tcg/fpu_helper.c](target/s390x/tcg/fpu_helper.c)
- [target/s390x/tcg/insn-data.h.inc](target/s390x/tcg/insn-data.h.inc)
- [target/s390x/tcg/insn-format.h.inc](target/s390x/tcg/insn-format.h.inc)
- [target/s390x/tcg/int_helper.c](target/s390x/tcg/int_helper.c)
- [target/s390x/tcg/mem_helper.c](target/s390x/tcg/mem_helper.c)
- [target/s390x/tcg/misc_helper.c](target/s390x/tcg/misc_helper.c)
- [target/s390x/tcg/translate.c](target/s390x/tcg/translate.c)
- [target/s390x/tcg/translate_vx.c.inc](target/s390x/tcg/translate_vx.c.inc)
- [target/s390x/tcg/vec_fpu_helper.c](target/s390x/tcg/vec_fpu_helper.c)
- [target/s390x/tcg/vec_int_helper.c](target/s390x/tcg/vec_int_helper.c)
- [target/s390x/tcg/vec_string_helper.c](target/s390x/tcg/vec_string_helper.c)
- [target/sh4/monitor.c](target/sh4/monitor.c)
- [target/sparc/asi.h](target/sparc/asi.h)
- [target/sparc/cpu-feature.h.inc](target/sparc/cpu-feature.h.inc)
- [target/sparc/cpu.c](target/sparc/cpu.c)
- [target/sparc/cpu.h](target/sparc/cpu.h)
- [target/sparc/fop_helper.c](target/sparc/fop_helper.c)
- [target/sparc/gdbstub.c](target/sparc/gdbstub.c)
- [target/sparc/helper.c](target/sparc/helper.c)
- [target/sparc/helper.h](target/sparc/helper.h)
- [target/sparc/insns.decode](target/sparc/insns.decode)
- [target/sparc/int32_helper.c](target/sparc/int32_helper.c)
- [target/sparc/int64_helper.c](target/sparc/int64_helper.c)
- [target/sparc/ldst_helper.c](target/sparc/ldst_helper.c)
- [target/sparc/machine.c](target/sparc/machine.c)
- [target/sparc/meson.build](target/sparc/meson.build)
- [target/sparc/mmu_helper.c](target/sparc/mmu_helper.c)
- [target/sparc/monitor.c](target/sparc/monitor.c)
- [target/sparc/translate.c](target/sparc/translate.c)
- [target/sparc/vis_helper.c](target/sparc/vis_helper.c)
- [target/sparc/win_helper.c](target/sparc/win_helper.c)
- [target/xtensa/monitor.c](target/xtensa/monitor.c)
- [tests/tcg/s390x/div.c](tests/tcg/s390x/div.c)

</details>



This page provides a technical summary of the remaining CPU targets supported in the QEMU codebase. While the Espressif fork focuses primarily on Xtensa and RISC-V for ESP32-series SoCs, it maintains the full suite of upstream QEMU architectures. Each target implements the standard QEMU frontend requirements: instruction translation via TCG, architectural state management, and exception/interrupt handling.

## Architectural State and Translation Overview

Each architecture defines a `CPUArchState` (often aliased as `CPUMIPSState`, `CPUS390XState`, etc.) which holds the register file, control registers, and processor flags. The translation process typically involves a `DisasContext` to track translation-time state and a `translator_loop` implementation.

### Key State Structures

| Target | State Struct | Register File Implementation |
| :--- | :--- | :--- |
| **MIPS** | `CPUMIPSState` | General Purpose Registers (GPRs) and CP0 system registers `[target/mips/cpu.h:138-201]()`. |
| **s390x** | `CPUS390XState` | 16 GPRs, 16 Access Registers, and 32 Vector Registers (which include FP registers) `[target/s390x/cpu.h:55-65]()`. |
| **SPARC** | `CPUSPARCState` | Register windows implementation using `cpu_regs[32]` and `cpu_regwptr` `[target/sparc/translate.c:114-116]()`. |
| **m68k** | `CPUM68KState` | 8 Data registers (`dregs`) and 8 Address registers (`aregs`) `[target/m68k/translate.c:49-52]()`. |
| **HPPA** | `CPUHPPAState` | 32 GPRs (`cpu_gr`) and Space Registers (`cpu_sr`) `[target/hppa/translate.c:255-256]()`. |
| **LoongArch** | `CPULoongArchState` | 32 GPRs and LSX/LASX vector registers. |
| **MicroBlaze** | `CPUMBState` | 32 GPRs (`cpu_R`) and special purpose registers like MSR `[target/microblaze/translate.c:49-53]()`. |

---

## MIPS (MSA, nanoMIPS, and Traditional)

The MIPS implementation supports a wide variety of Application Specific Extensions (ASEs). The translation is primarily handled in `target/mips/tcg/translate.c`.

*   **MSA (MIPS SIMD Architecture):** Implements 128-bit vector operations. Vector registers are mapped within the `fpr_t` union `[target/mips/cpu.h:27-34]()`. Translation logic for MSA is located in `target/mips/tcg/msa_translate.c`.
*   **nanoMIPS:** A variable-length instruction set designed for code density. Its decoder is implemented as an include in the main translator `[target/mips/tcg/nanomips_translate.c.inc]()`.
*   **Translation Flow:** Uses a large switch-case or table-driven dispatch based on major opcodes such as `OPC_SPECIAL`, `OPC_REGIMM`, and `OPC_CP0` `[target/mips/tcg/translate.c:52-60]()`.

**Sources:** `[target/mips/cpu.h:1-201]()`, `[target/mips/tcg/translate.c:1-154]()`.

---

## s390x (System/390 and z/Architecture)

The s390x target is notable for its heavy reliance on helper functions for complex CISC instructions and its integration with KVM on IBM Z hardware.

*   **Instruction Data:** Unlike many other targets, s390x uses a structured `insn-data.def` (via `insn-data.h.inc`) to define instructions, their formats, and their handlers `[target/s390x/tcg/translate.c:141-142]()`.
*   **Channel Subsystem:** Supports emulated I/O through the channel subsystem, including virtio-ccw transports.
*   **KVM Integration:** When running on s390x hosts, QEMU uses the Floating Interrupt Controller (FLIC) for efficient interrupt delivery `[hw/intc/s390_flic_kvm.c:1-50]()`.

### s390x Translation Pipeline
The s390x translator uses a specialized `DisasFields` struct to extract operands based on the instruction format (e.g., RRE, RRF, S) `[target/s390x/tcg/translate.c:130-137]()`.

**Sources:** `[target/s390x/cpu.h:1-157]()`, `[target/s390x/tcg/translate.c:1-224]()`, `[target/s390x/helper.h:1-124]()`.

---

## SPARC and SPARC64

SPARC emulation covers both V8 (32-bit) and V9 (64-bit) architectures.

*   **Register Windows:** Managed by shifting the `cpu_regwptr` within the `CPUSPARCState`.
*   **Decodetree:** Recently migrated to use the `decodetree` tool for cleaner instruction parsing. The definitions are found in `target/sparc/insns.decode` `[target/sparc/insns.decode:1-25]()`.
*   **ASI (Address Space Identifiers):** SPARC uses ASIs to qualify load/store operations, handled via specialized helpers in `target/sparc/ldst_helper.c`.

### SPARC Translation Logic
The `DisasContext` tracks the current Processor State (PSTATE) and window offsets to correctly map `cpu_regs` during TCG generation `[target/sparc/translate.c:114-145]()`.

**Sources:** `[target/sparc/translate.c:1-150]()`, `[target/sparc/insns.decode:1-171]()`.

---

## LoongArch (LSX/LASX)

LoongArch is a modern RISC architecture. The QEMU implementation includes support for 128-bit (LSX) and 256-bit (LASX) vector extensions.

*   **Decoder:** Extensively uses `decodetree` for instruction formats like `2R`, `3R`, and various immediate types `[target/loongarch/insns.decode:57-103]()`.
*   **Disassembler:** Includes a dedicated disassembler in `target/loongarch/disas.c` that maps opcodes to mnemonics using the `decode` function generated from the `.decode` file `[target/loongarch/disas.c:134-158]()`.

**Sources:** `[target/loongarch/insns.decode:1-158]()`, `[target/loongarch/disas.c:1-261]()`.

---

## Translation Data Flow (CISC vs RISC Patterns)

The following diagram illustrates how different architectures bridge the gap between raw guest bytes and TCG operations.

### Instruction Decoding and Execution Flow
"This diagram associates architectural decoding strategies with specific code entities."

```mermaid
graph TD
    subgraph "RISC_Pattern (MIPS, LoongArch, SPARC)"
        A1["insns.decode"] -- "decodetree.py" --> B1["decode_insns.c.inc"]
        B1 --> C1["trans_OPNAME() in translate.c"]
        C1 --> D1["tcg_gen_xxx"]
    end

    subgraph "CISC_Pattern (s390x, m68k)"
        A2["Raw Bytes"] --> B2["translate_one()"]
        B2 -- "Lookup" --> C2["insn-data.h.inc (s390x)"]
        C2 --> D2["wout_xxx / op_xxx / spec_xxx"]
        D2 --> E2["Helper Call (target/s390x/helper.h)"]
    end

    subgraph "Architectural_State"
        F1["CPUS390XState"]
        F2["CPUMIPSState"]
        F3["CPUSPARCState"]
    end

    D1 -.-> F2
    E2 -.-> F1
```
**Sources:** `[target/s390x/tcg/translate.c:139-153]()`, `[target/sparc/translate.c:239]()`, `[target/loongarch/disas.c:134-154]()`.

---

## MicroBlaze and HPPA

These targets represent specialized RISC architectures used in FPGA (MicroBlaze) and classic workstations (HPPA).

### MicroBlaze
*   **Delay Slots:** MicroBlaze makes heavy use of delay slots. The translator tracks this via `D_FLAG` in `tb_flags` `[target/microblaze/translate.c:165-174]()`.
*   **Immediate Handling:** Uses a special `IMM_FLAG` and `cpu_imm` register to handle 32-bit immediates formed across two 16-bit instruction slots `[target/microblaze/translate.c:81-87]()`.

### HPPA
*   **IAOQ (Instruction Address Offset Queue):** HPPA uses a front/back queue for instruction addresses to handle its unique branching behavior. This is reflected in `DisasIAQE` and the `DisasContext` `[target/hppa/translate.c:44-72]()`.
*   **Nullification:** Instructions can be nullified based on conditions, managed via `null_cond` and `null_lab` in the translation context `[target/hppa/translate.c:76-77]()`.

---

## Register Mapping and TCG Initialization

All architectures must initialize global TCG variables (`TCGv`) that point to fields within the `CPUArchState`.

### Code-to-System Mapping
"This diagram maps TCG global initialization functions to the architectural registers they represent."

```mermaid
graph LR
    subgraph "TCG_Globals_Initialization"
        InitM68k["m68k_tcg_init()"]
        InitS390["s390x_translate_init()"]
        InitHPPA["hppa_tcg_init()"]
    end

    subgraph "CPU_State_Fields"
        M68k_D["CPUM68KState.dregs[8]"]
        M68k_A["CPUM68KState.aregs[8]"]
        S390_R["CPUS390XState.regs[16]"]
        S390_PSW["CPUS390XState.psw"]
        HPPA_GR["CPUHPPAState.gr[32]"]
    end

    InitM68k -- "tcg_global_mem_new (dregs)" --> M68k_D
    InitM68k -- "tcg_global_mem_new (aregs)" --> M68k_A
    InitS390 -- "tcg_global_mem_new_i64 (psw.addr)" --> S390_PSW
    InitS390 -- "tcg_global_mem_new (regs)" --> S390_R
    InitHPPA -- "tcg_global_mem_new_i64 (gr)" --> HPPA_GR
```
**Sources:** `[target/m68k/translate.c:65-108]()`, `[target/s390x/tcg/translate.c:195-224]()`, `[target/hppa/translate.c:255-270]()`.

---

## Summary of Helper Implementation

When an instruction is too complex to represent with simple TCG operations, targets define C functions called "helpers".

*   **s390x Complex Memory Ops:** `mvc` (Move Character), `clc` (Compare Logical Characters), and `xc` (Exclusive OR Character) use `DEF_HELPER_FLAGS_4` to call optimized C routines in `mem_helper.c` `[target/s390x/helper.h:3-9]()`.
*   **m68k Floating Point:** Uses `fpu_helper.c` to interface with `softfloat` for 80-bit extended precision operations.
*   **HPPA Space ID Calculation:** Complex space register logic is offloaded to `op_helper.c`.

**Sources:** `[target/s390x/helper.h:1-124]()`, `[target/m68k/translate.c:202-209]()`.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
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



QEMU employs a multi-tier testing strategy to ensure the stability of its core emulation engine, device models, and architecture-specific implementations (including Espressif SoCs). The infrastructure is integrated into the build system via **Meson** and **Make**, allowing developers to run everything from low-level unit tests to full system integration tests.

The testing entry point is primarily managed through the `check` target in the root `Makefile` [Makefile:170-172](), which delegates to `tests/Makefile.include` [tests/Makefile.include:1-181]().

### Testing Strategy Overview

QEMU's testing is categorized by scope and execution method:

| Tier | Directory | Purpose | Tooling |
| :--- | :--- | :--- | :--- |
| **Unit Tests** | `tests/unit/` | Tests individual C functions and small logic blocks. | GLib / check-unit |
| **QTest** | `tests/qtest/` | Drives QEMU via a socket protocol to test device hardware logic without guest code. | `libqtest` |
| **Block Tests** | `tests/qemu-iotests/` | Specialized suite for disk formats (qcow2), protocols (NBD), and block jobs. | `check` (Python/Bash) |
| **Functional** | `tests/functional/` | Full system boot tests using guest kernels and assets. | Python / Meson |
| **Avocado** | `tests/avocado/` | Legacy integration suite (being migrated to Functional). | Avocado Framework |
| **TCG Tests** | `tests/tcg/` | Verifies the Tiny Code Generator by running guest binaries on the emulator. | Cross-compilers |

### Code-to-System Mapping

The following diagram illustrates how the build system and test runners interact with the QEMU binary and guest assets.

**Test Execution Pipeline**
```mermaid
graph TD
    subgraph "Build System"
        M[("meson.build")] -- "defines" --> T[("tests/meson.build")]
        MK["Makefile"] -- "includes" --> MKI["tests/Makefile.include"]
    end

    subgraph "Test Runners"
        MKI -- "make check-unit" --> UT["Unit Test Binaries"]
        MKI -- "make check-qtest" --> QT["QTest Runner"]
        MKI -- "make check-functional" --> FT["Functional Runner"]
        MKI -- "make check-tcg" --> TR["TCG Test Runner"]
    end

    subgraph "Execution Space"
        QT -- "QTest Protocol" --> QB["qemu-system-ARCH"]
        FT -- "-kernel / -drive" --> QB
        TR -- "runs guest code" --> QB
    end

    subgraph "Assets"
        FT -- "fetch_asset()" --> AS[("Remote Kernels/Images")]
    end
```
Sources: [tests/Makefile.include:5-30](), [meson.build:6-8](), [tests/functional/meson.build:251-260]()

### Multi-Tier Infrastructure Details

#### 1. Unit Tests and QTest Framework
Unit tests focus on internal APIs like `QObject`, `QAPI`, and core utility libraries. The **QTest** framework is more advanced; it allows a test process to "drive" a QEMU instance by sending commands over a Unix socket to read/write registers, trigger interrupts, and inspect memory without requiring a guest OS or even a functional CPU.

For details, see [Unit Tests and QTest Framework](#10.1).
Sources: [tests/Makefile.include:14-15](), [MAINTAINERS:179-180]()

#### 2. Block I/O Tests (qemu-iotests)
The `qemu-iotests` suite is the primary defense for the block layer. It ensures that complex operations like `qcow2` snapshotting, block-stream, and NBD exports remain data-consistent. It uses a specialized `check` script to run tests written in both Python and Bash.

For details, see [Block I/O Tests (qemu-iotests)](#10.2).
Sources: [tests/Makefile.include:16-16]()

#### 3. Functional and Avocado Tests
Functional tests (formerly "Acceptance" or "Avocado" tests) perform high-level validation by booting real Linux kernels or firmware (such as Espressif's bootloaders). These tests use the `QemuSystemTest` and `LinuxKernelTest` Python classes to automate command-line arguments and pattern-match serial console output.

For details, see [Functional and Avocado Tests](#10.3).
Sources: [tests/functional/meson.build:1-5](), [tests/avocado/boot_linux_console.py:48-93]()

#### 4. TCG (Tiny Code Generator) Tests
TCG tests are architecture-specific binaries that run inside the emulator to verify instruction translation accuracy. These require cross-compilers for the target architecture (e.g., `xtensa-esp32-elf-gcc` or `riscv32-esp-elf-gcc`).

**TCG Test Structure**
```mermaid
graph LR
    subgraph "Host Environment"
        CR["Cross Compiler"] -- "builds" --> GB["Guest Binary"]
    end

    subgraph "Test Process"
        GB -- "loaded by" --> QE["qemu-system-xtensa"]
        QE -- "translates" --> TCG["TCG Engine"]
        TCG -- "executes" --> HO["Host CPU"]
    end
    
    HO -- "exit code" --> TR["Test Result"]
```
Sources: [tests/Makefile.include:42-79](), [MAINTAINERS:148-178]()

### Build System Integration

Testing is configured during the `./configure` phase and executed via `meson test`. The `SPEED` variable controls the depth of testing:
* `quick`: Default tests, excluding long-running or network-dependent ones [meson.build:6]().
* `slow`: Includes more extensive tests [meson.build:7]().
* `thorough`: Includes tests that fetch large external assets [meson.build:8](), [tests/functional/meson.build:5]().

Sources: [meson.build:6-8](), [tests/Makefile.include:39](), [tests/functional/meson.build:1-5]()

---

# Page: Unit Tests and QTest Framework

# Unit Tests and QTest Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/system/i386/kvm-pv.rst](docs/system/i386/kvm-pv.rst)
- [docs/system/i386/nitro-enclave.rst](docs/system/i386/nitro-enclave.rst)
- [docs/system/i386/xenpvh.rst](docs/system/i386/xenpvh.rst)
- [docs/system/target-i386.rst](docs/system/target-i386.rst)
- [hw/misc/ivshmem.c](hw/misc/ivshmem.c)
- [tests/qtest/bios-tables-test-allowed-diff.h](tests/qtest/bios-tables-test-allowed-diff.h)
- [tests/qtest/boot-serial-test.c](tests/qtest/boot-serial-test.c)
- [tests/qtest/libqmp.c](tests/qtest/libqmp.c)
- [tests/qtest/libqmp.h](tests/qtest/libqmp.h)
- [tests/qtest/libqos/libqos-pc.h](tests/qtest/libqos/libqos-pc.h)
- [tests/qtest/libqos/libqos-spapr.h](tests/qtest/libqos/libqos-spapr.h)
- [tests/qtest/libqos/libqos.c](tests/qtest/libqos/libqos.c)
- [tests/qtest/libqos/libqos.h](tests/qtest/libqos/libqos.h)
- [tests/qtest/libqos/virtio-9p-client.c](tests/qtest/libqos/virtio-9p-client.c)
- [tests/qtest/libqos/virtio-9p-client.h](tests/qtest/libqos/virtio-9p-client.h)
- [tests/qtest/libqos/virtio-9p.c](tests/qtest/libqos/virtio-9p.c)
- [tests/qtest/libqos/virtio-9p.h](tests/qtest/libqos/virtio-9p.h)
- [tests/qtest/libqtest-single.h](tests/qtest/libqtest-single.h)
- [tests/qtest/libqtest.c](tests/qtest/libqtest.c)
- [tests/qtest/libqtest.h](tests/qtest/libqtest.h)
- [tests/qtest/meson.build](tests/qtest/meson.build)
- [tests/qtest/migration-helpers.c](tests/qtest/migration-helpers.c)
- [tests/qtest/migration-helpers.h](tests/qtest/migration-helpers.h)
- [tests/qtest/migration-test.c](tests/qtest/migration-test.c)
- [tests/qtest/ppc-util.h](tests/qtest/ppc-util.h)
- [tests/qtest/prom-env-test.c](tests/qtest/prom-env-test.c)
- [tests/qtest/pxe-test.c](tests/qtest/pxe-test.c)
- [tests/qtest/qmp-test.c](tests/qtest/qmp-test.c)
- [tests/qtest/virtio-9p-test.c](tests/qtest/virtio-9p-test.c)
- [tests/qtest/vmgenid-test.c](tests/qtest/vmgenid-test.c)

</details>



The QEMU testing infrastructure provides multiple layers of validation, ranging from low-level C unit tests to high-level system integration tests. The core of the system-level testing is the **QTest framework**, which allows developers to drive a QEMU instance externally via a socket-based protocol. This enables testing device models, machine initialization, and complex subsystems like migration and ACPI without requiring a guest operating system.

## 1. Unit Tests (tests/unit/)

Unit tests in QEMU are standard C programs that test internal libraries and utility functions in isolation. These tests do not launch a full QEMU process. They are linked against the relevant object files from the core tree (e.g., `libqemuutil.a`) and typically use the GLib testing framework.

Key areas covered by unit tests include:
*   **QAPI/QObject**: Serialization and visitor logic.
*   **Cryptography**: TLS handshake helpers and cipher implementations [tests/qtest/migration-test.c:28-33]().
*   **Block Layer Utilities**: Coroutine behavior and AioContext mechanics.

Sources: [tests/qtest/migration-test.c:28-33]()

## 2. QTest Framework (libqtest)

The QTest framework enables "black-box" testing of QEMU. It consists of a client library (`libqtest.c/h`) that communicates with a QEMU instance running with the `-qtest` accelerator.

### 2.1. Data Flow and Architecture
A QTest execution involves two processes:
1.  **The Test Runner**: A C program linked with `libqtest`.
2.  **The QEMU Process**: The emulator being tested, which listens for commands on a Unix or TCP socket.

The `QTestState` structure maintains the state of this connection, including file descriptors for the QTest protocol and the QMP (QEMU Machine Protocol) [tests/qtest/libqtest.c:74-91]().

### 2.2. Key Functions
*   `qtest_init()`: Spawns a new QEMU process and establishes the control socket [tests/qtest/libqtest.h:56]().
*   `qtest_qmp()`: Sends a JSON-formatted QMP command to the guest and returns the response [tests/qtest/libqtest.h:145]().
*   `qtest_memwrite()` / `qtest_memread()`: Directly access guest memory [tests/qtest/libqos/virtio-9p-client.c:85-100]().
*   `qtest_quit()`: Gracefully shuts down the QEMU instance [tests/qtest/libqtest.h:117]().

### 2.3. System Interaction Diagram

The following diagram illustrates the relationship between the Test Runner, the QTest protocol, and the QEMU process.

**QTest Communication Architecture**
```mermaid
graph TD
    subgraph "Test Runner (C Test File)"
        "TestLogic[Test Logic]"
        "libqtest[libqtest.c]"
    end

    subgraph "QEMU Process"
        "QTestSrv[QTest Server Accel]"
        "QMP_Srv[QMP Monitor]"
        "DeviceModel[Emulated Hardware]"
    end

    "TestLogic" -- "API Calls" --> "libqtest"
    "libqtest" -- "QTest Protocol (Socket)" --> "QTestSrv"
    "libqtest" -- "QMP (JSON/Socket)" --> "QMP_Srv"
    "QTestSrv" -- "Direct Access" --> "DeviceModel"
```
Sources: [tests/qtest/libqtest.c:74-91](), [tests/qtest/libqtest.h:56-117](), [tests/qtest/libqtest.c:107-112]()

## 3. Libqos Device Abstraction Library

`libqos` is a helper library built on top of `libqtest` that provides a higher-level abstraction for interacting with guest hardware. It simplifies the process of writing tests for complex buses like PCI and VirtIO.

### 3.1. VirtIO 9P Example
The VirtIO 9P test (`virtio-9p-test.c`) utilizes `libqos` to handle the VirtIO ring buffers and protocol specifics. It uses `P9Req` structures to track 9P filesystem requests [tests/qtest/libqos/virtio-9p-client.h:26-37]().

Key operations include:
*   `v9fs_req_init()`: Initializes a 9P header and allocates guest memory [tests/qtest/libqos/virtio-9p-client.c:189-212]().
*   `qvirtqueue_add()`: Adds buffers to the VirtIO queue [tests/qtest/libqos/virtio-9p-client.c:219-221]().
*   `qvirtqueue_kick()`: Notifies the emulated device of new data [tests/qtest/libqos/virtio-9p-client.c:222]().

**VirtIO 9P Test Entity Mapping**
```mermaid
graph LR
    subgraph "libqos/virtio-9p-client.c"
        "P9Req[struct P9Req]"
        "v9fs_req_send[v9fs_req_send]"
        "v9fs_req_recv[v9fs_req_recv]"
    end

    subgraph "libqtest.c"
        "qtest_memwrite[qtest_memwrite]"
        "qvirtqueue_add[qvirtqueue_add]"
    end

    "P9Req" --> "v9fs_req_send"
    "v9fs_req_send" --> "qtest_memwrite"
    "v9fs_req_send" --> "qvirtqueue_add"
    "v9fs_req_recv" --> "v9fs_req_wait_for_reply"
```
Sources: [tests/qtest/libqos/virtio-9p-client.c:189-224](), [tests/qtest/libqos/virtio-9p-client.h:26-37]()

## 4. Specialized Test Suites

### 4.1. Migration Tests (migration-test.c)
The migration test suite validates live migration across different protocols (TCP, Unix, FD) and configurations (postcopy, multifd). It uses `QTestMigrationState` to track the lifecycle of the source and destination VMs [tests/qtest/migration-helpers.h:18-23]().

Key helpers:
*   `migrate_qmp()`: Initiates migration via QMP [tests/qtest/migration-helpers.c:204-233]().
*   `wait_for_migration_complete()`: Polls migration status until the "completed" state is reached [tests/qtest/migration-helpers.h:49]().
*   `wait_for_serial()`: Validates that the guest is still running by checking output in a serial file [tests/qtest/migration-test.c:195-223]().

### 4.2. ACPI Table Tests (bios-tables-test.c)
This suite ensures that generated ACPI tables (DSDT, FADT, etc.) match expected golden binaries.
*   It fetches tables from guest memory using `qtest_memread()`.
*   If changes are detected, the test fails unless the file is listed in `bios-tables-test-allowed-diff.h` [tests/qtest/bios-tables-test-allowed-diff.h:1]().

### 4.3. Boot Serial Tests (boot-serial-test.c)
A lightweight test that verifies if a machine can boot a minimal kernel/firmware and output a specific character (usually 'T') to the serial port [tests/qtest/boot-serial-test.c:9-14](). It provides hex-encoded mini-kernels for various architectures like AArch64 [tests/qtest/boot-serial-test.c:80-85]() and MicroBlaze [tests/qtest/boot-serial-test.c:56-62]().

Sources: [tests/qtest/migration-test.c:195-223](), [tests/qtest/migration-helpers.c:204-233](), [tests/qtest/migration-helpers.h:18-23](), [tests/qtest/boot-serial-test.c:9-85](), [tests/qtest/bios-tables-test-allowed-diff.h:1]()

## 5. Meson Integration

Tests are registered in the Meson build system via `tests/qtest/meson.build`. They are categorized by architecture and speed.

| Category | Description | File Pointer |
| :--- | :--- | :--- |
| `qtests_generic` | Tests that run on all targets | [tests/qtest/meson.build:22-33]() |
| `qtests_i386` | X86-specific device tests | [tests/qtest/meson.build:52-115]() |
| `slow_qtests` | Tests with extended timeouts | [tests/qtest/meson.build:1-20]() |

Sources: [tests/qtest/meson.build:1-115]()

---

# Page: Block I/O Tests (qemu-iotests)

# Block I/O Tests (qemu-iotests)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/devices/sh4eb-softmmu/default.mak](configs/devices/sh4eb-softmmu/default.mak)
- [configs/targets/sh4eb-softmmu.mak](configs/targets/sh4eb-softmmu.mak)
- [tests/qemu-iotests/030](tests/qemu-iotests/030)
- [tests/qemu-iotests/030.out](tests/qemu-iotests/030.out)
- [tests/qemu-iotests/040](tests/qemu-iotests/040)
- [tests/qemu-iotests/040.out](tests/qemu-iotests/040.out)
- [tests/qemu-iotests/041](tests/qemu-iotests/041)
- [tests/qemu-iotests/041.out](tests/qemu-iotests/041.out)
- [tests/qemu-iotests/055](tests/qemu-iotests/055)
- [tests/qemu-iotests/055.out](tests/qemu-iotests/055.out)
- [tests/qemu-iotests/056](tests/qemu-iotests/056)
- [tests/qemu-iotests/056.out](tests/qemu-iotests/056.out)
- [tests/qemu-iotests/064](tests/qemu-iotests/064)
- [tests/qemu-iotests/064.out](tests/qemu-iotests/064.out)
- [tests/qemu-iotests/check](tests/qemu-iotests/check)
- [tests/qemu-iotests/common.filter](tests/qemu-iotests/common.filter)
- [tests/qemu-iotests/common.qemu](tests/qemu-iotests/common.qemu)
- [tests/qemu-iotests/common.rc](tests/qemu-iotests/common.rc)
- [tests/qemu-iotests/iotests.py](tests/qemu-iotests/iotests.py)
- [tests/qemu-iotests/sample_images/iotest-dynamic-1G.vhdx.bz2](tests/qemu-iotests/sample_images/iotest-dynamic-1G.vhdx.bz2)
- [tests/qemu-iotests/testenv.py](tests/qemu-iotests/testenv.py)
- [tests/qemu-iotests/testrunner.py](tests/qemu-iotests/testrunner.py)
- [tests/qtest/endianness-test.c](tests/qtest/endianness-test.c)
- [tests/qtest/machine-none-test.c](tests/qtest/machine-none-test.c)

</details>



The `qemu-iotests` suite is the primary functional testing framework for QEMU's block layer. It ensures the correctness of block drivers (qcow2, raw, vmdk, etc.), network protocols (NBD, RBD, NFS), and complex block jobs such as mirroring, streaming, and backups. The suite supports both Bash-based tests for simple CLI/output verification and Python-based tests for complex QMP (QEMU Monitor Protocol) interactions.

## System Architecture and Test Execution

The framework is organized into a test runner (`check`), an environment manager (`testenv.py`), and various test harnesses.

### Data Flow and Execution Pipeline

The following diagram illustrates how a test moves from invocation to result verification.

**Diagram: qemu-iotests Execution Flow**
```mermaid
graph TD
    subgraph "Host Shell"
        A["./check -qcow2 030"] --> B["TestEnv (testenv.py)"]
    end

    subgraph "Test Runner (testrunner.py)"
        B --> C["TestRunner.run_tests()"]
        C --> D["Process Pool (multiprocessing)"]
    end

    subgraph "Test Execution (Python/Bash)"
        D --> E{"Test Type?"}
        E -- "Python (.py)" --> F["iotests.py / unittest"]
        E -- "Bash" --> G["common.rc / common.filter"]
        
        F --> H["QEMU Instance (qtest/machine.py)"]
        G --> I["qemu-io / qemu-img / qemu-nbd"]
    end

    subgraph "Verification"
        H --> J["QMP Command/Event Validation"]
        I --> K["Output Filtering (sed/gsed)"]
        J --> L["Test Result (Pass/Fail)"]
        K --> M["Diff against .out file"]
        M --> L
    end
```
**Sources:** [tests/qemu-iotests/check:139-163](), [tests/qemu-iotests/testrunner.py:115-139](), [tests/qemu-iotests/testenv.py:61-97]()

## Core Components

### 1. The Check Runner (`check`)
The `check` script is the entry point for the suite. It parses command-line arguments to configure the image format (`IMGFMT`), protocol (`IMGPROTO`), and cache modes [tests/qemu-iotests/check:42-136](). It utilizes `TestFinder` to locate tests based on groups (e.g., `auto`, `rw`, `backing`) [tests/qemu-iotests/check:118-129]().

### 2. Test Environment (`testenv.py`)
The `TestEnv` class manages the system environment variables required by both QEMU and the test scripts.
*   **Binary Discovery:** It locates `qemu-system-*`, `qemu-img`, `qemu-io`, and `qemu-nbd` [tests/qemu-iotests/testenv.py:141-177]().
*   **Path Setup:** It initializes `TEST_DIR` for scratch files and `SOCK_DIR` for Unix sockets [tests/qemu-iotests/testenv.py:108-140]().
*   **Environment Export:** It exports variables like `PYTHONPATH` so that tests can import the `iotests` Python module [tests/qemu-iotests/testenv.py:119-123]().

### 3. Python Harness (`iotests.py`)
For complex tests, `iotests.py` provides a Python API to interact with QEMU.
*   **`VM` Class:** Wraps `qemu.machine.qtest` to manage the QEMU process lifecycle [tests/qemu-iotests/iotests.py:40-41]().
*   **`QMPTestCase`:** A subclass of `unittest.TestCase` providing helper methods for QMP commands and event waiting [tests/qemu-iotests/iotests.py:36-37]().
*   **Tool Wrappers:** Functions like `qemu_img()` and `qemu_io()` allow calling CLI tools and capturing output [tests/qemu-iotests/iotests.py:56-68]().

### 4. Bash Utilities (`common.rc` and `common.filter`)
Bash tests rely on a library of shell functions:
*   **`common.rc`:** Provides wrappers like `_qemu_img_wrapper` and `_qemu_io_wrapper` which handle Valgrind integration and environment overrides [tests/qemu-iotests/common.rc:201-230]().
*   **`common.filter`:** Contains `sed`-based filters to strip non-deterministic data (timestamps, paths, JSON IDs) from output to allow stable diffing against reference `.out` files [tests/qemu-iotests/common.filter:22-117]().

**Sources:** [tests/qemu-iotests/iotests.py:1-100](), [tests/qemu-iotests/common.rc:1-200](), [tests/qemu-iotests/common.filter:1-135]()

## Block Layer Feature Testing

The suite includes specific tests for high-level block features:

### Image Streaming and Commit
Tests like `030` (Streaming) and `040` (Commit) verify the merging of backing chains.
*   **Streaming:** Moves data from a backing file into the active layer [tests/qemu-iotests/030:56-70]().
*   **Commit:** Merges data from the active layer back into a backing file [tests/qemu-iotests/040:102-108]().

### Mirroring and Backup
*   **Mirroring (`041`):** Tests `drive-mirror` and `blockdev-mirror` for live storage migration, including job cancellation and completion [tests/qemu-iotests/041:65-100]().
*   **Backup (`055`):** Tests point-in-time copies using `drive-backup` and `blockdev-backup`, verifying data integrity after the job completes [tests/qemu-iotests/055:68-108]().

**Diagram: Python Test Class Structure (Example 030)**
```mermaid
classDiagram
    class QMPTestCase {
        +vm: VM
        +setUp()
        +tearDown()
        +assert_qmp(result, path, value)
        +wait_until_completed(drive)
    }
    class TestSingleDrive {
        +test_stream()
        +test_stream_intermediate()
        +test_stream_pause()
    }
    class TestParallelOps {
        +test_stream_parallel()
    }
    QMPTestCase <|-- TestSingleDrive
    QMPTestCase <|-- TestParallelOps
    
    TestSingleDrive ..> iotests_py : uses
    TestSingleDrive ..> qemu_img : calls
```
**Sources:** [tests/qemu-iotests/030:32-187](), [tests/qemu-iotests/041:42-122](), [tests/qemu-iotests/055:48-114]()

## Implementation Details

### Output Filtering Logic
To ensure tests are portable across different environments, `common.filter` implements several critical transformation functions:
| Function | Purpose |
| :--- | :--- |
| `_filter_testdir` | Replaces absolute paths with `TEST_DIR` [tests/qemu-iotests/common.filter:44-49](). |
| `_filter_qmp` | Strips timestamps and version strings from JSON responses [tests/qemu-iotests/common.filter:90-97](). |
| `_filter_actual_image_size` | Replaces host-dependent disk usage with a generic `SIZE` [tests/qemu-iotests/common.filter:119-122](). |
| `_filter_img_create` | Normalizes the "Formatting..." line by sorting options [tests/qemu-iotests/common.filter:198-207](). |

### Valgrind Integration
The suite can run QEMU and its tools under Valgrind to detect memory leaks. The `VALGRIND_QEMU` environment variable triggers the use of `valgrind` with specific log file patterns (`%p.valgrind`) to distinguish between parallel jobs [tests/qemu-iotests/iotests.py:102-111](). Bash wrappers in `common.rc` check the exit code `99` (set via `--error-exitcode`) to identify memory errors [tests/qemu-iotests/common.rc:157-178]().

**Sources:** [tests/qemu-iotests/common.filter:44-207](), [tests/qemu-iotests/iotests.py:102-111](), [tests/qemu-iotests/common.rc:157-178]()

---

# Page: Functional and Avocado Tests

# Functional and Avocado Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MAINTAINERS](MAINTAINERS)
- [scripts/device-crash-test](scripts/device-crash-test)
- [scripts/render_block_graph.py](scripts/render_block_graph.py)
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
- [tests/qemu-iotests/235](tests/qemu-iotests/235)

</details>



QEMU utilizes two primary Python-based functional testing frameworks: the legacy **Avocado** framework and the newer, lightweight **Functional Test** framework. Both are designed to perform "black-box" testing by launching QEMU instances, booting guest kernels or firmware, and validating behavior via the serial console or QMP.

## 1. Functional Test Framework (`tests/functional/`)

The functional test suite is the modern replacement for Avocado tests, designed to be run directly via Meson without requiring the Avocado external runner.

### Base Classes and Core Logic
Functional tests typically inherit from `QemuSystemTest` or `LinuxKernelTest`.

*   **`QemuSystemTest`**: Provides the basic infrastructure to manage a QEMU machine instance. It handles the lifecycle of the `QEMUMachine` object, including binary path resolution and work directory management [tests/functional/qemu_test/test_case.py]().
*   **`LinuxKernelTest`**: Extends `QemuSystemTest` with utilities specifically for booting Linux, such as common kernel command line parameters (`KERNEL_COMMON_COMMAND_LINE`) and console pattern matching [tests/functional/qemu_test/linux_test.py]().

### Asset Management
A key feature of the functional framework is the `Asset` class. It provides a declarative way to define remote resources (kernels, disk images) along with their expected hashes.

*   **Resource Fetching**: The `Asset.fetch()` method handles downloading and caching assets, ensuring integrity via SHA256 checksums [tests/functional/qemu_test/asset.py]().
*   **Pre-caching**: Meson targets are generated to pre-fetch these assets before test execution to allow for offline testing [tests/functional/meson.build:271-277]().

### Test Registration and Meson Integration
Tests are organized by architecture and registered in `tests/functional/meson.build`.

*   **Speed Categories**: Tests are split into `quick` (run during `make check`) and `thorough` (usually involving large downloads or long execution times) [tests/functional/meson.build:2-5]().
*   **Environment Setup**: Meson populates `QEMU_TEST_QEMU_BINARY` and `PYTHONPATH` to ensure the tests use the correct build artifacts [tests/functional/meson.build:257-260]().

**Sources:** [tests/functional/meson.build:1-43](), [tests/functional/test_arm_aspeed.py:22-28](), [tests/functional/qemu_test/utils.py:39-47]()

---

## 2. Avocado Test Framework (`tests/avocado/`)

The Avocado-based suite remains in use for several complex scenarios, including record/replay and reverse debugging. It relies on the `avocado-qemu` library to provide the `QemuSystemTest` base class.

### Key Base Classes
| Class | Purpose | File |
| :--- | :--- | :--- |
| `QemuSystemTest` | Basic QEMU process management and QMP interaction. | `avocado_qemu/__init__.py` |
| `LinuxKernelTest` | Adds support for `extract_from_deb` and `extract_from_rpm`. | [tests/avocado/boot_linux_console.py:48-92]() |
| `ReplayKernelBase` | Infrastructure for deterministic Record/Replay tests. | [tests/avocado/replay_kernel.py:26-75]() |
| `LinuxTest` | Higher-level class for booting full cloud images with SSH support. | [tests/avocado/boot_linux.py:19-23]() |

### Record/Replay and Reverse Debugging
QEMU's deterministic execution features are validated through specialized Avocado tests.

*   **`ReplayKernelBase`**: Executes a guest twice. The first pass uses `-icount rr=record` to save execution traces to a file. The second pass uses `rr=replay` to ensure the execution path is identical [tests/avocado/replay_kernel.py:53-58]().
*   **`ReverseDebugging`**: Extends the replay logic by attaching GDB to a replaying instance. It validates that `ReverseStep` and `ReverseContinue` commands correctly navigate the execution history by comparing Program Counter (`PC`) values against a recorded forward-execution log [tests/avocado/reverse_debugging.py:130-157]().

**Sources:** [tests/avocado/boot_linux_console.py:93-118](), [tests/avocado/replay_kernel.py:1-40](), [tests/avocado/reverse_debugging.py:22-60]()

---

## 3. Data Flow: From Test to Emulator

The following diagram illustrates how a functional test interacts with the QEMU binary and the guest environment.

**Functional Test Execution Flow**
```mermaid
graph TD
    subgraph "Test Process (Python)"
        A["Test Class (e.g., AST1030Machine)"] --> B["Asset.fetch()"]
        B --> C["QEMUMachine.launch()"]
        C --> D["exec_command_and_wait_for_pattern()"]
    end

    subgraph "Host OS"
        C -- "Spawn Process" --> E["qemu-system-xtensa / riscv32"]
        E -- "stdio / unix socket" --> F["Serial Console"]
        E -- "unix socket" --> G["QMP Monitor"]
    end

    subgraph "Guest Execution"
        E --> H["Guest Kernel / Firmware"]
        H --> I["Output to UART"]
    end

    F -. "Read Pattern" .-> D
    G -. "JSON Response" .-> A
    I --> F
```
**Sources:** [tests/functional/test_arm_aspeed.py:29-45](), [tests/functional/qemu_test/utils.py:71-78](), [tests/avocado/boot_linux_console.py:111-117]()

---

## 4. Implementation Detail: Resource Extraction

Tests often need to extract kernels from distribution packages (DEB/RPM) or compressed archives.

**Resource Extraction Logic**
```mermaid
graph LR
    subgraph "Extraction Methods"
        DR["extract_from_deb()"] -- "ar + tar" --> WD["workdir"]
        RR["extract_from_rpm()"] -- "rpm2cpio + cpio" --> WD
        LZ["lzma_uncompress()"] -- "shutil.copyfileobj" --> WD
        AE["archive_extract()"] -- "tarfile.extract" --> WD
    end

    subgraph "Entities"
        WD["self.workdir"]
        QA["Asset (Remote URL)"]
    end

    QA -- "fetch()" --> DR
    QA -- "fetch()" --> RR
    QA -- "fetch()" --> LZ
```

### Key Functions
*   **`wait_for_console_pattern`**: Polls the serial console until a specific string is found or a failure pattern (like "Kernel panic") is detected [tests/avocado/boot_linux_console.py:51-55]().
*   **`interrupt_interactive_console_until_pattern`**: Simulates user input to break into bootloader prompts [tests/functional/test_aarch64_sbsaref.py:102]().
*   **`vm.add_args`**: Appends command-line arguments to the QEMU invocation, such as `-kernel`, `-drive`, or `-icount` [tests/avocado/replay_kernel.py:53-60]().

**Sources:** [tests/avocado/boot_linux_console.py:56-91](), [tests/functional/qemu_test/utils.py:60-70](), [tests/functional/test_aarch64_sbsaref.py:19-53]()

---

## 5. Summary of Test Categories

| Category | Location | Runner | Primary Purpose |
| :--- | :--- | :--- | :--- |
| **Functional** | `tests/functional/` | Meson/Pytest | Architecture-specific boot tests, device validation. |
| **Avocado** | `tests/avocado/` | Avocado | Complex multi-stage tests, Record/Replay, GDB reverse debugging. |
| **I/O Tests** | `tests/qemu-iotests/` | `./check` | Block layer, disk formats (qcow2), and mirror jobs [tests/qemu-iotests/235](). |
| **Crash Test** | `scripts/device-crash-test` | Python | Iterates through all machine/device combinations to find crashes [scripts/device-crash-test:23-25](). |

**Sources:** [tests/functional/meson.build:39-61](), [MAINTAINERS:218](), [scripts/device-crash-test:74-85]()

---

# Page: Supporting Libraries and Utilities

# Supporting Libraries and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/hostmem-epc.c](backends/hostmem-epc.c)
- [backends/hostmem-file.c](backends/hostmem-file.c)
- [backends/hostmem-memfd.c](backends/hostmem-memfd.c)
- [backends/hostmem-ram.c](backends/hostmem-ram.c)
- [backends/hostmem.c](backends/hostmem.c)
- [hw/dma/pl330.c](hw/dma/pl330.c)
- [hw/dma/xlnx_dpdma.c](hw/dma/xlnx_dpdma.c)
- [include/hw/i386/hostmem-epc.h](include/hw/i386/hostmem-epc.h)
- [include/net/filter.h](include/net/filter.h)
- [include/qapi/util.h](include/qapi/util.h)
- [include/qemu/async-teardown.h](include/qemu/async-teardown.h)
- [include/qemu/atomic.h](include/qemu/atomic.h)
- [include/qemu/compiler.h](include/qemu/compiler.h)
- [include/qemu/cutils.h](include/qemu/cutils.h)
- [include/qemu/envlist.h](include/qemu/envlist.h)
- [include/qemu/iov.h](include/qemu/iov.h)
- [include/qemu/mmap-alloc.h](include/qemu/mmap-alloc.h)
- [include/qemu/osdep.h](include/qemu/osdep.h)
- [include/qemu/queue.h](include/qemu/queue.h)
- [include/qemu/rcu_queue.h](include/qemu/rcu_queue.h)
- [include/sysemu/hostmem.h](include/sysemu/hostmem.h)
- [include/sysemu/os-posix.h](include/sysemu/os-posix.h)
- [include/sysemu/os-win32.h](include/sysemu/os-win32.h)
- [monitor/fds.c](monitor/fds.c)
- [net/filter.c](net/filter.c)
- [os-posix.c](os-posix.c)
- [os-win32.c](os-win32.c)
- [qapi/compat.json](qapi/compat.json)
- [qapi/qapi-util.c](qapi/qapi-util.c)
- [scripts/checkpatch.pl](scripts/checkpatch.pl)
- [scripts/clean-header-guards.pl](scripts/clean-header-guards.pl)
- [scripts/cleanup-trace-events.pl](scripts/cleanup-trace-events.pl)
- [scripts/cocci-macro-file.h](scripts/cocci-macro-file.h)
- [scripts/disas-objdump.pl](scripts/disas-objdump.pl)
- [scripts/get_maintainer.pl](scripts/get_maintainer.pl)
- [scripts/shaderinclude.py](scripts/shaderinclude.py)
- [stubs/fdset.c](stubs/fdset.c)
- [stubs/monitor-internal.c](stubs/monitor-internal.c)
- [subprojects/libvhost-user/include/compiler.h](subprojects/libvhost-user/include/compiler.h)
- [util/bitops.c](util/bitops.c)
- [util/cutils.c](util/cutils.c)
- [util/envlist.c](util/envlist.c)
- [util/hexdump.c](util/hexdump.c)
- [util/iov.c](util/iov.c)
- [util/memalign.c](util/memalign.c)
- [util/mmap-alloc.c](util/mmap-alloc.c)
- [util/osdep.c](util/osdep.c)
- [util/oslib-posix.c](util/oslib-posix.c)
- [util/oslib-win32.c](util/oslib-win32.c)

</details>



QEMU relies on a vast collection of cross-cutting utility libraries and infrastructure components that provide platform abstraction, data structure management, and specialized services like cryptography and guest-host communication. These utilities ensure that the core emulation engine and device models remain portable across Linux, BSD, and Windows hosts.

## Platform Abstraction and Core Utilities

At the lowest level, QEMU uses an OS dependency layer to normalize behavior across different host operating systems. The primary entry point for any C file in the codebase is `qemu/osdep.h`, which handles system includes and platform-specific fixes [include/qemu/osdep.h:1-28]().

### OS Portability Layer
The abstraction is divided into POSIX and Windows implementations:
*   **POSIX**: Handles signal management (e.g., `SIGPIPE` ignoring), process daemonization, and UID/GID switching [os-posix.c:43-67, 137-172]().
*   **Windows**: Provides compatibility wrappers for functions like `gmtime_r` and `localtime_r`, and maps Windows socket errors to standard `errno` values [util/oslib-win32.c:78-102, 104-178]().

### Common C Utilities (`cutils`)
The `util/cutils.c` library supplements the standard C library with safe string manipulation and unit conversion functions:
*   **String Handling**: Functions like `pstrcpy` and `pstrcat` guarantee NUL termination and prevent buffer overflows [util/cutils.c:62-87]().
*   **Size Parsing**: `qemu_strtosz` converts human-readable strings (e.g., "512M", "1G") into byte counts [util/cutils.c:223-245]().
*   **Memory Helpers**: `buffer_is_zero` provides optimized checks to determine if a memory block is empty [include/qemu/cutils.h:194-200]().

### I/O Vectors (IOV)
QEMU extensively uses scatter-gather I/O via the `iovec` structure. The `util/iov.c` utility provides helpers to copy data between linearized buffers and `iovec` structures, as well as sending/receiving `iovec` data over sockets [util/iov.c:25-61, 146-157]().

**Entity Mapping: Utility Infrastructure**
```mermaid
graph TD
    subgraph "Core Abstraction"
        OSDEP["include/qemu/osdep.h"]
        COMPILER["include/qemu/compiler.h"]
        ATOMIC["include/qemu/atomic.h"]
    end

    subgraph "OS Implementations"
        POSIX["os-posix.c"]
        WIN32["os-win32.c"]
    end

    subgraph "Utility Libraries"
        CUTILS["util/cutils.c"]
        IOV["util/iov.c"]
        HOSTMEM["backends/hostmem.c"]
    end

    OSDEP --> POSIX
    OSDEP --> WIN32
    POSIX --> CUTILS
    WIN32 --> CUTILS
    CUTILS --> IOV
```
Sources: [include/qemu/osdep.h:1-28](), [include/qemu/compiler.h:1-41](), [include/qemu/atomic.h:15-50](), [util/cutils.c:1-54](), [util/iov.c:1-24]().

---

## Subsystem Overview

Detailed documentation for major utility subsystems is found in the following child pages:

### [Cryptography, TLS, and Authorization](#11.1)
Documents the `crypto/` library, providing a unified API for AES, SHA, RSA, and HMAC, regardless of whether the backend is GnuTLS, Nettle, or GCrypt. It also covers the `authz/` framework for Access Control Lists (ACL) and the `io/` channel abstraction for TLS and WebSockets.
*   **Key Files**: `crypto/`, `authz/`, `io/`

### [Chardev, I/O Channels, and Sockets](#11.2)
Covers the character device (`chardev`) abstraction used for serial ports, consoles, and multiplexing. It details the `QIOChannel` hierarchy (socket, file, TLS) and the `qemu-sockets` utility for managing network connections.
*   **Key Files**: `chardev/`, `include/io/channel.h`, `util/qemu-sockets.c`

### [Softfloat, GDB Stub, Plugins, and Replay](#11.3)
Documents specialized infrastructure:
*   **Softfloat**: A software implementation of IEEE 754 floating-point math [fpu/softfloat.c]().
*   **GDB Stub**: The remote serial protocol implementation for guest debugging [gdbstub/]().
*   **Plugins**: The dynamic instrumentation API [plugins/api.c]().
*   **Replay**: Infrastructure for deterministic record and replay of execution [replay/]().

### [Python SDK, Rust Bindings, and Scripting Tools](#11.4)
Details the developer tooling and modern language integrations:
*   **Python**: The `qemu` package for QMP interaction and machine orchestration [python/qemu/]().
*   **Rust**: The emerging `qemu-api` crate for safe device modeling.
*   **Scripts**: Maintenance tools like `checkpatch.pl` [scripts/checkpatch.pl:1-83]() and the QAPI code generators.

---

## Host Memory Management

QEMU manages host memory through the `HostMemoryBackend` hierarchy, allowing memory to be backed by regular RAM, hugepages, or files (memfd).

| Class Type | Implementation File | Purpose |
| :--- | :--- | :--- |
| `TYPE_MEMORY_BACKEND_RAM` | `backends/hostmem-ram.c` | Standard anonymous RAM |
| `TYPE_MEMORY_BACKEND_FILE` | `backends/hostmem-file.c` | File-backed memory (mmap) |
| `TYPE_MEMORY_BACKEND_MEMFD` | `backends/hostmem-memfd.c` | Linux memfd-backed memory |

The base class `HostMemoryBackend` provides common properties like `size`, `merge` (KSM), and `dump` (inclusion in core dumps) [backends/hostmem.c:50-82, 162-222]().

**Code Logic: Memory Allocation Path**
```mermaid
sequenceDiagram
    participant App as QEMU Application
    participant HMB as HostMemoryBackend
    participant OSL as util/oslib-posix.c
    participant SYS as System Call

    App->>HMB: host_memory_backend_set_size()
    HMB->>OSL: qemu_anon_ram_alloc()
    Note over OSL: Calculates Alignment
    OSL->>OSL: qemu_ram_mmap()
    OSL->>SYS: mmap(MAP_ANON | MAP_PRIVATE)
    SYS-->>App: Return Pointer
```
Sources: [backends/hostmem.c:50-82](), [util/oslib-posix.c:192-210](), [util/oslib-win32.c:47-68]().

---

# Page: Cryptography, TLS, and Authorization

# Cryptography, TLS, and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/io/channel-buffer.h](include/io/channel-buffer.h)
- [include/io/channel-command.h](include/io/channel-command.h)
- [include/io/channel-file.h](include/io/channel-file.h)
- [include/io/channel-socket.h](include/io/channel-socket.h)
- [include/io/channel-tls.h](include/io/channel-tls.h)
- [include/io/channel-util.h](include/io/channel-util.h)
- [include/io/channel-watch.h](include/io/channel-watch.h)
- [include/io/channel-websock.h](include/io/channel-websock.h)
- [include/io/channel.h](include/io/channel.h)
- [include/io/task.h](include/io/task.h)
- [include/qemu/sockets.h](include/qemu/sockets.h)
- [io/channel-buffer.c](io/channel-buffer.c)
- [io/channel-command.c](io/channel-command.c)
- [io/channel-file.c](io/channel-file.c)
- [io/channel-socket.c](io/channel-socket.c)
- [io/channel-tls.c](io/channel-tls.c)
- [io/channel-util.c](io/channel-util.c)
- [io/channel-watch.c](io/channel-watch.c)
- [io/channel-websock.c](io/channel-websock.c)
- [io/channel.c](io/channel.c)
- [io/dns-resolver.c](io/dns-resolver.c)
- [io/task.c](io/task.c)
- [io/trace-events](io/trace-events)
- [qapi/sockets.json](qapi/sockets.json)
- [util/qemu-sockets.c](util/qemu-sockets.c)

</details>



The `crypto/`, `authz/`, and `io/` libraries provide a unified infrastructure for secure communication, data encryption, and access control within QEMU. This subsystem abstracts host-specific implementations (such as GnuTLS, Nettle, or GCrypt) into a consistent API used by the block layer (LUKS), network services (VNC, migration), and character devices.

## I/O Channel Abstraction

The `QIOChannel` class is the foundational abstraction for all I/O operations. Inspired by `GIOChannel` but integrated with the QEMU Object Model (QOM), it supports asynchronous I/O, coroutines, and file descriptor passing.

### Channel Hierarchy and Types

QEMU implements several channel types to handle different transport protocols:

| Channel Type | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Socket** | `QIOChannelSocket` | Wraps IPv4/IPv6, UNIX, and VSOCK sockets. |
| **TLS** | `QIOChannelTLS` | Provides a TLS session layer over a "master" channel. |
| **WebSocket** | `QIOChannelWebsock` | Implements the WebSocket protocol (RFC 6455) for VNC/Web access. |
| **File** | `QIOChannelFile` | Standard file I/O with support for seeking. |
| **Command** | `QIOChannelCommand` | I/O with external processes via pipes (stdin/stdout). |
| **Buffer** | `QIOChannelBuffer` | In-memory I/O for testing or internal data buffering. |

### Data Flow: TLS over Socket

The following diagram illustrates how `QIOChannelTLS` wraps a `QIOChannelSocket` to provide secure communication.

**I/O Channel Layering and TLS Handshake**
```mermaid
graph TD
    subgraph "Application Layer"
        VNC["VNC Server / Migration"]
    end

    subgraph "QIOChannel Framework"
        TLS["QIOChannelTLS (TYPE_QIO_CHANNEL_TLS)"]
        SOC["QIOChannelSocket (TYPE_QIO_CHANNEL_SOCKET)"]
    end

    subgraph "Crypto Library"
        SESS["QCryptoTLSSession"]
        CREDS["QCryptoTLSCreds"]
    end

    VNC -->|Read/Write| TLS
    TLS -->|Encrypts/Decrypts| SESS
    SESS -->|Validates| CREDS
    TLS -->|Encapsulated I/O| SOC
    SOC -->|System Calls| OS["Host OS (sendmsg/recvmsg)"]

    %% Handshake Flow
    TLS -.->|qio_channel_tls_handshake| SESS
```
**Sources:** [io/channel.h:79-93](), [io/channel-tls.c:64-105](), [io/channel-socket.c:58-79]()

## Cryptography and TLS Sessions

The `crypto/` library handles the heavy lifting of encryption and identity management. It separates "Credentials" (long-lived objects like certificates or PSKs) from "Sessions" (ephemeral state for a specific connection).

### TLS Credentials and Sessions
*   **`QCryptoTLSCreds`**: Abstract base class for identities. Subclasses handle X.509 certificates or Pre-Shared Keys (PSK).
*   **`QCryptoTLSSession`**: Manages the GnuTLS state machine. It is initialized using credentials and used by `QIOChannelTLS` to perform the handshake and data transformation [io/channel-tls.c:83-97]().

### Block Encryption
The block layer uses the crypto library to implement LUKS (Linux Unified Key Setup). It utilizes `QCryptoBlock` to manage disk encryption sectors, relying on underlying providers for AES, SHA-256, and HMAC operations.

**Sources:** [io/channel-tls.h:24-30](), [include/io/channel-tls.h:48-55]()

## Authorization Framework (`authz/`)

The `authz/` library provides a mechanism to validate client identities (e.g., a TLS certificate Distinguished Name or a SASL username) against local policies.

*   **`QAuthZ`**: The base object for authorization checks.
*   **`QAuthZList`**: A simple Access Control List (ACL) that matches identities against a set of rules (allow/deny).
*   **`QAuthZPAM`**: Integrates with the host's Pluggable Authentication Modules (PAM) for complex authentication logic.

In a typical flow, once `QIOChannelTLS` completes a handshake, it retrieves the client's identity from the `QCryptoTLSSession` and passes it to a `QAuthZ` object for validation [io/channel-tls.c:177-183]().

**Sources:** [io/channel-tls.c:160-211]()

## Asynchronous Task Infrastructure (`QIOTask`)

Since cryptographic operations (like DNS resolution or TLS handshakes) can be blocking, the `io/` library provides `QIOTask` to handle background execution.

### Task Execution Model
`QIOTask` allows a function to be run in a separate thread while reporting completion back to the main event loop. This prevents the QEMU monitor or VCPU threads from stalling during network setup.

**Code Entity Mapping: Async Socket Connection**
```mermaid
sequenceDiagram
    participant App as "Application (e.g. nbd.c)"
    participant QIOSock as "QIOChannelSocket"
    participant QTask as "QIOTask"
    participant Thread as "io-task-worker (Thread)"

    App->>QIOSock: qio_channel_socket_connect_async()
    QIOSock->>QTask: qio_task_new()
    QIOSock->>QTask: qio_task_run_in_thread(worker: qio_channel_socket_connect_worker)
    QTask->>Thread: qemu_thread_create()
    
    Note over Thread: Blocks on DNS / connect()
    Thread->>Thread: socket_connect()
    
    Thread->>QTask: qio_task_complete()
    QTask->>App: Callback Function (QIOTaskFunc)
```
**Sources:** [io/task.c:150-176](), [io/channel-socket.c:197-218](), [include/io/task.h:145-195]()

## Socket Management Utilities

`util/qemu-sockets.c` provides high-level helpers for address parsing and socket creation, supporting the `SocketAddress` QAPI union [qapi/sockets.json:216-231]().

### Key Functions
*   **`socket_parse`**: Converts a string (e.g., "localhost:1234") into a `SocketAddress` object [util/qemu-sockets.c:1115-1130]().
*   **`socket_connect` / `socket_listen`**: Handles the low-level logic of `getaddrinfo`, `bind`, and `connect`, including IPv4/IPv6 dual-stack logic [util/qemu-sockets.c:126-158]().
*   **`inet_ai_family_from_address`**: Implements the logic for selecting PF_INET vs PF_INET6 based on user configuration [util/qemu-sockets.c:126-158]().

### Zero-Copy Support
For high-performance networking (notably in migration), `QIOChannelSocket` supports `MSG_ZEROCOPY` on Linux hosts. This is enabled via `qio_channel_set_feature(..., QIO_CHANNEL_FEATURE_WRITE_ZERO_COPY)` when the host kernel supports it [io/channel-socket.c:167-175]().

**Sources:** [util/qemu-sockets.c:1-158](), [include/qemu/sockets.h:71-77](), [io/channel-socket.c:148-181]()

---

# Page: Chardev, I/O Channels, and Sockets

# Chardev, I/O Channels, and Sockets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chardev/char-console.c](chardev/char-console.c)
- [chardev/char-fd.c](chardev/char-fd.c)
- [chardev/char-fe.c](chardev/char-fe.c)
- [chardev/char-file.c](chardev/char-file.c)
- [chardev/char-io.c](chardev/char-io.c)
- [chardev/char-mux.c](chardev/char-mux.c)
- [chardev/char-pipe.c](chardev/char-pipe.c)
- [chardev/char-pty.c](chardev/char-pty.c)
- [chardev/char-serial.c](chardev/char-serial.c)
- [chardev/char-socket.c](chardev/char-socket.c)
- [chardev/char-stdio.c](chardev/char-stdio.c)
- [chardev/char-udp.c](chardev/char-udp.c)
- [chardev/char-win.c](chardev/char-win.c)
- [chardev/char.c](chardev/char.c)
- [chardev/chardev-internal.h](chardev/chardev-internal.h)
- [include/chardev/char-fd.h](include/chardev/char-fd.h)
- [include/chardev/char-fe.h](include/chardev/char-fe.h)
- [include/chardev/char.h](include/chardev/char.h)
- [include/io/channel-buffer.h](include/io/channel-buffer.h)
- [include/io/channel-command.h](include/io/channel-command.h)
- [include/io/channel-file.h](include/io/channel-file.h)
- [include/io/channel-socket.h](include/io/channel-socket.h)
- [include/io/channel-tls.h](include/io/channel-tls.h)
- [include/io/channel-util.h](include/io/channel-util.h)
- [include/io/channel-watch.h](include/io/channel-watch.h)
- [include/io/channel-websock.h](include/io/channel-websock.h)
- [include/io/channel.h](include/io/channel.h)
- [include/io/task.h](include/io/task.h)
- [include/qemu/sockets.h](include/qemu/sockets.h)
- [io/channel-buffer.c](io/channel-buffer.c)
- [io/channel-command.c](io/channel-command.c)
- [io/channel-file.c](io/channel-file.c)
- [io/channel-socket.c](io/channel-socket.c)
- [io/channel-tls.c](io/channel-tls.c)
- [io/channel-util.c](io/channel-util.c)
- [io/channel-watch.c](io/channel-watch.c)
- [io/channel-websock.c](io/channel-websock.c)
- [io/channel.c](io/channel.c)
- [io/dns-resolver.c](io/dns-resolver.c)
- [io/task.c](io/task.c)
- [io/trace-events](io/trace-events)
- [qapi/sockets.json](qapi/sockets.json)
- [stubs/qmp-quit.c](stubs/qmp-quit.c)
- [util/qemu-sockets.c](util/qemu-sockets.c)

</details>



This page documents the multi-layered communication infrastructure in QEMU used for guest serial ports, monitor interfaces, and network-based backends. The architecture is divided into three distinct layers: the high-level **Chardev** abstraction, the intermediate **QIOChannel** framework, and the low-level **qemu-sockets** utility.

## 1. The Chardev Layer

The `Chardev` (Character Device) layer provides a unified interface for guest devices (frontends) to communicate with various host backends (e.g., TCP sockets, files, TTYs, or muxes).

### 1.1 Core Components
*   **Chardev**: The base class for all character device backends [include/chardev/char.h:59-73](). It manages the lifecycle, write locks, and event notification to the frontend.
*   **CharBackend**: Represents the frontend's "plug" into a `Chardev` [include/chardev/char.h:18](). A frontend (like a serial port) holds a `CharBackend` to interact with the underlying `Chardev`.
*   **ChardevClass**: Defines the virtual method table for backends, including `chr_write`, `chr_sync_read`, and `chr_update_read_handler` [chardev/char.c:115-116]().

### 1.2 Data Flow: Frontend to Backend
When a guest device writes data, it calls `qemu_chr_fe_write()`, which eventually triggers the backend's implementation.

| Function | File | Description |
|:---|:---|:---|
| `qemu_chr_fe_write` | [chardev/char-fe.c:33]() | Frontend entry point for non-blocking writes. |
| `qemu_chr_write` | [chardev/char.c:162]() | Top-level write handler, manages replay/record logic. |
| `qemu_chr_write_buffer`| [chardev/char.c:111]() | Internal loop that calls the backend's `chr_write` and logs data. |

### 1.3 Muxing and Control
The `MuxChardev` allows multiple frontends (e.g., a guest console and a QMP monitor) to share a single physical `Chardev` [chardev/char-mux.c:45]().
*   **Escape Sequences**: `term_escape_char` (default `Ctrl-a`) is used to switch focus between frontends [chardev/char-mux.c:99-154]().
*   **Focus Management**: `mux_set_focus` determines which frontend receives input from the backend [chardev/char-mux.c:182]().

**Sources:** [include/chardev/char.h](), [chardev/char.c](), [chardev/char-fe.c](), [chardev/char-mux.c]()

---

## 2. I/O Channels (QIOChannel)

The `QIOChannel` framework provides an object-oriented API for performing I/O on various streams. It is inspired by GLib's `GIOChannel` but integrated with the QEMU Object Model (QOM).

### 2.1 Class Hierarchy
`QIOChannel` is an abstract base class [include/io/channel.h:28-30](). Key implementations include:
*   **QIOChannelSocket**: Wraps network sockets (TCP, UDP, Unix, VSOCK) [io/channel-socket.c:58]().
*   **QIOChannelFile**: Wraps file descriptors for files, pipes, and PTYs [chardev/char-pty.c:93]().
*   **QIOChannelTLS**: Provides a transparent TLS encryption layer over another channel.
*   **QIOChannelWebsock**: Implements the WebSocket protocol encapsulation [io/channel-websock.c:128]().

### 2.2 Bridge: Chardev to I/O Channels
Socket-based Chardevs (`SocketChardev`) use a `QIOChannel` to perform actual I/O.

**Mapping Chardev to QIOChannel:**
```mermaid
graph TD
    subgraph "Frontend Space"
        A["Serial Device"] -- "qemu_chr_fe_write()" --> B["CharBackend"]
    end

    subgraph "Chardev Space (chardev/)"
        B -- "s->be" --> C["Chardev (SocketChardev)"]
        C -- "tcp_chr_write()" --> D["QIOChannel (s->ioc)"]
    end

    subgraph "I/O Channel Space (io/)"
        D -- "qio_channel_writev()" --> E["QIOChannelSocket"]
        E -- "sendmsg()" --> F["Host OS Kernel"]
    end

    style C stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [include/io/channel.h](), [io/channel.c](), [chardev/char-socket.c]()

---

## 3. Sockets and Address Parsing

The `qemu-sockets.c` utility provides high-level helpers for parsing addresses and managing connections, abstracting the differences between IPv4, IPv6, and Unix domains.

### 3.1 Address Structures
QEMU uses QAPI-generated structures to represent addresses:
*   **SocketAddress**: A union of `InetSocketAddress`, `UnixSocketAddress`, `VsockSocketAddress`, and `String` (for file descriptors) [include/qemu/sockets.h:72]().
*   **InetSocketAddress**: Contains host, port, and protocol flags (numeric, keep-alive, etc.) [util/qemu-sockets.c:126]().

### 3.2 Key Utility Functions
*   **`socket_parse`**: Converts a string (e.g., "localhost:1234") into a `SocketAddress` object [include/qemu/sockets.h:72]().
*   **`socket_connect`**: High-level helper that performs a synchronous connection based on a `SocketAddress` [util/qemu-sockets.c:73]().
*   **`inet_ai_family_from_address`**: Logic for determining `PF_INET` vs `PF_INET6` based on user flags [util/qemu-sockets.c:126-158]().

### 3.3 Connection Management Flow
The `QIOChannelSocket` often uses these utilities to establish connections.

```mermaid
sequenceDiagram
    participant App as "Chardev/Migration"
    participant QIO as "QIOChannelSocket"
    participant QS as "qemu-sockets.c"
    participant Sys as "OS Sockets"

    App->>QIO: qio_channel_socket_connect_sync(addr)
    QIO->>QS: socket_connect(addr)
    QS->>QS: inet_ai_family_from_address()
    QS->>Sys: socket()
    QS->>Sys: connect()
    Sys-->>QS: fd
    QS-->>QIO: fd
    QIO->>QIO: qio_channel_socket_set_fd(fd)
```
**Sources:** [util/qemu-sockets.c](), [include/qemu/sockets.h](), [io/channel-socket.c:148-181]()

---

## 4. Implementation Details

### 4.1 Socket Chardev State Machine
`SocketChardev` manages complex states for reconnection and telnet negotiation [chardev/char-socket.c:44-57]().

*   **`TCP_CHARDEV_STATE_DISCONNECTED`**: No active connection; if `reconnect` is set, a timer is active [chardev/char-socket.c:73-82]().
*   **`TCP_CHARDEV_STATE_CONNECTING`**: Asynchronous connection in progress.
*   **`TCP_CHARDEV_STATE_CONNECTED`**: Channel is ready for data transfer.

### 4.2 Telnet and TN3270 Negotiation
The socket backend intercepts IAC (Interpret As Command) bytes to handle protocol negotiation (e.g., echoing, binary mode) before passing data to the frontend [chardev/char-socket.c:154-198]().

### 4.3 PTY (Pseudo-Terminal) Implementation
The PTY backend (`char-pty.c`) creates a host PTY and manages a timer to detect when a client connects/disconnects from the slave end [chardev/char-pty.c:178-202]().
*   **`pty_chr_rearm_timer`**: Polls the PTY status every 1000ms if disconnected [chardev/char-pty.c:188]().

**Sources:** [chardev/char-socket.c](), [chardev/char-pty.c](), [util/qemu-sockets.c]()

---

# Page: Softfloat, GDB Stub, Plugins, and Replay

# Softfloat, GDB Stub, Plugins, and Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fpu/softfloat-parts-addsub.c.inc](fpu/softfloat-parts-addsub.c.inc)
- [fpu/softfloat-parts.c.inc](fpu/softfloat-parts.c.inc)
- [fpu/softfloat-specialize.c.inc](fpu/softfloat-specialize.c.inc)
- [fpu/softfloat.c](fpu/softfloat.c)
- [include/exec/gdbstub.h](include/exec/gdbstub.h)
- [include/fpu/softfloat-helpers.h](include/fpu/softfloat-helpers.h)
- [include/fpu/softfloat-macros.h](include/fpu/softfloat-macros.h)
- [include/fpu/softfloat-types.h](include/fpu/softfloat-types.h)
- [include/fpu/softfloat.h](include/fpu/softfloat.h)
- [include/semihosting/console.h](include/semihosting/console.h)
- [include/semihosting/semihost.h](include/semihosting/semihost.h)
- [include/semihosting/syscalls.h](include/semihosting/syscalls.h)
- [include/semihosting/uaccess.h](include/semihosting/uaccess.h)
- [linux-user/exit.c](linux-user/exit.c)
- [linux-user/semihost.c](linux-user/semihost.c)
- [semihosting/arm-compat-semi.c](semihosting/arm-compat-semi.c)
- [semihosting/config.c](semihosting/config.c)
- [semihosting/console.c](semihosting/console.c)
- [semihosting/guestfd.c](semihosting/guestfd.c)
- [semihosting/meson.build](semihosting/meson.build)
- [semihosting/stubs-all.c](semihosting/stubs-all.c)
- [semihosting/stubs-system.c](semihosting/stubs-system.c)
- [semihosting/syscalls.c](semihosting/syscalls.c)
- [semihosting/uaccess.c](semihosting/uaccess.c)
- [target/m68k/m68k-semi.c](target/m68k/m68k-semi.c)
- [target/mips/tcg/sysemu/mips-semi.c](target/mips/tcg/sysemu/mips-semi.c)
- [tests/fp/fp-bench.c](tests/fp/fp-bench.c)
- [tests/fp/fp-test-log2.c](tests/fp/fp-test-log2.c)
- [tests/fp/fp-test.c](tests/fp/fp-test.c)
- [tests/fp/meson.build](tests/fp/meson.build)
- [tests/fp/wrap.c.inc](tests/fp/wrap.c.inc)
- [tests/tcg/m68k/Makefile.target](tests/tcg/m68k/Makefile.target)
- [tests/tcg/m68k/denormal.c](tests/tcg/m68k/denormal.c)
- [tests/tcg/m68k/trap.c](tests/tcg/m68k/trap.c)

</details>



This page documents the core cross-cutting subsystems in QEMU that provide mathematical precision, debugging capabilities, dynamic analysis, and execution determinism. These components are utilized by all CPU targets, including the Espressif Xtensa and RISC-V implementations.

## Softfloat: Software Floating-Point Library

QEMU uses a specialized version of the Berkeley SoftFloat library to ensure identical floating-point behavior across different host architectures [fpu/softfloat.c:1-16](). It supports IEEE 754 standard operations for half (`float16`), single (`float32`), double (`float64`), and quad (`float128`) precision, as well as bfloat16 and extended precision formats [include/fpu/softfloat-types.h:87-118]().

### Hardfloat Optimization
To improve performance, QEMU implements "Hardfloat." This technique leverages the host FPU for operations when it is safe to do so—specifically when operands are normal numbers and the result is guaranteed not to overflow or underflow in a way that differs from the guest's expected exception handling [fpu/softfloat.c:100-128]().

### Internal Data Flow: Deconstruction and Canonicalization
The library operates by deconstructing floating-point numbers into a common `FloatParts` structure consisting of a class (Zero, Normal, Inf, NaN), sign, unbiased exponent, and normalized fraction [fpu/softfloat-parts.c.inc:108-136]().

1.  **Unpack**: Convert target-specific bits to `FloatParts`.
2.  **Execute**: Perform arithmetic on the raw fraction and exponent.
3.  **Canonicalize**: Handle special values (NaNs, Infinities) and normalize results [fpu/softfloat-parts.c.inc:108-136]().
4.  **Round and Pack**: Apply rounding modes (e.g., `float_round_nearest_even`) and convert back to the target format [fpu/softfloat-parts.c.inc:144-194]().

### Architecture Specialization
Softfloat allows targets like Xtensa to define specific NaN propagation rules and signaling NaN (sNaN) behaviors [fpu/softfloat-specialize.c.inc:86-111](). For example, Xtensa can configure whether the sNaN bit is one or zero via the `float_status` structure [fpu/softfloat-specialize.c.inc:88-92]().

**Softfloat Entity Mapping**
| Code Entity | Role | Source |
| :--- | :--- | :--- |
| `float_status` | Context holding rounding modes and exception flags | [include/fpu/softfloat-types.h:176]() |
| `FloatParts64` | Decomposed 64-bit float for internal processing | [fpu/softfloat-specialize.c.inc:132]() |
| `float_raise()` | Sets floating-point exception flags in the status struct | [include/fpu/softfloat.h:104-107]() |
| `partsN(canonicalize)` | Normalizes the internal representation | [fpu/softfloat-parts.c.inc:108]() |

**Sources:** [fpu/softfloat.c](), [include/fpu/softfloat.h](), [include/fpu/softfloat-types.h](), [fpu/softfloat-parts.c.inc](), [fpu/softfloat-specialize.c.inc]()

## GDB Stub and Semihosting

The `gdbstub` provides a remote GDB protocol interface, allowing developers to debug guest code (including ESP-IDF applications) using standard tools like `xtensa-esp32-elf-gdb`.

### GDB Feature Registration
CPU targets register their register sets with the stub using XML descriptions. This allows GDB to understand the register layout of complex SoCs like the ESP32-S3 [include/exec/gdbstub.h:4-10]().

*   `gdb_register_coprocessor()`: Adds supplemental registers (like Xtensa TIE) to the GDB view [include/exec/gdbstub.h:39-41]().
*   `GDBFeatureBuilder`: A helper used to dynamically construct XML feature descriptions [include/exec/gdbstub.h:12-17]().

### Semihosting Integration
Semihosting allows a guest program to use the host's I/O facilities (e.g., printing to the QEMU console, reading host files). This is often implemented by intercepting specific instructions or "magic" sequences and routing them through the `gdbstub` if a debugger is attached [semihosting/arm-compat-semi.c:36-42]().

**Semihosting and GDB Flow**
```mermaid
graph TD
    subgraph "Guest Space"
        A["Guest Instruction (e.g. BREAK 1)"] --> B["CPU Exception Handler"]
    end

    subgraph "QEMU Core"
        B --> C["do_m68k_semihosting / mips_semihosting"]
        C --> D{"Target Syscall?"}
        D -- "TARGET_SYS_OPEN" --> E["semihost_sys_open"]
        D -- "TARGET_SYS_WRITE" --> F["semihost_sys_write"]
    end

    subgraph "External"
        E --> G["gdb_do_syscall"]
        F --> G
        G --> H["GDB Remote Protocol (R-packet)"]
    end
```
**Sources:** [include/exec/gdbstub.h](), [semihosting/arm-compat-semi.c](), [semihosting/syscalls.c](), [target/m68k/m68k-semi.c](), [target/mips/tcg/sysemu/mips-semi.c]()

## QEMU Plugins

The Plugin API (`plugins/api.c`) provides a stable interface for dynamic instrumentation. This is used for tasks like instruction counting, memory access tracing, and cache simulation without modifying the core QEMU source.

### Plugin Execution Lifecycle
1.  **Translation**: When TCG translates a block, it calls plugin hooks (e.g., `vcpu_tb_trans`). Plugins can then inject "callbacks" to be executed when that code actually runs.
2.  **Execution**: As the guest runs, the injected callbacks fire, allowing the plugin to inspect CPU state or memory.

**Key Plugin API Entities**
| Function/Type | Description |
| :--- | :--- |
| `qemu_plugin_register_vcpu_insn_exec_cb` | Registers a callback for every time an instruction executes. |
| `qemu_plugin_register_vcpu_mem_cb` | Instruments memory loads/stores. |
| `qemu_info_t` | Structure passed to the plugin on load containing QEMU version and capabilities. |

## Deterministic Record and Replay

The Replay subsystem (`replay/`) ensures that an execution trace is perfectly reproducible. This is critical for debugging intermittent race conditions in multi-core ESP32 environments.

### Implementation Mechanism
Record/Replay works by capturing all non-deterministic inputs to the system:
*   **External Interrupts**: The exact instruction pointer where an interrupt occurs is recorded.
*   **Timer Reads**: Results of clock queries are logged so they return the same value during replay.
*   **User Input**: Character device inputs and network packets.

The data is stored in a `replay.bin` log. During replay, QEMU uses this log to "inject" events at the exact same point in the instruction stream.

### Replay and GDB
The combination of Replay and GDB enables **Reverse Debugging**. Because the execution is deterministic, QEMU can "rewind" by reloading a snapshot and replaying the log up to the desired point.

**Code Interaction Diagram**
```mermaid
graph LR
    subgraph "Replay Subsystem (replay/)"
        R_LOG["replay.bin"] <--> R_CORE["replay_core.c"]
        R_CORE --> R_INT["replay_interrupt()"]
        R_CORE --> R_CLOCK["replay_read_clock()"]
    end

    subgraph "TCG / Execution Loop"
        LOOP["cpu_exec()"] -->|Check Events| R_CORE
        R_INT -->|Inject| LOOP
    end

    subgraph "GDB Stub (gdbstub/)"
        GDB["gdb_handle_packet()"] -->|Reverse Step| R_CORE
    end
```
**Sources:** [semihosting/arm-compat-semi.c:35-37](), [include/exec/gdbstub.h:139]() (Contextual logic for execution control).

---

# Page: Python SDK, Rust Bindings, and Scripting Tools

# Python SDK, Rust Bindings, and Scripting Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/devel/qapi-code-gen.rst](docs/devel/qapi-code-gen.rst)
- [include/net/filter.h](include/net/filter.h)
- [include/qapi/util.h](include/qapi/util.h)
- [include/qemu/atomic.h](include/qemu/atomic.h)
- [include/qemu/compiler.h](include/qemu/compiler.h)
- [include/qemu/envlist.h](include/qemu/envlist.h)
- [include/qemu/queue.h](include/qemu/queue.h)
- [include/qemu/rcu_queue.h](include/qemu/rcu_queue.h)
- [net/filter.c](net/filter.c)
- [qapi/compat.json](qapi/compat.json)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/qapi-util.c](qapi/qapi-util.c)
- [qom/qom-qobject.c](qom/qom-qobject.c)
- [replay/replay-input.c](replay/replay-input.c)
- [scripts/checkpatch.pl](scripts/checkpatch.pl)
- [scripts/clean-header-guards.pl](scripts/clean-header-guards.pl)
- [scripts/cleanup-trace-events.pl](scripts/cleanup-trace-events.pl)
- [scripts/cocci-macro-file.h](scripts/cocci-macro-file.h)
- [scripts/device-crash-test](scripts/device-crash-test)
- [scripts/disas-objdump.pl](scripts/disas-objdump.pl)
- [scripts/get_maintainer.pl](scripts/get_maintainer.pl)
- [scripts/qapi/commands.py](scripts/qapi/commands.py)
- [scripts/qapi/common.py](scripts/qapi/common.py)
- [scripts/qapi/events.py](scripts/qapi/events.py)
- [scripts/qapi/expr.py](scripts/qapi/expr.py)
- [scripts/qapi/gen.py](scripts/qapi/gen.py)
- [scripts/qapi/introspect.py](scripts/qapi/introspect.py)
- [scripts/qapi/parser.py](scripts/qapi/parser.py)
- [scripts/qapi/pylintrc](scripts/qapi/pylintrc)
- [scripts/qapi/schema.py](scripts/qapi/schema.py)
- [scripts/qapi/source.py](scripts/qapi/source.py)
- [scripts/qapi/types.py](scripts/qapi/types.py)
- [scripts/qapi/visit.py](scripts/qapi/visit.py)
- [scripts/render_block_graph.py](scripts/render_block_graph.py)
- [scripts/shaderinclude.py](scripts/shaderinclude.py)
- [subprojects/libvhost-user/include/compiler.h](subprojects/libvhost-user/include/compiler.h)
- [tests/qapi-schema/doc-good.json](tests/qapi-schema/doc-good.json)
- [tests/qapi-schema/doc-good.out](tests/qapi-schema/doc-good.out)
- [tests/qapi-schema/doc-good.txt](tests/qapi-schema/doc-good.txt)
- [tests/qapi-schema/qapi-schema-test.json](tests/qapi-schema/qapi-schema-test.json)
- [tests/qapi-schema/qapi-schema-test.out](tests/qapi-schema/qapi-schema-test.out)
- [tests/qapi-schema/test-qapi.py](tests/qapi-schema/test-qapi.py)
- [tests/qemu-iotests/235](tests/qemu-iotests/235)
- [util/bitops.c](util/bitops.c)
- [util/envlist.c](util/envlist.c)

</details>



This section documents the auxiliary infrastructure surrounding the QEMU core, including the Python management libraries, emerging Rust safety bindings, the QAPI code generation pipeline, and developer maintenance scripts. These tools facilitate machine automation, hardware description, and codebase integrity.

## Python SDK and Management Tools

The Python infrastructure in QEMU provides a high-level interface for controlling QEMU instances, primarily used for testing and automation. The core of this is the `qemu` package.

### Key Components
*   **Machine Management**: `machine.py` provides the `QEMUMachine` class, which manages the lifecycle of a QEMU process, including argument generation and cleanup.
*   **QMP Library**: Located in `python/qemu/qmp/`, this implements the JSON-based QEMU Monitor Protocol, allowing Python scripts to send commands and receive events from a running guest.
*   **Utilities**: Found in `python/qemu/utils/`, these provide helper functions for finding QEMU binaries and managing temporary files.

### Data Flow: Python to QEMU (QMP)
The following diagram illustrates how a Python script interacts with the QEMU process via the QMP library.

**QMP Communication Flow**
```mermaid
graph TD
    subgraph "Python SDK Space"
        A["Script"] --> B["QEMUMachine"]
        B --> C["QEMUMonitorProtocol"]
    end

    subgraph "QEMU Process"
        D["QMP Server"] --> E["Command Dispatcher"]
        E --> F["Hardware Model / State"]
    end

    C -- "JSON-RPC over Socket" --> D
    D -- "JSON Response" --> C
```
**Sources**: `python/qemu/machine.py`, `python/qemu/qmp/`

---

## QAPI Schema and Code Generation

The QAPI (QEMU API) is a schema-driven system used to define the QMP interface and internal C types. It uses a JSON-esque schema to generate C structures, visitors, and command dispatchers.

### Implementation Details
*   **Parser**: `scripts/qapi/parser.py` reads the `.json` schema files [scripts/qapi/parser.py:70-91]().
*   **Schema Representation**: `scripts/qapi/schema.py` converts parsed expressions into a formal internal representation (entities like `QAPISchemaEnumType`, `QAPISchemaObjectType`) [scripts/qapi/schema.py:72-114]().
*   **Generators**:
    *   `types.py`: Generates C struct definitions [scripts/qapi/types.py]().
    *   `visit.py`: Generates visitor functions for serialization [scripts/qapi/visit.py]().
    *   `commands.py`: Generates QMP command marshaling code [scripts/qapi/commands.py]().
    *   `introspect.py`: Generates the metadata used for QMP schema introspection [scripts/qapi/introspect.py:172-209]().

### Mapping Schema to Code
This diagram bridges the "Natural Language Space" of the QAPI Schema to the "Code Entity Space" of the generated C artifacts.

**QAPI Code Generation Mapping**
```mermaid
graph LR
    subgraph "Schema Space (.json)"
        S1["{ 'struct': 'UserDefOne' }"]
        S2["{ 'command': 'user-def-cmd' }"]
    end

    subgraph "Generator (scripts/qapi/)"
        G1["schema.py: QAPISchemaObjectType"]
        G2["schema.py: QAPISchemaCommand"]
    end

    subgraph "C Code Entity Space"
        C1["struct UserDefOne"]
        C2["qmp_user_def_cmd()"]
        C3["qapi_visit_UserDefOne()"]
    end

    S1 --> G1
    S2 --> G2
    G1 --> C1
    G1 --> C3
    G2 --> C2
```
**Sources**: `scripts/qapi/schema.py`, `scripts/qapi/common.py`, `docs/devel/qapi-code-gen.rst`

---

## Rust Bindings (qemu-api)

The `qemu-api` crate provides FFI (Foreign Function Interface) bindings and safe wrappers for QEMU's internal C APIs, specifically targeting the QEMU Object Model (QOM) and device emulation.

*   **FFI Layer**: Automatically generated or manual bindings to C headers like `include/qom/object.h`.
*   **Safe Wrappers**: Rust abstractions that ensure memory safety when implementing new device models in Rust, preventing common C-style errors like use-after-free in QOM object lifecycles.

---

## Developer Scripting Tools

The `scripts/` directory contains essential tools for maintaining code quality and assisting developers.

### Maintenance Scripts
| Script | Purpose | Key Logic |
| :--- | :--- | :--- |
| `checkpatch.pl` | Validates patch formatting against QEMU coding style. | Regex-based scanning of diffs for indentation, line length, and naming [scripts/checkpatch.pl:15-100](). |
| `get_maintainer.pl` | Identifies relevant maintainers for a given file or patch. | Parses the `MAINTAINERS` file [scripts/get_maintainer.pl](). |
| `tracetool` | Generates trace event backends (log, ftrace, dtrace). | Processes `trace-events` files into C headers. |
| `coccinelle/` | Semantic patches for automated refactoring. | Uses `.cocci` files to perform complex C code transformations. |

### Contrib Tools
The `contrib/` directory contains standalone tools and experimental features:
*   **ivshmem-client/server**: Tools for managing Inter-VM Shared Memory.
*   **elf2dmp**: Converts Windows ELF dumps to crash dump format.
*   **plugins/**: Example TCG plugins for instruction counting, memory tracing, and cache simulation.

**Sources**: `scripts/checkpatch.pl`, `scripts/get_maintainer.pl`, `include/qemu/compiler.h`

---

## Compiler and Utility Macros

QEMU relies on a set of compiler-abstraction macros defined in `include/qemu/compiler.h` and `include/qemu/atomic.h` to ensure portability and performance.

*   **Atomics**: `qatomic_read` and `qatomic_set` provide sequentially consistent or relaxed memory access [include/qemu/atomic.h:92-104]().
*   **RCU Support**: `qatomic_rcu_read` implements the Read-Copy-Update pattern for lock-less data structure traversal [include/qemu/atomic.h:123-131]().
*   **Build Checks**: `QEMU_BUILD_BUG_ON` triggers a compile-time error if a condition is met [include/qemu/compiler.h:79]().
*   **Alignment**: `QEMU_ALIGNED(X)` and `QEMU_PACKED` handle platform-specific structure layouts [include/qemu/compiler.h:28-31]().

**Sources**: `include/qemu/compiler.h`, `include/qemu/atomic.h`

---

# Page: Firmware and ROM Images

# Firmware and ROM Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/specs/ppc-spapr-hcalls.rst](docs/specs/ppc-spapr-hcalls.rst)
- [docs/system/confidential-guest-support.rst](docs/system/confidential-guest-support.rst)
- [docs/system/i386/amd-memory-encryption.rst](docs/system/i386/amd-memory-encryption.rst)
- [docs/system/ppc/pseries.rst](docs/system/ppc/pseries.rst)
- [hw/core/loader.c](hw/core/loader.c)
- [hw/nvram/fw_cfg.c](hw/nvram/fw_cfg.c)
- [include/elf.h](include/elf.h)
- [include/hw/loader.h](include/hw/loader.h)
- [include/hw/nvram/fw_cfg.h](include/hw/nvram/fw_cfg.h)
- [pc-bios/QEMU,tcx.bin](pc-bios/QEMU,tcx.bin)
- [pc-bios/README](pc-bios/README)
- [pc-bios/linuxboot.bin](pc-bios/linuxboot.bin)
- [pc-bios/openbios-ppc](pc-bios/openbios-ppc)
- [pc-bios/openbios-sparc32](pc-bios/openbios-sparc32)
- [pc-bios/openbios-sparc64](pc-bios/openbios-sparc64)
- [pc-bios/optionrom/linuxboot.S](pc-bios/optionrom/linuxboot.S)
- [pc-bios/optionrom/optionrom.h](pc-bios/optionrom/optionrom.h)
- [pc-bios/qboot.rom](pc-bios/qboot.rom)
- [pc-bios/s390-ccw/Makefile](pc-bios/s390-ccw/Makefile)
- [pc-bios/s390-ccw/bootmap.c](pc-bios/s390-ccw/bootmap.c)
- [pc-bios/s390-ccw/bootmap.h](pc-bios/s390-ccw/bootmap.h)
- [pc-bios/s390-ccw/cio.c](pc-bios/s390-ccw/cio.c)
- [pc-bios/s390-ccw/cio.h](pc-bios/s390-ccw/cio.h)
- [pc-bios/s390-ccw/dasd-ipl.c](pc-bios/s390-ccw/dasd-ipl.c)
- [pc-bios/s390-ccw/dasd-ipl.h](pc-bios/s390-ccw/dasd-ipl.h)
- [pc-bios/s390-ccw/helper.h](pc-bios/s390-ccw/helper.h)
- [pc-bios/s390-ccw/iplb.h](pc-bios/s390-ccw/iplb.h)
- [pc-bios/s390-ccw/jump2ipl.c](pc-bios/s390-ccw/jump2ipl.c)
- [pc-bios/s390-ccw/main.c](pc-bios/s390-ccw/main.c)
- [pc-bios/s390-ccw/menu.c](pc-bios/s390-ccw/menu.c)
- [pc-bios/s390-ccw/netmain.c](pc-bios/s390-ccw/netmain.c)
- [pc-bios/s390-ccw/s390-arch.h](pc-bios/s390-ccw/s390-arch.h)
- [pc-bios/s390-ccw/s390-ccw.h](pc-bios/s390-ccw/s390-ccw.h)
- [pc-bios/s390-ccw/s390-time.h](pc-bios/s390-ccw/s390-time.h)
- [pc-bios/s390-ccw/sclp.c](pc-bios/s390-ccw/sclp.c)
- [pc-bios/s390-ccw/sclp.h](pc-bios/s390-ccw/sclp.h)
- [pc-bios/s390-ccw/scsi.h](pc-bios/s390-ccw/scsi.h)
- [pc-bios/s390-ccw/start.S](pc-bios/s390-ccw/start.S)
- [pc-bios/s390-ccw/virtio-blkdev.c](pc-bios/s390-ccw/virtio-blkdev.c)
- [pc-bios/s390-ccw/virtio-net.c](pc-bios/s390-ccw/virtio-net.c)
- [pc-bios/s390-ccw/virtio-scsi.c](pc-bios/s390-ccw/virtio-scsi.c)
- [pc-bios/s390-ccw/virtio-scsi.h](pc-bios/s390-ccw/virtio-scsi.h)
- [pc-bios/s390-ccw/virtio.c](pc-bios/s390-ccw/virtio.c)
- [pc-bios/s390-ccw/virtio.h](pc-bios/s390-ccw/virtio.h)
- [pc-bios/slof.bin](pc-bios/slof.bin)
- [roms/Makefile](roms/Makefile)
- [roms/config.seabios-128k](roms/config.seabios-128k)
- [roms/config.seabios-256k](roms/config.seabios-256k)
- [roms/configure-seabios.sh](roms/configure-seabios.sh)
- [tests/tcg/arm/hello-arm.c](tests/tcg/arm/hello-arm.c)

</details>



This page documents the infrastructure for guest firmware, the `pc-bios/` directory containing pre-built images, the `roms/` build system for re-generating those images, and the `fw_cfg` mechanism used to communicate configuration data from QEMU to the guest environment.

## Overview of `pc-bios/`

The `pc-bios/` directory serves as the repository for all guest-executable code that is not part of the QEMU host binary. This includes full BIOS/UEFI implementations, bootloaders, and hardware-specific ROMs.

### Key Firmware Components
| Component | Implementation | Description |
| :--- | :--- | :--- |
| **x86 BIOS** | SeaBIOS (`bios.bin`) | Default 16-bit x86 BIOS for PC machines [pc-bios/README:1-2](). |
| **VGA BIOS** | LGPL VGABIOS | Provides VESA BIOS Extensions (VBE) for various display adapters [pc-bios/README:4-5](). |
| **Open Firmware** | OpenBIOS / SLOF | Used for PowerPC, SPARC, and IBM POWER (pseries) targets [pc-bios/README:7-17](). |
| **UEFI** | EDK2 (`edk2-*.fd`) | Platform firmware and variable store templates for x86 and ARM [pc-bios/README:49-53](). |
| **RISC-V SBI** | OpenSBI | Reference implementation of the Supervisor Binary Interface [pc-bios/README:62-67](). |
| **Option ROMs** | iPXE / custom | Network boot ROMs (PXE) and Linux boot shims [pc-bios/README:23-32](). |

Sources: [pc-bios/README:1-84](), [roms/Makefile:2-22]()

---

## The `roms/` Build System

QEMU uses a submodule-based system in the `roms/` directory to build firmware from source. The `roms/Makefile` automates cross-compilation for various architectures.

### Build Targets and Tooling
The Makefile detects cross-compilers on the host system using the `find-cross-prefix` function [roms/Makefile:31-35](). It supports building:
* **SeaBIOS**: Via `make bios` which triggers configurations for 128k, 256k, and microvm variants [roms/Makefile:77-83]().
* **iPXE**: Builds network ROMs using specific Vendor/Device IDs (VID/DID) [roms/Makefile:109-125]().
* **EDK2**: Uses `edk2-build.py` to compile UEFI images and `EfiRom` to package them [roms/Makefile:160-172]().

### Firmware Build Flow
```mermaid
graph TD
    subgraph "Host Build Environment"
        M["roms/Makefile"]
        CFG["config.seabios-*"]
        CROSS["Cross-Compiler (gcc/ld)"]
    end

    subgraph "Submodules"
        SB["seabios/"]
        IPXE["ipxe/"]
        EDK2["edk2/"]
    end

    M -->|make bios| SB
    M -->|make pxerom| IPXE
    M -->|make efi| EDK2
    CFG --> SB
    CROSS --> SB
    CROSS --> IPXE

    SB -->|cp| PCB["pc-bios/bios.bin"]
    IPXE -->|cp| PCB
    EDK2 -->|bzip2| PCB
```
Sources: [roms/Makefile:25-43](), [roms/Makefile:77-105](), [roms/Makefile:165-172]()

---

## S390-CCW Firmware

The `s390-ccw` firmware is a specialized bootloader for the `s390x` architecture. It handles the Initial Program Load (IPL) process, specifically for VirtIO devices.

### Boot Process Implementation
1. **Entry**: Execution starts in `start.S` [pc-bios/s390-ccw/start.S]().
2. **Setup**: `main()` initializes the Channel I/O (CIO) subsystem via `css_setup()` [pc-bios/s390-ccw/main.c:177-184]().
3. **Device Discovery**: `find_subch()` iterates through subchannels to find a bootable device [pc-bios/s390-ccw/main.c:135-150]().
4. **Bootmap Interpretation**: `zipl_load()` (called from `main`) uses `bootmap.c` to interpret the zIPL structures on the disk [pc-bios/s390-ccw/bootmap.c:158-226]().
5. **Jump**: Once the kernel is loaded, `jump_to_low_kernel()` transfers control [pc-bios/s390-ccw/main.c:208-212]().

### S390-CCW Logic Flow
```mermaid
sequenceDiagram
    participant S as start.S
    participant M as main.c
    participant V as virtio.c
    participant B as bootmap.c

    S->>M: main()
    M->>M: css_setup()
    M->>M: find_boot_device()
    M->>V: virtio_setup()
    M->>B: zipl_load()
    B->>V: virtio_read(blk, bprs)
    B->>M: jump_to_low_kernel()
```
Sources: [pc-bios/s390-ccw/main.c:135-212](), [pc-bios/s390-ccw/bootmap.c:167-170](), [pc-bios/s390-ccw/s390-ccw.h:70-82]()

---

## Firmware Configuration (`fw_cfg`)

The `fw_cfg` device is a generic interface for passing data from QEMU to the guest firmware. It uses a simple selector/data register interface.

### Data Structures and Key Entities
* **`FWCfgState`**: The main device state, containing an array of `FWCfgEntry` [hw/nvram/fw_cfg.c:62-69]().
* **`FWCfgEntry`**: Stores the length, data pointer, and optional callbacks for a specific configuration key [hw/nvram/fw_cfg.c:62-69]().
* **`fw_cfg_add_file()`**: Registers a named file in the `fw_cfg` directory, allowing the guest to look up items by name [hw/nvram/fw_cfg.c:200-202]().

### Implementation Details
* **Selector Keys**: Keys are 16-bit values. Well-known keys include `FW_CFG_SIGNATURE`, `FW_CFG_ID`, and `FW_CFG_RAM_SIZE` [hw/nvram/fw_cfg.c:81-95]().
* **DMA Interface**: Modern `fw_cfg` supports DMA transfers via `FW_CFG_VERSION_DMA` to speed up large data transfers (e.g., kernel images) [hw/nvram/fw_cfg.c:51-60]().
* **Splash Screen**: The device can pass a bootsplash image to the firmware via `fw_cfg_bootsplash()` [hw/nvram/fw_cfg.c:181-224]().

### Loader Integration
The `hw/core/loader.c` utility functions interact with `fw_cfg` to register ROMs and images.
* **`rom_add_file()`**: Loads a file from the host filesystem and registers it as a ROM blob [hw/core/loader.c:126-141]().
* **`load_image_targphys()`**: Loads an image directly into guest physical memory [hw/core/loader.c:119-123]().

Sources: [hw/nvram/fw_cfg.c:47-118](), [hw/core/loader.c:72-141](), [include/hw/loader.h:5-44]()

---

## Data Flow: From Host File to Guest Memory

The following diagram illustrates how a firmware image (like `bios.bin`) is loaded by the QEMU engine and presented to the guest.

```mermaid
graph LR
    subgraph "Host Filesystem"
        FILE["pc-bios/bios.bin"]
    end

    subgraph "QEMU Core (hw/core/loader.c)"
        LDR["load_image_mr()"]
        ROM["rom_add_file_mr()"]
    end

    subgraph "Guest Memory Space"
        MR["MemoryRegion (RAM/ROM)"]
    end

    subgraph "Firmware Interface"
        FWCFG["hw/nvram/fw_cfg.c"]
    end

    FILE --> LDR
    LDR --> ROM
    ROM --> MR
    ROM -.->|Register| FWCFG
    FWCFG -->|Select/Read| GUEST["Guest Firmware (SeaBIOS)"]
```

Sources: [hw/core/loader.c:143-163](), [hw/nvram/fw_cfg.c:200-224](), [include/hw/loader.h:67-78]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec-common.c](accel/tcg/cpu-exec-common.c)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/internal-common.h](accel/tcg/internal-common.h)
- [accel/tcg/internal-target.h](accel/tcg/internal-target.h)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/meson.build](accel/tcg/meson.build)
- [accel/tcg/monitor.c](accel/tcg/monitor.c)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-all.c](accel/tcg/tcg-all.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/coroutines.h](block/coroutines.h)
- [block/file-posix.c](block/file-posix.c)
- [block/file-win32.c](block/file-win32.c)
- [block/io.c](block/io.c)
- [block/meson.build](block/meson.build)
- [block/mirror.c](block/mirror.c)
- [block/qapi.c](block/qapi.c)
- [block/raw-format.c](block/raw-format.c)
- [block/stream.c](block/stream.c)
- [block/vvfat.c](block/vvfat.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [bsd-user/bsd-file.h](bsd-user/bsd-file.h)
- [bsd-user/bsd-mem.h](bsd-user/bsd-mem.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/os-misc.h](bsd-user/freebsd/os-misc.h)
- [bsd-user/freebsd/os-proc.c](bsd-user/freebsd/os-proc.c)
- [bsd-user/freebsd/os-proc.h](bsd-user/freebsd/os-proc.h)
- [bsd-user/freebsd/os-stat.h](bsd-user/freebsd/os-stat.h)
- [bsd-user/freebsd/os-syscall.c](bsd-user/freebsd/os-syscall.c)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal-common.h](bsd-user/signal-common.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/syscall_defs.h](bsd-user/syscall_defs.h)
- [bsd-user/uaccess.c](bsd-user/uaccess.c)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/about/deprecated.rst](docs/about/deprecated.rst)
- [docs/about/removed-features.rst](docs/about/removed-features.rst)
- [docs/conf.py](docs/conf.py)
- [docs/devel/qapi-code-gen.rst](docs/devel/qapi-code-gen.rst)
- [docs/meson.build](docs/meson.build)
- [docs/sphinx/depfile.py](docs/sphinx/depfile.py)
- [docs/system/arm/emulation.rst](docs/system/arm/emulation.rst)
- [hmp-commands.hx](hmp-commands.hx)
- [hw/arm/armv7m.c](hw/arm/armv7m.c)
- [hw/block/dataplane/meson.build](hw/block/dataplane/meson.build)
- [hw/block/virtio-blk.c](hw/block/virtio-blk.c)
- [hw/char/spapr_vty.c](hw/char/spapr_vty.c)
- [hw/char/virtio-console.c](hw/char/virtio-console.c)
- [hw/char/virtio-serial-bus.c](hw/char/virtio-serial-bus.c)
- [hw/intc/armv7m_nvic.c](hw/intc/armv7m_nvic.c)
- [hw/misc/armv7m_ras.c](hw/misc/armv7m_ras.c)
- [hw/net/spapr_llan.c](hw/net/spapr_llan.c)
- [hw/net/virtio-net.c](hw/net/virtio-net.c)
- [hw/nvram/spapr_nvram.c](hw/nvram/spapr_nvram.c)
- [hw/ppc/prep_systemio.c](hw/ppc/prep_systemio.c)
- [hw/ppc/spapr.c](hw/ppc/spapr.c)
- [hw/ppc/spapr_caps.c](hw/ppc/spapr_caps.c)
- [hw/ppc/spapr_cpu_core.c](hw/ppc/spapr_cpu_core.c)
- [hw/ppc/spapr_drc.c](hw/ppc/spapr_drc.c)
- [hw/ppc/spapr_events.c](hw/ppc/spapr_events.c)
- [hw/ppc/spapr_hcall.c](hw/ppc/spapr_hcall.c)
- [hw/ppc/spapr_iommu.c](hw/ppc/spapr_iommu.c)
- [hw/ppc/spapr_numa.c](hw/ppc/spapr_numa.c)
- [hw/ppc/spapr_nvdimm.c](hw/ppc/spapr_nvdimm.c)
- [hw/ppc/spapr_ovec.c](hw/ppc/spapr_ovec.c)
- [hw/ppc/spapr_pci.c](hw/ppc/spapr_pci.c)
- [hw/ppc/spapr_pci_vfio.c](hw/ppc/spapr_pci_vfio.c)
- [hw/ppc/spapr_rtas.c](hw/ppc/spapr_rtas.c)
- [hw/ppc/spapr_vio.c](hw/ppc/spapr_vio.c)
- [hw/ppc/trace-events](hw/ppc/trace-events)
- [hw/remote/iommu.c](hw/remote/iommu.c)
- [hw/s390x/s390-stattrib.c](hw/s390x/s390-stattrib.c)
- [hw/scsi/meson.build](hw/scsi/meson.build)
- [hw/scsi/virtio-scsi-dataplane.c](hw/scsi/virtio-scsi-dataplane.c)
- [hw/scsi/virtio-scsi.c](hw/scsi/virtio-scsi.c)
- [hw/virtio/virtio-balloon.c](hw/virtio/virtio-balloon.c)
- [hw/virtio/virtio-blk-pci.c](hw/virtio/virtio-blk-pci.c)
- [hw/virtio/virtio-bus.c](hw/virtio/virtio-bus.c)
- [hw/virtio/virtio-mmio.c](hw/virtio/virtio-mmio.c)
- [hw/virtio/virtio.c](hw/virtio/virtio.c)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/exec/breakpoint.h](include/exec/breakpoint.h)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cpu_ldst.h](include/exec/cpu_ldst.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/translate-all.h](include/exec/translate-all.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/hw/arm/armv7m.h](include/hw/arm/armv7m.h)
- [include/hw/core/tcg-cpu-ops.h](include/hw/core/tcg-cpu-ops.h)
- [include/hw/intc/armv7m_nvic.h](include/hw/intc/armv7m_nvic.h)
- [include/hw/misc/armv7m_ras.h](include/hw/misc/armv7m_ras.h)
- [include/hw/pci-host/spapr.h](include/hw/pci-host/spapr.h)
- [include/hw/ppc/spapr.h](include/hw/ppc/spapr.h)
- [include/hw/ppc/spapr_cpu_core.h](include/hw/ppc/spapr_cpu_core.h)
- [include/hw/ppc/spapr_drc.h](include/hw/ppc/spapr_drc.h)
- [include/hw/ppc/spapr_numa.h](include/hw/ppc/spapr_numa.h)
- [include/hw/ppc/spapr_nvdimm.h](include/hw/ppc/spapr_nvdimm.h)
- [include/hw/ppc/spapr_ovec.h](include/hw/ppc/spapr_ovec.h)
- [include/hw/ppc/spapr_vio.h](include/hw/ppc/spapr_vio.h)
- [include/hw/remote/iommu.h](include/hw/remote/iommu.h)
- [include/hw/virtio/virtio-balloon.h](include/hw/virtio/virtio-balloon.h)
- [include/hw/virtio/virtio-blk.h](include/hw/virtio/virtio-blk.h)
- [include/hw/virtio/virtio-bus.h](include/hw/virtio/virtio-bus.h)
- [include/hw/virtio/virtio-mmio.h](include/hw/virtio/virtio-mmio.h)
- [include/hw/virtio/virtio-net.h](include/hw/virtio/virtio-net.h)
- [include/hw/virtio/virtio-scsi.h](include/hw/virtio/virtio-scsi.h)
- [include/hw/virtio/virtio-serial.h](include/hw/virtio/virtio-serial.h)
- [include/hw/virtio/virtio.h](include/hw/virtio/virtio.h)
- [include/migration/client-options.h](include/migration/client-options.h)
- [include/migration/misc.h](include/migration/misc.h)
- [include/migration/qemu-file-types.h](include/migration/qemu-file-types.h)
- [include/migration/register.h](include/migration/register.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/qemu/help-texts.h](include/qemu/help-texts.h)
- [include/qemu/job.h](include/qemu/job.h)
- [include/qemu/log.h](include/qemu/log.h)
- [include/qemu/mprotect.h](include/qemu/mprotect.h)
- [include/sysemu/block-backend-io.h](include/sysemu/block-backend-io.h)
- [include/sysemu/block-backend.h](include/sysemu/block-backend.h)
- [include/sysemu/dirtylimit.h](include/sysemu/dirtylimit.h)
- [include/sysemu/dma.h](include/sysemu/dma.h)
- [include/sysemu/sysemu.h](include/sysemu/sysemu.h)
- [include/tcg/tcg-ldst.h](include/tcg/tcg-ldst.h)
- [include/tcg/tcg-op-common.h](include/tcg/tcg-op-common.h)
- [include/tcg/tcg-op.h](include/tcg/tcg-op.h)
- [include/tcg/tcg-opc.h](include/tcg/tcg-opc.h)
- [include/tcg/tcg-temp-internal.h](include/tcg/tcg-temp-internal.h)
- [include/tcg/tcg.h](include/tcg/tcg.h)
- [include/user/abitypes.h](include/user/abitypes.h)
- [include/user/thunk.h](include/user/thunk.h)
- [job.c](job.c)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal-common.h](linux-user/signal-common.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/thunk.c](linux-user/thunk.c)
- [linux-user/trace-events](linux-user/trace-events)
- [linux-user/uaccess.c](linux-user/uaccess.c)
- [linux-user/user-mmap.h](linux-user/user-mmap.h)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [migration/block-dirty-bitmap.c](migration/block-dirty-bitmap.c)
- [migration/migration-hmp-cmds.c](migration/migration-hmp-cmds.c)
- [migration/migration-stats.c](migration/migration-stats.c)
- [migration/migration-stats.h](migration/migration-stats.h)
- [migration/migration.c](migration/migration.c)
- [migration/migration.h](migration/migration.h)
- [migration/options.c](migration/options.c)
- [migration/options.h](migration/options.h)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/postcopy-ram.h](migration/postcopy-ram.h)
- [migration/qemu-file.c](migration/qemu-file.c)
- [migration/qemu-file.h](migration/qemu-file.h)
- [migration/ram.c](migration/ram.c)
- [migration/ram.h](migration/ram.h)
- [migration/rdma.c](migration/rdma.c)
- [migration/rdma.h](migration/rdma.h)
- [migration/savevm.c](migration/savevm.c)
- [migration/savevm.h](migration/savevm.h)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate.c](migration/vmstate.c)
- [migration/yank_functions.c](migration/yank_functions.c)
- [migration/yank_functions.h](migration/yank_functions.h)
- [net/clients.h](net/clients.h)
- [net/meson.build](net/meson.build)
- [qapi/block-core.json](qapi/block-core.json)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/migration.json](qapi/migration.json)
- [qapi/rocker.json](qapi/rocker.json)
- [qapi/trace.json](qapi/trace.json)
- [qemu-options.hx](qemu-options.hx)
- [qom/qom-qobject.c](qom/qom-qobject.c)
- [replay/replay-input.c](replay/replay-input.c)
- [scripts/meson-buildoptions.py](scripts/meson-buildoptions.py)
- [scripts/meson-buildoptions.sh](scripts/meson-buildoptions.sh)
- [scripts/modinfo-collect.py](scripts/modinfo-collect.py)
- [scripts/modinfo-generate.py](scripts/modinfo-generate.py)
- [scripts/probe-gdb-support.py](scripts/probe-gdb-support.py)
- [scripts/qapi/commands.py](scripts/qapi/commands.py)
- [scripts/qapi/common.py](scripts/qapi/common.py)
- [scripts/qapi/events.py](scripts/qapi/events.py)
- [scripts/qapi/expr.py](scripts/qapi/expr.py)
- [scripts/qapi/gen.py](scripts/qapi/gen.py)
- [scripts/qapi/introspect.py](scripts/qapi/introspect.py)
- [scripts/qapi/parser.py](scripts/qapi/parser.py)
- [scripts/qapi/pylintrc](scripts/qapi/pylintrc)
- [scripts/qapi/schema.py](scripts/qapi/schema.py)
- [scripts/qapi/source.py](scripts/qapi/source.py)
- [scripts/qapi/types.py](scripts/qapi/types.py)
- [scripts/qapi/visit.py](scripts/qapi/visit.py)
- [system/dirtylimit.c](system/dirtylimit.c)
- [system/globals.c](system/globals.c)
- [system/vl.c](system/vl.c)
- [target/arm/cpregs.h](target/arm/cpregs.h)
- [target/arm/cpu-features.h](target/arm/cpu-features.h)
- [target/arm/cpu-param.h](target/arm/cpu-param.h)
- [target/arm/cpu.c](target/arm/cpu.c)
- [target/arm/cpu.h](target/arm/cpu.h)
- [target/arm/cpu64.c](target/arm/cpu64.c)
- [target/arm/debug_helper.c](target/arm/debug_helper.c)
- [target/arm/helper.c](target/arm/helper.c)
- [target/arm/helper.h](target/arm/helper.h)
- [target/arm/internals.h](target/arm/internals.h)
- [target/arm/kvm-consts.h](target/arm/kvm-consts.h)
- [target/arm/kvm.c](target/arm/kvm.c)
- [target/arm/kvm_arm.h](target/arm/kvm_arm.h)
- [target/arm/machine.c](target/arm/machine.c)
- [target/arm/meson.build](target/arm/meson.build)
- [target/arm/ptw.c](target/arm/ptw.c)
- [target/arm/syndrome.h](target/arm/syndrome.h)
- [target/arm/tcg/cpu-v7m.c](target/arm/tcg/cpu-v7m.c)
- [target/arm/tcg/cpu32.c](target/arm/tcg/cpu32.c)
- [target/arm/tcg/cpu64.c](target/arm/tcg/cpu64.c)
- [target/arm/tcg/meson.build](target/arm/tcg/meson.build)
- [target/arm/tcg/pauth_helper.c](target/arm/tcg/pauth_helper.c)
- [target/arm/trace-events](target/arm/trace-events)
- [target/arm/vfp_helper.c](target/arm/vfp_helper.c)
- [target/mips/tcg/fpu_helper.c](target/mips/tcg/fpu_helper.c)
- [target/mips/tcg/sysemu/lcsr_helper.c](target/mips/tcg/sysemu/lcsr_helper.c)
- [target/ppc/kvm.c](target/ppc/kvm.c)
- [target/ppc/kvm_ppc.h](target/ppc/kvm_ppc.h)
- [target/riscv/bitmanip_helper.c](target/riscv/bitmanip_helper.c)
- [target/riscv/cpu-qom.h](target/riscv/cpu-qom.h)
- [target/riscv/cpu.c](target/riscv/cpu.c)
- [target/riscv/cpu.h](target/riscv/cpu.h)
- [target/riscv/cpu_bits.h](target/riscv/cpu_bits.h)
- [target/riscv/cpu_cfg.h](target/riscv/cpu_cfg.h)
- [target/riscv/cpu_helper.c](target/riscv/cpu_helper.c)
- [target/riscv/cpu_vendorid.h](target/riscv/cpu_vendorid.h)
- [target/riscv/csr.c](target/riscv/csr.c)
- [target/riscv/debug.c](target/riscv/debug.c)
- [target/riscv/debug.h](target/riscv/debug.h)
- [target/riscv/fpu_helper.c](target/riscv/fpu_helper.c)
- [target/riscv/gdbstub.c](target/riscv/gdbstub.c)
- [target/riscv/helper.h](target/riscv/helper.h)
- [target/riscv/insn32.decode](target/riscv/insn32.decode)
- [target/riscv/insn_trans/trans_privileged.c.inc](target/riscv/insn_trans/trans_privileged.c.inc)
- [target/riscv/insn_trans/trans_rva.c.inc](target/riscv/insn_trans/trans_rva.c.inc)
- [target/riscv/insn_trans/trans_rvb.c.inc](target/riscv/insn_trans/trans_rvb.c.inc)
- [target/riscv/insn_trans/trans_rvbf16.c.inc](target/riscv/insn_trans/trans_rvbf16.c.inc)
- [target/riscv/insn_trans/trans_rvd.c.inc](target/riscv/insn_trans/trans_rvd.c.inc)
- [target/riscv/insn_trans/trans_rvf.c.inc](target/riscv/insn_trans/trans_rvf.c.inc)
- [target/riscv/insn_trans/trans_rvh.c.inc](target/riscv/insn_trans/trans_rvh.c.inc)
- [target/riscv/insn_trans/trans_rvi.c.inc](target/riscv/insn_trans/trans_rvi.c.inc)
- [target/riscv/insn_trans/trans_rvm.c.inc](target/riscv/insn_trans/trans_rvm.c.inc)
- [target/riscv/insn_trans/trans_rvv.c.inc](target/riscv/insn_trans/trans_rvv.c.inc)
- [target/riscv/insn_trans/trans_rvvk.c.inc](target/riscv/insn_trans/trans_rvvk.c.inc)
- [target/riscv/insn_trans/trans_rvzacas.c.inc](target/riscv/insn_trans/trans_rvzacas.c.inc)
- [target/riscv/insn_trans/trans_rvzfh.c.inc](target/riscv/insn_trans/trans_rvzfh.c.inc)
- [target/riscv/insn_trans/trans_svinval.c.inc](target/riscv/insn_trans/trans_svinval.c.inc)
- [target/riscv/insn_trans/trans_xthead.c.inc](target/riscv/insn_trans/trans_xthead.c.inc)
- [target/riscv/internals.h](target/riscv/internals.h)
- [target/riscv/kvm/kvm-cpu.c](target/riscv/kvm/kvm-cpu.c)
- [target/riscv/kvm/kvm_riscv.h](target/riscv/kvm/kvm_riscv.h)
- [target/riscv/kvm/meson.build](target/riscv/kvm/meson.build)
- [target/riscv/machine.c](target/riscv/machine.c)
- [target/riscv/op_helper.c](target/riscv/op_helper.c)
- [target/riscv/pmp.c](target/riscv/pmp.c)
- [target/riscv/pmp.h](target/riscv/pmp.h)
- [target/riscv/pmu.c](target/riscv/pmu.c)
- [target/riscv/pmu.h](target/riscv/pmu.h)
- [target/riscv/tcg/tcg-cpu.c](target/riscv/tcg/tcg-cpu.c)
- [target/riscv/tcg/tcg-cpu.h](target/riscv/tcg/tcg-cpu.h)
- [target/riscv/trace-events](target/riscv/trace-events)
- [target/riscv/translate.c](target/riscv/translate.c)
- [target/riscv/vcrypto_helper.c](target/riscv/vcrypto_helper.c)
- [target/riscv/vector_helper.c](target/riscv/vector_helper.c)
- [target/riscv/vector_internals.c](target/riscv/vector_internals.c)
- [target/riscv/vector_internals.h](target/riscv/vector_internals.h)
- [target/riscv/xthead.decode](target/riscv/xthead.decode)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/region.c](tcg/region.c)
- [tcg/tcg-internal.h](tcg/tcg-internal.h)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg.c](tcg/tcg.c)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/include/meson.build](tests/include/meson.build)
- [tests/meson.build](tests/meson.build)
- [tests/qapi-schema/doc-good.json](tests/qapi-schema/doc-good.json)
- [tests/qapi-schema/doc-good.out](tests/qapi-schema/doc-good.out)
- [tests/qapi-schema/doc-good.txt](tests/qapi-schema/doc-good.txt)
- [tests/qapi-schema/qapi-schema-test.json](tests/qapi-schema/qapi-schema-test.json)
- [tests/qapi-schema/qapi-schema-test.out](tests/qapi-schema/qapi-schema-test.out)
- [tests/qapi-schema/test-qapi.py](tests/qapi-schema/test-qapi.py)
- [tests/qtest/qmp-cmd-test.c](tests/qtest/qmp-cmd-test.c)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)
- [tests/unit/test-logging.c](tests/unit/test-logging.c)
- [trace-events](trace-events)
- [ui/meson.build](ui/meson.build)
- [util/log.c](util/log.c)

</details>



This page provides a technical glossary of terms, abbreviations, and domain-specific concepts used within the QEMU and Espressif-QEMU codebase. It serves as a bridge between high-level architectural descriptions and the concrete implementation details found in the source files.

## Core QEMU Infrastructure

### QOM (QEMU Object Model)
The framework for managing devices and objects. It provides features like single inheritance, interfaces, and dynamic typing.
*   **`TypeInfo`**: The static description of a class, including its name, parent, and instance/class size. Defined in [include/qom/object.h]().
*   **`ObjectClass`**: The runtime class structure.
*   **`Object`**: The base instance structure for all QOM objects.
*   **`DeviceState`**: The base class for all "qdev" hardware devices. Defined in [include/hw/qdev-core.h]().

### TCG (Tiny Code Generator)
QEMU's Just-In-Time (JIT) compiler that translates guest instructions into host-native code.
*   **`TranslationBlock` (TB)**: A unit of translated code, typically ending at a branch. Defined in [include/exec/translation-block.h]().
*   **`translator_loop`**: The main loop that drives the translation of guest code into `TCGOp` IR. Located in [accel/tcg/translator.c]().
*   **`TCGOp`**: The intermediate representation (IR) used by TCG.

### SoftMMU
The software implementation of a Memory Management Unit.
*   **`CPUTLB`**: The software TLB used for fast-path address translation. Defined in [include/hw/core/cpu.h]().
*   **`MemoryRegion`**: Defines a range of guest memory (RAM, ROM, or MMIO). Defined in [include/exec/memory.h]().
*   **`AddressSpace`**: A collection of `MemoryRegion`s forming a coherent view of memory for a CPU or DMA-capable device.

## Espressif-Specific Terms

### Xtensa LX6/LX7
The CPU architectures used in ESP32 and ESP32-S3 SoCs.
*   **`CPUXtensaState`**: The structure holding the architectural state of an Xtensa CPU. Defined in [target/xtensa/cpu.h]().
*   **TIE (Tensilica Instruction Extension)**: Custom instructions defined by Espressif. Implemented for S3 in [target/xtensa/translate_tie_esp32s3.c]().

### EspRISCV
The customized RISC-V implementation used in ESP32-C3.
*   **`EspRISCVCPU`**: A specialized CPU type that extends the standard RISC-V model with Espressif-specific interrupt and cycle counting behavior. Defined in [target/riscv/esp_cpu.c]().

### Interrupt Matrix
A hardware block in ESP SoCs that allows routing any peripheral interrupt source to any CPU interrupt line.
*   **`esp32c3_intmatrix`**: Implementation for C3 in [hw/intc/esp32c3_intmatrix.c]().

## Block and Storage Layer

### BDS (BlockDriverState)
The core structure representing a node in the block graph. It handles a single layer of a disk image (e.g., a qcow2 file or a raw protocol).
*   **Source**: [include/block/block_int.h]().

### BlockBackend (BB)
The interface between a device emulation (like `virtio-blk`) and the block layer graph.
*   **Source**: [block/block-backend.c]().

### Coroutines
Cooperatively scheduled threads used extensively in the block layer to handle asynchronous I/O without blocking the main loop.
*   **`qemu_coroutine_create`**: Creates a new coroutine. Defined in [util/qemu-coroutine.c]().

## Migration and VM State

### VMState
A declarative framework for describing a device's state for serialization during migration or snapshots.
*   **`VMStateDescription`**: The metadata structure defining fields to be saved. Defined in [include/migration/vmstate.h]().

### Multifd
A feature that allows using multiple TCP channels in parallel to increase migration throughput.
*   **Implementation**: [migration/multifd.c]().

## System Mapping: Natural Language to Code Entities

The following diagrams map conceptual domains to the specific C structures and functions that implement them.

### Memory Access Path
This diagram illustrates the flow from a Guest instruction to the physical memory backing in the host.

```mermaid
graph TD
    subgraph "Guest Space"
        G_INSTR["Guest Instruction (e.g., L32I)"]
    end

    subgraph "TCG Engine"
        G_INSTR --> T_LOOP["translator_loop()"]
        T_LOOP --> TCG_OP["TCGOp IR"]
        TCG_OP --> TCG_HELPER["helper_le_ldl_mmu()"]
    end

    subgraph "SoftMMU Logic"
        TCG_HELPER --> TLB_LOOKUP["CPUTLB lookup"]
        TLB_LOOKUP -- "Cache Miss" --> T_WALK["mmu_translate()"]
        TLB_LOOKUP -- "Cache Hit" --> PHYS_ADDR["MemoryRegion access"]
    end

    subgraph "Memory Model"
        PHYS_ADDR --> MR["MemoryRegion (TYPE_MEMORY_REGION)"]
        MR --> AS["AddressSpace (AddressSpaceDispatch)"]
        AS --> FLAT["FlatView"]
    end
```
**Sources:** [accel/tcg/translator.c:75-150](), [accel/tcg/cputlb.c:1200-1350](), [include/exec/memory.h:200-400]().

### Block I/O Pipeline
This diagram maps the high-level "Disk Write" concept to the internal QEMU block graph entities.

```mermaid
graph LR
    subgraph "Device Emulation"
        DEV["virtio-blk / esp32_spi_flash"]
    end

    subgraph "Interface Layer"
        DEV --> BB["BlockBackend (blk_aio_pwritev)"]
    end

    subgraph "Block Graph"
        BB --> BDS_FORMAT["BDS Format Node (qcow2_co_pwritev)"]
        BDS_FORMAT --> BDS_PROTO["BDS Protocol Node (raw_co_pwritev)"]
    end

    subgraph "Host OS"
        BDS_PROTO --> OS_WRITE["pwritev() / libaio"]
    end
```
**Sources:** [block/block-backend.c:1100-1250](), [block.c:72-100](), [block/file-posix.c:2000-2100]().

## Common Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **BQL** | Big QEMU Lock | The global mutex protecting the internal state of the emulator. | [system/cpus.c]() |
| **HMP** | Human Monitor Protocol | The text-based command line interface for controlling QEMU. | [monitor/hmp.c]() |
| **QMP** | QEMU Machine Protocol | The JSON-based RPC interface for controlling QEMU. | [monitor/qmp.c]() |
| **FDT** | Flattened Device Tree | A data structure describing hardware passed to the guest kernel. | [hw/core/loader.c]() |
| **PMP** | Physical Memory Protection | RISC-V hardware feature for memory isolation (used in C3). | [target/riscv/pmp.c]() |
| **CSR** | Control and Status Register | Architecture-specific registers in RISC-V and Xtensa. | [target/riscv/csr.c]() |
| **TIE** | Tensilica Instruction Extension | Custom Xtensa instructions. | [target/xtensa/translate.c]() |

**Sources:** [monitor/qmp.c:1-50](), [target/riscv/pmp.c:1-40](), [target/xtensa/translate.c:1-100]().