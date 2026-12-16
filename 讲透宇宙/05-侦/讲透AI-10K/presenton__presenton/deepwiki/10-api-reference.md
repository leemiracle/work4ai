<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 10 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This document provides comprehensive documentation for the Presenton REST API. All endpoints are prefixed with `/api/v1/ppt` and support JSON request/response formats. The API enables AI-powered presentation generation, real-time content streaming via Server-Sent Events (SSE), template management, asset processing, and interactive chat-based editing.

The API is built on FastAPI and uses async Python throughout for non-blocking I/O operations.

## API Architecture Overview

The Presenton API is organized into logical endpoint groups under the `/api/v1/ppt` prefix. The architecture supports both synchronous operations and real-time streaming for AI-powered content generation.

### Complete API Endpoint Map

```mermaid
graph LR
    subgraph "PRESENTATION_ROUTER"
        P1["GET /presentation/all"]
        P2["GET /presentation/{id}"]
        P3["DELETE /presentation/{id}"]
        P4["POST /presentation/create"]
        P5["POST /presentation/prepare"]
        P6["GET /presentation/stream/{id}"]
        P7["PATCH /presentation/update"]
        P8["POST /presentation/export/pptx"]
        P9["POST /presentation/export"]
        P10["POST /presentation/generate"]
        P11["POST /presentation/generate/async"]
        P12["GET /presentation/status/{id}"]
        P13["POST /presentation/edit"]
        P14["POST /presentation/derive"]
    end
    
    subgraph "CHAT_ROUTER"
        C1["GET /chat/conversations"]
        C2["GET /chat/history"]
        C3["POST /chat/message"]
    end
    
    subgraph "OUTLINES_ROUTER"
        O1["GET /outlines/stream/{id}"]
    end
    
    subgraph "IMAGES_ROUTER"
        I1["GET /images/generate"]
        I2["GET /images/generated"]
        I3["POST /images/upload"]
        I4["GET /images/uploaded"]
        I5["DELETE /images/{id}"]
    end
    
    subgraph "Database_Tables"
        PresentationModel["PresentationModel"]
        SlideModel["SlideModel"]
        ImageAsset["ImageAsset"]
        ChatHistoryMessageModel["ChatHistoryMessageModel"]
        AsyncPresentationGenerationTaskModel["AsyncPresentationGenerationTaskModel"]
    end
    
    P2 --> PresentationModel
    P2 --> SlideModel
    P10 --> PresentationModel
    P11 --> AsyncPresentationGenerationTaskModel
    C2 --> ChatHistoryMessageModel
    I1 --> ImageAsset
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:71-129](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:25-113](), [servers/fastapi/api/v1/ppt/endpoints/chat.py:1-100]()

## Endpoint Summary

All endpoints are mounted under the `/api/v1/ppt` prefix and organized into routers:

### PRESENTATION_ROUTER (`/presentation`)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/all` | GET | List all presentations with first slide thumbnail [presentation.py:74-96]() |
| `/{id}` | GET | Get complete presentation with all slides [presentation.py:99-114]() |
| `/{id}` | DELETE | Delete presentation and associated slides [presentation.py:117-127]() |
| `/create` | POST | Create presentation metadata record [presentation.py:129-171]() |
| `/prepare` | POST | Prepare presentation with selected layout and structure [presentation.py:174-198]() |
| `/stream/{id}` | GET | Stream slide generation with Server-Sent Events |
| `/update` | PATCH | Update presentation metadata and/or slides |
| `/export` | POST | Export presentation as PPTX or PDF |
| `/generate` | POST | **Primary API**: Synchronous end-to-end generation [openai_spec.json:8-46]() |
| `/generate/async` | POST | Asynchronous generation with background task |
| `/edit` | POST | Edit existing presentation slides with new content |

### CHAT_ROUTER (`/chat`)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/conversations` | GET | List all chat conversations for a presentation [chat.py:44-55]() |
| `/history` | GET | Retrieve message history for a conversation [chat.py:58-73]() |
| `/message` | POST | Send a message to the AI assistant (supports SSE) [chat.py:76-118]() |

### OUTLINES_ROUTER (`/outlines`)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/stream/{id}` | GET | Stream outline generation with SSE for UI workflow [outlines.py:28-113]() |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:71-200](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:25-113](), [servers/fastapi/api/v1/ppt/endpoints/chat.py:44-118]()

## Core Data Models

The API uses Pydantic models for request validation and SQLModel for database entities.

### Request Models

