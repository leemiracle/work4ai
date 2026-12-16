<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Machine-learning-Deep-learning-Computer-vision-NLP-Projects-with-code · page 2 Project Index · fetched 2026-11-19 -->

# Project Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Project Index** is the primary content of this repository. It is implemented as a single, flat Markdown table in [README.md]() and serves as a human-navigable catalog of 500+ external AI/ML/DL/CV/NLP project resources. This page describes the structure of that table, how entries are categorized, and how to interpret the index.

For information on how `README.md` is published as a static website, see [Site Deployment and Infrastructure](#3). For information on the CI/CD pipeline specifically, see [Jekyll Build and GitHub Pages Workflow](#3.1).

---

## The Index as a Markdown Table

The entire project catalog is encoded as a single GFM (GitHub-Flavored Markdown) table beginning at [README.md:11-12]() with the header row:

```
| Sr No | Name | Link |
| ----- | ---- | ---- |
```

Each subsequent row is one entry. All 103 currently-listed entries occupy [README.md:13-115](). The table has exactly three columns:

| Column | Content |
|--------|---------|
| `Sr No` | Sequential integer identifier (1–103+) |
| `Name` | Human-readable title of the resource |
| `Link` | Markdown hyperlink using a 👆 emoji as the anchor text |

**Entry format example** ([README.md:13]()):
```
| 1 | 365 Days Computer Vision Learning | [👆](https://github.com/ashishpatel26/...) |
```

The list is intentionally flat — there are no subsections, headings, or grouping rows within the table itself. All categorization is implicit in the entry names.

Sources: [README.md:1-12]()

---

## Entry Count and Scope

The repository title advertises "500+" projects, but the current index contains 103 numbered entries. Each entry typically links to a *collection* (e.g., "20 Deep Learning Projects", "1000+ Computer Vision Codes") rather than a single project, so the aggregate count of individual projects reachable through the index is substantially higher. The footer at [README.md:116]() confirms the list is actively growing: `***More Projects list is coming...!!!***`

Sources: [README.md:13-116]()

---

## Implicit Category Structure

Although the table has no section dividers, entries cluster into recognizable thematic groups. The following diagram maps entry serial numbers to their dominant subject area.

**Diagram: Entry Number to Subject Area Mapping**

```mermaid
graph TD
    T["README.md Table\n(Sr No 1-103)"]

    T --> CV["Computer Vision\nSr: 1, 20, 29, 36, 56, 62, 64-70, 92, 94, 96"]
    T --> NLP["Natural Language Processing\nSr: 2, 11, 16, 23, 39, 43, 51, 58-60, 83-87, 95, 102"]
    T --> ML["Machine Learning\n(General)\nSr: 4, 6, 10, 13-15, 24-27, 34, 35, 44-47, 49, 53, 61, 63, 72"]
    T --> DL["Deep Learning\nSr: 5, 18, 21, 28, 33, 57, 71, 78, 80, 97-100, 103"]
    T --> GAN["GANs / Generative\nSr: 91, 99"]
    T --> NLP_TRANS["Transformers / LLMs\nSr: 2, 43, 50, 85"]
    T --> META["Meta / Resources\nSr: 3, 7-9, 12, 30-32, 37-38, 45, 54, 88-90"]
    T --> KAGGLE["Kaggle / Competition\nSr: 74, 76, 79, 82"]
    T --> HEALTH["Healthcare / COVID-19\nSr: 19, 22"]
```

Sources: [README.md:13-115]()

---

## Link Destination Distribution

The index links outward to multiple external platforms. The following table summarizes the primary destination categories and representative entries.

| Destination Platform | Approx. Entry Count | Representative Entries (Sr No) |
|---|---|---|
| GitHub repositories (third-party) | ~55 | 33, 34, 36, 39, 40–57, 62, 68–100 |
| Medium (amankharwal, coders-camp, etc.) | ~20 | 4, 6, 7, 10–19, 81, 101, 102 |
| data-flair.training | 9 | 24–32 |
| GitHub repositories (ashishpatel26) | 4 | 1, 2, 3, 37 |
| Other (kdnuggets, thecleverprogrammer, becominghuman.ai, etc.) | ~8 | 5, 8, 20, 35, 63, 66, 67, 103 |

Sources: [README.md:13-115]()

---

## File Structure and Rendering

The diagram below bridges the repository's file structure to the rendered output users interact with.

**Diagram: README.md Content Model**

```mermaid
flowchart TD
    subgraph README_file ["README.md (file)"]
        H["Header: title text\n[README.md:1-3]"]
        IMG["Image: Colorful Futuristic Poster GIF\n[README.md:5]"]
        BADGE["LinkedIn badge\n[README.md:7]"]
        NOTE["Contribution note\n[README.md:9]"]
        TABLE_HEAD["Table header row\n| Sr No | Name | Link |\n[README.md:11-12]"]
        ROWS["Table rows (entries 1-103)\n[README.md:13-115]"]
        FOOTER["Footer: more coming\n[README.md:116]"]
    end

    TABLE_HEAD --> ROWS
    ROWS --> ENTRY1["Sr 1: 365 Days Computer Vision Learning\n→ github.com/ashishpatel26/365-Days..."]
    ROWS --> ENTRY2["Sr 2: Treasure of Transformers\n→ github.com/ashishpatel26/Treasure-of-Transformers"]
    ROWS --> ENTRY3["Sr 3: Andrew NG Notes\n→ github.com/ashishpatel26/Andrew-NG-Notes"]
    ROWS --> ENTRY_N["... Sr 4-103 ..."]
```

Sources: [README.md:1-119]()

---

## Reading an Entry

Each row in the table is self-contained. The `Link` column always uses the literal 👆 emoji as anchor text — the destination URL is embedded in the Markdown hyperlink syntax and only visible in the raw file or on hover. There is no descriptive text beyond the `Name` column.

To find entries by topic, scan the `Name` column. Common patterns in names that identify the entry type:

| Name Pattern | Implies |
|---|---|
| `N+ <Topic> Projects with code` | Collection of code repos or articles on a theme |
| `Awesome <Topic>` | A curated "awesome list" GitHub repository |
| `<Topic> Paper with Code` | Research papers paired with implementations |
| `SOTA / State of the Art` | Benchmark-tracking repositories |
| `<N> Days <Topic> Learning` | Structured daily-learning challenge repos |
| `Pretrained Model / Hub` | Model weight repositories |

Sources: [README.md:13-115]()

---

## Subsections

The following child pages provide deeper detail on each thematic cluster in the index:

- [Machine Learning and Deep Learning Projects](#2.1) — Regression, classification, unsupervised learning, time series, GANs, production DL, AutoML
- [Computer Vision Projects](#2.2) — OpenCV projects, 3D CV, object detection, geospatial applications
- [Natural Language Processing Projects](#2.3) — Sentiment analysis, chatbots, Transformers, sentence embeddings, NLP datasets
- [Resource Collections](#2.4) — Awesome Lists, Papers with Code, pretrained model hubs, tutorials, Kaggle collections
- [Contributing to the Index](#2.5) — Pull request process and guidelines for adding new entries

---

