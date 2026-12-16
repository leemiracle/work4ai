<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · extra page Explainer & Animation Pipelines · fetched 2026-11-19 -->

# Explainer & Animation Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/grok-media/SKILL.md](.agents/skills/grok-media/SKILL.md)
- [pipeline_defs/animated-explainer.yaml](pipeline_defs/animated-explainer.yaml)
- [pipeline_defs/animation.yaml](pipeline_defs/animation.yaml)
- [schemas/artifacts/asset_manifest.schema.json](schemas/artifacts/asset_manifest.schema.json)
- [schemas/artifacts/script.schema.json](schemas/artifacts/script.schema.json)
- [skills/core/remotion.md](skills/core/remotion.md)
- [skills/creative/image-provider-usage.md](skills/creative/image-provider-usage.md)
- [skills/creative/prompting/grok-prompting.md](skills/creative/prompting/grok-prompting.md)
- [skills/meta/onboarding.md](skills/meta/onboarding.md)
- [skills/meta/video-reference-analyst.md](skills/meta/video-reference-analyst.md)
- [skills/pipelines/animation/asset-director.md](skills/pipelines/animation/asset-director.md)
- [skills/pipelines/animation/compose-director.md](skills/pipelines/animation/compose-director.md)
- [skills/pipelines/animation/scene-director.md](skills/pipelines/animation/scene-director.md)
- [skills/pipelines/animation/script-director.md](skills/pipelines/animation/script-director.md)
- [skills/pipelines/cinematic/scene-director.md](skills/pipelines/cinematic/scene-director.md)
- [skills/pipelines/explainer/asset-director.md](skills/pipelines/explainer/asset-director.md)
- [skills/pipelines/explainer/compose-director.md](skills/pipelines/explainer/compose-director.md)
- [skills/pipelines/explainer/publish-director.md](skills/pipelines/explainer/publish-director.md)
- [skills/pipelines/explainer/scene-director.md](skills/pipelines/explainer/scene-director.md)
- [skills/pipelines/explainer/script-director.md](skills/pipelines/explainer/script-director.md)
- [tools/graphics/recraft_image.py](tools/graphics/recraft_image.py)

</details>



## Purpose & Scope

This leaf page details the implementation, state transitions, and director execution patterns for the two primary programmatic video generation pipelines in OpenMontage: the animation-first pipeline (`pipeline_defs/animation.yaml`) and the AI-generated explainer pipeline (`pipeline_defs/animated-explainer.yaml`). These pipelines orchestrate a structured, research-first pre-production and production workflow managed by autonomous agent skills, governed by explicit token/cost budgets, and rendered via deterministic runtimes like Remotion and HyperFrames.

Sources: `[pipeline_defs/animation.yaml:1-62]`, `[pipeline_defs/animated-explainer.yaml:1-61]`

---

## Pipeline Manifest Comparison

Both pipelines operate under an executive-producer orchestration mode (`orchestration.mode: "executive-producer"`) but target distinct aesthetic and technical capabilities.

| Feature | Animation Pipeline (`animation.yaml`) | Animated Explainer Pipeline (`animated-explainer.yaml`) |
| :--- | :--- | :--- |
| **Primary Category** | `animation` | `generated` |
| **Stability** | `production` | `production` |
| **Default Budget** | `$2.00` USD (`[pipeline_defs/animation.yaml:48]()`) | `$2.00` USD (`[pipeline_defs/animated-explainer.yaml:48]()`) |
| **Max Wall Time** | 15 minutes (`[pipeline_defs/animation.yaml:51]()`) | 20 minutes (`[pipeline_defs/animated-explainer.yaml:51]()`) |
| **Recommended Playbooks** | `flat-motion-graphics`, `anime-ghibli` (`[pipeline_defs/animation.yaml:53-56]`) | `clean-professional`, `flat-motion-graphics` (`[pipeline_defs/animated-explainer.yaml:53-56]`) |
| **Required Skills Prefix** | `pipelines/animation/*` (`[pipeline_defs/animation.yaml:30-44]`) | `pipelines/explainer/*` (`[pipeline_defs/animated-explainer.yaml:29-44]`) |

