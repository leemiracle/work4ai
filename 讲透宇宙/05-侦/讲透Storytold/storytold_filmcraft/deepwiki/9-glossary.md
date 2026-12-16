<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [crates/codecs/src/gop.rs](crates/codecs/src/gop.rs)
- [crates/codecs/tests/pool_bitexact.rs](crates/codecs/tests/pool_bitexact.rs)
- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/media_pool.rs](crates/engine/src/media_pool.rs)
- [crates/engine/src/perf.rs](crates/engine/src/perf.rs)
- [crates/engine/src/previews.rs](crates/engine/src/previews.rs)
- [crates/engine/src/proxies_tests.rs](crates/engine/src/proxies_tests.rs)
- [crates/engine/src/sequence_inspect_tests.rs](crates/engine/src/sequence_inspect_tests.rs)
- [crates/engine/src/timeline_move_tests.rs](crates/engine/src/timeline_move_tests.rs)
- [crates/export/Cargo.toml](crates/export/Cargo.toml)
- [crates/export/src/determinism_tests.rs](crates/export/src/determinism_tests.rs)
- [crates/export/src/job.rs](crates/export/src/job.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/presets.rs](crates/export/src/presets.rs)
- [crates/export/src/tests.rs](crates/export/src/tests.rs)
- [crates/frame/src/lib.rs](crates/frame/src/lib.rs)
- [crates/frame/src/pool.rs](crates/frame/src/pool.rs)
- [crates/media/src/reader.rs](crates/media/src/reader.rs)
- [crates/platform/src/videotoolbox.rs](crates/platform/src/videotoolbox.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)
- [crates/text/build.rs](crates/text/build.rs)
- [crates/text/src/layout.rs](crates/text/src/layout.rs)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/performance.md](docs/performance.md)
- [docs/testing.md](docs/testing.md)

</details>



This page defines FilmCraft-specific technical terms, architectural concepts, data structures, and testing methodologies used across the codebase. It serves as a definitive reference for developers and automated agents navigating the repository.

---

## 1. Architectural & Core Engine Terms

* **Clean-room**: A software engineering approach where containers, demuxers, and decoders are implemented entirely from public specifications and standards (such as ISO/IEC, SMPTE, RFC) without copying any proprietary source code [README.md:14-18] [AGENTS.md:1-4].
* **Layers**: The strict hierarchical Cargo workspace architecture (`L0` to `L6`) enforced by automated build tooling (`cargo xtask layers`) to prevent circular or upward dependency violations [docs/architecture.md:21-31].
* **Session**: The central headless engine facade (`Session`) managing project state, command execution dispatch via [`Session::execute`]([crates/engine/src/lib.rs:3-9]()), and undo/redo journaling stacks.
* **CommandSpec**: A metadata and implementation record [`CommandSpec`]([crates/engine/src/commands.rs:23-36]()) describing a user-visible or agent-driven command (including its stable ID, menu path, keyboard shortcut, parameter schema, enablement predicate, and execution closure).
* **Targeting**: The track selection and patching mechanism governing where edit operations (such as inserts and overwrites) place source clips relative to active source tracks ([crates/engine/src/commands.rs:131]()).
* **Sync Lock**: A timeline synchronization constraint that ensures connected tracks maintain relative time alignment, cascading trim or insert shifts to avoid slipping audio out of sync with video ([crates/engine/src/sync.rs]()).

```mermaid
graph TD
    UserAction["User Action or MCP Call"] --> SessionExec["Session::execute"]
    SessionExec --> CmdRegistry["commands::find(id)"]
    CmdRegistry --> CmdSpecStruct["CommandSpec"]
    CmdSpecStruct --> EnabledPred["enabled(Session)"]
    EnabledPred --> RunHandler["run(Session, Value)"]
    RunHandler --> ProjectArc["Arc<Project> Copy-on-Write"]
```
*Sources: [docs/architecture.md:21-31](), [crates/engine/src/lib.rs:3-9](), [crates/engine/src/commands.rs:23-36]()*

---

## 2. Editing & Timeline Concepts

* **EditorState**: The runtime UI/session editing state tracking current tool selections, active workspace, sequence views, playhead position, and panel configurations ([docs/control-protocol.md:20]()).
* **Split Edit**: An edit where the audio and video edit points of a clip occur at different times (commonly known as a J-cut or L-cut), managed through sequence trimming logic ([crates/engine/src/trim.rs]()).
* **Segment**: A discrete contiguous block or item on a sequence timeline track representing media, transitions, or titles ([crates/project/]()).
* **Automation id**: A stable string identifier assigned to UI interactive widgets and timeline elements (`timeline.clip.<id>`, `tools.Razor`, `project.item.<id>`) enabling headless control and automated testing ([docs/control-protocol.md:45]()).

