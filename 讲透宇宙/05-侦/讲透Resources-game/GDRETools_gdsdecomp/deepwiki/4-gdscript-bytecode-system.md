<!-- source: DeepWiki mcp.deepwiki.com · repo GDRETools/gdsdecomp · page 4 GDScript Bytecode System · fetched 2026-11-16 -->

# GDScript Bytecode System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BYTECODE_HISTORY.md](BYTECODE_HISTORY.md)
- [bytecode/bytecode_2e216b5.cpp](bytecode/bytecode_2e216b5.cpp)
- [bytecode/bytecode_2e216b5.h](bytecode/bytecode_2e216b5.h)
- [bytecode/bytecode_77af6ca.cpp](bytecode/bytecode_77af6ca.cpp)
- [bytecode/bytecode_77af6ca.h](bytecode/bytecode_77af6ca.h)
- [bytecode/bytecode_a7aad78.cpp](bytecode/bytecode_a7aad78.cpp)
- [bytecode/bytecode_a7aad78.h](bytecode/bytecode_a7aad78.h)
- [bytecode/bytecode_b59d6be.cpp](bytecode/bytecode_b59d6be.cpp)
- [bytecode/bytecode_b59d6be.h](bytecode/bytecode_b59d6be.h)
- [bytecode/bytecode_base.cpp](bytecode/bytecode_base.cpp)
- [bytecode/bytecode_base.h](bytecode/bytecode_base.h)
- [bytecode/bytecode_ebc36a7.cpp](bytecode/bytecode_ebc36a7.cpp)
- [bytecode/bytecode_ebc36a7.h](bytecode/bytecode_ebc36a7.h)
- [bytecode/bytecode_ee121ef.cpp](bytecode/bytecode_ee121ef.cpp)
- [bytecode/bytecode_ee121ef.h](bytecode/bytecode_ee121ef.h)
- [bytecode/bytecode_tester.cpp](bytecode/bytecode_tester.cpp)
- [bytecode/bytecode_tester.h](bytecode/bytecode_tester.h)
- [bytecode/bytecode_versions.cpp](bytecode/bytecode_versions.cpp)
- [bytecode/bytecode_versions.h](bytecode/bytecode_versions.h)
- [bytecode_generator.py](bytecode_generator.py)
- [misc/bytecode_versions.cpp.inc](misc/bytecode_versions.cpp.inc)
- [misc/bytecode_versions.json](misc/bytecode_versions.json)

</details>



The GDScript Bytecode System provides comprehensive decompilation capabilities for GDScript bytecode across different versions of the Godot Engine. This system enables GDRE to reverse-engineer compiled GDScript files (`.gdc` and `.gde`) back to readable source code, handling the evolution of GDScript's bytecode format from Godot 1.0 through 4.5+.

