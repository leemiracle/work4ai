<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-software-src/riscv-isa-sim · page 6 Build System and Testing · fetched 2026-11-19 -->

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/apt-packages.txt](.github/workflows/apt-packages.txt)
- [.github/workflows/brew-packages.txt](.github/workflows/brew-packages.txt)
- [.github/workflows/continuous-integration.yml](.github/workflows/continuous-integration.yml)
- [.github/workflows/debug-smoke.yml](.github/workflows/debug-smoke.yml)
- [.gitmodules](.gitmodules)
- [Makefile.in](Makefile.in)
- [ci-tests/build-spike](ci-tests/build-spike)
- [ci-tests/lrsc-reservation-set.S](ci-tests/lrsc-reservation-set.S)
- [ci-tests/mcontrol6-napot-maskmax.S](ci-tests/mcontrol6-napot-maskmax.S)
- [ci-tests/mnret-double-trap-rv32.cmd](ci-tests/mnret-double-trap-rv32.cmd)
- [ci-tests/mnret-double-trap.S](ci-tests/mnret-double-trap.S)
- [ci-tests/mnret-double-trap.cmd](ci-tests/mnret-double-trap.cmd)
- [ci-tests/run-snippy-test.sh](ci-tests/run-snippy-test.sh)
- [ci-tests/run-snippy-tests.sh](ci-tests/run-snippy-tests.sh)
- [ci-tests/test-mcontrol6-napot-maskmax](ci-tests/test-mcontrol6-napot-maskmax)
- [ci-tests/test-mnret-double-trap](ci-tests/test-mnret-double-trap)
- [ci-tests/test-spike](ci-tests/test-spike)
- [config.h.in](config.h.in)
- [configure](configure)
- [configure.ac](configure.ac)
- [customext/customext.ac](customext/customext.ac)
- [customext/customext.mk.in](customext/customext.mk.in)
- [customext/dummy_rocc_test.c](customext/dummy_rocc_test.c)
- [disasm/disasm.mk.in](disasm/disasm.mk.in)
- [fesvr/byteorder.h](fesvr/byteorder.h)
- [fesvr/fesvr.mk.in](fesvr/fesvr.mk.in)
- [riscv-riscv.pc.in](riscv-riscv.pc.in)
- [riscv/insns/mnret.h](riscv/insns/mnret.h)
- [riscv/riscv.ac](riscv/riscv.ac)
- [spike_main/spike_main.mk.in](spike_main/spike_main.mk.in)

</details>



## Purpose and Scope

This document provides an overview of Spike's build system architecture, which uses the **Modular C++ Build System (MCPPBS)** framework [Makefile.in:1-3](), and its testing infrastructure [ci-tests/test-spike:1-137](). It covers the configuration process, subproject organization, installation, and the CI/testing environment [.github/workflows/continuous-integration.yml:1-69](). 

