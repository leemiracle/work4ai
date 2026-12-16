<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/pipe-store-publishing/app-submission-dialog.jpg](.github/pr-assets/pipe-store-publishing/app-submission-dialog.jpg)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [apps/screenpipe-app-tauri/components/__tests__/pipe-store-submission.test.tsx](apps/screenpipe-app-tauri/components/__tests__/pipe-store-submission.test.tsx)
- [apps/screenpipe-app-tauri/components/pipe-store-submission.tsx](apps/screenpipe-app-tauri/components/pipe-store-submission.tsx)
- [apps/screenpipe-app-tauri/components/settings/general-settings.tsx](apps/screenpipe-app-tauri/components/settings/general-settings.tsx)
- [apps/screenpipe-app-tauri/components/settings/privacy-section.tsx](apps/screenpipe-app-tauri/components/settings/privacy-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/recording-settings.tsx](apps/screenpipe-app-tauri/components/settings/recording-settings.tsx)
- [apps/screenpipe-app-tauri/components/update-banner.tsx](apps/screenpipe-app-tauri/components/update-banner.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx](apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx)
- [apps/screenpipe-app-tauri/lib/pipe-store-submission.ts](apps/screenpipe-app-tauri/lib/pipe-store-submission.ts)
- [apps/screenpipe-app-tauri/lib/utils/tauri.ts](apps/screenpipe-app-tauri/lib/utils/tauri.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/commands.rs](apps/screenpipe-app-tauri/src-tauri/src/commands.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs](apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/health.rs](apps/screenpipe-app-tauri/src-tauri/src/health.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/main.rs](apps/screenpipe-app-tauri/src-tauri/src/main.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/recording.rs](apps/screenpipe-app-tauri/src-tauri/src/recording.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/server_core.rs](apps/screenpipe-app-tauri/src-tauri/src/server_core.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/store.rs](apps/screenpipe-app-tauri/src-tauri/src/store.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/tray.rs](apps/screenpipe-app-tauri/src-tauri/src/tray.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/updates.rs](apps/screenpipe-app-tauri/src-tauri/src/updates.rs)
- [crates/screenpipe-config/src/recording.rs](crates/screenpipe-config/src/recording.rs)
- [crates/screenpipe-engine/src/analytics.rs](crates/screenpipe-engine/src/analytics.rs)
- [crates/screenpipe-engine/src/bin/screenpipe-engine.rs](crates/screenpipe-engine/src/bin/screenpipe-engine.rs)
- [crates/screenpipe-engine/src/cli/mod.rs](crates/screenpipe-engine/src/cli/mod.rs)
- [crates/screenpipe-engine/src/lib.rs](crates/screenpipe-engine/src/lib.rs)
- [crates/screenpipe-engine/src/recording_config.rs](crates/screenpipe-engine/src/recording_config.rs)
- [crates/screenpipe-engine/src/resource_monitor.rs](crates/screenpipe-engine/src/resource_monitor.rs)
- [crates/screenpipe-engine/src/routes/mod.rs](crates/screenpipe-engine/src/routes/mod.rs)
- [crates/screenpipe-engine/src/routes/request_origin.rs](crates/screenpipe-engine/src/routes/request_origin.rs)
- [crates/screenpipe-engine/src/server.rs](crates/screenpipe-engine/src/server.rs)
- [crates/screenpipe-engine/src/telemetry_reporting.rs](crates/screenpipe-engine/src/telemetry_reporting.rs)
- [docs/COVERAGE.md](docs/COVERAGE.md)
- [docs/coverage/CORE.md](docs/coverage/CORE.md)
- [docs/coverage/core-engine-map.json](docs/coverage/core-engine-map.json)
- [docs/translations/README-de.md](docs/translations/README-de.md)
- [docs/translations/README-es.md](docs/translations/README-es.md)
- [docs/translations/README-fr.md](docs/translations/README-fr.md)
- [docs/translations/README-ja.md](docs/translations/README-ja.md)
- [docs/translations/README-ko.md](docs/translations/README-ko.md)
- [docs/translations/README-pt_BR.md](docs/translations/README-pt_BR.md)
- [docs/translations/README-ru.md](docs/translations/README-ru.md)
- [docs/translations/README-uk.md](docs/translations/README-uk.md)
- [docs/translations/README-zh_CN.md](docs/translations/README-zh_CN.md)
- [docs/translations/README.md](docs/translations/README.md)

</details>



This page provides detailed definitions and code mappings for important Screenpipe-specific terms, jargon, abbreviations, and domain concepts. It is targeted at engineers onboarding into the Screenpipe codebase, providing precise references to file paths, functions, and classes for each term to facilitate deep understanding and exploration.

