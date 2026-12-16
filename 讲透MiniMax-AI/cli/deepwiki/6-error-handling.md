<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/cli · page 6 Error Handling · fetched 2026-12-14 -->

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ERRORS.md](ERRORS.md)
- [bin/mmx](bin/mmx)
- [bun.lock](bun.lock)
- [src/errors/api.ts](src/errors/api.ts)
- [src/errors/base.ts](src/errors/base.ts)
- [src/errors/codes.ts](src/errors/codes.ts)
- [src/errors/handler.ts](src/errors/handler.ts)
- [src/sdk/file/index.ts](src/sdk/file/index.ts)
- [src/sdk/index.ts](src/sdk/index.ts)
- [test/errors/api.test.ts](test/errors/api.test.ts)
- [test/errors/base.test.ts](test/errors/base.test.ts)
- [test/sdk/file.test.ts](test/sdk/file.test.ts)

</details>



The MiniMax CLI implements a centralized error handling strategy designed to provide actionable feedback to users while maintaining machine-readable exit codes and JSON output for automation.

## The Error Subsystem

The core of the error handling logic resides in `src/errors/`, where exceptions are categorized, mapped from API responses, and serialized for the terminal.

### CLIError Class
The `CLIError` class is the primary exception type used throughout the application. It extends the native `Error` class to include CLI-specific metadata.

*   **`exitCode`**: A numeric code from the `ExitCode` enum [src/errors/codes.ts:1-10]().
*   **`hint`**: An optional string providing troubleshooting steps (e.g., "Check your network connection") [src/errors/base.ts:5-11]().
*   **`toJSON()`**: Method used to serialize the error when the CLI is run with `--output json` [src/errors/base.ts:14-22]().

### SDKError Class
The `SDKError` class extends `CLIError` and is specifically used within the SDK layer (e.g., `src/sdk/file/index.ts`) to signal issues like missing files before an API request is made [src/errors/base.ts:25-35]().

### Exit Codes
The CLI uses specific exit codes to allow scripts to react to different failure modes:

| Code | Name | Description |
| :--- | :--- | :--- |
| `0` | `SUCCESS` | Command completed successfully [src/errors/codes.ts:2-2](). |
| `1` | `GENERAL` | Unspecified runtime error or filesystem failure [src/errors/codes.ts:3-3](). |
| `2` | `USAGE` | Invalid command-line arguments or flags [src/errors/codes.ts:4-4](). |
| `3` | `AUTH` | Authentication failed (expired tokens, invalid API key) [src/errors/codes.ts:5-5](). |
| `4` | `QUOTA` | Rate limit reached or insufficient balance [src/errors/codes.ts:6-6](). |
| `5` | `TIMEOUT` | Request timed out (client-side or gateway) [src/errors/codes.ts:7-7](). |
| `6` | `NETWORK` | DNS, proxy, or connection refused errors [src/errors/codes.ts:8-8](). |
| `10` | `CONTENT_FILTER` | Input/Output blocked by MiniMax safety filters [src/errors/codes.ts:9-9](). |

Sources: [src/errors/codes.ts:1-13](), [src/errors/base.ts:1-35](), [src/sdk/file/index.ts:30-30]()

## Error Handling Pipeline

The `handleError` function in `src/errors/handler.ts` serves as the global catch-all for the CLI. It performs heuristic analysis on unknown errors to convert them into structured `CLIError` instances.

### Network and Filesystem Heuristics
When a raw `Error` or `NodeJS.ErrnoException` is caught, `handleError` inspects the message and error codes:

1.  **Timeout Heuristics**: Converts `AbortError`, `TimeoutError`, or messages containing "timed out" into `ExitCode.TIMEOUT` [src/errors/handler.ts:22-36]().
2.  **Network Heuristics**: Matches strings like `ECONNREFUSED`, `ENOTFOUND`, `getaddrinfo`, or `proxy` to assign `ExitCode.NETWORK` [src/errors/handler.ts:51-81]().
3.  **Filesystem Heuristics**: Maps Node.js codes (e.g., `ENOENT`, `EACCES`, `ENOSPC`, `EPERM`, `EISDIR`) to `ExitCode.GENERAL` with specific hints like "Disk full" or "Permission denied" [src/errors/handler.ts:84-113]().

