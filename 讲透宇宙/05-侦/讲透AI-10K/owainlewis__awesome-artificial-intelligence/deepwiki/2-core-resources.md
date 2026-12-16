<!-- source: DeepWiki mcp.deepwiki.com · repo owainlewis/awesome-artificial-intelligence · page 2 Core Resources · fetched 2026-11-19 -->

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

