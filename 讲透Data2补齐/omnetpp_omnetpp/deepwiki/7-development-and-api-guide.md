<!-- source: DeepWiki mcp.deepwiki.com · repo omnetpp/omnetpp · page 7 Development and API Guide · fetched 2026-11-22 -->

# Development and API Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/API-changes.txt](doc/API-changes.txt)
- [src/utils/opp_featuretool](src/utils/opp_featuretool)
- [src/utils/opp_fingerprinttest](src/utils/opp_fingerprinttest)
- [src/utils/opp_runall](src/utils/opp_runall)
- [src/utils/opp_test](src/utils/opp_test)
- [test/core/cLog_5.test](test/core/cLog_5.test)
- [test/core/inifile_iteration_3.test](test/core/inifile_iteration_3.test)
- [test/featuretool/badstatelist.test](test/featuretool/badstatelist.test)
- [test/featuretool/cleandefines.test](test/featuretool/cleandefines.test)
- [test/featuretool/cleanoptions.test](test/featuretool/cleanoptions.test)
- [test/featuretool/missingfilenedfolders.test](test/featuretool/missingfilenedfolders.test)
- [test/featuretool/missingfileoppfeatures.test](test/featuretool/missingfileoppfeatures.test)

</details>



## Purpose and Scope

This page provides resources for OMNeT++ developers working on simulation models or extending the framework. It covers API evolution, the development toolchain, and infrastructure for testing and debugging.

