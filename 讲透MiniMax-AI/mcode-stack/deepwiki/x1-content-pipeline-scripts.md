<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mcode-stack · extra page Content Pipeline Scripts · fetched 2026-12-14 -->

# Content Pipeline Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/jiachen/skills/making-content/references/text-density-lint.md](stacks/jiachen/skills/making-content/references/text-density-lint.md)
- [stacks/jiachen/skills/making-content/requirements.txt](stacks/jiachen/skills/making-content/requirements.txt)
- [stacks/jiachen/skills/making-content/scripts/capture.py](stacks/jiachen/skills/making-content/scripts/capture.py)
- [stacks/jiachen/skills/making-content/scripts/compositor.html](stacks/jiachen/skills/making-content/scripts/compositor.html)
- [stacks/jiachen/skills/making-content/scripts/fetch_assets.py](stacks/jiachen/skills/making-content/scripts/fetch_assets.py)
- [stacks/jiachen/skills/making-content/scripts/lint.py](stacks/jiachen/skills/making-content/scripts/lint.py)
- [stacks/jiachen/skills/making-content/scripts/render.py](stacks/jiachen/skills/making-content/scripts/render.py)
- [stacks/jiachen/skills/making-content/scripts/timeline.py](stacks/jiachen/skills/making-content/scripts/timeline.py)
- [stacks/jiachen/skills/making-content/scripts/tts.py](stacks/jiachen/skills/making-content/scripts/tts.py)

</details>



This page documents the scripts and configuration files that make up the content generation pipeline for the `jiachen` stack's `making-content` skill `[stacks/jiachen/skills/making-content/requirements.txt]()`. This pipeline automates the transformation of script definitions into polished 9:16 vertical videos suitable for platforms like TikTok, Douyin, and Xiaohongshu.

---

## 1. Pipeline Overview and Requirements

The content pipeline takes text scripts (`script.json`) and external URL references (`sources.json`) and runs them through text-to-speech synthesis, browser-based source capture, timeline orchestration, deterministic visual rendering, and automated text-density linting.

### External Dependencies and Environment (`requirements.txt`)
The execution environment requires Python 3, `ffmpeg` and `ffprobe` binaries on the system `PATH`, and appropriate CJK font families (`PingFang SC` on macOS or `Noto Sans CJK SC` on Linux) [stacks/jiachen/skills/making-content/requirements.txt:1-2](). Python dependencies are specified in `requirements.txt`:
* `playwright`: Headless browser automation for screenshots and video frame generation via Chromium.
* `edge-tts`: Free draft text-to-speech engine using Microsoft Edge read-aloud web service.
* `aiohttp`: Asynchronous HTTP client/server for Edge TTS network streaming.
* `numpy` & `soundfile`: Audio processing, envelope ducking, and noise generation for timelines.
* `requests`: Synchronous HTTP requests for fetching remote fonts, avatars, and assets.
* `Pillow`: Image processing for contact sheet generation (`sheet.jpg`).

---

## 2. Script Component Breakdown

The pipeline consists of six primary executable python scripts, a web compositor, and a set of strict lint rules.

### Script Catalog

| Script | Purpose | Key Inputs | Key Outputs |
| :--- | :--- | :--- | :--- |
| `tts.py` | Synthesizes voice clips and word-level timestamps per narration line [stacks/jiachen/skills/making-content/scripts/tts.py:2-4]() | `script.json`, `VOLC_TTS_API_KEY` (opt) | `<out>/NN.mp3`, `<out>/NN.json` |
| `capture.py` | Captures source webpages as 9:16 mobile screenshots with localized quote bounding boxes [stacks/jiachen/skills/making-content/scripts/capture.py:2-13]() | `script.json`, `sources.json` | `<out>/index.json`, PNG screenshots |
| `fetch_assets.py` | Downloads fonts (`fonts.css`), owner avatars (`logos/`), and royalty-free music (`music/`) [stacks/jiachen/skills/making-content/scripts/fetch_assets.py:2-8]() | Google Fonts / GitHub API / Incompetech | Local asset directories |
| `timeline.py` | Synchronizes TTS word timestamps, shot cuts, caption cues, and background audio ducking [stacks/jiachen/skills/making-content/scripts/timeline.py:4-10]() | `script.json`, TTS files, music file | `timeline.json`, `mix.wav` |
| `render.py` | Renders `compositor.html` frame-by-frame into an H.264 MP4 or inspection stills [stacks/jiachen/skills/making-content/scripts/render.py:2-7]() | `compositor.html`, `timeline.json`, `mix.wav` | `video.mp4` or `stills/` + `sheet.jpg` |
| `lint.py` | Measures visible text density, font levels, reading load, and safe zone compliance [stacks/jiachen/skills/making-content/scripts/lint.py:2-11]() | `compositor.html`, `timeline.json`, `shots/index.json` | CLI validation report (exit 0/1) |

