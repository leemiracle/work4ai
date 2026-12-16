<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · extra page H3 Prompt Format & Production Packs · fetched 2026-11-12 -->

# H3 Prompt Format & Production Packs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CLAUDE.md
- skills/novel-storyboard/assets/report.webp
- skills/novel-storyboard/references/frame.md
- skills/novel-storyboard/references/h3-prompt.md
- skills/novel-storyboard/references/report-style.md
- skills/novel-storyboard/references/schema.md
- skills/novel-storyboard/references/storyboard-pass.md

</details>



## Purpose and Scope

This page covers technical details for **H3 Prompt Format & Production Packs** within the `novel-storyboard` skill (`skills/novel-storyboard/`) [skills/novel-storyboard/references/schema.md](), [skills/novel-storyboard/references/h3-prompt.md](). It explains the MiniMax H3 multi-image alignment model interface, structuring video generation prompts with `[Shot k]` markers, the layout of production asset export packs (`manifest.json` and segment folder hierarchies such as `E01-01/`), and frame generation conventions (`frame.md`) [skills/novel-storyboard/references/schema.md:1-73](), [skills/novel-storyboard/references/h3-prompt.md:1-51](), [skills/novel-storyboard/references/frame.md:1-43]().

---

## 1. MiniMax H3 Alignment Line & Multi-Shot Structure

The MiniMax H3 video generation model (Image-to-Video / Multi-Image Alignment mode) expects prompts structured around sequential keyframes (`Picture 1`, `Picture 2`, etc.) [skills/novel-storyboard/references/schema.md:47-62](), [skills/novel-storyboard/references/h3-prompt.md:1-25](). 

### Data Flow from Cuts to H3 Prompts

```mermaid
graph TD
    subgraph "Natural Language & Code Space"
        SC[seedScenes Working Draft] -->|Storyboard Pass| SJSON[storyboard.json]
        SJSON -->|Validation Engine| VAL[validate command]
        SJSON -->|Export CLI| EX[exportPack manifest.json]
    end

    subgraph "H3 Prompt Assembly Space"
        SJSON -->|h3AlignmentLine Generator| H3P[h3Prompt String]
        VAL -->|Verbatim Checkup| ALGN[Alignment Line Match]
        VAL -->|Cut Accumulation| CUTS[Shot Timestamps At 00:0X.XXX]
        H3P -->|Written to| PMD[prompt.md in Segment Folder]
    end

    EX -->|Bundles Files| SEGF[E01-01 Segment Folders]
    PMD --> SEGF
    
    style SC fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style SJSON fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style VAL fill:#f5f6f5,stroke:#3d6b4f,stroke-width:2px
    style EX fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style H3P fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
```

Sources: [skills/novel-storyboard/references/schema.md](), [skills/novel-storyboard/references/h3-prompt.md]()

### Alignment Line Rules

1. **Multi-shot Segments**: The opening line explicitly links reference pictures to cumulative timestamps derived from cut durations [skills/novel-storyboard/references/schema.md:63-70](), [skills/novel-storyboard/references/h3-prompt.md:13-16]():
   ```text
   How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot 2) aligns with the 3.00-second mark of the target video; ….
   ```
2. **Single-shot Segments**: Uses the fixed I2VA syntax format [skills/novel-storyboard/references/h3-prompt.md:15]()`:
   ```text
   For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.
   ```
3. **Verbatim Checkup**: The validation engine checks that changing cut durations automatically invalidates the `h3AlignmentLine` if it drifts from the calculated cuts [skills/novel-storyboard/references/schema.md:65](), [skills/novel-storyboard/references/h3-prompt.md:28]().

---

## 2. `[Shot k]` Markers and Prompt Anatomy

Each segment's `h3Prompt` adheres to a rigid multi-section schema [skills/novel-storyboard/references/schema.md:47-62](), [skills/novel-storyboard/references/h3-prompt.md:11-25]():

```mermaid
graph TD
    H3[h3Prompt String] --> L1["Alignment Instruction"]
    H3 --> L2["integrated_multimodal_description"]
    H3 --> L3["overall_soundscape"]
    L3 -->|1-4 Sentences| L3Sub["Environmental & Action Sounds"]
    H3 --> L4["non_diegetic_music"]
    L4 -->|1-3 Sentences or N/A| L4Sub["Instrumentation & Tempo"]

    L2 --> S1["[Shot 1] Opening Frame Anchoring"]
    L2 --> S2["[Shot k] At 00:0X.XXX, Camera Cuts"]

    style H3 fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style L2 fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style S1 fill:#f5f6f5,stroke:#3d6b4f,stroke-width:2px
    style S2 fill:#f5f6f5,stroke:#3d6b4f,stroke-width:2px
