<!-- source: DeepWiki mcp.deepwiki.com · repo LavaGang/MelonLoader · page 6 Building and Contributing · fetched 2026-11-16 -->

# Building and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Directory.Build.props](Directory.Build.props)

</details>



This document provides guidance for developers who want to build MelonLoader from source or contribute to the project. It covers development environment setup, build processes, and contribution guidelines.

For detailed instructions specific to each platform, see [Building for Different Platforms](#6.1).

## Prerequisites

Before you begin, you'll need the following tools installed:

- .NET SDK 9.0 or newer (as specified in [.github/workflows/build.yml:24]())
- Git
- Visual Studio 2022, Visual Studio Code, or another .NET-compatible IDE

## Setting Up the Development Environment

1. Clone the repository:
   ```
   git clone https://github.com/LavaGang/MelonLoader.git
   cd MelonLoader
   ```

2. Restore dependencies:
   ```
   dotnet restore
   ```

## Building MelonLoader

### Basic Build Commands

MelonLoader supports building for different platforms and configurations:

For Windows x64 (Release):
```
dotnet build -c Release -p:RID="win-x64"
```

For Windows x86 (Release):
```
dotnet build -c Release -p:RID="win-x86"
```

For Linux x64 (Release):
```
dotnet build -c Release -p:RID="linux-x64"
```

For Debug configuration, replace `Release` with `Debug`.

### Output Location

Compiled binaries are placed in the `Output` directory following this structure:
```
Output/[Configuration]/[Platform]
```

For example, a Windows x64 Release build would be at `Output/Release/win-x64`.

## Build System Architecture

### Build Configuration Flow

```mermaid
graph TD
    A["Directory.Build.props"] --> B["MSBuild Configuration"]
    C["dotnet CLI"] --> B
    B --> D["Platform-specific Build"]
    
    D --> E["win-x64 Build (-p:RID=win-x64)"]
    D --> F["win-x86 Build (-p:RID=win-x86)"]
    D --> G["linux-x64 Build (-p:RID=linux-x64)"]
    
    E & F & G --> H["MLOutDir (Output/$(Configuration)/$(RuntimeIdentifier))"]
    
    I[".github/workflows/build.yml"] --> J["GitHub Actions CI"]
    J --> K["build_windows Job"]
    J --> L["build_linux Job"]
    K & L --> M["Upload Artifacts"]
    
    N["dotnet pack"] --> O["LavaGang.MelonLoader NuGet Package"]
```

Sources: [Directory.Build.props](), [.github/workflows/build.yml]()

### Build Process Flow

```mermaid
flowchart TD
    A["dotnet restore"] --> B["Configure Build Properties"]
    B --> C["Read Directory.Build.props"]
    C --> D["Set Platform-Specific Settings"]
    D --> E["Compile Core Components"]
    E --> F["Compile Platform-Specific Components"]
    F --> G["Copy Resources"]
    G --> H["Package Output Files"]
    
    subgraph "Platform-Specific Compilation"
        D --> I["win-x64 (WINDOWS, X64 constants)"]
        D --> J["win-x86 (WINDOWS constants)"]
        D --> K["linux-x64 (LINUX, X64 constants)"]
    end
```

Sources: [Directory.Build.props:24-39](), [.github/workflows/build.yml:29-30](), [.github/workflows/build.yml:88-89]()

## Project Configuration Details

MelonLoader uses MSBuild properties to configure the build process:

| Property | Description | Values |
|----------|-------------|--------|
| Version | Current version | 0.7.0 |
| Il2CppInteropVersion | Il2CppInterop dependency version | 1.4.6-ci.579 |
| RuntimeIdentifier | Target platform | win-x64, win-x86, linux-x64 |
| Configuration | Build configuration | Debug, Release |
| MLOutDir | Output directory | $(SolutionDir)/Output/$(Configuration)/$(RuntimeIdentifier) |
| DefineConstants | Platform-specific constants | X64, WINDOWS, LINUX |

Sources: [Directory.Build.props:2-39]()

## Platform-Specific Configurations

The build system adjusts settings based on the target platform:

### Windows-specific Settings
For Windows builds (`win-x64`, `win-x86`):
- Defines the `WINDOWS` constant
- Uses `.lib` file extension for libraries

### Linux-specific Settings
For Linux builds (`linux-x64`):
- Defines the `LINUX` constant
- Uses `lib` prefix and `.a` extension for libraries

### Architecture-specific Settings
For x64 architectures, the `X64` constant is defined.

Sources: [Directory.Build.props:24-39]()

## Contributing to MelonLoader

### Contribution Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Build with dotnet build"]
    E --> F["Test Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["CI Builds via GitHub Actions"]
    I --> J["Code Review"]
    J --> K["Merge to Target Branch"]
```

### Pull Request Guidelines

When submitting a pull request:
- Ensure your code follows the project's coding style
- Add tests for new functionality
- Verify all existing tests pass
- Provide a clear description of the changes

The CI workflow automatically builds your changes for all supported platforms.

## Continuous Integration

MelonLoader uses GitHub Actions for continuous integration. The workflow builds the project for all supported platforms when changes are pushed to main branches (master, alpha-development, v0.6.0-rewrite) or when a pull request targets these branches.

### CI Build Process Diagram

```mermaid
flowchart TD
    A["GitHub Push/PR"] --> B["Trigger GitHub Actions"]
    B --> C[".github/workflows/build.yml"]
    
    C --> D["build_windows Job"]
    C --> E["build_linux Job"]
    
    D --> F["dotnet restore"]
    F --> G["Build Debug win-x64"]
    F --> H["Build Release win-x64"]
    F --> I["Build Debug win-x86"]
    F --> J["Build Release win-x86"]
    F --> K["Pack NuGet"]
    
    E --> L["dotnet restore"]
    L --> M["Build Debug linux-x64"]
    L --> N["Build Release linux-x64"]
    
    G --> O["Upload MelonLoader.Windows.x64.CI.Debug"]
    H --> P["Upload MelonLoader.Windows.x64.CI.Release"]
    I --> Q["Upload MelonLoader.Windows.x86.CI.Debug"]
    J --> R["Upload MelonLoader.Windows.x86.CI.Release"]
    K --> S["Upload MelonLoader.NuGet"]
    
    M --> T["Upload MelonLoader.Linux.x64.CI.Debug"]
    N --> U["Upload MelonLoader.Linux.x64.CI.Release"]
```

Sources: [.github/workflows/build.yml:15-103]()

## Creating a NuGet Package

To create a NuGet package:
```
dotnet pack -c Release
```

The package will be created in the output directory with the name format `LavaGang.MelonLoader.[version].nupkg`.

Sources: [.github/workflows/build.yml:65-72]()

## Versioning

MelonLoader uses semantic versioning. The current version is 0.7.0, defined in configuration files.

For CI builds (automated builds triggered by pushes or pull requests), a build number is appended to the version, creating versions like `0.7.0.123` or `0.7.0-ci.123`.

For manually triggered workflow builds, the version remains as the base version (e.g., `0.7.0`).

Sources: [Directory.Build.props:3](), [.github/workflows/build.yml:5-6](), [.github/workflows/build.yml:30]()

## Build Outputs

The build process produces different outputs depending on configuration and platform:

### Windows Builds (x64 and x86)
Produces:
- Bootstrapper DLLs
- Core MelonLoader libraries
- Support modules for different Unity backends

### Linux Builds (x64)
Produces Linux-compatible versions with appropriate native libraries.

### NuGet Package
Contains:
- Core MelonLoader libraries
- Dependencies
- Bootstrap files
- Used primarily for developer integration

## Common Build Issues and Solutions

### Missing Dependencies
If you encounter dependency errors, ensure you've run `dotnet restore` before building.

### Platform-Specific Issues
When building for a different platform than your host OS:
- On Windows: Linux builds might require WSL
- On Linux: Windows builds might have compatibility issues

For specific platform build instructions, see [Building for Different Platforms](#6.1).

---

