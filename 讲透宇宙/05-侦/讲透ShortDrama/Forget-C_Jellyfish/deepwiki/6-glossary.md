<!-- source: DeepWiki mcp.deepwiki.com · repo Forget-C/Jellyfish · page 6 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/app/api/v1/routes/studio/__init__.py
- backend/app/api/v1/routes/studio/assets.py
- backend/app/api/v1/routes/studio/cast.py
- backend/app/api/v1/routes/studio/image_tasks.py
- backend/app/api/v1/routes/studio/shots.py
- backend/app/core/skills_runtime/__init__.py
- backend/app/core/task_manager/__init__.py
- backend/app/core/task_manager/manager.py
- backend/app/core/task_manager/stores.py
- backend/app/core/task_manager/strategies.py
- backend/app/core/task_manager/types.py
- backend/app/models/__init__.py
- backend/app/models/llm.py
- backend/app/models/studio.py
- backend/app/models/task.py
- backend/app/schemas/studio/cast.py
- backend/app/schemas/studio/prompts.py
- backend/app/schemas/studio/shots.py
- backend/skills/README.md
- backend/skills/film_entity_extractor.md
- backend/skills/film_shotlist_storyboarder.md
- backend/tests/test_skills_integration.py
- backend/tests/test_skills_runtime_runners.py
- backend/tests/test_skills_runtime_tasks.py
- backend/tests/test_studio_prompts_categories.py
- docs/img/logo.svg
- docs/img/project.png
- front/src/pages/aiStudio/assets/tabs/ActorsTab.tsx
- front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx
- front/src/pages/aiStudio/assets/tabs/CostumesTab.tsx
- front/src/pages/aiStudio/assets/tabs/PropsTab.tsx
- front/src/pages/aiStudio/assets/tabs/ScenesTab.tsx
- front/src/pages/aiStudio/chapter/ChapterPrep.tsx
- front/src/pages/aiStudio/chapter/components/ChapterRawTextEditorModal.tsx

</details>



This page defines the technical terminology, domain-specific concepts, and Chinese film industry jargon used throughout the Jellyfish AI Short Drama Studio codebase.

## 1. Core Domain Entities

These terms represent the primary data hierarchy within the studio.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Project (项目)** | The top-level container for a short drama series. Defines global styles and random seeds to ensure consistency. | `Project` [backend/app/models/studio.py:180-203]() |
| **Chapter (章节/集)** | A single episode or chapter within a project. Contains the script (raw/condensed) and resulting shots. | `Chapter` [backend/app/models/studio.py:242-260]() |
| **Shot (镜头/分镜)** | The smallest unit of production. Represents a single camera take with specific visual and audio properties. | `Shot` [backend/app/models/studio.py:295-310]() |
| **Asset (资产)** | Reusable visual elements including Actors, Scenes, Props, and Costumes. | `ActorImage`, `Scene`, `Prop`, `Costume` [backend/app/models/studio.py:8-9]() |

### Data Hierarchy Diagram
The following diagram illustrates the relationship between high-level project concepts and the underlying SQLAlchemy models.

"Project Data Hierarchy"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Drama Series"]
        B["Episode"]
        C["Storyboard"]
        D["Visual Assets"]
    end

    subgraph "Code Entity Space (SQLAlchemy Models)"
        A --> Project["class Project (projects)"]
        B --> Chapter["class Chapter (chapters)"]
        C --> Shot["class Shot (shots)"]
        D --> Assets["ActorImage, Scene, Prop, Costume"]
    end

    Project -- "1:N" --> Chapter
    Chapter -- "1:N" --> Shot
    Project -- "1:N" --> Assets
    Shot -- "Link Tables" --> Assets
