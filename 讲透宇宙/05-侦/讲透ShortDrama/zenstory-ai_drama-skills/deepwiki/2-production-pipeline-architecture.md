<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/drama-skills · page 2 Production Pipeline Architecture · fetched 2026-11-12 -->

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

