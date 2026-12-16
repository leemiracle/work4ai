<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/JADXecute · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-with-jadxecute/LICENSE](jadx-with-jadxecute/LICENSE)
- [jadx-with-jadxecute/NOTICE](jadx-with-jadxecute/NOTICE)
- [jadx-with-jadxecute/README.md](jadx-with-jadxecute/README.md)

</details>



**JADXecute** is a specialized fork of **[JADX](https://github.com/skylot/jadx)** (specifically based on version 1.4.7) that introduces dynamic Java code execution capabilities directly into `jadx-gui`, functioning similarly to IDAPython in IDA Pro [README.md:8-13](). By embedding a runtime Java compiler (`ToolProvider.getSystemJavaCompiler()`) and a custom class loader into the Swing GUI interface, JADXecute enables reverse engineers to write, compile, and execute custom Java scripts at runtime to inspect, query, and modify decompiled components, AST nodes, and GUI workspace elements on the fly.

```mermaid
graph TD
    A["MainWindow"] -->| "Opens Dialog" | B["JadxecuteDialog"]
    B -->| "Submits Code String" | C["UserCodeLoader"]
    C -->| "Compiles In-Memory" | D["CompiledClassLoader"]
    D -->| "Invokes userCodeMain" | E["User Script Execution"]
    E -->| "Queries / Modifies" | F["JadxDecompiler API"]

    subgraph "JADX Engine"
        F
    end
    subgraph "JADXecute Extension"
        B
        C
        D
        E
    end
```
*Diagram 1: High-level architecture of JADXecute integrating with the core JADX decompiler engine.*

Sources: [`README.md:8-13`](), [`jadx-with-jadxecute/README.md:13-30`]()

---

## Child Pages & Navigation

This is a parent overview page. Detailed technical breakdowns, build instructions, and module architectures are documented in the following child pages:

| Child Page | Topics Covered |
| :--- | :--- |
| **[Getting Started and Building](#1.1)** | Cloning the repository, Gradle wrapper usage (`./gradlew`), `gradle.properties` configurations, `build.gradle` conventions, `dist` and `copyExe` tasks, and launching `jadx-gui` or the CLI [README.md:49](). |
| **[Repository Layout and Module Graph](#1.2)** | Dual repository structure (root wrapper and `jadx-with-jadxecute/`), module mapping (`jadx-core`, `jadx-cli`, `jadx-gui`, `jadx-plugins`, `buildSrc`, and `config`), and inter-module dependencies. |

Sources: [`README.md:67-79`](), [`jadx-with-jadxecute/README.md:67-79`]()

---

## 1.1 Getting Started and Building

Building JADXecute from source relies on the Gradle build system bundled with the repository. Developers can clone the repository and invoke the Gradle wrapper to build distribution packages or run the application directly [README.md:49](). 

For comprehensive instructions on setting up your development environment, configuring `gradle.properties`, executing build tasks such as `dist` and `copyExe`, and running the command-line interface or `jadx-gui`, see [Getting Started and Building](#1.1).

Sources: [`README.md:67-79`](), [`jadx-with-jadxecute/README.md:67-79`]()

---

## 1.2 Repository Layout and Module Graph

The repository is structured around a complete JADX v1.4.7 multi-module project layout nested under `jadx-with-jadxecute/`, accompanied by root-level wrappers and project documentation. The architecture separates core decompilation logic, user interface components, command-line tooling, and input format loaders into distinct Gradle subprojects.

```mermaid
graph TD
    Root["Root Repository / JADXecute"] --> Sub["jadx-with-jadxecute/"]
    Sub --> Core["jadx-core"]
    Sub --> Gui["jadx-gui"]
    Sub --> Cli["jadx-cli"]
    Sub --> Plugins["jadx-plugins"]
    Sub --> BuildSrc["buildSrc"]
    
    Gui --> Core
    Cli --> Core
    Plugins --> Core
```
*Diagram 2: Module dependency graph showing the relationship between core decompilation engines and client frontends.*

For a granular breakdown of each submodule (`jadx-core`, `jadx-cli`, `jadx-gui`, `jadx-plugins`, `buildSrc`, and `config`) and their organizational patterns, see [Repository Layout and Module Graph](#1.2).

Sources: [`README.md:8-21`](), [`jadx-with-jadxecute/README.md:67-79`]()

---

