<!-- source: DeepWiki mcp.deepwiki.com · repo ThunderCls/xAnalyzer · page 6 Project Information · fetched 2026-11-16 -->

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document covers the essential project information for xAnalyzer including licensing, project configuration, and development environment setup. This information is primarily for developers who want to understand the project structure, contribute to the codebase, or set up a development environment.

For information about building xAnalyzer from source, see [Build System](#3.1). For details about the plugin architecture and integration, see [Plugin Architecture](#2.2).

## License and Copyright

xAnalyzer is released under the MIT License, which provides broad permissions for use, modification, and distribution.

### License Details

| Property | Value |
|----------|-------|
| License Type | MIT License |
| Copyright Year | 2016 |
| Copyright Holder | ThunderCls |
| Commercial Use | Permitted |
| Modification | Permitted |
| Distribution | Permitted |
| Private Use | Permitted |

The MIT License allows users to:
- Use the software for any purpose, including commercial applications
- Modify the source code and create derivative works
- Distribute original and modified versions
- Include the software in proprietary applications

The only requirement is that the original copyright notice and license text must be included in all copies or substantial portions of the software.

**Sources:** [LICENSE:1-22]()

## Project Configuration

xAnalyzer uses standard Git configuration files to manage development workflow and maintain code quality across different development environments.

### Repository Configuration

The project maintains specific configuration for version control and development environment compatibility:

```mermaid
graph TB
    subgraph "Git_Configuration"
        GITIGNORE[".gitignore"]
        GITATTRIBUTES[".gitattributes"]
    end
    
    subgraph "Build_Artifacts"
        BIN_DIR["bin/"]
        RELEASE_DIR["Release/"]
        DEBUG_DIR["Debug/"]
        X64_DIR["x64/"]
        VS_DIR[".vs/"]
    end
    
    subgraph "Visual_Studio_Files"
        SDF_FILES["*.sdf"]
        OPENSDF_FILES["*.opensdf"]
        SUO_FILES["*.suo"]
        USER_FILES["*.vcxproj.user"]
        DB_FILES["*.VC.*db"]
    end
    
    subgraph "Text_Processing"
        AUTO_DETECT["Auto LF normalization"]
        CSHARP_DIFF["C# diff support"]
        OFFICE_DIFF["Office document handling"]
    end
    
    GITIGNORE --> BIN_DIR
    GITIGNORE --> RELEASE_DIR
    GITIGNORE --> DEBUG_DIR
    GITIGNORE --> X64_DIR
    GITIGNORE --> VS_DIR
    GITIGNORE --> SDF_FILES
    GITIGNORE --> OPENSDF_FILES
    GITIGNORE --> SUO_FILES
    GITIGNORE --> USER_FILES
    GITIGNORE --> DB_FILES
    
    GITATTRIBUTES --> AUTO_DETECT
    GITATTRIBUTES --> CSHARP_DIFF
    GITATTRIBUTES --> OFFICE_DIFF
```

### Ignored Files and Directories

The `.gitignore` configuration excludes build artifacts and developer-specific files from version control:

| Category | Files/Directories | Purpose |
|----------|------------------|---------|
| Build Output | `bin/`, `Release/`, `Debug/`, `x64/` | Compiled binaries and intermediate files |
| Visual Studio | `.vs/`, `*.suo`, `*.vcxproj.user` | IDE-specific configuration and cache files |
| Database Files | `*.sdf`, `*.opensdf`, `*.VC.*db` | Visual Studio database and cache files |

**Sources:** [.gitignore:1-10]()

### Text File Handling

The `.gitattributes` configuration ensures consistent text file handling across different development environments:

| File Type | Configuration | Purpose |
|-----------|--------------|---------|
| All Files | `* text=auto` | Automatic line ending normalization |
| C# Files | `*.cs diff=csharp` | Enhanced diff support for C# syntax |
| Office Documents | `*.doc`, `*.docx`, `*.pdf`, `*.rtf` | Binary diff handling for Office files |

**Sources:** [.gitattributes:1-18]()

## Development Environment

xAnalyzer is configured for development using Microsoft Visual Studio with specific project settings and dependencies.

### Development Workflow

```mermaid
graph LR
    subgraph "Developer_Setup"
        CLONE["git clone"]
        CONFIGURE["Environment setup"]
        BUILD["Visual Studio build"]
    end
    
    subgraph "Version_Control"
        STAGE["git add"]
        COMMIT["git commit"]
        PUSH["git push"]
    end
    
    subgraph "Automated_Processing"
        LF_NORMALIZE["Line ending normalization"]
        DIFF_ENHANCE["Enhanced diff display"]
        IGNORE_FILTER["Build artifact filtering"]
    end
    
    CLONE --> CONFIGURE
    CONFIGURE --> BUILD
    BUILD --> STAGE
    STAGE --> LF_NORMALIZE
    LF_NORMALIZE --> COMMIT
    COMMIT --> DIFF_ENHANCE
    DIFF_ENHANCE --> PUSH
    PUSH --> IGNORE_FILTER
```

### Project Structure Requirements

The project configuration assumes a standard Visual Studio C++ project structure:

- **Source Control**: Git with automatic text normalization
- **Build System**: MSBuild with Release/Debug configurations
- **Target Platforms**: Both x86 and x64 architectures
- **IDE Support**: Visual Studio with C++ and C# development tools

**Sources:** [.gitignore:1-10](), [.gitattributes:1-18]()

## Contributing Guidelines

### Getting Started

1. **Fork the Repository**: Create a personal fork of the xAnalyzer repository
2. **Clone Locally**: Clone your fork to your development machine
3. **Configure Environment**: Ensure Visual Studio and required dependencies are installed
4. **Build and Test**: Verify the project builds successfully in both Debug and Release configurations

### Development Standards

| Aspect | Requirement |
|--------|-------------|
| Line Endings | Automatic normalization (LF on Unix, CRLF on Windows) |
| Text Encoding | UTF-8 with BOM where appropriate |
| Build Artifacts | Must not be committed to version control |
| IDE Files | Personal configuration files must not be shared |

### Submission Process

1. **Create Feature Branch**: Work on features in dedicated branches
2. **Maintain Clean History**: Use meaningful commit messages
3. **Test Thoroughly**: Ensure changes work in both x86 and x64 configurations
4. **Submit Pull Request**: Include detailed description of changes and testing performed

The project's MIT License ensures that all contributions become part of the open-source codebase while maintaining the original copyright and license terms.

**Sources:** [LICENSE:1-22](), [.gitignore:1-10](), [.gitattributes:1-18]()