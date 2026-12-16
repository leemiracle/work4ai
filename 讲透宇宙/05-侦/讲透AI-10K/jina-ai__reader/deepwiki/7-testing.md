<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/reader · page 7 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.c8rc.json](.c8rc.json)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/e2e/crawler-options-dto.test.ts](tests/e2e/crawler-options-dto.test.ts)
- [tests/helpers/client.ts](tests/helpers/client.ts)
- [tests/helpers/fixture-server.ts](tests/helpers/fixture-server.ts)

</details>



The Jina Reader codebase employs a robust test infrastructure centered around end-to-end (e2e) verification. The test suite ensures that the crawling, search, and formatting pipelines behave correctly across various configurations, such as different markdown styles, proxy settings, and token budgets.

## Test Infrastructure Overview

The testing process is integrated into the project's build pipeline. Tests are written in TypeScript but are executed against the compiled JavaScript in the `build/` directory to ensure they validate the actual code that runs in production [tests/e2e/crawler-options-dto.test.ts:5-11]().

### CI/CD Integration

The testing suite is a mandatory gate in the CI pipeline, triggered on pull requests and pushes to non-main branches [.github/workflows/ci.yml:1-14]().
*   **Environment**: Tests run on `ubuntu-latest` using Node.js [ .github/workflows/_test.yml:11-22]().
*   **Build Dependency**: The application must be built (`npm run build`) before tests are executed [.github/workflows/_test.yml:30-31]().
*   **Coverage**: Code coverage is tracked using `c8` and uploaded to Codecov [.github/workflows/_test.yml:33-41](). Configuration for coverage includes all source files while excluding test files and scripts [.c8rc.json:1-15]().

### Global Setup and Teardown

The test environment utilizes a global setup pattern to initialize necessary services and a teardown pattern to ensure graceful shutdown.
*   **Fixture Server**: For tests requiring real network paths (e.g., `engine: 'curl'`), a `startFixtureServer` helper provides a local HTTP server that supports status code overrides, redirects, and slow responses [tests/helpers/fixture-server.ts:33-113]().
*   **Service Registry**: The `ThreadedServiceRegistry` manages the lifecycle of worker threads and services during tests.
*   **Finalization**: The system uses a `@Finalizer()` decorator to clean up resources like headless browsers or worker threads after the test suite completes.

## Test Categories

The test suite is categorized based on the functional areas of the Reader and Search services. These categories validate the behavior of the system when processing various HTTP headers and DTO configurations.

| Category | Description | Key Code Symbols |
| :--- | :--- | :--- |
| **DTO Parsing** | Verifies HTTP headers and body fields produce expected `CrawlerOptions`. | `CrawlerOptions` [tests/e2e/crawler-options-dto.test.ts:5-11]() |
| **Content Formats** | Validates compound formats (e.g., `markdown+html`) and SSE transport. | `respondWith`, `Accept` [tests/e2e/crawler-options-dto.test.ts:23-71]() |
| **Validation** | Ensures parameter constraints (e.g., `page` must be positive integer). | `ParamValidationError` [tests/e2e/crawler-options-dto.test.ts:93-116]() |
| **Search Logic** | Validates search query dispatching and result normalization. | `SearcherHost`, `SerpHost` |
| **Markdown Options** | Tests specific markdown transformations and link retention. | `X-Retain-Links`, `gpt-oss` [tests/e2e/crawler-options-dto.test.ts:144-161]() |

### System Test Flow

The following diagram illustrates how the test runner interacts with the system components during an e2e test execution, bridging the test suite to the stand-alone server entrypoints.

**Test Execution Architecture**
```mermaid
graph TD
    subgraph "Test Space"
        Client["tests/helpers/client.ts"]
        Suite["tests/e2e/*.test.ts"]
        Fixture["tests/helpers/fixture-server.ts"]
    end

    subgraph "Code Entity Space"
        CrawlServer["CrawlStandAloneServer"]
        C_Options["CrawlerOptions"]
        Supertest["supertest"]
    end

    Suite -->|"Uses"| Client
    Client -->|"Wraps"| Supertest
    Supertest -->|"POST /"| CrawlServer
    CrawlServer -->|"Parses"| C_Options
    CrawlServer -.->|"Crawls (Optional)"| Fixture
```
Sources: [tests/helpers/client.ts:4-21](), [tests/e2e/crawler-options-dto.test.ts:12-20](), [tests/helpers/fixture-server.ts:1-19]().

## Content Formatting Validation

A significant portion of the tests focuses on the formatting pipeline using `fixtures/sample.html` as a baseline [tests/helpers/client.ts:10-13](). This ensures that raw browser snapshots are transformed into the final LLM-friendly output correctly. Tests verify that retention modes for images and links filter attributes as expected.

**Formatting Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language Options"
        Compound["Compound Formats"]
        Links["Link Summary"]
        Readability["Readability Bypass"]
    end

    subgraph "Code Implementation"
        C_Options_DTO["crawler-options-dto.test.ts"]
        SSE_Logic["parseSSELines"]
        Retain_Links["X-Retain-Links"]
    end

    Compound --> C_Options_DTO
    Links --> Retain_Links
    Readability --> C_Options_DTO
    C_Options_DTO --> SSE_Logic
```
Sources: [tests/e2e/crawler-options-dto.test.ts:23-71](), [tests/e2e/crawler-options-dto.test.ts:144-161](), [tests/helpers/client.ts:51-59]().

## Child Pages

For detailed information on specific test implementations and how to extend the suite, see the following:

*   **[End-to-End Test Suite](#7.1)**: A deep dive into the individual test files within `tests/e2e/`, covering specific DTO validations (like `X-Page` and `X-Respond-With`), response timing logic, content fidelity assertions, and the non-concurrent execution model of the test runner.

---