```
Sources: [backend/app/models/studio.py:180-310](), [backend/app/models/__init__.py:9-37]()

---

## 2. Film Industry Jargon (Camera & Composition)

Jellyfish uses standard cinematography terms to control AI generation. These are mapped to specific Enums in the backend.

### Camera Shot Type (景别)
Defines the distance between the camera and the subject.
*   **ECU (大特写)**: Extreme Close-Up.
*   **CU (特写)**: Close-Up.
*   **MCU (中近景)**: Medium Close-Up.
*   **MS (中景)**: Medium Shot.
*   **MLS (中远景)**: Medium Long Shot.
*   **LS (远景)**: Long Shot.
*   **ELS (大远景)**: Extreme Long Shot.
*   **Source**: `CameraShotType` [backend/app/models/studio.py:71-80]()

### Camera Angle (机位角度)
*   **Eye Level (平视)**: Neutral height.
*   **High Angle (俯拍)**: Camera looks down.
*   **Low Angle (仰拍)**: Camera looks up.
*   **Bird Eye (鸟瞰)**: Directly from above.
*   **Dutch (荷兰式)**: Tilted horizon.
*   **Over Shoulder (过肩)**: Looking over a character's shoulder.
*   **Source**: `CameraAngle` [backend/app/models/studio.py:83-92]()

### Camera Movement (运镜)
*   **Pan (平移)**: Horizontal rotation.
*   **Tilt (倾斜)**: Vertical rotation.
*   **Dolly In/Out (推/拉)**: Physical camera movement toward/away from subject.
*   **Track (轨道)**: Moving alongside the subject.
*   **Source**: `CameraMovement` [backend/app/models/studio.py:94-108]()

---

## 3. AI & Task System Concepts

### Skill (技能)
A "Skill" is a packaged LLM capability consisting of a `PromptTemplate` and a Pydantic output schema.
*   **Implementation**: Registered in the `SKILL_REGISTRY`.
*   **Examples**: `film_entity_extractor`, `film_shotlist`.
*   **Source**: `SKILL_REGISTRY` [backend/app/core/skills_runtime/__init__.py:41-47]()

### Generation Task Link
A bridge entity that connects a generic background `GenerationTask` to a specific business entity (e.g., linking an image generation task to a `ShotFrameImage`).
*   **Source**: `GenerationTaskLink` [backend/app/models/task_links.py:45]()

### Task Manager Flow
The `TaskManager` handles asynchronous execution of AI skills and asset generation.

"Task Execution Flow"
```mermaid
sequenceDiagram
    participant API as "StudioImageTaskRequest (API)"
    participant TM as "TaskManager"
    participant Store as "SqlAlchemyTaskStore"
    participant Agent as "ImageGenerationTask"

    API->>TM: submit(task_input)
    TM->>Store: create_task(status=pending)
    TM->>Agent: run(input)
    Agent-->>TM: result (URL/Base64)
    TM->>Store: update_task(status=ready, result)
    TM->>API: return task_id
```
Sources: [backend/app/api/v1/routes/studio/image_tasks.py:53-74](), [backend/app/core/task_manager/manager.py:20]()

---

## 4. Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VFX** | Visual Effects | Particles, fog, magic, etc. [backend/app/models/studio.py:162-178]() |
| **LLM** | Large Language Model | Used for script analysis and prompt generation. |
| **S3** | Simple Storage Service | The protocol used for object storage (images/videos). [backend/app/core/storage.py:18]() |
| **ORM** | Object-Relational Mapping | SQLAlchemy classes mapping to DB tables. |
| **MSW** | Mock Service Worker | Frontend tool for intercepting API calls during dev. [front/src/mocks/data.ts:40]() |

---

## 5. Frontend Specific Concepts

### Chapter Prep (章节准备)
A multi-step wizard in the UI that handles the transition from raw script text to structured storyboard data.
*   **Steps**: Script Ingestion → Entity Extraction → Asset Drafts → Storyboard Generation.
*   **Source**: `ChapterPrep` [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:181]()

### Workbench (工作台)
The main editing interface for a Project or Chapter.
*   **Project Workbench**: High-level dashboard.
*   **Chapter Studio**: The "Three-column" layout for editing shots. [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:33]()

### Asset Type Tab
A generic UI component used to provide CRUD operations for different asset types (Actors, Scenes, etc.).
*   **Source**: `AssetTypeTab` [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:44]()

Sources: [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:1-181](), [front/src/pages/aiStudio/assets/tabs/ActorsTab.tsx:1-42]()