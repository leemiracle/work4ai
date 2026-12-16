<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · page 5 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- skills/novel-characters/references/schema.md
- skills/novel-storyboard/SKILL.md
- skills/novel-storyboard/scripts/novel-storyboard.mjs
- skills/novel-storyboard/scripts/selftest.mjs

</details>



## Purpose and Scope
This section defines core domain concepts, pipeline terminology, data artifacts, and architectural mechanisms used across the `shuohao-skills` codebase. Each entry maps natural language production concepts to their corresponding TypeScript/JavaScript implementations, data contracts, and helper functions.

Sources:
- [README.md:1-177]()
- [CHANGELOG.md:1-210]()

---

## Pipeline & Adaptation Artifacts

### 五件套 (Five-Piece Set)
The adaptation outcome produced by the `novel-outline` skill, encapsulating adaptation notes, character rosters, hook tables, episode summaries, and asset manifests with narrative props.
- Code Pointer: [README.md:19-20](), [skills/novel-outline/SKILL.md:1-40]()

### Narrative Prop (叙事道具)
Critical plot-driving objects defined in the outline's `props` field and consumed by `novel-art` and `novel-storyboard` to distinguish functional plot items from static background scenery.
- Code Pointer: [CHANGELOG.md:46-79]()

### Segment (段)
The primary video generation unit ($\le 15$ seconds), mapping to a single video model invocation, a segment folder in production packs, and an associated H3 prompt block.
- Code Pointer: [skills/novel-storyboard/scripts/novel-storyboard.mjs:26-32]()

### Cut (分镜)
An intra-segment editing slice (2–5 seconds) that claims continuous script beats and corresponds to individual keyframe generation.
- Code Pointer: [skills/novel-storyboard/scripts/novel-storyboard.mjs:27-29]()

### Master/Sub-frame (主/子分镜图)
Keyframe images generated for cuts. The master frame (`f1.png`) is pinned at 0.00s as the visual reference anchor, while sub-frames (`f2.png`, etc.) are pinned at their respective cut timestamps.
- Code Pointer: [skills/novel-storyboard/SKILL.md:5-11]()

### Line Book (台词本)
Dialogue lines aggregated by character with corresponding TTS voice prompts for text-to-speech engine integration.
- Code Pointer: [README.md:22]()

### Cold Open (冷开场)
Narrative hook utilizing the first 3 beats of a script or storyboard prior to title sequences.
- Code Pointer: [README.md:22]()

### Tier (分档)
Character importance classification enum (`protagonist`, `major`, `supporting`, `minor`) governing screen presence, narrative focus, and processing priority.
- Code Pointer: [skills/novel-characters/references/schema.md:77]()

Sources:
- [README.md:19-22]()
- [CHANGELOG.md:46-79]()
- [skills/novel-outline/SKILL.md:1-40]()
- [skills/novel-storyboard/scripts/novel-storyboard.mjs:26-32]()
- [skills/novel-storyboard/SKILL.md:5-11]()
- [skills/novel-characters/references/schema.md:77]()

---

## Visuals, Prompting & Production

### Consistency Anchor (一致性锚点)
Visual reference specifications for scenes and characters that lock appearance, attire, and lighting variants across shots.
- Code Pointer: [README.md:21]()

### White Plate (白底提示词 / 无人无手白底)
Isolation prompt instructions (`white background, no humans, no hands`) enforcing clean, subject-only rendering without background clutter or anatomical anomalies during asset generation.
- Code Pointer: [README.md:21]()

### Beat Flow (节拍流)
The structural alternation of action and dialogue beats governing pacing, emotional escalation, and deterministic duration estimation in screenplays and storyboards.
- Code Pointer: [README.md:22](), [skills/novel-script/scripts/novel-script.mjs:1-196]()

### H3 Prompt (H3 提示词)
The MiniMax H3 video generation prompt format integrating I2VA alignment lines, multimodal descriptions, soundscapes, and non-diegetic music with embedded dialogue tags (`<d>`).
- Code Pointer: [skills/novel-storyboard/scripts/novel-storyboard.mjs:90-114]()

