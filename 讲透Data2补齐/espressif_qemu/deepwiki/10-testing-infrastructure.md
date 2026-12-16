<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 10 Testing Infrastructure · fetched 2026-11-24 -->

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

