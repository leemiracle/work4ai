<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- api/scene.py
- api/workbench.py
- docs/images/screenshots/creation-agent-settings.png
- docs/images/screenshots/creation-agent.png
- main.py
- models/config.py
- models/novel.py
- models/scene.py
- prompts/storyboard.py
- schemas/config.py
- schemas/scene.py
- schemas/workbench.py
- services/llm/json_output.py
- services/media_types.py
- services/schema_compat.py
- services/storyboard/generator.py
- services/storyboard/handler.py
- test/test_api/test_config_api.py
- test/test_api/test_workbench_api.py
- test/test_main_schema_startup.py
- test/test_services/test_media_types.py
- test/test_services/test_schema_compat.py
- test/test_services/test_storyboard_prompts.py
- utils/enums.py
- web/src/api.test.ts
- web/src/api.ts
- web/src/pages/ConfigPage.spec.ts
- web/src/pages/ConfigPage.vue
- web/src/types.ts

</details>



This page provides definitions for key domain terms and code symbols used throughout the NovelVids codebase. It aims to clarify the purpose and implementation of various components, from high-level concepts like "Novel" to specific technical details like `schema_compat` migrations.

## Novel

A `Novel` represents the overarching project in NovelVids, typically originating from a text manuscript or an existing video series. It encapsulates all related content, settings, and generated media for a short drama production. Each `Novel` has a unique ID, name, and various metadata such as author, description, cover images, and project-level configurations like aspect ratio, resolution, and visual style [web/src/types.ts:52-52]().

In the database, the `Novel` model stores these project-level details [models/novel.py](). It also includes fields related to the workflow kind (`script` or `remake`), storyboard strategy, and associated AI model configurations.

Sources:
* [web/src/types.ts:52-52]()
* [models/novel.py]()

## Chapter

A `Chapter` is a subdivision of a `Novel`, representing a logical segment of the story. For text-based novels, chapters are typically derived from the original manuscript. For video remakes, a chapter might correspond to an episode. Each `Chapter` has a `novel_id` linking it to its parent `Novel`, a sequential `number`, a `name`, and its `content` (the text of the chapter). It also tracks its `status` (e.g., `PENDING`, `PROCESSING`, `COMPLETED`) and `workflow_status` [web/src/types.ts:53-53]().

Sources:
* [web/src/types.ts:53-53]()

## Scene/Shot

A `Scene` (also referred to as a `Shot` in the context of video generation) is the fundamental unit of video content. It represents a single, continuous segment of video with a specific visual description, duration, camera work, and sound design. `Scene` objects are generated from chapter content by the storyboard generation process. Each `Scene` is linked to a `Chapter` via `chapter_id` and has a `sequence` number within that chapter [web/src/types.ts:61-61]().

The core of a `Scene`'s definition is its `prompt` field, which stores the structured `SoraScenePromptConfig` JSON, detailing all parameters required for video generation. It also includes `asset_ids` to link to relevant `Asset`s [web/src/types.ts:61-61]().

Sources:
* [web/src/types.ts:61-61]()

## Asset

An `Asset` represents a key entity within a `Novel`, such as a `PERSON`, `SCENE` (location), or `ITEM` [web/src/types.ts:1-1]() [web/src/types.ts:56-56](). Assets are extracted from the novel text or identified during video analysis. Each `Asset` has a `canonical_name`, optional `aliases`, a `description`, and can have associated images (`main_image`, `angle_image_1`, `angle_image_2`) [web/src/types.ts:56-56](). Assets are crucial for maintaining visual and narrative consistency across scenes and chapters. They can be global or scoped to specific chapters.

Sources:
* [web/src/types.ts:1-1]()
* [web/src/types.ts:56-56]()

## AssetVariant

An `AssetVariant` represents a specific variation or derivative form of an `Asset`. For example, a character `Asset` might have variants like "young," "old," or "in disguise." Each `AssetVariant` has a `name`, `description`, and a list of `images` associated with that specific variant [web/src/types.ts:54-54](). Variants allow for dynamic changes to assets within the narrative without creating entirely new assets.

Sources:
* [web/src/types.ts:54-54]()

## DigitalHuman

The term `DigitalHuman` is mentioned in the context of AI model configuration, specifically for video generation models [schemas/config.py:30-32](). While not explicitly defined as a separate model in the provided `web/src/types.ts` or `schemas/scene.py`, it implies the capability of certain video generation models to produce or integrate digital human characters.

