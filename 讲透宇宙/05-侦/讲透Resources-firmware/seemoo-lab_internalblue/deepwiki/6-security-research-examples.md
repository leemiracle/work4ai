<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/internalblue · page 6 Security Research Examples · fetched 2026-11-16 -->

# Security Research Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/eval_cyw20735/KNOB_PoC.py](examples/eval_cyw20735/KNOB_PoC.py)
- [examples/nexus5/KNOB_PoC.py](examples/nexus5/KNOB_PoC.py)
- [examples/nexus6p/KNOB_PoC.py](examples/nexus6p/KNOB_PoC.py)
- [examples/nexus6p/rand.py](examples/nexus6p/rand.py)
- [examples/nexus6p/randp.py](examples/nexus6p/randp.py)
- [examples/rpi3/KNOB_PoC.py](examples/rpi3/KNOB_PoC.py)
- [examples/rpi3p_rpi4/KNOB_PoC.py](examples/rpi3p_rpi4/KNOB_PoC.py)

</details>



This page documents security research examples and proof-of-concept implementations included with InternalBlue. These examples demonstrate the framework's capabilities for Bluetooth security research, vulnerability analysis, and hardware testing. The examples cover various attack techniques, platform-specific implementations, and analysis tools for Broadcom Bluetooth chips.

