<!-- source: DeepWiki mcp.deepwiki.com · repo songshikang0111/awesome-REA-cases · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.en.md](INDEX.en.md)
- [INDEX.md](INDEX.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



awesome-REA-cases is a bilingual curated registry containing over 2,000 AI-assisted reverse-engineering (REA) cases and general AI-driven reverse-engineering projects [README.md:3-11] [README.zh-CN.md:3-11]. The repository tracks public developments across game preservation, hardware interoperability, application reconstruction, and algorithm recovery [INDEX.md:9] [INDEX.en.md:9]. It integrates automated tracking routines operating six times daily to curate, screen, and deduplicate entries into structured Markdown outputs [INDEX.md:7] [INDEX.en.md:7].

Sources: `README.md:3-11`, `README.zh-CN.md:3-11`, `INDEX.md:7-9`, `INDEX.en.md:7-9`

---

## Repository Topology

The repository is structured around a centralized dataset (`data/cases.json`) that drives the generation of bilingual Markdown files, category indexes, and growth charts via build automation scripts (`scripts/build.py`). 

Title: Topology and Build Pipeline Architecture
```mermaid
graph TD
    NLSpace["NaturalLanguageSpace: README / INDEX"] -->|RendersFrom| BuildScript["scripts/build.py"]
    BuildScript -->|Consumes| JsonData["data/cases.json"]
    BuildScript -->|Generates| MdCases["cases/*.md and cases/en/*.md"]
    BuildScript -->|Generates| MdCategories["categories/*.md and categories/en/*.md"]
    BuildScript -->|Generates| GrowthAssets["assets/case-growth.en.svg and assets/case-growth.zh.svg"]
```
Sources: `README.md:1-22`, `README.zh-CN.md:1-21`, `INDEX.md:1-22`

---

## Repository Layout and Navigation

The repository maintains strict symmetry between English and Chinese entry points, utilizing `README.md` and `INDEX.md` as primary navigation hubs [README.md:5] [README.zh-CN.md:5] [INDEX.md:3] [INDEX.en.md:3]. Category indexes (`categories/` and `categories/en/`) partition entries into specialized domains while linking directly to individual bilingual markdown documents located under `cases/` and `cases/en/` [INDEX.md:17-20] [INDEX.en.md:19-22].

Title: Bilingual Mirroring and Entry Navigation
```mermaid
graph LR
    ZhIndex["INDEX.md"] --> ZhCategories["categories/games.md"]
    EnIndex["INDEX.en.md"] --> EnCategories["categories/en/games.md"]
    ZhCategories --> ZhCases["cases/<id>.md"]
    EnCategories --> EnCases["cases/en/<id>.md"]
```

For complete details on relative-path rules, bilingual mirroring conventions, and link topologies, see [Repository Layout and Navigation](#1.1) [INDEX.md:17-23] [INDEX.en.md:17-26].

Sources: `README.md:5`, `README.zh-CN.md:5`, `INDEX.md:3-23`, `INDEX.en.md:3-26`

---

## Curation Policy and Verification Statuses

Entries within the registry are classified using a rigorous tag taxonomy separating tooling mechanisms (`REA`, `other-ai`, `unknown`) from verification stages (`case`, `unverified`, `in-progress`, `analysis-test`, `related-project`) [INDEX.md:23] [INDEX.en.md:25]. Epistemic boundaries are enforced to separate author claims from independently verified outcomes, relying on explicit evidence cutoffs and de-duplication rules defined in repository governance documents [README.md:13-19] [README.zh-CN.md:61-67].

For full taxonomy definitions, evidence requirements, and de-duplication guidelines, see [Curation Policy and Verification Statuses](#1.2) [INDEX.md:23-24] [INDEX.en.md:25-26].

Sources: `README.md:13-19`, `README.zh-CN.md:61-67`, `INDEX.md:23-24`, `INDEX.en.md:25-26`

---

## Update Cadence, Growth Tracking, and Licensing

The registry updates six times daily, recording cumulative case growth through automated scripts that output vector visualizations (`assets/case-growth.en.svg` and `assets/case-growth.zh.svg`) [README.md:13-21] [README.zh-CN.md:13-21]. Original structural organization and code scripts are made available under the MIT License, while linked external materials remain under their respective copyrights [README.zh-CN.md:71-74].

Sources: `README.md:13-21`, `README.zh-CN.md:13-21`, `README.zh-CN.md:69-74`

---

