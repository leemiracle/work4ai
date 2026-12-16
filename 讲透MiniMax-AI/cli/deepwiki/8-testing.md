<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/cli · page 8 Testing · fetched 2026-12-14 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/detect-region.ts](src/config/detect-region.ts)
- [src/sdk/image/index.ts](src/sdk/image/index.ts)
- [test/auth/timeout-fix.test.ts](test/auth/timeout-fix.test.ts)
- [test/commands/aliases.test.ts](test/commands/aliases.test.ts)
- [test/commands/file/delete.test.ts](test/commands/file/delete.test.ts)
- [test/commands/file/list.test.ts](test/commands/file/list.test.ts)
- [test/polling/poll.test.ts](test/polling/poll.test.ts)
- [test/sdk/image.test.ts](test/sdk/image.test.ts)
- [test/sdk/text.test.ts](test/sdk/text.test.ts)
- [test/sdk/video.test.ts](test/sdk/video.test.ts)

</details>



The `mmx-cli` test suite is designed to ensure the reliability of command execution, authentication flows, and API interactions. It utilizes the **Bun test runner** for high-performance execution and a custom **mock server infrastructure** to simulate MiniMax API responses without making actual network calls.

## Test Runner and Organization

The project uses `bun test` as its primary test runner, leveraging Bun's built-in support for TypeScript and fast startup times [test/sdk/text.test.ts:1-1](). The test directory structure mirrors the `src/` directory to maintain a clear relationship between implementation and verification.

| Component | Description |
| :--- | :--- |
| **Test Runner** | `bun test` |
| **Mocking** | Custom `Bun.serve` based mock server [test/helpers/mock-server.ts:14-14]() |
| **Assertions** | Standard `expect` matches from `bun:test` [test/sdk/text.test.ts:1-1]() |
| **Mocking Modules** | `mock.module` for silencing UI components like spinners [test/polling/poll.test.ts:6-9]() |
| **Organization** | Mirroring `src/` (e.g., `test/sdk/` for `src/sdk/` or `test/commands/` for `src/commands/`) |

Sources: [test/helpers/mock-server.ts:14-14](), [test/sdk/text.test.ts:1-1](), [test/polling/poll.test.ts:6-9]()

## Test Infrastructure

To provide a hermetic testing environment, the suite relies on a local mock server and unit-level mocks for global functions like `fetch`.

### Mock Server Infrastructure
The `createMockServer` utility spins up a temporary HTTP server on a random available port [test/helpers/mock-server.ts:13-15](). It supports:
*   **Path Matching**: Exact match or prefix-based routing [test/helpers/mock-server.ts:21-31]().
*   **JSON Responses**: Helper for standard API payloads [test/helpers/mock-server.ts:49-54]().
*   **SSE Streaming**: Simulates Server-Sent Events for chat and music generation [test/helpers/mock-server.ts:56-64]().

### Polling and Global Mocks
For asynchronous tasks like video generation, the suite mocks `globalThis.fetch` to simulate multiple polling attempts and state transitions (e.g., from `Processing` to `Success`) [test/polling/poll.test.ts:35-52](). It also tests region detection logic by intercepting probes to `/v1/token_plan/remains` [test/auth/timeout-fix.test.ts:32-38]().

For details on the implementation of these helpers, see **[Test Infrastructure](#8.1)**.

Sources: [test/helpers/mock-server.ts:13-64](), [test/polling/poll.test.ts:35-52](), [test/auth/timeout-fix.test.ts:32-38]()

## System Testing Overview

The following diagram illustrates how the test suite bridges the gap between SDK/CLI logic and the simulated API environment.

### API Interaction Lifecycle in Tests
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI["'Generate a sunset image'"]
    end

    subgraph "Code Entity Space (Testing Infrastructure)"
        direction TB
        TestFile["test/sdk/image.test.ts"]
        MockSrv["createMockServer()"]
        SDK["MiniMaxSDK.image.generate()"]
        Handler["RouteHandler"]
        
        UI -.->|Invokes| TestFile
        TestFile -->|Setup| MockSrv
        TestFile -->|Execute| SDK
        SDK -->|HTTP POST /v1/image_generation| MockSrv
        MockSrv -->|Dispatch| Handler
        Handler -->|jsonResponse()| SDK
    end
```
Sources: [test/sdk/image.test.ts:41-67](), [test/helpers/mock-server.ts:1-11]()

## Test Coverage Areas

The test suite is divided into several primary domains:

### 1. Parameter Validation
These tests ensure that the CLI/SDK catches invalid inputs before making network requests.
*   **Dimension Checks**: Verifying image/video dimensions are multiples of 8 and within range [test/sdk/image.test.ts:125-147]().
*   **Dependency Logic**: Ensuring specific flags are used together (e.g., `last_frame_image` requiring `first_frame_image`) [test/sdk/video.test.ts:65-69]().
*   **Auth Style Fallback**: Testing that `detectRegion` probes both `Bearer` and `x-api-key` headers [test/auth/timeout-fix.test.ts:24-78]().

### 2. Command and API Tests
These tests verify that responses from the API are correctly handled and persisted.
*   **File Management**: Testing that `file delete` sends the correct `file_id` [test/commands/file/delete.test.ts:82-109]() and `file list` handles empty states [test/commands/file/list.test.ts:71-83]().
*   **File Persistence**: Testing that `ImageSDK.save` correctly writes base64 or URL data to the local filesystem [test/sdk/image.test.ts:70-103]().
*   **Streaming**: Asserting that SSE streams correctly skip empty events and parse content blocks [test/sdk/text.test.ts:40-75]().
*   **Polling Logic**: Verifying that the `poll()` engine handles timeouts and failure states correctly [test/polling/poll.test.ts:67-98]().

### 3. Alias and Registry Resolution
Tests in `test/commands/aliases.test.ts` ensure that command shorthands and flag aliases (like `--prompt` for `--message`) resolve to the correct execution nodes in the `CommandRegistry` [test/commands/aliases.test.ts:5-29]().

For detailed patterns on mocking and assertions, see **[Command and Auth Tests](#8.2)**.

### SDK Validation and Execution Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        Input["generate(params)"]
        Val["validateParams()"]
        Fetch["fetch(baseUrl)"]
        Mock["MockServer / RouteHandler"]
        Err["Throw Error"]

        Input --> Val
        Val -- "Invalid" --> Err
        Val -- "Valid" --> Fetch
        Fetch --> Mock
        Mock -->|Response| Fetch
    end
```
Sources: [test/sdk/image.test.ts:125-153](), [test/sdk/video.test.ts:58-107](), [test/commands/aliases.test.ts:31-49]()

## Child Pages
*   **[Test Infrastructure](#8.1)**: Deep dive into `mock-server.ts`, SSE simulation, and fixture organization.
*   **[Command and Auth Tests](#8.2)**: Detailed examples of testing individual CLI commands, credential resolution logic, and SDK parameter validation.

---

