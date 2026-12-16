<!-- source: DeepWiki mcp.deepwiki.com · repo demiurgeQuantified/ZomboidDecompiler · page 2 Decompilation Pipeline · fetched 2026-11-16 -->

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java](src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java)

</details>



The decompilation pipeline serves as the core processing engine of the application, taking compiled bytecode from `projectzomboid.jar` and transforming it into clean, readable Java source files. Managed primarily by `ZomboidDecompiler`, the pipeline orchestrates environment validation, jar filesystem mounting, Vineflower decompiler configuration, class filtering, metadata injection, and post-processing tasks such as line number remapping and packaging.

Below is an overview of the pipeline components and their respective responsibilities. For detailed implementation mechanics, refer to the individual child pages linked below.

```mermaid
title "End-to-End Decompilation Pipeline Flow"
graph TD
    CLI["CLIEntry"] --> ZD["ZomboidDecompiler.decompile()"]
    ZD --> ENV["Environment&DirectoryValidation"]
    ENV --> JFS["FileSystems.newFileSystem(gameJar)"]
    JFS --> SRC["ZomboidContextSource"]
    JFS --> LIB["DependencySource"]
    SRC --> VFB["Decompiler.Builder"]
    LIB --> VFB
    VFB --> VFL["VineflowerDecompiler"]
    VFL --> ZRS["ZomboidResultSaver"]
    ZRS --> OUT["OutputSources"]
    ZD --> LNR["LineRemapper"]
    LNR --> OUT

    style CLI fill:#fff,stroke:#000,stroke-width:1px
    style ZD fill:#fff,stroke:#000,stroke-width:1px
    style VFB fill:#fff,stroke:#000,stroke-width:1px
    style VFL fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:61-161]()

---

## 2.1. ZomboidDecompiler Orchestration

The orchestration layer is responsible for initializing the decompilation workflow. It validates user-supplied paths, detects whether the target is a Linux or Windows installation layout, mounts the game jar as a virtual file system, and builds the `org.jetbrains.java.decompiler.api.Decompiler` instance using a fluent `Decompiler.Builder`. 

It also wires up global preferences, namespace properties, and community-driven plugins such as `RosettaPlugin` and `RosettaJavadocProvider`.

For details, see [ZomboidDecompiler Orchestration](#2.1).

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:61-161]()

---

## 2.2. Context Source & Class Filtering

Class loading and filtering during decompilation are handled through specialized context implementations that interface with the mounted jar filesystem. `ZomboidContextSource` controls which classes are actively targeted for decompilation versus those loaded purely as libraries or dependencies. 

It evaluates class patterns supplied via command-line arguments to limit the scope of processing when selective debugging or partial decompilation is requested.

For details, see [Context Source & Class Filtering](#2.2).

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:109-111]()

---

## 2.3. Output, Result Saving & File Utilities

Once Vineflower processes a class, results are routed through `ZomboidResultSaver`. This component handles writing decompiled text files to the target output directory structure, managing package hierarchies, and handling collisions or special file writes. 

Additionally, file utility routines manage directory clearing, file copying, and packaging the final source tree into a deployable game jar artifact (`jar-game`).

For details, see [Output, Result Saving & File Utilities](#2.3).

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:91-97](), [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:108]()

---

## 2.4. Line Number Remapping

To allow developers to attach debuggers directly to decompiled sources and trace execution against original bytecode, the pipeline includes an optional line remapping phase. When enabled, bytecode source mapping data generated during decompilation is fed into an ASM-based remapping utility (`LineRemapper`). 

This modifies the original class bytecode instructions so that line numbers match the newly generated source layout.

For details, see [Line Number Remapping](#2.4).

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:137-151]()

---

## 2.5. Logging

The pipeline utilizes a modular logging architecture designed to isolate application-level progress logs from low-level Vineflower diagnostic output. Through the `ILogger` interface, different implementations (`OutLogger`, `StreamLogger`, `DummyGenerator`, etc.) route log events to standard output, files, or suppress them entirely depending on CLI flags and runtime context.

For details, see [Logging](#2.5).

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:21-25](), [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:122-124]()

---