### Style Preset (风格预设)
Rendering style keys (`realistic`, `ghibli`) enforcing mandatory style phrase inclusion in image and video prompts across pipeline stages.
- Code Pointer: [skills/novel-storyboard/scripts/novel-storyboard.mjs:71-76]()

### Production Pack (投产包)
Export bundle containing `manifest.json` and segment directories (`E01-01/` with `prompt.md` and frame pngs) ready for downstream rendering pipelines.
- Code Pointer: [README.md:142-166]()

Sources:
- [README.md:21-23]()
- [README.md:142-166]()
- [skills/novel-script/scripts/novel-script.mjs:1-196]()
- [skills/novel-storyboard/scripts/novel-storyboard.mjs:71-114]()

---

## Architecture, Validation & Meta

### Quality Gate (质量门)
Deterministic code assertions validating structural integrity, semantic constraints, and upstream contracts across all skills.
- Code Pointer: [README.md:19-23](), [skills/novel-storyboard/scripts/selftest.mjs:1-40]()

### mergeCandidates
Internal utility function in character extraction clustering similar raw character name mentions into unified roster entities.
- Code Pointer: [CHANGELOG.md:1-210]()

### Proxy Scoping (作用域代理)
DOM query encapsulation strategy used in `scripts/report.mjs` to isolate global query selectors and prevent script collisions when combining multiple skill reports into a single page.
- Code Pointer: [README.md:51-52](), [CHANGELOG.md:22-25]()

### .gates.jsonl
Append-only log file recording gate validation runs and failure details to compute rule robustness and track failure frequencies via `stats` commands.
- Code Pointer: [CHANGELOG.md:197-200](), [skills/novel-storyboard/SKILL.md:170-174]()

### Selftest (自测)
Zero-model deterministic test suite (`scripts/selftest.mjs`) present in every skill directory to verify core logic without incurring API token costs.
- Code Pointer: [README.md:120-137]()

Sources:
- [README.md:19-52]()
- [CHANGELOG.md:22-200]()
- [skills/novel-storyboard/scripts/selftest.mjs:1-40]()
- [skills/novel-storyboard/SKILL.md:170-174]()

---

## Conceptual Mapping: Natural Language to Code Entities

The following diagrams bridge high-level production terminology to specific data structures and functions in the codebase.

### Diagram 1: Pipeline Concepts to Code Objects

```mermaid
graph TD
    FivePieceSet[""五件套 (Outline Assets)""] --> OutlineJson[""outline.json schema""]
    Segment[""段 (Segment <=15s)""] --> StoryboardMjs[""DEFAULT_PARAMS (novel-storyboard.mjs)""]
    Cut[""分镜 (Cut 2-5s)""] --> CutStartsFn[""cutStarts() & segSeconds()""]
    H3Prompt[""H3 提示词 (H3 Prompt)""] --> H3AlignFn[""h3AlignmentLine() & h3CutSlices()""]
```
Sources:
- [README.md:17-24]()
- [skills/novel-storyboard/scripts/novel-storyboard.mjs:26-145]()

### Diagram 2: Validation & Meta Concepts to Code Functions

```mermaid
graph TD
    QualityGate[""质量门 (Quality Gate)""] --> GateReportFn[""gateReport() & validateStoryboard()""]
    Selftest[""自测 (Selftest)""] --> SelftestScript[""scripts/selftest.mjs""]
    GateLog[".gates.jsonl Log"] --> GateLogEntries[""gateLogEntries() & summarizeGateLog()""]
    ProxyScope[""作用域代理 (Proxy Scoping)""] --> ReportAssembler[""scripts/report.mjs Proxy""]
```
Sources:
- [README.md:35-57]()
- [CHANGELOG.md:190-205]()
- [skills/novel-storyboard/scripts/selftest.mjs:1-40]()