```mermaid
graph TD
    EditorStateObj["EditorState"] --> ActiveSeq["Active Sequence"]
    ActiveSeq --> TimelineTracks["Track Collection"]
    TimelineTracks --> TrackItems["TrackItem / Segment"]
    TrackItems --> SplitEditRules["Trim & Split Edit Logic"]
```
*Sources: [docs/control-protocol.md:20](), [crates/engine/src/trim.rs]()*, [crates/project/]()

---

## 3. Media, Codecs & Pipeline Terms

* **GOP (Group of Pictures)**: A structure of encoded video frames containing intra-coded frames (I-frames) and predictive frames (P/B-frames), managed via GOP-aware random access and decoding caches ([crates/codecs/src/gop.rs:1-6]()).
* **Draft mode**: A reduced-resolution playback and decoding mode that bypasses full-fidelity transform or filtering passes to maintain real-time performance on constrained hardware ([crates/codecs/src/gop.rs:37-38]()).
* **Proxy**: Low-resolution, lightweight mezzanine media files linked to high-resolution master assets for high-performance editing workflows ([crates/engine/src/proxies.rs]()).
* **MediaIdentity**: Fingerprint-based metadata and content hashes used for relinking offline media sources and tracking source assets ([crates/engine/src/relink.rs](), [crates/engine/src/media_pool.rs]()).
* **Interleave**: The systematic ordering and combining of audio PCM samples and video compressed frames into container multiplexer streams ([crates/export/src/pipeline.rs]()).
* **PreviewStore**: The render cache manager responsible for storing pre-rendered sequence segments to accelerate playback ([crates/engine/src/previews.rs]()).
* **Need/BarState (Render Bars)**: The status indicators displayed along the timeline ruler (green, yellow, or red render bars) indicating whether a sequence region is fully rendered, partially cached, or needs re-evaluation ([crates/render/src/preview.rs]()).
* **FrameKey**: A unique cache key identifier assigned to decoded video frames to manage frame pools and lookup tables during timeline playback and frame server operations ([crates/ui-egui/src/]()).

```mermaid
graph TD
    MediaSrc["MediaSource Trait"] --> GopCacheModule["GopCache"]
    GopCacheModule --> VidDecoder["VideoDecoder Trait"]
    VidDecoder --> FramePoolMgr["filmcraft_frame::pool"]
    FramePoolMgr --> PrevStore["PreviewStore / Render Bars"]
    PrevStore --> Compositor["render::compositor"]
```
*Sources: [crates/codecs/src/gop.rs:1-38](), [crates/engine/src/previews.rs](), [crates/render/src/preview.rs]()*, [crates/frame/src/pool.rs]()

---

## 4. Color, Rendering & Audio Terms

* **LUT (Look-Up Table)**: A mathematical transformation array applied to pixel color values for color grading, emulation of film stocks, or technical color space conversions ([crates/color/]()).
* **VUI color**: Video Usability Information color metadata (transfer characteristics, matrix coefficients, color primaries) parsed from bitstreams and encapsulated in `ColorInfo` ([crates/codecs/src/gop.rs:14]()).
* **Essential Sound**: Audio property mapping and classification panel system (Dialogue, Music, SFX, Ambient) used for automated loudness adjustments and mixing presets ([crates/engine/src/essential_sound.rs]()).
* **Mixer Strip**: Channel strip representation in the audio mixer managing volume, panning, mute/solo states, inserts, sends, and automation lanes ([crates/engine/src/mixer.rs]()).

```mermaid
graph TD
    ColorMeta["VUI ColorInfo"] --> ColorPipeline["filmcraft_color"]
    ColorPipeline --> LUTApply["LUT Transformation"]
    AudioStream["Audio Track Data"] --> EssentialSoundMap["Essential Sound Classification"]
    EssentialSoundMap --> MixerStripEntity["Mixer Strip & Automation Lanes"]
```
*Sources: [crates/color/](), [crates/codecs/src/gop.rs:14](), [crates/engine/src/essential_sound.rs](), [crates/engine/src/mixer.rs]()

---

## 5. Quality, Testing & Verification Terms

* **Oracle test**: Comparative validation tests that run FilmCraft decoders or export pipelines against external reference tools (such as `ffmpeg` and `ffprobe`) to ensure bit-exact correctness ([docs/testing.md:14-23]()).
* **Golden test**: Automated visual regression tests that compare CPU or GPU compositor outputs against committed baseline PNG master images to detect rendering discrepancies ([crates/golden/tests/golden.rs](), [docs/testing.md:23]()).

```mermaid
graph TD
    TestInput["Synthetic / Real Fixture"] --> OracleCompare["Oracle Test vs ffmpeg"]
    TestInput --> GoldenCompare["Golden Test vs Committed PNG"]
    OracleCompare --> PassFail1["Assertion Pass/Fail"]
    GoldenCompare --> PassFail2["Pixel Delta Pass/Fail"]
```
*Sources: [docs/testing.md:14-23](), [crates/golden/tests/golden.rs]()*