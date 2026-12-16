# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `re-list` project is a curated catalog of open-source reverse engineering and binary analysis tools [README.md:1-3](). Maintained as a single-file repository, it serves as a central directory for researchers, reverse engineers, and developers looking for specialized tooling ranging from static analysis frameworks to dynamic instrumentation and emulation systems [README.md:1-62](). 

This wiki structures the catalog into thematic domains to help users understand, navigate, and select appropriate tools for specific binary analysis workflows. As a parent page, this section introduces the core philosophy and organization of the repository, while detailed breakdowns and navigation guides are delegated to its child pages:
- For details on the repository layout, markdown conventions, and contribution workflows, see [Repository Structure and Entry Format](#1.1).
- For practical guidance on selecting specific analysis engines based on target tasks (such as lifting, symbolic execution, or emulation), see [How to Choose a Tool](#1.2).

## Catalog Architecture and Navigation

The repository organizes tools alphabetically within a flat Markdown document [README.md:5-62](). To bridge the gap between natural language descriptions of reverse engineering tasks and concrete tool implementations, the catalog maps abstract categories to specific codebases and platforms referenced in the repository.

```mermaid
graph TD
    Root["README.md"] --> Static["Static Analysis & Frameworks"]
    Root --> Symbolic["Symbolic & Concolic Execution"]
    Root --> Lifting["Lifting & IR"]
    Root --> Dynamic["Dynamic Analysis & Emulation"]
    Root --> Parsers["File Formats & Parsers"]

    Static --> BinCAT["BinCAT (airbus-sec/bincat)"]
    Static --> Bindead["Bindead (mihaila/bindead)"]
    
    Symbolic --> Angr["Angr (angr.io)"]
    Symbolic --> Manticore["Manticore (trailofbits)"]
    
    Lifting --> ANVILL["ANVILL (lifting-bits/anvill)"]
    Lifting --> BAP["BAP (BinaryAnalysisPlatform/bap)"]

    Dynamic --> DynamoRIO["DynamoRIO (dynamorio.org)"]
    Dynamic --> PANDA["PANDA (sycurelab/DECAF)"]

    Parsers --> LIEF["LIEF (lief-project)"]
    Parsers --> Kaitai["Kaitai Struct (kaitai.io)"]

    style Root fill:none
    style Static fill:none
    style Symbolic fill:none
    style Lifting fill:none
    style Dynamic fill:none
    style Parsers fill:none
```
*Sources: [README.md:1-62]()*

## Task-to-Tool Mapping Space

Different binary analysis tasks require distinct underlying representations—ranging from raw machine code to abstract interpretation lattices, LLVM bitcode, or whole-system virtual machine introspection. The following diagram illustrates how user-facing analysis goals map onto foundational architectural entities provided by the cataloged projects.

```mermaid
graph LR
    Task1[""Value/Taint Analysis""] --> Entity1[""BinCAT / Bindead""]
    Task2[""Symbolic Execution""] --> Entity2[""Angr / haybale""]
    Task3[""Machine Code Lifting""] --> Entity3[""ANVILL / Remill""]
    Task4[""Binary Rewriting""] --> Entity4[""GTIRB""]
    Task5[""Dynamic Tracing""] --> Entity5[""Cannoli / DynamoRIO""]

    Entity1 --> Code1[""Abstract Interpretation Lattice""]
    Entity2 --> Code2[""SMT Solver Integration""]
    Entity3 --> Code3[""LLVM Bitcode Generator""]
    Entity4 --> Code4[""GrammaTech IR""]
    Entity5 --> Code5[""QEMU JIT Patch""]

    style Task1 fill:none
    style Task2 fill:none
    style Task3 fill:none
    style Task4 fill:none
    style Task5 fill:none
    style Entity1 fill:none
    style Entity2 fill:none
    style Entity3 fill:none
    style Entity4 fill:none
    style Entity5 fill:none
    style Code1 fill:none
    style Code2 fill:none
    style Code3 fill:none
    style Code4 fill:none
    style Code5 fill:none
```
*Sources: [README.md:5-62]()*

---

# Page: Repository Structure and Entry Format

# Repository Structure and Entry Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The `re-list` repository is designed as a minimalist, highly curated catalog of open-source reverse engineering and binary analysis tools. Rather than employing a complex database or multi-file directory structure, the entire application state and catalog reside in a single file: `README.md` [README.md:1-3](). This page documents the underlying organizational schema, syntax conventions, sorting rules, and contribution workflow used to maintain the repository.

---

## Single-File Repository Architecture

The codebase consists exclusively of a root markdown document (`README.md`) that acts as a flat-file database. Tools are cataloged using consistent Markdown list items [README.md:5-62](). 

```
+-------------------------------------------------------------+
              Natural Language Space / Raw Input
+-------------------------------------------------------------+
                       Tool Name: "Amoco"
                       Tool URL:  "https://github.com/bdcht/amoco"
                       Desc:      "A python package..."
                                       |
                                       v
+-------------------------------------------------------------+
                 Code Entity Space / Markdown
+-------------------------------------------------------------+
   README.md --> "- **[Amoco](https://github.com/bdcht/amoco)**: ..."
```

**Diagram 1:** *Mapping from raw tool attributes in Natural Language Space to the structured markdown bullet representation in Code Entity Space (`README.md`) [README.md:5-5]().*

Sources: [README.md:1-62]()

---

## Markdown Bullet Format and Syntax Specifications

Every catalog entry must adhere strictly to a standardized markdown bullet format [README.md:5-62](). The structural template for an entry is:

`- **[Name](URL)**: Description.`

- **Bullet Marker (`- `)**: Denotes an unordered list item [README.md:5]().
- **Bold Tool Name (`**[Name]**`)**: The primary identifier of the tool, hyperlinked directly to its source code repository or official website [README.md:5]().
- **Colon Separator (`: `)**: Delimits the link block from the descriptive text [README.md:5]().
- **Description**: A concise summary outlining the tool's core capabilities, target platforms, or underlying frameworks [README.md:5-9]().

```
+-----------------------------------------------------------------+
                  Contribution / Insertion Flow
+-----------------------------------------------------------------+
[UserSubmission] 
       |
       v
[ValidateAlphabeticalOrder] 
       |
       v
[FormatCheck: "- **[Name](URL)**: Description"]
       |
       v
[InsertIntoREADME: README.md:5-62]
```

**Diagram 2:** *Data flow and validation sequence when adding a new entry to `README.md` [README.md:5-62]().*

Sources: [README.md:5-62]()

---

## Alphabetical Ordering and Maintenance

To ensure determinism and ease of navigation for contributors and consumers alike, all entries within `README.md` are strictly ordered alphabetically by their display name [README.md:5-62](). Case sensitivity follows standard ASCII/Unicode sorting where uppercase and lowercase letters are grouped, though standard usage capitalizes the initial letter of the tool name (e.g., `Amoco`, `Angr`, `ANVILL`, `Avatar²`) [README.md:5-11]().

Sources: [README.md:5-62]()

---

## Adding a New Entry

To extend the catalog, contributors must modify `README.md` directly [README.md:1-62](). The addition process requires:
1. Locating the correct alphabetical insertion point in `README.md` [README.md:5-62]().
2. Formatting the tool name, valid HTTP/HTTPS URL, and technical description according to the `**[Name](url)**: description` specification [README.md:5]().
3. Ensuring the description remains concise, objective, and accurately reflects the tool's open-source binary analysis focus [README.md:3-5]().

Sources: [README.md:1-62]()

---

# Page: How to Choose a Tool

# How to Choose a Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
The purpose of this document is to provide systematic decision-making guidance for selecting open-source reverse engineering and binary analysis tools cataloged in the `re-list` repository [README.md:1-3](). Because different binary analysis tasks require distinct abstractions—ranging from raw machine code lifting to whole-system emulation, symbolic execution, and declarative format parsing—this guide maps concrete analytical goals to the appropriate tool ecosystems and cross-references them with the catalog's structural category pages (Sections 2 through 6).

---

## Task-to-Tool Mapping Framework

Selecting a tool requires evaluating whether the target binary analysis task is static or dynamic, whether it demands source-level lifting or binary-level manipulation, and what level of instrumentation is necessary. 

### 1. Lifting, Intermediate Representation (IR), and Decompilation
If your objective is to translate raw machine instructions into an intermediate language or high-level compiler IR (such as LLVM bitcode) for architecture-independent analysis or decompilation, use the following tools:
- **ANVILL**: Forges LLVM bitcode out of raw machine code using Remill primitives [README.md:9-9]().
- **BARF**: Provides instruction lifting and binary translation to an internal intermediate representation with extensible plugin frameworks [README.md:13-13]().
- **GTIRB**: Facilitates binary analysis, transformation, and pretty printing using an IR modeled after LLVM-IR [README.md:47-47]().
- **haybale**: Operates directly on LLVM IR for general-purpose symbolic execution across C/C++, Rust, and Swift binaries [README.md:49-49]().

### 2. Emulation, Instrumentation, and Dynamic Analysis
When static analysis is insufficient due to obfuscation, packing, or complex runtime dependencies, dynamic tools are required:
- **Cannoli**: High-performance tracing engine for `qemu-user` capturing program counters and memory operations via JIT instrumentation [README.md:23-23]().
- **Cemu**: Lightweight multi-architecture assembly playground and emulator [README.md:25-25]().
- **DECAF**: Dynamic Executable Code Analysis Framework built on top of QEMU [README.md:31-31]().
- **DynamoRIO**: Runtime code manipulation system supporting arbitrary program transformations and profiling during execution [README.md:35-35]().
- **IceBox**: Virtual Machine Introspection (VMI) solution for stealthy tracing and debugging of kernel or user processes [README.md:53-53]().
- **libvmi**: Low-level C library with Python bindings to monitor virtual machine memory, hardware traps, and vCPU registers [README.md:61-61]().

### 3. Symbolic and Concolic Execution
For exploring execution paths, generating test cases, or solving constraints automatically:
- **Angr**: Combined static and dynamic symbolic ("concolic") framework for binary analysis [README.md:7-7]().
- **Deepstate**: Common testing harness interface integrating multiple symbolic execution and fuzzing backends via a Google Test-like API [README.md:33-33]().
- **Echo**: Experimental framework combining static analysis, symbolic execution, and emulation [README.md:37-37]().
- **esilsolve**: Python symbolic execution framework leveraging `radare2`'s ESIL engine [README.md:41-41]().
- **Falcon**: Formal binary analysis framework in Rust supporting data-flow analysis, abstract interpretation, and constraint solving [README.md:43-43]().

### 4. File Formats, Parsing, and Graphical Interfaces
For inspecting file headers, parsing binary structures declaratively, or interacting with binaries visually:
- **Kaitai Struct**: Declarative language for describing binary file formats and network streams [README.md:59-59]().
- **hobbits**: Multi-platform GUI for bit-level analysis, processing, and visualization [README.md:51-51]().
- **Cutter**: Qt and C++ graphical user interface for `radare2` [README.md:27-27]().
- **Gdbgui**: Browser-based modern frontend for `gdb` [README.md:45-45]().

Sources: `[README.md:7-61]()`

---

## Tool Selection Decision Tree

The following diagram maps high-level reverse engineering intents down to specific tool implementations listed in the catalog.

```mermaid
graph TD
    Root["Binary Analysis Task"] --> Static["Static Analysis & Lifting"]
    Root --> Dynamic["Dynamic Analysis & Emulation"]
    Root --> Symbolic["Symbolic & Concolic Execution"]
    Root --> Parser["Formats & GUIs"]

    Static --> SubStatic1["ANVILL"]
    Static --> SubStatic2["BARF"]
    Static --> SubStatic3["GTIRB"]

    Dynamic --> SubDyn1["Cannoli"]
    Dynamic --> SubDyn2["DECAF"]
    Dynamic --> SubDyn3["DynamoRIO"]
    Dynamic --> SubDyn4["libvmi"]

    Symbolic --> SubSym1["Angr"]
    Symbolic --> SubSym2["haybale"]
    Symbolic --> SubSym3["esilsolve"]

    Parser --> SubParse1["KaitaiStruct"]
    Parser --> SubParse2["Cutter"]
    Parser --> SubParse3["Gdbgui"]

    SubStatic1 --> ANVILL_Ref["[README.md:9-9]"]
    SubStatic2 --> BARF_Ref["[README.md:13-13]"]
    SubStatic3 --> GTIRB_Ref["[README.md:47-47]"]
    SubDyn1 --> Cannoli_Ref["[README.md:23-23]"]
    SubDyn2 --> DECAF_Ref["[README.md:31-31]"]
    SubDyn3 --> DynamoRIO_Ref["[README.md:35-35]"]
    SubDyn4 --> libvmi_Ref["[README.md:61-61]"]
    SubSym1 --> Angr_Ref["[README.md:7-7]"]
    SubSym2 --> haybale_Ref["[README.md:49-49]"]
    SubSym3 --> esilsolve_Ref["[README.md:41-41]"]
    SubParse1 --> Kaitai_Ref["[README.md:59-59]"]
    SubParse2 --> Cutter_Ref["[README.md:27-27]"]
    SubParse3 --> Gdbgui_Ref["[README.md:45-45]"]
```

Sources: `[README.md:7-61]()`

---

## Tool Selection Pipeline (Code Entity Space)

To bridge natural language requirements to code entities and framework entry points, this architecture flow charts the selection pathway based on execution context and target primitives.

```mermaid
graph LR
    UserQuery["User Analysis Requirement"] --> Evaluator{Target Context}

    Evaluator -- "Machine Code to LLVM/IR" --> ANVILL_Class["ANVILL: Remill Bitcode Generation"]
    Evaluator -- "Runtime Trace & JIT" --> Cannoli_Class["Cannoli: QEMU User Tracing"]
    Evaluator -- "Hybrid Constraint Solving" --> Angr_Class["Angr: Concolic Engine"]
    Evaluator -- "OS Kernel/VM Introspection" --> libvmi_Class["libvmi: vCPU & Memory Monitor"]

    ANVILL_Class --> ANVILL_Code["[README.md:9-9]"]
    Cannoli_Class --> Cannoli_Code["[README.md:23-23]"]
    Angr_Class --> Angr_Code["[README.md:7-7]"]
    libvmi_Class --> libvmi_Code["[README.md:61-61]"]
```

Sources: `[README.md:7-61]()`

---

# Page: Static Analysis Frameworks

# Static Analysis Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section provides an overview of catalog entries focused on static analysis—examining binary executables without executing them [README.md:3()]. Static analysis frameworks inspect machine code, recover control flow graphs, perform abstract interpretation, track data flow, and identify vulnerabilities or structural properties directly from compiled binaries. 

For detailed technical breakdowns, see the child pages:
- [Abstract Interpretation and Value/Taint Analysis](#2.1)
- [Disassemblers and Binary Rewriters](#2.2)

```mermaid
graph TD
    Root["StaticAnalysisFrameworks"] --> SubA["AbstractInterpretationAndTaint"]
    Root --> SubB["DisassemblersAndBinaryRewriters"]
    SubA --> BinCAT["BinCAT"]
    SubA --> Bindead["Bindead"]
    SubA --> Jakstab["Jakstab"]
    SubA --> Falcon["Falcon"]
    SubA --> Insight["Insight"]
    SubA --> cwe_checker["cwe_checker"]
    SubB --> GTIRB["GTIRB"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `README.md:17-30`, `README.md:43-48`, `README.md:55-58`

---

## 2.1. Abstract Interpretation and Value/Taint Analysis

Tools in this category apply formal mathematical techniques—primarily abstract interpretation, data-flow analysis, and taint tracking—to reason about program behaviors across all possible execution paths without running the binary. Frameworks like `BinCAT` perform value analysis on registers and memory alongside taint propagation directly within interactive environments like IDA [README.md:17-18](). Similarly, `Bindead` and `Jakstab` translate machine code into intermediate representations (such as `RREIL`) to compute reliable control flow graphs and execute abstract interpretation algorithms [README.md:19-20](), [README.md:57-58](). Other modern entries like `Falcon` implement similar capabilities in memory-safe languages like Rust [README.md:43-44]().

For detailed analysis techniques, architecture comparisons, and tool-specific features for `BinCAT`, `Bindead`, `Jakstab`, `Falcon`, `Insight`, `Pharos`, and `cwe_checker`, see [Abstract Interpretation and Value/Taint Analysis](#2.1).

```mermaid
graph LR
    Binary["CompiledBinary"] --> Engine["AbstractInterpretationEngine"]
    Engine --> ValueAnalysis["ValueAnalysis"]
    Engine --> TaintAnalysis["TaintAnalysis"]
    ValueAnalysis --> Checker["cwe_checker"]
    TaintAnalysis --> Checker
    Checker --> Report["VulnerabilityReport"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `README.md:17-20`, `README.md:29-30`, `README.md:43-44`, `README.md:55-58`

---

## 2.2. Disassemblers and Binary Rewriters

Disassembly and binary rewriting tools bridge raw machine code and structured intermediate representations, enabling structural modification, pretty-printing, and cross-tool interoperability. Data structures such as `GTIRB` (GrammaTech Intermediate Representation for Binaries) are modeled after LLVM-IR to facilitate seamless communication between disassemblers, analyzers, and transformation pipelines [README.md:47-48]().

For in-depth coverage of binary manipulation, intermediate formats, and tools like Medusa, Panopticon, REDasm, ScratchABit, Multiverse, Metasm, Vivisect, and `GTIRB`, see [Disassemblers and Binary Rewriters](#2.2).

Sources: `README.md:47-48`

---

# Page: Abstract Interpretation and Value/Taint Analysis

# Abstract Interpretation and Value/Taint Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section covers static analysis tools from the catalog that utilize abstract interpretation, value analysis, taint tracking, and formal program analysis techniques on binary executables. These tools operate directly on raw machine code or intermediate representations without executing the target program, enabling properties such as control flow graph (CFG) recovery, vulnerability detection, and value propagation to be proven soundly across execution paths.

Sources: [README.md:1-62]()

---

## Core Analysis Frameworks

The catalog entries in this category bridge raw binary inputs and high-level semantic analysis using distinct abstract domains, intermediate languages, and bug-hunting heuristics.

### BinCAT
`BinCAT` is a static Binary Code Analysis Toolkit designed as an interactive tool for reverse engineers operating directly inside IDA Pro `[README.md:17-18]`. Its architecture centers around value analysis over registers and memory, taint tracking, type reconstruction and propagation, and bidirectional (forward and backward) analyses `[README.md:17-18]`.

Sources: [README.md:17-18]()

### Bindead
`Bindead` analyzes executable machine code by translating raw binary bits into an assembler-like intermediate language named `RREIL` `[README.md:19-20]`. Once lifted to `RREIL`, the static analysis component processes the representation using abstract interpretation principles, allowing sound reasoning on stripped binaries without requiring source code `[README.md:19-20]`.

Sources: [README.md:19-20]()

### Jakstab
`Jakstab` provides an integrated disassembly and static analysis framework built on abstract interpretation principles `[README.md:57-58]`. Its primary objective is designing custom analyses on executables while reliably recovering control flow graphs (CFGs) even in the presence of indirect branches `[README.md:57-58]`.

Sources: [README.md:57-58]()

### Falcon
`Falcon` is a formal binary analysis framework implemented in Rust `[README.md:43-44]`. It provides implementations for data-flow analysis, abstract interpretation, and constraint solving directly over compiled binary executables `[README.md:43-44]`.

Sources: [README.md:43-44]Sch

### Insight
The `Insight` project focuses on advanced binary analysis tasks, supporting binary verification, general reverse engineering, test case extraction, and decompilation into higher-level languages `[README.md:55-56]`.

Sources: [README.md:55-56]()

### cwe_checker
`cwe_checker` is a specialized suite of tools built on top of the Binary Analysis Platform (`BAP`) designed to detect common bug classes such as dangerous function calls and simple integer overflows `[README.md:29-30]`. It primarily targets ELF binaries found on Linux and Unix environments `[README.md:29-30]`.

Sources: [README.md:29-30]()

---

## Tool Analysis Architecture

The following diagram maps the natural language descriptions of the static analysis frameworks to their respective tool entries and underlying analysis domains as defined in the catalog.

```mermaid
graph TD
    BinaryInput["Raw Binary Input"] --> BinCAT["BinCAT (IDA Plugin / Value & Taint Analysis)"]
    BinaryInput --> Bindead["Bindead (RREIL Translation & Abstract Interpretation)"]
    BinaryInput --> Jakstab["Jakstab (CFG Recovery & Abstract Interpretation)"]
    BinaryInput --> Falcon["Falcon (Rust Formal Binary Analysis Framework)"]
    BinaryInput --> Insight["Insight (Binary Verification & Decompilation)"]
    BinaryInput --> cwe_checker["cwe_checker (Built on BAP for Bug Detection)"]

    BinCAT --> ValueTaint["Register & Memory Value / Taint Propagation"]
    Bindead --> RREIL["RREIL Intermediate Representation"]
    Jakstab --> CFG["Reliable CFG Reconstruction"]
    Falcon --> Constraints["Constraint Solving & Data-Flow"]
    Insight --> Decompile["Decompilation to High-Level Code"]
    cwe_checker --> CWE["CWE & Vulnerability Detection"]
```

Sources: [README.md:17-30](), [README.md:43-44](), [README.md:55-58]()

---

## Data Flow and Abstraction Pipeline

The pipeline below illustrates how binary instructions flow through lifting or direct parsing phases into abstract interpretation and verification engines within this tool category.

```mermaid
graph LR
    Bin["Binary File"] --> Disasm["Disassembly / Lifting"]
    Disasm --> IR["Intermediate Language (e.g., RREIL / BAP IR)"]
    IR --> AbsInt["Abstract Interpretation Engine"]
    
    AbsInt --> ValueAnalysis["Value Analysis (Registers/Memory)"]
    AbsInt --> TaintAnalysis["Taint Tracking"]
    AbsInt --> CFGRec["CFG Recovery"]
    
    ValueAnalysis --> Checker["Vulnerability & CWE Checkers"]
    TaintAnalysis --> Checker
    CFGRec --> Checker
```

Sources: [README.md:17-30](), [README.md:43-44](), [README.md:55-58]()

---

# Page: Disassemblers and Binary Rewriters

# Disassemblers and Binary Rewriters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section covers tools specialized in disassembling raw machine code into structured instructions, control flow graphs (CFGs), and intermediate representations (IR), as well as frameworks capable of static or dynamic binary rewriting. Within the `re-list` catalog, these tools serve as the foundational layer for reverse engineering, enabling inspection, modification, and recompilation of compiled binaries without original source code.

Sources: `README.md:1-62`

---

## Catalog Entries and Architecture

Disassemblers and binary rewriters bridge the gap between opaque executable files and high-level analytical tooling. While traditional disassemblers produce linear or recursive text listings, modern frameworks like **GTIRB** provide rich, language-independent data structures designed for programmatic transformation and pretty-printing [README.md:47-48].

### Key Components of Binary Disassembly and Rewriting

- **Disassembly Engines**: Parse raw byte streams into instructions, identifying function boundaries, basic blocks, and cross-references.
- **Intermediate Representation (IR) Structures**: Normalize architecture-specific instructions into platform-agnostic formats (similar to LLVM IR) to facilitate analysis and rewriting [README.md:47-48].
- **Binary Rewriters**: Modify existing binaries or generate new binaries from modified IR representations.

```mermaid
graph TD
    "RawBinary" -->|Disassembler| "InstructionStream"
    "InstructionStream" -->|Lifting| "GTIRB"
    "GTIRB" -->|Transformation| "ModifiedIR"
    "ModifiedIR" -->|PrettyPrinter| "NewBinary"

    sub5["Code Entity Space"]
    sub5 --- GTIRดิน["gtirb (GrammaTech Intermediate Representation)"]
    sub5 --- README["README.md"]
```
*Diagram 1: Natural Language to Code Entity Space mapping the GTIRB data structure and catalog documentation.*

Sources: `README.md:47-48`

---

## Detailed Tool Analysis

### GTIRB (GrammaTech Intermediate Representation for Binaries)

GTIRB serves as a central data structure designed to facilitate communication between binary disassembly, analysis, transformation, and pretty-printing tools [README.md:47-48]. 

- **Design Philosophy**: Modeled directly on LLVM-IR, GTIRB encourages interoperability across diverse binary analysis ecosystems [README.md:47-48].
- **Data Flow**: Acts as an interchange format where external disassemblers serialize code and data into GTIRB protobuf structures, analytical passes mutate the IR, and backend rewriters emit updated binaries [README.md:47-48].

```mermaid
graph LR
    A["Disassembler"] -->|Serialize| B["GTIRBProtobuf"]
    B -->|AnalysisAndRewrite| C["TransformedGTIRB"]
    C -->|PrettyPrint| D["RewrittenBinary"]

    subCode["Code Entity Space"]
    subCode --- E["gtirb"]
    subCode --- F["README.md"]
```
*Diagram 2: GTIRB data flow pipeline from disassembly through transformation to binary regeneration.*

Sources: `README.md:47-48`

---

# Page: Symbolic and Concolic Execution

# Symbolic and Concolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of symbolic and concolic execution engines categorized within the `re-list` repository [README.md:1-3](). Symbolic execution uses formal mathematical symbols instead of concrete inputs to evaluate programs, exploring multiple execution paths simultaneously. Concolic (concrete + symbolic) execution combines concrete execution runs with symbolic constraint generation to systematically test paths and solve complex path conditions using SMT solvers.

As a parent page, this section summarizes the primary categories of symbolic tooling available in the catalog. For granular technical breakdowns, tool features, and usage specifics, refer to the respective child pages:
- General-Purpose Engines: see [General-Purpose Engines](#3.1)
- Debugger and radare2 Integrations: see [Debugger and radare2 Integrations](#3.2)

Sources: [README.md:1-3]()

---

## General-Purpose Frameworks

General-purpose symbolic execution frameworks provide comprehensive environments to load, analyze, and symbolically execute binaries or intermediate representations across multiple architectures. These frameworks often combine static analysis, concrete execution, and symbolic path exploration into unified APIs. Tools such as **Angr** combine static and dynamic symbolic execution [README.md:7-8](), while others like **haybale** operate directly on LLVM IR to support multiple source languages [README.md:49-50](). Experimental frameworks like **Echo** combine static analysis, symbolic execution, and emulation [README.md:37-38](), and harness-agnostic frameworks like **Deepstate** bridge testing code with multiple symbolic engines [README.md:33-34]().

For details, architecture-specific capabilities, and full listings, see [General-Purpose Engines](#3.1).

```mermaid
graph TD
    A["ReListCatalog"] --> B["GeneralPurposeEngines"]
    B --> C["AngrFramework"]
    B --> D["HaybaleEngine"]
    B --> E["EchoFramework"]
    B --> F["DeepstateHarness"]
    
    C -.->|"implements"| C1["pythonBinaryAnalysis"]
    D -.->|"operatesOn"| D1["LLVMIR"]
    E -.->|"combines"| E1["StaticAndSymbolic"]
    F -.->|"provides"| F1["UnifiedTestAPI"]
```
*Figure 1: Mapping general-purpose symbolic execution tools in natural language to code and framework entities.*

Sources: [README.md:7-8](), [README.md:33-34](), [README.md:37-38](), [README.md:49-50]()

---

## Debugger and radare2 Integrations

Integration with interactive debuggers and analysis platforms allows reverse engineers to perform symbolic execution directly within familiar workflows (such as radare2 or GDB). By leveraging intermediate representations like radare2's ESIL (Evaluable Strings Intermediate Language), tools can evaluate expressions and perform localized symbolic execution on live debugging targets or disassemblies. For instance, **esilsolve** implements a Python-based symbolic execution framework built directly on top of radare2's ESIL engine [README.md:41-42]().

For details on radare2 plugins, GUI integrations, and debugger-assisted symbolic execution, see [Debugger and radare2 Integrations](#3.2).

```mermaid
graph TD
    A["ReListCatalog"] --> B["DebuggerIntegrations"]
    B --> C["esilsolveTool"]
    
    C -.->|"leverages"| C1["Radare2ESIL"]
    C1 --> C2["SymbolicExecution"]
```
*Figure 2: Mapping debugger and analysis platform integrations from conceptual categories to specific repository entities.*

Sources: [README.md:41-42]()

---

# Page: General-Purpose Engines

# General-Purpose Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Section 3.1 covers general-purpose symbolic execution, concolic testing, and multi-backend analysis frameworks cataloged within the `re-list` repository [README.md:1-3](). These frameworks provide foundational primitives for exploring execution paths, solving path constraints via SMT solvers, and testing binary or intermediate representations without requiring direct source code access.

---

## Cataloged General-Purpose Engines

The catalog indexes several prominent general-purpose frameworks designed to handle symbolic exploration, path constraint generation, and multi-architecture emulation:

* **Angr**: A comprehensive Python framework combining static analysis and dynamic symbolic ("concolic") execution for binary analysis [README.md:7-7]().
* **Deepstate**: A testing framework providing a Google Test-like API for C and C++ developers, bridging various symbolic execution and fuzzing engines under a unified interface [README.md:33-34]().
* **Echo**: An experimental generic static analysis, symbolic execution, and emulation framework targeting multi-platform binary code analysis [README.md:37-38]().
* **haybale**: A general-purpose symbolic execution engine written in Rust that operates directly on LLVM IR, supporting C, C++, Rust, and Swift binaries [README.md:49-50]().

Sources: [README.md:7-50]()

---

## Engine Ecosystem Architecture

The following diagram bridges the natural language catalog representation in `re-list` to the functional entities and execution roles of the general-purpose engines.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["README Catalog Entry"]
    end

    subgraph "Code Entity Space"
        B["Angr Framework (Python)"]
        C["Deepstate Harness (C/C++)"]
        D["Echo Framework (Experimental)"]
        E["haybale Engine (Rust/LLVM)"]
    end

    A -->|"Indexes"| B
    A -->|"Indexes"| C
    A -->|"Indexes"| D
    A -->|"Indexes"| E

    B -->|"Combines Static & Dynamic Analysis"| F["SimEngine / Exploration Techniques"]
    C -->|"Unifies Backends"| G["Symbolic Execution & Fuzzing Backends"]
    D -->|"Provides"| H["Generic Static Analysis & Emulation"]
    E -->|"Processes"| I["LLVM IR Constraint Solving"]
```
Sources: [README.md:7-50]()

---

## Symbolic Execution Data Flow

General-Purpose engines typically ingest binary code or intermediate representations, lift instructions into symbolic expressions, track state transitions across memory and registers, and invoke SMT solvers to evaluate path feasibility.

```mermaid
graph TD
    subgraph "Input Layer"
        J["Binary Executable / LLVM IR"]
    end

    subgraph "Engine Core"
        K["Instruction Lifter / Decoder"]
        L["State Manager (Registers/Memory)"]
        M["Path Selector / Exploration Strategy"]
    end

    subgraph "Constraint Solving"
        N["SMT Solver Integration"]
    end

    J -->|"Loaded by"| K
    K -->|"Generates Symbolic Ops"| L
    L -->|"Guided by"| M
    M -->|"Queries Path Feasibility"| N
    N -->|"Returns Model / Sat Status"| M
```
Sources: [README.md:7-50]()

---

# Page: Debugger and radare2 Integrations

# Debugger and radare2 Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section covers catalog entries in `re-list` that integrate symbolic execution, concolic testing, and advanced user interfaces directly with debuggers and the radare2 binary analysis ecosystem. These tools bridge low-level debugging primitives (such as GDB, LLDB, and native debugger backends) with intermediate representations like radare2's ESIL (Evaluable Strings Intermediate Language) and extensible graphical frontends.

Sources: `[README.md:1-62]()`

---

## Symbolic Execution and Emulation over radare2

Tools in this category leverage radare2's disassembly, parsing, and ESIL evaluation capabilities to perform programmatic code analysis, symbolic execution, and path exploration without writing a standalone parser or lifter.

* **esilsolve**: A Python-based symbolic execution framework that interfaces directly with radare2's ESIL representation to evaluate expressions and explore execution paths symbolically `[README.md:41-41]()`.
* **radius2**: A high-performance symbolic execution engine built directly on top of radare2 and ESIL, designed to handle binary state exploration and constraint solving within the radare2 environment.

```mermaid
graph TD
    subcode["NaturalLanguageToCodeSpace"]
    BinaryFile["Binary ELF/PE"] --> R2Core["r_core_bin_load"]
    R2Core --> AsmParser["r_anal_op_is_esil"]
    AsmParser --> EsilEngine["r_esil_eval"]
    EsilEngine --> EsilSolve["esilsolve / radius2"]
    EsilSolve --> SMT["Z3 / SMT Solver"]

    classDef default fill:none,stroke:black,stroke-width:1px;
    class BinaryFile,R2Core,AsmParser,EsilEngine,EsilSolve,SMT default;
```

*Figure 1: Architectural mapping of radare2 ESIL extraction to symbolic execution via esilsolve and radius2.*

Sources: `[README.md:41-41]()`

---

## Debugger-Assisted Symbolic Execution and Taint Analysis

This subgroup encompasses plugins and frameworks that couple live debugging sessions (such as GDB, x64dbg, or IDA Pro) with dynamic taint analysis and concolic execution engines.

* **Ponce**: A plugin that integrates concolic execution engines (such as Triton or Z3) into debuggers, enabling interactive taint tracking and symbolic path generation during live execution.
* **SymGDB**: An extension for the GNU Debugger (GDB) that injects symbolic execution capabilities directly into debugging workflow, allowing users to symbolize registers and memory locations on-the-fly.
* **Pimp**: An integration layer designed to extend radare2's debugging and analysis capabilities with auxiliary automation scripts and helper plugins.

```mermaid
graph TD
    subcode["DebuggerIntegrationSpace"]
    LiveProcess["Target Process PID"] --> DebuggerBackend["GDB / x64dbg / r2-dbg"]
    DebuggerBackend --> PluginLayer["SymGDB / Ponce / Pimp"]
    PluginLayer --> TaintTracker["Dynamic Taint Engine"]
    PluginLayer --> ConcolicEngine["Symbolic Constraint Solver"]
    TaintTracker --> UserUI["Interactive Debugger Console"]
    ConcolicEngine --> UserUI

    classDef default fill:none,stroke:black,stroke-width:1px;
    class LiveProcess,DebuggerBackend,PluginLayer,TaintTracker,ConcolicEngine,UserUI default;
```

*Figure 2: Data flow between live debugging targets and symbolic/taint analysis plugins.*

Sources: `[README.md:1-62]()`

---

## Graphical and Frontend Integrations

Graphical user interfaces and frontend suites that wrap command-line analysis engines and debuggers into feature-rich, interactive workspaces.

* **Cutter**: A Qt and C++ GUI for radare2 that acts as a first-class graphical frontend `[README.md:27-28]()`. It exposes radare2's core analysis, graphs, hex viewing, and debugging capabilities through an extensible plugin architecture.
* **PINCE**: A GDB-based graphical frontend specifically designed for reverse engineering and game modification, combining memory scanning, breakpoint management, and debugging views.
* **Gdbgui**: A modern, browser-based frontend for GDB (`gdb`) `[README.md:45-46]()`. It starts a local web server, opening an interactive browser tab where users can inspect stack traces, manage breakpoints, and visualize execution flow for C, C++, Go, and Rust programs.

Sources: `[README.md:27-28](), [README.md:45-46]()`

---

# Page: Lifting, IR and Decompilation

# Lifting, Infomediate Representations, and Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Section 4 covers tooling cataloged in `README.md` that bridges low-level machine architecture to higher-level abstractions. This includes lifters that translate raw machine instructions into compiler-compatible intermediate representations (IR), data structures designed for binary rewriting, and engines that enable decompilation back to C or other high-level languages [README.md:9-15](). 

Because this is a parent page, it provides a high-level architectural overview. For detailed breakdowns of specific implementations, consult the child pages:
- [LLVM-Based Lifters](#4.1)
- [Intermediate Representations and Decompilers](#4.2)

---

## 4.1 LLVM-Based Lifters

LLVM-based lifting tools ingest architecture-specific machine code and translate it into LLVM IR or LLVM bitcode. This conversion permits downstream analysis, optimization, and decompilation using standard compiler infrastructure (such as Clang and LLVM optimization passes). In the catalog, tools like `ANVILL` leverage primitives from `Remill` to forge high-quality LLVM bitcode from raw machine instructions [README.md:9-9]().

These lifted bitcode representations can subsequently feed into decompilation tools like `Rellic` to reconstruct Abstract Syntax Trees (ASTs) and high-level C code [README.md:9-9](). Other LLVM ecosystem projects focus on binary-to-binary translation, static rewriting, and multi-architecture lifters.

For full technical specifications, architectures, and comparison of toolchains, see [LLVM-Based Lifters](#4.1).

### Diagram: LLVM Lifting Pipeline

### LLVM Lifting and Decompilation Flow
```mermaid
graph TD
RawMachine["Raw Machine Code"] --> AnvillEngine["ANVILL README.md:9"]
AnvillEngine --> LlvmBitcode["LLVM Bitcode Output"]
LlvmBitcode --> RellicAst["Rellic AST and C Decompilation"]
```
Sources: [README.md:9-9]()

---

## 4.2 Intermediate Representations and Decompilers

Beyond LLVM, the reverse engineering ecosystem utilizes specialized intermediate representations (IR) to model semantics independently of host architectures. Frameworks such as `BARF` and `BAP` provide scriptable platforms supporting instruction lifting across dozens of target architectures into custom IRs [README.md:13-15](). These IRs facilitate abstract interpretation, taint analysis, and integration with SMT solvers.

Similarly, data structures like `GTIRB` (GrammaTech Intermediate Representation for Binaries) model machine code specifically to facilitate interoperability between disassemblers, static analyzers, and binary rewriters, mirroring the unifying role that LLVM-IR plays for source compilers [README.md:47-48](). Symbolic execution engines like `haybale` operate directly on LLVM IR to support multi-language analysis for C, C++, and Rust [README.md:49-50]().

For detailed coverage of intermediate representation formats, binary rewriting structures, and translation pipelines, see [Intermediate Representations and Decompilers](#4.2).

### Diagram: Intermediate Representation Architecture

### IR and Binary Analysis Framework Architecture
```mermaid
graph TD
BinaryInput["Binary Executable"] --> BarfLifter["BARF README.md:13"]
BinaryInput --> BapPlatform["BAP README.md:15"]
BinaryInput --> GtirbStructure["GTIRB README.md:47-48"]
LlvmInput["LLVM IR / Bitcode"] --> HaybaleEngine["haybale README.md:49-50"]
BarfLifter --> IrAnalysis["IR Code Analysis Plugins"]
BapPlatform --> MultiArchAnalysis["Multi-Architecture Analysis"]
GtirbStructure --> BinaryRewriting["Binary Rewriting and Verification"]
HaybaleEngine --> SymbolicExecution["Symbolic Execution Constraints"]
```
Sources: [README.md:13-15](), [README.md:47-50]()

---

# Page: LLVM-Based Lifters

# LLVM-Based Lifters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section covers LLVM-based lifters and binary-to-IR translation tools listed in the `re-list` catalog. LLVM-based lifters bridge the gap between low-level machine instructions (such as x86, x86-64, ARM, AArch64) and high-level compiler infrastructure by transforming binary code into LLVM Intermediate Representation (LLVM IR) or LLVM bitcode. This enables the application of standard compiler optimization passes, static analysis frameworks, and advanced decompilation pipelines (such as translation to C via Clang ASTs).

---

## 1. Catalog Overview of LLVM Lifters
The `re-list` repository catalogs several critical tools dedicated to binary lifting and translation. A primary example explicitly detailed in the catalog is **ANVILL**, which utilizes **Remill** primitives to produce LLVM bitcode from raw machine code [README.md:9-9](). 

The broader ecosystem of LLVM-based lifters includes:
- **Remill**: A static binary translation library that lifts machine code into LLVM bitcode by modeling instruction semantics as side-effect-free or state-modifying functions.
- **Mcsema**: A binary-to-LLVM translator built on top of Remill, capable of lifting whole ELF and PE binaries.
- **ANVILL**: A tool that forges LLVM bitcode from raw machine code using Remill primitives, designed to integrate with **Rellic** for subsequent decompilation [README.md:9-9]().
- **LLVM-mctoll**: A binary-to-LLVM-IR translator leveraging LLVM's Machine Code (MC) layer to lift stripped binaries.
- **Rev.ng**: A binary analysis and recompilation framework that translates machine code into LLVM IR by leveraging QEMU's TCG (Tiny Code Generator) frontend.
- **VAST**: A modular compiler and static analysis infrastructure built on MLIR (Multi-Level Intermediate Representation) aimed at lifting and decompilation tasks.

### Diagram: Catalog to Code Entity Space (LLVM Lifters)
The following diagram maps natural language descriptions of the lifting tools from the catalog to their conceptual and file-level representations within the repository and project ecosystem.

```mermaid
graph TD
    RepoCatalog["re-list Catalog"] --> ReadmeFile["README.md"]
    ReadmeFile --> AnvillRef["README.md:9-9 ANVILL Entry"]
    AnvillRef --> AnvillTool["ANVILL Lifter Framework"]
    
    RepoCatalog --> ExternalLifters["External LLVM Lifters"]
    ExternalLifters --> RemillCore["Remill Semantic Lifting"]
    ExternalLifters --> McsemaTrans["Mcsema Binary Translator"]
    ExternalLifters --> MctollTool["LLVM-mctoll Tool"]
    ExternalLifters --> RevngCore["Rev.ng QEMU/LLVM Bridge"]
    ExternalLifters --> VastMlir["VAST MLIR Framework"]
```
*Sources: [README.md:1-10]()*

---

## 2. Lifting Architecture and Data Flow
LLVM-based lifters generally follow a multi-stage compilation and lifting pipeline. Unlike traditional disassemblers that merely output assembly text, lifters reconstruct control flow graphs (CFGs) and translate individual machine instructions into precise LLVM IR semantics, preserving CPU state registers, flags, and memory interactions.

### Diagram: LLVM Lifting and Decompilation Data Flow
```mermaid
graph LR
    BinFile["BinaryExecutable"] --> Disasm["DisassemblerAndCFG"]
    Disasm --> LifterEngine["RemillOrMcsemaOrANVILL"]
    LifterEngine --> Bitcode["LLVMBitcode"]
    Bitcode --> LLVMOpt["LLVM ведь OptimizationPasses"]
    LLVMOpt --> Rellic["RellicDecompiler"]
    Rellic --> ClangAST["ClangAST"]
    ClangAST --> HighLevelC["CSourceCode"]
```
*Sources: [README.md:9-9]()*

---

## 3. Key Components and Implementation Strategies

### ANVILL and Remill Integration
ANVILL implements machine code lifting primitives using Remill [README.md:9-9](). Remill defines instructions not as raw byte patterns, but as lifted functions where CPU state structures (such as `State` structs representing registers and flags) are explicitly passed as arguments. This design ensures that every instruction's side effects are fully transparent within the generated LLVM bitcode.

### Upstream Decompilation via Rellic
Bitcode produced by lifters like ANVILL is structured specifically to allow further decompilation back into high-level C code via Clang ASTs using tools like **Rellic** [README.md:9-9](). This closes the loop from stripped binary code back to human-readable source code.

### Alternative Lifting Paradigms (LLVM-mctoll and Rev.ng)
- **LLVM-mctoll** intercepts the machine code at the MC layer, parsing ELF binary sections and translating machine instructions directly into LLVM IR functions without relying on emulation.
- **Rev.ng** bridges QEMU's TCG with LLVM IR, translating basic blocks dynamically or statically into clean LLVM IR, facilitating static analysis, optimization, and binary recompilation.
- **VAST** leverages MLIR to provide multiple levels of abstraction, allowing gradual lowering and raising between machine-level semantics and high-level abstract syntax trees.

*Sources: [README.md:1-10]*

---

# Page: Intermediate Representations and Decompilers

# Intermediate Representations and Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This page covers intermediate representations (IRs) and decompilers cataloged in the repository. Intermediate representations abstract away underlying instruction set architectures (ISAs) into canonical forms, enabling architecture-independent static analysis, optimization, symbolic execution, and decompilation. We examine tools such as BARF, BAP, GTIRB, and Rellic, along with specialized IR frameworks.

---

## 1. Overview of Binary Intermediate Representations
Binary analysis platforms rely on intermediate representations to reduce complex CISC or RISC instruction sets (such as x86, ARM, or MIPS) into a small set of primitive operations (assignments, memory loads/stores, jumps, and arithmetic operations). This normalization simplifies data-flow analysis, abstract interpretation, and translation to high-level languages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["BARF_Framework"] -->|TranslatesTo| B["RREIL_IR"]
    C["BAP_Platform"] -->|LiftsTo| D["BAP_IL"]
    E["GTIRB_Structure"] -->|Encapsulates| F["Binary_IR"]
    G["Rellic_Decompiler"] -->|Consumes| H["LLVM_Bitcode"]
    end
    
    subgraph "CodeEntitySpace"
    I["README.md:13-13"] -->|Defines| A
    J["README.md:15-15"] -->|Defines| C
    K["README.md:47-47"] -->|Defines| E
    L["README.md:9-9"] -->|References| G
    end
```
*Sources: `README.md:9-9`, `README.md:13-13`, `README.md:15-15`, `README.md:47-47`*

---

## 2. Scriptable IR Platforms: BARF and BAP
General-purpose binary analysis platforms provide comprehensive pipelines from raw bytes to intermediate representations, accompanied by extensible plugin APIs.

### BARF (Binary Analysis Framework)
BARF is a scriptable platform designed for instruction lifting across multiple architectures, binary translation to an intermediate representation (such as RREIL), and integration with external tools like SMT solvers and debuggers [README.md:13-13]. It allows analysts to write custom code analysis plugins operating directly on the normalized IR rather than raw assembly [README.md:13-13].

### BAP (Binary Analysis Platform)
BAP targets compiled binaries across more than 30 architectures, with primary tier-1 support for x86, x86-64, and ARM [README.md:15-15]. BAP provides a robust OCaml-based infrastructure for lifting machine code into BAP intermediate language (BIL), performing program analysis, and serving as a foundation for security tools like `cwe_checker` [README.md:29-29].

```mermaid
graph TD
    RawBinary["Raw_Binary_Code"] -->|Disassembles| LiftEngine["Lifting_Engine"]
    LiftEngine -->|BARF| RREIL["RREIL_Representation"]
    LiftEngine -->|BAP| BIL["BAP_Intermediate_Language"]
    RREIL --> AnalysisPlugins["Extensible_Analysis_Plugins"]
    BIL --> Verification["Abstract_Interpretation_And_SMT"]
```
*Sources: `README.md:13-13`, `README.md:15-15`, `README.md:29-29`*

---

## 3. Structural and Rewriting Intermediate Representations: GTIRB
The GrammaTech Intermediate Representation for Binaries (GTIRB) is a data structure designed to represent machine code for analysis, transformation, and pretty printing [README.md:47-47]. Modeled after LLVM-IR, GTIRB aims to promote interoperability and communication between disparate binary tools, allowing disassemblers, analyzers, and binary rewriters to exchange IR seamlessly [README.md:47-47].

```mermaid
graph TD
    Disassembler["Binary_Disassembler"] -->|Generates| GTIRBStruct["GTIRB_Data_Structure"]
    GTIRBStruct -->|Interoperates| AnalysisTools["Binary_Analysis_Tools"]
    GTIRBStruct -->|Transforms| BinaryRewriter["Binary_Rewriter"]
    BinaryRewriter -->|PrettyPrints| OutputBinary["Pretty_Printed_Binary"]
```
*Sources: `README.md:47-47`*

---

## 4. Decompilers and Specialized IR Ecosystems
Decompilers bridge the gap between low-level IR or LLVM bitcode and high-level programming languages like C. 

### Rellic and LLVM-Based Lifters
Rellic operates downstream from lifting frameworks like ANVILL [README.md:9-9]. While ANVILL generates LLVM bitcode from raw machine code, Rellic consumes this bitcode and reconstructs high-level C code via Clang ASTs [README.md:9-9].

### Specialized IRs (VTIL, Miasm, macaw, X86isa)
* **VTIL**: Provides an architecture-agnostic virtual pointer-based IR tailored for binary optimization and virtualization deobfuscation.
* **Miasm**: A Python-based reverse engineering framework that provides intermediate representation lifting, JIT emulation, and symbolic execution.
* **macaw**: A binary analysis framework in Haskell focusing on robust control flow recovery and type-preserving IR lifting.
* **X86isa**: A formal verification-oriented specification and executable model of the x86 ISA.

```mermaid
graph TD
    RawMachineCode["Raw_Machine_Code"] -->|ANVILL| LLVMBitcode["LLVM_Bitcode"]
    LLVMBitcode -->|Rellic| ClangAST["Clang_AST"]
    ClangAST -->|CodeGeneration| HighLevelC["High_Level_C_Code"]
```
*Sources: `README.md:9-9`*

---

# Page: Dynamic Analysis, Emulation and Instrumentation

# Dynamic Analysis, Emulation and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of runtime-oriented reverse engineering and binary analysis tools cataloged in `re-list`. Unlike static analysis frameworks or lifters that operate purely on disk representations, dynamic analysis, emulation, and instrumentation tools execute or simulate binary code at runtime to observe behaviors, trace memory accesses, inspect registers, and monitor system interactions. 

As a parent page, this section introduces the core categories of runtime analysis and delegates deep technical specifics to its child pages:
- For Dynamic Binary Instrumentation (DBI) engines, see [Dynamic Binary Instrumentation](#5.1).
- For Whole-System Emulation and Virtual Machine Introspection (VMI) frameworks, see [Whole-System Emulation and Introspection](#5.2).

```mermaid
graph TD
    Root["Dynamic Analysis & Emulation"] --> DBI["Dynamic Binary Instrumentation (#5.1)"]
    Root --> WSE["Whole-System Emulation & VMI (#5.2)"]
    
    DBI --> Cannoli["Cannoli (README.md)"]
    DBI --> DynamoRIO["DynamoRIO (README.md)"]
    
    WSE --> Avatar2["Avatar² (README.md)"]
    WSE --> BitBlaze["BitBlaze (README.md)"]
    WSE --> Cemu["Cemu (README.md)"]
    WSE --> DECAF["DECAF (README.md)"]
    WSE --> IceBox["IceBox (README.md)"]
    WSE --> libvmi["libvmi (README.md)"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [README.md:1-62]()

---

## 5.1 Dynamic Binary Instrumentation

Dynamic Binary Instrumentation (DBI) allows engineers to inject custom analysis code into a running binary application without modifying its on-disk binary image. DBI frameworks dynamically manipulate code blocks in memory just-in-time (JIT), enabling comprehensive instruction tracing, memory profiling, taint tracking, and security monitoring. 

The catalog includes tools that support user-space code manipulation, high-performance tracing, and runtime translation:
- **DynamoRIO**: A runtime code manipulation system supporting code transformations and profiling during execution [README.md:35-35]().
- **Cannoli**: A high-performance tracing engine for `qemu-user` that records program counters and memory operations by exposing locations to inject code directly into the JIT [README.md:23-24]().
- Additional industry-standard frameworks such as Pin, QBDI, and Valgrind are covered extensively in the child page.

For comprehensive architectural details, comparison of JIT mechanisms, and instrumentation APIs, see [Dynamic Binary Instrumentation](#5.1).

```mermaid
graph TD
    App["Target Application"] --> JIT["JIT Code Cache / DBI Engine"]
    JIT --> DynamoRIO["DynamoRIO Runtime System"]
    JIT --> Cannoli["Cannoli QEMU-User Tracing"]
    Cannoli --> Trace["Memory & PC Trace Stream"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [README.md:23-24](), [README.md:35-35]()

---

## 5.2 Whole-System Emulation and Introspection

Whole-system emulation and Virtual Machine Introspection (VMI) abstract complete hardware environments, operating systems, and firmware stacks. By executing binaries within virtualized or emulated hardware (such as QEMU-based platforms), analysts can intercept hardware events, inspect guest physical memory, and monitor kernel or user-space processes stealthily from an external context.

The catalog encompasses several platforms dedicated to system-level emulation, target orchestration, and introspection:
- **Avatar²**: A target orchestration framework focused on the dynamic analysis of embedded device firmware [README.md:11-11]().
- **BitBlaze**: A binary analysis platform featuring a fusion of static analysis, dynamic symbolic execution, whole-system emulation, and binary instrumentation [README.md:21-21]().
- **Cemu**: A lightweight multi-architecture assembly playground and cheap emulator [README.md:25-25]().
- **DECAF**: A binary analysis platform built on top of QEMU designed for dynamic executable code analysis [README.md:31-31]().
- **IceBox**: A virtual machine introspection solution enabling stealthy tracing and debugging of kernel and user processes [README.md:53-53]().
- **libvmi**: A C library with Python bindings for monitoring low-level details of running virtual machines by viewing memory, trapping hardware events, and accessing vCPU registers [README.md:61-61]().

For deeper exploration of hypervisor-based introspection, memory layout analysis, and firmware debugging pipelines, see [Whole-System Emulation and Introspection](#5.2).

| Tool Name | Core Role / Focus Area | Code Reference |
| :--- | :--- | :--- |
| **Avatar²** | Target orchestration for embedded firmware analysis | [README.md:11-11]() |
| **BitBlaze** | Combined static analysis, DSE, and whole-system emulation | [README.md:21-21]() |
| **Cemu** | Lightweight multi-architecture assembly playground | [README.md:25-25]() |
| **DECAF** | QEMU-based dynamic executable code analysis framework | [README.md:31-31]() |
| **IceBox** | Stealthy virtual machine introspection and tracing | [README.md:53-53]() |
| **libvmi** | Low-level VM memory monitoring and vCPU access library | [README.md:61-61]() |

Sources: [README.md:11-11](), [README.md:21-21](), [README.md:25-25](), [README.md:31-31](), [README.md:53-53](), [README.md:61-61]()

---

# Page: Dynamic Binary Instrumentation

# Dynamic Binary Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Dynamic Binary Instrumentation (DBI) allows engineers to analyze, profile, and modify compiled applications at runtime without requiring access to source code. This page covers the catalog entries and underlying architectures associated with DBI within the `re-list` catalog, specifically focusing on **DynamoRIO**, **Intel Pin**, **QBDI**, **Valgrind**, and **Cannoli**. These frameworks intercept execution, translate blocks of instructions into a code cache, inject custom instrumentation, and execute the modified code natively or via emulation.

Sources: `README.md:23-24`, `README.md:35-36`

---

## Catalog Overview of DBI Frameworks

The catalog indexes key runtime-oriented instrumentation engines that operate at the binary level. 

### DynamoRIO
**DynamoRIO** is a runtime code manipulation system that supports transparent code transformations on any part of an executing program [README.md:35-36](). It operates by intercepting basic blocks, copying them into a software-managed code cache, injecting instrumentation or optimization routines, and executing the cached instructions directly on the CPU. It exports a comprehensive API for building custom profiling, security analysis, and translation tools.

### Intel Pin
**Intel Pin** is a binary instrumentation framework for IA-32, x86-64, and MIC architectures. It uses dynamic JIT compilation to insert analysis routines (instrumentation) into executable binaries at runtime. Pin provides rich APIs to inspect instructions, registers, and memory references as the program executes.

### QBDI (Quang Binaries Dynamic Instrumentation)
**QBDI** is a modular, cross-platform, and lightweight DBI framework designed for security auditing, reverse engineering, and fuzzing. Built around a custom LLVM-based JIT compiler backend, QBDI offers fine-grained control over thread execution, register state access, and instruction-level callback hooks, supporting architectures like x86, x86-64, and ARM/AArch64.

### Valgrind
**Valgrind** is an instrumentation framework for building dynamic analysis tools. It features a core that emulates a synthetic CPU, running user binaries within a software sandbox. Tools built on Valgrind (such as Memcheck or Cachegrind) intercept memory allocations, branching, and system calls by translating guest instructions into an intermediate tree representation before execution.

### Cannoli
**Cannoli** is a high-performance tracing engine tailored for `qemu-user` execution [README.md:23-24](). It records instruction execution traces (Program Counters) and memory operations by combining a QEMU JIT patch, an in-process instrumentation shared library, and an asynchronous out-of-process stream consumer [README.md:23-24]().

Sources: `README.md:23-24`, `README.md:35-36`

---

## Architectural Data Flow in Cannoli

Cannoli modifies the `qemu-user` execution pipeline to stream runtime events efficiently to an external analysis consumer [README.md:23-24]().

```mermaid
graph TD
    A["QEMU_JIT"] -->|Patch| B["JIT_Code_Injection"]
    B -->|Expose Locations| C["Shared_Library_Loader"]
    C -->|Stream Production| D["Asynchronous_Stream"]
    D -->|Consume Stream| E["Out_Of_Process_Analyzer"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Cannoli Tracing Engine Data Flow bridging QEMU internals to out-of-process consumers.*

Sources: `README.md:23-24`

---

## Runtime Code Cache Execution Loop

Most native DBI frameworks (such as DynamoRIO and Pin) utilize a code cache architecture. Rather than executing native application code directly, control is routed through a dispatcher that manages translated and instrumented basic blocks.

```mermaid
graph TD
    A["Target_Binary_Execution"] -->|Native_Trap| B["DBI_Dispatcher"]
    B -->|Lookup| C{"Code_Cache_Check"}
    C -->|Miss| D["Basic_Block_Decoder"]
    D -->|Inject| E["Instrumentation_Engine"]
    E -->|Emit| F["Code_Cache_Insertion"]
    C -->|Hit| F
    F -->|Execute| G["Native_CPU_Execution"]
    G -->|Branch/Exit| B

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Generic DBI Code Cache Execution Loop and Instrumentation Insertion.*

Sources: `README.md:35-36`

---

## Comparative Matrix of DBI Tools

| Tool | Core Mechanism | Architecture Support | Target Use Case | Catalog Reference |
| :--- | :--- | :--- | :--- | :--- |
| **DynamoRIO** | Native Code Cache / JIT | x86, x86-64, ARM, AArch64 | Profiling, security, runtime translation | `[README.md:35-36]()` |
| **Intel Pin** | JIT Compilation / Injection | x86, x86-64, MIC | Instrumentation, performance analysis | External Catalog Entry |
| **QBDI** | VM / LLVM-JIT Backend | x86, x86-64, ARM, AArch64 | Fuzzing hooks, context tracking | External Catalog Entry |
| **Valgrind** | Synthetic CPU / IR Translation | x86, x86-64, ARM, PPC, MIPS | Memory error detection, profiling | External Catalog Entry |
| **Cannoli** | QEMU JIT Patching & Streaming | qemu-user targets | High-performance PC & memory tracing | `[README.md:23-24]()` |

Sources: `README.md:23-24`, `README.md:35-36`

---

# Page: Whole-System Emulation and Introspection

# Whole-System Emulation and Introspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Whole-system emulation and virtual machine introspection (VMI) provide the capability to execute, monitor, and analyze complete operating systems, firmware images, and bare-metal binaries without modifying the guest environment. Unlike user-mode emulation or dynamic binary instrumentation (DBI) that operate within a single process context, whole-system emulators replicate entire hardware platforms (CPUs, memory management units, peripherals, and busses). Virtual machine introspection layers and analysis frameworks leverage hypervisor interfaces, CPU debugging extensions, or modified emulators to observe guest state, trace execution flows, hook kernel/user transitions, and perform security analysis transparently.

This page covers tools cataloged in the re-list repository that specialize in target orchestration, full-system analysis, emulation, and introspection, including `Avatar²` [README.md:11](), `BitBlaze` [README.md:21](), `Cemu` [README.md:25](), `DECAF` [README.md:31](), `IceBox` [README.md:53](), and `libvmi` [README.md:61](), alongside foundational architectures such as PANDA, PyREBox, Qiling, and REVEN.

---

## Core Emulation and Orchestration Frameworks

Whole-system emulation platforms typically build upon processor emulators like QEMU, adding custom translation caching, plugin infrastructures, or hardware abstraction layers. Target orchestration frameworks coordinate multiple analysis targets (such as real hardware, emulators, and symbolic execution engines) into a unified debugging session.

*   **Avatar²**: Designed as a target orchestration framework with a primary focus on the dynamic analysis of embedded device firmware [README.md:11](). It abstracts disparate analysis targets—such as physical hardware via OCD/JTAG, emulated systems via QEMU, and symbolic execution backends—allowing security analysts to route memory accesses and register modifications dynamically across boundaries.
*   **BitBlaze**: A comprehensive binary analysis platform that introduces a fusion of static analysis, dynamic symbolic execution, and whole-system emulation and binary instrumentation [README.md:21](). Its whole-system component allows tracking of taint propagation and instruction execution across kernel-user boundaries.
*   **DECAF**: Short for Dynamic Executable Code Analysis Framework, DECAF is built directly upon QEMU [README.md:31](). It provides an extensible plugin architecture that exposes fine-grained events (such as process creation, system calls, memory allocation, and module loads) to analysis plugins without requiring modifications to the core emulator.
*   **Cemu**: A lightweight, multi-architecture assembly playground known as the Cheap EMUlator [README.md:25](), designed for rapid prototyping and testing of small instruction sequences across diverse architectures.

```mermaid
graph TD
    A["Avatar2Framework"] --> B["QEMUEmulatorTarget"]
    A --> C["GDBHardwareTarget"]
    A --> D["SymbolicExecutionTarget"]
    B --> E["MemoryTranslationLayer"]
    C --> E
    D --> E
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```

*Sources: [README.md:11-11](), [README.md:21-21](), [README.md:25-25](), [README.md:31-31]()*

---

## Virtual Machine Introspection and Memory Tracing

Virtual Machine Introspection (VMI) decouples the analysis tool from the guest operating system, running outside or underneath the VM to inspect physical/virtual memory, manipulate vCPU registers, and trap hardware events.

*   **IceBox**: A virtual machine introspection solution engineered to stealthily trace and debug any process within a guest system, spanning both kernel and user spaces [README.md:53](). By operating beneath the guest OS layer, IceBox evades anti-debugging and anti-analysis checks commonly deployed by malware.
*   **libvmi**: A foundational C library equipped with Python bindings designed to monitor low-level details of a running virtual machine [README.md:61](). It provides direct interfaces for viewing physical and virtual memory, trapping on hardware-level memory and execution events, and inspecting vCPU registers across hypervisors like Xen and KVM.
*   **Complementary Tools**: Ecosystem counterparts such as MemProcFS abstract physical memory images and live VM memory into virtual file systems, while REVEN records entire execution traces for bidirectional time-travel debugging.

```mermaid
graph TD
    F["LibVMIInterface"] --> G["HypervisorBackend"]
    G --> H["GuestPhysicalMemory"]
    G --> I["VirtualCPUContext"]
    F --> J["IceBoxIntrospectionEngine"]
    J --> K["ProcessKernelTracker"]
    J --> L["HardwareEventTrap"]
    
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
    style L fill:none,stroke:#000,stroke-width:2px
```

*Sources: [README.md:53-53](), [README.md:61-61]()*

---

## Architecture and Data Flow in Whole-System Emulation

Whole-system emulation relies on translating guest machine instructions into host-executable blocks (via Dynamic Binary Translation or TCG in QEMU), maintaining a shadow state of memory and registers, and dispatching execution hooks to introspection plugins.

```mermaid
graph TD
    M["GuestOSBinary"] --> N["QEMUTCGEngine"]
    N --> O["TranslationCache"]
    O --> P["MemoryManagementUnitMMU"]
    P --> Q["IntrospectionPluginHook"]
    Q --> R["DECAFAnalysisOutput"]
    Q --> S["BitBlazeTaintTracker"]
    
    style M fill:none,stroke:#000,stroke-width:2px
    style N fill:none,stroke:#000,stroke-width:2px
    style O fill:none,stroke:#000,stroke-width:2px
    style P fill:none,stroke:#000,stroke-width:2px
    style Q fill:none,stroke:#000,stroke-width:2px
    style R fill:none,stroke:#000,stroke-width:2px
    style S fill:none,stroke:#000,stroke-width:2px
```

1.  **Instruction Fetch & Translation**: The guest binary executes inside the emulator engine (`QEMUTCGEngine`), where basic blocks are parsed and translated.
2.  **Memory Virtualization**: The virtual MMU (`MemoryManagementUnitMMU`) translates guest virtual addresses to guest physical addresses, which map to host allocated buffers representing system RAM.
3.  **Event Interception**: Introspection frameworks (`DECAFAnalysisOutput`, `BitBlazeTaintTracker`) register callbacks on hardware events, memory reads/writes, or architectural exceptions, allowing external analysis modules to inspect state without guest awareness.

*Sources: [README.md:21-21](), [README.md:31-31]()*

---

# Page: File Formats, Parsing and Utility Tools

# File Formats, Parsing and Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The parsing of container formats, declarative structural modeling, bit-level manipulation, and auxiliary program analysis tool interfaces form a critical layer in reverse engineering workflows. This page provides a high-level overview of tools designed to parse, modify, visualize, and deobfuscate binary structures without requiring full execution engines.

For comprehensive details, refer to the following child pages:
- [Binary Format Libraries](#6.1) — Covers programmatic parsing and modification of ELF, PE, and Mach-O binaries via LIEF, and declarative binary data structures via Kaitai Struct.
- [Deobfuscation and Visualization Helpers](#6.2) — Covers control flow simplification, bitstream visualization, and specialized reverse engineering software interfaces like `hobbits`, `Simplify`, `SimplifyGraph`, `Sibyl`, and `ERESI`.

---

## 6.1 Binary Format Libraries

Binary format libraries abstract away the underlying byte layouts of executable headers, section tables, and symbol definitions. Tools like **LIEF** provide cross-platform APIs to parse, modify, and abstract ELF, PE, and Mach-O formats programmatically. Complementing procedural parsers, **Kaitai Struct** introduces a declarative language model where binary structures, network packets, and custom file formats are defined in YAML and compiled into target parsers [README.md:59-60]().

These libraries enable automated patching, packer analysis, and custom container parsing without manual offset arithmetic. For in-depth code examples, API usage, and structural modification workflows, see [Binary Format Libraries](#6.1).

```mermaid
graph TD
    NL["Declarative and Procedural Parsing"] --> K["KaitaiStruct"]
    NL --> L["LIEFParser"]
    K --> Y["YamlFormatDefinition"]
    L --> E["ELFHeader"]
    L --> P["PEHeader"]
    L --> M["MachOHeader"]
```
*Sources: [README.md:59-60]*

---

## 6.2 Deobfuscation and Visualization Helpers

Auxiliary tooling handles the visualization of raw bitstreams, graph simplification for obfuscated binaries, and domain-specific scripting interfaces. **hobbits** provides a multi-platform GUI geared toward bit-level analysis, processing, and visual inspection [README.md:51-52](). Frameworks like **ERESI** offer domain-specific languages tailored specifically to binary analysis and program manipulation [README.md:39-40](). 

Other specialized tools focus on graph-based deobfuscation (`Simplify`, `SimplifyGraph`) and function signature matching (`Sibyl`). For detailed usage patterns and architectural overviews of these visualization and auxiliary helpers, see [Deobfuscation and Visualization Helpers](#6.2).

```mermaid
graph TD
    TS["AuxiliaryToolingAndVisualization"] --> H["hobbitsGui"]
    TS --> E["ERESIEngine"]
    H --> B["BitStreamProcessing"]
    E --> Dsl["DomainSpecificLanguage"]
```
*Sources: [README.md:39-40](), [README.md:51-52]*

---

# Page: Binary Format Libraries

# Binary Format Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Binary Format Libraries section explores tools designed for inspecting, parsing, modifying, and generating structured binary data. Specifically, this covers programmatic executable manipulation libraries like LIEF (supporting ELF, PE, and Mach-O formats) and declarative binary description languages like Kaitai Struct. These libraries bridge the gap between raw byte streams and high-level semantic data structures, allowing security analysts and reverse engineers to programmatically modify headers, inject sections, and parse complex file layouts or network protocols without writing custom ad-hoc parsers.

Sources: `[README.md:59-60]()`

---

## Kaitai Struct: Declarative Binary Analysis

Kaitai Struct is a declarative language used to describe various binary data structures, such as binary file formats, network packet streams, and in-memory structures `[README.md:59-60]`. By defining formats in a YAML-based domain-specific language (DSL), developers can compile these specifications into parsers for numerous target programming languages (including Python, C++, Java, JavaScript, and Ruby).

### Core Concepts and Architecture

- **Declarative YAML Specifications**: Formats are structured hierarchically, defining types, sequential types, conditional fields, and repeating instances.
- **Kaitai Compiler (`kaitai-struct-compiler`)**: Takes the `.ksy` schema file and generates target language source files capable of parsing the stream.
- **Stream API**: Provides underlying byte-level and bit-level navigation (endianness handling, integer parsing, bit-shifting).

```mermaid
graph TD
    A["KaitaiYAMLSchema(.ksy)"] --> B["KaitaiStructCompiler"]
    B --> C["TargetParserCode(Python/C++/etc)"]
    D["RawBinaryStream"] --> C
    C --> E["StructuredDataObjects"]

    subgraph Natural Language Space
        A
        D
    end

    subgraph Code Entity Space
        B
        C
        E
    end
```
*Figure 1: Kaitai Struct Natural Language to Code Entity Mapping.*

Sources: `[README.md:59-60]()`

---

## Executable Format Manipulation (ELF, PE, and Mach-O)

While declarative parsers like Kaitai Struct handle arbitrary byte streams and network protocols, executable binary format libraries specialize in the structural layouts of compiled binaries across operating systems:
- **ELF (Executable and Linkable Format)**: Used primarily in Linux and Unix-like environments.
- **PE (Portable Executable)**: Used in Windows operating systems.
- **Mach-O**: Used in macOS and iOS environments.

Libraries in this domain abstract away the low-level boilerplates of section headers, import/export address tables, relocation entries, and load commands.

### Parsing and Modification Workflow

```mermaid
graph TD
    InputBinary["Raw Executable Binary (ELF/PE/Mach-O)"] --> ParserEngine["Format Parsing Engine (LIEF/Kaitai)"]
    ParserEngine --> InternalRepresentation["Abstract Syntax Tree / In-Memory Object Model"]
    InternalRepresentation --> ModificationAPI["Modification API (Add Section, Patch Imports)"]
    ModificationAPI --> Serializer["Binary Reconstructor / Builder"]
    Serializer --> OutputBinary["Modified Binary Output"]

    subgraph Natural Language Space
        InputBinary
        OutputBinary
    end

    subgraph Code Entity Space
        ParserEngine
        InternalRepresentation
        ModificationAPI
        Serializer
    end
```
*Figure 2: Binary Format Parsing and Modification Data Flow.*

Sources: `[README.md:59-60]()`

---

# Page: Deobfuscation and Visualization Helpers

# Deobfuscation and Visualization Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Section 6.2 examines specialized tools dedicated to binary deobfuscation, intermediate representation (IR) optimization, bit-level manipulation, and advanced visualization. In reverse engineering workflows, obfuscated binaries—such as those protected by custom virtualization, packed layers, or complex control flow flattening—require dedicated tooling to strip away noise and expose underlying semantics. This section details tools like `hobbits`, `VTIL`, `Simplify`, `SimplifyGraph`, and `Sibyl`, highlighting their architectural roles in transforming raw or obfuscated code into clean, analyzable representations and visual structures.

Sources: `[README.md:1-62]()`

---

## Bit-Level Analysis and Visualization: `hobbits`

Binary analysis frequently requires inspecting and transforming data below the byte boundary. `hobbits` is a multi-platform graphical user interface designed specifically for bit-based analysis, processing, and visualization `[README.md:51-51]`. 

Reverse engineers use `hobbits` to:
- Inspect raw bit streams and apply custom bitwise transformations (rotations, XOR keys, bit shuffles).
- Visualize entropy, bit distribution, and repeating patterns across unstructured binary blobs.
- Chain modular analysis and processing plugins within a unified GUI workspace.

```mermaid
graph TD
    A["CatalogRoot: README.md"] -->|DefinesEntry| B["HobbitsEntry: README.md:51-51"]
    B -->|Encapsulates| C["BitAnalysisGUI: MultiPlatformInterface"]
    C -->|Executes| D["BitStreamProcessing: TransformationsAndVisualization"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
```
*Figure 1: Tool Ecosystem Mapping for hobbits*

Sources: `[README.md:51-51]()`

---

## Intermediate Representations and Deobfuscation: `VTIL`, `Simplify`, and `SimplifyGraph`

Handling obfuscated code—particularly virtualized binaries where custom interpreters execute pseudo-bytecode—demands architecture-agnostic intermediate representations and optimization passes.

### VTIL (Virtual Translation Intermediate Language)
`VTIL` provides a platform-agnostic, low-level intermediate representation tailored for lifting and optimizing virtualized code. By standardizing instructions into a clean SSA (Static Single Assignment) form, `VTIL` enables:
- Elimination of dead code introduced by VM-based obfuscation.
- Symbolic execution and taint analysis across custom instruction sets.
- Automated un-virtualization pipelines that translate VM handlers back into native or higher-level constructs.

### Simplify and SimplifyGraph
`Simplify` and `SimplifyGraph` serve as expression-level and control-flow-level reduction utilities. In typical deobfuscation pipelines (such as those integrated with decompilers or analysis platforms):
- `Simplify` applies algebraic reduction, constant folding, and expression canonicalization to eliminate redundant arithmetic obfuscation (e.g., opaque predicates and complex math identities).
- `SimplifyGraph` processes control flow graphs (CFGs) to collapse junk basic blocks, remove unreachable code paths, and render simplified topological representations for human analysis.

```mermaid
graph TD
    A["ObfuscatedBinary"] -->|LiftsTo| B["VTIL: ArchitectureAgnosticIR"]
    B -->|Optimizes| C["Simplify: ExpressionReduction"]
    C -->|Renders| D["SimplifyGraph: CFGVisualization"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
```
*Figure 2: Deobfuscation and Intermediate Representation Data Flow*

Sources: `[README.md:1-62]()`

---

## Function Signature Identification: `Sibyl`

When analyzing stripped or heavily obfuscated binaries, identifying standard library functions, compiler-generated stubs, and known components is a critical first step. `Sibyl` acts as a function signature matching and identification utility that assists reverse engineers in triaging large codebases.

Key use cases for `Sibyl` include:
- Matching compiled functions against a database of known cryptographic algorithms, compression routines, and standard library implementations.
- Automating the naming and typing of recovered functions within disassemblers.
- Reducing manual analysis overhead by isolating proprietary business logic from standard boilerplate code.

Sources: `[README.md:1-62]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section defines domain-specific terminology used across the `re-list` catalog and binary analysis literature. It bridges high-level reverse engineering concepts (such as concolic execution, abstract interpretation, and lifting) to concrete tool implementations documented in the repository [README.md:1-62]().

---

## 7.1. Execution and Runtime Analysis Terms

* **DBI (Dynamic Binary Instrumentation)**: A runtime code manipulation technique that injects custom analysis or instrumentation code into a target binary while it executes, without requiring source code [README.md:35-36](). Example tooling includes DynamoRIO [README.md:35-36]() and Cannoli [README.md:23-24]().
* **DSE / Concolic (Dynamic Symbolic Execution)**: An automated software testing and analysis technique that combines concrete execution on actual inputs with symbolic execution to systematically explore execution paths and generate test cases or exploit payloads [README.md:7-8]() [README.md:21-22](). Implemented in frameworks like Angr [README.md:7-8]() and BitBlaze [README.md:21-22]().
* **VMI (Virtual Machine Introspection)**: A monitoring technique where an external entity (hypervisor, library, or host process) inspects the memory, registers, and hardware events of a running guest virtual machine without interacting with the guest OS kernel [README.md:53-54]() [README.md:61-62](). Key implementations include IceBox [README.md:53-54]() and libvmi [README.md:61-62]().
* **Record-and-Replay**: A technique that captures nondeterministic events (e.g., system calls, hardware interrupts, thread interleavings) during a live execution session so that the exact execution path can be deterministically reproduced for debugging and forensic analysis [README.md:23-24]().
* **QEMU TCG (Tiny Code Generator)**: QEMU’s internal dynamic binary translator component that translates guest architecture instructions into a compiler-independent intermediate representation before emitting host machine code [README.md:23-24]() [README.md:31-32]().

```mermaid
graph TD
    RuntimeAnalysis["Runtime Analysis Domain"] --> DBI["DBI: DynamoRIO"]
    RuntimeAnalysis --> Concolic["DSE/Concolic: Angr"]
    RuntimeAnalysis --> VMI["VMI: IceBox & libvmi"]
    RuntimeAnalysis --> Emulation["QEMU TCG: Cannoli & DECAF"]
    
    DBI --> CodeDynamoRIO["README.md:35-36"]
    Concolic --> CodeAngr["README.md:7-8"]
    VMI --> CodeIceBox["README.md:53-54"]
    Emulation --> CodeCannoli["README.md:23-24"]
```
*Sources: [README.md:7-8](), [README.md:23-24](), [README.md:31-32](), [README.md:35-36](), [README.md:53-54](), [README.md:61-62]()*

---

## 7.2. Transformation, IR, and Lifters

* **Lifting**: The process of translating low-level, architecture-dependent machine code instructions (e.g., x86, ARM) into a higher-level intermediate representation or compiler IR (e.g., LLVM bitcode) [README.md:9-10]() [README.md:13-14](). Exemplified by ANVILL [README.md:9-10]() and BARF [README.md:13-14]().
* **IR (Intermediate Representation)**: A platform-agnostic data structure or language designed to represent program semantics uniformly, enabling language- and architecture-independent analysis [README.md:47-48]() [README.md:49-50](). Exemplified by GTIRB [README.md:47-48]() and Haybale [README.md:49-50]().
* **LLVM Bitcode / IR**: A static single assignment (SSA) based intermediate representation used by the LLVM compiler infrastructure, which serves as a foundation for advanced program optimization and decompilation [README.md:9-10]() [README.md:49-50]().
* **MLIR (Multi-Level Intermediate Representation)**: An extensible compiler infrastructure subproject that facilitates the design and integration of multiple hierarchical IR levels within a single compiler toolchain.
* **ESIL (Evaluation Simulation Intermediate Language)**: Radare2’s register-transfer language used to emulate CPU instruction semantics for symbolic execution and emulation [README.md:41-42](). Used by esilsolve [README.md:41-42]().
* **RREIL / REIL (Reduced Register Transfer Language)**: Low-level intermediate representations that break complex machine instructions down into a small set of primitive operations (e.g., load, store, arithmetic, jumps) [README.md:13-14]() [README.md:19-20](). Utilized by Bindead [README.md:19-20]() and BARF [README.md:13-14]().
* **Sleigh**: Ghidra’s domain-specific specification language used to describe processor architectures, instruction decoding, and semantics.
* **Static Rewriting**: The process of modifying compiled binaries directly (adding, removing, or altering instructions and data sections) without executing them [README.md:47-48](). Facilitated by GTIRB [README.md:47-48]().

```mermaid
graph TD
    Lifters["Lifters: ANVILL & BARF"] --> IRTransform["IR Conversion"]
    IRTransform --> LLVMIR["LLVM Bitcode: haybale"]
    IRTransform --> BinaryIR["GTIRB IR Format"]
    IRTransform --> LowIR["RREIL/REIL: Bindead"]
    
    Lifters --> CodeANVILL["README.md:9-10"]
    LLVMIR --> CodeHaybale["README.md:49-50"]
    BinaryIR --> CodeGTIRB["README.md:47-48"]
    LowIR --> CodeBindead["README.md:19-20"]
```
*Sources: [README.md:9-10](), [README.md:13-14](), [README.md:19-20](), [README.md:47-48](), [README.md:49-50]()*

---

## 7.3. Static Analysis and Verification Concepts

* **Taint Analysis**: A static or dynamic analysis technique that tracks the flow of untrusted or "tainted" input data through program variables, memory regions, and registers to identify security vulnerabilities [README.md:17-18](). Implemented in BinCAT [README.md:17-18]().
* **Abstract Interpretation**: A sound theory of semantic approximation of computer programs, enabling static analysis tools to deduce program properties (such as value ranges and invariants) without executing the program [README.md:19-20]() [README.md:57-58](). Used in Bindead [README.md:19-20]() and Jakstab [README.md:57-58]().
* **SMT Solver (Satisfiability Modulo Theories)**: Automated mathematical reasoning engines used to determine whether a system of logical formulas is satisfiable over various background theories (e.g., linear arithmetic, bit-vectors) [README.md:13-14]() [README.md:43-44](). Integrated into BARF [README.md:13-14]() and Falcon [README.md:43-44]().
* **Symbolic Constraints**: Mathematical conditions placed on symbolic variables during symbolic execution to represent branching conditions or program boundaries [README.md:43-44]().
* **CFG (Control Flow Graph)**: A directed graph representation of all paths that might be traversed through a program during its execution, essential for basic block analysis and decompilation [README.md:57-58](). Recovered reliably by Jakstab [README.md:57-58]().

```mermaid
graph TD
    StaticAnalysis["Static Analysis Domain"] --> Taint["Taint Analysis: BinCAT"]
    StaticAnalysis --> AbsInt["Abstract Interpretation: Bindead & Jakstab"]
    StaticAnalysis --> SMT["SMT Solvers: BARF & Falcon"]
    StaticAnalysis --> CFG["CFG Recovery: Jakstab"]
    
    Taint --> CodeBinCAT["README.md:17-18"]
    AbsInt --> CodeJakstab["README.md:57-58"]
    SMT --> CodeFalcon["README.md:43-44"]
    CFG --> CodeJakstabCFG["README.md:57-58"]
```
*Sources: [README.md:13-14](), [README.md:17-18](), [README.md:19-20](), [README.md:43-44](), [README.md:57-58]()*

---

## 7.4. Ecosystem Interfaces and Extensions

* **Ghidra**: A popular open-source reverse engineering suite developed by the NSA, featuring a rich GUI, decompilers, and architecture plugins written using Sleigh.
* **Radare2**: A portable, modular reverse engineering framework featuring a command-line interface, hex editor, disassembler, and emulation engine via ESIL [README.md:41-42](). Extended by Cutter [README.md:27-28]() and esilsolve [README.md:41-42]().
* **IDA Plugin**: External software modules integrated into IDA Pro to extend its native disassembly, type reconstruction, and static analysis capabilities [README.md:17-18](). Exemplified by BinCAT [README.md:17-18]().

```mermaid
graph TD
    Ecosystem["Ecosystem & GUI Tools"] --> Radare2["Radare2 Core Engine"]
    Radare2 --> CutterGUI["Cutter Qt/C++ GUI"]
    Radare2 --> EsilSolveLib["esilsolve Framework"]
    Ecosystem --> IDAPlugin["IDA Pro Integration"]
    IDAPlugin --> BinCATPlugin["BinCAT Toolkit"]
    
    Radare2 --> CodeRadare["README.md:41-42"]
    CutterGUI --> CodeCutter["README.md:27-28"]
    EsilSolveLib --> CodeEsilsolve["README.md:41-42"]
    BinCATPlugin --> CodeBinCAT["README.md:17-18"]
```
*Sources: [README.md:17-18](), [README.md:27-28](), [README.md:41-42]()*