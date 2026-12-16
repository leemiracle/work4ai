<!-- source: DeepWiki mcp.deepwiki.com · repo zyantific/zydis · page 3 Support Libraries and Utilities · fetched 2026-11-17 -->

# Support Libraries and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [include/Zydis/Defines.h](include/Zydis/Defines.h)
- [include/Zydis/Generated/EnumRegister.h](include/Zydis/Generated/EnumRegister.h)
- [include/Zydis/Internal/String.h](include/Zydis/Internal/String.h)
- [include/Zydis/Mnemonic.h](include/Zydis/Mnemonic.h)
- [include/Zydis/Register.h](include/Zydis/Register.h)
- [include/Zydis/ShortString.h](include/Zydis/ShortString.h)
- [include/Zydis/Utils.h](include/Zydis/Utils.h)
- [resources/VersionInfo.rc](resources/VersionInfo.rc)
- [src/Generated/EnumRegister.inc](src/Generated/EnumRegister.inc)
- [src/Generated/RegisterLookup.inc](src/Generated/RegisterLookup.inc)
- [src/Register.c](src/Register.c)
- [src/String.c](src/String.c)
- [src/Utils.c](src/Utils.c)

</details>



This document provides an overview of the support libraries and auxiliary utility functions that complement the main Zydis disassembler and code generation capabilities. These components provide essential services for the core decoder, encoder, and formatter components while also offering valuable functionality for consumers of the Zydis library.

