<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · extra page Character Schema, Prompts & Model Sheets · fetched 2026-11-12 -->

# Character Schema, Prompts & Model Sheets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-characters/assets/sheet.jpg
- skills/novel-characters/references/profile-pass.md
- skills/novel-characters/references/roster-pass.md
- skills/novel-characters/references/schema.md
- skills/novel-characters/references/sheet.md
- skills/novel-characters/references/style-presets.md

</details>



This technical document details the character schema, prompt construction rules, style presets, and 16:9 model sheet generation architecture used in the `novel-characters` skill (`skills/novel-characters/`) [skills/novel-characters/references/schema.md:1-104]().

---

## 1. Character Schema & Data Contracts (`schema.md`)

The structural contract for cast definitions is defined in `cast.json`, serving as the primary data exchange artifact between the extraction pipeline and downstream screenplay/storyboard stages [skills/novel-characters/references/schema.md:1-23]().

The top-level `cast.json` structure requires metadata fields, runtime language settings, rendering styles, summaries, and an array of character entities [skills/novel-characters/references/schema.md:5-13](). 

### Top-Level and Entity Fields

| Field | Type | Mandatory | Description |
| --- | --- | --- | --- |
| `source` | string | Yes | Title of the underlying narrative/source text [skills/novel-characters/references/schema.md:15-17]() |
| `lang` | string | Yes | Report target language (defaults to `zh`) [skills/novel-characters/references/schema.md:15-18]() |
| `style` | string | Yes | Rendering preset (`realistic` or `ghibli`) [skills/novel-characters/references/schema.md:15-19]() |
| `ui` | object | Conditional | Localization dictionary for UI strings. Mandatory if `lang` is not `zh`, `en`, or `ja` [skills/novel-characters/references/schema.md:15-20]() |
| `summary` | string | Yes | Narrative summary (3–5 sentences) detailing setting and character setup [skills/novel-characters/references/schema.md:15-21]() |
| `characters` | array | Yes | Collection of individual character profile objects [skills/novel-characters/references/schema.md:15-22]() |

Individual character schema entries encompass identity enums, human-readable persona properties, localized/machine prompts, and acoustic parameters [skills/novel-characters/references/schema.md:26-67]().

Sources: `skills/novel-characters/references/schema.md:1-105`

---

## 2. Language Division Strategy

To support multi-language reporting while retaining deterministic execution for machine learning models (image generators and Text-to-Speech engines), the schema enforces a strict language split [skills/novel-characters/references/profile-pass.md:7-21](), [skills/novel-characters/references/schema.md:69-91]().

```
+---------------------------------------------------------------+
|                      cast.json Artifact                       |
+-------------------------------+-------------------------------+
                                |
         +----------------------+----------------------+
         |                                             |
         v                                             v
+-------------------------------+             +-------------------------------+
|     Human-Facing Fields       |             |     Machine-Facing Fields     |
|  (oneLiner, persona.*, etc.)  |             |  (image.prompt, voice.prompt) |
+-------------------------------+             +-------------------------------+
| Language: Localized by `lang` |             | Language: Strictly English    |
| Readability and UI Rendering  |             | Optimized for Diffusion/TTS   |
+-------------------------------+             +-------------------------------+
```

### Language Allocation Table

| Field Path | Data Type | Language Rule | Purpose |
| --- | --- | --- | --- |
| `name` / `aliases` | string / array | Source Text | Primary source-text naming conventions [skills/novel-characters/references/schema.md:73-76]() |
| `importance` | enum | Strict Enum | `protagonist` / `major` / `supporting` / `minor` [skills/novel-characters/references/schema.md:73-77]() |
| `oneLiner` / `persona.*` | string / object | Local Language (`lang`) | Human-readable character breakdown [skills/novel-characters/references/schema.md:73-79]() |
| `persona.evidence` | string[] | Source Text | Verbatim quotation array used as immutable evidence [skills/novel-characters/references/schema.md:73-80]() |
| `image.prompt` / `image.sheet` | string | **Strictly English** | Instructions for image generation pipelines [skills/novel-characters/references/schema.md:82-86]() |
| `voice.prompt` | string | **Strictly English** | Parameterized acoustic profile for TTS engine design [skills/novel-characters/references/schema.md:87-88]() |

Sources: `skills/novel-characters/references/profile-pass.md:7-21]`, `[skills/novel-characters/references/schema.md:69-91`

---

## 3. Natural Language Space to Code Entity Space

The following diagram bridges the abstract prompt definitions and data extraction rules (`profile-pass.md`) with the concrete code modules (`schema.md`, `cast.json`, validation logic) within the codebase.

