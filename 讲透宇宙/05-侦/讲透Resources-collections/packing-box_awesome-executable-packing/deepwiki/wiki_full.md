# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the purpose, scope, and organization of the `packing-box/awesome-executable-packing` repository. It serves as the entry point for the entire wiki. For terminology and concept definitions used throughout (OEP, static analysis, obfuscation, executable formats), see [Executable Packing Concepts](#1.1).

---

## What This Repository Is

`awesome-executable-packing` is a curated reference list of resources related to executable packing and its detection. It follows the [Awesome List](https://awesome.re) convention: a single `README.md` file containing categorized, alphabetically-sorted entries, each consisting of a name, a homepage link, and a short description.

The list covers resources for the following executable formats: PE (Portable Executable), ELF (Executable and Linkable Format), Mach-O, a.out, COFF, MZ/DOS, and COM. Resources span academic papers, format specifications, labeled datasets, historical and modern packers, and analysis tools.

Sources: [README.md:1-26]()

---

## Repository File Structure

**Diagram: Repository File Layout**

```mermaid
graph TD
    root["packing-box/awesome-executable-packing"]
    root --> README["README.md\n(primary content: curated resource list)"]
    root --> CONTRIBUTING["CONTRIBUTING.md\n(contribution rules)"]
    root --> LICENSE["LICENSE\n(CC0 1.0 Universal)"]
    root --> COC["CODE-OF-CONDUCT.md\n(community standards)"]
    root --> GITIGNORE[".gitignore\n(excludes make.sh)"]
    CONTRIBUTING -- "references" --> COC
    CONTRIBUTING -- "references" --> LICENSE
```

The repository contains only five tracked files. All curated content lives in `README.md`. Contribution rules are in `CONTRIBUTING.md`. The license is CC0 1.0, meaning the content is dedicated to the public domain. For details on contribution workflow, see [Contributing](#2). For the license terms, see [License](#3).

Sources: [README.md:839-843](), [CONTRIBUTING.md:1-63](), [LICENSE:1-121]()

---

## README.md Section Structure

`README.md` is organized into four top-level sections, each serving a distinct audience need:

| Section | README Anchor | Purpose |
|---|---|---|
| `:books: Literature` | `#books-literature` | Papers, specs, blog posts, and manuals |
| `:bookmark_tabs: Datasets` | `#bookmark_tabs-datasets` | Labeled malware and packer sample collections |
| `:package: Packers` | `#package-packers` | Catalog of packing tools, grouped by era |
| `:wrench: Tools` | `#wrench-tools` | Detection, unpacking, and analysis tools |

Sources: [README.md:15-26]()

**Diagram: README.md Content Hierarchy (mapping section titles to README anchors)**

```mermaid
graph TD
    README["README.md"]
    README --> LIT["#books-literature"]
    README --> DATA["#bookmark_tabs-datasets"]
    README --> PACK["#package-packers"]
    README --> TOOLS["#wrench-tools"]

    LIT --> DOC["#documentation\n(format specs, anti-debug refs, blog posts)"]
    LIT --> SCI["#scientific-research\n(academic papers, star-ranked)"]

    PACK --> PA["#after-2010\n(UPX, VMProtect, Themida, ASPack ...)"]
    PACK --> PB["#between-2000-and-2010\n(FSG, PECompact, ACProtect, BurnEye ...)"]
    PACK --> PC["#before-2000\n(LzExe, PKlite, WWPack ...)"]

    TOOLS --> T_ALL["(single flat list:\ndetection, unpacking,\nanalysis, rule-based tools)"]
```

Sources: [README.md:15-26](), [README.md:29-128](), [README.md:131-458](), [README.md:464-502](), [README.md:508-709](), [README.md:714-834]()

---

## The Four Sections at a Glance

### Literature

The Literature section ([README.md:29-458]()) is split into two subsections:

- **Documentation** — format specifications (PE, ELF, Mach-O, a.out, COFF, MZ, COM), anti-debug references, blog posts, and tool documentation. Entries use emoji icons to indicate resource type: `:earth_americas:` for web pages, `:clipboard:` for specifications, `:green_book:` for books, etc.
- **Scientific Research** — academic papers and conference proceedings. Entries include a publication date and a `:star:` ranking that indicates assessed importance or influence.

For full coverage, see [Literature](#1.2), [Documentation Resources](#1.2.1), and [Scientific Research](#1.2.2).

### Datasets

The Datasets section ([README.md:464-502]()) catalogs over 30 resources including:
- Labeled PE/ELF malware corpora (e.g., `BODMAS`, `Ember`, `SOREL-20M`, `MaleX`)
- Packer-specific sample collections (e.g., `PackingData`, `Dataset of Packed ELF`, `Dataset of Packed PE`)
- General malware repositories (e.g., `MalShare`, `VirusTotal`, `VX Underground`)

For the full list with descriptions, see [Datasets](#1.3).

### Packers

The Packers section ([README.md:508-709]()) catalogs packing tools organized into three eras:

| Era | Subsection Anchor | Example Entries |
|---|---|---|
| After 2010 | `#after-2010` | `UPX`, `VMProtect`, `Themida`, `ASPack`, `Code Virtualizer`, `MPRESS` |
| Between 2000 and 2010 | `#between-2000-and-2010` | `ACProtect`, `BurnEye`, `FSG`, `PECompact`, `NSPack` |
| Before 2000 | `#before-2000` | `LzExe`, `PKlite`, `WWPack`, `32Lite`, `AVPack` |

For per-era detail, see [Modern Packers (After 2010)](#1.4.1), [Intermediate Packers (2000–2010)](#1.4.2), and [Historical Packers (Before 2000)](#1.4.3). For the era classification rationale, see [Packers](#1.4).

### Tools

The Tools section ([README.md:714-834]()) is a single flat alphabetical list covering:
- **Detection / identification**: `PEiD`, `Detect It Easy (DIE)`, `APKiD`, `PyPackerDetect`, `Capa`, `REMINDer`
- **Unpacking**: `Unipacker`, `MalUnpack`, `de4dot`, `OmniUnpack`, `EtherUnpack`
- **Binary analysis frameworks**: `angr`, `DynamoRIO`, `LIEF`, `Triton`, `Pin`, `BitBlaze`
- **Rule-based tools**: `YARA` (referenced), `yarGen`
- **Miscellaneous utilities**: `Bintropy`, `Packing-Box`, `pefile`, `DSFF`

For detailed breakdowns, see [Detection and Identification Tools](#1.5.1), [Unpacking Tools](#1.5.2), and [Analysis Frameworks](#1.5.3).

---

## Conceptual Ecosystem

**Diagram: How Repository Sections Relate to the Packing Lifecycle**

```mermaid
flowchart LR
    EXE["Original Executable\n(PE, ELF, Mach-O, a.out, COM, MZ)"]

    subgraph PACKERS_SECTION ["#package-packers (README.md)"]
        direction TB
        BUNDLE["bundling"]
        COMPRESS["compression"]
        ENCODE["encoding / encryption"]
        MUTATE["mutation / oligomorphism"]
        PROTECT["protection (anti-debug, anti-tamper)"]
        VIRT["virtualization"]
    end

    EXE --> PACKERS_SECTION
    PACKERS_SECTION --> PACKED["Packed Executable"]

    subgraph TOOLS_SECTION ["#wrench-tools (README.md)"]
        direction TB
        STATIC_T["Static analysis\n(PEiD, DIE, Capa, Bintropy)"]
        DYNAMIC_T["Dynamic analysis\n(DynamoRIO, Pin, PANDA, Unipacker)"]
    end

    subgraph DATASETS_SECTION ["#bookmark_tabs-datasets (README.md)"]
        DS["BODMAS, Ember, SOREL-20M,\nPackingData, Dataset of Packed ELF"]
    end

    subgraph LIT_SECTION ["#books-literature (README.md)"]
        PAPERS["Scientific Research\n(detection, unpacking, adversarial ML)"]
        DOCS["Documentation\n(format specs, anti-debug refs)"]
    end

    PACKED --> TOOLS_SECTION
    DATASETS_SECTION --> TOOLS_SECTION
    LIT_SECTION --> TOOLS_SECTION

    TOOLS_SECTION --> DETECT["Packer detection\n(is it packed? which packer?)"]
    TOOLS_SECTION --> UNPACK["Unpacking\n(recover original, find OEP)"]
```

Sources: [README.md:5-12](), [README.md:15-26]()

---

## Entry Format

Every entry in `README.md` follows a consistent format:

```
- [Item Name](homepage-url) - Short description of what it is or does.
```

For Literature entries, an emoji prefix indicates resource type (`:newspaper:` = journal article, `:notebook:` = conference paper, `:mortar_board:` = thesis, `:earth_americas:` = web page, etc.) and a date suffix is added for Scientific Research entries. Star ratings (`:star:`, `:star2:`) indicate research importance.

For the complete contribution rules governing this format, see [Contributing](#2).

Sources: [README.md:34-127](), [README.md:133-458](), [README.md:466-502](), [README.md:512-598](), [README.md:716-833](), [CONTRIBUTING.md:40-48]()

---

## Child Pages

| Wiki Page | Covers |
|---|---|
| [Executable Packing Concepts](#1.1) | Definitions: packing operations, formats, OEP, YARA, static vs. dynamic analysis |
| [Literature](#1.2) | Overview of the Literature section structure |
| [Documentation Resources](#1.2.1) | Format specs, anti-debug references, tool docs |
| [Scientific Research](#1.2.2) | Academic papers, star ranking system, research themes |
| [Datasets](#1.3) | All catalogued datasets with descriptions |
| [Packers](#1.4) | Era classification scheme for packers |
| [Modern Packers (After 2010)](#1.4.1) | Packers from `#after-2010` subsection |
| [Intermediate Packers (2000–2010)](#1.4.2) | Packers from `#between-2000-and-2010` subsection |
| [Historical Packers (Before 2000)](#1.4.3) | Packers from `#before-2000` subsection |
| [Tools](#1.5) | Overview of the Tools section categories |
| [Detection and Identification Tools](#1.5.1) | `PEiD`, `DIE`, `APKiD`, `Capa`, `REMINDer`, etc. |
| [Unpacking Tools](#1.5.2) | `Unipacker`, `MalUnpack`, `de4dot`, etc. |
| [Analysis Frameworks](#1.5.3) | `angr`, `DynamoRIO`, `LIEF`, `YARA`, etc. |
| [Contributing](#2) | PR format, commit conventions, alphabetical ordering |
| [License](#3) | CC0 1.0 Universal — public domain dedication |

---

# Page: Executable Packing Concepts

# Executable Packing Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page defines foundational concepts used throughout this wiki: what executable packing is, the operations it encompasses, the binary formats it applies to, and the key terminology used across the literature, datasets, packers, and tools sections.

For the curated documentation and academic papers that expand on these concepts, see [Literature (1.2)](). For tools that detect or reverse packing, see [Tools (1.5)](). For the packers themselves, see [Packers (1.4)]().

---

## What Is Executable Packing?

From [README.md:5]():

> *Packing* is the action of modifying an executable in a way that does not modify its purpose.

A packed executable behaves identically to the original when run, but its stored binary form has been transformed. The transformation may serve multiple goals: reducing file size, concealing code from static analysis, adding copy-protection, or evading antivirus scanning.

---

## Core Packing Operations

[README.md:6-12]() defines seven operations, which packers apply individually or in combination:

| Operation | Definition | Typical Goal |
|---|---|---|
| `bundling` | Makes a single executable from multiple files | Distribution convenience |
| `compression` | Compresses the executable to reduce its original size | Size reduction |
| `encoding` | Obfuscates the executable by encoding it | Concealment |
| `encryption` | Obfuscates the executable by encrypting it | Concealment / protection |
| `mutation` | Alters the executable's code to use a modified instruction set and architecture (e.g. oligomorphism) | Signature evasion |
| `protection` | Makes reversing harder using anti-debugging, anti-tampering, or similar tricks | Anti-analysis |
| `virtualization` | Embeds a virtual machine to virtualize executable instructions | Deep obfuscation |

Many commercial and malicious packers combine several of these. For example, `Themida` applies both encryption and virtualization [README.md:589](), and `VMProtect` translates native instructions to a proprietary virtual instruction set [README.md:592]().

**Diagram: Packing Operations and Representative Packers**

```mermaid
graph TD
    P["Packing Operation\n(README.md lines 6-12)"]
    P --> B["bundling\n(EXE Bundle, BoxedApp Packer)"]
    P --> C["compression\n(UPX, FSG, MPRESS, LzExe, PKlite)"]
    P --> E["encoding\n(xorPacker, hXOR-Packer)"]
    P --> EN["encryption\n(ELFCrypt, Hyperion, Yoda Crypter)"]
    P --> M["mutation\n(oligomorphism, metamorphism)"]
    P --> PR["protection\n(Themida, ASProtect 32/64, Enigma Protector)"]
    P --> V["virtualization\n(VMProtect, Code Virtualizer, Themida)"]
```

Sources: [README.md:5-12](), [README.md:519-598](), [README.md:602-644]()

---

## Executable Formats Covered

The repository covers resources, packers, and tools across all major binary executable formats. Each format has dedicated documentation entries in the Literature section.

| Format | Full Name | Platform | Key Documentation in README |
|---|---|---|---|
| `PE` | Portable Executable | Windows | `PE format - Win32 apps`, `Portable executable (PE)` |
| `ELF` | Executable and Linkable Format | Linux / Unix | `Executable and linkable format (ELF)`, ELF specification |
| `Mach-O` | Mach Object | macOS / iOS | `Mach-O file format reference`, `Mach-O internals` |
| `a.out` | Assembler Output | Early Unix / BSD | `a.out (FreeBSD manual pages)`, `A.out binary format` |
| `COFF` | Common Object File Format | Windows (pre-PE) | `Common object file format (COFF)` |
| `MZ` | Mark Zbikowski (DOS EXE) | DOS | `MZ disk operating system (DOS)` |
| `COM` | Command (flat binary) | DOS | `COM binary format` |

**Diagram: Executable Format Lineage and Platform Coverage**

```mermaid
graph LR
    subgraph "Windows"
        COM["COM\n(flat DOS binary)"]
        MZ["MZ\n(DOS .exe)"]
        COFF["COFF\n(Common Object File Format)"]
        PE["PE\n(Portable Executable)"]
        COM -- "co-existed with" --> MZ
        MZ -- "precursor to" --> PE
        COFF -- "incorporated into" --> PE
    end
    subgraph "Unix / Linux"
        AOUT["a.out\n(Assembler Output)"]
        ELF["ELF\n(Executable and Linkable Format)"]
        AOUT -- "replaced by" --> ELF
    end
    subgraph "Apple"
        MACHO["Mach-O\n(Mach Object)"]
    end
```

Sources: [README.md:34-35](), [README.md:50-52](), [README.md:59-63](), [README.md:74-77](), [README.md:81](), [README.md:84](), [README.md:99-101]()

---

## Key Terminology

### OEP — Original Entry Point

The **OEP** (Original Entry Point) is the memory address at which the unpacked original code begins execution. When a packer wraps an executable, it redirects the binary's entry point to a *stub* that decompresses or decrypts the payload at runtime. After the stub completes, control transfers to the OEP.

OEP detection is central to generic unpacking:

- `OEPdet` ([README.md:766]()) — automated OEP detector
- `GUnpacker` ([README.md:750]()) — performs OEP positioning and memory dump
- `OllyDbg OEP finder scripts` ([README.md:86]()) — manual OEP scripting
- Research: "Generic unpacking method based on detecting original entry point" ([README.md:274]()), "An original entry point detection method with candidate-sorting" ([README.md:345]()), "Original entry point detection based on graph similarity" ([README.md:344]())

**Diagram: OEP in the Pack / Unpack Lifecycle**

```mermaid
sequenceDiagram
    participant OrigExe as "Original Executable (OEP)"
    participant Packer as "Packer (e.g. UPX, Themida)"
    participant PackedExe as "Packed Executable (modified EP)"
    participant Stub as "Unpack Stub (runtime)"
    participant Memory as "Restored Code in Memory (OEP)"
    participant UnpackTool as "Unpacker (e.g. Unipacker, MalUnpack)"

    OrigExe->>Packer: apply packing operation
    Packer->>PackedExe: write stub + redirect entry point
    PackedExe->>Stub: execute at modified EP
    Stub->>Memory: decompress / decrypt to OEP
    Memory->>Memory: resume execution from OEP
    UnpackTool->>Memory: detect OEP, dump restored binary
```

Sources: [README.md:86](), [README.md:274](), [README.md:344-345](), [README.md:750](), [README.md:760](), [README.md:766](), [README.md:823]()

---

### Static Analysis

**Static analysis** examines an executable without running it. It inspects raw bytes, headers, section names, entropy values, import tables, strings, and structural metadata.

In the packing context, static analysis is used to:
- Detect whether a file is packed (high entropy, unusual section names, absent imports)
- Identify the packer used, via signatures or heuristics
- Extract features for machine learning classifiers

Representative static analysis tools listed in the repository:

| Tool | Mechanism |
|---|---|
| `PEiD` | Signature-based packer identification |
| `DIE` (Detect It Easy) | Signature + heuristic detection |
| `Bintropy` | Entropy-based packing likelihood estimation |
| `REMINDer` | Entry-point section entropy + WRITE attribute |
| `Capa` | Capability identification in PE / ELF / .NET |
| `Manalyze` | Plugin-based static PE analysis |

Known limitation: static analysis is fundamentally blind to a packed executable's real code; the payload is only visible after the stub runs at runtime. The paper "Limits of static analysis for malware detection" ([README.md:295]()) documents this constraint.

Sources: [README.md:295](), [README.md:723](), [README.md:727](), [README.md:739](), [README.md:761](), [README.md:786-788](), [README.md:801-803](), [README.md:807]()

---

### Dynamic Analysis

**Dynamic analysis** executes the binary in a controlled environment (sandbox, emulator, debugger, or instrumentation framework) and observes runtime behavior: memory writes, API calls, control-flow, and newly written code regions.

In the packing context, dynamic analysis enables:
- Recovery of the unpacked payload from memory after the stub executes
- Monitoring of anti-debug and anti-instrumentation behavior
- Generic unpacking without knowing which packer was used

Representative dynamic analysis tools listed in the repository:

| Tool | Approach |
|---|---|
| `Unipacker` | Emulation-based generic unpacking for Windows binaries |
| `MalUnpack` | Dynamic unpacking based on PE-sieve memory scanning |
| `DynamoRIO` | Runtime code manipulation and instrumentation framework |
| `Pin` | Dynamic binary instrumentation (Intel IA-32 / x86-64) |
| `PANDA` | Platform-neutral dynamic analysis; basis for `PANDI` |
| `Angr` | Binary analysis platform including symbolic execution |
| `Triton` | Dynamic binary analysis library |

Sources: [README.md:717](), [README.md:741](), [README.md:760](), [README.md:775-776](), [README.md:795-796](), [README.md:821](), [README.md:823]()

---

### Static vs. Dynamic Analysis — Comparison

| Dimension | Static Analysis | Dynamic Analysis |
|---|---|---|
| Execution required | No | Yes |
| Visibility into packed code | Limited (payload is encrypted/compressed) | Full (payload is decompressed at runtime) |
| Speed | Fast | Slower |
| Risk | None | Requires sandboxing / isolation |
| Evasion risk | Entropy, signature modification | Anti-debug, anti-emulation tricks |
| Example tools | `PEiD`, `DIE`, `Bintropy`, `Capa` | `Unipacker`, `PANDA`, `Pin`, `DynamoRIO` |

---

### Obfuscation

**Obfuscation** is the deliberate transformation of code or data to hinder understanding or analysis, without altering functional behavior. In the repository's classification, obfuscation encompasses `encoding`, `encryption`, `mutation`, and `virtualization` from the packing operations table.

Specific obfuscation forms:

- **Encoding** — reversible transformation (e.g. XOR, Base64) applied to code or data sections. Example: `xorPacker`, `hXOR-Packer`, `ELFCrypt` (RC4).
- **Encryption** — cryptographic cipher applied to the payload. Example: `Hyperion` (AES), `Yoda Crypter` (polymorphic encryption).
- **Polymorphism** — the decryption stub itself is regenerated each packing, so the binary's surface changes while the payload stays the same.
- **Metamorphism** — the code is rewritten structurally each run, making pattern-based detection unreliable.
- **Virtualization obfuscation** — original native instructions are translated to a proprietary virtual instruction set executed by a bundled VM interpreter. Used by `VMProtect` [README.md:592](), `Themida` [README.md:589](), and `Code Virtualizer` [README.md:530]().

MITRE ATT&CK classifies software packing as technique `T1027.002` (enterprise) and `T1406.002` (mobile) [README.md:82-83]().

Sources: [README.md:8-12](), [README.md:82-83](), [README.md:530](), [README.md:541-543](), [README.md:552](), [README.md:589](), [README.md:592](), [README.md:643]()

---

### YARA Rules

**YARA** is a pattern-matching engine designed to identify and classify files. A YARA rule defines a combination of byte strings, text patterns, and boolean conditions that a file must satisfy.

In the packing context, YARA rules serve as packer signature databases:

- `PEiD` uses a database of byte signatures that function as hand-crafted rules per packer.
- `PEiD (yara)` ([README.md:788]()) and `PyPeid` ([README.md:803]()) are YARA-backed reimplementations of PEiD.
- `yarGen` ([README.md:833]()) generates YARA rules from strings found in malware files.
- `PackGenome` (paper [README.md:359]()) automatically generates robust YARA rules for packer detection.
- `MalShare` ([README.md:478]()) exposes YARA scan results alongside malware samples.

The primary YARA reference documentation is listed at [README.md:127]().

**Diagram: YARA Rule Pipeline for Packer Detection**

```mermaid
flowchart LR
    BinaryFile["Binary File\n(PE / ELF / Mach-O)"]
    YARAEngine["YARA Engine\n(virustotal/yara)"]
    RuleDB["Rule Database\n(PEiD signatures,\nyarGen output,\nPackGenome rules)"]
    MatchResult["Match Result\n(packer name / version / unknown)"]

    BinaryFile --> YARAEngine
    RuleDB --> YARAEngine
    YARAEngine --> MatchResult

    yarGen["yarGen\n(Neo23x0/yarGen)"] -- "generates rules\nfrom malware strings" --> RuleDB
    PackGenome["PackGenome\n(ACM CCS 2023 paper)"] -- "auto-generates\npacker-specific rules" --> RuleDB
    PEiD_yara["PEiD (yara)\n(K-atc/PEiD)"] -- "uses yara\nfor sig matching" --> YARAEngine
```

Sources: [README.md:127](), [README.md:359](), [README.md:786-788](), [README.md:803](), [README.md:833]()

---

## Relationship Between Concepts and Repository Structure

The following diagram maps the concepts defined on this page to the four top-level sections of the README and to the specific code-level tool and resource identifiers used throughout the list.

**Diagram: Concept-to-Resource Mapping Across the Repository**

```mermaid
graph TD
    subgraph "Core Concepts (this page)"
        OEP["OEP"]
        STATIC["Static Analysis"]
        DYNAMIC["Dynamic Analysis"]
        OBFUSC["Obfuscation"]
        YARARULES["YARA Rules"]
    end

    subgraph "README: Literature"
        LIT_DOCS["Documentation\n(format specs, anti-debug refs)"]
        LIT_SCI["Scientific Research\n(packer detection papers)"]
    end

    subgraph "README: Tools (static)"
        PEiD["PEiD"]
        DIE["DIE"]
        Bintropy["Bintropy"]
        REMINDer["REMINDer"]
        Capa["Capa"]
        yarGen["yarGen"]
    end

    subgraph "README: Tools (dynamic)"
        Unipacker["Unipacker"]
        MalUnpack["MalUnpack"]
        DynamoRIO["DynamoRIO"]
        Pin["Pin"]
        PANDA["PANDA / PANDI"]
        OEPdet["OEPdet"]
        GUnpacker["GUnpacker"]
    end

    subgraph "README: Packers"
        VMProtect["VMProtect"]
        Themida["Themida"]
        UPX["UPX"]
        CodeVirt["Code Virtualizer"]
    end

    STATIC --> PEiD
    STATIC --> DIE
    STATIC --> Bintropy
    STATIC --> REMINDer
    STATIC --> Capa
    YARARULES --> yarGen
    YARARULES --> PEiD
    DYNAMIC --> Unipacker
    DYNAMIC --> MalUnpack
    DYNAMIC --> DynamoRIO
    DYNAMIC --> Pin
    DYNAMIC --> PANDA
    OEP --> OEPdet
    OEP --> GUnpacker
    OBFUSC --> VMProtect
    OBFUSC --> Themida
    OBFUSC --> CodeVirt
    STATIC --> LIT_DOCS
    DYNAMIC --> LIT_SCI
    OBFUSC --> LIT_SCI
```

Sources: [README.md:5-12](), [README.md:530](), [README.md:589](), [README.md:592](), [README.md:717](), [README.md:723](), [README.md:727](), [README.md:739](), [README.md:741](), [README.md:750](), [README.md:760](), [README.md:766](), [README.md:775-776](), [README.md:786-788](), [README.md:795-796](), [README.md:807](), [README.md:821](), [README.md:823](), [README.md:833]()

---

## Entropy as a Packing Indicator

Entropy is a frequently used metric in packing detection. Compressed or encrypted data has high entropy (close to 8 bits/byte for byte-level Shannon entropy). Native executable code has lower, more structured entropy.

Tools and papers that use entropy:

- `Bintropy` ([README.md:723]()) — estimates packing likelihood from binary entropy
- `REMINDer` ([README.md:807]()) — uses entry-point section entropy plus the WRITE attribute
- "Using entropy analysis to find encrypted and packed malware" ([README.md:448]())
- "Entropy analysis to classify unknown packing algorithms for malware detection" ([README.md:243]())
- "Packed malware detection using entropy related analysis: A survey" ([README.md:347]())
- "The arms race: Adversarial search defeats entropy used to detect malware" ([README.md:153]()) — documents how entropy-based detection can be defeated

High entropy alone is neither necessary nor sufficient for packing detection, which motivates the broader research area covered in [Scientific Research (1.2.2)]().

Sources: [README.md:153](), [README.md:243](), [README.md:347](), [README.md:448](), [README.md:723](), [README.md:807]()

---

# Page: Literature

# Literature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Literature section of the `awesome-executable-packing` curated list collects written resources on executable packing, analysis, and related techniques. It is located in [README.md:17-19]() (table of contents entries) and spans [README.md:29-460]() (full content). It is divided into two subsections:

- **Documentation** — format specifications, anti-debug references, tutorials, API documentation, blog posts, and books. See [Documentation Resources](#1.2.1).
- **Scientific Research** — peer-reviewed academic papers, theses, and preprints, with a star-based importance ranking. See [Scientific Research](#1.2.2).

For background on the domain concepts discussed in these resources (packing operations, OEP, static vs. dynamic analysis), see [Executable Packing Concepts](#1.1).

---

## Section Structure

The Literature section is introduced under the heading `## :books: Literature` at [README.md:29](), which contains two `###`-level subsections:

| Subsection anchor | README.md lines | Entry count (approx.) |
|---|---|---|
| `### Documentation` | [README.md:32-128]() | ~94 entries |
| `### Scientific Research` | [README.md:131-459]() | ~325 entries |

**Literature section layout in README.md:**

```mermaid
graph TD
    LIT["## :books: Literature\nREADME.md:29"]
    DOC["### Documentation\nREADME.md:32-128"]
    SCI["### Scientific Research\nREADME.md:131-459"]

    LIT --> DOC
    LIT --> SCI

    DOC --> FMT["Executable format specs\n(PE, ELF, Mach-O, a.out, COFF, MZ, COM)"]
    DOC --> DBG["Anti-debug and anti-tamper references"]
    DOC --> TUT["Tutorials, blog posts, packer walkthroughs"]
    DOC --> SPEC["Tool and library documentation (YARA, LIEF, angr)"]
    DOC --> ML["ML/statistics background references"]

    SCI --> DET["Packer detection and identification papers"]
    SCI --> UNP["Unpacking and deobfuscation papers"]
    SCI --> ADV["Adversarial ML attack/defense papers"]
    SCI --> SUR["Survey and longitudinal study papers"]
    SCI --> THX["Theses and dissertations"]
```

Sources: [README.md:17-19](), [README.md:29-460]()

---

## Resource Type Icons

Every entry in the Literature section is prefixed with an emoji that encodes the resource type. These icons appear directly in [README.md]() as emoji shortcodes and are the primary way to distinguish publication types at a glance.

**Icon-to-resource-type mapping used in README.md:**

```mermaid
graph LR
    subgraph "Documentation Icons"
        EA[":earth_americas:"] --> WEB["Web page / online resource"]
        BC[":bar_chart:"] --> SLD["Presentation / slides (e.g. Black Hat)"]
        PP[":pushpin:"] --> BLG["Blog post / pinned article"]
        NB[":notebook:"] --> TEC["Technical article / notebook"]
        PF[":page_facing_up:"] --> ART["Standalone article"]
        NW[":newspaper:"] --> JRN["Journal / magazine article"]
        CB[":clipboard:"] --> SPE["Specification / whitepaper"]
        SC[":scroll:"] --> WHP["Whitepaper / scroll doc"]
        GB[":green_book:"] --> BOK["Book"]
        BK[":book:"] --> WKP["Wikipedia / encyclopedia entry"]
        BM[":bookmark:"] --> PRE["Preprint / arXiv / tech report"]
    end

    subgraph "Scientific Research Icons"
        NW2[":newspaper:"] --> JOUR["Journal article"]
        NB2[":notebook:"] --> CONF["Conference paper"]
        MT[":mortar_board:"] --> THX["Thesis / dissertation"]
        BM2[":bookmark:"] --> ARX["arXiv preprint"]
        CLB[":closed_book:"] --> CHX["Book chapter"]
        PF2[":page_facing_up:"] --> MIS["Miscellaneous article"]
        GB2[":green_book:"] --> SRV["Book / long-form survey"]
    end
```

Sources: [README.md:34-127](), [README.md:133-458]()

---

## Documentation Subsection Overview

The Documentation entries ([README.md:34-127]()) cover seven broad categories of reference material:

| Category | Example entries in README.md |
|---|---|
| Executable format specifications | PE format (Win32 docs), ELF spec, Mach-O reference, a.out, COFF, MZ, COM |
| Anti-debug and anti-tamper | `About anti-debug tricks`, `Anti debugging protection techniques with examples`, `Anti-unpacker tricks` |
| Packing techniques overview | `The art of unpacking`, `Win32 portable executable packing uncovered`, `Dealing with virtualization packers` |
| Tool and library documentation | YARA, LIEF, angr, OllyDbg scripts |
| Tutorials and walkthroughs | `Writing a packer`, `Making our own executable packer`, `Unpacking binary 101` |
| Malware analysis books | `Practical malware analysis`, `The art of memory forensics` |
| ML and statistics background | Cluster analysis, t-SNE, dimensionality reduction, feature selection |

This subsection is intentionally broad: it includes both highly technical format-level references and higher-level conceptual overviews. Entries are arranged alphabetically by title within [README.md:34-127]().

Sources: [README.md:32-128]()

---

## Scientific Research Subsection Overview

The Scientific Research entries ([README.md:133-458]()) form the largest subsection. Each entry follows this format:

```
- :ICON: [Title](URL) (Month Year)  :star_rating:
```

Where `:star_rating:` is optional and indicates significance (see Star Rating System below).

The research spans several decades of publication, with most entries from 2006 through 2025. Major research themes represented are shown below.

**Research theme taxonomy mapped to README.md content:**

```mermaid
graph TD
    SCI["### Scientific Research\nREADME.md:131-459"]

    SCI --> DETECT["Packer Detection"]
    SCI --> UNPACK["Unpacking"]
    SCI --> MALCLS["Malware Classification"]
    SCI --> ADVERS["Adversarial Attacks on Detectors"]
    SCI --> OBFUSC["Obfuscation & Virtualization"]
    SCI --> SURVEY["Surveys & Longitudinal Studies"]
    SCI --> DATASET["Dataset Papers"]
    SCI --> THESIS["Theses & Dissertations"]

    DETECT --> D1["Signature-based\n(SPADE, PEiD-style)"]
    DETECT --> D2["Entropy-based\n(ESCAPE, BinStat)"]
    DETECT --> D3["ML-based\n(SVM, CNN, graph-based)"]

    UNPACK --> U1["Generic unpacking\n(OEP detection)"]
    UNPACK --> U2["Dynamic binary instrumentation\n(Pin, DynamoRIO)"]
    UNPACK --> U3["Android unpacking\n(DexHunter, AppSpear)"]
    UNPACK --> U4["Virtualization deobfuscation\n(VMAttack, VMHunt)"]

    ADVERS --> A1["Adversarial examples\n(GAN, RL-based)"]
    ADVERS --> A2["Evasion attacks\n(byte injection, section modification)"]
    ADVERS --> A3["Robustness evaluation\n(certified defense papers)"]
```

Sources: [README.md:131-459]()

---

## Star Rating System

Entries in `### Scientific Research` carry an optional star rating appended after the publication date. This rating signals the curators' assessment of a paper's significance to the field.

| Rating notation in README.md | Meaning |
|---|---|
| *(no stars)* | Listed but not specially highlighted |
| `:star:` | Notable paper; recommended reading |
| `:star: :star:` | Highly notable; important contribution |
| `:star2: :star2: :star2:` | Most significant; foundational or highly cited |

The highest rated entry in the list is:

> "Effective, efficient, and robust packing detection and classification" — [README.md:229]() — rated `:star2: :star2: :star2:`

Papers carrying at least one `:star:` are the most useful starting points for a reader new to the field. The star system is applied editorially and is not derived from citation counts automatically.

Sources: [README.md:133-458]()

---

## Relationship to Other Repository Sections

The Literature section provides the theoretical and reference foundation for the rest of the curated list. The diagram below shows how it relates to the Datasets, Packers, and Tools sections.

```mermaid
flowchart LR
    LIT["Literature\n(README.md:29-460)"]
    DATA["Datasets\n(README.md:464-503)"]
    PACK["Packers\n(README.md:508-709)"]
    TOOLS["Tools\n(README.md:714-834)"]

    LIT_DOC["Documentation\n(format specs, tutorials)"]
    LIT_SCI["Scientific Research\n(academic papers)"]

    LIT --> LIT_DOC
    LIT --> LIT_SCI

    LIT_DOC -->|"informs use of"| TOOLS
    LIT_DOC -->|"describes formats used by"| PACK
    LIT_SCI -->|"validates or uses"| DATA
    LIT_SCI -->|"evaluates"| TOOLS
    LIT_SCI -->|"studies behavior of"| PACK
```

Sources: [README.md:15-26](), [README.md:29-460]()

---

## Child Pages

| Page | Title | Contents |
|---|---|---|
| [Documentation Resources](#1.2.1) | Documentation Resources | Format specs, anti-debug refs, tutorials, tool docs, books |
| [Scientific Research](#1.2.2) | Scientific Research | Academic papers, theses, preprints; star rating system; research themes |

---

# Page: Documentation Resources

# Documentation Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the **Documentation** subsection of the Literature section in [README.md:32-128](). It catalogs non-academic references: executable format specifications, anti-debug and anti-unpacking references, API deobfuscation articles, tool documentation, practitioner guides, books, and background reading on algorithms used in analysis.

For academic papers and star-ranked research articles, see [Scientific Research](#1.2.2). For a general introduction to what packing is and the formats involved, see [Executable Packing Concepts](#1.1).

---

## Content Type Indicators

Every entry in the Documentation section uses an emoji prefix to indicate its medium. The following table maps those emojis to their meaning as used in [README.md:34-127]().

| Emoji | Markdown Shorthand | Meaning |
|---|---|---|
| 🌍 | `:earth_americas:` | Web page or wiki article |
| 📊 | `:bar_chart:` | Presentation slides or conference talk |
| 📌 | `:pushpin:` | Blog post or practitioner article |
| 📋 | `:clipboard:` | Technical specification or PDF document |
| 📓 | `:notebook:` | Conference proceeding or paper |
| 📄 | `:page_facing_up:` | Short article or web writeup |
| 📰 | `:newspaper:` | Journal article |
| 📜 | `:scroll:` | Whitepaper |
| 📗 | `:green_book:` | Book |
| 📖 | `:book:` | Wikipedia article |
| 🔖 | `:bookmark:` | Preprint (e.g., arXiv) |

Sources: [README.md:34-127]()

---

## Taxonomy of Documentation Resources

The diagram below maps the high-level categories of documentation resources to the line ranges in `README.md` where they appear.

**Diagram: Documentation Resource Categories mapped to README.md**

```mermaid
graph TD
    DOC["Documentation Section\nREADME.md:32-128"]

    DOC --> FMT["Executable Format Specs\nlines 34-35, 50-52, 59-66,\n74-77, 81, 84, 99, 101, 126"]
    DOC --> ANTIDEBUG["Anti-Debug / Anti-Unpacking\nlines 36, 38-40, 114"]
    DOC --> APIDEOBF["API Deobfuscation\nline 41"]
    DOC --> GUIDES["Packing and Unpacking Guides\nlines 42, 44, 68-72, 78, 79,\n88-90, 92, 115-117, 122-125"]
    DOC --> TOOLDOC["Tool Documentation\nlines 72-73, 86, 127"]
    DOC --> VIRT["Virtualization and Obfuscation\nlines 55, 58, 104-107, 118-121"]
    DOC --> BOOKS["Books\nlines 43, 98, 102, 109, 114"]
    DOC --> REFS["Reference Sites and Communities\nlines 56, 82-83, 91, 93, 112-113"]
    DOC --> BKGND["Background / Algorithmic\nlines 48-49, 53-54, 57, 67,\n69, 77, 80, 87, 110"]
```

Sources: [README.md:32-128]()

---

## Executable Format Specifications

These resources cover the binary layout, header fields, section tables, and loading semantics of each executable format. Use them when reverse-engineering a packed binary's structure or implementing a parser.

### Coverage by Format

**Diagram: Format specifications and their README.md line numbers**

```mermaid
graph LR
    subgraph "PE / COFF"
        PE1["PE format - Win32 apps\nline 99"]
        PE2["Portable executable PE\nline 101"]
        PE3["Microsoft PE and COFF spec\nline 81"]
        PE4["x86 disassembly/Windows executable files\nline 126"]
        PE5["Win32 PE packing uncovered\nline 122"]
    end

    subgraph "ELF"
        ELF1["elf FreeBSD manual pages\nline 59"]
        ELF2["Executable and linkable format ELF\nline 62"]
        ELF3["ELF spec PDF\nline 63"]
        ELF4["Armouring the ELF\nline 42"]
        ELF5["FatELF Universal binaries\nline 66"]
    end

    subgraph "Mach-O"
        MO1["Mach-O file format reference\nline 75"]
        MO2["Mach-O A look at apple files\nline 74"]
        MO3["Mach-O internals slides\nline 76"]
        MO4["Parsing mach-O files\nline 97"]
    end

    subgraph "a.out"
        AO1["a.out FreeBSD manual pages\nline 34"]
        AO2["A.out binary format OSDev\nline 35"]
    end

    subgraph "COM / MZ / DOS"
        COM1["COM binary format\nline 50"]
        MZ1["MZ disk operating system DOS\nline 84"]
    end

    subgraph "COFF"
        COFF1["Common object file format COFF\nline 51"]
    end

    subgraph "General"
        GEN1["Comparison of executable file formats\nline 52"]
        GEN2["Executable file formats\nline 64"]
    end
```

### Format Specification Table

| Format | Primary Spec Resources | Type |
|---|---|---|
| PE | `PE format - Win32 apps` (Microsoft Docs) | 🌍 Web |
| PE | `Microsoft PE and COFF specification` (PDF) | 📋 Spec |
| PE | `Portable executable (PE)` (OSDev Wiki) | 🌍 Web |
| ELF | `Executable and linking format (ELF) specification` (PDF) | 📋 Spec |
| ELF | `elf (FreeBSD manual pages)` | 🌍 Web |
| ELF | `Executable and linkable format (ELF)` (OSDev Wiki) | 🌍 Web |
| Mach-O | `Mach-O file format reference` (GitHub) | 🌍 Web |
| Mach-O | `Mach-O internals` (slides) | 📊 Slides |
| a.out | `a.out (FreeBSD manual pages)` | 🌍 Web |
| a.out | `A.out binary format` (OSDev Wiki) | 🌍 Web |
| COFF | `Common object file format (COFF)` (OSDev Wiki) | 🌍 Web |
| COM | `COM binary format` (OSDev Wiki) | 🌍 Web |
| MZ/DOS | `MZ disk operating system (DOS)` (OSDev Wiki) | 🌍 Web |
| General | `Comparison of executable file formats` (Wikipedia) | 🌍 Web |

Sources: [README.md:34-35](), [README.md:50-52](), [README.md:59-66](), [README.md:74-77](), [README.md:81](), [README.md:84](), [README.md:99](), [README.md:101](), [README.md:126]()

---

## Anti-Debug and Anti-Unpacking References

These resources document the specific techniques that packed malware uses to resist analysis and unpacking. They are essential when implementing or defeating packing-detection or unpacking tools.

| Resource | Type | Scope |
|---|---|---|
| `About anti-debug tricks` (checkpoint.com) | 🌍 Web | Comprehensive catalog of anti-debug APIs and timing tricks |
| `Anti debugging protection techniques with examples` | 📌 Blog | Code-level examples of anti-reverse-engineering techniques |
| `Anti-unpacker tricks` (P. Ferrie) | 📓 Paper | Generic anti-unpacker methods used by packer authors |
| `Anti-unpacker tricks - Part 14 (and previous parts)` | 📄 Article | Virus Bulletin series; covers specific tricks per-version |
| `The "Ultimate" anti-debugging reference` (P. Ferrie, PDF) | 📗 Book | Exhaustive reference on Windows anti-debug techniques |
| `Software protection through anti-debugging` | 📰 Journal | Academic treatment of anti-debugging as a protection mechanism |

Sources: [README.md:36](), [README.md:38-40](), [README.md:114]()

---

## API Deobfuscation

A single primary reference covers this topic in the Documentation section:

- **`API deobfuscator: Resolving obfuscated API functions in modern packers`** (Black Hat US 2015, slides)
  [README.md:41]()
  Explains the mechanism by which modern packers hide imported API function addresses, and describes a tool that reconstructs import tables dynamically. Use this when working with packers that destroy or encrypt the Import Address Table (IAT).

- **`The malware analyst's guide to aPLib decompression`**
  [README.md:79]()
  Focuses on the `aPLib` compression library used extensively by packers such as `NTPacker`, `PCShrink`, and `PE Diminisher`. Relevant when analyzing stubs that rely on aPLib for decompression.

Sources: [README.md:41](), [README.md:79]()

---

## Packing and Unpacking Guides

These practitioner resources explain how packers are written and how to unpack them. They range from step-by-step tutorials to conference whitepapers.

### Writing Packers

| Resource | Type | Target Format |
|---|---|---|
| `Making our own executable packer` (fasterthanli.me series) | 📌 Blog | General / ELF |
| `Writing a packer` (dr4k0nia) | 📌 Blog | PE |
| `Writing a PE packer` (wirediver.com) | 📌 Blog | PE |
| `Writing a simple PE packer in detail` (GitHub) | 📌 Blog | PE |
| `Hyperion: Implementation of a PE-Crypter` (PDF) | 📋 Spec | PE |
| `Win32 portable executable packing uncovered` (PDF) | 📋 Spec | PE |
| `Packers` (corkami PDF) | 📄 Article | PE (overview) |

### Unpacking

| Resource | Type | Notes |
|---|---|---|
| `The art of unpacking` (Black Hat 2007, slides) | 📊 Slides | Classic foundational reference |
| `Implementing your own generic unpacker` (HITB 2015) | 📜 Whitepaper | OEP detection strategies |
| `Unpacking binary 101` (blog) | 📄 Article | Introductory walkthrough |
| `Unpacking, reversing, patching` (Infosec Institute) | 📌 Blog | Practical step-by-step |
| `Cloak and dagger: Unpacking hidden malware attacks` | 📌 Blog | Symantec; real-world unpacking case study |
| `Gunpack: Un outil générique d'unpacking de malwares` | 📓 Conference | SSTIC 2016; generic ELF/PE unpacker |
| `PinDemonium: A DBI-based generic unpacker for Windows executables` | 📜 Whitepaper | Uses Intel Pin DBI |
| `One packer to rule them all` (Black Hat 2014, whitepaper + slides) | 📊📜 | AV detection bypass via packing |
| `Packer analysis report debugging and unpacking the NsPack 3.4 and 3.7 packer` | 📰 Article | SANS; walkthrough of NsPack specifically |

Sources: [README.md:42](), [README.md:44](), [README.md:68](), [README.md:70-72](), [README.md:78](), [README.md:88-90](), [README.md:92](), [README.md:100](), [README.md:115-117](), [README.md:122-125]()

---

## Tool Documentation

These resources document specific tools that appear throughout the Literature, Packers, and Tools sections of the repository.

### YARA

- **`YARA - The pattern matching swiss knife for malware researchers`**
  [README.md:127]()
  Official YARA documentation (virustotal.github.io). YARA rules are a signature language used by detection tools like `PEiD`, `DIE`, and `PyPackerDetect`. See [Detection and Identification Tools](#1.5.1) for tools that consume YARA rules.

### LIEF

- **`LIEF: Library to instrument executable formats`** (conference slides)
  [README.md:73]()
  Introductory presentation for the `LIEF` library (`github.com/lief-project/LIEF`), which parses and modifies PE, ELF, Mach-O, and DEX files. Used in the packing-box ecosystem for binary instrumentation.

### Angr and Symbolic Execution

- **`Learn symbolic execution and angr`** (blog)
  [README.md:72]()
  Tutorial introduction to `angr` (`github.com/angr/angr`), a binary analysis framework that supports symbolic execution. Relevant to unpacking workflows that rely on path exploration to find the OEP.

### OllyDbg

- **`OllyDbg OEP finder scripts`** (GitHub)
  [README.md:86]()
  Collection of OllyDbg scripts specifically for locating the Original Entry Point (OEP) during manual unpacking sessions.

Sources: [README.md:72-73](), [README.md:86](), [README.md:127]()

---

## Virtualization and Obfuscation

These slides and papers cover VM-based packers (such as `Themida`, `VMProtect`, `Code Virtualizer`) and general obfuscation techniques.

| Resource | Type | Focus |
|---|---|---|
| `Dealing with virtualization packers` (CARO 2008) | 📊 Slides | Early VM packer analysis methodology |
| `Virtual machine obfuscation` (Quarkslab) | 📊 Slides | Architecture of VM-protected code |
| `Dynamic binary analysis and obfuscated codes` (Triton/Quarkslab) | 📊 Slides | DBI + symbolic execution vs. obfuscation |
| `Reverse engineering malware: Binary obfuscation and protection` | 📊 Slides | Survey of obfuscation applied to malware |
| `Runtime packers: The hidden problem?` (Black Hat 2006) | 📊 Slides | AV industry problem statement |
| `Runtime packers testing experiences` (CARO/AV-Test 2008) | 📊 Slides | Systematic packer testing methodology |
| `WaveAtlas: Surfing through the landscape of current malware packers` (VB 2015) | 📊 Slides | Survey of runtime packer landscape |
| `When malware is packing heat` (Eurecom 2019) | 📊 Slides | Impact of packing on ML-based detectors |
| `Qualitative and quantitative evaluation of software packers` | 📊 Slides | Taxonomy and metrics for packer evaluation |
| `One packer to rule them all` | 📊📜 Slides/WP | AV evasion via packer diversity |

Sources: [README.md:55](), [README.md:58](), [README.md:85](), [README.md:88-89](), [README.md:104-108](), [README.md:118-122]()

---

## Books

Four books in this section provide comprehensive background on the subject:

| Title | Emoji | Primary Topic |
|---|---|---|
| `The art of memory forensics: Detecting malware and threats in Windows, Linux, and mac memory` | 📗 | Memory forensics and unpacking in live memory |
| `Practical malware analysis: The hands-on guide to dissecting malicious software` | 📗 | End-to-end malware analysis including unpacking |
| `Surreptitious software: Obfuscation, watermarking, and tamperproofing for software protection` | 📗 | Formal treatment of obfuscation and software protection |
| `The "Ultimate" anti-debugging reference` (P. Ferrie, PDF) | 📗 | Windows anti-debug techniques |

Sources: [README.md:43](), [README.md:102](), [README.md:109](), [README.md:114]()

---

## Reference Sites and Communities

These are online hubs, index sites, and community forums rather than single articles.

| Resource | Purpose |
|---|---|
| `Defacto2` | Archive and index of DOS/early-era packers, tools, and executables |
| `MITRE ATT&CK T1027.002` (Enterprise) | ATT&CK technique entry for software packing in enterprise environments |
| `MITRE ATT&CK T1406.002` (Mobile) | ATT&CK technique entry for software packing on mobile platforms |
| `Packer detection tool evaluation` (FFRI, GitHub) | Comparative evaluation of packer detection tools |
| `Packers/Protectors for Linux` (StackExchange) | Community list of Linux-targeted packers |
| `Tuts 4 you \| unpackme` | Forum hosting packed binaries for unpacking practice |
| `Tuts 4 you - UnPackMe (.NET)` | Subset focused on .NET-packed binaries |
| `Explained: Packer, crypter, and protector` | Blog post clarifying terminology differences |
| `Standards and policies on packer use` | Article on AV industry policy around packed file handling |
| `ProtectMyTooling - Don't detect tools, detect techniques` | Red Team perspective on layered packing |
| `Unpacking the potential of "Packing box"` (Medium) | Overview article on the packing-box Docker ecosystem |

Sources: [README.md:56](), [README.md:65](), [README.md:82-83](), [README.md:91](), [README.md:93](), [README.md:103](), [README.md:108](), [README.md:112-113](), [README.md:116]()

---

## Packing-Box Project Presentations

Three Black Hat Arsenal presentations specifically document the `packing-box` Docker toolchain (`github.com/dhondta/docker-packing-box`):

| Resource | Year | Focus |
|---|---|---|
| `Packing-box: Playing with executable packing` | 2022 (EU) | Initial presentation of the framework |
| `Packing-box: Breaking detectors & visualizing packing` | 2023 (EU) | Adversarial attacks against static detectors |
| `Packing-box: Improving detection of executable packing` | 2024 (EU) | Detection improvements and new capabilities |

Sources: [README.md:94-96]()

---

## Background and Algorithmic References

The Documentation section includes background reading on statistical and machine learning methods used in packing-detection research. These are not packing-specific but provide foundations for understanding detection techniques described in the Scientific Research section ([Scientific Research](#1.2.2)).

**Diagram: Background References by Method Category**

```mermaid
graph TD
    subgraph "Entropy and Randomness"
        ENT1["Entropy and the distinctive signs\nof packer PE files\nline 60"]
    end

    subgraph "Complexity Metrics"
        CYCL["Cyclomatic complexity density\nand software maintenance productivity\nline 54"]
        COMP["A complexity measure McCabe\nline 53"]
    end

    subgraph "Dimensionality Reduction"
        TSNE["How to use t-SNE effectively\nline 69"]
        DIM["A survey of dimensionality reduction techniques\nline 110"]
    end

    subgraph "Classification and Feature Selection"
        CLF["Do we need hundreds of classifiers?\nline 57"]
        FS["Feature selection: A data perspective\nline 67"]
    end

    subgraph "Clustering"
        CL1["Cluster analysis Wikipedia\nline 48"]
        CL2["Clustering algorithms Google ML\nline 49"]
    end

    subgraph "Evaluation Metrics"
        MCC["Matthews correlation coefficient MCC\nline 80"]
    end

    subgraph "Sorting"
        TIM["On the worst-case complexity of timsort\nline 87"]
    end
```

| Resource | Method | Used In |
|---|---|---|
| `Cyclomatic complexity density and software maintenance productivity` | Complexity metric | Section complexity features in PE/ELF |
| `A complexity measure` (McCabe, IEEE) | Cyclomatic complexity | Code flow complexity as packing signal |
| `How to use t-SNE effectively` | Dimensionality reduction | Visualizing packed vs. unpacked feature spaces |
| `A survey of dimensionality reduction techniques` | PCA, LDA, ISOMAP, etc. | Pre-processing for ML classifiers |
| `Do we need hundreds of classifiers?` | Classifier benchmarking | Choosing models for packing detection |
| `Feature selection: A data perspective` | Feature selection | Reducing PE header feature sets |
| `Cluster analysis` (Wikipedia) | Clustering | Grouping packed samples by packer family |
| `Clustering algorithms` (Google ML) | Clustering overview | Introductory reference |
| `The matthews correlation coefficient (MCC)` | Classification metric | Evaluating packing detector performance |
| `On the worst-case complexity of timsort` | Sorting algorithm | Background for ordered feature processing |
| `Entropy and the distinctive signs of packer PE files` | Entropy analysis | Heuristic detection of packed sections |

Sources: [README.md:48-49](), [README.md:53-54](), [README.md:57](), [README.md:60](), [README.md:67](), [README.md:69](), [README.md:80](), [README.md:87](), [README.md:110]()

---

## Summary: When to Use Each Resource Category

| You want to… | Use these resources |
|---|---|
| Understand the binary layout of a PE file | Format specifications: `PE format - Win32 apps`, `Microsoft PE and COFF specification` |
| Understand ELF packing and structure | `ELF specification`, `elf (FreeBSD)`, `Armouring the ELF` |
| Identify anti-debug tricks in a sample | `About anti-debug tricks`, `The "Ultimate" anti-debugging reference`, `Anti-unpacker tricks` |
| Understand how packers hide imports | `API deobfuscator: Resolving obfuscated API functions in modern packers` |
| Learn to write or analyze a simple packer | `Writing a PE packer`, `Making our own executable packer`, `Hyperion` |
| Unpack a binary manually | `The art of unpacking`, `Unpacking binary 101`, `Unpacking, reversing, patching` |
| Work with VM-protected binaries | `Dealing with virtualization packers`, `Virtual machine obfuscation` |
| Write YARA detection rules | `YARA` documentation, `Anti-unpacker tricks` |
| Use LIEF to parse/modify executables | `LIEF: Library to instrument executable formats` |
| Use angr for unpacking | `Learn symbolic execution and angr` |
| Find context for ATT&CK technique T1027.002 | `MITRE ATT&CK T1027.002` |
| Practice unpacking with sample binaries | `Tuts 4 you \| unpackme`, `Tuts 4 you - UnPackMe (.NET)` |

Sources: [README.md:32-128]()

---

# Page: Scientific Research

# Scientific Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Scientific Research** subsection of the Literature section in `README.md`. It covers academic papers and research articles catalogued in the list, explains how entries are formatted and rated, and describes the major research themes represented. For documentation resources (format specs, blog posts, tool docs), see page [1.2.1](). For a general introduction to the Literature section, see page [1.2]().

---

## Entry Format

Each entry in the Scientific Research section of `README.md` follows a standardized format that includes a type icon, the title (linked to the source), the publication date, and an optional star rating.

```
- <type_icon> [Title](URL) (Month YYYY)  <star_rating>
```

The components are defined as follows:

| Component | Purpose | Examples from Codebase |
|---|---|---|
| `type_icon` | Publication venue type | `:newspaper:`, `:notebook:`, `:mortar_board:` |
| `(Month YYYY)` | Publication date | `(May 2015)`, `(Dec 2024)` |
| `star_rating` | Importance ranking | `:star:`, `:star: :star:`, `:star2: :star2: :star2:` |

Sources: [README.md:131-459]()

---

## Publication Type Legend

The emoji prefix on each entry indicates the publication venue or format. This helps researchers quickly filter for peer-reviewed journal articles versus preprints or theses.

**Figure: README.md Scientific Research entry type indicators**

```mermaid
graph LR
    N[":newspaper:"] --> NL["Journal article"]
    NB[":notebook:"] --> NBL["Conference paper"]
    MT[":mortar_board:"] --> MTL["Master's or doctoral thesis"]
    BM[":bookmark:"] --> BML["Preprint or arXiv report"]
    PF[":page_facing_up:"] --> PFL["Workshop paper or tech report"]
    CB[":closed_book:"] --> CBL["Book chapter"]
    GB[":green_book:"] --> GBL["Book"]
    SC[":scroll:"] --> SCL["Technical report or whitepaper"]
```

Sources: [README.md:133-458]()

---

## Star-Based Importance Ranking

The list uses an inline star notation to indicate editorial importance. Entries with no stars are general interest; entries with stars are considered particularly relevant to practitioners or researchers in the field.

**Figure: Star rating tier mapping in README.md**

```mermaid
graph TD
    T0["No star suffix\n(unrated)"] --> D0["Included for completeness\nor historical reference"]
    T1[":star:"] --> D1["Notable paper with clear\nrelevance to packing/detection"]
    T2[":star: :star:"] --> D2["Highly significant\n(widely cited or foundational)"]
    T3[":star2: :star2: :star2:"] --> D3["Exceptional importance\n(canonical reference in the field)"]
```

| Tier | Notation | Example Paper |
|---|---|---|
| Unrated | *(none)* | "Anti-emulation trends in modern packers" [README.md:154]() |
| Notable | `:star:` | "Entropy analysis to classify unknown packing algorithms" [README.md:238]() |
| Highly significant | `:star: :star:` | "EMBER: An open dataset for training static PE malware machine learning models" [README.md:237]() |
| Exceptional | `:star2: :star2: :star2:` | "Effective, efficient, and robust packing detection and classification" [README.md:229]() |

Sources: [README.md:154](), [README.md:229](), [README.md:237](), [README.md:238]()

---

## Research Themes

The research section is organized chronologically but covers several distinct technical domains.

**Figure: Major research themes in the Scientific Research section**

```mermaid
graph TD
    SR["Scientific Research\n(README.md lines 131-459)"]

    SR --> PD["Packer Detection\n& Identification"]
    SR --> MU["Malware Unpacking\n& Deobfuscation"]
    SR --> MC["Malware Classification\n& Analysis"]
    SR --> AA["Adversarial Attacks\non ML Detectors"]
    SR --> SV["Survey &\nLongitudinal Studies"]

    PD --> PD1["Signature-based\ne.g. PackGenome, YARA"]
    PD --> PD2["Entropy-based\ne.g. ESCAPE, BinStat"]
    PD --> PD3["ML-based\ne.g. SVM, DNN, GNN"]

    MU --> MU1["Generic unpacking\ne.g. PolyUnpack, OmniUnpack"]
    MU --> MU2["Virtualization-based\ne.g. VMAttack, UnThemida"]
    MU --> MU3["Android/DEX unpacking\ne.g. DexHunter, AppSpear"]

    AA --> AA1["White-box (Gradient)"]
    AA --> AA2["Black-box (Query-based)"]
    AA --> AA3["Reinforcement Learning\ne.g. MAB-Malware"]
```

Sources: [README.md:131-459]()

---

### Packer Detection and Identification

This theme focuses on the binary classification problem (Packed vs. Not Packed) and the multi-class problem (Identifying the specific packer).

| Method | Key Research | Notes |
|---|---|---|
| **Signature/YARA** | "PackGenome: Automatically generating robust YARA rules" [README.md:359]() ⭐ | Focuses on automating signature generation for detection tools. |
| **Entropy** | "Packer detection for multi-layer executables using entropy analysis" [README.md:360]() ⭐ | Analyzes the randomness of sections to detect compression/encryption. |
| **ML/Deep Learning** | "Effective, efficient, and robust packing detection and classification" [README.md:229]() ⭐⭐⭐ | Uses deep learning to identify packers across multiple formats. |
| **Graph-based** | "Original entry point detection based on graph similarity" [README.md:344]() ⭐ | Uses Control Flow Graphs (CFG) to find the OEP. |

Sources: [README.md:229](), [README.md:344](), [README.md:359](), [README.md:360]()

---

### Adversarial Attacks on Detectors

A critical area of study involves how attackers can bypass detection by modifying packed files without breaking their functionality.

**Figure: Mapping Adversarial Research to Detection Evasion**

```mermaid
graph TD
    subgraph "Adversarial Techniques"
        RL["Reinforcement Learning\ne.g. gym-malware [README.md:256]"]
        GAN["GAN-based Generation\ne.g. MaliCage [README.md:311]"]
        MAB["Multi-Armed Bandits\ne.g. MAB-Malware [README.md:297]"]
    end

    subgraph "Target Systems"
        ML["ML Classifiers\n(EMBER/SOREL)"]
        SD["Static Detectors\n(PEiD/YARA)"]
    end

    RL --> ML
    GAN --> ML
    MAB --> ML
    RL --> SD
```

Key papers in this domain include:
- "Adversarial learning on static detection techniques for executable packing" [README.md:141]() ⭐
- "Evading packing detection: Breaking heuristic-based static detectors" [README.md:251]() ⭐
- "Malware makeover: Breaking ML-based static analysis by modifying executable bytes" [README.md:311]() ⭐

Sources: [README.md:141](), [README.md:251](), [README.md:256](), [README.md:297](), [README.md:311]()

---

### Dynamic Unpacking and Virtualization

Research into "generic unpacking" aims to find the Original Entry Point (OEP) and dump the memory regardless of the packer used.

- **Virtualization Obfuscation**: Papers like "SoK: Automatic deobfuscation of virtualization-protected applications" [README.md:404]() ⭐ examine "virtualization-based" packers like VMProtect and Themida.
- **Android Specifics**: "DexHunter: Toward extracting hidden code from packed Android apps" [README.md:223]() focuses on the DEX format and Dalvik/ART runtime unpacking.
- **Hardware Assistance**: "Ether: Malware analysis via hardware virtualization extensions" (referenced in survey [README.md:147]()) discusses using Intel VT-x for transparent unpacking.

Sources: [README.md:147](), [README.md:223](), [README.md:404]()

---

### Longitudinal and Survey Studies

These entries provide a high-level view of how packing has evolved over decades.

- **Survey**: "File packing from the malware perspective: Techniques, analysis approaches, and directions" [README.md:263]() ⭐⭐.
- **Longitudinal**: "SoK: Deep packer inspection: A longitudinal study of the complexity of run-time packers" [README.md:405]() ⭐. This paper tracks the increasing complexity of packer stubs over time.

Sources: [README.md:263](), [README.md:405]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the datasets catalogued in the `Datasets` section of the curated list [README.md:464-503](). These resources provide the raw material—either binaries, feature vectors, or behavioral traces—necessary for training detection models, benchmarking unpackers, and conducting longitudinal studies on packing trends.

Datasets are categorized by their primary function:
- **Labeled Malware Corpora**: Curated collections (e.g., BODMAS, Ember, SOREL) containing ground-truth labels for malware vs. benign classification.
- **Packer-Specific Collections**: Datasets specifically designed to study packing (e.g., PackingData, Dataset of Packed ELF), often containing samples packed with known tools.
- **General Malware Repositories**: Large-scale repositories (e.g., MalShare, VirusTotal) providing raw sample feeds and community-submitted binaries.

---

## Dataset Taxonomy and Data Flow

The following diagram illustrates how raw datasets are transformed into structured formats for use in analysis toolchains like `docker-packing-box` [README.md:774]().

**Dataset Processing and Toolchain Integration**

```mermaid
graph TD
    subgraph "Raw Sources"
        PD["chesvectain/PackingData"]
        DPE["dhondta/dataset-packed-elf"]
        DPP["dhondta/dataset-packed-pe"]
    end

    subgraph "Interchange & Extraction"
        DSFF["packing-box/python-dsff"]
        BINT["dhondta/bintropy"]
        YARA["YARA Rules"]
    end

    subgraph "Analysis & ML Consumers"
        PBOX["dhondta/docker-packing-box"]
        PYPD["dhondta/PyPackerDetect"]
        WEKA["Weka (ARFF)"]
    end

    PD -- "Sanitization" --> DPP
    DPP -- "Format Conversion" --> DSFF
    DPE -- "Format Conversion" --> DSFF
    
    DSFF -- "Export to CSV/ARFF" --> WEKA
    DSFF -- "Input to" --> PBOX
    
    BINT -- "Feature Extraction" --> PBOX
    YARA -- "Signature Matching" --> PYPD
    PYPD -- "Detection Results" --> PBOX
```

Sources: [README.md:469-470](), [README.md:487](), [README.md:723](), [README.md:740](), [README.md:774](), [README.md:801-802]()

---

## Labeled Malware Corpora

These datasets are primarily used for Machine Learning (ML) research. They often include pre-extracted features to lower the barrier for data scientists who may not have malware analysis infrastructure.

| Dataset | Format | Focus | Key Reference |
| :--- | :--- | :--- | :--- |
| **BODMAS** | PE | Temporal drift and malware families | [README.md:466]() |
| **Ember** | PE | Static analysis feature vectors (2017/2018) | [README.md:471]() |
| **Ember2024** | PE | Updated feature set for modern PE files | [README.md:472]() |
| **MaleX** | PE | Image-based malware representation | [README.md:474]() |
| **SOREL-20M** | PE | Large-scale (20M samples) static analysis | [README.md:492]() |
| **Malicia** | PE | Drive-by download samples (Discontinued) | [README.md:475]() |

### Implementation Details: Ember & BODMAS
*   **Ember**: Unlike raw binary datasets, Ember provides a schema for extracting features from PE files, such as header information, section characteristics, and imported functions [README.md:238]().
*   **BODMAS**: Focuses on the "temporal" aspect of malware. It is designed to evaluate how well a model trained at time $T$ performs at time $T+n$, accounting for evolution in packing and obfuscation [README.md:168]().

Sources: [README.md:168](), [README.md:238](), [README.md:466-475](), [README.md:492]()

---

## Packer-Specific Collections

These datasets are curated to include binaries processed by specific packing tools. They are essential for testing the efficacy of packer identification tools like `PyPackerDetect` [README.md:801]().

### PackingData and Derived Works
The `PackingData` repository [README.md:487]() serves as a foundational collection of PE files packed with a wide variety of tools, including:
*   **Compression**: UPX, MPRESS, ASPack.
*   **Protection**: Yoda's Protector, PECompact.
*   **Obfuscation**: BeRoEXEPacker, eXpressor.

The **Dataset of Packed PE** [README.md:470]() is a sanitized version of `PackingData`. It removes "false positives" where a packer was applied but failed to modify the binary (resulting in a file identical to the original).

### Linux ELF Focus
While most datasets focus on Windows, the **Dataset of Packed ELF** [README.md:469]() provides a dedicated collection for Linux researchers. It includes samples packed with tools like UPX and others targeting the Executable and Linkable Format (ELF).

**Dataset Structure to Code Entity Mapping**

```mermaid
classDiagram
    class Dataset_Packed_PE {
        +String original_hash
        +String packer_name
        +String version
        +validate_packing()
    }
    class python_dsff {
        +to_csv()
        +to_arff()
        +load_packing_box_format()
    }
    class PyPackerDetect {
        +detect(binary)
        +match_yara(rules)
    }

    Dataset_Packed_PE --|> python_dsff : "Converted via"
    python_dsff --|> PyPackerDetect : "Evaluated by"
```

Sources: [README.md:469-470](), [README.md:487](), [README.md:740](), [README.md:801]()

---

## General Malware Repositories

These are infrastructure-heavy repositories used to source raw samples for the creation of the specific datasets mentioned above.

*   **MalShare** [README.md:477](): A community-driven effort that provides a free API for researchers to download samples and see YARA hits.
*   **VirusTotal** [README.md:497](): The industry standard for multi-engine scanning. While primarily a scanning service, its academic API is often used to label datasets based on antivirus engine detections.
*   **MalwareBazaar** [README.md:478](): A project by abuse.ch focused on sharing malware samples that are currently active "in the wild."
*   **VX Underground** [README.md:498](): A massive collection of malware source code and binaries, including historical samples and modern APT toolkits.
*   **theZoo** [README.md:494](): A curated repository of live malware designed for analysis in controlled environments.

### Behavioral Records
**Malheur** [README.md:476]() represents a different class of data. Instead of static binaries, it contains behavioral records (dynamic analysis logs). The tool `rieck/malheur` [README.md:759]() is used to cluster these records to identify malware families based on execution patterns rather than packing signatures.

Sources: [README.md:476-478](), [README.md:494-498](), [README.md:759]()

---

# Page: Packers

# Packers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page introduces the `:package: Packers` section of `README.md` ([README.md:508-710]()) and explains the three-era classification scheme used to organize it. For individual packer listings, see:

- [Modern Packers (After 2010)](#1.4.1)
- [Intermediate Packers (2000–2010)](#1.4.2)
- [Historical Packers (Before 2000)](#1.4.3)

For definitions of the packing operations that packers perform (compression, encryption, virtualization, etc.), see [Executable Packing Concepts](#1.1). For tools that detect or reverse packed executables, see [Tools](#1.5).

---

## Section Structure

The Packers section of `README.md` ([README.md:508-710]()) contains approximately 190 entries organized into three alphabetically sorted subsections by era. Each entry follows the format `[Name](url) - Description` as specified in the repository's contribution guidelines. A small number of entries lack a homepage link where no authoritative source is available.

**Packers Section Layout in README.md**

```mermaid
graph TD
    PKG["\":package: Packers\"\n[README.md:508]"]
    PKG --> A2010["\"### After 2010\"\n[README.md:510-599]\n~88 entries"]
    PKG --> B2010["\"### Between 2000 and 2010\"\n[README.md:602-645]\n~41 entries"]
    PKG --> PRE2000["\"### Before 2000\"\n[README.md:648-709]\n~59 entries"]

    A2010 --> A_EX["\"ASPack [line 519]\nCode Virtualizer [line 530]\nMPRESS [line 558]\nThemida [line 589]\nUPX [line 590]\nVMProtect [line 592]\""]
    B2010 --> B_EX["\"ACProtect [line 605]\nBurnEye [line 610]\nFSG [line 620]\nPECompact [line 628]\nYoda Crypter [line 643]\""]
    PRE2000 --> C_EX["\"LzExe [line 674]\nNeolite [line 679]\nPKlite [line 687]\nWWPack [line 703]\""]
```

Sources: [README.md:508-709]()

---

## Era Classification

The two boundary years (2000, 2010) separate distinct phases in the history of executable packing, reflecting shifts in dominant platforms, executable formats, and attacker sophistication.

| Era | README Subsection | Line Range | Entry Count | Primary Platforms |
|-----|-------------------|------------|-------------|-------------------|
| After 2010 | `### After 2010` | [README.md:510-599]() | ~88 | Windows PE 32/64, Linux ELF, macOS Mach-O, .NET, Android APK/DEX |
| Between 2000 and 2010 | `### Between 2000 and 2010` | [README.md:602-645]() | ~41 | Windows PE 32, Linux ELF |
| Before 2000 | `### Before 2000` | [README.md:648-709]() | ~59 | DOS COM/EXE, early Windows PE 32 |

### Before 2000 — DOS and Early Win32 Era

Packers in this era ([README.md:648-709]()) primarily targeted DOS `.COM` and `.EXE` executables, with a smaller number supporting early Win32 PE. The dominant operation was **compression** to reduce executable size, driven by the storage and distribution constraints of the era (floppy disks, BBS distribution). Encryption was simple, typically XOR-based. Anti-debugging and protection features were rudimentary. Representative examples: `LzExe` ([README.md:674]()), `PKlite` ([README.md:687]()), `WWPack` ([README.md:703]()), `aPack` ([README.md:655]()).

### Between 2000 and 2010 — Win32 Maturation Era

Packers in this era ([README.md:602-645]()) shifted focus to Win32 PE files. Compression remained important but was joined by stronger encryption schemes, license key management, and active anti-reversing measures. Linux ELF support appeared with packers like `BurnEye` ([README.md:610]()) and `Shiva` ([README.md:635]()). The era also saw early experimentation with anti-debugging APIs and import table obfuscation (e.g., `Yoda Crypter` at [README.md:643](), `tElock` at [README.md:636]()).

### After 2010 — Modern Multi-Platform Era

Packers in this era ([README.md:510-599]()) expanded across platforms and added substantially more sophisticated protection. Key developments include:

- **Virtualization-based obfuscation**: `VMProtect` ([README.md:592]()), `Themida` ([README.md:589]()), `Code Virtualizer` ([README.md:530]()) translate native instructions into custom virtual machine bytecode.
- **Cross-platform support**: Coverage extends to Linux ELF, macOS Mach-O, Android APK/DEX, and .NET assemblies.
- **DRM and license management**: Many entries (`ASProtect 32/64`, `Enigma Protector`, `PELock`, `LM-X License Manager`) integrate copy-protection alongside packing.
- **Security tooling use**: Some entries (e.g., `ProtectMyTooling` at [README.md:579](), `PEzoNG` at [README.md:576]()) are explicitly oriented toward red-team or evasion use cases.

Sources: [README.md:508-709]()

---

## Capability Evolution

The packing operations defined in [README.md:5-12]() — bundling, compression, encoding, encryption, mutation, protection, and virtualization — are not evenly distributed across eras. The diagram below maps representative named packers to the operations they primarily implement.

**Representative Packers Mapped to Packing Operations**

```mermaid
flowchart LR
    subgraph OPS["Packing Operations [README.md:5-12]"]
        COMPRESS["Compression"]
        ENCRYPT["Encryption"]
        PROTECT["Protection\n(anti-debug / anti-tamper)"]
        VIRT["Virtualization"]
        BUNDLE["Bundling"]
        MUTATE["Mutation"]
    end

    subgraph B1999["Before 2000 [README.md:648-709]"]
        LzExe["LzExe"]
        PKlite["PKlite"]
        WWPack["WWPack"]
        Neolite["Neolite"]
    end

    subgraph Y0010["2000-2010 [README.md:602-645]"]
        FSG["FSG"]
        PECompact["PECompact"]
        BurnEye["BurnEye"]
        ACProtect["ACProtect"]
        YodaCrypter["Yoda Crypter"]
    end

    subgraph A2010["After 2010 [README.md:510-599]"]
        UPX["UPX"]
        ASPack["ASPack"]
        MPRESS["MPRESS"]
        CodeVirt["Code Virtualizer"]
        Themida["Themida"]
        VMProtect["VMProtect"]
        EnigmaVB["Enigma Virtual Box"]
        ConfuserEx["ConfuserEx"]
    end

    COMPRESS --> LzExe & PKlite & WWPack & Neolite
    COMPRESS --> FSG & PECompact
    COMPRESS --> UPX & ASPack & MPRESS

    ENCRYPT --> BurnEye & ACProtect & YodaCrypter
    ENCRYPT --> Themida & VMProtect & ConfuserEx

    PROTECT --> ACProtect & YodaCrypter & PECompact
    PROTECT --> ASPack & CodeVirt & Themida & VMProtect

    VIRT --> CodeVirt & Themida & VMProtect

    BUNDLE --> EnigmaVB

    MUTATE --> ConfuserEx & VMProtect
```

Sources: [README.md:5-12](), [README.md:510-599](), [README.md:602-645](), [README.md:648-709]()

---

## Capability Comparison Table

| Capability | Before 2000 | Between 2000–2010 | After 2010 |
|---|---|---|---|
| Compression | ✓ (primary focus) | ✓ | ✓ |
| Encryption | Basic XOR | Stronger (RC4, AES emerging) | Strong (AES, RSA) |
| Anti-debugging | Minimal | Present | Advanced, multi-layer |
| Virtualization | ✗ | ✗ (emerging) | ✓ (`VMProtect`, `Themida`, `Code Virtualizer`) |
| License / DRM | ✗ | Partial (`ACProtect`) | ✓ (widespread) |
| Multi-platform | DOS + early Win32 | Win32 + limited ELF | Win, Linux, macOS, Android, .NET |
| Import table obfuscation | ✗ | Some | ✓ |
| Anti-dumping | ✗ | Some | ✓ |

Sources: [README.md:5-12](), [README.md:510-709]()

---

## Executable Format Coverage by Era

The following diagram shows which executable formats are covered in each era, using named packer examples as anchors.

**Executable Format Coverage (with Named Packers)**

```mermaid
graph TD
    subgraph PRE2000_FMT["Before 2000 [README.md:648-709]"]
        DOSCOM["DOS .COM\n(624, RSCC, XorCopy)"]
        DOSEXE["DOS .EXE\n(LzExe, PKlite, aPack)"]
        EARLYWIN["Early Win32 PE\n(Neolite, PCShrink, CEXE)"]
    end

    subgraph MID_FMT["2000-2010 [README.md:602-645]"]
        WIN32PE["Win32 PE\n(FSG, PECompact, ACProtect)"]
        ELF32["ELF 32-bit\n(BurnEye, Shiva, cryptelf)"]
        DOSMISC["DOS/COM (niche)\n(20to4, RUCC, RSCC)"]
    end

    subgraph MOD_FMT["After 2010 [README.md:510-599]"]
        PE3264["PE 32/64-bit\n(UPX, VMProtect, Themida)"]
        ELF64["ELF 64-bit\n(ELFCrypt, zELF, m0dern_p4cker)"]
        MACHO["Mach-O\n(OS-X_Packer, Pakr)"]
        DOTNET[".NET assemblies\n(ConfuserEx, Origami, .netshrink)"]
        ANDROID["Android APK/DEX\n(APKProtect, DexGuard, BangCle)"]
    end
```

Sources: [README.md:510-599](), [README.md:602-645](), [README.md:648-709]()

---

## Entry Format

Each packer entry in the three subsections uses the format:

```
- [Name](homepage-url) - One-line description.
```

A small number of entries omit the link (e.g., `EXE Stealth` at [README.md:549](), `NPack` at [README.md:561](), `VGCrypt` at [README.md:701]()) when no authoritative homepage is available. All entries within a subsection are sorted alphabetically by name.

Sources: [README.md:508-709]()

---

# Page: Modern Packers (After 2010)

# Modern Packers (After 2010)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the executable packers catalogued under the **After 2010** era in the curated list [README.md:510-599](). It covers tools released or first documented after 2010 that target Windows PE, Linux ELF, macOS Mach-O, .NET assemblies, and mobile (Android/iOS) formats.

For definitions of packing techniques (compression, virtualization, obfuscation, etc.) and key terminology such as OEP, see [1.1](). For the three-era classification scheme and what distinguishes modern packers from their predecessors, see [1.4](). For packers from the 2000–2010 period, see [1.4.2](). For DOS-era historical packers, see [1.4.3]().

---

## Packing Techniques Represented

Modern (post-2010) packers cover a broader range of techniques than earlier generations. Many tools combine multiple techniques in a single pass.

| Technique | Description | Example Packers |
|-----------|-------------|-----------------|
| Compression | Reduces executable size; decompresses at runtime via stub | `UPX`, `MPRESS`, `Crinkler`, `Papaw`, `Squishy`, `zELF` |
| Encryption / Crypting | Encrypts code or data sections; decrypts at runtime | `ASPack`, `ELFCrypt`, `Ezuri`, `hXOR-Packer`, `Hyperion` |
| Virtualization | Translates native instructions to a custom virtual ISA executed by an embedded VM | `VMProtect`, `Themida`, `Code Virtualizer` |
| Obfuscation / Mutation | Alters code structure, headers, or metadata without changing behavior | `ConfuserEx`, `Astral-PE`, `ZProtect`, `AxProtector`, `ASM Guard` |
| Protection / Licensing | Adds anti-tamper, anti-debug, and license key enforcement | `PELock`, `Enigma Protector`, `Obsidium`, `ASProtect 32`, `ASProtect 64` |
| Bundling | Packs multiple files, DLLs, or data into a single executable | `EXE Bundle`, `Smart Packer`, `BoxedApp Packer`, `Enigma Virtual Box` |
| In-memory loading | Loads and executes code from memory without writing to disk | `Amber`, `Ward`, `Pakr` |
| Evasion | Specifically designed to evade AV/EDR detection at runtime | `Andromeda`, `PEzoNG`, `ProtectMyTooling` |

Sources: [README.md:510-599]()

---

**Diagram: Packing Technique Taxonomy with Representative Packers**

```mermaid
flowchart LR
    ROOT["After 2010 Packers"]

    ROOT --> COMP["Compression"]
    ROOT --> CRYPT["Encryption"]
    ROOT --> VIRT["Virtualization"]
    ROOT --> OBFUS["Obfuscation"]
    ROOT --> PROT["Protection / Licensing"]
    ROOT --> BUNDLE["Bundling"]

    COMP --> UPX["UPX"]
    COMP --> MPRESS["MPRESS"]
    COMP --> Crinkler["Crinkler"]
    COMP --> Papaw["Papaw"]
    COMP --> Squishy["Squishy"]
    COMP --> zELF["zELF"]

    CRYPT --> ASPack["ASPack"]
    CRYPT --> ELFCrypt["ELFCrypt"]
    CRYPT --> Ezuri["Ezuri"]
    CRYPT --> hXORPacker["hXOR-Packer"]
    CRYPT --> Hyperion["Hyperion"]

    VIRT --> VMProtect["VMProtect"]
    VIRT --> Themida["Themida"]
    VIRT --> CodeVirtualizer["Code Virtualizer"]
    VIRT --> EnigmaVirtualBox["Enigma Virtual Box"]

    OBFUS --> ConfuserEx["ConfuserEx"]
    OBFUS --> AstralPE["Astral-PE"]
    OBFUS --> ZProtect["ZProtect"]
    OBFUS --> AxProtector["AxProtector"]

    PROT --> PELock["PELock"]
    PROT --> Obsidium["Obsidium"]
    PROT --> EnigmaProtector["Enigma Protector"]
    PROT --> ASProtect32["ASProtect 32"]
    PROT --> ASProtect64["ASProtect 64"]

    BUNDLE --> EXEBundle["EXE Bundle"]
    BUNDLE --> SmartPacker["Smart Packer"]
    BUNDLE --> BoxedAppPacker["BoxedApp Packer"]
```

Sources: [README.md:5-12](), [README.md:510-599]()

---

## Format and Platform Coverage

**Diagram: Selected After-2010 Packers Mapped to Target Formats**

```mermaid
flowchart TD
    subgraph WINPE["Windows PE / .NET"]
        UPX_P["UPX"]
        VMProtect_P["VMProtect"]
        Themida_P["Themida"]
        ASPack_P["ASPack"]
        MPRESS_P["MPRESS"]
        PEtite_P["PEtite"]
        ConfuserEx_P["ConfuserEx"]
        CodeVirt_P["Code Virtualizer"]
        AstralPE_P["Astral-PE"]
    end

    subgraph LINELF["Linux ELF"]
        UPX_E["UPX"]
        ELFCrypt_E["ELFCrypt"]
        Ezuri_E["Ezuri"]
        Papaw_E["Papaw"]
        zELF_E["zELF"]
        CodeVirt_E["Code Virtualizer"]
        Ward_E["Ward"]
    end

    subgraph MACHO["macOS Mach-O"]
        MPRESS_M["MPRESS"]
        CodeVirt_M["Code Virtualizer"]
        Pakr_M["Pakr"]
        OSXPacker_M["OS-X_Packer"]
    end

    subgraph MOBILE["Android / iOS"]
        APKProtect_A["APKProtect"]
        BangCle_A["BangCle"]
        DexGuard_A["DexGuard"]
        DexProtector_A["DexProtector"]
        LIAPP_A["LIAPP"]
    end
```

Sources: [README.md:510-599]()

---

## Full Packer Reference

### Windows PE and .NET

| Packer | Target | Technique | Notes |
|--------|--------|-----------|-------|
| `Alienyze` | PE Win32 | Protection | Advanced software protection for 32-bit executables [README.md:512]() |
| `Alternate EXE Packer` | PE EXE/DLL | Compression | Based on UPX 3.96 [README.md:513]() |
| `Amber` | PE EXE/DLL/SYS | In-memory loading | Position-independent reflective PE loader; supports in-memory native PE execution [README.md:514]() |
| `Andromeda` | PE | Evasion | Uses RunPE technique to evade AV mitigation [README.md:515]() |
| `Armadillo` | PE | Protection/Licensing | Incorporates license manager and PE wrapper [README.md:517]() |
| `ASM Guard` | PE native | Multi-technique | Compression, anti-reverse, DRM, optimized loader [README.md:518]() |
| `ASPack` | PE Win32 | Compression/Encryption | Protection against non-professional reverse engineering [README.md:519]() |
| `ASProtect 32` | PE 32-bit | Protection/Licensing | Built-in copy protection system [README.md:520]() |
| `ASProtect 64` | PE 64-bit / .NET | Protection/Licensing | Targets 64-bit and .NET applications [README.md:521]() |
| `Astral-PE` | PE x32/x64 | Obfuscation | Low-level headers and entry-point mutator [README.md:522]() |
| `AutoIT` | PE | Encryption | Legitimate executable encryption service [README.md:524]() |
| `AxProtector` | PE | Encryption/Protection | Injects anti-debug and anti-disassembly into software [README.md:525]() |
| `Bero` (`BEP`) | PE Win32 | Compression | BeRo EXE Packer for 32-bit Windows [README.md:528]() |
| `BIN-crypter` | EXE | Encryption | Protection against crackers and decompilers [README.md:529]() |
| `Code Virtualizer` | PE/ELF/Mach-O | Virtualization | Cross-platform; region-level code virtualization [README.md:530]() |
| `ConfuserEx` | .NET | Obfuscation | Open-source .NET protector [README.md:531]() |
| `Crinkler` | PE Windows | Compression | Compressing linker targeting few-kilobyte executables (demoscene) [README.md:532]() |
| `DarkCrypt` | General files | Encryption | Total Commander plugin; 100 algorithms, 5 modes [README.md:533]() |
| `DotBundle` | .NET | Compression/Encryption | Embeds .NET libraries; password protection [README.md:536]() |
| `DotNetZ` | .NET | Compression | Lightweight command-line .NET compressor [README.md:537]() |
| `ElecKey` | PE | Protection/Licensing | Complete software protection and license management suite [README.md:538]() |
| `Enigma Protector` | PE | Protection/Licensing | Executable licensing and protection [README.md:541]() |
| `Enigma Virtual Box` | PE Windows | Bundling/Virtualization | Application virtualization for Windows [README.md:542]() |
| `Eronona-Packer` | EXE Win32 | Packing | Simple Win32 EXE packer [README.md:543]() |
| `EXE Bundle` | PE32 | Bundling | Bundles application files into a single PE32 [README.md:545]() |
| `EXE Stealth` | PE | Compression/Encryption | Polymorphic anti-cracking protection [README.md:546]() |
| `hXOR-Packer` | PE | Compression/Encryption | Huffman compression combined with XOR encryption [README.md:550]() |
| `Hyperion` | PE | Encryption | PE crypter; see *Hyperion: Implementation of a PE-Crypter* [README.md:551]() |
| `LM-X License Manager` | PE | Protection/Licensing | Anti-piracy license enforcement [README.md:555]() |
| `MPRESS` | PE/.NET/Mach-O | Compression/Protection | LZMA compression; targets three formats [README.md:558]() |
| `NetCrypt` | .NET | Packing | Proof-of-concept runtime packer for .NET; educational [README.md:559]() |
| `.netshrink` | .NET (Win/Linux) | Compression | LZMA compression for .NET executables [README.md:560]() |
| `NPack` | PE 32/64-bit | Compression | Compresses EXE, DLL, OCX, SCR [README.md:561]() |
| `Obsidium` | PE 32/64-bit | Protection/Licensing | Anti-reverse-engineering for Windows software and games [README.md:562]() |
| `Origami` | .NET | Packing | Compresses .NET assemblies; abuses PE format for data storage [README.md:564]() |
| `PE-Packer` | PE Win32 | Packing | Simple 32-bit PE packer [README.md:569]() |
| `PE-Toy` | PE | Packing | PE file packer [README.md:570]() |
| `PELock` | PE Windows | Protection/Licensing | Anti-tamper with software license key management [README.md:571]() |
| `PePacker` | PE | Encryption | Encrypts `.text` section; appends decryption stub [README.md:572]() |
| `PEShield` | PE 32-bit | Encryption | Encrypts 32-bit Windows EXE files [README.md:573]() |
| `PESpin` | PE | Protection | No extended description [README.md:574]() |
| `PEtite` | PE Win32 | Compression | Free compressor for EXE/DLL on Windows 9x through 7+ [README.md:575]() |
| `PEzoNG` | PE Windows | Evasion | Automated framework generating stealth binaries with low AV detection [README.md:576]() |
| `PEzor` | PE/Shellcode | Packing | Open-source shellcode and PE packer [README.md:577]() |
| `ProtectMyTooling` | PE (wrapper) | Multi-technique | Chains multiple packers and obfuscators; red-team utility [README.md:579]() |
| `RapidEXE` | PE | Bundling | Converts PHP/Python scripts to standalone executables [README.md:580]() |
| `Silent-Packer` | PE/ELF | Packing | Pure-C packer supporting both ELF and PE [README.md:583]() |
| `Simple-PE32-Packer` | PE32 | Compression | Uses aPLib compression library [README.md:584]() |
| `SimpleDPack` | PE Windows | Packing | Educational tool for studying PE structure [README.md:585]() |
| `Smart Packer` | PE 32/64-bit | Bundling/Compression | Packs applications with DLLs and data files; no install required [README.md:586]() |
| `Squishy` | PE 32/64-bit | Compression | Designed for 64 KB demoscene productions [README.md:587]() |
| `theArk` | PE x86 | Packing | Windows x86 PE packer in C++ [README.md:588]() |
| `Themida` | PE | Virtualization | Converts x86 instructions to virtual instructions in randomized ISA [README.md:589]() |
| `UPX` | PE/ELF/multi | Compression | Ultimate Packer for eXecutables; multi-format; most widely referenced [README.md:590]() |
| `VirtualMachineObfuscationPoC` | PE | Virtualization | Proof-of-concept VM-based obfuscation [README.md:591]() |
| `VMProtect` | PE | Virtualization | Non-standard-architecture VM; extremely hard to analyze statically [README.md:592]() |
| `xorPacker` | PE | Encryption | XOR cipher applied to all PE files [README.md:594]() |
| `ZProtect` | PE | Obfuscation | Renames metadata entities; supports advanced obfuscation methods [README.md:599]() |

Sources: [README.md:512-599]()

---

### Linux ELF

| Packer | Target | Technique | Notes |
|--------|--------|-----------|-------|
| `Code Virtualizer` | ELF | Virtualization | Cross-platform; see also Windows PE entry [README.md:530]() |
| `ELF Packer` | ELF 64-bit | Encryption | Decrypts payload at runtime [README.md:539]() |
| `ELF-Encrypter` | ELF | Encryption | Multiple encryption algorithms [README.md:540]() |
| `ELF-Packer` | ELF x86_64 | Encryption | Polymorphic runtime code segment cryptor [README.md:544]() |
| `ELFCrypt` | ELF | Encryption | RC4 encryption [README.md:547]() |
| `ELFkickers` | ELF | Manipulation | Collection of ELF access and manipulation programs [README.md:548]() |
| `ELFuck` | ELF i386 | Packing | Based on sk2 by sd [README.md:549]() |
| `Ezuri` | ELF Linux | Encryption | Simple Linux ELF runtime crypter [README.md:550]() |
| `GzExe` | ELF (shell) | Compression | Wraps executable in a compressed shell script [README.md:552]() |
| `m0dern_p4cker` | ELF Linux | Packing | Linux-only modern ELF packer [README.md:556]() |
| `MidgetPack` | ELF | Packing | Comparable to `burneye` and `upx` [README.md:557]() |
| `oplzkwp` | ELF | Encryption | PRESENT cipher + blake244; on-the-fly payload encryption [README.md:563]() |
| `Papaw` | ELF | Compression | LZMA, Zstandard, or Deflate; permissive license [README.md:568]() |
| `pocrypt` | ELF64 Linux | Encryption | Naive proof-of-concept crypter [README.md:578]() |
| `ps2-packer` | ELF (PS2) | Compression | Creates packed ELF files for PlayStation 2 [README.md:581]() |
| `Silent-Packer` | ELF/PE | Packing | Pure-C packer; see also PE entry [README.md:583]() |
| `UPX` | ELF/PE/multi | Compression | See also PE entry [README.md:590]() |
| `Ward` | ELF | In-memory loading | Creates stealthy droppers; loads malicious ELFs in-memory [README.md:593]() |
| `Woody Wood Packer` | ELF | Encryption | Encrypts ELF and injects self-decryption code [README.md:595]() |
| `zELF` | ELF64 Linux x86_64 | Compression | 22 compression codecs; ML-based codec selection [README.md:597]() |

Sources: [README.md:530-597]()

---

### macOS Mach-O

| Packer | Target | Technique | Notes |
|--------|--------|-----------|-------|
| `Code Virtualizer` | Mach-O | Virtualization | Cross-platform; see also PE and ELF entries [README.md:530]() |
| `MPRESS` | Mach-O/PE/.NET | Compression/Protection | LZMA; see also PE/.NET entries [README.md:558]() |
| `OS-X_Packer` | Mach-O | Packing | Binary packer for the Mach-O file format [README.md:565]() |
| `Pakr` | Mach-O (macOS) | In-memory loading | In-memory packer for macOS Mach-O bundles [README.md:567]() |

Sources: [README.md:530](), [README.md:558](), [README.md:565-567]()

---

### Mobile (Android / iOS)

| Packer | Target | Technique | Notes |
|--------|--------|-----------|-------|
| `APKProtect` | Android APK | Encryption/Shell | Java and C++ protection [README.md:516]() |
| `BangCle` | Android DEX | Encryption | Loads encrypted DEX from memory dynamically [README.md:526]() |
| `DexGuard` | Android APK | Obfuscation | App obfuscation and security protocols [README.md:534]() |
| `DexProtector` | Android/iOS | Multi-layer RASP | Protects against static and dynamic analysis [README.md:535]() |
| `LIAPP` | Mobile (Android/iOS) | Protection | General mobile app security solution [README.md:554]() |

Sources: [README.md:516-554]()

---

## VM-Based Packers

Three packers in this section implement instruction virtualization — the strongest technique in common use. All three are commercial products from established vendors and appear in multiple academic papers.

| Packer | Vendor | Supported Platforms | ISA Property | Key Paper References |
|--------|--------|---------------------|-------------|----------------------|
| `VMProtect` | vmpsoft.com | Windows PE | Non-standard, fixed per build | *x64Unpack* [README.md:457]() |
| `Themida` | Oreans Technologies | Windows PE | Randomized per protection session | *UnThemida* [README.md:447]() |
| `Code Virtualizer` | Oreans Technologies | Windows PE, Linux ELF, macOS Mach-O | Custom per session | *Dealing with virtualization packers* [README.md:55]() |

**Diagram: VM-Based Packer Execution Architecture**

```mermaid
flowchart TD
    ORIG["Original Native x86/x64 Instructions"]
    TRANSLATE["Translation at Pack Time"]
    VMBYTECODE["Custom VM Bytecode\nnon-standard ISA stored in packed binary"]
    VMENGINE["Embedded VM Engine\ndispatcher plus handler table"]
    DISPATCH["VM Dispatcher\nfetches next bytecode instruction"]
    HANDLER["VM Handler\nexecutes one virtual instruction"]
    NATIVE["Native CPU\nexecutes non-virtualized regions"]

    ORIG --> TRANSLATE
    TRANSLATE --> VMBYTECODE
    TRANSLATE --> VMENGINE
    VMBYTECODE --> DISPATCH
    VMENGINE --> DISPATCH
    DISPATCH --> HANDLER
    HANDLER --> DISPATCH
    HANDLER --> NATIVE
```

Sources: [README.md:530](), [README.md:589](), [README.md:592]()

---

## Multi-Format and Widely Referenced Packers

### `UPX`

Listed at [README.md:590](). Open-source, supports PE, ELF, and many other formats. Supports lossless decompression via `upx -d` unless the packer header has been manually scrambled. Appears in the `PackingData` dataset [README.md:487]().

### `MPRESS`

Listed at [README.md:558](). Uses LZMA compression. Targets three different formats (PE, .NET executables, and macOS Mach-O). Referenced in the IDA Pro Bochs plugin documentation [README.md:828]().

### `ASPack`

Listed at [README.md:519](). Win32 PE compression and basic protection. Appears in the `PackingData` dataset [README.md:487]() alongside its companion tools `ASProtect 32` and `ASProtect 64`.

### `ProtectMyTooling`

Listed at [README.md:579](). Acts as a multi-packer orchestration wrapper. Chains other packers and obfuscators in sequence.

---

## Relationship to Datasets and Tools

Packers listed on this page are directly referenced in several datasets and tool evaluations:

- The `PackingData` dataset [README.md:487]() includes samples packed by `ASPack`, `MPRESS`, `UPX`, `PECompact`, and others.
- Detection tools such as `PEiD`, `DIE`, and `PyPackerDetect` (see [1.5.1]()) maintain signatures for these packers.
- Unpacking tools such as `Unipacker` and `MalUnpack` (see [1.5.2]()) target PE packers including `UPX` and `MPRESS`.

Sources: [README.md:487-488](), [README.md:786-803]()

---

# Page: Intermediate Packers (2000–2010)

# Intermediate Packers (2000–2010)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the packers listed in the **"Between 2000 and 2010"** section of the curated list [README.md:602-645](). These tools represent the growth era of executable packing, characterized by a shift from simple DOS-era compression toward sophisticated PE protection, RSA-based licensing systems, ELF encryption for Linux, and early instruction virtualization. For packers released after 2010, see [1.4.1 Modern Packers (After 2010)](1.4.1). For pre-2000 DOS-era tools, see [1.4.3 Historical Packers (Before 2000)](1.4.3).

---

## Era Characteristics

The 2000–2010 period saw the Windows Portable Executable (PE) format become the dominant packing target. This era introduced advanced obfuscation techniques such as polymorphic encryption and anti-debugging tricks designed to thwart the growing field of malware analysis.

**Packing Taxonomy Diagram** — techniques used by intermediate-era packers:

```mermaid
graph TD
    P["Between 2000 and 2010 Packers"]

    P --> COMPRESS["Compression\n20to4, FSG, Exe32Pack,\neXPressor, NSPack, RLPack,\nPECompact, mPack, sePACKER,\nUPack, WinUpack, XComp"]
    P --> ENCRYPT["Encryption / Crypting\nYoda Crypter, AverCryptor,\ncryptelf, CryptExec, HackStop,\nRSCC, RUCC, EXE Wrapper"]
    P --> PROTECT["Protection / Licensing\nACProtect, Sentinel HASP,\nTTProtect, tElock, EXECryptor,\nEXE Guarder, AT4RE Protector,\nYoda Protector"]
    P --> ELF_ENC["ELF Encryption (Linux)\nBurnEye, Shiva, cryptelf,\nCryptExec"]
    P --> VIRT["Virtualization\nx86.Virtualizer"]
    P --> COMPOUND["Compound (pack + protect)\nGHF Protector, NTPacker,\nAHPack"]
```

Sources: [README.md:602-645]()

---

## Complete Packer Reference

### Organized by Target Format

| Packer | Target Format | Primary Technique | Notable Features |
|---|---|---|---|
| `20to4` | PE (Win32) | Compression | Targets very small executables (~20 KB → <4 KB) [README.md:604]() |
| `ACProtect` | PE (Win32) | Protection | RSA-based registration key and unlock code [README.md:605]() |
| `AHPack` | PE, PE+ | Compression | Supports both 32-bit and 64-bit PE [README.md:606]() |
| `Application Protector` | PE (Win32) | Protection | General Windows application protection [README.md:607]() |
| `AT4RE Protector` | PE | Protection | ASM-written, minimal PE protector [README.md:608]() |
| `AverCryptor` | PE | Encryption | Hides files from antivirus engines [README.md:609]() |
| `BurnEye` | ELF (x86 Linux) | Encryption | ELF binary encryption, static binary [README.md:610]() |
| `ByteBoozer` | C64 | Compression | Commodore 64 executables only [README.md:611]() |
| `cryptelf` | ELF | Encryption | XOR-encrypts `.text` section, rewrites EP and `.note` segment [README.md:612]() |
| `CryptExec` | ELF | Encryption | On-demand function extraction at runtime [README.md:613]() |
| `EXE Guarder` | PE | Protection | Licensing + compression with password notice [README.md:614]() |
| `EXE Wrapper` | PE | Protection | Password-based execution control [README.md:615]() |
| `Exe32Pack` | PE (Win32 EXE, DLL) | Compression | Dynamic expansion on execution [README.md:616]() |
| `EXECryptor` | PE | Encryption/Protection | Anti-reverse engineering, anti-cracking [README.md:617]() |
| `ExeFog` | PE (Win32) | Compression | Simple PE packer [README.md:618]() |
| `eXPressor` | PE | Compression | Reduces EXE to approximately half original size [README.md:619]() |
| `FSG` | PE (Win32) | Compression | *Fast Small Good*; targets small executables [README.md:620]() |
| `GHF Protector` | PE | Compression/Protection | Built on `Morphine` and `AHPack` engines [README.md:621]() |
| `HackStop` | PE, COM | Encryption | Encrypter and protector [README.md:622]() |
| `Kkrunchy` | PE (Win32) | Compression | Targeted at 64 KB intro productions [README.md:623]() |
| `Laturi` | Mach-O (macOS) | Compression | Targets macOS 1k/4k/64k intros [README.md:624]() |
| `mPack` | PE (Win32) | Compression | Simple PE executable compressor [README.md:625]() |
| `NSPack` | PE (32/64-bit, DLL, OCX, SCR) | Compression | Broad PE family support [README.md:626]() |
| `NTPacker` | PE | Compression + Encryption | aPlib compression; optional XOR encryption [README.md:627]() |
| `PECompact` | PE (Win32) | Compression | Plug-in architecture for third-party protection [README.md:628]() |
| `RDMC` | PE | Compression | DMC algorithm [README.md:629]() |
| `RLPack` | PE (EXE, DLL) | Compression | Transparent compression, no functional change [README.md:630]() |
| `RSCC` | COM | Encryption | Polymorphic cryptor; files 300 B–60 KB [README.md:631]() |
| `RUCC` | COM, EXE | Compression | Based on `624` algorithm [README.md:632]() |
| `Sentinel HASP Envelope` | PE | Protection | Hardware-backed protection; anti-debug [README.md:633]() |
| `sePACKER` | PE | Compression | Compresses code section only [README.md:634]() |
| `Shiva` | ELF (Linux) | Encryption | ELF encryption under Linux [README.md:635]() |
| `tElock` | PE | Protection/Compression | Developer-oriented; size reduction [README.md:636]() |
| `TTProtect` | PE | Protection | Anti-modification, anti-decompilation [README.md:637]() |
| `UPack` | PE (Win32) | Compression | PE compressor [README.md:638]() |
| `UPX-Scrambler` | PE | Obfuscation | Scrambles UPX-packed files to prevent `-d` [README.md:639]() |
| `WinUpack` | PE (Win32) | Compression | GUI wrapper for `Upack` [README.md:640]() |
| `x86.Virtualizer` | PE (x86) | Virtualization | x86 instruction virtualization [README.md:641]() |
| `XComp` | PE32 | Compression | PE32 packer and rebuilder [README.md:642]() |
| `Yoda Crypter` | PE | Encryption | Polymorphic encryption; SoftICE detection; anti-dump [README.md:643]() |
| `Yoda Protector` | PE (Win32) | Protection | Open-source Windows 32-bit protector [README.md:644]() |

Sources: [README.md:604-644]()

---

### Technique Mapping to Code Entities

The following diagram bridges the natural language categories to the specific packer names catalogued in the list.

```mermaid
graph LR
    subgraph "Compression_Category"
        FSG["FSG"]
        PECompact["PECompact"]
        NSPack["NSPack"]
        RLPack["RLPack"]
        eXPressor["eXPressor"]
        UPack["UPack"]
        WinUpack["WinUpack"]
    end
    subgraph "Encryption_Category"
        YodaCrypter["Yoda Crypter"]
        AverCryptor["AverCryptor"]
        cryptelf["cryptelf"]
        Shiva["Shiva"]
        BurnEye["BurnEye"]
    end
    subgraph "Protection_Category"
        ACProtect["ACProtect"]
        SentinelHASP["Sentinel HASP Envelope"]
        TTProtect["TTProtect"]
        EXECryptor["EXECryptor"]
        YodaProtector["Yoda Protector"]
    end
    subgraph "Virtualization_Category"
        x86Virtualizer["x86.Virtualizer"]
    end
```

Sources: [README.md:604-644]()

---

## Highlighted Tools

### ACProtect
`ACProtect` ([README.md:605]()) targets Win32 PE executables. It is notable for using **RSA asymmetric cryptography** to create and verify registration keys, making it an early example of a commercially-oriented protection packer that integrates a full license key management system.

### BurnEye
`BurnEye` ([README.md:610]()) is one of the few ELF-targeting tools in this era. It is a static x86-Linux binary that encrypts ELF executables. It is a precursor to tools like `Shiva` and `cryptelf`. The `Dataset of Packed ELF` ([README.md:469]()) includes BurnEye-packed samples for research.

### FSG (Fast Small Good)
`FSG` ([README.md:620]()) is a compact Win32 PE compressor focused on minimizing size for small executables. It is frequently cited in research datasets such as `PackingData` ([README.md:487]()) as a representative packer of this decade.

### Yoda Crypter
`Yoda Crypter` ([README.md:643]()) combines multiple advanced techniques:
- Polymorphic encryption.
- SoftICE and debugger detection.
- Anti-dumping and anti-disassembling tricks.
- Import table encryption and PE header erasure.

### x86.Virtualizer
`x86.Virtualizer` ([README.md:641]()) provides **code virtualization**, translating native x86 instructions into a custom virtual instruction set. This technique became the standard for modern high-end protectors like `VMProtect` (see [1.4.1](1.4.1)).

---

## Relationship to Research Datasets

Many intermediate packers are used as benchmarks in the `Scientific Research` [README.md:144-453]() section.

**Dataset Association Diagram:**

```mermaid
graph TD
    D1["PackingData [README.md:487]"] --> P1["FSG"]
    D1 --> P2["PECompact"]
    D1 --> P3["Yoda Crypter"]
    D1 --> P4["NSPack"]
    D1 --> P5["RLPack"]
    
    D2["Dataset of Packed ELF [README.md:469]"] --> P6["BurnEye"]
    D2 --> P7["UPX (Intermediate Versions)"]
```

Sources: [README.md:469-487](), [README.md:604-644]()

---

## Transition to the Modern Era

The intermediate era concluded with the emergence of early virtualization (`x86.Virtualizer`) and complex multi-layered protection (`Yoda Crypter`). These tools laid the groundwork for the post-2010 era of "super-packers" like `Themida` and `VMProtect`. While many of these tools are no longer actively maintained, they remain critical for understanding the evolution of anti-analysis techniques and are still supported by modern detection tools like `DIE` and `Capa` [README.md:658-675]().

Sources: [README.md:602-645](), [README.md:658-675]()

---

# Page: Historical Packers (Before 2000)

# Historical Packers (Before 2000)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the packers catalogued in the repository's **Before 2000** era section of the curated list. These tools targeted DOS-era formats (`COM`, `EXE`/MZ) and early Windows formats (Win32 PE). For packers released after 2000, see [Intermediate Packers (2000–2010)]() and [Modern Packers (After 2010)](). For background on executable formats and packing concepts, see [1.1 Executable Packing Concepts]().

---

## Historical Context

The pre-2000 packing era spans roughly three phases:

- **Early DOS era (~1987–1992):** Disk space was expensive and executables needed to fit within tight memory constraints. Tools focused on lossless compression of `COM` and `EXE` (MZ) files. The stub loader became a standard pattern: compressed data + a small decompression routine prepended to the file.
- **Late DOS era (~1992–1996):** Growing software piracy motivated the addition of encryption, anti-debugging tricks, and integrity checks. Tools like `COMProtector`, `CrackStop`, and `ExeGuard` mixed compression with copy protection.
- **Early Win32 era (~1995–2000):** The Portable Executable (PE) format arrived with Windows NT and Windows 95. A new wave of tools — `Neolite`, `PCShrink`, `PE Diminisher`, `PE-Protector`, `WWPack`, `PKlite`, `Morphine` — adapted to PE structure. The aPLib compression library became widely used.

The defining characteristic of this era is **size reduction as the primary goal**, in contrast to the anti-analysis focus of post-2000 tools.

Sources: [README.md:648-709]()

---

## Executable Formats Targeted

The following diagram maps the main target binary formats to the specific packer entries catalogued in this era.

**Diagram: Target Format Coverage**

```mermaid
graph TD
  subgraph "DOS_Formats"
    COM["COM (flat binary)"]
    MZ["EXE / MZ (DOS segmented)"]
    SYS["SYS (device driver)"]
  end
  subgraph "Windows_Formats"
    PE32["PE32 (Win9x/NT)"]
  end

  COM --> aPack["aPack"]
  COM --> C624["624"]
  COM --> ABK["ABK Scrambler"]
  COM --> AEP["AEP"]
  COM --> LGLZ["LGLZ"]
  COM --> TinyProg["TinyProg"]
  COM --> XorCopy["XorCopy"]
  COM --> XORER["XORER"]
  COM --> T_Pack["T-Pack"]
  COM --> CCPro["CC Pro"]
  COM --> XPack["XPack"]
  COM --> TRAP["TRAP"]
  COM --> COMProtector["COMProtector"]

  MZ --> LzExe["LzExe"]
  MZ --> PKlite["PKlite"]
  MZ --> WWPack["WWPack"]
  MZ --> Pro_Pack["Pro-Pack"]
  MZ --> AXE["AXE"]
  MZ --> Crunch["Crunch"]
  MZ --> AINEXE["AINEXE"]
  MZ --> EPack["EPack"]
  MZ --> RERP["RERP"]
  MZ --> RJCrush["RJCrush"]
  MZ --> XPA["XPA"]
  MZ --> Vacuum["Vacuum"]

  SYS --> SysPack["SysPack"]

  PE32 --> Neolite["Neolite"]
  PE32 --> PCShrink["PCShrink"]
  PE32 --> PE_Diminisher["PE Diminisher"]
  PE32 --> PE_Protector["PE-Protector"]
  PE32 --> PEPack["PEPack"]
  PE32 --> PEBundle["PEBundle"]
  PE32 --> Morphine["Morphine"]
  PE32 --> SecuPack["SecuPack"]
  PE32 --> CEXE["CEXE"]
  PE32 --> XE["XE"]
  PE32 --> VGCrypt["VGCrypt"]
```

Sources: [README.md:648-709]()

---

## Classification by Primary Technique

Packers of this era are classified by their dominant operation. While many tools are hybrid, the diagram below associates the tools with their primary functional intent as described in the repository.

**Diagram: Technique-to-Packer Mapping**

```mermaid
graph LR
  subgraph "Compression_Focus"
    LzExe2["LzExe"]
    PKlite2["PKlite"]
    WWPack2["WWPack"]
    aPack2["aPack"]
    LGLZ2["LGLZ"]
    Shrinker2["Shrinker"]
    Neolite2["Neolite"]
    PCShrink2["PCShrink"]
    PE_Dim2["PE Diminisher"]
    TinyProg2["TinyProg"]
    Megalite2["Megalite"]
    PACK2["PACK"]
    Vacuum2["Vacuum"]
    T_Pack2["T-Pack"]
    C624_2["624"]
  end
  subgraph "Encryption_Obfuscation"
    AVPack2["AVPack"]
    COMProtector2["COMProtector"]
    CrackStop2["CrackStop"]
    Crunch2["Crunch"]
    ExeGuard2["ExeGuard"]
    Scorpion2["Scorpion"]
    TRAP2["TRAP"]
    Morphine2["Morphine"]
    VGCrypt2["VGCrypt"]
    JMCryptExe2["JMCryptExe"]
    ABK2["ABK Scrambler"]
    BIN_Lock2["BIN-Lock"]
    BitLok2["BitLok"]
    XorCopy2["XorCopy"]
    XORER2["XORER"]
    PIRIT2["$PIRIT"]
    Gardian2["Gardian Angel"]
  end
  subgraph "Hybrid_Protection"
    WWPack3["WWPack"]
    PE_Protector2["PE-Protector"]
    PEPack2["PEPack"]
    AINEXE2["AINEXE"]
    SecuPack2["SecuPack"]
    FSE2["FSE"]
    AEP2["AEP"]
    Mask2["Mask"]
  end
  subgraph "Bundling_Relocation"
    PEBundle2["PEBundle"]
    RERP2["RERP"]
    RJCrush2["RJCrush"]
    XE2["XE"]
  end
```

Sources: [README.md:648-709]()

---

## Full Catalog

The table below lists all packers from the **Before 2000** section [README.md:648-709]().

| Name | Target Format(s) | Primary Technique | Notable Detail |
|---|---|---|---|
| `32Lite` | Win32 EXE | Compression | For Watcom C/C++ compiled executables |
| `624` | DOS COM | Compression | COM files smaller than 25,000 bytes |
| `ABK Scrambler` | DOS COM | Encryption/Scrambling | Recoded from ABKprot |
| `AEP` | COM, EXE | Encoding + Protection | Addition Encode-Protective |
| `AINEXE` | DOS EXE | Compression | Part of the AIN Archiver suite |
| `aPack` | DOS COM, EXE | Compression | 16-bit real-mode executables |
| `AVPack` | COM, EXE | Encryption | Locks to a single PC; hardware-bound |
| `AXE` | DOS EXE | Compression | General program compression |
| `BIN-Lock` | DOS COM | Scrambling | Anti-reverse-engineering via scrambling |
| `BitLok` | COM, EXE | Protection | COM and EXE file protector |
| `CauseWay Compressor` | DOS EXE | Compression | Targets CauseWay DOS extender executables |
| `CC Pro` | COM, EXE | Compression | Compression utility |
| `CEXE` | Win32 EXE | Compression | Requires WinNT/2000; does not run on Win95/98 |
| `COMProtector` | DOS COM | Encryption + Anti-debug | Random encryption + anti-debugging tricks |
| `CrackStop` | DOS EXE | Protection | Security envelope against crackers |
| `Crunch` | COM, EXE | Encryption | File encryptor |
| `EPack` | DOS COM, EXE | Compression | Works with DOS and Win95 files |
| `ExeGuard` | DOS EXE | Protection + Anti-debug | Free protector; anti-debugging to prevent hacking |
| `EXELOCK 666` | DOS EXE | Protection | Copyright enforcement tool |
| `Fire-Pack` | — | Compression | Minimal documentation |
| `FSE` | COM, EXE | Protection | Final Fantasy Security Envelope; freeware |
| `Gardian Angel` | COM, EXE | Encryption + Anti-debug | Variety of anti-debugging tricks |
| `JMCryptExe` | DOS EXE | Encryption | DOS EXE encrypter |
| `LGLZ` | DOS COM, EXE | Compression | Uses modified LZ77 algorithm |
| `LzExe` | DOS EXE | Compression | One of the earliest DOS EXE compressors |
| `Mask` | DOS COM | Encryption + Anti-debug | Prevents cracking via encryption |
| `Megalite` | DOS EXE | Compression | MS-DOS executable compressor |
| `Mess` | COM, EXE | Protection | Freeware equivalent of HackStop |
| `Morphine` | PE (Win32) | Encryption | PE file encryption; also used in 2000–2010 era tooling |
| `Neolite` | Win32 EXE, DLL | Compression | 32-bit Windows executables and DLLs |
| `PACK` | EXE | Compression | Executable files compressor |
| `Pack-Ice` | — | Compression | Minimal documentation |
| `PCShrink` | Win9x/NT EXE | Compression | Uses the aPLib compression library |
| `PE Diminisher` | Win32 PE | Compression | Simple PE packer using aPLib |
| `PE-Protector` | Win9x/ME PE | Encryption + Protection | Strong protection against reverse engineering |
| `PEBundle` | Win32 PE | Bundling | Physically attaches DLLs to an executable |
| `PEPack` | Win32 PE | Compression | Based on code from PE-SHiELD |
| `PKlite` | DOS, Win EXE | Compression | PKWARE's compressor; widely known and referenced |
| `Pro-Pack` | DOS EXE | Compression | DOS executable compressor |
| `RERP` | EXE | Relocation | ROSE's EXE Relocation Packer |
| `RJCrush` | COM, EXE | Compression | Supports overlay compression |
| `Scorpion` | COM, EXE | Encryption + Protection | File encrypter/protector |
| `SecuPack` | Win32 EXE | Compression | Win32 executable compressor |
| `Shrinker` | DOS, Win16/32 | Compression | Up to 70% compression on 16-bit and 32-bit programs |
| `SPack` | — | Compression | Minimal documentation |
| `$PIRIT` | COM, EXE | Polymorphic Encryption | Polymorphic encryptor |
| `SysPack` | DOS SYS | Compression | Device driver compressor |
| `T-Pack` | DOS COM | Compression | LZ77; optimized for small files (e.g., BBS files) |
| `TinyProg` | COM, EXE | Compression | Combined COM and EXE compressor |
| `TRAP` | COM, EXE | Encryption + Protection | Encrypter and protector |
| `Vacuum` | DOS32 EXE | Compression | Runtime compressor for DOS32 executables |
| `VGCrypt` | Win PE | Encryption | PE crypter for Win95/98/NT |
| `WinLite` | Win EXE | Compression | Similar to PKlite/Diet/WWPack; targets DOS executables via Windows |
| `WWPack` | DOS EXE | Compression + Protection | Compresses relocation tables; optimizes headers; protects from hacking |
| `XE` | Win32 PE | Bundling/Rebuilding | PE32 image file packer and rebuilder |
| `XorCopy` | DOS COM | Encryption | XOR-based COM file encrypter |
| `XORER` | DOS COM | Encryption | XOR-based COM file encrypter |
| `XPA` | DOS EXE | Compression | DOS executable packer |
| `XPack` | COM, EXE, SYS | Compression | Supports EXE, COM, and SYS formats |

Sources: [README.md:648-709]()

---

## Notable Entries

### `LzExe`
One of the earliest and most referenced DOS EXE compressors [README.md:675](). It established the stub-based decompression pattern that most subsequent packers followed: a small decompression routine is prepended to the compressed payload.

### `PKlite`
Published by PKWARE (the authors of PKZIP), `PKlite` was one of the most widely deployed DOS executable compressors of the early 1990s [README.md:688](). It supported both DOS `COM` and `EXE` formats.

### `WWPack`
`WWPack` went beyond compression: it compressed relocation tables, optimized the file header, and included protection against reverse engineering [README.md:704](). This combination foreshadowed the approach taken by post-2000 tools such as `FSG` and `PECompact`.

### `COMProtector`
Specifically targets the DOS `COM` format and adds both random encryption and multiple anti-debugging tricks [README.md:663](). It represents an early instance of layered protection (obfuscation + anti-analysis).

### `$PIRIT`
A polymorphic encryptor for both `COM` and `EXE` formats [README.md:696](). Polymorphism — generating a different decryption stub on each packing run — is a key technique still used in modern malware.

### `Morphine`
Operates on the Win32 PE format [README.md:679](). It was later used as a component in `GHF Protector` [README.md:621]() from the 2000–2010 era. Its PE encryption approach influenced subsequent PE protectors.

### `PCShrink` and `PE Diminisher`
Both tools rely on the **aPLib** compression library [README.md:683-684](), which also appears as a standalone tool in the repository's Tools section [README.md:719](). This library became a standard compression backend for multiple packers.

Sources: [README.md:648-709](), [README.md:621](), [README.md:719]()

---

## Compression Algorithms in Use

The following table summarizes the compression and encoding algorithms that appear across Before 2000 packers.

| Algorithm | Tools Using It | Notes |
|---|---|---|
| LZ77 / LZ-derivative | `LzExe`, `LGLZ`, `T-Pack` | Foundational dictionary compression |
| aPLib | `PCShrink`, `PE Diminisher` | Also used by `NTPacker` in 2000–2010 era |
| XOR | `XorCopy`, `XORER` | Simple symmetric key obfuscation |
| Polymorphic encryption | `$PIRIT`, `COMProtector` | Variable decryption stub on each run |
| Custom/proprietary | `WWPack`, `PKlite`, `Vacuum` | Vendor-specific compression schemes |

Sources: [README.md:648-709](), [README.md:627]()

---

## Evolution into the 2000–2010 Era

**Diagram: Technique Lineage Across Eras**

```mermaid
timeline
  title "Packing Technique Progression"
  section "Before 2000"
    "Stub-based decompression" : "LzExe"
                              : "PKlite"
    "Anti-debugging tricks" : "COMProtector"
                           : "ExeGuard"
    "Polymorphic encryption" : "$PIRIT"
    "PE format support" : "Neolite"
                       : "Morphine"
  section "2000-2010"
    "PE compression mature" : "FSG"
                           : "PECompact"
    "ELF support" : "BurnEye"
                 : "Shiva"
    "Licensing/protection focus" : "ACProtect"
                                 : "EXECryptor"
  section "After 2010"
    "Virtualization" : "Themida"
                    : "VMProtect"
    "Cross-platform" : "UPX"
                    : "MPRESS"
```

Several design patterns from the Before 2000 era persist directly into later tools:
- The **stub-based decompression** pattern is still the basis of modern packers.
- `Morphine` from this era is explicitly referenced as a component engine in `GHF Protector` [README.md:621]().
- The **aPLib library** first used in `PCShrink` appears in `NTPacker` [README.md:627]() from the 2000–2010 era.

Sources: [README.md:602-709](), [README.md:621](), [README.md:627]()

---

## Reference Archives

Three archival collections in the Tools section are particularly relevant to this era:

| Archive | Description | Coverage |
|---|---|---|
| `Defacto2 Packers Archive` | 460 binary and data file packers for MS-DOS and Windows32 [README.md:736]() | 1990s and 2000s |
| `Defacto2 Analyzers Archive` | 60 binary file analysers for MS-DOS and Windows32 [README.md:737]() | 1990s and 2000s |
| `Defacto2 Unpackers Archive` | 152 binary file unpackers for MS-DOS and Windows32 [README.md:738]() | 1990s and 2000s |

Many of the Before 2000 packers link directly to the **Defacto2** archive or the **SAC** (Slovak Antivirus Center) archive as their canonical source.

Sources: [README.md:736-738](), [README.md:648-709]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page introduces the **Tools** section of the [awesome-executable-packing](https://github.com/packing-box/awesome-executable-packing) curated list. It covers software tools used in the analysis, detection, unpacking, and instrumentation of packed executables. This page serves as a high-level landing page and category overview; detailed per-tool documentation is found in the child pages:

- **[Detection and Identification Tools](#1.5.1)** — tools that identify whether an executable is packed and which packer was used.
- **[Unpacking Tools](#1.5.2)** — tools that recover the original code from a packed executable.
- **[Analysis Frameworks](#1.5.3)** — general-purpose binary analysis and instrumentation libraries used in packing research.

For background on the packing operations these tools are designed to reverse or detect (bundling, compression, encoding, encryption, mutation, protection, virtualization), see [Executable Packing Concepts](#1.1). For information on the datasets used in conjunction with many of these tools, see [Datasets](#1.3).

---

## Overview

The Tools section in [README.md:714-834]() is a comprehensive alphabetical list of over 120 entries. Each entry follows a standardized format:

```
- [ToolName](url) - Short description.
```

The tools span four functional roles:

| Role | Purpose | Child Page |
|---|---|---|
| Detection & Identification | Determine if and how a binary is packed | [Detection and Identification Tools](#1.5.1) |
| Unpacking | Extract the original executable from its packed form | [Unpacking Tools](#1.5.2) |
| Analysis Frameworks | Binary instrumentation, disassembly, format parsing, rule generation | [Analysis Frameworks](#1.5.3) |
| Supporting Utilities | PE editors, decompilers, archive collections, sandboxes | (covered across [1.5.1]–[1.5.3]) |

---

## Tool Categories in Context

**Title: Tool Categories in the Packing Analysis Pipeline**

```mermaid
flowchart TD
    PACKED["Packed Executable"]

    subgraph DETECT ["Detection (page 1.5.1)"]
        direction TB
        D1["PEiD / DIE / APKiD"]
        D2["PyPackerDetect / Capa"]
        D3["REMINDer / Bintropy"]
        D4["TrID / EXEInfo-PE"]
    end

    subgraph UNPACK ["Unpacking (page 1.5.2)"]
        direction TB
        U1["Unipacker / MalUnpack"]
        U2["de4dot / de4js"]
        U3["OmniUnpack / EtherUnpack"]
        U4["GUnpacker / Quick Unpack"]
    end

    subgraph FRAMEWORK ["Analysis Frameworks (page 1.5.3)"]
        direction TB
        F1["Angr / Triton / DynamoRIO"]
        F2["LIEF / Capstone / Pin"]
        F3["PANDA / BitBlaze"]
        F4["yarGen / YARA"]
    end

    PACKED --> DETECT
    PACKED --> UNPACK
    PACKED --> FRAMEWORK
    DETECT -- "is it packed?" --> RESULT1["Packer identity"]
    UNPACK -- "recover OEP" --> RESULT2["Unpacked binary"]
    FRAMEWORK -- "instrument / parse" --> RESULT3["Features / rules / traces"]
```

Sources: [README.md:714-834]()

---

## Category Summary

**Title: Tool Entries Mapped to Identifiers in README.md**

```mermaid
graph LR
    subgraph DET ["Detection (1.5.1)"]
        direction TB
        PEiD["PEiD"]
        DIE["DIE"]
        APKiD["APKiD"]
        Bintropy["Bintropy"]
        Capa["Capa"]
        PyPackerDetect["PyPackerDetect"]
        REMINDer["REMINDer"]
        EXEInfoPE["EXEInfo-PE"]
        PackerID["PackerID / PackID"]
        PROTECTiONiD["PROTECTiON iD"]
    end

    subgraph UNP ["Unpacking (1.5.2)"]
        direction TB
        Unipacker["Unipacker"]
        MalUnpack["MalUnpack"]
        de4dot["de4dot"]
        de4js["de4js"]
        EtherUnpack["EtherUnpack"]
        OmniUnpack["OmniUnpack"]
        PINdemonium["PINdemonium"]
        VMHunt["VMHunt"]
        AndroidUnpacker["Android Unpacker"]
        AppSpear["AppSpear"]
    end

    subgraph FWK ["Frameworks (1.5.3)"]
        direction TB
        Angr["Angr"]
        DynamoRIO["DynamoRIO"]
        LIEF["LIEF"]
        Triton["Triton"]
        Capstone["Capstone"]
        Pin["Pin"]
        PANDA["PANDA"]
        yarGen["yarGen"]
        RetDec["RetDec"]
        DSFF["DSFF"]
    end
```

Sources: [README.md:716-833]()

---

## Breakdown by Category

### Detection and Identification Tools

These tools answer the question: *is this executable packed, and if so, which packer was used?* They operate primarily through signature databases, heuristics, entropy analysis, or file structure inspection.

| Tool | Primary Method | Format(s) |
|---|---|---|
| `PEiD` | Signature database | PE |
| `DIE` (Detect It Easy) | Signature + heuristic | PE, ELF, Mach-O |
| `APKiD` | Signature + heuristic | APK/DEX (Android) |
| `Capa` | Rule-based capability detection | PE, ELF, .NET |
| `Bintropy` | Entropy analysis | Any binary |
| `PyPackerDetect` | Header + section heuristics | PE |
| `REMINDer` | Entropy at entry point + WRITE attribute | PE |
| `EXEInfo-PE` | Signature scanning | PE |
| `TrID` | Binary signature matching | Any file type |

For details, see [Detection and Identification Tools](#1.5.1).

Sources: [README.md:718](), [README.md:723](), [README.md:727](), [README.md:739](), [README.md:745](), [README.md:786-788](), [README.md:801-803](), [README.md:807](), [README.md:820]()

---

### Unpacking Tools

These tools recover the original, pre-packed executable. They operate through emulation, dynamic binary instrumentation (DBI), OEP (Original Entry Point) detection, memory dump analysis, or format-specific deobfuscation.

| Tool | Approach | Target |
|---|---|---|
| `Unipacker` | Emulation-based generic unpacking | Windows PE |
| `MalUnpack` | Dynamic unpacking via PE-sieve | PE |
| `de4dot` | Static deobfuscation | .NET |
| `de4js` | Static deobfuscation | JavaScript |
| `EtherUnpack` | Hardware virtualization-based | PE (Windows) |
| `OmniUnpack` | Real-time execution monitoring | PE |
| `PINdemonium` | PIN-based DBI unpacking | PE |
| `VMHunt` | Virtualization trace analysis | PE (32-bit) |

For details, see [Unpacking Tools](#1.5.2).

Sources: [README.md:716](), [README.md:724](), [README.md:734-735](), [README.md:743](), [README.md:748](), [README.md:760](), [README.md:768](), [README.md:771](), [README.md:796](), [README.md:823-824]()

---

### Analysis Frameworks

These are general-purpose binary analysis and instrumentation platforms. They provide the primitives used to build custom detection or unpacking tooling, extract features from binaries, or perform symbolic and dynamic analysis.

| Tool | Type | Primary Use in Packing Context |
|---|---|---|
| `Angr` | Symbolic execution framework | Automated analysis, OEP finding |
| `DynamoRIO` | Dynamic binary instrumentation | Runtime code transformation/monitoring |
| `LIEF` | Format parsing library | Parse and modify PE, ELF, Mach-O, DEX |
| `Triton` | Dynamic binary analysis library | Symbolic analysis of packed code |
| `Capstone` | Disassembly framework | Disassembly of unpacked code regions |
| `Pin` | DBI framework (Intel) | Instrumentation for unpacking analysis |
| `YARA` | Pattern matching tool | Signature-based packer identification |

For details, see [Analysis Frameworks](#1.5.3).

Sources: [README.md:717](), [README.md:741](), [README.md:756](), [README.md:821](), [README.md:728](), [README.md:795](), [README.md:827]()

---

## Tool Relationship to Executable Formats

Most tools in this section target specific executable formats. The table below summarizes format coverage across the list.

| Format | Representative Tools |
|---|---|
| PE (Windows) | `PEiD`, `DIE`, `Capa`, `Unipacker`, `MalUnpack`, `de4dot`, `CFF Explorer`, `Pefile`, `PE-bear` |
| ELF (Linux) | `DIE`, `Capa`, `LIEF`, `Angr` |
| Mach-O (macOS) | `DIE`, `LIEF` |
| DEX/APK (Android) | `APKiD`, `AppSpear`, `PackerGrind`, `Android Unpacker`, `LIEF` |
| .NET | `de4dot`, `Capa`, `CFF Explorer` |
| JavaScript | `de4js` |
| Any binary | `Bintropy`, `TrID`, `Capstone`, `Triton`, `YARA` |

Sources: [README.md:714-834]()

---

# Page: Detection and Identification Tools

# Detection and Identification Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the tools listed in the `awesome-executable-packing` repository that are specifically used to **detect whether an executable is packed** and/or **identify which packer was used**. Tools are drawn from the `:wrench: Tools` section of [README.md:714-834]().

This page does not cover:
- Tools primarily designed to unpack executables (see page [1.5.2]())
- General binary analysis and instrumentation frameworks (see page [1.5.3]())
- YARA rule generators (see page [1.5.3]())

---

## Detection Approaches

Detection tools generally operate on one or more of the following strategies:

| Approach | Description | Typical Signal |
|---|---|---|
| **Signature-based** | Matches byte patterns or metadata against a database of known packer signatures | Entry-point bytes, section names, import table patterns |
| **Entropy-based** | Measures randomness in file sections; high entropy suggests compression or encryption | Shannon entropy of `.text`, entry section, or whole file |
| **Structural heuristic** | Inspects PE/ELF header fields for anomalous values | Mismatched section sizes, unusual entry point offset |
| **Capability-based** | Identifies behaviors or code patterns associated with packing stubs | API call patterns, self-modification indicators |
| **ML-based** | Classifies executables using models trained on labeled packed/unpacked samples | Feature vectors derived from headers, sections, or byte n-grams |
| **Dynamic** | Monitors execution to detect packing stubs at runtime | Memory write patterns, OEP detection after stub execution |

---

## Tool Inventory

The following table covers all detection and identification tools catalogued in [README.md:714-834]().

| Tool | Format(s) Supported | Primary Approach | Notes |
|---|---|---|---|
| `APKiD` | APK (Android) | Signature-based | PEiD equivalent for Android; detects packers, protectors, obfuscators |
| `Bintropy` | PE, ELF, others | Entropy-based | Estimates likelihood of compressed/encrypted bytes |
| `Capa` | PE, ELF, .NET | Capability-based | Identifies capabilities via MITRE ATT&CK–aligned rules |
| `ChkEXE` | EXE, COM (DOS) | Signature-based | Identifies DOS-era packers, crypters, and protectors |
| `DIE` (Detect It Easy) | PE, ELF, Mach-O, others | Signature + heuristic | Broad format support; extensible via scripts |
| `EXEInfo-PE` | PE | Signature-based | Fast detector for PE files |
| `ExeScan` | EXE, COM | Signature-based | Detects protectors, packers, converters, and compilers |
| `GetTyp` | DOS executables | Signature-based | String/byte-code–based format detection |
| `Manalyze` | PE | Structural heuristic | Plugin architecture; flags suspicious PE attributes |
| `MRC` (Mandiant Red Curtain) | PE | Heuristic + scoring | Scores suspiciousness based on a criteria set |
| `PackerID` | PE | Signature-based | Fork of `packerid.py`; uses PEiD signature database |
| `PackID` | Multi-platform | Signature-based | Uses the same database syntax as PEiD |
| `PE Detective` | PE | Signature-based | Scans single files or directories; generates reports |
| `PEFrame` | PE | Structural heuristic | Static analysis with anomaly flagging |
| `PEiD` | PE | Signature-based | Original packed executable identifier; widely referenced |
| `PEiD (CLI)` | PE | Signature-based | Python reimplementation; includes signature creation utility |
| `PEiD (yara)` | PE | Signature-based (YARA) | PEiD reimplemented over YARA rules |
| `PEscan` | PE | Structural heuristic | CLI scan of PE construction details |
| `PROTECTiON iD` | PE | Signature-based | Signature scanner for protectors and packers |
| `PyPackerDetect` | PE | Heuristic | Small Python script/library |
| `PyPackerDetect (refactored)` | PE | Heuristic | Full Python package with console entry point |
| `PyPeid` | PE | Signature-based (YARA) | Yet another PEiD implementation via `yara-python` |
| `RDG Packer Detector` | PE | Signature-based | Standalone packer detection tool |
| `REMINDer` | PE | Entropy + structural | Detection based on entry-point section entropy and WRITE attribute |
| `TrID` | Generic | Signature-based | Binary signature–based file type identification |
| `Unpckarc` | PE (DOS/Win32) | Heuristic | Multiple heuristics; legacy tool |

---

## PEiD Ecosystem

PEiD is the most widely referenced detection tool in this list; several independent reimplementations exist. The diagram below maps the tools in the PEiD lineage to their implementations.

**PEiD Tool Lineage**

```mermaid
graph TD
    PEID_ORIG["PEiD (original)\nClosed-source, archived\nSignature .db files"]
    PEID_CLI["PEiD (CLI)\ngithub: dhondta/peid\nPython package + console script\nIncludes signature creation"]
    PEID_YARA["PEiD (yara)\ngithub: K-atc/PEiD\nReplaces .db with YARA rules"]
    PYPEID["PyPeid\ngithub: FFRI/pypeid\nyara-python based\nFFRI implementation"]
    PACKERID["PackerID\ngithub: sooshie/packerid\nFork of packerid.py\nAdditional output formats + disassembly"]
    PACKID["PackID\ngithub: mesaleh/PackiD\nMultiplatform\nSame database syntax as PEiD"]
    SIGDB["PEiD Signature Database\n(.db format)"]
    YARA_RULES["YARA Rules\n(.yar format)"]

    PEID_ORIG --> SIGDB
    PEID_ORIG --> PEID_CLI
    PEID_ORIG --> PEID_YARA
    PEID_ORIG --> PACKERID
    PEID_ORIG --> PACKID
    PEID_CLI --> SIGDB
    PEID_YARA --> YARA_RULES
    PYPEID --> YARA_RULES
    PACKERID --> SIGDB
    PACKID --> SIGDB
```

Sources: [README.md:786-788](), [README.md:772-773]()

---

## Entropy-Based Detection Tools

Entropy-based tools do not require a signature database. They measure the Shannon entropy of file regions to infer whether content has been compressed or encrypted.

**Entropy-Based Tool Architecture**

```mermaid
flowchart LR
    INPUT["Executable File\n(PE / ELF / other)"]

    subgraph BINTROPY["Bintropy\ngithub: dhondta/bintropy"]
        BIN_PARSE["Parse binary segments"]
        BIN_ENTROPY["Compute per-segment entropy"]
        BIN_SCORE["Estimate packed likelihood"]
    end

    subgraph REMINDER["REMINDer\ngithub: packing-box/reminder"]
        REM_EP["Locate entry-point section"]
        REM_ENT["Measure section entropy"]
        REM_WRITE["Check WRITE attribute"]
        REM_DECISION["Packed / Not Packed decision"]
    end

    INPUT --> BINTROPY
    INPUT --> REMINDER
    BIN_PARSE --> BIN_ENTROPY --> BIN_SCORE
    REM_EP --> REM_ENT --> REM_WRITE --> REM_DECISION
```

Sources: [README.md:723](), [README.md:807]()

Key distinctions:
- `Bintropy` computes entropy across all binary segments and produces a probability estimate [README.md:723]().
- `REMINDer` focuses specifically on the **entry-point section** and additionally checks the `WRITE` flag on that section, making it sensitive to self-modifying unpacking stubs [README.md:807]().

---

## Tool Detail: DIE (Detect It Easy)

`DIE` ([README.md:739]()) is one of the most feature-complete identification tools in this list. It supports a broad range of formats beyond PE, including ELF and Mach-O. Detection logic is expressed in embedded scripts, making it extensible without recompiling.

- Repository: `horsicq/DIE-engine`
- Approach: Signature-based with scriptable heuristics
- Formats: PE, ELF, Mach-O, and others
- Comparable to `PEiD` but with broader format coverage and active maintenance [README.md:739-741]().

---

## Tool Detail: APKiD

`APKiD` ([README.md:718]()) applies PEiD-style packer identification to Android APK files. It detects packers, protectors, and obfuscators and is described in the README as *"PEiD for Android."*

- Repository: `rednaga/APKiD`
- Format: APK (Android)
- Approach: Signature-based, targeting DEX-level packing patterns [README.md:718-720]().
- Detects: packers, protectors, obfuscators, and oddities

---

## Tool Detail: Capa

`Capa` ([README.md:727]()) differs from signature-only tools by mapping detected **code capabilities** (rather than raw byte patterns) to the MITRE ATT&CK framework. It supports PE, ELF, and .NET files.

- Repository: `mandiant/capa`
- Formats: PE, ELF, .NET [README.md:727-729]().
- Approach: Rule-driven capability identification
- Output: ATT&CK technique IDs, MBC behaviors, and capability names
- Relevant techniques include `T1027.002` (Software Packing), which is documented in [README.md:82-83]()

---

## Tool Detail: PyPackerDetect

Two versions are listed:

| Entry | Repository | Description |
|---|---|---|
| `PyPackerDetect` | `cylance/PyPackerDetect` | Original small Python script/library |
| `PyPackerDetect (refactored)` | `dhondta/PyPackerDetect` | Full Python package rewrite with console script |

Both are restricted to PE files and use heuristic structural checks rather than a signature database [README.md:801-802]().

---

## Detection Approach Comparison

The diagram below maps detection tools to the detection approach they use, using tool names as listed in the README.

**Tools by Detection Method**

```mermaid
graph TD
    subgraph SIG["Signature-Based"]
        PEID["PEiD"]
        PEID_CLI["PEiD_CLI"]
        PEID_YARA["PEiD_yara"]
        PYPEID["PyPeid"]
        PACKERID["PackerID"]
        PACKID["PackID"]
        DIE["DIE"]
        PROT_ID["PROTECTiON_iD"]
        TRID["TrID"]
        CHKEXE["ChkEXE"]
        EXESCAN["ExeScan"]
        GETTYP["GetTyp"]
        RDG["RDG_Packer_Detector"]
        APKID["APKiD"]
        EXEINFOPE["EXEInfo-PE"]
    end

    subgraph ENT["Entropy-Based"]
        BINTROPY["Bintropy"]
        REMINDER["REMINDer"]
    end

    subgraph HEUR["Structural Heuristic"]
        PYPACKERDETECT["PyPackerDetect"]
        MANALYZE["Manalyze"]
        PESCAN["PEscan"]
        UNPCKARC["Unpckarc"]
        PEFRAME["PEFrame"]
        PE_DETECTIVE["PE_Detective"]
    end

    subgraph CAP["Capability-Based"]
        CAPA["Capa"]
    end

    subgraph SCORE["Scoring / ML"]
        MRC["MRC"]
    end
```

Sources: [README.md:718](), [README.md:723](), [README.md:727](), [README.md:731](), [README.md:739](), [README.md:745-746](), [README.md:749](), [README.md:755](), [README.md:761](), [README.md:762](), [README.md:772-773](), [README.md:780](), [README.md:785-788](), [README.md:791](), [README.md:799](), [README.md:801-803](), [README.md:805](), [README.md:807](), [README.md:820](), [README.md:825]()

---

## Format Coverage

| Format | Covered By |
|---|---|
| PE (Win32/Win64) | PEiD, PEiD (CLI), PEiD (yara), PyPeid, PackerID, PackID, DIE, PROTECTiON iD, EXEInfo-PE, Manalyze, PEscan, PEFrame, PE Detective, Bintropy, REMINDer, PyPackerDetect, MRC, Capa, TrID, RDG Packer Detector |
| ELF | DIE, Capa, Bintropy, TrID |
| Mach-O | DIE, Bintropy, TrID |
| .NET | Capa, PEiD (CLI) |
| APK (Android) | APKiD |
| DOS EXE/COM | ChkEXE, ExeScan, GetTyp, Unpckarc |

Sources: [README.md:714-834]()

---

## Relationship to the Broader Tools Section

Detection and identification tools sit at the beginning of the analysis pipeline. Their output (packed/not packed, packer name) feeds downstream into unpacking tools (see page [1.5.2]()) and analysis frameworks (see page [1.5.3]()).

**Detection Tools in the Analysis Pipeline**

```mermaid
flowchart LR
    EXE["Executable\n(PE / ELF / APK / ...)"]

    subgraph DETECT["Detection and Identification (this page)"]
        SIG_TOOLS["Signature tools\nPEiD, DIE, APKiD, PackerID"]
        ENT_TOOLS["Entropy tools\nBintropy, REMINDer"]
        HEUR_TOOLS["Heuristic tools\nPyPackerDetect, Manalyze"]
        CAP_TOOLS["Capability tools\nCapa"]
    end

    RESULT_PACKED["Verdict: Packed\n+ Packer name (if identified)"]
    RESULT_CLEAN["Verdict: Not Packed"]

    UNPACK["Unpacking Tools\n(see 1.5.2)"]
    ANALYSIS["Analysis Frameworks\n(see 1.5.3)"]

    EXE --> SIG_TOOLS
    EXE --> ENT_TOOLS
    EXE --> HEUR_TOOLS
    EXE --> CAP_TOOLS

    SIG_TOOLS --> RESULT_PACKED
    ENT_TOOLS --> RESULT_PACKED
    HEUR_TOOLS --> RESULT_PACKED
    CAP_TOOLS --> RESULT_PACKED
    SIG_TOOLS --> RESULT_CLEAN
    ENT_TOOLS --> RESULT_CLEAN
    HEUR_TOOLS --> RESULT_CLEAN

    RESULT_PACKED --> UNPACK
    UNPACK --> ANALYSIS
    RESULT_CLEAN --> ANALYSIS
```

Sources: [README.md:714-834]()

---

# Page: Unpacking Tools

# Unpacking Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents tools from [README.md:714-834]() that **unpack, decompress, decrypt, or deobfuscate** packed executables to recover the original code or payload. These tools are used after a packed sample is identified and before deeper static or dynamic analysis of the recovered binary.

For tools that *identify* which packer was used without performing extraction (PEiD, DIE, APKiD, Capa, PyPackerDetect), see [Detection and Identification Tools (1.5.1)](). For general-purpose binary analysis frameworks that many unpacking tools build on (Angr, DynamoRIO, LIEF, Intel Pin), see [Analysis Frameworks (1.5.3)](). For definitions of OEP, unpacking stub, and related packing operations, see [Executable Packing Concepts (1.1)]().

---

## Unpacking Approaches

All unpacking tools must solve the same core problem: detecting when the unpacking stub has finished recovering the original code in memory, and capturing that code. Tools differ in *how* the stub is executed and *how* the stub-to-original-code boundary is detected.

| Approach | Execution Method | Detection Signal | Limitations |
|---|---|---|---|
| **Emulation** | Software CPU emulator (Unicorn Engine, Bochs) | Code execution in a previously-written region | May not simulate all OS API calls |
| **DBI** | Instrumented native execution (Intel PIN, DynamoRIO) | Write-then-execute memory access pattern | Overhead; vulnerable to anti-instrumentation |
| **Memory monitoring** | Native execution with OS/VM hooks | Write-then-execute memory access pattern | Vulnerable to anti-hooking and anti-dumping |
| **OEP detection** | Native or emulated execution | Control transfer outside the stub region | Requires identifying stub boundaries |
| **Static analysis** | No execution; binary parsing and heuristics | N/A | Only feasible for known, simple packer formats |
| **Format-specific** | Varies | Format or packer-specific signals | Narrow applicability |

Sources: [README.md:714-834]()

### Figure 1: Generic Unpacking Pipeline

**The generic unpacking workflow from packed binary to reconstructed executable**

```mermaid
flowchart LR
    DET["Packer Detection\n(see 1.5.1)"] -.-> PACKED["Packed Executable"]
    PACKED --> STUB["Unpacking Stub Executes"]
    STUB --> DECRP["Original Code\nDecrypted in Memory"]
    DECRP --> OEP_R["OEP Reached"]
    OEP_R --> MDUMP["Memory Dump"]
    MDUMP --> IATFIX["IAT Reconstruction"]
    IATFIX --> RESULT["Reconstructed Executable"]
    RESULT -.-> ANAL["Binary Analysis\n(see 1.5.3)"]
```

Sources: [README.md:714-834]()

---

## Tool Categories

### Emulation-Based Unpackers

Emulation-based tools run the unpacking stub inside a software CPU emulator. No native malware code executes on the host, making this approach safe for live samples.

**`unipacker`** [README.md:823]()
Automatic and platform-independent unpacker for Windows PE binaries. Uses the Unicorn Engine to emulate execution of the unpacking stub. Supports common packers including UPX, MPRESS, FSG, and PEtite. Maintained at `github.com/unipacker/unipacker`.

**`PackerBreaker`** [README.md:770]()
Unpack, decompress, and decrypt programs using advanced emulation technology. Applies multiple heuristics during emulation to detect when the original code is available.

**`VMUnpacker`** [README.md:831]()
Unpacker based on virtual machine technology. Targets executables packed with VM-based protectors by running an internal virtual machine during the unpacking phase.

**`Pandora's Bochs`** [README.md:777]()
Extension to the Bochs PC emulator that monitors execution of unpacking stubs and extracts the original code by observing memory state at stub completion. Available at `0x0badc0.de/gitweb?p=bochs/.git`.

Sources: [README.md:770](), [README.md:777](), [README.md:823](), [README.md:831]()

---

### DBI-Based Unpackers

Dynamic Binary Instrumentation (DBI) tools instrument native execution at the instruction level using frameworks such as Intel PIN or DynamoRIO. They monitor for write-then-execute memory patterns with high fidelity.

**`PINdemonium`** [README.md:796]()
Unpacker for PE files built on Intel PIN. Uses PIN's instrumentation API to trace memory writes and detect when written regions become executed, then dumps the unpacked payload. Available at `github.com/Phat3/PINdemonium`.

**`OmniUnpack`** [README.md:768]()
Fast, generic, and safe unpacking by monitoring execution in real-time and detecting removed layers of packing. Referenced at `doi.org/10.1109/ACSAC.2007.15`.

Sources: [README.md:768](), [README.md:796]()

---

### Generic Memory-Monitoring Unpackers

These tools execute the binary natively (or in a controlled environment) and monitor for the characteristic write-then-execute memory access pattern that signals unpacking completion.

**`MalUnpack`** [README.md:760]()
Dynamic unpacker based on `PE-sieve`. Monitors PE-mapped memory for execution of newly written code and dumps the unpacked payload. Available at `github.com/hasherezade/mal_unpack`.

**`EtherUnpack`** [README.md:743]()
Precision universal automated unpacker, described as the successor of PolyUnpack. Uses hardware virtualization extensions for transparent monitoring without modifying the target process. Available at `ether.gtisc.gatech.edu/web_unpack`.

**`BinUnpack`** [README.md:724]()
Unpacking approach free from tedious memory access monitoring, introducing very small runtime overhead. Referenced at `dl.acm.org/doi/10.1145/3243734.3243771`.

**`Renovo`** [README.md:809]()
Built on TEMU, the dynamic analysis component of BitBlaze. Detects execution of newly-generated code by monitoring memory writes after the program starts. Referenced at `dl.acm.org/doi/10.1145/1314389.1314399`.

**`Justin`** [README.md:754]()
Just-In-Time AV scanning; a generic unpacking solution. Described at `doi.org/10.1007/978-3-540-87403-4_6`.

**`PolyUnpack`** [README.md:797]()
Implementation of the general approach for extracting the original hidden code of PE files without any heuristic assumptions. Available at `github.com/PlatonovIvan/PolyUnpack`.

**Other generic unpackers:**

| Tool | Description | Notes |
|---|---|---|
| `FUU` [README.md:748]() | Fast Universal Unpacker | `github.com/crackinglandia/fuu` |
| `Quick Unpack` [README.md:804]() | Generic unpacker that facilitates the unpacking process | |
| `UU` [README.md:826]() | Universal Unpacker | SAC archive |
| `UUP` [README.md:829]() | Universal exe-file UnPacker | SAC archive |
| `Uundo` [README.md:827]() | Universal Undo — Universal Unpacker | SAC archive |

Sources: [README.md:724](), [README.md:743](), [README.md:748](), [README.md:754](), [README.md:760](), [README.md:797](), [README.md:804](), [README.md:826](), [README.md:827](), [README.md:829]()

---

### OEP Detection Tools

These tools focus on identifying the Original Entry Point (OEP) — the address where control transfers once the unpacking stub finishes. OEP detection is typically combined with a memory dump to extract the reconstructed binary.

**`OEPdet`** [README.md:766]()
Automated original-entry-point detector. Referenced at `ieeexplore.ieee.org/abstract/document/7782073`.

**`GUnpacker`** [README.md:750]()
Shell tool that performs OEP positioning and dumps decrypted code interactively. Available at `qunpack.ahteam.org`.

**`Uunp (IDA Pro plugin)`** [README.md:828]()
IDA Pro debugger plug-in module that automates analysis and unpacking of packed binaries by using IDA Pro's debugger to detect the OEP and produce a clean dump. Referenced at `hex-rays.com/blog/unpacking-mpressed-pe-dlls-with-the-bochs-plugin/`.

Sources: [README.md:750](), [README.md:766](), [README.md:828]()

---

### Virtualization-Specific Unpackers

Virtualizing packers (e.g., VMProtect, Themida, Code Virtualizer) translate original instructions into custom VM bytecode executed by an embedded interpreter. These tools specifically target that class of protection.

**`VMHunt`** [README.md:830]()
Set of tools for analyzing virtualized binary code. Identifies and extracts the virtualized regions by analyzing execution traces. Currently supports 32-bit traces only. Available at `github.com/s3team/VMHunt`.

**`Eureka`** [README.md:744]()
Binary static analysis preparation framework implementing a binary unpacking strategy based on statistical bigram analysis and coarse-grained execution tracing. Available at `eureka.cyber-ta.org`.

Sources: [README.md:744](), [README.md:830]()

---

### Format-Specific Unpackers

Format-specific tools apply knowledge of a particular runtime environment, binary format, or packer's internals to perform targeted extraction.

#### .NET Executables

**`de4dot`** [README.md:734]()
.NET deobfuscator and unpacker. Supports a large number of known .NET obfuscators and packers (ConfuserEx, SmartAssembly, Dotfuscator, and others). Operates both statically and dynamically. Available at `github.com/0xd4d/de4dot`.

**`.NET Deobfuscator`** [README.md:763]()
Curated list of .NET deobfuscators and unpackers maintained at `github.com/NotPrab/.NET-Deobfuscator`.

#### ELF (Linux) Executables

**`Gunpack`** [README.md:68](), [README.md:749]()
A generic unpacking tool for malware, specifically targeting ELF binaries. Described in the documentation as a generic unpacking tool for malware. Available at `github.com/v-p-b/gunpack`.

**`upx-linux-unpacker`** [README.md:825]()
A generic unpacker for UPX-packed Linux executables. Available at `github.com/v-p-b/upx-linux-unpacker`.

### Figure 2: Format-Specific Entity Mapping

**Mapping of format-specific tools to their code-level target environments**

```mermaid
graph TD
    subgraph ".NET Environment"
        D4D["de4dot"]
        NET_LIST[".NET Deobfuscator"]
    end

    subgraph "Linux ELF Environment"
        GUN["Gunpack"]
        UPX_L["upx-linux-unpacker"]
    end

    subgraph "Windows PE Environment"
        UNIP["unipacker"]
        MALU["MalUnpack"]
        PIND["PINdemonium"]
    end

    D4D -- "targets" --> CONFUSER["ConfuserEx"]
    D4D -- "targets" --> DOTF["Dotfuscator"]
    UNIP -- "targets" --> UPX_W["UPX (Windows)"]
    UNIP -- "targets" --> FSG["FSG"]
    GUN -- "targets" --> ELF_M["ELF Malware"]
```

Sources: [README.md:68](), [README.md:734](), [README.md:749](), [README.md:760](), [README.md:763](), [README.md:796](), [README.md:823](), [README.md:825]()

---

# Page: Analysis Frameworks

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

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page describes the contribution process for the [packing-box/awesome-executable-packing](https://github.com/packing-box/awesome-executable-packing) repository. It covers the rules for formatting entries, writing commit messages, placing entries in the correct location, and responding to maintainer review. For information about what content is already in the list, see the Overview page. For license terms that apply to submitted content, see the License page.

---

## Code of Conduct

All contributors must abide by the project's Contributor Covenant Code of Conduct, defined in [CODE-OF-CONDUCT.md:1-76]().

Key expectations include:

| Expected Behavior | Unacceptable Behavior |
|---|---|
| Using welcoming and inclusive language [CODE-OF-CONDUCT.md:17]() | Harassment or personal attacks [CODE-OF-CONDUCT.md:27-28]() |
| Being respectful of differing viewpoints [CODE-OF-CONDUCT.md:18]() | Sexualized language or imagery [CODE-OF-CONDUCT.md:25-26]() |
| Gracefully accepting constructive criticism [CODE-OF-CONDUCT.md:19]() | Publishing others' private information [CODE-OF-CONDUCT.md:29-30]() |
| Focusing on what is best for the community [CODE-OF-CONDUCT.md:20]() | Trolling or derogatory comments [CODE-OF-CONDUCT.md:27]() |

Violations may be reported to the project team at `alexandre.dhondt@gmail.com` [CODE-OF-CONDUCT.md:57-58](). All reports are kept confidential and will result in an appropriate response [CODE-OF-CONDUCT.md:60-61]().

Sources: [CODE-OF-CONDUCT.md:1-76]()

---

## Contribution Workflow

**Contribution Lifecycle (mapped to `CONTRIBUTING.md` rules)**

```mermaid
flowchart TD
    A["Contributor identifies\na resource to add"] --> B["Check README.md for duplicates\n(rule: no duplication)"]
    B --> C{"Already listed?"}
    C -- "Yes" --> D["Discard — do not open PR"]
    C -- "No" --> E["Determine correct section:\nLiterature / Datasets / Packers / Tools"]
    E --> F["Format the entry:\n[Item Name](homepage link)\ndescription on next line"]
    F --> G["Insert alphabetically\nwithin the section"]
    G --> H["Write commit message:\nAdd [section]: [slugified-name]"]
    H --> I["Open Pull Request"]
    I --> J{"Maintainer review"}
    J -- "Changes requested" --> K["Edit existing PR\n(do not open a new one)"]
    K --> J
    J -- "Approved" --> L["Merged into README.md\nunder CC0 1.0 license"]
```

Sources: [CONTRIBUTING.md:7-27]()

---

## Pull Request Rules

The following rules apply to every pull request. They are defined in [CONTRIBUTING.md:7-21]().

| Rule | Detail |
|---|---|
| One commit per suggestion | Preferred; keeps history clean [CONTRIBUTING.md:9]() |
| Multiple commits allowed per PR | A single PR may bundle multiple suggestions [CONTRIBUTING.md:16]() |
| No duplicates | Do not add a tool or resource already listed; put them where they make the most sense [CONTRIBUTING.md:19]() |
| Alphabetical ordering | Each section is alphabetically sorted; new entries must maintain that order [CONTRIBUTING.md:17]() |
| License agreement | Submitting a PR means you agree to release your contribution under the project LICENSE [CONTRIBUTING.md:20]() |

---

## Entry Format

**Entry Format Structure (from `CONTRIBUTING.md`)**

```mermaid
flowchart LR
    subgraph "README.md entry structure"
        NAME["[Item Name](homepage link)"]
        NEWLINE["<newline>"]
        DESC["description text"]
        NAME --> NEWLINE
        NEWLINE --> DESC
    end
```

Each entry in `README.md` follows this exact structure:

```
[Item Name](homepage link)
description
```

- **Item Name**: The canonical name of the tool, packer, paper, or dataset.
- **Homepage link**: A direct URL to the item's primary page (project site, paper, repository).
- **Description**: A plain-text explanation of what the item is or does, on the line immediately following the link.

Sources: [CONTRIBUTING.md:18]()

---

## Commit Message Convention

**Commit Message Format (from `CONTRIBUTING.md`)**

```mermaid
flowchart LR
    MSG["Commit message"]
    MSG --> PREFIX["\"Add\""]
    PREFIX --> SECTION["[section]:\ne.g. bibliography, packer, tool"]
    SECTION --> SLUG["[slugified-name-or-description]\ne.g. generic-unpacking-techniques"]
```

The format is:

```
Add [section]: [slugified-name-or-description]
```

**Examples** (taken directly from [CONTRIBUTING.md:11-14]()):

| Section | Example Commit Message |
|---|---|
| Literature (bibliography) | `Add bibliography: generic-unpacking-techniques` |
| Packers | `Add packer: yoda-protector` |
| Tools | `Add tool: pypackerdetect` |

The `[section]` token should match the category in `README.md` where the entry is being added. The `[slugified-name-or-description]` is the item name converted to lowercase with hyphens replacing spaces and special characters.

Sources: [CONTRIBUTING.md:10-14]()

---

## Placement: Alphabetical Ordering

Every section in `README.md` maintains strict alphabetical ordering of its entries [CONTRIBUTING.md:17](). When adding a new entry:

1. Identify the correct top-level section (Literature, Datasets, Packers, Tools).
2. Identify the correct sub-section if applicable (e.g., "After 2010" vs. "Before 2000" for packers).
3. Locate the alphabetically correct position within that sub-section.
4. Insert the entry without disturbing the ordering of surrounding entries.

**Section placement reference**

```mermaid
flowchart TD
    README["README.md"]
    README --> LIT["Literature"]
    README --> DATA["Datasets"]
    README --> PACK["Packers"]
    README --> TOOLS["Tools"]

    LIT --> DOC["Documentation\n(alphabetical)"]
    LIT --> SCI["Scientific Research\n(alphabetical)"]

    PACK --> PA["After 2010\n(alphabetical)"]
    PACK --> PB["Between 2000 and 2010\n(alphabetical)"]
    PACK --> PC["Before 2000\n(alphabetical)"]

    TOOLS --> T_ALL["Single list\n(alphabetical)"]
    DATA --> D_ALL["Single list\n(alphabetical)"]
```

Sources: [CONTRIBUTING.md:17](), [CONTRIBUTING.md:19]()

---

## Updating an Open Pull Request

If a maintainer requests changes to an existing PR, **edit the existing PR rather than opening a new one** [CONTRIBUTING.md:27]().

Steps to update a PR:
1. Make the requested changes locally.
2. Update the existing PR branch (e.g., using `git commit --amend` and `git push --force`).
3. The maintainer will re-review the same PR after changes are pushed.

Sources: [CONTRIBUTING.md:25-27]()

---

## Summary Checklist

Before submitting a PR, verify all of the following:

- [ ] The entry does not already exist anywhere in `README.md` [CONTRIBUTING.md:19]()
- [ ] The entry follows the format: `[Item Name](homepage link)` + description on next line [CONTRIBUTING.md:18]()
- [ ] The entry is placed in the alphabetically correct position within the correct section [CONTRIBUTING.md:17]()
- [ ] Each commit message follows `Add [section]: [slugified-name]` [CONTRIBUTING.md:10]()
- [ ] You agree to release the submission under the project LICENSE [CONTRIBUTING.md:20]()
- [ ] You have read and agreed to the Code of Conduct in `CODE-OF-CONDUCT.md` [CONTRIBUTING.md:3]()

Sources: [CONTRIBUTING.md:1-29](), [CODE-OF-CONDUCT.md:1-76]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page describes the license governing the content of the `packing-box/awesome-executable-packing` repository. It covers the public domain dedication, the waiver of rights, and the legal disclaimers that apply to all users and contributors.

---

## License Summary

The repository content is dedicated to the public domain under the **CC0 1.0 Universal** license, as established in the header of the license document [LICENSE:1-4]().

| Property | Value |
|---|---|
| License name | CC0 1.0 Universal |
| SPDX identifier | `CC0-1.0` |
| Rights reserved | None |
| Commercial use | Permitted |
| Modification | Permitted |
| Distribution | Permitted |
| Warranty | None (As-Is) |
| Trademark rights affected | No |
| Patent rights affected | No |

CC0 is a public domain dedication tool that allows creators to relinquish their Copyright and Related Rights to the maximum extent permitted by law [LICENSE:16-26]().

Sources: [LICENSE:1-4](), [LICENSE:14-38]()

---

## Structure of the LICENSE File

The `LICENSE` file is structured into four primary sections following the standard Creative Commons Legal Code for CC0 1.0.

**Diagram: LICENSE file section map**

```mermaid
graph TD
    subgraph "Legal Document: LICENSE"
        S0["Header<br/>[LICENSE:1-4]"]
        S1["Statement of Purpose<br/>[LICENSE:14-38]"]
        S2["Section 1: Copyright and Related Rights<br/>[LICENSE:40-61]"]
        S3["Section 2: Waiver<br/>[LICENSE:63-78]"]
        S4["Section 3: Public License Fallback<br/>[LICENSE:80-100]"]
        S5["Section 4: Limitations and Disclaimers<br/>[LICENSE:102-122]"]
    end

    S0 -->|"Identifies License"| S1
    S1 -->|"Defines Intent"| S2
    S2 -->|"Defines Scope"| S3
    S3 -->|"Primary Action"| S4
    S4 -->|"Legal Safety Net"| S5
```

Sources: [LICENSE:1-122]()

---

## Rights Waived

Under Section 1 [LICENSE:40-61](), the "Affirmer" (the person associating CC0 with the work) identifies the following rights to be relinquished:

1.  **Reproduction and Distribution:** The right to copy, adapt, and communicate the work [LICENSE:45-46]().
2.  **Moral Rights:** Rights retained by original authors to the extent permitted [LICENSE:47]().
3.  **Data Rights:** Rights protecting the extraction and reuse of data or database contents [LICENSE:52-58]().
4.  **Publicity/Privacy:** Rights pertaining to a person's image or likeness within the work [LICENSE:48-49]().

---

## The Waiver Mechanism

Section 2 represents the core technical implementation of the public domain dedication [LICENSE:63-78]().

- **Irrevocability:** The waiver is permanent and cannot be rescinded [LICENSE:64-65]().
- **Scope:** It applies worldwide, for the maximum duration of legal protection, across all media [LICENSE:68-71]().
- **Purpose:** It covers all purposes, including commercial and promotional use [LICENSE:72-73]().

---

## Public License Fallback

In jurisdictions where a full waiver of copyright is legally impossible, Section 3 provides a **Public License Fallback** [LICENSE:80-100](). This grants a royalty-free, non-transferable, and unconditional license to exercise all Copyright and Related Rights [LICENSE:84-91](). This ensures that the content remains "open" even if the "Waiver" is judged ineffective by a court.

---

## Limitations and Disclaimers

The license includes specific protections for the Affirmer in Section 4 [LICENSE:102-122]().

| Clause | Technical Detail |
|---|---|
| **No Trademark/Patent** | Trademark and patent rights are **not** affected or waived [LICENSE:104-105](). |
| **No Warranty** | The work is provided **"as-is"**. There are no warranties for merchantability, fitness for a particular purpose, or accuracy [LICENSE:106-112](). |
| **Third-Party Rights** | The Affirmer disclaims responsibility for clearing rights of other persons that may apply to the work [LICENSE:113-118](). |

---

## Implications for Contributors and Users

The repository's dedication to the public domain simplifies the workflow for both contributors and consumers of the packing research and tools list.

**Diagram: Data Flow from Contributor to Public Domain**

```mermaid
flowchart LR
    subgraph "Contributor Space"
        User["Contributor"]
        PR["Pull Request"]
    end

    subgraph "Legal Transition"
        Agree["Agreement to LICENSE<br/>(CC0 Dedication)"]
    end

    subgraph "Public Domain Space"
        Repo["awesome-executable-packing"]
        FreeUse["Commercial Use<br/>Modification<br/>Redistribution"]
    end

    User -->|"Submits Content"| PR
    PR --> Agree
    Agree -->|"Merged into"| Repo
    Repo -->|"Available for"| FreeUse
```

### For Users
Users are free to use the list for any purpose without seeking permission. Because the work is provided without warranty [LICENSE:106-112](), users assume all risk associated with the technical accuracy of the links and descriptions provided in the repository.

### For Contributors
By contributing to this repository, authors acknowledge they are permanently relinquishing their rights to the submitted content to support the "Commons" of scientific and technical works [LICENSE:21-30]().

Sources: [LICENSE:21-30](), [LICENSE:63-78](), [LICENSE:106-112]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides a comprehensive reference for technical terms, domain concepts, and repository-specific jargon used within the **Awesome Executable Packing** project. It serves as a foundational resource for engineers and researchers to understand the mechanics of executable protection and the organizational structure of this curated list.

## Core Domain Concepts

### Packing and Unpacking
**Packing** is the process of modifying an executable to change its appearance or structure while preserving its original functional purpose [README.md:5-5](). This is achieved through various transformations:
*   **Bundling**: Combining multiple files into a single executable [README.md:6-6]().
*   **Compression**: Reducing the physical size of the binary [README.md:7-7]().
*   **Encoding/Encryption**: Obfuscating code and data to prevent static analysis [README.md:8-9]().
*   **Mutation**: Altering instructions (e.g., oligomorphism) to change the binary signature [README.md:10-10]().

**Unpacking** is the reverse process, aimed at recovering the original code. This can be done via **Static Analysis** (examining the file without execution) or **Dynamic Analysis** (observing the file during execution, often using emulators or debuggers) [README.md:3-3]().

### Executable Formats
The repository covers a wide range of binary formats across different operating systems:
*   **PE (Portable Executable)**: The standard format for Windows executables [README.md:3-3]().
*   **ELF (Executable and Linkable Format)**: The standard format for Linux and Unix-like systems [README.md:3-3]().
*   **Mach-O**: The executable format used by macOS and iOS [README.md:74-76]().
*   **Legacy Formats**: Includes `a.out` [README.md:34-35](), `COM` [README.md:50-50](), and `COFF` [README.md:51-51]().

### Advanced Protection Techniques
*   **OEP (Original Entry Point)**: The address of the first instruction of the original program before it was packed. Finding the OEP is the primary goal of most unpacking workflows [README.md:71-71]().
*   **Virtualization-based Packing**: A sophisticated technique where the original instructions are converted into a custom bytecode format and executed by an embedded virtual machine (stub) [README.md:12-12]().
*   **Anti-Debugging**: Code snippets designed to detect if the program is being run under a debugger (e.g., checking for breakpoints or specific system flags) [README.md:11-11](), [README.md:36-36]().
*   **IAT (Import Address Table)**: A table in PE files used to look up function addresses in DLLs. Packers often obfuscate the IAT to prevent analysts from seeing which APIs the program calls [README.md:41-41]().
*   **Entropy**: A mathematical measure of randomness. High entropy in an executable section often indicates that the data is compressed or encrypted, a common sign of packing [README.md:60-60]().

### Analysis Components
*   **Stub**: The small piece of code added by a packer that executes first. Its job is to decrypt/decompress the main payload into memory and then jump to the OEP [README.md:78-78]().
*   **DBI (Dynamic Binary Instrumentation)**: Tools like **DynamoRIO** or **Triton** that allow for the injection of code into a running binary to monitor its behavior [README.md:58-58]().
*   **YARA**: A tool used to identify and classify malware samples based on textual or binary patterns (rules) [README.md:113-113]().

### Data Flow: Packing and Detection
The following diagram illustrates the lifecycle of a packed executable and the points where different tools and concepts interact.

**Packed Executable Lifecycle**
```mermaid
graph TD
    subgraph "Development Space"
        "Original_Binary"["Original Binary"] --> "Packer_Engine"["Packer Engine"]
        "Packer_Engine" --> "Stub_Injection"["Stub Injection (LIEF)"]
    end

    subgraph "Execution Space"
        "Stub_Injection" --> "Runtime"["Runtime Execution"]
        "Runtime" --> "Anti_Debug"{"Anti-Debug Check"}
        "Anti_Debug" -- "Detected" --> "Terminate"["Terminate/Payload Destruction"]
        "Anti_Debug" -- "Clear" --> "Decompression"["Decompression/Decryption"]
        "Decompression" --> "OEP_Jump"["Jump to OEP"]
    end

    subgraph "Analysis Space"
        "Stub_Injection" -- "Static" --> "Entropy_Analysis"["Entropy Analysis"]
        "Stub_Injection" -- "Signature" --> "YARA_Rules"["YARA Rules"]
        "Runtime" -- "Dynamic" --> "DBI_Tools"["DBI Tools (DynamoRIO/Triton)"]
        "OEP_Jump" --> "Memory_Dump"["Memory Dump (Unpacking)"]
    end
```
Sources: [README.md:5-12](), [README.md:58-60](), [README.md:71-73]()

---

## Codebase and Contribution Terms

### Slugified Name
In the context of this repository, a **slugified name** is a URL-friendly, lowercase string used in commit messages to identify a specific resource. It typically replaces spaces with hyphens [CONTRIBUTING.md:10-14]().
*   *Example*: `Add bibliography: generic-unpacking-techniques` [CONTRIBUTING.md:12-12]().

### CC0 1.0 Universal
The repository is licensed under **CC0 1.0 Universal**, which is a public domain dedication [LICENSE:3-3](). This means:
*   **No Rights Reserved**: The authors have waived all copyright and related rights [LICENSE:64-78]().
*   **Commercial Use**: You can copy, modify, and distribute the work, even for commercial purposes, without asking permission [LICENSE:21-26]().
*   **Limitations**: It does not affect trademark or patent rights [LICENSE:104-105]().

### Contribution Workflow
The repository follows a strict organizational structure to maintain the quality of the "Awesome" list:
*   **Alphabetical Ordering**: Entries within each section must be sorted alphabetically [CONTRIBUTING.md:17-17]().
*   **Format**: Every entry must follow the `[Item Name](link) <newline> description` format [CONTRIBUTING.md:18-18]().
*   **Atomic Commits**: Contributors are encouraged to use one commit per suggestion [CONTRIBUTING.md:9-9]().

### Code Entity Mapping
This diagram maps the repository's file structure to the logical concepts described in the documentation.

**Repository Structure to Concept Mapping**
```mermaid
graph LR
    "Repository_Root"["/"] --> "README.md"["README.md (The List)"]
    "Repository_Root" --> "CONTRIBUTING.md"["CONTRIBUTING.md (Rules)"]
    "Repository_Root" --> "LICENSE"["LICENSE (CC0)"]

    subgraph "README Sections"
        "README.md" --> "Literature_Section"["## Literature (Documentation/Research)"]
        "README.md" --> "Packers_Section"["## Packers (After 2010/2000-2010/Before 2000)"]
        "README.md" --> "Tools_Section"["## Tools (Detection/Unpacking)"]
    end

    subgraph "Standard Practices"
        "CONTRIBUTING.md" --> "Slug_Convention"["Commit Format: Add [section]: [slug]"]
        "CONTRIBUTING.md" --> "Sort_Rule"["Alphabetical Ordering"]
    end
```
Sources: [README.md:15-25](), [CONTRIBUTING.md:10-18](), [LICENSE:1-4]()