---

## Core System Concepts

### 1. Pi Agent (Pi)
The core AI orchestrator subsystem responsible for running coding-agent operations, natural language queries, and skill execution. It runs as a subprocess communicating over JSON-RPC on stdin/stdout and manages multi-session chat with a stateful queue of assistant messages.

- **Code Pointers:**
  - Subprocess wrapper: `apps/screenpipe-app-tauri/src-tauri/src/pi.rs` [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:1-50]()
  - Pi Agent logic and executor: `crates/screenpipe-core/src/agents/pi.rs` [crates/screenpipe-core/src/agents/pi.rs:1-30]()
  - Frontend hooks for conversation state: `apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx` [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:150-205]()

- **Implementation Details:**
  - Uses `BufReader` to handle lossy UTF-8 data from the process stdout.
  - Supports Windows `.cmd` shim invocation with `cmd.exe /C`.
  - Maintains session titles prefixed by session tracking identifiers.
  - Frontend interacts via `PiManager` and hooks for chat state.

- **Sources:**  
  `apps/screenpipe-app-tauri/src-tauri/src/pi.rs`, `crates/screenpipe-core/src/agents/pi.rs`, `apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx`

### 2. Pipes
A workflow automation feature allowing scheduled or triggered AI workflows defined by a markdown file with YAML frontmatter and inline prompt text. Pipes declare triggers, permissions, and output artifacts.

- **Code Pointers:**
  - Pipe logic: `crates/screenpipe-core/src/pipes/mod.rs` [crates/screenpipe-core/src/pipes/mod.rs:1-100]()
  - Pipe CLI runner: `crates/screenpipe-engine/src/bin/screenpipe-engine.rs` [crates/screenpipe-engine/src/bin/screenpipe-engine.rs:25-42]()

- **Data Flow:**
  - `PipeManager` scans pipes directory in the user's `.screenpipe/pipes/` folder.
  - Parses `pipe.md` files for metadata and prompt body.
  - Schedules execution using cron-like triggers.
  - Spawns the Pi Agent executor to run pipe commands.

- **Sources:**  
  `crates/screenpipe-core/src/pipes/mod.rs`, `crates/screenpipe-engine/src/bin/screenpipe-engine.rs`

### 3. ImmediateTx (SQLite Immediate Transaction)
A specialized transaction wrapper to prevent SQLite WAL deadlocks by acquiring an immediate write lock up-front. Essential for multi-writer concurrent access patterns on the database.

- **Code Pointers:**
  - Database manager implementations: `crates/screenpipe-db/` [docs/coverage/CORE.md:35-36]()

- **Mechanism:**
  - Uses a `BEGIN IMMEDIATE` SQLite transaction.
  - Performs explicit ROLLBACK before returning the connection to the pool.
  - Additional concurrency control via Rust semaphores in-memory.
  - Designed for constant 24/7 recording with OCR, audio, UI events writing simultaneously.

- **Sources:**  
  `docs/coverage/CORE.md`

### 4. Accessibility Tree (a11y)
The platform-provided semantic structure of the UI with text, controls, and metadata that is preferable for capture over OCR because it is structured and faster.

- **Code Pointers:**
  - Main crate: `screenpipe-a11y` [docs/coverage/CORE.md:9-39]()
  - Recording settings integration: `apps/screenpipe-app-tauri/components/settings/recording-settings.tsx` [apps/screenpipe-app-tauri/components/settings/recording-settings.tsx:44-58]()

- **Platform Implementation:**
  - Uses native OS accessibility APIs: `uiautomation` on Windows and `accessibility-sys` on macOS.
  - Provides a semantic alternative to costly OCR fallback.

- **Sources:**  
  `docs/coverage/CORE.md`, `apps/screenpipe-app-tauri/components/settings/recording-settings.tsx`

### 5. AI Gateway
An HTTP proxy service hosted on Cloudflare Workers that abstracts and routes language model API calls for Screenpipe, enabling unified authentication, rate limiting, cost tracking, and provider selection.

- **Code Pointers:**
  - AI provider preset configuration: `AIPreset` type `apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx` [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:109-147]()

- **Logic:**
  - Routes authenticated requests with user tokens.
  - Returns catalog of models with capabilities and context window sizes.
  - Supports providers like Anthropic, OpenAI, Gemini, and built-in Screenpipe Cloud endpoints.

- **Sources:**  
  `apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx`

---

## Technical Mapping: Natural Language to Code

