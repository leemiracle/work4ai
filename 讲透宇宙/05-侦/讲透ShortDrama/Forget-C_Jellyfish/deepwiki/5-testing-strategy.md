<!-- source: DeepWiki mcp.deepwiki.com · repo Forget-C/Jellyfish · page 5 Testing Strategy · fetched 2026-11-12 -->

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/skills_runtime/__init__.py
- backend/app/core/skills_runtime/film_entity_extractor.py
- backend/app/core/skills_runtime/film_shotlist_storyboarder.py
- backend/app/core/skills_runtime/schemas.py
- backend/skills/README.md
- backend/skills/film_entity_extractor.md
- backend/skills/film_shotlist_storyboarder.md
- backend/tests/conftest.py
- backend/tests/test_skills_integration.py
- backend/tests/test_skills_runtime_runners.py
- backend/tests/test_skills_runtime_tasks.py
- backend/tests/test_task_manager.py

</details>



The Jellyfish codebase employs a multi-tiered testing strategy to ensure the reliability of its AI-driven film production pipeline. This approach spans from low-level unit tests of core logic to high-level integration tests involving real Large Language Models (LLMs) and frontend service mocking.

## Overview of Testing Tiers

The testing infrastructure is designed to balance execution speed with real-world accuracy. The strategy is divided into four primary layers:

1.  **Backend Unit Tests (Mock Agents)**: Tests individual components like `FilmEntityExtractor` or `FilmShotlistStoryboarder` by replacing the LLM with a `RunnableLambda` that returns predefined `AIMessage` content [backend/tests/test_skills_runtime_runners.py:20-32]().
2.  **Integration Tests (Mock LLM)**: Tests the full skill pipeline (Prompt → Agent → Parser) using realistic JSON responses but without calling external APIs [backend/tests/test_skills_integration.py:42-45]().
3.  **Real LLM Integration Tests**: Validates the effectiveness of prompts against actual providers (e.g., OpenAI). These are marked with `@pytest.mark.integration` and require an `OPENAI_API_KEY` [backend/tests/test_skills_integration.py:210-215]().
4.  **Frontend Mocking (MSW)**: Uses Mock Service Worker to simulate backend API responses, allowing UI development and testing in isolation from the FastAPI server.

### System Test Flow: Natural Language to Code Validation

The following diagram illustrates how natural language requirements (Skills) are validated through the code's testing infrastructure.

**Skill Validation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Skill Docs (.md)"] -- "Defines" --> B["Prompt Templates"]
    end

    subgraph "Code Entity Space"
        B -- "Injected into" --> C["SkillAgentBase"]
        C -- "Produces" --> D["Pydantic Schemas"]
        
        subgraph "Testing Infrastructure"
            E["test_skills_runtime_runners.py"] -- "Unit Tests" --> C
            F["test_skills_integration.py"] -- "Integration Tests" --> C
            G["test_task_manager.py"] -- "Async Logic" --> H["TaskManager"]
        end
    end

    E -- "Uses" --> I["RunnableLambda (Mock)"]
    F -- "Uses" --> J["ChatOpenAI (Real)"]
```
Sources: [backend/tests/test_skills_runtime_runners.py:1-15](), [backend/tests/test_skills_integration.py:1-15](), [backend/tests/test_task_manager.py:10-18]()

---

## Backend Testing

The backend uses `pytest` as its primary test runner. A central `conftest.py` provides a `client` fixture for `TestClient` based integration tests [backend/tests/conftest.py:11-14]().

### Skill and Agent Testing
The system tests the `SKILL_REGISTRY` components by ensuring that prompts and output models (like `FilmEntityExtractionResult`) correctly interact with the agents [backend/app/core/skills_runtime/__init__.py:41-47](). 

*   **Task Runners**: Tests in `test_skills_runtime_tasks.py` verify that `FilmEntityExtractionTask` and `FilmShotlistTask` correctly manage state, progress, and error recording [backend/tests/test_skills_runtime_tasks.py:27-81]().
*   **Task Manager**: The `TaskManager` is tested across different `DeliveryMode` types, including `async_polling` and `streaming`, using both `InMemoryTaskStore` and `SqlAlchemyTaskStore` [backend/tests/test_task_manager.py:44-148]().

For details on running these tests and configuring the environment, see **[Backend Testing](#5.1)**.

**Task Lifecycle Verification**
```mermaid
sequenceDiagram
    participant T as "test_task_manager.py"
    participant TM as "TaskManager"
    participant S as "SqlAlchemyTaskStore"
    participant DT as "DummyTask (BaseTask)"

    T->>TM: create(DummyTask, mode=async_polling)
    TM->>S: save_task_record()
    T->>TM: start(task_id)
    TM->>DT: run()
    DT-->>S: set_progress(100)
    DT-->>S: set_status(succeeded)
    T->>TM: get_status(task_id)
    TM-->>T: TaskStatus.succeeded
```
Sources: [backend/tests/test_task_manager.py:44-77](), [backend/app/core/task_manager/types.py:18-18]()

---

## Frontend Mocking

The frontend utilizes **Mock Service Worker (MSW)** to intercept network requests at the browser level. This allows the UI to be developed against stable "contract" data even when the backend is unavailable or the LLM is slow.

*   **Mock Data**: Located in `front/src/mocks/data.ts`, these objects mirror the Pydantic models used in the backend (e.g., `Character`, `Shot`, `Scene`).
*   **Handlers**: Defined in `front/src/mocks/handlers.ts`, these intercept specific API routes like `/api/v1/studio/projects`.
*   **Environment Control**: The mocking layer is toggled via the `VITE_USE_MOCK` environment variable.

For details on the MSW setup and data shapes, see **[Frontend Mocking with MSW](#5.2)**.

---

## Key Test Files

| File | Purpose | Key Symbols |
| :--- | :--- | :--- |
| `test_skills_runtime_runners.py` | Unit tests for extraction agents. | `FilmEntityExtractor`, `FilmShotlistStoryboarder` |
| `test_skills_integration.py` | Full pipeline and real LLM tests. | `TestRealLLMIntegration`, `ENTITY_RESPONSE_WITH_DATA` |
| `test_task_manager.py` | Tests async task orchestration. | `TaskManager`, `SqlAlchemyTaskStore`, `DeliveryMode` |
| `test_skills_runtime_tasks.py` | Tests specific AI task wrappers. | `FilmEntityExtractionTask`, `FilmShotlistTask` |

Sources: [backend/tests/test_skills_runtime_runners.py:9-12](), [backend/tests/test_skills_integration.py:138-142](), [backend/tests/test_task_manager.py:10-18](), [backend/tests/test_skills_runtime_tasks.py:7-8]()

---

