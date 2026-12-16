<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 10 Testing · fetched 2026-11-12 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/session_manager.py](dojoagents/agent/session_manager.py)
- [dojoagents/agent/session_models.py](dojoagents/agent/session_models.py)
- [dojoagents/agent/tool_result_artifacts.py](dojoagents/agent/tool_result_artifacts.py)
- [dojoagents/agent/tool_schema_hints.py](dojoagents/agent/tool_schema_hints.py)
- [dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts](dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts)
- [dojoagents/dashboard/web/src/agent/agentServerSessions.ts](dojoagents/dashboard/web/src/agent/agentServerSessions.ts)
- [dojoagents/dashboard/web/src/agent/useAgentSessions.ts](dojoagents/dashboard/web/src/agent/useAgentSessions.ts)
- [dojoagents/tools/code_execution_tool.py](dojoagents/tools/code_execution_tool.py)
- [dojoagents/tools/dojo_tools_stub.py](dojoagents/tools/dojo_tools_stub.py)
- [tests/dashboard/routers/test_chat_sessions.py](tests/dashboard/routers/test_chat_sessions.py)
- [tests/test_code_execution_ptc.py](tests/test_code_execution_ptc.py)
- [tests/test_dojo_agent_session_manager.py](tests/test_dojo_agent_session_manager.py)
- [tests/test_tool_schema_hints.py](tests/test_tool_schema_hints.py)

</details>



The DojoAgents test suite is designed to ensure the reliability of the agentic investment loop, financial data integrity, and the interactive dashboard. It utilizes a mirrored directory structure where tests for a specific module are located in a corresponding path within the `tests/` directory.

The codebase employs `pytest` and `pytest-asyncio` for backend verification and `Vitest` for frontend unit and integration testing.

## Backend Testing

Backend tests focus on the agent runtime, tool execution, and the FastAPI service layer. A key pattern is the use of **Fakes** and **Contract Tests** to verify that different storage implementations (e.g., File vs. Repository) behave identically.

### Key Backend Patterns
*   **Agent Loop Testing**: Verifies the multi-turn conversation logic, including how `AgentLoop` handles tool calls and streaming responses.
*   **Tool Execution & RPC**: Tests the `execute_code` tool and its Unix domain socket bridge to other tools. For example, `tests/test_code_execution_ptc.py` verifies that Python code executed in the sandbox can successfully call registered tools like `terminal` via RPC [tests/test_code_execution_ptc.py:21-34]().
*   **Session Management**: The `DojoAgentSessionManager` is tested for its ability to persist messages, export sessions to JSONL/Markdown, and rebuild visualization blocks from historical data [tests/test_dojo_agent_session_manager.py:17-64]().
*   **Schema & Artifacts**: Tests ensure that tool outputs are correctly hinted for the LLM and that large results are offloaded to the `ToolResultArtifactStore` [dojoagents/agent/tool_result_artifacts.py:16-22]().

### Backend Test Entities
| Entity | Responsibility | Source |
| :--- | :--- | :--- |
| `ToolExecutor` | Orchestrates the execution of one or more tool calls. | [dojoagents/tools/executor.py]() |
| `DojoAgentSessionManager` | Manages session lifecycle, persistence, and exports. | [dojoagents/agent/session_manager.py:144-164]() |
| `ToolResultArtifactStore` | Persists large tool outputs to disk to keep LLM context slim. | [dojoagents/agent/tool_result_artifacts.py]() |
| `SandboxPolicy` | Defines security constraints for code execution. | [dojoagents/tools/sandbox.py]() |

For detailed implementation patterns and mocking strategies, see **[Backend Test Patterns](#10.1)**.

**Sources:** [tests/test_code_execution_ptc.py:21-34](), [tests/test_dojo_agent_session_manager.py:17-64](), [dojoagents/agent/session_manager.py:144-164]().

---

## Frontend Testing

The frontend test suite, powered by **Vitest**, validates the React components and TypeScript utilities used in the `alphadojo-web` dashboard.

### Key Frontend Patterns
*   **Activity Timeline Rendering**: Tests the logic in `agentActivityTimeline.ts` that transforms raw server events (thought deltas, tool starts, tool results) into a visual sequence for the user.
*   **Session Hydration**: Verifies `useAgentSessions.ts` and `agentServerSessions.ts`, ensuring that local IndexedDB state correctly merges with incoming data from the FastAPI backend [dojoagents/dashboard/web/src/agent/useAgentSessions.ts:95-109]().
*   **Mock Data**: Uses `interactiveMockData.ts` to simulate complex financial responses (K-lines, portfolio allocations) without requiring a running backend.

### Frontend Test Mapping
The following diagram illustrates how frontend testing entities bridge the gap between UI logic and data synchronization.

**Frontend Synchronization Logic**
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        UserMsg["User Message"]
        Timeline["Activity Timeline UI"]
        SessionList["Session Sidebar"]
    end

    subgraph "Code Entity Space"
        UAS["useAgentSessions.ts"]
        ASS["agentServerSessions.ts"]
        AAT["agentActivityTimeline.ts"]
        IDB["agentIndexedDb.ts"]
    end

    UserMsg --> UAS
    UAS -- "Syncs" --> IDB
    UAS -- "Fetches" --> ASS
    ASS -- "Maps to" --> AAT
    AAT -- "Renders" --> Timeline
    UAS -- "Populates" --> SessionList
```

For details on testing React hooks and visualization logic, see **[Frontend Test Patterns](#10.2)**.

**Sources:** [dojoagents/dashboard/web/src/agent/useAgentSessions.ts:95-109](), [dojoagents/dashboard/web/src/agent/agentServerSessions.ts:58-83]().

---

## Running Tests

### Backend Tests
Run the suite using `pytest`. Ensure you have the development dependencies installed via `uv`.

```bash
# Run all backend tests
pytest

# Run a specific test file
pytest tests/test_code_execution_ptc.py

# Run tests with logs enabled
pytest -s
```

### Frontend Tests
Run the suite using `npm` or `yarn` within the `dojoagents/dashboard/web` directory.

```bash
# Run Vitest in watch mode
npm run test

# Run Vitest once (CI mode)
npm run test:run
```

## Tool Execution Test Flow
The following diagram maps the code entities involved when testing the `execute_code` tool, which is a critical integration point between the agent and the financial system.

**Code Execution Test Bridge**
```mermaid
sequenceDiagram
    participant T as test_code_execution_ptc.py
    participant E as ToolExecutor
    participant R as AsyncCodeExecutionRPC
    participant S as dojo_tools_stub.py

    T->>E: execute_one(ToolCall "execute_code")
    E->>R: handle_code_execution(code)
    Note over R: Starts Unix Socket Server
    R->>S: build_dojo_tools_stub_code()
    Note over S: Generates Python bridge
    R->>R: Subprocess run(python + stub + code)
    R-->>T: Return ToolResult (ok=True, content=...)
```

**Sources:** [dojoagents/tools/code_execution_tool.py:182-203](), [dojoagents/tools/dojo_tools_stub.py:49-66](), [tests/test_code_execution_ptc.py:21-34]().

---

