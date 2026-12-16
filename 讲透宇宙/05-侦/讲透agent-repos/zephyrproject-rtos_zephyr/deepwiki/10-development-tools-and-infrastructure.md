<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 10 Development Tools and Infrastructure · fetched 2026-11-19 -->

# Development Tools and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/devicetree_checks.yml](.github/workflows/devicetree_checks.yml)
- [.github/workflows/hello_world_multiplatform.yaml](.github/workflows/hello_world_multiplatform.yaml)
- [.github/workflows/pylib_tests.yml](.github/workflows/pylib_tests.yml)
- [.github/workflows/scripts_tests.yml](.github/workflows/scripts_tests.yml)
- [.github/workflows/twister_tests.yml](.github/workflows/twister_tests.yml)
- [.github/workflows/west_cmds.yml](.github/workflows/west_cmds.yml)
- [.gitignore](.gitignore)
- [.ruff.toml](.ruff.toml)
- [cmake/modules/python.cmake](cmake/modules/python.cmake)
- [cmake/modules/west.cmake](cmake/modules/west.cmake)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Makefile](doc/Makefile)
- [doc/_static/css/custom.css](doc/_static/css/custom.css)
- [doc/_static/images/chatbot.webp](doc/_static/images/chatbot.webp)
- [doc/_static/js/.gitignore](doc/_static/js/.gitignore)
- [doc/_static/js/custom.js](doc/_static/js/custom.js)
- [doc/_templates/layout.html](doc/_templates/layout.html)
- [doc/conf.py](doc/conf.py)
- [doc/contribute/documentation/guidelines.rst](doc/contribute/documentation/guidelines.rst)
- [doc/develop/application/index.rst](doc/develop/application/index.rst)
- [doc/develop/getting_started/index.rst](doc/develop/getting_started/index.rst)
- [doc/develop/toolchains/zephyr_sdk.rst](doc/develop/toolchains/zephyr_sdk.rst)
- [doc/develop/west/manifest.rst](doc/develop/west/manifest.rst)
- [doc/package-lock.json](doc/package-lock.json)
- [doc/package.json](doc/package.json)
- [doc/releases/eol_releases.rst](doc/releases/eol_releases.rst)
- [doc/releases/index.rst](doc/releases/index.rst)
- [doc/requirements.in](doc/requirements.in)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/templates/board.tmpl](doc/templates/board.tmpl)
- [scripts/ci/check_compliance.py](scripts/ci/check_compliance.py)
- [scripts/ci/pylintrc](scripts/ci/pylintrc)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py](scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py](scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py](scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py](scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py](scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py](scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py)
- [scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py](scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py)
- [scripts/pylib/twister/twisterlib/constants.py](scripts/pylib/twister/twisterlib/constants.py)
- [scripts/pylib/twister/twisterlib/environment.py](scripts/pylib/twister/twisterlib/environment.py)
- [scripts/pylib/twister/twisterlib/error.py](scripts/pylib/twister/twisterlib/error.py)
- [scripts/pylib/twister/twisterlib/handlers.py](scripts/pylib/twister/twisterlib/handlers.py)
- [scripts/pylib/twister/twisterlib/hardwaredata.py](scripts/pylib/twister/twisterlib/hardwaredata.py)
- [scripts/pylib/twister/twisterlib/hardwaremap.py](scripts/pylib/twister/twisterlib/hardwaremap.py)
- [scripts/pylib/twister/twisterlib/harness.py](scripts/pylib/twister/twisterlib/harness.py)
- [scripts/pylib/twister/twisterlib/harnessconfig.py](scripts/pylib/twister/twisterlib/harnessconfig.py)
- [scripts/pylib/twister/twisterlib/platform.py](scripts/pylib/twister/twisterlib/platform.py)
- [scripts/pylib/twister/twisterlib/runner.py](scripts/pylib/twister/twisterlib/runner.py)
- [scripts/pylib/twister/twisterlib/testinstance.py](scripts/pylib/twister/twisterlib/testinstance.py)
- [scripts/pylib/twister/twisterlib/testplan.py](scripts/pylib/twister/twisterlib/testplan.py)
- [scripts/pylib/twister/twisterlib/testsuite.py](scripts/pylib/twister/twisterlib/testsuite.py)
- [scripts/pylib/twister/twisterlib/testsuitedata.py](scripts/pylib/twister/twisterlib/testsuitedata.py)
- [scripts/requirements-actions.txt](scripts/requirements-actions.txt)
- [scripts/schemas/twister/platform-schema.yaml](scripts/schemas/twister/platform-schema.yaml)
- [scripts/schemas/twister/testsuite-schema.yaml](scripts/schemas/twister/testsuite-schema.yaml)
- [scripts/tests/twister/pytest_integration/test_harness_pytest.py](scripts/tests/twister/pytest_integration/test_harness_pytest.py)
- [scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml](scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml)
- [scripts/tests/twister/test_environment.py](scripts/tests/twister/test_environment.py)
- [scripts/tests/twister/test_handlers.py](scripts/tests/twister/test_handlers.py)
- [scripts/tests/twister/test_hardwaremap.py](scripts/tests/twister/test_hardwaremap.py)
- [scripts/tests/twister/test_harness.py](scripts/tests/twister/test_harness.py)
- [scripts/tests/twister/test_runner.py](scripts/tests/twister/test_runner.py)
- [scripts/tests/twister/test_testplan.py](scripts/tests/twister/test_testplan.py)
- [scripts/tests/twister/test_testsuite.py](scripts/tests/twister/test_testsuite.py)
- [scripts/tests/twister/test_twister.py](scripts/tests/twister/test_twister.py)
- [scripts/tests/twister_blackbox/test_shuffle.py](scripts/tests/twister_blackbox/test_shuffle.py)
- [scripts/west_commands/build.py](scripts/west_commands/build.py)
- [scripts/west_commands/build_helpers.py](scripts/west_commands/build_helpers.py)
- [scripts/west_commands/export.py](scripts/west_commands/export.py)
- [scripts/west_commands/flash.py](scripts/west_commands/flash.py)
- [scripts/west_commands/run_common.py](scripts/west_commands/run_common.py)
- [scripts/west_commands/sdk.py](scripts/west_commands/sdk.py)
- [scripts/west_commands/sign.py](scripts/west_commands/sign.py)
- [scripts/west_commands/tests/conftest.py](scripts/west_commands/tests/conftest.py)
- [scripts/west_commands/tests/test_build.py](scripts/west_commands/tests/test_build.py)
- [scripts/west_commands/tests/west_build/test_dir_fmt.py](scripts/west_commands/tests/west_build/test_dir_fmt.py)
- [scripts/west_commands/zcmake.py](scripts/west_commands/zcmake.py)
- [soc/raspberrypi/rpi_pico/rp2350/Kconfig](soc/raspberrypi/rpi_pico/rp2350/Kconfig)
- [tests/robot/NativeSimLibrary.py](tests/robot/NativeSimLibrary.py)
- [tests/robot/QemuSimLibrary.py](tests/robot/QemuSimLibrary.py)
- [tests/robot/SimLibraryBase.py](tests/robot/SimLibraryBase.py)
- [tests/robot/common_native.robot](tests/robot/common_native.robot)
- [tests/robot/common_qemu.robot](tests/robot/common_qemu.robot)

