<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · extra page Talking-Head, Screen-Demo & Character Animation Pipelines · fetched 2026-11-19 -->

# Talking-Head, Screen-Demo & Character Animation Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [lib/verify_scene_pacing.py](lib/verify_scene_pacing.py)
- [pipeline_defs/character-animation.yaml](pipeline_defs/character-animation.yaml)
- [pipeline_defs/screen-demo.yaml](pipeline_defs/screen-demo.yaml)
- [pipeline_defs/talking-head.yaml](pipeline_defs/talking-head.yaml)
- [remotion-composer/src/components/ProviderChip.tsx](remotion-composer/src/components/ProviderChip.tsx)
- [remotion-composer/src/components/TerminalScene.tsx](remotion-composer/src/components/TerminalScene.tsx)
- [schemas/artifacts/decision_log.schema.json](schemas/artifacts/decision_log.schema.json)
- [schemas/artifacts/final_review.schema.json](schemas/artifacts/final_review.schema.json)
- [scripts/scaffold_atelier_project.py](scripts/scaffold_atelier_project.py)
- [skills/pipelines/character-animation/asset-director.md](skills/pipelines/character-animation/asset-director.md)
- [skills/pipelines/character-animation/proposal-director.md](skills/pipelines/character-animation/proposal-director.md)
- [skills/pipelines/character-animation/publish-director.md](skills/pipelines/character-animation/publish-director.md)
- [skills/pipelines/character-animation/scene-director.md](skills/pipelines/character-animation/scene-director.md)
- [skills/pipelines/character-animation/script-director.md](skills/pipelines/character-animation/script-director.md)
- [skills/pipelines/screen-demo/asset-director.md](skills/pipelines/screen-demo/asset-director.md)
- [skills/pipelines/talking-head/asset-director.md](skills/pipelines/talking-head/asset-director.md)
- [skills/pipelines/talking-head/compose-director.md](skills/pipelines/talking-head/compose-director.md)
- [skills/pipelines/talking-head/edit-director.md](skills/pipelines/talking-head/edit-director.md)
- [skills/pipelines/talking-head/scene-director.md](skills/pipelines/talking-head/scene-director.md)
- [tests/contracts/test_character_animation_pipeline.py](tests/contracts/test_character_animation_pipeline.py)
- [tests/contracts/test_skill_execute_examples.py](tests/contracts/test_skill_execute_examples.py)
- [tests/lib/test_decision_log_approval_policy.py](tests/lib/test_decision_log_approval_policy.py)
- [tests/lib/test_terminal_frame_pacing.py](tests/lib/test_terminal_frame_pacing.py)
- [tools/analysis/face_tracker.py](tools/analysis/face_tracker.py)
- [tools/analysis/video_analyzer.py](tools/analysis/video_analyzer.py)
- [tools/analysis/visual_qa.py](tools/analysis/visual_qa.py)
- [tools/character/character_animation.py](tools/character/character_animation.py)

</details>



This page details the implementation, data flow, and orchestration patterns for three specialized OpenMontage production pipelines: **Talking-Head**, **Screen-Demo**, and **Character Animation**. These pipelines bridge natural language agent skills with deterministic Python tool execution contracts, validation schemas, and Remotion/FFmpeg render runtimes.

---

## 1. Talking-Head Pipeline: Asset & Compose Directors

The talking-head pipeline transforms raw speaker footage into a polished video by applying enhancement chains, extracting transcripts, generating subtitles, and overlaying rich visual components (charts, stats, callouts) while respecting speaker safe zones.

### Asset and Compose Stage Orchestration

