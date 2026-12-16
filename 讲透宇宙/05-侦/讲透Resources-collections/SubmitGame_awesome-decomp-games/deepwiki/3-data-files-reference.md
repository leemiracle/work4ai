<!-- source: DeepWiki mcp.deepwiki.com · repo SubmitGame/awesome-decomp-games · page 3 Data Files Reference · fetched 2026-11-16 -->

# Data Files Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/games.json](data/games.json)
- [data/media.json](data/media.json)

</details>



## Purpose and Scope

The `data/` directory serves as the centralized persistence layer for `awesome-decomp-games`, storing both raw collection state, curated inputs, and the final generated datasets consumed by the presentation layer. The data layer acts as the single source of truth for downstream processes such as README generation [scripts/gen_readme.py]() and the single-page web interface [index.html]().

As a parent page, this document provides a high-level overview of the data files schema groups. For granular field-level specifications, refer to the child pages:
- For the published dataset schema, see [games.json — Generated Dataset](#3.1)
- For human curation and override files, see [Manual Curation Inputs](#3.2)
- For screenshot and browser health states, see [media.json & browser_status.json](#3.3)

```mermaid
graph TD
    sub5["Manual Inputs"]
    sub5 -->|overrides.json| b1["scripts/build.py"]
    sub5 -->|additions.json| b1
    sub5 -->|source_tags.json| b1
    
    sub6["Pipeline States"]
    sub6 -->|media.json| b1
    sub6 -->|browser_status.json| b1
    
    b1 -->|Writes| o1["data/games.json"]
    o1 -->|Consumed by| p1["index.html"]
    o1 -->|Consumed by| p2["scripts/gen_readme.py"]

    style b1 fill:none,stroke:#000,stroke-width:2px
    style o1 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [data/games.json:1-111](), [data/media.json:1-16]*

---

## 3.1 games.json — Generated Dataset

The `data/games.json` file is the primary output artifact of the ingestion and build pipeline [data/games.json:1-111](). It aggregates all discovered repositories, normalizes their metadata, computes scores, and assigns categorization tags. This file is read directly by the static site interface and the README generator.

For full schema documentation, field descriptions, indexing rules, and counter structures, refer to [games.json — Generated Dataset](#3.1).

```mermaid
graph TD
    sub7["Build Engine"]
    sub7 -->|scripts/build.py| d1["data/games.json"]
    d1 -->|Entries & Ratings| n1["frontend/index.html"]
    d1 -->|Counters & Topics| n2["scripts/gen_readme.py"]

    style d1 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [data/games.json:1-172]()*

---

## 3.2 Manual Curation Inputs

Human oversight is managed through static JSON configuration files stored under the `data/` directory. These files allow maintainers to inject unindexed homebrew, force classification overrides, manage exclusion patterns, and tag custom source classifications without modifying pipeline logic.

For details on override rule formatting, addition entries schema, and source tagging structures, see [Manual Curation Inputs](#3.2).

```mermaid
graph TD
    sub8["Curators"] -->|Edits| f1["data/overrides.json"]
    sub8 -->|Edits| f2["data/additions.json"]
    sub8 -->|Edits| f3["data/source_tags.json"]
    
    f1 -->|Parsed by| s1["scripts/build.py"]
    f2 -->|Parsed by| s1
    f3 -->|Parsed by| s1

    style s1 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [data/games.json:57-110]*

---

## 3.3 media.json & browser_status.json

Auxiliary metadata files track visual assets and web compatibility states independently of the main repository registry. `data/media.json` maps upstream repository URLs to locked screenshots, scores, and editorial notes [data/media.json:1-31], while `data/browser_status.json` maintains the HTTP and JavaScript execution health status of browser-playable ports.

For deep dives into screenshot locking workflows, scoring criteria, and browser health ledger schemas, see [media.json & browser_status.json](#3.3).

```mermaid
graph TD
    sub9["Media Scrapers"] -->|Updates| m1["data/media.json"]
    sub10["Browser Health Checks"] -->|Updates| m2["data/browser_status.json"]
    
    m1 -->|Merged by| b2["scripts/build.py"]
    m2 -->|Merged by| b2

    style b2 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [data/media.json:1-16]*

---