Sources: `[pipeline_defs/animation.yaml:1-61]`, `[pipeline_defs/animated-explainer.yaml:1-60]`

---

## Stage State Machine & Director Architecture

Both pipelines follow a strict sequential gate progression moving from raw idea or reference video to final packaged export.

```mermaid
graph TD
    subgraph "Pre-Production"
        A["Research Stage\n(research-director)"] --> B["Proposal Stage\n(proposal-director)"]
        B --> C["Sample Sub-Stage\n(optional preview)"]
    end
    subgraph "Production"
        C --> D["Script Stage\n(script-director)"]
        D --> E["Scene Plan Stage\n(scene-director)"]
        E --> F["Asset Generation\n(asset-director)"]
        F --> G["Compose Stage\n(compose-director)"]
    end
    subgraph "Post-Production"
        G --> H["Publish Stage\n(publish-director)"]
    end

    classDef stage fill:#f9f,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G,H stage;
```
Sources: `[pipeline_defs/animation.yaml:62-179]`, `[pipeline_defs/animated-explainer.yaml:61-195]`

### 1. Research Stage
* **Director Skill**: `pipelines/animation/research-director` or `pipelines/explainer/research-director`.
* **Artifact Produced**: `research_brief` containing sourced data points, audience questions, and competing content landscape (`[pipeline_defs/animation.yaml:65-82]`).
* **Execution**: Maps the topic landscape, cites at least 5 URLs, and discovers 3 distinct creative angles.

Sources: `[pipeline_defs/animation.yaml:65-82]`, `[pipeline_defs/animated-explainer.yaml:64-81]`

### 2. Proposal Stage & Sample Sub-Stage
* **Director Skill**: `proposal-director`.
* **Artifact Produced**: `proposal_packet` and `decision_log` (`[pipeline_defs/animation.yaml:83-110]`).
* **Human Gate**: Checkpoint required (`checkpoint_required: true`). Must receive `approved` status before assets are generated.
* **Sub-Stage**: A `sample` sub-stage runs a 10-15 second preview generation (`[pipeline_defs/animation.yaml:110-120]`) if reference video analysis briefs are detected.

Sources: `[pipeline_defs/animation.yaml:83-120]`, `[pipeline_defs/animated-explainer.yaml:82-115]`

### 3. Script Stage
* **Director Skill**: `script-director`.
* **Artifact Produced**: `script` artifact with timestamped sections and enhancement cues (`[pipeline_defs/animation.yaml:123-148]`).
* **Governance**: Total word count is constrained to $\pm 10\%$ of the target duration set in the selected concept (`[pipeline_defs/animation.yaml:142]`).

Sources: `[pipeline_defs/animation.yaml:123-148]`, `[pipeline_defs/animated-explainer.yaml:118-139]`

### 4. Scene Plan Stage
* **Director Skill**: `scene-director`.
* **Artifact Produced**: `scene_plan` containing visual moments, frame timing, transition logic, and tool bindings (`[pipeline_defs/animation.yaml:149-168]`).
* **Canonical Checklist**: Enforces the 5-aspect structured breakdown (**Subject**, **Subject Motion**, **Scene**, **Spatial Framing**, **Camera**), explicitly marking non-applicable dimensions (`[skills/pipelines/animation/scene-director.md:85-95]()`). Overlays (titles, lower-thirds, HUD elements) are cleanly separated under `overlays: []` (`[skills/pipelines/animation/scene-director.md:97]()`).

Sources: `[pipeline_defs/animation.yaml:149-168]`, `[skills/pipelines/animation/scene-director.md:1-122]`

