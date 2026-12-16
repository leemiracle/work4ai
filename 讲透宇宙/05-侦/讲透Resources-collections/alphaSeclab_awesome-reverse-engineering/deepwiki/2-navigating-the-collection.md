<!-- source: DeepWiki mcp.deepwiki.com · repo alphaSeclab/awesome-reverse-engineering · page 2 Navigating the Collection · fetched 2026-11-16 -->

# Navigating the Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [Readme_en.md](Readme_en.md)
- [Readme_full.md](Readme_full.md)
- [Readme_full_en.md](Readme_full_en.md)

</details>



## Purpose and Scope

This page describes the four root-level README files, how they differ, when to use each, and how internal navigation (anchor links, table of contents) works. For a description of the subject matter covered in the collection, see [Resource Categories](#3). For details on the physical layout of the repository (including the `history/` directory and its JSON data files), see [Repository Structure](#4).

---

## The Four README Variants

Four Markdown files at the repository root present the same data along two independent axes: **language** (Chinese or English) and **verbosity** (summary or full).

| File | Language | Verbosity | Stated scope |
|---|---|---|---|
| `Readme.md` | Chinese | Summary | "此页只包含部分内容" (partial content only) |
| `Readme_en.md` | English | Summary | "This page only contains limited tools and posts" |
| `Readme_full.md` | Chinese | Full | All entries across all categories |
| `Readme_full_en.md` | English | Full | All entries across all categories |

The summary variants carry explicit inline pointers to their counterparts. `Readme.md` at line 25 links to `Readme_full.md` ("查看完整版") and at line 30 links to `Readme_en.md` ("EnglishVersion"). `Readme_en.md` at line 25 links to `Readme_full_en.md` ("Read Full Version") and at line 29 links to `Readme.md` ("中文版本").

Sources: [Readme.md:24-30](), [Readme_en.md:24-29]()

---

## Relationship Diagram

**Diagram: Cross-References Between Root README Variants**

```mermaid
graph LR
    RMCN["Readme.md\n(Chinese · Summary)"]
    RMFCN["Readme_full.md\n(Chinese · Full)"]
    RMEN["Readme_en.md\n(English · Summary)"]
    RMFEN["Readme_full_en.md\n(English · Full)"]

    RMCN -->|"查看完整版 (line 25)"| RMFCN
    RMCN -->|"EnglishVersion (line 30)"| RMEN
    RMEN -->|"Read Full Version (line 25)"| RMFEN
    RMEN -->|"中文版本 (line 29)"| RMCN
```

Sources: [Readme.md:25-30](), [Readme_en.md:25-29]()

---

## Summary vs. Full: What Differs

Both the summary and full variants share the same table of contents structure and the same set of section-level anchor IDs. The difference is purely in content density — the **full** variants enumerate all collected entries under each category heading, while the **summary** variants either omit entries entirely or show only a limited selection.

The most visible expression of this is the "新添加的 / Recent Add" subsections. In `Readme.md`, the IDA "新添加的" subsection (line 373–376) is empty. In `Readme_full.md`, the same subsection (line 376–381) lists several tool entries. The category hierarchy and anchor IDs are identical between the two.

| Feature | Summary (`Readme.md`, `Readme_en.md`) | Full (`Readme_full.md`, `Readme_full_en.md`) |
|---|---|---|
| Table of contents | Complete | Complete |
| Section anchor IDs | Present, consistent | Present, consistent |
| Tool/article entries | Partial or empty per subsection | All collected entries |
| File size | Smaller | Much larger |
| Primary audience | Quick overview / category browsing | Comprehensive lookup |

Sources: [Readme.md:373-376](), [Readme_full.md:373-381]()

---

## Internal Navigation Model

Every file uses the same two-part navigation mechanism: a Markdown table of contents at the top of the file, and HTML anchor tags embedded in every section heading throughout the body.

### Table of Contents

Each README begins with a `# 目录` (Chinese) or `# Directory` (English) section. Entries are indented Markdown lists of links, with sub-topics nested under their parent.

```
# 目录
- [Windows](#2f81493de610f9b796656b269380b2de)
    - [PE](#620af0d32e6ac1f4a3e97385d4d3efc0)
        - [(68) 工具](#574db8bbaafbee72eeb30e28e2799458)
        - [(324) 文章](#7e890d391fa32df27beb1377a371518b)
    - [DLL](#89f963773ee87e2af6f9170ee60a7fb2)
        ...
```

The same fragment IDs appear in both the Chinese and English tables of contents. For example, the Windows section is always `#2f81493de610f9b796656b269380b2de` regardless of which file you are reading.

Sources: [Readme.md:33-76](), [Readme_en.md:32-76]()

### Section Anchors

Each section heading is preceded by an `<a id="...">` HTML element that provides the link target:

```html
# <a id="08e59e476824a221f6e4a69c0bba7d63"></a>IDA
## <a id="f11ab1ff46aa300cc3e86528b8a98ad7"></a>插件&&脚本
### <a id="c39dbae63d6a3302c4df8073b4d1cdc8"></a>新添加的
```

The anchor values are fixed hex strings. They are shared identically between the Chinese and English versions and between the summary and full versions.

Sources: [Readme.md:361-373](), [Readme_en.md:356-368](), [Readme_full.md:361-382]()

---

## Anchor ID to Section Mapping

**Diagram: Anchor IDs for Top-Level Sections (Consistent Across All Four README Files)**

```mermaid
graph TD
    TOC["TOC\n(# 目录 / # Directory)"]

    TOC --> W["Windows\n#2f81493de610f9b796656b269380b2de"]
    TOC --> L["Linux\n#dc664c913dc63ec6b98b47fcced4fdf0"]
    TOC --> AP["Apple and iOS\n#069664f347ae73b1370c4f5a2ec9da9f"]
    TOC --> AN["Android\n#11a59671b467a8cdbdd4ea9d5e5d9b51"]
    TOC --> IDA["IDA\n#08e59e476824a221f6e4a69c0bba7d63"]
    TOC --> GH["Ghidra\n#319821036a3319d3ade5805f384d3165"]
    TOC --> X64["x64dbg\n#b1a6c053e88e86ce01bbd78c54c63a7c"]
    TOC --> OD["OllyDbg\n#37e37e665eac00de3f55a13dcfd47320"]
    TOC --> WD["WinDBG\n#0a506e6fb2252626add375f884c9095e"]
    TOC --> R2["Radare2\n#86cb7d8f548ca76534b5828cb5b0abce"]
    TOC --> CK["Cuckoo\n#0ae4ddb81ff126789a7e08b0768bd693"]
    TOC --> BN["BinaryNinja\n#afb7259851922935643857c543c4b0c2"]
    TOC --> DBI["DBI\n#7ab3a7005d6aa699562b3a0a0c6f2cff"]
    TOC --> OT["Other\n#d3690e0b19c784e104273fe4d64b2362"]
    TOC --> TD["TODO\n#35f8efcff18d0449029e9d3157ac0899"]
```

Sources: [Readme.md:33-349](), [Readme_en.md:32-347]()

---

## Choosing Which File to Read

```mermaid
flowchart TD
    A["Do you prefer English or Chinese?"]
    A -->|"English"| B["Do you want all entries or a quick scan?"]
    A -->|"Chinese"| C["Do you want all entries or a quick scan?"]
    B -->|"All entries"| RMFEN["Readme_full_en.md"]
    B -->|"Quick scan"| RMEN["Readme_en.md"]
    C -->|"All entries"| RMFCN["Readme_full.md"]
    C -->|"Quick scan"| RMCN["Readme.md"]
```

- Start with a summary file (`Readme.md` or `Readme_en.md`) to browse category structure and identify the subsection you need.
- Switch to the corresponding full file (`Readme_full.md` or `Readme_full_en.md`) to see all tools and articles under that subsection.
- Anchor IDs are shared, so a link copied from a summary file will resolve correctly in the full file.

Sources: [Readme.md:24-30](), [Readme_en.md:24-29](), [Readme_full.md:24-30]()

---

