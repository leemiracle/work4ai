<!-- source: DeepWiki mcp.deepwiki.com · repo demiurgeQuantified/ZomboidDecompiler · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_release.yml](.github/workflows/build_release.yml)
- [README.md](README.md)
- [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java](src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java)

</details>



`ZomboidDecompiler` is a specialized decompilation utility tailored for *Project Zomboid* [README.md:1-2](). Its primary goal is to transform `projectzomboid.jar` into clean, readable Java source code using the Vineflower decompiler [README.md:2](). It enhances standard decompilation outputs by integrating community-curated metadata (Rosetta) to provide docstrings [README.md:27](), custom variable and type naming, and bytecode source remapping for remote debugging [README.md:28]().

The central orchestrator of this process is the `ZomboidDecompiler` class, which configures the decompilation engine, establishes input contexts from the game jar, wires custom plugins, and handles optional line remapping [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:21-161]().

### System Architecture to Code Entities

The following diagram maps the high-level functional subsystems of `ZomboidDecompiler` to their underlying Java classes and packages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Orchestration and Pipeline"
        Execution["CLI Execution"] --> DecompilerCore["ZomboidDecompiler"]
        ContextLoading["Context Source & Filtering"] --> ContextSource["ZomboidContextSource"]
        ResultHandling["Result Saver & Packaging"] --> ResultSaver["ZomboidResultSaver"]
    end

    subgraph "NaturalLanguageSpace: Metadata and Plugin Integration"
        MetadataParsing["Rosetta Metadata Parsing"] --> RosettaParser["com.github.zomboiddecompiler.rosetta.RosettaParser"]
        PluginWiring["Vineflower Plugin Integration"] --> Plugin["com.github.zomboiddecompiler.rosetta.vineflower.RosettaPlugin"]
        DocInjection["Javadoc & Naming Provider"] --> JavadocProvider["com.github.zomboiddecompiler.rosetta.vineflower.RosettaJavadocProvider"]
        TypeNaming["Type Naming Providers"] --> TypeNamer["com.github.zomboiddecompiler.ZomboidTypeNameProvider"]
    end

    DecompilerCore -->|configures| ContextSource
    DecompilerCore -->|configures| ResultSaver
    DecompilerCore -->|registers| Plugin
    Plugin -->|uses| RosettaParser
    Plugin -->|uses| JavadocProvider
    Plugin -->|uses| TypeNamer
```

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:21-161](), [.github/workflows/build_release.yml:1-43](), [README.md:1-49]()`

---

## Wiki Map

The wiki is organized into the following major sections:

* **1. Overview** (Current Page) — High-level introduction and architectural map.
* **1.1. Getting Started & CLI Usage** — Detailed installation instructions, command-line arguments (`--add-docstrings`, `--jar-game`, `--remap-line-numbers`, `--class-pattern`), and output layouts. For details, see [Getting Started & CLI Usage](#1.1).
* **1.2. Game Installation Discovery** — Automatic detection algorithms for Steam paths, VDF library parsing, and game directories across platforms. For details, see [Game Installation Discovery](#1.2).
* **2. Decompilation Pipeline** — End-to-end execution flow from context mounting to Vineflower execution and file writing.
* **3. Rosetta Metadata Subsystem** — Data structures and parsers for community-authored metadata.
* **4. Vineflower Plugin Integration** — Plugin lifecycle, naming providers, and Javadoc injection mechanisms.
* **5. Build & Release Infrastructure** — Gradle build configuration, modularization (`module-info.java`), and GitHub Actions release automation.
* **6. Glossary** — Key technical terms and code references.

---

## Sub-Topic Summary

### Getting & Running the Tool
Users interact with `ZomboidDecompiler` either via pre-built distribution scripts (`ZomboidDecompiler.bat` / `ZomboidDecompiler`) or by invoking the Java application directly [README.md:4-21](). The tool inspects local storage to locate the game files, processes class files using Vineflower, and writes output sources [README.md:13](). For complete parameter lists and output directory layouts, see [Getting Started & CLI Usage](#1.1).

### Automatic Game Discovery
To eliminate manual path configuration, the tool implements platform-aware detection logic that scans common Steam installation directories, parses Steam `libraryfolders.vdf` files, and validates `projectzomboid.jar` paths on both Windows and Linux [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:61-89](). For implementation specifics, see [Game Installation Discovery](#1.2).

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:61-89](), [README.md:4-23]()`

---

