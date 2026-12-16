# Page: Overview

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

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_release.yml](.github/workflows/build_release.yml)
- [README.md](README.md)
- [src/main/java/com/github/zomboiddecompiler/OutLogger.java](src/main/java/com/github/zomboiddecompiler/OutLogger.java)
- [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java](src/main/java/com/github/zomboiddecompiler/commands/Decompile.java)

</details>



## Purpose and Scope
This document details the installation prerequisites, binary execution scripts, and Command Line Interface (CLI) options for `ZomboidDecompiler`. The CLI layer is implemented using Picocli in `Decompile.java` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:18-21](), orchestrating game path discovery, bytecode filtering, line-number remapping, and Vineflower integration parameters.

---

## Prerequisites & Distribution Layout

Running `ZomboidDecompiler` requires **Java 17** or higher [README.md:5](). Users obtain the tool via the release ZIP distribution generated by the Gradle `distZip` task [.github/workflows/build_release.yml:37](). 

The extracted distribution directory contains:
* `bin/`: Contains execution scripts (`ZomboidDecompiler.bat` for Windows and `ZomboidDecompiler` for POSIX systems).
* `lib/`: Contains the application JAR and runtime dependencies (Vineflower, ASM, Picocli, SnakeYAML, JSON libraries).
* `output/`: The default target directory where decompiled source files are written [README.md:13]().

```
Sources: [README.md:5-7](), [.github/workflows/build_release.yml:35-38]()
```

---

## Execution & Bin Scripts

The application is launched via shell scripts located in the `bin/` directory [README.md:8](). If the automated Steam installation discovery fails to locate the Project Zomboid directory, the game path must be passed explicitly as a positional argument [README.md:10]().

### Operating System Specific Execution
* **Windows**: Run `bin\ZomboidDecompiler.bat` [README.md:8](). If path auto-detection fails, supply the `ProjectZomboid` directory explicitly [README.md:10]():
  ```cmd
  bin\ZomboidDecompiler.bat "D:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid"
  ```
* **Linux / macOS**: Run `bin/ZomboidDecompiler` [README.md:19](). Supply the path explicitly if necessary [README.md:20]():
  ```bash
  bin/ZomboidDecompiler "~/.steam/steam/steamapps/common/ProjectZomboid"
  ```

```
Sources: [README.md:8-23]()
```

---

## CLI Options & Parameter Reference

The CLI parameters are parsed by `Decompile` (annotated with Picocli's `@Command`) [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:18-21](). 

```
Title: CLI Option Mapping to Execution Parameters
```
```mermaid
graph TD
    CLI["Decompile.java"] --> AddDoc["--add-docstrings (boolean)"]
    CLI --> LogPath["--log-path (File)"]
    CLI --> JarGame["--jar-game (boolean)"]
    CLI --> RemapLines["--remap-line-numbers (boolean)"]
    CLI --> ClassPat["--class-pattern (String)"]
    CLI --> VFArgs["-vf (String[])"]
    CLI --> Input["inputPath (Path)"]
    CLI --> Output["outputPath (Path)"]
```
```
Sources: [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:18-58]()
```

### Option Specifications

* `--add-docstrings`: 
  * **Type**: `boolean` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:22-23]()
  * **Default**: `true` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:23]()
  * **Description**: Injects Rosetta metadata docstrings into the decompiled output classes, methods, and fields.

* `--log-path`:
  * **Type**: `File` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:25-26]()
  * **Default**: `logs` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:26]()
  * **Description**: Specifies the directory path where execution log files are generated.

* `--jar-game`:
  * **Type**: `boolean` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:28-30]()
  * **Default**: `false` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:30]()
  * **Description**: Packages the game's class files into a standalone `.jar` archive, which is useful for downstream compilation or single-file recompilation workflows.

* `--remap-line-numbers`:
  * **Type**: `boolean` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:32-36]()
  * **Default**: `false` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:36]()
  * **Description**: Rewrites original base game bytecode line numbers to match the decompiled source line numbers. This allows debuggers to attach directly to the running game instance, though it modifies base game class files [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:32-35]().

* `--class-pattern`:
  * **Type**: `String` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:43-52]()
  * **Default**: `zombie.*` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:52]()
  * **Description**: Defines comma-separated class matching patterns. Supports trailing `*` for package recursion and leading `-` for negative exclusion patterns [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:46-51]().

* `-vf`:
  * **Type**: `String[]` (arity 2) [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:54-57]()
  * **Default**: empty array [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:57]()
  * **Description**: Passes raw argument name and value pairs directly through to the underlying Vineflower decompiler instance [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:54-56]().

* Positional Parameters (`inputPath`, `outputPath`):
  * `index = "0"`: Optional `inputPath` (`Path`), representing the Project Zomboid installation directory [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:38-39]().
  * `index = "1"`: Optional `outputPath` (`Path`), defaulting to `output/` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:40-41]().

```
Sources: [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:22-58]()
```

---

## Output Layout & Data Flow

Upon execution, the CLI handler processes arguments, discovers the game installation path (falling back to Steam VDF parsing if omitted), and drives the decompilation pipeline.

```
Title: Decompile CLI Execution Flow
```
```mermaid
graph TD
    Start["User CLI Input"] --> Picocli["com.github.zomboiddecompiler.commands.Decompile"]
    Picocli --> CheckPath["Find Steam / ProjectZomboid Path"]
    CheckPath --> Pipeline["ZomboidDecompiler Orchestration"]
    Pipeline --> Sink["com.github.zomboiddecompiler.output.ZomboidResultSaver"]
    Sink --> OutputDir["output/ Directory"]
    Sink --> LogDir["--log-path Directory"]
```
```
Sources: [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:38-121](), [src/main/java/com/github/zomboiddecompiler/OutLogger.java:5-27]()
```

---

# Page: Game Installation Discovery

# Game Installation Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/OutLogger.java](src/main/java/com/github/zomboiddecompiler/OutLogger.java)
- [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java](src/main/java/com/github/zomboiddecompiler/commands/Decompile.java)
- [src/main/java/com/github/zomboiddecompiler/steam/VDFBlock.java](src/main/java/com/github/zomboiddecompiler/steam/VDFBlock.java)

</details>



## Purpose and Scope
This page details the automatic discovery mechanisms implemented in `ZomboidDecompiler` to locate Steam installations, parse Valve Data Format (`.vdf`) library files, and resolve the `ProjectZomboid` game directory across Windows and Linux platforms. This discovery process allows the application to find game assets and jars without manual user path configuration.

Sources:
- `src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:59-157`
- `src/main/java/com/github/zomboiddecompiler/steam/VDFBlock.java:63-134`

---

## Platform-Specific Steam Installation Detection
The entry point for locating Steam is the `findSteamPath()` method in `Decompile.java`, which queries the operating system name via `System.getProperty("os.name")` and delegates to either a Linux or Windows specific resolver [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:111-121]().

### Linux Discovery
On Linux platforms, `findSteamPathLinux()` checks the standard user home directory path `.steam/steam` relative to the system property `user.home` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:59-67]().
- Verifies existence and directory status using `Files.exists()` and `Files.isDirectory()` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:62]().

### Windows Discovery
On Windows systems, `findSteamPathWindows()` queries the Windows Registry using `Runtime.getRuntime().exec(...)` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:69-82]().
- It determines the correct registry hive based on system architecture (`System.getProperty("os.arch")`) [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:72-76]().
  - 64-bit systems target `HKEY_LOCAL_MACHINE\SOFTWARE\Wow6432Node\Valve\Steam` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:72]()
  - 32-bit systems target `HKEY_LOCAL_MACHINE\SOFTWARE\Valve\Steam` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:75]()
- It executes `reg query "<registryKey>" /v InstallPath` and parses the output stream to extract the installation directory path [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:79-90]().

Sources:
- `src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:59-121`

---

## Valve Data Format (VDF) Parsing and Library Discovery
Once the base Steam path is established, `findSteamLibraries()` locates additional Steam library folders by parsing `steamapps/libraryfolders.vdf` [src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:129-157]().

### VDFBlock Architecture
The `VDFBlock` class provides an in-memory representation of Valve Data Files, mapping string keys to scalar values or nested `VDFBlock` instances [src/main/java/com/github/zomboiddecompiler/steam/VDFBlock.java:9-11]().
- `VDFBlock.parse(String raw)` recursively scans the raw text configuration, tracking quoted keys and block boundaries [src/main/java/com/github/zomboiddecompiler/steam/VDFBlock.java:63-89]().
- `getEndOfBlock(String vdf, int startIndex)` calculates matching closing curly braces `{}` to isolate nested structures [src/main/java/com/github/zomboiddecompiler/steam/VDFBlock.java:98-114]().

```mermaid
title "Steam Discovery and VDF Parsing Flow"
graph TD
    Start[Decompile.findSteamPath] --> CheckOS{OS Name?}
    CheckOS -->|Linux| LinuxPath[Decompile.findSteamPathLinux]
    CheckOS -->|Windows| WinPath[Decompile.findSteamPathWindows]
    LinuxPath --> SteamDir[Return Steam Path]
    WinPath --> WinReg[Exec reg query InstallPath]
    WinReg --> SteamDir
    SteamDir --> LibCheck[Decompile.findSteamLibraries]
    LibCheck --> ReadVDF[Read steamapps/libraryfolders.vdf]
    ReadVDF --> ParseVDF[VDFBlock.parse]
    ParseVDF --> ExtractBlocks[Extract libraryfolders Block]
    ExtractBlocks --> IterateLibs[Iterate numeric indices 0, 1, ...]
    IterateLibs --> ReturnLibs[Return List of Path]
```

Sources:
- `src/main/java/com/github/zomboiddecompiler/commands/Decompile.java:59-157`
- `src/main/java/com/github/zomboiddecompiler/steam/VDFBlock.java:9-134`

---

## VDF Parsing Implementation Details
The recursive parsing engine in `VDFBlock` relies on scanning code points and handling quoted segments:

```mermaid
title "VDFBlock Parsing Execution"
graph TD
    ParseStart[VDFBlock.parse] --> FindKey[Find opening quote for key]
    FindKey --> ExtractKey[Extract key string]
    ExtractKey --> SkipWS[getNextNonWhitespaceIndex]
    SkipWS --> CheckBracket{Code point is '{'?}
    CheckBracket -->|Yes| ParseNested[getEndOfBlock and recursive parse]
    CheckBracket -->|No| ExtractVal[Extract quoted string value]
    ParseNested --> AdvanceIdx[Advance index past block]
    ExtractVal --> AdvanceIdx
    AdvanceIdx --> MoreKeys{More keys exist?}
    MoreKeys -->|Yes| FindKey
    MoreKeys -->|No| ReturnBlock[Return VDFBlock instance]
```

Sources:
- `src/main/java/com/github/zomboiddecompiler/steam/VDFBlock.java:63-134`

---

# Page: Decompilation Pipeline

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

# Page: ZomboidDecompiler Orchestration

# ZomboidDecompiler Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java](src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java)
- [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java](src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java)

</details>



## Purpose and Scope
This page details the orchestration architecture implemented in `com.github.zomboiddecompiler.ZomboidDecompiler` [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:21-164](). It covers the complete lifecycle of a decompilation run: validating game installations, mounting the target JAR filesystem, configuring the Vineflower `Decompiler.Builder`, wiring Rosetta metadata plugins, and managing optional features like docstring injection and line number remapping.

---

## 1. Pre-Decompilation Validation and Environment Setup
The orchestration sequence begins when `ZomboidDecompiler.decompile(...)` is invoked [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:61-61]. The process first validates the root game directory and handles operating-system-specific installation layouts.

- **Game Path Assertion:** Asserts that `gamePath` exists and is a directory [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:62-62].
- **Linux Installation Detection:** Checks for the presence of `projectzomboid.sh`. If detected, it resolves the nested `projectzomboid` subdirectory containing the actual game assets [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:64-71].
- **Output Directory Management:** If the output directory exists, `FileUtils.clearDirectory(outputPath)` is called [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:73-74]. Otherwise, directories are created recursively [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:76-83].
- **JAR Verification:** Verifies that `projectzomboid.jar` exists within the game path [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:85-89]. If the `jarGame` flag is active, the raw game JAR is copied into the output directory [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:91-97].

