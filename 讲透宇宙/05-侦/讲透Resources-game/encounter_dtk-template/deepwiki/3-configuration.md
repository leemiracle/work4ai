<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/dtk-template · page 3 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/GAMEID/config.example.yml](config/GAMEID/config.example.yml)
- [config/GAMEID/config.yml](config/GAMEID/config.yml)
- [configure.py](configure.py)

</details>



This document describes the configuration system in the DTK template repository. Configuration files and options control how the decompilation project is set up, analyzed, built, and verified. This document focuses on the structure and content of configuration files, how they are processed, and the various configuration options available to users.

For specific details about game configuration, see [Game Configuration](#3.1).  
For information about symbols and splits files, see [Symbols and Splits](#3.2).

## Configuration Overview

The configuration system in DTK combines static configuration files with command-line options to determine how to build and analyze the decompilation project. It handles settings for:

- Game identification and verification
- File paths for objects, symbols, and build outputs
- Compiler and linker options
- Module definitions (main executable and REL files)
- Build behavior and optimization settings

**Configuration Flow Diagram**

```mermaid
flowchart TD
    A["config.yml"] --> |"read by"| B["configure.py"]
    C["symbols.txt"] --> |"read by"| B
    D["splits.txt"] --> |"read by"| B
    E["Command-line Args"] --> |"modify"| B
    B --> |"creates"| F["ProjectConfig"]
    F --> |"generates"| G["build.ninja"]
    F --> |"generates"| H["objdiff.json"]
    F --> |"generates"| I["compile_commands.json"]
```

Sources: [configure.py:123-128](), [configure.py:20-27]()

## Configuration Files

The configuration system relies on several key files:

| File | Purpose |
|------|---------|
| config/GAMEID/config.yml | Main configuration file for the game |
| config/GAMEID/symbols.txt | Defines symbol names, addresses, and sizes |
| config/GAMEID/splits.txt | Defines code and data sections |
| build.sha1 | SHA1 checksums for verification |

### config.yml Structure

The `config.yml` file is the central configuration file that defines how the decompilation project is set up and built. DTK also provides a detailed example file (`config.example.yml`) with annotations for all available options.

Basic structure of a `config.yml` file:

```mermaid
classDiagram
    class "config.yml" {
        name: String
        object: String
        hash: String
        object_base: String
        symbols: String
        splits: String
        mw_comment_version: Integer
        modules: Module[]
        extract: ExtractConfig[]
        block_relocations: RelocationConfig[]
        add_relocations: RelocationConfig[]
    }
    class "Module" {
        object: String
        hash: String
        name: String
        symbols: String
        splits: String
        map: String
        force_active: String[]
        ldscript_template: String
        links: String[]
    }
    "config.yml" --> "Module" : contains
```

Sources: [config/GAMEID/config.yml:1-16](), [config/GAMEID/config.example.yml:1-178]()

## Core Configuration Parameters

The most essential configuration parameters define what game is being decompiled and where its files are located:

| Parameter | Description | Example |
|-----------|-------------|---------|
| object_base | Base directory for game files | orig/GAMEID |
| object | Path to the main DOL file | sys/main.dol |
| hash | SHA-1 hash for verification | 0123456789abcdef0123456789abcdef01234567 |
| symbols | Path to symbols file | config/GAMEID/symbols.txt |
| splits | Path to splits file | config/GAMEID/splits.txt |
| mw_comment_version | Version for .comment sections | 11 |

Additional optional parameters control analysis behavior, extraction, and other advanced features as documented in `config.example.yml`.

Sources: [config/GAMEID/config.yml:1-9](), [config/GAMEID/config.example.yml:8-93]()

## Command-line Configuration

The `configure.py` script accepts various command-line arguments that can override or supplement the configuration from `config.yml`.

**Command-line Configuration Flow**

```mermaid
flowchart TD
    A["configure.py"] --> |"processes"| B["Command-line Args"]
    B --> C["--version"]
    B --> D["--build-dir"]
    B --> E["--binutils"]
    B --> F["--compilers"]
    B --> G["--map"]
    B --> H["--debug"]
    B --> I["--non-matching"]
    B --> J["...other options"]
    A --> |"creates"| K["ProjectConfig object"]
    K --> |"sets"| L["config.version"]
    K --> |"sets"| M["config.build_dir"]
    K --> |"sets"| N["config.debug"]
    K --> |"sets"| O["...other properties"]
```

Important command-line options:

| Option | Description |
|--------|-------------|
| --version | Version to build |
| --build-dir | Base build directory |
| --binutils | Path to binutils |
| --compilers | Path to compilers |
| --map | Generate map file(s) |
| --debug | Build with debug info |
| --non-matching | Build equivalent but non-matching objects |
| --verbose | Print verbose output |

Sources: [configure.py:35-121](), [configure.py:128-142]()

## Configuration Processing

The configuration processing occurs in the following steps:

1. Command-line arguments are parsed
2. A `ProjectConfig` object is created
3. Basic configuration is applied (version, build directory, etc.)
4. Tool versions are set
5. Build flags are configured (ASM flags, linker flags, C flags)
6. Libraries are defined
7. The build system is generated

This process establishes all parameters needed for the build process to function correctly.

Sources: [configure.py:123-304]()

## Module Configuration

DTK supports multiple modules, including the main DOL and additional REL files. Each module has its own configuration specified in the `modules` section of `config.yml`.

**Module Configuration Structure**

```mermaid
flowchart TD
    A["config.yml"] --> B["Main Module Config"]
    A --> C["modules: []"]
    C --> D["Module 1"]
    C --> E["Module 2"]
    C --> F["..."]
    
    B --> G["name: main"]
    B --> H["object: sys/main.dol"]
    B --> I["hash: ..."]
    
    D --> J["object: files/module.rel"]
    D --> K["hash: ..."]
    D --> L["symbols: config/GAMEID/module/symbols.txt"]
    D --> M["splits: config/GAMEID/module/splits.txt"]
```

Sources: [config/GAMEID/config.yml:11-15](), [config/GAMEID/config.example.yml:99-136]()

## Configuration File Format

The configuration files use YAML format for readability and structure. The format supports:

- Key-value pairs for simple options
- Arrays for lists of options
- Nested structures for complex configurations
- Comments for documentation

Example minimal configuration:

```yaml
object_base: orig/GAMEID
object: sys/main.dol
hash: 0123456789abcdef0123456789abcdef01234567
symbols: config/GAMEID/symbols.txt
splits: config/GAMEID/splits.txt
mw_comment_version: 11
```

More complex configurations can specify modules, extraction settings, and relocation options as shown in the example configuration file.

Sources: [config/GAMEID/config.yml:1-16](), [config/GAMEID/config.example.yml:1-178]()

## Advanced Configuration Options

DTK supports several advanced configuration options for special use cases:

### Asset Extraction

```mermaid
flowchart LR
    A["extract: []"] --> B["symbol: SomeSymbol"]
    A --> C["binary: Lib/SomeSymbol.bin"]
    A --> D["header: Lib/SomeSymbol.inc"]
```

### Relocation Control

```mermaid
flowchart LR
    A["block_relocations: []"] --> B["target: .data:0x80130140"]
    A --> C["source: .text:0x80047160"]
    A --> D["end: .text:0x800471A8"]
    
    E["add_relocations: []"] --> F["source: .text:0x800473F4"]
    E --> G["type: sda21"]
    E --> H["target: mesWInsert"]
    E --> I["addend: -1"]
```

Sources: [config/GAMEID/config.example.yml:138-177]()

## Compiler and Linker Configuration

The configuration system also handles compiler and linker settings through the `configure.py` script. These settings determine how the source code is compiled and linked into the final executable.

**Compiler Flags Structure**

```mermaid
flowchart TD
    A["configure.py"] --> B["cflags_base"]
    A --> C["cflags_runtime"]
    A --> D["cflags_rel"]
    
    B --> E["Common compiler flags"]
    C --> F["Runtime library flags"]
    D --> G["REL module flags"]
    
    H["Debug flags"] --> |"conditional"| B
    I["Command-line args"] --> |"modify"| B
```

The configuration system provides several predefined sets of compiler flags:

- `cflags_base`: Base flags common to most GC/Wii games
- `cflags_runtime`: Flags for Metrowerks library code
- `cflags_rel`: Flags for REL (relocatable) modules

Sources: [configure.py:179-227](), [configure.py:152-170]()

## Integration with Build System

The configuration system integrates directly with the build system. After processing the configuration, `configure.py` generates the necessary build files:

1. `build.ninja`: The main build script for the ninja build system
2. `objdiff.json`: Configuration for the object diff tool
3. `compile_commands.json`: Used by language servers like clangd

These generated files control the entire build process based on the configuration settings.

Sources: [configure.py:307-308]()

---

