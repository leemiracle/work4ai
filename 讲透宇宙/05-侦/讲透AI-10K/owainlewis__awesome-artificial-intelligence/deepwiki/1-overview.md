<!-- source: DeepWiki mcp.deepwiki.com · repo owainlewis/awesome-artificial-intelligence · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page describes the purpose, editorial philosophy, and top-level structure of the `owainlewis/awesome-artificial-intelligence` repository. For details on individual sections — books, frameworks, papers, courses, tools — see the linked child pages referenced throughout. For the physical file layout of the repository, see [Repository Layout](#1.1). For the history of editorial changes between the archive and the current document, see [Archive and History](#6).

---

## Purpose

`awesome-artificial-intelligence` is a curated, practitioner-focused reference list for engineers building and shipping AI systems. It is not an academic survey. Its stated focus is:

> "AI engineering (RAG, agents, evals, guardrails, deploy) plus the best books, guides, papers, and a *carefully selected* set of tools."

[README.md:3-5]()

The document is opinionated by design. Resources are included only if they are actively maintained and considered immediately useful for production work. A separate "Evergreen" designation marks resources expected to retain value over a multi-year horizon, even as specific tools change.

Sources: [README.md:1-9]()

---

## Top-Level Document Structure

The primary artifact is `README.md`. It is organized into four top-level sections:

| Section | Emoji Marker | Contents |
|---|---|---|
| Core Resources (Evergreen) | 🏛 | Books, AI Engineering subsections, Landmark Papers |
| Courses | 🎓 | Beginner, Intermediate/Advanced, and Focused course lists |
| Newsletters | 📰 | Curated newsletter recommendations |
| Tools | ⚡ | Foundation models, developer tools, multimedia AI tools |

[README.md:11-134]()

The following diagram maps each top-level section to the line ranges in `README.md` where it is defined.

**Diagram: README.md Section Map**

```mermaid
graph TD
    README["README.md"]

    README --> CR["Core Resources (Evergreen)\nlines 11–67"]
    README --> COURSES["Courses\nlines 69–87"]
    README --> NEWS["Newsletters\nlines 90–95"]
    README --> TOOLS["Tools\nlines 97–134"]

    CR --> BOOKS["Books\nlines 15–26"]
    CR --> AIENG["AI Engineering\nlines 29–57"]
    CR --> PAPERS["Landmark Papers\nlines 60–66"]

    AIENG --> GUIDES["Guides and Playbooks\nlines 33–39"]
    AIENG --> FRAMEWORKS["Agent Frameworks\nlines 41–47"]
    AIENG --> RAG["RAG Systems\nlines 49–52"]
    AIENG --> EVALS["Evals\nlines 54–56"]

    TOOLS --> MODELS["Foundation Models\nlines 101–109"]
    TOOLS --> DEVTOOLS["Code and Developer Tools\nlines 111–114"]
    TOOLS --> MEDIA["Multimedia AI Tools\nlines 116–133"]
```

Sources: [README.md:11-134]()

---

## Editorial Philosophy

Three principles govern inclusion of resources:

1. **Practitioner-first.** Resources are selected for engineers shipping systems, not for academic completeness. Sections on Philosophy, Journals, Organizations, and Competitions that existed in the archived version were removed in the current document. See [Archive and History](#6).

2. **Evergreen preference.** The "Core Resources" section is explicitly marked as content expected to remain useful for years. The label appears in the section header and the editorial note at [README.md:13]().

3. **Minimal framework bias.** The AI Engineering section includes an explicit editorial note discouraging over-reliance on frameworks:

   > "Personal note: you don't need tons of frameworks — start with simple LLM calls and work up."

   [README.md:31]()

Sources: [README.md:11-14](), [README.md:29-32]()

---

## Resource Taxonomy

The following diagram associates each major content category with the specific section header text and emoji used in `README.md`, making it straightforward to locate any category by searching the file.

**Diagram: README.md Content Entity Map**

```mermaid
graph LR
    subgraph "Core Resources (Evergreen)"
        BOOKS["### Books\nModern and Practical\nFoundational"]
        AIENG["### AI Engineering\n#### Guides and Playbooks\n#### Frameworks\n#### RAG\n#### Evals"]
        PAPERS["### Landmark Papers"]
    end

    subgraph "Courses"
        BEG["Beginner"]
        INT["Intermediate / Advanced"]
        FOC["Focused"]
    end

    subgraph "Tools"
        MOD["### Models"]
        DEV["### Code and Developer Tools"]
        MM["### Multimedia AI Tools\n#### Image\n#### Video\n#### Audio"]
    end

    subgraph "Newsletters"
        NL["Newsletters list"]
    end
```

Sources: [README.md:11-134]()

---

## Relationship Between Repository Files

The repository contains minimal scaffolding beyond the primary document. The `pyproject.toml` file declares the project with zero runtime dependencies, confirming this is a documentation-only repository. The `README.md` is referenced as the project's `readme` field in `pyproject.toml`.

| File | Role |
|---|---|
| `README.md` | Primary artifact; the full resource list |
| `archive/README.md` | Historical version of the list (broader, less engineering-focused) |
| `pyproject.toml` | Project metadata; points `readme` field to `README.md` |
| `.python-version` | Pins Python 3.13 for any tooling that reads it |
| `LICENSE` | MIT License |

For a full explanation of why Python tooling exists in a documentation-only project, see [Repository Layout](#1.1).

Sources: [README.md:1-5](), [pyproject.toml:1-8]()

---

