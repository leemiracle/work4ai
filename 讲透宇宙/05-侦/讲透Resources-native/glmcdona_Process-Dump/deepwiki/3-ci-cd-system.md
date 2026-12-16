<!-- source: DeepWiki mcp.deepwiki.com · repo glmcdona/Process-Dump · page 3 CI/CD System · fetched 2026-11-16 -->

# CI/CD System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



## Purpose and Scope

This document covers the automated build and deployment infrastructure for the Process Dump project, implemented using GitHub Actions. The CI/CD system handles compilation of the `pd.exe` executable for both Win32 and x64 architectures, artifact management, and deployment workflows.

For information about the core application being built by this system, see [Core Application](#4). For details about the build configuration files themselves, see [Build System](#7.1).

## Overview

The Process Dump project uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline is designed to automatically build the application whenever code changes are pushed to the repository, producing executable artifacts for both 32-bit and 64-bit Windows platforms.

```mermaid
graph TD
    PUSH["Push to Repository"] --> TRIGGER["GitHub Actions Trigger"]
    TRIGGER --> BUILD_MATRIX["Build Strategy Matrix"]
    BUILD_MATRIX --> WIN32["Win32 Build Job"]
    BUILD_MATRIX --> X64["x64 Build Job"]
    
    WIN32 --> CHECKOUT1["Checkout Code"]
    X64 --> CHECKOUT2["Checkout Code"]
    
    CHECKOUT1 --> MSBUILD1["Setup MSBuild"]
    CHECKOUT2 --> MSBUILD2["Setup MSBuild"]
    
    MSBUILD1 --> NUGET1["Restore NuGet Packages"]
    MSBUILD2 --> NUGET2["Restore NuGet Packages"]
    
    NUGET1 --> COMPILE1["MSBuild Compilation<br/>Platform=Win32"]
    NUGET2 --> COMPILE2["MSBuild Compilation<br/>Platform=x64"]
    
    COMPILE1 --> ARTIFACT1["Upload Win32 Executable"]
    COMPILE2 --> ARTIFACT2["Upload x64 Executable"]
    
    ARTIFACT1 --> STORAGE["GitHub Actions Artifacts"]
    ARTIFACT2 --> STORAGE
```

Sources: [.github/workflows/build.yml:1-46]()

## Build Workflows

The build system uses a matrix strategy to compile the application for multiple target platforms simultaneously. The workflow is defined in the main build configuration file and executes on every repository push.

### Build Configuration

The build workflow operates with the following key parameters:

| Parameter | Value | Description |
|-----------|--------|-------------|
| `SOLUTION_FILE_PATH` | `.` | Root directory containing the Visual Studio solution |
| `BUILD_CONFIGURATION` | `Release` | Build configuration type |
| `BUILD_FILE_PATH` | `.\${{ matrix.targetPlatform }}\Release\pd.exe` | Output path for compiled executable |

### Platform Matrix

The build system supports two target platforms through a GitHub Actions matrix strategy:

```mermaid
graph LR
    MATRIX["Build Matrix Strategy"] --> WIN32_JOB["Win32 Build Job"]
    MATRIX --> X64_JOB["x64 Build Job"]
    
    WIN32_JOB --> WIN32_STEPS["Build Steps"]
    X64_JOB --> X64_STEPS["Build Steps"]
    
    WIN32_STEPS --> WIN32_OUTPUT["Win32\Release\pd.exe"]
    X64_STEPS --> X64_OUTPUT["x64\Release\pd.exe"]
    
    WIN32_OUTPUT --> WIN32_ARTIFACT["Win32 Executable Artifact"]
    X64_OUTPUT --> X64_ARTIFACT["x64 Executable Artifact"]
```

### Build Process

Each build job follows this sequence:

1. **Code Checkout**: Uses `actions/checkout@v2` to retrieve the source code
2. **MSBuild Setup**: Configures MSBuild using `microsoft/setup-msbuild@v1.0.2`
3. **Package Restoration**: Restores NuGet packages with `nuget restore`
4. **Compilation**: Executes MSBuild with platform-specific parameters
5. **Artifact Upload**: Stores the compiled executable using `actions/upload-artifact@v2`

The MSBuild command executed is:
```
msbuild /m /p:Configuration=Release /p:Platform={Win32|x64} .
```

Sources: [.github/workflows/build.yml:14-46]()

## Deployment Strategies

The current CI/CD configuration focuses on build artifact generation rather than automated deployment. The build workflow uploads compiled executables as GitHub Actions artifacts, making them available for download and manual deployment.

### Artifact Management

The system generates the following artifacts:

| Artifact Name | Content | Build Path |
|---------------|---------|------------|
| `Win32 Executable` | 32-bit pd.exe | `.\Win32\Release\pd.exe` |
| `x64 Executable` | 64-bit pd.exe | `.\x64\Release\pd.exe` |

### Deployment Workflow

Currently, the deployment process consists of:

```mermaid
graph TD
    BUILD_COMPLETE["Build Jobs Complete"] --> ARTIFACTS_READY["Artifacts Available"]
    ARTIFACTS_READY --> MANUAL_DOWNLOAD["Manual Artifact Download"]
    MANUAL_DOWNLOAD --> DEPLOYMENT["Manual Deployment"]
    
    ARTIFACTS_READY --> RETENTION["Artifact Retention Policy"]
    RETENTION --> CLEANUP["Automatic Cleanup"]
```

**Note**: The provided workflow files show only the build and artifacts upload phases. Additional deployment workflows for automated release creation, development deployments, or commit-specific releases are not present in the current configuration files.

Sources: [.github/workflows/build.yml:41-46]()

## Trigger Conditions

The CI/CD pipeline is activated by repository push events, as defined in the workflow trigger configuration:

```yaml
on: [push]
```

This means the build process runs automatically whenever:
- Code is pushed to any branch
- New commits are added to existing branches
- Tags are pushed to the repository

The system does not currently include manual workflow dispatch or scheduled builds, focusing on push-triggered continuous integration.

Sources: [.github/workflows/build.yml:3]()

---