Sources:
* [schemas/config.py:30-32]()

## AudioReference

An `AudioReference` represents an audio clip used within the platform, primarily for character voices or narration. These can be system-provided or user-uploaded `mp3`/`wav` files. `AudioReference` objects store the `source` (e.g., 'system' or 'upload'), `duration`, and can be associated with assets or used for narration [test/test_services/test_schema_compat.py:129-133](). The `narrator_audio_reference_id` in the `Novel` model links to the audio reference used for narration [services/schema_compat.py:134-134]().

Sources:
* [test/test_services/test_schema_compat.py:129-133]()
* [services/schema_compat.py:134-134]()

## Storyboard

A `Storyboard` is a collection of `Scene`s that outline the visual and auditory plan for a chapter's video production. It's the output of the storyboard generation process, which takes chapter text and extracted entities as input and produces detailed `SoraScenePromptConfig` objects for each shot. The `Storyboard` is a conceptual grouping of `Scene`s, often represented as a list of `SoraScenePromptConfig` objects in the code [schemas/scene.py:64-64]().

Sources:
* [schemas/scene.py:64-64]()

## SoraScenePromptConfig

`SoraScenePromptConfig` is a Pydantic model that defines the structured content of a professional video storyboard prompt [schemas/scene.py:64-64](). It includes highly detailed fields for generating a video shot, such as `sequence`, `description`, `duration`, `shot_size_and_camera`, `visual_style`, `actions` (with timestamps), `camera_movement`, `sound_design`, `narration`, `dialogue`, and `transition` [schemas/scene.py:80-187](). This schema ensures that the AI video generation models receive precise and comprehensive instructions.

Sources:
* [schemas/scene.py:64-64]()
* [schemas/scene.py:80-187]()

## AiTask/AiTaskTypeEnum

An `AiTask` represents an asynchronous operation performed by an AI model within the platform. This could include tasks like entity extraction, asset generation, storyboard generation, or video generation. Each `AiTask` has a unique `id`, a `task_type` (defined by `AiTaskTypeEnum`), a `status`, and stores `request_params` and `response_data` [web/src/types.ts:103-115]().

`AiTaskTypeEnum` is an enumeration that categorizes the different types of AI tasks. Examples include `CONTENT_UNDERSTANDING_AND_EXTRACTION` (1), `ASSET_REFERENCE_IMAGE_GENERATION` (2), `STORYBOARD_GENERATION` (3), `VIDEO_GENERATION` (4), `PROJECT_ANALYSIS` (5), `REMAKE` (6), and `CREATION_AGENT` (7) [utils/enums.py]().

Sources:
* [web/src/types.ts:103-115]()
* [utils/enums.py]()

## TaskStatusEnum

`TaskStatusEnum` is an enumeration that defines the possible states of an `AiTask` or other workflow-related items like `Chapter`s. The states include `PENDING` (1), `PROCESSING` (2), `COMPLETED` (3), `FAILED` (4), `CANCELLED` (5), and `QUEUED` (6) [web/src/types.ts:2-2](). This enum is used to track the progress and outcome of asynchronous operations.

Sources:
* [web/src/types.ts:2-2]()

## ai_task_executor

The `ai_task_executor` is a core service responsible for scheduling, managing, and executing `AiTask`s. It maintains a registry of handlers for different `AiTaskTypeEnum`s, manages concurrency using semaphores, handles timeouts, and cleans up stale tasks on application startup [main.py:25-25](). The executor provides a robust mechanism for running AI-driven workflows asynchronously.

Sources:
* [main.py:25-25]()

## creation_write

`creation_write` is an asynchronous context manager used to ensure transactional integrity and proper locking during write operations related to creative content (e.g., `Novel`, `Chapter`, `Scene`, `Asset`). It's typically used to prevent race conditions and ensure data consistency when multiple parts of the system might be modifying the same creative project. For example, `StoryboardTaskHandler` uses `project_write` (which is an alias for `creation_write` for novel-scoped operations) to save generated scenes [services/storyboard/handler.py:131-132]().

Sources:
* [services/storyboard/handler.py:131-132]()

## CreationObjects

