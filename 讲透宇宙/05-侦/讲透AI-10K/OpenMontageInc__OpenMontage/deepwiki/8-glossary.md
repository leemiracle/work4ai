<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/launch.json](.claude/launch.json)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [AGENT_GUIDE.md](AGENT_GUIDE.md)
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
- [README.md](README.md)
- [assets/showcase.jpg](assets/showcase.jpg)
- [backlot/README.md](backlot/README.md)
- [backlot/server.py](backlot/server.py)
- [backlot/state.py](backlot/state.py)
- [backlot/ui/board.css](backlot/ui/board.css)
- [backlot/ui/board.html](backlot/ui/board.html)
- [backlot/ui/board.js](backlot/ui/board.js)
- [backlot/ui/index.html](backlot/ui/index.html)
- [backlot/ui/lib.js](backlot/ui/lib.js)
- [backlot/ui/library.js](backlot/ui/library.js)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [lib/delivery_promise.py](lib/delivery_promise.py)
- [lib/playbook_generator.py](lib/playbook_generator.py)
- [lib/shot_prompt_builder.py](lib/shot_prompt_builder.py)
- [lib/slideshow_risk.py](lib/slideshow_risk.py)
- [lib/source_media_review.py](lib/source_media_review.py)
- [lib/variation_checker.py](lib/variation_checker.py)
- [remotion-composer/src/Explainer.tsx](remotion-composer/src/Explainer.tsx)
- [remotion-composer/src/Root.tsx](remotion-composer/src/Root.tsx)
- [skills/INDEX.md](skills/INDEX.md)
- [skills/creative/commercial-product-video.md](skills/creative/commercial-product-video.md)
- [tests/backlot/test_state.py](tests/backlot/test_state.py)
- [tests/backlot/test_ui_bug_bash.py](tests/backlot/test_ui_bug_bash.py)
- [tests/lib/test_slideshow_risk_cinematic_movement.py](tests/lib/test_slideshow_risk_cinematic_movement.py)
- [tests/lib/test_source_media_review_real_media.py](tests/lib/test_source_media_review_real_media.py)
- [tests/lib/test_variation_checker_runs.py](tests/lib/test_variation_checker_runs.py)
- [tests/tools/test_caption_props_passthrough.py](tests/tools/test_caption_props_passthrough.py)
- [tests/tools/test_delivery_promise.py](tests/tools/test_delivery_promise.py)
- [tests/tools/test_documentary_governance.py](tests/tools/test_documentary_governance.py)
- [tests/tools/test_image_selector_hooks.py](tests/tools/test_image_selector_hooks.py)
- [tests/tools/test_remotion_diagnostics.py](tests/tools/test_remotion_diagnostics.py)
- [tests/tools/test_seedream_image.py](tests/tools/test_seedream_image.py)
- [tests/tools/test_video_compose_chart_palette.py](tests/tools/test_video_compose_chart_palette.py)
- [tests/tools/test_video_compose_profile_aspect.py](tests/tools/test_video_compose_profile_aspect.py)
- [tests/tools/test_video_selector_routing.py](tests/tools/test_video_selector_routing.py)
- [tools/graphics/image_selector.py](tools/graphics/image_selector.py)
- [tools/graphics/seedream_image.py](tools/graphics/seedream_image.py)
- [tools/video/video_compose.py](tools/video/video_compose.py)
- [tools/video/video_selector.py](tools/video/video_selector.py)

</details>



## Purpose and Scope

This document serves as the canonical technical reference for OpenMontage-specific domain terminology, architectural concepts, data structures, and operational primitives. Each term is formally defined and mapped directly to the underlying Python classes, functions, files, and state schemas within the codebase.

---

## 1. Production State & Monitoring

### Backlot
The read-only local monitoring dashboard and web UI server package that inspects active project runs in real time. Implemented as a FastAPI application that serves derived project states, logs, and media assets via Server-Sent Events (SSE).
- Sources: `backlot/server.py` [backlot/server.py:1-50](), `backlot/state.py` [backlot/state.py:1-40]()

### BoardState
The unified, derived data object constructed by parsing local checkpoint files, asset manifests, and event streams. It abstracts the raw filesystem state into a structured JSON representation consumed by the Backlot web interface.
- Sources: `backlot/state.py` [backlot/state.py:1-50]()

### Stage Rail
The linear or branching progression of pipeline stages (e.g., research, proposal, idea, script, asset, edit, compose, publish) tracked for a given production run. Derived dynamically from pipeline YAML manifests or fallback defaults.
- Sources: `backlot/state.py` [backlot/state.py:26-95]()

