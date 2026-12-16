# Page: Overview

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

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [LICENSE](LICENSE)
- [archive/README.md](archive/README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the physical file structure of the `owainlewis/awesome-artificial-intelligence` repository: what each file is, what role it serves, and how the files relate to each other. For information about the *content* of `README.md` — the resource categories, books, tools, and frameworks it lists — see the pages starting at [Overview](#1).

---

## File Inventory

The repository is minimal. Every file either *is* the resource list, *archives* a prior version of it, or provides lightweight project scaffolding.

| File | Type | Importance Score | Role |
|---|---|---|---|
| `README.md` | Primary artifact | 248 | The curated AI resource list; the entire purpose of the repository |
| `archive/README.md` | Historical artifact | 1.4 | Earlier, broader version of the resource list |
| `LICENSE` | Legal | 3.8 | MIT License, copyright 2025 Owain Lewis |
| `pyproject.toml` | Python scaffolding | 1.4 | Declares the project as a Python package; zero runtime dependencies |
| `.python-version` | Python scaffolding | 1.4 | Pins the Python interpreter to version 3.13 |

Sources: [README.md](), [archive/README.md](), [LICENSE:1-3](), [pyproject.toml:1-8](), [.python-version:1-1]()

---

## File Topology

**Diagram: Physical file structure of the repository**

```mermaid
graph TD
    REPO["owainlewis/awesome-artificial-intelligence"]
    REPO --> README["README.md\n(primary resource list)"]
    REPO --> ARCHIVE_DIR["archive/"]
    REPO --> LICENSE["LICENSE\n(MIT, 2025)"]
    REPO --> PYPROJECT["pyproject.toml\n(v0.1.0, no deps)"]
    REPO --> PYVER[".python-version\n(3.13)"]
    ARCHIVE_DIR --> ARCHIVE_README["archive/README.md\n(historical version)"]
    PYVER -->|"constrains interpreter for"| PYPROJECT
    PYPROJECT -->|"readme field points to"| README
```

Sources: [pyproject.toml:1-8](), [.python-version:1-1](), [LICENSE:1-3](), [archive/README.md:1-5]()

---

## File-by-File Reference

### `README.md`

The sole substantive artifact. It contains the complete, current curated list of AI resources organized into five top-level sections: Core Resources, AI Engineering, Courses, Tools, and Newsletters. All other files in the repository exist to support or contextualize this document.

Its content is covered in depth starting at [Overview](#1).

### `archive/README.md`

An earlier version of the resource list. Its structure is broader and more academic: it contained 14 sections including Philosophy, Organizations, Journals, Competitions, and Misc that were removed in the current `README.md`. See [Archive and History](#6) for a detailed comparison.

The archive document declares itself under CC0 (public domain) rather than MIT [archive/README.md:241-245](), reflecting a change in license between versions.

### `LICENSE`

Standard MIT License. Copyright is held by Owain Lewis as of 2025. The license permits unrestricted use, copying, modification, and distribution of the repository contents, including the resource list itself.

[LICENSE:1-21]()

### `pyproject.toml`

Declares the repository as a Python package named `awesome-artificial-intelligence` at version `0.1.0`.

```
[project]
name = "awesome-artificial-intelligence"
version = "0.1.0"
description = "A collection of useful AI resources"
readme = "README.md"
requires-python = ">=3.13"
dependencies = []
```

[pyproject.toml:1-8]()

Two details are significant:

- **`dependencies = []`** — no runtime dependencies are declared. This confirms the repository is documentation-only; there is no application code to run.
- **`readme = "README.md"`** — the `readme` field canonically designates `README.md` as the project's primary document, consistent with its 248 importance score versus all other files.

The `pyproject.toml` likely exists to enable the repository to be packaged or indexed as a Python project (e.g., via PyPI) without requiring any code to be present.

### `.python-version`

A single-line file containing `3.13`. This is a standard convention used by tools such as `pyenv` to pin the local Python interpreter version for the project directory. Combined with the `requires-python = ">=3.13"` constraint in `pyproject.toml`, it ensures any tooling run against this project uses Python 3.13 or later.

[.python-version:1-1]()

---

## Relationship Between Scaffolding Files

**Diagram: How pyproject.toml, .python-version, and README.md relate**

```mermaid
graph LR
    PYVER[".python-version\nvalue: 3.13"]
    PYPROJECT["pyproject.toml\nrequires-python >= 3.13\ndependencies: empty list"]
    README["README.md\n(resource list document)"]
    LICENSE["LICENSE\n(MIT)"]

    PYVER -->|"pins interpreter version for"| PYPROJECT
    PYPROJECT -->|"readme field references"| README
    LICENSE -->|"governs redistribution of"| README
    LICENSE -->|"governs redistribution of"| PYPROJECT
```

Sources: [pyproject.toml:1-8](), [.python-version:1-1](), [LICENSE:1-3]()

---

## Why Python Tooling in a Documentation Repository?

The presence of `pyproject.toml` and `.python-version` in a repository with no Python source code is not unusual. Common reasons include:

1. **Package publishing** — `pyproject.toml` is the standard entry point for publishing to PyPI. A documentation-only package can be published to make the resource list discoverable via `pip search` or similar tooling.
2. **Toolchain consistency** — Tools like `pre-commit`, `mkdocs`, or linters that process Markdown may be installed into the Python environment. The `pyproject.toml` and `.python-version` pin the environment even if no dependencies are currently declared.
3. **Future extensibility** — The scaffolding allows scripts or generators to be added later without restructuring the project layout.

The `dependencies = []` field [pyproject.toml:7]() is the key indicator that nothing is currently installed or run; the tooling is purely preparatory.

---

# Page: Core Resources

# Core Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Core Resources (Evergreen)** section of `README.md` — the first major section of the repository. It covers the three sub-categories within that section: Books, AI Engineering, and Landmark Papers.

For tools and models used in production (e.g., ChatGPT, Claude, Midjourney), see [Tools](#4). For courses, see [Courses](#3). For the editorial history of why this section exists in its current form, see [Archive and History](#6).

---

## Purpose and Editorial Intent

The Core Resources section is explicitly labeled *evergreen* in the source document:

> *"The foundations — these will still be valuable five years from now, even if today's tools are gone."*

[README.md:11-13]()

This framing reflects a deliberate editorial choice: the section excludes frequently-changing tooling in favor of resources whose value is durable — textbooks, seminal research papers, and architectural design guides. The section appears at the top of the document to signal that it should be consulted before exploring the more rapidly-changing sections (courses, tools, newsletters).

**Sub-sections within Core Resources:**

| Sub-section | Line Range | Content Type |
|---|---|---|
| 📚 Books | [README.md:15-26]() | Textbooks (Modern & Practical / Foundational) |
| 🏗 AI Engineering | [README.md:29-56]() | Guides, Frameworks, RAG systems, Evals |
| 📄 Landmark Papers | [README.md:60-65]() | Foundational research papers |

Sources: [README.md:11-66]()

---

## Structure Map

The following diagram maps the Core Resources section to specific constructs in `README.md`.

**Diagram: Core Resources — README.md Section Hierarchy**

```mermaid
graph TD
    README["README.md"]
    CR["## Core Resources Evergreen\nlines 11-66"]
    BOOKS["### Books\nlines 15-26"]
    AIENG["### AI Engineering\nlines 29-56"]
    PAPERS["### Landmark Papers\nlines 60-65"]

    MODERN["**Modern and Practical**\nlines 16-20"]
    FOUND["**Foundational**\nlines 22-25"]

    GUIDES["#### Guides and Playbooks\nlines 33-39"]
    FRAMEWORKS["#### Frameworks\nlines 41-47"]
    RAG["#### RAG\nlines 49-52"]
    EVALS["#### Evals\nlines 54-56"]

    README --> CR
    CR --> BOOKS
    CR --> AIENG
    CR --> PAPERS
    BOOKS --> MODERN
    BOOKS --> FOUND
    AIENG --> GUIDES
    AIENG --> FRAMEWORKS
    AIENG --> RAG
    AIENG --> EVALS
```

Sources: [README.md:11-66]()

---

## Books

The Books section is split into two labeled groups. Detailed documentation of each book is on page [Books](#2.1). The table below provides a quick reference.

**Modern & Practical** [README.md:16-20]()

| Title | Author(s) | Focus |
|---|---|---|
| Designing Machine Learning Systems | Chip Huyen | Scalable, maintainable ML pipelines |
| Generative Deep Learning (2nd Ed.) | David Foster | GANs, VAEs, diffusion models |
| AI Engineering | Chip Huyen | End-to-end AI product building |
| 100 Page Language Models Book | Andriy Burkov | Language model evolution from ML fundamentals |

**Foundational** [README.md:22-25]()

| Title | Author(s) | Focus |
|---|---|---|
| Artificial Intelligence: A Modern Approach | Russell & Norvig | Comprehensive AI theory |
| Deep Learning | Goodfellow, Bengio, Courville | Neural networks & architectures |
| Reinforcement Learning: An Introduction (2nd Ed.) | Sutton & Barto | RL fundamentals |

Sources: [README.md:15-26]()

---

## AI Engineering

The AI Engineering sub-section is the most structurally complex part of Core Resources. It groups practical tooling into four categories: Guides & Playbooks, Agent Frameworks, RAG Systems, and Evals. The section opens with a design note:

> *"You don't need tons of frameworks — start with simple LLM calls and work up."*

[README.md:31]()

Each sub-category is documented in detail on its own page: [Guides and Playbooks](#2.2.1), [Agent Frameworks](#2.2.2), [RAG Systems](#2.2.3), and [Evaluation](#2.2.4). The [AI Engineering](#2.2) page provides an architectural overview.

**Diagram: AI Engineering Sub-sections Mapped to README.md Constructs**

```mermaid
graph LR
    AIENG["### AI Engineering\nREADME.md lines 29-56"]

    subgraph G1["#### Guides and Playbooks  lines 33-39"]
        ANTHROPIC["Building Effective Agents\nAnthropic"]
        OPENAI_GUIDE["OpenAI Agents Guide"]
        GOOGLE_AGENTS["Google AI Agents Paper"]
        OPENAI_COOKBOOK["OpenAI Cookbook"]
        LLM_HB["LLM Engineer Handbook"]
    end

    subgraph G2["#### Frameworks  lines 41-47"]
        POCKET["PocketFlow"]
        GADK["Google ADK"]
        PYDANTIC["Pydantic-AI"]
        LANGGRAPH["LangGraph"]
        CREWAI["CrewAI"]
        AUTOGEN["AutoGen"]
    end

    subgraph G3["#### RAG  lines 49-52"]
        LLAMA["LlamaIndex"]
        HAYSTACK["Haystack"]
        DOCLING["Docling"]
    end

    subgraph G4["#### Evals  lines 54-56"]
        OAIEVALS["OpenAI Evals"]
    end

    AIENG --> G1
    AIENG --> G2
    AIENG --> G3
    AIENG --> G4
```

Sources: [README.md:29-56]()

---

## Landmark Papers

The Landmark Papers sub-section contains four research papers. The editorial note is:

> *"Research that shaped modern AI — worth reading to understand the 'why' behind today's architectures."*

[README.md:61]()

| Paper Title | arXiv ID | Concept Introduced |
|---|---|---|
| Attention Is All You Need | `1706.03762` | Transformer architecture |
| Scaling Laws for Neural Language Models | `2001.08361` | Model/data/compute scaling relationships |
| Language Models are Few-Shot Learners | `2005.14165` | GPT-3 / few-shot prompting |
| Constitutional AI | `2212.08073` | Safer model alignment via AI feedback |

Detailed descriptions of each paper are on page [Landmark Papers](#2.3).

**Diagram: Landmark Papers — Relationship to README.md Lines**

```mermaid
graph LR
    PAPERS["### Landmark Papers\nREADME.md lines 60-65"]

    P1["Attention Is All You Need\narXiv 1706.03762\nline 62"]
    P2["Scaling Laws for NLMs\narXiv 2001.08361\nline 63"]
    P3["Language Models are Few-Shot Learners\narXiv 2005.14165\nline 64"]
    P4["Constitutional AI\narXiv 2212.08073\nline 65"]

    PAPERS --> P1
    PAPERS --> P2
    PAPERS --> P3
    PAPERS --> P4
```

Sources: [README.md:60-65]()

---

## Relationship to the Rest of the Document

Core Resources occupies lines 11–66 of `README.md`, before any of the Courses, Newsletters, or Tools sections. Its position at the top of the document is intentional: it contains the reference material expected to retain value independent of the current tooling landscape.

The AI Engineering sub-section within Core Resources is the document's primary structural innovation relative to the archived version (`archive/README.md`). See [Archive and History](#6) for a full comparison.

Sources: [README.md:1-66]()

---

# Page: Books

# Books

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents all books listed under the **Core Resources (Evergreen)** section of the repository's primary artifact, `README.md`. The list is organized into two editorially defined sub-categories: **Modern & Practical** and **Foundational**. These books are designated as evergreen — selected because their content is expected to retain value beyond the current tool landscape.

For information about other resources in the Core Resources section (guides, agent frameworks, RAG systems, papers), see [AI Engineering](#2.2) and [Landmark Papers](#2.3). For structured learning content, see [Courses](#3).

---

## Source Location

The entire books list is defined in [README.md:15-26]() under the `### 📚 Books` heading, itself nested under `## 🏛 Core Resources (Evergreen)`.

---

## Book Categories

The README divides listed books into two groups:

| Category | Description |
|---|---|
| **Modern & Practical** | Applied books focused on building, deploying, and maintaining real AI systems |
| **Foundational** | Reference texts covering core theory — AI principles, neural networks, and reinforcement learning |

---

## Modern & Practical Books

These four titles focus on engineering and applied AI product development.

| Title | Author(s) | Focus Area |
|---|---|---|
| *Designing Machine Learning Systems* | Chip Huyen | Scalable, maintainable ML pipelines |
| *Generative Deep Learning (2nd Edition)* | David Foster | GANs, VAEs, and diffusion models |
| *AI Engineering* | Chip Huyen | End-to-end AI product building |
| *100 Page Language Models Book* | — | Evolution of language models from ML fundamentals |

Sources: [README.md:17-20]()

---

## Foundational Books

These three titles are long-established references covering AI theory and core architectures.

| Title | Author(s) | Focus Area |
|---|---|---|
| *Artificial Intelligence: A Modern Approach* | Russell & Norvig | Comprehensive AI theory |
| *Deep Learning* | Goodfellow, Bengio, Courville | Neural networks and architectures |
| *Reinforcement Learning: An Introduction (2nd Edition)* | Sutton & Barto | Reinforcement learning fundamentals |

Sources: [README.md:23-25]()

---

## Diagram: Books Section Hierarchy in README.md

**Books section structure as defined in `README.md`**

```mermaid
graph TD
    README["README.md"]
    CR["## Core Resources (Evergreen)\nlines 11-26"]
    BOOKS["### Books\nline 15"]
    MP["**Modern & Practical**\nline 16"]
    FOUND["**Foundational**\nline 22"]

    DML["Designing Machine Learning Systems\nChip Huyen — line 17"]
    GDL["Generative Deep Learning 2nd Ed\nDavid Foster — line 18"]
    AIE["AI Engineering\nChip Huyen — line 19"]
    LMB["100 Page Language Models Book\nline 20"]

    AIMA["Artificial Intelligence: A Modern Approach\nRussell and Norvig — line 23"]
    DLB["Deep Learning\nGoodfellow Bengio Courville — line 24"]
    RL["Reinforcement Learning: An Introduction 2nd Ed\nSutton and Barto — line 25"]

    README --> CR
    CR --> BOOKS
    BOOKS --> MP
    BOOKS --> FOUND
    MP --> DML
    MP --> GDL
    MP --> AIE
    MP --> LMB
    FOUND --> AIMA
    FOUND --> DLB
    FOUND --> RL
```

Sources: [README.md:11-26]()

---

## Diagram: README.md Section Identifiers → Book Entries

This diagram maps the raw heading identifiers in `README.md` to the book entries they contain, allowing readers to locate each entry by line number.

**README.md heading identifiers and their book entries**

```mermaid
graph LR
    subgraph "README.md — Core Resources (Evergreen) [lines 11-66]"
        H_BOOKS["### Books [line 15]"]

        subgraph "Modern & Practical [line 16]"
            E1["Designing Machine Learning Systems [line 17]"]
            E2["Generative Deep Learning 2nd Ed [line 18]"]
            E3["AI Engineering [line 19]"]
            E4["100 Page Language Models Book [line 20]"]
        end

        subgraph "Foundational [line 22]"
            E5["Artificial Intelligence: A Modern Approach [line 23]"]
            E6["Deep Learning [line 24]"]
            E7["Reinforcement Learning: An Introduction [line 25]"]
        end

        H_BOOKS --> E1
        H_BOOKS --> E2
        H_BOOKS --> E3
        H_BOOKS --> E4
        H_BOOKS --> E5
        H_BOOKS --> E6
        H_BOOKS --> E7
    end
```

Sources: [README.md:15-26]()

---

## Editorial Context

The books list was retained and expanded from the archive version of the repository. The `archive/README.md` also contained a books section, but the current `README.md` consolidates books more explicitly under the **Core Resources (Evergreen)** umbrella — a deliberate editorial signal that these selections are not subject to the same churn as tool recommendations.

The split between *Modern & Practical* and *Foundational* reflects the document's dual audience:
- Practitioners building AI systems today (who benefit from Huyen and Foster)
- Engineers wanting first-principles grounding (who benefit from Russell & Norvig, Goodfellow, and Sutton & Barto)

For a full account of what changed between the archive and current versions, see [Archive and History](#6).

Sources: [README.md:11-26]()

---

# Page: AI Engineering

# AI Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **AI Engineering** section of `README.md`, which is one of the three sub-categories within **Core Resources (Evergreen)**. It covers the production-oriented resources the repository curates: guides and playbooks, agent orchestration frameworks, RAG pipelines, and evaluation tooling.

For the broader context of Core Resources, see [2](). For the individual sub-sections, see:
- [2.2.1]() — Guides & Playbooks
- [2.2.2]() — Agent Frameworks
- [2.2.3]() — RAG Systems
- [2.2.4]() — Evaluation

For the foundational books referenced alongside this section, see [2.1](). For the landmark papers that underpin the architectures used here, see [2.3]().

---

## What "AI Engineering" Means Here

The README defines the scope explicitly [README.md:29-31]():

> *Frameworks and design patterns for building robust, production-grade AI systems.*
> *Personal note: you don't need tons of frameworks — start with simple LLM calls and work up.*

"AI engineering" in this repository is not about training models. It is about **building systems on top of existing foundation models**: wiring LLM calls into agents, retrieving external data to augment prompts, and measuring whether outputs are correct. The scope deliberately excludes model training infrastructure, deployment platforms, and MLOps tooling.

Sources: [README.md:3-5](), [README.md:29-31]()

---

## Position Within the Document

The AI Engineering section is the only sub-category within Core Resources that addresses *building*, as opposed to *reading* (Books) or *understanding* (Landmark Papers). It was absent in the archived version of the document and is the primary editorial addition in the current `README.md`.

**Diagram: AI Engineering within Core Resources**

```mermaid
graph TD
    CR["\"Core Resources (Evergreen)\""]
    CR --> B["\"📚 Books\n[README.md:15-26]\""]
    CR --> AE["\"🏗 AI Engineering\n[README.md:29-56]\""]
    CR --> LP["\"📄 Landmark Papers\n[README.md:60-65]\""]

    AE --> GP["\"Guides & Playbooks\n[README.md:33-39]\""]
    AE --> FR["\"Frameworks\n[README.md:41-47]\""]
    AE --> RAG["\"RAG\n[README.md:49-52]\""]
    AE --> EV["\"Evals\n[README.md:54-56]\""]
```

Sources: [README.md:11-66]()

---

## Structure of the Section

The AI Engineering section contains four sub-sections. The table below summarizes each.

| Sub-section | Heading in README | Line Range | Entry Count | See |
|---|---|---|---|---|
| Guides & Playbooks | `📖 Guides & Playbooks` | [README.md:33-39]() | 6 entries | [2.2.1]() |
| Agent Frameworks | `🤖 Frameworks` | [README.md:41-47]() | 6 frameworks | [2.2.2]() |
| RAG Systems | `📦 Retrieval-Augmented Generation (RAG)` | [README.md:49-52]() | 3 frameworks | [2.2.3]() |
| Evaluation | `Evals` | [README.md:54-56]() | 1 framework | [2.2.4]() |

Sources: [README.md:29-56]()

---

## Production Stack Model

The four sub-sections correspond to distinct layers in a production AI system. The diagram below maps each sub-section to its functional layer and the specific resources listed in `README.md`.

**Diagram: AI Engineering layers mapped to README entries**

```mermaid
graph BT
    subgraph L1["\"Layer 1 — Foundation Model Calls\""]
        FM["\"Foundation Models\n(ChatGPT, Claude, Gemini, etc.)\n[README.md:102-109]\""]
    end

    subgraph L2["\"Layer 2 — Data Ingestion & RAG\n[README.md:49-52]\""]
        DOCLING["\"Docling\n(document ingestion)\""]
        LLAMAINDEX["\"LlamaIndex\n(index & query)\""]
        HAYSTACK["\"Haystack\n(modular pipelines)\""]
    end

    subgraph L3["\"Layer 3 — Agent Orchestration\n[README.md:41-47]\""]
        POCKET["\"PocketFlow\n(minimalist, ~100 lines)\""]
        GADK["\"Google ADK\n(A2A + MCP)\""]
        PYDANTIC["\"Pydantic-AI\n(typed outputs)\""]
        LANGGRAPH["\"LangGraph\n(stateful graphs)\""]
        CREWAI["\"CrewAI\n(HITL + tasks)\""]
        AUTOGEN["\"AutoGen\n(multi-agent, Microsoft)\""]
    end

    subgraph L4["\"Layer 4 — Evaluation\n[README.md:54-56]\""]
        EVALS["\"OpenAI Evals\n(model assessment)\""]
    end

    L1 -->|"\"model calls\"| L2
    L1 -->|"\"model calls\"| L3
    L2 -->|"\"augmented context\"| L3
    L3 -->|"\"outputs assessed by\"| L4
```

Sources: [README.md:41-56](), [README.md:102-109]()

---

## Resource Map by Originating Organization

Resources in this section come from a small set of organizations. The matrix below captures provenance.

| Resource | Organization | Sub-section |
|---|---|---|
| Building Effective Agents | Anthropic | Guides & Playbooks |
| OpenAI Agents Guide | OpenAI | Guides & Playbooks |
| Google AI Agents Paper | Google | Guides & Playbooks |
| Google Agents Companion Paper | Google | Guides & Playbooks |
| OpenAI Cookbook | OpenAI | Guides & Playbooks |
| LLM Engineer Handbook | SylphAI-Inc | Guides & Playbooks |
| PocketFlow | The Pocket | Frameworks |
| Google ADK | Google | Frameworks |
| Pydantic-AI | Pydantic | Frameworks |
| LangGraph | LangChain | Frameworks |
| CrewAI | CrewAI | Frameworks |
| AutoGen | Microsoft | Frameworks |
| LlamaIndex | LlamaIndex | RAG |
| Haystack | deepset | RAG |
| Docling | docling-project | RAG |
| OpenAI Evals | OpenAI | Evals |

Sources: [README.md:33-56]()

---

## Editorial Notes

Two editorial signals in this section are worth noting:

1. **Starred entries** — The README uses a ⭐ symbol to flag highest-priority resources [README.md:34]() [README.md:52](). Currently starred: *Building Effective Agents* (Anthropic) and *Docling*.

2. **Start-simple guidance** — The inline note at [README.md:31]() explicitly advises against adopting multiple frameworks simultaneously. The recommended progression is: raw LLM calls → RAG → agent frameworks → evals.

**Diagram: Recommended adoption path**

```mermaid
flowchart LR
    S1["\"1. Raw LLM calls\n(no framework)\""]
    S2["\"2. RAG\n(LlamaIndex / Haystack / Docling)\""]
    S3["\"3. Agent Frameworks\n(PocketFlow → LangGraph / CrewAI / AutoGen)\""]
    S4["\"4. Evals\n(OpenAI Evals)\""]

    S1 -->|"\"add retrieval\"| S2
    S2 -->|"\"add orchestration\"| S3
    S3 -->|"\"add measurement\"| S4
```

Sources: [README.md:29-56]()

---

# Page: Guides and Playbooks

# Guides and Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Guides & Playbooks** sub-section of the AI Engineering section in `README.md`. It covers practitioner-authored reference documents, white papers, and cookbooks intended to help engineers design and build AI agents and LLM-powered systems.

This page does not cover runnable frameworks (see [Agent Frameworks](#2.2.2)), RAG pipeline tools (see [RAG Systems](#2.2.3)), or evaluation tooling (see [Evaluation](#2.2.4)). For broader context on the AI Engineering section, see [AI Engineering](#2.2).

---

## Location in the README

The Guides & Playbooks content lives under the `🏗 AI Engineering` heading, within the `#### 📖 Guides & Playbooks` sub-section.

[README.md:33-39]()

**README document path:**

```
## 🏛 Core Resources (Evergreen)
  └── ### 🏗 AI Engineering
        └── #### 📖 Guides & Playbooks   ← this page
```

Sources: [README.md:29-39]()

---

## Diagram: Guides & Playbooks in the README Structure

**Diagram 1: Section hierarchy mapping to README headings**

```mermaid
graph TD
    README["README.md"]
    CR["## Core Resources (Evergreen)\n[README.md:11]"]
    AIE["### AI Engineering\n[README.md:29]"]
    GP["#### Guides and Playbooks\n[README.md:33]"]
    FR["#### Frameworks\n[README.md:41]"]
    RAG["#### RAG\n[README.md:49]"]
    EV["#### Evals\n[README.md:54]"]

    README --> CR
    CR --> AIE
    AIE --> GP
    AIE --> FR
    AIE --> RAG
    AIE --> EV

    GP --> BEA["Building Effective Agents"]
    GP --> OAG["OpenAI Agents Guide"]
    GP --> GAIP["Google AI Agents Paper"]
    GP --> GACP["Google Agents Companion Paper"]
    GP --> OC["OpenAI Cookbook"]
    GP --> LLMEH["LLM Engineer Handbook"]
```

Sources: [README.md:29-56]()

---

## Reference Table

The following table lists every entry in the Guides & Playbooks sub-section as it appears in the README, with its originating organization and described purpose.

| Title | Organization | Starred | Description | README Line |
|---|---|---|---|---|
| Building Effective Agents | Anthropic | ⭐ | Patterns, pitfalls, and tradeoffs for designing AI agents | [README.md:34]() |
| OpenAI Agents Guide | OpenAI | | Practical guide on building agents | [README.md:35]() |
| Google AI Agents Paper | Google | | Practical guide to building AI agents | [README.md:36]() |
| Google Agents Companion Paper | Google | | Supplementary guide to the AI Agents Paper | [README.md:37]() |
| OpenAI Cookbook | OpenAI | | Example code, recipes, and best practices for working with OpenAI APIs | [README.md:38]() |
| LLM Engineer Handbook | SylphAI-Inc (community) | | Curated reference links for AI engineers | [README.md:39]() |

Sources: [README.md:33-39]()

---

## Entry Details

### Building Effective Agents — Anthropic

The highest-priority entry in this section, marked with a ⭐ star in the README. This guide addresses the design of AI agents at a pattern level: when to use agents, how to structure them, and what failure modes to anticipate. It is referenced as a starting point for agent architecture decisions before selecting any framework.

[README.md:34]()

---

### OpenAI Agents Guide

A PDF guide published by OpenAI covering practical agent construction patterns. Focuses on actionable implementation rather than theory.

[README.md:35]()

---

### Google AI Agents Paper and Companion

Google published two related documents on agents as Kaggle white papers. The primary paper covers the full agent design space; the companion paper provides supplementary material. Both are authored from a practitioner perspective.

[README.md:36-37]()

---

### OpenAI Cookbook

A living reference of code examples, recipes, and API usage patterns for the OpenAI API surface. Unlike the guides above, it focuses on concrete, executable patterns rather than design philosophy.

[README.md:38]()

---

### LLM Engineer Handbook

A community-maintained GitHub repository (`SylphAI-Inc/LLM-engineer-handbook`) described in the README as "a goldmine of useful links for AI engineers." Functions as a secondary index of AI engineering resources.

[README.md:39]()

---

## Diagram: Organizational Coverage and Topic Focus

**Diagram 2: Mapping README guide entries to organizations and their topic focus**

```mermaid
graph LR
    subgraph "Anthropic"
        BEA["Building Effective Agents\n[README.md:34]"]
    end

    subgraph "OpenAI"
        OAG["OpenAI Agents Guide\n[README.md:35]"]
        OC["OpenAI Cookbook\n[README.md:38]"]
    end

    subgraph "Google"
        GAIP["Google AI Agents Paper\n[README.md:36]"]
        GACP["Google Agents Companion Paper\n[README.md:37]"]
    end

    subgraph "Community"
        LLMEH["LLM Engineer Handbook\n[README.md:39]"]
    end

    BEA --> AgentDesign["Agent Design Patterns\nand Tradeoffs"]
    OAG --> AgentImpl["Agent Implementation\nGuidelines"]
    GAIP --> AgentImpl
    GACP --> AgentImpl
    OC --> APIUsage["API Recipes\nand Code Examples"]
    LLMEH --> CuratedLinks["Curated Resource\nIndex"]
```

Sources: [README.md:33-39]()

---

## Editorial Notes

The README's introductory note for the entire AI Engineering section reads:

> _Personal note: you don't need tons of frameworks — start with simple LLM calls and work up._

[README.md:31]()

This reflects the editorial intent behind the Guides & Playbooks sub-section: the listed documents are meant to inform architectural decisions **before** committing to a specific framework. The star marker on *Building Effective Agents* signals that the Anthropic guide is the recommended first read.

The guides and playbooks in this section are all external documents (hosted by their respective organizations or on community platforms). They are not tooling or libraries — they are reference texts. This distinguishes them from the entries in [Agent Frameworks](#2.2.2), which are installable software components.

Sources: [README.md:29-39]()

---

# Page: Agent Frameworks

# Agent Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the six agent frameworks listed under the `🤖 Frameworks` sub-section of the `AI Engineering` section in [README.md:41-47](). The scope here is limited to agent orchestration and multi-agent frameworks. For data ingestion and retrieval pipelines, see [RAG Systems](#2.2.3). For model evaluation tooling, see [Evaluation](#2.2.4). For conceptual guides on agent design (Anthropic, OpenAI, Google), see [Guides and Playbooks](#2.2.1).

---

## What Is an Agent Framework?

In the context of this repository, an agent framework is a library or toolkit that manages the control flow between one or more LLM calls, tools, and external services. Frameworks in this category handle concerns such as:

- **Orchestration** — sequencing steps, routing between agents, managing retries
- **State management** — persisting context across multi-step workflows
- **Tool use** — binding external functions or APIs to model calls
- **Multi-agent coordination** — enabling multiple models to communicate and collaborate
- **Output typing** — enforcing structured, validated responses from LLM calls

The README editorial note accompanying this section is worth quoting directly ([README.md:31-32]()):

> _"You don't need tons of frameworks — start with simple LLM calls and work up."_

This reflects a deliberate philosophy: frameworks add abstraction overhead; choose one only when the problem warrants it.

---

## Framework Summary

| Framework | Organization | Primary Design Philosophy | Key Distinguishing Features |
|---|---|---|---|
| PocketFlow | The Pocket | Minimalist / educational | ~100 lines of core code; designed for learning |
| Google ADK | Google | Full-featured development kit | Python & Java SDKs; A2A protocol; MCP support |
| Pydantic-AI | Pydantic | Typed, structured outputs | Built on Pydantic models; predictable, safe LLM outputs |
| LangGraph | LangChain | Stateful graph execution | Multi-agent workflows as directed graphs; built on LangChain |
| CrewAI | CrewAI | Task-oriented orchestration | Structured tasks; human-in-the-loop (HITL) controls |
| AutoGen | Microsoft | Multi-agent conversation | Agent-to-agent messaging; collaborative reasoning |

Sources: [README.md:41-47]()

---

## Framework Detail

### PocketFlow

[README.md:42]()

- **Origin:** The Pocket
- **Design philosophy:** Radically minimalist. The entire framework core is approximately 100 lines of code.
- **Primary use case:** Learning how agent frameworks work internally, before introducing larger abstractions. The README explicitly recommends it as a _"fantastic way to learn."_
- **Distinguishing characteristic:** Size is the feature. By keeping the codebase tiny, PocketFlow makes the mechanics of agent orchestration transparent and auditable.

---

### Google ADK

[README.md:43]()

- **Origin:** Google
- **Design philosophy:** Production-grade development kit with first-class local development tooling.
- **Language support:** Python and Java.
- **Distinguishing characteristics:**
  - **A2A (Agent-to-Agent)** protocol support — a standardized communication layer for agents to interact with each other.
  - **MCP (Model Context Protocol)** support — a protocol for passing structured context to models.
  - Described as having a strong local development experience, making it practical for iteration before deployment.

---

### Pydantic-AI

[README.md:44]()

- **Origin:** Pydantic (the organization behind the widely-used Python data validation library)
- **Design philosophy:** Type-safe, structured LLM orchestration. Outputs are defined and validated as Pydantic models.
- **Distinguishing characteristic:** Prioritizes predictability. LLM outputs are constrained to typed schemas at the framework level, reducing the risk of malformed or unexpected responses propagating through a system.
- **Best suited for:** Applications where downstream code must consume LLM responses programmatically and where type safety is a hard requirement.

---

### LangGraph

[README.md:45]()

- **Origin:** LangChain
- **Design philosophy:** Represent multi-agent workflows as stateful directed graphs.
- **Distinguishing characteristics:**
  - Workflows are modeled as nodes (agents/steps) and edges (transitions), making complex branching logic explicit and inspectable.
  - Built on top of LangChain, so it inherits LangChain's integrations with models, tools, and memory backends.
  - State is a first-class concept — each node can read and write to a shared state object that persists across the graph execution.

---

### CrewAI

[README.md:46]()

- **Origin:** CrewAI
- **Design philosophy:** Structure multi-agent work as discrete tasks assigned to agents with defined roles.
- **Distinguishing characteristics:**
  - **HITL (Human-in-the-Loop)** controls — the framework has built-in mechanisms to pause execution and request human input or approval.
  - Tasks and roles are explicit constructs, making workflow intent readable and auditable without tracing low-level code.
- **Best suited for:** Workflows that require human oversight at defined checkpoints.

---

### AutoGen

[README.md:47]()

- **Origin:** Microsoft
- **Design philosophy:** Enable multiple agents to collaborate through structured conversation.
- **Distinguishing characteristics:**
  - Agents communicate via a message-passing model; each agent can be backed by an LLM, a human, or a tool-executor.
  - Designed for problems that benefit from agents critiquing, extending, or correcting each other's outputs.
- **Best suited for:** Reasoning tasks, code generation with review, and research workflows where iterative agent dialogue improves quality.

Sources: [README.md:41-47]()

---

## Framework Positioning Diagram

The following diagram maps each framework to its primary architectural characteristics as named in the README source.

**Diagram: Framework Characteristics by Architecture**

```mermaid
graph TD
    FRAMEWORKS["Agent Frameworks\n(README.md lines 41-47)"]

    FRAMEWORKS --> PF["PocketFlow"]
    FRAMEWORKS --> ADK["Google ADK"]
    FRAMEWORKS --> PAI["Pydantic-AI"]
    FRAMEWORKS --> LG["LangGraph"]
    FRAMEWORKS --> CA["CrewAI"]
    FRAMEWORKS --> AG["AutoGen"]

    PF --> PF1["~100 lines of code"]
    PF --> PF2["Educational / Minimalist"]

    ADK --> ADK1["A2A Protocol"]
    ADK --> ADK2["MCP Support"]
    ADK --> ADK3["Python + Java SDKs"]

    PAI --> PAI1["Pydantic Model Outputs"]
    PAI --> PAI2["Typed / Structured LLM Calls"]

    LG --> LG1["Stateful Graph Execution"]
    LG --> LG2["Built on LangChain"]
    LG --> LG3["Multi-Agent Workflows"]

    CA --> CA1["Structured Tasks"]
    CA --> CA2["HITL Controls"]

    AG --> AG1["Multi-Agent Conversation"]
    AG --> AG2["Microsoft"]
    AG --> AG3["Agent-to-Agent Messaging"]
```

Sources: [README.md:41-47]()

---

## Framework Layer in the AI Engineering Stack

Agent frameworks sit at Layer 3 of the production AI stack described by this repository. They consume outputs from foundation models (Layer 1) and optionally operate on context augmented by RAG pipelines (Layer 2). Their outputs feed into evaluation tooling (Layer 4).

**Diagram: Agent Frameworks in the Production Stack**

```mermaid
flowchart BT
    subgraph L1["Layer 1: Foundation Models"]
        GPT["ChatGPT"]
        Claude["Claude"]
        Gemini["Gemini"]
        Mistral["Mistral"]
        DeepSeek["DeepSeek"]
    end

    subgraph L2["Layer 2: RAG Systems"]
        LlamaIndex["LlamaIndex"]
        Haystack["Haystack"]
        Docling["Docling"]
    end

    subgraph L3["Layer 3: Agent Frameworks"]
        PocketFlow["PocketFlow\n(minimalist)"]
        GoogleADK["Google ADK\n(A2A + MCP)"]
        PydanticAI["Pydantic-AI\n(typed outputs)"]
        LangGraph["LangGraph\n(stateful graphs)"]
        CrewAI["CrewAI\n(HITL + tasks)"]
        AutoGen["AutoGen\n(multi-agent conversation)"]
    end

    subgraph L4["Layer 4: Evaluation"]
        OpenAIEvals["OpenAI Evals"]
    end

    L1 -->|"model calls"| L3
    L2 -->|"augmented context"| L3
    L3 -->|"outputs assessed by"| L4
```

Sources: [README.md:41-57]()

---

## Decision Guide

Use the following criteria to narrow framework selection:

| Situation | Recommended Framework |
|---|---|
| Learning how agents work internally | PocketFlow |
| Need typed, validated LLM outputs in Python | Pydantic-AI |
| Complex branching workflows with persistent state | LangGraph |
| Workflows requiring human approval at checkpoints | CrewAI |
| Multiple agents reasoning collaboratively | AutoGen |
| Google Cloud deployment with A2A / MCP integration | Google ADK |

> **Note:** The README explicitly cautions against over-adopting frameworks. For simple use cases, direct LLM API calls may be sufficient before introducing any of the above. See the guidance in [Guides and Playbooks](#2.2.1) for patterns that work without dedicated frameworks.

Sources: [README.md:31-32](), [README.md:41-47]()

---

# Page: RAG Systems

# RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the three Retrieval-Augmented Generation (RAG) frameworks listed under the AI Engineering section of the README. It covers what RAG means in this context, the role each framework plays in a production data pipeline, and how they relate to one another.

For the broader AI Engineering section that contains RAG Systems alongside Agent Frameworks, Guides, and Evals, see [2.2](#2.2). For the agent orchestration frameworks that consume RAG-augmented context, see [2.2.2](#2.2.2).

---

## What is RAG?

Retrieval-Augmented Generation (RAG) is a pattern for grounding LLM responses in private or external data that was not present in the model's training set. Instead of fine-tuning a model, documents are ingested, chunked, embedded, and stored in a vector index. At query time, semantically relevant chunks are retrieved and injected into the prompt as additional context before the LLM generates a response.

The README frames RAG as a core concern of AI engineering [README.md:5](), listing it explicitly alongside agents, evals, and guardrails as the primary technical challenges when shipping AI systems.

Three frameworks are listed under the `📦 Retrieval-Augmented Generation (RAG)` heading [README.md:49-52]():

| Framework | Primary Role | Key Characteristic |
|---|---|---|
| **Docling** | Document ingestion | Converts heterogeneous document formats into structured representations for downstream indexing |
| **LlamaIndex** | Indexing and querying | Full data framework: ingest, index, and query private data with LLMs |
| **Haystack** | Pipeline orchestration | Modular, composable search/RAG pipelines with swappable components |

---

## Pipeline Architecture

The three frameworks occupy distinct but compatible layers of a RAG pipeline. Docling sits at the ingestion boundary; LlamaIndex and Haystack each provide a full stack from ingestion through retrieval and generation, and can receive pre-processed documents from Docling.

**Diagram: RAG Data Flow with Framework Placement**

```mermaid
flowchart LR
    RAW["Raw Documents\n(PDF, HTML, DOCX, Markdown)"]

    subgraph INGEST["Ingestion Layer"]
        DC["Docling\nDocumentConverter"]
    end

    subgraph INDEX_A["LlamaIndex Stack"]
        SDR["SimpleDirectoryReader"]
        VSI["VectorStoreIndex"]
        SC["StorageContext"]
        QE["QueryEngine"]
        SDR --> VSI
        SC --> VSI
        VSI --> QE
    end

    subgraph INDEX_B["Haystack Stack"]
        DW["DocumentWriter"]
        DS["DocumentStore"]
        RET["Retriever"]
        HP["Pipeline"]
        DW --> DS
        DS --> RET
        RET --> HP
    end

    LLM["Foundation Model\n(GPT, Claude, Gemini, etc.)"]
    RESP["Augmented Response"]
    QUERY["User Query"]

    RAW --> DC
    DC -->|"DoclingDocument"| SDR
    DC -->|"DoclingDocument"| DW
    QUERY --> QE
    QUERY --> HP
    QE --> LLM
    HP --> LLM
    LLM --> RESP
```

Sources: [README.md:49-52]()

---

## Framework Reference

### Docling

**Role:** Document ingestion pre-processor.

Docling is listed with a starred recommendation [README.md:52]() as the preferred tool for converting raw documents into a form suitable for RAG indexing. Its primary contribution is handling format diversity — PDFs, Word documents, HTML, and other file types — and producing structured output (`DoclingDocument`) that downstream indexers can consume directly.

Docling operates at **Layer 2** of the technical stack (Data Ingestion & RAG), and its output feeds into either LlamaIndex or Haystack rather than acting as a standalone RAG solution.

**Typical integration point:** The `DocumentConverter` class is the primary entry point. Its output, `DoclingDocument`, can be passed to LlamaIndex's `SimpleDirectoryReader` or Haystack's `DocumentWriter` component.

---

### LlamaIndex

**Role:** End-to-end data framework for indexing and querying.

LlamaIndex is described as a "data framework for ingesting, indexing, and querying private data with LLMs" [README.md:50](). It provides a complete RAG stack from document loading through vector storage and query execution.

Key abstractions:

| Component | Purpose |
|---|---|
| `SimpleDirectoryReader` | Loads documents from a directory or individual files |
| `VectorStoreIndex` | Builds and manages the vector index over document chunks |
| `StorageContext` | Configures which vector store and document store backends to use |
| `QueryEngine` | Executes user queries against the index and assembles LLM prompts |

LlamaIndex is designed to be the primary interface between raw data and LLM-based retrieval. Agent frameworks listed in [2.2.2](#2.2.2) (e.g., LangGraph, CrewAI) can call into a `QueryEngine` as a tool.

---

### Haystack

**Role:** Modular, pipeline-based search and RAG orchestration.

Haystack is described as an "open-source search/RAG framework with modular pipelines" [README.md:51](). Its distinguishing characteristic is composability: each processing step (document writing, retrieval, reading) is an independent component that can be wired into a `Pipeline` object and swapped without changing the rest of the graph.

Key abstractions:

| Component | Purpose |
|---|---|
| `Pipeline` | Directed graph that wires processing components together |
| `DocumentStore` | Storage backend for documents and their embeddings |
| `DocumentWriter` | Writes ingested documents into a `DocumentStore` |
| `Retriever` | Queries the `DocumentStore` for relevant documents given a query |
| `Reader` | Extracts answers from retrieved documents (for extractive QA) |

Haystack suits use cases that require frequent reconfiguration of pipeline topology, such as switching between sparse and dense retrieval or adding re-rankers.

---

## Framework Comparison

**Diagram: Framework Responsibilities Mapped to Code Entities**

```mermaid
graph TD
    subgraph DOCLING["Docling"]
        CONV["DocumentConverter\n(entry point)"]
        DOC["DoclingDocument\n(output format)"]
        CONV --> DOC
    end

    subgraph LLAMAINDEX["LlamaIndex"]
        READER["SimpleDirectoryReader\n(loading)"]
        IDX["VectorStoreIndex\n(indexing)"]
        CTX["StorageContext\n(backend config)"]
        ENGINE["QueryEngine\n(query interface)"]
        READER --> IDX
        CTX --> IDX
        IDX --> ENGINE
    end

    subgraph HAYSTACK["Haystack"]
        PIPE["Pipeline\n(orchestration graph)"]
        STORE["DocumentStore\n(storage backend)"]
        WRITER["DocumentWriter\n(ingestion)"]
        RETRIEVER["Retriever\n(search)"]
        WRITER --> STORE
        STORE --> RETRIEVER
        RETRIEVER --> PIPE
    end

    DOC -->|"feeds into"| READER
    DOC -->|"feeds into"| WRITER
```

Sources: [README.md:49-52]()

---

## Position in the AI Engineering Stack

RAG Systems occupy **Layer 2** of the production AI engineering stack described in the repository. They sit between the raw document corpus and the agent orchestration layer (Layer 3). The augmented context they produce is passed to the LLM via a foundation model call.

```mermaid
flowchart TB
    L1["Layer 1: Foundation Models\n(ChatGPT, Claude, Gemini, Mistral, DeepSeek)"]
    L2["Layer 2: RAG Systems\nDocling  LlamaIndex  Haystack"]
    L3["Layer 3: Agent Frameworks\nLangGraph  CrewAI  PocketFlow  AutoGen  Pydantic-AI  Google ADK"]
    L4["Layer 4: Evaluation\nOpenAI Evals"]

    L2 -->|"augmented context"| L3
    L1 -->|"model calls"| L2
    L1 -->|"model calls"| L3
    L3 -->|"outputs assessed by"| L4
```

For the agent frameworks that consume RAG output at Layer 3, see [2.2.2](#2.2.2). For the evaluation tooling at Layer 4, see [2.2.4](#2.2.4). For foundation models at Layer 1, see [4.1](#4.1).

Sources: [README.md:29-56]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Evals** sub-section of AI Engineering in `README.md` [README.md:54-56](). It defines what "evals" means in the context of AI engineering and describes the one listed framework: **OpenAI Evals**.

For context on the broader AI Engineering section, see [2.2](#2.2). For the RAG pipelines whose outputs evals are used to assess, see [2.2.3](#2.2.3). For the agent frameworks that produce the outputs under evaluation, see [2.2.2](#2.2.2).

---

## What Are Evals?

"Evals" (evaluations) are structured, repeatable test suites that measure the quality and correctness of LLM outputs. In AI engineering, evals serve a role analogous to automated tests in traditional software development: they let engineers verify that a model or system behaves as expected, and detect regressions when models, prompts, or pipelines change.

Evals are distinct from training-time metrics (e.g., loss, perplexity). They measure **task-level performance** — whether a model answers a question correctly, follows instructions, avoids prohibited outputs, or meets application-specific criteria.

| Concept | Traditional Software | AI Engineering |
|---|---|---|
| Correctness testing | Unit tests | Evals |
| Regression detection | CI test suite | Eval benchmark suite |
| Quality gate | Test pass / fail | Eval score threshold |
| Tooling | pytest, JUnit | OpenAI Evals, custom harnesses |
| Execution trigger | Commit / PR | Model update, prompt change |

---

## Role in the Production AI Stack

Evaluation is the topmost layer in the AI engineering stack described in the README. It receives outputs from agent orchestration and RAG systems and produces quality signals that feed back into design decisions at lower layers.

**Diagram: Evaluation Layer in the AI Engineering Stack**

```mermaid
flowchart TD
    L1["Layer 1: Foundation Models\n(ChatGPT, Claude, Gemini, Mistral, DeepSeek)"]
    L2["Layer 2: RAG\n(LlamaIndex, Haystack, Docling)"]
    L3["Layer 3: Agent Orchestration\n(PocketFlow, LangGraph, CrewAI, AutoGen, Google ADK)"]
    L4["Layer 4: Evals\n(OpenAI Evals — github.com/openai/evals)"]

    L1 -->|"model calls"| L2
    L1 -->|"model calls"| L3
    L2 -->|"augmented context"| L3
    L3 -->|"outputs submitted for assessment"| L4
    L4 -.->|"quality signals inform prompt and system design"| L3
    L4 -.->|"model selection signals"| L1
```

Sources: [README.md:29-56]()

---

## OpenAI Evals

The single framework listed under this section is **OpenAI Evals** [README.md:56]():

> **OpenAI Evals** — OpenAI's framework for writing evals

OpenAI Evals (`github.com/openai/evals`) is an open-source evaluation harness. It provides:

- A **YAML-based registry** of eval definitions stored under `evals/registry/evals/`
- A set of built-in **eval classes** covering common assessment patterns
- A **CLI runner** (`oaieval`) for executing any registered eval against a model endpoint
- A **`CompletionFn`** interface that abstracts the model under evaluation, making evals model-agnostic

### Built-in Eval Classes

OpenAI Evals ships with eval classes targeting different assessment patterns. These classes are referenced by fully qualified Python paths in eval YAML definitions (e.g., `evals.elsuite.basic.match:Match`).

| Class | Module Path | Assessment Pattern | Typical Use Case |
|---|---|---|---|
| `Match` | `evals.elsuite.basic.match` | Exact string match | Deterministic, factual Q&A |
| `Includes` | `evals.elsuite.basic.includes` | Substring match | Flexible output checking |
| `FuzzyMatch` | `evals.elsuite.basic.fuzzy_match` | Approximate string match | Spelling/phrasing tolerance |
| `ModelBasedClassify` | `evals.elsuite.modelgraded.classify` | LLM-as-judge | Subjective quality, safety checks |
| `Battle` | `evals.elsuite.modelgraded.battle` | Pairwise comparison | Comparing two model outputs head-to-head |

### Framework Component Map

**Diagram: OpenAI Evals — Registry, Eval Classes, and Runner**

```mermaid
flowchart LR
    subgraph "Registry (evals/registry/)"
        EVALSyaml["evals/registry/evals/*.yaml\n(EvalSpec definitions)"]
        MODELSyaml["evals/registry/models/*.yaml\n(CompletionFn registrations)"]
    end

    subgraph "Eval Classes (evals/elsuite/)"
        Match["Match\n(basic.match)"]
        Includes["Includes\n(basic.includes)"]
        FuzzyMatch["FuzzyMatch\n(basic.fuzzy_match)"]
        ModelBasedClassify["ModelBasedClassify\n(modelgraded.classify)"]
        Battle["Battle\n(modelgraded.battle)"]
    end

    subgraph "Runner"
        CLI["oaieval CLI\noaieval <completion_fn> <eval_name>"]
        CompletionFn["CompletionFn\n(abstract model interface)"]
        OpenAIChatCompletionFn["OpenAIChatCompletionFn\n(concrete implementation)"]
        ResultsLog["results.jsonl\n(output log)"]
    end

    EVALSyaml -->|"specifies class and args"| Match
    EVALSyaml -->|"specifies class and args"| Includes
    EVALSyaml -->|"specifies class and args"| FuzzyMatch
    EVALSyaml -->|"specifies class and args"| ModelBasedClassify
    EVALSyaml -->|"specifies class and args"| Battle
    MODELSyaml -->|"registers"| OpenAIChatCompletionFn
    OpenAIChatCompletionFn -->|"implements"| CompletionFn
    CLI -->|"resolves eval from registry"| EVALSyaml
    CLI -->|"resolves model from registry"| MODELSyaml
    CompletionFn -->|"provides model outputs to"| Match
    CompletionFn -->|"provides model outputs to"| ModelBasedClassify
    Match -->|"writes pass/fail to"| ResultsLog
    ModelBasedClassify -->|"writes score to"| ResultsLog
```

Sources: [README.md:54-56]()

---

## Practical Progression for Adopting Evals

The README's editorial note [README.md:31-32]() advises starting simple and working up in complexity:

> _you don't need tons of frameworks — start with simple LLM calls and work up._

This principle applies directly to evaluation. A practical adoption path:

| Stage | Approach | When to Use |
|---|---|---|
| 1 | Manual spot-checking of model outputs | Early prototyping, < 20 test cases |
| 2 | Inline `assert` statements in integration tests | Small, deterministic tasks |
| 3 | Structured eval YAML definitions with `oaieval` | Stable task definition, > 50 test cases |
| 4 | Eval runs in CI/CD pipeline | Production systems, frequent prompt or model changes |

Moving to a framework like OpenAI Evals is warranted when the number of test cases makes manual review impractical, or when regressions need to be caught automatically across model updates.

---

## Summary

| Item | Value |
|---|---|
| README section | `#### Evals` [README.md:54-56]() |
| Listed frameworks | 1 (OpenAI Evals) |
| Framework source | `github.com/openai/evals` |
| Primary interface | `oaieval <completion_fn> <eval_name>` CLI |
| Model abstraction | `CompletionFn` interface |
| Eval definition format | YAML in `evals/registry/evals/` |
| Position in stack | Layer 4 — receives outputs from Layers 2 and 3 |

Sources: [README.md:54-56]()

---

# Page: Landmark Papers

# Landmark Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the four research papers listed under `### 📄 Landmark Papers` in [README.md:60-66](). These papers are classified under "Core Resources (Evergreen)" alongside books (see [2.1](#2.1)) and AI engineering resources (see [2.2](#2.2)). The editorial rationale, stated in the source, is that these papers are worth reading to understand the *"why" behind today's architectures* — they are not tutorials, but foundational references that explain the design decisions embedded in the frameworks and models listed elsewhere in the README.

This page covers only the four listed landmark papers. For the production frameworks built on top of these concepts, see [2.2](#2.2). For books that provide broader theoretical context, see [2.1](#2.1).

---

## Papers at a Glance

| # | Title | Year | arXiv ID | Core Concept |
|---|-------|------|----------|-------------|
| 1 | Attention Is All You Need | 2017 | `1706.03762` | Transformer architecture |
| 2 | Scaling Laws for Neural Language Models | 2020 | `2001.08361` | Model/data/compute tradeoffs |
| 3 | Language Models are Few-Shot Learners | 2020 | `2005.14165` | GPT-3, in-context learning |
| 4 | Constitutional AI | 2022 | `2212.08073` | Alignment via AI feedback (RLAIF) |

Sources: [README.md:60-66]()

---

## Conceptual Lineage

**Diagram: How the Four Papers Build on Each Other**

```mermaid
graph TD
    P1["Attention Is All You Need\n(arXiv:1706.03762 -- 2017)\nConcept: Transformer architecture\nReplaces RNN/LSTM with self-attention"]
    P2["Scaling Laws for Neural Language Models\n(arXiv:2001.08361 -- 2020)\nConcept: Power-law scaling of loss\nvs. parameters, data, and compute"]
    P3["Language Models are Few-Shot Learners\n(arXiv:2005.14165 -- 2020)\nConcept: GPT-3 in-context learning\nNo gradient updates at inference"]
    P4["Constitutional AI\n(arXiv:2212.08073 -- 2022)\nConcept: RLAIF alignment\nPrinciple-based AI feedback loop"]

    P1 -->|"Transformer enables efficient scaling"| P2
    P1 -->|"Transformer is GPT-3 backbone"| P3
    P2 -->|"Scaling laws justify 175B-parameter model"| P3
    P3 -->|"Capable models require alignment mechanisms"| P4
```

Sources: [README.md:62-65]()

---

## Concept-to-Tool Mapping

**Diagram: Paper Concepts mapped to Named README Entries**

This diagram bridges the conceptual contributions of each paper to the specific tools, models, and frameworks named in the README.

```mermaid
graph LR
    subgraph PAPERS["Landmark Papers\n(README.md lines 62-65)"]
        ATTN["Attention Is All You Need\nTransformer / self-attention"]
        SCALE["Scaling Laws for NLMs\nCompute-optimal training"]
        FEWSHOT["Few-Shot Learners\nPrompting / in-context learning"]
        CAI["Constitutional AI\nRLAIF / alignment principles"]
    end

    subgraph MODELS["Models\n(README.md lines 102-109)"]
        CHATGPT["ChatGPT"]
        CLAUDE["Claude"]
        GEMINI["Gemini"]
        MISTRAL["Mistral"]
        DEEPSEEK["DeepSeek"]
    end

    subgraph FRAMEWORKS["Agent Frameworks\n(README.md lines 42-47)"]
        POCKETFLOW["PocketFlow"]
        LANGGRAPH["LangGraph"]
        CREWAI["CrewAI"]
        AUTOGEN["AutoGen"]
        PYDANTIC["Pydantic-AI"]
    end

    subgraph GUIDES["Guides and Playbooks\n(README.md lines 34-39)"]
        BEA["Building Effective Agents\n(Anthropic)"]
    end

    ATTN -->|"foundation architecture"| CHATGPT
    ATTN -->|"foundation architecture"| CLAUDE
    ATTN -->|"foundation architecture"| GEMINI
    ATTN -->|"foundation architecture"| MISTRAL
    ATTN -->|"foundation architecture"| DEEPSEEK

    SCALE -->|"justifies frontier model size"| CHATGPT
    SCALE -->|"justifies frontier model size"| CLAUDE
    SCALE -->|"justifies frontier model size"| GEMINI

    FEWSHOT -->|"prompting paradigm enables agents"| POCKETFLOW
    FEWSHOT -->|"prompting paradigm enables agents"| LANGGRAPH
    FEWSHOT -->|"prompting paradigm enables agents"| CREWAI
    FEWSHOT -->|"prompting paradigm enables agents"| AUTOGEN
    FEWSHOT -->|"prompting paradigm enables agents"| PYDANTIC

    CAI -->|"alignment method underlies"| CLAUDE
    CAI -->|"safety philosophy informs"| BEA
```

Sources: [README.md:34-47](), [README.md:60-66](), [README.md:102-109]()

---

## Individual Paper Details

### 1. Attention Is All You Need

| Field | Value |
|---|---|
| arXiv | `1706.03762` |
| Authors | Vaswani et al. (Google Brain / Google Research) |
| Year | 2017 |
| Listed at | [README.md:62]() |

**Concept introduced:** The Transformer — a sequence-to-sequence architecture built entirely on multi-head self-attention, discarding recurrence (RNNs, LSTMs) and convolutions.

**Key mechanisms:**
- Scaled dot-product attention
- Multi-head attention
- Positional encoding (to replace sequential ordering from recurrence)
- Encoder-decoder structure

**Significance:** Every foundation model listed under `### 💬 Models` in the README ([README.md:101-109]()) — ChatGPT, Claude, Gemini, Mistral, DeepSeek, Qwen, Cohere — uses the Transformer architecture or a direct derivative of it. The paper is the single most cited architectural reference in modern AI engineering.

---

### 2. Scaling Laws for Neural Language Models

| Field | Value |
|---|---|
| arXiv | `2001.08361` |
| Authors | Kaplan et al. (OpenAI) |
| Year | 2020 |
| Listed at | [README.md:63]() |

**Concept introduced:** Empirical power-law relationships between model cross-entropy loss and three resource variables: number of parameters (*N*), training dataset size (*D*), and compute budget (*C*).

**Key findings:**

| Variable | Relationship to Loss |
|---|---|
| Parameters (*N*) | Power law: more parameters → lower loss |
| Dataset size (*D*) | Power law: more tokens → lower loss |
| Compute (*C*) | Power law: more FLOPs → lower loss |
| Optimal allocation | For fixed *C*, there is an optimal *N*/*D* ratio |

**Significance:** This paper provided the empirical foundation for the "bigger is better" investment pattern in model development. It directly informed the decision to build GPT-3 at 175B parameters, and subsequent work (notably the Chinchilla paper, not listed here) refined the optimal *N*/*D* ratio further. Understanding this paper is necessary context for evaluating why frontier models like those listed in [README.md:102-109]() are sized the way they are.

---

### 3. Language Models are Few-Shot Learners

| Field | Value |
|---|---|
| arXiv | `2005.14165` |
| Authors | Brown et al. (OpenAI) |
| Year | 2020 |
| Listed at | [README.md:64]() |

**Concept introduced:** GPT-3 (175B parameters), and the demonstration that large language models can perform tasks at inference time using only a few examples placed in the prompt — with no parameter updates (in-context learning).

**Learning modes introduced:**

| Mode | Definition |
|---|---|
| Zero-shot | Task described in natural language; no examples |
| One-shot | One example provided in the prompt |
| Few-shot | K examples (typically 10–100) provided in the prompt |

**Significance:** This paper established the *prompting paradigm* that is the operational foundation of all agent frameworks listed under `#### 🤖 Frameworks` ([README.md:42-47]()). PocketFlow, LangGraph, CrewAI, AutoGen, and Pydantic-AI all function by constructing prompts that leverage in-context learning. Without this paper's demonstration that prompt-engineered instructions reliably steer model behavior, the agent framework category would not exist in its current form.

---

### 4. Constitutional AI

| Field | Value |
|---|---|
| arXiv | `2212.08073` |
| Authors | Bai et al. (Anthropic) |
| Year | 2022 |
| Listed at | [README.md:65]() |

**Concept introduced:** Constitutional AI (CAI) — a method for aligning language models using a written set of principles (a "constitution") and AI-generated feedback, rather than per-example human annotation at scale.

**Alignment pipeline:**

```mermaid
graph TD
    CONST["Constitution\n(natural-language principles)"]
    SL["Supervised Learning Phase\nModel critiques and revises its own outputs\nusing the constitution"]
    RLAIF["RLAIF Phase\nAI feedback model ranks responses\nusing constitution as judge"]
    FINAL["Aligned Model\n(helpful, harmless, honest)"]

    CONST --> SL
    SL --> RLAIF
    RLAIF --> FINAL
```

**Key distinctions from RLHF:**

| Aspect | RLHF | Constitutional AI (RLAIF) |
|---|---|---|
| Feedback source | Human annotators | AI model guided by principles |
| Scalability | Limited by annotation cost | Scales without per-example human labels |
| Transparency | Implicit in human preferences | Explicit written principles |
| Iteration | Human labels are fixed | Constitution can be revised |

**Significance:** This is Anthropic's primary alignment methodology. Claude ([README.md:103]()) is trained using Constitutional AI. The design philosophy from this paper is directly reflected in Anthropic's "Building Effective Agents" guide ([README.md:34]()), which is the highest-starred resource in the Guides & Playbooks section (see [2.2.1](#2.2.1)). Practitioners building agents with Claude should understand CAI to reason about how the model was trained to behave under conflicting instructions.

---

## Summary: Why These Four Papers

The README groups these under "Core Resources (Evergreen)" [README.md:11-13]() with the stated rationale that they will remain valuable even as current tools become obsolete. The selection covers three distinct layers of modern AI:

| Layer | Paper | What it explains |
|---|---|---|
| Architecture | Attention Is All You Need | *How* modern models process sequences |
| Resource allocation | Scaling Laws | *Why* models are sized and trained the way they are |
| Inference behavior | Few-Shot Learners | *How* prompting steers model behavior |
| Alignment | Constitutional AI | *How* models are made safer at training time |

Together, these four papers cover the Transformer architecture, the training economics, the inference paradigm, and the safety methodology that underlie the tools and frameworks documented in the rest of the repository. For practical engineering guidance that applies these concepts, see [2.2](#2.2).

Sources: [README.md:11-13](), [README.md:60-66]()

---

# Page: Courses

# Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Courses** section of the `README.md` in the `owainlewis/awesome-artificial-intelligence` repository. It covers all structured learning resources listed under the `🎓 Courses` heading, organized by the three skill-level tiers defined in the source: **Beginner**, **Intermediate / Advanced**, and **Focused**.

This page covers only the courses listed in the main `README.md`. For tools used to build AI systems, see [Tools](#4). For curated reading material, see [Core Resources](#2).

---

## Location in the Repository

The Courses section occupies [README.md:69-87]() within the primary document. It sits between the Core Resources block (books, AI engineering guides, landmark papers) and the Newsletters section.

**Diagram: Courses in the README.md Document Structure**

```mermaid
graph TD
    README["README.md"]
    README --> CORE["🏛 Core Resources (Evergreen)\nlines 11-66"]
    README --> COURSES["🎓 Courses\nlines 69-87"]
    README --> NEWSLETTERS["📰 Newsletters\nlines 90-95"]
    README --> TOOLS["⚡ Tools\nlines 97-134"]

    COURSES --> BEG["Beginner\nlines 72-75"]
    COURSES --> INT["Intermediate / Advanced\nlines 77-80"]
    COURSES --> FOC["Focused\nlines 82-87"]
```

Sources: [README.md:69-87]()

---

## Course Tier Overview

The section header at [README.md:70]() uses the tagline _"Learn from the best — structured content for every level."_ Resources are grouped into three explicit tiers, each targeting a different starting point.

**Diagram: Skill Tier Taxonomy with README.md Line Anchors**

```mermaid
graph LR
    COURSES["README.md\n🎓 Courses (line 69)"]

    COURSES --> BEG["Beginner (line 72)"]
    COURSES --> INT["Intermediate / Advanced (line 77)"]
    COURSES --> FOC["Focused (line 82)"]

    BEG --> B1["Google Generative AI\nLearning Path"]
    BEG --> B2["Hugging Face\nLLM Course"]
    BEG --> B3["Fast.ai\nPractical Deep Learning"]

    INT --> I1["Stanford CS324\nLarge Language Models"]
    INT --> I2["Full Stack\nDeep Learning"]
    INT --> I3["MIT 6.S191\nIntro to Deep Learning"]

    FOC --> F1["DeepLearning.AI\nShort Courses"]
    FOC --> F2["Google DeepMind\nIntro to Reinforcement Learning"]
    FOC --> F3["Karpathy LLM\nZero-to-Hero"]
    FOC --> F4["Neural Nets\nZero-to-Hero"]
```

Sources: [README.md:72-87]()

---

## Beginner Courses

Listed at [README.md:73-75]().

| Course | Providing Institution | Format |
|---|---|---|
| Google Generative AI Learning Path | Google Cloud Skills Boost | Structured learning path |
| Hugging Face LLM Course | Hugging Face | Self-paced chapters |
| Fast.ai — Practical Deep Learning | fast.ai | Video + notebooks |

**Notes:**
- The Google path (`cloudskillsboost.google/paths/118`) is part of the same Google ecosystem represented in the Tools section under [Foundation Models](#4.1) (Gemini) and [Guides & Playbooks](#2.2.1) (Google AI Agents Paper).
- The Hugging Face LLM Course starts at chapter 1 (`chapter1/1`), reflecting a sequential structure.
- Fast.ai is specifically noted as **Practical** in the README, consistent with the repository's practitioner-focused editorial philosophy.

Sources: [README.md:72-75]()

---

## Intermediate / Advanced Courses

Listed at [README.md:78-80]().

| Course | Providing Institution | Focus Area |
|---|---|---|
| Stanford CS324: Large Language Models | Stanford University | LLM theory, architecture, and deployment |
| Full Stack Deep Learning | Independent (Berkeley-affiliated instructors) | End-to-end ML system building |
| MIT 6.S191: Intro to Deep Learning | MIT | Deep learning foundations and techniques |

**Notes:**
- Stanford CS324 (`stanford-cs324.github.io/winter2022/`) references the Winter 2022 cohort, which is a static archive. Readers should check for updated offerings.
- Full Stack Deep Learning (`fullstackdeeplearning.com`) aligns closely with the repository's overarching theme of production AI engineering, complementing the [AI Engineering](#2.2) section.
- MIT 6.S191 (`introtodeeplearning.com`) is a university course that is updated annually.

Sources: [README.md:77-80]()

---

## Focused Courses

Listed at [README.md:83-87]().

| Course | Provider | Format | Topic |
|---|---|---|---|
| DeepLearning.AI Short Courses | DeepLearning.AI (Andrew Ng) | Short-form video modules | Various applied AI topics |
| Google DeepMind: Introduction to Reinforcement Learning | Google DeepMind | YouTube playlist | Reinforcement learning fundamentals |
| Karpathy's LLM Zero-to-Hero | Andrej Karpathy | YouTube playlist | LLM internals from scratch |
| Neural Nets — Zero-to-Hero | Andrej Karpathy | YouTube playlist | Neural network fundamentals from scratch |

**Important:** The last two entries at [README.md:85-86]() reference the same YouTube playlist identifier (`PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ`). They are both attributed to Karpathy and point to the same resource under slightly different labels. Readers can treat these as a single playlist series.

The "Focused" tier is characterized by narrower topic scope (reinforcement learning, LLM internals) compared to the broader curricula in the Beginner and Intermediate tiers. The DeepLearning.AI short courses are the exception: they cover a wide range of applied AI topics in short, self-contained modules.

Sources: [README.md:82-87]()

---

## Cross-Reference: Courses vs. Landmark Papers

The Landmark Papers section (see [Landmark Papers](#2.3)) and the Courses section address similar conceptual territory from different angles. The table below maps conceptual overlaps:

| Landmark Paper | Related Course Coverage |
|---|---|
| Attention Is All You Need (Transformers) | Stanford CS324, MIT 6.S191, Karpathy Zero-to-Hero |
| Scaling Laws for Neural Language Models | Stanford CS324, Full Stack Deep Learning |
| Language Models are Few-Shot Learners (GPT-3) | Hugging Face LLM Course, Stanford CS324 |
| Constitutional AI | Not directly covered by listed courses |
| Reinforcement Learning (general) | Google DeepMind RL playlist, Fast.ai |

Sources: [README.md:60-87]()

---

## Summary: All Courses by Tier

```mermaid
graph TD
    subgraph "Beginner (README.md lines 73-75)"
        B1["Google Generative AI\nLearning Path"]
        B2["Hugging Face\nLLM Course"]
        B3["Fast.ai\nPractical Deep Learning"]
    end

    subgraph "Intermediate / Advanced (README.md lines 78-80)"
        I1["Stanford CS324\nLarge Language Models"]
        I2["Full Stack\nDeep Learning"]
        I3["MIT 6.S191\nIntro to Deep Learning"]
    end

    subgraph "Focused (README.md lines 83-87)"
        F1["DeepLearning.AI\nShort Courses"]
        F2["Google DeepMind\nIntro to RL"]
        F3["Karpathy\nZero-to-Hero (LLM + Neural Nets)"]
    end

    B1 --> I1
    B2 --> I1
    B3 --> I2
    I1 --> F3
    I2 --> F1
    I3 --> F2
```

> The arrows above are not prescriptive prerequisites — they indicate natural conceptual progression paths between courses based on subject matter.

Sources: [README.md:69-87]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the **Tools** section of the `awesome-artificial-intelligence` README ([README.md:97-134]()). It introduces the three sub-categories of tools curated in the list — Foundation Models, Developer Tools, and Multimedia Tools — and provides an overview of how they relate to one another.

This page does not cover AI Engineering frameworks (agent orchestration, RAG pipelines, evals). Those resources are documented in the AI Engineering section; see [AI Engineering](#2.2). For learning resources structured as courses, see [Courses](#3).

---

## Overview

The Tools section ([README.md:97-99]()) is positioned as a practical reference for practitioners who are actively building and deploying AI applications. It is deliberately selective — a small, high-signal list rather than an exhaustive catalog.

The section is divided into three named sub-sections in the source document:

| Sub-section heading | Emoji marker | Sub-page |
|---|---|---|
| `Models` | 💬 | [Foundation Models](#4.1) |
| `Code & Developer Tools` | 👨‍💻 | [Developer Tools](#4.2) |
| `Multimedia AI Tools` | 🎨 | [Multimedia Tools](#4.3) |

Sources: [README.md:97-134]()

---

## Sub-category Structure

**Tools taxonomy diagram**

```mermaid
graph TD
    TOOLS["⚡ Tools\n(README.md lines 97-134)"]

    TOOLS --> MODELS["💬 Models\n(README.md:101-109)"]
    TOOLS --> DEVTOOLS["👨‍💻 Code and Developer Tools\n(README.md:111-114)"]
    TOOLS --> MULTIMEDIA["🎨 Multimedia AI Tools\n(README.md:116-134)"]

    MODELS --> M1["ChatGPT"]
    MODELS --> M2["Claude"]
    MODELS --> M3["Gemini"]
    MODELS --> M4["Perplexity"]
    MODELS --> M5["Cohere"]
    MODELS --> M6["Mistral"]
    MODELS --> M7["Qwen"]
    MODELS --> M8["DeepSeek"]

    DEVTOOLS --> D1["Claude Code"]
    DEVTOOLS --> D2["GitHub Copilot"]
    DEVTOOLS --> D3["Cursor"]

    MULTIMEDIA --> IMG["🖼 Image\n(README.md:118-124)"]
    MULTIMEDIA --> VID["🎥 Video\n(README.md:125-128)"]
    MULTIMEDIA --> AUD["🎙 Audio\n(README.md:130-134)"]

    IMG --> I1["ChatGPT-4o Image Generation"]
    IMG --> I2["Midjourney"]
    IMG --> I3["Adobe Firefly"]
    IMG --> I4["Ideogram"]
    IMG --> I5["Flux"]

    VID --> V1["Kling"]
    VID --> V2["Google Veo 3"]
    VID --> V3["Runway"]

    AUD --> A1["ElevenLabs"]
    AUD --> A2["Suno"]
    AUD --> A3["Aiva"]
```

Sources: [README.md:97-134]()

---

## Relationship to the Broader README

The Tools section is one of four top-level branches in the README. The diagram below maps how each tool sub-category relates to the broader document structure and to the AI Engineering layer described in the Core Resources section.

**README section map with Tools highlighted**

```mermaid
graph LR
    ROOT["README.md\nAwesome Artificial Intelligence"]

    ROOT --> CORE["🏛 Core Resources\n(README.md:11-66)"]
    ROOT --> COURSES["🎓 Courses\n(README.md:69-87)"]
    ROOT --> NEWS["📰 Newsletters\n(README.md:90-95)"]
    ROOT --> TOOLS["⚡ Tools\n(README.md:97-134)"]

    CORE --> AIENG["🏗 AI Engineering\n(Frameworks, RAG, Evals)"]

    TOOLS --> MODELS["💬 Models\n(Foundation model APIs)"]
    TOOLS --> DEV["👨‍💻 Code and Dev Tools\n(IDE tooling, assistants)"]
    TOOLS --> MEDIA["🎨 Multimedia AI\n(Image, Video, Audio)"]

    AIENG -. "model calls" .-> MODELS
```

Sources: [README.md:1-135]()

---

## Sub-category Summaries

### Foundation Models ([README.md:101-109]())

Eight frontier model providers are listed. Each entry identifies the model's **primary differentiated use case** as editorially assessed in the README. These are consumer-facing or API-accessible products, not open-weight model weights.

| Model | Provider | Noted Strength |
|---|---|---|
| ChatGPT | OpenAI | General coding and reasoning |
| Claude | Anthropic | Long-context analysis, structured thinking |
| Gemini | Google | Google ecosystem integration |
| Perplexity | Perplexity AI | Quick research with live citations |
| Cohere | Cohere | Enterprise LLMs, RAG APIs |
| Mistral | Mistral AI | Lightweight, high-performance open-weight models |
| Qwen | Alibaba | Multilingual, Chinese-first applications |
| DeepSeek | DeepSeek | Cost-optimized large models, competitive reasoning |

Full documentation: [Foundation Models](#4.1)

Sources: [README.md:101-109]()

---

### Developer Tools ([README.md:111-114]())

Three tools are listed under `Code & Developer Tools`. All three are AI-augmented coding environments or IDE extensions:

| Tool | Described Function |
|---|---|
| Claude Code | IDE extensions with long-context code edits |
| GitHub Copilot | In-IDE code completion, chat, and refactors |
| Cursor | LLM-powered IDE for multi-file edits and codebase-aware chat |

Full documentation: [Developer Tools](#4.2)

Sources: [README.md:111-114]()

---

### Multimedia Tools ([README.md:116-134]())

The multimedia sub-section is further divided into three media type categories. Eleven tools are listed across the three types.

| Media Type | Count | Section in README |
|---|---|---|
| Image | 5 | [README.md:118-124]() |
| Video | 3 | [README.md:125-128]() |
| Audio | 3 | [README.md:130-134]() |

Full documentation: [Multimedia Tools](#4.3)

Sources: [README.md:116-134]()

---

# Page: Foundation Models

# Foundation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Foundation Models** listed under the `⚡ Tools → 💬 Models` section of `README.md`. It covers the nine models curated in the list, their providers, and their described primary use cases.

For AI engineering frameworks that consume these models (agent orchestration, RAG pipelines), see [AI Engineering](#2.2). For developer tools built on top of specific models, see [Developer Tools](#4.2).

---

## Overview

The `Models` sub-section ([README.md:101-110]()) catalogs general-purpose foundation models available as consumer or API products. The editorial intent is selective rather than exhaustive: each entry represents a model with a distinct, differentiated use case rather than a complete market survey.

The section sits at **Layer 1** of the implied production stack — these models are the inference endpoints that all higher-level tooling (RAG systems, agent frameworks, evaluation harnesses) ultimately call.

**Diagram: Foundation Models in the Broader Stack**

```mermaid
graph BT
    subgraph "Layer 1 — README.md lines 101-110 (Models section)"
        ChatGPT["\"ChatGPT\n(OpenAI)\""]
        Claude["\"Claude\n(Anthropic)\""]
        Gemini["\"Gemini\n(Google)\""]
        Perplexity["\"Perplexity\""]
        Cohere["\"Cohere\""]
        Mistral["\"Mistral\""]
        Qwen["\"Qwen\""]
        DeepSeek["\"DeepSeek\""]
    end

    subgraph "Layer 2 — RAG Systems (README.md lines 50-52)"
        LlamaIndex["\"LlamaIndex\""]
        Haystack["\"Haystack\""]
        Docling["\"Docling\""]
    end

    subgraph "Layer 3 — Agent Frameworks (README.md lines 42-47)"
        PocketFlow["\"PocketFlow\""]
        GoogleADK["\"Google ADK\""]
        PydanticAI["\"Pydantic-AI\""]
        LangGraph["\"LangGraph\""]
        CrewAI["\"CrewAI\""]
        AutoGen["\"AutoGen\""]
    end

    subgraph "Layer 4 — Evaluation (README.md lines 54-56)"
        OpenAIEvals["\"OpenAI Evals\""]
    end

    ChatGPT -->|"model calls"| LlamaIndex
    Claude -->|"model calls"| LangGraph
    Gemini -->|"model calls"| GoogleADK
    Cohere -->|"model calls"| Haystack
    LlamaIndex --> PocketFlow
    LangGraph --> OpenAIEvals
```

Sources: [README.md:97-110]()

---

## Model Reference Table

The following table covers all entries in the `💬 Models` section exactly as documented.

| Model | Provider | Primary Use Case |
|---|---|---|
| ChatGPT | OpenAI | General coding and reasoning |
| Claude | Anthropic | Long-context analysis and structured thinking |
| Gemini | Google | Google ecosystem integration |
| Perplexity | Perplexity AI | Quick research with live citations |
| Cohere | Cohere | Enterprise LLMs with RAG-optimized APIs |
| Mistral | Mistral AI | Lightweight, high-performance open-weight models |
| Qwen | Alibaba | Multilingual and Chinese-first applications |
| DeepSeek | DeepSeek | Cost-optimized large models with competitive reasoning |

Sources: [README.md:101-109]()

---

## Use Case Taxonomy

The eight models can be grouped by their primary differentiation axis. This diagram maps each README.md entry to a functional category.

**Diagram: README.md Model Entries by Differentiation Axis**

```mermaid
graph TD
    ModelsSection["\"README.md\n💬 Models (line 101)\""]

    ModelsSection --> GeneralPurpose["\"General Purpose\nReasoning\""]
    ModelsSection --> LongContext["\"Long Context\nAnalysis\""]
    ModelsSection --> EnterpriseAPI["\"Enterprise /\nRAG API\""]
    ModelsSection --> OpenWeight["\"Open-Weight /\nLightweight\""]
    ModelsSection --> Multilingual["\"Multilingual\""]
    ModelsSection --> ResearchGrounded["\"Research-Grounded\nRetrieval\""]
    ModelsSection --> CostOptimized["\"Cost-Optimized\""]
    ModelsSection --> EcosystemLocked["\"Ecosystem\nIntegration\""]

    GeneralPurpose --> ChatGPT["\"ChatGPT\n(line 102)\""]
    LongContext --> Claude["\"Claude\n(line 103)\""]
    EcosystemLocked --> Gemini["\"Gemini\n(line 104)\""]
    ResearchGrounded --> Perplexity["\"Perplexity\n(line 105)\""]
    EnterpriseAPI --> Cohere["\"Cohere\n(line 106)\""]
    OpenWeight --> Mistral["\"Mistral\n(line 107)\""]
    Multilingual --> Qwen["\"Qwen\n(line 108)\""]
    CostOptimized --> DeepSeek["\"DeepSeek\n(line 109)\""]
```

Sources: [README.md:101-109]()

---

## Model Detail Notes

### ChatGPT — OpenAI
([README.md:102]())

Recommended for **general coding and reasoning** tasks. The most broadly capable general-purpose model in the list. Often the default starting point for prototyping.

### Claude — Anthropic
([README.md:103]())

Recommended for **long-context analysis and structured thinking**. Claude is notable for its large context window and tendency toward verbose, well-structured responses. It is also the provider of the *Building Effective Agents* guide cited in [Guides and Playbooks](#2.2.1).

### Gemini — Google
([README.md:104]())

Recommended when **Google ecosystem integration** is required. Natural pairing with Google ADK, which is listed under [Agent Frameworks](#2.2.2).

### Perplexity
([README.md:105]())

Recommended for **quick research with live citations**. Perplexity is distinct from the other models in this list in that its output is grounded in real-time web retrieval by default, making it closer to a research assistant than a raw generation API.

### Cohere
([README.md:106]())

Recommended for **enterprise LLMs with strong retrieval-augmented generation APIs**. Cohere's explicit positioning around RAG APIs makes it a direct complement to the RAG systems documented in [RAG Systems](#2.2.3).

### Mistral
([README.md:107]())

Recommended for **lightweight, high-performance open-weight models**. Mistral is the only model in the list explicitly characterized as open-weight, which is relevant when local deployment or fine-tuning is a requirement.

### Qwen — Alibaba
([README.md:108]())

Recommended for **multilingual and Chinese-first applications**. The sole model in this list with an explicit non-English-first orientation.

### DeepSeek
([README.md:109]())

Recommended for **efficient, cost-optimized large models with competitive reasoning**. Differentiated primarily on price-to-performance ratio.

Sources: [README.md:101-109]()

---

## Provider Summary

| Provider | Model | Open-Weight |
|---|---|---|
| OpenAI | ChatGPT | No |
| Anthropic | Claude | No |
| Google | Gemini | No |
| Perplexity AI | Perplexity | No |
| Cohere | Cohere | No |
| Mistral AI | Mistral | Yes |
| Alibaba | Qwen | Partially |
| DeepSeek | DeepSeek | Partially |

Sources: [README.md:101-109]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Code & Developer Tools** sub-section of `README.md`, found at [README.md:111-114](). It covers AI-assisted coding tools — specifically coding assistants and AI-powered IDEs — as listed under the `⚡ Tools` section of the repository.

This page does not cover:
- Foundation models used by these tools (see [4.1](#4.1))
- Multimedia AI tools such as image, video, and audio generators (see [4.3](#4.3))
- Agent frameworks, RAG systems, or evals (see [2.2](#2.2))
- For a general introduction to the Tools section, see [4](#4)

---

## Location in README.md

The `👨‍💻 Code & Developer Tools` sub-section sits within the `⚡ Tools` top-level section.

**README.md Tools Section — Structural Map**

```mermaid
graph TD
    TOOLS["\"⚡ Tools\n(README.md:97)\""]
    MODELS["\"💬 Models\n(README.md:101-109)\""]
    DEVTOOLS["\"👨‍💻 Code & Developer Tools\n(README.md:111-114)\""]
    MULTIMEDIA["\"🎨 Multimedia AI Tools\n(README.md:116-133)\""]

    TOOLS --> MODELS
    TOOLS --> DEVTOOLS
    TOOLS --> MULTIMEDIA

    DEVTOOLS --> CLAUDECODE["\"Claude Code\n(README.md:112)\""]
    DEVTOOLS --> COPILOT["\"GitHub Copilot\n(README.md:113)\""]
    DEVTOOLS --> CURSOR["\"Cursor\n(README.md:114)\""]
```

Sources: [README.md:97-114]()

---

## Tools at a Glance

Three tools are listed at [README.md:111-114]():

| Tool | Provider | Integration Model | Described Use Case |
|---|---|---|---|
| `Claude Code` | Anthropic | IDE extension | Long-context code edits |
| `GitHub Copilot` | GitHub / Microsoft | IDE extension | In-IDE code completion, chat, and refactors |
| `Cursor` | Anysphere | Standalone AI-native IDE | Multi-file edits and codebase-aware chat |

Sources: [README.md:111-114]()

---

## Deployment and Capability Model

The tools split into two deployment patterns: **extension-based** (augments an existing IDE) and **native IDE** (replaces the editor itself). This distinction determines how they integrate into a developer's existing workflow.

**Deployment Pattern Map — README.md:111-114**

```mermaid
flowchart TD
    DEV["\"Developer Workflow\""]

    DEV --> EXT["\"Extension-Based Integration\""]
    DEV --> NATIVE["\"AI-Native IDE\""]

    EXT --> CLAUDECODE["\"Claude Code\nREADME.md:112\nIDE extension\nlong-context code edits\""]
    EXT --> COPILOT["\"GitHub Copilot\nREADME.md:113\nIDE extension\ncompletion + chat + refactor\""]

    NATIVE --> CURSOR["\"Cursor\nREADME.md:114\nstandalone IDE\nmulti-file edits + codebase chat\""]

    CLAUDECODE --> CLAUDE_MODEL["\"Claude (Foundation Model)\nsee page 4.1\""]
    COPILOT --> OPENAI_MODEL["\"OpenAI models\nsee page 4.1\""]
    CURSOR --> CONFIGURABLE["\"Configurable LLM backend\nsee page 4.1\""]
```

Sources: [README.md:111-114]()

---

## Tool Capability Breakdown

**Capability Matrix — README.md:111-114**

```mermaid
graph LR
    subgraph "Claude Code (README.md:112)"
        CC1["\"Long-context code edits\""]
        CC2["\"IDE extension mode\""]
    end

    subgraph "GitHub Copilot (README.md:113)"
        GC1["\"In-IDE code completion\""]
        GC2["\"In-IDE chat\""]
        GC3["\"In-IDE refactors\""]
    end

    subgraph "Cursor (README.md:114)"
        CU1["\"Multi-file edits\""]
        CU2["\"Codebase-aware chat\""]
        CU3["\"Standalone IDE\""]
    end
```

Sources: [README.md:111-114]()

---

## Individual Tool Entries

### Claude Code

**Source:** [README.md:112]()

Listed as an IDE extension from Anthropic. The README's described differentiator is **long-context code edits**, positioning this tool as suited for tasks that require reasoning across large amounts of code simultaneously — a direct consequence of Claude's large context window. The underlying model is Claude; see [4.1](#4.1) for its description as a foundation model.

---

### GitHub Copilot

**Source:** [README.md:113]()

GitHub Copilot is an in-IDE assistant from GitHub (Microsoft). The README lists three distinct capabilities:

| Capability | Description |
|---|---|
| Code completion | Inline suggestions generated as you type |
| Chat | Conversational interface embedded in the IDE |
| Refactors | AI-assisted structural changes to existing code |

Copilot augments existing IDEs (e.g., VS Code, JetBrains) rather than replacing them.

---

### Cursor

**Source:** [README.md:114]()

Cursor is a standalone, LLM-powered IDE. Unlike the extension-based tools above, it replaces the editor itself. The README highlights two capabilities:

| Capability | Description |
|---|---|
| Multi-file edits | Single operations that span multiple files in the project |
| Codebase-aware chat | Conversational interface with context drawn from the full codebase |

The "codebase-aware" framing distinguishes it from tools that operate only on the currently open file or a limited context window.

---

## Relationship to Foundation Models

All three tools in this section are consumer-facing surfaces built on top of foundation models. Those underlying models are documented separately in [4.1](#4.1). The developer tools listed here represent the **tooling layer** above those models — the interfaces developers interact with directly during software development, as opposed to API or chat access.

Sources: [README.md:97-114]()

---

# Page: Multimedia Tools

# Multimedia Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents all AI tools listed under the `🎨 Multimedia AI Tools` section of the repository's primary artifact, `README.md`. The section covers generative AI tools for three media types: image, video, and audio. These tools are consumer- and creator-facing, and are distinct from the developer-oriented tooling covered in [Developer Tools (4.2)](#4.2) and the foundation models covered in [Foundation Models (4.1)](#4.1).

---

## Location in the Repository

The Multimedia Tools content lives at [README.md:116-134](), nested under the top-level `⚡ Tools` section that begins at [README.md:97-99](). It is the third and final sub-section of `Tools`, following `Models` and `Code & Developer Tools`.

**Taxonomy Diagram: Multimedia AI Tools in README.md**

```mermaid
graph TD
    TOOLS["README.md — Tools Section\n(line 97)"]
    MODELS["Models\n(line 101)"]
    DEVTOOLS["Code and Developer Tools\n(line 111)"]
    MULTIMEDIA["Multimedia AI Tools\n(line 116)"]

    TOOLS --> MODELS
    TOOLS --> DEVTOOLS
    TOOLS --> MULTIMEDIA

    MULTIMEDIA --> IMAGE["Image\n(line 118)"]
    MULTIMEDIA --> VIDEO["Video\n(line 125)"]
    MULTIMEDIA --> AUDIO["Audio\n(line 130)"]

    IMAGE --> I1["ChatGPT-4o Image Generation\n(line 119)"]
    IMAGE --> I2["Midjourney\n(line 120)"]
    IMAGE --> I3["Adobe Firefly\n(line 121)"]
    IMAGE --> I4["Ideogram\n(line 122)"]
    IMAGE --> I5["Flux\n(line 123)"]

    VIDEO --> V1["Kling\n(line 126)"]
    VIDEO --> V2["Google Veo 3\n(line 127)"]
    VIDEO --> V3["Runway\n(line 128)"]

    AUDIO --> A1["ElevenLabs\n(line 131)"]
    AUDIO --> A2["Suno\n(line 132)"]
    AUDIO --> A3["Aiva\n(line 133)"]
```

Sources: [README.md:97-134]()

---

## Image Tools

The image sub-section ([README.md:118-124]()) lists five tools, each with a distinct primary capability. These range from integrated generation within existing chat interfaces to standalone high-resolution rendering pipelines.

| Tool | Described Use Case | Source Line |
|---|---|---|
| ChatGPT-4o Image Generation | Integrated image creation with style control | [README.md:119]() |
| Midjourney | Artistic and photorealistic images and video | [README.md:120]() |
| Adobe Firefly | Integrated into Adobe Creative Cloud | [README.md:121]() |
| Ideogram | Precise, legible text in generated images | [README.md:122]() |
| Flux | High-res, prompt-editable images (Black Forest Labs) | [README.md:123]() |

**Notable distinctions:**
- `Ideogram` is called out specifically for its handling of **text legibility** in generated images — a known weakness of many diffusion-based models.
- `Adobe Firefly` is distinguished by its **ecosystem integration** (Creative Cloud) rather than raw generation quality.
- `Flux` (from Black Forest Labs) is described as supporting **prompt-editable** output, implying iterative refinement workflows.

Sources: [README.md:118-124]()

---

## Video Tools

The video sub-section ([README.md:125-129]()) lists three tools covering a spectrum from pure generation to generation-plus-editing.

| Tool | Described Use Case | Source Line |
|---|---|---|
| Kling | Cinematic, realistic video generation | [README.md:126]() |
| Google Veo 3 | High-quality video with synchronized audio | [README.md:127]() |
| Runway | Video editing and generation | [README.md:128]() |

**Notable distinctions:**
- `Google Veo 3` is the only video tool explicitly noted for **audio synchronization**, making it distinct from pure video-frame models.
- `Runway` explicitly covers **editing** in addition to generation — it targets users who want to modify existing video as well as generate new content.

Sources: [README.md:125-129]()

---

## Audio Tools

The audio sub-section ([README.md:130-134]()) covers three tools, split between speech synthesis and music generation.

| Tool | Category | Described Use Case | Source Line |
|---|---|---|---|
| ElevenLabs | Text-to-Speech | High-quality voice synthesis from text | [README.md:131]() |
| Suno | Music Generation | AI music generation from text prompts | [README.md:132]() |
| Aiva | Music Composition | Music composition for media projects | [README.md:133]() |

**Notable distinctions:**
- `ElevenLabs` is the sole **speech** tool; the other two are music-focused.
- `Suno` and `Aiva` both target music but with slightly different framings: `Suno` is positioned as a text-prompt-driven creative tool, while `Aiva` is positioned toward **media production** (scoring for film, games, etc.).

Sources: [README.md:130-134]()

---

## Capability Map

The following diagram maps each tool to its primary capability type, bridging the README's markdown identifiers to the functional properties described in the list items.

**Capability Map: README List Items to Functional Role**

```mermaid
graph LR
    subgraph "Image — README.md lines 119-123"
        CGPT["ChatGPT-4o\nImage Generation"]
        MJ["Midjourney"]
        AF["Adobe Firefly"]
        ID["Ideogram"]
        FX["Flux"]
    end

    subgraph "Video — README.md lines 126-128"
        KL["Kling"]
        VEO["Google Veo 3"]
        RW["Runway"]
    end

    subgraph "Audio — README.md lines 131-133"
        EL["ElevenLabs"]
        SN["Suno"]
        AV["Aiva"]
    end

    subgraph "Capability Types"
        CAP_GEN["General Generation"]
        CAP_TEXT["Text-in-Image"]
        CAP_ECO["Ecosystem Integration"]
        CAP_HIRES["High-Res / Editable"]
        CAP_CINE["Cinematic Generation"]
        CAP_AUDIO_SYNC["Audio-Synchronized Video"]
        CAP_EDIT["Editing plus Generation"]
        CAP_TTS["Text-to-Speech"]
        CAP_MUSIC_PROMPT["Music from Text Prompt"]
        CAP_MEDIA_SCORE["Media Scoring / Composition"]
    end

    CGPT --> CAP_GEN
    MJ --> CAP_GEN
    AF --> CAP_ECO
    ID --> CAP_TEXT
    FX --> CAP_HIRES

    KL --> CAP_CINE
    VEO --> CAP_AUDIO_SYNC
    RW --> CAP_EDIT

    EL --> CAP_TTS
    SN --> CAP_MUSIC_PROMPT
    AV --> CAP_MEDIA_SCORE
```

Sources: [README.md:116-134]()

---

## Summary

| Media Type | Number of Tools | Source Lines |
|---|---|---|
| Image | 5 | [README.md:118-124]() |
| Video | 3 | [README.md:125-129]() |
| Audio | 3 | [README.md:130-134]() |
| **Total** | **11** | [README.md:116-134]() |

The Multimedia Tools section is the only part of the `Tools` section that is organized by output media type rather than by tooling role. This reflects the fact that these tools target **content creators and product teams** rather than AI engineers directly — they are listed as finished-product tools, not components in a pipeline. For AI engineering infrastructure tools, see [Developer Tools (4.2)](#4.2) and the [AI Engineering section (2.2)](#2.2).

Sources: [README.md:97-134]()

---

# Page: Newsletters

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

# Page: Archive and History

# Archive and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [archive/README.md](archive/README.md)

</details>



This page documents `archive/README.md` — the earlier, broader version of the resource list — and describes the specific editorial changes made between it and the current `README.md`. The purpose here is to explain *what changed and why*, not to document the current resource list itself. For documentation of the current list, see the relevant sections: [Core Resources](#2), [Courses](#3), [Tools](#4), and [Newsletters](#5).

---

## The Archive File

The archived version of the list is stored at [archive/README.md:1-246](). It predates the current `README.md` and represents an earlier editorial philosophy: a broad, community-contributed survey of the AI field rather than a curated practitioner reference.

Key characteristics of the archived document:

- **Scope**: Encyclopedic. Covers academic journals, philosophy, competitive programming, organizations, miscellaneous links, and dozens of courses.
- **Audience**: General — researchers, students, hobbyists, practitioners.
- **Contribution model**: Open contributions solicited; includes a LinkedIn and Twitter invite at [archive/README.md:5]().
- **License**: CC0 (public domain waiver), declared at [archive/README.md:242-245]().
- **Section count**: 14 top-level sections.

The current `README.md` narrows to 4 top-level sections and uses the MIT License (stored in `LICENSE`).

Sources: [archive/README.md:1-10](), [archive/README.md:241-246](), [README.md:1-5]()

---

## Section Map: Archive vs. Current

The following table maps every top-level section in `archive/README.md` to its fate in the current `README.md`.

| Archive Section | Archive Lines | Status in Current README | Notes |
|---|---|---|---|
| Tools (Chat, Images, Video, Commercial) | [archive/README.md:26-43]() | **Retained & expanded** | Reorganized under `⚡ Tools` with Models, Dev Tools, Multimedia sub-sections |
| Courses | [archive/README.md:44-91]() | **Retained & restructured** | Reduced from ~30 entries to ~10, reorganized by skill level |
| Books | [archive/README.md:93-101]() | **Retained & refocused** | Moved into `🏛 Core Resources (Evergreen)`, split into Modern/Practical and Foundational |
| Programming | [archive/README.md:103-108]() | **Dropped** | Prolog, Lisp, Java, Python tool links removed |
| Philosophy | [archive/README.md:110-117]() | **Dropped** | Superintelligence, Chinese Room, Kurzweil, etc. not carried forward |
| Free Content | [archive/README.md:119-132]() | **Dropped** | Free online textbooks and aggregation links removed |
| Code | [archive/README.md:134-139]() | **Dropped** | GitHub repo links (FANN, AIMACode, ExplainX) removed |
| Videos | [archive/README.md:141-151]() | **Dropped** | Video lecture links removed |
| Learning | [archive/README.md:153-174]() | **Dropped** | Aggregation links and learning resource lists removed |
| Organizations | [archive/README.md:176-188]() | **Dropped** | IEEE, OpenAI, DeepMind, IBM, Microsoft Research links removed |
| Journals | [archive/README.md:189-220]() | **Dropped** | 20+ academic journal links removed |
| Competitions | [archive/README.md:222-226]() | **Dropped** | MIT Battlecode, AI Challenge, AI Games removed |
| Newsletters | [archive/README.md:228-231]() | **Retained** | Same three newsletters carried forward; one added in current |
| Misc | [archive/README.md:233-239]() | **Dropped** | Reddit, AITopics, Google Experiments, OpenCog removed |
| *(not present)* | — | **Added: AI Engineering** | Entirely new section with Guides, Frameworks, RAG, Evals |

Sources: [archive/README.md:9-24](), [README.md:11-67]()

---

## Content Evolution Diagram

**Diagram: Section lineage from `archive/README.md` to `README.md`**

```mermaid
flowchart LR
    subgraph ARCH["archive/README.md"]
        A1["Tools\n(Chat/Images/Video)"]
        A2["Courses"]
        A3["Books"]
        A4["Programming"]
        A5["Philosophy"]
        A6["Free Content"]
        A7["Code"]
        A8["Videos"]
        A9["Learning"]
        A10["Organizations"]
        A11["Journals"]
        A12["Competitions"]
        A13["Newsletters"]
        A14["Misc"]
    end

    subgraph CURR["README.md"]
        C1["Tools\n(Models / Dev / Multimedia)"]
        C2["Courses\n(Beginner / Advanced / Focused)"]
        C3["Core Resources\n(Evergreen)"]
        C4["AI Engineering\n(NEW)"]
        C5["Newsletters"]
    end

    subgraph DROPPED["Dropped"]
        D1["Programming"]
        D2["Philosophy"]
        D3["Free Content"]
        D4["Code"]
        D5["Videos"]
        D6["Learning"]
        D7["Organizations"]
        D8["Journals"]
        D9["Competitions"]
        D10["Misc"]
    end

    A1 --> C1
    A2 --> C2
    A3 --> C3
    A13 --> C5

    A4 --> D1
    A5 --> D2
    A6 --> D3
    A7 --> D4
    A8 --> D5
    A9 --> D6
    A10 --> D7
    A11 --> D8
    A12 --> D9
    A14 --> D10
```

Sources: [archive/README.md:9-24](), [README.md:11-97]()

---

## What Was Dropped

### Academic and Organizational Content

The archive contained three sections oriented toward formal academic engagement:

- **Journals** ([archive/README.md:189-220]()): 20+ peer-reviewed journals including *AI & Society*, *Artificial Intelligence* (Elsevier), *Journal of Artificial Intelligence Research*, *Minds and Machines*, etc.
- **Organizations** ([archive/README.md:176-188]()): Institutional links — IEEE CIS, AAAI, Google DeepMind, OpenAI, IBM Research, Microsoft Research, Nvidia Deep Learning, Facebook AI.
- **Competitions** ([archive/README.md:222-226]()): MIT Battlecode, AI Challenge, AI Games.

None of these appear in the current `README.md`.

### Philosophy

The **Philosophy** section ([archive/README.md:110-117]()) contained 6 entries focused on long-term AI risk and cognitive science:

| Entry | Author |
|---|---|
| *Superintelligence* | Nick Bostrom |
| *Our Final Invention* | James Barrat |
| *How to Create a Mind* | Ray Kurzweil |
| *Minds, Brains, and Programs* | John Searle (1980 paper) |
| *Gödel, Escher, Bach* | Douglas Hofstadter |
| *Life 3.0* | Max Tegmark |

This entire section was removed. The editorial intent of the current README — stated at [README.md:13]() as "the foundations — these will still be valuable five years from now, even if today's tools are gone" — prioritizes engineering utility over philosophical breadth.

### Programming, Code, Videos, Learning, Free Content, Misc

These sections collectively formed an aggregation layer — links to other aggregations, free book PDFs, video lectures, and GitHub repos for AI course code. Examples:

- `archive/README.md` **Programming** ([archive/README.md:103-108]()): Prolog AI programming, Python for AI, `cbinsights` Python ML tools list.
- `archive/README.md` **Code** ([archive/README.md:134-139]()): `AIMACode` (source for Russell & Norvig), `FANN` (Fast Artificial Neural Network library), `ExplainX`, `FARGonautica`.
- `archive/README.md` **Misc** ([archive/README.md:233-239]()): OpenCog wiki, `AITopics`, `AIResources`, r/artificial, Google AI Experiments.

None of these are present in the current README.

Sources: [archive/README.md:103-239]()

---

## What Was Retained

### Tools

The archive's **Tools** section ([archive/README.md:26-43]()) listed ChatGPT, Gemini, Claude, Midjourney, DALL·E 2, Sora, Runway, and Taskade. The current `README.md` retains the same core models (ChatGPT, Gemini, Claude) under `💬 Models` ([README.md:101-109]()) and expands the multimedia section significantly, adding image generators (Ideogram, Flux, Adobe Firefly), video tools (Kling, Google Veo 3), and audio tools (ElevenLabs, Suno, Aiva).

### Courses

The archive listed approximately 30 courses ([archive/README.md:44-91]()) with no skill-level grouping. The current README reduces this to 10 courses organized into three explicit tiers: Beginner, Intermediate/Advanced, and Focused ([README.md:69-87]()). Overlapping entries include MIT 6.S191 (Intro to Deep Learning), which appears in both.

### Books

The archive's **Books** section ([archive/README.md:93-101]()) listed general ML titles (Manning publications, TensorFlow books). The current README replaces this with a curated list focused on AI engineering, placed under `🏛 Core Resources (Evergreen)` ([README.md:15-26]()), including titles by Chip Huyen, David Foster, Russell & Norvig, Goodfellow et al., and Sutton & Barto.

### Newsletters

Three of the four newsletters in the current README ([README.md:92-95]()) — The Rundown AI, AlphaSignal, Superhuman AI — directly correspond to the three in the archive ([archive/README.md:228-231]()). The current README adds a fourth: *AI Engineer* (newsletter.owainlewis.com).

Sources: [archive/README.md:26-43](), [archive/README.md:44-91](), [archive/README.md:93-101](), [archive/README.md:228-231](), [README.md:69-134]()

---

## What Was Added: AI Engineering

The most significant editorial addition in the current README is the `🏗 AI Engineering` section ([README.md:29-57]()), which has no equivalent in the archive. It represents the primary editorial reorientation of the document — from a broad AI survey to a production-focused engineering reference.

**Diagram: New `AI Engineering` section structure (file-level mapping)**

```mermaid
graph TD
    AIENG["README.md\nSection: AI Engineering\n[lines 29-57]"]

    AIENG --> GUIDES["Guides and Playbooks\n[lines 33-39]"]
    AIENG --> FRAMEWORKS["Agent Frameworks\n[lines 41-47]"]
    AIENG --> RAG["RAG Systems\n[lines 49-52]"]
    AIENG --> EVALS["Evals\n[lines 54-56]"]

    GUIDES --> G1["Building Effective Agents (Anthropic)"]
    GUIDES --> G2["OpenAI Agents Guide"]
    GUIDES --> G3["Google AI Agents Paper"]
    GUIDES --> G4["OpenAI Cookbook"]
    GUIDES --> G5["LLM Engineer Handbook"]

    FRAMEWORKS --> F1["PocketFlow"]
    FRAMEWORKS --> F2["Google ADK"]
    FRAMEWORKS --> F3["Pydantic-AI"]
    FRAMEWORKS --> F4["LangGraph"]
    FRAMEWORKS --> F5["CrewAI"]
    FRAMEWORKS --> F6["AutoGen"]

    RAG --> R1["LlamaIndex"]
    RAG --> R2["Haystack"]
    RAG --> R3["Docling"]

    EVALS --> E1["OpenAI Evals"]
```

The archive had no concept of agent frameworks, RAG pipelines, or structured evaluation frameworks as distinct resource categories. These reflect tooling that became prominent after the archive was last updated.

Sources: [README.md:29-57](), [archive/README.md:1-246]()

---

## License Change

| Document | License | Location |
|---|---|---|
| `archive/README.md` | CC0 1.0 (public domain waiver) | [archive/README.md:242-245]() |
| `README.md` (current) | MIT License | `LICENSE` file |

The archive explicitly waives all copyright ([archive/README.md:244-245]()). The current repository uses a standard MIT License, stored in the `LICENSE` file at the repository root.

Sources: [archive/README.md:241-246]()

---

## Editorial Philosophy Shift

**Diagram: Mapping editorial intent to document structure changes**

```mermaid
flowchart TD
    subgraph OLD["archive/README.md — Encyclopedic Model"]
        OE1["Community contributions welcomed\n[archive/README.md:5]"]
        OE2["14 sections, breadth-first"]
        OE3["Academic journals, orgs, competitions\n[archive/README.md:176-226]"]
        OE4["CC0 license\n[archive/README.md:242-245]"]
        OE5["No explicit audience targeting"]
    end

    subgraph NEW["README.md — Engineering Reference Model"]
        NE1["Curated, no open contributions\n[README.md:3-5]"]
        NE2["4 sections, depth-first"]
        NE3["AI Engineering section as core\n[README.md:29-57]"]
        NE4["MIT license"]
        NE5["Explicit: must-use, actively maintained\n[README.md:3]"]
    end

    OLD -->|"editorial rewrite"| NEW
```

The stated intent in the current README is "must-use, actively maintained resources" ([README.md:3]()). The archive, by contrast, was positioned as a comprehensive directory. The rewrite removed any content not directly applicable to building and shipping AI systems.

Sources: [README.md:1-5](), [archive/README.md:1-5]()