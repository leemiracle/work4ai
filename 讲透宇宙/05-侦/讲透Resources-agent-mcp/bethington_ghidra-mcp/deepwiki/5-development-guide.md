<!-- source: DeepWiki mcp.deepwiki.com · repo bethington/ghidra-mcp · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [build.gradle](build.gradle)
- [settings.gradle](settings.gradle)
- [tests/unit/test_gradle_tasks.py](tests/unit/test_gradle_tasks.py)
- [tests/unit/test_setup_cli.py](tests/unit/test_setup_cli.py)
- [tests/unit/test_version_bump.py](tests/unit/test_version_bump.py)

</details>



This document provides an overview of the development workflow for GhidraMCP, covering the build system, testing infrastructure, CI/CD automation, and deployment processes. It serves as an entry point for developers contributing to the project or maintaining local development environments.

For detailed information on specific topics:
- **Build System**: Maven and Gradle configuration, Ghidra JAR dependencies, and assembly descriptors. See [Build System](#5.1).
- **Testing Infrastructure**: Pytest suite, integration strategies, and conformance testing. See [Testing Infrastructure](#5.2).
- **CI/CD Pipeline**: GitHub Actions for automated builds, matrix testing, and releases. See [CI/CD Pipeline](#5.3).
- **Deployment**: Deployment scripts, Ghidra extension installation, and Docker support. See [Deployment](#5.4).

## Development Workflow Overview

The GhidraMCP development workflow spans Java-side plugin development and Python-side MCP bridge development. While Maven was the historical primary, the project has migrated to **Gradle** as the canonical build backend [build.gradle:1-3](), supporting Java 21 toolchains [build.gradle:57-61](). Development standards are enforced through automated version bumping and naming conventions [CONTRIBUTING.md:229-231]().

### System Flow: From Code to Release

The following diagram maps the relationship between development actions and the resulting code entities and artifacts.

**Title: Development to Artifact Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Intent"
        ["Add New MCP Tool"]
        ["Fix Java Endpoint"]
    end

    subgraph "Code Entity Space (Java/Gradle)"
        [GhidraMCPPlugin.java]
        [com.xebyte.core.FunctionService]
        [build.gradle]
    end

    subgraph "Code Entity Space (Python/Pytest)"
        [bridge_mcp_ghidra.py]
        [tests/unit/]
        [tests/endpoints.json]
    end

    subgraph "Artifact Space"
        [GhidraMCP-v7.x.z.zip]
        [bridge_mcp_ghidra.py Standalone]
    end

    ["Add New MCP Tool"] --> [bridge_mcp_ghidra.py]
    ["Add New MCP Tool"] --> [com.xebyte.core.FunctionService]
    ["Fix Java Endpoint"] --> [GhidraMCPPlugin.java]
    
    [com.xebyte.core.FunctionService] -->|AnnotationScanner| [tests/endpoints.json]
    [GhidraMCPPlugin.java] -->|gradle buildExtension| [GhidraMCP-v7.x.z.zip]
    [build.gradle] -->|filtering| [GhidraMCP-v7.x.z.zip]
    [bridge_mcp_ghidra.py] --> [bridge_mcp_ghidra.py Standalone]
    
    [tests/unit/] -->|pytest| [bridge_mcp_ghidra.py]
    [tests/unit/] -->|catalog sync| [tests/endpoints.json]
```
Sources: [build.gradle:148-174](), [CONTRIBUTING.md:161-186](), [tests/unit/test_gradle_tasks.py:33-56]()

## Build System

The build system utilizes **Gradle** (with Maven as a legacy/secondary option) to handle Ghidra's API dependencies [build.gradle:1-5](). Unlike standard Java projects, Ghidra JARs are consumed directly from a local installation via `fileTree` [build.gradle:76-83]().

### Dependency Management
The build requires a valid Ghidra installation path, provided via the `GHIDRA_INSTALL_DIR` environment variable or Gradle property [build.gradle:31-35](). The script automatically resolves the version from `application.properties` within the Ghidra directory [build.gradle:45-52]().

### Build Artifacts
- **Extension ZIP**: The `buildExtension` task creates the canonical distribution for Ghidra [build.gradle:148-155](). It bundles the plugin JAR, `extension.properties`, and `Module.manifest` [build.gradle:157-174]().
- **Version Management**: Versions are currently synchronized from `pom.xml` during the migration phase [build.gradle:16-25](). The `version_bump.py` tool automates updates across 14 different project locations [tests/unit/test_version_bump.py:25-83]().

For details, see [Build System](#5.1).

Sources: [build.gradle:1-174](), [tests/unit/test_gradle_tasks.py:1-135](), [tests/unit/test_version_bump.py:1-6]()

## Testing Infrastructure

GhidraMCP employs a multi-tier testing strategy including unit tests, integration tests, and Gradle task verification [tests/unit/test_gradle_tasks.py:1-8]().

### Test Categories
- **Gradle Smoke Tests**: Verify that custom tasks like `deployExtension` and `stopGhidra` are correctly registered and ordered [tests/unit/test_gradle_tasks.py:33-86]().
- **Unit Tests**: Test Python logic, such as the `version_bump` utility, without requiring a live Ghidra instance [tests/unit/test_version_bump.py:1-6]().
- **Conformance Tests**: Ensure the REST API matches the expected schema defined in `tests/endpoints.json` [CONTRIBUTING.md:176-186]().

### Resource Management
Contributors must follow the **Resource Ownership Checklist**, ensuring that Ghidra objects like `DecompInterface` or `Program` are released in `finally` blocks to prevent memory leaks [CONTRIBUTING.md:231-240]().

For details, see [Testing Infrastructure](#5.2).

Sources: [tests/unit/test_gradle_tasks.py:33-86](), [tests/unit/test_version_bump.py:1-163](), [CONTRIBUTING.md:231-240]()

## CI/CD Pipeline

The project uses GitHub Actions to automate the entire lifecycle from pull request to production release [.github/workflows/README.md:1-4]().

### Automated Workflows
- **`tests.yml`**: Acts as the primary merge gate, running builds, unit tests, and documentation checks on every push to `main` or `develop` [.github/workflows/README.md:8-10]().
- **`release-regression.yml`**: A specialized workflow for live Ghidra regression testing, typically run on self-hosted Windows runners [.github/workflows/README.md:12-21]().
- **`release.yml`**: Automates artifact creation and publishing when version tags are pushed [.github/workflows/README.md:13-13]().

**Title: CI/CD Pipeline Logic**
```mermaid
graph LR
    [git push main] --> [tests.yml]
    [tests.yml] -->|Success| [Merge Gate Passed]
    
    [PR Label: live-ghidra-regression] --> [release-regression.yml]
    [release-regression.yml] -->|Self-hosted Runner| [Live Ghidra Tests]
    
    [git tag v*] --> [release.yml]
    [release.yml] --> [GitHub Release Artifacts]
```
Sources: [.github/workflows/README.md:8-43]()

For details, see [CI/CD Pipeline](#5.3).

## Deployment

Deployment is managed via Gradle tasks and PowerShell scripts to ensure consistent installation across environments.

### Deployment Tasks
- **`deploy`**: A composite Gradle task that stops Ghidra, installs the extension, patches user configuration, and restarts the application [tests/unit/test_gradle_tasks.py:59-64]().
- **Task Ordering**: The system strictly enforces that `stopGhidra` occurs before any file-writing tasks to avoid Windows file locks on JAR files [tests/unit/test_gradle_tasks.py:79-85]().
- **CLI Backend**: The `tools.setup.cli` utility dynamically routes commands to either Maven or Gradle based on the `TOOLS_SETUP_BACKEND` environment variable [tests/unit/test_setup_cli.py:45-63]().

For details, see [Deployment](#5.4).

Sources: [tests/unit/test_gradle_tasks.py:41-86](), [tests/unit/test_setup_cli.py:45-107]()

---

