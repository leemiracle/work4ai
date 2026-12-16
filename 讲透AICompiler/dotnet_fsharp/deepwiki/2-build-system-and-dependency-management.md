<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/fsharp · page 2 Build System and Dependency Management · fetched 2026-11-17 -->

# Build System and Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Directory.Build.props](Directory.Build.props)
- [Directory.Build.targets](Directory.Build.targets)
- [FSharpTests.Directory.Build.props](FSharpTests.Directory.Build.props)
- [azure-pipelines.yml](azure-pipelines.yml)
- [build.sh](build.sh)
- [eng/Build.ps1](eng/Build.ps1)
- [eng/DotNetBuild.props](eng/DotNetBuild.props)
- [eng/SourceBuildPrebuiltBaseline.xml](eng/SourceBuildPrebuiltBaseline.xml)
- [eng/Version.Details.xml](eng/Version.Details.xml)
- [eng/Versions.props](eng/Versions.props)
- [eng/build-utils.ps1](eng/build-utils.ps1)
- [eng/build.sh](eng/build.sh)
- [eng/common/build.ps1](eng/common/build.ps1)
- [eng/common/build.sh](eng/common/build.sh)
- [eng/common/core-templates/job/source-build.yml](eng/common/core-templates/job/source-build.yml)
- [eng/common/core-templates/steps/source-build.yml](eng/common/core-templates/steps/source-build.yml)
- [eng/common/cross/build-rootfs.sh](eng/common/cross/build-rootfs.sh)
- [eng/common/cross/toolchain.cmake](eng/common/cross/toolchain.cmake)
- [eng/common/generate-locproject.ps1](eng/common/generate-locproject.ps1)
- [eng/common/init-tools-native.ps1](eng/common/init-tools-native.ps1)
- [eng/common/native/init-compiler.sh](eng/common/native/init-compiler.sh)
- [eng/common/post-build/publish-using-darc.ps1](eng/common/post-build/publish-using-darc.ps1)
- [eng/common/sdk-task.ps1](eng/common/sdk-task.ps1)
- [eng/common/sdl/packages.config](eng/common/sdl/packages.config)
- [eng/common/templates/job/job.yml](eng/common/templates/job/job.yml)
- [eng/common/templates/job/onelocbuild.yml](eng/common/templates/job/onelocbuild.yml)
- [eng/common/templates/job/publish-build-assets.yml](eng/common/templates/job/publish-build-assets.yml)
- [eng/common/templates/job/source-build.yml](eng/common/templates/job/source-build.yml)
- [eng/common/templates/job/source-index-stage1.yml](eng/common/templates/job/source-index-stage1.yml)
- [eng/common/templates/jobs/jobs.yml](eng/common/templates/jobs/jobs.yml)
- [eng/common/templates/post-build/common-variables.yml](eng/common/templates/post-build/common-variables.yml)
- [eng/common/templates/post-build/post-build.yml](eng/common/templates/post-build/post-build.yml)
- [eng/common/templates/post-build/setup-maestro-vars.yml](eng/common/templates/post-build/setup-maestro-vars.yml)
- [eng/common/tools.ps1](eng/common/tools.ps1)
- [eng/common/tools.sh](eng/common/tools.sh)
- [eng/release/insert-into-vs.yml](eng/release/insert-into-vs.yml)
- [eng/release/scripts/GetAssemblyVersions.ps1](eng/release/scripts/GetAssemblyVersions.ps1)
- [eng/release/scripts/GetDefaultConfigVersions.ps1](eng/release/scripts/GetDefaultConfigVersions.ps1)
- [eng/release/scripts/GetPublishUrls.ps1](eng/release/scripts/GetPublishUrls.ps1)
- [eng/test-determinism.cmd](eng/test-determinism.cmd)
- [eng/test-determinism.ps1](eng/test-determinism.ps1)
- [global.json](global.json)
- [proto.proj](proto.proj)
- [setup/Swix/Directory.Build.targets](setup/Swix/Directory.Build.targets)
- [tests/AheadOfTime/Trimming/SelfContained_Trimming_Test/SelfContained_Trimming_Test.fsproj](tests/AheadOfTime/Trimming/SelfContained_Trimming_Test/SelfContained_Trimming_Test.fsproj)
- [tests/AheadOfTime/Trimming/StaticLinkedFSharpCore_Trimming_Test/StaticLinkedFSharpCore_Trimming_Test.fsproj](tests/AheadOfTime/Trimming/StaticLinkedFSharpCore_Trimming_Test/StaticLinkedFSharpCore_Trimming_Test.fsproj)
- [tests/AheadOfTime/Trimming/check.ps1](tests/AheadOfTime/Trimming/check.ps1)
- [tests/fsharpqa/Source/KnownFail.txt](tests/fsharpqa/Source/KnownFail.txt)

