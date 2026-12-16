<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/drama-skills · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CHANGELOG.md
- DESIGN.md
- README.md
- README_EN.md
- docs/comic-drama-workflow.md
- examples/README.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama/SKILL.md
- skills/short-drama/references/creator-documents.md
- skills/short-drama/references/knowhow-index.md
- tests/test_shipping_boundaries.py

</details>



The `drama-skills` repository provides an AI-driven short-drama and motion-comic creation workflow designed for screenwriters, directors, and studios. It transforms raw ideas or long-form source material into production-ready scripts, visual assets, and media prompts through a suite of ten specialized agent skills [README.md:10-13]().

## Creator-First Philosophy

The architecture is built on a **Creator-First** philosophy, prioritizing human-readable Markdown files as the primary source of truth over complex JSON schemas or internal database states [README.md:29-34](). 

Key principles include:
*   **Plain-Text Truth**: Every episode is defined by five canonical Markdown documents [README.md:15-18]().
*   **Explicit Confirmation**: AI generation (images, video, TTS) never happens automatically. The system requires an explicit preview and user confirmation before calling external providers [README.md:29-32]().
*   **Provider Neutrality**: Project files remain agnostic of specific AI models. Integration with external services is handled via an isolated adapter layer [README.md:31-32]().
*   **Unified Workspace**: A local web dashboard provides a "calm director's worktable" for editing and reviewing progress [DESIGN.md:97-98]().

## The Ten-Skill Architecture

The repository is organized into ten independent yet interoperable skills. Each skill manages a specific stage of the production pipeline, from initial analysis to final review [README.md:134-145]().

### Workflow Diagram: Natural Language to Production
This diagram bridges the creative intent (Natural Language Space) to the specific code entities and skills (Code Entity Space) that handle them.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Creator Intent)"
        A["'Analyze this novel'"]
        B["'Write Episode 1'"]
        C["'Generate shot list'"]
        D["'Produce the video'"]
    end

    subgraph "Code Entity Space (Skills & Scripts)"
        S1["$short-drama-novel-analyze"]
        S2["$short-drama-write"]
        S3["$short-drama-storyboard"]
        S4["$short-drama-produce"]
        
        P1["project_tool.py"]
        P2["dashboard_server.py"]
        P3["provider_adapters.py"]
    end

    A --> S1
    B --> S2
    C --> S3
    D --> S4
    
    S1 -.-> P1
    S2 -.-> P1
    S4 --> P3
    P1 <--> P2
```
**Sources:** [README.md:109-132](), [SKILL.md:19-31](), [tests/test_shipping_boundaries.py:12-13]()

### Skill Responsibilities
| Skill | Primary Responsibility | Key Code/Reference |
| :--- | :--- | :--- |
| `short-drama` | Router, Init, LookDev, Dashboard | [SKILL.md:2-3](), `project_tool.py` |
| `short-drama-novel-analyze` | Source triage and chapter extraction | [knowhow-index.md:19-21]() |
| `short-drama-develop` | Story engine and episode mapping | [knowhow-index.md:22-30]() |
| `short-drama-write` | Screenplay and dialogue | [knowhow-index.md:33-38]() |
| `short-drama-assets` | Character, location, and prop anchors | [knowhow-index.md:39-41]() |
| `short-drama-image-prompts` | Visual reference prompts | [knowhow-index.md:42-44]() |
| `short-drama-storyboard` | Shot composition and keyframes | [knowhow-index.md:45-49]() |
| `short-drama-video-prompts` | Motion specs and timing | [knowhow-index.md:50-55]() |
| `short-drama-produce` | External generation via adapters | [README.md:144](), `provider_adapters.py` |
| `short-drama-review` | Structural and content validation | [knowhow-index.md:59-62](), `creator_markdown_check.py` |

**Sources:** [README.md:134-145](), [knowhow-index.md:17-63](), [SKILL.md:19-31]()

## System Integration & Data Flow

The system operates by transforming creator-authored Markdown into actionable production jobs. The following diagram illustrates how structured data (IDs like `SHOT-ID` and `IMG-ID`) flows from the documents into the execution layer.

```mermaid
graph LR
    subgraph "Creator Documents (.md)"
        Script["剧本.md"]
        Assets["视觉设定.md"]
        SB["分镜.md"]
    end

    subgraph "Validation & Production"
        Check["creator_markdown_check.py"]
        Tool["project_tool.py"]
        Adapters["provider_adapters.py"]
    end

    Script -- "SC-ID" --> Assets
    Assets -- "AST-ID" --> SB
    SB -- "SHOT-ID / REF-ID" --> Check
    Check -- "Verified State" --> Tool
    Tool -- "Confirmed Job" --> Adapters
    Adapters -- "Media Output" --> Media["制作成果/"]
```
**Sources:** [creator-documents.md:3-135](), [SKILL.md:93-105](), [CHANGELOG.md:124-129]()

## Navigating the Wiki

This wiki is organized to guide you through the lifecycle of a drama project:

*   **[Getting Started](#1.1)**: Installation, project initialization using `project_tool.py init`, and understanding the directory structure.
*   **[The Five Creator Documents](#1.2)**: Detailed breakdown of the Markdown formats for scripts, assets, and prompts, including the `LOCK-` continuity system.
*   **Production Pipeline (Section 2)**: Deep dives into each skill, from `novel-analyze` to `video-prompts`.
*   **Media Production & Delivery (Section 3)**: Technical details on the `production_tool.py` state machine and `provider_adapters.py` gateway.
*   **Dashboard & Workspace (Section 4)**: How to run the local `dashboard_server.py` and interact with the SPA.
*   **Review & Quality Assurance (Section 5)**: Automated validation scripts and the `short-drama-review` skill.
*   **Testing Infrastructure (Section 6)**: The `selftest.py` suite and the "Golden Project" regression fixtures.
*   **Maintainer Guide (Section 7)**: The "Know-How" promotion pipeline for contributing new rules.
*   **Glossary (Section 8)**: A comprehensive index of terms and ID prefixes (e.g., `SHOT-`, `MOTION-`, `REF-`).

**Sources:** [README.md:70-97](), [SKILL.md:11-31](), [DESIGN.md:149-152]()

---

