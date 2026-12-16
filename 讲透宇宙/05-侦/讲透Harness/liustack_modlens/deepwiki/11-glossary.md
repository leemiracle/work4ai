<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 11 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/security.md](docs/security.md)
- [skills/modlens/SKILL.md](skills/modlens/SKILL.md)
- [skills/modlens/references/output-schema.md](skills/modlens/references/output-schema.md)
- [src/analyzer.ts](src/analyzer.ts)
- [src/prompt.ts](src/prompt.ts)
- [src/providers/antigravity.ts](src/providers/antigravity.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/recoverPaste/index.ts](src/recoverPaste/index.ts)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used in ModLens. It serves as a technical reference for onboarding engineers to understand the implementation and data flow of the vision bridge.

## Core Concepts

### Evidence vs. Impression
ModLens is designed to provide **Evidence**, not just a creative **Impression** of an image.
*   **Impression**: A high-level summary that might hallucinate details (e.g., "A chart showing growth").
*   **Evidence**: Structured data including full transcription, reading-order layout regions, and entity/relation lists [README.md:29-30](). The `uncertainty` field is used to record what cannot be read, rather than inventing details [docs/security.md:31-34]().

### Harness
A **Harness** is the AI agent environment where ModLens is installed (e.g., Claude Code, Codex, Pi, OpenCode).
*   Each harness has a unique way of storing user-pasted images (SQLite, JSONL, or temp files) [src/recoverPaste/index.ts:3-7]().
*   The `detectHarness` function identifies the environment via environment variables (like `CLAUDECODE` or `PI_CODING_AGENT`) or process ancestry [src/recoverPaste/detect.ts:18-18](), [src/recoverPaste/index.ts:32-32]().

### Vision Provider
A **Provider** is a concrete implementation of the `VisionProvider` interface that communicates with a vision model [src/providers/index.ts:43-62]().
*   **Subprocess Providers**: Execute an external CLI (e.g., `antigravity-cli`, `claude-cli`) [src/providers/index.ts:46-46]().
*   **Inline/API Providers**: Perform in-process network requests (e.g., `gemini-api`, `openai`) [src/providers/index.ts:47-47]().

---

## Technical Terms & Components

### Provider Chain (Failover)
A mechanism that attempts multiple vision providers in sequence until one succeeds or the chain is exhausted [CHANGELOG.md:5-5]().
*   **Logic**: A local image tries `antigravity-cli` first, while a remote URL tries inline API providers first to utilize SSRF guards [src/analyzer.ts:81-85](), [skills/modlens/SKILL.md:59-59]().
*   **Implementation**: `providerChain` in `src/providers/availability.ts` [src/analyzer.ts:6-6]().

### Workdir Isolation
A security feature where subprocess providers are run in a fresh, temporary directory with restricted permissions (`0600` for files, `0700` for directories) [docs/security.md:13-13](), [docs/security.md:23-23]().
*   **Implementation**: `analyzeImage` creates a `mkdtemp` directory and performs a real file copy (not a hardlink) to prevent providers from mutating original files [CHANGELOG.md:16-16](), [src/analyzer.ts:23-23]().

### SSRF Guards
Server-Side Request Forgery protections applied to remote image fetching.
*   **Features**: DNS pinning via `undici` Agent, blocked hostname lists, and rejection of private/loopback IP addresses [CHANGELOG.md:17-17]().
*   **Implementation**: Ported from `modsearch` to `fetchRemoteImageBase64` [CHANGELOG.md:17-17]().

### Output Envelope
The top-level JSON structure returned by the `modlens analyze` command.
*   **Fields**: `image`, `provider`, `result`, and `meta` (containing `attempts` and `warnings`) [skills/modlens/references/output-schema.md:3-18]().
*   **Implementation**: `AnalyzeResult` interface in `src/analyzer.ts` [src/analyzer.ts:34-49]().

---

## Architecture Diagrams

### From Natural Language to Code Entities (Analysis Flow)
This diagram maps the user's request to the internal functions and classes that process it.

```mermaid
graph TD
    User["User: 'What is in this image?'"] --> Launcher["scripts/run.sh / run.ps1"]
    Launcher --> CLI["src/index.ts (CLI entry)"]
    CLI --> AnalyzeCmd["analyzeImage() [src/analyzer.ts]"]
    
    subgraph "Provider Orchestration"
        AnalyzeCmd --> Chain["providerChain() [src/providers/availability.ts]"]
        Chain --> Provider["VisionProvider Interface [src/providers/index.ts]"]
    end
    
    subgraph "Execution & Security"
        Provider --> Subprocess["runProvider() [src/analyzer.ts]"]
        Subprocess --> Isolation["mkdtempSync() [fs]"]
        Subprocess --> Exec["spawn() [child_process]"]
    end
    
    Exec --> Result["AnalyzeResult [src/analyzer.ts]"]
    Result --> Output["VISION_RESULT_SCHEMA [src/schema.ts]"]
```
**Sources:** [src/analyzer.ts:70-170](), [src/providers/index.ts:43-62](), [src/schema.ts:18-18]().

### Paste Recovery Logic
This diagram shows how the system bridges the "Natural Language Space" of a chat session to the "Code Entity Space" of database/file adapters.

```mermaid
graph TD
    UserReq["'Recover my last paste'"] --> RecPaste["recover-paste command"]
    RecPaste --> Detect["detectHarness() [src/recoverPaste/detect.ts]"]
    
    Detect --> PS["harnessFromPsTable()"]
    Detect --> ENV["Fingerprints (CLAUDECODE, etc)"]
    
    Detect --> AdapterSelect["HarnessAdapter [src/recoverPaste/types.ts]"]
    
    subgraph "Adapters"
        AdapterSelect --> Claude["claudeAdapter [src/recoverPaste/adapters/claude.ts]"]
        AdapterSelect --> Pi["piAdapter [src/recoverPaste/adapters/pi.ts]"]
        AdapterSelect --> OpenCode["opencodeAdapter [src/recoverPaste/adapters/opencode.ts]"]
    end
    
    OpenCode --> DB["node:sqlite queries"]
    Claude --> JSONL["jsonlSource()"]
    
    DB --> Files["prepareOutDir() (0700)"]
    JSONL --> Files
    Files --> Final["RecoverResult [src/recoverPaste/types.ts]"]
```
**Sources:** [src/recoverPaste/index.ts:56-56](), [src/recoverPaste/detect.ts:18-18](), [src/recoverPaste/index.ts:74-123]().

---

## Data Structures

### Vision Result Schema (v2)
The `result` field in the output envelope must strictly adhere to this schema.

| Field | Type | Description |
| :--- | :--- | :--- |
| `summary` | `string` | High-level description of the image. |
| `ocr.full_text` | `string` | All transcribed text. |
| `layout.regions` | `Array` | List of regions with `type` (e.g., `table`, `code`) and `reading_order`. |
| `semantics.entities` | `Array` | Named entities found in the image. |
| `uncertainty` | `Array<string>` | Explicit notes on what was unreadable. |

**Sources:** [skills/modlens/references/output-schema.md:22-57](), [src/schema.ts:18-18]().

### Analyze Attempt
Used in `meta.attempts` to track the failover history.

| Field | Type | Description |
| :--- | :--- | :--- |
| `provider` | `string` | Name of the provider tried. |
| `ok` | `boolean` | Whether the attempt succeeded. |
| `durationSeconds` | `number` | Time taken for this specific attempt. |
| `error` | `string?` | Truncated error message if `ok` is false. |

**Sources:** [src/analyzer.ts:27-32]().