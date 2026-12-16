<!-- source: DeepWiki mcp.deepwiki.com · repo lucasg/Dependencies · page 5 Building and Deployment · fetched 2026-11-16 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dependencies.sln](Dependencies.sln)
- [Deploy-Dependencies.ps1](Deploy-Dependencies.ps1)
- [appveyor.yml](appveyor.yml)
- [nuget.config](nuget.config)
- [test/manifest-regress/DevicePairingFolder.dll](test/manifest-regress/DevicePairingFolder.dll)
- [test/manifest-regress/SystemSettings.exe](test/manifest-regress/SystemSettings.exe)
- [test/manifest-regress/Test-ManifestRegress.ps1](test/manifest-regress/Test-ManifestRegress.ps1)
- [test/manifest-regress/changepk.exe](test/manifest-regress/changepk.exe)
- [test/manifest-regress/schedsvc.dll.manifest](test/manifest-regress/schedsvc.dll.manifest)

</details>



This document provides a comprehensive overview of the build process and deployment workflow for the Dependencies project. It covers the build environment, configuration options, continuous integration setup, and deployment mechanisms used to create and distribute the application.

## Build Environment

Dependencies is built using Visual Studio on Windows, with AppVeyor serving as the continuous integration platform. The build system supports multiple configurations and targets both x86 and x64 platforms.

### Requirements

- Visual Studio 2019 (primary supported version)
- Windows SDK
- NuGet package manager for .NET dependencies
- PowerShell (for deployment scripts)

```mermaid
graph TD
    subgraph "Build Environment"
        VS["Visual Studio 2019"]
        AppVeyor["AppVeyor CI"]
        NuGet["NuGet Package Manager"]
        PS["PowerShell"]
    end
    
    subgraph "Build Process"
        Restore["Restore NuGet Packages"]
        Build["Build Solution"]
        Test["Run Tests"]
        Package["Create Packages"]
    end
    
    VS --> Build
    NuGet --> Restore
    Restore --> Build
    Build --> Test
    Test --> Package
    PS --> Package
    AppVeyor --> Restore
    AppVeyor --> Build
    AppVeyor --> Test
    AppVeyor --> Package
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef env fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class VS,AppVeyor,NuGet,PS env;
    class Restore,Build,Test,Package process;
```

Sources: [appveyor.yml:31-42](), [Dependencies.sln:1-5]()

## Solution Structure

The Dependencies solution comprises several projects that work together to provide PE file analysis functionality.

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["DependenciesGui.csproj"]
        CLI["Dependencies.csproj"]
    end
    
    subgraph "Core Libraries"
        DLib["DependenciesLib.csproj"]
        CP["ClrPhlib.vcxproj"]
    end
    
    subgraph "Third Party"
        PH["phlib.vcxproj"]
        DG["Dragablz.net45.csproj"]
        DM["demumble.vcxproj"]
        LD["llvm-demangle.vcxproj"]
    end
    
    subgraph "Tests"
        DT["demangler-test.csproj"]
        BT["binarycache-test.csproj"]
    end
    
    GUI --> DLib
    CLI --> DLib
    DLib --> CP
    CP --> PH
    CP --> DM
    CP --> LD
    
    classDef project fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class GUI,CLI,DLib,CP,PH,DG,DM,LD,DT,BT project;
```

Sources: [Dependencies.sln:6-190]()

## Build Configurations

The project supports multiple build configurations targeting different environments and debugging needs.

| Configuration | Platform | Purpose | Debug Symbols | Output |
|---------------|----------|---------|--------------|--------|
| Debug         | x86      | Development and testing | Yes | bin/Debugx86 |
| Debug         | x64      | Development and testing | Yes | bin/Debugx64 |
| Release       | x86      | Distribution | No | bin/Releasex86 |
| Release       | x64      | Distribution | No | bin/Releasex64 |

Sources: [appveyor.yml:2-30](), [Dependencies.sln:45-54]()

## Continuous Integration

Dependencies uses AppVeyor for continuous integration, ensuring that every commit is built and tested automatically.

### AppVeyor CI Configuration

The CI workflow is defined in `appveyor.yml` and includes:

1. Building both Debug and Release configurations for x86 and x64 platforms
2. Different build behavior based on branch type (master vs. PR branches)
3. Deployment to GitHub Releases for tagged commits

```mermaid
flowchart TD
    Start([CI Starts]) --> Clone["Clone Repository"]
    Clone --> Restore["Restore NuGet Packages"]
    Restore --> BuildCheck{"Branch Type?"}
    BuildCheck -->|"Master Branch"| BuildAll["Build All Configurations"]
    BuildCheck -->|"PR Branch"| BuildRegular["Build Regular Configurations"]
    
    BuildAll --> Tests["Run Tests"]
    BuildRegular --> Tests
    
    Tests --> Package["Create Deployment Packages"]
    Package --> UploadArtifacts["Upload Artifacts to AppVeyor"]
    
    UploadArtifacts --> CheckTag{"Is Tagged\nCommit?"}
    CheckTag -->|"Yes"| DeployRelease["Deploy to GitHub Releases"]
    CheckTag -->|"No"| End([End])
    DeployRelease --> End
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef decision fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef terminal fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Start,End terminal;
    class BuildCheck,CheckTag decision;
    class Clone,Restore,BuildAll,BuildRegular,Tests,Package,UploadArtifacts,DeployRelease process;
