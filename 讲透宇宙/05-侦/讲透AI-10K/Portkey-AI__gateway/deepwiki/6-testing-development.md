<!-- source: DeepWiki mcp.deepwiki.com · repo Portkey-AI/gateway · page 6 Testing & Development · fetched 2026-11-19 -->

# Testing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/workflows/check_code_formatting.yml](.github/workflows/check_code_formatting.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.prettierignore](.prettierignore)
- [.prettierrc](.prettierrc)
- [src/tests/common.test.ts](src/tests/common.test.ts)
- [src/tests/resources/constants.ts](src/tests/resources/constants.ts)
- [src/tests/resources/requestTemplates.ts](src/tests/resources/requestTemplates.ts)
- [src/tests/resources/utils.ts](src/tests/resources/utils.ts)
- [src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts](src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts)

</details>



The Portkey AI Gateway infrastructure is designed to ensure high reliability across 45+ providers. The testing suite encompasses unit tests for internal logic, integration tests for provider endpoints, and a comprehensive set of "cookbooks" that serve as both documentation and functional verification for complex orchestration patterns.

## Development Workflow & CI/CD

Development follows a structured process where changes are validated through automated pipelines and local formatting checks. The gateway uses [Hono](https://hono.dev/) as its web framework, and the test suite is built on [Jest](https://jestjs.io/).

### GitHub Actions Pipeline
The CI/CD pipeline, defined in `run_tests.yml`, automates the verification of pull requests. It performs the following steps:
1. **Trigger**: Initiated by a "run tests" comment on a Pull Request `[.github/workflows/run_tests.yml:9-9]()`.
2. **Environment Setup**: Installs dependencies and builds the project `[.github/workflows/run_tests.yml:18-22]()`.
3. **Gateway Launch**: Starts the server in the background using `build/start-server.js` and waits for the health check at `http://localhost:8787` to return a success status `[.github/workflows/run_tests.yml:28-32]()`.
4. **Execution**: Runs the test suite via `npm run test:gateway` `[.github/workflows/run_tests.yml:34-34]()`.
5. **Reporting**: Uses `github-script` to create a Check Run on the PR with the test outcome `[.github/workflows/run_tests.yml:36-65]()`.

### Formatting & Pre-commit Hooks
To maintain code quality, the project uses [Prettier](https://prettier.io/).
*   **Prettier**: Configuration is managed via `.prettierrc` `[.prettierrc:1-10]()`, with exclusions defined in `.prettierignore` `[.prettierignore:1-6]()`.
*   **CI Check**: A dedicated workflow `check_code_formatting.yml` ensures all PRs adhere to the style guide by running `npm run format:check` `[.github/workflows/check_code_formatting.yml:24-25]()`.
*   **Git History**: Large-scale formatting changes are excluded from `git blame` via `.git-blame-ignore-revs` `[.git-blame-ignore-revs:1-2]()`.

**Sources:** `[.github/workflows/run_tests.yml:1-76]()`, `[.github/workflows/check_code_formatting.yml:1-26]()`, `[.prettierrc:1-11]()`, `[.prettierignore:1-6]()`, `[.git-blame-ignore-revs:1-2]()`

---

## Test Infrastructure Overview

The testing suite is split between core logic validation and provider-specific integration checks.

### Request Templates
To maintain consistency across tests, the gateway uses a central repository of request templates in `src/tests/resources/requestTemplates.ts`. These templates provide standard payloads for different LLM tasks.
*   **`getChatCompleteWithMessageStringRequest`**: Generates a standard OpenAI-compatible chat completion body with string content `[src/tests/resources/requestTemplates.ts:49-54]()`.
*   **`getChatCompleteWithMessageContentArraysRequest`**: Generates a body using the multi-modal array format for message content `[src/tests/resources/requestTemplates.ts:24-31]()`.

### Integration Test Logic
The gateway runs integration tests by iterating through supported providers and executing route-specific tests if the provider supports that capability (e.g., `chatComplete`).

| Component | Responsibility | Source Reference |
| :--- | :--- | :--- |
| **`common.test.ts`** | Main entry point that loops through `testVariables` and triggers provider tests. | `[src/tests/common.test.ts:5-18]()` |
| **`chatCompletion.ts`** | Contains the actual `fetch` logic to `CHAT_COMPLETIONS_ENDPOINT`. | `[src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts:10-40]()` |
| **`utils.ts`** | Helper functions to generate `x-portkey-provider` and `Authorization` headers. | `[src/tests/resources/utils.ts:1-11]()` |
| **`constants.ts`** | Defines the local base URL and endpoint paths for testing. | `[src/tests/resources/constants.ts:1-3]()` |

### System Connectivity Diagram
This diagram illustrates how the test runner interacts with the Gateway server and external Provider APIs.

```mermaid
graph TD
    subgraph "TestRunner_Jest"
        ["common.test.ts"] --> ["chatCompletion.ts"]
        ["chatCompletion.ts"] --> ["requestTemplates.ts"]
    end

    subgraph "GatewayServer_Hono"
        ["CHAT_COMPLETIONS_ENDPOINT"]
    end

    subgraph "External_Entities"
        ["Upstream_Provider_API"]
    end

    ["chatCompletion.ts"] -- "fetch()_with_x-portkey-provider" --> ["CHAT_COMPLETIONS_ENDPOINT"]
    ["CHAT_COMPLETIONS_ENDPOINT"] -- "Gateway_Internal_Logic" --> ["Upstream_Provider_API"]
    ["Upstream_Provider_API"] -- "JSON_Response" --> ["CHAT_COMPLETIONS_ENDPOINT"]
    ["CHAT_COMPLETIONS_ENDPOINT"] -- "Normalized_Response" --> ["chatCompletion.ts"]
    ["chatCompletion.ts"] -- "expect(res.status).toEqual(200)" --> ["common.test.ts"]
```
**Sources:** `[src/tests/common.test.ts:1-18]()`, `[src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts:24-39]()`, `[src/tests/resources/constants.ts:1-2]()`

---

## Child Pages

For detailed documentation on specific areas of testing and development, refer to the following pages:

### [Unit & Integration Tests](#6.1)
Detailed breakdown of the `src/tests/` and `tests/` directories. This page covers:
*   How to run tests locally using `npm run test:gateway`.
*   The structure of `testVariables` for providing API keys during local development.
*   Plugin-specific testing for guardrails and mutators.
*   Configuration of Jest for the gateway environment.

### [Cookbook & Integration Examples](#6.2)
Overview of the `cookbook/` directory containing executable Jupyter notebooks and scripts. This page covers:
*   **Feature Guides**: Examples for Caching, Retries, and Fallbacks.
*   **Framework Integrations**: How to use Portkey with Vercel AI SDK, LangChain, and Phidata.
*   **Provider Examples**: Specific implementations for Bedrock, Vertex AI, and more.

---

## Code-to-System Mapping
This diagram maps the natural language concept of "Testing a Provider" to the specific code entities involved in the execution.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["'Test_Provider_Chat'"]
    end

    subgraph "Code_Entity_Space"
        TV["testVariables"]
        EP["CHAT_COMPLETIONS_ENDPOINT"]
        RT["getChatCompleteWithMessageStringRequest()"]
        EX["executeChatCompletionEndpointTests()"]
        CH["createDefaultHeaders()"]
    end

    ["'Test_Provider_Chat'"] --> TV
    TV -- "providerName" --> EX
    EX -- "body" --> RT
    EX -- "url" --> EP
    EX -- "headers" --> CH
```
**Sources:** `[src/tests/common.test.ts:5-7]()`, `[src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts:10-13]()`, `[src/tests/resources/requestTemplates.ts:49-50]()`, `[src/tests/resources/utils.ts:1-11]()`

---

