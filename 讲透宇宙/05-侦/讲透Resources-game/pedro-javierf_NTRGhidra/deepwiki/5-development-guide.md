<!-- source: DeepWiki mcp.deepwiki.com · repo pedro-javierf/NTRGhidra · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_ntrghidra.yml](.github/workflows/build_ntrghidra.yml)
- [README.md](README.md)

</details>



This page provides an overview of the development process for NTRGhidra, including the tools, environment setup, build workflow, and contribution guidelines. It is intended for developers who want to build NTRGhidra from source, modify the codebase, or contribute improvements.

For specific topics, see:
- [Building from Source](#5.1) - Detailed instructions for setting up Eclipse, GhidraDev, and building the extension
- [Project Structure](#5.2) - File organization, manifest, and configuration details
- [Contributing](#5.3) - Guidelines for submitting pull requests and reporting issues

## Development Environment Overview

NTRGhidra development requires three core tools: Eclipse IDE with the GhidraDev extension, a Ghidra installation, and Gradle for builds. The GhidraDev extension bridges Eclipse and Ghidra, enabling debugging and export of Ghidra Module Extensions.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Developer Workstation"
        Eclipse["Eclipse IDE"]
        GhidraDev["GhidraDev Extension<br/>(Eclipse Plugin)"]
        SourceCode["NTRGhidra Source Code<br/>(Eclipse Project)"]
        LocalGhidra["Local Ghidra Installation"]
    end
    
    subgraph "Build Tools"
        Gradle["Gradle Build System"]
        JDK["JDK (Temurin)"]
    end
    
    subgraph "Development Outputs"
        ClassFiles["Compiled .class Files"]
        DebugSession["Debug Session<br/>(Eclipse Debugger)"]
        ZipArtifact["ghidra_*_NTRGhidra.zip"]
    end
    
    Eclipse --> GhidraDev
    GhidraDev --> SourceCode
    GhidraDev --> LocalGhidra
    
    SourceCode --> Gradle
    Gradle --> JDK
    Gradle --> LocalGhidra
    
    Gradle --> ClassFiles
    GhidraDev --> DebugSession
    Gradle --> ZipArtifact
    
    DebugSession --> LocalGhidra
```

**Sources**: [README.md:27-40]()

The development workflow follows this pattern:

1. **Eclipse Project Setup**: The repository contains an Eclipse project that can be opened directly via `File > Open Projects from File System`
2. **Ghidra Linking**: The GhidraDev extension links the project to a local Ghidra installation, enabling access to Ghidra APIs and runtime debugging
3. **Code Editing**: Source modifications are made in Eclipse with full IDE support (autocomplete, refactoring, etc.)
4. **Build Export**: The GhidraDev extension provides `File > Export > Ghidra > Ghidra Module Extension` to build the distributable ZIP

### Development vs. Production Build Paths

```mermaid
graph LR
    subgraph "Local Development"
        Dev["Developer"]
        Eclipse2["Eclipse IDE<br/>+ GhidraDev"]
        LocalBuild["Gradle Local Build"]
        LocalTest["Test in Local Ghidra"]
    end
    
    subgraph "CI/CD Pipeline"
        GitPush["git push"]
        GHA["GitHub Actions<br/>build_ntrghidra.yml"]
        SetupJDK["setup-java@v4<br/>vars.JDK_VERSION"]
        SetupGradle["gradle/actions/setup-gradle@v4<br/>env.GRADLE_VERSION"]
        SetupGhidra["antoniovazquezblanco/setup-ghidra@v2.0.19<br/>vars.GHIDRA_BUILD_VERSION"]
        GradleBuild["gradle command"]
        Artifact["Upload to GitHub Actions<br/>actions/upload-artifact@v4"]
        Release["Upload to GitHub Release<br/>shogo82148/actions-upload-release-asset@v1"]
    end
    
    Dev --> Eclipse2
    Eclipse2 --> LocalBuild
    LocalBuild --> LocalTest
    LocalTest --> |Iterative Development| Dev
    
    Dev --> GitPush
    GitPush --> GHA
    GHA --> SetupJDK
    SetupJDK --> SetupGradle
    SetupGradle --> SetupGhidra
    SetupGhidra --> GradleBuild
    GradleBuild --> Artifact
    
    GradleBuild --> |On Release Event| Release
```

**Sources**: [README.md:27-40](), [.github/workflows/build_ntrghidra.yml:1-58]()

## Key Development Components

The following table maps development components to their purposes and locations in the codebase:

| Component | Purpose | Location/Configuration |
|-----------|---------|------------------------|
| Eclipse Project Files | IDE configuration for project structure and build settings | `.project`, `.classpath` files |
| GhidraDev Extension | Provides Ghidra-specific Eclipse tooling (export, debug) | Installed via Eclipse Marketplace |
| `Module.manifest` | Defines extension metadata for Ghidra | [Module.manifest]() |
| `extension.properties` | Extension configuration and version info | [extension.properties]() |
| `build.gradle` | Gradle build script (if present) | Root directory |
| CI/CD Workflow | Automated build on push and release events | [.github/workflows/build_ntrghidra.yml]() |

**Sources**: [README.md:27-40](), [.github/workflows/build_ntrghidra.yml:1-58]()

## Build Process Overview

### Local Build Process

The local build process uses Eclipse's GhidraDev extension to export a Ghidra Module Extension:

1. **Compilation**: Eclipse compiles Java source files to `.class` files
2. **Packaging**: GhidraDev packages compiled classes, resources, and metadata into a ZIP structure
3. **Metadata Inclusion**: The `Module.manifest` and `extension.properties` files are included in the ZIP
4. **Output**: A file named `ghidra_*_NTRGhidra.zip` is generated in the `dist/` directory

The developer can use either a local Gradle installation or rely on GhidraDev's built-in export mechanism.

**Sources**: [README.md:39]()

### CI/CD Build Pipeline

```mermaid
flowchart TD
    Trigger{{"Event Trigger"}}
    Push["Push to Any Branch"]
    Release["Release Created"]
    
    Trigger --> Push
    Trigger --> Release
    
    Push --> Job["build job<br/>(ubuntu-latest)"]
    Release --> Job
    
    Job --> Step1["actions/checkout@v4<br/>Clone Repository"]
    Step1 --> Step2["actions/setup-java@v4<br/>JDK: vars.JDK_VERSION<br/>Distribution: temurin"]
    Step2 --> Step3["gradle/actions/setup-gradle@v4<br/>gradle-version: env.GRADLE_VERSION"]
    Step3 --> Step4["antoniovazquezblanco/setup-ghidra@v2.0.19<br/>version: vars.GHIDRA_BUILD_VERSION"]
    Step4 --> Step5["Run: gradle<br/>Build Extension"]
    Step5 --> Step6["actions/upload-artifact@v4<br/>name: NTRGhidra-build<br/>path: dist/ghidra_*_NTRGhidra.zip"]
    
    Step5 --> Condition{{"github.event_name == 'release'"}}
    Condition -->|Yes| Step7["shogo82148/actions-upload-release-asset@v1<br/>asset_name: NTRGhidra.zip<br/>asset_content_type: application/zip"]
    Condition -->|No| End["End"]
    Step6 --> End
    Step7 --> End
```

**Sources**: [.github/workflows/build_ntrghidra.yml:1-58]()

The CI/CD pipeline executes on two triggers:

- **Push Events**: Any push to any branch triggers a build. The artifact is uploaded to GitHub Actions with a 90-day retention period.
- **Release Events**: Creating a GitHub release triggers a build. The artifact is uploaded both to GitHub Actions and attached to the release as a permanent asset.

### Build Environment Configuration

The GitHub Actions workflow uses repository variables to manage versions:

| Variable | Purpose | Action Reference |
|----------|---------|------------------|
| `vars.JDK_VERSION` | Java Development Kit version | [.github/workflows/build_ntrghidra.yml:24]() |
| `env.GRADLE_VERSION` | Gradle build tool version | [.github/workflows/build_ntrghidra.yml:32]() |
| `vars.GHIDRA_BUILD_VERSION` | Target Ghidra version for build compatibility | [.github/workflows/build_ntrghidra.yml:37]() |

This parameterization allows version updates without modifying the workflow file.

**Sources**: [.github/workflows/build_ntrghidra.yml:21-37]()

## Testing and Debugging

### Debugging in Eclipse

The GhidraDev extension enables debugging NTRGhidra within Eclipse:

1. Set breakpoints in the Java source code
2. Right-click the project in Eclipse
3. Select `GhidraDev > Debug As > Ghidra`
4. A new Ghidra instance launches with the debugger attached
5. Load an NDS ROM to trigger loader code or activate the plugin to trigger plugin code
6. Eclipse halts execution at breakpoints for inspection

This workflow allows real-time debugging of `NTRGhidraLoader` and `NTRGhidraPlugin` as they execute within Ghidra.

**Sources**: [README.md:27-40]()

### Exception Reporting

The README instructs developers to create an issue if exceptions occur during Eclipse debugging. This indicates active maintenance and responsiveness to development environment issues.

**Sources**: [README.md:29]()

## Development Workflow

### Typical Development Cycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Eclipse as Eclipse IDE
    participant Git as Git Repository
    participant GHA as GitHub Actions
    participant Ghidra as Local Ghidra
    
    Dev->>Eclipse: Edit source code
    Eclipse->>Eclipse: Auto-compile .java to .class
    
    Dev->>Eclipse: GhidraDev > Debug As > Ghidra
    Eclipse->>Ghidra: Launch with debugger attached
    Ghidra->>Eclipse: Hit breakpoints, inspect state
    
    Dev->>Eclipse: Fix bugs, add features
    
    Dev->>Eclipse: File > Export > Ghidra Module Extension
    Eclipse->>Eclipse: Build ghidra_*_NTRGhidra.zip
    
    Dev->>Ghidra: Install extension, test manually
    
    Dev->>Git: git commit, git push
    Git->>GHA: Trigger build workflow
    GHA->>GHA: Build and upload artifact
    
    Dev->>Git: Create release (when ready)
    Git->>GHA: Trigger release workflow
    GHA->>Git: Upload NTRGhidra.zip to release
```

**Sources**: [README.md:27-40](), [.github/workflows/build_ntrghidra.yml:1-58]()

## Project Maintenance

### Looking for Maintainers

The README includes a notice that the project is seeking maintainers and contributors. Developers interested in joining the maintenance effort are encouraged to open an issue to discuss involvement.

**Sources**: [README.md:51-54]()

### Issue Tracking

Developers can contribute by:

- Opening issues for bug reports, feature suggestions, documentation requests, or changes
- Solving existing problems reported in the GitHub issues tracker
- Forking the repository, making modifications, and submitting pull requests

**Sources**: [README.md:45-49]()

### Feature Tracking

A project board tracks in-progress, to-do, and completed features, providing visibility into development priorities and status.

**Sources**: [README.md:57]()

## Build Artifacts

### Output Structure

The build process generates a ZIP file with the naming pattern `ghidra_*_NTRGhidra.zip` in the `dist/` directory. This ZIP contains:

- Compiled `.class` files
- `Module.manifest` with extension metadata
- `extension.properties` with version information
- Resources (labels, memory regions, etc.)
- Any additional assets required by the extension

**Sources**: [.github/workflows/build_ntrghidra.yml:47](), [.github/workflows/build_ntrghidra.yml:55]()

### Distribution Channels

| Channel | Retention | Trigger | Purpose |
|---------|-----------|---------|---------|
| GitHub Actions Artifacts | 90 days | Every push | Continuous integration testing |
| GitHub Releases | Permanent | Release creation | Public distribution |

**Sources**: [.github/workflows/build_ntrghidra.yml:43-57]()

## Next Steps

For detailed information on specific development topics, see:

- [Building from Source](#5.1) - Complete setup instructions for Eclipse, GhidraDev, and the build environment
- [Project Structure](#5.2) - Detailed file organization and configuration file contents
- [Contributing](#5.3) - Contribution guidelines, PR process, and issue templates

---