```mermaid
graph TD
    A["ZomboidDecompiler.decompile"] --> B["Validate gamePath existence"]
    B --> C{"projectzomboid.sh exists?"}
    C -- Yes --> D["Resolve projectzomboid subdirectory"]
    C -- No --> E["Verify projectzomboid.jar"]
    D --> E
    E --> F{"jarGame enabled?"}
    F -- Yes --> G["Copy projectzomboid.jar to output"]
    F -- No --> H["Mount Jar Filesystem"]
    G --> H

    subZ1["Sources: ZomboidDecompiler.java (lines 61-97)"]
    style subZ1 fill:none,stroke:none
```
*Figure 1: Validation and environment preparation flow.*

Sources: `src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:61-97`

---

## 2. JAR Filesystem Mounting and Context Sources
Once validated, `projectzomboid.jar` is mounted using Java's NIO filesystem API, creating an in-memory view of the archive used by both the result saver and context sources.

- **Filesystem Initialization:** `FileSystems.newFileSystem(gameJar)` opens the JAR as a virtual file system [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:99-106].
- **Result Saver:** Instantiates `ZomboidResultSaver` targeting the output source directory alongside the mounted game JAR filesystem [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:108-108].
- **Context Sources:** Constructs two separate `ZomboidContextSource` instances—one for primary game classes (`isLibrary = false`) and another for dependency resolution (`isLibrary = true`) [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:109-110].

Sources: `src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:99-110`

---

## 3. Vineflower Decompiler.Builder Configuration & Preferences
The core decompilation engine is configured using Vineflower's fluent `Decompiler.Builder` pattern.

```mermaid
graph TD
    Bld["Decompiler.builder()"] --> Inp["inputs(gameSource)"]
    Bld --> Out["output(resultSaver)"]
    Bld --> Lib["libraries(dependencySource)"]
    Bld --> Opt["options (Preferences & Plugins)"]
    Opt --> ASCII["ASCII_STRING_CHARACTERS"]
    Opt --> Ban["BANNER"]
    Opt --> Runtime["INCLUDE_JAVA_RUNTIME"]
    Opt --> Nam["RosettaPlugin.TYPE_NAMER_PROPERTY_NAME"]
    
    subZ2["Sources: ZomboidDecompiler.java (lines 112-132)"]
    style subZ2 fill:none,stroke:none
```
*Figure 2: Code entity mapping for `Decompiler.Builder` configuration.*

- **Inputs and Outputs:** Wired with `gameSource` and `resultSaver` [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:112-114].
- **Preferences:** Sets ASCII string representation, custom banner string incorporating version details, error reporting URLs, JRE runtime path (`jre64`), and indentation rules [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:115-131].
- **Plugin Wiring:** Injects resource namespaces and registers `ZomboidTypeNameProvider` as the type naming strategy [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:130-131].

Sources: `src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:112-131`

---

## 4. Optional Features Wiring
Depending on CLI flags, the orchestration pipeline injects optional modules into the builder:

- **Docstring Injection (`addDocstrings`):** If enabled, `IFabricJavadocProvider.PROPERTY_NAME` is configured with an instance of `RosettaJavadocProvider` to populate class, field, and method documentation from Rosetta metadata [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:133-135].
- **Line Number Remapping (`remapLineNumbers`):** Creates a `.backup` copy of `projectzomboid.jar`, enables `BYTECODE_SOURCE_MAPPING`, and instructs `ZomboidResultSaver` to rewrite line numbers for debugger attachment [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:137-151].
- **Custom Vineflower Arguments:** Iterates over any user-supplied `VineflowerArgument` collection and appends them to the builder configuration [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:153-155].

Sources: `src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:133-155`

---

## 5. Type Naming Strategy (`ZomboidTypeNameProvider`)
To ensure clean local variable names in decompiled code, `ZomboidTypeNameProvider` implements `ITypeNameProvider` [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:10-10]. 

```mermaid
graph TD
    Inv["ZomboidTypeNameProvider.nameVar(VarType type)"] --> Get["VineflowerUtils.getRawTypeName(type)"]
    Get --> Chk{"TYPE_NAME_OVERRIDES contains type?"}
    Chk -- Yes --> Ret["Return override name (e.g. 'square', 'item')"]
    Chk -- No --> Fall["DEFAULT_TYPE_NAME_PROVIDER.nameVar(type)"]
    Fall --> Sub["Strip 'iso' prefix if present & lowerCamelCase"]
    Sub --> Ret2["Return formatted local variable name"]

    subZ3["Sources: ZomboidTypeNameProvider.java (lines 10-28)"]
    style subZ3 fill:none,stroke:none
```
*Figure 3: Code entity mapping for local variable naming execution.*

- **Type Overrides:** Checks against a predefined map (`TYPE_NAME_OVERRIDES`) for common Project Zomboid engine classes (e.g., mapping `zombie/iso/IsoGridSquare` to `square`, `zombie/inventory/InventoryItem` to `item`) [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:30-41]. Array dimensions automatically append an `s` pluralization suffix [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:16-18].
- **Default Fallback:** Falls back to `DefaultTypeNameProvider`, strips any leading `iso` prefixes, and formats the result in lower camel case [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:22-28].

Sources: `src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:10-44`

---

# Page: Context Source & Class Filtering

# Context Source & Class Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/FileUtils.java](src/main/java/com/github/zomboiddecompiler/FileUtils.java)
- [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java](src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java)

</details>



The purpose of this section is to document `ZomboidContextSource`, which acts as the primary bridge between Vineflower's decompilation pipeline and the target `projectzomboid.jar` file. It implements Vineflower's `IContextSource` interface to manage entry scanning, apply class filtering rules via `ClassPatterns`, provide input streams for class files, and construct output sinks for saving decompilation results.

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:18-118]()`

---

## 1. ZomboidContextSource Architecture & Entry Scanning

`ZomboidContextSource` encapsulates a mounted jar file system (`FileSystem`) and an optional pattern filter configuration. When Vineflower requests the list of entries to decompile, `getEntries()` initiates a recursive directory scan starting from the root directories of the jar file system.

```mermaid
graph TD
    A["ZomboidContextSource.getEntries()"] --> B["jarFilesystem.getRootDirectories()"]
    B --> C["scanDirectory(Path current, List<Entry> classes, List<String> directories)"]
    C --> D{"Is Directory?"}
    D -- Yes --> E{"invertPatterns != patterns.partialMatch(file)"}
    E -- Yes --> C
    D -- No --> F{"file.endsWith(.class) && invertPatterns != patterns.fullMatch(file)"}
    F -- Yes --> G["classes.add(Entry.atBase(...))"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Entry Scanning Data Flow from Natural Language Concepts to Code Symbols*

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:33-67]()`

The `scanDirectory` method recursively iterates over directory paths using `Files.list(current)`. If a file is a directory and its path satisfies the partial match criteria (adjusted by `invertPatterns`), it recurses further. If a file ends with `.class` and meets the full match criteria, it is registered as an entry via `Entry.atBase(...)`.

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:44-67]()`

---

## 2. ClassPatterns and Matching Semantics

Class filtering is governed by the inner `ClassPatterns` class, which manages separate collections of positive and negative `ClassPattern` rules parsed from comma-separated CLI arguments.

```mermaid
graph TD
    A["ClassPatterns.fullMatch(Path path)"] --> B{"Matches any negativePatterns?"}
    B -- Yes --> C["Return false"]
    B -- No --> D{"Matches any positivePatterns?"}
    D -- Yes --> E["Return true"]
    D -- No --> F["Return false"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Evaluation Logic for Class Pattern Matching*

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:120-148]()`

### Matching Rules
- **Full Match (`fullMatch`)**: Determines whether an individual class file relative to the classpath root should be processed. A class matches if no negative (`-`) pattern matches and at least one positive pattern matches.
- **Partial Match (`partialMatch`)**: Evaluates directories that could potentially lead to matching class files during recursive traversal, allowing pruning of unselected packages early in the scan phase.
- **Inversion (`invertPatterns`)**: When enabled via command-line flags, it flips the inclusion logic, allowing developers to exclude specific packages or process only inverse subsets.

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:130-174]()`

---

## 3. Input Streams and Output Sinks

### Input Provision
When Vineflower requires bytecode for a specific class entry, it invokes `getInputStream(String className)`, which resolves the class path against the underlying jar file system.

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:69-72]()`

### Output Sinks
`createOutputSink(IResultSaver saver)` provisions an anonymous `IOutputSink` implementation. This sink intercepts decompiled classes, directories, and archives produced by Vineflower and forwards them to the underlying `IResultSaver` implementation (such as `ZomboidResultSaver` or `ConsoleDecompiler`).

- `begin()`: Initializes archive creation and root folders unless using the console decompiler.
- `acceptClass(...)`: Forwards class files, qualified names, source text, and bytecode-to-source line mapping tables to the saver.
- `acceptDirectory(...)`: Saves directory structures.
- `close()`: Finalizes archive storage.

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:75-107]()`

---

# Page: Output, Result Saving & File Utilities

# Output, Result Saving & File Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/FileUtils.java](src/main/java/com/github/zomboiddecompiler/FileUtils.java)
- [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java](src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java)
- [src/main/java/com/github/zomboiddecompiler/ZomboidResultSaver.java](src/main/java/com/github/zomboiddecompiler/ZomboidResultSaver.java)

</details>



### Purpose and Scope
This section details how decompiled class files, resources, and archives are handled, written to disk, and packaged within `ZomboidDecompiler`. It focuses on the core classes responsible for output persistence (`ZomboidResultSaver`), context sink wiring (`ZomboidContextSource`), and file system manipulation utilities (`FileUtils`).

---

## 1. `ZomboidResultSaver` Implementation & Data Flow

`ZomboidResultSaver` implements Vineflower's `IResultSaver` interface [src/main/java/com/github/zomboiddecompiler/ZomboidResultSaver.java:20](). Because Vineflower's native `DirectoryResultSaver` is declared as `final` and lacks necessary hooks, `ZomboidResultSaver` duplicates and extends directory-saving functionality to support custom workflows, such as conditional bytecode-to-source line number remapping.

### Core Methods and Responsibilities

- `saveClassFile(String path, String qualifiedName, String entryName, String content, int[] mapping)`: Writes decompiled source strings into files on disk using `Files.newBufferedWriter` [src/main/java/com/github/zomboiddecompiler/ZomboidResultSaver.java:85-94](). If `remapLineNumbers` is enabled and mapping data exists (`mapping.length > 0`), it constructs a mapping map and invokes `LineRemapper.remapClass` on matching `.class` and inner class files [src/main/java/com/github/zomboiddecompiler/ZomboidResultSaver.java:98-130]().
- `saveDirEntry` / `saveFolder`: Ensures target directory structures exist on disk via `Files.createDirectories` [src/main/java/com/github/zomboiddecompiler/ZomboidResultSaver.java:51-73]().
- `copyFile` / `copyEntry`: Manages the extraction and replication of non-class resources from source jars or external file paths into the output directory [src/main/java/com/github/zomboiddecompiler/ZomboidResultSaver.java:76-146]().

### Result Saving Pipeline Diagram

```mermaid
graph TD
    ZCS["ZomboidContextSource.createOutputSink"] -->|passes saver| ZRS["ZomboidResultSaver"]
    ZRS -->|calls saveClassFile| WRT["Files.newBufferedWriter"]
    ZRS -->|checks remapLineNumbers| LRM["LineRemapper.remapClass"]
    LRM -->|rewrites bytecode| CLS["Class Files (.class)"]
