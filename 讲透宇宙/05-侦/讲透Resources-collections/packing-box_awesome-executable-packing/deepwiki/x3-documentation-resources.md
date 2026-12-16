<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · extra page Documentation Resources · fetched 2026-11-16 -->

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

