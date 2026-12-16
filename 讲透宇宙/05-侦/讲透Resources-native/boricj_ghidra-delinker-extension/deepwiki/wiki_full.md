# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ExtensionPoint.manifest](data/ExtensionPoint.manifest)
- [src/main/java/ghidra/app/util/ProgramUtil.java](src/main/java/ghidra/app/util/ProgramUtil.java)
- [src/main/java/ghidra/app/util/SymbolPreference.java](src/main/java/ghidra/app/util/SymbolPreference.java)
- [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java)

</details>



The `ghidra-delinker-extension` is a Ghidra extension designed to export portions of compiled binaries back into valid, relocatable object files (such as ELF, COFF, and OMF) [README.md:1-3](). This process—referred to as "delinking"—reconstructs necessary metadata including symbol tables and relocation tables so that standard toolchains (linkers, assemblers) can further process, patch, or port the extracted code [README.md:3-78](). Common use cases include advanced binary patching, software ports, library creation, format conversions, and iterative decompilation projects [README.md:5-11]().

Sources: `README.md:1-13`

## Supported Architectures and Formats

The extension provides varying levels of support for different instruction set architectures and object file container formats, mapping Ghidra program metadata to standard linker inputs [README.md:14-21]().

|               | x86  | x86_64 | MIPS |
| ------------- | ---- | ------ | ---- |
| COFF          | ✅ | ✅ | ❌ |
| ELF           | ✅ | ✅ | ✅ |
| OMF           | ✅ | ❌ | ❌ |

Sources: `README.md:14-21`

## High-Level Architecture

Object files generally consist of relocatable section bytes, a symbol table, and a relocation table [README.md:65-70](). During compilation, linkers resolve symbols and apply relocations, discarding these tables in the final executable [README.md:71-78](). The delinker reverses this by analyzing program references, synthesizing a per-program relocation table (`RelocationTable`), and packaging the output using specific exporter classes [README.md:65-78](), [src/main/java/ghidra/app/util/ProgramUtil.java:162-164]().

The primary export entry points are `ElfRelocatableObjectExporter` [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:94-108](), `CoffRelocatableObjectExporter` [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:85-95](), and `OmfRelocatableObjectExporter` [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:79-84](). These classes coordinate with underlying binary file toolkit structures and architecture-specific builders to emit fully compliant object files.

```mermaid
graph TD
  UserSelection[""AddressSelection""] --> Analyzer[""RelocationTableSynthesizerAnalyzer""]
  Analyzer --> RelocTable[""RelocationTable""]
  RelocTable --> ElfExporter[""ElfRelocatableObjectExporter""]
  RelocTable --> CoffExporter[""CoffRelocatableObjectExporter""]
  RelocTable --> OmfExporter[""OmfRelocatableObjectExporter""]
  ElfExporter --> ElfOutput[""ElfFile""]
  CoffExporter --> CoffOutput[""CoffFile""]
  OmfExporter --> OmfOutput[""OmfFile""]
```
Sources: `README.md:65-79`, `src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:94-108`, `src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:85-95`, `src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:79-84`

## Exporter and Relocation Pipeline

The export pipeline relies on helper utilities like `ProgramUtil` [src/main/java/ghidra/app/util/ProgramUtil.java:47-47]() and `SymbolPreference` [src/main/java/ghidra/app/util/SymbolPreference.java:22-24]() to resolve symbol name mangling (such as MSVC or Itanium ABI conventions) and patch bytes appropriately during object emission.

```mermaid
graph LR
  Program[""Program""] --> ProgramUtil[""ProgramUtil""]
  ProgramUtil --> SymPref[""SymbolPreference""]
  SymPref --> ElfBuilder[""ElfRelocationTableBuilder""]
  SymPref --> CoffBuilder[""CoffRelocationTableBuilder""]
  SymPref --> OmfBuilder[""OmfRelocationTableBuilder""]
```
Sources: `src/main/java/ghidra/app/util/ProgramUtil.java:47-47`, `src/main/java/ghidra/app/util/SymbolPreference.java:22-24`

## Child Pages

- **1.1 Getting Started & Build System**: Covers building the extension with Gradle, configuring `GHIDRA_INSTALL_DIR`, managing the `binary-file-toolkit` submodule, standalone dependencies, and setting up VS Code. For details, see [Getting Started & Build System](#1.1) [README.md:22-41]().
- **1.2 Delinking Workflow & Scripts**: Covers end-to-end usage (running the analyzer, selecting addresses, exporting object files) and headless automation scripts located in `ghidra_scripts/` (such as `DelinkProgram`, `MakeSelectionUninitialized`, `MipsDetectMissingHI16Relocations`). For details, see [Delinking Workflow & Scripts](#1.2) [README.md:42-64]().

Sources: `README.md:22-64`

---

# Page: Getting Started & Build System

# Getting Started & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [build.gradle](build.gradle)
- [developer_scripts/GhidraEclipseFormatter.xml](developer_scripts/GhidraEclipseFormatter.xml)
- [extension.properties](extension.properties)
- [settings.gradle](settings.gradle)

</details>



## Purpose and Scope
This page details the build system, project configuration, dependency management, and integrated development environment (IDE) setup for the `ghidra-delinker-extension`. It covers configuring the Ghidra installation path (`GHIDRA_INSTALL_DIR`), building and installing vendored binary-file-toolkit submodules, executing Gradle build tasks, enforcing code formatting via Spotless, and debugging the extension using Visual Studio Code.

---

## Build Environment & Prerequisites
Building the extension requires a local installation of Ghidra. The build script relies on an absolute path to the Ghidra installation directory supplied via either the `GHIDRA_INSTALL_DIR` environment variable or a Gradle project property [build.gradle:16-27]. 

The build system automatically incorporates Ghidra's internal build extension script by resolving `${GHIDRA_INSTALL_DIR}/support/buildExtension.gradle` [build.gradle:48]. Additionally, the project inspects the Ghidra version via `isGhidraAtLeast` to apply version-specific JVM arguments during testing, such as configuring the serial filter factory for Ghidra 12.1 and later [build.gradle:97-146].

Sources: `build.gradle:16-53`, `build.gradle:97-146`

---

## Gradle Build System & Standalone Dependencies
The project uses Gradle alongside Maven submodules for parsing binary formats. Because GitHub Maven registries require token authentication which may be restricted during pull requests, binary format dependencies are vendored locally through Git submodules [build.gradle:68-71].

### Submodule Setup and Tasks
The `standalone/binary-file-toolkit` submodule is located at `standalone/binary-file-toolkit` and tracked via `.gitmodules` [.gitmodules:1-4]. Two primary Gradle tasks handle installing these standalone dependencies:
- `installBinaryFileToolkit`: Validates the existence of the submodule path and executes `mvn install -DskipTests` [build.gradle:75-88].
- `installStandaloneDeps`: A composite setup task depending on `installBinaryFileToolkit` [build.gradle:90-95].

```mermaid
graph TD
    A["GradleRoot"] -->|dependsOn| B["installStandaloneDeps"]
    B -->|dependsOn| C["installBinaryFileToolkit"]
    C -->|Executes| D["mvn install -DskipTests"]
    D -->|Installs to Maven Local| E["net.boricj:bft-*"]
    
    subclass A buildTask
    subclass B buildTask
    subclass C buildTask
    subclass D execTask
    subclass E mavenRepo
```
*Diagram 1: Standalone Dependency Build Pipeline (`build.gradle`) bridging Gradle tasks to Maven installation.*

Sources: `build.gradle:70-95`, `.gitmodules:1-4`

### Repositories and Dependencies
The project consumes binary file toolkit artifacts (`bft-base`, `bft-coff`, `bft-elf`, `bft-omf`, and `bft-base-tests`) at version `0.7.0` [build.gradle:124-130]. Repositories include `mavenLocal()`, `mavenCentral()`, and the GitHub Package registry for `boricj's binary-file-toolkit` authenticated via `GITHUB_TOKEN` [build.gradle:105-119].

To ensure compatibility with Java 9+ module systems, the compiler configuration explicitly exports internal desktop packages (`sun.awt`, `sun.swing`, `sun.java2d`) to `ALL-UNNAMED` modules, mirroring Ghidra's internal class loader expectations [build.gradle:188-196].

Sources: `build.gradle:105-134`, `build.gradle:188-196`

---

## Code Quality, Spotless, and Build Configuration
Code style and formatting are enforced through the `com.diffplug.spotless` plugin [build.gradle:32, 154-178]. 
- **Eclipse Formatter**: Java files are formatted according to the rules defined in `developer_scripts/GhidraEclipseFormatter.xml` [build.gradle:156].
- **License Headers**: The Spotless license formatter automatically applies the Apache 2.0 license header to all target source files under `src/*/java/**/*.java` [build.gradle:160-177].
- **Build Configuration**: The `com.github.gmazzo.buildconfig` plugin generates version constants (such as `GIT_VERSION`) dynamically by executing `git describe --tags --dirty` during the build [build.gradle:34, 180-186].

Sources: `build.gradle:32-35`, `build.gradle:154-186`, `developer_scripts/GhidraEclipseFormatter.xml:1-67`

---

## VS Code Development Setup
Visual Studio Code is fully configured for building, testing, and debugging the extension via workspace settings, tasks, and launch profiles.

### Tasks (`.vscode/tasks.json`)
The workspace defines tasks that wrap underlying Gradle actions for building and testing [.vscode/tasks.json:1-30]:
- **Build plugin**: Invokes `gradle: buildExtension` with standard problem matchers [.vscode/tasks.json:3-15].
- **Test plugin**: Invokes `gradle: test` [.vscode/tasks.json:16-28].

### Debugging Launch Configuration (`.vscode/launch.json`)
Debugging Ghidra within VS Code uses a specialized Java launch configuration named `Ghidra (Debug)` [.vscode/launch.json:3-31]. It boots the core Ghidra runtime and registers the workspace as an external module via `-Dghidra.external.modules=${workspaceFolder}` [.vscode/launch.json:7, 19].

```mermaid
graph TD
    A["VSCode Launch Config\nGhidra (Debug)"] -->|mainClass| B["ghidra.Ghidra"]
    A -->|args| C["ghidra.GhidraRun"]
    A -->|vmArgs| D["-Dghidra.external.modules=${workspaceFolder}"]
    A -->|vmArgs| E["-Djava.system.class.loader=ghidra.GhidraClassLoader"]
    D -->|Loads Extension| F["ghidra-delinker-extension"]
    E -->|Initializes| G["Ghidra Framework"]

    subclass A vscodeConfig
    subclass B ghidraMain
    subclass F extensionCode
```
*Diagram 2: VS Code Debug & Launch Architecture bridging launch profiles to Ghidra's class loader and external module loading.*

Sources: `.vscode/launch.json:3-31`, `.vscode/tasks.json:1-30`

---

# Page: Delinking Workflow & Scripts

# Delinking Workflow & Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_scripts/DelinkProgram.java](ghidra_scripts/DelinkProgram.java)
- [ghidra_scripts/MakeSelectionUninitialized.java](ghidra_scripts/MakeSelectionUninitialized.java)
- [ghidra_scripts/MipsDetectMissingHI16Relocations.java](ghidra_scripts/MipsDetectMissingHI16Relocations.java)

</details>



## Purpose and Scope
This page details the end-to-end delinking workflow provided by the `ghidra-delinker-extension`. It covers how binaries are analyzed, how address selections are built and transformed, and how the headless automation scripts located in `ghidra_scripts/` orchestrate analysis, relocation synthesis, and object file export.

Sources: [ghidra_scripts/DelinkProgram.java:1-41](), [ghidra_scripts/MakeSelectionUninitialized.java:1-25](), [ghidra_scripts/MipsDetectMissingHI16Relocations.java:1-22]()

---

## 1. End-to-End Delinking Workflow

The core delinking process transforms an analyzed Ghidra program database into a standard relocatable object file (`.o`, `.obj`). This is driven programmatically via headless scripts or interactive workflows that execute three phases:
1. **Selection & Isolation**: Defining the target address space or program module to export.
2. **Relocation Synthesis**: Scheduling the analyzer to infer relocation entries across the selected address range.
3. **Export**: Serializing the program subset and its synthesized relocations using an `Exporter` extension.

The `DelinkProgram` headless script implements this end-to-end flow. It parses command-line flags to construct an `AddressSet`, invokes the relocation synthesis analyzer via Ghidra's `AutoAnalysisManager`, and exports the result using a dynamically resolved `Exporter`.

```mermaid
graph TD
    CLI["CLI Arguments (/include-block, /include, etc.)"] --> AddrSet["AddressSet construction in DelinkProgram.java"]
    AddrSet --> AAM["AutoAnalysisManager.getAnalysisManager()"]
    AAM --> Analyzer["Relocation table synthesizer Analyzer"]
    Analyzer --> Synth["Synthesize Relocations in AddressSet"]
    Synth --> ExporterLookup["ClassSearcher.getInstances(Exporter.class)"]
    ExporterLookup --> Export["Exporter.export()"]
    Export --> Output["Relocatable Object File (.o / .obj)"]

    sub5["Code Entity Space"]
    class CLI,AddrSet,AAM,Analyzer,Synth,ExporterLookup,Export,Output sub5
```
Sources: [ghidra_scripts/DelinkProgram.java:41-109](), [ghidra_scripts/DelinkProgram.java:172-175]()

---

## 2. Headless Script Catalog & Implementation

The extension provides specialized scripts in `ghidra_scripts/` designed to automate headless batch operations, prepare data blocks for delinking, and validate architecture-specific relocations.

### DelinkProgram (`DelinkProgram.java`)
`DelinkProgram` extends `HeadlessScript` [ghidra_scripts/DelinkProgram.java:41]() to support non-interactive batch delinking. It parses command-line arguments to build up or modify an `AddressSet` and dispatch exports.

* **Argument Processing**: Supports fine-grained inclusion and exclusion operators:
  * `/include-tree` / `/exclude-tree`: Program tree module paths [ghidra_scripts/DelinkProgram.java:62-67]() parsed via `TREEPATH_PATTERN` [ghidra_scripts/DelinkProgram.java:42] through `TreeManager` [ghidra_scripts/DelinkProgram.java:117-124]().
  * `/include-block` / `/exclude-block`: Memory block names [ghidra_scripts/DelinkProgram.java:68-73] via `Memory.getBlock()` [ghidra_scripts/DelinkProgram.java:128-132]().
  * `/include-range` / `/exclude-range`: Explicit address bounds (e.g., `0x400000-0x401000`) [ghidra_scripts/DelinkProgram.java:74-79,134-140]().
  * `/include-file` / `/exclude-file`: Line-delimited files containing symbol names [ghidra_scripts/DelinkProgram.java:80-85,142-147]().
  * `/include` / `/exclude`: Individual symbols [ghidra_scripts/DelinkProgram.java:86-91], resolving functions or code units via `SymbolTable` and `FunctionManager` [ghidra_scripts/DelinkProgram.java:149-170]().
* **Analysis & Export Trigger**:
  `export()` schedules a one-time execution of the `"Relocation table synthesizer"` analyzer restricted to the target `AddressSet`, waits for completion, retrieves exporter options, and calls `Exporter.export()` [ghidra_scripts/DelinkProgram.java:98-109]().

Sources: [ghidra_scripts/DelinkProgram.java:41-183]()

### MakeSelectionUninitialized (`MakeSelectionUninitialized.java`)
Data blocks in stripped or decompiled binaries often mix initialized data with relocation targets that must be represented as uninitialized sections in object files. This script splits a user selection into its own memory block, converts it to an uninitialized data block, and preserves defined data definitions [ghidra_scripts/MakeSelectionUninitialized.java:1-93]().

* **Validation**: Ensures the target block is initialized, non-executable, and writable [ghidra_scripts/MakeSelectionUninitialized.java:95-112]().
* **Snapshotting**: Snapshots all top-level defined data structures within the selection boundaries using `Listing.getDefinedData()` [ghidra_scripts/MakeSelectionUninitialized.java:114-133]().
* **Isolation**: Splits existing memory blocks at the selection start and end addresses using `Memory.split()` [ghidra_scripts/MakeSelectionUninitialized.java:135-171]().
* **Conversion & Restoration**: Invokes `Memory.convertToUninitialized()` and recreates the previously captured data definitions via `createData()` within a single database transaction [ghidra_scripts/MakeSelectionUninitialized.java:71-87,173-199]().

Sources: [ghidra_scripts/MakeSelectionUninitialized.java:1-200]()

### MipsDetectMissingHI16Relocations (`MipsDetectMissingHI16Relocations.java`)
MIPS binaries frequently pair `lui` instructions (upper 16 bits) with lower-16-bit immediate instructions. This script identifies `lui` instructions lacking resynthesized `HI16` or PC-relative/MIPS26 relocation coverage [ghidra_scripts/MipsDetectMissingHI16Relocations.java:1-92]().

```mermaid
graph TD
    Start["MipsDetectMissingHI16Relocations.run()"] --> Load["Load RelocationTable.get(currentProgram)"]
    Load --> Loop["Iterate over Functions in selection"]
    Loop --> InstLoop["Iterate over Instructions"]
    InstLoop --> CheckLUI["isPossibleHI16() checks mnemonic and scalar range"]
    CheckLUI -->|Yes| CheckReloc["isCoveredHI16() inspects RelocationTable"]
    CheckReloc -->|Uncovered| Log["Log uncovered instruction & add to AddressSet"]
    CheckReloc -->|Covered| InstLoop

    sub6["Code Entity Space"]
    class Start,Load,Loop,InstLoop,CheckLUI,CheckReloc,Log sub6
```

* **Target Range Calculation**: Prompts the user for a target address range and computes unsigned 16-bit upper limits (`luiMinValue`, `luiMaxValue`) [ghidra_scripts/MipsDetectMissingHI16Relocations.java:37-41]().
* **Instruction Inspection**: Scans instructions within functions, filtering for `lui` mnemonics where operands fall within the target range [ghidra_scripts/MipsDetectMissingHI16Relocations.java:55-75]().
* **Relocation Verification**: Queries the per-program `RelocationTable` via `getRelocationAt()` checking for `RelocationHighPair`, valid PC-relative addends (`-2`), or MIPS26 addends (`-1`) [ghidra_scripts/MipsDetectMissingHI16Relocations.java:77-91]().

Sources: [ghidra_scripts/MipsDetectMissingHI16Relocations.java:1-92]()

---

# Page: Relocation Data Model

# Relocation Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java)
- [src/main/java/ghidra/program/model/relocobj/Relocation.java](src/main/java/ghidra/program/model/relocobj/Relocation.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java](src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationTable.java](src/main/java/ghidra/program/model/relocobj/RelocationTable.java)

</details>



## Purpose and Scope

The relocation data model (`ghidra.program.model.relocobj`) provides the internal representation for synthesized relocations within the `ghidra-delinker-extension`. When the analyzer processes a stripped binary, it identifies instructions and data references that depend on absolute addresses or symbol positions, converting them into explicit relocation entries. This page serves as a high-level overview of the relocation data structures, storage registries, supported types, and user interface components. 

For deep technical details, refer to the respective child pages:
- [RelocationTable Registry](#2.1)
- [Relocation Types](#2.2)
- [Relocation Table UI Plugin](#2.3)

```mermaid
graph TD
    Program["Program"] -->|Managed via singletons map| RelTable["RelocationTable<br/>src/main/java/ghidra/program/model/relocobj/RelocationTable.java"]
    RelTable -->|Stores in TreeMap| Rel["Relocation Interface<br/>src/main/java/ghidra/program/model/relocobj/Relocation.java"]
    Rel --> Abs["RelocationAbsolute"]
    Rel --> RelPC["RelocationRelativePC<br/>src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java"]
    Rel --> HiLow["RelocationHighPair / RelocationLowPair"]
    Rel --> MIPS["RelocationMIPS26"]
    RelTable --> Builders["Relocation Table Builders<br/>src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java"]
```
*Figure 1: High-level architecture of the relocation data model bridging natural concepts to core code classes.*

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java`, `src/main/java/ghidra/program/model/relocobj/Relocation.java`, `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java`

---

## 2.1. RelocationTable Registry

The `RelocationTable` class acts as a per-program singleton repository that stores and organizes all synthesized `Relocation` objects. Relocations are maintained in address-ordered storage using a `TreeMap<Address, Relocation>` to allow efficient range queries, ceiling key lookups, and address set filtering [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:33-45].

The registry provides factory methods (`addAbsolute`, `addRelativePC`, `addHighPair`, `addLowPair`, `addMIPS26`) to construct and register various relocation types while validating against conflicting entries [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:163-210]. Tables can be cleared globally or queried across specific `AddressSetView` ranges [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:47-115].

For details, see [RelocationTable Registry](#2.1).

```mermaid
graph TD
    Lookup["RelocationTable.get(Program)"] --> Singletons["singletons Map<Long, RelocationTable>"]
    Singletons --> Table["RelocationTable instance"]
    Table --> TreeMap["relocations TreeMap<Address, Relocation>"]
    TreeMap --> AddMethods["addAbsolute / addRelativePC / addHighPair"]
```
*Figure 2: RelocationTable registry retrieval and storage workflow.*

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java`

---

## 2.2. Relocation Types

All relocation varieties implement the core `Relocation` interface or extend bitmask-oriented base classes such as `AbstractRelocationBitmask` [src/main/java/ghidra/program/model/relocobj/Relocation.java:18-36, src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:18]. 

Supported relocation categories include:
- **Absolute**: Direct address references with specific widths and bitmasks (e.g., `IMAGE_REL_AMD64_ADDR32` / `ADDR64`) [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:48-79].
- **RelativePC**: Position-independent references supporting instruction-relative offsets, transparency flags, and trailing byte counts (such as MSVC `IMAGE_REL_AMD64_REL32_N` variants where reference points follow immediate trailing bytes) [src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:58-68, src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:85-127].
- **High/Low Pairs & MIPS26**: Specialized split-immediate and architecture-specific bitfield relocations for architectures like MIPS.

For details, see [Relocation Types](#2.2).

Sources: `src/main/java/ghidra/program/model/relocobj/Relocation.java`, `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java`

---

## 2.3. Relocation Table UI Plugin

To assist analysts in visualizing and auditing synthesized relocations, the extension includes a dedicated user interface component. The Relocation Table UI Plugin provides a tabular provider view backed by a custom table model and row mappers. It interacts directly with the `RelocationTable` registry to display active relocations, their target symbols, addresses, types, and addends across the current program workspace.

For details, see [Relocation Table UI Plugin](#2.3).

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java`

---

# Page: RelocationTable Registry

# RelocationTable Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java](src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationTable.java](src/main/java/ghidra/program/model/relocobj/RelocationTable.java)

</details>



## Purpose and Scope

The `RelocationTable` class acts as the core per-program registry and container for all synthesized relocations within the `ghidra-delinker-extension`. It provides address-ordered storage backed by a red-black tree (`TreeMap`), thread-safe singleton retrieval per Ghidra `Program`, robust factory APIs (`add*`) for various relocation types, and granular range-based clearing and predicate filtering capabilities.

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:33-160`

---

## Singleton Architecture and Lifecycle

The `RelocationTable` is designed as a per-program instance rather than being directly embedded inside Ghidra's core `Program` data structures. To manage this lifecycle, `RelocationTable` maintains a static lookup map (`singletons`) keyed by the unique program identifier (`uniqueProgramID`).

When any subsystem (such as an analyzer or exporter) requires relocation data for a target binary, it queries `RelocationTable.get(Program)` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:151-160](). If a table does not already exist for the specified program, a new instance is instantiated and registered.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Analyzer / Exporter"] --> B["Program Singleton Lookup"]
        B --> C["Address-Ordered Relocation Registry"]
    end
    subgraph "Code Entity Space"
        D["ghidra.app.util.exporter.coff.relocs.X86_64_CoffRelocationTableBuilder"] -->|queries| E["ghidra.program.model.relocobj.RelocationTable.get(Program)"]
        E -->|checks map| F["java.util.HashMap<Long, RelocationTable> singletons"]
        F -->|miss| G["new RelocationTable(Program)"]
        F -->|hit| H["Existing RelocationTable Instance"]
        H -->|contains| I["java.util.TreeMap<Address, Relocation> relocations"]
    end
    A -.-> D
    B -.-> E
    C -.-> I
```
Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:33-160`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:38-60`

---

## Address-Ordered Storage

Internally, relocations are stored in a `TreeMap<Address, Relocation>` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:35]() named `relocations`. This guarantees that relocations can be retrieved in strict ascending order of their memory addresses, which is required during object file generation and section export.

Thread safety is enforced across storage operations by synchronizing blocks on the `relocations` monitor [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:41-45]().

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:33-45`

---

## Factory and Mutation APIs (`add*`)

`RelocationTable` exposes specialized factory methods for each supported relocation flavor. Every factory method constructs the concrete relocation object and passes it through the protected `add(Relocation)` method [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:125-140](), which checks for conflicting entries at the same address.

### Supported Factory Methods

*   `addAbsolute(Address address, int length, Address target, long offset)` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:163-167]()
*   `addAbsolute(Address address, int width, long bitmask, Address target, long addend)` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:169-174]()
*   `addHighPair(Address address, int width, long bitmask, Address target)` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:176-180]()
*   `addLowPair(Address address, int width, long bitmask, RelocationHighPair relocationHi, long addend)` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:182-189]()
*   `addMIPS26(Address address, Address target, long addend)` [src/main/java/ghidRati/program/model/relocobj/RelocationTable.java:191-195]()
*   `addRelativePC(Address address, int width, Address target, long addend)` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:197-202]()
*   `addRelativePC(Address address, int width, Address target, long addend, boolean isTransparent)` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:204-209]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        J["Synthesizer / Emitter"] -->|creates relocation| K["Relocation Factory Method"]
        K -->|validates uniqueness| L["Relocation Table Store"]
    end
    subgraph "Code Entity Space"
        M["ghidra.program.model.relocobj.RelocationTable"] -->|calls| N["addAbsolute / addRelativePC / addHighPair"]
        N -->|invokes| O["ghidra.program.model.relocobj.RelocationTable.add(Relocation)"]
        O -->|checks| P{"TreeMap.getOrDefault(Address)"}
        P -->|conflict found| Q["throw new IllegalArgumentException()"]
        P -->|no conflict| R["TreeMap.put(Address, Relocation)"]
    end
    J -.-> M
    K -.-> N
    L -.-> R
