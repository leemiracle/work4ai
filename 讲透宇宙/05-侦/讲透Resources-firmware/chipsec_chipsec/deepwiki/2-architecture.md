<!-- source: DeepWiki mcp.deepwiki.com · repo chipsec/chipsec · page 2 Architecture · fetched 2026-11-16 -->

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