</details>



## Purpose and Scope

This document covers the development tooling, infrastructure, and automation systems used in the Zephyr RTOS project. It focuses on the high-level orchestration of the project's ecosystem, including:

- **West meta-tool**: Project management, module dependency tracking, and custom extensions.
- **Twister Test Runner**: Architecture for testplan generation and execution.
- **Code Quality Tools**: Compliance checking, static analysis, and maintainership automation.
- **Board/SoC Definitions**: Hardware configuration schemas and organization.

For detailed technical implementation, refer to the child pages:
- [West Commands and Extensions](#10.1)
- [Board and SoC Definitions](#10.2)
- [Code Quality and Static Analysis](#10.3)
- [Twister Test Runner and Harnesses](#10.4)

---

## West Meta-Tool and Extensions

West is the primary entry point for Zephyr developers. It manages the multi-repo structure defined in `west.yml` and provides a pluggable command-line interface for building, flashing, and debugging.

### Project Orchestration
The manifest file defines remotes and projects, allowing Zephyr to integrate over 70 external modules (HALs, filesystems, networking stacks) while maintaining specific version pinning [west.yml:1-405]().

### Custom Extensions
Zephyr extends West with project-specific commands located in `scripts/west_commands`. Key extensions include:
- `west build`: A convenience wrapper around CMake and Ninja/Make [scripts/west_commands/build.py:48-57]().
- `west sign`: Automates the creation of signed binaries for bootloaders like MCUboot or rimage [scripts/west_commands/sign.py:27-41]().
- `west flash/debug`: Interface with various hardware runners (OpenOCD, J-Link, pyOCD).

For details on extending West or using specific runners, see [West Commands and Extensions](#10.1).

---

## Board and SoC Infrastructure

Zephyr uses a structured hierarchy to define hardware, moving from generic architecture code to specific SoC families and finally to board-level configurations.

### Hardware Hierarchy
Hardware definitions are organized in a YAML-based schema that maps physical silicon to build-system entities.
- **SoC Definitions**: Organized by vendor and series (e.g., `soc/nxp/mcx/mcxw/mcxw2xx/soc.yml`), these define CPU cores, memory maps, and base peripherals [soc/nxp/mcx/mcxw/mcxw2xx/Kconfig:1-8]().
- **Board Definitions**: Located in `boards/`, these include DeviceTree overlays, default Kconfig fragments (`_defconfig`), and `board.yml` metadata for the build system.

### Diagram: Hardware Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Board["Physical Development Board"]
        SoC["Silicon Chip (SoC)"]
        Family["Chip Family"]
    end

    subgraph "Code Entity Space"
        BYML["board.yml<br/>(Metadata)"]
        DTS["board.dts<br/>(Devicetree)"]
        SYML["soc.yml<br/>(Hierarchy)"]
        KCON["Kconfig.soc<br/>(Symbols)"]
    end

    Board --> BYML
    Board --> DTS
    SoC --> SYML
    Family --> KCON

    SYML -->|"defines"| SOC_NAME["CONFIG_SOC_EFR32BG22"]
    KCON -->|"selects"| ARCH["CONFIG_ARM_CORTEX_M"]
```
Sources: [soc/silabs/soc.yml:1-233](), [soc/nxp/mcx/mcxw/mcxw7xx/Kconfig:1-18]()

For details on creating new board definitions, see [Board and SoC Definitions](#10.2).

---

## Code Quality and Maintainership

Zephyr employs a rigorous automated review system to maintain code quality across thousands of monthly contributions.

### Maintainership and PR Assignment
The project uses `MAINTAINERS.yml` to map file patterns to GitHub handles [MAINTAINERS.yml:1-13500](). The `set_assignees.py` script parses this file during PR creation to automatically request reviews from the correct subject matter experts [scripts/ci/set_assignees.py:220-480]().

### Compliance Checking
A dedicated compliance suite (`check_compliance.py`) runs on every PR to verify:
- **Checkpatch**: Coding style and formatting [scripts/ci/check_compliance.py:68-86]().
- **Kconfig/DTS**: Validation of configuration symbols and devicetree bindings.
- **Licensing**: Verification of SPDX headers using the REUSE tool [scripts/ci/check_compliance.py:48-49]().

For details on static analysis and compliance tools, see [Code Quality and Static Analysis](#10.3).

---

## Twister Test Runner

Twister is Zephyr's specialized test execution engine. It is responsible for discovering tests, building them for multiple platforms, and executing them in various environments (QEMU, hardware, or simulators).

### Execution Pipeline
Twister processes a `testplan.json` to determine which test scenarios apply to which hardware platforms [scripts/pylib/twister/twisterlib/testplan.py:147-164]().

### Diagram: Twister Execution Flow
```mermaid
graph LR
    subgraph "Test Discovery"
        YAML["testcase.yaml"]
        SCAN["scan_testsuite_path()"]
    end

    subgraph "Build & Run"
        PB["ProjectBuilder"]
        CM["CMake/Ninja"]
        HAND["Handler<br/>(Device/Sim/QEMU)"]
    end

    subgraph "Results"
        HARN["Harness<br/>(Ztest/Pytest)"]
        REP["ReportGenerator"]
    end

    YAML --> SCAN
    SCAN --> PB
    PB --> CM
    CM --> HAND
    HAND --> HARN
    HARN --> REP
```
Sources: [scripts/pylib/twister/twisterlib/runner.py:79-152](), [scripts/pylib/twister/twisterlib/harness.py:45-77]()

### Key Components
- **Harnesses**: Logic to parse test output (e.g., Ztest console output or Pytest scripts) [scripts/pylib/twister/twisterlib/harness.py:171-201]().
- **Handlers**: Abstractions for execution environments like `DeviceHandler` for serial-attached boards or `QEMUHandler` [scripts/pylib/twister/twisterlib/handlers.py:78-112]().

For details on the Twister architecture and adding new tests, see [Twister Test Runner and Harnesses](#10.4).

---

## Statistics and Analysis
Zephyr infrastructure includes reporting tools like `twister_report_analyzer.py` to identify flaky tests and `merged_prs.py` to track project velocity and maintainer responsiveness [scripts/ci/stats/merged_prs.py:46-141](), [scripts/ci/twister_report_analyzer.py:1-400]().

Sources:
- [scripts/ci/check_compliance.py:1-112]()
- [scripts/west_commands/build.py:37-57]()
- [scripts/pylib/twister/twisterlib/testplan.py:147-194]()
- [scripts/pylib/twister/twisterlib/runner.py:79-163]()
- [MAINTAINERS.yml:1-100]()

---

