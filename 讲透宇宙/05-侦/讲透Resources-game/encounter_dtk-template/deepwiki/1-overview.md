<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/dtk-template · page 1 Overview · fetched 2026-11-16 -->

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

