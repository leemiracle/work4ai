# Page: Overview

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

# Page: Project Structure & File Conventions

# Project Structure & File Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CLAUDE.md
- README.md

</details>



This page documents the physical layout of the repository, standardized file naming patterns, and the asset numbering system used across all generated output. It covers where files live and what they are named — not what their contents mean or how they are produced. For the production workflow that generates these files, see [Production Workflow](#2). For the Claude Code skill that automates generation, see [The seedance-storyboard-generator Skill](#3).

---

## Directory Layout

The repository root contains both the tooling definition (under `.claude/`) and the human-readable documentation (under `docs/`), alongside example project directories that demonstrate a completed run of the pipeline.

**Repository file map:**

```mermaid
graph TD
    ROOT["/ (repo root)"]

    ROOT --> README["README.md\nWorkflow documentation and usage guide"]
    ROOT --> CLAUDE_MD["CLAUDE.md\nClaude Code context file"]
    ROOT --> DOCS["docs/"]
    ROOT --> CLAUDE_DIR[".claude/"]
    ROOT --> LINCHONG["林冲项目/\nExample project: Lin Chong"]
    ROOT --> NIEFENG["聂风项目/\nExample project: Nie Feng"]
    ROOT --> NECKLACE["项链项目/\nExample project: The Necklace"]

    DOCS --> SP["docs/structured-prompt.md\nPrompt methodology and keyword library"]
    DOCS --> WORKFLOW["docs/剧本和分镜.md\nMain workflow documentation"]
    DOCS --> PROCESS["docs/流程.md\nProcess overview"]

    CLAUDE_DIR --> SKILLS[".claude/skills/"]
    SKILLS --> SKILL_DIR["seedance-storyboard-generator/"]
    SKILL_DIR --> SKILL_MD["SKILL.md\nSkill definition and workflow steps"]
    SKILL_DIR --> REF_DIR["references/"]
    REF_DIR --> MANUAL["seedance-manual.md\nSeedance 2.0 prompt reference"]
    REF_DIR --> ADAPT["故事转视频脚本-转换工具.md\nStory adaptation template"]

    LINCHONG --> SCRIPT["林教头风雪山神庙_剧本.md"]
    LINCHONG --> ASSETS["林教头风雪山神庙_素材清单.md"]
    LINCHONG --> STORYBOARDS["林教头风雪山神庙_E0X_分镜.md (per episode)"]
    LINCHONG --> GUIDE["使用指南.md"]
    LINCHONG --> MATERIAL["素材/ (generated images)"]
```

Sources: [README.md:31-46](), [CLAUDE.md:20-37]()

---

## Top-Level Files

| File | Role |
|------|------|
| `README.md` | Complete workflow documentation, file naming conventions, prompt format reference, usage instructions |
| `CLAUDE.md` | Context file loaded automatically by Claude Code; summarizes conventions and constraints for the AI assistant |

Sources: [README.md:1-10](), [CLAUDE.md:1-10]()

---

## Tooling Definitions (`.claude/`)

All Claude Code skill definitions live under `.claude/skills/`. The single skill in this repository is `seedance-storyboard-generator`.

```
.claude/skills/seedance-storyboard-generator/
├── SKILL.md                          ← skill invocation definition
└── references/
    ├── seedance-manual.md            ← Seedance 2.0 prompt reference
    └── 故事转视频脚本-转换工具.md     ← story-to-script adaptation template
```

The skill is invoked with the `seedance` command in Claude Code. Its internal workflow and input parameters are documented in [The seedance-storyboard-generator Skill](#3).

Sources: [README.md:152-154](), [CLAUDE.md:108-118]()

---

## Example Projects

Three example projects are included in the repository root. Each demonstrates a complete run of the pipeline on a different source story.

| Directory | Source Material | Style | Episodes |
|-----------|----------------|-------|----------|
| `林冲项目/` | *Water Margin* — Lin Chong at the Snow-Swept Shrine | Chinese ink wash / wuxia | 5 |
| `聂风项目/` | *Wind and Cloud* — Nie Feng arc | (martial arts) | — |
| `项链项目/` | Maupassant's *The Necklace* | (short film) | — |

Each example project directory contains the same set of output files produced by the pipeline.

Sources: [README.md:157-173](), [CLAUDE.md:29-36]()

---

## Output File Naming Conventions

Every project produces three categories of files, each with a fixed naming pattern based on the project title (`[标题]`).

```mermaid
graph LR
    TITLE["[标题]\n(project title)"]
    TITLE --> A["[标题]_剧本.md\nFour-act script"]
    TITLE --> B["[标题]_素材清单.md\nNumbered asset prompts"]
    TITLE --> C["[标题]_E01_分镜.md\nEpisode 1 storyboard"]
    TITLE --> D["[标题]_E02_分镜.md\nEpisode 2 storyboard"]
    TITLE --> E["[标题]_E0N_分镜.md\nEpisode N storyboard"]
```

| File Pattern | Chinese Name | Contents |
|---|---|---|
| `[Title]_剧本.md` | 剧本 (script) | Complete four-act narrative script, episode breakdown |
| `[Title]_素材清单.md` | 素材清单 (asset list) | Numbered image generation prompts for all characters, scenes, and props |
| `[Title]_E[XX]_分镜.md` | 分镜脚本 (storyboard script) | Single-episode Seedance 2.0 prompt: asset slot table, timeline prompt, end-frame description |

The episode index in storyboard filenames is zero-padded to two digits: `E01`, `E02`, ..., `E10`, `E11`, etc.

Sources: [README.md:49-55](), [CLAUDE.md:41-43]()

---

## Asset Numbering System (C / S / P)

All visual assets referenced across the pipeline use a three-character identifier: one letter prefix followed by a two-digit number.

```mermaid
graph TD
    subgraph "素材清单 ([Title]_素材清单.md)"
        C01["C01 — 林冲·正面全身"]
        C02["C02 — 林冲·侧面"]
        S01["S01 — 沧州草料场·雪景"]
        S02["S02 — 山神庙·外景"]
        P01["P01 — 长枪"]
        P02["P02 — 火把"]
    end

    subgraph "Prefix Meaning"
        PC["C prefix\nCharacter (角色)\nC01–C99\nMultiple angles per character"]
        PS["S prefix\nScene / Location (场景)\nS01–S99"]
        PP["P prefix\nProp / Object (道具)\nP01–P99"]
    end

    C01 --> PC
    S01 --> PS
    P01 --> PP
```

| Prefix | Range | Category | Example ID | Example Description |
|--------|-------|----------|------------|---------------------|
| `C` | C01–C99 | Character (角色), multiple angles | `C01` | 林冲·正面全身 |
| `S` | S01–S99 | Scene / Location (场景) | `S01` | 沧州草料场·雪景 |
| `P` | P01–P99 | Prop / Object (道具) | `P01` | 长枪 |

A single character typically occupies several consecutive C-numbers to cover different viewing angles and emotional states (e.g., `C01` front full-body, `C02` side profile, `C03` close-up).

Sources: [README.md:57-63](), [CLAUDE.md:46-51]()

---

## Asset File Storage

Generated image files are stored in a `素材/` subdirectory within the project directory. The files are referenced in storyboard scripts using the `@图片N` syntax (where N is 1–9), which maps to upload slots in Seedance 2.0. The correspondence between slot numbers and asset IDs is recorded in the asset slot table at the top of each `_分镜.md` file.

```mermaid
flowchart LR
    ASSET["素材/\nC01.png\nS01.png\nP01.png\n..."]
    SLOT_TABLE["Asset Slot Table\n(top of _分镜.md)\n图片1 → C01\n图片2 → S01\n图片3 → P01"]
    PROMPT["Seedance Prompt body\n【参考】@图片1 @图片2 @图片3"]
    PLATFORM["Seedance 2.0\nUpload Slots"]

    ASSET -->|"uploaded manually"| PLATFORM
    SLOT_TABLE --> PROMPT
    PROMPT --> PLATFORM
```

Sources: [README.md:65-76](), [CLAUDE.md:54-67]()

---

## Documentation Files (`docs/`)

| File | Purpose |
|------|---------|
| `docs/structured-prompt.md` | Prompt construction methodology and keyword library for Seedance 2.0 prompts |
| `docs/剧本和分镜.md` | Main workflow narrative documentation |
| `docs/流程.md` | Brief process overview |
| `docs/即梦 Seedance 2.0 使用手册.docx` | Official Seedance 2.0 platform manual (binary; not version controlled as text) |

The content of `docs/structured-prompt.md` is described in detail in [Seedance 2.0 Prompt Reference](#4).

Sources: [README.md:35-46](), [CLAUDE.md:25-28]()

---

## Summary: File Roles at a Glance

```mermaid
flowchart TD
    subgraph "Tooling (static, committed)"
        SK[".claude/skills/seedance-storyboard-generator/SKILL.md"]
        MAN[".claude/skills/.../references/seedance-manual.md"]
        SP["docs/structured-prompt.md"]
    end

    subgraph "Generated per project"
        SC["[Title]_剧本.md"]
        AL["[Title]_素材清单.md"]
        SB1["[Title]_E01_分镜.md"]
        SBN["[Title]_E0N_分镜.md"]
        IMG["素材/*.png (image files)"]
    end

    SK -->|"drives generation of"| SC
    SK -->|"drives generation of"| AL
    SK -->|"drives generation of"| SB1
    MAN -->|"informs prompt format in"| SB1
    SP -->|"informs prompt format in"| SB1
    SC -->|"narrative input to"| SB1
    AL -->|"asset IDs referenced in"| SB1
    AL -->|"prompts submitted to image AI, produces"| IMG
    IMG -->|"uploaded into slots referenced by"| SBN
```

Sources: [README.md:29-55](), [CLAUDE.md:19-43]()

---

# Page: Production Workflow

# Production Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/seedance-storyboard-generator/SKILL.md
- CLAUDE.md
- README.md

</details>



This page describes the complete five-stage pipeline that transforms source material (a novel, story, or outline) into a finished multi-episode video series. It covers the flow of data between stages, the file artifacts produced at each step, and the tools responsible for each stage.

For details on the skill that automates stages 1–2 and 4 inside Claude Code, see [The seedance-storyboard-generator Skill](#3). For a full breakdown of the Seedance 2.0 prompt format used in stage 4–5, see [Seedance 2.0 Prompt Reference](#4).

---

## Pipeline Overview

The production pipeline is strictly sequential. Each stage consumes the outputs of the previous stage and produces artifacts that feed the next.

**End-to-End Pipeline**

```mermaid
flowchart TD
    SRC(["Source Material\nnovel / story / outline"])

    Stage1["Stage 1 — Script Creation\nTool: Claude Code\nOutput: [Title]_剧本.md"]
    Stage2["Stage 2 — Asset Planning\nTool: Claude Code\nOutput: [Title]_素材清单.md"]
    Stage3["Stage 3 — Image Generation\nTool: Nana Banana Pro\nOutput: 素材/ directory"]
    Stage4["Stage 4 — Storyboard Generation\nTool: Claude Code\nOutput: [Title]_E0X_分镜.md"]
    Stage5["Stage 5 — Video Generation\nTool: Seedance 2.0\nOutput: episode videos"]

    SRC --> Stage1
    Stage1 --> Stage2
    Stage2 -->|"style-prefixed prompts"| Stage3
    Stage3 -->|"asset image files"| Stage4
    Stage1 -->|"narrative structure + episode breakdown"| Stage4
    Stage4 -->|"timeline prompts + @图片 refs"| Stage5
```

Sources: [README.md:17-28](), [CLAUDE.md:9-17]()

---

## Stage Summary Table

| # | Stage | Primary Tool | Input | Output File(s) |
|---|-------|-------------|-------|----------------|
| 1 | Script Creation | Claude Code | Source narrative | `[Title]_剧本.md` |
| 2 | Asset Planning | Claude Code | `[Title]_剧本.md` | `[Title]_素材清单.md` |
| 3 | Image Generation | Nana Banana Pro | `[Title]_素材清单.md` | `素材/` image files |
| 4 | Storyboard Generation | Claude Code | `_剧本.md` + `素材/` | `[Title]_E[XX]_分镜.md` |
| 5 | Video Generation | Seedance 2.0 | `_E[XX]_分镜.md` + images | Episode videos |

Sources: [README.md:22-27](), [.claude/skills/seedance-storyboard-generator/SKILL.md:116-123]()

---

## Stage 1 — Script Creation

Claude Code reads the source material and produces a four-act screenplay structured as 起承转合 (introduction → development → turn → conclusion), stored in `[Title]_剧本.md`.

Each act covers a set of episodes, and each episode entry documents:
- Episode number and title
- Duration (standard: 15 seconds)
- Emotional tone
- Key plot points
- Beginning and ending frame description for continuity

For a detailed breakdown of the script file format and act structure, see [Stage 1: Script Creation](#2.1).

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:39-55](), [CLAUDE.md:41]()

---

## Stage 2 — Asset Planning

Claude Code analyzes `[Title]_剧本.md` and produces `[Title]_素材清单.md`: a catalog of every visual asset required for the series.

Assets are assigned unique IDs using a three-category prefix scheme:

| Prefix | Range | Type | Example |
|--------|-------|------|---------|
| `C` | C01–C99 | Characters (multiple angles per character) | `C01 林冲·正面全身` |
| `S` | S01–S99 | Scenes / Locations | `S01 沧州草料场·雪景` |
| `P` | P01–P99 | Props / Objects | `P01 长枪` |

Each entry in `_素材清单.md` is an English-language image generation prompt prefixed with a unified style token (e.g., `Chinese ink wash painting style mixed with anime cel-shading`). The style prefix must be **identical** across all entries to maintain visual consistency. See [Stage 2: Asset Planning & Image Generation](#2.2) for the full prompt format.

Sources: [README.md:57-64](), [.claude/skills/seedance-storyboard-generator/SKILL.md:58-82](), [CLAUDE.md:46-52]()

---

## Stage 3 — Image Generation

The prompts from `[Title]_素材清单.md` are submitted to **Nana Banana Pro** (or any compatible image generation AI). The resulting images are stored in the `素材/` directory and later referenced by filename in the storyboard scripts.

Each generated image maps directly to one asset ID (e.g., `C01`, `S03`, `P01`). Multiple images may be generated per character to cover different angles and expressions.

**Key constraint:** Seedance 2.0 accepts a maximum of **9 images** per video generation request.

Sources: [README.md:120-121](), [CLAUDE.md:87-88]()

---

## Stage 4 — Storyboard Script Generation

Claude Code combines the narrative structure from `[Title]_剧本.md` and the generated images from `素材/` to produce one `[Title]_E[XX]_分镜.md` file per episode.

**Storyboard Script File Structure**

```mermaid
flowchart LR
    SB["[Title]_E0X_分镜.md"]

    SB --> ML
    SB --> SP
    SB --> EF

    subgraph ML["素材清单 (Asset Slot Table)"]
        ML1["图片1 → C01 character image"]
        ML2["图片2 → S01 scene image"]
        ML3["图片3 → P01 prop image"]
    end

    subgraph SP["Seedance Prompt (Timeline Format)"]
        SP1["【风格】 visual style + aspect ratio"]
        SP2["【时间轴】\n0-3s / 3-6s / 6-9s / 9-12s / 12-15s"]
        SP3["【声音】 music + SFX + dialogue"]
        SP4["【参考】 @图片1 @图片2 ..."]
    end

    subgraph EF["尾帧描述 (End-Frame Description)"]
        EF1["Records last frame state\nfor next episode opening"]
    end

    ML --> S2[("Seedance 2.0\nupload slots")]
    SP --> S2
    EF --> NEXT["Next episode\nopening prompt"]
```

Each storyboard script has three sections:

1. **素材上传清单** — A table mapping upload slot names (`图片1`–`图片9`) to asset IDs. These slots correspond to the image upload positions in the Seedance 2.0 interface.
2. **Seedance Prompt** — A time-axis format prompt covering 0–15 seconds in 3-second segments, with camera movement, action, sound, and `@图片X` references.
3. **尾帧描述** — A text description of the final frame's visual state, used to write the opening frame of the next episode.

For the full internal structure specification, see [Stage 3: Storyboard Script Generation](#2.3).

Sources: [README.md:65-95](), [CLAUDE.md:54-68](), [.claude/skills/seedance-storyboard-generator/SKILL.md:83-115]()

---

## Stage 5 — Video Generation & Episode Chaining

Completed storyboard scripts are submitted to **Seedance 2.0**. Each episode's images are uploaded into their designated slots, and the prompt is pasted into the platform.

### Episode Chaining Mechanism

**Episode Continuity Chain**

```mermaid
flowchart LR
    PT["片头\n(new generation)"]
    E1["Episode 1\n(new generation)"]
    E2["Episode 2\n将@视频1延长15s"]
    E3["Episode 3\n将@视频1延长15s"]
    EN["Episode N\n将@视频1延长15s"]

    PT -->|"尾帧描述"| E1
    E1 -->|"upload as @视频1"| E2
    E2 -->|"upload as @视频1"| E3
    E3 -->|"..."| EN
```

The chain works as follows:

| Episode | Generation Method | Prompt Prefix | Video Reference |
|---------|------------------|---------------|-----------------|
| 片头 (Intro) | New generation | — | None |
| Episode 1 | New generation | — | None |
| Episode 2+ | Video extension | `将@视频1延长15s` | Previous episode uploaded as `@视频1` |

The `尾帧描述` field in each `_E[XX]_分镜.md` records what the final frame looks like so the next episode's opening prompt maintains a seamless visual join. If a transition is abrupt, an explicit transition instruction can be added to the prompt (e.g., `画面渐暗过渡，天色从夜晚转为清晨`).

**Platform constraints to be aware of:**

| Constraint | Limit |
|-----------|-------|
| Max images per generation | 9 |
| Max video references | 3 (total ≤ 15s) |
| Max audio references | 3 (total ≤ 15s) |
| Prompt complexity | Avoid 300+ word prompts; instruction following degrades |

For full details on video extension and continuity, see [Stage 4: Video Generation & Episode Chaining](#2.4).

Sources: [README.md:97-107](), [README.md:119-126](), [CLAUDE.md:70-74](), [.claude/skills/seedance-storyboard-generator/SKILL.md:114]()

---

## Data Flow Across All Stages

The diagram below maps each stage to its concrete file artifacts and tool boundaries, making it straightforward to identify which files are present after each stage completes.

**File Artifacts by Stage**

```mermaid
flowchart TD
    subgraph INPUT["Input"]
        SRC["source novel / story / outline"]
    end

    subgraph CLAUDE["Claude Code (.claude/skills/seedance-storyboard-generator/SKILL.md)"]
        S1["Stage 1\nScript Creation"]
        S2["Stage 2\nAsset Planning"]
        S4["Stage 4\nStoryboard Generation"]
    end

    subgraph FILES["File System"]
        F1["[Title]_剧本.md"]
        F2["[Title]_素材清单.md"]
        F3["素材/ directory\n(image files)"]
        F4["[Title]_E01_分镜.md\n[Title]_E02_分镜.md\n..."]
    end

    subgraph EXT["External Tools"]
        NBP["Nana Banana Pro\nStage 3: Image Generation"]
        SD["Seedance 2.0\nStage 5: Video Generation"]
    end

    SRC --> S1
    S1 --> F1
    F1 --> S2
    S2 --> F2
    F2 --> NBP
    NBP --> F3
    F1 --> S4
    F3 --> S4
    S4 --> F4
    F4 --> SD
    F3 --> SD
```

Sources: [README.md:29-47](), [CLAUDE.md:19-37](), [.claude/skills/seedance-storyboard-generator/SKILL.md:116-123]()

---

# Page: Stage 1: Script Creation

# Stage 1: Script Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/seedance-storyboard-generator/SKILL.md
- README.md

</details>



This page covers the first stage of the production pipeline: adapting source material into a structured four-act script and writing it to a `[Title]_剧本.md` file. The script is the narrative foundation that all subsequent stages reference. For the asset planning stage that follows, see [Stage 2: Asset Planning & Image Generation](#2.2). For the storyboard generation that consumes the script's narrative structure, see [Stage 3: Storyboard Script Generation](#2.3).

---

## Role in the Pipeline

Stage 1 is executed entirely inside Claude Code, driven by the `seedance-storyboard-generator` skill. It takes raw source material (a novel excerpt, a short story, or even a brief outline) and produces a single Markdown script file. Downstream stages depend on this file for narrative context, episode structure, and continuity information.

**Pipeline position diagram:**

```mermaid
flowchart LR
    SRC["Source Material\n(novel / story / outline)"]
    S1["Stage 1\n_剧本.md"]
    S2["Stage 2\n_素材清单.md"]
    S4["Stage 4\n_E0X_分镜.md"]

    SRC --> S1
    S1 -->|"narrative structure"| S4
    S1 --> S2
```

Sources: [README.md:22-27](), [.claude/skills/seedance-storyboard-generator/SKILL.md:39-55]()

---

## Input Analysis

Before writing the script, the skill classifies the input and extracts its core elements.

**Diagram: Input classification to extracted elements**

```mermaid
flowchart TD
    INPUT["User Input"]
    FULL["Full Text\n(complete novel / article)"]
    OUTLINE["Outline\n(brief story concept)"]

    INPUT --> FULL
    INPUT --> OUTLINE

    FULL -->|"adaptation + segmentation"| ELEMENTS
    OUTLINE -->|"full script development"| ELEMENTS

    subgraph ELEMENTS["Extracted Core Elements"]
        PROT["Protagonist(s) and key characters"]
        CONF["Central conflict and narrative arc"]
        SET["Setting / world-building elements"]
        PLOT["Key plot points and emotional beats"]
    end
```

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:14-26]()

---

## Production Parameters

Before generating the script, the skill confirms four parameters with the user. These parameters are recorded and applied consistently in all subsequent stages.

| Parameter | Chinese term | Options / examples |
|---|---|---|
| Visual style | 视觉风格 | 写实, 动画, 水墨, 科幻, 复古, 电影感 |
| Total runtime | 时长 | Standard: 20 episodes × 15s each ≈ 5 minutes |
| Aspect ratio | 画幅比例 | 16:9横屏 / 9:16竖屏 / 2.35:1电影宽屏 |
| Emotional tone | 情感基调 | 史诗, 温馨, 悬疑, 欢快, 忧伤 |

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:29-37]()

---

## Four-Act Structure (起承转合)

The script follows the classical Chinese four-act dramatic structure. The standard configuration distributes 20 episodes evenly across the four acts.

**Act breakdown:**

| Act | Chinese name | Meaning | Episodes | Narrative function |
|---|---|---|---|---|
| Act 1 | 起 | Introduction | 1–5 | Introduce world and characters; inciting incident |
| Act 2 | 承 | Development | 6–10 | Rising action; complications deepen |
| Act 3 | 转 | Turn / Climax | 11–15 | Confrontation; major reversal |
| Act 4 | 合 | Conclusion | 16–20 | Resolution; emotional payoff |

**Diagram: Act structure mapped to SKILL.md step 3**

```mermaid
flowchart LR
    subgraph SKILL_STEP3["SKILL.md — Step 3: Generate Four-Act Script Structure"]
        ACT1["Act 1 起\nEpisodes 1-5\nIntroduction + inciting incident"]
        ACT2["Act 2 承\nEpisodes 6-10\nRising action + complications"]
        ACT3["Act 3 转\nEpisodes 11-15\nClimax + confrontation"]
        ACT4["Act 4 合\nEpisodes 16-20\nResolution + conclusion"]

        ACT1 --> ACT2 --> ACT3 --> ACT4
    end
```

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:39-55]()

---

## Episode Format Within the Script

Each episode entry in the `_剧本.md` file includes a fixed set of fields. These fields are later consumed directly by Stage 3 (storyboard generation) to build per-episode `_分镜.md` files.

**Required fields per episode:**

| Field | Purpose |
|---|---|
| Episode number | Identifies position in the series (e.g., `E01`) |
| Episode title | Short descriptive name for the episode |
| Duration | Standard: 15 seconds |
| Emotional tone / mood | Guides camera and sound choices in Stage 3 |
| Key plot points | Narrative events that must appear in the video |
| Opening frame description | Links to the previous episode's ending frame for continuity |
| Ending frame description | Provides the starting point for the next episode |

The opening/ending frame descriptions are critical for episode chaining. The ending frame from one episode's script entry becomes the constraint for the next episode's opening prompt in Stage 4 (video generation). See [Stage 4: Video Generation & Episode Chaining](#2.4) for how this is used.

**Diagram: Episode fields and their downstream consumers**

```mermaid
flowchart LR
    subgraph EP["Episode Entry in _剧本.md"]
        NUM["Episode number + title"]
        DUR["Duration (15s standard)"]
        TONE["Emotional tone"]
        PLOT["Key plot points"]
        OPEN["Opening frame description"]
        END["Ending frame description"]
    end

    subgraph S3["Stage 3: _E0X_分镜.md"]
        TIMELINE["Seedance 2.0 timeline prompt"]
        SOUND["声音 (sound) section"]
        TAILFRAME["尾帧描述 (end frame)"]
    end

    subgraph S4["Stage 4: Seedance 2.0"]
        CHAIN["Episode continuity chain"]
    end

    TONE --> SOUND
    PLOT --> TIMELINE
    NUM --> TIMELINE
    DUR --> TIMELINE
    END --> TAILFRAME
    TAILFRAME --> CHAIN
    OPEN --> TIMELINE
```

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:47-54](), [README.md:93-96]()

---

## Output File

The script stage produces exactly one file:

```
[Title]_剧本.md
```

The file is a Markdown document structured with clear section headers, one section per act and one subsection per episode. Example projects in the repository that contain this file:

| Example project | Script file |
|---|---|
| 林冲项目 | `林教头风雪山神庙_剧本.md` |
| 聂风项目 | `[Title]_剧本.md` |
| 项链项目 | `[Title]_剧本.md` |

Sources: [README.md:39-46](), [.claude/skills/seedance-storyboard-generator/SKILL.md:118-122]()

---

## Worked Example: 林冲 (Lin Chong) Project

The 林冲 example demonstrates a 5-episode adaptation (a compressed four-act structure) of the *Water Margin* chapter "Lin Chong in the Snow at the Mountain God Temple".

| Episode | Emotional arc |
|---|---|
| E01 | 孤寂压抑 (lonely and suppressed) |
| E02 | 惊疑不定 (anxious and suspicious) |
| E03 | 暴风雨前宁静 (calm before the storm) |
| E04 | 震惊愤怒 (shock and fury) |
| E05 | 爆发壮烈 (explosive and heroic) |

The emotional arc defined here flows directly into the `【声音】` (sound) and camera motion choices in each episode's storyboard script.

Sources: [README.md:158-165]()

---

## Quality Checks

Before the script is considered complete, the skill verifies:

- Episode-to-episode continuity: every ending frame description has a matching context for the next episode's opening
- Time coverage: each episode's plot points can plausibly fill 15 seconds
- All confirmed production parameters (style, ratio, tone) are embedded in the episode descriptions for later reference

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:126-131]()

---

# Page: Stage 2: Asset Planning & Image Generation

# Stage 2: Asset Planning & Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/seedance-storyboard-generator/SKILL.md
- README.md

</details>



This page covers how the visual asset inventory (`[Title]_素材清单.md`) is structured and generated, how assets are categorized and numbered using the C/S/P prefix system, how style prefixes enforce visual consistency across all generated images, and how the resulting prompts are submitted to an image generation tool such as Nana Banana Pro.

Stage 2 sits between script creation and storyboard generation. It does not cover the four-act script (see [Stage 1: Script Creation](#2.1)) or how assets are referenced inside per-episode storyboard files (see [Stage 3: Storyboard Script Generation](#2.3)).

---

## Role in the Pipeline

Stage 2 transforms the narrative content from `[Title]_剧本.md` into a concrete, numbered catalog of image prompts. Every visual element that will appear in a storyboard — characters, locations, and props — is assigned a unique ID here, and a generation prompt is written for it. Those prompts are then submitted to an image generator to produce the files stored in the `素材/` directory.

**Stage 2 inputs and outputs**

```mermaid
flowchart LR
    A["[Title]_剧本.md\n(four-act script)"]
    B["Asset Planning\n(Claude Code)"]
    C["[Title]_素材清单.md\n(numbered prompts)"]
    D["Image Generator\n(Nana Banana Pro)"]
    E["素材/ directory\n(image files)"]

    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [README.md:22-26](), [.claude/skills/seedance-storyboard-generator/SKILL.md:58-81]()

---

## The Asset Catalog File

The output of this stage is `[Title]_素材清单.md`. It is a Markdown document containing one numbered section per visual asset. Each section holds a single image generation prompt, written in English, that a tool such as Nana Banana Pro can accept directly via copy-paste.

The file is organized into three logical groups — Characters, Scenes, Props — matching the three prefix categories described below.

---

## Asset Numbering Convention

Every asset is assigned a unique identifier composed of a one-letter prefix and a two-digit number.

| Prefix | Range | Category | Example ID | Example Name |
|--------|-------|----------|------------|--------------|
| `C` | C01–C99 | Characters (multiple angles per character) | `C01` | 林冲·正面全身 |
| `S` | S01–S99 | Scenes / locations | `S01` | 沧州草料场·雪景 |
| `P` | P01–P99 | Props / objects | `P01` | 长枪 |

These IDs are the shared key between the `素材清单.md` file and the storyboard files. A storyboard references `C01` in its asset slot table; that ID resolves to the image file generated from the prompt in the asset catalog.

Sources: [README.md:57-63](), [.claude/skills/seedance-storyboard-generator/SKILL.md:60-65]()

**How IDs flow from catalog to storyboard**

```mermaid
flowchart LR
    subgraph "素材清单.md"
        C01["C01 — 林冲·正面全身\nprompt text"]
        S01["S01 — 草料场·雪景\nprompt text"]
        P01["P01 — 长枪\nprompt text"]
    end

    subgraph "Image Generator"
        IMG1["C01.png"]
        IMG2["S01.png"]
        IMG3["P01.png"]
    end

    subgraph "E01_分镜.md (asset slot table)"
        SLOT1["图片1 → C01"]
        SLOT2["图片2 → S01"]
        SLOT3["图片3 → P01"]
    end

    C01 --> IMG1 --> SLOT1
    S01 --> IMG2 --> SLOT2
    P01 --> IMG3 --> SLOT3
```

Sources: [README.md:68-76](), [.claude/skills/seedance-storyboard-generator/SKILL.md:87-93]()

---

## Asset Prompt Structure

Each asset entry in `素材清单.md` follows this format, as defined in [.claude/skills/seedance-storyboard-generator/SKILL.md:67-79]():

```
### [ID] — [Name]

[Style prefix], [detailed visual description in English], [technical specs]
```

The three-part structure is:

| Part | Role | Example |
|------|------|---------|
| **Style prefix** | Enforces visual consistency across all assets | `Chinese ink wash painting style mixed with anime cel-shading` |
| **Visual description** | Describes the specific subject, pose, angle, lighting | `male warrior in grey robes, front-facing full body, standing still` |
| **Technical specs** | Resolution, aspect ratio, or rendering notes | `white background, clean line art` |

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:67-79]()

---

## Style Prefix and Visual Consistency

All prompts in the asset catalog must begin with the **same style prefix string**. This is the primary mechanism for ensuring that characters, scenes, and props look like they belong to the same visual world when combined inside a Seedance 2.0 video.

The style prefix is chosen once during the production parameter confirmation step (see [The seedance-storyboard-generator Skill](#3)) and then applied literally to every prompt in the file.

Example style prefixes from the repository:

```
Chinese ink wash painting style mixed with anime cel-shading
```

```
Cinematic photorealistic style with dramatic lighting
```

```
3D Pixar-style animation rendering
```

```
Sci-fi cyberpunk aesthetic with neon lighting
```

> **Rule**: If the style prefix changes between prompts, assets will visually conflict when placed in the same storyboard frame.

Sources: [README.md:109-117](), [.claude/skills/seedance-storyboard-generator/SKILL.md:72-78]()

---

## Character Asset Considerations

Characters receive multiple asset entries at different angles and states. This is because individual storyboard episodes select the most appropriate angle for the scene being depicted. A single character may occupy entries `C01`, `C02`, and `C03` for front, side, and action poses respectively.

Character differentiation across the cast is achieved through **distinct color schemes and visual markers** rather than facial feature variation, since the AI art style may flatten detail. Each character's prompts specify a unique palette.

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:77-78](), [README.md:180-182]()

---

## Submitting Prompts to the Image Generator

Once `素材清单.md` is complete, each prompt block is copy-pasted individually into an image generation tool. The repository targets **Nana Banana Pro** but notes that any image generation AI can be substituted ([README.md:12]()).

The workflow per asset is:

```mermaid
flowchart TD
    A["Open 素材清单.md"]
    B["Locate next asset section\ne.g. ### C01 — 林冲·正面全身"]
    C["Copy full prompt text\n(style prefix + description + specs)"]
    D["Paste into Nana Banana Pro\nor substitute image AI"]
    E["Generate image"]
    F["Save output file to 素材/ directory\nusing asset ID as filename"]
    G{"More assets?"}

    A --> B --> C --> D --> E --> F --> G
    G -- Yes --> B
    G -- No --> H["All assets ready\nfor Stage 3"]
```

Sources: [README.md:25-26](), [.claude/skills/seedance-storyboard-generator/SKILL.md:81]()

---

## Output File Summary

| File | Location | Contents |
|------|----------|----------|
| `[Title]_素材清单.md` | Project directory | All C/S/P prompts with IDs |
| Image files | `素材/` directory | Generated `.png` / `.jpg` files named by asset ID |

The `素材清单.md` file feeds directly into Stage 3 (storyboard generation), where the asset IDs are assigned to the numbered image upload slots (`图片1`–`图片9`) that Seedance 2.0 accepts. For how those slots are used, see [Stage 3: Storyboard Script Generation](#2.3).

Sources: [README.md:40-46](), [.claude/skills/seedance-storyboard-generator/SKILL.md:118-123]()

---

# Page: Stage 3: Storyboard Script Generation

# Stage 3: Storyboard Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/seedance-storyboard-generator/SKILL.md
- CLAUDE.md
- README.md

</details>



This page documents the internal structure and generation process of per-episode storyboard script files (`[Title]_E[XX]_分镜.md`). These files are the primary deliverable that bridges image assets and the Seedance 2.0 video platform.

This page covers what a storyboard file contains and how each section is constructed. For how storyboard files are consumed by Seedance 2.0 to produce video, see [Stage 4: Video Generation & Episode Chaining](#2.4). For how the source assets referenced inside a storyboard file are created, see [Stage 2: Asset Planning & Image Generation](#2.2).

---

## What Storyboard Generation Does

After the script (`_剧本.md`) and image assets (`素材/`) exist, Claude Code generates one storyboard script per episode. Each storyboard script is a self-contained instruction document for Seedance 2.0: it specifies which images to upload, what to render at each second, what audio to include, and what the final frame looks like (so the next episode can continue seamlessly).

The generation is performed by the `seedance-storyboard-generator` skill defined in [.claude/skills/seedance-storyboard-generator/SKILL.md:83-114]().

---

## Inputs to Storyboard Generation

**Storyboard generation requires two prior outputs to be complete:**

| Input | Source | Used for |
|---|---|---|
| `[Title]_剧本.md` | Stage 1 | Narrative events, emotional tone, episode breakdown |
| `[Title]_素材清单.md` + `素材/` images | Stage 2 | Asset IDs (C/S/P) that map to uploaded image slots |

Sources: [CLAUDE.md:40-43](), [.claude/skills/seedance-storyboard-generator/SKILL.md:83-85]()

---

## Output File

One file is produced per episode:

```
[Title]_E01_分镜.md
[Title]_E02_分镜.md
...
[Title]_E[XX]_分镜.md
```

Each file contains exactly three sections, described in detail below.

Sources: [CLAUDE.md:42-43](), [README.md:50-55]()

---

## File Structure Overview

**Diagram: Internal Structure of a `_分镜.md` File**

```mermaid
flowchart TD
    FILE["[Title]_E0X_分镜.md"]

    FILE --> S1["Section 1\n素材上传清单\nAsset Slot Table"]
    FILE --> S2["Section 2\nSeedance Prompt\nTimeline Format"]
    FILE --> S3["Section 3\n尾帧描述\nEnd-Frame Description"]

    S1 --> S1A["图片1 → C01 asset ID"]
    S1 --> S1B["图片2 → S01 asset ID"]
    S1 --> S1C["图片3 → P01 asset ID"]
    S1 --> S1D["Up to 图片9 (max 9 images)"]

    S2 --> S2A["风格 line: style + aspect ratio + mood"]
    S2 --> S2B["时间轴 blocks:\n0-3s, 3-6s, 6-9s, 9-12s, 12-15s"]
    S2 --> S2C["【声音】 music + SFX + dialogue"]
    S2 --> S2D["【参考】 @图片1 @图片2 ..."]

    S3 --> S3A["Plain-text description\nof the last visible frame"]
    S3 --> S3B["Used as opening context\nfor next episode prompt"]
```

Sources: [CLAUDE.md:53-68](), [README.md:65-95](), [.claude/skills/seedance-storyboard-generator/SKILL.md:86-114]()

---

## Section 1: Asset Slot Table (`素材上传清单`)

This section maps Seedance 2.0's numbered image upload slots (`图片1` through `图片9`) to the C/S/P asset IDs defined in the material list.

**Format (as a Markdown table):**

```
| 素材槽 | 文件   | 说明        |
|--------|--------|-------------|
| 图片1  | C01    | 角色参考    |
| 图片2  | S01    | 场景参考    |
| 图片3  | P01    | 道具参考    |
```

**Constraints:**

| Constraint | Value |
|---|---|
| Maximum image slots | 9 (`图片1`–`图片9`) |
| Asset ID format | `C01`–`C99`, `S01`–`S99`, `P01`–`P99` |
| Slot names used in prompt body | `@图片1`, `@图片2`, etc. |

The slot assignment in this table must exactly match the `@图片X` references written in Section 2. A mismatch causes incorrect asset loading in Seedance 2.0.

Sources: [README.md:69-76](), [CLAUDE.md:57-58](), [.claude/skills/seedance-storyboard-generator/SKILL.md:87-93]()

---

## Section 2: Seedance Prompt (Timeline Format)

This is the primary instruction block submitted directly to Seedance 2.0. It follows a fixed structure.

**Diagram: Prompt Block Anatomy**

```mermaid
flowchart LR
    PROMPT["Seedance Prompt Block"]

    PROMPT --> LINE1["Line 1: 风格描述\n[style], [aspect ratio], [mood]"]
    PROMPT --> AXIS["时间轴 (Time Axis)\nOne block per 3-second segment"]
    PROMPT --> SOUND["【声音】\nmusic style + SFX + dialogue/narration"]
    PROMPT --> REF["【参考】\n@图片1 [role], @图片2 [role], ..."]

    AXIS --> T1["0-3s: camera move + scene establish + subject intro"]
    AXIS --> T2["3-6s: camera move + plot action"]
    AXIS --> T3["6-9s: camera move + conflict/climax"]
    AXIS --> T4["9-12s: camera move + transition"]
    AXIS --> T5["12-15s: camera move + closing frame"]
```

Sources: [CLAUDE.md:53-66](), [.claude/skills/seedance-storyboard-generator/SKILL.md:94-107](), [README.md:79-91]()

### Style Line

The first line of the prompt declares the global visual style, aspect ratio, and mood. It must use the same style prefix applied to all asset generation prompts in Stage 2, ensuring visual consistency across images and video.

Example:
```
水墨武侠风格，9:16竖屏，灰白墨黑色调
```

Sources: [README.md:80-81](), [CLAUDE.md:77-82]()

### Time Axis Blocks

Each block covers a 3-second window. The skill template defines five standard windows for a 15-second episode:

| Time Window | Narrative Role | Typical Content |
|---|---|---|
| `0-3s` | Scene establishment | Wide/overhead shot, location and atmosphere |
| `3-6s` | Subject introduction | Camera moves toward protagonist or key object |
| `6-9s` | Development / conflict | Action, dialogue moment, or confrontation |
| `9-12s` | Climax / transition | Emotional peak or pivot moment |
| `12-15s` | Closing frame | Resolution, hold on final image for continuity |

Each block specifies: a camera movement keyword, a scene description, and the primary action or emotional beat.

**Camera movement keywords used in time axis blocks:**

| Keyword | Effect |
|---|---|
| `推镜头` | Push in (zoom toward subject) |
| `拉镜头` | Pull back |
| `摇镜头` | Pan left/right |
| `移镜头` | Truck/dolly |
| `跟镜头` | Follow shot |
| `环绕镜头` | Orbit around subject |
| `升降镜头` | Crane up or down |
| `希区柯克变焦` | Dolly zoom (Hitchcock zoom) |
| `一镜到底` | Continuous single shot |
| `手持晃动` | Handheld shake |

Sources: [CLAUDE.md:93-103](), [README.md:128-138](), [.claude/skills/seedance-storyboard-generator/SKILL.md:112-113]()

### Sound Block (`【声音】`)

Specifies three audio components on a single line following `【声音】`:

1. **配乐风格** — music genre or mood (e.g., 古典琵琶, 低沉弦乐)
2. **音效** — ambient or event sound effects (e.g., 风声, 金属碰撞)
3. **对白/旁白** — spoken dialogue or narrator text (optional)

Sources: [CLAUDE.md:65](), [README.md:89]()

### Reference Block (`【参考】`)

Lists the `@图片X` tokens that correspond to the slot assignments in Section 1, each annotated with the role it plays in the shot.

```
【参考】@图片1 角色，@图片2 场景，@图片3 道具
```

Every `@图片X` token here must have a corresponding row in the asset slot table. Slots not referenced in the prompt body still occupy an upload position but do not influence generation.

Sources: [README.md:90](), [.claude/skills/seedance-storyboard-generator/SKILL.md:106-107](), [CLAUDE.md:57-67]()

---

## Section 3: End-Frame Description (`尾帧描述`)

This is a plain-text prose field that describes what the final frame of the episode looks like: character positions, lighting state, facial expression, environmental conditions, and any props in view.

**Purpose:** Seedance 2.0 episodes from Episode 2 onward are generated using the video extension mechanism (`将@视频1延长15s`). The writer of the next episode's prompt uses the `尾帧描述` from the previous file to ensure the opening frame of the new generation picks up visually where the prior episode ended.

**What it should contain:**

| Element | Example |
|---|---|
| Character position & pose | "林冲站在庙门前，右手握枪，面朝左" |
| Lighting & weather | "大雪纷飞，火光从庙内照出橙色光晕" |
| Camera framing | "中景，人物居中偏右" |
| Emotional expression | "面色凝重，眼神警惕" |
| Any active motion state | "衣袍随风飘动" |

Sources: [README.md:93-95](), [CLAUDE.md:66-67](), [.claude/skills/seedance-storyboard-generator/SKILL.md:109-110]()

---

## How Sections Cross-Reference Each Other

**Diagram: Cross-Reference Flow Within a Single `_分镜.md` File**

```mermaid
flowchart LR
    subgraph "素材上传清单"
        ROW1["图片1 → C01"]
        ROW2["图片2 → S03"]
        ROW3["图片3 → P01"]
    end

    subgraph "Seedance Prompt"
        REF["【参考】\n@图片1 角色\n@图片2 场景\n@图片3 道具"]
        AXIS["時間軸 blocks\n@图片1 used in 0-3s block"]
    end

    subgraph "尾帧描述"
        TAIL["Final frame state:\ncharacter + scene + lighting"]
    end

    subgraph "Next Episode File"
        NEXT["[Title]_E0X+1_分镜.md\nOpening prompt context"]
    end

    ROW1 -- "resolves" --> REF
    ROW2 -- "resolves" --> REF
    ROW3 -- "resolves" --> REF
    TAIL -- "informs" --> NEXT
```

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:86-114](), [README.md:65-95]()

---

## Quality Checklist Before Finalizing a Storyboard File

The skill defines the following verification steps before considering a storyboard file complete:

[.claude/skills/seedance-storyboard-generator/SKILL.md:126-131]()

| Check | What to verify |
|---|---|
| Asset reference coverage | Every `@图片X` in `【参考】` has a row in the slot table |
| Time axis completeness | Time blocks span the full 0–15 second range without gaps |
| Continuity linkage | `尾帧描述` describes the last frame; opening of next episode matches it |
| Camera sequence logic | Camera movements are ordered in a way that makes physical sense |
| Style prefix consistency | The style line matches the prefix used in `_素材清单.md` |

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:126-131]()

---

## Episode 1 vs. Episodes 2+

The storyboard structure is identical for all episodes, but the **Seedance Prompt opening line** changes for episodes 2 and beyond:

| Episode | Prompt prefix |
|---|---|
| 片头 (Intro) | Normal style line, new generation |
| E01 | Normal style line, new generation |
| E02–EN | `将@视频1延长15s` prepended before style line |

For episodes using video extension, the asset slot table also includes a video slot row mapping `视频1` to the prior episode's generated video file. The `尾帧描述` from the prior file provides the context for writing the opening time-axis block.

Full details of the chaining mechanism are covered in [Stage 4: Video Generation & Episode Chaining](#2.4).

Sources: [README.md:97-107](), [CLAUDE.md:70-75](), [.claude/skills/seedance-storyboard-generator/SKILL.md:113-114]()

---

# Page: Stage 4: Video Generation & Episode Chaining

# Stage 4: Video Generation & Episode Chaining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/seedance-storyboard-generator/references/seedance-manual.md
- README.md

</details>



This page covers the final production stage: how per-episode storyboard scripts are consumed by Seedance 2.0 to produce individual video clips, and how those clips are chained into a continuous multi-episode series using the platform's video extension feature.

For the structure and contents of the storyboard scripts themselves, see [Stage 3: Storyboard Script Generation](#2.3). For the prompt syntax reference used inside those scripts, see [Seedance 2.0 Prompt Reference](#4) and [Multimodal Inputs & References](#4.3).

---

## Overview

Each `[Title]_E0X_分镜.md` file produced in Stage 3 is a self-contained submission package for a single Seedance 2.0 generation job. From Episode 2 onward, the output video of the previous episode is re-uploaded as a video reference input and extended, forming a strictly linear chain.

**Episode generation chain:**

```
片头(新生成) → E01(新生成) → E02(延长E01) → E03(延长E02) → ... → E0N(延长E0N-1)
```

Sources: [README.md:98-107]()

---

## Submitting a Storyboard Script to Seedance 2.0

Each storyboard script contains three sections that map directly to Seedance 2.0 input fields. The operator must manually upload assets and copy the generated prompt.

**Diagram: Storyboard Script → Seedance 2.0 Input Mapping**

```mermaid
flowchart TD
    SB["[Title]_E0X_分镜.md"]

    SB --> AssetTable["素材清单\n(Asset Slot Table)"]
    SB --> Prompt["Seedance Prompt\n(Timeline Format)"]
    SB --> EndFrame["尾帧描述\n(End Frame Description)"]

    AssetTable --> Slot1["Upload slot: 图片1 → C0X image file"]
    AssetTable --> Slot2["Upload slot: 图片2 → S0X image file"]
    AssetTable --> Slot3["Upload slot: 图片3 → P0X image file"]

    Slot1 --> S2_img["Seedance 2.0\nImage Inputs (≤9)"]
    Slot2 --> S2_img
    Slot3 --> S2_img

    Prompt --> S2_text["Seedance 2.0\nText Prompt Field"]
    S2_text --> Output["Generated Video\n(15s clip)"]

    EndFrame --> NextEpisode["Next Episode\nOpening Prompt\nContinuity Reference"]
```

Sources: [README.md:66-95](), [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:6-19]()

### Step-by-Step Submission

| Step | Action | Notes |
|------|--------|-------|
| 1 | Open the episode's `_分镜.md` file | Locate the `素材清单` section |
| 2 | Upload each image file to the corresponding numbered slot | Up to 9 images total (`图片1`–`图片9`) |
| 3 | If extending a prior episode, upload that video as `@视频1` | Required for E02 and beyond |
| 4 | Copy the full Seedance Prompt into the Seedance 2.0 text field | Prompt references `@图片1`, `@图片2`, etc. |
| 5 | Set generation length to 15 seconds | "New added portion" length for extensions |
| 6 | Generate and download the output video | Save for use as `@视频1` in the next episode |

Sources: [README.md:99-103](), [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:146-155]()

---

## The `将@视频1延长15s` Extension Mechanism

Seedance 2.0 supports a video extension mode where an existing video is uploaded as a reference and the model generates a continuation. This is the primary mechanism for episode chaining.

The extension prompt prefix is:

```
将@视频1延长15s
```

This prefix is followed by the new episode's full timeline prompt. The platform reads `@视频1` as the uploaded prior-episode video, treats its final frame as the starting visual state, and generates 15 new seconds of content according to the new prompt.

**Diagram: Extension Prompt Structure**

```mermaid
flowchart LR
    PrevVideo["Previous episode\nvideo file\nuploaded as @视频1"]
    Prefix["将@视频1延长15s"]
    Timeline["【风格】...\n\n0-3秒: ...\n3-6秒: ...\n...\n\n【声音】...\n【参考】@图片1 @图片2 ..."]
    Output["New 15s\nvideo clip"]

    PrevVideo --> Prefix
    Prefix --> FullPrompt["Full Prompt\n(prefix + timeline)"]
    Timeline --> FullPrompt
    FullPrompt --> Output
```

Sources: [README.md:99-103](), [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:146-155]()

The `将@视频1延长15s` pattern is documented as Template 5 in the Seedance manual [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:146-155](). Key behavior:

- The generation **length parameter** in Seedance 2.0's UI should be set to the **new portion's duration** (e.g., 15s), not the total combined length.
- The model preserves the last visual state (characters, lighting, spatial layout) from the input video.
- Motion continuity is handled by the platform; the operator describes only what should happen in the new segment.

---

## The `尾帧描述` (End Frame Description)

Each storyboard script includes a `尾帧描述` section at the end. This is a written description of the exact visual state on the final frame of that episode's video.

Its purpose is to bridge episodes: when writing the **next** episode's storyboard prompt, the `尾帧描述` from the previous episode is used as the starting context for the opening shot description.

**Example flow for three episodes:**

```mermaid
sequenceDiagram
    participant E1 as "E01_分镜.md"
    participant V1 as "E01 video (@视频1)"
    participant E2 as "E02_分镜.md"
    participant V2 as "E02 video (@视频1)"
    participant E3 as "E03_分镜.md"

    E1->>V1: "Generate (new)"
    V1->>E1: "Record 尾帧描述"
    E1->>E2: "尾帧描述 informs opening shot"
    E2->>V2: "将@视频1延长15s + timeline prompt"
    V2->>E2: "Record 尾帧描述"
    E2->>E3: "尾帧描述 informs opening shot"
    E3->>E3: "将@视频1延长15s + timeline prompt"
```

Sources: [README.md:93-106]()

The `尾帧描述` itself is not passed mechanically to Seedance 2.0 — it is a human-readable record. The storyboard author (Claude Code, in Stage 3) reads the prior episode's `尾帧描述` and incorporates it into the opening seconds of the next episode's timeline prompt, ensuring the visual join is smooth.

---

## Episode Chaining: The Full Linear Chain

The chain is strictly sequential. No episode can be generated before its predecessor, because each episode's output video is a required input for the next.

**Diagram: Full Episode Chain**

```mermaid
flowchart LR
    PT["片头\n(新生成)"]
    E1["E01\n(新生成)"]
    E2["E02\n将@视频1延长15s"]
    E3["E03\n将@视频1延长15s"]
    EN["E0N\n将@视频1延长15s"]

    PT -->|"尾帧描述\n→ E01 opening"| E1
    E1 -->|"output video\nuploaded as @视频1"| E2
    E2 -->|"output video\nuploaded as @视频1"| E3
    E3 -->|"..."| EN
```

Sources: [README.md:105-107]()

| Episode | Generation Mode | Required Input | `@视频1` Source |
|---------|----------------|----------------|-----------------|
| 片头 (Intro) | New generation | Image assets only | — |
| E01 | New generation | Image assets + `尾帧描述` from 片头 | — |
| E02 | Extension | Image assets + E01 video | E01 output |
| E03 | Extension | Image assets + E02 video | E02 output |
| E0N | Extension | Image assets + E(N-1) video | E(N-1) output |

Sources: [README.md:99-107]()

---

## Platform Limits and Known Constraints

These constraints apply during the video generation stage and affect how prompts and assets should be prepared.

| Constraint | Limit | Implication |
|------------|-------|-------------|
| Image inputs per generation | ≤ 9 (`@图片1`–`@图片9`) | Asset slot table must stay within 9 entries |
| Video references per generation | ≤ 3, total ≤ 15s | Only one prior-episode video used in chaining |
| Audio references per generation | ≤ 3, total ≤ 15s | |
| Total multimodal file inputs | ≤ 12 | Combined across image + video + audio |
| Prompt length | ~300 chars recommended | Longer prompts show inconsistent instruction following |
| Real human face assets | Not supported | Character assets must be illustrated/stylized |
| Sensitive keywords | May silently block generation | Use binary search on prompt segments to isolate |

Sources: [README.md:120-126](), [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:14-19]()

---

## Handling Continuity Failures

When a visual join between episodes is not seamless, the recommended remedies are:

1. **Explicit transition instruction in the opening prompt segment.** Example: `画面渐暗过渡，天色从夜晚转为清晨`. [README.md:184-186]()
2. **Review and update `尾帧描述`.** If the prior episode's actual final frame differs from the written description, update the description before authoring the next storyboard.
3. **Re-generate the prior episode.** Because edits to existing videos have limited support on Seedance 2.0, most visual corrections require a full re-generation rather than in-place editing.

Sources: [README.md:183-186](), [README.md:123-124]()

---

# Page: The seedance-storyboard-generator Skill

# The seedance-storyboard-generator Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/seedance-storyboard-generator/SKILL.md
- CLAUDE.md
- README.md

</details>



This page documents the Claude Code custom skill defined in .claude/skills/seedance-storyboard-generator/SKILL.md: its invocation, input handling, user-confirmation flow, internal processing steps, and output files. For the broader five-stage production pipeline that this skill drives, see [Production Workflow](#2). For the Seedance 2.0 prompt format that the skill generates, see [Seedance 2.0 Prompt Reference](#4).

---

## What the Skill Is

The `seedance-storyboard-generator` skill is a Claude Code custom skill that automates the conversion of source narrative material into a full set of production-ready video assets. It encapsulates the entire authoring workflow: story analysis, script structuring, asset planning, and per-episode storyboard generation.

The skill is defined as a single markdown file at .claude/skills/seedance-storyboard-generator/SKILL.md. Claude Code reads this file as a behavioral specification when the skill is invoked.

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:1-8](), [README.md:140-148]()

---

## Invocation

The skill is invoked from the Claude Code command line using the `seedance` command, followed by the source material or a brief description:

```
❯ seedance   风云中聂风小时候的故事
```

Internally, Claude Code resolves this as:

```
/skill seedance-storyboard-generator
```

The skill's `description` field [.claude/skills/seedance-storyboard-generator/SKILL.md:3]() defines the trigger conditions:

> Use when user asks to: (1) Convert articles/stories into video scripts, (2) Generate Seedance 2.0 storyboard prompts, (3) Plan multi-episode AI video series, (4) Create character/scene/prop generation prompts for image models like Nana Banana Pro.

Sources: [README.md:141-148](), [CLAUDE.md:107-112](), [.claude/skills/seedance-storyboard-generator/SKILL.md:3]()

---

## Input Types

The skill recognizes two input categories:

| Input Type | Description | Skill Behavior |
|---|---|---|
| **Full text** | Complete novel, article, or story | Adapts and segments into episodes |
| **Outline** | Brief story concept or summary | Develops into full script |

The skill's Step 1 [.claude/skills/seedance-storyboard-generator/SKILL.md:14-27]() instructs Claude to determine the input type and extract:

- Protagonist(s) and key characters
- Central conflict and narrative arc
- Setting and world-building elements
- Key plot points and emotional beats

If the input is ambiguous or incomplete, the skill instructs Claude to ask clarifying questions before proceeding.

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:14-27]()

---

## Production Parameter Confirmation

Before generating any output, the skill requires confirming four parameters with the user. This step prevents inconsistency across all downstream outputs.

**Step 2 of the skill workflow** [.claude/skills/seedance-storyboard-generator/SKILL.md:29-38]():

| Parameter | Question | Examples |
|---|---|---|
| **Visual Style** | What visual style? | 写实 / 动画 / 水墨 / 科幻 / 复古 / 电影感 |
| **Duration** | Total runtime? | Standard: 20 episodes × 15s ≈ 5 minutes |
| **Target Platform** | Aspect ratio? | 16:9横屏 / 9:16竖屏 / 2.35:1电影宽屏 |
| **Tone** | Overall emotional tone? | 史诗 / 温馨 / 悬疑 / 欢快 / 忧伤 |

These parameters are then applied consistently to all asset generation prompts (via style prefix), all storyboard scripts (aspect ratio in every prompt header), and the episode emotional arc.

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:29-38]()

---

## Internal Workflow Steps

The skill defines a five-step sequential process:

**Skill Workflow: Input to Output**

```mermaid
flowchart TD
    A["Input\n(full text or outline)"] --> B["Step 1: Analyze Input\nExtract characters, conflict,\nsetting, plot points"]
    B --> C["Step 2: Confirm Production Parameters\nStyle, Duration, Platform, Tone"]
    C --> D["Step 3: Generate Four-Act Script\nTitle_剧本.md\n起承转合 structure"]
    D --> E["Step 4: Create Asset Generation Plan\nTitle_素材清单.md\nC/S/P numbered prompts"]
    E --> F["Step 5: Generate Storyboard Scripts\nTitle_E[XX]_分镜.md\nSeedance 2.0 format"]
    F --> G["Quality Assurance\nVerify @图片X refs,\ncontinuity, time coverage"]
```

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:10-134]()

### Step 3: Four-Act Script Structure

The script is organized into four acts following the 起承转合 (qǐ-chéng-zhuǎn-hé) structure [.claude/skills/seedance-storyboard-generator/SKILL.md:40-54]():

| Act | Chinese | Episodes | Narrative Function |
|---|---|---|---|
| Act 1 | 起 | Ep 1–5 | Introduction and inciting incident |
| Act 2 | 承 | Ep 6–10 | Rising action and complications |
| Act 3 | 转 | Ep 11–15 | Climax and confrontation |
| Act 4 | 合 | Ep 16–20 | Resolution and conclusion |

Each episode entry includes: episode number and title, duration (standard 15 seconds), emotional tone, key plot points, and beginning/ending frame descriptions for continuity.

### Step 4: Asset Generation Plan

Assets are categorized with a three-prefix system [.claude/skills/seedance-storyboard-generator/SKILL.md:56-80]():

| Category | Prefix | Range | Example |
|---|---|---|---|
| Characters | `C` | C01–C99 | `C01 叶青云·正面全身` |
| Scenes | `S` | S01–S99 | `S01 青锋山废墟` |
| Props | `P` | P01–P99 | `P01 青锋剑` |

Every asset prompt is prefixed with the confirmed visual style string. The skill notes that character differentiation must use distinct color schemes and visual markers [.claude/skills/seedance-storyboard-generator/SKILL.md:76-79]().

### Step 5: Storyboard Script Generation

For each episode the skill produces three components [.claude/skills/seedance-storyboard-generator/SKILL.md:83-114]():

**a. Asset Upload List** — maps `图片1`–`图片9` slots to asset IDs:

```
图片1: C01 (角色参考)
图片2: S03 (场景参考)
图片3: P01 (道具参考)
```

**b. Seedance Prompt (time-axis format)**:

```
[风格描述]，[画幅比例]，[整体氛围]

0-3s画面：[镜头运动]，[场景建立]，[主体引入]
3-6s画面：[镜头运动]，[情节发展]，[动作描述]
6-9s画面：[镜头运动]，[高潮/冲突]，[情绪爆发]
9-12s画面：[镜头运动]，[转折/过渡]
12-15s画面：[镜头运动]，[结尾/落版]

【声音】[配乐风格] + [音效] + [对白/旁白]

【参考】@图片1 [用途]，@图片2 [用途]...
```

**c. Ending Frame Description (`尾帧描述`)** — records the final frame's visual state for use as the next episode's opening frame.

For episode 2 onward, the prompt begins with `将@视频1延长15s`, and the previous episode's video file is uploaded as the `@视频1` reference slot.

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:83-114](), [README.md:97-107]()

---

## Output Files

**Skill File-to-Output Mapping**

```mermaid
flowchart LR
    SKILL["SKILL.md\n(skill definition)"]

    SKILL --> F1["Title_剧本.md\nFour-act script\nwith episode breakdown"]
    SKILL --> F2["Title_素材清单.md\nAll C/S/P asset\ngeneration prompts"]
    SKILL --> F3["Title_E01_分镜.md\nEpisode 1 storyboard"]
    SKILL --> F4["Title_E02_分镜.md\nEpisode 2 storyboard"]
    SKILL --> FN["Title_E[XX]_分镜.md\n..."]

    F1 -->|"narrative structure"| F3
    F2 -->|"asset IDs for @图片X refs"| F3
    F3 -->|"尾帧描述 feeds"| F4
    F4 -->|"尾帧描述 feeds"| FN
```

| File | Naming Pattern | Contents |
|---|---|---|
| Script | `[Title]_剧本.md` | Four-act structure, 20 episodes, emotional arc |
| Asset list | `[Title]_素材清单.md` | Numbered C/S/P prompts with style prefix |
| Storyboard (per episode) | `[Title]_E[XX]_分镜.md` | Asset slot table, Seedance prompt, `尾帧描述` |

The skill also supports outputting all episode storyboards in a single combined file [.claude/skills/seedance-storyboard-generator/SKILL.md:122]().

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:116-123](), [README.md:51-55](), [CLAUDE.md:41-43]()

---

## Quality Assurance Checks

Before finalizing output, the skill specifies four verification checks [.claude/skills/seedance-storyboard-generator/SKILL.md:126-131]():

1. All `@图片X` references in storyboard prompts have a corresponding asset ID in the asset list.
2. Episode-to-episode continuity: each episode's opening matches the prior episode's `尾帧描述`.
3. The time-axis coverage spans the full 15 seconds (0–15s).
4. Camera movements are feasible and logically sequenced.

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:126-131]()

---

## Common Pitfalls

The skill documents four known failure modes [.claude/skills/seedance-storyboard-generator/SKILL.md:143-148]():

| Pitfall | Details |
|---|---|
| **Sensitive words** | Seedance may reject prompts containing certain terms (e.g., "江湖人士"). Use alternative phrasing. |
| **Over-complex prompts** | Prompts exceeding ~300 words have inconsistent instruction following. Prefer concise descriptions. |
| **Missing continuity** | Failing to document `尾帧描述` breaks visual continuity at episode joins. |
| **Inconsistent style** | All asset generation prompts must use the same style prefix string confirmed in Step 2. |

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:143-148](), [README.md:119-126]()

---

## Reference Material Used by the Skill

The skill references additional files at the path [.claude/skills/seedance-storyboard-generator/SKILL.md:132-141]():

| File | Purpose |
|---|---|
| `references/seedance-manual.md` | Full Seedance 2.0 prompt patterns, 16 video-type templates, camera keywords, atmosphere keywords, multimodal `@` syntax |
| `references/故事转视频脚本-转换工具.md` | Story-to-script adaptation template |

For a full reference guide on the Seedance 2.0 prompt format itself, see [Seedance 2.0 Prompt Reference](#4).

Sources: [.claude/skills/seedance-storyboard-generator/SKILL.md:132-141](), [README.md:151-154](), [CLAUDE.md:115-118]()

---

# Page: Seedance 2.0 Prompt Reference

# Seedance 2.0 Prompt Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/seedance-storyboard-generator/references/seedance-manual.md
- docs/structured-prompt.md

</details>



This page documents the prompt format, guidance process, and quality criteria for writing prompts targeting the **Seedance 2.0** video generation platform. It is derived from the reference material stored at [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md]() (mirrored at [docs/structured-prompt.md]()).

This page covers the core prompt structure and the process used to build a prompt from scratch. For the full catalog of prompt templates by video type, see [Prompt Templates](#4.1). For camera movement and atmosphere keywords, see [Camera Language & Atmosphere Keywords](#4.2). For how to attach images, videos, and audio files using `@`-references, see [Multimodal Inputs & References](#4.3). For how these prompts fit into the overall storyboard generation workflow, see [Production Workflow](#2).

---

## Platform Capabilities & Limits

Before constructing a prompt, it is important to understand what Seedance 2.0 accepts as input and what it does not support.

| Capability | Detail |
|---|---|
| Reference images | Up to **9** images per generation (first frame, last frame, character, scene references) |
| Reference videos | Up to **3** videos, total duration **≤ 15 seconds** |
| Reference audio | Up to **3** audio files, total duration **≤ 15 seconds** |
| Total file limit | **12 files** maximum across all types |
| Video extension | Extend an existing video: `将@视频1延长Xs` |
| Video editing | Modify an existing video's plot or camera work |
| Lip-sync / spoken word | Generate talking-head video synced to an audio track |
| Text description | Natural language prompt |

| Restriction | Detail |
|---|---|
| ❌ Realistic human faces | Not supported as reference material |
| 💰 Video references | Consume more generation credits than image references |

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:6-19]()

---

## Standard Prompt Formula

Every Seedance 2.0 prompt is composed of four labeled sections. This is the base structure that all templates extend.

**Prompt structure diagram:**

```mermaid
flowchart TD
    P["Seedance 2.0 Prompt"]

    P --> S1["【风格】\nStyle block\nvisual style, duration, aspect ratio, atmosphere"]
    P --> S2["【时间轴】\nTimeline block\none line per time segment:\n0-Xs: [shot] + [scene] + [action] + [effect]"]
    P --> S3["【声音】\nSound block\nmusic style + sound effects + dialogue"]
    P --> S4["【参考】\nReference block\n@图片N role, @视频N role, @音频N role"]
```

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:71-83]()

### Formula Skeleton

```
【风格】_____风格，_____秒，_____比例，_____氛围

【时间轴】
0-X秒：[镜头] + [画面] + [动作] + [特效]
X-Y秒：[镜头] + [画面] + [动作] + [特效]
...

【声音】_____配乐 + _____音效 + _____对白

【参考】@图片1 _____，@视频1 _____
```

Each `[镜头]` (shot) entry inside `【时间轴】` follows this pattern:

| Position | Element | Example |
|---|---|---|
| 1st | Camera movement | `推镜头`, `环绕镜头`, `跟随镜头` |
| 2nd | Scene / subject | `街道，行人稀少` |
| 3rd | Action | `男人缓慢走近，停在门口` |
| 4th | Effect (optional) | `体积光穿透雾气` |

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:72-83]()

---

## Step-by-Step Guidance Process

The reference material defines a three-step process for building a complete prompt. This process is what the skill in [The seedance-storyboard-generator Skill](#3) uses internally when working with a user.

**Process flow:**

```mermaid
flowchart LR
    U(["User idea"])

    subgraph Step1["第一步: Understand the idea"]
        Q1["What story?"]
        Q2["Duration? (4-15s, default 15s)"]
        Q3["Available reference assets?"]
    end

    subgraph Step2["第二步: Extract details"]
        N["Narrative arc\n起承转合"]
        V["Visual style\n写实/动画/水墨/科幻"]
        C["Camera language\n推/拉/摇/移/跟/环绕"]
        A["Action & rhythm\n舒缓/急促/卡点"]
        S["Sound design\n配乐/音效/对白"]
    end

    subgraph Step3["第三步: Build timeline"]
        T["0-3s: opening shot, establish scene"]
        T2["3-6s: develop subject / conflict"]
        T3["6-10s: climax, key action / emotion"]
        T4["10-13s: pivot / transition"]
        T5["13-15s: closing / title card"]
    end

    U --> Step1 --> Step2 --> Step3
    Step3 --> P(["Complete prompt"])
```

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:23-66]()

### Detail Questions by Category

When in Step 2, the following questions are used to fill in the four prompt sections:

**Content narrative (→ `【时间轴】`)**
- What is the four-act structure (起承转合)?
- What are the key plot beats?
- Which characters or subjects are needed?
- Is there dialogue or voiceover?

**Visual style (→ `【风格】`)**
- Overall style: `写实` / `动画` / `水墨` / `科幻` / `复古` / `电影感`?
- Color tone: `明亮` / `昏暗` / `暖色` / `冷色` / `黑白`?
- Aspect ratio: `9:16` (vertical) / `16:9` (horizontal) / `2.35:1` (cinematic)?

**Camera language (→ `【时间轴】` shot entries)**
- Shot size progression: `远景→全景→中景→近景→特写`?
- Camera movement: `推/拉/摇/移/跟/环绕/升降/希区柯克变焦`?
- Transitions: `硬切` / `渐变` / `匹配剪辑` / `特效转场`?

**Sound design (→ `【声音】`)**
- Music style: `激昂` / `温馨` / `悬疑` / `欢快` / `史诗`?
- Effects: environment sound / action SFX / special FX?
- Dialogue tone and language?

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:31-57]()

---

## Quality Criteria for Well-Formed Prompts

The reference document defines these as the characteristics of a high-quality prompt:

[.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:492-499]()

| Criterion | What it means |
|---|---|
| ✅ Clear timeline (`0-X秒`) | Every shot is assigned a specific time window |
| ✅ Explicit camera language | Camera movement verb (`推/拉/摇/移`) appears in each shot entry |
| ✅ Specific action descriptions | What exactly moves, and how, is described concretely |
| ✅ Properly formatted `@` references | Each attached asset is cited by name with a stated role |
| ✅ Complete sound design | All three sub-elements (music, SFX, dialogue) are addressed |
| ✅ Asset references clearly labeled | Each `@图片N` / `@视频N` has an explicit purpose annotation |

---

## Output Format

When the skill generates a finished prompt, the final output includes four parts beyond the raw prompt text:

[.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:481-489]()

1. **理解确认** — Confirmation of the understood story content.
2. **分镜提示词** — The complete prompt, ready to paste into Seedance 2.0.
3. **素材建议** — Recommendations for what reference assets to upload.
4. **使用提示** — Instructions on how to use the `@素材名` syntax in the platform's upload slots.

---

## Relationship to Other Repository Files

The Seedance 2.0 prompt reference material appears in two locations in the repository. Both files are identical in content.

```mermaid
graph TD
    A[".claude/skills/seedance-storyboard-generator/references/seedance-manual.md"]
    B["docs/structured-prompt.md"]

    A -- "identical content" --> B

    A -- "loaded by" --> SKILL[".claude/skills/seedance-storyboard-generator/SKILL.md"]
    B -- "standalone reference" --> USER["User / developer reference"]

    SKILL -- "invoked via 'seedance' command" --> CC["Claude Code"]
    CC -- "generates prompts for" --> S2["Seedance 2.0 platform"]
```

The skill file at [.claude/skills/seedance-storyboard-generator/SKILL.md]() references `seedance-manual.md` to inform how it structures its prompt output. The `docs/structured-prompt.md` copy serves as a standalone reference for readers of the repository.

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:1-500](), [docs/structured-prompt.md:1-500]()

---

# Page: Prompt Templates

# Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/seedance-storyboard-generator/references/seedance-manual.md
- docs/structured-prompt.md

</details>



This page catalogs all named prompt templates available for Seedance 2.0 video generation. Each template provides a pre-structured skeleton for a specific video production context. The templates are defined in both [`docs/structured-prompt.md`]() and [`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md`]() (the two files are identical in content).

For the standard four-section prompt formula (`【风格】`, `【时间轴】`, `【声音】`, `【参考】`) that all templates follow, see [Seedance 2.0 Prompt Reference](#4). For camera movement keywords and atmosphere keywords, see [Camera Language & Atmosphere Keywords](#4.2). For `@`-reference syntax used in the `【参考】` section, see [Multimodal Inputs & References](#4.3).

---

## Template Index

There are 15 named templates. Template 13 is absent from the source files; numbering jumps from 12 to 14.

| # | Chinese Name | English Label | Primary Use Case |
|---|---|---|---|
| 1 | 叙事故事类 | Narrative Story | Scene-by-scene story with character arcs |
| 2 | 产品展示类 | Product Display | Commercial product reveal with branding outro |
| 3 | 角色动作类 | Character Action | Martial arts, dance, stunt showcases |
| 4 | 风景旅拍类 | Landscape Travel | Environment / location walkthrough |
| 5 | 视频延长/续拍 | Video Extension | Seamlessly extending an existing generated clip |
| 6 | 视频编辑/改剧情 | Video Editing | Modifying or overturning an existing clip's plot |
| 7 | 情感冲突类 | Emotional Conflict | Two-character confrontation with dialogue |
| 8 | 产品动效展示类 | Product Motion | UI / app promo with animated screen transitions |
| 9 | 空间漫游类 | Spatial Roaming | Immersive walkthrough of an interior space |
| 10 | 角色对战类 | Character Battle | Two-figure combat with action reference video |
| 11 | 口播类 | Spoken Word | Lip-sync video driven by an audio track |
| 12 | 音乐卡点类 | Music Beat | Image sequence cut to audio beat points |
| 14 | 战争场景类 | War Scene | Tactical combat with handheld-camera aesthetic |
| 15 | 长镜头追踪类 | Long Tracking Shot | High-speed projectile/object tracking shot |
| 16 | 伪纪录片类 | Mock Documentary | Vlog-style comedy with a reveal/twist ending |

Sources: [`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:85-332`](), [`docs/structured-prompt.md:85-332`]()

---

## Standard Prompt Formula

All templates are built on a common four-section skeleton defined at [`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:72-83`]():

```
【风格】_____风格，_____秒，_____比例，_____氛围

【时间轴】
0-X秒：[镜头] + [画面] + [动作] + [特效]
X-Y秒：[镜头] + [画面] + [动作] + [特效]
...

【声音】_____配乐 + _____音效 + _____对白

【参考】@图片1 _____，@视频1 _____
```

Each template specializes this structure for its context. The timeline segment `[镜头] + [画面] + [动作] + [特效]` is the unit that maps directly to Seedance 2.0's shot-level input.

---

## Template Anatomy Diagram

**Diagram: Standard Prompt Sections and Their Roles**

```mermaid
flowchart TD
    subgraph "Standard Prompt (seedance-manual.md §三)"
        F["【风格】\nStyle / duration / aspect ratio / mood"]
        T["【时间轴】\nTimeline: per-shot descriptions\n0-Xs: camera + scene + action + effect"]
        S["【声音】\nMusic + SFX + dialogue"]
        R["【参考】\n@图片N / @视频N / @音频N references"]
    end

    F --> T
    T --> S
    S --> R

    R --> S2[("Seedance 2.0\ninput slots")]
    F --> S2
    T --> S2
```

Sources: [`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:72-83`]()

---

## Template-to-File Mapping Diagram

**Diagram: Template numbers mapped to source file sections**

```mermaid
graph LR
    subgraph "seedance-manual.md (=docs/structured-prompt.md)"
        T1["模板一 line 85"]
        T2["模板二 line 101"]
        T3["模板三 line 116"]
        T4["模板四 line 131"]
        T5["模板五 line 146"]
        T6["模板六 line 157"]
        T7["模板七 line 170"]
        T8["模板八 line 193"]
        T9["模板九 line 212"]
        T10["模板十 line 230"]
        T11["模板十一 line 247"]
        T12["模板十二 line 265"]
        T14["模板十四 line 279"]
        T15["模板十五 line 297"]
        T16["模板十六 line 317"]
    end

    T1 --- L1["Narrative Story"]
    T2 --- L2["Product Display"]
    T3 --- L3["Character Action"]
    T4 --- L4["Landscape Travel"]
    T5 --- L5["Video Extension"]
    T6 --- L6["Video Editing"]
    T7 --- L7["Emotional Conflict"]
    T8 --- L8["Product Motion"]
    T9 --- L9["Spatial Roaming"]
    T10 --- L10["Character Battle"]
    T11 --- L11["Spoken Word"]
    T12 --- L12["Music Beat"]
    T14 --- L14["War Scene"]
    T15 --- L15["Long Tracking Shot"]
    T16 --- L16["Mock Documentary"]
```

Sources: [`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:85-332`]()

---

## Template Details

### Template 1 — Narrative Story (叙事故事类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:85-99`]()

The general-purpose story template. Uses a five-beat timeline structure.

| Section | Purpose |
|---|---|
| `【风格】` | `电影级写实/动画/水墨/科幻风格` |
| `【时长】` | 15 seconds default |
| `【画幅】` | `16:9 / 9:16 / 2.35:1` |
| 0–3s | Establishing shot, scene setup, subject introduction |
| 3–7s | Development, action |
| 7–11s | Climax / conflict, emotional peak |
| 11–13s | Turn / transition |
| 13–15s | Closing / title card |
| `【参考】` | `@图片1` as first frame; `@视频1` for camera reference |

---

### Template 2 — Product Display (产品展示类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:101-114`]()

Commercial product reveal with mandatory branding outro.

| Section | Content |
|---|---|
| 0–2s | Attention hook: close-up or suspense |
| 2–5s | Full product shot, orbiting/push-pull camera |
| 5–8s | Material/craft detail close-up |
| 8–12s | Product in context / usage scenario |
| 12–15s | Brand logo, slogan |
| `【声音】` | `大气恢宏/轻快时尚/科技感` score |
| `【参考】` | `@图片1` product appearance; `@图片2` material reference |

---

### Template 3 — Character Action (角色动作类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:116-129`]()

For martial arts, dance, or stunt sequences centered on a single character.

| Section | Content |
|---|---|
| 0–3s | Character reveal, pose or slow reveal |
| 3–6s | Action prep stance |
| 6–11s | Core action (combat / dance / stunt) |
| 11–13s | Action close, pose freeze |
| 13–15s | Effects / atmosphere strengthening |
| `【参考】` | `@图片1` character design; `@视频1` action reference |

---

### Template 4 — Landscape Travel (风景旅拍类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:131-144`]()

Environment walkthrough with cinematic or documentary aesthetic.

| Section | Content |
|---|---|
| 0–3s | Wide establishing shot, full environment |
| 3–6s | Medium push-in, introduce subject or detail |
| 6–10s | Multi-angle cuts showing different facets |
| 10–13s | Close-up details, light/shadow changes |
| 13–15s | Return to wide shot or poetic close |
| `【参考】` | `@图片1-5` scene references (up to 5 images) |

---

### Template 5 — Video Extension (视频延长/续拍)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:146-155`]()

The template used for all episodes after the first in the storyboard pipeline (see [Episode Continuity Chain](#2.4)).

```
将@视频1延长X秒（生成长度选择X秒）

延续前视频的风格和主体：
0-X秒：[新内容描述]，与前视频无缝衔接
...

【要求】保持角色一致性，动作连贯流畅
```

**Important:** The duration specified in the generation interface must be the *new* portion only, not the total length.

---

### Template 6 — Video Editing / Plot Reversal (视频编辑/改剧情)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:157-167`]()

Modifies an existing clip using directive tags rather than a timeline.

| Tag | Meaning |
|---|---|
| `【保留】` | Elements to keep from the source video |
| `【修改】` | Specific moments to alter |
| `【颠覆】` | Full narrative reversal description |
| `【要求】` | Continuity constraint |

---

### Template 7 — Emotional Conflict (情感冲突类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:170-191`]()

Two-character confrontation with inline dialogue. Extends the base formula with a `【角色】` block and per-segment `【对白】` lines.

| Section | Content |
|---|---|
| `【角色】` | `[角色1] VS [角色2]` character definitions |
| 0–3s | Conflict opening, character interaction + `【对白】` |
| 3–7s | Revelation, key prop + `【对白】` |
| 7–12s | Emotional peak, character reactions + `【对白】` |
| 12–15s | Freeze / fade, emotional continuation |
| `【参考】` | `@图片1` character 1; `@图片2` character 2 |

---

### Template 8 — Product Motion Display (产品动效展示类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:193-210`]()

UI / app promotion. Offers two sub-variants:

- **Single image:** `基于@图片1生成产品动效展示视频` — smooth camera moves across the single UI screenshot.
- **Multi-image:** Assembles multiple `@图片N` UI screens into a multi-shot promo with voiceover and transitions.

Requires a product description block: `[产品名称]是一款[产品类型]，让[核心价值]。提供了[功能1]、[功能2]、[功能3]等。`

---

### Template 9 — Spatial Roaming (空间漫游类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:212-228`]()

Immersive interior walkthrough driven by a floor plan and storyboard image.

```
基于@图片2设计稿分镜和@图片1平面图，生成一段沉浸式的空间参观视频，
严格按照@图片2的分镜顺序生成视频，模拟真实参观的行走路线，
可以切镜头，注意自然光线变化和材质质感
```

The template also includes a secondary prompt (given to an image generation model) for producing the storyboard image (`@图片2`) from the floor plan (`@图片1`).

| Reference | Role |
|---|---|
| `@图片1` | Floor plan |
| `@图片2` | Storyboard panel sequence image |

---

### Template 10 — Character Battle (角色对战类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:230-245`]()

Two-figure combat. Offers a minimal and a detailed variant.

- **Basic:** `角色1与角色2在[场景]中进行对战`
- **Detailed:** Explicitly references `@视频1` for movement style.

> **Copyright note:** Use generic labels `Figure 1`, `Figure 2` instead of real character names to avoid generation refusals.

| Reference | Role |
|---|---|
| `@图片1` | Character 1 appearance |
| `@图片2` | Character 2 appearance |
| `@视频1` | Action / camera movement reference |

---

### Template 11 — Spoken Word (口播类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:247-263`]()

Generates a lip-synced talking-head video from a character image and an audio track.

```
使用@图片1的人物和环境，然后使用@音频1作为人物的声音内容，
生成一个口播视频，需要加上字幕，适当的给@音频1一些情感表现让他更真实和激动。
```

Supports emotion modifiers (激动 / 平静 / 悲伤) and long-video extension.

| Reference | Role |
|---|---|
| `@图片1` | Character portrait + background |
| `@音频1` | Audio track providing speech content |

---

### Template 12 — Music Beat (音乐卡点类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:265-276`]()

Cuts a sequence of images to the beat of a music track.

```
将图片@图N...@图1依次按顺序，卡入@音频1的卡点中
```

No explicit timeline is needed; beat alignment is specified implicitly through the image order and the audio reference.

| Reference | Role |
|---|---|
| `@图片1–N` | Image sequence in desired display order |
| `@音频1` | Background music with beat points |

---

### Template 14 — War Scene (战争场景类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:279-295`]()

Tactical combat with handheld-camera aesthetic. Uses `2.35:1` widescreen.

| Section | Content |
|---|---|
| `【风格】` | `电影级写实，手持镜头质感，紧张压抑氛围` |
| `【画幅】` | `2.35:1` |
| 0–4s | Low-angle entry, environment establishment |
| 4–8s | Conflict eruption, rapid camera movement |
| 8–12s | Advance into new area, light change |
| 12–15s | Elevated overview, camera pulls out |
| `【参考】` | `@图片1-2` scene references |

---

### Template 15 — Long Tracking Shot (长镜头追踪类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:297-315`]()

High-speed object tracking with motion blur. Uses `2.35:1` widescreen.

| Section | Content |
|---|---|
| 0–2s | Scene establish, subject prep, close-up detail |
| 2–3s | Action initiation, close-up of key part |
| 3–5s | Release, frame shake |
| 5–12s | Camera locks onto projectile/object, tracks trajectory, background motion blur |
| 12–15s | Impact, close-up result, freeze frame, fade |
| `【声音】` | Release SFX + flight SFX + impact SFX |

---

### Template 16 — Mock Documentary (伪纪录片类)

[`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:317-332`]()

Vlog/found-footage style with a comedic twist ending. Uses `9:16` portrait.

| Section | Content |
|---|---|
| `【风格】` | `伪纪录片（Vlog Style），超写实主义，固定机位实拍感，自然光` |
| `【主角】` | Character definition block |
| 0–6s | Ordinary activity, normal state established |
| 6–11s | Anomaly appears, high-energy moment |
| 11–15s | Protagonist reaction, comedic freeze-frame ending |
| `【参考】` | `@图片1` protagonist appearance |

---

## Template Selection Guide

**Diagram: Choosing a template by production scenario**

```mermaid
flowchart TD
    Q1{"Input type?"}

    Q1 -->|"Existing video"| Q2{"Goal?"}
    Q1 -->|"Images + audio"| Q3{"Primary content?"}
    Q1 -->|"Images only"| Q4{"Subject type?"}
    Q1 -->|"Text description"| Q5{"Genre?"}

    Q2 -->|"Extend duration"| T5["Template 5\n视频延长/续拍"]
    Q2 -->|"Change plot"| T6["Template 6\n视频编辑/改剧情"]

    Q3 -->|"Lip sync"| T11["Template 11\n口播类"]
    Q3 -->|"Beat cuts"| T12["Template 12\n音乐卡点类"]

    Q4 -->|"Product / UI"| Q6{"Single or multi?"}
    Q4 -->|"Interior space"| T9["Template 9\n空间漫游类"]
    Q4 -->|"Characters"| T10["Template 10\n角色对战类"]

    Q6 -->|"Single"| T8a["Template 8 single\n产品动效展示类"]
    Q6 -->|"Multiple screens"| T8b["Template 8 multi\n产品动效展示类"]

    Q5 -->|"Narrative / drama"| T1["Template 1\n叙事故事类"]
    Q5 -->|"Emotional confrontation"| T7["Template 7\n情感冲突类"]
    Q5 -->|"Action / martial arts"| T3["Template 3\n角色动作类"]
    Q5 -->|"Landscape"| T4["Template 4\n风景旅拍类"]
    Q5 -->|"War / combat"| T14["Template 14\n战争场景类"]
    Q5 -->|"Tracking shot"| T15["Template 15\n长镜头追踪类"]
    Q5 -->|"Comedy / mockdoc"| T16["Template 16\n伪纪录片类"]
    Q5 -->|"Product commercial"| T2["Template 2\n产品展示类"]
```

Sources: [`.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:85-332`](), [`docs/structured-prompt.md:85-332`]()

---

# Page: Camera Language & Atmosphere Keywords

# Camera Language & Atmosphere Keywords

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/structured-prompt.md

</details>



This page is a reference for the camera movement keywords and atmosphere/mood keywords available for use when constructing Seedance 2.0 prompts. These keywords are used primarily inside the `【时间轴】` and `【风格】` sections of the standard prompt formula.

This page documents vocabulary only. For the overall prompt formula structure, see [Seedance 2.0 Prompt Reference](#4). For the specific prompt templates that use these keywords, see [Prompt Templates](#4.1). For how `@`-references to images and videos attach to a prompt, see [Multimodal Inputs & References](#4.3).

---

## Where These Keywords Appear

Both keyword sets are defined in `docs/structured-prompt.md` and summarized in `README.md`. They slot into specific sections of the standard prompt formula.

**Prompt formula (abbreviated):**

```
【风格】___风格，___秒，___比例，___氛围       ← atmosphere keywords
【时间轴】
0-Xs：[镜头] + [画面] + [动作] + [特效]      ← camera keywords
【声音】...
【参考】...
```

**Diagram: Keyword Categories and Their Positions in the Prompt Structure**

```mermaid
flowchart TD
    PM["Prompt Formula\ndocs/structured-prompt.md"]

    PM --> FG["【风格】section"]
    PM --> SZ["【时间轴】section"]

    FG --> AT["Atmosphere Keywords"]
    SZ --> CK["Camera Keywords"]

    AT --> LT["Lighting\n逆光 侧光 顶光 剪影 etc."]
    AT --> CT["Color Tone\n暖色调 冷色调 赛博朋克 etc."]
    AT --> TX["Texture\n电影级 水墨感 油画感 etc."]
    AT --> EM["Emotion\n温馨 紧张 悬疑 史诗 etc."]

    CK --> MV["Movement\n推镜头 拉镜头 摇 移 etc."]
    CK --> SP["Special\n希区柯克变焦 一镜到底 etc."]
    CK --> HD["Handheld\n手持晃动"]
```

Sources: [docs/structured-prompt.md:71-83](), [README.md:65-92]()

---

## Camera Language Keywords

Camera movement keywords (`运镜关键词`) are placed at the start of each time-segment line inside `【时间轴】`. The system recognizes both short-form and descriptive-form variants.

**Diagram: Camera Keyword Taxonomy (from `docs/structured-prompt.md` 镜头语言速查表)**

```mermaid
graph TD
    CK["Camera Keywords\n运镜关键词"]

    CK --> PUSH["Push / Pull\n推 / 拉"]
    CK --> LATERAL["Lateral Motion\n摇 / 横移"]
    CK --> FOLLOW["Follow\n跟随"]
    CK --> ORBIT["Orbit\n环绕"]
    CK --> VERT["Vertical\n升 / 降"]
    CK --> FX["Special Effects\n特效"]
    CK --> HAND["Handheld\n手持"]

    PUSH --> P1["推镜头"]
    PUSH --> P2["缓慢推近"]
    PUSH --> P3["急速推进"]
    PUSH --> P4["拉镜头"]
    PUSH --> P5["逐渐拉远"]

    LATERAL --> L1["左摇"]
    LATERAL --> L2["右摇"]
    LATERAL --> L3["横移"]

    FOLLOW --> F1["跟随镜头"]
    FOLLOW --> F2["跟拍"]

    ORBIT --> O1["环绕镜头"]
    ORBIT --> O2["360度旋转"]

    VERT --> V1["升镜头"]
    VERT --> V2["降镜头"]
    VERT --> V3["俯冲"]

    FX --> X1["希区柯克变焦"]
    FX --> X2["一镜到底"]

    HAND --> H1["手持晃动"]
```

Sources: [docs/structured-prompt.md:336-348](), [README.md:127-138]()

### Quick-Reference Table

The table below merges entries from `README.md` (lines 127–138) and `docs/structured-prompt.md` (lines 338–348).

| Category | Keywords | Cinematic Purpose |
|---|---|---|
| Push in | `推镜头` / `缓慢推近` / `急速推进` | Emphasize subject; build tension |
| Pull out | `拉镜头` / `逐渐拉远` | Reveal environment; create distance |
| Lateral | `左摇` / `右摇` / `横移` | Pan across scene; horizontal reveal |
| Follow | `跟随镜头` / `跟拍` | Track moving subject |
| Orbit | `环绕镜头` / `360度旋转` | Full 360° subject showcase |
| Vertical | `升镜头` / `降镜头` / `俯冲` | Upward/downward reveal |
| Hitchcock zoom | `希区柯克变焦` | Background compression/stretching |
| One-shot | `一镜到底` | Continuous shot without cuts |
| Handheld | `手持晃动` | Documentary realism; tension |

Sources: [docs/structured-prompt.md:338-348](), [README.md:127-138]()

### Shot Scale (景别)

Shot scale terms appear in the `【时间轴】` body, typically paired with a camera movement keyword. These are referenced in `docs/structured-prompt.md` section 二.3 and throughout the example prompts.

| Chinese Term | English Equivalent | Typical Use |
|---|---|---|
| `远景` | Extreme wide | Establishing environment |
| `全景` | Wide / full shot | Character in full context |
| `中景` | Medium shot | Character action / dialogue |
| `近景` | Medium close-up | Facial expression detail |
| `特写` | Close-up | Object / eye detail |
| `微距特写` | Macro | Extreme product/texture detail |
| `低角度视角` | Low-angle | Imposing subject presence |
| `高空俯拍` | High aerial | Scene overview |

Sources: [docs/structured-prompt.md:43-47](), [docs/structured-prompt.md:408-434]()

---

## Atmosphere Keywords

Atmosphere keywords (`氛围关键词`) appear in the `【风格】` line and, where needed, in individual time-segment descriptions. They are organized into four sub-categories in `docs/structured-prompt.md` (section 五, lines 351–364).

**Diagram: Atmosphere Keyword Categories (from `docs/structured-prompt.md` 氛围关键词库)**

```mermaid
graph LR
    AK["Atmosphere Keywords\n氛围关键词库\ndocs/structured-prompt.md lines 351-364"]

    AK --> LT["Lighting\n光影"]
    AK --> CT["Color Tone\n色调"]
    AK --> TX["Texture\n质感"]
    AK --> EM["Emotion\n情绪"]

    LT --> L1["逆光"]
    LT --> L2["侧光"]
    LT --> L3["顶光"]
    LT --> L4["伦勃朗光"]
    LT --> L5["剪影"]
    LT --> L6["轮廓光"]
    LT --> L7["体积光"]
    LT --> L8["丁达尔效应"]

    CT --> C1["暖色调"]
    CT --> C2["冷色调"]
    CT --> C3["高饱和"]
    CT --> C4["低饱和"]
    CT --> C5["黑白"]
    CT --> C6["赛博朋克"]
    CT --> C7["复古胶片"]

    TX --> T1["电影级"]
    TX --> T2["纪录片风格"]
    TX --> T3["广告质感"]
    TX --> T4["MV风格"]
    TX --> T5["油画感"]
    TX --> T6["水墨感"]

    EM --> E1["温馨"]
    EM --> E2["紧张"]
    EM --> E3["悬疑"]
    EM --> E4["欢快"]
    EM --> E5["忧伤"]
    EM --> E6["史诗"]
    EM --> E7["治愈"]
    EM --> E8["惊悚"]
```

Sources: [docs/structured-prompt.md:351-364]()

### Lighting Keywords (`光影`)

| Keyword | Description |
|---|---|
| `逆光` | Backlight; subject silhouetted against light source |
| `侧光` | Side lighting; strong shadow/highlight contrast |
| `顶光` | Top-down light; dramatic overhead illumination |
| `伦勃朗光` | Rembrandt lighting; triangle shadow on cheek |
| `剪影` | Full silhouette; subject entirely dark |
| `轮廓光` | Rim / halo light; edge separation from background |
| `体积光` | Volumetric light; visible light rays in atmosphere |
| `丁达尔效应` | Tyndall effect; light scattering through particles |

Sources: [docs/structured-prompt.md:353-354]()

### Color Tone Keywords (`色调`)

| Keyword | Description |
|---|---|
| `暖色调` | Warm palette; oranges, yellows, reds |
| `冷色调` | Cool palette; blues, cyans, greys |
| `高饱和` | High saturation; vivid, punchy colors |
| `低饱和` | Low saturation; muted, desaturated look |
| `黑白` | Black and white; no color information |
| `赛博朋克` | Cyberpunk; neon-dominant, high-contrast |
| `复古胶片` | Vintage film; grain, faded highlights |

Sources: [docs/structured-prompt.md:356-357]()

### Texture Keywords (`质感`)

These keywords describe the overall production aesthetic rather than a specific color grade.

| Keyword | Description |
|---|---|
| `电影级` | Cinematic quality; depth of field, lens characteristics |
| `纪录片风格` | Documentary style; naturalistic, observational |
| `广告质感` | Commercial polish; clean, high-end product feel |
| `MV风格` | Music-video style; stylized cuts, expressive |
| `油画感` | Oil painting texture; visible brush strokes, rich color |
| `水墨感` | Ink wash texture; Chinese brush painting aesthetic |

The `水墨感` keyword is used extensively in the example Lin Chong project (`林冲项目`), appearing as part of the style prefix `中国水墨武侠风格` in prompt files under that directory.

Sources: [docs/structured-prompt.md:359-361](), [README.md:159-165]()

### Emotion Keywords (`情绪`)

| Keyword | English | Typical Pairing |
|---|---|---|
| `温馨` | Warm / cozy | 暖色调, 逆光 |
| `紧张` | Tense | 冷色调, 手持晃动 |
| `悬疑` | Mysterious | 低饱和, 侧光 |
| `欢快` | Cheerful | 高饱和, 明亮 |
| `忧伤` | Melancholic | 冷色调, 低饱和 |
| `史诗` | Epic | 体积光, 电影级 |
| `治愈` | Healing | 暖色调, 柔光 |
| `惊悚` | Thriller | 逆光, 剪影 |

Sources: [docs/structured-prompt.md:363-364]()

---

## Combining Keywords in Practice

Camera and atmosphere keywords are not mutually exclusive; a single time segment in `【时间轴】` typically combines movement, shot scale, and optionally a lighting or emotion modifier.

**Pattern used in `docs/structured-prompt.md` examples:**

```
[镜头运动] + [景别] + [主体动作/画面描述] + [氛围修饰]
```

**Example from `docs/structured-prompt.md` lines 411–416:**

```
0-3秒：中景跟随镜头，男人疲惫地走在走廊，脚步逐渐变缓
3-5秒：脸部特写，男人深呼吸，调整情绪，表情变得轻松
```

Here `中景` (shot scale) + `跟随镜头` (camera movement) are combined in the first segment, and `脸部特写` (close-up shot scale) anchors the second.

The `【风格】` line consolidates the per-scene atmosphere into a single statement:

```
电影级写实风格，15秒，2.35:1电影宽屏，温馨家庭氛围
```

This applies `电影级` (texture), `温馨` (emotion), and aspect ratio globally to the entire prompt.

Sources: [docs/structured-prompt.md:408-420](), [docs/structured-prompt.md:71-83]()

---

## Keyword Placement Summary

**Diagram: Keyword Insertion Points in `docs/structured-prompt.md` Prompt Formula**

```mermaid
flowchart TD
    FG["【风格】line"]
    SZ["【时间轴】per-segment line"]
    SY["【声音】line"]

    FG --> TX["Texture keyword\ne.g. 电影级 水墨感"]
    FG --> CT["Color tone keyword\ne.g. 暖色调 赛博朋克"]
    FG --> EM["Emotion keyword\ne.g. 温馨 史诗"]

    SZ --> MV["Movement keyword\ne.g. 推镜头 环绕镜头"]
    SZ --> SC["Shot scale\ne.g. 中景 特写 远景"]
    SZ --> LT["Lighting modifier\ne.g. 逆光 体积光"]

    SY --> MU["Music emotion\ne.g. 激昂 温馨 悬疑"]
```

Sources: [docs/structured-prompt.md:71-83](), [docs/structured-prompt.md:336-364]()

---

# Page: Multimodal Inputs & References

# Multimodal Inputs & References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/seedance-storyboard-generator/references/seedance-manual.md
- docs/structured-prompt.md

</details>



This page documents how Seedance 2.0 accepts multimodal reference files — images, videos, and audio — and how to cite them inside prompt text using the `@`-reference syntax. It covers upload limits, per-modality slot naming, and the intended use of each reference type within a storyboard prompt.

For the overall structure of a storyboard prompt (including the `【风格】`, `【时间轴】`, `【声音】`, and `【参考】` sections), see [Seedance 2.0 Prompt Reference](#4). For the full list of prompt templates that make use of these references, see [Prompt Templates](#4.1).

---

## Upload Limits

Seedance 2.0 accepts a maximum of **12 files per generation request**, distributed across three modalities. Each modality has independent slot limits, and video/audio references share a combined duration ceiling.

| Modality | Max Files | Duration Limit | Slot Names |
|----------|-----------|----------------|------------|
| Image | ≤ 9 | — | `@图片1` – `@图片9` |
| Video | ≤ 3 | Total ≤ 15 s | `@视频1` – `@视频3` |
| Audio | ≤ 3 | Total ≤ 15 s | `@音频1` – `@音频3` |

> **Note:** Realistic human face images are not supported. Video references consume more platform credits than image references.

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:7-19]()

---

## Slot Naming and the @-Reference Syntax

Every uploaded file is assigned a numbered slot name at upload time. Inside the prompt body, files are cited using the `@素材名` (asset name) syntax. The general form is:

```
@图片N   — image slot N (1–9)
@视频N   — video slot N (1–3)
@音频N   — audio slot N (1–3)
```

A range shorthand is accepted for multiple images of the same kind:

```
@图片1-5   — references image slots 1 through 5
@图N...@图1 — references slots N down to 1 (used in beat-sync templates)
```

The citation appears either inline within a time-segment description or in a dedicated `【参考】` block at the end of the prompt.

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:367-378](), [docs/structured-prompt.md:367-378]()

---

## Reference Syntax Map

The diagram below maps each modality to its slot identifiers and the typical roles each slot plays in a prompt.

**Diagram: Slot identifiers and their roles in a Seedance 2.0 prompt**

```mermaid
graph TD
    subgraph "Image Slots (@图片1–@图片9)"
        I1["@图片1\nFirst frame / character reference"]
        I2["@图片2\nLast frame / second character"]
        I3_6["@图片3–@图片6\nScene / prop references"]
        I7_9["@图片7–@图片9\nAdditional assets"]
    end

    subgraph "Video Slots (@视频1–@视频3)"
        V1["@视频1\nCamera movement reference\nor source video for extension/edit"]
        V2["@视频2\nAction rhythm reference"]
        V3["@视频3\nEffect reference"]
    end

    subgraph "Audio Slots (@音频1–@音频3)"
        A1["@音频1\nBackground music\nor speech content"]
        A2["@音频2\nDialogue reference"]
        A3["@音频3\nSound effect reference"]
    end

    subgraph "Prompt Sections"
        TL["【时间轴】\nInline citations inside time segments"]
        REF["【参考】\nDedicated reference block"]
        SND["【声音】\nAudio citations"]
    end

    I1 --> REF
    I2 --> REF
    I3_6 --> REF
    I1 --> TL
    V1 --> REF
    V1 --> TL
    V2 --> TL
    A1 --> SND
    A2 --> SND
```

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:367-378](), [docs/structured-prompt.md:82-83]()

---

## Image References

Images map to slots `@图片1` through `@图片9`. Each image occupies one upload slot and has no duration constraint.

### Common uses

| Slot citation | Typical purpose |
|---------------|-----------------|
| `@图片1 作为首帧` | Pin the first frame of the video to this image |
| `@图片2 作为尾帧` | Pin the last frame of the video to this image |
| `@图片N 作为角色形象参考` | Maintain character visual consistency across shots |
| `@图片N 作为场景参考` | Match the visual environment of a scene |
| `@图片N 平面图` | Floor plan for spatial roaming templates |
| `@图片N 分镜图` | Storyboard layout for spatial roaming templates |

### Inline usage

Images can be cited directly inside a time-segment line rather than only in `【参考】`:

```
0-2秒：远景，两位侠客对峙，一人持长枪（参考@图1@图2），一人持双刀（参考@图3@图4）
```

The `【参考】` block at the prompt end provides a summary annotation:

```
【参考】@图片1 男人形象，@图片2 女儿形象，@图片3 宠物狗形象
```

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:367-378](), [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:406-435]()

---

## Video References

Videos map to slots `@视频1` through `@视频3`. All video references combined must not exceed 15 seconds total duration. Video references cost more platform credits than image references.

### Common uses

| Slot citation | Typical purpose |
|---------------|-----------------|
| `@视频1 参考运镜方式` | Replicate a camera movement style |
| `@视频1 参考动作节奏` | Match the pacing or choreography of an action |
| `@视频1` (in extension prompts) | The source video being extended |
| `@视频1` (in edit prompts) | The source video being modified |

### Video extension syntax

When extending an existing video, `@视频1` is placed at the very start of the prompt as a directive rather than in the `【参考】` block:

```
将@视频1延长X秒（生成长度选择X秒）
```

This pattern is central to the episode chaining mechanism described in [Stage 4: Video Generation & Episode Chaining](#2.4).

### Video edit syntax

```
基于@视频1进行编辑：
【保留】原视频的运镜/部分动作/场景
【修改】[具体修改点]
【颠覆】[剧情反转描述]
```

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:146-167](), [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:380-398]()

---

## Audio References

Audio maps to slots `@音频1` through `@音频3`. All audio references combined must not exceed 15 seconds total duration.

### Common uses

| Slot citation | Typical purpose |
|---------------|-----------------|
| `@音频1 用于配乐` | Background music track |
| `@音频1 作为人物的声音内容` | Lip-sync speech source (talking-head template) |
| `@音频2 用于对白参考` | Dialogue reference |

### Audio in talking-head (口播) prompts

Audio references become the primary driver of the video when generating lip-sync content. The `@音频1` slot is cited in both `【声音】` and `【参考】`:

```
使用@图片1的人物和环境，然后使用@音频1作为人物的声音内容，生成一个口播视频
【声音】@音频1 作为声音源
【参考】@图片1 人物形象照，@音频1 语音内容
```

### Audio in beat-sync (音乐卡点) prompts

Images are cited in reverse order and synced to audio beat points:

```
将图片@图N...@图1依次按顺序，卡入@音频1的卡点中
【参考】@图片1-N 照片素材，@音频1 背景音乐
```

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:246-276](), [docs/structured-prompt.md:246-276]()

---

## How References Are Placed in the Prompt

The standard prompt formula has a single `【参考】` block as the final section. References appear both inline (within time-segment lines) and in this summary block.

**Diagram: Where @-references appear in a prompt structure**

```mermaid
flowchart TD
    F["【风格】\nStyle, duration, aspect ratio, mood"]
    TL["【时间轴】\nTime-segment lines\ne.g. 0-3秒: ...参考@图片1..."]
    SND["【声音】\nMusic + SFX + @音频N citations"]
    REF["【参考】\n@图片1 role, @视频1 role, @音频1 role"]

    F --> TL
    TL --> SND
    SND --> REF

    IMG["Image slots\n@图片1–@图片9"]
    VID["Video slots\n@视频1–@视频3"]
    AUD["Audio slots\n@音频1–@音频3"]

    IMG -->|"cited in"| TL
    IMG -->|"summarised in"| REF
    VID -->|"cited in"| TL
    VID -->|"summarised in"| REF
    AUD -->|"cited in"| SND
    AUD -->|"summarised in"| REF
```

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:72-83](), [docs/structured-prompt.md:72-83]()

---

## Storyboard Script Integration

In the production pipeline, the `【参考】` block of each episode's storyboard file (`[Title]_E0X_分镜.md`) is pre-populated by the storyboard generation stage. The asset slot table at the top of the file (素材清单) maps `图片1`–`图片9` to specific C/S/P asset IDs (e.g., `C01`, `S02`, `P03`), which correspond to images in the `素材/` directory generated in Stage 3.

| Storyboard slot | Asset type | Asset file |
|-----------------|------------|------------|
| `@图片1` | Character (C prefix) | `素材/C01_*.png` |
| `@图片2` | Scene (S prefix) | `素材/S01_*.png` |
| `@图片3` | Prop (P prefix) | `素材/P01_*.png` |
| … | … | … |

The operator uploads these files to Seedance 2.0 in the slot order given by the table, then submits the storyboard's prompt text unchanged.

For the complete storyboard file structure, see [Stage 3: Storyboard Script Generation](#2.3). For how `@视频1` is used in episode chaining, see [Stage 4: Video Generation & Episode Chaining](#2.4).

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:1-20](), [docs/structured-prompt.md:1-20]()

---

## Quick Reference: Constraints Summary

| Constraint | Value |
|-----------|-------|
| Total files per request | ≤ 12 |
| Image slots | `@图片1`–`@图片9` (max 9) |
| Video slots | `@视频1`–`@视频3` (max 3) |
| Audio slots | `@音频1`–`@音频3` (max 3) |
| Video total duration | ≤ 15 s |
| Audio total duration | ≤ 15 s |
| Realistic human faces | ❌ Not supported |
| Range shorthand | `@图片1-5`, `@图N...@图1` |

Sources: [.claude/skills/seedance-storyboard-generator/references/seedance-manual.md:7-19](), [docs/structured-prompt.md:7-19]()