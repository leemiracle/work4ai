<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · extra page Outline Passes & Schema · fetched 2026-11-12 -->

# Outline Passes & Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-outline/assets/report.webp
- skills/novel-outline/references/episode-pass.md
- skills/novel-outline/references/report-style.md
- skills/novel-outline/references/volume-pass.md

</details>



## Purpose and Scope

This page details the underlying prompt architectures, execution mechanics, data contracts (`outline.json`), and reporting styles used by the `novel-outline` skill. The adaptation process transforms raw literary text into a structured, production-ready dramatic blueprint through a deterministic multi-pass LLM pipeline governed by strict quality gates [skills/novel-outline/references/volume-pass.md:1-6](), [skills/novel-outline/references/episode-pass.md:1-4](), [skills/novel-outline/references/report-style.md:1-8]().

---

## 1. The Three-Pass Adaptation Pipeline

The `novel-outline` skill eschews single-shot generation in favor of a rigorous three-pass hierarchical pipeline: **Volume Summary Pass** (`volume-pass.md`), **Outline Backbone Pass**, and **Episode-by-Episode Pass** (`episode-pass.md`). This prevents context drift and structural collapse over long-form narratives [skills/novel-outline/references/episode-pass.md:21-23]().

### Pass Architecture and Flow

```mermaid
graph TD
    RawText["Raw Novel Text (Chapters)"] --> VolumePass["Volume Summary Pass (volume-pass.md)"]
    VolumePass --> VolMaterial["Volume Intermediate JSON (Plotlines, Characters, Beat Material)"]
    VolMaterial --> OutlinePass["Outline Backbone Pass (Four-Piece Framework)"]
    OutlinePass --> Skeleton["Skeleton Artifact & Beat Schedule"]
    Skeleton --> EpisodePass["Episode-Pass Batch Generator (episode-pass.md)"]
    EpisodePass --> OutlineJson["outline.json (Production Artifact)"]
    OutlineJson --> ReportEngine["Report Generator (renderHtml)"]
    ReportEngine --> ReportHtml["Single-Page HTML Report (report-style.md)"]

    sub-natural["Natural Language & Prompt Space"]
    sub-code["Code Entity Space (novel-outline.mjs)"]
```
*Sources: [skills/novel-outline/references/volume-pass.md:1-22](), [skills/novel-outline/references/episode-pass.md:1-12](), [skills/novel-outline/references/report-style.md:1-8]()*

### Pass Breakdown

1. **Volume Summary Pass (`volume-pass.md`)**:
   - Consumes a volume of raw chapters and outputs intermediate adaptation raw materials without making cutting decisions [skills/novel-outline/references/volume-pass.md:1-6]().
   - Enforces strict tracking of character aliases (`characters.aliases`), verbatim textual evidence for narrative hooks (`beatMaterial.evidence`), and actual active locations (`settings`) [skills/novel-outline/references/volume-pass.md:24-30]().
2. **Outline Backbone Pass**:
   - Synthesizes volume summaries into the core four-piece skeletal structure, pacing constraints, and global beat schedules.
3. **Episode-Pass Batch Generator (`episode-pass.md`)**:
   - Operates on batches of $\le 10$ episodes at a time to prevent narrative drift, cadence collapse, and character drift during long-form runs (e.g., 60-episode series) [skills/novel-outline/references/episode-pass.md:21-23]().
   - Enforces a three-column structure per episode (`synopsis`, `hook`, `suspense`), crowd blocking plans (`crowdPlan`), and generation difficulty warnings (`warnings`) [skills/novel-outline/references/episode-pass.md:5-19]().

---

## 2. `outline.json` Schema & Data Contracts

The final output of the outline generation pipeline is `outline.json`, which acts as the rigid data contract for subsequent production skills (`novel-characters`, `novel-art`, `novel-script`, and `novel-storyboard`).

### Core Schema Structure

| Key | Type | Description |
| :--- | :--- | :--- |
| `plotlines` | Array | Macro narrative threads, event sequencing, and hook potentials [skills/novel-outline/references/volume-pass.md:11-13]() |
| `characters` | Array | Roster of entities, tiers, and alias resolution mappings |
| `beatMaterial` | Array | Verified narrative beats mapped to textual evidence snippets [skills/novel-outline/references/volume-pass.md:17-19]() |
| `settings` | Array | Active physical environments where dramatic action occurs [skills/novel-outline/references/volume-pass.md:20]() |
| `episodes` | Array | Episode-level breakdowns containing synopsis, hooks, suspense, and scene/character allocations [skills/novel-outline/references/episode-pass.md:5-12]() |
| `adaptation` | Object | Decision logs covering cut lines, merged roles, and structural alterations [skills/novel-outline/references/report-style.md:37]() |

