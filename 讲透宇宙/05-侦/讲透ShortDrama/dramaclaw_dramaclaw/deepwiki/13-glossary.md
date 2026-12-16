<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 13 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- README.md
- docker-compose.release.yml
- docker-compose.selfhosted.release.yml
- docs/releasing.md
- frontend/public/locales/en/translation.json
- frontend/public/locales/zh/translation.json
- frontend/src/__tests__/components/episode/beat-workbench/video-pane.test.tsx
- frontend/src/__tests__/lib/queries/episodes.test.tsx
- frontend/src/__tests__/lib/queries/seedance2-prompt.test.tsx
- frontend/src/__tests__/routes/episodes-workbench-integration.test.ts
- frontend/src/__tests__/routes/script-source-editor-integration.test.ts
- frontend/src/api/ops.ts
- frontend/src/components/episode/beat-workbench/video-pane.tsx
- frontend/src/components/settings/settings-dialog.tsx
- frontend/src/features/canvas/Canvas.tsx
- frontend/src/features/canvas/domain/assetDrag.ts
- frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx
- frontend/src/lib/queries/episodes.ts
- frontend/src/lib/queries/video.ts
- frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx
- frontend/src/routes/_app/projects.$project/episodes.tsx
- frontend/src/routes/_app/projects.$project/ingest.tsx
- license-inventory.csv
- pyproject.toml
- readme/README_zh.md
- src/novelvideo/api/routes/freezone.py
- src/novelvideo/api/routes/scripts.py
- src/novelvideo/config.py
- src/novelvideo/model_gateway_settings.py
- src/novelvideo/release-notes.md
- tests/test_api_seedance2_prompt_route.py
- tests/test_release_feed.py
- uv.lock

</details>



This page provides a comprehensive reference for the domain-specific terminology, Chinese/English dual names, and internal code concepts used within the DramaClaw codebase.

## Core Domain Concepts

### Project & Story Management
| Term (EN) | Term (ZH) | Description | Code Pointers |
|:---|:---|:---|:---|
| **Story Graph** | 故事图谱 | A queryable knowledge graph representing characters, relationships, and timeline extracted from manuscripts. | `[src/novelvideo/cognee/pipeline.py:1-20]()` |
| **Ingest** | 摄取 / 导入 | The process of uploading a raw manuscript (txt/md/docx) and parsing it into the Story Graph. | `[frontend/src/routes/_app/projects.$project/ingest.tsx:1-50]()` |
| **Episode** | 剧集 | A high-level narrative unit planned from the Story Graph, containing multiple beats. | `[src/novelvideo/models.py:1-100]()` |
| **Beat** | 节拍 / 镜头 | The smallest unit of production, representing a single shot or scene segment with script, audio, and video. | `[frontend/src/lib/queries/episodes.ts:1-50]()` |

### Production Pipeline
| Term (EN) | Term (ZH) | Description | Code Pointers |
|:---|:---|:---|:---|
| **Script** | 剧本 / 脚本 | The textual instructions for a beat, including dialogue and visual descriptions. | `[src/novelvideo/api/routes/scripts.py:1-40]()` |
| **Sketch** | 线稿 / 草图 | Stylized line-art or layout generated as a visual guide before final rendering. | `[src/novelvideo/verification/sketch_selector.py:1-30]()` |
| **Render** | 渲染 / 出图 | The final stylized image generation based on a sketch and prompts. | `[src/novelvideo/generators/image_generator.py:1-50]()` |
| **Voice-over (VO)** | 配音 | TTS (Text-to-Speech) generated audio for beat dialogue. | `[src/novelvideo/generators/tts_generator.py:1-40]()` |
| **Compose** | 合成 | The final stage of assembling audio, video, and subtitles into a finished film. | `[src/novelvideo/generators/video_composer.py:1-50]()` |

---

## Subsystem Names (Dual Names)

The system uses specific nicknames (often starting with "Xia" / 虾) for its major functional modules.

| Internal Name | Chinese Name | Functional Role | Implementation |
|:---|:---|:---|:---|
| **Xia Tang** | 虾塘 | **Asset Library**: Unified management of characters, scenes, props, and voices. | `[src/novelvideo/api/routes/characters.py:1-50]()` |
| **Xia Hua** | 虾画 | **Freezone (Infinite Canvas)**: A node-based non-linear creative workbench. | `[frontend/src/features/canvas/Canvas.tsx:48-56]()` |
| **Xia Dao** | 虾导 | **Hermes AI Assistant**: A conversational agent that assists in production tasks. | `[src/novelvideo/chat/hermes_sdk.py:1-30]()` |
| **Xia Ge** | 虾格 | **Style Template**: Extraction and application of visual style parameters. | `[src/novelvideo/api/routes/styles.py:1-30]()` |
| **Xia Tiao** | 虾条 | **Task Center**: Backend job management and SSE status streaming. | `[src/novelvideo/task_backend/cancel.py:1-20]()` |

---

## Technical Abbreviations & System Terms

