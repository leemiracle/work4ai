<!-- source: DeepWiki mcp.deepwiki.com · repo owainlewis/awesome-artificial-intelligence · page 6 Archive and History · fetched 2026-11-19 -->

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