### Gate / Gate-Skipped
An explicit workflow barrier requiring human review and approval before execution can proceed past a designated stage. A stage is `gated` when `human_approval_default` is set to true in the pipeline manifest. If bypassed or automatically cleared under specific governance policies, it is marked as `gate-skipped`.
- Sources: `backlot/state.py` [backlot/state.py:145-176](), `lib/pipeline_loader.py` []()

### Checkpoint
A stage-specific JSON persistence record (`checkpoint_<stage>.json`) containing the status, timestamp, review packet, cost snapshot, and artifact references for a completed or in-progress pipeline stage. Managed through checkpoint utilities.
- Sources: `backlot/state.py` [backlot/state.py:118-127](), `lib/checkpoint.py` []()

```mermaid
graph TD
    ProjectDir["Project Directory"] -->|Reads JSON| Checkpoints["checkpoint_*.json"]
    ProjectDir -->|Scans Files| Artifacts["Artifact Manifests"]
    Checkpoints -->|Parsed by| StatePy["backlot/state.py"]
    Artifacts -->|Parsed by| StatePy
    StatePy -->|Derives| BoardState["BoardState JSON"]
    BoardState -->|Served via SSE| BacklotUI["backlot/ui/board.js"]

    subsources
    Sources: backlot/state.py:118-127, backlot/server.py:1-50
```
Sources: `backlot/state.py` [backlot/state.py:118-127](), `backlot/server.py` [backlot/server.py:1-50]()

---

## 2. Composition & Rendering Runtimes

### Atelier vs. Templated
The dual authoring modes for video composition. **Templated** mode assembles pre-built scene components from a shared registry (e.g., standard charts, text cards, and stock clips). **Atelier** mode uses a hand-authored, project-local composition entrypoint that bypasses standard cut schemas and component libraries for bespoke artistic control.
- Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:18-29]()

### Render Runtime
The technical execution engine chosen at the proposal stage (`edit_decisions.render_runtime`) that dictates how edit decisions and assets are compiled into pixels. Supported runtimes include `remotion`, `hyperframes`, and `ffmpeg`.
- Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:7-17]()

### Renderer Family
The taxonomic classification of rendering approaches and target visual schemas (e.g., bespoke atelier runs vs. standardized component renderers).
- Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:18-29]()

### HyperFrames
An HTML/CSS/GSAP-based composition runtime and tool ecosystem used for kinetic typography, web page capture to video, and music-driven motion graphics.
- Sources: `skills/INDEX.md` [skills/INDEX.md:89-95](), `tools/video/video_compose.py` [tools/video/video_compose.py:12-14]()

### MiniCut
A lightweight command-line interface and unified wrapper enabling single-credential sign-in across select downstream commercial models (`minicut_image`, `minicut_tts`, `minicut_music`), with integrated price quoting and interactive execution gating.
- Sources: `docs/PROVIDERS.md` [docs/PROVIDERS.md:89-90]()

```mermaid
graph TD
    ProposalStage["Proposal Stage Plan"] -->|Sets render_runtime| RuntimeChoice{Choose Runtime}
    RuntimeChoice -->|remotion| RemotionEngine["tools/video/video_compose.py (Remotion)"]
    RuntimeChoice -->|hyperframes| HyperFramesEngine["tools/video/video_compose.py (HyperFrames)"]
    RuntimeChoice -->|ffmpeg| FFmpegEngine["tools/video/video_compose.py (FFmpeg)"]
    
    RemotionEngine --> ModeCheck{Composition Mode}
    ModeCheck -->|templated| StandardRegistry["remotion-composer/src/Root.tsx"]
    ModeCheck -->|atelier| LocalAtelier["remotion-composer/projects/ (Bespoke)"]

    subsources
    Sources: tools/video/video_compose.py:7-29, remotion-composer/src/Root.tsx:1-121
```
Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:7-29](), `remotion-composer/src/Root.tsx` [remotion-composer/src/Root.tsx:1-121]()

---

## 3. Selectors, Routing & Governance

### Selector Pattern
An architectural pattern implemented across capability families (e.g., `VideoSelector`, `ImageSelector`) that automatically discovers registered tool providers and routes execution based on capability match, availability, cost, and user preference.
- Sources: `tools/video/video_selector.py` [tools/video/video_selector.py:1-6](), `tools/graphics/image_selector.py` [tools/graphics/image_selector.py:1-18](), `skills/INDEX.md` [skills/INDEX.md:37-42]()

### Support Envelope
The dynamic set of active, configured, and accessible tool providers exposed by the tool registry at runtime, determining what operations a pipeline can execute.
- Sources: `tools/tool_registry.py` [], `skills/INDEX.md` [skills/INDEX.md:27-32]()

### Preferred-Provider Gap
The numerical threshold (`PREFERRED_PROVIDER_GAP`, default `0.15`) within which an explicit user-preferred provider overrides the system's top-ranked algorithm choice. If the preferred provider's score falls beyond this gap, the preference is overridden by the optimal technical provider.
- Sources: `tools/video/video_selector.py` [tools/video/video_selector.py:44-46,89-101]()

