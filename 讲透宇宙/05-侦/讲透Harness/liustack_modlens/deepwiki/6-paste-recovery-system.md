<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 6 Paste Recovery System · fetched 2026-11-13 -->

# Paste Recovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prompt.ts](src/prompt.ts)
- [src/recoverPaste/index.test.ts](src/recoverPaste/index.test.ts)
- [src/recoverPaste/index.ts](src/recoverPaste/index.ts)

</details>



The Paste Recovery System is a specialized subsystem in ModLens designed to bridge the gap between user interfaces (harnesses) and the `analyze` engine. When a user pastes an image directly into an AI agent's chat interface (like Claude Code or Pi), the image bytes are typically stored in local session logs or databases before being sent to the model.

Because these images do not exist as standalone files on disk, the `recover-paste` subsystem identifies the active session, extracts the raw image bytes from internal storage, and saves them to a secure temporary directory for analysis [src/recoverPaste/index.ts:1-7]().

## System Architecture

The recovery process follows a structured pipeline: detection of the environment, identification of the relevant session storage, and extraction via a harness-specific adapter.

### Core Orchestration
The main entry point is `recoverPastedImages`, which orchestrates the detection and extraction logic [src/recoverPaste/index.ts:163-163]().

Title: Paste Recovery Flow
```mermaid
graph TD
    subgraph "CLI Space"
        A["recover-paste command"] --> B["locateSource()"]
    end

    subgraph "Detection & Adapters"
        B --> C["detectHarness()"]
        B --> D["ADAPTERS"]
        D --> D1["claudeAdapter"]
        D --> D2["piAdapter"]
        D --> D3["opencodeAdapter"]
    end

    subgraph "File System"
        E["prepareOutDir()"]
        F["Recovered Images (0600)"]
    end

    B --> E
    D1 -- "JSONL" --> G["jsonlSource"]
    D2 -- "JSONL" --> G
    D3 -- "SQLite" --> H["opencodeSourceFor"]
    G --> I["extractUserImages()"]
    H --> I
    I --> F
```
**Sources:** [src/recoverPaste/index.ts:56-56](), [src/recoverPaste/index.ts:138-138](), [src/recoverPaste/index.ts:163-163]()

## Harness Detection

Before images can be recovered, ModLens must determine which AI agent harness is currently running the tool. This is achieved through a multi-layered detection strategy:
1.  **Explicit Overrides:** Checking the `MODLENS_HARNESS` environment variable.
2.  **Process Ancestry:** Walking the process tree (`ps`) to find known parent binaries (e.g., `claude`, `pi`).
3.  **Environment Fingerprints:** Identifying unique environment variables like `CLAUDECODE`, `PI_CODING_AGENT`, or `CODEX_THREAD_ID`.

For a deep dive into the detection logic and Windows-specific fallback behaviors, see **[Harness Detection (#6.1)]()**.

**Sources:** [src/recoverPaste/index.ts:18-18](), [src/recoverPaste/detect.ts:1-20]()

## Harness Adapters

Each supported harness uses a different storage mechanism. ModLens abstracts these differences using a per-harness adapter model defined in the `ADAPTERS` registry [src/recoverPaste/index.ts:56-56]().

| Harness | Storage Format | Adapter Implementation |
| :--- | :--- | :--- |
| **Claude Code** | JSONL Transcripts | `claudeAdapter` |
| **Pi** | JSONL Sessions | `piAdapter` |
| **OpenCode** | SQLite Database | `opencodeAdapter` |
| **Codex** | Path-tag Guidance | (Manual Path Resolution) |

### Session Targeting & Slug Collisions
Adapters use "slugs" to map the current working directory (CWD) to a specific session file. For example, `claudeProjectSlug` transforms a path like `/Users/dev/app` into `-Users-dev-app` to locate the correct transcript [src/recoverPaste/index.test.ts:73-78]().

For details on how each adapter parses data and handles platform-specific path normalization, see **[Harness Adapters (#6.2)]()**.

**Sources:** [src/recoverPaste/index.ts:15-17](), [src/recoverPaste/index.ts:56-56](), [src/recoverPaste/index.test.ts:72-84]()

## Security & Isolation

Recovered images often contain sensitive information (e.g., screenshots of internal dashboards). ModLens enforces strict security constraints during recovery:

*   **Directory Isolation:** By default, images are recovered into a fresh `mkdtemp` directory with `0700` permissions, ensuring they are only readable by the current user [src/recoverPaste/index.ts:74-78]().
*   **Symlink Protection:** The system refuses to write to an `--out-dir` that is a symbolic link to prevent redirection to world-readable locations [src/recoverPaste/index.ts:95-99]().
*   **Ownership Validation:** On POSIX systems, ModLens verifies that the output directory is owned by the current `uid` and lacks group/world access bits [src/recoverPaste/index.ts:109-121]().

**Sources:** [src/recoverPaste/index.ts:59-73](), [src/recoverPaste/index.ts:74-123]()

---

