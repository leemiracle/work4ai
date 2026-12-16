<!-- source: DeepWiki mcp.deepwiki.com · repo chatfire-AI/huobao-drama · page 4 Drama Production Workflow · fetched 2026-11-12 -->

# Drama Production Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- frontend/app/assets/studio.css
- frontend/app/layouts/default.vue
- [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue](frontend/app/pages/drama/[id]/episode/[episodeNumber].vue)
- [frontend/app/pages/drama/[id]/index.vue](frontend/app/pages/drama/[id]/index.vue)
- frontend/app/pages/index.vue
- frontend/app/pages/settings.vue

</details>



## Purpose and Scope

This document describes the complete drama production pipeline in the Huobao Drama system, covering the multi-stage workflow from script creation to final video output. The workflow is designed as a guided, step-by-step process that enforces dependencies between stages to ensure data quality and consistency.

For detailed information about specific workflow stages, see:
- Script and entity extraction: [Stage 0: Script and Entity Extraction](#4.1)
- Image generation: [Stage 1: Image Generation](#4.2)
- Storyboard breakdown: [Stage 2: Storyboard Breakdown](#4.3)
- Professional editing: [Professional Editor](#4.4)

For user interface details, see [Episode Workflow](#5.2).

---

## Workflow Overview

The drama production workflow is implemented as a **linear pipeline** with strict ordering and dependency enforcement. Each stage must be completed before proceeding to the next, ensuring that all required assets and metadata are available for subsequent operations. The pipeline progress is tracked in the UI (e.g., `pipelineProgress/11`) [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:16]().

### Workflow Stages

| Stage | Name | Primary Function | Key Outputs |
|-------|------|-----------------|-------------|
| **0** | Script & Extraction | Create/rewrite script and extract characters/scenes via AI Agents | `script_content`, `Character[]`, `Scene[]` |
| **1** | Image Generation | Generate visual assets for all characters and scenes using AI models | `Character.image_url`, `Scene.image_url` |
| **2** | Storyboard Breakdown | AI-driven script splitting into individual shots (Storyboards) | `Storyboard[]` with shot metadata |
| **3** | Professional Editor | Detailed shot editing, video generation, and timeline assembly | Final merged video file |

**Sources:** [README.md:19-30](), [README.md:95-101](), [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:15-18]()

---

## Workflow State Machine

The following diagram shows the high-level state machine for the drama production workflow as managed by the frontend `studio` interface.

```mermaid
stateDiagram-v2
    [*] --> Stage0_Script: "Create Episode"
    
    state Stage0_Script {
        [*] --> RawContent: "Input Novel/Outline"
        RawContent --> AI_Rewrite: "script_rewriter Agent"
        AI_Rewrite --> Extraction: "extractor Agent"
        Extraction --> [*]: "Entities Ready"
    }
    
    Stage0_Script --> Stage1_Images: "Validation: Characters/Scenes Extracted"
    
    state Stage1_Images {
        [*] --> BatchGeneration: "Select Entities"
        BatchGeneration --> Polling: "ImageGeneration API"
        Polling --> AssetsReady: "Status = 'completed'"
        AssetsReady --> [*]
    }
    
    Stage1_Images --> Stage2_Storyboard: "Validation: Assets Generated"
    
    state Stage2_Storyboard {
        [*] --> TriggerSplit: "storyboard_breaker Agent"
        TriggerSplit --> PollingTask: "Task Progress Monitoring"
        PollingTask --> ShotsReady: "Storyboards Created"
        ShotsReady --> [*]
    }
    
    Stage2_Storyboard --> ProfessionalEditor: "Navigate to Editor"
    
    state ProfessionalEditor {
        [*] --> ShotEditing: "Edit Action/Dialogue"
        ShotEditing --> VideoGen: "VideoGeneration API"
        VideoGen --> Composition: "FFmpeg Single Shot"
        Composition --> FinalMerge: "Merge All Shots"
    }
    
    FinalMerge --> [*]: "Download mp4"

    note right of Stage0_Script
        Uses Mastra Agents
        script_rewriter
        extractor
    end note
```

**Sources:** [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:106-160](), [README.md:91-102](), [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:28-31]()

---

## Component Architecture

The production workflow is orchestrated through the `studio` interface. In the Nuxt3 architecture, this is primarily handled by the episode-specific route.

### Workflow Orchestration

```mermaid
graph TB
    subgraph "Frontend: Nuxt3 Pages"
        EpisodePage["episode/[episodeNumber].vue<br/>Main Production Workbench"]
        EditorPage["Professional Editor View"]
    end

    subgraph "Backend: Hono API"
        AgentSvc["Mastra AI Agents<br/>- script_rewriter<br/>- extractor<br/>- storyboard_breaker"]
        ImageSvc["Image Generation Service<br/>- Grid Image System"]
        VideoSvc["Video Generation Service<br/>- Task Polling"]
        FFmpegSvc["FFmpeg Integration<br/>- Shot Composition<br/>- Video Merging"]
    end

    subgraph "Storage & Data"
        SQLite["SQLite (Better-SQLite3)<br/>Drama, Episode, Storyboard tables"]
        LocalStorage["Local Storage<br/>Current Stage State"]
    end

    EpisodePage --> AgentSvc
    EpisodePage --> ImageSvc
    EpisodePage --> VideoSvc
    EditorPage --> VideoSvc
    EditorPage --> FFmpegSvc
    
    AgentSvc --> SQLite
    ImageSvc --> SQLite
    VideoSvc --> SQLite
    
    EpisodePage -.-> LocalStorage
```

**Sources:** [README.md:33-39](), [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:3-34](), [README.md:91-102]()

---

## Stage Validation and Transitions

Transitions between stages are guided by the sidebar navigation in the workbench [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:38-62](). The system uses a `pipelineProgress` counter (out of 11 steps) to track completion [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:69]().

### Production Pipeline Steps

| Step | UI Section | Key Action | Code Entity |
| :--- | :--- | :--- | :--- |
| 1-2 | Script | Rewrite novel to script | `script_rewriter` Agent |
| 3-4 | Extraction | Extract characters & scenes | `extractor` Agent |
| 5-7 | Visuals | Generate character/scene images | `ImageGenerationService` |
| 8-9 | Storyboard | Split script into shots | `storyboard_breaker` Agent |
| 10-11 | Production | Generate video & merge | `VideoGenerationService` / `FFmpeg` |

**Sources:** [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:40-61](), [README.md:91-102](), [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:69]()

---

## State Persistence and Recovery

The workflow implements persistence to ensure that production data is not lost during long-running AI tasks.

1.  **Server-Side Persistence**: All entities (Characters, Scenes, Storyboards) are saved to the SQLite database via Drizzle ORM immediately upon extraction or generation [README.md:35-37]().
2.  **Frontend State**: The current active sub-step and panel are tracked in the `episode/[episodeNumber].vue` component state [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:49-51]().
3.  **Task Polling**: Asynchronous tasks like video generation use a polling mechanism to update the UI when background processes complete [README.md:89]().

**Sources:** [README.md:33-39](), [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:84-88]()

---

## AI Agent Integration

The workflow relies on specialized Mastra Agents defined in the `skills/` directory. These agents are invoked at specific points in the production pipeline.

| Agent | Workflow Integration | Trigger Point |
| :--- | :--- | :--- |
| `script_rewriter` | Stage 0 | "AI 改写" button in Script panel |
| `extractor` | Stage 0 | "智能提取" button after script finalization |
| `storyboard_breaker` | Stage 2 | "自动拆解分镜" in Storyboard panel |
| `voice_assigner` | Stage 0/1 | Automatic assignment during character extraction |
| `grid_prompt_generator` | Stage 1 | Used during batch image generation for consistency |

**Sources:** [README.md:91-102](), [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue:132-148]()

---

## Related Documentation

- [Stage 0: Script and Entity Extraction](#4.1) — Detailed guide on AI rewriting and entity extraction.
- [Stage 1: Image Generation](#4.2) — Documenting the visual asset creation process.
- [Stage 2: Storyboard Breakdown](#4.3) — Technical details on the `storyboard_breaker` agent.
- [Professional Editor](#4.4) — Comprehensive guide to the final video assembly interface.

---