```
Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:125-210`

---

## Filtering and Clearing APIs

The registry provides robust querying, filtering, and clearing capabilities:

*   **Clearing**: `clear()` removes all entries [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:47-51](), while `clear(AddressSetView addressSet)` locates and deletes all relocations falling within a specified memory range [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:53-65]().
*   **Iteration**: `getRelocations()` returns an iterator over all stored relocations [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:67-72](). Overloaded variants accept an `AddressSetView` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:74-115]() or combine an `AddressSetView` with a `Predicate<Relocation>` [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:117-123]() for selective retrieval.

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:47-124`

---

# Page: Relocation Types

# Relocation Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/program/model/relocobj/AbstractRelocationBitmask.java](src/main/java/ghidra/program/model/relocobj/AbstractRelocationBitmask.java)
- [src/main/java/ghidra/program/model/relocobj/Relocation.java](src/main/java/ghidra/program/model/relocobj/Relocation.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationAbsolute.java](src/main/java/ghidra/program/model/relocobj/RelocationAbsolute.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationHighPair.java](src/main/java/ghidra/program/model/relocobj/RelocationHighPair.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationLowPair.java](src/main/java/ghidra/program/model/relocobj/RelocationLowPair.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationMIPS26.java](src/main/java/ghidra/program/model/relocobj/RelocationMIPS26.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationRelativeSymbol.java](src/main/java/ghidra/program/model/relocobj/RelocationRelativeSymbol.java)
- [src/test/java/ghidra/program/model/relocobj/ExpectRelocationMIPS26.java](src/test/java/ghidra/program/model/relocobj/ExpectRelocationMIPS26.java)

</details>



## Purpose and Scope

This page details the relocation model implemented in `ghidra.program.model.relocobj`. It covers the core `Relocation` interface, the `AbstractRelocationBitmask` foundation, concrete relocation types (`RelocationAbsolute`, `RelocationRelativeSymbol`, `RelocationMIPS26`), split arithmetic pairs (`RelocationHighPair` and `RelocationLowPair`), and PC-relative transparency mechanics.

---

## 1. Core `Relocation` Interface and Bitmask Abstraction

All relocations within the delinker extension implement the `Relocation` interface `[src/main/java/ghidra/program/model/relocobj/Relocation.java:18-36]()`. This interface defines the contract for querying address placement, operand width, bitmasks, target symbols/addresses, addends, lifecycle deletion, and transparency flags.

To avoid duplicating bitmask handling across standard relocation variants, the extension provides `AbstractRelocationBitmask` `[src/main/java/ghidra/program/model/relocobj/AbstractRelocationBitmask.java:19-87]`. This abstract base class implements `Relocation` and maintains standard fields:
* `relocationTable`: The parent table registry.
* `address`: The program address where the relocation applies.
* `width`: Size in bytes of the modified field.
* `bitmask`: Bitmask isolating the relocatable bits within the field.
* `target`: Target address of the relocation.
* `addend`: Constant offset added to the target value.

```mermaid
classDiagram
  direction TB
  class Relocation {
      <<interface>>
      +getRelocationTable() RelocationTable
      +getAddress() Address
      +getWidth() int
      +getBitmask() long
      +getTarget() Address
      +getAddend() long
      +delete() void
      +isTransparent() boolean
  }
  class AbstractRelocationBitmask {
      <<abstract>>
      #RelocationTable relocationTable
      #Address address
      #int width
      #long bitmask
      #Address target
      #long addend
  }
  class RelocationAbsolute {
  }
  class RelocationRelativeSymbol {
      -String relativeSymbolName
  }
  class RelocationMIPS26 {
  }
  class RelocationHighPair {
      -List~RelocationLowPair~ relocations
  }
  class RelocationLowPair {
      -RelocationHighPair relocationHi
  }
  Relocation <|.. AbstractRelocationBitmask
  Relocation <|.. RelocationHighPair
  Relocation <|.. RelocationLowPair
  AbstractRelocationBitmask <|-- RelocationAbsolute
  AbstractRelocationBitmask <|-- RelocationRelativeSymbol
  AbstractRelocationBitmask <|-- RelocationMIPS26
  RelocationHighPair "1" --> "*" RelocationLowPair : "manages"
```
*Sources: `[src/main/java/ghidra/program/model/relocobj/Relocation.java:18-36]()`, `[src/main/java/ghidra/program/model/relocobj/AbstractRelocationBitmask.java:19-87]()`, `[src/main/java/ghidra/program/model/relocobj/RelocationHighPair.java:25-122]()`, `[src/main/java/ghidra/program/model/relocobj/RelocationLowPair.java:18-88]()`, `[src/main/java/ghidra/program/model/relocobj/RelocationAbsolute.java:18-28]()`, `[src/main/java/ghidra/program/model/relocobj/RelocationRelativeSymbol.java:18-52]()`, `[src/main/java/ghidra/program/model/relocobj/RelocationMIPS26.java:25-30]()`*

---

## 2. Absolute and Symbol-Relative Relocations

### `RelocationAbsolute`
`RelocationAbsolute` represents standard absolute address modifications (e.g., direct pointer literals or absolute data references). It directly inherits from `AbstractRelocationBitmask` without introducing additional fields, supporting both default bitmasks (derived from the field width) and custom bitmasks `[src/main/java/ghidra/program/model/relocobj/RelocationAbsolute.java:18-28]()`.

### `RelocationRelativeSymbol`
`RelocationRelativeSymbol` extends `AbstractRelocationBitmask` to support relocations calculated relative to a specific symbol name (`relativeSymbolName`) rather than section-relative bases `[src/main/java/ghidra/program/model/relocobj/RelocationRelativeSymbol.java:18-52]()`. It overrides `equals()` to ensure the relative symbol name matches during table deduplication and verification `[src/main/java/ghidra/program/model/relocobj/RelocationRelativeSymbol.java:40-51]()`.

Sources: `[src/main/java/ghidra/program/model/relocobj/RelocationAbsolute.java:18-28]()`, `[src/main/java/ghidra/program/model/relocobj/RelocationRelativeSymbol.java:18-52]()`

---

## 3. MIPS26 Hybrid Jump Relocation

MIPS J-type instructions encode a pseudo-absolute jump target relative to the 256 MiB region defined by the upper program counter bits. Because this hybrid addressing mode combines PC-region bits with an immediate field, it requires a dedicated relocation representation: `RelocationMIPS26` `[src/main/java/ghidra/program/model/relocobj/RelocationMIPS26.java:18-30]()`.

`RelocationMIPS26` hardcodes a 4-byte width and the 26-bit immediate bitmask `0x3ffffff` (`[src/main/java/ghidra/program/model/relocobj/RelocationMIPS26.java:28]()`). Test suites validate this via `ExpectRelocationMIPS26`, which verifies generated MIPS26 relocations against expected addresses and targets `[src/test/java/ghidra/program/model/relocobj/ExpectRelocationMIPS26.java:16-30]`.

Sources: `[src/main/java/ghidra/program/model/relocobj/RelocationMIPS26.java:18-30]`, `[src/test/java/ghidra/program/model/relocobj/ExpectRelocationMIPS26.java:16-30]`

---

## 4. High/Low Pairs (`RelocationHighPair` and `RelocationLowPair`)

Architectures like MIPS split 32-bit constants across two instructions (e.g., `LUI` for the upper 16 bits and `ORI`/`ADDIU` for the lower 16 bits). The delinker models this relationship explicitly using paired relocation classes.

```mermaid
sequenceDiagram
  participant RelocationHighPair as "RelocationHighPair"
  participant RelocationLowPair as "RelocationLowPair"
  participant RelocationTable as "RelocationTable"
  RelocationHighPair->>RelocationLowPair: "addRelocationLo(RelocationLowPair)"
  RelocationHighPair->>RelocationHighPair: "unapplyHi(byte[], AddressSetView, DataConverter)"
  RelocationLowPair->>RelocationHighPair: "getRelocationHi()"
  RelocationHighPair->>RelocationTable: "delete(RelocationHighPair)"
  RelocationLowPair->>RelocationTable: "delete(RelocationLowPair)"
```
*Sources: `[src/main/java/ghidra/program/model/relocobj/RelocationHighPair.java:34-110]()`, `[src/main/java/ghidra/program/model/relocobj/RelocationLowPair.java:26-76]()`*

### Implementation Mechanics
* **`RelocationHighPair`**: Represents the upper half adjustment (`HI16`). It maintains an internal `List<RelocationLowPair>` tracking associated lower relocations `[src/main/java/ghidra/program/model/relocobj/RelocationHighPair.java:32]`. It provides `unapplyHi(...)` to strip high-part immediate contributions when exporting or normalizing binary buffers `[src/main/java/ghidra/program/model/relocobj/RelocationHighPair.java:84-92]`. Deleting a `RelocationHighPair` cascades deletion to all associated low pairs `[src/main/java/ghidra/program/model/relocobj/RelocationHighPair.java:74-82]`.
* **`RelocationLowPair`**: Represents the lower half adjustment (`LO16`). It holds a reference back to its parent `RelocationHighPair` and registers itself during construction via `relocationHi.addRelocationLo(this)` `[src/main/java/ghidra/program/model/relocobj/RelocationLowPair.java:26-36]`. Its target is delegated directly to the high pair's target (`[src/main/java/ghidra/program/model/relocobj/RelocationLowPair.java:59-61]`).

Sources: `[src/main/java/ghidra/program/model/relocobj/RelocationHighPair.java:25-122]()`, `[src/main/java/ghidra/program/model/relocobj/RelocationLowPair.java:18-88]()`

---

## 5. PC-Relative Relocations, Trailing Bytes, and Transparency

PC-relative relocations calculate targets relative to the instruction pointer. In some instruction set architectures, PC-relative calculations include architectural offsets (such as counting from the end of the current instruction rather than the start). 

The `Relocation` interface supports this through the `isTransparent()` default method:
```java
default public boolean isTransparent() {
    return false;
}
```
`[src/main/java/ghidra/program/model/relocobj/Relocation.java:33-36]()`

When `isTransparent()` returns `false`, trailing bytes or PC-offset adjustments are explicitly factored into addend calculations during instruction emission and symbol resolution. Transparent relocations pass through base values without altering local offset assumptions.

Sources: `[src/main/java/ghidra/program/model/relocobj/Relocation.java:33-36]()`

---

# Page: Relocation Table UI Plugin

# Relocation Table UI Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/plugin/core/relocobj/RelocationProvider.java](src/main/java/ghidra/app/plugin/core/relocobj/RelocationProvider.java)
- [src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java](src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java)
- [src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java](src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java)
- [src/main/java/ghidra/app/plugin/core/relocobj/RelocationToAddressTableRowMapper.java](src/main/java/ghidra/app/plugin/core/relocobj/RelocationToAddressTableRowMapper.java)

</details>



## Purpose and Scope
This page details the implementation of the Relocation Table UI Plugin within the `ghidra-delinker-extension`. The plugin provides an interactive, threaded table viewer inside the Ghidra user interface to inspect, filter, and navigate synthesized relocation records (`ghidra.program.model.relocobj.Relocation`) associated with a program. It integrates Ghidra's component provider framework, threaded table models, and table row mappers to bridge database-backed relocation state with the user interface.

Sources: `src/main/java/ghidra/app/plugin/core/relocobj/RelocationProvider.java:34-118`, `src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java:38-111`

---

## Plugin Lifecycle and Component Architecture

The UI subsystem centers around two primary classes: `RelocationTableSynthesizedPlugin` and `RelocationProvider`. 

`RelocationTableSynthesizedPlugin` is annotated with `@PluginInfo`, declaring it as a code viewer plugin in the `CODE_VIEWER` category (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java:38-48]()`). It listens to program activation events (`ProgramActivatedPluginEvent`) (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java:46]()`, `[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java:79-91]()`) and domain object changes (`IMAGE_BASE_CHANGED`, `RELOCATION_ADDED`, `RESTORED`) (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java:106-110]()`) to update the active program context.

`RelocationProvider` extends `ComponentProviderAdapter` (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationProvider.java:34]()`) and constructs the UI panel hierarchy, combining a `GhidraThreadedTablePanel` with a `GhidraTableFilterPanel` (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationProvider.java:68-98]()`).

```mermaid
graph TD
    Plugin["RelocationTableSynthesizedPlugin"] -->|manages| Provider["RelocationProvider"]
    Provider -->|contains| ThreadedPanel["GhidraThreadedTablePanel"]
    Provider -->|contains| FilterPanel["GhidraTableFilterPanel"]
    ThreadedPanel -->|wraps| Table["GhidraTable"]
    Table -->|uses| Model["RelocationTableModel"]
    
    subgraph "Domain & Events"
        Event["ProgramActivatedPluginEvent / DomainObjectChangedEvent"] -->|notifies| Plugin
    end
    
    Plugin -->|sets active program| Model
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Plugin,Provider,ThreadedPanel,FilterPanel,Table,Model,Event default;
```
*Figure 1: Component architecture bridging `RelocationTableSynthesizedPlugin` and `RelocationProvider`.*

Sources: `src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java:38-111`, `src/main/java/ghidra/app/plugin/core/relocobj/RelocationProvider.java:34-118`

---

## Relocation Table Model & Data Population

The `RelocationTableModel` extends `AddressBasedTableModel<RelocationRowObject>` (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:37]()`) to manage rows representing individual relocations. Each row wraps a `Relocation` object and an index via `RelocationRowObject` (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:125-133]`).

### Columns
The table descriptor configures the following visible and hidden columns (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:70-82]()`):

| Column Index | Column Name | Column Class / Implementation | Description |
| :--- | :--- | :--- | :--- |
| `0` | `MEMORY_BLOCK` | `RelocationMemoryBlockColumn` | The memory block name containing the relocation address (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:135-149]()`). |
| `1` | `RELOCATION_ADDRESS` | `AddressTableColumn` | The address in program memory where the relocation is applied (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:74-75]()`). |
| `2` | `RELOCATION_TYPE` | `RelocationTypeColumn` | The simple class name of the relocation type (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:151-163]()`). |
| `3` | `RELOCATION_NAME` | `RelocationNameColumn` | The primary symbol name at the relocation target address (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:165-179]()`). |
| Hidden | `TARGET_ADDRESS` | `RelocationTargetColumn` | The target address referenced by the relocation. |
| `4` | `RELOCATION_ADDEND` | `RelocationAddendColumn` | The addend value associated with the relocation (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:181-190]()`). |

