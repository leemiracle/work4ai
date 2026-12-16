<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · page 3 AI Generation Subsystems · fetched 2026-11-12 -->

# AI Generation Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- controllers/video.py
- prompts/storyboard.py
- schemas/scene.py
- schemas/video.py
- services/extraction/extractor.py
- services/extraction/handler.py
- services/llm/json_output.py
- services/reference/handler.py
- services/storyboard/generator.py
- services/storyboard/handler.py
- services/video/merge.py
- test/test_controllers/test_novel_controller.py
- test/test_controllers/test_video_controller.py
- test/test_services/test_extraction_handler.py
- test/test_services/test_json_output.py
- test/test_services/test_storyboard_prompts.py
- test/test_services/test_video_media_resolve.py
- test/test_services/test_video_merge.py

</details>



This page provides a high-level overview of the AI-powered subsystems within NovelVids, which are responsible for transforming novel text into short-drama videos. Each subsystem represents a distinct stage in the content creation pipeline, leveraging various AI models and techniques. For detailed technical information, please refer to the linked child pages.

## Overview of AI Pipelines

The AI generation process in NovelVids is structured as a series of interconnected pipelines, each handling a specific aspect of video production. This modular approach allows for flexibility in model integration and iterative refinement of the generated content.

```mermaid
graph TD
    subgraph "AI Generation Subsystems"
        A[Novel Text] --> B(Entity Extraction)
        B --> C{Project Analysis}
        C --> D(Storyboard Generation)
        D --> E(Asset & Image Generation)
        D --> F(Video Generation)
        E --> F
        F --> G(Chapter Video Merge)
        G --> H[Final Short Drama]
        I(Remake Pipeline) --> H
        J(Creation Agent) --> B
        J --> C
        J --> D
        J --> E
        J --> F
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [controllers/video.py:1-976](), [prompts/storyboard.py:1-601](), [schemas/video.py:1-156](), [schemas/scene.py:1-315](), [services/reference/handler.py:1-384](), [services/storyboard/handler.py:1-227](), [services/storyboard/generator.py:1-138](), [services/video/merge.py:1-288]()

### Entity Extraction & Project Analysis
This subsystem is responsible for identifying key entities (characters, locations, items) from the novel text and performing an initial analysis of the project. It populates the database with structured data that informs subsequent generation steps. For details, see [Entity Extraction & Project Analysis](#3.2).

### Storyboard Generation
The storyboard generation pipeline takes the extracted entities and chapter text to create a detailed visual and narrative plan for each scene. This involves defining camera angles, visual styles, actions, and dialogue. For details, see [Storyboard Generation](#3.3).

### Asset & Image Generation
This subsystem focuses on creating visual assets, such as character designs, environment art, and props, based on the extracted entities and storyboard descriptions. It leverages various image generation models and manages asset variants and generation history. For details, see [Asset & Image Generation](#3.4).

### Video Generation & Merging
The core video generation process takes the detailed storyboard and generated assets to produce individual video clips for each scene. It handles provider integrations, continuity, and finally merges these clips into a complete chapter video. For details, see [Video Generation & Merging](#3.5).

### Remake Pipeline (Video → Short Drama)
The remake pipeline allows for the transformation of existing videos into short dramas, offering functionalities like scene detection, media preparation, and episode materialization. For details, see [Remake Pipeline (Video → Short Drama)](#3.6).

### Creation Agent
The Creation Agent acts as an orchestrator and intelligent assistant, interacting with various AI subsystems to manage the creation process, track changes, and maintain context. For details, see [Creation Agent](#3.7).

### Prompt Engineering & Templates
Underpinning all AI generation subsystems is a robust prompt engineering framework. This includes a catalog of templates, language resolution, and helpers for structured JSON output from LLMs. For details, see [Prompt Engineering & Templates](#3.1).

## AI Generation Workflow

The following diagram illustrates the high-level flow of AI generation, from initial text input to the final video output, highlighting the interaction between different components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Novel[Novel Text]
        NL_Chapter[Chapter Content]
        NL_Scene_Desc[Scene Description]
        NL_Prompt[Video Prompt]
    end

    subgraph "Code Entity Space"
        CE_Chapter[models.chapter.Chapter]
        CE_Scene[models.scene.Scene]
        CE_Asset[models.asset.Asset]
        CE_Video[models.video.Video]
        CE_AiModelConfig[models.config.AiModelConfig]
        CE_SceneEntity[schemas.scene.SceneEntity]
        CE_Storyboard[schemas.scene.Storyboard]
        CE_SoraScenePromptConfig[schemas.scene.SoraScenePromptConfig]
        CE_VideoGenerateRequest[schemas.video.VideoGenerateRequest]
        CE_VideoMergeRequest[schemas.video.VideoMergeRequest]
    end

    subgraph "AI Subsystems"
        S_Extraction[services.extraction.handler.ExtractionHandler]
        S_Storyboard[services.storyboard.handler.StoryboardTaskHandler]
        S_ImageGen[services.reference.handler.ReferenceImageTaskHandler]
        S_VideoGen[controllers.video.VideoController.generate]
        S_VideoMerge[services.video.merge.VideoMerger.merge_videos_from_storage]
        S_PromptEng[prompts.*]
    end

    NL_Novel --> CE_Chapter
    CE_Chapter --> S_Extraction
    S_Extraction --> CE_Asset
    CE_Chapter --> S_Storyboard
    CE_Asset --> S_Storyboard
    S_Storyboard --> CE_SceneEntity
    S_Storyboard --> CE_Storyboard
    CE_Storyboard --> CE_SoraScenePromptConfig
    CE_SoraScenePromptConfig --> CE_Scene
    CE_Scene --> S_ImageGen
    CE_Scene --> S_VideoGen
    CE_Asset --> S_VideoGen
    S_ImageGen --> CE_Asset
    S_VideoGen --> CE_VideoGenerateRequest
    S_VideoGen --> CE_Video
    CE_Video --> S_VideoMerge
    S_VideoMerge --> CE_VideoMergeRequest
    S_PromptEng --> S_Storyboard
    S_PromptEng --> S_VideoGen

    style NL_Novel fill:#bbf,stroke:#333,stroke-width:2px
    style NL_Chapter fill:#bbf,stroke:#333,stroke-width:2px
    style NL_Scene_Desc fill:#bbf,stroke:#333,stroke-width:2px
    style NL_Prompt fill:#bbf,stroke:#333,stroke-width:2px

    style CE_Chapter fill:#ccf,stroke:#333,stroke-width:2px
    style CE_Scene fill:#ccf,stroke:#333,stroke-width:2px
    style CE_Asset fill:#ccf,stroke:#333,stroke-width:2px
    style CE_Video fill:#ccf,stroke:#333,stroke-width:2px
    style CE_AiModelConfig fill:#ccf,stroke:#333,stroke-width:2px
    style CE_SceneEntity fill:#ccf,stroke:#333,stroke-width:2px
    style CE_Storyboard fill:#ccf,stroke:#333,stroke-width:2px
    style CE_SoraScenePromptConfig fill:#ccf,stroke:#333,stroke-width:2px
    style CE_VideoGenerateRequest fill:#ccf,stroke:#333,stroke-width:2px
    style CE_VideoMergeRequest fill:#ccf,stroke:#333,stroke-width:2px

    style S_Extraction fill:#cfc,stroke:#333,stroke-width:2px
    style S_Storyboard fill:#cfc,stroke:#333,stroke-width:2px
    style S_ImageGen fill:#cfc,stroke:#333,stroke-width:2px
    style S_VideoGen fill:#cfc,stroke:#333,stroke-width:2px
    style S_VideoMerge fill:#cfc,stroke:#333,stroke-width:2px
    style S_PromptEng fill:#cfc,stroke:#333,stroke-width:2px
```
Sources: [controllers/video.py:1-976](), [prompts/storyboard.py:1-601](), [schemas/video.py:1-156](), [schemas/scene.py:1-315](), [services/reference/handler.py:1-384](), [services/storyboard/handler.py:1-227](), [services/storyboard/generator.py:1-138](), [services/video/merge.py:1-288]()