The asset director (`skills/pipelines/talking-head/asset-director.md`) and compose director (`skills/pipelines/talking-head/compose-director.md`) manage asset generation and final rendering. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        AD["AssetDirector Skill"] -->|produces| AM["Asset Manifest"]
        CD["ComposeDirector Skill"] -->|reads| AM
    end

    subgraph "Code Entity Space"
        AM -->|validated by| VAM["schemas/artifacts/asset_manifest.schema.json"]
        CD -->|invokes| VC["tools.video.video_compose:VideoCompose"]
        CD -->|invokes| AMX["tools.audio.audio_mixer:AudioMixer"]
        CD -->|invokes| SC["tools.audio.silence_cutter:SilenceCutter"]
        VC -->|renders via| RC["remotion-composer/src/Explainer.tsx"]
    end

    style AD fill:none,stroke:#000,stroke-width:1px
    style CD fill:none,stroke:#000,stroke-width:1px
    style VC fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Talking-Head Asset and Compose Pipeline Architecture bridging natural language skills to Python tools and Remotion render targets.*

**Sources:** `skills/pipelines/talking-head/asset-director.md:1-164]`, `skills/pipelines/talking-head/compose-director.md:1-158]`

### Enhancement Chain and Overlays
The compose director enforces a strict enhancement sequence:
1. **Silence Detection**: Runs `silence_cutter` in mark mode (`skills/pipelines/talking-head/compose-director.md:30-38`) to identify dead spots > 0.5s.
2. **Face & Eye Enhancement**: Applies standard enhancement presets and subtle eye brightening (`skills/pipelines/talking-head/compose-director.md:69-83`).
3. **Auto-Reframe**: Centers the speaker using `auto_reframe` for portrait/landscape targets (`skills/pipelines/talking-head/compose-director.md:111-121`).
4. **Remotion Captions**: Word-by-word karaoke captions (`skills/pipelines/talking-head/compose-director.md:156-158`) mapped via `remotion_caption_burn`.

Overlays (stat cards, comparisons, KPI grids) are planned by the scene director (`skills/pipelines/talking-head/scene-director.md:65-82`) and mapped to Remotion components with precise dimension checks (e.g., `comparison` requires 900px+ width, falling back to sequential `stat_card` elements in 720px portrait mode).

**Sources:** `skills/pipelines/talking-head/compose-director.md:1-158]`, `skills/pipelines/talking-head/scene-director.md:1-127]`

---

## 2. Screen-Demo Pipeline & Frame-Accurate Pacing

The screen-demo pipeline (`pipeline_defs/screen-demo.yaml`) supports two production modes: **Real Capture** (OS screen recordings via `screen_recorder`) and **Synthetic Terminal** (`TerminalScene` Remotion animations driven by text scripts).

### Frame-Accurate Pacing Verification

