<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 12 HyperFrames Agent Skills · fetched 2026-11-12 -->

# HyperFrames Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- VERSIONS.md
- assets/v6/characters.png
- assets/v6/cinema-timeline.png
- assets/v6/dashboard.png
- assets/v6/director-console.png
- assets/v6/health.png
- assets/v6/story-intake.png
- assets/v6/styles.png
- assets/v6/team.png
- assets/v6/wind-comic-v6-tour.gif
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/modelscope-intro.md
- docs/modelscope-profile.md
- docs/screenshots/v12/01-my-projects-manage.png
- docs/screenshots/v12/02-my-assets-manage.png
- docs/screenshots/v12/03-api-health-model-radar.png
- docs/screenshots/v12/04-pull-sheet-replicate.png
- docs/screenshots/v12/05-pacing-hook-audit.png
- docs/screenshots/v12/06-edit-style-instruction.png
- docs/screenshots/v12/07-clip-audio-preview.png
- package.json
- scripts/capture-v12.mjs
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/video-composer.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts

</details>



The HyperFrames system in Wind Comic represents a specialized multi-agent skill architecture located in the `.agents/` directory. Unlike the primary drama pipeline, which focuses on narrative storytelling and character consistency, HyperFrames agents are designed for specific video production tasks such as high-impact marketing videos, product launches, and automated captioning systems.

This system leverages the **HybridOrchestrator** [services/hybrid-orchestrator.ts:94-94]() to coordinate specialized agents like the **Writer** [services/agents/writer-agent.ts:1-1]() and **Editor** [services/agents/editor-agent.ts:1-1]() through a skill-based plugin architecture.

### HyperFrames Concept to Code Mapping

The following diagram illustrates how natural language production requirements are translated into specific code entities and agents within the HyperFrames ecosystem.

**Production-to-Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Make a product launch video'"]
        NL2["'Add cinematic captions'"]
        NL3["'Create a faceless explainer'"]
    end

    subgraph "Code Entity Space (.agents/)"
        Skill1["product-launch-video skill"]
        Skill2["embedded-captions skill"]
        Skill3["faceless-explainer skill"]
        
        Orch["HybridOrchestrator"]
        Writer["WriterAgent"]
        Editor["EditorAgent"]
    end

    NL1 --> Skill1
    NL2 --> Skill2
    NL3 --> Skill3

    Skill1 --> Orch
    Skill2 --> Orch
    
    Orch --> Writer
    Orch --> Editor
    
    style Skill1 stroke-dasharray: 5 5
    style Skill2 stroke-dasharray: 5 5
    style Skill3 stroke-dasharray: 5 5
```
Sources: [services/hybrid-orchestrator.ts:19-20](), [package.json:36-38]()

---

### Core Skill Components

The HyperFrames system is built upon three primary pillars that distinguish it from the standard drama generation:

1.  **Specialized Identity Catalog**: A set of predefined visual identities (e.g., "Editorial", "Neon", "Glitch") that dictate the visual language of the output.
2.  **Matte-Occlusion Pipeline**: A technical rendering process that allows for complex visual layering, particularly for the embedded-captions skill.
3.  **Visual DNA Languages**: A set of "Visual DNA" definitions that ensure consistency across marketing assets, utilizing the same DNA extraction logic found in the drama pipeline [services/hybrid-orchestrator.ts:205-207]().

| Skill | Primary Agent | Key Output |
| :--- | :--- | :--- |
| **Embedded Captions** | EditorAgent | ASS/Karaoke Subtitles + Matte Renders |
| **Product Launch** | WriterAgent | Multi-scene Storyboard + Design System |
| **Faceless Explainer** | DirectorAgent | Stock-footage integration + VO |

Sources: [services/hybrid-orchestrator.ts:48-56](), [services/video-composer.ts:130-132]()

---

### Embedded Captions Skill
The Embedded Captions skill is a high-performance subtitle and visual effects engine. It moves beyond simple text overlays by utilizing a 17-identity **CATALOG** and three distinct rendering engines: Standard, Cinematic, and Theme. 

The pipeline follows a specific sequence:
1.  **HyperFrames Definition**: The AI defines the visual style.
2.  **prepare.sh**: Shell script for asset preparation.
3.  **plan.json**: The technical blueprint for the render.
4.  **FFmpeg Render**: The final composition using `fluent-ffmpeg` [services/video-composer.ts:12-13]().

For details, see [Embedded Captions Skill](#12.1).

---

### Product Launch & Marketing Skills
The Product Launch skill is optimized for commercial conversion. It follows a structured pipeline:
*   **Capture**: Initial asset ingestion.
*   **Design System**: Deriving a visual language from the product.
*   **Story Design**: Utilizing McKee-based narrative structures [services/hybrid-orchestrator.ts:23-29]() for hooks and CTAs.
*   **Finalize**: Assembly via the **VideoComposer** [services/video-composer.ts:2-3]().

This skill was used to generate the `wc-promo` video found in the `assets/promo/` directory [README.md:30-31]().

For details, see [Product Launch Video & Other Skills](#12.2).

---

### System Orchestration Flow

The HyperFrames agents operate within the `HybridOrchestrator` but bypass the standard drama "beat sheet" in favor of "production plans."

**HyperFrames Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant HO as HybridOrchestrator
    participant Skill as HyperFrames Skill
    participant VC as VideoComposer

    User->>HO: Trigger Skill (e.g. Launch Video)
    HO->>Skill: Load specialized Prompting Logic
    Skill->>HO: Return Production Plan
    HO->>HO: Execute Asset Generation (Images/Video)
    HO->>VC: Send plan.json for FFmpeg Assembly
    VC->>User: Return final.mp4
```
Sources: [services/hybrid-orchestrator.ts:70-73](), [services/video-composer.ts:145-154]()

---

### Related Pages
- [Multi-Agent Pipeline & HybridOrchestrator](#2.1) — Details on the core orchestrator that HyperFrames extends.
- [Video Composer & FFmpeg Pipeline](#6.1) — The rendering engine used by all HyperFrames skills.
- [Embedded Captions Skill](#12.1) — Deep dive into the captioning engine.
- [Product Launch Video & Other Skills](#12.2) — Deep dive into marketing-specific agents.

---