### Data Loading Flow
When the program changes or data is reloaded, `doLoad` fetches the per-program singleton `RelocationTable` and populates the accumulator with `RelocationRowObject` instances (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:100-113]()`).

```mermaid
sequenceDiagram
    participant Program as Program
    participant TableModel as RelocationTableModel
    participant Table as GhidraTable
    
    Program->>TableModel: setProgram(Program p)
    TableModel->>TableModel: reload() / doLoad()
    TableModel->>Program: RelocationTable.get(getProgram())
    Program-->>TableModel: RelocationTable instance
    TableModel->>TableModel: Iterate Relocation records
    TableModel->>TableModel: Accumulate RelocationRowObject(r, index)
    TableModel->>Table: fireTableDataChanged()
```
*Figure 2: Data loading sequence from `Program` to `RelocationTableModel`.*

Sources: `src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableModel.java:37-210`

---

## Row Mapping and Navigation

To integrate the relocation table with Ghidra's navigation services (such as jumping to code locations or synchronizing with code browser windows), `RelocationToAddressTableRowMapper` extends `ProgramLocationTableRowMapper` (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationToAddressTableRowMapper.java:22-30]()`).

```mermaid
graph LR
    RowObj["RelocationRowObject"] -->|map()| Mapper["RelocationToAddressTableRowMapper"]
    Mapper -->|extracts| Addr["Address"]
    Addr -->|navigates via| Nav["GoToService / GhidraTable Navigation"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class RowObj,Mapper,Addr,Nav default;
```
*Figure 3: Row mapping flow from `RelocationRowObject` to `Address`.*

Additionally, `RelocationProvider` installs navigation support on the underlying `GhidraTable` using the tool's `GoToService` (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationProvider.java:81-82]()`). Actions such as `MakeProgramSelectionAction` and `SelectionNavigationAction` are added to the provider tool bar to allow operators to select program ranges corresponding to selected table rows (`[src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java:63-69]()`).

Sources: `src/main/java/ghidra/app/plugin/core/relocobj/RelocationToAddressTableRowMapper.java:22-30`, `src/main/java/ghidra/app/plugin/core/relocobj/RelocationProvider.java:81-82`, `src/main/java/ghidra/app/plugin/core/relocobj/RelocationTableSynthesizedPlugin.java:63-69`

---

# Page: Relocation Synthesis

# Relocation Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java](src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java)
- [src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/synthesizers/DataRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/synthesizers/DataRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java)

</details>



## Purpose and Scope

Relocation synthesis is the core analytical phase responsible for inspecting a compiled, stripped Ghidra `Program` and inferring the relocation entries required to delink it back into a relocatable object file. This phase bridges absolute memory addresses, raw operand values, and program references back to symbolic relocation records stored in the program's relocation table. 

As a parent page, this section provides a high-level overview of the analyzer coordination, architecture-specific instruction emitters, and data relocation synthesizers. For deep technical specifications, refer to the linked child sections.

### Relocation Synthesis Pipeline Architecture

```mermaid
graph TD
    A["RelocationTableSynthesizerAnalyzer"] -->|Discovers| B["CodeRelocationSynthesizer"]
    A -->|Discovers| C["DataRelocationSynthesizer"]
    B -->|Adapts Sinks| D["FunctionInstructionSinkCodeRelocationSynthesizer"]
    C -->|Creates Data Relocs| E["AbsoluteDataRelocationSynthesizer"]
```

Sources: `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:137-149`, `src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java:27-60`

---

## 3.1 RelocationTableSynthesizerAnalyzer

The `RelocationTableSynthesizerAnalyzer` is a Ghidra byte analyzer that orchestrates the overall relocation synthesis lifecycle [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:53-156]. It manages user-configurable analysis options such as relocatable address ranges, thunk redirection policies, and evaluation reporting behavior [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:106-123]. 

During execution, the analyzer discovers available code and data synthesizers dynamically using Ghidra's extension point mechanism (`ClassSearcher`), filtering them based on processor compatibility (`canAnalyze`) [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:137-149]. It then traverses functions and data pointers within the program memory to emit synthesized relocations.

