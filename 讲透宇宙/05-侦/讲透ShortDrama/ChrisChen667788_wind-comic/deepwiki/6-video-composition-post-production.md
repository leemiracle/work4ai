<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 6 Video Composition & Post-Production · fetched 2026-11-12 -->

# Video Composition & Post-Production

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- VERSIONS.md
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/algorithms.md
- docs/modelscope-intro.md
- lib/audio-ducking.ts
- lib/audio-encode.ts
- lib/color-grade.ts
- lib/edit-rhythm.ts
- package.json
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/video-composer.ts
- services/video-export-service.ts
- tests/beat-detect.test.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts
- tests/v12-195-audio-quality.test.ts
- tests/v12-196-subtitle-armor.test.ts
- tests/v12-200-color-transition.test.ts
- tests/v12-205-visual-base.test.ts
- tests/v12-206-audio-precision.test.ts
- tests/v12-67-bgm-ducking.test.ts

</details>



The Video Composition & Post-Production system is the final stage of the Wind Comic pipeline, responsible for transforming raw AI-generated assets (video clips, TTS audio, and BGM) into a polished, cinematic short-form drama. Unlike standard AI video tools that output single clips, Wind Comic employs an **honest multi-agent pipeline** that concludes with a professional-grade non-linear assembly process using FFmpeg.

The system handles complex editing tasks including **xfade transitions**, **J-Cuts/L-Cuts**, **beat-aligned snapping**, **color grading**, and **hard-burned CJK subtitles** to ensure the final MP4 is ready for distribution on platforms like TikTok or YouTube.

### System Overview Diagram

The following diagram illustrates the flow from raw asset generation to the final post-production export, mapping logical stages to the core code entities.

**Post-Production Data Flow**
```mermaid
graph TD
    subgraph "Asset Space"
        A["VideoClip (MP4)"]
        B["TTS Audio (WAV)"]
        C["BGM (MP3)"]
    end

    subgraph "Code Entity Space"
        D["hybrid-orchestrator.ts"]
        E["editor-agent.ts"]
        F["video-composer.ts"]
        G["video-export-service.ts"]
    end

    subgraph "FFmpeg Pipeline"
        H["concatVideos()"]
        I["xfade Filters"]
        J["Subtitle Burn (ASS)"]
        K["Audio Ducking"]
    end

    A & B & C --> D
    D --> E["runEditor()"]
    E --> F
    F --> H
    H --> I
    I --> J
    J --> K
    K --> G["exportProject()"]
    G --> L["Final.mp4"]
```
Sources: [services/hybrid-orchestrator.ts:19-20](), [services/video-composer.ts:1-10](), [services/video-export-service.ts:1-5]()

---

## 6.1 Video Composer & FFmpeg Pipeline
The `video-composer.ts` module serves as the engine for video assembly. It utilizes `fluent-ffmpeg` to execute complex filtergraphs that would be impossible for a single AI model to generate.

Key capabilities include:
*   **Transition Computation**: Automated calculation of `xfade` offsets based on shot durations and transition types (fade, dissolve, wipe) [services/video-composer.ts:102-115]().
*   **Audio Editing**: Implementation of J-Cuts and L-Cuts to ensure smooth narrative flow, along with automated audio ducking between BGM and voiceovers [lib/audio-ducking.ts:1-10]().
*   **Subtitle Engine**: Burning CJK subtitles directly into the video stream using the `subtitles` filter and system fonts, bypassing the "garbled text" issues common in AI video models [tests/v12-196-subtitle-armor.test.ts:1-10]().
*   **Speed Ramping**: Applying S-curve or linear speed multipliers to highlight shots [services/video-composer.ts:114-115]().

For details, see [Video Composer & FFmpeg Pipeline](#6.1).

---

## 6.2 Recompose, Localization & End Cards
Post-production in Wind Comic is non-destructive. The system allows for "Recomposition"—re-rendering the final video with updated timing or music without re-generating expensive AI video assets.

*   **Localization**: The `localize` workflow uses LLMs to translate scripts and re-runs the TTS/Lip-sync pipeline to produce foreign-language variants [tests/v12-165-language-chain.test.ts:41-49]().
*   **End Cards**: Automated generation of CTA (Call to Action) frames and "Hook" end cards to maximize viewer retention [lib/hook-audit.ts:42-50]().
*   **Karaoke Subtitles**: An ASS-based engine that syncs subtitle "sweep" animations with the actual duration of TTS audio [services/video-composer.ts:130-131]().

For details, see [Recompose, Localization & End Cards](#6.2).

---

## 6.3 Edit Rhythm, Beat Detection & Color Grading
Wind Comic moves beyond simple concatenation by applying "Intelligent Editing" heuristics that mimic a human editor's sense of rhythm.

*   **Beat Snapping**: The system analyzes BGM using FFmpeg's `silencedetect` to identify onsets and snaps shot transitions to the nearest beat within a ±150ms window [lib/beat-detect.ts:19-20]().
*   **Emotion-Based Pacing**: Using `emotionTemperature` and `tensionLevel` from the script, the editor compresses boring segments and allows high-tension moments to "breathe" [lib/edit-rhythm.ts:1-10]().
*   **Color Grading**: Automated application of LUT-like filters based on the genre (e.g., "Cyberpunk" gets neon/glitch grading, "Noir" gets high-contrast B&W) [lib/color-grade.ts:1-10]().

### Editing Logic Hierarchy
The following diagram bridges the natural language "Edit Style" to the code parameters used in the FFmpeg filtergraph.

**Edit Strategy Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        Style["'Action Style'"]
        Genre["'Suspense'"]
    end

    subgraph "Heuristic Logic"
        Rhythm["applyEmotionPacing()"]
        Trans["selectTransitions()"]
        Grade["buildColorGradeFilter()"]
    end

    subgraph "Code Parameters"
        Comp["compressionBias"]
        Cut["cutBias"]
        LUT["colorMatrix"]
    end

    Style --> Rhythm & Trans
    Genre --> Grade
    Rhythm --> Comp
    Trans --> Cut
    Grade --> LUT
```
Sources: [lib/edit-style.ts:1-10](), [lib/edit-rhythm.ts:20-23](), [lib/color-grade.ts:16-17]()

For details, see [Edit Rhythm, Beat Detection & Color Grading](#6.3).

---

### Export Formats & Quality Gates
Before a video is finalized, it must pass a **Film Health Report**. This automated check uses `ffprobe` to verify:
1.  **Aspect Ratio**: Ensuring 9:16 or 16:9 consistency [lib/video-aspect.ts:67-68]().
2.  **Audio Integrity**: Checking for bit depth and sample rate compliance [lib/audio-encode.ts:15-16]().
3.  **Visual Quality**: Using a CRF (Constant Rate Factor) of 20 to minimize encoding loss [services/video-composer.ts:17-19]().

| Format | Usage | Features |
| :--- | :--- | :--- |
| **MP4 (H.264)** | Standard Distribution | AAC Audio, Hard-burned subs |
| **MP4 (4K)** | High-Quality Export | Increased bitrate, unsharp filter |
| **AAF / EDL** | Professional NLE | Export to Premiere/DaVinci |
| **GIF / WebP** | Social Preview | Animated thumbnails |

Sources: [services/video-composer.ts:17-27](), [services/video-export-service.ts:120-121](), [VERSIONS.md:134]()

---