For information about the underlying framework architecture, see [Core Framework](#3). For platform-specific setup requirements, see [Platform-Specific Guides](#8).

## KNOB Attack Demonstrations

The Key Negotiation of Bluetooth (KNOB) attack examples demonstrate how InternalBlue can be used to implement and test Bluetooth encryption key negotiation vulnerabilities. These proof-of-concept implementations force vulnerable devices to negotiate with minimal key entropy.

### Attack Implementation Architecture

```mermaid
graph TB
    subgraph "KNOB Attack Components"
        PATCH["Firmware Patches"]
        MONITOR["HCI Monitoring"]
        CLI["CLI Integration"]
        CALLBACK["HCI Callbacks"]
    end
    
    subgraph "Target Functions"
        ENCRYPT_REQ["lm_SendLmpEncryptKeySizeReq"]
        GLOBAL_VAR["Global Key Entropy Variable"]
        HCI_CMD["HCI_Read_Encryption_Key_Size"]
    end
    
    subgraph "Platform Cores"
        ADB["ADBCore (Android)"]
        HCI["HCICore (Linux/Pi)"]
    end
    
    PATCH --> ENCRYPT_REQ
    PATCH --> GLOBAL_VAR
    MONITOR --> HCI_CMD
    CALLBACK --> MONITOR
    CLI --> CALLBACK
    
    ADB --> PATCH
    HCI --> PATCH
```

Sources: [examples/nexus5/KNOB_PoC.py:1-98](), [examples/rpi3p_rpi4/KNOB_PoC.py:1-92]()

### Platform-Specific Implementations

Each KNOB proof-of-concept is tailored to specific hardware platforms with different memory addresses and patching requirements:

| Platform | Core Class | Key Function Address | Global Variable Address | Special Considerations |
|----------|------------|---------------------|------------------------|----------------------|
| Nexus 5 | `ADBCore` | `0x5AED0` | `0x203797` | Android-specific |
| Nexus 6P | `ADBCore` | N/A (crashes) | `0x204147` | Function patch disabled |
| Raspberry Pi 3 | `HCICore` | `0x689F0` | `0x204127` | Linux BlueZ integration |
| Raspberry Pi 3+/4 | `HCICore` | `0x3B3D4` | `0x204A5F` | Updated memory layout |
| CYW20735 Eval | `HCICore` | `0x7402A` | `0x280F13` | Evaluation board |

Sources: [examples/nexus5/KNOB_PoC.py:43-47](), [examples/nexus6p/KNOB_PoC.py:46](), [examples/rpi3/KNOB_PoC.py:38-42](), [examples/rpi3p_rpi4/KNOB_PoC.py:38-42](), [examples/eval_cyw20735/KNOB_PoC.py:38-42]()

### KNOB Attack Implementation Flow

```mermaid
sequenceDiagram
    participant SCRIPT as "KNOB_PoC.py"
    participant CORE as "InternalBlue Core"
    participant FW as "Bluetooth Firmware"
    participant CLI as "InternalBlue CLI"
    
    SCRIPT->>CORE: Initialize platform core
    SCRIPT->>CORE: patchRom(function_addr, asm_patch)
    SCRIPT->>CORE: writeMem(global_var_addr, 0x01)
    SCRIPT->>CORE: registerHciCallback(hciKnobCallback)
    
    Note over SCRIPT,FW: Attack is now active
    
    CLI->>CORE: knob --hnd 0x0c
    CORE->>FW: HCI_Read_Encryption_Key_Size
    FW->>CORE: HCI Event Response
    CORE->>CLI: Display key size result
```

Sources: [examples/nexus5/KNOB_PoC.py:31-48](), [examples/rpi3p_rpi4/KNOB_PoC.py:27-42]()

### HCI Monitoring and Callback System

The KNOB examples implement sophisticated HCI monitoring through callback functions that parse encryption key size responses:

```mermaid
graph LR
    subgraph "HCI Event Processing"
        EVENT["HCI Event 0x0e"]
        PARSE["Parse Command Complete"]
        CHECK["Check Command 0x1408"]
        RESULT["Extract Key Size"]
    end
    
    subgraph "Callback Function Components"
        FILTER["hciKnobCallback"]
        VALIDATE["Event Type Validation"]
        EXTRACT["Data Extraction"]
        LOG["Result Logging"]
    end
    
    EVENT --> FILTER
    FILTER --> VALIDATE
    VALIDATE --> PARSE
    PARSE --> CHECK
    CHECK --> EXTRACT
    EXTRACT --> RESULT
    RESULT --> LOG
```

Sources: [examples/nexus5/KNOB_PoC.py:72-89](), [examples/rpi3p_rpi4/KNOB_PoC.py:66-83]()

The callback implementation in `hciKnobCallback` function monitors for HCI Command Complete events (`0x0e`) containing responses to `HCI_Read_Encryption_Key_Size` commands (`0x1408`) and extracts the negotiated key size from the response data.

## Random Number Generator Analysis

InternalBlue includes sophisticated tools for analyzing the random number generation capabilities of Bluetooth hardware. These examples demonstrate both hardware RNG and pseudo-random register analysis.

### Hardware RNG Analysis Architecture

```mermaid
graph TB
    subgraph "RNG Analysis Components"
        ASM["Assembly Snippets"]
        MEM["Memory Management"] 
        HCI["HCI Event System"]
        DATA["Data Collection"]
    end
    
    subgraph "Hardware Interfaces"
        RNG_REG["RNG Status Register (0x314008)"]
        REQ_REG["RNG Request Register (0x314004)"]
        VAL_REG["RNG Value Register (0x31400c)"]
        PSEUDO["Pseudo-Random Registers"]
    end
    
    subgraph "Analysis Pipeline"
        PATCH["Firmware Patching"]
        COLLECT["Data Collection Loop"]
        VALIDATE["Data Validation"]
        EXPORT["File Export"]
    end
    
    ASM --> RNG_REG
    ASM --> REQ_REG  
    ASM --> VAL_REG
    ASM --> PSEUDO
    
    PATCH --> ASM
    COLLECT --> MEM
    VALIDATE --> DATA
    EXPORT --> DATA
```

Sources: [examples/nexus6p/rand.py:41-127](), [examples/nexus6p/randp.py:35-113]()

### RNG Collection Implementation

The hardware RNG analysis uses inline assembly to directly access Broadcom's random number generation hardware:

```mermaid
flowchart TD
    START["Assembly Snippet Launch"]
    WAIT["Wait for RNG Ready (0x200fffff)"]
    REQUEST["Request New Entropy (0x314004=1)"]
    READ["Read RNG Value (0x31400c)"]
    STORE["Store to Memory Buffer"]
    MARK["Add Validation Byte (0x42)"]
    LOOP["Loop for Specified Rounds"]
    NOTIFY["Send HCI 'RAND' Event"]
    
    START --> WAIT
    WAIT --> REQUEST
    REQUEST --> READ
    READ --> STORE
    STORE --> MARK
    MARK --> LOOP
    LOOP --> WAIT
    LOOP --> NOTIFY
```

Sources: [examples/nexus6p/rand.py:69-98](), [examples/nexus6p/rand.py:102-124]()

### Memory Layout and Configuration

The RNG analysis tools use specific memory regions and configuration constants:

| Component | Address/Value | Purpose | File Reference |
|-----------|---------------|---------|----------------|
| `ASM_LOCATION_RNG` | `0x21F000` | Assembly code location | [rand.py:41]() |
| `MEM_RNG` | `ASM_LOCATION_RNG + 0xf0` | Data storage buffer | [rand.py:42]() |
| `MEM_ROUNDS` | `0x1000` | Collection iterations | [rand.py:43]() |
| `FUN_RNG` | `0x55FD6` | Original RNG function | [rand.py:44]() |
| Validation byte | `0x42` | Data integrity marker | [rand.py:91]() |

Sources: [examples/nexus6p/rand.py:41-44](), [examples/nexus6p/randp.py:35-39]()

### Pseudo-Random Register Analysis

The framework includes tools for analyzing various pseudo-random registers available in Broadcom chips:

```mermaid
graph LR
    subgraph "Pseudo-Random Sources"
        NBTC["dc_nbtc_clk_adr (0x318088)"]
        TIMER["timer1value_adr (0x32A004)"]
        FHOUT["dc_fhout_adr (0x3186A0)"]
        AGC["agcStatus_adr (0x31FC34)"]
        ANGLE["rxInitAngle_adr (0x31FFA0)"]
        FREQ["spurFreqErr1_adr (0x31F8A4)"]
        PSK["rxPskPhErr5_adr (0x31FD48)"]
    end
    
    subgraph "Analysis Process"
        SELECT["Register Selection"]
        SAMPLE["Continuous Sampling"]  
        VALIDATE["Data Validation"]
        EXPORT["Binary Export"]
    end
    
    NBTC --> SELECT
    TIMER --> SELECT
    FHOUT --> SELECT
    AGC --> SELECT
    ANGLE --> SELECT
    FREQ --> SELECT
    PSK --> SELECT
    
    SELECT --> SAMPLE
    SAMPLE --> VALIDATE
    VALIDATE --> EXPORT
```

Sources: [examples/nexus6p/randp.py:39-47]()

### Data Collection and Validation Pipeline

The RNG analysis implements a robust data collection pipeline with integrity validation:

```mermaid
sequenceDiagram
    participant SCRIPT as "RNG Script"
    participant CORE as "InternalBlue Core"  
    participant ASM as "Assembly Code"
    participant HW as "RNG Hardware"
    
    SCRIPT->>CORE: writeMem(ASM_LOCATION_RNG, code)
    SCRIPT->>CORE: patchRom(FUN_RNG, "bx lr")
    SCRIPT->>CORE: registerHciCallback(rngStatusCallback)
    
    loop Collection Rounds
        SCRIPT->>CORE: launchRam(ASM_LOCATION_RNG)
        ASM->>HW: Read RNG registers
        ASM->>CORE: Send 'RAND' HCI event
        CORE->>SCRIPT: Trigger callback
        SCRIPT->>CORE: readMem(MEM_RNG, data_size)
        SCRIPT->>SCRIPT: Validate 0x42 markers
    end
    
    SCRIPT->>SCRIPT: Export to binary file
```

Sources: [examples/nexus6p/rand.py:172-233](), [examples/nexus6p/randp.py:152-213]()

The validation system inserts `0x42` bytes every fifth position to detect memory corruption from other processes, ensuring data integrity during collection periods.

## Common Implementation Patterns

### Platform Detection and Core Selection

All security research examples follow a consistent pattern for platform detection and core initialization:

```mermaid
graph TD
    IMPORT["Import Platform Cores"]
    DETECT["Detect Available Devices"]
    SELECT["Select First Device"]
    CONNECT["Establish Connection"]
    VALIDATE["Validate Connection"]
    
    IMPORT --> DETECT
    DETECT --> SELECT
    SELECT --> CONNECT
    CONNECT --> VALIDATE
    
    subgraph "Core Types"
        ADB["ADBCore (Android)"]
        HCI["HCICore (Linux/Embedded)"]
    end
    
    IMPORT --> ADB
    IMPORT --> HCI
```

Sources: [examples/nexus5/KNOB_PoC.py:31-37](), [examples/rpi3p_rpi4/KNOB_PoC.py:27-33]()

### Assembly Integration and Memory Management

The examples demonstrate sophisticated assembly code integration using the `pwnlib.asm` module and InternalBlue's memory management capabilities:

| Operation | Method | Usage Pattern |
|-----------|--------|---------------|
| Code Assembly | `asm(code, vma=address)` | Compile ARM assembly |
| ROM Patching | `patchRom(address, patch)` | Modify firmware functions |
| Memory Writing | `writeMem(address, data)` | Write to RAM |
| Memory Reading | `readMem(address, length)` | Read from memory |
| RAM Execution | `launchRam(address)` | Execute custom code |

Sources: [examples/rpi3p_rpi4/KNOB_PoC.py:38-39](), [examples/nexus6p/rand.py:142-159]()

### HCI Event Handling and CLI Integration

The security research examples showcase advanced HCI event handling and CLI integration patterns:

```mermaid
graph TB
    subgraph "Event Handling"
        REGISTER["registerHciCallback()"]
        CALLBACK["Custom Callback Function"]
        PARSE["Event Parsing Logic"]
        RESPONSE["Response Processing"]
    end
    
    subgraph "CLI Integration"
        CMDSET["CommandSet Class"]
        PARSER["Argument Parser"]
        COMMAND["CLI Command Method"]
        NAMESPACE["CLI Namespace"]
    end
    
    REGISTER --> CALLBACK
    CALLBACK --> PARSE
    PARSE --> RESPONSE
    
    CMDSET --> PARSER
    PARSER --> COMMAND
    COMMAND --> NAMESPACE
    
    RESPONSE --> COMMAND
```

Sources: [examples/nexus5/KNOB_PoC.py:61-69](), [examples/rpi3p_rpi4/KNOB_PoC.py:55-63](), [examples/nexus5/KNOB_PoC.py:92-97]()

These examples provide comprehensive templates for implementing security research tools using InternalBlue's capabilities, demonstrating both attack implementation and hardware analysis techniques across multiple Broadcom Bluetooth platforms.

---

