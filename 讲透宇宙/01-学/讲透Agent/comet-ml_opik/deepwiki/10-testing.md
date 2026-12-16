<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 10 Testing · fetched 2026-11-13 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/discover-backend-tests.sh](.github/scripts/discover-backend-tests.sh)
- [.github/workflows/backend_tests.yml](.github/workflows/backend_tests.yml)
- [.github/workflows/build_e2e_docker.yaml](.github/workflows/build_e2e_docker.yaml)
- [.github/workflows/cleanup_e2e_docker.yaml](.github/workflows/cleanup_e2e_docker.yaml)
- [.github/workflows/code_quality.yml](.github/workflows/code_quality.yml)
- [.github/workflows/documentation_image_optimizer.yml](.github/workflows/documentation_image_optimizer.yml)
- [.github/workflows/documentation_preview_link.yml](.github/workflows/documentation_preview_link.yml)
- [.github/workflows/e2e_tests_post_merge_v2.yml](.github/workflows/e2e_tests_post_merge_v2.yml)
- [.github/workflows/end2end_suites_v2.yml](.github/workflows/end2end_suites_v2.yml)
- [.github/workflows/frontend_unit_tests.yml](.github/workflows/frontend_unit_tests.yml)
- [.github/workflows/guardrails_e2e_tests.yml](.github/workflows/guardrails_e2e_tests.yml)
- [.github/workflows/guardrails_unit_tests.yml](.github/workflows/guardrails_unit_tests.yml)
- [.github/workflows/lib-integration-tests-runner.yml](.github/workflows/lib-integration-tests-runner.yml)
- [.github/workflows/opik-optimizer-e2e-tests.yaml](.github/workflows/opik-optimizer-e2e-tests.yaml)
- [.github/workflows/opik-optimizer-unit-tests.yaml](.github/workflows/opik-optimizer-unit-tests.yaml)
- [.github/workflows/publish_llm_models_cdn.yml](.github/workflows/publish_llm_models_cdn.yml)
- [.github/workflows/python_backend_e2e_tests.yml](.github/workflows/python_backend_e2e_tests.yml)
- [.github/workflows/python_backend_tests.yml](.github/workflows/python_backend_tests.yml)
- [.github/workflows/python_sdk_compatibility_v1_e2e_tests.yml](.github/workflows/python_sdk_compatibility_v1_e2e_tests.yml)
- [.github/workflows/python_sdk_e2e_tests.yml](.github/workflows/python_sdk_e2e_tests.yml)
- [.github/workflows/python_sdk_unit_tests.yml](.github/workflows/python_sdk_unit_tests.yml)
- [.github/workflows/sdk-e2e-library-tests.yaml](.github/workflows/sdk-e2e-library-tests.yaml)
- [.github/workflows/sdks_generate_openapi_spec_and_fern_code.yml](.github/workflows/sdks_generate_openapi_spec_and_fern_code.yml)
- [.github/workflows/span_cost_upload_daily.yml](.github/workflows/span_cost_upload_daily.yml)
- [.github/workflows/sync_provider_models.yml](.github/workflows/sync_provider_models.yml)
- [.github/workflows/typescript_sdk_compatibility_v1_e2e_tests.yml](.github/workflows/typescript_sdk_compatibility_v1_e2e_tests.yml)
- [.github/workflows/typescript_sdk_e2e_tests.yml](.github/workflows/typescript_sdk_e2e_tests.yml)
- [.github/workflows/typescript_sdk_library_integration_tests.yml](.github/workflows/typescript_sdk_library_integration_tests.yml)
- [.github/workflows/typescript_sdk_unit_tests.yml](.github/workflows/typescript_sdk_unit_tests.yml)
- [apps/opik-backend/src/test/java/com/comet/opik/TestTimeoutGuardTest.java](apps/opik-backend/src/test/java/com/comet/opik/TestTimeoutGuardTest.java)
- [apps/opik-backend/src/test/resources/junit-platform.properties](apps/opik-backend/src/test/resources/junit-platform.properties)
- [scripts/sync_provider_models.py](scripts/sync_provider_models.py)
- [sdks/typescript/tests/integration/api/shouldRunIntegrationTests.test.ts](sdks/typescript/tests/integration/api/shouldRunIntegrationTests.test.ts)

</details>



This document describes the testing strategy across the Opik platform. It covers the Java backend integration test suite, the Python SDK unit and end-to-end test suite, library integration tests for third-party frameworks, and the Playwright-based UI testing infrastructure.

