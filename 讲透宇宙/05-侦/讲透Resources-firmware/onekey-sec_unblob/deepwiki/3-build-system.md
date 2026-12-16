<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · page 3 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [default.nix](default.nix)
- [deny.toml](deny.toml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [overlay.nix](overlay.nix)
- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [shell.nix](shell.nix)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/test_finder.py](tests/test_finder.py)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the build and packaging systems used by unblob. It explains how unblob is built, packaged, and distributed across different platforms. For setting up a development environment, see [Setting Up Development Environment](#4.1), and for CI/CD details, see [CI/CD](#4.3).

## Overview

The unblob build system combines Python, Rust, and Nix components to create a hybrid application with performance-critical parts implemented in Rust while maintaining a Python-friendly interface. The build system supports multiple platforms and architectures, ensuring consistent behavior across environments.

```mermaid
graph TD
    subgraph "Build System Components"
        PythonBuild["Python Build"]
        RustBuild["Rust Build"]
        NixBuild["Nix Build"]
        DockerBuild["Docker Build"]
    end
    
    PythonBuild -->|uses| Maturin["Maturin"]
    Maturin -->|builds| RustExtensions["Rust Extensions"]
    RustBuild -->|produces| NativeLibraries["Native Libraries"]
    
    PythonBuild -->|configured by| PyProject["pyproject.toml"]
    PyProject -->|defines| Dependencies["Python Dependencies"]
    PyProject -->|configures| BuildSettings["Build Settings"]
    
    NixBuild -->|defined in| FlakeNix["flake.nix"]
    NixBuild -->|packages in| PackageNix["package.nix"]
    NixBuild -->|customized by| OverlayNix["overlay.nix"]
    
    FlakeNix -->|pins| NixDependencies["Nix Dependencies"]
    PackageNix -->|defines| RuntimeDependencies["Runtime Dependencies"]
    
    DockerBuild -->|includes| PythonBuild
    DockerBuild -->|includes| ExternalTools["External Tools"]
    
    RustExtensions -->|imported by| PythonModules["Python Modules"]
```

Sources: [pyproject.toml:224-227](), [flake.nix:20-27](), [package.nix:49-53](), [overlay.nix:37-38]()

## Python Build System

The primary Python build configuration is defined in `pyproject.toml`. The project uses `uv` for dependency management and `maturin` as the build backend to integrate Rust components with Python.

### Python Project Configuration

```mermaid
graph TD
    PyProject["pyproject.toml"] -->|defines| ProjectMetadata["Project Metadata"]
    PyProject -->|lists| Dependencies["Dependencies"]
    PyProject -->|configures| Scripts["Entry Points"]
    PyProject -->|sets up| DevTools["Development Tools"]
    
    ProjectMetadata -->|includes| Version["Version: 26.3.30"]
    ProjectMetadata -->|includes| Name["Name: unblob"]
    ProjectMetadata -->|includes| License["License: MIT"]
    
    Dependencies -->|core| CoreDeps["Core Dependencies"]
    Dependencies -->|groups| DevDeps["Dependency Groups (dev, test, etc)"]
    
    Scripts -->|defines| CLI["unblob = unblob.cli:main"]
    
    DevTools -->|configures| Ruff["Ruff Linter"]
    DevTools -->|configures| Pytest["Pytest"]
    DevTools -->|configures| Vulture["Vulture"]
    DevTools -->|configures| Pyright["Pyright"]
```

Sources: [pyproject.toml:3-37](), [pyproject.toml:39-40](), [pyproject.toml:42-80](), [pyproject.toml:81-172](), [pyproject.toml:173-187]()

### Maturin Integration

Unblob uses Maturin to build Rust extension modules and integrate them with Python. This configuration is defined in the `tool.maturin` section of `pyproject.toml`. For details, see [Python Build](#3.1).

```mermaid
graph LR
    MaturinConfig["Maturin Config"] -->|specifies| ModuleName["Module: unblob._rust"]
    MaturinConfig -->|points to| RustCode["Rust Source: rust/Cargo.toml"]
    MaturinConfig -->|defines| PythonSource["Python Source: python/"]
    MaturinConfig -->|enables| ABI3["ABI3 Compatibility (py39)"]
    
    PythonSource -->|contains| Modules["Python Modules"]
    RustCode -->|compiled to| Extension["Rust Extension"]
    
    Extension -->|imported by| Modules
    ABI3 -->|supports| MultiPython["Multiple Python Versions (3.10+)"]
```

Sources: [pyproject.toml:209-220](), [pyproject.toml:36-36]()

## Nix Build System

The Nix build system provides reproducible builds across different platforms and architectures. It's defined through several files including `flake.nix`, `package.nix`, and `overlay.nix`. For details, see [Nix Build](#3.2).

### Flake Architecture

```mermaid
graph TD
    FlakeNix["flake.nix"] -->|defines| Outputs["Build Outputs"]
    FlakeNix -->|imports| Filter["nix-filter"]
    FlakeNix -->|imports| ShellHooks["shell-hooks"]
    FlakeNix -->|defines| NixConfig["Nix Configuration"]
    
    NixConfig -->|configures| Substituters["unblob.cachix.org"]
    
    Outputs -->|produces| Packages["Packages"]
    Outputs -->|produces| DevShells["Development Shells"]
    Outputs -->|produces| Checks["Build Checks"]
    
    Packages -->|for| SupportedSystems["Supported Systems"]
    
    SupportedSystems -->|includes| X86Linux["x86_64-linux"]
    SupportedSystems -->|includes| ArmLinux["aarch64-linux"]
    SupportedSystems -->|includes| X86Darwin["x86_64-darwin"]
    SupportedSystems -->|includes| ArmDarwin["aarch64-darwin"]
    
    FlakeNix -->|composes| Overlays["Overlays"]
```

Sources: [flake.nix:1-148](), [flake.lock:1-76]()

### Package Definition

The Nix package for unblob is defined in `package.nix`, which configures the build process and runtime dependencies.

```mermaid
graph TD
    PackageNix["package.nix"] -->|defines| UnblobPackage["unblob Package"]
    
    UnblobPackage -->|includes| RuntimeDeps["Runtime Dependencies"]
    UnblobPackage -->|builds with| PythonDeps["Python Dependencies"]
    UnblobPackage -->|integrates| RustComponents["Rust Components"]
    
    RuntimeDeps -->|includes| Extractors["External Extractors"]
    Extractors -->|includes| E2fsprogs["e2fsprogs-nofortify"]
    Extractors -->|includes| Erofs["erofs-utils"]
    Extractors -->|includes| Sevenzip["sevenzip"]
    Extractors -->|includes| Sasquatch["sasquatch"]
    
    UnblobPackage -->|configures| BuildSystem["Python Build System"]
    BuildSystem -->|uses| Maturin["maturinBuildHook"]
    
    UnblobPackage -->|sets| WrapperArgs["PATH environment"]
    WrapperArgs -->|includes| ToolPaths["Tool Paths"]
```

Sources: [package.nix:29-45](), [package.nix:102-106](), [package.nix:122-124]()

### Overlay System

Unblob uses overlays to customize package dependencies that require specific patches or versions.

```mermaid
graph LR
    OverlayNix["overlay.nix"] -->|customizes| E2fsprogs["e2fsprogs-nofortify"]
    OverlayNix -->|customizes| Sevenzip["sevenzip (7zz link)"]
    OverlayNix -->|customizes| ErofsUtils["erofs-utils (v1.8.10)"]
    OverlayNix -->|defines| UnblobPackage["unblob package"]
    
    E2fsprogs -->|disables| Fortify["fortify3 hardening"]
    Sevenzip -->|creates| Link["7z symlink to 7zz"]
```

Sources: [overlay.nix:1-38]()

## Build Process Architecture

The full build process combines all these components to create the final unblob package.

```mermaid
flowchart TB
    subgraph "Source Code"
        PythonSrc["Python Source"]
        RustSrc["Rust Source"]
        BuildConfig["Build Configurations"]
    end
    
    subgraph "Build Tools"
        Maturin["Maturin"]
        CargoSetup["Cargo Setup"]
        NixBuild["Nix Build"]
    end
    
    subgraph "Build Process"
        PythonSrc --> Maturin
        RustSrc --> CargoSetup
        CargoSetup --> Maturin
        BuildConfig --> NixBuild
        
        Maturin -->|builds| Extension["Rust Extension (_rust)"]
        Extension -->|imported by| PythonPackage["Python Package"]
        
        NixBuild -->|packages| FinalPackage["Final Package"]
        PythonPackage --> FinalPackage
    end
```

Sources: [pyproject.toml:209-227](), [package.nix:49-53](), [package.nix:102-106]()

## Development Environment

The build system provides development environment configurations through Nix flakes and pre-commit hooks.

```mermaid
graph TD
    DevShell["Development Shell"] -->|defined in| FlakeDevShell["flake.nix devShells"]
    DevShell -->|uses| ShellHooks["shell-hooks"]
    
    FlakeDevShell -->|includes| DevTools["Development Tools"]
    DevTools -->|includes| RustTools["cargo, clippy, rustc"]
    DevTools -->|includes| PythonHooks["uvVenvShellHook"]
    
    PreCommit["pre-commit"] -->|runs| Ruff["ruff"]
    PreCommit -->|runs| Taplo["taplo"]
    PreCommit -->|runs| CargoFmt["cargo fmt"]
    PreCommit -->|runs| Semgrep["semgrep"]
```

Sources: [flake.nix:95-142](), [.pre-commit-config.yaml:17-83]()

## Dependency Management

Unblob manages dependencies through a combination of systems:

| Dependency System | Configuration Files | Purpose |
|-------------------|---------------------|---------|
| Python Dependencies | `pyproject.toml`, `uv.lock` | Core Python dependencies and lockfile |
| Nix Dependencies | `flake.lock`, `flake.nix` | System tools and libraries |
| Rust Dependencies | `Cargo.lock`, `Cargo.toml` | Rust component dependencies |
| External Tools | `package.nix` | File format extractors (CLI tools) |

Sources: [pyproject.toml:7-31](), [uv.lock:1-76](), [flake.lock:1-76](), [package.nix:29-45]()

## Legacy Build Support

Unblob maintains compatibility with legacy Nix systems through `default.nix` and `shell.nix`.

```mermaid
graph TD
    LegacyEntryPoints["Legacy Entry Points"] -->|includes| DefaultNix["default.nix"]
    LegacyEntryPoints["Legacy Entry Points"] -->|includes| ShellNix["shell.nix"]
    
    DefaultNix -->|imports| FlakeCompat["flake-compat"]
    ShellNix -->|imports| FlakeCompat
    
    FlakeCompat -->|enables| LegacyCommands["Legacy nix-* Commands"]
    LegacyCommands -->|includes| NixBuild["nix-build"]
    LegacyCommands -->|includes| NixShell["nix-shell"]
```

Sources: [default.nix:1-10](), [shell.nix:1-27]()

---