## Detailed Subsystem Breakdown

### Prompt Engineering & Templates
This subsystem manages all aspects of constructing effective prompts for various AI models. It includes a `prompts/` package containing templates for storyboard generation, entity extraction, reference image generation, video generation, and more. It also handles prompt language resolution and provides helpers for ensuring LLM outputs conform to JSON schemas, as seen in `services/llm/json_output.py` [services/llm/json_output.py:70-101]().
For details, see [Prompt Engineering & Templates](#3.1).

### Entity Extraction & Project Analysis
The entity extraction process, handled by `services.extraction.handler.ExtractionHandler`, takes raw chapter text and identifies key narrative elements. These elements are then persisted as `SceneEntity` objects [schemas/scene.py:16-26](), which are crucial for maintaining consistency across the entire generation pipeline. Project analysis further refines this data and can trigger asset backfill operations.
For details, see [Entity Extraction & Project Analysis](#3.2).

### Storyboard Generation
The `services.storyboard.handler.StoryboardTaskHandler` orchestrates the creation of detailed storyboards. It utilizes `services.storyboard.generator.generate_storyboard` [services/storyboard/generator.py:69-80]() to interact with LLMs, generating `SoraScenePromptConfig` objects [schemas/scene.py:65-187]() that define each shot's visual and narrative parameters. This process involves narrative chunking and continuation batches to manage context limits and ensure coherence across scenes.
For details, see [Storyboard Generation](#3.3).

### Asset & Image Generation
The `services.reference.handler.ReferenceImageTaskHandler` is responsible for generating and managing visual assets. This includes creating variants of assets, tracking generation history, and integrating with various image generation gateways and protocol adapters (e.g., OpenAI-compatible, Ark, MiniMax, Dashscope). Generated images are stored and resolved via `_persist_generated_image` [services/reference/handler.py:176-191]().
For details, see [Asset & Image Generation](#3.4).

### Video Generation & Merging
The `controllers.video.VideoController` manages the lifecycle of video generation. It handles requests to generate videos for individual scenes, queries their status, and integrates with various video providers. Key functionalities include `_compose_video_prompt` [controllers/video.py:163-175]() for prompt construction, `resolve_assets` [controllers/video.py:33]() for asset resolution, and `last_frame_service` [controllers/video.py:44]() for continuity. Once individual scene videos are ready, the `services.video.merge.VideoMerger` [services/video/merge.py:49-50]() combines them into a complete chapter video, as demonstrated by `merge_videos_from_storage` [services/video/merge.py:124-130]().
For details, see [Video Generation & Merging](#3.5).

### Remake Pipeline (Video → Short Drama)
The remake pipeline, located in `services/remake`, provides tools to convert existing videos into short drama episodes. This involves uploading source material, detecting scenes, preparing media, and dispatching a pipeline to materialize episodes. The `api/remake` endpoints and `RemakeWorkshopPage` in the frontend facilitate user interaction with this powerful feature.
For details, see [Remake Pipeline (Video → Short Drama)](#3.6).

### Creation Agent
The `services.creation_agent` module houses the intelligent agent responsible for overseeing and assisting the creative process. This agent utilizes tools, maintains sessions and memory, performs retrieval, and manages context budgets. It tracks changes to creation objects and interacts with various prompts and model boundaries to guide the generation workflow.
For details, see [Creation Agent](#3.7).

Sources: [controllers/video.py:1-976](), [prompts/storyboard.py:1-601](), [schemas/video.py:1-156](), [schemas/scene.py:1-315](), [services/reference/handler.py:1-384](), [services/storyboard/handler.py:1-227](), [services/storyboard/generator.py:1-138](), [services/video/merge.py:1-288](), [services/llm/json_output.py:70-101]()

---