For information about deployment and infrastructure setup required for testing, see [Deployment](#9). Detailed backend test infrastructure is described in [Backend Testing Infrastructure](#10.1), and Python SDK test architecture is described in [Python SDK Testing](#10.2).

---

## Overview

The Opik platform employs comprehensive testing across all major components:

- **Backend Tests (Java)**: Integration and unit tests using the Dropwizard test framework with Testcontainers for real database dependencies (MySQL, ClickHouse, Redis, MinIO). For details, see [Backend Testing Infrastructure](#10.1).
- **Python SDK Unit Tests**: Unit tests using a `BackendEmulatorMessageProcessor` to collect messages without a real backend. For details, see [Python SDK Testing](#10.2).
- **Python SDK E2E Tests**: End-to-end tests against a real running Opik server. For details, see [Python SDK Testing](#10.2).
- **TypeScript SDK E2E Tests**: End-to-end tests against a real running Opik server using Node.js. For details, see [.github/workflows/typescript_sdk_e2e_tests.yml:1-2]().
- **Library Integration Tests**: Tests verifying SDK integration with third-party frameworks (LangChain, OpenAI, LlamaIndex, Anthropic, DSPy, CrewAI, etc.), run both with and without a running Opik server. For details, see [Python SDK Testing](#10.2).
- **End-to-End UI Testing with Playwright**: Comprehensive UI tests for the frontend application using Page Object Models and a supporting `test-helper-service` or `opik-sdk-driver`. For details, see [End-to-End UI Testing with Playwright](#10.3).

The testing strategy emphasizes integration testing with real infrastructure for the backend, while Python SDK tests use both emulated and real backends depending on the test type. TypeScript E2E tests validate the frontend and its interaction with the backend.

Sources: [.github/workflows/python_sdk_unit_tests.yml:26-27](), [.github/workflows/python_sdk_e2e_tests.yml:57-59](), [.github/workflows/lib-integration-tests-runner.yml:4-6](), [.github/workflows/sdk-e2e-library-tests.yaml:3-6](), [.github/workflows/typescript_sdk_e2e_tests.yml:1-3](), [.github/workflows/opik-optimizer-e2e-tests.yaml:1-2]()

---

## Backend Testing Architecture

The backend testing architecture focuses on robust integration tests for the `opik-backend` Java application. It leverages Dropwizard's testing framework and Testcontainers to provide a realistic testing environment with isolated database instances.

For a detailed description of the backend testing infrastructure, including Dropwizard test extensions, Testcontainers usage, test resource clients, and assertion helpers, see [Backend Testing Infrastructure](#10.1).

Sources: [apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/TestDropwizardAppExtensionUtils.java:27-59]()

### Test Infrastructure Components

```mermaid
graph TB
    subgraph "Test Class"
        TestClass["BackendResourceTest<br/>@ExtendWith(DropwizardAppExtensionProvider)"]
    end
    
    subgraph "Testcontainers"
        REDIS["RedisContainer"]
        MYSQL["MySQLContainer"]
        CLICKHOUSE["ClickHouseContainer"]
        MINIO["MinIOContainer"]
    end
    
    subgraph "Test Application"
        APP["TestDropwizardAppExtension<br/>TestDropwizardAppExtensionUtils.newTestDropwizardAppExtension()"]
        Config["AppContextConfig<br/>jdbcUrl, redisUrl, minioUrl"]
    end
    
    subgraph "Test Utilities"
        DatasetClient["DatasetResourceClient"]
        TraceClient["TraceResourceClient"]
        AttachmentClient["AttachmentResourceClient"]
        WireMock["WireMockRuntimeInfo<br/>Auth service mocking"]
    end
    
    TestClass --> REDIS
    TestClass --> MYSQL
    TestClass --> CLICKHOUSE
    TestClass --> WireMock
    TestClass --> APP
    
    APP --> Config
    Config --> DatasetClient
    Config --> TraceClient
    Config --> AttachmentClient
    
    MYSQL -.->|jdbcUrl| Config
    CLICKHOUSE -.->|databaseAnalyticsFactory| Config
    REDIS -.->|redisUrl| Config
```

**Backend Test Infrastructure Diagram**

The backend test infrastructure uses `TestDropwizardAppExtensionUtils` to configure a `TestDropwizardAppExtension` with dynamic URLs provided by Testcontainers. This ensures each test suite runs against a clean, isolated set of infrastructure services.

Sources: [apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/TestDropwizardAppExtensionUtils.java:32-59](), [apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/resources/AttachmentResourceClient.java:18-25]()

---

## SDK Testing Architecture

### Python SDK
The Python SDK testing strategy includes unit tests, end-to-end tests, and library integration tests. Unit tests use an in-memory backend emulator, while E2E and library integration tests run against a live Opik server.

For a detailed description of the Python SDK test architecture, see [Python SDK Testing](#10.2).

Sources: [.github/workflows/python_sdk_unit_tests.yml:69-72](), [.github/workflows/python_sdk_e2e_tests.yml:143-145]()

### Library Integration Tests
Opik maintains a massive suite of library integration tests to ensure the SDK works seamlessly with the LLM ecosystem. These are categorized into:

1.  **Standard Integration Tests**: Run on every PR to `sdks/python/`, covering core integrations like `openai`, `langchain`, and `llama_index`. [.github/workflows/lib-integration-tests-runner.yml:45-52]()
2.  **Expensive Tests**: Run weekly or on-demand for resource-intensive operations (e.g., video generation). [.github/workflows/lib-integration-tests-runner.yml:35-39]()
3.  **E2E Library Tests**: Specifically require a running Opik server to verify the full data path from third-party call to Opik persistence. [.github/workflows/sdk-e2e-library-tests.yaml:1-3]()

| Category | Libraries Covered (Partial List) | Trigger |
| :--- | :--- | :--- |
| **Core** | `openai`, `langchain`, `anthropic`, `dspy`, `crewai` | PR, Push |
| **E2E** | `adk`, `litellm`, `opentelemetry`, `pydantic_ai` | Schedule, PR |
| **Specialized** | `bedrock`, `haystack`, `genai`, `aisuite` | Manual, Schedule |

Sources: [.github/workflows/lib-integration-tests-runner.yml:15-34](), [.github/workflows/sdk-e2e-library-tests.yaml:14-20]()

---

## UI and E2E Testing with Playwright

Opik uses Playwright for high-level browser-based testing of the frontend. These tests ensure that the React application correctly interacts with the backend and displays data as expected.

### Opik 2.0 E2E Infrastructure
The newer E2E infrastructure in `tests_end_to_end/e2e/` utilizes a CUJ (Critical User Journey) based approach. It features:
- **Python SDK Driver**: A FastAPI service (`opik-sdk-driver`) that wraps the Python SDK to allow TypeScript tests to perform complex SDK operations like creating nested traces or running experiments. [tests_end_to_end/e2e/services/opik-sdk-driver/src/opik_sdk_driver/main.py:1-15]()
- **PythonSdkClient**: A TypeScript client that communicates with the driver. [tests_end_to_end/e2e/core/sdk/python-sdk-client.ts:1-124]()

### Infrastructure Bridge

```mermaid
graph LR
    subgraph "Playwright Test Runner"
        Test["test.spec.ts"]
        POM["Page Object Models<br/>(ExperimentsPage, PromptsPage)"]
    end

    subgraph "Opik Platform"
        FE["opik-frontend<br/>(React)"]
        BE["opik-backend<br/>(Java)"]
    end

    subgraph "Support Services"
        SDKD["opik-sdk-driver<br/>(Python/FastAPI)"]
    end

    Test --> POM
    POM --> FE
    FE --> BE
    Test --> SDKD
    SDKD --> BE
```

**UI E2E Testing Interaction Diagram**

The `opik-sdk-driver` acts as a bridge, providing an API to seed data directly into the backend via the Python SDK. This ensures tests can verify complex UI states by creating the necessary data structures programmatically.

Sources: [tests_end_to_end/e2e/services/opik-sdk-driver/src/opik_sdk_driver/main.py:26-33](), [tests_end_to_end/e2e/core/sdk/python-sdk-client.ts:143-160]()

For more details, see [End-to-End UI Testing with Playwright](#10.3).

---

## CI/CD Automation and Test Discovery

Opik uses GitHub Actions to automate test execution. 

- **Matrix Testing**: SDKs are tested across multiple Python (`3.10` to `3.14`) and Node.js versions. [.github/workflows/python_sdk_unit_tests.yml:37-38](), [.github/workflows/typescript_sdk_e2e_tests.yml:71-72]()
- **Dockerized Environments**: E2E tests often pull fresh images from GHCR and start the platform using `opik.sh` before running suites. [.github/workflows/python_sdk_e2e_tests.yml:81-88](), [.github/workflows/python_sdk_e2e_tests.yml:104-105]()
- **Documentation Validation**: Includes checking for broken links and optimizing images. [.github/workflows/documentation_preview_link.yml:37-39](), [.github/workflows/documentation_image_optimizer.yml:31-32]()
- **Automated Model Sync**: The `sync_provider_models.py` script automatically updates LLM provider model definitions across backend Java enums and frontend TypeScript. This script runs daily and can create pull requests if changes are detected. [.github/workflows/sync_provider_models.yml:1-2](), [scripts/sync_provider_models.py:1-33]()
- **OpenAPI Spec and Fern Code Generation**: A daily workflow generates and updates the OpenAPI specification and Fern-generated client code for Python and TypeScript SDKs. [.github/workflows/sdks_generate_openapi_spec_and_fern_code.yml:1-2]()

Sources: [.github/workflows/python_sdk_unit_tests.yml:37-38](), [.github/workflows/typescript_sdk_e2e_tests.yml:94-108](), [.github/workflows/documentation_preview_link.yml:1-3](), [.github/workflows/sync_provider_models.yml:1-2](), [scripts/sync_provider_models.py:1-33](), [.github/workflows/sdks_generate_openapi_spec_and_fern_code.yml:1-2]()

---

