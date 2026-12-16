<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/pipe-store-publishing/app-submission-dialog.jpg](.github/pr-assets/pipe-store-publishing/app-submission-dialog.jpg)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [apps/screenpipe-app-tauri/components/__tests__/pipe-store-submission.test.tsx](apps/screenpipe-app-tauri/components/__tests__/pipe-store-submission.test.tsx)
- [apps/screenpipe-app-tauri/components/pipe-store-submission.tsx](apps/screenpipe-app-tauri/components/pipe-store-submission.tsx)
- [apps/screenpipe-app-tauri/lib/pipe-store-submission.ts](apps/screenpipe-app-tauri/lib/pipe-store-submission.ts)
- [docs/mintlify/docs-mintlify-mig-tmp/ai-memory.mdx](docs/mintlify/docs-mintlify-mig-tmp/ai-memory.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx](docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/claude-code.mdx](docs/mintlify/docs-mintlify-mig-tmp/claude-code.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/cli-reference.mdx](docs/mintlify/docs-mintlify-mig-tmp/cli-reference.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/cline.mdx](docs/mintlify/docs-mintlify-mig-tmp/cline.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/continue.mdx](docs/mintlify/docs-mintlify-mig-tmp/continue.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/docs.json](docs/mintlify/docs-mintlify-mig-tmp/docs.json)
- [docs/mintlify/docs-mintlify-mig-tmp/for-developers.mdx](docs/mintlify/docs-mintlify-mig-tmp/for-developers.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/gemini-cli.mdx](docs/mintlify/docs-mintlify-mig-tmp/gemini-cli.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx](docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/home.mdx](docs/mintlify/docs-mintlify-mig-tmp/home.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/mcp-server.mdx](docs/mintlify/docs-mintlify-mig-tmp/mcp-server.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/meeting-transcription.mdx](docs/mintlify/docs-mintlify-mig-tmp/meeting-transcription.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/search-screen-history.mdx](docs/mintlify/docs-mintlify-mig-tmp/search-screen-history.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-fathom.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-fathom.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-fireflies.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-fireflies.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-granola.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-granola.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-limitless.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-limitless.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-littlebird.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-littlebird.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-omi.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-omi.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-otter.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-otter.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-pieces.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-pieces.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-recall.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-recall.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/vs-rewind.mdx](docs/mintlify/docs-mintlify-mig-tmp/vs-rewind.mdx)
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



