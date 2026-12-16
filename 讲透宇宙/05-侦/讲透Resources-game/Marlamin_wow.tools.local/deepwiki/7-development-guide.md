<!-- source: DeepWiki mcp.deepwiki.com · repo Marlamin/wow.tools.local · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [.gitmodules](.gitmodules)
- [wow.tools.local.sln](wow.tools.local.sln)

</details>



This guide provides comprehensive information for developers who want to contribute to or extend wow.tools.local. It covers the development environment setup, project architecture, build processes, and contribution guidelines.

For information about using the application as an end user, see [Getting Started](#2). For detailed API documentation, see [API Reference](#4).

## Development Environment Setup

### Prerequisites

wow.tools.local requires the following development tools:

| Tool | Version | Purpose |
|------|---------|---------|
| .NET SDK | 9.0.x | Primary runtime and compilation |
| Git | Latest | Source control and submodule management |
| Visual Studio/VS Code | Latest | Recommended IDE |

### Repository Setup

The project uses git submodules extensively for modular architecture. Clone with recursive submodule initialization:

```bash
git clone --recursive https://github.com/Marlamin/wow.tools.local
```

If already cloned, initialize submodules:

```bash
git submodule update --init --recursive
```

### Building the Project

The solution uses standard .NET build processes:

```bash
dotnet restore
dotnet build
dotnet run
```

Sources: [wow.tools.local.sln:1-67](), [.github/workflows/dotnet.yml:46-49]()

## Project Structure and Dependencies

### Solution Architecture

The Visual Studio solution contains multiple interconnected projects organized as a main application with supporting libraries:

```mermaid
graph TB
    subgraph "Main Application"
        WTL["wow.tools.local<br/>(ASP.NET Core)"]
    end
    
    subgraph "Data Access Libraries"
        CascLib["CascLib<br/>(Archive Access)"]
        TACTSharp["TACTSharp<br/>(Alternative Access)"]
    end
    
    subgraph "Database Libraries"
        DBCD["DBCD<br/>(Database Reading)"]
        DBCDIO["DBCD.IO<br/>(I/O Operations)"]
    end
    
    subgraph "Processing Libraries"
        WoWFormatLib["WoWFormatLib<br/>(File Parsing)"]
        WoWNamingLib["WoWNamingLib<br/>(Auto Naming)"]
        DBDiffer["DBDiffer<br/>(Database Diffing)"]
    end
    
    WTL --> CascLib
    WTL --> TACTSharp
    WTL --> DBCD
    WTL --> DBCDIO
    WTL --> WoWFormatLib
    WTL --> WoWNamingLib
    WTL --> DBDiffer
    
    DBCD --> DBCDIO
```

### Git Submodules

The project uses six git submodules, each maintained as separate repositories:

| Submodule | Repository | Purpose |
|-----------|------------|---------|
| `CascLib` | Marlamin/CascLib | Primary CASC archive access |
| `DBCD` | wowdev/DBCD | Database file reading |
| `DBDiffer` | Marlamin/DBDiffer | Database comparison tools |
| `WoWFormatLib` | Marlamin/WoWFormatLib | Game file format parsing |
| `WoWNamingLib` | Marlamin/WoWNamingLib | Automatic file naming |
| `TACTSharp` | Marlamin/TACTSharp | Alternative CASC implementation |

### Dependency Management

Submodule updates require careful coordination:

```bash
# Update all submodules to latest
git submodule update --remote

# Update specific submodule
git submodule update --remote WoWFormatLib
```

Sources: [.gitmodules:1-19](), [wow.tools.local.sln:6-21]()

## Build System and CI/CD

### GitHub Actions Workflow

The project uses GitHub Actions for automated building and release management:

```mermaid
flowchart LR
    subgraph "Trigger"
        TagPush["Tag Push<br/>(Release)"]
    end
    
    subgraph "Release Creation"
        CreateRelease["create_release<br/>(softprops/action-gh-release)"]
    end
    
    subgraph "Multi-Platform Build"
        LinuxBuild["linux-x64<br/>(ubuntu-latest)"]
        WindowsBuild["win-x64<br/>(windows-latest)"]
        MacOSBuild["osx-x64<br/>(macos-latest)"]
    end
    
    subgraph "Build Steps"
        Checkout["Checkout<br/>(submodules: recursive)"]
        SetupDotNet["Setup .NET 9.0.x"]
        Restore["dotnet restore"]
        Publish["dotnet publish<br/>(self-contained)"]
        Test["dotnet test"]
        Archive["Zip Release"]
        Upload["Upload to Release"]
    end
    
    TagPush --> CreateRelease
    CreateRelease --> LinuxBuild
    CreateRelease --> WindowsBuild
    CreateRelease --> MacOSBuild
    
    LinuxBuild --> Checkout
    WindowsBuild --> Checkout
    MacOSBuild --> Checkout
    
    Checkout --> SetupDotNet
    SetupDotNet --> Restore
    Restore --> Publish
    Publish --> Test
    Test --> Archive
    Archive --> Upload
```

### Build Configuration

The workflow produces self-contained executables for three platforms:

| Platform | Runtime Target | Build Output |
|----------|----------------|--------------|
| Linux | `linux-x64` | `Release-linux-x64.zip` |
| Windows | `win-x64` | `Release-win-x64.zip` |
| macOS | `osx-x64` | `Release-osx-x64.zip` |

Key build parameters:
- **Framework**: `net9.0`
- **Configuration**: `Release`
- **Self-contained**: `true`
- **Submodules**: Recursively included

Sources: [.github/workflows/dotnet.yml:1-62]()

## Code Architecture Overview

### Service Layer Organization

The application follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Presentation Layer"
        Controllers["API Controllers<br/>(CASCController, ListfileController, etc.)"]
        StaticFiles["Static Web Content<br/>(HTML, JS, CSS)"]
    end
    
    subgraph "Service Layer"
        CASCService["CASCService<br/>(Primary data access)"]
        SettingsManager["SettingsManager<br/>(Configuration)"]
        Database["SQLite Database<br/>(Local storage)"]
    end
    
    subgraph "External Libraries"
        CascLibCore["CascLib.CascHandler"]
        TACTSharpCore["TACTSharp.Container"]
        DBCDCore["DBCD.Storage"]
        WoWFormatCore["WoWFormatLib.FileReaders"]
    end
    
    Controllers --> CASCService
    Controllers --> SettingsManager
    Controllers --> Database
    
    CASCService --> CascLibCore
    CASCService --> TACTSharpCore
    CASCService --> DBCDCore
    CASCService --> WoWFormatCore
```

### Key Components

The main application integrates several critical components:

| Component | Responsibility | Primary Classes |
|-----------|----------------|-----------------|
| CASC Access | File system interaction | `CASCService`, `CASCHandler` |
| Database Management | DBC/DB2 processing | `DBCManager`, `Storage` |
| File Processing | Content analysis | `WoWFormatLib.FileReaders` |
| Web API | HTTP endpoints | `CASCController`, `ListfileController` |
| Configuration | Settings management | `SettingsManager` |

Sources: Architecture diagrams, submodule references

## Testing and Quality Assurance

### Automated Testing

The CI/CD pipeline includes automated testing via `dotnet test`. Tests run after successful compilation but before artifact creation:

```bash
dotnet test --no-build --verbosity normal
```

### Development Testing

For local development testing:

```bash
# Run all tests
dotnet test

# Run with detailed output
dotnet test --verbosity detailed

# Run specific test project
dotnet test path/to/test/project
```

### Quality Gates

The build process enforces quality gates:
1. **Compilation**: Must compile without errors
2. **Testing**: All tests must pass
3. **Packaging**: Successfully create deployment artifacts

Sources: [.github/workflows/dotnet.yml:50-51]()

## Contributing Guidelines

### Development Workflow

1. **Fork and Clone**: Fork the repository and clone with submodules
2. **Branch Creation**: Create feature branches from `main`
3. **Development**: Make changes following project conventions
4. **Testing**: Ensure all tests pass locally
5. **Pull Request**: Submit PR with clear description

### Submodule Contributions

For changes requiring submodule updates:

1. **Upstream First**: Contribute to the upstream submodule repository
2. **Reference Update**: Update the submodule reference in main project
3. **Testing**: Verify compatibility with updated submodule
4. **Documentation**: Update relevant documentation

### Code Standards

- Follow .NET coding conventions
- Maintain API compatibility
- Include appropriate error handling
- Document public interfaces
- Test new functionality

### Release Process

Releases are automated through GitHub Actions:
1. **Tag Creation**: Create and push a version tag
2. **Automated Build**: CI/CD builds multi-platform releases
3. **Artifact Publishing**: Binaries automatically uploaded to GitHub Releases

Sources: [.github/workflows/dotnet.yml:3-6](), [.gitmodules:1-19]()

---

