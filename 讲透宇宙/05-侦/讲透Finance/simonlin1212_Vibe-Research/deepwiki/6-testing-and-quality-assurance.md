<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/Vibe-Research · page 6 Testing and Quality Assurance · fetched 2026-11-12 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/conftest.py](backend/conftest.py)
- [backend/portfolio.py](backend/portfolio.py)
- [backend/tests/test_agents.py](backend/tests/test_agents.py)
- [backend/tests/test_api.py](backend/tests/test_api.py)
- [backend/tests/test_live.py](backend/tests/test_live.py)

</details>



The Vibe-Research test suite is designed to ensure the reliability of financial data retrieval, the stability of AI orchestration workflows, and the integrity of the local-first data storage strategy. The suite prioritizes offline validation to prevent unnecessary API consumption while providing a dedicated "live" mode for monitoring upstream data provider changes.

## Test Categories and Organization

The backend utilizes `pytest` as its primary testing framework. Tests are categorized based on their dependency on external networks and the depth of system integration.

*   **API Contract and Unit Tests**: Focus on FastAPI endpoint validation, input sanitization (e.g., ticker symbol formats), and pure logic functions.
*   **Agent and Integration Tests**: Validate the complex state machines governing the AI Debate and Reflection workflows, tool schema parity, and security guards.
*   **Live Smoke Tests**: Network-dependent tests that verify the "shape" of data returned by external providers (EastMoney, Tencent, etc.).

### System Test Flow
This diagram illustrates how tests bridge the gap between high-level AI workflows and low-level data extraction.

**Diagram: Testing Architecture and Code Entities**
```mermaid
graph TD
    subgraph "Test Suite (pytest)"
        API["test_api.py"]
        Agent["test_agents.py"]
        Live["test_live.py"]
        Pure["test_pure.py / test_fixes.py"]
    end

    subgraph "Backend Entities"
        APP["app.py (FastAPI)"]
        TOOLS["tools.py (exec_tool)"]
        DEBATE["debate.py (run_debate_stream)"]
        ASTOCK["astock.py (Data Layer)"]
    end

    API -- "validates" --> APP
    Agent -- "checks parity" --> TOOLS
    Agent -- "verifies flow" --> DEBATE
    Live -- "smoke tests" --> ASTOCK
    Pure -- "regresses" --> ASTOCK
```
Sources: [backend/tests/test_api.py:1-7](), [backend/tests/test_agents.py:1-16](), [backend/tests/test_live.py:1-7]()

---

## Configuration and Data Isolation

To prevent tests from modifying actual user data (such as portfolios or research reports), the suite uses `conftest.py` to enforce strict environment isolation.

*   **Path Injection**: The `backend` directory is inserted into `sys.path` to allow direct module imports [backend/conftest.py:6-6]().
*   **Data Redirection**: The `VR_DATA_DIR` and `VR_REPORTS_DIR` environment variables are overridden to point to a temporary directory created at runtime [backend/conftest.py:11-14](). This ensures that CRUD tests for the portfolio do not delete or modify the user's real `~/.vibe-research/portfolio.json` file [backend/portfolio.py:27-28]().
*   **Marker Registration**: A custom `@pytest.mark.live` marker is registered to distinguish between offline unit tests and those requiring internet access [backend/conftest.py:16-20]().

Sources: [backend/conftest.py:1-21](), [backend/portfolio.py:27-28]()

---

## Key Quality Safeguards

The test suite enforces several "Product Red Lines" and technical constraints through automated assertions:

| Safeguard | Implementation Logic | Code Reference |
| :--- | :--- | :--- |
| **Tool Parity** | Ensures every tool defined in `TOOLS` has a corresponding implementation in `_HANDLERS`. | [backend/tests/test_agents.py:25-29]() |
| **No-Raise Policy** | `exec_tool` must catch all exceptions and return an `error` field to the LLM rather than crashing the stream. | [backend/tests/test_agents.py:55-66]() |
| **Rate Limit Safety** | Sources using `em_get` must be marked as serial in the `_DOSSIER_SPEC` to avoid IP bans. | [backend/tests/test_agents.py:102-107]() |
| **Compliance** | The Referee agent is strictly forbidden from providing "buy/sell recommendations" or "target prices". | [backend/tests/test_agents.py:95-100]() |
| **Data Gaps** | Structural data failures (e.g., empty metrics) must be explicitly reported as "Gaps" in the dossier to prevent AI hallucination. | [backend/tests/test_agents.py:123-160]() |

Sources: [backend/tests/test_agents.py:25-160]()

---

## Running the Tests

Tests are executed from the `backend` directory using standard `pytest` commands:

*   **Run all offline tests**: `pytest -m "not live"`
*   **Run network smoke tests**: `pytest -m live`
*   **Run specific category**: `pytest tests/test_api.py`

### Data Shape Validation
The `test_live.py` suite focuses on "Shape over Substance." It verifies that external APIs still return the expected keys (e.g., `pe_ttm`, `price`, `amount`) even if the values are null due to trading hour restrictions or upstream rate-limiting [backend/tests/test_live.py:1-4]().

**Diagram: Live Data Shape Verification**
```mermaid
graph LR
    subgraph "External Providers"
        EM["EastMoney"]
        TX["Tencent"]
        AK["AkShare/THS"]
    end

    subgraph "Live Tests"
        T1["test_quote_shape"]
        T2["test_turnover_top_shape"]
        T3["test_financials_and_percentile"]
    end

    T1 -- "validates" --> TX
    T2 -- "validates" --> EM
    T3 -- "validates" --> AK
```
Sources: [backend/tests/test_live.py:12-106]()

---

## Child Pages

For detailed implementation details and specific test cases, refer to the following sub-pages:

*   [API Contract and Unit Tests](#6.1)
    Detailed coverage of FastAPI contract testing, `TestClient` usage, data normalization regression, and SSRF security guards.
*   [Agent and Integration Tests](#6.2)
    Deep dive into AI workflow validation, including Debate dossier rendering, tool execution error-wrapping, and multi-agent visibility rules.

---

