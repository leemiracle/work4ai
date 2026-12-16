<!-- source: DeepWiki mcp.deepwiki.com · repo BinaryAnalysisPlatform/bap · page 9 Development and CI/CD · fetched 2026-11-16 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-ghidra/action.yml](.github/actions/install-ghidra/action.yml)
- [.github/workflows/full.yml](.github/workflows/full.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/oasis.yml](.github/workflows/oasis.yml)
- [.github/workflows/opam.yml](.github/workflows/opam.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/weekly-regress.yml](.github/workflows/weekly-regress.yml)
- [Makefile](Makefile)
- [bap-llvm.opam](bap-llvm.opam)
- [bap-primus-symbolic-executor.opam](bap-primus-symbolic-executor.opam)
- [lib/bap_core_theory/bap_core_theory_pass.ml](lib/bap_core_theory/bap_core_theory_pass.ml)
- [lib/bap_types/bap_bil.ml](lib/bap_types/bap_bil.ml)
- [lib/bap_types/bap_exp.ml](lib/bap_types/bap_exp.ml)
- [lib/bap_types/bap_exp.mli](lib/bap_types/bap_exp.mli)
- [lib/bap_types/bap_helpers.ml](lib/bap_types/bap_helpers.ml)
- [lib/bap_types/bap_helpers.mli](lib/bap_types/bap_helpers.mli)
- [lib/bap_types/bap_size.ml](lib/bap_types/bap_size.ml)
- [plugins/bil/bil_semantics.ml](plugins/bil/bil_semantics.ml)
- [tools/install-ghidra.sh](tools/install-ghidra.sh)

</details>



This document covers BAP's development infrastructure, continuous integration, and continuous deployment processes. It explains the build systems, testing frameworks, CI/CD pipelines, and release workflows that support BAP development.