```
*Sources: `src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:75-107`, `src/main/java/com/github/zomboiddecompiler/ZomboidResultSaver.java:37-131`*

---

## 2. File Utilities (`FileUtils`)

The `FileUtils` class provides helper methods for recursive directory clearing, file copying, and zip archive creation [src/main/java/com/github/zomboiddecompiler/FileUtils.java:14-107](). These utilities are used throughout the decompiler for setting up output directories and packaging final build artifacts.

### Key Functions

- `zipDirectory(Path in, Path out)`: Opens a target ZIP file system using `FileSystems.newFileSystem` with `create=true` env properties and recursively copies the input directory into the archive root [src/main/java/com/github/zomboiddecompiler/FileUtils.java:20-32]().
- `zipPaths(List<Path> in, Path base, Path out)`: Generates a ZIP archive containing a specific list of paths relative to an optional base path [src/main/java/com/github/zomboiddecompiler/FileUtils.java:43-58]().
- `copyFileOrDirectory(Path source, Path destination)`: Recursively traverses directory structures or copies individual files using `Files.copy` [src/main/java/com/github/zomboiddecompiler/FileUtils.java:60-79]().
- `clearDirectory(Path directory)`: Deletes all files and subdirectories within a given path recursively, asserting that the target is a valid directory [src/main/java/com/github/zomboiddecompiler/FileUtils.java:85-102]().

### File Operations and Zip Archiving Diagram

```mermaid
graph TD
    FU["FileUtils"] -->|zipDirectory| FSF["FileSystems.newFileSystem"]
    FSF -->|creates zip| ZP["ZIP Archive"]
    FU -->|copyFileOrDirectory| CP["Files.copy or Files.createDirectory"]
    FU -->|clearDirectory| DEL["Files.delete"]
```
*Sources: `src/main/java/com/github/zomboiddecompiler/FileUtils.java:14-107`*

---

## 3. Output Sinks and Context Source Integration

`ZomboidContextSource` bridges Vineflower's decompilation tasks with the result persistence layer by implementing `IContextSource.createOutputSink(IResultSaver saver)` [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:75-107](). 

The anonymous `IOutputSink` implementation interacts with `ZomboidResultSaver` as follows:
- `begin()`: Initializes archive creation (if applicable) and creates the root folder via `saver.saveFolder("")` [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:77-83]().
- `acceptClass(...)`: Delegates directly to `saver.saveClassFile(...)` [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:85-88]().
- `acceptDirectory(...)`: Triggers folder creation on the saver [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:90-93]().
- `close()`: Finalizes archive writing via `saver.closeArchive(...)` [src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java:103-105]().

### Sources
- `src/main/java/com/github/zomboiddecompiler/ZomboidContextSource.java`
- `src/main/java/com/github/zomboiddecompiler/ZomboidResultSaver.java`
- `src/main/java/com/github/zomboiddecompiler/FileUtils.java`

---

# Page: Line Number Remapping

# Line Number Remapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/LineRemapper.java](src/main/java/com/github/zomboiddecompiler/LineRemapper.java)
- [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java](src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java)

</details>



Line number remapping allows developers to attach debuggers directly to the generated source files produced by the decompilation process. Because decompilers alter line structures, raw class files in the game's original jar file do not match the line numbers of the decompiled source code. The line remapping subsystem solves this by modifying the bytecode of the original game jar's class files (`projectzomboid.jar`) to reflect the line numbers of the newly generated sources.

---

## Configuration and Triggering in `ZomboidDecompiler`

Line remapping is an optional feature controlled via CLI configuration. When enabled, `ZomboidDecompiler` backs up the original `projectzomboid.jar` file, instructs Vineflower to emit bytecode source mapping metadata, and enables remapping inside the result saver pipeline.

The configuration sequence inside `ZomboidDecompiler` is handled as follows:

```java
if (remapLineNumbers) {
    try {
        Path backupJar = gameJar.resolveSibling(gameJar.getFileName() + ".backup");
        Files.copy(gameJar, backupJar, StandardCopyOption.REPLACE_EXISTING);
        builder.option(IFernflowerPreferences.BYTECODE_SOURCE_MAPPING, true);
        resultSaver.setRemapLineNumbers(true);
    }
    catch (IOException e) {
        log.log(e);
        log.log("Could not create jar backup. Line remapping is cancelled.");
    }
}
```

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:137-151]()

---

## ASM Rewriting Pipeline (`LineRemapper`)

The actual transformation of class files is implemented in `LineRemapper` using the ObjectWeb ASM library (`org.objectweb.asm`). 

### Core Entrypoint: `remapClass`

The `remapClass` method reads an input class file using `ClassReader`, sets up a `ClassWriter`, and processes the class using a custom `ClassLineRemapper` visitor chain configured with the provided line mappings.

```java
public static void remapClass(Path file, Path destination, Map<Integer, Integer> mappings) {
    assert Files.exists(file) && Files.isRegularFile(file);

    try {
        try (InputStream is = Files.newInputStream(file)) {
            ClassReader reader = new ClassReader(is);
            ClassWriter writer = new ClassWriter(0);
            reader.accept(new ClassLineRemapper(Opcodes.ASM9, writer, new LineNumbers(mappings)), 0);
            Files.write(destination, writer.toByteArray());
        }
    } catch (IOException e) {
        throw new RuntimeException(e);
    }
}
```

Sources: [src/main/java/com/github/zomboiddecompiler/LineRemapper.java:45-58]()

---

### Line Number Resolution Strategy (`LineNumbers`)

The `LineNumbers` inner class encapsulates the source line mapping table and provides safe lookup semantics. If an exact bytecode line number mapping does not exist, it scans forward or falls back to boundary constraints (`max`).

```java
Integer getSourceLineNumber(Integer line) {
    if (line == 0) {
        return 0;
    } else if (line >= max) {
        return mappings.get(max);
    } else {
        while (line < max) {
            Integer sourceLine = mappings.get(line);
            if (sourceLine != null) {
                return sourceLine;
            }
            line++;
        }
        return mappings.get(max);
    }
}
```

Sources: [src/main/java/com/github/zomboiddecompiler/LineRemapper.java:60-86]()

---

### Class and Method Visitors

ASM visitors traverse the class structure to intercept line number debug instructions (`visitLineNumber`) and rewrite them using the `LineNumbers` lookup table.

- `ClassLineRemapper` implements `ClassVisitor` and intercepts method declarations, returning a wrapped `MethodLineRemapper`.
- `MethodLineRemapper` implements `MethodVisitor` and intercepts `visitLineNumber` calls to translate bytecode line numbers into decompiled source line numbers.

```java
private static final class MethodLineRemapper extends MethodVisitor {
    private final LineNumbers lineNumbers;

    private MethodLineRemapper(int api, MethodVisitor methodVisitor, LineNumbers lineNumbers) {
        super(api, methodVisitor);
        this.lineNumbers = lineNumbers;
    }

    @Override
    public void visitLineNumber(int line, Label start) {
        super.visitLineNumber(lineNumbers.getSourceLineNumber(line), start);
    }
}
```

Sources: [src/main/java/com/github/zomboiddecompiler/LineRemapper.java:103-134]()

---

## Data Flow Diagram

The following diagram illustrates the data flow from configuration in `ZomboidDecompiler` to bytecode re-writing via ASM visitors in `LineRemapper`.

```mermaid
graph TD
    A["ZomboidDecompiler.decompile"] -->|"enables BYTECODE_SOURCE_MAPPING"| B["Vineflower Decompiler"]
    B -->|"outputs source mapping metadata"| C["ZomboidResultSaver"]
    C -->|"triggers remapping"| D["LineRemapper.remapClass"]
    D -->|"reads class via ClassReader"| E["ClassLineRemapper"]
    E -->|"visits methods via MethodLineRemapper"| F["LineNumbers.getSourceLineNumber"]
    F -->|"translates line numbers"| G["ClassWriter / Rewritten Class File"]
```

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:137-151](), [src/main/java/com/github/zomboiddecompiler/LineRemapper.java:38-135]()

---

## Natural Language to Code Entity Space

The table below bridges high-level architectural concepts to their concrete code implementations within the remapping subsystem.

| Natural Language Concept | Code Entity | Role |
| :--- | :--- | :--- |
| Remap Option Switch | `ZomboidDecompiler.remapLineNumbers` [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:36]() | Flag controlling whether line remapping is performed. |
| Line Mapping Container | `LineRemapper.LineNumbers` [src/main/java/com/github/zomboiddecompiler/LineRemapper.java:60-101]() | Holds bytecode-to-source map entries and max line bounds. |
| ASM Class Visitor | `LineRemapper.ClassLineRemapper` [src/main/java/com/github/zomboiddecompiler/LineRemapper.java:118-134]() | Traverses class members and intercepts method creation. |
| ASM Method Visitor | `LineRemapper.MethodLineRemapper` [src/main/java/com/github/zomboiddecompiler/LineRemapper.java:103-116]() | Intercepts line number instructions for bytecode modification. |

### Architectural Mapping Diagram

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["Remap Option Switch"]
        NL2["Line Mapping Container"]
        NL3["ASM Class Visitor"]
        NL4["ASM Method Visitor"]
    end
    subgraph "CodeEntitySpace"
        CE1["ZomboidDecompiler.remapLineNumbers"]
        CE2["LineRemapper.LineNumbers"]
        CE3["LineRemapper.ClassLineRemapper"]
        CE4["LineRemapper.MethodLineRemapper"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [src/main/java/com/github/zomboiddecompiler/ZomboidDecompiler.java:36](), [src/main/java/com/github/zomboiddecompiler/LineRemapper.java:60-134]()

---

# Page: Logging

# Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/DummyLogger.java](src/main/java/com/github/zomboiddecompiler/DummyLogger.java)
- [src/main/java/com/github/zomboiddecompiler/ILogger.java](src/main/java/com/github/zomboiddecompiler/ILogger.java)
- [src/main/java/com/github/zomboiddecompiler/StreamLogger.java](src/main/java/com/github/zomboiddecompiler/StreamLogger.java)

</details>



## Purpose and Scope

This page documents the logging subsystem of ZomboidDecompiler. The logging architecture provides a decoupled interface for recording diagnostic output, progress updates, and exception stack traces during the decompilation and metadata-processing pipelines. It consists of a core interface (`ILogger`) and concrete implementations (`StreamLogger` and `DummyLogger`) designed to route logs to files, print streams, or suppress them entirely.

Sources:
- `[src/main/java/com/github/zomboiddecompiler/ILogger.java:1-6]()`
- `[src/main/java/com/github/zomboiddecompiler/StreamLogger.java:1-31]()`
- `[src/main/java/com/github/zomboiddecompiler/DummyLogger.java:1-9]()`

---

## The Logging Interface (`ILogger`)

The foundation of the logging subsystem is the `ILogger` interface, which defines two primary methods for message and exception recording:
- `void log(String text)`: Records a text message.
- `void log(Exception exception)`: Records an exception, typically capturing its stack trace.

```java
public interface ILogger {
    void log(String text);
    void log(Exception exception);
}
```

Sources:
- `[src/main/java/com/github/zomboiddecompiler/ILogger.java:1-6]()`

---

## Concrete Logger Implementations

### StreamLogger

`StreamLogger` implements `ILogger` by wrapping a standard `PrintStream` or instantiating one from a target `File`. It directs text output via `PrintStream.println` and exception stack traces via `Exception.printStackTrace`.

Key constructors and methods in `StreamLogger`:
- `StreamLogger(File file)`: Opens a `PrintStream` targeting the specified file, throwing `FileNotFoundException` if creation fails.
- `StreamLogger(PrintStream stream)`: Wraps an existing `PrintStream` (e.g., `System.out` or `System.err`).
- `log(String text)`: Writes the string to the underlying `PrintStream`.
- `log(Exception exception)`: Dumps the exception stack trace into the stream.
- `getStream()`: Exposes the underlying `PrintStream`.

Sources:
- `[src/main/java/com/github/zomboiddecompiler/StreamLogger.java:1-31]()`

### DummyLogger

`DummyLogger` provides a null-object pattern (no-op) implementation of `ILogger`. Both `log(String)` and `log(Exception)` contain empty bodies, allowing callers to disable logging entirely without introducing null checks.

Sources:
- `[src/main/java/com/github/zomboiddecompiler/DummyLogger.java:1-9]()`

---

## Architecture and Data Flow

### Logger Class Hierarchy

```mermaid
classDiagram
    direction TB
    class "ILogger" {
        <<interface>>
        +log(String text)
        +log(Exception exception)
    }
    class "StreamLogger" {
        -PrintStream stream
        +StreamLogger(File file)
        +StreamLogger(PrintStream stream)
        +log(String text)
        +log(Exception exception)
        +getStream() PrintStream
    }
    class "DummyLogger" {
        +log(String text)
        +log(Exception exception)
    }
    ILogger <|.. StreamLogger
    ILogger <|.. DummyLogger
