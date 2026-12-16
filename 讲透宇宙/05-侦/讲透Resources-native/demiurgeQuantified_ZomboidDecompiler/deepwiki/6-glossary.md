<!-- source: DeepWiki mcp.deepwiki.com · repo demiurgeQuantified/ZomboidDecompiler · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/FileUtils.java](src/main/java/com/github/zomboiddecompiler/FileUtils.java)
- [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java](src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java)
- [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java](src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java)

</details>



## Purpose and Scope

This page provides formal technical definitions for core concepts, domain-specific terminology, architectural abstractions, and third-party subsystems used across the `ZomboidDecompiler` codebase. Each definition includes architectural context and direct code pointers to facilitate navigation of the implementation.

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:1-164]()

---

## Core Decompiler & Engine Concepts

### Vineflower
**Vineflower** is an active, modern fork of the Fernflower Java decompiler. It serves as the primary decompilation engine within `ZomboidDecompiler`, instantiated via `Decompiler.builder()` [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:112-114](). It executes passes on bytecode provided by context sources and invokes registered plugins like `RosettaPlugin`.

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:112-135]()

### Fernflower
**Fernflower** is the upstream analytical Java decompiler engine originally developed by Stiver. Vineflower builds upon Fernflower by adding API extension points (such as Fabric's `IFabricJavadocProvider` and custom plugin options), which `ZomboidDecompiler` leverages.

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:112-135]()

### Context Source (`IContextSource`)
An abstraction defined by the decompiler API (`org.jetbrains.java.decompiler.main.extern.IContextSource`) and implemented in `ZomboidContextSource`. It represents an input container (such as `projectzomboid.jar`) that exposes class entries, directory listings, and input streams to the decompiler engine. It also manages output sinks for class files.

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:18-118]()

### Result Saver (`IResultSaver`)
The interface responsible for persisting decompiled artifacts to disk. In `ZomboidDecompiler`, this is fulfilled by `ZomboidResultSaver`, which handles writing class files, creating directories, managing output archives, and optionally remapping line numbers.

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:75-107]()

---

## Architecture to Code Mapping Diagrams

```mermaid
graph TD
    subgraph "Natural Language Space"
        Engine["Decompiler Engine"]
        InputScanner["Context Provider"]
        OutputWriter["Result Saver"]
    end

    subgraph "Code Entity Space"
        VineflowerBuilder["org.jetbrains.java.decompiler.api.Decompiler.builder()"]
        ContextSrc["com.github.zomboiddecompiler.ZomboidContextSource"]
        ResultSaverClass["com.github.zomboiddecompiler.ZomboidResultSaver"]
    end

    Engine --> VineflowerBuilder
    InputScanner --> ContextSrc
    OutputWriter --> ResultSaverClass
```
*Figure 1: Mapping high-level decompilation components to their concrete implementation classes.*

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:112-114](), [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:18-183]()

---

## Metadata, Filtering, & Configuration Terms

### Rosetta
**Rosetta** is the metadata enrichment subsystem (`com.github.zomboiddecompiler.rosetta`) containing models, YAML/JSON parsers, and Vineflower integration plugins. It supplies community-curated parameter names, type mappings, and documentation strings that are injected during decompilation.

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:1-104]()

### VDF (Valve Data Format)
**VDF** is a text-based structured serialization format used by the Steam client. The game installation discovery engine parses VDF files (such as `libraryfolders.vdf`) to automatically locate Steam library directories and find the Project Zomboid installation across Windows and Linux platforms.

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:61-89]()

### Class Patterns (`ClassPatterns` & `ClassPattern`)
A filtering mechanism implemented in `ZomboidContextSource.ClassPatterns` that parses comma-separated pattern strings containing positive and negative (`-`) expressions. It determines whether a given class file or directory path should be included (`fullMatch`) or traversed (`partialMatch`) during decompilation.

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:120-183]()

### Bytecode Source Mapping
A decompiler preference (`IFernflowerPreferences.BYTECODE_SOURCE_MAPPING`) enabled via CLI options. It instructs Vineflower to generate line mapping metadata correlating compiled bytecode instruction offsets to decompiled source code line numbers, which can then be used by line remappers.

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:137-151]()

---

## Plugin & Enrichment Architecture Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        MetadataPlugin["Rosetta Plugin Integration"]
        NamespaceParser["Metadata Parser"]
        JavadocProvider["Documentation Injector"]
    end

    subgraph "Code Entity Space"
        PluginClass["com.github.zomboiddecompiler.rosetta.vineflower.RosettaPlugin"]
        ParserClass["com.github.zomboiddecompiler.rosetta.RosettaParser"]
        ProviderClass["com.github.zomboiddecompiler.rosetta.vineflower.RosettaJavadocProvider"]
    end

    MetadataPlugin --> PluginClass
    NamespaceParser --> ParserClass
    JavadocProvider --> ProviderClass
```
*Figure 2: Mapping metadata subsystem concepts to specific Java classes.*

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:1-104]()