<!-- source: DeepWiki mcp.deepwiki.com · repo viruscamp/luadec · page 5 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luadec/Makefile](luadec/Makefile)
- [luadec/expression.h](luadec/expression.h)
- [vcproj-5.1/luadec.vcproj](vcproj-5.1/luadec.vcproj)
- [vcproj-5.2/luadec.vcproj](vcproj-5.2/luadec.vcproj)
- [vcproj-5.3/luadec.vcproj](vcproj-5.3/luadec.vcproj)

</details>



## Purpose and Scope

The build system in Luadec enables the compilation of the decompiler and its auxiliary tools across multiple platforms and Lua versions. This document covers the build configurations for Unix/Linux and Windows environments, as well as the specific adjustments needed for different Lua versions (5.1, 5.2, and 5.3). For information about the actual decompilation process, see [Core Decompilation System](#2).

## Cross-Platform Build Support

Luadec supports building on both Unix/Linux systems (using Makefile) and Windows systems (using Visual Studio project files). The build system automatically detects the environment and applies the appropriate settings.

### Build System Architecture

```mermaid
graph TD
    subgraph "LuadecBuildSystem"
        A["Makefile"] --> |"Unix/Linux"| B["Unix Build Chain"]
        C["Visual Studio Projects"] --> |"Windows"| D["Windows Build Chain"]
        
        B --> E["luadec Executable"]
        B --> F["luareplace Executable"]
        B --> G["luaopswap Executable"]
        
        D --> E
        D --> F
        D --> G
        
        H["Lua Version Selection"] --> B
        H --> D
        
        I["Source Files"] --> B
        I --> D
        
        J["Version Detection"] --> B
        J --> D
    end
    
    subgraph "VersionDetection"
        K["SVN Check"] --> L["Git Check"]
        L --> M["Source Version"]
    end
    
    subgraph "BuildConfigurations"
        N["Standard Build"]
        O["Debug Build"]
        P["Memwatch Build"]
    end
    
    N & O & P --> B
```

Sources: [luadec/Makefile:1-89](), [vcproj-5.1/luadec.vcproj:1-279]()

## Unix/Linux Build System

The Unix/Linux build system uses a Makefile that provides targets for building the main decompiler and the auxiliary tools. It also supports different build configurations and Lua versions.

### Key Makefile Variables

| Variable | Description | Default/Example |
|----------|-------------|----------------|
| LUAVER | Lua version to build against | 5.1 |
| LUASRC | Path to the Lua source directory | ../lua-$(LUAVER)/src |
| LIBDIR | Directory containing the Lua library | $(LUASRC) |
| BINDIR | Output directory for executables | ../bin |
| CC | C compiler to use | gcc |
| CFLAGS | Compiler flags | -O2 -Wall -DSRCVERSION=\"$(SRCVERSION)\" $(INCS) $(MYCFLAGS) |

Sources: [luadec/Makefile:3-22]()

### Makefile Targets

The Makefile provides the following main targets:

1. `all`: Builds all executables (luadec, luareplace, luaopswap)
2. `debug`: Builds with debugging symbols and debug flags
3. `memwatch`: Builds with memory monitoring support
4. `clean`: Removes all generated files

Sources: [luadec/Makefile:49-88]()

### Version Detection System

The build system automatically detects the source version from either SVN or Git version control systems, which is then embedded into the compiled executables.

```mermaid
flowchart TD
    A["Build Start"] --> B{"SVN Info Available?"}
    B -->|"Yes"| C["Use SVN Version"]
    B -->|"No"| D{"Git Log Available?"}
    D -->|"Yes"| E["Use Git Commit Hash"]
    D -->|"No"| F["Use 'UNKNOWN' as Version"]
    C & E & F --> G["Set SRCVERSION Variable"]
    G --> H["Include in CFLAGS"]
    H --> I["Build Process Continues"]
```

Sources: [luadec/Makefile:28-36]()

## Windows Build System

The Windows build system uses Visual Studio project files (.vcproj) to build the decompiler and its tools. There are separate project files for each supported Lua version.

### Visual Studio Project Structure

Each Visual Studio project file includes:

1. Debug and Release configurations
2. Pre-build events to generate source version information
3. Lists of source and header files
4. Include paths for the appropriate Lua version
5. Linking against the correct Lua library

### Build Configurations

Both Debug and Release configurations are available:

| Configuration | Description | Compiler Flags |
|---------------|-------------|---------------|
| Debug | Includes debugging symbols and enables debug mode | /Od, _DEBUG, _CONSOLE |
| Release | Optimized build for production use | /O2, NDEBUG, _CONSOLE |

Sources: [vcproj-5.1/luadec.vcproj:20-173](), [vcproj-5.2/luadec.vcproj:20-173](), [vcproj-5.3/luadec.vcproj:20-173]()

## Lua Version Compatibility

The build system supports compiling against different Lua versions (5.1, 5.2, and 5.3). Each version requires specific configurations due to differences in the Lua API and implementation.

### Lua Version Build Process

```mermaid
flowchart TB
    A["Select Lua Version"] --> B{"Which Version?"}
    
    B -->|"5.1"| C["Use lua-5.1/src"]
    B -->|"5.2"| D["Use lua-5.2/src"]
    B -->|"5.3"| E["Use lua-5.3/src"]
    
    C --> F["Include Path: lua-5.1/src"]
    D --> G["Include Path: lua-5.2/src"]
    E --> H["Include Path: lua-5.3/src"]
    
    F --> I["Link: liblua51.lib"]
    G --> J["Link: liblua52.lib"]
    H --> K["Link: liblua53.lib"]
    
    I & J & K --> L["Select Version-Specific Code"]
    
    L --> M["Build Final Executable"]
```

Sources: [luadec/Makefile:3-4](), [vcproj-5.1/luadec.vcproj:45-67](), [vcproj-5.2/luadec.vcproj:45-67](), [vcproj-5.3/luadec.vcproj:45-67]()

### Version-Specific Adjustments

The build system makes several adjustments depending on the Lua version:

1. **Include Paths**: Points to the appropriate Lua source directory
2. **Linked Libraries**: Links against the corresponding Lua library
3. **Conditional Compilation**: Special handling for Lua 5.1 in the `luaopswap` tool

For Lua 5.1 specifically, an additional object file `lundump-5.1.o` is included when building `luaopswap`:

```mermaid
flowchart TD
    A["luaopswap Build"] --> B{"Lua Version?"}
    B -->|"5.1"| C["Include lundump-5.1.o"]
    B -->|"Other"| D["Standard Build"]
    C & D --> E["Final luaopswap Executable"]
```

Sources: [luadec/Makefile:77-84]()

## Source Files and Dependencies

The build system compiles the following source files for the main decompiler:

| Source File | Purpose |
|-------------|---------|
| luadec.c | Main program entry point |
| decompile.c | Core decompilation logic |
| disassemble.c | Bytecode disassembly |
| guess.c | Local variable name guessing |
| proto.c | Function prototype handling |
| StringBuffer.c | String manipulation utilities |
| structs.c | Data structure implementations |
| statement.c | Lua statement generation |
| expression.c | Lua expression handling |
| macro-array.c | Dynamic array implementation |

Sources: [luadec/Makefile:44-45](), [vcproj-5.1/luadec.vcproj:183-222]()

For auxiliary tools, additional source files are used:
- `luareplace.c` for the function replacement tool
- `luaopswap.c` for the opcode swapping tool

## Build Process Flow

The complete build process flow is illustrated below:

```mermaid
flowchart TD
    A["Configure Lua Version"] --> B["Set Include Paths"]
    B --> C{"Platform?"}
    
    C -->|"Unix/Linux"| D["Make all"]
    C -->|"Windows"| E["Visual Studio Build"]
    
    D --> F["Compile Source Files"]
    E --> G["Pre-build: Get Source Version"]
    G --> H["Compile Source Files"]
    
    F & H --> I["Link with Lua Library"]
    
    I --> J["Generate luadec"]
    I --> K["Generate luareplace"]
    I --> L["Generate luaopswap"]
    
    M["Optional Debug Flags"] --> |"If selected"| F
    N["Optional Memory Watch"] --> |"If selected"| F
```

Sources: [luadec/Makefile:49-84](), [vcproj-5.1/luadec.vcproj:26-93]()

## Summary

The Luadec build system provides a flexible, cross-platform approach to compiling the decompiler and its auxiliary tools. It supports multiple Lua versions and various build configurations, making it adaptable to different development and production environments. The system detects the build environment and version control information automatically, simplifying the build process for users.

For platform-specific build instructions, see [Unix/Linux Build](#5.1) or [Windows Build](#5.2).

---