For synthetic terminal demos, OpenMontage ensures narration cues align precisely with visible keystrokes and outputs using `lib/verify_scene_pacing.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SD["ScreenDemo Executive Producer"] -->|defines| TS["Terminal Steps List"]
        NC["Narration Cues"] -->|timestamps| AL["Alignment Validator"]
    end

    subgraph "Code Entity Space"
        TS -->|parsed by| SDUR["lib/verify_scene_pacing:step_duration"]
        SDUR -->|simulates frame math| TRACE["lib/verify_scene_pacing:trace"]
        TRACE -->|compares with| ALC["lib/verify_scene_pacing:assert_alignment"]
        ALC -->|raises error on mismatch| ERR["AssertionError"]
    end

    style SD fill:none,stroke:#000,stroke-width:1px
    style TRACE fill:none,stroke:#000,stroke-width:1px
    style ALC fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Screen-Demo Pacing Verification Architecture mapping script execution steps to frame-accurate timing.*

The core step duration and alignment calculation functions are defined in `lib/verify_scene_pacing.py`:
- `step_duration(step, fps)` computes frame-accurate durations for `cmd`, `out`, `pause`, and non-blocking `pill` overlays [lib/verify_scene_pacing.py:33-54] using UTF-16 code unit lengths for JavaScript text typing simulation.
- `assert_alignment(...)` validates that every narration cue has a visual landmark within a specified `tolerance` (default 1.0s) and checks for step overflow/underfill [lib/verify_scene_pacing.py:87-136].

**Sources:** `pipeline_defs/screen-demo.yaml:1-204]`, `lib/verify_scene_pacing.py:1-139]`

---

## 3. Character Animation Rigging, Pose & QA Pipeline

The local character animation pipeline (`pipeline_defs/character-animation.yaml`) utilizes deterministic Python contract tools in `tools/character/character_animation.py` to generate structured specs, SVG rigs, pose libraries, and action timelines.

### Character Animation Tooling Architecture

```mermaid
graph TD
    subgraph "Pipeline Manifest & Skills"
        MANIFEST["pipeline_defs/character-animation.yaml"] -->|orchestrates| PROPO["skills/pipelines/character-animation/proposal-director.md"]
    end

    subgraph "Character Contract Tools"
        CSG["tools.character.character_animation:CharacterSpecGenerator"] -->|produces| CD["character_design"]
        SRB["tools.character.character_animation:SvgRigBuilder"] -->|produces| RP["rig_plan"]
        PLB["tools.character.character_animation:PoseLibraryBuilder"] -->|produces| PL["pose_library"]
        ATC["tools.character.character_animation:ActionTimelineCompiler"] -->|produces| AT["action_timeline"]
        CRR["tools.character.character_animation:CharacterRigRenderer"] -->|renders preview| PREV["HTML/MP4 Preview"]
        CAR["tools.character.character_animation:CharacterAnimationReviewer"] -->|validates| QA["character_qa_report"]
    end

    CD --> SRB
    RP --> PLB
    PL --> ATC
    AT --> CRR
    CRR --> CAR

    style CSG fill:none,stroke:#000,stroke-width:1px
    style SRB fill:none,stroke:#000,stroke-width:1px
    style CAR fill:none,stroke:#000,stroke-width:1px
```
*Diagram 3: Character Animation tool execution pipeline from spec generation to QA reporting.*

### Key Classes and Artifacts
- `CharacterSpecGenerator`: Converts raw descriptions into structured `character_design` JSON artifacts [tools/character/character_animation.py:110-176].
- `SvgRigBuilder`: Constructs anatomical rig nodes (head, torso, limbs) in structured JSON [tools/character/character_animation.py:180-250].
- `PoseLibraryBuilder`: Compiles static emotional and action poses into a reuse library [tools/character/character_animation.py:255-320].
- `ActionTimelineCompiler`: Maps scene plan character actions to deterministic frame timelines [tools/character/character_animation.py:325-410].
- `CharacterAnimationReviewer`: Executes automated checks on output validity, returning a `character_qa_report` with status and issue logs [tests/contracts/test_character_animation_pipeline.py:174-198].

**Sources:** `tools/character/character_animation.py:1-410]`, `tests/contracts/test_character_animation_pipeline.py:1-198]`, `pipeline_defs/character-animation.yaml:1-60]`

---

## 4. Scaffolding Scripts & Atelier Bespoke Runtimes

When templated components are insufficient, agents scaffold project-local bespoke (atelier) Remotion compositions using `scripts/scaffold_atelier_project.py`.

### Scaffolding Layout and Engine Plumbing
The scaffolding script sets up project directories without injecting creative content, forcing agents to author scenes from scratch per `skills/meta/bespoke-composition.md`:
- `index.tsx`: Registers root component [scripts/scaffold_atelier_project.py:66-71].
- `Root.tsx`: Configures single composition and metadata calculation [scripts/scaffold_atelier_project.py:74-90].
- `Composition.tsx`: Provides a blank scene with strict isolation rules preventing imports from the global stock registry [scripts/scaffold_atelier_project.py:93-131].
- `art-direction.md`: Acts as a divergence engine enforcing a unique palette, type personality, motion character, and signature device before coding [scripts/scaffold_atelier_project.py:134-169].

**Sources:** `scripts/scaffold_atelier_project.py:1-180]`

---

