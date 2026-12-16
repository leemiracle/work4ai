<!-- source: DeepWiki mcp.deepwiki.com · repo viruscamp/luadec · page 3 Tools & Utilities · fetched 2026-11-16 -->

# Tools & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChunkSpy/ChunkSpy51.lua](ChunkSpy/ChunkSpy51.lua)
- [ChunkSpy/ChunkSpy52.lua](ChunkSpy/ChunkSpy52.lua)
- [ChunkSpy/ChunkSpy53.lua](ChunkSpy/ChunkSpy53.lua)
- [bin/ChunkSpy-Test.bat](bin/ChunkSpy-Test.bat)
- [bin/ChunkSpy51.bat](bin/ChunkSpy51.bat)
- [bin/ChunkSpy52.bat](bin/ChunkSpy52.bat)
- [bin/ChunkSpy53.bat](bin/ChunkSpy53.bat)
- [luadec/luadec.c](luadec/luadec.c)
- [luadec/luaopswap.c](luadec/luaopswap.c)
- [luadec/luareplace.c](luadec/luareplace.c)

</details>



This page provides an overview of the various command-line tools and utilities included in the luadec repository. These tools work together to manipulate and analyze Lua bytecode files, enabling decompilation, disassembly, and targeted modifications of Lua programs.

