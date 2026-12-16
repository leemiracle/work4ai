<!-- source: DeepWiki mcp.deepwiki.com · repo 869413421/ai-moive-studio · page 8 Testing & Quality Assurance · fetched 2026-11-12 -->

# Testing & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/docs/async_processing_setup_guide.md
- backend/migrations/versions/029_set_null_on_delete_for_generation_history_api_key.py
- backend/src/api/schemas/movie.py
- backend/src/assistant/agent_factory.py
- backend/src/assistant/service.py
- backend/src/assistant/tools/canvas_tools.py
- backend/src/assistant/workflow_service.py
- backend/src/models/movie.py
- backend/src/services/__init__.py
- backend/src/services/visual_identity_service.py
- backend/src/tasks/__init__.py
- backend/tests/conftest.py
- backend/tests/integration/test_api_key_deletion.py
- backend/tests/integration/test_projects.py
- backend/tests/integration/test_upload.py
- backend/tests/test_async_file_processing.py
- backend/tests/test_validation_script.py
- backend/tests/unit/test_canvas_assistant_agent_factory.py
- backend/tests/unit/test_canvas_assistant_service.py
- backend/tests/unit/test_canvas_assistant_tools.py
- backend/tests/unit/test_canvas_assistant_workflow_service.py
- frontend/package-lock.json
- frontend/src/components/canvas/assistant/CanvasAssistantHeader.vue
- frontend/src/composables/useCanvasAssistantTimeline.js
- frontend/src/main.js
- frontend/src/tests/unit/components/canvas/KonvaCanvasStage.test.js
- frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js
- frontend/src/tests/unit/services/canvasAssistant.test.js
- frontend/src/tests/unit/stores/auth.test.js
- specs/001-aicg-platform/tasks.md

</details>



This page provides a high-level overview of the testing infrastructure and quality assurance patterns used in the AICON platform. The project employs a multi-layered testing strategy, covering backend logic with `pytest` and frontend behavior with `Vitest`.

## Backend Test Infrastructure

The backend testing environment is built on **pytest**, utilizing asynchronous fixtures to manage database sessions and external service mocks. Tests are categorized into unit tests for isolated logic and integration tests for API endpoints and complex service workflows.

### Key Backend Testing Components
*   **Fixtures & Configuration**: Centralized in `backend/tests/conftest.py` (), providing `AsyncSession` instances and mocked storage clients.
*   **Unit Tests**: Focused on specific logic such as the `TextParser`, `CustomProvider` implementations, and the `CanvasAssistant` logic [backend/tests/unit/test_canvas_assistant_agent_factory.py:15-40]().
*   **Integration Tests**: Validate full API cycles, such as project creation [backend/tests/integration/test_projects.py](), file uploads [backend/tests/integration/test_upload.py](), and API key lifecycle management [backend/tests/integration/test_api_key_deletion.py]().
*   **Quality Metrics**: The `specs/001-aicg-platform/tasks.md` tracks testing progress, showing a 100% completion rate for Phase 1 and 2 infrastructure tests [specs/001-aicg-platform/tasks.md:68-74]().

For detailed implementation details, see **[Backend Tests](#8.1)**.

### Backend Testing Entities
The following diagram maps backend testing concepts to specific code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database State Management"]
        B["AI Agent Logic Validation"]
        C["API Endpoint Security"]
    end

    subgraph "Code Entity Space"
        A --> DB["backend/tests/conftest.py"]
        B --> AG["CanvasAssistantAgentFactory"]
        C --> AT["backend/tests/integration/test_auth.py"]
        
        DB -- "provides" --> AS["AsyncSession"]
        AG -- "tested in" --> UT["test_canvas_assistant_agent_factory.py"]
    end
```
**Sources:** [backend/tests/conftest.py](), [backend/tests/unit/test_canvas_assistant_agent_factory.py:9-11](), [backend/tests/integration/test_auth.py:129-129]()

---

## Frontend Test Infrastructure

The frontend uses **Vitest** as its primary test runner, focusing on unit testing for Vue composables, Pinia stores, and utility functions.

### Key Frontend Testing Areas
*   **Composables**: Testing reactive logic in `useCanvasEditor`, `useCanvasGeneration`, and the complex timeline reduction logic in `useCanvasAssistantTimeline` [frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js:8-51]().
*   **Store Testing**: Validating state transitions in `auth` and `projects` stores [frontend/src/tests/unit/stores/auth.test.js]().
*   **Service Validation**: Ensuring SSE (Server-Sent Events) parsing from the `canvasAssistant` service correctly updates the UI state [frontend/src/tests/unit/services/canvasAssistant.test.js]().
*   **UI Components**: Using `jsdom` environments to test component rendering and event emission for critical elements like the `KonvaCanvasStage` [frontend/src/tests/unit/components/canvas/KonvaCanvasStage.test.js]().

For detailed implementation details, see **[Frontend Tests](#8.2)**.

### Frontend Testing Entities
The following diagram maps frontend testing concepts to specific code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["State Management Tests"]
        B["Streaming UI Logic"]
        C["Canvas Rendering Logic"]
    end

    subgraph "Code Entity Space"
        A --> PS["Pinia Stores"]
        B --> TL["useCanvasAssistantTimeline"]
        C --> KC["KonvaCanvasStage"]
        
        PS -- "verified by" --> ST["auth.test.js"]
        TL -- "verified by" --> TT["useCanvasAssistantTimeline.test.js"]
        KC -- "verified by" --> CT["KonvaCanvasStage.test.js"]
    end
```
**Sources:** [frontend/src/tests/unit/stores/auth.test.js](), [frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js:6-6](), [frontend/src/tests/unit/components/canvas/KonvaCanvasStage.test.js]()

---

## Core Test Patterns

### Canvas & Assistant Testing
Testing the `CanvasAssistant` involves mocking the `BaseChatModel` from LangChain to simulate tool calls and agent responses. Tests verify that the `AgentFactory` correctly binds tools without corrupting the `AsyncSession` [backend/tests/unit/test_canvas_assistant_agent_factory.py:15-23]().

### AI Provider Testing
Provider tests focus on the `ProviderFactory` and individual implementations (e.g., `SiliconFlow`, `CustomProvider`). They ensure that prompt normalization and image/video generation calls handle retries and backoff correctly [backend/src/services/visual_identity_service.py:125-127]().

### Authentication & Security
Integration tests verify the JWT flow, ensuring that `AuthGuard` and backend middleware correctly restrict access to protected resources like projects and API keys [specs/001-aicg-platform/tasks.md:15-22]().

**Sources:** [backend/tests/unit/test_canvas_assistant_agent_factory.py:15-40](), [backend/src/assistant/agent_factory.py:9-13](), [backend/src/services/visual_identity_service.py:125-130](), [specs/001-aicg-platform/tasks.md:15-22]()

---

