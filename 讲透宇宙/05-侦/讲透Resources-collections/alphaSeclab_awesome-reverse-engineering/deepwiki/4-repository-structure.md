<!-- source: DeepWiki mcp.deepwiki.com · repo alphaSeclab/awesome-reverse-engineering · page 4 Repository Structure · fetched 2026-11-16 -->

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Readme_full.md](Readme_full.md)
- [Readme_full_en.md](Readme_full_en.md)
- [history/ReverseEngineering_20191223120344.json](history/ReverseEngineering_20191223120344.json)
- [history/ReverseEngineering_20191231135612.json](history/ReverseEngineering_20191231135612.json)

</details>



This page describes the physical layout of the `alphaSeclab/awesome-reverse-engineering` repository: what files and directories exist at the root level, what naming conventions they follow, and how they relate to one another. For a detailed explanation of what is inside the `history/` directory, see [History Snapshots](#4.1). For documentation of the JSON data schema used in snapshot files, see [JSON Data Schema](#4.2).

---

## Root-Level Layout

The repository root contains four Markdown files, one directory, and one `.gitignore`.

**Root-Level File Inventory**

| File / Directory | Language | Depth | Purpose |
|---|---|---|---|
| `Readme.md` | Chinese | Summary | Primary entry point; condensed listing |
| `Readme_en.md` | English | Summary | English translation of `Readme.md` |
| `Readme_full.md` | Chinese | Full | Complete listing of all tools and articles |
| `Readme_full_en.md` | English | Full | English translation of `Readme_full.md` |
| `history/` | — | — | Timestamped snapshots of prior data states |
| `.gitignore` | — | — | Excludes `.directory` files |

Sources: [Readme_full.md:1-30](), [Readme_full_en.md:1-30](), [.gitignore:1-2]()

---

## README Naming Convention

The four root README files are generated from two orthogonal axes:

- **Language axis**: base name (`Readme`) = Chinese; `_en` suffix = English
- **Depth axis**: no `_full` = summary (partial); `_full` = complete listing

**README Filename Derivation**

```mermaid
graph TD
  BASE["Readme (base name)"]
  BASE -->|"no suffix"| CN_S["Readme.md\n(Chinese · summary)"]
  BASE -->|"_en suffix"| EN_S["Readme_en.md\n(English · summary)"]
  CN_S -->|"_full infix"| CN_F["Readme_full.md\n(Chinese · full)"]
  EN_S -->|"_full infix"| EN_F["Readme_full_en.md\n(English · full)"]
```

Sources: [Readme_full.md:29-31](), [Readme_full_en.md:28-30]()

The summary files (`Readme.md`, `Readme_en.md`) contain a subset of entries. The full files (`Readme_full.md`, `Readme_full_en.md`) contain the complete data. Each Chinese file is the authoritative version; the `_en` variant is its translation.

---

## Cross-Reference Between README Variants

Both full-version files contain an explicit mutual reference to their counterpart:

- `Readme_full.md` line 30: `[EnglishVersion]` links to `Readme_en.md`
- `Readme_full_en.md` line 29: `[中文版本]` links to `Readme.md`

**README Variant Relationships**

```mermaid
graph LR
  CN_S["Readme.md"]
  CN_F["Readme_full.md"]
  EN_S["Readme_en.md"]
  EN_F["Readme_full_en.md"]

  CN_S -->|"expanded to"| CN_F
  EN_S -->|"expanded to"| EN_F
  CN_S -->|"translated to"| EN_S
  CN_F -->|"translated to"| EN_F
  CN_F -->|"links to"| EN_S
  EN_F -->|"links to"| CN_S
```

Sources: [Readme_full.md:30](), [Readme_full_en.md:29]()

---

## The `history/` Directory

The `history/` directory contains dated snapshots. Each snapshot represents a frozen state of the collection at a point in time. Snapshots are identified by a 14-digit timestamp embedded in the filename.

**Snapshot naming pattern:**

```
ReverseEngineering_{YYYYMMDDHHMMSS}.json
ReverseEngineering_{YYYYMMDDHHMMSS}.md
ReverseEngineering_{YYYYMMDDHHMMSS}_en.md
ReverseEngineering_{YYYYMMDDHHMMSS}_full.md
ReverseEngineering_{YYYYMMDDHHMMSS}_full_en.md
```

**Known snapshots (from repository contents):**

| Timestamp | Topic Focus |
|---|---|
| `20191231135612` | Windows (PE, DLL, DLL Injection) |
| `20191223120344` | IDA Pro (Plugins & Scripts) |

**Snapshot File Derivation (one snapshot)**

```mermaid
graph TD
  JSON["ReverseEngineering_TIMESTAMP.json\n(canonical data source)"]
  MD["ReverseEngineering_TIMESTAMP.md\n(Chinese · summary)"]
  EN_MD["ReverseEngineering_TIMESTAMP_en.md\n(English · summary)"]
  FULL_MD["ReverseEngineering_TIMESTAMP_full.md\n(Chinese · full)"]
  FULL_EN_MD["ReverseEngineering_TIMESTAMP_full_en.md\n(English · full)"]

  JSON --> MD
  JSON --> EN_MD
  JSON --> FULL_MD
  JSON --> FULL_EN_MD
```

Sources: [history/ReverseEngineering_20191231135612.json:1-10](), [history/ReverseEngineering_20191223120344.json:1-10]()

Each JSON file is the single source of truth for its snapshot. The four Markdown files are derived renderings — differing only in language and verbosity — produced from that same JSON. For the internal structure of the JSON file, see [JSON Data Schema](#4.2).

---

## The `.gitignore`

The `.gitignore` is minimal. It contains a single entry:

```
.directory
```

This excludes KDE Dolphin file manager metadata files (`.directory`) from version control. No build artifacts, generated files, or editor configs are listed, consistent with a repository that is hand-curated rather than build-generated.

Sources: [.gitignore:1-2]()

---

## File Responsibility Map

The diagram below connects logical roles to concrete filenames in the repository.

**Logical Role → Physical File**

```mermaid
graph LR
  subgraph "Root Level"
    RM["Readme.md"]
    REM["Readme_en.md"]
    RFM["Readme_full.md"]
    RFEM["Readme_full_en.md"]
    GI[".gitignore"]
    HIST["history/"]
  end

  subgraph "history/ (per snapshot)"
    HJ["ReverseEngineering_TIMESTAMP.json"]
    HM["ReverseEngineering_TIMESTAMP.md"]
    HEM["ReverseEngineering_TIMESTAMP_en.md"]
    HFM["ReverseEngineering_TIMESTAMP_full.md"]
    HFEM["ReverseEngineering_TIMESTAMP_full_en.md"]
  end

  HIST --> HJ
  HIST --> HM
  HIST --> HEM
  HIST --> HFM
  HIST --> HFEM

  HJ -->|"rendered as"| HM
  HJ -->|"rendered as"| HEM
  HJ -->|"rendered as"| HFM
  HJ -->|"rendered as"| HFEM
```

Sources: [Readme_full.md:1-35](), [Readme_full_en.md:1-35](), [history/ReverseEngineering_20191231135612.json:1-5](), [history/ReverseEngineering_20191223120344.json:1-5](), [.gitignore:1-2]()

---

