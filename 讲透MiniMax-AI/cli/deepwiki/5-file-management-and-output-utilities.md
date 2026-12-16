<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/cli · page 5 File Management and Output Utilities · fetched 2026-12-14 -->

# File Management and Output Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/file/delete.ts](src/commands/file/delete.ts)
- [src/commands/file/list.ts](src/commands/file/list.ts)
- [src/commands/file/upload.ts](src/commands/file/upload.ts)
- [src/files/download.ts](src/files/download.ts)
- [src/output/status-bar.ts](src/output/status-bar.ts)
- [test/files/download.test.ts](test/files/download.test.ts)

</details>



This section provides an overview of how the `mmx-cli` handles persistent file storage on the MiniMax platform and the shared infrastructure used to render data to the terminal. These utilities ensure a consistent user experience across different command groups, such as vision, video, and speech synthesis.

## Overview

The file management system allows users to upload local assets (documents, images) to MiniMax storage, which can then be referenced by `file_id` in subsequent AI generation tasks. Complementing this is the output subsystem, which handles ANSI-colored status bars, progress indicators for long-running downloads, and multi-format data rendering (Text vs. JSON).

### System Interaction Map

The following diagram illustrates the relationship between the File Management commands and the Output Utilities.

**File and Output Logic Flow**
```mermaid
graph TD
    subgraph "Command Space"
        UPLOAD["mmx file upload"]
        LIST["mmx file list"]
        DELETE["mmx file delete"]
    end

    subgraph "File Entity Space (src/client/)"
        FUE["fileUploadEndpoint()"]
        FLE["fileListEndpoint()"]
        FDE["fileDeleteEndpoint()"]
    end

    subgraph "Output Entity Space (src/output/)"
        FO["formatOutput()"]
        DOF["detectOutputFormat()"]
        FT["formatTable()"]
        FJ["formatJson()"]
    end

    UPLOAD -->|"POST"| FUE
    LIST -->|"GET"| FLE
    DELETE -->|"POST"| FDE
    
    LIST --> DOF
    DOF --> FO
    FO --> FT
    FO --> FJ
```
Sources: [src/commands/file/list.ts:18-48](), [src/commands/file/delete.ts:43-58](), [src/client/endpoints.ts:47-57](), [src/output/formatter.ts:16-23]()

---

## File Commands

The `mmx file` command group manages remote assets. Uploaded files are assigned a unique `file_id` by the server, which is the primary handle used by other services like the Vision VLM or Video generation models.

*   **Upload**: Uses `FormData` and `Blob` to stream local files to the server [src/commands/file/upload.ts:56-62](). It supports a `--purpose` flag (defaulting to `retrieval`) which determines how the file is indexed [src/commands/file/upload.ts:48-62]().
*   **List**: Fetches a list of all files currently stored in the user's account using the `fileListEndpoint` [src/client/endpoints.ts:51-53](). It renders details such as `file_id`, `filename`, `purpose`, and `bytes` (formatted to KB) [src/commands/file/list.ts:38-44]().
*   **Delete**: Removes a specific file from MiniMax storage using its unique ID [src/commands/file/delete.ts:12-14](). It requires a `--file-id` flag or interactive prompt [src/commands/file/delete.ts:22-34]().
*   **Download Utility**: A shared `downloadFile` function handles binary retrieval with an integrated progress bar, automatic HTTPS forcing for reliability, and an exponential backoff retry mechanism [src/files/download.ts:12-32]().

For detailed implementation of the upload pipeline and file-id lifecycle, see **[File Commands](#5.1)**.

Sources: [src/commands/file/upload.ts:56-62](), [src/commands/file/list.ts:38-47](), [src/commands/file/delete.ts:43-48](), [src/files/download.ts:12-108]()

---

## Output Formatting and Progress

The output subsystem is responsible for translating raw API responses into human-readable or machine-parseable formats. It also manages the terminal's visual state during interactive sessions.

### Formatting Logic
The CLI uses `detectOutputFormat` to determine if the user prefers `text` or `json`. If the output is not a TTY (e.g., piped to another process), it defaults to `json` [src/output/formatter.ts:6-14]().
*   **JSON**: Handled by `formatJson`, which typically provides the raw API response structure [src/output/formatter.ts:18-19]().
*   **Text**: Handled by `formatText`, which often utilizes `formatTable` to render structured data like file lists into aligned columns [src/commands/file/list.ts:46-47]().

### Visual and Progress Utilities
*   **Status Bar**: `maybeShowStatusBar` renders a high-contrast ANSI TrueColor header on `stderr`. It displays the active config path, API URL, and a masked version of the API key to provide context without cluttering `stdout` [src/output/status-bar.ts:27-46]().
*   **Progress Indicators**: Long-running operations use `createProgressBar` (for downloads) or spinners to provide visual feedback [src/files/download.ts:46-48]().
*   **Dry Run**: Commands support a `config.dryRun` check that intercepts the execution flow to print the intended request payload instead of performing the actual network request [src/commands/file/upload.ts:51-54]().

**Output Formatting Entity Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Terminal Table"
        "Machine JSON"
        "Context Header"
        "Download Tracker"
    end

    subgraph "Code Entity Space (src/output/)"
        "Terminal Table" --- FT["formatTable()"]
        "Machine JSON" --- FJ["formatJson()"]
        "Context Header" --- MSB["maybeShowStatusBar()"]
        "Download Tracker" --- CPB["createProgressBar()"]
    end
```
Sources: [src/output/formatter.ts:6-29](), [src/output/status-bar.ts:27-46](), [src/files/download.ts:46-48]()

For details on the formatting subsystem, ANSI rendering, and audio saving, see **[Output Formatting and Progress](#5.2)**.

Sources: [src/output/formatter.ts:1-29](), [src/output/status-bar.ts:11-17](), [src/files/download.ts:110-115]()

---