```

Sources: [appveyor.yml:6-30](), [appveyor.yml:53-64]()

### Build Steps

The AppVeyor CI performs these steps during the build process:

1. **Pre-build**: 
   - Restores NuGet packages

2. **Build**:
   - Builds the Dependencies.sln solution in the specified configuration

3. **Test**:
   - Runs regression tests
   - Executes the deployment script

4. **Deployment**:
   - Creates and uploads artifacts
   - Deploys to GitHub Releases when appropriate

Sources: [appveyor.yml:77-84](), [appveyor.yml:86-93]()

## Dependency Management

Dependencies integrates multiple external components and ensures they're properly included in the final distribution.

### External Dependencies

The `Deploy-Dependencies.ps1` script is responsible for gathering external components needed for the application to function:

1. **Process Hacker binaries**:
   - Downloads PeView from Process Hacker CI builds
   - Verifies the binary with SHA256 hash

2. **System DLLs**:
   - Bundles dbghelp.dll for symbol handling

3. **Runtime files**:
   - Identifies and includes MSVC redistributable DLLs
   - Bundles Universal CRT components for Release builds

Sources: [Deploy-Dependencies.ps1:1-148]()

## Packaging Process

The deployment script `Deploy-Dependencies.ps1` creates distribution packages by:

1. Collecting all required dependencies
2. Running regression tests to ensure quality
3. Creating ZIP archives with appropriate content

```mermaid
flowchart TD
    Start([Start Packaging]) --> BuildBin["Build Dependencies Binaries"]
    BuildBin --> DownloadPeview["Download PeView Binary"]
    DownloadPeview --> CollectSysDlls["Collect System DLLs"]
    
    CollectSysDlls --> CollectRuntime["Collect Runtime DLLs"]
    CollectRuntime --> IsRelease{"Is Release\nBuild?"}
    IsRelease -->|"Yes"| AddUCRT["Add Universal CRT DLLs"]
    IsRelease -->|"No"| SkipUCRT["Skip Universal CRT"]
    
    AddUCRT --> RunTests["Run Regression Tests"]
    SkipUCRT --> RunTests
    
    RunTests --> IsDebug{"Is Debug\nBuild?"}
    IsDebug -->|"Yes"| CreateDebugZip["Create ZIP with Debug Components"]
    IsDebug -->|"No"| CreateReleaseZips["Create Release ZIPs\n(with and without PeView)"]
    
    CreateDebugZip --> End([End Packaging])
    CreateReleaseZips --> End
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef decision fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef terminal fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Start,End terminal;
    class IsRelease,IsDebug decision;
    class BuildBin,DownloadPeview,CollectSysDlls,CollectRuntime,AddUCRT,SkipUCRT,RunTests,CreateDebugZip,CreateReleaseZips process;
```

Sources: [Deploy-Dependencies.ps1:150-195]()

### Package Artifacts

The deployment script creates different ZIP packages depending on the build configuration:

| Configuration | Artifact | Contents |
|---------------|----------|----------|
| Debug (x86/x64) | Dependencies_[platform]_Debug.zip | Binaries, PDBs, DLLs, tests, PeView, dependencies |
| Release (x86/x64) | Dependencies_[platform]_Release.zip | Binaries, DLLs, PeView, dependencies |
| Release (x86/x64) | Dependencies_[platform]_Release_(without peview.exe).zip | Binaries, DLLs, dependencies (no PeView) |

Sources: [Deploy-Dependencies.ps1:188-195]()

## Testing Framework

The build process integrates testing to ensure the quality of the final product.

### Regression Tests

The `Run-RegressTests` function in `Deploy-Dependencies.ps1` performs several tests:

1. **Basic functionality tests**:
   - Known DLL listing
   - ApiSet listing
   - SxS manifest reading

2. **Manifest Regression Tests**:
   - Tests manifest parsing for various scenarios
   - Verifies correct handling of malformed manifests
   - Tests embedded manifests with resource index > 1
   - Tests manifests with special characters in attributes

Sources: [Deploy-Dependencies.ps1:150-170](), [test/manifest-regress/Test-ManifestRegress.ps1:1-75]()

## GitHub Deployment

When tagged commits are pushed to the repository, the CI automatically creates GitHub releases:

1. The appropriate ZIP artifacts are attached to the release
2. The release is named using the tag version
3. The release is published as a non-draft, non-prerelease

Sources: [appveyor.yml:54-64]()

## APPX Packaging (Disabled)

The project previously supported Windows Store APPX packaging, but this feature is currently commented out in the deployment script.

Sources: [Deploy-Dependencies.ps1:197-210]()

## Conclusion

The Dependencies project uses a well-structured build and deployment process that ensures consistency across platforms and configurations. The AppVeyor CI/CD pipeline automates building, testing, and releasing new versions, while the deployment script handles the complexity of bundling all necessary dependencies for end-user installation.

For more detailed information about specific components, please refer to:
- [CLI Tool (Dependencies.exe)](#2.1) for command-line interface details
- [GUI Tool (DependenciesGui.exe)](#2.2) for graphical interface details
- [Testing](#5.2) for more in-depth testing information
- [Deployment Scripts](#5.3) for deployment script details

---

