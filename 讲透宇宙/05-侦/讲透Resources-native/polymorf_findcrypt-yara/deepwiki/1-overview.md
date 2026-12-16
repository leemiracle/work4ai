<!-- source: DeepWiki mcp.deepwiki.com · repo polymorf/findcrypt-yara · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [findcrypt3.py](findcrypt3.py)
- [findcrypt3.rules](findcrypt3.rules)

</details>



This document provides a comprehensive technical reference for the findcrypt-yara system, an IDA Pro plugin designed to automatically detect cryptographic constants, algorithm implementations, and related patterns in binary executables using YARA pattern matching.

The plugin serves reverse engineers and malware analysts by identifying cryptographic primitives that might otherwise require manual analysis. For installation and setup procedures, see [Installation and Setup](#2). For detailed usage instructions, see [User Guide](#5).

## Purpose and Functionality

The findcrypt-yara plugin bridges IDA Pro's binary analysis capabilities with YARA's pattern matching engine to automatically identify cryptographic implementations in executable files. The system scans loaded binaries for known cryptographic constants, algorithm signatures, library function patterns, and API usage across multiple cryptographic libraries and frameworks.

**Core Detection Categories:**
- Mathematical primitives (big numbers, prime constants, CRC tables)
- Hash algorithm constants (MD5, SHA-1, SHA-256, SHA-512, RIPEMD-160, Whirlpool)
- Symmetric cipher implementations (AES/Rijndael, DES, Blowfish, TEA, Salsa20)
- Asymmetric cryptography patterns (RSA, DSA, ECC operations)
- Cryptographic library signatures (OpenSSL, Crypto++, Miracl, FGint, BigDig)
- Platform-specific crypto APIs (Windows CryptoAPI, Delphi DCP libraries)

Sources: [findcrypt3.rules:1-1574](), [README.md:1-16]()

## System Architecture

The plugin operates as a bridge between three primary domains: IDA Pro's disassembly environment, YARA's pattern matching capabilities, and the target binary's memory space.

### Core Component Interaction

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        A["idaapi"] --> B["Findcrypt_Plugin_t"]
        C["ida_bytes"] --> B
        D["idautils"] --> B
    end
    
    subgraph "Plugin Core"
        B --> E["search()"]
        E --> F["_get_memory()"]
        E --> G["get_rules_files()"]
        F --> H["yarasearch()"]
        G --> H
        H --> I["YaraSearchResultChooser"]
    end
    
    subgraph "YARA Engine"
        J["yara.compile()"] --> K["rules.match()"]
        G --> J
        K --> H
    end
    
    subgraph "Detection Rules"
        L["findcrypt3.rules"] --> G
        M["user-defined *.rules"] --> G
    end
    
    subgraph "Output"
        I --> N["idaapi.set_name()"]
        I --> O["idc.jumpto()"]
    end
```

Sources: [findcrypt3.py:113-232](), [findcrypt3.py:3-11]()

### Memory Processing Pipeline

The plugin implements a sophisticated memory extraction and analysis pipeline that translates between IDA Pro's segmented virtual address space and YARA's linear memory model.

```mermaid
graph LR
    A["ida_bytes.get_bytes()"] --> B["_get_memory()"]
    B --> C["Linear Memory Buffer"]
    B --> D["Offset Mapping"]
    
    C --> E["yara.compile()"]
    F["Rules Files"] --> E
    E --> G["rules.match()"]
    
    G --> H["yarasearch()"]
    D --> H
    H --> I["toVirtualAddress()"]
    I --> J["Virtual Addresses"]
    
    H --> K["idaapi.set_name()"]
    J --> L["YaraSearchResultChooser"]
```

Sources: [findcrypt3.py:214-224](), [findcrypt3.py:153-158](), [findcrypt3.py:185-212]()

## Core Plugin Components

### Main Plugin Class

The `Findcrypt_Plugin_t` class serves as the primary controller, implementing IDA Pro's plugin interface and orchestrating all cryptographic detection functionality.

**Key Attributes:**
- `wanted_name`: "Findcrypt" 
- `wanted_hotkey`: "Ctrl-Alt-F"
- `flags`: `idaapi.PLUGIN_KEEP`
- `user_directory`: Platform-specific path for custom rules

**Primary Methods:**
- `init()`: Plugin initialization and menu registration
- `search()`: Main search orchestration method
- `yarasearch()`: YARA pattern matching execution
- `_get_memory()`: Binary memory extraction
- `toVirtualAddress()`: Offset-to-virtual-address translation
- `get_rules_files()`: Rules file discovery and loading

Sources: [findcrypt3.py:113-148](), [findcrypt3.py:178-183]()

### Memory Management

The memory management subsystem handles the extraction of binary data from IDA Pro's segment-based addressing and creates a linear memory representation suitable for YARA processing.

```mermaid
graph TB
    A["idautils.Segments()"] --> B["Segment Enumeration"]
    B --> C["idc.get_segm_attr()"]
    C --> D["Segment Boundaries"]
    
    D --> E["ida_bytes.get_bytes()"]
    E --> F["Raw Segment Data"]
    F --> G["bytearray() Concatenation"]
    
    G --> H["Linear Memory Buffer"]
    B --> I["Offset Mapping Array"]
    I --> J["(va_start, linear_start, linear_end)"]
    
    H --> K["YARA Input"]
    J --> L["Address Translation"]
```

Sources: [findcrypt3.py:214-224](), [findcrypt3.py:153-158]()

### Result Processing

The `YaraSearchResultChooser` class extends IDA Pro's `Choose` interface to present detection results in a navigable table format.

**Column Structure:**
- Address (hex): Virtual address of detected pattern
- Rules file: Source rule file name  
- Name: Generated symbol name with address suffix
- String: YARA string identifier
- Value: Representation of matched data
- Hex: Hexadecimal representation of matched bytes

**Navigation Features:**
- `OnSelectLine()`: Automatic navigation to selected address via `idc.jumpto()`
- `OnGetLine()`: Data formatting and display
- Address-to-symbol automatic naming via `idaapi.set_name()`

Sources: [findcrypt3.py:70-108](), [findcrypt3.py:94-96](), [findcrypt3.py:206-210]()

## Detection Rule System

The detection capabilities are powered by an extensive YARA ruleset contained in `findcrypt3.rules`, supplemented by user-defined rule files.

### Rule Categories and Coverage

**Mathematical Primitives:**
- `Big_Numbers0` through `Big_Numbers5`: Hexadecimal patterns from 20 to 256 characters
- `Prime_Constants_char` and `Prime_Constants_long`: Arrays of prime numbers
- CRC polynomial constants: `CRC32_poly_Constant`, `CRC32c_poly_Constant`, `CRC32b_poly_Constant`

**Hash Algorithm Detection:**
- `MD5_Constants`: Initialization vectors and round constants
- `SHA1_Constants`, `SHA256_Constants`, `SHA512_Constants`: Algorithm-specific constants
- `RIPEMD160_Constants`, `WHIRLPOOL_Constants`: Additional hash algorithms

**Symmetric Cryptography:**
- `RijnDael_AES_CHAR`, `RijnDael_AES_LONG`: AES S-box and key schedule constants
- `BLOWFISH_Constants`: Blowfish P-array initialization values
- `DES_Long`, `DES_sbox`, `DES_pbox_long`: DES algorithm components
- `TEA_DELTA`, `TEAN`: TEA cipher constants

**Library-Specific Patterns:**
- Miracl library: `Miracl_powmod`, `Miracl_crt`, `Miracl_mirvar`
- Crypto++: `CryptoPP_a_exp_b_mod_c`, `CryptoPP_modulo`, `CryptoPP_RsaFunction`
- OpenSSL: `OpenSSL_BN_mod_exp_mont`, `OpenSSL_BN_mod_exp_recp`
- FGint library: Comprehensive RSA, DSA, and ECC implementations

Sources: [findcrypt3.rules:5-75](), [findcrypt3.rules:262-388](), [findcrypt3.rules:459-776](), [findcrypt3.rules:1048-1113]()

### Rule Loading and Compilation

The plugin implements a flexible rule loading system that combines global and user-defined rules:

```mermaid
graph LR
    A["get_rules_files()"] --> B["Global Rule Path"]
    A --> C["User Directory Scan"]
    
    B --> D["findcrypt3.rules"]
    C --> E["*.rules files"]
    
    D --> F["rules_filepaths dict"]
    E --> F
    F --> G["yara.compile(filepaths=...)"]
    
    G --> H["Compiled Rules Object"]
    H --> I["rules.match(data=memory)"]
```

**Path Resolution:**
- Global rules: `YARARULES_CFGFILE` pointing to bundled `findcrypt3.rules`
- User rules: Platform-specific directories discovered via `get_user_directory()`
- Windows: `%APPDATA%\Roaming\Hex-Rays\IDA Pro\plugins\findcrypt-yara\`
- Linux/macOS: `$HOME/.idapro/plugins/findcrypt-yara/`

Sources: [findcrypt3.py:170-175](), [findcrypt3.py:161-167](), [findcrypt3.py:14](), [README.md:13-16]()

This architecture provides a robust foundation for cryptographic pattern detection while maintaining extensibility through user-defined rules and seamless integration with IDA Pro's reverse engineering workflow.

---