### Diagram 1: AI Execution & Pipe Lifecycle

This diagram connects the concept of running an AI Pipe with the corresponding Rust and TypeScript modules.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Run my daily summary pipe'"]
    end

    subgraph "Code Entity Space (Rust & TS)"
        PM[/"PipeManager\n(crates/screenpipe-core/src/pipes/mod.rs)"/]
        PMD["pipe.md\n(File System ~/.screenpipe/pipes/)"]
        PE[/"PiExecutor\n(crates/screenpipe-core/src/agents/pi.rs)"/]
        PS[/"Pi Subprocess\n(apps/screenpipe-app-tauri/src-tauri/src/pi.rs)"/]
        SS["screenpipe-search skill\n(JS/Bun runtime)"]
    end

    A -->|"Triggers Schedule"| PM
    PM -->|"Parses PipeConfig"| PMD
    PM -->|"Spawns Executor"| PE
    PE -->|"RPC over stdin/stdout"| PS
    PS -->|"Executes BASH/TS Prompt"| SS
    SS -->|"HTTP GET /search"| SR["screenpipe-server\n(crates/screenpipe-engine)"]
```

**Sources:**  
`crates/screenpipe-core/src/pipes/mod.rs` [1-50](), `apps/screenpipe-app-tauri/src-tauri/src/pi.rs` [1-40](), `crates/screenpipe-engine/src/bin/screenpipe-engine.rs` [25-45]()

---

## Key Terms Table

| Term | Definition | Code Pointer |
|------|------------|--------------|
| **FTS5** | SQLite Full-Text Search extension used for indexing OCR text and transcripts in the local database. | `screenpipe-db` crate [docs/coverage/CORE.md:35-36]() |
| **MCP** | Model Context Protocol, interface allowing AI models like Claude to query Screenpipe screen and audio data directly. | `packages/screenpipe-mcp` + engine setup [crates/screenpipe-engine/src/bin/screenpipe-engine.rs:25-35]() |
| **VAD** | Voice Activity Detection; algorithm to identify and segment human speech from silence in captured audio streams. | `screenpipe-audio` crate [docs/coverage/CORE.md:37-37]() |
| **Bun** | The bundled JavaScript runtime within Screenpipe used to run the Pi Agent and pipes workflows efficiently without external dependencies. | `bunCheck` command invocation [apps/screenpipe-app-tauri/lib/utils/tauri.ts:48-63]() |
| **Diarization** | Process to separate audio streams into distinct speaker partitions for speaker identification and transcription. | `screenpipe-audio` [docs/coverage/CORE.md:37-37]() |
| **Sync Token** | User authentication token used in cloud sync and API gateway requests to validate identity and bill usage. | Referenced in authentication modules `apps/screenpipe-app-tauri/src-tauri/src/main.rs` [apps/screenpipe-app-tauri/src-tauri/src/main.rs:45-58]() |
| **Enterprise Policy** | Administrative policies configured for enterprise deployments to enforce settings like UI visibility and recorder access control. | `enterprise_policy.rs` [apps/screenpipe-app-tauri/src-tauri/src/main.rs:90-100]() |
| **Tinfoil** | A security/privacy module managing local PII redaction and vault storage in immutable Rust pipelines. | `screenpipe-vault` crate [apps/screenpipe-app-tauri/src-tauri/src/store.rs:143-152]() |

- **Sources:**  
  `docs/coverage/CORE.md`, `crates/screenpipe-engine/src/bin/screenpipe-engine.rs`, `apps/screenpipe-app-tauri/lib/utils/tauri.ts`, `apps/screenpipe-app-tauri/src-tauri/src/main.rs`, `apps/screenpipe-app-tauri/src-tauri/src/store.rs`

---

## Data Flow & Architecture

### Diagram 2: Search Data Flow from Query to Database

This diagram maps a user's natural language search query down to database operations involving FTS5 and SQLite.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["\"Find the spreadsheet I saw yesterday\""]
    end

    subgraph "Code Entity Space"
        UI["recording-settings.tsx\n(apps/screenpipe-app-tauri)"]
        API["/search HTTP Endpoint\n(crates/screenpipe-engine)"]
        DBM["DatabaseManager\n(screenpipe-db crate)"]
        FTS["FTS5 SQL Query\n(SQLite)"]
        SQLiteDB["screenpipe.db\n(SQLite file)"]
    end

    UserQuery --> UI
    UI -->|"localFetch('/search')"| API
    API -->|"Invokes DB search APIs"| DBM
    DBM -->|"Formulates SQL"| FTS
    FTS -->|"Executes against"| SQLiteDB
```

