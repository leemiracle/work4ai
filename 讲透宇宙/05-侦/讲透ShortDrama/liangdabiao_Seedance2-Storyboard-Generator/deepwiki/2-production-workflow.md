<!-- source: DeepWiki mcp.deepwiki.com · repo liangdabiao/Seedance2-Storyboard-Generator · page 2 Production Workflow · fetched 2026-11-12 -->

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

