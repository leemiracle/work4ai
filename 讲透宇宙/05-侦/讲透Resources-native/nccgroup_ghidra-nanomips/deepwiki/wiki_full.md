# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [data/README.txt](data/README.txt)
- [extension.properties](extension.properties)

</details>



`ghidra-nanomips` is a specialized processor module that extends the Ghidra reverse engineering suite to support the MIPS nanoMIPS Instruction Set Architecture (ISA) [README.md:1-3](). The repository contains the necessary SLEIGH language definitions, processor specifications, compiler specifications, and build configurations required to disassemble, analyze, and decompile nanoMIPS binaries.

## Repository Layout and Key Files

The project follows the standard layout of a Ghidra extension module, organizing build configurations, project metadata, and architecture definitions in distinct directories.

```mermaid
graph TD
    subgraph "Repository Root"
        RM["README.md"]
        EP["extension.properties"]
        MM["Module.manifest"]
        LIC["LICENSE"]
    end
    subgraph "Data Directory"
        DRM["data/README.txt"]
        BL["data/buildLanguage.xml"]
    end
    RM --> EP
    EP --> DRM
    DRM --> BL

    subgraph "Child Pages"
        CP1["1.1 Getting Started: Build & Install"]
        CP2["1.2 Development Environment"]
    end
    
    RM -.-> CP1
    RM -.-> CP2
```

Key files in the root and data directories include:
- `README.md`: Outlines building instructions, extension installation steps, and references to official MIPS architecture manuals [README.md:1-36]().
- `extension.properties`: Defines metadata for the extension, including its name (`nanoMIPS`), description, authors, and version tokens [extension.properties:1-5]().
- `data/README.txt`: Explains the layout of the `data` directory, which hosts language specifications, importer opinions, and the language build script `data/buildLanguage.xml` [data/README.txt:1-14]().
- `LICENSE`: Contains the GNU General Public License v3 terms governing the distribution and modification of the codebase [LICENSE:1-138]().

Sources: [README.md:1-36](), [extension.properties:1-5](), [data/README.txt:1-14](), [LICENSE:1-138]()

## Child Pages & Architecture Overview

This parent page serves as a high-level index for the `ghidra-nanomips` codebase. Detailed technical workflows and environment setups are documented in the following child pages:

- **Getting Started: Build & Install**: Covers building the extension using the Gradle wrapper with the `-PGHIDRA_INSTALL_DIR` parameter, packaging the distribution ZIP file, and installing it through the Ghidra extension manager [README.md:9-16](). For details, see [Getting Started: Build & Install](#1.1).
- **Development Environment**: Outlines the Eclipse and GhidraDev integration setup, utilizing configuration files such as `.project`, `.classpath`, `.antProperties.xml`, `.gitignore`, alongside placeholder directories like `lib/` and `os/`. For details, see [Development Environment](#1.2).

Sources: [README.md:9-16]()

---

# Page: Getting Started: Build & Install

# Getting Started: Build & Install

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)

</details>



## Purpose and Scope
This page documents the build and installation process for the `ghidra-nanomips` processor module. It covers the configuration of the Gradle build script, the utilization of the Gradle wrapper, environment property resolution for Ghidra installations, distribution zip generation, and module installation within the Ghidra desktop application.

Sources: `README.md:1-17]`, `build.gradle:1-31]`

---

## Build System Configuration (`build.gradle`)
The build process is managed by `build.gradle`, which integrates with Ghidra's core extension framework [build.gradle:16-30](). 

### Property Resolution and Ghidra Integration
The script inspects the execution environment to locate the Ghidra installation directory. It checks two sources in order:
1. The `GHIDRA_INSTALL_DIR` environment variable (`System.env.GHIDRA_INSTALL_DIR`) [build.gradle:35-37]().
2. The Gradle project property (`project.hasProperty("GHIDRA_INSTALL_DIR")`) supplied via command line flags [build.gradle:38-40]().

If a valid installation directory path is found, `build.gradle` dynamically loads and applies Ghidra's internal extension build script located at `/support/buildExtension.gradle` relative to the installation path [build.gradle:42-44](). If neither source provides the path, the build halts and throws a `GradleException` [build.gradle:45-47]().

```groovy
def ghidraInstallDir

if (System.env.GHIDRA_INSTALL_DIR) {
	ghidraInstallDir = System.env.GHIDRA_INSTALL_DIR
}
else if (project.hasProperty("GHIDRA_INSTALL_DIR")) {
	ghidraInstallDir = project.getProperty("GHIDRA_INSTALL_DIR")
}

if (ghidraInstallDir) {
	apply from: new File(ghidraInstallDir).getCanonicalPath() + "/support/buildExtension.gradle"
}
else {
	throw new GradleException("GHIDRA_INSTALL_DIR is not defined!")
}
```

Sources: `build.gradle:32-48]`

---

### Build Configuration Architecture
The following diagram illustrates the relationship between the project's build files, the Gradle wrapper entry points, and the external Ghidra installation directory during the configuration phase.

```mermaid
graph TD
    UserCmd["User Command Line"] -->|Invokes| Gradlew["gradlew / gradlew.bat"]
    Gradlew -->|Executes Wrapper Jar| WrapperJar["gradle/wrapper/gradle-wrapper.jar"]
    WrapperJar -->|Reads Config| WrapperProps["gradle/wrapper/gradle-wrapper.properties"]
    WrapperJar -->|Evaluates Build Script| BuildGradle["build.gradle"]
    BuildGradle -->|Resolves Property| EnvCheck{"GHIDRA_INSTALL_DIR Set?"}
    EnvCheck -->|Yes| ApplyExt["Apply support/buildExtension.gradle"]
    EnvCheck -->|No| ThrowErr["Throw GradleException"]
    
    sub5["Code Entity Space"]
    class BuildGradle,WrapperJar,WrapperProps,Gradlew buildCode;
```

Sources: `README.md:9-11]`, `build.gradle:32-48]`, `gradle/wrapper/gradle-wrapper.properties:1-8]`, `gradlew:118-118]`, `gradlew.bat:73-77]`

---

## Execution & Build Workflow (`gradlew`)
The repository includes cross-platform Gradle wrapper scripts (`gradlew` for POSIX shells and `gradlew.bat` for Windows) [gradlew:1-192](), [gradlew.bat:1-92](). These scripts ensure the correct Gradle version specified in `gradle/wrapper/gradle-wrapper.properties` (Gradle `8.10.2`) is fetched and executed [gradle/wrapper/gradle-wrapper.properties:3-3]().

To build the extension package, invoke the Gradle wrapper and pass the `GHIDRA_INSTALL_DIR` project property pointing to your local Ghidra installation directory:

```console
$ ./gradlew -PGHIDRA_INSTALL_DIR=/opt/ghidra_11.0.3
```

Sources: `README.md:9-11]`, `gradle/wrapper/gradle-wrapper.properties:1-8]`, `gradlew:1-253]`, `gradlew.bat:1-92]`

---

## Extension Packaging and Installation
Upon successful execution of the Gradle build task, the build extension framework packages the compiled language modules, property files, and supporting resources into a distribution ZIP archive.

### Distribution and Installation Flow
The generated archive is placed inside the `dist` directory. Installing the module requires interacting with Ghidra's Extension Manager.

```mermaid
graph TD
    RunBuild["./gradlew -PGHIDRA_INSTALL_DIR"] -->|Executes Task| BuildExt["buildExtension.gradle"]
    BuildExt -->|Bundles Files| DistZip["dist/ghidra-nanomips-<version>.zip"]
    DistZip -->|User Selects| GhidraGUI["Ghidra Main Project Window"]
    GhidraGUI -->|Menu Action| InstallExt["File > Install Extensions"]
    InstallExt -->|Extracts To| GhidraExtDir["Ghidra Extensions Directory"]

    sub6["Code Entity Space"]
    class BuildExt,DistZip,GhidraGUI,InstallExt targetCode;
```

Sources: `README.md:13-17]`, `build.gradle:42-44]`

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.antProperties.xml](.antProperties.xml)
- [.classpath](.classpath)
- [.gitignore](.gitignore)
- [.project](.project)
- [lib/README.txt](lib/README.txt)
- [os/linux_x86_64/README.txt](os/linux_x86_64/README.txt)
- [os/mac_x86_64/README.txt](os/mac_x86_64/README.txt)
- [os/win_x86_64/README.txt](os/win_x86_64/README.txt)

</details>



## Purpose and Scope

This page details the configuration of the development environment for the `ghidra-nanomips` processor module using the Eclipse IDE and the GhidraDev plugin. It covers project metadata files (`.project` and `.antProperties.xml`), Java classpath configurations (`.classpath`), version control exclusion rules (`.gitignore`), and dependency/native placeholder directories (`lib/` and `os/`). 

Sources: [opt/ghidra_11.2.1](), [.project:1-30](), [.classpath:1-120](), [.antProperties.xml:1-5](), [.gitignore:1-67]()

---

## Eclipse and GhidraDev Project Metadata

The Eclipse project structure for `nanomips` is defined by metadata configuration files that bind the source tree to a specific Ghidra installation directory. The GhidraDev Eclipse plugin utilizes these files to resolve API references, execute Ant build scripts, and configure project builders.

### Project Description (`.project`)
The root project file configures Eclipse builders (`org.eclipse.jdt.core.javabuilder` and `org.eclipse.xtext.ui.shared.xtextBuilder`), project natures, and linked resources. Notably, it links the root Ghidra installation path (`/opt/ghidra_11.2.1`) directly into the workspace as a linked folder resource named `Ghidra` [.project:1-30]().

### Ant Properties (`.antProperties.xml`)
Generated automatically by the GhidraDev "Link Ghidra" command, `.antProperties.xml` stores the external property definition for the Ghidra installation directory (`ghidra.install.dir`), pointing build tasks to the local Ghidra suite path [.antProperties.xml:1-5]().

```mermaid
graph TD
    sub5["Eclipse IDE Workspace"] --> sub6[".project"]
    sub6 -->|defines linked resource| sub7["Ghidra (/opt/ghidra_11.2.1)"]
    sub8[".antProperties.xml"] -->|sets property| sub9["ghidra.install.dir"]
    sub9 --> sub7
```
*Figure 1: Eclipse Metadata to Ghidra Installation Binding.*

Sources: [.project:1-30](), [.antProperties.xml:1-5]()

---

## Classpath and Dependency Management

The Java build path is controlled by `.classpath`, which registers source code directories and links external JAR dependencies from the parent Ghidra installation.

### Source Entries
The project defines multiple source folders under `src/` and script directories to accommodate Java source code, help documentation, resource bundles, and Ghidra utility scripts [.classpath:1-6]():
* `src/main/java`: Processor module implementation and processor spec handlers.
* `src/main/help`: Module-specific help documentation sources.
* `src/main/resources`: Extension configuration assets (`Module.manifest`, `.opinion`, `.ldefs`, etc.).
* `ghidra_scripts`: Python and Java scripts packaged with or executed inside the module context.

### Library Dependencies
External library dependencies reference `.jar` archives and source zips located inside the Ghidra installation tree. These include core processors, features such as BSim, and shared framework utilities [.classpath:7-120]():
* Processor support jars (`68000.jar`, `8051.jar`, `AARCH64.jar`, `ARM.jar`, `Atmel.jar`) [.classpath:9-38]()
* BSim feature jars (`postgresql-42.6.2.jar`, `json-simple-1.1.1.jar`, `h2-2.2.220.jar`, `BSim.jar`) [.classpath:39-73]()
* Base framework and OSGi bundles (`Base.jar`, `org.apache.felix.framework-7.0.5.jar`, `biz.aQute.bndlib-7.0.0.jar`) [.classpath:79-113]()

```mermaid
graph TD
    sub10[".classpath"] --> sub11["src/main/java"]
    sub10 --> sub12["src/main/help"]
    sub10 --> sub13["src/main/resources"]
    sub10 --> sub14["ghidra_scripts"]
    sub10 --> sub15["JRE_CONTAINER"]
    sub10 --> sub16["Ghidra JARs (/opt/ghidra_11.2.1/Ghidra/...)"]
    sub16 --> sub17["Base.jar"]
    sub16 --> sub18["BSim.jar"]
    sub16 --> sub19["Processor JARs"]
```
*Figure 2: Classpath Source and Library Mapping.*

Sources: [.classpath:1-120]()

---

## Build Artifacts and Version Control Exclusion

The `.gitignore` configuration prevents local build outputs, compilation artifacts, IDE metadata, and temporary files from being committed to version control [.gitignore:1-67]().

| Ignored Pattern | Category | Description |
| :--- | :--- | :--- |
| `.gradle/`, `build/`, `dist/` | Build Outputs | Gradle cache, compilation output directory, and extension distribution zip files |
| `*.sla` | SLEIGH Artifacts | Compiled binary SLEIGH language processor specification files |
| `.metadata`, `bin/`, `tmp/` | IDE Workspace | Eclipse local workspace files and compilation output |
| `*.launch`, `.settings/`, `.cproject` | IDE Configurations | Local run configurations and tool-specific project files |
| `local.properties` | Local Configs | Machine-specific build property configurations |

Sources: [.gitignore:1-67]()

---

## Placeholder Directories (`lib/` and `os/`)

The module layout includes placeholder directories that accommodate optional dependencies and platform-specific native binaries.

### Library Placeholder (`lib/`)
The `lib/` directory is designed to contain external Java Archive (`.jar`) files required by the module. Libraries can be added manually or populated automatically via Maven/Gradle dependency blocks [lib/README.txt:1-3]().

### Operating System Native Directories (`os/`)
Platform-specific subdirectories under `os/` are reserved for native binaries (`.exe` or shared libraries) required by processor extensions [os/linux_x86_64/README.txt:1-3](), [os/mac_x86_64/README.txt:1-3](), [os/win_x86_64/README.txt:1-3](). 
* `os/linux_x86_64/` [os/linux_x86_64/README.txt:1-3]()
* `os/mac_x86_64/` [os/mac_x86_64/README.txt:1-3]()
* `os/win_x86_64/` [os/win_x86_64/README.txt:1-3]()