---

## 3. Architecture and Data Flow

The following diagram illustrates how raw source artifacts and scripts flow into intermediate json/audio files, culminating in the final rendered video and validation metrics.

```mermaid
graph TD
    subgraph "Input Space"
        SJ["script.json"]
        SJSRC["sources.json"]
        MUS["music track"]
    end

    subgraph "Asset & Voice Ingestion"
        FA["fetch_assets.py"] --> FONT["fonts/fonts.css"]
        FA --> LOGO["logos/*.png"]
        FA --> MFILE["music/*.mp3"]
        
        TTS["tts.py"] --> TTSOUT["tts/NN.mp3 & NN.json"]
        SJ --> TTS
    end

    subgraph "Page Capture & Timeline"
        CAP["capture.py"] --> SHOTS["shots/index.json & *.png"]
        SJSRC --> CAP
        SJ --> CAP
        
        TL["timeline.py"] --> TJSON["timeline.json"]
        TL --> MWAV["mix.wav"]
        TTSOUT --> TL
    end

    subgraph "Rendering & Validation"
        REND["render.py"] --> MP4["video.mp4"]
        REND --> STILLS["stills/ & sheet.jpg"]
        TJSON --> REND
        SHOTS --> REND
        MWAV --> REND
        COMP["compositor.html"] --> REND
        COMP --> LINT
        
        LINT["lint.py"] --> LREPORT["Text-Density Report"]
        TJSON --> LINT
        SHOTS --> LINT
    end

    style SJ fill:#f5f3ee,stroke:#111,stroke-width:2px
    style MP4 fill:#ffe14d,stroke:#111,stroke-width:2px
    style LREPORT fill:#ffe14d,stroke:#111,stroke-width:2px
```

Sources: `[stacks/jiachen/skills/making-content/scripts/tts.py](), [stacks/jiachen/skills/making-content/scripts/capture.py](), [stacks/jiachen/skills/making-content/scripts/timeline.py](), [stacks/jiachen/skills/making-content/scripts/render.py](), [stacks/jiachen/skills/making-content/scripts/lint.py]()`

---

## 4. Implementation Details of Core Scripts

### Text-to-Speech (`tts.py`)
`tts.py` invokes either Microsoft Edge's text-to-speech service (`edge-tts`) or Volcengine's Doubao voice clone API (`volc`) [stacks/jiachen/skills/making-content/scripts/tts.py:7-10](). 
* **Speakable Text Normalization**: Underscores or hyphens embedded in identifiers (e.g., `rusty_v8`) are converted to spaces so TTS engines pronounce them correctly rather than reading them literally as "underscore" or punctuation marks [stacks/jiachen/skills/making-content/scripts/tts.py:12-13, 30-31]().
* **Caching**: Existing generated outputs are preserved unless `--force` or `--only` is specified, making incremental generation robust [stacks/jiachen/skills/making-content/scripts/tts.py:95-98]().

### Source Capture (`capture.py`)
`capture.py` launches a mobile Chromium context via Playwright to screenshot target web views at high device scale factor (`DSF=5`, yielding 2160x3840 source frames for crisp compositor zooming) [stacks/jiachen/skills/making-content/scripts/capture.py:18-19, 91-93]().
* **Quote Location**: It searches the DOM tree walkers for matching text phrases or CSS selectors (e.g., `#LC15`), creates a temporary text range, scrolls the target quote to 40% vertical height on screen, and records bounding boxes (`rects`) [stacks/jiachen/skills/making-content/scripts/capture.py:24-39, 54-76]().

### Timeline Orchestration (`timeline.py`)
`timeline.py` reads `script.json` and per-line TTS JSON word timestamps to produce `timeline.json` and `mix.wav` [stacks/jiachen/skills/making-content/scripts/timeline.py:4]().
* **Shot Anchors**: Shot cut boundaries snap to the precise timing of anchor words specified in the script [stacks/jiachen/skills/making-content/scripts/timeline.py:7, 84-88]().
* **Caption Splitting and Merging**: Captions are parsed from line definitions, split to fit length constraints, and checked via `merge_fast()` to ensure short segments do not flash by faster than minimum display durations [stacks/jiachen/skills/making-content/scripts/timeline.py:7-9, 37-63]().

### Compositor & Rendering (`compositor.html` & `render.py`)
`render.py` instantiates a Playwright browser pointing at `compositor.html`, which handles deterministic layout of 1080x1920 frames [stacks/jiachen/skills/making-content/scripts/compositor.html:6-7, stacks/jiachen/skills/making-content/scripts/render.py:23-31]().
* **Frame Pipe**: Frames are captured as JPEGs (`JPEG_Q=92`) and piped directly into `ffmpeg` alongside `mix.wav` with loudness normalization (`-14 LUFS`) to generate the final H.264 MP4 file [stacks/jiachen/skills/making-content/scripts/render.py:16-18, 67-76]().
* **Stills and Sheets**: Passing `--stills` writes out settled end frames and stitches them into a contact sheet (`sheet.jpg`) for visual inspection [stacks/jiachen/skills/making-content/scripts/render.py:4-5, 52-65]().