```

Sources: [skills/novel-storyboard/references/schema.md](), [skills/novel-storyboard/references/h3-prompt.md]()

### Structural Requirements

- **Three Core Sections**: Must include `integrated_multimodal_description`, `overall_soundscape`, and `non_diegetic_music` in exact order [skills/novel-storyboard/references/schema.md:54-61](), [skills/novel-storyboard/references/h3-prompt.md:17-24]().
- **Shot Timestamp Calculation**: Every `[Shot k]` ($k \ge 2$) must start with `At 00:0X.XXX,` where `X.XXX` represents the cumulative sum of preceding cut durations [skills/novel-storyboard/references/schema.md:67](), [skills/novel-storyboard/references/h3-prompt.md:19]().
- **Dialogue Tagging (`<d>`)**: Spoken lines must appear verbatim inside `<d>[Chinese] Text</d>` tags [skills/novel-storyboard/references/schema.md:68](), [skills/novel-storyboard/references/h3-prompt.md:8-38]()`. Off-screen voiceovers use the exact phrase `says in an off-screen voiceover … while their lips remain completely closed` [skills/novel-storyboard/references/h3-prompt.md:39]().
- **Language Mode & Camera Terms**: Under English prompt mode (`promptLang: 'en'`), character names are prohibited outside of dialogue tags; camera movements must incorporate permitted H3 vocabulary terms (e.g., `push in`, `pan left`, `tracking shot`) [skills/novel-storyboard/references/schema.md:19](), [skills/novel-storyboard/references/h3-prompt.md:7-33]().

---

## 3. Export Packs (`manifest.json` and Segment Folders)

When exporting production assets, the storyboard skill generates a structured bundle of directories and manifest files [skills/novel-storyboard/references/schema.md:7-8](), [skills/novel-storyboard/references/frame.md:6-7]().

### Production Directory Layout

```mermaid
graph TD
    Root[Export Root Directory] --> Manifest[manifest.json]
    Root --> SegDir1[E01-01/]
    Root --> SegDir2[E01-02/]
    
    SegDir1 --> F1[f1.png - Main Keyframe at 0.00s]
    SegDir1 --> F2[f2.png - Sub-frame at Cut 2]
    SegDir1 --> F3[f3.png - Sub-frame at Cut 3]
    SegDir1 --> PMD[prompt.md - Full h3Prompt Content]

    style Root fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style Manifest fill:#f5f6f5,stroke:#3d6b4f,stroke-width:2px
    style SegDir1 fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style PMD fill:#f5f6f5,stroke:#c56a4e,stroke-width:2px
```

Sources: [skills/novel-storyboard/references/schema.md](), [skills/novel-storyboard/references/frame.md]()

### Manifest Specifications

The `manifest.json` artifact indexes all exported segment folders, referencing asset paths, cut timing breakdowns, and associated quality gate statuses. Each segment folder (`<段号>/`, e.g., `E01-01/`) bundles:
- `f1.png`: The primary master frame anchored at `0.00s` [skills/novel-storyboard/references/schema.md:7](), [skills/novel-storyboard/references/frame.md:6-7]().
- `f2.png`, `f3.png`, etc.: Sub-frames corresponding to sequential internal cut timestamps [skills/novel-storyboard/references/schema.md:7](), [skills/novel-storyboard/references/frame.md:6-7]().
- `prompt.md`: The compiled `h3Prompt` text file ready to be uploaded directly into the MiniMax H3 pipeline alongside the image frames [skills/novel-storyboard/references/schema.md:7](), [skills/novel-storyboard/references/frame.md:6-7]().

---

## 4. Frame Generation Conventions (`frame.md`)

Frame generation relies on native execution systems (such as codex `$imagegen`) without requiring external API keys [skills/novel-storyboard/references/frame.md:1-4]().

### Reference Mount Discipline (`-i` flags)

1. **Scene Reference Sheets**: Must reference `images/<场景名>-sheet.png` from `novel-art` to establish environmental lighting, materials, and weathering [skills/novel-storyboard/references/frame.md:13]().
2. **Character Sheets**: Must attach character sheets (`images/<角色名>-sheet.png`) for every recurring persona present in the frame [skills/novel-storyboard/references/frame.md:14]().
3. **Prop Assets**: Narrative props (`images/<道具名>-sheet.png`) appearing within the frame must be explicitly attached as reference images to prevent asset drift [skills/novel-storyboard/references/frame.md:15-17]().
4. **Positional State Tracking**: Prompts must explicitly describe the character's immediate spatial and physical status (e.g., `already boarded the boat`, `standing inside the cabin`) because image generation models prioritize reference images over abstract spatial text descriptions [skills/novel-storyboard/references/frame.md:18-20]().
5. **Clean Frame Suffix**: Prompts conclude with the mandatory enforcement string [skills/novel-storyboard/references/frame.md:30]():
   ```text
   No text, no watermark, no borders — a single clean full-bleed frame.
   ```

Sources: [skills/novel-storyboard/references/frame.md]()

---

## Sources

- [CLAUDE.md]()
- [.gitignore]()
- [skills/novel-storyboard/references/schema.md]()
- [skills/novel-storyboard/references/storyboard-pass.md]()
- [skills/novel-storyboard/assets/report.webp]()
- [skills/novel-storyboard/references/frame.md]()
- [skills/novel-storyboard/references/h3-prompt.md]()
- [skills/novel-storyboard/references/report-style.md]()

---