### Model & Infrastructure
*   **CE**: Community Edition. Refers to the open-source, single-user version of DramaClaw. `[pyproject.toml:6-8]()`
*   **EE**: Enterprise Edition. Multi-tenant version with advanced control-plane modules. `[tests/test_api_assets.py:167-171]()`
*   **3GS**: 3D Gaussian Splatting. The core technology for the "Director World" 3D scene system. `[frontend/src/features/canvas/domain/assetDrag.ts:86-120]()`
*   **NewAPI**: The internal model gateway that routes requests to various AI providers (OpenAI, Anthropic, etc.). `[src/novelvideo/model_gateway_settings.py:1-30]()`
*   **SSE**: Server-Sent Events. Used for real-time task progress updates to the frontend. `[pyproject.toml:51-51]()`

### Canvas & UI Entities
*   **Skill**: A backend capability (e.g., Image Generation) exposed to the Freezone canvas as a node type. `[frontend/src/features/freezone/context/skillRoles.ts:43-45]()`
*   **Commit**: The action of promoting a candidate asset from the Freezone canvas back to the mainline pipeline. `[frontend/src/features/canvas/domain/assetDrag.ts:52-56]()`
*   **Slot**: A specific placeholder in the mainline (e.g., "Beat 1 Video Slot") that can be filled by an asset. `[frontend/src/features/canvas/domain/assetDrag.ts:75-78]()`

---

## Data Flow: Natural Language to Code Entity

This diagram illustrates how a user's intent in natural language (e.g., "Generate a video for this beat") maps through the system's dual-named modules to specific code entities.

### Intent Mapping Diagram
```mermaid
graph TD
    User["User Intent (NL)"] --> UI["Frontend UI"]
    
    subgraph "Dual-Named Subsystems"
        UI -- "Open Canvas" --> XiaHua["Xia Hua (Freezone Canvas)"]
        UI -- "Check Progress" --> XiaTiao["Xia Tiao (Task Center)"]
        UI -- "Ask Assistant" --> XiaDao["Xia Dao (Hermes Assistant)"]
    end
    
    subgraph "Code Entity Space"
        XiaHua --> CanvasStore["zustand: useCanvasStore"]
        XiaHua --> NodeRegistry["CANVAS_NODE_TYPES"]
        
        XiaTiao --> TaskBackend["novelvideo.task_backend"]
        XiaTiao --> SSERoute["api/routes/tasks (SSE)"]
        
        XiaDao --> HermesSDK["novelvideo.chat.hermes_sdk"]
        HermesSDK --> PydanticAI["pydantic_ai.Agent"]
    end
    
    subgraph "Execution"
        TaskBackend --> ModelGateway["NewAPI / RelayClaw"]
        ModelGateway --> Providers["OpenAI / Anthropic / FAL"]
    end
```
**Sources:** `[frontend/src/features/canvas/Canvas.tsx:41-56]()`, `[src/novelvideo/chat/hermes_sdk.py:1-30]()`, `[pyproject.toml:24-24]()`, `[src/novelvideo/task_backend/cancel.py:1-20]()`

---

### Asset Lifecycle Diagram
This diagram shows the relationship between "Xia Tang" (Asset Library) and the production "Pipeline".

```mermaid
graph LR
    subgraph "Xia Tang (Asset Library)"
        Char["Character Identity"]
        Scene["Scene Plate"]
        Prop["Prop Asset"]
    end
    
    subgraph "Pipeline Execution"
        Ingest["Ingest: cognee.pipeline"]
        Script["Script: novelvideo.api.routes.scripts"]
        Gen["Generation: novelvideo.generators"]
    end
    
    Char --> Gen
    Scene --> Gen
    Prop --> Gen
    
    Ingest --> Script
    Script --> Gen
    
    Gen -- "Commit Candidate" --> Slot["Mainline Slot (committed_slot_url)"]
```
**Sources:** `[src/novelvideo/cognee/pipeline.py:1-20]()`, `[src/novelvideo/api/routes/characters.py:1-20]()`, `[frontend/src/features/canvas/domain/assetDrag.ts:75-78]()`, `[src/novelvideo/generators/image_generator.py:1-30]()`

---

## Glossary Table

| Term | Implementation / Class | Purpose |
|:---|:---|:---|
| **Asset Drag Payload** | `CanvasAssetDragPayload` | Serialized data for dragging items from sidebar to canvas. `[frontend/src/features/canvas/domain/assetDrag.ts:21-56]()` |
| **Beat Workbench** | `VideoPane`, `ScriptEditor` | UI components for per-beat production. `[frontend/src/components/episode/beat-workbench/video-pane.tsx:1-50]()` |
| **Task Runner** | `novelvideo.task_backend.runner` | In-process (CE) execution of long-running AI jobs. `[pyproject.toml:58-58]()` |
| **Director Stage** | `DirectorStageManifest` | JSON structure defining 3D scene cameras and objects. `[frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:41-44]()` |
| **Skill Registry** | `getSkillRegistry` | Mapping of node types to backend generation capabilities. `[frontend/src/features/canvas/Canvas.tsx:43-45]()` |

**Sources:** `[frontend/src/features/canvas/domain/assetDrag.ts:21-56]()`, `[frontend/src/components/episode/beat-workbench/video-pane.tsx:1-50]()`, `[frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:41-44]()`, `[frontend/src/features/canvas/Canvas.tsx:43-45]()`