For details, see [RelocationTableSynthesizerAnalyzer](#3.1).

Sources: `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:53-184`

---

## 3.2 Instruction Relocation Emitters

Code relocation analysis relies on template patterns and instruction sinks to evaluate instructions within functions. The `FunctionInstructionSinkCodeRelocationSynthesizer` acts as an adapter that bridges individual `FunctionInstructionSink` implementations to code relocation processing [src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java:38-92].

### Instruction Processing Sink Integration

```mermaid
graph TD
    I["Instruction"] -->|Iterated via Listing| F["FunctionInstructionSinkCodeRelocationSynthesizer"]
    F -->|Matches References| S["FunctionInstructionSink"]
    S -->|Logs Evaluation| E["EvaluationReporter"]
```

Sources: `src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java:38-92`, `src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java:28-33`

Instruction relocation emitters handle absolute, symbol-relative, and PC-relative relocations using operand matchers and multi-instruction dependency graphs (bundle relocation emitters).

For details, see [Instruction Relocation Emitters](#3.2).

Sources: `src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java:38-92`, `src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java:28-33`

---

## 3.3 Architecture Synthesizers

Different CPU architectures require specialized relocation rules due to varying instruction encoding schemes, addressing modes, and register conventions. Architecture-specific synthesizers handle complex patterns such as MIPS split-immediates (`HI16`/`LO16`), absolute jumps (`MIPS26`), global pointer relative addressing (`GPREL16`), branch delay slots, and x86-specific relative/absolute addressing variants.

For details, see [Architecture Synthesizers](#3.3).

Sources: `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:137-149`

---

## 3.4 Data Relocation Synthesis & Utilities

Data pointers and initialized constants are processed independently from code instructions. The `AbsoluteDataRelocationSynthesizer` evaluates initialized memory data pointers, resolving target addresses and emitting absolute data relocations [src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java:27-60]. 

This subsystem also provides utility classes such as `RelocationTarget` for mapping pointer destinations, `EvaluationReporter` for debugging failed synthesis passes, and various relocation predicates.

For details, see [Data Relocation Synthesis & Utilities](#3.4).

Sources: `src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java:27-60`

---

# Page: RelocationTableSynthesizerAnalyzer

# RelocationTableSynthesizerAnalyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java](src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java)
- [src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/synthesizers/DataRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/synthesizers/DataRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java)

</details>



## Purpose and Scope

The `RelocationTableSynthesizerAnalyzer` is a Ghidra `AbstractAnalyzer` responsible for scanning stripped binaries, discovering architecture-specific synthesizers via extension points, and programmatically reconstructing relocation tables (`RelocationTable`) [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:30-53](). This page documents its lifecycle, configuration options (including address ranges, thunk redirection, and evaluation reporting policies), dynamic synthesizer discovery mechanisms, and the program traversal loop that drives code and data relocation synthesis [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:54-184]().

Sources:
- `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java` [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:30-184]()

---

## Analyzer Lifecycle and Configuration Options

`RelocationTableSynthesizerAnalyzer` is instantiated as a byte analyzer (`AnalyzerType.BYTE_ANALYZER`), defaulting to disabled enablement with low analysis priority (`AnalysisPriority.LOW_PRIORITY`) [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:129-135](). It supports one-time manual execution [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:135]().

### Configuration Options

The analyzer exposes three user-configurable options within Ghidra's analysis options framework:

1. **Relocatable address ranges** (`OPTION_NAME_RELOCATABLE_ADDRESS_RANGES`): Defines an `AddressSetView` constraint of eligible targets for relocations [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:106-110](). If unconfigured or empty, the entire program address space is treated as relocatable [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:109-110](). Custom editing is supported via `AddressSetPropertyEditor` [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:71-100]().
2. **Redirect thunks to targets** (`OPTION_NAME_REDIRECT_THUNKS_TO_TARGETS`): A boolean toggle (`redirectThunksToTargets`) determining whether relocations targeting function thunks are automatically redirected to their underlying destination targets [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:112-117, 126]().
3. **Evaluation report policy** (`OPTION_NAME_EVALUATION_REPORT_POLICY`): Governs when internal evaluation diagnostics are dumped to the message log [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:118-123](). Controlled by the `EvaluationReportPolicy` enum [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:54-69]:
   - `NEVER`: Suppresses evaluation dumps [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:55]().
   - `ON_FAILURE`: Dumps evaluation data only when relocation synthesis fails for an interesting reference [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:56]().
   - `ALWAYS`: Unconditionally dumps evaluation reports [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:57]().

```mermaid
title "RelocationTableSynthesizerAnalyzer Configuration and Lifecycle"
graph TD
    A["UserTriggerAnalysis"] --> B["RelocationTableSynthesizerAnalyzer"]
    B --> C["AddressSetPropertyEditor"]
    B --> D["EvaluationReportPolicy"]
    
    subgraph "Options"
    C --> C1["RelocatableAddressRanges"]
    B --> B2["RedirectThunksToTargets"]
    D --> D1["NEVER"]
    D --> D2["ON_FAILURE"]
    D --> D3["ALWAYS"]
    end
```

Sources:
- `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java` [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:30-135]()

---

## Synthesizer Discovery

The analyzer discovers architecture- and data-specific relocation handlers dynamically at runtime using Ghidra's `ClassSearcher` utility [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:49]().

- **Code Relocation Synthesizers**: `getCodeSynthesizers(Program program)` queries all implementations of `CodeRelocationSynthesizer` and filters them using `canAnalyze(program)` [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:137-142](). The interface contract requires implementing `process(...)` [src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java:28-33]().
- **Data Relocation Synthesizers**: `getDataSynthesizers(Program program)` queries implementations of `DataRelocationSynthesizer` filtered by `canAnalyze(program)` [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:144-149](). The interface contract defines pointer processing behavior [src/main/java/ghidra/app/analyzers/relocations/synthesizers/DataRelocationSynthesizer.java:27-32]().

```mermaid
title "Synthesizer Discovery Architecture"
graph TD
    subcode["Code Synthesizer Discovery"]
    CC["RelocationTableSynthesizerAnalyzer.getCodeSynthesizers"] --> CS["ClassSearcher.getInstances(CodeRelocationSynthesizer.class)"]
    CS --> CF["Stream.filter(s.canAnalyze(program))"]
    CF --> CR["List<CodeRelocationSynthesizer>"]

    subdata["Data Synthesizer Discovery"]
    DC["RelocationTableSynthesizerAnalyzer.getDataSynthesizers"] --> DS["ClassSearcher.getInstances(DataRelocationSynthesizer.class)"]
    DS --> DF["Stream.filter(s.canAnalyze(program))"]
    DF --> DR["List<DataRelocationSynthesizer>"]
```

Sources:
- `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java` [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:137-149]()
- `src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java` [src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java:28-33]()
- `src/main/java/ghidra/app/analyzers/relocations/synthesizers/DataRelocationSynthesizer.java` [src/main/java/ghidra/app/analyzers/relocations/synthesizers/DataRelocationSynthesizer.java:27-32]()

---

## Program Traversal and Analysis Pipeline

When the analysis job is invoked via `added(Program program, AddressSetView set, TaskMonitor monitor, MessageLog log)`, the analyzer executes the following sequence [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:151-184]():

1. Retrieves the program-level `RelocationTable` singleton and clears existing entries within the target address set view `set` [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:154-155]().
2. Initializes the relocatable targets view (`relocatableTargets`) [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:161-163]().
3. Resolves applicable code and data synthesizers; logs warnings if lists are empty [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:165-174]().
4. Computes work size metrics and initializes progress tracking monitors [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:176-180]().
5. Iterates over identified functions and data entities, passing instructions through adapters such as `FunctionInstructionSinkCodeRelocationSynthesizer` [src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java:38-86]() and pointers through data synthesizers like `AbsoluteDataRelocationSynthesizer` [src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java:27-55]().

```mermaid
title "Analysis Pipeline Execution Flow"
graph TD
    Start["RelocationTableSynthesizerAnalyzer.added"] --> Clear["RelocationTable.get(program).clear(set)"]
    Clear --> Discover["Discover Synthesizers (Code & Data)"]
    Discover --> MonitorInit["Initialize TaskMonitor Progress"]
    MonitorInit --> Loop["Iterate Functions & Data"]
    
    subgraph "Execution Loop"
    Loop --> CodeSynth["CodeSynthesizer.process(...)"]
    Loop --> DataSynth["AbsoluteDataRelocationSynthesizer.process(...)"]
    CodeSynth --> SinkCheck["FunctionInstructionSinkCodeRelocationSynthesizer"]
    DataSynth --> AbsAdd["RelocationTable.addAbsolute(...)"]
    end
    
    SinkCheck --> Complete["Analysis Completed"]
    AbsAdd --> Complete
```

Sources:
- `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java` [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:151-184]()
- `src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java` [src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java:27-55]()
- `src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java` [src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java:38-86]()

---

# Page: Instruction Relocation Emitters

# Instruction Relocation Emitters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/analyzers/relocations/emitters/AbsoluteInstructionRelocationEmitter.java](src/main/java/ghidra/app/analyzers/relocations/emitters/AbsoluteInstructionRelocationEmitter.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/InstructionRelocationEmitter.java](src/main/java/ghidra/app/analyzers/relocations/emitters/InstructionRelocationEmitter.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/RelativeCurrentInstructionRelocationEmitter.java](src/main/java/ghidra/app/analyzers/relocations/emitters/RelativeCurrentInstructionRelocationEmitter.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/RelativeNextInstructionRelocationEmitter.java](src/main/java/ghidra/app/analyzers/relocations/emitters/RelativeNextInstructionRelocationEmitter.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/SymbolRelativeInstructionRelocationEmitter.java](src/main/java/ghidra/app/analyzers/relocations/emitters/SymbolRelativeInstructionRelocationEmitter.java)

</details>



## Purpose and Scope

This section covers the architecture and implementation of instruction-level relocation emitters in the `ghidra-delinker-extension`. The core subsystem bridges Ghidra's program analysis data with the synthesized relocation table by inspecting individual instructions, matching operand patterns, evaluating reference targets, and emitting appropriate relocation entries.

As a parent page, this document provides a high-level architectural overview of single-instruction emitters, operand matchers, and evaluation sinks. For multi-instruction bundles and complex register-dependency evaluations, see [Bundle Relocation Emitter](#3.2.1).

---

## The Template Pattern and Sink Architecture

The foundation of single-instruction relocation processing is the `FunctionInstructionSink` interface, implemented centrally by the `InstructionRelocationEmitter` abstract base class [src/main/java/ghidra/app/analyzers/relocations/emitters/InstructionRelocationEmitter.java:44](). This class handles the boilerplate of iterating over instruction references, matching operands, and running validation checks, leaving subclass implementations to focus strictly on evaluation logic and relocation emission.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Sink["Function Instruction Sink"]
        Emitter["Instruction Relocation Emitter"]
        Match["Operand Matcher"]
    end
    subgraph "Code Entity Space"
        GIS["FunctionInstructionSink"] --> IRE["InstructionRelocationEmitter"]
        IRE --> OM["OperandMatcher"]
        IRE --> RT["RelocationTarget"]
    end
    Sink --> GIS
    Emitter --> IRE
    Match --> OM
    style GIS fill:#fff,stroke:#333,stroke-width:2px
    style IRE fill:#fff,stroke:#333,stroke-width:2px
    style OM fill:#fff,stroke:#333,stroke-width:2px
    style RT fill:#fff,stroke:#333,stroke-width:2px
```

*Sources:* `src/main/java/ghidra/app/analyzers/relocations/emitters/InstructionRelocationEmitter.java`

---

## Absolute, Symbol-Relative, and PC-Relative Emitters

Subclasses of `InstructionRelocationEmitter` specialize in specific relocation addressing modes. Each emitter implements hooks for evaluating whether an instruction operand corresponds to a valid reference target and adding the resulting entry to the `RelocationTable`.

- **Absolute Emitters**: `AbsoluteInstructionRelocationEmitter` matches operands that store absolute memory addresses, verifying that the destination matches the decoded immediate value [src/main/java/ghidra/app/analyzers/relocations/emitters/AbsoluteInstructionRelocationEmitter.java:29-46]().
- **Symbol-Relative Emitters**: `SymbolRelativeInstructionRelocationEmitter` calculates offsets relative to a specific base `Symbol` origin rather than the program base [src/main/java/ghidra/app/analyzers/relocations/emitters/SymbolRelativeInstructionRelocationEmitter.java:30-54]().
- **PC-Relative Emitters**: `RelativeCurrentInstructionRelocationEmitter` and `RelativeNextInstructionRelocationEmitter` handle program counter relative addressing, factoring in instruction length and position offsets [src/main/java/ghidra/app/analyzers/relocations/emitters/RelativeCurrentInstructionRelocationEmitter.java:29-50](), [src/main/java/ghidra/app/analyzers/relocations/emitters/RelativeNextInstructionRelocationEmitter.java:29-50]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Abs["Absolute Emitter"]
        Sym["Symbol Relative Emitter"]
        PC["PC Relative Emitter"]
    end
    subgraph "Code Entity Space"
        AI["AbsoluteInstructionRelocationEmitter"] --> |"addAbsolute"| RT["RelocationTable"]
        SI["SymbolRelativeInstructionRelocationEmitter"] --> |"addRelativeSymbol"| RT
        RCI["RelativeCurrentInstructionRelocationEmitter"] --> |"addRelativePC"| RT
        RNI["RelativeNextInstructionRelocationEmitter"] --> |"addRelativePC"| RT
    end
    Abs --> AI
    Sym --> SI
    PC --> RCI
    PC --> RNI
    style AI fill:#fff,stroke:#333,stroke-width:2px
    style SI fill:#fff,stroke:#333,stroke-width:2px
    style RCI fill:#fff,stroke:#333,stroke-width:2px
    style RNI fill:#fff,stroke:#333,stroke-width:2px
    style RT fill:#fff,stroke:#333,stroke-width:2px
```

*Sources:* `src/main/java/ghidra/app/analyzers/relocations/emitters/AbsoluteInstructionRelocationEmitter.java`, `src/main/java/ghidra/app/analyzers/relocations/emitters/SymbolRelativeInstructionRelocationEmitter.java`, `src/main/java/ghidra/app/analyzers/relocations/emitters/RelativeCurrentInstructionRelocationEmitter.java`, `src/main/java/ghidra/app/analyzers/relocations/emitters/RelativeNextInstructionRelocationEmitter.java`

---

## Operand Matchers and Evaluation

Emitters rely on collections of `OperandMatcher` instances to isolate bits and values within instruction structures [src/main/java/ghidra/app/analyzers/relocations/emitters/InstructionRelocationEmitter.java:117](). When an operand matches a known bitmask and offset pattern, an `OperandMatch` object is produced containing the extracted immediate value and bitmask configuration.

The evaluation phase passes this match along with the `RelocationTarget` and reference data to verify correctness [src/main/java/ghidra/app/analyzers/relocations/emitters/InstructionRelocationEmitter.java:113-134](). Evaluations are recorded through the `EvaluationReporter` utility to assist debugging and generate coverage reports during analysis [src/main/java/ghidra/app/analyzers/relocations/emitters/InstructionRelocationEmitter.java:136-139]().

*Sources:* `src/main/java/ghidra/app/analyzers/relocations/emitters/InstructionRelocationEmitter.java`

---

## Multi-Instruction Relocations

While single-instruction emitters cover standard addressing patterns, architectures like MIPS frequently split 32-bit constants across instruction pairs (e.g., `LUI` and `ORI` or `LW`/`SW` pairs). Such scenarios require tracking register dependencies, evaluating dependency roots, and managing basic-block states across multiple instructions.

For details on multi-instruction handling, register dependency graphs, and basic-block state evaluation, see [Bundle Relocation Emitter](#3.2.1).

---

# Page: Bundle Relocation Emitter

# Bundle Relocation Emitter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java](src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java](src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java)

</details>



## Purpose and Scope

RISC instruction sets typically cannot embed a full pointer-sized integer constant within a single instruction. When a compiler avoids constant pools, pointers are loaded piecewise across multiple instructions, requiring coordinated relocations to fix up immediates. While Ghidra resolves these references via symbolic execution, the original relocation sites must be reconstructed for delinking. 

The `BundleRelocationEmitter` abstract class streamlines the processing of multi-instruction relocations by constructing register dependency graphs, maintaining basic-block state, and evaluating root instructions against known relocation targets [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:44-58]().

---

## Architecture of `BundleRelocationEmitter`

`BundleRelocationEmitter` implements the `FunctionInstructionSink` interface to process instructions within a function in ascending address order [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:58](), [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java:24-29]().

### The `Node` Data Structure

To track register lineage across instruction streams, `BundleRelocationEmitter` defines an inner `Node` class that represents a node in a register dependency graph [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:59-68](). Each `Node` encapsulates:
- An instruction (`Instruction instruction`) [src/main/java/ghidra/app/analyzon/relocations/emitters/BundleRelocationEmitter.java:60]().
- An output register (`Register output`) [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:61]().
- A list of child dependency nodes (`List<Node> children`) [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:62]().

It also provides a helper `dumpGraph(int indentLevel)` method for debugging and reporting dependency structures [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:82-100]().

```mermaid
graph TD
    classDef default font-family:monospace;
    
    NodeClass["Node (BundleRelocationEmitter.java:59)"] --> InstField["instruction: Instruction"]
    NodeClass --> RegField["output: Register"]
    NodeClass --> ChildrenField["children: List<Node>"]
    NodeClass --> DumpMethod["dumpGraph(int indentLevel)"]

    Sources: src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:59-101
```
Sources: [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:59-101]()

---

## Processing Flow and Basic-Block State

The emitter maintains basic-block boundaries using Ghidra's `BasicBlockModel` (`codeBlockModel`) and tracks register definition states per code block via `codeBlockRegisterNodes` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:111-113]().

When `process(Instruction instruction)` is invoked:
1. The register nodes for the instruction are fetched using `getRegisterNodesForInstruction(instruction)` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:151]().
2. The emitter inspects all outgoing references from the instruction address via `program.getReferenceManager().getReferencesFrom(fromAddress)` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:156]().
3. It filters interesting references using `isReferenceInteresting(reference, analyzer)` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:157](), [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java:31-40]().
4. For each valid relocation target, input and output operands are mapped to child dependency nodes [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:165-178]().
5. A root `Node` is instantiated and evaluated via `evaluateRoot(reference, target, node)` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:180-181]().
6. Results are recorded using `EvaluationReporter` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:182-184](), and register states are updated [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:189]().

```mermaid
graph TD
    classDef default font-family:monospace;

    Process["BundleRelocationEmitter.process(Instruction)"] --> GetNodes["getRegisterNodesForInstruction"]
    Process --> CheckRefs["ReferenceManager.getReferencesFrom"]
    CheckRefs --> Filter["isReferenceInteresting"]
    Filter --> BuildDeps["Build Register Dependency Node Tree"]
    BuildDeps --> EvalRoot["evaluateRoot(Reference, RelocationTarget, Node)"]
    EvalRoot --> Report["EvaluationReporter.add"]
    EvalRoot --> UpdateState["updateRegisterNodes"]

    Sources: src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:149-192
```
Sources: [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:149-192]()

---

## Natural Language to Code Entity Mapping

The following diagram bridges the conceptual model of multi-instruction bundle relocation processing to concrete classes and methods in the codebase.

```mermaid
graph TB
    classDef default font-family:monospace;

    sub0["Conceptual: Sink Processing"] -->|implements| sub1["FunctionInstructionSink.process"]
    sub2["Conceptual: Bundle Relocation Emitter"] -->|extends| sub3["BundleRelocationEmitter"]
    sub4["Conceptual: Dependency Graph Node"] -->|defined as| sub5["BundleRelocationEmitter$Node"]
    sub6["Conceptual: Target Resolution"] -->|invokes| sub7["RelocationTarget.get"]
    sub8["Conceptual: MIPS HI16/LO16 Handling"] -->|extends| sub9["MIPS_HI16LO16_BundleRelocationEmitter"]

    Sources: src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:58-68, src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java:27-29, src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156
```
Sources: [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:58-68](), [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java:27-29](), [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156]()

---

## Subclass Implementation: MIPS HI16/LO16 Emitter

Architecture-specific extensions inherit from `BundleRelocationEmitter` to handle instruction pairs such as MIPS `lui` (load upper immediate) combined with `addiu`, `addu`, or load/store instructions using offset fields [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156-165](). 

`MIPS_HI16LO16_BundleRelocationEmitter` overrides `evaluateRoot` to inspect the instruction graph, verify register dependencies across the high and low parts, compute the appropriate addend, and emit high-pair relocations into the program's `RelocationTable`.

Sources: [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:44-193](), [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156-165]()

---

# Page: Architecture Synthesizers

# Architecture Synthesizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java](src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java](src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java)

</details>



This leaf page details the implementation of architecture-specific relocation synthesizers within the `ghidra-delinker-extension`. Architecture synthesizers bridge the gap between high-level architectural instruction semantics and low-level synthesized relocation tables by inspecting function instruction streams, evaluating operand constraints, and emitting appropriate relocation records.

---

## 1. Overview of Architecture Synthesizers

Architecture synthesizers extend `FunctionInstructionSinkCodeRelocationSynthesizer` and are responsible for instantiating architecture-specific instruction emitters (`FunctionInstructionSink` implementations) for individual functions [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:41-122](), [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:65-66](). They analyze instruction streams in ascending address order, inspect references against relocatable address sets, and handle complex addressing modes or multi-instruction sequences.

```mermaid
graph TD
    sub5["RelocationTableSynthesizerAnalyzer"] -->|discovers| sub4["MipsCodeRelocationSynthesizer"]
    sub5 -->|discovers| sub3["X86CodeRelocationSynthesizer"]
    sub4 -->|creates| sub2["MIPS_26_InstructionRelocationEmitter"]
    sub4 -->|creates| sub1["MIPS_HI16LO16_BundleRelocationEmitter"]
    sub3 -->|creates| sub0["X86InstructionAbsoluteRelocationEmitter"]
    sub3 -->|creates| sub7["X86InstructionRelativeRelocationEmitter"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:41-130](), [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:65-154]() *

---

## 2. x86 Architecture Synthesizer

The x86 architecture synthesizer (`X86CodeRelocationSynthesizer`) targets x86-based binaries by matching processor types and establishing absolute and relative instruction relocation emitters [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:41-130]().

### 2.1 Implementation Details
* **Processor Detection**: `canAnalyze(Program program)` checks if the processor matches `x86` [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:125-130]().
* **Absolute Emitter**: `X86InstructionAbsoluteRelocationEmitter` handles absolute address references inside instructions using specialized sliding and prefixed operand matchers (`X86PrefixedOperandMatcher`) that account for instruction prefixes (ModR/M and SIB bytes) [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:42-89]().
* **Relative Emitter**: `X86InstructionRelativeRelocationEmitter` emits PC-relative relocations for 1-byte, 2-byte, and 4-byte signed offsets [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:91-110]().

```mermaid
graph TD
    classDef default stroke:#000,fill:#fff;
    X86CodeRelocationSynthesizer["X86CodeRelocationSynthesizer"] -->|instantiates| Abs["X86InstructionAbsoluteRelocationEmitter"]
    X86CodeRelocationSynthesizer -->|instantiates| Rel["X86InstructionRelativeRelocationEmitter"]
    Abs -->|uses| Prefixed["X86PrefixedOperandMatcher"]
    Prefixed -->|extends| Sliding["SlidingOperandMatcher"]
    Rel -->|uses| Signed["SignedOperandMatchers"]
```
*Sources: [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:41-130]()*

---

## 3. MIPS Architecture Synthesizer

The MIPS architecture synthesizer (`MipsCodeRelocationSynthesizer`) covers `MIPS`, `PSX`, and `MIPS-R5900` processor variants [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:65-70](). It handles complex RISC relocation patterns including 26-bit jumps, GP-relative offsets, and multi-instruction high/low register loads (`HI16/LO16`).

### 3.1 Key Components
* **GP Symbol Pattern**: `GP_SYMBOLS_PATTERN` identifies global pointer symbols (`_gp`, `_gp_rel`, etc.) to correctly isolate GP-relative addressing [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:67-68]().
* **MIPS_26 Emitter**: `MIPS_26_InstructionRelocationEmitter` matches J-type instructions, accounts for endianness via `JtypeOperandMatcher`, validates 26-bit word-aligned targets, and handles branch delay slot shifts [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:72-154]().
* **HI16/LO16 Bundle Emitter**: `MIPS_HI16LO16_BundleRelocationEmitter` manages multi-instruction register dependency graphs to connect `lui` upper-half immediates with subsequent arithmetic instructions (`addiu`, `addu`, etc.) [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156-165]().

```mermaid
graph TD
    classDef default stroke:#000,fill:#fff;
    MipsSynth["MipsCodeRelocationSynthesizer"] -->|creates| Mips26["MIPS_26_InstructionRelocationEmitter"]
    MipsSynth -->|creates| HiLo["MIPS_HI16LO16_BundleRelocationEmitter"]
    Mips26 -->|matches| JType["JtypeOperandMatcher"]
    HiLo -->|inherits| Bundle["BundleRelocationEmitter"]
```
*Sources: [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:65-165]()*

---

## 4. Multi-Instruction Bundle Relocation Emission

RISC architectures often load pointer-sized constants across multiple instructions without embedding them in a constant pool. `BundleRelocationEmitter` streamlines tracking these register dependencies across basic blocks [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:44-58]().

### 4.1 Implementation & Data Flow
* **Dependency Graph (`Node`)**: Represents instructions, output registers, and child instruction dependencies in a tree structure [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:59-101]().
* **Evaluation (`process`)**: Iterates through instructions, builds register state maps per basic block, collects references, constructs dependency nodes, and invokes root evaluation logic [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:149-192]().

```mermaid
graph TD
    classDef default stroke:#000,fill:#fff;
    Proc["FunctionInstructionSink.process"] -->|inspects| Inst["Instruction"]
    Inst -->|queries| Refs["ReferenceManager.getReferencesFrom"]
    Refs -->|filters| Interesting["isReferenceInteresting"]
    Interesting -->|builds| Graph["Node Register Dependency Graph"]
    Graph -->|evaluates| Eval["BundleRelocationEmitter.evaluateRoot"]
    Eval -->|reports| Reporter["EvaluationReporter"]
```
*Sources: [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:148-192](), [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java:27-41]()*

---

# Page: Data Relocation Synthesis & Utilities

# Data Relocation Synthesis & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java](src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java)
- [src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/utils/EvaluationReporter.java](src/main/java/ghidra/app/analyzers/relocations/utils/EvaluationReporter.java)
- [src/main/java/ghidra/app/analyzers/relocations/utils/RelocationTarget.java](src/main/java/ghidra/app/analyzers/relocations/utils/RelocationTarget.java)
- [src/main/java/ghidra/app/util/predicates/relocations/TrimSuperfluousRelativePC.java](src/main/java/ghidra/app/util/predicates/relocations/TrimSuperfluousRelativePC.java)

</details>



## Purpose and Scope
This section covers the data relocation synthesis mechanism, target resolution utilities, evaluation and reporting systems, and relocation filtering predicates used by the `ghidra-delinker-extension`. Specifically, it details `AbsoluteDataRelocationSynthesizer`, `RelocationTarget`, `EvaluationReporter`, and relocation pruning predicates like `TrimSuperfluousRelativePC`. These components ensure that data pointers (such as global pointers, vtables, and address constants) within stripped binaries are correctly identified, normalized against symbol tables, and transformed into absolute relocations ready for object file export.

---

## 1. Absolute Data Relocation Synthesizer
The `AbsoluteDataRelocationSynthesizer` class is responsible for identifying and creating absolute relocations for initialized data pointers (`Data` listings) within a program [src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java:27-60]().

### Implementation & Data Flow
When the `RelocationTableSynthesizerAnalyzer` runs across a binary, it passes initialized `Data` units to data relocation synthesizers via `DataRelocationSynthesizer.process(...)`. 

```
+-----------------------------------+
| RelocationTableSynthesizerAnalyzer|
+-----------------------------------+
                  |
                  | calls process(analyzer, pointer, monitor, log)
                  v
+---------------------------------------------------+
| AbsoluteDataRelocationSynthesizer                 |
|  - checks pointer.isInitializedMemory()           |
|  - extracts fromAddress = pointer.getAddress()    |
|  - extracts toAddress = pointer.getValue()        |
+---------------------------------------------------+
                  |
                  | RelocationTarget.find(...)
                  v
+---------------------------------------------------+
| RelocationTarget                                  |
|  - resolves reference & symbol base               |
|  - computes offset & destination                  |
+---------------------------------------------------+
                  |
                  | analyzer.getFinalRelocationTarget(...)
                  v
+---------------------------------------------------+
| RelocationTable                                   |
|  - addAbsolute(fromAddress, length, dest, offset) |
+---------------------------------------------------+
```

Sources:
- `src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java`
- `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java`

---

## 2. Relocation Target Resolution (`RelocationTarget`)
`RelocationTarget` acts as an abstraction helper that maps arbitrary pointer values and Ghidra references back to symbolic bases and byte offsets [src/main/java/ghidra/app/analyzers/relocations/utils/RelocationTarget.java:23-91]().

### Key Methods and Fields
- **Fields**: `address` (symbol base address), `offset` (byte offset from base), and `destination` (target address) [src/main/java/ghidra/app/analyzers/relocations/utils/RelocationTarget.java:24-26]().
- `RelocationTarget.find(Program program, Address fromAddress, Address toAddress)`: Scans references originating at `fromAddress` matching `toAddress` [src/main/java/ghidra/app/analyzers/relocations/utils/RelocationTarget.java:56-64]().
- `RelocationTarget.get(Program program, Reference reference)`: Normalizes offset references, finds code units, handles `OffsetReference` base addresses, and verifies that a primary symbol exists at the target address [src/main/java/ghidra/app/analyzers/relocations/utils/RelocationTarget.java:66-90]().

Sources:
- `src/main/java/ghidra/app/analyzers/relocations/utils/RelocationTarget.java`

---

## 3. Evaluation Reporting (`EvaluationReporter`)
`EvaluationReporter` collects and formats evaluation logs during relocation synthesis and instruction matching [src/main/java/ghidra/app/analyzers/relocations/utils/EvaluationReporter.java:21-57]().

### Report Formatting & Policies
Reports record whether an evaluation succeeded or failed using unicode status indicators (`✅` / `❌`), along with contextual tags, target destination addresses, and custom formatting strings [src/main/java/ghidra/app/analyzers/relocations/utils/EvaluationReporter.java:22-40](). The analyzer controls when these reports are dumped based on `EvaluationReportPolicy`:
- `NEVER`: Suppresses evaluation reports entirely [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:55]().
- `ON_FAILURE`: Dumps evaluation logs only when a relocation synthesis fails [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:56]().
- `ALWAYS`: Unconditionally dumps evaluation logs [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:57]().

Sources:
- `src/main/java/ghidra/app/analyzers/relocations/utils/EvaluationReporter.java`
- `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java`

---

## 4. Relocation Predicates & Filtering
Relocation predicates filter synthesized relocations before object file emission. A prominent example is `TrimSuperfluousRelativePC` [src/main/java/ghidra/app/util/predicates/relocations/TrimSuperfluousRelativePC.java:29-70]().

### `TrimSuperfluousRelativePC`
This predicate tests whether a `RelocationRelativePC` is transparent and superfluous within a given address selection [src/main/java/ghidra/app/util/predicates/relocations/TrimSuperfluousRelativePC.java:39-69](). If a PC-relative relocation targets an internal address within the same exported object selection and does not cross external symbol boundaries, it can be safely trimmed from the relocation table.

Sources:
- `src/main/java/ghidra/app/util/predicates/relocations/TrimSuperfluousRelativePC.java`

---

## Summary Diagram

```mermaid
graph TD
    sub5["AbsoluteDataRelocationSynthesizer"]
    sub2["RelocationTarget"]
    sub3["EvaluationReporter"]
    sub4["TrimSuperfluousRelativePC"]
    sub1["RelocationTableSynthesizerAnalyzer"]

    sub1 -->|"invokes process()"| sub5
    sub5 -->|"RelocationTarget.find()"| sub2
    sub1 -->|"evaluates policy"| sub3
    sub1 -->|"filters output"| sub4
```

Sources:
- `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java`
- `src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java`
- `src/main/java/ghidra/app/analyzers/relocations/utils/RelocationTarget.java`
- `src/main/java/ghidra/app/analyzers/relocations/utils/EvaluationReporter.java`
- `src/main/java/ghidra/app/util/predicates/relocations/TrimSuperfluousRelativePC.java`

---

# Page: Object File Exporters

# Object File Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ExtensionPoint.manifest](data/ExtensionPoint.manifest)
- [src/main/java/ghidra/app/util/ProgramUtil.java](src/main/java/ghidra/app/util/ProgramUtil.java)
- [src/main/java/ghidra/app/util/SymbolPreference.java](src/main/java/ghidra/app/util/SymbolPreference.java)
- [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java)

</details>



## Purpose and Scope

The object file exporters subsystem transforms delinked Ghidra program segments and their synthesized relocation tables into standard, linkable object file formats (`.o` and `.obj`). Leveraging the vendored binary-file-toolkit (`bft`) library, the extension supports generating ELF, COFF, and OMF object files across multiple instruction set architectures (x86, x86_64, MIPS). 

This page provides a high-level architectural overview of the exporter pipeline, format-specific exporters, relocation table builders, and symbol handling options. For detailed implementation mechanics, refer to the child sections linked below:

- [ELF and COFF Exporters](#4.1) — Section building, symbol/string tables, header options, export pipeline for `.o` and `.obj` files.
- [OMF Exporter](#4.2) — `OmfRelocatableObjectExporter`: `THEADR`/`LNAMES`/`SEGDEF`/`EXTDEF`/`PUBDEF`/`LIDATA`/`FIXUPP` record emission.
- [Relocation Table Builders](#4.3) — Per-architecture builders for ELF (x86-32/64, MIPS), COFF (x86-32/64) and OMF (x86-32), plus the `ExtensionPoint` manifest.
- [Symbols, Visibility and Export Options](#4.4) — `SymbolPreference` mangling schemes, symbol information collection, visibility predicates, drop-down option helpers, `ProgramUtil`.

Sources: `[README.md:14-21]()`, `[data/ExtensionPoint.manifest:1-5]()`

---

## 4.1 ELF and COFF Exporters

The ELF and COFF exporters take a user-selected address range from a Ghidra program and serialize it into standard Unix (`ElfRelocatableObjectExporter`) or Windows (`CoffRelocatableObjectExporter`) relocatable object containers. These exporters configure machine architectures, section flags, symbol visibility options, and string tables through Ghidra's exporter option dialogs.

`ElfRelocatableObjectExporter` manages section building via `bft` classes such as `ElfProgBits`, `ElfSymbolTable`, and `ElfRelaTable` `[src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:69-115]().` Similarly, `CoffRelocatableObjectExporter` structures COFF sections, symbol tables, and header attributes corresponding to target architectures like `IMAGE_FILE_MACHINE_I386` and `IMAGE_FILE_MACHINE_AMD64` `[src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:68-107]().`

For details, see [ELF and COFF Exporters](#4.1).

Sources: `[src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:1-159](), [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:1-174]()`

---

## 4.2 OMF Exporter

The Intel Object Module Format (OMF) exporter (`OmfRelocatableObjectExporter`) generates legacy object modules (typically used in 16/32-bit DOS and embedded development). OMF output is stream-oriented, requiring record-by-record emission rather than a contiguous section header layout.

The internal helper class `OmfBuilder` handles sequential generation of OMF records, including module headers (`THEADR`), logical names (`LNAMES`), segment definitions (`SEGDEF`), external references (`EXTDEF`), public symbol definitions (`PUBDEF`), initialized/uninitialized data blocks (`LIDATA`), and fixup records (`FIXUPP`) `[src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:82-140]()`.

For details, see [OMF Exporter](#4.2).

Sources: `[src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:1-185]()`

---

## 4.3 Relocation Table Builders

Relocation table builders bridge Ghidra's abstract relocation model (`RelocationAbsolute`, `RelocationRelativePC`, etc.) to format-specific relocation structures. The extension uses Ghidra's `ExtensionPoint` mechanism to dynamically discover architecture-specific builders listed in `data/ExtensionPoint.manifest` `[data/ExtensionPoint.manifest:1-5]()`.

Builders such as `X86_64_ElfRelocationTableBuilder` and `X86_32_OmfRelocationTableBuilder` iterate over synthesized relocations for a given section, compute appropriate byte-level adjustments and target references, patch the section data bytes, and append corresponding relocation/fixup table entries `[src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java:44-68](), [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:41-64]()`.

For details, see [Relocation Table Builders](#4.3).

Sources: `[data/ExtensionPoint.manifest:1-5](), [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java:1-134](), [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java:1-95](), [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:1-182]()`

---

## 4.4 Symbols, Visibility and Export Options

Exporting object files requires gathering symbols located inside exported address ranges and resolving naming collisions or mangled representations. The `SymbolPreference` enum provides strategies (`PRIMARY`, `MSVC`, and `ITANIUM_ABI`) for selecting preferred symbol aliases from a candidate collection `[src/main/java/ghidra/app/util/SymbolPreference.java:22-74]()`.

Additionally, utilities in `ProgramUtil` collect section and external symbols, apply visibility predicates (such as filtering dynamic or function-scoped symbols), and handle byte array extraction and patching across address set views `[src/main/java/ghidra/app/util/ProgramUtil.java:64-173]()`.

For details, see [Symbols, Visibility and Export Options](#4.4).

Sources: `[src/main/java/ghidra/app/util/SymbolPreference.java:1-74](), [src/main/java/ghidra/app/util/ProgramUtil.java:1-173]()`

---

## Exporter Architecture Overview

```mermaid
graph TD
    Program["Program Database"] --> Exporter["Exporter (Base Class)"]
    
    Exporter --> ElfExp["ElfRelocatableObjectExporter"]
    Exporter --> CoffExp["CoffRelocatableObjectExporter"]
    Exporter --> OmfExp["OmfRelocatableObjectExporter"]
    
    ElfExp --> ElfBuilder["ElfRelocationTableBuilder (ExtensionPoint)"]
    CoffExp --> CoffBuilder["CoffRelocationTableBuilder (ExtensionPoint)"]
    OmfExp --> OmfBuilder["OmfRelocationTableBuilder (ExtensionPoint)"]
    
    ElfBuilder --> BFT["binary-file-toolkit (bft)"]
    CoffBuilder --> BFT
    OmfBuilder --> BFT
    
    SymbolPref["SymbolPreference"] -.-> ElfExp
    SymbolPref -.-> CoffExp
    SymbolPref -.-> OmfExp

    subcode["Code Entities"]
    style subcode fill:none,stroke:none
```

Sources: `[src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:94-115](), [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:85-107](), [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:79-140](), [src/main/java/ghidra/app/util/SymbolPreference.java:22-37](), [data/ExtensionPoint.manifest:1-5]()`

---

# Page: ELF and COFF Exporters

# ELF and COFF Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/util/ProgramUtil.java](src/main/java/ghidra/app/util/ProgramUtil.java)
- [src/main/java/ghidra/app/util/SymbolPreference.java](src/main/java/ghidra/app/util/SymbolPreference.java)
- [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java)

</details>



## Purpose and Scope

The ELF and COFF exporters provide the concrete serialization pipeline needed to transform an analyzed Ghidra `Program` database and its synthesized `RelocationTable` back into standard, relocatable object files (`.o` and `.obj`). Implemented via `ElfRelocatableObjectExporter` [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:94-94]() and `CoffRelocatableObjectExporter` [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:85-85](), these exporters leverage the underlying binary-file-toolkit (`bft`) library to construct headers, section tables, symbol tables, string tables, and architecture-specific relocation entries.

---

## High-Level Export Pipeline

The export process takes a Ghidra `Program` and an `AddressSetView` representing the memory selection to export, queries the program's synthesized relocation and symbol tables, maps memory blocks to file sections, and delegates to format-specific builders.

```mermaid
graph TD
    Program[ProgramDatabase] --> Exporter[ExporterExtension]
    Exporter -->|ElfRelocatableObjectExporter| ElfPipeline[ELF Export Pipeline]
    Exporter -->|CoffRelocatableObjectExporter| CoffPipeline[COFF Export Pipeline]
    
    subcol1[SymbolCollection] -->|SymbolPreference| SymTable[Symbol & String Tables]
    RelocTable[RelocationTable] -->|RelocationTableBuilder| Relocs[Relocation Entries]
    
    ElfPipeline --> SymTable
    ElfPipeline --> Relocs
    ElfPipeline --> ElfFile[ElfFile Writable]
    
    CoffPipeline --> SymTable
    CoffPipeline --> Relocs
    CoffPipeline --> CoffFile[CoffFile Writable]
```

Sources: [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:94-116](), [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:85-108]()

---

## ELF Exporter Implementation (`ElfRelocatableObjectExporter`)

`ElfRelocatableObjectExporter` manages the serialization of ELF relocatable object files (`ET_REL`). It exposes configurable options categorized into ELF header options, symbol visibility rules, and relocation generation flags.

### Configuration Options & Header Properties
The exporter inspects or constructs several core ELF structures through `bft`:
* **ELF Header (`ElfHeader`)**: Configurable via options for `ELF machine` (`ElfMachine`), `ELF class` (`ElfClass` - e.g., 32-bit or 64-bit), and `ELF data` (`ElfData` - endianness) [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:133-135]().
* **String Tables (`ElfStringTable`, `ElfStringTable`)**: Generates both the standard string table (`strtab`) for symbols and optionally the section header string table (`shstrtab`) via the `Generate section names string table` option [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:136]().
* **Comment Section (`ElfProgBits`)**: Supports generating a `.comment` section when enabled [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:139]().

```mermaid
graph LR
    Opts[Exporter Options] --> Mach[ElfMachine]
    Opts --> Cls[ElfClass]
    Opts --> Dat[ElfData]
    Opts --> GenRel[Generate Relocation Tables]
    
    Mach --> ElfHdr[ElfHeader]
    Cls --> ElfHdr
    Dat --> ElfHdr
    
    ElfHdr --> ElfFile[ElfFile]
    GenRel --> RelBuilder[ElfRelocationTableBuilder]
    RelBuilder --> ElfFile
```

Sources: [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:94-148]()

---

## COFF Exporter Implementation (`CoffRelocatableObjectExporter`)

`CoffRelocatableObjectExporter` handles Microsoft COFF object file emission (`.obj`). 

### Machine Autodetection
COFF machine types (`CoffMachine`) are automatically inferred from the Ghidra program's processor and pointer size using `autodetectCoffMachine` [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:159-171](). It maps a `ProcessorInfo` record (combining processor name string and pointer size in bytes) to standard COFF machine constants such as `IMAGE_FILE_MACHINE_I386` and `IMAGE_FILE_MACHINE_AMD64` [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:131-158]().

```mermaid
graph TD
    Prog[Program] --> GetLang[getLanguage().getProcessor()]
    Prog --> GetPtr[getDefaultPointerSize()]
    GetLang --> Info[ProcessorInfo]
    GetPtr --> Info
    Info --> Lookup{GHIDRA_TO_COFF_MACHINES}
    Lookup -->|Match Found| Machine[CoffMachine Type]
    Lookup -->|No Match| Unknown[IMAGE_FILE_MACHINE_UNKNOWN]
```

Sources: [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:131-171]()

---

## Symbol and String Table Generation

Both exporters leverage shared symbol collection utilities in `ProgramUtil` and name selection logic from `SymbolPreference` to populate symbol and string tables.

### Symbol Preference Strategies
When multiple Ghidra symbols map to the same address or entity, `SymbolPreference` determines the exported symbol name using specific mangling conventions:
* `PRIMARY`: Selects the primary symbol designated in Ghidra [src/main/java/ghidra/app/util/SymbolPreference.java:23]().
* `MSVC`: Prioritizes Visual C++ decorated names matching `?.*`, falling back to an underscore-prefixed primary name [src/main/java/ghidra/app/util/SymbolPreference.java:24]().
* `ITANIUM_ABI`: Prioritizes Itanium C++ ABI mangling matching `_Z\d+.*`, falling back to the primary symbol [src/main/java/ghidra/app/util/SymbolPreference.java:25]().

Section-internal and external symbols are collected and filtered via `ProgramUtil.getSectionSymbols` and `ProgramUtil.getExternalSymbols` [src/main/java/ghidra/app/util/ProgramUtil.java:153-173]().

```mermaid
graph TD
    Candidates[Collection of Ghidra Symbols] --> Pref{SymbolPreference Type}
    Pref -->|PRIMARY| Primary[s.isPrimary]
    Pref -->|MSVC| MsvcMatcher[MSVC_MANGLING pattern ?.*]
    Pref -->|ITANIUM_ABI| ItaniumMatcher[ITANIUM_MANGLING pattern _Z]
    
    MsvcMatcher -->|Match| MsvcSym[Exported MSVC Symbol]
    MsvcMatcher -->|No Match| Under[Underscore Prefix Fallback]
    ItaniumMatcher -->|Match| ItaniumSym[Exported Itanium Symbol]
    ItaniumMatcher -->|No Match| Primary
```

Sources: [src/main/java/ghidra/app/util/SymbolPreference.java:22-74](), [src/main/java/ghidra/app/util/ProgramUtil.java:153-173]()

---

## Section Building and Relocation Table Builders

Exported binary regions are divided into sections matching Ghidra memory blocks. Uninitialized blocks map to zero-fill sections (`ElfNoBits` [src/main/java/ghidra/app/util/exporter/elf/relocs/ElfRelocationTableBuilder.java](), `CoffUninitialized` [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:80]()), while initialized code and data map to program bits sections (`ElfProgBits`, `CoffBytes` [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:79]()).

Relocation tables are constructed by invoking architecture-specific builders (`ElfRelocationTableBuilder` [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:46]() and `CoffRelocationTableBuilder` [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:47]()). These builders query the program-wide `RelocationTable` instance, filter relocations using user-defined predicates (such as `TrimSuperfluousRelativePC` [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:47]()), and translate synthesized `Relocation` records into format-native relocation entries.

Sources: [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:46-48](), [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:47-49]()

---

# Page: OMF Exporter

# Omf Relocatable Object Exporter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ExtensionPoint.manifest](data/ExtensionPoint.manifest)
- [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java)

</details>



The `OmfRelocatableObjectExporter` is a specialized Ghidra exporter component responsible for serializing delinked memory blocks, symbols, and relocations into the Microsoft Object Module Format (OMF). It orchestrates the emission of various OMF record types—including `THEADR` (translator/module header), `LNAMES` (list of names), `SEGDEF` (segment definition), `EXTDEF` (external definition), `PUBDEF` (public definition), `LIDATA` (iterated data), and `FIXUPP` (fixups/relocations) [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:77-100](). 

Scope-wise, OMF export is primarily targeted at 32-bit x86 architectures within the delinker framework [README.md:20]().

---

## Architecture and the `OmfBuilder` Sub-class

To construct an OMF file correctly, records must respect strict sequencing rules mandated by the OMF specification (e.g., `THEADR` must precede segment definitions, and `MODEND` must terminate the module). `OmfRelocatableObjectExporter` encapsulates this sequencing logic within a private static inner class named `OmfBuilder` [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:82-140]().

The `OmfBuilder` wraps an underlying `OmfFile` instance from the bundled `binary-file-toolkit` (`bft`) library, maintaining state such as string-to-index mappings for names (`LNAMES`) and tracking whether mandatory headers or terminators have already been emitted [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:93-101]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    OEE["OmfRelocatableObjectExporter"] -->|instantiates| OMB["OmfBuilder"]
    OMB -->|manages| OMF["net.boricj.bft.omf.OmfFile"]
    OMB -->|emits| TH["OmfRecordTheadr"]
    OMB -->|emits| LN["OmfRecordLnames"]
    OMB -->|emits| SG["OmfRecordSegdef"]
    OMB -->|emits| EX["OmfRecordExtdef"]
    OMB -->|emits| PU["OmfRecordPubdef"]
    OMB -->|emits| FX["OmfRecordFixupp"]
    OMB -->|emits| ME["OmfRecordModend"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Relationship between `OmfRelocatableObjectExporter`, `OmfBuilder`, and underlying `bft` record classes.*

Sources: `src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:79-140]()`

---

## OMF Record Emission Pipeline

When `export()` is invoked on a set of addresses, the exporter gathers memory blocks, resolves symbols using `SymbolInformation`, and constructs the corresponding OMF records via `OmfBuilder`. 

The export pipeline follows these logical phases:
1. **Module Initialization**: Emits a `THEADR` record containing the module name and an optional translator comment (`OmfRecordComent`) [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:103-128]().
2. **Name Resolution (`LNAMES`)**: Gathers all unique segment names, class names, overlay names, external symbol names, and public symbol names, mapping them to 1-based index entries [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:142-150]().
3. **Segment Definition (`SEGDEF`)**: Iterates through exported memory blocks, creating `OmfRecordSegdef` entries with appropriate attributes, lengths, and name indices [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:152-163]().
4. **External & Public Definitions (`EXTDEF` / `PUBDEF`)**: Resolves external references into `OmfRecordExtdef` chunks and public symbols into grouped `OmfRecordPubdef` blocks [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:165-185]().
5. **Data & Fixups (`LIDATA` / `FIXUPP`)**: Emits segment data bytes, chunking them or utilizing iterated data records (`LIDATA`) where space efficiency allows, coupled with `FIXUPP` records generated by architecture-specific relocation table builders.
6. **Module Termination**: Appends a `MODEND` record [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:130-140]().

Sources: `src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:79-185]()`

---

## OMF Relocation Table Builders and `FIXUPP` Records

Relocations are translated into OMF `FIXUPP` entries through extensions of the `OmfRelocationTableBuilder` extension point interface [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java:31-72](). 

For x86 32-bit binaries, `X86_32_OmfRelocationTableBuilder` processes absolute and program-counter relative relocations (`RelocationAbsolute` and `RelocationRelativePC`), mapping them into offset-anchored fixup records [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:41-64]().

```mermaid
graph TD
    subcode2["Code Entity Space"]
    ORTB["OmfRelocationTableBuilder (ExtensionPoint)"] -->|implemented by| X32["X86_32_OmfRelocationTableBuilder"]
    X32 -->|processes| RA["RelocationAbsolute"]
    X32 -->|processes| RPC["RelocationRelativePC"]
    X32 -->|produces| FAO["FixupAtOffset"]
    FAO -->|contains| FE["net.boricj.bft.omf.records.OmfRecordFixupp.FixupEntry"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: OMF relocation builder component architecture.*

### Fixup Resolution Logic
When evaluating a relocation, `X86_32_OmfRelocationTableBuilder` determines whether the target address points to an external symbol (`EXTDEF_INDEX`) or an internal segment (`SEGDEF_INDEX`) [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:93-118](). It constructs a `FixupEntry` specifying:
* **Location Type**: Offset32 (`9`) for 32-bit address offsets [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:82-83]().
* **Frame Method**: Target (`TARGET`) [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:86-87]().
* **Target Method**: Either `EXTDEF_INDEX` or `SEGDEF_INDEX` based on symbol visibility and location [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:99-108]().
* **Displacement Type**: `D32` [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:126]().

The builder also applies necessary byte patching to the raw segment data via `patchBytes()` prior to finalizing the record stream [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:120]().

Sources: `src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java:31-72](), [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:41-127]()`

---

## Extension Point Manifest

`OmfRelocationTableBuilder` implementations are registered via Ghidra's extension point mechanism. The manifest declares the concrete builders available to the runtime framework:

```
OmfRelocationTableBuilder
```
*(See `data/ExtensionPoint.manifest:5`)*

Sources: `data/ExtensionPoint.manifest:1-6()`

---

# Page: Relocation Table Builders

# Relocation Table Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ExtensionPoint.manifest](data/ExtensionPoint.manifest)
- [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/coff/relocs/CoffRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/coff/relocs/CoffRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_32_CoffRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/coff/relocs/X86_32_CoffRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/elf/relocs/ElfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/elf/relocs/ElfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/elf/relocs/Mips_ElfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/elf/relocs/Mips_ElfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_32_ElfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/elf/relocs/X86_32_ElfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java](src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationTable.java](src/main/java/ghidra/program/model/relocobj/RelocationTable.java)

</details>



## Purpose and Scope

This page documents the architecture and implementation of relocation table builders within the `ghidra-delinker-extension`. Relocation table builders bridge the gap between Ghidra's unified internal relocation data model (`RelocationTable`) and format-specific object file representations (ELF, COFF, and OMF). They inspect abstract relocation objects (`RelocationAbsolute`, `RelocationRelativePC`, `RelocationHighPair`, `RelocationLowPair`, `RelocationMIPS26`, etc.), patch section bytes where necessary, map symbols to their format-specific representations, and emit concrete relocation records.

---

## 1. ExtensionPoint Manifest and Discovery Framework

The extension uses Ghidra's `ClassSearcher` and `ExtensionPoint` discovery mechanism to locate format-specific and architecture-specific relocation table builders at runtime. The manifest file `data/ExtensionPoint.manifest` [data/ExtensionPoint.manifest:1-5]() lists the extension point interfaces that the plugin loader scans:

* `ElfRelocationTableBuilder`
* `CoffRelocationTableBuilder`
* `OmfRelocationTableBuilder`
* `CodeRelocationSynthesizer`
* `DataRelocationSynthesizer`

Each exporter implementation queries or instantiates these builders based on the target architecture, machine type, or language during the object export pipeline.

```mermaid
graph TD
    A["ExtensionPoint"] --> B["ElfRelocationTableBuilder"]
    A --> C["CoffRelocationTableBuilder"]
    A --> D["OmfRelocationTableBuilder"]
    B --> E["Mips_ElfRelocationTableBuilder"]
    B --> F["X86_64_ElfRelocationTableBuilder"]
    C --> G["X86_32_CoffRelocationTableBuilder"]
    C --> H["X86_64_CoffRelocationTableBuilder"]
    D --> I["X86_32_OmfRelocationTableBuilder"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: Relocation Table Builder ExtensionPoint Hierarchy*

Sources: `data/ExtensionPoint.manifest:1-6`, `src/main/java/ghidra/app/util/exporter/coff/relocs/CoffRelocationTableBuilder.java:28-42`, `src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java:31-95`

---

## 2. COFF Relocation Table Builders (x86-32 and x86-64)

COFF relocation table builders implement the `CoffRelocationTableBuilder` interface [src/main/java/ghidra/app/util/exporter/coff/relocs/CoffRelocationTableBuilder.java:28-42](). They inspect `RelocationAbsolute` and `RelocationRelativePC` instances, patch the section bytes using `LittleEndianDataConverter`, and append entries into `net.boricj.bft.coff.CoffRelocationTable` [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_32_CoffRelocationTableBuilder.java:38-114]().

### x86-32 COFF Builder
`X86_32_CoffRelocationTableBuilder` checks that machine compatibility matches `CoffMachine.IMAGE_FILE_MACHINE_I386` [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_32_CoffRelocationTableBuilder.java:110-113](). 
* Absolute 32-bit relocations (`width == 4`, `bitmask == 0xffffffffL`) map to `CoffRelocationType_i386.IMAGE_REL_I386_DIR32` [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_32_CoffRelocationTableBuilder.java:70-72]().
* PC-relative 32-bit relocations map to `CoffRelocationType_i386.IMAGE_REL_I386_REL32`, adjusting the addend by adding the relocation field width [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_32_CoffRelocationTableBuilder.java:86-93]().

### x86-64 COFF Builder
`X86_64_CoffRelocationTableBuilder` checks for `CoffMachine.IMAGE_FILE_MACHINE_AMD64` [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:137-140](). 
* Absolute relocations map to `IMAGE_REL_AMD64_ADDR32` or `IMAGE_REL_AMD64_ADDR64` [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:70-74]().
* PC-relative relocations (`RelocationRelativePC`) handle complex MSVC encoding variants where a RIP-relative field is followed by trailing immediate bytes [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:85-108](). Depending on `getTrailingBytes()`, the builder selects `IMAGE_REL_AMD64_REL32` through `IMAGE_REL_AMD64_REL32_5` [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:110-127](), adding `width + trailingBytes` back to the addend to account for the instruction-end reference point [src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:58-68]().

Sources: `src/main/java/ghidra/app/util/exporter/coff/relocs/CoffRelocationTableBuilder.java:28-42`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_32_CoffRelocationTableBuilder.java:38-114`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:38-140`, `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:43-74`

---

## 3. ELF Relocation Table Builders (x86-32/64, MIPS)

ELF builders generate either `ElfRelTable` (for `REL` tables) or `ElfRelaTable` (for `RELA` tables containing explicit addends) depending on the architecture ABI requirements.

### x86-64 ELF Builder
`X86_64_ElfRelocationTableBuilder` builds `ElfRelaTable` instances targeting `SHT_RELA` [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java:44-50](). It maps absolute relocations to `R_X86_64_32S` or `R_X86_64_64` and PC-relative relocations to `R_X86_64_PC32` or `R_X86_64_PC64` [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java:71-118](). The raw section bytes are zero-patched for addend-based records, passing the extracted addend directly into `ElfRelaTable.add()` [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java:120-125]().

### MIPS ELF Builder
`Mips_ElfRelocationTableBuilder` generates `ElfRelTable` instances and handles MIPS-specific relocation types including `R_MIPS_32`, `R_MIPS_64`, `R_MIPS_HI16`, `R_MIPS_LO16`, and `R_MIPS_26` [src/main/java/ghidra/app/util/exporter/elf/relocs/Mips_ElfRelocationTableBuilder.java:48-93](). 
* High/Low pairs (`RelocationHighPair` and `RelocationLowPair`) are processed hierarchically: when encountering a high pair, the builder emits `R_MIPS_HI16`, then iterates through all associated low pairs (`getLowPairs()`) to emit `R_MIPS_LO16` [src/main/java/ghidra/app/util/exporter/elf/relocs/Mips_ElfRelocationTableBuilder.java:63-70](). Standalone low pairs are skipped since they are processed in tandem with their high pair parent [src/main/java/ghidra/app/util/exporter/elf/relocs/Mips_ElfRelocationTableBuilder.java:71-74]().

Sources: `src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java:44-134`, `src/main/java/ghidra/app/util/exporter/elf/relocs/Mips_ElfRelocationTableBuilder.java:48-93`

---

## 4. OMF Relocation Table Builder (x86-32)

Object Module Format (OMF) exports are handled by `X86_32_OmfRelocationTableBuilder` [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:41-182](), which implements `OmfRelocationTableBuilder` [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java:31-95](). 

### Data Flow and FIXUPP Generation
Rather than appending to a flat relocation table, OMF builders return a list of `FixupAtOffset` structures containing absolute segment byte offsets paired with `FixupEntry` semantics [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java:35-42]().

```mermaid
graph TD
    A["RelocationTable"] -->|"List<Relocation>"| B["X86_32_OmfRelocationTableBuilder.build"]
    B --> C{"Relocation Type?"}
    C -->|"RelocationAbsolute"| D["process RelocationAbsolute"]
    C -->|"RelocationRelativePC"| E["process RelocationRelativePC"]
    D --> F["Resolve Target Method EXTDEF or SEGDEF"]
    E --> F
    F --> G["Patch Bytes & Create FixupEntry"]
    G --> H["List<FixupAtOffset>"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Title: OMF Relocation Processing Flow in X86_32_OmfRelocationTableBuilder*

* **Target Resolution**: The builder resolves relocation targets against external symbols (`addressToExtdefIndex`) or segment mappings (`segmentMappings`), assigning `TargetMethod.EXTDEF_INDEX` or `TargetMethod.SEGDEF_INDEX` accordingly [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:95-116]().
* **Frame and Location Types**: Uses `FrameMethod.TARGET` and 32-bit offset location types (`locationType = 9`, `DisplacementType.D32`) to generate valid FIXUPP records for OMF segmentation [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:82-127]().

Sources: `src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java:31-95`, `src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:41-182`

---

# Page: Symbols, Visibility and Export Options

# Symbols, and Export Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/util/DropDownOption.java](src/main/java/ghidra/app/util/DropDownOption.java)
- [src/main/java/ghidra/app/util/EnumDropDownOption.java](src/main/java/ghidra/app/util/EnumDropDownOption.java)
- [src/main/java/ghidra/app/util/ProgramUtil.java](src/main/java/ghidra/app/util/ProgramUtil.java)
- [src/main/java/ghidra/app/util/SymbolInformation.java](src/main/java/ghidra/app/util/SymbolInformation.java)
- [src/main/java/ghidra/app/util/SymbolInformationCollector.java](src/main/java/ghidra/app/util/SymbolInformationCollector.java)
- [src/main/java/ghidra/app/util/SymbolPreference.java](src/main/java/ghidra/app/util/SymbolPreference.java)
- [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/predicates/visibility/IsSymbolDynamic.java](src/main/java/ghidra/app/util/predicates/visibility/IsSymbolDynamic.java)
- [src/main/java/ghidra/app/util/predicates/visibility/IsSymbolInsideFunction.java](src/main/java/ghidra/app/util/predicates/visibility/IsSymbolInsideFunction.java)
- [src/main/java/ghidra/app/util/predicates/visibility/IsSymbolNameMatchingRegex.java](src/main/java/ghidra/app/util/predicates/visibility/IsSymbolNameMatchingRegex.java)

</details>



This section documents the infrastructure responsible for handling symbol name preferences (mangling schemes), collecting symbol metadata, determining symbol visibility via predicates, providing drop-down user-interface options, and offering general program utilities during object file export.

## SymbolPreference Mangling Schemes

The `SymbolPreference` enum defines strategies for selecting preferred symbol names from a collection of candidate symbols at a given address [src/main/java/ghidra/app/util/SymbolPreference.java:22-74]. Different toolchains and ABIs use distinct name mangling conventions, which are resolved via specific selection functions:

* `SymbolPreference.PRIMARY`: Selects the symbol where `Symbol.isPrimary()` returns true [src/main/java/ghidra/app/util/SymbolPreference.java:23,47-49].
* `SymbolPreference.MSVC`: Matches Microsoft Visual C++ mangled symbols matching `\?.*` or falls back to an underscore-prefixed variant of the primary symbol [src/main/java/ghidra/app/util/SymbolPreference.java:24,28,59-73].
* `SymbolPreference.ITANIUM_ABI`: Matches modern LLVM/GCC Itanium C++ ABI mangled names matching `_Z\d+.*` or falls back to the primary symbol [src/main/java/ghidra/app/util/SymbolPreference.java:25,27,51-57].

```mermaid
title "SymbolPreference Resolution Pipeline"
graph TD
    Candidates["Collection<Symbol> candidates"] --> CheckPref{SymbolPreference}
    CheckPref -->|"PRIMARY"| PickPrimary["SymbolPreference::pickPrimary"]
    CheckPref -->|"MSVC"| PickMSVC["SymbolPreference::pickMsvc"]
    CheckPref -->|"ITANIUM_ABI"| PickItanium["SymbolPreference::pickItaniumAbi"]
    
    PickPrimary --> ReturnSymbol["Return selected Symbol"]
    PickMSVC --> MatchMSVC{"Matches \\?.* ?"}
    MatchMSVC -->|Yes| ReturnSymbol
    MatchMSVC -->|No| PickUnderscore["SymbolPreference::pickUnderscorePrefix"]
    PickUnderscore --> ReturnSymbol

    PickItanium --> MatchItanium{"Matches _Z\\d+.* ?"}
    MatchItanium -->|Yes| ReturnSymbol
    MatchItanium -->|No| PickPrimary
```

Sources: [src/main/java/ghidra/app/util/SymbolPreference.java:22-74]()

## Symbol Information Collection

Symbol metadata gathering is orchestrated by `SymbolInformationCollector` [src/main/java/ghidra/app/util/SymbolInformationCollector.java:29-98], which implements the Java `Collector` interface to group symbols by address and synthesize `SymbolInformation` instances [src/main/java/ghidra/app/util/SymbolInformation.java:18-34].

* `SymbolInformationCollector`: Accumulates symbols into a `Map<Address, Set<Symbol>>` and applies a `SymbolPreference` during the finishing stage to associate each address with its resolved display name and primary symbol [src/main/java/ghidra/app/util/SymbolInformationCollector.java:40-88].
* `SymbolInformation`: Encapsulates a resolved `Symbol` object alongside its string name [src/main/java/ghidra/app/util/SymbolInformation.java:18-34].
* `ProgramUtil.getSectionSymbols()` and `ProgramUtil.getExternalSymbols()`: Utilize the collector to stream and filter program symbols residing within section address sets or targeted by external relocations [src/main/java/ghidra/app/util/ProgramUtil.java:153-174].

```mermaid
title "SymbolInformationCollector Data Flow"
graph LR
    Symbols["Stream<Symbol> getAllSymbols"] --> Accumulator["SymbolInformationCollector::accumulator"]
    Accumulator --> MapStore["Map<Address, Set<Symbol>>"]
    MapStore --> Finisher["SymbolInformationCollector::finisher"]
    Finisher --> Pref["SymbolPreference::pick"]
    Pref --> Result["Map<Address, SymbolInformation>"]
```

Sources: [src/main/java/ghidra/app/util/SymbolInformationCollector.java:29-98](), [src/main/java/ghidra/app/util/SymbolInformation.java:18-34](), [src/main/java/ghidra/app/util/ProgramUtil.java:153-174]()

## Symbol Visibility Predicates

During export (such as in `ElfRelocatableObjectExporter` and `CoffRelocatableObjectExporter`), predicates evaluate whether specific symbols should be treated as local or global [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:48-50, src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:49-51]:

* `IsSymbolDynamic`: Tests whether a symbol is dynamic by invoking `Symbol.isDynamic()` [src/main/java/ghidra/app/util/predicates/visibility/IsSymbolDynamic.java:20-25].
* `IsSymbolInsideFunction`: Tests whether a symbol's address falls inside an enclosing function without being its entry point [src/main/java/ghidra/app/util/predicates/visibility/IsSymbolInsideFunction.java:24-34].
* `IsSymbolNameMatchingRegex`: Evaluates symbol names against a compiled regular expression pattern (defaulting to `^switchD_.+::switchdataD_.+$` for compiler-generated switch jump tables) [src/main/java/ghidra/app/util/predicates/visibility/IsSymbolNameMatchingRegex.java:21-34].

```mermaid
title "Visibility Predicate Hierarchy"
graph TD
    PredicateInterface["Predicate<Symbol>"] --> IsSymbolDynamic["IsSymbolDynamic"]
    PredicateInterface --> IsSymbolInsideFunction["IsSymbolInsideFunction"]
    PredicateInterface --> IsSymbolNameMatchingRegex["IsSymbolNameMatchingRegex"]
    
    IsSymbolDynamic --> TestDynamic["s.isDynamic()"]
    IsSymbolInsideFunction --> TestFunc["FunctionManager.getFunctionContaining(address)"]
    IsSymbolNameMatchingRegex --> TestRegex["pattern.matcher(symbol.getName(true))"]
```

Sources: [src/main/java/ghidra/app/util/predicates/visibility/IsSymbolDynamic.java:20-25](), [src/main/java/ghidra/app/util/predicates/visibility/IsSymbolInsideFunction.java:24-34](), [src/main/java/ghidra/app/util/predicates/visibility/IsSymbolNameMatchingRegex.java:21-34]()

## Drop-Down Option Helpers

Exporter options exposed in the Ghidra UI make use of specialized wrapper classes extending Ghidra's `Option` framework:

* `DropDownOption<T>`: Wraps a `JComboBox<String>` linked to a value mapping dictionary `Map<T, String>`, enabling bi-directional lookup between option values and UI display strings [src/main/java/ghidra/app/util/DropDownOption.java:22-64].
* `EnumDropDownOption<T>`: Subclass of `DropDownOption` specialized for Java `Enum` types, automatically reflecting all enum constants into drop-down choices using their `toString()` representations [src/main/java/ghidra/app/util/EnumDropDownOption.java:19-25].

Sources: [src/main/java/ghidra/app/util/DropDownOption.java:22-64](), [src/main/java/ghidra/app/util/EnumDropDownOption.java:19-25]()

## Program Utilities (`ProgramUtil`)

The `ProgramUtil` abstract class provides core static helper routines for program inspection, byte manipulation, and relocation bitmask verification [src/main/java/ghidra/app/util/ProgramUtil.java:47-234]:

* `ProgramUtil.getProgram(DomainObject)`: Casts a domain object to a `Program` safely [src/main/java/ghidra/app/util/ProgramUtil.java:51-56].
* `ProgramUtil.getBytes(Program, AddressSetView)`: Extracts raw byte arrays from arbitrary address ranges within program memory [src/main/java/ghidra/app/util/ProgramUtil.java:64-77].
* Bitmask Validation and Patching: Methods like `checkBitmaskContiguous()`, `checkBitmaskValue()`, and `patchBytes()` ensure that relocations fit correctly within specified bit widths and bitmasks before modifying instruction or data buffers [src/main/java/ghidra/app/util/ProgramUtil.java:79-135].

Sources: [src/main/java/ghidra/app/util/ProgramUtil.java:47-233]()

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/collect-test-reports.yml](.github/workflows/collect-test-reports.yml)
- [.github/workflows/pr-conventional-commits.yaml](.github/workflows/pr-conventional-commits.yaml)
- [.github/workflows/spotless.yaml](.github/workflows/spotless.yaml)
- [.vscode/settings.json](.vscode/settings.json)
- [src/test/java/ghidra/DelinkerIntegrationTest.java](src/test/java/ghidra/DelinkerIntegrationTest.java)

</details>



The testing and continuous integration infrastructure of the `ghidra-delinker-extension` ensures robust validation of delinking correctness, symbol exporting, and relocation synthesis across multiple supported Ghidra versions and target architectures. The test suite combines automated integration test harnesses, binary reference fixtures, architecture-specific corner-case suites, and GitHub Actions workflows to maintain code quality, formatting, and release hygiene.

For details on specific subsystems, refer to the child pages:
- [Integration Test Harness](#5.1)
- [Test Programs and Reference Fixtures](#5.2)
- [Architecture and Synthetic Tests](#5.3)
- [CI/CD Pipelines](#5.4)

```mermaid
graph TD
    TestSystem["Testing & CI Infrastructure"] --> Harness["DelinkerIntegrationTest\n[src/test/java/ghidra/DelinkerIntegrationTest.java:95-176]()"]
    TestSystem --> CI["GitHub Actions Workflows\n[.github/workflows/build.yaml:1-80]()"]
    CI --> SpotlessCheck["Spotless Formatter\n[.github/workflows/spotless.yaml:1-33]()"]
    CI --> ReportCollector["Test Reporter\n[.github/workflows/collect-test-reports.yml:1-35]()"]
    Harness --> ApplicationLayout["IntegrationTestApplicationLayout\n[src/test/java/ghidra/DelinkerIntegrationTest.java:103-116]()"]
```
Sources: [`src/test/java/ghidra/DelinkerIntegrationTest.java:95-176](), [.github/workflows/build.yaml:1-80](), [.github/workflows/spotless.yaml:1-33](), [.github/workflows/collect-test-reports.yml:1-35]()

---

## 5.1 Integration Test Harness

The integration test harness is anchored by `[src/test/java/ghidra/DelinkerIntegrationTest.java]`, which extends Ghidra's `AbstractProgramBasedTest` framework. It configures a custom `IntegrationTestApplicationLayout` to register the delinker module within the test runtime, handles program database loading and upgrades via `PrivateDatabase`, and provides helper utilities for memory block querying and object file assertions across COFF, ELF, and OMF formats.

For a comprehensive breakdown of the test lifecycle, database management, and format assertion helpers, see [Integration Test Harness](#5.1).

Sources: [`src/test/java/ghidra/DelinkerIntegrationTest.java:33-194]()

---

## 5.2 Test Programs and Reference Fixtures

To verify end-to-end relocation and export accuracy, the extension utilizes sample reference programs such as `ascii-table`, `integer-parsing`, and `freelist-allocator`. These programs are compiled into stripped binaries, processed through Ghidra databases, delinked, and checked against expected reference object files across multiple object formats (ELF, COFF, OMF) and target architectures.

For more information on the fixtures and sample program layouts, see [Test Programs and Reference Fixtures](#5.2).

---

## 5.3 Architecture and Synthetic Tests

Specialized unit and integration tests target intricate architecture-specific behaviors and edge cases, such as MIPS `HI16`/`LO16` relocation pairing, branch delay slots, and synthetic COFF/OMF record generation. These tests use dedicated assertion matchers (such as `Expect*` relocation verification classes) to assert exact relocation records and fixups.

For details on architecture corner cases and assertion classes, see [Architecture and Synthetic Tests](#5.3).

---

## 5.4 CI/CD Pipelines

Automation is managed via GitHub Actions workflows defined in the `.github/workflows/` directory. The main build pipeline (`[.github/workflows/build.yaml]`) coordinates building the extension across a matrix of Ghidra versions (`12.0.4` through `12.1.4`), running Gradle tests under `xvfb`, verifying code formatting with Spotless (`[.github/workflows/spotless.yaml]`), enforcing conventional commits (`[.github/workflows/pr-conventional-commits.yaml]`), and generating automated releases using `git-cliff`.

For details on the job matrices, artifact uploads, and release orchestration, see [CI/CD Pipelines](#5.4).

Sources: [`.github/workflows/build.yaml:1-80](), [.github/workflows/spotless.yaml:1-33](), [.github/workflows/pr-conventional-commits.yaml:1-15]()

---

# Page: Integration Test Harness

# Integration Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/ghidra/DelinkerIntegrationTest.java](src/test/java/ghidra/DelinkerIntegrationTest.java)
- [src/test/resources/defaultTools/TestCodeBrowser.tool](src/test/resources/defaultTools/TestCodeBrowser.tool)

</details>



The purpose of this page is to document the integration test harness centered around `DelinkerIntegrationTest`. This harness provides the foundational infrastructure for running integration tests against Ghidra program databases, performing automated delinking analyses via `RelocationTableSynthesizerAnalyzer`, exporting objects, and verifying binary structures across ELF, COFF, and OMF formats using the `binary-file-toolkit` (`bft`) library.

Sources: [src/test/java/ghidra/DelinkerIntegrationTest.java:1-613]()

---

## 1. Application Layout and Environment Setup

To run tests that interact with Ghidra's module system and components, the test harness defines a specialized application layout subclass called `IntegrationTestApplicationLayout`. This layout extends Ghidra's `GhidraTestApplicationLayout` to ensure that the Delinker module itself is correctly registered and discovered during test execution.

```mermaid
graph TD
    AbstractProgramBasedTest[("AbstractProgramBasedTest")] --> DelinkerIntegrationTest["DelinkerIntegrationTest"]
    GhidraTestApplicationLayout[("GhidraTestApplicationLayout")] --> IntegrationTestApplicationLayout["IntegrationTestApplicationLayout"]
    IntegrationTestApplicationLayout -->|"findGhidraModules()"| RegisterDelinker["Register Delinker GModule"]
    DelinkerIntegrationTest -->|"createApplicationLayout()"| IntegrationTestApplicationLayout
```
*Figure 1: Application layout configuration and test inheritance hierarchy.*

Sources: [src/test/java/ghidra/DelinkerIntegrationTest.java:95-116](), [src/test/java/ghidra/DelinkerIntegrationTest.java:173-176]()

---

## 2. Program Database Loading and Lifecycle Management

`DelinkerIntegrationTest` manages the lifecycle of test programs by loading stored Ghidra databases (`.db` or `.gzf` archives). The `getProgram()` method handles database location, opening private databases via `PrivateDatabase`, upgrading legacy database versions when necessary, and wrapping them into a `ProgramDB` instance.

```mermaid
sequenceDiagram
    participant Test as "DelinkerIntegrationTest"
    participant TSM as "TestProgramManager"
    participant PDB as "PrivateDatabase"
    participant PDBHandle as "DBHandle"
    participant PDBInst as "ProgramDB"

    Test->>TSM: "getDbTestDir()"
    Test->>PDB: "new PrivateDatabase(dbDir, gzf, TaskMonitor.DUMMY)"
    PDB->>PDBHandle: "pdb.open(TaskMonitor.DUMMY)"
    alt VersionException / Needs Upgrade
        PDB->>PDBHandle: "pdb.openForUpdate(TaskMonitor.DUMMY)"
        PDBInst->>PDBHandle: "Save upgraded program"
    end
    PDBHandle->>PDBInst: "new ProgramDB(dbHandle, OpenMode.UPDATE, ...)"
    PDBInst-->>Test: "Return Program instance"
```
*Figure 2: Program database loading and version migration data flow.*

Sources: [src/test/java/ghidra/DelinkerIntegrationTest.java:141-171]()

---

## 3. Memory Block Utilities and Address Sets

When performing delinking operations or querying specific sections of a binary, tests frequently need to isolate specific memory blocks. The helper method `getAddressSetOfMemoryBlocks()` translates a list of memory block names into an aggregate `AddressSetView` using the program's `AddressFactory`.

```java
public static AddressSetView getAddressSetOfMemoryBlocks(Program program,
        List<String> memoryBlockNames) {
    AddressFactory addressFactory = program.getAddressFactory();
    AddressSet set = addressFactory.getAddressSet();
    set.clear();

    List<MemoryBlock> memoryBlocks =
        memoryBlockNames.stream().map(n -> program.getMemory().getBlock(n)).toList();
    for (MemoryBlock memoryBlock : memoryBlocks) {
        Address start = memoryBlock.getStart();
        Address end = memoryBlock.getEnd();

        set.add(addressFactory.getAddressSet(start, end));
    }

    return set;
}
```

Sources: [src/test/java/ghidra/DelinkerIntegrationTest.java:178-194]()

---

## 4. Export Verification and Assertion Helpers

Integration tests leverage the `net.boricj.bft` toolkit to parse and assert correctness on exported object files. Depending on the target architecture and output format, tests invoke exporters and inspect headers, section tables, symbol tables, and relocation records.

The following table summarizes the key binary-file-toolkit components utilized within assertions:

| Format / Toolkit Namespace | Key Classes | Role in Integration Tests |
|----------------------------|-------------|----------------------------|
| **COFF** (`net.boricj.bft.coff`) | `CoffHeader`, `CoffSectionTable`, `CoffRelocationTable`, `CoffSymbolTable` | Validates section flags, symbol storage classes, and COFF relocation entries. |
| **ELF** (`net.boricj.bft.elf`) | `ElfHeader`, `ElfSectionTable`, `ElfRelTable`, `ElfSymbolTable` | Inspects ELF class, data encoding, relocations (`.rel` / `.rela`), and symbol bindings. |
| **OMF** (`net.boricj.bft.omf`) | `OmfFile`, `OmfRecordSegdef`, `OmfRecordFixupp`, `OmfRecordExtdef` | Parses segmented object records, segment definitions, and fixup targets. |

Sources: [src/test/java/ghidra/DelinkerIntegrationTest.java:58-94]()

---

# Page: Test Programs and Reference Fixtures

# Test Programs and Reference Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/ghidra/app/util/exporter/ascii_table/coff/windows_msvc/X64_Test.java](src/test/java/ghidra/app/util/exporter/ascii_table/coff/windows_msvc/X64_Test.java)
- [src/test/java/ghidra/app/util/exporter/ascii_table/coff/windows_msvc/X86_Test.java](src/test/java/ghidra/app/util/exporter/ascii_table/coff/windows_msvc/X86_Test.java)
- [src/test/java/ghidra/app/util/exporter/ascii_table/elf/linux_nolibc/I686_Test.java](src/test/java/ghidra/app/util/exporter/ascii_table/elf/linux_nolibc/I686_Test.java)
- [src/test/java/ghidra/app/util/exporter/freelist_allocator/coff/windows_msvc/X86_Test.java](src/test/java/ghidra/app/util/exporter/freelist_allocator/coff/windows_msvc/X86_Test.java)
- [src/test/java/ghidra/app/util/exporter/freelist_allocator/elf/linux_nolibc/I686_Test.java](src/test/java/ghidra/app/util/exporter/freelist_allocator/elf/linux_nolibc/I686_Test.java)
- [src/test/java/ghidra/app/util/exporter/freelist_allocator/elf/linux_nolibc/Mips_Test.java](src/test/java/ghidra/app/util/exporter/freelist_allocator/elf/linux_nolibc/Mips_Test.java)
- [src/test/resources/programs/ascii-table/reference/omf/windows-borland/x86/main.txt](src/test/resources/programs/ascii-table/reference/omf/windows-borland/x86/main.txt)
- [src/test/resources/programs/ascii-table/reference/omf/windows-borland/x86/openbsd_ctype.asm](src/test/resources/programs/ascii-table/reference/omf/windows-borland/x86/openbsd_ctype.asm)
- [src/test/resources/programs/ascii-table/reference/omf/windows-borland/x86/openbsd_ctype.obj](src/test/resources/programs/ascii-table/reference/omf/windows-borland/x86/openbsd_ctype.obj)
- [src/test/resources/programs/ascii-table/reference/omf/windows-borland/x86/openbsd_ctype.txt](src/test/resources/programs/ascii-table/reference/omf/windows-borland/x86/openbsd_ctype.txt)
- [src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/freelist-allocator.tds](src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/freelist-allocator.tds)
- [src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.asm](src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.asm)
- [src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.obj](src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.obj)
- [src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.txt](src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.txt)
- [src/test/resources/programs/integer-parsing/README.md](src/test/resources/programs/integer-parsing/README.md)
- [src/test/resources/programs/integer-parsing/reference/coff/windows-msvc/x64/digits.asm](src/test/resources/programs/integer-parsing/reference/coff/windows-msvc/x64/digits.asm)
- [src/test/resources/programs/integer-parsing/reference/coff/windows-msvc/x64/digits.obj](src/test/resources/programs/integer-parsing/reference/coff/windows-msvc/x64/digits.obj)
- [src/test/resources/programs/integer-parsing/reference/coff/windows-msvc/x64/digits.pdb](src/test/resources/programs/integer-parsing/reference/coff/windows-msvc/x64/digits.pdb)
- [src/test/resources/programs/integer-parsing/reference/coff/windows-msvc/x64/digits.txt](src/test/resources/programs/integer-parsing/reference/coff/windows-msvc/x64/digits.txt)
- [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/digits.obj](src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/digits.obj)
- [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/digits.txt](src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/digits.txt)
- [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.exe](src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.exe)
- [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.exe.gzf](src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.exe.gzf)
- [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.map](src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.map)
- [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.tds](src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.tds)
- [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.obj](src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.obj)
- [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.txt](src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.txt)

</details>



This section details the sample programs (`ascii-table`, `integer-parsing`, and `freelist-allocator`) utilized in the `ghidra-delinker-extension` test suite [src/test/resources/programs/integer-parsing/README.md](), along with their corresponding reference object files across multiple binary formats (ELF, COFF, OMF) and CPU architectures (x86-32, x64, MIPS).

---

## 1. Sample Program Overview

The test harness uses three canonical C sample programs designed to exercise distinct subsets of language features, control flow patterns, data structures, and relocation complexities:

*   **`ascii-table`**: A minimal program printing a formatted ASCII character table. It tests basic string literals, simple data references, and linear control flow.
*   **`integer-parsing`**: A numeric parsing utility containing translation functions (such as `parse_decimal` and `s_digits` lookup tables) [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.obj:8-10](). It exercises static arrays, switch/conditional logic, and function calls across compilation units (`digits.c` and `main.c`) [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/digits.obj:1-5]().
*   **`freelist-allocator`**: A comprehensive heap memory allocator implementation (`freelist_alloc`, `freelist_free`, `freelist_init`) with testing snapshots (`s_snapshot_1` through `s_snapshot_5`) and heap ranges [src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.txt:71-77](). It stresses advanced object file generation, large data sections, multiple external library hooks (`memset`, `memcmp`, `puts`), and complex relocation linkages [src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.txt:65-70]().

```mermaid
graph TD
    subgraph SamplePrograms ["Sample Program Categories"]
        AT["ascii-table\n(String Literals & Basic Control)"]
        IP["integer-parsing\n(Static Tables & Unit Splits)"]
        FA["freelist-allocator\n(Heap Allocator & Complex Relocations)"]
    end

    subgraph Architectures ["Target Architectures"]
        X86["x86-32 (i686)"]
        X64["x86-64 (x64)"]
        MIPS["MIPS"]
    end

    subgraph ObjectFormats ["Binary Object Formats"]
        ELF["ELF (linux_nolibc)"]
        COFF["COFF (windows-msvc)"]
        OMF["OMF (windows-borland)"]
    end

    AT --> X86 & X64 & MIPS
    IP --> X86 & X64 & MIPS
    FA --> X86 & X64 & MIPS

    X86 --> ELF & COFF & OMF
    X64 --> ELF & COFF
    MIPS --> ELF

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class AT,IP,FA,X86,X64,MIPS,ELF,COFF,OMF default;
```
*Sources: [src/test/resources/programs/integer-parsing/README.md](), [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.obj:8-10](), [src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.txt:65-77]*

---

## 2. Multi-Architecture and Multi-Format Matrix

For each sample program, reference object files are compiled using native toolchains across target environments. These serve as ground-truth baselines for the integration test harness (`DelinkerIntegrationTest`).

| Sample Program | Format | Toolchain / Environment | Architectures | Test Suite Java Bindings |
| :--- | :--- | :--- | :--- | :--- |
| `ascii-table` | COFF | Microsoft Visual C++ (`windows-msvc`) | x86-32, x64 | `ghidra.app.util.exporter.ascii_table.coff.windows_msvc.X64_Test` |
| `ascii-table` | ELF | Linux (`linux_nolibc`) | i686, x86_64, MIPS | `ghidra.app.util.exporter.ascii_table.elf.linux_nolibc.I686_Test` |
| `integer-parsing` | COFF | Microsoft Visual C++ (`windows-msvc`) | x64 | `ghidra.app.util.exporter.integer_parsing.coff.windows_msvc.X64_Test` |
| `freelist-allocator` | ELF | Linux (`linux_nolibc`) | i686, MIPS | `ghidra.app.util.exporter.freelist_allocator.elf.linux_nolibc.Mips_Test` |
| `freelist-allocator` | COFF | Microsoft Visual C++ (`windows-msvc`) | x86-32 | `ghidra.app.util.exporter.freelist_allocator.coff.windows_msvc.X86_Test` |
| `freelist-allocator` | OMF | Borland C++ 5.6 (`windows-borland`) | x86-32 | Borland reference fixture set (`main.obj`, `main.asm`, `main.map`) |

```mermaid
graph TD
    TestHarness["DelinkerIntegrationTest"] --> FixtureLoader["Program DB Loader (.gzf)"]
    FixtureLoader --> GhidraProgram["Ghidra Program Database"]
    GhidraProgram --> Analyzer["RelocationTableSynthesizerAnalyzer"]
    Analyzer --> Exporter["OmfRelocatableObjectExporter / ElfExporter / CoffExporter"]
    Exporter --> OutputObj["Synthesized Object File (.o / .obj)"]
    OutputObj --> Assertions["COFF/ELF/OMF Assertion Helpers"]
    ReferenceFixture["Reference Fixtures\n(ascii-table, integer-parsing, freelist-allocator)"] --> Assertions

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class TestHarness,FixtureLoader,GhidraProgram,Analyzer,Exporter,OutputObj,Assertions,ReferenceFixture default;
```
*Sources: [src/test/java/ghidra/app/util/exporter/ascii_table/coff/windows_msvc/X64_Test.java](), [src/test/java/ghidra/app/util/exporter/freelist_allocator/elf/linux_nolibc/Mips_Test.java]() [showing lines 1-1]()`

---

## 3. Borland OMF Reference Fixture Structure

The `windows-borland` OMF fixtures for `integer-parsing` and `freelist-allocator` include detailed disassembly listings, symbol maps, and debugging data dumps to verify record emission fidelity [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.txt:1-8]().

Each OMF fixture directory contains:
*   **`.obj`**: The compiled binary OMF relocatable object file containing `THEADR`, `LNAMES`, `SEGDEF`, `GRPDEF`, `EXTDEF`, `PUBDEF`, `LEDATA`, and `FIXU32` records [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.obj:1-32]().
*   **`.txt`**: Turbo Dump textual representation used for structural validation of OMF record fields [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.txt:1-40]().
*   **`.asm`**: Assembly listings generated by the Borland toolchain [src/test/resources/programs/freelist-allocator/reference/omf/windows-borland/x86/main.asm:1-14]().
*   **`.map`**: Segment mapping and public symbol address resolution table [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.map:1-10]().
*   **`.tds`**: Borland symbol debug information sidecar file [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.tds:1-2]().
*   **`.exe.gzf`**: Gzipped Ghidra Program Database packed fixture containing the fully analyzed binary ready for delinking tests [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.exe.gzf:1-2]().

```mermaid
graph TD
    OMFFiles["OMF Reference Fixture Directory"] --> Obj[".obj\n(Binary OMF Records)"]
    OMFFiles --> Txt[".txt\n(Turbo Dump OMF Text)"]
    OMFFiles --> Asm[".asm\n(Assembly Listing)"]
    OMFFiles --> Map[".map\n(Segment & Public Map)"]
    OMFFiles --> Tds[".tds\n(Borland Debug Info)"]
    OMFFiles --> Gzf[".exe.gzf\n(Ghidra Program DB)"]

    Obj --> RecordParsing["OmfRelocatableObjectExporter Validation"]
    Txt --> RecordParsing
    Gzf --> IntegrationTest["DelinkerIntegrationTest Execution"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class OMFFiles,Obj,Txt,Asm,Map,Tds,Gzf,RecordParsing,IntegrationTest default;
```
*Sources: [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/main.txt:1-40](), [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.map:1-10](), [src/test/resources/programs/integer-parsing/reference/omf/windows-borland/x86/integer-parsing.exe.gzf:1-2]()`

---

# Page: Architecture and Synthetic Tests

# Architecture and Synthetic Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_intertwined_code_flow_Test.java](src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_intertwined_code_flow_Test.java)
- [src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_multiple_addends_Test.java](src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_multiple_addends_Test.java)
- [src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_reference_output_register_Test.java](src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_reference_output_register_Test.java)
- [src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_unaligned_loads_stores_Test.java](src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_unaligned_loads_stores_Test.java)
- [src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_unrelated_registers_Test.java](src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_unrelated_registers_Test.java)
- [src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_move_lo16_Test.java](src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_move_lo16_Test.java)
- [src/test/java/ghidra/app/util/exporter/synthetic/coff/windows_msvc/Rel32_N_Test.java](src/test/java/ghidra/app/util/exporter/synthetic/coff/windows_msvc/Rel32_N_Test.java)
- [src/test/java/ghidra/app/util/exporter/synthetic/omf/windows_borland/HugeRelocationTableTest.java](src/test/java/ghidra/app/util/exporter/synthetic/omf/windows_borland/HugeRelocationTableTest.java)
- [src/test/java/ghidra/program/model/relocobj/AbstractExpectRelocation.java](src/test/java/ghidra/program/model/relocobj/AbstractExpectRelocation.java)
- [src/test/java/ghidra/program/model/relocobj/AbstractExpectRelocationBitmask.java](src/test/java/ghidra/program/model/relocobj/AbstractExpectRelocationBitmask.java)
- [src/test/java/ghidra/program/model/relocobj/ExpectRelocationAbsolute.java](src/test/java/ghidra/program/model/relocobj/ExpectRelocationAbsolute.java)
- [src/test/java/ghidra/program/model/relocobj/ExpectRelocationHighPair.java](src/test/java/ghidra/program/model/relocobj/ExpectRelocationHighPair.java)
- [src/test/java/ghidra/program/model/relocobj/ExpectRelocationLowPair.java](src/test/java/ghidra/program/model/relocobj/ExpectRelocationLowPair.java)
- [src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativePC.java](src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativePC.java)
- [src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativeSymbol.java](src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativeSymbol.java)
- [src/test/resources/arch/mipsel/reference/hi16_lo16_multiple_addends.gzf](src/test/resources/arch/mipsel/reference/hi16_lo16_multiple_addends.gzf)
- [src/test/resources/arch/mipsel/reference/hi16_lo16_multiple_addends.o](src/test/resources/arch/mipsel/reference/hi16_lo16_multiple_addends.o)
- [src/test/resources/arch/mipsel/reference/hi16_move_lo16.gzf](src/test/resources/arch/mipsel/reference/hi16_move_lo16.gzf)
- [src/test/resources/arch/mipsel/reference/hi16_move_lo16.o](src/test/resources/arch/mipsel/reference/hi16_move_lo16.o)
- [src/test/resources/arch/mipsel/src/hi16_lo16_multiple_addends.S](src/test/resources/arch/mipsel/src/hi16_lo16_multiple_addends.S)
- [src/test/resources/arch/mipsel/src/hi16_move_lo16.S](src/test/resources/arch/mipsel/src/hi16_move_lo16.S)
- [src/test/resources/synthetic/coff/windows-msvc/x64/rel32_n.asm](src/test/resources/synthetic/coff/windows-msvc/x64/rel32_n.asm)
- [src/test/resources/synthetic/coff/windows-msvc/x64/rel32_n.gzf](src/test/resources/synthetic/coff/windows-msvc/x64/rel32_n.gzf)
- [src/test/resources/synthetic/coff/windows-msvc/x64/rel32_n.obj](src/test/resources/synthetic/coff/windows-msvc/x64/rel32_n.obj)
- [src/test/resources/synthetic/omf/windows-borland/huge-relocation-table.obj](src/test/resources/synthetic/omf/windows-borland/huge-relocation-table.obj)
- [src/test/resources/synthetic/omf/windows-borland/huge-relocation-table.obj.gzf](src/test/resources/synthetic/omf/windows-borland/huge-relocation-table.obj.gzf)
- [src/test/resources/synthetic/omf/windows-borland/huge-relocation-table.obj.txt](src/test/resources/synthetic/omf/windows-borland/huge-relocation-table.obj.txt)

</details>



This section covers the specialized test infrastructure used in the `ghidra-delinker-extension` to validate complex relocation synthesis logic and object file export pipelines. This includes architectural corner-case suites for MIPS `HI16`/`LO16` handling, synthetic test fixtures for COFF and OMF formats, and the `Expect*` relocation assertion classes utilized by integration tests.

---

## 1. Expect* Relocation Assertion Classes

To verify that synthesized relocations match expected outputs during integration testing without mutating or persisting state in a full `RelocationTable`, the test suite provides a family of assertion classes implementing the `Relocation` interface [src/test/java/ghidra/program/model/relocobj/AbstractExpectRelocation.java:18-53]().

These classes inherit from `AbstractExpectRelocation` and `AbstractExpectRelocationBitmask`, overriding `equals()` to allow structural comparisons between actual synthesized relocations and expected test declarations.

```
+---------------------------------------------------+
|               Relocation (Interface)              |
+---------------------------------------------------+
                         ^
                         |
+---------------------------------------------------+
|            AbstractExpectRelocation               |
+---------------------------------------------------+
                         ^
                         |
+---------------------------------------------------+
|          AbstractExpectRelocationBitmask          |
+---------------------------------------------------+
       ^                 ^                 ^
       |                 |                 |
+--------------+ +---------------+ +------------------+
|Expect        | |Expect         | |Expect            |
|Relocation    | |Relocation     | |Relocation        |
|Absolute      | |RelativePC     | |RelativeSymbol    |
+--------------+ +---------------+ +------------------+
```

### Key Classes and Implementation
* **`AbstractExpectRelocation`**: Implements `Relocation` [src/test/java/ghidra/program/model/relocobj/AbstractExpectRelocation.java:18-53](), throwing `UnsupportedOperationException` for table mutations and lifecycle methods (`delete()`, `getRelocationTable()`), while acting as a read-only comparison stub.
* **`ExpectRelocationAbsolute`**: Validates absolute relocations against `RelocationAbsolute` instances [src/test/java/ghidra/program/model/relocobj/ExpectRelocationAbsolute.java:16-35]().
* **`ExpectRelocationRelativePC`**: Validates PC-relative relocations against `RelocationRelativePC` instances [src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativePC.java:16-35]().
* **`ExpectRelocationRelativeSymbol`**: Extends bitmask validation to check targeted symbol references, asserting that the associated symbol name matches the expected symbol identifier [src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativeSymbol.java:16-46]().

Sources:
- `src/test/java/ghidra/program/model/relocobj/AbstractExpectRelocation.java`
- `src/test/java/ghidra/program/model/relocobj/ExpectRelocationAbsolute.java`
- `src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativePC.java`
- `src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativeSymbol.java`

---

## 2. MIPS HI16/LO16 Corner-Case Test Suite

MIPS instruction sets split 32-bit absolute or symbolic addresses across pairs of `lui` (`HI16`) and arithmetic/load/store (`LO16`) instructions. Because basic blocks can interleave, reuse registers, or contain multiple addends, the delinker includes dedicated unit tests under `ghidra/app/analyzers/relocations/arch/mipsel/`:

* **`Mipsel_hi16_lo16_intertwined_code_flow_Test`**: Validates register state propagation and pairing when control flow graphs interleave multiple `lui` sequences before their corresponding `lo16` consumers.
* **`Mipsel_hi16_lo16_unrelated_registers_Test`**: Ensures that register dependency graph tracking correctly ignores writes to temporary registers that do not participate in address synthesis.
* **`Mipsel_hi16_lo16_reference_output_register_Test`**: Tests edge cases where the target register of the `HI16` instruction is clobbered or reused prior to the `LO16` operation.
* **`Mipsel_hi16_lo16_multiple_addends_Test`**: Verifies handling of complex offsets and multiple addends resolved against a shared high-half base register [src/test/resources/arch/mipsel/src/hi16_lo16_multiple_addends.S]().
* **`Mipsel_hi16_lo16_unaligned_loads_stores_Test`**: Ensures correctness when `LO16` adjustments target unaligned memory access instructions.
* **`Mipsel_hi16_move_lo16_Test`**: Covers pseudoinstruction patterns and register-to-register moves separating high and low address components [src/test/resources/arch/mipsel/src/hi16_move_lo16.S]().

Sources:
- `src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_intertwined_code_flow_Test.java`
- `src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_unrelated_registers_Test.java`
- `src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_reference_output_register_Test.java`
- `src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_multiple_addends_Test.java`
- `src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_unaligned_loads_stores_Test.java`
- `src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_move_lo16_Test.java`

---

## 3. Synthetic COFF & OMF Format Tests

Synthetic binary fixtures are compiled from hand-written assembly files to exercise specific relocatable object format constraints and edge cases.

### AMD64 COFF Trailing Bytes (`Rel32_N_Test`)
`Rel32_N_Test` loads `rel32_n.gzf` and validates that the `CoffRelocatableObjectExporter` correctly identifies and serializes MSVC AMD64 `REL32` relocation variants corresponding to varying trailing byte counts [src/test/java/ghidra/app/util/exporter/synthetic/coff/windows_msvc/Rel32_N_Test.java:39-100]().

As defined in `rel32_n.asm`, instructions with different instruction-pointer-relative offsets produce distinct COFF relocation types [src/test/resources/synthetic/coff/windows-msvc/x64/rel32_n.asm:1-41]():
* **0 Trailing Bytes**: `IMAGE_REL_AMD64_REL32` [src/test/java/ghidra/app/util/exporter/synthetic/coff/windows_msvc/Rel32_N_Test.java:80-83]()
* **1 Trailing Byte**: `IMAGE_REL_AMD64_REL32_1` [src/test/java/ghidra/app/util/exporter/synthetic/coff/windows_msvc/Rel32_N_Test.java:84-87]()
* **2 Trailing Bytes**: `IMAGE_REL_AMD64_REL32_2` [src/test/java/ghidra/app/util/exporter/synthetic/coff/windows_msvc/Rel32_N_Test.java:88-91]()
* **4 Trailing Bytes**: `IMAGE_REL_AMD64_REL32_4` [src/test/java/ghidra/app/util/exporter/synthetic/coff/windows_msvc/Rel32_N_Test.java:92-95]()

### Borland OMF Huge Relocation Tables (`HugeRelocationTableTest`)
`HugeRelocationTableTest` verifies the `OmfRelocatableObjectExporter` against programs containing large data segments with high numbers of fixups [src/test/java/ghidra/app/util/exporter/synthetic/omf/windows_borland/HugeRelocationTableTest.java:40-75]().

Key validation checks include:
* **Per-Record Fixup Caps**: Asserts that generated `OmfRecordFixupp` elements respect the OMF specification limit of `254` fixup entries per record (`MAX_FIXUP_ENTRIES_PER_RECORD = 254`) [src/test/java/ghidra/app/util/exporter/synthetic/omf/windows_borland/HugeRelocationTableTest.java:41-130]().
* **LEDATA/FIXUPP Interleaving**: Traverses the parsed `OmfFile` elements to ensure that data chunks (`OmfRecordLedata`) and their corresponding fixups are correctly interleaved without unexpected `OmfRecordLidata` blocks [src/test/java/ghidra/app/util/exporter/synthetic/omf/windows_borland/HugeRelocationTableTest.java:85-156]().

Sources:
- `src/test/java/ghidra/app/util/exporter/synthetic/coff/windows_msvc/Rel32_N_Test.java`
- `src/test/java/ghidra/app/util/exporter/synthetic/omf/windows_borland/HugeRelocationTableTest.java`
- `src/test/resources/synthetic/coff/windows-msvc/x64/rel32_n.asm`

---

## 4. Test Architecture to Code Mapping

The following diagrams illustrate the relationship between the natural language concepts of architecture/synthetic tests and their concrete implementations within the codebase.

```mermaid
graph TD
    A["MIPS HI16/LO16 Corner Cases"] --> B["Mipsel_hi16_lo16_multiple_addends_Test.java"]
    A --> C["Mipsel_hi16_move_lo16_Test.java"]
    A --> D["Mipsel_hi16_lo16_intertwined_code_flow_Test.java"]
    
    E["COFF Trailing Byte Tests"] --> F["Rel32_N_Test.java"]
    F --> G["CoffRelocatableObjectExporter"]
    
    H["OMF Huge Table Tests"] --> I["HugeRelocationTableTest.java"]
    I --> J["OmfRelocatableObjectExporter"]
    I --> K["OmfFile.Parser"]
```
Sources:
- `src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_lo16_multiple_addends_Test.java`
- `src/test/java/ghidra/app/analyzers/relocations/arch/mipsel/Mipsel_hi16_move_lo16_Test.java`
- `src/test/java/ghidra/app/util/exporter/synthetic/coff/windows_msvc/Rel32_N_Test.java`
- `src/test/java/ghidra/app/util/exporter/synthetic/omf/windows_borland/HugeRelocationTableTest.java`

```mermaid
graph TD
    L["Relocation Assertion Helpers"] --> M["AbstractExpectRelocation.java"]
    M --> N["AbstractExpectRelocationBitmask.java"]
    N --> O["ExpectRelocationAbsolute.java"]
    N --> P["ExpectRelocationRelativePC.java"]
    N --> Q["ExpectRelocationRelativeSymbol.java"]
    
    O --> R["RelocationAbsolute"]
    P --> S["RelocationRelativePC"]
    Q --> T["RelocationRelativeSymbol"]
```
Sources:
- `src/test/java/ghidra/program/model/relocobj/AbstractExpectRelocation.java`
- `src/test/java/ghidra/program/model/relocobj/AbstractExpectRelocationBitmask.java`
- `src/test/java/ghidra/program/model/relocobj/ExpectRelocationAbsolute.java`
- `src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativePC.java`
- `src/test/java/ghidra/program/model/relocobj/ExpectRelocationRelativeSymbol.java`

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/collect-test-reports.yml](.github/workflows/collect-test-reports.yml)
- [.github/workflows/pr-conventional-commits.yaml](.github/workflows/pr-conventional-commits.yaml)
- [.github/workflows/spotless.yaml](.github/workflows/spotless.yaml)
- [.vscode/settings.json](.vscode/settings.json)
- [cliff.toml](cliff.toml)

</details>



## Purpose and Scope

This page documents the continuous integration and continuous deployment (CI/CD) pipelines implemented via GitHub Actions for the `ghidra-delinker-extension` repository. The pipelines automate building against a multi-version Ghidra matrix, executing integration and unit tests under headless display servers (Xvfb), validating code formatting (`spotlessCheck`), enforcing conventional commit standards on pull requests, and generating structured releases using `git-cliff`.

---

## 1. Build and Test Matrix Pipeline

The primary build, test, and release workflow is defined in `.github/workflows/build.yaml` [.github/workflows/build.yaml:1-123](). It triggers on pushes to any branch and on tagged releases (`v*`) [.github/workflows/build.yaml:4-8]().

### Matrix Architecture and Gradle Tasks

The `build` job runs on an `ubuntu-latest` runner [.github/workflows/build.yaml:13]() and utilizes a strategic matrix across multiple Ghidra versions (`12.0.4`, `12.1`, `12.1.2`, `12.1.3`, `12.1.4`) [.github/workflows/build.yaml:18-24](). 

The build pipeline performs the following lifecycle steps:
1. **Checkout**: Clones the repository with submodules enabled and fetch depth set to full tags [.github/workflows/build.yaml:26-32]().
2. **Java Setup**: Configures Temurin JDK 21 [.github/workflows/build.yaml:34-39]().
3. **Ghidra Setup**: Installs the specified matrix version of Ghidra via `antoniovazquezblanco/setup-ghidra@v2.0.5` [.github/workflows/build.yaml:40-45]().
4. **Standalone Dependencies**: Executes `gradle installStandaloneDeps` to fetch external dependencies [.github/workflows/build.yaml:46-47]().
5. **Extension Build**: Runs `gradle buildExtension -Pstandalone` to package the Ghidra extension zip into `dist/` [.github/workflows/build.yaml:49-50]().
6. **Artifact Upload**: Uploads extension binaries and test results as GitHub workflow artifacts [.github/workflows/build.yaml:52-80]().
7. **Test Execution**: Boots a virtual framebuffer via `coactions/setup-xvfb@v1` and runs `gradle test jacocoTestReport` to execute JUnit tests and generate code coverage reports [.github/workflows/build.yaml:60-64]().

```mermaid
graph TD
    A["Push / Pull Request"] --> B["Build Job Matrix"]
    B --> C["antoniovazquezblanco/setup-ghidra@v2.0.5"]
    C --> D["gradle installStandaloneDeps"]
    D --> E["gradle buildExtension -Pstandalone"]
    E --> F["coactions/setup-xvfb@v1"]
    F --> G["gradle test jacocoTestReport"]
    G --> H["Upload Artifacts"]
    
    Sources: .github/workflows/build.yaml:1-80
```

Sources: `.github/workflows/build.yaml:1-80`

---

## 2. Test Report Collection

To aggregate test reporting cleanly across all matrix legs, a secondary workflow `.github/workflows/collect-test-reports.yml` [.github/workflows/collect-test-reports.yml:1-35]() runs upon completion of the primary build workflow [.github/workflows/collect-test-reports.yml:3-8]().

It uses `dorny/test-reporter@v1` [.github/workflows/collect-test-reports.yml:28-34]() to collect JUnit XML results (`*.xml`) produced by each leg of the matrix and publishes them directly to the GitHub Checks interface, ensuring version-specific regressions are easily identifiable.

```mermaid
graph TD
    A["Build, Test & Release Workflow Completed"] --> B["collect-test-reports.yml"]
    B --> C["dorny/test-reporter@v1"]
    C --> D["Publish JUnit tests matrix ghidra"]
    
    Sources: .github/workflows/collect-test-reports.yml:1-36
```

Sources: `.github/workflows/collect-test-reports.yml:1-36`

---

## 3. Code Style and Formatting (Spotless)

Code formatting and style consistency are enforced via `.github/workflows/spotless.yaml` [.github/workflows/spotless.yaml:1-33](). This workflow runs on every push and pull request [.github/workflows/spotless.yaml:3-7]() independently of the main build matrix, targeting Ghidra version `12.0.4` [.github/workflows/spotless.yaml:26-30]().

It invokes the Gradle task `gradle spotlessCheck` [.github/workflows/spotless.yaml:32-33]() to verify that all source files adhere to the project's formatting rules (configured via the Ghidra Eclipse formatter settings).

Sources: `.github/workflows/spotless.yaml:1-34`

---

## 4. Conventional Commits and Release Automation

### Conventional Commits Enforcement

Pull requests are validated against the Conventional Commits specification using `.github/workflows/pr-conventional-commits.yaml` [.github/workflows/pr-conventional-commits.yaml:1-15]() powered by `webiny/action-conventional-commits@v1.3.0` [.github/workflows/pr-conventional-commits.yaml:14-15]().

### Release Management with `git-cliff`

When a tag matching `v*` is pushed [.github/workflows/build.yaml:81-82](), the `release` job in `.github/workflows/build.yaml` [.github/workflows/build.yaml:81-123]() executes:
1. **Download Artifacts**: Pulls all built extension binaries from the `build` job matrix using `actions/download-artifact@v6` [.github/workflows/build.yaml:103-108]().
2. **Release Notes Generation**: Uses `orhun/git-cliff-action@v4.4.2` combined with `cliff.toml` to generate detailed, categorized release notes (`release-notes.md`) [.github/workflows/build.yaml:110-116]().
3. **GitHub Release Publication**: Uses `ncipollo/release-action@v1.12.0` to create a draft release on GitHub containing both the changelog body and the packaged extension binaries [.github/workflows/build.yaml:118-123]().

The configuration in `cliff.toml` defines parsers and groupings for conventional commit messages (such as `feat`, `fix`, `refactor`, `doc`, `test`, and `ci`), filtering out unconventional commits and chore tasks like dependency bumps [cliff.toml:51-89]().

```mermaid
graph TD
    A["Push v* Tag"] --> B["release job in build.yaml"]
    B --> C["actions/download-artifact@v6"]
    B --> D["orhun/git-cliff-action@v4.4.2"]
    D --> E["cliff.toml parsing"]
    E --> F["Generate release-notes.md"]
    F --> G["ncipollo/release-action@v1.12.0"]
    G --> H["Publish Draft GitHub Release"]
    
    Sources: .github/workflows/build.yaml:81-124, cliff.toml:1-90
```

Sources: `.github/workflows/build.yaml:81-124`, `cliff.toml:1-90`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ExtensionPoint.manifest](data/ExtensionPoint.manifest)
- [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java](src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java](src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java)
- [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java](src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationTable.java](src/main/java/ghidra/program/model/relocobj/RelocationTable.java)

</details>



## Purpose and Scope

This section provides technical definitions and code pointers for core domain terms, concepts, architectural abstractions, and binary format artifacts used across the `ghidra-delinker-extension` codebase.

---

## Core Delinking and Relocation Concepts

### Delinking
The reverse process of linking. It takes a compiled, monolithic binary (executable or stripped library) and reconstructs valid object file metadata—specifically section bytes, symbol tables, and relocation tables—allowing the code to be re-linked by standard toolchains.
* **Code Pointers:** `README.md:65-79]()`

### Relocation
An entry specifying how a particular instruction or data field within a relocatable section must be modified ("fixed up") by a linker when the target symbol or section is assigned a final virtual address. Represented in Ghidra via subclasses of abstract relocation models.
* **Code Pointers:** `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:33-211]()`, `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:18-74]()`

### Relocation Table (`RelocationTable`)
A per-program singleton registry that maintains an address-ordered collection (`TreeMap`) of discovered `Relocation` objects during analysis. It provides factory methods (`addAbsolute`, `addRelativePC`, `addHighPair`, `addLowPair`, `addMIPS26`) for creating and registering relocations.
* **Code Pointers:** `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:33-211]()`

Sources: `README.md:1-79]`, `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:33-211]`, `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:18-74]`

---

## Architecture-Specific and Binary Format Terms

### HI16 / LO16
A pair of MIPS immediate relocation types used to load 32-bit constants or addresses across two sequential instructions (typically an `lui` instruction followed by an `addiu` or load/store instruction). Modeled via `RelocationHighPair` and `RelocationLowPair`.
* **Code Pointers:** `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:176-189]()`, `src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156-165]()`

### FIXUPP
An Object Module Format (OMF) record type used to describe fixups and relocations for segment data bytes. Generated by format-specific builders like `X86_32_OmfRelocationTableBuilder`.
* **Code Pointers:** `src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:38-127]()`

### SEGDEF
An Object Module Format (OMF) record that defines a logical segment, its attributes, length, and associated names (`LNAMES`). Handled during OMF export.
* **Code Pointers:** `src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:152-163]()`

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:176-189]`, `src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156-165]`, `src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:38-127]`, `src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:152-163]`

