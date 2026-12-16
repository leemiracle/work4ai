<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/awesome-diffusion-model-in-rl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the purpose, structure, and navigation of the `awesome-diffusion-model-in-rl` repository. It is an entry point for understanding what the repository contains and how to use it. For the conceptual background on diffusion models and their roles in RL, see [Diffusion Models in Reinforcement Learning](#2). For the full paper index, see [Research Papers](#3). For code implementations, see [Codebases](#4).

---

## What This Repository Is

`awesome-diffusion-model-in-rl` is a curated reading list — an "awesome list" — that tracks research papers applying **diffusion probabilistic models** to reinforcement learning problems. It is maintained by [OpenDILab](https://github.com/opendilab) and updated continuously as new work is published.

The repository does not contain runnable code of its own. Its primary artifact is [`README.md`](README.md), which organizes papers, summarizes the research landscape, and points to external implementations.

Sources: [README.md:1-8]()

---

## Repository Structure

**Repository Layout Diagram**

```mermaid
graph TD
    REPO["awesome-diffusion-model-in-rl"]
    REPO --> README["README.md\n(primary artifact)"]
    REPO --> CONTRIBUTING["CONTRIBUTING.md\n(contribution workflow)"]
    REPO --> LICENSE["LICENSE\n(Apache 2.0)"]
    REPO --> IMG1["diffuser.png\n(trajectory planner illustration)"]
    REPO --> IMG2["diffusion.png\n(policy representation illustration)"]

    README --> S1["Overview of Diffusion Model in RL"]
    README --> S2["Papers (by venue and year)"]
    README --> S3["Codebase (GenerativeRL, CleanDiffuser)"]
    README --> S4["Contributing"]
    README --> S5["License"]
```

Sources: [README.md:10-34]()

The five files in the repository serve distinct roles:

| File | Role |
|---|---|
| `README.md` | Curated paper list, conceptual overview, codebase links |
| `CONTRIBUTING.md` | Fork-and-PR workflow instructions |
| `LICENSE` | Apache 2.0 license terms |
| `diffuser.png` | Illustration of the trajectory planner role (Janner et al.) |
| `diffusion.png` | Illustration of the policy representation role (Wang et al.) |

Sources: [README.md:1-34]()

---

## Sections of README.md

The `README.md` is divided into five top-level sections. The table below describes each one and links to the corresponding wiki page.

| Section in `README.md` | Contents | Wiki Page |
|---|---|---|
| **Overview of Diffusion Model in RL** | Foundational papers, two roles of diffusion models, key advantages | [Diffusion Models in RL](#2) |
| **Papers** | Full paper list organized by publication venue and year | [Research Papers](#3) |
| **Codebase** | Notable open-source implementations (`GenerativeRL`, `CleanDiffuser`) | [Codebases](#4) |
| **Contributing** | How to submit a new paper entry | [Contributing](#5) |
| **License** | Apache 2.0 summary | [License](#6) |

Sources: [README.md:10-34](), [README.md:602-622]()

---

## Two Entry Points for Papers

Papers in the README can be found via two orthogonal dimensions. Both dimensions index the same set of papers.

**Paper Indexing Dimensions Diagram**

```mermaid
flowchart LR
    PAPERS["Papers Section\nREADME.md line 51"]

    PAPERS --> VENUE["By Venue / Year\n(primary index in README)"]
    VENUE --> ARXIV["Arxiv (rolling)"]
    VENUE --> NEURIPS["NeurIPS 2022-2025"]
    VENUE --> ICML["ICML 2022-2025"]
    VENUE --> ICLR["ICLR 2023-2025"]
    VENUE --> CVPR["CVPR 2024"]
    VENUE --> ICRA["ICRA 2023"]

    PAPERS --> TOPIC["By Research Topic\n(wiki index)"]
    TOPIC --> T1["Offline RL / Policy Optimization"]
    TOPIC --> T2["Trajectory Planning"]
    TOPIC --> T3["World Models / Model-Based RL"]
    TOPIC --> T4["Data Synthesis and Augmentation"]
    TOPIC --> T5["Robotics / Manipulation"]
    TOPIC --> T6["Autonomous Driving"]
    TOPIC --> T7["Multi-Agent Systems"]
    TOPIC --> T8["Safe RL, Flow Matching, Consistency Policy"]
```

- **By venue**: Use the README's table of contents to jump directly to a conference section. See [Papers by Publication Venue](#3.2).
- **By topic**: Use the taxonomy index to find papers by research theme. See [Papers by Research Topic](#3.1).

Sources: [README.md:10-34](), [README.md:51-601]()

---

## Paper Entry Format

Each paper entry in `README.md` follows a consistent structure defined at [README.md:53-61]():

```
- [title](paper link) [links]
  - author1, author2, and author3...
  - publisher
  - key
  - code
  - experiment environment
```

The fields `key` and `experiment environment` are the two most useful for navigating by topic and by benchmark:

| Field | Purpose |
|---|---|
| `title` + link | Identifies and links to the paper |
| `author` | Author list |
| `publisher` | Venue and year (e.g., `NeurIPS 2023`) |
| `key` | Comma-separated research topics (e.g., `Offline RL`, `Classifier-free`) |
| `code` | Link to official or unofficial implementation when available |
| `experiment environment` | Benchmark or environment used (e.g., `D4RL`, `MuJoCo`) |

Sources: [README.md:53-61]()

---

## Relationship Between Repository Components

**Component Relationship Diagram**

```mermaid
graph TD
    USER["Reader / Contributor"]

    USER -->|"reads"| README["README.md"]
    USER -->|"follows"| CONTRIBUTING["CONTRIBUTING.md"]

    README -->|"references"| DIFFUSER_PNG["diffuser.png\n(trajectory planner visual)"]
    README -->|"references"| DIFFUSION_PNG["diffusion.png\n(policy class visual)"]
    README -->|"links to"| EXTERNAL_PAPERS["External paper PDFs\n(arxiv, openreview, proceedings)"]
    README -->|"links to"| GENERATIVERL["GenerativeRL\n(github.com/opendilab/GenerativeRL)"]
    README -->|"links to"| CLEANDIFFUSER["CleanDiffuser\n(github.com/CleanDiffuserTeam/CleanDiffuser)"]

    CONTRIBUTING -->|"describes edits to"| README
```

Sources: [README.md:1-622](), [README.md:602-618]()

---

## How to Navigate This Wiki

The wiki pages map directly onto sections of `README.md` and expand on them with structured documentation:

1. **New to the topic?** Start with [Diffusion Models in Reinforcement Learning](#2) to understand the conceptual foundation and the two foundational roles diffusion models play.
2. **Looking for a paper?** Go to [Papers by Publication Venue](#3.2) to browse by conference, or [Papers by Research Topic](#3.1) to browse by theme.
3. **Looking for code?** Go to [Codebases](#4) for `GenerativeRL` and `CleanDiffuser`.
4. **Want to contribute?** Go to [Contributing](#5) for the pull request workflow and entry format.
5. **License questions?** Go to [License](#6).

Sources: [README.md:10-34](), [README.md:616-622]()

---

