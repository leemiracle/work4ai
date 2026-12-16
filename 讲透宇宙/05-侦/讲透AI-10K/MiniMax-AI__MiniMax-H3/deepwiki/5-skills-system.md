<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-H3 · page 5 Skills System · fetched 2026-11-19 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-lock.json](skills-lock.json)
- [skills/README.md](skills/README.md)
- [skills/music-video-subtitle-generator/SKILL.cn.md](skills/music-video-subtitle-generator/SKILL.cn.md)
- [skills/music-video-subtitle-generator/meta.yaml](skills/music-video-subtitle-generator/meta.yaml)

</details>



The MiniMax-H3 Skills system is a framework designed to bridge the gap between raw multimodal model capabilities and production-ready creative workflows. It consists of structured prompt engineering templates and specialized style generators that allow Large Language Models (LLMs) to act as expert directors and prompt engineers for the H3-Omni-Transformer.

The system is distributed as a collection of installable skill modules that define persona behaviors, output schemas, and production steps [skills/README.md:1-10](). Each skill is defined by a `SKILL.md` (instructions) and a `meta.yaml` (metadata) [skills/music-video-subtitle-generator/meta.yaml:1-19]().

## Skill Installation and Management

Skills are managed via the `@vercel-labs/skills` CLI, which allows developers to install, list, and update specific prompt-writing capabilities directly into their agentic workflows [skills/README.md:11-22](). The repository tracks installed versions via a `skills-lock.json` file [skills-lock.json:1-11]().

| Action | Command |
| :--- | :--- |
| **List Available Skills** | `npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --list` |
| **Install All Skills** | `npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --skill '*'` |
| **Install Core Prompting** | `npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --skill h3-prompt-writing` |

**Sources:**
- [skills/README.md:11-22]()
- [skills-lock.json:1-11]()

## The Skills Architecture

The Skills system maps high-level "Natural Language" creative intent to specific "Code Entities" and model input structures required by the `MiniMaxH3Pipeline`.

### Creative Intent to Code Entity Mapping

This diagram illustrates how a user's abstract request is transformed by the Skills framework into the specific YAML and text structures consumed by the H3 inference API.

**Skill Transformation Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Creative Intent (e.g., 'Make a 3D short')"]
        StyleMeta["meta.yaml (Style Constraints)"]
    end

    subgraph "Skill Entity Space"
        SkillMD["SKILL.md (System Instructions)"]
        PromptWriting["h3-prompt-writing skill"]
        RefGuides["references/base-en.txt & ref-en.txt"]
    end

    subgraph "Code Entity Space (H3 Pipeline)"
        IntegratedDesc["integrated_multimodal_description"]
        Soundscape["overall_soundscape"]
        NonDiegetic["non_diegetic_music"]
        Pipeline["MiniMaxH3Pipeline"]
    end

    UserIntent --> SkillMD
    StyleMeta --> SkillMD
    SkillMD --> PromptWriting
    PromptWriting --> RefGuides
    RefGuides --> IntegratedDesc
    RefGuides --> Soundscape
    RefGuides --> NonDiegetic
    IntegratedDesc --> Pipeline
    Soundscape --> Pipeline
    NonDiegetic --> Pipeline
```

**Sources:**
- [skills/README.md:26-34]()
- [skills/music-video-subtitle-generator/SKILL.cn.md:143-163]()

## Core Prompt Engineering Skill

The foundational skill in the system is `h3-prompt-writing`. This skill transforms multimodal requests into the highly structured format required for H3's two primary pipeline partitions: the **Base Pipeline** (T2VA, I2VA, FL2VA, L2VA) and the **Reference Pipeline** (Ref2VA) [skills/README.md:30-34]().

It enforces a specific output schema containing:
*   **Integrated Multimodal Description:** Detailed visual and temporal instructions.
*   **Overall Soundscape:** Diegetic sound effects and environment audio.
*   **Non-diegetic Music:** Background music and emotional scoring.

For details, see [h3-prompt-writing: Core Prompt Engineering Skill](#5.1).

**Sources:**
- [skills/README.md:26-34]()

## Specialized Style Generator Skills

MiniMax-H3 includes eight specialized skills designed for specific production niches. These skills encapsulate end-to-end workflows, including shot planning, character consistency, and style-specific constraints [skills/README.md:3-8](). For example, the `music-video-subtitle-generator` includes a "Natural Stitching Protocol" to handle videos longer than the 15-second model limit by aligning shots to a `Master Audio` track [skills/music-video-subtitle-generator/SKILL.cn.md:171-189]().

### Style Catalog

| Skill Name | Primary Use Case | Key Features |
| :--- | :--- | :--- |
| **3D Animation Short** | Narrative storytelling | Character/Environment cards, shot planning [skills/README.md:45-53](). |
| **Minimalist Product Ad** | E-commerce | Beat-synced typography, polished camera language [skills/README.md:35-43](). |
| **Papercraft Stop-Motion** | Educational explainers | Tactile diorama sets, visual metaphors [skills/README.md:55-63](). |
| **Brand Promo Video** | Marketing | Asset provenance, narrative direction selection [skills/README.md:65-73](). |
| **Music Video Subtitle** | Social Media/MVs | Beat-reactive spatial typography, Multi-Shot stitching [skills/README.md:75-85](). |
| **Co-op Game Intro** | Game concepts | UI-copy, character player cards, menu motion [skills/README.md:87-95](). |
| **Paper Collage Explainer** | B-roll / Viewpoints | Halftone stills, tactile sound effects [skills/README.md:97-105](). |
| **Handdrawn Live Video** | Artistic content | Visual continuity for hand-drawn styles [skills/README.md:107-109](). |

For details, see [Specialized Style Generator Skills](#5.2).

### Skill Execution Flow

The following diagram bridges the "Natural Language" production stages defined in the style skills to the "Code Entity" components of the repository.

**Style Production to Code Bridge**
```mermaid
graph LR
    subgraph "Natural Language Production"
        Brief["Project Brief / Creative Contract"]
        Shotlist["Shotlist Timeline / Storyboard"]
        Checklist["Checklist (Stitching & Continuity)"]
    end

    subgraph "Code Entity Space"
        MetaYAML["meta.yaml (Skill Metadata)"]
        H3Prompt["h3-prompt-writing (Output Schema)"]
        MasterAudio["Master Audio (Global Continuity)"]
    end

    Brief --> MetaYAML
    Shotlist --> H3Prompt
    Checklist --> MasterAudio
```

**Sources:**
- [skills/README.md:3-8]()
- [skills/music-video-subtitle-generator/SKILL.cn.md:101-110]()
- [skills/music-video-subtitle-generator/SKILL.cn.md:167-170]()

---