```

Sources:
- `[src/main/java/com/github/zomboiddecompiler/ILogger.java:1-6]()`
- `[src/main/java/com/github/zomboiddecompiler/StreamLogger.java:1-31]()`
- `[src/main/java/com/github/zomboiddecompiler/DummyLogger.java:1-9]()`

### Logging Data Flow

```mermaid
sequenceDiagram
    autonumber
    participant Caller as "DecompilerOrchestrator"
    participant Logger as "StreamLogger"
    participant Target as "PrintStream/File"

    Caller->>Logger: log(String text)
    Logger->>Target: stream.println(text)
    
    Caller->>Logger: log(Exception exception)
    Logger->>Target: exception.printStackTrace(stream)
```

Sources:
- `[src/main/java/com/github/zomboiddecompiler/StreamLogger.java:1-31]()`

---

# Page: Rosetta Metadata Subsystem

# Rosetta Metadata Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java)

</details>



The Rosetta Metadata Subsystem is a core component of `ZomboidDecompiler` designed to ingest, parse, and apply community-driven documentation, parameter names, type hints, and annotations to the decompiled Project Zomboid bytecode. Because raw decompilation often results in obfuscated parameter names (such as `arg0`, `arg1`) and lacks domain-specific documentation, Rosetta files (written in JSON or YAML formats) enrich the output of Vineflower with accurate semantic information.

For details on how metadata is structured, see [Rosetta Data Model](#3.1). For details on file discovery and parsing logic, see [Rosetta Parser](#3.2).

```mermaid
graph TD
    RosettaFiles["Rosetta Files (YAML/JSON)"] -->|Parsed by| RosettaParser["RosettaParser"]
    RosettaParser -->|Builds| DataModel["Rosetta Data Model (RosettaPackage, RosettaClass, etc.)"]
    DataModel -->|Consumed by| RosettaPlugin["RosettaPlugin & RosettaJavadocProvider"]
    RosettaPlugin -->|Injects Javadocs & Names into| Vineflower["Vineflower Decompiler Output"]
```
Sources: `src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:1-89`

---

## Rosetta Data Model

The Rosetta Data Model represents the hierarchical structure of Java packages, classes, methods, constructors, fields, parameters, and return types defined within Rosetta metadata files. Classes such as `RosettaPackage`, `RosettaClass`, `RosettaField`, and `RosettaExecutable` hold metadata attributes such as deprecation flags, notes, and custom names.

For complete details on the underlying Java classes, attributes, and structures, see [Rosetta Data Model](#3.1).

```mermaid
graph TD
    RosettaPackage["RosettaPackage"] -->|Contains| RosettaClass["RosettaClass"]
    RosettaClass -->|Contains| RosettaField["RosettaField"]
    RosettaClass -->|Contains| RosettaMethod["RosettaMethod"]
    RosettaClass -->|Contains| RosettaConstructor["RosettaConstructor"]
    RosettaMethod -->|Contains| RosettaParameter["RosettaParameter"]
    RosettaMethod -->|Contains| RosettaReturn["RosettaReturn"]
    RosettaConstructor -->|Contains| RosettaParameter
```
Sources: `src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:97-185`

---

## Rosetta Parser

The Rosetta Parser subsystem is responsible for traversing metadata directories, identifying valid JSON and YAML resource files, validating version schemas (such as version `1.1`), and translating raw maps into instantiated data model objects. The central driver for this logic is `RosettaParser`, which interacts with external libraries like SnakeYAML and `org.json` to process schema definitions.

For complete details on file walking, stream reading, and mapping logic, see [Rosetta Parser](#3.2).

```mermaid
graph TD
    Directory["Directory Path"] -->|Files.walk| Walk["RosettaParser.parseDirectory"]
    Walk -->|Match .json| Json["RosettaParser.parseJson"]
    Walk -->|Match .yml| Yaml["RosettaParser.parseYaml"]
    Json --> ParseFile["RosettaParser.parseFile"]
    Yaml --> ParseFile
    ParseFile --> Populate["RosettaPackage List"]
```
Sources: `src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:19-42`

---

# Page: Rosetta Data Model

# Rosetta Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaConstructor.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaConstructor.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaExecutable.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaExecutable.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaField.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaField.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaPackage.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaPackage.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParameter.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParameter.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaReturn.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaReturn.java)

</details>



## Purpose and Scope
The Rosetta Data Model defines the in-memory object hierarchy used to represent community-curated metadata for Project Zomboid classes, fields, methods, constructors, parameters, and return types. This model acts as an abstraction layer between raw/parsed metadata files (such as YAML or JSON) and the Vineflower plugin integration, enabling custom documentation (Javadoc), parameter names, method signatures, and deprecation markers to be injected into the decompiled output.

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaPackage.java:1-26]()`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:10-85]()`

---

## Hierarchical Structure Overview

The Rosetta data model is organized hierarchically starting from packages down to individual parameters and return values. 

```mermaid
classDiagram
    direction TB
    class RosettaPackage {
        -String name
        -List~RosettaClass~ classes
        +String getName()
        +void addClass(RosettaClass clazz)
        +List~RosettaClass~ getClasses()
    }
    class RosettaClass {
        -String name
        -List~RosettaMethod~ methods
        -Map~String,RosettaField~ fields
        -List~RosettaConstructor~ constructors
        -String notes
        -boolean deprecated
        ~RosettaPackage pkg
        +String getQualifiedName()
        +List~RosettaMethod~ getMethods()
        +Map~String,RosettaField~ getFields()
        +List~RosettaConstructor~ getConstructors()
    }
    class RosettaExecutable {
        <<interface>>
        +void setNotes(String notes)
        +String getNotes()
        +List~RosettaParameter~ getParameters()
        +void addParameter(RosettaParameter parameter)
        +void setDeprecated(boolean deprecated)
        +boolean isDeprecated()
        +RosettaReturn getReturn()
    }
    class RosettaMethod {
        -String name
        -String notes
        -RosettaReturn returns
        -List~RosettaParameter~ parameters
        -boolean isStatic
        -boolean deprecated
        ~RosettaClass clazz
        +String getQualifiedName()
        +String getSignatureString()
    }
    class RosettaConstructor {
        -List~RosettaParameter~ parameters
        -String notes
        -boolean deprecated
        ~RosettaClass clazz
        +String getQualifiedName()
    }
    class RosettaField {
        -String name
        -String type
        -String notes
        -boolean deprecated
        ~RosettaClass clazz
        +String getName()
        +String getType()
    }
    class RosettaParameter {
        -String name
        -String type
        -String notes
        +String getName()
        +String getType()
    }
    class RosettaReturn {
        -String name
        -String type
        -String notes
        +String getName()
        +String getType()
    }

    RosettaPackage "1" --> "*" RosettaClass : "contains"
    RosettaClass "1" --> "*" RosettaMethod : "contains"
    RosettaClass "1" --> "*" RosettaConstructor : "contains"
    RosettaClass "1" --> "*" RosettaField : "contains"
    RosettaExecutable <|.. RosettaMethod : "implements"
    RosettaExecutable <|.. RosettaConstructor : "implements"
    RosettaExecutable "1" --> "*" RosettaParameter : "has parameters"
    RosettaExecutable "1" --> "1" RosettaReturn : "returns"
    RosettaField "1" --> "1" RosettaClass : "belongs to"
```

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaPackage.java:6-27]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:10-85]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaExecutable.java:5-16]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java:8-102]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaConstructor.java:8-62]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaField.java:5-44]`

---

## Core Entities

### RosettaPackage & RosettaClass
*   `RosettaPackage`: Represents a Java package containing a collection of classes (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaPackage.java:6-26]()`). It maintains a back-reference when classes are added via `addClass(RosettaClass clazz)` (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaPackage.java:14-17]()`).
*   `RosettaClass`: Represents a targeted class file definition (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:10-85]()`). It holds lists of `RosettaMethod` (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:12]()`) and `RosettaConstructor` (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:14]()`), a map of `RosettaField` objects keyed by name (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:13]()`), and class-level metadata like `notes` (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:15]()`) and `deprecated` (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:16]()`).
*   `getQualifiedName()`: Constructs the fully qualified name of the class by prefixing it with the package name if available (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:47-52]()`).

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaPackage.java:6-27]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:10-85]`

### Executables (`RosettaExecutable`, `RosettaMethod`, `RosettaConstructor`)
*   `RosettaExecutable`: An interface implemented by both methods and constructors to unify parameter manipulation, deprecation status, notes, and return type access (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaExecutable.java:5-16]()`).
*   `RosettaMethod`: Represents a class method (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java:8-102]()`). Tracks whether the method is static (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java:14]()`), its return type (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java:12]()`), parameters (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java:13]()`), and provides signature formatting via `getSignatureString()` (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java:35-42]()`).
*   `RosettaConstructor`: Represents a class constructor (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaConstructor.java:8-62]()`). Its return type defaults to `RosettaReturn.VOID` (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaConstructor.java:55-57]()`), and its qualified name helper generates index-based identifiers (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaConstructor.java:23-28]()`).

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaExecutable.java:5-16]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java:8-102]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaConstructor.java:8-62]`

### Members and Parameters (`RosettaField`, `RosettaParameter`, `RosettaReturn`)
*   `RosettaField`: Holds field name, field type, documentation notes, and deprecation status (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaField.java:5-44]()`).
*   `RosettaParameter`: Stores parameter name, parameter type, and optional notes (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParameter.java:3-28]()`).
*   `RosettaReturn`: Encapsulates return type information and documentation notes (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaReturn.java:3-30]`). It includes a static constant `VOID` representing empty return values (`[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaReturn.java:8]()`).

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaField.java:5-44]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParameter.java:3-28]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaReturn.java:3-30]`

---

## Summary Table of Model Properties

| Class / Interface | Key Fields | Primary Responsibilities |
| :--- | :--- | :--- |
| `RosettaPackage` | `name`, `classes` | Groups classes within a common namespace. |
| `RosettaClass` | `name`, `methods`, `fields`, `constructors`, `notes`, `deprecated` | Represents a type structure and aggregates its members. |
| `RosettaExecutable` | N/A (Interface) | Unifies method and constructor behavior. |
| `RosettaMethod` | `name`, `returns`, `parameters`, `isStatic`, `deprecated`, `notes` | Defines method signatures, flags, and Javadoc notes. |
| `RosettaConstructor` | `parameters`, `deprecated`, `notes` | Defines constructor signatures and Javadoc notes. |
| `RosettaField` | `name`, `type`, `deprecated`, `notes` | Stores field specifications and documentation. |
| `RosettaParameter` | `name`, `type`, `notes` | Names and types method/constructor parameters. |
| `RosettaReturn` | `name`, `type`, `notes` | Describes method return values and documentation. |

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaPackage.java:6-27]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaClass.java:10-85]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaMethod.java:8-102]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaConstructor.java:8-62]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaField.java:5-44]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParameter.java:3-28]`, `[src/main/java/com/github/zomboiddecompiler/rosetta/RosettaReturn.java:3-30]`

---

# Page: Rosetta Parser

# Rosetta Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java)

</details>



## Purpose and Scope
This page details the implementation of `com.github.zomboiddecompiler.rosetta.RosettaParser` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:16-185](), which is responsible for discovering, reading, validating, and structuring community-written metadata files (stored in JSON or YAML formats adhering to schema version 1.1) into memory-resident package models (`RosettaPackage`, `RosettaClass`, `RosettaField`, etc.). These parsed models are later consumed by the Vineflower plugin integration to inject renames, parameter names, and Javadocs.

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:1-185]()

---

## Directory Discovery and File Loading

The parser initiates its processing via `parseDirectory(Path directory)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:19-42](). This method asserts that the supplied path exists and is a directory [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:20](), then uses `Files.walk(directory)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:22]() to traverse all nested files recursively.

During the traversal:
- Files ending with `.json` (case-insensitive) are processed by `parseJson(InputStream)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:24-30]().
- Files ending with `.yml` (case-insensitive) are processed by `parseYaml(InputStream)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:31-37]().

```mermaid
graph TD
    A["parseDirectory(Path)"] --> B["Files.walk(directory)"]
    B --> C{"File Extension?"}
    C -->|".json"| D["parseJson(InputStream)"]
    C -->|".yml"| E["parseYaml(InputStream)"]
    D --> F["parseFile(Map)"]
    E --> F["parseFile(Map)"]
    F --> G["packages.add(...)"]

    sub5["Natural Language Space to Code Entity Space"]
    style sub5 fill:none,stroke:none