For information about the plugin system and extensibility, see [Plugin System](#8). For details about the build system configuration, see [Build System Deep Dive](#9.1).

## Build System Architecture

BAP supports multiple build systems to accommodate different development workflows and packaging requirements. The primary systems are Dune (modern) and OASIS (legacy), with a traditional Makefile providing high-level coordination.

```mermaid
graph TB
    subgraph "Build System Coordination"
        MAKEFILE["Makefile"]
        CONFIGURE["tools/configure.ml"]
        SETUP["setup.exe"]
    end
    
    subgraph "Modern Stack"
        DUNE["Dune Build System"]
        DUNE_PROJECT["dune-project"]
        OPAM_FILES["*.opam files"]
    end
    
    subgraph "Legacy Stack"
        OASIS["OASIS Build System"]
        OASIS_FILE["_oasis"]
        SETUP_ML["setup.ml"]
    end
    
    subgraph "External Dependencies"
        LLVM_CONFIG["conf-bap-llvm"]
        GHIDRA_INSTALL["tools/install-ghidra.sh"]
        GHIDRA_ACTION[".github/actions/install-ghidra"]
    end
    
    MAKEFILE --> SETUP
    MAKEFILE --> DUNE
    CONFIGURE --> LLVM_CONFIG
    DUNE --> DUNE_PROJECT
    DUNE_PROJECT --> OPAM_FILES
    OASIS --> OASIS_FILE
    OASIS_FILE --> SETUP_ML
    SETUP_ML --> SETUP
    GHIDRA_INSTALL --> GHIDRA_ACTION
```

**Build System Coordination**
The [Makefile:1-70]() serves as the primary entry point, coordinating between different build systems and providing common targets like `build`, `install`, `test`, and `check`.

Sources: Makefile, tools/configure.ml

## CI/CD Pipeline Overview

BAP's CI/CD infrastructure uses GitHub Actions with multiple workflows targeting different scenarios and environments. Each workflow serves a specific purpose in the development and release cycle.

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to Repository"]
        PR["Pull Request"]
        SCHEDULE_NIGHTLY["Nightly Schedule"]
        SCHEDULE_WEEKLY["Weekly Schedule"]
        MANUAL["Manual Dispatch"]
    end
    
    subgraph "Core Workflows"
        MAIN[".github/workflows/main.yml"]
        FULL[".github/workflows/full.yml"]
        OPAM[".github/workflows/opam.yml"]
        OASIS[".github/workflows/oasis.yml"]
    end
    
    subgraph "Scheduled Workflows"
        NIGHTLY[".github/workflows/nightly.yml"]
        WEEKLY[".github/workflows/weekly-regress.yml"]
        RELEASE[".github/workflows/release.yml"]
    end
    
    subgraph "Test Matrix"
        OCAML_VERSIONS["OCaml 4.08.x, 4.14.x"]
        OS_MATRIX["ubuntu-latest, macos-latest"]
        PACKAGE_SETS["Main packages, Full packages"]
    end
    
    PUSH --> MAIN
    PUSH --> OPAM
    PR --> MAIN
    PR --> FULL
    PR --> OASIS
    SCHEDULE_NIGHTLY --> NIGHTLY
    SCHEDULE_WEEKLY --> WEEKLY
    MANUAL --> RELEASE
    
    MAIN --> OCAML_VERSIONS
    FULL --> PACKAGE_SETS
    NIGHTLY --> OS_MATRIX
```

**Workflow Specialization**
- `main.yml`: Core package testing on multiple OCaml versions
- `full.yml`: Complete package suite including `bap-extra`
- `opam.yml`: Installation testing via OPAM
- `oasis.yml`: Legacy OASIS build system validation
- `nightly.yml`: Comprehensive daily testing
- `weekly-regress.yml`: Regression testing with latest release

Sources: .github/workflows/main.yml, .github/workflows/full.yml, .github/workflows/opam.yml, .github/workflows/oasis.yml, .github/workflows/nightly.yml, .github/workflows/weekly-regress.yml

## Testing Infrastructure

The testing framework combines unit tests, functional tests, and integration tests with external tool validation.

```mermaid
graph TB
    subgraph "Test Execution"
        MAKE_CHECK["make check"]
        DUNE_TEST["dune test"]
        FUNCTIONAL_TESTS["Functional Tests"]
    end
    
    subgraph "Test Dependencies"
        DEJAGNU["dejagnu"]
        TESTSUITE_REPO["bap-testsuite repository"]
        EXTERNAL_TOOLS["LLVM, Ghidra, IDA, Radare2"]
    end
    
    subgraph "Test Artifacts"
        OPAM_LOG["~/.opam/log"]
        BAP_LOG["~/.local/state/bap"]
        UNIT_LOGS["_build/default/lib_test/*/oUnit-*.log"]
        FUN_LOGS["testsuite/*.log, testsuite/logs"]
    end
    
    MAKE_CHECK --> TESTSUITE_REPO
    MAKE_CHECK --> DEJAGNU
    DUNE_TEST --> UNIT_LOGS
    FUNCTIONAL_TESTS --> FUN_LOGS
    EXTERNAL_TOOLS --> BAP_LOG
    
    MAKE_CHECK --> OPAM_LOG
    DUNE_TEST --> OPAM_LOG
```

**Test Categories**
- **Unit Tests**: OCaml-based tests using OUnit framework
- **Functional Tests**: DejaGnu-based integration tests
- **Regression Tests**: Historical behavior validation
- **External Tool Tests**: Integration with disassemblers and analyzers

The [Makefile:51-58]() defines the test execution flow, including testsuite repository cloning and revision-specific testing.

Sources: Makefile, .github/workflows/main.yml, .github/workflows/full.yml

## External Dependencies Management

BAP integrates with several external tools and libraries, requiring sophisticated dependency management in CI/CD environments.

```mermaid
graph TB
    subgraph "System Dependencies"
        APT_DEPS["dejagnu, clang, libncurses5-dev"]
        BREW_DEPS["deja-gnu, zstd"]
    end
    
    subgraph "OPAM Dependencies"
        CONF_BAP_LLVM["conf-bap-llvm"]
        CONF_BINUTILS["conf-binutils"]
        BAS_REPO["bap opam repository"]
    end
    
    subgraph "Custom Installations"
        GHIDRA_SH["tools/install-ghidra.sh"]
        GHIDRA_ACTION[".github/actions/install-ghidra"]
        GHIDRA_CACHE["GitHub Actions Cache"]
    end
    
    subgraph "Build Configuration"
        CONFIGURE_ML["tools/configure.ml"]
        LLVM_CONFIG["--with-llvm-config"]
        OBJDUMP_PATHS["--objdump-paths"]
    end
    
    APT_DEPS --> CONF_BAP_LLVM
    BREW_DEPS --> CONF_BAP_LLVM
    BAS_REPO --> CONF_BAP_LLVM
    GHIDRA_SH --> GHIDRA_ACTION
    GHIDRA_ACTION --> GHIDRA_CACHE
    CONFIGURE_ML --> LLVM_CONFIG
    CONF_BINUTILS --> OBJDUMP_PATHS
```

**Ghidra Installation Process**
The [tools/install-ghidra.sh:1-35]() script downloads, builds, and installs Ghidra libraries from source. The [.github/actions/install-ghidra/action.yml:1-26]() provides caching for CI efficiency.

Sources: tools/install-ghidra.sh, .github/actions/install-ghidra/action.yml, .github/workflows/main.yml

## Release Automation

The release process is automated through GitHub Actions, creating development builds on a scheduled basis.

```mermaid
graph TB
    subgraph "Release Triggers"
        WEEKLY_SCHEDULE["Saturday 00:00 UTC"]
        MANUAL_DISPATCH["workflow_dispatch"]
    end
    
    subgraph "Release Workflow"
        RELEASE_YML[".github/workflows/release.yml"]
        VERSION_ENV["VERSION: 2.6.0"]
        RELEASE_SCRIPT["tools/release.sh"]
    end
    
    subgraph "Build Process"
        DEB_PACKAGES["Build deb packages"]
        OPAM_INSTALL["opam install bap.master"]
        BAS_TESTING_REPO["bap testing repository"]
    end
    
    subgraph "Artifact Publishing"
        PRERELEASE["v2.6.0-alpha prerelease"]
        ARTIFACT_UPLOAD["bap/* files"]
        AUTO_RELEASE["marvinpinto/action-automatic-releases"]
    end
    
    WEEKLY_SCHEDULE --> RELEASE_YML
    MANUAL_DISPATCH --> RELEASE_YML
    RELEASE_YML --> VERSION_ENV
    VERSION_ENV --> RELEASE_SCRIPT
    RELEASE_SCRIPT --> DEB_PACKAGES
    BAS_TESTING_REPO --> OPAM_INSTALL
    DEB_PACKAGES --> PRERELEASE
    ARTIFACT_UPLOAD --> AUTO_RELEASE
```

**Release Configuration**
The [.github/workflows/release.yml:15-16]() configures `OPAMJOBS: 2` and `OPAMRETRES: 8` for parallel processing and retry logic. The release creates alpha prereleases with automatic tag management.

Sources: .github/workflows/release.yml, tools/release.sh

## Development Environment Setup

The development workflow supports multiple build configurations and testing scenarios.

| Build Method | Configuration Command | Build Command | Use Case |
|--------------|----------------------|---------------|----------|
| **Dune** | `ocaml tools/configure.ml --with-llvm-config=$(opam var conf-bap-llvm:config)` | `dune build` | Modern development |
| **OASIS** | `./configure --enable-everything --with-llvm-config=$(opam var conf-bap-llvm:config)` | `make` | Legacy compatibility |
| **OPAM** | N/A | `opam install bap` | Package installation |

**Environment Variables**
- `BAP_DEBUG`: Controls setup verbosity [Makefile:1-5]()
- `BAP_LOG_DIR`: Specifies log directory location
- `OPAMJOBS`: Parallel build job count
- `OPAMRETRES`: OPAM retry attempts

**Testing Commands**
- `make check`: Functional testing with external testsuite
- `dune test`: Unit testing execution
- `make TOOLS=mc check`: Limited MC tool testing

Sources: Makefile, .github/workflows/full.yml, .github/workflows/oasis.yml

## Artifact Collection and Debugging

CI workflows systematically collect build artifacts and logs for debugging failed builds.

```mermaid
graph TB
    subgraph "Log Categories"
        OPAM_LOGS["OPAM Logs<br/>~/.opam/log"]
        BAP_LOGS["BAP State Logs<br/>~/.local/state/bap"]
        UNIT_LOGS["Unit Test Logs<br/>_build/default/lib_test/*/oUnit-*.log"]
        FUNCTIONAL_LOGS["Functional Test Logs<br/>testsuite/*.log, testsuite/logs"]
    end
    
    subgraph "Upload Actions"
        UPLOAD_OPAM["actions/upload-artifact@v4<br/>opam-log-*"]
        UPLOAD_BAP["actions/upload-artifact@v4<br/>bap-log-*"]
        UPLOAD_UNIT["actions/upload-artifact@v4<br/>unit-tests-log-*"]
        UPLOAD_FUN["actions/upload-artifact@v4<br/>fun-tests-log-*"]
    end
    
    subgraph "Naming Convention"
        MATRIX_NAME["${{ matrix.os }}-${{ matrix.ocaml-compiler }}"]
        WORKFLOW_NAME["workflow-name-suffix"]
    end
    
    OPAM_LOGS --> UPLOAD_OPAM
    BAP_LOGS --> UPLOAD_BAP
    UNIT_LOGS --> UPLOAD_UNIT
    FUNCTIONAL_LOGS --> UPLOAD_FUN
    
    MATRIX_NAME --> UPLOAD_OPAM
    WORKFLOW_NAME --> UPLOAD_BAP
```

**Conditional Upload**
All artifact uploads use `if: ${{ always() }}` to ensure log collection even when builds fail, enabling post-mortem debugging of CI issues.

Sources: .github/workflows/main.yml, .github/workflows/full.yml, .github/workflows/nightly.yml

---

