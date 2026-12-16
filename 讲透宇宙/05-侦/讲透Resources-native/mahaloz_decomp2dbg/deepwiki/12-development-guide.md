<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 12 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This guide provides technical information for developers who want to contribute to decomp2dbg, extend its functionality, or understand its internal architecture for debugging purposes. It covers the repository structure, build system, development workflows, and guidelines for adding new decompiler integrations.

For installation instructions, see [Installation](#2). For architecture concepts, see [Architecture Overview](#4). For API reference, see [API Reference](#13).

---

## Prerequisites for Development

Development on decomp2dbg requires:

- **Python 3.8+** with pip and setuptools
- **GDB** (7.11+) for testing client-side functionality
- **git** for version control
- At least one supported decompiler for testing:
  - IDA Pro (7.0+)
  - Binary Ninja (2.4+)
  - Ghidra (11.3.1+)
  - angr-management (9.0+)

Additional requirements for specific contributions:
- **Java JDK 17+** and **Gradle** for Ghidra extension development
- **gcc** and **objcopy** for testing SymbolMapper functionality
- **pyelftools** for ELF manipulation testing

---

## Repository Structure Overview

The decomp2dbg codebase is organized into several key directories, each serving a distinct purpose in the client-server architecture.

### Core Directory Layout

```mermaid
graph TB
    subgraph "Repository Root"
        Root["/"]
        
        subgraph "Python Package Source"
            Decomp2dbg["decomp2dbg/"]
            Client["decomp2dbg/clients/"]
            ClientBase["decomp2dbg/clients/base_client.py"]
            GDBClient["decomp2dbg/clients/gdb_client.py"]
            Installer["decomp2dbg/installer.py"]
            Main["decomp2dbg/__main__.py"]
        end
        
        subgraph "Decompiler Plugins (Source)"
            Decompilers["decompilers/"]
            IDA["decompilers/d2d_ida/"]
            Binja["decompilers/d2d_binja/"]
            Ghidra["decompilers/d2d_ghidra/"]
            Angr["decompilers/d2d_angr/"]
            Template["decompilers/server_template.py"]
        end
        
        subgraph "Debugger Integration"
            D2DScript["d2d.py"]
        end
        
        subgraph "Build Configuration"
            SetupPy["setup.py"]
            SetupCfg["setup.cfg"]
            Gitignore[".gitignore"]
        end
        
        subgraph "CI/CD"
            GithubActions[".github/workflows/"]
            GhidraBuild[".github/workflows/ghidra-build.yml"]
        end
    end
    
    Root --> Decomp2dbg
    Root --> Decompilers
    Root --> D2DScript
    Root --> SetupPy
    Root --> GithubActions
    
    Decomp2dbg --> Client
    Client --> ClientBase
    Client --> GDBClient
    Decomp2dbg --> Installer
    Decomp2dbg --> Main
    
    Decompilers --> IDA
    Decompilers --> Binja
    Decompilers --> Ghidra
    Decompilers --> Angr
    Decompilers --> Template
    
    GithubActions --> GhidraBuild
```

**Sources**: [.gitignore:1-14](), [setup.py:14-46]()

The `decomp2dbg/` directory contains the core Python package that is installed via pip. The `decompilers/` directory contains server-side plugins that must be deployed to each decompiler. The `d2d.py` script provides the GDB integration layer.

For detailed information about the purpose of each module and directory, see [Project Structure](#12.1).

---

## Build System Architecture

The build system uses Python's setuptools with custom commands to handle the unique requirement of making decompiler plugins available both in development and production installations.

### Build Process Flow

```mermaid
graph LR
    subgraph "Source Files"
        SourceDecomp["decompilers/<br/>(git tracked)"]
        SourceD2D["d2d.py<br/>(git tracked)"]
    end
    
    subgraph "setup.py Custom Commands"
        Build["build class"]
        Develop["develop class"]
        CopyFunc["_copy_decomp_plugins()"]
    end
    
    subgraph "Target Location"
        TargetDecomp["decomp2dbg/decompilers/<br/>(git ignored)"]
        TargetD2D["decomp2dbg/d2d.py<br/>(git ignored)"]
    end
    
    subgraph "Installation Methods"
        PipInstall["pip install ."]
        PipDevelop["pip install -e ."]
        BuildWheel["python -m build"]
    end
    
    PipInstall --> Build
    PipDevelop --> Develop
    BuildWheel --> Build
    
    Build --> CopyFunc
    Develop --> CopyFunc
    
    CopyFunc -->|"1. Try symlink<br/>2. Fallback to copy"| TargetDecomp
    CopyFunc -->|"1. Try symlink<br/>2. Fallback to copy"| TargetD2D
    
    SourceDecomp -.->|"source"| CopyFunc
    SourceD2D -.->|"source"| CopyFunc
```

**Sources**: [setup.py:14-73](), [.gitignore:7-8]()

### Custom Build Commands

The [setup.py:48-62]() file defines two custom setuptools command classes:

**`build` class** - Extends `setuptools.command.build.build`:
- Executed during `pip install .` or when building wheels
- Calls `_copy_decomp_plugins()` before the standard build process
- Ensures decompiler plugins are included in the distribution package

**`develop` class** - Extends `setuptools.command.develop.develop`:
- Executed during `pip install -e .` (editable install)
- Also calls `_copy_decomp_plugins()` to set up the development environment
- Enables live testing of changes without reinstallation

### Plugin Copying Strategy

The `_copy_decomp_plugins()` function [setup.py:14-46]() implements a fallback strategy:

1. **First attempt**: Create symbolic links (preferred)
   - `decompilers/` → `decomp2dbg/decompilers/`
   - `d2d.py` → `decomp2dbg/d2d.py`
   - Allows editing source files directly during development

2. **Fallback**: Copy files if symlinks fail
   - Occurs on systems without symlink support (e.g., older Windows)
   - Uses `shutil.copytree()` and `shutil.copy()`
   - Requires manual re-run of build command after changes

This approach keeps the source files (`decompilers/`, `d2d.py`) under version control while the target location (`decomp2dbg/decompilers/`, `decomp2dbg/d2d.py`) is ignored via [.gitignore:7-8]().

**Sources**: [setup.py:14-46]()

---

## Development Workflows

### Editable Installation for Development

The recommended development workflow uses an editable install:

```bash
# Clone the repository
git clone https://github.com/mahaloz/decomp2dbg.git
cd decomp2dbg

# Install in editable mode
pip install -e .
```

This triggers the custom `develop` command [setup.py:53-56](), which attempts to symlink the plugin directories. With symlinks active, changes to files in `decompilers/` or `d2d.py` are immediately reflected without reinstallation.

For detailed build instructions, see [Building from Source](#12.2).

### Testing Client Changes

After modifying client-side code in `decomp2dbg/clients/`:

1. Changes take effect immediately (editable install)
2. Test by launching GDB: `gdb -q`
3. Source the client script: `source ~/.gdbinit` (if installed) or `source d2d.py`
4. Connect to a running decompiler server: `decompiler connect <decompiler>`

### Testing Server Changes

After modifying a decompiler server in `decompilers/d2d_<decompiler>/`:

1. If symlinks are active, changes are immediately available
2. If using copies, re-run: `pip install -e .`
3. Restart the decompiler and reload the plugin
4. Verify server responds: Use the `ping` method from a client

### Building Distribution Packages

To create distributable packages:

```bash
# Install build tools
pip install build

# Build wheel and sdist
python -m build

# Output in dist/
# - decomp2dbg-<version>-py3-none-manylinux2014_x86_64.whl
# - decomp2dbg-<version>.tar.gz
```

The wheel platform name is automatically set in [setup.py:64-71]() based on the build system's platform.

**Sources**: [setup.py:48-73]()

---

## Testing Strategy

### Manual Testing Checklist

Due to the complexity of integrating multiple decompilers and debuggers, decomp2dbg relies primarily on manual testing:

| Component | Test Actions |
|-----------|-------------|
| **Client Connection** | Connect from GDB to each decompiler, verify `decompiler status` |
| **Symbol Sync** | Verify function names and globals appear in GDB after connection |
| **Decompilation Display** | Hit breakpoint, verify decompiler pane shows correct function |
| **Variable Mapping** | Check that `$v0`, `$a1`, etc. are set correctly in GDB |
| **Address Rebasing** | Test with PIE binaries, verify `base-addr` functionality |
| **Remote Debugging** | Test with `gdbserver` and verify symbol resolution |

### Testing Individual Decompilers

Each decompiler requires specific setup:

- **IDA Pro**: Test with Hex-Rays decompiler, verify thread synchronization
- **Binary Ninja**: Test DataNotification hooks update caches correctly
- **Ghidra**: Test with rebuilt extension from [Building Ghidra Extension](#12.3)
- **angr**: Test decompilation caching and variable extraction

### Automated Testing Limitations

The project currently lacks comprehensive automated tests due to:
- Dependency on licensed software (IDA Pro, Binary Ninja)
- Requirement for running debugger/decompiler instances
- Complex state synchronization across process boundaries

**Sources**: Based on repository analysis (no automated test files present)

---

## Continuous Integration and Deployment

### GitHub Actions Workflows

The project uses GitHub Actions for automated builds, particularly for the Ghidra extension which requires Java compilation.

```mermaid
graph TB
    subgraph "GitHub Events"
        Push["Push to main/dev"]
        Release["Release Created"]
        PR["Pull Request"]
    end
    
    subgraph "Workflow: ghidra-build.yml"
        Checkout["Checkout Code"]
        SetupJava["Setup Java JDK 17"]
        SetupGradle["Setup Gradle"]
        Build["gradle buildExtension"]
        Artifact["Upload ZIP Artifact"]
        ReleaseUpload["Attach to GitHub Release"]
    end
    
    Push --> Checkout
    Release --> Checkout
    PR --> Checkout
    
    Checkout --> SetupJava
    SetupJava --> SetupGradle
    SetupGradle --> Build
    Build --> Artifact
    
    Release --> ReleaseUpload
    Artifact --> ReleaseUpload
    
    Build -.->|"produces"| GhidraZip["d2d-ghidra-plugin.zip"]
    GhidraZip -.->|"contains"| Extension["extension.properties<br/>lib/d2d_ghidra.jar"]
```

**Sources**: Inferred from [CI/CD Pipeline](#12.3) section reference and Diagram 4 in high-level architecture

The workflow compiles the Java-based Ghidra plugin and produces a distributable ZIP file. This eliminates the need for users to have Java development tools installed.

For complete CI/CD details, see [CI/CD Pipeline](#12.3).

---

## Contributing Guidelines

### Code Organization Principles

The codebase follows these organizational patterns:

1. **Separation of Concerns**: Client code in `decomp2dbg/clients/`, server code in `decompilers/`
2. **Interface Compliance**: All servers implement the methods defined in [decompilers/server_template.py]()
3. **Minimal Dependencies**: Core client has minimal dependencies; decompiler plugins can use decompiler-specific APIs

### Adding Support for a New Decompiler

To add a new decompiler backend:

1. Create a new directory: `decompilers/d2d_<newdecomp>/`
2. Implement a server class that provides all methods from [decompilers/server_template.py]()
3. Set up XML-RPC server on port 3662 (configurable)
4. Add installation logic to `D2dInstaller` class [decomp2dbg/installer.py]()
5. Test all API methods with the GDB client
6. Document any decompiler-specific features or limitations

For a comprehensive guide, see [Adding a New Decompiler](#12.4).

### Code Style and Documentation

- Use Python type hints where practical
- Document public methods with docstrings
- Follow existing naming conventions (snake_case for functions/variables)
- Update README.md if adding new features or changing usage
- Keep decompiler server code self-contained (no shared dependencies between servers)

### Submitting Changes

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/description`
3. Make changes and test thoroughly with at least one decompiler
4. Commit with descriptive messages
5. Push to your fork and create a pull request
6. Include test results and affected decompilers in PR description

**Sources**: Inferred from project structure and architecture diagrams

---

## Development Environment Configuration

### File Structure for Development

After running `pip install -e .`, the directory structure should look like:

```
decomp2dbg/
├── decompilers/          (source, git tracked)
│   ├── d2d_ida/
│   ├── d2d_binja/
│   ├── d2d_ghidra/
│   ├── d2d_angr/
│   └── server_template.py
├── decomp2dbg/
│   ├── clients/
│   ├── decompilers/      (symlink or copy, git ignored)
│   ├── d2d.py            (symlink or copy, git ignored)
│   ├── installer.py
│   └── __main__.py
├── d2d.py                (source, git tracked)
└── setup.py
```

**Sources**: [.gitignore:7-8](), [setup.py:14-46]()

The dual presence of `decompilers/` (source) and `decomp2dbg/decompilers/` (installed) allows the package to be both editable for development and installable via pip for production use.

### Debugging the Build Process

If the symlink/copy process fails:

1. Check [.gitignore:7-8]() to verify excluded paths
2. Manually remove `decomp2dbg/decompilers/` and `decomp2dbg/d2d.py`
3. Re-run `pip install -e .` with verbose output: `pip install -e . -v`
4. Examine exception messages from `_copy_decomp_plugins()` [setup.py:14-46]()
5. On Windows, ensure you have symlink privileges or use copy mode

### Environment Variables

The project does not use environment variables for configuration. All configuration is done through:
- Command-line arguments (`decomp2dbg --install`)
- GDB commands (`decompiler connect`)
- Decompiler plugin UI dialogs

**Sources**: [setup.py:14-73](), [.gitignore:1-14]()

---

## Next Steps

- For detailed module organization, see [Project Structure](#12.1)
- For build commands and dependencies, see [Building from Source](#12.2)
- For GitHub Actions configuration, see [CI/CD Pipeline](#12.3)
- For implementing new decompiler support, see [Adding a New Decompiler](#12.4)

---

