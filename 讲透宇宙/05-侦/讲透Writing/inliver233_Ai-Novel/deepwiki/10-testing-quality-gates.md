<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 10 Testing & Quality Gates · fetched 2026-11-12 -->

# Testing & Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/requirements-dev.txt
- backend/ruff.toml
- backend/scripts/run_quality_gate.py
- backend/tests/test_chapter_generate_stream_keepalive.py
- backend/tests/test_chapters_meta_contract.py
- backend/tests/test_gate_runner.py
- backend/tests/test_rbac_project_memberships.py
- backend/tests/test_sqlite_datetime_compat.py
- frontend/src/components/writing/ChapterListPanel.tsx
- frontend/src/components/writing/ChapterVirtualList.tsx
- frontend/src/components/writing/chapterVirtualList.test.ts

</details>



The Ai-Novel codebase implements a multi-layered testing strategy designed to ensure reliability across its FastAPI backend and React frontend. The suite includes 142 backend tests covering API contracts, RBAC, and database compatibility, alongside frontend unit tests for complex UI logic like virtualized lists and state models.

## Backend Testing Infrastructure

The backend test suite leverages `unittest` and `FastAPI.testclient` to validate the system. A critical component of this infrastructure is the use of an in-memory SQLite database for rapid test execution, which requires specific handling for cross-database compatibility (e.g., datetime normalization).

### Key Backend Testing Components
*   **In-Memory Database**: Tests utilize `sqlite:///:memory:` with a `StaticPool` to ensure a clean state for every test case [backend/tests/test_rbac_project_memberships.py:56-60]().
*   **Datetime Compatibility**: Because SQLite stores datetimes as strings, the suite includes explicit checks to ensure `SQLAlchemy` models correctly normalize these to UTC `timezone` objects [backend/tests/test_sqlite_datetime_compat.py:51-64]().
*   **SSE & Keepalives**: Specialized tests validate that long-running LLM calls emit heartbeats via `stream_blocking_call_with_heartbeat` to prevent proxy timeouts [backend/tests/test_chapter_generate_stream_keepalive.py:10-29]().
*   **RBAC Validation**: Tests simulate different user roles (`owner`, `editor`, `viewer`) using a custom middleware to verify that permissions are strictly enforced across project and chapter endpoints [backend/tests/test_rbac_project_memberships.py:26-51]().

For details, see [Backend Test Patterns](#10.1).

### System Integration Diagram
The following diagram illustrates how the test environment bridges natural language requirements to code entities.

**Test Environment Mapping**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["Only editors can write"]
        R2["Keep connection alive"]
        R3["Consistent timestamps"]
    end

    subgraph "Code Entity Space"
        E1["TestProjectMembershipRbac"]
        E2["stream_blocking_call_with_heartbeat"]
        E3["TestSQLiteDatetimeCompat"]
        
        M1["ProjectMembership"]
        M2["sse_heartbeat"]
        M3["utc_now"]
    end

    R1 -.-> E1
    E1 --> M1
    R2 -.-> E2
    E2 --> M2
    R3 -.-> E3
    E3 --> M3
```
Sources: [backend/tests/test_rbac_project_memberships.py:54-55](), [backend/tests/test_chapter_generate_stream_keepalive.py:6-6](), [backend/tests/test_sqlite_datetime_compat.py:18-18]()

---

## Frontend Testing Patterns

The frontend utilizes `Vitest` for unit testing, focusing on high-complexity logic such as the chapter virtualization engine and data models.

### Core Frontend Test Areas
*   **Virtualization Logic**: The `ChapterVirtualList` uses helper functions to calculate the visible window of chapters. Tests verify that `getChapterVirtualWindow` correctly handles overscan and clamps ranges when the list size changes [frontend/src/components/writing/chapterVirtualList.test.ts:6-37]().
*   **Scroll Management**: Tests ensure that `getChapterScrollTopForIndex` accurately calculates scroll positions to reveal active chapters above or below the current viewport [frontend/src/components/writing/chapterVirtualList.test.ts:66-84]().
*   **Model Validation**: Logic for writing pages and outline generation is covered by model tests to ensure state transitions are deterministic.

For details, see [Frontend Test Patterns](#10.2).

---

## Quality Gates & Automation

The project employs a "Quality Gate" runner to enforce code standards before merging. This is managed via `run_quality_gate.py`, which orchestrates compilation, linting, and security guards.

### Quality Gate Pipeline
1.  **Compilation**: `compileall` is run across `app`, `tests`, and `scripts` to catch syntax errors [backend/scripts/run_quality_gate.py:19-19]().
2.  **Linting**: `ruff` is used for high-performance linting and formatting checks [backend/scripts/run_quality_gate.py:20-20]().
3.  **Security Guards**: Custom scripts in `scripts/guards/run.py` perform specialized project-level checks [backend/scripts/run_quality_gate.py:21-21]().

**Quality Gate Execution Flow**
```mermaid
graph LR
    subgraph "scripts/run_gate.py"
        G1["build_layers"]
        G2["layer_coverage"]
    end

    subgraph "Quality Layers"
        L1["smoke"]
        L2["contract"]
        L3["full"]
    end

    subgraph "Execution Entities"
        E1["backend-quality"]
        E2["playwright-api-contracts"]
        E3["playwright-full-regression"]
    end

    G1 --> L1 & L2 & L3
    L1 --> E1
    L2 --> E2
    L3 --> E3
```
Sources: [backend/tests/test_gate_runner.py:12-14](), [backend/scripts/run_quality_gate.py:12-22]()

### Configuration
The project uses `ruff.toml` to define linting rules, targeting Python 3.11 with a 120-character line limit [backend/ruff.toml:1-5](). Development dependencies are tracked in `requirements-dev.txt` [backend/requirements-dev.txt:1-2]().

Sources: [backend/scripts/run_quality_gate.py:1-27](), [backend/tests/test_gate_runner.py:1-82](), [backend/ruff.toml:1-7](), [backend/requirements-dev.txt:1-4]()

---

