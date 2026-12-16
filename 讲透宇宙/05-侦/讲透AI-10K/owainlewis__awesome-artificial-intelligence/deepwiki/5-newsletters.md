<!-- source: DeepWiki mcp.deepwiki.com · repo owainlewis/awesome-artificial-intelligence · page 5 Newsletters · fetched 2026-11-19 -->

# Newsletters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the `Newsletters` section of the repository's primary artifact, `README.md`. It covers each recommended newsletter, its stated focus, and its position within the overall document structure.

For context on adjacent sections, see [Courses](#3) and [Tools](#4). For background on the repository's editorial philosophy and file layout, see [Overview](#1).

---

## Position in README.md

The Newsletters section is a top-level heading in `README.md`, appearing between the Courses and Tools sections.

**Diagram: Newsletters section location in `README.md`**

```mermaid
graph TD
    README["README.md"]
    S_CORE["## Core Resources (Evergreen)\n[README.md:11-67]()"]
    S_COURSES["## Courses\n[README.md:69-87]()"]
    S_NEWS["## Newsletters\n[README.md:90-95]()"]
    S_TOOLS["## Tools\n[README.md:97-135]()"]

    README --> S_CORE
    README --> S_COURSES
    README --> S_NEWS
    README --> S_TOOLS

    S_COURSES -->|"followed by"| S_NEWS
    S_NEWS -->|"followed by"| S_TOOLS
```

Sources: [README.md:90-95]()

---

## Editorial Intent

The section header in the source reads:

> _Stay current with AI developments without drowning in noise._

[README.md:91]()

This reflects the repository's broader curation philosophy: prefer a small number of high-signal resources over exhaustive lists. The Newsletters section applies the same filter — four entries, no sub-categories.

---

## Newsletter Entries

All four newsletters are listed at [README.md:92-95]().

| Newsletter | Source Identifier | Described Focus |
|---|---|---|
| The Rundown AI | `therundown.ai` | General AI news and developments |
| AlphaSignal | `alphasignal.ai` | AI research and engineering signals |
| Superhuman AI | `superhuman.ai` | Productivity-focused AI updates |
| AI Engineer | `newsletter.owainlewis.com` | AI engineering (maintained by the repository author) |

> **Note:** `AI Engineer` at `newsletter.owainlewis.com` is published by Owain Lewis, who also maintains this repository. It is the only entry with a direct authorial connection to the project.

Sources: [README.md:92-95]()

---

## Source Structure Map

**Diagram: Newsletter entries as they appear in `README.md`**

```mermaid
graph LR
    SECTION["## Newsletters\n[README.md:90]()"]
    TAGLINE["_Stay current..._\n[README.md:91]()"]
    N1["The Rundown AI\n[README.md:92]()"]
    N2["AlphaSignal\n[README.md:93]()"]
    N3["Superhuman AI\n[README.md:94]()"]
    N4["AI Engineer\n[README.md:95]()"]

    SECTION --> TAGLINE
    SECTION --> N1
    SECTION --> N2
    SECTION --> N3
    SECTION --> N4
```

Sources: [README.md:90-95]()

---

## Comparison: Archive vs. Current

The Newsletters section is one of the few sections preserved without structural change between `archive/README.md` and the current `README.md`. As shown in the repository history diagrams, sections like Philosophy, Journals, Organizations, and Competitions were dropped during the reorganization, but Newsletters was retained in its entirety.

For full details on what changed between the archive and current versions, see [Archive and History](#6).

Sources: [README.md:90-95](), [README.md:1-5]()

---