**`GeneratePresentationRequest`** - Primary generation input (OpenAPI Schema) [openai_spec.json:80-127]()

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `content` | `str` | Yes | - | Topic or prompt for generation |
| `n_slides` | `int` | No | `8` | Number of slides to generate |
| `language` | `str` | No | `"English"` | Output language |
| `template` | `str` | No | `"general"` | Template name to use |
| `export_as` | `str` | No | `"pptx"` | `pptx` or `pdf` |

### Database Models

**`PresentationModel`** (SQLModel table: `presentations`) [presentation.py:153-171]()

Stores presentation metadata and generation configuration.

| Column | Type | Description |
|--------|------|-------------|
| `id` | `UUID` (PK) | Primary key [presentation.py:151]() |
| `content` | `String` | Input content/prompt [presentation.py:155]() |
| `n_slides` | `Integer` | Number of slides [presentation.py:156]() |
| `outlines` | `JSON` | `PresentationOutlineModel` serialized [presentation.py:189]() |

**`SlideModel`** (SQLModel table: `slides`) [presentation.py:42]()

Stores individual slide data with JSON content conforming to layout schemas.

**Sources:** [servers/fastapi/openai_spec.json:80-127](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:151-189](), [servers/fastapi/models/sql/presentation.py:1-48]()

## Server-Sent Events (SSE)

Streaming endpoints use `text/event-stream` with structured JSON payloads. The client receives progressive updates during generation and chat interactions.

### SSE Event Types [outlines.py:13-18]()

| Class | Event Field | Data Structure | Purpose |
|-------|-------------|----------------|---------|
| `SSEResponse` | `"response"` | `{"type": "chunk", "chunk": "..."}` | Incremental text/JSON chunks [outlines.py:79-82]() |
| `SSECompleteResponse`| `"complete"` | `{"key": "...", "value": {...}}` | Final result with complete data [outlines.py:109-111]() |
| `SSEErrorResponse` | `"error"` | `{"detail": "..."}` | Error notification [outlines.py:92-94]() |
| `SSEStatusResponse` | `"status"` | `{"status": "..."}` | Progress status updates [outlines.py:40-42]() |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/outlines.py:39-113](), [servers/fastapi/models/sse_response.py:1-43]()

## Generation Pipeline Flow

The API orchestrates a multi-stage pipeline from prompt to final presentation.

**Diagram: High-Level Generation Logic**

```mermaid
graph TB
    Start["/presentation/generate"] --> Load["DocumentsLoader.load_documents"]
    Load --> Outline["generate_ppt_outline (LLM)"]
    Outline --> Structure["generate_presentation_structure (LLM)"]
    Structure --> Content["get_slide_content_from_type_and_outline (LLM)"]
    Content --> Assets["process_slide_and_fetch_assets (Image Gen)"]
    Assets --> Export["export_presentation (PPTX/PDF)"]
    
    subgraph "Code Entities"
        DocumentsLoader["services/documents_loader.py"]
        generate_ppt_outline["utils/llm_calls/generate_presentation_outlines.py"]
        generate_presentation_structure["utils/llm_calls/generate_presentation_structure.py"]
        get_slide_content_from_type_and_outline["utils/llm_calls/generate_slide_content.py"]
        process_slide_and_fetch_assets["utils/process_slides.py"]
        export_presentation["utils/export_utils.py"]
    end
```

### Pipeline Stages

1.  **Outline Generation**: `generate_ppt_outline` calls the configured `LLMClient` to create a structured JSON outline [generate_presentation_outlines.py:85-125]().
2.  **Structure Selection**: `generate_presentation_structure` matches slide outlines to the best available layouts in the selected template [generate_presentation_structure.py:98-135]().
3.  **Content Generation**: `get_slide_content_from_type_and_outline` populates specific layout fields (titles, bullet points) based on the outline [generate_slide_content.py:101-153]().
4.  **Asset Fetching**: Image prompts generated in the previous step are sent to the `ImageGenerationService` [presentation.py:38]().
5.  **Edit/Refine**: Existing slides can be edited via `get_edited_slide_content` [edit_slide.py:79-119]() or layout types can be changed via `get_slide_layout_from_prompt` [select_slide_type_on_edit.py:39-66]().

**Sources:** [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-135](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-153](), [servers/fastapi/utils/llm_calls/edit_slide.py:79-119]()

---

*For detailed endpoint documentation, see the following child pages:*
- [Presentation API](#10.1) — CRUD operations and streaming.
- [Outline & Structure API](#10.2) — Generation and structure selection.
- [Template Management API](#10.3) — Custom template operations.
- [Asset Management API](#10.4) — Image and icon management.
- [Export API](#10.5) — PPTX and PDF generation.
- [Chat API](#10.6) — Conversational editing and AI assistance.

---

