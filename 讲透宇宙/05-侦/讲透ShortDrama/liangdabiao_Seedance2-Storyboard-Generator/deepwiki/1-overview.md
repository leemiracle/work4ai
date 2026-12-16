<!-- source: DeepWiki mcp.deepwiki.com · repo liangdabiao/Seedance2-Storyboard-Generator · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CLAUDE.md
- README.md

</details>



This page describes the purpose, toolchain, and high-level architecture of the `Seedance2-Storyboard-Generator` repository. It covers what the system does, what external tools it integrates, and how the repository's files fit together. For the detailed step-by-step production pipeline, see [Production Workflow](#2). For the Claude Code skill definition, see [The seedance-storyboard-generator Skill](#3). For project directory layout and file naming conventions, see [Project Structure & File Conventions](#1.1).

---

## Purpose

This repository provides a structured AI video production workflow that converts source material — novels, stories, or outlines — into multi-episode video series. The process is orchestrated by Claude Code using a custom skill and produces output consumed by two external AI platforms.

The workflow is summarized in [README.md:1-19]() and [CLAUDE.md:1-8]():

> *"A complete AI video production workflow, through three-tool combination to achieve automated production from story to finished video."*

The repository does **not** contain a traditional software application. It contains:
- A Claude Code skill definition (`.claude/` directory)
- Reference documentation for the Seedance 2.0 platform (`docs/`)
- Example completed projects (`林冲/`, `聂风/`, `项链/`)

---

## The Three-Tool Integration

The workflow depends on exactly three external tools. This repository provides the instructions, skill definitions, and templates that connect them.

**Tool Roles**

| Tool | Role | Invocation |
|---|---|---|
| **Claude Code** | Script generation, asset planning, storyboard scripting | `seedance` command via custom skill |
| **Nana Banana Pro** (or equivalent) | Image generation for characters, scenes, and props | Manual: paste prompts from `[Title]_素材清单.md` |
| **Seedance 2.0** | Video generation and episode extension | Manual: paste prompts from `[Title]_E[XX]_分镜.md` |

Sources: [README.md:9-13](), [CLAUDE.md:1-8]()

---

**Repository-to-Tool Connection Map**

The following diagram shows which repository files drive each tool.

```mermaid
graph TD
    SKILL[".claude/skills/seedance-storyboard-generator/SKILL.md"]
    MANUAL[".claude/skills/.../references/seedance-manual.md"]
    DOCS["docs/structured-prompt.md"]
    README["README.md"]

    CC["Claude Code"]
    NBP["Nana Banana Pro"]
    S2["Seedance 2.0"]

    SKILL -- "invoked by seedance command inside" --> CC
    MANUAL -- "prompt reference for" --> S2
    DOCS -- "prompt construction guidance for" --> S2
    README -- "workflow documentation" --> CC
    README -- "workflow documentation" --> NBP
    README -- "workflow documentation" --> S2
```

Sources: [README.md:150-154](), [CLAUDE.md:114-118]()

---

## High-Level Pipeline

The five production stages proceed linearly from source material to video output. Claude Code handles Stages 1, 2, and 4; human operators submit prompts to external tools in Stages 3 and 5.

**End-to-End Production Pipeline**

```mermaid
flowchart TD
    SRC(["Source Material\n(novel / story / outline)"])

    subgraph S1["Stage 1: Claude Code"]
        SC["[Title]_剧本.md\nFour-act script (起承转合)"]
    end

    subgraph S2["Stage 2: Claude Code"]
        AP["[Title]_素材清单.md\nC01-C99 characters\nS01-S99 scenes\nP01-P99 props"]
    end

    subgraph S3["Stage 3: Nana Banana Pro"]
        IG["素材/ directory\nGenerated image assets"]
    end

    subgraph S4["Stage 4: Claude Code"]
        SB["[Title]_E0X_分镜.md\nSeedance 2.0 timeline prompts\n+ asset slot tables\n+ 尾帧描述"]
    end

    subgraph S5["Stage 5: Seedance 2.0"]
        VG["Episode videos\nlinked via 将@视频1延长15s"]
    end

    SRC --> S1
    S1 --> S2
    S2 -->|"style-prefixed prompts"| S3
    S3 -->|"@图片1..@图片9 references"| S4
    S1 -->|"narrative structure"| S4
    S4 -->|"timeline prompt + asset refs"| S5
```

