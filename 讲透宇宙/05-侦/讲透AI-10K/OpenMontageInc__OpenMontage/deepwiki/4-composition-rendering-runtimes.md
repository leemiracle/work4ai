<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · page 4 Composition & Rendering Runtimes · fetched 2026-11-19 -->

# Composition & Resolution Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [remotion-composer/src/Explainer.tsx](remotion-composer/src/Explainer.tsx)
- [remotion-composer/src/Root.tsx](remotion-composer/src/Root.tsx)
- [tests/tools/test_caption_props_passthrough.py](tests/tools/test_caption_props_passthrough.py)
- [tests/tools/test_documentary_governance.py](tests/tools/test_documentary_governance.py)
- [tests/tools/test_remotion_diagnostics.py](tests/tools/test_remotion_diagnostics.py)
- [tests/tools/test_video_compose_chart_palette.py](tests/tools/test_video_compose_chart_palette.py)
- [tests/tools/test_video_compose_profile_aspect.py](tests/tools/test_video_compose_profile_aspect.py)
- [tools/video/video_compose.py](tools/video/video_compose.py)

</details>



This page covers how edit decisions, asset manifests, and audio tracks are transformed into final rendered pixels across OpenMontage's three technical rendering engines: Remotion, HyperFrames, and FFmpeg. The core orchestration layer acts as a strict bridge between high-level agent instructions and low-level rendering pipelines, enforcing anti-silent-swap governance and deterministic execution.

For detailed explorations of specific subsystems, refer to the child pages:
- [VideoCompose Orchestration](#4.1)
- [Remotion Composer](#4.2)
- [Captions & Subtitles Rendering](#4.3)
- [HyperFrames & Ink Theater Runtimes](#4.4)
- [Style Playbooks & Theming](#4.5)

---

## Runtime Routing & Architecture Overview

When an agent finalizes production planning, the rendering path is locked into `edit_decisions.render_runtime`. OpenMontage supports three distinct execution backends managed via `VideoCompose` in `tools/video/video_compose.py`:

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Agent Edit Decisions"] --> B["Render Runtime Selection"]
    end

    subgraph CodeEntity["Code Entity Space"]
        B --> C["VideoCompose execution in tools/video/video_compose.py"]
        C --> D{"render_runtime"}
        D -->|"remotion"| E["Root in remotion-composer/src/Root.tsx"]
        D -->|"hyperframes"| F["HyperFrames CLI & HTML/GSAP Engine"]
        D -->|"ffmpeg"| G["FFmpeg Concat & Transcode Pipeline"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: [tools/video/video_compose.py:1-30](), [remotion-composer/src/Root.tsx:1-25]*

---

## 4.1 VideoCompose Orchestration

The `VideoCompose` class in `tools/video/video_compose.py` provides the central pipeline-facing orchestration surface [tools/video/video_compose.py:3-7]. It handles operations such as `compose`, `render`, `remotion_render`, `burn_subtitles`, `overlay`, and `encode` [tools/video/video_compose.py:84-95]. 

Runtime locking prevents silent fallbacks if a requested backend (such as HyperFrames or Remotion) is missing or unconfigured [tools/video/video_compose.py:26-28]. Preflight diagnostics check binary availability via `shutil.which` and validate metadata integrity before subprocess invocation.

For deep dives into runtime locking, atelier mode, and media staging, see [VideoCompose Orchestration](#4.1).

*Sources: [tools/video/video_compose.py:1-163](), [tests/tools/test_documentary_governance.py:113-140]()*

---

## 4.2 Remotion Composer

Remotion serves as the primary frame-accurate rendering engine for data-driven explainers, cinematic montages, and talking heads. The composition registry is defined in `remotion-composer/src/Root.tsx`, mounting components like `Explainer` [remotion-composer/src/Explainer.tsx:1-13], `CinematicRenderer`, and `TalkingHead` [remotion-composer/src/Root.tsx:136-194].

Themes, typography loaders (such as Space Grotesk), and chart generators provide rich motion graphics out-of-the-box while maintaining strict styling contracts.

For details on the component library, scene structures, and setup, see [Remotion Composer](#4.2).

*Sources: [remotion-composer/src/Explainer.tsx:1-38](), [remotion-composer/src/Root.tsx:1-122]*

---

## 4.3 Captions & Subtitles Rendering

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        H["Word-Level Transcript & Captions"] --> I["Subtitle Styling & Customization"]
    end

    subgraph CodeEntity["Code Entity Space"]
        I --> J["RemotionCaptionBurn in tools/video/remotion_caption_burn.py"]
        J --> K["CaptionOverlay Component in remotion-composer/src/components/CaptionOverlay.tsx"]
        K --> L["Subtitle Fallback via FFmpeg Burn-In"]
    end

    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
```
*Sources: [tests/tools/test_caption_props_passthrough.py:1-45](), [remotion-composer/src/Explainer.tsx:22-23]*

Word-level karaoke captions and Thai/RTL tokenization are managed via `RemotionCaptionBurn` and the React `CaptionOverlay` component [tests/tools/test_caption_props_passthrough.py:1-20]. Subtitle properties (`captionProps`) are seamlessly passed through edit decision artifacts down into Remotion renders [tests/tools/test_caption_props_passthrough.py:52-63]. When Remotion is bypassed or unavailable, an FFmpeg subtitle fallback burns ASS/SRT files directly into the stream.

For implementation details on tokenization, RTL contracts, and karaoke effects, see [Captions & Subtitles Rendering](#4.3).

*Sources: [tests/tools/test_caption_props_passthrough.py:1-127]*

---

## 4.4 HyperFrames & Ink Theater Runtimes

HyperFrames provides an HTML/CSS/GSAP-based composition path for kinetic typography, web-to-video promos, and rapid interactive blocks. Alongside HyperFrames, the `ink-theater` JS puppet and motion capture animation toolkit allows complex character setups and creative scripting within web tech stacks.

For details on HyperFrames tools, skill integrations, and puppet runtimes, see [HyperFrames & Ink Theater Runtimes](#4.4).

*Sources: [tools/video/video_compose.py:12-14]*

---

## 4.5 Style Playbooks & Theming

Visual identity is governed by `styles/*.yaml` playbooks which define color palettes, typography contracts, and chart styling [tests/tools/test_video_compose_chart_palette.py:1-6]. `VideoCompose` translates playbook definitions into Remotion `ThemeConfig` objects, ensuring top-level and nested `chart_palette` fields take precedence over default theme mappings [tests/tools/test_video_compose_chart_palette.py:23-45].

For playbook schemas, contrast rules, and taste governance, see [Style Playbooks & Theming](#4.5).

*Sources: [remotion-composer/src/Root.tsx:24-40](), [tests/tools/test_video_compose_chart_palette.py:1-45]*

---

