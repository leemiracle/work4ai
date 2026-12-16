<!-- source: DeepWiki mcp.deepwiki.com · repo icedland/iced · page 5 Build and Release Pipeline · fetched 2026-11-16 -->

# Build and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [build/build-java](build/build-java)
- [build/build-js](build/build-js)
- [build/build-python](build/build-python)
- [build/ci-py-build-wheels.sh](build/ci-py-build-wheels.sh)
- [build/py-build-wheels-linux.sh](build/py-build-wheels-linux.sh)
- [src/csharp/.gitignore](src/csharp/.gitignore)
- [src/csharp/Intel/Iced/Intel/IcedFeatures.cs](src/csharp/Intel/Iced/Intel/IcedFeatures.cs)
- [src/rust/iced-x86-py/.gitignore](src/rust/iced-x86-py/.gitignore)
- [src/rust/iced-x86-py/MANIFEST.in](src/rust/iced-x86-py/MANIFEST.in)
- [src/rust/iced-x86-py/README.md](src/rust/iced-x86-py/README.md)
- [src/rust/iced-x86-py/build-wheels.sh](src/rust/iced-x86-py/build-wheels.sh)
- [src/rust/iced-x86-py/pyproject.toml](src/rust/iced-x86-py/pyproject.toml)
- [src/rust/iced-x86-py/tox.ini](src/rust/iced-x86-py/tox.ini)
- [src/rust/iced-x86/src/iced_error.rs](src/rust/iced-x86/src/iced_error.rs)
- [src/rust/iced-x86/src/iced_features.rs](src/rust/iced-x86/src/iced_features.rs)

</details>



This page documents the automated build, test, and release infrastructure for the iced-x86 project across all supported language implementations. It covers the CI/CD workflows, build processes for different languages, and the release mechanism used to publish packages to their respective repositories.

## Overview

The iced-x86 project uses GitHub Actions to automate its build and release pipelines. The system supports multiple language implementations:

- C# (distributed via NuGet)
- Rust (distributed via crates.io)
- JavaScript/WASM (distributed via npm)
- Python (distributed via PyPI)
- Lua bindings
- Java (distributed via Maven Central)

### CI/CD Architecture

```mermaid
flowchart TD
    subgraph "CI/CD Triggers"
        Push["Push to master"]
        PR["Pull Request"]
        Release["GitHub Release"]
    end
    
    subgraph "GitHub Actions Workflows"
        BuildYml["build.yml"]
        ReleaseYml["release.yml"]
    end
    
    Push --> BuildYml
    PR --> BuildYml
    Release --> ReleaseYml
    
    subgraph "Build Jobs"
        BuildDotnet["build-dotnet"]
        BuildJava["build-java"]
        BuildRust["build-rust"]
        BuildJS["build-rust-js-wasm"]
        BuildPythonLinux["build-rust-python-linux-x64"]
        BuildLua["build-rust-lua"]
    end
    
    BuildYml --> BuildDotnet & BuildJava & BuildRust & BuildJS & BuildPythonLinux & BuildLua
    
    subgraph "Artifacts and Testing"
        DotnetArtifacts["NuGet packages"]
        JavaArtifacts["JAR files"]
        JSArtifacts["npm package"]
        Coverage["Code coverage"]
        PyArtifacts["Python wheels"]
    end
    
    BuildDotnet --> DotnetArtifacts
    BuildDotnet --> Coverage
    BuildJava --> JavaArtifacts
    BuildJS --> JSArtifacts
    BuildRust --> Coverage
    BuildPythonLinux --> PyArtifacts
```

Sources: [.github/workflows/build.yml:1-266](), [.github/workflows/release.yml:1-688]()

## Continuous Integration

The continuous integration pipeline is defined in `.github/workflows/build.yml`. It is triggered by pushes to the master branch and pull requests targeting the master branch.

### Build Workflow Configuration

The build workflow configures common environment variables that are used across all build jobs:

```
CI_REQ_DOTNET_SDK_VER: '8.0.x'
CI_NODE_MIN_VER: 'latest'
RUSTFLAGS: '-D warnings'
MACOSX_DEPLOYMENT_TARGET: '10.12'
JAVA_DISTRIBUTION: 'temurin'
JAVA_VERSION: '8'
```

Sources: [.github/workflows/build.yml:20-27]()

### Build Jobs

The build workflow consists of several parallel jobs, each responsible for building and testing a specific language implementation.