```
*Figure 1: Directory traversal and file routing flow from natural language file discovery to internal code entities.*

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:19-42]()

---

## Format Parsers: JSON and YAML

Once a file is identified, its stream is handed off to the respective format parser:

1. **JSON Parsing**: `parseJson(InputStream stream)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:44-58]() reads the character stream into a string, normalizes newlines, instantiates an `org.json.JSONObject`, converts it to a standard Java `Map<String, Object>`, and delegates to `parseFile(Map)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:56-57]().
2. **YAML Parsing**: `parseYaml(InputStream stream)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:60-63]() utilizes a static SnakeYAML Engine `Load` instance (`RosettaParser.yaml`) configured via `LoadSettings` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:65]() to parse the stream directly into a `Map<String, Object>`, which is then passed to `parseFile(Map)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:62]().

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:44-65]()

---

## Schema Validation and Root Structure Parsing

The core validation logic resides in `parseFile(Map<String, Object> raw)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:67-90](). It enforces strict structural rules before any objects are instantiated:
- The map must contain a `"version"` key equal to `"1.1"` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:68-69]().
- The map must contain a `"languages"` map containing a `"java"` entry [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:70-78]().
- The Java configuration must contain a `"packages"` mapping [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:80-82]().

If valid, entries are iterated and processed by `parsePackage(Map, String)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:85-87](), appending the resulting `RosettaPackage` instances to the public `packages` list [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:17]().

```mermaid
graph TD
    A["parseFile(Map)"] --> B{"Has version == 1.1?"}
    B -- "No" --> C["Return false"]
    B -- "Yes" --> D{"Has languages.java.packages?"}
    D -- "No" --> C
    D -- "Yes" --> E["Iterate Package Entries"]
    E --> F["parsePackage(Map, String)"]
    F --> G["RosettaPackage instance"]
    G --> H["packages.add(RosettaPackage)"]

    sub5["Natural Language Space to Code Entity Space"]
    style sub5 fill:none,stroke:none
```
*Figure 2: Schema validation mapping raw map structures to `RosettaPackage` objects.*

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:16-90]()

---

## Members, Types, and Attributes

Inside each package, `parseClass(Map, String)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:109-153]() constructs `RosettaClass` objects by parsing:
- **Methods & Static Methods**: Handled via `parseMethod(Map)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:112-128]().
- **Fields & Static Fields**: Handled via `parseFieldArray(Map, RosettaClass)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:130-138](), which iterates entries, extracts names and types via `parseType(Map)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:163-164](), notes, and deprecation flags [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:165-166]().
- **Constructors**: Handled via `parseConstructor(Map)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:140-147]().
- **Class Metadata**: Extracts optional `"notes"` and `"deprecated"` flags with default fallbacks [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:149-150]().
- **Return Types**: Handled by `parseReturn(Map)` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:172-185](), which optimizes `void` returns to `RosettaReturn.VOID` [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:174-176]() or instantiates a new `RosettaReturn` object [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:178-181]().

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:92-185]()

---

# Page: Vineflower Plugin Integration

# Vineflower Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java)

</details>



## Purpose and Scope
This page provides an overview of the `com.github.zomboiddecompiler.rosetta.vineflower` package, which integrates the Rosetta metadata subsystem with the Vineflower decompiler [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:1-104](). The integration encompasses plugin lifecycle registration via service providers, custom variable and parameter naming factories, javadoc providers for injecting community documentation, and helper utilities.

As a parent page, this overview outlines the high-level architecture and links to child pages for detailed technical breakdowns.

Sources:
- `src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java`

---

## 4.1 RosettaPlugin & Plugin Options
The `RosettaPlugin` class implements Vineflower's `Plugin` interface [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:18] to register custom renaming strategies and configuration options. It loads Rosetta metadata packages from a specified directory via `RosettaParser` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:62-75] or from direct decompiler context property injections (`rosetta:namespaces`) [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:83-95].

For full details on service registration, configuration options, and namespace loading, see [RosettaPlugin & Plugin Options](#4.1).

Sources:
- `src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java`

---

## 4.2 Variable & Parameter Naming
Vineflower invokes naming factories provided by plugins to restore original parameter and local variable names using Rosetta definitions. The renaming pipeline spans base name generation, collision resolution, type formatting, and specialized name index translation.

```mermaid
graph TD
    A["Plugin Initialization"] --> B["RosettaNamingFactory"]
    B --> C["RosettaNameProvider"]
    B --> D["Generic Name Providers"]
    C --> E["AbstractRosettaNameProvider"]
    E --> F["Type Namers (ITypeNameProvider)"]
```
*Figure 4.1: Variable and parameter naming subsystem hierarchy.*

For deep dives into the name resolution logic, reserved words handling, and type namers, see [Variable & Parameter Naming](#4.2).

Sources:
- `src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java`

---

## 4.3 Javadoc Injection & VineflowerUtils
To enrich output classes, fields, and methods with community documentation, `RosettaJavadocProvider` implements Vineflower's Javadoc extension hooks. It partners with a `JavadocBuilder` to format strings correctly and uses matching utilities in `VineflowerUtils` to map bytecode elements to Rosetta structures.

```mermaid
graph TD
    A["RosettaJavadocProvider"] --> B["JavadocBuilder"]
    A --> C["VineflowerUtils"]
    C --> D["Bytecode to Rosetta Mapping"]
```
*Figure 4.2: Javadoc injection workflow.*

For detailed explanations of documentation formatting and signature matching, see [Javadoc Injection & VineflowerUtils](#4.3).

Sources:
- `src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java`

---

# Page: RosettaPlugin & Plugin Options

# RosettaPlugin & Plugin Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/META-INF/services/org.jetbrains.java.decompiler.api.plugin.Plugin](src/main/java/META-INF/services/org.jetbrains.java.decompiler.api.plugin.Plugin)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPluginOptions.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPluginOptions.java)

</details>



This page details the implementation of `RosettaPlugin` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:18-104]() and its associated configuration options. `RosettaPlugin` serves as the entry point for integrating community-written metadata (Rosetta) into the Vineflower decompiler pipeline, handling service registration, options loading, namespace ingestion, and context property injection.

## Plugin Registration and META-INF Services

Vineflower discovers plugins via Java's service loader mechanism. `RosettaPlugin` is registered as an implementation of `org.jetbrains.java.decompiler.api.plugin.Plugin` [src/main/java/META-INF/services/org.jetbrains.java.decompiler.api.plugin.Plugin:1]().

When loaded, the plugin exposes metadata such as its unique identifier and description [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:30-37](), provides variable naming factories [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:40-42](), and defines custom plugin options [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:45-47]().

```mermaid
graph TD
    A["ServiceLoader"] -->|"Discovers"| B["META-INF/services/org.jetbrains.java.decompiler.api.plugin.Plugin"]
    B -->|"Instantiates"| C["RosettaPlugin"]
    C -->|"Returns ID & Description"| D["Vineflower Engine"]
    C -->|"Provides IVariableNamingFactory"| E["RosettaNamingFactory"]
    C -->|"Provides PluginOptions"| F["RosettaPluginOptions"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/main/java/META-INF/services/org.jetbrains.java.decompiler.api.plugin.Plugin:1](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:18-47]()*

## Plugin Options & Configuration

Plugin-specific options are declared in `RosettaPluginOptions` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPluginOptions.java:7-17]() using annotations that define their display names, descriptions, and value types.

- `ROSETTA_DIRECTORY` ("rosetta-directory"): Specifies the file path or resource prefix (`$`) pointing to the directory containing Rosetta YAML/JSON metadata files [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPluginOptions.java:8-12]().
- Default configuration initializes `rosetta-directory` to `null` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPluginOptions.java:14-16]().

```mermaid
graph TD
    A["RosettaPluginOptions"] -->|"Defines"| B["ROSETTA_DIRECTORY (rosetta-directory)"]
    B -->|"Type: STRING"| C["PluginOptions.AddDefaults"]
    C -->|"Sets default to null"| D["DecompilerContext"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPluginOptions.java:7-17]()*

## Namespace Loading & Context Property Injection

During initialization (`RosettaPlugin` constructor), namespaces are loaded from disk or decompiler context properties [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:49-58](). 

### Loading Flow
1. **Directory Loading**: Checks `DecompilerContext.getProperty(RosettaPluginOptions.ROSETTA_DIRECTORY)` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:65](). If present, resolves the path [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:67]() and uses `RosettaParser` to parse directory contents into `RosettaPackage` structures [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:71-73]().
2. **Context Property Loading**: Inspects `NAMESPACE_PROPERTY_NAME` (`rosetta:namespaces`) for pre-loaded `List<RosettaPackage>` instances supplied programmatically [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:83-95]().
3. **Integration**: Passes the aggregated packages to both `RosettaJavadocProvider` (if active in the context) and `RosettaNamingFactory` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:52-57]().

```mermaid
graph TD
    A["RosettaPlugin Constructor"] --> B["loadNamespaces()"]
    B --> C["Check rosetta-directory Property"]
    C -->|"Valid Path"| D["RosettaParser.parseDirectory()"]
    C -->|"Null / Invalid"| E["Log Warning / Skip"]
    D --> F["Add to namespaces List"]
    B --> G["getPropertyNamespaces()"]
    G -->|"Extract rosetta:namespaces"| F
    F --> H["Inject into RosettaJavadocProvider"]
    F --> I["Inject into RosettaNamingFactory"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:49-103]()*

## Summary of Constants and Properties

| Constant Name | Field / Property Key | Type / Role | Source Location |
| :--- | :--- | :--- | :--- |
| `NAMESPACE_PROPERTY_NAME` | `"rosetta:namespaces"` | `List<RosettaPackage>` injected via decompiler context | `RosettaPlugin.java:23` |
| `TYPE_NAMER_PROPERTY_NAME` | `"rosetta:typenamer"` | Custom type naming provider class property | `RosettaPlugin.java:27` |
| `ROSETTA_DIRECTORY` | `"rosetta-directory"` | String path option for locating metadata files | `RosettaPluginOptions.java:12` |

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:18-28](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPluginOptions.java:7-17]()

---

# Page: Variable & Parameter Naming

# Variable & Parameter Naming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java)

</details>



The variable and parameter naming subsystem integrates community-authored metadata from Rosetta into Vineflower's decompilation pipeline. By implementing Vineflower's `IVariableNameProvider` interface, the plugin assigns meaningful names to local variables, method parameters, and `this` pointers, falling back to type-based or generic names when explicit metadata is absent.

This is a parent page providing a high-level overview of the naming pipeline. For detailed technical information, refer to the child pages:
- [AbstractRosettaNameProvider & Type Namers](#4.2.1)
- [Rosetta & Generic Name Providers](#4.2.2)

---

## Naming Architecture Overview

The naming subsystem bridges code entity spaces in Vineflower with metadata spaces defined in Rosetta packages. When Vineflower processes methods, it queries naming providers dispatched by `RosettaNamingFactory`. If Rosetta parameter or local variable names exist, they are mapped to the intermediate representation (`VarVersionPair`). Otherwise, fallback mechanisms utilize type information and collision-avoidance rules.

```mermaid
graph TD
    A["VineflowerDecompiler"] --> B["RosettaNamingFactory"]
    B --> C["RosettaNameProvider"]
    B --> D["GenericNameProvider"]
    C --> E["Rosetta Metadata Scope"]
    D --> F["AbstractRosettaNameProvider"]
    F --> G["ITypeNameProvider"]
    G --> H["DefaultTypeNameProvider"]
    G --> I["ZomboidTypeNameProvider"]

    subgraph "Code Entity Space"
        A
        C
        D
        F
    end

    subgraph "Natural Language & Metadata Space"
        E
        G
        H
        I
    end