---

## Relocation Properties

### Trailing Bytes
The number of instruction bytes following the relocated PC-relative field (such as an immediate operand following a displacement). For x86-64 COFF, this maps to variants like `IMAGE_REL_AMD64_REL32_N`, where the PC reference point is the end of the instruction rather than the end of the field.
* **Code Pointers:** `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:43-68]()`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:85-127]()`

### Transparency (`isTransparent`)
A boolean property on PC-relative relocations indicating whether the instruction flow's next-instruction offset bias is handled transparently by the relocation type or requires explicit addend adjustment during export.
* **Code Pointers:** `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:19-73]()`

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:19-74]`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:85-127]`

---

## Synthesis Engine and Extensibility

### Extension Point
A plugin-like discovery mechanism declared in `ExtensionPoint.manifest` that allows dynamic loading of architectural synthesizers and object file relocation table builders without hardcoded static registries.
* **Code Pointers:** `data/ExtensionPoint.manifest:1-6]()`

### Synthesizer
An analysis module or processor component that traverses code (via function instruction sinks) or data ranges to discover hidden references and infer relocations. Examples include `X86CodeRelocationSynthesizer` and `MipsCodeRelocationSynthesizer`.
* **Code Pointers:** `src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:41-130]()`, `src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:65-66]()`

### Emitter
A component responsible for taking verified instruction matches and emitting corresponding `Relocation` records into the `RelocationTable`. Base templates include `InstructionRelocationEmitter` and `BundleRelocationEmitter` (for multi-instruction register dependency graphs).
* **Code Pointers:** `src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:58-101]()`, `src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:27-31]()`

### Operand Matcher (`OperandMatcher`)
A pattern-matching helper used by emitters to parse instruction byte streams, identify immediate or displacement fields, apply bitmasks, and compute operand values (`FixedOperandMatcher`, `SlidingOperandMatcher`, `X86PrefixedOperandMatcher`).
* **Code Pointers:** `src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:44-78]()`, `src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:73-95]()`

Sources: `data/ExtensionPoint.manifest:1-6]`, `src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:41-130]`, `src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:27-95]`, `src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:58-101]`

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language terminology to code entity space within the extension.

### Diagram: Natural Language to Code Entities (Synthesis & Emitters)

```mermaid
graph TD
    NL_Synth["Synthesizer"] --> Code_X86["X86CodeRelocationSynthesizer"]
    NL_Synth --> Code_Mips["MipsCodeRelocationSynthesizer"]
    
    NL_Emitter["Emitter"] --> Code_Abs["AbsoluteInstructionRelocationEmitter"]
    NL_Emitter --> Code_Bundle["BundleRelocationEmitter"]
    
    NL_Matcher["Operand Matcher"] --> Code_Fixed["FixedOperandMatcher"]
    NL_Matcher --> Code_Sliding["SlidingOperandMatcher"]
    NL_Matcher --> Code_Prefixed["X86PrefixedOperandMatcher"]
    
    Code_X86 --> Code_Abs
    Code_X86 --> Code_Prefixed
    Code_Bundle --> Code_Mips
