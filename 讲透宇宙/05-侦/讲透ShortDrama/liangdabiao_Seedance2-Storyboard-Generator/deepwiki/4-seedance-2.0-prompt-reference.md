<!-- source: DeepWiki mcp.deepwiki.com · repo liangdabiao/Seedance2-Storyboard-Generator · page 4 Seedance 2.0 Prompt Reference · fetched 2026-11-12 -->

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

