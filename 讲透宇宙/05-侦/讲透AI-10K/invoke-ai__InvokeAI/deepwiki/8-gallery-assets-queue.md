<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 8 Gallery, Assets & Queue · fetched 2026-11-19 -->

# Gallery, Assets & Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx](docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx)
- [docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx](docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx)
- [invokeai/app/api/routers/_limits.py](invokeai/app/api/routers/_limits.py)
- [invokeai/app/api/routers/board_images.py](invokeai/app/api/routers/board_images.py)
- [invokeai/app/api/routers/boards.py](invokeai/app/api/routers/boards.py)
- [invokeai/app/api/routers/gallery.py](invokeai/app/api/routers/gallery.py)
- [invokeai/app/api/routers/images.py](invokeai/app/api/routers/images.py)
- [invokeai/app/api/routers/videos.py](invokeai/app/api/routers/videos.py)
- [invokeai/app/services/board_access/board_access_common.py](invokeai/app/services/board_access/board_access_common.py)
- [invokeai/app/services/gallery/gallery_base.py](invokeai/app/services/gallery/gallery_base.py)
- [invokeai/app/services/gallery/gallery_common.py](invokeai/app/services/gallery/gallery_common.py)
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts](invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts)
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts](invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts)

</details>



This page provides a high-level overview of image and video asset management, gallery queries, image maps, board organization, and the generation queue within InvokeAI. 

This is a PARENT page. For deeper technical details, see the child pages:
- [Gallery, Boards & Image Map](#8.1)
- [Queue & Invocation Submission](#8.2)

---

## Gallery, Boards & Asset Management Overview

The Gallery system coordinates the storage, retrieval, filtering, and categorization of generated media and uploads. Backend routers handle HTTP endpoints for media files (`images_router`), structural groupings (`boards_router`, `board_images_router`), and polymorphic gallery queries (`gallery_router`), while enforcing security boundaries and access permissions (`BoardAccess`, `BoardAction`, `ItemAction`).

Title: Gallery and Board API Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        GalleryUI["Gallery User Interface"] --> BoardsUI["Boards Management"]
    end
    subgraph "Code Entity Space"
        GalleryRouter["gallery_router\n(invokeai/app/api/routers/gallery.py:26-128)"] --> GalleryService["GalleryServiceABC\n(invokeai/app/services/gallery/gallery_base.py:22-45)"]
        BoardsRouter["boards_router\n(invokeai/app/api/routers/boards.py:27-75)"] --> BoardAccessService["BoardAccess\n(invokeai/app/services/board_access/board_access_common.py:103-140)"]
        ImagesRouter["images_router\n(invokeai/app/api/routers/images.py:59-100)"] --> ImageRecords["Image Records\n(invokeai/app/services/image_records/image_records_common.py:39-46)"]
    end
    GalleryUI --> GalleryRouter
    BoardsUI --> BoardsRouter
    GalleryUI --> ImagesRouter
```
Sources:
- [invokeai/app/api/routers/gallery.py:26-128]()
- [invokeai/app/api/routers/boards.py:27-75]()
- [invokeai/app/api/routers/images.py:59-100]()
- [invokeai/app/services/gallery/gallery_base.py:22-45]()
- [invokeai/app/services/board_access/board_access_common.py:103-140]()

For complete details on gallery services, board access control, bulk downloads, the image index service, and the frontend query cache and image map widget, see [Gallery, Boards & Image Map](#8.1).

---

## Queue & Invocation Submission Overview

The queue system coordinates background task scheduling, run journals, dependency graph processing, and duration calculations for execution jobs. Frontend features process local queue item sources, prepare invocation graphs, and format execution durations and timestamps.

Title: Queue & Duration Formatting Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        QueueView["Queue & Execution Journal"] --> DurationDisplay["Job Duration & Age Display"]
    end
    subgraph "Code Entity Space"
        FormatDuration["formatDuration\n(invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts:2-31)"]
        FormatCompactAge["formatCompactAge\n(invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts:33-62)"]
        DurationTest["formatDuration.test.ts\n(invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts:1-27)"]
    end
    DurationDisplay --> FormatDuration
    DurationDisplay --> FormatCompactAge
    FormatDuration --> DurationTest
```
Sources:
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts:2-62]()
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts:1-27]()

For detailed documentation regarding the frontend queue feature, utility graphs, local queue item sources, invocation preparation, submission pipelines, and duration formatting, see [Queue & Invocation Submission](#8.2).

---

