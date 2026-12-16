# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/dex-oracle/resources.rb](lib/dex-oracle/resources.rb)
- [lib/dex-oracle/version.rb](lib/dex-oracle/version.rb)
- [lib/oracle.rb](lib/oracle.rb)

</details>



`dex-oracle` is a pattern-based Dalvik deobfuscator that bridges static Smali pattern matching with live-device method execution [README.md:1-3, README.md:91-94]. By executing specific obfuscated or encrypted methods on a live Android device or emulator via `app_process`, `dex-oracle` can resolve encrypted strings, bypass custom reflection wrappers, and transform complex or obfuscated bytecode into clean, readable instructions [README.md:91-94].

This document serves as the parent overview page for the `dex-oracle` architecture and core subsystems. For detailed instructions on installation, CLI flags, or internal pipeline stages, consult the child pages linked below.

- [Getting Started & CLI Usage](#1.1) — Installation procedures, prerequisites (`adb`, Smali/Baksmali, emulator/device setup), and command-line options.
- [Deobfuscation Pipeline](#1.2) — End-to-end execution flow from input file ingestion to bytecode recompilation.

---

## Architecture & Core Concepts

At a high level, `dex-oracle` orchestrates several distinct layers:
1. **Parsing Layer**: Ingests APK, DEX, or Smali directory inputs, disassembles them via `baksmali`, and builds an internal representation of files, methods, and fields (`Oracle`, `SmaliFile`) [README.md:91, lib/oracle.rb:5-78].
2. **Plugin System**: Iteratively sweeps through registered plugins (`Plugin`), matching specific bytecode patterns against methods [lib/oracle.rb:27-39].
3. **Device Execution Subsystem**: Uses a companion Java driver (`Driver`) pushed to an Android device via `adb` to execute static methods reflectively, returning concrete values (like decrypted strings) back to the plugins [README.md:93-94].

```mermaid
graph TD
    Input["APK / DEX / Smali Input"] --> OracleEngine["Oracle (lib/oracle.rb)"]
    OracleEngine --> SmaliParser["SmaliFile (lib/dex-oracle/smali_file.rb)"]
    OracleEngine --> PluginManager["Plugin (lib/dex-oracle/plugin.rb)"]
    PluginManager --> DriverJava["Driver (driver/src/main/java/org/cf/oracle/Driver.java)"]
    DriverJava --> Device["Android Device / Emulator via ADB"]
```

Sources: [README.md:1-132](), [lib/oracle.rb:5-78]()

---

## 1.1 Getting Started & CLI Usage

Getting started with `dex-oracle` requires setting up external toolchain dependencies including `baksmali`, `smali`, an Android SDK environment with `adb`, and the Ruby gem itself [README.md:21-65]. Once installed, the `dex-oracle` binary accepts several command-line flags for targeting specific classes, setting execution timeouts, or disabling particular optimization plugins [README.md:68-81].

For detailed installation steps, prerequisite setup guidelines, environment validation, and comprehensive CLI option tables, see [Getting Started & CLI Usage](#1.1).

Sources: [README.md:19-88]()

---

## 1.2 Deobfuscation Pipeline

The deobfuscation lifecycle follows a disciplined pipeline from raw file ingestion to final optimized output generation [README.md:91-94]. `dex-oracle` automatically detects input formats, disassembles archives when necessary, initializes the `Oracle` instance, and repeatedly invokes plugin sweeps until no further optimizations can be made [lib/oracle.rb:8-39].

```mermaid
graph LR
    A["Input Detection (APK/DEX/Smali)"] --> B["Baksmali Disassembly"]
    B --> C["Oracle.parse_smali"]
    C --> D["Oracle.divine Plugin Sweeps"]
    D --> E["Driver Execution (ADB)"]
    E --> F["Bytecode Replacement"]
    F --> G["Smali Recompilation"]
```

For a comprehensive breakdown of each pipeline stage, temporary directory management, and bytecode recompilation steps, see [Deobfuscation Pipeline](#1.2).

Sources: [README.md:89-94](), [lib/oracle.rb:16-39]()

---

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gemfile](Gemfile)
- [bin/dex-oracle](bin/dex-oracle)
- [dex-oracle.gemspec](dex-oracle.gemspec)
- [spec/spec_helper.rb](spec/spec_helper.rb)

</details>



This page covers installation procedures, environment prerequisites, and command-line usage for `dex-oracle`, a pattern-based Dalvik deobfuscator. It details how the command-line interface (`bin/dex-oracle`) initializes environment checks, parses options, and bootstraps the core deobfuscation pipeline.

---

## Prerequisites & Environment Setup

Before running `dex-oracle`, ensure your environment meets the necessary tool and runtime dependencies:

1. **Ruby**: Version 2.2 or higher.
2. **Android Debug Bridge (`adb`)**: Must be installed and accessible in your system `PATH`. `dex-oracle` validates the presence of `adb` during startup [bin/dex-oracle:77-80]().
3. **Android Device or Emulator**: A running emulator or a physical device with USB debugging enabled. `dex-oracle` verifies active connections via `adb devices` [bin/dex-oracle:82-85]().
4. **Smali/Baksmali**: Required for disassembling and recompiling DEX/APK files (handled internally via `SmaliInput`).

### Startup Prerequisite Checks

The CLI script performs automated checks prior to processing any inputs:

```mermaid
graph TD
    Start["bin/dex-oracle Execution"] --> CheckADB["Utility.which('adb') [bin/dex-oracle:77]"]
    CheckADB -- "Missing" --> ErrorADB["Log Error & Exit [-1] [bin/dex-oracle:78]"]
    CheckADB -- "Found" --> CheckDev["`adb devices` Check [bin/dex-oracle:82]"]
    CheckDev -- "No Devices" --> ErrorDev["Log Error & Exit [-1] [bin/dex-oracle:83]"]
    CheckDev -- "Device Connected" --> InitInput["SmaliInput.new(input) [bin/dex-oracle:90]"]
    
    sub2["Sources: bin/dex-oracle"]
    style sub2 display:none
```
Sources: [bin/dex-oracle:70-86]()

---

## Installation

`dex-oracle` can be installed via Bundler using its `Gemfile` and `gemspec`, or by installing the gem directly.

### Gemfile Setup

For development or local integration, include `dex-oracle` via a `Gemfile`:

```ruby
source 'https://rubygems.org'
gemspec name: 'dex-oracle'

group :development, :test do
  gem 'rubocop', require: false
  gem 'codeclimate-test-reporter', require: nil
  gem 'fakefs', require: 'fakefs/safe'
  gem 'rspec'
end
```
Sources: [Gemfile:1-9]()

### Gemspec & Dependencies

The gemspec defines runtime and development requirements, including `rubyzip` for archive manipulation and testing frameworks like `rspec` [dex-oracle.gemspec:18-23]().

```ruby
dependencies = [
  [:runtime, 'rubyzip', '~> 1.1', '>= 1.1.0'],
  [:development, 'rspec', '~> 3.4', '>= 3.4.0'],
  [:development, 'rspec-its', '~> 1.2', '>= 1.2.0'],
  [:development, 'rspec-mocks', '~> 3.4', '>= 3.4.0'],
]
```
Sources: [dex-oracle.gemspec:18-23]()

---

## Command-Line Interface (`bin/dex-oracle`)

The `bin/dex-oracle` executable is the primary entry point for deobfuscating APK, DEX, or Smali directories. 

### CLI Options Reference

| Option Flag | Argument | Description | Default |
| :--- | :--- | :--- | :--- |
| `-h`, `--help` | None | Display help screen and exit | `nil` |
| `-d`, `--device` | `ANDROID_SERIAL` | Target specific Android device or emulator ID | `ENV['ANDROID_SERIAL'] || ''` |
| `-t`, `--timeout` | `N` (Integer) | ADB command execution timeout in seconds | `120` (`60 * 2`) |
| `-i`, `--include` | `PATTERN` (Regexp) | Only optimize methods/classes matching pattern | `nil` |
| `-e`, `--exclude` | `PATTERN` (Regexp) | Exclude types from optimization (overrides include) | `nil` |
| `--disable-plugins` | `STRING[,STRING]` | Disable specified comma-separated plugins | `[]` |
| `--list-plugins` | None | List all available deobfuscation plugins and exit | `nil` |
| `-v`, `--verbose` | None | Enable verbose logging (`Logger::INFO`) | `Logger::DEBUG` (default) |
| `-V`, `--vverbose` | None | Enable very verbose logging (`Logger::DEBUG`) | `Logger::DEBUG` (default) |

Sources: [bin/dex-oracle:15-69]()

### CLI Initialization & Execution Flow

```mermaid
graph TD
    CLI["bin/dex-oracle"] --> OptParse["OptionParser.new [bin/dex-oracle:23]"]
    OptParse --> ReadArgs["Parse ARGV [bin/dex-oracle:70]"]
    ReadArgs --> Validate["Validate adb & connected device [bin/dex-oracle:77]"]
    Validate --> SmaliInputCreate["SmaliInput.new(input) [bin/dex-oracle:90]"]
    SmaliInputCreate --> DriverCreate["Driver.new(device_id, timeout) [bin/dex-oracle:92]"]
    DriverCreate --> DriverInstall["driver.install(smali_input.out_dex) [bin/dex-oracle:93]"]
    DriverInstall --> OracleCreate["Oracle.new(...) [bin/dex-oracle:95]"]
    OracleCreate --> Divine["oracle.divine [bin/dex-oracle:98]"]
    Divine --> Finish["smali_input.finish [bin/dex-oracle:100]"]

    sub2["Sources: bin/dex-oracle"]
    style sub2 display:none
```
Sources: [bin/dex-oracle:15-102]()

### Example Commands

* **Run deobfuscation on an APK with verbose logging:**
  ```bash
  dex-oracle -v app.apk
  ```

* **Target a specific emulator instance and limit scope via include patterns:**
  ```bash
  dex-oracle -d emulator-5554 -i 'Lcom/example/obfuscated/.*' target.dex
  ```

* **Disable specific plugins (e.g., unreflector):**
  ```bash
  dex-oracle --disable-plugins unreflector app.apk
  ```

* **List all available plugins:**
  ```bash
  dex-oracle --list-plugins
  ```

Sources: [bin/dex-oracle:15-69]()

---

# Page: Deobfuscation Pipeline

# Deobfuscation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/dex-oracle/smali_input.rb](lib/dex-oracle/smali_input.rb)
- [lib/oracle.rb](lib/oracle.rb)
- [spec/dex-oracle/smali_input_spec.rb](spec/dex-oracle/smali_input_spec.rb)

</details>



## Purpose and Scope
This page details the end-to-end deobfuscation pipeline in `dex-oracle`, covering how raw inputs (APK, DEX, or Smali directories) are ingested, disassembled, parsed, iteratively processed by optimization plugins using live-device execution, modified, and finally recompiled back into functional binaries.

---

## 1. Input Detection and Disassembly (`SmaliInput`)

The pipeline begins by ingesting a target input through `SmaliInput` (`lib/dex-oracle/smali_input.rb`). The input's file type is identified using magic bytes: `PK_ZIP_MAGIC` (`[0x50, 0x4b, 0x3]()`) for APK archives or `DEX_MAGIC` (`[0x64, 0x65, 0x78]()`) for raw DEX files [lib/dex-oracle/smali_input.rb:11-13](). Alternatively, a pre-disassembled Smali directory can be provided directly [lib/dex-oracle/smali_input.rb:59-65]().

```mermaid
graph TD
    A["InputPath"] --> B["SmaliInput#prepare"]
    B --> C{{"Magic Byte Check"}}
    C -->|PK_ZIP_MAGIC| D["Extract classes.dex<br/>SmaliInput.extract_dex"]
    C -->|DEX_MAGIC| E["Copy Raw DEX<br/>SmaliInput"]
    C -->|Directory| F["Use Existing Directory<br/>SmaliInput"]
    D --> G["Disassemble<br/>SmaliInput#baksmali"]
    E --> G
    G --> H["Output Smali Directory<br/>SmaliInput#dir"]

    classDef default stroke:#000,fill:none;
```
*Figure 1.1: Input detection and disassembly architecture mapping natural file streams to `SmaliInput` methods.*

* **Directory Input:** If a directory is supplied, temporary DEX compilation is prepared without triggering `baksmali` [lib/dex-oracle/smali_input.rb:59-65]().
* **APK/DEX Input:** Archives and raw DEX files are copied to temporary workspaces (`_oracle` suffixes), `classes.dex` is extracted if necessary, and `baksmali disassemble --debug-info false` is invoked to generate Smali source files [lib/dex-oracle/smali_input.rb:50-56, 68-83]().

Sources: `lib/dex-oracle/smali_input.rb`, `spec/dex-oracle/smali_input_spec.rb`

---

## 2. Parsing, Filtering, and Orchestration (`Oracle`)

Once Smali files are generated on disk, the `Oracle` class orchestrates the analysis lifecycle (`lib/oracle.rb`). 

1. **Enumeration & Parsing:** `Oracle.parse_smali` recursively walks the Smali directory, instantiating `SmaliFile` objects for each file [lib/oracle.rb:74-78]().
2. **Method Filtering:** `Oracle.filter_methods` filters target methods based on command-line `--include` or `--exclude` regex patterns matched against method descriptors [lib/oracle.rb:41-55]().
3. **Plugin Initialization:** `Plugin.init_plugins` binds the driver connection, parsed Smali files, and filtered methods to all active optimization plugins [lib/oracle.rb:11]().

```mermaid
graph TD
    A["SmaliDirectory"] --> B["Oracle.parse_smali"]
    B --> C["SmaliFile.new"]
    C --> D["Oracle.filter_methods"]
    D --> E["Plugin.init_plugins"]
    E --> F["Oracle#divine"]
    F --> G["Oracle#process_plugins"]

    classDef default stroke:#000,fill:none;
```
*Figure 2.1: Orchestration initialization flow from raw directories to plugin batch readiness.*

Sources: `lib/oracle.rb`, `lib/dex-oracle/smali_file.rb`

---

## 3. Iterative Plugin Sweeps and Driver Execution

The core optimization phase occurs inside `Oracle#divine` and `Oracle#process_plugins` [lib/oracle.rb:16-39](). 

Plugins execute in iterative sweeps. Because simplifying one pattern can expose new optimization opportunities (e.g., decrypting a string that reveals a reflection invocation), the plugin processing loop continues running until a sweep yields zero modifications (`made_changes` becomes false) [lib/oracle.rb:27-39]().

```mermaid
graph TD
    A["Oracle#divine"] --> B["Oracle#process_plugins"]
    B --> C["Plugin#process"]
    C --> D{{"Modifications Made?"}}
    D -->|Yes| E["SmaliFile#update"]
    D -->|No| F["Calculate Optimizations"]
    E --> B

    classDef default stroke:#000,fill:none;
```
*Figure 3.1: Iterative plugin sweep cycle executing through `Oracle#process_plugins`.*

During plugin execution (such as `Undexguard`, `Unreflector`, or `StringDecryptor`), bytecode patterns are matched against shared regexes. When dynamic execution is required to resolve obfuscated return values, plugins interact with the device driver via `app_process` and `od-targets.json` batch protocols before applying code transformations (`dumb_replace`) [README.md:93-94]().

Sources: `lib/oracle.rb`, `lib/dex-oracle/plugin.rb`, `README.md`

---

## 4. Recompilation and Output Generation

After all plugin sweeps conclude, modified `SmaliFile` buffers are written back to disk (`@smali_files.each(&:update)`) [lib/oracle.rb:19](). 

The final stage (`SmaliInput#finish`) handles output packaging:
* **APK Target:** Recompiles the modified Smali directory back into a DEX file using `smali assemble`, then updates `classes.dex` inside the target APK archive using zip utilities [lib/dex-oracle/smali_input.rb:18-19, 25-38]().
* **DEX Target:** Assembles the Smali directory directly into an updated standalone `.dex` file [lib/dex-oracle/smali_input.rb:20]().
* **Directory Target:** Leaves files in place while cleaning up temporary working directories [lib/dex-oracle/smali_input.rb:21]().

Sources: `lib/dex-oracle/smali_input.rb`, `lib/oracle.rb`

---

# Page: Smali Input & Parsing Layer

# Smali Input & Parsing Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/smali_file.rb](lib/dex-oracle/smali_file.rb)
- [lib/dex-oracle/smali_input.rb](lib/dex-oracle/smali_input.rb)
- [spec/dex-oracle/smali_input_spec.rb](spec/dex-oracle/smali_input_spec.rb)

</details>



## Purpose and Scope

The Smali Input & Parsing Layer is responsible for ingesting binary Android application packages (`.apk`), Dalvik executable files (`.dex`), or raw Smali source directories, converting them into a structured Ruby object model, and coordinating de والج optimization sweeps via the orchestration engine. This layer acts as the bridge between raw file formats and the high-level plugin execution pipeline.

For detailed breakdowns, refer to the child pages:
- [SmaliInput: Disassembly and Recompilation](#2.1)
- [Smali Object Model](#2.2)
- [Oracle Orchestrator](#2.3)

---

## 2.1 SmaliInput: Disassembly and Recompilation

The `SmaliInput` class (`[lib/dex-oracle/smali_input.rb:6-88]()`) handles file type identification using magic bytes (`[lib/dex-oracle/smali_input.rb:11-12]()`), manages temporary directories for disassembled Smali code, and invokes external tooling (`baksmali` and `smali`) to unpack and repackage target binaries. It supports directories, `.dex` files, and `.apk` archives, ensuring a clean lifecycle upon completion (`[lib/dex-oracle/smali_input.rb:18-23]()`).

For deep dives into magic-byte detection, `baksmali`/`smali` command invocation, temporary workspace lifecycles, and APK repackaging, see [SmaliInput: Disassembly and Recompilation](#2.1).

```mermaid
graph TD
    Input["Input File / Directory"] --> Detect["SmaliInput.prepare (lib/dex-oracle/smali_input.rb:58)"]
    Detect -->|"Directory"| Direct["Use existing dir"]
    Detect -->|"PK_ZIP_MAGIC (APK)"| Unzip["Extract classes.dex & baksmali"]
    Detect -->|"DEX_MAGIC"| Bak["baksmali disassemble (lib/dex-oracle/smali_input.rb:50)"]
    Direct --> Comp["SmaliInput.compile (lib/dex-oracle/smali_input.rb:25)"]
    Unzip --> Comp
    Bak --> Comp
```
*Figure 1: Ingestion and preparation workflow mapping natural language inputs to code execution.*

Sources: `[lib/dex-oracle/smali_input.rb:6-88]`, `[spec/dex-oracle/smali_input_spec.rb:4-99]()`

---

## 2.2 Smali Object Model

Once code is disassembled into Smali text files, the parsing layer transforms them into structured Ruby objects. `SmaliFile` (`[lib/dex-oracle/smali_file.rb:6-37]()`) scans class definitions, superclasses, fields (`SmaliField`), and methods (`SmaliMethod`) using regular expressions. It tracks modifications at the method level and handles selective write-back to disk (`[lib/dex-oracle/smali_file.rb:25-33]()`).

For detailed information on regular expression parsing, modification flags, and file-writing routines, see [Smali Object Model](#2.2).

```mermaid
graph TD
    SF["SmaliFile (lib/dex-oracle/smali_file.rb:6)"] -->|parse| Content["@content string"]
    SF -->|extract fields| Field["SmaliField (lib/dex-oracle/smali_field.rb)"]
    SF -->|extract methods| Method["SmaliMethod (lib/dex-oracle/smali_method.rb)"]
    Method -->|"tracks modified"| Update["SmaliFile.update (lib/dex-oracle/smali_file.rb:25)"]
```
*Figure 2: Object model representation of parsed Smali files.*

Sources: `[lib/dex-oracle/smali_file.rb:6-86]()`

---

## 2.3 Oracle Orchestrator

The orchestration tier coordinates the interaction between parsed Smali files, plugin execution sweeps, and device-side evaluations. It enumerates methods across all parsed classes, applies include/exclude filters, and runs iterative plugin passes until no further optimizations can be found.

For details on method enumeration, filtering logic, optimization counting, and iteration control, see [Oracle Orchestrator](#2.3).

```mermaid
graph TD
    OracleEngine["Oracle Class"] -->|enumerate| Files["SmaliFile Collection"]
    Files -->|filter methods| Filter["Include/Exclude Filters"]
    Filter -->|apply plugins| Sweeps["Iterative Plugin Sweeps"]
    Sweeps -->|count modifications| Results["Optimized Smali Files"]
```
*Figure 3: High-level orchestration pipeline connecting parsed models to optimization passes.*

Sources: `[lib/dex-oracle/smali_file.rb:6-37]`, `[lib/dex-oracle/smali_input.rb:6-23]()`

---

# Page: SmaliInput: Disassembly and Recompilation

# SmaliInput: Disassembly and Recompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/smali_input.rb](lib/dex-oracle/smali_input.rb)
- [spec/dex-oracle/smali_input_spec.rb](spec/dex-oracle/smali_input_spec.rb)

</details>



## Purpose and Scope

The `SmaliInput` class (`[lib/dex-oracle/smali_input.rb:6-88]()`) is responsible for ingesting various bytecode formats (APK archives, raw DEX files, or pre-disassembled Smali directories), inspecting file headers using magic bytes, orchestrating external tools (`baksmali` and `smali`), managing temporary directories and files, and repackaging modified Smali back into DEX or APK outputs upon completion.

Sources: `[lib/dex-oracle/smali_input.rb:6-88]()`

---

## File Type Detection & Magic Byte Analysis

When a `SmaliInput` instance is initialized with a target path (`[lib/dex-oracle/smali_input.rb:14-16]()`), the `prepare(input)` method (`[lib/dex-oracle/smali_input.rb:58-87]()`) determines the input format by inspecting either directory status or the first three magic bytes of the file.

The class defines two key magic byte constants:
- `DEX_MAGIC`: `[0x64, 0x65, 0x78]` (corresponding to `dex`) (`[lib/dex-oracle/smali_input.rb:11]()`)
- `PK_ZIP_MAGIC`: `[0x50, 0x4b, 0x3]` (corresponding to ZIP/APK containers) (`[lib/dex-oracle/smali_input.rb:12]()`)

```
+-------------------------------------------------------------+
|                      SmaliInput.new                         |
+-------------------------------------------------------------+
                               |
                               v
                       [prepare(input)]
                               |
        +----------------------+----------------------+
        |                      |                      |
        v                      v                      v
[File.directory?]        [PK_ZIP_MAGIC]         [DEX_MAGIC]
        |                      |                      |
        v                      v                      v
- temp_dir = false     - out_apk created      - out_dex created
- out_dex = compile    - extract_dex()        - baksmali()
                       - baksmali()
```
Sources: `[lib/dex-oracle/smali_input.rb:11-16]`, `[lib/dex-oracle/smali_input.rb:58-87]()`

---

## Disassembly with Baksmali

If the input is an APK or raw DEX file, `baksmali` must be present on the system `PATH` (`[lib/dex-oracle/smali_input.rb:52]()`). The private `baksmali(input)` method creates a temporary directory using `Dir.mktmpdir` and invokes the disassembler via `SmaliInput.exec` (`[lib/dex-oracle/smali_input.rb:50-56]()`).

```ruby
cmd = "baksmali disassemble --debug-info false --output #{@dir} #{input}"
```

This strips debug info to optimize the working directory size and speed up subsequent text-processing steps.

Sources: `[lib/dex-oracle/smali_input.rb:50-56]()`

---

## Recompilation and APK Repackaging

Once optimizations are performed across the Smali file tree, changes must be compiled back into bytecode. This is managed by class methods on `SmaliInput`:

- `SmaliInput.compile(dir, out_dex)`: Validates that `smali` is available on the `PATH`, creates a temporary `.dex` file if an output path is not provided, and executes `smali assemble` (`[lib/dex-oracle/smali_input.rb:25-33]()`). It checks `$CHILD_STATUS.exitstatus` to raise an error upon non-zero exit codes (`[lib/dex-oracle/smali_input.rb:30-31]()`).
- `SmaliInput.update_apk(dir, out_apk)`: Compiles the modified Smali directory into a temporary DEX file and invokes `Utility.update_zip` to replace `classes.dex` inside the target APK container (`[lib/dex-oracle/smali_input.rb:35-38]()`).

```
+-------------------------------------------------------------------+
|                           SmaliInput                              |
+-------------------------------------------------------------------+
| +finish()                                                         |
|    |-- updates APK via SmaliInput.update_apk()                    |
|    |-- or compiles DEX via SmaliInput.compile()                   |
|    +-- cleans up temp_dir & temp_dex using FileUtils.rm_rf()      |
+-------------------------------------------------------------------+
                               |
             +-----------------+-----------------+
             |                                   |
             v                                   v
+------------------------+             +------------------------+
|  SmaliInput.compile()  |             | SmaliInput.update_apk()|
+------------------------+             +------------------------+
| - checks 'smali' binary|             | - calls compile(dir)   |
| - runs 'smali assemble'|             | - calls Utility.update_|
| - validates exit status|             |   zip(out_apk, 'classes|
+------------------------+             |   .dex', out_dex)      |
                                       +------------------------+
```
Sources: `[lib/dex-oracle/smali_input.rb:18-38]()`

---

## Lifecycle and Temp Directory Management

The lifecycle of temporary resources is controlled via instance flags (`@temp_dir`, `@temp_dex`) set during `prepare(input)` (`[lib/dex-oracle/smali_input.rb:58-87]()`):

| Input Type | `@temp_dir` | `@temp_dex` | Output Artifacts Generated |
|---|---|---|---|
| Directory (`smali`) | `false` | `true` | None (compiles on demand via `finish`) |
| Raw DEX (`.dex`) | `true` | `false` | `*_oracle.dex` (copy of input) |
| APK Container (`.apk`) | `true` | `true` | `*_oracle.apk` and temp oracle DEX file |

When `finish` is called, output files are finalized and temporary directories/files are purged using `FileUtils.rm_rf` (`[lib/dex-oracle/smali_input.rb:18-23]()`).

Sources: `[lib/dex-oracle/smali_input.rb:18-23]`, `[lib/dex-oracle/smali_input.rb:58-87]()`, `[spec/dex-oracle/smali_input_spec.rb:31-98]()`

---

# Page: Smali Object Model

# Smali Object Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/smali_field.rb](lib/dex-oracle/smali_field.rb)
- [lib/dex-oracle/smali_file.rb](lib/dex-oracle/smali_file.rb)
- [lib/dex-oracle/smali_method.rb](lib/dex-oracle/smali_method.rb)
- [spec/dex-oracle/smali_field_spec.rb](spec/dex-oracle/smali_field_spec.rb)
- [spec/dex-oracle/smali_file_spec.rb](spec/dex-oracle/smali_file_spec.rb)
- [spec/dex-oracle/smali_method_spec.rb](spec/dex-oracle/smali_method_spec.rb)

</details>



## Purpose and Scope
This page covers the Smali object model layer in `dex-oracle`, which is responsible for ingesting disassembled Smali text files and representing them as structured Ruby objects (`SmaliFile`, `SmaliMethod`, and `SmaliField`). It details the regular expressions used for parsing file structures, methods, and fields, tracking modifications, and writing back updated bytecode to disk.

---

## 1. Core Classes & Data Flow

The Smali Object Model bridges raw text files generated by `baksmali` and the higher-level optimization logic (`Oracle` and various plugins). 

```mermaid
graph TD
    A["SmaliFile"] -->| "parses" | B["SmaliMethod"]
    A -->| "parses" | C["SmaliField"]
    D["Plugin / Oracle"] -->| "modifies body" | B
    B -->| "marks modified=true" | A
    A -->| "update() writes back" | E["Disk (.smali)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `lib/dex-oracle/smali_file.rb:1-86`*, `lib/dex-oracle/smali_method.rb:1-33`*, `lib/dex-oracle/smali_field.rb:1-21`*

---

## 2. SmaliFile

`SmaliFile` represents a single `.smali` source file on disk. It loads file content, parses class declarations, superclasses, interfaces, fields, and methods, and handles serialization back to disk when modifications occur.

### Key Regex Constants & Parsing Logic
- `ACCESSOR`: Matches access modifiers (`public`, `private`, `protected`, `static`, `final`, etc.) [`lib/dex-oracle/smali_file.rb:11`()].
- `TYPE`: Matches Dalvik types (`[IJFDZBCV]` or object types `L[^;]+;`) [`lib/dex-oracle/smali_file.rb:12`()].
- `CLASS`: Extracts class definitions [`lib/dex-oracle/smali_file.rb:13`()].
- `SUPER`: Extracts superclass definitions [`lib/dex-oracle/smali_file.rb:14`()].
- `INTERFACE`: Scans for implemented interfaces [`lib/dex-oracle/smali_file.rb:15`()].
- `FIELD`: Extracts field definitions [`lib/dex-oracle/smali_file.rb:16`()].
- `METHOD`: Identifies method header declarations [`lib/dex-oracle/smali_file.rb:17`()].

### Modification Tracking & Write-Back
When a plugin modifies a method's body, it sets `SmaliMethod#modified = true` [`spec/dex-oracle/smali_file_spec.rb:33`()]. 
During `#update`, `SmaliFile` iterates over its methods, checks the modification flag, replaces the old method body in `@content` using a regex generated by `build_method_regex`, resets the flag, and writes the updated content back to the file path [`lib/dex-oracle/smali_file.rb:25-33`()].

```mermaid
graph TD
    Z["SmaliFile.new(file_path)"] --> F["parse(file_path)"]
    F --> C["Extract .class, .super, .implements"]
    F --> D["Scan fields -> SmaliField"]
    F --> M["Scan methods -> SmaliMethod"]
    M --> U["update() called"]
    U --> Check{"method.modified?"}
    Check -- Yes --> Repl["Replace via build_method_regex"]
    Repl --> Write["File.write(@file_path, @content)"]
    Check -- No --> Next["Next method"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `lib/dex-oracle/smali_file.rb:19-86`*, `spec/dex-oracle/smali_file_spec.rb:3-40`*

---

## 3. SmaliMethod

`SmaliMethod` encapsulates a method within a Smali class, providing metadata extraction from signatures and tracking modifications to its body.

### Properties and Parsing
- **Signature & Parameters**: Uses `PARAMETER_ISOLATOR` and `PARAMETER_INDIVIDUATOR` regexes to parse individual parameter types out of method signatures [`lib/dex-oracle/smali_method.rb:5-19`()].
- **Descriptors**: Combines class name and method signature into a full descriptor (`Lclass;->method(I)V`) [`lib/dex-oracle/smali_method.rb:14`()].
- **State Equality**: Implements `==` and `state` methods for clean test comparisons [`lib/dex-oracle/smali_method.rb:26-32`()].

```mermaid
graph TD
    SM["SmaliMethod.new(class_name, signature, body)"] --> N["Extract name using [^\\(]+"]
    SM --> R["Extract return_type using [^\\)\\$]+$"]
    SM --> D["Build descriptor class->signature"]
    SM --> P["Scan parameters using PARAMETER_INDIVIDUATOR"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `lib/dex-oracle/smali_method.rb:8-20`*, `spec/dex-oracle/smali_method_spec.rb:3-19`*

---

## 4. SmaliField

`SmaliField` represents a class field declaration.

### Structure
- Splits field signatures on `:` to isolate the field name from its type descriptor [`lib/dex-oracle/smali_field.rb:7`()].
- Builds a fully qualified descriptor [`lib/dex-oracle/smali_field.rb:6`()].

```mermaid
graph TD
    SF["SmaliField.new(class_name, field_signature)"] --> S["Split field_signature on ':'"]
    S --> N["Assign @name and @type"]
    S --> Desc["Build @descriptor = class->field_signature"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `lib/dex-oracle/smali_field.rb:4-8`*, `spec/dex-oracle/smali_field_spec.rb:3-15`*

---

# Page: Oracle Orchestrator

# Oracle Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/utility.rb](lib/dex-oracle/utility.rb)
- [lib/oracle.rb](lib/oracle.rb)

</details>



## Purpose and Scope
The `Oracle` class serves as the central orchestrator for `dex-oracle`. It coordinates Smali directory traversal, method filtering, iterative plugin execution sweeps, file updates, and optimization metrics aggregation. This document details the implementation of `lib/oracle.rb`, explaining how input files are parsed, how methods are filtered by regular expressions, and how plugins are iteratively executed until convergence.

Sources: [lib/oracle.rb:1-78]()

---

## Initialization and Smali Parsing

When the `Oracle` orchestrator is instantiated, it ingests the target Smali directory, parses all files into an object model, filters methods based on user-supplied include/exclude criteria, and initializes the plugin suite [lib/oracle.rb:8-14]().

Smali file discovery is handled recursively using `Oracle.enumerate_files`, which relies on `Dir.entries` with UTF-8 encoding configuration to correctly handle Unicode file paths, particularly on Windows [lib/oracle.rb:57-72](). Each discovered `.smali` path is then instantiated as a `SmaliFile` via `Oracle.parse_smali` [lib/oracle.rb:74-77]().

```mermaid
graph TD
    A["User CLI"] -->|"new(smali_dir, driver, ...)"| B["Oracle#initialize"]
    B -->|"parse_smali(smali_dir)"| C["Oracle.parse_smali"]
    C -->|"enumerate_files(dir, '.smali')"| D["Oracle.enumerate_files"]
    D -->|"Dir.entries"| E["File System"]
    C -->|"SmaliFile.new(path)"| F["SmaliFile Objects"]
    B -->|"filter_methods"| G["Oracle.filter_methods"]
    B -->|"Plugin.init_plugins"| H["Plugin Suite"]
```
*Figure 1: Initialization and Smali Parsing Data Flow mapping natural orchestration steps to `Oracle` class methods.*

Sources: [lib/oracle.rb:8-14](), [lib/oracle.rb:57-78]()

---

## Method Filtering

The orchestrator restricts the pool of methods exposed to plugins using include and exclude regular expressions. `Oracle.filter_methods` iterates over all parsed `SmaliFile` instances and their associated `SmaliMethod` objects [lib/oracle.rb:41-55]().

The filtering logic follows these rules:
1. If `include_types` is specified, methods whose descriptors do *not* match the regular expression are skipped [lib/oracle.rb:45-46]().
2. If `exclude_types` is specified, methods whose descriptors match the regular expression are skipped [lib/oracle.rb:47-49]().
3. All surviving methods are collected into the `@methods` array [lib/oracle.rb:50]().

```mermaid
graph TD
    A["SmaliFile Collection"] -->|"methods"| B["Oracle.filter_methods"]
    B --> C{"include_types present?"}
    C -->|Yes| D{"Descriptor match include_types?"}
    D -->|No| E["Skip Method"]
    D -->|Yes| F{"exclude_types present?"}
    C -->|No| F
    F -->|Yes| G{"Descriptor match exclude_types?"}
    G -->|Yes| E
    G -->|No| H["Add to @methods"]
    F -->|No| H
```
*Figure 2: Method filtering control flow inside `Oracle.filter_methods`.*

Sources: [lib/oracle.rb:41-55]()

---

## Iterative Plugin Sweeps (`divine`)

The core deobfuscation loop occurs within the `Oracle#divine` method [lib/oracle.rb:16-25](). Rather than executing plugins in a single pass, `Oracle#process_plugins` runs an iterative loop over all registered plugins [lib/oracle.rb:27-39]().

Each plugin's `process` method is invoked sequentially [lib/oracle.rb:31-34](). Plugins disabled via the `@disable_plugins` configuration are bypassed [lib/oracle.rb:32](). The sweep continues in a `loop do` construct until a full iteration produces zero changes (`sweep_changes` is false), ensuring that cascaded or nested obfuscation patterns are fully resolved [lib/oracle.rb:29-37]().

```mermaid
graph TD
    A["Oracle#divine"] -->|"process_plugins"| B["Oracle#process_plugins"]
    B --> C{"Loop Start"}
    C -->|"Plugin.plugins.each"| D{"Plugin disabled?"}
    D -->|Yes| E["Skip Plugin"]
    D -->|No| F["plugin.process"]
    F -->|"Returns boolean"| G["Accumulate sweep_changes"]
    G --> H{"Any changes in sweep?"}
    H -->|Yes| C
    H -->|No| I["Return made_changes"]
    I --> J{"made_changes?"}
    J -->|Yes| K["smali_files.each(&:update)"]
    J -->|No| L["Aggregate Optimizations"]
```
*Figure 3: Iterative execution cycle handled by `Oracle#divine` and `Oracle#process_plugins`.*

Sources: [lib/oracle.rb:16-39]()

---

## Optimization Aggregation and Write-Back

Once the plugin sweep completes, if `made_changes` is true, each `SmaliFile` triggers its internal update mechanism (`@smali_files.each(&:update)`) to flush modifications back to disk [lib/oracle.rb:19]().

Finally, `Oracle#divine` aggregates optimization metrics collected across all active plugins [lib/oracle.rb:20-24](). It collects individual plugin optimization hashes (`plugin.optimizations`), sums up identical optimization categories using an injecting hash accumulator, and prints the formatted summary statistics to standard output [lib/oracle.rb:21-24]().

Sources: [lib/oracle.rb:16-25]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/plugin.rb](lib/dex-oracle/plugin.rb)

</details>



The plugin system provides the modular pattern-matching and deobfuscation framework for `dex-oracle`. At its core, the `Plugin` base class manages dynamic plugin discovery, batch execution preparation, and output application back into Smali files. Concrete plugins inherit from `Plugin` to target specific obfuscation patterns (such as Dexguard, reflection wrappers, and custom string decryption routines). 

For detailed information on individual child topics, refer to the following child pages:
- [Plugin Base Class & CommonRegex](#3.1)
- [Undexguard Plugin](#3.2)
- [Unreflector & String Decryptor Plugins](#3.3)
- [Indexed Lookup & Bitwise Plugins](#3.4)

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## 3.1. Plugin Base Class & CommonRegex

The `Plugin` class [lib/dex-oracle/plugin.rb:1-93]() defines the interface and shared utility methods for all deobfuscation modules. It includes dynamic discovery via `plugin_classes` [lib/dex-oracle/plugin.rb:17-27]() which scans the `lib/dex-oracle/plugins/` directory and instantiates them through `init_plugins` [lib/dex-oracle/plugin.rb:29-31]().

It also provides `CommonRegex` [lib/dex-oracle/plugin.rb:2-9]() containing frequently used Smali instruction patterns (like `CONST_NUMBER`, `CONST_STRING`, and `MOVE_RESULT_OBJECT`), and batch application helpers `apply_batch` [lib/dex-oracle/plugin.rb:45-51]() and `apply_outputs` [lib/dex-oracle/plugin.rb:55-87]() which drive target execution and rewrite Smali method bodies using `dumb_replace` [lib/dex-oracle/plugin.rb:89-92]().

For details, see [Plugin Base Class & CommonRegex](#3.1).

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## 3.2. Undexguard Plugin

The Undexguard plugin targets strings and byte arrays obfuscated by Dexguard protection schemes. It identifies patterns involving 1-integer and 3-integer method lookups, byte decryption routines, and staged multi-byte decryption executed dynamically on the device.

For details, see [Undexguard Plugin](#3.2).

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## 3.3. Unreflector & String Decryptor Plugins

These plugins strip away Java reflection indirection and standard string/byte decryption wrappers. By matching reflective method invocation patterns (`Class.forName`, `Method.invoke`, etc.) or custom decryption helper methods, they evaluate the reflection targets live and replace them with direct method calls and plain-text strings.

For details, see [Unreflector & String Decryptor Plugins](#3.3).

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## 3.4. Indexed Lookup & Bitwise Plugins

Indexed lookup and bitwise anti-skid plugins handle obfuscators that store encrypted strings or classes in arrays accessed via integer indices, or apply bitwise obfuscation (XOR, bit shifting) to numerical constants and control flows.

For details, see [Indexed Lookup & Bitwise Plugins](#3.4).

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## Plugin Discovery and Initialization Architecture

```mermaid
graph TD
    DirScan["Dir.glob lib/dex-oracle/plugins/*.rb"] --> Req["Kernel.const_get"]
    Req --> Filter["Object.constants subclass check"]
    Filter --> Collect["Plugin.plugin_classes"]
    Collect --> Inst["Plugin.init_plugins(driver, smali_files, methods)"]
     Inst --> ClassInst["p.new(driver, smali_files, methods)"]
```
*Figure 3.1: Code entity relationships during dynamic plugin discovery and instantiation.*

Sources: [lib/dex-oracle/plugin.rb:17-31]()

---

## Batch Execution and Output Application Flow

```mermaid
graph TD
    BatchIn["Plugin.apply_batch(driver, method_to_target_to_contexts, modifier, filter)"] --> Flatten["Extract all_batches targets"]
    Flatten --> RunBatch["driver.run_batch(all_batches)"]
    RunBatch --> OutMap["target_id_to_output hash"]
    OutMap --> ApplyOut["Plugin.apply_outputs(target_id_to_output, ...)"]
    ApplyOut --> FilterCheck["filter.call(original, output, out_reg)"]
    FilterCheck --> ModCall["modifier.call(original, output, out_reg)"]
    ModCall --> Replace["Plugin.dumb_replace(method.body, original, modification)"]
    Replace --> SetMod["method.modified = true"]
```
*Figure 3.2: Execution pipeline bridging batch target resolution to Smali code modification via `apply_batch` and `apply_outputs`.*

Sources: [lib/dex-oracle/plugin.rb:45-92]()

---

# Page: Plugin Base Class & CommonRegex

# Plugin Base Class & CommonRegex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/plugin.rb](lib/dex-oracle/plugin.rb)

</details>



### Purpose and Scope
This page documents the core `Plugin` base class and its nested `CommonRegex` module in `dex-oracle`. The `Plugin` class provides the foundational architecture for all deobfuscation plugins, including dynamic discovery, lifecycle initialization, batch execution coordination, output filtering, and safe string replacement. `CommonRegex` provides shared regular expression patterns for parsing Dalvik bytecode instructions.

Sources: `lib/dex-oracle/plugin.rb:1-93`

---

## 1. Common Bytecode Regular Expressions (`Plugin::CommonRegex`)

The `Plugin::CommonRegex` module defines standard regular expression strings used across multiple plugins to match common Dalvik instruction patterns in Smali files.

### Key Constants
- `CONST_NUMBER`: Matches constant loading instructions (e.g., `const`, `const-wide`, variants with `/16`, `/32`, `/high16`, `/4`) and captures the hexadecimal numeric value [lib/dex-oracle/plugin.rb:3-3].
- `CONST_NUMBER_CAPTURE`: Similar to `CONST_NUMBER`, but includes a capture group for the target register (`[vp]\d+`) [lib/dex-oracle/plugin.rb:4-4].
- `ESCAPE_STRING`: Matches string literal contents while accounting for escaped quotes [lib/dex-oracle/plugin.rb:5-5].
- `CONST_STRING`: Matches `const-string` or `const-string/jumbo` instructions loading string literals [lib/dex-oracle/plugin.rb:6-6].
- `CONST_STRING_CAPTURE`: Captures both the target register and the string literal from a `const-string` instruction [lib/dex-oracle/plugin.rb:7-7].
- `MOVE_RESULT_OBJECT`: Matches `move-result-object` instructions specifying the destination register [lib/dex-oracle/plugin.rb:8-8].

Sources: `lib/dex-oracle/plugin.rb:2-9`

---

## 2. Dynamic Plugin Discovery and Initialization

The `Plugin` class manages the lifecycle of all concrete deobfuscation plugins through class-level methods that perform dynamic file loading, subclass inspection, and instantiation.

### Core Discovery & Initialization Methods
- `self.plugin_classes`: Dynamically loads all Ruby source files under `lib/dex-oracle/plugins/*.rb`, iterates over object constants, and identifies classes whose superclass is `Plugin` [lib/dex-oracle/plugin.rb:17-27].
- `self.init_plugins(driver, smali_files, methods)`: Instantiates each discovered plugin class, passing the active `driver`, parsed `smali_files`, and target `methods` [lib/dex-oracle/plugin.rb:29-31].
- `process`: Abstract instance method intended to be overridden by subclasses to execute deobfuscation logic [lib/dex-oracle/plugin.rb:33-35].
- `optimizations`: Abstract instance method intended to return optimization statistics or counts from subclasses [lib/dex-oracle/plugin.rb:37-39].

### Natural Language to Code Entity Mapping
The following diagram illustrates how abstract plugin concepts map to concrete classes and methods during initialization and execution.

```mermaid
graph TD
    A["PluginDiscovery"] -->|"Plugin.plugin_classes"| B["File.Dir[lib/dex-oracle/plugins/*.rb]"]
    B -->|"Kernel.const_get"| C["PluginSubclasses"]
    C -->|"Plugin.init_plugins"| D["PluginInstance"]
    D -->|"process"| E["SubclassProcess"]
    D -->|"optimizations"| F["SubclassOptimizations"]

    subgraph CodeEntitySpace
        B
        C
        D
        E
        F
    end
```
Sources: `lib/dex-oracle/plugin.rb:11-39`

---

## 3. Batch Execution and Output Application

Rather than executing device calls individually, plugins collect invocation targets and dispatch them in batches to improve performance. The `Plugin` class provides two core class methods to orchestrate batch execution: `apply_batch` and `apply_outputs`.

### `apply_batch`
`apply_batch` extracts all unique targets from the method-to-target mapping structure, invokes the device driver via `driver.run_batch`, and forwards the resulting output dictionary to `apply_outputs` [lib/dex-oracle/plugin.rb:45-51].

### `apply_outputs`
`apply_outputs` processes the execution results received from the device driver:
1. Iterates through each method, target, and associated context [lib/dex-oracle/plugin.rb:57-58].
2. Validates that the execution status for the target id is `'success'` [lib/dex-oracle/plugin.rb:59-63].
3. Applies an optional `filter` lambda to reject specific contexts if needed [lib/dex-oracle/plugin.rb:65-65].
4. Evaluates a `modifier` lambda for each valid context to compute the Smali replacement string [lib/dex-oracle/plugin.rb:67-68].
5. Performs safe text replacement on `method.body` using `dumb_replace` [lib/dex-oracle/plugin.rb:76-76].
6. Marks the method as modified (`method.modified = true`) if changes occurred [lib/dex-oracle/plugin.rb:79-82].

### Data Flow Diagram: Batch Execution & Output Application
The following diagram details the data flow from batch invocation through driver execution and text replacement in Smali method bodies.

```mermaid
graph TD
    A["Plugin.apply_batch"] -->|"Extracts Batches"| B["all_batches"]
    B -->|"driver.run_batch"| C["DeviceDriverExecution"]
    C -->|"target_id_to_output"| D["Plugin.apply_outputs"]
    D -->|"Check Status == success"| E["Filter Lambda Evaluation"]
    E -->|"Modifier Lambda"| F["Plugin.dumb_replace"]
    F -->|"Updates method.body"| G["SmaliMethod.modified = true"]

    subgraph CodeEntitySpace
        A
        C
        D
        F
        G
    end
```
Sources: `lib/dex-oracle/plugin.rb:45-87`

---

## 4. Safe String Replacement (`dumb_replace`)

Standard Ruby string substitution (such as `String#gsub`) can misinterpret backslashes and special replacement tokens (like `\&` or `\1`) present in decrypted bytecode strings or complex Smali instructions. To avoid these substitution bugs, `Plugin` implements `dumb_replace`.

### Implementation Details
- `self.dumb_replace(string, find, replace)`: Continuously replaces occurrences of `find` with `replace` in `string` using direct index assignment (`string[find] = replace while string.include?(find)`) [lib/dex-oracle/plugin.rb:89-92]. This bypasses regex-based expansion rules entirely.

Sources: `lib/dex-oracle/plugin.rb:89-92`

---

# Page: Undexguard Plugin

# Undexguard Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/plugins/undexguard.rb](lib/dex-oracle/plugins/undexguard.rb)
- [spec/dex-oracle/plugins/undexguard_spec.rb](spec/dex-oracle/plugins/undexguard_spec.rb)

</details>



The `Undexguard` plugin [lib/dex-oracle/plugins/undexguard.rb:4]() targets obfuscation schemes commonly generated by DexGuard, including string lookups with 1 or 3 integer parameters, byte array decryptions, and staged multi-byte decryption routines requiring sequential live-device method execution.

## Purpose and Scope

Protected Android applications frequently utilize custom string and byte obfuscation mechanisms to hide sensitive strings, URLs, and keys from static analysis. The `Undexguard` plugin scans Smali method bodies for these patterns, leverages the device execution driver to resolve them dynamically, and patches the disassembled Smali code back into clean `const-string` instructions.

## Implementation Details

The plugin inherits from the base `Plugin` class and includes `Logging` and `CommonRegex` mixins [lib/dex-oracle/plugins/undexguard.rb:4-8](). It tracks optimization counts for string lookups and decrypts in an `@optimizations` hash [lib/dex-oracle/plugins/undexguard.rb:5,59]().

### Regex Patterns

Four primary regular expressions identify DexGuard patterns within Smali bodies:

1. **`STRING_LOOKUP_3INT`** [lib/dex-oracle/plugins/undexguard.rb:10-17]: Matches three constant number loads followed by an `invoke-static` call to a method returning `Ljava/lang/String;` with `(III)Ljava/lang/String;` signature, concluding with `move-result-object`.
2. **`STRING_LOOKUP_1INT`** [lib/dex-oracle/plugins/undexguard.rb:19-25]: Matches a single constant number load followed by an `invoke-static` call with signature `(I)Ljava/lang/String;`.
3. **`BYTES_DECRYPT`** [lib/dex-oracle/plugins/undexguard.rb:27-35]: Matches a constant string, converts it to a byte array via `String->getBytes()[B`, and passes it to an `invoke-static` decryption method with `([B)Ljava/lang/String;` signature.
4. **`MULTI_BYTES_DECRYPT`** [lib/dex-oracle/plugins/undexguard.rb:38-51]: Matches complex staged multi-byte decryption flows involving string inputs, intermediate transformation steps returning byte arrays `([B)`, and final string initialization via `Ljava/lang/String;-><init>([B)V`.

Sources: [lib/dex-oracle/plugins/undexguard.rb:1-51]()

### Execution Pipeline (`process`)

The `process` method executes in two distinct stages:

```mermaid
flowchart TD
  subgraph "Stage 1: Batch Resolution"
    A[Method Body] --> B[lookup_strings_3int]
    A --> C[lookup_strings_1int]
    A --> D[decrypt_bytes]
    B --> E[Batch Targets Collection]
    C --> E
    D --> E
    E --> F[Plugin.apply_batch]
  end
  subgraph "Stage 2: Staged Dynamic Execution"
    G[Method Body] --> H[decrypt_multi_bytes]
    H --> I[Driver.run Step 1]
    I --> J[Driver.run Step 2]
    J --> K[Driver.run Step 3]
    K --> L[Plugin.apply_outputs]
  end
  F --> G

  style A fill:none,stroke:none
  style G fill:none,stroke:none
```
*(Diagram 1: Undexguard Plugin Execution Pipeline)*

Sources: [lib/dex-oracle/plugins/undexguard.rb:62-82]()

1. **Stage 1**: Scans each method for 3-int lookups [lib/dex-oracle/plugins/undexguard.rb:67](), 1-int lookups [lib/dex-oracle/plugins/undexguard.rb:68](), and simple byte decryptions [lib/dex-oracle/plugins/undexguard.rb:69](). These are aggregated into a batch request processed collectively via `Plugin.apply_batch` [lib/dex-oracle/plugins/undexguard.rb:74]().
2. **Stage 2**: Iterates over methods again to execute `decrypt_multi_bytes` [lib/dex-oracle/plugins/undexguard.rb:76-79](). Because multi-byte decryption stages depend sequentially on intermediate byte array outputs from prior calls, these cannot be batched simply and instead use iterative `driver.run` invocations [lib/dex-oracle/plugins/undexguard.rb:137-139]().

Sources: [lib/dex-oracle/plugins/undexguard.rb:62-82]()

## Key Functions and Methods

- `initialize(driver, smali_files, methods)` [lib/dex-oracle/plugins/undexguard.rb:55-60](): Initializes the plugin with the execution driver, target Smali files, and methods list.
- `process` [lib/dex-oracle/plugins/undexguard.rb:62-82](): Coordinates both stages of analysis and replacement.
- `lookup_strings_3int(method)` [lib/dex-oracle/plugins/undexguard.rb:86-99](): Scans for 3-integer string lookup patterns, registers optimization metrics [lib/dex-oracle/plugins/undexguard.rb:89](), and creates driver targets [lib/dex-oracle/plugins/undexguard.rb:91-93]().
- `lookup_strings_1int(method)` [lib/dex-oracle/plugins/undexguard.rb:101-114](): Scans for 1-integer string lookup patterns and builds corresponding targets [lib/dex-oracle/plugins/undexguard.rb:106-108]().
- `decrypt_bytes(method)` [lib/dex-oracle/plugins/undexguard.rb:116-129](): Parses string-to-byte-array decryption patterns and converts encrypted strings into byte array arguments for the driver [lib/dex-oracle/plugins/undexguard.rb:118-123]().
- `decrypt_multi_bytes(method)` [lib/dex-oracle/plugins/undexguard.rb:131-151](): Executes multi-stage decryption flows sequentially on the device via `Driver#run` [lib/dex-oracle/plugins/undexguard.rb:137-139](), parses resulting byte array representations [lib/dex-oracle/plugins/undexguard.rb:140-141](), and applies outputs [lib/dex-oracle/plugins/undexguard.rb:150]().
- `array_string_to_array(str)` [lib/dex-oracle/plugins/undexguard.rb:153-160](): Safely evaluates string representations of byte arrays returned by the device driver.

Sources: [lib/dex-oracle/plugins/undexguard.rb:55-161]()

## Code Entity Association

The following diagram illustrates how abstract Undexguard obfuscation techniques map to concrete code entities in `dex-oracle`.

```mermaid
flowchart TD
  subgraph "Natural Language Concepts"
    NL1[""3-Int String Lookup""]
    NL2[""Byte Array Decrypt""]
    NL3[""Multi-Byte Staged Decrypt""]
  end

  subgraph "Code Entity Space"
    CE1["Undexguard#lookup_strings_3int"]
    CE2["Undexguard#decrypt_bytes"]
    CE3["Undexguard#decrypt_multi_bytes"]
    RE1["STRING_LOOKUP_3INT"]
    RE2["BYTES_DECRYPT"]
    RE3["MULTI_BYTES_DECRYPT"]
    DRV["Driver#run / Driver#make_target"]
    MOD["Plugin.apply_batch / Plugin.apply_outputs"]
  end

  NL1 --> RE1 --> CE1 --> DRV
  NL2 --> RE2 --> CE2 --> DRV
  NL3 --> RE3 --> CE3 --> DRV
  CE1 --> MOD
  CE2 --> MOD
  CE3 --> MOD

  style NL1 fill:none,stroke:none
  style NL2 fill:none,stroke:none
  style NL3 fill:none,stroke:none
  style CE1 fill:none,stroke:none
  style CE2 fill:none,stroke:none
  style CE3 fill:none,stroke:none
  style RE1 fill:none,stroke:none
  style RE2 fill:none,stroke:none
  style RE3 fill:none,stroke:none
  style DRV fill:none,stroke:none
  style MOD fill:none,stroke:none
```
*(Diagram 2: Undexguard Concept-to-Code Mapping)*

Sources: [lib/dex-oracle/plugins/undexguard.rb:10-51,86-151](), [spec/dex-oracle/plugins/undexguard_spec.rb:14-67]()

---

# Page: Unreflector & String Decryptor Plugins

# Unreflector & String Decryptor Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/plugins/bitwise_antiskid.rb](lib/dex-oracle/plugins/bitwise_antiskid.rb)
- [lib/dex-oracle/plugins/string_decryptor.rb](lib/dex-oracle/plugins/string_decryptor.rb)
- [lib/dex-oracle/plugins/unreflector.rb](lib/dex-oracle/plugins/unreflector.rb)
- [spec/data/plugins/class_forname.smali](spec/data/plugins/class_forname.smali)
- [spec/data/plugins/clinit.smali](spec/data/plugins/clinit.smali)
- [spec/dex-oracle/plugins/string_decryptor_spec.rb](spec/dex-oracle/plugins/string_decryptor_spec.rb)
- [spec/dex-oracle/plugins/unreflector_spec.rb](spec/dex-oracle/plugins/unreflector_spec.rb)

</details>



## Purpose and Scope
This page details the implementation of the `Unreflector` and `StringDecryptor` plugins in `dex-oracle`. These plugins target two common obfuscation techniques in Android applications: dynamic Java reflection lookups (such as `Class.forName()`, field lookups, and method lookups) and custom string/byte decryption routines. By identifying these patterns in Smali bytecode, resolving them statically or via live device execution (`Driver`), and rewriting the instructions into direct operations (`const-class` or `const-string`), these plugins simplify decompiled code for analysis.

Sources: `lib/dex-oracle/plugins/unreflector.rb:4-62()`, `lib/dex-oracle/plugins/string_decryptor.rb:4-59()`

---

## 1. Unreflector Plugin (`Unreflector`)

The `Unreflector` class inherits from `Plugin` and removes reflection wrappers used to hide class references, method calls, and field accesses.

### Regex Patterns and Identifiers
`Unreflector` defines several regex constants using shared regex fragments from `CommonRegex`:
* `CLASS_FOR_NAME`: Matches `invoke-static` calls to `Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;` [lib/dex-oracle/plugins/unreflector.rb:10-10()].
* `CONST_CLASS_REGEX`: Combines a constant string loading instruction with `CLASS_FOR_NAME` and `move-result-object` [lib/dex-oracle/plugins/unreflector.rb:12-17()].
* `VIRTUAL_FIELD_LOOKUP` and `STATIC_FIELD_LOOKUP`: Match multi-step reflection sequences involving `Class->getField` and `Field->get` [lib/dex-oracle/plugins/unreflector.rb:19-43()].

### Processing Logic
The `#process` method iterates over provided methods, logging the operation and invoking `#lookup_classes` [lib/dex-oracle/plugins/unreflector.rb:54-62()]. Inside `#lookup_classes`:
1. The method body is scanned using `CONST_CLASS_REGEX` [lib/dex-oracle/plugins/unreflector.rb:69-69()].
2. Optimizations counters are incremented (`@optimizations[:class_lookups]`) [lib/dex-oracle/plugins/unreflector.rb:70-70()].
3. Targets are created using SHA-256 hashes of the original instruction block [lib/dex-oracle/plugins/unreflector.rb:71-72()].
4. Outputs are mapped directly to corresponding Smali class formats (e.g., converting `android.content.Intent` to `Landroid/content/Intent;`) [lib/dex-oracle/plugins/unreflector.rb:73-74()].
5. `Plugin.apply_outputs` replaces the reflection blocks using `CLASS_LOOKUP_MODIFIER`, which outputs `const-class out_reg, output` [lib/dex-oracle/plugins/unreflector.rb:45-45(), lib/dex-oracle/plugins/unreflector.rb:80-80()].

```mermaid
graph TD
    A["SmaliMethodBody"] --> B["Unreflector#process"]
    B --> C["Unreflector#lookup_classes"]
    C --> D["CONST_CLASS_REGEX Scan"]
    D --> E["Digest::SHA256.hexdigest"]
    E --> F["Plugin::apply_outputs"]
    F --> G["CLASS_LOOKUP_MODIFIER"]
    G --> H["const-class Instruction"]

    sub-system: "Code Entity Space"
    Unreflector --> B
    Unreflector --> C
    Unreflector --> CLASS_LOOKUP_MODIFIER
    CommonRegex --> D
    Plugin --> F
```
Sources: `lib/dex-oracle/plugins/unreflector.rb:4-82()`, `spec/dex-oracle/plugins/unreflector_spec.rb:3-29()`

---

## 2. String Decryptor Plugin (`StringDecryptor`)

The `StringDecryptor` plugin targets methods that take an encrypted string constant, pass it to a decryption helper method, and return the decrypted plaintext string.

### Regex Patterns and Modifiers
`StringDecryptor` utilizes a regex matching structure:
* `STRING_DECRYPT`: Captures a constant string loading instruction, an `invoke-static` call to a decryption method taking a `String` and returning a `String`, followed by a `move-result-object` [lib/dex-oracle/plugins/string_decryptor.rb:10-16()].
* `MODIFIER`: A lambda function that formats the decrypted output string back into a valid Smali `const-string` instruction, properly escaping characters [lib/dex-oracle/plugins/string_decryptor.rb:18-18()].

### Execution and Batching Flow
The `#process` method coordinates string decryption across target methods [lib/dex-oracle/plugins/string_decryptor.rb:27-41()]:
1. `#decrypt_strings` scans the method body for `STRING_DECRYPT` patterns [lib/dex-oracle/plugins/string_decryptor.rb:45-48()].
2. For each match, it instructs the driver to build an execution target via `@driver.make_target(class_name, method_signature, encrypted)` [lib/dex-oracle/plugins/string_decryptor.rb:50-52()].
3. Target contexts are aggregated per method [lib/dex-oracle/plugins/string_decryptor.rb:53-55()].
4. `Plugin.apply_batch` sends the targets to the device execution subsystem and applies the `MODIFIER` replacement on successful decryptions [lib/dex-oracle/plugins/string_decryptor.rb:38-38()].

```mermaid
graph TD
    A["SmaliMethodBody"] --> B["StringDecryptor#process"]
    B --> C["StringDecryptor#decrypt_strings"]
    C --> D["STRING_DECRYPT Scan"]
    D --> E["Driver#make_target"]
    E --> F["Plugin::apply_batch"]
    F --> G["MODIFIER Lambda"]
    G --> H["const-string Instruction"]

    sub-system: "Code Entity Space"
    StringDecryptor --> B
    StringDecryptor --> C
    StringDecryptor --> MODIFIER
    Driver --> E
    Plugin --> F
```
Sources: `lib/dex-oracle/plugins/string_decryptor.rb:4-59()`, `spec/dex-oracle/plugins/string_decryptor_spec.rb:3-36()`

---

# Page: Indexed Lookup & Bitwise Plugins

# Indexed Lookup & Bitwise Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/plugins/bitwise_antiskid.rb](lib/dex-oracle/plugins/bitwise_antiskid.rb)
- [lib/dex-oracle/plugins/indexed_class_lookup.rb](lib/dex-oracle/plugins/indexed_class_lookup.rb)
- [lib/dex-oracle/plugins/indexed_string_lookup.rb](lib/dex-oracle/plugins/indexed_string_lookup.rb)
- [lib/dex-oracle/plugins/string_decryptor.rb](lib/dex-oracle/plugins/string_decryptor.rb)

</details>



This page covers the implementation details, bytecode pattern matching, data flows, and transformation logic for `IndexedStringLookup`, `IndexedClassLookup`, and `BitwiseAntiSkid` plugins within `dex-oracle`.

---

## 1. Overview and Scope

Protecting Android applications often involves obfuscation schemes where strings or classes are not stored directly in bytecode pools, but rather retrieved via an integer index or decrypted using auxiliary bitwise routines. The plugins covered on this page identify these bytecode patterns in Smali, formulate invocation targets for live execution on an Android device/emulator via the Oracle driver, and replace the dynamic method calls with optimized bytecode equivalents (such as `const-string` or `const-class`).

Sources: 
- `lib/dex-oracle/plugins/indexed_string_lookup.rb:1-60`
- `lib/dex-oracle/plugins/indexed_class_lookup.rb:1-67`
- `lib/dex-oracle/plugins/bitwise_antiskid.rb:1-61`

---

## 2. Indexed String Lookup Plugin (`IndexedStringLookup`)

The `IndexedStringLookup` plugin targets obfuscation patterns where a string is retrieved from a data pool or array using an integer index `I` and a static helper method returning `Ljava/lang/String;`.

### Pattern & Implementation

The plugin scans Smali method bodies using `STRING_DECRYPT` (`lib/dex-oracle/plugins/indexed_string_lookup.rb:10-16`), which matches a constant number loading instruction followed by a static method invocation taking an integer argument, concluded by `move-result-object`.

```mermaid
graph TD
  A["Smali Method Body"] --> B["IndexedStringLookup::STRING_DECRYPT Regex Scan"]
  B --> C["Extract str_index, class_name, method_signature, out_reg"]
  C --> D["Driver.make_target(class_name, method_signature, str_index.to_i(16))"]
  D --> E["Batch Execution via Oracle Driver"]
  E --> F["MODIFIER: Replaces invoke with const-string out_reg, \"output\""]
```
*Figure: Data flow and execution path for `IndexedStringLookup`.*

Sources: `lib/dex-oracle/plugins/indexed_string_lookup.rb:10-41`

---

## 3. Indexed Class Lookup Plugin (`IndexedClassLookup`)

The `IndexedClassLookup` plugin (`lib/dex-oracle/plugins/indexed_class_lookup.rb:4`) functions similarly to string lookup, but resolves runtime `java.lang.Class` references via integer indices.

### Handling Labels and Filters

Obfuscated blocks often contain local Smali labels between the constant loading instruction and the invocation. `IndexedClassLookup` explicitly accounts for optional labels via `(?:\:[^\n]+\n\s*)?` (`lib/dex-oracle/plugins/indexed_class_lookup.rb:13`). 

Additionally, if the device execution returns `null` (indicating a failure or unresolved index), a `FILTER` lambda discards the optimization to avoid corrupting the bytecode (`lib/dex-oracle/plugins/indexed_class_lookup.rb:26`).

```mermaid
graph TD
  A["Smali Method Body"] --> B["IndexedClassLookup::CLASS_DECRYPT Regex Scan"]
  B --> C["Extract class_index & Optional Labels"]
  C --> D["Driver.make_target(class_name, method_signature, class_index.to_i(16))"]
  D --> E["Execute Target on Device"]
  E --> F{"FILTER: output == 'null'?"}
  F -- Yes --> G["Discard Optimization"]
  F -- No --> H["MODIFIER: Reconstruct Labels & Emit const-class"]
```
*Figure: Class lookup resolution and filtering workflow.*

Sources: `lib/dex-oracle/plugins/indexed_class_lookup.rb:10-49`

---

## 4. Bitwise Anti-Skid Plugin (`BitwiseAntiSkid`)

The `BitwiseAntiSkid` plugin (`lib/dex-oracle/plugins/bitwise_antiskid.rb:5`) handles specific anti-decompilation or custom encryption schemes (observed in samples such as `0e18bbf2a3539e5669be76ed4c468257ecfd3d36`) where string decryption requires both a string parameter and a numeric/bitwise parameter.

### Pattern Matching & Target Creation

The `STRING_DECRYPT` regex matches a constant string and a constant number loaded into registers, followed by a call to `->Go_Learn_Something(Ljava/lang/String;I)Ljava/lang/String;` (`lib/dex-oracle/plugins/bitwise_antiskid.rb:11-18`).

```mermaid
graph TD
  A["BitwiseAntiSkid::process"] --> B["Scan Method Body for STRING_DECRYPT"]
  B --> C["Capture encrypted string & number"]
  C --> D["driver.make_target(class_name, method_signature, encrypted, number.to_i(16))"]
  D --> E["Plugin.apply_batch"]
  E --> F["Replace invoke with const-string"]
```
*Figure: `BitwiseAntiSkid` plugin processing steps.*

Sources: `lib/dex-oracle/plugins/bitwise_antiskid.rb:11-60`

---

## 5. Summary of Modifiers and Regex Components

| Plugin Class | Target Method Signature Pattern | Input Parameters Passed to Driver | Replacement Smali Instruction |
| --- | --- | --- | --- |
| `IndexedStringLookup` | `*(I)Ljava/lang/String;` | `str_index.to_i(16)` | `const-string out_reg, "output"` |
| `IndexedClassLookup` | `*(I)Ljava/lang/Class;` | `class_index.to_i(16)` | `const-class out_reg, output` |
| `BitwiseAntiSkid` | `->Go_Learn_Something(Ljava/lang/String;I)Ljava/lang/String;` | `encrypted`, `number.to_i(16)` | `const-string out_reg, "output"` |

Sources: 
- `lib/dex-oracle/plugins/indexed_string_lookup.rb:10-19`
- `lib/dex-oracle/plugins/indexed_class_lookup.rb:10-24`
- `lib/dex-oracle/plugins/bitwise_antiskid.rb:11-21`

---

# Page: Device Execution Subsystem

# Device Execution Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver/src/main/java/org/cf/oracle/ClassNameUtils.java](driver/src/main/java/org/cf/oracle/ClassNameUtils.java)
- [driver/src/main/java/org/cf/oracle/Driver.java](driver/src/main/java/org/cf/oracle/Driver.java)
- [lib/dex-oracle/driver.rb](lib/dex-oracle/driver.rb)

</details>



## Purpose and Scope

The Device Execution Subsystem is responsible for bridging static analysis and live-device execution. It packages target DEX bytecode alongside a specialized Java driver (`org.cf.oracle.Driver`), pushes the resulting bundle to a connected Android device or emulator via ADB, and executes methods inside the Dalvik/ART runtime using `app_process`. This page provides a high-level overview of the execution pipeline, split into component-specific child pages.

---

## Architecture Overview

The subsystem coordinates between the Ruby host environment (`Driver`) and the Java payload executed on the Android device (`org.cf.oracle.Driver`). 

```mermaid
graph TD
  RubyDriver["Driver#run"] -->|install od.zip| Device["Android Device"]
  RubyDriver -->|push od-targets.json| Device
  Device -->|app_process| AppProcess["app_process"]
  AppProcess -->|executes| JavaDriver["org.cf.oracle.Driver#main"]
  JavaDriver -->|Method.invoke| Reflection["Method#invoke"]
  Reflection -->|Gson JSON| Output["od-output.json"]
  Output -->|adb pull| RubyDriver
```
*Sources: `lib/dex-oracle/driver.rb`, `driver/src/main/java/org/cf/oracle/Driver.java`*

---

## Sub-Topics and Child Pages

### 4.1 Ruby Driver (ADB Orchestration)

The Ruby `Driver` class manages communication with the target Android device via ADB commands [lib/dex-oracle/driver.rb:9-38](). It discovers writable device directories (such as `/data/local` or `/data/local/tmp`) [lib/dex-oracle/driver.rb:134-147](), merges the target DEX file with the driver DEX into a single `od.zip` archive using `dx` [lib/dex-oracle/driver.rb:40-68](), and executes methods or batch targets using `app_process` [lib/dex-oracle/driver.rb:70-107](). It also includes robust error handling, retries for segmentation faults [lib/dex-oracle/driver.rb:74-87,94-105](), and output caching.

For details, see [Ruby Driver (ADB Orchestration)](#4.1).

*Sources: `lib/dex-oracle/driver.rb`*

### 4.2 Java Driver (`org.cf.oracle`)

The Java driver component runs inside the Android runtime via `app_process` [driver/src/main/java/org/cf/oracle/Driver.java:94-155](). Its main entry point, `org.cf.oracle.Driver.main`, initializes environment spoofing [driver/src/main/java/org/cf/oracle/Driver.java:101-105](), parses execution targets [driver/src/main/java/org/cf/oracle/Driver.java:107-112](), and reflects upon target methods using `invokeMethod` [driver/src/main/java/org/cf/oracle/Driver.java:68-87](). It serializes return values via Gson with custom type adapters handled by `ClassNameUtils` [driver/src/main/java/org/cf/oracle/Driver.java:34-48,46-48](), writing results to `od-output.json` or exceptions to `od-exception.txt` [driver/src/main/java/org/cf/oracle/Driver.java:28-31,147-151]().

For details, see [Java Driver (org.cf.oracle)](#4.2).

*Sources: `driver/src/main/java/org/cf/oracle/Driver.java`, `driver/src/main/java/org/cf/oracle/ClassNameUtils.java`*

### 4.3 Invocation Targets & Batch Protocol

To optimize performance and minimize ADB overhead, `dex-oracle` supports batched execution of method targets. The Ruby `Driver` serializes method invocations—including class names, method signatures, and arguments—into a target format identified by SHA-256 hashes (`make_target`) [lib/dex-oracle/driver.rb:109-120](). These batches are transferred to the device via `od-targets.json` [lib/dex-oracle/driver.rb:124-132](), parsed on the device by `TargetParser`, and executed iteratively before returning a consolidated mapping of execution statuses and outputs [lib/dex-oracle/driver.rb:149-160]().

For details, see [Invocation Targets & Batch Protocol](#4.3).

*Sources: `lib/dex-oracle/driver.rb`, `driver/src/main/java/org/cf/oracle/Driver.java`*

### 4.4 Building the Driver DEX

The `driver/` directory contains a Gradle project responsible for compiling the Java driver sources into bytecode suitable for Android runtimes [driver/src/main/java/org/cf/oracle/Driver.java:1-156](). Build automation scripts and resource resolution helpers bundle the resulting `driver.dex` and dependency tools like `dx.jar` into the gem's resource path (`res/driver.dex`, `res/dx.jar`) so they are readily available during runtime installation [lib/dex-oracle/driver.rb:40-68]().

For details, see [Building the Driver DEX](#4.4).

*Sources: `lib/dex-oracle/driver.rb`, `driver/src/main/java/org/cf/oracle/Driver.java`*

---

## Component Integration Diagram

```mermaid
graph TD
  subgraph RubyHost["Ruby Orchestration Layer"]
    DriverClass["Driver"]
    ResourcesModule["Resources"]
  end

  subgraph DeviceTransport["ADB Transport & Storage"]
    DriverDir["/data/local/od.zip"]
    TargetsJson["/data/local/od-targets.json"]
    OutputJson["/data/local/od-output.json"]
  end

  subgraph JavaPayload["Java Execution Layer"]
    MainClass["org.cf.oracle.Driver"]
    Parser["org.cf.oracle.options.TargetParser"]
    NameUtils["org.cf.oracle.ClassNameUtils"]
  end

  DriverClass -->|install| ResourcesModule
  ResourcesModule -->|pushes zip| DriverDir
  DriverClass -->|push batch| TargetsJson
  TargetsJson -->|read by| Parser
  MainClass -->|invokes| Parser
  MainClass -->|uses| NameUtils
  MainClass -->|writes| OutputJson
  OutputJson -->|pull batch| DriverClass
```
*Sources: `lib/dex-oracle/driver.rb`, `driver/src/main/java/org/cf/oracle/Driver.java`, `driver/src/main/java/org/cf/oracle/ClassNameUtils.java`*

---

# Page: Ruby Driver (ADB Orchestration)

# Ruby Driver (ADB Orchestration)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/driver.rb](lib/dex-oracle/driver.rb)
- [spec/dex-oracle/driver_spec.rb](spec/dex-oracle/driver_spec.rb)

</details>



The Ruby Driver subsystem is responsible for orchestrating live-device execution via Android Debug Bridge (`adb`). It discovers writable directories on the device, merges target DEX files with the driver DEX into an `od.zip` package, invokes the Java driver via `app_process`, handles retries on segmentation faults or timeouts, and translates Ruby arguments into format-appropriate representations for execution.

Sources: `[lib/dex-oracle/driver.rb:1-284]()`, `[spec/dex-oracle/driver_spec.rb:1-81]()`

---

## Driver Initialization & Directory Discovery

The `Driver` class initializes by setting up device identifiers, timeouts, and locating a writable directory on the target Android system `[lib/dex-oracle/driver.rb:23-38]()`. 

When `Driver#initialize` is called, it executes `get_driver_dir` to test potential sandbox paths `[lib/dex-oracle/driver.rb:29]`. It sequentially inspects `/data/local` and `/data/local/tmp` by executing `adb shell ls` commands to verify write and execution permissions `[lib/dex-oracle/driver.rb:134-147]`. If neither directory is accessible, an error is logged and the program exits `[lib/dex-oracle/driver.rb:30-33]`.

```mermaid
graph TD
    A["Driver#initialize"] --> B["Driver#get_driver_dir"]
    B --> C["adb shell ls /data/local"]
    C --> D{"Writable?"}
    D -- Yes --> E["Use /data/local"]
    D -- No --> F["adb shell ls /data/local/tmp"]
    F --> G{"Writable?"}
    G -- Yes --> H["Use /data/local/tmp"]
    G -- No --> I["Exit -1"]
    E --> J["Build @cmd_stub"]
    H --> J
```

Sources: `[lib/dex-oracle/driver.rb:23-38]`, `[lib/dex-oracle/driver.rb:134-147]()`

---

## DEX Installation & Merging (`od.zip`)

To execute methods inside an input DEX file on a live Android runtime without full APK repackaging, dex-oracle merges the target DEX with a pre-built driver DEX (`org.cf.oracle.Driver`) [lib/dex-oracle/driver.rb:40-68]().

The `Driver#install(dex)` method performs the following steps:
1. Verifies that the host system has `java` available via `Utility.which('java')` [lib/dex-oracle/driver.rb:41-43]().
2. Ensures `Resources.dx` and `Resources.driver_dex` exist on the host filesystem `[lib/dex-oracle/driver.rb:47-48]().
3. Creates a temporary zip file (`Tempfile`) and calls `Utility.create_zip` to bundle `classes.dex` (containing `Resources.driver_dex`) and `classes2.dex` (containing the input `dex`) [lib/dex-oracle/driver.rb:53-60](). Starting from Android 5.0, runtime environments automatically load all numbered `classesN.dex` files from an archive `[lib/dex-oracle/driver.rb:59]`.
4. Pushes the resulting archive to the device as `${driver_dir}/od.zip` using `adb push` [lib/dex-oracle/driver.rb:61]().

```mermaid
graph TD
    A["Driver#install(dex)"] --> B["Utility.which('java')"]
    B --> C["Validate Resources.dx & driver_dex"]
    C --> D["Tempfile.new('oracle-driver')"]
    D --> E["Utility.create_zip"]
    E --> F["classes.dex = driver_dex"]
    E --> G["classes2.dex = target dex"]
    F --> H["adb push to @driver_dir/od.zip"]
    G --> H
```

Sources: `[lib/dex-oracle/driver.rb:40-68]()`, `[spec/dex-oracle/driver_spec.rb:1-81]()`

---

## Method Execution, Batching, and Retries

The driver supports both single method execution (`Driver#run`) and batched executions (`Driver#run_batch`) [lib/dex-oracle/driver.rb:70-107](). Because excessive `app_process` invocations can occasionally trigger segmentation faults on emulators, robustness mechanisms including automatic retries and exponential delays are built into the execution loops [lib/dex-oracle/driver.rb:78-87]().

### Single Execution (`Driver#run`)
`Driver#run` instantiates a `SmaliMethod`, builds the command string via `build_command`, and executes it through `drive` with a retry limit of 3 attempts [lib/dex-oracle/driver.rb:70-90]().

### Batch Execution (`Driver#run_batch`)
`Driver#run_batch` processes collections of invocation targets:
1. `push_batch_targets(batch)` serializes the batch array to JSON and pushes it to `${driver_dir}/od-targets.json` [lib/dex-oracle/driver.rb:124-132]().
2. Executes `app_process` referencing the target file: `@cmd_stub @#{@driver_dir}/od-targets.json` [lib/dex-oracle/driver.rb:96](). Retries up to 3 times if a segmentation fault occurs [lib/dex-oracle/driver.rb:97-105]().
3. `pull_batch_outputs` retrieves `${driver_dir}/od-output.json`, parses the results, cleans up string formatting anomalies, and deletes the remote output file [lib/dex-oracle/driver.rb:149-160]().

```mermaid
graph TD
    A["Driver#run_batch(batch)"] --> B["push_batch_targets"]
    B --> C["adb push od-targets.json"]
    C --> D["drive(app_process @od-targets.json)"]
    D --> E{"Segfault or Error?"}
    E -- Yes, retries <= 3 --> F["Sleep 5s & Retry"]
    F --> D
    E -- Success --> G["pull_batch_outputs"]
    G --> H["JSON.parse od-output.json"]
    H --> I["Return outputs Hash"]
```

Sources: `[lib/dex-oracle/driver.rb:70-160]`, `[spec/dex-oracle/driver_spec.rb:33-48]()`

---

## Argument Translation & Target Generation

When constructing targets for batch processing or building CLI strings for single invocations, parameters must be translated from Ruby/Smali types into formats consumable by the Java driver (`org.cf.oracle.Driver`) [lib/dex-oracle/driver.rb:109-120]().

`Driver#make_target(class_name, signature, *args)` utilizes `SmaliMethod` to parse method metadata, maps arguments using `build_arguments`, and computes a SHA-256 hex digest identifier (`:id`) used to map individual inputs back to their corresponding outputs [lib/dex-oracle/driver.rb:109-120]():

```ruby
target = {
  className: method.class.tr('/', '.'),
  methodName: method.name,
  arguments: build_arguments(method.parameters, args)
}
target[:id] = Digest::SHA256.hexdigest(target.to_json)
```
[lib/dex-oracle/driver.rb:111-118]()

Sources: `[lib/dex-oracle/driver.rb:109-120]`, `[spec/dex-oracle/driver_spec.rb:25-31]()`

---

# Page: Java Driver (org.cf.oracle)

# Java Driver (org.cf.oracle)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver/src/main/java/org/cf/oracle/ClassNameUtils.java](driver/src/main/java/org/cf/oracle/ClassNameUtils.java)
- [driver/src/main/java/org/cf/oracle/Driver.java](driver/src/main/java/org/cf/oracle/Driver.java)
- [driver/src/main/java/org/cf/oracle/FileUtils.java](driver/src/main/java/org/cf/oracle/FileUtils.java)
- [driver/src/main/java/org/cf/oracle/StackSpoofer.java](driver/src/main/java/org/cf/oracle/StackSpoofer.java)

</details>



The Java Driver (`org.cf.oracle`) is the component packaged into `od.zip` and executed inside the Android Dalvik or ART virtual machine via `app_process`. It receives invocation targets generated by the Ruby orchestration layer, executes the target methods via reflection, handles argument and return type serialization using `Gson`, manages stack spoofing configuration, and writes out structured results (`od-output.json` or `od-exception.txt`).

---

## 4.1 `Driver.main` & Execution Flow

The entry point for the Java driver is `Driver.main(String[] args)` [driver/src/main/java/org/cf/oracle/Driver.java:94-155](). It supports two execution modes: single-method invocation via command-line arguments and batch execution via a JSON file target list prefixed with `@`.

```mermaid
graph TD
    Start(["Driver.main(String[] args)"]) --> InitStack["StackSpoofer.init()"]
    InitStack --> ParseTargets["TargetParser.parse(args, GSON)"]
    ParseTargets --> CheckMultiple{"multipleTargets?"}
    
    CheckMultiple -- "No" --> SingleInvoke["invokeMethod(target.getMethod(), target.getArguments())"]
    SingleInvoke --> PrintSingle["System.out.println(OUTPUT_HEADER + output)"]
    
    CheckMultiple -- "Yes" --> BatchLoop["Loop over targets"]
    BatchLoop --> TryInvoke["invokeMethod(...)"]
    TryInvoke -- "Success" --> StatusSuccess["status = success"]
    TryInvoke -- "Failure" --> StatusFail["status = failure"]
    StatusSuccess --> StoreMap["idToOutput.put(target.getId(), status, output)"]
    StatusFail --> StoreMap
    StoreMap --> WriteJson["FileUtils.writeFile(OUTPUT_FILE, json)"]
    WriteJson --> PrintBatch["System.out.println(OUTPUT_HEADER + success)"]
    
    SingleInvoke -- "Exception" --> Die["die(msg, exception)"]
    TryInvoke -- "Exception" --> Die
    Die --> WriteExc["Write od-exception.txt & System.exit(-1)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### Execution Steps
1. **Usage Validation**: If insufficient arguments are supplied, `showUsage()` prints usage instructions and exits [driver/src/main/java/org/cf/oracle/Driver.java:89-99]().
2. **Stack Spoofer Initialization**: Calls `StackSpoofer.init()` to configure mock stack traces [driver/src/main/java/org/cf/oracle/Driver.java:101-105]().
3. **Target Parsing**: Invokes `TargetParser.parse(args, GSON)` to ingest single or batch invocation definitions [driver/src/main/java/org/cf/oracle/Driver.java:107-112]().
4. **Execution & Output**:
   - **Single Target**: Executes the method directly and prints the serialized output to `stdout` prefixed with `===ORACLE DRIVER OUTPUT===` [driver/src/main/java/org/cf/oracle/Driver.java:114-125]().
   - **Batch Targets**: Iterates over all targets, catches execution/parsing exceptions per target, aggregates results into a `Map<String, String[]>`, and writes the map to `od-output.json` [driver/src/main/java/org/cf/oracle/Driver.java:126-154]().
5. **Error Handling (`die`)**: Unhandled top-level exceptions or file write errors invoke `die(String msg, Exception exception)`, which dumps stack traces to `od-exception.txt` and exits with code `-1` [driver/src/main/java/org/cf/oracle/Driver.java:50-66]().

Sources:
- `driver/src/main/java/org/cf/oracle/Driver.java:50-155`

---

## 4.2 Method Invocation & Gson Serialization

Method execution relies heavily on Java reflection. The `invokeMethod` function adjusts accessibility, invokes the static or instance method, and serializes the return value [driver/src/main/java/org/cf/oracle/Driver.java:68-87]().

```mermaid
graph TD
    Invoke["invokeMethod(Method method, Object[] arguments)"] --> SetAccess["method.setAccessible(true)"]
    SetAccess --> ReflectInvoke["method.invoke(null, arguments)"]
    ReflectInvoke --> CheckVoid{"returnClass.getName() == Ljava.lang.Void;"}
    
    CheckVoid -- "Yes" --> ReturnNull["return null"]
    CheckVoid -- "No" --> TryCast["GSON.toJson(returnClass.cast(returnObject))"]
    
    TryCast -- "Cast Exception" --> Fallback["GSON.toJson(returnObject)"]
    TryCast -- "Success" --> ReturnJson["return output"]
    Fallback --> ReturnJson

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### Gson Configuration (`buildGson`)
`Driver` instantiates a static `Gson` instance via `buildGson()` [driver/src/main/java/org/cf/oracle/Driver.java:34-48](). It registers a custom `JsonSerializer<Class>` that translates Java `Class` instances into internal Dalvik descriptor strings using `ClassNameUtils.toInternal()` [driver/src/main/java/org/cf/oracle/Driver.java:36-43, driver/src/main/java/org/cf/oracle/ClassNameUtils.java:46-48](). HTML escaping is explicitly disabled [driver/src/main/java/org/cf/oracle/Driver.java:45]().

Sources:
- `driver/src/main/java/org/cf/oracle/Driver.java:34-87`
- `driver/src/main/java/org/cf/oracle/ClassNameUtils.java:46-48`

---

## 4.3 Class Name & File Utilities

The driver includes helper utility classes to manage string representations of Java types and file persistence.

### `ClassNameUtils`
`ClassNameUtils` bridges binary class names, primitive descriptors, and internal Dalvik type signatures [driver/src/main/java/org/cf/oracle/ClassNameUtils.java:17-84](). 
- **Primitive Mapping**: Maintains bidirectional maps between primitive bytecode characters (`I`, `S`, `J`, `B`, `D`, `F`, `Z`, `C`, `V`) and their binary class names (`int.class.getName()`, etc.) [driver/src/main/java/org/cf/oracle/ClassNameUtils.java:22-44]().
- **Conversion**: `toInternal(Class<?> klazz)` and `binaryToInternal(String binaryName)` convert standard Java class names into internal format (e.g., `Ljava/lang/String;` or `[I`) [driver/src/main/java/org/cf/oracle/ClassNameUtils.java:46-84]().

### `FileUtils`
`FileUtils` provides standard UTF-8 text file operations for reading configuration/target files and writing output artifacts [driver/src/main/java/org/cf/oracle/FileUtils.java:11-34]().
- `readFile(String fileName)`: Reads an entire file into a `String` line-by-line using a `BufferedReader` [driver/src/main/java/org/cf/oracle/FileUtils.java:13-26]().
- `writeFile(String fileName, String contents)`: Writes content using a UTF-8 `PrintWriter` [driver/src/main/java/org/cf/oracle/FileUtils.java:28-33]().

Sources:
- `driver/src/main/java/org/cf/oracle/ClassNameUtils.java:17-84`
- `driver/src/main/java/org/cf/oracle/FileUtils.java:11-34`

---

## 4.4 Stack Spoofing

When executing obfuscated methods that inspect stack traces (e.g., anti-debugging or license checks looking for specific caller classes), `StackSpoofer` can spoof the runtime call stack [driver/src/main/java/org/cf/oracle/StackSpoofer.java:10-42]().

- **Initialization**: `StackSpoofer.init()` reads a configuration file named `stackspoof.cfg` from the working directory [driver/src/main/java/org/cf/oracle/StackSpoofer.java:18-20]().
- **Configuration Format**: Lines starting with `//` or `#` are treated as comments. Active lines define stack elements in the format: `<declaring class> <method name> <filename> <line number>` [driver/src/main/java/org/cf/oracle/StackSpoofer.java:27-33]().
- **Retrieval**: `getStackTrace()` returns the parsed array of `StackTraceElement` instances [driver/src/main/java/org/cf/oracle/StackSpoofer.java:38-40]().

Sources:
- `driver/src/main/java/org/cf/oracle/StackSpoofer.java:10-42`

---

## 4.5 Output Artifacts

The Java driver communicates execution outcomes back to the host environment through two primary files written to the current working directory on the device (`/data/local`):

1. **`od-output.json`**: Generated during batch runs. It contains a JSON-serialized map associating each target ID with an array containing its execution status (`success` or `failure`) and its return value or error message [driver/src/main/java/org/cf/oracle/Driver.java:127-151]().
2. **`od-exception.txt`**: Generated when unhandled exceptions occur during initialization, target parsing, or execution. It logs the error message, exception class, and complete stack trace before terminating via `System.exit(-1)` [driver/src/main/java/org/cf/oracle/Driver.java:50-66]().

Sources:
- `driver/src/main/java/org/cf/oracle/Driver.java:28-31, 50-66, 127-151`

---

# Page: Invocation Targets & Batch Protocol

# Invocation Targets & Batch Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver/src/main/java/org/cf/oracle/options/InvocationTarget.java](driver/src/main/java/org/cf/oracle/options/InvocationTarget.java)
- [driver/src/main/java/org/cf/oracle/options/TargetParser.java](driver/src/main/java/org/cf/oracle/options/TargetParser.java)
- [lib/dex-oracle/driver.rb](lib/dex-oracle/driver.rb)
- [lib/dex-oracle/logging.rb](lib/dex-oracle/logging.rb)

</details>



## Purpose and Scope

This section details the communication protocol and data structures used between the Ruby host environment and the Android device runtime (`org.cf.oracle.Driver`). Specifically, it covers the target hash format generated in Ruby, the SHA-256 identifier calculation, the Java-side `TargetParser` and `InvocationTarget` classes, batch file coordination via `od-targets.json`, and the centralized logging infrastructure.

---

## Target Hash Format and SHA-256 Identification

When methods are queued for execution, the Ruby driver constructs target descriptions containing the target class, method name, and arguments [lib/dex-oracle/driver.rb:109-120](). Each target is assigned a unique identifier calculated via SHA-256 over its JSON representation [lib/dex-oracle/driver.rb:116-117]().

```json
{
  "className": "com.example.app.Decryptor",
  "methodName": "decrypt",
  "arguments": [
    "I:1",
    "[B:\"AQIDBA==\""
  ],
  "id": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}
```

### Key Components
- **`className`**: Fully qualified Java class name using dot notation (converted from Smali slash notation) [lib/dex-oracle/driver.rb:112]().
- **`methodName`**: Target method name [lib/dex-oracle/driver.rb:113]().
- **`arguments`**: Array of string arguments prefixed with their type descriptor (e.g., `I:` for integers, `[B:` for byte arrays) [lib/dex-oracle/driver.rb:114]().
- **`id`**: Hexadecimal SHA-256 hash string generated from the JSON payload to map batch outputs back to their originating requests [lib/dex-oracle/driver.rb:116-117]().

Sources: [lib/dex-oracle/driver.rb:109-120]()

---

## Java Parsing Layer: `TargetParser` & `InvocationTarget`

On the Android device, `org.cf.oracle.options.TargetParser` processes execution requests, parsing batch inputs from `od-targets.json` or single CLI arguments [driver/src/main/java/org/cf/oracle/options/TargetParser.java:108-125]().

### Data Flow Diagram

```mermaid
graph TD
    A["RubyHost"] -->|Writes| B["od-targets.json"]
    B -->|Pushed via ADB| C["TargetParser.loadTargetsFromFile"]
    C -->|Instantiates| D["InvocationTarget"]
    D -->|Calls parseTarget| E["TargetParser.parseTarget"]
    E -->|Resolves Types| F["TargetParser.smaliToJavaClass"]
    E -->|Reflective Lookup| G["Class.getDeclaredMethod"]
    G -->|Stores Method/Args| D
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```

### `TargetParser` Implementation Details
- **Type Mapping**: Smali type descriptors (`I`, `Z`, `B`, `S`, `J`, `C`, `F`, `D`, `V`) are mapped to their respective Java `Class` primitives or resolved via `Class.forName()` [driver/src/main/java/org/cf/oracle/options/TargetParser.java:84-106]().
- **String Normalization**: String arguments are deserialized into byte arrays and normalized to prevent escaping issues across Ruby, bash, ADB shell, and the JVM [driver/src/main/java/org/cf/oracle/options/TargetParser.java:38-46]().
- **Exception Isolation**: `TargetParser.parseTargetExceptionally()` catches reflection and initialization errors (`ClassNotFoundException`, `NoSuchMethodException`, `ExceptionInInitializerError`), storing exceptions within the `InvocationTarget` instance rather than aborting the entire batch [driver/src/main/java/org/cf/oracle/options/TargetParser.java:19-25]() [driver/src/main/java/org/cf/oracle/options/InvocationTarget.java:16]().

Sources: [driver/src/main/java/org/cf/oracle/options/TargetParser.java:1-127](), [driver/src/main/java/org/cf/oracle/options/InvocationTarget.java:1-91]()

---

## Batch Protocol & `od-targets.json` Lifecycle

To optimize execution performance and bypass frequent `app_process` startup overhead, `dex-oracle` batches targets into a JSON file [lib/dex-oracle/driver.rb:92-107]().

### Batch Execution Sequence

```mermaid
sequenceDiagram
    autonumber
    participant RubyDriver as "Driver (Ruby)"
    participant ADB as "ADB Bridge"
    participant DeviceDir as "Driver Directory (/data/local/tmp)"
    participant JavaDriver as "org.cf.oracle.Driver"

    RubyDriver->>RubyDriver: "make_target(...) -> batch array"
    RubyDriver->>ADB: "push od-targets.json"
    ADB->>DeviceDir: "Store od-targets.json"
    RubyDriver->>ADB: "shell app_process ... @od-targets.json"
    ADB->>JavaDriver: "Execute main with @od-targets.json arg"
    JavaDriver->>DeviceDir: "Read od-targets.json & parse targets"
    JavaDriver->>JavaDriver: "Reflective execution loop"
    JavaDriver->>DeviceDir: "Write od-output.json"
    RubyDriver->>ADB: "pull od-output.json"
    ADB->>RubyDriver: "Return JSON results"
    RubyDriver->>DeviceDir: "shell rm od-output.json"
```

### Batch File Steps
1. **Target Serialization**: `Driver#push_batch_targets` creates a temporary JSON file containing an array of invocation targets and pushes it to the device directory as `od-targets.json` [lib/dex-oracle/driver.rb:124-132]().
2. **Driver Execution**: The Ruby driver invokes `app_process` pointing to the entrypoint class with the argument `@/data/local/tmp/od-targets.json` [lib/dex-oracle/driver.rb:96]().
3. **Result Extraction**: `Driver#pull_batch_outputs` retrieves `od-output.json`, strips unnecessary quote escaping from string returns, and cleans up temporary remote artifacts [lib/dex-oracle/driver.rb:149-160]().

Sources: [lib/dex-oracle/driver.rb:92-160]()

---

## Logging Module

The logging module provides unified log formatting across all Ruby components, implementing a mixin pattern for classes like `Driver` [lib/dex-oracle/logging.rb:1-32]().

### Logging Configuration
- **Output Stream**: Defaults to `$stdout` using standard Ruby `Logger` [lib/dex-oracle/logging.rb:7]().
- **Severity Level**: Defaults to `Logger::WARN` [lib/dex-oracle/logging.rb:8]().
- **Format**: Timestamps and log levels are formatted uniformly:
  ```
  [SEVERITY] YYYY-MM-DD HH:MM:SS: Message
  ```
  [lib/dex-oracle/logging.rb:9-11]()

Sources: [lib/dex-oracle/logging.rb:1-32]()

---

# Page: Building the Driver DEX

# Building the Disaster/Driver DEX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver/build.gradle](driver/build.gradle)
- [lib/dex-oracle/resources.rb](lib/dex-oracle/resources.rb)
- [lib/dex-oracle/version.rb](lib/dex-oracle/version.rb)
- [res/driver.dex](res/driver.dex)
- [res/dx.jar](res/dx.jar)
- [update_driver](update_driver)

</details>



## Purpose and Scope
This section covers the compilation, packaging, and resolution of the Java driver component (`org.cf.driver`) into a Dalvik executable (`driver.dex`) that runs on target Android devices. It details the Gradle build configuration (`driver/build.gradle`), the shell build automation script (`update_driver`), and how these assets are resolved at runtime via `Resources` (`lib/dex-oracle/resources.rb`).

---

## Gradle Build Configuration (`driver/build.gradle`)

The Java driver codebase is configured via `driver/build.gradle`. It targets Java 1.7 compatibility and packages the application alongside its dependencies into a standalone fat JAR.

Key aspects of `driver/build.gradle`:
- **Main Class & Version**: Configures the project version as `1.1.0` [driver/build.gradle:1-2]() and sets `mainClassName` to `org.cf.driver.OracleDriver` [driver/build.gradle:6]().
- **Dependencies**: Relies on `com.google.code.gson:gson:2.8.2` for JSON serialization/deserialization of invocation targets and execution results [driver/build.gradle:12-13]().
- **Compiler Flags**: Enforces strict compiler checks by appending `-Xlint:unchecked` and `-Xlint:deprecation` [driver/build.gradle:17-21]().
- **`fatJar` Task**: Assembles compilation outputs and uncompressed dependency archives into a single JAR, and uses an Ant task to create a convenient symlink `driver.jar` pointing to the archive path on non-Windows platforms [driver/build.gradle:34-48]().
- **Gradle Wrapper**: Pins the Gradle wrapper version to `2.7` [driver/build.gradle:50-52]().

### Build Pipeline Architecture

```mermaid
graph TD
  sub52["driver/build.gradle"] -->|setsVersion| V["1.1.0"]
  sub52 -->|setsMainClass| MC["org.cf.driver.OracleDriver"]
  sub52 -->|definesTask| FJ["fatJar task"]
  sub52 -->|definesWrapper| GW["Gradle Wrapper v2.7"]
  FJ -->|bundlesDependency| GSON["com.google.code.gson:gson:2.8.2"]
```

**Sources:** `driver/build.gradle:1-52`

---

## The `update_driver` Automation Script

The root-level script `update_driver` automates the process of compiling the Java driver sources and translating the resulting JVM bytecode into an Android-compatible DEX file.

The script executes the following workflow:
1. Changes directory into `driver/` [update_driver:3]().
2. Invokes the Gradle wrapper to clean and build the fat JAR (`./gradlew clean fatjar`) [update_driver:5-6]().
3. Runs the Android SDK `dx` tool to convert the compiled JAR into a DEX file with jumbo string support enabled, writing the output directly to `res/driver.dex` [update_driver:8-9]().

```mermaid
graph TD
  UD["update_driver"] -->|cd driver| GW["./gradlew clean fatjar"]
  GW -->|builds| JAR["build/libs/driver.jar"]
  JAR -->|dx --dex --force-jumbo| DEX["res/driver.dex"]
```

**Sources:** `update_driver:1-11`

---

## Resource Resolution (`lib/dex-oracle/resources.rb`)

At runtime, `dex-oracle` interacts with bundled binaries through the `Resources` class located in `lib/dex-oracle/resources.rb`. This class defines absolute paths pointing to the `res/` directory relative to its source location.

Key methods provided by `Resources`:
- `Resources.dx`: Resolves the path to the bundled `dx.jar` resource (`res/dx.jar`) [lib/dex-oracle/resources.rb:8-10]().
- `Resources.driver_dex`: Resolves the path to the compiled Dalvik executable (`res/driver.dex`) [lib/dex-oracle/resources.rb:12-14]().

### Runtime Resource Resolution Flow

```mermaid
graph TD
  RB["Resources class\nlib/dex-oracle/resources.rb"] -->|defines PATH| RES["res/ directory"]
  RES -->|Resources.dx| DX["res/dx.jar"]
  RES -->|Resources.driver_dex| DD["res/driver.dex"]
```

**Sources:** `lib/dex-oracle/resources.rb:1-15`

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ruby-version](.ruby-version)
- [.travis.yml](.travis.yml)
- [Gemfile](Gemfile)
- [spec/spec_helper.rb](spec/spec_helper.rb)

</details>



The development and testing subsystem manages code verification, test execution, dependency management, static analysis, and continuous integration for `dex-oracle`. It relies on RSpec as the testing framework, FakeFS for isolated filesystem testing, SimpleCov for coverage tracking, RuboCop for linting, and Travis CI for automated validation [.travis.yml:1-23, Gemfile:1-10, spec/spec_helper.rb:1-13].

For detailed information on individual sub-topics, refer to the child pages:
- [Test Suite & Fixtures](#5.1) — Detailed layout of RSpec files, `spec/spec_helper.rb` configurations, FakeFS mocking strategies, and test fixtures.
- [CI, Linting, and Release](#5.2) — Travis CI pipeline configuration, Ruby version pinning, Code Climate integration, RuboCop rules, and release mechanics.

---

## Architecture & Tooling Overview

The development environment is structured around standard Ruby ecosystem tools managed via Bundler and specified in the `Gemfile` [Gemfile:1-10]. Testing infrastructure is initialized through `spec/spec_helper.rb`, which configures test coverage reporting and loads library files [spec/spec_helper.rb:1-13]. Continuous integration runs on Travis CI, executing dependency setup, test suites, and coverage reporting [.travis.yml:1-23].

Diagram: CI and Testing Pipeline
```mermaid
graph TD
    A["TravisCI [.travis.yml]"] --> B["EnvironmentSetup [.ruby-version]"]
    B --> C["DependencyFetch [.travis.yml:11-18]"]
    C --> D["TestExecution [bundle exec rspec]"]
    D --> E["CodeCoverage [SimpleCov]"]
    D --> F["CodeClimate [cc-test-reporter]"]
    
    subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
    end
```
Sources: [.travis.yml:1-22](), [Gemfile:1-9](), [spec/spec_helper.rb:1-13](), [.ruby-version:1]()

---

## Sub-Topics and Child Pages

### Test Suite & Fixtures
The testing framework uses RSpec for behavior-driven testing. Test files are isolated using `fakefs/safe` to prevent unintended modification of the host filesystem during tests [Gemfile:4-8]. Code coverage is measured via `SimpleCov` initialized at the entry of `spec/spec_helper.rb` [spec/spec_helper.rb:1-2]. 

For comprehensive details on test structure, mock files, and binary fixtures, see [Test Suite & Fixtures](#5.1).

Sources: [Gemfile:1-9](), [spec/spec_helper.rb:1-13]()

### CI, Linting, and Release
Continuous integration is defined in `.travis.yml`, which pins the Ruby runtime to version `2.5.3` (matching `.ruby-version`) [.travis.yml:4-6, .ruby-version:1-2]. The pipeline fetches required external dependencies such as `smali` and `baksmali` jars, executes the test suite, and uploads reports to Code Climate [.travis.yml:8-22]. Static analysis and code formatting standards are enforced using `rubocop` [Gemfile:4-5].

For full configuration specifics, build pipelines, and release workflows, see [CI, Linting, and Release](#5.2).

Sources: [.travis.yml:1-22](), [Gemfile:1-9](), [.ruby-version:1]()

---

# Page: Test Suite & Fixtures

# Test Suite & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.rspec](.rspec)
- [Gemfile](Gemfile)
- [spec/data/helloworld.apk](spec/data/helloworld.apk)
- [spec/data/helloworld.dex](spec/data/helloworld.dex)
- [spec/data/plugins/string_lookup.smali](spec/data/plugins/string_lookup.smali)
- [spec/dex-oracle/plugins/indexed_string_lookup_spec.rb](spec/dex-oracle/plugins/indexed_string_lookup_spec.rb)
- [spec/spec_helper.rb](spec/spec_helper.rb)

</details>



## Purpose & Scope
This page details the RSpec testing architecture of `dex-oracle`, including test framework configuration (`spec_helper.rb`), runtime dependency mocking via `fakefs`, and the static binary/smali test fixtures residing under `spec/data/`. It explains how unit and plugin specs isolate components using test doubles and sample bytecode.

Sources: `Gemfile:4-9`, `spec/spec_helper.rb:1-13`, `.rspec:1-3`

---

## RSpec Layout & Configuration

The test suite is driven by RSpec, configured via `.rspec` and `spec/spec_helper.rb`. 

### `.rspec` Options
The root `.rspec` file standardizes test output formatting and enables ANSI coloring:
- `--color` enables colored terminal output [.rspec:1]()
- `--format documentation` prints detailed test descriptions [.rspec:2]()

Sources: `.rspec:1-3`

### `spec_helper.rb` Initialization
`spec/spec_helper.rb` bootstraps the test environment by initializing `SimpleCov` for code coverage tracking, setting up Bundler, and eagerly requiring all library files (excluding `version.rb`) and support modules [spec/spec_helper.rb:1-8]().

```mermaid
graph TD
    A["spec/spec_helper.rb"] --> B["SimpleCov.start"]
    A --> C["Bundler.setup"]
    A --> D["Require lib/**/*.rb (except version.rb)"]
    A --> E["Require spec/support/**/*.rb"]
    A --> F["Require rspec/its"]
    A --> G["RSpec.configure"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
    style G fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: RSpec boot sequence and initialization flow.*

Sources: `spec/spec_helper.rb:1-13`

---

## FakeFS & Dependencies

The `Gemfile` groups development and testing dependencies, notably `fakefs` (required as `fakefs/safe`), `rspec`, `rubocop`, and `codeclimate-test-reporter` [Gemfile:4-9](). 

`fakefs` is utilized across file-system-heavy specs to mock disk operations without interacting with the host filesystem, protecting tests from side effects during disassembly, recompilation, and temporary file management.

Sources: `Gemfile:1-10`, `spec/spec_helper.rb:1-13`

---

## Plugin Specs & Fixture Integration

Plugin tests verify that bytecode patterns match expected regexes, trigger correct driver target generation, and substitute optimized instructions. 

### Example: `IndexedStringLookup` Spec
The `IndexedStringLookup` spec (`spec/dex-oracle/plugins/indexed_string_lookup_spec.rb`) sets up a test double for the `Driver`, loads a smali fixture (`spec/data/plugins/string_lookup.smali`), and evaluates pattern detection [spec/dex-oracle/plugins/indexed_string_lookup_spec.rb:3-23]().

```mermaid
graph TD
    A["IndexedStringLookupSpec"] --> B["SmaliFile.new(file_path)"]
    B --> C["SmaliFile#methods"]
    A --> D["IndexedStringLookup.new(driver, smali_files, methods)"]
    D --> E["IndexedStringLookup#process"]
    E --> F["Driver#make_target"]
    E --> G["Plugin.apply_batch"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
    style G fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Interaction flow during plugin execution testing.*

Sources: `spec/dex-oracle/plugins/indexed_string_lookup_spec.rb:1-25`, `spec/data/plugins/string_lookup.smali:1-15`

### Test Smali Fixture
The file `spec/data/plugins/string_lookup.smali` defines a mock class `Lorg/cf/StringLookup` containing an obfuscated string decryption pattern (`0x320fb210` passed to `Lxjmurla/gqscntaej/bfdiays/f;->a(I)`) [spec/data/plugins/string_lookup.smali:1-14]().

```smali
.class public Lorg/cf/StringLookup;
.super Ljava/lang/Object;

.method public static doStuff()V
    .locals 1

    const v0, 0x320fb210

    invoke-static {v0}, Lxjmurla/gqscntaej/bfdiays/f;->a(I)Ljava/lang/String;

    move-result-object v0

    return-void
.end method
```
*Code snippet 1: Smali fixture used in string lookup tests [spec/data/plugins/string_lookup.smali:1-14]().*

Sources: `spec/data/plugins/string_lookup.smali:1-15`

---

## Binary & Archive Fixtures

In addition to Smali source snippets, the test suite relies on precompiled binary fixtures located under `spec/data/`:
- `helloworld.dex`: A minimal compiled DEX file used to test disassembly and parser layers [spec/data/helloworld.dex:1-5]().
- `helloworld.apk`: A packaged APK containing classes.dex, used to test APK ingestion, decompression, and repackaging flows [spec/data/helloworld.apk:1-2]().

Sources: `spec/data/helloworld.dex:1-5`, `spec/data/helloworld.apk:1-2`

---

# Page: CI, Linting, and Release

# CI, Linting, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codeclimate.yml](.codeclimate.yml)
- [.gitignore](.gitignore)
- [.rubocop.yml](.rubocop.yml)
- [.ruby-version](.ruby-version)
- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [dex-oracle.gemspec](dex-oracle.gemspec)

</details>



## Purpose and Scope
This page details the continuous integration (CI) pipeline, code linting configuration, Ruby version management, and gem packaging specifications for `dex-oracle`. It covers the Travis CI workflow, Code Climate integration, Rubocop style enforcement, the gemspec configuration, and project licensing.

---

## Travis CI Pipeline
Continuous integration for `dex-oracle` is handled via Travis CI, defined in `[/.travis.yml:1-22]()`. The pipeline runs automated test suites against pinned Ruby environments, sets up required external utilities (`smali`/`baksmali`), and reports test coverage metrics to Code Climate.

The Travis execution stages consist of:
1. **Environment Setup**: Configures global environment variables such as `CC_TEST_REPORTER_ID` and pins the runtime language to Ruby `2.5.3` via `[/.travis.yml:1-6]()`.
2. **Before Script (`before_script`)**: Downloads and configures the Code Climate test reporter binary (`[/.travis.yml:8-10]()`). It also downloads JesusFreke's `smali-2.2.5.jar`, `baksmali-2.2.5.jar`, and their respective wrapper scripts into a `bin-test` directory, marking them executable and exporting them to the `PATH` (`[/.travis.yml:11-18]`).
3. **Script (`script`)**: Executes the RSpec test suite using `bundle exec rspec` (`[/.travis.yml:19-20]()`).
4. **After Script (`after_script`)**: Submits test coverage results to Code Climate using `./cc-test-reporter after-build` matched with the Travis build exit code (`[/.travis.yml:21-22]`).

```mermaid
graph TD
    A["TravisCIEnvironment"] -->|"- rvm: 2.5.3"| B["before_script"]
    B -->|"- downloads cc-test-reporter"| C["CodeClimateReporter"]
    B -->|"- downloads smali/baksmali 2.2.5"| D["ExternalTools"]
    C --> E["script: bundle exec rspec"]
    D --> E
    E --> F["after_script: cc-test-reporter after-build"]

    classDef default stroke:#000,fill:none;
```
*Diagram: Travis CI execution flow, mapping environment provisioning to test execution and coverage reporting.*

**Sources:** `[/.travis.yml:1-22]()`

---

## Ruby Version Pinning
The project strictly pins its Ruby runtime version to ensure consistent behavior across development machines and CI environments. 

- **`.ruby-version`**: Specifies version `2.5.3` for local managers (such as rbenv or RVM) `[/.ruby-version:1]()`.
- **`.travis.yml`**: Declares `rvm: - 2.5.3` to enforce identical execution conditions on Travis CI runners `[/.travis.yml:4-6]()`.

**Sources:** `[/.ruby-version:1-2]`, `[/.travis.yml:4-6]()`

---

## Linting & Code Quality
Code quality and style consistency are monitored using Rubocop, integrated directly into Code Climate.

### Rubocop Configuration (`.rubocop.yml`)
The local style rules disable or relax specific strict checks to accommodate the project's architecture:
- **`Metrics/LineLength`**: Disabled globally (`[/.rubocop.yml:1-2]()`).
- **`Metrics/MethodLength`**: Sets a maximum method length limit of `30` lines, ignoring comment lines (`[/.rubocop.yml:4-7]()`).
- **Style Rules**: Disables strict indentation width checks, leading comment space requirements, double negation enforcement, trailing comma restrictions, and missing documentation warnings (`[/.rubocop.yml:8-21]()`).

### Code Climate (`.codeclimate.yml`)
Code Climate orchestrates automated code review and coverage analysis:
- **Engines**: Enables duplication detection (Ruby, JS, Python, PHP), fixme comments, and Rubocop `[/.codeclimate.yml:2-14]()`.
- **Rubocop Integration**: Mirrors custom rule exceptions such as `Metrics/LineLength`, `Style/IndentationWidth`, and `Documentation` (`[/.codeclimate.yml:15-27]()`).
- **Paths**: Restricts analysis to `**.rb` files while explicitly excluding the `spec/` directory (`[/.codeclimate.yml:28-32]()`).

```mermaid
graph TD
    A[".codeclimate.yml"] -->|"- enables engine: rubocop"| B[".rubocop.yml"]
    B -->|"- sets Max: 30"| C["Metrics/MethodLength"]
    B -->|"- sets Enabled: false"| D["Metrics/LineLength"]
    B -->|"- sets Enabled: false"| E["Style/Documentation"]
    A -->|"- exclude_paths: spec/"| F["CodeCoverageAnalysis"]

    classDef default stroke:#000,fill:none;
```
*Diagram: Code Climate and Rubocop configuration hierarchy for static analysis.*

**Sources:** `[/.codeclimate.yml:1-33]`, `[/.rubocop.yml:1-21]()`

---

## Gemspec Packaging and Release
Gem packaging, dependencies, and distribution metadata are specified in `dex-oracle.gemspec`.

### Specification Details (`dex-oracle.gemspec`)
- **Metadata**: Defines `s.name = 'dex-oracle'`, version binding to `DexOracle::VERSION`, author info, homepage URL, and the MIT license (`[dex-oracle.gemspec:5-13]()`).
- **Dependencies**: 
  - Runtime dependency on `rubyzip` (`~> 1.1`, `>= 1.1.0`) `[dex-oracle.gemspec:18-19]()`.
  - Development dependencies on `rspec` (`~> 3.4`), `rspec-its` (`~> 1.2`), and `rspec-mocks` (`~> 3.4`) `[dex-oracle.gemspec:20-22]()`.
- **File Inclusions and Exclusions**: 
  - Excludes development artifacts such as `driver/{build,bin}/**/*`, `sandbox/**/*`, `coverage/**/*`, `docker/**/*`, and `.dockerignore` (`[dex-oracle.gemspec:25]()`).
  - Packages all remaining files via `Dir['**/*'] - exclude_files` (`[dex-oracle.gemspec:26]()`).
  - Maps executables from `bin/*` and registers `lib` and `res` in `s.require_paths` (`[dex-oracle.gemspec:28-29]()`).

```mermaid
graph TD
    A["dex-oracle.gemspec"] -->|"- runtime dependency"| B["rubyzip"]
    A -->|"- development dependencies"| C["rspec & rspec-its & rspec-mocks"]
    A -->|"- s.files = Dir['**/*']"| D["FileExclusions"]
    D -->|"- excludes"| E["driver/build"]
    D -->|"- excludes"| F["sandbox/"]
    D -->|"- excludes"| G["coverage/"]

    classDef default stroke:#000,fill:none;
```
*Diagram: Gemspec dependency tree and file packaging exclusion rules.*

### Licensing
The project is licensed under the terms of the MIT License, granting permission for free use, modification, and distribution, as outlined in `[/LICENSE.txt:1-21]()`.

**Sources:** `[dex-oracle.gemspec:1-43]`, `[/LICENSE.txt:1-21]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/dex-oracle/driver.rb](lib/dex-oracle/driver.rb)
- [lib/dex-oracle/plugin.rb](lib/dex-oracle/plugin.rb)

</details>



The purpose of this page is to define key domain terms, file formats, external tools, and architectural concepts used throughout the `dex-oracle` codebase. Each term includes technical context, how it is implemented, and code pointers to relevant classes and functions.

---

## Core Domain Terms & Code Entities

### Smali and baksmali
* **Definition:** Smali is both a human-readable text representation of Dalvik bytecode (Android's assembly language) and the assembler tool. `baksmali` is the corresponding disassembler that translates compiled `.dex` files into Smali files.
* **Code Reference:** Input ingestion and disassembly/recompilation rely on `baksmali` and `smali` CLI tools invoked via utility wrappers [README.md:21-33]().

### dx and dexmerge
* **Definition:** `dx` is the historical Android SDK tool used to convert Java class files into Dalvik executable (`.dex`) files or merge multiple DEX files. In `dex-oracle`, it acts as the underlying engine for `dexmerge` functionality, combining the user's target DEX with the driver DEX (`driver.dex`) [lib/dex-oracle/driver.rb:47-60]().
* **Code Reference:** `Resources.dx` points to the executable, verified during driver installation [lib/dex-oracle/driver.rb:47-48]().

### app_process
* **Definition:** A native Android executable wrapper that starts a Java process within the Android Runtime (ART) or Dalvik VM. `dex-oracle` uses `app_process` to execute `org.cf.oracle.Driver` on a live device or emulator [lib/dex-oracle/driver.rb:35]().
* **Code Reference:** Constructed in `Driver#initialize` [lib/dex-oracle/driver.rb:23-38]().

### od.zip
* **Definition:** The bundled ZIP archive containing both `classes.dex` (the compiled Java driver) and `classes2.dex` (the target input DEX). Starting from Android 5.0, secondary DEX files (`classesN.dex`) inside archives are loaded automatically.
* **Code Reference:** Created via `Utility.create_zip` and pushed to the device driver directory in `Driver#install` [lib/dex-oracle/driver.rb:60-61]().

### od-targets.json and od-output.json
* **Definition:** JSON-based batch protocol files used for communication between the Ruby host orchestration layer and the Java execution driver (`org.cf.oracle.Driver`). `od-targets.json` defines method invocation batches, while `od-output.json` holds the returned execution results.
* **Code Reference:** Pushed and pulled in `Driver#push_batch_targets` and `Driver#pull_batch_outputs` [lib/dex-oracle/driver.rb:124-160]().

### Driver Dir
* **Definition:** A writable directory on the target Android device or emulator where the oracle driver runtime artifacts (`od.zip`, `od-targets.json`, `od-output.json`) are staged. Typically resolves to `/data/local` or `/data/local/tmp`.
* **Code Reference:** Discovered dynamically in `Driver#get_driver_dir` [lib/dex-oracle/driver.rb:134-147]().

### Target ID
* **Definition:** A unique SHA-256 hash string calculated from the serialized JSON representation of an invocation target (class name, method name, and arguments). It maps asynchronous execution outputs back to their respective Smali context locations.
* **Code Reference:** Generated in `Driver#make_target` [lib/dex-oracle/driver.rb:109-120]().

### Modifier and Filter
* **Definition:** Lambda functions passed into batch processing routines. A **Filter** determines whether a specific matched instruction context should be discarded based on execution output, whereas a **Modifier** computes the replacement Smali code string for a given execution output.
* **Code Reference:** Defined and invoked in `Plugin#apply_batch` and `Plugin#apply_outputs` [lib/dex-oracle/plugin.rb:45-87]().

### Optimization
* **Definition:** An atomic count or successful rewrite operation performed on Smali files by a plugin. Optimizations track how many deobfuscation transformations were successfully applied across the codebase.
* **Code Reference:** Abstracted in the base `Plugin` class via `optimizations` [lib/dex-oracle/plugin.rb:37-39]().

### Dexguard and Undexguard
* **Definition:** `Dexguard` is a commercial Android application obfuscator. `Undexguard` is a built-in plugin inside `dex-oracle` designed to reverse specific string decryption, byte-array decryption, and numeric-lookup obfuscation schemes generated by Dexguard.
* **Code Reference:** Implemented in `Undexguard` plugin class [README.md:101]().

---

## Architecture to Code Entity Mappings

### Diagram 1: Execution Subsystem Mapping (Natural Language Space to Code Entity Space)
This diagram maps abstract runtime concepts to their respective classes and methods in the codebase.

```mermaid
graph TD
    A["NaturalLanguage:DriverDirectory"] --> B["Code:Driver#get_driver_dir"]
    C["NaturalLanguage:MergedDexZip"] --> D["Code:Driver#install"]
    E["NaturalLanguage:TargetIdentifier"] --> F["Code:Driver#make_target"]
    G["NaturalLanguage:BatchExecutionEngine"] --> H["Code:Driver#run_batch"]
    
    B --> I["Path:/data/local/tmp"]
    D --> J["File:od.zip"]
    F --> K["Class:Digest::SHA256"]
    H --> L["Binary:app_process"]
```
*Sources: [lib/dex-oracle/driver.rb:23-160]()*, *[README.md:93-94]()*

### Diagram 2: Plugin Processing & Modification Pipeline
This diagram illustrates how textual matches are linked to execution batching, filtering, and code modification functions.

```mermaid
graph TD
    A["NaturalLanguage:PluginDiscovery"] --> B["Code:Plugin.plugin_classes"]
    B --> C["Code:Plugin.init_plugins"]
    C --> D["Code:Plugin#apply_batch"]
    D --> E["Code:Driver#run_batch"]
    E --> F["Code:Plugin.apply_outputs"]
    F --> G["Code:Plugin#dumb_replace"]
    
    subch1["Filter Lambda"] --> F
    subch2["Modifier Lambda"] --> F
```
*Sources: [lib/dex-oracle/plugin.rb:13-92]()*