```
Sources: `src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java:41-130]`, `src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:65-165]`, `src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:58-101]`

### Diagram: Natural Language to Code Entities (Relocation Models & Builders)

```mermaid
graph TD
    NL_Table["Relocation Table"] --> Code_RelTable["RelocationTable"]
    
    NL_Reloc["PC-Relative Relocation"] --> Code_RelPC["RelocationRelativePC"]
    NL_Reloc --> Code_RelAbs["RelocationAbsolute"]
    
    NL_Builder["Relocation Table Builder"] --> Code_CoffBuild["X86_64_CoffRelocationTableBuilder"]
    NL_Builder --> Code_ElfBuild["X86_64_ElfRelocationTableBuilder"]
    NL_Builder --> Code_OmfBuild["X86_32_OmfRelocationTableBuilder"]
    
    Code_RelTable --> Code_RelPC
    Code_RelTable --> Code_RelAbs
    Code_RelPC --> Code_CoffBuild
    Code_RelAbs --> Code_ElfBuild
```
Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java:33-211]`, `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:18-74]`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:38-140]`, `src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java:44-134]`, `src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:38-41]`

---

## Export Utilities and Dependencies

### Symbol Preference (`SymbolPreference`)
Policies and heuristics governing symbol naming, mangling, and selection when exporting local versus external symbols into object file symbol tables.
* **Code Pointers:** `src/main/java/ghidra/app/util/SymbolPreference.java:1-1` (referenced in exporters)

### BFT (`net.boricj.bft`)
The Binary File Toolkit library (integrated as a submodule/dependency) providing low-level data structures and file writers/parsers for ELF, COFF, and OMF object file formats.
* **Code Pointers:** `src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:58-74]()`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:30-36]()`

Sources: `src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:58-74]`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:30-36]`