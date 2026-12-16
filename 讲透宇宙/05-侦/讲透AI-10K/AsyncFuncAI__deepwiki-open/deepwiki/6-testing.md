<!-- source: DeepWiki mcp.deepwiki.com · repo AsyncFuncAI/deepwiki-open · page 6 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/__init__.py](tests/__init__.py)
- [tests/run_tests.py](tests/run_tests.py)

</details>



Overview of the test suite structure, how to run tests, and what each category covers. DeepWiki-Open employs a multi-tiered testing strategy to ensure the reliability of its RAG pipeline, LLM integrations, and API endpoints [tests/README.md:3-17](). The test suite is organized into three primary categories: unit tests for isolated component logic, integration tests for end-to-end data flows, and API tests for HTTP/WebSocket interface validation [tests/README.md:5-17]().

### Test Suite Structure

The testing infrastructure is centered around the `tests/` directory, which uses a specialized runner (`tests/run_tests.py`) to manage environment variables and dependency checks [tests/README.md:16](), [tests/run_tests.py:1-182]().

| Category | Directory | Focus | Speed |
| :--- | :--- | :--- | :--- |
| **Unit** | `tests/unit/` | Isolated logic (e.g., response parsing, embedders) | Fast (<1s) [tests/README.md:70-75]() |
| **Integration** | `tests/integration/` | Multi-component workflows (e.g., RAG pipeline) | Medium (1-10s) [tests/README.md:76-81]() |
| **API** | `tests/api/` | REST endpoints and WebSocket connectivity | Slow (5-30s) [tests/README.md:82-87]() |

**Test-to-Code Entity Mapping**

This diagram illustrates how the test categories map to backend code entities and the specific systems they validate.

```mermaid
graph TD
    subgraph "Natural_Language_Test_Space"
        UNIT["tests/unit/"]
        INT["tests/integration/"]
        API_T["tests/api/"]
    end

    subgraph "Code_Entity_Space"
        GOOGLE_EMB["GoogleEmbedderClient"]
        RAG_SYS["api/rag/rag.py"]
        FASTAPI["api/main.py"]
        WS_CHAT["/ws/chat"]
        RUN_TESTS["tests/run_tests.py"]
    end

    UNIT -.->|"Validates parsing in"| GOOGLE_EMB
    INT -.->|"Exercises"| RAG_SYS
    INT -.->|"Uses"| GOOGLE_EMB
    API_T -.->|"Requests to"| FASTAPI
    API_T -.->|"Connects to"| WS_CHAT
    RUN_TESTS -.->|"Orchestrates"| UNIT
```
Sources: [tests/README.md:5-17](), [tests/README.md:70-87](), [tests/run_tests.py:1-182]()

### Execution Orchestration

The project provides a unified test runner, `tests/run_tests.py`, which automates environment validation and test execution [tests/run_tests.py:1-182]().

#### Environment Validation
Before running tests, the environment check verifies local setup parameters such as `GOOGLE_API_KEY`, `OPENAI_API_KEY`, and required packages like `adalflow` and `google-generativeai` [tests/run_tests.py:91-141]().

#### Running Tests
Tests can be executed globally or filtered by category using CLI flags defined in the runner [tests/run_tests.py:142-180]().

```bash
# Run all tests
python tests/run_tests.py

# Run specific categories
python tests/run_tests.py --unit
python tests/run_tests.py --integration
python tests/run_tests.py --api
```
Sources: [tests/README.md:20-40](), [tests/run_tests.py:1-182]()

### Test Categories

#### Unit & Backend Tests
Unit tests focus on individual component reliability without requiring external network calls where possible. This includes validating embedder response parsing and specific fixes for embedding structures in `tests/unit/` [tests/README.md:9-11](). Backend tests extend this to cover configuration fixtures, Pydantic schemas, wiki task lifecycle management, and core services.

For details, see [Unit & Backend Tests](#6.1).

#### Integration & API Tests
Integration tests exercise the full RAG pipeline, involving the interaction between embedders, vector databases, and retrieval logic, primarily via `tests/integration/test_full_integration.py` [tests/README.md:12-13](). API tests in `tests/api/test_api.py` require a running FastAPI server to validate HTTP status codes, JSON response schemas, and WebSocket stream integrity [tests/README.md:14-15]().

For details, see [Integration & API Tests](#6.2).

**System Interaction Flow in Tests**

This diagram shows how the testing infrastructure interacts with the environment and the codebase.

```mermaid
sequenceDiagram
    participant Runner as "run_tests.py"
    participant Unit as "tests/unit/"
    participant Integration as "tests/integration/"
    participant API as "tests/api/"
    participant Server as "api/main.py"

    Runner->>Runner: "check_environment()"
    Note over Runner, API: "Test Execution Phase"
    Runner->>Unit: "Test isolated logic (Embedders)"
    Runner->>Integration: "Exercises RAG Pipeline"
    Note over Integration, Server: "Requires active LLM/Embedder Provider"
    Runner->>API: "Requests to endpoints"
    API->>Server: "HTTP/WS Requests (routers/)"

    Note right of Runner: "Aggregates Results"
```
Sources: [tests/README.md:55-87](), [tests/run_tests.py:1-182]()

---

