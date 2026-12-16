# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- CONTRIBUTING.md
- README.md
- README_EN.md
- maintainers/skills/short-drama-knowhow/SKILL.md
- maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md
- maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md
- skills/short-drama/SKILL.md
- skills/short-drama/assets/project-template/short-drama.json
- skills/short-drama/scripts/project_tool.py
- tests/test_installation_resolution.py
- tests/test_simple_lifecycle.py

</details>



This page provides technical instructions for installing the **drama-skills** suite, initializing a new short-drama project, and understanding the core directory architecture. The repository follows a **Creator-First** philosophy, prioritizing plain Markdown documents over complex JSON structures for creative work, while maintaining strict mechanical boundaries for production and delivery [README.md:10-18]().

## Installation

The suite requires **Python 3.9 or newer** [README.md:7](). It is designed to run within Agent environments like **Claude Code** or **Codex**, but can also be used via standard CLI.

### Environment Requirements
The codebase enforces a minimum Python version floor. Every script includes a `MINIMUM_PYTHON` constant that is checked at runtime [skills/short-drama/scripts/project_tool.py:29-35]().

### Automated Installation
For agents supporting GitHub repository imports, provide the URL directly:
```text
Install these skills: https://github.com/zenstory-ai/drama-skills
```
[README.md:36-41]()

### Manual Linking
Each skill is an independent installation unit [README.md:62-63](). You can link the entire suite or specific skills to your agent's skill directory:

```bash
git clone https://github.com/zenstory-ai/drama-skills.git && cd drama-skills

# For Claude Code
mkdir -p "$HOME/.claude/skills"
for skill in skills/*; do
  ln -s "$PWD/$skill" "$HOME/.claude/skills/$(basename "$skill")"
done
```
[README.md:46-60]()

**Sources:** [README.md:7-63](), [skills/short-drama/scripts/project_tool.py:29-35]()

---

## Project Initialization

Projects are initialized using the `project_tool.py` script. This sets up the configuration manifest (`short-drama.json`) and the standard directory tree [skills/short-drama/SKILL.md:49-55]().

### The `init` Command
To create a new project:
```bash
python3 skills/short-drama/scripts/project_tool.py init ./my-drama --title "My Drama" --language "zh-CN"
```
[skills/short-drama/SKILL.md:52-53]()

### Implementation Detail: `initialize_project`
The `initialize_project` function in `project_tool.py` performs the following:
1. Validates language tags against `LANGUAGE_TAG_RE` [skills/short-drama/scripts/project_tool.py:41]().
2. Creates the root directory and a `.short-drama/` hidden folder for state management [skills/short-drama/scripts/project_tool.py:98]().
3. Generates `short-drama.json` containing project metadata and `creator_authority` settings [skills/short-drama/assets/project-template/short-drama.json:1-36]().

**Sources:** [skills/short-drama/scripts/project_tool.py:41-223](), [skills/short-drama/SKILL.md:49-55](), [skills/short-drama/assets/project-template/short-drama.json:1-36]()

---

## Directory Layout

The repository uses a **dual-language naming convention**. Internal code refers to "Canonical Roles," while the filesystem uses "Creator-Facing Names" (primarily Chinese) to facilitate ease of use for human creators [skills/short-drama/scripts/project_tool.py:71-79]().

### Project Structure Table
| Role | Creator-Facing Directory | Description |
| :--- | :--- | :--- |
| `inputs` | `输入/` | Immutable source materials (novels, reference images) |
| `development` | `项目开发/` | Adaptation plans, episode maps, and story engines |
| `bible` | `设定集/` | Global visual and narrative rules |
| `episodes` | `剧集/` | Per-episode creative documents and production results |
| `delivery` | `交付/` | Final packaged artifacts for distribution |
| `creator-decisions` | `创作者决策/` | Logs of explicit choices made by the creator |
| `reviews` | `审查/` | Diagnostic reports and quality gate verdicts |

[skills/short-drama/scripts/project_tool.py:71-79]()

### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language project concepts map to specific Python classes and constants in the `project_tool.py` implementation.

**Diagram: Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Project Root'"]
        B["'Episode Directory'"]
        C["'Production Output'"]
    end

    subgraph "Code Entity Space (project_tool.py)"
        A1["PROJECT_FILE ('short-drama.json')"]
        A2["STATE_FILE ('.short-drama/state.json')"]
        B1["EPISODE_ID_RE ('EP[0-9]{3}')"]
        B2["CREATOR_DOCUMENTS (List of .md files)"]
        C1["EXPORT_MEDIA_DIRECTORY ('制作成果')"]
    end

    A -- "identifies" --> A1
    A -- "tracks state in" --> A2
    B -- "validated by" --> B1
    B -- "contains" --> B2
    C -- "stored in" --> C1
```
**Sources:** [skills/short-drama/scripts/project_tool.py:37-53](), [skills/short-drama/scripts/project_tool.py:71-79]()

---

## Running the Test Suite

The repository includes a comprehensive test suite to ensure structural integrity and prevent regression.

### Test Categories
1. **Lifecycle Tests**: Validates `publish`, `accept`, `review`, and `package` flows [tests/test_simple_lifecycle.py:92-113]().
2. **Installation Resolution**: Ensures each skill can function as a standalone unit [tests/test_installation_resolution.py:30-33]().
3. **Self-Test Script**: A utility for creators to verify their local installation [skills/short-drama/SKILL.md:112]().

### Execution Commands
Run all standard tests:
```bash
python3 -m unittest discover -s tests -v
```
[CONTRIBUTING.md:60]()

Run linting (Ruff):
```bash
ruff check --no-cache .
```
[CONTRIBUTING.md:61]()

**Sources:** [tests/test_simple_lifecycle.py:25-168](), [tests/test_installation_resolution.py:29-50](), [CONTRIBUTING.md:57-62]()

---

## Data Flow: Initialization to Dashboard

The following diagram bridges the "Creator Workspace" (Natural Language interaction) with the "Backend Implementation" (Code Entities) for the Dashboard startup sequence.

**Diagram: Dashboard Initialization Flow**
```mermaid
sequenceDiagram
    participant C as Creator (Agent/CLI)
    participant D as dashboard_server.py
    participant P as project_tool.py
    participant S as .short-drama/state.json

    Note over C,S: Command: /short-drama dashboard --detach
    C->>D: Invoke with --workspace
    D->>P: Call project_status(path)
    P->>S: Read Artifact States
    S-->>P: Return JSON Map
    P-->>D: Return Project Object
    D->>D: Start ThreadingHTTPServer
    D->>D: Write dashboard.json (PID/Port)
    D-->>C: Return URL (localhost:PORT)
```
**Sources:** [skills/short-drama/SKILL.md:56-74](), [skills/short-drama/scripts/project_tool.py:179-186](), [CHANGELOG.md:41-53]()

---

# Page: The Five Creator Documents

# 1.2 The Five Creator Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/comic-drama-workflow.md
- skills/short-drama-produce/SKILL.md
- skills/short-drama/references/creator-documents.md
- skills/short-drama/references/creator-workflow.md
- tests/test_creator_first_golden.py

</details>



The **Creator-First** philosophy in `drama-skills` centralizes all creative authority into five canonical Markdown files. These documents serve as the exclusive source of truth for the production pipeline, replacing fragmented JSON schemas with human-readable, AI-editable text files [skills/short-drama/references/creator-workflow.md:3-13]().

## Document Overview and Roles

The pipeline flows through five distinct stages, each owning a specific Markdown document. No additional structured data (JSON/JSONL) is required for the core creative loop [skills/short-drama/references/creator-workflow.md:18-20]().

| Stage | Owning Skill | Filename | Primary Role |
| :--- | :--- | :--- | :--- |
| **Scriptwriting** | `$short-drama-write` | `剧本.md` | Performable dialogue, scene headings, and sound cues. |
| **Visual Assets** | `$short-drama-assets` | `视觉设定.md` | Identity anchors, character looks, and continuity locks. |
| **Storyboarding** | `$short-drama-storyboard` | `分镜.md` | Shot grammar, duration, and frozen keyframe prompts. |
| **Image Prompts** | `$short-drama-image-prompts` | `图片提示词.md` | Production-ready image generation specs (IMG-*). |
| **Video Prompts** | `$short-drama-video-prompts` | `视频提示词.md` | Motion recipes and temporal consistency (MOTION-*). |

Sources: [skills/short-drama/references/creator-workflow.md:3-13](), [docs/comic-drama-workflow.md:28-34]()

## Technical Specifications

### 1. 剧本.md (Screenplay)
This document defines the narrative structure. It uses standard screenplay markers like `[VO]`, `[OS]`, and `[SFX]` [skills/short-drama/references/creator-documents.md:9-10]().
*   **Level 1 Heading**: Episode ID (e.g., `# EP001`).
*   **Level 2 Heading**: Scene ID (e.g., `## EP001-SC001`).
*   **Dialogue**: `Character (Performance Tip): Line`.

### 2. 视觉设定.md (Visual Assets)
Defines identity anchors for characters and locations. It introduces the **Continuity Lock** (`LOCK-...`), a mechanism to force verbatim prompt strings across the pipeline [skills/short-drama/references/creator-documents.md:12-23]().
*   **Continuity Lock Syntax**: `LOCK-ID《Name》（Scope）· 锁面：[Verbatim Prompt String]`.
*   **Validation**: The `creator_markdown_check.py` script verifies that every `MOTION-*` or `IMG-*` entry within the lock's scope contains the exact `锁面` string [skills/short-drama/references/creator-documents.md:34-35]().

### 3. 分镜.md (Storyboard)
Maps script scenes to visual shots (`SHOT-...`). It serves as the bridge between narrative and media generation [skills/short-drama/references/creator-documents.md:37-42]().
*   **Frozen Keyframe**: Each shot includes a `### 冻结关键帧提示词` section, which defines the visual state at the shot's start [skills/short-drama/references/creator-documents.md:52-53]().
*   **Reference Bindings**: Uses `REF-...` IDs to bind external images or generated assets to specific control roles (e.g., identity, composition) [skills/short-drama/references/creator-documents.md:80-82]().

### 4. 图片提示词.md & 视频提示词.md
These documents house the final, "copy-pasteable" prompts used by production adapters [skills/short-drama/references/creator-documents.md:91-94]().
*   **IMG-***: Entries in `图片提示词.md` for character sheets or environment plates.
*   **MOTION-***: Entries in `视频提示词.md` that extend `SHOT-***` definitions with motion recipes [skills/short-drama/references/creator-documents.md:106-111]().

Sources: [skills/short-drama/references/creator-documents.md:5-135](), [tests/test_creator_first_golden.py:126-132]()

## Data Flow and Reference System

The system uses a stable ID-based referencing system to link concepts across documents without requiring file paths or hashes in the creative text.

### Natural Language to Code Entity Mapping

This diagram illustrates how Markdown IDs are parsed and transformed into production jobs by the system.

**Production Job Construction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["剧本.md (SC-ID)"] -- "referenced by" --> B["分镜.md (SHOT-ID)"]
        C["视觉设定.md (LOCK-ID)"] -- "validates" --> D["图片提示词.md (IMG-ID)"]
        B -- "links to" --> E["视频提示词.md (MOTION-ID)"]
    end

    subgraph "Code Entity Space (Python)"
        F["creator_markdown_check.py"] -- "scans IDs" --> G["ArtifactRef Objects"]
        H["production_tool.py"] -- "prepare --job" --> I["Job JSON"]
        I -- "contains" --> J["source_entry (IMG/MOTION-ID)"]
        I -- "contains" --> K["reference_bindings (REF-ID)"]
    end

    D & E --> H
    G -- "determines validity" --> H
```
Sources: [skills/short-drama-produce/SKILL.md:15-24](), [skills/short-drama/references/creator-documents.md:133-135](), [tests/test_creator_first_golden.py:139-162]()

## The Production Gate

Production is the only stage where Markdown is converted into a structured `job.json`. This process follows a strict four-step "Hard Gate" to ensure creator intent is preserved and costs are controlled [skills/short-drama-produce/SKILL.md:28-40]().

**Production Pipeline Execution**
```mermaid
sequenceDiagram
    participant C as Creator (Markdown)
    participant P as production_tool.py
    participant A as provider_adapters.py
    participant O as Production Outputs

    C->>P: Request generation (e.g., "Run IMG-001")
    P->>P: prepare: Read Markdown source_entry
    P->>P: Verify reference_bindings (REF-IDs)
    P-->>C: Display Preview (Job Fingerprint)
    C->>P: confirm: Explicit Approval
    P->>A: run: Call External API (Seedance/MiniMax)
    A-->>O: Atomic File Write (剧集/EP/制作成果/)
    P->>P: audit: Hash & Path verification
```
Sources: [skills/short-drama-produce/SKILL.md:43-52](), [skills/short-drama-produce/SKILL.md:58-67](), [skills/short-drama-produce/SKILL.md:94-96]()

## Cross-Document Reference Rules

To maintain structural integrity, the following rules are enforced by the `creator_markdown_check.py` utility:

1.  **ID Uniqueness**: `IMG-*`, `MOTION-*`, `SHOT-*`, and `LOCK-*` IDs must be unique within the episode scope [skills/short-drama/references/creator-documents.md:29-30]().
2.  **Reference Integrity**: Any `IMG-ID` cited in `分镜.md` must exist as a level-2 heading in `图片提示词.md` [skills/short-drama/references/creator-documents.md:66-67]().
3.  **Verbatim Consistency**: If a `LOCK-ID` covers a shot, the `锁面` (verbatim string) must appear in the corresponding prompt entry in `视频提示词.md` [skills/short-drama/references/creator-documents.md:34-35]().
4.  **Reference Mirroring**: `视频提示词.md` must mirror the `REF-ID` declarations (Input Reference Images) found in the corresponding `分镜.md` entry exactly [skills/short-drama/references/creator-documents.md:111-112]().

Sources: [skills/short-drama/references/creator-documents.md:130-135](), [tests/test_creator_first_golden.py:215-220]()

---

# Page: Production Pipeline Architecture

# Production Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- examples/README.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama/references/contract-and-ownership.md
- skills/short-drama/references/knowhow-index.md
- skills/short-drama/references/production-form-profiles.md
- tests/test_shipping_boundaries.py

</details>



The `drama-skills` repository implements a decoupled, stage-contract production pipeline for short-drama creation. Unlike a monolithic generation approach, this architecture separates creative intent (story, script) from technical execution (assets, prompts, video). Each stage is governed by a **Skill** that manages a specific domain, ensuring that creative decisions remain stable even as media generation models change.

## The Stage-Contract Model

The pipeline operates on a "Stage-Contract" model where each skill owns a specific Markdown document. Skills reference upstream facts but never silently rewrite them.

*   **Natural Language Space**: Creators define intent in five canonical Markdown files (`剧本.md`, `视觉设定.md`, etc.).
*   **Code Entity Space**: The system enforces structural invariants, ID stability, and reference integrity via validators and the `ArtifactRef` system.

### Pipeline Flow and Ownership
The workflow is non-linear; production can begin from any existing material, provided the stage-contracts are satisfied.

```mermaid
graph TD
    subgraph "Creative Planning"
        A["$short-drama-novel-analyze"] -- "S0-S5 Analysis" --> B["$short-drama-develop"]
        B -- "Episode Map / Brief" --> C["$short-drama-write"]
    end

    subgraph "Visual & Technical Definition"
        C -- "Script Facts" --> D["$short-drama-assets"]
        C -- "Scene Beats" --> E["$short-drama-storyboard"]
        D -- "Identity Anchors" --> F["$short-drama-image-prompts"]
        E -- "Shot Boundaries" --> G["$short-drama-video-prompts"]
        F -- "Visual Projections" --> G
    end

    subgraph "Media Production"
        G -- "Specs" --> H["production_tool.py"]
        H -- "Adapter API" --> I["provider_adapters.py"]
    end

    style A stroke-dasharray: 5 5
    style I stroke-width:4px
```

**Sources:**
- [skills/short-drama/references/contract-and-ownership.md:1-13]()
- [skills/short-drama/references/knowhow-index.md:13-62]()

---

## Rule Classification System

Decisions within the pipeline are categorized by severity to distinguish between hard technical requirements and creative choices.

| Level | Meaning | Enforcement |
| :--- | :--- | :--- |
| `structural_invariant` | Local provable references, IDs, or arithmetic. | Blocked by automated validators. |
| `reviewed_invariant` | Semantic obligations requiring evidence. | Blocked by `$short-drama-review`. |
| `craft_default` | Generally helpful practices. | Overridable by creator justification. |
| `taste_option` | Purely expressive choices. | Cannot block delivery. |

**Sources:**
- [skills/short-drama/references/knowhow-index.md:64-72]()
- [skills/short-drama/references/contract-and-ownership.md:29-37]()

---

## Pipeline Stages

### 2.1 Novel Analysis & Story Development
This stage converts raw source material (novels, serials) into a structured drama plan. The `novel-analyze` skill performs triage and extraction, while `develop` builds the "Conflict Engine" and "Episode Map."
*   **Key Skill:** `$short-drama-novel-analyze`, `$short-drama-develop`
*   **Details:** See [Novel Analysis & Story Development](#2.1)

**Sources:**
- [skills/short-drama/references/knowhow-index.md:19-30]()

### 2.2 Scriptwriting
Converts episode beats into performable dialogue and scenes. It introduces production tags (`[VO]`, `[OS]`, `[SFX]`) and manages the "Screenplay Index" to track scene-to-shot mapping.
*   **Key Skill:** `$short-drama-write`
*   **Details:** See [Scriptwriting](#2.2)

**Sources:**
- [skills/short-drama/references/knowhow-index.md:33-38]()

### 2.3 Visual Assets & Continuity
Extracts characters (`CHAR-ID`), locations, and props into `视觉设定.md`. It establishes identity anchors and "Look Development" to ensure visual consistency across the series.
*   **Key Skill:** `$short-drama-assets`
*   **Details:** See [Visual Assets & Continuity](#2.3)

**Sources:**
- [skills/short-drama/references/knowhow-index.md:39-41]()
- [skills/short-drama/references/production-form-profiles.md:48-60]()

### 2.4 Storyboarding & Shot Composition
Maps script scenes to specific `SHOT-ID` blocks. It defines frozen keyframes, blocking, and shot grammar. This stage is critical for maintaining axis and eye-line continuity.
*   **Key Skill:** `$short-drama-storyboard`
*   **Details:** See [Storyboarding & Shot Composition](#2.4)

**Sources:**
- [skills/short-drama/references/knowhow-index.md:45-49]()
- [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:70-82]()

### 2.5 Image & Video Prompt Generation
The final translation layer. It projects visual anchors into `IMG-*` prompts and motion recipes into `MOTION-*` specs. It handles the arithmetic of delivery containers and timing validation.
*   **Key Skill:** `$short-drama-image-prompts`, `$short-drama-video-prompts`
*   **Details:** See [Image & Video Prompt Generation](#2.5)

**Sources:**
- [skills/short-drama/references/knowhow-index.md:42-44]()
- [skills/short-drama/references/knowhow-index.md:50-55]()

---

## System Boundaries & Security

The pipeline enforces a strict boundary between the creative workspace and the external world. Only `provider_adapters.py` is permitted to communicate with external AI providers.

```mermaid
graph LR
    subgraph "Local Workspace (Safe)"
        A["Creator Markdown"] --> B["Validators"]
        B --> C["production_tool.py"]
    end

    subgraph "External Gateway (Restricted)"
        C --> D["provider_adapters.py"]
        D -- "HTTPS / API Key" --> E["AI Providers (Seedance/MiniMax/GPT)"]
    end

    subgraph "Security Enforcement"
        F["test_shipping_boundaries.py"] -.-> D
    end
```

**Sources:**
- [tests/test_shipping_boundaries.py:12-39]()
- [skills/short-drama/references/contract-and-ownership.md:38-41]()

---

# Page: Novel Analysis & Story Development

# Novel Analysis & Story Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/golden-project/README.md
- skills/short-drama-assets/references/stage-contract.md
- skills/short-drama-develop/SKILL.md
- skills/short-drama-develop/assets/creative-brief.md
- skills/short-drama-develop/assets/episode-map.jsonl
- skills/short-drama-develop/references/adaptation-craft.md
- skills/short-drama-develop/references/director-brief-craft.md
- skills/short-drama-develop/references/episode-design.md
- skills/short-drama-develop/references/genre-and-hook-playbook.md
- skills/short-drama-develop/references/genre-cards.md
- skills/short-drama-develop/references/mechanism-loop.md
- skills/short-drama-develop/references/multi-episode-intake.md
- skills/short-drama-develop/references/premise-devices.md
- skills/short-drama-develop/references/stage-contract.md
- skills/short-drama-develop/references/story-craft.md
- skills/short-drama-develop/scripts/episode_intake.py
- skills/short-drama-novel-analyze/SKILL.md
- skills/short-drama-novel-analyze/references/adaptation-triage.md
- skills/short-drama-novel-analyze/references/adaptation-value.md
- skills/short-drama-novel-analyze/references/aggregation-and-entities.md
- skills/short-drama-novel-analyze/references/chapter-extraction.md
- skills/short-drama-novel-analyze/references/stage-contract.md
- skills/short-drama-novel-analyze/scripts/novel_index.py
- tests/test_episode_intake.py
- tests/test_novel_index.py
- tests/test_output_language.py
- tests/test_voice_direction.py

</details>



The upstream creative pipeline transforms raw source material—ranging from long-form web novels to scattered series notes—into a structured, performable episode plan. This process is divided into two primary skills: `short-drama-novel-analyze` (extracting structure from raw text) and `short-drama-develop` (building the dramatic engine and episode map).

## 1. Novel Analysis ($short-drama-novel-analyze)

This stage focuses on **structural extraction** rather than creative rewriting. It provides a traceable analysis layer where every dramatic function is mapped back to specific byte spans in the source text [skills/short-drama-novel-analyze/SKILL.md:9-14]().

### 1.1 Analysis Pipeline (S0–S5)

The analysis follows a six-stage pipeline, transitioning from mechanical indexing to adaptation strategy:

| Stage | Name | Key Activity | Primary Output |
| :--- | :--- | :--- | :--- |
| **S0** | Indexing | Mechanical chapter boundary detection using `novel_index.py`. | `_index.json` |
| **S1** | Triage | Sampling chapters to assess "screen-readiness" vs "prose-only". | `triage.md` |
| **S2** | Extraction | Concurrent extraction of dramatic functions per chapter. | `chapters/ch-<N>-extract.md` |
| **S3** | Aggregation | Grouping chapters into story units and rhythm maps. | `story-units.md` |
| **S4** | Merging | Consolidating character aliases and world-building rules. | `characters.md` |
| **S5** | Value Assessment | Final adaptation candidates and production burden analysis. | `adaptation-value.md` |

**Sources:** [skills/short-drama-novel-analyze/SKILL.md:57-64]()

### 1.2 The Indexing Truth (novel_index.py)

To prevent "span drift" (where different agents see different chapter boundaries), `novel_index.py` serves as the single source of truth for slicing. It handles Arabic and Chinese numerals (including complex forms like "两百" or "千") and filters out table-of-contents noise [skills/short-drama-novel-analyze/scripts/novel_index.py:37-49, 141-158]().

**Novel Indexing Logic Flow**
```mermaid
graph TD
    A["Raw Source (.txt)"] --> B["novel_index.py index"]
    B --> C["Heading Detection (Regex)"]
    C --> D{"Unit Selection"}
    D -- "Dominant Unit (章/回/节)" --> E["Problem Check (Gaps/Duplicates)"]
    E -- "Success" --> F["_index.json (Byte Spans)"]
    E -- "Failure" --> G["Manual Correction Needed"]
    F --> H["novel_index.py verify"]
    H --> I["Immutable Slice Reference"]
```
**Sources:** [skills/short-drama-novel-analyze/scripts/novel_index.py:2-12, 46-49, 141-158](), [skills/short-drama-novel-analyze/SKILL.md:66-70]()

## 2. Story Development ($short-drama-develop)

The development stage takes the analysis candidates and establishes a **Story Engine**—a repeatable system of conflict, stakes, and payoffs [skills/short-drama-develop/SKILL.md:8-10]().

### 2.1 The Story Engine and Creative Brief
The Story Engine defines the "physics" of the series. It moves away from static descriptions toward dynamic pressure systems:
*   **Pressure Mechanisms**: How the antagonist counters the protagonist [skills/short-drama-develop/SKILL.md:70-78]().
*   **Premise Devices**: Specific "cheats" or rules (e.g., reincarnation, a specific system power) that must have defined costs and boundaries [skills/short-drama-develop/references/stage-contract.md:77]().
*   **Director Brief**: Projects the visual direction and production profile into the creator authority [skills/short-drama-develop/SKILL.md:104-106]().

### 2.2 Episode Design & Map
The `episode-map.jsonl` is the canonical plan for the series. Each episode is defined as a state transition [skills/short-drama-develop/references/episode-design.md:17-28]():

1.  **Incoming State**: Facts inherited from the previous episode (inventory, knowledge, injuries).
2.  **Pressure/Hook**: An immediate, unstable situation.
3.  **Directional Turn**: A concrete visible action (not just a functional change) that alters the protagonist's strategy.
4.  **Outgoing Pressure**: The specific danger or decision that hooks into the next episode.

**Natural Language to Code Entity Space: Development**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Concept1["Adaptation Strategy"]
        Concept2["Episode Beats"]
        Concept3["World Rules"]
    end

    subgraph "Code Entities (skills/short-drama-develop)"
        Entity1["adaptation-map.jsonl"]
        Entity2["episode-map.jsonl"]
        Entity3["story-engine.md"]
        Entity4["creative-brief.md"]
        Entity5["episode_intake.py"]
    end

    Concept1 -.-> Entity1
    Concept2 -.-> Entity2
    Concept3 -.-> Entity3
    Entity5 -- "Indexes Existing Scripts" --> Entity2
```
**Sources:** [skills/short-drama-develop/SKILL.md:117-131](), [skills/short-drama-develop/references/episode-design.md:41-53, 96-107](), [skills/short-drama-develop/references/stage-contract.md:77]()