If a processor module does not depend on native execution binaries, these directories can be omitted or left as empty structural placeholders.

Sources: [lib/README.txt:1-3](), [os/linux_x86_64/README.txt:1-3](), [os/mac_x86_64/README.txt:1-3](), [os/win_x86_64/README.txt:1-3]()

---

# Page: Language Module Architecture

# Language Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/buildLanguage.xml](data/buildLanguage.xml)
- [data/languages/nanomips.ldefs](data/languages/nanomips.ldefs)
- [data/languages/nanomips.opinion](data/languages/nanomips.opinion)
- [data/sleighArgs.txt](data/sleighArgs.txt)

</details>



This page details how Ghidra language modules are assembled for the nanoMIPS architecture. Ghidra language definitions tie together processor specifications, compiler calling conventions, register and memory spaces, and SLEIGH instruction translation rules into a unified binary analysis target.

---

## Architecture Overview and Component Assembly

The language module relies on several configuration files, build scripts, and processor description files stored under the `data/` directory. These components dictate how Ghidra recognizes, decodes, and analyzes nanoMIPS binaries.

### Component Relationship Diagram

```mermaid
graph TD
    Def["nanomips.ldefs"] -->|Registers| SLA["nanomips.slaspec"]
    Def -->|ABI/Stack| CSC[nanomips.cspec]
    Def -->|PC/Context| PSC[nanomips.pspec]
    SLA -->|Compiles to| SLA_BIN["nanomips.sla"]
    Build["buildLanguage.xml"] -->|Invokes Sleigh Compiler| SLA_BIN
    Args["sleighArgs.txt"] -->|Compiler Flags| Build
    Opn["nanomips.opinion"] -->|ELF Mapping| GhidraLoader[Ghidra Importer]

    subgraph "Code Entity Space"
        Def
        SLA
        CSC
        PSC
        SLA_BIN
        Build
        Args
        Opn
    end
```
*Sources: [data/languages/nanomips.ldefs:1-19](), [data/buildLanguage.xml:1-50](), [data/sleighArgs.txt:1-7](), [data/languages/nanomips.opinion:1-1-13]()*

---

## 2.1 Processor & Compiler Specs

Processor specifications (`.pspec`) and compiler specifications (`.cspec`) define run-time environment parameters such as program counters, stack layout, register preservation rules, and function calling conventions. 

