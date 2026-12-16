<!-- source: DeepWiki mcp.deepwiki.com · repo demiurgeQuantified/ZomboidDecompiler · page 5 Build & Release Infrastructure · fetched 2026-11-16 -->

# Build & Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)

</details>



This page provides a high-level overview of the build tooling, module definitions, and Continuous Integration (CI) pipelines used by `ZomboidDecompiler`. The project uses Gradle for dependency management and application packaging, the Java Module System for encapsulation and service loading, and GitHub Actions for automated release workflows.

For deep technical details, see the child pages:
- Gradle build configuration and dependencies: [Gradle Build & Dependencies](#5.1)
- Java module definitions and manifest files: [Java Module System & Manifest](#5.2)
- CI release automation and artifact staging: [CI Release Workflow](#5.3)

---

## 5.1 Gradle Build & Dependencies

The project is built using Gradle with the `application` plugin enabled [build.gradle:1-3](). It pulls in core libraries required for command-line parsing, decompilation, AST rewriting, and metadata parsing [build.gradle:9-16]().

```
Graph 1: Build Tooling and Dependencies Architecture
graph TD
    subgraph "Build Configuration"
        Gradle["Gradle build.gradle [build.gradle:1-21]"]
        AppPlugin["Application Plugin [build.gradle:2]"]
    end
    subgraph "Core Dependencies"
        Vineflower["org.vineflower:vineflower [build.gradle:10]"]
        Asm["org.ow2.asm:asm [build.gradle:14 susp]"]
        Picocli["info.picocli:picocli [build.gradle:12]"]
        SnakeYaml["org.snakeyaml:snakeyaml-engine [build.gradle:15]"]
        Json["org.json:json [build.gradle:11]"]
    end
    Gradle --> AppPlugin
    Gradle --> Vineflower
    Gradle --> Asm
    Gradle --> Picocli
    Gradle --> SnakeYaml
    Gradle --> Json
```
*Sources: [build.gradle:1-21]*

The application is configured to run as a modular Java application, setting `mainModule` and `mainClass` directly within the build script [build.gradle:18-21]().

For details on the dependency set, version catalogs, and IDE settings, see [Gradle Build & Dependencies](#5.1).

---

## 5.2 Java Module System & Manifest

`ZomboidDecompiler` is structured as a Java 9+ modular application. The module descriptor governs visibility, requiring external libraries such as Picocli, ASM, and Vineflower, while declaring service providers for plugin integration under `META-INF`.

```
Graph 2: Modular Encapsulation and Service Wiring
graph TD
    subgraph "Module Space"
        ModInfo["module-info.java"]
        DecompileClass["com.github.zomboiddecompiler.commands.Decompile [build.gradle:20]"]
    end
    subgraph "Services & Manifest"
        MetaInf["META-INF/services/"]
        PluginService["org.vineflower.main.plugin.Plugin"]
    end
    ModInfo --> DecompileClass
    MetaInf --> PluginService
```
*Sources: [build.gradle:1-21]*

For details on exported packages, required modules, and service configuration files, see [Java Module System & Manifest](#5.2).

---

## 5.3 CI Release Workflow

Release automation is handled via GitHub Actions workflow definitions. The CI pipeline checks out the repository, stages Rosetta metadata resources, executes Gradle packaging tasks (`distZip`), and uploads the final distribution artifacts.

```
Graph 3: CI Release Pipeline Flow
graph TD
    subgraph "CI Pipeline"
        Checkout["Checkout Source & Rosetta Submodules"]
        Stage["Resource Staging"]
        Build["Gradle distZip [build.gradle:1-21]"]
        Upload["GitHub Artifact Upload"]
    end
    Checkout --> Stage --> Build --> Upload
```
*Sources: [build.gradle:1-21]*

For details on workflow steps, Rosetta source synchronization, and artifact naming conventions, see [CI Release Workflow](#5.3).

---

