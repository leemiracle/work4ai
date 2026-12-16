# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/chipset.py](chipsec/chipset.py)
- [chipsec/helper/basehelper.py](chipsec/helper/basehelper.py)
- [chipsec/helper/dal/dalhelper.py](chipsec/helper/dal/dalhelper.py)
- [chipsec/helper/efi/efihelper.py](chipsec/helper/efi/efihelper.py)
- [chipsec/helper/linux/linuxhelper.py](chipsec/helper/linux/linuxhelper.py)
- [chipsec/helper/linuxnative/linuxnativehelper.py](chipsec/helper/linuxnative/linuxnativehelper.py)
- [chipsec/helper/oshelper.py](chipsec/helper/oshelper.py)
- [chipsec/helper/windows/windowshelper.py](chipsec/helper/windows/windowshelper.py)
- [chipsec/library/logger.py](chipsec/library/logger.py)
- [chipsec/library/returncode.py](chipsec/library/returncode.py)
- [chipsec/module.py](chipsec/module.py)
- [chipsec/module_common.py](chipsec/module_common.py)
- [chipsec/testcase.py](chipsec/testcase.py)
- [chipsec/utilcmd/uefi_cmd.py](chipsec/utilcmd/uefi_cmd.py)
- [chipsec_main.py](chipsec_main.py)
- [chipsec_util.py](chipsec_util.py)
- [tests/modules/test_tgl_modules.py](tests/modules/test_tgl_modules.py)
- [tests/software/mock_helper.py](tests/software/mock_helper.py)

</details>



This document provides a high-level architectural overview of CHIPSEC's layered design, covering the framework from user interfaces down to hardware access. It explains the major architectural components and how they interact to provide platform security assessment capabilities.

For detailed information about specific components, see [Core Framework](#2.1), [Hardware Abstraction Layer](#2.2), [OS Helper Layer](#2.3), and [Kernel Drivers](#2.4).

## Overall System Architecture

CHIPSEC employs a layered architecture that abstracts hardware access through multiple levels of indirection, enabling cross-platform security assessment while maintaining a consistent interface for security modules.

### CHIPSEC Layered Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        chipsec_main["chipsec_main.py<br/>ChipsecMain"]
        chipsec_util["chipsec_util.py<br/>ChipsecUtil"]
    end
    
    subgraph "Core Framework Layer"
        chipset_class["chipsec/chipset.py<br/>Chipset"]
        base_module["chipsec/module_common.py<br/>BaseModule"]
        logger_class["chipsec/library/logger.py<br/>Logger"]
        testcase_class["chipsec/testcase.py<br/>TestCase"]
    end
    
    subgraph "Hardware Abstraction Layer"
        hal_pci["chipsec/hal/pci.py<br/>Pci"]
        hal_mmio["chipsec/hal/mmio.py<br/>MMIO"]
        hal_msr["chipsec/hal/msr.py<br/>Msr"]
        hal_physmem["chipsec/hal/physmem.py<br/>Memory"]
        hal_uefi["chipsec/hal/uefi.py<br/>UEFI"]
        hal_spi["chipsec/hal/spi.py<br/>SPI"]
    end
    
    subgraph "OS Helper Layer"
        oshelper["chipsec/helper/oshelper.py<br/>OsHelper"]
        linuxhelper["chipsec/helper/linux/linuxhelper.py<br/>LinuxHelper"]
        windowshelper["chipsec/helper/windows/windowshelper.py<br/>WindowsHelper"]
        efihelper["chipsec/helper/efi/efihelper.py<br/>EfiHelper"]
        dalhelper["chipsec/helper/dal/dalhelper.py<br/>DALHelper"]
    end
    
    subgraph "Kernel Driver Layer"
        linux_driver["drivers/linux/chipsec.c<br/>Linux Kernel Module"]
        windows_driver["drivers/windows/<br/>Windows Driver"]
    end
    
    subgraph "Hardware Layer"
        hw_platform["CPU, PCH, SPI Flash<br/>Memory, PCI Devices"]
    end
    
    chipsec_main --> chipset_class
    chipsec_util --> chipset_class
    chipset_class --> base_module
    chipset_class --> logger_class
    base_module --> hal_pci
    base_module --> hal_mmio
    base_module --> hal_msr
    base_module --> hal_physmem
    base_module --> hal_uefi
    base_module --> hal_spi
    
    hal_pci --> oshelper
    hal_mmio --> oshelper
    hal_msr --> oshelper
    hal_physmem --> oshelper
    hal_uefi --> oshelper
    hal_spi --> oshelper
    
    oshelper --> linuxhelper
    oshelper --> windowshelper
    oshelper --> efihelper
    oshelper --> dalhelper
    
    linuxhelper --> linux_driver
    windowshelper --> windows_driver
    efihelper --> hw_platform
    dalhelper --> hw_platform
    
    linux_driver --> hw_platform
    windows_driver --> hw_platform
```

Sources: [chipsec_main.py:116-468](), [chipsec_util.py:121-198](), [chipsec/chipset.py:61-257](), [chipsec/helper/oshelper.py:42-139]()

## Core Framework Components

The core framework provides the central abstraction layer that coordinates between user interfaces and hardware access mechanisms.

### Core Framework Class Relationships

```mermaid
graph LR
    subgraph "Entry Points"
        ChipsecMain["ChipsecMain<br/>chipsec_main.py:116"]
        ChipsecUtil["ChipsecUtil<br/>chipsec_util.py:121"]
    end
    
    subgraph "Core Abstraction"
        Chipset["Chipset<br/>chipset.py:61"]
        cs_function["cs()<br/>chipset.py:252"]
    end
    
    subgraph "Module System"
        BaseModule["BaseModule<br/>module_common.py:32"]
        Module["Module<br/>module.py:40"]
        TestCase["TestCase<br/>testcase.py:59"]
    end
    
    subgraph "Configuration"
        Cfg["Cfg<br/>config.py"]
        Register["Register<br/>library/register.py"]
        Control["Control<br/>library/control.py"]
        Device["Device<br/>library/device.py"]
    end
    
    subgraph "HAL Objects"
        hal_pci["self.pci<br/>hal.pci.Pci"]
        hal_mem["self.mem<br/>hal.physmem.Memory"]
        hal_msr["self.msr<br/>hal.msr.Msr"]
        hal_io["self.io<br/>hal.io.PortIO"]
        hal_mmio["self.mmio<br/>hal.mmio.MMIO"]
    end
    
    ChipsecMain --> cs_function
    ChipsecUtil --> cs_function
    cs_function --> Chipset
    
    Chipset --> Cfg
    Chipset --> Register
    Chipset --> Control
    Chipset --> Device
    
    Chipset --> hal_pci
    Chipset --> hal_mem
    Chipset --> hal_msr
    Chipset --> hal_io
    Chipset --> hal_mmio
    
    Module --> BaseModule
    BaseModule --> TestCase
    BaseModule --> Chipset
```

Sources: [chipsec/chipset.py:77-100](), [chipsec/module_common.py:32-70](), [chipsec/module.py:40-158]()

## Hardware Abstraction Layer Architecture

The HAL provides hardware-agnostic interfaces for accessing platform components, with each HAL component handling a specific type of hardware resource.

### HAL Component Initialization

```mermaid
graph TD
    subgraph "Chipset.set_hal_objects()"
        chipset_init["Chipset.__init__()<br/>chipset.py:63"]
    end
    
    subgraph "Basic Primitive HAL Components"
        pci_hal["self.pci = pci.Pci(self)<br/>chipset.py:82"]
        mem_hal["self.mem = physmem.Memory(self)<br/>chipset.py:83"]
        msr_hal["self.msr = msr.Msr(self)<br/>chipset.py:84"]
        io_hal["self.io = io.PortIO(self)<br/>chipset.py:86"]
        mmio_hal["self.mmio = mmio.MMIO(self)<br/>chipset.py:89"]
        cpu_hal["self.cpu = cpu.CPU(self)<br/>chipset.py:87"]
        msgbus_hal["self.msgbus = msgbus.MsgBus(self)<br/>chipset.py:88"]
        iobar_hal["self.iobar = iobar.IOBAR(self)<br/>chipset.py:90"]
    end
    
    subgraph "Platform-Specific HAL"
        igd_hal["self.igd = igd.IGD(self)<br/>chipset.py:91"]
        psp_hal["self.psp = psp.PSP(self)<br/>chipset.py:93"]
    end
    
    subgraph "Advanced HAL Components"
        spi_note["SPI HAL instantiated<br/>in modules/utilcmd<br/>chipset.py:98-99"]
        uefi_note["UEFI HAL instantiated<br/>in modules/utilcmd<br/>chipset.py:98-99"]
    end
    
    chipset_init --> pci_hal
    chipset_init --> mem_hal
    chipset_init --> msr_hal
    chipset_init --> io_hal
    chipset_init --> mmio_hal
    chipset_init --> cpu_hal
    chipset_init --> msgbus_hal
    chipset_init --> iobar_hal
    chipset_init --> igd_hal
    chipset_init --> psp_hal
```

Sources: [chipsec/chipset.py:77-100](), [chipsec/hal/pci.py](), [chipsec/hal/physmem.py](), [chipsec/hal/msr.py]()

## OS Helper Layer Architecture

The OS Helper layer provides cross-platform hardware access by abstracting operating system-specific mechanisms for privileged hardware operations.

### OS Helper Selection and Initialization

```mermaid
graph TD
    subgraph "Helper Selection Logic"
        oshelper_init["OsHelper.__init__()<br/>oshelper.py:43"]
        get_default["get_default_helper()<br/>oshelper.py:89"]
    end
    
    subgraph "Platform Detection"
        is_linux["is_linux()<br/>oshelper.py:109"]
        is_windows["is_windows()<br/>oshelper.py:112"]
        is_efi["is_efi()<br/>oshelper.py:106"]
        is_dal["is_dal()<br/>oshelper.py:103"]
    end
    
    subgraph "Helper Implementations"
        LinuxHelper["LinuxHelper<br/>linux/linuxhelper.py:80"]
        WindowsHelper["WindowsHelper<br/>windows/windowshelper.py:241"]
        EfiHelper["EfiHelper<br/>efi/efihelper.py:51"]
        DALHelper["DALHelper<br/>dal/dalhelper.py:44"]
        NoneHelper["NoneHelper<br/>nonehelper.py"]
    end
    
    subgraph "Base Helper Interface"
        BaseHelper["Helper (ABC)<br/>basehelper.py:30"]
        create_method["create() -> bool"]
        start_method["start() -> bool"]
        stop_method["stop() -> bool"]
        delete_method["delete() -> bool"]
    end
    
    oshelper_init --> get_default
    get_default --> is_linux
    get_default --> is_windows
    get_default --> is_efi
    get_default --> is_dal
    
    is_linux --> LinuxHelper
    is_windows --> WindowsHelper
    is_efi --> EfiHelper
    is_dal --> DALHelper
    
    LinuxHelper --> BaseHelper
    WindowsHelper --> BaseHelper
    EfiHelper --> BaseHelper
    DALHelper --> BaseHelper
    NoneHelper --> BaseHelper
    
    BaseHelper --> create_method
    BaseHelper --> start_method
    BaseHelper --> stop_method
    BaseHelper --> delete_method
```

Sources: [chipsec/helper/oshelper.py:89-101](), [chipsec/helper/basehelper.py:30-62](), [chipsec/helper/linux/linuxhelper.py:80-98]()

## Driver Interface and Hardware Access

The bottom layer handles the actual hardware access through kernel-mode drivers or direct hardware interfaces, depending on the platform and capabilities.

### Hardware Access Methods by Platform

```mermaid
graph TB
    subgraph "Hardware Access Interfaces"
        read_pci["read_pci_reg()<br/>basehelper.py:74"]
        read_mmio["read_mmio_reg()<br/>basehelper.py:85"]
        read_msr["read_msr()<br/>basehelper.py:145"]
        read_phys_mem["read_phys_mem()<br/>basehelper.py:96"]
        read_io_port["read_io_port()<br/>basehelper.py:123"]
    end
    
    subgraph "Linux Implementation"
        linux_ioctl["ioctl()<br/>linuxhelper.py:225"]
        linux_device["DEVICE_NAME = '/dev/chipsec'<br/>linuxhelper.py:82"]
        linux_ko["chipsec.ko<br/>drivers/linux/"]
    end
    
    subgraph "Windows Implementation"
        windows_deviceio["DeviceIoControl<br/>windowshelper.py:499"]
        windows_device["DEVICE_FILE = '\\\\.\\chipsec_hlpr'<br/>windowshelper.py:70"]
        windows_sys["chipsec_hlpr.sys<br/>drivers/windows/"]
    end
    
    subgraph "EFI Implementation"
        efi_direct["edk2.readmem()<br/>efihelper.py:112"]
        efi_identity["Identity mapping<br/>efihelper.py:131"]
    end
    
    subgraph "Native Linux Implementation"
        native_devmem["/dev/mem access<br/>linuxnativehelper.py:102"]
        native_devport["/dev/port access<br/>linuxnativehelper.py:120"]
        native_devmsr["/dev/cpu/N/msr access<br/>linuxnativehelper.py:138"]
    end
    
    read_pci --> linux_ioctl
    read_mmio --> linux_ioctl
    read_msr --> linux_ioctl
    read_phys_mem --> linux_ioctl
    read_io_port --> linux_ioctl
    
    linux_ioctl --> linux_device
    linux_device --> linux_ko
    
    read_pci --> windows_deviceio
    read_mmio --> windows_deviceio
    read_msr --> windows_deviceio
    read_phys_mem --> windows_deviceio
    read_io_port --> windows_deviceio
    
    windows_deviceio --> windows_device
    windows_device --> windows_sys
    
    read_phys_mem --> efi_direct
    read_pci --> efi_direct
    efi_direct --> efi_identity
    
    read_phys_mem --> native_devmem
    read_io_port --> native_devport
    read_msr --> native_devmsr
```

Sources: [chipsec/helper/linux/linuxhelper.py:82-226](), [chipsec/helper/windows/windowshelper.py:70-499](), [chipsec/helper/efi/efihelper.py:110-138](), [chipsec/helper/linuxnative/linuxnativehelper.py:102-164]()

## Module Execution Flow

The framework coordinates module execution through a standardized workflow that handles module loading, platform detection, and result collection.

### Module Execution Pipeline

```mermaid
graph LR
    subgraph "Module Discovery"
        load_modules["load_my_modules()<br/>chipsec_main.py:230"]
        common_path["common modules<br/>chipsec_main.py:235"]
        platform_path["platform modules<br/>chipsec_main.py:242"]
    end
    
    subgraph "Module Instantiation"
        module_class["Module(name)<br/>module.py:41"]
        do_import["do_import()<br/>module.py:64"]
        get_module_object["get_module_object()<br/>module.py:116"]
    end
    
    subgraph "Platform Validation"
        is_supported["is_supported()<br/>module_common.py:43"]
        verify_tags["verify_module_tags()<br/>chipsec_main.py:153"]
    end
    
    subgraph "Module Execution"
        run_module["run_module()<br/>chipsec_main.py:269"]
        base_run["BaseModule.run()<br/>module_common.py:65"]
        test_case["TestCase<br/>testcase.py:59"]
    end
    
    subgraph "Result Collection"
        results_class["ReturnCodeResults<br/>testcase.py:312"]
        legacy_results["LegacyResults<br/>testcase.py:234"]
        get_return_code["get_return_code()<br/>testcase.py:361"]
    end
    
    load_modules --> module_class
    module_class --> do_import
    do_import --> get_module_object
    get_module_object --> is_supported
    is_supported --> verify_tags
    verify_tags --> run_module
    run_module --> base_run
    base_run --> test_case
    test_case --> results_class
    test_case --> legacy_results
    results_class --> get_return_code
    legacy_results --> get_return_code
```

Sources: [chipsec_main.py:230-293](), [chipsec/module.py:64-114](), [chipsec/module_common.py:43-69](), [chipsec/testcase.py:312-368]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/chipset.py](chipsec/chipset.py)
- [chipsec/library/logger.py](chipsec/library/logger.py)
- [chipsec/library/returncode.py](chipsec/library/returncode.py)
- [chipsec/module.py](chipsec/module.py)
- [chipsec/module_common.py](chipsec/module_common.py)
- [chipsec/testcase.py](chipsec/testcase.py)
- [chipsec_main.py](chipsec_main.py)
- [chipsec_util.py](chipsec_util.py)
- [tests/modules/test_tgl_modules.py](tests/modules/test_tgl_modules.py)

</details>



## Purpose and Scope

The Core Framework provides the central orchestration layer for CHIPSEC's platform security assessment capabilities. It includes platform abstraction, module management, result handling, and the main entry points for both security assessment and utility operations.

For hardware-specific functionality, see [Hardware Abstraction Layer](#2.2). For OS-specific operations, see [OS Helper Layer](#2.3). For individual security checks, see [Security Assessment Modules](#3).

## Core Framework Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN[chipsec_main.py<br/>"ChipsecMain"]
        UTIL[chipsec_util.py<br/>"ChipsecUtil"]
    end
    
    subgraph "Core Framework Components"
        CHIPSET[chipset.py<br/>"Chipset"]
        MODULE_SYS[module.py<br/>"Module"]
        BASE_MODULE[module_common.py<br/>"BaseModule"]
        TESTCASE[testcase.py<br/>"TestCase/ChipsecResults"]
        LOGGER[logger.py<br/>"Logger"]
        RETURNCODE[returncode.py<br/>"ReturnCode"]
    end
    
    subgraph "Configuration & HAL"
        CFG["Cfg<br/>Platform Configuration"]
        HAL_OBJS["HAL Objects<br/>pci, mem, msr, etc."]
    end
    
    MAIN --> CHIPSET
    UTIL --> CHIPSET
    
    CHIPSET --> CFG
    CHIPSET --> HAL_OBJS
    CHIPSET --> LOGGER
    
    MODULE_SYS --> BASE_MODULE
    MODULE_SYS --> RETURNCODE
    
    MAIN --> MODULE_SYS
    MAIN --> TESTCASE
    MAIN --> LOGGER
    
    BASE_MODULE --> CHIPSET
    BASE_MODULE --> LOGGER
    BASE_MODULE --> RETURNCODE
```

**Sources:** [chipsec_main.py:116-468](), [chipsec_util.py:121-216](), [chipsec/chipset.py:45-258](), [chipsec/module.py:40-159](), [chipsec/module_common.py:32-97]()

## Chipset Class - Platform Abstraction

The `Chipset` class serves as the central platform abstraction layer, providing unified access to hardware functionality across different processor architectures and chipsets.

### Chipset Initialization and Configuration

```mermaid
graph LR
    subgraph "Chipset Initialization Flow"
        INIT["init()"]
        PLATFORM_DETECT["Platform Detection<br/>CPUID, PCI Enumeration"]
        CONFIG_LOAD["Configuration Loading<br/>XML Platform Configs"]
        HAL_INIT["HAL Object Initialization<br/>set_hal_objects()"]
        HELPER_START["OS Helper Startup<br/>start_helper()"]
    end
    
    INIT --> PLATFORM_DETECT
    PLATFORM_DETECT --> CONFIG_LOAD
    CONFIG_LOAD --> HAL_INIT
    HAL_INIT --> HELPER_START
```

The `Chipset` class provides several key abstractions:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Platform Detection | Identify CPU and PCH | `get_cpuid()`, `init_cfg_bus()` |
| Configuration Management | Load platform configs | `Cfg.load_platform_config()` |
| HAL Initialization | Set up hardware abstraction | `set_hal_objects()` |
| Helper Management | Manage OS drivers | `load_helper()`, `start_helper()` |

The chipset initialization process occurs in `init()` method:

```python
def init(self, platform_code, req_pch_code, helper_name=None, start_helper=True, load_config=True, ignore_platform=False):
```

**Sources:** [chipsec/chipset.py:117-164](), [chipsec/chipset.py:77-101](), [chipsec/chipset.py:225-247]()

### HAL Object Management

The `Chipset` class instantiates and manages all Hardware Abstraction Layer (HAL) objects:

```mermaid
graph TD
    subgraph "HAL Objects in Chipset"
        CHIPSET_CLASS["Chipset Class"]
        
        PCI["self.pci<br/>pci.Pci"]
        MEM["self.mem<br/>physmem.Memory"]
        MSR["self.msr<br/>msr.Msr"]
        IO["self.io<br/>io.PortIO"]
        CPU["self.cpu<br/>cpu.CPU"]
        MMIO["self.mmio<br/>mmio.MMIO"]
        IOBAR["self.iobar<br/>iobar.IOBAR"]
        MSGBUS["self.msgbus<br/>msgbus.MsgBus"]
        UCODE["self.ucode<br/>ucode.Ucode"]
        IGD["self.igd<br/>igd.IGD"]
        PSP["self.psp<br/>psp.PSP"]
    end
    
    CHIPSET_CLASS --> PCI
    CHIPSET_CLASS --> MEM
    CHIPSET_CLASS --> MSR
    CHIPSET_CLASS --> IO
    CHIPSET_CLASS --> CPU
    CHIPSET_CLASS --> MMIO
    CHIPSET_CLASS --> IOBAR
    CHIPSET_CLASS --> MSGBUS
    CHIPSET_CLASS --> UCODE
    CHIPSET_CLASS --> IGD
    CHIPSET_CLASS --> PSP
```

**Sources:** [chipsec/chipset.py:77-101]()

### Architecture Support

The `Chipset` class provides methods for detecting and working with different processor architectures:

```python
def is_intel(self) -> bool
def is_amd(self) -> bool
def is_core(self) -> bool
def is_server(self) -> bool
def is_atom(self) -> bool
```

**Sources:** [chipsec/chipset.py:204-224]()

## Module System

The module system provides the framework for loading, executing, and managing security assessment modules.

### Module Class Hierarchy

```mermaid
graph TB
    subgraph "Module System Classes"
        MODULE["Module Class<br/>module.py"]
        BASE_MODULE["BaseModule Class<br/>module_common.py"]
        ACTUAL_MODULES["Actual Security Modules<br/>e.g. bios_wp, smm_lock"]
        
        MODULE_RESULT["ModuleResult Enum<br/>returncode.py"]
        RETURN_CODE["ReturnCode Class<br/>returncode.py"]
    end
    
    MODULE --> BASE_MODULE
    BASE_MODULE --> ACTUAL_MODULES
    BASE_MODULE --> RETURN_CODE
    RETURN_CODE --> MODULE_RESULT
```

### Module Loading and Execution

The `Module` class handles dynamic importing and execution of security modules:

| Method | Purpose | Key Functionality |
|--------|---------|-------------------|
| `do_import()` | Import module dynamically | Uses `importlib.import_module()` |
| `get_module_object()` | Instantiate module class | Finds `BaseModule` subclass |
| `run()` | Execute module | Calls `mod_obj.run()` with arguments |
| `get_tags()` | Get module metadata | Returns module and metadata tags |

**Sources:** [chipsec/module.py:64-159]()

### BaseModule Class

All security assessment modules inherit from `BaseModule`:

```python
class BaseModule:
    def __init__(self):
        self.cs = chipsec.chipset.cs()
        self.logger = logger()
        self.result = ReturnCode(self.cs)
        self.res = ModuleResult.PASSED
```

Key methods that modules must implement:

- `is_supported()` - Check if module applies to current platform
- `run(module_argv)` - Execute the security check

**Sources:** [chipsec/module_common.py:32-70]()

### Module Tags and Metadata

Modules are categorized using tags defined in `MODULE_TAG_METAS`:

| Tag | Description |
|-----|-------------|
| `BIOS` | System Firmware (BIOS/UEFI) Modules |
| `SMM` | System Management Mode (SMM) Modules |
| `SECUREBOOT` | Secure Boot Modules |
| `HWCONFIG` | Hardware Configuration Modules |
| `CPU` | CPU Modules |
| `ARCHIVED` | Archived Modules |

**Sources:** [chipsec/module_common.py:72-97]()

## Entry Points

CHIPSEC provides two main entry points for different use cases:

### ChipsecMain - Security Assessment

The `ChipsecMain` class provides the primary interface for running security assessments:

```mermaid
graph TD
    subgraph "ChipsecMain Flow"
        PARSE_ARGS["parse_args()<br/>Command Line Parsing"]
        INIT_CHIPSET["Chipset Initialization<br/>cs.init()"]
        LOAD_MODULES["Module Loading<br/>load_my_modules()"]
        RUN_MODULES["Module Execution<br/>run_loaded_modules()"]
        RESULTS["Results Processing<br/>TestCase/ChipsecResults"]
    end
    
    PARSE_ARGS --> INIT_CHIPSET
    INIT_CHIPSET --> LOAD_MODULES
    LOAD_MODULES --> RUN_MODULES
    RUN_MODULES --> RESULTS
```

Key methods in `ChipsecMain`:

- `load_my_modules()` - Load common and platform-specific modules
- `run_loaded_modules()` - Execute all loaded modules
- `run_module()` - Execute individual module with error handling

**Sources:** [chipsec_main.py:116-468]()

### ChipsecUtil - Hardware Utilities

The `ChipsecUtil` class provides direct hardware access utilities:

```python
class ChipsecUtil:
    def __init__(self, switches, argv):
        self.commands = switches['commands']
        self._cs = cs()
```

The utility system dynamically loads command modules from `chipsec.utilcmd`:

**Sources:** [chipsec_util.py:121-216](), [chipsec_util.py:56-77]()

## Result and Logging Management

### TestCase and Results System

The framework provides comprehensive result tracking through the `TestCase` and `ChipsecResults` classes:

```mermaid
graph LR
    subgraph "Results Management"
        TESTCASE["TestCase<br/>Individual Test"]
        LEGACY_RESULTS["LegacyResults<br/>Legacy Format"]
        RETURNCODE_RESULTS["ReturnCodeResults<br/>New Format"]
        CHIPSEC_RESULTS["ChipsecResults<br/>Base Class"]
    end
    
    TESTCASE --> CHIPSEC_RESULTS
    CHIPSEC_RESULTS --> LEGACY_RESULTS
    CHIPSEC_RESULTS --> RETURNCODE_RESULTS
```

### Result Output Formats

The framework supports multiple output formats:

| Format | Class Method | Purpose |
|--------|--------------|---------|
| JSON | `json_full()` | Machine-readable results |
| XML | `xml_full()` | JUnit-compatible format |
| Markdown | `markdown_full()` | Documentation format |
| CSV | `log_csv()` | Spreadsheet format |

**Sources:** [chipsec/testcase.py:159-232]()

### Logging Infrastructure

The `Logger` class provides comprehensive logging capabilities:

```python
class Logger:
    def __init__(self):
        self.chipsecLogger = logging.getLogger(LOGGER_NAME)
        self.logstream = logging.StreamHandler(sys.stdout)
```

Logging levels include:

- `DEBUG`, `VERBOSE`, `HAL`, `HELPER` - Development/debugging
- `INFO`, `GOOD`, `BAD`, `IMPORTANT` - Status information
- `WARNING`, `ERROR`, `CRITICAL` - Problem reporting

**Sources:** [chipsec/library/logger.py:153-406]()

### Return Code System

The framework supports both legacy and new return code systems:

```python
class ReturnCode:
    class status(Enum):
        SUCCESS = [0x0000000000000000, 'Test module completed successfully']
        LOCKS = [bit(31), 'Locks are not set']
        MITIGATION = [bit(30), 'Does not support mitigation']
        # ... additional status codes
```

**Sources:** [chipsec/library/returncode.py:36-178]()

## Integration Points

The Core Framework integrates with other CHIPSEC subsystems:

```mermaid
graph TB
    subgraph "Core Framework Integration"
        CORE["Core Framework"]
        
        HAL["Hardware Abstraction Layer<br/>hal/ modules"]
        OS_HELPER["OS Helper Layer<br/>helper/ modules"]
        SECURITY_MODULES["Security Modules<br/>modules/ directory"]
        KERNEL_DRIVERS["Kernel Drivers<br/>chipsec_km"]
        CONFIG_SYSTEM["Configuration System<br/>XML configs"]
    end
    
    CORE --> HAL
    CORE --> OS_HELPER
    CORE --> SECURITY_MODULES
    CORE --> CONFIG_SYSTEM
    
    HAL --> OS_HELPER
    OS_HELPER --> KERNEL_DRIVERS
```

The `Chipset` class serves as the primary integration point, providing:

- Platform detection and configuration loading
- HAL object initialization and management
- OS helper lifecycle management
- Module execution environment

**Sources:** [chipsec/chipset.py:61-258](), [chipsec_main.py:408-450]()

---

# Page: Hardware Abstraction Layer

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/cfg/8086/common.xml](chipsec/cfg/8086/common.xml)
- [chipsec/cfg/8086/txt.xml](chipsec/cfg/8086/txt.xml)
- [chipsec/hal/acpi.py](chipsec/hal/acpi.py)
- [chipsec/hal/acpi_tables.py](chipsec/hal/acpi_tables.py)
- [chipsec/hal/cmos.py](chipsec/hal/cmos.py)
- [chipsec/hal/cpu.py](chipsec/hal/cpu.py)
- [chipsec/hal/cpuid.py](chipsec/hal/cpuid.py)
- [chipsec/hal/ec.py](chipsec/hal/ec.py)
- [chipsec/hal/igd.py](chipsec/hal/igd.py)
- [chipsec/hal/interrupts.py](chipsec/hal/interrupts.py)
- [chipsec/hal/io.py](chipsec/hal/io.py)
- [chipsec/hal/iobar.py](chipsec/hal/iobar.py)
- [chipsec/hal/iommu.py](chipsec/hal/iommu.py)
- [chipsec/hal/mmio.py](chipsec/hal/mmio.py)
- [chipsec/hal/msr.py](chipsec/hal/msr.py)
- [chipsec/hal/pci.py](chipsec/hal/pci.py)
- [chipsec/hal/smbus.py](chipsec/hal/smbus.py)
- [chipsec/hal/spi.py](chipsec/hal/spi.py)
- [chipsec/hal/spi_descriptor.py](chipsec/hal/spi_descriptor.py)
- [chipsec/hal/spi_uefi.py](chipsec/hal/spi_uefi.py)
- [chipsec/hal/uefi.py](chipsec/hal/uefi.py)
- [chipsec/hal/uefi_common.py](chipsec/hal/uefi_common.py)
- [chipsec/hal/uefi_fv.py](chipsec/hal/uefi_fv.py)
- [chipsec/hal/uefi_platform.py](chipsec/hal/uefi_platform.py)
- [chipsec/utilcmd/acpi_cmd.py](chipsec/utilcmd/acpi_cmd.py)
- [chipsec/utilcmd/chipset_cmd.py](chipsec/utilcmd/chipset_cmd.py)
- [chipsec/utilcmd/decode_cmd.py](chipsec/utilcmd/decode_cmd.py)
- [chipsec/utilcmd/deltas_cmd.py](chipsec/utilcmd/deltas_cmd.py)
- [chipsec/utilcmd/desc_cmd.py](chipsec/utilcmd/desc_cmd.py)
- [chipsec/utilcmd/interrupts_cmd.py](chipsec/utilcmd/interrupts_cmd.py)
- [chipsec/utilcmd/iommu_cmd.py](chipsec/utilcmd/iommu_cmd.py)
- [chipsec/utilcmd/mmcfg_cmd.py](chipsec/utilcmd/mmcfg_cmd.py)
- [chipsec/utilcmd/pci_cmd.py](chipsec/utilcmd/pci_cmd.py)
- [chipsec/utilcmd/smbus_cmd.py](chipsec/utilcmd/smbus_cmd.py)
- [chipsec/utilcmd/spd_cmd.py](chipsec/utilcmd/spd_cmd.py)
- [chipsec/utilcmd/vmm_cmd.py](chipsec/utilcmd/vmm_cmd.py)

</details>



## Purpose and Scope

The Hardware Abstraction Layer (HAL) provides a unified interface for accessing platform hardware components in CHIPSEC. The HAL abstracts low-level hardware access mechanisms and presents consistent APIs for security assessment modules to interact with firmware, system tables, hardware registers, and platform-specific features without needing to handle OS-specific or platform-specific implementation details.

