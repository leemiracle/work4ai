<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 3 Core Infrastructure · fetched 2026-11-17 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/utils/client.test.ts](src/__tests__/utils/client.test.ts)
- [src/__tests__/utils/output.test.ts](src/__tests__/utils/output.test.ts)
- [src/utils/client.ts](src/utils/client.ts)
- [src/utils/global-opts.ts](src/utils/global-opts.ts)
- [src/utils/output.ts](src/utils/output.ts)
- [src/utils/polling.ts](src/utils/polling.ts)
- [src/utils/spinner.ts](src/utils/spinner.ts)

</details>



The Bright Data CLI relies on a suite of shared utilities designed to provide consistent behavior across all commands. These utilities handle the complexities of network communication, asynchronous job tracking, and user interface consistency.

## Shared Utility Ecosystem

The infrastructure is built to be generic, allowing high-level commands (like `scrape` or `discover`) to focus on domain logic while the core handles retries, terminal styling, and data serialization.

### Logic Flow and Code Entities

The following diagram illustrates how a typical command execution interacts with the core infrastructure components.

**Command Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs command"]
        Result["Formatted Output"]
    end

    subgraph "Code Entity Space"
        Command["Command Handler (e.g., handle_scrape)"]
        GlobalOpts["register_global_option_propagation"]
        Client["request / post / get"]
        Polling["poll_until"]
        Output["print / serialize"]
        Spinner["spinner.start"]
    end

    User --> GlobalOpts
    GlobalOpts --> Command
    Command --> Spinner
    Command --> Client
    Client -.-> Polling
    Polling --> Client
    Command --> Output
    Output --> Result

    style GlobalOpts stroke-dasharray: 5 5
```
**Sources:** [src/utils/global-opts.ts:32-37](), [src/utils/client.ts:87-91](), [src/utils/polling.ts:46-76](), [src/utils/output.ts:168-187]()

---

## HTTP Client

The `request` utility in `src/utils/client.ts` is the primary interface for the Bright Data API. It encapsulates authentication via the `Authorization: Bearer` header and implements robust error handling.

- **Resilience:** It automatically retries transient errors (429, 500, 502, 503, 504) using exponential backoff with jitter via `compute_backoff`.
- **Intelligent Errors:** Beyond standard HTTP status codes, it parses custom Bright Data error headers (`x-brd-error` and `x-luminati-error`) and matches response bodies against a `Body_hint` pattern to provide actionable troubleshooting advice.

For details, see [HTTP Client](#3.1).

**Sources:** [src/utils/client.ts:3-6](), [src/utils/client.ts:77-85](), [src/utils/client.ts:122-125](), [src/utils/client.ts:17-33]()

---

## Polling Engine

Many Bright Data operations, such as AI-powered discovery or large-scale dataset generation, are asynchronous. The `poll_until` utility provides a standardized way to track these jobs.

- **Configuration:** It uses `Poll_opts` to define running statuses, polling intervals, and timeouts.
- **Feedback:** It supports an `on_running` callback, often used to update the CLI spinner with the current job status.

For details, see [Polling Engine](#3.2).

**Sources:** [src/utils/polling.ts:8-16](), [src/utils/polling.ts:46-76]()

---

## Output and UI Utilities

The CLI ensures a consistent look and feel through shared UI helpers that adapt based on whether the output is a TTY or a redirected file.

| Utility | File | Purpose |
| :--- | :--- | :--- |
| `print` | `src/utils/output.ts` | Main entry point for data output; handles `-o` file writing and format selection. |
| `serialize` | `src/utils/output.ts` | Converts data structures into `json`, `csv`, `markdown`, or `html`. |
| `spinner` | `src/utils/spinner.ts` | Provides an ANSI-based progress indicator for long-running tasks. |
| `global-opts` | `src/utils/global-opts.ts` | Propagates flags like `--api-key` from the root program to subcommands. |

For details, see [Output Formatting and UI Utilities](#3.3).

**Sources:** [src/utils/output.ts:152-166](), [src/utils/output.ts:168-187](), [src/utils/spinner.ts:10-29](), [src/utils/global-opts.ts:16-27]()

---

## System Integration Map

The relationship between the core utilities and the external environment is managed through configuration resolution and terminal detection.

**Core Infrastructure Integration**
```mermaid
graph LR
    subgraph "Environment"
        ENV["process.env"]
        FS["File System (.json)"]
        TTY["Terminal (TTY)"]
    end

    subgraph "src/utils"
        Config["config.ts"]
        Client["client.ts"]
        Output["output.ts"]
        Global["global-opts.ts"]
    end

    FS --> Config
    Config --> Client
    ENV --> Global
    Global --> Client
    Client --> Output
    Output --> TTY
    Output --> FS
```
**Sources:** [src/utils/client.ts:92-95](), [src/utils/output.ts:4-7](), [src/utils/output.ts:175-183](), [src/utils/global-opts.ts:32-37]()

---