`CreationObjects` is a utility class that provides an interface for interacting with and managing various creative entities within a `Novel` (e.g., `Asset`, `Scene`, `Chapter`). It's instantiated with a `novel_id` and allows for CRUD operations on these objects, often used in conjunction with the `Creation Agent` to track changes and apply modifications.

Sources:
* [services/storyboard/handler.py:137-137]()

## Creation Agent

The `Creation Agent` is an AI-powered assistant that allows users to interact with the platform using natural language to manage creative assets and storyboards. It uses LLMs with tool-calling capabilities to interpret user requests and perform actions like creating, modifying, or deleting characters, scenes, or prompts [README.md:46-49](). The agent operates within a defined context budget, maintains memory of conversations, and tracks changes, providing a conversational interface for content creation [README.md:151-159]().

**Creation Agent Workflow**
```mermaid
graph TD
    User[User Input (Natural Language)] --> AgentUI[Creation Agent UI]
    AgentUI --> AgentService[Creation Agent Service]
    AgentService -- "Tool Calls" --> CreationObjects[CreationObjects (CRUD on Assets, Scenes)]
    CreationObjects -- "Data Persistence" --> Database[Database]
    AgentService -- "LLM Interaction" --> LLM[LLM (e.g., DeepSeek)]
    LLM -- "Structured Output" --> AgentService
    AgentService -- "Operation Records" --> AgentUI
    AgentUI -- "Display Changes" --> User
```
Sources:
* [README.md:46-49]()
* [README.md:151-159]()

## Workbench/CreativeCanvas node kinds

The `Workbench` (also known as `CreativeCanvas`) is a graph-based workflow editor in the frontend, built with Vue Flow. It allows users to visually arrange and connect different "nodes" to define a creative pipeline. These nodes represent various elements or operations in the video production process.

Examples of `Workbench` node kinds include:
*   `AssetNode`: Represents an `Asset` (character, scene, item).
*   `ShotNode`: Represents a `Scene`/`Shot` for video generation.
*   `VideoResultNode`: Displays the result of a video generation task.
*   `VideoComposerNode`: For composing multiple video segments.
*   `Media nodes`: Generic nodes for images, videos, or audio.
*   `NoteNode`: For adding textual notes.
*   `SectionNode`: For organizing parts of the workflow.
*   `WatermarkNode`: For applying watermarks.

Each node kind has specific configurations and capabilities, which are managed by the `workbenchStore` and rendered within the `CreativeCanvas` [web/src/types.ts:10-22]().

Sources:
* [web/src/types.ts:10-22]()

## Remake

`Remake` refers to the process of transforming an existing video into a short drama project within NovelVids. This involves uploading a source video, performing scene detection and video understanding, generating professional storyboard prompts, and then materializing new episodes based on the analysis [README.md:43-44](). The `Remake` pipeline is asynchronous and provides progress updates via SSE [README.md:91-93]().

Sources:
* [README.md:43-44]()
* [README.md:91-93]()

## remake_source

A `remake_source` represents an uploaded or historically available video that serves as the input for a `Remake` project. It stores metadata about the source video, such as `episode_number`, `media_url`, `original_filename`, `duration_seconds`, `width`, `height`, and its `media_status` (e.g., `ready`, `processing`, `completed`, `failed`) [web/src/types.ts:80-93](). This object is crucial for tracking the source material and its processing status within the remake workflow.

Sources:
* [web/src/types.ts:80-93]()

## mention syntax

The `mention syntax` refers to the special `@` notation used within prompts and descriptions to explicitly reference `Asset`s. There are two primary forms:
*   `@{Asset Name}`: The preferred and normalized syntax, where `Asset Name` is the canonical name of an asset. This form is used to ensure unambiguous referencing, especially after asset merging or alias resolution [prompts/storyboard.py:109-110]().
*   `@Asset Name`: A legacy or shorthand syntax, where `Asset Name` is the canonical name or an alias. The system automatically normalizes this to the braced form `@{Asset Name}` during prompt processing to avoid ambiguity [prompts/storyboard.py:189-195]().

This syntax helps AI models correctly identify and incorporate specific assets into generated content.

Sources:
* [prompts/storyboard.py:109-110]()
* [prompts/storyboard.py:189-195]()

## OSSProvider

`OSSProvider` is an abstraction layer for Object Storage Service (OSS) providers, handling media storage and file uploads. It allows the system to support different storage backends (e.g., Aliyun OSS, local file system) interchangeably. The `OSSProvider` manages upload keys, signed policies, and the resolution/normalization of media URLs [services/oss.py](). This abstraction is critical for flexible and scalable media management.

