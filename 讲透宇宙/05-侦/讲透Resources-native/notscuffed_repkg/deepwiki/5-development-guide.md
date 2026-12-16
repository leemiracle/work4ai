<!-- source: DeepWiki mcp.deepwiki.com · repo notscuffed/repkg · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [RePKG.Application/RePKG.Application.csproj](RePKG.Application/RePKG.Application.csproj)
- [RePKG.Tests/RePKG.Tests.csproj](RePKG.Tests/RePKG.Tests.csproj)
- [RePKG/RePKG.csproj](RePKG/RePKG.csproj)
- [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)

</details>



## Purpose and Scope

This guide is intended for developers who want to understand, extend, or contribute to the RePKG codebase. It provides information about the project structure, development environment setup, testing framework, and third-party dependencies. For detailed information about specific subsystems, please refer to the relevant sections:

- For command-line usage, see [Command-Line Interface](#2)
- For texture processing details, see [Texture Processing](#4)
- For package handling, see [Package Processing](#3)

## Project Setup

### Repository Structure

RePKG follows a multi-project solution structure that separates concerns and promotes maintainability.

```mermaid
graph TD
    subgraph "Solution Structure"
        ROOT["Repository Root"]
        REPKG["RePKG - Command-line executable"]
        APP["RePKG.Application - Business logic"]
        CORE["RePKG.Core - Domain models and interfaces"]
        TESTS["RePKG.Tests - Unit tests"]
        
        ROOT --> REPKG
        ROOT --> APP
        ROOT --> CORE
        ROOT --> TESTS
        
        REPKG --> APP
        APP --> CORE
        TESTS --> APP
    end
```

Sources: [RePKG/RePKG.csproj:10-13](), [RePKG.Application/RePKG.Application.csproj:8-10](), [RePKG.Tests/RePKG.Tests.csproj:14-16]()

### Technology Stack

The project uses the following technology stack:

| Component | Technology |
|-----------|------------|
| Framework | .NET Framework 4.7.2 (executable), .NET Standard 2.0 (libraries) |
| Build System | MSBuild / .NET SDK |
| Testing | NUnit |
| Package Management | NuGet |
| Image Processing | SixLabors.ImageSharp |
| Serialization | Newtonsoft.Json |
| Compression | K4os.Compression.LZ4 |
| CLI Parsing | CommandLineParser |

Sources: [RePKG/RePKG.csproj:5-6](), [RePKG.Application/RePKG.Application.csproj:3-4](), [RePKG.Tests/RePKG.Tests.csproj:3-5]()

### Development Environment Setup

To set up your development environment for RePKG:

1. Clone the repository
2. Open the solution in Visual Studio 2019 or later
3. Restore NuGet packages
4. Build the solution

```mermaid
flowchart LR
    subgraph "Development Workflow"
        CLONE["Clone Repository"] --> OPEN["Open Solution"]
        OPEN --> RESTORE["Restore Packages"]
        RESTORE --> BUILD["Build Solution"]
        BUILD --> TEST["Run Tests"]
        TEST --> DEVELOP["Develop Features"]
        DEVELOP --> COMMIT["Commit Changes"]
    end
```

## Project Architecture

### Component Relationships

The codebase is organized into three main projects with distinct responsibilities:

```mermaid
classDiagram
    class "RePKG (Executable)" {
        Command-line parsing
        User interaction
        Program entry point
    }
    
    class "RePKG.Application" {
        Package/Texture processing
        Business logic
        File I/O operations
        Format conversions
    }
    
    class "RePKG.Core" {
        Data models
        Interfaces
        Constants
        Enumerations
    }
    
    class "RePKG.Tests" {
        Unit tests
        Integration tests
        Test data
    }
    
    "RePKG (Executable)" --> "RePKG.Application" : uses
    "RePKG.Application" --> "RePKG.Core" : uses
    "RePKG.Tests" --> "RePKG.Application" : tests
```

Sources: [RePKG/RePKG.csproj:10-13](), [RePKG.Application/RePKG.Application.csproj:8-10](), [RePKG.Tests/RePKG.Tests.csproj:14-16]()

## Testing Framework

The project uses NUnit for testing. Tests are organized in the `RePKG.Tests` project.

### Test Project Structure

```mermaid
graph TD
    subgraph "Test Organization"
        TESTS["RePKG.Tests"]
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        FIXTURES["Test Fixtures"]
        OUTPUT["Test Output"]
        TEXTURES["Test Textures"]
        
        TESTS --> UNIT
        TESTS --> INTEGRATION
        TESTS --> FIXTURES
        TESTS --> OUTPUT
        TESTS --> TEXTURES
    end
```

Sources: [RePKG.Tests/RePKG.Tests.csproj:9-11](), [.gitignore:7-9]()

### Running Tests

Tests can be run using:
- Visual Studio Test Explorer
- NUnit Console Runner
- `dotnet test` command

The test project is configured with special directories for test assets and outputs:
- `RePKG.Tests/TestTextures/` - Contains test texture files
- `RePKG.Tests/TestTexturesValidated/` - Contains reference files for validation
- `RePKG.Tests/Output/` - Contains test output files

These directories are excluded from source control in the `.gitignore` file.

Sources: [.gitignore:7-9]()

## Dependencies and Licensing

RePKG uses several third-party libraries, all included via NuGet packages. Below is a table of the main dependencies and their licenses:

| Library | Purpose | License |
|---------|---------|---------|
| CommandLineParser | Parsing command-line arguments | MIT |
| K4os.Compression.LZ4 | LZ4 compression/decompression | MIT |
| Newtonsoft.Json | JSON serialization/deserialization | MIT |
| SixLabors.ImageSharp | Image processing and conversion | Apache 2.0 |
| System.Drawing.Common | Graphics functionality | MIT |
| NUnit | Testing framework | MIT |

The full licensing information is available in the `THIRD-PARTY-NOTICES.txt` file included with the application.

```mermaid
flowchart TD
    subgraph "External Dependencies"
        REPKG["RePKG Executable"]
        APP["RePKG.Application"]
        TESTS["RePKG.Tests"]
        
        CMD["CommandLineParser"]
        LZ4["K4os.Compression.LZ4"]
        JSON["Newtonsoft.Json"]
        IMG["SixLabors.ImageSharp"]
        SYS["System.Drawing.Common"]
        NUNIT["NUnit"]
        
        REPKG --> CMD
        APP --> LZ4
        APP --> JSON
        APP --> IMG
        APP --> SYS
        TESTS --> NUNIT
    end
```

Sources: [RePKG/RePKG.csproj:15-17](), [RePKG.Application/RePKG.Application.csproj:12-17](), [RePKG.Tests/RePKG.Tests.csproj:8-12](), [THIRD-PARTY-NOTICES.txt:1-8]()

## Contributing Guidelines

### Coding Standards

When contributing to RePKG, follow these general guidelines:

1. Maintain the existing code style
2. Write unit tests for new functionality
3. Document public APIs
4. Include appropriate error handling

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "GitHub Repository"
    participant CI as "CI/CD Pipeline"
    
    Dev->>Dev: Fork repository
    Dev->>Dev: Create feature branch
    Dev->>Dev: Implement changes
    Dev->>Dev: Run tests locally
    Dev->>Repo: Create pull request
    Repo->>CI: Trigger CI tests
    CI->>Repo: Report test results
    Repo->>Dev: Request changes (if needed)
    Dev->>Repo: Address feedback
    Repo->>Repo: Merge changes
```

### Test Data Management

When adding new test cases:

1. Place test input files in `RePKG.Tests/TestTextures/`
2. Add validated output files to `RePKG.Tests/TestTexturesValidated/`
3. Update tests to use these files

All test output will be directed to `RePKG.Tests/Output/`, which is ignored by git.

Sources: [.gitignore:7-9]()

## Building and Packaging

The project is configured to target .NET Framework 4.7.2 for the executable and .NET Standard 2.0 for the libraries. This ensures compatibility with a wide range of systems and potential integrations with other tools.

Publishing the application can be done using standard .NET SDK commands:

```
dotnet publish -c Release
```

The `THIRD-PARTY-NOTICES.txt` file is automatically included in the published output.

Sources: [RePKG/RePKG.csproj:23-25]()

---

