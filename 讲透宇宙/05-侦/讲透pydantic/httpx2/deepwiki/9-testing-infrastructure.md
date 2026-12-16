<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 9 Testing Infrastructure · fetched 2026-11-25 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/coverage](scripts/coverage)
- [scripts/install](scripts/install)
- [scripts/test](scripts/test)
- [src/httpcore2/httpcore2/_utils.py](src/httpcore2/httpcore2/_utils.py)
- [tests/httpcore2/test_models.py](tests/httpcore2/test_models.py)
- [tests/httpx2/client/test_async_client.py](tests/httpx2/client/test_async_client.py)
- [tests/httpx2/conftest.py](tests/httpx2/conftest.py)

</details>



The `httpx2` project maintains a rigorous testing infrastructure designed to ensure reliability across multiple Python versions and asynchronous backends. The test suite is divided between the high-level `httpx2` client logic and the low-level `httpcore2` networking engine. A core project requirement is **100% code coverage**, enforced by automated scripts and CI pipelines.

### Testing Principles and Requirements

The project follows a "no-compromise" approach to quality. Every pull request must pass a battery of checks including linting, type checking, and exhaustive unit testing.

*   **100% Coverage**: The test suite must cover every line of code. Failure to reach 100% coverage results in a CI failure [scripts/coverage:5-5]().
*   **Async-First Testing**: Tests are written to validate behavior across `asyncio` and `trio`, as well as synchronous execution.
*   **Environment Isolation**: Tests utilize fixtures to ensure that local environment variables (like `HTTP_PROXY`) do not interfere with test results [tests/httpx2/conftest.py:35-50]().

### Test Suite Organization

The repository uses a `uv` workspace layout, separating tests for the two primary packages.

| Component | Test Location | Key Focus |
| :--- | :--- | :--- |
| **httpx2** | `tests/httpx2/` | Client API, Auth, Redirects, Cookies, Models, and CLI. |
| **httpcore2** | `tests/httpcore2/` | Connection pooling, HTTP/1.1 & HTTP/2 protocols, Proxies, and Backends. |

### Automation Scripts

The project provides a set of shell scripts to standardize the development workflow. These scripts are used both locally by developers and in GitHub Actions.

*   `scripts/install`: Sets up the development environment using `uv sync` [scripts/install:5-5]().
*   `scripts/test`: Executes the full test suite using `pytest` and runs coverage reporting [scripts/test:9-12]().
*   `scripts/coverage`: Reports on test coverage, failing if it's below 100% [scripts/coverage:5-5]().

### Bridging Code Entities to Testing Infrastructure

The following diagram illustrates how the testing scripts interact with the codebase and the tools they orchestrate.

**Testing Workflow and Tool Integration**
```mermaid
graph TD
    subgraph "Scripts Space"
        S_TEST["scripts/test"]
        S_COV["scripts/coverage"]
    end

    subgraph "Tool Space"
        PYTEST["pytest"]
        COVERAGE["coverage.py"]
    end

    subgraph "Code Entity Space"
        SRC_HTTPX["src/httpx2"]
        SRC_CORE["src/httpcore2"]
        TEST_HTTPX["tests/httpx2"]
        TEST_CORE["tests/httpcore2"]
    end

    S_TEST --> PYTEST
    S_TEST --> S_COV
    
    PYTEST --> TEST_HTTPX
    PYTEST --> TEST_CORE
    S_COV --> COVERAGE
    COVERAGE --> SRC_HTTPX
    COVERAGE --> SRC_CORE
```
Sources: [scripts/test:1-13](), [scripts/coverage:1-5]()

### Key Testing Patterns

The test suite relies on several advanced patterns to simulate real-world networking without external dependencies:

1.  **Mock Servers**: The `TestServer` class (extending `uvicorn.Server`) allows tests to run a real ASGI application on a local port [tests/httpx2/conftest.py:216-221](). The `app` ASGI callable in `conftest.py` provides various test endpoints like `/slow_response`, `/stream_response`, and `/echo_headers` [tests/httpx2/conftest.py:58-75]().
2.  **SSL Fixtures**: Integration with `trustme` provides dynamic certificate authority (CA) and leaf certificate generation for testing HTTPS and mTLS [tests/httpx2/conftest.py:195-201]().
3.  **Environment Mocking**: The `clean_environ` fixture prevents local machine settings from leaking into tests, specifically targeting proxy and SSL environment variables [tests/httpx2/conftest.py:35-47]().

**Entity Association: Test Fixtures and Infrastructure**
```mermaid
graph LR
    subgraph "Code Entities"
        TS["TestServer (uvicorn.Server)"]
        APP["app (ASGI Callable)"]
        CA["cert_authority (trustme.CA)"]
        LC["localhost_cert (trustme.LeafCert)"]
        ENV["clean_environ (pytest fixture)"]
    end

    subgraph "Testing Scenarios"
        HTTP_REQ["HTTP Requests"]
        HTTPS_REQ["HTTPS/TLS Requests"]
        ENV_VAR_TESTS["Environment Variable Tests"]
    end

    TS --> APP
    TS --> HTTP_REQ
    CA --> LC
    LC --> HTTPS_REQ
    ENV --> ENV_VAR_TESTS
    APP -- "Handles paths like" --> "`/slow_response`"
    APP -- "Handles paths like" --> "`/echo_headers`"
```
Sources: [tests/httpx2/conftest.py:58-75](), [tests/httpx2/conftest.py:195-201](), [tests/httpx2/conftest.py:216-221](), [tests/httpx2/conftest.py:35-47]()

### Child Pages

For detailed information on specific parts of the testing infrastructure, see:

*   [httpx2 Test Suite](#9.1): Documents the `httpx2` test organization (client/, models/, websockets/, fixtures/), the `TestServer` ASGI mock, `trustme` SSL fixtures, `conftest` patterns, and key test categories (auth, redirects, proxies, multipart, cookies, timeouts).
*   [httpcore2 Test Suite and Benchmarks](#9.2): Covers the `httpcore2` test structure (_async/_sync mirroring), the `MockBackend` for network simulation, cancellation and integration tests, and the benchmark harness (benchmark/server.py + client.py + scripts/benchmark + CodSpeed integration).

Sources: [scripts/test:9-9](), [tests/httpx2/conftest.py:1-221](), [tests/httpcore2/test_models.py:1-179](), [tests/httpx2/client/test_async_client.py:1-202]()

---