This document provides a high-level introduction to Screenpipe: its purpose, architecture, core capabilities, and system components. For platform-specific installation instructions, see [Installation](#1.1). For first-time setup and basic usage, see [Quick Start](#1.2). For detailed architecture documentation, see [Core Concepts](#1.3).

## What is Screenpipe?

Screenpipe is an open-source, 24/7 AI memory system that continuously captures your screen content, audio, and UI interactions, recording everything locally in a searchable database [README.md:16-18](). It provides a REST API, desktop application, CLI tools, and a plugin system (referred to as Pipes) for building AI-powered automations on top of your digital activity history [README.md:63-72]().

Operating under a **local-first philosophy**, data capture, processing, and storage occur entirely on your device by default. This ensures privacy and offline functionality while allowing optional cloud AI, team sync, and integrations through separate data paths [README.md:73]().

Screenpipe helps you:
- **Remember everything** — never lose track of what you did, saw, or heard [README.md:66]().
- **Map workflows** — automatically discover workflows worth automating without tedious interviews or consultants [README.md:67]().
- **Run AI agents** — generate agents, skills, and automations triggered by your actual screen activity [README.md:68]().

### System Topology Diagram

```mermaid
graph TB
    subgraph capture["Data Capture"]
        screen["Screen Capture<br/>(paired_capture)"]
        audio["Audio Capture<br/>(AudioRecorder)"]
        ui["UI Events<br/>(accessibility tree)"]
    end

    subgraph process["Processing"]
        ocr["OCR<br/>(OCREngine)"]
        stt["STT<br/>(transcribe)"]
        vad["VAD<br/>(vad_engine)"]
        redact["Redaction<br/>(screenpipe-redact)"]
    end

    subgraph storage["Storage"]
        db["SQLite + FTS5<br/>(DatabaseManager)"]
        frames["Compressed Frames"]
    end

    subgraph api["API Layer"]
        rest["REST API<br/>(localhost:3030)"]
        mcp["MCP Server<br/>(screenpipe-mcp)"]
    end

    subgraph apps["Applications"]
        desktop["Desktop App<br/>(screenpipe-app)"]
        cli["CLI<br/>(npx screenpipe)"]
        pipes["Pipes<br/>(PipeManager)"]
    end

    screen --> ocr
    audio --> vad
    audio --> stt
    vad --> stt
    ui --> db
    ocr --> redact
    stt --> redact

    redact --> db
    screen --> frames

    db --> rest
    frames --> rest
    rest --> mcp

    rest --> desktop
    rest --> cli
    rest --> pipes
```

Sources: [README.md:16-18](), [README.md:63-78](), [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:12-130]()

## Core Capabilities

Screenpipe offers several core capabilities through tightly integrated components:

| Capability           | Description                                                  | Implementation Highlights                          |
|----------------------|--------------------------------------------------------------|--------------------------------------------------|
| Screen Recording     | Capture screen frames paired with accessibility tree data    | Event-driven capture using OS APIs [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:130-152]()  |
| OCR Text Extraction  | Fallback pixel-based text extraction when accessibility unavailable | Apple Vision (macOS), Windows OCR, Tesseract (Linux) [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:154-157]() |
| Audio Transcription  | Local and cloud speech-to-text, with speaker diarization     | Whisper (local), Deepgram, OpenAI-compatible endpoints [docs/mintlify/docs-mintlify-mig-tmp/meeting-transcription.mdx:12-15]() |
| PII Redaction       | Local AI model for sensitive data redaction                   | screenpipe-redact crate [README.md:56-57]() |
| Full-Text Search     | Natural language semantic search across screen and audio data | SQLite FTS5 backend with background indexing [README.md:77]() |
| MCP Integration      | Provide AI assistants (Claude, Cursor, Codex) access to screen data | MCP server (`screenpipe-mcp`) to serve AI tools [README.md:101-103]() |

Sources: [README.md:56-57](), [docs/mintlify/docs-mintlify-mig-tmp/meeting-transcription.mdx:12-38](), [README.md:101-115](), [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:150-190]()

## System Components

Screenpipe is structured as a Rust workspace encompassing capture, processing, database, API, and UI crates, combined with a Tauri frontend application.

### Crate-to-Code Entity Mapping

```mermaid
graph TB
    subgraph engine["screenpipe-engine"]
        VisionManager["VisionManager"]
        AudioManager["AudioManager"]
        PipeManager["PipeManager"]
    end

    subgraph db["screenpipe-db"]
        DatabaseManager["DatabaseManager"]
        sqlx["sqlx (SQLite)"]
        FTS5["FTS5 virtual tables"]
    end

    subgraph vision["screenpipe-screen"]
        paired_capture["paired_capture()"]
    end

    subgraph audio["screenpipe-audio"]
        AudioRecorder["AudioRecorder"]
    end

    subgraph redact["screenpipe-redact"]
        PII_Redactor["PII_Redactor"]
    end

    subgraph tauri["apps/screenpipe-app-tauri"]
        SettingsStore["SettingsStore"]
        PiManager["PiManager"]
    end

    VisionManager --> paired_capture
    AudioManager --> AudioRecorder
    VisionManager --> DatabaseManager
    AudioManager --> DatabaseManager
    DatabaseManager --> sqlx
    sqlx --> FTS5
    DatabaseManager --> PII_Redactor
    SettingsStore --> PiManager
```

Sources: [README.md:101-115](), [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:100-126]()

## Data Flow: Bridging Human Context to Code

The data flow bridges your natural world (screen and audio) into data structures that the system processes and AI agents consume.

### Conceptual Flowchart: Natural Language to Code Entities

```mermaid
graph LR
    NL["Human Context / Natural Language"]
    ScreenCapture["Screen Capture (paired_capture)"]
    AudioCapture["Audio Capture (AudioRecorder)"]
    Accessibility["Accessibility Tree (screenpipe-accessibility)"]
    OCR["OCR Fallback (OCREngine)"]
    STT["Speech-to-Text (Whisper/Deepgram)"]
    PII["PII Redaction (PII_Redactor)"]
    SQLiteDB["SQLite DB (DatabaseManager + sqlx + FTS5)"]
    API["REST API (localhost:3030)"]
    MCP["MCP Server (screenpipe-mcp)"]
    DesktopUI["Desktop App (screenpipe-app-tauri)"]
    CLI["CLI (npx screenpipe)"]

    NL -->|via UI and Audio| ScreenCapture
    NL -->|via Audio| AudioCapture

    ScreenCapture --> Accessibility
    Accessibility -->|text data| SQLiteDB
    Accessibility -->|if empty| OCR
    OCR --> SQLiteDB

    AudioCapture --> STT
    STT --> SQLiteDB

    SQLiteDB --> PII
    PII --> SQLiteDB

    SQLiteDB --> API
    API --> MCP

    API --> DesktopUI
    API --> CLI
```

Sources: [README.md:16-18](), [README.md:63-78](), [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:12-130](), [docs/mintlify/docs-mintlify-mig-tmp/cli-reference.mdx:8-156]()

### Code Entity Relation: From Natural Language to Crate-Level Components

```mermaid
graph TB
    User["User activity (screen & audio)"]
    paired_capture["paired_capture() function<br/>in screenpipe-screen crate"]
    AudioRecorder["AudioRecorder struct<br/>in screenpipe-audio crate"]
    OCREngine["OCREngine::recognize() in screenpipe-vision crate"]
    PII_Redactor["PII_Redactor::filter() in screenpipe-redact crate"]
    DatabaseManager["DatabaseManager struct<br/>in screenpipe-db crate"]
    RESTAPI["REST API routes<br/>in screenpipe-server crate"]
    MCPServer["MCP Server<br/>in screenpipe-mcp package"]
    DesktopApp["Desktop UI<br/>in apps/screenpipe-app-tauri"]
    CLIApp["CLI runner<br/>npx screenpipe"]

    User --> paired_capture
    User --> AudioRecorder

    paired_capture --> OCREngine
    OCREngine --> PII_Redactor
    AudioRecorder --> PII_Redactor

    PII_Redactor --> DatabaseManager
    DatabaseManager --> RESTAPI
    RESTAPI --> MCPServer

    RESTAPI --> DesktopApp
    RESTAPI --> CLIApp
```

Sources: [README.md:63-78](), [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:101-126]()

## Local-First Philosophy and Privacy

Screenpipe is designed to keep your data local by default:
- All capture, transcription, and indexing happen on your machine to maximize privacy [README.md:73]().
- Optional cloud AI providers, team sync, and third-party integrations use separate controlled paths [README.md:73]().
- You can run fully offline with local models (e.g., Whisper, Ollama) [docs/mintlify/docs-mintlify-mig-tmp/meeting-transcription.mdx:12-15]().
- Full API authentication is enabled by default for secure local access [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:146-150]().

Sources: [README.md:73](), [docs/mintlify/docs-mintlify-mig-tmp/meeting-transcription.mdx:12-15](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:146-150]()

## Deployment and Access Models

- **Desktop App**: Tauri-based UI and full experience including timeline, settings, scheduled tasks, and connections [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:32-36]().
- **CLI**: Headless, lightweight recording and API server for terminal-first use [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:38-44]().
- **SDK**: Embeddable libraries for building custom integrations.

Sources: [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:32-44]()

## Performance and Resources

- CPU usage typically ranges from 5% to 20%, depending on hardware and workload [README.md:125]().
- RAM usage ranges from 0.5 to 3 GB for capture; local AI models and processing can increase usage [README.md:126]().
- Data is stored in `~/.screenpipe/db.sqlite` (SQLite DB with FTS5) and media files in `~/.screenpipe/data/` [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:167-169]().

Sources: [README.md:125-127](), [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:167-169]()

## Next Steps: Explore Child Pages

For more detailed information, proceed to these child pages:

- **[Installation](#1.1)** — Platform-specific installation instructions for the desktop app and CLI, including development environment setup.
- **[Quick Start](#1.2)** — Step-by-step guide to get started with your first screen capture, search, and AI interaction.
- **[Core Concepts](#1.3)** — Deep dive into event-driven capture, local storage architecture, Pipes plugin system, MCP protocol, and privacy model.

Sources: [README.md:84-119](), [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:12-190]()

---

