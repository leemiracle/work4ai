<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/dtk-template · page 7 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/objdiff.png](assets/objdiff.png)
- [config/GAMEID/build.sha1](config/GAMEID/build.sha1)
- [docs/splits.md](docs/splits.md)
- [docs/symbols.md](docs/symbols.md)

</details>



This page provides detailed reference information for the DTK template repository. It serves as a technical documentation for configuration file formats, memory model concepts, and system components that developers working on decompilation projects will need to understand. For an overview of the entire system, see [Overview](#1).

## Configuration File Formats

This section documents the key configuration file formats used in the DTK template.

### splits.txt

The `splits.txt` file defines the memory layout of decompiled code, specifying where each section of a file should be placed in memory.

#### Format

```
path/to/file.cpp: [file attributes]
    section     [section attributes]
    ...
```

Where:
- `path/to/file.cpp` is the source file path, usually relative to `src/`. The file does **not** need to exist to start.

#### File Attributes

| Attribute | Description |
|-----------|-------------|
| `comment:` | Overrides the `mw_comment_version` setting in config.yml. `comment:0` disables comment section generation. |
| `order:` | Influences the resolved link order of objects (optional, as DTK will generate link order automatically). |

#### Section Attributes

| Attribute | Description |
|-----------|-------------|
| `start:` | The start address of the section (absolute for DOLs, section-relative for RELs). |
| `end:` | The end address of the section. |
| `align:` | Specifies the alignment of the section (optional). |
| `rename:` | Writes the section under a different name (e.g., for `.ctors$10`). |
| `common` | Marks a BSS section as common (see [Common BSS](#7.2)). |
| `skip` | Skips this data when writing the object file (for linker-generated data). |

Example:

```
path/to/file.cpp:
    .text       start:0x80047E5C end:0x8004875C
    .ctors      start:0x803A54C4 end:0x803A54C8
    .data       start:0x803B1B40 end:0x803B1B60
    .bss        start:0x803DF828 end:0x803DFA8C
    .bss        start:0x8040D4AC end:0x8040D4D8 common
```

Sources: [docs/splits.md]()

### symbols.txt

The `symbols.txt` file contains all symbols for a module, with one symbol per line.

#### Format

```
symbol_name = section:address; // [attributes]
```

Where:
- `symbol_name` is the name of the symbol (for C++, this is the mangled name)
- `section` is the section the symbol is in (e.g., `.text`, `.data`, `.bss`)
- `address` is the address of the symbol (absolute for DOLs, section-relative for RELs)

#### Attributes

| Attribute | Description |
|-----------|-------------|
| `type:` | Symbol type: `function`, `object`, or `label` |
| `size:` | Size of the symbol |
| `scope:` | Symbol visibility: `global` (default), `local`, or `weak` |
| `align:` | Symbol alignment |
| `data:` | Data type for disassembly: `byte`, `2byte`, `4byte`, `8byte`, `float`, `double`, etc. |
| `hidden` | Marks symbol as "hidden" in the generated object (used for extab) |
| `force_active` | Prevents the symbol from being deadstripped |
| `noreloc` | Prevents contents from being interpreted as addresses |
| `noexport` | Excludes the symbol from being exported when `export_all` is enabled |
| `stripped` | Indicates a symbol that was stripped by the linker |

Example:

```
__dt__13mDoExt_bckAnmFv = .text:0x800DD2EC; // type:function size:0x5C scope:global align:4
```

Sources: [docs/symbols.md]()

## Configuration File Relationships

The following diagram illustrates how the configuration files interact with the build system:

```mermaid
graph TD
    subgraph "Configuration Files"
        config_yml["config/GAMEID/config.yml"] --> configure["configure.py"]
        symbols["symbols.txt"] --> configure
        splits["splits.txt"] --> configure
        build_sha1["config/GAMEID/build.sha1"] --> configure
    end

    subgraph "Build Generation"
        configure --> project_config["ProjectConfig object"]
        project_config --> project["tools/project.py"]
        project --> build_ninja["build.ninja"]
        project --> objdiff_json["objdiff.json"]
        project --> compile_commands["compile_commands.json"]
    end

    subgraph "Build Process"
        build_ninja --> ninja["ninja build system"]
        ninja --> objects["object files (.o)"]
        objects --> linker["mwld (linker)"]
        linker --> executables["DOL/REL files"]
    end
```

Sources: [configure.py](), [tools/project.py]()

## Common BSS

Common BSS refers to a special type of BSS section that's affected by the "common BSS inflation bug" in GameCube/Wii games. BSS (Block Started by Symbol) is the memory section containing uninitialized global variables.

### Common BSS Inflation Bug

The common BSS inflation bug is a quirk in the GameCube/Wii linker where certain uninitialized global variables can take up more space than expected during linking. This affects variables that:

1. Are not explicitly initialized
2. Have specific alignments
3. Are of certain sizes

When these variables are linked, the linker may allocate extra padding, leading to inconsistencies in the memory layout.

### Handling in DTK Template

To properly handle common BSS sections, they should be marked with the `common` attribute in the `splits.txt` file:

```
path/to/file.cpp:
    .bss        start:0x8040D4AC end:0x8040D4D8 common
```

The following diagram illustrates how common BSS variables are handled differently from regular BSS variables:

```mermaid
graph TD
    subgraph "Source Code"
        normal_var["int regularVar;"] --> compile
        common_var["int commonVar;"] --> compile
    end
    
    compile["Compilation"] --> obj["Object Files"]
    
    obj --> linker["mwld Linker"]
    
    linker --> normal["Regular BSS: Size Preserved"]
    linker --> inflated["Common BSS: Size Inflated"]
    
    normal --> final_bss["Final BSS Section"]
    inflated --> final_bss
    
    subgraph "splits.txt Configuration"
        bss_regular[".bss start:0x803DF828 end:0x803DFA8C"]
        bss_common[".bss start:0x8040D4AC end:0x8040D4D8 common"]
    end
    
    bss_regular --> normal
    bss_common --> inflated
```

Sources: [docs/splits.md:52-54]()

## Comment Section

The Comment Section (`.comment`) refers to a special section in object files generated by the Metrowerks compiler that contains metadata about the compilation. In the DTK template, proper handling of comment sections is critical for achieving matching decompilations.

### Purpose

The comment section stores information such as:
- Compiler version
- Compilation options
- Export symbols information
- Other metadata used by the linker

### Configuration

The comment section generation can be controlled through:

1. The `mw_comment_version` setting in `config.yml`
2. The `comment:` attribute for individual files in `splits.txt`

Setting `comment:0` for a file disables comment section generation, which is necessary for files that weren't compiled with the Metrowerks compiler (such as assembly files).

Example in `splits.txt`:
```
TRK_MINNOW_DOLPHIN/ppc/Export/targsupp.s: comment:0
```

For symbols that shouldn't be deadstripped, the `force_active` attribute marks the symbol as "exported" in the generated object's comment section and adds it to the `FORCEACTIVE` section in the generated linker script.

```mermaid
graph TD
    subgraph "Comment Section Control"
        config_yml["config.yml"] -->|"mw_comment_version"| comment_gen["Comment Section Generation"]
        splits_txt["splits.txt"] -->|"comment: attribute"| comment_gen
        symbols_txt["symbols.txt"] -->|"force_active attribute"| export["Export Symbol Settings"]
        export --> comment_gen
    end
    
    comment_gen --> obj_files["Object Files"]
    obj_files --> linker["mwld Linker"]
    linker --> final_binary["Final Binary"]
    
    subgraph "Linker Configuration"
        export -->|"FORCEACTIVE"| ldscript["ldscript.lcf"]
        ldscript --> linker
    end
```

Sources: [docs/splits.md:29-32](), [docs/symbols.md:36-37]()

## Dependencies

The DTK template relies on several external dependencies to function properly. These dependencies are managed through the `tools/download_tool.py` script, which downloads the necessary tools based on the project configuration.

### Core Dependencies

| Dependency | Purpose |
|------------|---------|
| **Metrowerks CodeWarrior** | Compiler toolchain for GameCube/Wii games |
| **Ninja** | Build system used for fast, parallel builds |
| **Python 3** | Used for configuration scripts and build automation |
| **objdiff** | Tool for comparing decompiled code with original binaries |

### Development Environment Dependencies

| Dependency | Purpose |
|------------|---------|
| **clangd** | Language server for IDE integration, uses `compile_commands.json` |
| **VSCode Extensions** | Recommended for optimal development experience |

### Dependency Management

The following diagram illustrates how dependencies are managed within the DTK template:

```mermaid
graph TD
    subgraph "Dependency Management"
        download_tool["tools/download_tool.py"] --> compiler_tools["Compiler Tools"]
        download_tool --> build_tools["Build Tools"]
        
        config_yml["config/GAMEID/config.yml"] --> configure["configure.py"]
        configure --> project["tools/project.py"]
        
        project --> compile_commands["compile_commands.json"]
        compile_commands --> clangd["clangd Language Server"]
    end
    
    subgraph "Build Process"
        compiler_tools --> compile["Compilation"]
        build_tools --> build["Build Execution"]
        
        configure --> build
        compile --> build
        build --> verification["SHA1 Verification"]
    end
    
    verification -->|"compares with"| build_sha1["config/GAMEID/build.sha1"]
```

Sources: System Architecture Analysis diagrams provided

## Configuration SHA1 Verification

The DTK template verifies that the decompiled code matches the original binaries by comparing SHA1 hashes. These hashes are stored in the `config/GAMEID/build.sha1` file and are checked during the build process.

### Format

```
<sha1_hash>  build/GAMEID/main.dol
<sha1_hash>  build/GAMEID/module/module.rel
```

Example:
```
0123456789abcdef0123456789abcdef01234567  build/GAMEID/main.dol
0123456789abcdef0123456789abcdef01234567  build/GAMEID/module/module.rel
```

The build system will compare the generated binaries with these hash values to verify that the decompilation produces matching output.

Sources: [config/GAMEID/build.sha1]()

---