As a parent page, this section introduces the core concepts and links to detailed child pages:
- **[Build Configuration and Compilation](#6.1)** — Details on the `configure` script [configure.ac:1-134](), autoconf m4 macros [configure.ac:46-53](), Makefile generation [Makefile.in:1-193](), subproject template systems, and compiler flags [Makefile.in:96-102]().
- **[Continuous Integration and Testing](#6.2)** — Documentation on the GitHub Actions pipeline [.github/workflows/continuous-integration.yml:1-69](), test scripts (`build-spike`, `test-spike`) [ci-tests/build-spike:1-23](), [ci-tests/test-spike:1-137](), `snippy`-based random testing [ci-tests/run-snippy-test.sh:1-42](), and DTB discovery tests [ci-tests/test-spike:105-118]().
- **[RISC-V Architectural Test Target](#6.3)** — Integration details with `riscv-arch-test`, model macros, and signature generation [ci-tests/build-spike:1-23]().

Sources: [Makefile.in:1-15](), [configure.ac:1-134](), [.github/workflows/continuous-integration.yml:1-69]()

## Build System Architecture

Spike uses the **Modular C++ Build System (MCPPBS)**, a custom build framework built on top of GNU Autoconf and Make [Makefile.in:1-15](), [configure.ac:1-124](). MCPPBS provides a template-based system for managing multiple interdependent subprojects (`fesvr`, `riscv`, `disasm`, `customext`, `fdt`, `softfloat`, `spike_main`, `spike_dasm`) with consistent build rules [configure.ac:112](), [spike_main/spike_main.mk.in:1-7]().

### Diagram: Build System Architecture and Data Flow

```mermaid
graph TB
    subgraph "ConfigurationPhase"
        CONFIGURE_AC["configure.ac"]
        AUTOCONF["autoconf"]
        CONFIGURE["configure"]
        CONFIG_STATUS["config.status"]
    end
    
    subgraph "MakefileGeneration"
        MAKEFILE_IN["Makefile.in"]
        SUBPROJ_MK_IN["*.mk.in"]
        CONFIG_H_IN["config.h.in"]
        MAKEFILE["Makefile"]
        CONFIG_H["config.h"]
        SUBPROJ_MK["*.mk"]
    end
    
    subgraph "BuildPhase"
        MAKE["make"]
        SUBPROJ_TEMPLATE["subproject_template"]
        COMPILE["COMPILE"]
        LINK["LINK"]
        OBJECTS["ObjectFiles"]
        LIBRARIES["Libraries"]
        PROGRAMS["Programs"]
    end
    
    CONFIGURE_AC --> AUTOCONF
    AUTOCONF --> CONFIGURE
    CONFIGURE --> CONFIG_STATUS
    
    CONFIG_STATUS --> MAKEFILE
    CONFIG_STATUS --> CONFIG_H
    CONFIG_STATUS --> SUBPROJ_MK
    
    MAKEFILE_IN --> MAKEFILE
    SUBPROJ_MK_IN --> SUBPROJ_MK
    CONFIG_H_IN --> CONFIG_H
    
    MAKEFILE --> MAKE
    SUBPROJ_MK --> MAKE
    
    MAKE --> SUBPROJ_TEMPLATE
    SUBPROJ_TEMPLATE --> COMPILE
    SUBPROJ_TEMPLATE --> LINK
    
    COMPILE --> OBJECTS
    OBJECTS --> LIBRARIES
    OBJECTS --> PROGRAMS
    LIBRARIES --> LINK
    LINK --> PROGRAMS
```

Sources: [Makefile.in:1-40](), [configure.ac:1-134](), [Makefile.in:160-193]()

The build process has three distinct phases:
1. **Configuration Phase**: `configure.ac` is processed by `autoconf` to generate the `configure` script, which performs platform detection, compiler checks, and library discovery [configure.ac:39-123]().
2. **Makefile Generation**: The `configure` script instantiates templates (`Makefile.in`, `*.mk.in`, `config.h.in`) with detected configuration variables [Makefile.in:35-74](), [configure.ac:129-133]().
3. **Build Phase**: `make` processes the generated `Makefile` using subproject makefile fragments and template rules to compile source files into libraries and binaries [Makefile.in:114-128](), [Makefile.in:160-162]().

Sources: [Makefile.in:1-40](), [configure.ac:1-134](), [Makefile.in:160-193]()

## Build Configuration and Compilation

The configuration system relies on GNU Autoconf to generate a portable `configure` script that detects platform capabilities, compiler flags, and target dependencies [configure.ac:39-123](). Subprojects are organized hierarchically and enabled via MCPPBS macros in `configure.ac`, pulling in corresponding `.mk.in` fragments [configure.ac:112](), [spike_main/spike_main.mk.in:1-7]().

For detailed information on autoconf m4 macros, helper scripts, compiler flags, dependency tracking, and the complete build/test/install workflow, see [Build Configuration and Compilation](#6.1).

Sources: [configure.ac:1-134](), [Makefile.in:35-146](), [spike_main/spike_main.mk.in:1-7]()

## Continuous Integration and Testing

Testing is fully integrated into Spike's development lifecycle. Continuous integration pipelines run automated test suites on GitHub Actions across Linux and macOS environments [.github/workflows/continuous-integration.yml:1-69](), [.github/workflows/debug-smoke.yml:1-68](). The test suite executes unit checks, proxy kernel (`pk`) application tests, `snippy`-based random instruction sequences [ci-tests/run-snippy-test.sh:1-42](), and debug module validation [.github/workflows/debug-smoke.yml:56-68]().

For comprehensive documentation on the CI pipeline, test scripts (`ci-tests/build-spike`, `ci-tests/test-spike`), custom extension tests, and DTB discovery tests, see [Continuous Integration and Testing](#6.2).

Sources: [.github/workflows/continuous-integration.yml:1-69](), [.github/workflows/debug-smoke.yml:1-68](), [ci-tests/test-spike:1-137]()

## RISC-V Architectural Test Target

Spike integrates with the `riscv-arch-test` framework, serving as a standard simulation target for verifying ISA compliance. It relies on target-specific header files (`model_test.h`) and extension makefile fragments to execute architectural tests and collect test signatures [ci-tests/build-spike:1-23]().

For implementation details on model test macros, device makefile includes per extension, and signature generation, see [RISC-V Architectural Test Target](#6.3).

Sources: [ci-tests/build-spike:1-23]()

## Installation Layout

The installation process places compiled artifacts into a prefix-based directory hierarchy defined by make variables [Makefile.in:57-63]():

| Directory Variable | Path | Contents |
|-------------------|------|----------|
| `install_hdrs_dir` | `$prefix/include` | Public header files [Makefile.in:61]() |
| `install_libs_dir` | `$prefix/lib` | Static and shared libraries (`libriscv.a`, etc.) [Makefile.in:62]() |
| `install_exes_dir` | `$prefix/bin` | Binary programs (`spike`, `spike-dasm`) [Makefile.in:63]() |

Sources: [Makefile.in:55-64](), [ci-tests/build-spike:8-22]()

---