For information about the underlying OS-specific hardware access mechanisms, see [OS Helper Layer](#2.3). For details about the security assessment modules that consume HAL services, see [Security Assessment Modules](#3).

## HAL Architecture Overview

```mermaid
graph TB
    subgraph "Security Assessment Modules"
        MODULES["Security Modules<br/>BaseModule implementations"]
    end
    
    subgraph "Hardware Abstraction Layer"
        subgraph "UEFI/SPI HAL"
            UEFI["UEFI class<br/>chipsec.hal.uefi"]
            SPI["SPI class<br/>chipsec.hal.spi"] 
            SPI_UEFI["spi_uefi module<br/>UEFI firmware parsing"]
        end
        
        subgraph "Hardware Interface HAL"
            MMIO["MMIO class<br/>chipsec.hal.mmio"]
            PCI["PCI class<br/>chipsec.hal.pci"]
            IOBAR["IOBAR class<br/>chipsec.hal.iobar"]
            IO["IO class<br/>chipsec.hal.io"]
        end
        
        subgraph "System Component HAL"
            ACPI["ACPI class<br/>chipsec.hal.acpi"]
            INTERRUPTS["Interrupts class<br/>chipsec.hal.interrupts"]
            CPU["CPU class<br/>chipsec.hal.cpu"]
            MSR["MSR class<br/>chipsec.hal.msr"]
        end
        
        HAL_BASE["HALBase<br/>chipsec.hal.hal_base<br/>Common base class"]
    end
    
    subgraph "OS Helper Layer"
        HELPERS["OS-specific helpers<br/>Linux, Windows, EFI, DAL"]
    end
    
    MODULES --> UEFI
    MODULES --> SPI
    MODULES --> MMIO
    MODULES --> PCI
    MODULES --> ACPI
    MODULES --> INTERRUPTS
    MODULES --> CPU
    
    UEFI --> SPI_UEFI
    SPI --> SPI_UEFI
    
    UEFI -.-> HAL_BASE
    SPI -.-> HAL_BASE
    MMIO -.-> HAL_BASE
    PCI -.-> HAL_BASE
    IOBAR -.-> HAL_BASE
    IO -.-> HAL_BASE
    ACPI -.-> HAL_BASE
    INTERRUPTS -.-> HAL_BASE
    CPU -.-> HAL_BASE
    MSR -.-> HAL_BASE
    
    UEFI --> HELPERS
    SPI --> HELPERS
    MMIO --> HELPERS
    PCI --> HELPERS
    ACPI --> HELPERS
    INTERRUPTS --> HELPERS
    CPU --> HELPERS
```

Sources: [chipsec/hal/hal_base.py](), [chipsec/hal/uefi.py:324-333](), [chipsec/hal/spi.py:192-204](), [chipsec/hal/mmio.py:64-70]()

## Core HAL Components

### HALBase Class

All HAL components inherit from the `HALBase` class, which provides common functionality and establishes the connection to the chipset instance and logging infrastructure. The base class standardizes initialization patterns and provides access to the underlying OS helper layer.

```mermaid
graph TD
    HAL_BASE["HALBase"]
    
    HAL_BASE --> UEFI_CLASS["UEFI"]
    HAL_BASE --> SPI_CLASS["SPI"] 
    HAL_BASE --> MMIO_CLASS["MMIO"]
    HAL_BASE --> PCI_CLASS["PCI"]
    HAL_BASE --> ACPI_CLASS["ACPI"]
    HAL_BASE --> INTERRUPTS_CLASS["Interrupts"]
    HAL_BASE --> CPU_CLASS["CPU"]
    HAL_BASE --> MSR_CLASS["MSR"]
    HAL_BASE --> IOBAR_CLASS["IOBAR"]
    HAL_BASE --> IO_CLASS["IO"]
    HAL_BASE --> SMBUS_CLASS["SMBus"]
    HAL_BASE --> IOMMU_CLASS["IOMMU"]
    HAL_BASE --> IGD_CLASS["IGD"]
    
    HAL_BASE --> CS["cs (chipset instance)"]
    HAL_BASE --> LOGGER["logger"]
    HAL_BASE --> HELPER["helper (OS abstraction)"]
```

Sources: [chipsec/hal/hal_base.py](), [chipsec/hal/uefi.py:324-333](), [chipsec/hal/mmio.py:64-70](), [chipsec/hal/spi.py:192-204]()

### Chipset Integration

Each HAL component receives a chipset (`cs`) instance during initialization, providing access to platform configuration, registers, controls, and other HAL components. This design enables HAL components to interact with each other and access shared platform state.

Sources: [chipsec/hal/uefi.py:325-333](), [chipsec/hal/spi.py:194-204](), [chipsec/hal/mmio.py:66-70]()

## UEFI and SPI Hardware Abstraction

### SPI Flash Access

The `SPI` class provides comprehensive access to SPI flash controllers and flash memory operations. It supports reading, writing, and erasing SPI flash regions, along with SPI flash descriptor parsing and protection analysis.

| Function Category | Key Methods | Purpose |
|------------------|-------------|---------|
| Flash Operations | `read_spi()`, `write_spi()`, `erase_spi_block()` | Basic flash memory operations |
| Flash Information | `get_SPI_JEDEC_ID()`, `get_SPI_regions()` | Flash identification and layout |
| Protection Analysis | `get_SPI_Protected_Range()`, `display_SPI_Ranges_Access_Permissions()` | Security configuration assessment |
| BIOS Protection | `disable_BIOS_write_protection()`, `display_BIOS_write_protection()` | Write protection control |

Sources: [chipsec/hal/spi.py:192-960](), [chipsec/hal/spi_descriptor.py:22-356]()

### UEFI Firmware Parsing

The UEFI HAL components provide extensive firmware analysis capabilities, including firmware volume parsing, EFI variable extraction, and S3 boot script analysis.

```mermaid
graph TD
    subgraph "UEFI HAL Architecture"
        UEFI_MAIN["UEFI class<br/>Main UEFI component"]
        
        subgraph "Firmware Parsing"
            SPI_UEFI_MOD["spi_uefi module"]
            UEFI_FV["uefi_fv module<br/>Firmware Volume parsing"]
            UEFI_COMMON["uefi_common module<br/>Common structures"]
        end
        
        subgraph "Platform Support"
            UEFI_PLATFORM["uefi_platform module<br/>Platform-specific parsing"]
        end
        
        subgraph "Parsing Functions"
            BUILD_EFI_TREE["build_efi_tree()"]
            PARSE_EFI_VARS["parse_EFI_variables()"]
            PARSE_S3_SCRIPT["parse_script()"]
        end
    end
    
    UEFI_MAIN --> SPI_UEFI_MOD
    UEFI_MAIN --> UEFI_PLATFORM
    SPI_UEFI_MOD --> UEFI_FV
    SPI_UEFI_MOD --> UEFI_COMMON
    UEFI_PLATFORM --> UEFI_COMMON
    
    SPI_UEFI_MOD --> BUILD_EFI_TREE
    UEFI_MAIN --> PARSE_EFI_VARS
    UEFI_MAIN --> PARSE_S3_SCRIPT
```

Sources: [chipsec/hal/uefi.py:324-950](), [chipsec/hal/spi_uefi.py:28-653](), [chipsec/hal/uefi_fv.py:21-670](), [chipsec/hal/uefi_platform.py:21-1190]()

### EFI Variable Management

The UEFI HAL supports multiple EFI variable store formats and provides comprehensive variable extraction and analysis capabilities:

| Variable Type | Constants | Purpose |
|---------------|-----------|---------|
| Secure Boot Keys | `EFI_VAR_NAME_PK`, `EFI_VAR_NAME_KEK`, `EFI_VAR_NAME_db` | Platform and key exchange keys |
| Secure Boot State | `EFI_VAR_NAME_SecureBoot`, `EFI_VAR_NAME_SetupMode` | Boot security status |
| Authentication | `EFI_VAR_NAME_certdb`, `EFI_VAR_NAME_AuthVarKeyDatabase` | Certificate databases |

Sources: [chipsec/hal/uefi.py:88-136](), [chipsec/hal/uefi_platform.py:46-86](), [chipsec/hal/uefi_common.py:57-77]()

## Hardware Interface Abstraction

### Memory-Mapped I/O (MMIO) Access

The `MMIO` class provides unified access to memory-mapped hardware registers and Base Address Registers (BARs). It supports both direct MMIO access and named BAR access through XML configuration.

```mermaid
graph TD
    subgraph "MMIO Access Methods"
        DIRECT["Direct MMIO Access<br/>read_MMIO_reg()<br/>write_MMIO_reg()"]
        BAR_ACCESS["Named BAR Access<br/>read_MMIO_BAR_reg()<br/>write_MMIO_BAR_reg()"]
        MMCFG["Memory Mapped Config<br/>read_mmcfg_reg()<br/>write_mmcfg_reg()"]
    end
    
    subgraph "BAR Management"
        BAR_BASE["get_MMIO_BAR_base_address()"]
        BAR_ENABLED["is_MMIO_BAR_enabled()"]
        BAR_PROGRAMMED["is_MMIO_BAR_programmed()"]
        LIST_BARS["list_MMIO_BARs()"]
    end
    
    subgraph "Configuration Sources"
        XML_CONFIG["XML Configuration<br/>MMIO_BARS definitions"]
        REGISTER_DEF["Register Definitions<br/>base_field, enable_field"]
        PCI_CONFIG["PCI Configuration<br/>Legacy BAR access"]
    end
    
    BAR_ACCESS --> BAR_BASE
    BAR_BASE --> XML_CONFIG
    BAR_BASE --> REGISTER_DEF
    BAR_BASE --> PCI_CONFIG
    
    MMCFG --> BAR_BASE
```

Sources: [chipsec/hal/mmio.py:64-587](), [chipsec/hal/mmio.py:190-285](), [chipsec/hal/mmio.py:425-481]()

### PCI/PCIe Device Access

The `PCI` class provides comprehensive PCI/PCIe device enumeration and configuration space access, along with expansion ROM analysis and BAR management.

| Functionality | Key Methods | Description |
|---------------|-------------|-------------|
| Configuration Access | `read_byte()`, `read_word()`, `read_dword()` | PCI configuration space I/O |
| Device Enumeration | `enumerate_devices()`, `get_DIDVID()` | Device discovery and identification |
| Expansion ROMs | `enumerate_xroms()`, `find_XROM()` | Option ROM analysis |
| BAR Analysis | `get_device_bars()`, `get_device_mmio_bars()` | Memory and I/O range discovery |

Sources: [chipsec/hal/pci.py:21-670](), [chipsec/hal/pci.py:337-430](), [chipsec/hal/pci.py:490-565]()

### I/O Port and BAR Access

The `IOBAR` and `IO` classes provide access to I/O ports and I/O Base Address Registers:

- **IOBAR**: Named I/O BAR access through XML configuration
- **IO**: Direct I/O port access with byte/word/dword operations

Sources: [chipsec/hal/iobar.py:40-195](), [chipsec/hal/io.py:21-110]()

## System Component Abstraction

### ACPI Table Access

The `ACPI` class provides comprehensive ACPI table discovery, parsing, and analysis capabilities. It supports automatic RSDP location, table enumeration, and specialized table parsers.

```mermaid
graph LR
    subgraph "ACPI Discovery"
        RSDP_SEARCH["RSDP Location<br/>EBDA, BIOS segments, EFI"]
        TABLE_ENUM["Table Enumeration<br/>RSDT/XSDT parsing"]
    end
    
    subgraph "Table Parsing"
        GENERIC["Generic Tables<br/>ACPI_TABLE"]
        SPECIALIZED["Specialized Parsers<br/>DMAR, HEST, BGRT, etc."]
    end
    
    subgraph "Table Access"
        GET_TABLE["get_ACPI_table()"]
        LIST_TABLES["list_ACPI_tables()"]
        DUMP_TABLE["dump_ACPI_table()"]
    end
    
    RSDP_SEARCH --> TABLE_ENUM
    TABLE_ENUM --> GET_TABLE
    GET_TABLE --> GENERIC
    GET_TABLE --> SPECIALIZED
```

Sources: [chipsec/hal/acpi.py:200-556](), [chipsec/hal/acpi_tables.py:38-4000](), [chipsec/hal/acpi.py:260-315]()

### Interrupt Management

The `Interrupts` class provides system interrupt generation and management, focusing on System Management Interrupts (SMI) and Non-Maskable Interrupts (NMI).

| Interrupt Type | Methods | Purpose |
|----------------|---------|---------|
| Software SMI | `send_SW_SMI()`, `send_SW_SMI_timed()` | Trigger SMI with register context |
| APMC SMI | `send_SMI_APMC()` | Legacy APMC port SMI generation |
| ACPI SMI | `send_ACPI_SMI()`, `find_ACPI_SMI_Buffer()` | UEFI SMM Communication Protocol |
| NMI | `send_NMI()` | Non-maskable interrupt via TCO |

Sources: [chipsec/hal/interrupts.py:48-201](), [chipsec/hal/interrupts.py:53-76](), [chipsec/hal/interrupts.py:99-136]()

### CPU and MSR Access

The `CPU` and `MSR` classes provide processor-specific functionality:

- **CPU**: Control register access, CPUID operations, CPU feature detection
- **MSR**: Model Specific Register read/write operations

```mermaid
graph TD
    subgraph "CPU Operations"
        CR_ACCESS["Control Register Access<br/>read_cr(), write_cr()"]
        CPUID_OPS["CPUID Operations<br/>cpuid()"]
        FEATURE_DETECT["Feature Detection<br/>check_vmm(), is_intel()"]
    end
    
    subgraph "MSR Operations" 
        MSR_RW["MSR Read/Write<br/>read_msr(), write_msr()"]
        MSR_BATCH["Batch Operations<br/>read_msr_all(), write_msr_all()"]
    end
    
    subgraph "Platform Features"
        VMM_DETECT["VMM Detection<br/>Xen, Hyper-V, VMware, KVM"]
        PAGING["Page Table Walking<br/>paging module integration"]
    end
    
    CPU_CLASS["CPU Class"] --> CR_ACCESS
    CPU_CLASS --> CPUID_OPS
    CPU_CLASS --> FEATURE_DETECT
    
    MSR_CLASS["MSR Class"] --> MSR_RW
    MSR_CLASS --> MSR_BATCH
    
    FEATURE_DETECT --> VMM_DETECT
    CPU_CLASS --> PAGING
```

Sources: [chipsec/hal/cpu.py:43-298](), [chipsec/hal/msr.py:29-195](), [chipsec/hal/cpu.py:77-144]()

## HAL Integration with OS Helpers

The HAL layer bridges high-level security assessment functionality with low-level hardware access through the OS Helper layer. Each HAL component accesses the helper through the chipset instance.

```mermaid
graph TD
    subgraph "HAL Components"
        HAL_COMP["HAL Component<br/>(UEFI, SPI, MMIO, etc.)"]
    end
    
    subgraph "Access Pattern"
        CS_HELPER["cs.helper<br/>OS Helper instance"]
        HELPER_METHODS["Helper Methods<br/>read_mmio_reg()<br/>write_pci_reg()<br/>read_phys_mem()"]
    end
    
    subgraph "OS Helper Layer"
        LINUX_HELPER["LinuxHelper"]
        WINDOWS_HELPER["WindowsHelper"] 
        EFI_HELPER["EfiHelper"]
        DAL_HELPER["DALHelper"]
    end
    
    HAL_COMP --> CS_HELPER
    CS_HELPER --> HELPER_METHODS
    HELPER_METHODS --> LINUX_HELPER
    HELPER_METHODS --> WINDOWS_HELPER
    HELPER_METHODS --> EFI_HELPER
    HELPER_METHODS --> DAL_HELPER
```

Sources: [chipsec/hal/mmio.py:92-111](), [chipsec/hal/spi.py:244-248](), [chipsec/hal/interrupts.py:63-75](), [chipsec/hal/uefi.py:325-333]()

---

# Page: OS Helper Layer

# OS Helper Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/helper/basehelper.py](chipsec/helper/basehelper.py)
- [chipsec/helper/dal/dalhelper.py](chipsec/helper/dal/dalhelper.py)
- [chipsec/helper/efi/efihelper.py](chipsec/helper/efi/efihelper.py)
- [chipsec/helper/linux/linuxhelper.py](chipsec/helper/linux/linuxhelper.py)
- [chipsec/helper/linuxnative/linuxnativehelper.py](chipsec/helper/linuxnative/linuxnativehelper.py)
- [chipsec/helper/oshelper.py](chipsec/helper/oshelper.py)
- [chipsec/helper/windows/windowshelper.py](chipsec/helper/windows/windowshelper.py)
- [chipsec/utilcmd/uefi_cmd.py](chipsec/utilcmd/uefi_cmd.py)
- [tests/software/mock_helper.py](tests/software/mock_helper.py)

</details>



The OS Helper Layer provides a unified abstraction interface for hardware access across different operating systems and environments. This layer isolates the Hardware Abstraction Layer (HAL) and security modules from platform-specific implementation details, enabling CHIPSEC to run on Linux, Windows, EFI/UEFI environments, and Intel DAL platforms using a consistent API.

For information about the underlying kernel drivers that provide privileged hardware access, see [Kernel Drivers](#2.4). For details about the hardware abstraction interfaces built on top of this layer, see [Hardware Abstraction Layer](#2.2).

## Architecture Overview

The OS Helper Layer implements a factory pattern with platform detection and automatic helper selection. The `OsHelper` class serves as the main entry point, detecting the current environment and instantiating the appropriate platform-specific helper implementation.

### OS Helper Factory System

```mermaid
graph TB
    subgraph "Factory Layer"
        OsHelper["OsHelper<br/>Factory & Detection"]
        helper_func["helper()<br/>Global Instance"]
    end
    
    subgraph "Base Interface"
        Helper["Helper<br/>Abstract Base Class"]
    end
    
    subgraph "Platform Implementations"
        LinuxHelper["LinuxHelper<br/>Linux Kernel Module"]
        WindowsHelper["WindowsHelper<br/>Windows Driver"]
        EfiHelper["EfiHelper<br/>UEFI Runtime"]
        DALHelper["DALHelper<br/>Intel DFx Layer"]
        LinuxNativeHelper["LinuxNativeHelper<br/>Native /dev Access"]
        NoneHelper["NoneHelper<br/>Fallback"]
    end
    
    subgraph "Platform Detection"
        is_linux["is_linux()"]
        is_windows["is_windows()"]
        is_efi["is_efi()"]
        is_dal["is_dal()"]
    end
    
    helper_func --> OsHelper
    OsHelper --> is_linux
    OsHelper --> is_windows
    OsHelper --> is_efi
    OsHelper --> is_dal
    
    is_linux --> LinuxHelper
    is_windows --> WindowsHelper
    is_efi --> EfiHelper
    is_dal --> DALHelper
    
    LinuxHelper --> Helper
    WindowsHelper --> Helper
    EfiHelper --> Helper
    DALHelper --> Helper
    LinuxNativeHelper --> Helper
    NoneHelper --> Helper
```

Sources: [chipsec/helper/oshelper.py:42-140](), [chipsec/helper/basehelper.py:30-260]()

The factory uses platform detection methods to automatically select the correct helper implementation based on the runtime environment. The `helper()` function provides a global singleton instance that can be accessed throughout the framework.

## Helper Interface Contract

All helper implementations must inherit from the `Helper` abstract base class and implement a comprehensive set of hardware access methods. The interface is organized into functional categories:

| Category | Methods | Purpose |
|----------|---------|---------|
| **Lifecycle** | `create()`, `start()`, `stop()`, `delete()` | Helper initialization and cleanup |
| **PCI Access** | `read_pci_reg()`, `write_pci_reg()` | PCI configuration space access |
| **Memory Access** | `read_phys_mem()`, `write_phys_mem()`, `alloc_phys_mem()`, `free_phys_mem()` | Physical memory operations |
| **MMIO Access** | `read_mmio_reg()`, `write_mmio_reg()`, `map_io_space()` | Memory-mapped I/O operations |
| **I/O Ports** | `read_io_port()`, `write_io_port()` | Legacy I/O port access |
| **CPU Registers** | `read_msr()`, `write_msr()`, `read_cr()`, `write_cr()` | CPU register access |
| **EFI Variables** | `get_EFI_variable()`, `set_EFI_variable()`, `list_EFI_variables()` | UEFI variable operations |
| **System Info** | `cpuid()`, `get_threads_count()`, `get_affinity()` | System information queries |

Sources: [chipsec/helper/basehelper.py:67-260]()

### Hardware Access Flow

```mermaid
graph LR
    subgraph "CHIPSEC Framework"
        HAL["Hardware Abstraction Layer"]
        Modules["Security Modules"]
    end
    
    subgraph "OS Helper Layer"
        OsHelper_Instance["OsHelper Instance"]
        HelperImpl["Platform Helper<br/>(Linux/Windows/EFI/DAL)"]
    end
    
    subgraph "Low-Level Access"
        KernelDriver["Kernel Driver<br/>(chipsec.ko/chipsec_hlpr.sys)"]
        NativeAPI["Native OS APIs<br/>(/dev/mem, DeviceIoControl)"]
        UEFI_RT["UEFI Runtime Services"]
        DAL_API["Intel DAL APIs"]
    end
    
    subgraph "Hardware"
        HW["Platform Hardware<br/>(CPU, PCH, Memory, etc.)"]
    end
    
    HAL --> OsHelper_Instance
    Modules --> OsHelper_Instance
    OsHelper_Instance --> HelperImpl
    
    HelperImpl --> KernelDriver
    HelperImpl --> NativeAPI
    HelperImpl --> UEFI_RT
    HelperImpl --> DAL_API
    
    KernelDriver --> HW
    NativeAPI --> HW
    UEFI_RT --> HW
    DAL_API --> HW
```

Sources: [chipsec/helper/oshelper.py:89-101](), [chipsec/helper/linux/linuxhelper.py:225-650](), [chipsec/helper/windows/windowshelper.py:490-700]()

## Platform-Specific Implementations

### LinuxHelper

The `LinuxHelper` class provides hardware access on Linux systems through the CHIPSEC kernel module (`chipsec.ko`) and IOCTL interface. It supports both DKMS-based automatic driver compilation and manual driver loading.

Key features:
- **Driver Management**: Automatic loading/unloading of `chipsec.ko` kernel module
- **IOCTL Interface**: Direct communication with kernel driver through IOCTL codes
- **EFI Variable Support**: Access to UEFI variables via kernel interfaces (`/sys/firmware/efi/efivars`)
- **Memory Access**: Physical memory operations through kernel driver
- **CPU Operations**: MSR, CR register access with thread affinity control

```mermaid
graph TB
    subgraph "LinuxHelper Components"
        LinuxHelper_Class["LinuxHelper"]
        load_chipsec_module["load_chipsec_module()"]
        ioctl_interface["ioctl()<br/>IOCTL_BASE + operation"]
        efi_support["EFI Variable Support<br/>kern_get_EFI_variable()"]
    end
    
    subgraph "Kernel Interface"
        dev_chipsec["/dev/chipsec<br/>Device File"]
        chipsec_ko["chipsec.ko<br/>Kernel Module"]
        dkms_system["DKMS Integration<br/>/var/lib/dkms/"]
    end
    
    subgraph "IOCTL Operations"
        IOCTL_RDPCI["IOCTL_RDPCI<br/>PCI Read"]
        IOCTL_WRPCI["IOCTL_WRPCI<br/>PCI Write"]
        IOCTL_RDMSR["IOCTL_RDMSR<br/>MSR Read"]
        IOCTL_WRMSR["IOCTL_WRMSR<br/>MSR Write"]
        IOCTL_READ_PHYSMEM["IOCTL_READ_PHYSMEM<br/>Memory Read"]
        IOCTL_WRITE_PHYSMEM["IOCTL_WRITE_PHYSMEM<br/>Memory Write"]
    end
    
    LinuxHelper_Class --> load_chipsec_module
    load_chipsec_module --> dev_chipsec
    load_chipsec_module --> chipsec_ko
    load_chipsec_module --> dkms_system
    
    LinuxHelper_Class --> ioctl_interface
    ioctl_interface --> IOCTL_RDPCI
    ioctl_interface --> IOCTL_WRPCI
    ioctl_interface --> IOCTL_RDMSR
    ioctl_interface --> IOCTL_WRMSR
    ioctl_interface --> IOCTL_READ_PHYSMEM
    ioctl_interface --> IOCTL_WRITE_PHYSMEM
```

Sources: [chipsec/helper/linux/linuxhelper.py:80-656](), [chipsec/helper/linux/linuxhelper.py:107-157](), [chipsec/helper/linux/linuxhelper.py:53-76]()

### WindowsHelper

The `WindowsHelper` class implements hardware access on Windows through a kernel driver service (`chipsec_hlpr.sys`) and Windows Device I/O Control interface.

Key components:
- **Service Management**: Windows service creation, start/stop operations for kernel driver
- **DeviceIoControl Interface**: Communication with kernel driver through Windows IOCTL codes
- **Firmware API Integration**: Windows firmware environment variable APIs for EFI access
- **Privilege Management**: Automatic elevation of `SeSystemEnvironmentPrivilege` for EFI operations

```mermaid
graph TB
    subgraph "WindowsHelper Components"
        WindowsHelper_Class["WindowsHelper"]
        service_mgmt["Service Management<br/>create(), start(), stop()"]
        deviceio_interface["DeviceIoControl<br/>_ioctl()"]
        firmware_api["Windows Firmware APIs<br/>GetFirmwareEnvironmentVariable"]
    end
    
    subgraph "Windows Driver Interface"
        device_file["\\\\.\\chipsec_hlpr<br/>Device File"]
        chipsec_hlpr_sys["chipsec_hlpr.sys<br/>Kernel Driver"]
        service_control["Windows Service Control<br/>chipsec service"]
    end
    
    subgraph "Windows IOCTL Codes"
        READ_PCI_CFG_REGISTER["READ_PCI_CFG_REGISTER"]
        WRITE_PCI_CFG_REGISTER["WRITE_PCI_CFG_REGISTER"]
        IOCTL_RDMSR["IOCTL_RDMSR"]
        IOCTL_WRMSR["IOCTL_WRMSR"]
        IOCTL_READ_PHYSMEM["IOCTL_READ_PHYSMEM"]
        IOCTL_WRITE_PHYSMEM["IOCTL_WRITE_PHYSMEM"]
    end
    
    WindowsHelper_Class --> service_mgmt
    WindowsHelper_Class --> deviceio_interface
    WindowsHelper_Class --> firmware_api
    
    service_mgmt --> service_control
    service_control --> chipsec_hlpr_sys
    deviceio_interface --> device_file
    device_file --> chipsec_hlpr_sys
    
    deviceio_interface --> READ_PCI_CFG_REGISTER
    deviceio_interface --> WRITE_PCI_CFG_REGISTER
    deviceio_interface --> IOCTL_RDMSR
    deviceio_interface --> IOCTL_WRMSR
    deviceio_interface --> IOCTL_READ_PHYSMEM
    deviceio_interface --> IOCTL_WRITE_PHYSMEM
```

Sources: [chipsec/helper/windows/windowshelper.py:241-700](), [chipsec/helper/windows/windowshelper.py:97-129](), [chipsec/helper/windows/windowshelper.py:332-456]()

### EfiHelper

The `EfiHelper` provides hardware access within UEFI/EFI environments using the EDK2 Python interface. This helper enables CHIPSEC to run directly in UEFI Shell environments.

Key features:
- **EDK2 Integration**: Direct use of EDK2 Python bindings for hardware access
- **Identity Mapping**: Virtual-to-physical address translation with identity mapping
- **Native EFI Variables**: Direct access to EFI variable store through UEFI runtime services
- **Simplified Memory Model**: Direct memory access without kernel driver requirements

Sources: [chipsec/helper/efi/efihelper.py:51-390](), [chipsec/helper/efi/efihelper.py:110-139](), [chipsec/helper/efi/efihelper.py:255-347]()

### DALHelper

The `DALHelper` enables CHIPSEC to run on Intel DFx Abstraction Layer (DAL) environments, typically used for hardware debugging and validation scenarios.

Key capabilities:
- **Intel DAL Integration**: Uses `itpii` module for hardware access
- **Thread Management**: Automatic halt/resume of system threads during operations
- **Debug Environment Support**: Designed for hardware debugging and validation workflows
- **Limited Functionality**: Subset of operations compared to OS-based helpers

Sources: [chipsec/helper/dal/dalhelper.py:44-406](), [chipsec/helper/dal/dalhelper.py:75-95](), [chipsec/helper/dal/dalhelper.py:102-115]()

## Helper Selection and Loading

The OS Helper system uses automatic platform detection to select the appropriate helper implementation. The detection logic examines system characteristics and available modules to determine the best helper for the current environment.

### Platform Detection Logic

```mermaid
graph TD
    Start["Application Start"]
    
    OsHelper_Init["OsHelper.__init__()"]
    load_helpers["load_helpers()<br/>Scan helper modules"]
    
    detection_start["Platform Detection"]
    
    check_dal["is_dal()<br/>Check for 'itpii' module"]
    check_efi["is_efi()<br/>Check platform.system()"]
    check_linux["is_linux()<br/>Check platform.system()"]
    check_windows["is_windows()<br/>Check platform.system()"]
    
    get_dal["get_helper('dalhelper')"]
    get_efi["get_helper('efihelper')"]
    get_linux["get_helper('linuxhelper')"]
    get_windows["get_helper('windowshelper')"]
    get_none["get_base_helper()<br/>NoneHelper fallback"]
    
    Start --> OsHelper_Init
    OsHelper_Init --> load_helpers
    load_helpers --> detection_start
    
    detection_start --> check_dal
    check_dal -->|"'itpii' in sys.modules"| get_dal
    check_dal -->|"No"| check_efi
    
    check_efi -->|"EFI/UEFI"| get_efi
    check_efi -->|"No"| check_linux
    
    check_linux -->|"Linux"| get_linux
    check_linux -->|"No"| check_windows
    
    check_windows -->|"Windows"| get_windows
    check_windows -->|"No"| get_none
```

Sources: [chipsec/helper/oshelper.py:89-101](), [chipsec/helper/oshelper.py:103-114](), [chipsec/helper/oshelper.py:63-76]()

The helper loading system scans the `chipsec/helper` directory for available helper modules and dynamically imports them. Each helper module must provide a `get_helper()` function that returns an instance of the helper class.

### Helper Lifecycle Management

All helpers follow a consistent lifecycle pattern managed through the abstract base class interface:

1. **Creation** (`create()`): Initialize helper resources and validate environment
2. **Starting** (`start()`): Load drivers, open device handles, establish communication channels
3. **Operation**: Execute hardware access operations through the helper interface
4. **Stopping** (`stop()`): Close handles, unload drivers, clean up resources
5. **Deletion** (`delete()`): Final cleanup and resource deallocation

This lifecycle ensures proper resource management and clean teardown across all platform implementations.

Sources: [chipsec/helper/basehelper.py:48-62](), [chipsec/helper/linux/linuxhelper.py:163-183](), [chipsec/helper/windows/windowshelper.py:392-456]()

---

# Page: Kernel Drivers

# Kernel Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/library/strings.py](chipsec/library/strings.py)
- [drivers/linux/amd64/cpu.asm](drivers/linux/amd64/cpu.asm)
- [drivers/linux/chipsec_km.c](drivers/linux/chipsec_km.c)
- [drivers/linux/include/chipsec.h](drivers/linux/include/chipsec.h)

</details>



## Purpose and Scope

The kernel drivers subsystem provides privileged hardware access capabilities for CHIPSEC's security assessment framework. This low-level layer bridges userspace Python code with hardware registers, memory spaces, and CPU features that require kernel-level privileges to access. The system primarily consists of a Linux kernel module (`chipsec_km`) that exposes hardware interfaces through IOCTL operations and direct memory mapping.

For information about the higher-level OS abstraction that uses these drivers, see [OS Helper Layer](#2.3). For details about the hardware abstraction interfaces that consume these drivers, see [Hardware Abstraction Layer](#2.2).

## Architecture Overview

The kernel drivers form the lowest layer of CHIPSEC's hardware access stack, providing direct interfaces to CPU registers, memory spaces, and hardware devices that are only accessible from kernel mode.

```mermaid
graph TB
    subgraph "Userspace"
        PYTHON["Python CHIPSEC Framework"]
        OSHELPER["OS Helper Layer"]
    end
    
    subgraph "Kernel Space"
        CHRDEV["Character Device<br/>/dev/chipsec"]
        IOCTL_HANDLER["d_ioctl Function<br/>IOCTL Dispatcher"]
        MEMORY_MGR["Memory Management<br/>Physical Memory Access"]
        ASM_OPS["Assembly Operations<br/>cpu.asm"]
    end
    
    subgraph "Hardware"
        CPU_REGS["CPU Registers<br/>MSRs, CRs, CPUID"]
        IO_PORTS["I/O Ports<br/>Port-based Access"]
        PCI_CONFIG["PCI Configuration<br/>Bus/Dev/Fun Access"]
        PHYS_MEM["Physical Memory<br/>MMIO, System RAM"]
    end
    
    PYTHON --> OSHELPER
    OSHELPER --> CHRDEV
    CHRDEV --> IOCTL_HANDLER
    IOCTL_HANDLER --> MEMORY_MGR
    IOCTL_HANDLER --> ASM_OPS
    
    ASM_OPS --> CPU_REGS
    ASM_OPS --> IO_PORTS
    ASM_OPS --> PCI_CONFIG
    MEMORY_MGR --> PHYS_MEM
```

Sources: [drivers/linux/chipsec_km.c:1-50](), [drivers/linux/amd64/cpu.asm:1-50](), [drivers/linux/include/chipsec.h:1-50]()

## Linux Kernel Module Implementation

The `chipsec_km` kernel module serves as the primary interface for hardware access on Linux systems. It implements a character device driver that exposes hardware functionality through IOCTL operations and memory mapping.

### Core Module Structure

```mermaid
graph TD
    subgraph "Module Initialization"
        MODULE_INIT["module_init<br/>Device Registration"]
        MISC_DEV["misc_device<br/>Character Device"]
        FOPS["file_operations<br/>Function Pointers"]
    end
    
    subgraph "IOCTL Operations"
        D_IOCTL["d_ioctl<br/>Main Dispatcher"]
        RDIO["IOCTL_RDIO<br/>Read I/O Port"]
        WRIO["IOCTL_WRIO<br/>Write I/O Port"]
        RDMSR["IOCTL_RDMSR<br/>Read MSR"]
        WRMSR["IOCTL_WRMSR<br/>Write MSR"]
        RDPCI["IOCTL_RDPCI<br/>Read PCI Config"]
        WRPCI["IOCTL_WRPCI<br/>Write PCI Config"]
        CPUID_OP["IOCTL_CPUID<br/>CPUID Instruction"]
        SWSMI["IOCTL_SWSMI<br/>Software SMI"]
        ALLOC_MEM["IOCTL_ALLOC_PHYSMEM<br/>Allocate Memory"]
    end
    
    subgraph "Memory Operations"
        READ_MEM["read_mem<br/>Physical Memory Read"]
        WRITE_MEM["write_mem<br/>Physical Memory Write"]
        MMAP_MEM["mmap_mem<br/>Memory Mapping"]
        XLATE_PTR["my_xlate_dev_mem_ptr<br/>Address Translation"]
    end
    
    MODULE_INIT --> MISC_DEV
    MISC_DEV --> FOPS
    FOPS --> D_IOCTL
    FOPS --> READ_MEM
    FOPS --> WRITE_MEM
    FOPS --> MMAP_MEM
    
    D_IOCTL --> RDIO
    D_IOCTL --> WRIO  
    D_IOCTL --> RDMSR
    D_IOCTL --> WRMSR
    D_IOCTL --> RDPCI
    D_IOCTL --> WRPCI
    D_IOCTL --> CPUID_OP
    D_IOCTL --> SWSMI
    D_IOCTL --> ALLOC_MEM
    
    READ_MEM --> XLATE_PTR
    WRITE_MEM --> XLATE_PTR
    MMAP_MEM --> XLATE_PTR
```

The module defines key data structures and function pointers:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `misc_device` | Character device registration | Creates `/dev/chipsec` device node |
| `file_operations` | Device operation handlers | Maps read/write/ioctl/mmap operations |
| `d_ioctl` | IOCTL command dispatcher | Routes commands to specific handlers |
| `allocated_mem_list` | Memory tracking | Linked list of allocated physical memory |

Sources: [drivers/linux/chipsec_km.c:771-1600](), [drivers/linux/chipsec_km.c:88-95]()

## Hardware Access Operations

The kernel module provides comprehensive hardware access through both IOCTL operations and direct assembly implementations.

### IOCTL Command Mapping

```mermaid
graph LR
    subgraph "I/O Operations"
        IOCTL_RDIO --> ReadPortByte
        IOCTL_RDIO --> ReadPortWord  
        IOCTL_RDIO --> ReadPortDword
        IOCTL_WRIO --> WritePortByte
        IOCTL_WRIO --> WritePortWord
        IOCTL_WRIO --> WritePortDword
    end
    
    subgraph "MSR Operations"
        IOCTL_RDMSR --> rdmsr_on_cpu
        IOCTL_WRMSR --> wrmsr_on_cpu
    end
    
    subgraph "PCI Operations"
        IOCTL_RDPCI --> ReadPCICfg
        IOCTL_WRPCI --> WritePCICfg
    end
    
    subgraph "CPU Operations"
        IOCTL_CPUID --> __cpuid__
        IOCTL_RDCR --> ReadCR0
        IOCTL_RDCR --> ReadCR2
        IOCTL_RDCR --> ReadCR3
        IOCTL_RDCR --> ReadCR4
        IOCTL_WRCR --> WriteCR0
        IOCTL_WRCR --> WriteCR2
        IOCTL_WRCR --> WriteCR3
        IOCTL_WRCR --> WriteCR4
    end
    
    subgraph "SMI Operations"
        IOCTL_SWSMI --> __swsmi__
        IOCTL_SWSMI_TIMED --> __swsmi_timed__
    end
```

### PCI Configuration Access Implementation

The module implements PCI configuration space access through the standard CF8/CFC mechanism:

```c
uint32_t ReadPCICfg(uint8_t bus, uint8_t dev, uint8_t fun, uint8_t off, uint8_t len)
{
  unsigned int pci_addr = (0x80000000 | (bus << 16) | (dev << 11) | (fun << 8) | (off & ~3));
  unsigned short cfg_data_port = (uint16_t)(0xCFC + (off & 0x3));
  // Assembly functions handle the actual port I/O
}
```

Sources: [drivers/linux/chipsec_km.c:254-287](), [drivers/linux/chipsec_km.c:972-1023](), [drivers/linux/include/chipsec.h:27-52]()

## Assembly Hardware Interface

The `cpu.asm` file provides low-level assembly implementations for direct hardware access operations that require precise control over CPU state and timing.

### Assembly Function Categories

```mermaid
graph TD
    subgraph "Port I/O Functions"
        ReadPortByte_asm["ReadPortByte<br/>IN instruction"]
        ReadPortWord_asm["ReadPortWord<br/>IN instruction"]  
        ReadPortDword_asm["ReadPortDword<br/>IN instruction"]
        WritePortByte_asm["WritePortByte<br/>OUT instruction"]
        WritePortWord_asm["WritePortWord<br/>OUT instruction"]
        WritePortDword_asm["WritePortDword<br/>OUT instruction"]
    end
    
    subgraph "MSR Functions"
        _rdmsr_asm["_rdmsr<br/>RDMSR instruction"]
        _wrmsr_asm["_wrmsr<br/>WRMSR instruction"]
    end
    
    subgraph "CPU Functions"
        __cpuid___asm["__cpuid__<br/>CPUID instruction"]
        ReadCR0_asm["ReadCR0<br/>MOV from CR0"]
        ReadCR2_asm["ReadCR2<br/>MOV from CR2"]
        ReadCR3_asm["ReadCR3<br/>MOV from CR3"]
        ReadCR4_asm["ReadCR4<br/>MOV from CR4"]
        WriteCR0_asm["WriteCR0<br/>MOV to CR0"]
        WriteCR2_asm["WriteCR2<br/>MOV to CR2"]
        WriteCR3_asm["WriteCR3<br/>MOV to CR3"]
        WriteCR4_asm["WriteCR4<br/>MOV to CR4"]
    end
    
    subgraph "PCI Functions"
        ReadPCIByte_asm["ReadPCIByte<br/>CLI/STI protected"]
        ReadPCIWord_asm["ReadPCIWord<br/>CLI/STI protected"]
        ReadPCIDword_asm["ReadPCIDword<br/>CLI/STI protected"]
        WritePCIByte_asm["WritePCIByte<br/>CLI/STI protected"]
        WritePCIWord_asm["WritePCIWord<br/>CLI/STI protected"]  
        WritePCIDword_asm["WritePCIDword<br/>CLI/STI protected"]
    end
    
    subgraph "SMI Functions"
        __swsmi___asm["__swsmi__<br/>OUT 0xB2/0xB3"]
        __swsmi_timed___asm["__swsmi_timed__<br/>RDTSC timing"]
    end
    
    subgraph "Descriptor Functions"
        _store_idtr_asm["_store_idtr<br/>SIDT instruction"]
        _store_gdtr_asm["_store_gdtr<br/>SGDT instruction"]
        _store_ldtr_asm["_store_ldtr<br/>SLDT instruction"]
    end
```

### SMI Operation Implementation

The SMI (System Management Interrupt) functions demonstrate the precision required for hardware security testing:

```assembly
__swsmi__:
    mov  r10, rdi
    ; Set up registers for SMI handler
    xchg rax, [r10+08h]  ; rax_value
    mov  ax,  [r10+0h]   ; smi_code_data
    ; Split SMI code/data to separate ports
    ror ax, 8
    out 0B3h, al         ; SMI data port
    ror ax, 8  
    out 0B2h, al         ; SMI control port (triggers SMI)
    ; Restore register values
```

Sources: [drivers/linux/amd64/cpu.asm:388-421](), [drivers/linux/amd64/cpu.asm:440-501](), [drivers/linux/amd64/cpu.asm:44-750]()

## Physical Memory Management

The kernel module provides sophisticated physical memory access capabilities required for security assessment of memory-mapped hardware interfaces.

### Memory Access Architecture

```mermaid
graph TB
    subgraph "Memory Access Interface"
        READ_MEM["read_mem<br/>Physical Memory Read"]
        WRITE_MEM["write_mem<br/>Physical Memory Write"]
        MMAP_MEM["mmap_mem<br/>Memory Mapping"]
        MEMORY_LSEEK["memory_lseek<br/>Position Control"]
    end
    
    subgraph "Address Translation"
        XLATE_DEV_MEM["my_xlate_dev_mem_ptr<br/>Physical to Virtual"]
        UNXLATE_DEV_MEM["my_unxlate_dev_mem_ptr<br/>Cleanup Mapping"]
        PAGE_IS_RAM["chipsec_page_is_ram<br/>RAM Detection"]
    end
    
    subgraph "Memory Types"
        RAM_ACCESS["RAM Pages<br/>__va() or kmap()"]
        DEVICE_MEM["Device Memory<br/>ioremap()"]
        HIGHMEM["High Memory<br/>kmap()/kunmap()"]
    end
    
    subgraph "Memory Allocation"
        ALLOC_PHYSMEM["IOCTL_ALLOC_PHYSMEM<br/>Physical Memory Allocation"]
        FREE_PHYSMEM["IOCTL_FREE_PHYSMEM<br/>Memory Deallocation"]
        ALLOCATED_LIST["allocated_mem_list<br/>Tracking Structure"]
    end
    
    READ_MEM --> XLATE_DEV_MEM
    WRITE_MEM --> XLATE_DEV_MEM
    MMAP_MEM --> XLATE_DEV_MEM
    
    XLATE_DEV_MEM --> PAGE_IS_RAM
    XLATE_DEV_MEM --> RAM_ACCESS
    XLATE_DEV_MEM --> DEVICE_MEM
    XLATE_DEV_MEM --> HIGHMEM
    
    XLATE_DEV_MEM --> UNXLATE_DEV_MEM
    
    ALLOC_PHYSMEM --> ALLOCATED_LIST
    FREE_PHYSMEM --> ALLOCATED_LIST
```

### Memory Access Implementation

The module implements custom memory translation functions to handle different memory types:

| Memory Type | Access Method | Implementation |
|-------------|---------------|----------------|
| RAM (Low Memory) | `__va()` | Direct virtual address translation |
| RAM (High Memory) | `kmap()`/`kunmap()` | Temporary kernel mapping |
| Device Memory | `ioremap()` | Memory-mapped I/O access |
| MMIO Regions | `ioremap_prot()` | Protected mapping with attributes |

The `rw_mem` function handles all physical memory operations with proper error checking and address validation.

Sources: [drivers/linux/chipsec_km.c:320-369](), [drivers/linux/chipsec_km.c:423-525](), [drivers/linux/chipsec_km.c:1209-1308]()

## Kernel Version Compatibility

The kernel module includes extensive compatibility handling across different Linux kernel versions:

### Version-Specific Adaptations

```mermaid
graph LR
    subgraph "Kernel Version Handling"
        VERSION_CHECK["LINUX_VERSION_CODE<br/>Version Detection"]
        IOREMAP_COMPAT["IOREMAP_NO_CACHE<br/>Compatibility Macro"]
        COPY_COMPAT["copy_from_kernel_nofault<br/>vs probe_kernel_read"]
        MUTEX_COMPAT["inode_lock vs mutex_lock<br/>Locking Compatibility"]
        STATIC_CALL["Static Call Support<br/>Kernel >= 5.10"]
    end
    
    subgraph "Feature Detection"
        KALLSYMS["CONFIG_KALLSYMS<br/>Symbol Resolution"]
        EFI_SUPPORT["CONFIG_EFI<br/>EFI Variable Access"]
        PCI_SUPPORT["CONFIG_PCI<br/>PCI Configuration"]
        X86_ARCH["CONFIG_X86<br/>Architecture Support"]
    end
    
    VERSION_CHECK --> IOREMAP_COMPAT
    VERSION_CHECK --> COPY_COMPAT
    VERSION_CHECK --> MUTEX_COMPAT
    VERSION_CHECK --> STATIC_CALL
    
    KALLSYMS --> STATIC_CALL
    EFI_SUPPORT --> EFI_SUPPORT
    PCI_SUPPORT --> PCI_SUPPORT
    X86_ARCH --> X86_ARCH
```

The module uses preprocessor directives to handle API changes across kernel versions, ensuring compatibility from older 2.6.x kernels through modern 5.x+ kernels.

Sources: [drivers/linux/chipsec_km.c:51-68](), [drivers/linux/chipsec_km.c:406-417](), [drivers/linux/chipsec_km.c:677-710]()

## Integration with Build System

The kernel module integrates with CHIPSEC's build system through DKMS (Dynamic Kernel Module Support) for automatic compilation and installation across different kernel versions.

### Build Configuration

| Component | Purpose | Location |
|-----------|---------|----------|
| `dkms.conf` | DKMS configuration | Build parameters and dependencies |
| `Makefile` | Kernel build integration | Compilation rules and flags |
| `chipsec.h` | Interface definitions | Shared constants and structures |
| `cpu.asm` | Assembly implementations | Low-level hardware operations |

The build system automatically detects the target kernel version and compiles the module with appropriate compatibility flags and feature detection.

Sources: [drivers/linux/chipsec_km.c:1-50](), [drivers/linux/include/chipsec.h:1-109]()

---

# Page: Security Assessment Modules

# Security Assessment Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/hal/msgbus.py](chipsec/hal/msgbus.py)
- [chipsec/hal/spd.py](chipsec/hal/spd.py)
- [chipsec/modules/common/bios_smi.py](chipsec/modules/common/bios_smi.py)
- [chipsec/modules/common/debugenabled.py](chipsec/modules/common/debugenabled.py)
- [chipsec/modules/common/ia32cfg.py](chipsec/modules/common/ia32cfg.py)
- [chipsec/modules/common/me_mfg_mode.py](chipsec/modules/common/me_mfg_mode.py)
- [chipsec/modules/common/memconfig.py](chipsec/modules/common/memconfig.py)
- [chipsec/modules/common/memlock.py](chipsec/modules/common/memlock.py)
- [chipsec/modules/common/remap.py](chipsec/modules/common/remap.py)
- [chipsec/modules/common/rtclock.py](chipsec/modules/common/rtclock.py)
- [chipsec/modules/common/smm.py](chipsec/modules/common/smm.py)
- [chipsec/modules/common/smm_code_chk.py](chipsec/modules/common/smm_code_chk.py)
- [chipsec/modules/common/smm_dma.py](chipsec/modules/common/smm_dma.py)
- [chipsec/modules/common/smm_lock.py](chipsec/modules/common/smm_lock.py)
- [chipsec/modules/common/smrr.py](chipsec/modules/common/smrr.py)
- [chipsec/modules/tools/cpu/sinkhole.py](chipsec/modules/tools/cpu/sinkhole.py)
- [chipsec/modules/tools/secureboot/te.py](chipsec/modules/tools/secureboot/te.py)
- [chipsec/modules/tools/smm/rogue_mmio_bar.py](chipsec/modules/tools/smm/rogue_mmio_bar.py)
- [chipsec/modules/tools/smm/smm_ptr.py](chipsec/modules/tools/smm/smm_ptr.py)
- [chipsec/utilcmd/module_id_cmd.py](chipsec/utilcmd/module_id_cmd.py)
- [tests/hal/__init__.py](tests/hal/__init__.py)
- [tests/software/test_main.py](tests/software/test_main.py)

</details>



Security Assessment Modules form the core of CHIPSEC's platform security evaluation capabilities. These modules implement automated security checks that examine hardware configuration, firmware settings, and platform security features to identify potential vulnerabilities and misconfigurations. Each module focuses on specific security aspects of modern computing platforms, from CPU features to firmware protections.

For information about the underlying framework architecture that supports these modules, see [Core Framework](#2.1). For details about hardware interaction capabilities, see [Hardware Abstraction Layer](#2.2).

## Module Architecture Overview

CHIPSEC's security assessment system is built around a modular architecture where each security check is implemented as an independent module that inherits from the `BaseModule` class.

### Module Inheritance Structure

```mermaid
classDiagram
    class BaseModule {
        +chipset_set cs
        +logger logger
        +result result
        +is_supported() bool
        +run(module_argv) int
        +start_test(test_name)
        +setStatusBit()
    }
    
    class CommonModule {
        +check_configuration()
        +check_locks()
    }
    
    class ToolsModule {
        +perform_fuzzing()
        +exploit_testing()
    }
    
    class PlatformModule {
        +platform_specific_checks()
    }
    
    BaseModule <|-- CommonModule
    BaseModule <|-- ToolsModule  
    BaseModule <|-- PlatformModule
    
    CommonModule <|-- "remap"
    CommonModule <|-- "smrr"
    CommonModule <|-- "smm_dma"
    
    ToolsModule <|-- "smm_ptr"
    ToolsModule <|-- "te"
    ToolsModule <|-- "rogue_mmio_bar"
```

Sources: [chipsec/module_common.py:15-89](), [chipsec/modules/common/remap.py:63-67](), [chipsec/modules/tools/smm/smm_ptr.py:397-407]()

### Module Categorization System

Security modules are organized into categories using metadata tags that define their functional scope:

```mermaid
graph TB
    subgraph "Module Tags"
        BIOS["BIOS"]
        SMM["SMM"]  
        HWCONFIG["HWCONFIG"]
        CPU["CPU"]
        SECUREBOOT["SECUREBOOT"]
        TOOLS["TOOLS"]
    end
    
    subgraph "Common Modules"
        remap["remap.py<br/>(SMM, HWCONFIG)"]
        smrr["smrr.py<br/>(BIOS, SMM)"]
        ia32cfg["ia32cfg.py<br/>(HWCONFIG)"]
        debugenabled["debugenabled.py<br/>(CPU)"]
    end
    
    subgraph "Tools Modules"
        smm_ptr["smm_ptr.py<br/>(SMM, TOOLS)"]
        te["te.py<br/>(SECUREBOOT, TOOLS)"]
        sinkhole["sinkhole.py<br/>(SMM, TOOLS)"]
    end
    
    SMM --> remap
    HWCONFIG --> remap
    BIOS --> smrr
    SMM --> smrr
    HWCONFIG --> ia32cfg
    CPU --> debugenabled
    
    SMM --> smm_ptr
    TOOLS --> smm_ptr
    SECUREBOOT --> te
    TOOLS --> te
    SMM --> sinkhole
    TOOLS --> sinkhole
```

Sources: [chipsec/modules/common/remap.py:56-57](), [chipsec/modules/common/smrr.py:58-59](), [chipsec/modules/tools/smm/smm_ptr.py:96-97]()

## Module Categories

### Common Security Modules

Common modules implement platform-agnostic security checks that apply across different hardware platforms. These modules focus on fundamental security configurations that should be properly set regardless of the specific chipset or vendor.

#### Memory Protection Modules

| Module | Purpose | Key Registers |
|--------|---------|---------------|
| `remap` | Memory remapping configuration validation | `PCI0.0.0_REMAPBASE`, `PCI0.0.0_REMAPLIMIT`, `PCI0.0.0_TOUUD` |
| `memconfig` | Memory map register lock verification | `PCI0.0.0_GGC`, `PCI0.0.0_DPR`, `PCI0.0.0_TSEGMB` |
| `memlock` | Memory configuration lock status | `MSR_LT_LOCK_MEMORY` |

#### SMM Security Modules

| Module | Purpose | Key Registers |
|--------|---------|---------------|
| `smrr` | SMRR configuration and cache protection | `IA32_SMRR_PHYSBASE`, `IA32_SMRR_PHYSMASK` |
| `smm_dma` | TSEG DMA protection configuration | `PCI0.0.0_TSEGMB`, `PCI0.0.0_BGSM` |
| `smm_code_chk` | SMM call-out protection verification | `MSR_SMM_FEATURE_CONTROL` |
| `smm` | Compatible SMRAM protection | `PCI0.0.0_SMRAMC` |

Sources: [chipsec/modules/common/remap.py:94-99](), [chipsec/modules/common/memconfig.py:50-63](), [chipsec/modules/common/smrr.py:76-112]()

### Security Testing Tools

Tools modules provide advanced security testing capabilities including fuzzing, exploitation techniques, and vulnerability validation. These modules are typically more invasive and may require special precautions.

#### SMM Testing Tools

```mermaid
flowchart TD
    smm_ptr["smm_ptr.py<br/>SMI Handler Fuzzing"]
    rogue_mmio["rogue_mmio_bar.py<br/>MMIO BAR Hijacking"]
    sinkhole["sinkhole.py<br/>Memory Sinkhole Test"]
    
    subgraph "SMI Fuzzing Process"
        setup["Setup Memory Buffer"]
        iterate["Iterate SMI Codes/Data"]
        invoke["Invoke SW SMI"]
        check["Check Memory Changes"]
        detect["Detect Vulnerabilities"]
    end
    
    smm_ptr --> setup
    setup --> iterate
    iterate --> invoke
    invoke --> check
    check --> detect
    
    subgraph "MMIO Testing Process"
        enum["Enumerate PCI Devices"]
        relocate["Relocate MMIO BAR"]
        trigger["Trigger SMI"]
        restore["Restore Original BAR"]
        verify["Verify Changes"]
    end
    
    rogue_mmio --> enum
    enum --> relocate
    relocate --> trigger
    trigger --> restore
    restore --> verify
```

Sources: [chipsec/modules/tools/smm/smm_ptr.py:517-574](), [chipsec/modules/tools/smm/rogue_mmio_bar.py:93-139]()

#### UEFI Security Tools

The `te.py` module demonstrates UEFI Secure Boot bypass testing by converting PE/COFF executables to TE format and testing whether the firmware properly validates TE executables during secure boot.

```mermaid
sequenceDiagram
    participant User
    participant "te.py"
    participant "PE Binary"
    participant "TE Binary"
    participant "ESP"
    participant "Firmware"
    
    User->>+"te.py": generate_te mode
    "te.py"->>+"PE Binary": Read PE headers
    "PE Binary"-->>"te.py": PE structure
    "te.py"->>+"TE Binary": Convert to TE format
    "TE Binary"-->>"te.py": TE executable
    
    User->>+"te.py": replace_bootloader mode
    "te.py"->>+"ESP": Mount EFI System Partition
    "te.py"->>ESP: Backup original bootloader
    "te.py"->>ESP: Replace with TE version
    ESP-->>"te.py": Files replaced
    
    User->>Firmware: Reboot system
    Firmware->>ESP: Load bootloader
    Note over Firmware: Test if TE bypass works
```

Sources: [chipsec/modules/tools/secureboot/te.py:347-356](), [chipsec/modules/tools/secureboot/te.py:409-425]()

## Module Execution Framework

### Module Lifecycle

Every security module follows a standardized execution pattern managed by the framework:

```mermaid
stateDiagram-v2
    [*] --> Load
    Load --> Initialize
    Initialize --> Supported : is_supported()
    Supported --> Execute : run()
    Supported --> Skip : Not supported
    Execute --> TestStart : start_test()
    TestStart --> Checks : Module logic
    Checks --> Results : Pass/Fail/Warning
    Results --> StatusBits : setStatusBit()
    StatusBits --> Return : getReturnCode()
    Return --> [*]
    Skip --> [*]
```

### Platform Support Detection

Modules implement platform-specific support detection to ensure they only run on compatible hardware:

```python
# Example from remap.py
def is_supported(self) -> bool:
    if self.cs.is_core():
        rbase_exist = self.cs.register.is_defined('PCI0.0.0_REMAPBASE')
        rlimit_exist = self.cs.register.is_defined('PCI0.0.0_REMAPLIMIT') 
        # ... check other required registers
        if rbase_exist and rlimit_exist and ...:
            return True
        self.logger.log_important('Required register definitions not defined for platform.')
    else:
        self.logger.log_important('Not a Core (client) platform.')
    return False
```

Sources: [chipsec/modules/common/remap.py:68-81](), [chipsec/modules/common/memlock.py:61-71]()

### Result Classification System

Modules return standardized result codes that indicate the security status:

| Result Code | Description | Usage |
|-------------|-------------|-------|
| `ModuleResult.PASSED` | Security check passed | Configuration is secure |
| `ModuleResult.FAILED` | Security check failed | Vulnerability detected |
| `ModuleResult.WARNING` | Potential issue | Requires manual verification |
| `ModuleResult.NOTAPPLICABLE` | Test not applicable | Feature not supported/enabled |
| `ModuleResult.ERROR` | Execution error | Technical problem occurred |

## Module Development Patterns

### Configuration Checking Pattern

Most common modules follow this pattern for checking hardware configurations:

```python
def check_configuration(self) -> int:
    # Read relevant registers
    register_value = self.cs.register.read('REGISTER_NAME')
    
    # Extract fields
    lock_bit = self.cs.register.get_field('REGISTER_NAME', register_value, 'LOCK')
    enable_bit = self.cs.register.get_field('REGISTER_NAME', register_value, 'ENABLE')
    
    # Evaluate security posture
    if lock_bit and enable_bit:
        self.logger.log_passed('Configuration is secure')
        return self.result.getReturnCode(ModuleResult.PASSED)
    else:
        self.logger.log_failed('Configuration is insecure')
        self.result.setStatusBit(self.result.status.LOCKS)
        return self.result.getReturnCode(ModuleResult.FAILED)
```

### Fuzzing Pattern

Security tools modules implement more complex testing patterns:

```python
def fuzz_interface(self, start_range: int, end_range: int) -> int:
    detected_issues = 0
    
    for test_value in range(start_range, end_range):
        # Setup test environment
        self.prepare_test_buffer()
        
        # Execute test
        self.trigger_interface(test_value)
        
        # Check for security violations
        if self.detect_changes():
            detected_issues += 1
            self.logger.log_important(f'Issue detected with value {test_value:X}')
    
    return detected_issues
```

Sources: [chipsec/modules/tools/smm/smm_ptr.py:617-717](), [chipsec/modules/common/remap.py:101-241]()

### Error Handling and Safety

Security modules implement comprehensive error handling to prevent system instability during testing:

```mermaid
graph TD
    TestStart["Test Start"]
    TryBlock["Try Block"]
    SafetyCheck["Safety Validation"]
    Execute["Execute Check"]
    HandleError["Handle Exception"]
    RestoreState["Restore State"]
    LogResult["Log Result"]
    
    TestStart --> TryBlock
    TryBlock --> SafetyCheck
    SafetyCheck --> Execute
    Execute --> LogResult
    Execute --> HandleError
    HandleError --> RestoreState
    RestoreState --> LogResult
    
    SafetyCheck -->|"Unsafe"| LogResult
```

Sources: [chipsec/modules/tools/smm/smm_ptr.py:815-817](), [chipsec/modules/tools/cpu/sinkhole.py:88-95]()

This modular security assessment system enables CHIPSEC to provide comprehensive platform security evaluation while maintaining flexibility for different hardware configurations and security testing requirements.

---

# Page: Common Security Modules

# Common Security Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/cfg/1022/strix.xml](chipsec/cfg/1022/strix.xml)
- [chipsec/cfg/template.xml](chipsec/cfg/template.xml)
- [chipsec/hal/msgbus.py](chipsec/hal/msgbus.py)
- [chipsec/hal/psp.py](chipsec/hal/psp.py)
- [chipsec/hal/spd.py](chipsec/hal/spd.py)
- [chipsec/helper/record/recordhelper.py](chipsec/helper/record/recordhelper.py)
- [chipsec/helper/replay/replayhelper.py](chipsec/helper/replay/replayhelper.py)
- [chipsec/modules/common/bios_kbrd_buffer.py](chipsec/modules/common/bios_kbrd_buffer.py)
- [chipsec/modules/common/bios_smi.py](chipsec/modules/common/bios_smi.py)
- [chipsec/modules/common/bios_ts.py](chipsec/modules/common/bios_ts.py)
- [chipsec/modules/common/bios_wp.py](chipsec/modules/common/bios_wp.py)
- [chipsec/modules/common/cpu/__init__.py](chipsec/modules/common/cpu/__init__.py)
- [chipsec/modules/common/cpu/cpu_info.py](chipsec/modules/common/cpu/cpu_info.py)
- [chipsec/modules/common/cpu/ia_untrusted.py](chipsec/modules/common/cpu/ia_untrusted.py)
- [chipsec/modules/common/cpu/spectre_v2.py](chipsec/modules/common/cpu/spectre_v2.py)
- [chipsec/modules/common/debugenabled.py](chipsec/modules/common/debugenabled.py)
- [chipsec/modules/common/ia32cfg.py](chipsec/modules/common/ia32cfg.py)
- [chipsec/modules/common/me_mfg_mode.py](chipsec/modules/common/me_mfg_mode.py)
- [chipsec/modules/common/memconfig.py](chipsec/modules/common/memconfig.py)
- [chipsec/modules/common/memlock.py](chipsec/modules/common/memlock.py)
- [chipsec/modules/common/remap.py](chipsec/modules/common/remap.py)
- [chipsec/modules/common/rom_armor.py](chipsec/modules/common/rom_armor.py)
- [chipsec/modules/common/rtclock.py](chipsec/modules/common/rtclock.py)
- [chipsec/modules/common/sgx_check.py](chipsec/modules/common/sgx_check.py)
- [chipsec/modules/common/sgx_check_sidekick.py](chipsec/modules/common/sgx_check_sidekick.py)
- [chipsec/modules/common/smm.py](chipsec/modules/common/smm.py)
- [chipsec/modules/common/smm_addr.py](chipsec/modules/common/smm_addr.py)
- [chipsec/modules/common/smm_close.py](chipsec/modules/common/smm_close.py)
- [chipsec/modules/common/smm_code_chk.py](chipsec/modules/common/smm_code_chk.py)
- [chipsec/modules/common/smm_dma.py](chipsec/modules/common/smm_dma.py)
- [chipsec/modules/common/smrr.py](chipsec/modules/common/smrr.py)
- [chipsec/modules/common/spd_wd.py](chipsec/modules/common/spd_wd.py)
- [chipsec/modules/common/spi_access.py](chipsec/modules/common/spi_access.py)
- [chipsec/modules/common/spi_desc.py](chipsec/modules/common/spi_desc.py)
- [chipsec/modules/common/spi_fdopss.py](chipsec/modules/common/spi_fdopss.py)
- [chipsec/modules/common/spi_lock.py](chipsec/modules/common/spi_lock.py)
- [scripts/strip_record_json_of_pcienumeration.py](scripts/strip_record_json_of_pcienumeration.py)
- [tests/modules/adlenumerate.json](tests/modules/adlenumerate.json)
- [tests/modules/run_chipsec_module.py](tests/modules/run_chipsec_module.py)
- [tests/modules/sgx_check_1.json](tests/modules/sgx_check_1.json)
- [tests/modules/test_sgx_check.py](tests/modules/test_sgx_check.py)

</details>



## Purpose and Scope

Common Security Modules are platform-agnostic security assessment components within CHIPSEC that implement fundamental hardware security checks applicable across different processor families and chipset architectures. These modules verify the configuration and protection state of critical system components including memory subsystems, System Management Mode (SMM), CPU security features, and SPI flash interfaces.

For UEFI-specific security assessments, see [UEFI Security Modules](#3.2). For advanced security testing capabilities, see [Security Testing Tools](#3.3).

## Module Architecture

Common security modules inherit from the `BaseModule` class and implement standardized security assessment patterns. The module system provides consistent interfaces for hardware interrogation, result reporting, and cross-platform compatibility.

```mermaid
graph TB
    subgraph "BaseModule Framework"
        BaseModule["BaseModule<br/>chipsec.module_common"]
        ModuleResult["ModuleResult<br/>Return Codes"]
        TestResult["TestResult<br/>Status Tracking"]
    end
    
    subgraph "Common Module Categories"
        CPU_Modules["CPU Security<br/>sgx_check<br/>spectre_v2<br/>cpu_info<br/>ia32cfg<br/>debugenabled"]
        Memory_Modules["Memory Protection<br/>remap<br/>memlock<br/>memconfig<br/>rtclock"]
        SMM_Modules["SMM Security<br/>smm_code_chk<br/>smm_dma<br/>smrr<br/>smm<br/>bios_smi"]
        SPI_Modules["SPI Flash Protection<br/>spi_access<br/>spi_desc<br/>spi_fdopss<br/>spi_lock<br/>bios_wp"]
        Platform_Modules["Platform Features<br/>me_mfg_mode<br/>spd_wd<br/>bios_ts<br/>bios_kbrd_buffer"]
    end
    
    BaseModule --> CPU_Modules
    BaseModule --> Memory_Modules  
    BaseModule --> SMM_Modules
    BaseModule --> SPI_Modules
    BaseModule --> Platform_Modules
    
    CPU_Modules --> ModuleResult
    Memory_Modules --> ModuleResult
    SMM_Modules --> ModuleResult
    SPI_Modules --> ModuleResult
    Platform_Modules --> ModuleResult
```

**Sources:** [chipsec/modules/common/sgx_check.py:75-79](), [chipsec/module_common.py](), [chipsec/library/returncode.py]()

## CPU Security Modules

CPU security modules validate processor-level security features and mitigations against known vulnerabilities.

### Intel SGX Configuration (`sgx_check`)

The `sgx_check` module verifies Intel Software Guard Extensions (SGX) configuration including BIOS enablement, PRMRR (Protected Memory Range Registers) configuration, and debug feature settings.

```mermaid
graph LR
    subgraph "SGX Verification Flow"
        CPU_Support["CPUID.7H:EDX[2]<br/>SGX CPU Support"]
        BIOS_Enable["IA32_FEATURE_CONTROL<br/>SGX_GLOBAL_EN"]
        Lock_Check["IA32_FEATURE_CONTROL<br/>LOCK bit"]
        PRMRR_Config["PRMRR Base/Mask<br/>Configuration"]
        Debug_Check["IA32_DEBUG_INTERFACE<br/>SGX_DEBUG_MODE"]
    end
    
    CPU_Support --> BIOS_Enable
    BIOS_Enable --> Lock_Check
    Lock_Check --> PRMRR_Config
    PRMRR_Config --> Debug_Check
```

**Sources:** [chipsec/modules/common/sgx_check.py:75-441]()

### Spectre V2 Mitigations (`spectre_v2`)

The `spectre_v2` module checks hardware mitigations for Branch Target Injection vulnerabilities, including IBRS/IBPB support, STIBP configuration, and enhanced IBRS enablement.

**Sources:** [chipsec/modules/common/cpu/spectre_v2.py:137-325]()

### CPU Information (`cpu_info`)

Displays processor identification information including family, model, stepping, and microcode revision across all logical processors.

**Sources:** [chipsec/modules/common/cpu/cpu_info.py:55-169]()

## Memory Protection Modules

Memory protection modules ensure secure configuration of system memory mapping and access controls.

### Memory Remapping (`remap`)

The `remap` module validates memory remapping configuration to prevent DMA-based attacks against system memory regions above 4GB.

```mermaid
graph TB
    subgraph "Memory Remap Validation"
        TOUUD["PCI0.0.0_TOUUD<br/>Top of Upper Usable DRAM"]
        TOLUD["PCI0.0.0_TOLUD<br/>Top of Low Usable DRAM"] 
        REMAPBASE["PCI0.0.0_REMAPBASE<br/>Remap Base Address"]
        REMAPLIMIT["PCI0.0.0_REMAPLIMIT<br/>Remap Limit Address"]
        TSEGMB["PCI0.0.0_TSEGMB<br/>TSEG Memory Base"]
    end
    
    subgraph "Validation Checks"
        Config_Check["Configuration Correctness<br/>REMAPBASE ≤ REMAPLIMIT < TOUUD"]
        Alignment_Check["1MB Alignment<br/>All addresses"]
        Lock_Check["Lock Status<br/>IA_UNTRUSTED or lock bits"]
    end
    
    TOUUD --> Config_Check
    REMAPBASE --> Config_Check
    REMAPLIMIT --> Config_Check
    
    TOUUD --> Alignment_Check
    TOLUD --> Alignment_Check
    REMAPBASE --> Alignment_Check
    REMAPLIMIT --> Alignment_Check
    
    TOUUD --> Lock_Check
    TOLUD --> Lock_Check
    REMAPBASE --> Lock_Check
    REMAPLIMIT --> Lock_Check
```

**Sources:** [chipsec/modules/common/remap.py:63-248]()

### Memory Configuration (`memconfig`)

Validates that host bridge memory map registers are properly locked to prevent runtime modification of memory layout.

**Sources:** [chipsec/modules/common/memconfig.py:46-127]()

### Memory Lock (`memlock`)

Checks the `MSR_LT_LOCK_MEMORY` register to ensure memory configuration is locked against modification.

**Sources:** [chipsec/modules/common/memlock.py:55-110]()

## SMM Security Modules

SMM (System Management Mode) security modules verify protections against SMM-based attacks and ensure proper SMM memory isolation.

### SMM Code Check (`smm_code_chk`)

Validates that `MSR_SMM_FEATURE_CONTROL.SMM_CODE_CHK_EN` is enabled and locked to prevent SMM call-out vulnerabilities.

```mermaid
graph LR
    subgraph "SMM Code Check Validation"
        Feature_Support["CPU Support<br/>MSR_SMM_FEATURE_CONTROL"]
        Code_Check_Enable["SMM_CODE_CHK_EN<br/>bit set"]
        Lock_Status["LOCK bit<br/>configuration locked"]
        Consistency["Cross-CPU<br/>consistency check"]
    end
    
    Feature_Support --> Code_Check_Enable
    Code_Check_Enable --> Lock_Status
    Lock_Status --> Consistency
```

**Sources:** [chipsec/modules/common/smm_code_chk.py:54-131]()

### SMM Range Registers (`smrr`)

The `smrr` module verifies System Management Range Register (SMRR) configuration to prevent SMM cache poisoning attacks.

**Sources:** [chipsec/modules/common/smrr.py:62-172]()

### SMM DMA Protection (`smm_dma`)

Validates TSEG (Top Segment) configuration to protect SMRAM from DMA attacks.

**Sources:** [chipsec/modules/common/smm_dma.py:68-138]()

### BIOS SMI Configuration (`bios_smi`)

Checks that SMI event configuration is properly locked down including global SMI enable and TCO SMI settings.

**Sources:** [chipsec/modules/common/bios_smi.py:53-132]()

## SPI Flash Protection Modules

SPI flash protection modules ensure firmware storage security through access controls and write protection mechanisms.

### SPI Access Control (`spi_access`)

Validates SPI flash region access permissions programmed in the flash descriptor to prevent unauthorized access to critical firmware regions.

```mermaid
graph TB
    subgraph "SPI Flash Regions"
        FLASH_DESC["Flash Descriptor<br/>Region 0"]
        BIOS_REGION["BIOS Region<br/>Region 1"]
        ME_REGION["Management Engine<br/>Region 2"]
        GBE_REGION["Gigabit Ethernet<br/>Region 3"]
        PLATFORM_DATA["Platform Data<br/>Region 4"]
    end
    
    subgraph "Access Control Check"
        FRAP_REG["FRAP Register<br/>Flash Region Access Permissions"]
        BRWA_FIELD["BRWA Field<br/>BIOS Region Write Access"]
        FDV_CHECK["HSFS.FDV<br/>Flash Descriptor Valid"]
    end
    
    FRAP_REG --> BRWA_FIELD
    FDV_CHECK --> FRAP_REG
    BRWA_FIELD --> FLASH_DESC
    BRWA_FIELD --> ME_REGION
    BRWA_FIELD --> GBE_REGION
```

**Sources:** [chipsec/modules/common/spi_access.py:58-124]()

### SPI Flash Descriptor (`spi_desc`)

Checks that software cannot write to the SPI flash descriptor region, preventing bypass of flash protection mechanisms.

**Sources:** [chipsec/modules/common/spi_desc.py:52-95]()

### BIOS Write Protection (`bios_wp`)

Validates both SMM-based and SPI controller-based BIOS write protection mechanisms.

**Sources:** [chipsec/modules/common/bios_wp.py:70-186]()

### SPI Controller Lock (`spi_lock`)

Verifies that SPI flash controller configuration is locked via `HSFS.FLOCKDN` to prevent runtime reconfiguration.

**Sources:** [chipsec/modules/common/spi_lock.py:55-95]()

## Platform Feature Modules

Platform feature modules validate miscellaneous security-relevant platform configurations.

### Management Engine Manufacturing Mode (`me_mfg_mode`)

Checks that Intel Management Engine is not operating in manufacturing mode, which could expose debug interfaces.

**Sources:** [chipsec/modules/common/me_mfg_mode.py:103-133]()

### Debug Features (`debugenabled`)

Validates that hardware debug features including DCI (Direct Connect Interface) and CPU debug interfaces are properly disabled and locked.

**Sources:** [chipsec/modules/common/debugenabled.py:54-156]()

### SPD Write Disable (`spd_wd`)

Ensures that SPD (Serial Presence Detect) write disable bit in the SMBus controller is set to prevent DIMM configuration tampering.

**Sources:** [chipsec/modules/common/spd_wd.py:63-112]()

## Module Integration Points

Common security modules integrate with the CHIPSEC framework through standardized interfaces for hardware access, configuration management, and result reporting.

```mermaid
graph TB
    subgraph "Framework Integration"
        ChipsetClass["Chipset Class<br/>Hardware Abstraction"]
        RegisterAccess["Register Interface<br/>MSR/MMIO/PCI"]
        ControlAccess["Control Interface<br/>Bit Fields"]
        ModuleLoader["Module Loader<br/>Dynamic Loading"]
    end
    
    subgraph "Common Module Runtime"
        IsSupported["is_supported()<br/>Platform Compatibility"]
        RunMethod["run()<br/>Security Assessment"]
        ResultReporting["Result Codes<br/>PASSED/FAILED/WARNING"]
    end
    
    ChipsetClass --> RegisterAccess
    ChipsetClass --> ControlAccess
    ModuleLoader --> IsSupported
    IsSupported --> RunMethod
    RunMethod --> ResultReporting
    
    RegisterAccess --> RunMethod
    ControlAccess --> RunMethod
```

**Sources:** [chipsec/module_common.py](), [chipsec/chipset.py](), [chipsec/library/returncode.py]()

---

# Page: UEFI Security Modules

# UEFI Security Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/modules/common/secureboot/variables.py](chipsec/modules/common/secureboot/variables.py)
- [chipsec/modules/common/uefi/access_uefispec.py](chipsec/modules/common/uefi/access_uefispec.py)
- [chipsec/modules/common/uefi/s3bootscript.py](chipsec/modules/common/uefi/s3bootscript.py)
- [chipsec/modules/tools/vmm/hv/vmbus.py](chipsec/modules/tools/vmm/hv/vmbus.py)

</details>



This document covers CHIPSEC's UEFI-specific security assessment modules, which validate the security configuration and protection mechanisms of UEFI firmware components. These modules focus on UEFI variable protection, Secure Boot implementation, and S3 resume boot-script security.

For platform-agnostic security modules, see [Common Security Modules](#3.1). For advanced UEFI security testing tools, see [Security Testing Tools](#3.3).

## Overview

UEFI Security Modules are specialized security assessment components that target UEFI firmware-specific vulnerabilities and misconfigurations. These modules validate critical security properties including variable access controls, Secure Boot key protection, and S3 resume path security.

## Architecture

The UEFI Security Modules integrate with CHIPSEC's modular architecture through the `BaseModule` system and rely on the UEFI Hardware Abstraction Layer for firmware interaction.

### Module Integration Architecture

```mermaid
graph TB
    subgraph "UEFI Security Modules"
        UEFI_ACCESS["access_uefispec<br/>Variable Specification Compliance"]
        SECBOOT_VARS["variables<br/>Secure Boot Key Protection"]
        S3_SCRIPT["s3bootscript<br/>S3 Resume Protection"]
    end
    
    subgraph "Core Framework"
        BASE_MODULE["BaseModule<br/>chipsec.module_common"]
        LOGGER["TestCase Management<br/>Result Processing"]
    end
    
    subgraph "UEFI Hardware Abstraction"
        UEFI_HAL["UEFI Class<br/>chipsec.hal.uefi"]
        UEFI_VARS["EFI Variable API<br/>list_EFI_variables()"]
        UEFI_COMMON["UEFI Common<br/>chipsec.hal.uefi_common"]
    end
    
    subgraph "OS Helper Layer"
        EFI_HELPER["EFI Runtime Support<br/>EFI_supported()"]
        VAR_ACCESS["Variable Access<br/>get_EFI_variable()"]
    end
    
    UEFI_ACCESS --> BASE_MODULE
    SECBOOT_VARS --> BASE_MODULE
    S3_SCRIPT --> BASE_MODULE
    
    BASE_MODULE --> LOGGER
    
    UEFI_ACCESS --> UEFI_HAL
    SECBOOT_VARS --> UEFI_HAL
    S3_SCRIPT --> UEFI_HAL
    
    UEFI_HAL --> UEFI_VARS
    UEFI_HAL --> UEFI_COMMON
    
    UEFI_VARS --> EFI_HELPER
    UEFI_VARS --> VAR_ACCESS
```

Sources: [chipsec/modules/common/uefi/access_uefispec.py:43-59](), [chipsec/modules/common/secureboot/variables.py:46-66](), [chipsec/modules/common/uefi/s3bootscript.py:53-82]()

## UEFI Variable Access Control Module

### access_uefispec Module

The `access_uefispec` module validates UEFI variable attributes against UEFI specification requirements, ensuring variables have appropriate access controls and protection mechanisms.

```mermaid
graph LR
    subgraph "access_uefispec Class"
        INIT["__init__()<br/>Initialize UEFI Interface"]
        CHECK_VARS["check_vars()<br/>Validate Variable Attributes"]
        CAN_MODIFY["can_modify()<br/>Test Write Protection"]
        DIFF_VAR["diff_var()<br/>Compare Variable Data"]
        RUN["run()<br/>Execute Assessment"]
    end
    
    subgraph "UEFI Spec Variables"
        SPEC_VARS["uefispec_vars<br/>Expected Attributes"]
        RO_VARS["uefispec_ro_vars<br/>Read-Only Variables"]
        GLOBAL_VARS["UEFI Global Variables<br/>Table 11 Compliance"]
    end
    
    subgraph "Variable Attributes"
        NV["EFI_VARIABLE_NON_VOLATILE"]
        BS["EFI_VARIABLE_BOOTSERVICE_ACCESS"]
        RT["EFI_VARIABLE_RUNTIME_ACCESS"]
        TA["EFI_VARIABLE_TIME_BASED_AUTHENTICATED_WRITE_ACCESS"]
    end
    
    INIT --> CHECK_VARS
    CHECK_VARS --> CAN_MODIFY
    CHECK_VARS --> DIFF_VAR
    CHECK_VARS --> RUN
    
    CHECK_VARS --> SPEC_VARS
    CHECK_VARS --> RO_VARS
    
    SPEC_VARS --> GLOBAL_VARS
    GLOBAL_VARS --> NV
    GLOBAL_VARS --> BS
    GLOBAL_VARS --> RT
    GLOBAL_VARS --> TA
```

Sources: [chipsec/modules/common/uefi/access_uefispec.py:55-117](), [chipsec/modules/common/uefi/access_uefispec.py:163-241]()

#### Key Variables Validated

The module validates critical UEFI variables according to specification requirements:

| Variable Category | Examples | Required Attributes |
|------------------|----------|-------------------|
| Boot Configuration | `BootOrder`, `Boot0001` | `NV + BS + RT` |
| Language Settings | `Lang`, `PlatformLang` | `NV + BS + RT` |
| Console Configuration | `ConIn`, `ConOut`, `ErrOut` | `NV + BS + RT` |
| Secure Boot Keys | `PK`, `KEK` | `NV + BS + RT + TA` |
| Read-Only Variables | `SecureBoot`, `SetupMode` | `BS + RT` (Read-Only) |

Sources: [chipsec/modules/common/uefi/access_uefispec.py:66-117](), [chipsec/modules/common/uefi/access_uefispec.py:119]()

#### Assessment Process

```mermaid
flowchart TD
    START["Start Assessment"] --> SUPPORTED["is_supported()<br/>Check EFI Runtime API"]
    SUPPORTED -->|Yes| ENUM["Enumerate Variables<br/>list_EFI_variables()"]
    SUPPORTED -->|No| UNSUPPORTED["Log Warning<br/>OS Limitation"]
    
    ENUM --> VALIDATE["Validate Each Variable<br/>Against Specification"]
    VALIDATE --> ATTR_CHECK["Check Attributes<br/>Expected vs Actual"]
    ATTR_CHECK --> MODIFY_TEST{"Modify Test<br/>Requested?"}
    
    MODIFY_TEST -->|Yes| WRITE_TEST["can_modify()<br/>Attempt Write"]
    MODIFY_TEST -->|No| RESULT["Generate Results"]
    
    WRITE_TEST --> RO_CHECK["Check Read-Only<br/>Variables"]
    RO_CHECK --> RESTORE["Restore Original<br/>Variable Data"]
    RESTORE --> RESULT
    
    RESULT --> PASS["PASSED<br/>All Variables Protected"]
    RESULT --> WARN["WARNING<br/>Attribute Mismatches"]
    RESULT --> FAIL["FAILED<br/>Unprotected Variables"]
```

Sources: [chipsec/modules/common/uefi/access_uefispec.py:121-125](), [chipsec/modules/common/uefi/access_uefispec.py:163-241](), [chipsec/modules/common/uefi/access_uefispec.py:243-248]()

## Secure Boot Variable Protection Module

### variables Module

The `variables` module specifically validates Secure Boot key variables, ensuring they are properly authenticated and protected from unauthorized modification.

```mermaid
graph TB
    subgraph "variables Class"
        INIT_VAR["__init__()<br/>Initialize UEFI Interface"]
        CHECK_SB["check_secureboot_variable_attributes()<br/>Main Assessment"]
        CAN_MOD["can_modify()<br/>Test Variable Protection"]
        RUN_VAR["run()<br/>Execute Assessment"]
    end
    
    subgraph "Secure Boot Variables"
        SB_VARS["SECURE_BOOT_VARIABLES<br/>Required Variables"]
        KEY_VARS["SECURE_BOOT_KEY_VARIABLES<br/>Authentication Required"]
        OPT_VARS["SECURE_BOOT_OPTIONAL_VARIABLES<br/>Optional Variables"]
    end
    
    subgraph "Variable Categories"
        PK_VAR["PK<br/>Platform Key"]
        KEK_VAR["KEK<br/>Key Exchange Key"]
        DB_VAR["db<br/>Authorized Database"]
        DBX_VAR["dbx<br/>Forbidden Database"]
        SB_VAR["SecureBoot<br/>Status Variable"]
    end
    
    subgraph "Authentication Types"
        AUTH_WRITE["EFI_VARIABLE_AUTHENTICATED_WRITE_ACCESS"]
        TIME_AUTH["EFI_VARIABLE_TIME_BASED_AUTHENTICATED_WRITE_ACCESS"]
    end
    
    INIT_VAR --> CHECK_SB
    CHECK_SB --> CAN_MOD
    CHECK_SB --> RUN_VAR
    
    CHECK_SB --> SB_VARS
    SB_VARS --> KEY_VARS
    SB_VARS --> OPT_VARS
    
    KEY_VARS --> PK_VAR
    KEY_VARS --> KEK_VAR
    KEY_VARS --> DB_VAR
    KEY_VARS --> DBX_VAR
    
    SB_VARS --> SB_VAR
    
    KEY_VARS --> AUTH_WRITE
    KEY_VARS --> TIME_AUTH
```

Sources: [chipsec/modules/common/secureboot/variables.py:61-66](), [chipsec/modules/common/secureboot/variables.py:105-181]()

#### Secure Boot Assessment Logic

```mermaid
flowchart TD
    START_SB["Start Secure Boot Assessment"] --> ENUM_SB["Enumerate UEFI Variables<br/>list_EFI_variables()"]
    ENUM_SB --> ITERATE["Iterate SECURE_BOOT_VARIABLES"]
    
    ITERATE --> FOUND{"Variable Found?"}
    FOUND -->|No| OPTIONAL{"Optional Variable?"}
    FOUND -->|Yes| CHECK_AUTH["Check Authentication<br/>Attributes"]
    
    OPTIONAL -->|Yes| CONTINUE["Continue Assessment"]
    OPTIONAL -->|No| MISSING["Mark as Missing<br/>not_found++"]
    
    CHECK_AUTH --> KEY_VAR{"Key Variable?"}
    KEY_VAR -->|Yes| AUTH_CHECK["Verify Authentication<br/>AUTH or TIME_AUTH"]
    KEY_VAR -->|No| MOD_TEST
    
    AUTH_CHECK --> AUTHENTICATED{"Authenticated?"}
    AUTHENTICATED -->|No| NOT_AUTH["Mark Not Authenticated<br/>not_auth++"]
    AUTHENTICATED -->|Yes| MOD_TEST
    
    MOD_TEST{"Modify Test?"}
    MOD_TEST -->|Yes| WRITE_TEST_SB["can_modify()<br/>Test Write Protection"]
    MOD_TEST -->|No| CONTINUE
    
    WRITE_TEST_SB --> WRITABLE{"Variable Modified?"}
    WRITABLE -->|Yes| NOT_WP["Mark Not Protected<br/>not_wp++"]
    WRITABLE -->|No| CONTINUE
    
    MISSING --> CONTINUE
    NOT_AUTH --> CONTINUE
    NOT_WP --> CONTINUE
    CONTINUE --> MORE{"More Variables?"}
    
    MORE -->|Yes| ITERATE
    MORE -->|No| SB_ENABLED{"Secure Boot Enabled?"}
    
    SB_ENABLED -->|Yes| FAILURES{"Any Failures?"}
    SB_ENABLED -->|No| FAILURES
    
    FAILURES -->|Yes| DETERMINE_SEVERITY["Determine Severity<br/>Based on SB Status"]
    FAILURES -->|No| PASS_SB["PASSED<br/>All Variables Protected"]
    
    DETERMINE_SEVERITY --> SB_ON{"Secure Boot On?"}
    SB_ON -->|Yes| FAIL_SB["FAILED<br/>Critical Security Issue"]
    SB_ON -->|No| WARN_SB["WARNING<br/>Disabled but Vulnerable"]
```

Sources: [chipsec/modules/common/secureboot/variables.py:105-181](), [chipsec/modules/common/secureboot/variables.py:74-103]()

## S3 Boot Script Protection Module

### s3bootscript Module

The `s3bootscript` module validates the security of S3 resume boot scripts, checking for proper placement in protected memory and secure dispatch opcodes.

```mermaid
graph TB
    subgraph "s3bootscript Class"
        INIT_S3["__init__()<br/>Initialize UEFI Interface"]
        CHECK_S3["check_s3_bootscripts()<br/>Main Assessment"]
        CHECK_SCRIPT["check_s3_bootscript()<br/>Individual Script"]
        CHECK_DISPATCH["check_dispatch_opcodes()<br/>Validate Entry Points"]
        RUN_S3["run()<br/>Execute Assessment"]
    end
    
    subgraph "Memory Protection Analysis"
        SMRAM_CHECK["is_inside_SMRAM()<br/>Check SMRAM Location"]
        SPI_CHECK["is_inside_SPI()<br/>Check SPI Flash Location"]
        ADDR_VALIDATE["Address Validation<br/>Protected Memory"]
    end
    
    subgraph "Script Analysis"
        FIND_SCRIPTS["find_s3_bootscript()<br/>Locate Scripts in EFI Vars"]
        PARSE_SCRIPT["parse_script()<br/>Decode Opcodes"]
        DISPATCH_EP["Dispatch Entry Points<br/>Security Validation"]
    end
    
    subgraph "Protection States"
        INSIDE_SMRAM["BOOTSCRIPT_INSIDE_SMRAM<br/>Protected Location"]
        OUTSIDE_SMRAM["BOOTSCRIPT_OUTSIDE_SMRAM<br/>Vulnerable Location"]
        DISPATCH_PROT["DISPATCH_OPCODES_PROTECTED<br/>Safe Entry Points"]
        DISPATCH_UNPROT["DISPATCH_OPCODES_UNPROTECTED<br/>Vulnerable Entry Points"]
    end
    
    INIT_S3 --> CHECK_S3
    CHECK_S3 --> CHECK_SCRIPT
    CHECK_SCRIPT --> CHECK_DISPATCH
    CHECK_SCRIPT --> RUN_S3
    
    CHECK_SCRIPT --> SMRAM_CHECK
    CHECK_SCRIPT --> SPI_CHECK
    CHECK_DISPATCH --> ADDR_VALIDATE
    
    CHECK_S3 --> FIND_SCRIPTS
    CHECK_SCRIPT --> PARSE_SCRIPT
    CHECK_DISPATCH --> DISPATCH_EP
    
    SMRAM_CHECK --> INSIDE_SMRAM
    SMRAM_CHECK --> OUTSIDE_SMRAM
    CHECK_DISPATCH --> DISPATCH_PROT
    CHECK_DISPATCH --> DISPATCH_UNPROT
```

Sources: [chipsec/modules/common/uefi/s3bootscript.py:77-82](), [chipsec/modules/common/uefi/s3bootscript.py:114-182](), [chipsec/modules/common/uefi/s3bootscript.py:96-112]()

#### S3 Boot Script Security Assessment

```mermaid
flowchart TD
    START_S3["Start S3 Assessment"] --> SMRAM_INFO["Get SMRAM Boundaries<br/>get_SMRAM()"]
    SMRAM_INFO --> FIND_BS["Find Boot Scripts<br/>find_s3_bootscript()"]
    
    FIND_BS --> FOUND_BS{"Scripts Found?"}
    FOUND_BS -->|No| WARN_NONE["WARNING<br/>No Scripts Found"]
    FOUND_BS -->|Yes| ITERATE_BS["Iterate Each Script"]
    
    ITERATE_BS --> LOC_CHECK["Check Script Location<br/>is_inside_SMRAM()"]
    LOC_CHECK --> IN_SMRAM{"In SMRAM?"}
    
    IN_SMRAM -->|Yes| PROTECTED["Script Protected<br/>Cannot Analyze Dispatch"]
    IN_SMRAM -->|No| VULNERABLE["Script Vulnerable<br/>Analyze Dispatch Opcodes"]
    
    VULNERABLE --> READ_SCRIPT["Read Script from Memory<br/>read_physical_mem()"]
    READ_SCRIPT --> PARSE_OPS["Parse Script Opcodes<br/>parse_script()"]
    PARSE_OPS --> CHECK_DISP["check_dispatch_opcodes()<br/>Validate Entry Points"]
    
    CHECK_DISP --> DISPATCH_LOOP["For Each Dispatch Opcode"]
    DISPATCH_LOOP --> EP_CHECK["Check Entry Point Location<br/>is_inside_SMRAM() || is_inside_SPI()"]
    
    EP_CHECK --> EP_PROTECTED{"Entry Point Protected?"}
    EP_PROTECTED -->|Yes| EP_SAFE["Entry Point Safe"]
    EP_PROTECTED -->|No| EP_VULN["Entry Point Vulnerable"]
    
    EP_SAFE --> MORE_DISP{"More Dispatch Opcodes?"}
    EP_VULN --> MORE_DISP
    MORE_DISP -->|Yes| DISPATCH_LOOP
    MORE_DISP -->|No| ASSESS_RESULT
    
    PROTECTED --> ASSESS_RESULT["Assess Overall Result"]
    ASSESS_RESULT --> RESULT_LOGIC{"Result Logic"}
    
    RESULT_LOGIC --> SCRIPT_VULN{"Script Outside SMRAM?"}
    SCRIPT_VULN -->|No| WARN_PROTECTED["WARNING<br/>Script Protected"]
    SCRIPT_VULN -->|Yes| DISPATCH_VULN{"Dispatch Unprotected?"}
    
    DISPATCH_VULN -->|Yes| FAIL_S3["FAILED<br/>Critical Vulnerability"]
    DISPATCH_VULN -->|No| WARN_VERIFY["WARNING<br/>Needs Verification"]
```

Sources: [chipsec/modules/common/uefi/s3bootscript.py:140-182](), [chipsec/modules/common/uefi/s3bootscript.py:96-112](), [chipsec/modules/common/uefi/s3bootscript.py:90-94]()

## Module Integration and Usage

### Common Usage Patterns

All UEFI Security Modules follow consistent patterns for integration with the CHIPSEC framework:

| Module | Command | Purpose |
|--------|---------|---------|
| `access_uefispec` | `chipsec_main -m common.uefi.access_uefispec` | Variable attribute validation |
| `access_uefispec` | `chipsec_main -m common.uefi.access_uefispec -a modify` | Variable protection testing |
| `variables` | `chipsec_main -m common.secureboot.variables` | Secure Boot variable check |
| `variables` | `chipsec_main -m common.secureboot.variables -a modify` | Secure Boot protection test |
| `s3bootscript` | `chipsec_main -m common.uefi.s3bootscript` | S3 script security check |

Sources: [chipsec/modules/common/uefi/access_uefispec.py:27-37](), [chipsec/modules/common/secureboot/variables.py:29-38](), [chipsec/modules/common/uefi/s3bootscript.py:37-47]()

### Platform Support Requirements

```mermaid
graph LR
    subgraph "Prerequisites"
        OS_SUPPORT["OS with UEFI Runtime API"]
        EFI_VARS["EFI Variable Access"]
        RUNTIME_SERVICES["UEFI Runtime Services"]
    end
    
    subgraph "Module Support Check"
        IS_SUPPORTED["is_supported()<br/>EFI_supported()"]
        HELPER_CHECK["cs.helper.EFI_supported()"]
        RUNTIME_API["Runtime API Availability"]
    end
    
    subgraph "Fallback Behavior"
        LOG_WARNING["Log OS Limitation"]
        SKIP_MODULE["Skip Module Execution"]
        SUGGEST_ALT["Suggest Alternative Methods"]
    end
    
    OS_SUPPORT --> IS_SUPPORTED
    EFI_VARS --> IS_SUPPORTED
    RUNTIME_SERVICES --> IS_SUPPORTED
    
    IS_SUPPORTED --> HELPER_CHECK
    HELPER_CHECK --> RUNTIME_API
    
    RUNTIME_API -->|No| LOG_WARNING
    LOG_WARNING --> SKIP_MODULE
    SKIP_MODULE --> SUGGEST_ALT
```

Sources: [chipsec/modules/common/uefi/access_uefispec.py:121-125](), [chipsec/modules/common/secureboot/variables.py:68-72](), [chipsec/modules/common/uefi/s3bootscript.py:84-88]()

---

# Page: Security Testing Tools

# Security Testing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/hal/uefi_search.py](chipsec/hal/uefi_search.py)
- [chipsec/modules/common/cet.py](chipsec/modules/common/cet.py)
- [chipsec/modules/common/smm_lock.py](chipsec/modules/common/smm_lock.py)
- [chipsec/modules/tools/cpu/sinkhole.py](chipsec/modules/tools/cpu/sinkhole.py)
- [chipsec/modules/tools/secureboot/te.py](chipsec/modules/tools/secureboot/te.py)
- [chipsec/modules/tools/smm/rogue_mmio_bar.py](chipsec/modules/tools/smm/rogue_mmio_bar.py)
- [chipsec/modules/tools/smm/smm_ptr.py](chipsec/modules/tools/smm/smm_ptr.py)
- [chipsec/modules/tools/uefi/blockedlist.json](chipsec/modules/tools/uefi/blockedlist.json)
- [chipsec/modules/tools/uefi/reputation.py](chipsec/modules/tools/uefi/reputation.py)
- [chipsec/modules/tools/uefi/s3script_modify.py](chipsec/modules/tools/uefi/s3script_modify.py)
- [chipsec/modules/tools/uefi/scan_blocked.py](chipsec/modules/tools/uefi/scan_blocked.py)
- [chipsec/modules/tools/uefi/scan_image.py](chipsec/modules/tools/uefi/scan_image.py)
- [chipsec/modules/tools/uefi/uefivar_fuzz.py](chipsec/modules/tools/uefi/uefivar_fuzz.py)
- [chipsec/modules/tools/vmm/cpuid_fuzz.py](chipsec/modules/tools/vmm/cpuid_fuzz.py)
- [chipsec/modules/tools/vmm/ept_finder.py](chipsec/modules/tools/vmm/ept_finder.py)
- [chipsec/modules/tools/vmm/hypercallfuzz.py](chipsec/modules/tools/vmm/hypercallfuzz.py)
- [chipsec/utilcmd/module_id_cmd.py](chipsec/utilcmd/module_id_cmd.py)
- [tests/hal/__init__.py](tests/hal/__init__.py)
- [tests/software/test_main.py](tests/software/test_main.py)

</details>



## Purpose and Scope

This section covers CHIPSEC's advanced security testing tools that actively probe system vulnerabilities through fuzzing, exploitation attempts, and invasive testing techniques. These tools go beyond passive assessment and perform potentially destructive operations to validate security controls.

For platform security assessment modules that perform read-only checks, see [Common Security Modules](#3.1). For UEFI-specific security validation modules, see [UEFI Security Modules](#3.2).

## Testing Tool Categories

CHIPSEC's security testing tools are organized into specialized categories targeting different attack surfaces:

```mermaid
graph TB
    subgraph "Security Testing Tools"
        SMM["SMM Testing Tools"]
        UEFI["UEFI Testing Tools"] 
        CPU["CPU Testing Tools"]
        VMM["VMM Testing Tools"]
        SECBOOT["Secure Boot Testing Tools"]
    end
    
    subgraph "SMM Attack Surface"
        SMM --> smm_ptr["smm_ptr<br/>SMI Handler Fuzzing"]
        SMM --> rogue_mmio["rogue_mmio_bar<br/>MMIO BAR Hijacking"]
    end
    
    subgraph "UEFI Attack Surface"
        UEFI --> uefivar_fuzz["uefivar_fuzz<br/>Variable Fuzzing"]
        UEFI --> s3script_modify["s3script_modify<br/>Boot Script Modification"]
        UEFI --> scan_image["scan_image<br/>Binary Analysis"]
        UEFI --> scan_blocked["scan_blocked<br/>Malware Detection"]
        UEFI --> reputation["reputation<br/>VirusTotal Scanning"]
    end
    
    subgraph "CPU Attack Surface"
        CPU --> sinkhole["sinkhole<br/>Memory Sinkhole Test"]
    end
    
    subgraph "VMM Attack Surface"
        VMM --> cpuid_fuzz["cpuid_fuzz<br/>CPUID Emulation Fuzzing"]
        VMM --> hypercall_fuzz["hypercallfuzz<br/>Hypercall Fuzzing"]
        VMM --> ept_finder["ept_finder<br/>EPT Analysis"]
    end
    
    subgraph "Boot Security"
        SECBOOT --> te["te<br/>TE Header Bypass"]
    end
```

Sources: [chipsec/modules/tools/smm/smm_ptr.py:1-831](), [chipsec/modules/tools/uefi/uefivar_fuzz.py:1-235](), [chipsec/modules/tools/cpu/sinkhole.py:1-126](), [chipsec/modules/tools/vmm/cpuid_fuzz.py:1-150]()

## SMM Security Testing Tools

### SMI Handler Pointer Validation Fuzzing

The `smm_ptr` module performs comprehensive fuzzing of SMI handlers to detect pointer validation vulnerabilities. This tool systematically tests SMI handlers by passing crafted pointers and monitoring memory changes.

```mermaid
graph TD
    subgraph "SMM Pointer Fuzzing Architecture"
        smm_ptr_class["smm_ptr<br/>BaseModule"]
        
        subgraph "Fuzzing Modes"
            config_mode["config<br/>Structured Testing"]
            fuzz_mode["fuzz<br/>Exhaustive Testing"] 
            fuzzmore_mode["fuzzmore<br/>2nd-order Pointers"]
            scan_mode["scan<br/>Timing Analysis"]
        end
        
        subgraph "Core Components"
            smi_fuzz_iter["smi_fuzz_iter()<br/>Single SMI Test"]
            fill_memory["fill_memory()<br/>Buffer Preparation"]
            check_memory["check_memory()<br/>Change Detection"]
            send_smi["send_smi()<br/>SMI Invocation"]
        end
        
        subgraph "Supporting Classes"
            smi_desc["smi_desc<br/>SMI Configuration"]
            scan_track["scan_track<br/>Timing Statistics"]
            smi_stats["smi_stats<br/>Performance Metrics"]
        end
    end
    
    smm_ptr_class --> config_mode
    smm_ptr_class --> fuzz_mode
    smm_ptr_class --> fuzzmore_mode
    smm_ptr_class --> scan_mode
    
    fuzz_mode --> smi_fuzz_iter
    smi_fuzz_iter --> fill_memory
    smi_fuzz_iter --> send_smi
    smi_fuzz_iter --> check_memory
    
    scan_mode --> scan_track
    scan_track --> smi_stats
    config_mode --> smi_desc
```

**Key Testing Techniques:**
- **Buffer Tampering**: Writes known patterns to allocated memory buffers and detects unauthorized modifications by SMI handlers
- **Register Fuzzing**: Systematically varies general-purpose register values passed to SMI handlers
- **Timing Analysis**: Measures SMI execution time to identify long-running code paths that may indicate exploitation
- **Second-order Pointers**: Tests SMI handlers that dereference pointers within the supplied buffer

Sources: [chipsec/modules/tools/smm/smm_ptr.py:397-831](), [chipsec/modules/tools/smm/smm_ptr.py:176-243](), [chipsec/modules/tools/smm/smm_ptr.py:517-575]()

### MMIO BAR Hijacking Testing

The `rogue_mmio_bar` module tests for SMM vulnerabilities where MMIO Base Address Registers can be maliciously relocated during SMI execution.

```mermaid
graph TD
    subgraph "MMIO BAR Hijacking Test Flow"
        rogue_mmio_bar["rogue_mmio_bar<br/>BaseModule"]
        
        subgraph "Device Discovery"
            pci_enum["PCI Device Enumeration"]
            bar_discovery["MMIO BAR Discovery"]
        end
        
        subgraph "Test Execution"
            copy_bar["copy_bar()<br/>Original Data Backup"]
            modify_bar["modify_bar()<br/>BAR Relocation"]
            smi_trigger["SMI Trigger"]
            restore_bar["restore_bar()<br/>BAR Restoration"] 
            diff_check["DIFF()<br/>Change Detection"]
        end
        
        subgraph "Memory Management"
            reloc_mmio["Relocation Address<br/>Physical Memory"]
            orig_mmio["Original MMIO<br/>Device Registers"]
        end
    end
    
    rogue_mmio_bar --> pci_enum
    pci_enum --> bar_discovery
    bar_discovery --> copy_bar
    copy_bar --> modify_bar
    modify_bar --> smi_trigger
    smi_trigger --> restore_bar
    restore_bar --> diff_check
    
    copy_bar --> reloc_mmio
    modify_bar --> orig_mmio
```

Sources: [chipsec/modules/tools/smm/rogue_mmio_bar.py:73-221](), [chipsec/modules/tools/smm/rogue_mmio_bar.py:93-139]()

## UEFI Security Testing Tools

### UEFI Variable Interface Fuzzing

The `uefivar_fuzz` module performs systematic fuzzing of the UEFI Variable interface using randomized inputs across all variable attributes.

```mermaid
graph TD
    subgraph "UEFI Variable Fuzzing Framework"
        uefivar_fuzz["uefivar_fuzz<br/>BaseModule"]
        
        subgraph "Fuzzing Targets"
            name_fuzz["Name Fuzzing<br/>string primitive"]
            guid_fuzz["GUID Fuzzing<br/>UUID generation"]
            attrib_fuzz["Attribute Fuzzing<br/>dword primitive"]
            data_fuzz["Data Fuzzing<br/>random_data primitive"]
            size_fuzz["Size Fuzzing<br/>random ranges"]
        end
        
        subgraph "Fuzzing Primitives"
            prim_string["prim.string()<br/>Bounded String"]
            prim_dword["prim.dword()<br/>32-bit Integer"]
            prim_random_data["prim.random_data()<br/>Variable Length"]
        end
        
        subgraph "UEFI Operations"
            set_variable["_uefi.set_EFI_variable()"]
            delete_variable["_uefi.delete_EFI_variable()"]
        end
    end
    
    uefivar_fuzz --> name_fuzz
    uefivar_fuzz --> guid_fuzz  
    uefivar_fuzz --> attrib_fuzz
    uefivar_fuzz --> data_fuzz
    uefivar_fuzz --> size_fuzz
    
    name_fuzz --> prim_string
    attrib_fuzz --> prim_dword
    data_fuzz --> prim_random_data
    
    name_fuzz --> set_variable
    set_variable --> delete_variable
```

Sources: [chipsec/modules/tools/uefi/uefivar_fuzz.py:78-235](), [chipsec/fuzzing/primitives.py]()

### S3 Boot Script Modification Testing

The `s3script_modify` module tests S3 resume vulnerability by modifying boot script entries to validate script protection mechanisms.

```mermaid
graph TD
    subgraph "S3 Boot Script Modification Framework"
        s3script_modify["s3script_modify<br/>BaseModule"]
        
        subgraph "Modification Operations"
            replace_op["replace_op<br/>Modify Existing"]
            add_op["add_op<br/>Insert New"]
        end
        
        subgraph "Script Entry Types"
            reg_opcodes["Register Operations<br/>PCI/MMIO/IO"]
            mem_opcodes["Memory Operations<br/>MEM_WRITE"]
            dispatch_opcodes["Dispatch Operations<br/>Code Execution"]
        end
        
        subgraph "Core Functions"
            get_bootscript["get_bootscript()<br/>Script Discovery"]
            modify_s3_reg["modify_s3_reg()<br/>Register Modification"]
            modify_s3_dispatch["modify_s3_dispatch()<br/>Dispatch Modification"]
            modify_s3_mem["modify_s3_mem()<br/>Memory Modification"]
        end
    end
    
    s3script_modify --> replace_op
    s3script_modify --> add_op
    
    replace_op --> reg_opcodes
    replace_op --> mem_opcodes
    replace_op --> dispatch_opcodes
    
    s3script_modify --> get_bootscript
    reg_opcodes --> modify_s3_reg
    mem_opcodes --> modify_s3_mem
    dispatch_opcodes --> modify_s3_dispatch
```

Sources: [chipsec/modules/tools/uefi/s3script_modify.py:137-563](), [chipsec/modules/tools/uefi/s3script_modify.py:165-202]()

### EFI Binary Analysis and Detection

CHIPSEC provides multiple tools for analyzing and detecting malicious or vulnerable EFI binaries:

**EFI Image Scanning (`scan_image`)**:
- Generates cryptographic fingerprints of all EFI executables in firmware
- Compares firmware contents against known-good lists
- Supports offline analysis of firmware images

**Blocked Binary Detection (`scan_blocked`)**:
- Scans firmware for known malicious EFI binaries
- Uses configurable rules with GUID, hash, and regex matching
- Includes exclusion rules for patched versions

**VirusTotal Integration (`reputation`)**:
- Submits EFI binary hashes to VirusTotal API
- Provides reputation-based security assessment
- Configurable detection thresholds

Sources: [chipsec/modules/tools/uefi/scan_image.py:75-202](), [chipsec/modules/tools/uefi/scan_blocked.py:69-156](), [chipsec/modules/tools/uefi/reputation.py:56-147]()

## CPU and System Security Testing Tools

### Memory Sinkhole Vulnerability Testing

The `sinkhole` module tests for the SMM memory sinkhole vulnerability by attempting to overlap Local APIC with SMRR regions.

```mermaid
graph TD
    subgraph "Memory Sinkhole Test"
        sinkhole["sinkhole<br/>BaseModule"]
        
        subgraph "Register Access"
            read_apic["IA32_APIC_BASE<br/>Current APIC Base"]
            read_smrr["IA32_SMRR_PHYSBASE<br/>SMRR Base"]
            write_apic["Write APIC Base<br/>Overlap Attempt"]
        end
        
        subgraph "Vulnerability Check"
            check_overlap["check_LAPIC_SMRR_overlap()"]
            compare_values["Compare Before/After"]
            result_eval["Vulnerability Assessment"]
        end
    end
    
    sinkhole --> read_apic
    sinkhole --> read_smrr
    sinkhole --> check_overlap
    
    check_overlap --> write_apic
    write_apic --> compare_values
    compare_values --> result_eval
```

Sources: [chipsec/modules/tools/cpu/sinkhole.py:55-126](), [chipsec/modules/tools/cpu/sinkhole.py:73-112]()

## VMM Security Testing Tools

### Hypervisor Interface Fuzzing

CHIPSEC includes specialized tools for testing virtualization security:

**CPUID Emulation Fuzzing (`cpuid_fuzz`)**:
- Systematically tests VMM CPUID emulation
- Supports sequential and random fuzzing modes
- Configurable EAX/ECX value ranges and exclusions

**Hypercall Fuzzing (`hypercallfuzz`)**:
- Tests VMM hypercall interfaces with random arguments
- Exhaustive and random fuzzing modes
- Configurable register value ranges and iteration counts

```mermaid
graph TD
    subgraph "VMM Fuzzing Architecture" 
        vmm_base["VMM Testing Base"]
        
        subgraph "CPUID Fuzzing"
            cpuid_fuzz["cpuid_fuzz<br/>BaseModule"]
            fuzz_CPUID["fuzz_CPUID()<br/>Test Execution"]
            cpuid_call["cs.cpu.cpuid()<br/>Instruction Execution"]
        end
        
        subgraph "Hypercall Fuzzing"
            hypercall_fuzz["hypercallfuzz<br/>BaseModule"]
            fuzz_hypercalls["fuzz_generic_hypercalls()"]
            hypercall_vmm["vmm.hypercall()<br/>Interface Call"]
        end
        
        subgraph "Configuration"
            random_mode["Random Mode"]
            exhaustive_mode["Exhaustive Mode"]
            param_ranges["Parameter Ranges"]
        end
    end
    
    vmm_base --> cpuid_fuzz
    vmm_base --> hypercall_fuzz
    
    cpuid_fuzz --> fuzz_CPUID
    fuzz_CPUID --> cpuid_call
    
    hypercall_fuzz --> fuzz_hypercalls  
    fuzz_hypercalls --> hypercall_vmm
    
    cpuid_fuzz --> random_mode
    hypercall_fuzz --> exhaustive_mode
```

Sources: [chipsec/modules/tools/vmm/cpuid_fuzz.py:87-150](), [chipsec/modules/tools/vmm/hypercallfuzz.py:81-181]()

### Extended Page Table Analysis

The `ept_finder` module discovers and analyzes Extended Page Tables in virtualized environments:

```mermaid
graph TD
    subgraph "EPT Analysis Framework"
        ept_finder["ept_finder<br/>BaseModule"]
        
        subgraph "Discovery Process"
            find_ept_pt["find_ept_pt()<br/>Page Table Discovery"]
            find_vmcs["find_vmcs_by_ept()<br/>VMCS Location"]
            memory_ranges["get_memory_ranges()<br/>Physical Memory"]
        end
        
        subgraph "Analysis Components"
            ept_class["c_extended_page_tables_from_file"]
            readmem["readmem()<br/>Memory Access"]
            page_analysis["Page Structure Analysis"]
        end
        
        subgraph "Output Generation"
            vmcs_dump["VMCS Binary Dump"]
            ept_config["EPT Configuration"]
            status_report["Status Report"]
        end
    end
    
    ept_finder --> find_ept_pt
    ept_finder --> find_vmcs
    ept_finder --> memory_ranges
    
    find_ept_pt --> ept_class
    ept_class --> readmem
    readmem --> page_analysis
    
    find_vmcs --> vmcs_dump
    page_analysis --> ept_config
    ept_finder --> status_report
```

Sources: [chipsec/modules/tools/vmm/ept_finder.py:74-264](), [chipsec/modules/tools/vmm/ept_finder.py:116-182]()

## Tool Execution and Safety Considerations

### Execution Framework

All security testing tools inherit from `BaseModule` and integrate with CHIPSEC's execution framework:

```mermaid
graph TD
    subgraph "Tool Execution Framework"
        BaseModule["BaseModule<br/>Common Interface"]
        
        subgraph "Execution Flow"
            is_supported["is_supported()<br/>Platform Check"]
            run_method["run()<br/>Main Execution"]
            result_handling["Result Processing"]
        end
        
        subgraph "Safety Mechanisms"
            user_confirmation["User Confirmation"]
            platform_checks["Platform Validation"]
            error_handling["Exception Handling"]
            state_restoration["State Restoration"]
        end
        
        subgraph "Output Management"
            logging["Logger Output"]
            file_dumps["File Dumps"]
            status_bits["Result Status Bits"]
        end
    end
    
    BaseModule --> is_supported
    is_supported --> user_confirmation
    user_confirmation --> run_method
    run_method --> platform_checks
    
    platform_checks --> error_handling
    error_handling --> state_restoration
    
    run_method --> logging
    run_method --> file_dumps
    run_method --> status_bits
    status_bits --> result_handling
```

### Safety and Risk Management

These testing tools perform potentially destructive operations and include several safety mechanisms:

**User Confirmation**: Tools like `uefivar_fuzz` and `te` require explicit user confirmation before execution.

**Platform Validation**: Each tool validates platform compatibility through `is_supported()` methods.

**State Restoration**: Tools like `rogue_mmio_bar` and `sinkhole` restore original hardware state after testing.

**Exception Handling**: Comprehensive error handling prevents system crashes during testing.

**Result Classification**: Tools use standardized result codes (PASSED, FAILED, WARNING, etc.) to indicate test outcomes and system state.

Sources: [chipsec/modules/tools/uefi/uefivar_fuzz.py:103-106](), [chipsec/modules/tools/secureboot/te.py:459-482](), [chipsec/modules/tools/smm/rogue_mmio_bar.py:147-166]()

---

# Page: Hardware Access and Utilities

# Hardware Access and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/cfg/8086/apl.xml](chipsec/cfg/8086/apl.xml)
- [chipsec/cfg/8086/bdw.xml](chipsec/cfg/8086/bdw.xml)
- [chipsec/cfg/8086/cfl.xml](chipsec/cfg/8086/cfl.xml)
- [chipsec/cfg/8086/cml.xml](chipsec/cfg/8086/cml.xml)
- [chipsec/cfg/8086/dnv.xml](chipsec/cfg/8086/dnv.xml)
- [chipsec/cfg/8086/glk.xml](chipsec/cfg/8086/glk.xml)
- [chipsec/cfg/8086/hsw.xml](chipsec/cfg/8086/hsw.xml)
- [chipsec/cfg/8086/icl.xml](chipsec/cfg/8086/icl.xml)
- [chipsec/cfg/8086/kbl.xml](chipsec/cfg/8086/kbl.xml)
- [chipsec/cfg/8086/skl.xml](chipsec/cfg/8086/skl.xml)
- [chipsec/cfg/8086/whl.xml](chipsec/cfg/8086/whl.xml)
- [chipsec/utilcmd/cmos_cmd.py](chipsec/utilcmd/cmos_cmd.py)
- [chipsec/utilcmd/config_cmd.py](chipsec/utilcmd/config_cmd.py)
- [chipsec/utilcmd/ec_cmd.py](chipsec/utilcmd/ec_cmd.py)
- [chipsec/utilcmd/igd_cmd.py](chipsec/utilcmd/igd_cmd.py)
- [chipsec/utilcmd/io_cmd.py](chipsec/utilcmd/io_cmd.py)
- [chipsec/utilcmd/mem_cmd.py](chipsec/utilcmd/mem_cmd.py)
- [chipsec/utilcmd/mmcfg_base_cmd.py](chipsec/utilcmd/mmcfg_base_cmd.py)
- [chipsec/utilcmd/mmio_cmd.py](chipsec/utilcmd/mmio_cmd.py)
- [chipsec/utilcmd/msr_cmd.py](chipsec/utilcmd/msr_cmd.py)
- [chipsec/utilcmd/reg_cmd.py](chipsec/utilcmd/reg_cmd.py)
- [chipsec/utilcmd/spidesc_cmd.py](chipsec/utilcmd/spidesc_cmd.py)
- [tests/modules/test_cpu_info.py](tests/modules/test_cpu_info.py)
- [tests/software/test_reg.py](tests/software/test_reg.py)

</details>



This section covers CHIPSEC's direct hardware interaction utilities and platform configuration system. These tools provide low-level access to hardware components including memory, MMIO registers, I/O ports, MSRs, and specialized hardware interfaces. The utilities enable security researchers and system developers to inspect, modify, and test hardware configurations for security assessment and debugging purposes.

For security assessment modules that use these utilities, see [Security Assessment Modules](#3). For the underlying hardware abstraction layer implementation, see [Hardware Abstraction Layer](#2.2).

## Hardware Access Command Architecture

CHIPSEC provides a comprehensive set of command-line utilities for direct hardware access through the `chipsec_util` tool. Each utility implements a standardized command interface and leverages the underlying hardware abstraction layer.

```mermaid
graph TD
    CLI["chipsec_util CLI"]
    
    subgraph "Hardware Access Commands"
        MEM["MemCommand<br/>mem_cmd.py"]
        MMIO["MMIOCommand<br/>mmio_cmd.py"]
        IO["PortIOCommand<br/>io_cmd.py"]
        MSR["MSRCommand<br/>msr_cmd.py"]
        REG["RegisterCommand<br/>reg_cmd.py"]
        EC["ECCommand<br/>ec_cmd.py"]
        CMOS["CMOSCommand<br/>cmos_cmd.py"]
        IGD["IgdCommand<br/>igd_cmd.py"]
        CONFIG["CONFIGCommand<br/>config_cmd.py"]
    end
    
    subgraph "Hardware Abstraction Layer"
        MEMHAL["cs.mem<br/>Physical Memory"]
        MMIOHAL["cs.mmio<br/>MMIO Access"]
        IOHAL["cs.io<br/>Port I/O"]
        MSRHAL["cs.msr<br/>MSR Access"]
        REGHAL["cs.register<br/>Register Access"]
        ECHAL["cs.ec<br/>EC Interface"]
        CMOSHAL["CMOS HAL"]
        IGDHAL["cs.igd<br/>IGD Interface"]
    end
    
    CLI --> MEM
    CLI --> MMIO
    CLI --> IO
    CLI --> MSR
    CLI --> REG
    CLI --> EC
    CLI --> CMOS
    CLI --> IGD
    CLI --> CONFIG
    
    MEM --> MEMHAL
    MMIO --> MMIOHAL
    IO --> IOHAL
    MSR --> MSRHAL
    REG --> REGHAL
    EC --> ECHAL
    CMOS --> CMOSHAL
    IGD --> IGDHAL
    CONFIG --> REGHAL
```

Sources: [chipsec/utilcmd/mem_cmd.py](), [chipsec/utilcmd/mmio_cmd.py](), [chipsec/utilcmd/io_cmd.py](), [chipsec/utilcmd/msr_cmd.py](), [chipsec/utilcmd/reg_cmd.py](), [chipsec/utilcmd/ec_cmd.py](), [chipsec/utilcmd/cmos_cmd.py](), [chipsec/utilcmd/igd_cmd.py](), [chipsec/utilcmd/config_cmd.py]()

## Command Interface Design

All hardware access commands follow a consistent design pattern using the `BaseCommand` class and `ArgumentParser` for command-line interface standardization.

### Base Command Structure

| Command Class | Module | Primary Function | Requirements |
|---------------|--------|------------------|-------------|
| `MemCommand` | `mem_cmd.py` | Physical memory access | `toLoad.Driver` |
| `MMIOCommand` | `mmio_cmd.py` | Memory-mapped I/O access | `toLoad.All` |
| `PortIOCommand` | `io_cmd.py` | Port I/O access | `toLoad.All` |
| `MSRCommand` | `msr_cmd.py` | Model-specific register access | `toLoad.Driver` |
| `RegisterCommand` | `reg_cmd.py` | Platform register access | `toLoad.All` |
| `ECCommand` | `ec_cmd.py` | Embedded controller access | `toLoad.Driver` |
| `CMOSCommand` | `cmos_cmd.py` | CMOS memory access | `toLoad.Driver` |

### Memory Access Commands

The `MemCommand` class provides comprehensive physical memory access capabilities:

```mermaid
graph LR
    subgraph "MemCommand Operations"
        READ["read<br/>Read buffer"]
        READVAL["readval<br/>Read value"]
        WRITE["write<br/>Write buffer"]
        WRITEVAL["writeval<br/>Write value"]
        ALLOCATE["allocate<br/>Allocate memory"]
        PAGEDUMP["pagedump<br/>Dump pages"]
        SEARCH["search<br/>Search pattern"]
    end
    
    subgraph "Memory HAL Methods"
        READPHYS["read_physical_mem()"]
        READBYTE["read_physical_mem_byte()"]
        READWORD["read_physical_mem_word()"]
        READDWORD["read_physical_mem_dword()"]
        WRITEPHYS["write_physical_mem()"]
        WRITEBYTE["write_physical_mem_byte()"]
        WRITEWORD["write_physical_mem_word()"]
        WRITEDWORD["write_physical_mem_dword()"]
        ALLOC["alloc_physical_mem()"]
    end
    
    READ --> READPHYS
    READVAL --> READBYTE
    READVAL --> READWORD
    READVAL --> READDWORD
    WRITE --> WRITEPHYS
    WRITEVAL --> WRITEBYTE
    WRITEVAL --> WRITEWORD
    WRITEVAL --> WRITEDWORD
    ALLOCATE --> ALLOC
    PAGEDUMP --> READPHYS
    SEARCH --> READPHYS
```

Sources: [chipsec/utilcmd/mem_cmd.py:57-212]()

### MMIO Access Commands

The `MMIOCommand` class provides memory-mapped I/O access with both named BAR and absolute address modes:

- `list` - Enumerate available MMIO BARs
- `dump <bar_name>` - Dump MMIO region contents
- `dump-abs <base_address>` - Dump absolute MMIO region
- `read <bar_name> <offset> <width>` - Read MMIO register
- `read-abs <base_address> <offset> <width>` - Read absolute MMIO register
- `write <bar_name> <offset> <width> <value>` - Write MMIO register
- `write-abs <base_address> <offset> <width> <value>` - Write absolute MMIO register

Sources: [chipsec/utilcmd/mmio_cmd.py:51-173]()

### Register Access Commands

The `RegisterCommand` class provides high-level register access using platform-specific register definitions:

- `read <reg_name> [field_name]` - Read register or field
- `read_field <reg_name> <field_name>` - Read specific field
- `write <reg_name> <value>` - Write register value
- `write_field <reg_name> <field_name> <value>` - Write field value
- `get_control <control_name>` - Get control state
- `set_control <control_name> <value>` - Set control state

Sources: [chipsec/utilcmd/reg_cmd.py:42-125]()

## Platform Configuration System

CHIPSEC uses XML-based platform configuration files to define hardware registers, memory-mapped regions, and platform-specific settings. This configuration system enables CHIPSEC to work across different Intel platforms.

### Configuration File Structure

```mermaid
graph TD
    subgraph "Platform XML Configuration"
        INFO["info<br/>Platform Detection"]
        PCI["pci<br/>PCI Device Definitions"]
        MMIO["mmio<br/>MMIO BAR Definitions"]
        IO["io<br/>I/O BAR Definitions"]
        MEM["memory<br/>Memory Range Definitions"]
        REGS["registers<br/>Register Definitions"]
        CONTROLS["controls<br/>Control Definitions"]
    end
    
    subgraph "Register Types"
        PCICFG["pcicfg<br/>PCI Configuration"]
        MMCFG["mmcfg<br/>MMIO Configuration"]
        MMIOREG["mmio<br/>MMIO Register"]
        IOBAR["iobar<br/>I/O BAR Register"]
        MSR["msr<br/>Model Specific Register"]
        MSGBUS["mm_msgbus<br/>Message Bus"]
    end
    
    subgraph "Field Definitions"
        FIELD["field<br/>Register Field"]
        BIT["bit<br/>Bit Position"]
        SIZE["size<br/>Field Size"]
        DESC["desc<br/>Description"]
    end
    
    REGS --> PCICFG
    REGS --> MMCFG
    REGS --> MMIOREG
    REGS --> IOBAR
    REGS --> MSR
    REGS --> MSGBUS
    
    PCICFG --> FIELD
    MMIOREG --> FIELD
    IOBAR --> FIELD
    MSR --> FIELD
    
    FIELD --> BIT
    FIELD --> SIZE
    FIELD --> DESC
```

Sources: [chipsec/cfg/8086/apl.xml:1-423](), [chipsec/cfg/8086/glk.xml:1-340]()

### Platform Detection and Information

Platform configuration files include detection information to identify compatible hardware:

| Platform | Family | Detection Value | Example SKUs |
|----------|--------|-----------------|--------------|
| Apollo Lake (APL) | atom | 0x506c8, 0x506c9, 0x506ca | 0x5AF0 |
| Gemini Lake (GLK) | atom | 0x706a0-0x706af | 0x3180, 0x31F0 |
| Comet Lake (CML) | core | 0xA0652, 0xA0653, 0xA0655 | 0x3E20, 0x9B33 |
| Denverton (DNV) | atom | 0x506f0, 0x506f1 | 0x1980, 0x1993 |

Sources: [chipsec/cfg/8086/apl.xml:13-15](), [chipsec/cfg/8086/glk.xml:12-15](), [chipsec/cfg/8086/cml.xml:10-26](), [chipsec/cfg/8086/dnv.xml:12-17]()

### Register Definition Examples

#### PCI Configuration Registers

PCI configuration space registers are defined with bus, device, function, and offset information:

```xml
<register name="BC" type="pcicfg" bus="0" dev="0x0D" fun="2" offset="0xDC" size="4" desc="BIOS Control Register (BCR)">
  <field name="BIOSWE"  bit="0"  size="1" desc="BIOS Write Enable"/>
  <field name="BLE"     bit="1"  size="1" desc="BIOS Lock Enable"/>
  <field name="SMM_BWP" bit="5"  size="1" desc="SMM BIOS Write Protect"/>
  <field name="BILD"    bit="7"  size="1" desc="BIOS Interface Lock Down"/>
</register>
```

Sources: [chipsec/cfg/8086/apl.xml:111-119]()

#### MMIO Registers

MMIO registers are defined relative to named BARs with offset and field information:

```xml
<register name="HSFS" type="mmio" bar="SPIBAR" offset="0x4" size="4" desc="HW sequencing flash status">
  <field name="FDONE"   bit="0"  size="1" desc="Flash Cycle Done"/>
  <field name="SCIP"    bit="5"  size="1" desc="SPI cycle in progress"/>
  <field name="FLOCKDN" bit="15" size="1" desc="Flash Configuration Lock-Down"/>
</register>
```

Sources: [chipsec/cfg/8086/apl.xml:130-145]()

#### Model Specific Registers

MSR definitions specify the MSR address and field layout:

```xml
<register name="MSR_SMM_FEATURE_CONTROL" type="msr" msr="0x4E0" desc="Enhanced SMM Feature Control">
  <field name="LOCK"            bit="0" size="1"  desc="Lock bit" />
  <field name="SMM_CODE_CHK_EN" bit="2" size="1"  desc="Prevents SMM from executing code outside the ranges defined by the SMRR" />
</register>
```

Sources: [chipsec/cfg/8086/apl.xml:399-403]()

### MMIO BAR Definitions

MMIO BARs define memory-mapped regions that can be accessed by register operations:

| BAR Name | Description | Size | Address Source |
|----------|-------------|------|----------------|
| `SPIBAR` | SPI Controller Register Range | 0x200 | PCI BAR |
| `GTTMMADR` | Graphics Translation Table Range | Variable | PCI BAR |
| `PWRMBASE` | Power Management Register Range | 0x2000 | Fixed Address |
| `SBREGBAR` | Sideband Register Access BAR | 0x1000000 | Fixed Address |

Sources: [chipsec/cfg/8086/apl.xml:36-41]()

### Control Definitions

Controls provide high-level abstractions for security-relevant hardware settings:

```xml
<controls>
  <control name="BiosInterfaceLockDown"  register="BC"    field="BILD"    desc="BIOS Interface Lock-Down"/>
  <control name="SpiWriteStatusDis"      register="HSFS"  field="WRSDIS"  desc="Write Status Disable"/>
  <control name="TopSwapStatus"          register="BC"    field="TSS"     desc="Top Swap Status"/>
  <control name="SMILock"                register="GEN_PMCON_2"  field="SMI_LOCK"  desc="SMI Global Configuration Lock"/>
</controls>
```

Sources: [chipsec/cfg/8086/apl.xml:416-421]()

## Configuration Inspection Utilities

### Config Command

The `CONFIGCommand` provides inspection capabilities for loaded platform configuration:

- `show ALL` - Display all configuration categories
- `show REGISTERS` - Display register definitions
- `show MMIO_BARS` - Display MMIO BAR definitions
- `show CONTROLS` - Display control definitions
- `show <category> <name>` - Display specific configuration item

Sources: [chipsec/utilcmd/config_cmd.py:37-149]()

### MMCFG Base Command

The `MMCfgBaseCommand` displays PCIe memory-mapped configuration base addresses:

```python
def run(self) -> None:
    _mmio = mmio.MMIO(self.cs)
    pciexbarlist = _mmio.get_MMCFG_base_addresses()
    for pciexbar in pciexbarlist:
        self.logger.log(f'[CHIPSEC] Memory Mapped Config Base: 0x{pciexbar[0]:016X}')
        self.logger.log(f'[CHIPSEC] Memory Mapped Config Size: 0x{pciexbar[1]:016X}')
```

Sources: [chipsec/utilcmd/mmcfg_base_cmd.py:47-54]()

## Specialized Hardware Interfaces

### Embedded Controller Access

The `ECCommand` provides access to embedded controller memory and commands:

- `dump [size]` - Dump EC memory
- `command <cmd>` - Send EC command
- `read <offset> [size]` - Read EC memory
- `write <offset> <value>` - Write EC memory
- `index [offset]` - Access EC index I/O

Sources: [chipsec/utilcmd/ec_cmd.py:47-131]()

### Graphics DMA Access

The `IgdCommand` enables DMA operations through the integrated graphics device:

- `dmaread <address> [width] [file]` - Read memory via IGD DMA
- `dmawrite <address> <size> <data>` - Write memory via IGD DMA

Sources: [chipsec/utilcmd/igd_cmd.py:44-106]()

### SPI Descriptor Parsing

The `SPIDescCommand` parses SPI flash descriptor files:

```python
def run(self):
    self.logger.log("[CHIPSEC] Parsing SPI Flash Descriptor from file '{}'\n".format(self.fd_file))
    fd = read_file(self.fd_file)
    if fd:
        parse_spi_flash_descriptor(self.cs, fd)
```

Sources: [chipsec/utilcmd/spidesc_cmd.py:46-52]()

---

# Page: Hardware Access Commands

# Hardware Access Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/utilcmd/cmos_cmd.py](chipsec/utilcmd/cmos_cmd.py)
- [chipsec/utilcmd/config_cmd.py](chipsec/utilcmd/config_cmd.py)
- [chipsec/utilcmd/ec_cmd.py](chipsec/utilcmd/ec_cmd.py)
- [chipsec/utilcmd/igd_cmd.py](chipsec/utilcmd/igd_cmd.py)
- [chipsec/utilcmd/io_cmd.py](chipsec/utilcmd/io_cmd.py)
- [chipsec/utilcmd/mem_cmd.py](chipsec/utilcmd/mem_cmd.py)
- [chipsec/utilcmd/mmcfg_base_cmd.py](chipsec/utilcmd/mmcfg_base_cmd.py)
- [chipsec/utilcmd/mmio_cmd.py](chipsec/utilcmd/mmio_cmd.py)
- [chipsec/utilcmd/msr_cmd.py](chipsec/utilcmd/msr_cmd.py)
- [chipsec/utilcmd/reg_cmd.py](chipsec/utilcmd/reg_cmd.py)
- [chipsec/utilcmd/spidesc_cmd.py](chipsec/utilcmd/spidesc_cmd.py)
- [tests/modules/test_cpu_info.py](tests/modules/test_cpu_info.py)
- [tests/software/test_reg.py](tests/software/test_reg.py)

</details>



This document covers CHIPSEC's hardware access command utilities, which provide direct command-line access to platform hardware components through `chipsec_util`. These commands enable low-level hardware interaction for security assessment, debugging, and platform analysis.

For information about the security assessment modules that use these commands, see [Security Assessment Modules](#3). For details about the underlying hardware abstraction layer, see [Hardware Abstraction Layer](#2.2).

## Overview

The hardware access commands in CHIPSEC provide a unified command-line interface for interacting with various hardware components on Intel platforms. These utilities are implemented as command classes that extend the `BaseCommand` class and provide standardized access to memory, registers, I/O ports, and other hardware interfaces.

The commands are organized into distinct categories based on the hardware interface they target:

| Command Category | Hardware Interface | Primary Use Cases |
|------------------|-------------------|-------------------|
| Memory Commands | Physical Memory | Memory analysis, DMA testing |
| Register Commands | Platform Registers | Configuration analysis, debugging |
| I/O Commands | Port I/O | Legacy device interaction |
| MMIO Commands | Memory-Mapped I/O | Device register access |
| MSR Commands | Model Specific Registers | CPU feature analysis |
| EC Commands | Embedded Controller | Power management analysis |
| CMOS Commands | CMOS Memory | BIOS configuration analysis |

## Command Architecture

### Command Class Hierarchy

The hardware access commands follow a consistent architectural pattern where each command category is implemented as a class that inherits from `BaseCommand`:

```mermaid
graph TD
    BaseCommand["BaseCommand<br/>(Base Class)"]
    
    MemCommand["MemCommand<br/>Physical Memory Access"]
    MMIOCommand["MMIOCommand<br/>Memory-Mapped I/O"]
    PortIOCommand["PortIOCommand<br/>Port I/O Access"]
    MSRCommand["MSRCommand<br/>Model Specific Registers"]
    ECCommand["ECCommand<br/>Embedded Controller"]
    CMOSCommand["CMOSCommand<br/>CMOS Memory"]
    RegisterCommand["RegisterCommand<br/>Platform Registers"]
    CONFIGCommand["CONFIGCommand<br/>Configuration Display"]
    IgdCommand["IgdCommand<br/>Graphics DMA"]
    MMCfgBaseCommand["MMCfgBaseCommand<br/>PCIe MMCFG Base"]
    SPIDescCommand["SPIDescCommand<br/>SPI Descriptor"]
    
    BaseCommand --> MemCommand
    BaseCommand --> MMIOCommand
    BaseCommand --> PortIOCommand
    BaseCommand --> MSRCommand
    BaseCommand --> ECCommand
    BaseCommand --> CMOSCommand
    BaseCommand --> RegisterCommand
    BaseCommand --> CONFIGCommand
    BaseCommand --> IgdCommand
    BaseCommand --> MMCfgBaseCommand
    BaseCommand --> SPIDescCommand
```

Sources: [chipsec/utilcmd/mem_cmd.py:57](), [chipsec/utilcmd/mmio_cmd.py:51](), [chipsec/utilcmd/io_cmd.py:43](), [chipsec/utilcmd/msr_cmd.py:39](), [chipsec/utilcmd/ec_cmd.py:47](), [chipsec/utilcmd/cmos_cmd.py:38](), [chipsec/utilcmd/reg_cmd.py:42](), [chipsec/utilcmd/config_cmd.py:37](), [chipsec/utilcmd/igd_cmd.py:44](), [chipsec/utilcmd/mmcfg_base_cmd.py:39](), [chipsec/utilcmd/spidesc_cmd.py:35]()

### Hardware Access Flow

The command execution flow follows a standardized pattern from user input to hardware interaction:

```mermaid
graph TD
    User["User Input<br/>chipsec_util command"]
    Parser["ArgumentParser<br/>parse_arguments()"]
    Command["Command Class<br/>BaseCommand subclass"]
    Setup["Hardware Setup<br/>set_up()"]
    HAL["Hardware Abstraction Layer"]
    OSHelper["OS Helper Layer"]
    Driver["Kernel Driver"]
    Hardware["Platform Hardware"]
    
    User --> Parser
    Parser --> Command
    Command --> Setup
    Setup --> HAL
    HAL --> OSHelper
    OSHelper --> Driver
    Driver --> Hardware
    
    subgraph "Command Requirements"
        ReqNil["toLoad.Nil<br/>No requirements"]
        ReqDriver["toLoad.Driver<br/>Kernel driver needed"]
        ReqAll["toLoad.All<br/>Full platform support"]
    end
    
    Command --> ReqNil
    Command --> ReqDriver
    Command --> ReqAll
```

Sources: [chipsec/utilcmd/mem_cmd.py:59-60](), [chipsec/utilcmd/mmio_cmd.py:53-54](), [chipsec/utilcmd/io_cmd.py:45-46](), [chipsec/utilcmd/msr_cmd.py:41-42]()

## Physical Memory Commands

The `MemCommand` class provides direct access to physical memory through various operations including read, write, allocation, and search capabilities.

### Memory Operation Types

```mermaid
graph LR
    subgraph "Memory Operations"
        Read["mem read<br/>Read buffer from memory"]
        ReadVal["mem readval<br/>Read single value"]
        Write["mem write<br/>Write buffer to memory"]
        WriteVal["mem writeval<br/>Write single value"]
        Allocate["mem allocate<br/>Allocate physical memory"]
        PageDump["mem pagedump<br/>Dump memory pages"]
        Search["mem search<br/>Search for patterns"]
    end
    
    subgraph "Data Widths"
        Byte["byte (1 byte)"]
        Word["word (2 bytes)"]
        Dword["dword (4 bytes)"]
    end
    
    subgraph "HAL Interface"
        MemHAL["cs.mem.read_physical_mem()"]
        MemHALByte["cs.mem.read_physical_mem_byte()"]
        MemHALWord["cs.mem.read_physical_mem_word()"]
        MemHALDword["cs.mem.read_physical_mem_dword()"]
    end
    
    ReadVal --> Byte
    ReadVal --> Word
    ReadVal --> Dword
    
    Byte --> MemHALByte
    Word --> MemHALWord
    Dword --> MemHALDword
    Read --> MemHAL
```

Sources: [chipsec/utilcmd/mem_cmd.py:66-103](), [chipsec/utilcmd/mem_cmd.py:152-172](), [chipsec/utilcmd/mem_cmd.py:193-209]()

### Memory Command Examples

| Command | Description | Usage |
|---------|-------------|-------|
| `read` | Read buffer from physical address | `chipsec_util mem read 0x41E 0x20 buffer.bin` |
| `readval` | Read single value | `chipsec_util mem readval 0xFED40000 dword` |
| `write` | Write buffer to physical address | `chipsec_util mem write 0x100000000 0x1000 buffer.bin` |
| `writeval` | Write single value | `chipsec_util mem writeval 0xA0000 dword 0x9090CCCC` |
| `allocate` | Allocate physical memory | `chipsec_util mem allocate 0x1000` |
| `pagedump` | Dump memory pages to files | `chipsec_util mem pagedump 0xFED00000 0x100000` |
| `search` | Search for patterns | `chipsec_util mem search 0xF0000 0x10000 _SM_` |

Sources: [chipsec/utilcmd/mem_cmd.py:32-42]()

## Memory-Mapped I/O Commands

The `MMIOCommand` class provides access to Memory-Mapped I/O regions through both named MMIO BARs and absolute addresses.

### MMIO Access Methods

```mermaid
graph TD
    subgraph "MMIO Access Types"
        BarAccess["BAR-based Access<br/>Named MMIO regions"]
        AbsAccess["Absolute Access<br/>Direct address access"]
    end
    
    subgraph "MMIO Operations"
        List["mmio list<br/>List available BARs"]
        Dump["mmio dump<br/>Dump BAR contents"]
        DumpAbs["mmio dump-abs<br/>Dump absolute region"]
        Read["mmio read<br/>Read from BAR"]
        ReadAbs["mmio read-abs<br/>Read from address"]
        Write["mmio write<br/>Write to BAR"]
        WriteAbs["mmio write-abs<br/>Write to address"]
    end
    
    subgraph "HAL Interface"
        MMIOHAL["mmio.MMIO(cs)"]
        ListBars["list_MMIO_BARs()"]
        ReadBar["read_MMIO_BAR_reg()"]
        WriteBar["write_MMIO_BAR_reg()"]
        ReadReg["read_MMIO_reg_dword()"]
        WriteReg["write_MMIO_reg_dword()"]
    end
    
    BarAccess --> List
    BarAccess --> Dump
    BarAccess --> Read
    BarAccess --> Write
    
    AbsAccess --> DumpAbs
    AbsAccess --> ReadAbs
    AbsAccess --> WriteAbs
    
    List --> ListBars
    Read --> ReadBar
    Write --> WriteBar
    ReadAbs --> ReadReg
    WriteAbs --> WriteReg
    
    MMIOHAL --> ListBars
    MMIOHAL --> ReadBar
    MMIOHAL --> WriteBar
    MMIOHAL --> ReadReg
    MMIOHAL --> WriteReg
```

Sources: [chipsec/utilcmd/mmio_cmd.py:113-114](), [chipsec/utilcmd/mmio_cmd.py:116-117](), [chipsec/utilcmd/mmio_cmd.py:138-141](), [chipsec/utilcmd/mmio_cmd.py:155-158]()

## Port I/O Commands

The `PortIOCommand` class provides access to legacy I/O port space through direct port read and write operations.

### I/O Port Operations

```mermaid
graph LR
    subgraph "I/O Operations"
        IOList["io list<br/>List I/O BARs"]
        IORead["io read<br/>Read from port"]
        IOWrite["io write<br/>Write to port"]
    end
    
    subgraph "Data Widths"
        IOByte["1 byte"]
        IOWord["2 bytes"]
        IODword["4 bytes"]
    end
    
    subgraph "HAL Interface"
        IOHelper["cs.io"]
        ReadByte["read_port_byte()"]
        ReadWord["read_port_word()"]
        ReadDword["read_port_dword()"]
        WriteByte["write_port_byte()"]
        WriteWord["write_port_word()"]
        WriteDword["write_port_dword()"]
    end
    
    IORead --> IOByte
    IORead --> IOWord
    IORead --> IODword
    
    IOWrite --> IOByte
    IOWrite --> IOWord
    IOWrite --> IODword
    
    IOByte --> ReadByte
    IOByte --> WriteByte
    IOWord --> ReadWord
    IOWord --> WriteWord
    IODword --> ReadDword
    IODword --> WriteDword
    
    IOHelper --> ReadByte
    IOHelper --> WriteByte
    IOHelper --> ReadWord
    IOHelper --> WriteWord
    IOHelper --> ReadDword
    IOHelper --> WriteDword
```

Sources: [chipsec/utilcmd/io_cmd.py:77-88](), [chipsec/utilcmd/io_cmd.py:90-102](), [chipsec/utilcmd/io_cmd.py:71-72]()

## Register Access Commands

The `RegisterCommand` class provides high-level access to platform registers through the register abstraction layer, supporting both individual register access and control operations.

### Register Command Types

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `read` | Read register value | `chipsec_util reg read SMBUS_VID` |
| `read_field` | Read specific field | `chipsec_util reg read_field HSFC FGO` |
| `write` | Write register value | `chipsec_util reg write SMBUS_VID 0x8088` |
| `write_field` | Write specific field | `chipsec_util reg write_field BC BLE 0x1` |
| `get_control` | Get control state | `chipsec_util reg get_control BiosWriteEnable` |
| `set_control` | Set control state | `chipsec_util reg set_control BiosLockEnable 0x1` |

Sources: [chipsec/utilcmd/reg_cmd.py:28-35](), [chipsec/utilcmd/reg_cmd.py:83-90](), [chipsec/utilcmd/reg_cmd.py:110-122]()

## Model Specific Register Commands

The `MSRCommand` class provides access to CPU Model Specific Registers across all processor threads or specific threads.

### MSR Access Patterns

```mermaid
graph TD
    subgraph "MSR Command Modes"
        ReadAll["Read from all threads<br/>msr 0x3A"]
        ReadOne["Read from one thread<br/>msr 0x3A 0x0"]
        WriteAll["Write to all threads<br/>msr 0x8B 0x0 0x0"]
        WriteOne["Write to one thread<br/>msr 0x8B 0x0 0x0 0x0"]
    end
    
    subgraph "HAL Interface"
        MSRHelper["cs.msr"]
        GetThreads["get_cpu_thread_count()"]
        ReadMSR["read_msr(tid, msr_addr)"]
        WriteMSR["write_msr(tid, msr_addr, eax, edx)"]
    end
    
    ReadAll --> GetThreads
    ReadAll --> ReadMSR
    ReadOne --> ReadMSR
    WriteAll --> GetThreads
    WriteAll --> WriteMSR
    WriteOne --> WriteMSR
    
    MSRHelper --> GetThreads
    MSRHelper --> ReadMSR
    MSRHelper --> WriteMSR
```

Sources: [chipsec/utilcmd/msr_cmd.py:52-74](), [chipsec/utilcmd/msr_cmd.py:54-57](), [chipsec/utilcmd/msr_cmd.py:68-70]()

## Embedded Controller Commands

The `ECCommand` class provides access to the Embedded Controller for power management and system control analysis.

### EC Operation Types

| Command | Description | Usage |
|---------|-------------|-------|
| `dump` | Dump EC memory | `chipsec_util ec dump [size]` |
| `command` | Send EC command | `chipsec_util ec command 0x001` |
| `read` | Read EC memory | `chipsec_util ec read 0x2F [size]` |
| `write` | Write EC memory | `chipsec_util ec write 0x2F 0x00` |
| `index` | Index I/O access | `chipsec_util ec index [offset]` |

Sources: [chipsec/utilcmd/ec_cmd.py:23-35](), [chipsec/utilcmd/ec_cmd.py:87-88](), [chipsec/utilcmd/ec_cmd.py:101-127]()

## CMOS Commands

The `CMOSCommand` class provides access to CMOS memory for BIOS configuration analysis.

### CMOS Access Methods

```mermaid
graph LR
    subgraph "CMOS Operations"
        CMOSDump["cmos dump<br/>Dump all CMOS"]
        CMOSReadL["cmos readl<br/>Read low byte"]
        CMOSWriteL["cmos writel<br/>Write low byte"]
        CMOSReadH["cmos readh<br/>Read high byte"]
        CMOSWriteH["cmos writeh<br/>Write high byte"]
    end
    
    subgraph "HAL Interface"
        CMOSHelper["CMOS(cs)"]
        Dump["dump()"]
        ReadLow["read_cmos_low()"]
        WriteLow["write_cmos_low()"]
        ReadHigh["read_cmos_high()"]
        WriteHigh["write_cmos_high()"]
    end
    
    CMOSDump --> Dump
    CMOSReadL --> ReadLow
    CMOSWriteL --> WriteLow
    CMOSReadH --> ReadHigh
    CMOSWriteH --> WriteHigh
    
    CMOSHelper --> Dump
    CMOSHelper --> ReadLow
    CMOSHelper --> WriteLow
    CMOSHelper --> ReadHigh
    CMOSHelper --> WriteHigh
```

Sources: [chipsec/utilcmd/cmos_cmd.py:72-73](), [chipsec/utilcmd/cmos_cmd.py:75-93]()

## Platform Configuration Commands

The `CONFIGCommand` class provides visibility into the platform configuration system, displaying the XML-defined hardware mappings and register definitions.

### Configuration Categories

```mermaid
graph TD
    subgraph "Configuration Types"
        ConfigPCI["CONFIG_PCI<br/>PCI Device Mappings"]
        Registers["REGISTERS<br/>Register Definitions"]
        MMIOBars["MMIO_BARS<br/>MMIO BAR Mappings"]
        IOBars["IO_BARS<br/>I/O BAR Mappings"]
        MemRanges["MEMORY_RANGES<br/>Memory Range Definitions"]
        Controls["CONTROLS<br/>Control Definitions"]
        Bus["BUS<br/>Bus Definitions"]
        Locks["LOCKS<br/>Lock Definitions"]
    end
    
    subgraph "Access Methods"
        ShowAll["config show ALL<br/>Show all configurations"]
        ShowSpecific["config show REGISTERS BC<br/>Show specific items"]
    end
    
    subgraph "HAL Interface"
        ChipsetCfg["cs.Cfg"]
        ConfigPCIAttr["cs.Cfg.CONFIG_PCI"]
        RegistersAttr["cs.Cfg.REGISTERS"]
        MMIOBarsAttr["cs.Cfg.MMIO_BARS"]
        IOBarsAttr["cs.Cfg.IO_BARS"]
    end
    
    ShowAll --> ConfigPCI
    ShowAll --> Registers
    ShowAll --> MMIOBars
    ShowAll --> IOBars
    ShowAll --> MemRanges
    ShowAll --> Controls
    ShowAll --> Bus
    ShowAll --> Locks
    
    ConfigPCI --> ConfigPCIAttr
    Registers --> RegistersAttr
    MMIOBars --> MMIOBarsAttr
    IOBars --> IOBarsAttr
    
    ChipsetCfg --> ConfigPCIAttr
    ChipsetCfg --> RegistersAttr
    ChipsetCfg --> MMIOBarsAttr
    ChipsetCfg --> IOBarsAttr
```

Sources: [chipsec/utilcmd/config_cmd.py:55-82](), [chipsec/utilcmd/config_cmd.py:49](), [chipsec/utilcmd/config_cmd.py:61]()

## Specialized Commands

### Graphics DMA Commands

The `IgdCommand` class provides DMA access through the Integrated Graphics Device for advanced memory access scenarios.

| Command | Description | Usage |
|---------|-------------|-------|
| `dmaread` | Read via IGD DMA | `chipsec_util igd dmaread 0x20000000 4` |
| `dmawrite` | Write via IGD DMA | `chipsec_util igd dmawrite 0x2217F1000 0x4 deadbeef` |

Sources: [chipsec/utilcmd/igd_cmd.py:53-63](), [chipsec/utilcmd/igd_cmd.py:67-95]()

### PCIe MMCFG Base Commands

The `MMCfgBaseCommand` displays PCIe Memory Mapped Configuration space base addresses and sizes.

Sources: [chipsec/utilcmd/mmcfg_base_cmd.py:47-53]()

### SPI Descriptor Commands

The `SPIDescCommand` parses SPI Flash Descriptor files to analyze flash region configurations.

Sources: [chipsec/utilcmd/spidesc_cmd.py:46-51]()

## Command Registration

All hardware access commands are registered in their respective modules through a `commands` dictionary that maps command names to their implementation classes:

```python
commands = {'mem': MemCommand}
commands = {'mmio': MMIOCommand}
commands = {'io': PortIOCommand}
commands = {'msr': MSRCommand}
commands = {'ec': ECCommand}
commands = {'cmos': CMOSCommand}
commands = {'reg': RegisterCommand}
commands = {'config': CONFIGCommand}
commands = {'igd': IgdCommand}
commands = {'mmcfg_base': MMCfgBaseCommand}
commands = {'spidesc': SPIDescCommand}
```

Sources: [chipsec/utilcmd/mem_cmd.py:212](), [chipsec/utilcmd/mmio_cmd.py:173](), [chipsec/utilcmd/io_cmd.py:105](), [chipsec/utilcmd/msr_cmd.py:77](), [chipsec/utilcmd/ec_cmd.py:130](), [chipsec/utilcmd/cmos_cmd.py:96](), [chipsec/utilcmd/reg_cmd.py:125](), [chipsec/utilcmd/config_cmd.py:149](), [chipsec/utilcmd/igd_cmd.py:106](), [chipsec/utilcmd/mmcfg_base_cmd.py:56](), [chipsec/utilcmd/spidesc_cmd.py:54]()

---

# Page: Platform Configuration

# Platform Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/cfg/8086/apl.xml](chipsec/cfg/8086/apl.xml)
- [chipsec/cfg/8086/bdw.xml](chipsec/cfg/8086/bdw.xml)
- [chipsec/cfg/8086/cfl.xml](chipsec/cfg/8086/cfl.xml)
- [chipsec/cfg/8086/cml.xml](chipsec/cfg/8086/cml.xml)
- [chipsec/cfg/8086/dnv.xml](chipsec/cfg/8086/dnv.xml)
- [chipsec/cfg/8086/glk.xml](chipsec/cfg/8086/glk.xml)
- [chipsec/cfg/8086/hsw.xml](chipsec/cfg/8086/hsw.xml)
- [chipsec/cfg/8086/icl.xml](chipsec/cfg/8086/icl.xml)
- [chipsec/cfg/8086/kbl.xml](chipsec/cfg/8086/kbl.xml)
- [chipsec/cfg/8086/skl.xml](chipsec/cfg/8086/skl.xml)
- [chipsec/cfg/8086/whl.xml](chipsec/cfg/8086/whl.xml)

</details>



The Platform Configuration system provides XML-based hardware definitions that enable CHIPSEC to interact with platform-specific registers, memory regions, and security controls across different Intel chipset architectures. These configuration files define the low-level hardware interface mappings that support both security assessment modules and direct hardware access utilities.

For information about how these configurations are used by security modules, see [Common Security Modules](#3.1). For details on hardware access implementation, see [Hardware Access Commands](#4.1).

## Configuration File Structure

Platform configuration files are located in `chipsec/cfg/8086/` and follow a standardized XML schema that defines platform detection, hardware resources, and register mappings.

```mermaid
graph TD
    subgraph "XML Configuration Structure"
        CONFIG["configuration"]
        INFO["info"]
        PCI["pci"]
        MMIO["mmio"] 
        IO["io"]
        MEMORY["memory"]
        REGISTERS["registers"]
        CONTROLS["controls"]
    end
    
    CONFIG --> INFO
    CONFIG --> PCI
    CONFIG --> MMIO
    CONFIG --> IO
    CONFIG --> MEMORY
    CONFIG --> REGISTERS
    CONFIG --> CONTROLS
    
    subgraph "Platform Detection"
        FAMILY["family"]
        DETECTION["detection_value"]
        SKU["sku"]
    end
    
    INFO --> FAMILY
    INFO --> DETECTION
    INFO --> SKU
    
    subgraph "Hardware Resources"
        DEVICES["device definitions"]
        BARS["BAR definitions"]
        RANGES["memory ranges"]
    end
    
    PCI --> DEVICES
    MMIO --> BARS
    IO --> BARS
    MEMORY --> RANGES
    
    subgraph "Register System"
        REG_TYPES["register types"]
        FIELDS["field definitions"]
        CTRL_MAP["control mappings"]
    end
    
    REGISTERS --> REG_TYPES
    REGISTERS --> FIELDS
    CONTROLS --> CTRL_MAP
```

**Sources:** [chipsec/cfg/8086/apl.xml:1-10](), [chipsec/cfg/8086/cml.xml:1-10](), [chipsec/cfg/8086/glk.xml:1-15]()

## Platform Detection System

The configuration system uses CPU family and detection values to automatically select the appropriate platform configuration during CHIPSEC initialization.

### Platform Information Schema

Each platform configuration begins with an `info` section that defines detection criteria and supported SKUs:

| Element | Purpose | Example |
|---------|---------|---------|
| `family` | CPU architecture family | `atom`, `core` |
| `detection_value` | CPUID values for detection | `0x506c8, 0x506c9, 0x506ca` |
| `sku` | Platform variants | Device ID, name, code, longname |

```mermaid
graph LR
    subgraph "Platform Detection Flow"
        CPUID["CPU ID Detection"]
        FAMILY["Family Classification"]
        SKU_MATCH["SKU Matching"]
        CONFIG_LOAD["Configuration Loading"]
    end
    
    CPUID --> FAMILY
    FAMILY --> SKU_MATCH
    SKU_MATCH --> CONFIG_LOAD
    
    subgraph "Apollo Lake Example"
        APL_DETECT["0x506c8-0x506ca"]
        APL_FAMILY["atom"]
        APL_SKU["0x5AF0"]
        APL_CONFIG["apl.xml"]
    end
    
    CPUID -.-> APL_DETECT
    FAMILY -.-> APL_FAMILY
    SKU_MATCH -.-> APL_SKU
    CONFIG_LOAD -.-> APL_CONFIG
```

**Sources:** [chipsec/cfg/8086/apl.xml:13-15](), [chipsec/cfg/8086/cml.xml:10-26](), [chipsec/cfg/8086/dnv.xml:12-17]()

## Hardware Register Definitions

The register system provides detailed definitions of hardware registers across different access methods, enabling precise control of platform security features.

### Register Types and Access Methods

```mermaid
graph TD
    subgraph "Register Access Types"
        PCICFG["pcicfg"]
        MMIO_REG["mmio"]
        MSR["msr"]
        IOBAR["iobar"]
        MM_MSGBUS["mm_msgbus"]
    end
    
    subgraph "Hardware Interfaces"
        PCI_SPACE["PCI Configuration Space"]
        MMIO_SPACE["Memory-Mapped I/O"]
        CPU_MSR["CPU Model Specific Registers"]
        IO_PORTS["I/O Port Space"]
        MSGBUS["Message Bus"]
    end
    
    PCICFG --> PCI_SPACE
    MMIO_REG --> MMIO_SPACE
    MSR --> CPU_MSR
    IOBAR --> IO_PORTS
    MM_MSGBUS --> MSGBUS
    
    subgraph "Example Registers"
        BC_REG["BC (BIOS Control)"]
        HSFS_REG["HSFS (SPI Status)"]
        SMM_MSR["MSR_SMM_FEATURE_CONTROL"]
        TCO_REG["TCO1_CNT"]
        RC_REG["RC (RTC Config)"]
    end
    
    PCI_SPACE -.-> BC_REG
    MMIO_SPACE -.-> HSFS_REG
    CPU_MSR -.-> SMM_MSR
    IO_PORTS -.-> TCO_REG
    MSGBUS -.-> RC_REG
```

### Field Definition Structure

Register fields define bit-level access to hardware controls:

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `name` | Field identifier | `BIOSWE`, `BILD`, `SMM_BWP` |
| `bit` | Starting bit position | `0`, `7`, `31` |
| `size` | Field width in bits | `1`, `8`, `32` |
| `desc` | Human-readable description | `BIOS Write Enable` |

**Sources:** [chipsec/cfg/8086/apl.xml:111-119](), [chipsec/cfg/8086/cfl.xml:140-148](), [chipsec/cfg/8086/glk.xml:124-131]()

## Memory-Mapped I/O Configuration

The MMIO system defines Base Address Registers (BARs) that provide access to hardware register spaces through memory-mapped interfaces.

```mermaid
graph TD
    subgraph "MMIO BAR Configuration"
        BAR_DEF["BAR Definition"]
        BAR_PROPS["BAR Properties"]
        REG_ACCESS["Register Access"]
    end
    
    BAR_DEF --> BAR_PROPS
    BAR_PROPS --> REG_ACCESS
    
    subgraph "BAR Properties"
        BAR_NAME["name"]
        BUS_DEV_FUN["bus/dev/fun"]
        REG_OFFSET["reg offset"]
        MASK["address mask"]
        SIZE["region size"]
        ENABLE_BIT["enable_bit"]
    end
    
    BAR_PROPS --> BAR_NAME
    BAR_PROPS --> BUS_DEV_FUN
    BAR_PROPS --> REG_OFFSET
    BAR_PROPS --> MASK
    BAR_PROPS --> SIZE
    BAR_PROPS --> ENABLE_BIT
    
    subgraph "Common BARs"
        SPIBAR["SPIBAR"]
        GTTMMADR["GTTMMADR"]
        PWRMBASE["PWRMBASE"]
        SBREGBAR["SBREGBAR"]
    end
    
    REG_ACCESS --> SPIBAR
    REG_ACCESS --> GTTMMADR
    REG_ACCESS --> PWRMBASE
    REG_ACCESS --> SBREGBAR
    
    subgraph "SPI Controller Registers"
        HSFS["HSFS"]
        BC["BC"]
        FREG0["FREG0_FLASHD"]
        PR0["PR0"]
    end
    
    SPIBAR --> HSFS
    SPIBAR --> BC
    SPIBAR --> FREG0
    SPIBAR --> PR0
```

### SPI Controller Configuration

The SPI Controller BAR (`SPIBAR`) provides access to critical flash security registers:

| Register | Offset | Purpose |
|----------|--------|---------|
| `HSFS` | 0x04 | Hardware Sequencing Flash Status |
| `FREG0_FLASHD` | 0x54 | Flash Descriptor Region |
| `FREG1_BIOS` | 0x58 | BIOS Region |
| `PR0-PR4` | 0x84-0x94 | Protected Ranges 0-4 |

**Sources:** [chipsec/cfg/8086/apl.xml:36-41](), [chipsec/cfg/8086/cfl.xml:51-54](), [chipsec/cfg/8086/glk.xml:37-42]()

## Control Abstractions

The controls system provides high-level abstractions that map security-relevant settings to specific register fields, enabling consistent access across different platforms.

```mermaid
graph LR
    subgraph "Control Mapping System"
        CTRL_NAME["Control Name"]
        REG_REF["Register Reference"]
        FIELD_REF["Field Reference"]
        SECURITY_CHECK["Security Check"]
    end
    
    CTRL_NAME --> REG_REF
    REG_REF --> FIELD_REF
    FIELD_REF --> SECURITY_CHECK
    
    subgraph "Common Security Controls"
        BILD["BiosInterfaceLockDown"]
        WRSDIS["SpiWriteStatusDis"]
        SMI_LOCK["SMILock"]
        TSS["TopSwapStatus"]
    end
    
    CTRL_NAME --> BILD
    CTRL_NAME --> WRSDIS
    CTRL_NAME --> SMI_LOCK
    CTRL_NAME --> TSS
    
    subgraph "Register Mappings"
        BC_BILD["BC.BILD"]
        HSFS_WRSDIS["HSFS.WRSDIS"]
        PMCON_SMI["GEN_PMCON_2.SMI_LOCK"]
        BC_TSS["BC.TSS"]
    end
    
    BILD --> BC_BILD
    WRSDIS --> HSFS_WRSDIS
    SMI_LOCK --> PMCON_SMI
    TSS --> BC_TSS
```

### Control Definition Examples

| Control | Register | Field | Description |
|---------|----------|-------|-------------|
| `BiosInterfaceLockDown` | `BC` | `BILD` | BIOS Interface Lock-Down |
| `SpiWriteStatusDis` | `HSFS` | `WRSDIS` | Write Status Disable |
| `SMILock` | `GEN_PMCON_2` | `SMI_LOCK` | SMI Global Configuration Lock |
| `TopSwapStatus` | `BC` | `TSS` | Top Swap Status |

**Sources:** [chipsec/cfg/8086/apl.xml:416-421](), [chipsec/cfg/8086/cfl.xml:311-313](), [chipsec/cfg/8086/glk.xml:331-337]()

## Platform-Specific Variations

Different Intel platforms require specialized register definitions and memory mappings while maintaining compatibility with the common configuration schema.

### Architecture Family Differences

```mermaid
graph TD
    subgraph "Platform Families"
        ATOM["Atom Family"]
        CORE["Core Family"]
    end
    
    subgraph "Atom Platforms"
        APL["Apollo Lake (APL)"]
        GLK["Gemini Lake (GLK)"]
        DNV["Denverton (DNV)"]
    end
    
    subgraph "Core Platforms"
        SKL["Skylake (SKL)"]
        KBL["Kaby Lake (KBL)"]
        CFL["Coffee Lake (CFL)"]
        CML["Comet Lake (CML)"]
        ICL["Ice Lake (ICL)"]
        WHL["Whiskey Lake (WHL)"]
    end
    
    ATOM --> APL
    ATOM --> GLK
    ATOM --> DNV
    
    CORE --> SKL
    CORE --> KBL
    CORE --> CFL
    CORE --> CML
    CORE --> ICL
    CORE --> WHL
    
    subgraph "Key Differences"
        P2SB_LOC["P2SB Device Location"]
        SPI_LOC["SPI Controller Location"]
        MMIO_ADDRS["Fixed MMIO Addresses"]
        MSR_SUPPORT["MSR Support"]
    end
    
    ATOM -.-> P2SB_LOC
    CORE -.-> SPI_LOC
    ATOM -.-> MMIO_ADDRS
    CORE -.-> MSR_SUPPORT
```

### Platform Detection Values

| Platform | Family | Detection Range | Key Features |
|----------|--------|-----------------|--------------|
| Apollo Lake | `atom` | `0x506c8-0x506ca` | SoC integration, fixed addresses |
| Gemini Lake | `atom` | `0x706a0-0x706af` | Enhanced security features |
| Skylake | `core` | `0x506e0-0x506ef` | Discrete PCH, flexible mapping |
| Kaby Lake | `core` | `0x80670-0x8067f` | Similar to SKL with updates |
| Coffee Lake | `core` | `0x906EA-0x906ED` | Enhanced core counts |

### Undefined Register Handling

Some platforms mark certain registers as undefined when features are not supported:

```xml
<register name="PRMRR_UNCORE_PHYBASE" undef="Not supported by GLK" />
<register name="BIOS_SE_SVN" undef="Not supported by GLK" />
<register name="PCI0.0.0_DPR" undef="DRP not supported on SoC" />
```

**Sources:** [chipsec/cfg/8086/glk.xml:279-282](), [chipsec/cfg/8086/apl.xml:407](), [chipsec/cfg/8086/icl.xml:99-101]()

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [chipsec_tools/compression/Bra86.c](chipsec_tools/compression/Bra86.c)
- [chipsec_tools/compression/EfiCompressor.c](chipsec_tools/compression/EfiCompressor.c)
- [chipsec_tools/compression/Include/7zTypes.h](chipsec_tools/compression/Include/7zTypes.h)
- [chipsec_tools/compression/Include/Bra.h](chipsec_tools/compression/Include/Bra.h)
- [chipsec_tools/compression/setup.py](chipsec_tools/compression/setup.py)
- [chipsec_tools/log_parser/Dockerfile](chipsec_tools/log_parser/Dockerfile)
- [scripts/build_exe_win7-amd64.py](scripts/build_exe_win7-amd64.py)
- [scripts/build_exe_win7-x86.py](scripts/build_exe_win7-x86.py)
- [setup.py](setup.py)

</details>



This document covers CHIPSEC's comprehensive build and distribution system, including cross-platform compilation, CI/CD pipelines, packaging strategies, and security compliance measures. The build system handles Python packaging, kernel driver compilation, and multi-platform distribution through various channels including PyPI, standalone executables, and Linux package managers.

For information about kernel driver implementation details, see [Kernel Drivers](#2.4). For platform-specific configuration during build processes, see [Platform Configuration](#4.2).

## Build System Architecture

CHIPSEC employs a sophisticated build system centered around a custom `setup.py` implementation that handles cross-platform compilation, driver building, and packaging. The system supports multiple build targets and distribution methods while maintaining compatibility across Linux, Windows, and EFI environments.

```mermaid
graph TD
    subgraph "Main Build Entry Points"
        SETUP["setup.py"]
        BUILD_WIN_AMD64["scripts/build_exe_win7-amd64.py"]
        BUILD_WIN_X86["scripts/build_exe_win7-x86.py"]
    end
    
    subgraph "Custom Build Commands"
        BUILD_EXT["build_ext"]
        INSTALL_CMD["install"]
        BUILD_CMD["build"]
        SDIST_CMD["sdist"]
    end
    
    subgraph "Platform-Specific Builders"
        LINUX_DRIVER["_build_linux_driver()"]
        WIN_DRIVER["_build_all_win_drivers()"]
        EFI_COMPRESSION["EfiCompressor Extension"]
    end
    
    subgraph "Build Artifacts"
        KERNEL_MODULE["chipsec.ko"]
        WIN_DRIVERS["chipsec_hlpr.sys<br/>pcifilter drivers"]
        PYTHON_PKG["Python Package"]
        WIN_EXE["Windows Executables"]
    end
    
    SETUP --> BUILD_EXT
    SETUP --> INSTALL_CMD
    SETUP --> BUILD_CMD
    SETUP --> SDIST_CMD
    
    BUILD_EXT --> LINUX_DRIVER
    BUILD_EXT --> WIN_DRIVER
    BUILD_EXT --> EFI_COMPRESSION
    
    LINUX_DRIVER --> KERNEL_MODULE
    WIN_DRIVER --> WIN_DRIVERS
    BUILD_EXT --> PYTHON_PKG
    
    BUILD_WIN_AMD64 --> WIN_EXE
    BUILD_WIN_X86 --> WIN_EXE
```

The core build system implements several custom setuptools commands:

**build_ext Command**: Extends the standard `build_ext` to handle kernel driver compilation. The `build_ext` class [setup.py:67-138]() includes platform detection and conditional driver building:

| Platform | Build Function | Artifacts |
|----------|----------------|-----------|
| Linux | `_build_linux_driver()` | `chipsec.ko` kernel module |
| Windows | `_build_all_win_drivers()` | `chipsec_hlpr.sys`, PCI filter drivers |
| Cross-platform | EFI Compression | `EfiCompressor` Python extension |

**install Command**: The custom `install` class [setup.py:140-154]() handles the `--skip-driver` option and detects the presence of `README.NO_KERNEL_DRIVER` marker files for PyPI distributions.

**sdist Command**: Creates source distributions with special handling for PyPI packages that exclude pre-built kernel drivers [setup.py:165-179]().

Sources: `setup.py`, `scripts/build_exe_win7-amd64.py`, `scripts/build_exe_win7-x86.py`

## Cross-Platform Compilation System

The build system handles platform-specific compilation requirements through conditional logic and specialized build functions.

```mermaid
graph LR
    subgraph "Platform Detection"
        PLATFORM_CHECK["platform.system().lower()"]
    end
    
    subgraph "Linux Build Path"
        LINUX_MAKE["make -C drivers/linux"]
        DKMS_BUILD["DKMS Integration"]
        LINUX_KO["chipsec.ko"]
    end
    
    subgraph "Windows Build Path"
        WIN_INSTALL["install.cmd"]
        WIN_ARCH_32["install.cmd 32"]
        WIN_SYS["chipsec_hlpr.sys"]
        PCI_FILTER["pcifilter drivers"]
    end
    
    subgraph "Compression Tools"
        EFI_SOURCES["EfiCompressor.c<br/>Compress.c<br/>Decompress.c"]
        EFI_EXT["EfiCompressor Extension"]
    end
    
    PLATFORM_CHECK -->|"linux"| LINUX_MAKE
    PLATFORM_CHECK -->|"windows"| WIN_INSTALL
    
    LINUX_MAKE --> DKMS_BUILD
    DKMS_BUILD --> LINUX_KO
    
    WIN_INSTALL --> WIN_SYS
    WIN_INSTALL --> PCI_FILTER
    PLATFORM_CHECK -->|"64-bit"| WIN_INSTALL
    PLATFORM_CHECK -->|"32-bit"| WIN_ARCH_32
    
    EFI_SOURCES --> EFI_EXT
```

**Linux Driver Compilation**: The `_build_linux_driver()` method [setup.py:81-96]() handles Linux kernel module building by:
- Copying driver sources to build directory
- Executing `make -C build_directory`
- Installing the resulting `chipsec.ko` to the appropriate location
- Supporting both development (`inplace=True`) and installation modes

**Windows Driver Compilation**: The `_build_win_driver()` method [setup.py:98-106]() manages Windows driver building through:
- Architecture detection (32-bit vs 64-bit)
- Execution of `install.cmd` with appropriate parameters
- Building both main CHIPSEC driver and PCI filter driver

**EFI Compression Tools**: Cross-platform compilation of native extensions [setup.py:196-235]() includes multiple C source files and platform-specific include directories.

Sources: `setup.py:81-138`, `chipsec_tools/compression/EfiCompressor.c`, `chipsec_tools/compression/setup.py`

## CI/CD Pipeline System

CHIPSEC implements a comprehensive CI/CD system using GitHub Actions with multiple workflows covering testing, security analysis, and supply chain security.

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to main/dev"]
        PR["Pull Requests"]
        SCHEDULE["Scheduled Runs"]
        BRANCH_PROTECTION["Branch Protection Rules"]
    end
    
    subgraph "Security Workflows"
        SCORECARD["scorecards.yml<br/>OpenSSF Scorecard"]
        CODEQL["codeql.yml<br/>Python & C++ Analysis"]
        DEPENDENCY_REVIEW["dependency-review.yml<br/>Vulnerability Scan"]
    end
    
    subgraph "Testing Workflows"
        LINUX_KM["Linux Kernel Module<br/>Multi-distro Matrix"]
        WINDOWS_DRIVER["Windows Driver<br/>Multi-version Matrix"]
        UBUNTU_TEST["Ubuntu Testing<br/>Python Matrix"]
    end
    
    subgraph "Build Artifacts"
        KERNEL_MODULES["chipsec.ko variants"]
        WINDOWS_DRIVERS["Windows drivers"]
        COVERAGE_REPORTS["Coverage Reports"]
        SARIF_RESULTS["Security Analysis Results"]
    end
    
    PUSH --> SCORECARD
    PUSH --> CODEQL
    PR --> DEPENDENCY_REVIEW
    SCHEDULE --> SCORECARD
    BRANCH_PROTECTION --> SCORECARD
    
    PUSH --> LINUX_KM
    PR --> LINUX_KM
    PUSH --> WINDOWS_DRIVER
    PR --> WINDOWS_DRIVER
    PUSH --> UBUNTU_TEST
    PR --> UBUNTU_TEST
    
    LINUX_KM --> KERNEL_MODULES
    WINDOWS_DRIVER --> WINDOWS_DRIVERS
    UBUNTU_TEST --> COVERAGE_REPORTS
    SCORECARD --> SARIF_RESULTS
    CODEQL --> SARIF_RESULTS
```

**Multi-Platform Testing Matrix**: The `tests.yml` workflow [.github/workflows/tests.yml:9-306]() implements comprehensive testing across:

| Job | Distributions/Versions | Python Versions | Architecture |
|-----|----------------------|-----------------|--------------|
| `build-linux-km` | Alpine 3.14-3.18, Arch, CentOS Stream 9, Debian 10-12, Ubuntu 22.04-24.04 | N/A (kernel module) | x86_64 |
| `windows_driver` | Windows 2019, 2022 | 3.8, 3.9, 3.10, 3.11, 3.13 | x64 |
| `ubuntu-test` | Ubuntu 22.04, 24.04 | 3.8, 3.9, 3.10, 3.11, 3.13 | x64 |

**Security Analysis Pipeline**: Multiple security-focused workflows provide comprehensive coverage:
- **OpenSSF Scorecard** [.github/workflows/scorecards.yml:20-76](): Supply chain security assessment
- **CodeQL Analysis** [.github/workflows/codeql.yml:14-56](): Static analysis for Python and C++ code
- **Dependency Review** [.github/workflows/dependency-review.yml:15-27](): Vulnerability scanning for dependencies

**DKMS Integration Testing**: The Linux kernel module job includes extensive DKMS testing [.github/workflows/tests.yml:116-137]() with:
- Dynamic kernel version detection across distributions
- Automated DKMS installation where not packaged
- Module compilation verification with `modinfo` output
- Artifact collection for each distribution/kernel combination

Sources: `.github/workflows/tests.yml`, `.github/workflows/codeql.yml`, `.github/workflows/scorecards.yml`, `.github/workflows/dependency-review.yml`

## Distribution Methods and Packaging

CHIPSEC supports multiple distribution channels with different packaging strategies to accommodate various deployment scenarios and security requirements.

```mermaid
graph TB
    subgraph "Source Distribution"
        SOURCE_REPO["GitHub Repository"]
        SIGNED_COMMITS["Signed Commits<br/>DCO Compliance"]
    end
    
    subgraph "PyPI Distribution"
        SDIST_MARKER["sdist with<br/>README.NO_KERNEL_DRIVER"]
        PYPI_PKG["PyPI Package<br/>(no kernel driver)"]
        PIP_INSTALL["pip install chipsec"]
    end
    
    subgraph "Standalone Distribution" 
        WIN_EXE_AMD64["Windows x64 Executable"]
        WIN_EXE_X86["Windows x86 Executable"]
        BUNDLED_DRIVERS["Bundled Drivers<br/>& Dependencies"]
    end
    
    subgraph "Linux Package Distribution"
        DKMS_PKG["DKMS Package"]
        AUTO_REBUILD["Automatic Kernel<br/>Module Rebuild"]
        DISTRO_PKG["Distribution Packages"]
    end
    
    subgraph "Container Distribution"
        DOCKER_BASE["Docker Base Images"]
        LOG_PARSER["chipsec_tools/log_parser<br/>Dockerfile"]
    end
    
    SOURCE_REPO --> SIGNED_COMMITS
    SIGNED_COMMITS --> SDIST_MARKER
    SIGNED_COMMITS --> WIN_EXE_AMD64
    SIGNED_COMMITS --> WIN_EXE_X86
    SIGNED_COMMITS --> DKMS_PKG
    
    SDIST_MARKER --> PYPI_PKG
    PYPI_PKG --> PIP_INSTALL
    
    WIN_EXE_AMD64 --> BUNDLED_DRIVERS
    WIN_EXE_X86 --> BUNDLED_DRIVERS
    
    DKMS_PKG --> AUTO_REBUILD
    AUTO_REBUILD --> DISTRO_PKG
    
    DOCKER_BASE --> LOG_PARSER
```

**PyPI Distribution Strategy**: The `sdist` command creates special PyPI-compatible packages by:
- Adding `README.NO_KERNEL_DRIVER` marker file [setup.py:168-178]()
- Excluding pre-built kernel drivers from the package
- Including installation instructions for building from source
- Allowing installation on systems with existing kernel drivers

**Windows Executable Generation**: Specialized build scripts create standalone Windows executables:
- `build_exe_win7-amd64.py` [scripts/build_exe_win7-amd64.py:85-94]() for 64-bit systems
- `build_exe_win7-x86.py` [scripts/build_exe_win7-x86.py:85-94]() for 32-bit systems
- Includes all necessary drivers, configuration files, and dependencies
- Bundles platform-specific drivers in appropriate subdirectories

**Package Data Management**: The setup system includes comprehensive package data definitions [setup.py:181-194]()):

| Platform | Package Data Includes |
|----------|----------------------|
| Windows | `windows_amd64/*.sys`, compression tools, UEFI blocklists |
| Linux | Compression tools, documentation in `/usr/share/doc/chipsec` |
| Cross-platform | Configuration files (`*.ini`, `*.cfg`, `*.json`), XML configurations |

**Container Support**: Docker integration through `chipsec_tools/log_parser/Dockerfile` [chipsec_tools/log_parser/Dockerfile:1-23]() provides containerized deployment options with Ubuntu base images.

Sources: `setup.py:165-194`, `scripts/build_exe_win7-amd64.py`, `scripts/build_exe_win7-x86.py`, `chipsec_tools/log_parser/Dockerfile`

## DKMS Integration System

Dynamic Kernel Module Support (DKMS) integration enables automatic kernel driver compilation and management across Linux distributions, handling kernel updates transparently.

```mermaid
graph LR
    subgraph "DKMS Configuration"
        DKMS_CONF["dkms.conf"]
        MODULE_INFO["Module Metadata"]
        BUILD_CONFIG["Build Configuration"]
    end
    
    subgraph "Build Process"
        DKMS_ADD["dkms add drivers/linux"]
        DKMS_INSTALL["dkms install -m chipsec"]
        KERNEL_HEADERS["Kernel Headers Detection"]
    end
    
    subgraph "Distribution Integration"
        PACKAGE_MANAGERS["APT/YUM/DNF/Pacman"]
        KERNEL_UPDATES["Kernel Package Updates"]
        AUTO_REBUILD["Automatic Module Rebuild"]
    end
    
    subgraph "Testing Matrix"
        ALPINE["Alpine Linux"]
        ARCH["Arch Linux"] 
        CENTOS["CentOS Stream"]
        DEBIAN["Debian"]
        UBUNTU["Ubuntu"]
    end
    
    DKMS_CONF --> MODULE_INFO
    MODULE_INFO --> BUILD_CONFIG
    BUILD_CONFIG --> DKMS_ADD
    DKMS_ADD --> DKMS_INSTALL
    DKMS_INSTALL --> KERNEL_HEADERS
    
    KERNEL_HEADERS --> PACKAGE_MANAGERS
    PACKAGE_MANAGERS --> KERNEL_UPDATES
    KERNEL_UPDATES --> AUTO_REBUILD
    
    AUTO_REBUILD --> ALPINE
    AUTO_REBUILD --> ARCH
    AUTO_REBUILD --> CENTOS
    AUTO_REBUILD --> DEBIAN
    AUTO_REBUILD --> UBUNTU
```

**DKMS Testing Infrastructure**: The CI system validates DKMS functionality across multiple distributions [.github/workflows/tests.yml:82-123]():

| Distribution | DKMS Source | Kernel Package | Headers Package |
|--------------|-------------|----------------|-----------------|
| Alpine | Manual install from GitHub v3.0.5 | `linux-lts-dev` | Included |
| Arch Linux | `pacman -S dkms` | `linux-headers` | `linux-*-headers` |
| CentOS Stream | Manual install from GitHub v3.0.5 | `kernel-devel` | Included |
| Debian/Ubuntu | `apt install dkms` | Auto-detected | `linux-headers-*` |

**Kernel Version Detection**: Sophisticated kernel version parsing logic [.github/workflows/tests.yml:82-114]() handles distribution-specific package naming:
- Alpine: Parses module paths from package contents
- Arch: Extracts version from pacman query output  
- CentOS: Uses RPM source package information
- Debian/Ubuntu: Parses dependency information from dpkg

**Build Verification**: Each DKMS build undergoes comprehensive verification:
- Module compilation success validation
- `modinfo` output verification [.github/workflows/tests.yml:125-130]()
- Artifact collection with distribution-specific naming
- Upload to GitHub Actions artifacts for debugging

The DKMS integration ensures CHIPSEC kernel modules remain functional across kernel updates without manual intervention, critical for enterprise deployments and long-term system maintenance.

Sources: `.github/workflows/tests.yml:9-138`

## Security and Supply Chain Management

CHIPSEC implements comprehensive security measures throughout the build and distribution pipeline, addressing supply chain security, code quality, and vulnerability management.

```mermaid
graph TD
    subgraph "Code Security"
        SIGNED_COMMITS["Signed Commits<br/>DCO Required"]
        BRANCH_PROTECTION["Branch Protection<br/>Rules"]
        PRE_COMMIT["Pre-commit Hooks<br/>Code Quality"]
    end
    
    subgraph "Automated Security Analysis"
        OSSF_SCORECARD["OpenSSF Scorecard<br/>Supply Chain Assessment"]
        CODEQL_PYTHON["CodeQL Python<br/>Security Analysis"]
        CODEQL_CPP["CodeQL C++<br/>Driver Analysis"]
        DEP_REVIEW["Dependency Review<br/>Vulnerability Scan"]
    end
    
    subgraph "Security Hardening"
        HARDEN_RUNNER["step-security/harden-runner<br/>Network Egress Control"]
        PINNED_ACTIONS["Pinned Action Versions<br/>SHA256 Hashes"]
        MINIMAL_PERMS["Minimal Permissions<br/>GITHUB_TOKEN"]
    end
    
    subgraph "Vulnerability Management"
        DEPENDABOT["Dependabot<br/>Automated Updates"]
        SARIF_UPLOAD["SARIF Results<br/>Security Dashboard"]
        BADGE_REPORTING["Public Security<br/>Scorecard Badge"]
    end
    
    SIGNED_COMMITS --> OSSF_SCORECARD
    BRANCH_PROTECTION --> OSSF_SCORECARD
    PRE_COMMIT --> CODEQL_PYTHON
    
    OSSF_SCORECARD --> SARIF_UPLOAD
    CODEQL_PYTHON --> SARIF_UPLOAD
    CODEQL_CPP --> SARIF_UPLOAD
    DEP_REVIEW --> SARIF_UPLOAD
    
    HARDEN_RUNNER --> PINNED_ACTIONS
    PINNED_ACTIONS --> MINIMAL_PERMS
    
    DEPENDABOT --> DEP_REVIEW
    SARIF_UPLOAD --> BADGE_REPORTING
```

**OpenSSF Scorecard Integration**: Comprehensive supply chain security assessment [.github/workflows/scorecards.yml:43-61]() evaluating:
- Branch protection enforcement
- Signed commit requirements
- Dependency update practices
- Vulnerability disclosure handling
- Security policy documentation

**CodeQL Security Analysis**: Multi-language static analysis [.github/workflows/codeql.yml:23-56]() covers:
- Python security patterns and vulnerabilities
- C++ kernel driver security analysis
- Security and quality query sets (`+security-and-quality`)
- Integration with GitHub Security tab for results tracking

**Action Security Hardening**: All workflows implement security best practices:
- **step-security/harden-runner** usage in every job [.github/workflows/tests.yml:34-37]()
- Pinned action versions with SHA256 hashes rather than tags
- Minimal GITHUB_TOKEN permissions with explicit scopes
- Network egress policy auditing

**Dependency Management**: Automated dependency security through:
- **Dependabot** configuration [.github/dependabot.yml:1-16]() for GitHub Actions, Docker, and pip
- **Dependency Review Action** [.github/workflows/dependency-review.yml:26-27]() blocking vulnerable dependencies
- Daily automated scanning and update notifications

**Pre-commit Code Quality**: Basic code quality enforcement [.pre-commit-config.yaml:1-7]() including:
- End-of-file fixing
- Trailing whitespace removal
- Consistent code formatting

The security framework ensures that CHIPSEC maintains high security standards throughout development, building, and distribution, protecting both the codebase and end users from supply chain attacks and vulnerabilities.

Sources: `.github/workflows/scorecards.yml`, `.github/workflows/codeql.yml`, `.github/workflows/dependency-review.yml`, `.github/dependabot.yml`, `.pre-commit-config.yaml`

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec_tools/compression/Bra86.c](chipsec_tools/compression/Bra86.c)
- [chipsec_tools/compression/EfiCompressor.c](chipsec_tools/compression/EfiCompressor.c)
- [chipsec_tools/compression/Include/7zTypes.h](chipsec_tools/compression/Include/7zTypes.h)
- [chipsec_tools/compression/Include/Bra.h](chipsec_tools/compression/Include/Bra.h)
- [chipsec_tools/compression/setup.py](chipsec_tools/compression/setup.py)
- [scripts/build_exe_win7-amd64.py](scripts/build_exe_win7-amd64.py)
- [scripts/build_exe_win7-x86.py](scripts/build_exe_win7-x86.py)
- [setup.py](setup.py)

</details>



The CHIPSEC build system provides cross-platform compilation and packaging capabilities for the platform security assessment framework. It handles Python package distribution, kernel driver compilation, C extension building, and executable generation across Linux and Windows platforms. The system is implemented primarily through setuptools with custom build commands that manage platform-specific requirements and optional driver compilation.

For information about CI/CD workflows and automated testing, see [CI/CD and Testing](#5.2). For DKMS-based kernel module packaging, see [DKMS Integration](#5.3).

## Core Build Configuration

The build system is centered around [setup.py:1-283](), which implements a comprehensive setuptools-based configuration. The core package metadata and dependencies are defined through standard setuptools parameters, with platform-specific adaptations for Windows and Linux environments.

### Main Build Configuration

```mermaid
graph TD
    subgraph "Setup Configuration"
        SETUP["setup()"]
        METADATA["Package Metadata"]
        PACKAGES["find_packages()"]
        ENTRY_POINTS["Console Scripts"]
    end
    
    subgraph "Platform Detection"
        PLATFORM_SYS["platform.system()"]
        WINDOWS["Windows Branch"]
        LINUX["Linux Branch"]
    end
    
    subgraph "Package Data"
        PKG_DATA["package_data"]
        DATA_FILES["data_files"]
        INSTALL_REQ["install_requires"]
    end
    
    subgraph "Extensions"
        EFI_EXT["EfiCompressor Extension"]
        EXTRA_KW["extra_kw"]
    end
    
    SETUP --> METADATA
    SETUP --> PACKAGES
    SETUP --> ENTRY_POINTS
    SETUP --> PKG_DATA
    SETUP --> DATA_FILES
    SETUP --> INSTALL_REQ
    SETUP --> EFI_EXT
    
    PLATFORM_SYS --> WINDOWS
    PLATFORM_SYS --> LINUX
    
    WINDOWS --> PKG_DATA
    LINUX --> PKG_DATA
    WINDOWS --> EFI_EXT
    LINUX --> EFI_EXT
```

The build configuration adapts based on platform detection at [setup.py:191-235](), where different package data, dependencies, and extensions are configured for Windows versus Linux builds.

| Configuration | Windows | Linux |
|---------------|---------|-------|
| Package Data | `windows_amd64/*.sys`, compression tools | compression tools |
| Dependencies | `pywin32` | none |
| Data Files | `chipsec-manual.pdf` | `/usr/share/doc/chipsec/chipsec-manual.pdf` |
| Extensions | `EfiCompressor` | `EfiCompressor` |

Sources: [setup.py:191-235]()

## Cross-Platform Driver Compilation

The build system implements platform-specific driver compilation through the custom `build_ext` class, which extends setuptools' standard build extension functionality to handle kernel drivers alongside C extensions.

### Driver Build Architecture

```mermaid
graph TD
    subgraph "build_ext Class"
        BUILD_EXT["build_ext(_build_ext)"]
        INIT_OPTIONS["initialize_options()"]
        FINALIZE_OPTIONS["finalize_options()"]
        RUN["run()"]
    end
    
    subgraph "Driver Builders"
        LINUX_BUILDER["_build_linux_driver()"]
        WIN_BUILDER["_build_all_win_drivers()"]
        NULL_BUILDER["null_builder()"]
    end
    
    subgraph "Build Targets"
        LINUX_KO["chipsec.ko"]
        WIN_SYS["chipsec_hlpr.sys"]
        WIN_FILTER["pcifilter driver"]
    end
    
    subgraph "Build Commands"
        MAKE_CMD["make -C build_dir"]
        INSTALL_CMD["install.cmd"]
        COPY_TREE["copy_tree()"]
        COPY_FILE["copy_file()"]
    end
    
    BUILD_EXT --> INIT_OPTIONS
    BUILD_EXT --> FINALIZE_OPTIONS
    BUILD_EXT --> RUN
    
    RUN --> LINUX_BUILDER
    RUN --> WIN_BUILDER
    RUN --> NULL_BUILDER
    
    LINUX_BUILDER --> LINUX_KO
    WIN_BUILDER --> WIN_SYS
    WIN_BUILDER --> WIN_FILTER
    
    LINUX_BUILDER --> MAKE_CMD
    LINUX_BUILDER --> COPY_TREE
    LINUX_BUILDER --> COPY_FILE
    WIN_BUILDER --> INSTALL_CMD
```

The Linux driver build process at [setup.py:81-96]() implements a multi-step compilation:

1. **Copy Source**: Driver source from `drivers/linux` to build directory
2. **Compile**: Execute `make -C build_driver` to build `chipsec.ko`
3. **Install**: Copy resulting `.ko` file to appropriate location
4. **Cleanup**: Remove temporary build directories

The Windows driver build at [setup.py:98-114]() handles both the main CHIPSEC driver and PCI filter driver through batch file execution.

Sources: [setup.py:67-137]()

## C Extension Building

The build system creates the `EfiCompressor` C extension module for UEFI firmware compression and decompression functionality. This extension is built on both Windows and Linux platforms with platform-specific include paths.

### EfiCompressor Extension Structure

```mermaid
graph TD
    subgraph "Extension Definition"
        EXT_DEF["Extension('EfiCompressor')"]
        SOURCES["C Source Files"]
        INCLUDES["Include Directories"]
    end
    
    subgraph "Source Files"
        BRA86["Bra86.c"]
        DECOMPRESS["Decompress.c"] 
        COMPRESS["Compress.c"]
        EFI_COMPRESS["EfiCompress.c"]
        TIANO_COMPRESS["TianoCompress.c"]
        EFI_COMPRESSOR["EfiCompressor.c"]
    end
    
    subgraph "Include Paths"
        INCLUDE_BASE["chipsec_tools/compression/Include"]
        INCLUDE_COMMON["Include/Common"]
        INCLUDE_X64["Include/X64"]
    end
    
    subgraph "Python Module Functions"
        UEFI_DECOMP["UefiDecompress()"]
        UEFI_COMP["UefiCompress()"]
        FRAMEWORK_DECOMP["FrameworkDecompress()"]
        FRAMEWORK_COMP["FrameworkCompress()"]
        LZMA_DECOMP["lzmaf86decompress()"]
        LZMA_COMP["lzmaf86compress()"]
    end
    
    EXT_DEF --> SOURCES
    EXT_DEF --> INCLUDES
    
    SOURCES --> BRA86
    SOURCES --> DECOMPRESS
    SOURCES --> COMPRESS
    SOURCES --> EFI_COMPRESS
    SOURCES --> TIANO_COMPRESS
    SOURCES --> EFI_COMPRESSOR
    
    INCLUDES --> INCLUDE_BASE
    INCLUDES --> INCLUDE_COMMON
    INCLUDES --> INCLUDE_X64
    
    EFI_COMPRESSOR --> UEFI_DECOMP
    EFI_COMPRESSOR --> UEFI_COMP
    EFI_COMPRESSOR --> FRAMEWORK_DECOMP
    EFI_COMPRESSOR --> FRAMEWORK_COMP
    EFI_COMPRESSOR --> LZMA_DECOMP
    EFI_COMPRESSOR --> LZMA_COMP
```

The C extension is defined in [setup.py:196-235]() with identical source files and include directories for both platforms. The extension implements Python module functions at [chipsec_tools/compression/EfiCompressor.c:296-318]() that provide compression and decompression capabilities for UEFI firmware analysis.

Sources: [setup.py:196-235](), [chipsec_tools/compression/EfiCompressor.c:1-321]()

## Executable Generation

The build system provides Windows executable generation through dedicated build scripts that create standalone executables for both 32-bit and 64-bit Windows platforms.

### Windows Executable Build Process

```mermaid
graph TD
    subgraph "Build Scripts"
        WIN_AMD64["build_exe_win7-amd64.py"]
        WIN_X86["build_exe_win7-x86.py"]
    end
    
    subgraph "Configuration"
        BUILD_DIR["build_dir"]
        ROOT_DIR["root_dir"]
        BIN_DIR["bin_dir"]
        CFG_DIR["cfg_dir"]
        VERSION_FILE["VERSION"]
    end
    
    subgraph "Data Collection"
        DATA_FILES["data_files[]"]
        WIN_DRIVERS["windows_amd64/*.sys"]
        UEFI_TOOLS["uefi/blockedlist.json"]
        SECUREBOOT["secureboot files"]
        XML_CONFIGS["*.xml configs"]
    end
    
    subgraph "Package Discovery"
        WALK_DIRS["os.walk(tool_dir)"]
        FIND_INIT["__init__.py files"]
        MYPACKAGES["mypackages[]"]
    end
    
    subgraph "Console Scripts"
        CHIPSEC_MAIN["chipsec_main.py"]
        CHIPSEC_UTIL["chipsec_util.py"]
    end
    
    WIN_AMD64 --> BUILD_DIR
    WIN_X86 --> BUILD_DIR
    BUILD_DIR --> DATA_FILES
    
    DATA_FILES --> WIN_DRIVERS
    DATA_FILES --> UEFI_TOOLS
    DATA_FILES --> SECUREBOOT
    DATA_FILES --> XML_CONFIGS
    
    WALK_DIRS --> FIND_INIT
    FIND_INIT --> MYPACKAGES
    
    WIN_AMD64 --> CHIPSEC_MAIN
    WIN_AMD64 --> CHIPSEC_UTIL
    WIN_X86 --> CHIPSEC_MAIN
    WIN_X86 --> CHIPSEC_UTIL
```

The executable build scripts at [scripts/build_exe_win7-amd64.py:1-94]() and [scripts/build_exe_win7-x86.py:1-94]() perform several key operations:

1. **Data File Collection**: Gather Windows drivers, UEFI tools, configuration files
2. **Package Discovery**: Recursively find Python packages via `__init__.py` files
3. **Version Extraction**: Read version from `chipsec/VERSION` file
4. **Console Script Setup**: Configure `chipsec_main.py` and `chipsec_util.py` as executables

The key difference between AMD64 and x86 builds is the driver architecture - AMD64 uses `windows_amd64/chipsec_hlpr.sys` while x86 uses `windows_x86/chipsec_hlpr.sys`.

Sources: [scripts/build_exe_win7-amd64.py:1-94](), [scripts/build_exe_win7-x86.py:1-94]()

## Custom Build Commands

The build system implements four custom setuptools command classes that extend standard functionality with CHIPSEC-specific requirements, particularly around driver compilation and PyPI distribution.

### Custom Command Classes

```mermaid
graph TD
    subgraph "Command Hierarchy"
        SETUPTOOLS_BASE["setuptools base classes"]
        BUILD_EXT_BASE["_build_ext"]
        INSTALL_BASE["_install"]
        BUILD_BASE["_build"]
        SDIST_BASE["_sdist"]
    end
    
    subgraph "CHIPSEC Commands"
        BUILD_EXT_CUSTOM["build_ext"]
        INSTALL_CUSTOM["install"]
        BUILD_CUSTOM["build"]
        SDIST_CUSTOM["sdist"]
    end
    
    subgraph "Skip Driver Option"
        USER_OPTIONS["user_options"]
        SKIP_DRIVER["skip-driver"]
        BOOLEAN_OPTIONS["boolean_options"]
    end
    
    subgraph "Driver Marker"
        NO_DRIVER_MARKER["README.NO_KERNEL_DRIVER"]
        PYPI_MSG["PyPI Message"]
    end
    
    SETUPTOOLS_BASE --> BUILD_EXT_BASE
    SETUPTOOLS_BASE --> INSTALL_BASE
    SETUPTOOLS_BASE --> BUILD_BASE
    SETUPTOOLS_BASE --> SDIST_BASE
    
    BUILD_EXT_BASE --> BUILD_EXT_CUSTOM
    INSTALL_BASE --> INSTALL_CUSTOM
    BUILD_BASE --> BUILD_CUSTOM
    SDIST_BASE --> SDIST_CUSTOM
    
    BUILD_EXT_CUSTOM --> USER_OPTIONS
    INSTALL_CUSTOM --> USER_OPTIONS
    BUILD_CUSTOM --> USER_OPTIONS
    
    USER_OPTIONS --> SKIP_DRIVER
    USER_OPTIONS --> BOOLEAN_OPTIONS
    
    SDIST_CUSTOM --> NO_DRIVER_MARKER
    NO_DRIVER_MARKER --> PYPI_MSG
```

### Driver Skip Mechanism

The `skip-driver` option at [setup.py:62-64]() provides flexibility for installations where kernel drivers are not needed or not supported:

| Command | Skip Driver Behavior |
|---------|---------------------|
| `build_ext` | Bypasses driver compilation in `run()` method |
| `install` | Automatically set if `README.NO_KERNEL_DRIVER` exists |
| `build` | Passes option to `build_ext` |
| `sdist` | Creates marker file for PyPI distribution |

The `sdist` command at [setup.py:165-178]() implements special handling for PyPI distribution by creating a `README.NO_KERNEL_DRIVER` marker file that instructs users to install from source when kernel drivers are needed.

### Command Registration

The custom commands are registered with setuptools through the `cmdclass` parameter at [setup.py:276-281]():

```python
cmdclass={
    'install': install,
    'build': build,
    'build_ext': build_ext,
    'sdist': sdist,
}
```

Sources: [setup.py:62-178](), [setup.py:276-281]()

## Distribution Packaging

The build system handles multiple distribution formats and deployment scenarios, from development installations to PyPI packages and standalone executables.

### Package Data Configuration

```mermaid
graph TD
    subgraph "Package Data Structure"
        PKG_DATA["package_data{}"]
        GLOBAL_DATA["'' (global)"]
        CHIPSEC_DATA["'chipsec'"]
        CFG_DATA["'chipsec.cfg'"]
        PLATFORM_DATA["Platform-specific"]
    end
    
    subgraph "Global Files"
        CONFIG_FILES["*.ini, *.cfg, *.json"]
    end
    
    subgraph "CHIPSEC Core"
        VERSION["*VERSION*"]
        WARNING["WARNING.txt"]
        OPTIONS["options/*.ini"]
    end
    
    subgraph "Configuration Files"
        INTEL_CFG["8086/*.xml"]
        AMD_CFG["1022/*.xml"]
        GENERIC_CFG["*.xml, *.xsd"]
    end
    
    subgraph "Platform Specific"
        WIN_HELPER["windows_amd64/*.sys"]
        WIN_RWE["rwe windows_amd64/*.sys"]
        COMPRESSION["compression/*"]
    end
    
    PKG_DATA --> GLOBAL_DATA
    PKG_DATA --> CHIPSEC_DATA  
    PKG_DATA --> CFG_DATA
    PKG_DATA --> PLATFORM_DATA
    
    GLOBAL_DATA --> CONFIG_FILES
    CHIPSEC_DATA --> VERSION
    CHIPSEC_DATA --> WARNING
    CHIPSEC_DATA --> OPTIONS
    CFG_DATA --> INTEL_CFG
    CFG_DATA --> AMD_CFG
    CFG_DATA --> GENERIC_CFG
    PLATFORM_DATA --> WIN_HELPER
    PLATFORM_DATA --> WIN_RWE
    PLATFORM_DATA --> COMPRESSION
```

The package data configuration at [setup.py:181-193]() ensures that all necessary runtime files are included in the distribution, with platform-specific additions for Windows systems.

### Entry Points

Console script entry points are defined at [setup.py:269-274]() to provide command-line access to CHIPSEC functionality:

```python
entry_points={
    'console_scripts': [
        'chipsec_util=chipsec_util:main',
        'chipsec_main=chipsec_main:main',
    ],
},
```

This configuration creates the `chipsec_util` and `chipsec_main` console commands that serve as the primary user interfaces to the CHIPSEC framework.

Sources: [setup.py:181-193](), [setup.py:269-274]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [chipsec_tools/log_parser/Dockerfile](chipsec_tools/log_parser/Dockerfile)

</details>



This document covers CHIPSEC's continuous integration and continuous deployment (CI/CD) infrastructure, automated testing strategies, and quality assurance processes. The CI/CD system ensures code quality, security, and cross-platform compatibility through automated workflows that build, test, and analyze the codebase across multiple operating systems, Python versions, and Linux distributions.

For information about the build system configuration and Python packaging, see [Build System](#5.1). For details about DKMS integration and kernel module distribution, see [DKMS Integration](#5.3).

## CI/CD Pipeline Architecture

CHIPSEC employs a comprehensive GitHub Actions-based CI/CD pipeline that executes on every push and pull request. The pipeline consists of multiple parallel workflows that address different aspects of quality assurance and security.

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main/dev"]
        PR["Pull Request"]
        SCHEDULE["Scheduled Runs"]
        BRANCH_PROTECT["Branch Protection Rules"]
    end
    
    subgraph "CI/CD Workflows"
        TESTS["tests.yml<br/>Multi-platform Testing"]
        CODEQL["codeql.yml<br/>Security Analysis"]
        SCORECARD["scorecards.yml<br/>Supply Chain Security"]
        DEPENDENCY["dependency-review.yml<br/>Vulnerability Scanning"]
    end
    
    subgraph "Testing Jobs"
        BUILD_LINUX["build-linux-km<br/>Linux Kernel Modules"]
        WINDOWS_DRIVER["windows_driver<br/>Windows Driver Build"]
        UBUNTU_TEST["ubuntu-test<br/>Comprehensive Testing"]
    end
    
    subgraph "Security Analysis"
        PYTHON_ANALYSIS["Python CodeQL<br/>Security & Quality"]
        CPP_ANALYSIS["C/C++ CodeQL<br/>Kernel Driver Analysis"]
        OSSF_SCORECARD["OSSF Scorecard<br/>Supply Chain Metrics"]
        DEP_REVIEW["Dependency Review<br/>Vulnerability Check"]
    end
    
    subgraph "Artifacts & Results"
        LINUX_MODULES["Linux Kernel Modules<br/>(.ko files)"]
        WINDOWS_DRIVERS["Windows Drivers<br/>(.sys files)"]
        SARIF_RESULTS["SARIF Security Results"]
        COVERAGE_REPORTS["Code Coverage Reports"]
    end
    
    PUSH --> TESTS
    PR --> TESTS
    PUSH --> CODEQL
    PR --> CODEQL
    SCHEDULE --> SCORECARD
    BRANCH_PROTECT --> SCORECARD
    PR --> DEPENDENCY
    
    TESTS --> BUILD_LINUX
    TESTS --> WINDOWS_DRIVER
    TESTS --> UBUNTU_TEST
    
    CODEQL --> PYTHON_ANALYSIS
    CODEQL --> CPP_ANALYSIS
    SCORECARD --> OSSF_SCORECARD
    DEPENDENCY --> DEP_REVIEW
    
    BUILD_LINUX --> LINUX_MODULES
    WINDOWS_DRIVER --> WINDOWS_DRIVERS
    UBUNTU_TEST --> COVERAGE_REPORTS
    PYTHON_ANALYSIS --> SARIF_RESULTS
    CPP_ANALYSIS --> SARIF_RESULTS
    OSSF_SCORECARD --> SARIF_RESULTS
```

Sources: [.github/workflows/tests.yml:1-306](), [.github/workflows/codeql.yml:1-57](), [.github/workflows/scorecards.yml:1-77](), [.github/workflows/dependency-review.yml:1-28]()

## Testing Matrix and Strategies

The testing system implements a comprehensive multi-dimensional matrix that ensures CHIPSEC functions correctly across diverse environments and configurations.

### Linux Kernel Module Testing Matrix

The `build-linux-km` job tests kernel module compilation across multiple Linux distributions and kernel variants:

| Distribution | Versions | Kernel Variants | Package Manager |
|--------------|----------|-----------------|-----------------|
| Alpine Linux | 3.14-3.18 | LTS kernels | apk |
| Arch Linux | latest, base | standard, lts, zen | pacman |
| CentOS | Stream 9 | default | dnf |
| Debian | 10, 11, bookworm | default | apt |
| Ubuntu | 22.04, 24.04 | generic | apt |

```mermaid
graph TD
    subgraph "Linux Distribution Matrix"
        ALPINE["Alpine Linux<br/>3.14-3.18 LTS"]
        ARCH["Arch Linux<br/>latest/base + variants"]
        CENTOS["CentOS Stream 9"]
        DEBIAN["Debian 10/11/bookworm"]
        UBUNTU["Ubuntu 22.04/24.04"]
    end
    
    subgraph "Build Process"
        DEPS_INSTALL["Install Dependencies<br/>dkms, nasm, kernel-headers"]
        KERNEL_DETECT["Compute Kernel Version<br/>Parse package metadata"]
        DKMS_BUILD["dkms add drivers/linux<br/>dkms install"]
        MODULE_INFO["modinfo chipsec.ko<br/>Validate build"]
    end
    
    subgraph "Artifacts"
        KO_FILES["chipsec.ko modules<br/>Per-distro-kernel combo"]
        UPLOAD["Upload Artifacts<br/>Versioned naming"]
    end
    
    ALPINE --> DEPS_INSTALL
    ARCH --> DEPS_INSTALL
    CENTOS --> DEPS_INSTALL
    DEBIAN --> DEPS_INSTALL
    UBUNTU --> DEPS_INSTALL
    
    DEPS_INSTALL --> KERNEL_DETECT
    KERNEL_DETECT --> DKMS_BUILD
    DKMS_BUILD --> MODULE_INFO
    MODULE_INFO --> KO_FILES
    KO_FILES --> UPLOAD
```

The kernel version detection logic is distribution-specific, parsing package metadata to determine the exact kernel version for DKMS builds [.github/workflows/tests.yml:82-115]().

Sources: [.github/workflows/tests.yml:9-138]()

### Windows Driver Testing Matrix

Windows driver testing covers multiple Windows Server versions and Python interpreter versions:

| Windows Version | Python Versions | Driver Types |
|-----------------|-----------------|--------------|
| Windows 2019 | 3.8, 3.9, 3.10, 3.11, 3.13 | chipsec_hlpr.sys, pcifilter.sys |
| Windows 2022 | 3.8, 3.9, 3.10, 3.11, 3.13 | chipsec_hlpr.sys, pcifilter.sys |

```mermaid
graph LR
    subgraph "Windows Testing Matrix"
        WIN2019["Windows 2019<br/>5 Python versions"]
        WIN2022["Windows 2022<br/>5 Python versions"]
    end
    
    subgraph "Build & Test Process"
        SETUP_PYTHON["Set up Python<br/>matrix.versions.python"]
        INSTALL_DEPS["pip install<br/>windows_requirements.txt"]
        BUILD_DRIVER["python setup.py build_ext -i"]
        RUN_TESTS["unittest + pytest<br/>tests/"]
        CFG_CHECK["XML Config Checker<br/>tests/cfg_checker.py"]
    end
    
    subgraph "Driver Artifacts"
        CHIPSEC_DRIVER["chipsec/x64/<br/>Main driver"]
        PCI_FILTER["pcifilter/x64/<br/>PCI filter driver"]
    end
    
    WIN2019 --> SETUP_PYTHON
    WIN2022 --> SETUP_PYTHON
    SETUP_PYTHON --> INSTALL_DEPS
    INSTALL_DEPS --> BUILD_DRIVER
    BUILD_DRIVER --> RUN_TESTS
    RUN_TESTS --> CFG_CHECK
    BUILD_DRIVER --> CHIPSEC_DRIVER
    BUILD_DRIVER --> PCI_FILTER
```

Sources: [.github/workflows/tests.yml:139-207]()

### Ubuntu Comprehensive Testing

The `ubuntu-test` job provides the most comprehensive testing coverage, including code quality analysis and coverage reporting:

```mermaid
graph TD
    subgraph "Ubuntu Test Matrix"
        UBUNTU_2204["Ubuntu 22.04<br/>Python 3.8-3.13"]
        UBUNTU_2404["Ubuntu 24.04<br/>Python 3.8-3.13"]
    end
    
    subgraph "Test Categories"
        UNIT_TESTS["Python unittest<br/>Built-in test discovery"]
        PYTEST_COV["pytest --cov<br/>Coverage reporting"]
        PYLINT_CHECK["pylint chipsec/modules<br/>Code quality"]
        CFG_VALIDATION["XML Config Validation<br/>tests/cfg_checker.py"]
        INTEGRATION_TEST["chipsec_main integration<br/>PMC_I440FX platform"]
    end
    
    subgraph "Quality Gates"
        COVERAGE_REQ["Code Coverage Requirement<br/>from main-cfg branch"]
        PYLINT_PILOT["Pylint pilot for modules<br/>Static analysis"]
        INSTALL_TEST["pip install validation<br/>Package integrity"]
    end
    
    UBUNTU_2204 --> UNIT_TESTS
    UBUNTU_2404 --> UNIT_TESTS
    UNIT_TESTS --> PYTEST_COV
    PYTEST_COV --> PYLINT_CHECK
    PYLINT_CHECK --> CFG_VALIDATION
    CFG_VALIDATION --> INTEGRATION_TEST
    
    PYTEST_COV --> COVERAGE_REQ
    PYLINT_CHECK --> PYLINT_PILOT
    INTEGRATION_TEST --> INSTALL_TEST
```

The coverage requirement is dynamically fetched from the `main-cfg` branch [.github/workflows/tests.yml:273-282](), allowing for centralized management of quality thresholds.

Sources: [.github/workflows/tests.yml:208-306]()

## Security Scanning and Analysis

CHIPSEC implements multiple layers of security analysis to ensure code quality and supply chain security.

### CodeQL Security Analysis

The CodeQL workflow analyzes both Python and C++ code for security vulnerabilities and quality issues:

```mermaid
graph TD
    subgraph "CodeQL Analysis Matrix"
        PYTHON_LANG["Python Language<br/>Security & Quality queries"]
        CPP_LANG["C++ Language<br/>Kernel driver analysis"]
    end
    
    subgraph "Analysis Process"
        INIT_CODEQL["Initialize CodeQL<br/>+security-and-quality"]
        BUILD_DRIVER["Build Linux Driver<br/>drivers/linux/make"]
        PERFORM_ANALYSIS["Perform CodeQL Analysis<br/>Category by language"]
    end
    
    subgraph "Security Outputs"
        SARIF_UPLOAD["SARIF Results<br/>GitHub Security tab"]
        SECURITY_ALERTS["Security Alerts<br/>Vulnerability notifications"]
    end
    
    PYTHON_LANG --> INIT_CODEQL
    CPP_LANG --> INIT_CODEQL
    INIT_CODEQL --> BUILD_DRIVER
    BUILD_DRIVER --> PERFORM_ANALYSIS
    PERFORM_ANALYSIS --> SARIF_UPLOAD
    SARIF_UPLOAD --> SECURITY_ALERTS
```

Sources: [.github/workflows/codeql.yml:1-57]()

### OpenSSF Scorecard Analysis

The Scorecard workflow implements supply chain security best practices assessment:

```mermaid
graph TD
    subgraph "Scorecard Triggers"
        BRANCH_PROTECTION["Branch Protection Rules"]
        WEEKLY_SCHEDULE["Weekly Schedule<br/>cron: '20 7 * * 2'"]
        MAIN_PUSH["Push to main branch"]
    end
    
    subgraph "Security Assessments"
        SCORECARD_ACTION["ossf/scorecard-action<br/>v2.4.2"]
        SECURITY_CHECKS["Branch Protection<br/>Maintained<br/>Signed Commits<br/>Dependencies"]
    end
    
    subgraph "Results & Artifacts"
        SARIF_RESULTS["results.sarif<br/>Security findings"]
        ARTIFACT_UPLOAD["Upload Artifact<br/>5-day retention"]
        CODE_SCANNING["GitHub Code Scanning<br/>Security dashboard"]
        OPENSSF_API["OpenSSF REST API<br/>Public badge"]
    end
    
    BRANCH_PROTECTION --> SCORECARD_ACTION
    WEEKLY_SCHEDULE --> SCORECARD_ACTION
    MAIN_PUSH --> SCORECARD_ACTION
    
    SCORECARD_ACTION --> SECURITY_CHECKS
    SECURITY_CHECKS --> SARIF_RESULTS
    SARIF_RESULTS --> ARTIFACT_UPLOAD
    SARIF_RESULTS --> CODE_SCANNING
    SARIF_RESULTS --> OPENSSF_API
```

The workflow uses `step-security/harden-runner` for additional runtime security hardening [.github/workflows/scorecards.yml:33-36]().

Sources: [.github/workflows/scorecards.yml:1-77]()

### Dependency Security Review

Automated dependency vulnerability scanning prevents introduction of known-vulnerable packages:

```mermaid
graph LR
    subgraph "Dependency Review Process"
        PR_TRIGGER["Pull Request<br/>Dependency changes"]
        CHECKOUT["Checkout Repository<br/>actions/checkout"]
        DEP_REVIEW["Dependency Review Action<br/>actions/dependency-review-action"]
    end
    
    subgraph "Security Analysis"
        MANIFEST_SCAN["Scan Manifest Files<br/>requirements.txt changes"]
        VULN_CHECK["Known Vulnerability Check<br/>Security database lookup"]
        RISK_ASSESSMENT["Risk Assessment<br/>Severity scoring"]
    end
    
    subgraph "Protection Outcomes"
        BLOCK_MERGE["Block PR Merge<br/>High-risk vulnerabilities"]
        ALLOW_MERGE["Allow PR Merge<br/>Clean dependencies"]
        SECURITY_ALERT["Security Alert<br/>Vulnerability notification"]
    end
    
    PR_TRIGGER --> CHECKOUT
    CHECKOUT --> DEP_REVIEW
    DEP_REVIEW --> MANIFEST_SCAN
    MANIFEST_SCAN --> VULN_CHECK
    VULN_CHECK --> RISK_ASSESSMENT
    RISK_ASSESSMENT --> BLOCK_MERGE
    RISK_ASSESSMENT --> ALLOW_MERGE
    RISK_ASSESSMENT --> SECURITY_ALERT
```

Sources: [.github/workflows/dependency-review.yml:1-28]()

## Build Artifacts and Distribution

The CI/CD system generates and distributes multiple types of build artifacts across platforms and configurations.

### Artifact Naming and Organization

Build artifacts follow a structured naming convention that includes version, platform, and configuration information:

| Artifact Type | Naming Pattern | Example |
|---------------|----------------|---------|
| Linux Kernel Modules | `chipsec-{version}.{distro}-{tag}{variant}-{kernel}.{arch}` | `chipsec-1.13.0.alpine-3.18-lts-5.15.53-0-lts.x86_64` |
| Windows Drivers | `chipsec_drivers_windows_x64_py{python}_win{windows}` | `chipsec_drivers_windows_x64_py3.11_win2022` |
| PCI Filter Drivers | `pcifilter_drivers_windows_x64_py{python}_win{windows}` | `pcifilter_drivers_windows_x64_py3.11_win2022` |

```mermaid
graph TD
    subgraph "Linux Artifacts"
        ALPINE_KO["Alpine 3.14-3.18<br/>chipsec.ko.xz"]
        ARCH_KO["Arch Linux<br/>chipsec.ko.xz"]
        DEBIAN_KO["Debian/Ubuntu<br/>chipsec.ko"]
        CENTOS_KO["CentOS Stream<br/>chipsec.ko"]
    end
    
    subgraph "Windows Artifacts"
        CHIPSEC_SYS["chipsec_hlpr.sys<br/>Main kernel driver"]
        PCI_FILTER_SYS["pcifilter.sys<br/>PCI filter driver"]
        DRIVER_INF["Driver .inf files<br/>Installation metadata"]
    end
    
    subgraph "Artifact Storage"
        GITHUB_ARTIFACTS["GitHub Actions Artifacts<br/>Temporary storage"]
        RELEASE_ASSETS["GitHub Release Assets<br/>Permanent distribution"]
    end
    
    ALPINE_KO --> GITHUB_ARTIFACTS
    ARCH_KO --> GITHUB_ARTIFACTS
    DEBIAN_KO --> GITHUB_ARTIFACTS
    CENTOS_KO --> GITHUB_ARTIFACTS
    
    CHIPSEC_SYS --> GITHUB_ARTIFACTS
    PCI_FILTER_SYS --> GITHUB_ARTIFACTS
    DRIVER_INF --> GITHUB_ARTIFACTS
    
    GITHUB_ARTIFACTS --> RELEASE_ASSETS
```

Sources: [.github/workflows/tests.yml:132-137](), [.github/workflows/tests.yml:181-193]()

## Quality Assurance and Automation

CHIPSEC employs multiple automated quality assurance mechanisms to maintain code quality and prevent regressions.

### Pre-commit Hooks and Code Formatting

Basic code quality is enforced through pre-commit hooks:

```mermaid
graph LR
    subgraph "Pre-commit Hooks"
        EOF_FIXER["end-of-file-fixer<br/>Ensure final newlines"]
        TRAILING_WS["trailing-whitespace<br/>Remove trailing spaces"]
    end
    
    subgraph "Commit Process"
        DEV_COMMIT["Developer Commit"]
        HOOK_EXECUTION["Pre-commit Hook Execution"]
        HOOK_PASS["Hooks Pass"]
        HOOK_FAIL["Hooks Fail"]
    end
    
    subgraph "Outcomes"
        COMMIT_ACCEPTED["Commit Accepted"]
        COMMIT_REJECTED["Commit Rejected<br/>Fix required"]
    end
    
    DEV_COMMIT --> HOOK_EXECUTION
    HOOK_EXECUTION --> EOF_FIXER
    HOOK_EXECUTION --> TRAILING_WS
    EOF_FIXER --> HOOK_PASS
    TRAILING_WS --> HOOK_PASS
    EOF_FIXER --> HOOK_FAIL
    TRAILING_WS --> HOOK_FAIL
    HOOK_PASS --> COMMIT_ACCEPTED
    HOOK_FAIL --> COMMIT_REJECTED
```

Sources: [.pre-commit-config.yaml:1-7]()

### Automated Dependency Management

Dependabot provides automated dependency updates across multiple package ecosystems:

```mermaid
graph TD
    subgraph "Dependency Ecosystems"
        GITHUB_ACTIONS["GitHub Actions<br/>Workflow dependencies"]
        DOCKER_DEPS["Docker Images<br/>Base image updates"]
        PIP_DEPS["Python Packages<br/>chipsec_tools/log_parser"]
    end
    
    subgraph "Update Schedule"
        DAILY_CHECK["Daily Schedule<br/>Automated scanning"]
        VULN_ALERT["Vulnerability Alert<br/>Emergency updates"]
    end
    
    subgraph "Update Process"
        CREATE_PR["Create Pull Request<br/>Dependency updates"]
        CI_VALIDATION["CI Pipeline Validation<br/>Automated testing"]
        AUTO_MERGE["Auto-merge<br/>Compatible updates"]
        MANUAL_REVIEW["Manual Review<br/>Breaking changes"]
    end
    
    GITHUB_ACTIONS --> DAILY_CHECK
    DOCKER_DEPS --> DAILY_CHECK
    PIP_DEPS --> DAILY_CHECK
    
    DAILY_CHECK --> CREATE_PR
    VULN_ALERT --> CREATE_PR
    CREATE_PR --> CI_VALIDATION
    CI_VALIDATION --> AUTO_MERGE
    CI_VALIDATION --> MANUAL_REVIEW
```

Sources: [.github/dependabot.yml:1-17]()

### Runtime Security Hardening

All CI/CD workflows implement runtime security hardening through `step-security/harden-runner`, which provides:

- Egress policy auditing to monitor and control outbound network traffic
- Process monitoring for unexpected command execution
- File system access monitoring for unauthorized file modifications
- Network request auditing for supply chain attack detection

This security layer is consistently applied across all workflows [.github/workflows/tests.yml:34-37](), [.github/workflows/codeql.yml:29-32](), [.github/workflows/scorecards.yml:33-36](), providing a unified security posture for the entire CI/CD infrastructure.

Sources: [.github/workflows/tests.yml:34-37](), [.github/workflows/codeql.yml:29-32](), [.github/workflows/scorecards.yml:33-36](), [.github/workflows/dependency-review.yml:19-22]()

---

# Page: DKMS Integration

# DKMS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec-manual.pdf](chipsec-manual.pdf)
- [chipsec/VERSION](chipsec/VERSION)
- [debian/changelog](debian/changelog)
- [debian/chipsec-dkms.dkms](debian/chipsec-dkms.dkms)
- [debian/compat](debian/compat)
- [debian/control](debian/control)
- [debian/rules](debian/rules)
- [drivers/linux/dkms.conf](drivers/linux/dkms.conf)

</details>



DKMS (Dynamic Kernel Module Support) integration provides automatic compilation and installation of the CHIPSEC kernel module across different kernel versions. This system ensures that the kernel driver remains compatible when the system kernel is updated, eliminating the need for manual driver recompilation. For information about the kernel driver implementation itself, see [Kernel Drivers](#2.4). For build system details, see [Build System](#5.1).

## DKMS Configuration

The DKMS integration is configured through several key files that define how the kernel module should be built, installed, and managed across kernel updates.

### Core DKMS Configuration

The primary DKMS configuration is defined in [drivers/linux/dkms.conf:1-8](), which specifies the build parameters for the `chipsec` kernel module:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MAKE` | `make -C . KSRC=/lib/modules/${kernelver}/build` | Build command with kernel source path |
| `CLEAN` | `make clean -C .` | Cleanup command |
| `BUILT_MODULE_NAME` | `chipsec` | Name of the compiled module |
| `BUILT_MODULE_LOCATION` | `.` | Source directory location |
| `PACKAGE_NAME` | `chipsec` | DKMS package identifier |
| `DEST_MODULE_LOCATION` | `/extra` | Installation directory in kernel tree |
| `PACKAGE_VERSION` | `1.13.13` | Module version from [chipsec/VERSION:1]() |
| `AUTOINSTALL` | `no` | Manual installation control |

The configuration uses the standard Linux kernel build system, referencing `/lib/modules/${kernelver}/build` to ensure compatibility with the target kernel version.

**Sources:** [drivers/linux/dkms.conf:1-8](), [chipsec/VERSION:1]()

## Debian Package Integration

CHIPSEC provides dedicated Debian packaging that integrates DKMS functionality through a separate `chipsec-dkms` package.

### Package Structure

The Debian control file defines two related packages in [debian/control:9-21]():

```mermaid
graph TD
    subgraph "Debian Packages"
        MAIN["chipsec<br/>Main Package"]
        DKMS["chipsec-dkms<br/>DKMS Source Package"]
    end
    
    subgraph "Dependencies"
        PYTHON["python3, setuptools"]
        DKMS_DEPS["dkms, nasm, gcc"]
        KERNEL["kernel headers"]
    end
    
    subgraph "Installation Locations"
        BIN["/usr/bin/chipsec_*"]
        LIB["/usr/lib/python3/chipsec"]
        SRC["/usr/src/chipsec-VERSION"]
        MOD["/lib/modules/KERNEL/extra/chipsec.ko"]
    end
    
    MAIN --> PYTHON
    MAIN -.->|recommends| DKMS
    DKMS --> DKMS_DEPS
    DKMS --> KERNEL
    
    MAIN --> BIN
    MAIN --> LIB
    DKMS --> SRC
    SRC --> MOD
```

The `chipsec` package contains the Python framework and utilities, while `chipsec-dkms` provides the kernel module source code and DKMS integration. The main package recommends but does not require DKMS, allowing installation without kernel driver capabilities.

**Sources:** [debian/control:9-21]()

### Build Integration

The Debian build process in [debian/rules:12-35]() integrates DKMS through the `--with dkms` option:

- Uses `dh $@ --with python3 --with dkms --buildsystem=pybuild` for build automation
- Installs driver source to `/usr/src/$(DEB_SOURCE)-$(DEB_VERSION_UPSTREAM)` 
- Executes `dh_dkms -V` for version-aware DKMS integration
- Separates Python installation (`--skip-driver`) from kernel module packaging

**Sources:** [debian/rules:12-35]()

### DKMS Package Configuration

The Debian-specific DKMS configuration in [debian/chipsec-dkms.dkms:1-6]() differs from the core configuration:

```mermaid
graph LR
    subgraph "DKMS Configurations"
        CORE["drivers/linux/dkms.conf<br/>AUTOINSTALL=no<br/>Manual Control"]
        DEB["debian/chipsec-dkms.dkms<br/>AUTOINSTALL=yes<br/>Automatic Install"]
    end
    
    subgraph "Build Commands"
        CORE_BUILD["make -C . KSRC=/lib/modules/\${kernelver}/build"]
        DEB_BUILD["KVERSION=\$kernelver make"]
    end
    
    CORE --> CORE_BUILD
    DEB --> DEB_BUILD
```

This enables automatic installation when using Debian packages while maintaining manual control for direct DKMS usage.

**Sources:** [debian/chipsec-dkms.dkms:1-6]()

## DKMS Workflow

The DKMS integration follows a standardized workflow for kernel module management across kernel updates.

### Installation Process

```mermaid
sequenceDiagram
    participant USER as "User/Package Manager"
    participant DKMS as "DKMS System"
    participant KERN as "Kernel Build System" 
    participant MOD as "Module Location"
    
    USER->>DKMS: Install chipsec-dkms package
    DKMS->>DKMS: Copy source to /usr/src/chipsec-VERSION
    DKMS->>DKMS: Read dkms.conf configuration
    DKMS->>KERN: Execute MAKE command
    KERN->>KERN: Compile against current kernel
    KERN->>DKMS: Return compiled chipsec.ko
    DKMS->>MOD: Install to /lib/modules/KERNEL/extra/
    DKMS->>DKMS: Update module database
    DKMS->>USER: Installation complete
```

### Kernel Update Handling

When the system kernel is updated, DKMS automatically rebuilds the module:

1. **Trigger Detection**: DKMS hooks detect new kernel installation
2. **Source Preparation**: Located source in `/usr/src/chipsec-VERSION`
3. **Build Execution**: Run `make -C . KSRC=/lib/modules/${kernelver}/build`
4. **Module Installation**: Place compiled module in new kernel's module directory
5. **Dependency Update**: Update module dependency information

**Sources:** [drivers/linux/dkms.conf:1-8]()

## Module Management

DKMS provides standard commands for managing the CHIPSEC kernel module:

| Command | Purpose |
|---------|---------|
| `dkms status chipsec` | Check module status across kernels |
| `dkms build chipsec/VERSION` | Build module for current kernel |
| `dkms install chipsec/VERSION` | Install built module |
| `dkms remove chipsec/VERSION --all` | Remove from all kernels |

The module installs to `/lib/modules/$(uname -r)/extra/chipsec.ko` and can be loaded with `modprobe chipsec` once installed.

## Version Management

Version synchronization between DKMS configuration and the main codebase is maintained through:

- [chipsec/VERSION:1]() contains the authoritative version string
- [drivers/linux/dkms.conf:7]() must match this version for consistency  
- [debian/rules:31-32]() uses `DEB_VERSION_UPSTREAM` for source directory naming
- Package managers update both simultaneously during releases

This ensures that DKMS package versions align with CHIPSEC framework versions for proper dependency tracking and update management.

**Sources:** [chipsec/VERSION:1](), [drivers/linux/dkms.conf:7](), [debian/rules:31-32]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README](README)
- [README.md](README.md)
- [docs/sphinx/index.rst](docs/sphinx/index.rst)
- [docs/sphinx/start/Contact.rst](docs/sphinx/start/Contact.rst)

</details>



This document provides comprehensive guidance for developers and contributors to the CHIPSEC project, covering the development workflow, contribution process, coding standards, and community resources. It outlines the team structure, communication channels, and technical requirements for participating in CHIPSEC development.

For information about the build system and packaging, see [Build System](#5.1). For details about CI/CD pipelines and testing infrastructure, see [CI/CD and Testing](#5.2).

## Development Workflow and Contribution Process

CHIPSEC follows a standard GitHub-based development workflow with specific requirements for contribution quality and security.

### Contribution Workflow

```mermaid
flowchart TD
    DEV["Developer"] --> FORK["Fork Repository"]
    FORK --> CLONE["Clone Fork Locally"]
    CLONE --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Implement Changes"]
    CODE --> TEST["Test Changes"]
    TEST --> COMMIT["Commit with DCO Sign-off"]
    COMMIT --> SIGN["Sign Commit (Required Q3 2025+)"]
    SIGN --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    PR --> REVIEW["Code Review Process"]
    REVIEW --> CI["CI/CD Pipeline"]
    CI --> MERGE["Merge to Main"]
    
    REVIEW --> FEEDBACK["Address Feedback"]
    FEEDBACK --> CODE
    CI --> CIFIX["Fix CI Issues"]
    CIFIX --> CODE
```

**Contribution Requirements Workflow**

Sources: [README.md:1-18](), [CONTRIBUTING.md:1-59]()

### Signed Commits and DCO Requirements

CHIPSEC has evolving requirements for contribution verification:

| Requirement | Timeline | Description |
|-------------|----------|-------------|
| DCO Sign-off | Current | All commits must include `Signed-off-by` line |
| GPG/SSH/S/MIME Signed Commits | Q3 2025+ | All commits must be cryptographically signed |

The Developer Certificate of Origin (DCO) certification process requires contributors to add a sign-off line to every commit:

```
Signed-off-by: Joe Smith <joe.smith@email.com>
```

This can be automated using `git commit -s` when `user.name` and `user.email` are properly configured.

Sources: [README.md:1-18](), [CONTRIBUTING.md:5-59]()

## Team Structure and Roles

### Core Development Team

```mermaid
graph TB
    subgraph "Leadership"
        ORIGINAL["Original Author<br/>Yuriy Bulygin (@c7zero)"]
    end
    
    subgraph "Current Core Developers"
        SARA["Sara Batllori<br/>(@Sae86)"]
        AARON["Aaron Frinzell<br/>(@frinzell)"]
        NATHANIEL["Nathaniel Mitchell<br/>(@npmitche)"]
        DAN["Dan Scott<br/>(@dscott90)"]
        JUN["Jun Zhou<br/>(@jun2zhou)"]
    end
    
    subgraph "Current Contributors"
        ERIK["Erik Bjorge<br/>(@ErikBjorge)"]
        IGNACIO["Ignacio Hernandez<br/>(@iherna2)"]
        BRENT["Brent Holtsclaw<br/>(@BrentHoltsclaw)"]
        GABRIEL["Gabriel Kerneis<br/>(@kerneis-anssi)<br/>AMD Support"]
    end
    
    subgraph "Previous Contributors"
        PREV["Nick Armour, Oleksandr Bazhaniuk<br/>Jeff Forristal, Andrew Furtak<br/>Oscar Gomez, Mikhail Gorobets<br/>Kevin Jacobs, Moonjung Kyung<br/>John Loucaides, Kevin Sun<br/>Thiébaud Weksteen"]
    end
    
    ORIGINAL --> SARA
    ORIGINAL --> AARON
    ORIGINAL --> NATHANIEL
    ORIGINAL --> DAN
    ORIGINAL --> JUN
```

**Development Team Hierarchy**

Sources: [AUTHORS:1-37]()

### Contribution Types and Responsibilities

| Role | Responsibilities | Access Level |
|------|-----------------|--------------|
| Core Developers | Architecture decisions, code review, release management | Write access to main repository |
| Contributors | Feature implementation, bug fixes, documentation | Pull request based contributions |
| AMD Specialist | AMD platform support, AMD-specific issues | Specialized domain expertise |
| Previous Contributors | Historical knowledge, occasional consultation | Alumni status |

Sources: [AUTHORS:8-33]()

## Communication Channels and Community

### Primary Communication Channels

```mermaid
graph LR
    subgraph "Development Channels"
        GITHUB["GitHub Issues<br/>github.com/chipsec/chipsec/issues"]
        PR["Pull Requests<br/>github.com/chipsec/chipsec/pulls"]
        EMAIL["Email<br/>chipsec@intel.com"]
    end
    
    subgraph "Community Channels"
        DISCORD["Discord Server<br/>discord.gg/NvxdPe8RKt"]
        MAILING["Mailing List<br/>oe-chipsec@lists.linux.dev"]
        TWITTER_R["Twitter Releases<br/>@ChipsecR"]
        TWITTER_G["Twitter General<br/>@Chipsec"]
    end
    
    subgraph "Specialized Support"
        AMD["AMD Support<br/>Gabriel.Kerneis@ssi.gouv.fr"]
    end
    
    GITHUB --> DISCORD
    PR --> MAILING
    EMAIL --> AMD
```

**Communication Channel Architecture**

Sources: [README.md:52-70](), [docs/sphinx/start/Contact.rst:1-33]()

### Contact Information and Support

| Channel | Purpose | Address/Link |
|---------|---------|--------------|
| GitHub Issues | Bug reports, feature requests | github.com/chipsec/chipsec/issues |
| GitHub Pull Requests | Code contributions | github.com/chipsec/chipsec/pulls |
| Email | General questions, suggestions | chipsec@intel.com |
| Discord | Real-time community discussion | discord.gg/NvxdPe8RKt |
| Mailing List | Technical discussions | oe-chipsec@lists.linux.dev |
| Twitter (Releases) | Release announcements | @ChipsecR |
| Twitter (General) | General project updates | @Chipsec |
| AMD Support | AMD-specific issues | Gabriel.Kerneis@ssi.gouv.fr |

Sources: [README.md:55-70](), [docs/sphinx/start/Contact.rst:6-32]()

## Development Environment and Standards

### Development Setup Requirements

CHIPSEC development requires understanding of the multi-layered architecture and cross-platform compatibility requirements:

```mermaid
graph TB
    subgraph "Development Environment"
        OS["Operating System<br/>Windows/Linux/UEFI"]
        PYTHON["Python Environment<br/>Package Dependencies"]
        KERNEL["Kernel Development<br/>Driver Compilation"]
        TOOLS["Development Tools<br/>Git, Compilers"]
    end
    
    subgraph "Code Organization"
        CORE["Core Framework<br/>chipsec/"]
        MODULES["Security Modules<br/>chipsec/modules/"]
        HAL["Hardware Abstraction<br/>chipsec/hal/"]
        HELPERS["OS Helpers<br/>chipsec/helper/"]
        DRIVERS["Kernel Drivers<br/>drivers/"]
    end
    
    subgraph "Documentation"
        SPHINX["Sphinx Documentation<br/>docs/sphinx/"]
        MANUAL["User Manual<br/>chipsec-manual.pdf"]
        INLINE["Inline Documentation<br/>Docstrings"]
    end
    
    OS --> PYTHON
    PYTHON --> KERNEL
    KERNEL --> TOOLS
    
    TOOLS --> CORE
    CORE --> MODULES
    MODULES --> HAL
    HAL --> HELPERS
    HELPERS --> DRIVERS
    
    DRIVERS --> SPHINX
    SPHINX --> MANUAL
    MANUAL --> INLINE
```

**Development Environment Architecture**

### Version Control and Release Management

CHIPSEC follows semantic versioning with specific conventions:

| Version Component | Purpose | Change Trigger |
|------------------|---------|----------------|
| Major | Breaking changes | API/architecture changes |
| Minor | Feature additions | New modules, argument changes |
| Patch | Bug fixes | Compatibility fixes |

The project maintains backward compatibility within minor versions, with breaking changes reserved for major version updates.

Sources: [README.md:36-41]()

## Licensing and Legal Requirements

### License Structure

CHIPSEC is licensed under GNU General Public License version 2 (GPL-2.0), which requires:

- Source code availability for all distributions
- Derivative works must be GPL-2.0 licensed
- No warranty or liability protection
- Attribution to original authors required

### Legal Compliance Requirements

| Requirement | Description | Implementation |
|-------------|-------------|----------------|
| GPL-2.0 Compliance | All code must be GPL-2.0 compatible | License headers in source files |
| DCO Sign-off | Developer Certificate of Origin | `Signed-off-by` in commit messages |
| Signed Commits | Cryptographic verification (Q3 2025+) | GPG/SSH/S/MIME signatures |
| Attribution | Credit to original authors | AUTHORS file maintenance |

Sources: [LICENSE:1-339](), [CONTRIBUTING.md:13-59]()

## Testing and Quality Assurance

### Testing Requirements

Contributors must ensure their changes pass all existing tests and add appropriate tests for new functionality. The testing process includes:

- Unit tests for new modules and functions
- Integration tests for hardware abstraction layers
- Cross-platform compatibility verification
- Security assessment module validation

### Code Quality Standards

CHIPSEC maintains high code quality through:

- Consistent coding style and formatting
- Comprehensive documentation requirements
- Security-focused code review process
- Automated testing and validation

For detailed information about the automated testing infrastructure, see [CI/CD and Testing](#5.2).

Sources: [docs/sphinx/index.rst:85-103]()

## Contribution Process and Guidelines

### Pull Request Process

1. **Preparation**: Fork repository and create feature branch
2. **Development**: Implement changes with appropriate tests
3. **Documentation**: Update relevant documentation
4. **Commit**: Use DCO sign-off with descriptive messages
5. **Submission**: Create pull request with detailed description
6. **Review**: Address feedback from core developers
7. **Integration**: Merge after approval and CI validation

### Code Review Criteria

| Aspect | Requirements |
|--------|-------------|
| Functionality | Correct implementation of intended features |
| Security | No introduction of security vulnerabilities |
| Compatibility | Cross-platform compatibility maintained |
| Documentation | Adequate inline and external documentation |
| Testing | Appropriate test coverage for new code |
| Style | Consistent with existing codebase standards |

Sources: [docs/sphinx/start/Contact.rst:8-10](), [CONTRIBUTING.md:1-59]()