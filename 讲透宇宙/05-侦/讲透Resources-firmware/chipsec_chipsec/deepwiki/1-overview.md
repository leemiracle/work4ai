<!-- source: DeepWiki mcp.deepwiki.com · repo chipsec/chipsec · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README](README)
- [README.md](README.md)
- [chipsec/chipset.py](chipsec/chipset.py)
- [chipsec/library/logger.py](chipsec/library/logger.py)
- [chipsec/library/returncode.py](chipsec/library/returncode.py)
- [chipsec/module.py](chipsec/module.py)
- [chipsec/module_common.py](chipsec/module_common.py)
- [chipsec/testcase.py](chipsec/testcase.py)
- [chipsec_main.py](chipsec_main.py)
- [chipsec_util.py](chipsec_util.py)
- [docs/sphinx/index.rst](docs/sphinx/index.rst)
- [docs/sphinx/start/Contact.rst](docs/sphinx/start/Contact.rst)
- [tests/modules/test_tgl_modules.py](tests/modules/test_tgl_modules.py)

</details>



This document provides an overview of CHIPSEC, explaining its purpose as a platform security assessment framework and introducing its core architectural components. For detailed information about specific subsystems, see [Architecture](#2) for the layered design, [Security Assessment Modules](#3) for the testing framework, [Hardware Access and Utilities](#4) for low-level interfaces, and [Build and Distribution](#5) for packaging and deployment.

## Purpose and Scope

CHIPSEC is a comprehensive framework for analyzing the security of PC platforms, including hardware components, system firmware (BIOS/UEFI), and platform-level configurations. It provides automated security testing capabilities, direct hardware access utilities, and forensic analysis tools that can operate across Windows, Linux, and UEFI shell environments.

The framework serves multiple purposes:
- **Security Assessment**: Automated testing of hardware protections, firmware configurations, and platform security features
- **Hardware Analysis**: Direct access to low-level interfaces including PCI, MMIO, MSR, and physical memory
- **Forensic Investigation**: Tools for acquiring and analyzing firmware artifacts and system state
- **Research and Development**: Extensible platform for developing new security tests and analysis techniques

## High-Level Architecture

CHIPSEC follows a layered architecture design that abstracts platform complexities while providing comprehensive hardware access capabilities.

### Framework Architecture Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        MAIN["chipsec_main.py<br/>ChipsecMain class"]
        UTIL["chipsec_util.py<br/>ChipsecUtil class"]
    end
    
    subgraph "Core Framework"
        CHIPSET["chipset.py<br/>Chipset class"]
        MODULES["module_common.py<br/>BaseModule system"]
        TESTCASE["testcase.py<br/>TestCase & Results"]
        LOGGER["logger.py<br/>Logger class"]
    end
    
    subgraph "Hardware Abstraction Layer"
        HAL_PCI["hal.pci<br/>PCI/PCIe Access"]
        HAL_MMIO["hal.mmio<br/>Memory Mapped I/O"]
        HAL_MSR["hal.msr<br/>Model Specific Registers"]
        HAL_MEM["hal.physmem<br/>Physical Memory"]
        HAL_CPU["hal.cpu<br/>CPU Features"]
    end
    
    subgraph "OS Helper Layer"
        OSHELPER["helper.oshelper<br/>Platform Detection"]
        HELPERS["Linux/Windows/EFI/DAL<br/>Helper implementations"]
    end
    
    subgraph "Kernel Access Layer"
        DRIVERS["Kernel Drivers<br/>chipsec_km.c / chipsec_hlpr.sys"]
    end
    
    subgraph "Hardware Platform"
        HW["CPU, PCH, Flash, Devices"]
    end
    
    MAIN --> CHIPSET
    UTIL --> CHIPSET
    CHIPSET --> MODULES
    CHIPSET --> TESTCASE
    CHIPSET --> LOGGER
    CHIPSET --> HAL_PCI
    CHIPSET --> HAL_MMIO
    CHIPSET --> HAL_MSR
    CHIPSET --> HAL_MEM
    CHIPSET --> HAL_CPU
    HAL_PCI --> OSHELPER
    HAL_MMIO --> OSHELPER
    HAL_MSR --> OSHELPER
    HAL_MEM --> OSHELPER
    HAL_CPU --> OSHELPER
    OSHELPER --> HELPERS
    HELPERS --> DRIVERS
    DRIVERS --> HW
```

Sources: [chipsec_main.py:116-132](), [chipsec_util.py:121-131](), [chipsec/chipset.py:61-101](), [chipsec/module_common.py:32-70](), [chipsec/testcase.py:59-91]()

### Core Framework Components

The framework is built around several key components that work together to provide platform security assessment capabilities:

**Chipset Class**: The central abstraction layer represented by the `Chipset` class in [chipsec/chipset.py:61-258]() serves as the primary interface between user applications and platform hardware. It handles platform detection, configuration loading, and provides access to all Hardware Abstraction Layer (HAL) components.

**Module System**: Security tests are implemented as modules inheriting from `BaseModule` [chipsec/module_common.py:32-70](). The framework automatically discovers, loads, and executes these modules based on platform compatibility and user selection.

**HAL Components**: Hardware access is abstracted through specialized HAL classes including `Pci`, `MMIO`, `Msr`, `Memory`, `CPU`, and others [chipsec/chipset.py:77-101](), each providing standardized interfaces to specific hardware subsystems.

**OS Helper Layer**: Cross-platform compatibility is achieved through the OS Helper system [chipsec/chipset.py:165-203](), which provides platform-specific implementations for hardware access on Linux, Windows, EFI, and DAL environments.

## Application Entry Points

CHIPSEC provides two primary interfaces for different use cases:

### Security Assessment Interface (`chipsec_main.py`)

```mermaid
graph LR
    subgraph "ChipsecMain Execution Flow"
        PARSE["parse_args()<br/>Command line parsing"]
        INIT["ChipsecMain.__init__()<br/>Framework initialization"]
        LOAD["load_my_modules()<br/>Module discovery"]
        RUN["run_loaded_modules()<br/>Module execution"]
        RESULTS["ReturnCodeResults<br/>LegacyResults"]
    end
    
    PARSE --> INIT
    INIT --> LOAD  
    LOAD --> RUN
    RUN --> RESULTS
```

The `ChipsecMain` class [chipsec_main.py:116-454]() orchestrates comprehensive security assessments by:
- Loading security modules from `chipsec/modules/` directories
- Executing modules based on platform compatibility and user filters
- Collecting and reporting results in multiple formats (JSON, XML, CSV, Markdown)
- Managing test execution flow and exception handling

### Hardware Utilities Interface (`chipsec_util.py`)

```mermaid
graph LR
    subgraph "ChipsecUtil Command Flow"
        IMPORT["import_cmds()<br/>Command discovery"]
        PARSE["parse_args()<br/>Argument parsing"]
        EXEC["Command.run()<br/>Utility execution"]
        RESULTS["Command results"]
    end
    
    IMPORT --> PARSE
    PARSE --> EXEC
    EXEC --> RESULTS
```

The `ChipsecUtil` class [chipsec_util.py:121-198]() provides direct access to hardware interfaces through:
- Dynamic command loading from `chipsec/utilcmd/` directory
- Individual hardware access operations (memory read/write, register access, etc.)
- Lower-level debugging and forensic capabilities
- Standalone operation without full security assessment overhead

Sources: [chipsec_main.py:59-114](), [chipsec_util.py:80-119](), [chipsec_util.py:56-77]()

## Platform Detection and Initialization

CHIPSEC automatically detects the target platform and loads appropriate configurations:

### Platform Detection Flow

```mermaid
graph TD
    subgraph "Platform Detection Process"
        START["Chipset.init()"]
        HELPER["load_helper()<br/>OS-specific driver"]
        CPUID["get_cpuid()<br/>Processor identification"]
        ENUM["init_cfg_bus()<br/>PCI device enumeration"]
        DETECT["Cfg.platform_detection()<br/>Platform/PCH matching"]
        CONFIG["Cfg.load_platform_config()<br/>XML configuration loading"]
        READY["Framework ready"]
    end
    
    START --> HELPER
    HELPER --> CPUID
    CPUID --> ENUM
    ENUM --> DETECT
    DETECT --> CONFIG
    CONFIG --> READY
```

The initialization process [chipsec/chipset.py:117-164]() involves:
1. **Driver Loading**: Loading appropriate OS helper and kernel driver based on the target platform
2. **Hardware Detection**: Using CPUID and PCI enumeration to identify processor and chipset
3. **Configuration Loading**: Loading platform-specific XML configurations that define registers, controls, and memory maps
4. **HAL Initialization**: Setting up Hardware Abstraction Layer components for the detected platform

Sources: [chipsec/chipset.py:117-164](), [chipsec/chipset.py:225-247]()

## Module Execution Framework

Security assessment modules follow a standardized execution pattern:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `BaseModule` | Base class for all security modules | `is_supported()`, `run()` |
| `Module` | Module loader and executor | `do_import()`, `run()`, `get_tags()` |
| `TestCase` | Individual test execution context | `start_module()`, `end_module()` |
| `ReturnCode` | Result status and error handling | `setStatusBit()`, `getReturnCode()` |

The framework supports module categorization through tags defined in [chipsec/module_common.py:72-96]():
- `BIOS`: System firmware modules
- `SMM`: System Management Mode modules  
- `SECUREBOOT`: Secure Boot validation modules
- `HWCONFIG`: Hardware configuration modules
- `CPU`: CPU-specific modules
- Architecture-specific tags (`IA`, `AMD`)

Sources: [chipsec/module_common.py:32-97](), [chipsec/module.py:40-159](), [chipsec/testcase.py:59-134](), [chipsec/library/returncode.py:36-109]()

---