---

## 5. Text-Density Lint Rules and `lint.py`

`lint.py` enforces strict short-video layout and cognitive-load rules by measuring every visible text node rendered in `compositor.html` [stacks/jiachen/skills/making-content/scripts/lint.py:2-11]().

### Summary of Lint Rules

| Rule | Threshold / Value | Source / Rationale |
| :--- | :--- | :--- |
| **Safe Zone** | x: 60–1020 (above y 850), x: 60–960 (below y 850); y: 180–1600 | TikTok/Douyin overlay areas (top tabs, right-side action rail, bottom description/music blocks) [stacks/jiachen/skills/making-content/references/text-density-lint.md:27]() |
| **Caption Position** | Top at $y \ge 1380$ | Low and out of the center, staying above bottom overlays [stacks/jiachen/skills/making-content/references/text-density-lint.md:28]() |
| **Caption Constraints** | Max 1 line, $\le 16$ characters ($字$) | Netflix Simplified Chinese timed text guidelines [stacks/jiachen/skills/making-content/references/text-density-lint.md:29]() |
| **Caption Speed** | Max 9 chars/s, min 0.6s on screen | Adult reading speed limits; prevents flicker [stacks/jiachen/skills/making-content/references/text-density-lint.md:30]() |
| **Body Font Size** | $\ge 34\text{ px}$ (labels $\ge 26\text{ px}$ if $\le 24$ chars) | Legible on phones held at arm's length [stacks/jiachen/skills/making-content/references/text-density-lint.md:32]() |
| **Text Blocks per Screen** | Max 4 (excluding captions) | Keeps focal points few, reducing eye jumps [stacks/jiachen/skills/making-content/references/text-density-lint.md:33]() |
| **Reading Load per Screen** | Max 36 (excluding captions; 汉字 = 1, Latin = 0.5) | Ensures screen can be read once while voice speaks [stacks/jiachen/skills/making-content/references/text-density-lint.md:14, 34]() |
| **Font-Size Levels** | Max 3 hierarchy levels (sizes within 15% count as one) | Preserves visual hierarchy [stacks/jiachen/skills/making-content/references/text-density-lint.md:35]() |

Sources: `[stacks/jiachen/skills/making-content/references/text-density-lint.md](), [stacks/jiachen/skills/making-content/scripts/lint.py]()`

### Lint Validation Architecture

The diagram below maps the execution flow of the validation script against the compositor environment.

```mermaid
graph TD
    subgraph "Execution Flow"
        CLI["python3 lint.py"] --> PLAY[Playwright headless browser]
        PLAY --> COMPHTML["compositor.html"]
        COMPHTML --> EVAL["JS TreeWalker evaluates DOM nodes"]
        EVAL --> CHECK["check_screen() rule validator"]
        CHECK --> PASS["Exit 0: All shots compliant"]
        CHECK --> FAIL["Exit 1: Violations printed (safe zone, load, size)"]
    end

    style CLI fill:#f5f3ee,stroke:#111,stroke-width:2px
    style PASS fill:#ffe14d,stroke:#111,stroke-width:2px
    style FAIL fill:#e0592a,stroke:#111,stroke-width:2px
```

Sources: `[stacks/jiachen/skills/making-content/scripts/lint.py]()`

---

## 6. Common Troubleshooting and Fixes

When `lint.py` or rendering fails, consult the common diagnostic patterns below:

* **`N text blocks > 4`**: Combine distinct labels and values into unified elements, remove redundant text that the voice narration already speaks, or wrap diagrams inside elements bearing a `data-lint-group` attribute [stacks/jiachen/skills/making-content/references/text-density-lint.md:19, 50]().
* **`reading load N > 36`**: Condense wording (relying on the voice track for details) or split the content across multiple sequential shots [stacks/jiachen/skills/making-content/references/text-density-lint.md:51]().
* **`outside safe zone`**: Relocate elements inward. Bleed layouts may apply to background graphics, but never to textual content [stacks/jiachen/skills/making-content/references/text-density-lint.md:54]().
* **`orphan last line`**: Manually insert newline characters (`\n`) within fields like `zh`, `zh1`, `hook`, or `title` to prevent single orphaned characters on concluding lines [stacks/jiachen/skills/making-content/references/text-density-lint.md:55]().

Sources: `[stacks/jiachen/skills/making-content/references/text-density-lint.md]()`

---