```mermaid
graph TD
    SourceText["SourceText (Book/Chapter)"] -->|roster-pass.md| RawExtract["Raw Roster Entities"]
    RawExtract -->|mergeCandidates| MergedRoster["Merged Roster Collection"]
    MergedRoster -->|profile-pass.md| ProfilePrompt["Profile Generation Prompt"]
    
    subgraph NaturalLanguageSpace
        ProfilePrompt -->|LLM Execution| GeneratedFields["Generated Character Fields"]
        GeneratedFields -->|Local Language| HumanFields["Human Fields (persona.*, oneLiner)"]
        GeneratedFields -->|English Strict| MachineFields["Machine Fields (image.prompt, voice.prompt)"]
    end
    
    subgraph CodeEntitySpace
        HumanFields --> CastJson["cast.json Schema Validation"]
        MachineFields --> CastJson
        CastJson --> ValidateCast["validateCast() in novel-characters.mjs"]
        ValidateCast --> HtmlWorkbench["renderHtml() Workbench & Report UI"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class SourceText,RawExtract,MergedRoster,ProfilePrompt,GeneratedFields,HumanFields,MachineFields,CastJson,ValidateCast,HtmlWorkbench default;
```

Sources: `skills/novel-characters/references/profile-pass.md:1-158]`, `[skills/novel-characters/references/schema.md:1-105`

---

## 4. Prompt Engineering Conventions

### Image Prompt Constraints

1. **No Proper Names:** `image.prompt`, `image.promptLocal`, and `image.sheet` must never contain character names, aliases, author names, or titles to avoid model bias [skills/novel-characters/references/profile-pass.md:27-29]().
2. **Contextual Grounding:** Ethnicity, historical era, and geographical region must be explicitly derived from source text analysis and embedded directly into prompts [skills/novel-characters/references/profile-pass.md:31-45]() (e.g., `East Asian, Han Chinese features`, `early 20th century`, `coarse indigo cotton tunic`).
3. **Realism Over Plasticity:** Prompts for realistic rendering specify semi-realistic painterly styles, visible brush textures, microscopic skin details (pores, asymmetrical eyelids), and physical fabric wear [skills/novel-characters/references/profile-pass.md:47-55]().

### Voice Prompt Parameters

`voice.prompt` contains engine-optimized parameter strings rather than poetic prose or literary metaphors [skills/novel-characters/references/profile-pass.md:92-106](). 

* **Length Limit:** Capped at 400 characters to maintain parameter density for engines like Qwen3-TTS and ElevenLabs Voice Design [skills/novel-characters/references/profile-pass.md:105]().
* **Structural Shape:** Follows a fixed comma-separated parameter sequence [skills/novel-characters/references/profile-pass.md:107-118]():
  ```
  [Age-Gender], [Timbre], [Pitch Range], [Resonance/Support], [Dynamic Range].
  [Volume], [Pace], [Prosody/Inflection]. [Accent]. [Default Emotion].
  ```

Sources: `skills/novel-characters/references/profile-pass.md:22-141`

---

## 5. Style Presets & Negative Prompt Contrasts

Style definitions (`realistic` and `ghibli`) are managed as atomic presets containing render parameters, surface textures, lighting instructions, negative prompts, and tags [skills/novel-characters/references/style-presets.md:1-24]().

### Preset Divergence Matrix

| Preset ID | Negative Prompt Enforcement | Surface Texture Rules | Lighting Topology |
| --- | --- | --- | --- |
| `realistic` | Prohibits plastic/doll-like features; **must allow** `photorealistic` / `3d render` [skills/novel-characters/references/style-presets.md:25-28]() | Explicit pores, sub-surface scattering, asymmetrical features, fabric weaves [skills/novel-characters/references/style-presets.md:30-32]() | Zoned lighting: directional main light on bust, orthogonal flat light on sheet views [skills/novel-characters/references/style-presets.md:38-42]() |
| `ghibli` | **Must prohibit** `photorealistic`, `3d render`, `visible pores` [skills/novel-characters/references/style-presets.md:25-29]() | Smooth cel-shading, cluster hair clumps, untextured flat fabrics [skills/novel-characters/references/style-presets.md:30-33]() | Global flat lighting across all zones [skills/novel-characters/references/style-presets.md:40-42]() |

Sources: `skills/novel-characters/references/style-presets.md:1-51`

---

## 6. 16:9 Model Sheet Layout & Generation Architecture

Character model sheets are rendered on a single 16:9 canvas divided into three distinct functional zones [skills/novel-characters/references/profile-pass.md:57-76](), [skills/novel-characters/references/schema.md:92-100]().