```
**Sources:** [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:17-114]()

---

## 4.2.1 AbstractRosettaNameProvider & Type Namers

`AbstractRosettaNameProvider` serves as the foundation for name providers, implementing shared logic for handling unknown variables, reserved keyword filtering, name collision resolution, and type-based naming lookups.

- **Unknown Variable Assignment**: Groups variables by their target type name to maintain consistent naming pools and appends numeric suffixes when multiple variables share a type [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:30-62]().
- **Reserved Names**: Prevents conflicts with Java primitives and domain-specific keywords like `zombie` by injecting fallback numbering [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:64-75]().
- **Identifier Validation**: Verifies generated strings against Java source conventions using `SourceVersion.isName()`, prepending underscores (`_`) if necessary [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:87-93]().
- **Type Namers**: Resolves pretty string representations for variable types via `ITypeNameProvider` instances bound to the decompiler context [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:100-113]().

For detailed implementation specifics, collision rules, and type namer classes, see [AbstractRosettaNameProvider & Type Namers](#4.2.1).

**Sources:** [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:1-114]()

---

## 4.2.2 Rosetta & Generic Name Providers

Concrete name providers implement method-level variable renaming strategies based on whether metadata is available for a given scope:

- **RosettaNameProvider**: Extracts parameter and local variable names from loaded Rosetta metadata structures. It manages index translation offsets, such as accounting for instance `this` pointers and wide types (`long`, `double`) in bytecode signatures.
- **GenericNameProvider**: Acts as a fallback name provider when no Rosetta metadata is present for a method, relying entirely on type-based derivation from `AbstractRosettaNameProvider`.
- **RosettaNamingFactory**: Inspects available metadata contexts and instantiates the appropriate name provider for each method during decompilation.

For detailed mappings, index translation logic, and factory dispatch mechanics, see [Rosetta & Generic Name Providers](#4.2.2).

**Sources:** [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:17-114]()

---

# Page: AbstractRosettaNameProvider & Type Namers

# AbstractRosettaNameProvider & Type Namers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java](src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/ITypeNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/ITypeNameProvider.java)

</details>



## Purpose and Scope
This page details the variable and type naming subsystem used during Vineflower decompilation. Specifically, it covers `AbstractRosettaNameProvider`, which provides shared logic for assigning clean variable names, handling scope collisions, and filtering reserved names. It also documents `ITypeNameProvider` along with its concrete implementations: `DefaultTypeNameProvider` and `ZomboidTypeNameProvider`.

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:1-114](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/ITypeNameProvider.java:1-15](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java:1-113](), [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:1-44]()`

---

## 1. Architecture & Subsystem Overview
The variable renaming subsystem bridges Vineflower's variable lifecycle management with semantic type-to-name inference. 

- `IVariableNameProvider`: The base Vineflower interface for providing variable names.
- `AbstractRosettaNameProvider`: An abstract base implementation providing common variable name generation, reserved name protection, and collision resolution.
- `ITypeNameProvider`: An interface defining rules to convert a `VarType` into a human-readable prefix or variable name.
- `DefaultTypeNameProvider`: Standard implementation stripping package qualifiers, outer class scopes, interface prefixes (`I`), and applying generic camel-casing.
- `ZomboidTypeNameProvider`: Project Zomboid-specific implementation containing domain overrides (e.g., mapping `zombie/iso/IsoGridSquare` to `square`) and trimming `iso` package prefixes.

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:18-22](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/ITypeNameProvider.java:8-15](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java:13-38](), [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:10-28]()`

---

## 2. Variable Renaming Pipeline (`AbstractRosettaNameProvider`)
`AbstractRosettaNameProvider` implements `IVariableNameProvider`. Its primary protected helper, `assignUnknownVariableNames`, processes un-aliased variables by inspecting their types and generating unique names within the current scope.

### Key Logic & Data Flow
1. **Type Mapping**: Iterates through the given `Map<VarVersionPair, VarType>` variables, querying the active `ITypeNameProvider` via `DecompilerContext.getProperty(RosettaPlugin.TYPE_NAMER_PROPERTY_NAME)` (falling back to `DefaultTypeNameProvider`) to obtain a base string name for each variable type.
2. **Grouping**: Groups variables by their string type name to handle multiple variables of the same type within a single scope.
3. **Collision Avoidance & Suffixing**: 
   - If a single variable exists for a type, its name is checked against `reservedNames`. If reserved, a `0` suffix is appended.
   - If multiple variables share a type name, an incremental integer index (`typeName + i`) is appended.
4. **Validation**: Calls `getValidName` to verify that the generated string satisfies Java source naming conventions (`SourceVersion.isName`) and does not conflict with `invalidNames`. If invalid, an underscore (`_`) prefix is prepended.

```mermaid
graph TD
    A["assignUnknownVariableNames"] --> B["getDefaultVariableName"]
    B --> C["ITypeNameProvider.nameVar"]
    C --> D["Group Variables by Type Name"]
    D --> E{"Count for Type == 1?"}
    E -- Yes --> F["Check reservedNames"]
    E -- No --> G["Append Index (typeName + i)"]
    F --> H["getValidName"]
    G --> H["getValidName"]
    H --> I["SourceVersion.isName & invalidNames Check"]
    I --> J["Return Map<VarVersionPair, String>"]
```
Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:30-113]()`

### Reserved Names
`AbstractRosettaNameProvider` maintains a static set of reserved identifiers that cannot be used directly as variable names without suffixing:
- Primitive types: `"byte"`, `"short"`, `"int"`, `"long"`, `"float"`, `"double"`, `"boolean"`, `"char"`
- Domain-specific reserved term: `"zombie"`

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:64-75]()`

---

## 3. Type Namers (`ITypeNameProvider` Implementations)

### `DefaultTypeNameProvider`
`DefaultTypeNameProvider` standardizes variable name generation from Vineflower `VarType` objects through a series of deterministic string cleaning steps:
- **Package Stripping (`trimPackages`)**: Removes all leading package segments using `lastIndexOf("/")`.
- **Outer Class Stripping (`trimOuterClasses`)**: Removes enclosing class prefixes for inner classes using `lastIndexOf('$')`.
- **Interface Prefix Removal (`trimInterfacePrefix`)**: Inspects the decompiler context to check if the target type is an interface (`CodeConstants.ACC_INTERFACE`). If the name starts with `I` followed by an uppercase letter and a lowercase letter (avoiding acronyms like `IOStream`), the leading `I` is stripped.
- **Array Pluralization**: Appends `"s"` if `type.arrayDim > 0`.
- **Case Conversion**: Converts the resulting string to camelCase, or fully lowercase if the entire string is uppercase.

```mermaid
graph TD
    A["VarType"] --> B["VineflowerUtils.getRawTypeName"]
    B --> C["DefaultTypeNameProvider.nameVar"]
    C --> D["TYPE_NAME_OVERRIDES check"]
    D -- Miss --> E["trimPackages"]
    E --> F["trimOuterClasses"]
    F --> G["trimInterfacePrefix"]
    G --> H{"arrayDim > 0?"}
    H -- Yes --> I["Append s"]
    H -- No --> J["convertToCamelCase"]
    I --> J["convertToCamelCase"]
    J --> K["Return String Name"]
```
Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java:13-112]()`

### `ZomboidTypeNameProvider`
`ZomboidTypeNameProvider` extends the naming strategy specifically for Project Zomboid's codebase conventions:
- **Type Overrides**: Maps fully-qualified Zomboid types to concise domain terms:
  - `zombie/iso/IsoGridSquare` $\to$ `square`
  - `zombie/iso/Vector2` / `Vector3` $\to$ `vector`
  - `zombie/characters/IsoGameCharacter` $\to$ `character`
  - `zombie/inventory/InventoryItem` $\to$ `item`
  - `zombie/inventory/ItemContainer` $\to$ `container`
  - `zombie/vehicles/BaseVehicle` $\to$ `vehicle`
  - `zombie/vehicles/VehiclePart` $\to$ `part`
  - `zombie/inventory/types/HandWeapon` $\to$ `weapon`
  - `se/krka/kahlua/vm/KahluaTable` $\to$ `table`
- **Prefix Processing**: If the resulting type name starts with `"iso"`, the prefix is removed, and the subsequent character is lowercased.

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:10-41]()`

---

## 4. Subsystem Integration Diagram
The following diagram illustrates how variable renaming requests flow from Vineflower through `AbstractRosettaNameProvider` to the active `ITypeNameProvider` implementation.

```mermaid
graph TD
    A["Vineflower Variable Processor"] -->|assignVariables| B["AbstractRosettaNameProvider"]
    B -->|assignUnknownVariableNames| C["getDefaultVariableName"]
    C -->|Reads Property| D["RosettaPlugin.TYPE_NAMER_PROPERTY_NAME"]
    D -->|Configured Instance| E{"Active Provider"}
    E -->|Zomboid Run| F["ZomboidTypeNameProvider"]
    E -->|Default Fallback| G["DefaultTypeNameProvider"]
    F -->|Raw Type & Overrides| H["Code Entity Space: zombie/iso/IsoGridSquare"]
    G -->|Raw Type & Trimming| I["Code Entity Space: java/lang/String"]
    H -->|Named Variable| J["Natural Language Space: square"]
    I -->|Named Variable| K["Natural Language Space: string"]
```
Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:18-113](), [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:10-28](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java:13-38]()`

---

# Page: Rosetta & Generic Name Providers

# Rosetta & Generic Name Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java)

</details>



## Purpose and Scope

This page covers the variable and parameter renaming architecture used within the Rosetta Vineflower integration. Specifically, it details `RosettaNameProvider`, which translates raw local variable and parameter indices using Rosetta metadata (handling the `this` pointer and wide types), the fallback `RosettaGenericNameProvider` for methods lacking Rosetta metadata, and `RosettaNamingFactory`, which inspects context and dispatches the appropriate name provider during decompilation.

---

## Rosetta Naming Architecture & Dispatch (`RosettaNamingFactory`)

`RosettaNamingFactory` implements Vineflower's `IVariableNamingFactory` interface to supply custom variable name providers for classes and methods being decompiled [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-15]().

When Vineflower requests a variable name provider for a specific method via `createFactory(StructMethod method)`, the factory performs the following resolution steps:
1. It looks up the enclosing class in the pre-built class map using the method's qualified name [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:18-18].
2. If no matching `RosettaClass` is found, it falls back to `RosettaGenericNameProvider` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:19-21].
3. If the class exists, it searches for a matching `RosettaExecutable` (method or constructor) using `VineflowerUtils.getMatchingExecutable` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:23-23].
4. If no matching executable is found in the Rosetta metadata, it falls back to `RosettaGenericNameProvider` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:25-27].
5. Otherwise, it instantiates and returns a `RosettaNameProvider` supplied with the matched executable, the current class from the decompiler context, and the method [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:29-34].

```mermaid
graph TD
    A["StructMethod method"] --> B["RosettaNamingFactory.createFactory"]
    B --> C{"class found in classes map?"}
    C -->|No| D["RosettaGenericNameProvider"]
    C -->|Yes| E{"VineflowerUtils.getMatchingExecutable"}
    E -->|Not Found| D
    E -->|Found| F["RosettaNameProvider"]

    subgraph "Code Entities"
    B
    C
    D
    E
    F
    end

    Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-34]()
```

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-41]()

---

## Rosetta Name Provider (`RosettaNameProvider`)

