<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/piper · page 6 Building and Deployment · fetched 2026-11-25 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)

</details>



This document explains how to build Piper from source code and deploy it across different platforms. It covers the build system, containerization options, and continuous integration/continuous deployment (CI/CD) pipeline.

## Build System Overview

Piper uses CMake as its primary build system. The build process downloads and compiles several dependencies, including text processing libraries and the neural network inference engine.

```mermaid
flowchart TD
    subgraph "Build System Components"
        CMakeConfig["CMakeLists.txt"]
        MakeFile["Makefile"]
        ExternalDeps["External Dependencies"]
    end

    subgraph "Dependencies"
        fmt["fmt library"]
        spdlog["spdlog"]
        PiperPhonemize["piper-phonemize"]
        espeakNG["espeak-ng"]
        onnxruntime["onnxruntime"]
    end

    subgraph "Build Artifacts"
        PiperBinary["piper executable"]
        LibraryFiles["Shared libraries"]
        EspeakData["espeak-ng-data"]
        TashkeelModel["libtashkeel_model.ort"]
    end

    CMakeConfig --> |"Configures build"| BuildProcess["Build Process"]
    MakeFile --> |"Simplifies commands"| BuildProcess
    BuildProcess --> |"Produces"| PiperBinary
    BuildProcess --> |"Produces"| LibraryFiles
    
    ExternalDeps --> fmt
    ExternalDeps --> spdlog
    ExternalDeps --> PiperPhonemize
    
    PiperPhonemize --> espeakNG
    PiperPhonemize --> onnxruntime
    
    fmt --> BuildProcess
    spdlog --> BuildProcess
    PiperPhonemize --> BuildProcess
    espeakNG --> BuildProcess
    onnxruntime --> BuildProcess
    
    BuildProcess --> EspeakData
    BuildProcess --> TashkeelModel
```

Sources: [CMakeLists.txt:1-173](), [Makefile:1-14]()

## Building from Source

Piper is written in C++17 and requires CMake 3.13 or newer for configuration. The build system is designed to handle the retrieval of major dependencies like `fmt`, `spdlog`, and `piper-phonemize` (which in turn pulls in `onnxruntime` and `espeak-ng`) through `ExternalProject_Add` commands.

For details on platform-specific requirements and build targets, see [Building from Source](#6.1).

### Basic Build Process

The project includes a `Makefile` that wraps the standard CMake workflow. Running `make` triggers the following sequence:

1.  Configuration: `cmake -Bbuild -DCMAKE_INSTALL_PREFIX=install` [Makefile:4]()
2.  Compilation: `cmake --build build --config Release` [Makefile:5]()
3.  Testing: `cd build && ctest --config Release` [Makefile:6]()
4.  Installation: `cmake --install build` [Makefile:7]()

### Platform-Specific Considerations

The build system includes specific configurations for different platforms:

| Platform | Compiler Flags | Linking | Notes |
|----------|---------------|---------|-------|
| Windows (MSVC) | `/utf-8` | Dynamic | Enforces UTF-8 for IPA constants [CMakeLists.txt:10-13]() |
| Linux | `-Wall -Wextra` | Static for libgcc/libstdc++ | Uses `$ORIGIN` rpath for library discovery [CMakeLists.txt:14-18](), [CMakeLists.txt:75-82]() |

Sources: [CMakeLists.txt:1-173](), [Makefile:3-8]()

## Containerization

Piper provides a `Dockerfile` that utilizes multi-stage builds to create portable Linux binaries for multiple architectures. This environment ensures that the `piper` binary is built against a consistent set of libraries (Debian Bullseye).

For details on Docker usage and training containers, see [Containerization](#6.2).

### Docker Build Architecture

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        DockerFile["Dockerfile"]
        BuildStage["build (debian:bullseye)"]
        FinalStage["scratch"]
    end

    subgraph "Build Stage Steps"
        InstallDeps["apt-get install build-essential cmake..."]
        CopySource["COPY ./ ./"]
        RunBuild["cmake --build build"]
        RunInstall["cmake --install build"]
        TestRun["./build/piper --help"]
        CreateTarball["tar -czf piper_ARCH.tar.gz"]
    end

    DockerFile --> |"Defines"| BuildStage
    DockerFile --> |"Defines"| FinalStage
    
    BuildStage --> InstallDeps
    InstallDeps --> CopySource
    CopySource --> RunBuild
    RunBuild --> RunInstall
    RunInstall --> TestRun
    TestRun --> CreateTarball
    
    CreateTarball --> |"COPY --from=build"| FinalStage
```

The build process supports `TARGETARCH` and `TARGETVARIANT` arguments to produce binaries for `amd64`, `arm64`, and `armv7` [Dockerfile:2-3]().

Sources: [Dockerfile:1-53](), [Makefile:9-10]()

## CI/CD Pipeline

Piper uses GitHub Actions to automate the creation of release assets. The workflow `main.yml` is triggered on tag pushes and handles the orchestration of builds across Linux, Windows, and macOS runners.

For details on artifact naming and the release workflow, see [CI/CD Pipeline](#6.3).

### CI/CD Workflow Architecture

```mermaid
flowchart TD
    subgraph "GitHub Actions: main.yml"
        TagPush["Push Tag '*'"]
        CreateRel["create_release"]
        
        subgraph "Parallel Build Jobs"
            LinuxJob["build_linux"]
            WinJob["build_windows"]
            MacJob["build_macos"]
        end
        
        Upload["upload-release-asset"]
    end

    TagPush --> CreateRel
    CreateRel --> |"upload_url"| LinuxJob
    CreateRel --> |"upload_url"| WinJob
    CreateRel --> |"upload_url"| MacJob

    LinuxJob --> |"docker buildx"| Upload
    WinJob --> |"cmake build"| Upload
    MacJob --> |"cmake build"| Upload
```

The pipeline produces the following standardized artifacts:
- **Linux**: `piper_linux_x86_64.tar.gz`, `piper_linux_aarch64.tar.gz`, `piper_linux_armv7l.tar.gz` [.github/workflows/main.yml:37-63]()
- **Windows**: `piper_windows_amd64.zip` [.github/workflows/main.yml:87-95]()
- **macOS**: `piper_macos_x64.tar.gz`, `piper_macos_aarch64.tar.gz` [.github/workflows/main.yml:119-127]()

Sources: [.github/workflows/main.yml:1-128]()

---