### 5. Asset Generation Stage
* **Director Skill**: `asset-director`.
* **Artifact Produced**: `asset_manifest`.
* **Execution Contract**: Assets are generated using selector abstractions (`tts_selector`, `image_selector`, `video_selector`, `diagram_gen`, `code_snippet`, `music_gen`) (`[skills/pipelines/explainer/asset-director.md:34]`).
* **Sample Preview Guard**: Prevents wasted batch generation costs by producing isolated TTS, image, or music samples first and requiring confirmation (`[skills/pipelines/explainer/asset-director.md:69-82]`).

Sources: `[skills/pipelines/explainer/asset-director.md:1-120]`, `[skills/pipelines/animation/asset-director.md:1-131]`

### 6. Compose Stage
* **Director Skill**: `compose-director`.
* **Artifact Produced**: `render_report`.
* **Runtime Routing**: Reads `edit_decisions.render_runtime` locked during the proposal stage (`[skills/pipelines/animation/compose-director.md:7-18]()`). Defaults to `remotion`, which maps cuts to React components in `remotion-composer/` (`[skills/core/remotion.md:18-21]()`).
* **Staging Requirement**: Generated assets must be staged into `remotion-composer/public/<project-name>/` so they resolve via `staticFile()` (`[skills/pipelines/animation/compose-director.md:37-47]()`).

Sources: `[skills/core/remotion.md:1-109]`, `[skills/pipelines/animation/compose-director.md:1-141]`

### 7. Publish Stage
* **Director Skill**: `publish-director`.
* **Artifact Produced**: `publish_log`.
* **Execution**: Assembles platform-optimized SEO metadata, timestamps, thumbnail concepts, and calls the local `export_bundle` tool to structure final outputs under `exports/<project_name>/` (`[skills/pipelines/explainer/publish-director.md:88-110]()`).

Sources: `[skills/pipelines/explainer/publish-director.md:1-174]`

---

## Natural Language Space to Code Entity Space Bridge

The following diagrams map abstract stage director skills and agent instructions to their underlying concrete Python classes, tool selectors, and composition targets in the codebase.

### Diagram 1: Director to Tool Execution Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Research Stage\n(research-director)"]
        NL2["Asset Generation\n(asset-director)"]
        NL3["Composition\n(compose-director)"]
    end

    subgraph "CodeEntitySpace"
        CE1["tools/analysis/transcript_fetcher.py\n(TranscriptFetcher)"]
        CE2["tools/selectors/image_selector.py\n(ImageSelector)"]
        CE3["tools/selectors/tts_selector.py\n(TTSSelector)"]
        CE4["tools/composition/video_compose.py\n(VideoCompose)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE3
    NL3 --> CE4

    classDef natural fill:#eee,stroke:#333,stroke-width:1px;
    classDef code fill:#f5f5f5,stroke:#333,stroke-dasharray: 5 5;
    class NL1,NL2,NL3 natural;
    class CE1,CE2,CE3,CE4 code;
```
Sources: `[skills/pipelines/animation/asset-director.md:34]`, `[skills/pipelines/explainer/compose-director.md:28]`

### Diagram 2: Asset Selector Routing Architecture

```mermaid
graph TD
    subgraph "AgentInstructionSpace"
        AS["asset-director.md\n(Prompt & Policy)"]
    end

    subgraph "SelectorRouterSpace"
        SR["tools/selectors/image_selector.py\n(ImageSelector)"]
    end

    subgraph "ConcreteProviderSpace"
        P1["tools/graphics/flux_image.py\n(FluxImage)"]
        P2["tools/graphics/recraft_image.py\n(RecraftImage)"]
        P3["tools/stock/pexels_image.py\n(PexelsImage)"]
    end

    AS --> SR
    SR --> P1
    SR --> P2
    SR --> P3

    classDef inst fill:#fff,stroke:#333;
    classDef sel fill:#eee,stroke:#333;
    classDef prov fill:#f9f9f9,stroke:#333;
    class AS inst;
    class SR sel;
    class P1,P2,P3 prov;
```
Sources: `[skills/creative/image-provider-usage.md:26-31]`, `[tools/graphics/recraft_image.py:1]`

---