`RosettaNameProvider` extends `AbstractRosettaNameProvider` to rename method parameters and local variables using community-provided names stored in Rosetta metadata [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:14-14].

### Index Translation (`getTrueVariableIndex`)

A key challenge when mapping bytecode local variable indices to Rosetta parameter definitions is accounting for:
- The implicit `this` pointer in non-static methods [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:22-22].
- Wide types (`long` and `double`), which occupy two local variable slots in bytecode (`index` increments by 2) [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:21-21, 37-39].

`getTrueVariableIndex(int index)` adjusts raw bytecode variable indices to align with the parameter list defined in `RosettaExecutable` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:26-44]:
1. For instance methods where parameters are present, the raw index is decremented by `1` to bypass the `this` reference [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:26-30].
2. It iterates through the parameter list, decrementing the adjusted index for any preceding `long` or `double` parameters that consume extra slot widths [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:35-42].

```mermaid
graph TD
    A["Raw Bytecode Index (var)"] --> B{"Is Instance Method & Parameters > 0?"}
    B -->|Yes| C["Subtract 1 for 'this' pointer"]
    B -->|No| D["Keep Raw Index"]
    C --> E["Iterate Parameters & Adjust for wide types (long/double)"]
    D --> E
    E --> F["True Parameter Index"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    end

    Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:26-44]()
```

### Renaming Logic

- **`rename`**: If local variable table attributes exist in the bytecode (`StructMethod.getLocalVariableAttr()`), it uses them directly [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:48-51]. Otherwise, it maps unknown local variables (those outside parameter indices) and delegates assignment to `assignUnknownVariableNames` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:53-69].
- **`renameAbstractParameter` / `renameParameter`**: Translates parameter names by translating the raw parameter index via `getTrueVariableIndex`, retrieving the name from the `RosettaExecutable` parameter list, and sanitizing it through `VineflowerUtils.renameParameterIfNeeded` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:73-90].

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:1-97]()

---

## Generic Fallback Name Provider (`RosettaGenericNameProvider`)

When a class or specific method has no corresponding Rosetta metadata entry, `RosettaGenericNameProvider` serves as the fallback name provider [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:11-12].

- It checks if the underlying `StructMethod` contains local variable attributes (`getLocalVariableAttr()`), returning those names if present [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:14-18].
- If no debug attributes exist, it collects unknown variables and delegates to `assignUnknownVariableNames` to generate fallback variable names [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:20-30].

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:1-38]()

---

## Summary of Name Provider Collaborations

| Component | Class Path | Role |
| :--- | :--- | :--- |
| **RosettaNamingFactory** | `com.github.zomboiddecompiler.rosetta.vineflower.RosettaNamingFactory` | Factory implementing `IVariableNamingFactory` to inspect context and choose between Rosetta and generic providers. [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-15]() |
| **RosettaNameProvider** | `com.github.zomboiddecompiler.rosetta.vineflower.RosettaNameProvider` | Renames parameters and local variables using `RosettaExecutable` metadata, handling `this` pointers and wide types. [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:14-14]() |
| **RosettaGenericNameProvider**| `com.github.zomboiddecompiler.rosetta.vineflower.RosettaGenericNameProvider` | Fallback provider for methods lacking Rosetta definitions. [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:11-12]() |

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-41](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:14-97](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:11-38]()

---

# Page: Javadoc Injection & VineflowerUtils

# Javadoc Injection & VineflowerUtils

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java)

</details>



## Purpose and Scope

This page details the implementation of Javadoc injection and metadata bridging within the `ZomboidDecompiler` codebase. Specifically, it covers `RosettaJavadocProvider`, which implements Fabric's `IFabricJavadocProvider` interface to inject community-curated documentation into decompiled classes, fields, and methods [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:16-100](). It also covers `VineflowerUtils`, a utility class providing type name normalization, signature matching between Vineflower structural models and Rosetta metadata, class map construction, and parameter shadow prevention [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:18-162]().

---

## 1. RosettaJavadocProvider Architecture

`RosettaJavadocProvider` serves as the primary integration bridge between parsed Rosetta metadata models (`RosettaPackage`, `RosettaClass`, `RosettaField`, `RosettaExecutable`) and Vineflower's decompilation pipeline [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:16-104](). By implementing `IFabricJavadocProvider`, it responds to Vineflower queries during AST generation to attach class-level, field-level, and method-level documentation.

### Core Methods and Data Structures

*   `classes`: A `Map<String, RosettaClass>` indexing fully qualified internal class names (e.g., `org/joml/Vector3f`) to their corresponding `RosettaClass` model [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:17]().
*   `getClassDoc(StructClass clazz)`: Retrieves notes from `RosettaClass`, appends `@deprecated` if flagged, and builds a Javadoc string [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:20-38]().
*   `getFieldDoc(StructClass clazz, StructField field)`: Looks up the field within the matched `RosettaClass`, appending field notes and deprecation notices [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:41-65]().
*   `getMethodDoc(StructClass clazz, StructMethod method)`: Uses `VineflowerUtils.getMatchingExecutable()` to locate the corresponding `RosettaExecutable`, formatting parameter lists and return descriptions [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:68-100]().

```mermaid
graph TD
    A["StructClass"] -->|getClassDoc| B["RosettaJavadocProvider"]
    C["StructField"] -->|getFieldDoc| B
    D["StructMethod"] -->|getMethodDoc| B
    B -->|Calls| E["VineflowerUtils.getMatchingExecutable"]
    B -->|Uses| F["JavadocBuilder"]
    F -->|Produces Javadoc| G["Decompiled Source Output"]

    subclass["Code Entity Space"]
    style A fill:none
    style C fill:none
    style D fill:none
    style B fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:16-104]()

---

## 2. JavadocBuilder Internal Utility

To construct valid multi-line Javadoc comments without trailing newlines or empty blocks, `RosettaJavadocProvider` defines a private nested helper class, `JavadocBuilder` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:155-177]().

| Method | Return Type | Description |
| :--- | :--- | :--- |
| `append(String string)` | `void` | Appends non-blank strings separated by newlines [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:156-166]() |
| `build()` | `String` | Returns the accumulated builder contents as a `String` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:168-170]() |
| `isEmpty()` | `boolean` | Checks whether any text has been appended [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:172-174]() |

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:155-177]()

---

## 3. Signature Matching & Type Normalization in VineflowerUtils

Because bytecode representations use internal type descriptors (e.g., `Ljava/lang/String;` or primitive type codes) while Rosetta metadata specifies human-readable Java type names (e.g., `String`, `int[]`), `VineflowerUtils` provides robust type comparison logic [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:25-104]().

### Type Resolution Helpers

*   `getRawTypeName(VarType varType)`: Maps Vineflower `VarType` enum variants (`INT`, `BOOLEAN`, `VOID`, etc.) or object references to their raw string representations [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:25-39]().
*   `getTypeName(VarType varType)`: Cleans raw type names by stripping package prefixes and converting inner class dollar signs (`$`) to dot notation (`.`) [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:41-44]().
*   `isSameType(VarType vineflowerType, String rosettaType)`: Normalizes qualification levels between Vineflower's resolved type and Rosetta's string type before performing equality checks [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:73-82]().

```mermaid
graph TD
    A["VarType"] -->|getRawTypeName| B["Raw Type String"]
    B -->|getTypeName| C["Cleaned Type Name"]
    C -->|isSameType| D["Qualification Level Normalization"]
    D -->|Comparison| E["Rosetta Type Match"]

    subclass2["Code Entity Space"]
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:25-82]()

### Executable and Method Matching

`VineflowerUtils.signaturesMatch()` iterates over method parameters and return descriptors, validating them against a `RosettaExecutable` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:84-104](). `getMatchingExecutable()` handles method overloading by distinguishing between constructors (`<init>`) and regular methods while checking static modifiers [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:106-132]().

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:84-132]()

---

## 4. Parameter Resolution & Shadowing Protection

Parameter documentation generation requires mapping parameter indices to their respective names [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:106-126](). `RosettaJavadocProvider` extracts parameter names via local variable tables or `MethodParameters` attributes, accounting for non-static method `this` pointers [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:106-121]().

Additionally, `VineflowerUtils.renameParameterIfNeeded()` checks if a parameter name collides with an existing class field, prefixing it with an underscore (`_`) to prevent variable shadowing in the decompiled source [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:152-162]().

Sources: 
* [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaJavadocProvider.java:106-126]()
* [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/VineflowerUtils.java:152-162]()

---

# Page: Build & Release Infrastructure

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

# Page: Gradle Build & Dependencies

# Gradle Build & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ZomboidDecompiler.iml](ZomboidDecompiler.iml)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)

</details>



### Purpose and Scope
This section documents the build configuration, dependency management, wrapper infrastructure, and project exclusion rules for `ZomboidDecompiler`. It details how the project leverages Gradle to configure its Java module runtime, bundle core third-party libraries (such as Vineflower, ASM, and Picocli), and maintain clean separation between source code and generated output artifacts.

---

## 1. Application Configuration & Build Plugins

The project uses Gradle's `application` plugin to manage packaging, dependency resolution, and execution entry points [build.gradle:1-3](). The build file declares `mavenCentral()` as the primary artifact repository [build.gradle:5-7](). 

The `application` block explicitly configures the Java Module System entry point by defining the target module and main command class [build.gradle:18-21]():
- `mainModule`: `"com.github.zomboiddecompiler"` [build.gradle:19]()
- `mainClass`: `"com.github.zomboiddecompiler.commands.Decompile"` [build.gradle:20]()

```mermaid
graph TD
    A["Gradle Build System"] --> B["application Plugin"]
    B --> C["mainModule: com.github.zomboiddecompiler"]
    C --> D["mainClass: com.github.zomboiddecompiler.commands.Decompile"]
    D --> E["CLI Execution Pipeline"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Application initialization mapping from Gradle configuration to `Decompile` [build.gradle:18-21]().*

**Sources:** `build.gradle:1-21`

---

## 2. External Dependency Set

`ZomboidDecompiler` relies on a curated set of third-party libraries handling decompilation, bytecode manipulation, CLI parsing, and configuration loading [build.gradle:9-16]().

| Dependency | Version | Role in Codebase |
| :--- | :--- | :--- |
| `org.vineflower:vineflower` | `1.12.0` | Core Java decompiler engine [build.gradle:10]() |
| `org.json:json` | `20250107` | JSON structure parsing and serialization [build.gradle:11]() |
| `info.picocli:picocli` | `4.7.6` | CLI argument parsing and command routing [build.gradle:12]() |
| `org.jetbrains:annotations` | `26.0.2` | Nullability and contract annotations [build.gradle:13]() |
| `org.ow2.asm:asm` | `9.8` | Bytecode analysis and line number remapping [build.gradle:14]() |
| `org.snakeyaml:snakeyaml-engine` | `2.10` | YAML parsing for Rosetta metadata definitions [build.gradle:15]() |

```mermaid
graph TD
    subgraph "External Dependencies"
    VF["org.vineflower:vineflower:1.12.0"]
    ASM["org.ow2.asm:asm:9.8"]
    PICO["info.picocli:picocli:4.7.6"]
    YAML["org.snakeyaml:snakeyaml-engine:2.10"]
    JSON["org.json:json:20250107"]
    ANNO["org.jetbrains:annotations:26.0.2"]
    end

    subgraph "Codebase Subsystems"
    COM["com.github.zomboiddecompiler.commands.Decompile"]
    VINF["com.github.zomboiddecompiler.rosetta.vineflower"]
    REM["com.github.zomboiddecompiler.remapper"]
    ROS["com.github.zomboiddecompiler.rosetta"]
    end

    PICO --> COM
    VF --> VINF
    YAML --> ROS
    ASM --> REM
    JSON --> ROS
    ANNO --> VINF

    style VF fill:none,stroke:#000,stroke-width:2px
    style ASM fill:none,stroke:#000,stroke-width:2px
    style PICO fill:none,stroke:#000,stroke-width:2px
    style YAML fill:none,stroke:#000,stroke-width:2px
    style JSON fill:none,stroke:#000,stroke-width:2px
    style ANNO fill:none,stroke:#000,stroke-width:2px
    style COM fill:none,stroke:#000,stroke-width:2px
    style VINF fill:none,stroke:#000,stroke-width:2px
    style REM fill:none,stroke:#000,stroke-width:2px
    style ROS fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Mapping external libraries to internal packages and modules [build.gradle:9-16]().*

