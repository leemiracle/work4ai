# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.example.md](README.example.md)
- [README.md](README.md)

</details>



This page provides an introduction to the DTK (Decomposition Toolkit) Template repository, a comprehensive framework designed to streamline the creation and management of GameCube/Wii game decompilation projects. For specific setup instructions, see [Getting Started](#1.2).

## Purpose and Scope

The DTK Template serves as a scaffold for new GameCube/Wii decompilation projects, providing a standardized structure and build system that handles the complex process of:
- Game binary extraction and analysis
- Code decompilation organization
- Build configuration and generation
- Progress tracking
- Development tooling integration

The repository provides the infrastructure needed to start a decompilation project without manually setting up the build system, allowing developers to focus on the actual decompilation work.

Sources: [README.md:1-6](), [README.md:34-47]()

## Core Architecture

The DTK Template is built around a centralized configuration and build generation system that manages the entire decompilation workflow.

```mermaid
flowchart TD
    subgraph "Core Components"
        configure["configure.py"] --> |creates| projectConfig["ProjectConfig"]
        projectConfig --> |used by| project["tools/project.py"]
        project --> |generates| buildFiles["Build Files"]
    end

    subgraph "Configuration Files"
        configYml["config/GAMEID/config.yml"] --> configure
        symbols["symbols.txt"] --> configure
        splits["splits.txt"] --> configure
    end

    subgraph "Build System"
        buildFiles --> |consumed by| ninja["Ninja Build System"]
        ninja --> |produces| outputs["DOL/REL Files"]
    end

    subgraph "Development Tools"
        project --> |generates| objdiffJson["objdiff.json"]
        project --> |generates| compileCommands["compile_commands.json"]
        objdiffJson --> |used by| objdiff["objdiff Tool"]
        compileCommands --> |used by| clangd["clangd Language Server"]
    end

    subgraph "Support Tools"
        downloadTool["tools/download_tool.py"]
        decompctx["tools/decompctx.py"]
        changesFmt["tools/changes_fmt.py"]
        transformDep["tools/transform_dep.py"]
    end
```

Sources: [README.md:48-59](), [README.md:38-46]()

## Build System Process Flow

The build process follows a structured flow from original game files to verified executables:

```mermaid
flowchart LR
    original["Original Game Files"] --> |extraction| origDir["orig/GAMEID Directory"]
    origDir --> |read by| configure["configure.py"]
    configure --> |generates| buildNinja["build.ninja"]
    buildNinja --> |drives| ninja["Ninja Build System"]
    
    subgraph "Build Process"
        ninja --> |compiles| objects["Object Files"]
        objects --> |links| executables["DOL/REL Files"]
        executables --> |verifies| verification["SHA1 Verification"]
    end
    
    subgraph "Progress Tracking"
        ninja --> |generates| report["report.json"]
        report --> |calculates| progress["Progress Report"]
    end
```

Sources: [README.md:38-46](), [README.md:48-59]()

## Key Features

DTK Template provides a rich set of features for decompilation projects:

| Feature | Description |
|---------|-------------|
| Minimal Dependencies | Only requires Python and Ninja build system |
| Simple Configuration | Centralized in `config.yml`, `symbols.txt`, and `splits.txt` |
| Multi-version Support | Supports different game versions via separate configurations |
| Automated Analysis | Handles many time-consuming tasks automatically |
| REL Support | Builds relocatable modules (RELs) alongside main binaries |
| No Manual Assembly | Automatically splits DOL into relocatable objects |
| Progress Tracking | Calculates and reports decompilation progress |
| IDE Integration | Generates files for IDE support (compile_commands.json) |
| Diffing Workflow | Integration with objdiff for comparing decompiled code |
| CI Support | Templates for GitHub Actions workflows |

Sources: [README.md:35-47]()

## Project Structure

The DTK Template establishes a standardized directory structure for decompilation projects:

```mermaid
graph TD
    root["Repository Root"] --> configure["configure.py"]
    root --> config["config/"]
    root --> build["build/"]
    root --> orig["orig/"]
    root --> src["src/"]
    root --> include["include/"]
    root --> tools["tools/"]
    
    config --> gameConfig["GAMEID/"]
    gameConfig --> configYml["config.yml"]
    gameConfig --> buildSha1["build.sha1"]
    
    orig --> gameOrig["GAMEID/"]
    gameOrig --> gameFiles["Game Files"]
    
    tools --> project["project.py"]
    tools --> downloadTool["download_tool.py"]
    tools --> decompCtx["decompctx.py"]
    tools --> otherTools["Other Utility Scripts"]
```

Sources: [README.md:48-59]()

## Component Relationships

The system follows a hierarchical structure with clear relationships between components:

```mermaid
graph TD
    subgraph "User Configuration"
        configFiles["Configuration Files"] --> |defines| gameSpec["Game Specifications"]
        gameSpec --> |provides| buildParams["Build Parameters"]
    end
    
    subgraph "Project Generation"
        configure["configure.py"] --> |processes| buildParams
        configure --> |creates| projConfig["ProjectConfig Object"]
        projConfig --> |used by| project["tools/project.py"]
        project --> |generates| buildSystem["Build System Files"]
    end
    
    subgraph "Build Execution"
        buildSystem --> |consumed by| ninja["Ninja"]
        ninja --> |builds| outputs["Game Executables"]
        outputs --> |verified against| hashes["SHA1 Hashes"]
    end
    
    subgraph "Development Support"
        project --> |generates| devTools["Development Tool Configs"]
        devTools --> |enables| workflows["Developer Workflows"]
    end
```

Sources: [README.md:38-47](), [README.md:48-59]()

## Configuration System

The configuration system uses several key files to control the decompilation process:

| File | Purpose |
|------|---------|
| `config/GAMEID/config.yml` | Main configuration file defining compiler options, libraries, and build settings |
| `symbols.txt` | Defines memory addresses for functions and data |
| `splits.txt` | Controls how the binary is split into source files |
| `config/GAMEID/build.sha1` | SHA-1 hashes for verification of built artifacts |

The `configure.py` script processes these configuration files and generates a build system that respects the specified settings.

Sources: [README.md:38-40]()

## Key System Interactions

The DTK Template architecture centers around several core interactions that enable the decompilation workflow:

1. **Configuration Processing**:
   - `configure.py` reads user configuration files and creates a `ProjectConfig` object
   - This configuration defines how the game binary will be processed

2. **Build Generation**:
   - `tools/project.py` uses the configuration to generate build files
   - The primary output is `build.ninja`, which defines the build rules

3. **Build Execution**:
   - The Ninja build system processes the build files to compile and link code
   - The build system handles dependencies and incremental builds

4. **Development Support**:
   - Generation of `objdiff.json` for the objdiff tool
   - Generation of `compile_commands.json` for IDE integration
   - Support tools for specific development tasks

Sources: [README.md:38-47](), [README.md:48-59]()

## Related Pages

For more detailed information about specific components of the DTK Template system, refer to:
- [Project Structure](#1.1) - Detailed explanation of the directory structure
- [Getting Started](#1.2) - Step-by-step guide for setting up a new project
- [Build System](#2) - In-depth overview of the build system architecture
- [Configuration](#3) - Detailed explanation of configuration files
- [Tools and Utilities](#4) - Information about supporting tools

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document outlines the standard organization of a DTK (Decomposition Toolkit) template project, describing the directory layout and key files that form the foundation of a GameCube/Wii decompilation project. For information about getting started with a new project, see [Getting Started](#1.2).

## Directory Structure Overview

The DTK template organizes files into a specific structure designed to separate configuration, source code, and build artifacts:

```mermaid
graph TD
    root["Project Root"] --> configure["configure.py"]
    root --> config["config/"]
    root --> src["src/"]
    root --> include["include/"]
    root --> tools["tools/"]
    root --> orig["orig/"]
    root --> build["build/"]
    
    config --> gameconfig["GAMEID/"]
    gameconfig --> configyml["config.yml"]
    gameconfig --> buildsha1["build.sha1"]
    
    root --> symbols["symbols.txt"]
    root --> splits["splits.txt"]
    
    root --> buildninja["build.ninja"]
    root --> objdiffjson["objdiff.json"]
    root --> compilecommands["compile_commands.json"]
    
    style buildninja stroke-dasharray: 5 5
    style objdiffjson stroke-dasharray: 5 5
    style compilecommands stroke-dasharray: 5 5
    style build stroke-dasharray: 5 5
```

*Note: Dashed boxes represent generated files/directories that are not checked into version control.*

Sources: [README.md:48-65]()

## Core Directories and Files

Here's a detailed breakdown of each component in the project structure:

| Path | Purpose |
|------|---------|
| `configure.py` | Main script for configuring the build environment and generating build files |
| `config/[GAMEID]/` | Configuration files for specific game versions |
| `config/[GAMEID]/config.yml` | Main configuration file defining compiler settings, libraries, etc. |
| `config/[GAMEID]/build.sha1` | SHA-1 hashes for verification of built artifacts |
| `src/` | C/C++ source code files |
| `include/` | C/C++ header files |
| `tools/` | Utility scripts shared across decompilation projects |
| `symbols.txt` | Defines memory addresses for functions and data |
| `splits.txt` | Defines how to split the original binary into compilable units |
| `build/` | Generated build artifacts (not committed to repository) |
| `orig/[GAMEID]/` | Original game files extracted from disc (not committed to repository) |

Sources: [README.md:48-65]()

## Configuration System

```mermaid
graph LR
    subgraph "Configuration Files"
        configyml["config/GAMEID/config.yml"]
        buildsha1["config/GAMEID/build.sha1"]
        symbols["symbols.txt"]
        splits["splits.txt"]
    end
    
    subgraph "Build System"
        configure["configure.py"]
        project["tools/project.py"]
    end
    
    subgraph "Generated Files"
        buildninja["build.ninja"]
        objdiffjson["objdiff.json"]
        compilecommands["compile_commands.json"]
    end
    
    configyml --> configure
    buildsha1 --> configure
    symbols --> configure
    splits --> configure
    
    configure --> project
    project --> buildninja
    project --> objdiffjson
    project --> compilecommands
```

Sources: [README.md:40-44]()

### Multiple Game Version Support

The DTK template supports multiple versions of a game through separate configuration directories:

```mermaid
graph TD
    configure["configure.py"] --> |"--version=v1.0"| v1config["config/GAMEID-v1.0/"]
    configure --> |"--version=v1.1"| v2config["config/GAMEID-v1.1/"]
    configure --> |"--version=v1.2"| v3config["config/GAMEID-v1.2/"]
    
    v1config --> v1configyml["config.yml"]
    v1config --> v1buildsha1["build.sha1"]
    
    v2config --> v2configyml["config.yml"]
    v2config --> v2buildsha1["build.sha1"]
    
    v3config --> v3configyml["config.yml"]
    v3config --> v3buildsha1["build.sha1"]
```

The appropriate version is selected using the `--version` flag when running `configure.py`.

Sources: [README.md:40]()

## Source and Include Organization

The `src/` and `include/` directories contain the actual decompilation code:

```mermaid
graph TD
    src["src/"] --> gamecode["Game Code (.c/.cpp)"]
    src --> asm["Assembly (.s)"]
    
    include["include/"] --> headers["Header Files (.h/.hpp)"]
    
    gamecode --> |"#include"| headers
    
    subgraph "Build Process"
        gamecode --> |"compile"| objects[".o files"]
        asm --> |"assemble"| objects
        objects --> |"link"| executable[".dol/.rel files"]
    end
```

The organization of source files typically mirrors the structure defined in the `splits.txt` file, which specifies how the original binary is divided into compilable units.

Sources: [README.md:57-58]()

## Tools Directory

The `tools/` directory contains utility scripts that support the decompilation process:

```mermaid
graph TD
    tools["tools/"] --> project["project.py"]
    tools --> downloadtool["download_tool.py"]
    tools --> ninjasyntax["ninja_syntax.py"]
    tools --> decompctx["decompctx.py"]
    tools --> transformdep["transform_dep.py"]
    tools --> changesfmt["changes_fmt.py"]
    
    project --> |"generates"| buildfiles["Build Files"]
    downloadtool --> |"downloads"| externaltools["External Tools"]
    decompctx --> |"generates"| contextfiles["Context Files for decomp.me"]
    transformdep --> |"converts"| depfiles["Dependency Files"]
    changesfmt --> |"formats"| objdifffiles["objdiff Reports"]
```

Key tools include:

| Tool | Purpose |
|------|---------|
| `project.py` | Handles build file generation and progress calculation |
| `download_tool.py` | Downloads required external build tools |
| `decompctx.py` | Generates context files for decomp.me |
| `transform_dep.py` | Converts dependency files between formats |
| `changes_fmt.py` | Formats objdiff reports |
| `ninja_syntax.py` | Provides Python API for generating Ninja build files |

For more detailed information about these tools, see [Tools and Utilities](#4).

Sources: [README.md:59]()

## Original and Build Files

```mermaid
graph TD
    subgraph "Original Files (Not Committed)"
        orig["orig/GAMEID/"] --> originaldol["game.dol"]
        orig --> originalrel["game.rel"]
    end
    
    subgraph "Build Process"
        configure["configure.py"] --> buildninja["build.ninja"]
        buildninja --> ninja["ninja build system"]
        ninja --> builddir["build/"]
    end
    
    subgraph "Build Artifacts (Not Committed)"
        builddir --> objfiles["Object Files (.o)"]
        builddir --> mapfile["Map File (.map)"]
        builddir --> executable["Executable (.dol/.rel)"]
    end
    
    originaldol --> |"compared against"| executable
    originaldol --> |"analyzed by"| configure
```

### Original Game Files (`orig/[GAMEID]/`)

This directory contains the original game files extracted from the disc. These files are not committed to the repository (listed in `.gitignore`), but the directory structure is preserved through `.gitkeep` files. Users must provide these files by extracting them from their own copy of the game.

### Build Directory (`build/`)

The `build/` directory contains all generated build artifacts. This directory is not committed to the repository and typically includes:

- Object files (`.o`)
- Map files (`.map`)
- Compiled executables (`.dol`, `.rel`, `.elf`)

Sources: [README.md:54-56](), [.gitignore:10-23]()

## Generated Files

Several important files are generated during the configuration and build process:

| File | Purpose |
|------|---------|
| `build.ninja` | Main build file used by the Ninja build system |
| `objdiff.json` | Configuration for the objdiff tool |
| `compile_commands.json` | Database used by language servers (e.g., clangd) |
| `ctx.*`, `*.ctx` | Context files for decomp.me |

These files are generated automatically and not committed to the repository.

Sources: [.gitignore:20-31]()

## Special Files

### `.gitignore`

The `.gitignore` file ensures that build artifacts, original game files, and generated configuration files are not committed to the repository. This helps keep the repository clean and focused on the actual decompilation work.

Key patterns in the `.gitignore` file include:

- Original files: `orig/*/*`, `*.dol`, `*.rel`, `*.elf`
- Build files: `build/`, `.ninja_*`, `build.ninja`
- Generated configs: `objdiff.json`, `compile_commands.json`
- Context files: `ctx.*`, `*.ctx`

Sources: [.gitignore:1-36]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.example.md](README.example.md)
- [docs/dependencies.md](docs/dependencies.md)
- [docs/getting_started.md](docs/getting_started.md)

</details>



This guide provides step-by-step instructions for setting up a new game decompilation project using the DTK (Decomposition Toolkit) Template. You'll learn how to initialize your project, configure it for your specific game, and perform the initial analysis required to begin decompilation work.

For information about the overall project structure, see [Project Structure](#1.1).

## Prerequisites

Before starting, ensure you have the necessary dependencies installed on your system:

### Windows

On Windows, it's **highly recommended** to use native tooling. WSL or msys2 are **not** required.

- Install [Python](https://www.python.org/downloads/) and add it to your PATH
  - Also available from the Windows Store
- Install Ninja build system
  - Quick install via pip: `pip install ninja`
  - Or download from GitHub and add to PATH

### macOS

- Install Ninja build system:
  ```sh
  brew install ninja
  ```
- Install Wine Crossover for Windows binary execution:
  ```sh
  brew install --cask --no-quarantine gcenx/wine/wine-crossover
  ```

### Linux

- Install Ninja build system from your package manager
- For non-x86/x86_64 platforms: Install Wine from your package manager
  - For x86/x86_64, wibo (a minimal 32-bit Windows binary wrapper) will be automatically downloaded

Sources: [docs/dependencies.md:1-41](), [README.example.md:31-72]()

## Project Setup Process

### Setup Flow

```mermaid
flowchart TD
    A["Create Repository from Template"] --> B["Clone Repository Locally"]
    B --> C["Configure Game ID"]
    C --> D["Extract Game Files"]
    D --> E["Configure Project"]
    E --> F["Generate Initial Build Files"]
    F --> G["Perform Initial Analysis"]
    G --> H["Post-Analysis Configuration"]
```

### Step-by-Step Instructions

1. **Create a new repository** from the DTK template
   - Use the GitHub template to create your own repository:
     ```
     https://github.com/new?template_name=dtk-template&template_owner=encounter
     ```
   - Clone your new repository to your local machine

2. **Prepare the game files directory**
   - Rename the `orig/GAMEID` directory to match your game's ID
   - For example, use `GLZE01` for The Legend of Zelda: The Wind Waker

3. **Extract the game files**
   - For GameCube games: In Dolphin emulator, use "Extract Entire Disc" 
   - For Wii games: In Dolphin emulator, use "Data Partition" → "Extract Entire Partition"
   - Place the extracted files in the `orig/[GAMEID]` directory

Sources: [docs/getting_started.md:1-9]()

## Initial Configuration

After setting up the directory structure, configure the project:

1. **Configure the game settings**:
   - Rename `config/GAMEID` directory to match your game's ID
   - Modify `config/[GAMEID]/config.yml` using `config.example.yml` as a reference
   - If your game doesn't use REL files, you can remove the `modules` list in `config.yml`

2. **Generate verification checksums**:
   - Create a `config/[GAMEID]/build.sha1` file containing SHA-1 hashes of build artifacts
   - This can be done using the DTK tool:
     ```sh
     dtk shasum orig/[GAMEID]/sys/main.dol orig/[GAMEID]/files/*.rel -o config/[GAMEID]/build.sha1
     ```

3. **Adjust verification paths**:
   - Modify the paths in `build.sha1` to point to the `build` directory instead of `orig`
   - DOL path: `build/[GAMEID]/main.dol`
   - Module paths: `build/[GAMEID]/[module_name]/[module_name].rel`

4. **Update the configure script**:
   - Add your game ID to the `VERSIONS` dictionary in `configure.py`

### Configuration Components Relationship

```mermaid
graph TD
    A["config/[GAMEID]/config.yml"] -->|"Read by"| B["configure.py"]
    C["config/[GAMEID]/build.sha1"] -->|"Verification"| B
    B -->|"Generates"| D["build.ninja"]
    D -->|"Used by"| E["ninja build system"]
```

Sources: [docs/getting_started.md:11-23]()

## Initial Build and Analysis

With the configuration in place, perform the initial build and analysis:

1. **Generate the build system**:
   ```sh
   python configure.py
   ```
   This creates the initial `build.ninja` file that guides the build process

2. **Run the initial analysis**:
   ```sh
   ninja
   ```
   This will analyze the game files and generate initial versions of:
   - `symbols.txt`: Contains memory addresses and symbols
   - `splits.txt`: Defines how the code should be split into files

If the initial analysis completes successfully, you'll have the foundation for starting your decompilation project. However, you may need to make additional adjustments before achieving a successful build.

Sources: [docs/getting_started.md:24-27](), [README.example.md:73-98]()

## Using Map Files

If your game includes `.map` files (symbol map files created during the original compilation), you can use them to automatically populate `symbols.txt` and `splits.txt` with more accurate information.

### Map File Processing

```mermaid
flowchart LR
    A["Original .map files"] -->|"Referenced in"| B["config.yml"]
    B -->|"Used by"| C["configure.py"]
    C -->|"Generates"| D["symbols.txt"]
    C -->|"Generates"| E["splits.txt"]
```

To use map files:

1. **Add map file references to your configuration**:
   - Add a `map` key to `config.yml` pointing to the main DOL map file (e.g., `orig/[GAMEID]/files/main.map`)
   - For RELs (modules), add a `map` key to each module entry in `config.yml`

2. **Handle common BSS if necessary**:
   - If the game uses common BSS, set the `common_start` parameter in `config.yml`
   - See `config.example.yml` for reference
   - For more information on common BSS, see [Common BSS](#7.2)

3. **Run the analysis again**:
   ```sh
   python configure.py
   ninja
   ```

4. **Remove map references after successful generation**:
   - Once `symbols.txt` and `splits.txt` are generated, remove the `map` fields from `config.yml` to avoid conflicts

Sources: [docs/getting_started.md:29-38]()

## Post-Analysis Configuration

After the initial analysis, you'll likely need to make adjustments to get a successful build.

### C++ Exceptions Setup

If your game uses C++ exceptions, you must set up a special split for the `__init_cpp_exceptions.cpp` file. The configuration differs depending on the linker version used by the original game.

You may need this setup if you see errors like:
```
runtime sources 'global_destructor_chain.c' and '__init_cpp_exceptions.cpp' both need to be updated to latest version.
```

#### For GameCube 1.0 - 2.6 Linkers

Add this to your `splits.txt` (adjust addresses for your specific game):

```
Runtime.PPCEABI.H/__init_cpp_exceptions.cpp:
	.text       start:0x803294EC end:0x80329568
	.ctors      start:0x80338680 end:0x80338684
	.dtors      start:0x80338820 end:0x80338828
	.sdata      start:0x803F67F0 end:0x803F67F8
```

To find the correct addresses:

| Section | How to Find | Notes |
|---------|-------------|-------|
| `.text` | Find `GetR2__Fv`, `__fini_cpp_exceptions`, and `__init_cpp_exceptions` symbols | End address = `__init_cpp_exceptions` + size |
| `.ctors` | Find `__init_cpp_exception_reference` or `_ctors` | Always size 4 |
| `.dtors` | Find `__destroy_global_chain_reference` or `_dtors` | Size 8 if `__fini_cpp_exceptions_reference` present, otherwise size 4 |
| `.sdata` | Find the `fragmentID` symbol | Usually size 8 (includes padding) |

#### For GameCube 2.7+ and Wii Linkers

Add this to your `splits.txt` (adjust addresses for your specific game):

```
Runtime.PPCEABI.H/__init_cpp_exceptions.cpp:
	.text       start:0x80345C34 end:0x80345CA4
	.ctors      start:0x803A54A0 end:0x803A54A4 rename:.ctors$10
	.dtors      start:0x803A56A0 end:0x803A56A4 rename:.dtors$10
	.dtors      start:0x803A56A4 end:0x803A56A8 rename:.dtors$15
	.sdata      start:0x80418CA8 end:0x80418CB0
```

To find the correct addresses:

| Section | How to Find | Notes |
|---------|-------------|-------|
| `.text` | Find `__fini_cpp_exceptions` and `__init_cpp_exceptions` symbols | End address = `__init_cpp_exceptions` + size |
| `.ctors$10` | Find `__init_cpp_exception_reference` or `_ctors` | Always size 4 |
| `.dtors$10` | Find `__destroy_global_chain_reference` or `_dtors` | Always size 4 |
| `.dtors$15` | Find `__fini_cpp_exceptions_reference` | Always size 4 |
| `.sdata` | Find the `fragmentID` symbol | Usually size 8 (includes padding) |

### Symbol Lookup Process

```mermaid
graph TD
    A["symbols.txt"] -->|"Find exception-related symbols"| B["Determine addresses for splits.txt"]
    B -->|"Configure"| C["splits.txt"]
    C -->|"Used by"| D["configure.py"]
    D -->|"Generates"| E["build.ninja"]
```

Sources: [docs/getting_started.md:40-132]()

## Next Steps

Once you've completed the initial setup and configuration:

1. **Rebuild the project**:
   ```sh
   python configure.py
   ninja
   ```

2. **Set up object diffing**:
   - An `objdiff.json` file will be generated in the project root
   - Download [objdiff](https://github.com/encounter/objdiff) to compare your build with the original
   - Configure objdiff to point to your project directory
   - Use objdiff to guide your decompilation efforts

3. **Begin decompilation work**:
   - Start by identifying and decompiling small, self-contained functions
   - Use objdiff to verify your decompiled code matches the original binary

For more information about the build system, see [Build System](#2).

Sources: [README.example.md:100-109]()

---

# Page: Build System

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

# Page: Project Generation

# Project Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/project.py](tools/project.py)

</details>



The Project Generation system is the core engine that converts configuration information into a complete build setup for decompilation projects. This page explains the `tools/project.py` file which provides the essential functionality to generate build files, configure the compilation process, and track decompilation progress. For information about how the overall configuration system works, see [Configuration System](#2.2).

## Overview

The Project Generator is a project-agnostic system designed to create:

1. `build.ninja` - Ninja build system rules and commands
2. `objdiff.json` - Configuration for the object diffing tool
3. `compile_commands.json` - Database for clangd language server

This component is intentionally separated from project-specific configurations to ensure reusability across different game decompilation projects.

```mermaid
flowchart TD
    subgraph "Project Generation System"
        ProjectConfig["ProjectConfig Object"]
        load_build_config["load_build_config()"]
        generate_build["generate_build()"]
        generate_build_ninja["generate_build_ninja()"]
        generate_objdiff_config["generate_objdiff_config()"]
        generate_compile_commands["generate_compile_commands()"]
    end

    subgraph "Input Files"
        config_json["config.json"]
        configure_py["configure.py"]
    end

    subgraph "Output Files"
        build_ninja["build.ninja"]
        objdiff_json["objdiff.json"]
        compile_commands_json["compile_commands.json"]
    end

    configure_py --> ProjectConfig
    ProjectConfig --> generate_build
    config_json --> load_build_config
    load_build_config --> generate_build
    
    generate_build --> generate_build_ninja
    generate_build --> generate_objdiff_config
    generate_build --> generate_compile_commands
    
    generate_build_ninja --> build_ninja
    generate_objdiff_config --> objdiff_json
    generate_compile_commands --> compile_commands_json
```

Sources: [tools/project.py:389-396](), [tools/project.py:12-17]()

## Core Components

The Project Generation system consists of several key classes that work together to define and process the build configuration.

### Object Class

The `Object` class represents a source file or object to be compiled in the project. It maintains metadata about the file, compilation options, and paths.

```mermaid
classDiagram
    class Object {
        name: str
        completed: bool
        options: Dict[str, Any]
        src_path: Path
        asm_path: Path
        src_obj_path: Path
        asm_obj_path: Path
        host_obj_path: Path
        ctx_path: Path
        resolve(config, lib): Object
    }
```

Important attributes:
- `name`: The object's identifier
- `completed`: Whether decompilation is completed
- `options`: Compilation flags and settings
- Various path attributes for source, assembly, and object files

The `resolve()` method finalizes options by merging project, library, and object-specific settings.

Sources: [tools/project.py:48-126]()

### ProjectConfig Class

The `ProjectConfig` class defines all configuration settings for the build process. It serves as the central repository for paths, toolchain settings, compilation flags, and progress tracking options.

```mermaid
classDiagram
    class ProjectConfig {
        build_dir: Path
        src_dir: Path
        tools_dir: Path
        asm_dir: Path
        binutils_tag: str
        dtk_tag: str
        compilers_tag: str
        non_matching: bool
        build_rels: bool
        check_sha_path: Path
        config_path: Path
        generate_map: bool
        asflags: List[str]
        ldflags: List[str]
        libs: List[Library]
        linker_version: str
        progress: bool
        progress_categories: List[ProgressCategory]
        validate()
        objects(): Dict[str, Object]
        out_path(): Path
        compilers(): Path
        compiler_wrapper(): Path
        use_wibo(): bool
    }
```

The class provides methods to:
- Validate the configuration (`validate()`)
- Access resolved objects (`objects()`)
- Get output path information (`out_path()`)
- Access compiler information (`compilers()`, `compiler_wrapper()`)

Sources: [tools/project.py:135-277]()

### Build Configuration Data Structures

Several `TypedDict` classes define the structure of the build configuration:

```mermaid
classDiagram
    class BuildConfigUnit {
        object: str
        name: str
        autogenerated: bool
    }
    
    class BuildConfigModule {
        name: str
        module_id: int
        ldscript: str
        entry: str
        units: List[BuildConfigUnit]
    }
    
    class BuildConfigLink {
        modules: List[str]
    }
    
    class BuildConfig {
        version: str
        modules: List[BuildConfigModule]
        links: List[BuildConfigLink]
    }
    
    BuildConfigModule <|-- BuildConfig
    BuildConfigModule --> BuildConfigUnit
    BuildConfig --> BuildConfigLink
```

These structures describe:
- `BuildConfigUnit`: Individual compilation units
- `BuildConfigModule`: Modules (DOL or REL)
- `BuildConfigLink`: Link configurations for modules
- `BuildConfig`: Top-level build configuration

Sources: [tools/project.py:313-337]()

## Generation Process

The project generation follows a well-defined process to produce build files, objdiff configuration, and compile commands.

### Main Process Flow

```mermaid
flowchart TD
    validate["validate()"] --> objects["objects()"]
    objects --> load_build_config
    load_build_config --> generate_build_ninja
    generate_build_ninja --> generate_objdiff_config
    generate_objdiff_config --> generate_compile_commands
    
    subgraph "Configuration Validation"
        validate
        objects
    end
    
    subgraph "Build File Generation"
        generate_build_ninja
    end
    
    subgraph "Tool Configuration"
        generate_objdiff_config
        generate_compile_commands
    end
```

The `generate_build()` function coordinates this entire process:
1. Validates the project configuration
2. Gathers and resolves all objects
3. Loads the build configuration
4. Generates build.ninja, objdiff.json, and compile_commands.json

Sources: [tools/project.py:389-396]()

### Build.ninja Generation

The `generate_build_ninja()` function creates the build.ninja file, which contains:
1. Ninja build system configuration
2. Toolchain setup (compilers, linkers, etc.)
3. Build rules for compilation and linking
4. Source file compilation rules
5. Linking rules for executables (DOL) and relocatable modules (REL)
6. Progress calculation and reporting rules

This function handles downloading tools, setting up compilation flags, and configuring the build process for all source files.

Sources: [tools/project.py:399-1395]()

### Objdiff Configuration

The `generate_objdiff_config()` function generates the objdiff.json file, which:
1. Maps source objects to objdiff units
2. Sets up compiler configurations
3. Configures progress tracking
4. Preserves existing symbol mappings

This configuration enables the objdiff tool to analyze the matching status of decompiled code.

Sources: [tools/project.py:1399-1611]()

### Compile Commands Generation 

The `generate_compile_commands()` function creates compile_commands.json for clangd integration:
1. Converts MWCC (MetroWerks CodeWarrior) compiler flags to clang flags
2. Sets up compilation database entries for all source files
3. Configures includes, defines, and language settings

This enables IDE integration with language servers like clangd.

Sources: [tools/project.py:1613-1823]()

## Object Processing

A key aspect of the Project Generation system is how it processes source objects.

```mermaid
flowchart TD
    add_unit["add_unit(unit, link_step)"] --> check_obj["obj = objects.get(obj_name)"]
    check_obj -->|Found| check_src["Check source file exists"]
    check_obj -->|Not Found| add_orig["Add original object"]
    
    check_src -->|C/C++| c_build["c_build() - Add MWCC build rule"]
    check_src -->|ASM| asm_build["asm_build() - Add assembler build rule"]
    check_src -->|Not Found| skip["Skip or warn"]
    
    c_build --> add_ctx["Add context file generation"]
    c_build --> add_host["Add host build rule (if needed)"]
    
    asm_build --> link_obj["Add to link inputs"]
    c_build --> link_obj
    add_orig --> link_obj
    
    subgraph "Object Resolution"
        check_obj
        add_orig
    end
    
    subgraph "Source Processing"
        check_src
        c_build
        asm_build
        skip
    end
    
    subgraph "Build Rule Generation"
        add_ctx
        add_host
        link_obj
    end
```

For each unit in the build configuration:
1. The system finds the corresponding object in the objects dictionary
2. If the source file exists, it adds appropriate build rules (MWCC for C/C++, GNU as for assembly)
3. For C/C++ files, it adds context file generation for decomp.me and host build rules if needed
4. It adds the resulting object to the link inputs

Sources: [tools/project.py:970-1006]()

## Progress Calculation

The Project Generation system also includes functionality to calculate and report progress on the decompilation effort.

The `calculate_progress()` function:
1. Loads the progress report data (report.json)
2. Calculates metrics like completion percentages, matched bytes, etc.
3. Outputs progress information to the console and GitHub Actions summaries

Progress is tracked across multiple categories:
- Overall project
- DOL module
- REL modules
- Custom categories defined in the project configuration

Sources: [tools/project.py:1827-1917]()

## Integration Points

The Project Generation system integrates with several other components in the DTK template:

| Component | Integration Point |
|-----------|-------------------|
| Configuration System | Receives `ProjectConfig` from `configure.py` |
| Ninja Build System | Generates `build.ninja` file |
| objdiff Tool | Generates `objdiff.json` configuration |
| clangd | Generates `compile_commands.json` |
| decomp-toolkit | Configures tool usage in build rules |
| CI/CD | Generates progress reports for GitHub Actions |

These integration points allow the Project Generation system to serve as the central coordination point for the build process.

## Practical Example

Here's a simplified example of what happens during project generation:

1. `configure.py` creates a `ProjectConfig` with:
   - Paths to source, build directories
   - Compiler and linker settings
   - Library and object definitions

2. `generate_build()` is called with this configuration

3. The system loads or generates the build configuration file (config.json)

4. It generates `build.ninja` with rules for:
   - Compiling C/C++ files with MWCC
   - Assembling assembly files with GNU as
   - Linking object files into DOL/REL files
   - Verifying hashes
   - Calculating progress

5. It generates `objdiff.json` for the objdiff tool

6. It generates `compile_commands.json` for clangd

This process allows developers to simply run the generated build files to compile the project.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.py](configure.py)

</details>



The Configuration System is the central component in the DTK template repository that sets up the build environment based on user specifications. This page details how `configure.py` processes command-line arguments, defines project parameters, and prepares the necessary configuration for generating build files. For information about how these configurations are used to generate build files, see [Project Generation](#2.1), and for the complete build process flow, see [Build Process](#2.3).

## Overview

The Configuration System serves as the entry point for the build process, handling everything from command-line option parsing to defining compiler flags and game-specific settings. It creates a comprehensive `ProjectConfig` object that contains all the information needed for subsequent build steps.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["configure.py"]
    B --> C["ProjectConfig Object"]
    D["config.yml"] --> B
    E["build.sha1"] --> B
    F["symbols.txt"] --> B
    G["splits.txt"] --> B
    
    C --> H["Project Generation"]
    
    H --> I["build.ninja"]
    H --> J["objdiff.json"]
    H --> K["compile_commands.json"]
    
    subgraph "Configuration System"
        B
        C
    end
    
    subgraph "Input Files"
        D
        E
        F
        G
    end
    
    subgraph "Output Files"
        I
        J
        K
    end
```

Sources: [configure.py:1-28](). [configure.py:123-154]()

## Command-Line Interface

The Configuration System provides a rich command-line interface that allows users to customize the build process. The key options include:

| Option | Description |
|--------|-------------|
| `mode` | Script mode (`configure` or `progress`) |
| `--version`, `-v` | Version to build (from defined VERSIONS list) |
| `--build-dir` | Base build directory path |
| `--binutils` | Path to binutils |
| `--compilers` | Path to compilers |
| `--map` | Generate map file(s) |
| `--debug` | Build with debug info (non-matching) |
| `--wrapper` | Path to wibo or wine (non-Windows only) |
| `--dtk` | Path to decomp-toolkit binary or source |
| `--objdiff` | Path to objdiff-cli binary or source |
| `--sjiswrap` | Path to sjiswrap.exe |
| `--verbose` | Print verbose output |
| `--non-matching` | Build equivalent (but non-matching) or modded objects |
| `--no-progress` | Disable progress calculation |

The parsed arguments are used to configure the build environment via the `ProjectConfig` object.

Sources: [configure.py:15-122]()

## ProjectConfig Structure

The `ProjectConfig` object is the core of the Configuration System. It holds all the settings needed to generate build files and compile the project. Below is a visualization of its key properties:

```mermaid
classDiagram
    class ProjectConfig {
        version: str
        build_dir: Path
        dtk_path: Path
        objdiff_path: Path
        binutils_path: Path
        compilers_path: Path
        generate_map: bool
        non_matching: bool
        sjiswrap_path: Path
        progress: bool
        asm_dir: Path|None
        
        config_path: Path
        check_sha_path: Path
        asflags: List[str]
        ldflags: List[str]
        
        linker_version: str
        reconfig_deps: List[str]
        scratch_preset_id: int|None
        
        libs: List[Dict]
        progress_categories: List[ProgressCategory]
        link_order_callback: Callable|None
    }
```

The `ProjectConfig` instance is initialized at the beginning of `configure.py` and populated throughout the script based on command-line arguments and project-specific configurations.

Sources: [configure.py:123-154](), [configure.py:228-229](), [configure.py:264-304]()

## Configuration Components

### Version Configuration

The system supports building different versions of a game by defining a list of version identifiers. The default version is specified, and users can override it with command-line arguments.

```python
DEFAULT_VERSION = 0
VERSIONS = [
    "GAMEID",  # 0
]
```

Sources: [configure.py:29-33](), [configure.py:125-126]()

### Tool Paths and Versions

The Configuration System manages paths to required tools and their versions. These tools include:

- binutils (for assembling and linking)
- compilers (Metrowerks CodeWarrior compilers)
- decomp-toolkit (DTK for decompilation tasks)
- objdiff (for comparing compiled object files)
- sjiswrap (for handling SJIS encoding)
- wibo (for running Windows tools on Linux)

```python
# Tool versions
config.binutils_tag = "2.42-1"
config.compilers_tag = "20240706"
config.dtk_tag = "v1.4.1"
config.objdiff_tag = "v2.7.1"
config.sjiswrap_tag = "v1.2.0"
config.wibo_tag = "0.6.11"
```

Sources: [configure.py:144-150](), [configure.py:57-105](), [configure.py:129-139]()

### Compiler and Linker Flags

The system defines several sets of compiler flags:

1. **Base Flags** (`cflags_base`): Common flags used by most GameCube/Wii games
2. **Runtime Flags** (`cflags_runtime`): Flags for Metrowerks runtime libraries
3. **REL Flags** (`cflags_rel`): Flags for REL files (relocatable modules)

Additionally, assembler flags (`asflags`) and linker flags (`ldflags`) are configured based on project needs and command-line options.

```mermaid
flowchart TD
    A["cflags_base"] --> B["Common compiler settings<br>(processor, optimization, etc.)"]
    
    A --> C["cflags_runtime"]
    A --> D["cflags_rel"]
    
    C --> E["Metrowerks runtime libraries<br>(linking with standard libraries)"]
    D --> F["REL modules<br>(relocatable code)"]
    
    G["asflags"] --> H["Assembly file compilation"]
    I["ldflags"] --> J["Binary linking"]
    
    K["Command-line args<br>(--debug, --map)"] --> A
    K --> G
    K --> I
```

Sources: [configure.py:155-227]()

## Object and Library Configuration

### Object Matching States

The system defines three states for source files:

| State | Description |
|-------|-------------|
| `Matching` | Object matches the original binary and should be linked |
| `NonMatching` | Object does not match and should not be linked |
| `Equivalent` | Object should be linked when configured with `--non-matching` |

Additionally, the `MatchingFor` helper function allows specifying that an object is matching only for specific game versions.

Sources: [configure.py:254-261]()

### Library Definitions

Libraries are defined in the `config.libs` list. Each library entry includes:

- Library name
- Metrowerks compiler version
- Compiler flags
- Progress category
- List of objects

Helper functions `DolphinLib` and `Rel` simplify the definition of standard libraries:

```python
def DolphinLib(lib_name: str, objects: List[Object]) -> Dict[str, Any]:
    return {
        "lib": lib_name,
        "mw_version": "GC/1.2.5n",
        "cflags": cflags_base,
        "progress_category": "sdk",
        "objects": objects,
    }
```

Sources: [configure.py:232-251](), [configure.py:266-277]()

## Build Modes

The Configuration System supports two operating modes:

1. **Configure Mode**: Generates build files (`build.ninja`, `objdiff.json`, and `compile_commands.json`) by calling `generate_build(config)`.
2. **Progress Mode**: Calculates and displays the decompilation progress by calling `calculate_progress(config)`.

The mode is selected via the command-line `mode` argument, with `configure` being the default.

```mermaid
flowchart TD
    A["configure.py"] --> B{"Mode?"}
    
    B -->|"configure (default)"| C["generate_build(config)"]
    B -->|"progress"| D["calculate_progress(config)"]
    
    C --> E["build.ninja"]
    C --> F["objdiff.json"]
    C --> G["compile_commands.json"]
    
    D --> H["Progress Report"]
```

Sources: [configure.py:35-42](), [configure.py:305-312]()

## Integration with Project Generation

The Configuration System creates the `ProjectConfig` object that is consumed by the Project Generation system (see [Project Generation](#2.1)). The `configure.py` script imports components from `tools/project.py` and calls its functions to generate build files or calculate progress.

```mermaid
sequenceDiagram
    participant User
    participant ConfigSys as "Configuration System<br>(configure.py)"
    participant ProjectGen as "Project Generation<br>(tools/project.py)"
    participant BuildSys as "Build System<br>(ninja)"
    
    User->>ConfigSys: Run with arguments
    ConfigSys->>ConfigSys: Parse arguments
    ConfigSys->>ConfigSys: Create ProjectConfig
    ConfigSys->>ConfigSys: Configure flags, tools, libs
    
    ConfigSys->>ProjectGen: generate_build(config)
    ProjectGen->>ProjectGen: Process configuration
    ProjectGen-->>ConfigSys: Return
    
    ConfigSys-->>User: Build files generated
    User->>BuildSys: Run ninja
    BuildSys->>BuildSys: Build project
    BuildSys-->>User: Compiled executables
```

Sources: [configure.py:20-27](), [configure.py:305-307]()

## Advanced Configuration

### Link Order Callback

The system provides an optional callback to adjust the link order of objects for each module. This can be used to add, remove, or reorder objects in the final executable. The callback is especially useful for non-matching builds where additional source files may need to be included.

```python
def link_order_callback(module_id: int, objects: List[str]) -> List[str]:
    # Don't modify the link order for matching builds
    if not config.non_matching:
        return objects
    if module_id == 0:  # DOL
        return objects + ["dummy.c"]
    return objects
```

Sources: [configure.py:280-294]()

### Progress Tracking

The Configuration System allows defining custom progress categories for tracking decompilation progress. These categories are used when calculating and displaying progress information.

```python
config.progress_categories = [
    ProgressCategory("game", "Game Code"),
    ProgressCategory("sdk", "SDK Code"),
]
```

Sources: [configure.py:297-303]()

## Summary

The Configuration System is the foundation of the build process in the DTK template repository. It provides a flexible and comprehensive way to configure the project through command-line arguments and code-defined settings. The resulting `ProjectConfig` object encapsulates all the information needed for subsequent build steps, enabling the generation of build files and compilation of the project.

Sources: [configure.py:1-13]()

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.example.md](README.example.md)
- [configure.py](configure.py)
- [tools/project.py](tools/project.py)

</details>



The build process in the DTK template defines the workflow for transforming source code into executable files while maintaining compatibility with the original game. This document explains the end-to-end build process, from initial configuration to final executable generation. For more details about the configuration system itself, see [Configuration System](#2.2), and for specifics on how Ninja is used in the build system, see [Ninja Build System](#2.4).

## Overview

The build process in DTK is designed to compile source code into object files that precisely match the original game's binaries. It handles both the DOL (main executable) and REL (relocatable modules) formats used by GameCube/Wii games.

```mermaid
flowchart TD
    A["Configuration (configure.py)"] --> B["Build File Generation (build.ninja)"]
    B --> C["Compilation (Object Files)"]
    C --> D["Linking (ELF Files)"]
    D --> E["Output Generation (DOL/REL)"]
    E --> F["Verification (SHA1 Check)"]
    
    subgraph "Tools"
        T1["DTK (decomp-toolkit)"]
        T2["MetroWerks Compilers"]
        T3["Binutils"]
        T4["SJISWrap"]
    end
    
    T1 --> B
    T1 --> E
    T1 --> F
    T2 --> C
    T3 --> C
    T4 --> C
```

Sources: [tools/project.py:389-396](), [configure.py:305-312]()

## Initialization and Configuration

The build process begins with the `configure.py` script, which defines project-specific configuration and calls the `generate_build` function from `tools/project.py`. This step:

1. Parses command-line arguments
2. Sets up the project configuration (version, paths, tools, compiler flags)
3. Defines libraries and objects
4. Triggers build file generation

The configuration includes important settings:
- Compiler and linker versions
- Build flags
- Object matching status
- Tool paths and versions

Sources: [configure.py:123-167](), [configure.py:305-307]()

## Build File Generation

The `generate_build` function performs several key tasks:

1. Validates the project configuration
2. Creates a dictionary of resolved objects
3. Loads or regenerates the build configuration (`config.json`)
4. Generates three key files:
   - `build.ninja`: Build rules and dependencies
   - `objdiff.json`: Configuration for the objdiff tool
   - `compile_commands.json`: Configuration for clangd language server (if enabled)

```mermaid
flowchart TD
    A["ProjectConfig"] --> B["validate()"]
    A --> C["objects()"]
    C --> D["Object resolution"]
    A --> E["load_build_config()"]
    
    B --> F["generate_build_ninja()"]
    D --> F
    E --> F
    
    B --> G["generate_objdiff_config()"]
    D --> G
    E --> G
    
    B --> H["generate_compile_commands()"]
    D --> H
    E --> H
    
    subgraph "Output Files"
        F --> I["build.ninja"]
        G --> J["objdiff.json"]
        H --> K["compile_commands.json"]
    end
```

Sources: [tools/project.py:389-396](), [tools/project.py:135-247]()

### Configuration Objects

The `Object` class represents source files in the project. Each object has:
- Completion status (`completed`) indicating match status
- Source and assembly paths
- Compiler flags
- Output paths for compiled object files

When objects are resolved, they inherit options from their library definition and apply project-wide defaults for any unspecified options.

Sources: [tools/project.py:48-126](), [tools/project.py:232-247]()

## Build Rules Generation

The `generate_build_ninja` function creates all the build rules needed for the project. This includes:

1. Downloading or locating required tools
2. Defining build rules for C/C++ compilation, assembly, linking, and other operations
3. Creating build steps for each source file
4. Setting up the linking process for DOL and REL files
5. Configuring verification steps

The key build rules include:

| Rule Name | Purpose | Command Tool |
|-----------|---------|--------------|
| `mwcc` | Compile C/C++ files | MetroWerks C/C++ Compiler |
| `mwcc_sjis` | Compile with SJIS encoding | SJISWrap + MWCC |
| `as` | Assemble .s files | GNU Assembler |
| `link` | Link object files into ELF | MetroWerks Linker |
| `elf2dol` | Convert ELF to DOL | DTK |
| `makerel` | Generate REL files | DTK |
| `check` | Verify SHA1 checksums | DTK |
| `progress` | Calculate progress | Python script |

Sources: [tools/project.py:399-1325](), [tools/project.py:629-684]()

## Compilation Process

The compilation process converts source files to object files. The system handles:

1. C and C++ files using the MetroWerks compiler
2. Assembly files using the GNU assembler
3. Source encoding conversion (UTF-8 to Shift JIS) where needed

Different build rules are used based on the file type and configuration:

```mermaid
flowchart TD
    A["Source File"] --> B{"File Type?"}
    B -->|"C/C++" & ShiftJIS| C["mwcc_sjis rule"]
    B -->|"C/C++" & !ShiftJIS| D["mwcc rule"]
    B -->|"Assembly (.s)"| E["as rule"]
    
    C --> F["Object File (.o)"]
    D --> F
    E --> F
    
    subgraph "Build Dependencies"
        G["SJISWrap"]
        H["MWCC"]
        I["GNU as"]
        J["DTK"]
    end
    
    G --> C
    H --> C
    H --> D
    I --> E
    J --> E
```

For each object, the system:
1. Determines the appropriate compiler flags
2. Creates build rules for the object file
3. Sets up dependency tracking
4. Optionally generates context files for decomp.me
5. Adds host build rules if needed

Sources: [tools/project.py:969-1007](), [tools/project.py:629-684]()

## Linking Process

After compilation, object files are linked together to form executable files. The linking process varies between the main DOL and REL modules:

### DOL Linking

1. Objects are gathered in the proper order
2. An ELF file is created using the MetroWerks linker
3. The ELF is converted to DOL format using DTK

### REL Linking

1. Objects for each module are gathered in order
2. A preliminary relocatable file (preplf) is created
3. A final relocatable file (plf) is created with relocation info
4. DTK generates REL files from the plf files

```mermaid
flowchart TD
    subgraph "DOL Flow"
        A1["Object Files"] --> B1["mwld (ELF)"]
        B1 --> C1["dtk elf2dol (DOL)"]
    end
    
    subgraph "REL Flow"
        A2["Object Files"] --> B2["mwld (preplf)"]
        B2 --> C2["mwld (plf)"]
        C2 --> D2["dtk rel make (REL)"]
    end
    
    E["LinkStep class"] --> A1
    E --> A2
```

The `LinkStep` class manages the linking process for each module, handling the collection of input objects and generation of the appropriate linker commands.

Sources: [tools/project.py:762-843](), [tools/project.py:1049-1133]()

## Custom Build Steps

The build system supports custom build steps at various points in the process:

1. **Pre-compile**: Before any compilation happens
2. **Post-compile**: After compilation, before linking
3. **Post-link**: After linking, before output generation
4. **Post-build**: After all build steps are complete

These stages allow for custom processing of assets, code generation, or verification steps without modifying the core build system.

```mermaid
flowchart LR
    A["pre-compile"] --> B["Compilation"]
    B --> C["post-compile"]
    C --> D["Linking"]
    D --> E["post-link"]
    E --> F["Output Generation"]
    F --> G["post-build"]
    
    H["Custom Build Steps"] --> A
    H --> C
    H --> E
    H --> G
```

Sources: [tools/project.py:701-731](), [tools/project.py:1047-1058](), [tools/project.py:1135-1136]()

## Verification

Once the DOL and REL files are generated, the build system verifies that they match the original game's binaries. This is done by:

1. Checking SHA1 hashes against the expected values in `build.sha1`
2. Generating a `report.json` file with match status information
3. Displaying progress information to the console

The verification step ensures that the decompiled code produces binaries identical to the original game, which is essential for accurate decompilation projects.

Sources: [tools/project.py:1162-1177](), [tools/project.py:1179-1214]()

## Progress Tracking

The build system includes comprehensive progress tracking to help teams monitor decompilation status:

1. A `report.json` file is generated with detailed information about each object
2. Progress calculations show percentages of matching code and data
3. Optional categorization of progress (game code, SDK code, etc.)
4. Regression testing against baseline reports

```mermaid
flowchart TD
    A["Object Files"] --> B["objdiff report generate"]
    B --> C["report.json"]
    C --> D["calculate_progress()"]
    D --> E["Progress Output"]
    
    C --> F["objdiff report changes"]
    F --> G["report_changes.json"]
    G --> H["changes_fmt.py"]
    H --> I["Formatted Changes"]
```

The progress reporting system helps teams track their decompilation progress and identify any regressions caused by changes to the codebase.

Sources: [tools/project.py:1179-1213](), [tools/project.py:1223-1288](), [configure.py:308-310]()

## Key Command Sequence

The typical build process follows these steps:

1. **Configure**: `python configure.py [options]`
   - Sets up the build configuration
   - Generates build.ninja

2. **Build**: `ninja`
   - Executes the build rules defined in build.ninja
   - Downloads tools if needed
   - Compiles source files
   - Links objects
   - Generates output files
   - Verifies against original

3. **Progress Check**: `python configure.py progress`
   - Displays current decompilation progress

For development iterations, only steps 2 and 3 are typically needed, as Ninja will automatically detect changes and rebuild only what's necessary.

Sources: [configure.py:8-12](), [README.example.md:73-98]()

## Additional Utilities

The build system includes several additional utilities for developers:

1. **Differential Analysis**: The `diff` target compares the generated DOL with the original to identify mismatching symbols
2. **Symbol Application**: The `apply` target applies symbols from the linked ELF to the project configuration
3. **Change Reports**: The `changes` target shows differences between current and baseline progress reports

These utilities help developers identify and resolve issues in the decompilation process.

Sources: [tools/project.py:1292-1331]()

---

# Page: Ninja Build System

# Ninja Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [tools/ninja_syntax.py](tools/ninja_syntax.py)
- [tools/project.py](tools/project.py)

</details>



This page explains how the Ninja build system is integrated into the DTK template and how it manages the build process for game decompilation projects. For information about the overall build process, see [Build Process](#2.3). For details on project generation, see [Project Generation](#2.1).

## What is Ninja

Ninja is a small, fast build system designed to have its files generated by a higher-level build system. In the context of the DTK template, Ninja serves as the execution engine for the build process, while the build configuration is generated by Python scripts.

Key characteristics of Ninja that make it suitable for this project:

- High performance and minimal overhead
- Simple, straightforward syntax focused on dependencies
- Designed to be generated rather than written by hand
- Efficient handling of incremental builds

The DTK template uses Ninja to compile source files, link executables, and verify build outputs against original game binaries.

Sources: [tools/project.py:1-11]()

## Build File Generation

The `build.ninja` file, which defines all build rules and dependencies, is generated by the DTK template's configuration system rather than being written manually.

```mermaid
flowchart TD
    subgraph "Build File Generation"
        configure["configure.py"] --> |creates| project["ProjectConfig object"]
        project --> |passed to| generate["generate_build()"]
        generate --> |calls| ninja_gen["generate_build_ninja()"]
        ninja_gen --> |uses| ninja_syntax["tools/ninja_syntax.py"]
        ninja_syntax --> |writes| build["build.ninja"]
    end
    
    build --> |executed by| ninja["ninja command"]
    ninja --> |produces| outputs["Compiled objects and executables"]
```

The generation process works as follows:

1. `configure.py` creates a `ProjectConfig` object with build settings
2. The configuration is passed to `generate_build()` in [tools/project.py]()
3. This function calls `generate_build_ninja()`, which:
   - Creates a `ninja_syntax.Writer` object
   - Defines variables, rules, and build statements
   - Writes the final `build.ninja` file

The generated `build.ninja` file contains:
- Compiler and linker settings
- Tool paths and download rules
- Build rules for different file types (C/C++, assembly)
- File dependencies for incremental builds
- Phony targets for convenience (e.g., "all", "progress")

Sources: [tools/project.py:388-397](), [tools/project.py:399-1396]()

## Ninja Syntax Generation

The `tools/ninja_syntax.py` module provides a Python API for generating Ninja build files with proper syntax. This abstracts away the details of the Ninja file format and provides a more convenient interface for the build generator.

Key classes and functions:

| Component | Purpose |
|-----------|---------|
| `Writer` class | Main class for writing Ninja build files |
| `rule()` method | Defines a build rule with a command and properties |
| `build()` method | Defines a build statement with inputs and outputs |
| `variable()` method | Defines a variable for use in the build file |
| `serialize_path()` | Handles path conversion for different platforms |

The generation code in `tools/project.py` makes extensive use of these functions to create the build rules needed for game decompilation.

```mermaid
classDiagram
    class Writer {
        +__init__(output, width)
        +rule(name, command, description, etc)
        +build(outputs, rule, inputs, etc)
        +variable(key, value, indent)
        +comment(text)
        +newline()
        +_line(text, indent)
    }
    
    class Functions {
        +serialize_path(input)
        +serialize_paths(input)
        +escape(string)
        +expand(string, vars)
    }
    
    Writer --> Functions: uses
```

Sources: [tools/ninja_syntax.py:15-20](), [tools/ninja_syntax.py:38-206]()

## Build Rules and Targets

The generated `build.ninja` file defines several important build rules used during the decompilation process:

| Rule Name | Purpose | Command Source |
|-----------|---------|----------------|
| `mwcc` | Compiles C/C++ source files with the MetroWerks compiler | [tools/project.py:654-661]() |
| `mwcc_sjis` | Same as mwcc but with Shift-JIS text encoding support | [tools/project.py:664-671]() |
| `as` | Assembles assembly files using GNU assembler | [tools/project.py:674-681]() |
| `link` | Links object files into ELF files | [tools/project.py:637-644]() |
| `elf2dol` | Converts ELF files to DOL format (GameCube/Wii executable) | [tools/project.py:647-651]() |
| `makerel` | Creates REL files (relocatable modules) | [tools/project.py:1078-1084]() |
| `check` | Verifies build output against SHA1 checksums | [tools/project.py:1165-1169]() |
| `progress` | Calculates and displays project progress | [tools/project.py:1183-1188]() |

The build system also defines several convenient phony targets:

```mermaid
flowchart LR
    ninja["ninja command"] --> |default target| progress["progress"]
    ninja --> all_source["all_source (all source files)"]
    ninja --> tools["tools (download all tools)"]
    ninja --> changes["changes (show modifications)"]
    ninja --> baseline["baseline (create baseline report)"]
    ninja --> diff["diff (check for mismatching symbols)"]
    
    progress --> ok["ok (verification against SHA1)"]
    ok --> post-build["post-build steps"]
    post-build --> link["DOL/REL generation"]
    link --> post-link["post-link steps"]
    post-link --> obj["compiled objects"]
    obj --> post-compile["post-compile steps"]
    post-compile --> pre-compile["pre-compile steps"]
```

Sources: [tools/project.py:637-681](), [tools/project.py:1047-1332]()

## Custom Build Steps Integration

The Ninja build system in DTK template supports extending the build process with custom build rules and steps. This allows project-specific logic to be integrated at various points in the build:

| Step Type | Execution Point | Configuration |
|-----------|----------------|---------------|
| `pre-compile` | Before compilation | `custom_build_steps` in ProjectConfig |
| `post-compile` | After compilation, before linking | `custom_build_steps` in ProjectConfig |
| `post-link` | After linking, before DOL/REL generation | `custom_build_steps` in ProjectConfig |
| `post-build` | After DOL/REL generation | `custom_build_steps` in ProjectConfig |

Custom build rules can be defined in the `custom_build_rules` property of the ProjectConfig object, allowing projects to define specialized processing steps.

Sources: [tools/project.py:684-699](), [tools/project.py:701-731]()

## Running and Using Ninja

The Ninja build system is used by running the `ninja` command in the project directory after configuration. The build process works as follows:

```mermaid
flowchart TD
    subgraph "Ninja Build Process"
        configure["Run: python configure.py"] --> build["Run: ninja"]
        build --> incremental["Run: ninja (for incremental builds)"]
        build --> target["Run: ninja target_name (for specific targets)"]
    end
    
    subgraph "Common Targets"
        all["all: Build all source files"]
        progress["progress: Build and show progress"]
        diff["diff: Check for mismatches"]
        changes["changes: Show changes from baseline"]
        tools["tools: Download required tools"]
    end
    
    build --> all
    build --> progress
    target --> diff
    target --> changes
    target --> tools
```

When running Ninja, it:

1. Reads the `build.ninja` file to determine dependencies
2. Checks file timestamps to determine what needs rebuilding
3. Executes only the necessary commands to update out-of-date files
4. Displays progress information during the build

For game decompilation projects, the default target is typically `progress`, which builds everything and displays the project decompilation progress.

Sources: [tools/project.py:1377-1390]()

## Integration with Project Configuration

The Ninja build system integrates closely with the project configuration system defined in `configure.py`. The relationship is as follows:

```mermaid
flowchart TD
    subgraph "Configuration System"
        config_yml["config/GAMEID/config.yml"] --> configure["configure.py"]
        symbols["symbols.txt"] --> configure
        splits["splits.txt"] --> configure
        configure --> proj_config["ProjectConfig object"]
    end
    
    subgraph "Build System"
        proj_config --> gen_build["generate_build()"]
        gen_build --> gen_ninja["generate_build_ninja()"]
        gen_build --> gen_objdiff["generate_objdiff_config()"]
        gen_build --> gen_compile["generate_compile_commands()"]
        gen_ninja --> build_ninja["build.ninja"]
    end
    
    subgraph "Ninja Execution"
        build_ninja --> ninja["ninja command"]
        ninja --> objects["Compiled Objects"]
        ninja --> dol["DOL/REL Files"]
        ninja --> verify["SHA1 Verification"]
        ninja --> report["Progress Report"]
    end
```

The important aspects of this integration:

1. The `ProjectConfig` object contains all settings needed for build generation
2. Build rule definitions are based on project settings
3. Tool paths (compilers, linkers, etc.) are configured through ProjectConfig
4. Custom build steps can be added through ProjectConfig

This design allows for flexibility in configuring the build process for different games and platforms while maintaining a consistent build system structure.

Sources: [tools/project.py:135-209]()

## Recompilation and Dependency Tracking

Ninja excels at incremental builds through efficient dependency tracking. The DTK template enhances this with:

1. MMD dependency generation for C/C++ files
2. Depfile support for assembly files
3. Automatic reconfiguration when configuration files change

The dependency information allows Ninja to determine which files need to be recompiled when source files or headers change, making the build process more efficient during development.

```mermaid
flowchart LR
    subgraph "Dependency Tracking"
        source["Source Files"] --> |changes| ninja["ninja build"]
        header["Header Files"] --> |changes| ninja
        config["Configuration Files"] --> |changes| reconfigure["Automatic Reconfiguration"]
        reconfigure --> ninja
    end
    
    ninja --> |rebuilds only| affected["Affected Objects"]
    affected --> linked["Linked Executables"]
```

The build system also adds an explicit reconfiguration rule that rebuilds `build.ninja` when configuration files or the build generator itself changes:

Sources: [tools/project.py:1358-1375]()

## Debugging and Development Support

The Ninja build system in DTK template provides several features to support debugging and development:

1. Generation of `compile_commands.json` for code editor integration
2. Special targets for checking build mismatches
3. Reporting tools for tracking decompilation progress

These features make it easier to work with the codebase during the decompilation process, providing better editor support and troubleshooting capabilities.

Sources: [tools/project.py:1613-1895]()

---

# Page: Configuration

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

# Page: Game Configuration

# Game Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/GAMEID/config.example.yml](config/GAMEID/config.example.yml)
- [config/GAMEID/config.yml](config/GAMEID/config.yml)

</details>



This document provides a detailed explanation of the `config.yml` file, which is the central configuration file for setting up a game decompilation project using the DTK template. The configuration defines how the original game files are analyzed, how source code is structured, and how the build process operates. For information about symbols and splits configuration, see [Symbols and Splits](#3.2).

## Overview

The game configuration file (`config.yml`) defines the properties of the game being decompiled, including paths to original executables, analysis settings, and build options. It serves as the foundation for the entire decompilation process.

```mermaid
graph TD
    subgraph "Game Configuration"
        config["config.yml"] --> |references| symbols["symbols.txt"]
        config --> |references| splits["splits.txt"]
        config --> |references| ldscript["ldscript template (optional)"]
    end

    subgraph "Build Process"
        config --> configure["configure.py"]
        configure --> |generates config object| project["tools/project.py"]
        project --> |generates| build["build.ninja"]
    end

    subgraph "Game Files"
        dol["main.dol"]
        rel["module.rel files"]
        config --> |references| dol
        config --> |references| rel
    end
```

Sources: [config/GAMEID/config.example.yml:1-94](). [config/GAMEID/config.yml:1-9]()

## File Location and Structure

The game configuration file should be placed at `config/GAMEID/config.yml`, where `GAMEID` is the ID of the game being decompiled (e.g., GM4E01 for Mario Kart: Double Dash). The file uses YAML syntax and contains several sections:

1. **Main Module Configuration** - Settings for the main executable (DOL)
2. **Module Configuration** - Settings for additional modules (REL files)
3. **Asset Extraction** - Configuration for extracting game assets
4. **Relocation Settings** - Configuration for handling relocations

Here's a minimal example of a configuration file:

```mermaid
graph TD
    subgraph "config.yml Structure"
        root["config.yml"] --> main_config["Main Module Configuration"]
        root --> modules["Modules List (optional)"]
        root --> extract["Asset Extraction (optional)"]
        root --> relocations["Relocation Settings (optional)"]
        
        main_config --> object["object: Path to main.dol"]
        main_config --> hash["hash: SHA-1 verification"]
        main_config --> symbols["symbols: Path to symbols.txt"]
        main_config --> splits["splits: Path to splits.txt"]
        
        modules --> mod1["Module 1"]
        modules --> mod2["Module 2..."]
        
        mod1 --> mod_object["object: Path to .rel file"]
        mod1 --> mod_hash["hash: SHA-1 verification"]
        mod1 --> mod_symbols["symbols: Path to module symbols"]
        mod1 --> mod_splits["splits: Path to module splits"]
    end
```

Sources: [config/GAMEID/config.yml:1-15](). [config/GAMEID/config.example.yml:1-5]()

## Main Module Configuration

The main module configuration defines the settings for the main executable (DOL file) of the game.

### Required Fields

| Field | Description | Example |
|-------|-------------|---------|
| `object` | Path to the main.dol file | `sys/main.dol` |
| `symbols` | Path to the symbols.txt file | `config/GAMEID/symbols.txt` |
| `splits` | Path to the splits.txt file | `config/GAMEID/splits.txt` |

### Optional Fields

| Field | Description | Default |
|-------|-------------|---------|
| `name` | Main module name | `main` |
| `hash` | SHA-1 hash of the main.dol for verification | None |
| `object_base` | Base directory for object paths | None |
| `extract_objects` | Extract objects from disc image | `true` if `object_base` is set |
| `map` | Path to DOL's .map file (for initial analysis) | None |
| `common_start` | Start address of common BSS symbols | None |
| `mw_comment_version` | Version for .comment sections | None (no .comment sections) |
| `quick_analysis` | Skip function boundary analysis | `false` |
| `detect_objects` | Detect sizes and data types of objects | `true` |
| `detect_strings` | Detect strings and string tables | `true` |
| `write_asm` | Write disassembly to split output directory | `true` |
| `symbols_known` | Skip analysis if symbols are fully known | `false` |
| `fill_gaps` | Create gap symbols for alignment | `true` |
| `export_all` | Export all symbols (force active) | `true` |
| `ldscript_template` | Custom template for ldscript.lcf | None (use default) |

Sources: [config/GAMEID/config.example.yml:7-97](). [config/GAMEID/config.yml:2-9]()

## Virtual File System Paths

The DTK template supports a Virtual File System (VFS) that allows you to reference files inside containers such as disc images, .arc files, etc. This is particularly useful for accessing files directly from game disc images without extracting them.

```mermaid
graph LR
    subgraph "VFS Path Resolution"
        path["Object Path"] --> object_base["object_base (if set)"]
        object_base --> |"disc image found?"| disc["Use VFS: disc_image:path"]
        object_base --> |"no disc image"| fs["Use Filesystem Path"]
    end
```

Files compressed with Yaz0 (SZS), Yay0 (SZP) are automatically decompressed. Files compressed with NLZSS can use a `:nlzss` suffix for decompression.

Sources: [config/GAMEID/config.example.yml:1-5](). [config/GAMEID/config.example.yml:13-23]()

## Module Configuration

GameCube/Wii games may contain additional modules (REL files) besides the main executable. These can be configured in the `modules` section of the configuration file.

Example of module configuration:

```yaml
modules:
- object: files/module.rel
  hash: 0123456789abcdef0123456789abcdef01234567
  symbols: config/GAMEID/module/symbols.txt
  splits: config/GAMEID/module/splits.txt
```

Each module entry supports the following fields:

| Field | Description | Default |
|-------|-------------|---------|
| `object` | Path to the module file | Required |
| `hash` | SHA-1 hash of the module for verification | None |
| `name` | Name of the module | Defaults to module filename |
| `symbols` | Path to module's symbols.txt file | Required |
| `splits` | Path to module's splits.txt file | Required |
| `map` | Path to module's .map file (for initial analysis) | None |
| `force_active` | Mark symbols as "force active" / "exported" | `[]` |
| `ldscript_template` | Custom template for module's ldscript | None (use default) |
| `links` | Specify which other modules are included in analysis | All modules by default |

Sources: [config/GAMEID/config.example.yml:99-136](). [config/GAMEID/config.yml:11-15]()

## Asset Extraction Configuration

The `extract` section allows you to configure the extraction of assets from the game files into usable formats for the decompilation project.

```mermaid
flowchart TD
    subgraph "Asset Extraction Process"
        config["extract section in config.yml"] --> |"specifies"| symbol["Symbol to Extract"]
        symbol --> |"extracts to"| bin["Binary Output"]
        symbol --> |"converts to"| header["C Array Header"]
    end
```

Example configuration:

```yaml
extract:
- symbol: SomeSymbol
  binary: Lib/SomeSymbol.bin
  header: Lib/SomeSymbol.inc
```

The extracted binary file will be placed in `build/GAMEID/bin/Lib/SomeSymbol.bin`, and the C array representation will be placed in `build/GAMEID/include/Lib/SomeSymbol.inc`. The C header can be included in source files with `#include "Lib/SomeSymbol.inc"`.

Sources: [config/GAMEID/config.example.yml:138-154]()

## Relocation Configuration

Relocations are references within the executable that need to be adjusted when the code is loaded at a different address than it was compiled for. The configuration file allows you to block relocations from or to specific addresses, or add custom relocations.

### Blocking Relocations

```yaml
block_relocations:
- target: .data:0x80130140  # Block relocations pointing to this address
- source: .text:0x80047160  # Block relocations from this address
  end: .text:0x800471A8     # End address to make it a range
```

### Adding Custom Relocations

```yaml
add_relocations:
- source: .text:0x800473F4  # Source address of the relocation
  type: sda21              # Relocation type
  target: mesWInsert       # Target symbol
  addend: -1               # Optional addend
```

Sources: [config/GAMEID/config.example.yml:156-177]()

## Integration with Build System

The game configuration file is used by the `configure.py` script to set up the build environment. The configuration is parsed and used to create a `ProjectConfig` object, which is then used by `tools/project.py` to generate the build files.

```mermaid
graph TD
    subgraph "Configuration Flow"
        config["config.yml"] --> configure["configure.py"]
        configure --> |"creates"| project_config["ProjectConfig Object"]
        project_config --> project["tools/project.py"]
        project --> build_ninja["build.ninja"]
        project --> objdiff["objdiff.json"]
        project --> compile_commands["compile_commands.json"]
    end

    subgraph "Analysis Process"
        config --> |"specifies"| original["Original Game Files"]
        original --> |"analyzed using"| toolkit["decomp-toolkit"]
        toolkit --> |"generates"| symbols["symbols.txt"]
        toolkit --> |"generates"| splits["splits.txt"]
    end
```

Sources: [config/GAMEID/config.example.yml:1-177](). [config/GAMEID/config.yml:1-15]()

## Best Practices

1. **Always include hash verification** - This ensures you're working with the correct version of the game files.
2. **Start with minimal configuration** - Begin with just the required fields and add more as needed.
3. **Use comments liberally** - The example configuration file contains detailed comments explaining each option.
4. **Keep the map file separate** - Use the `map` field only for initial analysis, then remove it to avoid conflicts.
5. **Organize module configurations consistently** - Keep related files in dedicated directories (e.g., `config/GAMEID/module/`).

Sources: [config/GAMEID/config.example.yml:35-38](). [config/GAMEID/config.yml:1-2]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Hash verification fails | Double-check that you have the correct version of the game files |
| Symbols not being detected correctly | Adjust the `detect_objects` and `detect_strings` settings |
| Build process is slow | Set `quick_analysis: true` after initial analysis is complete |
| Linking errors with multiple modules | Check the `links` array to ensure proper module dependencies |
| Function boundaries incorrect | Avoid using `symbols_known: true` unless you have a complete map file |

Sources: [config/GAMEID/config.example.yml:60-81]()

---

# Page: Symbols and Splits

# Symbols and Splits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/splits.md](docs/splits.md)
- [docs/symbols.md](docs/symbols.md)

</details>



This page documents the `symbols.txt` and `splits.txt` files which are critical configuration files in DTK-based decompilation projects. These files define the mapping between the original binary's memory layout and the source code files that will be created during the decompilation process.

For information about the overall configuration system, see [Configuration Overview](#3).

## Overview

```mermaid
graph TD
    subgraph "Memory Mapping System"
        binaries["Original Game Binaries"] --> analysis["Binary Analysis"]
        analysis --> symbols["symbols.txt"]
        analysis --> splits["splits.txt"]
        
        symbols --> configure["configure.py"]
        splits --> configure
        
        configure --> build["Build System"]
        
        symbols --> |"Maps names to addresses"| symMap["Symbol Mapping"]
        splits --> |"Maps code regions to files"| fileMap["File Mapping"]
    end
    
    style binaries fill:#eee,stroke:#333,stroke-width:1px
    style configure fill:#eee,stroke:#333,stroke-width:1px
    style build fill:#eee,stroke:#333,stroke-width:1px
```

Sources: [docs/symbols.md:1-39](), [docs/splits.md:1-56]()

Both files work together to reconstruct the original code organization:

- **symbols.txt**: Maps symbol names (functions, variables) to specific memory addresses
- **splits.txt**: Defines how memory regions map to source files

## Symbols File (symbols.txt)

The `symbols.txt` file contains all symbols for a module, with one symbol per line. Each line maps a symbol name to a memory address with optional attributes.

### Format and Syntax

```
symbol_name = section:address; // [attributes]
```

Example:
```
__dt__13mDoExt_bckAnmFv = .text:0x800DD2EC; // type:function size:0x5C scope:global align:4
```

### Symbol Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `type:` | Symbol type (function, object, label) | `type:function` |
| `size:` | Size of the symbol in bytes | `size:0x5C` |
| `scope:` | Symbol visibility (global, local, weak) | `scope:global` |
| `align:` | Alignment requirement | `align:4` |
| `data:` | Data type for disassembly | `data:float` |
| `hidden` | Mark as "hidden" in generated object | `hidden` |
| `force_active` | Prevents symbol from being deadstripped | `force_active` |
| `noreloc` | Prevents contents from being interpreted as addresses | `noreloc` |
| `noexport` | Excludes symbol from export when export_all is enabled | `noexport` |
| `stripped` | Indicates a symbol stripped by the linker | `stripped` |

Sources: [docs/symbols.md:11-39]()

### Symbol Types and Sections

```mermaid
graph LR
    subgraph "Symbol Types"
        function["Function Symbol"] --> code[".text section"]
        object["Object Symbol"] --> data[".data/.rodata sections"]
        label["Label Symbol"] --> any["Any section"]
    end
    
    subgraph "Memory Sections"
        text[".text - Executable Code"]
        data1[".data - Initialized Data"]
        rodata[".rodata - Read-only Data"]
        bss[".bss - Uninitialized Data"]
        ctors[".ctors - Constructors"]
    end
```

Sources: [docs/symbols.md:20-40]()

## Splits File (splits.txt)

The `splits.txt` file contains file splits for a module, defining how memory regions map to source files.

### Format and Syntax

```
path/to/file.cpp: [file attributes]
    section     [section attributes]
    ...
```

Example:
```
path/to/file.cpp:
    .text       start:0x80047E5C end:0x8004875C
    .ctors      start:0x803A54C4 end:0x803A54C8
    .data       start:0x803B1B40 end:0x803B1B60
    .bss        start:0x803DF828 end:0x803DFA8C
    .bss        start:0x8040D4AC end:0x8040D4D8 common
```

### File and Section Attributes

#### File Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `comment:` | Overrides the `mw_comment_version` setting | `comment:0` |
| `order:` | Influences the link order of objects | `order:1` |

#### Section Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `start:` | Start address of section | `start:0x80047E5C` |
| `end:` | End address of section | `end:0x8004875C` |
| `align:` | Alignment of section | `align:4` |
| `rename:` | Alternative section name | `rename:.ctors$10` |
| `common` | Marks .bss section as common | `common` |
| `skip` | Skips data when writing object file | `skip` |

Sources: [docs/splits.md:16-56]()

## Relationship Between Symbols and Splits

```mermaid
graph TD
    subgraph "Decompilation Process"
        binary["Original Binary"] --> analysis["Binary Analysis"]
        
        analysis --> symExtract["Extract Symbols"]
        analysis --> addrAnalysis["Analyze Address Ranges"]
        
        symExtract --> symbols["symbols.txt"]
        addrAnalysis --> splits["splits.txt"]
        
        symbols --> configure["configure.py"]
        splits --> configure
        
        configure --> buildFiles["Generate Build Files"]
        buildFiles --> compile["Compile Source Files"]
        compile --> link["Link Objects"]
        link --> verify["Verify Against Original"]
    end
    
    classDef file fill:#eee,stroke:#333,stroke-width:1px;
    class symbols,splits file;
```

Sources: [docs/symbols.md:1-39](), [docs/splits.md:1-56]()

## Address Formats and Memory Layout

The addresses in both `symbols.txt` and `splits.txt` depend on the target binary format:

- **DOL files**: Use absolute addresses (e.g., `0x80001234`)
- **REL files**: Use section-relative addresses (e.g., `0x1234`)

```mermaid
graph TD
    subgraph "Memory Address Mapping"
        symAddr["Symbol Address"] --> |"For DOL"| absAddr["Absolute Address (0x80001234)"]
        symAddr --> |"For REL"| relAddr["Section-Relative Address (0x1234)"]
        
        secAddr["Section Address"] --> |"For DOL"| absSecAddr["Absolute Address Range"]
        secAddr --> |"For REL"| relSecAddr["Section-Relative Address Range"]
    end
```

Sources: [docs/symbols.md:23](), [docs/splits.md:50-51]()

## Creating and Maintaining Symbols and Splits

When starting a decompilation project, these files are typically generated through:

1. **Initial binary analysis**: Using tools to extract symbol information and identify function boundaries
2. **Manual refinement**: Adding more specific attributes and organizing code into logical files
3. **Iterative improvement**: As decompilation progresses, these files are updated to reflect improved understanding

As decompilation progresses, the `symbols.txt` file will grow to include:
- All functions and their return types
- Global and local variables
- Constants and data structures

Similarly, `splits.txt` evolves to better represent the logical organization of the source code.

## Practical Considerations

### Common BSS Handling

The `common` attribute in `splits.txt` for `.bss` sections is used to handle Common BSS, which requires special attention due to linker behavior. This is related to the so-called "Common BSS inflation bug" which can affect the matching process.

### Link Order Control

The `order:` attribute in `splits.txt` can be used to influence the link order when needed, though generally the toolkit will determine the appropriate order automatically:

```
file1.cpp: order:0
  ...
file2.cpp: order:1
  ...
file3.cpp: order:2
  ...
```

This ensures that `file2.cpp` is always anchored between files 1 and 3 when resolving the final link order.

Sources: [docs/splits.md:34-46]()

### Comment Section Control

The `comment:` attribute in `splits.txt` can override the default comment section generation, which is useful for files that weren't compiled with `mwcc`:

```
TRK_MINNOW_DOLPHIN/ppc/Export/targsupp.s: comment:0
```

Sources: [docs/splits.md:29-32]()

## Integration with Build System

The `symbols.txt` and `splits.txt` files are processed by `configure.py` which generates the build configuration. This is then used by the Ninja build system to compile and link the decompiled source files.

```mermaid
graph LR
    subgraph "Configuration Files"
        symbols["symbols.txt"]
        splits["splits.txt"]
        config["config.yml"]
    end
    
    subgraph "Build Process"
        config --> configure["configure.py"]
        symbols --> configure
        splits --> configure
        
        configure --> project["tools/project.py"]
        project --> buildNinja["build.ninja"]
        
        buildNinja --> ninja["Ninja Build System"]
        ninja --> objects["Compiled Objects"]
        objects --> executable["Final Executable"]
    end
    
    classDef file fill:#eee,stroke:#333,stroke-width:1px;
    class symbols,splits,config,buildNinja file;
```

Sources: [docs/symbols.md:1-39](), [docs/splits.md:1-56]()

## Summary

The `symbols.txt` and `splits.txt` files are foundational components of the decompilation process in DTK-based projects:

- `symbols.txt` maps symbol names to memory addresses with attributes
- `splits.txt` defines how memory regions map to source files
- Together they provide the bridge between the original binary and the reconstructed source code
- They are consumed by the build system to generate the final executable that matches the original

Understanding and properly maintaining these files is essential for a successful decompilation project.

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [tools/changes_fmt.py](tools/changes_fmt.py)
- [tools/decompctx.py](tools/decompctx.py)
- [tools/download_tool.py](tools/download_tool.py)
- [tools/transform_dep.py](tools/transform_dep.py)

</details>



This page provides an overview of the supporting tools and utilities included in the DTK Template repository. These tools assist in various aspects of the decompilation process, such as downloading necessary dependencies, generating context files for decompilation, formatting objdiff reports, and transforming dependency files.

For information about the core build system, see [Build System](#2), and for details about the configuration system, see [Configuration](#3).

## Overview of Tools

The DTK Template includes several utility scripts that help with various aspects of the decompilation workflow:

```mermaid
graph TD
    subgraph "Tools & Utilities"
        download["download_tool.py"]
        decompctx["decompctx.py"]
        changes_fmt["changes_fmt.py"]
        transform_dep["transform_dep.py"]
    end
    
    subgraph "Build System"
        configure["configure.py"]
        project["project.py"]
        ninja["Ninja Build System"]
    end
    
    subgraph "External Resources"
        github["GitHub Releases"]
        decomp_me["decomp.me Platform"]
        objdiff["objdiff Tool"]
    end
    
    download -->|"Downloads"| github
    github -->|"Provides"| tools["Build Tools"]
    tools -->|"Used by"| configure
    
    decompctx -->|"Creates Context for"| decomp_me
    
    changes_fmt -->|"Formats Reports from"| objdiff
    
    transform_dep -->|"Converts"| dep_files["Dependency Files"]
    
    configure -->|"Uses"| tools
```

Sources: [tools/download_tool.py:1-139](), [tools/decompctx.py:1-134](), [tools/changes_fmt.py:1-154](), [tools/transform_dep.py:1-84]()

## Tool Download Utility

The `download_tool.py` script is responsible for downloading various tools required for the build process from GitHub releases. It handles platform detection to download the appropriate binaries for the user's operating system.

### Supported Tools

The script can download the following tools:

```mermaid
graph TD
    download_tool["download_tool.py"]
    
    subgraph "Downloadable Tools"
        binutils["gc-wii-binutils"]
        compilers["Compilers"]
        dtk["decomp-toolkit (DTK)"]
        objdiff["objdiff-cli"]
        sjiswrap["sjiswrap"]
        wibo["wibo (Windows binary on Linux)"]
    end
    
    download_tool -->|"Downloads"| binutils
    download_tool -->|"Downloads"| compilers
    download_tool -->|"Downloads"| dtk
    download_tool -->|"Downloads"| objdiff
    download_tool -->|"Downloads"| sjiswrap
    download_tool -->|"Downloads"| wibo
```

Sources: [tools/download_tool.py:85-92]()

### Usage

The tool is invoked with the following syntax:

```
python3 tools/download_tool.py <tool_name> <output_path> --tag <version_tag>
```

For example:
```
python3 tools/download_tool.py wibo build/tools/wibo --tag 1.0.0
```

Sources: [tools/download_tool.py:6-8]()

### Implementation Details

The script:

1. Takes a tool name, output path, and GitHub tag as parameters
2. Constructs the URL for the appropriate platform-specific binary
3. Downloads the file or ZIP archive
4. If it's a ZIP archive, extracts all files to the output directory
5. Makes the downloaded files executable

```mermaid
flowchart TD
    start["Start"]
    parse["Parse Arguments"]
    get_url["Get URL for Tool and Platform"]
    download["Download File"]
    check["Is ZIP?"]
    extract["Extract ZIP to Output Dir"]
    copy["Copy File to Output Path"]
    make_exec["Make File Executable"]
    finish["End"]
    
    start --> parse
    parse --> get_url
    get_url --> download
    download --> check
    check -- "Yes" --> extract --> make_exec
    check -- "No" --> copy --> make_exec
    make_exec --> finish
```

Sources: [tools/download_tool.py:94-109](), [tools/download_tool.py:110-139]()

## Context Generation for decomp.me

The `decompctx.py` script generates context files for the decomp.me decompilation platform. It processes source files and their included headers to create a single context file that can be used when working on a function in decomp.me.

### Usage

```
python3 tools/decompctx.py src/file.cpp -I include/dir1 -I include/dir2 -o ctx.c -d ctx.d
```

Arguments:
- Source file path
- Include directories with `-I`
- Output file with `-o` (defaults to `ctx.c`)
- Optional dependency file with `-d`

Sources: [tools/decompctx.py:89-115]()

### How It Works

The script:

1. Reads the input source file
2. Processes all `#include` directives recursively
3. Keeps track of include guards and `#pragma once` to avoid duplicate includes
4. Generates a single context file with all necessary code
5. Optionally creates a dependency file

```mermaid
flowchart TD
    start["Start"]
    read_src["Read Source File"]
    process_file["Process File"]
    include_found["#include Found?"]
    process_include["Process Include File"]
    check_guard["Check Include Guards"]
    already_included["Already Included?"]
    add_to_output["Add to Output"]
    next_line["Next Line"]
    write_output["Write Output File"]
    write_deps["Write Dependency File"]
    finish["End"]
    
    start --> read_src --> process_file
    process_file --> include_found
    include_found -- "Yes" --> process_include --> check_guard --> already_included
    already_included -- "Yes" --> next_line
    already_included -- "No" --> add_to_output --> next_line
    include_found -- "No" --> add_to_output --> next_line
    next_line --> process_file
    process_file -- "Finished" --> write_output --> write_deps --> finish
```

Sources: [tools/decompctx.py:31-82](), [tools/decompctx.py:122-131]()

This tool is particularly useful when working on complex functions that depend on many header files, as it automatically gathers all the necessary context into a single file that can be uploaded to decomp.me.

## objdiff Report Formatting

The `changes_fmt.py` script processes the JSON output from the objdiff-cli tool and formats it in a more readable way, highlighting regressions and progressions in the matching percentage between original and decompiled code.

### Usage

```
python3 tools/changes_fmt.py report_changes.json -o formatted_changes.md --all
```

Arguments:
- Input JSON file with objdiff changes
- Output file with `-o` (prints to console if not specified)
- `--all` flag to include progressions as well as regressions

Sources: [tools/changes_fmt.py:117-136]()

### How It Works

The script:

1. Reads the JSON file containing objdiff-cli report changes
2. Extracts regressions and progressions by comparing "from" and "to" values for various metrics
3. Formats the changes in plain text or Markdown format
4. Outputs the formatted changes to a file or the console

The tool tracks changes in the following metrics:
- Fuzzy match percentage
- Matched code percentage
- Matched data percentage
- Complete code percentage
- Complete data percentage

```mermaid
flowchart TD
    start["Start"]
    read_json["Read JSON Changes File"]
    extract_changes["Extract Regressions & Progressions"]
    check_output["Output to File?"]
    format_markdown["Format as Markdown"]
    format_text["Format as Plain Text"]
    write_file["Write to File"]
    print_console["Print to Console"]
    finish["End"]
    
    start --> read_json --> extract_changes --> check_output
    check_output -- "Yes" --> format_markdown --> write_file --> finish
    check_output -- "No" --> format_text --> print_console --> finish
```

Sources: [tools/changes_fmt.py:13-57](), [tools/changes_fmt.py:62-83](), [tools/changes_fmt.py:86-114]()

This tool is useful for continuous integration environments to highlight changes in matching percentages between different versions of the code.

## Dependency File Transformation

The `transform_dep.py` script converts dependency files (`.d` files) generated by the compiler, transforming Windows paths to Unix paths. This allows the use of the mwcc compiler's `-MMD` flag on platforms other than Windows.

### Usage

```
python3 tools/transform_dep.py build/src/file.d build/src/file.d
```

Arguments:
- Input dependency file
- Output dependency file (can be the same as input)

Sources: [tools/transform_dep.py:8-9](), [tools/transform_dep.py:63-76]()

### How It Works

The script:

1. Reads the input dependency file
2. Transforms Windows-style paths to Unix-style paths
3. Handles Wine path mappings
4. Handles WSL (Windows Subsystem for Linux) paths
5. Writes the transformed paths to the output file

```mermaid
flowchart TD
    start["Start"]
    read_dep["Read Dependency File"]
    process_line["Process Line"]
    is_first_line["Is First Line?"]
    transform_target["Transform Target Path"]
    transform_dep["Transform Dependency Path"]
    check_drive["Check Drive Letter"]
    handle_z["Handle Z: Drive"]
    handle_wsl["Handle WSL Path"]
    handle_wine["Handle Wine Path"]
    write_line["Write Transformed Line"]
    next_line["Next Line"]
    write_file["Write Output File"]
    finish["End"]
    
    start --> read_dep --> process_line --> is_first_line
    is_first_line -- "Yes" --> transform_target --> next_line
    is_first_line -- "No" --> transform_dep --> check_drive
    check_drive -- "Z:" --> handle_z --> write_line
    check_drive -- "WSL" --> handle_wsl --> write_line
    check_drive -- "Other" --> handle_wine --> write_line
    write_line --> next_line
    next_line --> process_line
    process_line -- "Finished" --> write_file --> finish
```

Sources: [tools/transform_dep.py:28-61](), [tools/transform_dep.py:77-80]()

This tool is essential when using the mwcc compiler in cross-platform development environments, ensuring that dependency tracking works correctly regardless of the host operating system.

## Integration with the Build System

The utility tools integrate with the build system in several ways:

```mermaid
graph TD
    subgraph "Core Build System"
        configure["configure.py"]
        project["tools/project.py"]
        ninja["Ninja Build System"]
    end
    
    subgraph "Tools & Utilities"
        download["tools/download_tool.py"]
        decompctx["tools/decompctx.py"]
        changes_fmt["tools/changes_fmt.py"]
        transform_dep["tools/transform_dep.py"]
    end
    
    subgraph "CI/CD"
        actions["GitHub Actions"]
    end
    
    subgraph "Development Tools"
        decomp_me["decomp.me"]
        objdiff["objdiff Tool"]
    end
    
    configure -->|"Invokes"| download
    project -->|"Defines Rules for"| decompctx
    project -->|"Defines Rules for"| transform_dep
    
    download -->|"Provides Tools for"| ninja
    
    decompctx -->|"Generates Context for"| decomp_me
    decomp_me -->|"Assists"| developer["Developer"]
    
    objdiff -->|"Generates Reports"| changes_fmt
    changes_fmt -->|"Formats Reports for"| actions
    
    transform_dep -->|"Processes Dependencies for"| ninja
```

Sources: [tools/download_tool.py:1-139](), [tools/decompctx.py:1-134](), [tools/changes_fmt.py:1-154](), [tools/transform_dep.py:1-84]()

## Tool Dependencies and Environment

The utility tools have specific dependencies and environmental considerations:

| Tool | Dependencies | Environment Considerations |
|------|--------------|----------------------------|
| `download_tool.py` | `certifi` (optional) | Platform detection for correct binary download |
| `decompctx.py` | None | Include paths must be specified with `-I` |
| `changes_fmt.py` | None | Can output Markdown for GitHub Actions |
| `transform_dep.py` | None | Needs WINEPREFIX for non-Windows platforms |

Sources: [tools/download_tool.py:124-136](), [tools/decompctx.py:116-120](), [tools/transform_dep.py:18-21]()

## References

For more detailed information about specific tools:

- For detailed information about the Tool Download process, see [Tool Download](#4.1)
- For detailed information about Context Generation, see [Context Generation](#4.2)
- For detailed information about Object Diff Formatting, see [Object Diff Formatting](#4.3)
- For detailed information about Dependency Transformation, see [Dependency Transformation](#4.4)

---

# Page: Tool Download

# Tool Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/download_tool.py](tools/download_tool.py)

</details>



## Purpose and Scope

The Tool Download system provides a mechanism for downloading and installing the external tools required by the DTK template. It handles automatic detection of the host operating system and architecture, downloads the appropriate version of each tool, and ensures proper installation and permissions.

This page documents the tool downloading functionality provided by the `download_tool.py` script. For information about the actual dependencies required by the project, see [Dependencies](#7.4).

Sources: [tools/download_tool.py:3-11]()

## Overview

The Tool Download system is implemented as a Python script that fetches specific versions of tools from GitHub releases and other sources. It's designed to work cross-platform, automatically determining the correct binaries to download based on the host system and architecture.

```mermaid
flowchart TD
    start["User or Build System"] --> |"Invokes"| download["download_tool.py"]
    download --> |"Parses arguments"| args["Tool name, output path, version tag"]
    args --> determine["Determine correct URL based on:
    - Tool name
    - Platform (Windows/macOS/Linux)
    - Architecture (x86_64/ARM)"]
    determine --> fetch["Fetch file from URL"]
    fetch --> |"If .zip file"| extract["Extract archive to output path"]
    extract --> permissions1["Set executable permissions"]
    fetch --> |"If direct binary"| save["Save file to output path"]
    save --> permissions2["Set executable permissions"]
```

**Tool Download Process Flow**

Sources: [tools/download_tool.py:13-21](), [tools/download_tool.py:110-137]()

## Supported Tools

The system supports downloading the following tools:

| Tool | Source Repository | Purpose |
|------|------------------|---------|
| binutils | encounter/gc-wii-binutils | GNU Binutils (assembler, linker, etc.) modified for GameCube/Wii |
| compilers | files.decomp.dev | Various compiler toolchains |
| dtk | encounter/decomp-toolkit | Decomp Toolkit for working with DOL/REL files |
| objdiff-cli | encounter/objdiff | Command-line version of object diffing tool |
| sjiswrap | encounter/sjiswrap | Shift-JIS text encoding wrapper for Windows |
| wibo | decompals/wibo | Windows binary compatibility layer for Linux |

Sources: [tools/download_tool.py:85-92]()

## Usage

The Tool Download script is typically invoked in one of two ways:

1. **Directly from the command line:**
   ```
   python3 tools/download_tool.py wibo build/tools/wibo --tag 1.0.0
   ```

2. **From within the build system:**
   The script is often called by `configure.py` to ensure all required tools are present before the build starts.

### Command-line Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `tool` | Name of the tool to download (must be one of the supported tools) | Yes |
| `output` | Path where the tool should be installed | Yes |
| `--tag` | Version tag to download (typically a GitHub release tag) | Yes |

Sources: [tools/download_tool.py:6-8](), [tools/download_tool.py:110-115]()

## Implementation Details

### Tool-URL Mapping System

The script uses a dictionary that maps tool names to URL generator functions. Each function constructs the appropriate download URL based on the requested version tag and the current platform.

```mermaid
classDiagram
    class TOOLS {
        Dict[str, Callable[[str], str]]
        binutils: binutils_url
        compilers: compilers_url
        dtk: dtk_url
        objdiff-cli: objdiff_cli_url
        sjiswrap: sjiswrap_url
        wibo: wibo_url
    }
    
    class URLFunctions {
        binutils_url(tag)
        compilers_url(tag)
        dtk_url(tag)
        objdiff_cli_url(tag)
        sjiswrap_url(tag)
        wibo_url(tag)
    }
    
    TOOLS --> URLFunctions : contains
```

**Tool-URL Mapping Structure**

Sources: [tools/download_tool.py:85-92]()

### Platform Detection

Each URL generator function automatically detects the current operating system and architecture to determine the correct version to download:

```mermaid
flowchart TD
    detect["Platform Detection"] --> system["Detect Operating System"]
    detect --> arch["Detect Machine Architecture"]
    
    system --> winCheck["Is Windows?"]
    system --> macCheck["Is macOS?"]
    system --> linuxCheck["Is Linux?"]
    
    arch --> x86Check["Is x86_64/amd64?"]
    arch --> armCheck["Is ARM?"]
    
    winCheck --> |"Yes"| winStr["system = 'windows'"]
    winCheck --> |"Yes"| exeSuffix["Add .exe suffix"]
    
    macCheck --> |"Yes"| macStr["system = 'macos'"]
    macCheck --> |"Yes"| universalArch["arch = 'universal' (for some tools)"]
    
    x86Check --> |"Yes"| x86Str["Normalize to 'x86_64'"]
    
    system --> buildURL["Build final URL with:
    - Base repository URL
    - Tag/version
    - System name
    - Architecture
    - File extension"]
```

**Platform Detection Process**

Sources: [tools/download_tool.py:25-82]()

### Download and Installation Process

The download function handles two types of downloads:

1. **ZIP archives**: For tools distributed as archives, it:
   - Downloads the archive
   - Extracts all files
   - Sets executable permissions on all extracted files
   
2. **Direct binaries**: For single executable files, it:
   - Downloads the binary
   - Sets executable permissions

The script also includes error handling for certificate verification failures, with a fallback to use the `certifi` module when needed.

Sources: [tools/download_tool.py:94-109](), [tools/download_tool.py:122-136]()

## URL Construction Examples

Here are examples of how URLs are constructed for different tools:

### binutils

```
https://github.com/encounter/gc-wii-binutils/releases/download/{tag}/{system}-{arch}.zip
```

Where:
- `{tag}` is the specified version tag
- `{system}` is one of: `windows`, `macos`, `linux`
- `{arch}` is one of: `x86_64`, `arm64` (macOS uses `universal`)

Sources: [tools/download_tool.py:25-36]()

### dtk and objdiff-cli

```
https://github.com/encounter/decomp-toolkit/releases/download/{tag}/dtk-{system}-{arch}{suffix}
https://github.com/encounter/objdiff/releases/download/{tag}/objdiff-cli-{system}-{arch}{suffix}
```

Where:
- `{suffix}` is `.exe` for Windows, empty for other platforms

Sources: [tools/download_tool.py:43-72]()

### sjiswrap and wibo

These tools have simpler URL structures as they target specific platforms:

```
https://github.com/encounter/sjiswrap/releases/download/{tag}/sjiswrap-windows-x86.exe
https://github.com/decompals/wibo/releases/download/{tag}/wibo
```

Sources: [tools/download_tool.py:75-82]()

## Error Handling

The script includes special handling for SSL certificate verification failures, which can occur in certain environments:

1. It attempts to download the file normally
2. If a certificate verification error occurs, it tries to use the `certifi` module
3. If `certifi` is not installed, it provides instructions to install it

Sources: [tools/download_tool.py:122-136]()

---

# Page: Context Generation

# Context Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/decompctx.py](tools/decompctx.py)

</details>



This document describes the Context Generation system in the DTK (Decomposition Toolkit) Template, specifically focusing on the `decompctx.py` tool which generates context files for use with [decomp.me](https://decomp.me). Context files contain all necessary code dependencies for a source file, facilitating decompilation efforts by providing complete context for the compiler.

## Purpose and Overview

The Context Generator creates a consolidated C file containing all dependencies (header inclusions) for a specified source file. This is particularly useful when:

- Working with [decomp.me](https://decomp.me) to decompile functions
- Needing to isolate a specific function with all its necessary context
- Sharing code with others while including all required dependencies

```mermaid
graph TD
    subgraph "Context Generation System"
        A["Source File (.c/.cpp)"] --> |"Input to"| B["decompctx.py"]
        C["Include Directories"] --> |"Passed with -I"| B
        B --> |"Processes and resolves"| D["#include directives"]
        B --> |"Handles"| E["Include guards"]
        B --> |"Generates"| F["ctx.c (Consolidated Context File)"]
        B --> |"Optional"| G["Dependency File (.d)"]
    end

    F --> |"Used with"| H["decomp.me or other decompilation tools"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [tools/decompctx.py:3-11]()

## How Context Generation Works

The Context Generator processes source files by:

1. Parsing the input file
2. Recursively resolving and inlining all `#include` directives
3. Preventing duplicate inclusions through include guard detection
4. Creating a single consolidated output file with all required code

### Process Flow

```mermaid
flowchart TD
    A["main()"] --> B["Parse Arguments"]
    B --> |"Source file, include dirs"| C["import_c_file()"]
    C --> D["Read source file"]
    D --> E["process_file()"]
    
    E --> F["Parse line by line"]
    F --> G{Is #include?}
    G --> |Yes| H["import_h_file()"]
    G --> |No| I["Add line to output"]
    
    H --> J{File exists in include dirs?}
    J --> |Yes| K["process_file() recursively"]
    J --> |No| L["Print error"]
    
    K --> M{Include guard check}
    M --> |Already included| N["Skip file"]
    M --> |New file| O["Process file content"]
    
    O --> F
    I --> P["Next line"]
    P --> F
    N --> P
    
    E --> Q["Return processed content"]
    Q --> R["Write to ctx.c"]
    
    R --> S{Dependency file requested?}
    S --> |Yes| T["Write .d file"]
    S --> |No| U["Done"]
    T --> U

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
    style M fill:white,stroke:black
    style N fill:white,stroke:black
    style O fill:white,stroke:black
    style P fill:white,stroke:black
    style Q fill:white,stroke:black
    style R fill:white,stroke:black
    style S fill:white,stroke:black
    style T fill:white,stroke:black
    style U fill:white,stroke:black
```

Sources: [tools/decompctx.py:31-86](), [tools/decompctx.py:89-134]()

### Include Resolution

When processing a file, the tool searches for include directives using a regular expression: `#\s*include\s*[<"](.+?)[>"]`. For each match:

1. It first attempts to locate the included file relative to the current file's directory
2. If not found, it searches through all provided include directories (`-I` flags)
3. Once found, it recursively processes the included file
4. It adds comments to indicate where included content begins and ends

The tool tracks previously included files to avoid duplicate inclusions by detecting:
- Standard C include guards (`#ifndef GUARD_NAME`)
- Pragma once directives (`#pragma once`)

Sources: [tools/decompctx.py:23-30](), [tools/decompctx.py:31-42](), [tools/decompctx.py:58-82]()

## Command Line Interface

The Context Generator accepts the following command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `c_file` | Source file to process | (Required) |
| `-o, --output` | Output file path | `ctx.c` |
| `-d, --depfile` | Dependency file path | (None) |
| `-I, --include` | Include directory (can be specified multiple times) | (Required) |

Example usage:
```
python3 tools/decompctx.py src/game/player.cpp -I include -I src -o player_ctx.c
```

Sources: [tools/decompctx.py:89-119]()

## Dependency Tracking

The tool can generate a dependency file in Makefile format, listing all files included during context generation. This is useful for build systems to track dependencies correctly. The dependency file format follows the standard make syntax:

```
output_file.c: \
    src/file.cpp \
    include/header1.h \
    include/header2.h
```

The path sanitization function ensures paths with spaces or backslashes are properly handled in the dependency file.

Sources: [tools/decompctx.py:85-86](), [tools/decompctx.py:125-130]()

## Integration with Workflow

```mermaid
graph LR
    subgraph "Decompilation Process"
        A["Game Assembly\nto Decompile"] --> B["Manual Analysis"]
        B --> C["Create Initial\nC Implementation"]
        C --> D["decompctx.py"]
        D --> E["Upload to decomp.me"]
        E --> F["Iterative Refinement"]
        F --> G["Matching Assembly"]
        G --> H["Integrate into\nProject"]
    end

    subgraph "DTK Template Integration"
        I["Source Files"] --> D
        J["Include Directories"] --> D
        K["Build System"] --> |"Automated Context\nGeneration"| D
    end

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
```

Sources: [tools/decompctx.py:3-11]()

## Implementation Details

### File Processing Logic

The `process_file` function handles the core logic of the context generator:

1. It examines each line of the source file
2. For the first line, it checks for include guards to prevent duplicate inclusion
3. For subsequent lines, it looks for include directives
4. When an include is found, it processes that file recursively
5. Lines without includes are copied directly to the output

The tool maintains a global `defines` set to track which include guards have been encountered, preventing duplicate inclusion of the same header.

Sources: [tools/decompctx.py:58-82]()

### File Import Mechanism

Two key functions handle file importing:

1. `import_c_file`: Processes a source file and returns its content
   - Adds the file to the dependency list
   - Handles file encoding (tries UTF-8 first, falls back to default)

2. `import_h_file`: Locates and processes a header file
   - First searches relative to the current file
   - Then searches through all include directories
   - Reports an error if the file can't be found

Sources: [tools/decompctx.py:31-55]()

## Best Practices

When using the context generator:

1. Always provide all necessary include directories with `-I` flags
2. Ensure your code uses proper include guards or `#pragma once`
3. Use the dependency file option (`-d`) if integrating with a build system
4. Remember that assembly includes (`.s` files) are skipped by design

For larger projects, consider automating context generation as part of your build process.

Sources: [tools/decompctx.py:75](), [tools/decompctx.py:116-117]()

---

# Page: Object Diff Formatting

# Object Diff Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/changes_fmt.py](tools/changes_fmt.py)

</details>



## Purpose and Scope

This document describes the Object Diff Formatting system, a specialized utility in the DTK Template framework that formats and presents changes in the output of the objdiff tool. The system processes comparison data between original and recompiled object files, highlighting regressions and progressions in code matching metrics, and formatting them for readable output in both plain text and Markdown formats.

For information about the objdiff tool itself, see [Tools and Utilities](#4).

Sources: [tools/changes_fmt.py:1-155]()

## System Overview

The Object Diff Formatting system takes JSON reports generated by the objdiff-cli tool and transforms them into human-readable formats. It analyzes metrics that indicate how closely decompiled code matches the original, focusing on tracking both improvements (progressions) and deteriorations (regressions) between different versions of the codebase.

```mermaid
flowchart LR
    A["objdiff-cli report\n(JSON format)"] --> B["changes_fmt.py"]
    B --> C["Extract changes\n(get_changes function)"]
    C --> D["Regressions"]
    C --> E["Progressions"]
    D --> F["Format Output"]
    E --> F
    F --> G["Plain Text\n(Console)"]
    F --> H["Markdown\n(File)"]
```

Sources: [tools/changes_fmt.py:28-59](), [tools/changes_fmt.py:62-113](), [tools/changes_fmt.py:116-154]()

## Tracked Metrics

The system focuses on specific metrics that measure the quality of decompilation:

| Level | Metrics Tracked |
|-------|----------------|
| Total/Unit | fuzzy_match_percent, matched_code_percent, matched_data_percent, complete_code_percent, complete_data_percent |
| Function | fuzzy_match_percent |

These metrics help development teams understand how changes to the codebase affect the accuracy of the decompilation.

Sources: [tools/changes_fmt.py:13-23]()

## Data Processing Pipeline

The Object Diff Formatting system follows a three-stage process to transform raw objdiff data into actionable reports:

```mermaid
graph TD
    subgraph "1. Data Extraction"
        A["JSON Report Input"] --> B["Parse JSON"]
        B --> C["Extract Metrics"]
        C --> D["Identify Changes"]
        D --> E["Categorize as\nRegressions/Progressions"]
    end
    
    subgraph "2. Data Processing"
        E --> F["Calculate Differences"]
        F --> G["Sort by Severity"]
        G --> H["Format for Display"]
    end
    
    subgraph "3. Output Generation"
        H --> I["Plain Text\nFormatting"]
        H --> J["Markdown\nFormatting"]
        I --> K["Console Output"]
        J --> L["File Output"]
    end
```

Sources: [tools/changes_fmt.py:28-59](), [tools/changes_fmt.py:62-113](), [tools/changes_fmt.py:116-154]()

## Key Components

### Change Extraction

The `get_changes` function extracts changes by comparing "from" and "to" values for each metric at different levels (total project, unit, function) and categorizes them as regressions or progressions.

```mermaid
classDiagram
    class Change {
        name: str
        key: str
        from_value: float
        to_value: float
    }
    
    class get_changes {
        input: changes_file
        output: tuple(regressions, progressions)
        process: Extract and categorize changes
    }
    
    get_changes --> Change : produces
```

Sources: [tools/changes_fmt.py:25-59]()

### Output Formatters

Two formatter functions process the extracted changes:

1. `generate_changes_plaintext`: Creates a fixed-width table format suitable for terminal display
2. `generate_changes_markdown`: Creates a Markdown-formatted table with collapsible details tags

Sources: [tools/changes_fmt.py:62-83](), [tools/changes_fmt.py:86-113]()

## CLI Interface

The script provides a command-line interface with the following options:

| Option | Description |
|--------|-------------|
| `report_changes_file` | Path to the JSON file containing changes (generated by objdiff-cli) |
| `-o, --output` | Output file path (prints to console if unspecified) |
| `--all` | Includes progressions as well as regressions |

Sources: [tools/changes_fmt.py:116-150]()

## Output Format Examples

### Plain Text Format

The plain text output is formatted as a table with columns for the object name, metric type, and the change in percentage values (from → to).

For example:
```
       Total | fuzzy_match |  95.50% ->  93.20%
   someFunc1 | fuzzy_match |  98.75% ->  96.30%
```

Sources: [tools/changes_fmt.py:62-83]()

### Markdown Format

The Markdown output uses collapsible details tags with a summary and an HTML table inside:

```
<details>
<summary>Detected 3 regressions compared to the base:</summary>

| Name | Type | Before | After |
| ---- | ---- | ------ | ----- |
| Total | Fuzzy match | 95.50% | 93.20% |
| `someFunc1` | Fuzzy match | 98.75% | 96.30% |
</details>
```

Sources: [tools/changes_fmt.py:86-113]()

## Integration with Build System

The Object Diff Formatting system integrates with other components of the DTK Template as follows:

```mermaid
flowchart TD
    subgraph "Build System"
        A["Compiler"] --> B["Object Files"]
        B --> C["objdiff Tool"]
    end
    
    subgraph "Diff Analysis"
        C --> D["objdiff-cli\nJSON Report"]
        D --> E["changes_fmt.py"]
        E --> F["Formatted Report"]
    end
    
    subgraph "Development Workflow"
        F --> G["Code Review"]
        G --> H["Identify Issues"]
        H --> I["Code Improvements"]
        I --> A
    end
```

Sources: [tools/changes_fmt.py:117-122]()

## Usage Scenarios

### CI/CD Integration

In continuous integration environments, the Object Diff Formatting system can be used to generate reports that highlight potential regressions from code changes, enabling teams to identify and fix issues before they are merged.

### Development Feedback

During active development, developers can use the tool to get immediate feedback on how their changes impact the decompilation quality, focusing efforts on areas that need improvement.

Sources: [tools/changes_fmt.py:116-154]()

## Input JSON Structure

The changes_fmt.py script expects input in a specific JSON format generated by objdiff-cli. The structure includes:

```mermaid
classDiagram
    class Report {
        fuzzy_match_percent: float
        matched_code_percent: float
        matched_data_percent: float
        complete_code_percent: float
        complete_data_percent: float
        units: Unit[]
    }
    
    class Unit {
        name: string
        fuzzy_match_percent: float
        matched_code_percent: float
        matched_data_percent: float
        complete_code_percent: float
        complete_data_percent: float
        functions: Function[]
    }
    
    class Function {
        name: string
        fuzzy_match_percent: float
    }
    
    Report --> Unit : contains
    Unit --> Function : contains
```

For each metric, the report contains both "from" and "to" values, representing the before and after states.

Sources: [tools/changes_fmt.py:13-23](), [tools/changes_fmt.py:28-59]()

---

# Page: Dependency Transformation

# Dependency Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [tools/transform_dep.py](tools/transform_dep.py)

</details>



## Overview

The Dependency Transformation system in the DTK template is a utility tool designed to convert compiler-generated dependency files (`.d` files) from Windows-style paths to Unix-style paths. This is particularly important when using the MetroWerks compiler's `-MMD` flag on non-Windows platforms such as Linux or macOS.

The primary purpose of this system is to ensure cross-platform compatibility during the build process by normalizing path formats between different operating systems.

Sources: [tools/transform_dep.py:3-12]()

## System Architecture

The dependency transformation is handled by a dedicated Python utility script that operates as part of the build process. The utility converts paths in compiler-generated dependency files to make them compatible with the current operating system.

```mermaid
flowchart TD
    A["Compiler (MWCC)"] -->|"Generates .d files with Windows paths"| B["Raw .d Files"]
    B -->|"Input"| C["transform_dep.py"]
    C -->|"Processes paths"| D["Transformed .d Files"]
    D -->|"Used by"| E["Ninja Build System"]
    
    subgraph "Path Transformation"
        F["Windows Paths\n(C:\\path\\to\\file.h)"] -->|"Convert"| G["Unix Paths\n(/path/to/file.h)"]
    end
    
    C --- "Path Transformation"
```

*Diagram: Dependency Transformation Flow*

Sources: [tools/transform_dep.py:13-22]()

## Implementation Details

The transformation utility employs several strategies to handle different environments:

```mermaid
flowchart TD
    A["import_d_file()"] -->|"Parse input file"| B["Path detection"]
    B -->|"First line"| C["Replace backslashes\nPreserve continuation markers"]
    B -->|"Other lines"| D["Path conversion logic"]
    
    D -->|"Check first character"| E{"Drive letter?"}
    E -->|"Yes"| F["Lowercase drive letter"]
    F -->|"Check if Z:"| G{"Z: drive?"}
    G -->|"Yes"| H["Strip Z: prefix\n(Root filesystem)"]
    G -->|"No"| I{"Running in WSL?"}
    I -->|"Yes"| J["Convert to /mnt/[drive]/..."]
    I -->|"No"| K["Resolve using\nWine dosdevices"]
    
    H & J & K -->|"Return"| L["Transformed path"]
```

*Diagram: Path Transformation Logic*

Sources: [tools/transform_dep.py:28-60]()

### Environment Detection

The utility detects the execution environment to apply the appropriate path transformation:

1. **Windows Subsystem for Linux (WSL)** - Detected by checking for "microsoft-standard" in the kernel release string
2. **Wine Environment** - Uses the WINEPREFIX environment variable or defaults to ~/.wine

Sources: [tools/transform_dep.py:24-25](), [tools/transform_dep.py:18-21]()

### Path Transformation Rules

The script applies different transformation rules based on the path type and environment:

| Path Type | Environment | Transformation |
|-----------|-------------|----------------|
| First line | Any | Replace `\` with `/` |
| Z: drive path | Any | Remove "Z:" prefix, replace `\` with `/` |
| Other drive paths | WSL | Convert to `/mnt/[drive]/...` |
| Other drive paths | Wine | Resolve through `$WINEPREFIX/dosdevices` |

The utility also preserves continuation markers (`\` at end of line) during transformation.

Sources: [tools/transform_dep.py:31-58]()

## Usage

The dependency transformation utility is typically called as part of the build process, but can also be used manually:

```
python3 tools/transform_dep.py build/src/file.d build/src/file.d
```

The script accepts two parameters:
1. Input dependency file path
2. Output dependency file path (can be the same as input for in-place transformation)

The tool is primarily used in the build system where the MetroWerks compiler generates Windows-style paths in dependency files that need to be used on non-Windows platforms.

Sources: [tools/transform_dep.py:7-9](), [tools/transform_dep.py:63-84]()

## Integration with Build System

Within the larger DTK template build system, the dependency transformation utility serves as a bridge between the compiler-generated dependency files and the Ninja build system.

```mermaid
flowchart TD
    A["configure.py"] -->|"Configures"| B["Project Configuration"]
    B -->|"Generates"| C["build.ninja"]
    C -->|"Executes"| D["Compilation Rules"]
    D -->|"Generates"| E[".d Files\n(Windows Paths)"]
    E -->|"Processes"| F["transform_dep.py"]
    F -->|"Produces"| G[".d Files\n(Unix Paths)"]
    G -->|"Used by"| H["Ninja Build System"]
    H -->|"Determines"| I["File Dependencies"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333,stroke-width:2px
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
```

*Diagram: Integration with DTK Build System*

The transformation utility is typically called as a post-processing step after the compiler generates dependency files. This ensures that path references in these files are correctly formatted for the current operating system, allowing the build system to properly track file dependencies.

Sources: [tools/transform_dep.py:1-85]()

## Cross-Platform Considerations

The dependency transformation system is particularly important in several scenarios:

1. **Cross-compilation environments** - When compiling GameCube/Wii code on modern systems
2. **Continuous Integration** - Ensuring build scripts work consistently across different CI environments
3. **Team development** - Supporting developers working on different operating systems

By normalizing path formats, the utility ensures that dependency tracking works consistently regardless of the development environment.

Sources: [tools/transform_dep.py:3-12]()

---

# Page: CI/CD Integration

# CI/CD Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github.example/workflows/build.yml](.github.example/workflows/build.yml)
- [docs/github_actions.md](docs/github_actions.md)

</details>



This document explains the Continuous Integration and Continuous Deployment (CI/CD) capabilities provided by the DTK Template repository. It covers how to set up automated builds using GitHub Actions, configure the necessary build environment, and track decompilation progress through CI artifacts.

## Overview

The DTK Template includes a CI/CD integration framework that enables automated building and testing whenever code changes are pushed or pull requests are submitted. The system is designed to keep copyrighted game assets private while making the decompilation codebase public, requiring a specific dual-repository setup.

```mermaid
flowchart LR
    A["Code Repository<br>(Public)"] --> |"push/PR events"| B["GitHub Actions"]
    C["Build Repository<br>(Private)"] --> |"provides"| D["Container Image"]
    D --> B
    B --> E["Build Process"]
    E --> F["Map Files (.MAP)"]
    E --> G["Progress Report (report.json)"]
```

Sources: [.github.example/workflows/build.yml](/), [docs/github_actions.md](/docs/github_actions.md)

## Repository Structure

The CI/CD setup involves two separate repositories:

1. **Main Repository** (public): Contains the decompilation code, build system, and GitHub Actions workflow
2. **Build Repository** (private): Contains original game assets and creates the build container

This separation preserves the legal integrity of the project by keeping copyrighted game assets private while making the decompilation progress public.

```mermaid
flowchart TB
    subgraph "Public Repository"
        A["dtk-template"]
        A1[".github/workflows/build.yml"]
        A2["configure.py"]
        A3["build system"]
    end
    
    subgraph "Private Repository"
        B["dtk-template-build"]
        B1["orig/GAMEID/"]
        B2["Dockerfile"]
    end
    
    subgraph "GitHub Container Registry"
        C["ghcr.io/my/game-build:main"]
    end
    
    B1 --> |"contains"| B3["Original game files"]
    B --> |"builds & publishes"| C
    A1 --> |"container: reference"| C
    C --> |"provides to"| A1
```

Sources: [docs/github_actions.md:9-27](/docs/github_actions.md), [.github.example/workflows/build.yml:9-12](/github.example/workflows/build.yml)

## Setting Up the Build Repository

The build repository is essential as it provides the original game assets needed for verification while keeping them private:

1. Create a private repository from the `encounter/dtk-template-build` template
2. Add your game's assets to the `orig/GAMEID` directory
3. Wait for the container build action to complete
4. Configure package access permissions for your main repository

```mermaid
sequenceDiagram
    actor User
    participant MainRepo as "Main Repository"
    participant BuildRepo as "Build Repository"
    participant GHCR as "GitHub Container Registry"
    
    User->>BuildRepo: Create private repository
    User->>BuildRepo: Add game assets to orig/GAMEID/
    BuildRepo->>GHCR: Build and publish container
    User->>GHCR: Grant "Read" access to Main Repository
    MainRepo->>GHCR: Pull container during workflow
```

Sources: [docs/github_actions.md:9-27](/docs/github_actions.md)

## Configuring GitHub Actions Workflow

To configure the GitHub Actions workflow in your main repository:

1. Rename `.github.example` to `.github`
2. Update the `container:` reference in `build.yml` to point to your build container
3. Replace `GAMEID` with your game's ID (or list of IDs for multi-version support)
4. Commit and push the changes

The workflow file [`build.yml`](/github.example/workflows/build.yml) defines a job that:
- Runs on Ubuntu using your private container image
- Checks out the repository code
- Copies original game files from the container
- Builds the project using `configure.py` and `ninja`
- Uploads map files and progress reports as artifacts

```mermaid
flowchart TD
    A["GitHub Actions<br>build job"] --> B["actions/checkout@v4"]
    B --> C["Git config setup"]
    C --> D["Copy orig/ directory"]
    D --> E["configure.py --map --version"]
    E --> F["ninja all_source progress report.json"]
    F --> G["Upload artifacts"]
    G --> H["Map files (.MAP)"]
    G --> I["Progress report (report.json)"]
```

Sources: [.github.example/workflows/build.yml:20-54](/github.example/workflows/build.yml), [docs/github_actions.md:28-38](/docs/github_actions.md)

## Build Process in CI

The CI build process executes the following key commands:

```
python configure.py --map --version ${{ matrix.version }} --binutils /binutils --compilers /compilers
ninja all_source progress build/${{ matrix.version }}/report.json
```

These commands:
1. Configure the build for a specific game version
2. Generate build files using `configure.py`
3. Compile all source files with `ninja all_source`
4. Calculate and record progress with `ninja progress`
5. Create a JSON report containing decompilation metrics

Sources: [.github.example/workflows/build.yml:36-40](/github.example/workflows/build.yml)

## Package Configuration

To enable your main repository's workflow to access the build container:

1. Go to your build repository's package settings on GitHub
2. Navigate to the container package settings
3. Under "Manage Actions access", add your main repository with the "Read" role

This configuration ensures your CI/CD workflow can access the build environment without exposing original game assets.

| Repository | Role | Purpose |
|------------|------|---------|
| Build repository | Owner | Creates and manages the container |
| Main repository | Read | Uses the container for CI builds |

Sources: [docs/github_actions.md:22-26](/docs/github_actions.md)

## Build Artifacts

The workflow generates and uploads two types of artifacts:

1. **Map Files** (`.MAP`): Generated during linking, useful for debugging
2. **Progress Report** (`report.json`): Contains decompilation metrics

These artifacts are available for download from the GitHub Actions run page and provide valuable information about the build and current decompilation status.

```mermaid
flowchart TD
    A["ninja build process"] --> B["build/$GAMEID/*.MAP"]
    A --> C["build/$GAMEID/report.json"]
    B --> |"actions/upload-artifact@v4"| D["GitHub Actions<br>Artifacts Storage"]
    C --> |"actions/upload-artifact@v4"| D
    D --> E["Download via GitHub UI"]
    D --> F["Access via GitHub API"]
```

Sources: [.github.example/workflows/build.yml:42-54](/github.example/workflows/build.yml)

## Integration with decomp.dev

Once your CI/CD pipeline is operational, you can integrate with decomp.dev to track decompilation progress:

1. Ensure the build workflow runs successfully on the main branch
2. Visit https://decomp.dev/manage/new
3. Select your GitHub repository
4. Complete the registration process

The decomp.dev service will use the progress reports from your CI builds to visualize and track decompilation progress over time.

Sources: [docs/github_actions.md:40-46](/docs/github_actions.md)

## Security Considerations

When setting up CI/CD for decompilation projects:

- **Never** include original game assets in the public repository
- Keep the build repository strictly private
- Configure minimal access permissions for GitHub Packages
- Review GitHub Actions logs to ensure no sensitive information is exposed

Sources: [docs/github_actions.md:13-14](/docs/github_actions.md)

## Troubleshooting

If you encounter issues with your CI/CD setup:

- Verify the build container is correctly referenced in your workflow
- Check that the game assets are properly placed in the build repository
- Ensure package access permissions are configured correctly
- Review GitHub Actions logs for specific error messages

For additional help, the GC/Wii Decompilation Discord's #decomp.dev channel is a recommended resource.

Sources: [docs/github_actions.md:46](/docs/github_actions.md)

---

# Page: GitHub Actions Workflow

# GitHub Actions Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github.example/workflows/build.yml](.github.example/workflows/build.yml)
- [docs/github_actions.md](docs/github_actions.md)
- [docs/images/github_actions_secrets.png](docs/images/github_actions_secrets.png)

</details>



This page explains how GitHub Actions is used to automate the build process for DTK-based decompilation projects. It covers how to set up, configure, and use the CI/CD workflow for continuous building and verification of the decompiled code.

For information about configuring GitHub Packages for build artifacts, see [Package Configuration](#5.2).

## Workflow Overview

The DTK template provides an example GitHub Actions workflow that builds your project in a controlled environment using a Docker container. This container safely stores the original game files while providing consistent tooling across all build environments.

### Workflow Architecture

```mermaid
flowchart TD
    subgraph "GitHub Actions Runner"
        checkout["actions/checkout@v4"] --> git_config["Git Configuration"]
        git_config --> prepare["Prepare Original Files"]
        prepare --> configure["configure.py"]
        configure --> ninja["ninja Build"]
        ninja --> artifacts["Generate Artifacts"]
        artifacts --> upload["actions/upload-artifact@v4"]
    end
    
    subgraph "Build Container"
        container["ghcr.io/my/game-build:main"]
        orig_files["Original Game Files in /orig"]
        tools["Build Tools in /binutils, /compilers"]
    end
    
    container --> checkout
    orig_files --> prepare
    tools --> configure
```

Sources: [.github.example/workflows/build.yml:1-54](), [docs/github_actions.md:1-46]()

## Setup Process

Setting up the GitHub Actions workflow involves two main components: 

1. Creating a private build repository containing your game's original files
2. Configuring the workflow file in your main repository

### Build Repository Setup

A private repository is required to store the original game files without exposing copyrighted content.

```mermaid
sequenceDiagram
    participant User
    participant BuildRepo as "Private Build Repository"
    participant GHPackage as "GitHub Package"
    participant MainRepo as "Main Repository"
    
    User->>BuildRepo: Create from dtk-template-build template
    User->>BuildRepo: Add game assets to orig/GAMEID/
    BuildRepo->>GHPackage: Build container image
    User->>GHPackage: Configure access for MainRepo
    User->>MainRepo: Rename .github.example to .github
    User->>MainRepo: Update container reference
    User->>MainRepo: Configure game IDs
    User->>MainRepo: Commit and push
    MainRepo->>GHPackage: Pull container on workflow run
```

Sources: [docs/github_actions.md:9-37]()

The setup process involves:

1. Creating a private repository based on `encounter/dtk-template-build`
2. Adding your game's assets to the `orig/GAMEID` directory
3. Once the container is built, configuring package access for your main repository
4. In your main repository, renaming `.github.example` to `.github`
5. Updating the container reference in `build.yml`
6. Setting the game ID(s) in the matrix configuration

## Workflow Components

The workflow file consists of several key sections:

### Container Configuration

```yaml
container: ghcr.io/my/game-build:main
```

This specifies the Docker container from your private build repository that contains:
- Original game files in `/orig/GAMEID/`
- Compiler toolchains in `/compilers/`
- Binutils tools in `/binutils/`

Sources: [.github.example/workflows/build.yml:9-11](), [docs/github_actions.md:9-26]()

### Version Matrix

The matrix strategy allows building multiple game versions in a single workflow run:

```yaml
strategy:
  fail-fast: false
  matrix:
    version: [GAMEID]
```

For multi-version games, you can specify multiple IDs:
```yaml
version: [GZLJ01, GZLE01, GZLP01]  # Example for different regional versions
```

Sources: [.github.example/workflows/build.yml:14-18](), [docs/github_actions.md:33-34]()

### Build Steps

The workflow contains these key steps:

| Step | Purpose | Implementation |
|------|---------|---------------|
| Checkout | Fetch repository code | Uses `actions/checkout@v4` with recursive submodules |
| Git config | Configure Git security | Sets `safe.directory` for the workspace |
| Prepare | Copy original files | Copies `/orig` directory to workspace |
| Build | Compile the code | Runs `configure.py` and `ninja` commands |
| Upload artifacts | Store build outputs | Uses `actions/upload-artifact@v4` for maps and reports |

Sources: [.github.example/workflows/build.yml:20-54]()

### Build Process Detail

```mermaid
flowchart TD
    subgraph "Build Step"
        configure_cmd["configure.py --map --version ${{ matrix.version }} \
            --binutils /binutils --compilers /compilers"] --> ninja_cmd["ninja all_source progress build/${{ matrix.version }}/report.json"]
    end
    
    configure_cmd --> |"generates"| build_files["build.ninja + project files"]
    ninja_cmd --> |"compiles"| objects["Object Files"]
    ninja_cmd --> |"links"| executables["DOL/REL Files"]
    ninja_cmd --> |"generates"| progress["Progress Report"]
    progress --> upload["Upload report.json"]
    executables --> upload_maps["Upload MAP files"]
```

Sources: [.github.example/workflows/build.yml:36-40](), [.github.example/workflows/build.yml:43-54]()

## Build Command Details

The build process uses these specific commands:

```bash
# Configuration step
python configure.py --map --version GAMEID --binutils /binutils --compilers /compilers

# Build step
ninja all_source progress build/GAMEID/report.json
```

The `configure.py` command accepts these parameters:
- `--map`: Generates map files during compilation
- `--version GAMEID`: Specifies which game version to build
- `--binutils /binutils`: Path to binutils tools in the container
- `--compilers /compilers`: Path to compiler toolchains in the container

The `ninja` command targets:
- `all_source`: Compiles all source files
- `progress`: Calculates decompilation progress statistics
- `build/GAMEID/report.json`: Generates a progress report file

Sources: [.github.example/workflows/build.yml:36-40]()

## Artifacts and Outputs

The workflow produces two main types of artifacts:

1. **Map files** (.MAP): Symbol maps for the compiled executables, used for debugging and analysis
2. **Progress reports** (report.json): JSON files tracking the decompilation progress

These artifacts are uploaded using the `actions/upload-artifact@v4` action and can be downloaded from the GitHub Actions workflow run page.

```yaml
- name: Upload map
  uses: actions/upload-artifact@v4
  with:
    name: ${{ matrix.version }}_maps
    path: build/${{ matrix.version }}/**/*.MAP

- name: Upload report
  uses: actions/upload-artifact@v4
  with:
    name: ${{ matrix.version }}_report
    path: build/${{ matrix.version }}/report.json
```

Sources: [.github.example/workflows/build.yml:43-54]()

## Integration with decomp.dev

After setting up the GitHub Actions workflow, you can register your project on decomp.dev for better progress tracking and visualization:

1. Ensure your workflow is running successfully on the main branch
2. Visit https://decomp.dev/manage/new to register your repository
3. The progress reports generated by the workflow will be used to display progress statistics

Sources: [docs/github_actions.md:40-46]()

## Troubleshooting

Common issues when setting up the GitHub Actions workflow:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Container access error | Package permissions not configured | Configure package access for your main repository |
| Missing game files | Original files not in container | Ensure files are in `/orig/GAMEID/` in the build repository |
| Build failure | Incorrect toolchain paths | Check the paths to `/binutils` and `/compilers` |
| Workflow not triggering | `.github.example` not renamed | Rename `.github.example` to `.github` |

Sources: [docs/github_actions.md:9-37]()

---

# Page: Package Configuration

# Package Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/github_actions.md](docs/github_actions.md)
- [docs/images/github_build_repo_packages.png](docs/images/github_build_repo_packages.png)
- [docs/images/github_package_settings.png](docs/images/github_package_settings.png)
- [docs/images/github_package_settings_access.png](docs/images/github_package_settings_access.png)

</details>



This page explains how to configure GitHub Packages for build artifacts in the DTK template project. GitHub Packages allows you to securely store container images used for CI/CD workflows without exposing your game's assets publicly. For information about setting up the GitHub Actions workflow itself, see [GitHub Actions Workflow](#5.1).

## Overview

The DTK template uses a two-repository approach for CI/CD:

1. **Main repository** - Contains your decompilation project code
2. **Build repository** - Contains game assets and generates the container image

This separation ensures your game assets remain private while allowing your CI/CD process to access them during builds.

Sources: [docs/github_actions.md:9-16]()

## Build Repository Setup

The build repository is used to create and store the container image that contains your game's assets necessary for building.

### Creating the Build Repository

1. Create a **private** repository from the `encounter/dtk-template-build` template
2. Add your game's assets to the `orig/GAMEID` directory (replace `GAMEID` with your game's ID)
3. Only include game files necessary for building (e.g., `sys/main.dol` and any `.rel` or `.sel` files)

> **Important**: This repository must be private to avoid exposing the game's assets publicly.

After creating the repository and adding assets, GitHub Actions will automatically build the container image.

Sources: [docs/github_actions.md:10-20]()

### Managing Package Settings

Once the build container action completes:

1. Navigate to the build repository's Packages tab
2. Click on the package you want to configure
3. Access the package settings page

**Build Repository Package Workflow**

```mermaid
flowchart TD
    A["Create Private Repository"] --> B["Add Game Assets to orig/GAMEID"]
    B --> C["Automated Build Action Runs"]
    C --> D["Container Image Published as Package"]
    D --> E["Configure Package Settings"]
    E --> F["Set Access Permissions"]
```

Sources: [docs/github_actions.md:21-23]()

## Package Access Configuration

For your main repository to access the container image, you need to configure access permissions:

1. In the package settings, go to "Manage Actions access"
2. Add your project's main repository with the "Read" role

This grants your main repository permission to download and use the container image during CI/CD workflows.

**Package Access Configuration**

```mermaid
flowchart LR
    A["GitHub Package Settings"] --> B["Manage Actions access"]
    B --> C["Add Main Repository"]
    C --> D["Grant Read Permission"]
    
    subgraph "Repository Relationships"
        E["Build Repository (Private)"] -- "publishes" --> F["Container Image Package"]
        F -- "accessible by" --> G["Main Repository"]
    end
```

Sources: [docs/github_actions.md:24-26]()

## Workflow Configuration

After configuring package access, you need to update your workflow file to use the container image:

1. Rename `.github.example` to `.github` in your main repository
2. Edit the `build.yml` file to:
   - Update the `container:` line to point to your new build image
   - Replace `GAMEID` with your game's ID (or list of IDs for multi-version support)

Example workflow configuration:

```mermaid
graph TD
    subgraph "Repository Structure"
        A[".github/workflows/build.yml"] --> B["container: ghcr.io/username/project-build:latest"]
        A --> C["GAMEID: YOUR_GAME_ID"]
    end
    
    subgraph "Build Execution Flow"
        D["GitHub Actions"] --> E["Pull Container Image"]
        E --> F["Execute Build in Container"]
        F --> G["Verify Game Matches Original"]
        G --> H["Generate Progress Report"]
    end
```

Sources: [docs/github_actions.md:28-36]()

## Integration with decomp.dev

Once your build workflow is running successfully on the main branch, you can add your game to [decomp.dev](https://decomp.dev):

1. Visit https://decomp.dev/manage/new
2. Select your GitHub repository
3. Fill out the required fields

This will enable progress tracking on the decomp.dev platform, showing the decompilation status of your project.

Sources: [docs/github_actions.md:40-46]()

## Complete Package Configuration Architecture

The following diagram illustrates the complete architecture of the package configuration system in the DTK template:

```mermaid
graph LR
    subgraph "Build Repository (Private)"
        A["Original Game Files"] --> B["orig/GAMEID Directory"]
        B --> C["GitHub Actions Workflow"]
        C --> D["Container Image Build"]
        D --> E["ghcr.io/username/project-build:latest"]
    end
    
    subgraph "Main Repository"
        F[".github/workflows/build.yml"] --> G["container: reference"]
        G --> E
        H["Build Process"] --> I["Clone Repository"]
        I --> J["Run in Container"]
        J --> K["Build DOL/REL Files"]
        K --> L["SHA1 Verification"]
    end
    
    subgraph "GitHub Packages"
        E --> M["Package Access Control"]
        M --> N["Read Permission for Main Repo"]
    end
```

Sources: [docs/github_actions.md]()

## Troubleshooting

If you encounter issues with the package configuration:

1. **Access Denied Errors**: Verify that your main repository has read access to the package
2. **Container Image Not Found**: Check that the container image was successfully built and published
3. **Build Failures**: Ensure your game assets are correctly placed in the build repository

For additional assistance, consider reaching out to the [GC/Wii Decompilation Discord](https://discord.gg/hKx3FJJgrV).

Sources: [docs/github_actions.md:46-47]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)

</details>



This page provides an overview of the development environment for working with DTK template projects. It covers the essential tools, configurations, and workflow setup needed for effective development of game decompilation projects. For specific VS Code setup details, see [VS Code Setup](#6.1).

## Core Components

The development environment for DTK template consists of several interconnected components that work together to provide a smooth development experience:

```mermaid
graph TD
    subgraph "Development Environment"
        IDEs["IDE Support (VS Code)"] --> |uses| langServer["Language Server (clangd)"]
        IDEs --> |executes| buildSys["Build System (Ninja)"]
        langServer --> |reads| compileCommands["compile_commands.json"]
        IDEs --> |integrates with| objdiffTool["objdiff Tool"]
        objdiffTool --> |reads| objdiffJson["objdiff.json"]
        buildSys --> |generates| buildArtifacts["Build Artifacts"]
    end
    
    subgraph "Configuration System"
        configure["configure.py"] --> |generates| compileCommands
        configure --> |generates| objdiffJson
        configure --> |generates| ninjaFiles["build.ninja"]
    end
    
    ninjaFiles --> buildSys
```

**Diagram: Core Development Environment Components**

Sources: [.vscode/extensions.json](), [.vscode/settings.json](), [.vscode/tasks.json]()

## Required Tools

To set up a functioning development environment for DTK template projects, you'll need the following tools:

| Tool | Purpose | Notes |
|------|---------|-------|
| Python 3.8+ | Running configuration scripts | Required for configure.py and other build scripts |
| Ninja | Build system | Used to compile and link the project |
| clangd | C/C++ language server | Provides code navigation, completion, etc. |
| objdiff | Binary comparison tool | Shows differences between compiled output and original |
| GCC/Clang | C/C++ compilers | Specific versions may be required for exact matching |

Additionally, the project uses specialized Nintendo GameCube/Wii development tools that are automatically downloaded when running the configuration script.

Sources: [.vscode/extensions.json](), [.vscode/tasks.json]()

## IDE Integration

The project is primarily designed for use with Visual Studio Code, though the core build system can work with any IDE or text editor. The repository includes pre-configured VS Code settings that optimize the development experience.

```mermaid
graph LR
    subgraph "IDE Integration"
        vscode["VS Code"] --> |recommended extensions| clangdExt["clangd Extension"]
        vscode --> |recommended extensions| pythonExt["Python Extensions"]
        vscode --> |build tasks| ninjaTask["Ninja Task"]
        
        clangdExt --> |uses| clangdServer["clangd Language Server"]
        clangdServer --> |reads| compileCommands["compile_commands.json"]
        
        pythonExt --> |formats| pythonConfig["Python Build Scripts"]
    end
    
    subgraph "Project Files"
        compileCommands
        buildNinja["build.ninja"]
    end
    
    ninjaTask --> |executes| buildNinja
```

**Diagram: IDE Integration Architecture**

Sources: [.vscode/extensions.json:1-12](), [.vscode/settings.json:1-23](), [.vscode/tasks.json:1-16]()

### Extension Recommendations

The project recommends specific VS Code extensions to enhance the development experience:

- **llvm-vs-code-extensions.vscode-clangd**: Provides C/C++ language support through clangd
- **ms-python.black-formatter**: Formats Python code using Black
- **ms-python.flake8**: Lints Python code for errors and style issues

The project explicitly discourages using the default VS Code C++ extensions in favor of clangd:

- ms-vscode.cmake-tools
- ms-vscode.cpptools-extension-pack
- ms-vscode.cpptools

Sources: [.vscode/extensions.json:2-11]()

### Editor Settings

The project includes pre-configured VS Code settings that:

- Set UTF-8 encoding for C/C++ files
- Configure default formatters for different languages
- Set up file associations (*.inc files are treated as C, .clangd as YAML)
- Disable VS Code's built-in C/C++ IntelliSense in favor of clangd

Sources: [.vscode/settings.json:1-23]()

## Build Workflow

The development workflow centers around the Ninja build system, which is integrated with the IDE through tasks:

```mermaid
sequenceDiagram
    participant Developer
    participant IDE as "VS Code"
    participant Configure as "configure.py"
    participant Ninja as "Ninja Build System"
    participant Compiler as "C/C++ Compiler"
    participant Linker
    
    Developer->>Configure: Run configuration
    Configure->>IDE: Generate compile_commands.json
    Configure->>IDE: Generate objdiff.json
    Configure->>Ninja: Generate build.ninja
    
    Developer->>IDE: Edit source files
    IDE->>Developer: Code completion (clangd)
    
    Developer->>IDE: Run build task (Ctrl+Shift+B)
    IDE->>Ninja: Execute ninja
    Ninja->>Compiler: Compile source files
    Compiler->>Linker: Generated object files
    Linker->>Ninja: Final executable
    Ninja->>IDE: Build result
    
    Developer->>IDE: Compare with original (objdiff)
```

**Diagram: Development Workflow**

Sources: [.vscode/tasks.json:6-14]()

### Build Tasks

The project includes a pre-configured build task in VS Code that runs the `ninja` command. This task is set as the default build task, so it can be executed with `Ctrl+Shift+B` or through the "Run Build Task" command.

```json
{
  "label": "ninja",
  "type": "shell",
  "command": "ninja",
  "group": {
    "kind": "build",
    "isDefault": true
  }
}
```

Sources: [.vscode/tasks.json:6-14]()

## Debugging and Analysis

While the current configuration files don't explicitly set up debugging, the development environment supports analysis through:

1. **objdiff integration**: Allows comparing compiled output with the original game binaries
2. **clangd language server**: Provides code navigation, completion, error checking, and other IDE features
3. **Ninja build system**: Provides fast, incremental builds for quick testing cycles

## Getting Started

To set up your development environment:

1. Install the required tools (Python 3.8+, Ninja, and a compatible C/C++ compiler)
2. Clone the DTK template repository
3. Install VS Code and the recommended extensions
4. Run the configuration script to generate the build files
5. Use VS Code's build task (Ctrl+Shift+B) to build the project

For more details on project setup and configuration, see [Getting Started](#1.2) and [Game Configuration](#3.1).

Sources: [.vscode/extensions.json](), [.vscode/settings.json](), [.vscode/tasks.json]()

---

# Page: VS Code Setup

# VS Code Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)

</details>



This document explains how to set up Visual Studio Code for optimal development with the DTK Template. It covers recommended extensions, editor configurations, and build task integration specific to game decompilation projects. For information about the general development environment, see [Development Environment](#6).

## Overview

The DTK Template provides pre-configured VS Code settings to streamline decompilation work. The setup prioritizes integration with clangd for C/C++ language features and includes build system integration for seamless workflow.

```mermaid
graph TD
    subgraph "VS Code Configuration"
        extensions["VS Code Extensions"]
        settings["Editor Settings"]
        tasks["Build Tasks"]
    end

    subgraph "Language Services"
        clangd["clangd Language Server"]
        python["Python Tools"]
    end

    subgraph "Build Integration"
        ninja["Ninja Build System"]
        clangd --> compile_commands["compile_commands.json"]
    end

    extensions --> clangd
    extensions --> python
    settings --> clangd
    tasks --> ninja
    build_system["DTK Build System"] --> compile_commands
    build_system --> ninja
```

**Diagram: VS Code Integration with DTK Template**

Sources: [.vscode/extensions.json](), [.vscode/settings.json](), [.vscode/tasks.json]()

## Recommended Extensions

VS Code extensions provide the necessary language support and tooling integration for the project. The template recommends specific extensions while explicitly discouraging others to prevent conflicts.

### Required Extensions

| Extension | Purpose |
|-----------|---------|
| [llvm-vs-code-extensions.vscode-clangd](https://marketplace.visualstudio.com/items?itemName=llvm-vs-code-extensions.vscode-clangd) | C/C++ language support via clangd |
| [ms-python.black-formatter](https://marketplace.visualstudio.com/items?itemName=ms-python.black-formatter) | Python code formatting |
| [ms-python.flake8](https://marketplace.visualstudio.com/items?itemName=ms-python.flake8) | Python linting |

### Discouraged Extensions

The following extensions should not be installed as they conflict with the project's tooling:

- ms-vscode.cmake-tools
- ms-vscode.cpptools-extension-pack
- ms-vscode.cpptools

VS Code will automatically suggest installing the recommended extensions when you open the project.

Sources: [.vscode/extensions.json:2-6](), [.vscode/extensions.json:7-11]()

## Editor Settings

The template provides preconfigured editor settings to ensure consistent coding style and proper integration with language tools.

### Language-specific Settings

- **C/C++ files:**
  - UTF-8 encoding
  - clangd as the default formatter

- **Python files:**
  - black as the default formatter

### General Settings

- Files auto-save on focus change
- Final newline inserted automatically
- Final newlines trimmed

### File Associations

- `.inc` files are treated as C code
- `.clangd` files are treated as YAML

### IntelliSense Configuration

Microsoft's C/C++ IntelliSense is explicitly disabled in favor of clangd, which integrates better with the build system through the generated `compile_commands.json` file.

Sources: [.vscode/settings.json:2-9](), [.vscode/settings.json:10-12](), [.vscode/settings.json:14-19](), [.vscode/settings.json:22]()

## Build Task Integration

VS Code is configured with a default build task that invokes the Ninja build system, allowing you to easily build the project without leaving the editor.

```mermaid
flowchart LR
    subgraph "VS Code"
        vscode_task["Build Task (Ctrl+Shift+B)"]
    end
    
    subgraph "Build System"
        ninja["ninja Command"]
        build_ninja["build.ninja"]
        build_output["Compiled Objects & Executables"]
    end
    
    vscode_task --> ninja
    ninja --> build_ninja
    build_ninja --> build_output
```

**Diagram: VS Code Build Task Flow**

To build the project:
1. Press `Ctrl+Shift+B` or
2. Open the Command Palette (`Ctrl+Shift+P`) and run "Tasks: Run Build Task"

The task will execute the `ninja` command in the project root directory, which will build the project according to the rules in the generated `build.ninja` file.

Sources: [.vscode/tasks.json:6-14]()

## Integration with DTK Template

VS Code's setup integrates with several key components of the DTK Template build system:

```mermaid
graph TD
    subgraph "VS Code IDE"
        vscode_extensions["Extensions"]
        vscode_settings["Settings"]
        vscode_tasks["Build Tasks"]
    end

    subgraph "DTK Template Build System"
        configure["configure.py"]
        project["tools/project.py"]
        ninja_build["Ninja Build"]
    end

    subgraph "Generated Files"
        compile_commands["compile_commands.json"]
        build_ninja["build.ninja"]
        objdiff_json["objdiff.json"]
    end

    configure --> project
    project --> compile_commands
    project --> build_ninja
    project --> objdiff_json
    
    compile_commands --> vscode_extensions
    build_ninja --> vscode_tasks
    
    vscode_extensions -- "clangd" --> compile_commands
    vscode_tasks -- "Ctrl+Shift+B" --> ninja_build
    ninja_build --> build_ninja
```

**Diagram: VS Code Integration with DTK Template Components**

### Key Integration Points

1. **clangd Integration**: 
   - The build system generates `compile_commands.json`
   - clangd uses this file to provide accurate code intelligence
   - Features include code completion, navigation, and error checking

2. **Build System Integration**:
   - The VS Code build task runs Ninja
   - Ninja uses the generated `build.ninja` file
   - Build outputs are immediately available for debugging

3. **Python Tooling**:
   - Black and Flake8 integrate with the Python scripts in the toolchain
   - Ensures consistent formatting and code quality for configuration scripts

Sources: [.vscode/extensions.json:3](), [.vscode/settings.json:22](), [.vscode/tasks.json:6-14]()

## Setup Instructions

To set up VS Code for development with the DTK Template:

1. **Install VS Code**: 
   - Download and install from [code.visualstudio.com](https://code.visualstudio.com/)

2. **Open the Project**:
   - Open VS Code
   - Select File > Open Folder and navigate to your DTK Template project folder

3. **Install Extensions**:
   - VS Code will automatically prompt to install recommended extensions
   - If not prompted, go to Extensions view (`Ctrl+Shift+X`) and search for:
     - "clangd"
     - "black formatter"
     - "flake8"

4. **Verify Setup**:
   - Open a C/C++ file to ensure clangd is activated
   - Try the build task with `Ctrl+Shift+B`
   - Ensure you've run the configure script first to generate necessary files

5. **Configuration Files**:
   - The repository includes pre-configured VS Code settings
   - No manual configuration is typically required

## Troubleshooting

### clangd Issues

If clangd doesn't work properly:

1. Ensure you've run the configure script to generate `compile_commands.json`
2. Restart VS Code after installing the extension
3. Check the clangd output channel for error messages

### Build Task Issues

If the build task doesn't work:

1. Verify Ninja is installed and in your PATH
2. Ensure you've run the configure script to generate `build.ninja`
3. Check the terminal output for error messages

## Conclusion

This VS Code setup provides an optimized environment for working with the DTK Template. It integrates with the build system, provides powerful code intelligence through clangd, and streamlines the development workflow with task integration.

For more information about the general development environment, see [Development Environment](#6). For details about the build system these tools integrate with, see [Build System](#2).

---

# Page: Reference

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

# Page: Configuration File Format

# Configuration File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/GAMEID/config.example.yml](config/GAMEID/config.example.yml)
- [docs/splits.md](docs/splits.md)
- [docs/symbols.md](docs/symbols.md)

</details>



This document provides detailed reference information about the various configuration file formats used in the DTK (Decomposition Toolkit) Template system. It describes the structure, syntax, and available options for each configuration file type used to set up and customize game decompilation projects.

For information about the configuration system's role in the build process, see [Configuration System](#2.2). For a guide on how to create and modify these files for a new project, see [Getting Started](#1.2).

## Overview of Configuration Files

The DTK Template system uses several configuration files to define and control the decompilation process:

```mermaid
graph TD
    subgraph "Configuration Files"
        A["config.yml"] -->|"Defines build environment"| E["Build System"]
        B["symbols.txt"] -->|"Defines symbol locations"| E
        C["splits.txt"] -->|"Defines file structure"| E
        D["build.sha1"] -->|"Verification"| E
    end
    
    subgraph "Optional Config"
        F["ldscript.tpl"] -.->|"Custom linker script"| E
        G["MAP file"] -.->|"Initial analysis"| E
    end
    
    E -->|"Generates"| H["build.ninja"]
    E -->|"Generates"| I["objdiff.json"]
    E -->|"Generates"| J["compile_commands.json"]
```

**Diagram: Configuration Files in the Build System**

Sources: [config/GAMEID/config.example.yml:1-178]()

## Main Configuration File (config.yml)

The main configuration file is `config/GAMEID/config.yml`, where `GAMEID` is the game identifier (e.g., "GAFE01" for Animal Crossing). This file serves as the central configuration point for the decompilation project.

### Basic Structure

```mermaid
graph TD
    subgraph "config.yml"
        A["Project Settings"] -->|"Defines"| B["Object Paths"]
        A -->|"References"| C["Symbol Files"]
        A -->|"Controls"| D["Analysis Options"]
        A -->|"Contains"| E["Module Configuration"]
        A -->|"Contains"| F["Extraction Rules"]
        A -->|"Contains"| G["Relocation Rules"]
    end
    
    B -->|"Points to"| H["DOL/REL Files"]
    C -->|"Points to"| I["symbols.txt"]
    C -->|"Points to"| J["splits.txt"]
    E -->|"Configures"| K["Additional Modules"]
    F -->|"Configures"| L["Asset Extraction"]
```

**Diagram: Structure of config.yml**

Sources: [config/GAMEID/config.example.yml:7-98]()

### Core Settings

| Setting | Description | Default | Example |
|---------|-------------|---------|---------|
| `name` | Main module name | `"main"` | `name: main` |
| `object` | Path to the main DOL file | Required | `object: sys/main.dol` |
| `hash` | SHA-1 hash of the main DOL | Optional | `hash: 0123456789abcdef0123456789abcdef01234567` |
| `object_base` | Base directory for object paths | Optional | `object_base: orig/GAMEID` |
| `extract_objects` | Extract objects from disc image | `true` if `object_base` set | `extract_objects: true` |
| `symbols` | Path to symbols.txt file | Optional | `symbols: config/GAMEID/symbols.txt` |
| `splits` | Path to splits.txt file | Optional | `splits: config/GAMEID/splits.txt` |

Sources: [config/GAMEID/config.example.yml:7-32]()

### Analysis Settings

| Setting | Description | Default | Example |
|---------|-------------|---------|---------|
| `map` | Path to the DOL's .map file | Optional | `map: orig/GAMEID/files/main.MAP` |
| `common_start` | Start address of common BSS | Optional | `common_start: 0x80001234` |
| `quick_analysis` | Skip function boundary analysis | `false` | `quick_analysis: false` |
| `detect_objects` | Detect object sizes and types | `true` | `detect_objects: true` |
| `detect_strings` | Detect strings and string tables | `true` | `detect_strings: true` |
| `write_asm` | Output disassembly to split directory | `true` | `write_asm: true` |
| `symbols_known` | Skip analysis if symbols are fully known | `false` | `symbols_known: false` |
| `fill_gaps` | Create `gap_` symbols to maintain alignment | `true` | `fill_gaps: true` |
| `export_all` | Force export all symbols | `true` | `export_all: true` |

Sources: [config/GAMEID/config.example.yml:34-98]()

### Module Configuration

The `modules` section allows configuring additional modules (REL files) to be included in the decompilation:

```yaml
modules:
  - object: files/module.rel
    hash: 0123456789abcdef0123456789abcdef01234567
    name: module
    symbols: config/GAMEID/module/symbols.txt
    splits: config/GAMEID/module/splits.txt
    map: orig/GAMEID/files/module.MAP
    force_active: []
    ldscript_template: config/GAMEID/module/ldscript.tpl
    links: [module2]
```

Sources: [config/GAMEID/config.example.yml:99-136]()

### Asset Extraction

The `extract` section defines data to be extracted from the binary:

```yaml
extract:
  - symbol: SomeSymbol
    binary: Lib/SomeSymbol.bin
    header: Lib/SomeSymbol.inc
```

Sources: [config/GAMEID/config.example.yml:138-154]()

### Relocation Controls

The `block_relocations` and `add_relocations` sections control how the linker handles relocations:

```yaml
block_relocations:
  - target: .data:0x80130140
  - source: .text:0x80047160
    end: .text:0x800471A8

add_relocations:
  - source: .text:0x800473F4
    type: sda21
    target: mesWInsert
    addend: -1
```

Sources: [config/GAMEID/config.example.yml:156-177]()

## Symbols File (symbols.txt)

The symbols file contains definitions for all symbols in a module, one per line. It maps symbol names to memory addresses and includes metadata about each symbol.

### Basic Format

```
symbol_name = section:address; // [attributes]
```

For example:

```
__dt__13mDoExt_bckAnmFv = .text:0x800DD2EC; // type:function size:0x5C scope:global align:4
```

Sources: [docs/symbols.md:1-9]()

### Symbol Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `type` | Symbol type (`function`, `object`, or `label`) | `type:function` |
| `size` | Size of the symbol in bytes | `size:0x5C` |
| `scope` | Symbol visibility (`global`, `local`, or `weak`) | `scope:global` |
| `align` | Symbol alignment requirement | `align:4` |
| `data` | Data type for disassembly | `data:float` |
| `hidden` | Mark symbol as hidden | `hidden` |
| `force_active` | Prevent symbol from being deadstripped | `force_active` |
| `noreloc` | Prevent contents from being interpreted as addresses | `noreloc` |
| `noexport` | Exclude from `export_all` | `noexport` |
| `stripped` | Symbol that was stripped by the linker | `stripped` |

Sources: [docs/symbols.md:25-38]()

## Splits File (splits.txt)

The splits file defines how the binary is split into source files and sections. It maps memory sections to source files for decompilation.

### Basic Format

```yaml
path/to/file.cpp: [file attributes]
    section     [section attributes]
    ...
```

For example:

```yaml
path/to/file.cpp:
    .text       start:0x80047E5C end:0x8004875C
    .ctors      start:0x803A54C4 end:0x803A54C8
    .data       start:0x803B1B40 end:0x803B1B60
    .bss        start:0x803DF828 end:0x803DFA8C
    .bss        start:0x8040D4AC end:0x8040D4D8 common
```

Sources: [docs/splits.md:1-14]()

### File Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `comment` | Override `mw_comment_version` setting for this file | `comment:0` |
| `order` | Influence the resolved link order of objects | `order:1` |

Sources: [docs/splits.md:27-46]()

### Section Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `start` | Start address of the section | `start:0x80047E5C` |
| `end` | End address of the section | `end:0x8004875C` |
| `align` | Section alignment | `align:16` |
| `rename` | Alternative section name | `rename:.ctors$10` |
| `common` | Mark as Common BSS (only for `.bss`) | `common` |
| `skip` | Skip when writing the object file | `skip` |

Sources: [docs/splits.md:48-55]()

## Virtual File System (VFS) Paths

DTK Template uses a virtual file system that allows directly referencing files inside of containers.

```mermaid
flowchart TD
    subgraph "VFS Path Examples"
        A["Physical Filesystem Path"] --> B["orig/GAMEID/sys/main.dol"]
        C["Disc Image Path"] --> D["game.iso:sys/main.dol"]
        E["Archive Path"] --> F["archive.arc:file.bin"]
        G["Compressed File Path"] --> H["file.szs"] --> I["Automatic Decompression"]
        J["NLZSS Path"] --> K["file.bin:nlzss"] --> L["Manual Decompression"]
    end
```

**Diagram: Virtual File System Path Types**

All paths in the configuration files can utilize this VFS, enabling:
- Direct reference to files inside disc images (ISO, RVZ, WBFS)
- Direct reference to files in archives (.arc)
- Automatic decompression of Yaz0 (SZS) and Yay0 (SZP) files
- Manual decompression of NLZSS files using the `:nlzss` suffix

Sources: [config/GAMEID/config.example.yml:1-5]()

## Configuration Interaction Diagram

The following diagram shows how the different configuration files interact with each other and the build system:

```mermaid
graph TD
    subgraph "Configuration Files"
        A["config.yml"] --> B["ProjectConfig Object"]
        C["symbols.txt"] --> B
        D["splits.txt"] --> B
    end
    
    subgraph "Build System"
        B --> E["tools/project.py"]
        E --> F["build.ninja"]
        E --> G["objdiff.json"]
        E --> H["compile_commands.json"]
    end
    
    subgraph "Binary Files"
        I["main.dol"] --> B
        J["module.rel"] -.-> B
    end
    
    subgraph "Optional Inputs"
        K["main.MAP"] -.-> B
        L["ldscript.tpl"] -.-> E
    end
```

**Diagram: Configuration File Interactions**

Sources: [config/GAMEID/config.example.yml:1-178]()

## Special Considerations

### Comment Section Generation

The `mw_comment_version` setting in config.yml controls the generation of `.comment` sections in the split objects. This can be overridden for individual files in the splits file using the `comment:` attribute.

### Common BSS Handling

Common BSS sections require special handling due to a linker inflation bug. See [Common BSS](#7.2) for more information.

### Relocations

The `block_relocations` and `add_relocations` sections in config.yml allow controlling how the linker handles relocations. This is useful for fixing misdetected relocations or blocking problematic ones.

### Export Control

By default, all symbols are "exported" to prevent the linker from removing any symbols. This can be controlled globally with `export_all` in config.yml, and at the symbol level with the `noexport` attribute in symbols.txt.

---

# Page: Common BSS

# Common BSS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/common_bss.md](docs/common_bss.md)

</details>



## Purpose and Scope

This document explains Common BSS, a specific feature of the MetroWerks C/C++ Compiler (mwcc) that affects how uninitialized global variables are handled during compilation and linking. Understanding Common BSS is crucial for accurately reconstructing the memory layout in GameCube/Wii decompilation projects, particularly when working with the BSS section.

## What is Common BSS?

Common BSS is a specialized section within the BSS segment that contains uninitialized global variables marked as "common" symbols by the compiler. Unlike regular BSS symbols, common symbols are:

1. Deduplicated across translation units by the linker
2. Placed at the end of the BSS section 
3. Have special properties in the linking process

When using the `-common on` compiler flag, the MetroWerks compiler will generate global BSS symbols as common symbols, enabling a legacy feature that allows uninitialized global variables to be defined in header files without causing linker errors.

```mermaid
graph TD
    subgraph "Memory Layout"
        direction TB
        subgraph "BSS Section"
            A["Regular BSS Symbols"]
            B["Common BSS Symbols"]
        end
        A --> B
    end
    
    subgraph "Compilation Process"
        C[".c/.cpp Source Files"] --> |"mwcc -common on"| D["Object Files with Common Symbols"]
        D --> |"Linker"| E["Final Executable with Common BSS"]
    end
```

Sources: [docs/common_bss.md:1-15]()

## How Common BSS Works

### Common vs. Regular Global Symbols

When the compiler flag `-common on` is used, uninitialized global variables are treated differently:

| Feature | Common Symbol (-common on) | Regular Symbol (-common off) |
|---------|----------------------------|------------------------------|
| Definition | Can be defined in headers | Must be defined once, declared elsewhere |
| Multiple TUs | Deduplicated by linker | Causes duplicate symbol errors |
| Placement | End of BSS section | Normal BSS section |
| Deduplication | Automatic by linker | Not applicable |

For example, consider a header file that defines a global variable:

```c
// foo.h
int foo;
```

With `-common on`, any file that includes this header will define `foo` as a common symbol. The linker will deduplicate these, resulting in a single instance at the end of the BSS section.

With `-common off`, including this header in multiple files would result in duplicate symbol errors during linking.

Sources: [docs/common_bss.md:3-14]()

## Defining Common BSS in Decompilation Projects

In the DTK template system, you can mark BSS segments as common in the `splits.txt` file using the `common` attribute:

```
foo.cpp:
    .text       start:0x80047E5C end:0x8004875C
    .ctors      start:0x803A54C4 end:0x803A54C8
    .data       start:0x803B1B40 end:0x803B1B60
    .bss        start:0x803DF828 end:0x803DFA8C
    .bss        start:0x8040D4AC end:0x8040D4D8 common
```

Note that a single file can contain both regular BSS and common BSS sections. Properly identifying and marking common BSS is essential for accurate decompilation and to ensure correct linking order.

```mermaid
flowchart LR
    subgraph "Project Files"
        splits["splits.txt"]
    end
    
    subgraph "Build Process"
        config["Configuration"]
        build["Build System"]
    end
    
    subgraph "Linking Order"
        direction TB
        file1[".o files"]
        file2["More .o files"]
        reg_bss["Regular BSS Symbols"]
        com_bss["Common BSS Symbols"]
    end
    
    splits --> |"common attribute"| config
    config --> build
    build --> file1
    file1 --> file2
    file2 --> reg_bss
    reg_bss --> com_bss
```

Sources: [docs/common_bss.md:16-27]()

## Detecting Common BSS

Identifying common BSS can be challenging, especially when working with incomplete information. Here are several methods to detect common BSS:

### Using Map Files

When examining a map file, look for these patterns:

1. Symbols from files near the end of the link order appearing next to symbols from files near the beginning
2. Absence of section symbols for files after a certain point in the BSS section
3. Unusual ordering of symbols that doesn't match the expected link order

For example, in this map file excerpt:

```
00016e60 00000c 805069c0  1 .bss 	utilityU.a PSMainSide_CreaturePrm.cpp
00016e60 00000c 805069c0  4 @3464 	utilityU.a PSMainSide_CreaturePrm.cpp
00016e6c 000048 805069cc  4 saoVVOutput_direction___Q214JStudio_JStage14TAdaptor_light 	JSystem.a object-light.cpp
00016eb4 0000d0 80506a14  4 saoVVOutput___Q214JStudio_JStage14TAdaptor_actor 	JSystem.a object-actor.cpp
```

We can infer that `saoVVOutput_direction___Q214JStudio_JStage14TAdaptor_light` is likely in common BSS because:
- It comes from `JSystem.a`, typically early in the link order
- It appears after symbols from `utilityU.a`, typically late in the link order
- This juxtaposition indicates we're seeing the start of common BSS

### Without Map Files

Without a map file, detection is more difficult, but you can look for:

1. Symbols near the end of the BSS section that have references from code early in the text section
2. The inflation bug pattern (described below)
3. Symbols that appear out of the expected module order

Sources: [docs/common_bss.md:29-47]()

## The Inflation Bug

In older versions of the GameCube linker (versions ≤ 2.6), there's a notable bug when handling common symbols: the linker incorrectly calculates the size of the first common symbol in a translation unit (TU), inflating it to include the size of all common symbols in that TU.

```mermaid
graph TD
    subgraph "Normal Behavior"
        A1["Symbol A (12 bytes)"]
        B1["Symbol B (48 bytes)"]
        C1["Symbol C (64 bytes)"]
        A1 --> B1 --> C1
    end
    
    subgraph "With Inflation Bug"
        A2["Symbol A (124 bytes = 12+48+64)"]
        B2["Symbol B (48 bytes)"]
        C2["Symbol C (64 bytes)"]
        A2 --> B2 --> C2
    end
    
    style A2 stroke-width:2px
```

### Example

From the Pikmin 2 map file:

```
00017260 000188 80506dc0  4 mPadList__10JUTGamePad 	JSystem.a JUTGamePad.cpp
000173e8 000030 80506f48  4 mPadStatus__10JUTGamePad 	JSystem.a JUTGamePad.cpp
00017418 0000c0 80506f78  4 mPadButton__10JUTGamePad 	JSystem.a JUTGamePad.cpp
000174d8 000040 80507038  4 mPadMStick__10JUTGamePad 	JSystem.a JUTGamePad.cpp
00017518 000040 80507078  4 mPadSStick__10JUTGamePad 	JSystem.a JUTGamePad.cpp
00017558 00000c 805070b8  4 sPatternList__19JUTGamePadLongPress 	JSystem.a JUTGamePad.cpp
```

In this case, `mPadList__10JUTGamePad` is reported as 0x188 bytes, but its actual size is only 0xC bytes. The inflated size (0x188) includes all the common symbols from the same translation unit:
- 0x188 (inflated symbol size)
- 0x30 (mPadStatus__10JUTGamePad)
- 0xC0 (mPadButton__10JUTGamePad)
- 0x40 (mPadMStick__10JUTGamePad)
- 0x40 (mPadSStick__10JUTGamePad)
- 0xC (sPatternList__19JUTGamePadLongPress)

### Using The Inflation Bug for Detection

This bug can be useful for decompilation:

1. Identifying common BSS sections: If a BSS symbol is much larger than expected, it might be the first common symbol in a TU
2. Determining TU boundaries: By subtracting the sizes of subsequent symbols, you can determine which symbols belong to the same TU
3. Finding the true size of inflated symbols: The actual size can be calculated by subtracting all other common symbol sizes in the TU

To reproduce this behavior in your own build, the `.comment` section must be present in the object files. For more details on the `.comment` section, see [Comment Section](#7.3).

Sources: [docs/common_bss.md:49-69]()

## Practical Implications for Decompilation

Understanding Common BSS is important for several reasons:

1. **Accurate Memory Layout**: Correctly identifying common BSS ensures the proper memory layout in your decompiled code
2. **Preventing Duplicate Symbols**: Using the proper compiler flags prevents linker errors
3. **Correct Symbol Sizes**: Being aware of the inflation bug helps determine true symbol sizes
4. **Link Order**: Properly marking common BSS in splits.txt ensures correct link order

When working with DTK template projects:

1. Look for signs of common BSS in your target binary
2. Mark identified common BSS sections with the `common` attribute in splits.txt
3. Be aware of the inflation bug when analyzing map files
4. Use the appropriate `-common` flag setting when compiling

Sources: [docs/common_bss.md]()

---

# Page: Comment Section

# Comment Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/comment_section.md](docs/comment_section.md)

</details>



This document explains the `.comment` section that appears in object files compiled with CodeWarrior, its purpose, structure, and importance within the DTK decompilation framework. The `.comment` section contains metadata used by the linker to control symbol alignment and code stripping behaviors, which can significantly impact the accuracy of a decompilation project.

For information about Common BSS (which is closely related to some .comment section behaviors), see [Common BSS](#7.2).

## Purpose and Significance

The `.comment` section serves as a control mechanism that influences how the MetroWerks linker (`mwld`) processes object files during linking. Its presence or absence has specific effects on the build process:

| Behavior | With `.comment` section | Without `.comment` section |
|----------|-------------------------|----------------------------|
| Symbol alignment | Applied according to metadata | Not adjusted |
| Unused symbols | Can be removed (deadstripping) | Preserved within objects |
| Entire unused objects | Can be removed unless exported | Can be removed |
| Common BSS inflation bug | Reproduced | Partial behavior only |

The `.comment` section is particularly important for:
- Accurately reproducing the original binary's layout
- Ensuring proper handling of common BSS symbols
- Controlling which symbols are preserved during linking
- Preventing internal linker errors in newer CodeWarrior versions

Sources: [docs/comment_section.md:1-29]()

## Structure and Format

The `.comment` section follows a specific binary format with a header followed by symbol entries.

```mermaid
graph TD
    subgraph "Comment Section Structure"
        header["Header (0x2C bytes)"]
        symbols["Symbol Entries (8 bytes each)"]
        header --> symbols
    end

    subgraph "Header Fields"
        magic["Magic: 'CodeWarrior' (0x0-0xA)"]
        version["Version (0xB)"]
        compiler["Compiler Version (0xC-0xF)"]
        pool["Data Pooling Flag (0x10)"]
        float["Float Type (0x11)"]
        processor["Processor Type (0x12-0x13)"]
        marker["Entry Marker (0x14)"]
        quirks["Quirk Flags (0x15)"]
        padding["Padding (0x16-0x2B)"]
    end

    subgraph "Symbol Entry Fields"
        alignment["Alignment (4 bytes)"]
        visibility["Visibility Flags (1 byte)"]
        active["Active Flags (1 byte)"]
        sym_padding["Padding (2 bytes)"]
    end
```

### Header Format

The header is 0x2C (44) bytes and contains compiler and build configuration information:

| Offset | Size | Description | Values |
|--------|------|-------------|--------|
| 0x0 | 11 bytes | Magic | "CodeWarrior" |
| 0xB | 1 byte | Version | 8 (CW 1.0+), 10 (CW 1.3.2+), 11/12 (CW 2.7+), 14/15 (CW 3.0a3+) |
| 0xC | 4 bytes | Compiler version | Major, minor, patch, unknown (always 1) |
| 0x10 | 1 byte | Data pooling | 0 (disabled), 1 (enabled) |
| 0x11 | 1 byte | Float type | 0 (disabled), 1 (software), 2 (hardware) |
| 0x12 | 2 bytes | Processor type | 0x0016 (Gekko) |
| 0x14 | 1 byte | Entry marker | 0x2C (constant) |
| 0x15 | 1 byte | Quirk flags | Bitmask (see below) |
| 0x16 | 22 bytes | Padding | Zeroes |

**Quirk Flags (at offset 0x15):**
- 0x01: "Incompatible return small structs"
- 0x02: "Incompatible SFPE double params"
- 0x04: "Unsafe global reg vars"

Sources: [docs/comment_section.md:31-82]()

### Symbol Entries

Following the header, there is one 8-byte entry per ELF symbol (including the null symbol):

| Offset | Size | Description | Notable Values |
|--------|------|-------------|----------------|
| 0x0 | 4 bytes | Alignment | Power-of-2 alignment value |
| 0x4 | 1 byte | Visibility flags | 0x00 (default), 0x0D (weak), 0x0E (also weak?) |
| 0x5 | 1 byte | Active flags | 0x00 (default), 0x08 (force active/export), 0x10/0x20 (unknown) |
| 0x6 | 2 bytes | Padding | Zeroes |

Sources: [docs/comment_section.md:83-112]()

## Impact on Build Process

The `.comment` section affects how the DTK build system processes objects during linking, particularly in how it handles symbols and sections.

```mermaid
flowchart LR
    subgraph "Build Process"
        direction LR
        source["Source Code"] --> mwcc["MetroWerks Compiler (mwcc)"]
        mwcc --> obj["Object Files"]
        obj --> mwld["MetroWerks Linker (mwld)"]
        mwld --> executable["Executable (DOL/REL)"]
    end

    subgraph "With .comment section"
        direction TB
        obj_comment["Object with .comment"] --> alignment["Symbol alignment applied"]
        alignment --> deadstrip["Unused symbols removed"]
        deadstrip --> export["Force active symbols preserved"]
        export --> linked["Linked executable"]
    end

    subgraph "Without .comment section"
        direction TB
        obj_nocomment["Object without .comment"] --> no_alignment["No alignment adjustment"]
        no_alignment --> no_deadstrip["Symbols preserved within objects"]
        no_deadstrip --> whole_removal["Entire unused objects may be removed"]
        whole_removal --> linked_no["Linked executable"]
    end
```

### Key Effects on Decompilation

1. **Symbol Preservation and Removal:**
   - With `.comment`: The linker can remove individual unused symbols (deadstripping)
   - Without `.comment`: Symbols within an object are preserved, but entire unused objects may still be removed

2. **Alignment Control:**
   - With `.comment`: Symbols are aligned according to metadata in the section
   - Without `.comment`: No alignment adjustment occurs

3. **Export Control:**
   - Setting the "force active" flag (0x08) in the Active flags field prevents symbols from being deadstripped
   - Can be used to preserve entire sections or individual symbols

Sources: [docs/comment_section.md:16-29]()

## Common BSS and the Comment Section

The `.comment` section is required to fully reproduce the common BSS inflation bug, which is a known issue in the CodeWarrior linker. This bug causes the linker to inflate the size of the first common BSS symbol in a translation unit.

Key interactions:
- Without the `.comment` section, the linker won't move any data around despite the inflation
- In newer linker versions, using common BSS without a valid `.comment` section causes internal linker errors
- When decomp-toolkit generates the `.comment` section, it marks all global symbols as "exported" to prevent unintended deadstripping

For more details on the common BSS inflation bug, see [Common BSS](#7.2).

Sources: [docs/comment_section.md:22-29]()

## Practical Application in DTK

In the DTK framework, the `.comment` section can be configured through the project configuration:

1. The `mw_comment_version` parameter in the config file controls the version field

2. The decomp-toolkit handles the generation of the `.comment` section when needed:
   - It marks global symbols as exported to prevent deadstripping
   - This behavior is particularly important for accurate reproduction of the original binary

3. When splitting a program into objects, DTK works from the final post-aligned, post-stripped result:
   - In this case, you typically don't want the linker to make any further changes
   - Many decompilation projects rely on this behavior unintentionally since their generated objects (e.g., from `powerpc-eabi-as`) don't contain a `.comment` section

Sources: [docs/comment_section.md:19-29]()

## Technical Reference

### Force Active Flag Usage

The force active flag (0x08) in the Active flags field serves multiple purposes:

- When applied to individual symbols: Prevents them from being removed during deadstripping
- When applied to section symbols: Preserves the entire section as-is
- Used by the compiler (`mwcc`) automatically when data pooling is triggered (indicated by symbols like `...data.0`)
- Can be manually set using `#pragma force_active on` or `__declspec(export)` in source code

This is particularly useful for preserving sections with hard-coded section-relative offsets that would break if the linker modified them.

Sources: [docs/comment_section.md:99-107]()

### Known Version Values

The version byte at offset 0xB in the header has been observed with the following values across CodeWarrior versions:

| Value | CodeWarrior Version |
|-------|---------------------|
| 0x08 (8) | CodeWarrior for GameCube 1.0+ |
| 0x0A (10) | CodeWarrior for GameCube 1.3.2+ |
| 0x0B (11), 0x0C (12) | CodeWarrior for GameCube 2.7+ |
| 0x0E (14), 0x0F (15) | CodeWarrior for GameCube 3.0a3+ |

Sources: [docs/comment_section.md:43-48]()

## Summary

The `.comment` section plays a crucial role in the accurate reproduction of GameCube/Wii binaries during the decompilation process. Understanding its structure and effects on the build process helps ensure that decompiled code matches the original binary's layout and behavior. The DTK template provides mechanisms to handle this section appropriately based on project requirements.

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dependencies.md](docs/dependencies.md)

</details>



This page documents the external dependencies required for setting up and running a decompilation project using the DTK Template. It covers the core dependencies needed across all platforms (Windows, macOS, and Linux), as well as platform-specific requirements and installation instructions.

For information about the build process that uses these dependencies, see [Build Process](#2.3).

## Core Dependencies

All decompilation projects based on the DTK Template require the following core dependencies regardless of platform:

- **Python 3.x**: Used to run the configuration scripts and build tools
- **Ninja**: The build system used to compile and link the project

These core dependencies form the foundation of the build pipeline and are essential for any decompilation project.

```mermaid
graph TD
    subgraph "Core Dependencies"
        python["Python 3.x"]
        ninja["Ninja Build System"]
    end
    
    subgraph "Core Build Process"
        configure["configure.py"]
        project["tools/project.py"]
        build["build.ninja"]
    end
    
    python --> configure
    python --> project
    ninja --> build
    configure --> project
    project --> build
```

Sources: [docs/dependencies.md:10-13]()

## Platform-Specific Dependencies

### Windows Dependencies

On Windows, it's highly recommended to use native tooling rather than WSL or msys2. This is because tools like objdiff cannot properly receive filesystem notifications when running under WSL.

- **Python 3.x**: Either from python.org or the Windows Store
- **Ninja**: Can be downloaded directly or installed via pip

```mermaid
graph TD
    subgraph "Windows Dependencies"
        python["Python 3.x"]
        ninja["Ninja"]
    end
    
    subgraph "Installation Methods"
        python_org["python.org download"]
        windows_store["Windows Store"]
        pip["pip install ninja"]
        ninja_release["GitHub releases"]
    end
    
    python_org --> python
    windows_store --> python
    pip --> ninja
    ninja_release --> ninja
```

Sources: [docs/dependencies.md:4-13]()

### macOS Dependencies

macOS requires additional dependencies to run Windows binaries that are part of the compilation toolchain:

- **Ninja**: Installed via Homebrew
- **Wine Crossover**: A compatibility layer to run Windows applications

Note that after macOS system upgrades, Wine Crossover may need to be unquarantined using the xattr command.

```mermaid
graph TD
    subgraph "macOS Dependencies"
        ninja["Ninja"]
        wine["Wine Crossover"]
    end
    
    subgraph "Installation"
        brew_ninja["brew install ninja"]
        brew_wine["brew install --cask --no-quarantine gcenx/wine/wine-crossover"]
        unquarantine["sudo xattr -rd com.apple.quarantine '/Applications/Wine Crossover.app'"]
    end
    
    brew_ninja --> ninja
    brew_wine --> wine
    unquarantine --> wine
```

Sources: [docs/dependencies.md:15-34]()

### Linux Dependencies

Linux systems require:

- **Ninja**: Available through package managers
- **Wine** (for non-x86/x86_64 platforms): Used to run Windows binaries
- **Wibo** (for x86/x86_64 platforms): A minimal Windows binary wrapper that's automatically downloaded

```mermaid
graph TD
    subgraph "Linux Dependencies"
        ninja["Ninja"]
        
        subgraph "Architecture-specific"
            wine["Wine (non-x86/x86_64)"]
            wibo["Wibo (x86/x86_64)"]
        end
    end
    
    package_manager["Package Manager"] --> ninja
    package_manager --> wine
    download_tool["tools/download_tool.py"] --> wibo
```

Sources: [docs/dependencies.md:36-42]()

## Dependency Management

The DTK Template includes automatic dependency management through the `download_tool.py` script, which handles fetching required tools for the build process.

```mermaid
graph TD
    subgraph "Dependency Management"
        download_tool["tools/download_tool.py"]
        configure["configure.py"]
    end
    
    subgraph "Downloaded Tools"
        compiler_tools["Compiler Tools"]
        wibo["Wibo (Linux x86/x86_64)"]
        other_tools["Other Build Tools"]
    end
    
    download_tool --> compiler_tools
    download_tool --> wibo
    download_tool --> other_tools
    configure --> download_tool
```

Sources: [docs/dependencies.md:40-41]()

## Integration with Build System

The dependencies integrate with the build system in the following way:

```mermaid
graph LR
    subgraph "Dependencies"
        python["Python 3.x"]
        ninja["Ninja Build System"]
        platform_tools["Platform-specific Tools"]
    end
    
    subgraph "Build Process Components"
        configure["configure.py"]
        project["tools/project.py"]
        build_files["build.ninja"]
        downloaded_tools["Downloaded Build Tools"]
    end
    
    python --> configure
    python --> project
    configure --> project
    project --> build_files
    ninja --> build_files
    download_tool["tools/download_tool.py"] --> downloaded_tools
    platform_tools --> download_tool
    downloaded_tools --> build_files
```

During the build process:

1. Python runs the configuration scripts
2. `download_tool.py` fetches necessary build tools
3. The Ninja build system uses the generated build files and downloaded tools to compile and link the project

## Dependency Installation Table

| Platform | Core Dependencies | Installation Command |
|----------|-------------------|----------------------|
| Windows  | Python 3.x | Download from python.org or Windows Store |
|          | Ninja | `pip install ninja` or download from GitHub |
| macOS    | Ninja | `brew install ninja` |
|          | Wine Crossover | `brew install --cask --no-quarantine gcenx/wine/wine-crossover` |
| Linux    | Ninja | Install via package manager |
|          | Wine (non-x86/x86_64) | Install via package manager |
|          | Wibo (x86/x86_64) | Automatically downloaded |

Sources: [docs/dependencies.md]()

## Troubleshooting Dependencies

### macOS Wine Quarantine Issues

After macOS system upgrades, if the system complains about Wine Crossover being unverified, run:

```bash
sudo xattr -rd com.apple.quarantine '/Applications/Wine Crossover.app'
```

### Windows WSL Limitations

When using WSL on Windows, the objdiff tool cannot receive filesystem notifications for automatic rebuilds. For optimal experience, use native Windows tooling instead.

Sources: [docs/dependencies.md:7-8](), [docs/dependencies.md:30-34]()