Sources:
* [services/oss.py]()

## AiModelConfig

`AiModelConfig` is a configuration object that defines the parameters and capabilities of an AI model integrated into the platform. It includes details such as the `task_type` (or `task_types` for multi-purpose models), `name`, `base_url`, `api_key`, `model` identifier, `api_protocol` (e.g., `openai_compatible`, `volcengine_ark`), `concurrency` limits, and whether it `supports_json_output` or `supports_tool_calls` [schemas/config.py:12-40](). `AiModelConfig` also specifies `pricing` information and its `scope` (e.g., `official` or `team`) [schemas/config.py:54-65](). These configurations are managed via the `ConfigPage` in the frontend [web/src/pages/ConfigPage.vue:90-90]().

Sources:
* [schemas/config.py:12-40]()
* [schemas/config.py:54-65]()
* [web/src/pages/ConfigPage.vue:90-90]()

## capabilities

`capabilities` refers to the specific functionalities and limitations of an AI model, as defined within its `AiModelConfig`. These capabilities are crucial for the platform to dynamically adapt its behavior and UI based on the selected model. For image generation models, `capabilities` might include supported `clarities`, `aspect_ratios`, `output_formats`, and `generation_counts` [web/src/types.ts:118-119](). For video generation models, it's much more extensive, covering `resolutions`, `aspect_ratios`, `generation_modes`, `duration_min/max`, support for audio, and limits on reference media [schemas/config.py:137-168](). The frontend uses these capabilities to validate user inputs and enable/disable features [web/src/pages/ConfigPage.vue:125-135]().

Sources:
* [web/src/types.ts:118-119]()
* [schemas/config.py:137-168]()
* [web/src/pages/ConfigPage.vue:125-135]()

## billing record

A `billing record` (represented by the `BillingRecord` interface in the frontend) is an entry that tracks the usage and cost associated with an AI model invocation. Each record includes details like the model used, the amount of tokens/images/seconds consumed, the pricing snapshot at the time of use, any discounts applied, and the final cost. These records are aggregated to provide usage metering and cost tracking for users and teams [web/src/api.ts:3-3]().

Sources:
* [web/src/api.ts:3-3]()

## team scoping

`team scoping` refers to the mechanism by which data and resources within the NovelVids platform are isolated and managed per team. When `AUTH_ENABLED` is true, most data models (e.g., `Novel`, `Asset`, `AiModelConfig`) include a `team_id` field, ensuring that users only access resources belonging to their active team. The frontend sends an `X-Team-Id` header with API requests to enforce this scoping [web/src/api.ts:55-56](). This enables multi-tenancy and role-based access control (RBAC) within the application.

Sources:
* [web/src/api.ts:55-56]()

## schema_compat

`schema_compat` is a module (`services/schema_compat.py`) responsible for lightweight database schema migrations and compatibility updates, particularly for existing installations that might not use a full-fledged migration framework. It contains functions like `ensure_creation_agent_schema`, `ensure_ai_model_config_schema`, `ensure_novel_analysis_schema`, `ensure_remake_schema`, `ensure_usage_record_schema`, and `ensure_voice_reference_schema` [main.py:40-48](). These functions add missing columns or tables incrementally and idempotently, ensuring that older database schemas can be updated to match newer code requirements without data loss or breaking changes. This is crucial for maintaining bootability across different deployment environments and versions [main.py:76-77]().

**Schema Compatibility Process**
```mermaid
graph TD
    A[Application Startup] --> B{Check DB Schema Version}
    B -- "Old Schema Detected" --> C[Run schema_compat functions]
    C --> C1[ensure_remake_schema]
    C --> C2[ensure_voice_reference_schema]
    C --> C3[ensure_creation_agent_schema]
    C --> C4[ensure_ai_model_config_schema]
    C --> C5[ensure_novel_analysis_schema]
    C --> C6[ensure_usage_record_schema]
    C --> C7[ensure_shared_team_columns]
    C -- "Updates Applied" --> D[Tortoise.generate_schemas (safe=True)]
    D --> E[Database Ready]
    B -- "Current Schema" --> E
```
Sources:
* [main.py:40-48]()
* [main.py:76-77]()
* [services/schema_compat.py]()