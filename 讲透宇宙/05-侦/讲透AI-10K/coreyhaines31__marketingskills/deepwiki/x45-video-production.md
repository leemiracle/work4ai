<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Video Production · fetched 2026-11-19 -->

# Video Production

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/image/SKILL.md](skills/image/SKILL.md)
- [skills/image/references/ai-image-prompting.md](skills/image/references/ai-image-prompting.md)
- [skills/video/SKILL.md](skills/video/SKILL.md)
- [skills/video/evals/evals.json](skills/video/evals/evals.json)
- [skills/video/references/ai-video-prompting.md](skills/video/references/ai-video-prompting.md)
- [skills/video/references/code-rendered-product-films.md](skills/video/references/code-rendered-product-films.md)
- [tools/integrations/heygen.md](tools/integrations/heygen.md)
- [tools/integrations/hyperframes.md](tools/integrations/hyperframes.md)

</details>



This page documents the video skill (`video`), covering AI video generation models, AI avatars via HeyGen, programmatic video frameworks (Hyperframes and Remotion), code-rendered product films, edit-anatomy/beat-sheet decomposition workflows, and product demo recording pipelines.

Sources: [skills/video/SKILL.md:1-10]()

---

## Scope and Distinctions

*   **Video Production (`video`):** Focuses on the technical pipeline, generation workflows, programmatic rendering, and edit decomposition [skills/video/SKILL.md:3-10]().
*   **Social Content (`social`):** Focuses on video content strategy, what to post, distribution, and platform hooks [skills/video/SKILL.md:3-3]().
*   **Ad Creative (`ad-creative`):** Focuses on paid video ad specifications and bulk creative generation for performance marketing [skills/video/SKILL.md:3-3]().

Sources: [skills/video/SKILL.md:3-10]()

---

## Before Starting: Context Gathering

Every invocation of the `video` skill checks for product marketing context first. If `.agents/product-marketing.md` (or legacy variants) exists, the agent reads it before asking questions [skills/video/SKILL.md:12-15](). 

The agent gathers three core dimensions:
1.  **Video Goal:** Type (product demo, explainer, testimonial, social clip, ad, tutorial), target platform, and desired length [skills/video/SKILL.md:17-22]().
2.  **Production Approach:** Human presenter needs (AI avatar vs. voiceover vs. screen recording), existing assets, generated footage requirements, and whether the output is a one-off or a reusable template [skills/video/SKILL.md:24-28]().
3.  **Technical Context:** Tech stack, API keys, and budget constraints [skills/video/SKILL.md:30-33]().

Sources: [skills/video/SKILL.md:12-35]()

---

## Production Approaches Overview

| Approach | Best For | Primary Tools | When to Use |
|----------|----------|---------------|-------------|
| **Programmatic** | Templated, data-driven, batch video | Hyperframes, Remotion | Product updates, personalized videos, recurring content [skills/video/SKILL.md:41-43]() |
| **AI Generation** | Original footage from text/image prompts | Veo 3, Runway, Kling, Seedance, Hunyuan | B-roll, hero shots, creative visuals [skills/video/SKILL.md:41-44]() |
| **AI Avatars** | Talking-head presenter without filming | HeyGen, Synthesia | Explainers, tutorials, multilingual content [skills/video/SKILL.md:41-45]() |
| **Editing/Repurposing** | Cutting long-form into short clips | Descript, Opus Clip, CapCut | Webinar/podcast repurposing [skills/video/SKILL.md:41-46]() |

Sources: [skills/video/SKILL.md:37-47]()

---

## Programmatic Video: Hyperframes & Remotion

Build videos with code. Best for repeatable, templated, or data-driven video at scale [skills/video/SKILL.md:52-52]().

### Hyperframes (HTML/CSS/JS)
An open-source framework from HeyGen where compositions are plain HTML/CSS/JS files [tools/integrations/hyperframes.md:1-3]().
*   **CLI Commands:** `npx hyperframes init`, `npx hyperframes preview`, `npx hyperframes render -o output.mp4`, `npx hyperframes lint .` [tools/integrations/hyperframes.md:31-37]()
*   **Architecture:** The root element defines `data-composition-id`, `data-duration`, `data-width`, and `data-height`. Elements use `class="clip"` with `data-start`, `data-duration`, and `data-track-index`. Animation is driven by a paused GSAP timeline registered in `window.__timelines` [tools/integrations/hyperframes.md:41-59]().
*   **Code Rendering:** Use `@hyperframes/producer` (`createRenderJob` + `executeRenderJob`) to render from Node.js code [tools/integrations/hyperframes.md:66-73]().

### Remotion (React/TypeScript)
A framework where compositions are React components that read the current frame number using `useCurrentFrame()` [skills/video/SKILL.md:70-76]().

### Selection Criteria
*   **Hyperframes:** Best when working with agent-driven HTML/CSS templates, simple local rendering, or when avoiding a React DSL [skills/video/SKILL.md:104-107](), [evals/evals.json:76-76]().
*   **Remotion:** Best for existing React codebases requiring complex spring physics and programmatic interpolation [skills/video/SKILL.md:104-107]().

Sources: [skills/video/SKILL.md:50-108](), [tools/integrations/hyperframes.md:1-104]()

---

## Code-Rendered Product Films

The `code-rendered-product-films.md` reference details producing entire libraries of product films (landing hero, launch films, app/docs walkthroughs) entirely in code without screen recording or traditional video editors [skills/video/references/code-rendered-product-films.md:1-4]().

