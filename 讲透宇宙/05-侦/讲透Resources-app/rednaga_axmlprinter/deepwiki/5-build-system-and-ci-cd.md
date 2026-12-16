<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/axmlprinter · page 5 Build System and CI/CD · fetched 2026-11-16 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [axmlprinter.iml](axmlprinter.iml)
- [build.gradle](build.gradle)
- [jitpack.yml](jitpack.yml)

</details>



This page provides a high-level overview of the AXMLPrinter build infrastructure, including the Gradle-based build system and the GitHub Actions continuous integration pipeline. The project utilizes a modern Java 17 toolchain to manage dependencies, generate code from Protobuf definitions, and package the utility for distribution.

## Build Infrastructure Overview

The AXMLPrinter project is managed via the Gradle build tool, which orchestrates the compilation of Java source files, the generation of Protobuf classes, and the execution of the test suite. The build system is designed to produce a "fat-JAR" containing all necessary dependencies for standalone CLI usage.

### Build Components to Code Entity Map

The following diagram illustrates how high-level build requirements are mapped to specific Gradle configurations and tasks within the codebase.

**Build Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dependency Management"]
        B["Code Generation"]
        C["Artifact Packaging"]
        D["Test Coverage"]
    end

    subgraph "Code Entity Space"
        A1["build.gradle:15-22"]
        B1["com.google.protobuf plugin"]
        C1["tasks.jar"]
        D1["jacocoTestReport"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    A1 -->|"Defines"| P["protobuf-java"]
    A1 -->|"Defines"| J["JUnit 5 / Mockito"]
    B1 -->|"Generates from"| S["Resources.proto"]
    C1 -->|"Sets"| M["Main-Class: diff.rednaga.AXMLPrinter"]
```
Sources: [build.gradle:1-72](), [axmlprinter.iml:1-21]()

## Gradle Build Configuration

The `build.gradle` file is the central configuration point for the project. It leverages several key plugins to handle the specialized requirements of the AXMLPrinter, such as binary XML parsing and Protobuf support.

*   **Dependency Management**: The project relies on `protobuf-java` for App Bundle manifest parsing and `JUnit 5`/`Mockito` for the testing framework [build.gradle:15-22]().
*   **Protobuf Pipeline**: The `com.google.protobuf` plugin automates the compilation of `.proto` schema files into Java classes [build.gradle:6](), [build.gradle:24-28]().
*   **Artifact Assembly**: The `jar` task is customized to create an executable fat-JAR by merging runtime dependencies and setting `diff.rednaga.AXMLPrinter` as the entry point [build.gradle:44-53]().
*   **Resource Injection**: During the build, the project version is dynamically injected into application resources [build.gradle:55-58]().

For a detailed breakdown of the build file, dependency versions, and the Gradle wrapper, see **[Gradle Build Configuration](#5.1)**.

Sources: [build.gradle:1-83]()

## CI/CD Pipeline

The project uses GitHub Actions to ensure code quality and automate the build process. The workflow is triggered on every push or pull request targeting the `master` branch [.github/workflows/gradle.yml:10-14]().

### CI Pipeline Workflow

The following diagram maps the CI pipeline stages to the specific Gradle commands executed in the GitHub runner environment.

**CI/CD Execution Flow**
```mermaid
graph LR
    subgraph "CI Pipeline Stages"
        direction TB
        S1["Environment Setup"]
        S2["Verification"]
        S3["Distribution"]
    end

    subgraph "Code Commands (gradle.yml)"
        direction TB
        C1["./gradlew build"]
        C2["./gradlew test"]
        C3["./gradlew jacocoTestReport"]
        C4["./gradlew jar"]
    end

    S1 --> C1
    S2 --> C2
    S2 --> C3
    S3 --> C4
    C4 --> U["upload-artifact@v4"]
```
Sources: [.github/workflows/gradle.yml:23-50]()

### Distribution Mechanisms
*   **GitHub Artifacts**: Successful builds upload the compiled `axmlprinter-jar` as a workflow artifact [.github/workflows/gradle.yml:46-50]().
*   **JitPack Support**: The presence of `jitpack.yml` ensures compatibility with the JitPack package repository using Java 17 [jitpack.yml:1-3]().
*   **Maven Publishing**: The build includes a `publishing` block to facilitate deployment to Maven-style repositories [build.gradle:61-69]().

For details on the CI workflow steps, permissions, and caching strategies, see **[GitHub Actions CI Workflow](#5.2)**.

Sources: [.github/workflows/gradle.yml:1-50](), [jitpack.yml:1-3](), [build.gradle:61-69]()

---

