<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · page 1 Overview · fetched 2026-11-16 -->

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

