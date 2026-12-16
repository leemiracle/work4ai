<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 5 Presentation Generation · fetched 2026-11-19 -->

# Presentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



## Purpose and Scope

This document provides a high-level guide to the AI-powered presentation generation pipeline in Presenton. It describes the multi-phase workflow that transforms raw user input (prompts or documents) into a structured, styled, and editable presentation. 

This page serves as a parent for detailed technical documentation on specific pipeline components.

---

## Generation Workflow Overview

The generation process is a modular pipeline consisting of five primary phases. This architecture allows for real-time feedback via streaming and parallel processing of heavy assets.

### High-Level Pipeline Phases

| Phase | Description | Key Code Entities |
|:---|:---|:---|
| **1. Input & Processing** | User provides prompts and optional documents. | `UploadPage`, `DocumentsLoader`, `PresentationGenerationApi.uploadDoc` |
| **2. Outline Generation** | LLM creates a slide-by-slide text outline via SSE. | `generate_ppt_outline`, `OUTLINES_ROUTER`, `stream_outlines` |
| **3. Structure & Layout** | AI selects the best visual layout for each slide. | `generate_presentation_structure`, `PresentationLayoutModel`, `PresentationStructureModel` |
| **4. Content Generation** | LLM populates layouts based on the outline. | `get_slide_content_from_type_and_outline`, `SlideModel` |
| **5. Asset Fetching** | Icons and images are generated or searched. | `ImageGenerationService`, `process_slide_and_fetch_assets`, `PresentationGenerationApi.generateImage` |

**Sources**: [servers/fastapi/api/v1/ppt/endpoints/presentation.py:129-171](), [servers/nextjs/app/(presentation-generator)/upload/components/UploadPage.tsx:95-109](), [servers/nextjs/app/(presentation-generator)/services/api/presentation-generation.ts:63-114]()

---

## System Architecture: Natural Language to Code Entities

The following diagrams bridge the gap between user intent (Natural Language Space) and the backend implementation (Code Entity Space).

### Phase 1 & 2: From Prompt to Outline
This diagram shows how user configuration is ingested and transformed into a structured outline using Server-Sent Events (SSE).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt & Docs"]
        ToneSettings["Tone & Verbosity"]
    end

    subgraph "Code Entity Space (Backend/Frontend)"
        UploadComp["UploadPage.tsx"]
        DocPreview["DocumentPreviewPage.tsx"]
        CreateEP["POST /presentation/create"]
        StreamEP["GET /outlines/stream/{id}"]
        LLMOutline["generate_ppt_outline()"]
        DocLoader["DocumentsLoader"]
        PModel["PresentationModel (SQLModel)"]
        ApiSvc["PresentationGenerationApi.ts"]
    end

    UserPrompt --> UploadComp
    ToneSettings --> UploadComp
    UploadComp --> ApiSvc
    DocPreview --> ApiSvc
    ApiSvc --> CreateEP
    CreateEP --> PModel
    PModel --> StreamEP
    StreamEP --> DocLoader
    DocLoader --> LLMOutline
    LLMOutline -- "Streams JSON Chunks" --> PModel
```
**Sources**: [servers/fastapi/api/v1/ppt/endpoints/outlines.py:28-113](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125](), [servers/nextjs/app/(presentation-generator)/upload/components/UploadPage.tsx:150-178](), [servers/nextjs/app/(presentation-generator)/documents-preview/components/DocumentPreviewPage.tsx:137-187]()

### Phase 3 & 4: From Outline to Visual Slides
This diagram illustrates how the text outline is mapped to visual layouts and populated with detailed content.

```mermaid
graph TD
    subgraph "Natural Language Space"
        OutlineText["Markdown Outline"]
        VisualIntent["Layout Selection"]
    end

    subgraph "Code Entity Space (Backend)"
        PrepareEP["POST /presentation/prepare"]
        GenStructure["generate_presentation_structure()"]
        GenContent["get_slide_content_from_type_and_outline()"]
        EditSlide["get_edited_slide_content()"]
        SModel["SlideModel (SQLModel)"]
        LayoutModel["PresentationLayoutModel"]
        PPage["PresentationPage.tsx"]
    end

    OutlineText --> PrepareEP
    PrepareEP --> GenStructure
    GenStructure --> LayoutModel
    LayoutModel --> GenContent
    GenContent --> SModel
    PPage -- "User Prompt Edit" --> EditSlide
    EditSlide --> SModel
```
**Sources**: [servers/fastapi/api/v1/ppt/endpoints/presentation.py:174-255](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-135](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-153](), [servers/fastapi/utils/llm_calls/edit_slide.py:79-116](), [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:25-65]()

---

## Detailed Component Overviews

### [Generation Pipeline](#5.1)
The end-to-end workflow can be triggered interactively via the UI or programmatically via the API. The `create_presentation` and `prepare_presentation` endpoints in the backend orchestrate the transition between phases.
For details, see [Generation Pipeline](#5.1).

### [Document Processing](#5.2)
Presenton supports "Chat with PDF/Doc" features. The `DocumentsLoader` class handles file ingestion, text extraction, and context preparation for the LLM. Users can preview and edit extracted text in `DocumentPreviewPage`.
For details, see [Document Processing](#5.2).

### [Outline & Structure Generation](#5.3)
Before slides are rendered, the system generates a `PresentationOutlineModel` via `generate_ppt_outline`. Then, the `generate_presentation_structure` function uses LLM reasoning to pick the most appropriate visual layout index from a `PresentationLayoutModel` for each slide.
For details, see [Outline & Structure Generation](#5.3).

### [Slide Content Generation](#5.4)
This phase transforms the high-level outline into specific fields required by the chosen layout. It uses `get_slide_content_from_type_and_outline` to generate structured JSON matching the slide's specific schema, including `__speaker_note__`.
For details, see [Slide Content Generation](#5.4).

### [Asset Generation](#5.5)
While text is being generated, the `ImageGenerationService` works to fetch stock photos or generate custom AI images. The LLM provides `__image_prompt__` or `__icon_query__` fields which are then processed by `process_slide_and_fetch_assets`.
For details, see [Asset Generation](#5.5).

### [Real-time Streaming](#5.6)
To minimize perceived latency, Presenton uses `StreamingResponse` with `text/event-stream` for outlines. The frontend `usePresentationStreaming` hook listens for these events to update the UI slide-by-slide in the `PresentationPage`.
For details, see [Real-time Streaming](#5.6).

### [Asynchronous Generation](#5.7)
For API users or background workflows, the system supports tracking via `AsyncPresentationGenerationTaskModel`. This allows for polling status and handling long-running generation tasks without blocking the request.
For details, see [Asynchronous Generation](#5.7).

---

## Summary Table: Key Data Models

| Model Name | File Path | Purpose |
|:---|:---|:---|
| `PresentationModel` | [servers/fastapi/models/sql/presentation.py:13]() | Main database record for a presentation. |
| `SlideModel` | [servers/fastapi/models/sql/slide.py:1]() | Stores content, speaker notes, and layout ID for an individual slide. |
| `PresentationOutlineModel` | [servers/fastapi/models/presentation_outline_model.py:1]() | Intermediate text-only structure containing slide outlines. |
| `PresentationStructureModel` | [servers/fastapi/models/presentation_structure_model.py:1]() | Mapping of slide outlines to specific layout indices. |

**Sources**: [servers/fastapi/models/sql/presentation.py:13-44](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:21-32](), [servers/fastapi/models/presentation_outline_model.py:11-24]()

---