For full technical details on register contexts, default base addresses, stack pointers, and function parameter passing semantics, see [Processor & Compiler Specs](#2.1).

*Sources: [data/languages/nanomips.ldefs:13-16]()*

---

## 2.2 Register & Memory Model (slaspec)

The core translation engine uses SLEIGH source files (`.slaspec` and `.sinc`) to define address spaces, General Purpose Registers (GPRs), Coprocessor 0 (`CP0`) registers, bitranges, and execution context flags. 

For comprehensive breakdowns of address spaces, register definitions, and file inclusion hierarchies, see [Register & Memory Model (slaspec)](#2.2).

*Sources: [data/languages/nanomips.ldefs:12]() *

---

## 2.3 Language Registration and Loader Hints

Language modules are integrated into Ghidra using language definition files (`.ldefs`), importer mapping rules (`.opinion`), build scripts (`buildLanguage.xml`), and compiler argument templates (`sleighArgs.txt`).

### Language Definition Entries

The `nanomips.ldefs` file declares the processor identity, endianness, word size, and references to the compiled `.sla` file, processor specification, and compiler specification:

```xml
   <language processor="nanoMIPS"
            endian="little"
            size="32"
            variant="default"
            version="1.0"
            slafile="nanomips.sla"
            processorspec="nanomips.pspec"
            id="nanomips:LE:32:default">
    <description>nanoMIPS Language Module</description>
    <compiler name="default" spec="nanomips.cspec" id="default"/>
  </language> 
```
*Sources: [data/languages/nanomips.ldefs:7-17]()*

### Sleigh Compilation and Build Configuration

The translation of SLEIGH source code into binary `.sla` files is automated via Apache Ant using `buildLanguage.xml`. The compiler reads argument preferences from `sleighArgs.txt`:

```
# Add sleigh compiler options to this file (one per line)
-t
```
*Sources: [data/sleighArgs.txt:1-7](), [data/buildLanguage.xml:37-46]()*

### Loader Mapping (`.opinion`)

ELF binary loaders use opinion files to map machine identifiers (such as ELF e_machine or processor flags) to the correct Ghidra language ID (`nanomips:LE:32:default`). 

For full details on registration entries, ELF mapping constraints, and Ant compilation targets, see [Language Registration and Loader Hints](#2.3).

*Sources: [data/languages/nanomips.ldefs:1-19](), [data/languages/nanomips.opinion:1-12](), [data/buildLanguage.xml:1-50]()*

---

# Page: Processor & Compiler Specs

# Processor & Compiler Specs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/languages/nanomips.cspec](data/languages/nanomips.cspec)
- [data/languages/nanomips.pspec](data/languages/nanomips.pspec)

</details>



## Purpose and Scope
This section covers the processor and compiler specifications for the nanoMIPS architecture module, implemented via `nanomips.pspec` and `nanomips.cspec`. These configuration files define the program counter register, data organization, global memory and register ranges, stack pointers, return addresses, and calling conventions (`__stdcall`) used by Ghidra's analysis engine and decompiler.

---

## 1. Processor Specification (`nanomips.pspec`)
The processor specification file [`data/languages/nanomips.pspec`](data/languages/nanomips.pspec) defines processor-specific properties required by Ghidra. For nanoMIPS, its primary role is designating the program counter register.

* **Program Counter (`pc`)**: Configures the designated program counter register used during control-flow reconstruction and decompiler control flow analysis.

```xml
<processor_spec>
  <programcounter register="pc"/>
</processor_spec>
```

```
+-------------------------------------------------------------+
|                  nanomips.pspec                             |
|  +-------------------------------------------------------+  |
|  | <processor_spec>                                      |  |
|  |   <programcounter register="pc"/>                     |  |
|  | </processor_spec>                                     |  |
  +-------------------------------------------------------+  |
                          |                                   |
                          v                                   |
           [Ghidra Decompiler / Emulation Engine]             |
           Tracks control flow via "pc" register              |
+-------------------------------------------------------------+
```
*Sources: [`data/languages/nanomips.pspec`](data/languages/nanomips.pspec)*

---

## 2. Compiler Specification (`nanomips.cspec`)
The compiler specification file [`data/languages/nanomips.cspec`](data/languages/nanomips.cspec) defines the ABI (Application Binary Interface), data organization, global ranges, stack pointers, return addresses, and function calling conventions.

### 2.1 Data Organization and Globals
* **Pointer Size**: Defined as 4 bytes (32-bit architecture).
* **Function Pointer Alignment**: Aligned to 2-byte boundaries (`<funcptr align="2"/>`).
* **Global Ranges**: Encompasses the entire `ram` space as well as Coprocessor 0 (CP0) control registers located in the register space from offset `0x200` to `0x2200`.

```xml
<data_organization>
  <pointer_size value="4" />
</data_organization>
<funcptr align="2"/>
<global>
  <range space="ram"/>
  <!-- CP0 registers -->
  <range space="register" first="0x200" last="0x2200"/>
</global>
```

### 2.2 Stack and Return Address
* **Stack Pointer**: Bound to the register `sp` in the `ram` space (`<stackpointer register="sp" space="ram"/>`).
* **Return Address**: Stored in the `ra` register (`<returnaddress><register name="ra"/></returnaddress>`).

```
+-------------------------------------------------------------+
|                  nanomips.cspec Memory Model                |
|                                                             |
|  Global Ranges:                                             |
|   - ram space (0x00000000 - 0xFFFFFFFF)                     |
|   - register space: CP0 registers (0x200 - 0x2200)          |
|                                                             |
|  Stack & Control:                                           |
|   - Stack Pointer: register "sp" (space="ram")              |
|   - Return Address: register "ra"                           |
+-------------------------------------------------------------+
```
*Sources: [`data/languages/nanomips.cspec`](data/languages/nanomips.cspec)*

---

## 3. Calling Conventions (`__stdcall`)
The default function prototype [`__stdcall`](data/languages/nanomips.cspec) specifies input argument passing, return value locations, and preserved registers across function calls.

### 3.1 Input Parameters (`<input>`)
Arguments are passed in registers `a0` through `a7` for values up to 4 bytes. Overflow arguments are passed on the stack with 16-byte alignment (`<addr offset="0" space="stack"/>`).

| Parameter Entry | Storage Type | Identifier / Offset |
|-----------------|--------------|---------------------|
| 1st - 8th Args  | Register     | `a0`, `a1`, `a2`, `a3`, `a4`, `a5`, `a6`, `a7` |
| Overflow Args   | Stack        | Stack space (16-byte aligned) |

### 3.2 Output Values (`<output>`)
Return values up to 4 bytes are placed in registers `a0` and `a1`.

### 3.3 Unaffected Registers (`<unaffected>`)
The callee must preserve the stack pointer and specific saved registers:
* `sp` [`data/languages/nanomips.cspec:59`]()
* `s0`, `s1`, `s2`, `s3`, `s4`, `s5`, `s6`, `s7` [`data/languages/nanomips.cspec:60-67`]()

```
+-------------------------------------------------------------+
|                  Function Prototype: __stdcall              |
|                                                             |
|   Inputs:                                                   |
|    [a0, a1, a2, a3, a4, a5, a6, a7] -> Register Pentries     |
|    [Stack space, align=16]          -> Overflow Pentry      |
|                                                             |
|   Outputs:                                                  |
|    [a0, a1]                         -> Return Value         |
|                                                             |
|   Unaffected (Caliee-saved):                                |
|    [sp, s0, s1, s2, s3, s4, s5, s6, s7]                     |
+-------------------------------------------------------------+
```
*Sources: [`data/languages/nanomips.cspec`](data/languages/nanomips.cspec)*

---

# Page: Register & Memory Model (slaspec)

# Register & Memory Model (slaspec)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/languages/nanomips.slaspec](data/languages/nanomips.slaspec)

</details>



## Purpose & Scope

This page documents the memory and register model configuration for the nanoMIPS architecture within the Ghidra processor module, as defined in `data/languages/nanomips.slaspec` [data/languages/nanomips.slaspec:1-11](). It covers the definition of address spaces, endianness, instruction alignment, General Purpose Registers (GPRs), and Coprocessor 0 (CP0) control registers, along with their respective sizing macros.

Sources: `data/languages/nanomips.slaspec:1-11`

---

## Memory Spaces and Directives

The SLEIGH specification for nanoMIPS establishes global processor properties, including compilation constants, endianness, instruction alignment, and memory spaces.

```
+-------------------------------------------------------+
|                nanoMIPS Architecture                  |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|            data/languages/nanomips.slaspec            |
| - @define REGSIZE "4"                                 |
| - @define C0REGSIZE "8"                               |
| - define endian=little;                               |
| - define alignment=2;                                 |
+-------------------------------------------------------+
        |                                       |
        v                                       v
+-------------------------------+   +-------------------------------+
|      define space ram         |   |    define space register      |
|  - type=ram_space             |   |  - type=register_space        |
|  - size=4, default            |   |  - size=4                     |
+-------------------------------+   +-------------------------------+
```

### Directives and Constants
* **`REGSIZE` Macro**: Defined as `"4"` bytes (32 bits), governing the default size of standard processor registers [data/languages/nanomips.slaspec:3]().
* **`C0REGSIZE` Macro**: Defined as `"8"` bytes (64 bits), applied to Coprocessor 0 registers which support 64-bit widths [data/languages/nanomips.slaspec:4]().
* **Endianness**: Explicitly declared as little-endian [data/languages/nanomips.slaspec:6]().
* **Alignment**: Instruction alignment is set to 2 bytes (`define alignment=2;`), reflecting nanoMIPS variable-length instruction encoding (16-bit, 32-bit, and 48-bit instructions) [data/languages/nanomips.slaspec:7]().

### Address Spaces
* **`ram`**: Configured as a `ram_space` with a size of 4 bytes, marked as the `default` space for memory references [data/languages/nanomips.slaspec:9]().
* **`register`**: Configured as a `register_space` with a size of 4 bytes, holding architectural state [data/languages/nanomips.slaspec:10]().

Sources: `data/languages/nanomips.slaspec:1-11`

---

## General Purpose Registers (GPRs)

The GPR block is defined within the `register` space starting at offset `0x00` with a size matching `$(REGSIZE)` (4 bytes) [data/languages/nanomips.slaspec:12-25](). The architecture defines 32 core registers including the hardwired zero register, temporary registers, argument registers, saved registers, and the program counter (`pc`).

```
+-------------------------------------------------------+
|               Register Space (0x00)                   |
+-------------------------------------------------------+
| zero, at, t4, t5, a0-a7, t0-t3, s0-s7, t8, t9, k0, k1 |
| gp, sp, fp, ra, pc                                    |
+-------------------------------------------------------+
                           |
                           v
              "Mapped to architectural GPRs"
```

### Register Layout Table

| Offset Range | Registers Defined | Description |
| :--- | :--- | :--- |
| `0x00` - `0x7C` | `zero`, `at`, `t4`, `t5`, `a0`-`a7`, `t0`-`t3`, `s0`-`s7`, `t8`, `t9`, `k0`, `k1`, `gp`, `sp`, `fp`, `ra`, `pc` | 32-bit GPRs and Program Counter (`pc`) |

```c
define register offset=0x00 size=$(REGSIZE) [
	zero
	at
	t4 t5
	a0 a1 a2 a3
	a4 a5 a6 a7
	t0 t1 t2 t3
	s0 s1 s2 s3
	s4 s5 s6 s7
	t8 t9
	k0 k1
	gp sp fp ra
	pc
];
```

Sources: `data/languages/nanomips.slaspec:12-25`

---

## Coprocessor 0 (CP0) Registers

Coprocessor 0 control and status registers are mapped starting at offset `0x200` in the `register` space [data/languages/nanomips.slaspec:27-51](). Unlike GPRs, these registers use `$(C0REGSIZE)` (8 bytes) to accommodate 64-bit register widths [data/languages/nanomips.slaspec:4,27]().

```
+-------------------------------------------------------+
|               Register Space (0x200)                  |
+-------------------------------------------------------+
| C0.Index, C0.MVPControl, C0.Status, C0.Cause, C0.EPC  |
| (Includes reserved/unnamed placeholder slots)         |
+-------------------------------------------------------+
```

### Major CP0 Registers
* **Control & Management**: `C0.Index`, `C0.Random`, `C0.EntryLo0`, `C0.EntryLo1`, `C0.Context`, `C0.PageMask`, `C0.Wired`, `C0.HWREna` [data/languages/nanomips.slaspec:28-35]()
* **Exception & Debug**: `C0.BadVAddr`, `C0.Count`, `C0.EntryHi`, `C0.Compare`, `C0.Status`, `C0.Cause`, `C0.EPC`, `C0.PRId`, `C0.Config` [data/languages/nanomips.slaspec:36-44]()
* **Multithreading & Virtualization Extensions**: `C0.MVPControl`, `C0.VPEControl`, `C0.TCStatus`, `C0.GuestCtl1`, `C0.Debug` [data/languages/nanomips.slaspec:28-51]()
* **Reserved/Padding Slots**: Unnamed or indexed placeholders (e.g., `c0_0_5`, `c0_20_0`) maintain strict alignment with the hardware Coprocessor 0 register numbering scheme [data/languages/nanomips.slaspec:28-51]().

Sources: `data/languages/nanomips.slaspec:27-51`

---

## Register Space Architecture Mapping

The following diagram bridges the natural language conceptual view of nanoMIPS execution contexts to their concrete specifications within `nanomips.slaspec` [data/languages/nanomips.slaspec:1-51]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["NanoMIPS Architectural Model"]
        NC1["General Purpose Registers (GPRs)"]
        NC2["Program Counter (pc)"]
        NC3["Coprocessor 0 (CP0) Control Registers"]
        NC4["System Memory (RAM)"]
    end

    subgraph CodeEntitySpace["data/languages/nanomips.slaspec"]
        CE1["define register offset=0x00 size=$(REGSIZE)"]
        CE2["pc (included in GPR block at offset 0x7C)"]
        CE3["define register offset=0x200 size=$(C0REGSIZE)"]
        CE4["define space ram type=ram_space size=4 default"]
    end

    NC1 -->|AllocatedAt| CE1
    NC2 -->|AllocatedAt| CE2
    NC3 -->|AllocatedAt| CE3
    NC4 -->|DefinedAs| CE4
```

Sources: `data/languages/nanomips.slaspec:1-51`

---

# Page: Language Registration and Loader Hints

# Language Registration and Loader Hints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/buildLanguage.xml](data/buildLanguage.xml)
- [data/languages/nanomips.ldefs](data/languages/nanomips.ldefs)
- [data/languages/nanomips.opinion](data/languages/nanomips.opinion)
- [data/sleighArgs.txt](data/sleighArgs.txt)

</details>



This page details how the nanoMIPS language module is registered with Ghidra's software modeling framework, how binary files are mapped to the language via loader opinions, and how source SLEIGH files are compiled into binary `.sla` artifacts using Ant build configurations and compilation arguments.

---

## 1. Language Registration (`nanomips.ldefs`)

Ghidra discovers available processor languages through XML language definition files known as `.ldefs` files. The `nanomips.ldefs` file registers the nanoMIPS processor specification, architecture size, endianness, and associated specification files with the Ghidra framework.

The core registration is encapsulated within the `<language_definitions>` root element, defining a single 32-bit little-endian nanoMIPS target [`data/languages/nanomips.ldefs:5-19`]().

```xml
<language processor="nanoMIPS"
         endian="little"
         size="32"
         variant="default"
         version="1.0"
         slafile="nanomips.sla"
         processorspec="nanomips.pspec"
         id="nanomips:LE:32:default">
 <description>nanoMIPS Language Module</description>
 <compiler name="default" spec="nanomips.cspec" id="default"/>
</language>
```

### Key Attributes and References
* **`processor`**: Specifies `"nanoMIPS"` as the target architecture family.
* **`endian`**: Set to `"little"`, reflecting nanoMIPS little-endian memory layout.
* **`size`**: Declares a pointer/register width of `32` bits.
* **`id`**: Unique language identifier string: `nanomips:LE:32:default`.
* **`slafile`**: Points to the compiled SLEIGH output binary `nanomips.sla`.
* **`processorspec`**: Links to `nanomips.pspec` for processor-specific memory and register states.
* **`compiler`**: Defines the default compiler specification (`nanomips.cspec`) linked via `id="default"`.

```mermaid
graph TD
    ldefs["nanomips.ldefs"] -->|Registers ID| lang["nanomips:LE:32:default"]
    ldefs -->|Compiles to| sla["nanomips.sla"]
    ldefs -->|References| pspec["nanomips.pspec"]
    ldefs -->|References| cspec["nanomips.cspec"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class ldefs,sla,pspec,cspec,lang default;
```
*Sources: `data/languages/nanomips.ldefs:1-19`*

---

## 2. Loader Hints and Importer Mapping (`nanomips.opinion`)

Ghidra's import subsystem utilizes `.opinion` files to map binary container formats (such as ELF or COFF) to registered Ghidra languages based on header magic numbers, machine types, or flags.

In `nanomips.opinion`, the mapping structures are established inside an `<opinions>` root element [data/languages/nanomips.opinion:1-12](). Although the default implementation currently provides commented-out architectural templates, it documents the structural requirements for matching loaders and compiler specs:

```xml
<opinions>
<!-- Example of importer opinions - commented-out to prevent use by Ghidra -->
<!-- The primary and secondary constraint values must be specifide as a decimal string -->
<!--
    <constraint loader="Executable and Linking Format (ELF)" compilerSpecID="default">
    		<constraint primary="40"   secondary="123"  processor="Skel"  size="16" variant="default" />
    </constraint>
    <constraint loader="MS Common Object File Format (COFF)" compilerSpecID="default">
        <constraint primary="61"                    processor="Skel"  size="16" variant="default" />
    </constraint>
-->
</opinions>
```

### Opinion Mapping Mechanics
* **`loader`**: Identifies the binary parsing subsystem (e.g., `Executable and Linking Format (ELF)`).
* **`constraint primary`**: Typically maps to the ELF `e_machine` architecture identifier or COFF machine type (represented as a decimal string) [data/languages/nanomips.opinion:3-6]().
* **`constraint secondary`**: Maps to extended machine flags or ABI variants.
* **`compilerSpecID`**: Links the matched binary directly to the appropriate compiler spec (e.g., `default`) [data/languages/nanomips.opinion:5]() .

*Sources: `data/languages/nanomips.opinion:1-12`*

---

## 3. SLEIGH Compilation Configuration (`buildLanguage.xml` & `sleighArgs.txt`)

Before Ghidra can load the nanoMIPS processor module, source SLEIGH files must be compiled into binary `.sla` format. This process is orchestrated by `data/buildLanguage.xml`, which executes Ghidra's internal SLEIGH compiler class `ghidra.pcodeCPort.slgh_compile.SleighCompile` [data/buildLanguage.xml:11]().

### Build Pipeline and Classpath Resolution
The Ant script imports workspace properties from `../.antProperties.xml` (generated by the GhidraDev Eclipse plugin) and constructs a classpath pointing to Ghidra framework libraries [data/buildLanguage.xml:13-31]().

```mermaid
graph TD
    antFile["buildLanguage.xml"] -->|Imports| props[".antProperties.xml"]
    antFile -->|Reads Options| args["sleighArgs.txt"]
    antFile -->|Invokes Java| compiler["ghidra.pcodeCPort.slgh_compile.SleighCompile"]
    
    subgraph GhidraFramework
        swm["SoftwareModeling/lib/*.jar"]
        gen["Generic/lib/*.jar"]
        util["Utility/lib/*.jar"]
    end
    
    compiler -->|Resolves Classpath| swm
    compiler -->|Resolves Classpath| gen
    compiler -->|Resolves Classpath| util
    compiler -->|Compiles Source| source["./languages"]
    source -->|Outputs| sla["nanomips.sla"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class antFile,props,args,compiler,swm,gen,util,source,sla default;
```
*Sources: `data/buildLanguage.xml:9-50`*

### Compiler Arguments (`sleighArgs.txt`)
Compiler flags passed during the build process are governed by `data/sleighArgs.txt`. Each option is defined on a separate line and prefixed with a hyphen [data/sleighArgs.txt:1-3]():

```text
# Add sleigh compiler options to this file (one per line) which will
# be used when compiling each language within this module.
# All options should start with a '-' character.
#
# IMPORTANT: The -a option should NOT be specified
#
-t
```

* **`-t`**: Enables tracking or strict type-checking modes within the SLEIGH compiler engine.
* **Note**: The `-a` argument must be omitted from `sleighArgs.txt` because `buildLanguage.xml` automatically supplies the target language directory (`./languages`) during the Java invocation task [data/sleighArgs.txt:5-7](), [data/buildLanguage.xml:44-46]().

*Sources: `data/sleighArgs.txt:1-7](), [data/buildLanguage.xml:37-48`*

---

# Page: SLEIGH Instruction Semantics

# SLEIGH Instruction Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/languages/nanomips.sinc](data/languages/nanomips.sinc)

</details>



## Purpose and Scope

This page provides an architectural overview of instruction decoding and p-code generation for the nanoMIPS processor module in Ghidra. The SLEIGH specification language bridges raw instruction binary data and Ghidra's intermediate language (p-code). The core instruction semantics are primarily implemented in `data/languages/nanomips.sinc` [data/languages/nanomips.sinc:1-298] and related extension include files. 

As a parent page, this document outlines the high-level concepts of token parsing, core semantics, register-list block operations, and multithreading extensions. For deep technical details, refer to the respective child pages.

Sources: `data/languages/nanomips.sinc:1-298`

---

## 3.1 Instruction Decoding: Tokens, Pools, Operands

Instruction decoding in nanoMIPS relies on defining fixed-width token structures—specifically `instrhi`, `instrlo`, and `data16`—each representing 16-bit chunks of instruction stream data [data/languages/nanomips.sinc:3-216]. Because nanoMIPS features variable-length instructions (16-bit, 32-bit, and 48-bit), the decoding architecture uses hierarchical opcode pools (`hi_pool10_6`, `lo_pool15_1`, etc.) to route bit patterns to specific constructors.

Register fields often have complex or disjointed encodings due to the dense packing of the nanoMIPS instruction set architecture (ISA). To handle this, `nanomips.sinc` attaches variables to specialized register lists (e.g., `rt_att`, `rs_att`, `rd3`, and split-bit groups like `rd2_msb0` and `rd2_msb1`) mapping raw bitfields directly to architecture GPRs and zero-registers [data/languages/nanomips.sinc:218-298].

```mermaid
graph TD
    subcode["Natural Language Space"] --> CodeSpace["Code Entity Space"]
    
    subcode -->|"Major Opcode / Pool"| C1["hi_pool10_6 (10, 15)"]
    subcode -->|"Register Target Field"| C2["rt_att (5, 9)"]
    subcode -->|"Disjointed Register MSB"| C3["rd2_msb0 (8, 8)"]
    
    C1 --> SINC1["data/languages/nanomips.sinc:5"]
    C2 --> SINC2["data/languages/nanomips.sinc:35"]
    C3 --> SINC3["data/languages/nanomips.sinc:52"]
    
    SINC2 --> ATTACH["attach variables [...] [ zero at ... ]"]
    ATTACH --> SINC4["data/languages/nanomips.sinc:218-230"]
```

For detailed information on bitfields, token definitions, opcode routing, and disjoint register sub-constructors, see [Instruction Decoding: Tokens, Pools, Operands](#3.1).

Sources: `data/languages/nanomips.sinc:3-298`

---

## 3.2 Core Instruction Semantics

Core instruction semantics map nanoMIPS operations into Ghidra p-code primitives (`INT_ADD`, `INT_AND`, `BRANCH`, `LOAD`, `STORE`, etc.). The language module implements standard arithmetic, bit-manipulation, shifts, conditional branches, and load/store operations within the primary sinc framework. 

System-level instructions, such as Coprocessor 0 (`CP0`) register accesses (e.g., `MFC0`, `MTC0`), are also defined using specialized operand constructors that interact with the processor state spaces declared in the register model.

For detailed breakdown of arithmetic, logic, branching, load/store implementations, and intrinsic p-code transformations, see [Core Instruction Semantics](#3.2).

Sources: `data/languages/nanomips.sinc:1-298`

---

## 3.3 SAVE/RESTORE and Load/Store Multiple

nanoMIPS includes compact function prologue and epilogue instructions (`SAVE`, `RESTORE`, and multi-register load/store variants) to optimize code size. These instructions manipulate register lists simultaneously using specialized bitfield encoders.

In the SLEIGH implementation, these are handled via dedicated register-list constructors such as `reglist_lwm`, `reglist_swm`, and compact size variants (`reglist_sv16`, `rs16`, `sv32`, `rs32`). They rely heavily on base address tracking via `load_multiple_base` semantics to correctly execute sequential memory operations and stack adjustments.

For detailed coverage of register-list constructors and block memory access patterns, see [SAVE/RESTORE and Load/Store Multiple](#3.3).

Sources: `data/languages/nanomips.sinc:1-298`

---

## 3.4 Multithreading Extension (`nanomips_mt.sinc`)

The nanoMIPS Multithreading Application Specific Extension (MT ASE) introduces instructions for thread management, synchronization, and virtual processor control. These instructions are separated into an extension file (`nanomips_mt.sinc`) which is included directly by the primary specification file.

```mermaid
graph TD
    MTConcept["Multithreading ASE Spec"] --> File["nanomips_mt.sinc"]
    File --> MainSinc["nanomips.slaspec include directive"]
    
    subgraph "Code Entity Space"
        MTConcept --> T1["Thread Control Instructions"]
        MTConcept --> T2["Synchronization Primitives"]
        T1 --> E1["MT ASE Constructors"]
        T2 --> E2["P-code generation for TC/VP state"]
    end
```

For detailed specifications of MT ASE instructions, multi-threaded context handling, and integration syntax, see [Multithreading Extension (nanomips_mt.sinc)](#3.4).

Sources: `data/languages/nanomips.sinc:1-298`

---

# Page: Instruction Decoding: Tokens, Pools, Operands

# Instruction Decoding: Tokens, Pools, Operands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/languages/nanomips.sinc](data/languages/nanomips.sinc)

</details>



## Purpose and Scope

This page covers the foundational instruction decoding mechanics of the `ghidra-nanomips` module, implemented primarily in `data/languages/nanomips.sinc` [data/languages/nanomips.sinc:1-3945](). It details how 16-bit and 32-bit nanoMIPS instructions are broken down into SLEIGH token fields (`instrhi`, `instrlo`, and `data16`), how major and minor opcode pools organize the instruction space, how architectural registers are attached to bit-field variables, and how disjoint register sub-constructors handle non-contiguous or split-bit register encodings.

Sources: [data/languages/nanomips.sinc:1-3945]()

---

## Token Definitions: `instrhi`, `instrlo`, and `data16`

SLEIGH uses `define token` blocks to describe the bit layouts of instruction words retrieved from memory. The nanoMIPS instruction set architecture (ISA) mixes 16-bit, 32-bit, and 48-bit instructions. To parse these, the SLEIGH specification defines three primary 16-bit token structures in `data/languages/nanomips.sinc`:

1. **`instrhi`**: Represents the high 16 bits of an instruction word (or a standalone 16-bit instruction). It contains major pool selectors (`hi_pool10_6`), shift amounts, hint bits, and various register field variants (`rt_att`, `rs_att`, `rd1`, `rd3`, etc.) [data/languages/nanomips.sinc:3-120]().
2. **`instrlo`**: Represents the low 16 bits of a 32-bit instruction word. It defines secondary pools (`lo_pool15_1`, `lo_pool12_4`, etc.) and low-half register specifiers (`rd_att`, `ru_att`) as well as low immediates [data/languages/nanomips.sinc:121-206]().
3. **`data16`**: Represents raw 16-bit data fields and extended immediates, such as `hi_simm16`, `lo_imm16`, and `uimm16` [data/languages/nanomips.sinc:208-216]().

```mermaid
graph TD
    Memory["Instruction Memory Stream"] -->|16-bit Chunk| TokenHi["define token instrhi(16)"]
    Memory -->|Next 16-bit Chunk| TokenLo["define token instrlo(16)"]
    Memory -->|Data / Imm Chunk| TokenData["define token data16(16)"]
    
    TokenHi --> HiFields["hi_pool10_6, rt_att, rs_att, u_imm5"]
    TokenLo --> LoFields["lo_pool15_1, rd_att, ru_att, lo_uimm11_5"]
    TokenData --> DataFields["hi_simm16, lo_imm16, uimm16"]

    HiFields --> SleighDecoder["SLEIGH P-code Semantics"]
    LoFields --> SleighDecoder
    DataFields --> SleighDecoder
```
*Diagram 1: Token partitioning and field extraction flow from instruction memory.*

Sources: [data/languages/nanomips.sinc:3-216]()

---

## Opcode Pools and Hierarchy

NanoMIPS instructions are decoded via hierarchical opcode pools embedded within the token fields. The `instrhi` token extracts major instruction groups using high-bit ranges, such as `hi_pool10_6 = (10, 15)` [data/languages/nanomips.sinc:5](), which distinguishes major instruction categories, P32 pools, and P16 pools. Similarly, `instrlo` defines fine-grained pools like `lo_pool12_4 = (12, 15)` [data/languages/nanomips.sinc:125]() and `lo_pool9_7 = (9, 15)` [data/languages/nanomips.sinc:133]() to resolve minor opcodes within 32-bit instructions.

Sources: [data/languages/nanomips.sinc:3-206]()

---

## Register Attachments and Mappings

Once bit fields are extracted into token variables, they must be associated with architectural registers using SLEIGH's `attach variables` directive. The standard general-purpose registers (GPRs) are mapped to attributes such as `rt_att`, `rs_att`, and `rd_att` [data/languages/nanomips.sinc:218-230]().

| Variable Group | Bit Range / Source | Attached Registers |
| :--- | :--- | :--- |
| `rt_att`, `rs_att`, `rd_att`, `ru_att` | Various (e.g., `[5, 9]`, `[0, 4]`, `[11, 15]`) [data/languages/nanomips.sinc:35,40,171,174]() | `zero`, `at`, `t4`-`t5`, `a0`-`a7`, `t0`-`t3`, `s0`-`s7`, `t8`-`t9`, `k0`-`k1`, `gp`, `sp`, `fp`, `ra` [data/languages/nanomips.sinc:218-230]() |
| `rd1` | `(8, 8)` [data/languages/nanomips.sinc:48]() | `a0`, `a1` [data/languages/nanomips.sinc:238-240]() |
| `rd3`, `rt3`, `rs3` | 3-bit fields [data/languages/nanomips.sinc:59-68]() | `s0`-`s3`, `a0`-`a3` [data/languages/nanomips.sinc:261-264]() |

Sources: [data/languages/nanomips.sinc:218-230]()

---

## Disjoint Register Sub-Constructors and Split MSBs

Certain nanoMIPS instruction encodings feature non-contiguous or split bit fields for register specifiers (notably 2-bit and 4-bit registers where the Most Significant Bit (MSB) is located elsewhere in the instruction word). As noted in code comments referencing issue #4140, disjoint MSBs require explicit grouping per possible bit value or context registration [data/languages/nanomips.sinc:51,71]().

For instance, 4-bit register specifiers with split MSBs are separated into `_msb0` and `_msb1` variants:

```mermaid
graph TD
    RawBit["Instruction Word Bit Field"] -->|MSB = 0| MSB0["rt4_msb0 Field (5, 7)"]
    RawBit -->|MSB = 1| MSB1["rt4_msb1 Field (5, 7)"]
    
    MSB0 --> Attach0["attach variables rt4_msb0 [a4, a5, a6, a7, a0, a1, a2, a3]"]
    MSB1 --> Attach1["attach variables rt4_msb1 [s0, s1, s2, s3, s4, s5, s6, s7]"]

    Attach0 --> SleighOperand["Decoded GPR Operand"]
    Attach1 --> SleighOperand
```
*Diagram 2: Disjoint register decoding flow mapping split MSB configurations to architectural GPR arrays.*

Examples of special zero-register variants include `rtz4_msb0` and `rtz4_msb1`, where specific bit combinations map to the hardwired `$zero` register instead of a general-purpose register (e.g., used by store and movep instructions) [data/languages/nanomips.sinc:286-296]().

Sources: [data/languages/nanomips.sinc:50-89](), [data/languages/nanomips.sinc:237-296]()

---

# Page: Core Instruction Semantics

# Core Instruction Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/languages/nanomips.sinc](data/languages/nanomips.sinc)

</details>



The purpose of this page is to detail the arithmetic, logic, branch, load/store, CP0 access, bit manipulation, and intrinsic p-code operations implemented in the nanoMIPS SLEIGH specification. The core instruction semantics translate the nanoMIPS instruction set architecture (ISA) bit patterns into Ghidra intermediate representation (p-code) via the main inclusion file `data/languages/nanomips.sinc`.

Sources: [data/languages/nanomips.sinc:1-3945]()

---

## Token Definition and Field Decoding

The instruction stream is parsed using three core 16-bit token definitions: `instrhi`, `instrlo`, and `data16` [data/languages/nanomips.sinc:3-216](). These tokens divide the instruction bits into major/minor opcode pools, immediate offsets, and register specifiers. 

Because nanoMIPS utilizes dense encoding with varying register index bit positions, `nanomips.sinc` defines numerous raw and attributed register fields (e.g., `rt_att`, `rt_raw`, `rd2_msb0`, `rt3`, `rt4_msb0`) [data/languages/nanomips.sinc:35-89] and attaches them to standard General Purpose Registers (GPRs) such as `zero`, `at`, `gp`, `sp`, `fp`, `ra`, and the argument/temporary/saved registers (`a0`-`a7`, `t0`-`t9`, `s0`-`s7`) [data/languages/nanomips.sinc:218-230].

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Major Opcode Pools"]
      B["General Purpose Registers"]
      C["Immediate Values"]
    end
    subgraph "Code Entity Space"
      D["instrhi(16) / instrlo(16)"/.data/languages/nanomips.sinc:3-121.]
      E["attach variables [ rt_att rs_att ... ]"/data/languages/nanomips.sinc:218-230.]
      F["eu_imm7 / lo_simm12_4"/data/languages/nanomips.sinc:91-194.]
    end
    A --> D
    B --> E
    C --> F
```
*Figure 3.2.1: Mapping from ISA concepts to token and variable definitions in `nanomips.sinc`.*

Sources: [data/languages/nanomips.sinc:3-298]()

---

## Arithmetic and Logical Instructions

Arithmetic and logical operations cover add, subtract, bitwise AND/OR/XOR, shifts, and immediate variants across 16-bit, 32-bit, and 48-bit instruction formats. 

- **Add/Subtract Operations**: Implemented using standard binary p-code operators (`+`, `-`) with proper extension semantics for immediate operands (e.g., `lo_simm12_4`, `hi_simm1_9`).
- **Logical Operations**: Bitwise `and`, `or`, `xor`, and `not` operations manipulate 32-bit or 64-bit GPR values depending on the active register width mode (`REGSIZE`).
- **Shift Operations**: Uses fields like `shift` [data/languages/nanomips.sinc:169] and `shift3` [data/languages/nanomips.sinc:29] to construct left/right logical and arithmetic shifts (`sll`, `srl`, `sra`).

Sources: [data/languages/nanomips.sinc:1-3945]()

---

## Load, Store, and Addressing Modes

nanoMIPS supports a variety of offset-based, indexed, and scaled addressing modes for memory access. The SLEIGH constructors bind base registers, index registers, and immediate pools into effective address calculations.

```mermaid
graph TD
    subgraph "Execution Flow"
        ID["Instruction Decode"/.data/languages/nanomips.sinc.] --> EA["Calculate Effective Address"]
        EA --> MemOp["Memory Access P-code"/.load/.store.]
        MemOp --> RegUpdate["Register Writeback"]
    end
    subgraph "Code Entities"
        ID --> TokenFields["instrhi / instrlo fields"/data/languages/nanomips.sinc:3-216.]
        EA --> ImmReg["Immediates & GPRs"/data/languages/nanomips.sinc:91-230.]
    end
```
*Figure 3.2.2: Load/Store p-code generation pipeline.*

- **Load/Store Immediates**: Signed and unsigned immediates from `data16` [data/languages/nanomips.sinc:208-216] or bitfields within `instrhi`/`instrlo` are added to base GPRs to form memory addresses.
- **Load Multiple / Save**: Complex multi-register save and restore semantics are supported via dedicated register list constructors (detailed further in section 3.3).

Sources: [data/languages/nanomips.sinc:3-216]()

---

## Branches and Control Flow

Control flow instructions modify the Program Counter (PC) conditionally or unconditionally. nanoMIPS introduces compact branches (`P16.BR`, `P.BR3A`) and standard conditional branches.

- **Unconditional Jumps**: Assign target addresses directly to the PC or register-indirect targets (e.g., `jrc`, `jalr`).
- **Conditional Branches**: Evaluate flag conditions or compare two GPRs (`beq`, `bne`, `blt`, `bge`), generating conditional p-code branch structures (`branch` / `cbranch`).
- **Delay Slots / Compact Branches**: nanoMIPS eliminates traditional branch delay slots for many compact instructions, modifying execution semantics to execute strictly sequentially unless taken.

Sources: [data/languages/nanomips.sinc:1-3945]()

---

## CP0 Access and System Instructions

Co-processor 0 (CP0) instructions handle system configuration, exception management, and privileged state. 

- **Register Access**: Instructions like `MFC0` (Move From Coprocessor 0) and `MTC0` (Move To Coprocessor 0) utilize fields such as `c0s` [data/languages/nanomips.sinc:43] and `sel` [data/languages/nanomips.sinc:177] alongside `c0_reg_id` [data/languages/nanomips.sinc:298] to map coprocessor registers.
- **Intrinsic Operations**: System calls, breakpoints, and synchronization barriers (`sync`, `eret`) emit intrinsic p-code operations to inform Ghidra's analysis engine of control flow boundaries or privilege level changes.

Sources: [data/languages/nanomips.sinc:43-298]()

---

## Bit Manipulation and Intrinsic P-Code Ops

nanoMIPS includes specialized bit-manipulation instructions such as bit-reversal, byte-swap, count leading zeros/ones, and extract/insert bitfields.

- **Bit-Reversal / Byte-Swap**: Complex bit-reversal expressions (generated via helper scripts, see Section 4.2) translate directly into bitwise permutation p-code.
- **Intrinsic Ops**: Operations that cannot be expressed purely with standard arithmetic/logic operators leverage SLEIGH user-defined p-code ops or built-in intrinsics for advanced analysis support.

Sources: [data/languages/nanomips.sinc:1-3945]()

---

# Page: SAVE/RESTORE and Load/Store Multiple

# SAVE/RESTORE and Load/Store Multiple

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/languages/nanomips.sinc](data/languages/nanomips.sinc)
- [data/sleigh_scripts/reglist_lwm.py](data/sleigh_scripts/reglist_lwm.py)
- [data/sleigh_scripts/reglist_save16.py](data/sleigh_scripts/reglist_save16.py)
- [data/sleigh_scripts/reglist_save32.py](data/sleigh_scripts/reglist_save32.py)

</details>



This page details the SLEIGH constructors and semantics for nanoMIPS instructions that operate on lists of registers, specifically `LWM`/`SWM` (Load/Store Multiple) and `SAVE`/`RESTORE` variants (`SV16`/`RS16`, `SV32`/`RS32`). It covers the implementation of these instructions, their data flow, and the key SLEIGH constructs and Python scripts used to generate their semantics.

## Register List Constructors

The nanoMIPS ISA includes instructions that save or restore multiple registers to/from memory. These instructions are handled in SLEIGH using a recursive pattern of constructors, where each constructor processes one register in the list and then calls the next constructor to process the remaining registers. This pattern is generated by Python scripts to handle the repetitive nature of defining these register lists.

### `reglist_lwm` and `reglist_swm`

The `LWM` (Load Word Multiple) and `SWM` (Store Word Multiple) instructions operate on a list of general-purpose registers (GPRs). The specific registers involved and the order of operations are determined by the instruction's operands. The SLEIGH constructors `reglist_lwm` and `reglist_swm` are responsible for decoding and applying the p-code semantics for these instructions.

The `reglist_lwm` and `reglist_swm` constructors are generated by the `reglist_lwm.py` script [data/sleigh_scripts/reglist_lwm.py](). This script iterates through a predefined list of registers (`REGS` [data/sleigh_scripts/reglist_lwm.py:4-14]()) and generates SLEIGH rules for each register in the list.

#### `reglist_lwm` (Load Word Multiple) Semantics

For `LWM`, the `reglist_lwm.py` script generates rules that load values from memory into registers. The base address for the load operation is determined by `load_multiple_base`, and the offset is calculated based on the register's position in the list and the `REGSIZE` (register size).

- **Zero Register Handling**: If the target register is `zero`, no p-code is generated, as writes to the zero register are NOPs [data/sleigh_scripts/reglist_lwm.py:46-47]().
- **P-code Generation**: For other registers, the p-code `reg = sext(*:4 (load_multiple_base + $(REGSIZE)*({i}-rt_raw)));` is generated [data/sleigh_scripts/reglist_lwm.py:49](). This loads a 4-byte value from the calculated memory address and sign-extends it into the target register.

#### `reglist_swm` (Store Word Multiple) Semantics

For `SWM`, the `reglist_lwm.py` script generates rules that store register values to memory.

- **Zero Register Handling**: If the source register is `zero`, the value `0` is stored to memory [data/sleigh_scripts/reglist_lwm.py:41-43]().
- **P-code Generation**: For other registers, the p-code `*:4 (lo_rs_soffset9 + $(REGSIZE)*({i}-rt_raw)) = {reg}:4;` is generated [data/sleigh_scripts/reglist_lwm.py:37](). This stores the 4-byte value of the source register to the calculated memory address.
- **Special Case for `rt_raw = 0`**: If `rt_raw` is 0, all writes are forced to 0, regardless of the actual register value [data/sleigh_scripts/reglist_lwm.py:52-54]().

#### Recursive Structure

Both `reglist_lwm` and `reglist_swm` use a recursive structure. A constructor for a given register `i` will either be the last register in the list (base case) or will call the constructor for the next register `i+1` [data/sleigh_scripts/reglist_lwm.py:64-75](). The entry point `base_name` (e.g., `reglist_lwm`) then calls the constructor for the first register in the list based on the `rt_raw` operand [data/sleigh_scripts/reglist_lwm.py:78-81]().

#### `load_multiple_base` Semantics

The `load_multiple_base` semantic is a placeholder that represents the base address for load/store multiple operations. Its actual value is determined by other parts of the instruction decoding, typically involving the stack pointer (`sp`) or another base register and an offset.

```mermaid
graph TD
    A[Instruction: LWM/SWM] --> B{Determine Base Address};
    B --> C[Calculate Memory Address: load_multiple_base + offset];
    C --> D{Iterate through Register List};
    D -- For each register `reg` --> E{Generate P-code};
    E -- LWM --> F[Load from Memory: `reg = sext(*:4 (address))`;];
    E -- SWM --> G[Store to Memory: `*:4 (address) = reg:4`;];
    G -- If `reg` is `zero` --> H[Store 0: `*:4 (address) = 0:4`;];
    F -- If `reg` is `zero` --> I[NOP];
    D -- Recursive Call --> D;
    B -- For SWM, if rt_raw = 0 --> H;

    subgraph Python Script Generation (data/sleigh_scripts/reglist_lwm.py)
        J[REGS List] --> K{Loop i from len(REGS)-1 down to 0};
        K -- For each i --> L[Generate `reglist_lwm_i` or `reglist_swm_i` SLEIGH rule];
        L -- P-code for LWM --> F;
        L -- P-code for SWM --> G;
        L -- Recursive call to `reglist_lwm_i+1` or `reglist_swm_i+1` --> K;
        K --> M[Generate `reglist_lwm` or `reglist_swm` entry point rules];
    end
```
Diagram: `reglist_lwm`/`reglist_swm` Data Flow
Sources: [data/sleigh_scripts/reglist_lwm.py:4-14](), [data/sleigh_scripts/reglist_lwm.py:37](), [data/sleigh_scripts/reglist_lwm.py:41-43](), [data/sleigh_scripts/reglist_lwm.py:46-47](), [data/sleigh_scripts/reglist_lwm.py:49](), [data/sleigh_scripts/reglist_lwm.py:52-54](), [data/sleigh_scripts/reglist_lwm.py:64-75](), [data/sleigh_scripts/reglist_lwm.py:78-81]()

### `reglist_sv16`/`reglist_rs16` and `reglist_sv32`/`reglist_rs32`

The `SAVE` and `RESTORE` instructions come in 16-bit (`SV16`/`RS16`) and 32-bit (`SV32`/`RS32`) variants, indicating the instruction size and potentially the set of registers involved. These instructions are typically used for saving and restoring function call context on the stack.

#### `reglist_sv16`/`reglist_rs16`

These constructors are generated by the `reglist_save16.py` script [data/sleigh_scripts/reglist_save16.py](). They operate on a smaller, specific set of registers, typically `fp`, `ra`, and a subset of `s` and `a` registers [data/sleigh_scripts/reglist_save16.py:28]().

- **`reglist_sv16` (SAVE 16-bit)**: Stores registers to the stack. The p-code `*:$(REGSIZE) (sp - $(REGSIZE)*({i+1}-rt1_raw)) = {reg};` is generated [data/sleigh_scripts/reglist_save16.py:36](). The address is calculated relative to the stack pointer (`sp`).
- **`reglist_rs16` (RESTORE 16-bit)**: Loads registers from the stack. The p-code `reg = *:$(REGSIZE) (load_multiple_base + hi_uoffset8_sl4 - $(REGSIZE)*({i+1}-rt1_raw));` is generated [data/sleigh_scripts/reglist_save16.py:39](). The base address for loading is `load_multiple_base` with an additional offset `hi_uoffset8_sl4`.

#### `reglist_sv32`/`reglist_rs32`

These constructors are generated by the `reglist_save32.py` script [data/sleigh_scripts/reglist_save32.py](). They operate on a larger set of registers, including all general-purpose registers [data/sleigh_scripts/reglist_save32.py:27]().

- **`reglist_sv32` (SAVE 32-bit)**: Stores registers to the stack. The p-code `*:$(REGSIZE) (sp - $(REGSIZE)*({i+1}-rt_raw)) = {reg};` is generated [data/sleigh_scripts/reglist_save32.py:38](). A special case exists for storing the `gp` register [data/sleigh_scripts/reglist_save32.py:39](), which is always the last register saved.
- **`reglist_rs32` (RESTORE 32-bit)**: Loads registers from the stack. The p-code `reg = *:$(REGSIZE) (load_multiple_base + lo_uimm12_sl3 - $(REGSIZE)*({i+1}-rt_raw));` is generated [data/sleigh_scripts/reglist_save32.py:42](). Similar to `SV32`, there's a special case for restoring `gp` [data/sleigh_scripts/reglist_save32.py:43]().

#### Commonalities and Differences

- **Recursive Generation**: All `SAVE`/`RESTORE` constructors use the same recursive pattern as `LWM`/`SWM`, where each constructor handles one register and then calls the next [data/sleigh_scripts/reglist_save16.py:44-46](), [data/sleigh_scripts/reglist_save32.py:53-59]().
- **Base Address**: For `SAVE` operations, the base address is typically `sp`. For `RESTORE` operations, `load_multiple_base` is used, often combined with an immediate offset (`hi_uoffset8_sl4` or `lo_uimm12_sl3`) to account for the stack frame layout.
- **Register Lists**: The `sv16_regs` list [data/sleigh_scripts/reglist_save16.py:28]() is a subset of the `sv32_regs` list [data/sleigh_scripts/reglist_save32.py:27]().
- **`gp_end`**: The `SV32`/`RS32` instructions include a `gp_end` flag to indicate if the `gp` register is the last one in the list [data/sleigh_scripts/reglist_save32.py:48]().

```mermaid
graph TD
    A[Instruction: SAVE/RESTORE] --> B{Determine Instruction Type};

    B -- SV16/RS16 --> C[Call reglist_save16.py];
    C --> D{Generate reglist_sv16/rs16 SLEIGH rules};
    D -- reglist_sv16 --> E[Store to Stack: `*:$(REGSIZE) (sp - offset) = reg;`];
    D -- reglist_rs16 --> F[Load from Stack: `reg = *:$(REGSIZE) (load_multiple_base + offset);`];

    B -- SV32/RS32 --> G[Call reglist_save32.py];
    G --> H{Generate reglist_sv32/rs32 SLEIGH rules};
    H -- reglist_sv32 --> I[Store to Stack: `*:$(REGSIZE) (sp - offset) = reg;`];
    H -- reglist_rs32 --> J[Load from Stack: `reg = *:$(REGSIZE) (load_multiple_base + offset);`];
    I -- Special case for GP --> K[Store GP: `*:$(REGSIZE) (sp - offset) = gp;`];
    J -- Special case for GP --> L[Load GP: `gp = *:$(REGSIZE) (load_multiple_base + offset);`];

    subgraph Python Script Generation (data/sleigh_scripts/reglist_save16.py, data/sleigh_scripts/reglist_save32.py)
        M[REGS List (sv16_regs/sv32_regs)] --> N{Loop i from len(REGS)-1 down to 0};
        N -- For each i --> O[Generate `reglist_svXX_i` or `reglist_rsXX_i` SLEIGH rule];
        O -- P-code for SAVE --> E, I, K;
        O -- P-code for RESTORE --> F, J, L;
        O -- Recursive call to `reglist_svXX_i+1` or `reglist_rsXX_i+1` --> N;
        N --> P[Generate `reglist_svXX` or `reglist_rsXX` entry point rules];
    end
```
Diagram: `SAVE`/`RESTORE` Data Flow
Sources: [data/sleigh_scripts/reglist_save16.py:28](), [data/sleigh_scripts/reglist_save16.py:36](), [data/sleigh_scripts/reglist_save16.py:39](), [data/sleigh_scripts/reglist_save16.py:44-46](), [data/sleigh_scripts/reglist_save32.py:27](), [data/sleigh_scripts/reglist_save32.py:38](), [data/sleigh_scripts/reglist_save32.py:39](), [data/sleigh_scripts/reglist_save32.py:42](), [data/sleigh_scripts/reglist_save32.py:43](), [data/sleigh_scripts/reglist_save32.py:48](), [data/sleigh_scripts/reglist_save32.py:53-59]()

## SLEIGH Token and Register Attachments

The `nanomips.sinc` file defines the tokens and register attachments used by these instructions.

- **`instrhi` and `instrlo` tokens**: These tokens define the bitfields for the high and low 16 bits of an instruction, respectively [data/languages/nanomips.sinc:3-119](), [data/languages/nanomips.sinc:121-206](). They contain fields like `rt_raw`, `rt1_raw`, `count3`, `lo_rs_soffset9`, `hi_uoffset8_sl4`, and `lo_uimm12_sl3` which are crucial for decoding the register list and memory offsets.
- **Register Attachments**: The `attach variables` statements map numerical register encodings to symbolic register names. For example, `rt_att`, `rs_att`, `rd_att`, `ru_att` are attached to the full set of GPRs [data/languages/nanomips.sinc:218-230](). Specific attachments like `rd1`, `rd2_msb0`, `rd2_msb1`, `rt3`, `rs3`, `rd3`, `rtz3_att`, `rt4_msb0`, `rs4_msb0`, `rtz4_msb0` are used for instructions that operate on subsets of registers or have specific encoding schemes [data/languages/nanomips.sinc:238-296](). These attachments ensure that the correct register is identified and used in the generated p-code.

Sources: [data/languages/nanomips.sinc:3-119](), [data/languages/nanomips.sinc:121-206](), [data/languages/nanomips.sinc:218-230](), [data/languages/nanomips.sinc:238-296]()

---

# Page: Multithreading Extension (nanomips_mt.sinc)

# Multithreading Extension (nanomips_mt.sinc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/languages/nanomips.slaspec](data/languages/nanomips.slaspec)
- [data/languages/nanomips_mt.sinc](data/languages/nanomips_mt.sinc)

</details>



## Purpose and Scope

The `nanomips_mt.sinc` file defines the SLEIGH instruction semantics for the nanoMIPS Multithreading Application-Specific Extension (MT ASE), referenced from the "MIPS Architecture Extension: nanoMIPS32 Multithreading Technical Reference Manual" [data/languages/nanomips_mt.sinc:1-1](). This module is included by the main specification file and handles instructions related to Virtual Processing Elements (VPEs), Thread Contexts (TCs), and thread scheduling/control operations like `DMT`, `DVPE`, `EMT`, `EVPE`, `FORK`, `MFTR`, `MTTR`, and `YIELD` [data/languages/nanomips_mt.sinc:3-71]().

Sources: [data/languages/nanomips_mt.sinc:1-71]()

## MT ASE Instruction Semantics

The MT extension introduces control instructions that manipulate Coprocessor 0 (`CP0`) configuration flags governing multi-threading behavior, alongside complex thread creation and management instructions that currently serve as placeholders (`unimpl`) pending complete Thread Context (TC) register space implementation [data/languages/nanomips_mt.sinc:1-71]().

### VPE and MVP Control Instructions

Four instructions modify global or VPE-specific execution states by reading previous states into general-purpose registers and updating bitfields within `C0.VPEControl` or `C0.MVPControl`:

- **`DMT` (Disable Multithreading)**: Saves `C0.VPEControl` into register `rt` and clears the `TE` (Thread Enable) bit [data/languages/nanomips_mt.sinc:3-10]().
- **`DVPE` (Disable Virtual Processing Elements)**: Saves `C0.MVPControl` into register `rt` and clears the `EVP` (Enable Virtual Processing) bit [data/languages/nanomips_mt.sinc:13-20]().
- **`EMT` (Enable Multithreading)**: Saves `C0.VPEControl` into register `rt` and sets the `TE` bit to `1` [data/languages/nanomips_mt.sinc:23-30]().
- **`EVPE` (Enable Virtual Processing Elements)**: Saves `C0.MVPControl` into register `rt` and sets the `EVP` bit to `1` [data/languages/nanomips_mt.sinc:33-40]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["MT Control Operations"]
        DMTOp["Disable Multithreading (DMT)"]
        DVPEOp["Disable Virtual Processing Elements (DVPE")
        EMTOp["Enable Multithreading (EMT)"]
        EVPEOp["Enable Virtual Processing Elements (EVPE)"]
    end

    subgraph CodeEntitySpace["nanomips_mt.sinc Constructors"]
        DMTFunc["DMT rt_implicit_zones [data/languages/nanomips_mt.sinc:4-10]()"]
        DVPEFunc["DVPE rt_implicit_zero [data/languages/nanomips_mt.sinc:14-20]()"]
        EMTFunc["EMT rt_implicit_zero [data/languages/nanomips_mt.sinc:24-30]()"]
        EVPEFunc["EVPE rt_implicit_zero [data/languages/nanomips_mt.sinc:34-40]()"]
    end

    DMTOp --> DMTFunc
    DVPEOp --> DVPEFunc
    EMTOp --> EMTFunc
    EVPEOp --> EVPEFunc
```
Sources: [data/languages/nanomips_mt.sinc:3-40]()

### Complex Thread Instructions and Placeholders

Instructions dealing with thread creation (`FORK`), cross-register transfers (`MFTR`, `MTTR`), and thread suspension (`YIELD`) are defined with bitfield patterns matching the nanoMIPS encoding standard, but generate unimplemented p-code (`unimpl`) due to the absence of a fully mapped Thread Context (TC) register space [data/languages/nanomips_mt.sinc:43-71]().

- **`FORK`**: Decodes `rd`, `rs`, and `rt` operands within `hi_pool10_6` and `lo_pool3_7` patterns [data/languages/nanomips_mt.sinc:43-47]().
- **`MFTR` & `MTTR`**: Move From/To Thread Register instructions parsing `rt`, `rs`, `u`, `sel`, and `h` bit selectors [data/languages/nanomips_mt.sinc:50-61]().
- **`YIELD`**: Uses helper non-terminals `yieldregs` to handle cases where `rt_raw = 0` versus explicit `rt, rs` operands [data/languages/nanomips_mt.sinc:64-71]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Unimplemented Thread Extensions"]
        ForkOp["Thread Creation (FORK)"]
        TransferOp["Thread Register Transfer (MFTR/MTTR)"]
        YieldOp["Thread Yield (YIELD)"]
    end

    subgraph CodeEntitySpace["nanomips_mt.sinc Unimpl Rules"]
        ForkRule["FORK rd, rs, rt [data/languages/nanomips_mt.sinc:44-47]()"]
        TransRule["MFTR/MTTR rt, rs, u, sel, h [data/languages/nanomips_mt.sinc:50-61]()"]
        YieldRule["YIELD yieldregs [data/languages/nanomips_mt.sinc:68-71]()"]
    end

    ForkOp --> ForkRule
    TransferOp --> TransRule
    YieldOp --> YieldRule
```
Sources: [data/languages/nanomips_mt.sinc:43-71]()

## Coprocessor Register Integration

The semantics in `nanomips_mt.sinc` interact directly with CP0 registers defined in the core slaspec module `nanomips.slaspec`, specifically utilizing register definitions scaled by `$(REGSIZE)` [data/languages/nanomips.slaspec:3-28]() and `C0REGSIZE` [data/languages/nanomips.slaspec:4-28]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Coprocessor 0 State Mapping"]
        VPECtrl["VPEControl Register"]
        MVPCtrl["MVPControl Register"]
    end

    subgraph CodeEntitySpace["Register Space Definitions"]
        RegSizeDef["REGSIZE 4 [data/languages/nanomips.slaspec:3-3]()"]
        C0RegSizeDef["C0REGSIZE 8 [data/languages/nanomips.slaspec:4-4]()"]
        VPEControlReg["C0.VPEControl [data/languages/nanomips.slaspec:28-28]()"]
        MVPControlReg["C0.MVPControl [data/languages/nanomips.slaspec:28-28]()"]
    end

    VPECtrl --> VPEControlReg
    MVPCtrl --> MVPControlReg
    RegSizeDef --> VPEControlReg
    C0RegSizeDef --> VPEControlReg
```
Sources: [data/languages/nanomips.slaspec:3-28](), [data/languages/nanomips_mt.sinc:8-39]()

---

# Page: SLEIGH Code Generation Scripts

# SLEIGH Code Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/sleigh_scripts/bitrevb.py](data/sleigh_scripts/bitrevb.py)
- [data/sleigh_scripts/bitrevh.py](data/sleigh_scripts/bitrevh.py)
- [data/sleigh_scripts/bitrevw.py](data/sleigh_scripts/bitrevw.py)
- [data/sleigh_scripts/reglist_lwm.py](data/sleigh_scripts/reglist_lwm.py)

</details>



## Purpose and Scope

The `ghidra-nanomips` repository uses automated Python script generators located in `data/sleigh_scripts/` to emit repetitive SLEIGH rules and p-code expressions. Writing complex instruction sequences or large register-saving lists (such as those required for nanoMIPS `LWM`, `SWM`, or bit-reversal instructions) by hand is error-prone and verbose. These generators output the exact slaspec/sinc syntax needed by the SLEIGH compiler during language construction.

For details on register list generation, see [Register List Generators](#4.1).
For details on bit-reversal expression generation, see [Bit-Reversal Expression Generators](#4.2).

Sources: `data/sleigh_scripts/reglist_lwm.py:1-90`, `data/sleigh_scripts/bitrevw.py:1-18`

```mermaid
graph TD
    subgraph Natural_Language_Space
    NL1["Register List Rules LWM SWM"]
    NL2["Bit-Reversal P-code Generation"]
    end

    subgraph Code_Entity_Space
    CE1["data/sleigh_scripts/reglist_lwm.py"]
    CE2["data/sleigh_scripts/bitrevw.py"]
    CE3["data/sleigh_scripts/bitrevh.py"]
    CE4["data/sleigh_scripts/bitrevb.py"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE3
    NL2 --> CE4
```
Sources: `data/sleigh_scripts/reglist_lwm.py:1-90`, `data/sleigh_scripts/bitrevw.py:1-18`, `data/sleigh_scripts/bitrevh.py:1-20`, `data/sleigh_scripts/bitrevb.py:1-20`

## 4.1 Register List Generators

The script `data/sleigh_scripts/reglist_lwm.py` handles the generation of load/store multiple instructions (`LWM` and `SWM`) which can save or restore an arbitrary contiguous block of general-purpose registers based on a register list and offset parameters. 

Key aspects covered in the child page include:
- Command-line flags such as `--load` to toggle between load (`LWM`) and store (`SWM`) rule generation.
- Generated rule naming conventions (`reglist_lwm_XX`, `reglist_swm_XX`, and pre-constructor rules).
- Zero-register handling where writing to `$zero` acts as a `NOP` and reading from `$zero` yields a constant zero value.

For full technical details, see [Register List Generators](#4.1).

Sources: `data/sleigh_scripts/reglist_lwm.py:1-90`

```mermaid
graph TD
    subgraph Natural_Language_Space
    LWM_DESC["Load Multiple Register Generation"]
    SWM_DESC["Store Multiple Register Generation"]
    end

    subgraph Code_Entity_Space
    PY_SCRIPT["data/sleigh_scripts/reglist_lwm.py"]
    MAIN_FUNC["main()"]
    REGS_CONST["REGS"]
    end

    LWM_DESC --> PY_SCRIPT
    SWM_DESC --> PY_SCRIPT
    PY_SCRIPT --> MAIN_FUNC
    PY_SCRIPT --> REGS_CONST
```
Sources: `data/sleigh_scripts/reglist_lwm.py:1-90`

## 4.2 Bit-Reversal Expression Generators

Bit-reversal instructions (`bitrevb`, `bitrevh`, `bitrevw`) require shifting and masking operations across 8-bit, 16-bit, and 32-bit widths respectively. Rather than manually expanding all bit permutations, Python scripts (`bitrevb.py`, `bitrevh.py`, and `bitrevw.py`) programmatically unroll the bit-swapping logic into direct bitwise OR and shift expressions.

Key aspects covered in the child page include:
- Loop unrolling algorithms across widths of 8, 16, and 32 bits.
- Output formatting for target registers (`rt` or `replaceme`).
- Integration into the main instruction semantic definitions (`nanomips.sinc`).

For full technical details, see [Bit-Reversal Expression Generators](#4.2).

Sources: `data/sleigh_scripts/bitrevw.py:1-18`, `data/sleigh_scripts/bitrevh.py:1-20`, `data/sleigh_scripts/bitrevb.py:1-20`

```mermaid
graph TD
    subgraph Natural_Language_Space
    BIT32["32-bit Word Bit-Reversal"]
    BIT16["16-bit Halfword Bit-Reversal"]
    BIT8["8-bit Byte Bit-Reversal"]
    end

    subgraph Code_Entity_Space
    W_SCRIPT["data/sleigh_scripts/bitrevw.py"]
    H_SCRIPT["data/sleigh_scripts/bitrevh.py"]
    B_SCRIPT["data/sleigh_scripts/bitrevb.py"]
    end

    BIT32 --> W_SCRIPT
    BIT16 --> H_SCRIPT
    BIT8 --> B_SCRIPT
```
Sources: `data/sleigh_scripts/bitrevw.py:1-18`, `data/sleigh_scripts/bitrevh.py:1-20`, `data/sleigh_scripts/bitrevb.py:1-20`

---

# Page: Register List Generators

# Register List Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/sleigh_scripts/reglist_lwm.py](data/sleigh_scripts/reglist_lwm.py)
- [data/sleigh_scripts/reglist_save16.py](data/sleigh_scripts/reglist_save16.py)
- [data/sleigh_scripts/reglist_save32.py](data/sleigh_scripts/reglist_save32.py)

</details>



The `data/sleigh_scripts/` directory contains Python utility scripts that automate the generation of repetitive SLEIGH sub-constructor rules for multi-register instructions in nanoMIPS [data/sleigh_scripts/reglist_lwm.py:1-89](), [data/sleigh_scripts/reglist_save16.py:1-58](), [data/sleigh_scripts/reglist_save32.py:1-71](). These scripts produce syntax for register list parsing, memory offsets, stack adjustments, and zero-register handling required by instructions like Load/Store Multiple and 16/32-bit SAVE/RESTORE operations.

---

## 1. Overview and Common Architecture

The nanoMIPS architecture includes instructions that operate on sequential groups of general-purpose registers (GPRs). Manually writing SLEIGH specifications for every possible register combination and length is error-prone. The generator scripts share a common master register array (`REGS`) defining the canonical register ordering and mapping used across the ISA [data/sleigh_scripts/reglist_lwm.py:4-14](), [data/sleigh_scripts/reglist_save16.py:4-14](), [data/sleigh_scripts/reglist_save32.py:4-14]().

```mermaid
graph TD
    CLI["CommandLineFlags"] --> ScriptSelector{ScriptSelection}
    ScriptSelector -->|"reglist_lwm.py --load"| LWM["Load/Store Multiple Rules"]
    ScriptSelector -->|"reglist_save16.py --restore"| SV16["16-bit Save/Restore Rules"]
    ScriptSelector -->|"reglist_save32.py"| SV32["32-bit Save/Restore Rules"]
    LWM --> SleighOutput["SLEIGH Sub-Constructor Output"]
    SV16 --> SleighOutput
    SV32 --> SleighOutput

    subgraph CodeSpace
        LWM_Py["data/sleigh_scripts/reglist_lwm.py"]
        SV16_Py["data/sleigh_scripts/reglist_save16.py"]
        SV32_Py["data/sleigh_scripts/reglist_save32.py"]
    end
```
*Sources: [data/sleigh_scripts/reglist_lwm.py:1-89](), [data/sleigh_scripts/reglist_save16.py:1-58](), [data/sleigh_scripts/reglist_save32.py:1-71]()*

---

## 2. Load/Store Multiple Generator (`reglist_lwm.py`)

The `reglist_lwm.py` script generates rules for load multiple (`lwm`) and store multiple (`swm`) instruction variants [data/sleigh_scripts/reglist_lwm.py:18-25]().

### CLI Flags and Base Naming
The script accepts a single boolean flag `--load` [data/sleigh_scripts/reglist_lwm.py:18-20]():
- When `--load` is enabled, `base_name` is set to `reglist_lwm` [data/sleigh_scripts/reglist_lwm.py:22-23]().
- When `--load` is absent, `base_name` defaults to `reglist_swm` [data/sleigh_scripts/reglist_swm.py:24-25]().

### Zero-Register Handling
nanoMIPS treats the zero register specially during memory operations:
- For **Load Multiple (LWM)**, writing to `$zero` is a NOP (`pcode = ''`) [data/sleigh_scripts/reglist_lwm.py:46-47](). Otherwise, it executes a sign-extended memory read [data/sleigh_scripts/reglist_lwm.py:49]().
- For **Store Multiple (SWM)**, reading from `$zero` forces a value of `0:4` into memory regardless of base offset calculations (`pcode = pcode_zero`) [data/sleigh_scripts/reglist_lwm.py:41-43]().

```mermaid
graph TD
    Start["main()"] --> ParseArgs["parse_args() --load flag"]
    ParseArgs --> SetBase["Set base_name = reglist_lwm or reglist_swm"]
    SetBase --> Loop["Iterate over flat_reglist indices i"]
    Loop --> CheckZero{"Is reg == zero?"}
    CheckZero -->|Load| LoadZero["pcode = empty NOP"]
    CheckZero -->|Store| StoreZero["pcode = pcode_zero 0:4"]
    LoadZero --> PrintRules["Print indexed rules reglist_XX"]
    StoreZero --> PrintRules
    PrintRules --> PreRules["Print base_pre constructors"]
```
*Sources: [data/sleigh_scripts/reglist_lwm.py:17-85]()*

### Generated Rule Structure
The script outputs indexed rules from index `len(flat_reglist) - 1` down to `0` [data/sleigh_scripts/reglist_lwm.py:31-76](), followed by entry-point constructors and `_pre` mapping adjustments [data/sleigh_scripts/reglist_lwm.py:78-85]().

*Sources: [data/sleigh_scripts/reglist_lwm.py:1-89]()*

---

## 3. Save/Restore 16-bit Generator (`reglist_save16.py`)

The `reglist_save16.py` script generates rules for the 16-bit `SAVE` and `RESTORE` instruction block formats [data/sleigh_scripts/reglist_save16.py:1-58]().

### CLI Flags and Register Slicing
- The `--restore` flag determines whether rules emit stack store operations (`reglist_sv16`) or memory restore operations (`reglist_rs16`) [data/sleigh_scripts/reglist_save16.py:18-26]().
- The working register list `sv16_regs` is restricted to `['fp', 'ra'] + REGS[16:30]` [data/sleigh_scripts/reglist_save16.py:27]().

### Offset Patterns and P-code Generation
For 16-bit restore operations, the generated p-code references `hi_uoffset8_sl4` to calculate the correct base displacement relative to the stack pointer or load base [data/sleigh_scripts/reglist_save16.py:39-41]():

```python
# Example generated pattern structure in reglist_save16.py
sp_write = f'{reg} = *:$(REGSIZE) (load_multiple_base + hi_uoffset8_sl4 - $(REGSIZE)*({i+1}-rt1_raw));'
```

*Sources: [data/sleigh_scripts/reglist_save16.py:1-58]()*

---

## 4. Save/Restore 32-bit Generator (`reglist_save32.py`)

The `reglist_save32.py` script handles the extended 32-bit variants of the `SAVE` and `RESTORE` instruction sequences [data/sleigh_scripts/reglist_save32.py:1-71]().

### CLI Flags and `gp` Handling
- Controlled via the `--restore` flag (`reglist_rs32` vs `reglist_sv32`) [data/sleigh_scripts/reglist_save32.py:18-26]().
- Includes the full register suite (`sv32_regs = REGS + REGS[16:30]`) [data/sleigh_scripts/reglist_save32.py:27]().
- A dedicated `gp_end` constraint checks whether the global pointer `gp` is included in the saved/restored register set, emitting specialized p-code (`sp_write_gp`) for it [data/sleigh_scripts/reglist_save32.py:39-48]().
- Uses `lo_uimm12_sl3` offset scaling during restore sequences [data/sleigh_scripts/reglist_save32.py:42-45]().

*Sources: [data/sleigh_scripts/reglist_save32.py:1-71]()*

---

# Page: Bit-Reversal Expression Generators

# Bit-Reversal Expression Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/languages/nanomips.sinc](data/languages/nanomips.sinc)
- [data/sleigh_scripts/bitrevb.py](data/sleigh_scripts/bitrevb.py)
- [data/sleigh_scripts/bitrevh.py](data/sleigh_scripts/bitrevh.py)
- [data/sleigh_scripts/bitrevw.py](data/sleigh_scripts/bitrevw.py)

</details>



## Purpose and Scope

The bit-reversal expression generators are a set of Python 3 scripts located in `data/sleigh_scripts/` (`bitrevb.py`, `bitrevh.py`, and `bitrevw.py`). Their primary purpose is to programmatically generate complex, repetitive bit-manipulation SLEIGH expressions used for bit-reversal instructions (such as byte, halfword, and word bit-reversal operations) within the nanoMIPS instruction semantics defined in `data/languages/nanomips.sinc`. Rather than manually typing out 8, 16, or 32 individual bit extraction, shifting, and bitwise OR combination steps, these scripts automate the construction of the p-code expressions.

Sources: `data/sleigh_scripts/bitrevb.py:1-20`[], `data/sleigh_scripts/bitrevh.py:1-19`[], `data/sleigh_scripts/bitrevw.py:1-18`[], `data/languages/nanomips.sinc:1-3`[]

---

## Script Implementation Details

Each generator targets a specific data width: byte (`8` bits), halfword (`16` bits), or word (`32` bits). They iterate through each bit position, calculate the corresponding source bit index (`swap_i`), format a bit extraction shift expression, and insert newline/indentation breaks every four iterations for readability.

### 1. Byte Bit-Reversal Generator (`bitrevb.py`)
`bitrevb.py` defines a `width` of `8` and outputs an assignment template starting with `replaceme =` [data/sleigh_scripts/bitrevb.py:4-19]().

### 2. Halfword Bit-Reversal Generator (`bitrevh.py`)
`bitrevh.py` defines a `width` of `16` and similarly outputs an assignment template starting with `replaceme =` [data/sleigh_scripts/bitrevh.py:4-19]().

### 3. Word Bit-Reversal Generator (`bitrevw.py`)
`bitrevw.py` targets a full word (`32` bits) directly without a width variable, using `swap_i = 31 - i` and formatting the output assignment directly to `rt =` [data/sleigh_scripts/bitrevw.py:4-17]().

```
+-----------------------------------------------------------------+
|                     Natural Language Space                      |
|                 "Byte, Halfword, Word Bit-Reversal"             |
+--------------------------------|--------------------------------+
                                 | maps to
                                 v
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|   - data/sleigh_scripts/bitrevb.py                              |
|   - data/sleigh_scripts/bitrevh.py                              |
|   - data/sleigh_scripts/bitrevw.py                              |
+-----------------------------------------------------------------+
```
*Diagram 1: Bridging Natural Language Space to Code Entity Space for Bit-Reversal Generators*

Sources: `data/sleigh_scripts/bitrevb.py:1-20`[], `data/sleigh_scripts/bitrevh.py:1-19`[], `data/sleigh_scripts/bitrevw.py:1-18`[]

---

## Data Flow and Expression Generation Mechanics

The generators follow an identical algorithmic pattern:
1. Initialize an empty string accumulator (`bit_str = ''`).
2. Loop through integer indexes `i` from `0` to `width - 1`.
3. Compute the source bit swap index: `swap_i = (width - 1) - i`.
4. Append the extracted and shifted term: `((rs >> {swap_i} & 1) << {i})`.
5. Append a bitwise OR operator ` | ` if `i` has not reached the final bit.
6. Insert formatting newlines (`\n\t`) every 4 bits after the second iteration to maintain clean indentation.
7. Print the resulting expression string assigned to either `replaceme` or `rt`.

```mermaid
graph TD
    Start["Start Script Execution"] --> Init["Initialize bit_str = ''"]
    Init --> Loop{"For i in range(width)"}
    Loop -- "Yes" --> Calc["Compute swap_i = (width - 1) - i"]
    Calc --> Format["Append ((rs >> swap_i & 1) << i)"]
    Format --> CheckOR{"i < width - 1?"}
    CheckOR -- "Yes" --> AppOR["Append ' | '"]
    CheckOR -- "No" --> CheckNew{"i > 1 and i % 4 == 0?"}
    AppOR --> CheckNew
    CheckNew -- "Yes" --> AppNL["Append '\n\t'"]
    CheckNew -- "No" --> Loop
    AppNL --> Loop
    Loop -- "No" --> Print["Print formatted assignment expression"]
    Print --> End["End Script Execution"]
```
*Diagram 2: Control Flow of Bit-Reversal Expression Generation*

Sources: `data/sleigh_scripts/bitrevb.py:1-20`[], `data/sleigh_scripts/bitrevh.py:1-19`[], `data/sleigh_scripts/bitrevw.py:1-18`[]

---

## Integration into SLEIGH Semantics

The expressions generated by `bitrevb.py`, `bitrevh.py`, and `bitrevw.py` are integrated directly into instruction semantic constructors within the SLEIGH include files (`nanomips.sinc`). Because nanoMIPS bit-manipulation instructions require swapping bit orders across different operand container sizes (bytes, halfwords, and words), executing these scripts at build-time or development-time guarantees syntactically correct p-code generation without manual transcription errors.

```
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|   - data/sleigh_scripts/bitrevb.py                              |
|   - data/sleigh_scripts/bitrevh.py                              |
|   - data/sleigh_scripts/bitrevw.py                              |
+--------------------------------|--------------------------------+
                                 | generates code for
                                 v
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|   - data/languages/nanomips.sinc                                |
+-----------------------------------------------------------------+
```
*Diagram 3: Code Generation Dependency on nanomips.sinc*

Sources: `data/sleigh_scripts/bitrevb.py:1-20`[], `data/sleigh_scripts/bitrevh.py:1-19`[], `data/sleigh_scripts/bitrevw.py:1-18`[], `data/languages/nanomips.sinc:1-3`[]

---

# Page: Extension Packaging, Help and Scripts

# Extension Packaging, Help and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module.manifest](Module.manifest)
- [extension.properties](extension.properties)
- [src/main/help/help/TOC_Source.xml](src/main/help/help/TOC_Source.xml)

</details>



## Purpose and Scope

This page provides a high-level overview of the packaging configuration, help system integration, automation scripts, and test layout for the `ghidra-nanomips` extension module. Ghidra extensions bundle processor modules, data types, and auxiliary scripts into a distributable format governed by metadata properties and manifest files. 

For deep technical details on specific components, refer to the child pages:
- For help topics and XML configuration, see [Help Documentation](#5.1).
- For script directories and test layout, see [Scripts and Tests](#5.2).

Sources:
- `extension.properties` [extension.properties:1-5]()
- `Module.manifest` [Module.manifest:1-1]()
- `src/main/help/help/TOC_Source.xml` [src/main/help/help/TOC_Source.xml:1-57]()

---

## Extension Metadata and Packaging

Ghidra extensions require specific configuration properties to be recognized by the Ghidra extension loading mechanism and build system. The module metadata is defined via property key-value pairs and module manifests.

- `extension.properties`: Defines the core extension attributes including its display name (`nanoMIPS`), description, authors (`James Chambers & Robert Herrera`), creation date, and version template `[extension.properties:1-6]`.
- `Module.manifest`: Acts as an empty or declarative manifest file used by the Ghidra build system to specify extension dependencies, bundled jar files, or native libraries if required `[Module.manifest:1-1]`.

```mermaid
graph TD
    A["Extension Packaging Root"] --> B["extension.properties"]
    A --> C["Module.manifest"]
    B --> D["name=nanoMIPS"]
    B --> E["description=nanoMIPS_ISA_module"]
    B --> F["author=James_Chambers_&_Robert_Herrera"]
    C --> G["Bundled_Dependencies"]

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:#000,stroke-dasharray:5 5
```
Sources:
- `extension.properties` [extension.properties:1-5]()
- `Module.manifest` [Module.manifest:1-1]()

---

## Help System Integration

The `ghidra-nanomips` module integrates with the Ghidra help framework to supply user documentation directly inside the Ghidra GUI. The framework relies on XML table of contents mapping files (`TOC_Source.xml`) to merge module-specific HTML help files into the master Ghidra help tree.

For comprehensive details on configuring table-of-contents nodes and writing documentation topics, see [Help Documentation](#5.1).

```mermaid
graph TD
    H["Ghidra Help System"] --> I["src/main/help/help/TOC_Source.xml"]
    I --> J["tocroot"]
    J --> K["tocref / tocdef Elements"]
    K --> L["help.html Topics"]

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:#000,stroke-dasharray:5 5
```
Sources:
- `src/main/help/help/TOC_Source.xml` [src/main/help/help/TOC_Source.xml:1-57]()

---

## Scripts and Test Placeholders

Auxiliary utilities, developer scripts, and automated test stubs reside in dedicated directories outside the core SLEIGH language specification files. These components support module development, verification, and interactive analysis tasks within Ghidra.

For detailed breakdowns of script organization and test layout conventions, see [Scripts and Tests](#5.2).

Sources:
- `extension.properties` [extension.properties:1-5]()

---

# Page: Help Documentation

# Help Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/help/help/TOC_Source.xml](src/main/help/help/TOC_Source.xml)
- [src/main/help/help/topics/nanomips/help.html](src/main/help/help/topics/nanomips/help.html)
- [src/main/resources/images/README.txt](src/main/resources/images/README.txt)

</details>



### Purpose and Scope
This section details the help documentation infrastructure for the `ghidra-nanomips` module. Ghidra processor modules use standard XML-based Table of Contents declarations (`TOC_Source.xml`) and HTML content files (`help.html`) to integrate documentation into the broader Ghidra help viewer. Although language modules often rely on default styling or skeleton placeholders, understanding this architecture is essential for packaging and extending the module's user-facing documentation.

Sources: `src/main/help/help/TOC_Source.xml:1-58`, `src/main/help/help/topics/nanomips/help.html:1-24`

---

## 1. Table of Contents Source Configuration (`TOC_Source.xml`)

The `src/main/help/help/TOC_Source.xml` file configures how the nanoMIPS processor module's help contents integrate into Ghidra's master help system. Loosely based on the JavaHelp table of contents format, the Ghidra help build system parses all `TOC_Source.xml` files across modules to construct a unified tree [src/main/help/help/TOC_Source.xml:4-26].

Key XML elements utilized or supported in this file include:
- `<tocroot>`: The root container node for the module's documentation declarations [src/main/help/help/TOC_Source.xml:51].
- `<tocref>`: References an existing definition id (either from the Base module or another extension) to anchor custom topics [src/main/help/help/TOC_Source.xml:40-42].
- `<tocdef>`: Defines a new help topic node specifying a unique `id`, display text (`text`), target file (`target`), and optional sorting rules (`sortgroup`) [src/main/help/help/TOC_Source.xml:31-38].

Target URLs must be relative and prefixed with `help/topics/`, serving as a universal runtime lookup path for the help system across separate modules [src/main/help/help/TOC_Source.xml:43-45].

```mermaid
graph TD
    A["TOC_Source.xml"] -->| "Parsed during build" | B["GhidraBuildSystem"]
    B -->| "Validates & merges" | C["ModuleName_TOC.xml"]
    C -->| "Loaded at runtime" | D["JavaHelpSystem"]
    D -->| "Renders in GUI" | E["GhidraHelpViewer"]

    sub:CodeEntitySpace
    A
    B
    C
    D
    E
end
```
*Figure 1: Build-time compilation and runtime loading flow for TOC_Source.xml.*

Sources: `src/main/help/help/TOC_Source.xml:1-58`

---

## 2. Help Content Structure (`help.html`)

The module's documentation content is anchored in `src/main/help/help/topics/nanomips/help.html`. Currently structured as a skeleton help file, it provides a template complying with Ghidra's documentation standards [src/main/help/help/topics/nanomips/help.html:17-21].

Structure and conventions observed in `help.html`:
- **Document Head**: Declares HTML 4.01 Transitional compliance, character encoding (`windows-1252`), and links to the shared stylesheet `help/shared/DefaultStyle.css` [src/main/help/help/topics/nanomips/help.html:1-14].
- **Anchor Elements**: Employs named anchors like `<a name="HelpAnchor"></a>` inside header tags (`<H1>`) to allow direct linking from `TOC_Source.xml` or other help topics [src/main/help/help/topics/nanomips/help.html:17].
- **Content Scope**: Language modules typically include brief summaries or point users to standard extension examples since instruction semantics are self-documenting via SLEIGH [src/main/help/help/topics/nanomips/help.html:19-21].

```mermaid
graph TD
    F["help.html"] -->| "Includes stylesheet" | G["DefaultStyle.css"]
    F -->| "Targeted by anchor" | H["HelpAnchor"]
    H -->| "Rendered inside" | I["GhidraHelpViewer"]

    sub:CodeEntitySpace
    F
    G
    H
    I
end
```
*Figure 2: Help file resolution and rendering dependencies.*

Sources: `src/main/help/help/topics/nanomips/help.html:1-24`

---

## 3. Image Resources and Asset Management

Supporting visual assets and diagrams for documentation are designated to reside within the module's resource path [src/main/resources/images/README.txt:1-2]. 

- **Directory Convention**: `src/main/resources/images/` acts as the repository for all icon and image files utilized by the module's UI extensions or help documents [src/main/resources/images/README.txt:1-2].

Sources: `src/main/resources/images/README.txt:1-3`

---

# Page: Scripts and Tests

# Scripts and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [src/test/java/README.test.txt](src/test/java/README.test.txt)

</details>



## Purpose and Scope
This page details the conventions and layout for module-specific Ghidra scripts located in the `ghidra_scripts/` directory and test infrastructure placeholders under `src/test/java/`. These directories support automation, analysis scripts, and future unit testing for the `ghidra-nanomips` module.

```
+-------------------------------------------------------+
|                ghidra-nanomips Module                 |
+-------------------------------------------------------+
                           |
       +-------------------+-------------------+
       |                                       |
       v                                       v
+-------------------------------+   +-------------------------------+
|     ghidra_scripts/README.txt |   | src/test/java/README.test.txt |
| Java source/script directory  |   | Unit test case placeholders   |
+-------------------------------+   +-------------------------------+
```
Sources: [ghidra_scripts/README.txt:1](), [src/test/java/README.test.txt:1-2]()

## Ghidra Scripts Directory (`ghidra_scripts/`)
The `ghidra_scripts/` directory serves as the designated container for module-specific Ghidra scripts [ghidra_scripts/README.txt:1](). These scripts typically automate repetitive reverse engineering tasks, validate disassembler outputs, or assist analysts with nanoMIPS-specific binary analysis features.

### Conventions
* Scripts written for this module should follow Ghidra's standard Python (`ghidra`) or Java script APIs.
* The directory structure is flat, holding source files that can be loaded directly through Ghidra's Script Manager.

```
+-------------------------------------------------------+
|                   ghidra_scripts/                     |
+-------------------------------------------------------+
                           |
                           v
         [ghidra_scripts/README.txt] (Java/Python source container)
```
Sources: [ghidra_scripts/README.txt:1]()

## Test Infrastructure Placeholder (`src/test/java/`)
The `src/test/java/` directory provides a placeholder location for automated unit tests verifying the processor module's behavior, such as SLEIGH instruction decoding correctness and p-code generation semantics.

### Conventions and Package Layout
* According to module conventions, the package structure within `src/test/java/` must correspond directly to the main source structure found under the `src` folder [src/test/java/README.test.txt:1-2]().
* Tests are structured to run via Gradle testing tasks, verifying processor specifications, register mappings, and disassembly correctness.

```
+-------------------------------------------------------+
|                    src/test/java/                     |
+-------------------------------------------------------+
                           |
                           v
       [src/test/java/README.test.txt] (Mirrors src/ package structure)
```
Sources: [src/test/java/README.test.txt:1-2]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/languages/nanomips.cspec](data/languages/nanomips.cspec)
- [data/languages/nanomips.pspec](data/languages/nanomips.pspec)
- [data/languages/nanomips.sinc](data/languages/nanomips.sinc)
- [data/languages/nanomips.slaspec](data/languages/nanomips.slaspec)

</details>



## Purpose and Scope

This section provides comprehensive technical definitions for key terms, architectural concepts, and file formats specific to the `ghidra-nanomips` module. It covers Ghidra framework entities, SLEIGH specification constructs, nanoMIPS-specific hardware features (such as CP0 and MT ASE), and compiler conventions used throughout the repository.

---

## 1. Architectural and Framework Terms

### SLEIGH
Ghidra's internal specification language and domain-specific translation engine used to describe processor instruction sets. SLEIGH compiles human-readable instruction descriptions, bitfield tokens, and register definitions into compiled automata that decode raw binary machine code into Ghidra's intermediate representation (p-code).

Sources: `README.md:1-3`()

### slaspec
The primary SLEIGH specification file for a target architecture. For nanoMIPS, `nanomips.slaspec` establishes the endianness, memory spaces, preprocessor macros (such as `REGSIZE`), and includes modular `.sinc` files for token definitions and instruction semantics.

Sources: `data/languages/nanomips.slaspec:1-11`()

### sinc
A modular SLEIGH include file (`.sinc`) used to partition large instruction-set definitions into logical components. In `ghidra-nanomips`, `nanomips.sinc` contains token definitions, variable attachments, and instruction semantics, keeping the main `slaspec` clean.

Sources: `data/languages/nanomips.sinc:1-2`()

### pspec
The Processor Specification XML file (`.pspec`) that configures runtime processor attributes for Ghidra, most notably designating the program counter register (`pc`).

Sources: `data/languages/nanomips.pspec:1-7`()

### cspec
The Compiler Specification XML file (`.cspec`) that defines data organization (such as pointer size), stack pointer designation, return address registers, global memory ranges, and function calling conventions.

Sources: `data/languages/nanomips.cspec:1-72`()

### ldefs
The language definition file (`.ldefs`) that registers processor modules with Ghidra, mapping architecture identifiers, instruction set variants, and processor descriptions to their respective `.pspec`, `.cspec`, and `.sla` compiled binaries.

Sources: `README.md:1-17`()

### opinion
ELF mapping rules or configuration files that instruct Ghidra's binary loader how to match ELF machine header flags and attributes to the correct language definition in `nanomips.ldefs`.

Sources: `README.md:1-17`()

---

## 2. Representation and Hardware Models

### p-code
Ghidra's Register-Transfer Language (RTL) intermediate representation. Instruction semantics written in SLEIGH emit sequences of p-code operations (such as `LOAD`, `STORE`, `BRANCH`, and binary arithmetic ops), which enable platform-agnostic data-flow analysis and decompilation.

Sources: `data/languages/nanomips.sinc:1-2`()

### CP0
Coprocessor 0 (CP0), the privileged resource architecture subsystem in MIPS and nanoMIPS processors. Managed via dedicated system control registers mapped into the register space starting at offset `0x200`.

Sources: `data/languages/nanomips.slaspec:27-51`()

### EVA
Enhanced Virtual Addressing, an architecture extension providing specialized memory segment translation and user/kernel address space mapping modes in MIPS/nanoMIPS implementations.

Sources: `README.md:19-27`()

### MT ASE
Multithreading Application Specific Extension (MT ASE), which adds hardware multithreading support, virtual processing elements (VPEs), and thread contexts (TCs) to the core processor architecture.

Sources: `README.md:19-27`()

---

## 3. SLEIGH Grammar and Implementation Constructs

### context register
A specialized register or state variable within SLEIGH used to store decoding context (such as execution modes or instruction length indicators) that persists across instruction boundaries or dictates how subsequent bits are parsed.

Sources: `data/languages/nanomips.sinc:1-50`()

### reglist
A collection or bitfield grouping of general-purpose registers used in bulk load and store operations (such as SAVE/RESTORE sequences). Register lists map encoded bit values to specific register attachments.

Sources: `data/languages/nanomips.sinc:218-230`()

### REGSIZE
A SLEIGH preprocessor macro defined in the main specification file that sets the default byte-width of general-purpose registers (set to `4` for 32-bit nanoMIPS).

Sources: `data/languages/nanomips.slaspec:3-3`()

### token
A SLEIGH declaration (`define token`) that defines a fixed-width binary word (e.g., 16 bits) and maps named bit ranges to opcode fields, immediate values, or register selectors.

Sources: `data/languages/nanomips.sinc:3-22`(), `data/languages/nanomips.sinc:121-121`(), `data/languages/nanomips.sinc:208-208`()

### constructor
A pattern-matching production rule in SLEIGH grammar that associates a specific instruction bit pattern (built from tokens) with semantic actions that generate p-code.

Sources: `data/languages/nanomips.sinc:1-2`()

---

## 4. Compiler and Calling Convention Elements

### pentry
A parameter entry (`<pentry>`) XML tag inside a compiler specification (`.cspec`) that specifies how function arguments or return values are mapped to registers (such as `a0`-`a7`) or stack offsets.

Sources: `data/languages/nanomips.cspec:21-48`()

### __stdcall
The default function calling convention prototype defined in `nanomips.cspec`, specifying register-based argument passing (`a0` through `a7`), stack-based overflow handling, and registers preserved across calls.

Sources: `data/languages/nanomips.cspec:19-70`()

### load_multiple_base
Internal offset and base register handling logic utilized during multi-register memory load and store instructions.

Sources: `data/languages/nanomips.sinc:1-2`()

---

## 5. System Architecture & Code Mapping Diagrams

The following diagram bridges the high-level architecture specifications to their corresponding codebase entities within `ghidra-nanomips`.

Diagram: System Architecture to Code Entities
```mermaid
graph TD
    ProcessorSpec["Processor Specification"] --> PSpecFile["data/languages/nanomips.pspec"]
    CompilerSpec["Compiler Specification"] --> CSpecFile["data/languages/nanomips.cspec"]
    MainSLEIGH["Main SLEIGH Spec"] --> SlaSpecFile["data/languages/nanomips.slaspec"]
    InstructionSemantics["Instruction Semantics"] --> SincFile["data/languages/nanomips.sinc"]

    PSpecFile --> GhidraEngine["Ghidra Core Engine"]
    CSpecFile --> GhidraEngine
    SlaSpecFile --> GhidraEngine
    SincFile --> GhidraEngine
```
Sources: `data/languages/nanomips.pspec:1-7`(), `data/languages/nanomips.cspec:1-72`(), `data/languages/nanomips.slaspec:1-11`(), `data/languages/nanomips.sinc:1-2`()

The next diagram illustrates how binary instruction tokens flow through the SLEIGH parsing pipeline into p-code generation.

Diagram: Instruction Parsing and Translation Pipeline
```mermaid
graph TD
    RawBinary["Raw Binary Instruction"] --> TokenParsing["Token Definitions nanomips.sinc"]
    TokenParsing --> ConstructorMatching["SLEIGH Constructor Match"]
    ConstructorMatching --> PCodeGeneration["P-Code Emission"]
    PCodeGeneration --> DecompilerAnalysis["Ghidra Decompiler Analysis"]
```
Sources: `data/languages/nanomips.sinc:3-22`(), `data/languages/nanomips.slaspec:1-11`()