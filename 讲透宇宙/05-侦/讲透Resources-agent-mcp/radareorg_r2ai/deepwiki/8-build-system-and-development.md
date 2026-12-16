<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 8 Build System and Development · fetched 2026-11-16 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [VERSION](VERSION)
- [autogen.sh](autogen.sh)
- [prompts/README.md](prompts/README.md)
- [src/meson.build](src/meson.build)

</details>



This document covers the build system, compilation process, CI/CD pipeline, packaging, and development workflows for r2ai. It explains how to compile r2ai from source, understand the dependency resolution mechanisms, and contribute to the project.

For runtime configuration and usage, see [Configuration](#2.2). For plugin architecture details, see [Plugin Architecture and State Management](#3.1).

---

## Build Systems Overview

r2ai supports two build systems that provide different trade-offs between simplicity and cross-platform robustness:

| Build System | Primary Use Case | Platform Support | Configuration |
|--------------|------------------|------------------|---------------|
| **Make** | Quick builds, Unix development | Linux, macOS | [Makefile:1-7](), [src/Makefile:1-102]() |
| **Meson** | Cross-platform, Windows support | Linux, macOS, Windows | [src/meson.build:1-93]() |

Both build systems produce identical outputs: a shared library plugin (`r2ai.so`/`r2ai.dylib`/`r2ai.dll`) and a standalone executable (`r2ai`).

### Build System Architecture

```mermaid
graph TD
    subgraph "Make Build System"
        ["Makefile:1-7"] -- "calls" --> ["src/Makefile:1-102"]
        ["src/Makefile:1-102"] -- "uses" --> PkgConfig["pkg-config r_core"]
        ["src/Makefile:1-102"] -- "builds" --> SharedLib["r2ai.so/dylib"]
        ["src/Makefile:1-102"] -- "builds" --> Executable["r2ai executable"]
    end
    
    subgraph "Meson Build System"
        ["src/meson.build:1-93"] -- "defines" --> Project["project('r2ai')"]
        ["src/meson.build:1-93"] -- "resolves" --> Deps["r2_deps (r_core, r_util, etc)"]
        ["src/meson.build:1-93"] -- "targets" --> SharedLibM["shared_library('r2ai')"]
        ["src/meson.build:1-93"] -- "targets" --> ExecutableM["executable('r2ai')"]
    end
    
    subgraph "Common Dependencies"
        R2Core["r_core"]
        R2Util["r_util"]
        R2Cons["r_cons"]
        R2Config["r_config"]
        R2Socket["r_socket"]
    end
    
    PkgConfig --> R2Core
    Deps --> R2Core
```

**Sources:** [Makefile:1-7](), [src/Makefile:1-102](), [src/meson.build:1-93]()

---

## Dependency Resolution

r2ai requires several radare2 libraries and system dependencies. The build system must locate these dependencies before compilation can proceed.

### Meson-based Dependency Discovery

Meson implements a multi-stage discovery process to handle various installation scenarios, especially on Windows where `pkg-config` may be unavailable:

1. **pkg-config**: First attempts to find `r_core` via `dependency('r_core', method: 'pkg-config')` [src/meson.build:13-13]().
2. **Manual Prefix Search**: If `pkg-config` fails, it searches within the path provided by `-Dr2_prefix` [src/meson.build:7-7]().
3. **Fallback Paths**: It iterates through common subdirectories like `lib`, `lib64`, `radare2/lib`, and `include/radare2` [src/meson.build:15-28]().
4. **Library Validation**: It filters include directories to ensure they exist using `fs.is_dir(d)` [src/meson.build:32-38]().

The build system specifically iterates through the following core radare2 modules: `r_core`, `r_util`, `r_cons`, `r_config`, and `r_socket` [src/meson.build:42-42]().

**Sources:** [src/meson.build:7-60]()

### Required and Optional Dependencies

| Dependency | Status | Purpose | Discovery |
|------------|--------|---------|-----------|
| `r_core` | Required | Core radare2 API | [src/meson.build:56-58]() |
| `r_util` | Required | Utility functions | [src/meson.build:42-60]() |
| `r_cons` | Required | Console I/O | [src/meson.build:42-60]() |
| `r_config` | Required | Configuration system | [src/meson.build:42-60]() |
| `r_socket` | Required | Network operations | [src/meson.build:42-60]() |
| `m` (libm) | Optional | Math functions | [src/meson.build:62-62]() |

**Sources:** [src/meson.build:42-62]()

---

## Compilation Process

The compilation process transforms source files into the final plugin library and executable through a pipeline defined in `src/meson.build` or `src/Makefile`.

### Source File Organization

The primary source files involved in the build include:
- **Core Logic**: `r2ai.c`, `auto.c`, `tools.c`, `query.c` [src/meson.build:64-81]()
- **Providers**: `anthropic.c`, `openai.c`, `gemini.c` [src/meson.build:64-81]()
- **Infrastructure**: `http.c`, `json.c`, `messages.c`, `vdb.c` [src/meson.build:64-81]()

### Build Targets

```mermaid
graph TD
    subgraph "Source Files [src/meson.build:64-81]"
        Srcs["anthropic.c, auto.c, apikeys.c,<br/>gemini.c, http.c, json.c,<br/>wizard.c, llm.c, markdown.c,<br/>messages.c, openai.c, query.c,<br/>r2ai.c, rawtools.c, tools.c, vdb.c"]
    end
    
    subgraph "Compilation"
        CC["cc = meson.get_compiler('c') [src/meson.build:6]"]
        Deps["common_deps [src/meson.build:62]"]
    end
    
    Srcs --> CC
    Deps --> CC
    
    CC --> SharedLib["shared_library('r2ai') [src/meson.build:83]"]
    CC --> Standalone["executable('r2ai', 'main.c') [src/meson.build:88]"]
```

**Sources:** [src/meson.build:6-92]()

---

## CI/CD Pipeline

The GitHub Actions workflow (`ci.yml`) provides automated builds and release management across multiple platforms.

### Build Matrix Configuration

The CI environment runs on a matrix of operating systems and build systems:
- **OS**: `ubuntu-24.04`, `macos-latest`, `windows-latest` [.github/workflows/ci.yml:21-21]()
- **Build Systems**: `make`, `meson` [.github/workflows/ci.yml:22-22]()
- **Exclusions**: `make` is excluded on Windows [.github/workflows/ci.yml:23-25]()

### Workflow Stages

1. **Setup**: Installs Meson/Ninja if required [.github/workflows/ci.yml:31-35]().
2. **Radare2 Installation**: 
   - **Linux**: Downloads and installs `.deb` packages for version `6.0.4` [.github/workflows/ci.yml:37-43]().
   - **macOS**: Clones and installs from source [.github/workflows/ci.yml:45-50]().
   - **Windows**: Downloads and extracts the zip release to `C:\radare2` [.github/workflows/ci.yml:52-68]().
3. **Build**: Executes `make -C src` or `meson compile -C build` [.github/workflows/ci.yml:70-89]().
4. **Artifact Generation**: On tags, it collects `r2ai.dll`, `r2ai.so`, `r2ai.dylib`, and `decai.r2.js` into zip archives [.github/workflows/ci.yml:91-106]().
5. **Release**: Creates a GitHub Release and attaches the artifacts [.github/workflows/ci.yml:121-155]().

**Sources:** [.github/workflows/ci.yml:1-155]()

---

## Packaging and Distribution

### Installation Methods

The recommended installation is via `r2pm`:
- `r2pm -Uci r2ai`: Installs the native plugin [README.md:64-64]().
- `r2pm -Uci decai`: Installs the JavaScript-based decompiler plugin [README.md:65-65]().

### Manual Installation Targets

The `Makefile` in `src/` provides several targets:
- `user-install`: Installs the plugin to the user's radare2 directory [src/Makefile:1-1]().
- `install`: System-wide installation [src/Makefile:1-1]().
- `uninstall`: Removes the installed components [src/Makefile:1-1]().

**Sources:** [README.md:59-66](), [src/Makefile:1-4]()

---

## Project Structure and Source Organization

The repository is organized into distinct components for the native C plugin and the JavaScript decompiler.

### Directory Structure

| Path | Purpose |
|------|---------|
| `src/` | Native C implementation of the r2ai plugin |
| `decai/` | JavaScript implementation of the decompiler plugin [README.md:23-23]() |
| `prompts/` | Predefined prompt templates in `.r2ai` format [prompts/README.md:1-7]() |
| `.github/workflows/` | CI/CD pipeline definitions [.github/workflows/ci.yml:1-1]() |

### Key Source Files (Native)

- `r2ai.c`: Main plugin entry and command registration [src/meson.build:77-77]().
- `auto.c`: Implementation of the ReAct agent / Auto mode [src/meson.build:66-66]().
- `llm.c`: LLM provider orchestration [src/meson.build:72-72]().
- `vdb.c`: Vector database and RAG implementation [src/meson.build:80-80]().

**Sources:** [README.md:18-32](), [src/meson.build:64-81](), [prompts/README.md:1-7]()

---

## Development Utilities

### autogen.sh
The `autogen.sh` script is used to synchronize versions and constants across different parts of the project, including `decai/src/constants.ts`, `src/r2ai.h`, and `VERSION` [autogen.sh:1-7]().

### Prompt Templates
Prompts are stored in `.r2ai` files using a `Key: Value` format [prompts/README.md:7-7](). They support:
- **Variable Substitution**: `${VAR}` for env vars and `$(cmd)` for r2 command output [prompts/README.md:25-27]().
- **Conditionals**: `If-Empty` and `If-Command` for dynamic logic [prompts/README.md:35-38]().

**Sources:** [autogen.sh:1-7](), [prompts/README.md:1-43]()

---

