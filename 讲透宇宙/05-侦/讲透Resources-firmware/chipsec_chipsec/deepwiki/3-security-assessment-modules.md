<!-- source: DeepWiki mcp.deepwiki.com · repo chipsec/chipsec · page 3 Security Assessment Modules · fetched 2026-11-16 -->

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