#### C# Build Job

```mermaid
flowchart LR
    Setup["Setup .NET SDK"] --> Build["./build/build-dotnet"]
    Build --> Test["Run tests"]
    Test --> Upload["Upload artifacts"]
    Upload --> UploadCoverage["Upload coverage"]
```

Sources: [.github/workflows/build.yml:35-79]()

#### Java Build Job

```mermaid
flowchart LR
    Setup["Setup Java"] --> Build["./build/build-java"]
    Build --> Upload["Upload artifacts"]
```

Sources: [.github/workflows/build.yml:84-108](), [build/build-java:1-54]()

#### Rust Build Job

```mermaid
flowchart LR
    Setup["Install Rust"] --> DotNet["Setup .NET SDK"]
    DotNet --> InstallKcov["Install kcov"]
    InstallKcov --> Build["./build/build-rust"]
    Build --> Upload["Upload artifacts"]
    Upload --> UploadCoverage["Upload coverage"]
```

Sources: [.github/workflows/build.yml:113-158]()

#### JavaScript/WASM Build Job

```mermaid
flowchart LR
    Setup["Install Rust"] --> Node["Setup Node.js"]
    Node --> WasmPack["Install wasm-pack"]
    WasmPack --> Build["./build/build-js"]
    Build --> Upload["Upload artifacts"]
```

Sources: [.github/workflows/build.yml:164-195](), [build/build-js:1-162]()

#### Python Build Job

```mermaid
flowchart LR
    Setup["Install Rust"] --> Python["Setup Python 3.8"]
    Python --> InstallTools["Install Python tools"]
    InstallTools --> Build["./build/build-python"]
```

Sources: [.github/workflows/build.yml:200-226](), [build/build-python:1-246]()

#### Lua Build Job

```mermaid
flowchart LR
    Setup["Install Rust"] --> StyLua["Install StyLua"]
    StyLua --> Lua["Install Lua and luarocks"]
    Lua --> Build["./build/build-lua"]
```

Sources: [.github/workflows/build.yml:231-266]()

## Release Process

The release process is defined in `.github/workflows/release.yml`. It is triggered when a new release is created in GitHub.

### Release Workflow

The release workflow executes similar build jobs as the CI workflow but with additional steps to publish the packages to their respective repositories.

```mermaid
flowchart TD
    Release["GitHub Release"] --> BuildJobs["Build Jobs"]
    BuildJobs --> UploadFiles["Upload files job"]
    
    subgraph "Build Jobs"
        BuildDotnet["build-dotnet"]
        BuildJava["build-java"]
        BuildRust["build-rust"]
        BuildJS["build-rust-js-wasm"]
        BuildPython["All Python build jobs"]
    end
    
    subgraph "Package Repositories"
        NuGet["NuGet.org"]
        CratesIo["crates.io"]
        NPM["npmjs.com"]
        PyPI["PyPI.org"]
        Maven["Maven Central"]
    end
    
    UploadFiles --> NuGet
    UploadFiles --> CratesIo
    UploadFiles --> NPM
    UploadFiles --> PyPI
    UploadFiles --> Maven
```

Sources: [.github/workflows/release.yml:561-687]()

### Python Build Process

The Python build process is especially complex due to the need to support multiple platforms (Windows, macOS, Linux), architectures (x86, x64, aarch64), and Python versions (3.8+, PyPy).

```mermaid
flowchart TD
    subgraph "Python Build Jobs"
        LinuxArm["Linux aarch64"]
        LinuxX64["Linux x64"]
        LinuxX86["Linux x86"]
        MuslLinuxX64["musllinux x64"]
        MacOSX64["macOS x64"]
        WindowsX64["Windows x64"]
        WindowsX86["Windows x86"]
    end
    
    subgraph "Python Versions"
        Py38["Python 3.8"]
        Py39["Python 3.9"]
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        PyPy38["PyPy 3.8"]
    end
    
    LinuxX64 --> Scripts["build-python / ci-py-build-wheels.sh"]
    LinuxX86 --> Scripts
    MuslLinuxX64 --> Scripts
    MacOSX64 --> Scripts
    WindowsX64 --> Scripts
    WindowsX86 --> Scripts
    
    Scripts --> Wheels["Python wheels"]
    
    Wheels --> SDist["Source distribution"]
    Wheels --> Py38Wheel["cp38 wheel"]
    Wheels --> Py39Wheel["cp39 wheel"]
    Wheels --> Py310Wheel["cp310 wheel"]
    Wheels --> Py311Wheel["cp311 wheel"]
    Wheels --> PyPyWheel["pypy3 wheel"]
    
    subgraph "Upload to PyPI"
        SDist
        Py38Wheel
        Py39Wheel
        Py310Wheel
        Py311Wheel
        PyPyWheel
    end
```

