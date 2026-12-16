<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · extra page Analysis Frameworks · fetched 2026-11-16 -->

# Analysis Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the general-purpose binary analysis and instrumentation frameworks catalogued in the Tools section of the `awesome-executable-packing` repository. These frameworks provide foundational capabilities — instrumentation, parsing, disassembly, symbolic execution, and pattern matching — that researchers use to build or extend packing detection and unpacking workflows.

For tools specifically oriented toward detecting packer signatures, see [Detection and Identification Tools](#1.5.1). For tools focused on unpacking or deobfuscating packed binaries, see [Unpacking Tools](#1.5.2). For YARA documentation and background references, see [Documentation Resources](#1.2.1).

---

## Role in the Packing Analysis Ecosystem

Analysis frameworks sit below detection and unpacking tools in the dependency stack. They supply the APIs, binary representations, and execution environments that specialized tools are built upon.

**Diagram: How Analysis Frameworks Fit into the Packing Workflow**

```mermaid
flowchart TD
    PE["Packed Executable\n(PE, ELF, Mach-O)"]

    subgraph "Analysis Frameworks (this page)"
        direction TB
        FMT["Executable Format Libraries\n(LIEF, pefile, PortEx, Capstone, Binutils)"]
        DBI["Dynamic Binary Instrumentation\n(DynamoRIO, Pin, PANDA)"]
        BAP["Binary Analysis Platforms\n(Angr, BitBlaze, Triton)"]
        RULE["Pattern Matching\n(YARA, yarGen)"]
        ENT["Entropy Analysis\n(Bintropy)"]
    end

    subgraph "Built on Top"
        direction TB
        DET["Detection Tools\n(DIE, PEiD, PyPackerDetect)\nsee page 1.5.1"]
        UNP["Unpacking Tools\n(Unipacker, MalUnpack)\nsee page 1.5.2"]
    end

    PE --> FMT
    PE --> DBI
    PE --> BAP
    PE --> RULE
    PE --> ENT

    FMT --> DET
    FMT --> UNP
    DBI --> UNP
    BAP --> UNP
    RULE --> DET
    ENT --> DET
```

Sources: [README.md:714-834]()

---

## Framework Categories

The tools covered here fall into six functional categories:

| Category | Tools |
|---|---|
| Dynamic Binary Instrumentation (DBI) | DynamoRIO, Pin, PANDA |
| Binary Analysis Platforms | Angr, BitBlaze, Triton |
| Executable Format Libraries | LIEF, pefile, Capstone, Binutils, PortEx |
| Decompilation | RetDec, Reko |
| Rule / Signature Frameworks | YARA, yarGen |
| Entropy / Static Pre-analysis | Bintropy |

Sources: [README.md:717-833]()

---

## Dynamic Binary Instrumentation (DBI) Frameworks

DBI frameworks intercept and transform instructions at runtime without modifying the binary on disk. They are foundational to generic unpacking and anti-debug bypass research because they can monitor memory writes, code execution, and API calls during a packer's decompression stub.

**Diagram: DBI Framework Usage in Unpacking**

```mermaid
sequenceDiagram
    participant Packer as "Packer Stub"
    participant DBI as "DBI Framework\n(DynamoRIO / Pin / PANDA)"
    participant CB as "Analysis Callback\n(user-defined)"
    participant MEM as "Process Memory"

    Packer->>DBI: "executes basic block"
    DBI->>CB: "fires instrumentation callback"
    CB->>MEM: "inspect / log writes"
    CB->>DBI: "continue or modify"
    DBI->>Packer: "resumes execution"
    Packer->>MEM: "writes unpacked code"
    CB->>MEM: "detect OEP transition"
```

Sources: [README.md:741](), [README.md:795](), [README.md:775]()

### DynamoRIO

[README.md:741]()

- **Homepage**: `dynamorio.org`
- **Description**: Runtime code manipulation system that intercepts and transforms a running program's code stream at the basic-block level.
- **Packing relevance**: Used to build generic unpackers by inserting callbacks on memory writes and execution of newly-written code regions. Referenced directly in research on dynamic binary instrumentation for deobfuscation and unpacking (see [Scientific Research](#1.2.2)).

### Pin

[README.md:795]()

- **Homepage**: Intel `pin` tool
- **Description**: Dynamic binary instrumentation framework for IA-32, x86-64 and MIC ISAs. Programs written with the Pin API are called *Pintool*s.
- **Packing relevance**: The tool **PINdemonium** ([README.md:796]()) is built directly on Pin. The DBI-based generic unpacker *PinDemonium* is documented in the literature ([README.md:100]()). Pintools can monitor taint, track memory, and dump unpacked code regions.

### PANDA

[README.md:775]()

- **GitHub**: `panda-re/panda`
- **Full name**: Platform for Architecture-Neutral Dynamic Analysis
- **Description**: Whole-system emulation framework built on QEMU supporting plugins for cross-architecture dynamic analysis.
- **Packing relevance**: Packer-complexity analysis in PANDA is covered in the scientific literature ([README.md:358]()). The companion tool **PANDI** ([README.md:776]()) is a dynamic packing detection solution built directly on top of PANDA.

---

## Binary Analysis Platforms

These platforms combine static analysis, symbolic execution, and emulation into integrated frameworks suited for deep reasoning about binary behavior.

**Diagram: Binary Analysis Platform Feature Map**

```mermaid
graph LR
    subgraph "Angr (angr/angr)"
        A1["Project"]
        A2["SimulationManager"]
        A3["symbolic execution"]
        A4["CFG recovery"]
        A1 --> A2
        A1 --> A4
        A2 --> A3
    end

    subgraph "BitBlaze (bitblaze.cs.berkeley.edu)"
        B1["TEMU\n(dynamic component)"]
        B2["Vine\n(static component)"]
        B3["concrete + symbolic execution"]
        B4["whole-system emulation"]
        B1 --> B3
        B1 --> B4
        B2 --> B3
    end

    subgraph "Triton (jonathansalwan/Triton)"
        T1["TritonContext"]
        T2["symbolic execution"]
        T3["taint analysis"]
        T4["SMT solving"]
        T1 --> T2
        T1 --> T3
        T2 --> T4
    end
```

Sources: [README.md:717](), [README.md:726](), [README.md:821]()

### Angr

[README.md:717]()

- **GitHub**: `angr/angr`
- **Description**: Platform-agnostic binary analysis framework. Key Python classes include `angr.Project` (loads a binary), `angr.SimulationManager` (manages symbolic execution states), and CFG analysis components.
- **Packing relevance**: Used for symbolic deobfuscation of virtualized packed binaries. The documentation resource *Learn symbolic execution and angr* ([README.md:72]()) provides a practical entry point. Research on symbolic execution of obfuscated code ([README.md:425]()) and deobfuscation of virtualized code ([README.md:424]()) rely on frameworks like Angr.

### BitBlaze

[README.md:726]()

- **Homepage**: `bitblaze.cs.berkeley.edu`
- **Description**: Binary analysis platform combining static analysis (Vine component), dynamic analysis (TEMU component, built on QEMU), mixed concrete/symbolic execution, and whole-system emulation.
- **Packing relevance**: **Renovo** ([README.md:809]()), a packing detection tool, is built directly on TEMU (BitBlaze's dynamic component). The original BitBlaze paper ([README.md:167]()) describes its application to security problems including unpacking.

### Triton

[README.md:821]()

- **GitHub**: `jonathansalwan/Triton`
- **Description**: Dynamic binary analysis library providing symbolic execution, taint analysis, and AST representation of instructions. The primary entry point is the `TritonContext` class.
- **Packing relevance**: Triton underpins research on dynamic binary analysis and obfuscated code ([README.md:58]()) and supports building custom deobfuscators and OEP detectors.

---

## Executable Format Libraries

These libraries parse, modify, and serialize executable file formats. They are the most common dependency for packing detection tools, as understanding PE/ELF headers is a prerequisite for any structural analysis.

| Library | Language | Formats | Key Entry Point |
|---|---|---|---|
| LIEF | Python / C++ | PE, ELF, Mach-O, DEX | `lief.parse()` |
| pefile | Python | PE | `pefile.PE(path)` |
| PortEx | Java | PE | `PEData` class |
| Capstone | Python / C | All (disassembly) | `capstone.Cs(arch, mode)` |
| Binutils | C (CLI) | ELF, PE, others | `readelf`, `objdump` |

Sources: [README.md:725](), [README.md:728](), [README.md:756](), [README.md:784](), [README.md:798]()

### LIEF

[README.md:756]()

- **GitHub**: `lief-project/LIEF`
- **Full name**: Library to Instrument Executable Formats
- **Description**: Cross-platform Python/C++ library for parsing, modifying, and rebuilding PE, ELF, Mach-O, and DEX binaries. The LIEF presentation ([README.md:73]()) documents its design.
- **Packing relevance**: LIEF enables programmatic modification of section headers, entry points, and import tables — operations central to packing and unpacking workflows. The Packing-Box project ([README.md:774]()) uses LIEF as a core dependency.

### pefile

[README.md:784]()

- **GitHub**: `erocarrera/pefile`
- **Description**: Multi-platform Python module to parse PE files. The `pefile.PE` class exposes headers, sections, imports, and exports as Python objects.
- **Packing relevance**: The most common library in Python-based packing detection scripts. Tools like **PyPackerDetect** ([README.md:801-802]()) and **PEiD (CLI)** ([README.md:787]()) use it to read PE structural features.

### Capstone

[README.md:728]()

- **Homepage**: `capstone-engine.org`
- **Description**: Lightweight multi-platform, multi-architecture disassembly framework. The Python binding exposes `capstone.Cs(arch, mode)` as the primary disassembly object.
- **Packing relevance**: Used to disassemble entry-point code regions for signature generation and heuristic detection of packer stubs.

### Binutils

[README.md:725]()

- **Homepage**: GNU `binutils`
- **Description**: Collection of binary tools for Linux, notably `readelf` (ELF structure inspection), `objdump` (disassembly), and `nm` (symbol listing).
- **Packing relevance**: `readelf` and `objdump` are standard tools for inspecting ELF section headers, which are commonly anomalous in packed ELF binaries.

### PortEx

[README.md:798]()

- **GitHub**: `katjahahn/PortEx`
- **Description**: Java library for static malware analysis of PE files with emphasis on malformed PE robustness and anomaly detection.
- **Packing relevance**: Handles anomalously-structured PE files that crash less defensive parsers — a common characteristic of heavily-obfuscated packed executables.

---

## Decompilation Frameworks

Decompilers recover high-level representations of binary code. In the context of packing research, they are used to analyze unpacked binaries and to study the inner logic of packer stubs.

### RetDec

[README.md:811]()

- **GitHub**: `avast/retdec`
- **Description**: Retargetable machine-code decompiler based on LLVM. Supports multiple architectures and executable formats.
- **Packing relevance**: After a binary has been unpacked, RetDec can decompile the recovered code. Its LLVM foundation makes it extensible for custom analysis passes.

### Reko

[README.md:806]()

- **GitHub**: `uxmal/reko`
- **Description**: Free, open-source decompiler for machine code binaries supporting multiple architectures and formats.
- **Packing relevance**: Used in post-unpacking analysis to reconstruct readable code from dumped memory regions.

---

## Rule and Signature Frameworks

**Diagram: YARA + yarGen Workflow**

```mermaid
flowchart LR
    MALWARE["Malware sample set\n(packed binaries)"]
    GOODWARE["Goodware sample set\n(benign binaries)"]
    YARGEN["yarGen.py\n(Neo23x0/yarGen)"]
    RULES["YARA rule file\n(.yar)"]
    YARA["YARA engine\n(virustotal/yara)"]
    TARGET["Target binary"]
    MATCH["Match / No match"]

    MALWARE --> YARGEN
    GOODWARE --> YARGEN
    YARGEN --> RULES
    RULES --> YARA
    TARGET --> YARA
    YARA --> MATCH
```

Sources: [README.md:127](), [README.md:833]()

### YARA

[README.md:127]()

- **Homepage**: `virustotal.github.io/yara`
- **Description**: Pattern-matching engine for malware researchers. Rules describe strings and byte patterns with Boolean conditions. Listed under the Documentation section of the repository.
- **Packing relevance**: PEiD and DIE both use YARA-compatible signature databases to identify packers. PackGenome ([README.md:359]()) automatically generates YARA rules for packer detection. YARA rules can target packer-specific byte sequences in PE/ELF headers or entry-point regions.

### yarGen

[README.md:833]()

- **GitHub**: `Neo23x0/yarGen`
- **Description**: Generator for YARA rules. Extracts strings from malware files and removes strings that also appear in goodware, producing discriminative rule candidates.
- **Packing relevance**: Used to generate packer-specific YARA signatures from sets of packed malware samples. The output `.yar` files can be consumed directly by detection tools such as DIE or PEiD.

---

## Entropy Analysis

### Bintropy

[README.md:723]()

- **GitHub**: `dhondta/bintropy`
- **Description**: CLI and Python library tool that estimates the likelihood that a binary file contains compressed or encrypted bytes, based on section-level and block-level entropy analysis.
- **Packing relevance**: Entropy is a primary heuristic for detecting packed code (see the documentation on entropy ([README.md:60]()) and the survey on packed malware entropy analysis ([README.md:347]())). Bintropy implements block and section entropy profiling. The tool `bintropy` exposes both a CLI and a programmatic Python API.

---

## Dependency Map: Tools Built on These Frameworks

The following diagram maps well-known packing-related tools to the analysis frameworks they depend on or are built upon.

**Diagram: Tool-to-Framework Dependencies**

```mermaid
graph TD
    subgraph "DBI Frameworks"
        DynamoRIO["DynamoRIO"]
        Pin["Pin"]
        PANDA["PANDA\n(panda-re/panda)"]
    end

    subgraph "Binary Analysis Platforms"
        Angr["Angr\n(angr/angr)"]
        BitBlaze["BitBlaze"]
        Triton["Triton\n(jonathansalwan/Triton)"]
    end

    subgraph "Format Libraries"
        LIEF["LIEF\n(lief-project/LIEF)"]
        pefile["pefile\n(erocarrera/pefile)"]
        Capstone["Capstone"]
    end

    subgraph "Rule Frameworks"
        YARA["YARA"]
        yarGen["yarGen\n(Neo23x0/yarGen)"]
    end

    subgraph "Tools Built On Top"
        PINdemonium["PINdemonium\n(Phat3/PINdemonium)"]
        PANDI["PANDI\n(dimitriwauters/PANDI)"]
        Renovo["Renovo"]
        PyPackerDetect["PyPackerDetect\n(dhondta/PyPackerDetect)"]
        PackingBox["Packing-Box\n(dhondta/docker-packing-box)"]
        PEiD_CLI["PEiD CLI\n(dhondta/peid)"]
        PEiD_yara["PEiD yara\n(K-atc/PEiD)"]
    end

    Pin --> PINdemonium
    PANDA --> PANDI
    BitBlaze --> Renovo
    pefile --> PyPackerDetect
    pefile --> PEiD_CLI
    LIEF --> PackingBox
    YARA --> PEiD_yara
    yarGen --> YARA
    Capstone --> PEiD_CLI
```

Sources: [README.md:717-833]()

---

## Summary Table

| Tool | GitHub / Source | Primary Role | Formats | Integration Point |
|---|---|---|---|---|
| Angr | `angr/angr` | Symbolic execution, CFG | All | `angr.Project` |
| BitBlaze | `bitblaze.cs.berkeley.edu` | Static + dynamic + symbolic | PE, ELF | TEMU (dynamic), Vine (static) |
| Triton | `jonathansalwan/Triton` | DBA, taint, symbolic | x86/x64 | `TritonContext` |
| DynamoRIO | `dynamorio.org` | DBI, code transformation | All (runtime) | DynamoRIO client API |
| Pin | Intel `pin` | DBI, Pintool API | IA-32, x86-64 | `PIN_AddInstrumentationFunction` |
| PANDA | `panda-re/panda` | Whole-system DBA | Multi-arch | PANDA plugin API |
| LIEF | `lief-project/LIEF` | Format parse/modify | PE, ELF, Mach-O, DEX | `lief.parse()` |
| pefile | `erocarrera/pefile` | PE parsing | PE | `pefile.PE(path)` |
| Capstone | `capstone-engine.org` | Disassembly | Multi-arch | `capstone.Cs(arch, mode)` |
| Binutils | GNU `binutils` | Binary inspection (CLI) | ELF, PE | `readelf`, `objdump` |
| PortEx | `katjahahn/PortEx` | Malformed PE analysis | PE | `PEData` |
| RetDec | `avast/retdec` | Decompilation | Multi | CLI / LLVM passes |
| Reko | `uxmal/reko` | Decompilation | Multi | CLI / GUI |
| YARA | `virustotal/yara` | Pattern matching | Any | `.yar` rule files |
| yarGen | `Neo23x0/yarGen` | YARA rule generation | Any | `yarGen.py` CLI |
| Bintropy | `dhondta/bintropy` | Entropy analysis | PE, ELF | `bintropy` CLI / Python API |

Sources: [README.md:717](), [README.md:721](), [README.md:723](), [README.md:725](), [README.md:726](), [README.md:728](), [README.md:741](), [README.md:756](), [README.md:775](), [README.md:784](), [README.md:795](), [README.md:798](), [README.md:806](), [README.md:811](), [README.md:821](), [README.md:833](), [README.md:127]()

---