For details on the core decompilation process, see [Core Decompilation System](#2). For build instructions, see [Build System](#5).

## Tool Overview

The luadec repository contains four main command-line tools:

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| luadec | Decompiles Lua bytecode to source code | .luac file | .lua file |
| luaopswap | Swaps opcodes in Lua bytecode | .luac file + mapping | Modified .luac file |
| luareplace | Replaces functions in Lua bytecode | Dest .luac + Src .luac | Modified .luac file |
| ChunkSpy | Disassembles and analyzes Lua bytecode | .luac file | Detailed bytecode listing |

## Tool Interaction Diagram

```mermaid
graph TD
    subgraph "Input Files"
        LuaSource["Lua Source (.lua)"]
        LuaBytecode["Lua Bytecode (.luac)"]
        OpcodesMapping["Opcodes Mapping (.txt)"]
    end

    subgraph "Tools"
        Luadec["luadec\nDecompiler"]
        LuaOpSwap["luaopswap\nOpcode Swapper"]
        LuaReplace["luareplace\nFunction Replacer"]
        ChunkSpy["ChunkSpy\nBytecode Analyzer"]
    end

    subgraph "Output Files"
        DecompiledLua["Decompiled Lua Source (.lua)"]
        ModifiedBytecode["Modified Bytecode (.luac)"]
        DisassemblyListing["Disassembly Listing (.txt)"]
    end

    LuaBytecode --> Luadec
    Luadec --> DecompiledLua
    
    LuaBytecode --> LuaOpSwap
    OpcodesMapping --> LuaOpSwap
    LuaOpSwap --> ModifiedBytecode
    
    LuaBytecode -- "Destination" --> LuaReplace
    LuaBytecode -- "Source" --> LuaReplace
    LuaReplace --> ModifiedBytecode
    
    LuaBytecode --> ChunkSpy
    LuaSource --> ChunkSpy
    ChunkSpy --> DisassemblyListing
```

Sources: [luadec/luadec.c:1-491](), [luadec/luaopswap.c:1-352](), [luadec/luareplace.c:1-359](), [ChunkSpy/ChunkSpy51.lua:1-100](), [ChunkSpy/ChunkSpy52.lua:1-100](), [ChunkSpy/ChunkSpy53.lua:1-100]()

## luadec - Main Decompiler

luadec is the main decompilation tool that converts compiled Lua bytecode back into readable Lua source code. It supports multiple Lua versions (5.1, 5.2, and 5.3).

### Command-line Options

```
usage: luadec [options] [filename].  Available options are:
  -        process stdin
  -d       output information for debugging the decompiler
  -dis     don't decompile, just disassemble
  -f num   decompile only specific function, use -pn option to get available num
  -ns      donot process sub functions
  -pn      print all sub function numbers and exit
  -l LDS   declare locals as defined by LDS
  -l2 LDS2 declare locals as defined by LDS2
  -dg      disable built-in local guessing
  -pg      don't run just print out the LDS2 string used
  -s       strip compiled code before decompiling
  -a       always declare all register as locals
  -fc      compile decompiled function and compare
  -se      output strings using selected encoding
  --       stop handling options
```

Sources: [luadec/luadec.c:69-95]()

### Usage Flow

```mermaid
flowchart TD
    A["Lua Bytecode (.luac)"] --> B["luadec"]
    B --> C{"Command Options"}
    C -- "-dis" --> D["Disassembled Bytecode"]
    C -- "Default" --> E["Decompiled Lua Source"]
    C -- "-f num" --> F["Specific Function Only"]
    C -- "-pn" --> G["Function Structure Map"]
    
    subgraph "Internal Process"
        H["ProcessCode - Parse Bytecode"]
        I["Local Variable Guessing"]
        J["Expression Construction"]
        K["Statement Assembly"]
        L["Source Code Generation"]
    end
    
    B --> H --> I --> J --> K --> L
    L --> E
    L --> F
```

Sources: [luadec/luadec.c:380-490]()

## luaopswap - Opcode Swapper

luaopswap is a utility for swapping opcodes in Lua bytecode. This is particularly useful for working with bytecode that has non-standard opcode mappings or for obfuscated Lua code.

### Command-line Options

```
usage: luaopswap [options] <input.luac> [opcodes.txt]
 Swap the opcodes in <input.luac> using method in [opcodes.txt]
 Default [opcodes.txt] is 'luaopswap.txt'.
 Available options are:
  -template output luaopswap.txt template to stdout and exit
  -lua      output allopcodes.lua to stdout and exit
  -o name   output to file 'name' (default is "luaopswap.out")
  -gs       compare <input.luac> with x86-standard allopcodes.luac to generate a luaopswap.txt
  -gf       compare <input.luac> with a fresh compiled allopcodes.lua to generate a luaopswap.txt
  -v        show version information
  --        stop handling options
```

Sources: [luadec/luaopswap.c:66-87]()

### Usage Workflow

```mermaid
flowchart TD
    A["Lua Bytecode (.luac)"] --> B["luaopswap"]
    C["Opcodes Mapping (.txt)"] --> B
    
    B --> D{"Operation Mode"}
    
    D -- "Standard" --> E["Swap Opcodes"]
    E --> F["Modified Bytecode"]
    
    D -- "-gs/-gf" --> G["Generate Mapping"]
    G --> H["Opcodes Mapping (.txt)"]
    
    D -- "-template" --> I["Output Template"]
    
    subgraph "Internal Process"
        J["Parse Opcodes Mapping"]
        K["Generate op2op Array"]
        L["Traverse Proto Structure"]
        M["Swap OpCodes in Instructions"]
    end
    
    E --> J --> K --> L --> M
    M --> F
```

Sources: [luadec/luaopswap.c:160-209](), [luadec/luaopswap.c:293-351]()

## luareplace - Function Replacer

luareplace is a utility for replacing specific functions in Lua bytecode with functions from another bytecode file. This allows for targeted modifications of Lua programs without full decompilation and recompilation.

### Command-line Options

```
usage: luareplace [options] <dest.lua> <dest num> <src.lua> <src num> 
 Replace function <dest num> of <dest.lua> with function <src num> of <src.lua> .
 Available options are:
  -o name  output to file 'name' (default is "luareplace.out")
  -pn      print all sub function numbers of <dest.lua> and exit
  -ls      turn strip mode off, try to replacing incompatible function with different numparams nups or is_vararg
  -rs      replace sub functions of dest function with those of src function
  -v       show version information
  --       stop handling options
```

Sources: [luadec/luareplace.c:62-83]()

### Function Replacement Process

```mermaid
flowchart TD
    A["Destination Bytecode"] --> B["luareplace"]
    C["Source Bytecode"] --> B
    D["Dest Function Number"] --> B
    E["Src Function Number"] --> B
    
    B --> F{"Operation Mode"}
    
    F -- "Standard" --> G["Replace Single Function"]
    F -- "-rs" --> H["Replace All Subfunctions"]
    F -- "-pn" --> I["Print Function Structure"]
    
    G --> J["Check Compatibility"]
    H --> J
    
    J -- "Compatible\nor -ls Flag" --> K["Perform Replacement"]
    J -- "Incompatible\n& Strict Mode" --> L["Error - Stop"]
    
    K --> M["Modified Bytecode"]
    
    subgraph "Internal Process"
        N["Find Parent Functions"]
        O["Compare Proto Structures"]
        P["Swap Function/Upvalues"]
        Q["Dump Modified Bytecode"]
    end
    
    G --> N --> O --> P --> Q
    H --> N --> O --> P --> Q
    Q --> M
```

Sources: [luadec/luareplace.c:126-238](), [luadec/luareplace.c:248-358]()

## ChunkSpy - Bytecode Analyzer

ChunkSpy is a Lua bytecode disassembler and analyzer that provides detailed information about the structure and content of Lua bytecode files. It supports multiple Lua versions with separate implementations:

- ChunkSpy51.lua - For Lua 5.1 bytecode
- ChunkSpy52.lua - For Lua 5.2 bytecode
- ChunkSpy53.lua - For Lua 5.3 bytecode

### Command-line Options

```
usage: ChunkSpy [options] [filenames]

options:
  -h, --help        prints usage information
  --stats           prints some statistical information
  --brief           generate assembly-style brief listing
  --auto            auto detects binary chunk profile
  -o <file>         specify file name to write output listing
  --source <file>   generate listing from a Lua source file
  --rewrite "plat"  generate binary chunk using given profile;
                    use "local" for local binary chunk format
  --run             convert to local format, load and execute
  --test            perform internal tests only
  --sample          generate sample listing only
  --interact        *interactive mode*, output brief listings
  --                stop handling arguments
```

Sources: [ChunkSpy/ChunkSpy51.lua:36-60](), [ChunkSpy/ChunkSpy52.lua:36-60](), [ChunkSpy/ChunkSpy53.lua:36-60]()

### ChunkSpy Architecture

```mermaid
flowchart TD
    A["Input Files"] --> B{"File Type"}
    B -- ".lua Source" --> C["Compile to Bytecode"]
    B -- ".luac Bytecode" --> D["Load Bytecode"]
    
    C --> D --> E["Parse Header"]
    E --> F["Decode Functions"]
    F --> G["Decode Instructions"]
    G --> H{"Output Mode"}
    
    H -- "--brief" --> I["Brief Assembly Listing"]
    H -- "--stats" --> J["Statistical Information"]
    H -- "Default" --> K["Full Detailed Listing"]
    H -- "--rewrite" --> L["Converted Bytecode"]
    
    subgraph "Internal Components"
        M["Configuration System"]
        N["Number Conversion System"]
        O["Display Formatter"]
        P["Instruction Decoder"]
    end
    
    M --> E
    N --> D
    P --> G
    O --> I
    O --> J
    O --> K
```

Sources: [ChunkSpy/ChunkSpy51.lua:1-900](), [ChunkSpy/ChunkSpy52.lua:1-900](), [ChunkSpy/ChunkSpy53.lua:1-900]()

## Utility Batch Files

The repository includes several batch files in the `bin` directory to simplify using the tools:

### ChunkSpy Batch Files

Three batch files are provided for running the different versions of ChunkSpy:

- **ChunkSpy51.bat** - Runs ChunkSpy with Lua 5.1
- **ChunkSpy52.bat** - Runs ChunkSpy with Lua 5.2
- **ChunkSpy53.bat** - Runs ChunkSpy with Lua 5.3

These batch files simply invoke the appropriate ChunkSpy version with the `--auto` flag to automatically detect the bytecode format.

Sources: [bin/ChunkSpy51.bat:1-2](), [bin/ChunkSpy52.bat:1-2](), [bin/ChunkSpy53.bat:1-2]()

### ChunkSpy-Test.bat

A comprehensive test script that runs ChunkSpy through various functions and options to verify its operation. This is useful for developers to ensure ChunkSpy works properly after changes.

Sources: [bin/ChunkSpy-Test.bat:1-64]()

## Use Cases Table

| Tool | Common Use Cases |
|------|-----------------|
| luadec | - Recovering source code from compiled Lua programs<br>- Analyzing obfuscated Lua code<br>- Understanding how compiled Lua works |
| luaopswap | - Working with non-standard Lua bytecode<br>- Analyzing obfuscated Lua with remapped opcodes<br>- Creating compatible bytecode for different Lua implementations |
| luareplace | - Patching specific functions in Lua programs<br>- Injecting modified code into existing programs<br>- Testing alternative implementations of functions |
| ChunkSpy | - Low-level analysis of Lua bytecode<br>- Understanding instruction sequences<br>- Cross-version bytecode compatibility checking |

## Cross-Tool Integration

The tools can be used together in a workflow:

1. Use **ChunkSpy** to analyze and understand the structure of a Lua bytecode file
2. Use **luadec** to decompile the bytecode to readable source code
3. If opcodes are non-standard, use **luaopswap** to create a normalized version
4. For targeted modifications, use **luareplace** to update specific functions

For further details on cross-version compatibility issues, see [Cross-Version Compatibility](#4).

---