Sources: [.github/workflows/release.yml:174-555](), [build/ci-py-build-wheels.sh:1-98](), [src/rust/iced-x86-py/build-wheels.sh:1-86]()

### Upload Files Job

The `upload-files` job in the release workflow is responsible for publishing packages to their respective repositories:

1. NuGet packages to nuget.org
2. Rust crate to crates.io
3. Python wheels to PyPI
4. npm package to npmjs.com
5. Java JAR to Maven Central

Sources: [.github/workflows/release.yml:638-687]()

## Package Building Details

### C# Package

The C# implementation is built using .NET SDK and packaged as a NuGet package. The build script:

1. Compiles the C# code
2. Runs unit tests
3. Generates code coverage reports
4. Creates NuGet packages

Sources: [.github/workflows/build.yml:43-51]()

### Rust Package

The Rust implementation is compiled and tested with different feature combinations to ensure compatibility. The build process:

1. Compiles the Rust code with different feature flags
2. Runs unit tests
3. Generates code coverage reports
4. Creates a crate ready for publishing to crates.io

Sources: [.github/workflows/build.yml:125-137]()

### JavaScript/WASM Package

The JavaScript implementation is built using wasm-pack, which compiles Rust code to WebAssembly:

1. Compiles Rust code to WASM
2. Packages the WASM module with JavaScript bindings
3. Tests the package
4. Creates an npm package

Sources: [.github/workflows/build.yml:186-188](), [build/build-js:95-117]()

### Python Package

The Python bindings are built using the setuptools-rust extension. The build process:

1. Compiles Rust code as a Python extension
2. Builds platform-specific wheels
3. Builds the source distribution (sdist)
4. Tests the package
5. Prepares for PyPI upload

Sources: [build/build-python:106-134](), [src/rust/iced-x86-py/build-wheels.sh:55-85]()

### Java Package

The Java implementation is built using Maven:

1. Compiles Java code
2. Runs unit tests
3. Creates a JAR file
4. Prepares for Maven Central upload

Sources: [build/build-java:22-31]()

## Features and Configuration

The library's features are configurable across different language implementations, allowing users to include only the components they need.

### Feature Configuration

```mermaid
flowchart TD
    subgraph "Formatter Features"
        Gas["gas"]
        Intel["intel"]
        Masm["masm"]
        Nasm["nasm"]
        FastFmt["fast_fmt"]
    end
    
    subgraph "Core Features"
        Decoder["decoder"]
        Encoder["encoder"]
        BlockEncoder["block_encoder"]
        OpCodeInfo["op_code_info"]
        InstrInfo["instr_info"]
    end
    
    subgraph "Optional Features"
        NoVex["no_vex"]
        NoEvex["no_evex"]
        NoXop["no_xop"]
        NoD3now["no_d3now"]
        Mvex["mvex"]
    end
```

Sources: [src/rust/iced-x86/src/iced_features.rs:1-81](), [src/csharp/Intel/Iced/Intel/IcedFeatures.cs:1-159]()

## Development Environment Setup

Developers who want to work on iced-x86 need to set up their development environment:

1. Install Rust (for all implementations)
2. Install .NET SDK (for C# implementation)
3. Install Node.js and wasm-pack (for JavaScript/WASM implementation)
4. Install Python 3.8+ and development tools (for Python implementation)
5. Install Java 8+ and Maven (for Java implementation)
6. Install Lua and luarocks (for Lua implementation)

Sources: [src/rust/iced-x86-py/README.md:26-35]()

## Summary

The iced-x86 build and release pipeline is a sophisticated system that allows the project to maintain consistent quality across multiple language implementations. The automated workflows ensure that every change is properly tested before being released, and the release process is streamlined to publish packages to their respective repositories with minimal manual intervention.

The modular structure of the build system allows for independent development and testing of each language implementation while maintaining a unified release process.

Sources: [.github/workflows/build.yml:1-266](), [.github/workflows/release.yml:1-688]()

---

