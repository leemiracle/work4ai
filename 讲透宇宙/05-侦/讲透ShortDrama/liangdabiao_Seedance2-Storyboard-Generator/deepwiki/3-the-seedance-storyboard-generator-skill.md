<!-- source: DeepWiki mcp.deepwiki.com · repo liangdabiao/Seedance2-Storyboard-Generator · page 3 The seedance-storyboard-generator Skill · fetched 2026-11-12 -->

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

