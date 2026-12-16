<!-- source: DeepWiki mcp.deepwiki.com · repo sngyai/Sequoia-X · page 7 Testing · fetched 2026-11-12 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_data_engine.py](tests/test_data_engine.py)
- [uv.lock](uv.lock)

</details>



The Sequoia-X V2 testing suite is designed to ensure the reliability of quantitative data processing and strategy execution through a combination of **property-based testing** and **behavioral mocking**. The project leverages `pytest` as the primary test runner, `Hypothesis` for generating edge-case data, and `pytest-mock` for isolating components during integration tests.

The testing infrastructure is defined in the `[project.optional-dependencies]` section of `pyproject.toml` [pyproject.toml:14-19]().

### Testing Philosophy

The codebase prioritizes high-confidence verification of data integrity and contract adherence:
1.  **Property-Based Testing**: Using `Hypothesis` to verify that system invariants (e.g., database uniqueness, strategy return types) hold true across a wide range of automatically generated inputs [tests/test_data_engine.py:28-33]().
2.  **Mocking**: External dependencies such as `baostock` and Feishu HTTP endpoints are mocked to ensure tests are deterministic and do not require network access.
3.  **Idempotency**: Tests verify that critical operations, such as logger initialization and database insertions, do not cause side effects when executed multiple times [tests/test_data_engine.py:33-53]().

### Test Suite Structure

The `tests/` directory contains modules corresponding to the core layers of the application:

| Test Module | Coverage Area | Key Techniques |
| :--- | :--- | :--- |
| `test_config.py` | Environment variable overrides and Pydantic validation. | `pytest.raises`, monkeypatch. |
| `test_data_engine.py` | SQLite schema integrity and `DataEngine` initialization. | `Hypothesis`, `tempfile`. |
| `test_strategy.py` | Strategy `run()` output contracts and indicator logic. | `pytest-mock`, `Hypothesis`. |
| `test_feishu.py` | Card construction and webhook routing. | Mocked requests, string matching. |
| `test_logger.py` | Singleton behavior of the `RichHandler` setup. | Handler counting. |
| `test_main.py` | Orchestration logic and error exit codes. | `sys.exit` interception. |

### Component Interaction Map

The following diagram illustrates how the testing utilities interact with the system components to verify the flow from configuration to notification.

**Test Orchestration Flow**
```mermaid
graph TD
    subgraph "Test Space"
        H["Hypothesis Strategies"]
        M["pytest-mock (mocker)"]
        T["Temporary Directory (tempfile)"]
    end

    subgraph "Code Entity Space"
        S["Settings (core/config.py)"]
        DE["DataEngine (data/engine.py)"]
        BS["BaseStrategy (strategy/base.py)"]
        FN["FeishuNotifier (notify/feishu.py)"]
    end

    H -- "Generates (symbol, date)" --> DE
    T -- "Isolates test.db" --> DE
    M -- "Mocks HTTP Post" --> FN
    M -- "Mocks get_ohlcv()" --> BS
    S -- "Injects Config" --> DE
    S -- "Injects Config" --> BS
```
Sources: [tests/test_data_engine.py:16-24](), [tests/test_data_engine.py:28-33](), [pyproject.toml:14-19]().

### Data Layer Verification

The system ensures data integrity at the database level. A critical test case verifies the `UNIQUE` constraint on the `(symbol, date)` composite key within the `stock_daily` table. This prevents duplicate records during incremental updates or overlapping backfills.

**Data Integrity Verification**
```mermaid
graph LR
    subgraph "Natural Language Space"
        V["Verify No Duplicates"]
    end

    subgraph "Code Entity Space"
        DE["DataEngine"]
        SD["stock_daily table"]
        IE["sqlite3.IntegrityError"]
    end

    V --> DE
    DE -- "executes" --> SD
    SD -- "throws on duplicate" --> IE
```
Sources: [tests/test_data_engine.py:33-53]().

### Detailed Test Documentation

For deep dives into specific testing implementations, refer to the following child pages:

*   **[Data Engine and Configuration Tests](#7.1)**: Detailed coverage of `tests/test_data_engine.py` and `tests/test_config.py`. Explains how `make_engine_in` [tests/test_data_engine.py:16-24]() creates isolated environments and how Pydantic handles missing fields.
*   **[Strategy, Notification, and Main Tests](#7.2)**: Detailed coverage of application-layer testing, including strategy output validation, Feishu card rendering, and the orchestration logic in `main.py`.

Sources: [pyproject.toml:26-28](), [tests/test_data_engine.py:1-14]().

---

