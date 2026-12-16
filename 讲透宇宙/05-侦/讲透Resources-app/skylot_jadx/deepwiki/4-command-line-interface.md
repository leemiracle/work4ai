<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 4 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-cli/src/main/java/jadx/cli/JadxCLI.java)
- [jadx-cli/src/main/java/jadx/cli/LogHelper.java](jadx-cli/src/main/java/jadx/cli/LogHelper.java)
- [jadx-cli/src/test/java/jadx/cli/TestInput.java](jadx-cli/src/test/java/jadx/cli/TestInput.java)
- [jadx-cli/src/test/resources/samples/HelloWorld.smali](jadx-cli/src/test/resources/samples/HelloWorld.smali)
- [jadx-cli/src/test/resources/samples/defpkg.smali](jadx-cli/src/test/resources/samples/defpkg.smali)
- [jadx-cli/src/test/resources/samples/hello.dex](jadx-cli/src/test/resources/samples/hello.dex)
- [jadx-cli/src/test/resources/samples/resources-only.apk](jadx-cli/src/test/resources/samples/resources-only.apk)
- [jadx-core/src/main/java/jadx/core/plugins/files/SingleDirFilesGetter.java](jadx-core/src/main/java/jadx/core/plugins/files/SingleDirFilesGetter.java)
- [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java](jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java](jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java)
- [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java](jadx-gui/src/main/java/jadx/gui/JadxWrapper.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java)

</details>



## Purpose and Scope

This page introduces the JADX command-line interface (`jadx`), its command structure, argument processing, and how it provides scriptable access to decompilation functionality. The CLI serves as a terminal-based entry point to the core decompiler, accepting input files and configuration options to control decompilation behavior. 

For detailed information on specific subsystems, refer to the child pages:
- **[Argument Processing and Configuration](#4.1)** — Document `JadxCLIArgs`, `JCommanderWrapper` for argument parsing, the configuration override system (defaults → config file → CLI args), and conversion to `JadxArgs`.
- **[Commands and Plugins Management](#4.2)** — Explain the extensible command system (`JadxCLICommands`, `ICommand`), the `plugins` subcommand, and helper tools like `ConvertArscFile` and `ConvertToClsSet`.
- **[Configuration Files and Common Directories](#4.3)** — Document `jadx-commons/jadx-app-commons` (`JadxCommonFiles`, `JadxSystemInfo`, `JadxTempFiles`, `JadxCommonEnv`) for platform-appropriate config/cache directories and environment variable overrides.

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:26-36]()

## Overview

The JADX CLI provides terminal-based access to the decompiler. It processes command-line arguments, loads configuration files, and invokes the core `JadxDecompiler` API to perform decompilation. The CLI is implemented in the `jadx-cli` module and is distributed as shell scripts that wrap the Java application.

The CLI supports:
- **Input file processing** — APK, DEX, JAR, CLASS, SMALI, and ZIP files [jadx-cli/src/test/java/jadx/cli/TestInput.java:13-58]().
- **Output control** — Separate directories for sources and resources, single-class extraction.
- **Decompilation modes** — `AUTO`, `RESTRUCTURE`, `SIMPLE`, `FALLBACK` [jadx-cli/src/test/java/jadx/cli/TestInput.java:53-66]().
- **Deobfuscation** — Name length constraints, mapping file support (ProGuard, Tiny, Enigma formats).
- **Code generation options** — Imports, debug info, inline settings, Unicode escaping.
- **Resource processing** — XML decoding, pretty printing, Gradle export.
- **Plugin configuration** — Dynamic plugin options via `-P` flags.
- **Extensible commands** — Subcommand system for plugin management and other utilities.
- **Analysis Exports** — Ability to generate and save call graphs in JSON or DOT formats via `JadxCallGraph` [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:146-170]().

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:26-170](), [jadx-cli/src/test/java/jadx/cli/TestInput.java:13-84]()

## CLI Entry Points

The JADX CLI is invoked through platform-specific shell scripts that wrap the Java application. The main entry point is the `main()` method in the `JadxCLI` class [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:29-36]().

### Unix/Linux/macOS and Windows Scripts
The `jadx` and `jadx.bat` scripts in the `bin/` directory locate the Java runtime and execute the `jadx-cli` JAR, forwarding all command-line arguments.

### Direct JAR Execution
The CLI can also be invoked directly via Java:
```bash
java -jar jadx-cli-<version>.jar [options] <input-files>
```

The execution flow in `JadxCLI.execute()`:
1. Parses command-line arguments using `JadxCLIArgs` and `JCommanderWrapper` [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:42-49]().
2. Converts CLI arguments to core `JadxArgs` via `buildArgs()` [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:50-53]().
3. Creates a `JadxDecompiler` instance and invokes `load()` then `save()` (or `SingleClassMode.process()` if applicable) [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:75-84]().

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:28-94]()

## Command Structure

The CLI follows a hierarchical command structure:

```
jadx [options] <input-files>
jadx <command> [command-options]
```

### Main Command (Default)
When no subcommand is specified, the CLI performs decompilation on the provided input files [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:75-94]().

