<!-- source: DeepWiki mcp.deepwiki.com · repo 869413421/ai-moive-studio · page 4 Picture Narration Studio (Director Engine) · fetched 2026-11-12 -->

# Picture Narration Studio (Director Engine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/schemas/sentence.py
- backend/src/api/v1/prompt.py
- backend/src/api/v1/sentences.py
- backend/src/services/prompt.py
- backend/src/services/sentence.py
- frontend/src/components/studio/ChapterFormDialog.vue
- frontend/src/components/studio/ChapterNav.vue
- frontend/src/components/studio/ParagraphStream.vue
- frontend/src/components/studio/PromptDialog.vue
- frontend/src/components/studio/SentenceInspector.vue
- frontend/src/services/chapters.js
- frontend/src/services/paragraphs.js
- frontend/src/services/sentences.js
- frontend/src/views/studio/ContentStudio.vue
- frontend/src/views/studio/DirectorEngine.vue

</details>



The **Picture Narration Studio** is the core workflow for transforming static text (novels, scripts, or articles) into synchronized multimedia content. It operates on a hierarchical data model where a Project is divided into Chapters, Paragraphs, and finally Sentences, which serve as the atomic unit for AI generation.

## Overview

The workflow is split into two primary phases:
1.  **Content Studio**: A refinement stage where raw parsed text is edited, restructured, and "confirmed" for production.
2.  **Director Engine**: An AI-driven production stage where confirmed text is used to generate visual prompts, images, audio, and final video assets.

### System Flow Diagram

The following diagram illustrates the transition from text parsing to asset synthesis, mapping high-level steps to their respective code entities.

**Text to Asset Workflow**
```mermaid
graph TD
    subgraph "Content Studio (Refinement)"
        A["Raw Text"] --> B["ContentStudio.vue"]
        B --> C["ChapterNav.vue"]
        B --> D["ParagraphStream.vue"]
        B --> E["SentenceInspector.vue"]
        E --> F["Chapter Confirmation"]
    end

    subgraph "Director Engine (Production)"
        F --> G["DirectorEngine.vue"]
        G --> H["PromptService (LLM)"]
        H --> I["ImageService (Diffusion)"]
        H --> J["AudioService (TTS)"]
        I & J --> K["VideoSynthesisService (FFmpeg)"]
    end

    style F stroke-width:4px
```
**Sources:** [frontend/src/views/studio/ContentStudio.vue:1-54](), [frontend/src/views/studio/DirectorEngine.vue:25-78](), [backend/src/services/prompt.py:102-117]()

---

## 4.1 Director Engine & Prompt Generation
The **Director Engine** is the "AI Director" interface. Its primary responsibility is converting Chinese narrative sentences into descriptive English prompts suitable for Stable Diffusion or Midjourney.

*   **Logic**: It uses the `PromptService` to interface with LLMs (DeepSeek, Doubao, etc.).
*   **Styles**: Supports presets like `cinematic`, `anime`, and `ink` defined in `STYLE_TEMPLATES`.
*   **Task Management**: Generations are dispatched as asynchronous Celery tasks (`generate_prompts` or `generate_prompts_by_ids`).

For details, see [Director Engine & Prompt Generation](#4.1).

**Sources:** [backend/src/services/prompt.py:112-130](), [backend/src/api/v1/prompt.py:27-64](), [frontend/src/views/studio/DirectorEngine.vue:81-94]()

---

## 4.2 Content Studio & Chapter Editing
Before generation begins, users utilize the **Content Studio** to ensure the text structure is correct. This view provides a three-column layout for navigating chapters, editing paragraph flow, and inspecting individual sentences.

*   **ChapterNav**: Manages the chapter hierarchy and filtering [frontend/src/components/studio/ChapterNav.vue:2-41]().
*   **ParagraphStream**: Allows users to "Keep", "Edit", or "Delete" paragraphs to control the narrative pacing [frontend/src/components/studio/ParagraphStream.vue:48-58]().
*   **SentenceInspector**: Provides granular control over the specific sentences that will eventually trigger image/audio generation [frontend/src/components/studio/SentenceInspector.vue:45-101]().

For details, see [Content Studio & Chapter Editing](#4.2).

**Sources:** [frontend/src/views/studio/ContentStudio.vue:97-188](), [backend/src/services/sentence.py:21-80]()

---

## 4.3 Image & Audio Generation
Once prompts are finalized, the system moves to asset generation. This phase handles the heavy lifting of calling external APIs for visual and auditory content.

*   **Image Generation**: Uses the generated `image_prompt` to create visuals. Users can regenerate specific images or batch-process entire chapters.
*   **Audio Generation**: Converts sentence content into speech via TTS providers. It also manages the generation of subtitles and their timing.
*   **Status Tracking**: Sentences track their own `SentenceStatus` (e.g., `PENDING`, `COMPLETED`) to manage the UI state in `DirectorEngine.vue`.

For details, see [Image & Audio Generation](#4.3).

**Sources:** [backend/src/api/schemas/sentence.py:47-63](), [frontend/src/views/studio/DirectorEngine.vue:97-112](), [backend/src/services/sentence.py:95-133]()

---

## 4.4 Video Synthesis & Export
The final stage aggregates all sentence-level assets (Image + Audio + Subtitles) into a cohesive video file.

*   **Synthesis**: The `VideoSynthesisService` uses FFmpeg to stitch assets together, applying transitions and background music.
*   **Export**: Supports direct video export or generating a project file for **JianYing (CapCut)**, allowing for further manual post-production.
*   **Material Check**: Before synthesis, the system runs a check via `checkChapterMaterials` to ensure no sentences are missing required assets.

For details, see [Video Synthesis & Export](#4.4).

**Sources:** [frontend/src/views/studio/DirectorEngine.vue:69-76](), [frontend/src/services/chapters.js:88-98]()

---

## Code Entity Mapping

This diagram bridges the gap between the UI components and the backend services/models they interact with.

**System Entity Relationship**
```mermaid
classDiagram
    class DirectorUI["DirectorEngine.vue"] {
        +selectedChapterId
        +handleGeneratePrompts()
        +handleExportToJianYing()
    }
    class PromptSvc["PromptService"] {
        +STYLE_TEMPLATES
        +generate_prompts()
    }
    class SentenceModel["Sentence (DB Model)"] {
        +id: UUID
        +content: String
        +image_prompt: String
        +image_url: String
        +audio_url: String
    }
    class ChapterSvc["ChapterService"] {
        +confirmChapter()
        +checkChapterMaterials()
    }

    DirectorUI --> PromptSvc : Triggers Tasks
    DirectorUI --> ChapterSvc : Validates State
    PromptSvc --> SentenceModel : Updates Prompts
    ChapterSvc --> SentenceModel : Aggregates Assets
```
**Sources:** [frontend/src/views/studio/DirectorEngine.vue:185-200](), [backend/src/services/prompt.py:102-110](), [backend/src/api/schemas/sentence.py:47-61](), [backend/src/services/sentence.py:21-25]()

---