**Sources:** `build.gradle:9-16`

---

## 3. Gradle Wrapper Infrastructure

To ensure reproducible builds across environments, the project utilizes the Gradle Wrapper pinned to version `9.8.0` [gradle/wrapper/gradle-wrapper.properties:3]().

- **Distribution Properties:** Configured to download the binary distribution from the official Gradle services repository [gradle/wrapper/gradle-wrapper.properties:3] with a network timeout of `10000` ms [gradle/wrapper/gradle-wrapper.properties:4] and validation enabled [gradle/wrapper/gradle-wrapper.properties:7].
- **Execution Scripts:** POSIX-compliant shell script (`gradlew`) [gradlew:1-249] and Windows batch script (`gradlew.bat`) [gradlew.bat:1-113] automatically provision the wrapper jar (`gradle/wrapper/gradle-wrapper.jar`) [gradle/wrapper/gradle-wrapper.jar:1-14] upon invocation.

**Sources:** `gradle/wrapper/gradle-wrapper.properties:1-10`, `gradlew:1-190`, `gradlew.bat:1-113`

---

## 4. IDE Integration & Version Control Exclusions

### IntelliJ IDEA Module Configuration (`ZomboidDecompiler.iml`)
The module configuration file excludes generated build targets and runtime scratch directories from indexing [ZomboidDecompiler.iml:3-7] :
- `/logs` [ZomboidDecompiler.iml:5]()
- `/output` [ZomboidDecompiler.iml:6]()

### Git Exclusions (`.gitignore`)
The version control ignore rules prevent transient build caches, logs, output files, and local Rosetta development sets from being committed [.gitignore:31-36] :
- `/logs/` [.gitignore:31]()
- `/output/` [.gitignore:32]()
- `/build/` [.gitignore:33]()
- `/.gradle/` [.gitignore:34]()
- `/src/main/resources/rosetta/` [.gitignore:35]()

**Sources:** `ZomboidDecompiler.iml:1-33`, `.gitignore:1-36`

---

# Page: Java Module System & Manifest

# Java Module System & Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/META-INF/MANIFEST.MF](src/main/java/META-INF/MANIFEST.MF)
- [src/main/java/module-info.java](src/main/java/module-info.java)

</details>



## Purpose and Scope
This page details the configuration of the Java Platform Module System (`module-info.java`) and the application packaging manifest (`META-INF/MANIFEST.MF`) for `ZomboidDecompiler`. It covers module dependencies, exported/opened packages, service provider configurations for the Vineflower plugin system, and the executable main class entry point.

---

## 1. Module Definition & Dependencies
`ZomboidDecompiler` is structured as a modular Java application (`com.github.zomboiddecompiler`). The module descriptor declares external dependencies required for CLI parsing, bytecode manipulation, YAML/JSON metadata processing, and the Vineflower decompiler integration.

```mermaid
graph TD
    subgraph "com.github.zomboiddecompiler [src/main/java/module-info.java:3-12]()"
        mod["Module Descriptor"]
        mod --> req1["requires org.jetbrains.annotations"]
        mod --> req2["requires org.json"]
        mod --> req3["requires org.jetbrains.java.decompiler"]
        mod --> req4["requires info.picocli"]
        mod --> req5["requires java.compiler"]
        mod --> req6["requires org.objectweb.asm"]
        mod --> req7["requires jdk.jdi"]
        mod --> req8["requires org.snakeyaml.engine.v2"]
    end
```

### Module Directives Analysis
* `requires org.jetbrains.annotations`: Provides nullability annotations (`@NotNull`, `@Nullable`) used throughout the codebase.
* `requires org.json`: Powers JSON parsing and serialization workflows for Rosetta metadata parsing [src/main/java/module-info.java:5]().
* `requires org.jetbrains.java.decompiler`: Integrates the Vineflower decompiler engine and its plugin architecture [src/main/java/module-info.java:6]().
* `requires info.picocli`: Enables command-line interface parsing and option binding [src/main/java/module-info.java:7]().
* `requires java.compiler`: Standard Java compiler API integration.
* `requires org.objectweb.asm`: Used for bytecode transformation, line number remapping, and class analysis [src/main/java/module-info.java:9]().
* `requires jdk.jdi`: Java Debug Interface requirements for bytecode operations and line mapping [src/main/java/module-info.java:10]().
* `requires org.snakeyaml.engine.v2`: Parses Rosetta metadata stored in YAML format [src/main/java/module-info.java:11]().

Sources: [src/main/java/module-info.java:1-12]()

---

## 2. Service Providers & Package Opening
To integrate custom behaviors into Vineflower and allow reflection-based command-line parameter binding via Picocli, the module configuration exposes specific services and opens internal packages.

```mermaid
graph LR
    subgraph "Service & Reflection Configuration [src/main/java/module-info.java:13-17]()"
        Plugin["org.jetbrains.java.decompiler.api.plugin.Plugin"] -->|"provides ... with"| RosettaPlugin["com.github.zomboiddecompiler.rosetta.vineflower.RosettaPlugin"]
        Picocli["info.picocli"] -->|"opens"| Commands["com.github.zomboiddecompiler.commands"]
    end
```

### Services and Opens Summary
* **Service Provision**: The application registers `com.github.zomboiddecompiler.rosetta.vineflower.RosettaPlugin` as an implementation of Vineflower's `org.jetbrains.java.decompiler.api.plugin.Plugin` service interface [src/main/java/module-info.java:13-14](). This allows Vineflower to auto-discover and load the Rosetta metadata plugin at runtime.
* **Package Opening**: The `com.github.zomboiddecompiler.commands` package is opened to `info.picocli` using the `opens` directive [src/main/java/module-info.java:16-17](). This grants Picocli reflective access to CLI command classes (such as `Decompile`) for parsing command-line arguments and injecting values into fields.

Sources: [src/main/java/module-info.java:13-17]()

---

## 3. Application Manifest (`META-INF/MANIFEST.MF`)
The project packaging manifest defines archive versioning parameters and sets the primary entry point for execution when running the compiled fat/distribution jar from the command line.

```mermaid
graph TD
    subgraph "Manifest Configuration [src/main/java/META-INF/MANIFEST.MF:1-3]()"
        MF["META-INF/MANIFEST.MF"] --> Ver["Manifest-Version: 1.0"]
        MF --> Main["Main-Class: com.github.zomboiddecompiler.commands.Decompile"]
    end
```

### Manifest Entries
* `Manifest-Version: 1.0`: Declares conformance to version 1.0 of the JAR manifest specification [src/main/java/META-INF/MANIFEST.MF:1]().
* `Main-Class: com.github.zomboiddecompiler.commands.Decompile`: Specifies the primary executable class containing the `main` method and Picocli command execution logic [src/main/java/META-INF/MANIFEST.MF:2]().

Sources: [src/main/java/META-INF/MANIFEST.MF:1-3]()

---

# Page: CI Release Workflow

# CI Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_release.yml](.github/workflows/build_release.yml)
- [README.md](README.md)

</details>



The CI Release Workflow automates the compilation, resource staging, packaging, and publishing of distribution artifacts for ZomboidDecompiler whenever a new GitHub release is published. Implemented via GitHub Actions in `.github/workflows/build_release.yml`, the workflow fetches community-written metadata from the `pz-rosetta-source` repository, injects it into the resource path, packages the application via Gradle's distribution plugin, and uploads the resulting zip archive to the corresponding GitHub Release.

Sources: [.github/workflows/build_release.yml:1-43]()

---

## Workflow Trigger & Job Permissions

The automation activates strictly upon the publication of a GitHub release (`release: [published]`) [.github/workflows/build_release.yml:3-5]. It executes within a single job named `build` running on a clean `ubuntu-latest` runner instance [.github/workflows/build_release.yml:7-9]. 

To interact with GitHub Releases and upload the final asset, the job requests write permissions for repository contents (`contents: write`) [.github/workflows/build_release.yml:10-11].

```mermaid
graph TD
    Trigger["GitHub Release Published"] -->|event:release.published| Job["build job"]
    Job -->|runs-on| Runner["ubuntu-latest"]
    Job -->|permissions| Perms["contents: write"]

    Sources: [.github/workflows/build_release.yml:1-11]()
```

Sources: [.github/workflows/build_release.yml:1-11]()

---

## Environment Configuration & Tooling

Before performing checkouts or building, the workflow configures the build environment by installing the required Java Development Kit (JDK) and Gradle wrapper tooling.

1. **JDK Installation**: Uses `actions/setup-java@v4.7.0` to provision Eclipse Temurin JDK version `17` [.github/workflows/build_release.yml:13-17].
2. **Gradle Setup**: Uses `gradle/actions/setup-gradle@v4.3.1` to cache and configure the Gradle build environment [.github/workflows/build_release.yml:18-19].

```mermaid
graph TD
    SetupStart["Start Build Environment"] --> InstallJDK["actions/setup-java@v4.7.0 (temurin JDK 17)"]
    InstallJDK --> InstallGradle["gradle/actions/setup-gradle@v4.3.1"]
    InstallGradle --> Ready["Environment Ready"]

    Sources: [.github/workflows/build_release.yml:13-19]()
```

Sources: [.github/workflows/build_release.yml:13-19]()

---

## Rosetta Source Staging

To bundle the latest community-written metadata (Rosetta) into the application defaults, the workflow performs a secondary repository checkout and stages the raw Java resource files into the project directory structure.

1. **Checkout Core Repository**: Checks out the primary `ZomboidDecompiler` codebase via `actions/checkout@v5` [.github/workflows/build_release.yml:21-23].
2. **Checkout Rosetta Source**: Checks out the companion `PZ-Umbrella/pz-rosetta-source` repository into the local subdirectory `pz-rosetta-source` using `actions/checkout@v5` [.github/workflows/build_release.yml:24-29].
3. **Move Rosetta Files**: Creates the target resource directory `src/main/resources` and relocates `pz-rosetta-source/rosetta/java` to `src/main/resources/rosetta` [.github/workflows/build_release.yml:30-34].

```mermaid
graph TD
    CheckoutCore["actions/checkout@v5 (ZomboidDecompiler)"] --> CheckoutRosetta["actions/checkout@v5 (PZ-Umbrella/pz-rosetta-source)"]
    CheckoutRosetta --> CreateDir["mkdir --parents src/main/resources"]
    CreateDir --> MoveFiles["mv pz-rosetta-source/rosetta/java src/main/resources/rosetta"]
    MoveFiles --> Staged["Rosetta Resources Staged"]

    Sources: [.github/workflows/build_release.yml:21-34]()
```

Sources: [.github/workflows/build_release.yml:21-34]()

---

## Distribution Packaging & Release Upload

With the environment prepared and Rosetta resources embedded under `src/main/resources/rosetta`, the workflow proceeds to build the standalone distribution package and attach it to the release event.

1. **Gradle Build**: Executes `./gradlew distZip` to compile classes, package resources, and generate the distribution zip archive [ .github/workflows/build_release.yml:35-37].
2. **Artifact Upload**: Utilizes the GitHub CLI (`gh release upload`) to upload `build/distributions/ZomboidDecompiler.zip` to the specific release tag `${{github.event.release.tag_name}}`, authenticating via `${{ github.TOKEN }}` [.github/workflows/build_release.yml:39-44].

```mermaid
graph TD
    BuildStep["./gradlew distZip"] -->|generates| ZipFile["build/distributions/ZomboidDecompiler.zip"]
    ZipFile --> UploadStep["gh release upload tag_name"]
    UploadStep -->|uses| Token["GITHUB_TOKEN"]

    Sources: [.github/workflows/build_release.yml:35-43]()
```

Sources: [.github/workflows/build_release.yml:35-43]()

---

# Page: Glossary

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