```json
{
  "plotlines": [
    {
      "name": "沈知微翻案线",
      "events": "这一卷里该线发生了什么，按顺序，写具体",
      "hookPotential": "这条线里能当爽点用的时刻"
    }
  ],
  "characters": [
    {
      "name": "老周",
      "aliases": ["老伯"],
      "doing": "这一卷里他做了什么、和谁产生了关系"
    }
  ],
  "beatMaterial": [
    {
      "moment": "陆行远当众掏出口袋",
      "type": "身份揭破",
      "evidence": "口袋里是一方旧砚，不是枪"
    }
  ],
  "settings": ["渡船船舱", "县城当铺"]
}
```
*Sources: [skills/novel-outline/references/volume-pass.md:9-22](), [skills/novel-outline/references/episode-pass.md:5-12]()^*

---

## 3. Reporting Infrastructure & `report-style.md`

The outline reporting mechanism compiles `outline.json` into a single-page professional review report via `scripts/novel-outline.mjs render --html` [skills/novel-outline/references/report-style.md:3-7](). 

### Report Layout Architecture

```mermaid
graph TD
    OutlineData["outline.json Data Contract"] --> NodeRender["renderHtml() Function"]
    NodeRender --> Header["01. Page Header (KPIs & Badges)"]
    NodeRender --> KPI["02. KPI Statistical Band"]
    NodeRender --> Banner["03. Pathology Banner (Conditional Gates)"]
    NodeRender --> Sections["04. 9-Block Content Flow (Timeline, Episodes, Scenes, Decisions, Matrix)"]
    NodeRender --> Export["05. Embedded JSON Payload (<script id='outline-data'>)"]

    sub-renderer["Rendering Engine (scripts/novel-outline.mjs)"]
    sub-style["Style Specification (report-style.md)"]
    
    Header -.-> sub-style
    KPI -.-> sub-style
    Banner -.-> sub-style
    Sections -.-> sub-style
    Export -.-> sub-style
```
*Sources: [skills/novel-outline/references/report-style.md:3-25], [67-69]()*

### Design & Dataviz Conventions

- **Visual Tone**: Cold gray print sheets (`#f4f4f5` background tones) paired with iron-rust red accents (`#8a3324` major peaks, `#c56a4e` standard beats) conforming to strict contrast validators [skills/novel-outline/references/report-style.md:7(), 33()].
- **Nine-Block Delivery Order**:
  1. Header (Title, parameter string, validation badge, export button) [skills/novel-outline/references/report-style.md:12]()
  2. KPI Statistical Band (6 metric cards) [skills/novel-outline/references/report-style.md:13]()
  3. Pathology Banner (Conditional display when quality gates fail) [skills/novel-outline/references/report-style.md:14]()
  4. Beat Rhythm Timeline (Interactive tabs supporting timeline vs. detail views) [skills/novel-outline/references/report-style.md:15]()
  5. Episode Overview Cards (Auto-collapsing grids with expand triggers) [skills/novel-outline/references/report-style.md:16-17]()
  6. Scene Overview Grid [skills/novel-outline/references/report-style.md:18]()
  7. Key Decisions Log (Cut lines, role merges, climax placement) [skills/novel-outline/references/report-style.md:19]()
  8. Episode Scheduling Matrix (Cross-referencing characters and scenes across episodes) [skills/novel-outline/references/report-style.md:20]()
  9. Asset Conversion, Character Roster, Adaptation Notes, & Complete Gate Summary [skills/novel-outline/references/report-style.md:21-24]()

- **Print & Isolation Rules**: 
  - Zero external resources or third-party libraries (fully self-contained inline SVG/CSS) [skills/novel-outline/references/report-style.md:33(), 73()].
  - `@media print` directives automatically override screen-space collapsible elements, fully expanding all episode blocks and hiding UI action buttons [skills/novel-outline/references/report-style.md:29(), 75()].

---

## Sources
- [skills/novel-outline/references/volume-pass.md:1-30]()
- [skills/novel-outline/references/episode-pass.md:1-23]()
- [skills/novel-outline/references/report-style.md:1-76]()

---

