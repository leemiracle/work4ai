<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/OldRod · page 2 Command-Line Frontend · fetched 2026-11-16 -->

# Command-Line Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Pipeline/DevirtualisationOptions.cs](src/OldRod.Pipeline/DevirtualisationOptions.cs)
- [src/OldRod/CommandLine/CommandLineSwitches.cs](src/OldRod/CommandLine/CommandLineSwitches.cs)
- [src/OldRod/Program.cs](src/OldRod/Program.cs)

</details>



## Purpose and Scope
This page provides a high-level overview of the OldRod executable frontend (`OldRod.exe`), which serves as the primary terminal user interface (TUI) and orchestrator for the devirtualisation toolchain. The frontend is responsible for parsing command-line arguments, displaying the ASCII banner and application information, constructing the `DevirtualisationOptions` configuration object, setting up logging, and invoking the core pipeline.

For detailed information on specific configuration options and switches, see [Options and Switches](#2.1). For details on the logging abstractions and outputs, see [Logging Infrastructure](#2.2).

Sources: `[src/OldRod/Program.cs:34-161]()`, `[src/OldRod/CommandLine/CommandLineSwitches.cs:21-23]()`, `[src/OldRod.Pipeline/DevirtualisationOptions.cs:25-36]()`

---

## Architecture Overview

The command-line frontend acts as the bridge between raw user inputs (arguments, configuration files) and the core pipeline library (`OldRod.Pipeline`). Upon execution of `Program.Main`, the application prints its ASCII signature banner, parses command-line switches, populates a `DevirtualisationOptions` instance, and delegates execution to the `Devirtualiser`.

```mermaid
graph TD
    subgraph "OldRod Executable"
        A["Program.Main"] --> B["Program.PrintAbout"]
        B --> C["CommandLineSwitches"]
        C --> D["DevirtualisationOptions"]
    end
    subgraph "OldRod.Pipeline"
        D --> E["Devirtualiser"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2.1: High-level command-line frontend execution flow.*

Sources: `[src/OldRod/Program.cs:156-161]()`, `[src/OldRod/CommandLine/CommandLineSwitches.cs:21-25]()`, `[src/OldRod.Pipeline/DevirtualisationOptions.cs:25-36]()`

---

## Option Parsing and Configuration

Command-line options are declared statically within `CommandLineSwitches` as collections of switch identifiers and descriptions. The frontend interprets these switches to populate the properties of `DevirtualisationOptions`, which configures file paths, runtime discovery flags, metadata tokens, export/method filtering, and dump behaviors.

For details on all available switches, option fields, and JSON configuration support, see [Options and Switches](#2.1).

Sources: `[src/OldRod/CommandLine/CommandLineSwitches.cs:21-152]()`, `[src/OldRod.Pipeline/DevirtualisationOptions.cs:25-190]()`

---

## User Interface and Logging

The frontend features a TUI startup routine (`PrintAbout`) that conditionally renders an aligned Magikarp ASCII graphic using `ConsoleAsciiImage` when console buffer dimensions allow, falling back to a plain text summary otherwise. It gathers version metadata across assemblies (`OldRod`, `ILogger`, `Devirtualiser`, `AssemblyDefinition`, and `Rivers`) and prints diagnostic information.

```mermaid
graph TD
    subgraph "Frontend Presentation Layer"
        P["Program"] --> W["Program.WriteAlignedAbout"]
        P --> F["Program.WriteFallbackAbout"]
        W --> M["ConsoleAsciiImage"]
        W --> V["FileVersionInfo"]
        F --> V
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2.2: User interface assembly version gathering and banner rendering.*

For details on the underlying logging framework (`ILogger`, `ConsoleLogger`, `FilteredLogger`, `LoggerCollection`, and file loggers), see [Logging Infrastructure](#2.2).

Sources: `[src/OldRod/Program.cs:38-127]()`, `[src/OldRod.Pipeline/DevirtualisationOptions.cs:73-77]()`

---

