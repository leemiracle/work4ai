<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 9 Testing Infrastructure · fetched 2026-11-12 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/basic-ci.yml](.github/workflows/basic-ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/openapi-ci.yml](.github/workflows/openapi-ci.yml)
- [.github/workflows/security-ci.yml](.github/workflows/security-ci.yml)
- [backend_api_python/app/data_providers/economic_calendar.py](backend_api_python/app/data_providers/economic_calendar.py)
- [backend_api_python/app/data_providers/news.py](backend_api_python/app/data_providers/news.py)
- [backend_api_python/pytest.ini](backend_api_python/pytest.ini)
- [backend_api_python/scripts/migrate_canonical_symbols.py](backend_api_python/scripts/migrate_canonical_symbols.py)
- [backend_api_python/tests/conftest.py](backend_api_python/tests/conftest.py)
- [backend_api_python/tests/test_economic_calendar.py](backend_api_python/tests/test_economic_calendar.py)
- [scripts/check_mojibake.py](scripts/check_mojibake.py)

</details>



The QuantDinger test infrastructure is designed to ensure the reliability of high-frequency trading operations, AI-assisted strategy generation, and multi-exchange integrations. The suite is powered by `pytest` and integrated into the GitHub Actions CI/CD pipeline, utilizing a sharding strategy to maintain fast feedback loops while running against live database instances.

## Test Suite Configuration

The test environment is configured primarily through `backend_api_python/pytest.ini` and `backend_api_python/tests/conftest.py`.

*   **Pytest Configuration**: Global timeouts are set to 120 seconds to prevent hanging tests in the trading runtime [backend_api_python/pytest.ini:2-2]().
*   **Environment Isolation**: The `conftest.py` file initializes a minimal environment, disabling caches and startup hooks to ensure unit tests remain deterministic [backend_api_python/tests/conftest.py:9-15]().
*   **Async Support**: Since many trading dependencies initialize loops at import time, the test session provides a global event loop to prevent `RuntimeError` on Python 3.13+ [backend_api_python/tests/conftest.py:20-23]().

### Core Fixtures
| Fixture | Scope | Description |
|:---|:---|:---|
| `app` | Session | Initializes the Flask application with `testing` config [backend_api_python/tests/conftest.py:29-35](). |
| `client` | Function | Provides a `FlaskClient` for simulating HTTP requests to the API [backend_api_python/tests/conftest.py:37-41](). |

Sources: [backend_api_python/pytest.ini:1-6](), [backend_api_python/tests/conftest.py:1-41]()

## Test Categories and Sharding

Tests are categorized using `pytest` markers and directory structures to separate fast unit tests from heavy integration tests.

*   **Unit Tests**: Located in `tests/`, these cover logic like `economic_calendar` normalization [backend_api_python/tests/test_economic_calendar.py:13-39]() and core service functions.
*   **Contract Tests**: Ensure that the Strategy API V2 and LLM providers adhere to expected schemas and behaviors.
*   **Integration Tests**: Marked with `@pytest.mark.integration`. These require live exchange API keys or local database connectivity [backend_api_python/pytest.ini:3-4]().
*   **Stress Tests**: Marked with `@pytest.mark.stress` for long-running synthetic market simulations [backend_api_python/pytest.ini:5-5]().

### CI Sharding Strategy
To optimize execution time, the `Backend CI` workflow splits tests into multiple shards (e.g., 1/2 and 2/2). It uses a modulo-based selection logic on the sorted list of test files to distribute the load across runners [.github/workflows/basic-ci.yml:127-134]().

Sources: [.github/workflows/basic-ci.yml:51-62](), [backend_api_python/pytest.ini:1-6]()

## Quality and Release Gates

QuantDinger employs several "guardrail" scripts and specialized test suites that must pass before a release is considered stable.

### Automated Guardrails
The `quality` job in the CI pipeline runs several non-functional checks:
*   **Ruff Critical Lint**: Enforces coding standards across the app, scripts, and tests [.github/workflows/basic-ci.yml:39-41]().
*   **Structure Guardrail**: `backend_quality_check.py` ensures the project follows architectural rules [.github/workflows/basic-ci.yml:43-45]().
*   **Mojibake Check**: `check_mojibake.py` scans for encoding corruption (e.g., UTF-8 text saved as GBK) [scripts/check_mojibake.py:35-52]().
*   **OpenAPI Sync**: Verifies that the committed `openapi.yaml` matches the current Flask-Smorest export [.github/workflows/openapi-ci.yml:57-62]().

### Release Gate Suite
A specialized directory `tests/release_gate/` contains high-priority tests that run independently of the main shards. These tests must pass to satisfy the final quality gate before deployment [.github/workflows/basic-ci.yml:141-144]().

### Testing Architecture Overview
The following diagram illustrates how the testing infrastructure interacts with the system components.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "CI_Environment"
        GH["GitHub Actions Runner"]
        PG[("PostgreSQL 18")]
        RD[("Redis 8")]
    end

    subgraph "Test_Suites"
        UT["Unit Tests (tests/test_*.py)"]
        RG["Release Gates (tests/release_gate/)"]
        CT["Contract Tests (tests/test_openapi.py)"]
    end

    GH -->|"1. Setup"| PG
    GH -->|"1. Setup"| RD
    GH -->|"2. Migrate"| MIG["app.commands.migrate"]
    MIG --> PG
    
    GH -->|"3. Execute Shard"| UT
    GH -->|"4. Execute Gates"| RG
    GH -->|"5. Verify API"| CT

    UT -->|"Mocked/Real"| PROVIDER["app.data_providers"]
    RG -->|"Real DB"| SERVICE["app.services"]
```
Sources: [.github/workflows/basic-ci.yml:63-95](), [.github/workflows/basic-ci.yml:118-124](), [.github/workflows/openapi-ci.yml:95-99]()

## Test-to-Code Mapping

The following diagram bridges the test files to the functional logic they validate within the codebase.

**Code Entity Association**
```mermaid
graph LR
    subgraph "Test_Files"
        TEC["test_economic_calendar.py"]
        TOA["test_openapi.py"]
        TCI["basic-ci.yml"]
    end

    subgraph "Code_Entities"
        ECP["app.data_providers.economic_calendar"]
        OAM["app.openapi"]
        MIG_CMD["app.commands.migrate"]
    end

    TEC -->|"Validates"| ECP
    TOA -->|"Validates"| OAM
    TCI -->|"Triggers"| MIG_CMD
    
    ECP -->|"Function"| GEC["get_economic_calendar()"]
    ECP -->|"Function"| NFH["_normalize_finnhub_event()"]
```
Sources: [backend_api_python/tests/test_economic_calendar.py:4-10](), [.github/workflows/basic-ci.yml:122-122](), [backend_api_python/app/data_providers/economic_calendar.py:178-178]()

---

## Detailed Test Documentation

For more specific information on different test layers, see the following child pages:

### [Unit and Contract Tests](#9.1)
Covers the Strategy API V2 contract validation, LLM provider mocks, exchange fee logic, and the `safe_exec` sandbox security tests.

### [Integration and Release Gate Tests](#9.2)
Covers tests requiring live PostgreSQL/Redis, the `PendingOrderWorker` synchronization tests, and the `test_high_risk_api_contracts` guardrails.

---