</details>



This document provides a detailed overview of the build system and dependency management infrastructure used in the F# compiler repository. It explains how the build process works, how dependencies are managed, and how the CI/CD pipeline is configured.

For information about the compiler itself, see [F# Compiler Overview](#1).

## Build System Architecture

The F# repository uses a sophisticated build system based on the .NET Arcade SDK for consistent builds across different environments. The build system orchestrates the entire pipeline from compilation to testing and packaging.

```mermaid
flowchart TD
    subgraph "Entry Points"
        build_cmd["build.cmd (Windows)"]
        build_sh["build.sh (Linux/macOS)"]
    end

    subgraph "Core Build Scripts"
        eng_build_ps1["eng/Build.ps1"]
        eng_build_sh["eng/build.sh"]
    end

    subgraph "Configuration Files"
        global_json["global.json"]
        versions_props["eng/Versions.props"]
        version_details["eng/Version.Details.xml"]
    end

    subgraph "Common Tools"
        common_tools_ps1["eng/common/tools.ps1"]
        common_tools_sh["eng/common/tools.sh"]
        build_utils["eng/build-utils.ps1"]
    end

    build_cmd --> eng_build_ps1
    build_sh --> eng_build_sh
    
    eng_build_ps1 --> common_tools_ps1
    eng_build_ps1 --> build_utils
    eng_build_sh --> common_tools_sh
    
    common_tools_ps1 --> global_json
    common_tools_sh --> global_json
    
    eng_build_ps1 --> versions_props
    eng_build_sh --> versions_props
    eng_build_ps1 --> version_details
    eng_build_sh --> version_details
```

Sources:
- `build.sh`
- `eng/Build.ps1`
- `eng/build.sh`
- `eng/common/tools.ps1`
- `eng/common/tools.sh`
- `eng/build-utils.ps1`
- `global.json`
- `eng/Versions.props`
- `eng/Version.Details.xml`

## Build Process

The F# build process follows a specific sequence of operations to ensure consistent and reliable builds.

```mermaid
flowchart TD
    initTools["Initialize Toolset"]
    restore["Restore Packages"]
    bootstrap["Bootstrap Compiler (Proto)"]
    build["Build Solutions"]
    sign["Sign Assemblies"]
    verify["Verify Versions/Symbols"]
    pack["Create Packages"]
    test["Run Tests"]
    publish["Publish Artifacts"]

    initTools --> restore
    restore --> bootstrap
    bootstrap --> build
    build --> verify
    verify --> sign
    sign --> pack
    pack --> test
    test --> publish
```

Sources:
- `eng/Build.ps1:515-738`
- `eng/build.sh:335-361`

### Entry Points

The build process starts with the appropriate script for your environment:

- **Windows**: `build.cmd`
- **Linux/macOS**: `build.sh`

These entry scripts delegate to the platform-specific build scripts in the `eng` directory.

Sources:
- `build.sh:16`

### Build Arguments

The build scripts accept several arguments to control the build process:

| Argument | Description |
|----------|-------------|
| `--configuration <value>` | Build configuration: Debug or Release |
| `--verbosity <value>` | MSBuild verbosity level |
| `--restore` | Restore dependencies |
| `--build` | Build the solution |
| `--rebuild` | Rebuild the solution |
| `--pack` | Create NuGet packages |
| `--sign` | Sign the binaries |
| `--publish` | Publish build artifacts |
| `--bootstrap` | Force build of bootstrap compiler |
| `--test` | Run tests |
| `--ci` | Indicates running on CI server |
| `--binaryLog` | Enable binary logging |

Sources:
- `eng/Build.ps1:86-142`
- `eng/build.sh:8-44`

### Bootstrap Process

The F# compiler uses a bootstrapping approach where a minimal "Proto" compiler is built first, which is then used to build the full compiler.

The bootstrap compiler is built by:

1. Building tools (fslex, fsyacc)
2. Building a minimal compiler (fsc)
3. Using this to compile the rest of the codebase

Sources:
- `eng/Build.ps1:558-561`
- `proto.proj:18-36`

### Build Targets

The main build targets include:

- **FSharp.sln**: Standard build that includes all F# components
- **VisualFSharp.sln**: Build that includes Visual Studio integration
- **Microsoft.FSharp.Compiler.sln**: Product-only build for compiler components
- **FSharp.Benchmarks.sln**: Used when building benchmarks

Sources:
- `eng/Build.ps1:562-589`
- `eng/build.sh:237-249`

## Dependency Management

The F# repository manages dependencies through multiple mechanisms to ensure consistent versioning across the codebase.

```mermaid
flowchart TD
    subgraph "Dependency Definition Files"
        global_json["global.json"]
        versions_props["eng/Versions.props"]
        version_details["eng/Version.Details.xml"]
    end

    subgraph "Dependency Types"
        sdk["SDK Dependencies"]
        toolset["Toolset Dependencies"]
        product["Product Dependencies"]
        vs["Visual Studio Dependencies"]
        packages["NuGet Packages"]
    end

    global_json --> sdk
    global_json --> toolset
    versions_props --> product
    versions_props --> vs
    versions_props --> packages
    version_details --> product
    version_details --> toolset

    subgraph "Main Toolset Dependencies"
        dotnet["dotnet SDK (9.0.202)"]
        arcade["Arcade SDK (9.0.0-beta.25208.6)"]
        msbuild["MSBuild (17.13.0)"]
        vs_components["VS Components"]
    end

    toolset --> dotnet
    toolset --> arcade
    toolset --> msbuild
    toolset --> vs_components
```

Sources:
- `global.json`
- `eng/Versions.props`
- `eng/Version.Details.xml`

### Global.json Configuration

The `global.json` file defines the primary tooling dependencies:

```json
{
  "sdk": {
    "version": "9.0.202",
    "allowPrerelease": true
  },
  "tools": {
    "dotnet": "9.0.202",
    "vs": {
      "version": "17.8",
      "components": [
        "Microsoft.VisualStudio.Component.FSharp"
      ]
    },
    "xcopy-msbuild": "17.13.0"
  },
  "native-tools": {
    "perl": "5.38.2.2"
  },
  "msbuild-sdks": {
    "Microsoft.DotNet.Arcade.Sdk": "9.0.0-beta.25208.6",
    "Microsoft.DotNet.Helix.Sdk": "8.0.0-beta.23255.2"
  }
}
```

Sources:
- `global.json:1-23`

### Versions.props

The `eng/Versions.props` file defines version numbers for F# components and external dependencies:

- F# language version
- FSharp.Core version
- FSharp.Compiler.Service version
- External dependencies (Roslyn, Visual Studio, MSBuild, etc.)

The file uses properties like:

```xml
<FSMajorVersion>9</FSMajorVersion>
<FSMinorVersion>0</FSMinorVersion>
<FSBuildVersion>300</FSBuildVersion>
<FSRevisionVersion>0</FSRevisionVersion>
```

Sources:
- `eng/Versions.props:11-211`

### Version.Details.xml

The `eng/Version.Details.xml` file specifies detailed dependency information including source repositories, commit SHAs, and version numbers:

```xml
<Dependencies>
  <ProductDependencies>
    <Dependency Name="Microsoft.Build" Version="17.13.24">
      <Uri>https://github.com/dotnet/msbuild</Uri>
      <Sha>7a09d5ee44eb217e9c1ae0bab242c79c70423577</Sha>
    </Dependency>
    <!-- Other dependencies -->
  </ProductDependencies>
  <ToolsetDependencies>
    <Dependency Name="Microsoft.DotNet.Arcade.Sdk" Version="9.0.0-beta.25208.6">
      <Uri>https://github.com/dotnet/arcade</Uri>
      <Sha>aa61e8c20a869bcc994f8b29eb07d927d2bec6f4</Sha>
    </Dependency>
    <!-- Other toolset dependencies -->
  </ToolsetDependencies>
</Dependencies>
```

Sources:
- `eng/Version.Details.xml:1-76`

### NuGet Package References

NuGet package references are centrally managed in `eng/Versions.props` and referenced in project files. This ensures consistent versioning across the codebase. The system supports both direct package references and transitive dependencies.

Sources:
- `eng/Versions.props:86-211`
- `Directory.Build.targets:13-17`

## CI/CD Pipeline

The F# repository uses Azure DevOps for continuous integration and delivery.

```mermaid
flowchart TD
    trigger["Trigger:\n- PR\n- Main\n- Feature/*\n- Release/*"]
    variables["Set Variables:\n- FSharpReleaseBranchName\n- VSInsertionTargetBranchName"]
    
    build_stage["Build Stage"]
    post_build["Post-Build Stage"]
    vs_insertion["VS Insertion Stage"]
    
    subgraph "Build Jobs"
        signed_build["Full Signed Build"]
        one_loc["Localization (conditional)"]
    end
    
    subgraph "Build Steps"
        restore_tools["Restore Internal Tools"]
        ci_build["Run CIBuild.cmd"]
        publish_artifacts["Publish Artifacts"]
        publish_symbols["Publish Symbols"]
        upload_vsts["Upload VSTS Drop"]
    end
    
    trigger --> variables
    variables --> build_stage
    
    build_stage --> one_loc
    build_stage --> signed_build
    
    signed_build --> restore_tools
    restore_tools --> ci_build
    ci_build --> publish_artifacts
    publish_artifacts --> publish_symbols
    publish_symbols --> upload_vsts
    
    signed_build --> post_build
    post_build --> vs_insertion
```

Sources:
- `azure-pipelines.yml:1-241`

### Pipeline Configuration

The Azure Pipelines configuration is defined in `azure-pipelines.yml` and includes:

- **Triggers**: Main branch, feature branches, release branches
- **Variables**: Configuration for release branches and VS insertion
- **Build Stage**: Compiles, tests, and packages the code
- **Post-Build Stage**: Validates and publishes the build artifacts
- **VS Insertion Stage**: Inserts the build into Visual Studio

Sources:
- `azure-pipelines.yml:1-42`
- `azure-pipelines.yml:83-202`
- `azure-pipelines.yml:205-229`
- `azure-pipelines.yml:232-240`

### Build Validation

The CI pipeline performs several validation checks:

- **Binary Verification**: Ensures binaries are correctly signed
- **Assembly Version Checks**: Verifies assembly versions match expected values
- **Test Execution**: Runs unit tests, integration tests, and other test suites
- **Package Validation**: Verifies NuGet packages are correctly formed

Sources:
- `eng/Build.ps1:590-596`
- `azure-pipelines.yml:151-158`

### VS Insertion Process

The F# repository has a specific process for inserting builds into Visual Studio:

1. Build artifacts are uploaded to VSTS Drop
2. A VS insertion PR is created
3. The PR is automatically completed based on configuration

This is controlled through the `eng/release/insert-into-vs.yml` template.

Sources:
- `azure-pipelines.yml:232-240`
- `eng/release/insert-into-vs.yml:1-77`

## Build System Extension Points

The build system provides several extension points for customization:

1. **Directory.Build.props/targets**: Global properties and targets for all projects
2. **Custom MSBuild Targets**: Additional build targets in the `eng` directory
3. **Build Command Arguments**: Command-line arguments for controlling the build

Sources:
- `Directory.Build.props:1-97`
- `Directory.Build.targets:1-43`
- `eng/Build.ps1:17-76`

## Source-Only and Product Builds

The F# repository supports special build modes:

1. **Source-Only Build**: Used when building as part of the .NET source build
2. **Product Build**: Used when building as part of the full .NET product

These modes are controlled by the `--sourceBuild` and `--productBuild` arguments and affect which components are built and how they're configured.

Sources:
- `eng/build.sh:166-172`
- `eng/Build.ps1:71-72`
- `eng/DotNetBuild.props:1-36`

## Build Artifacts

The build process produces several types of artifacts:

| Artifact Type | Description | Location |
|---------------|-------------|----------|
| Binaries | Compiled assemblies | `artifacts/bin/` |
| Packages | NuGet packages | `artifacts/packages/` |
| VSSetup | Visual Studio integration components | `artifacts/VSSetup/` |
| Symbols | Debug symbols | `artifacts/SymStore/` |
| Logs | Build logs | `artifacts/log/` |

Sources:
- `azure-pipelines.yml:159-190`
- `eng/Build.ps1:30-34`

## Common Build Scenarios

### Local Development Build

For local development, the simplest approach is:

Windows:
```
build.cmd -restore -build
```

Linux/macOS:
```
./build.sh --restore --build
```

Sources:
- `build.sh:16`

### Full Build with Tests

To run a full build with tests:

Windows:
```
build.cmd -restore -build -test
```

Linux/macOS:
```
./build.sh --restore --build --test
```

Sources:
- `eng/Build.ps1:159-185`
- `eng/build.sh:337-345`

### Creating NuGet Packages

To create NuGet packages:

Windows:
```
build.cmd -restore -build -pack
```

Linux/macOS:
```
./build.sh --restore --build --pack
```

Sources:
- `eng/Build.ps1:30-31`
- `eng/build.sh:130-132`

## Conclusion

The F# compiler repository uses a sophisticated build system that leverages the .NET Arcade SDK for consistent builds. The dependency management approach ensures that all dependencies are explicitly versioned and tracked. The CI/CD pipeline automates building, testing, and publishing the F# compiler and related tools.

For more information about the F# compiler architecture, see [F# Compiler Core Architecture](#3).

---