**Sources:**  
`apps/screenpipe-app-tauri/components/settings/recording-settings.tsx` [130-145](), `crates/screenpipe-engine/src/server.rs` [65-70](), `docs/coverage/CORE.md` [35-36]()

---

## Domain Concepts

### Event-Driven Capture
Screenpipe uses an event-driven model for capturing screen frames instead of constant video recording. This involves monitoring OS accessibility events, window focus changes, mouse and keyboard activity, and falls back to OCR for unstructured text extraction.

- **Implementation:**  
  The core capture system relies on accessibility tree extraction as primary, falling back to OCR if needed. This reduces CPU and storage usage significantly while maintaining effective capture.  
  [README.md:122-131]()

- **Sources:**  
  `README.md`

### Local-First Privacy
Screenpipe maintains a strict local-first design: all screen captures, audio recordings, and databases reside on the user's device by default. Network features like cloud AI calls or sync are opt-in and segregated.

- **Implementation:**  
  Settings store handles local configuration encryption and store management via Tauri plugins.  
  [apps/screenpipe-app-tauri/src-tauri/src/store.rs:135-152]()

- **Sources:**  
  `apps/screenpipe-app-tauri/src-tauri/src/store.rs`

### Connection Lifecycle
Connections represent external services (Slack, Google Calendar, OAuth providers) integrated with Screenpipe. Pipes can declare required connections in frontmatter, and the system manages OAuth flow, token storage, and revocation asynchronously.

- **Code Pointers:**  
  OAuth and app activations are handled in Tauri commands: `apps/screenpipe-app-tauri/src-tauri/lib/utils/tauri.ts` [apps/screenpipe-app-tauri/lib/utils/tauri.ts:10-25]()

- **Sources:**  
  `apps/screenpipe-app-tauri/lib/utils/tauri.ts`

### CoreAudio Process Tap (macOS)
Introduced in macOS 14.4+, this API allows Screenpipe to capture system audio on a per-process basis without installing virtual audio drivers, making it easier and more secure to isolate audio from Zoom, Teams, or other apps.

- **Implementation:**  
  Used within the audio capture layer of Screenpipe, specifically leveraging CoreAudio APIs for per-process isolation.  
  Referenced in: `crates/screenpipe-engine/src/bin/screenpipe-engine.rs` [crates/screenpipe-engine/src/bin/screenpipe-engine.rs:16-22]()

- **Sources:**  
  `crates/screenpipe-engine/src/bin/screenpipe-engine.rs`

---

# Summary Table of Important Terms

| Term | Description | Primary Code Location |
|-------|-------------|----------------------|
| **Pi Agent** | AI agent subprocess running commands and chat using JSON-RPC | `src-tauri/src/pi.rs` |
| **Pipes** | User-defined YAML+Markdown AI workflows scheduled with cron | `crates/screenpipe-core/src/pipes/mod.rs` |
| **ImmediateTx** | SQLite transaction type using `BEGIN IMMEDIATE` to prevent deadlocks | `screenpipe-db` crate config |
| **Accessibility Tree (a11y)** | OS-provided semantic UI structure for capture | `screenpipe-a11y` crate |
| **AI Gateway** | Cloudflare Workers proxy routing multi-provider LLM calls | `lib/hooks/use-settings.tsx` |
| **FTS5** | Full-text index for fast search on OCR & transcripts | `screenpipe-db` crate |
| **MCP** | Model Context Protocol integration for third-party AI tools | `packages/screenpipe-mcp` |
| **VAD** | Voice activity detection in audio processing pipeline | `screenpipe-audio` crate |
| **Bun** | Embedded JS runtime bundled with Screenpipe for pipe and Pi execution | `lib/utils/tauri.ts` |
| **Diarization** | Speaker separation in audio capture | `screenpipe-audio` crate |
| **Sync Token** | Auth token for user identification in sync & gateway | `src-tauri/src/main.rs` |
| **Enterprise Policy** | Admin-side configuration for corporate deployments | `src-tauri/src/main.rs` |
| **Tinfoil** | Privacy redaction enclave/service for PII removal | `screenpipe-vault` crate |

- **Sources:**  
  `apps/screenpipe-app-tauri/src-tauri/src/pi.rs`, `crates/screenpipe-core/src/pipes/mod.rs`, `docs/coverage/CORE.md`, `apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx`, `apps/screenpipe-app-tauri/lib/utils/tauri.ts`, `apps/screenpipe-app-tauri/src-tauri/src/main.rs`, `apps/screenpipe-app-tauri/src-tauri/src/store.rs`