### Playbook
A style configuration manifest (`styles/*.yaml`) defining theme colors, font families, spring physics configurations, transition durations, and contrast rules that govern composition rendering.
- Sources: `remotion-composer/src/Root.tsx` [remotion-composer/src/Root.tsx:24-39]()

### Delivery Promise
A governance validation module ensuring that the final assembled media satisfies runtime duration constraints, content schemas, and structural specifications before project delivery.
- Sources: `lib/delivery_promise.py` []()

### Slideshow Risk
An automated analysis heuristic that evaluates generated or assembled visual sequences to detect static image slideshow patterns disguised as motion video.
- Sources: `lib/slideshow_risk.py` []()

### Provider Contract
The exact published API schema, parameter set, and payload expectations required by a downstream hosting provider (e.g., fal.ai, Volcengine, OpenAI) as implemented within a tool adapter.
- Sources: `docs/PROVIDERS.md` [docs/PROVIDERS.md:10-15]()

```mermaid
graph TD
    UserRequest["Agent Tool Request"] --> Selector["VideoSelector / ImageSelector"]
    Selector --> RegistryQuery["tools/tool_registry.py (Support Envelope)"]
    RegistryQuery --> Scoring["Score Providers (Capability + Cost + Key)"]
    Scoring --> GapCheck{"Preferred Provider Gap <= 0.15?"}
    GapCheck -->|Yes| Preferred["Use User Preferred Provider"]
    GapCheck -->|No| TopRanked["Use Top-Ranked Optimal Provider"]
    TopRanked --> Execution["Execute Provider Adapter Tool"]

    subsources
    Sources: tools/video/video_selector.py:44-101, tools/graphics/image_selector.py:1-18
```
Sources: `tools/video/video_selector.py` [tools/video/video_selector.py:44-101](), `tools/graphics/image_selector.py` [tools/graphics/image_selector.py:1-18]()

---

## 4. Media, Corpus & Prompting

### Clip Cache
A local Least-Recently-Used (LRU) storage directory used to cache downloaded stock footage clips, thumbnails, and generated media assets across runs, preventing redundant remote downloads.
- Sources: `.gitignore` [.gitignore:98-100](), `tools/video/video_compose.py` []()

### Corpus
An assembled collection of raw media files, downloaded stock clips, intermediate candidates, and associated embeddings compiled during documentary or montage pipeline construction.
- Sources: `README.md` [README.md:62-63](), `.gitignore` [.gitignore:31-36]()

### Candidate
An individual generated or retrieved media asset evaluated during selection stages before being approved and integrated into the final asset manifest or cut list.
- Sources: `tools/video/video_selector.py` []()

### Sample-First
An execution policy and governance rule requiring low-cost dry-runs, rapid preview generations, or low-resolution samples before committing budget to high-fidelity batch renders.
- Sources: `docs/PROVIDERS.md` [docs/PROVIDERS.md:20-25]()

### 5-Aspect Breakdown
The canonical prompt specification framework for AI video generation comprising five distinct components: Subject, Motion, Scene, Spatial, and Camera.
- Sources: `skills/creative/video-gen-prompting.md` [skills/creative/video-gen-prompting.md:104-105]()

### Ducking
An audio engineering technique that automatically attenuates (lowers) background music volume levels during speech narration segments to preserve vocal clarity.
- Sources: `tools/audio/` []()

### Loudnorm
The FFmpeg loudness normalization filter (`loudnorm`) applied during final audio mastering to ensure broadcast-compliant integrated loudness standards.
- Sources: `tools/audio/` []()

### Partner Nodes
External commercial or proprietary extension nodes within a ComfyUI local backend that require explicit authentication, partner credentials, and platform service credits.
- Sources: `docs/PROVIDERS.md` [docs/PROVIDERS.md:114-118]()

### Setup Offer
An onboarding and diagnostic pathway that automatically inspects environment variables, missing API keys, and local binaries to present structured setup suggestions.
- Sources: `README.md` [README.md:68-90](), `AGENT_GUIDE.md` [AGENT_GUIDE.md:7-13]()

### Cut Types
The defined edit decision classifications specifying transition behavior, in/out timestamps, and spatial positioning of visual segments within an edit decision list.
- Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:73-95](), `remotion-composer/src/Explainer.tsx` [remotion-composer/src/Explainer.tsx:126-134]()

---
Sources: `README.md` [README.md:62-90](), `docs/PROVIDERS.md` [docs/PROVIDERS.md:10-118](), `tools/video/video_compose.py` [tools/video/video_compose.py:7-95](), `skills/creative/video-gen-prompting.md` [skills/creative/video-gen-prompting.md:104-105]()