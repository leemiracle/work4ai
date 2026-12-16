<!-- source: DeepWiki mcp.deepwiki.com · repo Forget-C/Jellyfish · page 3 AI Skills & Agent Pipeline · fetched 2026-11-12 -->

# AI Skills & Agent Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/chains/agents/__init__.py
- backend/app/core/skills_runtime/__init__.py
- backend/skills/README.md
- backend/skills/film_entity_extractor.md
- backend/skills/film_shotlist_storyboarder.md
- backend/tests/test_skills_integration.py
- backend/tests/test_skills_runtime_runners.py
- backend/tests/test_skills_runtime_tasks.py

</details>



The AI Skills & Agent Pipeline is the core intelligence layer of Jellyfish. It transforms raw narrative text into structured cinematic data and visual assets. This system is built on a "Skill" abstraction that decouples prompt engineering and schema definition from the execution logic of LangChain agents and the asynchronous task management system.

## Skills Framework & Registry

A **Skill** in Jellyfish is a combination of a `PromptTemplate` and a Pydantic `BaseModel` that defines the expected structured output. All available skills are centralized in the `SKILL_REGISTRY`.

### Skill Registration
The `SKILL_REGISTRY` serves as a lookup table for the system to identify which prompt and output schema to use for a specific operation [backend/app/core/skills_runtime/__init__.py:40-47]().

| Skill ID | Prompt Template | Output Schema |
| :--- | :--- | :--- |
| `film_entity_extractor` | `FILM_ENTITY_EXTRACTION_PROMPT` | `FilmEntityExtractionResult` |
| `film_shotlist` | `FILM_SHOTLIST_PROMPT` | `FilmShotlistResult` |
| `shot_first_frame_prompt` | `SHOT_FIRST_FRAME_PROMPT` | `ShotFramePromptResult` |
| `shot_last_frame_prompt` | `SHOT_LAST_FRAME_PROMPT` | `ShotFramePromptResult` |
| `shot_key_frame_prompt` | `SHOT_KEY_FRAME_PROMPT` | `ShotFramePromptResult` |

### SkillAgentBase
The `SkillAgentBase` class provides the foundational logic for loading a skill from the registry, formatting prompts with input variables, and parsing LLM responses into structured objects [backend/app/chains/agents/base.py:3-4](). It supports both synchronous `extract`/`generate` and asynchronous `aextract`/`agenerate` patterns [backend/tests/test_skills_runtime_runners.py:95-116]().

**Sources:** [backend/app/core/skills_runtime/__init__.py:40-47](), [backend/app/chains/agents/__init__.py:1-4](), [backend/skills/README.md:21-32]().

## Extraction Skills: Entity & Shotlist

Extraction skills are responsible for "Natural Language Processing" (NLP) tasks that convert novel text into the project's relational database entities.

*   **Film Entity Extractor**: Identifies characters, locations, and props from text chunks while maintaining `EvidenceSpan` traceability back to the source [backend/skills/film_entity_extractor.md:1-6]().
*   **Film Shotlist Storyboarder**: Breaks down narrative scenes into individual shots, assigning technical attributes like `ShotType` (e.g., MCU, LS), `CameraAngle`, and `CameraMovement` [backend/skills/film_shotlist_storyboarder.md:1-12]().

For a deep dive into prompt design, schema validation, and evidence tracking, see **[Extraction Skills: Entity & Shotlist](#3.1)**.

**Sources:** [backend/skills/film_entity_extractor.md:21-27](), [backend/skills/film_shotlist_storyboarder.md:22-29]().

## Image & Video Generation Agents

Generation agents handle the "Visual Space" of the pipeline. Unlike extraction agents that return structured data, these agents primarily produce visual prompts or trigger external generative APIs.

*   **Asset Generators**: Specialized agents for `Actor`, `Prop`, `Scene`, and `Costume` images [backend/skills/README.md:11-15]().
*   **Shot Frame Agents**: Generate optimized prompts for the first, last, and key frames of a shot to ensure visual consistency during video generation [backend/app/chains/agents/shot_frame_prompt_agents.py:5-9]().

For details on reference image resolution and asset persistence, see **[Image & Video Generation Agents](#3.2)**.

**Sources:** [backend/skills/README.md:55-70](), [backend/app/core/skills_runtime/__init__.py:30-36]().

## Task Manager & Async Execution

Because AI generation (especially video and high-res images) is time-consuming, Jellyfish uses a `TaskManager` to handle long-running operations.

*   **Task Wrapping**: Skills are wrapped in `BaseTask` implementations (e.g., `FilmEntityExtractionTask`) [backend/app/core/tasks/extra_tasks.py:8-8]().
*   **Lifecycle**: Tasks transition through states (Pending, Running, Done, Error) and are tracked via a `TaskStore` [backend/tests/test_skills_runtime_tasks.py:35-48]().
*   **Binding**: The `GenerationTaskLink` associates an background task ID with a specific database entity (like a `Shot` or `Asset`) [backend/app/core/tasks/extra_tasks.py:8-8]().

For details on polling vs. streaming and task storage implementations, see **[Task Manager & Async Execution](#3.3)**.

**Sources:** [backend/tests/test_skills_runtime_tasks.py:27-48](), [backend/app/core/tasks/extra_tasks.py:8-8]().

## Pipeline Architecture Diagrams

### From Text to Structured Entities
This diagram shows how natural language novel text is transformed into code entities via the `SkillAgentBase` and `SKILL_REGISTRY`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel Text Chunks"]
        B["System Prompts (Markdown)"]
    end

    subgraph "Code Entity Space"
        C["FilmEntityExtractor (Agent)"]
        D["SKILL_REGISTRY"]
        E["FilmEntityExtractionResult (Pydantic)"]
        F["SQLAlchemy Models (Character, Location, Prop)"]
    end

    A --> C
    B --> D
    D -- "loads prompt/schema" --> C
    C -- "parses JSON to" --> E
    E -- "persisted as" --> F
```
**Sources:** [backend/app/core/skills_runtime/__init__.py:40-47](), [backend/skills/film_entity_extractor.md:43-48](), [backend/app/chains/agents/extra_agents.py:4-4]().

### Async Task Execution Flow
This diagram illustrates the bridge between a user request and the background execution of an AI Skill.

```mermaid
graph TD
    subgraph "API Layer"
        R["FastAPI Route"]
    end

    subgraph "Execution Pipeline"
        TM["TaskManager"]
        T["FilmShotlistTask (BaseTask)"]
        A["FilmShotlistStoryboarder (Agent)"]
    end

    subgraph "Data Persistence"
        TS["SqlAlchemyTaskStore"]
        DB["PostgreSQL / SQLite"]
    end

    R -- "submit_task()" --> TM
    TM -- "persist state" --> TS
    TM -- "run()" --> T
    T -- "invoke" --> A
    A -- "update result" --> T
    T -- "mark done" --> TS
    TS --> DB
```
**Sources:** [backend/tests/test_skills_runtime_tasks.py:51-63](), [backend/app/core/tasks/extra_tasks.py:8-8]().

---