- **[API Evolution and Migration](#7.1)**: Documenting API changes across versions, deprecations, and migration paths for existing models.
- **[Development Workflow and Tools](#7.2)**: Explaining the toolchain including `opp_test`, `opp_makemake`, `opp_msgc`, and debugging utilities.
- **[IDE Integration (Eclipse CDT and Launch)](#7.3)**: Detailing how the IDE manages builds, launches, and native library bridges.

---

## API Evolution and Migration

OMNeT++ maintains detailed logs of API changes to assist developers in migrating models between versions.

### API Change Documentation
The primary sources for tracking changes are:
- `WHATSNEW.md`: High-level feature announcements and major changes.
- `doc/API-changes.txt`: Technical compatibility notes and deprecation warnings [doc/API-changes.txt:1-6]().
- `ChangeLog` files: Found in various source directories (e.g., `src/sim/`, `src/common/`), providing granular implementation history [doc/API-changes.txt:9-10]().

### Key Changes in Recent Versions

| Version | Significant API Changes |
| :--- | :--- |
| **6.4** | Added `cIRngManager` for pluggable RNG management [doc/API-changes.txt:38-43](). `WATCH()` became a universal macro supporting STL containers [doc/API-changes.txt:81-82](). `cPar` gained `unparse()` [doc/API-changes.txt:35-36](). `cException` refactored `appendMessage()`/`prependMessage()` [doc/API-changes.txt:63-68](). |
| **6.3** | `cExpression::Context` updated with `targetPar` (type `cPar*`) [doc/API-changes.txt:125-127](). `cCommBuffer` classes moved out of `parsim/` to be globally available [doc/API-changes.txt:136-139](). |
| **6.2** | Added `WATCH_EXPR()` and `WATCH_LAMBDA()` [doc/API-changes.txt:147-149](). `cTopology` gained lambda-based `extractFromNetwork()` [doc/API-changes.txt:150-153](). |
| **6.1** | `SimTime` constructors and error messages refined [doc/API-changes.txt:212-224](). `cEnum` methods now use `intval_t` [doc/API-changes.txt:191-193](). |

For a detailed guide on migrating existing models, see [API Evolution and Migration](#7.1).

**Sources:** [doc/API-changes.txt:1-193]()

---

## Development Workflow and Tools

The OMNeT++ development environment relies on a suite of command-line utilities and libraries to automate the build and test process.

### Build and Code Generation
- **opp_makemake**: Generates project Makefiles.
- **opp_msgtool**: Refactored for better type lookup and `cClassDescriptor` method generation (e.g., `getValueAsString`).
- **opp_featuretool**: This Python script (`src/utils/opp_featuretool`) manipulates OMNeT++ project features, reading configuration from `.oppfeatures` and managing feature states in `.oppfeaturestate` [src/utils/opp_featuretool:2-5, 19-21](). It can list features, enable/disable them, and generate compiler flags or definitions based on their state [src/utils/opp_featuretool:187-194]().
- **opp_msgc**: Modernized lexer/parser and improved support for `enum class` and `@underlyingType`.

### Testing and Debugging
- **opp_test**: This Python script (`src/utils/opp_test`) is the regression testing tool for OMNeT++ [src/utils/opp_test:2-4](). It uses the `omnetpp.test` library to run tests and report results [src/utils/opp_test:9-12]().
- **opp_fingerprinttest**: This tool (`src/utils/opp_fingerprinttest`) performs fingerprint-based regression tests by running simulations and comparing their output fingerprints against expected values [src/utils/opp_fingerprinttest:2-7](). It supports filtering and updating fingerprints, and can integrate into larger test suites [src/utils/opp_fingerprinttest:13-15, 133-141]().
- **opp_runall**: This Python script (`src/utils/opp_runall`) executes multiple OMNeT++ simulation runs in parallel, leveraging multiple CPUs [src/utils/opp_runall:2-4, 19-20](). It generates a temporary Makefile to manage batch execution of simulation commands [src/utils/opp_runall:67-68, 129-176]().
- **opp_dbgdap**: Internal helper script used by the IDE to launch the LSP4E DAP debugger.
- **opp_python_repl**: New script to start an IPython REPL with the OMNeT++ analysis packages pre-loaded.

### Common Library Utilities
- **Numerical Stability**: `cStdDev` and result filters now use Neumaier (KBN) compensated summation (`statsum_t`) and `std::fma()` for improved precision.
- **String and Data**: Added `opp_dtoa()` for locale-independent, round-trip capable double-to-string conversion.

For details on the development toolchain, see [Development Workflow and Tools](#7.2).

**Sources:** [src/utils/opp_test:2-13](), [src/utils/opp_featuretool:2-194](), [src/utils/opp_fingerprinttest:2-141](), [src/utils/opp_runall:2-176]()

---

## IDE Integration (Eclipse CDT and Launch)

The OMNeT++ IDE provides specialized tools for simulation development, building on Eclipse CDT.

### Project and Build Management
The IDE tracks project features and manages NED source folders. The **Project Installer** was improved to validate dependencies and apply file substitutions automatically.

### Simulation Launching and UI
- **LSP4E DAP Debugger**: The IDE now uses a new debugger integration, replacing older GDB-MI based approaches.
- **Inifile Editor**: Split into a core analysis engine and a UI plugin to allow other tools (like NED refactoring) to use its logic without the full UI.
- **NED Editor**: Added rename refactoring for types, submodules, and gates, with preview and undo support.
- **Qtenv Improvements**: Redesigned **Generic Object Inspector** with preferred display modes (Children vs Details).

For details on IDE internals, see [IDE Integration (Eclipse CDT and Launch)](#7.3).

---

## Code Entity to System Mapping

### Task to Entity Mapping
```mermaid
graph TD
    subgraph "Simulation Development"
        "Define Messages" --> "opp_msgc"
        "Manage Features" --> "opp_featuretool"
        "Configure Run" --> "cConfigurationEx"
    end

    subgraph "Testing & Verification"
        "Regression Test" --> "opp_test"
        "Fingerprint Check" --> "opp_fingerprinttest"
        "Parallel Execution" --> "opp_runall"
    end

    subgraph "Code Entities"
        "opp_test" --> "src/utils/opp_test"
        "opp_fingerprinttest" --> "src/utils/opp_fingerprinttest"
        "opp_runall" --> "src/utils/opp_runall"
        "opp_featuretool" --> "src/utils/opp_featuretool"
        "opp_msgc" --> "src/nedxml/opp_msgc"
        "cConfigurationEx" --> "src/envir/cconfiguration.h"
    end
```
**Sources:** [src/utils/opp_test:1-13](), [src/utils/opp_fingerprinttest:1-15](), [src/utils/opp_runall:1-16](), [src/utils/opp_featuretool:1-15](), [src/nedxml/opp_msgc](), [src/envir/cconfiguration.h]()

### Build and Code Generation Pipeline
```mermaid
graph LR
    subgraph "Source Files"
        "MSG files" --> "opp_msgc"
        "NED files" --> "cNedNetworkBuilder"
        "Project Features (.oppfeatures)" --> "opp_featuretool"
    end

    subgraph "Generated Artifacts"
        "opp_msgc" --> "Generated C++ Message Classes (.cc/.h)"
        "opp_featuretool" --> "Feature State (.oppfeaturestate)"
        "opp_featuretool" --> "NED Exclusions (.nedexclusions)"
    end

    subgraph "Build System"
        "Generated C++ Message Classes (.cc/.h)" --> "opp_makemake"
        "Feature State (.oppfeaturestate)" --> "opp_makemake"
        "NED Exclusions (.nedexclusions)" --> "opp_makemake"
        "opp_makemake" --> "Makefile"
    end

    "opp_msgc" --> "src/nedxml/opp_msgc"
    "cNedNetworkBuilder" --> "src/sim/netbuilder/cNedNetworkBuilder.h"
    "opp_featuretool" --> "src/utils/opp_featuretool"
    "opp_makemake" --> "src/utils/opp_makemake"
```
**Sources:** [src/utils/opp_featuretool:19-22](), [src/utils/opp_makemake](), [src/nedxml/opp_msgc](), [src/sim/netbuilder/cNedNetworkBuilder.h]()

---