For information about the broader decompilation workflow and how this system integrates with project recovery, see [Bytecode Decompilation](#4.1). For details on cross-version compatibility handling, see [Version Management](#4.2).

## Architecture Overview

The bytecode system uses a multi-layered architecture with version-specific decompiler implementations, a unified token mapping system, and automated code generation for handling Godot's evolving bytecode format.

Title: Bytecode System Architecture
```mermaid
graph TB
    subgraph "Client Interface"
        API["GDScriptDecomp API"]
        FACTORY["GDScriptDecompVersion::create_decomp_for_commit()"]
        VERSION_QUERY["GDScriptDecompVersion::get_decomp_versions()"]
    end
    
    subgraph "Core Decompilation Engine" 
        BASE["GDScriptDecomp"]
        STATE["GDScriptDecomp::ScriptState"]
        BUFFER["decompile_buffer()"]
        TOKENS["get_global_token()"]
    end
    
    subgraph "Version-Specific Implementations"
        V77AF6CA["GDScriptDecomp_77af6ca<br/>(4.3.0-stable)"]
        VB59D6BE["GDScriptDecomp_b59d6be<br/>(4.5-dev.4)"]
        V2E216B5["GDScriptDecomp_2e216b5<br/>(4.5-dev.6)"]
        VOTHER["... 50+ other versions"]
    end
    
    subgraph "Token Management"
        GLOBAL_TOKENS["GlobalToken enum<br/>(G_TK_*)"]
        LOCAL_TOKENS["Local Token enums<br/>(TK_*)"]
        TOKEN_MAP["get_local_token_val()"]
    end
    
    subgraph "Generation Pipeline"
        JSON_CONFIG["misc/bytecode_versions.json"]
        GENERATOR["bytecode_generator.py"]
        TEMPLATES["misc/bytecode_versions.cpp.inc"]
    end
    
    API --> FACTORY
    FACTORY --> BASE
    BASE --> STATE
    BASE --> BUFFER
    BASE --> TOKENS
    
    BASE <|-- V77AF6CA
    BASE <|-- VB59D6BE  
    BASE <|-- V2E216B5
    BASE <|-- VOTHER
    
    TOKENS --> GLOBAL_TOKENS
    V77AF6CA --> LOCAL_TOKENS
    V77AF6CA --> TOKEN_MAP
    
    JSON_CONFIG --> GENERATOR
    GENERATOR --> TEMPLATES
    TEMPLATES --> V77AF6CA
    TEMPLATES --> VB59D6BE
```

Sources: [bytecode/bytecode_base.h:15-156](), [bytecode/bytecode_versions.h:6-38](), [bytecode_generator.py:127-151](), [misc/bytecode_versions.cpp.inc:1-184]()

## Core Decompilation System

The `GDScriptDecomp` base class defines the fundamental interface for bytecode decompilation. It provides methods for parsing bytecode buffers, extracting script state, and converting tokens back to readable GDScript syntax.

### Key Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `GDScriptDecomp` | Abstract base class for decompilation | `decompile_buffer()`, `compile_code_string()` |
| `ScriptState` | Container for parsed bytecode elements | `get_token_line()`, `get_token_column()` |
| `GlobalToken` | Unified token enumeration | `G_TK_IDENTIFIER`, `G_TK_CONSTANT`, etc. |
| Token Translation | Maps global tokens to version-specific tokens | `get_global_token()`, `get_local_token_val()` |

Title: Bytecode Parsing Pipeline
```mermaid
flowchart TD
    INPUT["Bytecode Buffer<br/>(Vector&lt;uint8_t&gt;)"]
    
    subgraph "Parse Phase"
        HEADER["Parse Header<br/>(Magic: 'GDSC')"]
        EXTRACT["Extract Components<br/>(get_ids_consts_tokens)"]
    end
    
    subgraph "Script State Entity"
        STATE_OBJ["GDScriptDecomp::ScriptState"]
        IDENTIFIERS["identifiers<br/>(Vector&lt;StringName&gt;)"]
        CONSTANTS["constants<br/>(Vector&lt;Variant&gt;)"] 
        TOKENS["tokens<br/>(Vector&lt;uint32_t&gt;)"]
        LINES["lines<br/>(HashMap&lt;uint32_t, uint32_t&gt;)"]
    end
    
    subgraph "Decompile Phase"
        LOOP["Token Processing Loop"]
        TRANSLATE["Global Token Translation<br/>(get_global_token)"]
        FORMAT["Format Output<br/>(script_text)"]
    end
    
    OUTPUT["Decompiled GDScript<br/>(String)"]
    
    INPUT --> HEADER
    HEADER --> EXTRACT
    
    EXTRACT --> STATE_OBJ
    STATE_OBJ --> IDENTIFIERS
    STATE_OBJ --> CONSTANTS
    STATE_OBJ --> TOKENS
    STATE_OBJ --> LINES
    
    TOKENS --> LOOP
    IDENTIFIERS --> LOOP
    CONSTANTS --> LOOP
    LINES --> LOOP
    
    LOOP --> TRANSLATE
    TRANSLATE --> FORMAT
    FORMAT --> OUTPUT
```

Sources: [bytecode/bytecode_base.cpp:52-85](), [bytecode/bytecode_base.h:177-200](), [bytecode/bytecode_base.h:33-156]()

### Bytecode Format Handling

The system supports two major bytecode format versions:

- **Legacy Format** (< version 100): Used by Godot 1.x - 3.x, handled by `get_ids_consts_tokens()` [bytecode/bytecode_base.h:219]().
- **GDScript 2.0 Format** (>= version 100): Used by Godot 4.x+, handled by `get_ids_consts_tokens_v2()` [bytecode/bytecode_base.h:221]().

The `GDSCRIPT_2_0_VERSION` constant is defined as `100` [bytecode/bytecode_base.h:29]().

## Version Management System

The version management system handles the complexity of Godot's evolving GDScript bytecode across 50+ engine versions, using a registry of commit-hash-to-decompiler mappings.

### Version Registry

Title: Bytecode Version Management
```mermaid
graph LR
    subgraph "Version Configuration"
        JSON["misc/bytecode_versions.json<br/>Master Configuration"]
        STRUCT["GDScriptDecompVersion<br/>Runtime Structure"]
    end
    
    subgraph "Version Lookup"
        COMMIT_HASH["Commit Hash<br/>(0x77af6ca)"]
        FACTORY["GDScriptDecompVersion::create_decomp_for_commit()"]
        SWITCH["Switch Statement<br/>(bytecode_versions.cpp)"]
    end
    
    subgraph "Version Metadata"
        BYTECODE_VER["bytecode_version<br/>(100)"]
        ENGINE_VER["engine_ver_major<br/>(4)"]
        PARENT["parent<br/>(inheritance chain)"]
        IS_DEV["is_dev<br/>(stability flag)"]
    end
    
    subgraph "Generated Implementations"
        IMPL_A["GDScriptDecomp_77af6ca"]
        IMPL_B["GDScriptDecomp_b59d6be"]
        IMPL_C["GDScriptDecomp_2e216b5"]
    end
    
    JSON --> STRUCT
    COMMIT_HASH --> FACTORY
    FACTORY --> SWITCH
    SWITCH --> IMPL_A
    SWITCH --> IMPL_B
    SWITCH --> IMPL_C
    
    STRUCT --> BYTECODE_VER
    STRUCT --> ENGINE_VER
    STRUCT --> PARENT
    STRUCT --> IS_DEV
```

Sources: [bytecode/bytecode_versions.h:6-38](), [bytecode/bytecode_versions.cpp:136-160](), [misc/bytecode_versions.json:1-124]()

### Version Continuity and Heuristics

The `BytecodeTester` class provides heuristics for identifying the correct bytecode version when it is unknown. This is achieved through:
- **Discontinuity Testing**: Identifying specific engine versions based on the presence or absence of specific functions (e.g., `typeof`, `Color8`, `type_exists`) [bytecode/bytecode_tester.cpp:19-41]().
- **Token Heuristics**: Validating token sequences (e.g., `TK_PR_VAR` followed by `TK_IDENTIFIER`) to differentiate between minor engine revisions [bytecode/bytecode_tester.cpp:46-71]().

For details, see [Version Management](#4.2).

## Token System

The token system provides a unified interface for handling GDScript language tokens across different engine versions through the `GlobalToken` enumeration.

### Token Translation

Each version-specific implementation (e.g., `GDScriptDecomp_77af6ca`) maps its local `Token` enum to the `GlobalToken` space:

- `get_global_token(int p_token)`: Converts a version-specific local token value to a `GlobalToken` [bytecode/bytecode_77af6ca.cpp:127-132]().
- `get_local_token_val(GlobalToken p_token)`: Converts a `GlobalToken` back to a local value for compilation [bytecode/bytecode_77af6ca.h:32]().

Sources: [bytecode/bytecode_base.h:33-156](), [bytecode/bytecode_77af6ca.cpp:133-236]()

## Generation Pipeline

To maintain 50+ decompiler implementations, GDRE uses `bytecode_generator.py` to automate the creation of C++ classes from JSON definitions.

### Generation Workflow
1. **Source**: `misc/bytecode_versions.json` defines tokens, functions, and engine versions [misc/bytecode_versions.json:1-124]().
2. **Logic**: `bytecode_generator.py` parses the JSON and maps function signatures from `builtin_func_arg_elements` [bytecode_generator.py:18-111]().
3. **Output**: Generates `bytecode_<hash>.h` and `bytecode_<hash>.cpp` files, along with the `register_decomp_versions()` registry [bytecode/bytecode_versions.cpp:72-134]().

Sources: [bytecode_generator.py:1-151](), [misc/bytecode_versions.cpp.inc:1-184](), [bytecode/bytecode_versions.cpp:1-70]()

---