## 3. Adaptation & Multi-Episode Intake

### 3.1 Adaptation Value and Merging
Adaptation involves "Information Visualization" (turning internal monologues into visible evidence) and "Function Merging" (combining characters or scenes while preserving their dramatic utility) [skills/short-drama-develop/references/adaptation-craft.md:83-87, 142-153](). 

### 3.2 Existing Script Intake (episode_intake.py)
When a project starts with existing scripts, `episode_intake.py` performs a mechanical intake. It creates a `episode-intake-index.json` using byte-exact spans to ensure that the Agent only reads one episode at a time, preventing context overflow and ensuring data integrity [skills/short-drama-develop/references/multi-episode-intake.md:3-6, 17-27]().

**Intake Verification Flow**
```mermaid
graph TD
    S["Raw Script (.txt)"] --> P["episode_intake.py index"]
    P --> IDX["episode-intake-index.json"]
    IDX --> V["episode_intake.py verify"]
    V -- "Check Byte Alignment" --> OK["Safe to Slice"]
    OK --> SL["episode_intake.py slice EPxxx"]
    SL --> MAP["episode-map.jsonl (Draft)"]
```
**Sources:** [skills/short-drama-develop/references/multi-episode-intake.md:17-27, 77-83, 89-92](), [skills/short-drama-develop/scripts/episode_intake.py:2-10]()

## 4. The Stage Contract (STY Rules)

The development phase is governed by the `STY` (Story) rule set, focusing on structural invariants and craft defaults:

| Rule ID | Class | Requirement |
| :--- | :--- | :--- |
| **STY-03** | `reviewed_invariant` | Escalation must change a story state, not just repeat pressure louder. |
| **STY-05** | `structural_invariant` | All incoming/outgoing references must resolve to known records. |
| **STY-18** | `structural_invariant` | Multi-episode sources must be read via exact-byte indexes; drift invalidates spans. |
| **STY-22** | `craft_default` | Use "Event Anchors" (Who + Where + Action) for retrieval, not concept terms. |
| **STY-24** | `reviewed_invariant` | Turns and payoffs must name a concrete visible action ("Who did what"). |

**Sources:** [skills/short-drama-develop/references/stage-contract.md:57-83](), [skills/short-drama-develop/references/episode-design.md:312-315]()

---

# Page: Scriptwriting

# Scriptwriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- evaluations/content-quality-rubric.md
- skills/short-drama-assets/SKILL.md
- skills/short-drama-image-prompts/SKILL.md
- skills/short-drama-image-prompts/assets/image-prompt-spec.jsonl.md
- skills/short-drama-review/references/rubric-story-script.md
- skills/short-drama-storyboard/SKILL.md
- skills/short-drama-storyboard/references/screenplay-to-keyframe-example.md
- skills/short-drama-video-prompts/SKILL.md
- skills/short-drama-write/SKILL.md
- skills/short-drama-write/assets/beats.jsonl
- skills/short-drama-write/assets/episode-card.json
- skills/short-drama-write/references/dialogue-craft.md
- skills/short-drama-write/references/production-format-dialect.md
- skills/short-drama-write/references/scene-handoff-capsule.md
- skills/short-drama-write/references/screenplay-format.md
- skills/short-drama-write/references/script-craft.md
- skills/short-drama-write/references/stage-contract.md
- skills/short-drama-write/references/substitutable-realization.md
- skills/short-drama-write/scripts/duration_estimate.py
- skills/short-drama-write/scripts/screenplay_index.py
- skills/short-drama-write/scripts/voice_sheet_check.py
- skills/short-drama/references/audience-reveal.md
- tests/test_screenplay_index.py

</details>



The scriptwriting stage, managed by the `$short-drama-write` skill, is the process of converting high-level story beats and episode plans into a performable, production-ready screenplay. This stage produces the `剧本.md` (Screenplay) file, which serves as the primary source of truth for all downstream visual and audio assets [skills/short-drama-write/SKILL.md:1-10]().

## System Overview and Data Flow

The scriptwriting process sits between story development (upstream) and visual asset extraction (downstream). It consumes the "Episode Card" or "Beats" and outputs a structured Markdown screenplay [skills/short-drama-write/SKILL.md:18-25]().

### Data Flow Diagram
This diagram illustrates how natural language story intentions are transformed into structured code entities and production-ready script blocks.

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        A["Episode Card / Beats"]
        B["Novel Adaptation Notes"]
    end

    subgraph "Code Entity Space ($short-drama-write)"
        C["screenplay_index.py"]
        D["duration_estimate.py"]
        E["voice_sheet_check.py"]
    end

    subgraph "Structured Output (剧本.md)"
        F["# EP... (Episode Heading)"]
        G["## EP-SC... (Scene Heading)"]
        H["Character: Dialogue"]
        I["[Production Tags]"]
    end

    A --> C
    B --> C
    C --> F
    C --> G
    C --> H
    C --> I
    F & G & H & I --> D
    H & I --> E
```
Sources: [skills/short-drama-write/SKILL.md:11-17](), [skills/short-drama-write/scripts/screenplay_index.py:2-7](), [skills/short-drama-write/scripts/duration_estimate.py:20-22]()

## Screenplay Format and Syntax

The system enforces a specific Markdown-based screenplay grammar to ensure deterministic parsing by downstream tools.

### 1. Structural Elements
*   **Episode Heading**: Uses a single `#` followed by the episode ID (e.g., `# EP001`) [skills/short-drama-write/SKILL.md:14]().
*   **Scene Heading**: Uses `##` followed by a structured ID, location type, location name, and time/weather (e.g., `## EP001-SC001 内 · 门厅 · 夜`) [skills/short-drama-write/SKILL.md:14]().
*   **Dialogue**: Formatted as `Speaker (Performance Cue): Line` [skills/short-drama-write/SKILL.md:15]().

### 2. Production Tags
Production tags are enclosed in square brackets and used to denote specific technical requirements [skills/short-drama-write/SKILL.md:15-16]():
*   `[VO]`: Voice-over (spoken off-camera).
*   `[OS]`: Off-screen (character is in the scene but not visible).
*   `[SFX]`: Sound effects.
*   `[画面文字]`: On-screen text (UI, letters, signs).
*   `[连续性]`: Continuity notes for state carry-over.
*   `[转场]`: Transitions (e.g., Fade to black).

Sources: [skills/short-drama-write/SKILL.md:11-17](), [skills/short-drama-write/scripts/screenplay_index.py:135-162]()

## Technical Tooling

### Screenplay Indexing (`screenplay_index.py`)
This tool generates a byte-accurate index (`.jsonl`) of the screenplay. It assigns a unique, durable `block_id` to every heading, action paragraph, and dialogue line [skills/short-drama-write/scripts/screenplay_index.py:2-7]().

*   **Block IDs**: Prefixed with `BLK-`, followed by the scope and a kind code (`H` for heading, `A` for action, `D` for dialogue, `P` for production tag) [skills/short-drama-write/scripts/screenplay_index.py:178]().
*   **Stability**: The indexer prevents ID re-use. If a block is modified, its ID is retired to prevent downstream references from pointing to incorrect content [tests/test_screenplay_index.py:37-48]().

### Duration Estimation (`duration_estimate.py`)
Calculates the estimated runtime based on project-specific pacing rates [skills/short-drama-write/scripts/duration_estimate.py:2-8]().
*   **Input**: Requires the screenplay and its corresponding index file [skills/short-drama-write/scripts/duration_estimate.py:73-77]().
*   **Logic**: Counts characters in dialogue and the number of action paragraphs. It ignores non-performable content like comments [skills/short-drama-write/scripts/duration_estimate.py:104-115]().

### Voice Record Sheets (`voice_sheet_check.py`)
Validates that the lines in a recording sheet match the current version of the screenplay [skills/short-drama-write/scripts/voice_sheet_check.py:2-9]().
*   **Verification**: It slices exact bytes from the screenplay using offsets provided in the index and compares them against the voice sheet entries [skills/short-drama-write/scripts/voice_sheet_check.py:7-9]().

Sources: [skills/short-drama-write/scripts/screenplay_index.py:1-180](), [skills/short-drama-write/scripts/duration_estimate.py:1-140](), [skills/short-drama-write/scripts/voice_sheet_check.py:1-160]()

## The Stage Contract for Writing

The `SCR` (Script) rules define the quality and structural requirements for the screenplay stage.

| Rule ID | Class | Requirement |
| :--- | :--- | :--- |
| **SCR-01** | `reviewed_invariant` | Conflict scenes must have a clear agenda, opposition, and a directional turn based on facts/choices [skills/short-drama-write/references/stage-contract.md:15](). |
| **SCR-03** | `reviewed_invariant` | Private thoughts must be expressed via behavior, evidence, or VO/OS, not just abstract prose [skills/short-drama-write/references/stage-contract.md:17](). |
| **SCR-05** | `structural_invariant` | Production tags must use supported syntax and resolvable IDs [skills/short-drama-write/references/stage-contract.md:19](). |
| **SCR-13** | `reviewed_invariant` | Consequential choices must present at least two executable values with perceptible stakes [skills/short-drama-write/references/stage-contract.md:27](). |
| **SCR-17** | `reviewed_invariant` | Limited attempts (e.g., "three breaths") must be auditable by visible end-states [skills/short-drama-write/references/stage-contract.md:31](). |

Sources: [skills/short-drama-write/references/stage-contract.md:1-35](), [skills/short-drama-write/references/script-craft.md:18-30]()

## Scriptwriting Logic Diagram

This diagram maps the internal logic of the `$short-drama-write` skill, showing how it evaluates story engine inputs to produce script components.

```mermaid
flowchart TD
    subgraph "Logic Engine ($short-drama-write)"
        Input["Story Engine / Episode Card"] --> Engine{Identify Engine}
        Engine -- "Conflict" --> Agenda["Define Agenda & Opposition (SCR-01)"]
        Engine -- "Choice" --> Stakes["Define Executable Values (SCR-13)"]
        Engine -- "Deadline" --> Timing["Fit Action to Time (SCR-16)"]
        
        Agenda --> Action["Write Action Paragraphs"]
        Stakes --> Dialogue["Write Performable Dialogue"]
        Timing --> Tags["Insert Production Tags ([VO], [SFX])"]
    end

    subgraph "Artifact (剧本.md)"
        Action --> BLK_A["BLK-...-A (Action Block)"]
        Dialogue --> BLK_D["BLK-...-D (Dialogue Block)"]
        Tags --> BLK_P["BLK-...-P (Tag Block)"]
    end
```
Sources: [skills/short-drama-write/references/script-craft.md:89-114](), [skills/short-drama-write/references/stage-contract.md:11-32](), [skills/short-drama-write/scripts/screenplay_index.py:135-143]()

---

# Page: Visual Assets & Continuity

# Visual Assets & Continuity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/short-drama-assets/SKILL.md
- skills/short-drama-assets/assets/character-look.example.jsonl
- skills/short-drama-assets/assets/continuity.example.jsonl
- skills/short-drama-assets/assets/decisions.example.jsonl
- skills/short-drama-assets/assets/location-view.example.jsonl
- skills/short-drama-assets/assets/occurrences.example.jsonl
- skills/short-drama-assets/assets/prop-state.example.jsonl
- skills/short-drama-assets/examples/minimal/characters.jsonl
- skills/short-drama-assets/examples/minimal/looks.jsonl
- skills/short-drama-assets/references/character-and-look.md
- skills/short-drama-assets/references/continuity-delta.md
- skills/short-drama-assets/references/continuity-lock.md
- skills/short-drama-assets/references/identity-vs-variant.md
- skills/short-drama-assets/references/prop-and-state.md
- skills/short-drama-assets/scripts/asset_check.py
- skills/short-drama-image-prompts/SKILL.md
- skills/short-drama-image-prompts/examples/minimal-image-prompt-specs.jsonl
- skills/short-drama-image-prompts/scripts/image_prompt_check.py
- skills/short-drama-review/assets/finding-template.jsonl
- skills/short-drama-review/examples/minimal-findings.jsonl
- skills/short-drama-review/scripts/review_check.py
- skills/short-drama-storyboard/SKILL.md
- skills/short-drama-storyboard/references/keyframe-craft.md
- skills/short-drama-video-prompts/SKILL.md
- skills/short-drama-video-prompts/references/motion-recipe.md
- skills/short-drama-write/SKILL.md

</details>



The `$short-drama-assets` skill serves as the bridge between narrative text and visual execution. It extracts characters, locations, and props from the script into a structured "Source of Truth" for visual facts: `视觉设定.md`. This stage ensures that identity is maintained across scenes, managing how identities evolve through variants and how specific visual details are "locked" to prevent AI generation drift.

Sources: [skills/short-drama-assets/SKILL.md:1-10](), [skills/short-drama-assets/references/identity-vs-variant.md:1-5]()

## Asset Extraction & Identity Logic

The primary responsibility of the asset skill is to distinguish between a permanent **Identity** (who/what it is) and a transient **Variant** or **State** (how it looks now).

### The Identity Hierarchy
The system uses a strict classification to prevent "asset bloat" where every new costume or camera angle creates a duplicate entity.

| Category | Identity (Stable) | Variant / State (Variable) | Transient (Not Assets) |
| :--- | :--- | :--- | :--- |
| **Characters** | Stable face, body type, narrative role. | Costume, injuries, age, disguise, wetness. | Facial expressions, gaze, pose. |
| **Locations** | Geography, entry points, fixed architectural anchors. | Lighting (day/night), weather, set dressing stages. | Camera angle, focal length, actor blocking. |
| **Props** | Scale, material, permanent markings (e.g., serial numbers). | Holder, open/closed, damage, content, text version. | Being lifted, screen position. |

Sources: [skills/short-drama-assets/SKILL.md:19-26](), [skills/short-drama-assets/references/identity-vs-variant.md:28-33](), [skills/short-drama-assets/references/prop-and-state.md:18-40]()

### ID System & Reference Mapping
Assets are tracked using stable prefixes. While `视觉设定.md` uses human-readable headers for creator convenience, the underlying data layer maps these to structured IDs:
*   **CHAR-**: Character identities.
*   **LOOK-**: Visual variants (costumes, states).
*   **LOC- / VIEW-**: Locations and specific viewing angles.
*   **PROP- / PSTATE-**: Physical objects and their current states.
*   **CD-**: Creator Decisions (used for acceptance workflow).

Sources: [skills/short-drama-assets/scripts/asset_check.py:189-192](), [skills/short-drama-assets/references/identity-vs-variant.md:59-62]()

## Data Flow: Script to Asset

The following diagram illustrates how the `short-drama-assets` skill processes natural language script inputs into structured visual entities.

**Diagram: Script-to-Asset Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space (剧本.md)"
        A["Script Scene Text"] --> B["Entity Mentions (e.g., 'Gu He in a red coat')"]
    end

    subgraph "Skill Processing ($short-drama-assets)"
        B --> C{"Identity vs. Variant?"}
        C -- "Same Person" --> D["Reuse CHAR-ID"]
        C -- "New Look" --> E["Create LOOK-ID Variant"]
        C -- "New Entity" --> F["Create New ID"]
    end

    subgraph "Code Entity Space (Record Files)"
        D --> G["characters.jsonl"]
        E --> H["looks.jsonl"]
        F --> I["props.jsonl / locations.jsonl"]
        G & H & I --> J["asset_check.py Validator"]
    end

    J --> K["视觉设定.md (Markdown)"]
```
Sources: [skills/short-drama-assets/SKILL.md:27-36](), [skills/short-drama-assets/references/identity-vs-variant.md:37-62](), [skills/short-drama-assets/scripts/asset_check.py:195-200]()

## Continuity Management

Continuity is handled through two mechanisms: **States** and **Locks**.

### Continuity Locks
A "Continuity Lock" (连续性锁) is a specific instruction to keep a visual detail identical across shots, even if the AI model might naturally drift.
*   **Lock Surface**: The specific visual fact (e.g., "Silver hexagonal buttons").
*   **Scope**: The range of shots or scenes where this lock is active.
*   **Implementation**: The lock text is explicitly injected into downstream `IMG-...` (Image Prompts) and `MOTION-...` (Video Prompts) to ensure the model enforces the detail.

Sources: [skills/short-drama-assets/SKILL.md:45-46](), [skills/short-drama-image-prompts/SKILL.md:42-43](), [skills/short-drama-video-prompts/SKILL.md:50-51]()

### Property Text Policy
For props containing text (e.g., a letter or a screen), the system defines four specific policies to handle "AI hallucination" risks:
1.  `exact_readable`: Character-perfect rendering required.
2.  `graphic_only`: Shapes/layout required, but text can be gibberish.
3.  `no_readable_text`: Specifically forbidden from showing text.
4.  `pending_creator_text`: Blocked until the creator provides the content.

Sources: [skills/short-drama-assets/references/prop-and-state.md:57-63](), [skills/short-drama-image-prompts/scripts/image_prompt_check.py:153-158]()

## Creator Acceptance Workflow

The system does not automatically finalize asset decisions. Every extraction results in a `creator_acceptance` status that must be audited.

**Diagram: Asset Acceptance State Machine**
```mermaid
stateDiagram-v2
    [*] --> proposed: Skill extracts from script
    proposed --> pending_choice: Ambiguous (Multiple Candidates)
    pending_choice --> accepted: Creator selects via CD-ID
    proposed --> accepted: Creator approves single proposal
    accepted --> [*]: Validated by asset_check.py
    
    note right of accepted
        Must bind to a valid
        decision_ref (CD-ID)
    end
```
Sources: [skills/short-drama-assets/scripts/asset_check.py:19-20, 179-192](), [skills/short-drama-assets/references/identity-vs-variant.md:110-120]()

## Validation with `asset_check.py`

The `asset_check.py` script ensures structural integrity before assets are used by downstream skills like `$short-drama-storyboard`.

Key validation logic includes:
*   **Identity Resolution**: Ensuring `decision_ref` fields point to valid `CD-` (Creator Decision) records, not raw assets [skills/short-drama-assets/scripts/asset_check.py:184-192]().
*   **Reference Integrity**: Verifying that every `LOOK-` variant correctly points to a parent `CHAR-` identity [skills/short-drama-assets/scripts/asset_check.py:195-200]().
*   **Python Requirements**: Enforcing a minimum of Python 3.9 for all validation logic [skills/short-drama-assets/scripts/asset_check.py:13-15]().

Sources: [skills/short-drama-assets/scripts/asset_check.py:1-200]()

---

# Page: Storyboarding & Shot Composition

# Storyboarding & Shot Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- examples/README.md
- skills/short-drama-assets/SKILL.md
- skills/short-drama-assets/references/occurrence-extraction.md
- skills/short-drama-image-prompts/SKILL.md
- skills/short-drama-image-prompts/references/common-recipe.md
- skills/short-drama-image-prompts/references/lookdev-frame.md
- skills/short-drama-image-prompts/references/review-and-fixtures.md
- skills/short-drama-image-prompts/references/stage-contract.md
- skills/short-drama-storyboard/SKILL.md
- skills/short-drama-storyboard/assets/keyframe-template.jsonl
- skills/short-drama-storyboard/assets/shot-template.jsonl
- skills/short-drama-storyboard/references/blocking-playbooks.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama-storyboard/references/coverage-audition.md
- skills/short-drama-storyboard/references/production-shot-grammar.md
- skills/short-drama-storyboard/references/review-and-fixtures.md
- skills/short-drama-storyboard/references/shot-craft.md
- skills/short-drama-storyboard/references/shot-revision-identity.md
- skills/short-drama-storyboard/references/stage-contract.md
- skills/short-drama-storyboard/scripts/selftest.py
- skills/short-drama-storyboard/scripts/storyboard_check.py
- skills/short-drama-video-prompts/SKILL.md
- skills/short-drama-video-prompts/assets/delivery-container.jsonl.md
- skills/short-drama-video-prompts/assets/motion-spec.jsonl.md
- skills/short-drama-video-prompts/references/delivery-profile.md
- skills/short-drama-video-prompts/references/production-prompt-grammar.md
- skills/short-drama-video-prompts/references/stage-contract.md
- skills/short-drama-video-prompts/scripts/container_check.py
- skills/short-drama-video-prompts/scripts/music_spec_check.py
- skills/short-drama-write/SKILL.md
- skills/short-drama-write/scripts/selftest.py
- skills/short-drama/references/knowhow-index.md
- skills/short-drama/references/reference-roles.md
- tests/test_shipping_boundaries.py

</details>



The `$short-drama-storyboard` skill is responsible for transforming the screenplay and visual assets into a structured, production-ready `分镜.md` (Storyboard). This process maps script scenes to unique `SHOT-ID` blocks, defines spatial continuity (axis, eye-line, and positioning), and establishes "Frozen Keyframes"—static visual prompts that anchor the start of each shot.

### Purpose and Scope
*   **Mapping**: Converting `剧本.md` actions and dialogue into discrete shots [skills/short-drama-storyboard/SKILL.md:9-10]().
*   **Continuity**: Locking character orientation, screen direction, and prop states across cuts [skills/short-drama-storyboard/SKILL.md:31-32]().
*   **Keyframes**: Generating `### 冻结关键帧提示词` (Frozen Keyframe Prompts) which serve as the static visual starting point for downstream video generation [skills/short-drama-storyboard/SKILL.md:10-11]().
*   **Validation**: Ensuring structural integrity through `storyboard_check.py` [skills/short-drama-storyboard/scripts/storyboard_check.py:2-11]().

Sources: [skills/short-drama-storyboard/SKILL.md:1-11](), [skills/short-drama-storyboard/scripts/storyboard_check.py:1-11]()

---

## Workflow and Shot Grammar

The storyboarding workflow ensures that every production-relevant action in the script is accounted for by at least one shot.

### The Mapping Process
1.  **Scene-to-Shot Assignment**: Identify which shots carry specific actions, dialogue, or transitions [skills/short-drama-storyboard/SKILL.md:28-29]().
2.  **Dramatic Duty**: Assign a unique duty to each shot (e.g., reveal, reaction, information delivery) [skills/short-drama-storyboard/SKILL.md:30-31]().
3.  **Spatial Anchoring**: Define the physical relationship between characters, including eye-lines and exit/entry points [skills/short-drama-storyboard/SKILL.md:31-32]().
4.  **Duration Arithmetic**: Assign a duration in seconds to each shot; the total episode duration is the sum of these values [skills/short-drama-storyboard/references/stage-contract.md:30-31]().

### Shot Composition Diagram: Script to Storyboard
This diagram illustrates how natural language script elements are transformed into structured `SHOT` entities.

**Shot Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language (剧本.md)"
        SC["## SC001 Scene Title"]
        ACT["Action: Character A looks at B"]
        DIA["Dialogue: 'Hello'"]
    end

    subgraph "Code Entity Space ($short-drama-storyboard)"
        SHT_ID["SHOT-ID (Unique)"]
        DUTY["Dramatic Duty (SHT-02)"]
        DUR["duration_seconds (SHT-16)"]
        SRC["Source Scene ID (SHT-01)"]
    end

    SC --> SRC
    ACT --> SHT_ID
    DIA --> SHT_ID
    SHT_ID --> DUTY
    SHT_ID --> DUR
