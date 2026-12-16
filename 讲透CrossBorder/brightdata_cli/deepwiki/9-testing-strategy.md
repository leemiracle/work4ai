<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 9 Testing Strategy · fetched 2026-11-17 -->

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/browser/daemon.test.ts](src/__tests__/browser/daemon.test.ts)
- [src/__tests__/commands/browser.test.ts](src/__tests__/commands/browser.test.ts)
- [src/__tests__/commands/scraper.test.ts](src/__tests__/commands/scraper.test.ts)
- [src/__tests__/utils/client.retry.test.ts](src/__tests__/utils/client.retry.test.ts)
- [vitest.config.mjs](vitest.config.mjs)

</details>



The Bright Data CLI employs a comprehensive testing suite powered by **Vitest** [vitest.config.mjs:1-15](). The strategy focuses on unit and integration testing of command logic, utility functions, and the browser daemon. The architecture relies heavily on mocking external side effects (network, filesystem, TTY) to ensure deterministic results.

## Test Architecture and Configuration

The test runner is configured to use the Node.js environment and targets files matching `src/**/*.test.ts` [vitest.config.mjs:6-7](). Coverage is measured using the `v8` provider [vitest.config.mjs:9]().

### Test File Layout
- **`src/__tests__/commands/`**: Contains tests for CLI command handlers (e.g., `scraper.test.ts`, `browser.test.ts`). These tests verify flag parsing, API request construction, and output formatting.
- **`src/__tests__/utils/`**: Tests for core infrastructure like the HTTP client's retry logic (`client.retry.test.ts`) and polling engine.
- **`src/__tests__/browser/`**: Focuses on the `BrowserDaemon` lifecycle and IPC communication.

### Natural Language Space to Code Entity Space: Test Infrastructure

| System Concept | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Test Runner** | `vitest` [vitest.config.mjs:3]() | Executes tests and manages globals/mocks. |
| **Command Mocking** | `vi.hoisted` [src/__tests__/commands/scraper.test.ts:9]() | Defines mocks before module imports to intercept dependencies. |
| **HTTP Mocking** | `mocks.post` / `mocks.get` [src/__tests__/commands/scraper.test.ts:23-26]() | Intercepts `src/utils/client.ts` calls. |
| **UI Mocking** | `mocks.print` / `mocks.fail` [src/__tests__/commands/scraper.test.ts:36-42]() | Captures console output and simulates non-TTY environments. |

Sources: [vitest.config.mjs:1-15](), [src/__tests__/commands/scraper.test.ts:1-50](), [src/__tests__/commands/browser.test.ts:1-70]()

## Mocking Patterns

The CLI tests utilize a consistent pattern for mocking core utilities to isolate the logic under test.

### Fetch and HTTP Client Mocking
Commands do not make real network calls. Instead, `src/utils/client.ts` is mocked globally within test files [src/__tests__/commands/scraper.test.ts:23-26](). For specific low-level `fetch` tests, `vi.spyOn(global, 'fetch')` is used to simulate raw HTTP responses [src/__tests__/commands/scraper.test.ts:158-162]().

### Filesystem and TTY Mocking
To prevent tests from polluting the host machine, `node:fs` is mocked to intercept calls like `existsSync` and `readdirSync` [src/__tests__/commands/browser.test.ts:26-31](). TTY-dependent behavior is controlled by setting `is_tty: false` in the `output` utility mock [src/__tests__/commands/scraper.test.ts:41]().

### Browser Daemon Mocking
For browser command tests, the `BrowserDaemon` lifecycle and IPC transport are mocked to avoid spawning actual Playwright instances or opening sockets [src/__tests__/commands/browser.test.ts:33-48]().

### Interaction Diagram: Mocking and Command Execution
The following diagram shows how a command handler (e.g., `handle_browser_open`) interacts with mocked infrastructure during a test.

"Command Execution Flow with Mocks"
```mermaid
sequenceDiagram
    participant T as Vitest Runner
    participant C as handle_browser_open
    participant MA as Mock: utils/auth
    participant MD as Mock: browser/lifecycle
    participant MO as Mock: utils/output

    T->>C: call handle_browser_open(url, opts)
    C->>MA: ensure_authenticated()
    MA-->>C: return "api_key"
    C->>MD: ensure_daemon(session, cfg)
    MD-->>C: void (success)
    C->>MD: send_command(session, {action: "navigate"})
    MD-->>C: return {success: true, data: {status: 200}}
    C->>MO: success("Navigated to...")
    MO-->>C: void
    C->>T: return
```
Sources: [src/__tests__/commands/browser.test.ts:98-140](), [src/__tests__/commands/scraper.test.ts:134-153]()

## Key Test Utilities and Logic

### HTTP Retry Logic Testing
The `compute_backoff` utility is tested to ensure it follows an exponential growth pattern with full-jitter [src/__tests__/utils/client.retry.test.ts:8-39]().
- **Exponential Growth**: Verified by sampling minimum delays across attempts [src/__tests__/utils/client.retry.test.ts:10-22]().
- **Jitter**: Verified by ensuring delays fall within the range `[exp/2, exp]` [src/__tests__/utils/client.retry.test.ts:29-39]().

### Scraper Hint Matching
Tests verify that `SCRAPER_BODY_HINTS` correctly identify specific error strings from the API, such as the "parallel-job cap" or "stub-collector" 403 errors [src/__tests__/commands/scraper.test.ts:103-131](). This ensures the CLI provides actionable advice rather than generic error messages.

### Browser Daemon Unit Tests
The `src/__tests__/browser/daemon.test.ts` file uses elaborate mock classes for Playwright entities (`Mock_browser`, `Mock_context`, `Mock_page`) to test the daemon's internal state management without a real browser [src/__tests__/browser/daemon.test.ts:43-250]().

"Browser Daemon Test Architecture"
```mermaid
graph TD
    subgraph "Test Entity Space"
        T[("Vitest Suite")]
        MB["Mock_browser"]
        MC["Mock_context"]
        MP["Mock_page"]
    end

    subgraph "Code Entity Space"
        BD["BrowserDaemon"]
        HA["handle_request"]
        IS["idle_timer"]
    end

    T -- "instantiates" --> BD
    BD -- "manages" --> MB
    MB -- "contains" --> MC
    MC -- "contains" --> MP
    
    T -- "sends IPC command" --> HA
    HA -- "updates" --> IS
    HA -- "interacts with" --> MP
```
Sources: [src/__tests__/browser/daemon.test.ts:9-18](), [src/__tests__/browser/daemon.test.ts:43-250](), [src/__tests__/commands/browser.test.ts:125-135]()

### Command Argument Validation
Tests for `handle_run_scraper` verify the resolution of inputs from positional arguments, `--urls` flags, and `--input-file` sources [src/__tests__/commands/scraper.test.ts:61-91]().

Sources: [src/__tests__/utils/client.retry.test.ts:1-45](), [src/__tests__/commands/scraper.test.ts:103-173](), [src/__tests__/browser/daemon.test.ts:1-250]()

---