### Subcommands
The CLI supports extensible subcommands managed by `JadxCLICommands`:
- **`plugins`** — Manage JADX plugins (install, update, remove).

For details on command extensions and registration, see [Commands and Plugins Management](#4.2).

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:28-94]()

## High-Level Architecture

Title: "CLI Component Architecture and Data Flow"
```mermaid
graph TB
    subgraph "CLI Entry Point"
        Scripts["ShellScripts"]
        MainClass["JadxCLI.main"]
    end
    
    subgraph "Argument Processing Layer"
        JCLIArgs["JadxCLIArgs"]
        JCWrapper["JCommanderWrapper"]
        ProcessArgs["JadxCLI.execute"]
    end
    
    subgraph "Configuration System"
        ConfigAdapter["JadxConfigAdapter"]
        ConfigFile["JSONConfiguration"]
    end
    
    subgraph "Core Integration"
        ToJadxArgs["JadxCLI.buildArgs"]
        JArgs["JadxArgs"]
        JDecompiler["JadxDecompiler"]
    end
    
    Scripts --> MainClass
    MainClass --> ProcessArgs
    ProcessArgs --> JCWrapper
    JCWrapper --> JCLIArgs
    
    ProcessArgs --> ConfigAdapter
    ConfigAdapter --> ConfigFile
    
    JCLIArgs --> ToJadxArgs
    ToJadxArgs --> JArgs
    JArgs --> JDecompiler
```
Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:38-73]()

## Processing Flow

Title: "From Command Line to Decompilation Execution"
```mermaid
flowchart TD
    Start["UserCommand"]
    
    subgraph "Argument Parsing"
        Parse["JadxCLI.execute"]
    end
    
    subgraph "Validation"
        ApplyLog["LogHelper.initLogLevel"]
    end
    
    subgraph "Transformation"
        Convert["JadxCLI.buildArgs"]
        CreateDecompiler["JadxDecompiler"]
    end
    
    subgraph "Execution"
        Load["JadxDecompiler.load"]
        Decompile["JadxCLI.runSave"]
    end
    
    Start --> Parse
    Parse --> ApplyLog
    ApplyLog --> Convert
    Convert --> CreateDecompiler
    CreateDecompiler --> Load
    Load --> Decompile
```
Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:38-94](), [jadx-cli/src/main/java/jadx/cli/LogHelper.java:37-39]()

## Major Option Categories

The CLI provides numerous command-line options defined as fields in `JadxCLIArgs`.

| Category | Purpose | Key Options |
|----------|---------|-------------|
| **Input/Output** | Specify input files and output locations | `-d`, `--output-dir-src`, `--single-class` |
| **Decompilation Mode** | Control code generation strategy | `-m`, `--decompilation-mode`, `--show-bad-code` [jadx-cli/src/test/java/jadx/cli/TestInput.java:61-66]() |
| **Code Generation** | Control output code style | `--no-imports`, `--no-inline-methods`, `--escape-unicode` |
| **Deobfuscation** | Configure name deobfuscation | `--deobf`, `--mappings-path`, `--rename-flags` [jadx-cli/src/test/java/jadx/cli/TestInput.java:78-83]() |
| **Resource Processing** | Control resource decoding | `-r`, `--no-res`, `--export-gradle` |
| **Performance** | Threading and optimization | `-j`, `--threads-count` |
| **Output Control** | Logging and format | `--log-level`, `-v`, `-q`, `--output-format` [jadx-cli/src/main/java/jadx/cli/LogHelper.java:15-32]() |
| **Plugins** | Plugin configuration | `-P<name>=<value>` |

For deep technical details on argument parsing and configuration precedence, see [Argument Processing and Configuration](#4.1).

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](), [jadx-cli/src/main/java/jadx/cli/LogHelper.java:15-32](), [jadx-cli/src/test/java/jadx/cli/TestInput.java:61-83]()

## Core Components

- **`JadxCLIArgs`** — Primary argument model using JCommander annotations, converting CLI flags to core `JadxArgs`.
- **`LogHelper`** — Manages CLI logging levels (`QUIET`, `PROGRESS`, `ERROR`, `WARN`, `INFO`, `DEBUG`) [jadx-cli/src/main/java/jadx/cli/LogHelper.java:15-32]() and fine-tunes logger outputs.

Sources: [jadx-cli/src/main/java/jadx/cli/LogHelper.java:12-32]()

## Plugin Options

Plugin-specific configuration is passed via the `-P` dynamic parameter flag:

```bash
-P<pluginId>.<option>=<value>
```

The `JadxCLIArgs` class collects these into a map, which is applied to the `JadxArgs` used to initialize the `JadxDecompiler`.

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java]()

## Related Subsystems

- **[Argument Processing and Configuration](#4.1)** — Detailed documentation on `JadxCLIArgs`, `JCommanderWrapper`, configuration merging, and validation.
- **[Commands and Plugins Management](#4.2)** — Extensible command architecture (`JadxCLICommands`, `ICommand`), plugins subcommand, and utility tools.
- **[Configuration Files and Common Directories](#4.3)** — File storage utilities and environment variable overrides.

---

