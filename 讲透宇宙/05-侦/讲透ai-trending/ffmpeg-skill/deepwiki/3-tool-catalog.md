<!-- source: DeepWiki mcp.deepwiki.com · repo kajisho5/ffmpeg-skill · page 3 Tool Catalog · fetched 2026-12-01 -->

# Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [references/scripts.md](references/scripts.md)

</details>



The `ffmpeg-skill` toolkit provides **21 local CLI tools** designed to give coding agents deterministic control over media processing [README.md:28-29](). Eschewing fragile shell string concatenation, every tool operates as an independent Python script with typed `argparse` parameters [README.md:43](). These tools are organized into five functional domains: analysis and inspection, editing, audio processing, picture/graphics, and delivery/orchestration.

Each script integrates directly with the core runtime state [README.md:81-92](), exposes its interface via the execution contract [README.md:45](), and functions seamlessly over the Model Context Protocol (MCP) [README.md:28]().

---

### Tool Domain Architecture

```mermaid
flowchart TD
    Catalog[ToolCatalog] --> Analysis[AnalysisAndInspection]
    Catalog --> Editing[EditingTools]
    Catalog --> Audio[AudioTools]
    Catalog --> Picture[PictureAndGraphics]
    Catalog --> Delivery[DeliveryAndOrchestration]

    Analysis --> Probe["scripts/probe.py"]
    Analysis --> Scenes["scripts/scenes.py"]
    Analysis --> Silence["scripts/silence.py"]
    Analysis --> Verify["scripts/verify.py"]
    Analysis --> Look["scripts/look.py"]
    Analysis --> Report["scripts/report.py"]

    Editing --> Cut["scripts/cut.py"]
    Editing --> Join["scripts/join.py"]
    Editing --> Fit["scripts/fit.py"]

    Audio --> AudioProc["scripts/audio.py"]
    Audio --> Loudness["scripts/loudness.py"]
    Audio --> Sync["scripts/sync.py"]

    Picture --> Caption["scripts/caption.py"]
    Picture --> Overlay["scripts/overlay.py"]
    Picture --> Graphics["scripts/graphics.py"]
    Picture --> Color["scripts/color.py"]

    Delivery --> Export["scripts/export.py"]
    Delivery --> Check["scripts/check.py"]
    Delivery --> Render["scripts/render.py"]
    Delivery --> Batch["scripts/batch.py"]
    Delivery --> Multicam["scripts/multicam.py"]
```

Sources: `references/scripts.md:6-29`

---

## 3.1. Analysis and Inspection Tools

Analysis tools enforce the core design rule: **probe first** [README.md:43](). Before any transformation occurs, media files must be measured for stream layouts, container properties, audio levels, and scene changes. This category includes tools for inspecting raw parameters, detecting silence and scene cuts, and generating visual contact sheets or HTML delivery reports [references/scripts.md:6-21]().

For deep technical details, implementations, and flag specifications, see [Analysis and Inspection Tools](#3.1).

Sources: `references/scripts.md:6-21`

---

## 3.2. Editing Tools: Cut, Join, Fit

The editing suite handles temporal and spatial manipulation of video streams while prioritizing **lossless stream copy** whenever possible [README.md:44-46](). Tools in this category execute precise timeline cuts, multi-file concatenation with transitions, speed changes, aspect ratio padding/cropping, and variable-to-constant frame rate conversions [references/scripts.md:7-10]().

For detailed precision levels, fallback logic, and stream-copy boundaries, see [Editing Tools: Cut, Join, Fit](#3.2).

Sources: `references/scripts.md:7-10`

---

## 3.3. Audio Tools

Audio management treats sound as a first-class citizen within the pipeline [README.md:35](). These scripts manage multi-channel layouts, voice chain processing (denoising, compression, ducking), two-pass EBU R128 loudness normalization, and automated cross-correlation for drift correction and A/V sync [references/scripts.md:25-28]().

For implementation details on typed dynamics and normalization passes, see [Audio Tools](#3.3).

Sources: `references/scripts.md:25-28`

---

## 3.4. Picture, Text and Graphics Tools

Visual enhancements, subtitle generation, and color grading are handled by dedicated graphics and text modules [README.md:28](). This domain covers speech-to-text transcription (via optional local Whisper engines), Advanced Substation Alpha (ASS) karaoke rendering, image overlays, motion-graphics templates, and HDR-to-SDR tone mapping with 3D LUT applications [references/scripts.md:17-26]().

For complete configurations on subtitles, HDR tags, and templates, see [Picture, Text and Graphics Tools](#3.4).

Sources: `references/scripts.md:17-26`

---

## 3.5. Delivery and Orchestration Tools

Orchestration tools tie individual operations together into reproducible pipelines [README.md:28](). Using `render.py` with `project.json` files, complex multi-step edits can be run deterministically [references/scripts.md:11](). This group also handles platform pre-delivery compliance checks (`check.py`), export presets (`export.py`), cached folder batching (`batch.py`), and multi-camera synchronization (`multicam.py`) [references/scripts.md:11-29]().

```mermaid
flowchart LR
    NLReq["User Natural Language Request"] --> Skill["SKILL.md Agent Instructions"]
    Skill --> RenderExec["scripts/render.py project.json"]
    RenderExec --> BatchExec["scripts/batch.py recipe.json"]
    BatchExec --> CheckExec["scripts/check.py --platform reels"]
    CheckExec --> ExportExec["scripts/export.py --preset reels"]
```

Sources: `README.md:81-92`, `references/scripts.md:11-29`

For comprehensive orchestration workflows and platform specifications, see [Delivery and Orchestration Tools](#3.5).

Sources: `references/scripts.md:11-29`

---