For information about the core library architecture, see [Architecture Overview](#2). For details about the primary Zycore dependency, see [Zycore Dependency](#3.1).

## Overview of Support Components

Zydis includes several utility components that provide critical functionality for working with x86/x86-64 architecture concepts:

```mermaid
graph TD
    subgraph "Support Libraries and Utilities"
        direction LR
        
        Register["Register Utilities<br/>Register information system"]
        Address["Address Utilities<br/>Address calculation"]
        String["String Utilities<br/>Efficient string operations"]
        
        Register -.-> Constants["Register Constants<br/>Types, classes, and names"]
        Register -.-> RegFunctions["Register Functions<br/>Information retrieval"]
        
        Address -.-> AbsAddress["Absolute Address Calculation<br/>Calculate jump targets and memory addresses"]
        Address -.-> ContextAddress["Context-Aware Address Calculation<br/>Uses register values"]
        
        String -.-> ShortString["ShortString<br/>Compact string storage"]
        String -.-> StrFormat["String Formatting<br/>Number formatting utilities"]
    end
    
    Constants --> RegFunctions
    AbsAddress --> ContextAddress
    ShortString --> StrFormat
```

Sources: [include/Zydis/Register.h:1-337](). [include/Zydis/Utils.h:1-111](). [include/Zydis/ShortString.h:1-93]().

## Register Utilities

The Register utilities provide comprehensive information about processor registers in the x86/x86-64 architecture.

### Register Information System

The Register module enables querying detailed information about CPU registers, including their classification, size, relationships, and textual representations.

```mermaid
classDiagram
    class ZydisRegister {
        ZYDIS_REGISTER_NONE
        ZYDIS_REGISTER_AL
        ZYDIS_REGISTER_CL
        ...
        ZYDIS_REGISTER_ZMM31
        ZYDIS_REGISTER_K0
        ...
    }
    
    class ZydisRegisterClass {
        ZYDIS_REGCLASS_INVALID
        ZYDIS_REGCLASS_GPR8
        ZYDIS_REGCLASS_GPR16
        ZYDIS_REGCLASS_GPR32
        ZYDIS_REGCLASS_GPR64
        ZYDIS_REGCLASS_X87
        ZYDIS_REGCLASS_MMX
        ZYDIS_REGCLASS_XMM
        ZYDIS_REGCLASS_YMM
        ZYDIS_REGCLASS_ZMM
        ...
    }
    
    class ZydisRegisterContext {
        ZyanU64 values[ZYDIS_REGISTER_MAX_VALUE + 1]
    }
    
    ZydisRegister --|> ZydisRegisterClass : classified into
    ZydisRegister --o ZydisRegisterContext : stored in
```

Sources: [include/Zydis/Register.h:48-196](). [include/Zydis/Register.h:210-220](). [include/Zydis/Generated/EnumRegister.h:1-322]().

### Key Register Functions

The Register module provides several functions for working with register information:

| Function | Description |
|----------|-------------|
| `ZydisRegisterEncode` | Returns a register value based on class and ID |
| `ZydisRegisterGetId` | Gets the numeric ID of a register within its class |
| `ZydisRegisterGetClass` | Returns the register class for a given register |
| `ZydisRegisterGetWidth` | Gets the bit width of a register in the current mode |
| `ZydisRegisterGetLargestEnclosing` | Gets the largest register that encloses the given register |
| `ZydisRegisterGetString` | Returns the textual representation of a register |
| `ZydisRegisterClassGetWidth` | Gets the bit width of an entire register class |

Sources: [src/Register.c:97-297](). [include/Zydis/Register.h:246-296]().

### Implementation Details

The register information system utilizes several generated lookup tables to efficiently map between register enumerations, classes, and properties:

1. `STR_REGISTERS` - Contains string representations of all registers
2. `REG_LOOKUP` - Maps registers to their classes, IDs, and bit widths
3. `REG_CLASS_LOOKUP` - Contains information about register classes

This design allows for high-performance register information retrieval without complex conditional logic.

Sources: [src/Generated/EnumRegister.inc:1-290](). [src/Register.c:62-87](). [src/Generated/RegisterLookup.inc:1-270]().

## Address Calculation Utilities

The address calculation utilities provide functions to compute effective addresses for jump targets and memory operands.

### Absolute Address Calculation

The address calculation utilities allow you to determine the target address for:

- Jump and call instructions with relative addresses
- RIP/EIP-relative memory operands
- Absolute memory addresses with potential truncation based on address width

```mermaid
flowchart LR
    subgraph "Address Calculation"
        direction TB
        Instruction["ZydisDecodedInstruction"] --> |"Input"| Calculator["ZydisCalcAbsoluteAddress()"]
        Operand["ZydisDecodedOperand"] --> |"Input"| Calculator
        RuntimeAddr["Runtime Address"] --> |"Input"| Calculator
        Calculator --> |"Output"| TargetAddr["Target Address"]
    end
    
    subgraph "Example Scenarios"
        direction TB
        JMP["JMP rel32<br/>JMP +0x1234"] -.-> |"Relative instruction"| Calculator
        RIPRelative["MOV RAX, [RIP+0x1000]"] -.-> |"RIP-relative memory"| Calculator
        AbsoluteAddr["MOV RAX, [0x12345678]"] -.-> |"Absolute memory"| Calculator
    end
```

Sources: [src/Utils.c:41-122](). [include/Zydis/Utils.h:56-76]().

### Register Context-based Address Calculation

For more advanced scenarios, Zydis provides an extended version of the address calculation function that takes register values into account:

```mermaid
flowchart LR
    Instruction["ZydisDecodedInstruction"] --> |"Input"| ExtendedCalc["ZydisCalcAbsoluteAddressEx()"]
    Operand["ZydisDecodedOperand"] --> |"Input"| ExtendedCalc
    RuntimeAddr["Runtime Address"] --> |"Input"| ExtendedCalc
    RegContext["ZydisRegisterContext"] --> |"Input"| ExtendedCalc
    ExtendedCalc --> |"Output"| TargetAddr["Target Address"]
    
    Register["Register Access<br/>e.g., [RAX+RCX*4+0x10]"] -.-> ExtendedCalc
```

This is particularly useful for:
- Memory operands with base and index registers (e.g., `[RAX+RCX*4+0x10]`)
- Gather/scatter operations
- AGEN/MIB memory operands

Sources: [src/Utils.c:124-182](). [include/Zydis/Utils.h:94-97]().

## String Utilities

Zydis includes specialized string utilities optimized for working with assembly text representations.

### ShortString Type

The `ZydisShortString` struct provides a compact way to store strings in constant tables:

```mermaid
classDiagram
    class ZydisShortString {
        const char* data
        ZyanU8 size
    }
    
    class ZYDIS_MAKE_SHORTSTRING {
        Macro to create ShortString constants
    }
    
    ZYDIS_MAKE_SHORTSTRING ..> ZydisShortString : creates
```

This structure is particularly important for storing register names, mnemonic names, and other constant string data in the most memory-efficient way.

Sources: [include/Zydis/ShortString.h:59-69](). [include/Zydis/ShortString.h:84-85]().

### String Formatting Utilities

Zydis provides highly optimized string formatting functions for numeric conversions:

| Function | Description |
|----------|-------------|
| `ZydisStringAppendDecU` | Format unsigned integer to decimal |
| `ZydisStringAppendDecS` | Format signed integer to decimal |
| `ZydisStringAppendHexU` | Format unsigned integer to hexadecimal |
| `ZydisStringAppendHexS` | Format signed integer to hexadecimal |

These functions are designed for performance, using lookup tables and optimized algorithms rather than the standard library's formatting functions.

Sources: [src/String.c:46-56](). [src/String.c:113-305](). [include/Zydis/Internal/String.h:343-460]().

## Integration with Core Components

The support libraries and utilities are used extensively throughout the main Zydis components:

```mermaid
graph TD
    subgraph "Core Components"
        Decoder["Decoder"]
        Encoder["Encoder"]
        Formatter["Formatter"]
    end
    
    subgraph "Support Libraries & Utilities"
        RegisterUtils["Register Utilities"]
        AddressUtils["Address Utilities"]
        StringUtils["String Utilities"]
    end
    
    Decoder --> RegisterUtils
    Decoder --> AddressUtils
    
    Encoder --> RegisterUtils
    
    Formatter --> RegisterUtils
    Formatter --> StringUtils
    Formatter --> AddressUtils
    
    User["Library User"] --> AddressUtils
    User --> RegisterUtils
```

Key integration points include:
- The Formatter heavily relies on the string utilities for efficient text generation
- Register utilities are used across all components for register information
- Address calculation is used in the Decoder for resolving relative addresses and by library consumers

Sources: [include/Zydis/Utils.h:31-110](). [include/Zydis/Register.h:31-336](). [src/String.c:317-372]().

## Exported API Interface

Zydis carefully manages the exported API of these utility functions:

```mermaid
flowchart TB
    subgraph "Public API (ZYDIS_EXPORT)"
        register["ZydisRegisterXxx() functions<br/>Register information"]
        address["ZydisCalcAbsoluteAddress()<br/>ZydisCalcAbsoluteAddressEx()"]
    end
    
    subgraph "Internal Implementation"
        regImpl["Register implementation"]
        addrImpl["Address calculation implementation"]
        stringImpl["String utilities implementation"]
    end
    
    regImpl --> register
    addrImpl --> address
    stringImpl -.- |"Not directly exported"| Public
    
    Public["Public API"] --> register
    Public --> address
```

The `ZYDIS_EXPORT` macro is used to control which functions are exposed in the library's public interface, handling different build configurations including static builds and shared libraries.

Sources: [include/Zydis/Defines.h:59-69](). [include/Zydis/Register.h:247-323](). [include/Zydis/Utils.h:75-97]().

## Utility Design Principles

The support libraries and utilities in Zydis follow several key design principles:

1. **Performance-oriented**: Optimized for low overhead with techniques like lookup tables
2. **No dynamic allocation**: Utilities avoid dynamic memory allocation for better predictability
3. **Minimal dependencies**: Only rely on Zycore for foundational types and macros
4. **Architecture-aware**: Designed to handle x86/x86-64 architecture details correctly
5. **Configurable export**: API is carefully managed through export macros

These principles enable Zydis to maintain its position as a high-performance disassembler while providing a clean and usable interface for developers.

Sources: [src/String.c:67-154](). [src/Register.c:42-60](). [include/Zydis/Defines.h:35-74]().

---