Sources: [README.md:15-27](), [CLAUDE.md:9-20]()

---

## Key Output Files

Every project produces three file types. All are markdown files intended to be read by Claude Code (for generation) or by a human operator (for submitting to external platforms).

| File Pattern | Produced By | Consumed By | Contents |
|---|---|---|---|
| `[Title]_剧本.md` | Claude Code (`SKILL.md`) | Claude Code (Stage 4) | Four-act script with episode breakdown |
| `[Title]_素材清单.md` | Claude Code (`SKILL.md`) | Human → Nana Banana Pro | Numbered image generation prompts |
| `[Title]_E[XX]_分镜.md` | Claude Code (`SKILL.md`) | Human → Seedance 2.0 | Timeline prompts, asset slot tables, `尾帧描述` |

Sources: [README.md:49-55](), [CLAUDE.md:41-43]()

---

## Asset Numbering System

All assets are assigned codes during Stage 2. These codes appear in file names inside `素材/` and as references in storyboard scripts (`@图片1` etc.).

| Prefix | Range | Type | Example |
|---|---|---|---|
| `C` | C01–C99 | Characters (multiple angles) | `C01 林冲·正面全身` |
| `S` | S01–S99 | Scenes / Locations | `S01 沧州草料场·雪景` |
| `P` | P01–P99 | Props / Objects | `P01 长枪` |

Sources: [README.md:57-63](), [CLAUDE.md:46-51]()

---

## Episode Continuity Mechanism

Episodes are chained using Seedance 2.0's video extension feature. Each storyboard file contains a `尾帧描述` (end-frame description) field that records the final visual state of the episode. The next episode uses this as a semantic bridge, and the prior video is uploaded as `@视频1` with the prompt prefix `将@视频1延长15s`.

**Episode Chaining**

```mermaid
flowchart LR
    PT["片头\n(new generation)"]
    E1["E01\n(new generation)"]
    E2["E02\n将@视频1延长15s"]
    E3["E03\n将@视频1延长15s"]
    EN["E0N\n将@视频1延长15s"]

    PT -->|"尾帧描述"| E1
    E1 -->|"upload as @视频1"| E2
    E2 -->|"upload as @视频1"| E3
    E3 --> EN
```

Sources: [README.md:97-106](), [CLAUDE.md:69-74]()

---

## Platform Constraints

These limits are imposed by Seedance 2.0 and affect how storyboard scripts are constructed.

| Constraint | Limit |
|---|---|
| Images per generation | Max 9 (`@图片1`–`@图片9`) |
| Reference videos | Max 3 (total ≤ 15 seconds) |
| Prompt complexity | Complex prompts (300+ words) may produce inconsistent results |
| Sensitive words | Certain terms cause silent generation failure |
| Video editing | Most changes require full regeneration |

Sources: [README.md:119-125](), [CLAUDE.md:86-91]()

---

## Example Projects

The repository includes three completed example projects demonstrating the workflow applied to different source materials.

| Directory | Source Material | Style | Episodes |
|---|---|---|---|
| `林冲项目/` | *Water Margin* — Lin Chong chapter | Chinese ink wash / wuxia | 5 × 15s |
| `聂风项目/` | *Storm Riders* — Nie Feng arc | — | — |
| `项链项目/` | Maupassant's *The Necklace* | — | — |

Sources: [README.md:157-173](), [CLAUDE.md:29-36]()

---

