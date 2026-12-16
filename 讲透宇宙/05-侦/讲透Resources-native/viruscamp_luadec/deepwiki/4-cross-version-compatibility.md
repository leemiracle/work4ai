<!-- source: DeepWiki mcp.deepwiki.com · repo viruscamp/luadec · page 4 Cross-Version Compatibility · fetched 2026-11-16 -->

# Cross-Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/allopcodes-5.1.lua](bin/allopcodes-5.1.lua)
- [bin/allopcodes-5.2.lua](bin/allopcodes-5.2.lua)
- [bin/allopcodes-5.3.lua](bin/allopcodes-5.3.lua)
- [luadec/gen-allopcodes-h.cmd](luadec/gen-allopcodes-h.cmd)
- [luadec/gen-git-srcversion.cmd](luadec/gen-git-srcversion.cmd)
- [luadec/gen-svn-srcversion.cmd](luadec/gen-svn-srcversion.cmd)

</details>



## Purpose and Scope

This document describes how LuaDec manages compatibility across different Lua versions (5.1, 5.2, and 5.3). LuaDec is designed to decompile Lua bytecode from various Lua versions while maintaining a unified codebase. This page covers the overall compatibility architecture, version detection mechanisms, and key differences that need to be addressed when supporting multiple Lua versions. For specific details on support for individual Lua versions, see [Lua 5.1 Support](#4.1), [Lua 5.2 Support](#4.2), and [Lua 5.3 Support](#4.3).

## Compatibility Layer Architecture

LuaDec implements a compatibility layer that abstracts away differences between Lua versions, allowing the core decompilation logic to function consistently across all supported versions. This layer handles variations in bytecode structure, opcode definitions, and API interfaces.

```mermaid
graph TD
    A["Lua Bytecode Input"] --> B["Version Detection"]
    B --> C{"Version-Specific Handling"}
    C -->|"Lua 5.1"| D["Lua 5.1 Compatibility Module"]
    C -->|"Lua 5.2"| E["Lua 5.2 Compatibility Module"]
    C -->|"Lua 5.3"| F["Lua 5.3 Compatibility Module"]
    D --> G["Common Interface"]
    E --> G
    F --> G
    G --> H["Core Decompilation Engine"]
    H --> I["Decompiled Lua Source Code"]

    subgraph "Compatibility Layer"
        B
        C
        D
        E
        F
        G
    end
```

The compatibility layer's primary function is to normalize the different Lua versions' bytecode structures and opcodes into a common interface that the core decompilation engine can process consistently.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua

## Version-Specific Differences

Each Lua version introduces changes to bytecode format, opcodes, and language features that must be addressed in the decompiler. The following table summarizes the major differences between supported Lua versions:

| Feature | Lua 5.1 | Lua 5.2 | Lua 5.3 |
|---------|---------|---------|---------|
| Upvalue handling | Distinct GETUPVAL/SETUPVAL opcodes | Uses GETTABUP/SETTABUP | Same as 5.2 |
| Global variables | Direct GETGLOBAL/SETGLOBAL opcodes | Uses environment table (_ENV) | Same as 5.2 |
| Bitwise operations | None (requires external library) | None (requires external library) | Built-in bitwise operators |
| Integer/float division | Single division operator | Single division operator | Distinct operators (/ and //) |
| Number representation | Single number type | Single number type | Integer/float distinction |
| Yieldable operations | Limited | Expanded | Further expanded |
| Table constructor format | Original format | Enhanced format | Same as 5.2 |

These differences require version-specific handling in the decompiler to correctly interpret bytecode and generate appropriate Lua source code.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua

## Opcode Mapping System

The opcode mapping system is a critical component of the cross-version compatibility layer. It translates between different opcode sets and ensures that the decompiler correctly interprets bytecode instructions across Lua versions.

```mermaid
graph TD
    A["Bytecode Instructions"] --> B["Opcode Identification"]
    B --> C{"Lua Version"}
    C -->|"5.1"| D["Lua 5.1 Opcode Map"]
    C -->|"5.2"| E["Lua 5.2 Opcode Map"]
    C -->|"5.3"| F["Lua 5.3 Opcode Map"]
    D --> G["Normalized Internal Opcode Representation"]
    E --> G
    F --> G
    G --> H["Instruction Interpreter"]
    H --> I["AST Builder"]
    
    subgraph "Version-Specific Components"
        D
        E
        F
    end
    
    subgraph "Common Components"
        G
        H
        I
    end
```

Each Lua version has its own set of opcodes, and some opcodes have been added, removed, or modified between versions. The mapping system ensures that these differences are abstracted away from the core decompilation logic.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua

## Test Files for Cross-Version Validation

LuaDec includes test files that demonstrate all opcodes for each supported Lua version. These files serve as both examples of version-specific features and as test cases for verifying the decompiler's cross-version compatibility.

### Lua 5.1 Test File

The Lua 5.1 test file (allopcodes-5.1.lua) includes examples of all opcodes available in Lua 5.1, including the direct global variable access opcodes (GETGLOBAL/SETGLOBAL) that were removed in later versions.

### Lua 5.2 Test File

The Lua 5.2 test file (allopcodes-5.2.lua) demonstrates the changes introduced in Lua 5.2, including the new environment table (_ENV) approach to global variables and updated upvalue handling.

### Lua 5.3 Test File

The Lua 5.3 test file (allopcodes-5.3.lua) adds examples of the new features in Lua 5.3, particularly the bitwise operations (`&`, `|`, `~`, `<<`, `>>`) and integer division (`//`).

The test files are processed during build to generate header files that are incorporated into the codebase, ensuring that the decompiler can correctly handle all opcodes across all supported versions.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua, luadec/gen-allopcodes-h.cmd

## Build System Integration

The build system integrates version-specific components through header generation and conditional compilation. This approach allows the codebase to maintain a unified structure while accommodating version-specific differences.

```mermaid
graph TD
    A["Build Process"] --> B["Version Detection"]
    B --> C{"Generate Version-Specific Headers"}
    C -->|"Lua 5.1"| D["Generate Lua 5.1 Headers"]
    C -->|"Lua 5.2"| E["Generate Lua 5.2 Headers"]
    C -->|"Lua 5.3"| F["Generate Lua 5.3 Headers"]
    D --> G["Compile with Version-Specific Flags"]
    E --> G
    F --> G
    G --> H["Link with Corresponding Lua Library"]
    H --> I["Final Executable"]
    
    subgraph "Header Generation Scripts"
        J["gen-allopcodes-h.cmd"]
        K["gen-git-srcversion.cmd"]
    end
    
    J --> D
    J --> E
    J --> F
    K --> G
```

The header generation process converts the test files into C headers that are included in the build, providing version-specific opcode definitions and structures to the compiler.

Sources: luadec/gen-allopcodes-h.cmd, luadec/gen-git-srcversion.cmd

## Common Interface for Version-Specific Operations

The compatibility layer provides a common interface that normalizes version-specific operations. This allows the core decompilation code to remain version-agnostic while still correctly handling the differences between Lua versions.

| Operation | Common Interface | Implementation Details |
|-----------|------------------|------------------------|
| Global variable access | Access via environment table | Maps to direct access in 5.1, _ENV in 5.2/5.3 |
| Upvalue handling | Unified upvalue access functions | Maps to version-specific opcodes |
| Bytecode parsing | Standard function signatures | Accounts for format differences internally |
| Function prototype access | Common accessor functions | Handles structural differences between versions |
| Constant table access | Unified constant lookup | Manages different constant types (e.g., integers in 5.3) |
| Stack management | Common push/pop functions | Adjusts for stack differences between versions |

This common interface is the key to maintaining a single codebase that can handle multiple Lua versions without extensive code duplication.

## Control Flow Differences

Different Lua versions have distinct control flow mechanisms at the bytecode level, which the decompiler must account for:

```mermaid
graph LR
    subgraph "Lua 5.1"
        A1["FORLOOP<br>TFORLOOP"] --> B1["Loop Handling"]
        C1["JMP<br>Limited Range"] --> D1["Conditional Jumps"]
    end
    
    subgraph "Lua 5.2/5.3"
        A2["FORLOOP<br>TFORCALL<br>TFORLOOP"] --> B2["Loop Handling"]
        C2["JMP<br>Extended Range"] --> D2["Conditional Jumps"]
    end
    
    B1 --> E["Common Control<br>Flow Analysis"]
    B2 --> E
    D1 --> E
    D2 --> E
    E --> F["AST Construction"]
```

Control flow mechanisms are normalized through the compatibility layer to provide a consistent view to the AST construction phase, despite the underlying differences in bytecode representation.

Sources: bin/allopcodes-5.1.lua, bin/allopcodes-5.2.lua, bin/allopcodes-5.3.lua

## The Challenge of Language Features

One of the more complex aspects of cross-version compatibility is handling language features that exist in some Lua versions but not others. The decompiler must generate code appropriate for the original version:

| Feature | Challenge | Solution |
|---------|-----------|----------|
| Bitwise operations | Native in 5.3, not in 5.1/5.2 | Detect and generate correct syntax based on version |
| Numeric for loops | Different bytecode in each version | Version-specific loop reconstruction logic |
| Function calls | Parameter/result handling varies | Normalize call conventions through compatibility layer |
| Table constructors | Format differences | Version-aware table constructor generation |
| Error handling | Different mechanisms | Unified error representation with version-specific output |

The decompiler's ability to produce version-appropriate code is critical for accurately representing the original program's intent.

## Conclusion

LuaDec's cross-version compatibility system is a sophisticated layer that abstracts away the differences between Lua versions, allowing the core decompilation engine to function consistently across all supported versions. This approach minimizes code duplication and maintenance burden while ensuring accurate decompilation results for each Lua version.

The system relies on careful version detection, normalized interfaces, and version-specific handling of key differences in opcodes, bytecode format, and language features. The test files for each version serve both as examples and validation tools to ensure proper cross-version functionality.

For more detailed information on support for specific Lua versions, refer to the dedicated pages for [Lua 5.1 Support](#4.1), [Lua 5.2 Support](#4.2), and [Lua 5.3 Support](#4.3).

---