```
Sources: [skills/short-drama-storyboard/SKILL.md:28-35](), [skills/short-drama-storyboard/references/stage-contract.md:15-31]()

---

## Frozen Keyframes & Visual Basis

A "Frozen Keyframe" is a projection of a shot's starting boundary. It must only contain facts visible at the exact moment the shot begins [skills/short-drama-storyboard/references/stage-contract.md:24-25]().

### Visual References
The storyboard uses two distinct axes for visual guidance:
1.  **`IMG-...` (Prompt Entries)**: References to titles in `图片提示词.md`. These are plans for generation, not proofs of existing media [skills/short-drama-storyboard/SKILL.md:48-50]().
2.  **`REF-...` (Input Reference Images)**: References to actual, readable image files provided by the creator or already generated [skills/short-drama-storyboard/SKILL.md:51-53]().

### Keyframe Composition Logic
*   **Static Anchors**: Keyframes inherit "Continuity Locks" (`CON-07`) from `视觉设定.md` to ensure clothing and prop consistency [skills/short-drama-storyboard/references/stage-contract.md:47-48]().
*   **Boundary Enforcement**: A start keyframe must not include actions or states that only occur at the end of the shot [skills/short-drama-storyboard/references/stage-contract.md:31-32]().

**Keyframe Generation Data Flow**
```mermaid
graph LR
    subgraph "Inputs"
        ASSETS["视觉设定.md (CHAR-ID/LOC-ID)"]
        PROMPTS["图片提示词.md (IMG-ID)"]
        SCRIPT["剧本.md (Scene Context)"]
    end

    subgraph "Logic ($short-drama-storyboard)"
        LOCKS["Apply Continuity Locks (CON-07)"]
        BOUNDARY["Project Start Boundary (SHT-17)"]
        CLEAN["Strip Workflow Notes (SHT-21)"]
    end

    subgraph "Output (分镜.md)"
        KF["### 冻结关键帧提示词"]
    end

    ASSETS --> LOCKS
    PROMPTS --> LOCKS
    SCRIPT --> BOUNDARY
    LOCKS --> KF
    BOUNDARY --> KF
    CLEAN --> KF
```
Sources: [skills/short-drama-storyboard/SKILL.md:48-53](), [skills/short-drama-storyboard/references/stage-contract.md:24-36](), [skills/short-drama-storyboard/references/stage-contract.md:47-48]()

---

## Continuity & Blocking

The system enforces strict continuity rules to prevent "teleporting" or regression of states [skills/short-drama-storyboard/references/stage-contract.md:42-43]().

### Key Rules
*   **SHT-13 (Blocking)**: Multi-character positioning must project sourced relationships into compatible action lines [skills/short-drama-storyboard/references/stage-contract.md:27-28]().
*   **SHT-14 (Object Trajectory)**: Moving objects must preserve ownership and trajectory across cuts [skills/short-drama-storyboard/references/stage-contract.md:28-29]().
*   **CON-01 (State Matching)**: The end state of `SHOT-N` must match the start state of `SHOT-N+1` [skills/short-drama-storyboard/references/stage-contract.md:41-42]().

Sources: [skills/short-drama-storyboard/references/stage-contract.md:27-43]()

---

## Validation: storyboard_check.py

The `storyboard_check.py` script validates structural invariants that do not require dramatic judgment.

### Core Validations
*   **SHT-16 (Duration Sum)**: Calculates if the sum of individual shot durations matches the intended episode length [skills/short-drama-storyboard/scripts/storyboard_check.py:4-5]().
*   **SHT-17 (Boundary Mapping)**: Ensures a keyframe correctly binds to its declared shot boundary (`start` or `end`) [skills/short-drama-storyboard/scripts/storyboard_check.py:30-32]().
*   **Reference Resolution**: Uses a standard `resolve_ref` block to verify that all `IMG-` or `REF-` IDs point to valid upstream artifacts [skills/short-drama-storyboard/scripts/storyboard_check.py:80-116]().
*   **Back-Reference Detection**: Identifies and flags invalid "same as above" (同上) placeholders in boundary descriptions, as each shot must be self-contained for downstream workers [skills/short-drama-storyboard/scripts/storyboard_check.py:129-138]().

### Technical Implementation
The validator operates on the "Accepted" state of the `分镜.md` file. It treats placeholders (e.g., `<...>` strings) as defects [skills/short-drama-storyboard/scripts/storyboard_check.py:180-183]().

Sources: [skills/short-drama-storyboard/scripts/storyboard_check.py:1-183](), [skills/short-drama-storyboard/references/stage-contract.md:30-32]()

---

## Technical References

| Reference Document | Purpose |
| :--- | :--- |
| `shot-craft.md` | Guidance on shot selection and cutting logic [skills/short-drama-storyboard/SKILL.md:59](). |
| `blocking-playbooks.md` | Strategies for complex multi-character movement [skills/short-drama-storyboard/SKILL.md:63](). |
| `keyframe-craft.md` | Technical requirements for the "frozen instant" [skills/short-drama-storyboard/SKILL.md:64](). |
| `comic-keyframe-lexicon.md` | Shared visual vocabulary for 2D/Comic-style projects [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:1-2](). |

Sources: [skills/short-drama-storyboard/SKILL.md:56-69](), [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:1-2]()

---

# Page: Image & Video Prompt Generation

# Image & Video Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/short-drama-assets/SKILL.md
- skills/short-drama-assets/references/identity-vs-variant.md
- skills/short-drama-assets/scripts/asset_check.py
- skills/short-drama-image-prompts/SKILL.md
- skills/short-drama-image-prompts/assets/image-prompts.md
- skills/short-drama-image-prompts/assets/lookdev-frame-spec.jsonl.md
- skills/short-drama-image-prompts/references/character-and-look.md
- skills/short-drama-image-prompts/references/edit-and-revision.md
- skills/short-drama-image-prompts/references/location-plate.md
- skills/short-drama-image-prompts/references/production-sheet-recipes.md
- skills/short-drama-image-prompts/references/prop-plate.md
- skills/short-drama-image-prompts/references/stage-contract.md
- skills/short-drama-image-prompts/scripts/image_prompt_check.py
- skills/short-drama-review/scripts/review_check.py
- skills/short-drama-storyboard/SKILL.md
- skills/short-drama-storyboard/assets/keyframe-template.jsonl
- skills/short-drama-storyboard/assets/shot-template.jsonl
- skills/short-drama-storyboard/references/blocking-playbooks.md
- skills/short-drama-storyboard/references/keyframe-craft.md
- skills/short-drama-storyboard/references/stage-contract.md
- skills/short-drama-video-prompts/SKILL.md
- skills/short-drama-video-prompts/assets/delivery-container.jsonl.md
- skills/short-drama-video-prompts/assets/motion-spec.jsonl.md
- skills/short-drama-video-prompts/assets/music-spec.jsonl.md
- skills/short-drama-video-prompts/references/generability.md
- skills/short-drama-video-prompts/references/motion-recipe.md
- skills/short-drama-video-prompts/references/performance-action-timing.md
- skills/short-drama-video-prompts/references/stage-contract.md
- skills/short-drama-video-prompts/references/target-model-profile.md
- skills/short-drama-write/SKILL.md

</details>



This section covers the technical implementation and creative workflows for the two terminal generation skills: `$short-drama-image-prompts` and `$short-drama-video-prompts`. These skills transform upstream visual facts (from `视觉设定.md`) and temporal plans (from `分镜.md`) into executable, copyable natural language prompts for AI media generators.

## 1. Skill Roles and Data Flow

The prompt generation layer is bifurcated into static asset definitions and temporal motion descriptions. Neither skill calls external APIs directly; they produce Markdown documents that serve as the contract for the downstream production tool.

| Skill | Primary Output | Source of Truth | Key Responsibility |
| :--- | :--- | :--- | :--- |
| `$short-drama-image-prompts` | `图片提示词.md` | `视觉设定.md` | Generating stable identity anchors for characters, locations, and props. |
| `$short-drama-video-prompts` | `视频提示词.md` | `分镜.md` | Describing the "Start → Change → End" arc of a shot. |

### Prompt Generation Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        Script["剧本.md"]
        VisualSettings["视觉设定.md"]
        Storyboard["分镜.md"]
    end

    subgraph "Code Entity Space"
        ImageSkill["$short-drama-image-prompts"]
        VideoSkill["$short-drama-video-prompts"]
        Validator["image_prompt_check.py"]
        TimingValidator["motion_timing_check.py"]
    end

    VisualSettings --> ImageSkill
    ImageSkill --> IMG_MD["图片提示词.md"]
    
    Storyboard --> VideoSkill
    IMG_MD -.->|"Optional ID Ref"| VideoSkill
    VideoSkill --> MOTION_MD["视频提示词.md"]
    
    IMG_MD --> Validator
    MOTION_MD --> TimingValidator
```
**Sources:** [skills/short-drama-image-prompts/SKILL.md:7-11](), [skills/short-drama-video-prompts/SKILL.md:7-10](), [skills/short-drama-storyboard/SKILL.md:48-52]()

---

## 2. Image Prompt Generation (`$short-drama-image-prompts`)

This skill generates `IMG-...` entries. Each entry is a stable ID referencing a specific asset or look development frame.

### 2.1 Implementation Details
- **Entry Structure**: Each entry uses a level 2 heading `## IMG-...` and contains a `### 可复制提示词` (Copyable Prompt) block [skills/short-drama-image-prompts/SKILL.md:9-11]().
- **Prompt Composition**: Follows a strict hierarchy: **Subject/Identity Anchor → Current Variant → Composition → Lighting/Material → Background → Negative Constraints** [skills/short-drama-image-prompts/SKILL.md:32]().
- **Continuity Locks**: If a `Continuity Lock` is defined in `视觉设定.md`, the verbatim surface text must be included in the image prompt to ensure cross-shot consistency [skills/short-drama-image-prompts/references/stage-contract.md:27]().