*   **Core Principle:** Every frame is a pure function of time `t`. Frames render in parallel via headless Chrome screenshots and `ffmpeg` encoding [skills/video/references/code-rendered-product-films.md:18-24]().
*   **Repository Structure:** Isolated private video repo with `AGENTS.md` (pipeline rules and agent mistakes), `BRIEF.md` (product truths), `engine.js`, `render.mjs`, and DOM snapshots under `kit/app/` [skills/video/references/code-rendered-product-films.md:31-45]().
*   **UI Capture:** Playwright scripts visit local seeded database states, saving rendered DOM snapshots with inlined CSS [skills/video/references/code-rendered-product-films.md:51-56]().

Sources: [skills/video/references/code-rendered-product-films.md:1-119]()

---

## AI Video Generation Models

Generate original footage from text or image prompts for B-roll and hero visuals [skills/video/SKILL.md:111-114]().

| Model | Resolution | Max Duration | Best For |
|-------|-----------|-------------|----------|
| **Veo 3** (Google) | Up to 1080p+ | Variable | Top overall quality, synced audio [skills/video/SKILL.md:119-119]() |
| **Runway Gen-4** | Up to 4K | ~10 sec/gen | Motion control, temporal consistency [skills/video/SKILL.md:120-120]() |
| **Kling 2.5/3.0** | Up to 1080p | Up to 2 min | Long-take generation, cost efficiency [skills/video/SKILL.md:121-121]() |
| **Seedance** (ByteDance) | Up to 1080p | Short clips | Fast generation, motion fidelity [skills/video/SKILL.md:122-122]() |
| **Hailuo / MiniMax** | Up to 1080p | Short clips | Character consistency across shots [skills/video/SKILL.md:123-123]() |
| **Hunyuan Video / Wan 2** | 720p–1080p | Variable | Open-source self-hosted control [skills/video/SKILL.md:125-125]() |

**Prompt Formula:** `[Subject] + [Action] + [Camera movement] + [Visual style] + [Lighting/mood] + [Technical specs]` [skills/video/references/ai-video-prompting.md:9-13]().

Sources: [skills/video/SKILL.md:111-131](), [skills/video/references/ai-video-prompting.md:1-175]()

---

## AI Avatars and HeyGen

HeyGen enables talking-head presenter generation without filming a human [tools/integrations/heygen.md:1-3]().
*   **Integration:** REST API v2 and an official hosted MCP server (`https://mcp.heygen.com/mcp`) supporting programmatic video creation, avatar selection, and status checking [tools/integrations/heygen.md:5-10](), [tools/integrations/heygen.md:20-44]().
*   **Custom Avatars:** Create a digital twin by uploading a 2–5 minute video recording [tools/integrations/heygen.md:97-101]().

Sources: [tools/integrations/heygen.md:1-126]()

---

## Edit Anatomy and Repurposing Workflows

Decomposing long-form webinars or reference videos into short social clips relies on an edit-anatomy workflow:
1.  **Extraction:** Extract transcripts and sample frames at cut points [skills/video/references/edit-anatomy.md:17-19]().
2.  **Tool Chain:** Process through Descript (cleanup) → Opus Clip (auto-extract highlights) → CapCut (captions and platform styling) [evals/evals.json:48-51]().
3.  **Guardrails:** Ensure captions are present (85% of video is viewed without sound) and adhere to original grammar rather than copying proprietary footage [evals/evals.json:48-49]().

Sources: [skills/video/evals/evals.json:1-145]()

---

## Technical Architecture Diagrams

### Video Production Pipeline Architecture
This diagram maps natural language user intents to the underlying execution code entities across programmatic, AI generation, and avatar pipelines.

```mermaid
graph TD
    User["User Intent (Natural Language)"] --> Trigger["skills/video/SKILL.md"]
    Trigger -- "Batch / Template" --> HF["tools/integrations/hyperframes.md"]
    Trigger -- "Cinematic / B-Roll" --> Gen["ai-video-prompting.md"]
    Trigger -- "Presenter / Avatar" --> HG["tools/integrations/heygen.md"]
    Trigger -- "Code Films" --> CF["code-rendered-product-films.md"]

    subgraph "Code Entity Space"
        HF --> RenderJob["@hyperframes/producer: createRenderJob() & executeRenderJob()"]
        RenderJob --> MP4["Output: .mp4 / Headless Chrome"]
        
        HG --> MCP["HeyGen Remote MCP Server"]
        MCP --> API["POST /v2/video/generate"]
        
        Gen --> PromptModel["Model Engine (Veo 3 / Runway Gen-4 / Kling)"]
        
        CF --> Playwright["Playwright DOM Snapshot Renderer"]
    end
```
**Sources:** [skills/video/SKILL.md:1-132](), [tools/integrations/hyperframes.md:66-73](), [tools/integrations/heygen.md:20-53](), [skills/video/references/code-rendered-product-films.md:31-40]()

### Programmatic Video Framework Decision Flow
This diagram illustrates how user technical stack requirements select between Hyperframes and Remotion entities.

```mermaid
graph TD
    Req["Video Production Request"] --> CheckStack["Evaluate Tech Stack & Constraints"]
    CheckStack --> HTMLChoice{"Prefers Plain HTML/CSS?"}
    
    HTMLChoice -- "Yes" --> Hyperframes["Hyperframes Engine"]
    HTMLChoice -- "No (React Shop)" --> Remotion["Remotion Engine"]

    subgraph "Code Entity Space"
        Hyperframes --> HF_Impl["npx hyperframes render -o output.mp4"]
        Remotion --> RM_Impl["import { AbsoluteFill, Sequence } from 'remotion'"]
    end

    HF_Impl --> DomRender["Headless Browser DOM Capture"]
    RM_Impl --> ReactRender["React Frame Computation Frame-by-Frame"]
```
**Sources:** [skills/video/SKILL.md:37-108](), [tools/integrations/hyperframes.md:28-37]()

---