### Serialization Logic
The pipeline checks the `MINIMAX_OUTPUT` environment variable via `detectOutputFormat` to determine presentation:
*   **JSON Mode**: Writes a structured JSON object to `stderr` via `err.toJSON()` [src/errors/handler.ts:9-10]().
*   **Text Mode**: Writes a message and indented hint to `stderr` [src/errors/handler.ts:12-17]().

**Error Resolution Flow**
Title: "Error Handling Data Flow"
```mermaid
graph TD
    subgraph "ErrorSources"
        A["Native Error"]
        B["ApiErrorBody"]
        C["CLIError / SDKError"]
    end

    subgraph "Logic: src/errors/handler.ts"
        D["handleError(err)"]
        E["mapApiError(status, body)"]
        F{"instanceof CLIError?"}
        G["Heuristic Matching (Regex/Code)"]
    end

    subgraph "Output: src/output/formatter.ts"
        H["detectOutputFormat()"]
        I["stderr.write(JSON)"]
        J["stderr.write(Text + Hint)"]
    end

    A --> D
    B --> E
    E --> C
    C --> D
    D --> F
    F -- "No" --> G
    G --> C
    F -- "Yes" --> H
    H -- "json" --> I
    H -- "text" --> J
    I --> K["process.exit(code)"]
    J --> K
```
Sources: [src/errors/handler.ts:5-124](), [src/errors/api.ts:31-96](), [src/output/formatter.ts:3-10]()

## API Error Mapping

The `mapApiError` function translates MiniMax API responses into `CLIError` objects. It handles standard HTTP status codes and MiniMax-specific application-level errors.

### Application-Level Errors (`base_resp`)
The CLI recognizes specific status codes returned in the JSON body, even if the HTTP status is 200/400:
*   **Codes 1002, 1039**: Mapped to `ExitCode.CONTENT_FILTER` [src/errors/api.ts:64-70]().
*   **Codes 1028, 1030**: Mapped to `ExitCode.QUOTA` (Insufficient balance) [src/errors/api.ts:73-80]().
*   **Code 2061**: Mapped to `ExitCode.QUOTA` (Model not supported by plan) [src/errors/api.ts:83-90]().

### Plan-Specific Hints
`mapApiError` uses `planHintForUrl` to suggest upgrades based on the endpoint. For example, requests to `/music_generation` failing with quota errors trigger a hint that Music-2.6 requires the Max plan [src/errors/api.ts:16-24]().

**API Error Mapping Entities**
Title: "API Response to CLIError Mapping"
```mermaid
classDiagram
    class ApiErrorBody {
        +base_resp: Object
        +error: Object
    }
    class mapApiError {
        +status: number
        +body: ApiErrorBody
        +url: string
    }
    class CLIError {
        +message: string
        +exitCode: ExitCode
        +hint: string
        +toJSON()
    }
    class SDKError {
        +name: "SDKError"
    }
    
    ApiErrorBody --* mapApiError : "Input"
    mapApiError ..> CLIError : "Instantiates"
    CLIError <|-- SDKError : "Inherits"
    CLIError --* ExitCode : "Uses"
```
Sources: [src/errors/api.ts:4-14](), [src/errors/api.ts:31-45](), [src/errors/codes.ts:1-10](), [src/errors/base.ts:25-35]()

## Error Reference (ERRORS.md)

The project maintains an `ERRORS.md` file that serves as a comprehensive catalog of all user-facing error scenarios.

### Common Scenarios
*   **Auth**: API key rejection (401/403) [src/errors/api.ts:39-45]() and OAuth token exchange failures [ERRORS.md:16-16]().
*   **Video**: Task failures with `status_msg` [ERRORS.md:81-82]() and polling timeouts [ERRORS.md:85-85]().
*   **Text**: Invalid JSON in `--messages-file` or `--tool` arguments [ERRORS.md:49-52]().
*   **Filesystem**: Disk full errors during audio or video synthesis [ERRORS.md:104-104](), [ERRORS.md:119-119]().
*   **SDK**: Pre-flight checks like `File not found` during upload [src/sdk/file/index.ts:29-31]().

Sources: [ERRORS.md:1-210](), [src/errors/api.ts:16-96](), [src/sdk/file/index.ts:20-77]()

---