```mermaid
graph TD
    SubGraphCanvas["16:9 Landscape Canvas (image.sheet)"] --> LeftZone["Left Zone (~34%)<br>Bust Portrait / Facial Baseline"]
    SubGraphCanvas --> RightTopZone["Right-Top Zone<br>Full-Body Three Views (Front, Side, Back)"]
    SubGraphCanvas --> RightBottomZone["Right-Bottom Zone<br>Key Detail Studies & Props"]

    LeftZone -->|Establishes Facial Reference| RightTopZone
    RightTopZone -->|Shares Orthographic Alignment| RightBottomZone

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class SubGraphCanvas,LeftZone,RightTopZone,RightBottomZone default;
```

Sources: `skills/novel-characters/references/profile-pass.md:57-76]`, `[skills/novel-characters/references/schema.md:92-100`

### Model Sheet Execution Flow & Integration

The execution pipeline for generating model sheets interfaces with local binary environments and Codex execution hooks [skills/novel-characters/references/sheet.md:1-169]().

```mermaid
graph TD
    CLICommand["CLI Command: render/slug"] --> CheckCodex["find_codex() Binary Discovery"]
    CheckCodex --> EnvClean["Environment Sanitization: env -u NODE_OPTIONS"]
    
    subgraph CodeEntitySpace
        EnvClean --> CodexExec["codex exec --sandbox workspace-write"]
        CodexExec --> ImageGen["Built-in $imagegen Skill Execution"]
        ImageGen --> FileOutput["Target Path: ./images/<slug>-sheet.png"]
        FileOutput --> RenderHtml["renderHtml() Workbench Assembly"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class CLICommand,CheckCodex,EnvClean,CodexExec,ImageGen,FileOutput,RenderHtml default;
```

Sources: `skills/novel-characters/references/sheet.md:38-116]`, `[skills/novel-characters/references/sheet.md:167-170`

### Execution Safeguards

* **Environment Sanitization:** All Codex CLI invocations prepend `env -u NODE_OPTIONS` to prevent inherited parent preloading modules from crashing the node runtime during startup [skills/novel-characters/references/sheet.md:107-116]().
* **Stdin Prompt Routing:** When passing variable-length arguments like `-i/--image` references, prompt inputs are strictly channeled via `printf '%s' "$PROMPT" | codex exec ...` to prevent argument swallowing [skills/novel-characters/references/sheet.md:95-125]().
* **Zoned Lighting Directives:** To resolve the conflict between extraction fidelity and realism, prompts enforce `LIGHTING IN THE LEFT ZONE ONLY` (directional main light + ambient occlusion) alongside `LIGHTING IN THE RIGHT ZONES` (flat even orthographic lighting) [skills/novel-characters/references/profile-pass.md:78-82](), [skills/novel-characters/references/sheet.md:131-133]().

Sources: `skills/novel-characters/references/sheet.md:1-170`

---

## 7. Examples & Reference Implementation

An excerpt from a validated `cast.json` entry demonstrating schema compliance across linguistic boundaries [skills/novel-characters/references/schema.md:28-67]():

```json
{
  "name": "老周",
  "aliases": ["老伯"],
  "importance": "major",
  "oneLiner": "在渡口摆渡四十年的老船夫，一只眼睛是白的。",
  "persona": {
    "gender": "男",
    "ageRange": "约七十岁（推断）",
    "identity": "渡口船夫",
    "appearance": "背驼得像一张拉满的弓。左眼被风沙磨得只剩一层白翳。……",
    "personality": ["沉默", "耐性", "老练"],
    "temperament": "开口时嗓子里像卡着半口江水，含混、发沉。……",
    "motivation": "把船开过去。雾再厚也照常开船。",
    "arc": "静止。他是这条河的一部分。",
    "relationships": [{ "name": "沈知微", "relation": "向他问路的年轻渡客" }],
    "evidence": ["雾一厚，连自己的手都看不清。"]
  },
  "image": {
    "style": "Flat vector cartoon with ink-wash colouring",
    "prompt": "Character design sheet of an elderly Chinese ferryman, early 20th century, Republican-era China, coarse indigo cotton tunic, river town setting...",
    "promptLocal": "角色设定图：约七十岁的中国老船夫……",
    "negativePrompt": "photorealistic, 3d render, young face...",
    "tags": ["flat vector", "character sheet", "ink wash palette"],
    "sheet": "Single character model sheet on ONE 16:9 landscape canvas... LEFT ZONE... about 34%... bust portrait... RIGHT-TOP ZONE... three FULL-BODY views..."
  },
  "voice": {
    "timbre": "沙哑低沉的男中低音，喉音重",
    "pitch": "低",
    "pace": "缓慢，字与字之间拖着气口",
    "accent": "南方水乡口音，尾音含混",
    "emotion": "疲惫而平静",
    "referenceHint": "像一个在同一个渡口喊了四十年「开船」的人",
    "prompt": "An elderly male voice, around seventy-five. Low bass-baritone..."
  }
}
```

Sources: `skills/novel-characters/references/schema.md:28-67`

---