### 2.2 Structural Validation
The `image_prompt_check.py` script ensures that prompts do not contain provider-specific syntax (like Midjourney `--ar` or weight syntax `::`) to maintain portability [skills/short-drama-image-prompts/scripts/image_prompt_check.py:109-121](). It also enforces text policies (e.g., ensuring a "no text" constraint isn't violated by a prompt asking for a "logo") [skills/short-drama-image-prompts/scripts/image_prompt_check.py:153-169]().

**Sources:** [skills/short-drama-image-prompts/SKILL.md:28-36](), [skills/short-drama-image-prompts/scripts/image_prompt_check.py:1-172](), [skills/short-drama-image-prompts/references/stage-contract.md:12-27]()

---

## 3. Video Prompt Generation (`$short-drama-video-prompts`)

This skill generates `MOTION-...` entries, which map to `SHOT-...` IDs from the storyboard.

### 3.1 T2V vs. I2V Workflows
The workflow is determined by the presence of a `REF-...` (Reference Image) slot in the storyboard:
- **Image-to-Video (I2V)**: Used when a `REF-...` exists. The prompt focuses on motion and omits static details already present in the image [skills/short-drama-video-prompts/SKILL.md:22-24]().
- **Text-to-Video (T2V)**: Used when `REF-` is "无" (None). The prompt must include a "Static Visual Anchor" to define identity and composition from scratch [skills/short-drama-video-prompts/SKILL.md:25-27]().

### 3.2 The Motion Recipe
A valid motion prompt follows the **Start → Change → End** arc [skills/short-drama-video-prompts/references/motion-recipe.md:1-2]().

| Component | Description | Rule |
| :--- | :--- | :--- |
| `start_anchor` | The static state at the beginning of the shot. | [VID-02]() |
| `ordered_subject_motion` | Sequential actions linked by causality (e.g., "After hearing X, moves Y"). | [VID-08]() |
| `performance_arcs` | The emotional/reaction shift (Trigger → Receive → Process → Decision → Result). | [VID-16]() |
| `camera` | Specific camera movement or locking instructions. | [VID-06]() |
| `timing_plan` | Explicit or relative timing for segments. | [VID-04]() |

### 3.3 Timing Validation
The `motion_timing_check.py` script enforces that the sum of explicit timing segments equals the total shot duration defined in the storyboard.
- **Overflow**: Actions beyond the duration are truncated.
- **Underflow**: Gaps are treated as defects because the AI might fill them with unapproved "hallucinated" motions [skills/short-drama-video-prompts/references/motion-recipe.md:182-187]().

**Sources:** [skills/short-drama-video-prompts/SKILL.md:18-32](), [skills/short-drama-video-prompts/references/motion-recipe.md:106-202](), [skills/short-drama-video-prompts/references/stage-contract.md:13-38]()

---

## 4. Delivery Containers & Music Specs

Beyond single shots, the video skill handles complex delivery structures:

- **Multi-Shot Containers**: Used for packaging contiguous shots from the same scene into a single generation job [skills/short-drama-video-prompts/references/stage-contract.md:27]().
- **Music Specs**: Independent sections in `视频提示词.md` that define entry/exit points, dramatic functions, and dynamic curves for the soundtrack [skills/short-drama-video-prompts/SKILL.md:67-69]().
- **Selective Transforms**: Instructions for specific visual changes (e.g., an object breaking) while maintaining a `preserve_set` of unchanged elements [skills/short-drama-video-prompts/references/motion-recipe.md:37-48]().

### Entity Mapping: Prompts to Code

```mermaid
classDiagram
    class ImagePromptMD {
        +String IMG_ID
        +String CopyablePrompt
        +validate(image_prompt_check)
    }
    class VideoPromptMD {
        +String MOTION_ID
        +String SHOT_Ref
        +List ordered_subject_motion
        +TimingPlan timing
        +validate(motion_timing_check)
    }
    class TimingPlan {
        +Enum mode
        +Boolean declares_overlap
        +Float total_seconds
    }
    
    ImagePromptMD ..> "image_prompt_check.py" : validated by
    VideoPromptMD ..> "motion_timing_check.py" : validated by
    VideoPromptMD *-- TimingPlan
```

**Sources:** [skills/short-drama-video-prompts/references/stage-contract.md:27-35](), [skills/short-drama-video-prompts/references/motion-recipe.md:191-202](), [skills/short-drama-image-prompts/scripts/image_prompt_check.py:122-148]()

---

# Page: Media Production & Delivery

# Media Production & Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/short-drama-produce/SKILL.md
- skills/short-drama-produce/references/adapter-contract.md
- skills/short-drama-produce/references/providers/seedance.md
- skills/short-drama-produce/scripts/fixture_adapter.py
- skills/short-drama-produce/scripts/production_tool.py
- skills/short-drama-produce/scripts/selftest.py
- skills/short-drama/scripts/creator_markdown_check.py
- tests/test_confirmed_production.py
- tests/test_creator_first_golden.py

</details>



This section provides an overview of the production execution layer. It details how the system transitions from confirmed creator documents to physical media assets (images, videos, audio) using external AI providers. The architecture emphasizes a "fail-closed" safety model where every paid generation must pass through explicit creator confirmation gates and isolated adapter boundaries.

### Production Workflow & Safety Gates

The production layer is governed by a strict four-step state machine to prevent unintended costs or generation errors [skills/short-drama-produce/SKILL.md:30-40](). This process ensures that what the creator sees in the Markdown documents is exactly what is sent to the AI providers.

1.  **Prepare**: The system extracts prompts and reference bindings from the canonical Markdown files and generates a job preview [skills/short-drama-produce/SKILL.md:32-35]().
2.  **Confirm**: The creator must provide a specific confirmation token derived from the job's unique fingerprint [skills/short-drama-produce/scripts/production_tool.py:68-69]().
3.  **Run**: The execution consumes the confirmation and invokes the external adapter [skills/short-drama-produce/SKILL.md:38-39]().
4.  **Audit**: The system verifies the output files against the requested targets and updates the project's internal ledger [skills/short-drama-produce/SKILL.md:70-72]().

#### Natural Language to Job Entity Mapping
The following diagram illustrates how natural language declarations in Creator Documents are transformed into structured code entities for the production engine.

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["## MOTION-EP001-001"] -- "Section ID" --> B["视频提示词.md"]
        C["- 输入参考图: REF-HERO"] -- "Reference Syntax" --> B
        D["> The woman turns..."] -- "Blockquote Prompt" --> B
    end

    subgraph "Code Entity Space (production_tool.py)"
        E["Job Object"]
        E --> F["job_id: 'EP001-MOTION001'"]
        E --> G["source_entry: 'MOTION-EP001-001'"]
        E --> H["reference_bindings: [Slot, Order, Path]"]
        E --> I["prompt: 'The woman turns...'"]
    end

    B -- "prepare_job()" --> E
    H -- "Validation" --> C
    I -- "Equality Check" --> D
```
**Sources:** [skills/short-drama-produce/scripts/production_tool.py:120-128](), [skills/short-drama/scripts/creator_markdown_check.py:30-37](), [skills/short-drama-produce/references/adapter-contract.md:3-30]()

### The Production Tool & Job Lifecycle
The `production_tool.py` script serves as the central orchestrator. It manages job fingerprinting, ensuring that if a prompt or reference image changes, the previous confirmation is immediately invalidated [skills/short-drama-produce/SKILL.md:41-42](). It handles atomic output ingestion, moving generated files from temporary staging areas into the project's `制作成果/` (production) directory [skills/short-drama-produce/scripts/production_tool.py:94-96]().

For details, see [Production Tool & Job Lifecycle](#3.1).

### Provider Adapters
The system communicates with external AI services (like Seedance, MiniMax, or GPT) through an adapter layer. These adapters are the **exclusive** outbound network gateway for the repository [skills/short-drama-produce/SKILL.md:89-93](). To maintain security, credentials never enter the project files; they are managed via environment variables or external configuration files [skills/short-drama-produce/references/adapter-contract.md:83-85]().

#### Adapter Execution Flow
This diagram shows how `production_tool.py` interacts with the adapter scripts to bridge the local project environment with external AI services.

```mermaid
sequenceDiagram
    participant P as production_tool.py
    participant A as provider_adapters.py
    participant S as External API (e.g., Seedance)

    P->>A: JSON Job via stdin (run_id, project_root, output_root)
    Note over A: compile_payload()
    A->>S: HTTPS Request (Prompt + References)
    S-->>A: Task ID / Async Response
    loop Polling
        A->>S: GET Task Status
    end
    S-->>A: Media URL / Binary
    A->>A: Save to output_root
    A->>P: JSON Response via stdout (targets, sources)
    P->>P: Atomic Copy to Project
```
**Sources:** [skills/short-drama-produce/references/adapter-contract.md:86-112](), [skills/short-drama-produce/references/providers/seedance.md:37-38](), [skills/short-drama-produce/scripts/production_tool.py:94-96]()

For details, see [Provider Adapters](#3.2).

### Project Lifecycle Management
Production is one phase of the broader project lifecycle managed by `project_tool.py`. This includes initializing the project structure, managing artifact states (e.g., `draft` vs `accepted`), and packaging the final drama for export [tests/test_confirmed_production.py:38-46](). The production outputs are eventually linked back to the `short-drama.json` manifest which tracks the authority and versioning of every asset.

For details, see [Project Lifecycle Management](#3.3).

### Summary of Modalities
The production system supports four primary media types, each with specific validation rules:

| Modality | Source Document | Validation Target | Output Extension |
| :--- | :--- | :--- | :--- |
| **Image** | `图片提示词.md` | `IMG-*` entries | `.png`, `.jpg`, `.webp` |
| **Video** | `视频提示词.md` | `MOTION-*` + `分镜.md` | `.mp4`, `.mov` |
| **TTS** | `剧本.md` | Dialogue lines | `.wav`, `.mp3` |
| **Music** | `视频提示词.md` | Timeline music sections | `.wav`, `.flac` |

**Sources:** [skills/short-drama-produce/SKILL.md:74-85](), [skills/short-drama-produce/scripts/production_tool.py:94-99]()

---

# Page: Production Tool & Job Lifecycle

# Production Tool & Job Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/short-drama-produce/SKILL.md
- skills/short-drama-produce/references/adapter-contract.md
- skills/short-drama-produce/references/providers/minimax-h3-video.md
- skills/short-drama-produce/references/providers/seedance.md
- skills/short-drama-produce/scripts/fixture_adapter.py
- skills/short-drama-produce/scripts/production_tool.py
- skills/short-drama-produce/scripts/selftest.py
- skills/short-drama/scripts/creator_markdown_check.py
- tests/test_confirmed_production.py
- tests/test_creator_first_golden.py

</details>



The production layer in `drama-skills` is governed by a strict, multi-stage state machine designed to prevent accidental generation costs and ensure that media outputs exactly match the creator's intent. The primary orchestrator for this process is `production_tool.py`.

## Overview and Scope

The production system does not author content; it acts as a secure gateway between the structured creator documents and external AI providers. It handles the transition from a "specification" (a prompt in a Markdown file) to a "job" (a JSON execution unit) and finally to a "production artifact" (a media file).

Key characteristics include:
- **Modality Isolation**: A single job handles only one modality (`image`, `video`, `tts`, or `music`) [skills/short-drama-produce/scripts/production_tool.py:94-99]().
- **Fail-Closed Security**: Any drift in input files or fingerprints invalidates a job [skills/short-drama-produce/SKILL.md:32-35]().
- **Atomic Ingestion**: Results are staged in temporary directories and only moved into the project upon full validation [skills/short-drama-produce/references/adapter-contract.md:130-134]().

---

## The Production State Machine

Every production task must progress through four immutable states. The `production_tool.py` script provides specific commands for each transition.

### 1. Prepare (`prepare`)
The tool reads the project and a `job.json` template. For "Creator-First" jobs, it performs a mechanical check: it locates the `source_entry` (e.g., `IMG-001`) in the specified `source` file and verifies that the `prompt` and `reference_bindings` in the JSON exactly match the Markdown text [skills/short-drama-produce/SKILL.md:32-35](). It then generates a unique **Confirmation Token** based on the hash of all inputs [skills/short-drama-produce/scripts/production_tool.py:596-600]().

### 2. Confirm (`confirm`)
The creator must explicitly provide the confirmation token. This step records a one-time intent to spend resources. Any change to the job's parameters or input files will change the required token, rendering old confirmations void [skills/short-drama-produce/SKILL.md:41-42]().

### 3. Run (`run`)
The tool invokes the external **Adapter**. It passes the job data via `stdin` and expects a structured JSON response on `stdout`. The tool consumes the confirmation token immediately upon starting the adapter to prevent duplicate billing on retries [skills/short-drama-produce/SKILL.md:38-39]().

### 4. Audit (`audit`)
A reconciliation step that checks the local task history against actual disk state. It identifies missing files, hash mismatches, or hanging "running" attempts [skills/short-drama-produce/references/adapter-contract.md:161-166]().

### Logic Flow: Natural Language to Code Execution

The following diagram bridges the gap between a user's request and the internal state transitions.

**Production State Transition Diagram**
```mermaid
graph TD
    User["User: 'Generate SHOT-001'"] --> Prepare["production_tool.py prepare"]
    
    subgraph "State Machine"
        Prepare --> |"Validates Markdown & Refs"| Prepared["State: PREPARED"]
        Prepared --> |"Returns Confirmation Token"| User
        User --> |"CONFIRM &lt;token&gt;"| Confirm["production_tool.py confirm"]
        Confirm --> |"Writes .short-drama/production/jobs/"| Confirmed["State: CONFIRMED"]
        Confirmed --> |"production_tool.py run"| Run["production_tool.py run_job()"]
        Run --> |"Consumes Token"| Adapter["External Adapter Process"]
    end
    
    Adapter --> |"JSON Stdout (Target/Source)"| Ingest["Atomic Ingestion"]
    Ingest --> |"Move to 制作成果/"| Success["State: SUCCEEDED"]
    
    Sources["Sources: [skills/short-drama-produce/SKILL.md:29-43](), [skills/short-drama-produce/scripts/production_tool.py:733-808]()"]
```

---

## Job Fingerprinting and Snapshotting

To ensure that what is generated is exactly what was approved, the tool uses a fingerprinting system.

1.  **Input Snapshotting**: During `prepare`, the tool reads the `source` (e.g., `图片提示词.md`) and all `references` (e.g., `REF-HERO.png`).
2.  **Digest Calculation**: It calculates SHA-256 hashes for every input file [skills/short-drama-produce/scripts/production_tool.py:560-565]().
3.  **Fingerprint Binding**: The job ID, prompt, parameters, and all input digests are combined into a single `fingerprint` [skills/short-drama-produce/scripts/production_tool.py:587-590]().
4.  **Runtime Verification**: When `run` is called, the tool re-calculates the digests of the *current* files on disk. If they do not match the fingerprint recorded during `prepare`, the run is aborted [skills/short-drama-produce/scripts/production_tool.py:760-765]().

### Data Structure: The Job Contract
The `job.json` serves as the primary data exchange format.

| Field | Description | Requirement |
| :--- | :--- | :--- |
| `job_id` | Unique identifier (e.g., `EP001-SHOT001`) | Regex: `[A-Za-z0-9._-]{1,80}` |
| `modality` | The type of media to produce | `image`, `video`, `tts`, `music` |
| `source_entry` | The H2 ID in the Markdown source | Must exist in `source` file |
| `reference_bindings` | Semantic mapping of reference images | Matches `输入参考图` block |
| `outputs` | List of relative project paths for results | Must be in `制作成果/` |

Sources: [skills/short-drama-produce/references/adapter-contract.md:5-29](), [skills/short-drama-produce/scripts/production_tool.py:37-72]()

---

## The Adapter Contract

The tool communicates with AI providers via a decoupled "Adapter" model. Adapters are standalone scripts (configured in an external `adapters.json`) that follow a specific execution contract.

### Staging and Ingestion
1.  **Sandbox Stdin**: The tool sends the job JSON to the adapter's `stdin`. This includes a `project_root` (a read-only snapshot) and an `output_root` (a temporary writeable directory) [skills/short-drama-produce/references/adapter-contract.md:90-99]().
2.  **Symlink Prevention**: The tool refuses to ingest any output that is a symlink or reparse point to prevent path traversal attacks [skills/short-drama-produce/scripts/production_tool.py:198-202]().
3.  **Atomic Move**: Files are copied from the adapter's `output_root` to the project's `制作成果/` (Production Results) directory only after the adapter exits with code 0 and the tool verifies the file sizes [skills/short-drama-produce/references/adapter-contract.md:130-135]().

**Adapter Communication Flow**
```mermaid
sequenceDiagram
    participant Tool as production_tool.py
    participant Adapter as provider_adapters.py
    participant API as AI Provider (e.g. Seedance)

    Note over Tool: run_job() starts
    Tool->>Adapter: spawn(command) with JSON via Stdin
    Note right of Tool: Includes run_id, project_root, output_root
    Adapter->>API: HTTPS Request (Prompt + Refs)
    API-->>Adapter: Media Data / Task ID
    Adapter->>Adapter: Write file to output_root
    Adapter-->>Tool: JSON Stdout (target/source mapping)
    Tool->>Tool: _ingest_outputs()
    Note over Tool: Verify no symlinks, check hash, move to project
    Tool->>Tool: Update .short-drama/production/runs/
    
    Sources["Sources: [skills/short-drama-produce/references/adapter-contract.md:86-135](), [skills/short-drama-produce/scripts/production_tool.py:840-880]()"]
```

---

## Error Handling and Recovery

The tool categorizes errors into `PUBLIC_ERROR_CATEGORIES` (e.g., `rate_limit`, `authentication`, `server`) [skills/short-drama-produce/scripts/production_tool.py:46-57]().

- **Retryable Errors**: If an adapter returns `retryable: true`, the `audit` command will flag the job for a potential restart [skills/short-drama-produce/references/adapter-contract.md:146-150]().
- **Hard Failures**: A non-zero exit code or malformed JSON response from an adapter results in a terminal failure state.
- **Hanging Jobs**: If a job is in the `running` state, the tool prevents any new `prepare` or `run` calls for that `job_id` until the status is resolved or the timeout (default 3600s) is reached [skills/short-drama-produce/SKILL.md:71-72]().

Sources: [skills/short-drama-produce/scripts/production_tool.py:45-58](), [skills/short-drama-produce/references/adapter-contract.md:155-160]()

---

# Page: Provider Adapters

# Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- examples/README.md
- skills/short-drama-produce/references/providers/minimax-h3-video.md
- skills/short-drama-produce/scripts/provider_adapters.py
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama/references/knowhow-index.md
- tests/test_provider_adapters.py
- tests/test_shipping_boundaries.py

</details>



The `provider_adapters.py` script serves as the exclusive outbound network gateway for the drama-skills suite. It isolates the creative pipeline from the volatile APIs of external media providers, ensuring that no skill-level code performs raw I/O or manages network credentials. It currently supports **Seedance**, **MiniMax H3 Video**, **GPT Image 2**, and **MiniMax Music**.

[skills/short-drama-produce/scripts/provider_adapters.py:1-8]()

## 1. Overview and Design Philosophy

The adapter layer is built on the principle of **deterministic compilation**. The public `compile_*` functions are pure: they transform a validated job into a provider-specific payload without performing I/O. Network operations are confined to the CLI execution path, which manages the polling loops and binary downloads required to fulfill a production job.

### Key Hardening Measures
*   **Credential Isolation**: API keys are never stored in project files; they are read from environment variables at runtime [skills/short-drama-produce/references/providers/minimax-h3-video.md:9-13]().
*   **Symlink Prevention**: The adapter refuses to read reference files that are symbolic links to prevent path traversal attacks [skills/short-drama-produce/scripts/provider_adapters.py:345-350]().
*   **Reference Contracts**: Prompt compilation injects "Reference Contracts" into the payload to ensure the AI model respects the boundaries of provided assets (e.g., identity preservation vs. composition control) [skills/short-drama-produce/scripts/provider_adapters.py:175-210]().
*   **Size Limits**: Strict enforcement of maximum bytes for JSON responses (128MB), output files (512MB), and multipart uploads (200MB) [skills/short-drama-produce/scripts/provider_adapters.py:36-40]().

### Data Flow: From Job to Media
The following diagram illustrates how a confirmed production job moves from the `production_tool.py` through the adapter to the external provider.

**Provider Adapter Execution Flow**
```mermaid
graph TD
    subgraph "Production Tool (Local)"
        JOB["Confirmed Job JSON (stdin)"]
    end

    subgraph "provider_adapters.py"
        VAL["_require_job() Validation"]
        COMP["compile_payload()"]
        AUTH["Environment Credentials"]
        NET["urllib.request (Network I/O)"]
        POLL["Polling Loop (Status Check)"]
    end

    subgraph "External Provider (Cloud)"
        API["Provider API Endpoint"]
        GEN["Media Generation"]
        STORE["Temporary Media URL"]
    end

    JOB --> VAL
    VAL --> COMP
    COMP --> NET
    AUTH --> NET
    NET --> API
    API --> GEN
    GEN --> STORE
    STORE -.-> POLL
    POLL -- "Terminal State" --> NET
    NET -- "Download" --> RESULT["Local Temp File"]
```
Sources: [skills/short-drama-produce/scripts/provider_adapters.py:160-172](), [skills/short-drama-produce/scripts/provider_adapters.py:530-555](), [skills/short-drama-produce/references/providers/minimax-h3-video.md:43-45]()

## 2. Payload Compilation and Reference Contracts

Each provider has a specific `compile_*_payload` function. These functions are responsible for merging the creator's prompt with the **Reference Contract**—a set of instructions that tells the model exactly what a reference image (like a character look) represents and what it must not influence.

### Reference Binding Logic
When a job includes references (e.g., `REF-HERO`), the adapter iterates through `reference_bindings` to append explicit instructions to the prompt:
*   **Role**: Defines the purpose (e.g., `identity`).
*   **May Control**: Attributes the model can take from the reference (e.g., `脸型`, `发型`).
*   **Must Not Control**: Attributes the model must ignore (e.g., `构图`, `动作`).

[skills/short-drama-produce/scripts/provider_adapters.py:186-210](), [tests/test_provider_adapters.py:24-33]()

### Supported Provider Configurations

| Provider | Modality | Key Parameters | Reference Roles |
| :--- | :--- | :--- | :--- |
| **Seedance** | Video | `ratio`, `duration` | `reference_image` |
| **MiniMax H3** | Video | `resolution`, `duration` | `first_frame`, `last_frame`, `reference_audio` |
| **GPT Image 2** | Image | `size`, `quality` | N/A (Prompt-only contract) |
| **MiniMax Music**| Music | `is_instrumental` | N/A |

Sources: [skills/short-drama-produce/scripts/provider_adapters.py:42-52](), [skills/short-drama-produce/references/providers/minimax-h3-video.md:29-36]()

## 3. Polling and Error Handling

The adapter uses a standardized polling loop for asynchronous tasks (Seedance and MiniMax). It checks for terminal states and categorizes failures to determine if a job should be retried.

### Error Categorization
The `AdapterFailure` class maps HTTP status codes and provider-specific error bodies into actionable categories:
*   **authentication**: 401 Unauthorized.
*   **rate_limit**: 429 Too Many Requests (marked as `retryable`).
*   **invalid_request**: 400-level errors (not retryable).
*   **server**: 500-level errors (marked as `retryable`).

[skills/short-drama-produce/scripts/provider_adapters.py:60-91](), [skills/short-drama-produce/scripts/provider_adapters.py:129-157]()

**Code Entity Mapping: Network Gateway**
```mermaid
graph LR
    subgraph "provider_adapters.py"
        main["main() entry point"]
        
        subgraph "Compilation Logic"
            CS["compile_seedance_payload"]
            CMV["compile_minimax_h3_payload"]
            CGI["compile_gpt_image_2_payload"]
            CMM["compile_minimax_music_payload"]
        end

        subgraph "Execution Logic"
            RS["run_seedance"]
            RMV["run_minimax_h3"]
            POLL["_poll_until_ready"]
            DL["_download_to_temp"]
        end
    end

    main --> CS & CMV & CGI & CMM
    main --> RS & RMV
    RS & RMV --> POLL
    POLL --> DL
```
Sources: [skills/short-drama-produce/scripts/provider_adapters.py:530-560](), [skills/short-drama-produce/scripts/provider_adapters.py:440-460]()

## 4. Security and Shipping Boundaries

The adapter layer is subject to strict automated testing to ensure no sensitive data or unauthorized URLs leak into the codebase.

### Shipping Boundary Enforcement
*   **URL Allowlist**: Only a specific set of provider URLs are allowed to exist within the `skills/` directory. Any new provider must be added to `ALLOWED_PROVIDER_URLS` in the test suite. [tests/test_shipping_boundaries.py:14-39]()
*   **Credential Scrubbing**: Tests verify that no API keys or "provider task" vocabulary (internal maintainer terms) are committed to the repository. [tests/test_shipping_boundaries.py:157-172]()
*   **Python Version Guard**: The script explicitly checks for `Python 3.9+` to ensure compatibility with modern `urllib` and type hinting features. [skills/short-drama-produce/scripts/provider_adapters.py:55-57]()

### Path Safety
The adapter implements `_is_safe_path` to verify that all local references reside within the expected project structure and are not hidden files or symlinks. This prevents the production tool from being used to exfiltrate files from the host system.
[skills/short-drama-produce/scripts/provider_adapters.py:345-360]()

Sources: [tests/test_shipping_boundaries.py:140-156](), [skills/short-drama-produce/scripts/provider_adapters.py:345-360]()

---

# Page: Project Lifecycle Management

# Project Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/short-drama/assets/project-template/short-drama.json
- skills/short-drama/references/contract-and-ownership.md
- skills/short-drama/references/pickup-and-alternate.md
- skills/short-drama/scripts/project_tool.py
- tests/test_simple_lifecycle.py

</details>



The project lifecycle in the `drama-skills` repository is governed by `project_tool.py`. This tool manages the mechanical boundaries of short-drama production, ensuring that creative artifacts transition through a controlled state machine from initial draft to approved delivery without direct network or media service dependencies.

## 1. Project Initialization and Structure

A project begins with the `init` command, which establishes the physical directory structure and the core manifest file, `short-drama.json`.

### Directory Layout
The system supports two layout modes: `canonical` (Chinese-named directories for creator clarity) and `legacy` (English-named directories). The layout is pinned in the `.short-drama/state.json` file upon initialization.

| Role | Canonical Name (zh-CN) | Legacy Name (en) | Description |
| :--- | :--- | :--- | :--- |
| `inputs` | `输入` | `inputs` | Immutable source materials (novels, etc.) |
| `development` | `项目开发` | `development` | Episode maps, genre cards, and analysis |
| `bible` | `设定集` | `bible` | Character and location visual settings |
| `episodes` | `剧集` | `episodes` | Scripts, storyboards, and prompts |
| `delivery` | `交付` | `delivery` | Final packaged artifacts |
| `creator-decisions`| `创作者决策` | `creator-decisions` | Signed decisions and authority bindings |
| `reviews` | `审查` | `reviews` | Formal review verdicts |

### The `short-drama.json` Manifest
This file acts as the project's identity and configuration root. It defines:
*   **Project Identity**: `project_id` and `title`.
*   **Technical Specs**: `aspect_ratio` (e.g., "9:16") and `prompt_language`.
*   **Pacing Constraints**: Characters per second and action duration targets.
*   **Authority**: The `creator_authority` block defines who or what governs visual direction and production profiles.

**Sources:** [skills/short-drama/scripts/project_tool.py:37-98](), [skills/short-drama/assets/project-template/short-drama.json:1-36]()

---

## 2. Artifact Lifecycle State Machine

Artifacts (scripts, storyboards, prompts) move through four primary states. These states are calculated dynamically by `project_tool.py` by comparing the `state.json` records against the actual file hashes on disk.

### State Transitions
1.  **draft**: Files exist on disk but have not been formally "published" to the lifecycle tracker.
2.  **needs_confirmation**: The `publish` command has been run. The artifact hash is recorded, but the creator has not yet accepted it.
3.  **accepted**: The creator has used the `accept` command to signal that the draft meets creative requirements.
4.  **approved**: A reviewer has used the `review` command with an `approve` verdict. Only `approved` artifacts can be packaged for delivery.

### Integrity Checks
The system detects "freshness" issues without writing to the state file:
*   **update_needed**: If an `accepted` or `approved` file is modified externally, its hash no longer matches the record. The system automatically flags it as `update_needed`.
*   **stale**: If the inputs used to generate an artifact (e.g., the script used for a storyboard) change, the downstream artifact is flagged as needing an update.

### Data Flow: Publication to Review
Title: "Artifact State Transition Logic"
```mermaid
graph TD
    subgraph "Natural Language Space (Creator Actions)"
        A["Creator Writes Markdown"] -- "project_tool.py publish" --> B["Candidate Ready"]
        B -- "project_tool.py accept" --> C["Creator Approved"]
        C -- "project_tool.py review --verdict approve" --> D["Production Ready"]
        C -- "project_tool.py review --verdict revise" --> A
    end

    subgraph "Code Entity Space (Internal State)"
        direction LR
        B1["state['artifacts'][id]"]
        B1 --> |"hash mismatch"| E1["Status: update_needed"]
        B1 --> |"hash match"| F1["Status: needs_confirmation"]
        F1 --> |"record_creator_acceptance()"| G1["Status: accepted"]
        G1 --> |"record_review()"| H1["Status: approved"]
    end

    B -.-> B1
    C -.-> G1
    D -.-> H1
```
**Sources:** [skills/short-drama/scripts/project_tool.py:465-538](), [tests/test_simple_lifecycle.py:92-113](), [tests/test_simple_lifecycle.py:150-162]()

---

## 3. Authority and Decisions

The `set-authority` command binds specific project configurations to "Creator Decisions." This prevents arbitrary changes to critical production parameters like aspect ratio or pacing once production has begun.

### Authority Bindings
Authority is managed via JSON pointers within `short-drama.json`. Key pointers include:
*   `/format/target_seconds_per_episode`: Length constraints.
*   `/format/pacing`: Speed of dialogue and action.
*   `/creator_authority/visual_direction`: Look development locks.

When a decision is "accepted," the `project_tool.py` can sync these values from a decision document into the main project manifest.

**Sources:** [skills/short-drama/scripts/project_tool.py:110-117](), [skills/short-drama/scripts/project_tool.py:613-640]()

---

## 4. Delivery and Packaging

The final stage of the lifecycle is the creation of a delivery package. This is a destructive and strict operation.

### Packaging Rules (`package` command)
*   **Approval Gate**: The tool checks the status of every artifact required for the delivery. If any artifact is in a state other than `approved`, the `PackageBlockedError` is raised.
*   **Atomic Export**: The tool gathers all `approved` Markdown documents, JSON manifests, and media files into the `制作成果` (Production Results) directory.
*   **Verification**: The `verify` command can be used on a packaged directory to ensure that the file hashes match the `delivery-manifest.json` included in the package.

### Delivery Manifest Structure
The `delivery-manifest.json` includes:
*   `package_id`: A unique UUID for the delivery.
*   `artifacts`: A map of file paths to their SHA-256 hashes.
*   `signatures`: Placeholder for cryptographic signing of the delivery.

**Sources:** [skills/short-drama/scripts/project_tool.py:122-124](), [skills/short-drama/scripts/project_tool.py:734-800]()

---

## 5. Implementation Details

### Key Functions in `project_tool.py`

| Function | Role |
| :--- | :--- |
| `publish_candidate` | Records the current hash of output files and associates them with input hashes. |
| `record_creator_acceptance` | Transitions an artifact from `needs_confirmation` to `accepted` or `revise`. |
| `record_review` | Transitions an artifact to `approved` or `revise` based on a reviewer verdict. |
| `project_status` | The central "view" function that calculates the current state of all artifacts. |
| `export_delivery` | Collects approved files into a portable distribution format. |

### Technical Integrity Diagram
Title: "Project Tool Data Flow and Integrity"
```mermaid
graph TD
    subgraph "Filesystem"
        SDJ["short-drama.json"]
        STATE[".short-drama/state.json"]
        MD["剧本.md / 分镜.md"]
    end

    subgraph "project_tool.py"
        INIT["initialize_project()"] --> SDJ
        INIT --> STATE
        
        PUBLISH["publish_candidate()"] --> |"sha256_file()"| STATE
        
        STATUS["project_status()"]
        STATE --> STATUS
        MD --> |"Runtime Hash Check"| STATUS
        
        EXPORT["export_delivery()"]
        STATUS --> |"Verify 'approved' state"| EXPORT
    end
```
**Sources:** [skills/short-drama/scripts/project_tool.py:138-143](), [skills/short-drama/scripts/project_tool.py:211-230](), [skills/short-drama/scripts/project_tool.py:410-463]()

---

# Page: Dashboard & Creator Workspace

# Dashboard & Creator Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- DESIGN.md
- docs/assets/dashboard-zh.png
- skills/short-drama/assets/dashboard/app.js
- skills/short-drama/assets/dashboard/index.html
- skills/short-drama/assets/dashboard/styles.css
- skills/short-drama/references/runtime-preflight.md
- skills/short-drama/scripts/dashboard_server.py
- tests/test_dashboard_server.py

</details>



The **Dashboard** is a local, zero-dependency web interface designed for writers and directors to manage short-drama projects. It provides a "Creator-First" workspace that abstracts the underlying filesystem into a structured, single-page application (SPA). The dashboard serves as a read-write interface for the [The Five Creator Documents](#1.2) while delegating heavy production and analysis tasks to the specialized CLI skills.

## Workspace Design & Philosophy

The workspace is built on a "Director's Worktable" metaphor, prioritizing a calm, high-contrast reading environment over administrative complexity [DESIGN.md:97-98](). It adheres to a single-page information architecture where the project status, content directory, and reading area are always visible [DESIGN.md:35-49]().

### Key Principles
*   **One Page, One Reading Area**: The interface avoids tabs, pop-ups, or "engineering modes" [DESIGN.md:20-22]().
*   **Logical Organization**: Content is organized by project, episode, scene, and character rather than raw file paths [DESIGN.md:29-30]().
*   **Explicit Persistence**: Saving persists text to disk but never automatically triggers external production or media generation [DESIGN.md:31-31]().
*   **Creator Projection**: Technical metadata (hashes, internal IDs, transaction logs) are hidden from the UI, focusing only on story-relevant content [DESIGN.md:92-93]().

### Component Relationships
The following diagram illustrates how the Dashboard bridges the Natural Language space of the creator with the Code Entity space of the repository.

**Dashboard Architecture & Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Browser)"
        UI["Creator Workspace (app.js)"]
        MD_Editor["Markdown Editor"]
        Media_Prev["Media Gallery"]
    end

    subgraph "Code Entity Space (Local Server)"
        Server["dashboard_server.py (ThreadingHTTPServer)"]
        Store["ProjectStore Class"]
        PTool["project_tool.py (Backend Contract)"]
    end

    subgraph "Filesystem Space"
        Manifest["short-drama.json"]
        Docs["剧本.md / 分镜.md"]
        Media["Production Artifacts (.mp4/.png)"]
    end

    UI -- "REST API (/api/file)" --> Server
    Server -- "atomic_replace" --> Store
    Store -- "project_status()" --> PTool
    PTool -- "Read/Verify" --> Manifest
    Store -- "Safe Read" --> Docs
    Server -- "Serve" --> Media
```
**Sources:** [skills/short-drama/scripts/dashboard_server.py:28-32](), [skills/short-drama/assets/dashboard/app.js:4-20](), [DESIGN.md:35-49]()

---

## Dashboard Server (Backend)

The backend is a loopback-only `ThreadingHTTPServer` defined in `dashboard_server.py` [skills/short-drama/scripts/dashboard_server.py:28-28](). It is designed to be lightweight, requiring only the Python standard library [skills/short-drama/scripts/dashboard_server.py:35-43]().

### Core Responsibilities
*   **Security & Isolation**: Enforces loopback-only access, validates `Host`/`Origin` headers, and strictly refuses to follow symlinks or reparse points to prevent path traversal [skills/short-drama/scripts/dashboard_server.py:119-125, 171-180]().
*   **Project Discovery**: Scans the workspace for `short-drama.json` manifests to populate the project picker [skills/short-drama/scripts/dashboard_server.py:756-775]().
*   **Coordinated Edits**: Implements SHA-256 versioning to prevent "lost updates." If a file changes on disk (e.g., via a CLI skill), the dashboard refuses to save until the creator reloads the latest version [skills/short-drama/scripts/dashboard_server.py:142-143, 623-640]().
*   **Atomic Operations**: Uses temporary files and atomic replacements for all save operations to ensure file integrity [skills/short-drama/scripts/dashboard_server.py:107-110]().

For detailed API specifications and security controls, see [Dashboard Server (Backend)](#4.1).

**Sources:** [skills/short-drama/scripts/dashboard_server.py:1-110](), [tests/test_dashboard_server.py:98-127]()

---

## Dashboard Frontend (SPA)

The frontend is a vanilla JavaScript application (`app.js`) that renders a responsive "Creator Desk" [skills/short-drama/assets/dashboard/app.js:1-20](). It categorizes project files into logical sections to guide the creative flow.

### Content Grouping (`SECTION_ORDER`)
The frontend maps raw filenames to creator-friendly labels and groups them by stage:
| Group | Description | Included Files (Examples) |
| :--- | :--- | :--- |
| **Story** | Scripts and beats | `剧本.md`, `beats.jsonl` |
| **Cast** | Characters and props | `characters.jsonl`, `looks.jsonl` |
| **Visual** | Design and references | `视觉设定.md`, `image-prompts.md` |
| **Storyboard** | Shots and keyframes | `分镜.md`, `keyframes.jsonl` |
| **Production** | Generated media | `.mp4`, `.png`, `.wav` |

**Sources:** [skills/short-drama/assets/dashboard/app.js:41-55, 107-141]()

### UI Components
*   **Project Overview**: Displays high-level stats (episode count, media count) and a visual "Episode Strip" for progress tracking [skills/short-drama/assets/dashboard/index.html:27-53]().
*   **Document Pane**: A dual-mode area supporting Markdown preview (rendered via a safe local parser) and a plain-text editor [skills/short-drama/assets/dashboard/index.html:64-83]().
*   **Media Gallery**: Automatically detects and displays production outputs linked to the current project [skills/short-drama/assets/dashboard/app.js:57-60]().

For details on state management and UI rendering, see [Dashboard Frontend (SPA)](#4.2).

**Sources:** [skills/short-drama/assets/dashboard/app.js:4-20](), [DESIGN.md:56-68]()

---

## Integration & Security Model

The Dashboard integrates with the rest of the suite via the **Dashboard Contract** defined in `project_tool.py`.

### The Dashboard Contract
The `ProjectStore` class requires a backend tool that implements specific methods for status reporting and lifecycle management [skills/short-drama/scripts/dashboard_server.py:206-221](). This ensures the dashboard remains decoupled from the specific logic of how a project is analyzed or validated.

### Security Constraints
| Feature | Implementation |
| :--- | :--- |
| **Network** | Bound to `127.0.0.1` only; no external access [skills/short-drama/scripts/dashboard_server.py:119-125](). |
| **Path Safety** | Refusal of symlinks (`O_NOFOLLOW`) and directory pinning via descriptors (on POSIX) [skills/short-drama/scripts/dashboard_server.py:97-106](). |
| **Data Integrity** | SHA-256 conflict detection during `POST /api/file` [skills/short-drama/scripts/dashboard_server.py:623-640](). |
| **Content Safety** | No arbitrary HTML injection; project text is treated as data, not code [DESIGN.md:141-141](). |

**Sources:** [skills/short-drama/scripts/dashboard_server.py:97-106, 119-125](), [tests/test_dashboard_server.py:98-103]()

---

# Page: Dashboard Server (Backend)

# Dashboard Server (Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- skills/short-drama/assets/dashboard/app.js
- skills/short-drama/assets/dashboard/index.html
- skills/short-drama/assets/dashboard/styles.css
- skills/short-drama/references/contract-and-ownership.md
- skills/short-drama/references/runtime-preflight.md
- skills/short-drama/scripts/dashboard_server.py
- tests/test_dashboard_server.py

</details>



The Dashboard Server is a loopback-only HTTP service implemented in `dashboard_server.py`. It provides a REST API for the creator workspace, enabling project discovery, structured file navigation, coordinated text editing, and media preview. It acts as a bridge between the local filesystem (managed via `project_tool.py`) and the Single-Page Application (SPA) frontend.

## Server Architecture

The backend utilizes a `ThreadingHTTPServer` to handle concurrent requests from the frontend, ensuring that long-running file I/O or directory scans do not block the UI [skills/short-drama/scripts/dashboard_server.py:21-28]().

### Security Controls
To protect the creator's local filesystem, the server implements several strict security layers:
*   **Loopback Only**: The server strictly binds to loopback interfaces (e.g., `127.0.0.1`) and validates the `Host` header to prevent DNS rebinding or external access [skills/short-drama/scripts/dashboard_server.py:119-125, 1163-1175]().
*   **Symlink/Reparse Refusal**: The server refuses to traverse symlinks or Windows Junctions/Reparse Points to prevent directory traversal attacks outside the designated workspace [skills/short-drama/scripts/dashboard_server.py:171-192]().
*   **Origin Validation**: It validates the `Origin` and `Referer` headers for all state-changing API requests [skills/short-drama/scripts/dashboard_server.py:1177-1193]().
*   **Descriptor Pinning**: On POSIX systems, it uses file descriptors to pin directories during traversal, eliminating TOCTOU (Time-of-Check to Time-of-Use) races [skills/short-drama/scripts/dashboard_server.py:98-106, 206-250]().

### Dashboard Data Flow
This diagram illustrates how a request flows from the `DashboardFrontend` through the `DashboardServer` to the underlying `ProjectTool` and Filesystem.

```mermaid
graph TD
    subgraph "Browser Space"
        SPA["app.js (Frontend SPA)"]
    end

    subgraph "Server Space (Python)"
        Server["ThreadingHTTPServer (dashboard_server.py)"]
        Store["ProjectStore Class"]
        PTool["project_tool.py (Contract)"]
    end

    subgraph "Filesystem Space"
        FS[".md / .jsonl / Media Files"]
    end

    SPA -- "GET /api/projects" --> Server
    Server -- "discover()" --> Store
    Store -- "os.scandir()" --> FS
    
    SPA -- "POST /api/file (Save)" --> Server
    Server -- "coordinated_project_text_edit_at()" --> PTool
    PTool -- "Atomic Write" --> FS
```
**Sources:** [skills/short-drama/scripts/dashboard_server.py:28-32, 794-810, 1131-1150](), [skills/short-drama/assets/dashboard/app.js:4-20]()

## REST API Endpoints

The server exposes a specific set of endpoints to the frontend:

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/projects` | `GET` | Scans the workspace for `short-drama.json` manifests and returns project metadata [skills/short-drama/scripts/dashboard_server.py:1255-1262](). |
| `/api/status` | `GET` | Returns the project state (e.g., episode progress, artifact status) by calling `project_tool.project_status` [skills/short-drama/scripts/dashboard_server.py:1264-1272](). |
| `/api/tree` | `GET` | Returns a recursive file tree of the project, filtering for text and media extensions [skills/short-drama/scripts/dashboard_server.py:1274-1282](). |
| `/api/file` | `GET` | Reads a text file, returning its content and a SHA-256 version hash [skills/short-drama/scripts/dashboard_server.py:1284-1293](). |
| `/api/file` | `POST` | Performs a coordinated edit. Requires the SHA-256 hash of the version being replaced [skills/short-drama/scripts/dashboard_server.py:1295-1310](). |
| `/api/media` | `GET` | Streams media files (images/video/audio) with support for Range requests [skills/short-drama/scripts/dashboard_server.py:1312-1323](). |
| `/api/session` | `GET` | Returns UI session state (e.g., last opened project) [skills/short-drama/scripts/dashboard_server.py:1248-1253](). |

**Sources:** [skills/short-drama/scripts/dashboard_server.py:1238-1325]()

## The Dashboard Contract

The `ProjectStore` does not interact with the filesystem directly for project logic; instead, it loads `project_tool.py` dynamically and communicates via a defined **Dashboard Contract** [skills/short-drama/scripts/dashboard_server.py:128-140]().

### Contract Methods
The backend requires the following methods from `project_tool.py`:
1.  `project_status_at`: Retrieves structured project state [skills/short-drama/scripts/dashboard_server.py:217]().
2.  `is_protected_project_text`: Determines if a file is a "Creator Document" subject to specific validation [skills/short-drama/scripts/dashboard_server.py:218]().
3.  `coordinated_project_text_edit_at`: Handles atomic saves with SHA-256 version checking to prevent overwriting external changes [skills/short-drama/scripts/dashboard_server.py:219]().
4.  `project_path_lifecycle_at`: Resolves the lifecycle state of specific file paths [skills/short-drama/scripts/dashboard_server.py:220]().

### Coordinated Text Edits
To prevent data loss when multiple tools (or a human editor) touch the same file, the server uses a version-controlled save mechanism:
1.  **Read**: When `GET /api/file` is called, the server calculates `hashlib.sha256(content)` and returns it as a `Version` header [skills/short-drama/scripts/dashboard_server.py:142-143, 936-946]().
2.  **Edit**: The frontend holds this hash.
3.  **Save**: When `POST /api/file` is called, the frontend sends the `If-Match` header containing the hash. The backend verifies the file hasn't changed on disk before allowing `project_tool` to perform the write [skills/short-drama/scripts/dashboard_server.py:948-977]().

## Implementation Detail: ProjectStore

The `ProjectStore` class manages the lifecycle of project discovery and file access.

```mermaid
classDiagram
    class ProjectStore {
        +Path workspace
        +ModuleType tool
        +discover() List
        +status(project_id) Dict
        +tree(project_id) Dict
        +read_text(project_id, path) Tuple
        +write_text(project_id, path, content, expect_version) Dict
        +open_media(project_id, path) BinaryIO
    }
    class _DescriptorDirectory {
        +int fd
        +list_dir()
        +open_file()
    }
    class _PathDirectory {
        +Path root
        +list_dir()
        +open_file()
    }
    ProjectStore --> _DescriptorDirectory : POSIX Backend
    ProjectStore --> _PathDirectory : Windows Backend
```

### Key Functions
*   **`discover()`**: Walks the workspace (up to `max_depth`) looking for `short-drama.json`. It returns a list of projects with their titles and IDs [skills/short-drama/scripts/dashboard_server.py:812-849]().
*   **`tree()`**: Generates a JSON representation of the project folder, excluding hidden directories like `.short-drama` or `delivery` [skills/short-drama/scripts/dashboard_server.py:867-915]().
*   **`write_text()`**: Validates JSON/JSONL syntax for structured files before calling the `project_tool` for the actual write [skills/short-drama/scripts/dashboard_server.py:146-169, 948-977]().

**Sources:** [skills/short-drama/scripts/dashboard_server.py:794-1009](), [tests/test_dashboard_server.py:80-90]()

---

# Page: Dashboard Frontend (SPA)

# Dashboard Frontend (SPA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- DESIGN.md
- skills/short-drama/assets/dashboard/app.js
- skills/short-drama/assets/dashboard/index.html
- skills/short-drama/assets/dashboard/styles.css
- skills/short-drama/references/runtime-preflight.md
- skills/short-drama/scripts/dashboard_server.py
- tests/test_dashboard_browser.py
- tests/test_dashboard_server.py

</details>



The Dashboard Frontend is a single-page application (SPA) built with vanilla JavaScript, HTML5, and CSS3. It serves as the primary creator workspace for the `drama-skills` repository, providing a unified interface for story development, scriptwriting, and production oversight without exposing the underlying filesystem complexity.

## Overview and Purpose

The SPA follows a "Creator-First" philosophy, prioritizing a calm "director's worktable" aesthetic over a technical administrative dashboard [DESIGN.md:9-12](). It abstracts the multi-file architecture of the production pipeline into a cohesive view organized by project, episode, and creative domain [DESIGN.md:28-30]().

Key characteristics:
*   **Zero Dependencies**: Uses vanilla JS and native browser APIs; no external frameworks or libraries are loaded [skills/short-drama/assets/dashboard/app.js:3]().
*   **Loopback Security**: Communicates exclusively with the local `dashboard_server.py` [skills/short-drama/scripts/dashboard_server.py:2]().
*   **Single-Page Information Architecture**: Consists of a project overview, a content navigation rail, and a permanent reading/editing area [DESIGN.md:35-49]().

### Data Flow: Creator to Code
The following diagram illustrates how creator actions in the UI map to specific code entities and API calls.

**UI Interaction to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["'Select Project'"]
        B["'Open File'"]
        C["'Save (Ctrl+S)'"]
        D["'Edit Mode'"]
    end

    subgraph "Code Entity Space (app.js)"
        A1["selectProject()"]
        B1["openFile(path)"]
        C1["save()"]
        D1["toggleEdit()"]
        
        A1 -->|GET /api/status| S1["fetchStatus()"]
        B1 -->|GET /api/file| S2["fetchFile()"]
        C1 -->|POST /api/file| S3["commitFile()"]
    end

    subgraph "Backend Space (dashboard_server.py)"
        S1 --> P1["ProjectStore.status()"]
        S2 --> P2["ProjectStore.read_text()"]
        S3 --> P3["ProjectStore.write_text()"]
    end

    style A fill:none,stroke-dasharray: 5 5
    style B fill:none,stroke-dasharray: 5 5
    style C fill:none,stroke-dasharray: 5 5
    style D fill:none,stroke-dasharray: 5 5
```
**Sources:** [skills/short-drama/assets/dashboard/app.js:1199](), [skills/short-drama/scripts/dashboard_server.py:350-380]()

## Content Grouping and OWNER_SECTIONS

The SPA organizes the project's flat or nested directory structure into logical creative groups defined by `OWNER_SECTIONS`. This ensures that creators see "Story & Script" rather than a list of `.md` files in the `episodes/EP001` directory.

### Section Definitions
Files are categorized based on their role in the production pipeline [skills/short-drama/assets/dashboard/app.js:43-55]():

| Section | Label (CN) | Description | Included Artifacts |
| :--- | :--- | :--- | :--- |
| `sources` | 原始资料 | Raw story and reference | `inputs/`, `原始资料/` |
| `analysis` | 原著分析 | Adaption notes and chapter extraction | `adaptation-map.jsonl` |
| `project` | 项目设定 | Director brief and story engine | `creative-brief.md`, `story-engine.md` |
| `cast` | 人物场景 | Characters, looks, and locations | `characters.jsonl`, `locations.jsonl` |
| `story` | 故事与剧本 | Screenplays and beats | `剧本.md`, `screenplay.md`, `beats.jsonl` |
| `prompts` | 生成文案 | AI generation text | `图片提示词.md`, `video-prompts.md` |
| `visual` | 画面设计 | Visual design and reference | `视觉设定.md`, `looks.jsonl` |
| `storyboard` | 分镜画面 | Shots and keyframes | `分镜.md`, `keyframes.jsonl` |
| `production` | 制作成果 | Generated media (MP4, PNG) | `production/`, `制作成果/` |

**Sources:** [skills/short-drama/assets/dashboard/app.js:41-55](), [skills/short-drama/assets/dashboard/app.js:107-141]()

## Core Functions

### Project Selection (`selectProject`)
When a user selects a project from the dropdown, the application resets its internal state and fetches the project tree and status [skills/short-drama/assets/dashboard/app.js:1199]().
*   It clears the `expandedGroups` Set [skills/short-drama/assets/dashboard/app.js:19]().
*   It triggers `refreshStatus()`, which populates the episode strip and media gallery [skills/short-drama/assets/dashboard/app.js:1150-1170]().

### File Management (`openFile` & `save`)
The SPA implements a coordinated editing model to prevent data loss.
*   **`openFile(path)`**: Fetches file content and its SHA-256 version hash from `/api/file` [skills/short-drama/assets/dashboard/app.js:930-950](). The hash is stored in `state.version` to detect concurrent edits [skills/short-drama/assets/dashboard/app.js:10]().
*   **`save()`**: Sends the current editor content along with the `state.version` to the server [skills/short-drama/assets/dashboard/app.js:1040-1060](). If the server's version has changed (indicating an external edit), the save is rejected with a `friendlyFailure` message [skills/short-drama/assets/dashboard/app.js:147-164]().

### Creator Projection
Structured data (JSON/JSONL) is not shown as raw code. The frontend "projects" these into human-readable views:
*   **Artifact State Display**: Uses "status pills" to show the lifecycle of a file (e.g., `draft`, `accepted`, `approved`) [skills/short-drama/assets/dashboard/app.js:98-100]().
*   **Media Previews**: Automatically renders `<img>`, `<video>`, or `<audio>` tags for files with media suffixes [skills/short-drama/assets/dashboard/app.js:57-59]().

## UI Components and State

### The State Machine
The `state` object acts as the single source of truth for the client [skills/short-drama/assets/dashboard/app.js:4-20]().

```mermaid
classDiagram
    class State {
        +project: String
        +files: Array
        +status: Object
        +selected: String
        +version: String
        +dirty: Boolean
        +saving: Boolean
        +view: "preview" | "editor"
        +expandedGroups: Set
    }
    
    class UI_Updates {
        +renderContentList()
        +renderDocument()
        +updateStatusPills()
    }
    
    State --> UI_Updates : triggers on change
```
**Sources:** [skills/short-drama/assets/dashboard/app.js:4-20](), [skills/short-drama/assets/dashboard/app.js:585-610]()

### Status-Pill UI
The `renderStatus(artifact)` function maps technical lifecycle states to creator-friendly labels [skills/short-drama/assets/dashboard/app.js:94-100]():
*   `accepted` -> Green pill (Ready for next stage).
*   `revise` -> Red pill (Needs correction).
*   `in_progress` -> Amber pill (Currently being worked on).

### Security Implementation
The frontend enforces security by:
1.  **Token-based Auth**: Reading the access token from the URL fragment (`#token`) and including it in the `Authorization` header for all API calls [skills/short-drama/assets/dashboard/app.js:1199]().
2.  **Sanitization**: Using `iconElement` to clone SVGs from templates rather than injecting arbitrary HTML strings [skills/short-drama/assets/dashboard/app.js:65-73]().
3.  **Path Refusal**: Filtering out sensitive directories like `.short-drama/` or `transactions/` from the sidebar [skills/short-drama/assets/dashboard/app.js:29-32]().

**Sources:** [skills/short-drama/assets/dashboard/app.js:29-37](), [skills/short-drama/assets/dashboard/index.html:95-110]()

---

# Page: Review & Quality Assurance

# Review & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- evaluations/README.md
- evaluations/content-quality-config.json
- evaluations/content-quality-judge-prompt.md
- evaluations/content_quality_gate.py
- skills/short-drama-assets/scripts/asset_check.py
- skills/short-drama-image-prompts/scripts/image_prompt_check.py
- skills/short-drama-review/SKILL.md
- skills/short-drama-review/scripts/review_check.py
- tests/test_content_quality_gate.py

</details>



The **Review & Quality Assurance (QA)** layer provides a multi-stage validation framework designed to ensure that the short-drama production pipeline remains robust, deterministic, and creative. It separates objective structural validation (scripts) from subjective quality assessment (the review skill) and long-term creative health (the content quality gate).

## System Architecture Overview

The QA system operates at three distinct levels, ranging from automated syntax checks to blind A/B human-like evaluations.

### QA Entity Relationship
The following diagram illustrates how review entities and validators interact with the production artifacts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Reviewer Brief"] -- "defines rubrics" --> B["$short-drama-review"]
        B -- "outputs" --> C["Review Findings (.md)"]
    end

    subgraph "Code Entity Space"
        D["Structural Validators"] -- "validates" --> E["Production Artifacts (.jsonl / .md)"]
        F["content_quality_gate.py"] -- "aggregates" --> G["Blind A/B Reports"]
        
        subgraph "Scripts"
            S1["asset_check.py"]
            S2["image_prompt_check.py"]
            S3["review_check.py"]
        end
    end

    C -- "validated by" --> S3
    E -- "input for" --> B
    E -- "input for" --> S1
    E -- "input for" --> S2
    G -- "verified by" --> F
```
**Sources:** [skills/short-drama-review/SKILL.md:1-116](), [skills/short-drama-review/scripts/review_check.py:1-23](), [evaluations/content_quality_gate.py:1-80]()

---

## 5.1 Review Skill ($short-drama-review)

The `$short-drama-review` skill is a specialized agent role responsible for auditing the creative output of other skills. It focuses on identifying "Blockers" and "Major" issues that could derail production, such as continuity breaks or missing visual anchors.

*   **Scope Selection:** Reviewers select specific scopes like `source_analysis`, `story_script`, or `delivery_privacy` to limit the audit surface [skills/short-drama-review/SKILL.md:36-48]().
*   **Verdict Codes:** Every review concludes with a verdict: `APPROVE`, `APPROVE_WITH_NOTES`, `REVISE`, or `PROVISIONAL` [skills/short-drama-review/SKILL.md:91-96]().
*   **Severity Levels:** Findings are categorized from `note` (optional polish) to `blocker` (process-breaking) [skills/short-drama-review/SKILL.md:100-106]().

For details, see [Review Skill ($short-drama-review)](#5.1).

**Sources:** [skills/short-drama-review/SKILL.md:1-116](), [skills/short-drama-review/scripts/review_check.py:19-22]()

---

## 5.2 Structural Validators

Structural validators are deterministic Python scripts that enforce the "Stage Contract" by checking IDs, reference integrity, and data types without requiring an LLM.

*   **Reference Resolution:** A standardized `resolve_ref` mechanism is used across all scripts to verify that artifacts correctly point to their upstream sources using `record_id` and `artifact` fields [skills/short-drama-assets/scripts/asset_check.py:69-110](), [skills/short-drama-image-prompts/scripts/image_prompt_check.py:64-105]().
*   **Specific Checkers:**
    *   `asset_check.py`: Validates character IDs (`CHAR-`) and look variants [skills/short-drama-assets/scripts/asset_check.py:195-200]().
    *   `image_prompt_check.py`: Enforces engine-neutral syntax and treatment policies (e.g., `no_readable_text`) [skills/short-drama-image-prompts/scripts/image_prompt_check.py:108-170]().
    *   `review_check.py`: Ensures review findings are structurally sound and link to valid production records [skills/short-drama-review/scripts/review_check.py:189-198]().

For details, see [Structural Validators](#5.2).

**Sources:** [skills/short-drama-assets/scripts/asset_check.py:1-195](), [skills/short-drama-image-prompts/scripts/image_prompt_check.py:1-170](), [skills/short-drama-review/scripts/review_check.py:1-188]()

---

## 5.3 Content Quality Gate

The Content Quality Gate is a regression testing framework for the creative "writing" skill. It prevents "AI-isms" and template-like behavior by running blind A/B evaluations across a diverse 16-case corpus.

*   **Blind Evaluation:** Judges (e.g., Codex, Kimi) evaluate two versions of a script (A and B) without knowing which is the baseline and which is the candidate [evaluations/content_quality_gate.py:63-68](), [evaluations/content-quality-judge-prompt.md:1-21]().
*   **Workspace Isolation:** To prevent leakage, generation happens in a `source-bundle-only` environment, while judging happens in a `prompt-only` environment with no access to the file system [evaluations/content_quality_gate.py:64-65](), [evaluations/README.md:45-61]().
*   **Regression Thresholds:** The gate defines strict limits on performance drops, such as `MAX_CASE_REGRESSION` (2.0 points) and `MAX_AGGREGATE_SLICE_REGRESSION` (1.0 point) [evaluations/content_quality_gate.py:49-51]().

For details, see [Content Quality Gate](#5.3).

### Evaluation Flow
The logic for the content quality gate is centered around the `evaluate` function in `content_quality_gate.py`.

```mermaid
graph LR
    subgraph "Workspace Policies"
        P1["source-bundle-only"]
        P2["prompt-only"]
    end

    subgraph "Code Entities"
        CQG["content_quality_gate.py"]
        CR["content-quality-corpus.json"]
        RG["render_generation_prompt()"]
        RJ["render_judge_prompt()"]
    end

    CR -- "provides cases" --> CQG
    CQG -- "enforces P1" --> RG
    CQG -- "enforces P2" --> RJ
    RG -- "produces" --> A["Artifacts A/B"]
    RJ -- "produces" --> R["JSON Report"]
    R -- "aggregated by" --> CQG
```
**Sources:** [evaluations/content_quality_gate.py:17-80](), [evaluations/README.md:38-86](), [evaluations/content-quality-config.json:1-26]()

---

## QA Workflow Summary

| Level | Tool | Responsibility | Failure Result |
| :--- | :--- | :--- | :--- |
| **Structural** | `*_check.py` scripts | ID matching, syntax, JSON schema | Build/CI Failure |
| **Review** | `$short-drama-review` | Continuity, drama, production feasibility | `REVISE` verdict |
| **Quality** | `content_quality_gate.py` | Creative regression, genre fit, prompt fidelity | Gate Fail (Closed) |

**Sources:** [evaluations/README.md:87-126](), [skills/short-drama-review/SKILL.md:91-96]()

---

# Page: Review Skill ($short-drama-review)

# Review Skill ($short-drama-review)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- evaluations/content-quality-rubric.md
- skills/short-drama-assets/references/voice-direction.md
- skills/short-drama-assets/scripts/asset_check.py
- skills/short-drama-image-prompts/scripts/image_prompt_check.py
- skills/short-drama-review/SKILL.md
- skills/short-drama-review/references/production-quality-gates.md
- skills/short-drama-review/references/project-calibration.md
- skills/short-drama-review/references/review-method.md
- skills/short-drama-review/references/rubric-assets-prompts.md
- skills/short-drama-review/references/rubric-story-script.md
- skills/short-drama-review/references/rubric-visual-motion.md
- skills/short-drama-review/references/stage-contract.md
- skills/short-drama-review/scripts/review_check.py
- skills/short-drama-video-prompts/references/camera-audio-continuity.md
- skills/short-drama-write/references/dialogue-craft.md
- skills/short-drama-write/references/script-craft.md
- skills/short-drama-write/references/stage-contract.md

</details>



The **Review Skill** (`$short-drama-review`) serves as the quality assurance gate for the short-drama production pipeline. It is responsible for identifying structural defects, semantic inventions, and continuity errors across all creator documents. Unlike other skills, the Review skill is strictly analytical: it identifies problems and required outcomes but never modifies source files directly [skills/short-drama-review/SKILL.md:9-10]().

## 1. Purpose and Scope

The skill operates by comparing downstream artifacts (e.g., video prompts, storyboards) against upstream sources of truth (e.g., scripts, novel analysis) [skills/short-drama-review/SKILL.md:83-89](). It focuses on nine primary review scopes:

| Scope | Description | Rubric Reference |
| :--- | :--- | :--- |
| `source_analysis` | Triage, adaptation value, and indexing of source material. | [rubric-source-analysis.md]() |
| `story_script` | Conflict turns, dialogue agendas, and production facts. | [rubric-story-script.md]() |
| `assets_continuity` | Character identity anchors, look variants, and prop states. | [rubric-assets-prompts.md]() |
| `image_prompts` | Visual anchoring, text policy compliance, and reference usage. | [rubric-assets-prompts.md]() |
| `video_prompts` | Motion feasibility, camera motivation, and audio continuity. | [visual-motion.md]() |
| `storyboard_keyframes` | Shot composition, axis continuity, and frozen moment logic. | [visual-motion.md]() |
| `production_outputs` | Audit of rendered media against intended specs. | [production-quality-gates.md]() |
| `delivery_privacy` | Leakage of credentials, absolute paths, or private briefs. | [SKILL.md:74-74]() |
| `project_calibration` | Tuning prompt strategies based on production observations. | [project-calibration.md]() |

**Sources:** [skills/short-drama-review/SKILL.md:36-60](), [skills/short-drama-review/references/production-quality-gates.md:19-27]()

## 2. Review Data Flow

The review process bridges the gap between the "Natural Language Space" (creative intent) and the "Code Entity Space" (validated JSON/JSONL records).

### Diagram: Natural Language to Code Entity Mapping
This diagram shows how creative concepts in Markdown are mapped to specific data entities and validation codes.

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["剧本.md (Script)"] 
        B["分镜.md (Storyboard)"]
        C["视觉设定.md (Assets)"]
    end

    subgraph "Code Entity Space (JSONL/Python)"
        D["finding_id (REV-XXX)"]
        E["severity (fatal/error/warning)"]
        F["verdict (APPROVE/REVISE)"]
        G["disposition (keep/resubmit/rewrite)"]
    end

    subgraph "Validation Logic (review_check.py)"
        H["validate_findings()"]
        I["resolve_ref()"]
    end

    A -->|Refers to| I
    B -->|Refers to| I
    C -->|Refers to| I
    
    I --> D
    D --> H
    H --> F
    
    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
**Sources:** [skills/short-drama-review/scripts/review_check.py:19-22](), [skills/short-drama-review/SKILL.md:19-32](), [skills/short-drama-review/references/stage-contract.md:12-24]()

## 3. Finding Severity and Verdicts

Every identified issue is recorded as a **Finding**. Findings are categorized by severity and summarized into a final **Verdict**.

### Severity Levels
*   **`blocker` / `fatal`**: Unsafe, undeliverable, or causes the pipeline to fail [skills/short-drama-review/SKILL.md:102-102](), [skills/short-drama-review/scripts/review_check.py:19-19]().
*   **`major` / `error`**: Obvious disruption to story logic, continuity, or production [skills/short-drama-review/SKILL.md:103-103]().
*   **`minor` / `warning`**: Specific impact that does not block production [skills/short-drama-review/SKILL.md:104-104]().
*   **`note`**: Stylistic suggestions or creator choices [skills/short-drama-review/SKILL.md:105-105]().

### Verdict Codes
Reviewers must issue one of four verdicts:
1.  **`APPROVE`**: No blocking issues [skills/short-drama-review/SKILL.md:93-93]().
2.  **`APPROVE_WITH_NOTES`**: Only non-blocking improvements [skills/short-drama-review/SKILL.md:94-94]().
3.  **`REVISE`**: Structural or content conflicts requiring fix [skills/short-drama-review/SKILL.md:95-95]().
4.  **`PROVISIONAL`**: Insufficient input to complete judgment [skills/short-drama-review/SKILL.md:96-96]().

**Sources:** [skills/short-drama-review/SKILL.md:91-105](), [skills/short-drama-review/scripts/review_check.py:19-22]()

## 4. Key Rubrics and Rules

The review skill relies on a hierarchy of rules defined in the stage contracts.

### Rule Classification
*   **`structural_invariant`**: Mechanical defects (ID mismatches, broken refs) that can be caught by validators [skills/short-drama-write/references/stage-contract.md:33-33]().
*   **`reviewed_invariant`**: Semantic issues requiring evidence-based judgment (e.g., "Did the scene actually turn?") [skills/short-drama-write/references/stage-contract.md:34-34]().
*   **`craft_default`**: Common best practices that a creator may override with reason [skills/short-drama-write/references/stage-contract.md:34-34]().
*   **`taste_option`**: Stylistic choices that are never considered defects [skills/short-drama-write/references/stage-contract.md:35-35]().

### The Regression Check (`REV-09`)
A critical part of the review process is the **Regression Check**. When a prompt is revised or repackaged, the reviewer must verify that no upstream story facts or production directives were lost in the rewrite [skills/short-drama-review/references/production-quality-gates.md:109-128](), [skills/short-drama-review/references/stage-contract.md:22-22]().

**Sources:** [skills/short-drama-write/references/stage-contract.md:33-35](), [skills/short-drama-review/references/production-quality-gates.md:92-108]()

## 5. Implementation: `review_check.py`

The `review_check.py` script is the deterministic validator for review findings. It ensures that findings are properly structured and that all references to upstream artifacts are resolvable.

### Reference Resolution System
Every skill checker, including `review_check.py`, implements a local `resolve_ref` function. This ensures the skill remains portable [skills/short-drama-review/scripts/review_check.py:32-35]().

```python
def resolve_ref(ref: Any, sources: dict[str, dict[str, Any]], location: str) -> tuple[ResolvedRef | None, RefFinding | None]:
    # Resolves either compact 'src' or expanded 'owner/artifact' forms
    # Returns a ResolvedRef (NamedTuple) or a RefFinding if structural defects exist
```
[skills/short-drama-review/scripts/review_check.py:75-111]()

### Diagram: Finding Validation Logic
This diagram details the internal logic of the `review_check.py` validator.

```mermaid
graph TD
    subgraph "review_check.py Execution"
        START["main()"] --> LOAD["load_jsonl()"]
        LOAD --> SPLIT["split_sources()"]
        SPLIT --> VAL_F["validate_findings()"]
        
        subgraph "Per Finding Validation"
            VAL_F --> V_ID["Check finding_id"]
            V_ID --> V_SEV["Check SEVERITIES"]
            V_SEV --> V_REF["validate_ref()"]
            V_REF --> V_RES["resolve_ref()"]
        end
        
        VAL_F --> VAL_V["validate_verdict()"]
    end

    subgraph "Data Entities"
        SRCS["sources header"]
        RECS["finding records"]
    end

    SPLIT -.-> SRCS
    SPLIT -.-> RECS
```

**Sources:** [skills/short-drama-review/scripts/review_check.py:119-150](), [skills/short-drama-review/scripts/review_check.py:189-210]()

## 6. Project Calibration (`REV-10` / `REV-11`)

When production results (media) are available, the Review skill performs **Project Calibration**. This involves:
1.  **Observation**: Recording specific defects in generated media [skills/short-drama-review/references/stage-contract.md:23-23]().
2.  **Disposition**: Determining if the fix is a `targeted_edit`, `resubmit`, or `rewrite` [skills/short-drama-review/references/stage-contract.md:24-24]().
3.  **Preserve Set**: Explicitly stating which parts of a prompt must *not* change during the fix to avoid breaking continuity [skills/short-drama-review/references/production-quality-gates.md:159-159]().

**Sources:** [skills/short-drama-review/references/stage-contract.md:23-24](), [skills/short-drama-review/references/project-calibration.md]()

---

# Page: Structural Validators

# Structural Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/short-drama-assets/scripts/selftest.py
- skills/short-drama-image-prompts/scripts/selftest.py
- skills/short-drama-review/scripts/selftest.py
- skills/short-drama-storyboard/scripts/selftest.py
- skills/short-drama-storyboard/scripts/storyboard_check.py
- skills/short-drama-video-prompts/references/review-and-fixtures.md
- skills/short-drama-video-prompts/scripts/container_check.py
- skills/short-drama-video-prompts/scripts/motion_timing_check.py
- skills/short-drama-video-prompts/scripts/music_spec_check.py
- skills/short-drama-write/assets/voice-record-sheet.jsonl.md
- skills/short-drama-write/scripts/selftest.py
- tests/test_guards_bite.py
- tests/test_standalone_skill_tooling.py
- tests/test_structural_validators.py
- tests/test_suite_anatomy.py

</details>



Structural Validators are a suite of deterministic, script-based quality gates designed to enforce arithmetic and structural invariants across the five canonical creator documents. Unlike the **Review Skill ($short-drama-review)**, which requires human judgment for semantic evaluation, these validators perform exact bookkeeping tasks such as shot duration summation, keyframe boundary alignment, and reference resolution fidelity.

## Reference Resolution System

The core of the validation suite is a shared reference implementation that resolves `ArtifactRef` objects. A reference can be written in a **compact form** (using a `src` key pointing to a file-level `sources` declaration) or an **expanded form** (containing `owner` and `artifact` keys directly).

### Implementation Logic
The resolver ensures that every reference in a `.json` or `.jsonl` file points to a valid upstream snapshot. The process follows these steps:
1.  **Load Sources**: Extract the `sources` record (usually the first record in a `.jsonl` or a top-level key in `.json`) [skills/short-drama-storyboard/scripts/storyboard_check.py:64-78]().
2.  **Resolve Upstream**: Map the `src` string to the `owner` and `artifact` defined in the sources declaration [skills/short-drama-storyboard/scripts/storyboard_check.py:86-97]().
3.  **Validation**: Flag defects such as `REF_SRC_IS_NOT_DECLARED` or `REF_HAS_NO_UPSTREAM_BINDING` if the reference cannot be resolved [skills/short-drama-storyboard/scripts/storyboard_check.py:80-116]().

### Reference Resolution Data Flow
This diagram illustrates how a compact reference in a data record is expanded using the file's header declaration.

```mermaid
graph TD
    subgraph ["File Structure"]
        Header["sources Record (record_type: sources)"]
        Data["Data Record (e.g., SHOT-001)"]
    end

    Header -->|"Defines 'screenplay-index'"| Map["{ 'owner': '...', 'artifact': '...' }"]
    Data -->|"Compact Ref: { 'src': 'screenplay-index' }"| Resolver["resolve_ref()"]
    Map --> Resolver
    Resolver -->|"Output"| ResolvedRef["ResolvedRef(owner, artifact, record_id, ...)"]

    style Header stroke-dasharray: 5 5
    style Data stroke-width: 2px
```
Sources: [skills/short-drama-storyboard/scripts/storyboard_check.py:46-116](), [tests/test_suite_anatomy.py:110-129]()

---

## Storyboard Validator (`storyboard_check.py`)

This validator enforces rules `SHT-16` (arithmetic over shot durations) and `SHT-17` (structural keyframe boundaries).

### Key Functions
*   `check_episode_duration`: Sums the `duration_seconds` of all shots and compares it against the `shot_seconds_total` in the coverage ledger. It flags shots that were counted but have no duration (`SHT16_COUNTED_SHOT_HAS_NO_DURATION`) or shots left out of the total (`SHT16_SHOT_LEFT_THE_TOTAL`) [tests/test_structural_validators.py:90-183]().
*   `check_keyframe_boundaries`: Ensures a keyframe marked as a `start` boundary actually references the `/start_boundary` field of its parent shot [skills/short-drama-storyboard/scripts/storyboard_check.py:233-255]().
*   `check_boundary_entries`: Detects "back-references" where a boundary entry (like `end_boundary`) only contains text like "same as above" (同前一镜), which provides no data for downstream video generation [skills/short-drama-storyboard/scripts/storyboard_check.py:214-231]().

Sources: [skills/short-drama-storyboard/scripts/storyboard_check.py:1-255](), [tests/test_structural_validators.py:90-216]()

---

## Container Validator (`container_check.py`)

The container validator reconciles delivery containers against the episode's shot set, enforcing rule `VID-15`. It prevents shots from being billed twice or disappearing from the final delivery package.

### Validation Logic
*   **Shot Uniqueness**: Ensures each `shot_id` is packed into exactly one container. If a shot is missing, it flags `VID15_SHOT_NOT_PACKED`; if duplicated, `VID15_SHOT_PACKED_TWICE` [skills/short-drama-video-prompts/scripts/container_check.py:191-206]().
*   **Sequence Integrity**: Checks that member `order` within a container is contiguous, ascending, and starts at 1 [skills/short-drama-video-prompts/scripts/container_check.py:126-139]().
*   **Membership Basis**: Verifies that the creator has explicitly stated the `membership_basis` (e.g., `source_order_contiguous`, `scene_boundary_not_crossed`) for grouping shots together [skills/short-drama-video-prompts/scripts/container_check.py:144-167]().

Sources: [skills/short-drama-video-prompts/scripts/container_check.py:1-206]()

---

## Motion Timing Validator (`motion_timing_check.py`)

Enforces rule `VID-04`, which governs the relationship between explicit motion segments and the accepted shot duration.

### Timing Anomalies
| Code | Severity | Meaning |
| :--- | :--- | :--- |
| `VID04_EXPLICIT_OVERFLOW` | Error | Motion segments extend past the shot duration, leading to truncation of the end pose [skills/short-drama-video-prompts/scripts/motion_timing_check.py:7-9](). |
| `VID04_EXPLICIT_SHORTFALL` | Error | Motion segments stop early, leaving a gap that the AI might fill with unscripted movement [skills/short-drama-video-prompts/scripts/motion_timing_check.py:10-12](). |
| `VID04_PROJECTION_STALE` | Error | The `value_seconds` projected in the motion spec disagrees with the authoritative duration in the storyboard [skills/short-drama-video-prompts/scripts/motion_timing_check.py:183-189](). |

Sources: [skills/short-drama-video-prompts/scripts/motion_timing_check.py:1-189]()

---

## Voice Sheet Validator (`voice_sheet_check.py`)

This validator ensures that the `voice-record-sheet.jsonl` is a faithful projection of the screenplay, not a diverging document.

### Projection Fidelity Checks
*   **Verbatim Match**: The `line_text` in the voice sheet must be byte-for-byte identical to the dialogue in the screenplay block referenced by `source_ref` [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:3-4]().
*   **Channel Consistency**: If a block is tagged as `[VO]` or `[OS]` in the screenplay, the voice sheet `channel` must reflect this. Mismatches trigger `VOICE_CHANNEL_DISAGREES_WITH_BLOCK` [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:71]().
*   **Speaker Verification**: The `speaker_display` must match the name written in the screenplay exactly [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:79]().

### Validator System Mapping
This diagram maps the high-level "Structural Invariants" to the specific Python classes and functions that enforce them.

```mermaid
graph LR
    subgraph ["Natural Language Space"]
        SHT16["SHT-16: Shot Duration Arithmetic"]
        SHT17["SHT-17: Keyframe Alignment"]
        VID15["VID-15: Delivery Packing"]
        VID04["VID-04: Motion Timing"]
    end

    subgraph ["Code Entity Space"]
        CheckDur["storyboard_check.py: check_episode_duration()"]
        CheckKF["storyboard_check.py: check_keyframe_boundaries()"]
        Reconcile["container_check.py: reconcile()"]
        Timing["motion_timing_check.py: _union_length()"]
    end

    SHT16 -.-> CheckDur
    SHT17 -.-> CheckKF
    VID15 -.-> Reconcile
    VID04 -.-> Timing

    style CheckDur stroke-width: 2px
    style Reconcile stroke-width: 2px
```
Sources: [skills/short-drama-storyboard/scripts/storyboard_check.py:12-18](), [skills/short-drama-video-prompts/scripts/container_check.py:91-94](), [skills/short-drama-video-prompts/scripts/motion_timing_check.py:122-137](), [tests/test_structural_validators.py:1-7]()

---

# Page: Content Quality Gate

# Content Quality Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- evaluations/README.md
- evaluations/content-quality-cases/01-romance-missed-voice.md
- evaluations/content-quality-cases/02-comedy-wrong-banquet.md
- evaluations/content-quality-cases/03-workplace-credit.md
- evaluations/content-quality-cases/04-family-night-shift.md
- evaluations/content-quality-cases/05-suspense-empty-room.md
- evaluations/content-quality-cases/06-revenge-public-toast.md
- evaluations/content-quality-cases/07-rural-rain-shelter.md
- evaluations/content-quality-cases/08-fantasy-three-breaths.md
- evaluations/content-quality-config.json
- evaluations/content-quality-judge-prompt.md
- evaluations/content_quality_gate.py
- tests/test_content_quality_gate.py
- tests/test_workflow_evaluation.py

</details>



The **Content Quality Gate** is a rigorous evaluation framework designed to validate the creative output of the `$short-drama-write` skill across diverse genres. Unlike structural validators that check for format compliance, the Quality Gate uses a blind A/B testing methodology to ensure that changes to prompts or logic result in measurable improvements (or at least no regressions) in dramatic quality, causality, and character consistency [evaluations/README.md:38-45]().

## 1. Evaluation Methodology
The system operates on a "blind A/B" principle where a **Baseline** (stable version) and a **Candidate** (newly modified version) generate screenplays for the same set of prompts. These are then judged by independent LLM "judges" without knowledge of which version produced which output [evaluations/README.md:45-50]().

### 1.1 The 16-Case Corpus
The evaluation uses a frozen corpus of 16 synthetic cases across 16 genres to prevent the system from over-optimizing for a single style [evaluations/README.md:40-42]().

| Split | Count | Purpose |
| :--- | :--- | :--- |
| **Development** | 12 Cases | Used during active development to refine prompts and logic. |
| **Holdout** | 4 Cases | Sealed cases run only once to verify generalization. |
| **Negative Controls** | 4 Cases | Simple prompts without specific "mechanisms" to detect if the skill forces complex structures where they aren't needed. |

**Sources:** [evaluations/content_quality_gate.py:43-46](), [evaluations/README.md:40-45]()

### 1.2 Scoring Dimensions
Judges evaluate screenplays against a specific rubric across eight weighted dimensions, totaling 100 points [evaluations/content_quality_gate.py:17-26]().

*   **hook_payoff (15):** Effectiveness of the opening hook and resolution.
*   **causality (15):** Logical flow and consequence of actions.
*   **character (15):** Consistency and depth of character motivations.
*   **dialogue_action (15):** Quality of performable lines and stage directions.
*   **visual_drama (10):** Suitability for short-drama visual storytelling.
*   **pacing_retention (10):** Management of rhythm and viewer interest.
*   **prompt_fidelity (10):** Adherence to the specific constraints of the case brief.
*   **genre_fit (10):** Appropriateness for the declared genre (e.g., Fantasy vs. Workplace).

**Sources:** [evaluations/content_quality_gate.py:17-26](), [evaluations/content-quality-rubric.md:3-20]()

## 2. Workspace Isolation & Security
To prevent data leakage (where the model might "see" the evaluation criteria or the other version's output), the gate enforces strict workspace policies [evaluations/README.md:46-51]().

### 2.1 Isolation Policies
*   **source-bundle-only (Generation):** The generator runs in a clean temporary root containing only the `skills/short-drama-write/` bundle. It has no access to `.git`, other skills, or the `evaluations/` directory [evaluations/content_quality_gate.py:64](), [evaluations/README.md:48-50]().
*   **prompt-only (Judging):** Judges receive all data (Rubric, Case Spec, Artifact A, Artifact B) via the prompt. They run in an empty workspace with no materialized files [evaluations/content_quality_gate.py:65](), [evaluations/README.md:57-60]().

### 2.2 Leakage Prevention
The system scans for "Leakage Terms"—private tokens defined by maintainers—to ensure the model isn't regurgitating specific internal instructions or evaluation keywords [evaluations/content_quality_gate.py:48](), [evaluations/README.md:70-72]().

**Sources:** [evaluations/content_quality_gate.py:64-66](), [evaluations/README.md:46-61]()

## 3. Data Flow & Aggregation
The `content_quality_gate.py` script manages the verification of the evaluation manifest and the calculation of final scores.

### 3.1 Evaluation Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        Brief["Case Brief (Markdown)"]
        Rubric["Quality Rubric"]
        A_Out["Screenplay A"]
        B_Out["Screenplay B"]
    end

    subgraph "Code Entity Space (content_quality_gate.py)"
        Corp["Corpus (CORPUS_SCHEMA)"]
        Gen["Generator Config"]
        Judge["Judge Family (Codex/Kimi)"]
        Seal["Trusted Seal (HOLDOUT_SEAL_KEYS)"]
        Agg["Aggregate Replicates"]
    end

    Brief -->|rendered by| Gen
    Gen -->|produces| A_Out
    Gen -->|produces| B_Out
    A_Out -->|盲评 (Blind Eval)| Judge
    B_Out -->|盲评 (Blind Eval)| Judge
    Judge -->|scores| Agg
    Seal -->|validates| Agg
    Corp -->|defines splits| Agg
```
**Sources:** [evaluations/content_quality_gate.py:59-80](), [evaluations/content-quality-judge-prompt.md:1-21]()

### 3.2 Regression Thresholds
The gate fails if the Candidate performs significantly worse than the Baseline [evaluations/content_quality_gate.py:49-51]():
*   **MAX_CASE_REGRESSION:** 2.0 points (Single case drop).
*   **MAX_AGGREGATE_SLICE_REGRESSION:** 1.0 points (Average across a split).
*   **MAX_DIMENSION_REGRESSION:** 1.0 points (Drop in a specific dimension like "causality").

## 4. Reference Run Regression Baseline
Separate from the A/B quality gate, the repository maintains a `reference-run/` for the novel "让你管账号" [evaluations/README.md:18-22]().

### 4.1 Workflow Integrity
The `test_workflow_evaluation.py` suite ensures that the deterministic parts of the pipeline do not regress. It verifies that [tests/test_workflow_evaluation.py:8-11]():
1.  **Chapter Indexing:** S0 indexing from the raw novel produces the exact same `_index.json` [tests/test_workflow_evaluation.py:64-92]().
2.  **Checker Sweep:** All structural validators (`asset_check.py`, `image_prompt_check.py`, `storyboard_check.py`, etc.) pass against the recorded output [tests/test_workflow_evaluation.py:103-165]().
3.  **Artifact Integrity:** 21 core artifacts (scripts, voice sheets, motion specs) remain in their `accepted` state [tests/test_workflow_evaluation.py:185-200]().

### 4.2 System Component Interaction
```mermaid
graph LR
    subgraph "Reference Run Data"
        Novel["让你管账号.txt"]
        RefIndex["reference-run/.../_index.json"]
        RefAssets["设定集/*.jsonl"]
    end

    subgraph "Validation Entities (tests/test_workflow_evaluation.py)"
        NovelIndex["novel_index.py"]
        AssetCheck["asset_check.py"]
        SBoardCheck["storyboard_check.py"]
        FlowGate["SourceMaterialTests"]
    end

    Novel --> NovelIndex
    NovelIndex -->|compare| RefIndex
    RefAssets --> AssetCheck
    AssetCheck --> FlowGate
    RefIndex --> SBoardCheck
```
**Sources:** [tests/test_workflow_evaluation.py:23-29](), [evaluations/README.md:91-100]()

## 5. Execution
To run a formal quality gate verification, the maintainer must provide the manifest, the private leakage terms, and the trusted seal [evaluations/README.md:74-78]():

```bash
python3 evaluations/content_quality_gate.py path/to/manifest.json \
  --trusted-leakage-terms path/to/maintainer-terms.txt \
  --trusted-seal path/to/maintainer-seal.json
```

**Sources:** [evaluations/content_quality_gate.py:1-15](), [evaluations/README.md:70-82]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- examples/README.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama-video-prompts/references/review-and-fixtures.md
- skills/short-drama-video-prompts/scripts/motion_timing_check.py
- skills/short-drama-write/assets/voice-record-sheet.jsonl.md
- skills/short-drama/references/knowhow-index.md
- tests/test_shipping_boundaries.py
- tests/test_structural_validators.py
- tests/test_suite_anatomy.py

</details>



The `drama-skills` repository utilizes a multi-layered testing infrastructure designed to enforce the "Creator-First" philosophy. The suite ensures that while creators have expressive freedom, the underlying data structures remain mathematically sound, references are resolvable, and the codebase remains isolated from external provider leaks.

## Overview of Test Architecture

The testing infrastructure is divided into deterministic structural validation, shipping boundary enforcement, and regression testing against a "Golden Project."

### 1. Structural Invariants
The suite enforces `structural_invariant` rules—locally provable contradictions in ID, arithmetic, or state [skills/short-drama/references/knowhow-index.md:68-68](). These are handled by dedicated scripts like `storyboard_check.py` and `motion_timing_check.py`, which validate that shot durations match their timing segments exactly [skills/short-drama-video-prompts/scripts/motion_timing_check.py:2-12]().

### 2. Shipping Boundaries & Privacy
A specialized test suite ensures that the "shipped" version of the skills does not contain maintainer-only artifacts, private credentials, or unapproved provider URLs [tests/test_shipping_boundaries.py:113-150]().

### 3. Golden Project Fixtures
The `examples/golden-project/` directory serves as the primary regression dataset. It contains 8 episodes of structured data used to verify that updates to the skill suite do not break existing project schemas [examples/README.md:9-9]().

## Test Suite Anatomy & Shipping Boundaries

This layer focuses on the integrity of the repository's public interface and its isolation from private development environments.

### Public Skill Set Validation
The suite verifies that the exact set of ten public skills is present and correctly named [tests/test_suite_anatomy.py:10-21](). It also ensures that all Markdown links within the `skills/` directory resolve to valid files [tests/test_suite_anatomy.py:197-200]().

### Outbound Isolation
The infrastructure enforces a strict boundary where only `provider_adapters.py` is permitted to contain external API URLs [tests/test_shipping_boundaries.py:12-20](). This prevents hardcoded endpoints from leaking into the creative skills.

### Diagnostic Catalogue
Validation scripts report issues using stable diagnostic codes (e.g., `VOICE_CHANNEL_DISAGREES_WITH_BLOCK`). These codes allow the dashboard and CI to categorize failures without parsing natural language [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:66-81]().

For details, see [Test Suite Anatomy & Shipping Boundaries](#6.1).

## Golden Project & Reference Fixtures

The "Golden Project" is the source of truth for integration testing. It bridges the gap between the five Creator Documents and the structured JSON/JSONL outputs.

### Regression Dataset
The `golden-project` includes:
* **Screenplay Indexes**: Validated mappings of script blocks to unique IDs [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:14-14]().
* **Storyboard Keyframes**: Frozen moments used to test visual continuity [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:43-44]().
* **Motion Specs**: Explicit timing data used to test the `VID-04` arithmetic rules [skills/short-drama-video-prompts/scripts/motion_timing_check.py:97-103]().

### Reference Integrity
Tests verify that `ArtifactRef` objects correctly resolve through the `sources` declaration in each file [tests/test_suite_anatomy.py:131-136](). This ensures that the chain of custody from Novel Analysis to Video Production remains unbroken.

For details, see [Golden Project & Reference Fixtures](#6.2).

## Relationship: Natural Language to Code Entity Space

The following diagrams illustrate how the testing infrastructure bridges creative concepts to technical implementation.

### Validation Flow: Script to Voice
This diagram shows how a line of dialogue in a Markdown script is validated as a code entity in the `voice-record-sheet`.

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["剧本.md [Dialogue Line]"]
    end

    subgraph "Code Entity Space (JSONL/Python)"
        B["BLK-ID [Screenplay Block]"]
        C["VLINE-ID [Voice Line Record]"]
        D["voice_sheet_check.py [Validator]"]
    end

    A -->|Indexed by| B
    B -->|Projected to| C
    C -->|Validated by| D
    D -->|Reports| E["VOICE_LINE_TEXT_DIVERGED"]
```
Sources: [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:20-30](), [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:78-78]()

### Boundary Enforcement: Creative Skills to External Providers
This diagram shows how the testing infrastructure isolates the creative "Skills" from the "Production" network layer.

```mermaid
graph LR
    subgraph "Creative Skill Space (Safe)"
        A["short-drama-write"]
        B["short-drama-storyboard"]
        C["short-drama-image-prompts"]
    end

    subgraph "Production Boundary (Monitored)"
        D["provider_adapters.py"]
        E["test_shipping_boundaries.py"]
    end

    subgraph "External Space (Restricted)"
        F["https://api.minimax.io"]
        G["https://api.openai.com"]
    end

    A & B & C -.->|Forbidden Direct Access| F
    D -->|Authorized Access| F & G
    E -->|Scans for Leaks| A & B & C
```
Sources: [tests/test_shipping_boundaries.py:12-20](), [tests/test_shipping_boundaries.py:140-150]()

## CI Workflow Overview

The CI environment executes these checks in a specific order to ensure early failure on structural issues:
1. **Ruff/Linting**: Basic Python syntax and style.
2. **Anatomy Tests**: Verifies directory structure and Markdown link resolution.
3. **Structural Validators**: Runs `storyboard_check.py`, `container_check.py`, and `voice_sheet_check.py` against the `golden-project`.
4. **Shipping Boundary Tests**: Scans the entire tree for private terms or unauthorized URLs.
5. **Regression Suite**: Executes full end-to-end checks on `examples/excerpt-chain/`.

Sources: [tests/test_suite_anatomy.py:192-205](), [tests/test_shipping_boundaries.py:112-140](), [tests/test_structural_validators.py:1-7](), [examples/README.md:13-14]()

---

# Page: Test Suite Anatomy & Shipping Boundaries

# Test Suite Anatomy & Shipping Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .gitignore
- examples/README.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama-video-prompts/references/review-and-fixtures.md
- skills/short-drama-video-prompts/scripts/motion_timing_check.py
- skills/short-drama-write/assets/voice-record-sheet.jsonl.md
- skills/short-drama/assets/dashboard/app.js
- skills/short-drama/assets/dashboard/index.html
- skills/short-drama/assets/dashboard/styles.css
- skills/short-drama/references/knowhow-index.md
- skills/short-drama/references/runtime-preflight.md
- skills/short-drama/scripts/dashboard_server.py
- tests/test_dashboard_server.py
- tests/test_shipping_boundaries.py
- tests/test_structural_validators.py
- tests/test_suite_anatomy.py

</details>



This page details the structural validation, security enforcement, and integration testing infrastructure of the `drama-skills` repository. The test suite is designed to ensure that the creator-first philosophy is maintained through strict boundary enforcement, preventing private maintainer data or unauthorized network calls from leaking into the public skill set.

## 1. Test Suite Anatomy

The `test_suite_anatomy.py` script serves as the structural gatekeeper for the repository. It validates that the public skill set matches the intended architecture and that all internal references within Markdown and JSON files are resolvable.

### Public Skill Set Validation
The suite enforces a strict list of ten core skills that constitute the short-drama production pipeline. Any deviation from this list (addition or removal of directories in `skills/`) will trigger a failure in `test_exact_public_skill_set` [tests/test_suite_anatomy.py:193-195]().

**Expected Skills:**
- `short-drama` (Core)
- `short-drama-novel-analyze`
- `short-drama-develop`
- `short-drama-write`
- `short-drama-assets`
- `short-drama-image-prompts`
- `short-drama-storyboard`
- `short-drama-video-prompts`
- `short-drama-produce`
- `short-drama-review`

### Reference & Link Resolution
The anatomy tests perform deep inspection of Markdown and JSON/JSONL files to ensure integrity:
1.  **Markdown Link Resolution**: Every local link in a `SKILL.md` file must point to a file that actually exists [tests/test_suite_anatomy.py:197-200]().
2.  **Heading Anchor Validation**: Links using fragments (e.g., `[Title](#heading)`) are verified against generated GitHub-style slugs from the target file's headers [tests/test_suite_anatomy.py:55-74]().
3.  **ArtifactRef Shape Enforcement**: The suite validates the `sources` declaration and `src` reference pattern used across the pipeline. It uses `expand_refs` to resolve compact references into `owner` and `artifact` pairs for downstream validation [tests/test_suite_anatomy.py:110-129]().

### Data Flow: Reference Resolution
The following diagram illustrates how the test suite resolves internal data references during validation.

**Reference Resolution Logic**
```mermaid
graph TD
    subgraph ["Code Entity Space"]
        File["shipped_records()"]
        Sources["declared_sources()"]
        Expand["expand_refs()"]
        Pointer["resolve_json_pointer()"]
    end

    subgraph ["Natural Language Space"]
        MD["Markdown Fenced JSON"]
        JSONL["JSONL Line"]
    end

    MD --> File
    JSONL --> File
    File --> Sources
    Sources --> Expand
    Expand --> Pointer
    Pointer --> Result["Validated Artifact"]
```
*Sources: [tests/test_suite_anatomy.py:77-189]()*

---

## 2. Shipping Boundaries & Security

The `test_shipping_boundaries.py` script enforces strict isolation between the local development environment and the distributable skill set.

### Outbound Isolation
Network calls are strictly restricted. Only `provider_adapters.py` is permitted to contain provider URLs. The test `test_shipped_tree_contains_only_declared_provider_urls` maintains an explicit allowlist of URLs for specific files [tests/test_shipping_boundaries.py:14-39]().

| File Path | Allowed Provider Domains |
| :--- | :--- |
| `provider_adapters.py` | OpenAI, Volcengine (Ark), MiniMax |
| `seedance.md` | Volcengine |
| `gpt-image-2.md` | OpenAI |
| `minimax-music.md` | MiniMax |

### Credential & Path Scrubbing
To prevent the accidental shipping of maintainer secrets or local environment details, the suite performs:
- **Forbidden Term Scanning**: Scans all text files for terms like `mongodb`, `private corpus`, or `projecttoken` [tests/test_shipping_boundaries.py:162-170]().
- **Maintainer Privacy**: Ensures that `maintainers/evals/` and `tests/local-terms.txt` are excluded from the git-tracked files [tests/test_shipping_boundaries.py:113-121]().
- **Absolute Path Banning**: Rejects any code or configuration containing absolute filesystem paths, ensuring portability across Windows and POSIX systems.

### Python Consistency
The suite enforces a minimum Python version (3.9) across all scripts. `dashboard_server.py` and other entry points explicitly check `sys.version_info` against `MINIMUM_PYTHON` to provide clean error messages to creators [skills/short-drama/scripts/dashboard_server.py:37-43]().

---

## 3. CI Workflow & Platform Portability

The repository uses GitHub Actions to validate code across different operating systems and Python versions.

### Workflow Configuration
The `ci.yml` workflow runs on every push to `main` and all pull requests [ .github/workflows/ci.yml:3-7]().

**CI Job Matrix:**
- **Linux Tests**: Executes the full `unittest` suite on Python 3.9, 3.10, and 3.14 [ .github/workflows/ci.yml:23-24]().
- **Windows Portability**: Proves the dashboard and project tools against Windows-specific file semantics (CRLF, reparse points, and file locking) [ .github/workflows/ci.yml:56-80]().
- **Browser Regressions**: Uses Playwright to test the `app.js` frontend against the `dashboard_server.py` backend [ .github/workflows/ci.yml:36-54]().
- **Lint & Types**: Pins `ruff` (0.15.11) and `mypy` (2.3.0) to ensure static analysis remains deterministic [ .github/workflows/ci.yml:86-110]().

### Shipping Boundary Enforcement Diagram
This diagram maps the security boundaries enforced during the CI process.

**Shipping Boundary Enforcement**
```mermaid
graph LR
    subgraph ["Internal Space (Maintainer)"]
        Private["local-terms.txt"]
        Evals["maintainers/evals/"]
    end

    subgraph ["Code Entity Space (Enforcement)"]
        TestBoundaries["test_shipping_boundaries.py"]
        CI["ci.yml"]
    end

    subgraph ["Public Space (Shipped Skills)"]
        Skills["skills/"]
        Examples["examples/"]
    end

    Private -- "Blocked by git-ls-files" --> TestBoundaries
    Evals -- "Blocked by git-ls-files" --> TestBoundaries
    TestBoundaries -- "Validates URLs" --> Skills
    CI -- "Checks Python Floor" --> Skills
```
*Sources: [tests/test_shipping_boundaries.py:56-68](), [ .github/workflows/ci.yml:18-34]()*

---

## 4. Diagnostic Catalogue

The test suite also serves as the source of truth for the diagnostic codes used by structural validators. For example, `voice_sheet_check.py` relies on codes defined in the anatomy of the `voice-record-sheet.jsonl.md` template [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:66-80]().

| Diagnostic Code | Severity | Meaning |
| :--- | :--- | :--- |
| `VOICE_LINE_TEXT_DIVERGED` | `structural_invariant` | `line_text` does not match the screenplay source bytes. |
| `VOICE_CHANNEL_DISAGREES` | `structural_invariant` | Audio channel (e.g., `VO`) contradicts the script block type. |
| `VOICE_SOURCE_UNRESOLVABLE` | `structural_invariant` | The `record_id` cannot be found in the screenplay index. |

*Sources: [skills/short-drama-write/assets/voice-record-sheet.jsonl.md:66-80]()*

---

# Page: Golden Project & Reference Fixtures

# Golden Project & Reference Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- examples/README.md
- examples/creator-first/README.md
- examples/excerpt-chain/README.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama/references/knowhow-index.md
- tests/test_golden_project.py
- tests/test_reference_integrity.py
- tests/test_shipping_boundaries.py
- tools/compact_refs.py

</details>



This page details the `examples/` directory, which serves as the ground-truth for both creative reference and automated regression testing. It covers the **Golden Project** (a high-density 8-episode structured dataset), the **Creator-First** entry point, and the **Excerpt Chain** fragments. It further explains how these fixtures are utilized by `test_golden_project.py` and `test_reference_integrity.py` to ensure the stability of the drama production pipeline.

## 1. Fixture Taxonomy

The repository maintains three distinct types of examples, each serving a different audience and technical requirement [examples/README.md:5-14]().

| Directory | Purpose | Scale / Content |
|---|---|---|
| `creator-first/` | The primary entry point for creators. Shows the minimal Markdown-only surface. | 1 Episode, 5 Markdown files, 0 JSON/JSONL [examples/creator-first/README.md:1-11](). |
| `excerpt-chain/` | Demonstrates the semantic "handoff" between skills using text fragments. | 1 Episode, 4 Markdown excerpts [examples/excerpt-chain/README.md:1-12](). |
| `golden-project/` | The regression suite for validators. Contains full structured data. | 8 Episodes, full production lifecycle data [examples/README.md:9-9](). |

### 1.1 The Golden Project
The `golden-project` is the authoritative regression dataset. It contains 8 episodes with varying shot counts (ranging from 3 to 6 shots per episode) [tests/test_golden_project.py:56-57](). It is used to verify:
* **Screenplay Indexing**: Structural mapping of scenes to dialogue and action.
* **Asset Continuity**: Identity anchors for characters and locations across episodes.
* **Storyboard Keyframes**: Compositional and lighting specs for every shot.
* **Motion Specs**: Timing and camera movement for video generation.

### 1.2 Creator-First & Excerpt Chain
The `creator-first` example follows the "Five Creator Documents" philosophy, providing a pure Markdown interface for `剧本.md`, `视觉设定.md`, `分镜.md`, `图片提示词.md`, and `视频提示词.md` [examples/creator-first/README.md:7-11](). 

The `excerpt-chain` demonstrates the **Production Dialect** (生产方言) used in real-world scripts and how it transitions into structured visual and motion specs [examples/excerpt-chain/README.md:16-21]().

Sources: [examples/README.md:1-14](), [examples/creator-first/README.md:1-13](), [examples/excerpt-chain/README.md:1-21](), [tests/test_golden_project.py:56-57]().

---

## 2. Reference Integrity & Resolution

The codebase uses a "Compact Reference" system to link artifacts across the pipeline. A reference identifies its upstream via an `owner` and `artifact` pair [tests/test_golden_project.py:123-125]().

### 2.1 Compact vs. Expanded Forms
The system supports two reference shapes, managed by `tools/compact_refs.py` [tools/compact_refs.py:1-12]():

* **Expanded Form**: Explicitly states `owner` and `artifact` in every record.
* **Compact Form**: Uses a `src` key that points to a `sources` header at the top of the file.

### 2.2 Data Flow: Reference Resolution
The following diagram illustrates how `test_reference_integrity.py` and `tools/compact_refs.py` resolve these pointers to ensure that semantic links (like `field` or `source_step_pointer`) actually exist in the target files [tests/test_reference_integrity.py:1-18]().

**Reference Resolution Logic**
```mermaid
graph TD
    subgraph "File Input"
        A[".json / .jsonl Artifact"] --> B["load_sources()"]
    end

    subgraph "Resolution Logic (tools/compact_refs.py)"
        B --> C{"Has 'src' key?"}
        C -- "Yes (Compact)" --> D["Lookup in 'sources' header"]
        C -- "No (Expanded)" --> E["Use 'owner' + 'artifact'"]
        D --> F["ResolvedRef Object"]
        E --> F
    end

    subgraph "Validation (test_reference_integrity.py)"
        F --> G["identity_key() Search"]
        G --> H["pointer_resolves() Check"]
        H --> I{"Valid Pointer?"}
        I -- "No" --> J["Report Dangling Reference"]
    end
```
Sources: [tools/compact_refs.py:65-139](), [tests/test_reference_integrity.py:30-166](), [tests/test_golden_project.py:165-185]().

---

## 3. Automated Regression Testing

Two primary test modules use the Golden Project to prevent regression in the skill suite.

### 3.1 `test_golden_project.py`
This module dynamically loads the script suite (`project_tool`, `asset_check`, `storyboard_check`, etc.) and runs them against the `golden-project` directory [tests/test_golden_project.py:31-53](). It enforces:
* **Sensitivity Scrubbing**: Ensures no PII or local paths (e.g., `/Users/`, `mongodb://`) exist in the fixtures [tests/test_golden_project.py:78-98]().
* **Digest Removal**: Verifies that retired manual hash keys (like `content_sha256`) are no longer present, as lifecycle state is now tool-maintained [tests/test_golden_project.py:104-118]().

### 3.2 `test_reference_integrity.py`
This module performs deep semantic validation of JSON pointers [tests/test_reference_integrity.py:149-166](). It ensures that:
* `field` keys point to existing keys in the target record [tests/test_reference_integrity.py:3-7]().
* `source_step_pointer` links to a valid causal step [tests/test_reference_integrity.py:5-6]().
* `motion_field` and `projected_fields` resolve against the referenced artifact [tests/test_reference_integrity.py:32-33]().

**Reference Validation Flow**
```mermaid
sequenceDiagram
    participant T as test_reference_integrity.py
    participant G as Golden Project Artifacts
    participant R as resolve_reference()
    
    T->>G: iter_pointer_claims(path)
    G-->>T: (location, target_artifact, record_id, pointer)
    T->>R: resolve_reference(ref, sources)
    R-->>T: Resolved Artifact Path
    T->>T: record_by_id(records, record_id)
    T->>T: pointer_resolves(document, pointer)
    Note over T: If False, raises AssertionError
```
Sources: [tests/test_golden_project.py:1-53](), [tests/test_reference_integrity.py:1-170]().

---

## 4. Visual Lexicon & Rule Fixtures

The fixtures also include specialized reference documents that define the "Look Development" and "Shot Grammar" for the project.

### 4.1 Comic Keyframe Lexicon
The `comic-keyframe-lexicon.md` provides a shared visual language for 2D/Comic-style projects [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:1-21](). It organizes prompts into three layers:
1. **Scene/Subject Facts**: Who, where, and the boundary moment [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:43-44]().
2. **Visual Projection**: Style bases (e.g., Cel-shaded, Ink-wash, Retro HK Comic) [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:56-66]().
3. **Readability Constraints**: Ensuring focus points are not obscured by atmospheric effects [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:47-48]().

### 4.2 Rule Hierarchy
All fixtures are governed by the `knowhow-index.md`, which defines the authority of each skill and the priority of rules [skills/short-drama/references/knowhow-index.md:1-6]().

| Level | Meaning | Authority |
|---|---|---|
| `structural_invariant` | Deterministic IDs, arithmetic, or reference links. | Blocked by Validators [skills/short-drama/references/knowhow-index.md:68-68](). |
| `reviewed_invariant` | Semantic obligations requiring human judgment. | Reviewer [skills/short-drama/references/knowhow-index.md:69-69](). |
| `craft_default` | Generally helpful practices. | Creator can override [skills/short-drama/references/knowhow-index.md:70-70](). |
| `taste_option` | Purely expressive choices. | Cannot block delivery [skills/short-drama/references/knowhow-index.md:71-71](). |

Sources: [skills/short-drama-storyboard/references/comic-keyframe-lexicon.md:1-68](), [skills/short-drama/references/knowhow-index.md:1-85]().

---

# Page: Maintainer Guide

# Maintainer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CHANGELOG.md
- CONTRIBUTING.md
- README.md
- README_EN.md
- examples/README.md
- maintainers/skills/short-drama-knowhow/SKILL.md
- maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md
- maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama/SKILL.md
- skills/short-drama/references/knowhow-index.md
- tests/test_shipping_boundaries.py

</details>



This guide details the internal systems and protocols used by maintainers of the `drama-skills` repository to evolve the codebase, manage the knowledge promotion pipeline, and ensure the safety and quality of releases. Unlike the public skills, the maintainer subsystem is designed for qualitative research, de-identification of production data, and rigorous validation before any new "know-how" is promoted to the public reference set.

## Maintainer Subsystem Overview

The maintainer workflow is governed by the `short-drama-knowhow` skill, which is kept separate from the public `skills/` directory to prevent accidental exposure of private research tools or production data.

### The Maintainer Skill
The `short-drama-knowhow` skill [maintainers/skills/short-drama-knowhow/SKILL.md:1-5]() is the primary interface for:
*   **Qualitative Learning**: Analyzing full project chains (brief → script → prompts → reviews) to extract transferable knowledge [maintainers/skills/short-drama-knowhow/SKILL.md:46-51]().
*   **De-identification**: Stripping source-specific identifiers and wording to create anonymous public candidates [maintainers/skills/short-drama-knowhow/SKILL.md:74-78]().
*   **Lifecycle Governance**: Managing the promotion, narrowing, or retirement of rules based on evidence [maintainers/skills/short-drama-knowhow/SKILL.md:97-101]().

### Security & Privacy Boundaries
Maintainers must enforce strict isolation between private source material and public contributions:
*   **Local Terms Scanning**: The `test_shipping_boundaries.py` script checks for private vocabulary leaks using an external `local-terms.txt` file [tests/test_shipping_boundaries.py:106-109]().
*   **Fail-Closed Releases**: A protected release gate (`DRAMA_REQUIRE_PRIVATE_RELEASE_GATE`) must be active during final CI checks to ensure no maintainer-specific artifacts are included [CONTRIBUTING.md:24-33]().
*   **Ignored Workspaces**: Research data and blind-eval results are stored in `.omx/evals/` or `maintainers/evals/`, both of which are globally ignored by Git [.gitignore:6-13]().

Sources: [maintainers/skills/short-drama-knowhow/SKILL.md:1-116](), [tests/test_shipping_boundaries.py:1-183](), [CONTRIBUTING.md:24-55](), [.gitignore:1-21]()

---

## Know-How Learning & Promotion Pipeline

The core of maintainer work is the 11-step pipeline that converts raw production observations into structured, public-facing skills and references.

### Knowledge Entity Space
The following diagram bridges the qualitative research process to the code entities and schemas used in the maintainer workspace.

**Knowledge Promotion Flow**
```mermaid
graph TD
    subgraph "Private Research Space (.omx/evals/)"
        A["Source Project Chain"] -- "定性通读" --> B["Observation Card"]
        B -- "因果推断" --> C["Decision Card"]
        C -- "题材/机制对齐" --> D["Coverage Matrix"]
    end

    subgraph "Staging & Validation"
        D -- "De-identification & De-copy" --> E["Public Proposal"]
        E -- "Blind Forward Eval" --> F["Fresh Agent Verdict"]
        F -- "Independent Review" --> G["Maintainer Approval"]
    end

    subgraph "Public Skill Space (skills/)"
        G -- "Promotion" --> H["SKILL.md & references/"]
        H -- "Register ID" --> I["knowhow-index.md"]
    end

    style A stroke-dasharray: 5 5
    style B fill:none
    style C fill:none
    style E stroke-width:2px
```
Sources: [maintainers/skills/short-drama-knowhow/SKILL.md:30-102](), [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:34-193](), [skills/short-drama/references/knowhow-index.md:1-85]()

### Key Pipeline Stages
1.  **Observation & Decision Cards**: Maintainers record findings using YAML schemas that distinguish between direct text observations (`observation_card`) and the resulting heuristics (`decision_card`) [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:34-193]().
2.  **Coverage Matrix**: Knowledge is mapped across two axes: **Genre/Promise** (e.g., "Face-slapping") and **Mechanism** (e.g., "Information Reveal") [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:60-65]().
3.  **Fresh-Agent Blind Forward Eval**: A "fresh" agent, with no access to the private source, attempts a task using the new candidate rule. If the output shows no improvement or becomes "templated," the rule is rejected [maintainers/skills/short-drama-knowhow/SKILL.md:86-90]().
4.  **Promotion Ledger**: Every change to public rules is logged in a ledger, binding the public diff to anonymous evidence and rollback targets [maintainers/skills/short-drama-knowhow/SKILL.md:111-112]().

For a detailed walkthrough of the 11-step process, see [Know-How Learning & Promotion Pipeline](#7.2).

Sources: [maintainers/skills/short-drama-knowhow/SKILL.md:30-102](), [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:1-250]()

---

## Contributing & Release Process

Maintaining the `drama-skills` repository requires adhering to the "Knowledge-First" principle and strict versioning standards.

### Rule Classification
All new rules must be categorized into one of four levels, which dictates their enforcement in the codebase [skills/short-drama/references/knowhow-index.md:64-72]():

| Level | Meaning | Enforcement |
| :--- | :--- | :--- |
| `structural_invariant` | Deterministic ID, reference, or arithmetic rules. | **Blocked by Validators** |
| `reviewed_invariant` | Semantic obligations requiring evidence. | **Blocked by Reviewer** |
| `craft_default` | Generally helpful practices. | **Creator can Override** |
| `taste_option` | Creative expression choices. | **Informational Only** |

### Release Gate & CI
The release process is protected by a multi-stage validation suite:
*   **Unit Tests & Ruff**: Standard linting and logic checks [CONTRIBUTING.md:57-62]().
*   **Python Floor Testing**: All scripts must remain compatible with the `MINIMUM_PYTHON` version (3.9+) [CONTRIBUTING.md:64-75]().
*   **Workflow Evaluation**: A full production run is simulated to detect "friction" that unit tests might miss [CONTRIBUTING.md:78-92]().
*   **CHANGELOG.md**: Follows [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) format. Any change to `structural_invariant` or `reviewed_invariant` rules must be marked as `Changed` as they may block existing projects [CHANGELOG.md:6-12]().

For full contribution requirements and commit conventions, see [Contributing & Release Process](#7.1).

Sources: [skills/short-drama/references/knowhow-index.md:64-72](), [CONTRIBUTING.md:1-107](), [CHANGELOG.md:1-13]()

---

## Maintenance Tooling

The following table maps maintenance tasks to their corresponding code entities.

| Task | Code Entity / Script |
| :--- | :--- |
| **Privacy Audit** | `tests/test_shipping_boundaries.py` [tests/test_shipping_boundaries.py:112-183]() |
| **Knowledge Indexing** | `skills/short-drama/references/knowhow-index.md` [skills/short-drama/references/knowhow-index.md:1-85]() |
| **Workflow Eval** | `tests/test_workflow_evaluation.py` [CONTRIBUTING.md:82-84]() |
| **Project Management** | `skills/short-drama/scripts/project_tool.py` [CHANGELOG.md:24-40]() |

Sources: [tests/test_shipping_boundaries.py:112-183](), [skills/short-drama/references/knowhow-index.md:1-85](), [CONTRIBUTING.md:82-84](), [CHANGELOG.md:24-40]()

---

# Page: Contributing & Release Process

# Contributing & Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- CONTRIBUTING.md
- README.md
- README_EN.md
- maintainers/skills/short-drama-knowhow/SKILL.md
- maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md
- maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md
- skills/short-drama/SKILL.md

</details>



This page defines the protocols for maintaining and evolving the `drama-skills` repository. It covers the core principles of knowledge-first development, the rule classification system, the ownership model, and the technical requirements for releases and testing.

## Core Philosophy: Knowledge-First Principle

The repository follows a **"Knowledge and Practice First"** principle [CONTRIBUTING.md:3-5](). Capabilities are primarily expressed through `SKILL.md` workflows and `references/` documentation. Scripts are reserved for deterministic tasks such as stable indexing, structural validation, and manifest generation [CONTRIBUTING.md:3-5]().

### Rule Classification System
All creative specifications and constraints must be categorized into one of four levels. This prevents arbitrary quality thresholds (like fixed word counts or ratios) from blocking production [CONTRIBUTING.md:11-14]().

| Classification | Definition | Release Impact |
| :--- | :--- | :--- |
| `structural_invariant` | Hard structural requirements (e.g., ID formats, file links). | `Changed` (May block existing products) |
| `reviewed_invariant` | Content requirements validated by human/agent review. | `Changed` (May block existing products) |
| `craft_default` | Best-practice defaults that creators can override. | `Added` (Opt-in) |
| `taste_option` | Subjective stylistic choices. | `Added` (Opt-in) |

*Sources: [CONTRIBUTING.md:11-14](), [CHANGELOG.md:6-9]()*

---

## The Know-How Promotion Pipeline

To protect privacy and intellectual property, knowledge derived from private production environments must pass through a multi-stage de-identification and validation pipeline before being added to the public repository.

### Pipeline Stages
1.  **Observation & Decision Cards**: Private qualitative analysis of production chains (Brief → Script → Assets → Prompts → Media) [maintainers/skills/short-drama-knowhow/SKILL.md:44-58]().
2.  **Coverage Matrix**: Mapping themes/promises against dramatic mechanisms (e.g., "Information Gap" in "Urban Drama") [maintainers/skills/short-drama-knowhow/SKILL.md:60-65]().
3.  **De-identification & De-copying**: Abstracting specific names, plots, and phrasing into transferable mechanisms [maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md:46-60]().
4.  **Fresh-Agent Blind Forward Eval**: Testing if an agent who has never seen the source material can achieve better results using only the proposed public reference [maintainers/skills/short-drama-knowhow/SKILL.md:86-90]().
5.  **Independent Review**: A maintainer who did not author the proposal must approve the evidence and safety boundaries [maintainers/skills/short-drama-knowhow/SKILL.md:92-95]().

### Natural Language to Code Entity Mapping (Promotion)

The following diagram illustrates how abstract creative observations are transformed into concrete code and documentation entities within the repository.

**Diagram: Knowledge Promotion Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Private)"
        A["Private Production Chain"] -- "Qualitative Analysis" --> B["Observation Card"]
        B -- "Abstraction" --> C["Decision Card"]
    end

    subgraph "Code Entity Space (Public)"
        D["SKILL.md (Workflow)"]
        E["references/*.md (Know-how)"]
        F["scripts/*_check.py (Validator)"]
        G["examples/ (Synthetic Fixtures)"]
    end

    C -- "De-copy & Synthesis" --> H["Proposal Package"]
    H -- "Blind Eval Pass" --> I["Independent Reviewer"]
    I -- "Promotion" --> D
    I -- "Promotion" --> E
    I -- "Promotion" --> F
    I -- "Promotion" --> G
```
*Sources: [maintainers/skills/short-drama-knowhow/SKILL.md:31-101](), [maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md:61-74]()*

---

## Release Requirements & Gates

Every release must satisfy deterministic technical checks and a qualitative workflow evaluation.

### 1. Technical Test Suite
Contributors must run the following suite before submitting changes:
*   **Unittest**: Executes `python3 -m unittest discover -s tests -v` to verify structural integrity [CONTRIBUTING.md:59-60]().
*   **Ruff**: Performs linting via `ruff check --no-cache .` [CONTRIBUTING.md:61]().
*   **Python Floor Testing**: The codebase supports **Python 3.9+** [README.md:7](). All scripts must be tested against this floor version using a clean virtual environment [CONTRIBUTING.md:64-73]().

### 2. Protected Release Gate
For maintainers, a specific "Private Release Gate" prevents the accidental leak of internal terms or identifiers. This requires a local `release-terms.txt` file located outside the repository [CONTRIBUTING.md:24-33]().

### 3. Workflow Evaluation
Release candidates must pass `tests.test_workflow_evaluation` to ensure no regressions in the end-to-end flow [CONTRIBUTING.md:78-84](). Additionally, manual "friction tests" on a fixed git commit are required to ensure the documentation matches the script behavior [CONTRIBUTING.md:86-92]().

### 4. Commit & Changelog Conventions
*   **Changelog**: Follows [Keep a Changelog](https://keepachangelog.com/) format. Changes are grouped by the six standard categories: `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, and `Security` [CHANGELOG.md:3-12]().
*   **Atomic Commits**: One PR per focus area; `SKILL.md` and its `references/` must be updated together [CONTRIBUTING.md:105-107]().

---

## Development Workflow & Boundaries

The repository enforces strict boundaries between skills and between the repository and external providers.

### Skill Isolation
Each directory in `skills/` is an independent installation unit [README.md:62-64](). Changes to one skill should not leak into another's directory unless it is a shared utility [CONTRIBUTING.md:76-77]().

### Source Boundary Rules
*   **No Private Data**: The repository must not contain non-public project content, internal URLs, or provider credentials [CONTRIBUTING.md:17-18]().
*   **Synthetic Examples**: All examples in `examples/` must be synthetically rewritten to avoid IP leakage [CONTRIBUTING.md:18]().
*   **Adapter Isolation**: Outbound network calls are strictly limited to `provider_adapters.py`. All other skills are provider-neutral [README.md:40-42]().

**Diagram: Implementation Boundaries**
```mermaid
graph LR
    subgraph "Skill Directory (e.g., short-drama-write)"
        A["SKILL.md"]
        B["scripts/*.py"]
        C["references/*.md"]
    end

    subgraph "External Boundary"
        D["provider_adapters.py"]
        E["External AI API"]
    end

    subgraph "Test Environment"
        F["tests/"]
        G["examples/ (Synthetic)"]
    end

    A --> B
    B -- "Strict Contract" --> D
    D --> E
    F -- "Validates" --> B
    G -- "Input Fixture" --> F
```
*Sources: [README.md:29-42](), [CONTRIBUTING.md:17-18](), [SKILL.md:93-95]()*

---
**Sources:**
*   [CONTRIBUTING.md:1-107]()
*   [CHANGELOG.md:1-115]()
*   [README.md:1-187]()
*   [maintainers/skills/short-drama-knowhow/SKILL.md:1-116]()
*   [maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md:1-102]()
*   [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:1-213]()
*   [skills/short-drama/SKILL.md:1-112]()

---

# Page: Know-How Learning & Promotion Pipeline

# Know-How Learning & Promotion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CONTRIBUTING.md
- examples/README.md
- maintainers/skills/short-drama-knowhow/SKILL.md
- maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md
- maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama/references/knowhow-index.md
- tests/test_shipping_boundaries.py

</details>



The `short-drama-knowhow` skill is a maintainer-exclusive subsystem designed for the qualitative study, validation, and lifecycle management of short-drama creative and production knowledge. It facilitates the transition of private, project-specific observations into de-identified, public reference materials (rules, rubrics, and fixtures) through a rigorous 11-step pipeline.

## Pipeline Overview

The pipeline operates on the principle of "Knowledge and Craft First," ensuring that any new rule or heuristic added to the public `skills/` directory is derived from complete project chains rather than isolated snippets or frequency-based statistics.

### The 11-Step Learning Flow

The process follows a strict sequence to prevent private data leakage and ensure the validity of new know-how:

1.  **Establish Read-Only Authorization**: Define the scope of accessible private text and set up an isolated workspace [maintainers/skills/short-drama-knowhow/SKILL.md:32-36]().
2.  **Sample by Coverage Gap**: Select samples based on genre, audience promise, and production form gaps in the current matrix, rather than popularity [maintainers/skills/short-drama-knowhow/SKILL.md:37-43]().
3.  **Qualitative Reading of Full Chains**: Trace a single creative intent from the adaptation brief down to the video prompt and review logs [maintainers/skills/short-drama-knowhow/SKILL.md:44-52]().
4.  **Write Private Observation/Decision Cards**: Document specific findings and potential heuristics in the isolated workspace [maintainers/skills/short-drama-knowhow/SKILL.md:54-59]().
5.  **Build Coverage Matrix**: Map findings to a "Genre × Mechanism" grid to identify supporting evidence and counterexamples [maintainers/skills/short-drama-knowhow/SKILL.md:60-66]().
6.  **Compress via Counterexamples**: Refine heuristics by actively looking for failures and alternative explanations [maintainers/skills/short-drama-knowhow/SKILL.md:67-72]().
7.  **De-identification & De-copying**: Abstract all identifiers, specific wording, and unique plot combinations into generalized mechanisms [maintainers/skills/short-drama-knowhow/SKILL.md:74-78]().
8.  **Form Public Proposals**: Create a package containing the reference change, review rubric, and a synthetic fixture [maintainers/skills/short-drama-knowhow/SKILL.md:80-85]().
9.  **Fresh-Agent Blind Forward Eval**: A "clean" agent uses the new proposal to complete a task, proving utility without access to the original source [maintainers/skills/short-drama-knowhow/SKILL.md:86-91]().
10. **Independent Reviewer Handoff**: A human or agent reviewer who did not participate in the extraction audits the proposal for leakage and quality [maintainers/skills/short-drama-knowhow/SKILL.md:92-96]().
11. **Promotion/Retire**: The maintainer commits the change to the public repository or retires the candidate based on the audit [maintainers/skills/short-drama-knowhow/SKILL.md:97-102]().

**Sources:**
- [maintainers/skills/short-drama-knowhow/SKILL.md:31-102]()
- [maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md:76-91]()

---

## Data Entities & Schemas

Knowledge is structured into two primary card types during the learning phase. These cards are stored in isolated maintainer directories and are never committed to the public tree.

### Observation Card
Records direct evidence from a project chain. It distinguishes between the role of the text (e.g., `creative_source` vs `revision_request`) and the nature of the observation (`input_reference` vs `generated_result`) [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:34-73]().

### Decision Card
Captures the logic for turning an observation into a transferable heuristic. It includes the `applies_when` conditions and `fails_or_changes_when` warning signals [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:159-193]().

### Coverage Matrix
A qualitative grid used to track the maturity of the knowledge base.

| Axis | Description |
| :--- | :--- |
| **Genre Axes** | Audience promise, emotional contract, and surface genre (e.g., Revenge, Sweet Pet) [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:49-52](). |
| **Mechanism Axes** | Narrative devices like "Expectation Setup," "Information Release," or "Cliffhanger Pull" [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:61-65](). |
| **Production Axes** | Visual style, camera intent, and prompt-specific roles (Identity, Geography, Action) [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:53-57](). |

**Sources:**
- [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:1-193]()

---

## Technical Flow: Private to Public Transition

The following diagram illustrates the transition from Natural Language Space (creative intent) to the Code/Reference Space (structured rules) while maintaining the shipping boundary.

### Know-How Promotion Logic
```mermaid
graph TD
    subgraph "Private Source Space (Isolated)"
        A["Private Project Chain (Markdown/JSON)"] --> B["Qualitative Reading"]
        B --> C["Observation Card (YAML)"]
        C --> D["Decision Card (YAML)"]
    end

    subgraph "Promotion Boundary (De-identification)"
        D --> E["De-copy & Abstract"]
        E --> F["Synthetic Fixture Creation"]
        F --> G["Public Proposal Bundle"]
    end

    subgraph "Validation Space"
        G --> H["Fresh-Agent Blind Eval"]
        H --> I["Independent Reviewer"]
    end

    subgraph "Public Code Space (Git Tracked)"
        I -- "Verdict: PROCEED" --> J["skills/short-drama/references/"]
        J --> K["knowhow-index.md"]
        J --> L["stage-contract.md"]
        I -- "Verdict: REJECT" --> M["Retire/Rollback Ledger"]
    end

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
**Sources:**
- [maintainers/skills/short-drama-knowhow/SKILL.md:74-102]()
- [maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md:46-74]()

---

## Security & Privacy Enforcement

### Shipping Boundaries
The repository uses `tests/test_shipping_boundaries.py` to ensure that no private terms, internal URLs, or maintainer-only artifacts leak into the public distribution.

*   **Private Terms Scanning**: The `test_shipping_tree_has_no_private_source_or_provider_task_vocabulary` function checks for hardcoded internal strings [tests/test_shipping_boundaries.py:157-183]().
*   **Maintainer Isolation**: Maintainer-specific source vocabulary and evaluation results are kept in `maintainers/evals/` and `tests/local-terms.txt`, both of which are strictly ignored by Git [tests/test_shipping_boundaries.py:113-122](), [.gitignore:7-13]().
*   **Protected Release Gate**: A special environment variable `DRAMA_REQUIRE_PRIVATE_RELEASE_GATE` must be enabled to run the full privacy suite during release [CONTRIBUTING.md:24-33]().

### Rule Classification & Conflict Resolution
Every promoted rule must be classified into one of four levels in `knowhow-index.md` [skills/short-drama/references/knowhow-index.md:64-72]():

1.  `structural_invariant`: Deterministic (e.g., ID format, arithmetic).
2.  `reviewed_invariant`: Semantic obligations (requires reviewer).
3.  `craft_default`: Recommended practice (overridable by creator).
4.  `taste_option`: Stylistic choice (cannot block delivery).

**Sources:**
- [tests/test_shipping_boundaries.py:1-183]()
- [CONTRIBUTING.md:24-56]()
- [skills/short-drama/references/knowhow-index.md:1-85]()

---

## Promotion Ledger & Maintenance

The `promotion-ledger.md` serves as the public record of changes. It links synthetic inputs and anonymous outputs to verify that a rule is functioning as intended without revealing the source material [maintainers/skills/short-drama-knowhow/SKILL.md:111-112]().

### Lifecycle Management Diagram
```mermaid
sequenceDiagram
    participant M as Maintainer Agent
    participant S as Staging (Isolated)
    participant V as Validator (Blind Eval)
    participant R as Independent Reviewer
    participant P as Public Registry (Git)

    M->>S: Create Proposal (Ref + Rubric + Fixture)
    S->>V: Trigger blind_forward_eval.md
    V-->>S: Evaluation Result (Gain/Side Effects)
    S->>R: Hand off Proposal + Eval Result
    R->>R: Check De-identification (synthesis-and-promotion.md)
    alt Approved
        R->>P: Promote to knowhow-index.md
        P->>P: Update CHANGELOG.md [Unreleased]
    else Rejected
        R->>S: Return to Synthesis (Reason)
    end
```

**Sources:**
- [maintainers/skills/short-drama-knowhow/SKILL.md:86-102]()
- [maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md:92-102]()
- [CONTRIBUTING.md:93-102]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .gitignore
- CHANGELOG.md
- README.md
- README_EN.md
- docs/comic-drama-workflow.md
- evaluations/README.md
- evaluations/content-quality-config.json
- evaluations/content-quality-judge-prompt.md
- evaluations/content_quality_gate.py
- examples/README.md
- skills/short-drama-assets/SKILL.md
- skills/short-drama-assets/scripts/asset_check.py
- skills/short-drama-image-prompts/SKILL.md
- skills/short-drama-image-prompts/scripts/image_prompt_check.py
- skills/short-drama-produce/SKILL.md
- skills/short-drama-produce/references/adapter-contract.md
- skills/short-drama-produce/scripts/production_tool.py
- skills/short-drama-produce/scripts/provider_adapters.py
- skills/short-drama-review/scripts/review_check.py
- skills/short-drama-storyboard/SKILL.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama-video-prompts/SKILL.md
- skills/short-drama-video-prompts/references/review-and-fixtures.md
- skills/short-drama-video-prompts/scripts/motion_timing_check.py
- skills/short-drama-write/SKILL.md
- skills/short-drama-write/assets/voice-record-sheet.jsonl.md
- skills/short-drama/SKILL.md
- skills/short-drama/assets/dashboard/app.js
- skills/short-drama/assets/dashboard/index.html
- skills/short-drama/assets/dashboard/styles.css
- skills/short-drama/references/creator-documents.md
- skills/short-drama/references/knowhow-index.md
- skills/short-drama/references/runtime-preflight.md
- skills/short-drama/scripts/creator_markdown_check.py
- skills/short-drama/scripts/dashboard_server.py
- skills/short-drama/scripts/project_tool.py
- tests/test_confirmed_production.py
- tests/test_content_quality_gate.py
- tests/test_creator_first_golden.py
- tests/test_dashboard_server.py
- tests/test_provider_adapters.py
- tests/test_shipping_boundaries.py
- tests/test_simple_lifecycle.py
- tests/test_structural_validators.py
- tests/test_suite_anatomy.py

</details>



This glossary provides technical definitions and code pointers for terms, abbreviations, and concepts specific to the `drama-skills` codebase. It serves as a reference for onboarding engineers to understand the mapping between the domain language of short-drama production and the underlying implementation.

## 1. Core Concepts & Workflow Terms

### Creator-First
A philosophy and project structure introduced in `v0.6.0` that prioritizes five canonical Markdown files as the source of truth, replacing the previous JSON-heavy structured pipeline.
*   **Implementation**: Controlled by `project_tool.py` and visualized in the Dashboard.
*   **Sources**: [CHANGELOG.md:189-194](), [README.md:15-18]()

### The Five Creator Documents
The canonical Markdown files that represent the complete state of an episode.
1.  **剧本.md** (`Screenplay`): Performable dialogue and scenes.
2.  **视觉设定.md** (`Visual Assets`): Characters, locations, and props.
3.  **分镜.md** (`Storyboard`): Shot definitions and frozen keyframes.
4.  **图片提示词.md** (`Image Prompts`): Stable prompt entries for assets.
5.  **视频提示词.md** (`Video Prompts`): Motion specs and music intentions.
*   **Sources**: [skills/short-drama/scripts/project_tool.py:43-49](), [tests/test_creator_first_golden.py:19-25]()

### Continuity Lock (跨镜一致性锁)
A structural invariant used to freeze specific visual facts (colors, materials) across different shots and prompts.
*   **Prefix**: `LOCK-`
*   **Implementation**: Verified by `creator_markdown_check.py`.
*   **Sources**: [CHANGELOG.md:67-74](), [skills/short-drama-storyboard/SKILL.md:43-43]()

### Stage Contract
A set of rules defining the boundaries, inputs, and outputs of each creative stage.
*   **Sources**: [skills/short-drama-write/SKILL.md:57-57](), [skills/short-drama-assets/SKILL.md:58-58]() (Note: file references within the skill directories).

---

## 2. ID Prefixes & Reference System

The system uses a strict ID prefixing convention to ensure traceability across the five documents.

| Prefix | Entity Type | Defined In | Referenced By |
| :--- | :--- | :--- | :--- |
| `EP-` | Episode | `short-drama.json` | All files |
| `SC-` | Scene | `剧本.md` | `分镜.md` |
| `CHAR-` | Character | `视觉设定.md` | `图片提示词.md`, `分镜.md` |
| `LOC-` | Location | `视觉设定.md` | `图片提示词.md`, `分镜.md` |
| `PROP-` | Prop | `视觉设定.md` | `图片提示词.md`, `分镜.md` |
| `IMG-` | Image Prompt Entry | `图片提示词.md` | `分镜.md`, `production_tool.py` |
| `SHOT-` | Storyboard Shot | `分镜.md` | `视频提示词.md` |
| `MOTION-` | Video Prompt Entry | `视频提示词.md` | `production_tool.py` |
| `REF-` | Input Reference Image | User Input / Production | `分镜.md`, `视频提示词.md` |

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between the creative terminology used by producers and the specific code entities that manage them.

**Diagram: Creative Space to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Creative Space (Markdown)"
        A["剧本 (Screenplay)"] -- "SC-ID" --> B["分镜 (Storyboard)"]
        C["视觉设定 (Assets)"] -- "CHAR/LOC/PROP-ID" --> D["图片提示词 (Image Prompts)"]
        B -- "SHOT-ID" --> E["视频提示词 (Video Prompts)"]
    end

    subgraph "Code Entity Space (Python/JS)"
        F["project_tool.py"] -- "manages" --> G["short-drama.json"]
        H["screenplay_index.py"] -- "indexes" --> A
        I["creator_markdown_check.py"] -- "validates links" --> A
        I -- "validates links" --> B
        I -- "validates links" --> C
        I -- "validates links" --> D
        I -- "validates links" --> E
        J["production_tool.py"] -- "consumes" --> D
        J -- "consumes" --> E
        K["app.js (Dashboard)"] -- "renders" --> G
    end

    A -.-> H
    D -.-> J
    E -.-> J
```
**Sources**: [skills/short-drama/scripts/project_tool.py:37-49](), [skills/short-drama-write/scripts/screenplay_index.py:1-5](), [skills/short-drama-produce/scripts/production_tool.py:15-20]()

---

## 3. Production & Media Logic

### Adapter Contract
A standardized interface for external media generation providers. It prevents the core logic from being coupled to specific APIs like OpenAI or MiniMax.
*   **Implementation**: `provider_adapters.py`
*   **Sources**: [skills/short-drama-produce/scripts/provider_adapters.py:1-10](), [skills/short-drama-produce/SKILL.md:89-92]()

### Production Gate (The 4-Step Process)
To prevent unintended API costs, every production task must pass through:
1.  **Prepare**: Generate a job JSON and preview.
2.  **Confirm**: User provides a `CONFIRM <ID> <code>` token.
3.  **Run**: Execute the adapter.
4.  **Audit**: Verify local files against the job record.
*   **Sources**: [skills/short-drama-produce/SKILL.md:32-40](), [skills/short-drama-produce/scripts/production_tool.py:1-10]()

### Frozen Keyframe (冻结关键帧)
A static image prompt representing the *start* of a video shot, used to ensure visual continuity before motion begins.
*   **Sources**: [skills/short-drama-storyboard/SKILL.md:10-10](), [skills/short-drama-storyboard/SKILL.md:32-32]()

---

## 4. Technical Infrastructure

### Project Layout
The standard directory structure enforced by `project_tool.py`.
*   **Inputs** (`输入/`): Immutable source materials.
*   **Episodes** (`剧集/`): Per-episode creative work.
*   **Bible** (`设定集/`): Project-wide visual and story rules.
*   **Sources**: [skills/short-drama/scripts/project_tool.py:71-79]()

### Dashboard Architecture
The local web interface for creators, built as a single-page application (SPA).

**Diagram: Dashboard Data Flow**
```mermaid
sequenceDiagram
    participant C as Creator (Browser)
    participant F as app.js (Frontend)
    participant B as dashboard_server.py (Backend)
    participant P as project_tool.py (Contract)
    participant FS as Filesystem (.md / .json)

    C->>F: Select Project
    F->>B: GET /api/projects
    B->>P: discover()
    P->>FS: Read short-drama.json
    B-->>F: Project List
    F->>B: GET /api/file?path=剧本.md
    B->>FS: Read File (with SHA-256 check)
    B-->>F: File Content + Version
    C->>F: Edit & Save
    F->>B: POST /api/file (Content + Old SHA)
    B->>FS: Atomic Write (if SHA matches)
```
**Sources**: [skills/short-drama/scripts/dashboard_server.py:1-28](), [tests/test_dashboard_server.py:79-90](), [skills/short-drama/scripts/project_tool.py:134-143]()

### Reference Implementation (ResolvedRef)
A common code block duplicated across validation scripts (e.g., `image_prompt_check.py`, `motion_timing_check.py`) to resolve upstream artifact references without creating a shared library dependency.
*   **Sources**: [skills/short-drama-image-prompts/scripts/image_prompt_check.py:18-38]()

---

## 5. Domain Jargon

| Term | Meaning | Code Pointer |
| :--- | :--- | :--- |
| **Face-slapping (打脸)** | A common short-drama trope involving a status reversal. | [README.md:80-80]() |
| **Look Development (Lookdev)** | The process of defining the visual style and "look" of the project. | [skills/short-drama-image-prompts/SKILL.md:58-58]() |
| **Production Sheet** | A combined prompt for multiple assets (e.g., character + props). | [skills/short-drama-image-prompts/SKILL.md:57-57]() |
| **V-O / O-S / SFX** | Script tags for Voice-Over, Off-Screen, and Sound Effects. | [skills/short-drama-write/SKILL.md:15-16]() |
| **Modality** | The type of media being generated (image, video, tts, music). | [skills/short-drama-produce/SKILL.md:86-87]() |

**Sources**:
- [CHANGELOG.md:1-120]()
- [README.md:1-187]()
- [skills/short-drama-write/SKILL.md:1-90]()
- [skills/short-drama-assets/SKILL.md:1-70]()
- [skills/short-drama-storyboard/SKILL.md:1-83]()
- [skills/short-drama-image-prompts/SKILL.md:1-70]()
- [skills/short-drama-video-prompts/SKILL.md:1-79]()
- [skills/short-drama-produce/SKILL.md:1-141]()
- [skills/short-drama/scripts/project_tool.py:1-224]()
- [skills/short-drama-image-prompts/scripts/image_prompt_check.py:1-200]()
- [tests/test_creator_first_golden.py:1-212]()
- [tests/test_dashboard_server.py:1-184]()