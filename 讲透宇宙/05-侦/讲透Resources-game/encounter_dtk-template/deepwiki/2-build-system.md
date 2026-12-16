<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/dtk-template · page 2 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [configure.py](configure.py)
- [tools/ninja_syntax.py](tools/ninja_syntax.py)
- [tools/project.py](tools/project.py)

</details>



The DTK (Decomposition Toolkit) Template build system provides a framework for compiling GameCube/Wii decompilation projects. It orchestrates the entire process from source code configuration to final executable generation, handling the complex build steps required for matching decompilation projects.

For detailed information about project configuration options, see [Configuration](#3). For information about the available tools and utilities, see [Tools and Utilities](#4).

## Overview

The build system is designed around a two-stage process:

1. **Configuration Stage**: The `configure.py` script processes project configuration and generates build files
2. **Build Stage**: The Ninja build system executes the generated build files to compile and link the project

This separation allows for flexibility in project configuration while maintaining efficient incremental builds.

Sources: [configure.py:1-14](), [tools/project.py:1-11]()

## Key Components

```mermaid
flowchart TB
    subgraph "Configuration Stage"
        configure["configure.py"]
        project["tools/project.py"]
        config_yml["config.yml"]
        symbols["symbols.txt"]
        splits["splits.txt"]
    end

    subgraph "Build Stage"
        ninja["Ninja Build System"]
        build_ninja["build.ninja"]
        object_files["Object Files (.o)"]
        executables["Executables (DOL/REL)"]
    end

    subgraph "Support Components"
        ninja_syntax["tools/ninja_syntax.py"]
        download_tool["tools/download_tool.py"]
        build_tools["Compilers & Tools"]
    end

    configure -->|"configures"| project
    config_yml --> configure
    symbols --> configure
    splits --> configure
    
    project -->|"generates"| build_ninja
    project -->|"generates"| objdiff["objdiff.json"]
    project -->|"generates"| compile_commands["compile_commands.json"]
    
    build_ninja --> ninja
    ninja --> object_files
    object_files --> executables
    
    project -->|"uses"| ninja_syntax
    download_tool -->|"downloads"| build_tools
    build_tools -->|"used by"| ninja
```

Sources: [configure.py:15-33](), [tools/project.py:35-127]()

### configure.py

The `configure.py` script is the entry point to the build system. It:

1. Processes command-line arguments to configure the build
2. Sets up project-specific configurations like compiler flags and object match status
3. Creates a `ProjectConfig` object that defines the build environment
4. Calls `tools/project.py` to generate the build files

Key features:
- Defines version information for the project
- Sets compiler and linker flags
- Configures tool paths and versions
- Defines libraries and objects to be built
- Supports debug and non-matching builds

Sources: [configure.py:34-121](), [configure.py:123-313]()

### tools/project.py

The project generator is the core of the build system. It:

1. Generates `build.ninja` files that define the build rules and dependencies
2. Creates `objdiff.json` for object diffing and progress tracking
3. Generates `compile_commands.json` for IDE integration
4. Calculates build progress for reporting

The generator works with a `ProjectConfig` object that contains all necessary build parameters.

Sources: [tools/project.py:128-248](), [tools/project.py:386-396]()

### ProjectConfig Class

The `ProjectConfig` class in `tools/project.py` is a central data structure that holds all configuration information:

```mermaid
classDiagram
    class ProjectConfig {
        +build_dir: Path
        +src_dir: Path
        +tools_dir: Path
        +asm_dir: Optional[Path]
        +binutils_tag: Optional[str]
        +dtk_tag: Optional[str]
        +compilers_tag: Optional[str]
        +non_matching: bool
        +build_rels: bool
        +check_sha_path: Optional[Path]
        +config_path: Optional[Path]
        +asflags: Optional[List[str]]
        +ldflags: Optional[List[str]]
        +libs: Optional[List[Library]]
        +validate()
        +objects()
        +out_path()
        +compilers()
        +compiler_wrapper()
    }
```

Sources: [tools/project.py:129-248]()

### Ninja Build System

The build system leverages Ninja, a fast, small build system focused on speed. The `tools/ninja_syntax.py` module helps generate valid Ninja build files. The system:

1. Defines rules for compilation, linking, and other build steps
2. Creates build targets for each object file and executable
3. Manages dependencies to enable efficient incremental builds

Sources: [tools/ninja_syntax.py:1-20](), [tools/ninja_syntax.py:38-208]()

## Build Process

```mermaid
flowchart TD
    A["configure.py (Configuration)"] -->|"configures"| B["ProjectConfig Object"]
    B -->|"passed to"| C["generate_build()"]
    C -->|"calls"| D["generate_build_ninja()"]
    C -->|"calls"| E["generate_objdiff_config()"]
    C -->|"calls"| F["generate_compile_commands()"]
    
    D -->|"generates"| G["build.ninja"]
    G -->|"executed by"| H["ninja command"]
    
    H -->|"compiles"| I["C/C++ files (.c/.cpp)"]
    H -->|"assembles"| J["Assembly files (.s)"]
    I -->|"produces"| K["Object files (.o)"]
    J -->|"produces"| K
    
    K -->|"links"| L["ELF files (.elf/.plf)"]
    L -->|"converts to"| M["DOL/REL files"]
    
    H -->|"verifies"| N["SHA1 check"]
    H -->|"generates"| O["Progress report"]
```

Sources: [tools/project.py:386-396](), [tools/project.py:399-1333]()

### Build Configuration Generation

The build process begins with `configure.py`, which creates a `ProjectConfig` object and passes it to `generate_build()`. This function:

1. Calls `generate_build_ninja()` to create the `build.ninja` file
2. Calls `generate_objdiff_config()` to create `objdiff.json`
3. Calls `generate_compile_commands()` to create `compile_commands.json` for IDE integration

Sources: [tools/project.py:386-396]()

### Compilation Rules

The build system defines several key compilation rules:

| Rule Name | Description | Tool Used |
|-----------|-------------|-----------|
| `mwcc` | Compiles C/C++ files with MetroWerks compiler | mwcceppc.exe |
| `mwcc_sjis` | Compiles C/C++ files with Shift-JIS encoding | sjiswrap + mwcceppc.exe |
| `as` | Assembles assembly files | powerpc-eabi-as |
| `link` | Links object files into ELF files | mwldeppc.exe |
| `elf2dol` | Converts ELF files to DOL format | dtk elf2dol |
| `makerel` | Creates REL files for dynamic modules | dtk rel make |
| `host_cc` / `host_cpp` | Compiles files for host system (non-matching) | clang/clang++ |

Sources: [tools/project.py:602-747]()

### Linking and Output Generation

The build system supports linking for both the main executable (DOL) and dynamic modules (REL):

1. For the main executable (module ID 0):
   - Links object files into an ELF file
   - Converts the ELF file to DOL format

2. For dynamic modules (module ID > 0):
   - Links object files into PLF (Partial Linking Format) files
   - Converts PLF files to REL format using the `dtk rel make` command

Sources: [tools/project.py:761-842](), [tools/project.py:1062-1132]()

## Object Management

The build system tracks objects using the `Object` class, which contains information about source files, output paths, and compilation options.

```mermaid
classDiagram
    class Object {
        +name: str
        +completed: bool
        +options: Dict[str, Any]
        +src_path: Optional[Path]
        +asm_path: Optional[Path]
        +src_obj_path: Optional[Path]
        +asm_obj_path: Optional[Path]
        +host_obj_path: Optional[Path]
        +ctx_path: Optional[Path]
        +resolve(config, lib): Object
    }
```

Each object represents a compilation unit (typically a .c, .cpp, or .s file) and includes:
- Source file path
- Output object file path
- Completion status (matching or non-matching)
- Compilation flags and options

Sources: [tools/project.py:48-126]()

### Object Resolution

The build system resolves object configurations in a hierarchical manner:

1. Default options come from `ProjectConfig`
2. Library-specific options override defaults
3. Object-specific options override library options

This hierarchy allows for fine-grained control of compilation options.

Sources: [tools/project.py:79-126]()

## Custom Build Rules and Steps

The build system supports custom build rules and steps to extend its functionality for project-specific needs:

### Custom Build Rules

Custom project-specific rules can be defined in the `ProjectConfig.custom_build_rules` list. Each rule defines:
- A name
- A command
- Optional additional properties (description, depfile, etc.)

Sources: [tools/project.py:684-699]()

### Custom Build Steps

The build system supports custom build steps at different points in the build process:
- `pre-compile`: Before compilation of source files
- `post-compile`: After compilation but before linking
- `post-link`: After linking but before DOL/REL generation
- `post-build`: After all build steps are complete

These steps are defined in `ProjectConfig.custom_build_steps` and allow for project-specific processing of files.

Sources: [tools/project.py:701-731]()

## Progress Tracking

The build system includes built-in progress tracking functionality:

1. Calculates completion percentage based on matching/non-matching objects
2. Generates a `report.json` file for visualization
3. Supports categorization of progress (e.g., by module or code type)
4. Can generate difference reports to track progress changes

Sources: [tools/project.py:1196-1288]()

## Conclusion

The DTK Template build system provides a comprehensive framework for decompilation projects, handling the complex build process required for matching decompilation while providing flexibility for customization. By separating configuration from build execution, it enables efficient incremental builds while maintaining the precision required for exact matching.

---

