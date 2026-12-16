<!-- source: DeepWiki mcp.deepwiki.com · repo semgrep/semgrep · page 6 Build and Release · fetched 2026-11-19 -->

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [release_changes.md](release_changes.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/configuring/dune](src/configuring/dune)
- [src/core/Version.ml](src/core/Version.ml)

</details>



This document describes the build system and packaging process for Semgrep, including how the codebase is compiled, packaged for distribution, and released. It covers the OCaml build system for the core engine, Python CLI packaging, Docker image creation, and the release pipeline.

For information about the development environment setup, see [Development Environment](#6.1).

## Overview of Build and Release Architecture

Semgrep uses a multi-stage build process that compiles an OCaml-based core engine (`semgrep-core`) and combines it with a Python CLI wrapper. The resulting software is packaged in multiple formats including PyPI packages, Docker images, and native binaries for various platforms.

```mermaid
flowchart TD
    subgraph "Source Code"
        OCamlCode["OCaml Core Code"]
        PythonCode["Python CLI Code"]
        Dependencies["External Dependencies"]
    end
    
    subgraph "Build Process"
        OCamlBuild["OCaml Build (dune)"]
        PythonBuild["Python Packaging (setuptools)"]
        OCamlCode --> OCamlBuild
        Dependencies --> OCamlBuild
        OCamlBuild --> semgrepCore["semgrep-core Binary"]
        PythonCode --> PythonBuild
        semgrepCore --> PythonBuild
    end
    
    subgraph "Distribution Packages"
        PyPI["PyPI Package"]
        Docker["Docker Images"]
        GitHubRelease["GitHub Release"]
        PythonBuild --> PyPI
        PythonBuild --> Docker
        semgrepCore --> Docker
        PyPI --> GitHubRelease
        Docker --> GitHubRelease
    end
    
    subgraph "CI/CD Pipeline"
        GHActions["GitHub Actions"]
        GHActions --> OCamlBuild
        GHActions --> PythonBuild
        GHActions --> PyPI
        GHActions --> Docker
        GHActions --> GitHubRelease
    end
```

Sources: [Makefile:1-100](), [setup.py:1-40](), [.github/workflows/release.yml:1-50](), [Dockerfile:1-50]()

## Version Management

Semgrep uses a unified versioning system across all its components. The version is managed in several key files and must be updated in sync during releases.

```mermaid
flowchart LR
    subgraph "Version Files"
        duneProject["dune-project"]
        setupPy["setup.py"]
        initPy["cli/src/semgrep/__init__.py"]
        versionMl["src/core/Version.ml"]
        semgrepOpam["semgrep.opam"]
    end
    
    BumpScript["scripts/release/bump"] --> duneProject
    BumpScript --> setupPy
    BumpScript --> initPy
    BumpScript --> versionMl
    BumpScript --> semgrepOpam
    
    ReleaseWorkflow["GitHub Release Workflow"] --> BumpScript
```

Sources: [dune-project:24](), [setup.py:140](), [cli/src/semgrep/__init__.py:1](), [src/core/Version.ml:6](), [scripts/release/bump:1-50]()

## OCaml Build System

The OCaml build system uses Dune and OPAM to compile the semgrep-core executable and other OCaml components.

### Build Dependencies

Before building, you need to install the OCaml dependencies using OPAM:

```mermaid
flowchart TD
    subgraph "OCaml Dependencies"
        OPAM["OPAM Package Manager"]
        DuneProject["dune-project File"]
        OpamFile["semgrep.opam File"]
        OCamlDeps["OCaml Libraries"]
        CStubtLibs["C/C++ Libraries"]
    end
    
    DuneProject -- "generate" --> OpamFile
    OPAM -- "read" --> OpamFile
    OPAM -- "install" --> OCamlDeps
    OPAM -- "install" --> CStubtLibs
    
    subgraph "Build Process"
        MakeInstallDeps["make install-deps"]
        MakeCore["make core"]
    end
    
    MakeInstallDeps --> OPAM
    OCamlDeps --> MakeCore
    CStubtLibs --> MakeCore
```

The primary dependencies are defined in the `dune-project` file, which is used to generate the `semgrep.opam` file. Key external dependencies include:

- OCaml compiler (version 5.3.0)
- Dune build system 
- Tree-sitter
- Various OCaml libraries

Sources: [Makefile:226-294](), [dune-project:61-169](), [semgrep.opam:18-95]()

### Building Semgrep Core

To build the semgrep-core executable, Semgrep uses the following process:

```mermaid
flowchart TD
    subgraph "Core Build Process"
        MakeCore["make core"]
        DuneBuild["dune build"]
        SemgrepCoreExe["bin/semgrep-core"]
        OSemgrepExe["bin/osemgrep"]
        SemgrepExe["bin/semgrep"]
        Strip["strip"]
    end
    
    MakeCore --> DuneBuild
    DuneBuild --> SemgrepCoreExe
    DuneBuild --> OSemgrepExe
    DuneBuild --> SemgrepExe
    SemgrepCoreExe --> Strip
```

The build process compiles the OCaml code into native executables. The binary is stripped to reduce its size (saves 10-25%).

Sources: [Makefile:109-120]()

## Python CLI Packaging

The Python CLI (pysemgrep) wraps the semgrep-core binary and provides additional functionality. It's packaged using setuptools.

### Python Dependencies

The Python dependencies are managed in `setup.py`:

```mermaid
flowchart TD
    subgraph "Python Packaging"
        SetupPy["setup.py"]
        Pipfile["cli/Pipfile"]
        InstallReqs["Install Requirements"]
        WheelBuild["Build Wheel"]
        BinaryInclude["Include semgrep-core Binary"]
    end
    
    SetupPy --> InstallReqs
    Pipfile --> InstallReqs
    SetupPy --> WheelBuild
    BinaryInclude --> WheelBuild
    WheelBuild --> PyPIPackage["Python Wheel (.whl)"]
```

Key Python dependencies include:
- Click (for CLI handling)
- Requests (for API communication)
- Rich (for terminal formatting)
- Various utility libraries

Sources: [setup.py:90-135](), [cli/setup.py:1-173]()

### Building Python Wheels

Python wheels are built for multiple platforms using specialized workflow files:

```mermaid
flowchart TD
    BuildScript["scripts/build-wheels.sh"]
    
    subgraph "Platform Wheels"
        LinuxWheel["Linux (manylinux) Wheel"]
        OSXIntelWheel["macOS Intel Wheel"]
        OSXArmWheel["macOS ARM Wheel"]
        WindowsWheel["Windows Wheel"]
    end
    
    BuildScript --> LinuxWheel
    BuildScript --> OSXIntelWheel
    BuildScript --> OSXArmWheel
    BuildScript --> WindowsWheel
    
    subgraph "CI/CD Build Jobs"
        ManylinuxX86["build-test-manylinux-x86"]
        ManylinuxAarch64["build-test-manylinux-aarch64"]
        OsxX86["build-test-osx-x86"]
        OsxArm64["build-test-osx-arm64"]
        WindowsX86["build-test-windows-x86"]
    end
    
    ManylinuxX86 --> LinuxWheel
    ManylinuxAarch64 --> LinuxWheel
    OsxX86 --> OSXIntelWheel
    OsxArm64 --> OSXArmWheel
    WindowsX86 --> WindowsWheel
```

The wheel building process:
1. Compiles the semgrep-core binary
2. Copies it to the appropriate directory in the Python package
3. Builds platform-specific wheels
4. Tests the wheels

Sources: [.github/workflows/build-test-manylinux-x86.yml](), [.github/workflows/build-test-osx-x86.yml:37-59](), [.github/workflows/build-test-osx-arm64.yml:37-59](), [.github/workflows/build-test-windows-x86.yml:113-162]()

## Docker Images

Semgrep provides Docker images for easy deployment and CI usage. The Docker build process uses a multi-stage build to create optimized images.

### Docker Build Process

```mermaid
flowchart TD
    subgraph "Docker Build Stages"
        BuildFiles["build-files Stage"]
        CoreBuild["semgrep-core-container Stage"]
        OSSBuild["semgrep-oss Stage"]
        CLIBuild["semgrep-cli Stage"]
        NonRootBuild["nonroot Stage"]
    end
    
    BuildFiles -- "Copy Source Files" --> CoreBuild
    CoreBuild -- "Build semgrep-core" --> OSSBuild
    OSSBuild -- "Add Python CLI" --> CLIBuild
    CLIBuild -- "Configure for Non-Root User" --> NonRootBuild
    
    CoreBuild --> Alpine["Alpine Linux Base Image"]
    Alpine --> OSSBuild
    
    subgraph "Docker Images"
        RegularImage["semgrep/semgrep"]
        NonRootImage["semgrep/semgrep:nonroot"]
    end
    
    CLIBuild --> RegularImage
    NonRootBuild --> NonRootImage
    
    BuildDockerJob["build-test-docker Job"] --> RegularImage
    BuildDockerNonrootJob["build-test-docker-nonroot Job"] --> NonRootImage
```

The Docker build uses several stages:
1. `build-files`: Copies just the necessary source files
2. `semgrep-core-container`: Builds the OCaml core
3. `semgrep-oss`: Begins with a fresh Alpine image and adds Python
4. `semgrep-cli`: Includes the semgrep-pro component (optional)
5. `nonroot`: Creates a variant that runs as a non-root user

Sources: [Dockerfile:31-356](), [.github/workflows/build-test-docker.yml]()

## CI/CD Pipeline

Semgrep uses GitHub Actions for its CI/CD pipeline, with multiple workflows to build, test, and release the software.

### Build and Test Workflows

```mermaid
flowchart TD
    subgraph "Main Test Workflow"
        TestsYml["tests.yml"]
    end
    
    subgraph "Build Jobs"
        BuildCore["build-test-core-x86"]
        BuildManylinux["build-test-manylinux-x86"]
        BuildManylinuxArm["build-test-manylinux-aarch64"]
        BuildOSX["build-test-osx-x86"]
        BuildOSXArm["build-test-osx-arm64"]
        BuildWindows["build-test-windows-x86"]
        BuildDocker["build-test-docker"]
    end
    
    TestsYml --> BuildCore
    TestsYml --> BuildManylinux
    TestsYml --> BuildManylinuxArm
    TestsYml --> BuildOSX
    TestsYml --> BuildOSXArm
    TestsYml --> BuildWindows
    TestsYml --> BuildDocker
    
    subgraph "Test Jobs"
        TestCLI["test-cli"]
        TestQA["test-qa"]
        TestCore["test-semgrep-core"]
        TestOSemgrep["test-osemgrep"]
        Benchmarks["benchmarks-lite"]
    end
    
    BuildCore --> TestCLI
    BuildCore --> TestQA
    BuildCore --> TestCore
    BuildCore --> TestOSemgrep
    BuildCore --> Benchmarks
```

Sources: [.github/workflows/tests.yml:3-294]()

### Release Workflow

```mermaid
flowchart TD
    subgraph "Release Trigger"
        TagPush["Push to v* Tag"]
        WorkflowDispatch["Manual Workflow Dispatch"]
    end
    
    TagPush --> ReleaseYml["release.yml"]
    WorkflowDispatch --> ReleaseYml
    
    subgraph "Build Jobs"
        BuildJobs["Same Build Jobs as tests.yml"]
    end
    
    ReleaseYml --> BuildJobs
    
    BuildJobs --> WaitForBuild["wait-for-build-test"]
    
    WaitForBuild --> CreateRelease["create-release"]
    WaitForBuild --> CreateReleaseInterfaces["create-release-interfaces"]
    
    CreateRelease -- "Publish Release" --> GithubRelease["GitHub Release"]
    CreateReleaseInterfaces -- "Upload Schema Files" --> ReleaseInterfaces["semgrep-interfaces Release"]
```

The release process is triggered by:
1. Pushing a tag with the version pattern `v*` (e.g., `v1.119.0`)
2. Manually running the workflow

The release workflow:
1. Builds all the components for all platforms
2. Creates a GitHub release
3. Publishes packages to PyPI
4. Creates releases for component libraries

Sources: [.github/workflows/release.yml:3-162](), [CHANGELOG.md:9-30]()

## Version Bump Process

When releasing a new version of Semgrep, the version needs to be updated in multiple files:

```mermaid
flowchart TD
    StartRelease["start-release Workflow"] --> BumpScript["scripts/release/bump"]
    
    BumpScript --> UpdateFiles["Update Version in Files"]
    
    UpdateFiles --> CliInit["cli/src/semgrep/__init__.py"]
    UpdateFiles --> DuneProject["dune-project"]
    UpdateFiles --> SemgrepOpam["semgrep.opam"]
    UpdateFiles --> SetupPy["setup.py"]
    UpdateFiles --> VersionMl["src/core/Version.ml"]
    
    BumpScript --> CreateReleaseBranch["Create Release Branch"]
    BumpScript --> GenerateChangelog["Generate CHANGELOG.md entry"]
```

The bump script updates the version number in all necessary files and creates a release branch. The release process then creates the appropriate tags and releases.

Sources: [scripts/release/bump:1-73](), [release_changes.md:1-26]()

## Platform-Specific Considerations

### Linux Build

Linux builds use Alpine Linux to create small, statically-linked binaries:

- The OCaml code is compiled on Alpine to produce a statically linked `semgrep-core`
- Python packages are built using manylinux containers for compatibility
- Docker images are based on Alpine Linux

Sources: [Dockerfile:104-157](), [.github/workflows/build-test-manylinux-x86.yml]()

### macOS Build

macOS builds are created for both Intel (x86_64) and Apple Silicon (arm64):

- Uses GitHub runners to build for both architectures
- Tests dynamic library dependencies to ensure they're from /usr/lib
- Creates platform-specific wheels

Sources: [.github/workflows/build-test-osx-x86.yml:1-94](), [.github/workflows/build-test-osx-arm64.yml:1-94]()

### Windows Build

Windows support has some limitations but is improving:

- Uses Cygwin/MinGW for compilation
- Requires special handling of DLL dependencies
- Sets up a custom build environment for OCaml on Windows

Sources: [.github/workflows/build-test-windows-x86.yml:1-163](), [cli/setup.py:61-66]()

## Conclusion

The Semgrep build and packaging system is a sophisticated pipeline that handles multiple programming languages, target platforms, and distribution methods. The process is heavily automated through GitHub Actions workflows, ensuring consistent builds and releases.

The OCaml core is built using Dune and OPAM, while the Python CLI uses setuptools. Docker images provide an easy way to use Semgrep in CI/CD systems. The release process is automated and ensures that all components are properly versioned and packaged.

---

