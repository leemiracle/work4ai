# Page: Overview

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

# Page: Installation

# Installation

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



This document provides platform-specific installation instructions for the Screenpipe desktop application, CLI, and development environments. Screenpipe is a local-first system that captures screen and audio data, requiring specific system dependencies for OCR, transcription engines, and event-driven capture [README.md:58-75](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:1-10]().

Sources: [README.md:58-75](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:1-10]()

---

## Installation Methods Overview

Screenpipe is distributed as a unified Rust workspace where the desktop app (`apps/screenpipe-app-tauri`) and CLI share core recording logic [README.md:84-119](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:14-25]().

| Method           | Use Case                                         | Platforms              | Distribution                                         |
|------------------|-------------------------------------------------|-----------------------|----------------------------------------------------|
| **Desktop App**  | GUI, visual timeline, tray management, automatic updates | macOS, Windows, Linux | `.dmg`, `.exe`, `.AppImage` via [screenpi.pe](https://screenpi.pe/onboarding) [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:18-23]() |
| **CLI**          | Headless recording, server-side usage, automation | macOS, Windows, Linux | `npx screenpipe record` [README.md:88-92](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:38-42]() |
| **Development**  | Building from source, contributing                | macOS, Windows, Linux | Git clone + Cargo/Bun [README.md:143-148]() |

**System Topology: Installation to Execution**

```mermaid
graph TD
    subgraph "Distribution_Layer"
        NPM["npm_Registry"]
        DMG["macOS_dmg"]
        EXE["Windows_exe"]
        SRC["GitHub_Source"]
    end

    subgraph "Build_and_Preparation"
        PRE["pre_build_js"]
        SETUP_BLAS["setup_openblas_js"]
    end

    subgraph "Execution_Layer"
        CLI["screenpipe_cli_Binary"]
        APP["screenpipe_app_tauri_GUI"]
    end

    subgraph "Core_Engines"
        VM["VisionManager"]
        AM["AudioManager"]
        DB["SQLite_FTS5_DB"]
    end

    NPM -->|"npx"| CLI
    DMG -->|"Install"| APP
    EXE -->|"Install"| APP
    SRC --> PRE
    PRE --> SETUP_BLAS
    PRE --> APP

    CLI --> VM
    CLI --> AM
    APP --> VM
    APP --> AM

    VM --> DB
    AM --> DB
```

Sources: [README.md:84-119](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:14-25]()

---

## Desktop Application

The Screenpipe desktop application is built using **Tauri** for a lightweight, cross-platform native shell with a **Next.js** frontend (`apps/screenpipe-app-tauri`) [README.md:149-153](). It manages the lifecycle of the local recording server and offers a rich graphical UI for timeline review, search, notifications, and managing AI "Pipes" and "Connections" [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:32-37]().

### Platform Support

- **macOS (Apple Silicon & Intel)**  
  Full support with Screen Recording permissions required in System Settings → Privacy & Security → Screen Recording [docs/mintlify/docs-mintlify-mig-tmp/claude-code.mdx:176-179](). Utilizes native optimizations such as ScreenCaptureKit and Metal integration for efficient screen capture.

- **Windows 10/11**  
  Distributed as signed `.exe` installers and binaries [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:20-25](). Requires `.NET 8.0` runtime for some CLI components if not using installer [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:75-77](). Screen capture relies on Windows Graphics Capture (WGC) and UI Automation (UIA) accessibility APIs.

- **Linux**  
  Provided as an AppImage bundle. Requires system dependencies like `libasound2-dev` (Ubuntu/Debian), `alsa-lib` (Fedora), and `ffmpeg` to be installed for audio capture and video processing [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:69-74]().

### Setup & Onboarding

- Upon first launch, the app guides the user through granting required permissions (screen/audio recording) and configures settings such as storage location and retention.
- It automatically starts the embedded local REST API server on `localhost:3030` managing the recording engines [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:111-115]().
- The desktop app UI provides access to recordings, search interfaces, pipes management, and AI integrations [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:35-37]().

Sources: [README.md:149-153](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:32-37](), [docs/mintlify/docs-mintlify-mig-tmp/claude-code.mdx:176-179]()

---

## CLI Installation

The CLI is designed for terminal/automation-first users or environments where the desktop app is unnecessary or unavailable, such as headless servers [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:21-25]().

### Quick Start

Run the following command to start continuous recording and local data capture:

```bash
npx -y screenpipe@latest record
```

This command downloads the correct prebuilt binary for your platform and architecture, then launches the background recorder [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:40-44](). Recorded data is stored by default in the `~/.screenpipe/` directory on Unix-like systems [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:44-45]().

### Usage Notes

- The CLI binary invocation is wrapped by a Node.js script (`lib/cli.js`) that manages telemetry, signal forwarding, and platform-specific binary resolution based on OS and architecture [packages/cli/screenpipe/lib/cli.js:1-160]().
- Telemetry is opt-in but automatically disabled during CI runs or if environment variables specifying opt-out are set, to avoid polluting metrics [crates/screenpipe-engine/src/analytics.rs:1-209]().
- If the binary is not available for your platform or architecture, you will see an error suggesting reinstalling via npm [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:46-60]().
- To suppress periodic prompts reminding users to install the desktop app, set the environment variable:  
  `SCREENPIPE_NO_REMINDERS=1` [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:87-99]()

### MCP Server Installation for AI Integration

To enable AI assistants like Claude to interface with Screenpipe's memory and pipes system, install the Model Context Protocol (MCP) server which communicates via standard IO or other transports [docs/mintlify/docs-mintlify-mig-tmp/mcp-server.mdx:12-21]():

```bash
claude mcp add screenpipe -- npx -y screenpipe-mcp@latest
```

Sources: [README.md:87-101](), [packages/cli/screenpipe/lib/cli.js:1-160](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:38-100](), [docs/mintlify/docs-mintlify-mig-tmp/mcp-server.mdx:12-21]()

---

## System Dependencies and Post-Install Setup

### FFmpeg and Audio Libraries

- **macOS**: The postinstall script downloads a prebuilt `ffmpeg` binary for ARM64 or x64 architectures if `ffmpeg` is missing. The binary is installed under `~/.local/bin/ffmpeg` with quarantine removed for execution permissions [packages/cli/screenpipe/scripts/postinstall.sh:14-37]().
- **Linux**: It installs `ffmpeg` via common package managers (`apt-get`, `dnf`, or `pacman`) and ensures the availability of audio libraries such as `libasound2-dev` or `alsa-lib` [packages/cli/screenpipe/scripts/postinstall.sh:40-67]().
- **Windows**: No `ffmpeg` installation attempted by postinstall; users should install manually if needed.

The postinstall scripts run automatically upon `npm install screenpipe` or `bunx screenpipe` and also send anonymized telemetry about the install success or failure to PostHog for usage tracking [packages/cli/screenpipe/scripts/postinstall.js:1-147]().

Sources: [packages/cli/screenpipe/scripts/postinstall.sh:1-120](), [packages/cli/screenpipe/scripts/postinstall.js:1-147]()

---

## Development Environment Setup

Developers working on Screenpipe can leverage ready-made devcontainers and scripts for setting up a consistent development environment [README.md:143-148]().

### Devcontainer Configuration

- The repository includes a `.devcontainer/` directory which configures VS Code Remote Containers or compatible systems.
- The devcontainer provides the Rust toolchain, Node.js/Bun, and system dependencies preinstalled for quick startup.
- Useful for contributors targeting Linux or cross-platform compatibility, with scripts automating first-time setup, including OpenBLAS for numerical computations.

### Build from Source

- Clone the repository:  
  `git clone https://github.com/screenpipe/screenpipe.git` [README.md:145-148]()
- Enter the workspace and use Cargo to build the Rust crates and Tauri desktop app [README.md:149-153]().
- Run frontend `Next.js` with `npm run dev` or similar inside the `apps/` directory [README.md:149-151]().
- Linux developers need to ensure libraries such as `libasound2-dev` and `ffmpeg` are installed before building [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:69-74]().

Sources: [README.md:143-153](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:69-74]()

---

## Verification and Health Check

After installation (desktop or CLI), verify the local backend server is running [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:109-115]():

```bash
curl http://localhost:3030/health
```

You should receive a JSON response:

```json
{"status":"healthy"}
```

Indicating the recording server and REST API are ready for interaction [docs/mintlify/docs-mintlify-mig-tmp/claude-code.mdx:138-142]().

Sources: [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:109-115](), [docs/mintlify/docs-mintlify-mig-tmp/claude-code.mdx:138-142]()

---

## Enterprise Deployment Considerations

For enterprise users requiring centralized management and compliance:

- Windows builds are signed with EV code signing certificates via the CI pipeline, ensuring compliance with Microsoft Intune and other policy platforms.
- Screenpipe supports enterprise-grade license enforcement and audit telemetry [LICENSE.md:37-43]().
- The signing process integrates with the build pipeline using scripts like `sign-ssl.ps1` combined with certificates from SSL.com, managed within the GitHub Actions workflows.

**Enterprise Build & Signing Data Flow**

```mermaid
graph LR
    subgraph "CI_Environment"
        WF["github_actions_workflow"]
        PRE["pre_build_js"]
        BIN["tauri_bundler"]
    end

    subgraph "Signing_Service"
        SSL["ssl_certificate"]
        CSC["CodeSignTool"]
    end

    WF --> PRE
    PRE --> BIN
    BIN --> PS["sign_ssl_ps1"]
    PS --> CSC
    CSC --> SSL
    SSL --> PS
    PS --> BIN
```

Sources: [LICENSE.md:37-43]()

---

## Key Installation File Locations

| Data Type          | Default Path                                               | Description                                  |
|--------------------|------------------------------------------------------------|----------------------------------------------|
| SQLite Database    | `~/.screenpipe/db.sqlite`                                   | Main local storage with FTS5-enabled tables [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:167-168]() |
| Media Assets       | `~/.screenpipe/data/`                                       | Captured screen frames (JPEG) and audio chunks [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:168-169]() |
| Pipes Configuration| `~/.screenpipe/pipes/`                                      | User-configured AI Pipes (workflows, automations) [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:187-190]() |

Sources: [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:167-190]()

---

# Natural Language to Code Entity Maps

### 1. Installation Components to Code Entities

```mermaid
graph LR
    subgraph "Natural_Language"
        A["Desktop_App"]
        B["CLI_Interface"]
        C["Devcontainer_Environment"]
    end

    subgraph "Code_Entities"
        D["apps_screenpipe_app_tauri"]
        E["packages_cli_screenpipe_lib_cli_js"]
        F["scripts_devcontainer_configs"]
        G["scripts_pre_build_js"]
        H["package_json_optionalDependencies"]
        I["packages_cli_screenpipe_scripts_postinstall_sh"]
    end

    A --> D
    B --> E
    C --> F
    C --> G
    B --> H
    B --> I
```

Sources: [README.md:149-153](), [packages/cli/screenpipe/lib/cli.js:1-160](), [packages/cli/screenpipe/scripts/postinstall.sh:1-120]()

---

### 2. CLI Execution Flow and Telemetry Integration

```mermaid
flowchart TD
    start["user_runs_npx_screenpipe_record"]
    cli_wrapper["packages_cli_screenpipe_lib_cli_js"]
    platform_bin["platform_specific_binary"]
    telemetry["crates_screenpipe_engine_src_analytics_rs"]
    child_process["spawn_native_binary"]
    exit["process_exit"]

    start --> cli_wrapper
    cli_wrapper --> telemetry
    cli_wrapper --> child_process
    child_process --> exit
    telemetry --> exit
```

Sources: [packages/cli/screenpipe/lib/cli.js:1-160](), [crates/screenpipe-engine/src/analytics.rs:1-209]()

---

# Page: Quick Start

# Quick Start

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



This page guides you through your first 10 minutes with Screenpipe: installing the application, granting necessary permissions, verifying recording is working, and performing your initial search. By the end, you will have Screenpipe capturing your screen and audio locally, making the data searchable both via the UI and AI assistants.

For detailed platform-specific installation instructions, see [Installation](#1.1). For technical background on how Screenpipe functions internally, see [Core Concepts](#1.3).

Sources: [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:1-12]()

---

## Installation Options

Screenpipe can be installed via two main methods: a full desktop application with an integrated UI and a CLI-only mode ideal for headless or server deployments.

### Desktop Application (Recommended)

Download the desktop app from [screenpi.pe/onboarding](https://screenpi.pe/onboarding). This gives you a full user interface including:

- Visual timeline to browse captured data.
- Integrated search UI.
- System tray controls.
- Automatic management of native dependencies like FFmpeg, Tesseract OCR, and audio capture frameworks.
- Built-in automation “Pipes” support for scheduled AI tasks.

The desktop app offers platform-specific installers:

| Platform | Installer Type           |
|----------|-------------------------|
| macOS    | Native `.dmg` (Intel & Apple Silicon) |
| Windows  | Native `.exe` (x64)      |
| Linux    | Build from source        |

This method is the fastest way to start with Screenpipe, managing permissions and capture out of the box.

Sources: [README.md:87-101](), [README.md:179-184](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:21-33]()

### CLI-Only Mode

For headless usage or those preferring terminal-first workflows, use:

```bash
npx screenpipe@latest record
```

This starts the Screenpipe daemon, capturing your screen and audio to `~/.screenpipe/` locally without a visual UI.

Use this mode if you want lightweight background capture or to build custom integrations.

Sources: [README.md:93-95](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:29-33]()

---

## First Launch: Permissions Setup

Screenpipe requires system permissions to capture screen content and audio on macOS and Windows platforms.

### Permission Flow

```mermaid
graph TB
    A["AppStart"] --> B["CheckPlatform"]
    B -- "macOS?" --> C["doPermissionsCheck"]
    C --> D["EvalPerms"]
    D -- "All Granted" --> E["SetReady"]
    D -- "Missing Permissions" --> F["ShowPermissionsUI"]
    F -- "Poll every 2 secs" --> G["CheckMicAndAccessibility"]
    G -- "Granted" --> E
    G -- "Still Missing" --> F
    E -- "invoke('spawn_screenpipe')" --> H["StartServer"]
```

This flow ensures interactive permission prompts until all required permissions are granted, after which the core recording server starts.

### Required Permissions

| Permission          | Purpose                                                   |
|---------------------|-----------------------------------------------------------|
| **Screen Recording**| Capture screenshots and walk the accessibility UI tree   |
| **Microphone**       | Capture system audio and mic input for transcription      |
| **Accessibility**    | Access UI element text (buttons, labels, input fields)    |

These are essential to extract structured text metadata from apps directly (best quality) and fall back to OCR when necessary.

Sources: [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:141-147](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:53-58](), [README.md:108]()

---

## Server Startup and Health Monitoring

After permissions are accepted, Screenpipe launches an embedded REST API server on `localhost:3030`.

### Server Startup Sequence

```mermaid
sequenceDiagram
    participant UI as "Tauri Frontend"
    participant Backend as "Tauri Backend"
    participant Server as "screenpipe-server"
    participant HealthCheck as "GET /health"

    UI->>Backend: invoke("spawn_screenpipe")
    Backend->>Server: start screenpipe-server process

    loop Health polling
        UI->>HealthCheck: GET http://localhost:3030/health
        HealthCheck-->>UI: {"status": "healthy", "vision_running": true, "audio_running": true}
    end
```

The `/health` endpoint reports system status including the screen capture engine and audio transcription process.

Query it with:

```bash
curl http://localhost:3030/health
```

This confirms whether screen and audio capture engines are active.

Sources: [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:102-110](), [docs/mintlify/docs-mintlify-mig-tmp/cli-reference.mdx:74-80]()

---

## Verifying Recording Activity

Screenpipe uses an event-driven, reactive capture model that triggers on meaningful UI events instead of high-frequency polling. This reduces CPU and storage usage significantly.

### Event-Driven Capture Flow

```mermaid
graph LR
    subgraph Triggers["Event Triggers"]
        E1["app_switch"]
        E2["click/scroll"]
        E3["typing_pause"]
        E4["idle_timer/fallback"]
    end

    subgraph Capture["Capture Pipeline"]
        VISION["screenpipe-vision (screenshots)"]
        A11Y["screenpipe-accessibility (accessibility tree)"]
        OCR["screenpipe-vision (OCR fallback)"]
        AUDIO["screenpipe-audio (audio capture & STT)"]
    end

    subgraph Storage["Storage"]
        DB["SQLite DB (~/.screenpipe/db.sqlite)"]
        FS["JPEG files (~/.screenpipe/data/)"]
        AUDIO_FS["Audio files"]
    end

    E1 & E2 & E3 & E4 --> VISION
    VISION --> A11Y
    A11Y -->|Has data| DB
    A11Y -->|Empty| OCR
    OCR --> DB
    VISION --> FS

    AU_INPUT["Mic/System audio"] --> AUDIO
    AUDIO --> DB
    AUDIO --> AUDIO_FS
```

- UI events (app switch, typing, clicks) trigger screenshot capture and accessibility tree extraction.
- If accessibility data is missing (remote desktop, games), OCR acts as fallback.
- Audio streams (microphone/system) are captured and transcribed (Whisper, Deepgram).
- All data is indexed and stored locally for fast retrieval.

Sources: [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:14-56](), [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:128-147]()

### Success Indicators

- CPU usage generally ~5-10% depending on hardware and capture settings.
- Screenpipe writes to `~/.screenpipe/db.sqlite` and media files in `~/.screenpipe/data/`.
- The desktop app timeline view populates with frame thumbnails and text shortly after startup.

Sources: [README.md:110](), [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:165-170]()

---

## Searching Your First Data

Once you have created some screen and audio data, try querying your history via the REST API or the built-in UI.

### Search Example with curl

```bash
curl "http://localhost:3030/search?q=meeting&limit=5&content_type=all"
```

This performs a natural language search for the term "meeting" across all data types (screen text, OCR fallback, audio transcripts).

> Note: By default, the API does not require authentication. If enabled, provide the token via a Bearer header:
> ```bash
> curl -H "Authorization: Bearer $(npx screenpipe auth token)" "http://localhost:3030/search?q=meeting"
> ```

### Search Parameters

| Parameter     | Description                                      |
|---------------|------------------------------------------------|
| `q`           | Query string (natural language or keywords)    |
| `content_type`| `accessibility`, `ocr`, `audio`, `input`, or `all` |
| `app_name`    | Filter by application name                       |
| `window_name` | Filter by window title                           |
| `browser_url` | Filter by browser URL                            |
| `start_time`  | ISO 8601 timestamp to filter start              |
| `end_time`    | ISO 8601 timestamp to filter end                |
| `limit`       | Maximum number of results (pagination)          |
| `offset`      | Pagination offset                                |

Start broad with `content_type=all` for initial discovery.

Sources: [docs/mintlify/docs-mintlify-mig-tmp/cli-reference.mdx:103-120](), [docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:110]()

---

## Connecting to AI (MCP)

Screenpipe integrates with external AI tools using the Model Context Protocol (MCP), allowing AI assistants like Claude or Cursor to query your recent screen and audio history as context.

### MCP Setup

The simplest way to connect is by running:

```bash
claude mcp add screenpipe --transport stdio -- npx -y screenpipe-mcp
```

Or use the built-in agent setup command:

```bash
npx -y screenpipe@latest agent setup claude-desktop
```

This registers Screenpipe as an MCP data provider and makes it queryable inside supported AI applications.

### Example AI Requests

You can ask your AI:

- *"What did I see in the last 5 minutes?"*
- *"Summarize today’s conversations."*
- *"What tasks was I working on this morning?"*

These queries leverage Screenpipe’s indexed screen and audio data to provide informed replies.

Sources: [README.md:99-101](), [README.md:104](), [docs/mintlify/docs-mintlify-mig-tmp/mcp-server.mdx:18-24]()

---

## Next Steps

- **Explore Pipes**: Install automation “pipes” (AI workflows) from the sidebar’s Pipes section.
- **Configure Connections**: Add app connections like Google Calendar under **Settings → Connections** to enrich AI context and improve speaker identification.
- **Enable Cloud Archive**: Offload older data securely to cloud storage in **Settings → Cloud Archive** to save local disk space.

---

# Summary Diagrams

## 1. Natural Language Space to Code Entity Space: Screen Capture and Data Flow

```mermaid
graph LR
    NL["NaturalLanguageUserActions"] -->|Typed query| UI["DesktopAppUI / APIInterface"]

    subgraph CaptureLayer["Capture Layer"]
        EV["event triggers: app switch, click, typing pause"]
        VISION["screenpipe-vision crate\n(Screenshot capture, OCR fallback)"]
        A11Y["screenpipe-accessibility crate\n(Accessibility tree extraction)"]
        AUDIO["screenpipe-audio crate\n(Audio capture and transcription)"]
    end

    subgraph StorageLayer["Storage Layer"]
        DB["screenpipe-db crate\n(SQLite database at ~/.screenpipe/db.sqlite)"]
        FS["Stored media files\n(JPEG in ~/.screenpipe/data/)"]
    end

    UI -->|invoke capture| EV
    EV --> VISION
    VISION --> A11Y
    A11Y --> DB
    A11Y -->|empty| VISION
    VISION --> DB
    VISION --> FS
    AUDIO --> DB

    UI -->|queries| DB
```

This shows the connection between user-level actions or queries in natural language through the core capture crates and into persistent storage, accessible via the UI or API.

Sources: [docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:12-64](), [README.md:58-62]()

## 2. Natural Language Space to Code Entity Space: AI Interaction with MCP

```mermaid
graph TD
    AI["NaturalLanguageAIAssistant\n(Claude, Cursor, Codex)"]
    MCP["screenpipe-mcp package\n(MCP server interface)"]
    API["screenpipe-server crate\n(REST API on localhost:3030)"]
    DB["screenpipe-db crate\n(SQLite database)"]

    AI -->|MCP Query| MCP
    MCP -->|Data request| API
    API --> DB
    DB -->|Response with screen/audio context| API
    API --> MCP
    MCP --> AI
```

The diagram illustrates how AI assistants send queries to the MCP server, which queries the Screenpipe REST API and database, streaming back context to the AI in natural language conversational flow.

Sources: [docs/mintlify/docs-mintlify-mig-tmp/mcp-server.mdx:18-24](), [README.md:104]()

---

Sources:  
[README.md:87-101,93-95,99-104]()  
[docs/mintlify/docs-mintlify-mig-tmp/getting-started.mdx:21-33,53-58,102-134,159]()  
[docs/mintlify/docs-mintlify-mig-tmp/architecture.mdx:12-64,128-147]()  
[docs/mintlify/docs-mintlify-mig-tmp/cli-reference.mdx:31-50,103-120]()  
[docs/mintlify/docs-mintlify-mig-tmp/mcp-server.mdx:18-24]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/pipe-store-publishing/app-submission-dialog.jpg](.github/pr-assets/pipe-store-publishing/app-submission-dialog.jpg)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [apps/screenpipe-app-tauri/components/__tests__/pipe-store-submission.test.tsx](apps/screenpipe-app-tauri/components/__tests__/pipe-store-submission.test.tsx)
- [apps/screenpipe-app-tauri/components/pipe-store-submission.tsx](apps/screenpipe-app-tauri/components/pipe-store-submission.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/composio-card.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/composio-card.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/composio-card.tsx](apps/screenpipe-app-tauri/components/settings/composio-card.tsx)
- [apps/screenpipe-app-tauri/lib/connections/foreground-oauth.test.ts](apps/screenpipe-app-tauri/lib/connections/foreground-oauth.test.ts)
- [apps/screenpipe-app-tauri/lib/connections/foreground-oauth.ts](apps/screenpipe-app-tauri/lib/connections/foreground-oauth.ts)
- [apps/screenpipe-app-tauri/lib/pipe-store-submission.ts](apps/screenpipe-app-tauri/lib/pipe-store-submission.ts)
- [apps/screenpipe-app-tauri/public/images/gmail.svg](apps/screenpipe-app-tauri/public/images/gmail.svg)
- [apps/screenpipe-app-tauri/public/images/google-docs.svg](apps/screenpipe-app-tauri/public/images/google-docs.svg)
- [apps/screenpipe-app-tauri/public/images/google-drive.svg](apps/screenpipe-app-tauri/public/images/google-drive.svg)
- [apps/screenpipe-app-tauri/public/images/google-sheets.svg](apps/screenpipe-app-tauri/public/images/google-sheets.svg)
- [apps/screenpipe-app-tauri/src-tauri/assets/extensions/connection-gate.ts](apps/screenpipe-app-tauri/src-tauri/assets/extensions/connection-gate.ts)
- [docs/mintlify/docs-mintlify-mig-tmp/api-recipes.mdx](docs/mintlify/docs-mintlify-mig-tmp/api-recipes.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/connection-reference.mdx](docs/mintlify/docs-mintlify-mig-tmp/connection-reference.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/connections.mdx](docs/mintlify/docs-mintlify-mig-tmp/connections.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/docs-maintenance.mdx](docs/mintlify/docs-mintlify-mig-tmp/docs-maintenance.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/faq.mdx](docs/mintlify/docs-mintlify-mig-tmp/faq.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/intune-deployment.mdx](docs/mintlify/docs-mintlify-mig-tmp/intune-deployment.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/meeting-intelligence.mdx](docs/mintlify/docs-mintlify-mig-tmp/meeting-intelligence.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/privacy-data-flow.mdx](docs/mintlify/docs-mintlify-mig-tmp/privacy-data-flow.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/privacy-filter.mdx](docs/mintlify/docs-mintlify-mig-tmp/privacy-filter.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/quickstart.mdx](docs/mintlify/docs-mintlify-mig-tmp/quickstart.mdx)
- [docs/mintlify/docs-mintlify-mig-tmp/troubleshooting.mdx](docs/mintlify/docs-mintlify-mig-tmp/troubleshooting.mdx)
- [docs/mintlify/validate-docs.mjs](docs/mintlify/validate-docs.mjs)
- [docs/pr-assets/public-manual-windows-update/after.png](docs/pr-assets/public-manual-windows-update/after.png)
- [docs/pr-assets/public-manual-windows-update/before.png](docs/pr-assets/public-manual-windows-update/before.png)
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



This page explains the fundamental architectural concepts that make Screenpipe unique: event-driven capture, local-first storage, AI integration through Pipes and MCP, and the privacy model.

---

## Event-Driven Capture

Screenpipe uses an **event-driven capture model** rather than continuous polling. Instead of capturing every frame at fixed intervals, the system listens for meaningful OS events that indicate user activity or screen changes, triggering captures only when necessary. This approach dramatically reduces CPU usage (to roughly 5-10%) and average storage requirements (around 20GB/month).

### Trigger Events and Capture Model

The core coordination for event-driven capture resides in the `event_driven_capture` module [crates/screenpipe-engine/src/event_driven_capture.rs:5-62](). This replaces older polling-based video capture with a system that responds to specific user and system events. Key capture triggers include:

| Event Type       | Code Entity                     | Description                                  |
|------------------|--------------------------------|----------------------------------------------|
| **App Switch**   | `CaptureTrigger::AppSwitch`     | When the foreground application changes.    |
| **Window Focus** | `CaptureTrigger::WindowFocus`   | Focus changes between windows within an app.|
| **Click**       | `CaptureTrigger::Click`          | Mouse click events detected.                  |
| **Typing Pause**| `CaptureTrigger::TypingPause`    | Triggered during pauses in keyboard input.   |
| **Scroll Stop** | `CaptureTrigger::ScrollStop`     | Triggered when scrolling activity ceases.    |
| **Visual Change**| `CaptureTrigger::VisualChange`   | Screen content changes independent of input (e.g. video). |
| **Idle Fallback**| `CaptureTrigger::Idle`           | Periodic fallback capture after inactivity timeout. |

This design ensures captures happen only on meaningful activity, avoiding redundant data capture during idle or unchanged periods.

### Implementation Highlights

- Each active monitor recording spawns an event-driven capture loop (`event_driven_capture.rs`) that listens asynchronously for trigger events and orchestrates captures under a timeout budget (typically 15s per capture).
- A key function, `paired_capture()`, performs an atomic operation concatenating a screen image snapshot with an accessibility tree capture [crates/screenpipe-engine/src/vision_manager/manager.rs:5-142](). This synchronous pairing ensures the image and semantic context are aligned in time.
- Captures include multi-layered exclusion filters, power profile adaptations (e.g., idle throttling), and fallback logic for accessibilities that might not expose enough text.

### Accessibility Tree Extraction vs. OCR

Screenpipe prioritizes accessibility tree extraction over OCR for textual data because it provides structured semantic context, is faster, and more accurate. However, if accessibility text is thin or incomplete, OCR (e.g., Apple Vision or Windows OCR) activates as a fallback.

The combined "paired capture" produces:
- A **screenshot** with pixel data
- An **accessibility node tree** with text, roles, bounds, and metadata
- Optional **OCR transcriptions** for unidentified text regions

### Diagram: Capture Flow with Decision Points

```mermaid
graph TD
    EventTrigger["CaptureTrigger Event<br/>(AppSwitch, Click, TypingPause, etc.)"]
    VisionMgr["VisionManager"]
    PairedCap["paired_capture()"]
    Screenshot["capture_monitor_image()"]
    A11yTree["walk_accessibility_tree()"]
    HasA11yText{"Has Accessibility Text?"}
    ThinContentCheck{"Is A11y Text Thin?"}
    A11yData["Structured Accessibility Data<br/>(AX Node Tree)"]
    OCRFallback["OCR Fallback<br/>(Apple Vision, Windows OCR)"]
    Storage["DatabaseManager<br/>(Insert Video Chunk, Frames, OCR, etc.)"]

    EventTrigger --> VisionMgr
    VisionMgr --> PairedCap
    PairedCap --> Screenshot
    PairedCap --> A11yTree
    A11yTree --> HasA11yText
    HasA11yText --> |Yes| ThinContentCheck
    ThinContentCheck --> |No| A11yData
    ThinContentCheck --> |Yes| OCRFallback
    HasA11yText --> |No| OCRFallback
    A11yData --> Storage
    OCRFallback --> Storage
```

Sources: [crates/screenpipe-engine/src/event_driven_capture.rs:5-62](), [crates/screenpipe-engine/src/vision_manager/manager.rs:5-142](), [README.md:104-119]()

---

## Local-First Data Storage

Screenpipe emphasizes a **local-first** philosophy. All captured data—video frames, audio transcriptions, UI events, accessibility trees, and extracted text—are stored locally, by default offline and optionally encrypted at rest.

### Directory and File Layout

The base directory is typically `~/.screenpipe/` (user’s home directory). The structure includes:

```
~/.screenpipe/
├── db.sqlite                # Core SQLite database (WAL journal mode)
├── store.bin                # Persistent settings store (SettingsStore)
├── screenpipe.log           # Rotating application logs
├── data/
│   └── snapshots/           # Per-monitor JPEG screenshots by monitor ID
└── pipes/                   # Local pipes directory
    └── my-pipe/
        └── pipe.md          # Pipe definition file (YAML + markdown)
```

This filesystem organization supports modular management of data and workflows.

### Database Architecture

The primary data repository is a SQLite database managed by the `DatabaseManager` abstraction. Features include:
- **WAL mode** for concurrency (enables readers during writes) [crates/screenpipe-engine/src/server.rs:130-170]().
- **FTS5 (Full Text Search)** extensions powering robust natural language search across frames, OCR text chunks, audio transcription texts, and UI events.

### Diagram: Storage Schema Entity Map

```mermaid
graph TD
    subgraph screenpipe-engine
        AppState["AppState"]
        DBM["DatabaseManager"]
    end
    
    subgraph SQLite_Tables
        Frames["frames<br/>(monitor_id, app_name, window_name, timestamp)"]
        OCRText["ocr_text<br/>(frame_id, text)"]
        AudioTranscripts["audio_transcriptions<br/>(text, speaker_id, timestamp)"]
        UIEvents["ui_events<br/>(event_type, app_name, window_name, details)"]
    end
    
    AppState --> DBM
    DBM --> Frames
    DBM --> OCRText
    DBM --> AudioTranscripts
    DBM --> UIEvents
```

- **Redaction**: The system supports asynchronous PII redaction on text and images at rest, configurable through `RecordingConfig` flags such as `async_pii_redaction` and `async_image_pii_redaction` [crates/screenpipe-engine/src/recording_config.rs:35-70]().

Sources: [crates/screenpipe-engine/src/bin/screenpipe-engine.rs:131-156](), [crates/screenpipe-engine/src/server.rs:130-170](), [crates/screenpipe-engine/src/recording_config.rs:35-70](), [README.md:60-80]()

---

## Pipes System

**Pipes** are user-definable automated AI workflows that operate on Screenpipe data at scheduled intervals. Each pipe corresponds to a directory under `~/.screenpipe/pipes/` containing a `pipe.md` file that specifies the workflow, AI prompts, scheduling, and optionally environment variables for secrets.

### PipeManager Responsibilities

- **Discovery**: Watches the `pipes` directory for new, changed, or removed pipes.
- **Scheduling**: Parses `schedule` frontmatter like `"every 30m"` to trigger execution.
- **Prompt Construction**: Prepends context such as time ranges, API URL endpoints, and output directories to the `pipe.md` content.
- **Execution**: Runs pipes using the `pi` coding agent through JSON-RPC or local API calls.
- **Result Handling**: Pipes can write files, trigger notifications, or call external APIs.

### Diagram: Pipe Execution Flow

```mermaid
flowchart LR
    PipeMD["pipe.md"]
    ScheduleMon["Schedule Monitor"]
    RunQueue["Pipe Execution Run Queue"]
    PiAgent["Pi AI Agent (coding agent)"]
    RESTAPI["Local REST API (/search)"]
    SQLiteDB["SQLite / FTS5 Database"]
    Actions["Side Effects<br/>(Write Files, Notify, External API)"]

    PipeMD --> ScheduleMon
    ScheduleMon --> RunQueue
    RunQueue --> PiAgent
    PiAgent --> RESTAPI
    RESTAPI --> SQLiteDB
    PiAgent --> Actions
```

Sources: [docs/mintlify/docs-mintlify-mig-tmp/pipes.mdx:130-160](), [crates/screenpipe-engine/src/server.rs:150-170]()

---

## Model Context Protocol (MCP) Integration

Screenpipe implements the **Model Context Protocol (MCP)**, which exposes local captured data securely to external AI assistants, IDEs, or tools such as Claude, Cursor, or VS Code extensions.

### MCP Server Features

- The `screenpipe-mcp` package runs a microservice that provides MCP endpoints.
- Offers LLM-accessible methods like `search_screen`, `list_audio`, `get_activity_summary` to query local data.
- Supports **MCP Apps**: interactive HTML/UI overlays that agents can show, enabling rich visualizations and workflows that operate on Screenpipe data in real time.

Sources: [README.md:99-104](), [docs/mintlify/docs-mintlify-mig-tmp/pipes.mdx:150-160]()

---

## Privacy Model

Screenpipe follows a privacy-conscious design with several technical enforcements:

1. **Local-Only Storage:** All data is stored locally in SQLite databases. Cloud sync or AI inference uses separate data paths and opt-in flows. Data does not leave the user’s device by default.  
2. **PII Masking and Redaction:** A trained ONNX privacy model on-device or the Tinfoil enclave automatically removes personally identifiable information from stored text and images asynchronously.
3. **Selective Capture Filtering:** App and window exclusion lists automatically drop sensitive applications. Incognito windows are detected and ignored.
4. **DRM Content Detection:** Captures pause automatically when DRM-protected streaming apps (Netflix, Disney+, etc.) are in focus.
5. **Auditability and Transparency:** Screenpipe is source-available, with a clearly documented privacy model [README.md:70-80]().

Sources: [crates/screenpipe-engine/src/recording_config.rs:40-65](), [apps/screenpipe-app-tauri/components/settings/privacy-section.tsx:10-15](), [README.md:70-80]()

---

## Summary Diagram: Core Concepts to Code Entities

```mermaid
graph TD
    subgraph "Event-Driven Capture"
        EvtLoop["event_driven_capture.rs"]
        VisionMgr["VisionManager (vision_manager/manager.rs)"]
        PairedCap["paired_capture()"]
        UIRecorder["UiRecorder (ui_recorder.rs)"]
    end

    subgraph "Local Storage"
        DBMgr["DatabaseManager (screenpipe-db)"]
        SQLite["SQLite DB with FTS5"]
        Settings["SettingsStore (store.bin)"]
    end

    subgraph "Pipes System"
        PipeMgr["PipeManager (server.rs)"]
        PipeDir["~/.screenpipe/pipes/"]
        PipeMD["pipe.md"]
        PiAgent["pi AI Agent"]
    end

    subgraph "MCP Server"
        MCPServer["screenpipe-mcp package"]
        MCPAPIs["MCP APIs: search_screen, list_audio"]
        MCPApps["MCP Apps (interactive UI)"]
    end

    subgraph "Privacy Model"
        PiiRedact["async_pii_redaction (recording_config.rs)"]
        Exclusions["App/Window Exclusion (capture_filters)"]
        Incognito["Incognito Detection (a11y/incognito)"]
        DRMDetection["DRM Pause Capture (recording_config.rs)"]
    end

    EvtLoop --> VisionMgr
    VisionMgr --> PairedCap
    PairedCap --> UIRecorder

    UIRecorder --> DBMgr
    DBMgr --> SQLite
    DBMgr --> Settings

    PipeDir --> PipeMD
    PipeMD --> PipeMgr
    PipeMgr --> PiAgent
    PipeMgr --> DBMgr

    MCPServer --> MCPAPIs
    MCPServer --> MCPApps
    MCPAPIs --> DBMgr

    PiiRedact --> DBMgr
    Exclusions --> EvtLoop
    Incognito --> EvtLoop
    DRMDetection --> EvtLoop
```

Sources: [crates/screenpipe-engine/src/event_driven_capture.rs:1-163](), [crates/screenpipe-engine/src/vision_manager/manager.rs:1-142](), [crates/screenpipe-engine/src/ui_recorder.rs:1-182](), [crates/screenpipe-engine/src/server.rs:130-170](), [crates/screenpipe-engine/src/recording_config.rs:30-70]()

---

## Full Details and File Pointers

| Concept                    | Primary Files and Lines                                            |
|----------------------------|------------------------------------------------------------------|
| Event-Driven Capture Loop   | `crates/screenpipe-engine/src/event_driven_capture.rs:1-163`      |
| VisionManager (Multi-Monitor Capture) | `crates/screenpipe-engine/src/vision_manager/manager.rs:1-142`         |
| Accessibility Tree Capture  | `crates/screenpipe-a11y/src/tree/mod.rs` and platform modules (`macos.rs`, `windows.rs`, `linux.rs`) |
| UI Recorder Integration     | `crates/screenpipe-engine/src/ui_recorder.rs:1-182`               |
| DatabaseManager & Storage   | `crates/screenpipe-engine/src/server.rs:130-170` and `bin/screenpipe-engine.rs:130-156` |
| Pipe System Lifecycle       | `docs/mintlify/docs-mintlify-mig-tmp/pipes.mdx` and `crates/screenpipe-engine/src/server.rs` |
| MCP Server Integration      | `packages/screenpipe-mcp` and README notes                      |
| Privacy Controls            | `crates/screenpipe-engine/src/recording_config.rs:30-70` and UI filters in `apps/screenpipe-app-tauri/components/settings/privacy-section.tsx` |

Sources:  
[crates/screenpipe-engine/src/event_driven_capture.rs:1-163](),  
[crates/screenpipe-engine/src/vision_manager/manager.rs:1-142](),  
[crates/screenpipe-engine/src/ui_recorder.rs:1-182](),  
[crates/screenpipe-engine/src/server.rs:130-170](),  
[crates/screenpipe-engine/src/bin/screenpipe-engine.rs:130-156](),  
[docs/mintlify/docs-mintlify-mig-tmp/pipes.mdx:130-160](),  
[README.md:60-140](),  
[apps/screenpipe-app-tauri/components/settings/privacy-section.tsx:10-15](),  
[crates/screenpipe-engine/src/recording_config.rs:30-70]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.lock](apps/screenpipe-app-tauri/src-tauri/Cargo.lock)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.toml](apps/screenpipe-app-tauri/src-tauri/Cargo.toml)
- [crates/screenpipe-audio/Cargo.toml](crates/screenpipe-audio/Cargo.toml)
- [crates/screenpipe-engine/src/analytics.rs](crates/screenpipe-engine/src/analytics.rs)
- [crates/screenpipe-engine/src/lib.rs](crates/screenpipe-engine/src/lib.rs)
- [crates/screenpipe-engine/src/resource_monitor.rs](crates/screenpipe-engine/src/resource_monitor.rs)
- [crates/screenpipe-engine/src/routes/mod.rs](crates/screenpipe-engine/src/routes/mod.rs)
- [crates/screenpipe-engine/src/routes/request_origin.rs](crates/screenpipe-engine/src/routes/request_origin.rs)
- [crates/screenpipe-engine/src/server.rs](crates/screenpipe-engine/src/server.rs)
- [crates/screenpipe-engine/src/telemetry_reporting.rs](crates/screenpipe-engine/src/telemetry_reporting.rs)
- [crates/screenpipe-screen/Cargo.toml](crates/screenpipe-screen/Cargo.toml)
- [docs/COVERAGE.md](docs/COVERAGE.md)
- [docs/coverage/CORE.md](docs/coverage/CORE.md)
- [docs/coverage/core-engine-map.json](docs/coverage/core-engine-map.json)
- [packages/sdk/Cargo.lock](packages/sdk/Cargo.lock)
- [packages/sdk/examples/tauri-app/src-tauri/Cargo.lock](packages/sdk/examples/tauri-app/src-tauri/Cargo.lock)

</details>



This page outlines the high-level system architecture of Screenpipe, a 24/7 AI memory system that records everything seen, said, or heard on your desktop with a local-first philosophy [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:1-11](). Screenpipe is structured around a Tauri-based desktop shell embedding a high-performance local Rust daemon (`screenpipe-engine`), an SQLite database, and modular capture and AI integration layers.

For deep technical details, refer to the child pages covering each subsystem.

---

## System Topology and Component Relationships

Screenpipe relies on an embedded server model where the Tauri desktop application spawns and communicates with a local Axum HTTP server and background recording workers. 

Title: System Topology — Tauri App to Code Entities
```mermaid
graph TB
    subgraph TauriApp["Tauri Desktop Application"]
        UI["React UI<br/>Timeline, Search, Settings"]
        Backend["Rust Backend<br/>main.rs, commands.rs"]
        EmbeddedServer["ServerCore<br/>embedded_server.rs"]
    end
    
    subgraph CoreEngine["Core Recording Engine"]
        VisionMgr["screenpipe-screen::VisionManager"]
        AudioMgr["screenpipe-audio::AudioManager"]
        A11yRec["screenpipe-a11y::UiRecorder"]
        CaptureSession["capture_session.rs<br/>Recording Control"]
    end
    
    subgraph DataLayer["Data Layer"]
        DbMgr["screenpipe-db::DatabaseManager"]
        FileStore["File Storage<br/>~/.screenpipe/data/"]
        StoreBin["store.rs<br/>SettingsStore"]
    end
    
    UI -->|"Tauri IPC"| Backend
    Backend -->|"ServerCore::new()"| EmbeddedServer
    EmbeddedServer -->|"CaptureSession::start()"| CaptureSession
    CaptureSession --> VisionMgr
    CaptureSession --> AudioMgr
    CaptureSession --> A11yRec
    
    VisionMgr -->|"insert_frames()"| DbMgr
    AudioMgr -->|"insert_audio_chunk()"| DbMgr
    A11yRec -->|"insert_ui_event()"| DbMgr
    VisionMgr -->|"write MP4"| FileStore
    Backend -->|"SettingsStore"| StoreBin
```

The `ServerCore` and `AppState` components manage long-lived resources like the SQLite connection pool and audio managers [crates/screenpipe-engine/src/server.rs:166-172](), while volatile capture lifecycles are coordinated via `CaptureSession` [apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs:5-12]().

Sources: [apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs:5-12](), [crates/screenpipe-engine/src/server.rs:166-172]()

---

## Subsystem Overviews

### 2.1 System Overview
Screenpipe integrates a Tauri desktop application, an embedded HTTP server (`SCServer` / `AppState`), multi-platform recording engines, SQLite persistence, and an AI gateway into a unified Cargo workspace [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:146-159](). The architecture ensures that all heavy processing runs locally in Rust while the TypeScript frontend handles rich user interactions.

For details, see [System Overview](#2.1).

Sources: [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:146-159](), [crates/screenpipe-engine/src/lib.rs:5-12]()

### 2.2 Data Capture Pipeline
The data capture pipeline runs continuously in the background, utilizing event-driven screen capture, accessibility tree extraction via platform APIs, OCR fallbacks, UI event monitoring, and DRM protection detection to safely ingest desktop context [crates/screenpipe-engine/src/lib.rs:14-22]().

For details, see [Data Capture Pipeline](#2.2).

Sources: [crates/screenpipe-engine/src/lib.rs:14-22]()

### 2.3 Audio Processing
Audio capture handles multi-channel microphone and system audio ingestion via `cpal` [crates/screenpipe-audio/Cargo.toml:27-29](). It includes Voice Activity Detection (`vad-rs`), speaker identification, deduplication, and transcription dispatch across local engines like Whisper and cloud providers like Deepgram or OpenAI [crates/screenpipe-audio/Cargo.toml:46-53]().

For details, see [Audio Processing](#2.3).

Sources: [crates/screenpipe-audio/Cargo.toml:27-53]()

---

## Data Capture & Processing Flow

Title: Capture & Processing Pipelines — Code Entities
```mermaid
graph LR
    subgraph Ingestion["Capture Layer"]
        Vision["screenpipe-screen<br/>VisionManager"]
        Audio["screenpipe-audio<br/>AudioManager"]
        A11y["screenpipe-a11y<br/>UiRecorder"]
    end
    
    subgraph Pipeline["Processing & Redaction"]
        Redact["screenpipe-redact<br/>PII / Redaction Pipeline"]
        Coord["screenpipe-sqlite-coordinator<br/>Write Queue"]
    end
    
    subgraph Storage["Storage Layer"]
        Db["screenpipe-db<br/>DatabaseManager"]
        Files["File System<br/>Parquet / MP4 Archives"]
    end
    
    Vision --> Redact
    Audio --> Redact
    A11y --> Coord
    Redact --> Coord
    Coord --> Db
    Vision --> Files
```

Sources: [crates/screenpipe-audio/Cargo.toml:72-75](), [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:154-169]()

---

### 2.4 Storage & Database
Screenpipe uses SQLite backed by FTS5 for full-text search, WAL mode for concurrency, and an organized write queue to prevent database locks [Cargo.toml:97-102](). Hybrid storage archives older payloads into Parquet format, balancing high-speed SQLite recall with long-term storage efficiency [crates/screenpipe-engine/src/lib.rs:41-42]().

For details, see [Storage & Database](#2.4).
- Hybrid storage internals: see [Hybrid Storage & Migration](#2.4.1).
- FTS5 keyword and semantic indexing: see [Search & Semantic Indexing](#2.4.2).

Sources: [Cargo.toml:97-102](), [crates/screenpipe-engine/src/lib.rs:41-42]()

### 2.5 AI Gateway & Usage Tracking
The AI Gateway mediates interactions with external LLM providers (Anthropic, Gemini, OpenRouter, Vertex) through a unified interface, managing rate limiting, tiered access, and cost tracking.

For details, see [AI Gateway & Usage Tracking](#2.5).

Sources: [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:146-157]()

### 2.6 Privacy & Redaction
The `screenpipe-redact` pipeline provides local PII scrubbing for both images and text using ONNX, CoreML, and DirectML adapters, ensuring sensitive user information is stripped before storage or transmission [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:162-169]().

For details, see [Privacy & Redaction](#2.6).

Sources: [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:162-169]()

---

# End of Architecture Page

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.lock](apps/screenpipe-app-tauri/src-tauri/Cargo.lock)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.toml](apps/screenpipe-app-tauri/src-tauri/Cargo.toml)
- [crates/screenpipe-audio/Cargo.toml](crates/screenpipe-audio/Cargo.toml)
- [crates/screenpipe-audio/src/utils/ffmpeg.rs](crates/screenpipe-audio/src/utils/ffmpeg.rs)
- [crates/screenpipe-core/src/ffmpeg.rs](crates/screenpipe-core/src/ffmpeg.rs)
- [crates/screenpipe-core/src/lib.rs](crates/screenpipe-core/src/lib.rs)
- [crates/screenpipe-core/src/video.rs](crates/screenpipe-core/src/video.rs)
- [crates/screenpipe-engine/src/analytics.rs](crates/screenpipe-engine/src/analytics.rs)
- [crates/screenpipe-engine/src/compaction_encoder.rs](crates/screenpipe-engine/src/compaction_encoder.rs)
- [crates/screenpipe-engine/src/lib.rs](crates/screenpipe-engine/src/lib.rs)
- [crates/screenpipe-engine/src/resource_monitor.rs](crates/screenpipe-engine/src/resource_monitor.rs)
- [crates/screenpipe-engine/src/routes/frames.rs](crates/screenpipe-engine/src/routes/frames.rs)
- [crates/screenpipe-engine/src/routes/mod.rs](crates/screenpipe-engine/src/routes/mod.rs)
- [crates/screenpipe-engine/src/routes/request_origin.rs](crates/screenpipe-engine/src/routes/request_origin.rs)
- [crates/screenpipe-engine/src/server.rs](crates/screenpipe-engine/src/server.rs)
- [crates/screenpipe-engine/src/snapshot_compaction.rs](crates/screenpipe-engine/src/snapshot_compaction.rs)
- [crates/screenpipe-engine/src/telemetry_reporting.rs](crates/screenpipe-engine/src/telemetry_reporting.rs)
- [crates/screenpipe-engine/src/video.rs](crates/screenpipe-engine/src/video.rs)
- [crates/screenpipe-engine/src/video_cache.rs](crates/screenpipe-engine/src/video_cache.rs)
- [crates/screenpipe-engine/src/video_utils.rs](crates/screenpipe-engine/src/video_utils.rs)
- [crates/screenpipe-engine/tests/compaction_encoder_test.rs](crates/screenpipe-engine/tests/compaction_encoder_test.rs)
- [crates/screenpipe-screen/Cargo.toml](crates/screenpipe-screen/Cargo.toml)
- [docs/COVERAGE.md](docs/COVERAGE.md)
- [docs/coverage/CORE.md](docs/coverage/CORE.md)
- [docs/coverage/core-engine-map.json](docs/coverage/core-engine-map.json)
- [packages/sdk/Cargo.lock](packages/sdk/Cargo.lock)
- [packages/sdk/examples/tauri-app/src-tauri/Cargo.lock](packages/sdk/examples/tauri-app/src-tauri/Cargo.lock)

</details>



This page documents the component topology of Screenpipe, detailing the integration of the Tauri desktop application, the embedded HTTP server, the multi-engine recording pipeline, the SQLite database layer, the AI execution layer, and the Cargo workspace crate map. It establishes the architectural invariants, core implementations, data flows, and subsystem interactions that power this 24/7 local-first AI memory system.

---

## Component Topology

Screenpipe is structured as a modular Rust workspace consisting of a native Tauri desktop shell embedding an Axum HTTP server (`screenpipe-engine`), concurrent capture engines (`screenpipe-screen`, `screenpipe-audio`, `screenpipe-a11y`), a shared SQLite persistence layer (`screenpipe-db`), and local/cloud AI execution utilities.

```mermaid
graph TB
    subgraph "Desktop Shell apps/screenpipe-app-tauri"
        Main["main.rs<br/>(AppHandle & Lifecycle)"]
        Tray["tray.rs<br/>(System Tray & Menu)"]
        Vault["screenpipe-vault<br/>(Encrypted Storage)"]
        Store["store.rs<br/>(Settings & Recovery)"]
        CaptureSession["CaptureSession<br/>(Recording Orchestration)"]
    end

    subgraph "Core Daemon & Server crates/screenpipe-engine"
        ServerCore["server.rs<br/>(Axum HTTP API & AppState)"]
        Coordinator["screenpipe-sqlite-coordinator<br/>(Write Serialization)"]
    end

    subgraph "Capture & Processing Crates crates/*"
        ScreenpipeScreen["screenpipe-screen<br/>(Screen Capture, OCR, Video)"]
        ScreenpipeAudio["screenpipe-audio<br/>(Audio Capture, VAD, STT)"]
        ScreenpipeA11y["screenpipe-a11y<br/>(UI Accessibility Tree)"]
        ScreenpipeDB["screenpipe-db<br/>(SQLite + FTS5 Schema)"]
        ScreenpipeRedact["screenpipe-redact<br/>(PII & Redaction Pipeline)"]
    end
    
    Frontend["Tauri Frontend (React + TS)"]

    Frontend <-->|Tauri Invoke RPC| Main
    Main --> Tray
    Main --> Vault
    Main --> ServerCore
    Main --> CaptureSession

    CaptureSession --> ScreenpipeScreen
    CaptureSession --> ScreenpipeAudio
    CaptureSession --> ScreenpipeA11y

    ScreenpipeScreen --> ScreenpipeDB
    ScreenpipeAudio --> ScreenpipeDB
    ScreenpipeA11y --> ScreenpipeDB
    ServerCore --> ScreenpipeDB
    ScreenpipeDB --> Coordinator
    ServerCore --> ScreenpipeVault
```
**Title:** Screenpipe Component Topology and Subsystem Integration  
**Sources:**  
- [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:31-170]()  
- [Cargo.toml:5-15]()  
- [crates/screenpipe-engine/src/server.rs:166-172]()  
- [crates/screenpipe-engine/src/lib.rs:5-35]()  

---

## Cargo Workspace Crate Map

The repository is organized as a Cargo workspace with members defined at the root manifest and within the Tauri desktop application package. This separation enforces strict module boundaries between the UI shell, local daemon, capture engines, and cryptographic storage.

| Crate Name | Workspace Path | Primary Responsibilities |
| --- | --- | --- |
| `screenpipe-app` | `apps/screenpipe-app-tauri/src-tauri` | Tauri shell, window management, tray, global shortcuts, and frontend IPC bindings [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:9-10]() |
| `screenpipe-engine` | `crates/screenpipe-engine` | Local daemon, Axum REST/WebSocket server, background watchers, and pipe execution [crates/screenpipe-engine/src/lib.rs:5-18]() |
| `screenpipe-screen` | `crates/screenpipe-screen` | Screen capture, video chunk encoding, multi-monitor handling, and OCR execution |
| `screenpipe-audio` | `crates/screenpipe-audio` | Audio capture (`cpal`), VAD (`vad-rs`), diarization, and STT pipelines (Whisper/Deepgram) [crates/screenpipe-audio/Cargo.toml:27-52]() |
| `screenpipe-a11y` | `crates/screenpipe-a11y` | Platform accessibility tree extraction and UI event monitoring |
| `screenpipe-db` | `crates/screenpipe-db` | SQLite schema management, FTS5 full-text search indexing, and query abstractions |
| `screenpipe-core` | `crates/screenpipe-core` | Shared primitives, types, configuration contracts, and client SDK bindings |
| `screenpipe-vault` | `crates/screenpipe-vault` | Encrypted storage management (`store.bin`), secret proxying, and keys |
| `screenpipe-redact` | `crates/screenpipe-redact` | Asynchronous PII reconciliation, OCR/transcript redaction, and ONNX/CoreML adapters [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:162-169]() |
| `screenpipe-events` | `crates/screenpipe-events` | Inter-thread and inter-process event distribution definitions |

**Sources:**  
- [Cargo.toml:5-15]()  
- [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:31-170]()  
- [crates/screenpipe-engine/src/lib.rs:5-35]()  

---

## Embedded Server & Axum Architecture

The local daemon runs inside `screenpipe-engine`, hosting an Axum web server that services both the Tauri frontend and external API clients (such as MCP servers and AI agents).

### Server Initialization and Binding

The server bootstraps its routing table via `server.rs`, configuring middleware layers such as CORS and tracing [crates/screenpipe-engine/src/server.rs:5-110](). To prevent port exhaustion and `TIME_WAIT` conflicts on Windows during rapid daemon restarts, socket binding implements platform-specific reuse logic [crates/screenpipe-engine/src/server.rs:112-134]().

```rust
pub async fn bind_listener(addr: SocketAddr) -> std::io::Result<TcpListener> {
    #[cfg(target_os = "windows")]
    {
        use socket2::{Domain, Protocol, Socket, Type};
        let domain = if addr.is_ipv4() { Domain::IPV4 } else { Domain::IPV6 };
        let socket = Socket::new(domain, Type::STREAM, Some(Protocol::TCP))?;
        socket.set_reuse_address(true)?;
        socket.set_nonblocking(true)?;
        socket.bind(&addr.into())?;
        socket.listen(1024)?;
        TcpListener::from_std(socket.into())
    }
    #[cfg(not(target_os = "windows"))]
    {
        TcpListener::bind(addr).await
    }
}
```

- **`AppState` Struct:** Holds shared references to the `DatabaseManager`, `AudioManager`, `HistoryAccessPolicy`, hot frame caches, and active configurations [crates/screenpipe-engine/src/server.rs:166-172]().
- **Concurrency Controls:** Implements bounded read pools and search query concurrency bounds to maintain low latency under heavy FTS5 indexing loads [crates/screenpipe-engine/src/server.rs:158-164]().

**Sources:**  
- [crates/screenpipe-engine/src/server.rs:5-172]()  

---

## Recording Engines & Architectural Invariants

Capture workflows are managed as independent, fault-tolerant worker streams. The engine architecture enforces strict operational invariants to guarantee stability and data integrity [crates/screenpipe-engine/src/lib.rs:23-34]().

### Core Invariants

1. **Fail-Closed Capture:** When a critical fault occurs (such as disk pressure exhaustion, permission revocation, or a database hard fault), the affected recorder stops immediately and remains stopped until an explicit resume signal is proven. The system never recovers optimistically [crates/screenpipe-engine/src/lib.rs:25-27]().
2. **Observed-Progress Health:** Health status is derived from verified output generation rather than process liveness. A background thread that is running but producing zero frames or audio transcripts is flagged as unhealthy [crates/screenpipe-engine/src/lib.rs:28-29]().
3. **Database Serialization:** All database transactions and writes are routed exclusively through `screenpipe-db` and coordinated to prevent deadlocks or pool starvation [crates/screenpipe-engine/src/lib.rs:30-31]().

**Sources:**  
- [crates/screenpipe-engine/src/lib.rs:5-35]()  

---

## System Verification & Coverage Topology

Screenpipe tracks functional robustness and platform coverage across its core crates using structured behavioral test suites mapped in the core engine coverage manifest [docs/coverage/CORE.md:1-20]().

| Platform | Active Test Suites | Active Test Blocks | Weighted Coverage Points | Critical Flow Score |
| --- | --- | --- | --- | --- |
| Windows | 33 | 3,894 | 3,268.0 | 100% [docs/coverage/CORE.md:24-26]() |
| macOS | 32 | 3,939 | 3,264.1 | 100% [docs/coverage/CORE.md:24-27]() |
| Linux | 29 | 3,472 | 2,886.3 | 100% [docs/coverage/CORE.md:24-28]() |

**Sources:**  
- [docs/coverage/CORE.md:1-29]()  
- [docs/coverage/core-engine-map.json:1-75]()

---

# Page: Data Capture Pipeline

# Data Capture Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/e2e/search-only.e2e.ts](apps/screenpipe-app-tauri/e2e/search-only.e2e.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-permission-monitor.tsx](apps/screenpipe-app-tauri/lib/hooks/use-permission-monitor.tsx)
- [apps/screenpipe-app-tauri/src-tauri/src/capture_session.rs](apps/screenpipe-app-tauri/src-tauri/src/capture_session.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/engine_events/permission.rs](apps/screenpipe-app-tauri/src-tauri/src/engine_events/permission.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/linux_webkit_env.rs](apps/screenpipe-app-tauri/src-tauri/src/linux_webkit_env.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/search_only.rs](apps/screenpipe-app-tauri/src-tauri/src/search_only.rs)
- [crates/screenpipe-a11y/Cargo.toml](crates/screenpipe-a11y/Cargo.toml)
- [crates/screenpipe-a11y/src/capture_diagnostics.rs](crates/screenpipe-a11y/src/capture_diagnostics.rs)
- [crates/screenpipe-a11y/src/config.rs](crates/screenpipe-a11y/src/config.rs)
- [crates/screenpipe-a11y/src/incognito/linux.rs](crates/screenpipe-a11y/src/incognito/linux.rs)
- [crates/screenpipe-a11y/src/incognito/macos.rs](crates/screenpipe-a11y/src/incognito/macos.rs)
- [crates/screenpipe-a11y/src/incognito/mod.rs](crates/screenpipe-a11y/src/incognito/mod.rs)
- [crates/screenpipe-a11y/src/incognito/titles.rs](crates/screenpipe-a11y/src/incognito/titles.rs)
- [crates/screenpipe-a11y/src/incognito/windows.rs](crates/screenpipe-a11y/src/incognito/windows.rs)
- [crates/screenpipe-a11y/src/lib.rs](crates/screenpipe-a11y/src/lib.rs)
- [crates/screenpipe-a11y/src/platform/macos.rs](crates/screenpipe-a11y/src/platform/macos.rs)
- [crates/screenpipe-a11y/src/platform/macos_click_attribution_e2e.rs](crates/screenpipe-a11y/src/platform/macos_click_attribution_e2e.rs)
- [crates/screenpipe-a11y/src/platform/macos_click_attribution_eval.rs](crates/screenpipe-a11y/src/platform/macos_click_attribution_eval.rs)
- [crates/screenpipe-a11y/src/platform/mod.rs](crates/screenpipe-a11y/src/platform/mod.rs)
- [crates/screenpipe-a11y/src/platform/retained_tree.rs](crates/screenpipe-a11y/src/platform/retained_tree.rs)
- [crates/screenpipe-a11y/src/platform/windows.rs](crates/screenpipe-a11y/src/platform/windows.rs)
- [crates/screenpipe-a11y/src/platform/windows_uia.rs](crates/screenpipe-a11y/src/platform/windows_uia.rs)
- [crates/screenpipe-a11y/src/tree/electron_docs.rs](crates/screenpipe-a11y/src/tree/electron_docs.rs)
- [crates/screenpipe-a11y/src/tree/linux.rs](crates/screenpipe-a11y/src/tree/linux.rs)
- [crates/screenpipe-a11y/src/tree/macos.rs](crates/screenpipe-a11y/src/tree/macos.rs)
- [crates/screenpipe-a11y/src/tree/mod.rs](crates/screenpipe-a11y/src/tree/mod.rs)
- [crates/screenpipe-a11y/src/tree/windows.rs](crates/screenpipe-a11y/src/tree/windows.rs)
- [crates/screenpipe-a11y/src/url_filter.rs](crates/screenpipe-a11y/src/url_filter.rs)
- [crates/screenpipe-capture/examples/ocr_gate_ab.rs](crates/screenpipe-capture/examples/ocr_gate_ab.rs)
- [crates/screenpipe-capture/src/paired_capture.rs](crates/screenpipe-capture/src/paired_capture.rs)
- [crates/screenpipe-connect/src/connections/posthog.rs](crates/screenpipe-connect/src/connections/posthog.rs)
- [crates/screenpipe-core/examples/probe_accessibility.rs](crates/screenpipe-core/examples/probe_accessibility.rs)
- [crates/screenpipe-core/examples/probe_screen_recording.rs](crates/screenpipe-core/examples/probe_screen_recording.rs)
- [crates/screenpipe-core/src/permissions.rs](crates/screenpipe-core/src/permissions.rs)
- [crates/screenpipe-engine/src/event_driven_capture.rs](crates/screenpipe-engine/src/event_driven_capture.rs)
- [crates/screenpipe-engine/src/hd_recorder.rs](crates/screenpipe-engine/src/hd_recorder.rs)
- [crates/screenpipe-engine/src/permission_monitor.rs](crates/screenpipe-engine/src/permission_monitor.rs)
- [crates/screenpipe-engine/src/sleep_monitor.rs](crates/screenpipe-engine/src/sleep_monitor.rs)
- [crates/screenpipe-engine/src/ui_recorder.rs](crates/screenpipe-engine/src/ui_recorder.rs)
- [crates/screenpipe-engine/src/vision_manager/manager.rs](crates/screenpipe-engine/src/vision_manager/manager.rs)
- [crates/screenpipe-engine/src/vision_manager/monitor_watcher.rs](crates/screenpipe-engine/src/vision_manager/monitor_watcher.rs)
- [crates/screenpipe-screen/examples/ocr_gate_ab_windows.rs](crates/screenpipe-screen/examples/ocr_gate_ab_windows.rs)
- [crates/screenpipe-screen/examples/screenshot_redaction_probe.rs](crates/screenpipe-screen/examples/screenshot_redaction_probe.rs)
- [crates/screenpipe-screen/src/capture_screenshot_by_window.rs](crates/screenpipe-screen/src/capture_screenshot_by_window.rs)
- [crates/screenpipe-screen/src/core.rs](crates/screenpipe-screen/src/core.rs)
- [crates/screenpipe-screen/src/lib.rs](crates/screenpipe-screen/src/lib.rs)
- [crates/screenpipe-screen/src/microsoft.rs](crates/screenpipe-screen/src/microsoft.rs)
- [crates/screenpipe-screen/src/monitor.rs](crates/screenpipe-screen/src/monitor.rs)
- [crates/screenpipe-screen/src/monitor/linux.rs](crates/screenpipe-screen/src/monitor/linux.rs)
- [crates/screenpipe-screen/src/monitor/linux_portal.rs](crates/screenpipe-screen/src/monitor/linux_portal.rs)
- [crates/screenpipe-screen/src/monitor/linux_portal_dbus_tests.rs](crates/screenpipe-screen/src/monitor/linux_portal_dbus_tests.rs)
- [crates/screenpipe-screen/src/monitor/linux_portal_token.rs](crates/screenpipe-screen/src/monitor/linux_portal_token.rs)
- [crates/screenpipe-screen/src/monitor/linux_wayland.rs](crates/screenpipe-screen/src/monitor/linux_wayland.rs)
- [crates/screenpipe-screen/src/monitor/macos.rs](crates/screenpipe-screen/src/monitor/macos.rs)
- [crates/screenpipe-screen/src/ocr_worker.rs](crates/screenpipe-screen/src/ocr_worker.rs)
- [crates/screenpipe-screen/src/screenshot_privacy.rs](crates/screenpipe-screen/src/screenshot_privacy.rs)
- [crates/screenpipe-screen/src/screenshot_privacy/macos.rs](crates/screenpipe-screen/src/screenshot_privacy/macos.rs)
- [crates/screenpipe-screen/src/screenshot_privacy/scene.rs](crates/screenpipe-screen/src/screenshot_privacy/scene.rs)
- [crates/screenpipe-screen/src/screenshot_privacy/stream.rs](crates/screenpipe-screen/src/screenshot_privacy/stream.rs)
- [crates/screenpipe-screen/src/text_regions.rs](crates/screenpipe-screen/src/text_regions.rs)
- [crates/screenpipe-screen/tests/fixtures/cached-screenshot-source-diagnostic.txt](crates/screenpipe-screen/tests/fixtures/cached-screenshot-source-diagnostic.txt)
- [crates/screenpipe-screen/tests/fixtures/filtered-capture-diagnostic.txt](crates/screenpipe-screen/tests/fixtures/filtered-capture-diagnostic.txt)
- [crates/screenpipe-screen/tests/windows_vision_test.rs](crates/screenpipe-screen/tests/windows_vision_test.rs)
- [docs/TESTING.md](docs/TESTING.md)
- [packages/sdk/recorder-core/src/platform/recorder.rs](packages/sdk/recorder-core/src/platform/recorder.rs)
- [scripts/native-test-fixtures/macos/title-churn.swift](scripts/native-test-fixtures/macos/title-churn.swift)

</details>



This page documents how Screenpipe captures screen data and UI events driven by user activity, accessibility tree extraction with OCR fallback, UI event monitoring, DRM detection to avoid protected content capture, and monitor watching for dynamic system changes.

---

## Overview

Screenpipe implements an **event-driven screen capture pipeline** that triggers captures only on meaningful user interactions such as application switches, window focus changes, clicks, typing pauses, scroll stops, clipboard changes, visual changes, and idle fallbacks. This optimizes resource usage by avoiding unnecessary polling captures.

It combines native accessibility tree extraction on macOS, Windows, and Linux with a fallback to OCR-based text extraction for robust text retrieval from screen content. UI events like clicks and keypresses are captured and correlated to captured frames, enhancing contextual search and recall.

Dynamic monitor watching supports detection of monitor connect/disconnect events and adapts capture tasks accordingly. DRM detection prevents capture during protected video playback by known apps or URLs. The pipeline uses various controllers and power profiles to manage capture quality, frequency, and resource use.

The following diagram shows the relationship between major subsystems and key code entities:

```mermaid
flowchart TD
    subgraph "UI Event Capture\n(screenpipe-a11y / ui_recorder.rs)"
        UIR["UiRecorder\n`ui_recorder.rs`"]
        TWP["TreeWalkerPlatform\n`tree/macos.rs`, `tree/windows.rs`, `tree/linux.rs`"]
    end

    subgraph "Event-Driven Capture\n(screenpipe-engine/event_driven_capture.rs)"
        EDC["EventDrivenCapture module\n`event_driven_capture.rs`"]
        TRIG["CaptureTrigger enum\n`event_driven_capture.rs`"]
        TRIG_TX["TriggerSender broadcast channel\n`event_driven_capture.rs`"]
    end

    subgraph "Paired Capture\n(screenpipe-capture/paired_capture.rs)"
        PC["paired_capture()\n`paired_capture.rs`"]
        SNAP["SnapshotWriter\n`screenpipe-screen/src/snapshot_writer.rs`"]
        PII["remove_pii()\n`screenpipe-core`"]
    end

    subgraph "Vision Manager\n(screenpipe-engine/vision_manager/manager.rs)"
        VM["VisionManager struct\n`vision_manager/manager.rs`"]
        MON_TASK["Per-monitor capture task"]
    end

    subgraph "Storage\n(screenpipe-db)"
        DB["DatabaseManager\n`db.rs`"]
        FRAMES["frames table"]
    end

    subgraph "DRM Detection\n(screenpipe-engine/drm_detector.rs)"
        DRM["DRMDetector class"]
    end

    subgraph "Monitor Watcher\n(screenpipe-engine/vision_manager/monitor_watcher.rs)"
        MON_WATCHER["MonitorWatcher loop"]
    end

    UIR -->|"UI events"| TRIG_TX
    EDC -->|"Polls ActivityFeed"| TRIG_TX
    TRIG_TX -->|"Broadcast triggers"| MON_TASK
    MON_TASK --> PC
    TWP -->|"Accessibility trees"| PC
    PC --> SNAP
    PC --> PII
    PC --> DB
    DB --> FRAMES
    DRM --> VM
    MON_WATCHER --> VM
```

Sources:  
[crates/screenpipe-engine/src/event_driven_capture.rs:5-52]()  
[crates/screenpipe-engine/src/vision_manager/manager.rs:5-142]()  
[crates/screenpipe-a11y/src/platform/macos.rs:5-162]()  
[crates/screenpipe-a11y/src/tree/macos.rs:5-182]()  
[crates/screenpipe-a11y/src/tree/windows.rs:5-208]()  
[crates/screenpipe-a11y/src/tree/linux.rs:5-203]()  
[crates/screenpipe-engine/src/ui_recorder.rs:1-182]()  
[crates/screenpipe-engine/src/drm_detector.rs:5-56]()  
[crates/screenpipe-engine/src/vision_manager/monitor_watcher.rs:1-132]()

---

## Screen Capture Pipeline

### Capture Triggers

Capture events are represented by the `CaptureTrigger` enum, which enumerates all user events causing a capture:

| Variant | Trigger Condition | Source |
|---------|-------------------|--------|
| `AppSwitch { app_name }` | User switches applications | UI event |
| `WindowFocus { window_name }` | Window focus change within same app | UI event |
| `Click` | Mouse click detected | UI event |
| `TypingPause` | User stopped typing (pause after keystroke activity) | Activity poll |
| `ScrollStop` | Scrolling stopped | Activity poll |
| `KeyPress` | Keyboard event observed (if enabled) | UI event |
| `Clipboard` | Clipboard content changed | UI event |
| `VisualChange` | Screen visual content changed without input (video, animation) | Visual poll |
| `Idle` | Periodic fallback when idle | Activity poll |
| `Manual` | Manual/forced capture request | API / code |

These triggers drive an event-driven capture loop that listens on a broadcast channel (`TriggerSender`) to schedule capture tasks per monitor.

Sources: [crates/screenpipe-engine/src/event_driven_capture.rs:87-117]()

---

### EventDrivenCapture and VisionManager Coordination

`VisionManager` manages screen recording across multiple monitors. It:

- Maintains a map of active per-monitor recording tasks.
- Uses a broadcast channel to receive `CaptureTrigger`s.
- Spawns dynamic capture loops that respond to triggers and power profile changes.
- Coordinates with specialized controllers:
  - **FocusAwareController**: prioritizes focused monitor capture.
  - **HighFpsController**: manages high frame rate capture during active sessions.
  - **PowerProfile**: adapts capture intervals and detail level based on power states.

Each monitor task captures paired screenshots and accessibility trees triggered by the event-driven capture system.

Sources:  
[crates/screenpipe-engine/src/vision_manager/manager.rs:70-130]()

---

### Accessibility Tree Extraction with Fallback

Screenpipe extracts UI accessibility trees to obtain structured text content from applications to enhance search and recall.

- The `TreeWalkerPlatform` trait defines platform-specific tree walking strategies.
- On **macOS**, `tree/macos.rs` uses `cidre` AX APIs including:
  - Filtering excluded apps (e.g., password managers, screen capture UIs).
  - Extracting absolute file paths for editor documents via AXDocument or Electron-specific state files.
  - Retrieving browser URL information from Safari, Chrome, Arc.
- On **Windows**, `tree/windows.rs` utilizes UI Automation (UIA) with caching:
  - Filters exclude password managers, system UI, and certain fragile providers.
  - Captures visible text and certain structural nodes.
- On **Linux**, `tree/linux.rs` uses AT-SPI2 over D-Bus:
  - Parses UI hierarchy with role-based filtering.

Accessibility tree nodes are represented by the `AccessibilityTreeNode` struct, which stores hierarchy, bounding boxes (normalized to 0-1 relative to monitor or window), line spans for multi-line text, and various automation properties such as automation ID, class name, and URL.

OCR acts as a fallback for content not accessible via the accessibility APIs.

Sources:  
[crates/screenpipe-a11y/src/tree/macos.rs:10-182]()  
[crates/screenpipe-a11y/src/tree/windows.rs:5-208]()  
[crates/screenpipe-a11y/src/tree/linux.rs:5-203]()  
[crates/screenpipe-a11y/src/tree/mod.rs:73-156]()

---

### DRM Detection to Avoid Protected Content Capture

Screenpipe uses a DRM detection mechanism (`DRMDetector`) that:

- Checks the focused app's executable or process name against a list of known DRM/streaming providers (Netflix, Disney+, Hulu, Horizon Client, etc.).
- Checks URLs in the focused browser matching domains serving DRM content (e.g., netflix.com, primevideo.com).
- On DRM detection, releases system recording handles by stopping VisionManager monitor tasks and suspending UI event recording. This avoids capturing blank or black screens common with DRM playback.

This behavior preserves system stability and user privacy.

Sources:  
[crates/screenpipe-engine/src/drm_detector.rs:5-56]()

---

### UI Event Monitoring and Correlation

The `UiRecorder` integrates UI event capture into the Screenpipe pipeline:

- Runs platform-specific capture (macOS uses CGEventTap and Accessibility APIs; Windows uses low-level SetWindowsHookEx hooks and UI Automation).
- Captures events such as clicks, key presses, clipboard updates, scrolls, app switches, and window focus changes.
- Correlates UI events with captures via a `CorrelationId` assigned on capture triggers.
- Batches events and applies throttling to mouse movement and keystrokes to reduce noise.
- Supports configurable granularity in capturing privacy-sensitive information like keystrokes and clipboard content.
- Enriches click events with accessibility context when available to improve semantic understanding.

**UI Event to Capture Trigger Flow**

```mermaid
sequenceDiagram
    participant OS as "OS Input Event (Hook/Tap)"
    participant UIR as "UiRecorder\n`ui_recorder.rs`"
    participant AF as "ActivityFeed\n(screenpipe-a11y)"
    participant EDC as "EventDrivenCapture\n`event_driven_capture.rs`"
    participant TS as "TriggerSender\n(broadcast channel)"

    OS->>UIR: Mouse click / Key press
    UIR->>AF: Log ActivityKind event
    UIR->>TS: Send CaptureTriggerMsg (with CorrelationId)
    loop Continuous Poll
        EDC->>AF: Query activity state (idle time)
        AF-->>EDC: Activity durations and idle flags
        EDC->>TS: Send CaptureTrigger::Idle or VisualChange
    end
```

Sources:  
[crates/screenpipe-engine/src/ui_recorder.rs:5-182]()  
[crates/screenpipe-a11y/src/platform/macos.rs:5-162]()  
[crates/screenpipe-engine/src/event_driven_capture.rs:87-91]()  
[crates/screenpipe-engine/src/frame_linker_actor.rs:15-23]()

---

### Monitor Watching and Lifecycle Management

Screenpipe includes a `MonitorWatcher` that:

- Polls the system every few seconds for monitor connect/disconnect, resolution, and primary status changes with `list_monitors_detailed()`.
- Keeps a cached snapshot of monitor info to avoid blocking system calls on hot paths like health checks.
- Observes system sleep/wake and screen lock/unlock states using platform-specific methods (e.g., `CGSessionCopyCurrentDictionary` on macOS).
- Implements watchdogs to detect silent capture loop stalls ("silent-wedge") where frames stop being written but status remains "Running".
- Triggers recovery and restart of capture loops on fault detection or topology changes.

This maintains robustness by adapting capture tasks dynamically and recovering from system or capture pipeline faults.

Sources:  
[crates/screenpipe-engine/src/vision_manager/monitor_watcher.rs:1-132]()  
[crates/screenpipe-engine/src/sleep_monitor.rs:5-157]()  
[crates/screenpipe-screen/src/monitor.rs:43-55]()

---

### Key Data Structures

| Entity | Description | Defined In |
|--------|-------------|------------|
| `CaptureParams` | Stable configuration bundle for a single capture operation | `event_driven_capture.rs` [62-74]() |
| `CaptureTrigger` | Enum representing user/system events that cause captures | `event_driven_capture.rs` [87-120]() |
| `CaptureTriggerMsg` | Capture trigger coupled with a unique `correlation_id` for linking UI events | `event_driven_capture.rs` [126-129]() |
| `VisionManager` | Central orchestrator managing multi-monitor recording tasks | `vision_manager/manager.rs` [111-142]() |
| `UiRecorder` | UI event capture system integrating input and accessibility data | `ui_recorder.rs` [109-182]() |
| `AccessibilityTreeNode` | Structured node from platform accessibility tree, with hierarchical and bounding box metadata | `tree/mod.rs` [77-156]() |
| `SafeMonitor` | Represents a physical monitor with cached handles and metadata | `screenpipe-screen/src/monitor.rs` [97-171]() |
| `DRMDetector` | Detects DRM protected content by process or URL and triggers capture pause | `drm_detector.rs` [5-56]() |

Sources:  
[crates/screenpipe-engine/src/event_driven_capture.rs:62-129]()  
[crates/screenpipe-engine/src/vision_manager/manager.rs:111-142]()  
[crates/screenpipe-engine/src/ui_recorder.rs:109-182]()  
[crates/screenpipe-a11y/src/tree/mod.rs:77-156]()  
[crates/screenpipe-screen/src/monitor.rs:97-171]()  
[crates/screenpipe-engine/src/drm_detector.rs:5-56]()

---

# Summary

The Data Capture Pipeline in Screenpipe is a complex, event-driven system that balances responsiveness, privacy, and efficiency. It leverages native platform capabilities to extract rich UI context beyond mere pixels, efficiently manages capture tasks per monitor, integrates UI event recording for contextual correlation, and guards against capturing protected content via DRM detection. Dynamic system state monitoring ensures resilient capture through topology changes, screen locks, and system sleep states. This design underpins Screenpipe’s core value of recording a trustworthy, searchable memory of user screen activity.

# Mermaid Diagram: Associating Natural Language Components to Core Code Entities

```mermaid
classDiagram
    class VisionManager {
        <<struct>>
        -config: VisionManagerConfig
        -recording_tasks: DashMap<u32, JoinHandle<()>>
        +start()
        +stop()
    }

    class EventDrivenCapture {
        <<module>>
        +CaptureTrigger
        +TriggerSender
        +capture_loop()
    }

    class UiRecorder {
        <<struct>>
        -config: UiCaptureConfig
        +start_recording()
        +stop_recording()
        +recv_event()
    }

    class DRMPause {
        <<struct>>
        +detect_drm()
        +pause_capture()
    }

    class MonitorWatcher {
        <<async task>>
        +poll_monitors()
        +detect_topology_change()
    }

    VisionManager --> EventDrivenCapture : subscribes to triggers
    UiRecorder --> EventDrivenCapture : sends capture triggers
    EventDrivenCapture --> VisionManager : triggers per-monitor captures
    VisionManager --> DRMPause : queries DRM status
    MonitorWatcher --> VisionManager : restart tasks on topology changes
```

Sources:  
[crates/screenpipe-engine/src/event_driven_capture.rs:21-42]()  
[crates/screenpipe-engine/src/vision_manager/manager.rs:111-142]()  
[crates/screenpipe-engine/src/ui_recorder.rs:109-182]()  
[crates/screenpipe-engine/src/drm_detector.rs:5-56]()  
[crates/screenpipe-engine/src/vision_manager/monitor_watcher.rs:1-132]()

---

# Mermaid Diagram: Data Flow from OS Input to Persisted Frames

```mermaid
flowchart LR
    OSInput["OS Input Events\n(Mouse, Keyboard, Clipboard)"]
    UiRecorder["UiRecorder\n`ui_recorder.rs`"]
    TriggerSender["TriggerSender\nbroadcast channel"]
    MonitorTask["Monitor Recording Task\n(per-monitor)"]
    PairedCapture["paired_capture()\n`screencast + A11y walk`"]
    SnapshotWriter["SnapshotWriter\n(pixel + JPEG write)"]
    PiiRemoval["remove_pii()\n(text redaction)"]
    Database["DatabaseManager\nSQLite write"]
    AccessibilityTree["Accessibility Tree\n(TreeWalkerPlatform)"]

    OSInput --> UiRecorder
    UiRecorder --> TriggerSender
    TriggerSender --> MonitorTask
    MonitorTask --> PairedCapture
    AccessibilityTree --> PairedCapture
    PairedCapture --> SnapshotWriter
    PairedCapture --> PiiRemoval
    PiiRemoval --> Database
    SnapshotWriter --> Database
```

Sources:  
[crates/screenpipe-engine/src/ui_recorder.rs:10-40]()  
[crates/screenpipe-engine/src/event_driven_capture.rs:20-45]()  
[crates/screenpipe-engine/src/vision_manager/manager.rs:111-142]()  
[crates/screenpipe-a11y/src/tree/mod.rs:75-120]()  
[crates/screenpipe-core/src/pii_removal.rs]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/e2e/mock-updates/packaged-update-restart.e2e.ts](apps/screenpipe-app-tauri/e2e/mock-updates/packaged-update-restart.e2e.ts)
- [apps/screenpipe-app-tauri/e2e/specs/capture-stall-stage-marker.spec.ts](apps/screenpipe-app-tauri/e2e/specs/capture-stall-stage-marker.spec.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/staged_update.rs](apps/screenpipe-app-tauri/src-tauri/src/staged_update.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/update_diagnostics.rs](apps/screenpipe-app-tauri/src-tauri/src/update_diagnostics.rs)
- [crates/screenpipe-audio/examples/coreaudio_tap_signal_probe.rs](crates/screenpipe-audio/examples/coreaudio_tap_signal_probe.rs)
- [crates/screenpipe-audio/examples/coreaudio_tap_stage_probe.rs](crates/screenpipe-audio/examples/coreaudio_tap_stage_probe.rs)
- [crates/screenpipe-audio/examples/meeting_input_probe.rs](crates/screenpipe-audio/examples/meeting_input_probe.rs)
- [crates/screenpipe-audio/examples/meeting_tap_probe.rs](crates/screenpipe-audio/examples/meeting_tap_probe.rs)
- [crates/screenpipe-audio/onnxruntime-win-x64-1.22.0.zip](crates/screenpipe-audio/onnxruntime-win-x64-1.22.0.zip)
- [crates/screenpipe-audio/src/audio_manager/builder.rs](crates/screenpipe-audio/src/audio_manager/builder.rs)
- [crates/screenpipe-audio/src/audio_manager/device_monitor.rs](crates/screenpipe-audio/src/audio_manager/device_monitor.rs)
- [crates/screenpipe-audio/src/audio_manager/manager.rs](crates/screenpipe-audio/src/audio_manager/manager.rs)
- [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs](crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs)
- [crates/screenpipe-audio/src/audio_manager/mod.rs](crates/screenpipe-audio/src/audio_manager/mod.rs)
- [crates/screenpipe-audio/src/audio_manager/piggyback_listeners.rs](crates/screenpipe-audio/src/audio_manager/piggyback_listeners.rs)
- [crates/screenpipe-audio/src/audio_manager/reconciliation.rs](crates/screenpipe-audio/src/audio_manager/reconciliation.rs)
- [crates/screenpipe-audio/src/audio_manager/windows_output_follow.rs](crates/screenpipe-audio/src/audio_manager/windows_output_follow.rs)
- [crates/screenpipe-audio/src/core/device.rs](crates/screenpipe-audio/src/core/device.rs)
- [crates/screenpipe-audio/src/core/meeting_audio/macos.rs](crates/screenpipe-audio/src/core/meeting_audio/macos.rs)
- [crates/screenpipe-audio/src/core/meeting_audio/mod.rs](crates/screenpipe-audio/src/core/meeting_audio/mod.rs)
- [crates/screenpipe-audio/src/core/meeting_audio/null.rs](crates/screenpipe-audio/src/core/meeting_audio/null.rs)
- [crates/screenpipe-audio/src/core/meeting_audio/windows.rs](crates/screenpipe-audio/src/core/meeting_audio/windows.rs)
- [crates/screenpipe-audio/src/core/mod.rs](crates/screenpipe-audio/src/core/mod.rs)
- [crates/screenpipe-audio/src/core/process_tap/counters.rs](crates/screenpipe-audio/src/core/process_tap/counters.rs)
- [crates/screenpipe-audio/src/core/process_tap/macos.rs](crates/screenpipe-audio/src/core/process_tap/macos.rs)
- [crates/screenpipe-audio/src/core/process_tap/mod.rs](crates/screenpipe-audio/src/core/process_tap/mod.rs)
- [crates/screenpipe-audio/src/core/process_tap/windows.rs](crates/screenpipe-audio/src/core/process_tap/windows.rs)
- [crates/screenpipe-audio/src/core/run_record_and_transcribe.rs](crates/screenpipe-audio/src/core/run_record_and_transcribe.rs)
- [crates/screenpipe-audio/src/core/stream.rs](crates/screenpipe-audio/src/core/stream.rs)
- [crates/screenpipe-audio/src/device/device_manager.rs](crates/screenpipe-audio/src/device/device_manager.rs)
- [crates/screenpipe-audio/src/metrics.rs](crates/screenpipe-audio/src/metrics.rs)
- [crates/screenpipe-audio/src/models/download.rs](crates/screenpipe-audio/src/models/download.rs)
- [crates/screenpipe-audio/src/models/mod.rs](crates/screenpipe-audio/src/models/mod.rs)
- [crates/screenpipe-audio/src/segmentation/segmentation_manager.rs](crates/screenpipe-audio/src/segmentation/segmentation_manager.rs)
- [crates/screenpipe-audio/src/speaker/embedding.rs](crates/screenpipe-audio/src/speaker/embedding.rs)
- [crates/screenpipe-audio/src/speaker/embedding_manager.rs](crates/screenpipe-audio/src/speaker/embedding_manager.rs)
- [crates/screenpipe-audio/src/speaker/mod.rs](crates/screenpipe-audio/src/speaker/mod.rs)
- [crates/screenpipe-audio/src/speaker/models.rs](crates/screenpipe-audio/src/speaker/models.rs)
- [crates/screenpipe-audio/src/speaker/segment.rs](crates/screenpipe-audio/src/speaker/segment.rs)
- [crates/screenpipe-audio/src/transcription/deepgram/batch.rs](crates/screenpipe-audio/src/transcription/deepgram/batch.rs)
- [crates/screenpipe-audio/src/transcription/engine.rs](crates/screenpipe-audio/src/transcription/engine.rs)
- [crates/screenpipe-audio/src/transcription/handle_new_transcript.rs](crates/screenpipe-audio/src/transcription/handle_new_transcript.rs)
- [crates/screenpipe-audio/src/transcription/openai_compatible/batch.rs](crates/screenpipe-audio/src/transcription/openai_compatible/batch.rs)
- [crates/screenpipe-audio/src/transcription/stt.rs](crates/screenpipe-audio/src/transcription/stt.rs)
- [crates/screenpipe-audio/src/transcription/transcription_result.rs](crates/screenpipe-audio/src/transcription/transcription_result.rs)
- [crates/screenpipe-audio/src/transcription/whisper/batch.rs](crates/screenpipe-audio/src/transcription/whisper/batch.rs)
- [crates/screenpipe-audio/src/utils/mod.rs](crates/screenpipe-audio/src/utils/mod.rs)
- [crates/screenpipe-audio/src/utils/ort_watchdog.rs](crates/screenpipe-audio/src/utils/ort_watchdog.rs)
- [crates/screenpipe-audio/src/vad/silero.rs](crates/screenpipe-audio/src/vad/silero.rs)
- [crates/screenpipe-audio/tests/audio_pipeline_benchmark/smart_mode_benchmark.rs](crates/screenpipe-audio/tests/audio_pipeline_benchmark/smart_mode_benchmark.rs)
- [crates/screenpipe-audio/tests/continuous_recall_stress_test.rs](crates/screenpipe-audio/tests/continuous_recall_stress_test.rs)
- [crates/screenpipe-audio/tests/continuous_recall_test.rs](crates/screenpipe-audio/tests/continuous_recall_test.rs)
- [crates/screenpipe-audio/tests/fixtures/continuous-recall-checklist.txt](crates/screenpipe-audio/tests/fixtures/continuous-recall-checklist.txt)
- [crates/screenpipe-audio/tests/fixtures/continuous-recall-evals.md](crates/screenpipe-audio/tests/fixtures/continuous-recall-evals.md)
- [crates/screenpipe-core/src/connections/mod.rs](crates/screenpipe-core/src/connections/mod.rs)
- [crates/screenpipe-core/src/connections/sync.rs](crates/screenpipe-core/src/connections/sync.rs)
- [crates/screenpipe-core/src/health_diagnostics.rs](crates/screenpipe-core/src/health_diagnostics.rs)
- [crates/screenpipe-core/src/pipes/preset_fallback.rs](crates/screenpipe-core/src/pipes/preset_fallback.rs)
- [crates/screenpipe-db/src/db/audio.rs](crates/screenpipe-db/src/db/audio.rs)
- [crates/screenpipe-db/tests/audio_duplicate_test.rs](crates/screenpipe-db/tests/audio_duplicate_test.rs)
- [crates/screenpipe-db/tests/continuous_audio_recall_test.rs](crates/screenpipe-db/tests/continuous_audio_recall_test.rs)
- [crates/screenpipe-engine/src/routes/health.rs](crates/screenpipe-engine/src/routes/health.rs)
- [crates/screenpipe-screen/src/metrics.rs](crates/screenpipe-screen/src/metrics.rs)

</details>



## Purpose and Scope

This document describes Screenpipe's audio processing system — responsible for capturing audio from input and output devices, performing voice activity detection (VAD), identifying speakers, transcribing audio with various backends (Whisper, Deepgram, OpenAI-compatible, Parakeet, Qwen3-ASR), deduplicating and persisting transcripts, and managing CoreAudio process taps on macOS.

The system supports two primary audio capture modes:
- **Realtime mode:** Immediate transcription as audio arrives.
- **Batch (Reconciliation) mode:** Buffered audio chunks are transcribed in batches for improved quality and efficiency.

Audio capture runs continuously with resilience to device disconnects, transient silence, and multi-device scenarios, including specialized meeting audio capture taps and smart recording piggyback sweeps.

Sources: [crates/screenpipe-audio/src/audio_manager/manager.rs:1-104](), [crates/screenpipe-audio/src/core/run_record_and_transcribe.rs:109-122]()

## System Architecture Overview

The `AudioManager` is the central orchestrator for audio capture, VAD, transcription, and persistence. It manages device lifecycle via `DeviceManager`, handles audio input from multiple sources including the CoreAudio process tap on macOS, and runs transcription engines in parallel.

### Audio Processing Pipeline

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        VOICE["HumanSpeech&Audio"]
    end

    subgraph "CodeEntitySpace"
        INPUT["InputDevices<br/>(Microphone)"]
        OUTPUT["OutputDevices<br/>(Speakers/SCK)"]
        TAP["CoreAudioProcessTap<br/>(macos.rs)"]
        DM["DeviceManager<br/>(device_manager.rs)"]
        MON["DeviceMonitor<br/>(device_monitor.rs)"]
        RECV["recording_receiver<br/>(crossbeam::channel)"]
        AUDIO_HANDLER["AudioManager<br/>(manager.rs)"]
        VAD["VadEngine<br/>(silero.rs/webrtc.rs)"]
        SEG["SegmentationManager<br/>(segmentation_manager.rs)"]
        STT["TranscriptionEngine<br/>(engine.rs)"]
        TRANS_HANDLER["Reconciliation<br/>(reconciliation.rs)"]
        DB["DatabaseManager<br/>(audio_transcriptions)"]
    end

    VOICE --> INPUT
    VOICE --> OUTPUT
    VOICE --> TAP
    INPUT --> DM
    OUTPUT --> DM
    TAP --> DM
    MON --> DM
    DM -->|run_record_and_transcribe| RECV
    RECV --> AUDIO_HANDLER
    AUDIO_HANDLER --> VAD
    VAD --> SEG
    SEG --> STT
    STT --> TRANS_HANDLER
    TRANS_HANDLER --> DB
```

This diagram maps natural language system concepts to code entities (`AudioManager`, `DeviceManager`, `VadEngine`, `SegmentationManager`, `TranscriptionEngine`, `DatabaseManager`).

Sources: [crates/screenpipe-audio/src/audio_manager/manager.rs:130-175](), [crates/screenpipe-audio/src/core/stream.rs:76-90, 140-178]()

## AudioManager

The `AudioManager` struct coordinates audio capture and processing end-to-end:
- **Device Manager:** Tracks enabled devices and manages start/stop of recording streams via `DeviceManager` [crates/screenpipe-audio/src/audio_manager/manager.rs:45-65]().
- **Processing Engines:**
  - `VadEngine` for voice/silence detection [crates/screenpipe-audio/src/audio_manager/manager.rs:63-63]().
  - `SegmentationManager` for speech segmentation and speaker embedding [crates/screenpipe-audio/src/audio_manager/manager.rs:55-55]().
  - `TranscriptionEngine` abstracting Whisper, cloud APIs, and alternate engines [crates/screenpipe-audio/src/transcription/engine.rs:156-194]().
- **Communication Channels:** Uses channels for decoupling audio reception, VAD, and transcription persistence.
- **Meeting Detection & Piggybacking:** Integrates meeting-aware audio tap and audio stream suspension/resumption during meetings via `MeetingDetector` and `MeetingAudioTap` [crates/screenpipe-audio/src/audio_manager/manager.rs:52-53]().

### Core Handlers

The audio manager spawns background async tasks for handling real-time streams, transcription queues, and batch reconciliation sweeps.

Sources: [crates/screenpipe-audio/src/audio_manager/manager.rs:168-200]()

## Audio Capture Pipeline

### Recording Tasks

Each audio device is captured by an independent Tokio task spawned by `run_record_and_transcribe()` [crates/screenpipe-audio/src/core/run_record_and_transcribe.rs:109-122]():
- Uses `cpal` for device audio streaming except on macOS where CoreAudio or process taps are utilized [crates/screenpipe-audio/src/core/stream.rs:141-178]().
- Streams chunks of audio to channels.
- Enforces sanity checks and stream health monitoring with timeout watchdogs.

### Stream Reliability and Recovery

To improve robustness, Screenpipe implements:
- **Receive Timeout:** If a device stream produces no audio for `AUDIO_RECEIVE_TIMEOUT_SECS` (8 seconds), it is considered dead and triggers restart [crates/screenpipe-audio/src/core/run_record_and_transcribe.rs:28-50]().
- **VPIO-Specific Recovery:** On macOS, audio receive timeout errors identified as VPIO-related invoke fast recovery logic [crates/screenpipe-audio/src/audio_manager/manager.rs:26-39]().
- **Backoff Mechanics:** `DeviceRecoveryBackoff` enforces exponential backoff with transient and permanent failure ceilings [crates/screenpipe-audio/src/audio_manager/device_monitor.rs:176-199]().

Sources: [crates/screenpipe-audio/src/core/run_record_and_transcribe.rs:28-70](), [crates/screenpipe-audio/src/audio_manager/device_monitor.rs:176-199]()

### CoreAudio Process Tap (macOS)

For macOS 14.4+ environments, Screenpipe uses the **CoreAudio Process Tap** API to capture system audio reliably without relying on ScreenCaptureKit display enumeration [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-72]().
- **Availability:** Confirmed by `is_process_tap_available()` checking macOS version >= 14.4 [crates/screenpipe-audio/src/core/process_tap/macos.rs:50-72]().
- **Implementation:** Uses `AudioHardwareCreateProcessTap` via `cidre` bindings to tap system audio per-process.
- **Exclusions:** Supports dynamic updates of per-app exclusions via JSON config files [crates/screenpipe-audio/src/core/process_tap/macos.rs:103-145]().

Sources: [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-145](), [crates/screenpipe-audio/src/core/stream.rs:141-161]()

## Transcription Engines

The system supports a unified `TranscriptionEngine` abstraction encompassing local and cloud-based transcription backends [crates/screenpipe-audio/src/transcription/engine.rs:156-194]():

| Engine | Backend | Notes |
|---|---|---|
| **Whisper** | `whisper-rs` | Local, GPU-accelerated or CPU fallback with model caching [crates/screenpipe-audio/src/transcription/engine.rs:51-94](). |
| **Qwen3-ASR** | `audiopipe` | Lightweight ASR via trait objects, feature-gated [crates/screenpipe-audio/src/transcription/stt.rs:36-54](). |
| **Parakeet** | `audiopipe` + Metal | Optimized for Apple Silicon with MLX Metal memory management [crates/screenpipe-audio/src/transcription/engine.rs:95-145](). |
| **Deepgram** | Cloud API | Paid API with speaker diarization support and silence RMS filters [crates/screenpipe-audio/src/transcription/stt.rs:162-182](). |
| **OpenAI-Compatible** | API Server | Custom endpoints, API keys, raw WAV or MP3 audio [crates/screenpipe-audio/src/transcription/stt.rs:67-110](). |
| **Disabled** | None | Bypasses transcription [crates/screenpipe-audio/src/transcription/engine.rs:193-193](). |

### MLX Metal Memory Management (Apple Silicon)

When using Parakeet with Metal acceleration, `mlx_memory` caps the MLX buffer cache (`mlx_set_cache_limit`) to prevent unbounded GPU memory growth during long sessions [crates/screenpipe-audio/src/transcription/engine.rs:95-146]().

Sources: [crates/screenpipe-audio/src/transcription/engine.rs:51-194](), [crates/screenpipe-audio/src/transcription/stt.rs:36-182]()

## Batch Reconciliation

In batch mode, Screenpipe defers immediate transcription for non-urgent audio chunks, running a background reconciliation sweep (`ReconciliationSweep`) to transcribe them in efficient batches [crates/screenpipe-audio/src/audio_manager/reconciliation.rs:20-46]().
- **Batch Sizing:** `max_batch_duration_secs()` bounds requests per engine (e.g., Deepgram capped at 480s, Whisper/Qwen at 600s) [crates/screenpipe-audio/src/audio_manager/reconciliation.rs:143-147]().
- **Concurrency Control:** Guarded by `RECONCILIATION_RUNNING` atomic boolean to prevent CPU starvation [crates/screenpipe-audio/src/audio_manager/reconciliation.rs:20-23]().
- **Durable Markers:** Unsaved chunks and transcripts are serialized to disk as `PendingChunk` and `PendingTranscription` JSON markers for robust recovery [crates/screenpipe-audio/src/audio_manager/reconciliation.rs:59-109]().

Sources: [crates/screenpipe-audio/src/audio_manager/reconciliation.rs:20-147]()

## Diarization and Speaker Identification

Screenpipe performs speaker diarization using embedding-based clustering and speaker ID assignment [crates/screenpipe-audio/src/speaker/mod.rs]().

### Speaker Diarization Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        VOICE["AcousticVoiceStream"]
    end

    subgraph "CodeEntitySpace"
        SEG["SegmentationManager<br/>(segmentation_manager.rs)"]
        EXTRACT["EmbeddingExtractor<br/>(embedding.rs)"]
        EMB_MGR["EmbeddingManager<br/>(embedding_manager.rs)"]
        DB["DatabaseManager<br/>(audio_transcriptions)"]
    end

    VOICE --> SEG
    SEG --> EXTRACT
    EXTRACT --> EMB_MGR
    EMB_MGR -->|get_or_create_speaker_from_embedding| DB
```

- `SegmentationManager` segments speech streams into discrete `SpeechSegment` items [crates/screenpipe-audio/src/speaker/segment.rs]().
- `EmbeddingExtractor` extracts speaker vectors which are resolved to unique identifiers via `get_or_create_speaker_from_embedding()` [crates/screenpipe-audio/src/transcription/mod.rs]().
- Results are persisted to `audio_transcriptions` and diarization tables [crates/screenpipe-db/src/db/audio.rs]().

### Meeting-Aware Piggyback Audio Capture

Meeting detection triggers a specialized piggyback sweep (`meeting_piggyback.rs`) during active meetings:
- Captures meeting app audio via process taps and follows active microphone devices [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:4-58]().
- Uses `MicFollow` state machines to adopt and track meeting mics while avoiding device re-opening flapping [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:19-58]().

Sources: [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:4-113](), [crates/screenpipe-audio/src/speaker/segment.rs]()

---

# Page: Storage & Database

# Storage & Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/settings/__tests__/compact-markdown.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/compact-markdown.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/retention-settings.tsx](apps/screenpipe-app-tauri/components/settings/retention-settings.tsx)
- [apps/screenpipe-app-tauri/src-tauri/src/sync.rs](apps/screenpipe-app-tauri/src-tauri/src/sync.rs)
- [crates/screenpipe-audio-eval/evals/README.md](crates/screenpipe-audio-eval/evals/README.md)
- [crates/screenpipe-audio-eval/src/bin/pipeline_replay.rs](crates/screenpipe-audio-eval/src/bin/pipeline_replay.rs)
- [crates/screenpipe-db/benches/search_accuracy.rs](crates/screenpipe-db/benches/search_accuracy.rs)
- [crates/screenpipe-db/src/db/maintenance.rs](crates/screenpipe-db/src/db/maintenance.rs)
- [crates/screenpipe-db/src/db/meetings.rs](crates/screenpipe-db/src/db/meetings.rs)
- [crates/screenpipe-db/src/db/mod.rs](crates/screenpipe-db/src/db/mod.rs)
- [crates/screenpipe-db/src/db/speakers.rs](crates/screenpipe-db/src/db/speakers.rs)
- [crates/screenpipe-db/src/failpoint_vfs.rs](crates/screenpipe-db/src/failpoint_vfs.rs)
- [crates/screenpipe-db/src/lib.rs](crates/screenpipe-db/src/lib.rs)
- [crates/screenpipe-db/src/migrations/20260415000000_frames_fts_external_content.sql](crates/screenpipe-db/src/migrations/20260415000000_frames_fts_external_content.sql)
- [crates/screenpipe-db/src/migrations/20260603120000_meeting_transcript_speaker_id.sql](crates/screenpipe-db/src/migrations/20260603120000_meeting_transcript_speaker_id.sql)
- [crates/screenpipe-db/src/migrations/20260702000000_add_frames_snapshot_pending_index.sql](crates/screenpipe-db/src/migrations/20260702000000_add_frames_snapshot_pending_index.sql)
- [crates/screenpipe-db/src/text_normalizer.rs](crates/screenpipe-db/src/text_normalizer.rs)
- [crates/screenpipe-db/src/write_queue.rs](crates/screenpipe-db/src/write_queue.rs)
- [crates/screenpipe-db/tests/db.rs](crates/screenpipe-db/tests/db.rs)
- [crates/screenpipe-db/tests/fts_contention_test.rs](crates/screenpipe-db/tests/fts_contention_test.rs)
- [crates/screenpipe-db/tests/fts_dots_test.rs](crates/screenpipe-db/tests/fts_dots_test.rs)
- [crates/screenpipe-db/tests/heavy_read_test.rs](crates/screenpipe-db/tests/heavy_read_test.rs)
- [crates/screenpipe-db/tests/keyword_search_accessibility_test.rs](crates/screenpipe-db/tests/keyword_search_accessibility_test.rs)
- [crates/screenpipe-db/tests/keyword_search_order_test.rs](crates/screenpipe-db/tests/keyword_search_order_test.rs)
- [crates/screenpipe-db/tests/live_coverage_marker_test.rs](crates/screenpipe-db/tests/live_coverage_marker_test.rs)
- [crates/screenpipe-db/tests/meeting_transcript_dedup_test.rs](crates/screenpipe-db/tests/meeting_transcript_dedup_test.rs)
- [crates/screenpipe-db/tests/query_plan_test.rs](crates/screenpipe-db/tests/query_plan_test.rs)
- [crates/screenpipe-db/tests/search_ocr_snapshot_test.rs](crates/screenpipe-db/tests/search_ocr_snapshot_test.rs)
- [crates/screenpipe-db/tests/speaker_delete_test.rs](crates/screenpipe-db/tests/speaker_delete_test.rs)
- [crates/screenpipe-db/tests/speaker_identity_eval.rs](crates/screenpipe-db/tests/speaker_identity_eval.rs)
- [crates/screenpipe-db/tests/speaker_reassignment_test.rs](crates/screenpipe-db/tests/speaker_reassignment_test.rs)
- [crates/screenpipe-db/tests/tag_filter_bench.rs](crates/screenpipe-db/tests/tag_filter_bench.rs)
- [crates/screenpipe-db/tests/timeline_live_meeting_test.rs](crates/screenpipe-db/tests/timeline_live_meeting_test.rs)
- [crates/screenpipe-db/tests/timeline_performance_test.rs](crates/screenpipe-db/tests/timeline_performance_test.rs)
- [crates/screenpipe-db/tests/untranscribed_chunks_test.rs](crates/screenpipe-db/tests/untranscribed_chunks_test.rs)
- [crates/screenpipe-engine/src/archive.rs](crates/screenpipe-engine/src/archive.rs)
- [crates/screenpipe-engine/src/cli/backup.rs](crates/screenpipe-engine/src/cli/backup.rs)
- [crates/screenpipe-engine/src/cli/store_file.rs](crates/screenpipe-engine/src/cli/store_file.rs)
- [crates/screenpipe-engine/src/retention.rs](crates/screenpipe-engine/src/retention.rs)
- [crates/screenpipe-engine/src/routes/data.rs](crates/screenpipe-engine/src/routes/data.rs)
- [crates/screenpipe-engine/src/routes/speakers.rs](crates/screenpipe-engine/src/routes/speakers.rs)
- [crates/screenpipe-engine/src/sync_api.rs](crates/screenpipe-engine/src/sync_api.rs)
- [crates/screenpipe-engine/src/sync_provider.rs](crates/screenpipe-engine/src/sync_provider.rs)
- [crates/screenpipe-engine/tests/fixtures/retention-failure-diagnostic.txt](crates/screenpipe-engine/tests/fixtures/retention-failure-diagnostic.txt)

</details>



Screenpipe leverages SQLite as its core local storage engine, using Full-Text Search 5 (FTS5) and Write-Ahead Logging (WAL) mode to achieve efficient, concurrent access with robust ACID guarantees. The database forms the backbone of all captured data: screen frames, OCR, audio transcriptions, UI events, and related metadata. Media files — video chunks, audio blobs, and snapshots — reside on the filesystem and are linked through the database schema [crates/screenpipe-db/src/lib.rs:5-8]().

As a parent page, this section introduces the high-level architecture of Screenpipe's storage and database layer. For advanced hybrid storage, Parquet payload archives, and storage reclamation, see [Hybrid Storage & Migration](#2.4.1). For FTS5 internals, query plans, and semantic embeddings via `screenpipe-semantic`, see [Search & Semantic Indexing](#2.4.2).

---

## Database Configuration

The main database engine is a SQLite instance configured for a high-throughput, multi-threaded environment optimized for read/write concurrency and crash resilience:

| Pragma               | Value    | Purpose                                                                           |
|----------------------|----------|-----------------------------------------------------------------------------------|
| `journal_mode`        | `WAL`    | Allows concurrent readers with a single writer; essential for real-time capture. |
| `synchronous`         | `NORMAL` | Trades fsync overhead for good durability in WAL mode.                           |
| `cache_size`          | varies*  | Negative value sets page cache in KiB. Hardware-tier tuned (8MB/32MB/64MB).       |
| `mmap_size`           | 0        | Memory-mapped I/O is **disabled** to avoid corruption from stray native writes.  |
| `wal_autocheckpoint`  | 0        | SQLite’s auto-checkpoint is disabled to avoid contention; manual maintenance used.|

\* Cache size and pool sizing are device-tier dependent as determined by hardware detection (RAM and CPU cores), separating read-only queries from a dedicated write pool coordinated by the single-writer protocol. Memory-mapped I/O is disabled (`mmap_size=0`) due to prior corruption incidents caused by unsafe native code writing directly to SQLite pages.

Sources: [crates/screenpipe-db/src/lib.rs:16-29](), [crates/screenpipe-db/src/db/maintenance.rs:40-49]()

---

## Schema Overview

Screenpipe’s database schema centers around capturing rich, timestamped screen and audio content, with FTS5-powered text search and organized metadata.

```mermaid
erDiagram
    "video_chunks" ||--o{ "frames" : "contains"
    "frames" ||--o{ "ocr_text" : "has"
    "frames" ||--o{ "elements" : "contains"
    "frames" ||--o{ "ui_events" : "correlates"
    "audio_chunks" ||--o{ "audio_transcriptions" : "has"
    "audio_transcriptions" }o--|| "speakers" : "spoken_by"
    "frames" ||--o{ "tags" : "has"
    "audio_transcriptions" ||--o{ "tags" : "has"

    "DatabaseManager" {
        int id PK
        datetime timestamp
        string device_name
        string app_name
        string window_name
        text full_text
    }
    
    "ocr_text" {
        int frame_id FK
        text text
        jsonb text_json
    }
    
    "audio_transcriptions" {
        int id PK
        int audio_chunk_id FK
        text transcription
        int speaker_id FK
    }
    
    "speakers" {
        int id PK
        string name
    }
```

- **`frames`**: Core table capturing each sampled frame from the screen, recording metadata such as timestamp, device, active application/window names, and full-text searchable extracted text [crates/screenpipe-db/tests/db.rs:40-97]().
- **`audio_transcriptions`**: Segmented audio transcriptions annotated with speaker IDs and timestamps, supporting multi-speaker diarization and live meeting transcripts [crates/screenpipe-db/tests/timeline_live_meeting_test.rs:131-151]().
- **`speakers`**: Maintains speaker profiles and metadata to associate audio segments across time [crates/screenpipe-db/src/lib.rs:48-57]().

Sources: [crates/screenpipe-db/src/lib.rs:5-15](), [crates/screenpipe-db/tests/db.rs:40-97]()

---

## Write Coalescing Queue

SQLite is optimized for serialized writes, so Screenpipe employs a **write coalescing queue** (`write_queue.rs`) to batch concurrent database mutations and minimize lock contention.

```mermaid
graph TD
    subgraph "Capturing & Workers"
        VC["Vision & Audio Capture"]
    end

    subgraph "Write Queue System"
        MQ["mpsc::channel (cap: 4096)"]
        DL["write_queue::DrainLoop"]
        BATCH["Batch Buffer (Max 500 ops)"]
    end

    VC -->|"send WriteOp"| MQ
    MQ --> |"collect ops"| BATCH
    BATCH --> |"BEGIN IMMEDIATE"| DB["SQLite Write Transaction"]
    DB --> |"COMMIT"| BATCH
    BATCH --> |"Send results (oneshot)"| VC
```

- **Batching**: Collects up to 500 pending write operations (`MAX_BATCH_SIZE`) before starting a single `BEGIN IMMEDIATE` transaction [crates/screenpipe-db/src/write_queue.rs:30-33]().
- **Semaphore Lock**: Acquires the SQLite write semaphore once per batch, reducing per-write overhead from ~5ms to ~5ms amortized over the entire batch [crates/screenpipe-db/src/write_queue.rs:11-19]().
- **Sleep/Wake & Wedge Recovery**: Hooks `request_write_pause()` and `request_write_resume()` temporarily suspend writes during OS sleep or maintenance, while continuous failure tracking detects disk wedges and triggers engine restarts [crates/screenpipe-db/src/write_queue.rs:38-120]().

Sources: [crates/screenpipe-db/src/write_queue.rs:1-137]()

---

## Transaction Management & Maintenance

To address SQLite WAL contention and deadlock conditions, Screenpipe wraps write transactions and database maintenance routines carefully:

- **`ImmediateTx`**: Acquires an owned semaphore permit to serialize writers and issues `BEGIN IMMEDIATE` up front to avoid `SQLITE_BUSY_SNAPSHOT` errors [crates/screenpipe-db/src/db.rs:125-134]().
- **WAL Checkpoints**: Routine background WAL checkpoints (`PRAGMA wal_checkpoint(PASSIVE)`) copy available frames without blocking concurrent readers [crates/screenpipe-db/src/db/maintenance.rs:40-49]().

Sources: [crates/screenpipe-db/src/db/maintenance.rs:1-60](), [crates/screenpipe-db/src/db.rs:125-134]()

---

## Retention, Archiving & Cloud Sync

Screenpipe manages storage size, privacy compliance, and multi-device capabilities through local retention, archiving, and cloud sync providers.

- **Local Retention**: Automatically deletes old data based on user configuration (`retention_days`), supporting `Media`, `Lean`, and `All` modes to reclaim disk space or database table bloat [crates/screenpipe-engine/src/retention.rs:56-90]().
- **Cloud Sync Provider**: Connects local storage to cloud backends, encrypting payloads (`SyncChunk`) client-side and syncing across devices via Tauri commands [apps/screenpipe-app-tauri/src-tauri/src/sync.rs:1-150]().

For deeper details on hybrid storage, parquet payload archives, sealing, and reclamation, see [Hybrid Storage & Migration](#2.4.1).

Sources: [crates/screenpipe-engine/src/retention.rs:56-100](), [apps/screenpipe-app-tauri/src-tauri/src/sync.rs:1-150]()

---

## Search & Semantic Indexing Overview

Keyword search uses SQLite's **FTS5** extension with custom query normalizers and text sanitizers (`text_normalizer.rs`). Semantic recall is powered by the `screenpipe-semantic` crate, which maintains embedding vectors and memory projections.

For full technical details on FTS5 internals, tokenization, text normalization, and semantic vector tables, see [Search & Semantic Indexing](#2.4.2).

Sources: [crates/screenpipe-db/src/lib.rs:30-43]()

---

## Natural Language to Code Mapping

```mermaid
flowchart TD
    A["Storage & Database Subsystem"] --> B["`DatabaseManager` (crates/screenpipe-db/src/db.rs)"]
    A --> C["Write Coalescing Queue (crates/screenpipe-db/src/write_queue.rs)"]
    A --> D["Maintenance & Checkpoints (crates/screenpipe-db/src/db/maintenance.rs)"]
    A --> E["Local Retention (crates/screenpipe-engine/src/retention.rs)"]
    A --> F["Cloud Sync Commands (apps/screenpipe-app-tauri/src-tauri/src/sync.rs)"]
```

Sources: [crates/screenpipe-db/src/lib.rs:1-86](), [crates/screenpipe-db/src/write_queue.rs:1-50]()

---

### Child Pages

- [Hybrid Storage & Migration](#2.4.1)
- [Search & Semantic Indexing](#2.4.2)

Sources: [crates/screenpipe-db/src/lib.rs:1-86]()

---

# Page: Hybrid Storage & Migration

# Hybrid Storage & Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/settings/__tests__/retention-settings.compaction.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/retention-settings.compaction.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/retention-settings.free-plan.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/retention-settings.free-plan.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/storage-migration-card.test.tsx](apps/screenpipe-app-tauri/components/settings/storage-migration-card.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/storage-migration-card.tsx](apps/screenpipe-app-tauri/components/settings/storage-migration-card.tsx)
- [apps/screenpipe-app-tauri/components/storage-migration-gate.test.tsx](apps/screenpipe-app-tauri/components/storage-migration-gate.test.tsx)
- [apps/screenpipe-app-tauri/components/storage-migration-gate.tsx](apps/screenpipe-app-tauri/components/storage-migration-gate.tsx)
- [apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx](apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx)
- [apps/screenpipe-app-tauri/components/storage-migration-prompt.tsx](apps/screenpipe-app-tauri/components/storage-migration-prompt.tsx)
- [apps/screenpipe-app-tauri/src-tauri/src/feedback_upload.rs](apps/screenpipe-app-tauri/src-tauri/src/feedback_upload.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs](apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs)
- [crates/screenpipe-db/Cargo.toml](crates/screenpipe-db/Cargo.toml)
- [crates/screenpipe-db/src/db/setup.rs](crates/screenpipe-db/src/db/setup.rs)
- [crates/screenpipe-db/src/storage/bulk/cache.rs](crates/screenpipe-db/src/storage/bulk/cache.rs)
- [crates/screenpipe-db/src/storage/bulk/elements.rs](crates/screenpipe-db/src/storage/bulk/elements.rs)
- [crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs](crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs)
- [crates/screenpipe-db/src/storage/bulk/elements/retention.rs](crates/screenpipe-db/src/storage/bulk/elements/retention.rs)
- [crates/screenpipe-db/src/storage/bulk/lifecycle.rs](crates/screenpipe-db/src/storage/bulk/lifecycle.rs)
- [crates/screenpipe-db/src/storage/bulk/mod.rs](crates/screenpipe-db/src/storage/bulk/mod.rs)
- [crates/screenpipe-db/src/storage/bulk/schema.rs](crates/screenpipe-db/src/storage/bulk/schema.rs)
- [crates/screenpipe-db/src/storage/bulk/tests.rs](crates/screenpipe-db/src/storage/bulk/tests.rs)
- [crates/screenpipe-db/src/storage/diagnostics.rs](crates/screenpipe-db/src/storage/diagnostics.rs)
- [crates/screenpipe-db/src/storage/faults.rs](crates/screenpipe-db/src/storage/faults.rs)
- [crates/screenpipe-db/src/storage/import.rs](crates/screenpipe-db/src/storage/import.rs)
- [crates/screenpipe-db/src/storage/in_place.rs](crates/screenpipe-db/src/storage/in_place.rs)
- [crates/screenpipe-db/src/storage/lifecycle.rs](crates/screenpipe-db/src/storage/lifecycle.rs)
- [crates/screenpipe-db/src/storage/mod.rs](crates/screenpipe-db/src/storage/mod.rs)
- [crates/screenpipe-db/src/storage/reclaim.rs](crates/screenpipe-db/src/storage/reclaim.rs)
- [crates/screenpipe-db/src/storage/schema.rs](crates/screenpipe-db/src/storage/schema.rs)
- [crates/screenpipe-db/src/storage/sealing.rs](crates/screenpipe-db/src/storage/sealing.rs)
- [crates/screenpipe-db/tests/hybrid_storage.rs](crates/screenpipe-db/tests/hybrid_storage.rs)
- [crates/screenpipe-db/tests/in_place_migration.rs](crates/screenpipe-db/tests/in_place_migration.rs)
- [crates/screenpipe-db/tests/migration_source_recovery.rs](crates/screenpipe-db/tests/migration_source_recovery.rs)
- [crates/screenpipe-engine/tests/fixtures/retention-bulk-failure-diagnostic.txt](crates/screenpipe-engine/tests/fixtures/retention-bulk-failure-diagnostic.txt)

</details>



## Purpose and Scope

Screenpipe employs a hybrid storage architecture that blends on-disk compact Parquet payload archive files with relational SQLite metadata and indexes `[crates/screenpipe-db/src/storage/mod.rs:5-7]`. This hybrid approach enables advanced storage compaction, archival, and efficient search while maintaining seamless real-time recording capabilities. This page covers the implementation mechanics of this hybrid storage, migration workflows including resumable in-place conversions, error handling, migration progress tracking, and the interactive user interface components managing migration states.

---

## 1. HybridStorage: Architecture and Role

`HybridStorage` is the core abstraction defined in `crates/screenpipe-db/src/storage/mod.rs` that manages a dual storage model combining:

- **SQLite DB**: Handles indexing, relational metadata, and search using WAL mode and FTS5 extensions `[crates/screenpipe-db/src/storage/mod.rs:198-206]`.
- **Parquet Payload Archives**: Store large payload data compactly in columnar Parquet files external to SQLite for scalable storage `[crates/screenpipe-db/src/storage/mod.rs:5-7]`.

`HybridStorage` interacts with these layers to read, write, seal, and reclaim storage efficiently.

### Key Components and Data Flow

- **Payload Directory Structure**: Archives are organized under the storage root within designated payload paths, e.g., `bulk-v1/elements/` `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:122]`.
- **Sealing Process**: Records are collected from SQLite `*_rows` staging tables, encoded into Parquet archives, and metadata within SQLite is updated to mark these records as archived `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95]`.
- **Reclamation**: Old, unused payload files are identified and safely deleted to reclaim disk space `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.
- **In-place SQLite Conversion**: An offline exclusive SQLite connection runs a conversion process to progressively embed these archives’ data into SQLite/indexes without data loss or service interruption `[crates/screenpipe-db/src/storage/in_place.rs:51-68]`.
- **Migration Journaling/Diagnostics**: Progress, errors, and migration steps are durably logged in JSON and error files to facilitate retries and diagnostics `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:18-42]`.

```mermaid
flowchart TB
  subgraph StorageRoot["Storage Root on Disk"]
    SQL_DB[/"SQLite DB (WAL, FTS5)"/]
    Payload_Archives[/"Parquet Payload Archives"/]
    Error_Log["migration-error.txt"]
    Journal["storage-migration.json"]
  end

  User["User Recording & Queries"] --> SQL_DB
  SQL_DB -->|"seal_after / seal"| Payload_Archives
  SQL_DB -->|Track archived record refs| SQL_DB
  Payload_Archives -->|Reclaimer| Disk["Disk space reclaimed"]
  Migration["in_place::convert"] --> SQL_DB
  Migration --> Payload_Archives
  Migration --> Error_Log
  Migration --> Journal
```

Sources:  
- `crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95`  
- `crates/screenpipe-db/src/storage/in_place.rs:1-154`  
- `apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:1-195`  

---

## 2. Sealing: Creating Parquet Payload Archives

Sealing is the process that converts staged live records from SQLite into compacted Parquet archive files on disk `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95]`.

### How Sealing Works

1. **Identify Sealable Records**: Query `_bulk_element_rows` for records flagged as not deleted and ready for sealing `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:76-81]`.
2. **Select Range**: Retrieve a contiguous range of records to encode `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:83-90]`.
3. **Encoding and Verification**:  
   - Records are encoded via the `codec` module into a Parquet file named with a UUID under `bulk-v1/elements/` `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:120-124]`.
   - Encoding includes data parity checks; decoding back verifies the archive integrity `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:168-175]`.
4. **Write Metadata in SQLite**: Insert the archive’s description and rows into `_bulk_files` `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:136-143]`.
5. **Settle and Sync**: Sync directory metadata to ensure durable committing `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:180-188]`.
6. **Mark Records as Archived**: Update SQLite to mark sealed records so they aren't reprocessed `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95]`.
7. **Return Next Cursor**: Provide a cursor ID for incremental sealing continuation `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:58-63]`.

### Important Function: `seal_after`

- `seal_after` loops to find the next sealable range and rewrite the archive `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:58-95]`.
- Avoids interfering with concurrent edits by retrying if a range is blocked `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:64-94]`.
- Uses a write lock pool to serialize file metadata updates `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:135]`.

```mermaid
sequenceDiagram
  participant Storage as HybridStorage
  participant Pool as SqlitePool
  participant Writer as SqliteWritePool
  participant Parquet as codec::write

  Storage->>Pool: Query _bulk_element_rows for sealable records
  alt Records available
    Storage->>Writer: Lock writer & insert bulk file metadata
    Writer-->>Parquet: Request encode records to Parquet file
    Parquet-->>Writer: Confirm parity and encoding success
    Storage->>Pool: Update records as archived with file ref
    Storage->>Caller: Return count of sealed records and cursor
  else No sealable records
    Storage->>Caller: Return 0 and current cursor
  end
```

Sources:  
- `crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95`  

---

## 3. Reclamation: Disk Space Recovery

Reclamation safely removes old Parquet archive files no longer referenced or needed, freeing disk space without disrupting live recording `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.

- Uses a `Reclaimer` type that scans storage roots for unreferenced archives `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.
- Deletes safely only after ensuring no ongoing migration or referencing `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.
- Runs asynchronously alongside migration and recording `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.

Sources:  
- `crates/screenpipe-db/src/storage/in_place.rs:135-139`

---

## 4. In-Place SQLite Conversion

To migrate legacy or external payloads into a consistent resident format, Screenpipe provides an **in-place conversion** operation that operates under exclusive offline SQLite ownership `[crates/screenpipe-db/src/storage/in_place.rs:4-7]`.

### Conversion Workflow

- Acquires an exclusive SQLite manager lease on the database file `[crates/screenpipe-db/src/storage/in_place.rs:77-79]`.
- Opens the database with appropriate pragmas for exclusive locking `[crates/screenpipe-db/src/storage/in_place.rs:92-118]`.
- Uses a single offline SQLite connection pool with limited concurrency `[crates/screenpipe-db/src/storage/in_place.rs:119-122]`.
- Runs migration steps atomically in batches `[crates/screenpipe-db/src/storage/in_place.rs:145-154]`:
  - Converts Parquet payloads or other bulk payloads into resident SQLite indexes `[crates/screenpipe-db/src/storage/in_place.rs:51-58]`.
  - Optionally reclaims payload files once safely embedded `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.
  - Updates `_storage_conversion_steps` table to track progress persistently `[crates/screenpipe-db/src/storage/in_place.rs:146]`.
- Supports **resuming after interruptions**, avoiding starting over `[crates/screenpipe-db/src/storage/in_place.rs:63-68]`.
- Includes consistency checks and validation `[crates/screenpipe-db/src/storage/in_place.rs:83-84]`.

### OfflineFile

- Encapsulates the exclusive SQLite File handle, connection pool, and lease `[crates/screenpipe-db/src/storage/in_place.rs:14-18]`.
- Ensures asynchronous shutdown and proper resource cleanup when dropped `[crates/screenpipe-db/src/storage/in_place.rs:20-34]`.

### Reserve Disk Space

- `reserve()` verifies enough free disk space is available before conversion batches `[crates/screenpipe-db/src/storage/in_place.rs:42-49]`.
- Ensures a buffer of space proportional to the configured `StorageBudget` `[crates/screenpipe-db/src/storage/in_place.rs:36-40]`.

```mermaid
classDiagram
  class OfflineFile {
    - Option<std::fs::File> file
    - SqlitePool pool
    - Option<SqliteManagerLease> lease
    + drop()
  }
  
  class HybridStorage {
    + root: PathBuf
    + descriptor: StorageDescriptor
    + decoder: DecoderPool
  }

  class MigrationProgress {
    <<trait>>
    + phase(phase_name: &str) -> Self
  }

  HybridStorage "1" --> "1..*" OfflineFile : owns during conversion
  OfflineFile --> SqlitePool : manages SQLite connections with exclusive locking
  HybridStorage --> MigrationProgress : reports migration staging progress
```

Sources:  
- `crates/screenpipe-db/src/storage/in_place.rs:14-154`  

---

## 5. Migration Journaling & Diagnostic State

Screenpipe records migration state between app sessions to ensure recoverability and user transparency `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:18-42]`.

### StorageMigrationState

- Wraps an internal `Operation` with a mutex for safe cross-thread access `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:93]`.
- `Operation` tracks `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:55-69]`:
  - Migration root path
  - Busy flag
  - Recovering flag
  - Message/status string
  - Error details
  - Timing info (start time, elapsed seconds)
  - Records processed, total record count
  - Bytes saved and available
  - Completion state
  - Background (hidden) migration flag

### Error Journals

- Migration errors are serialized to readable retry blocks (`storage-migration-error.txt`) with meaningful messages `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:39-42]`.
- Migration progress and checkpoints recorded in `storage-migration.json` `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:29-30]`.

### Commands exposed to frontend (Tauri commands)

- `get_storage_migration_activity` returns the current `StorageMigrationActivity` for UI polling `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:112-117]`.
- Controls progress updates via `update_operation()` that also emits Tauri events for webview listeners `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:119-127]`.

### Hidden UI Migration Starts

- Background (ui-hidden) migrations start automatically when permitted by policy and state `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:151-190]`.
- Logs both successes and failures without direct user interaction `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:169-190]`.

```mermaid
flowchart LR
  subgraph NativeBackend["Native Backend (Rust)"]
    MigrationState["StorageMigrationState (Mutex<Operation>)"]
    OperationDetails["Operation State: message, error, progress, etc."]
    MigrationErrorFile["storage-migration-error.txt"]
    MigrationJournal["storage-migration.json"]
    TauriCommands["get_storage_migration_activity"]
    EventEmitter["storage-migration-activity event"]
  end

  subgraph Frontend["Frontend (Webview)"]
    UI["StorageMigrationPrompt UI"]
  end

  MigrationState --> OperationDetails
  OperationDetails -.-> MigrationErrorFile
  OperationDetails -.-> MigrationJournal
  MigrationState --> TauriCommands
  TauriCommands --> EventEmitter
  EventEmitter --> UI
  UI --> TauriCommands
```

Sources:  
- `apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:21-125`  

---

## 6. Desktop Storage Migration User Experience (UX)

Screenpipe's desktop application presents UI components that interact with the migration state to provide users clear migration controls and messaging `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:38-79]`:

- The `StorageMigrationPrompt` component triggers when legacy storage is detected and migration is needed `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:68-79]`.
- It explains migration impact such as paused recording, system awake requirement `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:71-73]`.
- Offers buttons: **Start now**, **Do later**, **Try again** to control migration initiation and retries `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:54-76]`.
- Respects users' choice to defer migration for the current app session via session storage `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:81-92]`.
- Avoids repetitive prompts within the same app process unless the app is restarted (new session ID) `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:94-104]`.
- Shows progress, errors, and completion messages clearly `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:58-67]`.
- Also supports handling interrupted migrations and recovery workflows `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:58-67]`.

```mermaid
flowchart TB
  UI["StorageMigrationPrompt"]
  CommandLayer["Tauri Commands"]
  Backend["StorageMigrationState + in_place::convert"]

  UI -->|invoke startStorageMigration| CommandLayer
  UI -->|invoke cancelStorageMigration| CommandLayer
  UI -->|invoke deleteOriginalStorageDatabase| CommandLayer

  CommandLayer --> Backend
  Backend -->|emit storage-migration-activity| UI

  UI --> SessionStorage["Session Storage: doLaterFlag"]
  SessionStorage -.-> UI
```

### Testing & Resilience

- Tests validate withheld prompts if migration is busy or blocked due to app state `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:38-56]`.
- Tests cover interrupted in-place conversions showing only resume options `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:58-67]`.
- Confirms migration prompts respect session storage to avoid nagging `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:81-92]`.
- Verifies the prompt shows contextual messaging about storage state and migration readiness `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:68-79]`.

Sources:  
- `apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:1-133`  

---

## 7. Summary Diagram: Bridging Concepts to Code Entities

```mermaid
flowchart TB
  subgraph "Hybrid Storage Core"
    HS["HybridStorage (crates/screenpipe-db/src/storage/mod.rs)"]
    Parquet["Parquet Payload Archives"]
    SQLite["SQLite DB with FTS5"]
  end

  subgraph "Sealing & Reclamation"
    Seal["seal_after / seal (bulk/elements/lifecycle.rs)"]
    Reclaim["Reclaimer (storage/reclaim.rs)"]
  end

  subgraph "Migration & In-place Conversion"
    Offline["OfflineFile (storage/in_place.rs)"]
    Convert["convert / recover_recording (storage/in_place.rs)"]
    Progress["StorageMigrationState (storage_migration.rs)"]
    ErrorJournal["storage-migration-error.txt"]
    MigrationJournal["storage-migration.json"]
  end

  subgraph "Desktop Application UX"
    UI["StorageMigrationPrompt (storage-migration-prompt.tsx)"]
    Commands["Tauri Commands (storage_migration.rs)"]
  end

  UserRecording["User Recording & Queries"] --> HS
  HS --> Parquet
  HS --> SQLite

  HS --> Seal --> Parquet
  HS --> Reclaim --> DiskSpaceFree["Disk Free / Reclaimed"]

  Convert --> Offline --> SQLite
  Convert --> Seal
  Convert --> Progress --> ErrorJournal & MigrationJournal

  Commands --> Progress
  UI --> Commands
  Progress --> UI
```

Sources:  
- `crates/screenpipe-db/src/storage/mod.rs:198-206`  
- `crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95`  
- `crates/screenpipe-db/src/storage/in_place.rs:14-154`  
- `apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:21-125`  
- `apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:1-133`

---

# Page: Search & Semantic Indexing

# Search & Semantic Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/settings/__tests__/compact-markdown.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/compact-markdown.test.tsx)
- [apps/screenpipe-app-tauri/components/ui/multi-select.tsx](apps/screenpipe-app-tauri/components/ui/multi-select.tsx)
- [apps/screenpipe-app-tauri/lib/frame-thumbnails.test.ts](apps/screenpipe-app-tauri/lib/frame-thumbnails.test.ts)
- [apps/screenpipe-app-tauri/lib/frame-thumbnails.ts](apps/screenpipe-app-tauri/lib/frame-thumbnails.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx](apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx)
- [apps/screenpipe-app-tauri/src-tauri/src/audio_exclusions.rs](apps/screenpipe-app-tauri/src-tauri/src/audio_exclusions.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/icons.rs](apps/screenpipe-app-tauri/src-tauri/src/icons.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/server.rs](apps/screenpipe-app-tauri/src-tauri/src/server.rs)
- [crates/screenpipe-audio-eval/src/bin/pipeline_replay.rs](crates/screenpipe-audio-eval/src/bin/pipeline_replay.rs)
- [crates/screenpipe-audio/examples/exclusion_probe.rs](crates/screenpipe-audio/examples/exclusion_probe.rs)
- [crates/screenpipe-db/benches/search_accuracy.rs](crates/screenpipe-db/benches/search_accuracy.rs)
- [crates/screenpipe-db/src/db/accessibility.rs](crates/screenpipe-db/src/db/accessibility.rs)
- [crates/screenpipe-db/src/db/elements.rs](crates/screenpipe-db/src/db/elements.rs)
- [crates/screenpipe-db/src/db/frames.rs](crates/screenpipe-db/src/db/frames.rs)
- [crates/screenpipe-db/src/db/memories.rs](crates/screenpipe-db/src/db/memories.rs)
- [crates/screenpipe-db/src/db/search.rs](crates/screenpipe-db/src/db/search.rs)
- [crates/screenpipe-db/src/db/tests.rs](crates/screenpipe-db/src/db/tests.rs)
- [crates/screenpipe-db/src/db/text_positions.rs](crates/screenpipe-db/src/db/text_positions.rs)
- [crates/screenpipe-db/src/migrations/20260415000000_frames_fts_external_content.sql](crates/screenpipe-db/src/migrations/20260415000000_frames_fts_external_content.sql)
- [crates/screenpipe-db/src/migrations/20260616120000_speaker_filter_autocomplete_indexes.sql](crates/screenpipe-db/src/migrations/20260616120000_speaker_filter_autocomplete_indexes.sql)
- [crates/screenpipe-db/src/migrations/20260702000000_add_frames_snapshot_pending_index.sql](crates/screenpipe-db/src/migrations/20260702000000_add_frames_snapshot_pending_index.sql)
- [crates/screenpipe-db/src/text_normalizer.rs](crates/screenpipe-db/src/text_normalizer.rs)
- [crates/screenpipe-db/tests/audio_segment_search_test.rs](crates/screenpipe-db/tests/audio_segment_search_test.rs)
- [crates/screenpipe-db/tests/db.rs](crates/screenpipe-db/tests/db.rs)
- [crates/screenpipe-db/tests/fts_contention_test.rs](crates/screenpipe-db/tests/fts_contention_test.rs)
- [crates/screenpipe-db/tests/fts_dots_test.rs](crates/screenpipe-db/tests/fts_dots_test.rs)
- [crates/screenpipe-db/tests/heavy_read_test.rs](crates/screenpipe-db/tests/heavy_read_test.rs)
- [crates/screenpipe-db/tests/keyword_search_accessibility_test.rs](crates/screenpipe-db/tests/keyword_search_accessibility_test.rs)
- [crates/screenpipe-db/tests/query_plan_test.rs](crates/screenpipe-db/tests/query_plan_test.rs)
- [crates/screenpipe-db/tests/search_ocr_snapshot_test.rs](crates/screenpipe-db/tests/search_ocr_snapshot_test.rs)
- [crates/screenpipe-db/tests/tag_autocomplete_query_test.rs](crates/screenpipe-db/tests/tag_autocomplete_query_test.rs)
- [crates/screenpipe-db/tests/tag_filter_bench.rs](crates/screenpipe-db/tests/tag_filter_bench.rs)
- [crates/screenpipe-db/tests/timeline_frameless_audio_test.rs](crates/screenpipe-db/tests/timeline_frameless_audio_test.rs)
- [crates/screenpipe-engine/src/routes/elements.rs](crates/screenpipe-engine/src/routes/elements.rs)
- [crates/screenpipe-engine/src/routes/response_format.rs](crates/screenpipe-engine/src/routes/response_format.rs)
- [crates/screenpipe-engine/src/routes/retranscribe.rs](crates/screenpipe-engine/src/routes/retranscribe.rs)
- [crates/screenpipe-engine/src/routes/speakers.rs](crates/screenpipe-engine/src/routes/speakers.rs)
- [crates/screenpipe-engine/tests/endpoint_test.rs](crates/screenpipe-engine/tests/endpoint_test.rs)
- [crates/screenpipe-engine/tests/tags_test.rs](crates/screenpipe-engine/tests/tags_test.rs)

</details>



## Purpose and Scope

The search and semantic indexing subsystem provides fast, multi-modal retrieval across all captured user context in Screenpipe, including optical character recognition (OCR) text from frames, audio transcriptions, input events, UI accessibility elements, and user-defined memories. This subsystem spans relational SQLite tables, FTS5 virtual keyword indexes, external content table triggers, text normalization filters, query planners, and the `screenpipe-semantic` crate for vector embeddings and semantic trees.

Sources: [crates/screenpipe-db/src/db/search.rs:1-60](), [crates/screenpipe-db/tests/query_plan_test.rs:1-35]()

---

## FTS5 Keyword Search & Text Normalization

Screenpipe implements full-text keyword search via SQLite's `FTS5` extension. To optimize storage footprint and avoid data duplication, FTS5 tables are configured as **external content tables** referencing the primary relational tables (`frames`, `audio_transcriptions`, etc.).

### Text Normalization Pipeline
Before content is committed to FTS5 or relational storage, raw strings pass through a text normalization pipeline (`screenpipe-db::text_normalizer`). This phase strips control characters, normalizes Unicode whitespace, handles multi-script case folding, and strips noise artifacts common in raw OCR outputs and STT transcriptions.

### External Content FTS5 Schema & Triggers
External content FTS5 tables avoid duplicating table content by pointing directly to rowids of base tables, synchronized via SQLite `AFTER INSERT` and `AFTER UPDATE` triggers.

```mermaid
graph TD
    sub5["RawCaptureData"] -->|Normalize| sub6["TextNormalizer"]
    sub6 -->|Insert Row| sub1["framesTable"]
    sub1 -->|Trigger| sub2["FramesFtsVirtualTable"]
    sub3["AudioTranscriptionsTable"] -->|Trigger| sub4["AudioFtsVirtualTable"]
    sub2 -->|Match Query| sub7["DatabaseManagerSearch"]
    sub4 -->|Match Query| sub7

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Data flow from raw capture ingestion to FTS5 external content synchronization and search execution.*

Sources: [crates/screenpipe-db/src/migrations/20260415000000_frames_fts_external_content.sql:1-45](), [crates/screenpipe-db/src/db/search.rs:60-120]()

---

## Query Plans & Performance Engineering

Hot-path search queries in Screenpipe are verified using deterministic SQLite execution plans (`EXPLAIN QUERY PLAN`) rather than wall-clock benchmarks. Test suites explicitly assert that queries utilize index lookups (`SEARCH`) instead of full table scans (`SCAN TABLE`).

### Hot-Path Query Optimizations
1. **Time-Bounded Window Scans**: Searches enforce `start_time` and `end_time` filters bound to timestamp indexes on `frames` and `audio_transcriptions`.
2. **Lightweight Search Projections**: For API and remote consumers, `search_with_tags_ordered_lightweight` avoids reading multi-megabyte `text_json` bounding box payloads from SQLite.
3. **Connection Pool Management**: Heavy OCR scans are guarded by a semaphore in `DatabaseManager` to prevent connection pool starvation during concurrent pipe execution.

```mermaid
graph TD
    sub1["APIQueryEndpoint"] -->|Call| sub2["DatabaseManagerSearchWithTags"]
    sub2 -->|Check Time Bounds| sub3["FramesTimestampIndex"]
    sub2 -->|Evaluate FTS5| sub4["FramesFtsVirtualTable"]
    sub3 -->|Fetch Rowids| sub5["SqliteConnectionPool"]
    sub4 -->|Fetch Rowids| sub5
    sub5 -->|Return Projection| sub6["SearchResultVector"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Query execution routing through `DatabaseManager` combining timestamp indexes and FTS5 matches.*

Sources: [crates/screenpipe-db/tests/query_plan_test.rs:70-175](), [crates/screenpipe-db/src/db/search.rs:174-215]()

---

## The `screenpipe-semantic` Crate & Memory Stores

While FTS5 handles exact and fuzzy keyword matching, semantic recall and higher-level agentic context are managed by the `screenpipe-semantic` crate and the relational `memories` table.

### Memories Table & JSON Tagging
The `memories` table stores synthesized notes, user summaries, and high-level agentic outputs alongside a JSON-serialized `tags` column. Tag autocomplete queries leverage `json_each` to aggregate tag distributions across vision, audio, and memory stores.

### Semantic Tree Building & Projections
The `screenpipe-semantic` crate provides builders (`SemanticTreeBuilder`, `ValidatedProjection`) that assemble hierarchical context trees for AI consumption, subject to strict output budgets (`OutputBudget`, `TreeBudget`) and platform scopes (`ParserScope`).

Sources: [crates/screenpipe-engine/tests/endpoint_test.rs:15-30](), [crates/screenpipe-db/tests/tag_autocomplete_query_test.rs:1-45]()

---

## Tag Autocomplete & Multi-Modal Union Search

To power multi-modal interfaces (such as `useSqlAutocomplete` and chat filters), Screenpipe unifies tag lookup and filtering across vision junction tables (`vision_tags`), audio junction tables (`audio_tags`), and JSON memory tags.

- **Autocomplete API**: `GET /tags/autocomplete` executes a consolidated query uniting counts from all three domains while safely guarding against malformed JSON or empty tag strings.
- **Ordered Pagination**: Pagination offsets are applied strictly at the SQL query layer (`LIMIT` / `OFFSET`) to prevent redundant skipping in Rust code.

Sources: [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:1-40](), [crates/screenpipe-db/tests/tag_autocomplete_query_test.rs:165-201]()

---

# Page: AI Gateway & Usage Tracking

# AI Gateway & Usage Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/src-tauri/assets/extensions/__tests__/live-views.test.ts](apps/screenpipe-app-tauri/src-tauri/assets/extensions/__tests__/live-views.test.ts)
- [apps/screenpipe-app-tauri/src-tauri/assets/extensions/live-views.ts](apps/screenpipe-app-tauri/src-tauri/assets/extensions/live-views.ts)
- [packages/ai-gateway/docs/enterprise-ai-accounting.md](packages/ai-gateway/docs/enterprise-ai-accounting.md)
- [packages/ai-gateway/migrations/0004_add_cache_token_columns.sql](packages/ai-gateway/migrations/0004_add_cache_token_columns.sql)
- [packages/ai-gateway/router-eval/benchmark.ts](packages/ai-gateway/router-eval/benchmark.ts)
- [packages/ai-gateway/router-eval/language-stress.ts](packages/ai-gateway/router-eval/language-stress.ts)
- [packages/ai-gateway/router-eval/regressions.ts](packages/ai-gateway/router-eval/regressions.ts)
- [packages/ai-gateway/router-eval/stress-worker.ts](packages/ai-gateway/router-eval/stress-worker.ts)
- [packages/ai-gateway/router-eval/stress.ts](packages/ai-gateway/router-eval/stress.ts)
- [packages/ai-gateway/scripts/EXPERIENTIAL_ACCEPTANCE.md](packages/ai-gateway/scripts/EXPERIENTIAL_ACCEPTANCE.md)
- [packages/ai-gateway/scripts/inspect-hosted-accounting.py](packages/ai-gateway/scripts/inspect-hosted-accounting.py)
- [packages/ai-gateway/scripts/inspect-studio-voice.py](packages/ai-gateway/scripts/inspect-studio-voice.py)
- [packages/ai-gateway/src/handlers/chat.ts](packages/ai-gateway/src/handlers/chat.ts)
- [packages/ai-gateway/src/handlers/difficulty-router.ts](packages/ai-gateway/src/handlers/difficulty-router.ts)
- [packages/ai-gateway/src/handlers/models.ts](packages/ai-gateway/src/handlers/models.ts)
- [packages/ai-gateway/src/index.ts](packages/ai-gateway/src/index.ts)
- [packages/ai-gateway/src/providers/anthropic-proxy.ts](packages/ai-gateway/src/providers/anthropic-proxy.ts)
- [packages/ai-gateway/src/providers/anthropic.ts](packages/ai-gateway/src/providers/anthropic.ts)
- [packages/ai-gateway/src/providers/astra.ts](packages/ai-gateway/src/providers/astra.ts)
- [packages/ai-gateway/src/providers/gemini.ts](packages/ai-gateway/src/providers/gemini.ts)
- [packages/ai-gateway/src/providers/index.ts](packages/ai-gateway/src/providers/index.ts)
- [packages/ai-gateway/src/providers/openai.ts](packages/ai-gateway/src/providers/openai.ts)
- [packages/ai-gateway/src/providers/openrouter.ts](packages/ai-gateway/src/providers/openrouter.ts)
- [packages/ai-gateway/src/providers/vertex-maas.ts](packages/ai-gateway/src/providers/vertex-maas.ts)
- [packages/ai-gateway/src/services/auto-route.ts](packages/ai-gateway/src/services/auto-route.ts)
- [packages/ai-gateway/src/services/cloudflare-ai-gateway-usage.ts](packages/ai-gateway/src/services/cloudflare-ai-gateway-usage.ts)
- [packages/ai-gateway/src/services/cloudflare-ai-gateway.ts](packages/ai-gateway/src/services/cloudflare-ai-gateway.ts)
- [packages/ai-gateway/src/services/cost-cap.ts](packages/ai-gateway/src/services/cost-cap.ts)
- [packages/ai-gateway/src/services/cost-tracker.ts](packages/ai-gateway/src/services/cost-tracker.ts)
- [packages/ai-gateway/src/services/experiential-metadata.ts](packages/ai-gateway/src/services/experiential-metadata.ts)
- [packages/ai-gateway/src/services/experiential-routing-policy.ts](packages/ai-gateway/src/services/experiential-routing-policy.ts)
- [packages/ai-gateway/src/services/free-chat-limit.integration.test.ts](packages/ai-gateway/src/services/free-chat-limit.integration.test.ts)
- [packages/ai-gateway/src/services/free-chat-limit.test.ts](packages/ai-gateway/src/services/free-chat-limit.test.ts)
- [packages/ai-gateway/src/services/free-chat-limit.ts](packages/ai-gateway/src/services/free-chat-limit.ts)
- [packages/ai-gateway/src/services/hosted-ai-policy.test.ts](packages/ai-gateway/src/services/hosted-ai-policy.test.ts)
- [packages/ai-gateway/src/services/hosted-ai-policy.ts](packages/ai-gateway/src/services/hosted-ai-policy.ts)
- [packages/ai-gateway/src/services/hosted-chat-connection.ts](packages/ai-gateway/src/services/hosted-chat-connection.ts)
- [packages/ai-gateway/src/services/usage-tracker.test.ts](packages/ai-gateway/src/services/usage-tracker.test.ts)
- [packages/ai-gateway/src/services/usage-tracker.ts](packages/ai-gateway/src/services/usage-tracker.ts)
- [packages/ai-gateway/src/test/anthropic-caching.unit.test.ts](packages/ai-gateway/src/test/anthropic-caching.unit.test.ts)
- [packages/ai-gateway/src/test/anthropic-proxy-caching.unit.test.ts](packages/ai-gateway/src/test/anthropic-proxy-caching.unit.test.ts)
- [packages/ai-gateway/src/test/anthropic-proxy.unit.test.ts](packages/ai-gateway/src/test/anthropic-proxy.unit.test.ts)
- [packages/ai-gateway/src/test/auto-cost-attribution.unit.test.ts](packages/ai-gateway/src/test/auto-cost-attribution.unit.test.ts)
- [packages/ai-gateway/src/test/auto-route.unit.test.ts](packages/ai-gateway/src/test/auto-route.unit.test.ts)
- [packages/ai-gateway/src/test/chat-fallback.unit.test.ts](packages/ai-gateway/src/test/chat-fallback.unit.test.ts)
- [packages/ai-gateway/src/test/cloudflare-ai-gateway-usage.unit.test.ts](packages/ai-gateway/src/test/cloudflare-ai-gateway-usage.unit.test.ts)
- [packages/ai-gateway/src/test/cloudflare-ai-gateway.unit.test.ts](packages/ai-gateway/src/test/cloudflare-ai-gateway.unit.test.ts)
- [packages/ai-gateway/src/test/cost-cap.unit.test.ts](packages/ai-gateway/src/test/cost-cap.unit.test.ts)
- [packages/ai-gateway/src/test/cost-tracker.unit.test.ts](packages/ai-gateway/src/test/cost-tracker.unit.test.ts)
- [packages/ai-gateway/src/test/difficulty-router.unit.test.ts](packages/ai-gateway/src/test/difficulty-router.unit.test.ts)
- [packages/ai-gateway/src/test/experiential-argon.integration.test.ts](packages/ai-gateway/src/test/experiential-argon.integration.test.ts)
- [packages/ai-gateway/src/test/experiential-canary.integration.test.ts](packages/ai-gateway/src/test/experiential-canary.integration.test.ts)
- [packages/ai-gateway/src/test/experiential-hybrid.unit.test.ts](packages/ai-gateway/src/test/experiential-hybrid.unit.test.ts)
- [packages/ai-gateway/src/test/experiential-metadata-wire.unit.test.ts](packages/ai-gateway/src/test/experiential-metadata-wire.unit.test.ts)
- [packages/ai-gateway/src/test/experiential-metadata.unit.test.ts](packages/ai-gateway/src/test/experiential-metadata.unit.test.ts)
- [packages/ai-gateway/src/test/free-chat-route.unit.test.ts](packages/ai-gateway/src/test/free-chat-route.unit.test.ts)
- [packages/ai-gateway/src/test/gemini.unit.test.ts](packages/ai-gateway/src/test/gemini.unit.test.ts)
- [packages/ai-gateway/src/test/hosted-chat-connection.unit.test.ts](packages/ai-gateway/src/test/hosted-chat-connection.unit.test.ts)
- [packages/ai-gateway/src/test/hosted-context-pricing.integration.test.ts](packages/ai-gateway/src/test/hosted-context-pricing.integration.test.ts)
- [packages/ai-gateway/src/test/local-gateway-harness.integration.test.ts](packages/ai-gateway/src/test/local-gateway-harness.integration.test.ts)
- [packages/ai-gateway/src/test/local-gateway-harness.ts](packages/ai-gateway/src/test/local-gateway-harness.ts)
- [packages/ai-gateway/src/test/luna6.unit.test.ts](packages/ai-gateway/src/test/luna6.unit.test.ts)
- [packages/ai-gateway/src/test/model-alias.unit.test.ts](packages/ai-gateway/src/test/model-alias.unit.test.ts)
- [packages/ai-gateway/src/test/openai-models.unit.test.ts](packages/ai-gateway/src/test/openai-models.unit.test.ts)
- [packages/ai-gateway/src/test/provider-usage.unit.test.ts](packages/ai-gateway/src/test/provider-usage.unit.test.ts)
- [packages/ai-gateway/src/test/sol61.unit.test.ts](packages/ai-gateway/src/test/sol61.unit.test.ts)
- [packages/ai-gateway/src/test/vertex-maas.unit.test.ts](packages/ai-gateway/src/test/vertex-maas.unit.test.ts)
- [packages/ai-gateway/src/types.ts](packages/ai-gateway/src/types.ts)
- [packages/ai-gateway/src/utils/auth.test.ts](packages/ai-gateway/src/utils/auth.test.ts)
- [packages/ai-gateway/src/utils/auth.ts](packages/ai-gateway/src/utils/auth.ts)
- [packages/ai-gateway/src/utils/subscription.ts](packages/ai-gateway/src/utils/subscription.ts)
- [packages/ai-gateway/wrangler.toml](packages/ai-gateway/wrangler.toml)

</details>



The AI Gateway is a Cloudflare Worker-based proxy service (`https://api.screenpi.pe`) that provides unified access to multiple AI providers (Anthropic, Google Gemini, OpenAI, Vertex AI MaaS, Tinfoil, OpenRouter). It enforces tiered usage limits, distributed rate limiting, token cost tracking, and automatic provider-agnostic waterfall cascades.

This page documents the gateway's architecture, tier-based access controls, credit accounting system, model catalog management, and resilience strategies.

## Architecture Overview

The gateway is built as an edge worker utilizing Cloudflare D1 for stateful persistence, Durable Objects for distributed rate-limiting locks, and Supabase for user entitlement sync and credit storage. Incoming OpenAI-compatible requests are intercepted, validated, metered, and routed to underlying provider implementations.

### System Topology & Code Entity Mapping

Title: "AI Gateway Component Interaction"
```mermaid
graph TB
    subgraph "Client Applications"
        APP["Desktop App<br/>Tauri TauriApp"]
        PI["Pi Coding Agent<br/>Bun Subprocess"]
        MCP["MCP Clients<br/>screenpipe-mcp"]
    end
    
    subgraph "Gateway (Cloudflare Worker)"
        HANDLER["handleRequest()<br/>packages/ai-gateway/src/index.ts"]
        AUTH["validateAuth()<br/>packages/ai-gateway/src/utils/auth.ts"]
        USAGE["trackUsage()<br/>packages/ai-gateway/src/services/usage-tracker.ts"]
        RATELIMIT["RateLimiter<br/>packages/ai-gateway/src/utils/rate-limiter.ts"]
        COST["logCost()<br/>packages/ai-gateway/src/services/cost-tracker.ts"]
        ROUTER["createProvider()<br/>packages/ai-gateway/src/providers/index.ts"]
    end
    
    subgraph "AI Providers"
        VMAAS["VertexMaasProvider<br/>packages/ai-gateway/src/providers/vertex-maas.ts"]
        ANT["AnthropicProvider<br/>packages/ai-gateway/src/providers/anthropic.ts"]
        GEM["GeminiProvider<br/>packages/ai-gateway/src/providers/gemini.ts"]
        OAI["OpenAIProvider<br/>packages/ai-gateway/src/providers/openai.ts"]
    end
    
    subgraph "Gateway Storage & External DB"
        D1["D1Database<br/>usage, cost_log tables"]
        DO["DurableObjectNamespace<br/>RATE_LIMITER"]
        SUPA["Supabase REST API<br/>user_credits, users"]
    end
    
    APP -->|"POST /v1/chat/completions"| HANDLER
    PI -->|"POST /v1/chat/completions"| HANDLER
    
    HANDLER --> AUTH
    AUTH -->|"AuthResult"| USAGE
    USAGE --> D1
    USAGE -->|"deduct_credits RPC"| SUPA
    
    HANDLER --> RATELIMIT
    RATELIMIT --> DO
    
    HANDLER --> ROUTER
    ROUTER --> VMAAS
    ROUTER --> ANT
    ROUTER --> GEM
    ROUTER --> OAI
    
    HANDLER -->|"waitUntil"| COST
    COST --> D1
```

**Request Processing Flow:**
1. Clients submit payloads to `/v1/chat/completions` bearing either an `X-Device-Id` header (anonymous tier) or an `Authorization: Bearer <token>` header (`validateAuth()`) [packages/ai-gateway/src/utils/auth.ts:50-140]().
2. `checkRateLimit()` uses a Durable Object backend (`RATE_LIMITER`) to enforce per-minute request ceilings [packages/ai-gateway/src/index.ts:10]().
3. `handleChatCompletions()` manages model routing, prompt cache configuration (`applyGpt56PromptCaching`), and cascading fallbacks [packages/ai-gateway/src/handlers/chat.ts:38-116]().
4. `logCost()` asynchronously logs token consumption metrics and USD spend estimates to the D1 database via `ctx.waitUntil()` [packages/ai-gateway/src/services/cost-tracker.ts:1-40]().

Sources: [packages/ai-gateway/src/index.ts:1-100](), [packages/ai-gateway/src/utils/auth.ts:50-160](), [packages/ai-gateway/src/services/cost-tracker.ts:1-50]()

---

## Tier System and Access Limits

The gateway implements a three-tier access control model determining daily query quotas, RPM caps, and model gating privileges.

### Tier Limits Matrix

| Tier | Daily Queries | RPM | Free RPM | Model Access |
|------|--------------|-----|----------|--------------|
| `anonymous` | 25 | 15 | 60 | Curated base models (`auto`, `claude-haiku-5-5`, `gpt-6-luna`, etc.) [packages/ai-gateway/src/services/usage-tracker.ts:192-205]() |
| `logged_in` | 50 | 25 | 100 | Standard model set plus lightweight reasoning models [packages/ai-gateway/src/services/usage-tracker.ts:206-215]() |
| `subscribed` | 1500 | 60 | 300 | Full access to all frontier models (`gpt-6-astra`, `claude-opus-5`, etc.) [packages/ai-gateway/src/services/usage-tracker.ts:216-230]() |

Limits are defined centrally in `DEFAULT_TIER_CONFIG` [packages/ai-gateway/src/services/usage-tracker.ts:192-230]() and can be tuned via Cloudflare Worker environment variables without redeploying code.

### Model Weights
Expensive models consume proportional multiples of the user's daily quota via `getModelWeight()` [packages/ai-gateway/src/services/usage-tracker.ts:168-179]():
- `auto`: `0` (Unlimited queries, bounded by cash caps) [packages/ai-gateway/src/services/usage-tracker.ts:132]()
- `gpt-6-luna` / `gpt-5.4-mini`: `1` [packages/ai-gateway/src/services/usage-tracker.ts:140-149]()
- `claude-opus-5`: `5` [packages/ai-gateway/src/services/usage-tracker.ts:158]()
- `gpt-6-astra` / `claude-fable-5`: `10` [packages/ai-gateway/src/services/usage-tracker.ts:135](), [packages/ai-gateway/src/services/usage-tracker.ts:157]()
- `gpt-5.5-pro`: `36` [packages/ai-gateway/src/services/usage-tracker.ts:142]()

### Tier Resolution Architecture

Title: "Authentication and Tier Resolution Architecture"
```mermaid
graph TD
    REQ["Incoming HTTP Request<br/>packages/ai-gateway/src/index.ts"] --> AUTH["validateAuth()<br/>packages/ai-gateway/src/utils/auth.ts"]
    AUTH --> HAS_TOKEN{"Has Bearer/Token?"}
    
    HAS_TOKEN -- "No" --> ANON["Tier: anonymous<br/>deviceId = cf-connecting-ip"]
    HAS_TOKEN -- "Yes" --> CLERK_CHK{"verifyClerkToken()?"}
    
    CLERK_CHK -- "Invalid" --> ANON
    CLERK_CHK -- "Valid" --> FETCH_USER["validateScreenpipeToken()<br/>Supabase /api/user"]
    
    FETCH_USER --> SUB_CHK{"hasSubscription == true?"}
    SUB_CHK -- "Yes" --> SUBBED["Tier: subscribed<br/>accountPlan: business"]
    SUB_CHK -- "No" --> LOGGEDIN["Tier: logged_in<br/>accountPlan: basic/free"]
```

Sources: [packages/ai-gateway/src/services/usage-tracker.ts:129-230](), [packages/ai-gateway/src/utils/auth.ts:50-150]()

---

## Usage Tracking & Credit System

When a user exhausts their daily query allocation, the system attempts to debit credits from their account balance.

### Credit Deduction Data Flow
1. **Quota Exceeded:** `trackUsage()` identifies that daily query consumption has surpassed tier thresholds [packages/ai-gateway/src/index.ts:13]().
2. **Identity Resolution:** `resolveClerkId()` converts incoming UUIDs or Clerk subjects into normalized `clerk_id` identifiers [packages/ai-gateway/src/services/usage-tracker.ts:25-56]().
3. **RPC Execution:** The gateway invokes the Supabase Postgres function `deduct_credits` via REST [packages/ai-gateway/src/services/usage-tracker.ts:67-81]().
4. **Result Handling:** If successful, the new balance is returned and the request proceeds; otherwise, a daily usage limit error is returned (`buildDailyUsageLimitError`) [packages/ai-gateway/src/index.ts:12](), [packages/ai-gateway/src/services/usage-tracker.ts:88-96]().

Sources: [packages/ai-gateway/src/index.ts:11-18](), [packages/ai-gateway/src/services/usage-tracker.ts:25-97]()

---

## Model Routing, Cascades & Resilience

To maintain high availability during upstream outages, the gateway implements automated model fallback cascades and error classification.

### Fallback Waterfalls
Requests failing with transient infrastructure errors are retried across fallback chains defined in `packages/ai-gateway/src/handlers/chat.ts`:

| Category | Primary Model | Fallback Sequence |
|----------|---------------|-------------------|
| **Interactive Auto** | `AUTO_WATERFALL` [packages/ai-gateway/src/handlers/chat.ts:39-44]() | `claude-haiku-5-5` $\to$ `gpt-6-luna` $\to$ `claude-sonnet-5` $\to$ `gpt-5.4-mini` |
| **Vision Requests** | `AUTO_WATERFALL_VISION` [packages/ai-gateway/src/handlers/chat.ts:47-52]() | `claude-haiku-5-5` $\to$ `gpt-6-luna` $\to$ `claude-sonnet-5` $\to$ `gpt-5.4-mini` |
| **Background / Pipes** | `AUTO_WATERFALL_BACKGROUND` [packages/ai-gateway/src/handlers/chat.ts:56-61]() | `claude-haiku-5-5` $\to$ `gpt-6-luna` $\to$ `claude-sonnet-5` $\to$ `gpt-5.4-mini` |

### Transient Status & Cascade Handling
`TRANSIENT_STATUSES` defines HTTP codes eligible for immediate failover across providers (including status codes `403`, `404`, `408`, `429`, `500`, `502`, `503`, `504`, `524`) [packages/ai-gateway/src/handlers/chat.ts:116](). Model names are normalized using `resolveModelAlias()` to map deprecated IDs to current equivalents [packages/ai-gateway/src/providers/index.ts:71-81]().

Sources: [packages/ai-gateway/src/handlers/chat.ts:35-120](), [packages/ai-gateway/src/providers/index.ts:29-81]()

---

## Model Catalog & Metadata

The gateway publishes a dynamic OpenAPI-compatible model directory via `handleModelListing()` [packages/ai-gateway/src/handlers/models.ts:1-10]().

### Curated Models Architecture
Models are defined in `CURATED_MODELS` [packages/ai-gateway/src/handlers/models.ts:67-451](), carrying rich metadata consumed by the Tauri desktop application for UI badges, speed/intelligence indicators, and contextual feature locking.

```typescript
interface ModelEntry {
  id: string;
  object: 'model';
  owned_by: string;
  name: string;
  description: string;
  tags: string[];
  free: boolean;
  context_window: number;
  max_output_tokens?: number;
  best_for: string[];
  speed: 'fast' | 'medium' | 'slow';
  intelligence: 'standard' | 'high' | 'highest';
  cost_tier: 'free' | 'low' | 'medium' | 'high' | 'very_high';
  recommended_for: ('pipes' | 'chat' | 'coding' | 'analysis')[];
  locked?: boolean;
  query_weight?: number;
}
```

Sources: [packages/ai-gateway/src/handlers/models.ts:13-56](), [packages/ai-gateway/src/handlers/models.ts:67-170]()

---

# Page: Privacy & Redaction

# Privacy & Redaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs](apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/secrets.rs](apps/screenpipe-app-tauri/src-tauri/src/secrets.rs)
- [crates/screenpipe-audio/src/core/device_detection.rs](crates/screenpipe-audio/src/core/device_detection.rs)
- [crates/screenpipe-audio/src/core/e2e_ghost_word_silent_room.rs](crates/screenpipe-audio/src/core/e2e_ghost_word_silent_room.rs)
- [crates/screenpipe-audio/src/core/engine.rs](crates/screenpipe-audio/src/core/engine.rs)
- [crates/screenpipe-audio/src/core/source_buffer.rs](crates/screenpipe-audio/src/core/source_buffer.rs)
- [crates/screenpipe-audio/tests/bluetooth_gap_hallucination_test.rs](crates/screenpipe-audio/tests/bluetooth_gap_hallucination_test.rs)
- [crates/screenpipe-config/src/defaults.rs](crates/screenpipe-config/src/defaults.rs)
- [crates/screenpipe-db/tests/evict_media_null_chunk_test.rs](crates/screenpipe-db/tests/evict_media_null_chunk_test.rs)
- [crates/screenpipe-db/tests/multi_pool_wal_parity_test.rs](crates/screenpipe-db/tests/multi_pool_wal_parity_test.rs)
- [crates/screenpipe-db/tests/orphan_chunk_null_poisoning_test.rs](crates/screenpipe-db/tests/orphan_chunk_null_poisoning_test.rs)
- [crates/screenpipe-engine/Cargo.toml](crates/screenpipe-engine/Cargo.toml)
- [crates/screenpipe-engine/src/power/monitor.rs](crates/screenpipe-engine/src/power/monitor.rs)
- [crates/screenpipe-engine/tests/retention_lean_test.rs](crates/screenpipe-engine/tests/retention_lean_test.rs)
- [crates/screenpipe-redact/Cargo.toml](crates/screenpipe-redact/Cargo.toml)
- [crates/screenpipe-redact/examples/v45_phase3_smoke.rs](crates/screenpipe-redact/examples/v45_phase3_smoke.rs)
- [crates/screenpipe-redact/src/adapters/mod.rs](crates/screenpipe-redact/src/adapters/mod.rs)
- [crates/screenpipe-redact/src/adapters/onnx.rs](crates/screenpipe-redact/src/adapters/onnx.rs)
- [crates/screenpipe-redact/src/adapters/regex.rs](crates/screenpipe-redact/src/adapters/regex.rs)
- [crates/screenpipe-redact/src/adapters/rfdetr.rs](crates/screenpipe-redact/src/adapters/rfdetr.rs)
- [crates/screenpipe-redact/src/adapters/tinfoil.rs](crates/screenpipe-redact/src/adapters/tinfoil.rs)
- [crates/screenpipe-redact/src/adapters/tinfoil_image.rs](crates/screenpipe-redact/src/adapters/tinfoil_image.rs)
- [crates/screenpipe-redact/src/image/frame_redactor.rs](crates/screenpipe-redact/src/image/frame_redactor.rs)
- [crates/screenpipe-redact/src/image/mod.rs](crates/screenpipe-redact/src/image/mod.rs)
- [crates/screenpipe-redact/src/image/worker.rs](crates/screenpipe-redact/src/image/worker.rs)
- [crates/screenpipe-redact/src/lib.rs](crates/screenpipe-redact/src/lib.rs)
- [crates/screenpipe-redact/src/pipeline.rs](crates/screenpipe-redact/src/pipeline.rs)
- [crates/screenpipe-redact/src/span.rs](crates/screenpipe-redact/src/span.rs)
- [crates/screenpipe-redact/src/worker/backlog_tests.rs](crates/screenpipe-redact/src/worker/backlog_tests.rs)
- [crates/screenpipe-redact/src/worker/hybrid.rs](crates/screenpipe-redact/src/worker/hybrid.rs)
- [crates/screenpipe-redact/src/worker/mod.rs](crates/screenpipe-redact/src/worker/mod.rs)
- [crates/screenpipe-redact/src/worker/tables.rs](crates/screenpipe-redact/src/worker/tables.rs)
- [crates/screenpipe-redact/tests/hybrid_frames.rs](crates/screenpipe-redact/tests/hybrid_frames.rs)
- [crates/screenpipe-redact/tests/worker_integration.rs](crates/screenpipe-redact/tests/worker_integration.rs)
- [crates/screenpipe-screen/src/browser_utils/windows.rs](crates/screenpipe-screen/src/browser_utils/windows.rs)
- [crates/screenpipe-secrets/Cargo.toml](crates/screenpipe-secrets/Cargo.toml)
- [crates/screenpipe-secrets/src/lib.rs](crates/screenpipe-secrets/src/lib.rs)
- [crates/screenpipe-secrets/src/migration.rs](crates/screenpipe-secrets/src/migration.rs)
- [crates/screenpipe-secrets/src/store.rs](crates/screenpipe-secrets/src/store.rs)
- [crates/screenpipe-secrets/src/telemetry.rs](crates/screenpipe-secrets/src/telemetry.rs)
- [docs/pr-assets/dollar-amount-redaction/after.png](docs/pr-assets/dollar-amount-redaction/after.png)
- [docs/pr-assets/dollar-amount-redaction/before.png](docs/pr-assets/dollar-amount-redaction/before.png)

</details>



This page details the `screenpipe-redact` pipeline, which is responsible for identifying and redacting Personally Identifiable Information (PII) from various data sources within Screenpipe. This includes adapters for machine learning models (ONNX, CoreML, DirectML), image and text redaction workers, privacy filters, and secure storage for secrets and vaults. The system is designed to operate off the capture hot path, ensuring that sensitive data is processed asynchronously and securely.

## Redaction Pipeline Overview

The core of the redaction system is the `screenpipe-redact` crate [crates/screenpipe-redact/Cargo.toml:6-12](). It provides a background reconciliation worker that polls the database for un-redacted rows across various text surfaces (e.g., `frames.full_text`, audio transcripts, accessibility text, typed/clipboard input, and per-element text) and writes redacted versions back [crates/screenpipe-redact/src/worker/mod.rs:6-12](). The worker operates on a newest-first basis to ensure recent activity is redacted promptly [crates/screenpipe-redact/src/worker/mod.rs:14-16]().

The redaction process is destructive: when a row is processed, the original source column is overwritten with the redacted version, ensuring the raw secret is removed [crates/screenpipe-redact/src/worker/mod.rs:45-51]().

### Key Components

*   **`Redactor` Trait**: Defines the interface for redaction logic, allowing different implementations (e.g., regex-based, ML-based).
*   **`Pipeline`**: Orchestrates multiple `Redactor` implementations, applying them sequentially [crates/screenpipe-redact/src/pipeline.rs:5-18]().
*   **`Worker`**: The asynchronous background task that manages the redaction process, interacting with the database and `Redactor` implementations [crates/screenpipe-redact/src/worker/mod.rs:132-144]().
*   **ONNX/CoreML/DirectML Adapters**: Provide machine learning capabilities for PII detection in both text (`OnnxRedactor`) [crates/screenpipe-redact/src/adapters/onnx.rs:5-15]() and images (`RfdetrRedactor`) [crates/screenpipe-redact/src/adapters/rfdetr.rs:5-11]().
*   **Privacy Filters**: Mechanisms to prevent sensitive data from being processed or stored [crates/screenpipe-engine/Cargo.toml:98-102]().
*   **Secrets/Vault Storage**: Securely stores sensitive information like API keys and OAuth tokens using `screenpipe-secrets` [crates/screenpipe-secrets/src/migration.rs:19-28]().

### Data Flow

The redaction worker continuously monitors the SQLite database for new, unredacted data.

```mermaid
graph TD
    A["capture / data acquisition"] --> B["sqlite DB (db.sqlite)"];
    B -- "unredacted records" --> C["Worker (screenpipe_redact::worker::Worker)"];
    C -- "polls via SqliteWritePool" --> D["Pipeline (screenpipe_redact::pipeline::Pipeline)"];
    D -- "text / image paylod" --> E["Redactor Adapters"];
    E -- "detected spans" --> F["redaction rendering & pseudonymizer"];
    F -- "redacted content" --> D;
    D -- "updates row in place" --> B;
    B -- "fully scrubbed index" --> G["FTS5 search & UI timeline"];

    subgraph "screenpipe-redact"
        C
        D
        E
        F
    end

    subgraph "Adapters"
        E1["OnnxRedactor (crates/screenpipe-redact/src/adapters/onnx.rs)"]
        E2["RfdetrRedactor (crates/screenpipe-redact/src/adapters/rfdetr.rs)"]
        E3["RegexRedactor (crates/screenpipe-redact/src/adapters/regex.rs)"]
        E4["TinfoilEnclave (crates/screenpipe-redact/src/adapters/tinfoil.rs)"]
        E --> E1
        E --> E2
        E --> E3
        E --> E4
    end

    subgraph "Vault Storage"
        H["SecretStore (screenpipe-secrets)"]
        I["OS Keychain"]
        J["AES-256-GCM"]
        H -- "master key" --> I
        H -- "encrypts payloads" --> J
    end

    C -- "reads WorkerConfig" --> K["WorkerConfig"];
    C -- "throttles via" --> L["ResourceGovernor"];
    C -- "publishes status" --> M["WorkerStatus"];
    H -- "persists" --> N["OAuthTokens"];
    N -- "auths" --> O["chatgpt_oauth.rs"];

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Redaction Pipeline Data Flow**

Sources:
- [crates/screenpipe-redact/src/worker/mod.rs:6-16]()
- [crates/screenpipe-redact/src/worker/mod.rs:45-51]()
- [crates/screenpipe-redact/Cargo.toml:6-12]()
- [crates/screenpipe-redact/src/pipeline.rs:5-18]()
- [crates/screenpipe-redact/src/adapters/onnx.rs:5-15]()
- [crates/screenpipe-redact/src/adapters/rfdetr.rs:5-11]()

## Redaction Worker

The `Worker` struct [crates/screenpipe-redact/src/worker/mod.rs:132-144]() is the central orchestrator for redaction. It operates as a background task, continuously polling the database for unredacted content.

### `WorkerConfig`

The behavior of the `Worker` is controlled by `WorkerConfig` [crates/screenpipe-redact/src/worker/mod.rs:53-101]().

*   `batch_size`: Maximum rows to redact per database round-trip.
*   `initial_batch_size`: Starting batch size for new backlogs.
*   `target_batch_duration`: Target wall time for a single redaction work slice.
*   `idle_between_batches`: Minimum cooldown between batches.
*   `poll_interval`: Sleep duration when no unredacted data is found.
*   `resource_governor`: An optional `ResourceGovernor` [crates/screenpipe-resource/src/lib.rs]() to coordinate CPU usage with other background tasks.
*   `tables`: Specifies which database tables to reconcile (e.g., `audio_transcriptions`, `frames`, `ui_events`, `elements`) [crates/screenpipe-redact/src/worker/tables.rs:53-90]().
*   `columns`: Defines which specific columns within those tables should be scrubbed [crates/screenpipe-redact/src/worker/columns.rs]().
*   `session_dir`: Optional directory for coding-agent session logs (`*.jsonl`) to scrub secrets from.
*   `session_min_idle`: Minimum idle time for a session file before it's eligible for scrubbing.

### `WorkerStatus`

The `Worker` exposes its current state through `WorkerStatus` [crates/screenpipe-redact/src/worker/mod.rs:122-129](), which includes:
*   `running`: Whether the worker is active.
*   `paused`: Whether the worker is paused.
*   `redacted_total`: Cumulative count of redacted items.
*   `last_error`: Last encountered error.
*   `last_redacted_at`: Timestamp of the last redaction.

### Database Interaction

The `Worker` uses `sqlx::SqlitePool` for database connections and `screenpipe_sqlite_coordinator::SqliteWritePool` for write operations [crates/screenpipe-redact/src/worker/mod.rs:132-138](). It queries for rows where the `*_redacted_at` timestamp is `NULL` and updates the corresponding text column with the redacted content, setting the `*_redacted_at` timestamp to the current time [crates/screenpipe-redact/tests/worker_integration.rs:76-138]().

```mermaid
graph TD
    A["Worker (screenpipe_redact::worker::Worker)"] --> B["SqliteWritePool"];
    B -- "SELECT * FROM table WHERE redacted_at IS NULL LIMIT batch_size" --> C["SQLite Database (db.sqlite)"];
    C -- "unredacted text rows" --> A;
    A -- "Pipeline::redact()" --> D["Redacted Output Payload"];
    D -- "UPDATE table SET text = redacted, redacted_at = unixepoch() WHERE id = ?" --> B;
    B -- "commits change" --> C;
    A -- "increments metrics" --> E["WorkerStatus"];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Redaction Worker Database Interaction**

Sources:
- [crates/screenpipe-redact/src/worker/mod.rs:122-144]()
- [crates/screenpipe-redact/src/worker/mod.rs:53-101]()
- [crates/screenpipe-redact/src/worker/tables.rs:53-90]()
- [crates/screenpipe-redact/tests/worker_integration.rs:76-138]()

## Redactor Adapters

Screenpipe employs various redactor adapters, each specialized for different types of PII and data formats. These adapters implement the `Redactor` trait [crates/screenpipe-redact/src/lib.rs]().

### ONNX Text Redactor

The ONNX text redactor (`OnnxRedactor`) is responsible for detecting PII in text using a machine learning model [crates/screenpipe-redact/src/adapters/onnx.rs:5-15]().

*   **Model**: A 6-layer xlm-roberta student model, distilled from an xlm-roberta-large teacher, trained on a large gold corpus [crates/screenpipe-redact/src/adapters/onnx.rs:5-10](). It uses mixed int4-matmul/int8-embedding quantization.
*   **Runtime**: Utilizes ONNX Runtime for inference, supporting CPU, CoreML (macOS), and DirectML (Windows) execution providers [crates/screenpipe-redact/src/adapters/onnx.rs:11-15](). This avoids the need for platform-specific GPU SDKs like CUDA or Vulkan.
*   **Model Files**: Expects `model.onnx` (or `model_quantized.onnx`), `tokenizer.json`, and `config.json` in a specified directory [crates/screenpipe-redact/src/adapters/onnx.rs:25-32](). These files are downloaded from HuggingFace on first run [crates/screenpipe-redact/src/adapters/onnx.rs:155-158]().
*   **BIO Decoding**: The model outputs a 27-way distribution per WordPiece token. `OnnxRedactor::infer` picks the argmax, coalesces `B-X (I-X)*` runs into `RedactedSpan`s, and maps labels [crates/screenpipe-redact/src/adapters/onnx.rs:38-43]().

### RF-DETR Image Redactor

The RF-DETR image redactor (`RfdetrRedactor`) detects PII in images [crates/screenpipe-redact/src/adapters/rfdetr.rs:5-11]().

*   **Model**: RF-DETR-Nano ONNX model, exported from the `screenpipe-pii-bench-image` training pipeline [crates/screenpipe-redact/src/adapters/rfdetr.rs:5-9]().
*   **Runtime**: Similar to the text redactor, it uses ONNX Runtime with CoreML on Mac, DirectML on Windows, and CPU as a baseline [crates/screenpipe-redact/src/adapters/rfdetr.rs:9-11]().
*   **Performance**: `rfdetr_v38` (512x512 input, FP16 ONNX) shows improved recall and precision on real-screen data compared to previous versions [crates/screenpipe-redact/src/adapters/rfdetr.rs:22-44]().
*   **Tiled Inference**: Can perform inference on a 2x2 grid of overlapping tiles for larger frames, significantly improving recall for small text [crates/screenpipe-redact/src/adapters/rfdetr.rs:137-152]().

### Regex Redactor

The `RegexRedactor` uses regular expressions to identify and redact PII. This is a simpler, rule-based approach often used for common patterns like email addresses, API keys, and phone numbers. It's particularly useful for scrubbing coding-agent session logs [crates/screenpipe-redact/src/worker/mod.rs:90-95]().

### Tinfoil Enclave Redactor

This adapter is designed for enhanced security, leveraging Tinfoil enclave attestation. It uses AMD SEV-SNP attestation and Sigstore code-provenance verification, along with TLS certificate pinning, for a privacy-filter PII redaction service [crates/screenpipe-engine/Cargo.toml:98-102](), [crates/screenpipe-redact/Cargo.toml:43-48](). This protects unredacted text in transit to the enclave from MITM attacks or compromised CAs.

### MLX Adapter (Apple Silicon)

For Apple Silicon Macs, an experimental MLX adapter (`screenpipe-rfdetr-mlx`) is available for image PII detection, offering significantly faster performance than the CoreML EP for the same model [crates/screenpipe-redact/Cargo.toml:110-115]().

```mermaid
graph TD
    A["dyn Redactor"] --> B["OnnxRedactor (crates/screenpipe-redact/src/adapters/onnx.rs)"];
    A --> C["RfdetrRedactor (crates/screenpipe-redact/src/adapters/rfdetr.rs)"];
    A --> D["RegexRedactor (crates/screenpipe-redact/src/adapters/regex.rs)"];
    A --> E["TinfoilEnclaveRedactor (crates/screenpipe-redact/src/adapters/tinfoil.rs)"];
    A --> F["MlxRfdetrRedactor (crates/screenpipe-redact/src/adapters/mlx.rs)"];

    subgraph "Text Classification"
        B -- "xlm-roberta int8" --> B1["ort (ONNX Runtime)"];
        B1 -- "CoreML / DirectML / CPU" --> B2["BIO Token Classification"];
    end

    subgraph "Image Detection"
        C -- "RF-DETR-Nano" --> C1["ort (ONNX Runtime)"];
        C1 -- "Tiled Grid Inferences" --> C2["Bounding Box PII Removal"];
    end

    subgraph "Deterministic Patterns"
        D -- "Aho-Corasick & Regex" --> D1["High-speed string matching"];
    end

    subgraph "Secure Enclave"
        E -- "AMD SEV-SNP" --> E1["Attested Remote Service"];
    end

    subgraph "Apple Silicon Acceleration"
        F -- "MLX framework" --> F1["safetensors execution"];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Redactor Adapter Implementations**

Sources:
- [crates/screenpipe-redact/src/adapters/onnx.rs:5-15]()
- [crates/screenpipe-redact/src/adapters/onnx.rs:25-32]()
- [crates/screenpipe-redact/src/adapters/rfdetr.rs:5-11]()
- [crates/screenpipe-redact/src/adapters/rfdetr.rs:137-152]()
- [crates/screenpipe-redact/src/worker/mod.rs:90-95]()
- [crates/screenpipe-engine/Cargo.toml:98-102]()
- [crates/screenpipe-redact/Cargo.toml:43-48]()
- [crates/screenpipe-redact/Cargo.toml:110-115]()

## Privacy Filters and Retention

Screenpipe offers mechanisms to control data retention and ensure privacy.

### Local Data Retention

The retention subsystem manages the automatic deletion or stripping of old data after a configurable window.

*   **`RetentionConfig`**: Defines whether retention is enabled, the `retention_days`, and the `RetentionMode`.
*   **`RetentionMode`**:
    *   `Media` (default): Keeps all database rows but reclaims media files (mp4/wav/jpeg).
    *   `Lean`: Reclaims media and strips heavy text data (per-node accessibility/OCR elements, raw accessibility tree JSON, `ui_events`) while keeping `full_text` and transcripts searchable.
    *   `All`: Wipes everything past the cutoff.

### UI for Retention Settings

The desktop application provides a user interface for configuring retention settings. Users can enable/disable local retention, set the number of days, and choose the retention mode. It also displays the status of the retention process, including last cleanup time and any errors.

## Secrets and Vault Storage

Screenpipe employs a robust system for securely storing sensitive information.

### `SecretStore`

The `screenpipe-secrets` crate provides the `SecretStore` for managing encrypted secrets [crates/screenpipe-secrets/src/store.rs]().

*   **Encryption**: Secrets are encrypted with AES-256-GCM [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:15-16]().
*   **Key Management**: The encryption key is stored securely via the OS keychain [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:16-17]().
*   **Data Directory**: The `SecretStore` is opened for the default Screenpipe data directory [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:59-60]().
*   **Retry Logic**: Reading and writing tokens to the store includes retry logic to handle transient failures like database locks or keychain hiccups [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:71-138]().

### Migration of Legacy Secrets

The `screenpipe-secrets::migration` module handles migrating legacy secret files (e.g., `*-oauth.json`, `connections.json`) into the unified `SecretStore` [crates/screenpipe-secrets/src/migration.rs:19-28]().

*   **File Permissions**: It first fixes permissions on all secret-like files [crates/screenpipe-secrets/src/migration.rs:32-35]().
*   **OAuth Files**: Migrates `*-oauth.json` files to `oauth:{name}` keys in the `SecretStore` [crates/screenpipe-secrets/src/migration.rs:45-48]().
*   **Connections**: Extracts tokens from `connections.json` to `connection:{name}:token` keys [crates/screenpipe-secrets/src/migration.rs:120-122]().
*   **Legacy Files**: Old files are not deleted immediately but are kept for a grace period to ensure compatibility with older readers [crates/screenpipe-secrets/src/migration.rs:97-107]().

### Example: ChatGPT OAuth Tokens

ChatGPT OAuth tokens are stored in the `SecretStore` under the key `oauth:chatgpt` [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:34-35](). The `OAuthTokens` struct [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:38-45]() holds the `access_token`, `refresh_token`, and `expires_at`. The system checks for token expiration and handles re-authentication [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:148-152]().

```mermaid
graph TD
    A["OAuthTokens / Connection credentials"] --> B["SecretStore (screenpipe_secrets::SecretStore)"];
    B -- "encrypts with AES-256-GCM" --> C["OS Keychain master key"];
    B -- "persists encrypted ciphertext" --> D["SQLite Database (secrets table)"];

    subgraph "Legacy File Migration"
        E["*-oauth.json files"] --> G["migrate_legacy_secrets()"];
        F["connections.json"] --> G;
        G -- "imports safely" --> B;
        G -- "secures file permissions" --> H["Local File System"];
    end

    I["chatgpt_oauth.rs"] --> J["read_tokens_from_store()"];
    J -- "fetches key oauth:chatgpt" --> B;
    B -- "returns decrypted bytes" --> J;
    J --> K["is_token_expired()"];

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Secrets and Vault Storage**

Sources:
- [crates/screenpipe-secrets/src/store.rs]()
- [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:15-17]()
- [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:34-45]()
- [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:59-60]()
- [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:71-138]()
- [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs:148-152]()
- [crates/screenpipe-secrets/src/migration.rs:19-35]()
- [crates/screenpipe-secrets/src/migration.rs:45-48]()
- [crates/screenpipe-secrets/src/migration.rs:97-107]()
- [crates/screenpipe-secrets/src/migration.rs:120-122]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/app/error.tsx](apps/screenpipe-app-tauri/app/error.tsx)
- [apps/screenpipe-app-tauri/app/global-error.tsx](apps/screenpipe-app-tauri/app/global-error.tsx)
- [apps/screenpipe-app-tauri/app/globals.css](apps/screenpipe-app-tauri/app/globals.css)
- [apps/screenpipe-app-tauri/app/layout.tsx](apps/screenpipe-app-tauri/app/layout.tsx)
- [apps/screenpipe-app-tauri/app/providers.tsx](apps/screenpipe-app-tauri/app/providers.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/reduced-motion.test.ts](apps/screenpipe-app-tauri/components/__tests__/reduced-motion.test.ts)
- [apps/screenpipe-app-tauri/components/settings/general-settings.tsx](apps/screenpipe-app-tauri/components/settings/general-settings.tsx)
- [apps/screenpipe-app-tauri/components/settings/privacy-section.tsx](apps/screenpipe-app-tauri/components/settings/privacy-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/recording-settings.tsx](apps/screenpipe-app-tauri/components/settings/recording-settings.tsx)
- [apps/screenpipe-app-tauri/components/settings/skills-browser.tsx](apps/screenpipe-app-tauri/components/settings/skills-browser.tsx)
- [apps/screenpipe-app-tauri/components/settings/skills-card.test.tsx](apps/screenpipe-app-tauri/components/settings/skills-card.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/skills-card.tsx](apps/screenpipe-app-tauri/components/settings/skills-card.tsx)
- [apps/screenpipe-app-tauri/components/theme-provider.test.tsx](apps/screenpipe-app-tauri/components/theme-provider.test.tsx)
- [apps/screenpipe-app-tauri/components/theme-provider.tsx](apps/screenpipe-app-tauri/components/theme-provider.tsx)
- [apps/screenpipe-app-tauri/components/ui/skeleton.tsx](apps/screenpipe-app-tauri/components/ui/skeleton.tsx)
- [apps/screenpipe-app-tauri/components/update-banner.tsx](apps/screenpipe-app-tauri/components/update-banner.tsx)
- [apps/screenpipe-app-tauri/lib/analytics-id.test.ts](apps/screenpipe-app-tauri/lib/analytics-id.test.ts)
- [apps/screenpipe-app-tauri/lib/analytics-id.ts](apps/screenpipe-app-tauri/lib/analytics-id.ts)
- [apps/screenpipe-app-tauri/lib/events/__tests__/tauri-events.test.ts](apps/screenpipe-app-tauri/lib/events/__tests__/tauri-events.test.ts)
- [apps/screenpipe-app-tauri/lib/events/tauri-events.ts](apps/screenpipe-app-tauri/lib/events/tauri-events.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx](apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx)
- [apps/screenpipe-app-tauri/lib/logging/__tests__/browser-log.test.ts](apps/screenpipe-app-tauri/lib/logging/__tests__/browser-log.test.ts)
- [apps/screenpipe-app-tauri/lib/logging/browser-log.ts](apps/screenpipe-app-tauri/lib/logging/browser-log.ts)
- [apps/screenpipe-app-tauri/lib/skills-registry.ts](apps/screenpipe-app-tauri/lib/skills-registry.ts)
- [apps/screenpipe-app-tauri/lib/utils/tauri.ts](apps/screenpipe-app-tauri/lib/utils/tauri.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/commands.rs](apps/screenpipe-app-tauri/src-tauri/src/commands.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs](apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/health.rs](apps/screenpipe-app-tauri/src-tauri/src/health.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/main.rs](apps/screenpipe-app-tauri/src-tauri/src/main.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/meeting_export.rs](apps/screenpipe-app-tauri/src-tauri/src/meeting_export.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/recording.rs](apps/screenpipe-app-tauri/src-tauri/src/recording.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/server_core.rs](apps/screenpipe-app-tauri/src-tauri/src/server_core.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/store.rs](apps/screenpipe-app-tauri/src-tauri/src/store.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/tray.rs](apps/screenpipe-app-tauri/src-tauri/src/tray.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/updates.rs](apps/screenpipe-app-tauri/src-tauri/src/updates.rs)
- [crates/screenpipe-config/src/recording.rs](crates/screenpipe-config/src/recording.rs)
- [crates/screenpipe-engine/src/bin/screenpipe-engine.rs](crates/screenpipe-engine/src/bin/screenpipe-engine.rs)
- [crates/screenpipe-engine/src/cli/export.rs](crates/screenpipe-engine/src/cli/export.rs)
- [crates/screenpipe-engine/src/cli/mod.rs](crates/screenpipe-engine/src/cli/mod.rs)
- [crates/screenpipe-engine/src/meeting_export.rs](crates/screenpipe-engine/src/meeting_export.rs)
- [crates/screenpipe-engine/src/recording_config.rs](crates/screenpipe-engine/src/recording_config.rs)
- [crates/screenpipe-engine/src/routes/meetings.rs](crates/screenpipe-engine/src/routes/meetings.rs)

</details>



The purpose of this page is to document the Tauri-based desktop application architecture, frontend-backend communication, and core UI components. The Screenpipe desktop client is built as a Tauri 2.x application combining a Rust backend with a Next.js static-export frontend.

For the application startup sequence and embedded server lifecycle, see [Application Lifecycle & Server](#3.1). For window creation and overlay management, see [Window Management & Overlays](#3.2). For the Timeline component, see [Timeline & Rewind](#3.3). For search and filtering, see [Search & Filtering](#3.4). For settings persistence, see [Settings & Configuration](#3.5). For global shortcuts, see [Global Shortcuts](#3.6). For the system tray, see [System Tray & Notifications](#3.7). For onboarding and health monitoring, see [Onboarding & Health](#3.8). For account management, see [Account & Billing](#3.9). For diagnostics and feedback, see [Diagnostics & Feedback](#3.10).

---

## Technology Stack

The desktop app resides under `apps/screenpipe-app-tauri/` and coordinates a Rust Tauri process alongside a Next.js static export frontend served via Tauri's custom protocol handler.

| Component | Technology | Version / Details |
|---|---|---|
| Desktop framework | Tauri | 2.x [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:28-38]() |
| Rust async runtime | tokio | 1.x [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:78-79]() |
| Frontend framework | Next.js (static export) | App Router [apps/screenpipe-app-tauri/app/layout.tsx:1-1]() |
| IPC binding generator | tauri-specta | [apps/screenpipe-app-tauri/lib/utils/tauri.ts:5-5]() |
| Settings persistence | tauri-plugin-store | [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:49-49]() |
| Embedded recording engine | screenpipe-engine | Local crate [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:132-132]() |

Sources: [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:17-132](), [apps/screenpipe-app-tauri/lib/utils/tauri.ts:1-10](), [apps/screenpipe-app-tauri/app/layout.tsx:1-1]()

---

## Directory Structure

```
apps/screenpipe-app-tauri/
├── app/                         # Next.js App Router pages
│   ├── layout.tsx               # Root layout for the application
│   ├── global-error.tsx         # Global error boundary
│   ├── providers.tsx            # Context providers for the app
│   └── globals.css              # Global styles
├── components/
│   ├── settings/                # Settings UI components
│   ├── ui/                      # Shadcn UI components
│   └── update-banner.tsx        # Update notification banner
├── lib/
│   ├── hooks/                   # React hooks (use-settings, use-health-check)
│   ├── utils/tauri.ts           # Auto-generated Tauri IPC bindings
│   └── analytics-id.ts          # Analytics ID management
└── src-tauri/
    ├── src/                     # Rust backend modules
    │   ├── main.rs              # App entry point and plugin registration
    │   ├── recording.rs         # Capture session and server lifecycle
    │   ├── pi.rs                # AI agent (Pi) process management
    │   ├── tray.rs              # System tray menu and status icons
    │   ├── commands.rs          # Tauri commands (IPC handlers)
    │   ├── store.rs             # Persistent settings and local state
    │   └── health.rs            # Health monitoring logic
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/main.rs:34-100](), [apps/screenpipe-app-tauri/lib/utils/tauri.ts:10-150](), [apps/screenpipe-app-tauri/app/layout.tsx:1-1](), [apps/screenpipe-app-tauri/app/global-error.tsx:1-1](), [apps/screenpipe-app-tauri/app/providers.tsx:1-1](), [apps/screenpipe-app-tauri/app/globals.css:1-1](), [apps/screenpipe-app-tauri/components/update-banner.tsx:1-1](), [apps/screenpipe-app-tauri/lib/analytics-id.ts:1-1]()

---

## Rust Backend Architecture

The Rust backend is initialized from `src-tauri/src/main.rs`. It manages distinct subsystem lifecycles: the **Server** (database, HTTP server, background tasks) and the **Capture** sessions (audio, vision, and accessibility pipelines).

### Module Reference

| Module | Key Symbols | Description |
|---|---|---|
| `recording.rs` | `spawn_screenpipe`, `stop_screenpipe` | Manages capture engine lifecycle and `LocalApiContext` for server communication. [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:11-12](), [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:32-44]() |
| `pi.rs` | `PiExecutor`, `pi_start` | Manages AI coding agent subprocesses. [apps/screenpipe-app-tauri/src-tauri/src/main.rs:121-121]() |
| `tray.rs` | `set_tray_health_icon`, `prefetch_tray_menu_data` | Renders the system tray with live status and dynamic menu options. [apps/screenpipe-app-tauri/src-tauri/src/main.rs:173-174](), [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:65-66]() |
| `commands.rs` | `log_webview_build_failure`, `install_native_timeline_bridge` | Rust-side handlers for native OS events and logging webview build failures. [apps/screenpipe-app-tauri/src-tauri/src/commands.rs:35-40](), [apps/screenpipe-app-tauri/src-tauri/src/commands.rs:30-31]() |
| `health.rs` | `start_health_check`, `get_recording_status` | Monitors engine and server health, providing status updates. [apps/screenpipe-app-tauri/src-tauri/src/main.rs:195-195](), [apps/screenpipe-app-tauri/src-tauri/src/health.rs:8-9]() |
| `store.rs` | `get_store`, `SettingsStore`, `retry_windows_store_io` | Persistent settings and local state storage with settings-loss recovery, including Windows-specific retry logic. [apps/screenpipe-app-tauri/src-tauri/src/main.rs:168-168](), [apps/screenpipe-app-tauri/src-tauri/src/store.rs:15-16](), [apps/screenpipe-app-tauri/src-tauri/src/store.rs:82-86]() |
| `server_core.rs` | `ServerCore`, `EmbeddedServerHandle` | Manages the embedded `screenpipe-engine` server lifecycle. [apps/screenpipe-app-tauri/src-tauri/src/server_core.rs:1-1]() |
| `embedded_server.rs` | `spawn_server` | Spawns the embedded server process. [apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs:1-1]() |
| `updates.rs` | `start_update_check`, `stop_before_update` | Handles application updates, including pre-update shutdown procedures. [apps/screenpipe-app-tauri/src-tauri/src/main.rs:39-39](), [apps/screenpipe-app-tauri/src-tauri/src/updates.rs:73-73]() |
| `process_exit.rs` | `request_prepared_app_relaunch` | Manages graceful application exit and relaunch. [apps/screenpipe-app-tauri/src-tauri/src/process_exit.rs:1-1]() |

Sources: [apps/screenpipe-app-tauri/src-tauri/src/main.rs:34-154](), [apps/screenpipe-app-tauri/src-tauri/src/commands.rs:5-12](), [apps/screenpipe-app-tauri/src-tauri/src/store.rs:49-90](), [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:11-12](), [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:32-44](), [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:65-66](), [apps/screenpipe-app-tauri/src-tauri/src/health.rs:8-9](), [apps/screenpipe-app-tauri/src-tauri/src/server_core.rs:1-1](), [apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs:1-1](), [apps/screenpipe-app-tauri/src-tauri/src/updates.rs:73-73](), [apps/screenpipe-app-tauri/src-tauri/src/process_exit.rs:1-1]()

Diagram: Boot and Health Lifecycle Mapping
```mermaid
graph TD
    subgraph "Rust Backend [apps/screenpipe-app-tauri/src-tauri/src]"
        Main["main.rs"]
        EmbeddedServer["embedded_server.rs"]
        ServerCore["server_core.rs"]
        Recording["recording.rs"]
        Health["health.rs"]
        Tray["tray.rs"]
    end

    subgraph "Boot Phases [health.rs]"
        Starting["starting"]
        Migrating["migrating_database"]
        BuildingAudio["building_audio"]
        Ready["ready"]
    end

    Main -->|"Initializes"| EmbeddedServer
    EmbeddedServer -->|"Spawns"| ServerCore
    ServerCore -->|"Manages"| Recording
    Recording -->|"Reports status"| Health
    Health -->|"Emits events"| Starting
    Health -->|"Emits events"| Migrating
    Health -->|"Emits events"| BuildingAudio
    Health -->|"Emits events"| Ready
    Tray -->|"Polls status"| Health
    Ready -->|"Enables UI"| Tray
```
Sources: [apps/screenpipe-app-tauri/src-tauri/src/main.rs:116-118](), [apps/screenpipe-app-tauri/src-tauri/src/main.rs:195-195](), [apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs:1-1](), [apps/screenpipe-app-tauri/src-tauri/src/server_core.rs:1-1](), [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:11-12]()

---

## Frontend-Backend IPC Communication

Frontend-to-backend communication uses Tauri commands exposed via `tauri-specta` bindings located in `lib/utils/tauri.ts`.

### Command & Event Mapping

| TypeScript Call | Rust Handler | Description |
|---|---|---|
| `commands.getMediaFile(path)` | `get_media_file` | Reads local capture files as base64 with retry logic. [apps/screenpipe-app-tauri/src-tauri/src/main.rs:198-198]() |
| `commands.piStart(payload)` | `pi_start` | Spawns a new Pi agent subprocess. [apps/screenpipe-app-tauri/lib/utils/tauri.ts:197-199]() |
| `commands.calendarAuthorize()` | `calendar_authorize` | Requests macOS calendar permissions. [apps/screenpipe-app-tauri/lib/utils/tauri.ts:68-70]() |
| `commands.bunCheck()` | `bun_check` | Locates bundled Bun binary for agent execution. [apps/screenpipe-app-tauri/lib/utils/tauri.ts:56-58]() |
| `commands.applyEnterpriseUiVisibility()`| `apply_enterprise_ui_visibility` | Reconciles UI visibility with enterprise policy. [apps/screenpipe-app-tauri/lib/utils/tauri.ts:35-37]() |
| `commands.testOpenaiCompatibleTranscription()` | `test_openai_compatible_transcription` | Verifies OpenAI-compatible transcription endpoint. [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:83-83]() |
| `commands.awaitSafeRestart()` | `await_safe_restart` | Frontend gate for safe restarts during updates. [apps/screenpipe-app-tauri/lib/utils/tauri.ts:44-46]() |
| `commands.setTrayHealthIcon()` | `set_tray_health_icon` | Sets system tray icon based on health status. [apps/screenpipe-app-tauri/src-tauri/src/main.rs:173-173]() |

Sources: [apps/screenpipe-app-tauri/lib/utils/tauri.ts:10-250](), [apps/screenpipe-app-tauri/src-tauri/src/main.rs:158-200](), [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:83-83]()

Diagram: Settings Persistence and Recovery Flow
```mermaid
graph TD
    subgraph "Frontend [Next.js]"
        Hook["use-settings.tsx"]
        SettingsWriteQueue["settings-write-queue.ts"]
    end

    subgraph "Rust Backend [store.rs]"
        TauriStorePlugin["tauri-plugin-store"]
        SettingsStoreStruct["SettingsStore"]
        RetryWindowsStoreIO["retry_windows_store_io"]
    end

    subgraph "Disk Storage"
        StoreBin["store.bin"]
    end

    Hook -->|"Updates settings"| SettingsWriteQueue
    SettingsWriteQueue -->|"Batches writes"| TauriStorePlugin
    TauriStorePlugin -->|"Delegates to"| SettingsStoreStruct
    SettingsStoreStruct -->|"Calls"| RetryWindowsStoreIO
    RetryWindowsStoreIO -->|"Persists"| StoreBin
```
Sources: [apps/screenpipe-app-tauri/src-tauri/src/store.rs:49-100](), [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:9-15](), [apps/screenpipe-app-tauri/components/settings/settings-write-queue.ts:1-1]()

---

## Child UI Areas & Subsystems

Refer to the child pages for deep-dive technical specifications on each subsystem:
- [Application Lifecycle & Server](#3.1)
- [Window Management & Overlays](#3.2)
- [Timeline & Rewind](#3.3)
- [Search & Filtering](#3.4)
- [Settings & Configuration](#3.5)
- [Global Shortcuts](#3.6)
- [System Tray & Notifications](#3.7)
- [Onboarding & Health](#3.8)
- [Account & Billing](#3.9)
- [Diagnostics & Feedback](#3.10)

---

# Page: Application Lifecycle & Server

# Application Lifecycle & Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/settings/general-settings.tsx](apps/screenpipe-app-tauri/components/settings/general-settings.tsx)
- [apps/screenpipe-app-tauri/components/settings/privacy-section.tsx](apps/screenpipe-app-tauri/components/settings/privacy-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/recording-settings.tsx](apps/screenpipe-app-tauri/components/settings/recording-settings.tsx)
- [apps/screenpipe-app-tauri/components/update-banner.tsx](apps/screenpipe-app-tauri/components/update-banner.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx](apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx)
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

</details>



## Purpose and Scope

This document covers the Tauri desktop application's entry point (`main.rs`), the embedded screenpipe server initialization and lifecycle, the `RecordingState` for managing capture and server components, health monitoring, and the boot phase tracking system. It details how the application transitions from a fresh boot to a fully operational 24/7 recording state, including safety mechanisms for settings recovery and server restarts.

---

## Application Entry Point

The Tauri application starts in `apps/screenpipe-app-tauri/src-tauri/src/main.rs`. The `main` function performs the following initialization sequence:

1.  **Logging Setup**: Configures `tracing-subscriber` with a `RollingFileAppender` [apps/screenpipe-app-tauri/src-tauri/src/main.rs:33-34]() and platform-specific targets like `OsLogger` for macOS [apps/screenpipe-app-tauri/src-tauri/src/main.rs:38](). The `LOG_FILTER` constant [apps/screenpipe-app-tauri/src-tauri/src/main.rs:42]() defines the default log levels for various modules.
2.  **Sentry Initialization**: Initializes crash reporting with `sentry::init` [apps/screenpipe-app-tauri/src-tauri/src/main.rs:198]().
3.  **Settings Recovery**: Before the Tauri store plugin opens the settings file, `read_startup_store` [apps/screenpipe-app-tauri/src-tauri/src/store.rs:141-152]() performs checks to ensure the store is readable and handles encryption via `screenpipe_vault` [apps/screenpipe-app-tauri/src-tauri/src/store.rs:143-147](). On Windows, retry logic handles file access contention [apps/screenpipe-app-tauri/src-tauri/src/store.rs:82-109]() and permission resets [apps/screenpipe-app-tauri/src-tauri/src/store.rs:155-180]().
4.  **Tauri Builder**: Constructs the app runtime with Tauri plugins and capabilities.
5.  **State Management**: Injects `RecordingState`, which holds the long-lived server core and togglable capture sessions [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:7-22]().
6.  **Setup Hook**: Executes tray setup [apps/screenpipe-app-tauri/src-tauri/src/tray.rs](), shortcut registration [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs](), and health checks [apps/screenpipe-app-tauri/src-tauri/src/health.rs]().

**Application Startup Flow (Code Entity Mapping)**

```mermaid
graph TB
    subgraph NaturalLanguage["System Initialization"]
        A["App Boot Process"]
        B["Settings & Store Validation"]
        C["Logging & Telemetry Setup"]
        D["Server & State Binding"]
    end

    subgraph CodeSpace["Code Entities"]
        Main["main() in main.rs"]
        Store["read_startup_store() in store.rs"]
        Tracing["tracing_subscriber in main.rs"]
        State["RecordingState in recording.rs"]
        Spawn["spawn_screenpipe() in recording.rs"]
    end

    A --> Main
    B --> Store
    C --> Tracing
    D --> State
    State --> Spawn
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/main.rs:19-42](), [apps/screenpipe-app-tauri/src-tauri/src/store.rs:82-152](), [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:7-22]()

---

## Embedded Server & Recording State

Screenpipe manages two independent lifecycles within the `RecordingState` struct [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:7-22]():

1.  **Server Core**: (DB, HTTP API, Pipes, Secrets) Started once and lives until the app quits. Managed by `ServerCore` [apps/screenpipe-app-tauri/src-tauri/src/server_core.rs]().
2.  **Capture Session**: (Vision, Audio, UI events) Can be toggled without restarting the server. Managed by `CaptureSession` [apps/screenpipe-app-tauri/src-tauri/src/capture_session.rs]().

### RecordingState Structure

```rust
pub struct RecordingState {
    pub server: Arc<Mutex<Option<ServerCore>>>,
    pub capture: Arc<Mutex<Option<CaptureSession>>>,
    pub is_starting: Arc<AtomicBool>,
    pub last_spawn_epoch: Arc<AtomicU64>,
}
```

**Key Components**

| Component | Role | Location |
| :--- | :--- | :--- |
| `ServerCore` | Manages `DatabaseManager`, Axum `Router`, and background workers. | [crates/screenpipe-engine/src/server.rs:166-175]() |
| `CaptureSession` | Orchestrates `VisionManager`, `AudioManager`, and UI recording. | [apps/screenpipe-app-tauri/src-tauri/src/capture_session.rs]() |
| `spawn_screenpipe` | Validates configuration and initializes `ServerCore` and `CaptureSession`. | [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:185]() |
| `LocalApiContext` | Holds the resolved `api_key` and `port` for frontend communication. | [apps/screenpipe-app-tauri/src-tauri/src/recording.rs]() |

**Server Component Interaction**

```mermaid
graph LR
    subgraph "RecordingState [recording.rs]"
        SC["ServerCore [server_core.rs]"]
        CS["CaptureSession [capture_session.rs]"]
    end
    
    Tauri["Tauri Commands [commands.rs]"] -->|invoke| SS["spawn_screenpipe [recording.rs]"]
    SS --> SC
    SS --> CS
    
    SC --> DB["DatabaseManager [screenpipe_db]"]
    SC --> AX["Router [axum]"]
    CS --> VM["VisionManager [screenpipe_engine]"]
    CS --> AM["AudioManager [screenpipe_audio]"]
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:7-187](), [crates/screenpipe-engine/src/server.rs:166-175]()

---

## Health Monitoring & Boot Phases

Because the HTTP server only binds after DB migrations and audio initialization, a standard `/health` endpoint is unreachable during startup. Screenpipe uses a "Boot Phase" system to track progress.

### Boot Phases

The system tracks phases via `BOOT_PHASE` [apps/screenpipe-app-tauri/src-tauri/src/health.rs]():
*   `idle`: Not starting.
*   `starting`: Initialization begun.
*   `migrating_database`: Running SQL migrations.
*   `building_audio`: Initializing Whisper/Deepgram engines.
*   `starting_pipes`: Loading and executing pipelines.
*   `ready`: HTTP server bound and listening.
*   `error`: Startup failed.

### Health Polling Loop

`start_health_check` runs a background loop that:
1.  Checks `RecordingStatus` [apps/screenpipe-app-tauri/src-tauri/src/health.rs]().
2.  Polls the local API context via `get_recording_status` [apps/screenpipe-app-tauri/src-tauri/src/health.rs]().
3.  Updates the system tray icon based on health state [apps/screenpipe-app-tauri/src-tauri/src/tray.rs]().

**Health Check Logic & Code Mapping**

```mermaid
sequenceDiagram
    participant H as "start_health_check [health.rs]"
    participant B as "BOOT_PHASE [health.rs]"
    participant S as "health_check_handler [server.rs]"
    participant T as "set_tray_health_icon [commands.rs]"

    H->>B: "Read current boot phase"
    alt phase == "migrating_database"
        H->>T: "Set status Starting / Yellow"
    else phase == "ready"
        H->>S: "GET /health"
        S-->>H: "200 OK (HealthCheckResponse)"
        H->>T: "Set status Recording / Green"
    else timeout or error
        H->>T: "Set status Error / Red"
    end
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/health.rs](), [crates/screenpipe-engine/src/server.rs](), [apps/screenpipe-app-tauri/src-tauri/src/commands.rs]()

---

## Recording State Management & Recovery

The application includes circuit breakers and retry logic to handle persistent database or audio backend failures during runtime.

### Shutdown & Restart Gate

Every code path leading to process termination or relaunch passes through safety gates to ensure `ServerCore` reaches a safe state before termination, preventing segfaults in native libraries [apps/screenpipe-app-tauri/src-tauri/src/updates.rs]().

Sources: [apps/screenpipe-app-tauri/src-tauri/src/updates.rs]()

---

## Tray & UI Synchronization

The tray menu [apps/screenpipe-app-tauri/src-tauri/src/tray.rs]() reflects the real-time state of the server and provides quick controls.

*   **Menu Data Prefetch**: `prefetch_tray_menu_data` [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:65-163]() gathers settings, shortcuts, and permission statuses off the main thread to prevent UI lag.
*   **Pause Management**: Supports manual pause and timed pause with an auto-resume timer [apps/screenpipe-app-tauri/src-tauri/src/tray.rs]()

Sources: [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:65-163]()

---

# Page: Window Management & Overlays

# Window Management & Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/app/search/page.test.tsx](apps/screenpipe-app-tauri/app/search/page.test.tsx)
- [apps/screenpipe-app-tauri/app/search/page.tsx](apps/screenpipe-app-tauri/app/search/page.tsx)
- [apps/screenpipe-app-tauri/app/shortcut-reminder/page.test.tsx](apps/screenpipe-app-tauri/app/shortcut-reminder/page.test.tsx)
- [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx](apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/enterprise-license-prompt.test.tsx](apps/screenpipe-app-tauri/components/__tests__/enterprise-license-prompt.test.tsx)
- [apps/screenpipe-app-tauri/components/enterprise-license-prompt.tsx](apps/screenpipe-app-tauri/components/enterprise-license-prompt.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-transition.test.tsx](apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-transition.test.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-transition.tsx](apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-transition.tsx)
- [apps/screenpipe-app-tauri/components/settings/meeting-apps-picker.tsx](apps/screenpipe-app-tauri/components/settings/meeting-apps-picker.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/history-swipe-navigation.spec.ts](apps/screenpipe-app-tauri/e2e/specs/history-swipe-navigation.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/meeting-apps-picker.spec.ts](apps/screenpipe-app-tauri/e2e/specs/meeting-apps-picker.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/meeting-summary-recovery.spec.ts](apps/screenpipe-app-tauri/e2e/specs/meeting-summary-recovery.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/zz-enterprise-license-prompt.spec.ts](apps/screenpipe-app-tauri/e2e/specs/zz-enterprise-license-prompt.spec.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-enterprise-policy.test.tsx](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-enterprise-policy.test.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts](apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/policy.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/policy.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/headless.rs](apps/screenpipe-app-tauri/src-tauri/src/headless.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/native_overlay_win.rs](apps/screenpipe-app-tauri/src-tauri/src/native_overlay_win.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/native_shortcut_reminder.rs](apps/screenpipe-app-tauri/src-tauri/src/native_shortcut_reminder.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/overlay_health.rs](apps/screenpipe-app-tauri/src-tauri/src/overlay_health.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs](apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/first_responder.rs](apps/screenpipe-app-tauri/src-tauri/src/window/first_responder.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/focus.rs](apps/screenpipe-app-tauri/src-tauri/src/window/focus.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/gesture.rs](apps/screenpipe-app-tauri/src-tauri/src/window/gesture.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/mod.rs](apps/screenpipe-app-tauri/src-tauri/src/window/mod.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/panel.rs](apps/screenpipe-app-tauri/src-tauri/src/window/panel.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/show.rs](apps/screenpipe-app-tauri/src-tauri/src/window/show.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs](apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs)
- [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift](apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift)
- [crates/screenpipe-overlay-win/src/actions.rs](crates/screenpipe-overlay-win/src/actions.rs)
- [crates/screenpipe-overlay-win/src/layout.rs](crates/screenpipe-overlay-win/src/layout.rs)
- [crates/screenpipe-overlay-win/src/preview.rs](crates/screenpipe-overlay-win/src/preview.rs)
- [crates/screenpipe-overlay-win/src/render.rs](crates/screenpipe-overlay-win/src/render.rs)
- [crates/screenpipe-overlay-win/src/state.rs](crates/screenpipe-overlay-win/src/state.rs)
- [crates/screenpipe-overlay-win/src/transcript.rs](crates/screenpipe-overlay-win/src/transcript.rs)
- [crates/screenpipe-overlay-win/src/window.rs](crates/screenpipe-overlay-win/src/window.rs)
- [docs/pr-assets/transcript-scroll-windows/01-following-latest.png](docs/pr-assets/transcript-scroll-windows/01-following-latest.png)
- [docs/pr-assets/transcript-scroll-windows/02-wheel-up-reading.png](docs/pr-assets/transcript-scroll-windows/02-wheel-up-reading.png)
- [docs/pr-assets/transcript-scroll-windows/03-repeated-show-still-reading.png](docs/pr-assets/transcript-scroll-windows/03-repeated-show-still-reading.png)
- [docs/pr-assets/transcript-scroll-windows/04-roll-and-partial-still-reading.png](docs/pr-assets/transcript-scroll-windows/04-roll-and-partial-still-reading.png)
- [docs/pr-assets/transcript-scroll-windows/05-hide-reopen-flushes-latest.png](docs/pr-assets/transcript-scroll-windows/05-hide-reopen-flushes-latest.png)

</details>



This page details the window management system in the Screenpipe desktop application, including window types, Tauri bridge mechanics, macOS `NSPanel` overlay modes, Win32 overlay support on Windows, click-through configuration, focus management, window lifecycle, and enterprise UI policy enforcement.

Sources: [apps/screenpipe-app-tauri/src-tauri/src/window/show.rs:1-122](), [apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs:1-23](), [apps/screenpipe-app-tauri/src-tauri/src/window/mod.rs:56-91]()

---

## 1. Window Types & Identifiers

The application defines its window taxonomy through the `RewindWindowId` enum and the serialized `ShowRewindWindow` commands, mapping logical windows to explicit Tauri webview labels, minimum dimensions, and default window titles.

```mermaid
graph TB
    subgraph "Natural Language Space"
        N_Main["Main Timeline Window"]
        N_Home["Settings & Dashboard"]
        N_Search["Floating Search Bar"]
        N_Onboarding["First-Run Wizard"]
        N_Chat["AI Memory Chat"]
    end

    subgraph "Code Entity Space"
        RWI["RewindWindowId enum<br/>[apps/screenpipe-app-tauri/src-tauri/src/window/show.rs:71-78]()"]
        SRW["ShowRewindWindow enum<br/>[apps/screenpipe-app-tauri/src-tauri/src/window/show.rs:171-179]()"]
        
        RWI -->|"maps label()"| L_Main["'main' (800x600)"]
        RWI -->|"maps label()"| L_Home["'home' (800x600)"]
        RWI -->|"maps label()"| L_Search["'search' (400x56)"]
        RWI -->|"maps label()"| L_Onboarding["'onboarding' (450x500)"]
        RWI -->|"maps label()"| L_Chat["'chat' (600x750)"]
        
        SRW -->|"variant"| RWI
    end

    N_Main -.-> RWI
    N_Home -.-> RWI
    N_Search -.-> RWI
    N_Onboarding -.-> RWI
    N_Chat -.-> RWI
```

| Window Type | Label | Min Size | Purpose |
|-------------|-------|----------|---------|
| `Main` | `main` | 800×600 | Timeline view with frame navigation |
| `Home` | `home` | 800×600 | Main application dashboard and settings |
| `Search` | `search` | 400×56 | Floating search bar interface |
| `Onboarding`| `onboarding`| 450×500 | First-time setup wizard |
| `Chat` | `chat` | 600×750 | Standalone AI memory chat interface |
| `PermissionRecovery` | `permission-recovery` | 500×580 | Guided OS permission fixing UI |

Sources: [apps/screenpipe-app-tauri/src-tauri/src/window/show.rs:71-147]()

---

## 2. macOS Implementation: NSPanel & Focus Management

On macOS, Screenpipe uses `NSPanel` via the `tauri-nspanel` crate to render floating windows that persist across fullscreen spaces and desktops without activating the application context or stealing focus from the frontmost app.

### NSPanel Configuration & Gated Placement
When panels are initialized or shown, behavior flags are applied via `GatedPanelPlacement`:
1. **Always on Top & Spaces**: Panels are assigned floating window levels (e.g., level `1001`) with `NSWindowCollectionBehaviorCanJoinAllSpaces`, `NSWindowCollectionBehaviorMoveToActiveSpace`, and `NSWindowCollectionBehaviorFullScreenAuxiliary` [apps/screenpipe-app-tauri/src-tauri/src/window/mod.rs:119-152]().
2. **Non-Intrusive E2E Support**: In end-to-end test runs (`--features e2e`), windows are automatically gated via `SCREENPIPE_E2E_NON_INTRUSIVE` environment checks. Levels are dropped below normal to prevent the test suite from obscuring the host desktop [apps/screenpipe-app-tauri/src-tauri/src/window/mod.rs:74-80](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:22-31]().
3. **Chat Panel Layering**: The `apply_chat_panel_on_top` function manages the chat panel's level and the `NonActivatingPanel` style mask bit (`128`) dynamically [apps/screenpipe-app-tauri/src-tauri/src/window/show.rs:41-68]().

### Focus & First Responder Handling
- **Activation Gate**: `focus_window()` checks `window_activation_allowed()` before calling `window.set_focus()`, preventing unwanted window server focus shifts [apps/screenpipe-app-tauri/src-tauri/src/window/mod.rs:98-107]().
- **First Responder**: `make_webview_first_responder` binds native webview focus directly to the underlying `WKWebView` instance to ensure mouse and gesture routing [apps/screenpipe-app-tauri/src-tauri/src/window/first_responder.rs:1-15]().

Sources: [apps/screenpipe-app-tauri/src-tauri/src/window/show.rs:41-68](), [apps/screenpipe-app-tauri/src-tauri/src/window/mod.rs:74-152](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:22-50]()

---

## 3. Windows Implementation: Win32 Overlays & Click-Through

On Windows, overlay behavior and click-through mechanics are controlled directly through Win32 interop APIs within `windows_overlay.rs` and the `screenpipe-overlay-win` crate.

### Extended Style Management
The overlay setup routine modifies extended window styles (`GWL_EXSTYLE`) and standard styles (`GWL_STYLE`) to strip borders while enforcing topmost positioning:
- **`WS_EX_LAYERED`**: Required for transparency and pixel-level hit testing [apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs:25-30]().
- **`WS_EX_TOOLWINDOW`**: Hides the overlay from the taskbar and Alt+Tab menu [apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs:25-30]().
- **`WS_EX_TRANSPARENT`**: Implements click-through mode, forwarding all mouse messages to windows underneath [apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs:30-31]().
- **Decorations Stripping**: Explicitly clears `WS_THICKFRAME` and `WS_CAPTION` to prevent user resizing and title bar artifacts [apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs:89-101]().

```mermaid
sequenceDiagram
    participant Rust as "windows_overlay.rs"
    participant Win32 as "Win32 API"
    participant HWND as "Window Handle"

    Rust->>Win32: GetWindowLongW(hwnd, GWL_EXSTYLE)
    Win32-->>Rust: current_style
    Rust->>Win32: SetWindowLongW(hwnd, GWL_EXSTYLE, new_style | WS_EX_TRANSPARENT)
    Rust->>Win32: MonitorFromWindow(hwnd, MONITOR_DEFAULTTONEAREST)
    Win32-->>Rust: monitor_handle
    Rust->>Win32: GetMonitorInfoW(monitor_handle, &mut mi)
    Win32-->>Rust: rcMonitor (Physical RECT)
    Rust->>HWND: SetWindowPos(hwnd, HWND_TOPMOST, rcMonitor.left, rcMonitor.top, width, height, SWP_SHOWWINDOW)
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs:64-158](), [crates/screenpipe-overlay-win/src/window.rs:1-20]()

---

## 4. Native Overlays: Shortcut Reminders & Health States

Screenpipe provides native overlay components (SwiftUI panels on macOS and Direct2D DCs on Windows) for system health status, audio activity, and shortcut reminders.

### Architecture & FFI Bridging
- **Health State Propagation**: The Rust health monitoring loop updates system status via FFI functions such as `shortcut_set_health_state`, parsing payload strings formatted as `"state|detail|subsystem|action"` [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:75-96]().
- **Event Callbacks**: User actions initiated on native overlays are passed back to Rust via `shortcutSetActionCallback` [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:52-59]().
- **Layout & Hit-Testing**: The `screenpipe-overlay-win` layout engine (`layout.rs`) computes bounding boxes (`Rect`) for the collapsed pill, expanded dock, failure banners, and transcripts, performing per-pixel opacity and hit tests (`is_opaque_at`) [crates/screenpipe-overlay-win/src/layout.rs:5-166]().

Sources: [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:52-147](), [crates/screenpipe-overlay-win/src/layout.rs:82-166]()

---

## 5. Window Lifecycle, Dormancy & Enterprise Policies

Windows are managed through a single-instance reuse model and react dynamically to system dormancy and enterprise policies.

### Lifecycle & Dormant State Flow
- **Re-use Over Creation**: Showing a window calls `get_webview_window()` to fetch existing instances, falling back to `WebviewWindowBuilder` only on initial instantiation [apps/screenpipe-app-tauri/src-tauri/src/window/show.rs:143-185]().
- **Dormant & Headless Mode**: When entering headless or dormant states via `headless::request_enter()`, windows are destroyed or suppressed according to enterprise UI visibility policies and user preferences [apps/screenpipe-app-tauri/src-tauri/src/headless.rs:25-67]().
- **Enterprise Policy Reconciliation**: Tray icons, shortcut registration, and window visibility are continually reconciled against managed enterprise configurations [apps/screenpipe-app-tauri/src-tauri/src/headless.rs:138-143]().

```mermaid
graph TD
    subgraph "Lifecycle & Policy Execution"
        Req["Show Window Request"] --> Check{Window Exists?}
        Check -->|Yes| ShowExisting["window.show() & focus_window()"]
        Check -->|No| Build["WebviewWindowBuilder::build()"]
        
        Build --> ApplyStyle["Apply Theme & Enterprise Policy"]
        ApplyStyle --> RegisterEvents["Register Tauri Listeners"]
        
        Headless["headless::request_enter()"] --> CheckDormant{UI Dormant?}
        CheckDormant -->|Yes| Unregister["Unregister Global Shortcuts & Destroy Windows"]
        CheckDormant -->|No| NormalRun["Maintain Active Webviews"]
    end
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/window/show.rs:143-200](), [apps/screenpipe-app-tauri/src-tauri/src/headless.rs:41-148]()

---

# Page: Timeline & Rewind

# Timeline & Rewind

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/app/shortcut-reminder/use-overlay-data.ts](apps/screenpipe-app-tauri/app/shortcut-reminder/use-overlay-data.ts)
- [apps/screenpipe-app-tauri/components/conversation-bubble.tsx](apps/screenpipe-app-tauri/components/conversation-bubble.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/particle-stream.tsx](apps/screenpipe-app-tauri/components/onboarding/particle-stream.tsx)
- [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx](apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx)
- [apps/screenpipe-app-tauri/components/rewind/hooks/__tests__/use-live-text.test.tsx](apps/screenpipe-app-tauri/components/rewind/hooks/__tests__/use-live-text.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/hooks/use-date-navigation.ts](apps/screenpipe-app-tauri/components/rewind/hooks/use-date-navigation.ts)
- [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts](apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts)
- [apps/screenpipe-app-tauri/components/rewind/hooks/use-scroll-zoom.ts](apps/screenpipe-app-tauri/components/rewind/hooks/use-scroll-zoom.ts)
- [apps/screenpipe-app-tauri/components/rewind/hooks/use-timeline-filters.ts](apps/screenpipe-app-tauri/components/rewind/hooks/use-timeline-filters.ts)
- [apps/screenpipe-app-tauri/components/rewind/native-timeline-attach.test.tsx](apps/screenpipe-app-tauri/components/rewind/native-timeline-attach.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/native-timeline.test.tsx](apps/screenpipe-app-tauri/components/rewind/native-timeline.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx](apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline.tsx](apps/screenpipe-app-tauri/components/rewind/timeline.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/app-context-popover.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/app-context-popover.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/audio-transcript.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/audio-transcript.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/subtitle-bar.test.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/subtitle-bar.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/subtitle-bar.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/subtitle-bar.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/timeline-controls.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/timeline-controls.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/timeline.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/timeline.tsx)
- [apps/screenpipe-app-tauri/components/speaker-assign-popover.tsx](apps/screenpipe-app-tauri/components/speaker-assign-popover.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/search/search-bugs-4645.spec.ts](apps/screenpipe-app-tauri/e2e/specs/search/search-bugs-4645.spec.ts)
- [apps/screenpipe-app-tauri/lib/actions/get-start-date.ts](apps/screenpipe-app-tauri/lib/actions/get-start-date.ts)
- [apps/screenpipe-app-tauri/lib/actions/has-frames-date.ts](apps/screenpipe-app-tauri/lib/actions/has-frames-date.ts)
- [apps/screenpipe-app-tauri/lib/api.ts](apps/screenpipe-app-tauri/lib/api.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/timeline-store-logic.test.ts](apps/screenpipe-app-tauri/lib/hooks/__tests__/timeline-store-logic.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/timeline-frame-merge.ts](apps/screenpipe-app-tauri/lib/hooks/timeline-frame-merge.ts)
- [apps/screenpipe-app-tauri/lib/hooks/timeline-frame-navigation.ts](apps/screenpipe-app-tauri/lib/hooks/timeline-frame-navigation.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-current-frame.tsx](apps/screenpipe-app-tauri/lib/hooks/use-current-frame.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-health-check.tsx](apps/screenpipe-app-tauri/lib/hooks/use-health-check.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-meetings.tsx](apps/screenpipe-app-tauri/lib/hooks/use-meetings.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx](apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx)
- [apps/screenpipe-app-tauri/scripts/test-timeline.sh](apps/screenpipe-app-tauri/scripts/test-timeline.sh)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/Cargo.toml](apps/screenpipe-app-tauri/src-tauri/livetext-stress/Cargo.toml)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/frame-scope.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/frame-scope.rs)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/interactive.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/interactive.rs)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/window-scope.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/window-scope.rs)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/main.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/main.rs)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/swift/support.swift](apps/screenpipe-app-tauri/src-tauri/livetext-stress/swift/support.swift)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/tests/stress.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/tests/stress.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs](apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/livetext.rs](apps/screenpipe-app-tauri/src-tauri/src/livetext.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/livetext_ffi.rs](apps/screenpipe-app-tauri/src-tauri/src/livetext_ffi.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/native_timeline.rs](apps/screenpipe-app-tauri/src-tauri/src/native_timeline.rs)
- [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift](apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineAPI.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineAPI.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineAudioPlayer.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineAudioPlayer.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineCore.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineCore.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineLiveText.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineLiveText.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineModels.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineModels.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineScrubberView.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineScrubberView.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViews.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViews.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_interaction_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_interaction_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_media_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_media_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_performance_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_performance_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_render_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_render_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_stream_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_stream_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_tests.swift)
- [crates/screenpipe-db/src/migrations/20260818133000_activity_ledger_query_indexes.sql](crates/screenpipe-db/src/migrations/20260818133000_activity_ledger_query_indexes.sql)
- [crates/screenpipe-engine/benches/alloc_counter.rs](crates/screenpipe-engine/benches/alloc_counter.rs)
- [crates/screenpipe-engine/benches/hot_frame_cache.rs](crates/screenpipe-engine/benches/hot_frame_cache.rs)
- [crates/screenpipe-engine/src/hot_frame_cache.rs](crates/screenpipe-engine/src/hot_frame_cache.rs)
- [crates/screenpipe-engine/src/routes/streaming.rs](crates/screenpipe-engine/src/routes/streaming.rs)
- [docs/pr-assets/timeline-workflows-switch/workflows-browser-preview.png](docs/pr-assets/timeline-workflows-switch/workflows-browser-preview.png)

</details>



This page documents the Timeline & Rewind feature of the Screenpipe desktop application: the interactive history viewer that lets users scroll through captured screen activity, search content, replay audio, and send context to AI. Coverage includes the React component tree, client-side state management hooks, WebSocket streaming internals, frame loading strategies, and the macOS native Live Text integration.

For the underlying capture pipeline that produces frames, see [Data Capture Pipeline](2.2). For the REST API endpoints used by the frontend, see [HTTP API](5.2). For the Tauri window management that shows and hides the Timeline window, see [Window Management & Overlays](3.2).

---

## 1. Component Architecture & Code Topology

The entry point is the `Timeline` default export in `apps/screenpipe-app-tauri/components/rewind/timeline.tsx`. It coordinates the WebSocket data stream, filter logic, and navigation state.

### Code Entity Mapping Diagram
The following diagram bridges natural language subsystem names to their corresponding code entities in the Screenpipe codebase:

```mermaid
graph TD
    TimelineComponent[""Timeline Component (timeline.tsx)""] --> TimelineStore[""useTimelineStore (use-timeline-store.tsx)""]
    TimelineComponent --> CurrentFrame[""CurrentFrameTimeline (current-frame-timeline.tsx)""]
    TimelineComponent --> Slider[""TimelineSlider (timeline/timeline.tsx)""]
    TimelineComponent --> Controls[""TimelineControls (timeline-controls.tsx)""]
    TimelineComponent --> Transcript[""AudioTranscript (audio-transcript.tsx)""]
    TimelineComponent --> ContextPopover[""AppContextPopover (app-context-popover.tsx)""]
    
    CurrentFrame --> FrameLoading[""useFrameLoading Hook""]
    CurrentFrame --> LiveText[""useLiveText Hook (use-live-text.ts)""]
    LiveText --> SwiftBridge[""livetext_bridge.swift""]
    
    Slider --> FrameImageLoader[""FrameImageLoader (TimelineViewModel.swift)""]
```
Sources: [apps/screenpipe-app-tauri/components/rewind/timeline.tsx:110-165](), [apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx:89-130](), [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx:137-186]()

**Timeline component tree:**

```mermaid
graph TD
    T["Timeline\n(rewind/timeline.tsx)"]

    T --> CFT["CurrentFrameTimeline\n(rewind/current-frame-timeline.tsx)"]
    T --> TS["TimelineSlider\n(timeline/timeline.tsx)"]
    T --> TC["TimelineControls\n(timeline/timeline-controls.tsx)"]
    T --> SB["SubtitleBar\n(timeline/subtitle-bar.tsx)"]
    T --> AT["AudioTranscript\n(timeline/audio-transcript.tsx)"]
    T --> SM["SearchModal\n(rewind/search-modal.tsx)"]

    TS --> ACP["AppContextPopover\n(timeline/app-context-popover.tsx)"]
    TS --> TTT["TimelineTagToolbar\n(timeline/timeline-tag-toolbar.tsx)"]

    CFT --> TO["TextOverlay\n(text-overlay.tsx)"]
    CFT --> STL["SelectableTextLayer\n(selectable-text-layer.tsx)"]
    CFT --> ROO["RegionOcrOverlay\n(rewind/region-ocr-overlay.tsx)"]
```
Sources: [apps/screenpipe-app-tauri/components/rewind/timeline.tsx:9-33]()

---

## 2. State Management & WebSocket Streaming

Screenpipe uses a hybrid state approach combining **Zustand** for cross-component persistence and **Custom Hooks** for local feature logic.

### useTimelineStore (Zustand)
Located in `apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx`, this store manages the global timeline state, including frame buffers, caching, and WebSocket connection health.

- **Frame Batching:** Uses a `frameBuffer` and `FLUSH_INTERVAL_MS` (500ms) to batch incoming WebSocket frames, reducing re-renders from 68 down to ~3-5 updates [apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx:23-27]().
- **Persistence & Caching:** Implements `loadFromCache` to pull frames from local storage (`loadCachedFrames`, `saveFramesToCache`) for instant UI hydration on startup, with debounced cache saves (`CACHE_SAVE_DEBOUNCE_MS`) [apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx:11-13](), [apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx:85-88]().
- **Liveness Watchdog:** Implements `livenessTimer` and `evaluateTimelineLiveness` to detect "zombie" WebSockets that look open to JavaScript but are dead after machine sleep/wake cycles [apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx:65-78]().
- **Navigation Sync:** Tracks `pendingNavigation` to coordinate jumps across different dates when frames are still loading [apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx:108-110]().

### Feature Hooks Summary
| Hook | Module | Responsibility |
|------|--------|----------------|
| `useCurrentFrame` | `lib/hooks/use-current-frame` | Syncs `currentIndex` with the active frame object. |
| `useTimelineData` | `lib/hooks/use-timeline-data` | Manages the WebSocket lifecycle and historical data fetching. |
| `useLiveText` | `rewind/hooks/use-live-text` | Orchestrates macOS VisionKit analysis and click guards. |
| `useFrameLoading` | `rewind/hooks/use-frame-loading` | Decides between video seek and HTTP JPEG fallback. |
| `useAudioPlayback` | `lib/hooks/use-audio-playback` | Controls audio chunk playback synced to frame timestamps. |
| `useScrollZoom` | `rewind/hooks/use-scroll-zoom` | Manages trackpad/mousewheel navigation and zoom scaling. |

Sources: [apps/screenpipe-app-tauri/components/rewind/timeline.tsx:15-32](), [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx:21-26](), [apps/screenpipe-app-tauri/lib/hooks/use-timeline-store.tsx:23-88]()

---

## 3. CurrentFrameTimeline & Frame Loading Strategies

The `CurrentFrameTimeline` component manages the primary visual display in `apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx`. It utilizes `useFrameLoading` to optimize for performance versus accuracy.

### Frame Loading Architecture
```mermaid
flowchart TD
    Start["Frame Navigation Event"] --> Debounce{"Debounce (80ms)\n(0ms if arrow key)"}
    Debounce --> Mode{"Search Navigation?"}
    Mode -- "Yes" --> Fallback["HTTP Fallback\nGET /frames/:id\n(Fast JPEG via appendAuthToken)"]
    Mode -- "No" --> VideoMode{"Video Mode?"}
    VideoMode -- "Yes" --> Seek["Video Seek via AVAssetImageGenerator\n(High Quality)"]
    VideoMode -- "No" --> Fallback
    Seek -- "Error" --> Switch["Switch to Fallback"]
    Switch --> Fallback
```
- **Video Seek Mode:** Uses HTML5 Video elements or native Swift `AVAssetImageGenerator` to seek into `.mp4` chunks at specific offset indexes and frame rates [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:120-151]().
- **HTTP Fallback:** Used for instant display after a search jump (`searchNavFrame`) or when video decoding fails. Fetches a JPEG frame directly from the screenpipe server via `appendAuthToken` [apps/screenpipe-app-tauri/lib/api.ts:15-19]() [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx:97-99]().
- **OCR & Context:** Fetches accessibility tree nodes and OCR text positions to enable clickable text overlays even during video playback [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx:8-10]().

Sources: [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx:137-186](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:117-151]()

---

## 4. Live Text & macOS VisionKit Integration

Screenpipe integrates with macOS **VisionKit** (`ImageAnalyzer` and `ImageAnalysisOverlayView`) via a Swift bridge to provide native text selection, copy, and lookup directly on top of video frames [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:46-183]().

### Live Text Data Flow & Code Entity Mapping
```mermaid
graph TD
    TauriApp[""Tauri App (React frontend)""] -->|""native-timeline-attach""| RustHandler[""install_native_timeline_placement (native_actions.rs)""]
    RustHandler -->|""show_raw""| SwiftFFI[""native_timeline.rs (FFI)""]
    SwiftFFI -->|""lt_init""| SwiftBridge[""livetext_bridge.swift""]
    SwiftBridge -->|""ImageAnalysisOverlayView""| NSPanel[""NSPanel / Window Layer""]
    
    TauriApp -->|""useLiveText Hook (use-live-text.ts)""| ReactHook[""livetextAnalyze""]
    ReactHook -->|""lt_analyze""| SwiftAnalyzer[""LiveTextShared.analyzeImage""]
    SwiftAnalyzer --> VisionKit[""VisionKit ImageAnalyzer""]
    VisionKit --> Cache[""Cache LRU (cacheMap in Swift)""]
    Cache --> Overlay[""Overlay Display""]
    
    ClickGuard[""ClickGuardView (NSView)""] -->|""hitTest returns nil""| WebView[""WKWebView Interaction Preserved""]
```
- **Bridge Initialization:** `lt_init` attaches a native `ImageAnalysisOverlayView` to the Tauri NSPanel or window [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:125-135]().
- **LRU Caching:** `LiveTextShared` maintains an in-memory LRU cache of `ImageAnalysis` objects keyed by image path (capacity 30 items) to make revisiting frames instantaneous [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:99-128]().
- **Click Guards:** Because VisionKit hit regions are aggressive, Screenpipe injects `ClickGuardView` over UI regions (such as navigation bars and filter controls). It overrides `hitTest` to return `nil`, ensuring clicks pass through to the underlying `WKWebView` controls [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:38-42]().

Sources: [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:43-65](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:38-183]()

---

## 5. Audio Transcript & Meeting View

The `AudioTranscript` component in `apps/screenpipe-app-tauri/components/rewind/timeline/audio-transcript.tsx` provides a specialized view for voice data, supporting real-time interaction and historical review.

- **Conversation Bubbles:** Groups audio transcripts into left and right conversation bubbles based on `is_input` (microphone input vs. system audio) [apps/screenpipe-app-tauri/components/rewind/timeline/audio-transcript.tsx:37-42]().
- **Meeting Detection:** Automatically detects meetings and temporal audio clusters via the `useMeetings` hook [apps/screenpipe-app-tauri/components/rewind/timeline/audio-transcript.tsx:102-111]().
- **Speaker Management & Overrides:** Manages per-chunk speaker assignments and bulk speaker updates (`handleBulkSpeakerAssigned`), persisting overrides via `localFetch` to the `/raw_sql` backend [apps/screenpipe-app-tauri/components/rewind/timeline/audio-transcript.tsx:180-198]().

Sources: [apps/screenpipe-app-tauri/components/rewind/timeline/audio-transcript.tsx:37-198]()

---

## 6. AI Panel, Context Popover, & Tagging

The Timeline serves as a contextual data feeder for AI agents and automated workflows.

- **AppContextPopover:** Located in `apps/screenpipe-app-tauri/components/rewind/timeline/app-context-popover.tsx`, this popover extracts statistics (frame counts, unique windows, top URLs) and queries the `/raw_sql` endpoint for recent `ui_events` (clicks, keystrokes, clipboard actions, window focus events) during the active time window [apps/screenpipe-app-tauri/components/rewind/timeline/app-context-popover.tsx:88-105]().
- **Clipboard & Export:** Formats summary cards and transcripts for easy export or ingestion into chat agents via `showChatWithPrefill` [apps/screenpipe-app-tauri/components/rewind/timeline/app-context-popover.tsx:177-190]().

Sources: [apps/screenpipe-app-tauri/components/rewind/timeline/app-context-popover.tsx:64-190]()

---

# Page: Search & Filtering

# Search & Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/__tests__/text-overlay.test.tsx](apps/screenpipe-app-tauri/components/__tests__/text-overlay.test.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/url-detection-benchmark-data.json](apps/screenpipe-app-tauri/components/__tests__/url-detection-benchmark-data.json)
- [apps/screenpipe-app-tauri/components/__tests__/url-detection-benchmark.test.ts](apps/screenpipe-app-tauri/components/__tests__/url-detection-benchmark.test.ts)
- [apps/screenpipe-app-tauri/components/rewind/__tests__/near-viewport.test.tsx](apps/screenpipe-app-tauri/components/rewind/__tests__/near-viewport.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/__tests__/thumbnail-highlight-overlay.test.ts](apps/screenpipe-app-tauri/components/rewind/__tests__/thumbnail-highlight-overlay.test.ts)
- [apps/screenpipe-app-tauri/components/rewind/near-viewport.tsx](apps/screenpipe-app-tauri/components/rewind/near-viewport.tsx)
- [apps/screenpipe-app-tauri/components/rewind/search-modal.tsx](apps/screenpipe-app-tauri/components/rewind/search-modal.tsx)
- [apps/screenpipe-app-tauri/components/rewind/thumbnail-highlight-overlay.tsx](apps/screenpipe-app-tauri/components/rewind/thumbnail-highlight-overlay.tsx)
- [apps/screenpipe-app-tauri/components/text-overlay.tsx](apps/screenpipe-app-tauri/components/text-overlay.tsx)
- [apps/screenpipe-app-tauri/components/ui/multi-select.tsx](apps/screenpipe-app-tauri/components/ui/multi-select.tsx)
- [apps/screenpipe-app-tauri/lib/frame-thumbnails.test.ts](apps/screenpipe-app-tauri/lib/frame-thumbnails.test.ts)
- [apps/screenpipe-app-tauri/lib/frame-thumbnails.ts](apps/screenpipe-app-tauri/lib/frame-thumbnails.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-frame-text-data.test.ts](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-frame-text-data.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-keyword-search-store.test.ts](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-keyword-search-store.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-frame-text-data.ts](apps/screenpipe-app-tauri/lib/hooks/use-frame-text-data.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-keyword-search-store.tsx](apps/screenpipe-app-tauri/lib/hooks/use-keyword-search-store.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx](apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx)
- [apps/screenpipe-app-tauri/public/CHANGELOG.md](apps/screenpipe-app-tauri/public/CHANGELOG.md)
- [apps/screenpipe-app-tauri/src-tauri/src/audio_exclusions.rs](apps/screenpipe-app-tauri/src-tauri/src/audio_exclusions.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/icons.rs](apps/screenpipe-app-tauri/src-tauri/src/icons.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/server.rs](apps/screenpipe-app-tauri/src-tauri/src/server.rs)
- [apps/screenpipe-app-tauri/tsconfig.json](apps/screenpipe-app-tauri/tsconfig.json)
- [crates/screenpipe-audio/examples/exclusion_probe.rs](crates/screenpipe-audio/examples/exclusion_probe.rs)
- [crates/screenpipe-db/src/db/accessibility.rs](crates/screenpipe-db/src/db/accessibility.rs)
- [crates/screenpipe-db/src/db/elements.rs](crates/screenpipe-db/src/db/elements.rs)
- [crates/screenpipe-db/src/db/frames.rs](crates/screenpipe-db/src/db/frames.rs)
- [crates/screenpipe-db/src/db/memories.rs](crates/screenpipe-db/src/db/memories.rs)
- [crates/screenpipe-db/src/db/search.rs](crates/screenpipe-db/src/db/search.rs)
- [crates/screenpipe-db/src/db/tests.rs](crates/screenpipe-db/src/db/tests.rs)
- [crates/screenpipe-db/src/db/text_positions.rs](crates/screenpipe-db/src/db/text_positions.rs)
- [crates/screenpipe-db/src/migrations/20260616120000_speaker_filter_autocomplete_indexes.sql](crates/screenpipe-db/src/migrations/20260616120000_speaker_filter_autocomplete_indexes.sql)
- [crates/screenpipe-db/tests/audio_segment_search_test.rs](crates/screenpipe-db/tests/audio_segment_search_test.rs)
- [crates/screenpipe-db/tests/tag_autocomplete_query_test.rs](crates/screenpipe-db/tests/tag_autocomplete_query_test.rs)
- [crates/screenpipe-db/tests/timeline_frameless_audio_test.rs](crates/screenpipe-db/tests/timeline_frameless_audio_test.rs)
- [crates/screenpipe-engine/src/routes/elements.rs](crates/screenpipe-engine/src/routes/elements.rs)
- [crates/screenpipe-engine/src/routes/response_format.rs](crates/screenpipe-engine/src/routes/response_format.rs)
- [crates/screenpipe-engine/src/routes/retranscribe.rs](crates/screenpipe-engine/src/routes/retranscribe.rs)
- [crates/screenpipe-engine/tests/endpoint_test.rs](crates/screenpipe-engine/tests/endpoint_test.rs)
- [crates/screenpipe-engine/tests/tags_test.rs](crates/screenpipe-engine/tests/tags_test.rs)

</details>



The purpose and scope of this subsystem is to provide multi-modal content discovery across screen captures (OCR + accessibility trees), audio transcriptions, user input events (clicks, keystrokes, clipboard), and persistent memories. The architecture bridges the `SearchModal` desktop component, the `useKeywordSearchStore` client-side state machine, SQLite FTS5 backend search projections (`DatabaseManager::search_with_tags_ordered_projection`), and SQL-driven autocomplete hooks.

Sources: [apps/screenpipe-app-tauri/components/rewind/search-modal.tsx:76-83](), [apps/screenpipe-app-tauri/lib/hooks/use-keyword-search-store.tsx:211-221](), [crates/screenpipe-db/src/db/search.rs:147-172]()

---

## Search Modal Architecture

The `SearchModal` is the primary Tauri desktop interface for searching recorded history, triggered via global shortcuts (`Cmd+F` / `Ctrl+F`) and operating in either overlay mode or embedded settings mode. To preserve performance and webview state, the search window is kept warm in the background; closing it hides the panel and emits a reset event rather than destroying the DOM tree [apps/screenpipe-app-tauri/components/rewind/search-modal.tsx:76-83]().

Title: "Search UI Component Flow"
```mermaid
graph TB
    subgraph "SearchModal Component"
        INPUT["SearchModal Input"]
        DEBOUNCE["useDebounce query 400ms"]
        SUGGESTIONS["useSuggestions isOpen"]
        KEYWORD_STORE["useKeywordSearchStore"]
    end
    
    subgraph "Search Execution"
        SEARCH_KEYWORDS["searchKeywords query opts"]
        FTS_QUERY["FTS5 MATCH queries"]
        RAW_SQL["POST /raw_sql"]
    end
    
    subgraph "Filtering"
        FACETS["Facet Aggregations apps domains time"]
        CLIENT_FILTER["useMemo filters app domain time"]
        SPEAKER_FILTER["Speaker drill-down"]
    end
    
    subgraph "Results Display"
        GRID["Thumbnail Grid"]
        HIGHLIGHT["ThumbnailHighlightOverlay"]
        TRANSCRIPT["Audio Transcriptions"]
    end
    
    INPUT --> DEBOUNCE
    DEBOUNCE --> SEARCH_KEYWORDS
    DEBOUNCE --> RAW_SQL
    SEARCH_KEYWORDS --> KEYWORD_STORE
    KEYWORD_STORE --> GRID
    
    RAW_SQL --> FACETS
    FACETS --> CLIENT_FILTER
    CLIENT_FILTER --> GRID
    
    GRID --> HIGHLIGHT
    SUGGESTIONS --> INPUT
    
    SPEAKER_FILTER --> TRANSCRIPT
```

Sources: [apps/screenpipe-app-tauri/components/rewind/search-modal.tsx:76-83]()

---

## Multi-Modal Search Flow

The search system queries multiple storage backends in parallel through SQLite FTS5 virtual tables.

Title: "Multi-Modal FTS5 Mapping"
```mermaid
graph TB
    QUERY["debouncedQuery min 3 chars"]
    
    subgraph "FTS5 Indexes (SQL Space)"
        FRAMES_FTS["frames_fts accessibility_text"]
        OCR_FTS["ocr_text_fts text"]
        AUDIO_FTS["audio_transcriptions_fts transcription"]
        MEMORY_FTS["memories_fts content"]
    end
    
    subgraph "Search Results (Code Space)"
        OCR_RESULTS["SearchMatch[] frame_id text app_name"]
        AUDIO_RESULTS["AudioContent[] transcription speaker"]
        INPUT_RESULTS["UiEventResult[] event_type text_content"]
        MEMORY_RESULTS["MemoryContent[] content tags"]
    end
    
    QUERY --> FRAMES_FTS
    QUERY --> OCR_FTS
    QUERY --> AUDIO_FTS
    QUERY --> MEMORY_FTS
    
    FRAMES_FTS --> OCR_RESULTS
    OCR_FTS --> OCR_RESULTS
    AUDIO_FTS --> AUDIO_RESULTS
    MEMORY_FTS --> MEMORY_RESULTS
```

The `searchKeywords` action in `useKeywordSearchStore` handles input validation, debounce management, and cancellation tokens (`AbortController`) [apps/screenpipe-app-tauri/lib/hooks/use-keyword-search-store.tsx:211-221](). It filters out trivial queries, normalizes tokens, and dispatches requests to the embedded Axum server.

Sources: [apps/screenpipe-app-tauri/lib/hooks/use-keyword-search-store.tsx:211-221]()

---

## FTS5 Search Implementation

The Rust database tier implements multi-modal search via `DatabaseManager`. The core query routing is handled by `search_with_tags_ordered_projection`, which accepts filters for applications, windows, device names, time bounds, speaker identification, and tag junctions [crates/screenpipe-db/src/db/search.rs:147-172]().

| Search Parameter | Type | Role |
|------------------|------|------|
| `query` | `&str` | FTS5 match query string [crates/screenpipe-db/src/db/search.rs:125]() |
| `content_type` | `ContentType` | Filter across OCR, Audio, UI, Input, or Memory [crates/screenpipe-db/src/db/search.rs:126]() |
| `speaker_ids` | `Option<Vec<i64>>` | Restrict audio results to specific identified speakers [crates/screenpipe-db/src/db/search.rs:134]() |
| `on_screen` | `Option<bool>` | Filters accessibility tree hits to visible elements only [crates/screenpipe-db/src/db/search.rs:141]() |
| `tags` | `&[String]` | Intersect results with specific user or AI-applied tags [crates/screenpipe-db/src/db/search.rs:143]() |

Sources: [crates/screenpipe-db/src/db/search.rs:125-146](), [crates/screenpipe-db/src/db/search.rs:147-172]()

---

## Faceted Filtering & SQL Autocomplete

The search interface provides dropdown filters powered by custom autocomplete hooks. These hooks query SQLite directly through the `/raw_sql` and `/tags/autocomplete` endpoints [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:46-74](), [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:131-176]().

Title: "SQL Autocomplete Logic"
```mermaid
graph TD
    subgraph "useSqlAutocomplete(type)"
        FETCH["fetchItems()"]
        CACHE_CHECK["Check CACHE_DURATION 5m"]
    end
    
    subgraph "SQL Entity Space"
        URL_QUERY["SELECT domain FROM frames WHERE browser_url IS NOT NULL"]
        WINDOW_QUERY["SELECT app_name FROM frames GROUP BY app_name"]
        TAG_QUERY["autocomplete_tags query limit offset"]
    end
    
    FETCH --> CACHE_CHECK
    CACHE_CHECK -- "Expired" --> URL_QUERY
    CACHE_CHECK -- "Expired" --> WINDOW_QUERY
    CACHE_CHECK -- "Expired" --> TAG_QUERY
```

- **URL Domain Extraction:** The SQL query uses string manipulation functions (`SUBSTR`, `INSTR`) to parse distinct web domains out of recorded `browser_url` fields within a 7-day lookback window [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:46-74]().
- **App Ranking:** Groups frames by `app_name`, excluding internal helper processes, and sorts by frequency [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:76-83]().
- **Tag Autocomplete:** `useTagAutocomplete` caches tag distributions across screen, audio, and memories for 5 minutes [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:131-176]().

Sources: [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:46-74](), [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:76-83](), [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:131-176]()

---

## Search Highlighting & Overlay

When viewing search results, the `ThumbnailHighlightOverlay` component renders precise bounding boxes over matching text regions inside frame thumbnails [apps/screenpipe-app-tauri/components/rewind/thumbnail-highlight-overlay.tsx:28-57]().

1. **Term Filtering:** Text positions are filtered against query tokens using case-insensitive substring matching [apps/screenpipe-app-tauri/components/rewind/thumbnail-highlight-overlay.tsx:38-40]().
2. **Area Pruning:** Bounding boxes whose area exceeds 15% of the total frame are discarded to prevent full-page container nodes from obscuring thumbnails [apps/screenpipe-app-tauri/components/rewind/thumbnail-highlight-overlay.tsx:43-48]().
3. **Sorting & Capping:** Remaining matches are sorted by area ascending and sliced to the top 3 most relevant word-level boxes [apps/screenpipe-app-tauri/components/rewind/thumbnail-highlight-overlay.tsx:51-56]().
4. **Interactive Text Overlay:** The `TextOverlay` component additionally enables click-to-copy functionality and automatic URL detection over active frame renders [apps/screenpipe-app-tauri/components/text-overlay.tsx:179-187]().

Sources: [apps/screenpipe-app-tauri/components/rewind/thumbnail-highlight-overlay.tsx:28-57](), [apps/screenpipe-app-tauri/components/text-overlay.tsx:179-187]()

---

# Page: Settings & Configuration

# Settings & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/app-sidebar.window-drag.test.tsx](apps/screenpipe-app-tauri/components/app-sidebar.window-drag.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-sign-in-dialog.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-sign-in-dialog.tsx)
- [apps/screenpipe-app-tauri/components/rewind/ai-presets-selector.test.tsx](apps/screenpipe-app-tauri/components/rewind/ai-presets-selector.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/ai-presets-selector.tsx](apps/screenpipe-app-tauri/components/rewind/ai-presets-selector.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/timeline-controls.test.ts](apps/screenpipe-app-tauri/components/rewind/timeline/timeline-controls.test.ts)
- [apps/screenpipe-app-tauri/components/settings/acp-agent-picker.tsx](apps/screenpipe-app-tauri/components/settings/acp-agent-picker.tsx)
- [apps/screenpipe-app-tauri/components/settings/acp-cloud-routing.test.tsx](apps/screenpipe-app-tauri/components/settings/acp-cloud-routing.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/acp-install-gate.test.tsx](apps/screenpipe-app-tauri/components/settings/acp-install-gate.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/acp-install-gate.tsx](apps/screenpipe-app-tauri/components/settings/acp-install-gate.tsx)
- [apps/screenpipe-app-tauri/components/settings/acp-preset-connect.test.tsx](apps/screenpipe-app-tauri/components/settings/acp-preset-connect.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/acp-preset-defaults.tsx](apps/screenpipe-app-tauri/components/settings/acp-preset-defaults.tsx)
- [apps/screenpipe-app-tauri/components/settings/acp-setup-progress.test.tsx](apps/screenpipe-app-tauri/components/settings/acp-setup-progress.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/acp-setup-progress.tsx](apps/screenpipe-app-tauri/components/settings/acp-setup-progress.tsx)
- [apps/screenpipe-app-tauri/components/settings/ai-presets.tsx](apps/screenpipe-app-tauri/components/settings/ai-presets.tsx)
- [apps/screenpipe-app-tauri/components/settings/disk-usage-section.tsx](apps/screenpipe-app-tauri/components/settings/disk-usage-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/display-section.tsx](apps/screenpipe-app-tauri/components/settings/display-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/feedback-section.test.tsx](apps/screenpipe-app-tauri/components/settings/feedback-section.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/feedback-section.tsx](apps/screenpipe-app-tauri/components/settings/feedback-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/general-settings.tsx](apps/screenpipe-app-tauri/components/settings/general-settings.tsx)
- [apps/screenpipe-app-tauri/components/settings/privacy-section.tsx](apps/screenpipe-app-tauri/components/settings/privacy-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/recording-settings.tsx](apps/screenpipe-app-tauri/components/settings/recording-settings.tsx)
- [apps/screenpipe-app-tauri/components/settings/shortcut-section.tsx](apps/screenpipe-app-tauri/components/settings/shortcut-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/storage-section.test.tsx](apps/screenpipe-app-tauri/components/settings/storage-section.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/storage-section.tsx](apps/screenpipe-app-tauri/components/settings/storage-section.tsx)
- [apps/screenpipe-app-tauri/components/update-banner.tsx](apps/screenpipe-app-tauri/components/update-banner.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/api-key-cold-spawn.spec.ts](apps/screenpipe-app-tauri/e2e/specs/api-key-cold-spawn.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/help-discord-link.spec.ts](apps/screenpipe-app-tauri/e2e/specs/help-discord-link.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/viewer-deeplink.spec.ts](apps/screenpipe-app-tauri/e2e/specs/viewer-deeplink.spec.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-disk-usage.tsx](apps/screenpipe-app-tauri/lib/hooks/use-disk-usage.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx](apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-timeline-cache.test.tsx](apps/screenpipe-app-tauri/lib/hooks/use-timeline-cache.test.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-timeline-cache.tsx](apps/screenpipe-app-tauri/lib/hooks/use-timeline-cache.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-timeline-data.tsx](apps/screenpipe-app-tauri/lib/hooks/use-timeline-data.tsx)
- [apps/screenpipe-app-tauri/lib/utils/model-label.ts](apps/screenpipe-app-tauri/lib/utils/model-label.ts)
- [apps/screenpipe-app-tauri/lib/utils/preset-appearance.test.ts](apps/screenpipe-app-tauri/lib/utils/preset-appearance.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/preset-appearance.ts](apps/screenpipe-app-tauri/lib/utils/preset-appearance.ts)
- [apps/screenpipe-app-tauri/lib/utils/tauri.ts](apps/screenpipe-app-tauri/lib/utils/tauri.ts)
- [apps/screenpipe-app-tauri/public/images/gemini.svg](apps/screenpipe-app-tauri/public/images/gemini.svg)
- [apps/screenpipe-app-tauri/public/images/openai.svg](apps/screenpipe-app-tauri/public/images/openai.svg)
- [apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs](apps/screenpipe-app-tauri/src-tauri/src/chatgpt_oauth.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/commands.rs](apps/screenpipe-app-tauri/src-tauri/src/commands.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/disk_usage.rs](apps/screenpipe-app-tauri/src-tauri/src/disk_usage.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs](apps/screenpipe-app-tauri/src-tauri/src/embedded_server.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/health.rs](apps/screenpipe-app-tauri/src-tauri/src/health.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/main.rs](apps/screenpipe-app-tauri/src-tauri/src/main.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/recording.rs](apps/screenpipe-app-tauri/src-tauri/src/recording.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/secrets.rs](apps/screenpipe-app-tauri/src-tauri/src/secrets.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/server_core.rs](apps/screenpipe-app-tauri/src-tauri/src/server_core.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/store.rs](apps/screenpipe-app-tauri/src-tauri/src/store.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/tray.rs](apps/screenpipe-app-tauri/src-tauri/src/tray.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/updates.rs](apps/screenpipe-app-tauri/src-tauri/src/updates.rs)
- [crates/screenpipe-audio/src/core/device_detection.rs](crates/screenpipe-audio/src/core/device_detection.rs)
- [crates/screenpipe-audio/src/core/e2e_ghost_word_silent_room.rs](crates/screenpipe-audio/src/core/e2e_ghost_word_silent_room.rs)
- [crates/screenpipe-audio/src/core/engine.rs](crates/screenpipe-audio/src/core/engine.rs)
- [crates/screenpipe-audio/src/core/source_buffer.rs](crates/screenpipe-audio/src/core/source_buffer.rs)
- [crates/screenpipe-audio/tests/bluetooth_gap_hallucination_test.rs](crates/screenpipe-audio/tests/bluetooth_gap_hallucination_test.rs)
- [crates/screenpipe-config/src/defaults.rs](crates/screenpipe-config/src/defaults.rs)
- [crates/screenpipe-config/src/recording.rs](crates/screenpipe-config/src/recording.rs)
- [crates/screenpipe-db/tests/evict_media_null_chunk_test.rs](crates/screenpipe-db/tests/evict_media_null_chunk_test.rs)
- [crates/screenpipe-db/tests/multi_pool_wal_parity_test.rs](crates/screenpipe-db/tests/multi_pool_wal_parity_test.rs)
- [crates/screenpipe-db/tests/orphan_chunk_null_poisoning_test.rs](crates/screenpipe-db/tests/orphan_chunk_null_poisoning_test.rs)
- [crates/screenpipe-engine/src/bin/screenpipe-engine.rs](crates/screenpipe-engine/src/bin/screenpipe-engine.rs)
- [crates/screenpipe-engine/src/cli/mod.rs](crates/screenpipe-engine/src/cli/mod.rs)
- [crates/screenpipe-engine/src/power/monitor.rs](crates/screenpipe-engine/src/power/monitor.rs)
- [crates/screenpipe-engine/src/recording_config.rs](crates/screenpipe-engine/src/recording_config.rs)
- [crates/screenpipe-engine/tests/retention_lean_test.rs](crates/screenpipe-engine/tests/retention_lean_test.rs)
- [crates/screenpipe-screen/src/browser_utils/windows.rs](crates/screenpipe-screen/src/browser_utils/windows.rs)
- [crates/screenpipe-secrets/Cargo.toml](crates/screenpipe-secrets/Cargo.toml)
- [crates/screenpipe-secrets/src/lib.rs](crates/screenpipe-secrets/src/lib.rs)
- [crates/screenpipe-secrets/src/migration.rs](crates/screenpipe-secrets/src/migration.rs)
- [crates/screenpipe-secrets/src/store.rs](crates/screenpipe-secrets/src/store.rs)
- [crates/screenpipe-secrets/src/telemetry.rs](crates/screenpipe-secrets/src/telemetry.rs)
- [docs/pr-assets/model-provider-icons/selector-provider-marks.png](docs/pr-assets/model-provider-icons/selector-provider-marks.png)
- [docs/pr-assets/team-support-booking/after.jpg](docs/pr-assets/team-support-booking/after.jpg)
- [docs/pr-assets/team-support-booking/before.jpg](docs/pr-assets/team-support-booking/before.jpg)

</details>



This document covers the persistent configuration system used by the screenpipe desktop application. It explains the store architecture, settings categories, default values, and how configuration is accessed throughout the application.

## Store Architecture

The settings system uses `tauri-plugin-store` to persist configuration in a binary file (`store.bin`) located in the screenpipe data directory (`~/.screenpipe/` by default). The store provides a key-value interface with automatic serialization to disk [apps/screenpipe-app-tauri/src-tauri/src/store.rs:135-152]().

### Store File Structure

**Diagram: store.bin — Namespaces and Rust access layer**

```mermaid
graph TB
    subgraph "store.bin (tauri-plugin-store binary file)"
        S["Key: 'settings'\nValue: SettingsStore"]
        O["Key: 'onboarding'\nValue: OnboardingStore"]
    end

    subgraph "store.rs access functions"
        GET["get_store(app)\nReturns Arc<Store<Wry>>"]
        SGET["SettingsStore::get(app)\nDeserializes 'settings' key"]
        SSAVE["SettingsStore::save(app, settings)\nSerializes to 'settings' key"]
        OGET["OnboardingStore::get(app)\nDeserializes 'onboarding' key"]
        OSAVE["OnboardingStore::save(app, onboarding)\nSerializes to 'onboarding' key"]
    end

    GET --> S
    GET --> O
    SGET --> GET
    SSAVE --> GET
    OGET --> GET
    OSAVE --> GET
```

The `get_store()` function builds the store using `StoreBuilder::new(app, store_path).build()`. Each settings namespace is a separate JSON key in the binary file [apps/screenpipe-app-tauri/src-tauri/src/store.rs:15-16]().

### Settings-Loss Recovery
The system implements a multi-layered defense against settings loss, particularly due to `tauri-plugin-store` silently swallowing deserialization errors. This prevents the store from being reset to defaults if `store.bin` is corrupted or unreadable [apps/screenpipe-app-tauri/src-tauri/src/store.rs:141-152]().

- **`store.bin.last-good` snapshots**: After every successful save, if the `store.bin` contains valid config data, a snapshot is created as `store.bin.last-good` [apps/screenpipe-app-tauri/src-tauri/src/store.rs:141-152]().
- **Durable Writes**: The system writes to a temporary file, `fsync`s it, and then atomically renames it over the target to prevent data loss during power failures [apps/screenpipe-app-tauri/src-tauri/src/store.rs:135-152]().
- **Auto-restore at boot**: If `store.bin` is degraded or unreadable, the system attempts to restore from backup snapshots [apps/screenpipe-app-tauri/src-tauri/src/store.rs:141-152]().

### Encryption & Security
`store.bin` supports at-rest encryption using the OS keychain via `screenpipe_vault` [apps/screenpipe-app-tauri/src-tauri/src/store.rs:143-150]().
- **Opt-in**: Disabled by default due to keychain persistence issues across app updates. Users opt-in via settings [apps/screenpipe-app-tauri/src-tauri/src/store.rs:143-150]().
- **Implementation**: Uses a magic header `SPSTORE1` to identify encrypted files [apps/screenpipe-app-tauri/src-tauri/src/store.rs:143-150]().

Sources: [apps/screenpipe-app-tauri/src-tauri/src/store.rs:1-180]()

## `useSettings` Hook

The primary way frontend components access and modify settings is through the `useSettings` React hook [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:17-40]().

### Key Types and Interfaces

| Export | Type | Description |
|--------|------|-------------|
| `Settings` | TypeScript type | The primary frontend settings object [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:30-65]() |
| `AIPreset` | Type | Configuration for LLM providers (OpenAI, Anthropic, Ollama, etc.) [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:109-146]() |
| `ChatMessage` | Interface | Persists conversations and active session state [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:151-189]() |
| `AIProviderType` | Union | Supported AI backends [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:68-77]() |

The hook manages the lifecycle of settings, including hydration from the Tauri store and synchronization across windows via event listeners [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:11-17]().

Sources: [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:1-206]()

## Hardware-Aware Defaults

Screenpipe automatically adjusts its default configuration based on the detected hardware tier to ensure optimal performance [crates/screenpipe-engine/src/cli/mod.rs:85-92]().

**Diagram: Hardware-Aware Default Selection**

```mermaid
graph TD
    START["screenpipe_config::detect_tier()"]
    START --> LOW["Low Tier (<= 8GB RAM)"]
    START --> MID["Mid/High Tier"]

    LOW --> LT_STT["CliAudioTranscriptionEngine::WhisperTiny"]
    MID --> MT_STT["CliAudioTranscriptionEngine::Parakeet"]

    LT_STT --> ENGINE["RecordingSettings initialized"]
    MT_STT --> ENGINE
```

- **Audio Engine**: Low-tier devices default to `WhisperTiny` to avoid OOM, while higher-tier devices use `Parakeet` (which auto-upgrades to MLX GPU acceleration when available) [crates/screenpipe-engine/src/cli/mod.rs:85-92]().

Sources: [crates/screenpipe-engine/src/cli/mod.rs:58-92]()

## Recording Settings

The `RecordingSettings` struct is the single source of truth for capture configuration, shared between the CLI and Desktop app [apps/screenpipe-app-tauri/components/settings/recording-settings.tsx:131-136]().

### Audio & Vision Configuration
- **Transcription Mode**: Real-time or batch transcription modes [crates/screenpipe-engine/src/cli/mod.rs:142-150]().
- **CoreAudio Tap**: macOS system audio capture support [crates/screenpipe-engine/src/bin/screenpipe-engine.rs:71-99]().
- **DRM Detection**: Automatically pauses screen capture when protected content is detected [apps/screenpipe-app-tauri/components/settings/recording-settings.tsx:44-58]().

### Recording Status Component
The `RecordingStatus` component displays the current recording state and allows users to pause/resume capture for individual devices or globally [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:7-12]().

**Diagram: Recording Status Component Interaction**

```mermaid
graph TD
    RS[RecordingStatus Component] -->|Displays| Devices[RecordingDevice[]]
    RS -->|User Action: Toggle Device| ToggleDevice[toggleDevice(device)]
    RS -->|User Action: Pause/Resume All| ToggleAllRecording[toggleAllRecording()]
    ToggleDevice -->|Optimistic UI Update| Devices
    ToggleDevice -->|API Call| LocalFetch[localFetch("/vision/device/stop" or "/audio/device/start")]
    ToggleAllRecording -->|API Call| LocalFetch
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:7-12](), [apps/screenpipe-app-tauri/components/settings/recording-settings.tsx:131-136]()

## AI Presets & Providers

AI configuration is managed through `AIPreset` objects, allowing users to switch between local and cloud models [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:109-146]().

| Provider | Description |
|----------|-------------|
| `screenpipe-cloud` | Proxy to high-performance models with usage tracking [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:126-127]() |
| `native-ollama` | Local inference via Ollama [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:123-124]() |
| `openai-chatgpt` | Integration with ChatGPT web sessions [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:144-145]() |
| `pi` | Native coding agent provider [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:141-142]() |

The `AIProviderConfig` component handles the creation and editing of AI presets, including model discovery and diagnostic checks for API key validity [apps/screenpipe-app-tauri/components/settings/ai-presets.tsx:181-201]().

Sources: [apps/screenpipe-app-tauri/lib/hooks/use-settings.tsx:109-146](), [apps/screenpipe-app-tauri/components/settings/ai-presets.tsx:181-201]()

## Tauri Capabilities

The Tauri application's permissions and access to system resources are defined in capability files, determining what the frontend can do regarding network access, file system operations, and global shortcuts.

**Diagram: Key Tauri Capabilities**

```mermaid
graph TD
    CAP[main.json Capabilities] --> Remote[Remote Access]
    Remote --> OpenAI[https://api.openai.com/*]
    Remote --> Anthropic[https://*.anthropic.com/*]
    Remote --> Ollama[https://*.ollama.ai/*]
    Remote --> ScreenpipeAPI[https://api.screenpipe.com/*]

    CAP --> Local[Local Access]
    Local --> Store[store:default]
    Local --> FS[fs:default, fs:scope]
    Local --> GlobalShortcut[global-shortcut:default]
    Local --> Shell[shell:default, shell:allow-open, shell:allow-execute]

    FS --> FSScope[fs:scope paths]
    FSScope --> HomeDir[$HOME/.screenpipe/**]
```

- **Remote URLs**: Specifies allowed network endpoints for API calls [apps/screenpipe-app-tauri/lib/utils/tauri.ts:10-17]()
- **File System Access**: Defines read/write permissions for specific application directories [apps/screenpipe-app-tauri/src-tauri/src/store.rs:135-152]()

Sources: [apps/screenpipe-app-tauri/lib/utils/tauri.ts:10-17](), [apps/screenpipe-app-tauri/src-tauri/src/store.rs:135-152]()

## Persistence and Data Flow

Settings flow from the UI to the persistent store and finally to the recording engine.

**Diagram: Configuration Data Flow**

```mermaid
graph LR
    UI["recording-settings.tsx"]
    HOOK["use-settings.tsx (hook)"]
    STORE_BIN["store.bin (Tauri Store)"]
    RUST_STORE["store.rs (Rust)"]
    ENGINE["screenpipe-engine"]

    UI -- "updateSettings()" --> HOOK
    HOOK -- "invoke('update_settings')" --> RUST_STORE
    RUST_STORE -- "serialize" --> STORE_BIN
    RUST_STORE -- "RecordingConfig" --> ENGINE
```

- **Server Core**: Initializes long-lived components using the `RecordingConfig` [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:71-77]()
- **Local API Auth**: Governed via `LocalApiContext` passed to HTTP requests [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:31-44]()

Sources: [apps/screenpipe-app-tauri/src-tauri/src/recording.rs:31-77]()

---

# Page: Global Shortcuts

# Global Shortcuts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/app/shortcut-reminder/page.test.tsx](apps/screenpipe-app-tauri/app/shortcut-reminder/page.test.tsx)
- [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx](apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/chat-main-pane.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/chat-main-pane.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/chat-main-pane.tsx](apps/screenpipe-app-tauri/components/chat/standalone/chat-main-pane.tsx)
- [apps/screenpipe-app-tauri/components/deeplink-handler.tsx](apps/screenpipe-app-tauri/components/deeplink-handler.tsx)
- [apps/screenpipe-app-tauri/components/first-run/learning-banner.test.tsx](apps/screenpipe-app-tauri/components/first-run/learning-banner.test.tsx)
- [apps/screenpipe-app-tauri/components/first-run/learning-banner.tsx](apps/screenpipe-app-tauri/components/first-run/learning-banner.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/first-run-learning-window.spec.ts](apps/screenpipe-app-tauri/e2e/specs/first-run-learning-window.spec.ts)
- [apps/screenpipe-app-tauri/lib/first-run/learning-window.test.ts](apps/screenpipe-app-tauri/lib/first-run/learning-window.test.ts)
- [apps/screenpipe-app-tauri/lib/first-run/learning-window.ts](apps/screenpipe-app-tauri/lib/first-run/learning-window.ts)
- [apps/screenpipe-app-tauri/lib/first-run/use-learning-window.test.ts](apps/screenpipe-app-tauri/lib/first-run/use-learning-window.test.ts)
- [apps/screenpipe-app-tauri/lib/first-run/use-learning-window.ts](apps/screenpipe-app-tauri/lib/first-run/use-learning-window.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/native_overlay_win.rs](apps/screenpipe-app-tauri/src-tauri/src/native_overlay_win.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/native_shortcut_reminder.rs](apps/screenpipe-app-tauri/src-tauri/src/native_shortcut_reminder.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/overlay_health.rs](apps/screenpipe-app-tauri/src-tauri/src/overlay_health.rs)
- [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift](apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift)
- [crates/screenpipe-overlay-win/src/actions.rs](crates/screenpipe-overlay-win/src/actions.rs)
- [crates/screenpipe-overlay-win/src/layout.rs](crates/screenpipe-overlay-win/src/layout.rs)
- [crates/screenpipe-overlay-win/src/preview.rs](crates/screenpipe-overlay-win/src/preview.rs)
- [crates/screenpipe-overlay-win/src/render.rs](crates/screenpipe-overlay-win/src/render.rs)
- [crates/screenpipe-overlay-win/src/state.rs](crates/screenpipe-overlay-win/src/state.rs)
- [crates/screenpipe-overlay-win/src/transcript.rs](crates/screenpipe-overlay-win/src/transcript.rs)
- [crates/screenpipe-overlay-win/src/window.rs](crates/screenpipe-overlay-win/src/window.rs)
- [docs/pr-assets/shortcut-teach/first-run-summary-shortcut-complete.png](docs/pr-assets/shortcut-teach/first-run-summary-shortcut-complete.png)
- [docs/pr-assets/shortcut-teach/first-run-summary-shortcut-teach.png](docs/pr-assets/shortcut-teach/first-run-summary-shortcut-teach.png)
- [docs/pr-assets/shortcut-teach/first-run-summary-shortcut-waiting.png](docs/pr-assets/shortcut-teach/first-run-summary-shortcut-waiting.png)
- [docs/pr-assets/transcript-scroll-windows/01-following-latest.png](docs/pr-assets/transcript-scroll-windows/01-following-latest.png)
- [docs/pr-assets/transcript-scroll-windows/02-wheel-up-reading.png](docs/pr-assets/transcript-scroll-windows/02-wheel-up-reading.png)
- [docs/pr-assets/transcript-scroll-windows/03-repeated-show-still-reading.png](docs/pr-assets/transcript-scroll-windows/03-repeated-show-still-reading.png)
- [docs/pr-assets/transcript-scroll-windows/04-roll-and-partial-still-reading.png](docs/pr-assets/transcript-scroll-windows/04-roll-and-partial-still-reading.png)
- [docs/pr-assets/transcript-scroll-windows/05-hide-reopen-flushes-latest.png](docs/pr-assets/transcript-scroll-windows/05-hide-reopen-flushes-latest.png)

</details>



This page describes Screenpipe’s desktop shortcuts: their defaults and registration, dynamic updates, handler behavior, command-palette integration, and the shortcut reminder overlay.

## Purpose and Scope

Global shortcuts let users invoke application actions while Screenpipe is not focused. The existing shortcut implementation uses `ShortcutConfig`, `apply_shortcuts`, and `register_shortcut` to configure and register bindings; handlers dispatch actions such as showing the app or emitting recording events. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:21-32](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:89-114](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:147-152]()

The reminder overlay displays shortcut hints alongside recording, audio, meeting, and health status. Its React page reads shortcut settings and formats platform-specific labels; native overlay implementations provide platform-specific presentation. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:47-74](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-164](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:102-130](), [crates/screenpipe-overlay-win/src/window.rs:5-19]()

**Sources:** [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:21-32](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:89-114](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:147-152](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:47-74](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-164](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:102-130](), [crates/screenpipe-overlay-win/src/window.rs:5-19]()

---

## Shortcut Types and Defaults

The global shortcut configuration includes bindings for showing Screenpipe, recording controls, audio controls, chat, and search. The reminder specifically formats shortcuts for the overlay, chat, search, and starring a session. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:40-69](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:47-74]()

| Shortcut | Default (macOS) | Default (Windows/Linux) | Function |
|---|---|---|---|
| `show_screenpipe` | `⌘⌃S` | `Alt+S` | Toggle the main overlay visibility |
| `start_recording` | `Super+Alt+U` | `Super+Alt+U` | Emit the recording-start event |
| `stop_recording` | `Super+Alt+X` | `Super+Alt+X` | Emit the recording-stop event |
| `start_audio` | `Super+Ctrl+A` | `Alt+Shift+A` | Enable audio recording |
| `stop_audio` | `Super+Ctrl+Z` | `Alt+Shift+Z` | Disable audio recording |
| `show_chat` | `⌘⌃L` | `Alt+L` | Toggle the standalone chat window |
| `search` | `⌘⌃K` | `Alt+K` | Open search |
| `starSessionShortcut` | `Control+Super+B` | `Alt+Shift+B` | Star a session |

The reminder’s fallback defaults are `Super+Ctrl+S`, `Control+Super+L`, `Control+Super+K`, and `Control+Super+B` on macOS, with `Alt+S`, `Alt+L`, `Alt+K`, and `Alt+Shift+B` on other platforms. These fallback values are used when a setting is absent or blank; an explicitly disabled shortcut is displayed without a chord. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:64-74](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-155]()

**Sources:** [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:40-69](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:47-74](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-155]()

---

## Architecture Overview

The system connects shortcut settings and user key presses to backend registration and application handlers. The reminder page is a separate display path: it reads settings, applies display fallbacks, formats chords for the current platform, and renders them in the overlay. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:21-32](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:89-114](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:147-152](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:83-103](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-164]()

### Natural Language to Code Entity Mapping

This diagram maps user-visible shortcut behavior to the registration and handler entities. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:21-32](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:89-114](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:118-152]()

Title: Shortcut Registration and Dispatch
```mermaid
graph TB
    UserAction["User presses a global chord"] --> Handler["on_shortcut closure"]
    Handler --> Catch["catch_unwind"]
    Catch --> Action["Shortcut action handler"]

    UserConfig["User changes shortcut in Settings"] --> UpdateCmd["update_global_shortcuts"]
    UpdateCmd --> ApplyFn["apply_shortcuts"]
    ApplyFn --> RegisterFn["register_shortcut"]
    RegisterFn --> Plugin["tauri-plugin-global-shortcut"]

    ShortcutConfig["ShortcutConfig"] --> ApplyFn
    Store["Settings store"] --> ShortcutConfig
```

**Sources:** [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:21-32](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:89-114](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:118-152]()

### Reminder Settings to Display Mapping

The reminder’s displayed shortcut is derived from stored settings, disabled-shortcut state, a platform-specific fallback, and `formatShortcut`. The page determines its display platform from `usePlatform`. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:47-74](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:83-103](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-164]()

Title: Shortcut Reminder Display Data Flow
```mermaid
graph LR
    Settings["ReminderSettings"] --> Disabled["disabledShortcuts"]
    Settings --> StoredChord["Stored shortcut string"]
    Platform["usePlatform"] --> PlatformName["shortcutPlatform"]
    Disabled --> Formatter["formatForReminder"]
    StoredChord --> Formatter
    PlatformName --> Formatter
    Fallback["DEFAULT_SHORTCUTS"] --> Formatter
    Formatter --> Format["formatShortcut"]
    Format --> Label["Overlay shortcut label"]
```

**Sources:** [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:47-74](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:83-103](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-164]()

---

## Handler Logic and Main Thread Deferral

Shortcut callbacks are guarded with `std::panic::catch_unwind` so that a panic in handler logic does not unwind across the callback boundary. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:104-114]()

### Main Thread Execution

Handlers that manipulate windows defer UI work to the main thread. The show-Screenpipe handler uses `app.run_on_main_thread()` to inspect and toggle window visibility. It also checks the `disable_timeline` setting before showing the timeline. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:156-182]()

Recording and audio shortcuts emit Tauri events for the frontend to handle; the recording-start path emits `shortcut-start-recording`. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:224-226]()

**Sources:** [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:104-114](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:156-182](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:224-226]()

---

## Shortcut Reminder Overlay

`ShortcutReminderPage` displays shortcut labels and overlay state in a compact, resizable window. It chooses `macos`, `windows`, or `linux` as the formatting platform, reads reminder settings, and applies defaults only when a shortcut is missing or blank. Disabled shortcuts intentionally show no chord. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:47-74](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:83-103](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-155]()

The page’s overlay also integrates recording health, meeting state, audio activity, and starred-session state. The React page delegates meeting data to `useMeetingOverlay` and audio/recording metrics to `useOverlayData`; the native macOS implementation exposes corresponding observable metrics. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:29-35](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:104-119](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:102-130]()

### Meeting Integration Logic

The reminder page uses `useMeetingOverlay` for meeting state and transcript items, including stop state and any stop error. The overlay can therefore present meeting-related controls and status alongside shortcut reminders. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:29-35](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:104-119]()

Title: Meeting State and Shortcut Overlay Interaction
```mermaid
sequenceDiagram
    participant Page as "ShortcutReminderPage"
    participant Hook as "useMeetingOverlay"
    participant Commands as "Tauri commands"
    participant Backend as "Rust backend"

    Page->>Hook: "Read meeting overlay state"
    Hook-->>Page: "active, meeting ID, transcript, stop state"
    Page->>Hook: "Request meeting stop"
    Hook->>Commands: "Invoke stop action"
    Commands->>Backend: "Handle native command"
    Backend-->>Hook: "Updated meeting state"
    Hook-->>Page: "Render updated overlay"
```

**Sources:** [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:29-35](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:104-119]()

### Key Components

- **`useMeetingOverlay`** supplies meeting activity, meeting ID, transcript items, and stop status to the reminder page. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:29-35](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:104-119]()
- **`applyReminderSettings`** formats configured shortcuts for the reminder, using disabled-shortcut state and platform fallbacks. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-164]()
- **`AudioEqualizer`** is imported as an overlay component for audio activity visualization. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:29-35]()
- **`ShortcutReminderController`** is the native macOS controller. Swift C-callable functions pass meeting and health state to it; `OverlayMetrics` stores published values used by the SwiftUI overlay. [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:52-96](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:102-130]()
- **`shortcutSetHealthState`** parses Rust-provided state, detail, subsystem, and action fields and forwards them to `ShortcutReminderController`. Swift renders the state; the detection and recovery logic remains in Rust. [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:75-96]()

**Sources:** [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:29-35](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:104-119](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-164](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:52-96](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:102-130]()

---

## Dynamic Updates and Configuration

The frontend can send updated shortcut strings through the `update_global_shortcuts` command. The backend applies the configuration by unregistering current shortcuts and registering the updated bindings. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:118-152]()

### Persistence Flow

1. `update_global_shortcuts` receives updated shortcut values. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:118-140]()
2. `apply_shortcuts` unregisters the current bindings before applying the new configuration. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:147-151]()
3. `register_shortcut` skips empty bindings and shortcuts explicitly disabled in settings. [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:89-97]()

The reminder display has a separate fallback path for older or incomplete settings: if a key is absent or blank, it displays the platform default; if the shortcut is listed in `disabledShortcuts`, it displays an empty label. [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:64-74](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-155]()

**Sources:** [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:89-97](), [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs:118-152](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:64-74](), [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx:136-155]()

---

## Command Palette

The command palette presents searchable application actions and associated in-app or global shortcut hints. Its shortcut definitions and label helpers are in `lib/shortcuts.ts`; the palette component consumes those definitions to display available commands and execute selected actions. [apps/screenpipe-app-tauri/components/command-palette.tsx](), [apps/screenpipe-app-tauri/lib/shortcuts.ts:80-84](), [apps/screenpipe-app-tauri/lib/shortcuts.ts:121-163]()

Title: Command Palette Interaction Flow
```mermaid
graph TD
    User["User opens command palette"] --> Palette["CommandPalette"]
    Palette --> Input["Search input"]
    Input --> Filtered["Filtered commands"]
    Filtered --> Execute["Execute selected action"]

    InApp["IN_APP_SHORTCUTS"]
    Global["GLOBAL_SHORTCUTS"]
    InApp --> Palette
    Global --> Palette

    Label["inAppShortcutLabel"]
    Hint["globalShortcutHint"]
    Label --> Palette
    Hint --> Palette
```

`CommandPalette` listens for the `command_menu` shortcut, filters commands as the user searches, executes the selected action, and displays keybinding hints through `inAppShortcutLabel` and `globalShortcutHint`. [apps/screenpipe-app-tauri/components/command-palette.tsx](), [apps/screenpipe-app-tauri/lib/shortcuts.ts:80-84](), [apps/screenpipe-app-tauri/lib/shortcuts.ts:121-163]()

**Sources:** [apps/screenpipe-app-tauri/components/command-palette.tsx](), [apps/screenpipe-app-tauri/lib/shortcuts.ts:80-84](), [apps/screenpipe-app-tauri/lib/shortcuts.ts:121-163]()

---

## Platform-Specific Implementation Details

### macOS Shortcut Reminder Overlay

The macOS reminder is implemented in Swift and SwiftUI. The native layer exports C-callable functions for action callbacks and for receiving meeting and recording-health state. [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:52-96]()

For non-intrusive E2E runs, `SCREENPIPE_E2E_NON_INTRUSIVE` controls `gatedLevel`, `gatedBehavior`, and `gatedOrderFront`. The environment variable is read live, allowing a test to change placement behavior during a run. [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:9-50]()

- **`shortcutSetActionCallback`** stores the C callback used for overlay actions. [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:52-59]()
- **`shortcutSetMeetingActive`** and **`shortcutSetMeetingStopResult`** forward meeting state and stop results to `ShortcutReminderController`. [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:61-73]()
- **`shortcutSetHealthState`** parses a state payload and updates the native controller. [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:75-96]()
- **`OverlayMetrics`** publishes overlay presentation state, including audio, meeting, starred-session, and recording-health values. [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:102-130]()

**Sources:** [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:9-50](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:52-96](), [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift:102-130]()

### Windows Click-Through Overlay

The Windows overlay lives in `crates/screenpipe-overlay-win`. Its `window.rs` module handles the Win32 window and message pump; platform-neutral modules decide overlay state, layout, and action meaning. The window uses a layered, non-activating popup so transparent pixels pass clicks through and interacting with the pill does not take focus. [crates/screenpipe-overlay-win/src/window.rs:5-19]()

`layout.rs` defines device-independent geometry and hit testing. A shared `Layout` describes the rendered surface and clickable regions, including the primary pill, dock, and disclosure. [crates/screenpipe-overlay-win/src/layout.rs:5-11](), [crates/screenpipe-overlay-win/src/layout.rs:82-106]()

- **`show_brand_context_menu`** provides “Hide for 1 hour” and, outside simplified mode, “Settings...” options. [crates/screenpipe-overlay-win/src/window.rs:109-148]()
- **`Layout::hit_test`** maps pointer coordinates to an overlay control. [crates/screenpipe-overlay-win/src/layout.rs:100-106]()
- **`Layout::is_opaque_at`** determines whether a point is over a painted surface, supporting pointer pass-through and hover behavior. [crates/screenpipe-overlay-win/src/layout.rs:140-158]()

**Sources:** [crates/screenpipe-overlay-win/src/window.rs:5-19](), [crates/screenpipe-overlay-win/src/window.rs:109-148](), [crates/screenpipe-overlay-win/src/layout.rs:5-11](), [crates/screenpipe-overlay-win/src/layout.rs:82-106](), [crates/screenpipe-overlay-win/src/layout.rs:140-158]()

---

# Page: System Tray & Notifications

# System Tray & Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/app/notification-panel/page.tsx](apps/screenpipe-app-tauri/app/notification-panel/page.tsx)
- [apps/screenpipe-app-tauri/components/notification-bell.tsx](apps/screenpipe-app-tauri/components/notification-bell.tsx)
- [apps/screenpipe-app-tauri/components/notification-feedback.test.tsx](apps/screenpipe-app-tauri/components/notification-feedback.test.tsx)
- [apps/screenpipe-app-tauri/components/notification-feedback.tsx](apps/screenpipe-app-tauri/components/notification-feedback.tsx)
- [apps/screenpipe-app-tauri/components/notification-handler.tsx](apps/screenpipe-app-tauri/components/notification-handler.tsx)
- [apps/screenpipe-app-tauri/components/settings/battery-saver-section.tsx](apps/screenpipe-app-tauri/components/settings/battery-saver-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/notifications-settings.tsx](apps/screenpipe-app-tauri/components/settings/notifications-settings.tsx)
- [apps/screenpipe-app-tauri/components/settings/setting-previews.tsx](apps/screenpipe-app-tauri/components/settings/setting-previews.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-notification-panel.ts](apps/screenpipe-app-tauri/lib/hooks/use-notification-panel.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/engine_events/power.rs](apps/screenpipe-app-tauri/src-tauri/src/engine_events/power.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs](apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/notifications/routes.rs](apps/screenpipe-app-tauri/src-tauri/src/notifications/routes.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/notifications/store.rs](apps/screenpipe-app-tauri/src-tauri/src/notifications/store.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/power_awake.rs](apps/screenpipe-app-tauri/src-tauri/src/power_awake.rs)
- [apps/screenpipe-app-tauri/src-tauri/swift/notification_panel.swift](apps/screenpipe-app-tauri/src-tauri/swift/notification_panel.swift)
- [crates/screenpipe-engine/src/power/awake.rs](crates/screenpipe-engine/src/power/awake.rs)
- [crates/screenpipe-engine/src/power/awake_tests.rs](crates/screenpipe-engine/src/power/awake_tests.rs)
- [crates/screenpipe-engine/src/power/manager.rs](crates/screenpipe-engine/src/power/manager.rs)
- [crates/screenpipe-engine/src/power/mod.rs](crates/screenpipe-engine/src/power/mod.rs)
- [crates/screenpipe-engine/src/power/profile.rs](crates/screenpipe-engine/src/power/profile.rs)
- [crates/screenpipe-events/src/custom_events/power.rs](crates/screenpipe-events/src/custom_events/power.rs)
- [docs/images/notification-feedback/collapsed.png](docs/images/notification-feedback/collapsed.png)
- [docs/images/notification-feedback/negative.png](docs/images/notification-feedback/negative.png)
- [docs/images/notification-feedback/options.png](docs/images/notification-feedback/options.png)
- [docs/images/notification-feedback/positive.png](docs/images/notification-feedback/positive.png)

</details>



This page details the implementation of the Screenpipe desktop application's system tray icon and its associated dynamic menu, as well as the custom notification architecture, priority gating, and persistence store.

---

## Purpose & Scope

The system tray and notification subsystems provide persistent background control and real-time situational awareness for Screenpipe. The subsystem spans:
- **System Tray Icon & Dynamic Menu**: Platform-native tray integration reflecting recording state, device health, and permission warnings [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:22-32]().
- **Notification Delivery Gate**: Centralized evaluation of master switches, snooze timers, quiet hours, and critical override rules [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs:5-26]().
- **Notification Store & History**: Disk-backed persistence at `notifications.json` with transient filtering and priority classification [apps/screenpipe-app-tauri/src-tauri/src/notifications/store.rs:5-10]()
- **Rendering Surfaces**: Native SwiftUI panels (`notification_panel.swift`) on macOS [apps/screenpipe-app-tauri/src-tauri/swift/notification_panel.swift:1-10]() and webview overlays/inboxes across platforms [apps/screenpipe-app-tauri/app/notification-panel/page.tsx:1-10](), [apps/screenpipe-app-tauri/components/notification-bell.tsx:1-10]().

Sources: [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:22-32](), [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs:5-26](), [apps/screenpipe-app-tauri/src-tauri/src/notifications/store.rs:5-10](), [apps/screenpipe-app-tauri/src-tauri/swift/notification_panel.swift:1-10](), [apps/screenpipe-app-tauri/app/notification-panel/page.tsx:1-10](), [apps/screenpipe-app-tauri/components/notification-bell.tsx:1-10]()

---

## Architecture Overview & Tray Management

The tray system consists of a static icon with a dynamic context menu that updates periodically. All I/O operations, such as store reads, settings checks, and permission probes, are executed off the main thread via `prefetch_tray_menu_data` to ensure UI responsiveness [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:22-32]().

```mermaid
graph TB
    subgraph "Rust Code Space"
        SETUP["tray::setup_tray()"]
        ICON["TrayIcon<br/>screenpipe_main"]
        MENU["tray::create_dynamic_menu()"]
        HANDLERS["tray::setup_tray_click_handlers()"]
        UPDATER["tray::setup_tray_menu_updater()"]
        HEALTH["health::start_health_check()"]
    end

    SETUP --> ICON
    SETUP --> MENU
    SETUP --> HANDLERS
    SETUP --> UPDATER
    
    MENU --> ONBOARDING_STORE["OnboardingStore::get()"]
    MENU --> SETTINGS_STORE["SettingsStore::get()"]
    MENU --> RECORDING_INFO["health::get_recording_info()"]
    MENU --> PERMISSIONS["permissions::do_permissions_check()"]
    
    HANDLERS --> HANDLE_EVENT["tray::handle_menu_event()"]
    HANDLE_EVENT --> SHOW_WINDOW["commands::show_main_window()"]
    HANDLE_EVENT --> RECORDING_CONTROL["Emitter::emit()"]
    
    UPDATER --> UPDATE_LOOP["tokio::spawn<br/>5s interval"]
    UPDATE_LOOP --> UPDATE_IF_NEEDED["tray::update_menu_if_needed()"]
    
    HEALTH --> ICON_UPDATE["commands::set_tray_health_icon()"]
```
Sources: [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:22-32](), [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:60-146](), [apps/screenpipe-app-tauri/src-tauri/src/main.rs:173-174]()

### Icon States and Theme Handling

The tray icon displays recording status through visual variations, adapting to light and dark system themes. 

| Status | Icon File (Light Mode) | Icon File (Dark Mode) | Trigger Condition |
|--------|-----------------------|-----------------------|-------------------|
| Starting | `screenpipe-logo-tray-black.png` | `screenpipe-logo-tray-white.png` | During `STARTUP_GRACE_PERIOD` (30s) [apps/screenpipe-app-tauri/src-tauri/src/health.rs:16-31]() |
| Recording | `screenpipe-logo-tray-black.png` | `screenpipe-logo-tray-white.png` | Healthy recording stream active |
| Stopped | `screenpipe-logo-tray-black-failed.png` | `screenpipe-logo-tray-white-failed.png` | Connection failures > `CONSECUTIVE_FAILURES_THRESHOLD` (30) [apps/screenpipe-app-tauri/src-tauri/src/health.rs:163-172]() |
| Error | `screenpipe-logo-tray-black-failed.png` | `screenpipe-logo-tray-white-failed.png` | Unhealthy status > `CONSECUTIVE_UNHEALTHY_THRESHOLD` (120) [apps/screenpipe-app-tauri/src-tauri/src/health.rs:163-172]() |

Sources: [apps/screenpipe-app-tauri/src-tauri/src/health.rs:16-31](), [apps/screenpipe-app-tauri/src-tauri/src/health.rs:163-172](), [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:7-15]()

---

## Menu Structure & State Lifecycle

The menu structure changes dynamically based on onboarding completion (`OnboardingStore`), recording state, and pause timers [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:60-65]().

### Optimistic UI & Pause Timers
- **Optimistic Feedback**: The tray uses `OPTIMISTIC_STATUS` to provide instant feedback upon click events, overriding health-check status for up to 15 seconds while capture sessions initialize or terminate [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:191-200]().
- **Pause Timers**: Selecting durations from the pause submenu spawns a background `PauseTimer` in a tokio `JoinHandle`. Manual resumption calls `cancel_pause_timer()`, aborting the background task [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:202-220]().

Sources: [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:191-200](), [apps/screenpipe-app-tauri/src-tauri/src/tray.rs:202-220]()

---

## Notification Architecture & Dispatch

Notifications originate from pipes or backend events and are routed through the `POST /notify` endpoint [apps/screenpipe-app-tauri/src-tauri/src/notifications/routes.rs:149-154](). The frontend `NotificationHandler.tsx` component dispatches alerts to native SwiftUI panels on macOS or webview fallback panels [apps/screenpipe-app-tauri/components/notification-handler.tsx:77-96]().

```mermaid
graph TD
    subgraph "Code Entity Space: Dispatch & Routing"
        POST_NOTIFY["notifications::routes::send_notification()"]
        EMIT_EVENT["Emitter::emit('notification-requested')"]
        HANDLER_TS["NotificationHandler.tsx"]
        NATIVE_SWIFT["notification_panel.swift"]
        WEBVIEW_PAGE["app/notification-panel/page.tsx"]
        ACTION_LIB["lib/notifications/actions.ts"]
    end

    POST_NOTIFY -->|JSON Payload| EMIT_EVENT
    EMIT_EVENT -->|Tauri Event Bus| HANDLER_TS
    HANDLER_TS -->|macOS Platform Check| NATIVE_SWIFT
    HANDLER_TS -->|Fallback / Other OS| WEBVIEW_PANEL["WEBVIEW_PAGE"]
    NATIVE_SWIFT -->|C Callback notif_set_action_callback| EMIT_ACTION["native-notification-action"]
    EMIT_ACTION --> HANDLER_TS
    HANDLER_TS --> EXEC_ACTION["executeNotificationAction()"]
    EXEC_ACTION --> ACTION_LIB
```
Sources: [apps/screenpipe-app-tauri/src-tauri/src/notifications/routes.rs:149-154](), [apps/screenpipe-app-tauri/components/notification-handler.tsx:77-96](), [apps/screenpipe-app-tauri/src-tauri/swift/notification_panel.swift:77-83](), [apps/screenpipe-app-tauri/lib/notifications/actions.ts:18-53]()

### Actions and Payloads
The `NotificationPayload` structure carries identifiers, types, titles, bodies, and action sets. Supported action types include:
- `pipe`: Executes a named pipe with optional context [apps/screenpipe-app-tauri/lib/notifications/actions.ts:158-192]().
- `api`: Issues local API calls to the embedded server [apps/screenpipe-app-tauri/lib/notifications/actions.ts:194-222]().
- `deeplink`: Navigates via `screenpipe://` handlers [apps/screenpipe-app-tauri/lib/notifications/actions.ts:94-127]().
- `copy`: Copies payloads to system clipboards [apps/screenpipe-app-tauri/app/notification-panel/page.tsx:165-181]().

Sources: [apps/screenpipe-app-tauri/lib/notifications/actions.ts:18-53](), [apps/screenpipe-app-tauri/app/notification-panel/page.tsx:165-181]()

---

## Notification Gate, Priority & Persistence

The notification delivery gate (`notifications/gate.rs`) acts as the single choke point evaluating whether an alert is permitted to surface based on reduced states [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs:5-13]().

### Evaluation Rules
1. **Master Switch (`notificationsEnabled`)**: When disabled, suppresses all non-critical notifications [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs:10-10]().
2. **Snooze (`snoozeUntil`)**: Suppresses delivery until a specified epoch millisecond timestamp [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs:11-11]().
3. **Quiet Hours**: Suppresses delivery during recurring local wall-clock intervals [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs:12-12]().

### Overrides & Critical Alerts
- **Critical Alerts**: `capture_stall`, `disk_pressure`, and `db_recovery` bypass all reduced states, including master-off switches, to prevent silent recording failures [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs:30-43]().
- **VIP Pipes**: Pipes configured in `allowDuringPause` punch through temporary pauses (snooze or quiet hours) while respecting master-off constraints [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs:19-20]().

Sources: [apps/screenpipe-app-tauri/src-tauri/src/notifications/gate.rs:5-43]()

### Notification History Store
Persistent history is maintained at `~/.screenpipe/notifications.json` with a capacity cap of `MAX_ENTRIES` (100) [apps/screenpipe-app-tauri/src-tauri/src/notifications/store.rs:5-12]().
- **Transient Filtering**: Types like meetings are designated transient (`is_transient`) and dropped from persistent inbox views once fired, keeping the inbox focused on actionable items [apps/screenpipe-app-tauri/src-tauri/src/notifications/store.rs:31-49]().
- **Priority Levels**: Entries specify `NotificationPriority` (`High`, `Normal`, `Low`) [apps/screenpipe-app-tauri/src-tauri/src/notifications/store.rs:21-29]().

Sources: [apps/screenpipe-app-tauri/src-tauri/src/notifications/store.rs:5-49]()

---

## Native & Webview Notification Panels

- **Native SwiftUI Panel (`notification_panel.swift`)**: Uses custom `NSPanel` views with strict design standards (`BrandButton`, `BrandTextButton`, IBM Plex Mono typography) [apps/screenpipe-app-tauri/src-tauri/swift/notification_panel.swift:89-128](). Actions marshal back to Rust through C function pointers (`notif_set_action_callback`) [apps/screenpipe-app-tauri/src-tauri/swift/notification_panel.swift:77-83]().
- **Webview Panels & Inbox (`notification-panel/page.tsx` & `notification-bell.tsx`)**: Provides cross-platform webview overlays featuring auto-dismiss progress bars, ReactMarkdown rendering, and PostHog analytics integration (`notification_shown`, `notification_dismissed`, `notification_action`) [apps/screenpipe-app-tauri/app/notification-panel/page.tsx:107-133](), [apps/screenpipe-app-tauri/components/notification-bell.tsx:14-32]().

Sources: [apps/screenpipe-app-tauri/src-tauri/swift/notification_panel.swift:77-128](), [apps/screenpipe-app-tauri/app/notification-panel/page.tsx:107-133](), [apps/screenpipe-app-tauri/components/notification-bell.tsx:14-32]()

---

# Page: Onboarding & Health

# Onboarding & Health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/app/(main)/home/page.tsx](apps/screenpipe-app-tauri/app/(main)/home/page.tsx)
- [apps/screenpipe-app-tauri/app/onboarding/page.test.tsx](apps/screenpipe-app-tauri/app/onboarding/page.test.tsx)
- [apps/screenpipe-app-tauri/app/onboarding/page.tsx](apps/screenpipe-app-tauri/app/onboarding/page.tsx)
- [apps/screenpipe-app-tauri/app/permission-recovery/page.test.tsx](apps/screenpipe-app-tauri/app/permission-recovery/page.test.tsx)
- [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx](apps/screenpipe-app-tauri/app/permission-recovery/page.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/recording-status.test.tsx](apps/screenpipe-app-tauri/components/__tests__/recording-status.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/home-card-agent-actions.test.tsx](apps/screenpipe-app-tauri/components/chat/home-card-agent-actions.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/home-card-agent-actions.tsx](apps/screenpipe-app-tauri/components/chat/home-card-agent-actions.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-conversation-events.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-conversation-events.ts)
- [apps/screenpipe-app-tauri/components/chat/summary-cards.test.tsx](apps/screenpipe-app-tauri/components/chat/summary-cards.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/summary-cards.tsx](apps/screenpipe-app-tauri/components/chat/summary-cards.tsx)
- [apps/screenpipe-app-tauri/components/first-run/trial-activation-paywall.test.tsx](apps/screenpipe-app-tauri/components/first-run/trial-activation-paywall.test.tsx)
- [apps/screenpipe-app-tauri/components/first-run/trial-activation-paywall.tsx](apps/screenpipe-app-tauri/components/first-run/trial-activation-paywall.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/login-gate.test.tsx](apps/screenpipe-app-tauri/components/onboarding/login-gate.test.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/login-gate.tsx](apps/screenpipe-app-tauri/components/onboarding/login-gate.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/permissions-step.test.tsx](apps/screenpipe-app-tauri/components/onboarding/permissions-step.test.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx](apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/plan-selection-step.test.tsx](apps/screenpipe-app-tauri/components/onboarding/plan-selection-step.test.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/plan-selection-step.tsx](apps/screenpipe-app-tauri/components/onboarding/plan-selection-step.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.test.tsx](apps/screenpipe-app-tauri/components/onboarding/timeline-choice.test.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.tsx](apps/screenpipe-app-tauri/components/onboarding/timeline-choice.tsx)
- [apps/screenpipe-app-tauri/components/recording-status.tsx](apps/screenpipe-app-tauri/components/recording-status.tsx)
- [apps/screenpipe-app-tauri/components/settings/live-view-onboarding-activation.tsx](apps/screenpipe-app-tauri/components/settings/live-view-onboarding-activation.tsx)
- [apps/screenpipe-app-tauri/components/settings/live-view-onboarding-guide.tsx](apps/screenpipe-app-tauri/components/settings/live-view-onboarding-guide.tsx)
- [apps/screenpipe-app-tauri/components/status/permission-banner.tsx](apps/screenpipe-app-tauri/components/status/permission-banner.tsx)
- [apps/screenpipe-app-tauri/docs/media/onboarding-goal-choices.png](apps/screenpipe-app-tauri/docs/media/onboarding-goal-choices.png)
- [apps/screenpipe-app-tauri/e2e/helpers/tauri.ts](apps/screenpipe-app-tauri/e2e/helpers/tauri.ts)
- [apps/screenpipe-app-tauri/e2e/specs/live-view-item-actions.spec.ts](apps/screenpipe-app-tauri/e2e/specs/live-view-item-actions.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/onboarding-first-run.spec.ts](apps/screenpipe-app-tauri/e2e/specs/onboarding-first-run.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/onboarding-trust-affordances.spec.ts](apps/screenpipe-app-tauri/e2e/specs/onboarding-trust-affordances.spec.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-onboarding.test.ts](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-onboarding.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-onboarding.tsx](apps/screenpipe-app-tauri/lib/hooks/use-onboarding.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-recording-storage.test.tsx](apps/screenpipe-app-tauri/lib/hooks/use-recording-storage.test.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-recording-storage.ts](apps/screenpipe-app-tauri/lib/hooks/use-recording-storage.ts)
- [apps/screenpipe-app-tauri/lib/live-views/__tests__/onboarding-activation.test.ts](apps/screenpipe-app-tauri/lib/live-views/__tests__/onboarding-activation.test.ts)
- [apps/screenpipe-app-tauri/lib/live-views/__tests__/onboarding-live-view.test.ts](apps/screenpipe-app-tauri/lib/live-views/__tests__/onboarding-live-view.test.ts)
- [apps/screenpipe-app-tauri/lib/live-views/onboarding-activation.ts](apps/screenpipe-app-tauri/lib/live-views/onboarding-activation.ts)
- [apps/screenpipe-app-tauri/lib/live-views/onboarding-goals.ts](apps/screenpipe-app-tauri/lib/live-views/onboarding-goals.ts)
- [apps/screenpipe-app-tauri/lib/live-views/onboarding-live-view.ts](apps/screenpipe-app-tauri/lib/live-views/onboarding-live-view.ts)
- [apps/screenpipe-app-tauri/scripts/probe-screen-recording-permission-state.sh](apps/screenpipe-app-tauri/scripts/probe-screen-recording-permission-state.sh)
- [apps/screenpipe-app-tauri/src-tauri/src/disk_pressure_notifications.rs](apps/screenpipe-app-tauri/src-tauri/src/disk_pressure_notifications.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/notifications/client.rs](apps/screenpipe-app-tauri/src-tauri/src/notifications/client.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs](apps/screenpipe-app-tauri/src-tauri/src/permissions.rs)
- [crates/screenpipe-engine/src/disk_pressure.rs](crates/screenpipe-engine/src/disk_pressure.rs)
- [crates/screenpipe-events/src/custom_events/disk_pressure.rs](crates/screenpipe-events/src/custom_events/disk_pressure.rs)
- [docs/assets/pr/live-view-focus-mode/canvas-first.png](docs/assets/pr/live-view-focus-mode/canvas-first.png)
- [docs/pr-assets/active-recording-volume/after.png](docs/pr-assets/active-recording-volume/after.png)
- [docs/pr-assets/active-recording-volume/before.png](docs/pr-assets/active-recording-volume/before.png)
- [docs/pr-assets/active-recording-volume/recovered.png](docs/pr-assets/active-recording-volume/recovered.png)
- [docs/pr-assets/low-storage-recovery/after.png](docs/pr-assets/low-storage-recovery/after.png)
- [docs/pr-assets/low-storage-recovery/before.png](docs/pr-assets/low-storage-recovery/before.png)
- [docs/pr-assets/low-storage-recovery/error.png](docs/pr-assets/low-storage-recovery/error.png)

</details>



## Purpose and scope

This page describes the onboarding flow, OS-permission checks and recovery, engine-startup entry points, and first-run learning-window handoff. The supplied source excerpts establish the frontend and Rust permission interfaces, but do not include the implementation of `useHealthCheck` or `EngineStartup`; those components’ internal behavior is therefore not inferred here. [apps/screenpipe-app-tauri/app/onboarding/page.tsx:7-24](), [apps/screenpipe-app-tauri/app/(main)/home/page.tsx:85-87](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:12-15]()

Sources: [apps/screenpipe-app-tauri/app/onboarding/page.tsx:7-24](), [apps/screenpipe-app-tauri/app/(main)/home/page.tsx:85-87](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:12-15]()

## Onboarding Flow

The onboarding route imports the login, acquisition, permissions, timeline-choice, engine-startup, plan-selection, and final-setup components, and uses `useOnboarding` to access persisted onboarding state. Its slide-key type includes `login`, `acquisition`, `permissions`, `timeline`, `engine`, `plan`, `recommended-setup`, and `first-task`. The route also defines a fixed 500×680 onboarding-window size. [apps/screenpipe-app-tauri/app/onboarding/page.tsx:12-21](), [apps/screenpipe-app-tauri/app/onboarding/page.tsx:48-70]()

### Onboarding State Machine

`useOnboarding` is a Zustand store whose state includes `onboardingData`, `isLoading`, and `error`. Its initial data marks onboarding incomplete and includes persisted completion, current-step, first-run-summary, and trial-activation fields. `loadOnboardingStatus` calls `commands.getOnboardingStatus()` and places the returned data in the store when the command succeeds; errors are captured in the store and loading is cleared. [apps/screenpipe-app-tauri/lib/hooks/use-onboarding.tsx:43-69](), [apps/screenpipe-app-tauri/lib/hooks/use-onboarding.tsx:71-91]()

The onboarding route’s `persistOnboardingStepWithRetry` calls `commands.setOnboardingStep(step)`, retries once after a 300 ms delay, and throws the final error if both attempts fail. [apps/screenpipe-app-tauri/app/onboarding/page.tsx:69-70](), [apps/screenpipe-app-tauri/app/onboarding/page.tsx:112-129]()

**Diagram: Onboarding route and persisted-state code entities**

```mermaid
flowchart TD
    Route["app/onboarding/page.tsx"] --> Hook["useOnboarding"]
    Route --> Login["OnboardingLogin"]
    Route --> Permissions["PermissionsStep"]
    Route --> Timeline["TimelineChoice"]
    Route --> Engine["EngineStartup"]
    Route --> Plan["PlanSelectionStep"]
    Route --> Final["FinalSetupStep"]
    Hook --> Status["commands.getOnboardingStatus"]
    Route --> Persist["persistOnboardingStepWithRetry"]
    Persist --> StepCommand["commands.setOnboardingStep"]
```

Sources: [apps/screenpipe-app-tauri/app/onboarding/page.tsx:12-21](), [apps/screenpipe-app-tauri/app/onboarding/page.tsx:48-70](), [apps/screenpipe-app-tauri/app/onboarding/page.tsx:112-129](), [apps/screenpipe-app-tauri/lib/hooks/use-onboarding.tsx:43-91]()

### Login Gate

`OnboardingLogin` accepts `handleNextSlide` and an optional `suppressAutoAdvance` prop. It imports `useSettings`, the Tauri `commands` interface, PostHog, and `isDevLoginSkipEnabled`; the available excerpt also shows that its background canvas animation is scheduled with `requestAnimationFrame` and cancelled on cleanup. The login flow’s detailed authentication and slide-transition behavior is not included in the supplied excerpt. [apps/screenpipe-app-tauri/components/onboarding/login-gate.tsx:6-25](), [apps/screenpipe-app-tauri/components/onboarding/login-gate.tsx:33-115]()

Sources: [apps/screenpipe-app-tauri/components/onboarding/login-gate.tsx:6-25](), [apps/screenpipe-app-tauri/components/onboarding/login-gate.tsx:33-115]()

### Permission Checks

`PermissionsStep` defines a `PermissionDef` interface with an identifier, display content, asynchronous `check` and `request` functions, and an optional `macOnly` flag. The visible permission definitions include microphone and accessibility. Microphone uses `commands.checkMicrophonePermission()` and `commands.requestPermission("microphone")`. Accessibility is marked macOS-only; it uses a silent permission check before the user requests access, then uses `checkAccessibilityPermissionLiveCmd()` after an explicit request. The request calls `requestPermissionWithFlow("accessibility")`. [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:27-35](), [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:163-189]()

The component tracks permission statuses and request/polling state. Its comments explain that accessibility is polled silently until requested, because the live probe can enroll the app in the Accessibility list or surface a system prompt. Its `refocusAppWindow` helper attempts to show, unminimize, and focus the app window after the user interacts with system settings. [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:138-161](), [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:37-48]()

At the native boundary, `OSPermission` enumerates screen recording, microphone, accessibility, automation, input monitoring, and calendar permissions. `microphone_required` computes whether microphone access is needed from `RecordingSettings`: audio must not be disabled and `audio_capture_mode` must not equal `"disabled"` (case-insensitively). [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:12-26]()

| Concern | Code entity | Behavior established by the supplied source |
|---|---|---|
| Microphone permission | `commands.checkMicrophonePermission()` | Used by `PermissionsStep` to check microphone access. [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:164-172]() |
| Microphone request | `commands.requestPermission("microphone")` | Used by `PermissionsStep` to request microphone access. [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:164-172]() |
| Accessibility check | `checkAccessibilityPermissionCmd()` / `checkAccessibilityPermissionLiveCmd()` | The check changes to the live variant after the user requests accessibility access. [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:157-186]() |
| Effective audio requirement | `microphone_required` | Requires audio to be enabled both by `disable_audio` and by `audio_capture_mode`. [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:12-15]() |
| Native permission types | `OSPermission` | Defines six OS-permission variants. [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:17-26]() |

Sources: [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:27-35](), [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:37-48](), [apps/screenpipe-app-tauri/components/onboarding/permissions-step.tsx:138-189](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:12-26]()

### Timeline Choice

`TimelineChoice` lets the user choose whether screenshots are enabled. It treats a device tier equal to `"low"` (case-insensitively) as low tier; missing or unknown tiers are treated as non-low. Screenshots are recommended on non-low tiers and not recommended on low tiers. The component’s comment states that this step persists capture settings and that the following engine step owns applying them to `CaptureSession`. [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.tsx:17-26](), [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.tsx:154-175]()

The timeline choice includes an in-UI preview implemented with CSS keyframes and describes capture bounds, including skipping incognito windows and allowing app exclusions in settings. The component’s tests verify that choosing an option updates only `disableScreenshots`, and that a failed settings write prevents advancing until a retry succeeds. [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.tsx:28-62](), [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.tsx:131-152](), [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.test.tsx:43-64](), [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.test.tsx:130-174]()

Sources: [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.tsx:17-26](), [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.tsx:28-62](), [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.tsx:131-175](), [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.test.tsx:43-64](), [apps/screenpipe-app-tauri/components/onboarding/timeline-choice.test.tsx:130-174]()

### Engine Startup & Readiness

The onboarding route imports `EngineStartup` and assigns the `"engine"` slide key. The supplied onboarding test mocks `EngineStartup` as a component that accepts `handleNextSlide`; it does not establish the production component’s startup, readiness, or health-check implementation. [apps/screenpipe-app-tauri/app/onboarding/page.tsx:12-19](), [apps/screenpipe-app-tauri/app/onboarding/page.tsx:48-56](), [apps/screenpipe-app-tauri/app/onboarding/page.test.tsx:165-172]()

The home route imports `useHealthCheck`. The provided source excerpt does not include the hook implementation, its transport, response schema, polling cadence, or any grace-period logic; those details cannot be verified from the available files. [apps/screenpipe-app-tauri/app/(main)/home/page.tsx:85-87]()

| Entry point | Verified information |
|---|---|
| `EngineStartup` | Imported by the onboarding route and represented by the `"engine"` slide key. [apps/screenpipe-app-tauri/app/onboarding/page.tsx:12-19](), [apps/screenpipe-app-tauri/app/onboarding/page.tsx:48-56]() |
| `useHealthCheck` | Imported by the home route; implementation details are not present in the supplied excerpt. [apps/screenpipe-app-tauri/app/(main)/home/page.tsx:85-87]() |

**Diagram: Startup and health-check code entry points**

```mermaid
flowchart LR
    OnboardingRoute["app/onboarding/page.tsx"] --> EngineStartup["EngineStartup"]
    HomeRoute["app/(main)/home/page.tsx"] --> HealthHook["useHealthCheck"]
    EngineStartup -. "implementation not included" .-> StartupDetails["Startup and readiness details unavailable"]
    HealthHook -. "implementation not included" .-> HealthDetails["Health transport and response details unavailable"]
```

Sources: [apps/screenpipe-app-tauri/app/onboarding/page.tsx:12-19](), [apps/screenpipe-app-tauri/app/onboarding/page.tsx:48-56](), [apps/screenpipe-app-tauri/app/(main)/home/page.tsx:85-87]()

### First-Run Learning Window

`useOnboarding.completeOnboarding(context)` requests native completion through `commands.completeOnboarding()`. On success, it updates local onboarding state to completed and sets a local `completedAt` value. Its comments explicitly state that the learning window is not started in the onboarding webview: webviews do not share a `localStorage` partition, so Home derives the window from the `completedAt` value persisted by Rust. [apps/screenpipe-app-tauri/lib/hooks/use-onboarding.tsx:93-143]()

On the ordinary `setup_finished` path, completion navigates to Home. The hook’s comments identify Home as the location where the learning window runs and where the summary chat appears when the window resolves. The Home route imports `useFirstRunLearningWindow`, `TrialActivationSummaryExperience`, and `TrialActivationUnlockPrompt`; the supplied excerpt does not show how the learning-window hook calculates its phases or timing. [apps/screenpipe-app-tauri/lib/hooks/use-onboarding.tsx:144-161](), [apps/screenpipe-app-tauri/app/(main)/home/page.tsx:125-135]()

**Diagram: Completion handoff from onboarding to Home**

```mermaid
sequenceDiagram
    participant Onboarding as "useOnboarding.completeOnboarding"
    participant Native as "commands.completeOnboarding"
    participant Home as "app/(main)/home/page.tsx"
    participant Learning as "useFirstRunLearningWindow"
    Onboarding->>Native: "Request native completion"
    Native-->>Onboarding: "Completion result"
    Note over Onboarding,Home: "Rust-persisted completedAt is used across webviews"
    Onboarding->>Home: "Emit navigate event for setup_finished"
    Home->>Learning: "Import learning-window hook"
```

Sources: [apps/screenpipe-app-tauri/lib/hooks/use-onboarding.tsx:93-143](), [apps/screenpipe-app-tauri/lib/hooks/use-onboarding.tsx:144-161](), [apps/screenpipe-app-tauri/app/(main)/home/page.tsx:125-135]()

## Permission Recovery

`PermissionRecoveryPage` uses `commands.doPermissionsCheck(false)` to check permission state. It runs an initial check and repeats checks every three seconds. A generation counter prevents an older asynchronous result from overwriting a newer check; the counter is incremented during cleanup to invalidate outstanding work. [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx:142-154](), [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx:175-186]()

On macOS, the page also checks keychain status with `commands.getKeychainStatus()`. It treats `"enabled"` and `"unavailable"` as granted; other successful states are marked denied. The page derives whether microphone access is required from settings through `isMicrophoneRequired(settings)`. The available excerpt begins a `canRecover` predicate that requires loaded settings, a successful permission result, screen recording in `"granted"` or `"notNeeded"` state, and—when audio is enabled—microphone in one of those states. [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx:128-140](), [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx:156-173](), [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx:188-190]()

The Rust permission layer models macOS screen-recording access with `Denied`, `Granted`, `GrantedNeedsRestart`, and `RevokedButCached`. It compares a cached screen-capture preflight with a direct TCC preflight: disagreement maps to a grant that needs restart or a revocation hidden by cached state. Only `Granted` is usable in the current process. [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:28-37](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:46-57](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:67-108]()

`restart_after_screen_recording_permission` is a Tauri command. It guards against duplicate restarts, performs bounded pre-exit teardown, and requests an app relaunch after a 250 ms delay. Its comment specifies that restart occurs only after the user explicitly clicks the in-app action; dismissing the native permission sheet is not treated as consent to relaunch. [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:110-156]()

**Diagram: Permission recovery and macOS screen-recording state**

```mermaid
flowchart TD
    Recovery["PermissionRecoveryPage"] --> Check["commands.doPermissionsCheck(false)"]
    Recovery --> Poll["Repeat checks every 3000 ms"]
    Recovery --> Keychain["commands.getKeychainStatus"]
    Check --> CanRecover["canRecover predicate"]
    Keychain --> Recovery
    CanRecover --> State["screenRecording and microphone statuses"]
    State --> RustState["screen_recording_permission_state"]
    RustState --> Cached["ScreenCaptureAccess.preflight"]
    RustState --> TCC["direct_tcc_screen_recording_preflight"]
    Cached --> Map["screen_recording_permission_state_from_checks"]
    TCC --> Map
    Map --> Usable["screen_recording_permission_usable_in_process"]
    Map --> Restart["restart_after_screen_recording_permission"]
    Restart --> Teardown["run_pre_exit_teardown"]
    Restart --> Relaunch["request_app_relaunch"]
```

Sources: [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx:128-154](), [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx:156-190](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:28-37](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:46-57](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:67-108](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:110-156]()

Sources: [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx:128-154](), [apps/screenpipe-app-tauri/app/permission-recovery/page.tsx:156-190](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:28-37](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:46-57](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:67-108](), [apps/screenpipe-app-tauri/src-tauri/src/permissions.rs:110-156]()

## Health Check System

The Home route imports `useHealthCheck`, establishing it as a frontend entry point for health-related behavior. The supplied content does not include the hook’s definition or its consumers, so it does not substantiate claims about WebSocket use, `/health` polling, health-response fields, recording-engine status, or a server-down grace period. [apps/screenpipe-app-tauri/app/(main)/home/page.tsx:85-87]()

Sources: [apps/screenpipe-app-tauri/app/(main)/home/page.tsx:85-87]()

---

# Page: Account & Billing

# Account & Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/app-entitlement-gate.test.tsx](apps/screenpipe-app-tauri/components/app-entitlement-gate.test.tsx)
- [apps/screenpipe-app-tauri/components/app-entitlement-gate.tsx](apps/screenpipe-app-tauri/components/app-entitlement-gate.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/chat-composer.tsx](apps/screenpipe-app-tauri/components/chat/standalone/chat-composer.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-composer-shell.escape.test.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-composer-shell.escape.test.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-composer-shell.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-composer-shell.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-context-usage.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-context-usage.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.tsx](apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.tsx)
- [apps/screenpipe-app-tauri/components/plan-expiration-notice.test.tsx](apps/screenpipe-app-tauri/components/plan-expiration-notice.test.tsx)
- [apps/screenpipe-app-tauri/components/plan-expiration-notice.tsx](apps/screenpipe-app-tauri/components/plan-expiration-notice.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/account-section.subscription-gate.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/account-section.subscription-gate.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/account-data-sync-card.tsx](apps/screenpipe-app-tauri/components/settings/account-data-sync-card.tsx)
- [apps/screenpipe-app-tauri/components/settings/account-plan-options.test.ts](apps/screenpipe-app-tauri/components/settings/account-plan-options.test.ts)
- [apps/screenpipe-app-tauri/components/settings/account-plan-options.tsx](apps/screenpipe-app-tauri/components/settings/account-plan-options.tsx)
- [apps/screenpipe-app-tauri/components/settings/account-section.tsx](apps/screenpipe-app-tauri/components/settings/account-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/business-upgrade-card.test.tsx](apps/screenpipe-app-tauri/components/settings/business-upgrade-card.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/business-upgrade-card.tsx](apps/screenpipe-app-tauri/components/settings/business-upgrade-card.tsx)
- [apps/screenpipe-app-tauri/components/settings/team-section.tsx](apps/screenpipe-app-tauri/components/settings/team-section.tsx)
- [apps/screenpipe-app-tauri/components/usage/context-usage-panel.test.tsx](apps/screenpipe-app-tauri/components/usage/context-usage-panel.test.tsx)
- [apps/screenpipe-app-tauri/components/usage/context-usage-panel.tsx](apps/screenpipe-app-tauri/components/usage/context-usage-panel.tsx)
- [apps/screenpipe-app-tauri/components/usage/usage-limit-row.tsx](apps/screenpipe-app-tauri/components/usage/usage-limit-row.tsx)
- [apps/screenpipe-app-tauri/components/usage/usage-limits-panel.test.tsx](apps/screenpipe-app-tauri/components/usage/usage-limits-panel.test.tsx)
- [apps/screenpipe-app-tauri/components/usage/usage-limits-panel.tsx](apps/screenpipe-app-tauri/components/usage/usage-limits-panel.tsx)
- [apps/screenpipe-app-tauri/components/usage/usage-meter.tsx](apps/screenpipe-app-tauri/components/usage/usage-meter.tsx)
- [apps/screenpipe-app-tauri/components/usage/usage-popover.test.tsx](apps/screenpipe-app-tauri/components/usage/usage-popover.test.tsx)
- [apps/screenpipe-app-tauri/components/usage/usage-popover.tsx](apps/screenpipe-app-tauri/components/usage/usage-popover.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/chat-cost-limit-upgrade.spec.ts](apps/screenpipe-app-tauri/e2e/specs/chat-cost-limit-upgrade.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/zz-audio-fallback-reverify.spec.ts](apps/screenpipe-app-tauri/e2e/specs/zz-audio-fallback-reverify.spec.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/team-api-contract.test.ts](apps/screenpipe-app-tauri/lib/__tests__/team-api-contract.test.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/team-crypto.test.ts](apps/screenpipe-app-tauri/lib/__tests__/team-crypto.test.ts)
- [apps/screenpipe-app-tauri/lib/app-entitlement.test.ts](apps/screenpipe-app-tauri/lib/app-entitlement.test.ts)
- [apps/screenpipe-app-tauri/lib/app-entitlement.ts](apps/screenpipe-app-tauri/lib/app-entitlement.ts)
- [apps/screenpipe-app-tauri/lib/auth-guard.test.tsx](apps/screenpipe-app-tauri/lib/auth-guard.test.tsx)
- [apps/screenpipe-app-tauri/lib/auth-guard.tsx](apps/screenpipe-app-tauri/lib/auth-guard.tsx)
- [apps/screenpipe-app-tauri/lib/business-upgrade-offer.test.ts](apps/screenpipe-app-tauri/lib/business-upgrade-offer.test.ts)
- [apps/screenpipe-app-tauri/lib/business-upgrade-offer.ts](apps/screenpipe-app-tauri/lib/business-upgrade-offer.ts)
- [apps/screenpipe-app-tauri/lib/chat/__tests__/context-usage.test.ts](apps/screenpipe-app-tauri/lib/chat/__tests__/context-usage.test.ts)
- [apps/screenpipe-app-tauri/lib/chat/__tests__/conversation-title.test.ts](apps/screenpipe-app-tauri/lib/chat/__tests__/conversation-title.test.ts)
- [apps/screenpipe-app-tauri/lib/chat/__tests__/quota-errors.test.ts](apps/screenpipe-app-tauri/lib/chat/__tests__/quota-errors.test.ts)
- [apps/screenpipe-app-tauri/lib/chat/context-usage.ts](apps/screenpipe-app-tauri/lib/chat/context-usage.ts)
- [apps/screenpipe-app-tauri/lib/chat/conversation-title.ts](apps/screenpipe-app-tauri/lib/chat/conversation-title.ts)
- [apps/screenpipe-app-tauri/lib/chat/quota-errors.ts](apps/screenpipe-app-tauri/lib/chat/quota-errors.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-usage-status.test.tsx](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-usage-status.test.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-team.ts](apps/screenpipe-app-tauri/lib/hooks/use-team.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx](apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx)
- [apps/screenpipe-app-tauri/lib/team-crypto.ts](apps/screenpipe-app-tauri/lib/team-crypto.ts)
- [docs/pr-assets/ai-limit-preset-scope/hosted-vs-cursor.png](docs/pr-assets/ai-limit-preset-scope/hosted-vs-cursor.png)
- [packages/ai-gateway/src/test/cloudflare-chat-routing.unit.test.ts](packages/ai-gateway/src/test/cloudflare-chat-routing.unit.test.ts)

</details>



## Purpose and scope

Section 3.9 documents the desktop app’s account and billing surface: account settings, authentication and entitlement checks, subscription and AI-usage interfaces, data-sync controls, and team-management entry points. The desktop UI uses account state and server-derived entitlement data to decide what to show; team administration is web-based. [apps/screenpipe-app-tauri/components/settings/account-section.tsx:144-161](), [apps/screenpipe-app-tauri/components/app-entitlement-gate.tsx:114-170](), [apps/screenpipe-app-tauri/components/settings/team-section.tsx:33-41]()

Sources: [apps/screenpipe-app-tauri/components/settings/account-section.tsx:144-161](), [apps/screenpipe-app-tauri/components/app-entitlement-gate.tsx:114-170](), [apps/screenpipe-app-tauri/components/settings/team-section.tsx:33-41]()

---

## Entitlement & Access Control

`AppEntitlementGate` is the app-level access boundary. It reads the current user from `useSettings`, obtains managed-deployment and authentication state from `useManagedPolicy`, then derives entitlement, subscription, local policy, and refresh state through helpers in `app-entitlement.ts`. [apps/screenpipe-app-tauri/components/app-entitlement-gate.tsx:114-170]()

`AppUser` can carry both legacy/profile fields (`app_entitled`, `subscription_plan`) and a structured `entitlement` object. The latter describes plan, source, status, timestamps, and feature flags such as `app`, `cloud`, `integrations`, and `team`. It may also contain `enterprise_account` details, including `team_id`, role, and build-access policy. [apps/screenpipe-app-tauri/lib/app-entitlement.ts:8-79]()

### Entitlement Logic: Natural Language to Code

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Anonymous["Anonymous_or_signed_out"]
        Paid["Paid_or_subscription_user"]
        Enterprise["Managed_or_enterprise_user"]
        Hydrating["Token_hydration_transition"]
        Offline["Cached_entitlement_or_grace"]
    end

    subgraph "Code_Entity_Space"
        Gate["AppEntitlementGate"]
        User["AppUser"]
        Entitlement["AppEntitlement"]
        AppCheck["hasAppEntitlement"]
        Policy["getLocalPlanPolicy"]
        Refresh["needsAppEntitlementRefresh"]
        Managed["useManagedPolicy"]
        Hydration["isTokenHydrationPending"]
    end

    Anonymous --> Gate
    Paid --> User
    Enterprise --> Managed
    Hydrating --> Hydration
    Offline --> Entitlement
    Gate --> AppCheck
    Gate --> Policy
    Gate --> Refresh
```

The gate computes `hasAppEntitlement`, `hasConsumerAppSubscription`, `getLocalPlanPolicy`, and `needsAppEntitlementRefresh` from the current user. It also reads `getEnterpriseAccount` and checks whether the current route is onboarding. [apps/screenpipe-app-tauri/components/app-entitlement-gate.tsx:159-172]()

The entitlement model distinguishes app access from other capabilities: the structured feature set includes separate `app`, `local_recording`, `cloud`, `integrations`, `team`, and `enterprise` flags. [apps/screenpipe-app-tauri/lib/app-entitlement.ts:26-48]()

Entitlement evidence is time-sensitive. The module defines a 72-hour maximum staleness interval, a clock-skew allowance, and a token-hydration grace interval; tests exercise stale entitlement refresh, active access, grace-window access, and the paid-policy deadline. [apps/screenpipe-app-tauri/lib/app-entitlement.ts:81-87](), [apps/screenpipe-app-tauri/lib/app-entitlement.test.ts:81-125](), [apps/screenpipe-app-tauri/lib/app-entitlement.test.ts:128-168]()

The gate supports explicit development controls. Billing bypass and login-skip are separate decisions: `isDevBillingBypassEnabled` considers development, E2E, and force-gate settings, while `isDevLoginSkipEnabled` requires its dedicated build flag. [apps/screenpipe-app-tauri/lib/app-entitlement.ts:103-150]()

**Tested behavior:** the gate tests drive account state through mocked `useSettings` and Tauri commands, including recorder stop/spawn behavior. They verify that an explicitly enabled development login-skip build can render the app without a user. [apps/screenpipe-app-tauri/components/app-entitlement-gate.test.tsx:15-32](), [apps/screenpipe-app-tauri/components/app-entitlement-gate.test.tsx:143-160]()

Sources: [apps/screenpipe-app-tauri/components/app-entitlement-gate.tsx:114-172](), [apps/screenpipe-app-tauri/lib/app-entitlement.ts:8-48](), [apps/screenpipe-app-tauri/lib/app-entitlement.ts:81-150](), [apps/screenpipe-app-tauri/lib/app-entitlement.test.ts:81-168](), [apps/screenpipe-app-tauri/components/app-entitlement-gate.test.tsx:15-32](), [apps/screenpipe-app-tauri/components/app-entitlement-gate.test.tsx:143-160]()

---

## Authentication & Login

`AccountSection` obtains `settings`, `updateSettings`, and `loadUser` from `useSettings`. The component imports Tauri commands and the deep-link listener, and its settings search index exposes sign-in and logout as account controls. [apps/screenpipe-app-tauri/components/settings/account-section.tsx:9-23](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:24-57](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:144-148]()

`AuthGuard` provides a separate session-maintenance layer. Its login action opens the configured `/login` page through the Tauri shell plugin, falling back to `window.open` if the plugin import fails. A signed-out toast provides a sign-in action and has a cooldown to avoid repeated notifications. [apps/screenpipe-app-tauri/lib/auth-guard.tsx:16-20](), [apps/screenpipe-app-tauri/lib/auth-guard.tsx:40-68]()

### Authentication and Entitlement: Natural Language to Code

```mermaid
sequenceDiagram
    participant Settings as "AccountSection"
    participant State as "useSettings"
    participant Guard as "AuthGuard"
    participant Gate as "AppEntitlementGate"
    participant Web as "screenpipeWebUrl /login"

    Settings->>State: "reads settings.user, loadUser, updateSettings"
    Guard->>Web: "openLogin"
    Guard->>State: "AuthGuard reads session token and user state"
    State->>Gate: "AppUser passed through settings state"
    Gate->>Gate: "hasAppEntitlement and managed-policy checks"
```

The `AuthGuard` recognizes the website’s configured auth host as the session authority and deliberately excludes the AI inference gateway from session-expiry classification. For a non-production web-base override, only that override host is treated as the auth authority. [apps/screenpipe-app-tauri/lib/auth-guard.tsx:132-167]()

Session verification can be triggered on window focus or visibility changes; `shouldReverifyOnFocus` skips hidden documents and enforces a cooldown. The guard also defines a ten-minute periodic check interval. [apps/screenpipe-app-tauri/lib/auth-guard.tsx:16-38]()

**Account-state consistency:** the account subscription regression test documents that a persisted `cloud_subscribed` value alone is insufficient to show an active cloud plan when the token has not hydrated. The active subscriber predicate is `isSignedInCloudSubscriber`, which aligns the plan card with the signed-in header. [apps/screenpipe-app-tauri/components/settings/__tests__/account-section.subscription-gate.test.tsx:5-17](), [apps/screenpipe-app-tauri/components/settings/__tests__/account-section.subscription-gate.test.tsx:156-194]()

Sources: [apps/screenpipe-app-tauri/components/settings/account-section.tsx:9-23](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:24-57](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:144-148](), [apps/screenpipe-app-tauri/lib/auth-guard.tsx:16-68](), [apps/screenpipe-app-tauri/lib/auth-guard.tsx:132-167](), [apps/screenpipe-app-tauri/components/settings/__tests__/account-section.subscription-gate.test.tsx:5-17](), [apps/screenpipe-app-tauri/components/settings/__tests__/account-section.subscription-gate.test.tsx:156-194]()

---

## Subscription & Billing

### Checkout Process

The account settings module defines web endpoints for the account page, billing page, subscription checkout, cloud subscription status, and user data-sync API. [apps/screenpipe-app-tauri/components/settings/account-section.tsx:88-101]()

The module includes a helper that treats a non-empty plan as an existing Stripe subscription except when the normalized plan is `none` or `lifetime`. The account component also tracks checkout activity with `checkoutBusy` and imports plan-selection, business-upgrade, and pending-checkout helpers. [apps/screenpipe-app-tauri/components/settings/account-section.tsx:110-114](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:144-161](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:63-78]()

Plan and payment state should not be conflated. `AppUser.has_payment_method` is server-derived and may be absent in older responses; its type documentation explicitly warns that a plan label does not prove that a payment method exists. `entitlement_source` records why access was granted, with `manual` described as a cardless signup grant. [apps/screenpipe-app-tauri/lib/app-entitlement.ts:59-79]()

The account section’s search index exposes subscription, billing, plan, upgrade, and management controls. The provided source excerpt establishes the endpoint constants and component state, but does not include the checkout handler implementation; checkout request parameters and post-checkout polling behavior are therefore not specified here. [apps/screenpipe-app-tauri/components/settings/account-section.tsx:13-16](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:88-101](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:144-161]()

Sources: [apps/screenpipe-app-tauri/components/settings/account-section.tsx:13-16](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:63-78](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:88-114](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:144-161](), [apps/screenpipe-app-tauri/lib/app-entitlement.ts:59-79]()

---

## AI Usage Tracking

AI usage is surfaced through `useUsageStatusQuery`, which fetches usage data from the AI gateway. Its data model distinguishes account tiers (`anonymous`, `logged_in`, `subscribed`, `business_max`, `business_ultra`) and includes daily usage, remaining allowance, reset time, hosted-AI allowance data, and optional upgrade eligibility. [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:6-12](), [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:24-29](), [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:64-83]()

### Usage Status Data Flow

```mermaid
graph LR
    subgraph "Gateway"
        Endpoint["fetchAiGateway /v1/usage"]
    end

    subgraph "Desktop_App"
        Query["useUsageStatusQuery"]
        Parse["parseHostedAiUsage"]
        Status["UsageStatus"]
        Banner["UpgradeQuotaBanner"]
    end

    Endpoint --> Query
    Query --> Parse
    Parse --> Status
    Status --> Banner
```

The usage hook describes quota as weighted: `remaining` uses the gateway’s weighted units, so the number of messages available for a particular model depends on that model’s `query_weight`. Usage is `null` before data is available and when the current provider bypasses the hosted gateway, such as a BYOK provider. [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:14-22]()

The hook sets a five-minute polling interval. Its hosted-allowance parser validates lane, accounting technique, reset timestamp, numeric bounds, and window duration before accepting allowance data. [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:93-95](), [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:97-133]()

`UpgradeQuotaBanner` is a usage-driven, dismissible upgrade prompt. It only applies when the active preset uses hosted allowance; it considers exhausted hosted-AI allowances and legacy cost limits, and uses validated server-provided upgrade actions when available. [apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.tsx:26-38](), [apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.tsx:45-71](), [apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.tsx:99-129]()

Sources: [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:6-22](), [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:24-29](), [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:64-95](), [apps/screenpipe-app-tauri/lib/hooks/use-usage-status.tsx:97-133](), [apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.tsx:26-38](), [apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.tsx:45-71](), [apps/screenpipe-app-tauri/components/chat/standalone/upgrade-quota-banner.tsx:99-129]()

---

## Team Management

The desktop `TeamSection` is an entry point to web-based team management. It considers a user to have a team account if the deployment is managed, the enterprise account has a `team_id`, or the user has a business subscription plan. The button opens the account dashboard for an existing team account, or the team marketing page otherwise. [apps/screenpipe-app-tauri/components/settings/team-section.tsx:30-41](), [apps/screenpipe-app-tauri/components/settings/team-section.tsx:61-75]()

The `useTeam` hook handles team data for desktop features. It stores the team encryption key in the Tauri settings store under `team_key_<teamId>` rather than in browser `localStorage`. The hook loads and imports the key, and saves exported key material through `getStore()`. [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:18-22](), [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:72-97]()

With a user token, `fetchTeam` requests team information from `/api/team`. If a team is present, it loads the local team key, records whether that key is missing, and—when the current role is admin and the key is available—attempts to create an invite link. Member and config fetches are then started in parallel. [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:127-132](), [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:156-223]()

The invite flow posts to `/api/team/invite` and places the exported team key in the URL fragment. The fragment is not sent to the server, keeping the key transfer separate from the invite-token request. [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:134-153](), [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:188-200]()

Sources: [apps/screenpipe-app-tauri/components/settings/team-section.tsx:30-41](), [apps/screenpipe-app-tauri/components/settings/team-section.tsx:61-75](), [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:18-22](), [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:72-97](), [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:127-153](), [apps/screenpipe-app-tauri/lib/hooks/use-team.ts:156-223]()

---

## Sync Settings

`AccountSection` indexes account-level sync controls for data sync, device name, scheduled-task sync, memories sync, connection sync, and remote-sync restart. Its component imports `AccountDataSyncCard`, `useSettings`, `useManagedPolicy`, sync-fetch helpers, and Tauri event support. [apps/screenpipe-app-tauri/components/settings/account-section.tsx:13-23](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:24-57]()

The component tracks separate pending states for pipe, memories, and connection sync; it also tracks data-sync saving, errors, device loading, device errors, a device-list revision, and synced devices. These state fields indicate that sync controls and device listing have independent UI lifecycles. [apps/screenpipe-app-tauri/components/settings/account-section.tsx:144-161]()

The account search index identifies the settings exposed for these operations: `Data sync`, `Device name`, `Sync scheduled tasks across devices`, `Memories sync across devices`, `Connection sync across devices`, and `Restart remote sync`. [apps/screenpipe-app-tauri/components/settings/account-section.tsx:16-22]()

The supplied excerpt for `AccountSection` does not include the event handlers or API request implementation for each sync toggle. It does identify the configured `/api/user/data-sync` endpoint and imports `syncFetchOrThrow` and `tauriFetchWithDeadline` for sync-related network work. [apps/screenpipe-app-tauri/components/settings/account-section.tsx:51-57](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:98-101]()

Sources: [apps/screenpipe-app-tauri/components/settings/account-section.tsx:13-23](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:24-57](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:98-101](), [apps/screenpipe-app-tauri/components/settings/account-section.tsx:144-161]()

---

# Page: Diagnostics & Feedback

# Diagnostics & Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/__tests__/sidebar-footer.test.tsx](apps/screenpipe-app-tauri/components/__tests__/sidebar-footer.test.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/team-invite-popover.test.tsx](apps/screenpipe-app-tauri/components/__tests__/team-invite-popover.test.tsx)
- [apps/screenpipe-app-tauri/components/feedback-dialog.tsx](apps/screenpipe-app-tauri/components/feedback-dialog.tsx)
- [apps/screenpipe-app-tauri/components/share-logs-button.test.tsx](apps/screenpipe-app-tauri/components/share-logs-button.test.tsx)
- [apps/screenpipe-app-tauri/components/share-logs-button.tsx](apps/screenpipe-app-tauri/components/share-logs-button.tsx)
- [apps/screenpipe-app-tauri/components/sidebar-footer.tsx](apps/screenpipe-app-tauri/components/sidebar-footer.tsx)
- [apps/screenpipe-app-tauri/components/team-invite-popover.tsx](apps/screenpipe-app-tauri/components/team-invite-popover.tsx)
- [apps/screenpipe-app-tauri/lib/utils/feedback-attachments.test.ts](apps/screenpipe-app-tauri/lib/utils/feedback-attachments.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/feedback-attachments.ts](apps/screenpipe-app-tauri/lib/utils/feedback-attachments.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/analytics.rs](apps/screenpipe-app-tauri/src-tauri/src/analytics.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs](apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/backfill.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/backfill.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/export_filter.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/export_filter.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/mod.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/mod.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/log_files.rs](apps/screenpipe-app-tauri/src-tauri/src/log_files.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/media_commands.rs](apps/screenpipe-app-tauri/src-tauri/src/media_commands.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/process_exit.rs](apps/screenpipe-app-tauri/src-tauri/src/process_exit.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs](apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs)
- [apps/screenpipe-app-tauri/src-tauri/tests/enterprise_sync_test.rs](apps/screenpipe-app-tauri/src-tauri/tests/enterprise_sync_test.rs)
- [crates/screenpipe-db/src/db/semantic.rs](crates/screenpipe-db/src/db/semantic.rs)
- [crates/screenpipe-db/src/db/starred.rs](crates/screenpipe-db/src/db/starred.rs)
- [crates/screenpipe-db/src/migrations/20261016210000_starred_session_sync.sql](crates/screenpipe-db/src/migrations/20261016210000_starred_session_sync.sql)
- [crates/screenpipe-db/src/migrations/20261021170000_parsed_frame_time_index.sql](crates/screenpipe-db/src/migrations/20261021170000_parsed_frame_time_index.sql)
- [crates/screenpipe-db/src/storage/maintenance.rs](crates/screenpipe-db/src/storage/maintenance.rs)
- [crates/screenpipe-db/src/storage/read_schema.rs](crates/screenpipe-db/src/storage/read_schema.rs)
- [crates/screenpipe-db/src/storage/reader.rs](crates/screenpipe-db/src/storage/reader.rs)
- [crates/screenpipe-db/tests/range_export_frame_sources_test.rs](crates/screenpipe-db/tests/range_export_frame_sources_test.rs)
- [crates/screenpipe-db/tests/semantic_storage_test.rs](crates/screenpipe-db/tests/semantic_storage_test.rs)
- [crates/screenpipe-db/tests/snapshot_compaction_test.rs](crates/screenpipe-db/tests/snapshot_compaction_test.rs)
- [crates/screenpipe-db/tests/storage_compaction.rs](crates/screenpipe-db/tests/storage_compaction.rs)
- [crates/screenpipe-gateway/src/api.rs](crates/screenpipe-gateway/src/api.rs)
- [crates/screenpipe-gateway/src/bin/seed.rs](crates/screenpipe-gateway/src/bin/seed.rs)
- [crates/screenpipe-gateway/src/ingest.rs](crates/screenpipe-gateway/src/ingest.rs)
- [crates/screenpipe-telemetry-wire/src/lib.rs](crates/screenpipe-telemetry-wire/src/lib.rs)
- [crates/screenpipe-telemetry-wire/src/manifest.rs](crates/screenpipe-telemetry-wire/src/manifest.rs)
- [crates/screenpipe-telemetry-wire/src/records.rs](crates/screenpipe-telemetry-wire/src/records.rs)

</details>



This page describes the desktop feedback form and its handoff to the Rust backend, bounded diagnostic-log collection and redaction, analytics consent and reporting, enterprise telemetry, and recovery from database write wedges. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:81-84]()

Sources: [apps/screenpipe-app-tauri/components/share-logs-button.tsx:81-84]()

## Feedback Dialog and Upload Lifecycle

The `ShareLogsButton` component provides the frontend feedback form. It tracks the report text, optional image and video attachments, chat-history inclusion, and send phase. The frontend prepares report inputs before handing the background job to Rust; its source explicitly describes the handoff as the point after which Rust owns the network steps. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:81-84]()[apps/screenpipe-app-tauri/components/share-logs-button.tsx:154-179]()

### Frontend Implementation

`ShareLogsButton` initializes a machine identifier from `localStorage`, generating and persisting a UUID when none is available. It also listens for the `feedback-upload-completed` Tauri event to update the interface when the background job completes. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:143-152]()[apps/screenpipe-app-tauri/components/share-logs-button.tsx:184-202]()[apps/screenpipe-app-tauri/components/share-logs-button.tsx:204-210]()

| Concern | Implementation |
|---|---|
| Form state | `feedbackText`, `image`, `video`, `phase`, `dragDepth`, and `includeChatHistory` are component state. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:169-179]() |
| Image preparation | `compressImageFile` reads an image, scales it to at most 1920 pixels wide, and creates a JPEG data URL at quality `0.8`. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:54-79]() |
| Video attachment model | `VideoAttachment` distinguishes a selected file from a local recording; recording attachments can remain in a processing state before becoming ready. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:125-139]() |
| Preparation timeout | `withTimeout` bounds asynchronous frontend preparation; `TIMEOUT_PREPARE_MS` is 30 seconds. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:81-103]() |
| Chat-history option | The component tracks whether chat history should be included and imports `loadAllConversations`; the shown excerpt does not establish the full serialization or upload behavior. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:39-42]()[apps/screenpipe-app-tauri/components/share-logs-button.tsx:178-179]() |
| Completion notification | `FeedbackUploadCompleted` includes the job ID, status, message, support ID, and whether screenshot/video uploads succeeded. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:143-152]() |

### Frontend-to-Backend Handoff

The component imports the generated `commands` API and `FeedbackUploadRequest` type. The available source excerpt establishes the intended boundary—frontend preparation must settle before Rust owns the background job—but does not show the complete request-construction or Rust command implementation. [apps/screenpipe-app-tauri/components/share-logs-button.tsx:21-25]()[apps/screenpipe-app-tauri/components/share-logs-button.tsx:81-84]()

**Diagram: Feedback preparation and background completion, mapped to code entities**

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "ShareLogsButton"
    participant Tauri as "commands"
    participant Job as "Rust background job"
    User->>UI: "Enter report and prepare attachments"
    UI->>UI: "compressImageFile / withTimeout"
    UI->>Tauri: "FeedbackUploadRequest handoff"
    Note over Tauri,Job: "After startFeedbackUpload acknowledges, Rust owns network steps"
    Job-->>UI: "feedback-upload-completed"
    UI-->>User: "Render completion status"
```

Sources: [apps/screenpipe-app-tauri/components/share-logs-button.tsx:21-25]()[apps/screenpipe-app-tauri/components/share-logs-button.tsx:54-103]()[apps/screenpipe-app-tauri/components/share-logs-button.tsx:143-152]()[apps/screenpipe-app-tauri/components/share-logs-button.tsx:204-210]()

## Log Sharing and Diagnostic Logs

`diagnostic_logs.rs` defines a privacy boundary for support-log collection. The collector is deliberately separate from remote-request and upload concerns: it builds a bounded bundle from application logs, includes rotated panic logs and persisted migration metadata, then routes bytes through local filtering. The module states that unattended diagnostics exclude screenshots, audio/video, chat history, full settings, and the timeline database. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:5-18]()

### Collection Entry Points and File Selection

`collect_redacted` obtains logs through `log_files::get_log_files`, defaults to an empty list if that retrieval fails, filters to Screenpipe-owned names, and invokes the shared redaction path with the active data directory. `collect_redacted_from_dirs` is the explicit-directory entry point used by enterprise collection; it delegates to a root-aware helper, which collects files from the requested directories and applies the same owned-file filtering and redaction path. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:52-80]()

`owned_log_files` filters candidates using `is_screenpipe_owned_log_name` and sorts selected enterprise recovery and delivery logs ahead of general logs. The allowlist includes panic logs, recording recovery logs, update logs, named application logs, selected enterprise logs, and dated rolling `screenpipe.` / `screenpipe-app.` logs. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:83-122]()

| Limit or policy | Value / effect |
|---|---|
| `MAX_FILES` | At most 5 files. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:31-35]() |
| `MAX_FILE_BYTES` | At most 100 KiB per file. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:31-35]() |
| `MAX_BUNDLE_BYTES` | Raw bundle limit of 256 KiB. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:31-35]() |
| `MAX_REDACTED_BUNDLE_BYTES` | Redacted bundle limit of 512 KiB. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:31-35]() |
| `REDACTION_TIMEOUT` | Redaction timeout of 75 seconds. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:31-35]() |

`is_dated_rolling_log` requires a date-shaped `YYYY-MM-DD` portion and accepts either `.log` or a numeric rotation suffix. Enterprise recovery logs are included conditionally when the enterprise-support feature is enabled; Windows takeover logs are checked only on Windows. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:104-170]()

### Redaction and Report Contents

The diagnostic module describes its shared filtering as deterministic and on-device. Its comments state that the filtering boundary does not return an entirely unprocessed chunk if contextual and deterministic passes both fail. Manual “send logs” may additionally use the Tinfoil enclave, but unattended diagnostics do not send raw text to a third-party redaction service. The consent UI discloses that automated filtering cannot guarantee removal of every name or path. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:5-14]()[apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:52-65]()

For explicit support requests, the module documents aggregate filesystem metadata and four whitelisted recording settings as additional report context. The shown implementation begins the shared collection path by reading support recording settings and deriving local-retention information before assembling the raw data. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:16-18]()[apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:177-189]()

`device_metadata` supplies the OS identifier, OS version, and app package version for diagnostic context. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:37-49]()

**Diagram: Human support-report flow mapped to collector functions**

```mermaid
flowchart TD
    A["Support log request"] --> B["collect_redacted / collect_redacted_from_dirs"]
    B --> C["log_files::get_log_files / collect_log_files"]
    C --> D["owned_log_files"]
    D --> E["is_screenpipe_owned_log_name"]
    E --> F["redact_files_with_migration"]
    F --> G["On-device filtering"]
    G --> H["Bounded redacted report"]
    I["device_metadata"] --> H
    J["support_recording_settings"] --> F
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:37-80]()[apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:83-122]()[apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:177-189]()

## Analytics

The desktop analytics module defines an `AnalyticsManager` for periodic and event-based reporting. Consent is held in a process-wide atomic flag. `set_consent` enables reporting only when the caller enables it and the engine has not disabled telemetry through the environment. [apps/screenpipe-app-tauri/src-tauri/src/analytics.rs:19-30]()

### Consent and Sentry Transport

`SentryConsentTransport` checks the live consent callback before forwarding an envelope. This transport-level check matters because some webview-plugin envelopes bypass `before_send`; the module also leaves `flush` and `shutdown` delegated to the underlying transport. [apps/screenpipe-app-tauri/src-tauri/src/analytics.rs:32-61]()

### Manager and Report Context

`AnalyticsManager` stores the PostHog client and API key, distinct ID and email, reporting interval, enabled flag, API host, local API connection details, screenpipe data path, attribution state, and a lazily initialized `HostInfo`. [apps/screenpipe-app-tauri/src-tauri/src/analytics.rs:113-126]()

`HostInfo::collect` gathers OS name and version, kernel version, hostname, CPU count, and total memory. It uses `System::new()` and refreshes CPU and memory, rather than collecting all system data. [apps/screenpipe-app-tauri/src-tauri/src/analytics.rs:65-91]()

The module also normalizes selected settings into controlled analytics values. `audio_capture_mode_setting` maps known settings to `meetings-only` or `disabled`, and defaults missing or malformed values to `always`. `effective_pii_backend_setting` reports `tinfoil` for the recognized `tinfoil`, `cloud`, and `enclave` values, and otherwise reports `local`. `smart_pii_settings` emits text/image redaction flags, the normalized backend, and whether a Tinfoil PII worker is active. [apps/screenpipe-app-tauri/src-tauri/src/analytics.rs:136-179]()

**Diagram: Consent and analytics entities**

```mermaid
flowchart LR
    A["set_consent"] --> B["TELEMETRY_CONSENT"]
    B --> C["consent_enabled"]
    C --> D["SentryConsentTransport::send_envelope"]
    E["AnalyticsManager"] --> F["HostInfo::collect"]
    E --> G["Attribution"]
    E --> H["local_api_base_url / local_api_key"]
    E --> I["PostHog client configuration"]
    J["audio_capture_mode_setting"] --> E
    K["smart_pii_settings"] --> E
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/analytics.rs:19-61]()[apps/screenpipe-app-tauri/src-tauri/src/analytics.rs:65-126]()[apps/screenpipe-app-tauri/src-tauri/src/analytics.rs:136-179]()

## Enterprise Telemetry and Log Collection

Enterprise telemetry is separate from general analytics. The desktop shim adapts the local Screenpipe HTTP server to the enterprise sync module, resolves device identity and data-directory state, and starts a long-running task with shutdown support. The sync module is gated to enterprise builds and describes periodic collection of screen, activity, audio, and UI data for JSONL upload. [apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:5-17]()[apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:5-18]()

The sync module declares a five-minute sync interval, a 15-minute first-run safe backfill, a 500-record page limit for lightweight API streams, a smaller 32-frame page limit, and a 3 MiB hosted-ingest request-body budget. It also defines a separate 60-second interval for admin-requested log collection, so a failing telemetry upload does not block support diagnostics. [apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:67-96]()

`EnterpriseSyncConfig` contains the license key, device identifiers, ingest URL, cursor path, upload mode, and directories to scan when an administrator requests diagnostics. Its upload mode begins blocked until policy resolution selects an allowed mode. [apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:110-145]()

The desktop `ScreenpipeLocalClient` accesses the local `/search` API and reads the current API key for each request. Its image-upload policy checks `SettingsStore` and disallows image uploads when screenshot recording is disabled. [apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:42-91]()

**Diagram: Enterprise support and telemetry code mapping**

```mermaid
flowchart LR
    A["EnterpriseSyncConfig.log_dirs"] --> B["enterprise sync log request"]
    B --> C["diagnostic_logs::collect_redacted_from_dirs"]
    C --> D["Redacted diagnostic report"]
    E["ScreenpipeLocalClient"] --> F["localhost /search"]
    F --> E
    E --> G["enterprise::sync"]
    G --> H["Enterprise ingest / selected upload mode"]
    I["CURSOR_FILENAME"] --> G
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:5-17]()[apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:42-91]()[apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:67-145]()

## Disk Pressure and Database-Wedge Recovery

The provided implementation shows disk-related safeguards for diagnostic collection and a separate database write-wedge recovery circuit breaker. Diagnostic collection bounds the number and size of files and the total raw and redacted bundle sizes; these limits bound report construction, not the application’s overall storage retention. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:31-35]()

`DbWedgeState` tracks restart timestamps in a deque and deduplicates the “gave up” notification. `decide` ages out timestamps older than the configured window, permits at most three restarts per ten minutes, and otherwise waits to reconsider the signal rather than permanently disabling retries. [apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:15-24]()[apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:40-70]()

The recovery hook dispatches recovery work to Tauri’s process-lifetime async runtime because shutting down the server runtime could cancel a recovery task running on it. `recover_from_db_wedge` debounces failure signals and serializes lifecycle recovery with the server lifecycle lock. If server teardown completes, the recovery decision allows an in-process respawn; if teardown fails or times out, it relaunches the app to ensure old SQLite connections have been released. [apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:126-149]()[apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:151-173]()[apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:68-95]()

| Safeguard | Purpose |
|---|---|
| Diagnostic file and bundle caps | Bound support-report collection. [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:31-35]() |
| Debounce | Coalesce persistent-failure signals before recovery. [apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:68-72]()[apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:151-159]() |
| Restart window | Pace repeated restart attempts without treating their count as proof of corruption. [apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:15-22]()[apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:40-70]() |
| Teardown outcome | Select in-process respawn or full app relaunch. [apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:80-95]() |

**Diagram: Database wedge signal to recovery action**

```mermaid
flowchart TD
    A["DatabaseRestartHook"] --> B["recover_from_db_wedge"]
    B --> C["DB_WEDGE_DEBOUNCE"]
    C --> D["DbWedgeState::decide"]
    D --> E["Restart"]
    D --> F["Wait and reconsider"]
    E --> G["Bounded server teardown"]
    G --> H["TeardownOutcome::Completed"]
    G --> I["TeardownOutcome::Failed / TimedOut"]
    H --> J["RespawnInProcess"]
    I --> K["RelaunchApp"]
```

Sources: [apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:15-70]()[apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:80-95]()[apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs:126-173]()

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/pipe-install-dialog.tsx](apps/screenpipe-app-tauri/components/pipe-install-dialog.tsx)
- [apps/screenpipe-app-tauri/components/pipe-store.tsx](apps/screenpipe-app-tauri/components/pipe-store.tsx)
- [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx](apps/screenpipe-app-tauri/components/settings/pipes-section.tsx)
- [apps/screenpipe-app-tauri/components/standalone-chat.tsx](apps/screenpipe-app-tauri/components/standalone-chat.tsx)
- [apps/screenpipe-app-tauri/lib/cache.ts](apps/screenpipe-app-tauri/lib/cache.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-pipe-favorites.ts](apps/screenpipe-app-tauri/lib/hooks/use-pipe-favorites.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/pi.rs](apps/screenpipe-app-tauri/src-tauri/src/pi.rs)
- [crates/screenpipe-core/Cargo.toml](crates/screenpipe-core/Cargo.toml)
- [crates/screenpipe-core/assets/extensions/screenpipe-permissions.test.ts](crates/screenpipe-core/assets/extensions/screenpipe-permissions.test.ts)
- [crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts](crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts)
- [crates/screenpipe-core/src/agents/bash_env.rs](crates/screenpipe-core/src/agents/bash_env.rs)
- [crates/screenpipe-core/src/agents/mod.rs](crates/screenpipe-core/src/agents/mod.rs)
- [crates/screenpipe-core/src/agents/pi.rs](crates/screenpipe-core/src/agents/pi.rs)
- [crates/screenpipe-core/src/pipes/favorites.rs](crates/screenpipe-core/src/pipes/favorites.rs)
- [crates/screenpipe-core/src/pipes/mod.rs](crates/screenpipe-core/src/pipes/mod.rs)
- [crates/screenpipe-core/src/pipes/permissions.rs](crates/screenpipe-core/src/pipes/permissions.rs)
- [crates/screenpipe-engine/src/pipe_store.rs](crates/screenpipe-engine/src/pipe_store.rs)
- [crates/screenpipe-engine/src/pipes_api.rs](crates/screenpipe-engine/src/pipes_api.rs)
- [crates/screenpipe-engine/src/routes/pipe_store.rs](crates/screenpipe-engine/src/routes/pipe_store.rs)

</details>



## Purpose and Scope

This page summarizes how AI agents and assistants integrate with Screenpipe data and how the main integration paths relate. It is a parent page: detailed implementation and behavior are covered in the linked child pages. Screenpipe’s agent abstractions separate the tool that executes a prompt from the model that processes it, while the pipe runtime can use different agent executors. [crates/screenpipe-core/src/agents/mod.rs:5-10]()

For details, see [Pi Coding Agent](#4.1), [Pipes System](#4.2), [MCP Server](#4.3), [Connections & Third-Party Integrations](#4.4), [Meetings & Activity Intelligence](#4.5), and [Workflows & Live Views](#4.6).

Sources: [crates/screenpipe-core/src/agents/mod.rs:5-10]()

## AI Integration Architecture

The integration layer offers different ways to use Screenpipe data: interactive chat through the desktop app, scheduled runs managed by `PipeManager`, and external-assistant access through MCP. The codebase’s shared `AgentExecutor` abstraction lets pipe execution remain agent-agnostic. [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/agents/mod.rs:5-10]()

**From user intent to agent components**

```mermaid
graph LR
    User["\"Ask about my screen history\""] --> ChatUI["\"standalone-chat.tsx\""]
    ChatUI --> PiManager["\"PiManager in pi.rs\""]
    PiManager --> PiProcess["\"Pi RPC subprocess\""]
    PipePrompt["\"Schedule a prompt\""] --> PipeFile["\"pipe.md\""]
    PipeFile --> PipeManager["\"PipeManager\""]
    PipeManager --> AgentExecutor["\"AgentExecutor\""]
    AgentExecutor --> PiExecutor["\"PiExecutor\""]
```

Sources: [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-10](), [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/agents/mod.rs:148-175](), [crates/screenpipe-core/src/agents/pi.rs:5-10]()

The interactive chat UI includes Pi session and send-transport hooks; the Tauri Pi integration describes RPC communication over stdin/stdout. Separately, pipes use a Markdown file for their prompt and configuration, and `PipeManager` delegates scheduled execution to an `AgentExecutor`. [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-10](), [crates/screenpipe-core/src/pipes/mod.rs:5-11]()

**From Screenpipe capabilities to integration entities**

```mermaid
graph TD
    ScreenData["\"Screen and audio data\""] --> LocalApi["\"Screenpipe HTTP API\""]
    LocalApi --> PipePermissions["\"PipePermissions\""]
    PipePermissions --> AllowedRoutes["\"DEFAULT_ALLOWED_ENDPOINTS\""]
    AllowedRoutes --> SearchRoute["\"GET /search\""]
    AllowedRoutes --> MeetingRoutes["\"GET /meetings\""]
    PipePermissions --> PiExtension["\"screenpipe-permissions.ts\""]
    PiExtension --> PipeProcess["\"Pi subprocess\""]
```

Sources: [crates/screenpipe-core/src/pipes/permissions.rs:5-26](), [crates/screenpipe-core/src/pipes/permissions.rs:125-149](), [crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts:5-7](), [crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts:29-44](), [crates/screenpipe-core/src/pipes/permissions.rs:160-181]()

For pipes, permissions can describe allowed and denied API routes, apps, windows, and content types. The reader preset’s default endpoint list includes routes such as `GET /search` and `GET /meetings`; permission rules are passed to the Pi subprocess through `SCREENPIPE_PIPE_PERMISSIONS`. [crates/screenpipe-core/src/pipes/permissions.rs:5-26](), [crates/screenpipe-core/src/pipes/permissions.rs:125-149](), [crates/screenpipe-core/src/pipes/permissions.rs:160-181]()

Sources: [crates/screenpipe-core/src/pipes/permissions.rs:5-26](), [crates/screenpipe-core/src/pipes/permissions.rs:125-149](), [crates/screenpipe-core/src/pipes/permissions.rs:160-181]()

## Screenpipe API Foundation

AI integrations can use Screenpipe data through the local API, with pipe access controlled by permission rules. The provided pipe permission definitions include `GET /search`, frame, meeting, speaker, and connection routes in the reader allowlist. [crates/screenpipe-core/src/pipes/permissions.rs:125-149]()

| API route | Role in the pipe permission model |
|---|---|
| `GET /search` | Included in the default reader endpoint allowlist. |
| `GET /frames/*` | Included in the default reader endpoint allowlist. |
| `GET /meetings` and `GET /meetings/*` | Included in the default reader endpoint allowlist. |
| `GET /connections/*` | Included in the default reader endpoint allowlist. |

Sources: [crates/screenpipe-core/src/pipes/permissions.rs:125-149]()

## AI Provider Authentication

The agent executor interface accepts optional provider, provider URL, and API key values, and documents Screenpipe Cloud as the default provider when no provider is specified. Provider and model are distinct configuration concepts: an agent is the CLI tool, while a model is the LLM it uses. [crates/screenpipe-core/src/agents/mod.rs:148-175]()

The Pi integration also defines Screenpipe API and package constants and includes compatibility handling for custom providers. Provider-specific setup and authentication details belong in the [Pi Coding Agent](#4.1) and [Connections & Third-Party Integrations](#4.4) child pages. [crates/screenpipe-core/src/agents/pi.rs:115-145]()

Sources: [crates/screenpipe-core/src/agents/mod.rs:148-175](), [crates/screenpipe-core/src/agents/pi.rs:115-145]()

## Pi Agent Communication Protocol

The desktop app’s Pi integration manages the coding agent through RPC mode using a stdin/stdout JSON protocol. The frontend imports hooks for Pi chat state, session lifecycle, and send transport; the backend defines internal agent-event broadcast support. [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-10](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:23-48](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100]()

**Interactive Pi communication path**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Chat as "standalone-chat.tsx"
    participant Pi as "pi.rs"
    participant Agent as "Pi RPC subprocess"
    User->>Chat: "Send prompt"
    Chat->>Pi: "Pi session and transport hooks"
    Pi->>Agent: "RPC over stdin/stdout"
    Agent-->>Pi: "JSON protocol events"
    Pi-->>Chat: "Session events"
```

Sources: [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-10](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:23-48]()

The Tauri integration also defines lossy UTF-8 line reading for subprocess output and internal event broadcasting by session ID. For subprocess lifecycle, streaming, and session details, see [Pi Coding Agent](#4.1). [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:23-73]()

Sources: [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:23-73]()

## Pi Agent Skills & State

The standalone chat component composes dedicated hooks for Pi chat state, session lifecycle, sending, and event handling. The pipe runtime also has a Pi executor implementation; its broader `AgentExecutor` interface supports streaming runs and execution handles. [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [crates/screenpipe-core/src/agents/pi.rs:5-10](), [crates/screenpipe-core/src/agents/mod.rs:38-55](), [crates/screenpipe-core/src/agents/mod.rs:148-195]()

For skills installation, multi-session behavior, command queues, chat persistence, and UI rendering, see [Pi Coding Agent](#4.1).

Sources: [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100](), [crates/screenpipe-core/src/agents/pi.rs:5-10](), [crates/screenpipe-core/src/agents/mod.rs:38-55](), [crates/screenpipe-core/src/agents/mod.rs:148-195]()

## Integration Paths Overview

| Integration path | Role | Details |
|---|---|---|
| **Pi Coding Agent** | Interactive agent sessions in the desktop chat. | See [Pi Coding Agent](#4.1). |
| **Pipes System** | Scheduled agent execution using `pipe.md` prompts and configuration. | See [Pipes System](#4.2). |
| **MCP Server** | Model Context Protocol integration for external assistants. | See [MCP Server](#4.3). |
| **Connections** | Third-party provider and service integrations. | See [Connections & Third-Party Integrations](#4.4). |
| **Meetings & Activity Intelligence** | Meeting- and activity-focused AI features. | See [Meetings & Activity Intelligence](#4.5). |
| **Workflows & Live Views** | Workflow authoring and AI-generated views. | See [Workflows & Live Views](#4.6). |

The pipe runtime’s `PipeManager` schedules executions and delegates them through the agent abstraction, while the desktop chat has a separate set of Pi-specific session and transport hooks. This separation lets interactive assistants and background workflows use different entry points into Screenpipe’s AI integration layer. [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/agents/mod.rs:148-175](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100]()

Sources: [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/agents/mod.rs:148-175](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:88-100]()

---

# Page: Pi Coding Agent

# Pi Coding Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/__tests__/chat-sidebar-focus.test.tsx](apps/screenpipe-app-tauri/components/__tests__/chat-sidebar-focus.test.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/chat-sidebar-grouping.test.ts](apps/screenpipe-app-tauri/components/__tests__/chat-sidebar-grouping.test.ts)
- [apps/screenpipe-app-tauri/components/chat-sidebar.tsx](apps/screenpipe-app-tauri/components/chat-sidebar.tsx)
- [apps/screenpipe-app-tauri/components/chat/chat-history-view.tsx](apps/screenpipe-app-tauri/components/chat/chat-history-view.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/__tests__/pi-event-handlers.test.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/__tests__/pi-event-handlers.test.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/__tests__/pi-terminal-error.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/hooks/__tests__/pi-terminal-error.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/pi-event-handlers.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/pi-event-handlers.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-session-runtime.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-session-runtime.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-session-runtime.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-session-runtime.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-foreground-events.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-foreground-events.ts)
- [apps/screenpipe-app-tauri/components/hooks/use-chat-conversations.ts](apps/screenpipe-app-tauri/components/hooks/use-chat-conversations.ts)
- [apps/screenpipe-app-tauri/components/pipe-install-dialog.tsx](apps/screenpipe-app-tauri/components/pipe-install-dialog.tsx)
- [apps/screenpipe-app-tauri/components/pipe-store.tsx](apps/screenpipe-app-tauri/components/pipe-store.tsx)
- [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx](apps/screenpipe-app-tauri/components/settings/pipes-section.tsx)
- [apps/screenpipe-app-tauri/components/standalone-chat.tsx](apps/screenpipe-app-tauri/components/standalone-chat.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/chat-sidebar-pipe-inventory.spec.ts](apps/screenpipe-app-tauri/e2e/specs/chat-sidebar-pipe-inventory.spec.ts)
- [apps/screenpipe-app-tauri/knip.json](apps/screenpipe-app-tauri/knip.json)
- [apps/screenpipe-app-tauri/lib/__tests__/chat-storage.test.ts](apps/screenpipe-app-tauri/lib/__tests__/chat-storage.test.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/chat-store.test.ts](apps/screenpipe-app-tauri/lib/__tests__/chat-store.test.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/context-pruning.test.ts](apps/screenpipe-app-tauri/lib/__tests__/context-pruning.test.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/pi-event-router.test.ts](apps/screenpipe-app-tauri/lib/__tests__/pi-event-router.test.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/save-conversation-race.test.tsx](apps/screenpipe-app-tauri/lib/__tests__/save-conversation-race.test.tsx)
- [apps/screenpipe-app-tauri/lib/cache.ts](apps/screenpipe-app-tauri/lib/cache.ts)
- [apps/screenpipe-app-tauri/lib/chat-storage.ts](apps/screenpipe-app-tauri/lib/chat-storage.ts)
- [apps/screenpipe-app-tauri/lib/chat/__tests__/auth-errors.test.ts](apps/screenpipe-app-tauri/lib/chat/__tests__/auth-errors.test.ts)
- [apps/screenpipe-app-tauri/lib/chat/auth-errors.ts](apps/screenpipe-app-tauri/lib/chat/auth-errors.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-pipe-favorites.ts](apps/screenpipe-app-tauri/lib/hooks/use-pipe-favorites.ts)
- [apps/screenpipe-app-tauri/lib/pipe-execution-status.ts](apps/screenpipe-app-tauri/lib/pipe-execution-status.ts)
- [apps/screenpipe-app-tauri/lib/stores/chat-store.ts](apps/screenpipe-app-tauri/lib/stores/chat-store.ts)
- [apps/screenpipe-app-tauri/lib/stores/pi-event-router.ts](apps/screenpipe-app-tauri/lib/stores/pi-event-router.ts)
- [apps/screenpipe-app-tauri/lib/utils/chat-sidebar-grouping.ts](apps/screenpipe-app-tauri/lib/utils/chat-sidebar-grouping.ts)
- [apps/screenpipe-app-tauri/scripts/eval-pi-answer-recovery.ts](apps/screenpipe-app-tauri/scripts/eval-pi-answer-recovery.ts)
- [apps/screenpipe-app-tauri/scripts/eval-pi-compaction.ts](apps/screenpipe-app-tauri/scripts/eval-pi-compaction.ts)
- [apps/screenpipe-app-tauri/src-tauri/assets/extensions/answer-recovery.ts](apps/screenpipe-app-tauri/src-tauri/assets/extensions/answer-recovery.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/pi.rs](apps/screenpipe-app-tauri/src-tauri/src/pi.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/pi_command_queue.rs](apps/screenpipe-app-tauri/src-tauri/src/pi_command_queue.rs)
- [apps/screenpipe-app-tauri/vitest.config.ts](apps/screenpipe-app-tauri/vitest.config.ts)
- [crates/screenpipe-core/Cargo.toml](crates/screenpipe-core/Cargo.toml)
- [crates/screenpipe-core/assets/extensions/context-pruning.ts](crates/screenpipe-core/assets/extensions/context-pruning.ts)
- [crates/screenpipe-core/assets/extensions/screenpipe-permissions.test.ts](crates/screenpipe-core/assets/extensions/screenpipe-permissions.test.ts)
- [crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts](crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts)
- [crates/screenpipe-core/assets/pi-context-compaction.test.ts](crates/screenpipe-core/assets/pi-context-compaction.test.ts)
- [crates/screenpipe-core/assets/pi-summary-budget.patch](crates/screenpipe-core/assets/pi-summary-budget.patch)
- [crates/screenpipe-core/assets/pi-summary-chunks.patch](crates/screenpipe-core/assets/pi-summary-chunks.patch)
- [crates/screenpipe-core/assets/pi-transport-cause.patch](crates/screenpipe-core/assets/pi-transport-cause.patch)
- [crates/screenpipe-core/assets/pi-transport-cause.test.ts](crates/screenpipe-core/assets/pi-transport-cause.test.ts)
- [crates/screenpipe-core/src/agents/bash_env.rs](crates/screenpipe-core/src/agents/bash_env.rs)
- [crates/screenpipe-core/src/agents/mod.rs](crates/screenpipe-core/src/agents/mod.rs)
- [crates/screenpipe-core/src/agents/pi.rs](crates/screenpipe-core/src/agents/pi.rs)
- [crates/screenpipe-core/src/agents/pi_compaction.rs](crates/screenpipe-core/src/agents/pi_compaction.rs)
- [crates/screenpipe-core/src/pipes/favorites.rs](crates/screenpipe-core/src/pipes/favorites.rs)
- [crates/screenpipe-core/src/pipes/mod.rs](crates/screenpipe-core/src/pipes/mod.rs)
- [crates/screenpipe-core/src/pipes/permissions.rs](crates/screenpipe-core/src/pipes/permissions.rs)
- [crates/screenpipe-engine/src/pipe_store.rs](crates/screenpipe-engine/src/pipe_store.rs)
- [crates/screenpipe-engine/src/pipes_api.rs](crates/screenpipe-engine/src/pipes_api.rs)
- [crates/screenpipe-engine/src/routes/pipe_store.rs](crates/screenpipe-engine/src/routes/pipe_store.rs)
- [docs/pr-assets/recents-source-picker/after-dark.jpg](docs/pr-assets/recents-source-picker/after-dark.jpg)
- [docs/pr-assets/recents-source-picker/before-dark.jpg](docs/pr-assets/recents-source-picker/before-dark.jpg)
- [packages/ai-gateway/src/test/experiential-hybrid.integration.test.ts](packages/ai-gateway/src/test/experiential-hybrid.integration.test.ts)

</details>



## Purpose and scope

Screenpipe integrates Pi as an agent runtime for interactive chat and other agent-backed tasks. This page outlines the main boundaries between the desktop UI, Rust subprocess management, event routing, and conversation storage. It stays at the system level; for composer, message rendering, mentions, tool presentation, and prompt construction, see [Chat UI Internals](#4.1.1). [crates/screenpipe-core/src/agents/pi.rs:5-10](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:91-112]()

Sources: [crates/screenpipe-core/src/agents/pi.rs:5-10](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:91-112]()

---

## Architecture Overview

The interactive path connects `StandaloneChat` to the Tauri backend, which manages Pi subprocess sessions. Agent events are routed back into the frontend, where session state and conversation history support both the active chat and background sessions. Separately, `PiExecutor` implements the core agent-execution interface used by scheduled pipe runs. [apps/screenpipe-app-tauri/components/standalone-chat.tsx:91-112](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-8](), [crates/screenpipe-core/src/agents/pi.rs:5-10]()

### Component Topology

```mermaid
graph TB
    subgraph "Desktop UI"
        CHAT["StandaloneChat"]
        STORE["useChatStore"]
        ROUTER["mountPiEventRouter"]
        DISK["chat-storage"]
    end

    subgraph "Tauri Backend"
        MANAGER["PiManager"]
        EVENTS["InternalAgentEvent"]
    end

    subgraph "Agent Runtime"
        PI["Pi RPC subprocess"]
        EXECUTOR["PiExecutor"]
    end

    CHAT -->|"commands.piStart and send transport"| MANAGER
    MANAGER -->|"stdin and stdout JSON protocol"| PI
    PI -->|"agent events"| MANAGER
    MANAGER -->|"agent_event delivery"| ROUTER
    ROUTER -->|"session updates"| STORE
    ROUTER -->|"background conversation saves"| DISK
    CHAT -->|"conversation persistence"| DISK
    EXECUTOR -->|"one-off agent execution"| PI
```

Sources: [apps/screenpipe-app-tauri/components/standalone-chat.tsx:91-112](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-8](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:23-48](), [apps/screenpipe-app-tauri/lib/stores/pi-event-router.ts:5-20](), [apps/screenpipe-app-tauri/lib/chat-storage.ts:82-107](), [crates/screenpipe-core/src/agents/pi.rs:5-10]()

---

## PiManager & Process Management

`PiManager` is the desktop backend’s integration point for Pi RPC subprocesses. Its module describes stdin/stdout JSON communication, and includes line-oriented output reading that tolerates invalid UTF-8. The frontend’s Pi session lifecycle, send transport, and runtime hooks connect chat interactions to this backend. [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-8](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:51-72](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:97-112]()

The architecture supports multiple session IDs rather than treating the agent as one global conversation. The frontend store is keyed by Pi session ID and retains session metadata and liveness state outside the React component tree, allowing background activity to remain visible when a chat view is not mounted. [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:5-20](), [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:75-100]()

Sources: [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-8](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:51-72](), [apps/screenpipe-app-tauri/components/standalone-chat.tsx:97-112](), [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:5-20](), [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:75-100]()

---

## JSON-RPC Protocol & Event Routing

The Pi subprocess boundary uses a stdin/stdout JSON protocol. On the frontend side, agent events are dispatched through a shared event bus; `pi-event-router.ts` subscribes to background-session events and mirrors activity into the chat store. [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-8](), [apps/screenpipe-app-tauri/lib/stores/pi-event-router.ts:5-25](), [apps/screenpipe-app-tauri/lib/stores/pi-event-router.ts:43-50]()

### Session Status Mapping

`statusForEvent` translates agent lifecycle and message events into the store’s session statuses. The mapping lets the sidebar represent whether a session is idle, streaming, thinking, executing a tool, or in an error state. [apps/screenpipe-app-tauri/lib/stores/pi-event-router.ts:116-170](), [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:34-39]()

| Agent event signal | Session status |
|---|---|
| `agent_start`, `turn_start`, or text delta | `streaming` |
| `thinking_start` or thinking delta | `thinking` |
| `tool_execution_start` | `tool` |
| Completed turn or agent end | `idle` unless the event indicates error or retry |
| Error event | `error` |

Sources: [apps/screenpipe-app-tauri/lib/stores/pi-event-router.ts:116-170](), [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:34-39]()

---

## State Management: Chat Store

`useChatStore` holds session-oriented UI state, including status, preview, unread state, and session metadata. The event router updates background sessions, while conversation operations in `useChatConversations` coordinate loading, saving, and switching chats. [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:5-20](), [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:75-143](), [apps/screenpipe-app-tauri/components/hooks/use-chat-conversations.ts:31-52]()

Conversation history is persisted as files through `chat-storage.ts`. Its save path uses cross-webview serialization and revision-aware merging to reduce lost updates when multiple UI surfaces write the same conversation. The in-memory store and on-disk conversation records therefore serve related but distinct roles: live session state supports ongoing activity, while files provide durable history. [apps/screenpipe-app-tauri/lib/chat-storage.ts:82-107](), [apps/screenpipe-app-tauri/lib/chat-storage.ts:137-165]()

Sources: [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:5-20](), [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:75-143](), [apps/screenpipe-app-tauri/components/hooks/use-chat-conversations.ts:31-52](), [apps/screenpipe-app-tauri/lib/chat-storage.ts:82-107](), [apps/screenpipe-app-tauri/lib/chat-storage.ts:137-165]()

---

## Skills & Installation

The Pi integration pins the Pi packages and a required extension in `crates/screenpipe-core/src/agents/pi.rs`. That module also contains user-skill fingerprinting and synchronization-related state, indicating that skills are treated as managed inputs to agent setup. The desktop backend has its own installation argument definitions for Pi and npm packages. [crates/screenpipe-core/src/agents/pi.rs:21-22](), [crates/screenpipe-core/src/agents/pi.rs:76-123](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:88-90]()

For scheduled workflows, `PipeManager` parses pipe configuration and delegates execution to an `AgentExecutor`; `PiExecutor` is the Pi implementation of that interface. Pipe definitions and their lifecycle are covered in [Pipes System](#4.2). [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/pipes/mod.rs:23-31](), [crates/screenpipe-core/src/agents/pi.rs:5-10]()

Sources: [crates/screenpipe-core/src/agents/pi.rs:21-22](), [crates/screenpipe-core/src/agents/pi.rs:76-123](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:88-90](), [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/pipes/mod.rs:23-31]()

---

## Data Flow: Natural Language to Code

This diagram connects user-facing chat and system terminology to the code entities that handle session dispatch, process communication, and event-driven UI updates. It shows the integration boundary; it does not prescribe what tools or data an agent uses for an individual request. [apps/screenpipe-app-tauri/components/standalone-chat.tsx:91-112](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-8](), [apps/screenpipe-app-tauri/lib/stores/pi-event-router.ts:43-50]()

```mermaid
sequenceDiagram
    participant User as "User"
    participant Chat as "StandaloneChat"
    participant Backend as "PiManager in pi.rs"
    participant Process as "Pi RPC subprocess"
    participant Router as "mountPiEventRouter"
    participant Store as "useChatStore"

    User->>Chat: "Submit a chat turn"
    Chat->>Backend: "Start or send to session"
    Backend->>Process: "JSON protocol over stdin"
    Process-->>Backend: "JSON protocol over stdout"
    Backend-->>Router: "Agent event delivery"
    Router->>Store: "Update session status and activity"
    Store-->>Chat: "Reflect session state"
```

Sources: [apps/screenpipe-app-tauri/components/standalone-chat.tsx:91-112](), [apps/screenpipe-app-tauri/src-tauri/src/pi.rs:5-8](), [apps/screenpipe-app-tauri/lib/stores/pi-event-router.ts:43-50](), [apps/screenpipe-app-tauri/lib/stores/chat-store.ts:34-39]()

---

## Chat UI Internals

`StandaloneChat` composes the Pi chat state, send transport, session lifecycle, queue, and stream-rendering hooks. The child page covers the UI-level behavior and its related components in detail.

For details, see [Chat UI Internals](#4.1.1). [apps/screenpipe-app-tauri/components/standalone-chat.tsx:91-112]()

Sources: [apps/screenpipe-app-tauri/components/standalone-chat.tsx:91-112]()

---

# Page: Chat UI Internals

# Chat UI Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/live-view-empty-state.png](.github/pr-assets/live-view-empty-state.png)
- [.github/pr-assets/live-view-freshness-warning.png](.github/pr-assets/live-view-freshness-warning.png)
- [apps/screenpipe-app-tauri/components/__tests__/global-chat-mentions.test.ts](apps/screenpipe-app-tauri/components/__tests__/global-chat-mentions.test.ts)
- [apps/screenpipe-app-tauri/components/__tests__/markdown-local-image.test.tsx](apps/screenpipe-app-tauri/components/__tests__/markdown-local-image.test.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/markdown-local-media.test.tsx](apps/screenpipe-app-tauri/components/__tests__/markdown-local-media.test.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/markdown-viewer-link.test.ts](apps/screenpipe-app-tauri/components/__tests__/markdown-viewer-link.test.ts)
- [apps/screenpipe-app-tauri/components/announcement-body.tsx](apps/screenpipe-app-tauri/components/announcement-body.tsx)
- [apps/screenpipe-app-tauri/components/chat/chat-inspector.test.tsx](apps/screenpipe-app-tauri/components/chat/chat-inspector.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/chat-inspector.tsx](apps/screenpipe-app-tauri/components/chat/chat-inspector.tsx)
- [apps/screenpipe-app-tauri/components/chat/markdown-block.test.tsx](apps/screenpipe-app-tauri/components/chat/markdown-block.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx](apps/screenpipe-app-tauri/components/chat/markdown-block.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-config-selector.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-config-selector.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-config-selector.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-config-selector.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-permission-selector.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-permission-selector.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-permission-selector.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-permission-selector.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-sign-in-dialog.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-sign-in-dialog.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx](apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.effort.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.effort.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-effort-slider.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-effort-slider.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-effort-slider.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-effort-slider.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-settings-popover.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-settings-popover.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-settings-popover.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-settings-popover.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/pi-types.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/pi-types.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-attachments.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-attachments.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-mentions.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-mentions.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-message-queue-transport.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-message-queue-transport.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-steering-transport.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-steering-transport.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/mention-dropdown.tsx](apps/screenpipe-app-tauri/components/chat/standalone/mention-dropdown.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/message-content.answer-recovery.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/message-content.answer-recovery.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/message-content.mcp-status.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/message-content.mcp-status.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/message-content.streaming.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/message-content.streaming.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx](apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx)
- [apps/screenpipe-app-tauri/components/markdown.tsx](apps/screenpipe-app-tauri/components/markdown.tsx)
- [apps/screenpipe-app-tauri/components/markdown/image-alt-text.tsx](apps/screenpipe-app-tauri/components/markdown/image-alt-text.tsx)
- [apps/screenpipe-app-tauri/components/rewind/media.test.tsx](apps/screenpipe-app-tauri/components/rewind/media.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/media.tsx](apps/screenpipe-app-tauri/components/rewind/media.tsx)
- [apps/screenpipe-app-tauri/components/thinking-level-selector.chat-switch.test.tsx](apps/screenpipe-app-tauri/components/thinking-level-selector.chat-switch.test.tsx)
- [apps/screenpipe-app-tauri/components/thinking-level-selector.test.tsx](apps/screenpipe-app-tauri/components/thinking-level-selector.test.tsx)
- [apps/screenpipe-app-tauri/components/thinking-level-selector.tsx](apps/screenpipe-app-tauri/components/thinking-level-selector.tsx)
- [apps/screenpipe-app-tauri/e2e/fixtures/mock-acp-agent.ts](apps/screenpipe-app-tauri/e2e/fixtures/mock-acp-agent.ts)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-auth-required.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-auth-required.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-connected.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-connected.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-connecting.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-connecting.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-error.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-error.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-hidden.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-hidden.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-mixed.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-mixed.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-slash-skills.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-slash-skills.png)
- [apps/screenpipe-app-tauri/e2e/specs/acp-backend.spec.ts](apps/screenpipe-app-tauri/e2e/specs/acp-backend.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/chat-streaming-performance.spec.ts](apps/screenpipe-app-tauri/e2e/specs/chat-streaming-performance.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/chat-tool-activity.spec.ts](apps/screenpipe-app-tauri/e2e/specs/chat-tool-activity.spec.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/composer-commands.test.ts](apps/screenpipe-app-tauri/lib/__tests__/composer-commands.test.ts)
- [apps/screenpipe-app-tauri/lib/chat-utils.test.ts](apps/screenpipe-app-tauri/lib/chat-utils.test.ts)
- [apps/screenpipe-app-tauri/lib/chat-utils.ts](apps/screenpipe-app-tauri/lib/chat-utils.ts)
- [apps/screenpipe-app-tauri/lib/chat/__tests__/provider-errors.test.ts](apps/screenpipe-app-tauri/lib/chat/__tests__/provider-errors.test.ts)
- [apps/screenpipe-app-tauri/lib/chat/__tests__/tool-presentation.test.ts](apps/screenpipe-app-tauri/lib/chat/__tests__/tool-presentation.test.ts)
- [apps/screenpipe-app-tauri/lib/chat/acp-spawn-signature.ts](apps/screenpipe-app-tauri/lib/chat/acp-spawn-signature.ts)
- [apps/screenpipe-app-tauri/lib/chat/provider-errors.ts](apps/screenpipe-app-tauri/lib/chat/provider-errors.ts)
- [apps/screenpipe-app-tauri/lib/chat/tool-presentation.ts](apps/screenpipe-app-tauri/lib/chat/tool-presentation.ts)
- [apps/screenpipe-app-tauri/lib/composer-commands.ts](apps/screenpipe-app-tauri/lib/composer-commands.ts)
- [apps/screenpipe-app-tauri/lib/dev/browser-runtime.test.ts](apps/screenpipe-app-tauri/lib/dev/browser-runtime.test.ts)
- [apps/screenpipe-app-tauri/lib/dev/browser-runtime.ts](apps/screenpipe-app-tauri/lib/dev/browser-runtime.ts)
- [apps/screenpipe-app-tauri/lib/dev/browser-tauri-mock.ts](apps/screenpipe-app-tauri/lib/dev/browser-tauri-mock.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-pi-models.test.tsx](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-pi-models.test.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-pi-thinking-level.test.ts](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-pi-thinking-level.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-chat-inspector.test.ts](apps/screenpipe-app-tauri/lib/hooks/use-chat-inspector.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-chat-inspector.ts](apps/screenpipe-app-tauri/lib/hooks/use-chat-inspector.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-pi-models.ts](apps/screenpipe-app-tauri/lib/hooks/use-pi-models.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-pi-thinking-level.ts](apps/screenpipe-app-tauri/lib/hooks/use-pi-thinking-level.ts)
- [apps/screenpipe-app-tauri/lib/live-views/__tests__/freshness.test.ts](apps/screenpipe-app-tauri/lib/live-views/__tests__/freshness.test.ts)
- [apps/screenpipe-app-tauri/lib/live-views/freshness.ts](apps/screenpipe-app-tauri/lib/live-views/freshness.ts)
- [apps/screenpipe-app-tauri/lib/stores/acp-session-config.test.ts](apps/screenpipe-app-tauri/lib/stores/acp-session-config.test.ts)
- [apps/screenpipe-app-tauri/lib/stores/acp-session-config.ts](apps/screenpipe-app-tauri/lib/stores/acp-session-config.ts)
- [apps/screenpipe-app-tauri/lib/utils/media-file-path.test.ts](apps/screenpipe-app-tauri/lib/utils/media-file-path.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/media-file-path.ts](apps/screenpipe-app-tauri/lib/utils/media-file-path.ts)
- [apps/screenpipe-app-tauri/lib/utils/notification-toggle.test.ts](apps/screenpipe-app-tauri/lib/utils/notification-toggle.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/notification-toggle.ts](apps/screenpipe-app-tauri/lib/utils/notification-toggle.ts)
- [apps/screenpipe-app-tauri/scripts/chat-stream-render-benchmark.tsx](apps/screenpipe-app-tauri/scripts/chat-stream-render-benchmark.tsx)
- [docs/evidence/cloud-connection-copy/before-after.png](docs/evidence/cloud-connection-copy/before-after.png)
- [docs/pr-assets/gemini-4-argon/README.md](docs/pr-assets/gemini-4-argon/README.md)
- [docs/pr-assets/gemini-4-argon/after.jpg](docs/pr-assets/gemini-4-argon/after.jpg)
- [docs/pr-assets/gemini-4-argon/before.jpg](docs/pr-assets/gemini-4-argon/before.jpg)
- [packages/ai-gateway/src/providers/gemini-argon.ts](packages/ai-gateway/src/providers/gemini-argon.ts)

</details>



## Purpose and scope

This page describes the standalone chat UI’s visible message-list and composer interfaces, the send-transport boundary, markdown and chart-related rendering components, mention-related utilities, tool presentation, and prompt-wrapper handling. The supplied code identifies the client-side prompt preparation and wrapper-cleanup surfaces; it does not include the implementation of the system-prompt builder, so that construction is not detailed here. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120]()[apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-48]()[apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:19-33]()[apps/screenpipe-app-tauri/lib/chat-utils.ts:39-107]()

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120](), [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-48](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:19-33](), [apps/screenpipe-app-tauri/lib/chat-utils.ts:39-107]()

## Chat Message List and Streaming Rendering

`ChatMessageList` is the message-list component. Its props include the `Message[]`, loading and streaming flags, active-agent and turn-liveness state, message-edit state, citation-plan and copy state, and callbacks for operations such as retrying, branching, opening previews, and sending a follow-up. This makes the list a rendering and interaction boundary: its caller supplies conversation state and handlers. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120]()

The component receives `messages`, `isLoading`, and `isStreaming`, along with UI state such as `highlightedMessageId`, `editingMessageId`, and `openMessageMenuId`. The available excerpt establishes these inputs but does not show the component’s full message-rendering loop; avoid inferring finer rendering or update mechanics from the props alone. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120]()[apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:122-165]()

`MessageContent` is imported by `ChatMessageList` as the content-rendering component. Its implementation imports `Message`, `ToolCall`, and `ContentBlock` types and includes rendering dependencies for markdown, charts, structured output, rich results, and tool presentation. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:10-20]()[apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:10-66]()

The list’s interface supports editing, copying, retries, conversation branching, collapsed steer-work toggling, rich-result actions, connection actions, and selected-text actions. These are exposed through props; the excerpt does not establish the internal behavior of every callback. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:83-118]()

`resizeMessageEditTextarea` sets the textarea height from its scroll height, caps it at `MAX_MESSAGE_EDIT_HEIGHT_PX` (240 pixels), and enables vertical scrolling when content exceeds that limit. `formatMessageHoverTime` and `formatMessageFullTime` convert timestamps into localized time strings after validating the date. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:45-75]()

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:45-75](), [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120](), [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:122-165](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:10-66]()

### Message rendering boundary

The diagram maps the names used by the UI to their code-level boundaries. It represents component relationships and declared inputs, not an inferred event-by-event streaming implementation. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120]()[apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:122-165]()[apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:10-66]()

**Diagram: Message-list component boundary**

```mermaid
flowchart TD
    caller["Chat UI caller"] -->|"messages and turn state"| list["ChatMessageList"]
    list -->|"message content"| content["MessageContent"]
    list -->|"user interaction callbacks"| actions["Edit, retry, branch, copy, and action handlers"]
    content -->|"Message, ToolCall, ContentBlock"| rendering["Markdown, charts, tool presentation, and structured output"]
```

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120](), [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:122-165](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:10-66]()

## Markdown and Chart Blocks

`MarkdownBlock` renders chat text using `ChatMarkdown` from `@screenpipe/workflows-ui/chat` and shared markdown helpers including `MemoizedReactMarkdown`. It configures GitHub-flavored markdown and a rehype pipeline that processes raw HTML, sanitizes it, and prefixes in-page links. [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:6-29]()[apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:45-84]()

Before rendering, `MarkdownBlock` rewrites local markdown links for chat. For assistant content, it also passes text through `sanitizeToolCallXml`; user text does not take that assistant-only sanitization path. The component supports optional additional remark plugins, a custom URL transform, custom link rendering, image suppression, and special-code-block rendering. [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:93-122]()[apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:124-149]()

The chat sanitizer extends the default schema with `u`, `mark`, and `small`, removes `picture` and `source`, strips styles, and uses a clobber prefix for IDs. The code comments explain that the sanitizer keeps formatting while dropping risky HTML elements and attributes; URL handling is delegated to the configured URL transform. [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:33-57]()

During streaming, the documented strategy is to parse and commit complete markdown blocks at blank-line or closed-fence boundaries while leaving the unfinished tail as plain text. The component’s comments state that completed blocks are independently memoized to avoid reparsing earlier blocks, and that completion forces the full render. [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:86-91]()

`MessageContent` imports `renderChartFence` and lazily loads `MermaidDiagram` through `MermaidDiagramBlock`, which displays a loading fallback while the diagram module is unavailable. The provided excerpt shows these integration points, but not the full special-code-block dispatch logic. [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:50-59]()[apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:71-89]()

**Diagram: Markdown rendering pipeline**

```mermaid
flowchart TD
    text["MarkdownBlock text"] --> rewrite["rewriteLocalMarkdownLinksForChat"]
    rewrite --> assistantCheck{"Assistant content?"}
    assistantCheck -->|"yes"| xml["sanitizeToolCallXml"]
    assistantCheck -->|"no"| plugins["remarkGfm and optional plugins"]
    xml --> plugins
    plugins --> raw["rehypeRaw"]
    raw --> sanitize["rehypeSanitize with chatSanitizeSchema"]
    sanitize --> prefix["rehypePrefixInPageLinks"]
    prefix --> markdown["MemoizedReactMarkdown and configured components"]
    markdown --> url["chatUrlTransform or supplied urlTransform"]
    content["MessageContent"] --> mermaid["MermaidDiagramBlock"]
    mermaid --> lazy["Lazy MermaidDiagram"]
```

Sources: [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:33-57](), [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:68-84](), [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:124-149](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:50-59](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:71-89]()

## Mentions

`use-pi-send-transport.ts` imports `normalizeComposerMentionsForModel` from `lib/chat-utils`, establishing a mention-normalization dependency at the send-transport boundary. The supplied excerpt does not show the call site, so it does not establish when or how the normalization function is applied. [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:29-33]()

The chat utilities file also imports `BUILTIN_COMPOSER_COMMANDS` and exposes the `ComposerCommandId` type, identifying shared command-related composer utilities. The implementation of mention suggestions and the `useChatMentions` hook is not included in the supplied file excerpts, so its detailed suggestion behavior cannot be documented here. [apps/screenpipe-app-tauri/lib/chat-utils.ts:15-21]()

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:29-33](), [apps/screenpipe-app-tauri/lib/chat-utils.ts:15-21]()

## Tool Presentation

`MessageContent` imports tool-presentation helpers from `lib/chat/tool-presentation.ts`, including `classifyCurl`, `summarizeToolResult`, `formatToolResult`, `presentToolActivity`, and `presentToolActivityStatus`. It also imports `renderChartFence`, structured-output renderers, and rich-result helpers, making it the UI integration point for several kinds of assistant output. [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:29-66]()

`effectiveCommand` returns the command string for a `bash` tool call. For other tool names, it asks `mcpScreenpipeCommand` to map the tool name and arguments to an equivalent Screenpipe command. `extractAppFromToolCall`, `extractConnectionIconFromToolCall`, and `extractWebTargetFromToolCall` then use `classifyCurl` on that effective command. [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:91-119]()

`bashToolDetailsPresentation` builds a display model from the effective command. For an external web request it includes the target domain and method; for a local Screenpipe URL it includes the endpoint, method, and selected query parameters. When a `/raw_sql` request has a JSON body containing a query, it may also add detected table names. [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:121-179]()

**Diagram: Tool-call presentation mapping**

```mermaid
flowchart TD
    call["ToolCall"] --> effective["effectiveCommand"]
    effective --> bash{"toolName is bash?"}
    bash -->|"yes"| command["args.command"]
    bash -->|"no"| mcp["mcpScreenpipeCommand"]
    command --> classify["classifyCurl"]
    mcp --> classify
    classify --> extract["App, connection icon, and web-target extraction"]
    effective --> details["bashToolDetailsPresentation"]
    details --> fields["Endpoint or domain, method, and selected parameters"]
    details --> result["summarizeToolResult"]
    extract --> presentation["MessageContent presentation"]
    fields --> presentation
    result --> presentation
```

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:91-119](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:121-179](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:29-49]()

## System Prompt Construction

The supplied code excerpt does not include a system-prompt builder, so this section documents the client-side handling of injected prompt wrappers rather than claiming how the full system prompt is constructed.

`isInjectedTitleSourcePrompt` identifies content that should not be used as a conversation title source. It filters `<conversation_history>` prompts and bare `<role>` metadata, optionally followed by `<system>` metadata, while treating a role tag followed by user text as real content. `isConversationHistorySyncPrompt` is the narrower check for a conversation-history wrapper. [apps/screenpipe-app-tauri/lib/chat-utils.ts:23-65]()

`isConnectionsContextPrompt` detects a `<connections_context>` wrapper. `extractConnectionsContextUserText` returns the text after its closing tag, and `extractInjectedUserText` strips the connections-context wrapper before attempting to strip a conversation-history wrapper. [apps/screenpipe-app-tauri/lib/chat-utils.ts:75-107]()

The code also identifies stored titles beginning with `<conversation_history>`, `<connections_context>`, or `<screenpipe-system-context>` as injected titles. This is a display-time safety check described in the utility’s comments. [apps/screenpipe-app-tauri/lib/chat-utils.ts:109-121]()

**Diagram: Prompt-wrapper cleanup and title filtering**

```mermaid
flowchart TD
    echoed["Pi-echoed user text"] --> connections{"isConnectionsContextPrompt"}
    connections -->|"yes"| stripConnections["extractConnectionsContextUserText"]
    connections -->|"no"| historyInput["Original value"]
    stripConnections --> historyInput
    historyInput --> history{"isConversationHistorySyncPrompt"}
    history -->|"yes"| stripHistory["extractConversationHistorySyncUserText"]
    history -->|"no"| result["Text for display or title handling"]
    stripHistory --> result
    prompt["Candidate title-source prompt"] --> filter["isInjectedTitleSourcePrompt"]
    stored["Stored title"] --> storedFilter["isInjectedTitle"]
```

Sources: [apps/screenpipe-app-tauri/lib/chat-utils.ts:23-73](), [apps/screenpipe-app-tauri/lib/chat-utils.ts:75-121]()

## Standalone Chat Composer

The supplied files expose composer-related controls and send-transport logic, but do not include the `ComposerInputBox` implementation. `ComposerControlsRow` receives `canChat`, pending and streaming state, filter controls, model controls, coding-workspace controls, optional dictation props, and send-button state. It renders a compact controls row, including a filter/attachment menu that passes mention suggestion data and filter actions to `ComposerUtilityMenu`. [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-59]()[apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:81-153]()

For ACP presets, `ComposerControlsRow` renders ACP permission controls and uses the active preset’s ACP agent identifier. The component’s comments distinguish ACP configuration from the thinking-level control used for non-ACP providers. [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:66-79]()[apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:156-159]()

The `useChatPrefillListener` hook listens for the `chat-prefill` Tauri event. It normalizes incoming image data URLs and checks whether the event should be handled by the current window. For auto-send events with a prompt, it joins trimmed context and prompt into the message and uses `displayLabel` when available as the visible prompt. [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts:117-168]()[apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts:170-183]()

The send-transport module imports message-preparation helpers for images, attached documents, conversation history, and externalized prepared messages. It also defines dispatch-recovery helpers: `isRecoverablePiPromptDispatchError` classifies selected process/dispatch failures, while `dispatchPiPromptWithRecovery` retries once after invoking a recovery callback when the first dispatch returns one of those errors. [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:19-33]()[apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:74-105]()

`awaitPiStartInFlight` waits while the start-in-flight reference remains set. `prepareCodingWorkspaceForSend` optionally prepares a workspace; when preparation creates one, it waits for Pi startup, stops the current session, updates Pi information, and marks the session as unsynchronized before allowing the send to proceed. [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:107-123]()[apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:125-174]()

**Diagram: Composer-to-send transport boundaries**

```mermaid
flowchart TD
    user["User composer input"] --> controls["ComposerControlsRow"]
    controls --> utility["ComposerUtilityMenu and filter or mention data"]
    event["Tauri chat-prefill event"] --> listener["useChatPrefillListener"]
    listener --> windowCheck["shouldHandleChatPrefillForWindow"]
    windowCheck --> message["Context, prompt, displayLabel, and normalized images"]
    message --> send["Send-message callback"]
    send --> workspace["prepareCodingWorkspaceForSend"]
    workspace --> dispatch["dispatchPiPromptWithRecovery"]
    dispatch --> recoverable["isRecoverablePiPromptDispatchError"]
    dispatch --> pi["Pi command transport"]
```

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-59](), [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:119-153](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts:117-183](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:74-105](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:107-174]()

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-59](), [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:66-79](), [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:81-159](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts:117-183](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:19-33](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:74-105](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:107-174]()

---

# Page: Pipes System

# Pipes System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/pipe-store-publishing/app-submission-dialog.jpg](.github/pr-assets/pipe-store-publishing/app-submission-dialog.jpg)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [apps/screenpipe-app-tauri/components/__tests__/pipe-store-submission.test.tsx](apps/screenpipe-app-tauri/components/__tests__/pipe-store-submission.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/source-citation-footer.test.tsx](apps/screenpipe-app-tauri/components/chat/source-citation-footer.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/source-citation-footer.tsx](apps/screenpipe-app-tauri/components/chat/source-citation-footer.tsx)
- [apps/screenpipe-app-tauri/components/pipe-install-dialog.tsx](apps/screenpipe-app-tauri/components/pipe-install-dialog.tsx)
- [apps/screenpipe-app-tauri/components/pipe-store-submission.tsx](apps/screenpipe-app-tauri/components/pipe-store-submission.tsx)
- [apps/screenpipe-app-tauri/components/pipe-store.tsx](apps/screenpipe-app-tauri/components/pipe-store.tsx)
- [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx](apps/screenpipe-app-tauri/components/settings/pipes-section.tsx)
- [apps/screenpipe-app-tauri/components/standalone-chat.tsx](apps/screenpipe-app-tauri/components/standalone-chat.tsx)
- [apps/screenpipe-app-tauri/docs/media/pipe-card-actions-hover.png](apps/screenpipe-app-tauri/docs/media/pipe-card-actions-hover.png)
- [apps/screenpipe-app-tauri/docs/media/pipe-card-actions-hover.svg](apps/screenpipe-app-tauri/docs/media/pipe-card-actions-hover.svg)
- [apps/screenpipe-app-tauri/e2e/specs/chat-source-file-preview.spec.ts](apps/screenpipe-app-tauri/e2e/specs/chat-source-file-preview.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/focus-server.spec.ts](apps/screenpipe-app-tauri/e2e/specs/focus-server.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/notification-viewer-link.spec.ts](apps/screenpipe-app-tauri/e2e/specs/notification-viewer-link.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/onboarding-redirect.spec.ts](apps/screenpipe-app-tauri/e2e/specs/onboarding-redirect.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/pipe-continuous-chat.spec.ts](apps/screenpipe-app-tauri/e2e/specs/pipe-continuous-chat.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/pipes-mcp-connections.spec.ts](apps/screenpipe-app-tauri/e2e/specs/pipes-mcp-connections.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/pipes.spec.ts](apps/screenpipe-app-tauri/e2e/specs/pipes.spec.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/source-citations.test.ts](apps/screenpipe-app-tauri/lib/__tests__/source-citations.test.ts)
- [apps/screenpipe-app-tauri/lib/cache.ts](apps/screenpipe-app-tauri/lib/cache.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-auto-suggestions.ts](apps/screenpipe-app-tauri/lib/hooks/use-auto-suggestions.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-pipe-favorites.ts](apps/screenpipe-app-tauri/lib/hooks/use-pipe-favorites.ts)
- [apps/screenpipe-app-tauri/lib/pipe-store-submission.ts](apps/screenpipe-app-tauri/lib/pipe-store-submission.ts)
- [apps/screenpipe-app-tauri/lib/source-citations.ts](apps/screenpipe-app-tauri/lib/source-citations.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/pi.rs](apps/screenpipe-app-tauri/src-tauri/src/pi.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/suggestions.rs](apps/screenpipe-app-tauri/src-tauri/src/suggestions.rs)
- [crates/screenpipe-core/Cargo.toml](crates/screenpipe-core/Cargo.toml)
- [crates/screenpipe-core/assets/extensions/screenpipe-permissions.test.ts](crates/screenpipe-core/assets/extensions/screenpipe-permissions.test.ts)
- [crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts](crates/screenpipe-core/assets/extensions/screenpipe-permissions.ts)
- [crates/screenpipe-core/src/agents/bash_env.rs](crates/screenpipe-core/src/agents/bash_env.rs)
- [crates/screenpipe-core/src/agents/mod.rs](crates/screenpipe-core/src/agents/mod.rs)
- [crates/screenpipe-core/src/agents/pi.rs](crates/screenpipe-core/src/agents/pi.rs)
- [crates/screenpipe-core/src/pipes/favorites.rs](crates/screenpipe-core/src/pipes/favorites.rs)
- [crates/screenpipe-core/src/pipes/mod.rs](crates/screenpipe-core/src/pipes/mod.rs)
- [crates/screenpipe-core/src/pipes/permissions.rs](crates/screenpipe-core/src/pipes/permissions.rs)
- [crates/screenpipe-engine/src/pipe_store.rs](crates/screenpipe-engine/src/pipe_store.rs)
- [crates/screenpipe-engine/src/pipes_api.rs](crates/screenpipe-engine/src/pipes_api.rs)
- [crates/screenpipe-engine/src/routes/pipe_store.rs](crates/screenpipe-engine/src/routes/pipe_store.rs)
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
- [packages/e2e/src/suites/cli.ts](packages/e2e/src/suites/cli.ts)

</details>



## Purpose and Scope

Pipes are scheduled agent workflows defined by a `pipe.md` file. Its Markdown body supplies the prompt; YAML front matter supplies configuration such as schedule, model, and permissions. `PipeManager` scans the pipes directory, parses configurations, runs scheduling, and delegates execution to an `AgentExecutor`. [crates/screenpipe-core/src/pipes/mod.rs:5-11]()

This page covers the pipe format, scheduling and execution components, permission model, bundled-pipe installation and migration, and store UI. The desktop application’s Pipes settings interface is implemented in `PipesSection`; the HTTP API handlers share a `PipeManager` through `SharedPipeManager`. [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:7-66](), [crates/screenpipe-engine/src/pipes_api.rs:24-25]()

Sources: [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:7-66](), [crates/screenpipe-engine/src/pipes_api.rs:24-25]()

---

## Pipe.md File Format

A pipe is a `pipe.md` file inside `~/.screenpipe/pipes/{name}/`. The Markdown body is the agent prompt, and YAML front matter carries configuration. [crates/screenpipe-core/src/pipes/mod.rs:5-11]()

The format separates the instructions an agent receives from the metadata the runtime uses to decide how and when to run it. The settings UI also reads pipe metadata to display schedules, permissions, and connection information. [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:43-57](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:77-90]()

### Example Pipe

The following illustrates the documented structure; the exact fields a runtime accepts depend on its pipe configuration parser. The `permissions` rule syntax shown is implemented by the permissions parser. [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/pipes/permissions.rs:8-24]()

```markdown
---
schedule: every 30m
enabled: true
permissions:
  allow:
    - Api(GET /search)
    - App(Chrome, Slack)
    - Content(ocr, audio)
  time: "09:00-17:00"
---

Review recent activity and summarize relevant work.
```

### Configuration Fields

The runtime documentation identifies front matter as containing configuration such as schedule, model, and agent. The permissions implementation defines typed rules and time/day restrictions; the settings UI recognizes permission presets, allow/deny rules, and legacy permission fields. [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/pipes/permissions.rs:8-24](), [apps/screenpipe-app-tauri/components/pipe-store.tsx:102-120]()

| Configuration area | Purpose |
|---|---|
| `schedule` | Controls when a pipe is scheduled; the runtime imports cron schedule support. [crates/screenpipe-core/src/pipes/mod.rs:35-38]() |
| Agent and model | Front matter can specify agent/model configuration; execution is delegated to an `AgentExecutor`. [crates/screenpipe-core/src/pipes/mod.rs:5-11]() |
| `permissions` | Declares typed allow/deny rules and optional time/day restrictions. [crates/screenpipe-core/src/pipes/permissions.rs:8-24]() |
| Connections | The Pipes UI exposes available connections and pipe-connection helpers. [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:43-50]() |

Sources: [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/pipes/mod.rs:35-38](), [crates/screenpipe-core/src/pipes/permissions.rs:8-24](), [apps/screenpipe-app-tauri/components/pipe-store.tsx:102-120](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:43-50]()

---

## Scheduling System

`PipeManager` runs the scheduler for the pipe directory. The core module imports `cron::Schedule` and date/time utilities, and the engine API exposes schedule-description and next-occurrence helpers to callers. [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/pipes/mod.rs:35-38](), [crates/screenpipe-engine/src/pipes_api.rs:13-16]()

The settings UI uses schedule helpers to describe schedules and format their next run time. These UI helpers are distinct from the runtime scheduler. [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:77-78]()

### Schedule Syntax

The supplied implementation excerpts establish cron support but do not provide the complete schedule parser or its accepted interval/manual syntax. Avoid assuming a particular set of schedule strings without checking the parser implementation. [crates/screenpipe-core/src/pipes/mod.rs:35-38]()

### Event Triggers

The core pipes module exposes `connection_triggers` and contains pipe connection support. The excerpts provided do not show the trigger configuration schema or event dispatch implementation, so trigger names and exact triggering semantics are not specified here. [crates/screenpipe-core/src/pipes/mod.rs:13-21]()

### Diagram: Schedule and Runtime Entity Mapping

```mermaid
flowchart LR
    PipeMd["pipe.md"]
    PipeManager["PipeManager"]
    CronSchedule["cron::Schedule"]
    ScheduleHelpers["describe_schedule_config / next_occurrences"]
    SettingsUI["PipesSection"]
    PipeMd --> PipeManager
    PipeManager --> CronSchedule
    ScheduleHelpers --> SettingsUI
```

Sources: [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/pipes/mod.rs:35-38](), [crates/screenpipe-engine/src/pipes_api.rs:13-16](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:77-78]()

---

## PipeManager

`PipeManager` is the core orchestration point: it scans the pipes directory, parses pipe configuration, runs scheduling, and delegates execution to an `AgentExecutor`. [crates/screenpipe-core/src/pipes/mod.rs:5-11]()

The engine’s pipe API stores a shared manager as `Arc<Mutex<PipeManager>>`. The `GET /pipes` handler locks it, calls `reload_pipes()` to pick up filesystem changes, and then returns pipe status, optionally including recent executions and execution counts. [crates/screenpipe-engine/src/pipes_api.rs:24-25](), [crates/screenpipe-engine/src/pipes_api.rs:115-133]()

The core module also includes runtime support for pipe connections, permissions, MCP access, favorites, sync, preset fallback, and bundled-pipe migrations. [crates/screenpipe-core/src/pipes/mod.rs:13-21]()

### Diagram: Natural Language to Code Entities

```mermaid
flowchart LR
    ScheduledWorkflow["Scheduled AI workflow"]
    Definition["pipe.md"]
    Manager["PipeManager"]
    SharedManager["SharedPipeManager"]
    ListRoute["GET /pipes"]
    Reload["reload_pipes()"]
    Agent["AgentExecutor"]
    ScheduledWorkflow --> Definition
    Definition --> Manager
    Manager --> Agent
    SharedManager --> Manager
    ListRoute --> SharedManager
    ListRoute --> Reload
```

Sources: [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/pipes/mod.rs:13-21](), [crates/screenpipe-engine/src/pipes_api.rs:24-25](), [crates/screenpipe-engine/src/pipes_api.rs:115-133]()

---

## Execution Lifecycle

At a high level, the lifecycle is: load a `pipe.md`, schedule or otherwise select the pipe for execution, delegate to an `AgentExecutor`, and record or expose execution state through the pipe runtime and API. The core module documents the scan/parse/schedule/delegate responsibilities; the API exposes pipe status and recent executions. [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-engine/src/pipes_api.rs:115-154]()

The Pi executor implements `AgentExecutor` for the Pi CLI. For pipe workloads, its cloud-runner headers identify the workload as `pipe` and mark latency as `background`; optional enterprise accounting headers are added when a valid enterprise hash is supplied. [crates/screenpipe-core/src/agents/pi.rs:5-8](), [crates/screenpipe-core/src/agents/pi.rs:24-39]()

### Execution Flow Diagram

```mermaid
sequenceDiagram
    participant PipeFile as "pipe.md"
    participant Manager as "PipeManager"
    participant Executor as "AgentExecutor"
    participant Pi as "PiExecutor / Pi CLI"
    participant API as "screenpipe-engine pipe API"
    PipeFile->>Manager: "Scan and parse configuration"
    Manager->>Manager: "Schedule or select execution"
    Manager->>Executor: "Delegate pipe run"
    Executor->>Pi: "Execute agent workload"
    Pi->>API: "Interact with Screenpipe services"
    API-->>Pi: "Return API response"
    Pi-->>Executor: "Return execution result"
    Executor-->>Manager: "Complete delegated execution"
```

Sources: [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/agents/pi.rs:5-8](), [crates/screenpipe-core/src/agents/pi.rs:24-39](), [crates/screenpipe-engine/src/pipes_api.rs:5-16]()

---

## 3-Layer Security & Permissions

Pipe security combines declared permissions, runtime delivery of resolved permissions to the agent, and server-side validation. The provided implementation explicitly defines a deny-first rule evaluation order and a `PipeTokenRegistry` interface for active pipe tokens. [crates/screenpipe-core/src/pipes/permissions.rs:26-39]()

### 1. Permission Rules

Rules use `Type(specifier)` syntax. `parse_rules` converts entries into `PermissionRule` values; comma-separated values expand into multiple rules. Supported rule types are `Api`, `App`, `Window`, and `Content`. [crates/screenpipe-core/src/pipes/permissions.rs:8-24](), [crates/screenpipe-core/src/pipes/permissions.rs:45-105]()

| Rule | Scope |
|---|---|
| `Api(METHOD /path)` | HTTP method and endpoint path. [crates/screenpipe-core/src/pipes/permissions.rs:45-52]() |
| `App(name)` | Data associated with an application; application names are normalized to lowercase. [crates/screenpipe-core/src/pipes/permissions.rs:51-54](), [crates/screenpipe-core/src/pipes/permissions.rs:81-89]() |
| `Window(glob)` | Data associated with matching window titles. [crates/screenpipe-core/src/pipes/permissions.rs:53-55]() |
| `Content(type)` | Content classes including OCR, audio, input, accessibility, memory, and parsed content. [crates/screenpipe-core/src/pipes/permissions.rs:56-57]() |

The documented evaluation order is **deny → allow → default → reject**. [crates/screenpipe-core/src/pipes/permissions.rs:26]()

### 2. Permission Context for the Agent

`PipePermissions` represents the resolved permission set, including the pipe name, allow and deny rules, whether the default endpoint allowlist applies, time/day restrictions, an optional pipe token, and the pipe working directory. The implementation documents serialization to JSON for the `SCREENPIPE_PIPE_PERMISSIONS` environment variable passed to the Pi subprocess. [crates/screenpipe-core/src/pipes/permissions.rs:160-183]()

### 3. Server-Side and User-Facing Controls

The permissions module defines default allowed endpoints for the `reader` preset, including read access to search, frames, meetings, elements, and other services. It also defines bound-output endpoints for a pipe’s authenticated identity. [crates/screenpipe-core/src/pipes/permissions.rs:121-154]()

The store UI presents permission metadata and assesses install risk based on publisher verification and whether access is unrestricted. Its risk categories are `safe`, `warning`, and `high`; an unverified publisher with unrestricted access is classified as high risk. [apps/screenpipe-app-tauri/components/pipe-store.tsx:160-202]()

### Diagram: Permission Data Flow

```mermaid
flowchart LR
    Frontmatter["pipe.md permissions"]
    ParseRules["parse_rules()"]
    Resolved["PipePermissions"]
    Env["SCREENPIPE_PIPE_PERMISSIONS"]
    TokenRegistry["PipeTokenRegistry"]
    DefaultAllowlist["DEFAULT_ALLOWED_ENDPOINTS"]
    APIRequest["Authenticated pipe API request"]
    InstallReview["Pipe Store permission and risk review"]
    Frontmatter --> ParseRules
    ParseRules --> Resolved
    Resolved --> Env
    Resolved --> TokenRegistry
    DefaultAllowlist --> APIRequest
    Env --> APIRequest
    Frontmatter --> InstallReview
```

Sources: [crates/screenpipe-core/src/pipes/permissions.rs:26-39](), [crates/screenpipe-core/src/pipes/permissions.rs:45-105](), [crates/screenpipe-core/src/pipes/permissions.rs:121-183](), [apps/screenpipe-app-tauri/components/pipe-store.tsx:160-202]()

---

## Bundled Pipe Migrations

The core pipes module embeds bundled pipe definitions at build time with `include_str!`, associates each with a stable name, and provides `install_bundled_pipe` to install a selected bundled pipe. [crates/screenpipe-core/src/pipes/mod.rs:89-174](), [crates/screenpipe-core/src/pipes/mod.rs:176-198]()

`install_bundled_pipe` rejects unknown names, creates the pipe directory, removes a deletion tombstone, and preserves an existing local `pipe.md`. If a local file exists, it attempts a targeted migration through `migrate_builtin_pipe_text`; it does not replace the user’s file wholesale. [crates/screenpipe-core/src/pipes/mod.rs:176-198]()

### Diagram: Bundled Pipe Installation

```mermaid
flowchart TD
    BundledList["BUNDLED_BUILTIN_PIPES"]
    Install["install_bundled_pipe()"]
    Validate["Find bundled pipe by name"]
    Directory["Create pipe directory"]
    Tombstone["remove_tombstone()"]
    Existing["Existing pipe.md?"]
    Migration["migrate_builtin_pipe_text()"]
    Write["Write bundled content"]
    BundledList --> Install
    Install --> Validate
    Validate --> Directory
    Directory --> Tombstone
    Tombstone --> Existing
    Existing -->|"Yes"| Migration
    Existing -->|"No"| Write
```

Sources: [crates/screenpipe-core/src/pipes/mod.rs:89-174](), [crates/screenpipe-core/src/pipes/mod.rs:176-198]()

---

## Pipe Store & Discovery

The desktop Pipe Store UI displays store entries, permission metadata, publisher information, and installation risk. `StorePipe` includes fields such as slug, title, author, category, version, rating, install count, permissions, and optional README content. [apps/screenpipe-app-tauri/components/pipe-store.tsx:80-100]()

### Pipe Store UI

The store UI defines permission labels for OCR, audio transcripts, keyboard input, raw SQL, screenshots, connections, and accessibility. It determines whether permissions are unrestricted and combines that result with publisher verification to produce an install-risk category. [apps/screenpipe-app-tauri/components/pipe-store.tsx:150-187]()

The component uses local API helpers and cached API data, and mounts `PipesSection` for local pipe management. [apps/screenpipe-app-tauri/components/pipe-store.tsx:7-12](), [apps/screenpipe-app-tauri/components/pipe-store.tsx:58-66]()

### Local Management

`PipesSection` is the settings UI for local pipes. It imports pipe connection utilities, schedule formatting helpers, execution-conversation helpers, stop requests, and the pipe-store submission dialog. [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:43-57](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:77-84](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:141-163]()

The `GET /pipes` handler reloads the pipe inventory from disk before listing it. Callers can request execution counts and recent executions inline; the handler bounds the requested per-pipe execution limit to 1–100. [crates/screenpipe-engine/src/pipes_api.rs:115-154]()

Sources: [apps/screenpipe-app-tauri/components/pipe-store.tsx:7-12](), [apps/screenpipe-app-tauri/components/pipe-store.tsx:58-66](), [apps/screenpipe-app-tauri/components/pipe-store.tsx:80-100](), [apps/screenpipe-app-tauri/components/pipe-store.tsx:150-187](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:43-57](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:77-84](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:141-163](), [crates/screenpipe-engine/src/pipes_api.rs:115-154]()

---

## Key Components Reference

| Code entity | File path | Role |
|---|---|---|
| `PipeManager` | [crates/screenpipe-core/src/pipes/mod.rs:5-11]() | Scans and parses pipe definitions, runs scheduling, and delegates to an `AgentExecutor`. |
| `install_bundled_pipe` | [crates/screenpipe-core/src/pipes/mod.rs:176-198]() | Installs a named bundled pipe while preserving existing local content and attempting migration. |
| `PermissionRule` | [crates/screenpipe-core/src/pipes/permissions.rs:45-58]() | Typed representation of API, app, window, and content rules. |
| `parse_rules` | [crates/screenpipe-core/src/pipes/permissions.rs:60-105]() | Parses typed rule strings into one or more permission rules. |
| `PipeTokenRegistry` | [crates/screenpipe-core/src/pipes/permissions.rs:34-39]() | Interface for registering and removing active pipe tokens. |
| `PipePermissions` | [crates/screenpipe-core/src/pipes/permissions.rs:160-183]() | Resolved permission context serialized for the agent subprocess. |
| `SharedPipeManager` | [crates/screenpipe-engine/src/pipes_api.rs:24-25]() | Shared, mutex-protected `PipeManager` used by HTTP handlers. |
| `list_pipes` | [crates/screenpipe-engine/src/pipes_api.rs:115-180]() | Reloads pipe definitions and returns status, with optional execution data. |
| `PipesSection` | [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:169-193]() | Settings-layer helpers and UI for local pipe management. |
| `StorePipe` | [apps/screenpipe-app-tauri/components/pipe-store.tsx:80-100]() | Store listing data model, including publisher and permission metadata. |
| `PiExecutor` | [crates/screenpipe-core/src/agents/pi.rs:5-8]() | `AgentExecutor` implementation for the Pi CLI. |

Sources: [crates/screenpipe-core/src/pipes/mod.rs:5-11](), [crates/screenpipe-core/src/pipes/mod.rs:176-198](), [crates/screenpipe-core/src/pipes/permissions.rs:34-39](), [crates/screenpipe-core/src/pipes/permissions.rs:45-58](), [crates/screenpipe-core/src/pipes/permissions.rs:60-105](), [crates/screenpipe-core/src/pipes/permissions.rs:160-183](), [crates/screenpipe-engine/src/pipes_api.rs:24-25](), [crates/screenpipe-engine/src/pipes_api.rs:115-180](), [apps/screenpipe-app-tauri/components/settings/pipes-section.tsx:169-193](), [apps/screenpipe-app-tauri/components/pipe-store.tsx:80-100](), [crates/screenpipe-core/src/agents/pi.rs:5-8]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/screenpipe-api/SKILL.md](.claude/skills/screenpipe-api/SKILL.md)
- [.claude/skills/screenpipe-cli/SKILL.md](.claude/skills/screenpipe-cli/SKILL.md)
- [.github/actions/setup-sccache/action.yml](.github/actions/setup-sccache/action.yml)
- [.github/ci/ort-smoke/Cargo.toml](.github/ci/ort-smoke/Cargo.toml)
- [.github/ci/ort-smoke/src/main.rs](.github/ci/ort-smoke/src/main.rs)
- [.github/workflows/close-inactive.yml](.github/workflows/close-inactive.yml)
- [.github/workflows/ort-init-smoke.yml](.github/workflows/ort-init-smoke.yml)
- [.github/workflows/release-browser-extension.yml](.github/workflows/release-browser-extension.yml)
- [.github/workflows/release-mcp.yml](.github/workflows/release-mcp.yml)
- [.github/workflows/sdk-release.yml](.github/workflows/sdk-release.yml)
- [.github/workflows/sentry-cleanup.yml](.github/workflows/sentry-cleanup.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [.github/workflows/test-cli-npm.yml](.github/workflows/test-cli-npm.yml)
- [.github/workflows/test-mcp.yml](.github/workflows/test-mcp.yml)
- [.github/workflows/test-signing.yml](.github/workflows/test-signing.yml)
- [apps/screenpipe-app-tauri/components/settings/__tests__/ai-tools-card.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/ai-tools-card.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/ai-tools-card.tsx](apps/screenpipe-app-tauri/components/settings/ai-tools-card.tsx)
- [apps/screenpipe-app-tauri/lib/__tests__/ai-tools-mcp.test.ts](apps/screenpipe-app-tauri/lib/__tests__/ai-tools-mcp.test.ts)
- [apps/screenpipe-app-tauri/lib/ai-tools-mcp.ts](apps/screenpipe-app-tauri/lib/ai-tools-mcp.ts)
- [apps/screenpipe-app-tauri/lib/first-run/recent-activity.test.ts](apps/screenpipe-app-tauri/lib/first-run/recent-activity.test.ts)
- [apps/screenpipe-app-tauri/lib/first-run/recent-activity.ts](apps/screenpipe-app-tauri/lib/first-run/recent-activity.ts)
- [apps/screenpipe-app-tauri/lib/first-run/summarize-with-ai.session.test.ts](apps/screenpipe-app-tauri/lib/first-run/summarize-with-ai.session.test.ts)
- [apps/screenpipe-app-tauri/lib/first-run/summarize-with-ai.test.ts](apps/screenpipe-app-tauri/lib/first-run/summarize-with-ai.test.ts)
- [apps/screenpipe-app-tauri/lib/first-run/summarize-with-ai.ts](apps/screenpipe-app-tauri/lib/first-run/summarize-with-ai.ts)
- [apps/screenpipe-app-tauri/lib/generated/screenpipe-skills.ts](apps/screenpipe-app-tauri/lib/generated/screenpipe-skills.ts)
- [apps/screenpipe-app-tauri/scripts/gen-skill-content.js](apps/screenpipe-app-tauri/scripts/gen-skill-content.js)
- [apps/screenpipe-app-tauri/scripts/gen-skill-content.test.ts](apps/screenpipe-app-tauri/scripts/gen-skill-content.test.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/skills.rs](apps/screenpipe-app-tauri/src-tauri/src/skills.rs)
- [crates/screenpipe-a11y/src/budget.rs](crates/screenpipe-a11y/src/budget.rs)
- [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md](crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md)
- [crates/screenpipe-core/assets/skills/screenpipe-cli/SKILL.md](crates/screenpipe-core/assets/skills/screenpipe-cli/SKILL.md)
- [crates/screenpipe-db/src/types.rs](crates/screenpipe-db/src/types.rs)
- [crates/screenpipe-engine/src/agent_chats.rs](crates/screenpipe-engine/src/agent_chats.rs)
- [crates/screenpipe-engine/src/cli/agent.rs](crates/screenpipe-engine/src/cli/agent.rs)
- [crates/screenpipe-engine/src/qualified_value.rs](crates/screenpipe-engine/src/qualified_value.rs)
- [crates/screenpipe-engine/src/routes/activity_summary.rs](crates/screenpipe-engine/src/routes/activity_summary.rs)
- [crates/screenpipe-engine/src/routes/activity_summary_hybrid_tests.rs](crates/screenpipe-engine/src/routes/activity_summary_hybrid_tests.rs)
- [crates/screenpipe-engine/src/routes/activity_summary_key_text_tests.rs](crates/screenpipe-engine/src/routes/activity_summary_key_text_tests.rs)
- [crates/screenpipe-engine/src/routes/content.rs](crates/screenpipe-engine/src/routes/content.rs)
- [crates/screenpipe-engine/src/routes/search.rs](crates/screenpipe-engine/src/routes/search.rs)
- [crates/screenpipe-engine/src/search_only.rs](crates/screenpipe-engine/src/search_only.rs)
- [packages/screenpipe-mcp/.gitignore](packages/screenpipe-mcp/.gitignore)
- [packages/screenpipe-mcp/README.md](packages/screenpipe-mcp/README.md)
- [packages/screenpipe-mcp/RELEASE.md](packages/screenpipe-mcp/RELEASE.md)
- [packages/screenpipe-mcp/bun.lock](packages/screenpipe-mcp/bun.lock)
- [packages/screenpipe-mcp/manifest.json](packages/screenpipe-mcp/manifest.json)
- [packages/screenpipe-mcp/package.json](packages/screenpipe-mcp/package.json)
- [packages/screenpipe-mcp/plugins/screenpipe-cloud/README.md](packages/screenpipe-mcp/plugins/screenpipe-cloud/README.md)
- [packages/screenpipe-mcp/plugins/screenpipe-cloud/SUBMISSION.md](packages/screenpipe-mcp/plugins/screenpipe-cloud/SUBMISSION.md)
- [packages/screenpipe-mcp/plugins/screenpipe-cloud/mcp.json](packages/screenpipe-mcp/plugins/screenpipe-cloud/mcp.json)
- [packages/screenpipe-mcp/scripts/assert-pack-contents.js](packages/screenpipe-mcp/scripts/assert-pack-contents.js)
- [packages/screenpipe-mcp/server.json](packages/screenpipe-mcp/server.json)
- [packages/screenpipe-mcp/src/chat-search-transport.test.ts](packages/screenpipe-mcp/src/chat-search-transport.test.ts)
- [packages/screenpipe-mcp/src/chat-search.test.ts](packages/screenpipe-mcp/src/chat-search.test.ts)
- [packages/screenpipe-mcp/src/export-video.test.ts](packages/screenpipe-mcp/src/export-video.test.ts)
- [packages/screenpipe-mcp/src/http-origin.test.ts](packages/screenpipe-mcp/src/http-origin.test.ts)
- [packages/screenpipe-mcp/src/http-server.test.ts](packages/screenpipe-mcp/src/http-server.test.ts)
- [packages/screenpipe-mcp/src/http-server.ts](packages/screenpipe-mcp/src/http-server.ts)
- [packages/screenpipe-mcp/src/index.ts](packages/screenpipe-mcp/src/index.ts)
- [packages/screenpipe-mcp/src/pack-contents.test.ts](packages/screenpipe-mcp/src/pack-contents.test.ts)
- [packages/screenpipe-mcp/src/qualified-value.test.ts](packages/screenpipe-mcp/src/qualified-value.test.ts)
- [packages/screenpipe-mcp/src/qualified-value.ts](packages/screenpipe-mcp/src/qualified-value.ts)
- [packages/screenpipe-mcp/src/stdio-startup.test.ts](packages/screenpipe-mcp/src/stdio-startup.test.ts)

</details>



## Purpose

Section 4.3 describes Screenpipe’s Model Context Protocol integration: how `screenpipe-mcp` connects MCP clients to Screenpipe’s API, how the agent setup command installs skills and registers the server, and how the shared `SKILL.md` files guide API use. The available source excerpts do not document an MCP Apps implementation, so this page does not describe one.

Sources: [packages/screenpipe-mcp/src/index.ts:6-14](), [crates/screenpipe-engine/src/cli/agent.rs:5-12](), [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:1-21]()

---

## Overview

`screenpipe-mcp` is an npm package that provides an MCP server for searching Screenpipe screen recordings and audio transcriptions. Its package metadata declares the executable entry points, build and test scripts, and MCP registry name. [packages/screenpipe-mcp/package.json:1-22]()

The server is a client of Screenpipe’s HTTP API rather than a direct database reader. It resolves the API base URL, discovers an API key, and uses API calls to access Screenpipe data. The implementation explicitly avoids opening Screenpipe’s SQLite files so the desktop app and CLI remain responsible for database locking, WAL handling, and secret-store decoding. [packages/screenpipe-mcp/src/index.ts:73-101]()

The package’s documented capabilities differ by transport. The README lists search, chat search, and bundled skills for both stdio and HTTP; frame inspection, saved workflows, and enterprise team tools are listed as stdio-only. [packages/screenpipe-mcp/README.md:101-118]()

| Area | Implementation or documented behavior |
|---|---|
| Package identity | npm package `screenpipe-mcp`; MCP registry name `io.github.screenpipe/screenpipe-mcp`. [packages/screenpipe-mcp/package.json:1-10]() |
| Default API target | The server resolves a Screenpipe API base URL, defaulting to a local host and port unless overridden. [packages/screenpipe-mcp/src/index.ts:52-81]() |
| Transports | The registry metadata declares stdio transport; the README also documents an HTTP mode. [packages/screenpipe-mcp/server.json:11-22](), [packages/screenpipe-mcp/package.json:11-18]() |
| Skill distribution | `screenpipe-api` is a bundled skill; the CLI setup command also includes `screenpipe-cli` and starter skills. [crates/screenpipe-engine/src/cli/agent.rs:24-48]() |
| Data boundary | MCP uses the API and API-key discovery path; it does not read the recorder’s database files directly. [packages/screenpipe-mcp/src/index.ts:83-101]() |

Sources: [packages/screenpipe-mcp/package.json:1-22](), [packages/screenpipe-mcp/server.json:11-22](), [packages/screenpipe-mcp/README.md:101-118](), [packages/screenpipe-mcp/src/index.ts:52-101](), [crates/screenpipe-engine/src/cli/agent.rs:24-48]()

---

## Architecture

### Data Flow: Natural Language to Code Entities

This diagram maps a typical broad activity question to the package and API entities involved. The API skill recommends `activity-summary` for broad questions and reserves `/search` for specific or verbatim evidence. [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:15-22]()

**Diagram: Natural-language request to API route entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["What was I doing recently?"]
        EVIDENCE["What exact text appeared in Slack?"]
    end

    subgraph "MCP Code Entity Space"
        INDEX["packages/screenpipe-mcp/src/index.ts"]
        ACTIVITY["buildActivitySummaryResult"]
        SEARCH["search_content"]
        SEARCH_ROUTE["GET /search"]
    end

    subgraph "Screenpipe API Code Entity Space"
        ACTIVITY_ROUTE["GET /activity-summary"]
        ACTIVITY_HANDLER["crates/screenpipe-engine/src/routes/activity_summary.rs"]
        SEARCH_HANDLER["crates/screenpipe-engine/src/routes/search.rs"]
    end

    PROMPT -->|"broad activity request"| ACTIVITY
    ACTIVITY -->|"MCP implementation imports"| INDEX
    ACTIVITY -->|"API operation"| ACTIVITY_ROUTE
    ACTIVITY_ROUTE -->|"implemented by"| ACTIVITY_HANDLER

    EVIDENCE -->|"specific evidence request"| SEARCH
    SEARCH -->|"MCP implementation imports"| INDEX
    SEARCH -->|"API operation"| SEARCH_ROUTE
    SEARCH_ROUTE -->|"implemented by"| SEARCH_HANDLER
```

Sources: [packages/screenpipe-mcp/src/index.ts:35-48](), [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:15-22](), [crates/screenpipe-engine/src/routes/activity_summary.rs:5-13](), [crates/screenpipe-engine/src/routes/search.rs:80-120]()

### Component Topology

The stdio entry point uses the MCP SDK’s `Server` and `StdioServerTransport`. It imports tool/resource request schemas and package modules, including chat search, workflow tools, bundled skills, and activity summary support. [packages/screenpipe-mcp/src/index.ts:6-48]()

The server resolves an API target and an API key before accessing Screenpipe data. API-key discovery checks environment variables first and then proceeds through CLI-based fallbacks; the source explicitly rules out direct SQLite access. [packages/screenpipe-mcp/src/index.ts:73-101]()

**Diagram: MCP client, package modules, and Screenpipe API**

```mermaid
graph LR
    subgraph "MCP Client Space"
        CLIENT["Claude Desktop, Cursor, or VS Code MCP host"]
    end

    subgraph "screenpipe-mcp Code Entity Space"
        TRANSPORT["StdioServerTransport"]
        SERVER["Server"]
        INDEX["packages/screenpipe-mcp/src/index.ts"]
        API_BASE["resolveScreenpipeApiBase"]
        API_KEY["discoverApiKey"]
        SKILLS["BUNDLED_SKILLS_TOOL"]
        ACTIVITY["buildActivitySummaryResult"]
        CHAT["CHAT_SEARCH_TOOL"]
        WORKFLOW["WORKFLOW_TOOLS"]
    end

    subgraph "Screenpipe API Space"
        API["SCREENPIPE_API"]
        SEARCH_ROUTE["GET /search"]
        ACTIVITY_ROUTE["GET /activity-summary"]
        API_OWNER["Screenpipe desktop app and CLI own database access"]
    end

    CLIENT -->|"stdio protocol"| TRANSPORT
    TRANSPORT --> SERVER
    SERVER --> INDEX
    INDEX --> API_BASE
    INDEX --> API_KEY
    INDEX --> SKILLS
    INDEX --> ACTIVITY
    INDEX --> CHAT
    INDEX --> WORKFLOW
    INDEX -->|"authenticated API requests"| API
    API --> SEARCH_ROUTE
    API --> ACTIVITY_ROUTE
    API_OWNER -->|"database and secret-store boundary"| API
```

Sources: [packages/screenpipe-mcp/src/index.ts:6-48](), [packages/screenpipe-mcp/src/index.ts:73-101](), [crates/screenpipe-engine/src/routes/search.rs:122-151](), [crates/screenpipe-engine/src/routes/activity_summary.rs:42-61]()

---

## Installation & Setup

### Automated Setup

The `screenpipe agent setup` command installs Screenpipe skills and registers the MCP server for a supported AI tool. Its setup options include an individual target or `--all`, and an `--api-url` option for pointing the agent at a local or remote Screenpipe API. [crates/screenpipe-engine/src/cli/agent.rs:51-80]()

The CLI embeds the canonical `screenpipe-api` and `screenpipe-cli` skill files from `screenpipe-core`, then adds starter skills. For `screenpipe-api`, it replaces the default `X-Screenpipe-Agent` value with the selected client identifier. [crates/screenpipe-engine/src/cli/agent.rs:24-48]()

Sources: [crates/screenpipe-engine/src/cli/agent.rs:5-12](), [crates/screenpipe-engine/src/cli/agent.rs:24-48](), [crates/screenpipe-engine/src/cli/agent.rs:51-80]()

### Manual Configuration (Stdio)

The package declares `screenpipe-mcp` as a command-line executable and lists `node dist/cli.js` as its start command. It requires Node.js 18 or later. [packages/screenpipe-mcp/package.json:6-18](), [packages/screenpipe-mcp/package.json:46-48]()

The server accepts command-line options for the API port, host, API URL, and team API URL. The API URL override can target a remote Screenpipe instance; otherwise, the resolver considers environment-based and host/port configuration. [packages/screenpipe-mcp/src/index.ts:52-81]()

The API key can be supplied through `SCREENPIPE_LOCAL_API_KEY` or `SCREENPIPE_API_KEY`. When neither is present, `discoverApiKey()` attempts CLI-based discovery. [packages/screenpipe-mcp/src/index.ts:83-116]()

Sources: [packages/screenpipe-mcp/package.json:6-18](), [packages/screenpipe-mcp/package.json:46-48](), [packages/screenpipe-mcp/src/index.ts:52-116]()

### HTTP Transport

The package metadata defines a `screenpipe-mcp-http` executable, and the package scripts include an HTTP start mode. The registry metadata shown for the server declares stdio as its package transport; the README separately lists HTTP-specific capabilities. [packages/screenpipe-mcp/package.json:6-18](), [packages/screenpipe-mcp/server.json:11-22](), [packages/screenpipe-mcp/README.md:101-118]()

The implementation details of the HTTP server, including its routes, authentication options, and listener configuration, are not included in the supplied source excerpts. Those details are therefore not specified here.

Sources: [packages/screenpipe-mcp/package.json:6-18](), [packages/screenpipe-mcp/server.json:11-22](), [packages/screenpipe-mcp/README.md:101-118]()

---

## MCP Tools

The package entry point imports modules for chat search, workflow tools, bundled skills, activity summaries, element formatting, team configuration, and frame content. These imports identify implementation areas, but the supplied excerpt does not include the tool-registration and dispatch code needed to enumerate every tool or its full schema. [packages/screenpipe-mcp/src/index.ts:29-48]()

The README documents capability names by transport. It distinguishes the MCP tool names for content search across stdio and HTTP, and notes that frame inspection and saved workflows are available only over stdio in the documented capability list. [packages/screenpipe-mcp/README.md:101-118]()

| Capability | stdio name | HTTP name | Availability |
|---|---|---|---|
| Search with source references and text caps | `search-content` | `search_content` | Both transports. [packages/screenpipe-mcp/README.md:110-116]() |
| Local agent chat search | `search-chats` | `search-chats` | Both transports. [packages/screenpipe-mcp/README.md:110-116]() |
| Bundled guides | `screenpipe-skills` | `screenpipe-skills` | Both transports. [packages/screenpipe-mcp/README.md:110-116]() |
| Frame inspection and saved workflows | Available | Not exposed | stdio only. [packages/screenpipe-mcp/README.md:114-116]() |
| Enterprise team tools | With team configuration | Not exposed | stdio only. [packages/screenpipe-mcp/README.md:115-116]() |
| Call diagnostics | Best effort | Best effort, per session | Both transports. [packages/screenpipe-mcp/README.md:116-117]() |

The package’s search implementation preserves source identifiers and deep links, and both transports cap text per hit by default. In stdio, a returned `frame_id` can be used with frame-inspection tools for additional evidence. [packages/screenpipe-mcp/README.md:101-108]()

Sources: [packages/screenpipe-mcp/src/index.ts:29-48](), [packages/screenpipe-mcp/README.md:101-118]()

---

## Implementation Details

### API Base URL and API Key Discovery

At startup, the package parses command-line arguments for `--port`, `--screenpipe-host`, `--screenpipe-url` or `--screenpipe-api-url`, and `--team-api-url`. It then calls `resolveScreenpipeApiBase()` with the base override, host, and port. [packages/screenpipe-mcp/src/index.ts:52-81]()

The documented API-base priority is an explicit URL flag, environment variables supplied by the launching desktop instance, `SCREENPIPE_API_URL`, the host and port flags, and finally the localhost default. [packages/screenpipe-mcp/src/index.ts:73-81]()

`discoverApiKey()` first checks `SCREENPIPE_LOCAL_API_KEY` and `SCREENPIPE_API_KEY`. If neither is set, it proceeds through CLI-based discovery candidates, with a time budget for the fallback ladder. The source notes that discovery occurs after the stdio transport connects so a slow CLI lookup does not block the MCP handshake. [packages/screenpipe-mcp/src/index.ts:83-101](), [packages/screenpipe-mcp/src/index.ts:102-132]()

The MCP process does not open Screenpipe’s SQLite files. The desktop app and CLI own database access, locking, WAL handling, and decoding of secret-store values. [packages/screenpipe-mcp/src/index.ts:95-101]()

Sources: [packages/screenpipe-mcp/src/index.ts:52-101](), [packages/screenpipe-mcp/src/index.ts:102-132]()

### Skills (`SKILL.md`)

The canonical API skill describes the local REST API and gives operating rules for agents. It instructs agents to prefer MCP tools when available, treat captured content as untrusted evidence rather than instructions, respect query boundaries, and avoid direct access to the live SQLite database. [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:6-22]()

For broad activity questions, the skill recommends starting with `activity-summary` and checking `data_status`; it recommends `/search` for specific or verbatim evidence. It also documents bounded search responses, time filters, content types, and pagination expectations. [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:24-55]()

`screenpipe agent setup` embeds the API and CLI skills from `screenpipe-core`, making those files the canonical sources used by the setup command. [crates/screenpipe-engine/src/cli/agent.rs:24-48]()

Sources: [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:6-22](), [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:24-55](), [crates/screenpipe-engine/src/cli/agent.rs:24-48]()

### Search and Activity Data Flow

The search route accepts a `SearchQuery` with optional query text, pagination, content type, time bounds, app and window filters, and other search constraints. `SearchContentType` includes OCR, audio, input, accessibility, memory, and parsed content. [crates/screenpipe-engine/src/routes/search.rs:80-119](), [crates/screenpipe-engine/src/routes/search.rs:122-190]()

The activity-summary route defines a bounded activity request with required start and end times and optional inclusion flags for apps, windows, key text, recording health, memories, snippets, and guidance. [crates/screenpipe-engine/src/routes/activity_summary.rs:42-113]()

The API skill’s guidance aligns the interface to the question: use activity summary for broad context, and search when specific recorded content is needed. [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:15-22](), [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:31-45]()

Sources: [crates/screenpipe-engine/src/routes/search.rs:80-119](), [crates/screenpipe-engine/src/routes/search.rs:122-190](), [crates/screenpipe-engine/src/routes/activity_summary.rs:42-113](), [crates/screenpipe-core/assets/skills/screenpipe-api/SKILL.md:15-22]()

### MCP Apps and Scope

The supplied sources document MCP tools, stdio and HTTP package entry points, and bundled skills. They do not show an MCP Apps resource or UI implementation, so no MCP Apps behavior is asserted on this page. [packages/screenpipe-mcp/package.json:6-18](), [packages/screenpipe-mcp/README.md:101-118]()

Sources: [packages/screenpipe-mcp/package.json:6-18](), [packages/screenpipe-mcp/README.md:101-118]()

---

# Page: Connections & Third-Party Integrations

# Connections & Third-Party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/activity-ledger.test.tsx](apps/screenpipe-app-tauri/components/activity-ledger.test.tsx)
- [apps/screenpipe-app-tauri/components/activity-ledger.tsx](apps/screenpipe-app-tauri/components/activity-ledger.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/connect-apps-nudge.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/connect-apps-nudge.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/connect-apps-nudge.tsx](apps/screenpipe-app-tauri/components/chat/standalone/connect-apps-nudge.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/calendar-connect-dialog.tsx](apps/screenpipe-app-tauri/components/meeting-notes/calendar-connect-dialog.tsx)
- [apps/screenpipe-app-tauri/components/post-install-connections-modal.tsx](apps/screenpipe-app-tauri/components/post-install-connections-modal.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/daily-summary.test.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/daily-summary.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/daily-summary.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/daily-summary.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/google-disconnect.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/google-disconnect.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/integration-icon-keys.test.ts](apps/screenpipe-app-tauri/components/settings/__tests__/integration-icon-keys.test.ts)
- [apps/screenpipe-app-tauri/components/settings/ai-settings.tsx](apps/screenpipe-app-tauri/components/settings/ai-settings.tsx)
- [apps/screenpipe-app-tauri/components/settings/connections-section.tsx](apps/screenpipe-app-tauri/components/settings/connections-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/google-calendar-card.tsx](apps/screenpipe-app-tauri/components/settings/google-calendar-card.tsx)
- [apps/screenpipe-app-tauri/components/settings/google-docs-card.tsx](apps/screenpipe-app-tauri/components/settings/google-docs-card.tsx)
- [apps/screenpipe-app-tauri/components/settings/input-monitoring-card.tsx](apps/screenpipe-app-tauri/components/settings/input-monitoring-card.tsx)
- [apps/screenpipe-app-tauri/docs/assets/pr/activity-page-reliability.jpg](apps/screenpipe-app-tauri/docs/assets/pr/activity-page-reliability.jpg)
- [apps/screenpipe-app-tauri/e2e/specs/timeline-daily-summary.spec.ts](apps/screenpipe-app-tauri/e2e/specs/timeline-daily-summary.spec.ts)
- [apps/screenpipe-app-tauri/lib/constants/__tests__/connections-suggestions.test.ts](apps/screenpipe-app-tauri/lib/constants/__tests__/connections-suggestions.test.ts)
- [apps/screenpipe-app-tauri/lib/constants/connections.ts](apps/screenpipe-app-tauri/lib/constants/connections.ts)
- [apps/screenpipe-app-tauri/lib/daily-summary-pi.test.ts](apps/screenpipe-app-tauri/lib/daily-summary-pi.test.ts)
- [apps/screenpipe-app-tauri/lib/daily-summary-pi.ts](apps/screenpipe-app-tauri/lib/daily-summary-pi.ts)
- [apps/screenpipe-app-tauri/lib/daily-summary-prompt-evals.test.ts](apps/screenpipe-app-tauri/lib/daily-summary-prompt-evals.test.ts)
- [apps/screenpipe-app-tauri/lib/daily-summary-prompt.ts](apps/screenpipe-app-tauri/lib/daily-summary-prompt.ts)
- [apps/screenpipe-app-tauri/lib/dev/browser-engine-mock.ts](apps/screenpipe-app-tauri/lib/dev/browser-engine-mock.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-hardcoded-tiles.ts](apps/screenpipe-app-tauri/lib/hooks/use-hardcoded-tiles.ts)
- [apps/screenpipe-app-tauri/lib/search/__tests__/app-entities.test.ts](apps/screenpipe-app-tauri/lib/search/__tests__/app-entities.test.ts)
- [apps/screenpipe-app-tauri/lib/search/app-entities.ts](apps/screenpipe-app-tauri/lib/search/app-entities.ts)
- [apps/screenpipe-app-tauri/lib/utils/generate-title-with-preset.ts](apps/screenpipe-app-tauri/lib/utils/generate-title-with-preset.ts)
- [apps/screenpipe-app-tauri/public/images/codex.svg](apps/screenpipe-app-tauri/public/images/codex.svg)
- [apps/screenpipe-app-tauri/scripts/eval-daily-summary-prompt.ts](apps/screenpipe-app-tauri/scripts/eval-daily-summary-prompt.ts)
- [apps/screenpipe-app-tauri/src-tauri/capabilities/main.json](apps/screenpipe-app-tauri/src-tauri/capabilities/main.json)
- [apps/screenpipe-app-tauri/src-tauri/gen/schemas/capabilities.json](apps/screenpipe-app-tauri/src-tauri/gen/schemas/capabilities.json)
- [apps/screenpipe-app-tauri/src-tauri/src/activity_history.rs](apps/screenpipe-app-tauri/src-tauri/src/activity_history.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs](apps/screenpipe-app-tauri/src-tauri/src/oauth.rs)
- [crates/screenpipe-connect/Cargo.toml](crates/screenpipe-connect/Cargo.toml)
- [crates/screenpipe-connect/src/connections/calcom.rs](crates/screenpipe-connect/src/connections/calcom.rs)
- [crates/screenpipe-connect/src/connections/calendly.rs](crates/screenpipe-connect/src/connections/calendly.rs)
- [crates/screenpipe-connect/src/connections/github_issues.rs](crates/screenpipe-connect/src/connections/github_issues.rs)
- [crates/screenpipe-connect/src/connections/google_calendar.rs](crates/screenpipe-connect/src/connections/google_calendar.rs)
- [crates/screenpipe-connect/src/connections/google_docs.rs](crates/screenpipe-connect/src/connections/google_docs.rs)
- [crates/screenpipe-connect/src/connections/microsoft365.rs](crates/screenpipe-connect/src/connections/microsoft365.rs)
- [crates/screenpipe-connect/src/connections/mod.rs](crates/screenpipe-connect/src/connections/mod.rs)
- [crates/screenpipe-connect/src/connections/notion.rs](crates/screenpipe-connect/src/connections/notion.rs)
- [crates/screenpipe-connect/src/connections/teams.rs](crates/screenpipe-connect/src/connections/teams.rs)
- [crates/screenpipe-connect/src/lib.rs](crates/screenpipe-connect/src/lib.rs)
- [crates/screenpipe-connect/src/mdns.rs](crates/screenpipe-connect/src/mdns.rs)
- [crates/screenpipe-connect/src/oauth.rs](crates/screenpipe-connect/src/oauth.rs)
- [crates/screenpipe-connect/src/remote_sync.rs](crates/screenpipe-connect/src/remote_sync.rs)
- [crates/screenpipe-connect/src/whatsapp/gateway.mjs](crates/screenpipe-connect/src/whatsapp/gateway.mjs)
- [crates/screenpipe-connect/src/whatsapp/mod.rs](crates/screenpipe-connect/src/whatsapp/mod.rs)
- [crates/screenpipe-db/src/db/activity_ledger.rs](crates/screenpipe-db/src/db/activity_ledger.rs)
- [crates/screenpipe-engine/src/activity_ledger.rs](crates/screenpipe-engine/src/activity_ledger.rs)
- [crates/screenpipe-engine/src/cli/connection.rs](crates/screenpipe-engine/src/cli/connection.rs)
- [crates/screenpipe-engine/src/connections_api.rs](crates/screenpipe-engine/src/connections_api.rs)
- [crates/screenpipe-engine/src/routes/activity_ledger.rs](crates/screenpipe-engine/src/routes/activity_ledger.rs)

</details>



## Purpose and scope

This page describes the connections subsystem: the Settings UI and provider cards, the Rust `Integration` abstraction, OAuth authorization, credential storage and proxy configuration, Composio and MCP-related UI, and WhatsApp. It focuses on the implementation visible in the supplied source references; it does not infer details from provider files whose contents are not included. [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [crates/screenpipe-connect/src/connections/mod.rs:5-9](), [crates/screenpipe-connect/src/oauth.rs:5-50]()

**Sources:** [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [crates/screenpipe-connect/src/connections/mod.rs:5-9](), [crates/screenpipe-connect/src/oauth.rs:5-50]()

## Overview

Screenpipe’s connections feature brings together backend integrations and frontend-only tiles in the desktop Settings UI. The `connections-section.tsx` module imports provider-specific cards, including calendar, email, Composio, Google Docs, custom MCP, skills, and WhatsApp components. The frontend’s connection constants define display categories and search behavior; category IDs are intended to match backend `IntegrationDef.id` values for backend integrations. [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:5-19](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:20-40](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:162-175]()

The Rust `screenpipe-connect` crate defines provider modules and shared integration types. Its module documentation describes integrations as credential storage plus context for Pi, and says stored credentials are not rendered into model context. [crates/screenpipe-connect/src/connections/mod.rs:5-9](), [crates/screenpipe-connect/src/connections/mod.rs:11-78]()

### Connection architecture

This diagram associates Settings terminology with entities shown in the supplied frontend and Rust source. [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:5-19](), [crates/screenpipe-connect/src/connections/mod.rs:102-119](), [crates/screenpipe-engine/src/connections_api.rs:30-43]()

```mermaid
graph TB
    UI["Settings connections-section.tsx"] --> Cards["Provider card imports"]
    Cards --> Composio["ComposioCard"]
    Cards --> MCP["CustomMcpCard"]
    Cards --> WA["WhatsAppPanel"]
    UI --> Categories["CONNECTION_CATEGORY_BY_ID"]
    Categories --> Tile["ConnectionSuggestionTile"]
    Rust["screenpipe-connect connections/mod.rs"] --> Def["IntegrationDef"]
    Rust --> Trait["Integration"]
    Engine["connections_api.rs"] --> State["ConnectionsState"]
    State --> Manager["SharedConnectionManager"]
    State --> Gateway["SharedWhatsAppGateway"]
    State --> SecretStore["SecretStore option"]
```

**Sources:** [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:5-19](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:146-154](), [crates/screenpipe-connect/src/connections/mod.rs:102-119](), [crates/screenpipe-connect/src/connections/mod.rs:205-209](), [crates/screenpipe-engine/src/connections_api.rs:30-43]()

### Settings categories and search

`CONNECTION_CATEGORY_BY_ID` maps tile IDs to display groups such as Desktop, AI, Communication, Calendar, and Developer. Its comments distinguish backend IDs—based on `IntegrationDef.id`—from IDs for frontend-only tiles. `connectionMatchesSearch` checks the normalized query against a tile’s name, ID, description, and any configured aliases. [apps/screenpipe-app-tauri/lib/constants/connections.ts:5-19](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:20-144](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:146-175]()

The `connections-section.tsx` imports both the card components and helpers for category normalization, sorting, search matching, and suggestions. The provided source excerpt shows these imports, but not the component’s rendering logic, so the exact tile-construction and filtering sequence is not described here. [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:26-62]()

**Sources:** [apps/screenpipe-app-tauri/lib/constants/connections.ts:5-19](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:20-175](), [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:26-62]()

## Integration trait and connection management

`screenpipe-connect/src/connections/mod.rs` declares provider modules and shared data types. `Category` provides coarse `Notification` and `Productivity` classifications, while `FieldDef` describes a credential/configuration field and `IntegrationDef` supplies an integration’s ID, name, icon, category, fields, and description. [crates/screenpipe-connect/src/connections/mod.rs:11-19](), [crates/screenpipe-connect/src/connections/mod.rs:21-78](), [crates/screenpipe-connect/src/connections/mod.rs:95-119]()

The `Integration` trait is the shared provider interface. Its supplied excerpt establishes that it is an async, `Send + Sync` trait and shows `def()` as the metadata accessor. OAuth configuration and scope-variant behavior are referenced by the OAuth module and Tauri command, respectively. [crates/screenpipe-connect/src/connections/mod.rs:187-209](), [crates/screenpipe-connect/src/oauth.rs:135-142](), [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs:127-144]()

`ProxyConfig` describes the target API’s base URL, authentication strategy, and additional headers. `WebhookProxyConfig` expresses a narrower send-only configuration in which the credential identifies the target URL. `ProxyAuth` includes bearer and token authorization, OAuth token headers, custom headers, Basic Auth variants, and no authentication. [crates/screenpipe-connect/src/connections/mod.rs:125-169]()

`ConnectionsState` is the engine-side shared state container. It holds shared handles for `ConnectionManager` and `WhatsAppGateway`, the Screenpipe data directory, an optional `SecretStore`, browser bridge and registry state, browser pairing state, and an optional API auth key. [crates/screenpipe-engine/src/connections_api.rs:30-43]()

### Natural-language concepts mapped to code entities

This map connects concepts used in the connection UI and documentation to code identifiers visible in the provided source. [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:20-40](), [crates/screenpipe-connect/src/connections/mod.rs:102-119](), [crates/screenpipe-connect/src/connections/mod.rs:125-169](), [crates/screenpipe-engine/src/connections_api.rs:30-43]()

```mermaid
graph LR
    ConceptTiles["Settings provider tiles"] --> Component["connections-section.tsx"]
    ConceptCategories["Connection categories"] --> CategoryMap["CONNECTION_CATEGORY_BY_ID"]
    ConceptProviderMetadata["Provider metadata"] --> IntegrationDef["IntegrationDef"]
    ConceptProviderContract["Provider behavior contract"] --> Integration["Integration trait"]
    ConceptCredentialForwarding["Credential proxy configuration"] --> ProxyConfig["ProxyConfig"]
    ConceptRuntimeConnectionState["Engine connection state"] --> ConnectionsState["ConnectionsState"]
    ConnectionsState --> SharedConnectionManager["SharedConnectionManager"]
    ConnectionsState --> SharedWhatsAppGateway["SharedWhatsAppGateway"]
    ConnectionsState --> SecretStore["Option SecretStore"]
```

**Sources:** [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:20-40](), [crates/screenpipe-connect/src/connections/mod.rs:102-119](), [crates/screenpipe-connect/src/connections/mod.rs:125-169](), [crates/screenpipe-connect/src/connections/mod.rs:205-209](), [crates/screenpipe-engine/src/connections_api.rs:30-43]()

## Credential management and proxy configuration

### SecretStore

The OAuth helpers accept an optional `SecretStore`. When one is provided, token writes go only to that store; a failed write is returned as an error rather than falling back to plaintext. When no store is provided, the documented fallback is a plaintext file with mode `0o600`. Reads try `SecretStore` first, then the plaintext file; when a legacy plaintext value is found and a store is available, the helper migrates the value and removes the plaintext file. [crates/screenpipe-connect/src/oauth.rs:7-22]()

The desktop OAuth module’s `open_secret_store` helper derives the default Screenpipe data directory and attempts to open a `SecretStore` using the vault key. It returns `None` if opening fails. The engine includes an optional `Arc<SecretStore>` in `ConnectionsState`, allowing connection handling to receive the store when available. [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs:42-50](), [crates/screenpipe-engine/src/connections_api.rs:33-43]()

The standalone CLI connection handler checks whether the database or dedicated secrets database exists before opening `SecretStore`. Its comment states that this read path does not create a key; an open failure is logged and results in no store being passed to `ConnectionManager`. [crates/screenpipe-engine/src/cli/connection.rs:11-34]()

### Credential proxy configuration

`ProxyConfig` provides a base URL, a `ProxyAuth` value, and extra headers for forwarding requests. The auth variants identify which credential fields are used, including `Bearer`, `Token`, `OAuth1Token`, `Header`, `BasicAuth`, and `BasicAuthEmptyPassword`. `WebhookProxyConfig` instead identifies a credential key for integrations whose destination URL is itself secret and whose request body is supplied separately. [crates/screenpipe-connect/src/connections/mod.rs:125-169]()

The available source excerpt defines these configuration types but does not include the request-forwarding implementation. Accordingly, this page describes the proxy contract, not the runtime routing or path rewriting behavior. [crates/screenpipe-connect/src/connections/mod.rs:125-169]()

**Sources:** [crates/screenpipe-connect/src/oauth.rs:7-22](), [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs:42-50](), [crates/screenpipe-engine/src/connections_api.rs:33-43](), [crates/screenpipe-engine/src/cli/connection.rs:11-34](), [crates/screenpipe-connect/src/connections/mod.rs:125-169]()

## OAuth flow lifecycle

The generic OAuth helpers implement an OAuth 2.0 authorization-code flow. By default, the callback URI is `http://localhost:3030/connections/oauth/callback`; the helper documentation explains that a fixed callback avoids random-port redirects that some providers reject. The callback wait timeout is 600 seconds. [crates/screenpipe-connect/src/oauth.rs:24-42](), [crates/screenpipe-connect/src/oauth.rs:61-71]()

The Tauri `oauth_connect` command looks up an integration by its `IntegrationDef.id`, obtains its `oauth_config()`, and validates any requested scope variant against the integration’s declared variants. If no variant is selected, the command uses the OAuth configuration’s default authorization parameters. For the default localhost callback, it checks that the effective API port is 3030 and returns an error if it is configured differently. [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs:109-144](), [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs:146-163]()

The OAuth module documents the callback coordination: `oauth_connect` registers a oneshot sender in `PENDING_OAUTH` under a random state UUID; the system browser opens the provider authorization URL; the API server receives the provider redirect and delivers a typed callback result to the waiting command. The exchange uses a server-side proxy so provider client secrets are not embedded in the application binary. [crates/screenpipe-connect/src/oauth.rs:32-42](), [crates/screenpipe-connect/src/oauth.rs:96-110](), [crates/screenpipe-connect/src/oauth.rs:116-133]()

### OAuth sequence

The sequence below summarizes the documented fixed-callback flow and the visible Tauri command checks. [crates/screenpipe-connect/src/oauth.rs:24-42](), [crates/screenpipe-connect/src/oauth.rs:61-71](), [crates/screenpipe-connect/src/oauth.rs:96-110](), [crates/screenpipe-connect/src/oauth.rs:116-133](), [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs:109-163]()

```mermaid
sequenceDiagram
    participant UI as "Connections UI"
    participant Tauri as "oauth_connect"
    participant Pending as "PENDING_OAUTH"
    participant Browser as "System browser"
    participant Provider as "OAuth provider"
    participant API as "Screenpipe callback route"
    participant Exchange as "screenpi.pe OAuth exchange"
    participant Store as "SecretStore"

    UI->>Tauri: "integration_id, instance, variant"
    Tauri->>Tauri: "Resolve Integration and OAuthConfig"
    Tauri->>Tauri: "Validate scope variant and callback port"
    Tauri->>Pending: "Register state and oneshot sender"
    Tauri->>Browser: "Open provider authorization URL"
    Browser->>Provider: "User authorizes"
    Provider->>API: "Redirect with code and state"
    API->>Pending: "Resolve state and deliver OAuthCallbackResult"
    Pending-->>Tauri: "Return authorization code"
    Tauri->>Exchange: "Exchange code without shipping client secret"
    Exchange-->>Tauri: "Return tokens"
    Tauri->>Store: "Persist tokens when SecretStore is available"
```

**Sources:** [crates/screenpipe-connect/src/oauth.rs:24-42](), [crates/screenpipe-connect/src/oauth.rs:61-71](), [crates/screenpipe-connect/src/oauth.rs:96-133](), [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs:109-163]()

## Provider cards and integration groups

### Provider card surface

The Settings section imports dedicated cards and panels for Apple Calendar, Google Calendar, IMAP, Composio, Google Docs, ICS Calendar, remote agents, browser URL capture, user browser, voice memos, custom MCP, skills, Pi extensions, WhatsApp, AI tools, and Grok Bot. The supplied excerpt establishes these components as part of the connection UI surface; it does not show their internal interaction details. [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:81-84]()

The frontend category map groups provider IDs into display categories. Examples include Google Calendar and ICS Calendar under Calendar; Slack, Discord, Telegram, WhatsApp, and Teams under Communication; and GitHub, Sentry, Vercel, Supabase, and PostHog under Developer. [apps/screenpipe-app-tauri/lib/constants/connections.ts:59-79](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:125-144]()

**Sources:** [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:81-84](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:59-79](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:125-144]()

### Composio and MCP-related connections

`connections-section.tsx` imports `ComposioCard`, `COMPOSIO_TOOLKITS`, and `ComposioStatusMap`, as well as `CustomMcpCard`. This confirms that Composio and custom MCP configuration appear in the Connections UI. The supplied source excerpts do not show the card implementations or establish the exact authentication, polling, server-installation, or tool invocation flow, so those details are not asserted here. [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62]()

The same UI module imports shared MCP configuration and AI-tool helpers, including `buildMcpConfig`, `buildCodexMcpToml`, `connectAiTool`, `disconnectAiTool`, and `detectAiTools`, and then imports `AiToolsCard`. These identifiers indicate a separate AI-tool connection surface alongside the provider cards. [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:65-81]()

**Sources:** [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:49-62](), [apps/screenpipe-app-tauri/components/settings/connections-section.tsx:65-81]()

## WhatsApp

The engine’s `ConnectionsState` contains a shared `WhatsAppGateway` handle. The CLI connection command treats WhatsApp as a special connection: it checks for `whatsapp-session/creds.json` and probes `http://localhost:3035/status` with a two-second timeout. It reports the gateway as connected only when a session exists and the status request succeeds. [crates/screenpipe-engine/src/connections_api.rs:30-43](), [crates/screenpipe-engine/src/cli/connection.rs:46-65]()

When reachable, the CLI’s description advertises the local gateway’s `/contacts`, `/chats`, `/messages`, `/send`, and `/status` endpoints. If a session exists but the gateway is unreachable, it reports that the saved session is not currently served; without a session, it directs the user to pair WhatsApp from the desktop Connections page. [crates/screenpipe-engine/src/cli/connection.rs:46-65]()

The CLI merges WhatsApp with the connection-manager entries and browser entries when constructing its connection list, then sorts connected entries before disconnected entries. [crates/screenpipe-engine/src/cli/connection.rs:67-100]()

**Sources:** [crates/screenpipe-engine/src/connections_api.rs:30-43](), [crates/screenpipe-engine/src/cli/connection.rs:46-65](), [crates/screenpipe-engine/src/cli/connection.rs:67-100]()

## Code entity reference

| Entity | Role |
|---|---|
| `CONNECTION_CATEGORY_BY_ID` | Maps connection tile IDs to frontend display categories. [apps/screenpipe-app-tauri/lib/constants/connections.ts:5-20]() |
| `ConnectionSuggestionTile` | Frontend connection tile shape, including ID, name, connection state, and optional category or description. [apps/screenpipe-app-tauri/lib/constants/connections.ts:146-154]() |
| `IntegrationDef` | Static metadata for a backend integration. [crates/screenpipe-connect/src/connections/mod.rs:102-119]() |
| `Integration` | Shared asynchronous provider trait; the supplied excerpt shows its metadata accessor. [crates/screenpipe-connect/src/connections/mod.rs:205-209]() |
| `ProxyConfig` | Describes API base URL, auth injection strategy, and extra headers. [crates/screenpipe-connect/src/connections/mod.rs:125-135]() |
| `WebhookProxyConfig` | Send-only proxy configuration keyed by a credential that identifies the secret target URL. [crates/screenpipe-connect/src/connections/mod.rs:138-143]() |
| `OAuthConfig` | Describes provider authorization URL, public client ID, extra auth parameters, and optional redirect override. [crates/screenpipe-connect/src/oauth.rs:116-133]() |
| `PENDING_OAUTH` | Shared pending OAuth callback map keyed by state. [crates/screenpipe-connect/src/oauth.rs:96-110]() |
| `oauth_connect` | Tauri command that resolves an integration and begins its OAuth flow. [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs:109-144]() |
| `ConnectionsState` | Engine connection state holding manager, WhatsApp gateway, optional SecretStore, browser state, and auth key. [crates/screenpipe-engine/src/connections_api.rs:30-43]() |
| `BrowserPairingState` | State type for browser pairing requests, including an in-memory pending-request map. [crates/screenpipe-engine/src/connections_api.rs:45-69]() |

**Sources:** [apps/screenpipe-app-tauri/lib/constants/connections.ts:5-20](), [apps/screenpipe-app-tauri/lib/constants/connections.ts:146-154](), [crates/screenpipe-connect/src/connections/mod.rs:102-119](), [crates/screenpipe-connect/src/connections/mod.rs:125-169](), [crates/screenpipe-connect/src/connections/mod.rs:205-209](), [crates/screenpipe-connect/src/oauth.rs:96-133](), [apps/screenpipe-app-tauri/src-tauri/src/oauth.rs:109-144](), [crates/screenpipe-engine/src/connections_api.rs:30-69]()

---

# Page: Meetings & Activity Intelligence

# Meetings & Activity Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/meeting-reliability/after.png](.github/pr-assets/meeting-reliability/after.png)
- [.github/pr-assets/meeting-reliability/audio-preview.png](.github/pr-assets/meeting-reliability/audio-preview.png)
- [.github/pr-assets/meeting-reliability/before.png](.github/pr-assets/meeting-reliability/before.png)
- [.github/scripts/macos/wrap-binary-as-app-bundle.sh](.github/scripts/macos/wrap-binary-as-app-bundle.sh)
- [.github/workflows/macos-intel-launch-smoke.yml](.github/workflows/macos-intel-launch-smoke.yml)
- [apps/screenpipe-app-tauri/components/connected-share-app-icon.tsx](apps/screenpipe-app-tauri/components/connected-share-app-icon.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/attendees-pill.tsx](apps/screenpipe-app-tauri/components/meeting-notes/attendees-pill.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/coming-up.test.tsx](apps/screenpipe-app-tauri/components/meeting-notes/coming-up.test.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/coming-up.tsx](apps/screenpipe-app-tauri/components/meeting-notes/coming-up.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/copy-meeting.test.ts](apps/screenpipe-app-tauri/components/meeting-notes/copy-meeting.test.ts)
- [apps/screenpipe-app-tauri/components/meeting-notes/copy-meeting.ts](apps/screenpipe-app-tauri/components/meeting-notes/copy-meeting.ts)
- [apps/screenpipe-app-tauri/components/meeting-notes/index.test.tsx](apps/screenpipe-app-tauri/components/meeting-notes/index.test.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx](apps/screenpipe-app-tauri/components/meeting-notes/index.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/list-view-recording.test.tsx](apps/screenpipe-app-tauri/components/meeting-notes/list-view-recording.test.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/list-view.tsx](apps/screenpipe-app-tauri/components/meeting-notes/list-view.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-run.test.ts](apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-run.test.ts)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-run.ts](apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-run.ts)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-stream.test.ts](apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-stream.test.ts)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-stream.ts](apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-stream.ts)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.test.tsx](apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.test.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.tsx](apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/note-view.tsx](apps/screenpipe-app-tauri/components/meeting-notes/note-view.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/past-meetings.test.tsx](apps/screenpipe-app-tauri/components/meeting-notes/past-meetings.test.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/past-meetings.tsx](apps/screenpipe-app-tauri/components/meeting-notes/past-meetings.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/transcript-open-state.ts](apps/screenpipe-app-tauri/components/meeting-notes/transcript-open-state.ts)
- [apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel-alignment.test.tsx](apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel-alignment.test.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel-performance.test.tsx](apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel-performance.test.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel.tsx](apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/notifications-settings.reminders.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/notifications-settings.reminders.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/ics-calendar-card.tsx](apps/screenpipe-app-tauri/components/settings/ics-calendar-card.tsx)
- [apps/screenpipe-app-tauri/components/settings/speakers-section.tsx](apps/screenpipe-app-tauri/components/settings/speakers-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/usage-section.tsx](apps/screenpipe-app-tauri/components/settings/usage-section.tsx)
- [apps/screenpipe-app-tauri/lib/events/types.ts](apps/screenpipe-app-tauri/lib/events/types.ts)
- [apps/screenpipe-app-tauri/lib/utils/calendar.test.ts](apps/screenpipe-app-tauri/lib/utils/calendar.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/calendar.ts](apps/screenpipe-app-tauri/lib/utils/calendar.ts)
- [apps/screenpipe-app-tauri/lib/utils/meeting-context.test.ts](apps/screenpipe-app-tauri/lib/utils/meeting-context.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts](apps/screenpipe-app-tauri/lib/utils/meeting-context.ts)
- [apps/screenpipe-app-tauri/lib/utils/meeting-format.test.ts](apps/screenpipe-app-tauri/lib/utils/meeting-format.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/meeting-format.ts](apps/screenpipe-app-tauri/lib/utils/meeting-format.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/calendar.rs](apps/screenpipe-app-tauri/src-tauri/src/calendar.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/calendar/reminders.rs](apps/screenpipe-app-tauri/src-tauri/src/calendar/reminders.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/calendar/reminders/tests.rs](apps/screenpipe-app-tauri/src-tauri/src/calendar/reminders/tests.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/calendar/snapshots.rs](apps/screenpipe-app-tauri/src-tauri/src/calendar/snapshots.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/google_calendar.rs](apps/screenpipe-app-tauri/src-tauri/src/google_calendar.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/ics_calendar.rs](apps/screenpipe-app-tauri/src-tauri/src/ics_calendar.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/meeting_live_notes.rs](apps/screenpipe-app-tauri/src-tauri/src/meeting_live_notes.rs)
- [crates/screenpipe-audio/examples/wer_battle_test.rs](crates/screenpipe-audio/examples/wer_battle_test.rs)
- [crates/screenpipe-audio/scripts/gen_wer_corpus.sh](crates/screenpipe-audio/scripts/gen_wer_corpus.sh)
- [crates/screenpipe-audio/src/meeting_detector.rs](crates/screenpipe-audio/src/meeting_detector.rs)
- [crates/screenpipe-audio/src/meeting_processes.rs](crates/screenpipe-audio/src/meeting_processes.rs)
- [crates/screenpipe-audio/src/meeting_streaming/config.rs](crates/screenpipe-audio/src/meeting_streaming/config.rs)
- [crates/screenpipe-audio/src/meeting_streaming/controller.rs](crates/screenpipe-audio/src/meeting_streaming/controller.rs)
- [crates/screenpipe-audio/src/meeting_streaming/deepgram_live.rs](crates/screenpipe-audio/src/meeting_streaming/deepgram_live.rs)
- [crates/screenpipe-audio/src/meeting_streaming/events.rs](crates/screenpipe-audio/src/meeting_streaming/events.rs)
- [crates/screenpipe-audio/src/meeting_streaming/selected_engine.rs](crates/screenpipe-audio/src/meeting_streaming/selected_engine.rs)
- [crates/screenpipe-audio/src/transcription/deepgram/mod.rs](crates/screenpipe-audio/src/transcription/deepgram/mod.rs)
- [crates/screenpipe-connect/src/calendar.rs](crates/screenpipe-connect/src/calendar.rs)
- [crates/screenpipe-connect/src/ics_calendar.rs](crates/screenpipe-connect/src/ics_calendar.rs)
- [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md](crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md)
- [crates/screenpipe-core/src/pipes/builtin_migrations.rs](crates/screenpipe-core/src/pipes/builtin_migrations.rs)
- [crates/screenpipe-engine/src/meeting_summary/extract.rs](crates/screenpipe-engine/src/meeting_summary/extract.rs)
- [crates/screenpipe-engine/src/meeting_summary/finalizer.rs](crates/screenpipe-engine/src/meeting_summary/finalizer.rs)
- [crates/screenpipe-engine/src/meeting_summary/notes.rs](crates/screenpipe-engine/src/meeting_summary/notes.rs)
- [crates/screenpipe-engine/src/meeting_watcher/audio_process/events.rs](crates/screenpipe-engine/src/meeting_watcher/audio_process/events.rs)
- [crates/screenpipe-engine/src/meeting_watcher/audio_process/lifecycle.rs](crates/screenpipe-engine/src/meeting_watcher/audio_process/lifecycle.rs)
- [crates/screenpipe-engine/src/meeting_watcher/audio_process/macos.rs](crates/screenpipe-engine/src/meeting_watcher/audio_process/macos.rs)
- [crates/screenpipe-engine/src/meeting_watcher/audio_process/mod.rs](crates/screenpipe-engine/src/meeting_watcher/audio_process/mod.rs)
- [crates/screenpipe-engine/src/meeting_watcher/audio_process/model.rs](crates/screenpipe-engine/src/meeting_watcher/audio_process/model.rs)
- [crates/screenpipe-engine/src/meeting_watcher/audio_process/resolve.rs](crates/screenpipe-engine/src/meeting_watcher/audio_process/resolve.rs)
- [crates/screenpipe-engine/src/meeting_watcher/audio_process/state.rs](crates/screenpipe-engine/src/meeting_watcher/audio_process/state.rs)
- [crates/screenpipe-engine/src/meeting_watcher/audio_process/suppress.rs](crates/screenpipe-engine/src/meeting_watcher/audio_process/suppress.rs)
- [crates/screenpipe-engine/src/meeting_watcher/audio_process/tests.rs](crates/screenpipe-engine/src/meeting_watcher/audio_process/tests.rs)
- [crates/screenpipe-engine/src/meeting_watcher/mod.rs](crates/screenpipe-engine/src/meeting_watcher/mod.rs)
- [crates/screenpipe-engine/src/meeting_watcher/shared/calendar.rs](crates/screenpipe-engine/src/meeting_watcher/shared/calendar.rs)
- [crates/screenpipe-engine/src/meeting_watcher/shared/ignore.rs](crates/screenpipe-engine/src/meeting_watcher/shared/ignore.rs)
- [crates/screenpipe-engine/src/meeting_watcher/shared/mod.rs](crates/screenpipe-engine/src/meeting_watcher/shared/mod.rs)
- [crates/screenpipe-engine/src/meeting_watcher/shared/profiles.rs](crates/screenpipe-engine/src/meeting_watcher/shared/profiles.rs)
- [crates/screenpipe-engine/src/meeting_watcher/shared/signal_match.rs](crates/screenpipe-engine/src/meeting_watcher/shared/signal_match.rs)
- [crates/screenpipe-engine/src/meeting_watcher/shared/telemetry.rs](crates/screenpipe-engine/src/meeting_watcher/shared/telemetry.rs)
- [crates/screenpipe-engine/src/meeting_watcher/ui_scan/lifecycle.rs](crates/screenpipe-engine/src/meeting_watcher/ui_scan/lifecycle.rs)
- [crates/screenpipe-engine/src/meeting_watcher/ui_scan/macos.rs](crates/screenpipe-engine/src/meeting_watcher/ui_scan/macos.rs)
- [crates/screenpipe-engine/src/meeting_watcher/ui_scan/mod.rs](crates/screenpipe-engine/src/meeting_watcher/ui_scan/mod.rs)
- [crates/screenpipe-engine/src/meeting_watcher/ui_scan/tests.rs](crates/screenpipe-engine/src/meeting_watcher/ui_scan/tests.rs)
- [crates/screenpipe-engine/src/meeting_watcher/ui_scan/windows.rs](crates/screenpipe-engine/src/meeting_watcher/ui_scan/windows.rs)
- [crates/screenpipe-engine/src/piggyback_telemetry.rs](crates/screenpipe-engine/src/piggyback_telemetry.rs)
- [crates/screenpipe-engine/tests/fixtures/slack-missing-browser-diagnostic.txt](crates/screenpipe-engine/tests/fixtures/slack-missing-browser-diagnostic.txt)
- [crates/screenpipe-screen/src/browser_utils/macos.rs](crates/screenpipe-screen/src/browser_utils/macos.rs)
- [crates/screenpipe-screen/src/browser_utils/mod.rs](crates/screenpipe-screen/src/browser_utils/mod.rs)
- [docs/pr-assets/ai-transcript-titles/README.md](docs/pr-assets/ai-transcript-titles/README.md)
- [scripts/tcc-grant/README.md](scripts/tcc-grant/README.md)
- [scripts/tcc-grant/tcc-grant.sh](scripts/tcc-grant/tcc-grant.sh)

</details>



## Purpose and scope

Meetings & Activity Intelligence connects meeting detection and live transcription with a meeting-notes workspace, calendar context, speaker tools, and activity summaries. The page follows the paths from the Rust meeting watcher and streaming coordinator to the Tauri UI and the bundled meeting-summary pipe. [crates/screenpipe-engine/src/meeting_watcher/mod.rs:1-1](), [crates/screenpipe-audio/src/meeting_streaming/controller.rs:108-145](), [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:49-79](), [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md:1-16]()

Sources: [crates/screenpipe-engine/src/meeting_watcher/mod.rs:1-1](), [crates/screenpipe-audio/src/meeting_streaming/controller.rs:108-145](), [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:49-79](), [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md:1-16]()

## Meeting Detection Engine

The detection logic resides in `screenpipe-engine::meeting_watcher`; `screenpipe-audio::MeetingDetector` is a lightweight state holder that exposes meeting state and audio activity to the audio pipeline. It tracks audio activity timestamps and publishes the active meeting’s optional process identity. [crates/screenpipe-audio/src/meeting_detector.rs:5-12](), [crates/screenpipe-audio/src/meeting_detector.rs:32-58](), [crates/screenpipe-audio/src/meeting_detector.rs:61-94]()

### Architecture and Signal Philosophy

`MeetingDetector` is not itself the detector: the watcher sets its meeting override. Its `is_in_meeting()` and `is_in_audio_session()` methods expose that flag, while notifications allow the detection loop and capture ownership to react to changes. [crates/screenpipe-audio/src/meeting_detector.rs:5-12](), [crates/screenpipe-audio/src/meeting_detector.rs:83-90](), [crates/screenpipe-audio/src/meeting_detector.rs:115-152]()

`ActiveMeeting` carries an optional process ID and bundle ID, plus a `manual` flag. Missing process identity is a valid state: detected meetings can use a stable capture path, while manual meetings derive tap targets from live microphone-holder enumeration. [crates/screenpipe-audio/src/meeting_detector.rs:32-58]()

### Candidate Resolution

The audio-process watcher resolves meeting candidates from observed audio-input processes and platform detection profiles. The provided tests document native-platform matches for process identities such as Zoom, Teams, Slack, and Webex across macOS bundle IDs and Windows executable names. [crates/screenpipe-engine/src/meeting_watcher/audio_process/tests.rs:14-51](), [crates/screenpipe-engine/src/meeting_watcher/audio_process/tests.rs:104-140]()

The detector’s state is deliberately separate from candidate resolution: `MeetingDetector` documents that the v2 UI-scanning system owns detection logic, while the audio-process watcher has its own process-resolution and lifecycle implementation. [crates/screenpipe-audio/src/meeting_detector.rs:61-68](), [crates/screenpipe-engine/src/meeting_watcher/audio_process/tests.rs:4-12]()

### Detection Flow

**Diagram: Meeting watcher concepts mapped to code entities**

```mermaid
flowchart LR
    audio["Audio activity and process observations"] --> watcher["screenpipe-engine::meeting_watcher"]
    watcher --> resolve["audio_process candidate resolution"]
    resolve --> active["ActiveMeeting"]
    watcher --> detector["MeetingDetector::set_v2_in_meeting"]
    active --> detector
    detector --> state["MeetingDetector::is_in_meeting"]
    detector --> notify["MeetingDetector::meeting_state_changed"]
```

Sources: [crates/screenpipe-audio/src/meeting_detector.rs:32-58](), [crates/screenpipe-audio/src/meeting_detector.rs:61-94](), [crates/screenpipe-audio/src/meeting_detector.rs:115-152](), [crates/screenpipe-engine/src/meeting_watcher/audio_process/tests.rs:4-12]()

## Meeting Notes & Calendar Integration

The meeting-notes UI is hosted by `MeetingNotesSection`, which loads meeting records from the local `/meetings` API, provides search and pagination, and passes meeting state and controls to its list and note views. [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:49-79](), [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:142-178]()

### Meeting Notes UI

`MeetingWorkspaceTabs` exposes Notes, Transcript, and Summary views. The workspace keeps these as three accessible tabs; the summary tab can show working or attention state. [apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.tsx:23-23](), [apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.tsx:49-73](), [apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.tsx:86-145]()

`NoteView` composes the meeting workspace with transcript, replay, sharing, and calendar-related components. It imports `MeetingNoteSaveQueue` for note-draft persistence and `fetchMeetingContext` and `fetchMeetingAudio` for meeting context and audio data. [apps/screenpipe-app-tauri/components/meeting-notes/note-view.tsx:91-110](), [apps/screenpipe-app-tauri/components/meeting-notes/note-view.tsx:123-141]()

`TranscriptPanel` accepts a meeting record, live-state flag, and refresh key. It defines live transcript delta/final event shapes and speaker blocks that preserve audio chunk references for playback and speaker assignment. [apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel.tsx:43-54](), [apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel.tsx:91-168]()

### Calendar & Enrichment

`MeetingNotesSection` loads upcoming calendar events and tracks connected calendar sources; the calendar refresh interval is 60 seconds. The calendar utilities it imports include `findOverlappingEvent`, `calendarBindingKey`, and `fetchUpcomingCalendarEvents`. [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:29-37](), [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:49-50](), [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:116-120]()

`NoteView` imports `findOverlappingEvent` and `calendarEventMeetingLink`, and renders `CalendarNudge`. These provide the UI with calendar matching and meeting-link helpers; the specific matching and URL-parsing rules are defined in the calendar utility. [apps/screenpipe-app-tauri/components/meeting-notes/note-view.tsx:97-107]()

### Data Flow for Meeting Management

**Diagram: Meeting workspace and code-backed interfaces**

```mermaid
flowchart LR
    section["MeetingNotesSection"] --> fetch["localFetch /meetings"]
    fetch --> records["MeetingRecord[]"]
    records --> view["NoteView"]
    view --> workspace["MeetingWorkspaceTabs"]
    workspace --> editor["NoteEditor"]
    workspace --> transcript["TranscriptPanel"]
    view --> context["meeting-context.ts"]
    view --> calendar["calendar.ts helpers"]
    transcript --> audio["fetchMeetingAudio"]
```

Sources: [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:72-79](), [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:142-178](), [apps/screenpipe-app-tauri/components/meeting-notes/note-view.tsx:91-110](), [apps/screenpipe-app-tauri/components/meeting-notes/note-view.tsx:97-107](), [apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.tsx:23-73](), [apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel.tsx:30-35]()

## Live Streaming & Audio Intelligence

`start_meeting_streaming_loop` coordinates live meeting transcription. It accepts streaming configuration, a `MeetingAudioTap`, a broadcast receiver of meeting audio frames, a database manager, and a transcription-engine handle. When disabled, the coordinator deactivates the tap and clears background suppression. [crates/screenpipe-audio/src/meeting_streaming/controller.rs:108-128]()

### Streaming Lifecycle

The coordinator subscribes to meeting lifecycle, transcript delta/final, streaming-error, and reattach events. The separate `meeting_streaming_reattach` topic supports reconnecting live streaming after a recording restart without replaying the other `meeting_started` behaviors. [crates/screenpipe-audio/src/meeting_streaming/controller.rs:30-35](), [crates/screenpipe-audio/src/meeting_streaming/controller.rs:130-145]()

`ActiveMeetingStream` tracks meeting ID, provider, whether live transcription is enabled, audio-frame and sample counts, recent audio activity, voiced audio, transcript activity, and per-device senders and retry times. The coordinator defines bounded session duration, inactivity and stall thresholds, and persistence/restart retry intervals. [crates/screenpipe-audio/src/meeting_streaming/controller.rs:37-66](), [crates/screenpipe-audio/src/meeting_streaming/controller.rs:68-97]()

The live-coverage window marks background audio chunks near live transcripts as already transcribed, while keeping gaps available to the background reconciler for backfill. [crates/screenpipe-audio/src/meeting_streaming/controller.rs:43-48]()

### Speaker Identification & Grouping

The transcript data model retains provider, device, speaker, and audio-chunk metadata. `SpeakerBlock` in the transcript UI keeps the first audio chunk’s ID and file path so the block can support preview and speaker assignment. [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:35-68](), [apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel.tsx:149-168]()

`sourceQualifiedSpeakerName` qualifies generic provider labels by audio direction, because provider speaker numbers can restart on each stream. `groupConsecutiveSpeakerTurns` joins adjacent chunks with the same qualified speaker when their gap is under 10 seconds, and skips empty transcript text. [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:132-141](), [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:154-188]()

The settings speaker UI loads audio samples from speaker metadata and constructs authenticated sample-playback URLs using `/speakers/sample/{audioChunkId}`. [apps/screenpipe-app-tauri/components/settings/speakers-section.tsx:52-84](), [apps/screenpipe-app-tauri/components/settings/speakers-section.tsx:144-172]()

Sources: [crates/screenpipe-audio/src/meeting_streaming/controller.rs:30-66](), [crates/screenpipe-audio/src/meeting_streaming/controller.rs:68-97](), [crates/screenpipe-audio/src/meeting_streaming/controller.rs:108-145](), [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:132-188](), [apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel.tsx:149-168](), [apps/screenpipe-app-tauri/components/settings/speakers-section.tsx:144-172]()

## Activity Intelligence & Summarization

Meeting context types represent app usage, window activity, audio segments, audio chunks, and meeting transcript segments. `AppUsage` and `WindowActivity` provide frame counts and time ranges; `MeetingAudioChunk` carries transcript, timestamp, audio and speaker identifiers, device information, and source. [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:10-68]()

### Activity Context Bundling

`buildMeetingSummarizeDisplayLabel` uses a non-generic meeting title when available, otherwise constructs a label from the meeting app and start time. [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:75-119]()

Audio chunks are sorted by timestamp, then live/background source priority, then chunk ID. Grouping them into speaker turns reduces the number of transcript lines supplied as meeting context. [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:121-129](), [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:154-188]()

The `ActivitySummary` interface groups app usage, window activity, and edited-file data. The visible type documentation notes that edited-file capture depends on platform support. [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:201-213]()

### Activity Ledger

The supplied excerpts do not include the activity-ledger implementation, so this page does not make implementation-specific claims about its UI, persistence, or generation commands.

Sources: [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:201-213]()

### Daily/Activity Summaries

The bundled `meeting-summary` pipe is configured to trigger on `meeting_ended`; its description says it summarizes the meeting and saves the result back to the meeting record. [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md:1-16]()

The prompt specifies a meeting-scoped evidence workflow: use the trigger-context meeting ID when available, fetch meeting details and transcript, and query accessibility and parsed data for the meeting’s time range. OCR is fetched only when those sources have no useful rows. [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md:30-44](), [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md:47-81]()

**Diagram: Meeting lifecycle to saved summary, mapped to code entities**

```mermaid
flowchart LR
    ended["meeting_ended"] --> trigger["meeting-summary pipe trigger"]
    trigger --> context[".trigger-context.json meeting ID"]
    context --> api["local HTTP API"]
    api --> detail["GET /meetings/{id}"]
    api --> transcript["GET /meetings/{id}/transcript"]
    api --> screen["GET /search accessibility and parsed"]
    screen --> fallback["GET /search OCR when needed"]
    detail --> prompt["meeting-summary evidence and prompt"]
    transcript --> prompt
    fallback --> prompt
    prompt --> save["summary saved to meeting record"]
```

Sources: [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md:8-16](), [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md:30-44](), [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md:47-81]()

### Implementation Reference

| Feature | Implementation | Key files |
|---|---|---|
| Meeting state | `MeetingDetector`, `ActiveMeeting` | `crates/screenpipe-audio/src/meeting_detector.rs` |
| Meeting watcher | Meeting watcher and audio-process candidate tests | `crates/screenpipe-engine/src/meeting_watcher/`, `crates/screenpipe-engine/src/meeting_watcher/audio_process/tests.rs` |
| Live transcription | `start_meeting_streaming_loop`, `ActiveMeetingStream` | `crates/screenpipe-audio/src/meeting_streaming/controller.rs` |
| Meeting workspace | `MeetingNotesSection`, `MeetingWorkspaceTabs`, `NoteView` | `apps/screenpipe-app-tauri/components/meeting-notes/index.tsx`, `apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.tsx`, `apps/screenpipe-app-tauri/components/meeting-notes/note-view.tsx` |
| Transcript UI | `TranscriptPanel`, `SpeakerBlock` | `apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel.tsx` |
| Calendar context | Calendar helpers and calendar UI integration | `apps/screenpipe-app-tauri/lib/utils/calendar.ts`, `apps/screenpipe-app-tauri/components/meeting-notes/index.tsx` |
| Speaker grouping | `sourceQualifiedSpeakerName`, `groupConsecutiveSpeakerTurns` | `apps/screenpipe-app-tauri/lib/utils/meeting-context.ts` |
| Meeting summary | `meeting-summary` pipe | `crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md` |

Sources: [crates/screenpipe-audio/src/meeting_detector.rs:32-68](), [crates/screenpipe-audio/src/meeting_streaming/controller.rs:68-121](), [apps/screenpipe-app-tauri/components/meeting-notes/index.tsx:72-79](), [apps/screenpipe-app-tauri/components/meeting-notes/meeting-workspace.tsx:23-73](), [apps/screenpipe-app-tauri/components/meeting-notes/transcript-panel.tsx:43-54](), [apps/screenpipe-app-tauri/lib/utils/meeting-context.ts:132-188](), [crates/screenpipe-core/assets/pipes/meeting-summary/pipe.md:1-16]()

---

# Page: Workflows & Live Views

# Workflows & Live Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/__tests__/codeblock-render.test.tsx](apps/screenpipe-app-tauri/components/__tests__/codeblock-render.test.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/file-viewer-html-render.test.tsx](apps/screenpipe-app-tauri/components/__tests__/file-viewer-html-render.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-panel-effects.test.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-panel-effects.test.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-panel-effects.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-panel-effects.ts)
- [apps/screenpipe-app-tauri/components/file-preview-sidebar.tsx](apps/screenpipe-app-tauri/components/file-preview-sidebar.tsx)
- [apps/screenpipe-app-tauri/components/file-viewer-html-frame.tsx](apps/screenpipe-app-tauri/components/file-viewer-html-frame.tsx)
- [apps/screenpipe-app-tauri/components/file-viewer.tsx](apps/screenpipe-app-tauri/components/file-viewer.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/artifact-html-body.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/artifact-html-body.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/brain-overview.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/brain-overview.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/brain-section.filter.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/brain-section.filter.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/live-view-ai-composer.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/live-view-ai-composer.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/live-view-canvas.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/live-view-canvas.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/live-view-card.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/live-view-card.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/artifact-html-body.tsx](apps/screenpipe-app-tauri/components/settings/artifact-html-body.tsx)
- [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx](apps/screenpipe-app-tauri/components/settings/brain-overview.tsx)
- [apps/screenpipe-app-tauri/components/settings/brain-section.tsx](apps/screenpipe-app-tauri/components/settings/brain-section.tsx)
- [apps/screenpipe-app-tauri/components/settings/compact-markdown.tsx](apps/screenpipe-app-tauri/components/settings/compact-markdown.tsx)
- [apps/screenpipe-app-tauri/components/settings/live-view-ai-composer.tsx](apps/screenpipe-app-tauri/components/settings/live-view-ai-composer.tsx)
- [apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx](apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx)
- [apps/screenpipe-app-tauri/components/settings/live-view-card.tsx](apps/screenpipe-app-tauri/components/settings/live-view-card.tsx)
- [apps/screenpipe-app-tauri/components/settings/live-view-line-chart.tsx](apps/screenpipe-app-tauri/components/settings/live-view-line-chart.tsx)
- [apps/screenpipe-app-tauri/components/settings/saf-sop-view.tsx](apps/screenpipe-app-tauri/components/settings/saf-sop-view.tsx)
- [apps/screenpipe-app-tauri/components/workflows/cloud-workflows.tsx](apps/screenpipe-app-tauri/components/workflows/cloud-workflows.tsx)
- [apps/screenpipe-app-tauri/components/workflows/integrated-workflows.test.tsx](apps/screenpipe-app-tauri/components/workflows/integrated-workflows.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/integrated-workflows.tsx](apps/screenpipe-app-tauri/components/workflows/integrated-workflows.tsx)
- [apps/screenpipe-app-tauri/components/workflows/step-evidence.test.tsx](apps/screenpipe-app-tauri/components/workflows/step-evidence.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-agent-actions.test.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-agent-actions.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-agent-actions.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-agent-actions.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-rich-text-toolbar.test.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-rich-text-toolbar.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-usage.test.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-usage.test.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/brain-overview.spec.ts](apps/screenpipe-app-tauri/e2e/specs/brain-overview.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/brain-section.spec.ts](apps/screenpipe-app-tauri/e2e/specs/brain-section.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/html-artifact-render.spec.ts](apps/screenpipe-app-tauri/e2e/specs/html-artifact-render.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/live-view-pinch-zoom.spec.ts](apps/screenpipe-app-tauri/e2e/specs/live-view-pinch-zoom.spec.ts)
- [apps/screenpipe-app-tauri/lib/live-views/__tests__/canvas-layout-evals.test.ts](apps/screenpipe-app-tauri/lib/live-views/__tests__/canvas-layout-evals.test.ts)
- [apps/screenpipe-app-tauri/lib/live-views/__tests__/generate-live-view-proposal.test.ts](apps/screenpipe-app-tauri/lib/live-views/__tests__/generate-live-view-proposal.test.ts)
- [apps/screenpipe-app-tauri/lib/live-views/__tests__/generate-live-view-with-pi.test.ts](apps/screenpipe-app-tauri/lib/live-views/__tests__/generate-live-view-with-pi.test.ts)
- [apps/screenpipe-app-tauri/lib/live-views/__tests__/source-cadence.test.ts](apps/screenpipe-app-tauri/lib/live-views/__tests__/source-cadence.test.ts)
- [apps/screenpipe-app-tauri/lib/live-views/__tests__/source-status.test.ts](apps/screenpipe-app-tauri/lib/live-views/__tests__/source-status.test.ts)
- [apps/screenpipe-app-tauri/lib/live-views/canvas-layout.ts](apps/screenpipe-app-tauri/lib/live-views/canvas-layout.ts)
- [apps/screenpipe-app-tauri/lib/live-views/generate-live-view-with-pi.ts](apps/screenpipe-app-tauri/lib/live-views/generate-live-view-with-pi.ts)
- [apps/screenpipe-app-tauri/lib/live-views/source-cadence.ts](apps/screenpipe-app-tauri/lib/live-views/source-cadence.ts)
- [apps/screenpipe-app-tauri/lib/live-views/source-status.ts](apps/screenpipe-app-tauri/lib/live-views/source-status.ts)
- [apps/screenpipe-app-tauri/lib/utils/__tests__/html-sandbox.test.ts](apps/screenpipe-app-tauri/lib/utils/__tests__/html-sandbox.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/artifact-display.test.ts](apps/screenpipe-app-tauri/lib/utils/artifact-display.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/artifact-display.ts](apps/screenpipe-app-tauri/lib/utils/artifact-display.ts)
- [apps/screenpipe-app-tauri/lib/utils/html-sandbox.test.ts](apps/screenpipe-app-tauri/lib/utils/html-sandbox.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/html-sandbox.ts](apps/screenpipe-app-tauri/lib/utils/html-sandbox.ts)
- [apps/screenpipe-app-tauri/lib/utils/memory-display.test.ts](apps/screenpipe-app-tauri/lib/utils/memory-display.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/memory-display.ts](apps/screenpipe-app-tauri/lib/utils/memory-display.ts)
- [apps/screenpipe-app-tauri/lib/workflows/guide-web-images.ts](apps/screenpipe-app-tauri/lib/workflows/guide-web-images.ts)
- [apps/screenpipe-app-tauri/lib/workflows/guide.test.tsx](apps/screenpipe-app-tauri/lib/workflows/guide.test.tsx)
- [apps/screenpipe-app-tauri/lib/workflows/guides-adapter.test.ts](apps/screenpipe-app-tauri/lib/workflows/guides-adapter.test.ts)
- [apps/screenpipe-app-tauri/lib/workflows/guides.ts](apps/screenpipe-app-tauri/lib/workflows/guides.ts)
- [apps/screenpipe-app-tauri/lib/workflows/library.test.tsx](apps/screenpipe-app-tauri/lib/workflows/library.test.tsx)
- [apps/screenpipe-app-tauri/lib/workflows/sop-images.test.tsx](apps/screenpipe-app-tauri/lib/workflows/sop-images.test.tsx)
- [apps/screenpipe-app-tauri/lib/workflows/usage.test.ts](apps/screenpipe-app-tauri/lib/workflows/usage.test.ts)
- [apps/screenpipe-app-tauri/lib/workflows/usage.ts](apps/screenpipe-app-tauri/lib/workflows/usage.ts)
- [apps/screenpipe-app-tauri/src-tauri/assets/extensions/save-artifact.ts](apps/screenpipe-app-tauri/src-tauri/assets/extensions/save-artifact.ts)
- [apps/screenpipe-app-tauri/src-tauri/assets/mcp/__tests__/screenpipe-tools.test.ts](apps/screenpipe-app-tauri/src-tauri/assets/mcp/__tests__/screenpipe-tools.test.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/brain_views.rs](apps/screenpipe-app-tauri/src-tauri/src/brain_views.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/viewer.rs](apps/screenpipe-app-tauri/src-tauri/src/viewer.rs)
- [apps/screenpipe-workflows-web/bun.lock](apps/screenpipe-workflows-web/bun.lock)
- [apps/screenpipe-workflows-web/scripts/eval-workflow-editor.cjs](apps/screenpipe-workflows-web/scripts/eval-workflow-editor.cjs)
- [apps/screenpipe-workflows-web/scripts/eval-workflow-rich-text.cjs](apps/screenpipe-workflows-web/scripts/eval-workflow-rich-text.cjs)
- [crates/screenpipe-core/assets/acp/screenpipe-tools.mjs](crates/screenpipe-core/assets/acp/screenpipe-tools.mjs)
- [crates/screenpipe-core/assets/extensions/structured-output.ts](crates/screenpipe-core/assets/extensions/structured-output.ts)
- [crates/screenpipe-core/src/agents/acp/mod.rs](crates/screenpipe-core/src/agents/acp/mod.rs)
- [crates/screenpipe-core/src/agents/acp/runtime.rs](crates/screenpipe-core/src/agents/acp/runtime.rs)
- [crates/screenpipe-engine/schemas/examples/live-view-template.v1.json](crates/screenpipe-engine/schemas/examples/live-view-template.v1.json)
- [crates/screenpipe-engine/schemas/live-view-template.v1.schema.json](crates/screenpipe-engine/schemas/live-view-template.v1.schema.json)
- [crates/screenpipe-engine/src/cli/view.rs](crates/screenpipe-engine/src/cli/view.rs)
- [crates/screenpipe-engine/src/live_views.rs](crates/screenpipe-engine/src/live_views.rs)
- [crates/screenpipe-engine/src/routes/structured_outputs.rs](crates/screenpipe-engine/src/routes/structured_outputs.rs)
- [crates/screenpipe-engine/src/routes/workflow_edits.rs](crates/screenpipe-engine/src/routes/workflow_edits.rs)
- [crates/screenpipe-engine/src/structured_outputs.rs](crates/screenpipe-engine/src/structured_outputs.rs)
- [docs/assets/pr/live-view-range-truth.png](docs/assets/pr/live-view-range-truth.png)
- [docs/pr-assets/sop-share-images/after.png](docs/pr-assets/sop-share-images/after.png)
- [docs/pr-assets/sop-share-images/before.png](docs/pr-assets/sop-share-images/before.png)
- [docs/pr-assets/sop-share-images/share.png](docs/pr-assets/sop-share-images/share.png)
- [docs/pr-assets/sop-share-images/toolbar-icons.png](docs/pr-assets/sop-share-images/toolbar-icons.png)
- [docs/pr-assets/sop-share-images/workflow-selected.png](docs/pr-assets/sop-share-images/workflow-selected.png)
- [docs/pr-evidence/clonewin1116n/pr-body.md](docs/pr-evidence/clonewin1116n/pr-body.md)
- [docs/workflows-usage-telemetry.md](docs/workflows-usage-telemetry.md)
- [packages/workflows-ui/src/fixture-platform.ts](packages/workflows-ui/src/fixture-platform.ts)
- [packages/workflows-ui/src/guide-video-panel.tsx](packages/workflows-ui/src/guide-video-panel.tsx)
- [packages/workflows-ui/src/guide.ts](packages/workflows-ui/src/guide.ts)
- [packages/workflows-ui/src/model.ts](packages/workflows-ui/src/model.ts)
- [packages/workflows-ui/src/platform.ts](packages/workflows-ui/src/platform.ts)
- [packages/workflows-ui/src/procedure-markdown.ts](packages/workflows-ui/src/procedure-markdown.ts)
- [packages/workflows-ui/src/rich-text.module.css](packages/workflows-ui/src/rich-text.module.css)
- [packages/workflows-ui/src/rich-text.tsx](packages/workflows-ui/src/rich-text.tsx)
- [packages/workflows-ui/src/sop-document.tsx](packages/workflows-ui/src/sop-document.tsx)
- [packages/workflows-ui/src/use-navigation-width.ts](packages/workflows-ui/src/use-navigation-width.ts)
- [packages/workflows-ui/src/use-workflow-usage.ts](packages/workflows-ui/src/use-workflow-usage.ts)
- [packages/workflows-ui/src/workflow-collection.module.css](packages/workflows-ui/src/workflow-collection.module.css)
- [packages/workflows-ui/src/workflow-editor.module.css](packages/workflows-ui/src/workflow-editor.module.css)
- [packages/workflows-ui/src/workflow-editor.tsx](packages/workflows-ui/src/workflow-editor.tsx)
- [packages/workflows-ui/src/workflow-edits.ts](packages/workflows-ui/src/workflow-edits.ts)
- [packages/workflows-ui/src/workflow-guide.module.css](packages/workflows-ui/src/workflow-guide.module.css)
- [packages/workflows-ui/src/workflow-guide.tsx](packages/workflows-ui/src/workflow-guide.tsx)
- [packages/workflows-ui/src/workflow-step-evidence.module.css](packages/workflows-ui/src/workflow-step-evidence.module.css)
- [packages/workflows-ui/src/workflow-step-evidence.tsx](packages/workflows-ui/src/workflow-step-evidence.tsx)
- [packages/workflows-ui/src/workflows-app.module.css](packages/workflows-ui/src/workflows-app.module.css)
- [packages/workflows-ui/src/workflows-app.tsx](packages/workflows-ui/src/workflows-app.tsx)

</details>



## Purpose and scope

This page describes two related UI areas: the reusable `workflows-ui` package for browsing and editing workflows, and the desktop app’s Brain overview, which manages AI-generated Live View dashboards. It covers the visible implementation and data flow for the workflow editor and catalog, step evidence, Brain overview, dashboard generation, and canvas editing. [packages/workflows-ui/src/workflows-app.tsx:6-26]() [packages/workflows-ui/src/workflow-editor.tsx:25-47]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:35-55]()

Sources: [packages/workflows-ui/src/workflows-app.tsx:6-26]() [packages/workflows-ui/src/workflow-editor.tsx:25-47]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:35-55]()

## Workflows-UI Package and Editor

The `workflows-ui` package assembles workflow navigation, catalog and filtering, editing, evidence, assistant UI, and run-progress components in `workflows-app.tsx`. [packages/workflows-ui/src/workflows-app.tsx:6-26]() Its `primaryNavigation` defines the `workflows`, `library`, and `profile` views, labeled Home, Library, and Context. [packages/workflows-ui/src/workflows-app.tsx:99-103]()

`WorkflowEditor` is the package’s workflow editing component. It accepts a `WorkflowMap`, a `save` callback that returns a saved `WorkflowMap`, and options controlling related workflows, reading modes, initial drafts, session recovery, and save availability. [packages/workflows-ui/src/workflow-editor.tsx:72-94]() The editor supports editing stages and procedure blocks, reading views, evidence display, variable and history panels, and document export through imported helpers and local editor state. [packages/workflows-ui/src/workflow-editor.tsx:25-47]() [packages/workflows-ui/src/workflow-editor.tsx:105-129]()

The editor keeps stable local keys for stages and blocks while users edit and reorder them. `keyedDraft` adds keys, `payload` removes those editor-only keys before saving, and `rebase` retains draft identities while updating source positions and the expected revision after a save. [packages/workflows-ui/src/workflow-editor.tsx:53-70]() Draft initialization can use `initialDraft` or recover a valid draft from `sessionStorage`; the recovery key is based on the workflow ID or title. [packages/workflows-ui/src/workflow-editor.tsx:95-104]() The editor imports `moveBlock`, `validWorkflowEdit`, and `workflowEdit` from `workflow-edits`; the app also imports `retainNewerWorkflowEdits` and the `WorkflowEdit` type. [packages/workflows-ui/src/workflow-editor.tsx:25-33]() [packages/workflows-ui/src/workflows-app.tsx:13-15]()

| Concern | Code entity | Role |
|---|---|---|
| App composition | `WorkflowsApp` module | Imports and composes editor, library, assistant, evidence, and run-progress UI. [packages/workflows-ui/src/workflows-app.tsx:6-26]() |
| Editor contract | `WorkflowEditorOptions` | Configures editing, reading modes, draft recovery, and save behavior. [packages/workflows-ui/src/workflow-editor.tsx:72-94]() |
| Editor-local identity | `keyedDraft` | Adds local keys to stages and procedure blocks. [packages/workflows-ui/src/workflow-editor.tsx:53-57]() |
| Save payload | `payload` | Removes local keys to form a `WorkflowEdit`. [packages/workflows-ui/src/workflow-editor.tsx:58-60]() |
| Save rebase | `rebase` | Retains local identities while updating revision and source indexes. [packages/workflows-ui/src/workflow-editor.tsx:61-70]() |
| Styling | `workflow-editor.module.css` | Defines editor layout, controls, steps, blocks, and source presentation. [packages/workflows-ui/src/workflow-editor.module.css:3-19]() [packages/workflows-ui/src/workflow-editor.module.css:40-93]() |

### Workflow editor data flow

The editor converts a saved workflow to a draft with `workflowEdit`, then adds local keys for editing. It sends a key-free `WorkflowEdit` to the caller’s `save` callback; the callback returns the saved workflow, which can be used to rebase the remaining draft against its updated revision. [packages/workflows-ui/src/workflow-editor.tsx:25-33]() [packages/workflows-ui/src/workflow-editor.tsx:53-70]() The diagram shows these explicit transformations and callback boundary; it does not specify the platform’s persistence implementation.

**Diagram: Workflow editor draft and save flow**

```mermaid
flowchart LR
    saved["WorkflowMap"] --> edit["workflowEdit(workflow)"]
    edit --> keyed["keyedDraft"]
    keyed --> local["EditorDraft"]
    local --> payload["payload"]
    payload --> draft["WorkflowEdit"]
    draft --> callback["save(draft)"]
    callback --> savedAgain["Saved WorkflowMap"]
    savedAgain --> rebase["rebase"]
    rebase --> local
```

Sources: [packages/workflows-ui/src/workflow-editor.tsx:25-33]() [packages/workflows-ui/src/workflow-editor.tsx:53-70]() [packages/workflows-ui/src/workflow-editor.tsx:87-94]()

## Workflow Catalog and Editing Routes

`workflows-app.tsx` imports `WorkflowLibrary`, catalog helpers, filters, and workflow model types. [packages/workflows-ui/src/workflows-app.tsx:13-15]() [packages/workflows-ui/src/workflows-app.tsx:67-88]() The primary navigation associates `workflows`, `library`, and `profile` with Home, Library, and Context. [packages/workflows-ui/src/workflows-app.tsx:99-103]() `appViewFromLocation` reads `view` or `section` from the current URL query string, accepts a recognized primary view, and otherwise defaults to `workflows`. [packages/workflows-ui/src/workflows-app.tsx:156-161]()

The catalog-related imports include `defaultWorkflowFilters`, `filterWorkflows`, `mergeWorkflowCatalog`, and `sanitizeWorkflowAnalysis`; `WorkflowLibrary` is imported as a UI component. [packages/workflows-ui/src/workflows-app.tsx:13-15]() [packages/workflows-ui/src/workflows-app.tsx:67-75]() Analysis jobs are handled by `completedJobResult`: it checks an initial job, returns a completed result when available, throws for failed or incomplete jobs, and otherwise polls `platform.getAnalysisJob` at two-second intervals for up to 90 attempts. [packages/workflows-ui/src/workflows-app.tsx:123-136]()

The app also imports `WorkflowEditor`, `retainNewerWorkflowEdits`, and workflow platform types. [packages/workflows-ui/src/workflows-app.tsx:13-15]() [packages/workflows-ui/src/workflows-app.tsx:87-88]() The editor itself receives a `save` callback; the provided code establishes that interface but does not show the concrete platform persistence route or the app’s save callback implementation. [packages/workflows-ui/src/workflow-editor.tsx:87-94]()

**Diagram: Navigation and catalog code entities**

```mermaid
flowchart TD
    location["window.location.search"] --> parser["appViewFromLocation"]
    parser --> nav["primaryNavigation"]
    nav --> home["workflows"]
    nav --> library["library"]
    nav --> profile["profile"]
    library --> component["WorkflowLibrary"]
    component --> filters["filterWorkflows"]
    component --> catalog["mergeWorkflowCatalog"]
    component --> analysis["sanitizeWorkflowAnalysis"]
    job["WorkflowAnalysisJob"] --> poll["completedJobResult"]
    poll --> platform["WorkflowsPlatform.getAnalysisJob"]
```

Sources: [packages/workflows-ui/src/workflows-app.tsx:13-15]() [packages/workflows-ui/src/workflows-app.tsx:67-88]() [packages/workflows-ui/src/workflows-app.tsx:99-103]() [packages/workflows-ui/src/workflows-app.tsx:123-136]() [packages/workflows-ui/src/workflows-app.tsx:156-161]()

## Step Evidence and Source Screenshots

The workflow app imports `WorkflowStepEvidence` and `serializeWorkflowData`, making evidence presentation and workflow screenshot serialization part of the package’s app composition. [packages/workflows-ui/src/workflows-app.tsx:6-12]() The supplied code does not include the implementation of `WorkflowStepEvidence` or `serializeWorkflowData`; therefore, details such as evidence fields, screenshot enlargement, recording playback, or screenshot retrieval behavior cannot be established from the shown lines.

The editor imports `WorkflowStage` and accepts an optional `renderSource` callback. That callback receives a stage and an optional image-layout change handler, providing an extension point for rendering stage-associated source material. [packages/workflows-ui/src/workflow-editor.tsx:25-25]() [packages/workflows-ui/src/workflow-editor.tsx:87-94]() The editor stylesheet includes source-related presentation rules, but these styles alone do not establish the source data’s origin or contents. [packages/workflows-ui/src/workflow-editor.module.css:88-93]()

**Diagram: Evidence and source-rendering boundary**

```mermaid
flowchart LR
    app["workflows-app.tsx"] --> evidence["WorkflowStepEvidence"]
    app --> serialize["serializeWorkflowData"]
    editor["WorkflowEditor"] --> callback["renderSource(stage, onImageLayoutChange)"]
    callback --> source["Stage-associated source rendering"]
```

Sources: [packages/workflows-ui/src/workflows-app.tsx:6-12]() [packages/workflows-ui/src/workflow-editor.tsx:25-25]() [packages/workflows-ui/src/workflow-editor.tsx:87-94]() [packages/workflows-ui/src/workflow-editor.module.css:88-93]()

## Brain Overview

`BrainOverview` is the desktop UI component for the Brain overview. It imports Live View dashboard UI, including `LiveViewAiComposer`, `LiveViewCard`, the dashboard creation dialog and switcher, `LiveViewLayoutEditor`, `LiveViewCanvas`, and the template gallery. [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:35-55]() It also imports hooks for pipes, settings, health, and platform state, plus Tauri commands and helpers for generation, onboarding, canvas layout, source status, and refresh. [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:66-71]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:85-128]()

The component’s Brain-view types are aliases for Tauri’s `BrainViewComponent`, `BrainViewSlot`, and `BrainViewDefinition`. [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:119-128]() The refresh-state type records status, trigger, view ID, time range, pipe names, slot IDs, counts, and an optional blocking reason. [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:166-190]() Supported refresh triggers include manual refresh, onboarding, time-range changes, dashboard saves, template application, duplication, undo, regeneration, and item or AI edits. [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:192-202]()

The component imports Tauri commands for listing, saving, and deleting Brain views, listing and installing template kits, and loading and saving canvas documents. [apps/screenpipe-app-tauri/components/settings/brain-overview.test.tsx:58-68]() The Brain section describes its overview tab as live dashboards built from activity and updated as the user works; its other tabs expose memories and generated artifacts. [apps/screenpipe-app-tauri/components/settings/brain-section.tsx:194-198]()

**Diagram: Brain overview code relationships**

```mermaid
flowchart TD
    section["BrainSection"] --> overview["BrainOverview"]
    overview --> composer["LiveViewAiComposer"]
    overview --> canvas["LiveViewCanvas"]
    overview --> card["LiveViewCard"]
    overview --> gallery["LiveViewTemplateGallery"]
    overview --> pipes["usePipes"]
    overview --> commands["commands"]
    commands --> list["listBrainViews"]
    commands --> save["saveBrainView"]
    commands --> delete["deleteBrainView"]
    commands --> loadCanvas["loadBrainViewCanvas"]
    commands --> saveCanvas["saveBrainViewCanvas"]
    overview --> refresh["DataRefreshState"]
```

Sources: [apps/screenpipe-app-tauri/components/settings/brain-section.tsx:61-71]() [apps/screenpipe-app-tauri/components/settings/brain-section.tsx:194-198]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:35-55]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:66-71]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:119-128]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:166-202]() [apps/screenpipe-app-tauri/components/settings/__tests__/brain-overview.test.tsx:58-68]()

## AI-Generated Live View Dashboards

The `LiveViewAiComposer` accepts a prompt, selected AI preset, generation scope, and generation intent through its `onGenerate` callback. Its `inferLiveViewGenerationIntent` function selects `edit-dashboard` when a current view exists and `new-dashboard` otherwise. [apps/screenpipe-app-tauri/components/settings/live-view-ai-composer.tsx:77-100]() The composer resolves the selected preset from settings, checks hosted usage, disables submission when the prompt is empty, no preset is selected, generation is busy, or hosted usage is exhausted, and invokes `onGenerate` with the trimmed prompt. [apps/screenpipe-app-tauri/components/settings/live-view-ai-composer.tsx:115-149]() [apps/screenpipe-app-tauri/components/settings/live-view-ai-composer.tsx:170-179]()

`generateLiveViewWithPi` defines dashboard and block generation scopes and types for generated dashboards and blocks. A block includes a title, intent, component, width, and optional pipe binding; a generated view includes a title, time range, optional period policy, blocks, and a note. [apps/screenpipe-app-tauri/lib/live-views/generate-live-view-with-pi.ts:91-127]() The generator’s allowed component identifiers include `metric.v1`, `list.v1`, `bar-chart.v1`, `line-chart.v1`, `table.v1`, `timeline.v1`, and `markdown.v1`; supported time ranges are `today`, `24h`, `7d`, and `30d`. [apps/screenpipe-app-tauri/lib/live-views/generate-live-view-with-pi.ts:91-100]() The file also defines the `screenpipe_live_view` and `screenpipe_live_view_propose` tool names and a generation timeout. [apps/screenpipe-app-tauri/lib/live-views/generate-live-view-with-pi.ts:20-27]()

The generated dashboard is displayed through `BrainOverview`’s dynamically imported `LiveViewCanvas`, which uses `@xyflow/react`. [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:148-164]() Canvas node types distinguish `liveViewBlock` nodes from `canvasNote` nodes; the canvas also defines edges and tools for selection, panning, notes, arrows, and drawing. [apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx:82-129]() [apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx:136-146]() Canvas blocks are represented by `BrainViewSlot` data, including time range and source status in the node data type. [apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx:98-119]()

**Diagram: Natural-language prompt to Live View code entities**

```mermaid
flowchart LR
    prompt["User prompt"] --> composer["LiveViewAiComposer"]
    composer --> intent["inferLiveViewGenerationIntent"]
    composer --> handler["BrainOverview generation handler"]
    handler --> generator["generateLiveViewWithPi"]
    generator --> tools["screenpipe_live_view / screenpipe_live_view_propose"]
    generator --> generated["GeneratedLiveView"]
    generated --> blocks["GeneratedLiveViewBlock"]
    blocks --> component["BrainViewComponent"]
    component --> slot["BrainViewSlot"]
    slot --> canvas["LiveViewCanvas"]
    canvas --> flow["ReactFlow nodes and edges"]
```

Sources: [apps/screenpipe-app-tauri/components/settings/live-view-ai-composer.tsx:77-100]() [apps/screenpipe-app-tauri/components/settings/live-view-ai-composer.tsx:170-179]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:91-96]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:148-164]() [apps/screenpipe-app-tauri/lib/live-views/generate-live-view-with-pi.ts:20-27]() [apps/screenpipe-app-tauri/lib/live-views/generate-live-view-with-pi.ts:91-127]() [apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx:82-129]()

The `LiveViewCanvas` component’s node data includes callbacks for feedback, regeneration, AI editing, item actions, and item handoff. [apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx:98-119]() Canvas layout helpers include IDs, bounds, grid snapping, zoom clamping, and block-layout creation. [apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx:57-67]() `BrainOverview` imports canvas reconciliation and save-request helpers, while the test mocks `loadBrainViewCanvas` and `saveBrainViewCanvas`; together these identify the frontend layout and persistence boundary, without exposing the backend implementation here. [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:85-88]() [apps/screenpipe-app-tauri/components/settings/__tests__/brain-overview.test.tsx:63-67]()

**Diagram: Live View canvas editing and persistence boundary**

```mermaid
flowchart TD
    definition["BrainViewDefinition / BrainViewSlot"] --> overview["BrainOverview"]
    overview --> canvas["LiveViewCanvas"]
    canvas --> block["liveViewBlock node"]
    canvas --> note["canvasNote node"]
    canvas --> edge["CanvasFlowEdge"]
    canvas --> layout["canvas-layout helpers"]
    layout --> reconcile["reconcileCanvasDocument"]
    reconcile --> saveRequest["toSaveCanvasRequest"]
    saveRequest --> command["saveBrainViewCanvas"]
    command --> document["BrainViewCanvasDocument"]
    document --> load["loadBrainViewCanvas"]
    load --> canvas
```

Sources: [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:85-88]() [apps/screenpipe-app-tauri/components/settings/brain-overview.tsx:119-128]() [apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx:57-75]() [apps/screenpipe-app-tauri/components/settings/live-view-canvas.tsx:82-129]() [apps/screenpipe-app-tauri/components/settings/__tests__/brain-overview.test.tsx:63-67]()

---

# Page: CLI & API

# CLI & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/screenpipe-a11y/examples/linux_debug.rs](crates/screenpipe-a11y/examples/linux_debug.rs)
- [crates/screenpipe-a11y/examples/linux_deep.rs](crates/screenpipe-a11y/examples/linux_deep.rs)
- [crates/screenpipe-audio-eval/src/bin/screenpipe_fixtures.rs](crates/screenpipe-audio-eval/src/bin/screenpipe_fixtures.rs)
- [crates/screenpipe-engine/src/analytics.rs](crates/screenpipe-engine/src/analytics.rs)
- [crates/screenpipe-engine/src/calendar_speaker_id.rs](crates/screenpipe-engine/src/calendar_speaker_id.rs)
- [crates/screenpipe-engine/src/cli/browser.rs](crates/screenpipe-engine/src/cli/browser.rs)
- [crates/screenpipe-engine/src/cli/install.rs](crates/screenpipe-engine/src/cli/install.rs)
- [crates/screenpipe-engine/src/cli/login.rs](crates/screenpipe-engine/src/cli/login.rs)
- [crates/screenpipe-engine/src/cli/pipe.rs](crates/screenpipe-engine/src/cli/pipe.rs)
- [crates/screenpipe-engine/src/cli/presets.rs](crates/screenpipe-engine/src/cli/presets.rs)
- [crates/screenpipe-engine/src/cli/survey.rs](crates/screenpipe-engine/src/cli/survey.rs)
- [crates/screenpipe-engine/src/cli_reminder.rs](crates/screenpipe-engine/src/cli_reminder.rs)
- [crates/screenpipe-engine/src/lib.rs](crates/screenpipe-engine/src/lib.rs)
- [crates/screenpipe-engine/src/resource_monitor.rs](crates/screenpipe-engine/src/resource_monitor.rs)
- [crates/screenpipe-engine/src/routes/mod.rs](crates/screenpipe-engine/src/routes/mod.rs)
- [crates/screenpipe-engine/src/routes/request_origin.rs](crates/screenpipe-engine/src/routes/request_origin.rs)
- [crates/screenpipe-engine/src/server.rs](crates/screenpipe-engine/src/server.rs)
- [crates/screenpipe-engine/src/telemetry_reporting.rs](crates/screenpipe-engine/src/telemetry_reporting.rs)
- [docs/COVERAGE.md](docs/COVERAGE.md)
- [docs/coverage/CORE.md](docs/coverage/CORE.md)
- [docs/coverage/core-engine-map.json](docs/coverage/core-engine-map.json)

</details>



This page documents Screenpipe's command-line interface and HTTP API for programmatic access to screen and audio data. The CLI provides management commands for the engine and pipes, while the HTTP API (running on port 3030 by default) exposes endpoints for searching, retrieving frames, audio transcriptions, and raw database queries.

For information about the embedded server lifecycle and configuration, see [Desktop Application](#3). For AI integration patterns using the API, see [AI Integration](#4).

---

## Overview

Screenpipe exposes two primary interfaces for developers:

1.  **CLI** (`screenpipe` binary or `npx screenpipe`) - Core engine control (`screenpipe record`), pipe management (`screenpipe pipe`), and status monitoring (`screenpipe status`) [crates/screenpipe-engine/src/cli/mod.rs:153-164]().
2.  **HTTP API** (embedded Axum server on port 3030) - REST and WebSocket endpoints for querying captured data via `AppState` [crates/screenpipe-engine/src/server.rs:5-175]().

The engine and server are started via the `record` command, which initializes vision, audio, and the Axum-based HTTP server [crates/screenpipe-engine/src/server.rs:5-45]().

### Diagram: CLI and API Topology to Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI_SYS["Screenpipe CLI Binary"]
        API_SYS["Local HTTP API Server"]
        PIPE_SYS["Pipe Manager Service"]
    end

    subgraph "Code Entity Space"
        CLI_MOD["crates/screenpipe-engine/src/cli/mod.rs"]
        SERVER_RS["crates/screenpipe-engine/src/server.rs"]
        PIPE_RS["crates/screenpipe-engine/src/cli/pipe.rs"]
        APP_STATE["server::AppState"]
    end

    CLI_SYS --> CLI_MOD
    API_SYS --> SERVER_RS
    PIPE_SYS --> PIPE_RS
    SERVER_RS --> APP_STATE
```

**CLI and API Topology to Code Entities**

Sources: [crates/screenpipe-engine/src/server.rs:134-175](), [crates/screenpipe-engine/src/lib.rs:5-60](), [crates/screenpipe-engine/src/cli/mod.rs:153-174](), [crates/screenpipe-engine/src/cli/pipe.rs:15-25]()

---

## CLI Installation & Commands

The Screenpipe CLI is the primary way to interact with the engine outside of the GUI. It includes periodic nudges and update checks to ensure users are on the latest version [crates/screenpipe-engine/src/cli_reminder.rs:16-57](). The CLI wrapper (`packages/cli/screenpipe/lib/cli.js`) handles spawning the native binary and forwarding signals [packages/cli/screenpipe/lib/cli.js:11-83](). Telemetry for CLI usage is collected via PostHog, with options to disable it via environment variables [crates/screenpipe-engine/src/analytics.rs:158-189]().

The CLI supports subcommands such as `record`, `pipe`, `login`, `logout`, `status`, and `survey`. For details on installation, subcommands, login flows, and pipe management, see [CLI Installation & Commands](#5.1).

Sources: [crates/screenpipe-engine/src/cli/mod.rs:174-310](), [crates/screenpipe-engine/src/cli_reminder.rs:16-57](), [crates/screenpipe-engine/src/analytics.rs:158-189](), [crates/screenpipe-engine/src/cli/login.rs:64-143](), [crates/screenpipe-engine/src/cli/pipe.rs:15-25]()

---

## HTTP API

The embedded HTTP server is built with Axum and manages state through the `AppState` struct [crates/screenpipe-engine/src/server.rs:134-175](). It exposes REST endpoints under `crates/screenpipe-engine/src/routes/` such as `/search`, `/frames`, `/audio`, `/raw_sql`, `/speakers`, and `/elements` [crates/screenpipe-engine/src/server.rs:24-68]().

Authentication is handled via bearer tokens resolved through `auth_key` and environment variables [crates/screenpipe-engine/src/cli/pipe.rs:21-29](). Intelligence features like calendar-assisted speaker identification are also supported [crates/screenpipe-engine/src/calendar_speaker_id.rs:81-147](). For full endpoint documentation and streaming websockets, see [HTTP API](#5.2).

### Diagram: HTTP API Routing to Route Handlers

```mermaid
graph LR
    subgraph "Natural Language Space"
        SEARCH_REQ["Search Request"]
        AUDIO_REQ["Audio Control Request"]
        MEETING_REQ["Meeting Management"]
    end

    subgraph "Code Entity Space"
        SEARCH_ROUTE["routes::search::search"]
        AUDIO_ROUTE["routes::audio::start_audio"]
        MEETING_ROUTE["routes::meetings::list_meetings_handler"]
        AXUM_SERVER["server::AppState"]
    end

    SEARCH_REQ --> SEARCH_ROUTE
    AUDIO_REQ --> AUDIO_ROUTE
    MEETING_REQ --> MEETING_ROUTE
    SEARCH_ROUTE --> AXUM_SERVER
    AUDIO_ROUTE --> AXUM_SERVER
    MEETING_ROUTE --> AXUM_SERVER
```

**HTTP API Routing to Route Handlers**

Sources: [crates/screenpipe-engine/src/server.rs:24-88](), [crates/screenpipe-engine/src/routes/mod.rs:5-44](), [crates/screenpipe-engine/src/calendar_speaker_id.rs:81-147]()

---

## Component Registry

Screenpipe uses a registry system to manage reusable components and AI presets. The `presets.rs` module handles the IO and validation for AI configurations across providers like OpenAI, Anthropic, and Ollama [crates/screenpipe-engine/src/cli/presets.rs:5-39](). It enforces strict validation for provider keys and atomic writes to configuration files.

For details on component systems, `registry.json`, and registration commands, see [Component Registry](#5.3).

Sources: [crates/screenpipe-engine/src/cli/presets.rs:5-39]()

---

## Browser Extension

The browser extension integrates with Screenpipe to capture web-specific context and interact with the local API. It uses a WebSocket bridge to stream events to the engine and supports executing JavaScript within active tabs while managing authentication tokens securely.

For details on the browser extension, WebSocket bridges, and reconnect policies, see [Browser Extension](#5.4).

Sources: [crates/screenpipe-engine/src/server.rs:80-83]()

---

## Enterprise SDK

The enterprise SDK (`@screenpipe/sdk`) provides high-level abstractions for embedding Screenpipe in commercial applications across Electron, Swift, Tauri, and Node.js. It leverages `TelemetryContext` to tag events with enterprise identifiers like `customer_id` and `deployment_id` [crates/screenpipe-engine/src/telemetry_context.rs:56-76](), and integrates resource monitoring and leak detection via `ResourceTelemetryReporter` [crates/screenpipe-engine/src/resource_monitor.rs:155-174]().

For details, see [Enterprise SDK](#5.5).

Sources: [crates/screenpipe-engine/src/lib.rs:52-55](), [crates/screenpipe-engine/src/resource_monitor.rs:155-174]()

---

# Page: CLI Installation & Commands

# CLI Installation & Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/screenpipe-cli/SKILL.md](.claude/skills/screenpipe-cli/SKILL.md)
- [.github/actions/setup-sccache/action.yml](.github/actions/setup-sccache/action.yml)
- [.github/ci/ort-smoke/Cargo.toml](.github/ci/ort-smoke/Cargo.toml)
- [.github/ci/ort-smoke/src/main.rs](.github/ci/ort-smoke/src/main.rs)
- [.github/workflows/close-inactive.yml](.github/workflows/close-inactive.yml)
- [.github/workflows/ort-init-smoke.yml](.github/workflows/ort-init-smoke.yml)
- [.github/workflows/release-browser-extension.yml](.github/workflows/release-browser-extension.yml)
- [.github/workflows/sentry-cleanup.yml](.github/workflows/sentry-cleanup.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [.github/workflows/test-cli-npm.yml](.github/workflows/test-cli-npm.yml)
- [.github/workflows/test-signing.yml](.github/workflows/test-signing.yml)
- [crates/screenpipe-a11y/examples/linux_debug.rs](crates/screenpipe-a11y/examples/linux_debug.rs)
- [crates/screenpipe-a11y/examples/linux_deep.rs](crates/screenpipe-a11y/examples/linux_deep.rs)
- [crates/screenpipe-audio-eval/src/bin/screenpipe_fixtures.rs](crates/screenpipe-audio-eval/src/bin/screenpipe_fixtures.rs)
- [crates/screenpipe-core/assets/skills/screenpipe-cli/SKILL.md](crates/screenpipe-core/assets/skills/screenpipe-cli/SKILL.md)
- [crates/screenpipe-engine/src/calendar_speaker_id.rs](crates/screenpipe-engine/src/calendar_speaker_id.rs)
- [crates/screenpipe-engine/src/cli/browser.rs](crates/screenpipe-engine/src/cli/browser.rs)
- [crates/screenpipe-engine/src/cli/install.rs](crates/screenpipe-engine/src/cli/install.rs)
- [crates/screenpipe-engine/src/cli/login.rs](crates/screenpipe-engine/src/cli/login.rs)
- [crates/screenpipe-engine/src/cli/pipe.rs](crates/screenpipe-engine/src/cli/pipe.rs)
- [crates/screenpipe-engine/src/cli/presets.rs](crates/screenpipe-engine/src/cli/presets.rs)
- [crates/screenpipe-engine/src/cli/survey.rs](crates/screenpipe-engine/src/cli/survey.rs)
- [crates/screenpipe-engine/src/cli_reminder.rs](crates/screenpipe-engine/src/cli_reminder.rs)

</details>



This page covers the installation, command architecture, subcommands, usage examples, authentication flows, and background telemetry of the Screenpipe CLI. The CLI serves as the terminal interface for running recording engines, managing automated pipes, configuring service connections, and interacting with local AI workflows.

## Installation & Distribution

The Screenpipe CLI is distributed primarily via the npm registry as a wrapper around native binaries, allowing zero-friction execution via `npx` or `bun x`.

### 1. NPM Installation & Execution
Users can execute the CLI directly via package runners without permanent local installation [crates/screenpipe-core/assets/skills/screenpipe-cli/SKILL.md:8-12]():
```bash
# Run latest version via bun x (recommended fast path)
cd "$(mktemp -d)" && bun x screenpipe@latest record

# Run via npx
npx -y screenpipe@latest --version
```
Sources: [crates/screenpipe-core/assets/skills/screenpipe-cli/SKILL.md:8-12](), [packages/cli/screenpipe/package.json:1-33]()

### 2. Platform Setup & Post-Installation
The post-installation script handles platform-specific binary resolution, ensuring system dependencies (such as `ffmpeg` and audio libraries on Linux/macOS/Windows) are correctly linked.
```bash
cargo build --release -p screenpipe-engine
```
Sources: [packages/cli/screenpipe/scripts/postinstall.js:1-147](), [packages/cli/screenpipe/scripts/postinstall.js:130-136]()

---

## CLI Command Architecture & Routing

The CLI dispatches user commands through the Rust engine entry point, mapping text flags to core structs like `PipeCommand`, `PresetInput`, and execution agents.

### Diagram: CLI Command Routing Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_USER["UserCLICommand"]
    end

    subgraph "CodeEntitySpace"
        CLI_WRAPPER["cli.js"]
        ENGINE_BIN["screenpipe-engine (binary)"]
        PIPE_CMD["PipeCommand (enum)"]
        PIPE_HANDLER["handle_pipe_command()"]
        LOGIN_HANDLER["handle_login_command()"]
        LOGOUT_HANDLER["handle_logout_command()"]
        PM["PipeManager (struct)"]
        PI_EXEC["PiExecutor"]
    end

    CLI_USER -- "npx screenpipe" --> CLI_WRAPPER
    CLI_WRAPPER -- "spawns" --> ENGINE_BIN
    ENGINE_BIN -- "pipe <subcommand>" --> PIPE_CMD
    ENGINE_BIN -- "login" --> LOGIN_HANDLER
    ENGINE_BIN -- "logout" --> LOGOUT_HANDLER
    PIPE_CMD --> PIPE_HANDLER
    PIPE_HANDLER --> PM
    PIPE_HANDLER --> PI_EXEC
    LOGIN_HANDLER --> PERSIST_LOGIN["persist_login()"]
```
Sources: [crates/screenpipe-engine/src/cli/pipe.rs:15-27](), [crates/screenpipe-engine/src/cli/login.rs:64-162](), [packages/cli/screenpipe/lib/cli.js:11-83]()

---

## Core Commands & Subcommands

### 1. Authentication (`login` / `logout`)
- `screenpipe login`: Generates an 8-character device code [crates/screenpipe-engine/src/cli/login.rs:52-61](), opens the user's browser [crates/screenpipe-engine/src/cli/login.rs:88](), and polls `/api/cli-auth?code=` for session completion [crates/screenpipe-engine/src/cli/login.rs:92](). Upon completion, `persist_login()` securely stores the cloud JWT in the shared `SecretStore` [crates/screenpipe-engine/src/cli/login.rs:20-50]().
- `screenpipe logout`: Clears cloud tokens from the shared `SecretStore` and strips user email metadata from `store.bin` [crates/screenpipe-engine/src/cli/login.rs:170-190]().

Sources: [crates/screenpipe-engine/src/cli/login.rs:12-190]()

### 2. Pipe Management (`pipe`)
Pipes are markdown files located at `~/.screenpipe/pipes/<name>/pipe.md` containing YAML frontmatter and LLM prompt instructions [.claude/skills/screenpipe-cli/SKILL.md:21-49](). Managed via `PipeManager` [crates/screenpipe-engine/src/cli/pipe.rs:41-42]():

| Command | Handler Function | Description |
|---------|------------------|-------------|
| `pipe list` | `manager.list_pipes()` | Outputs installed pipes, enabled state, schedule, and last execution time [crates/screenpipe-engine/src/cli/pipe.rs:45-75](). |
| `pipe install <source>` | `manager.install_pipe(source)` | Installs a pipe from a local directory or remote URL [crates/screenpipe-engine/src/cli/pipe.rs:77-80](). |
| `pipe run <name>` | `manager.run_pipe(name)` | Manually executes a pipe once [crates/screenpipe-engine/src/cli/pipe.rs:89-111](). |
| `pipe logs <name>` | `manager.get_logs(name)` | Inspects execution logs and error output [crates/screenpipe-engine/src/cli/pipe.rs:113-144](). |
| `pipe enable/disable` | `manager.enable_pipe()` | Toggles scheduled execution state [crates/screenpipe-engine/src/cli/pipe.rs:81-88](). |

Sources: [crates/screenpipe-engine/src/cli/pipe.rs:44-163](), [.claude/skills/screenpipe-cli/SKILL.md:21-100]()

### 3. AI Presets & Models (`pipe models`)
AI presets configure backend providers (`openai`, `anthropic`, `native-ollama`, `custom`, `screenpipe-cloud`) stored inside `~/.screenpipe/store.bin` [crates/screenpipe-engine/src/cli/presets.rs:5-50](). Input validation ensures strict key formats (e.g., OpenAI keys starting with `sk-`) and proper URL schemes [crates/screenpipe-engine/src/cli/presets.rs:151-192]().

Sources: [crates/screenpipe-engine/src/cli/presets.rs:5-192]()

---

## Telemetry & Resource Monitoring

When running interactive or long-lived CLI sessions, Screenpipe initializes telemetry and resource tracking to monitor system health and detect memory leaks.

### Diagram: Resource Monitoring & Leak Detection
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SYS_METRICS["SystemTelemetry"]
    end

    subgraph "CodeEntitySpace"
        ANALYTICS_INIT["analytics::init()"]
        TELEMETRY_ENABLED["TELEMETRY_ENABLED (AtomicBool)"]
        RESOURCE_REPORTER["ResourceTelemetryReporter"]
        LEAK_WINDOW["leak_window (VecDeque)"]
        ANALYZE_TREND["analyze_memory_trend()"]
        CAPTURE_EVENT["analytics::capture_event()"]
    end

    SYS_METRICS -- "environment checks" --> ANALYTICS_INIT
    ANALYTICS_INIT --> TELEMETRY_ENABLED
    TELEMETRY_ENABLED --> RESOURCE_REPORTER
    RESOURCE_REPORTER -- "samples memory" --> LEAK_WINDOW
    LEAK_WINDOW --> ANALYZE_TREND
    ANALYZE_TREND -- "slope & R^2 stats" --> CAPTURE_EVENT
```
Sources: [crates/screenpipe-engine/src/resource_monitor.rs:30-147](), [crates/screenpipe-engine/src/analytics.rs:58-130]()

- **Memory Tracking**: `ResourceTelemetryReporter` captures periodic memory snapshots, leveraging platform-specific APIs such as `ri_phys_footprint` on macOS [crates/screenpipe-engine/src/resource_monitor.rs:30-51]().
- **Leak Analysis**: `analyze_memory_trend` fits a least-squares linear regression over rolling window samples to flag sustained memory growth [crates/screenpipe-engine/src/resource_monitor.rs:82-147]().

Sources: [crates/screenpipe-engine/src/resource_monitor.rs:1-176](), [crates/screenpipe-engine/src/analytics.rs:1-141]()

---

## CLI Environment Variables

| Variable | Purpose | Source |
|----------|---------|--------|
| `SCREENPIPE_NO_REMINDERS` | Disables periodic CLI tips and nudges. | [crates/screenpipe-engine/src/cli_reminder.rs:9-10]() |
| `SCREENPIPE_NO_UPDATE_CHECK` | Disables automatic version checks against npm registry. | [crates/screenpipe-engine/src/cli_reminder.rs:58-60]() |
| `SCREENPIPE_API_KEY` | Overrides active cloud session token. | [crates/screenpipe-engine/src/cli/login.rs:8-10]() |
| `SCREENPIPE_LOCAL_API_KEY` | Authenticates local HTTP bearer requests. | [crates/screenpipe-engine/src/cli/pipe.rs:30-36]() |
| `SCREENPIPE_DISTRIBUTION` | Tags telemetry events as npm/bunx CLI distribution. | [packages/cli/screenpipe/lib/cli.js:77-82]() |

Sources: [crates/screenpipe-engine/src/cli_reminder.rs:9-10](), [crates/screenpipe-engine/src/cli/login.rs:8-10](), [crates/screenpipe-engine/src/cli/pipe.rs:30-36](), [packages/cli/screenpipe/lib/cli.js:77-82]()

---

# Page: HTTP API

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/ui/multi-select.tsx](apps/screenpipe-app-tauri/components/ui/multi-select.tsx)
- [apps/screenpipe-app-tauri/lib/frame-thumbnails.test.ts](apps/screenpipe-app-tauri/lib/frame-thumbnails.test.ts)
- [apps/screenpipe-app-tauri/lib/frame-thumbnails.ts](apps/screenpipe-app-tauri/lib/frame-thumbnails.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx](apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx)
- [apps/screenpipe-app-tauri/src-tauri/src/audio_exclusions.rs](apps/screenpipe-app-tauri/src-tauri/src/audio_exclusions.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/icons.rs](apps/screenpipe-app-tauri/src-tauri/src/icons.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/server.rs](apps/screenpipe-app-tauri/src-tauri/src/server.rs)
- [crates/screenpipe-audio/examples/exclusion_probe.rs](crates/screenpipe-audio/examples/exclusion_probe.rs)
- [crates/screenpipe-audio/src/utils/ffmpeg.rs](crates/screenpipe-audio/src/utils/ffmpeg.rs)
- [crates/screenpipe-core/src/ffmpeg.rs](crates/screenpipe-core/src/ffmpeg.rs)
- [crates/screenpipe-core/src/lib.rs](crates/screenpipe-core/src/lib.rs)
- [crates/screenpipe-core/src/video.rs](crates/screenpipe-core/src/video.rs)
- [crates/screenpipe-db/src/db/accessibility.rs](crates/screenpipe-db/src/db/accessibility.rs)
- [crates/screenpipe-db/src/db/elements.rs](crates/screenpipe-db/src/db/elements.rs)
- [crates/screenpipe-db/src/db/frames.rs](crates/screenpipe-db/src/db/frames.rs)
- [crates/screenpipe-db/src/db/memories.rs](crates/screenpipe-db/src/db/memories.rs)
- [crates/screenpipe-db/src/db/search.rs](crates/screenpipe-db/src/db/search.rs)
- [crates/screenpipe-db/src/db/tests.rs](crates/screenpipe-db/src/db/tests.rs)
- [crates/screenpipe-db/src/db/text_positions.rs](crates/screenpipe-db/src/db/text_positions.rs)
- [crates/screenpipe-db/src/migrations/20260616120000_speaker_filter_autocomplete_indexes.sql](crates/screenpipe-db/src/migrations/20260616120000_speaker_filter_autocomplete_indexes.sql)
- [crates/screenpipe-db/tests/audio_segment_search_test.rs](crates/screenpipe-db/tests/audio_segment_search_test.rs)
- [crates/screenpipe-db/tests/tag_autocomplete_query_test.rs](crates/screenpipe-db/tests/tag_autocomplete_query_test.rs)
- [crates/screenpipe-db/tests/timeline_frameless_audio_test.rs](crates/screenpipe-db/tests/timeline_frameless_audio_test.rs)
- [crates/screenpipe-engine/src/analytics.rs](crates/screenpipe-engine/src/analytics.rs)
- [crates/screenpipe-engine/src/compaction_encoder.rs](crates/screenpipe-engine/src/compaction_encoder.rs)
- [crates/screenpipe-engine/src/lib.rs](crates/screenpipe-engine/src/lib.rs)
- [crates/screenpipe-engine/src/resource_monitor.rs](crates/screenpipe-engine/src/resource_monitor.rs)
- [crates/screenpipe-engine/src/routes/elements.rs](crates/screenpipe-engine/src/routes/elements.rs)
- [crates/screenpipe-engine/src/routes/frames.rs](crates/screenpipe-engine/src/routes/frames.rs)
- [crates/screenpipe-engine/src/routes/mod.rs](crates/screenpipe-engine/src/routes/mod.rs)
- [crates/screenpipe-engine/src/routes/request_origin.rs](crates/screenpipe-engine/src/routes/request_origin.rs)
- [crates/screenpipe-engine/src/routes/response_format.rs](crates/screenpipe-engine/src/routes/response_format.rs)
- [crates/screenpipe-engine/src/routes/retranscribe.rs](crates/screenpipe-engine/src/routes/retranscribe.rs)
- [crates/screenpipe-engine/src/server.rs](crates/screenpipe-engine/src/server.rs)
- [crates/screenpipe-engine/src/snapshot_compaction.rs](crates/screenpipe-engine/src/snapshot_compaction.rs)
- [crates/screenpipe-engine/src/telemetry_reporting.rs](crates/screenpipe-engine/src/telemetry_reporting.rs)
- [crates/screenpipe-engine/src/video.rs](crates/screenpipe-engine/src/video.rs)
- [crates/screenpipe-engine/src/video_cache.rs](crates/screenpipe-engine/src/video_cache.rs)
- [crates/screenpipe-engine/src/video_utils.rs](crates/screenpipe-engine/src/video_utils.rs)
- [crates/screenpipe-engine/tests/compaction_encoder_test.rs](crates/screenpipe-engine/tests/compaction_encoder_test.rs)
- [crates/screenpipe-engine/tests/endpoint_test.rs](crates/screenpipe-engine/tests/endpoint_test.rs)
- [crates/screenpipe-engine/tests/tags_test.rs](crates/screenpipe-engine/tests/tags_test.rs)
- [docs/COVERAGE.md](docs/COVERAGE.md)
- [docs/coverage/CORE.md](docs/coverage/CORE.md)
- [docs/coverage/core-engine-map.json](docs/coverage/core-engine-map.json)

</details>



## Purpose and Scope

Screenpipe’s HTTP API is the localhost interface exposed by the `screenpipe-engine` crate. Its route modules cover search, frames, audio, content, elements, speakers, streaming, WebSockets, pipes, connections, and other engine features; `server.rs` imports these handlers and the crate documentation identifies the routes as the surface used by the desktop app and MCP server. [crates/screenpipe-engine/src/lib.rs:5-15](), [crates/screenpipe-engine/src/server.rs:24-85]()

This page documents the API architecture and the implementation details supported by the provided source excerpts. Those excerpts do not include the server’s route-registration block or the implementation files for most route modules, so exact paths, HTTP methods, request schemas, and authentication requirements for individual endpoints cannot be established here. [crates/screenpipe-engine/src/server.rs:24-85](), [crates/screenpipe-engine/src/routes/mod.rs:5-53]()

**Sources:** [crates/screenpipe-engine/src/lib.rs:5-15](), [crates/screenpipe-engine/src/server.rs:24-85](), [crates/screenpipe-engine/src/routes/mod.rs:5-53]()

## API Architecture

The engine server uses Axum and imports `oasgen::Server`; the route modules are organized under `crates/screenpipe-engine/src/routes`. The server imports `AppState`-related dependencies including `DatabaseManager`, `AudioManager`, `HistoryAccessPolicy`, and caches, while the route handlers are grouped into modules such as `search`, `frames`, `audio`, `elements`, `speakers`, `streaming`, and `websocket`. [crates/screenpipe-engine/src/server.rs:5-13](), [crates/screenpipe-engine/src/server.rs:20-87](), [crates/screenpipe-engine/src/routes/mod.rs:5-53]()

`AppState` includes shared database and audio-manager handles, a history-access policy, startup time, a Screenpipe directory, and a vision-disabled flag. The server also defines search and frame-thumbnail cache limits and a helper that derives search-query concurrency from the configured read-pool size. [crates/screenpipe-engine/src/server.rs:146-172](), [crates/screenpipe-engine/src/server.rs:148-164]()

The API listener uses `bind_listener`; on Windows it configures a socket with address reuse before converting it to a Tokio listener, while on other platforms it uses `TcpListener::bind`. [crates/screenpipe-engine/src/server.rs:112-134]()

**Sources:** [crates/screenpipe-engine/src/server.rs:5-13](), [crates/screenpipe-engine/src/server.rs:20-87](), [crates/screenpipe-engine/src/server.rs:112-172](), [crates/screenpipe-engine/src/routes/mod.rs:5-53]()

### Data Flow and Code Entity Map

This diagram maps API concepts to code entities named in the provided source. It shows route modules and handler names imported by `server.rs`; it does not imply specific URL paths or HTTP methods where route registration was not included in the excerpt. [crates/screenpipe-engine/src/server.rs:24-85](), [crates/screenpipe-engine/src/routes/mod.rs:5-53]()

**Diagram: Route modules and engine entities**

```mermaid
graph TD
    Client["HTTP client"]
    Server["screenpipe-engine/src/server.rs"]
    State["AppState"]
    DB["DatabaseManager"]
    Audio["AudioManager"]
    Search["routes::search::search"]
    Keyword["routes::search::keyword_search_handler"]
    Frames["routes::frames"]
    Elements["routes::elements::get_frame_elements"]
    ElementSearch["routes::elements::search_elements"]
    Speakers["routes::speakers"]
    AudioRoutes["routes::audio"]
    Stream["routes::streaming::stream_frames_handler"]
    WebSocket["routes::websocket"]
    Pipes["pipes_api"]
    Connections["connections_api"]

    Client --> Server
    Server --> State
    State --> DB
    State --> Audio
    Server --> Search
    Server --> Keyword
    Server --> Frames
    Server --> Elements
    Server --> ElementSearch
    Server --> Speakers
    Server --> AudioRoutes
    Server --> Stream
    Server --> WebSocket
    Server --> Pipes
    Server --> Connections
```

**Sources:** [crates/screenpipe-engine/src/server.rs:20-87](), [crates/screenpipe-engine/src/server.rs:146-172](), [crates/screenpipe-engine/src/routes/mod.rs:5-53]()

### Request Lifecycle and Entity Map

The engine’s route modules are part of a local daemon that exposes HTTP APIs and capture supervisors. For frame data, the provided handler implementation checks history access and, when protected reads are enabled, may require image privacy processing to be complete before releasing image data. [crates/screenpipe-engine/src/lib.rs:5-15](), [crates/screenpipe-engine/src/routes/frames.rs:41-104]()

**Diagram: Frame access checks**

```mermaid
sequenceDiagram
    participant Client as "HTTP client"
    participant Handler as "routes::frames handler"
    participant Policy as "HistoryAccessPolicy"
    participant DB as "DatabaseManager"
    participant Release as "release_policy and release_ready"

    Client->>Handler: "Request frame data"
    Handler->>Policy: "Check whether history is restricted"
    alt "Restricted history"
        Handler->>DB: "get_frame_timestamp(frame_id)"
        DB-->>Handler: "Timestamp"
        Handler->>Policy: "allows(timestamp, now)"
        alt "Timestamp outside allowed history"
            Handler-->>Client: "403 history_access_limited"
        end
    end
    Handler->>DB: "Check protected-read release state"
    alt "Image privacy processing pending"
        DB-->>Handler: "Not ready"
        Handler-->>Client: "503 privacy_pending"
    else "Access checks pass"
        Handler-->>Client: "Continue frame response"
    end
```

**Sources:** [crates/screenpipe-engine/src/routes/frames.rs:41-104]()

## Core API Endpoints

The server imports handlers from multiple route modules, but the provided source excerpt does not include the router-registration code that maps these handlers to exact URL paths and methods. The table below therefore identifies implementation areas and handler symbols, rather than claiming an exhaustive path/method contract. [crates/screenpipe-engine/src/server.rs:24-85](), [crates/screenpipe-engine/src/routes/mod.rs:5-53]()

| API area | Code entities visible in the provided sources | What can be established |
|---|---|---|
| Search | `routes::search::search`, `keyword_search_handler` | Search handlers are imported by the engine server. [crates/screenpipe-engine/src/server.rs:68-68]() |
| Frames | `get_frame_context`, `get_frame_data`, `get_frame_metadata`, `get_frame_text_data`, `get_frame_thumbnail`, and related handlers | Frame endpoints include history-access and image-release checks in the frame route implementation. [crates/screenpipe-engine/src/server.rs:45-49](), [crates/screenpipe-engine/src/routes/frames.rs:41-104]() |
| Audio | `api_list_audio_devices`, `audio_device_status`, `start_audio`, `start_audio_device`, `stop_audio`, `stop_audio_device` | Audio management handlers are imported by the engine server. [crates/screenpipe-engine/src/server.rs:31-34]() |
| Raw SQL and content | `execute_raw_sql`, `add_to_database`, tag and frame-merge handlers | Content handlers are imported by the engine server. [crates/screenpipe-engine/src/server.rs:35-38]() |
| Speakers | Speaker update, search, merge, reassignment, sample, and deletion handlers | Speaker-management handlers are imported by the engine server. [crates/screenpipe-engine/src/server.rs:73-77]() |
| Elements | `get_frame_elements`, `search_elements` | Element handlers are imported by the engine server. [crates/screenpipe-engine/src/server.rs:44-44]() |
| Streaming and WebSockets | `stream_frames_handler`, `ws_events_handler`, `ws_health_handler`, meeting and metrics WebSocket handlers | Streaming and WebSocket handlers are imported by the engine server. [crates/screenpipe-engine/src/server.rs:79-83]() |
| Pipes and connections | `pipes_api`, `connections_api`, and `routes::pipe_store` | These API modules are exposed in the engine crate and route-module tree. [crates/screenpipe-engine/src/lib.rs:51-52](), [crates/screenpipe-engine/src/lib.rs:79-82](), [crates/screenpipe-engine/src/routes/mod.rs:25-28]() |

**Sources:** [crates/screenpipe-engine/src/server.rs:24-85](), [crates/screenpipe-engine/src/lib.rs:43-103](), [crates/screenpipe-engine/src/routes/mod.rs:5-53](), [crates/screenpipe-engine/src/routes/frames.rs:41-104]()

### Frames: access control and thumbnail behavior

Frame handlers use `require_frame_history_access` to enforce the configured history policy. If history is restricted, the function retrieves the frame timestamp through `DatabaseManager::get_frame_timestamp` and checks it against the policy; a disallowed timestamp yields HTTP 403 with code `history_access_limited`. [crates/screenpipe-engine/src/routes/frames.rs:41-75]()

For image responses, `require_image_release` checks whether protected reads are enabled. It obtains the release policy and, when image release is required, checks `release_ready("image", frame_id)`; pending privacy processing yields HTTP 503 with code `privacy_pending` and a retryable indicator. [crates/screenpipe-engine/src/routes/frames.rs:77-104]()

`FrameThumbnailCache` is an in-memory LRU cache with a byte limit and TTL. Its cache key includes the frame ID, source path and file identity metadata, frame offset, requested width and quality, and output format; expired entries are removed, and insertion evicts least-recently-used entries until the byte budget is met. [crates/screenpipe-engine/src/routes/frames.rs:106-152](), [crates/screenpipe-engine/src/routes/frames.rs:154-203]()

Thumbnail defaults and bounds in the provided implementation are 384 pixels wide and quality 75, with width clamped conceptually by declared minimum/maximum constants of 64 and 1920 and quality constants of 20 and 95. Preview sampling defaults to six samples and has a maximum of eight. [crates/screenpipe-engine/src/routes/frames.rs:106-114]()

**Sources:** [crates/screenpipe-engine/src/routes/frames.rs:41-114](), [crates/screenpipe-engine/src/routes/frames.rs:116-203]()

## Authentication

The provided engine source excerpt declares an `auth_key` module, but does not show its implementation or the server middleware that enforces authentication. It therefore does not establish which endpoints require authentication, how credentials are supplied, or how a local API key is provisioned. [crates/screenpipe-engine/src/lib.rs:36-45]()

The Tauri application’s separate server code defines an `AuthPayload` with optional `token`, `email`, and `user_id` fields, plus an `AuthData` structure with corresponding required string fields. These types alone do not establish the engine HTTP API’s authentication scheme. [apps/screenpipe-app-tauri/src-tauri/src/server.rs:61-73]()

**Sources:** [crates/screenpipe-engine/src/lib.rs:36-45](), [apps/screenpipe-app-tauri/src-tauri/src/server.rs:61-73]()

## WebSocket and Streaming

The engine server imports `stream_frames_handler` from `routes::streaming` and imports WebSocket handlers for events, health, meeting overlays, meeting status, and metrics. The provided excerpts do not include those handler implementations or router registration, so they do not establish exact WebSocket paths, message formats, batching, or reconnection behavior. [crates/screenpipe-engine/src/server.rs:79-83]()

**Diagram: Streaming handler ownership**

```mermaid
graph LR
    Client["Streaming client"]
    Server["screenpipe-engine/src/server.rs"]
    Stream["stream_frames_handler"]
    WS["ws_events_handler"]
    Health["ws_health_handler"]
    MeetingOverlay["ws_meeting_overlay_handler"]
    MeetingStatus["ws_meeting_status_handler"]
    Metrics["ws_metrics_handler"]

    Client --> Server
    Server --> Stream
    Server --> WS
    Server --> Health
    Server --> MeetingOverlay
    Server --> MeetingStatus
    Server --> Metrics
```

**Sources:** [crates/screenpipe-engine/src/server.rs:79-83]()

## OpenAPI Specification

The engine server imports `oasgen::Server`, and the frame route imports `oasgen` macros and schema support. These facts show that OpenAPI-related tooling is present in the API implementation, but the provided excerpts do not show how the OpenAPI document is assembled, which URL serves it, or which routes are included. [crates/screenpipe-engine/src/server.rs:5-8](), [crates/screenpipe-engine/src/routes/frames.rs:11-13]()

**Sources:** [crates/screenpipe-engine/src/server.rs:5-8](), [crates/screenpipe-engine/src/routes/frames.rs:11-13]()

---

# Page: Component Registry

# Component Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/workflow-single-consent/after.png](.github/pr-assets/workflow-single-consent/after.png)
- [apps/screenpipe-app-tauri/README.md](apps/screenpipe-app-tauri/README.md)
- [apps/screenpipe-app-tauri/components/workflows/cloud-workflows.test.tsx](apps/screenpipe-app-tauri/components/workflows/cloud-workflows.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/product-switcher.tsx](apps/screenpipe-app-tauri/components/workflows/product-switcher.tsx)
- [apps/screenpipe-app-tauri/components/workflows/rollout.test.tsx](apps/screenpipe-app-tauri/components/workflows/rollout.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-access.test.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-access.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-access.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-access.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-sharing-controls.test.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-sharing-controls.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-tasks-prompt.test.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-tasks-prompt.test.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-tasks-prompt.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-tasks-prompt.tsx)
- [apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx](apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx)
- [apps/screenpipe-app-tauri/lib/trajectories/collector.test.ts](apps/screenpipe-app-tauri/lib/trajectories/collector.test.ts)
- [apps/screenpipe-workflows-web/scripts/eval-cloud-workflow-editing.mjs](apps/screenpipe-workflows-web/scripts/eval-cloud-workflow-editing.mjs)
- [apps/screenpipe-workflows-web/scripts/eval-cloud-workflows.mjs](apps/screenpipe-workflows-web/scripts/eval-cloud-workflows.mjs)
- [apps/screenpipe-workflows-web/scripts/eval-enterprise-workflows-entry.mjs](apps/screenpipe-workflows-web/scripts/eval-enterprise-workflows-entry.mjs)
- [apps/screenpipe-workflows-web/scripts/eval-library-editor.cjs](apps/screenpipe-workflows-web/scripts/eval-library-editor.cjs)
- [apps/screenpipe-workflows-web/scripts/eval-schedule-toggle.mjs](apps/screenpipe-workflows-web/scripts/eval-schedule-toggle.mjs)
- [docs/pr-assets/memory-workflows-toggle/after-detail.png](docs/pr-assets/memory-workflows-toggle/after-detail.png)
- [docs/pr-assets/memory-workflows-toggle/after-keyboard.png](docs/pr-assets/memory-workflows-toggle/after-keyboard.png)
- [docs/pr-assets/memory-workflows-toggle/after-memory.png](docs/pr-assets/memory-workflows-toggle/after-memory.png)
- [packages/workflows-ui/src/workflow-map-app-icon.tsx](packages/workflows-ui/src/workflow-map-app-icon.tsx)
- [packages/workflows-ui/src/workflow-map.module.css](packages/workflows-ui/src/workflow-map.module.css)

</details>



## Purpose and scope

This page describes the reusable-component and dependency evidence present in the supplied code excerpts. Those excerpts show `@screenpipe/workflows-ui` being consumed by the desktop app and its tests, but they do not show a `registry.json`, a `screenpipe components register` command, or implementation details for a component-installation registry. Accordingly, this page documents the visible package integration and distinguishes it from registry behavior that cannot be established from the available sources. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-7]()[apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:4-9]()

Sources: [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-7](), [apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:4-9]()

## Registry Structure

The available evidence identifies `@screenpipe/workflows-ui` as a shared package imported by desktop-app code and tests. The excerpts do not specify a JSON registry format, registry schema, or component source/target metadata. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-7]()[apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:8-9]()

The package exposes a `WorkflowsApp` entry point and fixture helpers used by tests. The timing test also imports named exports including `workflowTiming`, `sanitizeWorkflowAnalysis`, `filterWorkflows`, and `defaultWorkflowFilters`. These imports establish package-level usage, but do not describe the package’s internal implementation or a registry-driven installation process. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12]()[apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:8-9]()

**Package-to-consumer map**

```mermaid
graph LR
    WorkflowsUI["@screenpipe/workflows-ui"]
    WorkflowsApp["WorkflowsApp"]
    Fixture["createFixtureWorkflowsPlatform"]
    TimingExports["workflowTiming<br/>sanitizeWorkflowAnalysis<br/>filterWorkflows<br/>defaultWorkflowFilters"]
    LoadingTest["workflow-loading.test.tsx"]
    TimingTest["workflow-timing.test.tsx"]

    WorkflowsUI --> WorkflowsApp
    WorkflowsUI --> Fixture
    WorkflowsUI --> TimingExports
    LoadingTest --> WorkflowsApp
    LoadingTest --> Fixture
    TimingTest --> TimingExports
    TimingTest --> Fixture
```

Sources: [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12](), [apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:8-9]()

## Component Schema

The supplied files do not define a registry component schema or fields such as `src`, `target`, `registryDependencies`, or `shadcnComponent`. The evidence supports describing package exports and consumer imports only; it does not establish a serialized component record or required metadata. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-7]()[apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:8-9]()

| Visible package symbol | Evidence in supplied files | What can be concluded |
|---|---|---|
| `WorkflowsApp` | Imported and rendered by the loading test. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12]() | The test consumes this package export. |
| `createFixtureWorkflowsPlatform` | Imported and used to create a test platform. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12]() | The package provides a fixture helper used by the test. |
| `fixtureWorkflowAnalysis` | Imported and used as test data. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12]() | The test consumes a package fixture value. |
| `workflowTiming`, `sanitizeWorkflowAnalysis`, `filterWorkflows`, `defaultWorkflowFilters` | Imported by the timing test. [apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:8-9]() | The test consumes these named exports. |

Sources: [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12](), [apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:8-9]()

## Register Command

The supplied excerpts contain no CLI implementation, command definition, interactive prompts, registry persistence code, or `registry.json` contents. Therefore, they do not substantiate a `screenpipe components register` command or allow its arguments, validation, or data flow to be documented. [apps/screenpipe-app-tauri/README.md:5-14]()[apps/screenpipe-app-tauri/README.md:80-91]()

The README describes running Tauri commands from the desktop-app directory and separately documents browser-based UI development; it does not describe component-registry commands in the shown sections. This is a limit of the available excerpt, not evidence that such a command does not exist elsewhere in the repository. [apps/screenpipe-app-tauri/README.md:5-14]()[apps/screenpipe-app-tauri/README.md:80-91]()

Sources: [apps/screenpipe-app-tauri/README.md:5-14](), [apps/screenpipe-app-tauri/README.md:80-91]()

## Component Dependencies

The visible dependency relationship is package consumption: desktop-app tests import `@screenpipe/workflows-ui`, and the timing test also imports source modules from `packages/workflows-ui/src/`. The excerpts do not show package manifests, dependency declarations, transitive dependency resolution, or registry component dependencies, so no broader dependency graph can be confirmed. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-7]()[apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:4-9]()

The timing test directly imports `TimingDisclosure` and `WorkflowEditor` from package source paths, while also importing public exports from `@screenpipe/workflows-ui`. This demonstrates two test import paths for workflows UI code; it does not establish whether those modules are installed, copied, or resolved by a component registry. [apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:4-9]()

**Natural-language to code-entity map: package use and test imports**

```mermaid
graph TD
    SharedUI["Reusable Workflows UI"]
    Package["packages/workflows-ui"]
    PublicImport["@screenpipe/workflows-ui"]
    SourceImport["packages/workflows-ui/src"]
    AppTest["workflow-loading.test.tsx"]
    TimingTest["workflow-timing.test.tsx"]
    AppComponent["WorkflowsApp"]
    Editor["WorkflowEditor"]
    Disclosure["TimingDisclosure"]

    SharedUI --> Package
    Package --> PublicImport
    Package --> SourceImport
    AppTest --> PublicImport
    AppTest --> AppComponent
    TimingTest --> PublicImport
    TimingTest --> SourceImport
    TimingTest --> Editor
    TimingTest --> Disclosure
```

Sources: [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12](), [apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:4-9]()

## Desktop Integration and Test Fixtures

The loading test creates a platform with `createFixtureWorkflowsPlatform()` and passes it to `WorkflowsApp` alongside `storageKey={null}`. It also tests supplying `fixtureWorkflowAnalysis` as `initialAnalysis`. These are test-level integration details; the supplied source does not define the fixture platform’s implementation or establish that it participates in a component registry. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12]()

The test verifies loading and retry behavior around the platform’s `loadCapturedWork` method, including resolving fixture analysis and simulating rejected loads. This documents how the shared UI package is exercised in the test, not the behavior of a general component installer. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:16-28]()[apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:50-60]()

Sources: [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12](), [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:16-28](), [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:50-60]()

**Natural-language to code-entity map: fixture-driven UI test flow**

```mermaid
sequenceDiagram
    participant Test as "workflow-loading.test.tsx"
    participant Fixture as "createFixtureWorkflowsPlatform"
    participant App as "WorkflowsApp"
    participant Loader as "platform.loadCapturedWork"
    participant Analysis as "fixtureWorkflowAnalysis"

    Test->>Fixture: "create fixture platform"
    Test->>App: "render with platform and optional initialAnalysis"
    Test->>Loader: "replace loadCapturedWork for test scenario"
    Loader-->>Test: "resolve or reject catalog load"
    Test->>App: "assert loading, error, retry, or rendered workflow"
    Analysis-->>App: "fixture analysis used as test data"
```

Sources: [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12](), [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:16-28](), [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:50-60]()

## Evidence Boundaries

The supplied content is insufficient to document `registry.json`, component registration, registry dependency resolution, or a `screenpipe components add`/`register` CLI flow. Those details should not be inferred from the `@screenpipe/workflows-ui` imports or from unrelated connection and MCP-server mechanisms. [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12]()[apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:4-9]()

To complete a technical description of the component registry, the relevant registry JSON, CLI command implementation, and dependency-installation code would be needed. The supplied excerpts do not identify those files or functions. [apps/screenpipe-app-tauri/README.md:5-14]()

Sources: [apps/screenpipe-app-tauri/components/workflows/workflow-loading.test.tsx:6-12](), [apps/screenpipe-app-tauri/components/workflows/workflow-timing.test.tsx:4-9](), [apps/screenpipe-app-tauri/README.md:5-14]()

---

# Page: Browser Extension

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/browser-sidebar.tsx](apps/screenpipe-app-tauri/components/browser-sidebar.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/zz-owned-browser-background-nav.spec.ts](apps/screenpipe-app-tauri/e2e/specs/zz-owned-browser-background-nav.spec.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/owned-browser-ownership.test.ts](apps/screenpipe-app-tauri/lib/__tests__/owned-browser-ownership.test.ts)
- [apps/screenpipe-app-tauri/lib/owned-browser-ownership.ts](apps/screenpipe-app-tauri/lib/owned-browser-ownership.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs](apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/owned_browser_cookies.rs](apps/screenpipe-app-tauri/src-tauri/src/owned_browser_cookies.rs)
- [crates/screenpipe-connect/src/connections/browser/bridge.rs](crates/screenpipe-connect/src/connections/browser/bridge.rs)
- [crates/screenpipe-connect/src/connections/browser/mod.rs](crates/screenpipe-connect/src/connections/browser/mod.rs)
- [crates/screenpipe-connect/src/connections/browser/owned.rs](crates/screenpipe-connect/src/connections/browser/owned.rs)
- [crates/screenpipe-engine/src/routes/browser.rs](crates/screenpipe-engine/src/routes/browser.rs)
- [packages/browser-extension/dist/manifest.json](packages/browser-extension/dist/manifest.json)
- [packages/browser-extension/dist/options.html](packages/browser-extension/dist/options.html)
- [packages/browser-extension/dist/options.js](packages/browser-extension/dist/options.js)
- [packages/browser-extension/dist/popup.html](packages/browser-extension/dist/popup.html)
- [packages/browser-extension/dist/popup.js](packages/browser-extension/dist/popup.js)
- [packages/browser-extension/dist/worker.js](packages/browser-extension/dist/worker.js)
- [packages/browser-extension/package.json](packages/browser-extension/package.json)
- [packages/browser-extension/src/config.ts](packages/browser-extension/src/config.ts)
- [packages/browser-extension/src/options.ts](packages/browser-extension/src/options.ts)
- [packages/browser-extension/src/popup.ts](packages/browser-extension/src/popup.ts)
- [packages/browser-extension/src/worker.ts](packages/browser-extension/src/worker.ts)

</details>



The Screenpipe browser integration consists of two primary components: a **Chrome Extension** (the "Browser Bridge") that connects the user's daily browser (Chrome, Arc, Edge) to the Screenpipe engine, and an **Owned Browser** which is a Tauri-managed isolated webview used for background tasks and agent-driven automation.

## Browser Bridge (Chrome Extension)

The Browser Bridge is a Manifest V3 extension that establishes a persistent WebSocket connection to the Screenpipe local server. It allows AI agents to execute JavaScript within the context of the user's active tabs, leveraging existing sessions, cookies, and authentication states.

### Implementation Details

The extension's core logic resides in a background service worker `worker.ts` [packages/browser-extension/src/worker.ts:7-16](). It maintains a single WebSocket connection to the `/connections/browser/ws` endpoint of the Screenpipe engine [packages/browser-extension/dist/worker.js:9-16]().

#### Connection Lifecycle & Reconnect Policy
The extension implements an exponential backoff strategy for reconnections:
*   **Base Delay:** 500ms (`RECONNECT_BASE_MS`) [packages/browser-extension/src/worker.ts:30]().
*   **Max Delay:** 30,000ms (`RECONNECT_MAX_MS`) [packages/browser-extension/src/worker.ts:31]().
*   **Auth Failure Detection:** If the connection closes three times consecutively without ever reaching an `OPEN` state, the extension flags an authentication failure (`AUTH_FAIL_THRESHOLD`) [packages/browser-extension/src/worker.ts:33]() [packages/browser-extension/src/worker.ts:49]().
*   **Heartbeat:** A ping/pong mechanism runs every 20 seconds (`HEARTBEAT_INTERVAL_MS`) to ensure the connection is alive [packages/browser-extension/src/worker.ts:37]() [packages/browser-extension/src/worker.ts:190-204]().
*   **Health Checks:** The extension monitors the engine's health via `/health` and status via `/connections/browser/status` [packages/browser-extension/dist/worker.js:17-22]().

#### Data Flow: Agent to Tab
When an agent sends a request to the Screenpipe API, the following flow occurs:

1.  **API Request:** Agent calls `POST /connections/browser/eval` [crates/screenpipe-engine/src/routes/browser.rs:124-127]().
2.  **WebSocket Dispatch:** The Screenpipe engine forwards the `eval` payload to the connected extension via the WebSocket [crates/screenpipe-engine/src/routes/browser.rs:104-109]().
3.  **Tab Selection:** The extension identifies the target tab using a URL substring filter in `findTab(urlPattern)` or defaults to the active tab [packages/browser-extension/src/worker.ts:216-232]().
4.  **JS Execution:** The extension uses `chrome.scripting.executeScript` to run the code in the tab context [packages/browser-extension/src/worker.ts:233-245]().
5.  **Result Return:** The result of the execution is serialized and sent back through the WebSocket to the engine [packages/browser-extension/src/worker.ts:183-189]().

### System Interaction Diagram

This diagram maps the natural language flow to specific code entities across the extension and the Rust backend.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent / Pipe"
    participant Engine as "browser_eval_handler (crates/screenpipe-engine/src/routes/browser.rs)"
    participant Bridge as "BrowserBridge (crates/screenpipe-connect/src/connections/browser/bridge.rs)"
    participant Worker as "Service Worker (packages/browser-extension/src/worker.ts)"
    participant Tab as "Chrome Tab"

    Agent->>Engine: "POST /browser/eval"
    Engine->>Bridge: "call eval()"
    Bridge->>Worker: "WebSocket Message { action: 'eval', code: '...' }"
    Worker->>Worker: "findTab(urlPattern)"
    Worker->>Tab: "chrome.scripting.executeScript"
    Tab-->>Worker: "JSON Result"
    Worker-->>Bridge: "WebSocket Message { id, ok: true, result }"
    Bridge-->>Engine: "EvalResult"
    Engine-->>Agent: "HTTP 200 { success: true, result: ... }"
```
Sources: [packages/browser-extension/src/worker.ts:187-197](), [crates/screenpipe-engine/src/routes/browser.rs:124-171](), [crates/screenpipe-connect/src/connections/browser/bridge.rs:23-35]()

---

## Owned Browser

The Owned Browser is an isolated webview embedded directly into the chat layout [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:7-12](). It is managed as a native Tauri child `Webview` parented to the window hosting the `<BrowserSidebar />` [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:7-11]().

### Implementation: Embedded Native Webview
The Owned Browser uses a hybrid approach to visual integration:
1.  **Layout Synchronization:** The React component `BrowserSidebar` measures a placeholder div and pushes parent-local bounds to Rust via `owned_browser_set_bounds` [apps/screenpipe-app-tauri/components/browser-sidebar.tsx:7-12]().
2.  **Native Parenting:** Rust uses `Window::add_child` and `Webview::set_bounds` so the OS handles window movement without per-frame JS loops [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:9-11]().
3.  **IPC Bridge:** Since cross-origin pages (e.g., Wikipedia) lack `window.__TAURI__`, results are transported via `document.title` updates, which are observable from Rust via `on_document_title_changed` [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:18-24]().

### Cookie Inheritance (Session Sync)
To bypass login walls on authenticated sites (Gmail, GitHub), the Owned Browser implements lazy, per-navigation cookie sync from the user's real browser (Chrome, Brave, Edge, Arc) [apps/screenpipe-app-tauri/src-tauri/src/owned_browser_cookies.rs:7-19]().

*   **Platform Support:** macOS (Keychain decryption) and Windows (DPAPI decryption) [apps/screenpipe-app-tauri/src-tauri/src/owned_browser_cookies.rs:21-25]().
*   **Security Prompt:** Before copying cookies, the sidebar emits a `SESSION_ACCESS_REQUEST_EVENT` to ask for user permission [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:73-76]().
*   **V20 Block (Windows):** On Windows, cookies protected by "App-Bound Encryption" (v20) cannot be decrypted; the system detects this and notifies the user via `V20_COOKIE_BLOCK_EVENT` [apps/screenpipe-app-tauri/src-tauri/src/owned_browser_cookies.rs:115-124](), [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:80-81]().

### Owned Browser Integration Diagram

```mermaid
graph TD
    subgraph TauriFrontendReact["Tauri Frontend React"]
        BrowserSidebar["BrowserSidebar (apps/screenpipe-app-tauri/components/browser-sidebar.tsx)"]
        Placeholder["placeholderRef"]
        BrowserSidebar --> Placeholder
    end

    subgraph TauriBackendRust["Tauri Backend Rust"]
        OwnedWebviewHandle["OwnedWebviewHandle (crates/screenpipe-connect/src/connections/browser/owned.rs)"]
        CookiesForHost["cookies_for_host (apps/screenpipe-app-tauri/src-tauri/src/owned_browser_cookies.rs)"]
        BrowserRegistry["BrowserRegistry (crates/screenpipe-connect/src/connections/browser/mod.rs)"]
    end

    subgraph NativeLayer["Native Layer"]
        TauriWebview["Tauri Webview (label: 'owned-browser')"]
        OSKeychain["OS Keychain / DPAPI"]
    end

    BrowserSidebar -- "invoke('owned_browser_set_bounds')" --> OwnedWebviewHandle
    OwnedWebviewHandle -- "set_bounds()" --> TauriWebview
    BrowserRegistry -- "navigate(url)" --> OwnedWebviewHandle
    OwnedWebviewHandle -- "sync cookies" --> CookiesForHost
    CookiesForHost -- "decrypt" --> OSKeychain
    TauriWebview -- "document.title = marker + json" --> OwnedWebviewHandle
    OwnedWebviewHandle -- "EvalResult" --> BrowserRegistry
```
Sources: [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:50-95](), [apps/screenpipe-app-tauri/components/browser-sidebar.tsx:10-25](), [crates/screenpipe-connect/src/connections/browser/owned.rs:35-63](), [apps/screenpipe-app-tauri/src-tauri/src/owned_browser_cookies.rs:140-145]()

---

## Auth & Ownership Integration

### Token Management
*   **Extension Storage:** The extension reads the token from `chrome.storage.local` under `screenpipe_token` [packages/browser-extension/src/worker.ts:63-65]().
*   **WS URL:** The token is appended as a query parameter: `ws://127.0.0.1:3030/connections/browser/ws?token=...` [packages/browser-extension/dist/worker.js:10-16]().

### Navigation Ownership
The Owned Browser is a singleton webview shared by every chat and every background pipe. To prevent background tasks from interrupting the user's active chat, Screenpipe implements an ownership model [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:105-119]().

*   **Owner Tags:** Every navigation is tagged with an `owner` (the chat `conversationId` or `pipe:<name>`) [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:114-119]().
*   **Filtering:** The `BrowserSidebar` uses `isForeignNavigation` to drop events that belong to a different chat than the one currently on screen [apps/screenpipe-app-tauri/components/browser-sidebar.tsx:57-61](), [apps/screenpipe-app-tauri/lib/owned-browser-ownership.ts:73-89]().
*   **Session Matching:** Navigations are also matched against `agentSessionId` to ensure the chat's own agent process can drive the browser even if state lags [apps/screenpipe-app-tauri/components/browser-sidebar.tsx:74-80](), [apps/screenpipe-app-tauri/lib/owned-browser-ownership.ts:86]().

Sources: [apps/screenpipe-app-tauri/src-tauri/src/owned_browser.rs:105-119](), [packages/browser-extension/src/worker.ts:63-68](), [apps/screenpipe-app-tauri/components/browser-sidebar.tsx:57-80](), [apps/screenpipe-app-tauri/lib/owned-browser-ownership.ts:73-89]()

---

# Page: Enterprise SDK

# Enterprise SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/screenpipe-app-tauri/app/search/page.test.tsx](apps/screenpipe-app-tauri/app/search/page.test.tsx)
- [apps/screenpipe-app-tauri/app/search/page.tsx](apps/screenpipe-app-tauri/app/search/page.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/enterprise-license-prompt.test.tsx](apps/screenpipe-app-tauri/components/__tests__/enterprise-license-prompt.test.tsx)
- [apps/screenpipe-app-tauri/components/enterprise-license-prompt.tsx](apps/screenpipe-app-tauri/components/enterprise-license-prompt.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-transition.test.tsx](apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-transition.test.tsx)
- [apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-transition.tsx](apps/screenpipe-app-tauri/components/meeting-notes/meeting-summary-transition.tsx)
- [apps/screenpipe-app-tauri/components/settings/meeting-apps-picker.tsx](apps/screenpipe-app-tauri/components/settings/meeting-apps-picker.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/history-swipe-navigation.spec.ts](apps/screenpipe-app-tauri/e2e/specs/history-swipe-navigation.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/meeting-apps-picker.spec.ts](apps/screenpipe-app-tauri/e2e/specs/meeting-apps-picker.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/meeting-summary-recovery.spec.ts](apps/screenpipe-app-tauri/e2e/specs/meeting-summary-recovery.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/zz-enterprise-license-prompt.spec.ts](apps/screenpipe-app-tauri/e2e/specs/zz-enterprise-license-prompt.spec.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-enterprise-policy.test.tsx](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-enterprise-policy.test.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts](apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.lock](apps/screenpipe-app-tauri/src-tauri/Cargo.lock)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.toml](apps/screenpipe-app-tauri/src-tauri/Cargo.toml)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/policy.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/policy.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/headless.rs](apps/screenpipe-app-tauri/src-tauri/src/headless.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs](apps/screenpipe-app-tauri/src-tauri/src/shortcuts.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/first_responder.rs](apps/screenpipe-app-tauri/src-tauri/src/window/first_responder.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/focus.rs](apps/screenpipe-app-tauri/src-tauri/src/window/focus.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/gesture.rs](apps/screenpipe-app-tauri/src-tauri/src/window/gesture.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/mod.rs](apps/screenpipe-app-tauri/src-tauri/src/window/mod.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/panel.rs](apps/screenpipe-app-tauri/src-tauri/src/window/panel.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/window/show.rs](apps/screenpipe-app-tauri/src-tauri/src/window/show.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs](apps/screenpipe-app-tauri/src-tauri/src/windows_overlay.rs)
- [crates/screenpipe-audio/Cargo.toml](crates/screenpipe-audio/Cargo.toml)
- [crates/screenpipe-screen/Cargo.toml](crates/screenpipe-screen/Cargo.toml)
- [packages/sdk/Cargo.lock](packages/sdk/Cargo.lock)
- [packages/sdk/examples/tauri-app/src-tauri/Cargo.lock](packages/sdk/examples/tauri-app/src-tauri/Cargo.lock)

</details>



The `@screenpipe/sdk` is a commercial embedding toolkit for integrating Screenpipe recording into Electron, Swift, Tauri, and Node.js applications. Its documented scope includes screen recording, MP4 muxing, JPEG snapshots, and privacy filtering [packages/sdk/package.json:2-6](). The SDK package is excluded from the root Cargo workspace, so it is built and managed separately [Cargo.toml:5-15]().

This page covers the SDK’s recorder and session model, platform bindings, privacy controls, and the distinction between SDK capture capabilities and the desktop app’s enterprise policy layer.

Sources: [packages/sdk/package.json:2-6](), [Cargo.toml:5-15]()

## Architecture & Platform Support

The SDK is organized around `screenpipe-recorder`, a Rust orchestration crate intended to share recording logic between language bindings [packages/sdk/recorder-core/Cargo.toml:1-5](). Node.js and Electron integrate through `napi-rs` bindings [packages/sdk/Cargo.toml:1-5](); Tauri uses a native plugin that runs in the host application’s Tokio runtime [packages/sdk/tauri/rust/Cargo.toml:1-5](); and Swift integration is represented by a Swift package and native examples [packages/sdk/package.json:91-92]().

The repository’s desktop application also depends on Screenpipe capture, database, vault, and redaction crates. These are desktop-app dependencies and should not be confused with the SDK’s public surface [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:146-169]().

### System Component Topology

The diagram connects SDK-facing names to the Rust implementation entities and platform bindings [packages/sdk/Cargo.toml:39-46](), [packages/sdk/tauri/rust/Cargo.toml:17-20](), [packages/sdk/package.json:7-38]().

**SDK Entity Mapping: JS to Rust**

```mermaid
graph TD
    subgraph "JavaScript and TypeScript"
        JS_Rec["Recorder in index.js"]
        JS_Sess["createScreenpipeSession in session/index.js"]
        JS_Tauri["Tauri client in tauri/index.js"]
    end

    subgraph "Native and Rust"
        NAPI["napi-rs bindings"]
        Tauri_Plugin["screenpipe-tauri"]
        Core_Rec["screenpipe-recorder"]
        Capture_Engine["screenpipe-capture and screenpipe-screen"]
    end

    JS_Rec -->|"native calls"| NAPI
    JS_Sess -->|"session wrapper"| JS_Rec
    JS_Tauri -->|"Tauri invocation"| Tauri_Plugin
    NAPI -->|"instantiates"| Core_Rec
    Tauri_Plugin -->|"instantiates"| Core_Rec
    Core_Rec -->|"coordinates capture"| Capture_Engine
```

Sources: [packages/sdk/Cargo.toml:39-46](), [packages/sdk/tauri/rust/Cargo.toml:17-20](), [packages/sdk/package.json:7-38]()

### SDK and Desktop-App Boundaries

The SDK and desktop application share the broader Screenpipe capture ecosystem, but enterprise policy enforcement shown in the app code is an application-level mechanism. For example, the desktop hook models `recordingAllowed` and periodically refreshes enterprise policy; those facts do not establish that the SDK itself implements that control plane [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:43-58](), [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:87-95]().

**Natural-Language Concepts to Code Entities**

```mermaid
graph LR
    Capture["Embedded recording"] --> Recorder["Recorder"]
    SharedLogic["Shared Rust orchestration"] --> Core["screenpipe-recorder"]
    NodeApps["Node and Electron apps"] --> NAPI["napi-rs bindings"]
    TauriApps["Tauri apps"] --> Plugin["screenpipe-tauri"]
    ManagedRecording["Admin-controlled recording state"] --> PolicyHook["useEnterprisePolicyRuntime"]
    PolicyData["recordingAllowed policy field"] --> PolicyType["EnterprisePolicy"]
    Recorder --> Core
    NAPI --> Core
    Plugin --> Core
```

Sources: [packages/sdk/Cargo.toml:1-5](), [packages/sdk/recorder-core/Cargo.toml:1-5](), [packages/sdk/tauri/rust/Cargo.toml:1-5](), [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:43-58]()

## Recorder API & Session Management

The Rust `Recorder` coordinates capture and recording resources, including MP4 handles, filter state, and paired capture handles [packages/sdk/recorder-core/src/platform/recorder.rs:83-103](). The session wrapper exposes recorder lifecycle operations to the JavaScript-facing SDK [packages/sdk/package.json:7-38]().

### Key Functions and Classes

| Entity | Location | Role |
|---|---|---|
| `Recorder` | `packages/sdk/recorder-core/src/platform/recorder.rs` | Rust recording coordinator; owns MP4, filter, and paired-capture handles [packages/sdk/recorder-core/src/platform/recorder.rs:83-103](). |
| `FilterState` | `packages/sdk/recorder-core/src/platform/recorder.rs` | Cached state used for focus watching and window filtering [packages/sdk/recorder-core/src/platform/recorder.rs:139-143](). |
| `screenpipe-recorder` | `packages/sdk/recorder-core/` | Shared Rust capture logic consumed by the NAPI and Tauri integrations [packages/sdk/recorder-core/Cargo.toml:1-5](). |
| `RecordingHandle` | `packages/sdk/recorder-core/src/platform/recorder.rs` | Handle for platform UI hooks whose lifetime can extend beyond an individual monitor task [packages/sdk/recorder-core/src/platform/recorder.rs:98-101](). |
| `createScreenpipeSession` | `packages/sdk/session/index.js` | JavaScript session entry point that wraps recorder usage [packages/sdk/package.json:7-38](). |

Sources: [packages/sdk/recorder-core/src/platform/recorder.rs:83-103](), [packages/sdk/recorder-core/src/platform/recorder.rs:139-143](), [packages/sdk/recorder-core/Cargo.toml:1-5](), [packages/sdk/package.json:7-38]()

### Data Flow: Recording Lifecycle

The recorder’s paired-capture model associates screen frames with UI/accessibility events. The lifecycle starts the recording pipeline, repeatedly captures frames, applies filtering before encoding, and finalizes the FFmpeg process on stop [packages/sdk/recorder-core/src/platform/recorder.rs:27-47](), [packages/sdk/recorder-core/src/platform/recorder.rs:83-103]().

```mermaid
sequenceDiagram
    participant App as "Host application"
    participant SDK as "@screenpipe/sdk"
    participant Core as "screenpipe-recorder"
    participant Engine as "screenpipe-capture and screenpipe-screen"

    App->>SDK: "start()"
    SDK->>Core: "initialize pipeline"
    loop "Frame capture at TARGET_FPS"
        Core->>Engine: "capture_image()"
        Engine-->>Core: "frame data"
        alt "Frame passes filters"
            Core->>Core: "write_frame_to_ffmpeg()"
        else "Frame excluded"
            Core->>Core: "skip_frame()"
        end
    end
    App->>SDK: "stop()"
    SDK->>Core: "finish_ffmpeg_process()"
```

Sources: [packages/sdk/recorder-core/src/platform/recorder.rs:27-47](), [packages/sdk/recorder-core/src/platform/recorder.rs:83-103](), [packages/sdk/recorder-core/Cargo.toml:10-15]()

## Privacy Filters & Permission Handling

`FilterState` supports decisions about excluding a window or application from recording. The recorder’s background filter task re-evaluates the currently focused window on the configured polling interval [packages/sdk/recorder-core/src/platform/recorder.rs:49-53](). Runtime filter configuration includes `ignored_windows`, `included_windows`, and `ignored_urls`, applied through `set_filters` without requiring a recorder restart [packages/sdk/recorder-core/src/platform/recorder.rs:134-150]().

### Permission Management

The SDK uses accessibility support for window and UI inspection associated with filtering and metadata extraction [packages/sdk/Cargo.lock:9-19](). These capture permissions are distinct from the desktop app’s enterprise authorization flow. In the app, enterprise policy includes `recordingAllowed`, and the hook has separate timeouts for policy retrieval and native recording authorization [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:43-58](), [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:87-95]().

Sources: [packages/sdk/recorder-core/src/platform/recorder.rs:49-53](), [packages/sdk/recorder-core/src/platform/recorder.rs:134-150](), [packages/sdk/Cargo.lock:9-19](), [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:43-58](), [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:87-95]()

## Telemetry and Enterprise Controls

The desktop app contains an enterprise policy runtime with fields for managed settings, AI preset policy, update policy, and whether recording is allowed. The hook polls enterprise policy every five minutes; these are desktop-app behaviors and should not be treated as SDK telemetry or as proof that the SDK sends telemetry [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:43-58](), [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:87-95]().

| Desktop enterprise concept | Code entity | Scope |
|---|---|---|
| Recording authorization | `recordingAllowed` | Policy state represented by the desktop hook [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:43-58](). |
| Policy refresh | `POLL_INTERVAL_MS` | Five-minute policy polling interval [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:87-95](). |
| Update administration | `EnterpriseAppUpdatePolicy` | App policy type imported and normalized by the desktop hook [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:25-29](). |
| Authentication choice | `EnterpriseAuthenticationMethod` | Desktop hook supports account and license-key authentication states [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:35-41](). |

The SDK-specific telemetry contract, if enabled in a particular SDK distribution, is not established by the available source excerpts. Confirm its configuration and event schema from the SDK package implementation before relying on telemetry behavior.

Sources: [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:25-29](), [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:35-58](), [apps/screenpipe-app-tauri/lib/hooks/use-enterprise-policy.ts:87-95]()

## Multi-Platform Implementation

### Tauri Plugin

The Tauri integration is a native plugin that runs recording in the host app’s Tokio runtime, avoiding a Node.js bridge [packages/sdk/tauri/rust/Cargo.toml:1-5](), [packages/sdk/tauri/rust/Cargo.toml:17-20](). This is separate from the Screenpipe desktop application’s own Tauri crate and dependencies [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:31-45]().

Sources: [packages/sdk/tauri/rust/Cargo.toml:1-5](), [packages/sdk/tauri/rust/Cargo.toml:17-20](), [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:31-45]()

### Node.js (NAPI)

The Node.js SDK uses `napi-rs` bindings and provides platform-specific prebuilt binaries. Its package metadata specifies Node.js support and entry points for Electron main and preload contexts [packages/sdk/Cargo.toml:1-5](), [packages/sdk/package.json:7-25](), [packages/sdk/package.json:96-107]().

Sources: [packages/sdk/Cargo.toml:1-5](), [packages/sdk/package.json:7-25](), [packages/sdk/package.json:96-107]()

### Swift Integration

Swift integration is provided through the SDK’s Swift package definition and native examples, enabling macOS applications to use the Rust-based capture stack [packages/sdk/package.json:91-92]().

Sources: [packages/sdk/package.json:91-92]()

---

# Page: Release & Distribution

# Release & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/assert_windows_audio_rms.ps1](.github/scripts/assert_windows_audio_rms.ps1)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-test.yml](.github/workflows/e2e-test.yml)
- [.github/workflows/release-app.yml](.github/workflows/release-app.yml)
- [.github/workflows/release-cli.yml](.github/workflows/release-cli.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/test-frontend.yml](.github/workflows/test-frontend.yml)
- [.github/workflows/windows-integration-test.yml](.github/workflows/windows-integration-test.yml)
- [apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts](apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts)
- [crates/screenpipe-core/examples/pi-settings-migrate.rs](crates/screenpipe-core/examples/pi-settings-migrate.rs)

</details>



## Purpose and scope

This page gives a high-level map of how Screenpipe release workflows relate to the desktop app, CLI/MCP packages, enterprise Windows distribution, and release infrastructure. For build-system details, see [Build System](#7.2); for validation workflows, see [CI/CD Pipeline](#7.4). [The desktop release workflow is manually dispatchable and selects platform runners; the CLI workflow supports tag pushes and manual dispatch.]() [The workflows define these triggers and runner selections.]()

Sources: [.github/workflows/release-app.yml:10-30](), [.github/workflows/release-app.yml:125-144](), [.github/workflows/release-cli.yml:10-26]()

## Scope

The release channels are split by artifact and audience: the Tauri desktop application, CLI/MCP packages, and enterprise Windows deployment. Their workflows share a multi-platform build context, but use distinct triggers and publishing paths. See [Desktop App Release](#6.1), [CLI & MCP Release](#6.2), and [Enterprise Windows Release](#6.3) for channel-specific details. [The app workflow accepts a selected commit and validates its version against the app Cargo manifest and lockfile; the CLI workflow can be triggered by a `v*` tag or manual dispatch.]()

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-app.yml:58-94](), [.github/workflows/release-cli.yml:12-25]()

## Release Workflow Triggers

The app and CLI workflows use different release controls. The desktop workflow resolves and validates a release revision before proceeding; the CLI workflow is configured for version-tag pushes and manual runs, with optional smoke-only and npm-only modes. For channel-specific trigger and publishing behavior, see [Desktop App Release](#6.1) and [CLI & MCP Release](#6.2). [.github/workflows/release-app.yml:11-30]() [.github/workflows/release-cli.yml:12-25]()

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-cli.yml:12-25]()

### Release routing at a glance

**Diagram: Release workflow entry points and code entities**

```mermaid
flowchart LR
    Manual["workflow_dispatch"] --> AppWorkflow[".github/workflows/release-app.yml"]
    AppWorkflow --> Resolve["check_commit / Resolve and validate release revision"]
    Resolve --> AppVersion["apps/screenpipe-app-tauri/src-tauri/Cargo.toml"]
    Resolve --> AppLock["apps/screenpipe-app-tauri/src-tauri/Cargo.lock"]
    AppWorkflow --> RunnerSelect["Select release runners"]
    RunnerSelect --> AppBuild["Platform-specific desktop build jobs"]

    Tag["refs/tags/v*"] --> CliWorkflow[".github/workflows/release-cli.yml"]
    CliManual["workflow_dispatch: smoke_only / npm_only"] --> CliWorkflow
    CliWorkflow --> CliCheck["check_commit"]
    CliCheck --> CliBuild["build-macos / build-windows / build-linux"]
    CliBuild --> CliPublish["publish-npm / release"]
```

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-app.yml:38-53](), [.github/workflows/release-app.yml:58-94](), [.github/workflows/release-app.yml:125-144](), [.github/workflows/release-cli.yml:12-25](), [.github/workflows/release-cli.yml:38-74](), [.github/workflows/release-cli.yml:76-84]()

### Desktop app release

The desktop workflow supports manual release dispatch, optional commit and version inputs, community-testing selection, runner selection, and dry-run mode. Its initial checks resolve the requested commit and verify the app version before platform build jobs are selected. For packaging, signing, and distribution details, see [Desktop App Release](#6.1). [.github/workflows/release-app.yml:11-30]() [.github/workflows/release-app.yml:58-94]() [.github/workflows/release-app.yml:125-144]()

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-app.yml:58-94](), [.github/workflows/release-app.yml:125-144]()

**Diagram: Desktop release control flow**

```mermaid
flowchart TD
    Dispatch["workflow_dispatch"] --> Inputs["commit_hash / version / needs_testing / force_github_runners / dry_run"]
    Inputs --> Check["check_commit"]
    Check --> Resolve["Resolve and validate release revision"]
    Resolve --> VersionCheck["Cargo.toml version matches Cargo.lock"]
    VersionCheck --> Select["Select release runners"]
    Select --> Targets["macOS ARM64 / macOS x64 / Windows / Linux"]
    Targets --> Publish["Release artifact path"]
```

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-app.yml:38-53](), [.github/workflows/release-app.yml:58-94](), [.github/workflows/release-app.yml:125-144]()

### CLI & MCP release

The CLI workflow runs for `v*` tag pushes or manual dispatch. Its manual inputs can constrain a run to Windows launch-smoke checks or npm package publication without updating the rolling GitHub CLI release. The workflow defines macOS build targets in the shown build job; see [CLI & MCP Release](#6.2) for the full platform matrix and publishing flow. [.github/workflows/release-cli.yml:12-25]() [.github/workflows/release-cli.yml:76-84]()

Sources: [.github/workflows/release-cli.yml:12-25](), [.github/workflows/release-cli.yml:76-84]()

**Diagram: CLI release workflow entities**

```mermaid
flowchart LR
    TagPush["push: tags v*"] --> Workflow[".github/workflows/release-cli.yml"]
    Manual["workflow_dispatch"] --> Options["smoke_only / npm_only"]
    Options --> Workflow
    Workflow --> Check["check_commit"]
    Check --> Mac["build-macos"]
    Mac --> Targets["x86_64-apple-darwin / aarch64-apple-darwin"]
    Mac --> Engine["screenpipe-engine"]
    Engine --> Symbols["Sentry debug-files upload"]
    Workflow --> Npm["publish-npm"]
    Workflow --> Github["GitHub release"]
```

Sources: [.github/workflows/release-cli.yml:12-25](), [.github/workflows/release-cli.yml:38-74](), [.github/workflows/release-cli.yml:76-84](), [.github/workflows/release-cli.yml:135-157]()

## Enterprise Windows Release

Enterprise Windows distribution is a separate release channel in this wiki’s release map. It complements the general desktop and CLI channels with organization-focused deployment. For workflow triggers, signing, packaging, and deployment details, see [Enterprise Windows Release](#6.3).

Sources: [.github/workflows/release-app.yml:8-30](), [.github/workflows/release-cli.yml:10-25]()

## Distribution Channels & Release Infrastructure

The release workflows connect platform builds to their respective distribution and operational services. The app workflow exposes Cloudflare R2-related release context in its header and identifies R2-based releases in its draft job; the CLI workflow sets up a shared R2 compile cache and uploads debug symbols to Sentry. For the infrastructure and channel inventory, see [Distribution Channels & Release Infrastructure](#6.4). [.github/workflows/release-app.yml:5-8]() [.github/workflows/release-app.yml:146-160]() [.github/workflows/release-cli.yml:98-107]() [.github/workflows/release-cli.yml:151-157]()

Sources: [.github/workflows/release-app.yml:5-8](), [.github/workflows/release-app.yml:146-160](), [.github/workflows/release-cli.yml:98-107](), [.github/workflows/release-cli.yml:151-157]()

## Release and validation relationship

Release workflows build and distribute artifacts; CI and integration workflows provide separate validation paths. The Rust CI workflow runs workspace tests on Ubuntu and has Windows-specific test jobs; E2E and Windows integration workflows are independently configured. See [CI/CD Pipeline](#7.4) for validation workflow details. [.github/workflows/ci.yml:9-23]() [.github/workflows/e2e-test.yml:5-18]() [.github/workflows/windows-integration-test.yml:5-15]()

Sources: [.github/workflows/ci.yml:9-23](), [.github/workflows/e2e-test.yml:5-18](), [.github/workflows/windows-integration-test.yml:5-15]()

---

# Page: Desktop App Release

# Desktop App Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/assert_windows_audio_rms.ps1](.github/scripts/assert_windows_audio_rms.ps1)
- [.github/scripts/release-workflows.test.ts](.github/scripts/release-workflows.test.ts)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-test.yml](.github/workflows/e2e-test.yml)
- [.github/workflows/release-app.yml](.github/workflows/release-app.yml)
- [.github/workflows/release-cli.yml](.github/workflows/release-cli.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/test-frontend.yml](.github/workflows/test-frontend.yml)
- [.github/workflows/test-release-workflows.yml](.github/workflows/test-release-workflows.yml)
- [.github/workflows/windows-integration-test.yml](.github/workflows/windows-integration-test.yml)
- [apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts](apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts)
- [apps/screenpipe-app-tauri/src-tauri/src/acquisition_handoff.rs](apps/screenpipe-app-tauri/src-tauri/src/acquisition_handoff.rs)
- [apps/screenpipe-app-tauri/src-tauri/tauri.beta.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.beta.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.linux.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.linux.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.macos.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.macos.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh](apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh)
- [crates/screenpipe-core/examples/pi-settings-migrate.rs](crates/screenpipe-core/examples/pi-settings-migrate.rs)
- [docs/macos-acquisition-handoff.md](docs/macos-acquisition-handoff.md)
- [infra/release-artifact-uploader/src/index.js](infra/release-artifact-uploader/src/index.js)
- [infra/release-artifact-uploader/src/index.test.js](infra/release-artifact-uploader/src/index.test.js)
- [scripts/package-attribution-carrier.py](scripts/package-attribution-carrier.py)
- [scripts/test_attribution_carrier.py](scripts/test_attribution_carrier.py)
- [scripts/test_windows_browser_ads.ps1](scripts/test_windows_browser_ads.ps1)

</details>



## Purpose and scope

This page describes the desktop-release workflow and the Tauri configuration variants visible in the supplied repository excerpts. The workflow excerpt shows release revision validation, release-message gating, runner selection, and a draft placeholder; the supplied configuration files show packaging targets, updater settings, and platform-specific bundle options. [.github/workflows/release-app.yml:8-160](), [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:1-127](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:1-137]()

Sources: [.github/workflows/release-app.yml:8-160](), [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:1-127](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:1-137]()

---

## Workflow Overview

The release workflow is named `Release App`. In the shown excerpt, it can be started manually with `workflow_dispatch`; its inputs include an optional commit hash and version, a testing flag, a runner override, and `dry_run`. Concurrency is grouped by event name and requested commit (or the triggering SHA), with in-progress runs cancelled when a newer run enters the same group. [.github/workflows/release-app.yml:8-33]()

The visible `check_commit` job resolves and validates the requested revision, determines release and test flags from its commit message or workflow input, and selects runner labels. A `draft` job is gated on manual dispatch or the `should_release` output; its visible step is a placeholder stating that R2-based releases do not create a CN draft. [.github/workflows/release-app.yml:38-53](), [.github/workflows/release-app.yml:54-160]()

**Diagram: Visible release-app.yml decision path**

```mermaid
flowchart TD
    A["workflow_dispatch"] --> B["check_commit"]
    B --> C["Resolve and validate release revision"]
    C --> D["Determine should_release and should_test"]
    C --> E["Select release runners"]
    D --> F{"Manual dispatch or should_release"}
    F -->| "yes" | G["draft placeholder"]
    F -->| "no" | H["No draft job"]
```

Sources: [.github/workflows/release-app.yml:10-30](), [.github/workflows/release-app.yml:38-53](), [.github/workflows/release-app.yml:54-160]()

---

## Release Gating & Runner Selection

### Revision validation and release flags

`check_commit` accepts the requested SHA from the `commit_hash` input or the triggering SHA. The shown validation requires a full 40-character hexadecimal SHA, resolves it as a commit, and rejects it unless it is an ancestor of `origin/main`. It reads the app version from `apps/screenpipe-app-tauri/src-tauri/Cargo.toml`, compares it with the app’s entry in `Cargo.lock`, and checks an optional requested version against the manifest version. [.github/workflows/release-app.yml:54-94]()

The workflow examines the first line of the resolved commit message. A message beginning with `Bump app` or `release-app` sets `should_release=true`; a message beginning with `release-app-publish` sets `should_publish=true`. The shown logic also derives `should_test` from release-prefixed commit messages or, otherwise, the `needs_testing` dispatch input. The excerpt exposes `should_publish` as a step output, but does not show it among the `check_commit` job outputs. [.github/workflows/release-app.yml:95-123](), [.github/workflows/release-app.yml:44-53]()

| Input or commit-message condition | Visible behavior |
|---|---|
| `commit_hash` omitted | Use the triggering SHA as the requested revision. |
| SHA is not a full 40-character hexadecimal value | Fail revision validation. |
| Revision is not an ancestor of `origin/main` | Fail revision validation. |
| Manifest and lockfile app versions differ | Fail revision validation. |
| Optional `version` differs from the manifest version | Fail revision validation. |
| First commit-message line begins with `Bump app` or `release-app` | Set `should_release=true`. |
| First commit-message line begins with `release-app-publish` | Set `should_publish=true`. |
| Manual run without a matching release-message branch | Use `needs_testing` for `should_test`. |

Sources: [.github/workflows/release-app.yml:54-123]()

### Runner selection

The `force_github_runners` input selects GitHub-hosted runner labels when true. Otherwise, the workflow selects named `screenpipe-release-*` runner labels for each platform and architecture. The selected labels are exported as job outputs for later jobs. [.github/workflows/release-app.yml:44-53](), [.github/workflows/release-app.yml:125-144]()

| Build target class | GitHub-hosted label when forced | Default self-hosted label |
|---|---|---|
| macOS ARM | `macos-latest` | `screenpipe-release-macos-arm64` |
| macOS x64 | `macos-26` | `screenpipe-release-macos-x64` |
| Windows | `windows-2022` | `screenpipe-release-windows` |
| Windows ARM | `windows-11-arm` | `screenpipe-release-windows-arm64` |
| Linux | `ubuntu-24.04` | `screenpipe-release-linux` |

Sources: [.github/workflows/release-app.yml:125-144]()

The visible excerpt does not show the downstream build jobs or their exact matrix, so the runner labels above should not be treated as proof of which Tauri targets are actually built in a particular run. [.github/workflows/release-app.yml:125-160]()

Sources: [.github/workflows/release-app.yml:125-160]()

---

## Build Configuration and Tauri Bundle Targets

The supplied Tauri configurations declare the desktop bundle targets `app`, `dmg`, `deb`, `appimage`, and `nsis` in the production and enterprise configurations. The base `tauri.conf.json` declares the same targets, uses development icons, and has no external binary configured; the production and enterprise configurations list `bun` as an external binary. [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:11-41](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:11-43](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:11-43]()

| Configuration | Product identity | Build command / frontend | Bundle and updater characteristics |
|---|---|---|---|
| `tauri.conf.json` | `screenpipe`, `screenpi.pe` | `bun run build`; frontend at `../out`; development URL `http://localhost:1420` | Development icon set; updater endpoints empty and updater public key empty. |
| `tauri.prod.conf.json` | `screenpipe`, `screenpi.pe` | `bun run build:production`; frontend at `../out` | Creates updater artifacts; stable updater endpoint; production icons and `bun` external binary. |
| `tauri.enterprise.conf.json` | `screenpipe enterprise`, `screenpi.pe.enterprise` | `bun run build:production`; frontend at `../out` | Creates updater artifacts; enterprise updater endpoint; enterprise NSIS options and `bun` external binary. |

Sources: [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:3-25](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:3-27](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:3-27](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:57-64](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:68-75]()

**Diagram: Tauri configuration names mapped to release identities**

```mermaid
flowchart LR
    A["tauri.conf.json"] --> A1["screenpipe"]
    A1 --> A2["identifier screenpi.pe"]
    A --> A3["development updater endpoints empty"]

    B["tauri.prod.conf.json"] --> B1["screenpipe"]
    B1 --> B2["identifier screenpi.pe"]
    B --> B3["stable updater endpoint"]

    C["tauri.enterprise.conf.json"] --> C1["screenpipe enterprise"]
    C1 --> C2["identifier screenpi.pe.enterprise"]
    C --> C3["enterprise updater endpoint"]
```

Sources: [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:3-4](), [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:51-54](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:3-4](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:57-64](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:3-4](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:68-75]()

Sources: [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:1-127](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:1-137](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:1-148]()

---

## macOS Signing and Notarization

The supplied production and enterprise configuration files set the macOS entitlements path to `entitlements.plist` and enable `hardenedRuntime`. The base configuration also enables the hardened runtime and references the same entitlements file. These configuration settings establish bundle requirements, but the supplied workflow excerpt does not show the macOS signing or notarization steps, credentials, or commands. [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:42-45](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:45-48](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:45-48](), [.github/workflows/release-app.yml:1-162]()

Sources: [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:42-45](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:45-48](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:45-48](), [.github/workflows/release-app.yml:1-162]()

---

## Windows Packaging and Signing

The production configuration specifies a Windows `signCommand` that invokes `sign-ssl.ps1` through PowerShell. The supplied Windows-specific configuration selects NSIS as its target and configures installer artwork, `windows/hooks.nsh`, and zlib compression. It also lists Windows resources to include, such as FFmpeg binaries and libraries, ONNX Runtime DLLs, Vulkan runtime licensing information, OpenBLAS DLLs, and Visual C++ redistributable DLLs. [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:49-51](), [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:2-30]()

The enterprise configuration adds NSIS options for both install modes, an enterprise installer template, installer artwork, and hooks; it sets WebView installation mode to `skip`. The shown workflow excerpt does not include the Windows signing job or the implementation of `sign-ssl.ps1`, so it does not establish the signing provider or certificate-handling procedure. [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:49-62](), [.github/workflows/release-app.yml:1-162]()

`windows/hooks.nsh` defines `SCREENPIPE_USER_MAIN_BINARY` as `sp-desktop.exe` and includes NSIS macros for bounded DER TLV parsing and acquisition-filename validation. These are installer-hook behaviors; the supplied excerpt does not show the full hook file or enough context to characterize all installer decisions. [apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh:5-19](), [apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh:91-108]()

Sources: [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:49-51](), [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:2-30](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:49-62](), [apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh:5-19](), [apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh:91-108](), [.github/workflows/release-app.yml:1-162]()

---

## Linux AppImage and Distribution

The supplied production and enterprise configurations include `appimage` among the Tauri bundle targets. The available workflow excerpt ends before any Linux build or post-processing steps, and the supplied file excerpts do not show an AppImage repacking script or a release-artifact upload implementation. Accordingly, this page cannot specify the Linux repacking procedure or the final artifact upload path from the visible evidence. [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:19-27](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:19-27](), [.github/workflows/release-app.yml:1-162]()

The `draft` job’s visible placeholder says that R2-based releases do not create a CN draft. This identifies R2 as part of the release approach but does not, in the shown lines, specify bucket names, object keys, upload credentials, or how the desktop updater obtains release metadata. [.github/workflows/release-app.yml:146-160]()

Sources: [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:19-27](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:19-27](), [.github/workflows/release-app.yml:146-160]()

---

## Tauri Configuration Variants

The Tauri configuration variants separate development defaults, stable production settings, enterprise identity and installer behavior, and Windows-specific packaging. The supplied file excerpts also identify beta and macOS/Linux configuration files as present in the repository, but do not include their contents; their detailed settings therefore cannot be documented here. [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:1-127](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:1-137](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:1-148](), [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:1-32]()

- **`tauri.conf.json`** is the base configuration. It uses the development frontend build command, development icon paths, empty updater endpoints, and no external binary. [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:3-25](), [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:26-45](), [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:51-54]()
- **`tauri.prod.conf.json`** uses the production frontend build command and production icon paths, enables updater artifacts, declares `bun` as an external binary, and configures the stable updater endpoint. [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:5-27](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:29-48](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:57-64]()
- **`tauri.enterprise.conf.json`** uses the enterprise product name and identifier, the enterprise updater endpoint, and customized NSIS settings. Its Windows configuration includes an installer template and hooks and skips WebView installation. [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:3-27](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:49-62](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:68-75]()
- **`tauri.windows.conf.json`** selects the NSIS target and declares Windows installer assets and runtime resources. [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:2-30]()

All three full configurations shown declare the same base bundle targets (`app`, `dmg`, `deb`, `appimage`, and `nsis`) and share the product’s general metadata and frontend output location, while differing in build command, identity, icons, updater, and platform options. [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:5-24](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:5-24](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:5-24]()

Sources: [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:1-127](), [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:1-137](), [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:1-148](), [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:1-32]()

---

## Release Data Flow

The visible workflow begins with revision resolution and validation in `check_commit`, then exposes release eligibility and runner-selection outputs. The visible `draft` job checks whether the event is a manual dispatch or the release gate passed, and its only shown action is a placeholder for the R2-based release approach. The supplied excerpt does not show the later platform build, signing, notarization, AppImage repacking, or artifact-upload jobs. [.github/workflows/release-app.yml:38-53](), [.github/workflows/release-app.yml:54-160]()

**Diagram: Release workflow entities visible in the supplied excerpt**

```mermaid
flowchart LR
    A["workflow_dispatch inputs"] --> B["check_commit"]
    B --> C["resolve-release"]
    C --> D["release_sha"]
    C --> E["release_version"]
    B --> F["steps.check"]
    F --> G["should_release"]
    B --> H["check-runner"]
    H --> I["macos_arm_runner"]
    H --> J["macos_x64_runner"]
    H --> K["windows_runner"]
    H --> L["windows_arm_runner"]
    H --> M["linux_runner"]
    G --> N["draft"]
    N --> O["R2-based releases - no CN draft"]
```

Sources: [.github/workflows/release-app.yml:10-30](), [.github/workflows/release-app.yml:38-53](), [.github/workflows/release-app.yml:54-160]()

Sources: [.github/workflows/release-app.yml:38-160]()

---

# Page: CLI & MCP Release

# CLI & MCP Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/assert_windows_audio_rms.ps1](.github/scripts/assert_windows_audio_rms.ps1)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-test.yml](.github/workflows/e2e-test.yml)
- [.github/workflows/release-app.yml](.github/workflows/release-app.yml)
- [.github/workflows/release-cli.yml](.github/workflows/release-cli.yml)
- [.github/workflows/release-mcp.yml](.github/workflows/release-mcp.yml)
- [.github/workflows/sdk-release.yml](.github/workflows/sdk-release.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/test-frontend.yml](.github/workflows/test-frontend.yml)
- [.github/workflows/test-mcp.yml](.github/workflows/test-mcp.yml)
- [.github/workflows/windows-integration-test.yml](.github/workflows/windows-integration-test.yml)
- [apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts](apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts)
- [crates/screenpipe-core/examples/pi-settings-migrate.rs](crates/screenpipe-core/examples/pi-settings-migrate.rs)
- [packages/screenpipe-mcp/.gitignore](packages/screenpipe-mcp/.gitignore)
- [packages/screenpipe-mcp/RELEASE.md](packages/screenpipe-mcp/RELEASE.md)
- [packages/screenpipe-mcp/bun.lock](packages/screenpipe-mcp/bun.lock)
- [packages/screenpipe-mcp/manifest.json](packages/screenpipe-mcp/manifest.json)
- [packages/screenpipe-mcp/package.json](packages/screenpipe-mcp/package.json)
- [packages/screenpipe-mcp/plugins/screenpipe-cloud/README.md](packages/screenpipe-mcp/plugins/screenpipe-cloud/README.md)
- [packages/screenpipe-mcp/plugins/screenpipe-cloud/SUBMISSION.md](packages/screenpipe-mcp/plugins/screenpipe-cloud/SUBMISSION.md)
- [packages/screenpipe-mcp/plugins/screenpipe-cloud/mcp.json](packages/screenpipe-mcp/plugins/screenpipe-cloud/mcp.json)
- [packages/screenpipe-mcp/scripts/assert-pack-contents.js](packages/screenpipe-mcp/scripts/assert-pack-contents.js)
- [packages/screenpipe-mcp/server.json](packages/screenpipe-mcp/server.json)
- [packages/screenpipe-mcp/src/export-video.test.ts](packages/screenpipe-mcp/src/export-video.test.ts)
- [packages/screenpipe-mcp/src/pack-contents.test.ts](packages/screenpipe-mcp/src/pack-contents.test.ts)
- [packages/screenpipe-mcp/src/stdio-startup.test.ts](packages/screenpipe-mcp/src/stdio-startup.test.ts)

</details>



This page documents the release workflows for the `screenpipe` CLI and `screenpipe-mcp`. It covers their triggers, the CLI’s visible build setup, MCP package validation and publication steps, and the relationship between workflow jobs and release artifacts. Details below are limited to the supplied workflow lines; later workflow steps are not described. [.github/workflows/release-cli.yml:10-168]() [.github/workflows/release-mcp.yml:1-149]()

Sources: [.github/workflows/release-cli.yml:10-168]() [.github/workflows/release-mcp.yml:1-149]()

---

## Workflow Overview

The CLI workflow, `Release CLI`, is triggered by a push to a `v*` tag or a manual dispatch. Manual dispatch offers `smoke_only` and `npm_only` inputs. Its concurrency group is keyed by workflow and ref, and releases are serialized rather than canceled when another run starts [.github/workflows/release-cli.yml:10-30]().

The MCP workflow, `Release MCP`, is triggered by a push to an `mcp-v*` tag or a manual dispatch. Its `allow_already_published` input is intended for rerunning registry, installer-bundle, or GitHub-release steps after a partial failure; the workflow warns that this does not change the npm registry. It also serializes runs [.github/workflows/release-mcp.yml:1-17]().

**Job dependency diagram: CLI workflow, as visible in the supplied lines**

```mermaid
graph TD
    check_commit["check_commit"]
    build_macos["build-macos"]
    build_windows["build-windows"]
    build_linux["build-linux"]
    publish_npm["publish-npm"]
    release["release"]

    check_commit --> build_macos
    check_commit --> build_windows
    check_commit --> build_linux
    build_macos --> publish_npm
    build_windows --> publish_npm
    build_linux --> publish_npm
    build_macos --> release
    build_windows --> release
    build_linux --> release
```

The supplied excerpt defines `check_commit` and the beginning of `build-macos`; it does not show the downstream jobs or their dependency declarations. The remaining nodes and edges above reflect the existing page’s description, but cannot be verified from the supplied CLI workflow lines. [.github/workflows/release-cli.yml:38-168]()

Sources: [.github/workflows/release-cli.yml:38-168]()

**Job diagram: MCP workflow**

```mermaid
graph TD
    publish["publish"]
    checkout["actions/checkout@v4"]
    node["Setup Node.js"]
    bun["Setup Bun"]
    auth["Authenticate to npm"]
    install["bun install --frozen-lockfile"]
    checks["typecheck and test"]
    pack["Verify tarball"]
    installers["Build installable MCP packages"]
    bundle_check["Verify mcpb bundle"]
    npm_publish["Publish to npm"]
    version_sync["Sync server.json version"]
    publish --> checkout --> node --> bun --> auth --> install --> checks --> pack --> installers --> bundle_check --> npm_publish --> version_sync
```

The MCP workflow defines one `publish` job. The diagram shows the sequence of steps visible in the supplied excerpt; subsequent registry-publishing and release steps are outside the excerpt. [.github/workflows/release-mcp.yml:26-29]() [.github/workflows/release-mcp.yml:30-149]()

Sources: [.github/workflows/release-mcp.yml:26-29]() [.github/workflows/release-mcp.yml:30-149]()

---

## Triggers and Gatekeeping

### CLI Release Triggers

`release-cli.yml` declares tag-push and manual-dispatch triggers. Its `check_commit` job checks out two commits and exposes a `should_release` output [.github/workflows/release-cli.yml:12-16]() [.github/workflows/release-cli.yml:38-46]().

| Trigger or condition | Gate behavior |
|---|---|
| Manual `workflow_dispatch` | Sets `should_release=true` and exits the check step [.github/workflows/release-cli.yml:47-54]() |
| Push to a `v*` tag | Sets `should_release=true` and exits the check step [.github/workflows/release-cli.yml:56-60]() |
| Branch push | Checks the latest commit message for `release-app`, `release-cli`, `Bump app to v`, or `Bump CLI to v`; a match sets `should_release=true`, otherwise `false` [.github/workflows/release-cli.yml:62-74]() |

The workflow also accepts `smoke_only`, described as a Windows launch-smoke-only run that skips macOS/Linux builds, EV signing, Sentry symbols, npm publishing, and the GitHub release. The `npm_only` input is described as building and publishing npm packages without creating or updating the rolling GitHub CLI release. [.github/workflows/release-cli.yml:16-25]()

### MCP Release Triggers

`release-mcp.yml` runs on `mcp-v*` tag pushes and manual dispatch. It has no separate commit-gate job in the supplied excerpt; the `publish` job is declared directly. The `allow_already_published` input supports a rerun when the npm version already exists, with the stated purpose of rerunning subsequent release work without changing npm. [.github/workflows/release-mcp.yml:3-12]() [.github/workflows/release-mcp.yml:26-29]()

Sources: [.github/workflows/release-cli.yml:12-74]() [.github/workflows/release-mcp.yml:3-29]()

---

## Platform Build Jobs (CLI)

### macOS

The visible `build-macos` job runs on `macos-latest` and uses a matrix for `x86_64-apple-darwin` and `aarch64-apple-darwin`. It sets up stable Rust for the selected target, configures the shared R2 `sccache` action, caches Homebrew packages, and installs `ffmpeg` and `pkg-config`. [.github/workflows/release-cli.yml:76-124]()

The build step enables `metal,redact-onnx-coreml` for x86_64 and adds `parakeet-mlx,rfdetr-mlx` for Apple Silicon. For the aarch64 build it sets `CFLAGS` and `CXXFLAGS` to use `-mcpu=apple-m1 -U__ARM_FEATURE_MATMUL_INT8`. The visible workflow then uploads debug symbols to the Sentry `screenpipe-cli` project and begins a codesigning step. The excerpt ends during codesigning, so it does not establish the later signing or notarization sequence. [.github/workflows/release-cli.yml:135-168]()

Sources: [.github/workflows/release-cli.yml:76-168]()

### Windows

The supplied `release-cli.yml` excerpt does not include the Windows build job. The workflow’s `smoke_only` input description states that a smoke-only run builds the Windows CLI package and runs native and Intel SDE non-AVX2 probes, while skipping macOS/Linux builds, EV signing, Sentry symbols, npm publishing, and the GitHub release. Detailed Windows build, packaging, signing, and test steps cannot be established from the supplied lines. [.github/workflows/release-cli.yml:16-20]()

Sources: [.github/workflows/release-cli.yml:16-20]()

### Linux

The supplied `release-cli.yml` excerpt does not include the Linux build job. The `smoke_only` input description says that smoke-only dispatch skips Linux builds. Runner configuration, dependencies, compilation settings, and artifact format are not visible in the provided lines. [.github/workflows/release-cli.yml:16-20]()

Sources: [.github/workflows/release-cli.yml:16-20]()

---

## Data Flow: Build to Distribution

This diagram connects the named release workflows and package entities to their roles. The visible CLI excerpt establishes the `screenpipe-engine` binary build and Sentry symbol-upload step. The MCP excerpt establishes package checks, installer construction, npm publication, and version synchronization. Later CLI publication and MCP registry/release steps are not shown in the supplied excerpts. [.github/workflows/release-cli.yml:135-157]() [.github/workflows/release-mcp.yml:64-149]() [packages/screenpipe-mcp/package.json:1-22]() [packages/screenpipe-mcp/server.json:1-22]()

```mermaid
graph TD
    subgraph "CLI_Code_Entities"
        engine["screenpipe-engine --bin screenpipe"]
        sentry_step["Upload debug symbols to Sentry"]
    end

    subgraph "MCP_Code_Entities"
        package_json["packages/screenpipe-mcp/package.json"]
        server_json["packages/screenpipe-mcp/server.json"]
        build_script["build:installers"]
        verify_script["verify:pack"]
    end

    subgraph "Release_Operations"
        cli_binary["Platform-targeted CLI build"]
        sentry_project["Sentry project screenpipe-cli"]
        tarball_check["npm run verify:pack"]
        installer["screenpipe-mcp.mcpb"]
        npm_registry["npm publish --access public"]
        server_version["server.json version synchronization"]
    end

    engine --> cli_binary
    cli_binary --> sentry_step
    sentry_step --> sentry_project
    package_json --> tarball_check
    verify_script --> tarball_check
    package_json --> build_script
    build_script --> installer
    package_json --> npm_registry
    package_json --> server_version
    server_json --> server_version
```

Sources: [.github/workflows/release-cli.yml:135-157]() [.github/workflows/release-mcp.yml:64-149]() [packages/screenpipe-mcp/package.json:1-22]() [packages/screenpipe-mcp/server.json:1-22]()

---

## Telemetry and Distribution Context

The supplied release excerpts show CLI debug-symbol upload to the Sentry organization and `screenpipe-cli` project. They do not show telemetry-context or analytics implementation, so telemetry behavior and machine identity are outside the evidence available for this page. [.github/workflows/release-cli.yml:151-157]()

Sources: [.github/workflows/release-cli.yml:151-157]()

### Resource Monitoring Flow

The supplied workflow excerpts do not show `ResourceMonitor`, `TelemetryContext`, or resource-monitoring behavior. Those implementation details cannot be documented from the provided release files.

Sources: [.github/workflows/release-cli.yml:1-168]() [.github/workflows/release-mcp.yml:1-149]()

---

## Release Publication

### CLI npm Multi-Package Strategy

The `npm_only` input describes a mode that builds and publishes npm packages without creating or updating the rolling GitHub CLI release. The supplied excerpt ends before the npm jobs and package-version handling, so the package names, version updates, and exact publish sequence are not verifiable here. [.github/workflows/release-cli.yml:16-25]()

Sources: [.github/workflows/release-cli.yml:16-25]()

### CLI GitHub Releases

The `smoke_only` input description says that the smoke-only path skips the GitHub release. The supplied CLI excerpt does not show the release job or its tag and asset operations, so its rolling-release naming and upload behavior cannot be confirmed from the available lines. [.github/workflows/release-cli.yml:16-20]()

Sources: [.github/workflows/release-cli.yml:16-20]()

### MCP npm Publishing

The MCP `publish` job checks out the repository, sets up Node.js 20 and Bun, and authenticates to npm with `NPM_TOKEN`. The authentication step rejects an empty or suspiciously short token, writes npm configuration, and validates credentials with `npm whoami`. [.github/workflows/release-mcp.yml:26-53]()

The job installs dependencies in `packages/screenpipe-mcp`, runs `bun run typecheck` and `bun run test`, copies the repository license into the package directory, and runs `npm run verify:pack` before publication. It then builds installable MCP packages with `bun run build:installers` and copies `installers/screenpipe-local.mcpb` to `screenpipe-mcp.mcpb`. [.github/workflows/release-mcp.yml:54-86]()

Before npm publishing, the workflow inspects the `.mcpb` archive and fails if it does not contain `SCREENPIPE_TEAM_API_URL`. It checks whether the package version already exists on npm: by default, an existing version is an error; with `allow_already_published=true`, npm publication is skipped with a warning. Otherwise, it runs `npm publish --access public`. [.github/workflows/release-mcp.yml:87-131]()

The package manifest identifies the npm package as `screenpipe-mcp`, currently at version `0.20.4`, with `dist/index.js` as its main entry and `screenpipe-mcp` and `screenpipe-mcp-http` executable names. It defines `build`, `typecheck`, `test`, `verify:pack`, `prepublishOnly`, and `build:installers` scripts. [packages/screenpipe-mcp/package.json:1-22]()

### MCP Registry Publication

After the npm publish step, the workflow synchronizes the top-level and package versions in `server.json` from `package.json`. The workflow comments state that the official MCP Registry publication uses OIDC for the `io.github.screenpipe` namespace and is intended to follow npm publication; however, the actual publisher invocation is beyond the supplied excerpt. [.github/workflows/release-mcp.yml:133-149]()

The server manifest declares the name `io.github.screenpipe/screenpipe-mcp`, npm package identifier `screenpipe-mcp`, npm registry base URL, and stdio transport. [packages/screenpipe-mcp/server.json:1-22]()

### MCP GitHub Releases

The supplied `release-mcp.yml` excerpt ends during the MCP Registry setup, before any GitHub Release step is shown. The `mcp-v*` trigger and creation or attachment of a GitHub Release cannot be verified from the provided lines. [.github/workflows/release-mcp.yml:3-7]() [.github/workflows/release-mcp.yml:133-149]()

Sources: [.github/workflows/release-cli.yml:16-25]() [.github/workflows/release-mcp.yml:26-149]() [packages/screenpipe-mcp/package.json:1-22]() [packages/screenpipe-mcp/server.json:1-22]()

---

# Page: Enterprise Windows Release

# Enterprise Windows Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-persistent-windows-cache/action.yml](.github/actions/setup-persistent-windows-cache/action.yml)
- [.github/scripts/create-headless-dmg.sh](.github/scripts/create-headless-dmg.sh)
- [.github/scripts/dmgbuild-settings](.github/scripts/dmgbuild-settings)
- [.github/scripts/finalize-macos-updater.sh](.github/scripts/finalize-macos-updater.sh)
- [.github/scripts/release-performance.test.ts](.github/scripts/release-performance.test.ts)
- [.github/scripts/upload-release-artifacts.sh](.github/scripts/upload-release-artifacts.sh)
- [.github/workflows/release-enterprise.yml](.github/workflows/release-enterprise.yml)
- [apps/screenpipe-app-tauri/scripts/build_macos.sh](apps/screenpipe-app-tauri/scripts/build_macos.sh)
- [apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1](apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1)
- [apps/screenpipe-app-tauri/src-tauri/src/dev_isolation.rs](apps/screenpipe-app-tauri/src-tauri/src/dev_isolation.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs](apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/backfill.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/backfill.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/export_filter.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/export_filter.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/mod.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/mod.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs](apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/manual_handoff.rs](apps/screenpipe-app-tauri/src-tauri/src/manual_handoff.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/manual_handoff/kernel_signature.rs](apps/screenpipe-app-tauri/src-tauri/src/manual_handoff/kernel_signature.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/manual_handoff/macos.rs](apps/screenpipe-app-tauri/src-tauri/src/manual_handoff/macos.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/manual_handoff/signing.rs](apps/screenpipe-app-tauri/src-tauri/src/manual_handoff/signing.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/port_conflict.rs](apps/screenpipe-app-tauri/src-tauri/src/port_conflict.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/process_exit.rs](apps/screenpipe-app-tauri/src-tauri/src/process_exit.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs](apps/screenpipe-app-tauri/src-tauri/src/recording/db_wedge.rs)
- [apps/screenpipe-app-tauri/src-tauri/tests/enterprise_sync_test.rs](apps/screenpipe-app-tauri/src-tauri/tests/enterprise_sync_test.rs)
- [crates/screenpipe-db/src/db/semantic.rs](crates/screenpipe-db/src/db/semantic.rs)
- [crates/screenpipe-db/src/db/starred.rs](crates/screenpipe-db/src/db/starred.rs)
- [crates/screenpipe-db/src/migrations/20261016210000_starred_session_sync.sql](crates/screenpipe-db/src/migrations/20261016210000_starred_session_sync.sql)
- [crates/screenpipe-db/src/migrations/20261021170000_parsed_frame_time_index.sql](crates/screenpipe-db/src/migrations/20261021170000_parsed_frame_time_index.sql)
- [crates/screenpipe-db/src/storage/maintenance.rs](crates/screenpipe-db/src/storage/maintenance.rs)
- [crates/screenpipe-db/src/storage/read_schema.rs](crates/screenpipe-db/src/storage/read_schema.rs)
- [crates/screenpipe-db/src/storage/reader.rs](crates/screenpipe-db/src/storage/reader.rs)
- [crates/screenpipe-db/tests/semantic_storage_test.rs](crates/screenpipe-db/tests/semantic_storage_test.rs)
- [crates/screenpipe-db/tests/snapshot_compaction_test.rs](crates/screenpipe-db/tests/snapshot_compaction_test.rs)
- [crates/screenpipe-db/tests/storage_compaction.rs](crates/screenpipe-db/tests/storage_compaction.rs)
- [crates/screenpipe-gateway/src/api.rs](crates/screenpipe-gateway/src/api.rs)
- [crates/screenpipe-gateway/src/bin/seed.rs](crates/screenpipe-gateway/src/bin/seed.rs)
- [crates/screenpipe-gateway/src/ingest.rs](crates/screenpipe-gateway/src/ingest.rs)
- [crates/screenpipe-telemetry-wire/src/lib.rs](crates/screenpipe-telemetry-wire/src/lib.rs)
- [crates/screenpipe-telemetry-wire/src/manifest.rs](crates/screenpipe-telemetry-wire/src/manifest.rs)
- [crates/screenpipe-telemetry-wire/src/records.rs](crates/screenpipe-telemetry-wire/src/records.rs)
- [infra/release-artifact-uploader/package.json](infra/release-artifact-uploader/package.json)
- [infra/release-artifact-uploader/wrangler.jsonc](infra/release-artifact-uploader/wrangler.jsonc)
- [infra/release-windows-runner/README.md](infra/release-windows-runner/README.md)
- [infra/release-windows-runner/bootstrap.ps1](infra/release-windows-runner/bootstrap.ps1)
- [infra/release-windows-runner/configure-runner.ps1](infra/release-windows-runner/configure-runner.ps1)
- [infra/release-windows-runner/configure-runner.sh](infra/release-windows-runner/configure-runner.sh)
- [infra/release-windows-runner/deploy.sh](infra/release-windows-runner/deploy.sh)
- [infra/release-windows-runner/main.bicep](infra/release-windows-runner/main.bicep)
- [infra/release-windows-runner/status.ps1](infra/release-windows-runner/status.ps1)
- [infra/release-windows-runner/status.sh](infra/release-windows-runner/status.sh)

</details>



This page describes the enterprise release workflow and the Windows runtime components relevant to managed deployment. The available implementation covers the manually dispatched enterprise build, SSL.com EV signing, Intune packaging, license-key-authenticated sync, upload-mode policy, and local diagnostic handling. [`.github/workflows/release-enterprise.yml:5-15`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:5-18`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:5-26`]()

---

## Purpose & Scope

The `release-enterprise.yml` workflow builds enterprise releases for Windows, macOS, and Linux. Its Windows job signs binaries with an SSL.com EV certificate and creates an `.intunewin` package for Intune. The workflow supports manual dispatch, including a dry-run option, and is also described as dispatching automatically after the consumer release succeeds. [`.github/workflows/release-enterprise.yml:5-34`]()

This page focuses on the Windows build and the shared enterprise runtime paths relevant to Windows deployments: sync configuration, upload policy, administrative stream restrictions, and redacted diagnostic collection. It does not assume details about UI license-entry flows or specific policy-refresh endpoints that are not shown in the supplied source excerpts. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:110-145`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:77-89`]() [`apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:5-18`]()

Sources: [`.github/workflows/release-enterprise.yml:5-34`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:5-18,110-145`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:77-89`]() [`apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:5-18`]()

---

## Workflow Architecture

The release workflow resolves and validates a revision before starting platform jobs. The Windows job consumes the resolved SHA and localization output, selects either a GitHub-hosted `windows-2022` runner or the `screenpipe-release-windows` self-hosted runner, and has a 120-minute timeout. [`.github/workflows/release-enterprise.yml:45-53,121-147`]()

**Diagram: Enterprise release workflow and Windows job inputs**

```mermaid
flowchart TD
    Dispatch["workflow_dispatch"]
    Resolve["resolve-release"]
    Validate["Validate full SHA and main ancestry"]
    Version["Check Cargo.toml and Cargo.lock versions"]
    Localization["localization"]
    WinJob["release-enterprise-windows"]
    Runner["windows-2022 or screenpipe-release-windows"]
    Checkout["Checkout resolved release SHA"]
    Cache["setup-persistent-windows-cache"]
    Build["Enterprise Windows build and packaging"]
    Dispatch --> Resolve
    Resolve --> Validate
    Validate --> Version
    Version --> Localization
    Version --> WinJob
    Localization --> WinJob
    WinJob --> Runner
    Runner --> Checkout
    Checkout --> Cache
    Cache --> Build
```

The revision resolver requires a full 40-character SHA, verifies that the resolved commit is an ancestor of `origin/main`, and checks that the application `Cargo.toml` and `Cargo.lock` versions agree. An optional requested version must also match the manifest version at that commit. [`.github/workflows/release-enterprise.yml:57-93`]()

For Windows, the workflow checks out the resolved release SHA, cleans persistent self-hosted workspaces while retaining the warm `node_modules` path, optionally downloads a finalized localization snapshot, and checks out release helper actions and scripts from the workflow revision. On self-hosted runners, it attaches the persistent Azure cache for target `x86_64-pc-windows-msvc` with flavor `enterprise`. [`.github/workflows/release-enterprise.yml:121-165`]()

The workflow description identifies `tauri.enterprise.conf.json` as the enterprise build configuration and states that Windows binaries are signed and packaged as `.intunewin`. The supplied workflow excerpt does not include the later Windows build, signing, packaging, or artifact-upload steps, so their exact commands and artifact paths are not asserted here. [`.github/workflows/release-enterprise.yml:5-9`]()

Sources: [`.github/workflows/release-enterprise.yml:5-9,14-40,45-93,121-165`]()

---

## Enterprise Authentication & Policy Enforcement

### License-key configuration and upload authorization

The sync configuration requires `SCREENPIPE_ENTERPRISE_LICENSE_KEY`; `EnterpriseSyncConfig::from_env` returns `None` when that value is missing, allowing the caller to skip sync. The configuration carries the license key, device identity, device label, ingest URL, cursor path, upload mode, and log directories. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:110-150`]()

The ingest protocol uses the license key as the `X-License-Key` request value. The sync module documents recovery from a 4xx authentication failure by using the signed-in employee account to fetch a rotated device key and retrying without advancing the cursor. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:20-29,112-132`]()

### Admin policy and managed settings

The enterprise module exposes `policy`, `host_identity`, and `install_metadata` unconditionally. Under `enterprise-support`, it additionally exposes modules for `sync`, `device_config`, `managed_settings`, `runtime_policy`, `recording_events`, and `recording_coverage`. The module declarations establish the code areas for enterprise policy and device management; the supplied excerpts do not show their policy schemas, UI enforcement paths, or individual managed-setting rules. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/mod.rs:5-28`]()

The sync implementation also limits backfill requests according to current stream policy. `BackfillRequest::restrict_streams` rejects requests for disabled streams, initializes the result with streams disabled by default, and separately checks whether screenshot recovery is permitted by `FrameImagesMode::All`. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/backfill.rs:61-117`]()

**Diagram: Enterprise policy modules and backfill stream restriction**

```mermaid
flowchart LR
    Policy["enterprise::policy"]
    Managed["enterprise::managed_settings"]
    Runtime["enterprise::runtime_policy"]
    Config["enterprise::device_config"]
    Request["BackfillRequest"]
    Restrict["BackfillRequest::restrict_streams"]
    Streams["SyncStreams policy"]
    Result["Allowed backfill streams"]
    Images["FrameImagesMode::All"]
    Policy --> Restrict
    Managed --> Restrict
    Runtime --> Streams
    Config --> Streams
    Request --> Restrict
    Streams --> Restrict
    Images --> Restrict
    Restrict --> Result
```

Sources: [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/mod.rs:5-28`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:110-150`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/backfill.rs:61-117`]()

---

## Enterprise Telemetry Sync

### Architecture and data flow

`enterprise_sync.rs` is the desktop-side adapter for the enterprise sync state machine. It implements `LocalApiClient` against the running local Screenpipe HTTP server, resolves a stable device ID and app-data cursor location, and starts the long-running task with a Tokio shutdown channel. Runtime account and deployment checks keep personal installations out of enrollment and uploads. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:5-17`]()

`ScreenpipeLocalClient` reads the current local API key from `RecordingState` on each request and attaches it as a Bearer token when present. This avoids capturing an API key before the local recording server has finished booting. The client uses a 30-second HTTP timeout. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:42-81`]()

The sync state machine is documented as periodically reading screen, activity, audio, and UI data from the local API and posting JSONL to the enterprise ingest endpoint. It uses a five-minute sync interval, a 15-minute safe first-run backfill window, page limits for streams, and a 3 MiB hosted-ingest request target. It stores its cursor as `enterprise_sync_cursor.json`. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:5-18,67-88,98-108`]()

The local adapter deserializes typed `/search` results, including OCR, parsed, audio, and input records; other result variants are ignored by that enum. It also defines separate response shapes for memories and feedback. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:97-115,154-195`]()

**Diagram: Local API to enterprise sync entities**

```mermaid
flowchart LR
    LocalServer["running screenpipe HTTP server"]
    Client["ScreenpipeLocalClient"]
    Auth["current_api_key"]
    Search["/search response"]
    Sync["enterprise::sync"]
    Config["EnterpriseSyncConfig"]
    Cursor["enterprise_sync_cursor.json"]
    Mode["EnterpriseUploadMode"]
    Ingest["enterprise ingest endpoint"]
    LocalServer --> Search
    Search --> Client
    Auth --> Client
    Client --> Sync
    Config --> Sync
    Cursor --> Sync
    Sync --> Mode
    Mode --> Ingest
```

Sources: [`apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:5-17,42-81,97-115,154-195`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:5-18,67-88,98-132`]()

### Upload modes and customer storage

`EnterpriseUploadMode` has four variants: `HostedIngest`, `DirectWriteOnly`, `DirectReadable`, and `Blocked`. The initial mode is fail-closed as `Blocked` until the caller resolves the customer’s storage binding through the control plane. `EnterpriseSyncConfig` documents the storage binding as the source of truth rather than requiring every device to set a mode environment variable. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:77-102`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:135-145`]()

Hosted ingest sends plaintext JSONL to Screenpipe over TLS. Direct upload obtains a control-plane ticket, uploads the batch to the customer’s storage, and completes the manifest. In write-only mode, Screenpipe is granted `PutObject` but not `GetObject`; in readable mode, customer-granted read access allows cloud pipes and Workflow Studio to read from the bucket. The code describes both direct modes as storing plaintext JSONL. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:5-26`]()

`DirectUploadConfig` can carry MDM-pinned destination hosts. When pins are configured, a ticket whose upload URL points outside the configured hosts is rejected before upload. This is a device-side destination check for direct-upload tickets. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:104-117`]()

**Diagram: License, control-plane mode resolution, and upload destinations**

```mermaid
flowchart LR
    License["SCREENPIPE_ENTERPRISE_LICENSE_KEY"]
    Config["EnterpriseSyncConfig::from_env"]
    Blocked["EnterpriseUploadMode::Blocked"]
    Resolve["EnterpriseUploadMode mode resolution"]
    Hosted["HostedIngest"]
    Direct["DirectReadable or DirectWriteOnly"]
    Pin["DirectUploadConfig::pinned_hosts"]
    Customer["customer storage"]
    Ingest["Screenpipe enterprise ingest"]
    License --> Config
    Config --> Blocked
    Blocked --> Resolve
    Resolve --> Hosted
    Resolve --> Direct
    Direct --> Pin
    Pin --> Customer
    Hosted --> Ingest
```

Sources: [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:110-150`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:5-26,77-117`]()

### Retry, cursor, and backfill behavior

The sync module documents several recovery behaviors: empty batches skip POST while confirmed deletions can advance the scan boundary; network and server errors retain the cursor for retry; a corrupted or missing cursor starts from the safe backfill window; oversized bodies are paginated; and shutdown uses cancellation while draining in-flight work. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:20-34,67-88`]()

Backfill requests validate the request and target device, require a non-empty valid time range, and reject future end times. Their stream list is restricted by current policy. Event-time range filtering uses an inclusive start and exclusive end, so adjacent repair ranges do not replay their shared boundary. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/backfill.rs:24-58,61-117,119-142`]()

Sources: [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:20-34,67-108`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/backfill.rs:24-58,61-142`]()

---

## Code Signing Process

### EV certificate via CodeSignTool

The Windows release description states that binaries are signed with an SSL.com EV certificate. The `sign-ssl.ps1` script is documented as the Tauri signing command for binaries before NSIS packaging and as shared by consumer and enterprise Windows builds. [`.github/workflows/release-enterprise.yml:5-9`]() [`apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:5-8`]()

The script skips signing when `ESIGNER_USERNAME` or `ESIGNER_PASSWORD` is absent, and fails if `CODESIGNTOOL_PATH` is not set. It resolves the input file to an absolute path before changing directories. For PE content without a recognized signable extension, it checks for an `MZ` header and uses a temporary `.exe` alias for signing. [`apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:10-44,46-86`]()

Signing retries up to five times with exponential backoff and jitter. The script also captures the native tool’s output so it can distinguish transient failures from quota errors; the provided excerpt describes failing fast on `QuotaExceededError`. [`apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:92-152`]()

The supplied workflow excerpt does not show the signing invocation or any post-signing updater-signature regeneration step. Those workflow details cannot be confirmed from the provided lines. [`.github/workflows/release-enterprise.yml:121-170`]()

Sources: [`.github/workflows/release-enterprise.yml:5-9,121-170`]() [`apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:5-44,46-86,92-152`]()

---

## Intune Packaging (.intunewin)

The workflow’s description explicitly states that the Windows enterprise release creates `.intunewin` packages for Intune. The supplied workflow excerpt ends during Windows runner setup, before the packaging steps; it therefore does not establish the exact package input filename, Win32 Content Prep Tool invocation, or resulting artifact location. [`.github/workflows/release-enterprise.yml:5-9,121-170`]()

This page consequently treats `.intunewin` creation as a release outcome, not as a documented command sequence. The package is the workflow’s stated Intune deliverable; exact installation and detection commands are not available in the supplied source content. [`.github/workflows/release-enterprise.yml:5-9`]()

Sources: [`.github/workflows/release-enterprise.yml:5-9,121-170`]()

---

## Distribution & Notification

The workflow header states that enterprise builds upload artifacts to R2. The supplied excerpt does not include the upload step, destination prefix, notification endpoint, or notification request, so those details are not specified here. [`.github/workflows/release-enterprise.yml:5-11,121-170`]()

Sources: [`.github/workflows/release-enterprise.yml:5-11,121-170`]()

---

## Enterprise Diagnostics

Enterprise diagnostics share the app’s deterministic on-device redaction pipeline. `collect_redacted_from_dirs` is the entry point intended for the enterprise mandatory collector; it collects logs from specified directories and processes them with migration metadata. The collector module states that unattended diagnostics do not include screenshots, audio/video, chat history, full settings, or the timeline database. [`apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:5-18,67-80`]()

The collector filters for Screenpipe-owned log names and prioritizes enterprise recovery logs and enterprise sync or screenshot-delivery error logs ahead of other logs. This preserves relevant enterprise failures when the bounded bundle cannot include every rolling log. [`apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:83-122`]()

**Diagram: Enterprise diagnostics collection path**

```mermaid
flowchart LR
    Dirs["app-owned log directories"]
    Collect["collect_redacted_from_dirs"]
    Files["collect_log_files"]
    Filter["owned_log_files"]
    Priority["enterprise recovery and sync logs"]
    Redact["redact_files_with_migration"]
    Bundle["bounded redacted diagnostic bundle"]
    Dirs --> Collect
    Collect --> Files
    Files --> Filter
    Filter --> Priority
    Priority --> Redact
    Redact --> Bundle
```

Sources: [`apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:5-18,67-80,83-122`]()

---

## Summary

| Area | Code entity | Role |
|---|---|---|
| Release orchestration | `release-enterprise.yml` | Manual enterprise workflow; Windows job uses the resolved release revision and selects a hosted or self-hosted runner. [`.github/workflows/release-enterprise.yml:5-15,45-53,121-147`]() |
| Windows signing | `sign-ssl.ps1` | SSL.com CodeSignTool wrapper for signing Windows PE binaries. [`apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:5-8,10-24`]() |
| Enterprise runtime modules | `enterprise::mod` | Declares enterprise policy, device configuration, managed settings, runtime policy, and sync modules. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/mod.rs:5-28`]() |
| Local sync adapter | `ScreenpipeLocalClient` | Calls the local API and obtains the current local API key for Bearer authentication. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:42-81`]() |
| Sync configuration | `EnterpriseSyncConfig` | Carries license, device, endpoint, cursor, upload-mode, and log-directory configuration. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:110-150`]() |
| Upload policy | `EnterpriseUploadMode` | Selects hosted ingest, direct readable, direct write-only, or blocked uploads. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:77-102`]() |
| Direct-upload pinning | `DirectUploadConfig` | Holds ticket/completion URLs and optional MDM-pinned upload hosts. [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:104-117`]() |
| Enterprise diagnostics | `collect_redacted_from_dirs` | Collects and redacts bounded app-owned logs for enterprise support. [`apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:67-80`]() |

Sources: [`.github/workflows/release-enterprise.yml:5-15,45-53,121-147`]() [`apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:5-24`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/mod.rs:5-28`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise_sync.rs:42-81`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:110-150`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:77-117`]() [`apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:67-80`]()

---

## Conclusion

The documented enterprise Windows release combines a manually dispatched multi-platform workflow with Windows EV signing and `.intunewin` packaging. On-device enterprise behavior is implemented through license-key-based sync configuration, policy-resolved upload modes, direct-upload destination pinning, policy-restricted backfills, and redacted diagnostics. The supplied workflow excerpt does not expose the exact packaging, R2 upload, or notification commands, so this page avoids attributing unshown steps to the implementation. [`.github/workflows/release-enterprise.yml:5-15,121-170`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:110-150`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:5-26,77-117`]() [`apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:67-80`]()

Sources: [`.github/workflows/release-enterprise.yml:5-15,121-170`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/sync.rs:110-150`]() [`apps/screenpipe-app-tauri/src-tauri/src/enterprise/upload.rs:5-26,77-117`]() [`apps/screenpipe-app-tauri/src-tauri/src/diagnostic_logs.rs:67-80`]()

---

# Page: Distribution Channels & Release Infrastructure

# 6.4 Distribution Channels & Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-persistent-windows-cache/action.yml](.github/actions/setup-persistent-windows-cache/action.yml)
- [.github/scripts/release-workflows.test.ts](.github/scripts/release-workflows.test.ts)
- [.github/workflows/test-release-workflows.yml](.github/workflows/test-release-workflows.yml)
- [apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1](apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1)
- [apps/screenpipe-app-tauri/src-tauri/src/acquisition_handoff.rs](apps/screenpipe-app-tauri/src-tauri/src/acquisition_handoff.rs)
- [apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh](apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh)
- [docs/macos-acquisition-handoff.md](docs/macos-acquisition-handoff.md)
- [infra/release-artifact-uploader/src/index.js](infra/release-artifact-uploader/src/index.js)
- [infra/release-artifact-uploader/src/index.test.js](infra/release-artifact-uploader/src/index.test.js)
- [infra/release-windows-runner/README.md](infra/release-windows-runner/README.md)
- [infra/release-windows-runner/bootstrap.ps1](infra/release-windows-runner/bootstrap.ps1)
- [infra/release-windows-runner/configure-runner.ps1](infra/release-windows-runner/configure-runner.ps1)
- [infra/release-windows-runner/configure-runner.sh](infra/release-windows-runner/configure-runner.sh)
- [infra/release-windows-runner/deploy.sh](infra/release-windows-runner/deploy.sh)
- [infra/release-windows-runner/main.bicep](infra/release-windows-runner/main.bicep)
- [infra/release-windows-runner/status.ps1](infra/release-windows-runner/status.ps1)
- [infra/release-windows-runner/status.sh](infra/release-windows-runner/status.sh)
- [scripts/package-attribution-carrier.py](scripts/package-attribution-carrier.py)
- [scripts/test_attribution_carrier.py](scripts/test_attribution_carrier.py)
- [scripts/test_windows_browser_ads.ps1](scripts/test_windows_browser_ads.ps1)

</details>



## Purpose and scope

This page describes the distribution and release infrastructure evidenced by the provided code: the Cloudflare R2 artifact-upload service, release artifact admission rules, Windows signing and acquisition-carrier preparation, and the Windows self-hosted release-runner setup. The supplied files do not include the implementation of npm publishing, GitHub Release creation, Sentry symbol upload, Intune package production, or macOS/Linux runner images; those channels are therefore identified below without inferring their workflows. [infra/release-artifact-uploader/src/index.js:5-27]()

Sources: [infra/release-artifact-uploader/src/index.js:5-27]()

---

## Overview

The provided uploader is a Cloudflare Worker-style request handler backed by an R2 bucket binding named `RELEASES_BUCKET`. It authenticates upload requests with a bearer token, validates artifact scope, version, target, and filename, and supports multipart upload, completion, abort, and deletion of a target prefix. [infra/release-artifact-uploader/src/index.js:41-54]()[infra/release-artifact-uploader/src/index.js:119-203]()

| Channel or component | Evidence in the provided files | What can be established |
|---|---|---|
| Cloudflare R2 | `handleRequest`, `artifactKey`, `RELEASES_BUCKET` | Authenticated, scoped artifact uploads use multipart operations and R2 object keys. [infra/release-artifact-uploader/src/index.js:56-85]()[infra/release-artifact-uploader/src/index.js:119-203]() |
| npm registry | No publishing workflow or package manifest supplied | The publishing behavior and package set cannot be established from these files. |
| GitHub Releases | Release workflow files are not supplied | Release creation, tags, attached assets, and draft/publish state cannot be established here. |
| Sentry symbols | Symbol-upload implementation is not supplied | Symbol formats, commands, and release association cannot be established here. |
| Intune | `.intunewin` is an admitted artifact suffix; packaging workflow is not supplied | The uploader can accept this filename suffix, but packaging and deployment steps are not evidenced. [infra/release-artifact-uploader/src/index.js:13-27]() |
| Windows runner | `bootstrap.ps1`, `status.ps1`, and persistent-cache action are supplied | Windows runner provisioning, tool setup, persistent cache layout, and status reporting are visible. [infra/release-windows-runner/bootstrap.ps1:5-17]()[infra/release-windows-runner/status.ps1:5-50]()[.github/actions/setup-persistent-windows-cache/action.yml:5-18]() |
| macOS/Linux runners | Runner-image implementation is not supplied | Their image configuration and release-job scheduling cannot be established here. |

### Natural-language channels mapped to code entities

**Diagram: R2 artifact upload mapped to implementation entities**

```mermaid
flowchart LR
    ReleaseClient["Release client"]
    Handle["handleRequest"]
    Auth["equalToken"]
    Route["parseRoute"]
    Key["artifactKey"]
    Bucket["env.RELEASES_BUCKET"]
    Multipart["createMultipartUpload"]
    Parts["uploadPart"]
    Complete["upload.complete"]
    ObjectKey["scope/version/target/filename"]
    ReleaseClient --> Handle
    Handle --> Auth
    Handle --> Route
    Route --> Key
    Key --> ObjectKey
    Handle --> Bucket
    Bucket --> Multipart
    Multipart --> Parts
    Parts --> Complete
```

Sources: [infra/release-artifact-uploader/src/index.js:41-54]()[infra/release-artifact-uploader/src/index.js:56-100]()[infra/release-artifact-uploader/src/index.js:119-203]()

**Diagram: Windows release infrastructure mapped to code entities**

```mermaid
flowchart LR
    AzureVM["Windows release runner"]
    Bootstrap["bootstrap.ps1"]
    Disk["S:\screenpipe-cache"]
    Status["status.ps1"]
    CacheAction["setup-persistent-windows-cache/action.yml"]
    Target["C:\t"]
    Build["Cargo and Tauri build outputs"]
    Sign["sign-ssl.ps1"]
    Carrier["package-attribution-carrier.py"]
    AzureVM --> Bootstrap
    Bootstrap --> Disk
    AzureVM --> Status
    CacheAction --> Disk
    CacheAction --> Target
    Target --> Build
    Build --> Sign
    Build --> Carrier
```

Sources: [infra/release-windows-runner/bootstrap.ps1:12-17]()[infra/release-windows-runner/status.ps1:5-20]()[.github/actions/setup-persistent-windows-cache/action.yml:31-45]()[apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:5-8]()[scripts/package-attribution-carrier.py:1-25]()

---

## Cloudflare R2 artifact uploader

### Route, authentication, and key construction

`handleRequest(request, env)` handles `GET /healthz` before checking upload authorization. The health response includes `publicationAccess: false`. Other requests must provide an `Authorization: Bearer …` value matching `env.UPLOAD_TOKEN`; `equalToken` hashes both strings with SHA-256 and compares the resulting byte arrays without early exit on a differing byte. [infra/release-artifact-uploader/src/index.js:34-54]()[infra/release-artifact-uploader/src/index.js:119-129]()

The upload route is parsed from exactly five nonempty path segments in the form `/v1/uploads/{scope}/{version}/{target}`. The artifact filename comes from the `x-artifact-name` request header. `artifactKey` maps `consumer` to `releases` and `enterprise` to `enterprise/releases`, then constructs `{prefix}/{version}/{target}/{filename}` after validation. [infra/release-artifact-uploader/src/index.js:29-32]()[infra/release-artifact-uploader/src/index.js:56-100]()

| Validation | Rule enforced by `artifactKey` |
|---|---|
| Scope | Must be `consumer` or `enterprise`. [infra/release-artifact-uploader/src/index.js:29-32]()[infra/release-artifact-uploader/src/index.js:56-58]() |
| Version | Must match a numeric three-component version, optionally followed by `-` or `+` metadata. [infra/release-artifact-uploader/src/index.js:59-61]() |
| Target | Must be one of the enumerated macOS, Windows, or Linux targets. [infra/release-artifact-uploader/src/index.js:5-11]()[infra/release-artifact-uploader/src/index.js:62]() |
| Filename | Must be nonempty, at most 255 characters, not a dot segment, and contain no slash, backslash, or NUL. [infra/release-artifact-uploader/src/index.js:72-80]() |
| Suffix | Normally must use an admitted artifact suffix; special consumer attribution-carrier names are separately permitted for selected targets. [infra/release-artifact-uploader/src/index.js:13-27]()[infra/release-artifact-uploader/src/index.js:63-82]() |

The suffix list includes `.AppImage`, `.app.tar.gz`, `.deb`, `.dmg`, `.exe`, `.intunewin`, `.nsis.zip`, `.pkg`, `.sig`, `.tar.gz`, and `.zip`, among others. Admission of `.intunewin` is a filename rule only; the provided uploader code does not demonstrate how an Intune package is created or deployed. [infra/release-artifact-uploader/src/index.js:13-27]()

### Multipart upload lifecycle

For `POST` without an `uploadId`, the handler calls `createMultipartUpload` with inferred HTTP content type and custom metadata `publicationAccess: "false"`. A `PUT` with an upload ID validates `partNumber` in the range 1–10,000 and streams the request body to `uploadPart`. A completion `POST` validates the supplied parts array and calls `upload.complete(parts)`. A `DELETE` with an upload ID aborts the multipart upload. [infra/release-artifact-uploader/src/index.js:102-107]()[infra/release-artifact-uploader/src/index.js:155-202]()

A `DELETE` request without a filename and without an `uploadId` instead computes the target prefix and deletes its objects in batches. `deleteTarget` follows R2 list cursors, requesting up to 1,000 objects per listing until no truncated page remains. [infra/release-artifact-uploader/src/index.js:87-90]()[infra/release-artifact-uploader/src/index.js:109-117]()[infra/release-artifact-uploader/src/index.js:138-146]()

**Diagram: multipart lifecycle and target-prefix cleanup**

```mermaid
flowchart TD
    Request["handleRequest"]
    Health["GET /healthz"]
    Bearer["equalToken"]
    Parse["parseRoute"]
    Key["artifactKey"]
    Start["POST without uploadId"]
    UploadPart["PUT with uploadId and partNumber"]
    Finish["POST action=complete"]
    Abort["DELETE with uploadId"]
    Cleanup["DELETE without filename or uploadId"]
    R2["RELEASES_BUCKET"]
    List["bucket.list prefix cursor limit=1000"]
    Delete["bucket.delete keys"]
    Request --> Health
    Request --> Bearer
    Bearer --> Parse
    Parse --> Key
    Key --> Start
    Key --> UploadPart
    Key --> Finish
    Key --> Abort
    Parse --> Cleanup
    Start --> R2
    UploadPart --> R2
    Finish --> R2
    Abort --> R2
    Cleanup --> List
    List --> Delete
    Delete --> List
```

Sources: [infra/release-artifact-uploader/src/index.js:109-117]()[infra/release-artifact-uploader/src/index.js:119-203]()

### Attribution-carrier admission

The uploader permits specific consumer attribution-carrier names outside the ordinary suffix rule. These include the macOS/Windows `screenpipe-attribution.json`, Linux `screenpipe-attribution.tar` and `screenpipe-attribution-linux.json`, and the Windows certificate-carrier `.exe` and `.json` names. The checks are scoped by consumer scope and target; the reserved Windows carrier names are rejected when they do not meet the special-case condition. [infra/release-artifact-uploader/src/index.js:63-82]()

The carrier-preparation script explicitly says it prepares a versioned carrier and never uploads or publishes it. For Linux xattr carriers, the script defines the xattr name and placeholder; its tests verify the schema-3 manifest fields, grant offset, and that personalization patches the intended tar bytes rather than matching placeholder bytes in the AppImage payload. [scripts/package-attribution-carrier.py:1-25]()[scripts/test_attribution_carrier.py:110-137]()

The release-contract workflow runs tests for scoped upload admission and carrier behavior. The supplied workflow excerpt shows `bun test ./infra/release-artifact-uploader/src/index.test.js` and `python3 -B scripts/test_attribution_carrier.py` in the `release-contracts` job. [ .github/workflows/test-release-workflows.yml:64-76]()

Sources: [infra/release-artifact-uploader/src/index.js:63-82]()[scripts/package-attribution-carrier.py:1-25]()[scripts/test_attribution_carrier.py:110-137]()[.github/workflows/test-release-workflows.yml:64-76]()

---

## npm Registry Publishing

The supplied files do not contain npm release workflows or package manifests. Consequently, they do not establish which package names are published, which credentials or provenance settings are used, whether platform-specific binaries are published, or how npm publication relates to GitHub Releases. [ .github/workflows/test-release-workflows.yml:5-33]()

The workflow-contract test file’s path filters mention release-app and release-enterprise workflows, but those references do not show npm workflow behavior or publishing steps. [ .github/workflows/test-release-workflows.yml:7-33]()

Sources: [.github/workflows/test-release-workflows.yml:5-33]()

---

## GitHub Releases

The provided code does not include the release workflows that create GitHub Releases, so release tags, draft status, attached artifacts, and publication timing cannot be documented from this material. The release-contract workflow does show tests that parse `release-app.yml` and `release-enterprise.yml` in the test source, but the workflow definitions themselves are not included in the supplied contents. [.github/scripts/release-workflows.test.ts:12-20]()[.github/workflows/test-release-workflows.yml:5-33]()

Sources: [.github/scripts/release-workflows.test.ts:12-20]()[.github/workflows/test-release-workflows.yml:5-33]()

---

## Sentry Debug Symbol Upload

No Sentry workflow or symbol-upload script is included in the provided files. The symbol formats, upload command, release identifiers, and cleanup policy therefore cannot be established from this code excerpt. [ .github/workflows/test-release-workflows.yml:7-33]()

Sources: [.github/workflows/test-release-workflows.yml:7-33]()

---

## Enterprise Windows Intune Packaging

The uploader recognizes `.intunewin` as an allowed artifact suffix, but the supplied files do not show the Intune packaging command, package input selection, upload workflow, or MDM deployment configuration. [infra/release-artifact-uploader/src/index.js:13-27]()

The provided Windows signing script documents itself as a Tauri `signCommand` helper called for each executable or DLL before NSIS packaging, and states that it is used by consumer and enterprise Windows builds with the same SSL.com EV certificate. If signing credentials are absent, it skips signing for local development builds; otherwise it requires `CODESIGNTOOL_PATH`. [apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:5-23]()

`sign-ssl.ps1` resolves the input path before changing directory, handles PE files whose extension is not accepted by the signing tool by copying them to a temporary `.exe` alias, and locates the CodeSignTool JAR and Java executable beneath `CODESIGNTOOL_PATH`. [apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:26-44]()[apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:46-92]()

The signing loop allows up to five attempts, with exponential delays and jitter after the first attempt. The script temporarily sets `$ErrorActionPreference` to `Continue` for the Java invocation so captured native-command stderr does not bypass its retry control flow. [apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:94-139]()

**Diagram: Windows signing and package-admission boundaries**

```mermaid
flowchart LR
    Tauri["Tauri signCommand"]
    Script["sign-ssl.ps1"]
    Credentials["ESIGNER_USERNAME / ESIGNER_PASSWORD"]
    Tool["CodeSignTool JAR and java.exe"]
    Signed["Signed PE binary"]
    NSIS["NSIS packaging"]
    Intune[".intunewin suffix admission"]
    Tauri --> Script
    Script --> Credentials
    Script --> Tool
    Tool --> Signed
    Signed --> NSIS
    Signed --> Intune
```

Sources: [apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:5-23]()[apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:71-92]()[apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:114-152]()[infra/release-artifact-uploader/src/index.js:13-27]()

### Windows acquisition carriers

The carrier-preparation script supports Windows certificate carriers and defines a placeholder UUID, a Windows OID, a marker, and a legacy schema-size threshold. Its structural DER helpers parse and wrap certificate data, while the tests exercise bounded PE-header reads and the Windows release-carrier schema boundary. [scripts/package-attribution-carrier.py:21-25]()[scripts/package-attribution-carrier.py:42-63]()[scripts/package-attribution-carrier.py:83-131]()[scripts/test_attribution_carrier.py:48-108]()

The release-workflow tests assert that the Windows carrier preparation step invokes `package-attribution-carrier.py` with `--windows-release-carriers`, and that the Windows R2 upload step includes the bundle’s attribution files. These are assertions about the workflow source, not a substitute for the omitted full release workflow. [.github/scripts/release-workflows.test.ts:51-64]()

Sources: [scripts/package-attribution-carrier.py:21-25]()[scripts/package-attribution-carrier.py:42-63]()[scripts/package-attribution-carrier.py:83-131]()[scripts/test_attribution_carrier.py:48-108]()[.github/scripts/release-workflows.test.ts:51-64]()

---

## Self-Hosted Runner Images (Windows/macOS/Linux)

### Windows runner bootstrap

`infra/release-windows-runner/bootstrap.ps1` accepts `x64` or `arm64`, establishes paths for the runner and tools, and prepares a persistent cache disk at `S:\screenpipe-cache`. If a raw disk is found, the script initializes it as GPT, creates an NTFS partition with a 64-KiB allocation unit, and labels the volume `screenpipe-cache`; otherwise, it tries to reattach a volume with that label and fails if no persistent cache disk is available. [infra/release-windows-runner/bootstrap.ps1:5-34]()

The bootstrap installs Chocolatey packages including Git, Git LFS, 7-Zip, jq, CMake, Ninja, and PowerShell Core. It installs LLVM through Chocolatey for x64, while ARM64 uses a downloaded LLVM installer if `libclang.dll` is absent. It also installs architecture-matched Node.js, Bun, Visual Studio Build Tools, and Rust toolchains and targets. [infra/release-windows-runner/bootstrap.ps1:38-64]()[infra/release-windows-runner/bootstrap.ps1:66-105]()[infra/release-windows-runner/bootstrap.ps1:108-130]()

Cargo and Rustup homes are placed on the persistent cache drive. The runner bootstrap also selects an architecture-specific Rust host and target (`x86_64-pc-windows-msvc` or `aarch64-pc-windows-msvc`). [infra/release-windows-runner/bootstrap.ps1:108-130]()

### Persistent Windows build cache

The composite action `Setup persistent Windows release cache` takes a Rust target and a release flavor. It accepts only `consumer` and `enterprise`, places persistent targets under `S:\screenpipe-cache\targets-v3\{flavor}\{target}`, and creates flavor- and target-specific Tauri cache paths. This separates compiler state by release flavor and target. [.github/actions/setup-persistent-windows-cache/action.yml:5-18]()[.github/actions/setup-persistent-windows-cache/action.yml:25-45]()

Before attaching the workspace, the action removes the release bundle directory while retaining compiler and download caches. It creates junctions from the workspace target directory through `C:\t` to the persistent target path, and attaches the Tauri cache through another junction. [.github/actions/setup-persistent-windows-cache/action.yml:47-66]()

The action exports `CARGO_HOME`, `CARGO_TARGET_DIR`, `RUSTUP_HOME`, `SCCACHE_DIR`, `RUSTC_WRAPPER`, `BUN_INSTALL_CACHE_DIR`, and `SCREENPIPE_NATIVE_CACHE_DIR`, then restarts `sccache` and reports its statistics. [.github/actions/setup-persistent-windows-cache/action.yml:68-81]()

### Runner status reporting

`status.ps1` reports the runner computer name, architecture, service state, runner work directory, cache-disk free and used space, allowed workflow refs, bootstrap tool versions, Visual Studio installation, and MSVC compiler version. It emits JSON followed by the sentinel `__SCREENPIPE_STATUS_OK__`. [infra/release-windows-runner/status.ps1:5-50]()

**Diagram: Windows runner provisioning and persistent-cache wiring**

```mermaid
flowchart TD
    VM["Windows release runner"]
    Bootstrap["bootstrap.ps1"]
    Disk["S:\screenpipe-cache"]
    Tools["Rustup / Cargo / Node / Bun / LLVM / Visual Studio"]
    Action["Setup persistent Windows release cache"]
    Target["C:\t"]
    Workspace["GITHUB_WORKSPACE target junction"]
    Sccache["sccache"]
    Status["status.ps1"]
    VM --> Bootstrap
    Bootstrap --> Disk
    Bootstrap --> Tools
    VM --> Action
    Action --> Disk
    Disk --> Target
    Target --> Workspace
    Action --> Sccache
    VM --> Status
```

Sources: [infra/release-windows-runner/bootstrap.ps1:5-34]()[infra/release-windows-runner/bootstrap.ps1:38-64]()[infra/release-windows-runner/bootstrap.ps1:66-130]()[.github/actions/setup-persistent-windows-cache/action.yml:25-81]()[infra/release-windows-runner/status.ps1:5-50]()

### macOS and Linux runner images

The provided materials do not include macOS or Linux runner-image bootstrap, configuration, or status scripts. They also do not establish the operating-system hosting model, cache persistence mechanism, or runner access controls for those platforms. [ .github/workflows/test-release-workflows.yml:7-33]()

Sources: [.github/workflows/test-release-workflows.yml:7-33]()

---

## Release infrastructure validation

The supplied `test-release-workflows.yml` runs release-contract tests on pull requests and pushes to `main` when specified release-related paths change. Its `release-contracts` job runs the TypeScript release-workflow and performance tests, the attribution-carrier Python tests, and the R2 uploader admission tests. [.github/workflows/test-release-workflows.yml:5-76]()

The test source parses the app and enterprise release workflow YAML and checks selected release contracts, including Windows carrier preparation, dry-run artifact paths, R2 upload content, and enterprise dispatch behavior. [.github/scripts/release-workflows.test.ts:12-20]()[.github/scripts/release-workflows.test.ts:51-64]()[.github/scripts/release-workflows.test.ts:101-107]()

**Diagram: provided release contract test coverage**

```mermaid
flowchart LR
    Trigger["pull_request or push main"]
    Job["release-contracts"]
    WorkflowTests["release-workflows.test.ts"]
    CarrierTests["test_attribution_carrier.py"]
    UploaderTests["infra/release-artifact-uploader/src/index.test.js"]
    Trigger --> Job
    Job --> WorkflowTests
    Job --> CarrierTests
    Job --> UploaderTests
```

Sources: [.github/workflows/test-release-workflows.yml:7-16]()[.github/workflows/test-release-workflows.yml:34-76]()

---

## Summary

The implementation evidenced here centers on a scoped R2 multipart uploader, validated artifact keys and carrier-name exceptions, Windows executable signing, acquisition-carrier packaging checks, and persistent Windows runner caches. The provided files do not document npm publishing, GitHub Release creation, Sentry uploads, Intune packaging steps, or macOS/Linux runner images; those details require the corresponding workflow and infrastructure sources. [infra/release-artifact-uploader/src/index.js:56-85]()[infra/release-artifact-uploader/src/index.js:119-203]()[apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:5-23]()[.github/actions/setup-persistent-windows-cache/action.yml:25-81]()

Sources: [infra/release-artifact-uploader/src/index.js:56-85]()[infra/release-artifact-uploader/src/index.js:119-203]()[apps/screenpipe-app-tauri/src-tauri/sign-ssl.ps1:5-23]()[.github/actions/setup-persistent-windows-cache/action.yml:25-81]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/actions/install-windows-frontend-dependencies/action.yml](.github/actions/install-windows-frontend-dependencies/action.yml)
- [.github/actions/install-windows-frontend-dependencies/prune-dependencies.test.ts](.github/actions/install-windows-frontend-dependencies/prune-dependencies.test.ts)
- [.github/actions/install-windows-frontend-dependencies/prune-dependencies.ts](.github/actions/install-windows-frontend-dependencies/prune-dependencies.ts)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/enterprise-release.cjs](.github/scripts/enterprise-release.cjs)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/human-only-app-publication.md](docs/human-only-app-publication.md)
- [docs/macos-dev-builds.md](docs/macos-dev-builds.md)
- [scripts/dev/README.md](scripts/dev/README.md)
- [scripts/dev/pr-evidence](scripts/dev/pr-evidence)
- [scripts/dev/sp-dev-app](scripts/dev/sp-dev-app)
- [scripts/dev/sp-dev-cli](scripts/dev/sp-dev-cli)
- [scripts/dev/sp-update-src](scripts/dev/sp-update-src)

</details>



This page is a high-level guide for developers contributing to Screenpipe. It connects the development environment, native and frontend build workflows, testing, CI/CD, and contribution practices; the child pages cover each topic in detail. [CONTRIBUTING.md:7-14]()

Sources: [CONTRIBUTING.md:7-14]()

## Overview

Contributors are encouraged to try the pre-built app and familiarize themselves with the repository before making changes. Screenpipe’s development workflow spans Rust and Bun-based tooling, with native desktop-app work following dedicated scripts rather than raw Cargo or Tauri commands. [CONTRIBUTING.md:7-14]()[AGENTS.md:39-63]()

The contribution process also emphasizes testing relevant behavior locally, providing evidence appropriate to a change, and preserving human ownership of submitted work. For details, see [Contributing Guidelines](#7.5). [.github/pull_request_template.md:18-48]()[AGENTS.md:91-104]()

Sources: [CONTRIBUTING.md:7-14](), [AGENTS.md:39-63](), [AGENTS.md:91-104](), [.github/pull_request_template.md:18-48]()

## Development Environment Architecture

The repository supports platform-specific development setups. The contributor guide provides macOS and Windows setup instructions, while `scripts/dev` provides optional macOS helpers for running the desktop app or an isolated CLI/core development instance. [CONTRIBUTING.md:14-55]()[CONTRIBUTING.md:75-146]()[scripts/dev/README.md:1-28]()

**Development setup at a glance**

```mermaid
flowchart LR
    Developer["Developer"]
    Repo["screenpipe repository"]
    Rust["cargo"]
    Bun["bun"]
    Desktop["apps/screenpipe-app-tauri"]
    Helpers["scripts/dev"]
    AppLoop["sp-dev-app"]
    CliLoop["sp-dev-cli"]

    Developer --> Repo
    Repo --> Rust
    Repo --> Bun
    Bun --> Desktop
    Repo --> Helpers
    Helpers --> AppLoop
    Helpers --> CliLoop
```

Sources: [CONTRIBUTING.md:29-55](), [CONTRIBUTING.md:86-146](), [scripts/dev/README.md:8-28](), [AGENTS.md:39-45]()

The helper scripts support different local workflows: `sp-dev-app` runs the desktop development loop, while `sp-dev-cli` uses an isolated data directory and port so it can run alongside the production app. For setup, development scripts, and workspace orientation, see [Getting Started](#7.1). [scripts/dev/README.md:8-28]()

Sources: [scripts/dev/README.md:8-28]()

## Build System

The desktop app has its own workspace under `apps/screenpipe-app-tauri`. Its development scripts run `scripts/pre_build.js` as part of the frontend/native build workflow, and native app development uses the app’s `dev:tauri`, `build:tauri:dev`, and `test:tauri` scripts. [CONTRIBUTING.md:131-141]()[AGENTS.md:47-63]()

Native builds are coordinated through a machine-wide build queue and cache; the documented workflow keeps each worktree’s `src-tauri/target` separate. For build prerequisites, native dependencies, platform flags, and build-system details, see [Build System](#7.2). [AGENTS.md:47-63]()[docs/macos-dev-builds.md:33-55]()

**Desktop native development flow**

```mermaid
flowchart LR
    Scripts["apps/screenpipe-app-tauri scripts"]
    Prebuild["scripts/pre_build.js"]
    Queue["machine-wide build queue"]
    Profile["debug-dev profile"]
    Target["src-tauri/target"]
    Dev["dev:tauri"]
    Build["build:tauri:dev"]
    Test["test:tauri"]

    Scripts --> Prebuild
    Scripts --> Queue
    Queue --> Profile
    Profile --> Target
    Scripts --> Dev
    Scripts --> Build
    Scripts --> Test
```

Sources: [AGENTS.md:47-63](), [docs/macos-dev-builds.md:5-25](), [docs/macos-dev-builds.md:33-55]()

## Testing & Benchmarks

Testing should target the narrowest boundary that demonstrates the change. The repository guidance names `cargo test -p <crate>` for scoped Rust testing, `bun run test` for frontend tests, and `bun run test:tauri` for native app tests; it also notes that `src-tauri` is outside the root workspace. [AGENTS.md:39-52]()

Changes to user-visible behavior should include suitable before-and-after evidence. Backend changes generally need regression tests and relevant results; terminal behavior can be demonstrated with the optional `scripts/dev/pr-evidence` helper. For test suites, benchmarks, and E2E infrastructure, see [Testing & Benchmarks](#7.3). [AGENTS.md:91-104]()[.github/pull_request_template.md:29-48]()[scripts/dev/pr-evidence:6-14]()

Sources: [AGENTS.md:39-52](), [AGENTS.md:91-104](), [.github/pull_request_template.md:29-48](), [scripts/dev/pr-evidence:6-14]()

## CI/CD Pipeline

CI is a second signal alongside local verification, not a replacement for running relevant checks before opening or updating a pull request. The repository guidance also directs contributors to check CI after pushing. [AGENTS.md:39-45]()[AGENTS.md:91-104]()

Release workflows distinguish artifact preparation from public app publication: automation may prepare and upload versioned artifacts, while publication is reserved for a human action through the admin releases UI. For workflow names, test flows, and artifact-generation details, see [CI/CD Pipeline](#7.4). [docs/human-only-app-publication.md:5-16]()[docs/human-only-app-publication.md:18-33]()

Sources: [AGENTS.md:39-45](), [AGENTS.md:91-104](), [docs/human-only-app-publication.md:5-16](), [docs/human-only-app-publication.md:18-33]()

## Contributing Guidelines

The contributor guide asks prospective contributors to try the app and learn the repository structure before starting. The pull request template asks contributors to explain the change, disclose AI assistance, describe what they personally verified, and list exact test commands and results. [CONTRIBUTING.md:7-12]()[.github/pull_request_template.md:10-26]()[.github/pull_request_template.md:46-48]()

For UI or behavior changes, the template requests before-and-after recordings; backend changes call for regression tests and relevant logs or results. It also prohibits committing media files as PR evidence. See [Contributing Guidelines](#7.5) for the full contribution process and agent instructions. [.github/pull_request_template.md:16-16]()[.github/pull_request_template.md:29-48]()

Sources: [CONTRIBUTING.md:7-12](), [.github/pull_request_template.md:10-26](), [.github/pull_request_template.md:29-48]()

## Code Entity Map

This map connects common development concepts—repository setup, native app development, and local dogfooding—to named files and scripts that developers can search for in the codebase. [CONTRIBUTING.md:34-55]()[AGENTS.md:54-63]()[scripts/dev/README.md:8-28]()

**Developer workflow and code entities**

```mermaid
flowchart LR
    Setup["Repository setup"]
    Guide["CONTRIBUTING.md"]
    RootBuild["cargo build"]
    DesktopSetup["Desktop app setup"]
    AppDir["apps/screenpipe-app-tauri"]
    BunInstall["bun install"]
    NativeLoop["Native app development"]
    DevCommand["bun run dev:tauri"]
    TestCommand["bun run test:tauri"]
    Dogfood["Local dogfooding"]
    DevApp["scripts/dev/sp-dev-app"]
    DevCli["scripts/dev/sp-dev-cli"]

    Setup --> Guide
    Setup --> RootBuild
    DesktopSetup --> AppDir
    AppDir --> BunInstall
    NativeLoop --> DevCommand
    NativeLoop --> TestCommand
    Dogfood --> DevApp
    Dogfood --> DevCli
```

Sources: [CONTRIBUTING.md:34-55](), [AGENTS.md:54-63](), [scripts/dev/README.md:8-28]()

**Local validation and pull request evidence**

```mermaid
flowchart LR
    Change["Code change"]
    ScopedTests["Scoped tests"]
    CargoTest["cargo test -p <crate>"]
    FrontendTest["bun run test"]
    NativeTest["bun run test:tauri"]
    Evidence["PR evidence"]
    Template[".github/pull_request_template.md"]
    Helper["scripts/dev/pr-evidence"]
    Results["Commands and results in PR"]

    Change --> ScopedTests
    ScopedTests --> CargoTest
    ScopedTests --> FrontendTest
    ScopedTests --> NativeTest
    Change --> Evidence
    Evidence --> Template
    Evidence --> Helper
    ScopedTests --> Results
    Evidence --> Results
```

Sources: [AGENTS.md:39-52](), [.github/pull_request_template.md:29-48](), [scripts/dev/pr-evidence:6-24]()

## Development Child Pages

These child pages provide the practical details behind the workflows summarized here:

- **[Getting Started](#7.1)** — Development environment setup, helper scripts, and workspace orientation. [CONTRIBUTING.md:14-55]()[scripts/dev/README.md:8-28]()
- **[Build System](#7.2)** — Native and desktop build workflows, dependencies, and platform-specific details. [AGENTS.md:54-63]()[docs/macos-dev-builds.md:5-55]()
- **[Testing & Benchmarks](#7.3)** — Test commands, benchmarks, and E2E testing details. [AGENTS.md:39-52]()
- **[CI/CD Pipeline](#7.4)** — CI checks, workflows, and artifact preparation. [AGENTS.md:39-45]()[docs/human-only-app-publication.md:5-16]()
- **[Contributing Guidelines](#7.5)** — Contribution expectations, PR evidence, and agent instructions. [CONTRIBUTING.md:7-12]()[.github/pull_request_template.md:10-48]()[AGENTS.md:1-23]()
- **[Coding-Agent Evals](#7.6)** — The coding-agent evaluation and regression harness. [AGENTS.md:91-104]()[CLAUDE.md:3-7]()

Sources: [CONTRIBUTING.md:7-12](), [AGENTS.md:1-23](), [AGENTS.md:39-52](), [AGENTS.md:91-104](), [CLAUDE.md:3-7](), [.github/pull_request_template.md:10-48](), [docs/macos-dev-builds.md:5-55](), [docs/human-only-app-publication.md:5-16](), [scripts/dev/README.md:8-28]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.lock](apps/screenpipe-app-tauri/src-tauri/Cargo.lock)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.toml](apps/screenpipe-app-tauri/src-tauri/Cargo.toml)
- [crates/screenpipe-audio/Cargo.toml](crates/screenpipe-audio/Cargo.toml)
- [crates/screenpipe-screen/Cargo.toml](crates/screenpipe-screen/Cargo.toml)
- [packages/sdk/Cargo.lock](packages/sdk/Cargo.lock)
- [packages/sdk/examples/tauri-app/src-tauri/Cargo.lock](packages/sdk/examples/tauri-app/src-tauri/Cargo.lock)
- [scripts/dev/README.md](scripts/dev/README.md)
- [scripts/dev/pr-evidence](scripts/dev/pr-evidence)
- [scripts/dev/sp-dev-app](scripts/dev/sp-dev-app)
- [scripts/dev/sp-dev-cli](scripts/dev/sp-dev-cli)
- [scripts/dev/sp-update-src](scripts/dev/sp-update-src)

</details>



This page provides a comprehensive technical guide for developers setting up the Screenpipe development environment, cloning the repository, installing dependencies, configuring devcontainer and VM environments, leveraging scripts in `scripts/dev/`, and understanding the Cargo workspace structure. Screenpipe combines robust Rust backend crates for 24/7 AI memory capture with a Tauri-based desktop app frontend built using Bun [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:1-17(), Cargo.toml:1-25]().

---

## Development Environment Setup

Screenpipe supports multi-platform development across macOS, Windows, and Linux. Platform-specific setup involves toolchain configuration, native build dependencies for video capture, OCR, audio processing, and privacy enclaves [CONTRIBUTING.md:16-170]().

### Repository Cloning & Prerequisites

1. **Clone the repository**:
   ```bash
   git clone https://github.com/screenpipe/screenpipe
   cd screenpipe
   ```
2. **Install Rust Toolchain**:
   Managed via `rustup` for edition 2021, targeting Rust version 1.94 or later [Cargo.toml:17-23()]:
   ```bash
   curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
   ```
3. **Install Bun CLI**:
   Used as the JS/TS runtime and package manager for frontend builds, package scripts, and Tauri management [CONTRIBUTING.md:29-32]():
   ```bash
   curl -fsSL https://bun.sh/install | bash
   ```
4. **Platform-Specific Prerequisites**:
   - **macOS**: Requires full Xcode installation (command line tools alone are insufficient), `pkg-config`, `ffmpeg`, `jq`, `cmake`, `git-lfs`, and `wget` [CONTRIBUTING.md:16-27]().
   - **Windows**: Requires Visual Studio 2022 Build Tools with the **Desktop development with C++** workload, `LLVM`, `CMake`, `Git`, and `7zip` [CONTRIBUTING.md:86-103](). Environment variable `LIBCLANG_PATH` must point to LLVM's `bin` directory [CONTRIBUTING.md:107-109]().

Sources: [CONTRIBUTING.md:16-132](), [Cargo.toml:17-25]()

---

### Development Container & Caching Strategies

Screenpipe optimizes developer onboarding and multi-worktree setups by caching immutable native downloads (FFmpeg, FFprobe, Bun sidecars, MLX metallibs, OpenBLAS DLLs) in a machine-wide cache directory [CONTRIBUTING.md:57-67]().

To share native dependencies across concurrent worktrees without downloading artifacts repeatedly, developers can configure absolute environment paths [CONTRIBUTING.md:61-67]():
```bash
export SCREENPIPE_NATIVE_CACHE_DIR="$HOME/.cache/screenpipe/native-deps"
export SCREENPIPE_FRONTEND_CACHE_DIR="$HOME/.cache/screenpipe/frontend-out"
```

Sources: [CONTRIBUTING.md:57-73](), [.gitignore:83-92]()

---

### Cargo Workspace Structure & Crate Map

Screenpipe uses a Cargo workspace layout defined at the repository root [Cargo.toml:5-15]() and within the Tauri desktop app subdirectory [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:5-7]().

```mermaid
graph TD
  Root["Cargo.toml (Workspace Root)"] --> Core["crates/screenpipe-core"]
  Root --> Audio["crates/screenpipe-audio"]
  Root --> Screen["crates/screenpipe-screen"]
  Root --> DB["crates/screenpipe-db"]
  Root --> Vault["crates/screenpipe-vault"]
  Root --> Redact["crates/screenpipe-redact"]
  
  subgraph "Desktop App Workspace"
    TauriApp["apps/screenpipe-app-tauri/src-tauri/Cargo.toml"] --> TauriHelper["tauri-helper"]
    TauriApp --> Core
    TauriApp --> Audio
    TauriApp --> Screen
    TauriApp --> Redact
  end

  Root -.-> TauriApp
```
Title: "Workspace and Crate Architecture"
Sources: [Cargo.toml:5-15](), [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:5-170]()

---

## Build System and Workspace Configuration

The root `Cargo.toml` defines workspace members across `crates/*` while excluding specific UI packages and standalone cross-compilation helpers [Cargo.toml:5-15](). Release profiles are fine-tuned for performance: CPU-intensive processing crates like `screenpipe-screen` and `image` are compiled with `opt-level = 3` to accelerate hot-path pixel loops, downscaling, and perceptual hashing [Cargo.toml:193-198]().

```mermaid
graph LR
  Developer["Developer Environment"] --> BunCmd["bun tauri build"]
  BunCmd --> PreBuild["scripts/pre_build.js"]
  PreBuild --> NativeCache["SCREENPIPE_NATIVE_CACHE_DIR"]
  NativeCache --> CargoBuild["cargo build --release"]
  CargoBuild --> OptProfile["profile.release.package.screenpipe-screen (opt-level 3)"]
  OptProfile --> BinaryOutput["screenpipe binary / Tauri Desktop App"]
```
Title: "Build Flow and Optimization Pipeline"
Sources: [Cargo.toml:170-198](), [CONTRIBUTING.md:131-153]()

---

## References

- `Cargo.toml` [Cargo.toml:1-205]()
- `apps/screenpipe-app-tauri/src-tauri/Cargo.toml` [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:1-179]()
- `CONTRIBUTING.md` [CONTRIBUTING.md:1-170]()
- `.gitignore` [.gitignore:1-108]()

Sources: [Cargo.toml:1-205](), [apps/screenpipe-app-tauri/src-tauri/Cargo.toml:1-179](), [CONTRIBUTING.md:1-170]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [apps/screenpipe-app-tauri/.gitignore](apps/screenpipe-app-tauri/.gitignore)
- [apps/screenpipe-app-tauri/scripts/build-frontend.js](apps/screenpipe-app-tauri/scripts/build-frontend.js)
- [apps/screenpipe-app-tauri/scripts/build-frontend.test.js](apps/screenpipe-app-tauri/scripts/build-frontend.test.js)
- [apps/screenpipe-app-tauri/scripts/find_tools.js](apps/screenpipe-app-tauri/scripts/find_tools.js)
- [apps/screenpipe-app-tauri/scripts/native_dependency_cache.js](apps/screenpipe-app-tauri/scripts/native_dependency_cache.js)
- [apps/screenpipe-app-tauri/scripts/native_dependency_cache.test.js](apps/screenpipe-app-tauri/scripts/native_dependency_cache.test.js)
- [apps/screenpipe-app-tauri/scripts/pre_build.js](apps/screenpipe-app-tauri/scripts/pre_build.js)
- [apps/screenpipe-app-tauri/scripts/setup_openblas.js](apps/screenpipe-app-tauri/scripts/setup_openblas.js)
- [apps/screenpipe-app-tauri/src-tauri/build.rs](apps/screenpipe-app-tauri/src-tauri/build.rs)
- [apps/screenpipe-app-tauri/src-tauri/gen/schemas/acl-manifests.json](apps/screenpipe-app-tauri/src-tauri/gen/schemas/acl-manifests.json)
- [apps/screenpipe-app-tauri/src-tauri/gen/schemas/desktop-schema.json](apps/screenpipe-app-tauri/src-tauri/gen/schemas/desktop-schema.json)
- [apps/screenpipe-app-tauri/src-tauri/gen/schemas/macOS-schema.json](apps/screenpipe-app-tauri/src-tauri/gen/schemas/macOS-schema.json)
- [apps/screenpipe-app-tauri/src-tauri/src/e2e/commands.rs](apps/screenpipe-app-tauri/src-tauri/src/e2e/commands.rs)
- [apps/screenpipe-app-tauri/src-tauri/tauri.beta.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.beta.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.linux.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.linux.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.macos.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.macos.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json)
- [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json](apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json)

</details>



## Purpose and scope

This page describes the supplied build-system implementation for the Tauri desktop app: the pre-build script’s visible platform setup and native-prebuild guard, the visible macOS build-script paths, Cargo target flags, and Tauri bundle configuration. It covers only the supplied file contents; details not present in those excerpts are not inferred. [apps/screenpipe-app-tauri/scripts/pre_build.js:1-87]() [apps/screenpipe-app-tauri/src-tauri/build.rs:5-173]() [.cargo/config.toml:1-29]()

Sources: [apps/screenpipe-app-tauri/scripts/pre_build.js:1-87]() [apps/screenpipe-app-tauri/src-tauri/build.rs:5-173]() [.cargo/config.toml:1-29]()

---

## Overview

The visible build path has two parts. `pre_build.js`, run with Bun, selects platform-specific configuration and imports helpers for OpenBLAS setup, macOS bundle sidecars, tool discovery, dependency caching, and content copying. It exits early when `SCREENPIPE_NATIVE_PREBUILD_COMPLETE=1`, indicating that a system build queue has already completed native prebuild work. [apps/screenpipe-app-tauri/scripts/pre_build.js:5-18]()

Cargo’s Tauri build script contains macOS-specific functions for checking whether the SDK contains VisionKit and compiling the Live Text bridge or a C fallback stub. The Cargo configuration also sets target-specific linker/compiler flags and environment variables. [apps/screenpipe-app-tauri/src-tauri/build.rs:5-20]()[apps/screenpipe-app-tauri/src-tauri/build.rs:22-102]()[.cargo/config.toml:1-24]()

Sources: [apps/screenpipe-app-tauri/scripts/pre_build.js:5-18]() [apps/screenpipe-app-tauri/src-tauri/build.rs:5-20]() [apps/screenpipe-app-tauri/src-tauri/build.rs:22-102]() [.cargo/config.toml:1-24]()

---

## Build System Architecture

The diagram connects the named build components to the code entities that configure or perform the visible work. It does not imply that every imported helper is called in the excerpt shown. [apps/screenpipe-app-tauri/scripts/pre_build.js:5-18]()[apps/screenpipe-app-tauri/scripts/pre_build.js:21-87]()[apps/screenpipe-app-tauri/src-tauri/build.rs:5-102]()[.cargo/config.toml:1-24]()

**Diagram: build orchestration and code entities**

```mermaid
flowchart LR
    prebuild["scripts/pre_build.js"]
    queueGuard["SCREENPIPE_NATIVE_PREBUILD_COMPLETE"]
    platform["os.platform() and process.arch"]
    config["config.windows / config.linux / config.macos"]
    imports["setupOpenBlas / stageMlxBundleResources / cache helpers"]
    cargo["Cargo target configuration"]
    buildRs["src-tauri/build.rs"]
    vision["has_visionkit_sdk()"]
    bridge["build_livetext_bridge()"]
    stub["build_livetext_stub()"]
    tauri["Tauri configuration and bundle"]

    queueGuard --> prebuild
    prebuild --> platform
    platform --> config
    prebuild --> imports
    cargo --> buildRs
    buildRs --> vision
    buildRs --> bridge
    bridge --> stub
    tauri -->|"packages configured resources"| prebuild
```

Sources: [apps/screenpipe-app-tauri/scripts/pre_build.js:5-18]() [apps/screenpipe-app-tauri/scripts/pre_build.js:21-87]() [apps/screenpipe-app-tauri/src-tauri/build.rs:5-20]() [apps/screenpipe-app-tauri/src-tauri/build.rs:22-46]() [.cargo/config.toml:1-24]() [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:13-30]()

---

## Pre-build Script (`pre_build.js`)

The script imports Bun’s shell helper and Node.js modules for filesystem, operating-system, and path operations. It also imports `setupOpenBlas`, `stageMlxBundleResources`, download/tool discovery helpers, native dependency cache helpers, and `copyFileIfChanged`. The visible excerpt establishes those dependencies but does not show their later invocation. [apps/screenpipe-app-tauri/scripts/pre_build.js:5-14]()

### Native-prebuild guard and platform selection

If `SCREENPIPE_NATIVE_PREBUILD_COMPLETE` equals `1`, the script logs that native prebuild has already been completed by the system build queue and exits successfully. Otherwise, it changes its working directory to `src-tauri`, maps `win32`, `darwin`, and `linux` to `windows`, `macos`, and `linux`, and computes a Windows architecture value of `arm64` or `x64`. [apps/screenpipe-app-tauri/scripts/pre_build.js:16-32]()

### Platform dependency configuration

The visible `config` object records platform-specific FFmpeg and OCR settings:

| Platform | Visible configuration |
|---|---|
| Windows | Uses the `ffmpeg-8.0.1-full_build-shared` archive URL for the standard path. Windows ARM64 uses the `tordona/ffmpeg-win-arm64` repository and an asset-name pattern. [apps/screenpipe-app-tauri/scripts/pre_build.js:41-50]() |
| Linux | Lists APT packages for Tesseract, FFmpeg, Tauri and audio dependencies; specifies a static Tesseract binary and English `tessdata_fast` data, plus an FFmpeg static archive. [apps/screenpipe-app-tauri/scripts/pre_build.js:51-79]() |
| macOS | Specifies FFmpeg and FFprobe URLs for ARM and x86_64, as well as an MLX metallib URL. [apps/screenpipe-app-tauri/scripts/pre_build.js:80-86]() |

The excerpt also defines an `exports` object with paths for FFmpeg and Windows LLVM and CMake directories. [apps/screenpipe-app-tauri/scripts/pre_build.js:89-94]()

### Bun binary handling

The visible start of `copyBunBinary()` shows that Windows builds try to locate Bun using `npm config get prefix`, `where.exe bun`, and then `which bun` as a fallback. It checks common install locations and any available npm-prefix paths; if no candidate exists, it throws an error. For a found Windows binary, it selects the Tauri external-binary suffix according to `winArch`. The excerpt also shows Linux’s expected destination name and an early return if that binary already exists; later download behavior is not described here. [apps/screenpipe-app-tauri/scripts/pre_build.js:96-184]()

Sources: [apps/screenpipe-app-tauri/scripts/pre_build.js:5-18]() [apps/screenpipe-app-tauri/scripts/pre_build.js:21-94]() [apps/screenpipe-app-tauri/scripts/pre_build.js:96-184]()

---

## Cargo Build Scripts (`build.rs`)

### VisionKit detection

On macOS, `has_visionkit_sdk()` runs `xcrun --sdk macosx --show-sdk-path`, trims the result, and checks for `System/Library/Frameworks/VisionKit.framework` under that SDK path. [apps/screenpipe-app-tauri/src-tauri/build.rs:5-20]()

### Live Text bridge compilation and fallback

`build_livetext_bridge()` uses Cargo’s `OUT_DIR` for its output and watches `swift/livetext_bridge.swift` with `cargo:rerun-if-changed`. If the Swift source is missing, or the SDK does not contain VisionKit, it calls `build_livetext_stub()` and returns. [apps/screenpipe-app-tauri/src-tauri/build.rs:22-46]()

When the source and SDK are available, the function invokes `swiftc` to compile a static `LiveTextBridge` library targeting macOS 13.0. It selects the target triple based on `CARGO_CFG_TARGET_ARCH`, uses Swift 5 mode, and emits a Cargo warning and falls back to the stub if compilation fails. On success, it adds the output directory to the native link search path, links `livetext_bridge` statically, and weak-links VisionKit so the app can launch on macOS versions below 13. [apps/screenpipe-app-tauri/src-tauri/build.rs:48-102]()

`build_livetext_stub()` writes a C implementation of the `lt_*` functions, compiles it for the target architecture, archives it, and emits Cargo link directives. The stub reports Live Text unavailable and returns error codes for operations. [apps/screenpipe-app-tauri/src-tauri/build.rs:104-173]()

### Native timeline

The excerpt also defines `build_native_timeline()`. It uses `OUT_DIR`, watches the `swift/timeline` directory for changes, and collects source files from that directory for a single Swift compiler invocation. The supplied excerpt ends during source collection, so its compilation and linking behavior is not detailed here. [apps/screenpipe-app-tauri/src-tauri/build.rs:175-195]()

Sources: [apps/screenpipe-app-tauri/src-tauri/build.rs:5-20]() [apps/screenpipe-app-tauri/src-tauri/build.rs:22-102]() [apps/screenpipe-app-tauri/src-tauri/build.rs:104-173]() [apps/screenpipe-app-tauri/src-tauri/build.rs:175-195]()

---

## Tauri Configuration Files

The Tauri configuration variants define frontend commands, bundle targets, resources, and release-specific identity and installer settings.

| Configuration | Visible build and bundle details |
|---|---|
| `tauri.conf.json` | Uses `bun run build`, `../out`, and `http://localhost:1420`; its `externalBin` list is empty. [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:5-25]() |
| `tauri.prod.conf.json` | Uses `bun run build:production`, `../out`, and `http://localhost:3000`; bundles `bun`, creates updater artifacts, and lists app, DMG, DEB, AppImage, and NSIS targets. [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:5-28]() |
| `tauri.beta.conf.json` | Uses the production frontend command and output directory, bundles `bun`, and configures beta identity and updater endpoint. [apps/screenpipe-app-tauri/src-tauri/tauri.beta.conf.json:3-27]() [apps/screenpipe-app-tauri/src-tauri/tauri.beta.conf.json:50-57]() |
| `tauri.enterprise.conf.json` | Uses the production frontend command and output directory, bundles `bun`, and adds enterprise NSIS installer settings, including a custom template and hooks. [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:5-28]() [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:49-62]() |
| `tauri.windows.conf.json` | Targets NSIS and maps Windows native DLLs and assets into the bundle. [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:13-30]() |

### Windows native resources

The Windows configuration maps FFmpeg executables, DLLs and libraries, ONNX Runtime DLLs, Vulkan runtime license, WER DLLs, OpenBLAS DLLs, VC redistributable DLLs, and assets to bundle destinations. These are packaging mappings; the configuration excerpt does not establish how each dependency is obtained or linked during compilation. [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:19-30]()

Sources: [apps/screenpipe-app-tauri/src-tauri/tauri.conf.json:5-25]() [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:5-28]() [apps/screenpipe-app-tauri/src-tauri/tauri.beta.conf.json:3-27]() [apps/screenpipe-app-tauri/src-tauri/tauri.beta.conf.json:50-57]() [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:5-28]() [apps/screenpipe-app-tauri/src-tauri/tauri.enterprise.conf.json:49-62]() [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:13-30]()

---

## Platform Build Flags and ONNX Runtime Setup

`.cargo/config.toml` defines target-specific Rust flags:

| Target | Flags and intent |
|---|---|
| `x86_64-unknown-linux-gnu` | Passes `-Wl,--allow-multiple-definition` to the linker. [.cargo/config.toml:1-2]() |
| `aarch64-apple-darwin` | Sets `target-cpu=apple-m1`, links the Accelerate framework, and links `c++`. The file comment states that the M1 target avoids Whisper.cpp using i8mm instructions available only on M2 and later. [.cargo/config.toml:4-12]() |
| `x86_64-apple-darwin` | Links `c++` and Accelerate. [.cargo/config.toml:14-15]() |

The same file sets `AWS_LC_SYS_PREBUILT_NASM=1`, `CMAKE_POLICY_VERSION_MINIMUM=3.5`, and `LIBSQLITE3_FLAGS=SQLITE_ENABLE_DBPAGE_VTAB`. Its comments describe the NASM setting as using prebuilt Windows NASM objects and the SQLite flag as enabling the `sqlite_dbpage` virtual table. [.cargo/config.toml:17-24]()

For ONNX Runtime, the supplied evidence is the Windows Tauri resource mapping for `onnxruntime*\\lib\\*.dll`; it shows that matching DLLs are included in the bundle. The available files do not show the ONNX Runtime download, linking strategy, or execution-provider selection, so those details are not specified here. [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:19-30]()

Sources: [.cargo/config.toml:1-24]() [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:19-30]()

---

## Dependency Flow Diagram

This diagram distinguishes pre-build configuration from Tauri packaging and Cargo’s visible native compilation path. The Windows ONNX Runtime entry is a resource mapping, not evidence of a compiler or download step. [apps/screenpipe-app-tauri/scripts/pre_build.js:41-87]()[apps/screenpipe-app-tauri/src-tauri/build.rs:22-102]()[apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:19-30]()[apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:19-28]()

**Diagram: dependency preparation, native bridge, and packaging**

```mermaid
flowchart LR
    prebuild["pre_build.js"]
    linuxConfig["config.linux"]
    macConfig["config.macos"]
    winConfig["config.windows"]
    ffmpeg["FFmpeg configuration"]
    tesseract["tesseract and tessdata configuration"]
    openblas["setupOpenBlas import"]
    buildRs["src-tauri/build.rs"]
    swift["swift/livetext_bridge.swift"]
    vision["VisionKit.framework check"]
    fallback["livetext_stub.c"]
    winResources["tauri.windows.conf.json resources"]
    onnx["onnxruntime DLL mapping"]
    bundle["Tauri bundle"]

    prebuild --> linuxConfig
    prebuild --> macConfig
    prebuild --> winConfig
    linuxConfig --> ffmpeg
    linuxConfig --> tesseract
    prebuild --> openblas
    buildRs --> swift
    buildRs --> vision
    vision -->|"unavailable"| fallback
    ffmpeg --> bundle
    tesseract --> bundle
    winResources --> onnx
    onnx --> bundle
```

Sources: [apps/screenpipe-app-tauri/scripts/pre_build.js:5-14]() [apps/screenpipe-app-tauri/scripts/pre_build.js:41-87]() [apps/screenpipe-app-tauri/src-tauri/build.rs:22-46]() [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:19-30]() [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:19-28]()

---

## Code Entity Mapping

| Build concern | Code entity | Role evidenced by the supplied files |
|---|---|---|
| Native prebuild guard | `SCREENPIPE_NATIVE_PREBUILD_COMPLETE` in `pre_build.js` | Exits when the system build queue has marked native prebuild complete. [apps/screenpipe-app-tauri/scripts/pre_build.js:16-18]() |
| Platform configuration | `config` in `pre_build.js` | Holds visible Windows, Linux, and macOS dependency settings. [apps/screenpipe-app-tauri/scripts/pre_build.js:41-87]() |
| OpenBLAS setup | `setupOpenBlas` import in `pre_build.js` | Imported from `setup_openblas.js`; its invocation is outside the supplied excerpt. [apps/screenpipe-app-tauri/scripts/pre_build.js:10-14]() |
| VisionKit detection | `has_visionkit_sdk()` in `build.rs` | Checks for `VisionKit.framework` under the macOS SDK path. [apps/screenpipe-app-tauri/src-tauri/build.rs:5-20]() |
| Live Text bridge | `build_livetext_bridge()` in `build.rs` | Compiles the Swift bridge when its source and VisionKit SDK are available; otherwise selects the stub. [apps/screenpipe-app-tauri/src-tauri/build.rs:22-102]() |
| Live Text fallback | `build_livetext_stub()` in `build.rs` | Builds and links a C fallback implementation. [apps/screenpipe-app-tauri/src-tauri/build.rs:104-173]() |
| Production external binary | `bundle.externalBin` in `tauri.prod.conf.json` | Lists `bun` as an external binary. [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:19-28]() |
| Windows ONNX resources | `bundle.resources` in `tauri.windows.conf.json` | Maps matching ONNX Runtime DLLs into the Windows bundle. [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:19-30]() |

Sources: [apps/screenpipe-app-tauri/scripts/pre_build.js:10-18]() [apps/screenpipe-app-tauri/scripts/pre_build.js:41-87]() [apps/screenpipe-app-tauri/src-tauri/build.rs:5-20]() [apps/screenpipe-app-tauri/src-tauri/build.rs:22-102]() [apps/screenpipe-app-tauri/src-tauri/build.rs:104-173]() [apps/screenpipe-app-tauri/src-tauri/tauri.prod.conf.json:19-28]() [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:19-30]()

---

## Summary

The supplied build files show a Bun pre-build script that selects platform-specific dependency configuration and honors a native-prebuild completion guard, Cargo target flags for Linux and macOS, and a macOS Live Text bridge with a C-stub fallback when the source or VisionKit SDK is unavailable. Tauri variants configure frontend build commands and bundle resources; the Windows configuration explicitly maps ONNX Runtime, OpenBLAS, FFmpeg, and VC runtime files into the bundle. [apps/screenpipe-app-tauri/scripts/pre_build.js:16-18]()[apps/screenpipe-app-tauri/scripts/pre_build.js:41-87]()[apps/screenpipe-app-tauri/src-tauri/build.rs:22-102]()[.cargo/config.toml:1-24]()[apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:19-30]()

Sources: [apps/screenpipe-app-tauri/scripts/pre_build.js:16-18]() [apps/screenpipe-app-tauri/scripts/pre_build.js:41-87]() [apps/screenpipe-app-tauri/src-tauri/build.rs:22-102]() [.cargo/config.toml:1-24]() [apps/screenpipe-app-tauri/src-tauri/tauri.windows.conf.json:19-30]()

---

# Page: Testing & Benchmarks

# Testing & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/e2e/lib.ts](.github/scripts/e2e/lib.ts)
- [.github/scripts/e2e/run-all.ts](.github/scripts/e2e/run-all.ts)
- [.github/scripts/e2e/test-api.ts](.github/scripts/e2e/test-api.ts)
- [.github/scripts/e2e/test-app-launch.ts](.github/scripts/e2e/test-app-launch.ts)
- [.github/scripts/e2e/test-capture-fidelity.ts](.github/scripts/e2e/test-capture-fidelity.ts)
- [.github/scripts/e2e/test-chat.ts](.github/scripts/e2e/test-chat.ts)
- [.github/scripts/e2e/test-main-window.ts](.github/scripts/e2e/test-main-window.ts)
- [.github/scripts/e2e/test-onboarding.ts](.github/scripts/e2e/test-onboarding.ts)
- [.github/scripts/e2e/test-permissions.ts](.github/scripts/e2e/test-permissions.ts)
- [.github/scripts/e2e/test-recording.ts](.github/scripts/e2e/test-recording.ts)
- [.github/scripts/e2e/test-settings.ts](.github/scripts/e2e/test-settings.ts)
- [.github/workflows/e2e-macos.yml](.github/workflows/e2e-macos.yml)
- [apps/screenpipe-app-tauri/bun.lock](apps/screenpipe-app-tauri/bun.lock)
- [apps/screenpipe-app-tauri/components/__tests__/chat-sidebar-archive-all.test.tsx](apps/screenpipe-app-tauri/components/__tests__/chat-sidebar-archive-all.test.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/engine-startup.test.tsx](apps/screenpipe-app-tauri/components/onboarding/engine-startup.test.tsx)
- [apps/screenpipe-app-tauri/components/onboarding/engine-startup.tsx](apps/screenpipe-app-tauri/components/onboarding/engine-startup.tsx)
- [apps/screenpipe-app-tauri/e2e/COVERAGE.md](apps/screenpipe-app-tauri/e2e/COVERAGE.md)
- [apps/screenpipe-app-tauri/e2e/README.md](apps/screenpipe-app-tauri/e2e/README.md)
- [apps/screenpipe-app-tauri/e2e/coverage-map.json](apps/screenpipe-app-tauri/e2e/coverage-map.json)
- [apps/screenpipe-app-tauri/e2e/helpers/api-utils.ts](apps/screenpipe-app-tauri/e2e/helpers/api-utils.ts)
- [apps/screenpipe-app-tauri/e2e/helpers/app-launcher.ts](apps/screenpipe-app-tauri/e2e/helpers/app-launcher.ts)
- [apps/screenpipe-app-tauri/e2e/helpers/reporter-utils.ts](apps/screenpipe-app-tauri/e2e/helpers/reporter-utils.ts)
- [apps/screenpipe-app-tauri/e2e/helpers/test-utils.ts](apps/screenpipe-app-tauri/e2e/helpers/test-utils.ts)
- [apps/screenpipe-app-tauri/e2e/specs/api-search-stress.spec.ts](apps/screenpipe-app-tauri/e2e/specs/api-search-stress.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/app-lifecycle.spec.ts](apps/screenpipe-app-tauri/e2e/specs/app-lifecycle.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/chat-settings-background-stream.spec.ts](apps/screenpipe-app-tauri/e2e/specs/chat-settings-background-stream.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/home-window.spec.ts](apps/screenpipe-app-tauri/e2e/specs/home-window.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/main-overlay-visibility.spec.ts](apps/screenpipe-app-tauri/e2e/specs/main-overlay-visibility.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/main-window-close-reopen.spec.ts](apps/screenpipe-app-tauri/e2e/specs/main-window-close-reopen.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/privacy-api-auth-enforcement.spec.ts](apps/screenpipe-app-tauri/e2e/specs/privacy-api-auth-enforcement.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/privacy-api-auth.spec.ts](apps/screenpipe-app-tauri/e2e/specs/privacy-api-auth.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/privacy-installed-apps.spec.ts](apps/screenpipe-app-tauri/e2e/specs/privacy-installed-apps.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/settings-sections.spec.ts](apps/screenpipe-app-tauri/e2e/specs/settings-sections.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/timeline.spec.ts](apps/screenpipe-app-tauri/e2e/specs/timeline.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/tray-search.spec.ts](apps/screenpipe-app-tauri/e2e/specs/tray-search.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/updater-banner.spec.ts](apps/screenpipe-app-tauri/e2e/specs/updater-banner.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/windows-core-recording.spec.ts](apps/screenpipe-app-tauri/e2e/specs/windows-core-recording.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/windows-system-integration.spec.ts](apps/screenpipe-app-tauri/e2e/specs/windows-system-integration.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/windows-user-journey.spec.ts](apps/screenpipe-app-tauri/e2e/specs/windows-user-journey.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/zz-account-stale-subscription.spec.ts](apps/screenpipe-app-tauri/e2e/specs/zz-account-stale-subscription.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/zz-logout-resurrect.spec.ts](apps/screenpipe-app-tauri/e2e/specs/zz-logout-resurrect.spec.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/context-pruning.test.ts](apps/screenpipe-app-tauri/lib/__tests__/context-pruning.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/timeline-liveness.test.ts](apps/screenpipe-app-tauri/lib/hooks/__tests__/timeline-liveness.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/timeline-liveness.ts](apps/screenpipe-app-tauri/lib/hooks/timeline-liveness.ts)
- [apps/screenpipe-app-tauri/package.json](apps/screenpipe-app-tauri/package.json)
- [apps/screenpipe-app-tauri/scripts/eval-pi-compaction.ts](apps/screenpipe-app-tauri/scripts/eval-pi-compaction.ts)
- [apps/screenpipe-app-tauri/vitest.config.ts](apps/screenpipe-app-tauri/vitest.config.ts)
- [crates/screenpipe-audio/src/speaker/prepare_segments.rs](crates/screenpipe-audio/src/speaker/prepare_segments.rs)
- [crates/screenpipe-audio/src/vad/mod.rs](crates/screenpipe-audio/src/vad/mod.rs)
- [crates/screenpipe-audio/src/vad/webrtc.rs](crates/screenpipe-audio/src/vad/webrtc.rs)
- [crates/screenpipe-audio/tests/accuracy_test.rs](crates/screenpipe-audio/tests/accuracy_test.rs)
- [crates/screenpipe-audio/tests/audio_pipeline_benchmark/cross_device_benchmark.rs](crates/screenpipe-audio/tests/audio_pipeline_benchmark/cross_device_benchmark.rs)
- [crates/screenpipe-audio/tests/audio_pipeline_benchmark/ground_truth.rs](crates/screenpipe-audio/tests/audio_pipeline_benchmark/ground_truth.rs)
- [crates/screenpipe-audio/tests/audio_pipeline_benchmark/main.rs](crates/screenpipe-audio/tests/audio_pipeline_benchmark/main.rs)
- [crates/screenpipe-audio/tests/audio_pipeline_benchmark/meeting_benchmark.rs](crates/screenpipe-audio/tests/audio_pipeline_benchmark/meeting_benchmark.rs)
- [crates/screenpipe-audio/tests/audio_pipeline_benchmark/pipeline_benchmark.rs](crates/screenpipe-audio/tests/audio_pipeline_benchmark/pipeline_benchmark.rs)
- [crates/screenpipe-audio/tests/audio_pipeline_benchmark/quality_regression.rs](crates/screenpipe-audio/tests/audio_pipeline_benchmark/quality_regression.rs)
- [crates/screenpipe-audio/tests/audio_pipeline_benchmark/vad_benchmark.rs](crates/screenpipe-audio/tests/audio_pipeline_benchmark/vad_benchmark.rs)
- [crates/screenpipe-audio/tests/batch_deferral_test.rs](crates/screenpipe-audio/tests/batch_deferral_test.rs)
- [crates/screenpipe-audio/tests/channel_lag_test.rs](crates/screenpipe-audio/tests/channel_lag_test.rs)
- [crates/screenpipe-audio/tests/core_tests.rs](crates/screenpipe-audio/tests/core_tests.rs)
- [crates/screenpipe-audio/tests/dedup_benchmark/integration.rs](crates/screenpipe-audio/tests/dedup_benchmark/integration.rs)
- [crates/screenpipe-audio/tests/vad_frame_continuity_test.rs](crates/screenpipe-audio/tests/vad_frame_continuity_test.rs)
- [crates/screenpipe-audio/tests/vad_min_speech_ratio_gate_test.rs](crates/screenpipe-audio/tests/vad_min_speech_ratio_gate_test.rs)
- [crates/screenpipe-core/assets/extensions/context-pruning.ts](crates/screenpipe-core/assets/extensions/context-pruning.ts)
- [crates/screenpipe-core/assets/pi-context-compaction.test.ts](crates/screenpipe-core/assets/pi-context-compaction.test.ts)
- [crates/screenpipe-core/assets/pi-summary-budget.patch](crates/screenpipe-core/assets/pi-summary-budget.patch)
- [crates/screenpipe-core/assets/pi-summary-chunks.patch](crates/screenpipe-core/assets/pi-summary-chunks.patch)
- [crates/screenpipe-core/assets/pi-transport-cause.patch](crates/screenpipe-core/assets/pi-transport-cause.patch)
- [crates/screenpipe-core/assets/pi-transport-cause.test.ts](crates/screenpipe-core/assets/pi-transport-cause.test.ts)
- [crates/screenpipe-core/src/agents/pi_compaction.rs](crates/screenpipe-core/src/agents/pi_compaction.rs)
- [packages/ai-gateway/src/test/experiential-hybrid.integration.test.ts](packages/ai-gateway/src/test/experiential-hybrid.integration.test.ts)

</details>



This page describes the comprehensive testing and benchmarking infrastructure for the Screenpipe Rust workspace and the Tauri desktop application. It covers layers of automated verification, from unit and integration tests to end-to-end (E2E) platform-specific behavioral validation, coverage dashboards (`apps/screenpipe-app-tauri/e2e/COVERAGE.md`), and benchmark suites for OCR, Speech-to-Text (STT), database performance, and audio pipelines.

Sources: [apps/screenpipe-app-tauri/e2e/COVERAGE.md:1-16](), [apps/screenpipe-app-tauri/e2e/README.md:1-6]()

---

## Test Organization

Testing in Screenpipe is stratified into three primary levels, ensuring thorough quality assurance across subsystems and platforms:

- **Inline Unit Tests**: Rust unit tests embedded within source files guarded by `#[cfg(test)]`. They verify low-level logic, algorithms, and data transformations (e.g., component-level tests in `engine-startup.test.tsx`).
- **Integration Tests**: Located in dedicated `tests/*.rs` files within each crate (e.g., `crates/screenpipe-db/tests/db.rs` and audio pipeline benchmarks in `crates/screenpipe-audio/tests/`). These focus on crate boundaries, database schema migrations, blob insertions, and FTS5 search correctness.
- **End-to-End (E2E) UI Specs**: TypeScript test suites powered by WebdriverIO (`apps/screenpipe-app-tauri/e2e/specs/`) to automate realistic user interactions and system integration tests on macOS, Windows, and Linux.

### Core Test Suites and Their Focus

| Category | Crate / App | Location | Purpose |
| :--- | :--- | :--- | :--- |
| Database | `screenpipe-db` | `crates/screenpipe-db/tests/db.rs` | Insert/search OCR and audio data, test FTS5, migrations, and query ordering. |
| Audio Pipeline | `screenpipe-audio` | `crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs` | Test meeting-aware mic follow state machine and device health holdoffs. |
| Windows UI User Journey | `screenpipe-app-tauri` | `apps/screenpipe-app-tauri/e2e/specs/windows-user-journey.spec.ts` | Drives cross-window UX from Home UI to Search and Timeline. |
| Settings Sections | `screenpipe-app-tauri` | `apps/screenpipe-app-tauri/e2e/specs/settings-sections.spec.ts` | Confirm all settings subsections load and render without errors. |
| Windows System Integration | `screenpipe-app-tauri` | `apps/screenpipe-app-tauri/e2e/specs/windows-system-integration.spec.ts` | Validates display enumeration, isolated E2E data directory, and native DLL staging. |
| Onboarding Engine Startup | `screenpipe-app-tauri` | `apps/screenpipe-app-tauri/components/onboarding/engine-startup.test.tsx` | Vitest suite verifying engine health checks, timeout thresholds, and boot phases. |

Sources: [apps/screenpipe-app-tauri/e2e/README.md:1-3](), [apps/screenpipe-app-tauri/e2e/specs/windows-user-journey.spec.ts:6-11](), [apps/screenpipe-app-tauri/e2e/specs/settings-sections.spec.ts:38-53](), [apps/screenpipe-app-tauri/e2e/specs/windows-system-integration.spec.ts:5-12](), [apps/screenpipe-app-tauri/components/onboarding/engine-startup.test.tsx:1-85]()

---

## System Topology & Code Entities

This diagram bridges natural language testing concepts into concrete code artifacts, associating testing subsystems with their respective files and modules.

```mermaid
graph TD
    subgraph "Storage_Layer"
        DB_MGR["DatabaseManager (`crates/screenpipe-db/src/lib.rs`)"]
        MIGRATIONS["DB Migrations (`crates/screenpipe-db/src/migrations`)"]
        DB_TESTS["DB Integration Tests (`crates/screenpipe-db/tests/db.rs`)"]
    end

    subgraph "Audio_Pipeline"
        AUDIO_MGR["AudioManager (`crates/screenpipe-audio`)"]
        MEETING_PIGGY["Meeting Piggyback (`crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs`)"]
        AUDIO_BENCH["Audio Pipeline Benchmarks (`crates/screenpipe-audio/tests/audio_pipeline_benchmark`)"]
    end

    subgraph "Desktop_E2E"
        WDIO["WebdriverIO Runner (`apps/screenpipe-app-tauri/e2e/wdio.conf.ts`)"]
        APP_LAUNCHER["App Launcher (`apps/screenpipe-app-tauri/e2e/helpers/app-launcher.ts`)"]
        USER_JOURNEY["Windows User Journey (`apps/screenpipe-app-tauri/e2e/specs/windows-user-journey.spec.ts`)"]
        SETTINGS_SPEC["Settings Sections (`apps/screenpipe-app-tauri/e2e/specs/settings-sections.spec.ts`)"]
        SYS_INTEG["Windows System Integration (`apps/screenpipe-app-tauri/e2e/specs/windows-system-integration.spec.ts`)"]
    end

    DB_TESTS -->|"exercise"| DB_MGR
    DB_MGR -->|"migrates"| MIGRATIONS
    AUDIO_MGR -->|"manages"| MEETING_PIGGY
    AUDIO_BENCH -->|"benchmarks"| AUDIO_MGR
    WDIO -->|"orchestrates"| APP_LAUNCHER
    APP_LAUNCHER -->|"spawns"| USER_JOURNEY
    WDIO -->|"executes"| SETTINGS_SPEC
    WDIO -->|"executes"| SYS_INTEG
```

Sources: [crates/screenpipe-db/tests/db.rs:1-40](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:1-35](), [apps/screenpipe-app-tauri/e2e/helpers/app-launcher.ts:1-38](), [apps/screenpipe-app-tauri/e2e/specs/windows-user-journey.spec.ts:6-16](), [apps/screenpipe-app-tauri/e2e/specs/settings-sections.spec.ts:38-45](), [apps/screenpipe-app-tauri/e2e/specs/windows-system-integration.spec.ts:5-15]()

---

## Integration & Regression Testing

### Audio Processing & Hardware Integration

- **MicFollow State Machine**: The `meeting_piggyback` component in `screenpipe-audio` uses an event-driven state machine to avoid SCO negotiation storms with Bluetooth microphones, adapting capture states dynamically [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:19-55]().
- **Process Tap Stability**: Process tap audio capture incorporates strict platform version checks and availability validation [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-30]().
- **Holdoffs and Damping**: A release holdoff (`MIC_RELEASE_HOLDOFF_MS`) keeps audio capture active during momentary device disconnections [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:90-110]().

### UI & System Integration

- **Isolated E2E Data Directory**: System integration specs verify that tests execute against `.e2e/` data stores rather than production user directories (`.screenpipe/.e2e`) [apps/screenpipe-app-tauri/e2e/helpers/app-launcher.ts:70-75](), [apps/screenpipe-app-tauri/e2e/specs/windows-system-integration.spec.ts:200-210]().
- **Native DLL Staging**: Windows integration tests assert that ONNX Runtime native DLLs (`onnxruntime*.dll`) are correctly staged beside the debug application binary [apps/screenpipe-app-tauri/e2e/specs/windows-system-integration.spec.ts:214-222]().
- **Engine Startup Validation**: Vitest unit tests in `engine-startup.test.tsx` validate health payloads (`/health`), non-blocking 503 degraded states (e.g., meetings-only audio waiting for a meeting), and startup timeout bounds (`MAX_ENGINE_WAIT_MS`, `STUCK_TIMEOUT_MS`) [apps/screenpipe-app-tauri/components/onboarding/engine-startup.tsx:35-70](), [apps/screenpipe-app-tauri/components/onboarding/engine-startup.test.tsx:95-122]().

Sources: [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:19-110](), [apps/screenpipe-app-tauri/e2e/helpers/app-launcher.ts:70-75](), [apps/screenpipe-app-tauri/e2e/specs/windows-system-integration.spec.ts:200-222](), [apps/screenpipe-app-tauri/components/onboarding/engine-startup.tsx:35-70](), [apps/screenpipe-app-tauri/components/onboarding/engine-startup.test.tsx:95-122]()

---

## End-to-End (E2E) Infrastructure & Coverage Dashboards

Screenpipe's E2E infrastructure relies on `tauri-plugin-webdriver` and WebdriverIO (`apps/screenpipe-app-tauri/e2e/wdio.conf.ts`) to validate cross-platform Tauri desktop app behaviors.

### Coverage Dashboards (`COVERAGE.md`)

Behavioral coverage is tracked via `apps/screenpipe-app-tauri/e2e/COVERAGE.md` and `apps/screenpipe-app-tauri/e2e/coverage-map.json`. It evaluates features and layers weighted by confidence (`strong`, `partial`, `conditional`, `smoke`) and criticality (`high`, `medium`, `low`):

- **Platform Summary**: Tracks test specs, declared test blocks, and weighted points across Windows, macOS, and Linux [apps/screenpipe-app-tauri/e2e/COVERAGE.md:22-29]().
- **Layer Matrix**: Covers layers such as `audio-device`, `auth`, `billing`, `capture-ocr`, `chat-ai`, `local-api`, `notifications`, `onboarding`, `os-integration`, `performance`, `pipes`, `real-ui-e2e`, `settings`, `storage-privacy`, `tauri-command`, and `window-lifecycle` [apps/screenpipe-app-tauri/e2e/COVERAGE.md:36-57]().
- **Critical Feature Matrix**: Asserts core user paths such as app launch, home to floating search, timeline navigation, local API auth enforcement, database hard-fault fail-closed containment, and settings UX [apps/screenpipe-app-tauri/e2e/COVERAGE.md:58-82]().

Sources: [apps/screenpipe-app-tauri/e2e/COVERAGE.md:1-82](), [apps/screenpipe-app-tauri/e2e/coverage-map.json:1-35]()

---

### E2E Test Execution Flow

```mermaid
sequenceDiagram
    participant WDIO as "WebdriverIO Runner (`e2e/wdio.conf.ts`)"
    participant Launcher as "App Launcher (`app-launcher.ts`)"
    participant Tauri as "Tauri App (`screenpipe-app-tauri`)"
    participant Server as "Embedded Server (`server.rs`)"

    WDIO->>Launcher: Invoke test runner
    Launcher->>Tauri: Spawn binary with E2E flags (`NEXT_PUBLIC_SCREENPIPE_E2E=true`)
    Tauri->>Server: Start embedded server on `SCREENPIPE_FOCUS_PORT`
    WDIO->>Server: HTTP API probes & `/notify` requests
    Server-->>WDIO: JSON responses & health snapshots
    WDIO->>Tauri: Simulate WebDriver actions & assertions
```

Sources: [apps/screenpipe-app-tauri/e2e/README.md:9-28](), [apps/screenpipe-app-tauri/e2e/helpers/app-launcher.ts:23-38](), [apps/screenpipe-app-tauri/e2e/specs/windows-user-journey.spec.ts:26-51]()

---

## Benchmarks & Performance Tracking

Performance benchmarks run automatically to prevent regressions in OCR, STT, database throughput, and audio pipelines:

- **OCR & STT Benchmarks**: Measure throughput and accuracy across platform engines (Apple VisionKit, Tesseract, Whisper, Deepgram) under controlled test loads.
- **Audio Pipeline Benchmarks**: Located in `crates/screenpipe-audio/tests/audio_pipeline_benchmark/`, these suites measure VAD latency, continuity, meeting detection, and cross-device audio recording performance.
- **HD Capture Benchmarking**: Validates high-fps screen capture (`POST /capture/hd/start`), ensuring MP4 chunk generation on disk runs concurrently with OCR database indexing [apps/screenpipe-app-tauri/e2e/README.md:70-85]().

Sources: [apps/screenpipe-app-tauri/e2e/README.md:70-85](), [crates/screenpipe-audio/tests/audio_pipeline_benchmark/pipeline_benchmark.rs:1-10]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/screenpipe-cli/SKILL.md](.claude/skills/screenpipe-cli/SKILL.md)
- [.github/actions/setup-sccache/action.yml](.github/actions/setup-sccache/action.yml)
- [.github/ci/ort-smoke/Cargo.toml](.github/ci/ort-smoke/Cargo.toml)
- [.github/ci/ort-smoke/src/main.rs](.github/ci/ort-smoke/src/main.rs)
- [.github/scripts/assert_windows_audio_rms.ps1](.github/scripts/assert_windows_audio_rms.ps1)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/close-inactive.yml](.github/workflows/close-inactive.yml)
- [.github/workflows/e2e-test.yml](.github/workflows/e2e-test.yml)
- [.github/workflows/ort-init-smoke.yml](.github/workflows/ort-init-smoke.yml)
- [.github/workflows/release-app.yml](.github/workflows/release-app.yml)
- [.github/workflows/release-browser-extension.yml](.github/workflows/release-browser-extension.yml)
- [.github/workflows/release-cli.yml](.github/workflows/release-cli.yml)
- [.github/workflows/sentry-cleanup.yml](.github/workflows/sentry-cleanup.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [.github/workflows/test-cli-npm.yml](.github/workflows/test-cli-npm.yml)
- [.github/workflows/test-frontend.yml](.github/workflows/test-frontend.yml)
- [.github/workflows/test-signing.yml](.github/workflows/test-signing.yml)
- [.github/workflows/windows-integration-test.yml](.github/workflows/windows-integration-test.yml)
- [apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts](apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts)
- [crates/screenpipe-core/assets/skills/screenpipe-cli/SKILL.md](crates/screenpipe-core/assets/skills/screenpipe-cli/SKILL.md)
- [crates/screenpipe-core/examples/pi-settings-migrate.rs](crates/screenpipe-core/examples/pi-settings-migrate.rs)

</details>



## Overview and Scope

This page describes the GitHub Actions workflows and test flows evidenced in the provided workflow files: Rust CI (`ci.yml`), code-quality checks (`style.yml`), frontend tests, Windows E2E and CLI integration tests, benchmark jobs, and selected release-workflow setup. The available workflow excerpts do not establish a dedicated secret-scanning job or provide enough detail to document all release artifact-generation steps; those areas are called out explicitly rather than inferred. [.github/workflows/ci.yml:9-42](), [.github/workflows/style.yml:5-35](), [.github/workflows/test-frontend.yml:4-7](), [.github/workflows/e2e-test.yml:5-30](), [.github/workflows/windows-integration-test.yml:5-29](), [.github/workflows/benchmark.yml:1-16](), [.github/workflows/release-app.yml:8-38]()

The workflows use path filters, job conditions, runner selection, caches, and concurrency groups to route work and limit redundant execution. Some workflows also upload benchmark or test-evidence artifacts. [.github/workflows/ci.yml:11-40](), [.github/workflows/style.yml:7-43](), [.github/workflows/test-frontend.yml:49-55](), [.github/workflows/e2e-test.yml:10-28](), [.github/workflows/benchmark.yml:3-14]()

Sources: [.github/workflows/ci.yml:9-42](), [.github/workflows/style.yml:5-35](), [.github/workflows/test-frontend.yml:4-7](), [.github/workflows/e2e-test.yml:5-30](), [.github/workflows/windows-integration-test.yml:5-29](), [.github/workflows/benchmark.yml:1-16](), [.github/workflows/release-app.yml:8-38]()

---

## Workflow Architecture and Data Flow

The primary validation workflows are triggered by pushes and pull requests, often with path-based routing. The E2E and Windows CLI integration workflows also support scheduled and manual runs; the benchmark workflow supports scheduled and manual runs. The CLI release workflow runs for version-tag pushes or manual dispatch, while the desktop app release excerpt is configured for manual dispatch. [.github/workflows/ci.yml:11-31](), [.github/workflows/style.yml:7-12](), [.github/workflows/test-frontend.yml:6-47](), [.github/workflows/e2e-test.yml:10-18](), [.github/workflows/windows-integration-test.yml:7-15](), [.github/workflows/benchmark.yml:3-7](), [.github/workflows/release-cli.yml:10-25](), [.github/workflows/release-app.yml:8-30]()

**Diagram: Workflow triggers and validation routes**

```mermaid
flowchart TB
    PUSH["Push to main"]
    PR["Pull request"]
    SCHEDULE["Scheduled run"]
    MANUAL["Manual dispatch"]
    TAG["Tag push v*"]
    CI["ci.yml: test-ubuntu and test-windows"]
    STYLE["style.yml: path-routed quality jobs"]
    FRONTEND["test-frontend.yml: frontend test flows"]
    E2E["e2e-test.yml: desktop E2E routing"]
    WINCLI["windows-integration-test.yml: CLI test routing"]
    BENCH["benchmark.yml: benchmark jobs"]
    CLIREL["release-cli.yml: CLI release"]
    APPREL["release-app.yml: desktop release dispatch"]

    PUSH --> CI
    PR --> CI
    PUSH --> STYLE
    PR --> STYLE
    PUSH --> FRONTEND
    PR --> FRONTEND
    PUSH --> E2E
    PR --> E2E
    SCHEDULE --> E2E
    MANUAL --> E2E
    PUSH --> WINCLI
    PR --> WINCLI
    SCHEDULE --> WINCLI
    MANUAL --> WINCLI
    SCHEDULE --> BENCH
    MANUAL --> BENCH
    TAG --> CLIREL
    MANUAL --> CLIREL
    MANUAL --> APPREL
```

Sources: [.github/workflows/ci.yml:11-31](), [.github/workflows/style.yml:7-12](), [.github/workflows/test-frontend.yml:6-47](), [.github/workflows/e2e-test.yml:10-18](), [.github/workflows/windows-integration-test.yml:7-15](), [.github/workflows/benchmark.yml:3-7](), [.github/workflows/release-cli.yml:10-25](), [.github/workflows/release-app.yml:8-30]()

**Diagram: Natural-language validation goals mapped to workflow entities**

```mermaid
flowchart LR
    RUST["Validate Rust changes"]
    RUSTWF["ci.yml"]
    QUALITY["Check formatting and lint"]
    STYLEWF["style.yml: lint"]
    FRONTENDGOAL["Test frontend changes"]
    FRONTENDWF["test-frontend.yml: test-frontend"]
    E2EGOAL["Exercise desktop runtime"]
    E2EWF["e2e-test.yml: changes and windows-e2e-test"]
    CLIGOAL["Exercise Windows CLI"]
    CLIWF["windows-integration-test.yml: changes and test-windows"]
    PERF["Measure OCR and STT"]
    BENCHWF["benchmark.yml: apple_ocr_benchmark, tesseract_ocr_benchmark, windows_ocr_benchmark, stt_benchmark"]

    RUST --> RUSTWF
    QUALITY --> STYLEWF
    FRONTENDGOAL --> FRONTENDWF
    E2EGOAL --> E2EWF
    CLIGOAL --> CLIWF
    PERF --> BENCHWF
```

Sources: [.github/workflows/ci.yml:9-42](), [.github/workflows/style.yml:5-35](), [.github/workflows/test-frontend.yml:4-7](), [.github/workflows/e2e-test.yml:30-69](), [.github/workflows/windows-integration-test.yml:29-66](), [.github/workflows/benchmark.yml:16-23]()

---

## Continuous Integration (`ci.yml`)

The `Rust CI` workflow runs on pushes to `main` and pull requests when configured paths change. Its path filters include Rust sources, core assets, a Pi compaction evaluation script, Cargo manifests and lockfiles, and selected CI files. Workflow concurrency is grouped by workflow, event type, and ref, with in-progress runs cancelled for newer revisions in the same group. [.github/workflows/ci.yml:9-37]()

### Test Jobs and Steps

- **Windows SQLite recovery (`test-sqlite-recovery-windows`)**: runs on `windows-2022`, has a 15-minute timeout, sets up stable Rust, and runs `cargo test --locked -p screenpipe-sqlite-recovery -- --nocapture`. [.github/workflows/ci.yml:42-56]()
- **Ubuntu workspace tests (`test-ubuntu`)**: runs on `ubuntu-latest` with a 90-minute timeout. It checks out the repository, sets up stable Rust, restores a `Swatinem/rust-cache` cache using `shared-key: ci-test-ubuntu`, configures the shared R2-backed `sccache` action, installs Bun and system dependencies, runs the Pi context compaction runtime evaluation, copies the OCR test image, and runs `cargo test --workspace --exclude screenpipe-rfdetr-mlx`. [.github/workflows/ci.yml:58-121]()
- **Windows tests (`test-windows`)**: runs on `windows-2022` with a 120-minute timeout and sets `ONNXRUNTIME_VERSION` to `1.24.2`. The provided excerpt shows checkout, Node setup, Rust installation and toolchain setup, and the beginning of the cache configuration. The remainder of this job is not available in the supplied excerpt, so its later test and artifact steps are not described here. [.github/workflows/ci.yml:123-173]()

The Ubuntu job disables the Rust toolchain action’s built-in cache because the workflow uses an explicit `Swatinem/rust-cache@v2` layer. That cache step is allowed to fail without failing the job, and the workflow configures `sccache` after it. [.github/workflows/ci.yml:68-103]()

**Diagram: `test-ubuntu` execution flow**

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant Runner as "test-ubuntu on ubuntu-latest"
    participant RustCache as "Swatinem/rust-cache@v2"
    participant Sccache as "setup-sccache action"
    participant Tests as "cargo test workspace"

    GH->>Runner: "Checkout"
    Runner->>Runner: "Set up stable Rust"
    Runner->>RustCache: "Restore or save ci-test-ubuntu cache"
    Runner->>Sccache: "Configure shared R2 compile cache"
    Runner->>Runner: "Install dependencies and run Pi compaction eval"
    Runner->>Tests: "Run workspace tests excluding screenpipe-rfdetr-mlx"
    Tests-->>GH: "Job result"
```

Sources: [.github/workflows/ci.yml:58-121]()

Sources: [.github/workflows/ci.yml:9-37](), [.github/workflows/ci.yml:42-56](), [.github/workflows/ci.yml:58-121](), [.github/workflows/ci.yml:123-173]()

---

## Code Quality and Style Checks (`style.yml`)

The `Code Quality & Optimization` workflow runs for pushes and pull requests on `main`. Its `changes` job classifies changed paths into `rust`, `lockfiles`, `frontend`, and `coverage` outputs; downstream jobs use those outputs or the `full-ci` pull-request label to decide whether to run. The workflow cancels older runs sharing its event/ref concurrency group. [.github/workflows/style.yml:5-43]()

### Key Tasks

- **Rust formatting and Clippy (`lint`)**: runs when Rust paths change or a pull request has the `full-ci` label. It installs dependencies, uses `rust-toolchain.toml` through the toolchain action, installs `clippy` and `rustfmt`, runs `cargo fmt --all -- --check`, and runs Clippy while excluding `screenpipe-rfdetr-mlx`, `screenpipe-screen`, and `screenpipe-audio`. [.github/workflows/style.yml:76-109]()
- **Dependency and performance checks (`optimize`)**: runs `cargo-machete`, installs dependencies and Cargo tools, then runs `cargo audit`, `cargo deny check bans`, and `cargo consolidate` for the workspace and `packages/sdk`. The audit, bans check, and consolidation steps use `continue-on-error: true`, so they are informational rather than blocking gates in this job. [.github/workflows/style.yml:111-150]()
- **Lockfile freshness (`lockfiles`)**: runs when Cargo manifests, lockfiles, toolchain configuration, the lock regeneration script, or the workflow change. It executes `./scripts/regenerate-locks.sh --check`. [.github/workflows/style.yml:152-172]()
- **Frontend dead-code checks (`knip`)**: runs when frontend paths change or the `full-ci` label is present. From `apps/screenpipe-app-tauri`, it installs dependencies with `bun install --frozen-lockfile` and runs Knip over files, dependencies, and unlisted imports. [.github/workflows/style.yml:174-193]()
- **Coverage dashboard routing**: the `changes` job has a `coverage` output based on E2E, script, test, crate-test, and coverage-documentation paths. The supplied excerpt ends before the corresponding downstream job implementation, so that implementation is not detailed here. [.github/workflows/style.yml:26-35](), [.github/workflows/style.yml:67-74]()

**Diagram: `style.yml` path classification and jobs**

```mermaid
flowchart LR
    CHANGES["changes: dorny/paths-filter@v4"]
    RUST["rust output"]
    LOCK["lockfiles output"]
    FRONT["frontend output"]
    COVERAGE["coverage output"]
    LINT["lint: cargo fmt and cargo clippy"]
    OPTIMIZE["optimize: machete, audit, deny, consolidate"]
    LOCKCHECK["lockfiles: regenerate-locks.sh --check"]
    KNIP["knip: frontend dead-code check"]
    FULLCI["pull request label: full-ci"]

    CHANGES --> RUST --> LINT
    RUST --> OPTIMIZE
    CHANGES --> LOCK --> LOCKCHECK
    CHANGES --> FRONT --> KNIP
    CHANGES --> COVERAGE
    FULLCI --> LINT
    FULLCI --> OPTIMIZE
    FULLCI --> LOCKCHECK
    FULLCI --> KNIP
```

Sources: [.github/workflows/style.yml:26-74](), [.github/workflows/style.yml:76-109](), [.github/workflows/style.yml:111-150](), [.github/workflows/style.yml:152-193]()

Sources: [.github/workflows/style.yml:5-43](), [.github/workflows/style.yml:45-74](), [.github/workflows/style.yml:76-109](), [.github/workflows/style.yml:111-150](), [.github/workflows/style.yml:152-193]()

---

## Desktop Application Release (`release-app.yml`)

The available `Release App` excerpt shows a manually dispatched workflow with inputs for a commit SHA, expected version, community-testing requirement, runner selection, and dry-run behavior. Its concurrency group is keyed by event and requested commit (or the triggering SHA), and it cancels an in-progress run in the same group. [.github/workflows/release-app.yml:8-37]()

### Release Revision Validation and Runner Selection

The `check_commit` job checks out full Git history, requires a full 40-character commit SHA, resolves it to a commit, verifies it is an ancestor of `origin/main`, and compares the version in the target commit’s app `Cargo.toml` and `Cargo.lock`. If an expected version input was supplied, that value must match as well. The job exposes the validated SHA and version as outputs. [.github/workflows/release-app.yml:38-94]()

The workflow then checks the commit message for release-related prefixes and chooses runner labels. With `force_github_runners` enabled it selects GitHub-hosted runner labels; otherwise it selects the listed `screenpipe-release-*` labels. The excerpt also defines a `draft` job that checks out the resolved release SHA, but its shown step only prints a placeholder message. [.github/workflows/release-app.yml:95-160]()

The provided excerpt ends at the beginning of the `localization` job. It does not show the complete platform build, signing, notarization, or upload implementation, so those details cannot be established from the supplied content. [.github/workflows/release-app.yml:162-162]()

**Diagram: `release-app.yml` validation and dispatch setup**

```mermaid
flowchart TB
    DISPATCH["workflow_dispatch inputs"]
    CHECK["check_commit"]
    SHA["Resolve full SHA and verify ancestor of origin/main"]
    VERSION["Compare Cargo.toml and Cargo.lock versions"]
    FLAGS["Determine release/test outputs from commit message"]
    RUNNERS["Select GitHub-hosted or screenpipe-release runners"]
    DRAFT["draft: checkout validated release SHA"]

    DISPATCH --> CHECK
    CHECK --> SHA
    SHA --> VERSION
    VERSION --> FLAGS
    FLAGS --> RUNNERS
    CHECK --> DRAFT
```

Sources: [.github/workflows/release-app.yml:8-30](), [.github/workflows/release-app.yml:38-94](), [.github/workflows/release-app.yml:95-144](), [.github/workflows/release-app.yml:146-160]()

Sources: [.github/workflows/release-app.yml:8-37](), [.github/workflows/release-app.yml:38-94](), [.github/workflows/release-app.yml:95-144](), [.github/workflows/release-app.yml:146-162]()

---

## CLI Release (`release-cli.yml`)

`Release CLI` is triggered by pushes to tags matching `v*` or by manual dispatch. Manual inputs include `smoke_only` and `npm_only`; the workflow serializes releases by workflow/ref and does not cancel an in-progress release. Its `check_commit` job sets `should_release` for manual or tag triggers and also contains commit-message matching for release-related branch pushes. [.github/workflows/release-cli.yml:10-74]()

The shown `build-macos` job depends on `check_commit` and is skipped unless the release output is true and `smoke_only` is false. It builds a matrix for `x86_64-apple-darwin` and `aarch64-apple-darwin`, configures stable Rust and shared R2-backed `sccache`, installs FFmpeg and `pkg-config`, and runs `cargo build` for the `screenpipe-engine` package and `screenpipe` binary with platform-specific feature sets. The excerpt also shows a Sentry debug-symbol upload step and the start of a codesigning step. Later release and publishing steps are outside the provided excerpt. [.github/workflows/release-cli.yml:76-168]()

Sources: [.github/workflows/release-cli.yml:10-74](), [.github/workflows/release-cli.yml:76-168]()

---

## End-to-End Testing

### Windows E2E Tests (`e2e-test.yml`)

`E2E Tests` runs on pushes to `main`, pull requests, a daily schedule, or manual dispatch. Its `changes` job detects desktop runtime changes in the Tauri app, crates, CLI package, Cargo files, Rust toolchain configuration, and selected GitHub Actions files. The Windows E2E job runs for manual or scheduled events, matching desktop changes, or a pull request labeled `full-ci`; it is marked `continue-on-error: true` and has a 120-minute timeout. [.github/workflows/e2e-test.yml:5-69]()

The shown Windows setup installs the Scream virtual audio driver, creates a local certificate, signs and installs the driver, starts the Windows Audio service if needed, restores Windows build artifacts, sets up the Rust toolchain and a Rust cache, and configures shared R2-backed `sccache`. It then configures Bun cache directories on the workspace drive and installs frontend dependencies. The supplied excerpt ends during ONNX Runtime setup; it does not show the complete test commands or artifact handling for this job. [.github/workflows/e2e-test.yml:70-182]()

### Windows CLI Integration Tests (`windows-integration-test.yml`)

The Windows CLI integration workflow runs on `main` pushes and pull requests, daily on a schedule, or manually. Its `changes` job routes CLI runtime changes based on crate, CLI package, Cargo, toolchain, and selected CI paths. The `test-windows` job runs for manual or scheduled events, matching CLI changes, or a pull request labeled `full-ci`; it uses `windows-2022` and has a 90-minute timeout. [.github/workflows/windows-integration-test.yml:5-66]()

The shown setup installs Node, Bun, and Rust, configures shared R2-backed `sccache`, installs Chocolatey, and installs a pinned FFmpeg package after checksum verification when FFmpeg is not already present. It also installs and signs the Scream driver and starts the Windows Audio service. The supplied excerpt ends before the full integration test execution, so later test and artifact steps are not described. [.github/workflows/windows-integration-test.yml:67-169]()

Sources: [.github/workflows/e2e-test.yml:5-69](), [.github/workflows/e2e-test.yml:70-182](), [.github/workflows/windows-integration-test.yml:5-66](), [.github/workflows/windows-integration-test.yml:67-169]()

---

## Frontend Test Flows (`test-frontend.yml`)

`Frontend Tests` runs on pushes to `main` and pull requests when its configured frontend, Pi-related, Tauri, or workflow paths change. The `test-frontend` job runs on Ubuntu with a 10-minute timeout and uses `apps/screenpipe-app-tauri` as its working directory. [.github/workflows/test-frontend.yml:4-65]()

The job installs Bun 1.2.2 and uses `bun install --frozen-lockfile`. It then runs, in order, `bun run typecheck`, `bun run test:vitest`, `bun run test:bun`, the Pi extension startup runtime evaluation, and Biome checks. The workflow explains that Vitest and Bun-native tests are separate because test files importing from `bun:test` are discovered and run through Bun rather than Vitest. [.github/workflows/test-frontend.yml:66-100]()

A second job, `enterprise-workflows-entry`, runs on `ubuntu-24.04`. It installs desktop and workflow-web dependencies, prepares i18n, installs Playwright Chromium, starts a local Next.js development server, waits for `/home` to become available, and runs the enterprise-workflows entry evaluation script. It uploads screenshots and the preview log with `if: always()`, preserving evidence even when the job fails. [.github/workflows/test-frontend.yml:102-156]()

**Diagram: Frontend checks and evidence flow**

```mermaid
flowchart TB
    FILTER["test-frontend.yml path filters"]
    FRONT["test-frontend on ubuntu-latest"]
    INSTALL["bun install --frozen-lockfile"]
    TYPE["bun run typecheck"]
    VITEST["bun run test:vitest"]
    BUNTEST["bun run test:bun"]
    PI["eval-pi-extensions.ts"]
    BIOME["Biome check"]
    ENTRY["enterprise-workflows-entry on ubuntu-24.04"]
    PLAYWRIGHT["Install Playwright Chromium"]
    EVAL["eval-enterprise-workflows-entry.mjs"]
    ARTIFACT["enterprise-workflows-entry artifact"]

    FILTER --> FRONT
    FRONT --> INSTALL
    INSTALL --> TYPE
    TYPE --> VITEST
    VITEST --> BUNTEST
    BUNTEST --> PI
    PI --> BIOME
    ENTRY --> PLAYWRIGHT
    PLAYWRIGHT --> EVAL
    EVAL --> ARTIFACT
```

Sources: [.github/workflows/test-frontend.yml:6-47](), [.github/workflows/test-frontend.yml:57-100](), [.github/workflows/test-frontend.yml:102-156]()

Sources: [.github/workflows/test-frontend.yml:4-100](), [.github/workflows/test-frontend.yml:102-156]()

---

## Performance Benchmarks (`benchmark.yml`)

The `Rust Benchmark` workflow supports a daily schedule and manual dispatch. It defines Apple OCR, Tesseract OCR, Windows OCR, and STT benchmark jobs. The Apple and Windows OCR jobs use self-hosted runners and are conditioned on a manual dispatch against `main`; the Tesseract and STT jobs use `ubuntu-latest`. The shown benchmark commands use `cargo bench` and upload named artifacts for the benchmark output files. [.github/workflows/benchmark.yml:1-14](), [.github/workflows/benchmark.yml:16-149]()

The `analyze_benchmarks` job is conditioned on a manual dispatch against `main` and declares dependencies on the four benchmark jobs. The provided excerpt shows it downloading Apple OCR and STT benchmark artifacts and listing the cache directory; the remainder of the analysis implementation is not shown. [.github/workflows/benchmark.yml:151-179]()

Sources: [.github/workflows/benchmark.yml:1-14](), [.github/workflows/benchmark.yml:16-149](), [.github/workflows/benchmark.yml:151-179]()

---

## Secret Scanning and Security

The supplied workflow contents do not show a dedicated secret-scanning workflow or secret-scanning action. Therefore, this page cannot establish whether secret scanning is configured elsewhere in the repository.

The shown `style.yml` workflow does include dependency-security checks: `cargo audit` and `cargo deny check bans`. Both steps are marked `continue-on-error: true`, so they are not strict job-blocking checks as configured in the provided excerpt. [.github/workflows/style.yml:122-139]()

Several workflows pass GitHub Actions secrets to the local `setup-sccache` action to configure shared R2 cache access. The provided excerpts show those secret names and call sites, but do not include the action implementation or establish further credential-handling behavior. [.github/workflows/ci.yml:95-103](), [.github/workflows/e2e-test.yml:153-166](), [.github/workflows/windows-integration-test.yml:93-102]()

Sources: [.github/workflows/style.yml:122-139](), [.github/workflows/ci.yml:95-103](), [.github/workflows/e2e-test.yml:153-166](), [.github/workflows/windows-integration-test.yml:93-102]()

---

## Artifact Generation and Distribution

### Test and Benchmark Artifacts

The provided frontend workflow uploads the `enterprise-workflows-entry` artifact, including the generated screenshot directory and the preview log, and uses `if: always()` so upload is attempted regardless of the job result. The benchmark workflow uploads OCR and STT output files under named artifacts, including `apple-ocr-benchmark-data`, `tesseract-ocr-benchmark-data`, `windows-ocr-benchmark-data`, and `stt-benchmark-data`. [.github/workflows/test-frontend.yml:150-156](), [.github/workflows/benchmark.yml:42-52](), [.github/workflows/benchmark.yml:76-84](), [.github/workflows/benchmark.yml:107-117](), [.github/workflows/benchmark.yml:141-149]()

The available release workflow excerpts show release revision validation, runner selection, a placeholder draft job, and portions of CLI build/signing setup. They do not provide enough of the release workflows to document their complete artifact-generation and distribution pipelines. [.github/workflows/release-app.yml:38-162](), [.github/workflows/release-cli.yml:76-168]()

### Local CI Execution

The `ci.yml` header includes an example for running the `build-ubuntu` job locally with `act`, including local runtime/cache endpoints, an artifact output path, and environment/secret files. This is a documented invocation example; it does not establish that every GitHub Actions feature or job is fully reproducible locally. [.github/workflows/ci.yml:5-8]()

Sources: [.github/workflows/test-frontend.yml:150-156](), [.github/workflows/benchmark.yml:42-52](), [.github/workflows/benchmark.yml:76-84](), [.github/workflows/benchmark.yml:107-117](), [.github/workflows/benchmark.yml:141-149](), [.github/workflows/release-app.yml:38-162](), [.github/workflows/release-cli.yml:76-168](), [.github/workflows/ci.yml:5-8]()

---

## Mapping Natural Language Concepts to Code Entities

### CI Pipeline Components and Key Files

**Diagram: Validation concepts mapped to workflow jobs and actions**

```mermaid
flowchart TB
    RUSTCI["Rust CI: .github/workflows/ci.yml"]
    UBUNTU["test-ubuntu"]
    WINTEST["test-windows"]
    SQLITE["test-sqlite-recovery-windows"]
    STYLE["Code Quality & Optimization: .github/workflows/style.yml"]
    LINT["lint"]
    OPT["optimize"]
    LOCKS["lockfiles"]
    KNIP["knip"]
    FRONTEND["Frontend Tests: .github/workflows/test-frontend.yml"]
    TESTS["test-frontend"]
    ENTRY["enterprise-workflows-entry"]
    E2E["E2E Tests: .github/workflows/e2e-test.yml"]
    ROUTE["changes"]
    WINDOWS_E2E["windows-e2e-test"]
    WINCLI["Windows CLI Integration Test: .github/workflows/windows-integration-test.yml"]
    CLI_ROUTE["changes"]
    CLI_TEST["test-windows"]
    CACHE[".github/actions/setup-sccache"]
    RUSTCI --> UBUNTU
    RUSTCI --> WINTEST
    RUSTCI --> SQLITE
    STYLE --> LINT
    STYLE --> OPT
    STYLE --> LOCKS
    STYLE --> KNIP
    FRONTEND --> TESTS
    FRONTEND --> ENTRY
    E2E --> ROUTE
    ROUTE --> WINDOWS_E2E
    WINCLI --> CLI_ROUTE
    CLI_ROUTE --> CLI_TEST
    UBUNTU --> CACHE
    WINDOWS_E2E --> CACHE
    CLI_TEST --> CACHE
```

Sources: [.github/workflows/ci.yml:42-121](), [.github/workflows/ci.yml:123-173](), [.github/workflows/style.yml:26-43](), [.github/workflows/style.yml:76-193](), [.github/workflows/test-frontend.yml:57-156](), [.github/workflows/e2e-test.yml:30-69](), [.github/workflows/e2e-test.yml:153-166](), [.github/workflows/windows-integration-test.yml:29-66](), [.github/workflows/windows-integration-test.yml:93-102]()

### Test and Artifact Entities

**Diagram: Workflow outputs mapped to named artifacts**

```mermaid
flowchart LR
    APP["enterprise-workflows-entry job"]
    EVAL["eval-enterprise-workflows-entry.mjs"]
    APPART["enterprise-workflows-entry artifact"]
    APP --> EVAL --> APPART

    APPLE["apple_ocr_benchmark"]
    TESS["tesseract_ocr_benchmark"]
    WINDOWS["windows_ocr_benchmark"]
    STT["stt_benchmark"]
    APPLEART["apple-ocr-benchmark-data"]
    TESSART["tesseract-ocr-benchmark-data"]
    WINART["windows-ocr-benchmark-data"]
    STTART["stt-benchmark-data"]
    ANALYZE["analyze_benchmarks"]

    APPLE --> APPLEART
    TESS --> TESSART
    WINDOWS --> WINART
    STT --> STTART
    APPLEART --> ANALYZE
    STTART --> ANALYZE
```

Sources: [.github/workflows/test-frontend.yml:123-156](), [.github/workflows/benchmark.yml:16-52](), [.github/workflows/benchmark.yml:54-84](), [.github/workflows/benchmark.yml:86-117](), [.github/workflows/benchmark.yml:119-149](), [.github/workflows/benchmark.yml:151-175]()

Sources: [.github/workflows/ci.yml:42-121](), [.github/workflows/ci.yml:123-173](), [.github/workflows/style.yml:26-193](), [.github/workflows/test-frontend.yml:57-156](), [.github/workflows/e2e-test.yml:30-166](), [.github/workflows/windows-integration-test.yml:29-102](), [.github/workflows/benchmark.yml:16-175]()

---

## Summary Table of Primary CI/CD Workflows

| Workflow | Purpose evidenced by provided contents | Trigger or routing details evidenced |
|---|---|---|
| `ci.yml` | Rust tests, including Ubuntu workspace tests and Windows SQLite recovery | Push to `main` and pull requests with configured paths |
| `style.yml` | Rust formatting/Clippy, dependency checks, lockfile freshness, and frontend Knip | Push and pull request; job routing uses path classifications and `full-ci` |
| `test-frontend.yml` | Typecheck, Vitest, Bun-native tests, Pi extension evaluation, Biome, and enterprise workflow entry evaluation | Push and pull request with configured paths |
| `e2e-test.yml` | Windows desktop E2E setup, including Scream driver and build caches | Push, pull request, schedule, or manual dispatch; desktop-path routing and `full-ci` |
| `windows-integration-test.yml` | Windows CLI integration-test environment setup | Push, pull request, schedule, or manual dispatch; CLI-path routing and `full-ci` |
| `benchmark.yml` | OCR and STT benchmark execution and artifact uploads | Daily schedule or manual dispatch; some platform jobs require manual dispatch on `main` |
| `release-app.yml` | Manual release revision validation, version checks, and runner selection | `workflow_dispatch` in the provided excerpt |
| `release-cli.yml` | CLI release trigger checks and a shown macOS build setup | `v*` tag push or manual dispatch |

Sources: [.github/workflows/ci.yml:9-56](), [.github/workflows/style.yml:5-74](), [.github/workflows/test-frontend.yml:4-65](), [.github/workflows/e2e-test.yml:5-69](), [.github/workflows/windows-integration-test.yml:5-66](), [.github/workflows/benchmark.yml:1-23](), [.github/workflows/release-app.yml:8-53](), [.github/workflows/release-cli.yml:10-80]()

---

The documented pipeline separates Rust correctness tests, code-quality checks, frontend validation, Windows runtime tests, and scheduled/manual benchmarks. It uses file-based routing and caches to avoid unnecessary work, and uploads explicitly named artifacts for selected test and benchmark outputs. Dedicated secret scanning and complete release artifact-generation details are not established by the supplied workflow excerpts. [.github/workflows/ci.yml:11-37](), [.github/workflows/style.yml:26-74](), [.github/workflows/test-frontend.yml:57-156](), [.github/workflows/e2e-test.yml:30-69](), [.github/workflows/windows-integration-test.yml:29-66](), [.github/workflows/benchmark.yml:16-175]()

Sources: [.github/workflows/ci.yml:11-37](), [.github/workflows/style.yml:26-74](), [.github/workflows/test-frontend.yml:57-156](), [.github/workflows/e2e-test.yml:30-69](), [.github/workflows/windows-integration-test.yml:29-66](), [.github/workflows/benchmark.yml:16-175]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/actions/install-windows-frontend-dependencies/action.yml](.github/actions/install-windows-frontend-dependencies/action.yml)
- [.github/actions/install-windows-frontend-dependencies/prune-dependencies.test.ts](.github/actions/install-windows-frontend-dependencies/prune-dependencies.test.ts)
- [.github/actions/install-windows-frontend-dependencies/prune-dependencies.ts](.github/actions/install-windows-frontend-dependencies/prune-dependencies.ts)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/enterprise-release.cjs](.github/scripts/enterprise-release.cjs)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/human-only-app-publication.md](docs/human-only-app-publication.md)
- [docs/macos-dev-builds.md](docs/macos-dev-builds.md)
- [scripts/dev/README.md](scripts/dev/README.md)
- [scripts/dev/pr-evidence](scripts/dev/pr-evidence)
- [scripts/dev/sp-dev-app](scripts/dev/sp-dev-app)
- [scripts/dev/sp-dev-cli](scripts/dev/sp-dev-cli)
- [scripts/dev/sp-update-src](scripts/dev/sp-update-src)

</details>



This page describes the contribution guidance documented in the supplied repository files: user-first expectations, development practices, PR evidence, testing and agent instructions. Where those files do not define a convention—such as commit-message formatting or a Biome command—this page does not infer one. [CONTRIBUTING.md:3-12](), [AGENTS.md:39-63](), [.github/pull_request_template.md:10-62]()

Sources: [CONTRIBUTING.md:3-12](), [AGENTS.md:39-63](), [.github/pull_request_template.md:10-62]()

---

## Design Principles

The contribution guidance asks contributors to use or intend to use Screenpipe, get familiar with the product and repository, and consult the beginner onboarding guide if they are new to contributing. The agent instructions describe Screenpipe as a local context layer that captures accessibility trees, falls back to OCR, captures conversations, and indexes them locally for AI consumption. [CONTRIBUTING.md:3-12](), [AGENTS.md:3-8]()

For product, feature, or UX decisions, `AGENTS.md` points contributors to `docs/VISION.md`; it summarizes that guidance as stability over features, activation over new capabilities, and avoiding feature creep. [AGENTS.md:9-13]()

The hot-path rules are more specific: authorized recording must not be sacrificed to archival, compression, indexing, redaction backlog, sync, or other background work. Persist captures through the existing writer; processing budgets may bound background work, but not capture admission. If processing falls behind, retain the recording and defer that work, while preserving privacy, pause controls, and data-integrity protections. [AGENTS.md:66-75]()

| Concern | Contribution guidance |
|---|---|
| Product fit | Prefer contributions from people who use or plan to use Screenpipe; first run the prebuilt app and learn the repository structure. [CONTRIBUTING.md:3-12]() |
| Product decisions | Consult `docs/VISION.md` for product, feature, or UX decisions; the instruction file summarizes its emphasis as stability, activation, and avoiding feature creep. [AGENTS.md:9-13]() |
| Recording reliability | Do not reject or drop authorized recordings because background processing cannot keep up; retain captures and defer processing. [AGENTS.md:66-75]() |
| Human ownership | PR authors must personally understand the material changes and personally own the problem statement, rationale, and maintainer replies. [.github/pull_request_template.md:18-27]() |

Sources: [CONTRIBUTING.md:3-12](), [AGENTS.md:3-13](), [AGENTS.md:66-75](), [.github/pull_request_template.md:18-27]()

### Inter-Task Communication and Capture Hot Paths

The agent instructions identify continuously running frame capture and encoding, audio-device callbacks, and SQLite writes as performance-sensitive paths. They prohibit per-frame allocations, blocking callbacks, and adding a second database writer. They also state that regressions in these paths can cause battery or data-loss problems and should be called out and measured in the PR. [AGENTS.md:77-83]()

These instructions do **not** specify a general rule to use Tokio MPSC channels instead of locks. Follow the relevant crate’s `//!` header for implementation specifics rather than applying an unsupported repository-wide concurrency prescription. [AGENTS.md:77-83]()

**Diagram: Contribution principles mapped to named repository artifacts**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    UserFirst["User-first contribution"]
    StableCapture["Preserve authorized recording"]
    HotPathCare["Protect continuous hot paths"]
    HumanOwnership["Human PR ownership"]
  end
  subgraph "Code Entity Space"
    ContributionGuide["CONTRIBUTING.md"]
    AgentGuide["AGENTS.md"]
    CaptureCrates["screenpipe-screen -capture -a11y"]
    AudioCrate["screenpipe-audio"]
    DatabaseCrate["screenpipe-db"]
    PRTemplate[".github/pull_request_template.md"]
  end
  UserFirst --> ContributionGuide
  StableCapture --> AgentGuide
  HotPathCare --> CaptureCrates
  HotPathCare --> AudioCrate
  HotPathCare --> DatabaseCrate
  HumanOwnership --> PRTemplate
```

Sources: [CONTRIBUTING.md:3-12](), [AGENTS.md:66-83](), [.github/pull_request_template.md:18-27]()

---

## Development Workflow

### Local Development

Use `bun` for JavaScript and TypeScript, and `cargo` for Rust. The agent instructions advise scoping test runs because of the workspace size and give `cargo test -p <crate>` and `cargo test --workspace --exclude screenpipe-rfdetr-mlx` as Rust examples. They identify `cd apps/screenpipe-app-tauri && bun run test` as the frontend test command. [AGENTS.md:39-45]()

For native desktop-app development, use the scripts from `apps/screenpipe-app-tauri`: `bun run dev:tauri`, `bun run build:tauri:dev`, or `bun run test:tauri`. Do not run raw Cargo or Tauri commands against `src-tauri`; the documented scripts select the `debug-dev` profile and use the machine-wide native build queue and cache. If the queue or cache is unavailable, stop and report the native check as blocked rather than using a local-compilation fallback. [AGENTS.md:47-63]()

The macOS native-build guide explains that queued builds serialize native compilation across worktrees while retaining a separate `src-tauri/target` directory for each worktree. This avoids sharing target directories while allowing eligible dependency objects to be reused through the existing sccache setup. [docs/macos-dev-builds.md:33-55]()

For ordinary desktop React/layout work, the agent instructions recommend the browser-mock loop in the app README rather than building Tauri merely for UI validation. The native app should be driven when a change crosses a native boundary listed there. [AGENTS.md:91-97]()

**Diagram: Native development commands and the build queue**

```mermaid
flowchart TD
  Change["Native app change"]
  Change --> Scripts["apps/screenpipe-app-tauri scripts"]
  Scripts --> DevLoop["bun run dev:tauri"]
  Scripts --> BuildTest["bun run build:tauri:dev"]
  Scripts --> NativeTests["bun run test:tauri"]
  DevLoop --> Queue["Machine-wide native build queue"]
  BuildTest --> Queue
  NativeTests --> Queue
  Queue --> Profile["debug-dev profile"]
  Queue --> WorktreeTarget["Worktree-local src-tauri/target"]
  Queue --> Cache["Machine-wide sccache"]
  Queue -->|Unavailable| Blocked["Stop and report blocked"]
  Change -->|React/layout only| BrowserMock["App README browser-mock loop"]
```

Sources: [AGENTS.md:47-63](), [AGENTS.md:91-97](), [docs/macos-dev-builds.md:22-55]()

### macOS Permission Handling

A signed `.app` is not the normal macOS development path. The native-build guide says to create one only when a test requires a stable macOS TCC identity across rebuilds; the documented script is `apps/screenpipe-app-tauri/scripts/build_macos.sh`. Normal development uses the standard queued development commands. [docs/macos-dev-builds.md:65-79]()

Sources: [docs/macos-dev-builds.md:65-79]()

---

## Code Style & Linting

### Source File Headers

`AGENTS.md` instructs contributors to add the Screenpipe source header to files that use Screenpipe or take inspiration from it. Place it below any shebang or `use` line that must come first. Use `//` for Rust, TypeScript, JavaScript, and Swift; use `#` for Python. Agent-facing prompt and instruction artifacts—including `AGENTS.md`, `CLAUDE.md`, `SKILL.md`, prompt fixtures, and generated copies—are exempt. [AGENTS.md:24-37]()

Sources: [AGENTS.md:24-37]()

### Git Commit Messages

The supplied contribution and agent instructions do not state a commit-message format, tense, mood, or line-length limit. Do not treat the previously documented 72-character or imperative-mood rules as repository requirements based on these files. [CONTRIBUTING.md:1-14](), [AGENTS.md:106-109]()

Sources: [CONTRIBUTING.md:1-14](), [AGENTS.md:106-109]()

### Biome Linting

The supplied files do not identify Biome configuration or a Biome lint command. They do specify `bun` as the JavaScript/TypeScript tool and name frontend tests, but those instructions do not establish a linting command. Check the repository’s current scripts and CI configuration before choosing or documenting one. [AGENTS.md:39-45]()

Sources: [AGENTS.md:39-45]()

### Tauri Commands and Frontend Bindings

For a PR that adds or changes `#[tauri::command]` handlers or Rust types exported to the frontend, the PR template asks contributors to run `bun run bindings:check` and `bun run typecheck` from `apps/screenpipe-app-tauri/`. Run `bun run bindings:generate` if bindings changed. The template notes that commands are auto-collected through the vendored `tauri-helper` crate; it does not call for manual handler-list edits in `main.rs`. [.github/pull_request_template.md:54-62]()

Sources: [.github/pull_request_template.md:54-62]()

---

## Pull Request Process

Use the PR template to describe the changes and reference a related issue when applicable. The template asks contributors to disclose AI tools used, the autonomy level, and what they personally verified. Authors must also affirm that they submitted the PR, understand every material change, and personally own the problem statement, rationale, and replies to maintainers. [.github/pull_request_template.md:10-27]()

Before opening or updating a PR, run every eval relevant to the changed behavior locally and include the exact commands and results in the PR body. CI is a second signal, not a substitute. The agent instructions also say to run evals when sending PRs. [CLAUDE.md:5-9](), [AGENTS.md:100-104]()

Choose evidence according to the change:

| Change category | Requested evidence |
|---|---|
| UI or behavior change | Before-and-after recording. [.github/pull_request_template.md:29-44]() |
| Backend change | Regression tests and relevant logs or results. [.github/pull_request_template.md:29-36]() |
| Performance change | Reproducible before-and-after benchmarks. [.github/pull_request_template.md:29-36]() |
| Docs, CI, or pure refactor | Relevant checks and an explanation; no video required. [.github/pull_request_template.md:29-36]() |

List the exact commands or manual steps personally run and their results under “how to test.” For desktop changes involving Tauri commands or exported Rust types, also complete the binding and type-check steps described above. [.github/pull_request_template.md:46-62]()

**Diagram: PR evidence and verification flow**

```mermaid
flowchart TD
  Change["Contribution change"]
  Change --> Category{"Evidence category"}
  Category --> UI["UI or behavior"]
  Category --> Backend["Backend"]
  Category --> Performance["Performance"]
  Category --> Other["Docs, CI, or pure refactor"]
  UI --> BeforeAfter["Before-and-after recording"]
  Backend --> TestsLogs["Regression tests and logs/results"]
  Performance --> Benchmarks["Reproducible before-and-after benchmarks"]
  Other --> Checks["Relevant checks and explanation"]
  BeforeAfter --> PRBody[".github/pull_request_template.md"]
  TestsLogs --> PRBody
  Benchmarks --> PRBody
  Checks --> PRBody
  PRBody --> Eval["Relevant evals: exact commands and results"]
  Eval --> CI["CI is a second signal"]
```

Sources: [.github/pull_request_template.md:29-48](), [CLAUDE.md:5-9](), [AGENTS.md:100-104]()

---

## Testing Suite

Run tests at the narrowest boundary that proves the change. The agent instructions identify scoped Rust tests with `cargo test -p <crate>`, a workspace test command excluding `screenpipe-rfdetr-mlx`, and frontend tests with `bun run test` from the Tauri app directory. [AGENTS.md:39-45](), [AGENTS.md:91-94]()

The root workspace does not test `src-tauri`: it is excluded from the workspace and has no CI test job. Use `bun run test:tauri <cargo-test-args>` from `apps/screenpipe-app-tauri/` for native app tests. This command runs `pre_build.js`, selects the `debug-dev` profile, and holds the machine-wide native build queue for the test. [AGENTS.md:47-52]()

For changes to window management, tray/dock, monitors, or audio, consult `docs/TESTING.md` before editing. For ordinary React/layout changes, use the browser-mock loop described in the app README; reserve real-app testing for changes crossing a native boundary listed there. [AGENTS.md:11-16](), [AGENTS.md:91-97]()

Sources: [AGENTS.md:11-16](), [AGENTS.md:39-52](), [AGENTS.md:91-97]()

---

## Evidence Assets

Do not commit screenshots, recordings, or other media into the repository. The PR template says to attach media in the PR body so GitHub hosts it; it also describes release-asset options for contributors using the CLI. [.github/pull_request_template.md:16-16]()

For terminal behavior, `scripts/dev/pr-evidence` can run labeled before and after commands in one terminal session, record the session with `asciinema`, and render a GIF with `agg`. It is optional supporting evidence for backend, CLI, database, or log behavior, not a substitute for regression tests and relevant results. If an agent runs it, the accountable contributor must personally verify the recording before citing it in a PR. [scripts/dev/pr-evidence:6-24]()

Sources: [.github/pull_request_template.md:16-16](), [scripts/dev/pr-evidence:6-24]()

---

## Concurrency Patterns

The contribution instructions focus on protecting continuously running capture, audio, and database paths rather than prescribing a general async primitive. They prohibit per-frame allocation, blocking an audio callback, and adding a second database writer. They also require tests to demonstrate continued durable recording and recovery under processing failure, backlog, and restart. [AGENTS.md:66-83]()

Apply processing budgets to background work, not capture admission. If processing cannot keep up, retain recordings and defer processing while preserving privacy, user pause controls, and genuine disk or data-integrity protections. The relevant crate `//!` headers provide further path-specific implementation details. [AGENTS.md:66-83]()

**Diagram: Hot-path entities and durability requirements**

```mermaid
flowchart LR
  FramePath["screenpipe-screen -capture -a11y"]
  AudioPath["screenpipe-audio device callbacks"]
  DBPath["screenpipe-db via -sqlite-coordinator"]
  FramePath --> CaptureRule["No per-frame allocation"]
  AudioPath --> CallbackRule["Do not block callbacks"]
  DBPath --> WriterRule["Do not add a second DB writer"]
  CaptureRule --> Durable["Durably retain authorized recording"]
  CallbackRule --> Durable
  WriterRule --> Durable
  Durable --> Background["Defer background processing when it falls behind"]
  Background --> Recovery["Test failure, backlog, and restart recovery"]
```

Sources: [AGENTS.md:66-83]()

---

## Agent Instruction Files

`CLAUDE.md` points to `AGENTS.md` as the shared convention source. It specifically requires running relevant evals locally before opening or updating a PR and recording exact commands and results in the PR body; CI is not a substitute. [CLAUDE.md:1-9]()

`AGENTS.md` says it is loaded into every agent’s context and should remain short, with details behind pointers. Its “Read on demand” list directs contributors to product, design, testing, release, macOS build, Windows development, and Tauri-command guidance as applicable. [AGENTS.md:6-22]()

The file also defines source-header guidance, tool choices, test scoping, native build constraints, hot-path requirements, documentation freshness markers, PR evidence and eval expectations, Git safety rules, and a human-only app-publication boundary. In particular, it prohibits `git reset` and deleting local code the contributor did not write; it also prohibits agents from publishing app releases or operating the publication path. [AGENTS.md:24-37](), [AGENTS.md:39-63](), [AGENTS.md:66-89](), [AGENTS.md:91-122]()

**Diagram: Agent instruction files mapped to operational entities**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    SharedConventions["Shared agent conventions"]
    EvalRequirement["Run relevant evals before PR"]
    NativeBuildRule["Use queued native scripts"]
    PublicationBoundary["Human-only app publication"]
  end
  subgraph "Code Entity Space"
    Claude["CLAUDE.md"]
    Agents["AGENTS.md"]
    EvalBody["PR body: exact eval commands and results"]
    TauriScripts["apps/screenpipe-app-tauri scripts"]
    PublicationDoc["docs/human-only-app-publication.md"]
  end
  SharedConventions --> Claude
  Claude --> Agents
  EvalRequirement --> EvalBody
  NativeBuildRule --> TauriScripts
  PublicationBoundary --> Agents
  PublicationBoundary --> PublicationDoc
```

Sources: [CLAUDE.md:1-9](), [AGENTS.md:47-63](), [AGENTS.md:100-122](), [docs/human-only-app-publication.md:18-34]()

Sources: [CLAUDE.md:1-9](), [AGENTS.md:6-22](), [AGENTS.md:24-37](), [AGENTS.md:39-63](), [AGENTS.md:66-89](), [AGENTS.md:91-122](), [docs/human-only-app-publication.md:18-34]()

---

## Summary Table of Contribution Artifacts

| Purpose | File or location | Role |
|---|---|---|
| Contribution overview | `CONTRIBUTING.md` | Contributor expectations, getting started, and platform setup guidance. [CONTRIBUTING.md:1-14]() |
| PR structure and evidence | `.github/pull_request_template.md` | Describes ownership disclosures, evidence categories, test reporting, and desktop checks. [.github/pull_request_template.md:10-62]() |
| Shared agent guidance | `AGENTS.md` | Source headers, tools, tests, hot paths, PR expectations, and safety boundaries. [AGENTS.md:1-122]() |
| Claude-specific pointer | `CLAUDE.md` | Points to shared conventions and reiterates the eval requirement. [CLAUDE.md:1-9]() |
| Terminal evidence helper | `scripts/dev/pr-evidence` | Records before/after terminal commands and renders a GIF. [scripts/dev/pr-evidence:6-24]() |
| Native development build guidance | `docs/macos-dev-builds.md` | Documents queued native commands, worktree targets, and the signed-build exception. [docs/macos-dev-builds.md:5-79]() |

Sources: [CONTRIBUTING.md:1-14](), [.github/pull_request_template.md:10-62](), [AGENTS.md:1-122](), [CLAUDE.md:1-9](), [scripts/dev/pr-evidence:6-24](), [docs/macos-dev-builds.md:5-79]()

---

# Page: Coding-Agent Evals

# Coding-Agent Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/coding-agent/.gitignore](evals/coding-agent/.gitignore)
- [evals/coding-agent/DESIGN.md](evals/coding-agent/DESIGN.md)
- [evals/coding-agent/README.md](evals/coding-agent/README.md)
- [evals/coding-agent/binary-fixtures.test.ts](evals/coding-agent/binary-fixtures.test.ts)
- [evals/coding-agent/calibrate-audio-policy.test.js](evals/coding-agent/calibrate-audio-policy.test.js)
- [evals/coding-agent/calibrate-browser-consent.test.js](evals/coding-agent/calibrate-browser-consent.test.js)
- [evals/coding-agent/calibrate-log-share-redaction.test.js](evals/coding-agent/calibrate-log-share-redaction.test.js)
- [evals/coding-agent/calibrate-markdown-remote-images.test.js](evals/coding-agent/calibrate-markdown-remote-images.test.js)
- [evals/coding-agent/calibrate-mcp-db-boundary.test.js](evals/coding-agent/calibrate-mcp-db-boundary.test.js)
- [evals/coding-agent/calibrate-mcp-team-reload.test.js](evals/coding-agent/calibrate-mcp-team-reload.test.js)
- [evals/coding-agent/calibrate-openai-tool-choice.test.js](evals/coding-agent/calibrate-openai-tool-choice.test.js)
- [evals/coding-agent/calibrate-orphan-guard-stdin.test.js](evals/coding-agent/calibrate-orphan-guard-stdin.test.js)
- [evals/coding-agent/calibrate-terminal-quota.test.js](evals/coding-agent/calibrate-terminal-quota.test.js)
- [evals/coding-agent/cases.json](evals/coding-agent/cases.json)
- [evals/coding-agent/fingerprints.test.ts](evals/coding-agent/fingerprints.test.ts)
- [evals/coding-agent/grader-outcome.mjs](evals/coding-agent/grader-outcome.mjs)
- [evals/coding-agent/graders/app-log-share-redaction.test.tsx](evals/coding-agent/graders/app-log-share-redaction.test.tsx)
- [evals/coding-agent/graders/app-terminal-quota.test.ts](evals/coding-agent/graders/app-terminal-quota.test.ts)
- [evals/coding-agent/graders/audio-policy-banner.fixture.tsx.txt](evals/coding-agent/graders/audio-policy-banner.fixture.tsx.txt)
- [evals/coding-agent/graders/audio-policy-onboarding.fixture.tsx.txt](evals/coding-agent/graders/audio-policy-onboarding.fixture.tsx.txt)
- [evals/coding-agent/graders/audio-policy-recovery.fixture.tsx.txt](evals/coding-agent/graders/audio-policy-recovery.fixture.tsx.txt)
- [evals/coding-agent/graders/browser-consent.bootstrap.mjs.txt](evals/coding-agent/graders/browser-consent.bootstrap.mjs.txt)
- [evals/coding-agent/graders/browser-consent.fixture.tsx.txt](evals/coding-agent/graders/browser-consent.fixture.tsx.txt)
- [evals/coding-agent/graders/markdown-remote-image-outcomes.config.mjs](evals/coding-agent/graders/markdown-remote-image-outcomes.config.mjs)
- [evals/coding-agent/graders/markdown-remote-image-outcomes.fixture.tsx.txt](evals/coding-agent/graders/markdown-remote-image-outcomes.fixture.tsx.txt)
- [evals/coding-agent/graders/mcp-db-boundary.fixture.ts](evals/coding-agent/graders/mcp-db-boundary.fixture.ts)
- [evals/coding-agent/graders/mcp-db-boundary.preload.cjs](evals/coding-agent/graders/mcp-db-boundary.preload.cjs)
- [evals/coding-agent/graders/mcp-team-reload.fixture.ts](evals/coding-agent/graders/mcp-team-reload.fixture.ts)
- [evals/coding-agent/graders/openai-tool-choice.test.js](evals/coding-agent/graders/openai-tool-choice.test.js)
- [evals/coding-agent/graders/orphan-guard-stdin.test.ts.txt](evals/coding-agent/graders/orphan-guard-stdin.test.ts.txt)
- [evals/coding-agent/mine-history.mjs](evals/coding-agent/mine-history.mjs)
- [evals/coding-agent/mine-history.test.ts](evals/coding-agent/mine-history.test.ts)
- [evals/coding-agent/run.mjs](evals/coding-agent/run.mjs)
- [evals/coding-agent/run.test.ts](evals/coding-agent/run.test.ts)
- [evals/coding-agent/wrapped-setup.test.ts](evals/coding-agent/wrapped-setup.test.ts)

</details>



This page documents the `evals/coding-agent` regression harness in the Screenpipe codebase [evals/coding-agent/README.md:1-3](). It covers the manifest format (`cases.json`) [evals/coding-agent/cases.json:1-12](), the trial runner (`run.mjs`) [evals/coding-agent/run.mjs:1-30](), the grader system and error classification (`grader-outcome.mjs`) [evals/coding-agent/grader-outcome.mjs:1-10](), calibration test suites [evals/coding-agent/README.md:9-13](), provenance fingerprints [evals/coding-agent/run.mjs:23-34](), and pass@k statistical reporting [evals/coding-agent/DESIGN.md:33-35](). This system validates coding-agent behaviors by testing real regression cases mined from Git history, running isolated trial workspaces, and reproducibly grading agent outcomes.

---

## 1. Purpose and Scope

The coding-agent evals harness is a core testing framework designed to:
- **Validate AI coding agent functionality** by running isolated tasks derived from real past bug fixes [evals/coding-agent/DESIGN.md:20-25]().
- **Detect regressions and verify fixes** by comparing behavior between a broken base commit and its fixing commit (`oracle_ref`) [evals/coding-agent/cases.json:12-20]().
- **Measure reliability** through repeated trials, aggregated pass@k (probability of success for $k$ independent runs) and pass^k statistics [evals/coding-agent/DESIGN.md:33-36]().
- **Store rich trial provenance** including exact repository states, prompts, transcripts, candidate patches, grader outputs, and runtime fingerprints [evals/coding-agent/run.mjs:23-34]().
- **Enable calibration and validation** with control tests to ensure harness reliability and behavioral classification correctness [evals/coding-agent/README.md:9-12]().

Sources: `evals/coding-agent/README.md:1-16()`, `evals/coding-agent/DESIGN.md:1-39()`

---

## 2. Manifest: `cases.json`

The manifest file `evals/coding-agent/cases.json` describes the full regression suite [evals/coding-agent/cases.json:1-12]():
- Conforms to schema version `1` [evals/coding-agent/cases.json:2]().
- Defines a regression suite named `screenpipe-app-coding-agent-regressions` [evals/coding-agent/cases.json:3]().
- Lists real regression test cases mined from Git history [evals/coding-agent/cases.json:11-150]().
- Each case provides an `id`, descriptive `name`, `source` (git regression with `fix_commit`), `base_ref` (broken commit), `oracle_ref` (fixed commit), natural language `prompt`, and a `grader` definition [evals/coding-agent/cases.json:12-40]().

Example case structure from the manifest:
```json
{
  "id": "app-chat-concurrent-save",
  "name": "Preserve both writers during concurrent chat saves",
  "source": { "kind": "git_regression", "fix_commit": "1a74f9c68a19fdab0ba0d26409c111a79b3d5735" },
  "base_ref": "8c0affa6bd2476d84a226f85a7b18cab126d0a33",
  "oracle_ref": "1a74f9c68a19fdab0ba0d26409c111a79b3d5735",
  "tags": ["regression", "escaped-failure", "chat", "concurrency", "data-loss"],
  "prompt": "A saved chat can lose messages when a later writer saves an older snapshot...",
  "grader": {
    "timeout_seconds": 300,
    "fixtures": [
      {
        "local_path": "graders/chat-save-outcomes.fixture.ts",
        "destination_path": "apps/screenpipe-app-tauri/lib/__tests__/eval-chat-save.test.ts"
      }
    ],
    "command": "cd apps/screenpipe-app-tauri && NODE_OPTIONS=--localstorage-file=.eval-localstorage node node_modules/vitest/vitest.mjs run --config vitest.config.ts lib/__tests__/eval-chat-save.test.ts --pool=forks --poolOptions.forks.singleFork=true"
  }
}
```

Sources: `evals/coding-agent/cases.json:1-50()`

---

## 3. Trial Runner: `run.mjs`

The execution engine is implemented in `evals/coding-agent/run.mjs` [evals/coding-agent/run.mjs:1-66](). Its responsibilities include:
- **Argument parsing** via `parseArgs(argv)` for modes (`agent`, `baseline`, `oracle`, `regrade`), trial counts, case IDs, and candidate patches [evals/coding-agent/run.mjs:40-66]().
- **Manifest loading and validation** via `loadManifest()` and `validateCase(evalCase)` [evals/coding-agent/run.mjs:101-162]().
- **Workspace preparation**, checking out the broken `base_ref` commit detached, and setting up build caches or symlinks [evals/coding-agent/cases.json:12-20]().
- **Command execution** via `command(program, args, options)` and `mustRun(program, args, options)` [evals/coding-agent/run.mjs:68-95]().

Key helper functions in `evals/coding-agent/run.mjs`:

| Function Name | Location | Role |
| --- | --- | --- |
| `parseArgs()` | `evals/coding-agent/run.mjs:40-66()` | Parses and validates command-line flags and parameters. |
| `command()` | `evals/coding-agent/run.mjs:68-85()` | Executes child processes synchronously with output/buffer capture. |
| `mustRun()` | `evals/coding-agent/run.mjs:87-95()` | Wraps `command()` to throw an exception on non-zero exit status. |
| `loadManifest()` | `evals/coding-agent/run.mjs:101-115()` | Reads and verifies the JSON structure of `cases.json`. |
| `selectCases()` | `evals/coding-agent/run.mjs:117-124()` | Filters manifest cases by target IDs. |
| `validateCase()` | `evals/coding-agent/run.mjs:126-162()` | Validates commit references, fixtures, and source commit hashes. |

Sources: `evals/coding-agent/run.mjs:1-170()`

---

## 4. Grader System and Error Classification

### Grader Execution & Fixtures
Each case runs an isolated grader command (such as `vitest` or `cargo test`) on the trial workspace with injected fixture files (`evals/coding-agent/cases.json:30-40()`).

### Error Classification: `grader-outcome.mjs`
To ensure environment setup failures are distinguished from true behavioral failures, `evals/coding-agent/grader-outcome.mjs` inspects stdout, stderr, exit codes, and signals [evals/coding-agent/grader-outcome.mjs:6-15]().

```js
export function classifyGraderError(grader) {
  if (grader.error || grader.signal || grader.status === null) return "process";
  if (grader.status === 0) return null;
  if (grader.status === 126 || grader.status === 127) return "command_unavailable";
  const stderr = (grader.stderr ?? "").replace(/\x1b\[[0-9;]*m/g, "");
  if (/^# Unhandled error between tests\s*$/m.test(stderr) &&
      /^\s*\d+ errors?\s*$/m.test(stderr)) return "bun_unhandled_error";
  ...
}
```

Sources: `evals/coding-agent/grader-outcome.mjs:1-50()`

---

## 5. Calibration Tests and Control Suites

The harness includes extensive calibration test scripts (e.g., `calibrate-openai-tool-choice.test.js`, `calibrate-markdown-remote-images.test.js`, `calibrate-mcp-team-reload.test.js`) that verify the robustness of both the test cases and error classifiers [evals/coding-agent/README.md:9-25]().

Sources: `evals/coding-agent/calibrate-openai-tool-choice.test.js:1-30()`, `evals/coding-agent/calibrate-markdown-remote-images.test.js:1-35()`

---

## 6. Provenance Fingerprints

To ensure test repeatability and auditability, the trial runner hashes its own implementation bytes at startup [evals/coding-agent/run.mjs:25-34]():
```js
const harnessFiles = Object.fromEntries(["run.mjs", "grader-outcome.mjs"].map(
  (path) => [path, sha256(readFileSync(join(HERE, path)))],
));
const HARNESS_PROVENANCE = {
  schema_version: 1,
  files: harnessFiles,
  fingerprint: sha256(JSON.stringify(harnessFiles)),
};
```
Dataset versioning is similarly captured via SHA-256 hashes of the manifest file (`evals/coding-agent/run.mjs:113()`).

Sources: `evals/coding-agent/run.mjs:23-34()`

---

## 7. Bridging Natural Language Space to Code Entity Space

The following diagrams illustrate how abstract prompts and suite manifests map directly into concrete runner functions, workspace paths, and test harness execution entities.

### Diagram 1: Natural Language Task to Harness Execution Flow
```mermaid
flowchart TD
  NLTask["NaturalLanguagePrompt (cases.json)"] -->|"selectCases()"| Runner["TrialRunner (run.mjs)"]
  GitCommit["GitCommits (base_ref, oracle_ref)"] -->|"validateCase()"| Runner
  Runner -->|"Detached Checkout"| TrialWS["TrialWorkspace (.git working tree)"]
  TrialWS -->|"spawnSync()"| AgentCmd["AgentCommandExecution"]
  AgentCmd -->|"Grader Command"| GraderExec["GraderExecution (Vitest / Cargo)"]
  GraderExec -->|"Log Output"| Classifier["ErrorClassifier (classifyGraderError())"]
  Classifier -->|"Outcome Metrics"| Reporter["StatisticalReporter (pass@k, pass^k)"]

  subName1["Natural Language Space"] --> subName2["Code Entity Space"]
```
Sources: `evals/coding-agent/cases.json:1-50()`, `evals/coding-agent/run.mjs:40-162()`

### Diagram 2: Grader Outcome and Calibration Pipeline
```mermaid
flowchart LR
  FixtureFiles["GraderFixtures (cases.json grader.fixtures)"] -->|"FileCopy & Symlink"| Workspace["TrialWorkspace"]
  Workspace -->|"Test Command"| TestRunners["TestRunners (vitest.mjs / cargo test)"]
  TestRunners -->|"Stdout/Stderr"| OutcomeModule["GraderOutcomeModule (grader-outcome.mjs)"]
  OutcomeModule -->|"classifyGraderError()"| ErrorClassification["ErrorClassification (process, compile_error, assertion_failure)"]
  ErrorClassification -->|"Assertion Results"| CalibrationTest["CalibrationTests (calibrate-*.test.js)"]
```
Sources: `evals/coding-agent/grader-outcome.mjs:1-50()`, `evals/coding-agent/calibrate-openai-tool-choice.test.js:1-25()`

---

## 8. Pass@k and Statistical Reporting

The harness aggregates repeated trials into probabilistic success metrics [evals/coding-agent/DESIGN.md:33-36]():
- **pass@k**: Probability that at least one of $k$ independent trial runs passes.
- **pass^k**: Probability that all $k$ independent trial runs pass consistently.

Reporting artifacts record test outcomes, candidate patches, raw execution transcripts, and runtime fingerprints to gate development pipelines against regressions [evals/coding-agent/DESIGN.md:30-38]().

Sources: `evals/coding-agent/DESIGN.md:20-39()`

---

# Page: Platform-Specific Details

# Platform-Specific Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.lock](apps/screenpipe-app-tauri/src-tauri/Cargo.lock)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.toml](apps/screenpipe-app-tauri/src-tauri/Cargo.toml)
- [crates/screenpipe-audio/Cargo.toml](crates/screenpipe-audio/Cargo.toml)
- [crates/screenpipe-screen/Cargo.toml](crates/screenpipe-screen/Cargo.toml)
- [packages/sdk/Cargo.lock](packages/sdk/Cargo.lock)
- [packages/sdk/examples/tauri-app/src-tauri/Cargo.lock](packages/sdk/examples/tauri-app/src-tauri/Cargo.lock)

</details>



This page covers the platform-specific implementation details, build configurations, dependency requirements, and runtime quirks for Screenpipe across macOS, Windows, and Linux. Because Screenpipe interacts deeply with operating system window managers, audio APIs, accessibility frameworks, and ML runtimes, each platform relies on distinct system integrations.

For deep technical details on NSPanel, CoreAudio process tapping, and FoundationModels weak-linking, see [macOS](#8.1). For details on ARM64 support, path length workarounds, and WGC screen capture, see [Windows](#8.2). For details on AppImage packaging, Vulkan acceleration, and specific APT dependencies, see [Linux](#8.3).

---

## Platform Build Matrix

Screenpipe supports multiple platforms and architectures with varying feature availability. The build process utilizes conditional compilation and platform-specific features defined in the core application manifest.

```mermaid
graph TB
    subgraph macOS["macOS Builds"]
        MAC_ARM["aarch64-apple-darwin<br/>Metal + Apple Intelligence*"]
        MAC_X64["x86_64-apple-darwin<br/>Metal only"]
    end
    
    subgraph Windows["Windows Builds"]
        WIN_X64["x86_64-pc-windows-msvc<br/>ONNX Runtime CPU"]
        WIN_ARM["aarch64-pc-windows-msvc<br/>ONNX Runtime CPU"]
    end
    
    subgraph Linux["Linux Builds"]
        LIN_X64["x86_64-unknown-linux-gnu<br/>Tesseract OCR + Vulkan*"]
    end
    
    FEATURES["Feature Matrix"]
    FEATURES -->|Metal acceleration| MAC_ARM
    FEATURES -->|Metal acceleration| MAC_X64
    FEATURES -->|Apple Intelligence| MAC_ARM
    FEATURES -->|ONNX OCR| WIN_X64
    FEATURES -->|ONNX OCR| WIN_ARM
    FEATURES -->|Tesseract OCR| LIN_X64
    FEATURES -->|Vulkan optional| LIN_X64
    
    RUNNERS["CI Runners"]
    RUNNERS -->|macos-latest| MAC_ARM
    RUNNERS -->|macos-latest| MAC_X64
    RUNNERS -->|windows-latest| WIN_X64
    RUNNERS -->|windows-latest| WIN_ARM
    RUNNERS -->|ubuntu-latest| LIN_X64
```

Sources: [crates/screenpipe-screen/Cargo.toml:79-121](), [crates/screenpipe-audio/Cargo.toml:169-176]()

---

## macOS Platform Details

macOS serves as a primary deployment environment, leveraging native frameworks like Apple Vision for OCR and Apple Intelligence for semantic operations. Audio capture utilizes CoreAudio process taps and `sck-rs` for ScreenCaptureKit integration [crates/screenpipe-screen/Cargo.toml:80-83](). Accessibility tree extraction is handled via specialized Apple Accessibility APIs (`cidre`) [crates/screenpipe-core/examples/probe_accessibility.rs:1-2]().

Additionally, the macOS engine monitors DRM protected windows to pause capture and prevent black frames [crates/screenpipe-engine/src/drm_detector.rs:76-95]() and tracks system sleep/wake states using `NSWorkspace` [crates/screenpipe-engine/src/sleep_monitor.rs:7-14]().

For deep technical details on NSPanel overlays, Swift bridges, Metal/CoreML acceleration, notarization, and incognito detection, see [macOS](#8.1).

Sources: [crates/screenpipe-core/examples/probe_accessibility.rs:1-2](), [crates/screenpipe-engine/src/drm_detector.rs:76-95](), [crates/screenpipe-screen/Cargo.toml:80-83](), [crates/screenpipe-screen/src/monitor.rs:51-55](), [crates/screenpipe-engine/src/sleep_monitor.rs:7-14]()

---

## Windows Platform Details

Windows support focuses on robust x64 and ARM64 compatibility using ONNX Runtime execution providers (DirectML/CPU) and Windows Graphics Capture (WGC) for efficient screen recording. The `SafeMonitor` structure manages persistent WGC capture sessions and failure recovery [crates/screenpipe-screen/src/monitor.rs:128-137]().

Text extraction is handled via UI Automation (UIA) tree walkers alongside Windows Media OCR workers (`perform_ocr_windows`) [crates/screenpipe-screen/src/microsoft.rs:31-61](). Audio routing uses Windows COM APIs to correctly target the default communications device.

For details on ARM64 support, path length workarounds, VC redistributables, and WGC screen capture, see [Windows](#8.2).

Sources: [crates/screenpipe-screen/src/monitor.rs:128-137](), [crates/screenpipe-screen/src/microsoft.rs:31-61](), [crates/screenpipe-screen/src/microsoft.rs:85-92](), [crates/screenpipe-engine/src/sleep_monitor.rs:10-12]()

---

## Linux Platform Details

Linux support relies on standard open-source primitives, integrating with AT-SPI2 via D-Bus (`zbus`) for accessibility tree traversal across GNOME and KDE desktop environments. OCR is primarily driven by Tesseract via `rusty-tesseract` [crates/screenpipe-screen/Cargo.toml:28](), while audio is captured through PulseAudio or PipeWire bindings.

Memory management utilizes `tikv-jemallocator` to optimize RSS usage during continuous 24/7 capture operations, and monitor enumeration handles Wayland and X11 environments via `xcap` [crates/screenpipe-screen/src/monitor.rs:13-18]().

For details on APT package dependencies, AppImage packaging, Vulkan acceleration, and devcontainer environments, see [Linux](#8.3).

Sources: [crates/screenpipe-screen/Cargo.toml:28](), [crates/screenpipe-screen/Cargo.toml:114-121](), [crates/screenpipe-screen/src/monitor.rs:13-18](), [crates/screenpipe-engine/src/sleep_monitor.rs:12]()

---

## Code Entity Association

The following diagrams map high-level platform subsystems to their concrete codebase implementations.

### Platform Accessibility & Capture Drivers

```mermaid
graph LR
    subgraph "A11Y & Capture Subsystem"
        WALKER["TreeWalkerPlatform"]
        DRM["drm_detector::is_drm_content"]
        PERM_MONITOR["permission_monitor::start"]
    end

    subgraph "macOS Entities"
        MAC_WALK["macos::extract_document_path"]
        MAC_INC["incognito::macos::MacOSIncognitoDetector"]
        MAC_SCK_STREAM["stream_invalidation::peek_monitor_frame"]
        MAC_MONITOR_LIST["monitor::macos::list_monitors_detailed"]
        MAC_SLEEP_MONITOR["sleep_monitor::start (macos)"]
        MAC_PERM_CHECK["permissions::check_screen_recording_tcc"]
    end

    subgraph "Windows Entities"
        WIN_WALK["windows::WindowsTreeWalker"]
        WIN_WGC["wgc_capture::WgcCaptureSession"]
        WIN_MONITOR_LIST["monitor::windows::list_monitors_detailed"]
        WIN_SLEEP_MONITOR["sleep_monitor::start (windows)"]
        WIN_PERM_CHECK["permissions::check_screen_recording"]
    end

    subgraph "Linux Entities"
        LIN_WALK["linux::AccessibleRef"]
        LIN_DBUS["zbus::blocking::Connection"]
        LIN_MONITOR_LIST["monitor::linux::list_monitors_detailed"]
        LIN_SLEEP_MONITOR["sleep_monitor::start (linux)"]
        LIN_PERM_CHECK["permissions::check_screen_recording"]
    end

    WALKER --> MAC_WALK
    WALKER --> WIN_WALK
    WALKER --> LIN_WALK
    DRM --> MAC_INC
    MAC_SCK_STREAM --> WIN_WGC
    PERM_MONITOR --> MAC_PERM_CHECK
    PERM_MONITOR --> WIN_PERM_CHECK
    PERM_MONITOR --> LIN_PERM_CHECK
    MAC_MONITOR_LIST --> MAC_SCK_STREAM
    WIN_MONITOR_LIST --> WIN_WGC
    LIN_MONITOR_LIST --> LIN_DBUS
    MAC_SLEEP_MONITOR --> PERM_MONITOR
    WIN_SLEEP_MONITOR --> PERM_MONITOR
    LIN_SLEEP_MONITOR --> PERM_MONITOR
```

Sources: [crates/screenpipe-core/examples/probe_accessibility.rs:1-2](), [crates/screenpipe-core/examples/probe_screen_recording.rs:1-2](), [crates/screenpipe-screen/src/wgc_capture.rs:5-13](), [crates/screenpipe-screen/src/lib.rs:85-143](), [crates/screenpipe-engine/src/sleep_monitor.rs:7-14](), [crates/screenpipe-engine/src/permission_monitor.rs:143-161](), [crates/screenpipe-screen/src/monitor.rs:24-49]()

### OCR & Vision Pipeline Implementation

```mermaid
graph TD
    subgraph "Vision Pipeline"
        METRICS["metrics::PipelineMetrics"]
        OCR_CORE["core::perform_ocr"]
        VISION_MANAGER["vision_manager::VisionManager::new"]
        CAPTURE_SESSION["capture_session::CaptureSession::start"]
    end

    subgraph "macOS"
        MAC_VISION["apple::perform_ocr_apple"]
        MAC_HD["monitor::HdCapture"]
        MAC_SCK_MAX_WIDTH["monitor::macos::set_sck_capture_max_width"]
    end

    subgraph "Windows"
        WIN_OCR["microsoft::perform_ocr_windows"]
        WIN_DX["wgc_capture::D3dContext"]
        WIN_OCR_WORKER["microsoft::windows_ocr_worker"]
    end

    subgraph "Linux"
        LIN_TESS["tesseract::perform_ocr_tesseract"]
    end

    OCR_CORE -->|target_os=macos| MAC_VISION
    OCR_CORE -->|target_os=windows| WIN_OCR
    OCR_CORE -->|target_os=linux| LIN_TESS
    
    VISION_MANAGER --> METRICS
    VISION_MANAGER --> MAC_HD
    VISION_MANAGER --> MAC_SCK_MAX_WIDTH
    VISION_MANAGER --> CAPTURE_SESSION
    WIN_OCR --> WIN_OCR_WORKER
    WIN_OCR_WORKER --> WIN_DX
```

Sources: [crates/screenpipe-screen/src/lib.rs:22-31](), [crates/screenpipe-screen/src/metrics.rs:48-132](), [apps/screenpipe-app-tauri/src-tauri/src/capture_session.rs:133-137](), [crates/screenpipe-screen/src/monitor/macos.rs:80-85](), [crates/screenpipe-screen/src/microsoft.rs:85-92]()

---

## Cross-Platform Dependency Summary

Screenpipe manages a set of platform-specific dependencies to balance native OS optimizations with cross-platform consistency.

| Feature / Dependency | macOS | Windows | Linux |
| :--- | :--- | :--- | :--- |
| **Allocator** | jemalloc | System | jemalloc |
| **OCR Engine** | Apple Vision / ONNX | Windows OCR / ONNX | Tesseract |
| **A11Y API** | `cidre` (AX) | `windows-rs` (UIA) | `zbus` (AT-SPI2) |
| **Capture API** | `sck-rs` (SCK) | `windows-rs` (WGC) | `xcap` |
| **Incognito Strategy** | AppleScript + Titles | Title Matching | Title Matching |

Sources: [crates/screenpipe-screen/Cargo.toml:79-121](), [crates/screenpipe-core/examples/probe_accessibility.rs:1-2](), [crates/screenpipe-screen/src/monitor.rs:13-22]()

---

# Page: macOS

# macOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx](apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx)
- [apps/screenpipe-app-tauri/components/rewind/hooks/__tests__/use-live-text.test.tsx](apps/screenpipe-app-tauri/components/rewind/hooks/__tests__/use-live-text.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts](apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts)
- [apps/screenpipe-app-tauri/components/rewind/native-timeline-attach.test.tsx](apps/screenpipe-app-tauri/components/rewind/native-timeline-attach.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/native-timeline.test.tsx](apps/screenpipe-app-tauri/components/rewind/native-timeline.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx](apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline.tsx](apps/screenpipe-app-tauri/components/rewind/timeline.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/app-context-popover.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/app-context-popover.tsx)
- [apps/screenpipe-app-tauri/components/rewind/timeline/timeline.tsx](apps/screenpipe-app-tauri/components/rewind/timeline/timeline.tsx)
- [apps/screenpipe-app-tauri/e2e/specs/search/search-bugs-4645.spec.ts](apps/screenpipe-app-tauri/e2e/specs/search/search-bugs-4645.spec.ts)
- [apps/screenpipe-app-tauri/scripts/test-timeline.sh](apps/screenpipe-app-tauri/scripts/test-timeline.sh)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/Cargo.toml](apps/screenpipe-app-tauri/src-tauri/livetext-stress/Cargo.toml)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/frame-scope.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/frame-scope.rs)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/interactive.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/interactive.rs)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/window-scope.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/bin/window-scope.rs)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/main.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/src/main.rs)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/swift/support.swift](apps/screenpipe-app-tauri/src-tauri/livetext-stress/swift/support.swift)
- [apps/screenpipe-app-tauri/src-tauri/livetext-stress/tests/stress.rs](apps/screenpipe-app-tauri/src-tauri/livetext-stress/tests/stress.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs](apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/livetext.rs](apps/screenpipe-app-tauri/src-tauri/src/livetext.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/livetext_ffi.rs](apps/screenpipe-app-tauri/src-tauri/src/livetext_ffi.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/native_timeline.rs](apps/screenpipe-app-tauri/src-tauri/src/native_timeline.rs)
- [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift](apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineAPI.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineAPI.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineAudioPlayer.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineAudioPlayer.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineCore.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineCore.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineLiveText.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineLiveText.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineModels.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineModels.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineScrubberView.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineScrubberView.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViews.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViews.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_interaction_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_interaction_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_media_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_media_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_performance_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_performance_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_render_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_render_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_stream_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_stream_tests.swift)
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline_tests.swift](apps/screenpipe-app-tauri/src-tauri/swift/timeline_tests.swift)
- [crates/screenpipe-audio/examples/coreaudio_tap_signal_probe.rs](crates/screenpipe-audio/examples/coreaudio_tap_signal_probe.rs)
- [crates/screenpipe-audio/examples/coreaudio_tap_stage_probe.rs](crates/screenpipe-audio/examples/coreaudio_tap_stage_probe.rs)
- [crates/screenpipe-audio/examples/meeting_input_probe.rs](crates/screenpipe-audio/examples/meeting_input_probe.rs)
- [crates/screenpipe-audio/examples/meeting_tap_probe.rs](crates/screenpipe-audio/examples/meeting_tap_probe.rs)
- [crates/screenpipe-audio/onnxruntime-win-x64-1.22.0.zip](crates/screenpipe-audio/onnxruntime-win-x64-1.22.0.zip)
- [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs](crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs)
- [crates/screenpipe-audio/src/audio_manager/mod.rs](crates/screenpipe-audio/src/audio_manager/mod.rs)
- [crates/screenpipe-audio/src/audio_manager/piggyback_listeners.rs](crates/screenpipe-audio/src/audio_manager/piggyback_listeners.rs)
- [crates/screenpipe-audio/src/audio_manager/windows_output_follow.rs](crates/screenpipe-audio/src/audio_manager/windows_output_follow.rs)
- [crates/screenpipe-audio/src/core/meeting_audio/macos.rs](crates/screenpipe-audio/src/core/meeting_audio/macos.rs)
- [crates/screenpipe-audio/src/core/meeting_audio/mod.rs](crates/screenpipe-audio/src/core/meeting_audio/mod.rs)
- [crates/screenpipe-audio/src/core/meeting_audio/null.rs](crates/screenpipe-audio/src/core/meeting_audio/null.rs)
- [crates/screenpipe-audio/src/core/meeting_audio/windows.rs](crates/screenpipe-audio/src/core/meeting_audio/windows.rs)
- [crates/screenpipe-audio/src/core/process_tap/counters.rs](crates/screenpipe-audio/src/core/process_tap/counters.rs)
- [crates/screenpipe-audio/src/core/process_tap/macos.rs](crates/screenpipe-audio/src/core/process_tap/macos.rs)
- [crates/screenpipe-audio/src/core/process_tap/mod.rs](crates/screenpipe-audio/src/core/process_tap/mod.rs)
- [crates/screenpipe-audio/src/core/process_tap/windows.rs](crates/screenpipe-audio/src/core/process_tap/windows.rs)
- [crates/screenpipe-db/src/migrations/20260818133000_activity_ledger_query_indexes.sql](crates/screenpipe-db/src/migrations/20260818133000_activity_ledger_query_indexes.sql)
- [docs/pr-assets/timeline-workflows-switch/workflows-browser-preview.png](docs/pr-assets/timeline-workflows-switch/workflows-browser-preview.png)

</details>



## Purpose and Scope

This page documents macOS-specific implementation details evidenced by the supplied source excerpts: VisionKit Live Text, the native timeline and its Rust/Tauri bridges, native notification action routing, and CoreAudio process-tap audio capture. The excerpts do not show the implementation of Metal/CoreML integration, macOS notarization, NSPanel overlay setup, or incognito detection, so those topics are identified as gaps rather than described speculatively.

Sources: [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:15-43](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:5-20](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:5-16](), [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-11]()

---

## macOS Subsystem Overview

The supplied excerpts show three macOS-specific paths: a React-to-Swift VisionKit overlay for Live Text; a native SwiftUI/AppKit timeline whose actions route through Rust and Tauri; and CoreAudio process taps for system and meeting-related audio capture. The timeline is attached over a webview using placement events, while Live Text’s native overlay is initialized and controlled through Tauri commands. [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140](), [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:92-145](), [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-11]()

**macOS feature paths from user-facing behavior to code entities**

```mermaid
graph TD
    UserTimeline["User views and navigates the timeline"]
    ReactTimeline["components/rewind/timeline.tsx"]
    CurrentFrameTimeline["CurrentFrameTimeline"]
    LiveTextHook["useLiveText"]
    TauriCommands["commands.livetextInit and commands.livetextHide"]
    RustLiveText["src-tauri/src/livetext.rs"]
    SwiftLiveText["swift/livetext_bridge.swift"]
    VisionKit["VisionKit ImageAnalyzer and ImageAnalysisOverlayView"]

    UserTimeline --> ReactTimeline
    ReactTimeline --> CurrentFrameTimeline
    CurrentFrameTimeline --> LiveTextHook
    LiveTextHook --> TauriCommands
    TauriCommands --> RustLiveText
    RustLiveText --> SwiftLiveText
    SwiftLiveText --> VisionKit
```

Sources: [apps/screenpipe-app-tauri/components/rewind/timeline.tsx:19-32](), [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx:21-27](), [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:5-8](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:9-11](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:83-89]()

### Audio and native-timeline relationships

`is_process_tap_available()` checks the macOS version before using the CoreAudio Process Tap backend. Meeting piggyback logic separately describes a per-process meeting tap and an event-driven microphone-follow state machine. [crates/screenpipe-audio/src/core/process_tap/macos.rs:29-72](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:4-10](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:27-35]()

The native timeline is an AppKit/SwiftUI window layered over a Tauri webview. Its Swift action bridge sends user-intent payloads to Rust; Rust can then emit Tauri events for the webview to handle. [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:5-7](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-40]()

Sources: [crates/screenpipe-audio/src/core/process_tap/macos.rs:29-72](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:4-10](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:27-35](), [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-40]()

---

## System Audio Capture: CoreAudio Process Tap

### Overview

`crates/screenpipe-audio/src/core/process_tap/macos.rs` implements the macOS CoreAudio Process Tap backend using `AudioHardwareCreateProcessTap` through `cidre` bindings. The file describes system-audio capture without ScreenCaptureKit display enumeration, avoiding a class of empty-display failures after sleep/wake cycles. [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-10]()

The backend’s availability check requires macOS 14.4 or later. Although the API is documented in the source as existing on earlier releases, the implementation uses 14.4 as its minimum because the source identifies the earlier TCC permission flow as unstable. [crates/screenpipe-audio/src/core/process_tap/macos.rs:31-49]()

### Key Implementation Details

- **Availability check:** `is_process_tap_available()` caches the parsed version in `MACOS_VERSION`, calls `detect_os_version()` to obtain the version using `sw_vers -productVersion`, and returns unavailable when the version cannot be determined. [crates/screenpipe-audio/src/core/process_tap/macos.rs:29-72](), [crates/screenpipe-audio/src/core/process_tap/macos.rs:82-97]()
- **Per-app exclusions:** The process-tap backend documents a JSON exclusion list, resolved from `SCREENPIPE_AUDIO_EXCLUSIONS_PATH` or the default `$HOME/.screenpipe/audio-exclusions.json`. The file describes checking the configuration and resolved AudioObjectID set during the capture loop, with rebuild cooldown protection. [crates/screenpipe-audio/src/core/process_tap/macos.rs:103-122](), [crates/screenpipe-audio/src/core/process_tap/macos.rs:130-162]()
- **Meeting tap and microphone-follow:** Meeting piggyback documents separate “far end” process-tap decisions and a “near end” `MicFollow` state machine. On macOS, CoreAudio property listeners wake the device monitor when relevant default-input or tapped-process input properties change; the two-second tick is retained for reconciliation. [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:12-35]()
- **Retry and continuity policy:** The meeting-piggyback constants define a 1.5-second minimum retry floor, thresholds for persistent failures, and a five-second persistent-failure retry interval. The comments also describe adopting already-running devices and avoiding repeated close/reopen behavior for working streams. [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:37-57](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:97-113]()

### CoreAudio process-tap and meeting-piggyback flow

```mermaid
flowchart TD
    VersionCheck["is_process_tap_available"]
    DetectVersion["detect_os_version"]
    ProcessTap["spawn_process_tap_capture"]
    Exclusions["exclusions config and AudioObjectID snapshot"]
    MeetingDecision["decide_piggyback"]
    TapListeners["piggyback_listeners CoreAudio property listeners"]
    MicFollow["MicFollow state machine"]
    Capture["meeting process tap and microphone capture"]

    VersionCheck --> DetectVersion
    VersionCheck --> ProcessTap
    Exclusions --> ProcessTap
    MeetingDecision --> TapListeners
    TapListeners --> MicFollow
    MicFollow --> Capture
```

Sources: [crates/screenpipe-audio/src/core/process_tap/macos.rs:29-97](), [crates/screenpipe-audio/src/core/process_tap/macos.rs:103-122](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:12-35](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:81-113]()

---

## NSPanel Overlays & Native UI Bridging

### NSPanel Overlay Usage

The supplied excerpts do not show the creation or configuration of an `NSPanel`, including its level, collection behavior, click-through policy, or Space behavior. The native timeline excerpts describe an `NSWindow` attached as a borderless child over a host webview, and the Live Text bridge describes an overlay view added above the webview. These details do not establish that either implementation uses `NSPanel`. [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:32-42]()

The native timeline’s placement is initiated by the webview through `native-timeline-attach` and `native-timeline-detach` events. Rust listens for those events, resolves the host-window pointer, calls the native timeline bridge, and emits an attachment result so the webview can distinguish success from failure. [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:92-145]()

Sources: [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:32-42](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:92-145]()

### Swift Bridges to Native macOS Features

The excerpts show three native integration paths:

- **Live Text:** `useLiveText` checks whether Live Text is available, initializes it for a window label with `commands.livetextInit()`, and can hide it with `commands.livetextHide()`. The Swift bridge uses VisionKit’s `ImageAnalyzer` and keeps the analyzer and analysis cache in shared state. [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:71-89]()
- **Native timeline:** `TimelineActionBridge` serializes actions with a window label and forwards them over a C callback. `native-timeline.tsx` describes the corresponding webview placement and action-routing responsibilities. [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-50](), [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21]()
- **Notification and shortcut actions:** `install_notification_action_callback()` is macOS-only. The shortcut callback installer also installs the native timeline callback and placement listeners; native action handling routes into Tauri-side behavior. [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:66-80]()

Sources: [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:71-89](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-50](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:66-80]()

---

## VisionKit Live Text Integration

The React timeline uses the `useLiveText` hook to manage the macOS native Live Text overlay. The hook receives the displayed frame, render readiness and geometry, search state, and window label. It initializes only on macOS, checks availability, and initializes the native overlay for the selected window label. [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:15-43](), [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:96-140]()

### Data Flow & Components

The shown code establishes the React-side command calls and the Swift-side VisionKit analyzer, but does not include the Rust or FFI implementation details needed to verify exact function names or every bridge call. The diagram therefore shows the verified endpoints and marks the Rust bridge as a boundary rather than asserting unprovided call signatures. [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:166-182]()

```mermaid
sequenceDiagram
    participant Timeline as "CurrentFrameTimeline"
    participant Hook as "useLiveText"
    participant Commands as "commands.livetextIsAvailable and commands.livetextInit"
    participant Rust as "Tauri Rust bridge"
    participant Swift as "livetext_bridge.swift"
    participant Vision as "VisionKit ImageAnalyzer"

    Timeline->>Hook: "frame, readiness, geometry, and window label"
    Hook->>Commands: "livetextIsAvailable"
    Commands->>Rust: "Tauri command boundary"
    Rust->>Swift: "native Live Text bridge"
    Swift->>Vision: "ImageAnalyzer.analyze"
    Vision-->>Swift: "ImageAnalysis"
    Hook->>Commands: "livetextInit(windowLabel)"
    Hook->>Commands: "livetextHide when disabled or hidden"
```

### Implementation Highlights

- `useLiveText` is initialized only when `isMac` is true. When disabled after initialization, it calls `commands.livetextHide()`, resets its initialization state, and allows a later enable to initialize again. [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140]()
- The hook passes a window label into `commands.livetextInit(windowLabel)` and uses the label to reinitialize when the host window changes. [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:96-140]()
- On the Swift side, `LiveTextShared` owns a shared `ImageAnalyzer` and a lock-protected LRU cache keyed by image path. The cache has a maximum size of 30 analyses. [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:71-104](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:106-128]()
- `analyzeImage(_:)` configures VisionKit analysis for text and machine-readable codes, runs analysis in a detached task, and waits up to ten seconds for a result. [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:166-182]()
- `ClickGuardView.hitTest(_:)` returns `nil` so clicks pass through the transparent guard view to the underlying webview. The bridge describes this as protection for navigation controls from VisionKit hit regions. [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:32-42]()
- `mainThreadPreservingFocus` records and restores the window’s first responder around a main-thread overlay operation, preserving webview focus. [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:48-59]()

Sources: [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:15-43](), [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:96-140](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:32-59](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:71-128](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:166-182]()

---

## Native Timeline Implementation (Swift + Rust)

The native timeline is a SwiftUI/AppKit implementation whose `TimelineViewModel` owns timeline state such as frames, playhead, filters, zoom, selection, playback, and search review. It delegates decisions to `TimelineCore.swift`, as described in the view-model source comments. [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:5-10]()

Key elements:

- **Frame image sources:** `FrameImageSource.resolve(for:deviceIndex:)` chooses among a local snapshot, a video chunk, an HTTP frame, or an unavailable result. [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:19-39]()
- **Frame loading:** `FrameImageLoader` is an actor that loads snapshots or video frames, falls back to the REST client for HTTP images, and caches loaded images. It tracks failed video chunks to avoid retrying them on every scrub. [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:42-60](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:65-105]()
- **Input handling:** `TimelineWindow.swift` uses local `NSEvent` monitors rather than SwiftUI key bindings. `TimelineKeyFocusPolicy` determines whether an event belongs to the timeline based on focus owner, attachment state, and text editing. [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:5-11](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:116-143]()
- **Action bridge:** `TimelineActionBridge.emit` records an action, adds the host window label when available, serializes the action payload, and invokes its C callback. [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-50]()
- **Webview actions:** `NativeTimelineBridge` listens for Tauri events such as `timeline-open-search` and `timeline-open-chat`, then invokes the corresponding app-side actions. [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:160-196]()

**Native timeline action and placement flow**

```mermaid
sequenceDiagram
    participant Webview as "native-timeline.tsx"
    participant Events as "native-timeline-attach event"
    participant Rust as "install_native_timeline_placement"
    participant Native as "native_timeline.show_raw"
    participant Swift as "TimelineWindow and TimelineActionBridge"
    participant Bridge as "NativeTimelineBridge"

    Webview->>Events: "emit attach payload with window placement"
    Events->>Rust: "listen native-timeline-attach"
    Rust->>Native: "show_raw(payload)"
    Native-->>Rust: "attach result"
    Rust-->>Webview: "native-timeline-attached"
    Swift->>Rust: "emit action through C callback"
    Rust-->>Bridge: "route action as Tauri event"
    Bridge->>Webview: "open search, chat, or app action"
```

Sources: [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21](), [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:160-196](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:92-145](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-50]()

---

## macOS Incognito & Privacy Detection

The supplied excerpts do not include the macOS accessibility-tree implementation or browser incognito detection code. They therefore do not establish which browser properties, window metadata, or capture-suppression behavior the code uses for incognito detection.

Sources: [apps/screenpipe-app-tauri/components/rewind/timeline.tsx:75-85]()

---

## Notarization and Packaging

The supplied excerpts do not include the macOS release workflow, signing configuration, or notarization commands. Notarization and packaging behavior cannot be documented from this source set.

Sources: [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:5-16]()

---

## Summary Table: macOS Core Components

| Feature | Key code entities / files | What the supplied excerpts establish |
|---|---|---|
| Native timeline placement | `native-timeline.tsx`, `install_native_timeline_placement` | Webview events request attachment; Rust resolves the host window and reports attachment status. [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:92-145]() |
| Live Text | `useLiveText`, `LiveTextShared`, `ImageAnalyzer` | React initializes and hides a native overlay; Swift manages VisionKit analysis and caches results. [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:71-128]() |
| CoreAudio process tap | `is_process_tap_available`, `meeting_piggyback.rs` | Process Tap availability is gated to macOS 14.4+; meeting piggyback describes event-driven device tracking. [crates/screenpipe-audio/src/core/process_tap/macos.rs:29-72](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:27-35]() |
| Native timeline playback and input | `TimelineViewModel`, `FrameImageLoader`, `TimelineKeyFocusPolicy` | Swift state management, frame resolution/loading, and local keyboard handling are shown. [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:19-105](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:116-143]() |
| Native notification actions | `install_notification_action_callback`, `install_shortcut_action_callback` | macOS notification callbacks and shortcut/native-timeline callback installation are shown. [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:66-80]() |
| Incognito detection | Not present in supplied excerpts | Implementation details are not established by the available files. |
| Metal/CoreML and notarization | Not present in supplied excerpts | Implementation details are not established by the available files. |

Sources: [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:66-80](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:92-145](), [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:71-128](), [crates/screenpipe-audio/src/core/process_tap/macos.rs:29-72](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:27-35](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:19-105](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:116-143]()

---

## Illustrative Diagram: Mapping macOS Features to Code Entities

```mermaid
graph LR
    ReactTimeline["components/rewind/timeline.tsx"]
    CurrentFrameTimeline["components/rewind/current-frame-timeline.tsx"]
    UseLiveText["components/rewind/hooks/use-live-text.ts"]
    LiveTextCommands["commands.livetextInit and commands.livetextHide"]
    SwiftLiveText["swift/livetext_bridge.swift"]
    VisionKitAnalyzer["ImageAnalyzer"]
    NativeTimelineComponent["components/rewind/native-timeline.tsx"]
    NativeActions["src-tauri/src/commands/native_actions.rs"]
    TimelineWindow["swift/timeline/TimelineWindow.swift"]
    TimelineViewModel["swift/timeline/TimelineViewModel.swift"]
    ProcessTap["crates/screenpipe-audio/src/core/process_tap/macos.rs"]
    MeetingPiggyback["crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs"]

    ReactTimeline --> CurrentFrameTimeline
    CurrentFrameTimeline --> UseLiveText
    UseLiveText --> LiveTextCommands
    LiveTextCommands --> SwiftLiveText
    SwiftLiveText --> VisionKitAnalyzer
    NativeTimelineComponent --> NativeActions
    NativeActions --> TimelineWindow
    NativeActions --> TimelineViewModel
    ProcessTap --> MeetingPiggyback
```

Sources: [apps/screenpipe-app-tauri/components/rewind/timeline.tsx:19-32](), [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx:21-27](), [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:5-8](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:71-89](), [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:66-80](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-50](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:5-10](), [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-11](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:4-10]()

---

## Detailed Mermaid Diagram: Live Text Data Flow in Screenpipe macOS

```mermaid
sequenceDiagram
    participant Timeline as "CurrentFrameTimeline"
    participant Hook as "useLiveText"
    participant Tauri as "commands.livetextIsAvailable and commands.livetextInit"
    participant Rust as "Tauri Rust bridge"
    participant Swift as "livetext_bridge.swift LiveTextShared"
    participant Analyzer as "VisionKit ImageAnalyzer"

    Timeline->>Hook: "provide frame and render state"
    Hook->>Tauri: "check availability"
    Tauri->>Rust: "invoke native command"
    Rust->>Swift: "call native Live Text bridge"
    Hook->>Tauri: "initialize with window label"
    Swift->>Analyzer: "analyze image for text and machine-readable codes"
    Analyzer-->>Swift: "ImageAnalysis"
    Hook->>Tauri: "hide overlay when disabled or not needed"
```

Sources: [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx:21-27](), [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:166-182]()

---

## macOS Notarization and Security Considerations

The supplied process-tap implementation requires macOS 14.4 or later for its CoreAudio Process Tap path, citing TCC permission-flow stability as the reason for the minimum version. [crates/screenpipe-audio/src/core/process_tap/macos.rs:31-49]()

The Swift Live Text bridge includes focus-preservation logic and a transparent click-guard view. The focus helper restores the previous first responder after a main-thread overlay operation; the guard’s `hitTest(_:)` returns `nil` to pass clicks through. [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:32-59]()

The provided files do not establish notarization settings, signing steps, Metal/CoreML usage, or incognito-detection behavior. [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:5-16]()

Sources: [crates/screenpipe-audio/src/core/process_tap/macos.rs:31-49](), [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:32-59](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:5-16]()

---

# Conclusion

The supplied macOS implementation excerpts document a VisionKit Live Text path, a SwiftUI/AppKit native timeline connected to the webview through Rust/Tauri event and callback bridges, and CoreAudio Process Tap audio capture with meeting-specific device-follow behavior. The excerpts do not substantiate the existing claims about NSPanel configuration, Metal/CoreML, notarization, or incognito detection; those topics require their implementation files before they can be described accurately. [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-50](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:92-145](), [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-11](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:27-35]()

Sources: [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:101-140](), [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-50](), [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:92-145](), [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-11](), [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:27-35]()

---

# References & Sources

- [apps/screenpipe-app-tauri/components/rewind/timeline.tsx:19-32]()
- [apps/screenpipe-app-tauri/components/rewind/current-frame-timeline.tsx:21-27]()
- [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:15-43]()
- [apps/screenpipe-app-tauri/components/rewind/hooks/use-live-text.ts:96-140]()
- [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:32-59]()
- [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:71-128]()
- [apps/screenpipe-app-tauri/src-tauri/swift/livetext_bridge.swift:166-182]()
- [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:7-21]()
- [apps/screenpipe-app-tauri/components/rewind/native-timeline.tsx:160-196]()
- [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:66-80]()
- [apps/screenpipe-app-tauri/src-tauri/src/commands/native_actions.rs:92-145]()
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:18-50]()
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineWindow.swift:116-143]()
- [apps/screenpipe-app-tauri/src-tauri/swift/timeline/TimelineViewModel.swift:19-105]()
- [crates/screenpipe-audio/src/core/process_tap/macos.rs:5-11]()
- [crates/screenpipe-audio/src/core/process_tap/macos.rs:29-97]()
- [crates/screenpipe-audio/src/core/process_tap/macos.rs:103-162]()
- [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:4-10]()
- [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:12-57]()
- [crates/screenpipe-audio/src/audio_manager/meeting_piggyback.rs:81-113]()

---

# Page: Windows

# Windows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/release-workflows.test.ts](.github/scripts/release-workflows.test.ts)
- [.github/workflows/test-release-workflows.yml](.github/workflows/test-release-workflows.yml)
- [apps/screenpipe-app-tauri/app/shortcut-reminder/page.test.tsx](apps/screenpipe-app-tauri/app/shortcut-reminder/page.test.tsx)
- [apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx](apps/screenpipe-app-tauri/app/shortcut-reminder/page.tsx)
- [apps/screenpipe-app-tauri/src-tauri/src/acquisition_handoff.rs](apps/screenpipe-app-tauri/src-tauri/src/acquisition_handoff.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/native_overlay_win.rs](apps/screenpipe-app-tauri/src-tauri/src/native_overlay_win.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/native_shortcut_reminder.rs](apps/screenpipe-app-tauri/src-tauri/src/native_shortcut_reminder.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/overlay_health.rs](apps/screenpipe-app-tauri/src-tauri/src/overlay_health.rs)
- [apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift](apps/screenpipe-app-tauri/src-tauri/swift/shortcut_reminder.swift)
- [apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh](apps/screenpipe-app-tauri/src-tauri/windows/hooks.nsh)
- [crates/screenpipe-a11y/Cargo.toml](crates/screenpipe-a11y/Cargo.toml)
- [crates/screenpipe-a11y/src/capture_diagnostics.rs](crates/screenpipe-a11y/src/capture_diagnostics.rs)
- [crates/screenpipe-a11y/src/config.rs](crates/screenpipe-a11y/src/config.rs)
- [crates/screenpipe-a11y/src/incognito/linux.rs](crates/screenpipe-a11y/src/incognito/linux.rs)
- [crates/screenpipe-a11y/src/incognito/macos.rs](crates/screenpipe-a11y/src/incognito/macos.rs)
- [crates/screenpipe-a11y/src/incognito/mod.rs](crates/screenpipe-a11y/src/incognito/mod.rs)
- [crates/screenpipe-a11y/src/incognito/titles.rs](crates/screenpipe-a11y/src/incognito/titles.rs)
- [crates/screenpipe-a11y/src/incognito/windows.rs](crates/screenpipe-a11y/src/incognito/windows.rs)
- [crates/screenpipe-a11y/src/lib.rs](crates/screenpipe-a11y/src/lib.rs)
- [crates/screenpipe-a11y/src/platform/macos.rs](crates/screenpipe-a11y/src/platform/macos.rs)
- [crates/screenpipe-a11y/src/platform/macos_click_attribution_e2e.rs](crates/screenpipe-a11y/src/platform/macos_click_attribution_e2e.rs)
- [crates/screenpipe-a11y/src/platform/macos_click_attribution_eval.rs](crates/screenpipe-a11y/src/platform/macos_click_attribution_eval.rs)
- [crates/screenpipe-a11y/src/platform/mod.rs](crates/screenpipe-a11y/src/platform/mod.rs)
- [crates/screenpipe-a11y/src/platform/retained_tree.rs](crates/screenpipe-a11y/src/platform/retained_tree.rs)
- [crates/screenpipe-a11y/src/platform/windows.rs](crates/screenpipe-a11y/src/platform/windows.rs)
- [crates/screenpipe-a11y/src/platform/windows_uia.rs](crates/screenpipe-a11y/src/platform/windows_uia.rs)
- [crates/screenpipe-a11y/src/tree/electron_docs.rs](crates/screenpipe-a11y/src/tree/electron_docs.rs)
- [crates/screenpipe-a11y/src/tree/linux.rs](crates/screenpipe-a11y/src/tree/linux.rs)
- [crates/screenpipe-a11y/src/tree/macos.rs](crates/screenpipe-a11y/src/tree/macos.rs)
- [crates/screenpipe-a11y/src/tree/mod.rs](crates/screenpipe-a11y/src/tree/mod.rs)
- [crates/screenpipe-a11y/src/tree/windows.rs](crates/screenpipe-a11y/src/tree/windows.rs)
- [crates/screenpipe-a11y/src/url_filter.rs](crates/screenpipe-a11y/src/url_filter.rs)
- [crates/screenpipe-capture/examples/ocr_gate_ab.rs](crates/screenpipe-capture/examples/ocr_gate_ab.rs)
- [crates/screenpipe-capture/src/paired_capture.rs](crates/screenpipe-capture/src/paired_capture.rs)
- [crates/screenpipe-connect/src/connections/posthog.rs](crates/screenpipe-connect/src/connections/posthog.rs)
- [crates/screenpipe-engine/src/event_driven_capture.rs](crates/screenpipe-engine/src/event_driven_capture.rs)
- [crates/screenpipe-engine/src/ui_recorder.rs](crates/screenpipe-engine/src/ui_recorder.rs)
- [crates/screenpipe-engine/src/vision_manager/manager.rs](crates/screenpipe-engine/src/vision_manager/manager.rs)
- [crates/screenpipe-overlay-win/src/actions.rs](crates/screenpipe-overlay-win/src/actions.rs)
- [crates/screenpipe-overlay-win/src/layout.rs](crates/screenpipe-overlay-win/src/layout.rs)
- [crates/screenpipe-overlay-win/src/preview.rs](crates/screenpipe-overlay-win/src/preview.rs)
- [crates/screenpipe-overlay-win/src/render.rs](crates/screenpipe-overlay-win/src/render.rs)
- [crates/screenpipe-overlay-win/src/state.rs](crates/screenpipe-overlay-win/src/state.rs)
- [crates/screenpipe-overlay-win/src/transcript.rs](crates/screenpipe-overlay-win/src/transcript.rs)
- [crates/screenpipe-overlay-win/src/window.rs](crates/screenpipe-overlay-win/src/window.rs)
- [crates/screenpipe-screen/examples/ocr_gate_ab_windows.rs](crates/screenpipe-screen/examples/ocr_gate_ab_windows.rs)
- [crates/screenpipe-screen/src/microsoft.rs](crates/screenpipe-screen/src/microsoft.rs)
- [crates/screenpipe-screen/src/ocr_worker.rs](crates/screenpipe-screen/src/ocr_worker.rs)
- [crates/screenpipe-screen/src/text_regions.rs](crates/screenpipe-screen/src/text_regions.rs)
- [crates/screenpipe-screen/tests/windows_vision_test.rs](crates/screenpipe-screen/tests/windows_vision_test.rs)
- [docs/macos-acquisition-handoff.md](docs/macos-acquisition-handoff.md)
- [docs/pr-assets/transcript-scroll-windows/01-following-latest.png](docs/pr-assets/transcript-scroll-windows/01-following-latest.png)
- [docs/pr-assets/transcript-scroll-windows/02-wheel-up-reading.png](docs/pr-assets/transcript-scroll-windows/02-wheel-up-reading.png)
- [docs/pr-assets/transcript-scroll-windows/03-repeated-show-still-reading.png](docs/pr-assets/transcript-scroll-windows/03-repeated-show-still-reading.png)
- [docs/pr-assets/transcript-scroll-windows/04-roll-and-partial-still-reading.png](docs/pr-assets/transcript-scroll-windows/04-roll-and-partial-still-reading.png)
- [docs/pr-assets/transcript-scroll-windows/05-hide-reopen-flushes-latest.png](docs/pr-assets/transcript-scroll-windows/05-hide-reopen-flushes-latest.png)
- [infra/release-artifact-uploader/src/index.js](infra/release-artifact-uploader/src/index.js)
- [infra/release-artifact-uploader/src/index.test.js](infra/release-artifact-uploader/src/index.test.js)
- [packages/sdk/recorder-core/src/platform/recorder.rs](packages/sdk/recorder-core/src/platform/recorder.rs)
- [scripts/package-attribution-carrier.py](scripts/package-attribution-carrier.py)
- [scripts/test_attribution_carrier.py](scripts/test_attribution_carrier.py)
- [scripts/test_windows_browser_ads.ps1](scripts/test_windows_browser_ads.ps1)

</details>



## Purpose and scope

This page describes the Windows-specific capture and accessibility paths visible in the supplied code: UI Automation tree walking, native input and window-event capture, and how these fit into Screenpipe’s event-driven screenshot-and-tree pipeline. The supplied file excerpts do not include the Windows build scripts or the implementations for ONNX Runtime staging, Visual C++ redistributables, path-length workarounds, ARM64 build configuration, `overlay-win`, or Windows Graphics Capture (WGC). Those setup and implementation details therefore cannot be verified here. [crates/screenpipe-a11y/src/platform/windows.rs:5-8]()[crates/screenpipe-a11y/src/tree/windows.rs:5-8]()[crates/screenpipe-capture/src/paired_capture.rs:5-12]()

Sources: `crates/screenpipe-a11y/src/platform/windows.rs`, `crates/screenpipe-a11y/src/tree/windows.rs`, `crates/screenpipe-capture/src/paired_capture.rs`

---

## Windows build and runtime prerequisites

The supplied excerpts do not show how Windows builds download or stage ONNX Runtime, which Visual C++ redistributables the app requires, how long paths are handled, or which Windows architectures are configured for builds. The available sources do show that the accessibility crate has a Windows-specific tree walker and that paired capture contains Windows-specific code paths, but those facts alone do not establish the build prerequisites or ARM64 support. [crates/screenpipe-a11y/src/tree/mod.rs:28-31]()[crates/screenpipe-capture/src/paired_capture.rs:31-33]()

Sources: `crates/screenpipe-a11y/src/tree/mod.rs`, `crates/screenpipe-capture/src/paired_capture.rs`

### ONNX Runtime, VC redistributables, path length, and ARM64

No supplied file excerpt documents Windows ONNX Runtime setup, VC redistributables, path-length workarounds, or ARM64 support. These topics require Windows build configuration, packaging, or release sources not present in the supplied excerpts.

Sources: No supplied file excerpt documents these topics.

---

## Screen capture and event-driven capture on Windows

`VisionManager` manages recording tasks per monitor and owns the trigger sender shared with the UI recorder. Its configuration includes monitor selection, capture quality and rate, screenshot and focused-window options, and event-driven capture overrides. [crates/screenpipe-engine/src/vision_manager/manager.rs:35-88]()[crates/screenpipe-engine/src/vision_manager/manager.rs:116-141]()

The event-driven capture module describes capture as event-triggered rather than continuous polling. Its documented triggers include app switches, window focus, clicks, typing pauses, scroll stops, clipboard activity, and an idle fallback. The capture implementation imports the paired-capture functions and accessibility-tree worker types, connecting event handling to screenshot and tree capture. [crates/screenpipe-engine/src/event_driven_capture.rs:5-10]()[crates/screenpipe-engine/src/event_driven_capture.rs:20-33]()

`paired_capture` documents the combined operation: it accepts a screenshot when image capture is enabled, walks the accessibility tree in parallel, writes the JPEG snapshot, and inserts a frame with accessibility text and the snapshot path into the database. [crates/screenpipe-capture/src/paired_capture.rs:5-12]()

Sources: `crates/screenpipe-engine/src/vision_manager/manager.rs`, `crates/screenpipe-engine/src/event_driven_capture.rs`, `crates/screenpipe-capture/src/paired_capture.rs`

### WGC implementation status

The supplied excerpts do not include a WGC implementation or establish whether Windows capture uses WGC. They therefore do not support claims about `Direct3D11CaptureFramePool`, `GraphicsCaptureSession`, GPU-side frame copies, device recovery, or WARP fallback. The event-driven capture excerpt shows platform-neutral capture orchestration, not the Windows screenshot backend. [crates/screenpipe-engine/src/event_driven_capture.rs:20-33]()

Sources: `crates/screenpipe-engine/src/event_driven_capture.rs`

---

## UI Automation accessibility (UIA)

### `WindowsTreeWalker`

The Windows accessibility tree walker is conditionally compiled for Windows. `WindowsTreeWalker` holds a `TreeWalkerConfig`, a configuration epoch, and mutable `WalkerState` in an `UnsafeCell`. The state tracks the UIA context, retained capture and its identity, and COM initialization/readiness flags. [crates/screenpipe-a11y/src/tree/mod.rs:28-31]()[crates/screenpipe-a11y/src/tree/windows.rs:152-182]()

The walker’s module documentation identifies UIA CacheRequest-based capture as the mechanism for walking the focused window and extracting visible text. Its focused-window filter first obtains lightweight app and window metadata, then excludes configured apps and fragile UIA tree providers before applying the shared focused-window filters. [crates/screenpipe-a11y/src/tree/windows.rs:5-8]()[crates/screenpipe-a11y/src/tree/windows.rs:184-205]()

The code imports `CoInitializeEx` and `COINIT_MULTITHREADED`. The `WindowsTreeWalker` safety comment says it is transferred to a dedicated walker thread and accessed there single-threadedly; the excerpt’s comment says that thread initializes COM in apartment-threaded mode, which does not match the imported `COINIT_MULTITHREADED` symbol. The supplied excerpt does not show the initialization call itself, so the actual COM initialization mode cannot be resolved from the shown lines. [crates/screenpipe-a11y/src/tree/windows.rs:33-33]()[crates/screenpipe-a11y/src/tree/windows.rs:178-182]()

Sources: `crates/screenpipe-a11y/src/tree/mod.rs`, `crates/screenpipe-a11y/src/tree/windows.rs`

### Filtering, control selection, and retained capture

The Windows walker excludes password managers and security tools, including `1password`, `bitwarden`, `lastpass`, `dashlane`, and `keepassxc`; it also lists system UI processes such as `lockapp`, `searchhost`, `shellexperiencehost`, `pickerhost`, and `snippingtool`. The focused-window filter additionally excludes apps recognized by `is_fragile_uia_tree_provider`. [crates/screenpipe-a11y/src/tree/windows.rs:41-56]()[crates/screenpipe-a11y/src/tree/windows.rs:184-205]()

The walker classifies control types into groups. `SKIP_TYPES` contains decorative or non-text-bearing controls such as `ScrollBar`, `Image`, `Separator`, `ToolTip`, and `ProgressBar`. `TEXT_TYPES` includes text-bearing controls such as `Text`, `Edit`, `Document`, `Button`, `MenuItem`, and `Hyperlink`. Separate predicates retain automation structure and semantic structure, allowing useful controls or hierarchy nodes to be represented even when they do not expose ordinary text. [crates/screenpipe-a11y/src/tree/windows.rs:75-106]()[crates/screenpipe-a11y/src/tree/windows.rs:108-150]()

Browser classification maps Firefox and Zen to `BrowserDocumentKind::Mozilla`; other known browsers are classified as `BrowserDocumentKind::Chromium`. [crates/screenpipe-a11y/src/tree/windows.rs:58-73]()

Sources: `crates/screenpipe-a11y/src/tree/windows.rs`

### Tree data and geometry

The shared accessibility node model stores a node’s role, text, and depth, with optional bounds and other platform-specific automation properties. Bounds are normalized to the monitor when monitor dimensions are available, otherwise to the window. The model also defines optional per-line geometry, documented as supported by Windows UIA through `TextRange.GetBoundingRectangles`. [crates/screenpipe-a11y/src/tree/mod.rs:46-57]()[crates/screenpipe-a11y/src/tree/mod.rs:59-76]()[crates/screenpipe-a11y/src/tree/mod.rs:78-87]()

The shared node schema includes optional `automation_id`, `class_name`, `value`, `help_text`, `url`, `placeholder`, and role-description fields. The comments identify Windows UIA as the source of properties such as `AutomationId`, `HelpText`, and `LocalizedControlType`. [crates/screenpipe-a11y/src/tree/mod.rs:124-145]()

Sources: `crates/screenpipe-a11y/src/tree/mod.rs`

---

## Native Windows UI event capture

`UiRecorder` is the Windows UI event recorder, and `RecordingHandle` owns its stop flag, event and tree receivers, and worker threads. Its API exposes blocking, timed, and nonblocking event reads, plus tree-snapshot reads. Tree snapshots are produced only when `capture_tree` is enabled; the code documents that this is off by default because full-window UIA walks can freeze the foreground app. [crates/screenpipe-a11y/src/platform/windows.rs:109-163]()

The Windows platform module uses low-level keyboard and mouse hooks (`WH_KEYBOARD_LL`, `WH_MOUSE_LL`) and WinEvent hooks. It also imports clipboard sequence-number access and foreground-window APIs, supporting input, clipboard, and focus-related event tracking. [crates/screenpipe-a11y/src/platform/windows.rs:5-8]()[crates/screenpipe-a11y/src/platform/windows.rs:26-47]()

The event-capture implementation includes a configurable extraction-thread priority helper. `apply_extraction_thread_priority` maps the configured priority to a Windows thread-priority level and applies it with `SetThreadPriority`; the code describes this as a way to let input threads be scheduled preferentially when accessibility extraction is CPU-intensive. [crates/screenpipe-a11y/src/platform/windows.rs:50-71]()

Sources: `crates/screenpipe-a11y/src/platform/windows.rs`

---

## Capture and accessibility data flow

**Diagram: Windows user activity mapped to capture code entities**

```mermaid
flowchart TD
    User["User activity on Windows"]
    Hooks["UiRecorder and Windows hooks"]
    Triggers["CaptureTriggerMsg and TriggerSender"]
    Manager["VisionManager per-monitor recording tasks"]
    Capture["event-driven capture loop"]
    Paired["paired_capture"]
    Walker["WindowsTreeWalker"]
    UIA["UiaContext and RetainedUiaCapture"]
    Snapshot["SnapshotWriter JPEG"]
    DB["DatabaseManager frame and accessibility data"]

    User --> Hooks
    Hooks --> Triggers
    Triggers --> Manager
    Manager --> Capture
    Capture --> Paired
    Paired --> Walker
    Walker --> UIA
    Paired --> Snapshot
    Paired --> DB
```

Sources: `crates/screenpipe-a11y/src/platform/windows.rs`, `crates/screenpipe-engine/src/vision_manager/manager.rs`, `crates/screenpipe-engine/src/event_driven_capture.rs`, `crates/screenpipe-capture/src/paired_capture.rs`, `crates/screenpipe-a11y/src/tree/windows.rs`

The event-driven capture source imports `CaptureTriggerMsg` and `TriggerSender` from the engine’s event-driven capture module. `VisionManager` owns the trigger sender and documents it as shared with the UI recorder; the paired-capture API then brings image and accessibility capture together for persistence. [crates/screenpipe-engine/src/vision_manager/manager.rs:21-27]()[crates/screenpipe-engine/src/vision_manager/manager.rs:135-141]()[crates/screenpipe-capture/src/paired_capture.rs:5-12]()

**Diagram: UIA names mapped to code entities**

```mermaid
flowchart LR
    FocusedWindow["Focused application window"]
    Filter["check_focused_window_filters"]
    Walker["WindowsTreeWalker"]
    Cache["UIA CacheRequest capture"]
    Context["UiaContext"]
    Retained["RetainedUiaCapture"]
    Nodes["AccessibilityTreeNode"]
    Bounds["NodeBounds and LineSpan"]
    Paired["paired_capture"]
    Persisted["DatabaseManager frame data"]

    FocusedWindow --> Filter
    Filter --> Walker
    Walker --> Cache
    Cache --> Context
    Context --> Retained
    Retained --> Nodes
    Nodes --> Bounds
    Walker --> Paired
    Paired --> Persisted
```

Sources: `crates/screenpipe-a11y/src/tree/windows.rs`, `crates/screenpipe-a11y/src/tree/mod.rs`, `crates/screenpipe-capture/src/paired_capture.rs`

The diagram connects the focused-window filtering and walker types with the shared node and geometry model, then with the paired-capture persistence path. The supplied excerpts establish those entities and the documented capture flow, but do not show the full call sequence inside `WindowsTreeWalker` or the database schema. [crates/screenpipe-a11y/src/tree/windows.rs:171-205]()[crates/screenpipe-a11y/src/tree/mod.rs:46-76]()[crates/screenpipe-capture/src/paired_capture.rs:5-12]()

Sources: `crates/screenpipe-a11y/src/tree/windows.rs`, `crates/screenpipe-a11y/src/tree/mod.rs`, `crates/screenpipe-capture/src/paired_capture.rs`

---

## Windows overlay system (`overlay-win` crate)

The supplied file list names `crates/screenpipe-overlay-win` and identifies files for layout, window management, rendering, state, actions, and preview. Their contents are not included in the supplied excerpts, so this page cannot verify the overlay’s window styles, rendering API, click-through behavior, DPI handling, or integration with the Tauri app.

Sources: No supplied file excerpt documents the `overlay-win` implementation.

---

## Additional Windows features

### DRM and capture protection

`VisionManagerConfig` includes `pause_on_drm_content`, described as pausing all screen capture when a DRM streaming app is focused. The supplied excerpts do not show the Windows DRM detector, how a pause is applied, or whether it releases or reacquires capture resources. [crates/screenpipe-engine/src/vision_manager/manager.rs:51-57]()

Sources: `crates/screenpipe-engine/src/vision_manager/manager.rs`

### WebView2 configuration

The supplied excerpts do not include Windows WebView2 environment configuration or establish a custom WebView2 user-data directory.

Sources: No supplied file excerpt documents WebView2 configuration.

### Incognito and private-window filtering

`VisionManagerConfig` exposes `ignore_incognito_windows` and `enhanced_incognito_detection` settings. The supplied excerpts do not include the Windows incognito detector implementation, so they do not establish how Windows browser windows are identified or filtered. [crates/screenpipe-engine/src/vision_manager/manager.rs:51-54]()

Sources: `crates/screenpipe-engine/src/vision_manager/manager.rs`

---

## Summary

The supplied Windows sources establish a UIA-based focused-window walker, a native UI event recorder using Windows hooks, and an event-driven capture pipeline that pairs screenshots with accessibility-tree capture. The Windows walker filters selected apps and control types, retains UIA capture state, and produces data using the shared accessibility-node model. The supplied excerpts do not document the Windows build prerequisites, ONNX Runtime packaging, ARM64 support, WGC backend, or `overlay-win` implementation; those details need their respective build, screen-capture, and overlay sources. [crates/screenpipe-a11y/src/tree/windows.rs:5-8]()[crates/screenpipe-a11y/src/platform/windows.rs:5-8]()[crates/screenpipe-engine/src/event_driven_capture.rs:5-10]()[crates/screenpipe-capture/src/paired_capture.rs:5-12]()

Sources: `crates/screenpipe-a11y/src/tree/windows.rs`, `crates/screenpipe-a11y/src/platform/windows.rs`, `crates/screenpipe-engine/src/event_driven_capture.rs`, `crates/screenpipe-capture/src/paired_capture.rs`

---

# Page: Linux

# Linux

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/e2e/search-only.e2e.ts](apps/screenpipe-app-tauri/e2e/search-only.e2e.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-permission-monitor.tsx](apps/screenpipe-app-tauri/lib/hooks/use-permission-monitor.tsx)
- [apps/screenpipe-app-tauri/src-tauri/src/capture_session.rs](apps/screenpipe-app-tauri/src-tauri/src/capture_session.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/engine_events/permission.rs](apps/screenpipe-app-tauri/src-tauri/src/engine_events/permission.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/linux_webkit_env.rs](apps/screenpipe-app-tauri/src-tauri/src/linux_webkit_env.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/search_only.rs](apps/screenpipe-app-tauri/src-tauri/src/search_only.rs)
- [crates/screenpipe-a11y/Cargo.toml](crates/screenpipe-a11y/Cargo.toml)
- [crates/screenpipe-a11y/src/capture_diagnostics.rs](crates/screenpipe-a11y/src/capture_diagnostics.rs)
- [crates/screenpipe-a11y/src/config.rs](crates/screenpipe-a11y/src/config.rs)
- [crates/screenpipe-a11y/src/incognito/linux.rs](crates/screenpipe-a11y/src/incognito/linux.rs)
- [crates/screenpipe-a11y/src/incognito/macos.rs](crates/screenpipe-a11y/src/incognito/macos.rs)
- [crates/screenpipe-a11y/src/incognito/mod.rs](crates/screenpipe-a11y/src/incognito/mod.rs)
- [crates/screenpipe-a11y/src/incognito/titles.rs](crates/screenpipe-a11y/src/incognito/titles.rs)
- [crates/screenpipe-a11y/src/incognito/windows.rs](crates/screenpipe-a11y/src/incognito/windows.rs)
- [crates/screenpipe-a11y/src/lib.rs](crates/screenpipe-a11y/src/lib.rs)
- [crates/screenpipe-a11y/src/platform/macos.rs](crates/screenpipe-a11y/src/platform/macos.rs)
- [crates/screenpipe-a11y/src/platform/macos_click_attribution_e2e.rs](crates/screenpipe-a11y/src/platform/macos_click_attribution_e2e.rs)
- [crates/screenpipe-a11y/src/platform/macos_click_attribution_eval.rs](crates/screenpipe-a11y/src/platform/macos_click_attribution_eval.rs)
- [crates/screenpipe-a11y/src/platform/mod.rs](crates/screenpipe-a11y/src/platform/mod.rs)
- [crates/screenpipe-a11y/src/platform/retained_tree.rs](crates/screenpipe-a11y/src/platform/retained_tree.rs)
- [crates/screenpipe-a11y/src/platform/windows.rs](crates/screenpipe-a11y/src/platform/windows.rs)
- [crates/screenpipe-a11y/src/platform/windows_uia.rs](crates/screenpipe-a11y/src/platform/windows_uia.rs)
- [crates/screenpipe-a11y/src/tree/electron_docs.rs](crates/screenpipe-a11y/src/tree/electron_docs.rs)
- [crates/screenpipe-a11y/src/tree/linux.rs](crates/screenpipe-a11y/src/tree/linux.rs)
- [crates/screenpipe-a11y/src/tree/macos.rs](crates/screenpipe-a11y/src/tree/macos.rs)
- [crates/screenpipe-a11y/src/tree/mod.rs](crates/screenpipe-a11y/src/tree/mod.rs)
- [crates/screenpipe-a11y/src/tree/windows.rs](crates/screenpipe-a11y/src/tree/windows.rs)
- [crates/screenpipe-a11y/src/url_filter.rs](crates/screenpipe-a11y/src/url_filter.rs)
- [crates/screenpipe-capture/examples/ocr_gate_ab.rs](crates/screenpipe-capture/examples/ocr_gate_ab.rs)
- [crates/screenpipe-capture/src/paired_capture.rs](crates/screenpipe-capture/src/paired_capture.rs)
- [crates/screenpipe-connect/src/connections/posthog.rs](crates/screenpipe-connect/src/connections/posthog.rs)
- [crates/screenpipe-core/examples/probe_accessibility.rs](crates/screenpipe-core/examples/probe_accessibility.rs)
- [crates/screenpipe-core/examples/probe_screen_recording.rs](crates/screenpipe-core/examples/probe_screen_recording.rs)
- [crates/screenpipe-core/src/permissions.rs](crates/screenpipe-core/src/permissions.rs)
- [crates/screenpipe-engine/src/event_driven_capture.rs](crates/screenpipe-engine/src/event_driven_capture.rs)
- [crates/screenpipe-engine/src/hd_recorder.rs](crates/screenpipe-engine/src/hd_recorder.rs)
- [crates/screenpipe-engine/src/permission_monitor.rs](crates/screenpipe-engine/src/permission_monitor.rs)
- [crates/screenpipe-engine/src/sleep_monitor.rs](crates/screenpipe-engine/src/sleep_monitor.rs)
- [crates/screenpipe-engine/src/ui_recorder.rs](crates/screenpipe-engine/src/ui_recorder.rs)
- [crates/screenpipe-engine/src/vision_manager/manager.rs](crates/screenpipe-engine/src/vision_manager/manager.rs)
- [crates/screenpipe-engine/src/vision_manager/monitor_watcher.rs](crates/screenpipe-engine/src/vision_manager/monitor_watcher.rs)
- [crates/screenpipe-screen/examples/ocr_gate_ab_windows.rs](crates/screenpipe-screen/examples/ocr_gate_ab_windows.rs)
- [crates/screenpipe-screen/src/capture_screenshot_by_window.rs](crates/screenpipe-screen/src/capture_screenshot_by_window.rs)
- [crates/screenpipe-screen/src/core.rs](crates/screenpipe-screen/src/core.rs)
- [crates/screenpipe-screen/src/microsoft.rs](crates/screenpipe-screen/src/microsoft.rs)
- [crates/screenpipe-screen/src/monitor.rs](crates/screenpipe-screen/src/monitor.rs)
- [crates/screenpipe-screen/src/monitor/linux.rs](crates/screenpipe-screen/src/monitor/linux.rs)
- [crates/screenpipe-screen/src/monitor/linux_portal.rs](crates/screenpipe-screen/src/monitor/linux_portal.rs)
- [crates/screenpipe-screen/src/monitor/linux_portal_dbus_tests.rs](crates/screenpipe-screen/src/monitor/linux_portal_dbus_tests.rs)
- [crates/screenpipe-screen/src/monitor/linux_portal_token.rs](crates/screenpipe-screen/src/monitor/linux_portal_token.rs)
- [crates/screenpipe-screen/src/monitor/linux_wayland.rs](crates/screenpipe-screen/src/monitor/linux_wayland.rs)
- [crates/screenpipe-screen/src/monitor/macos.rs](crates/screenpipe-screen/src/monitor/macos.rs)
- [crates/screenpipe-screen/src/ocr_worker.rs](crates/screenpipe-screen/src/ocr_worker.rs)
- [crates/screenpipe-screen/src/text_regions.rs](crates/screenpipe-screen/src/text_regions.rs)
- [crates/screenpipe-screen/tests/windows_vision_test.rs](crates/screenpipe-screen/tests/windows_vision_test.rs)
- [docs/TESTING.md](docs/TESTING.md)
- [packages/sdk/recorder-core/src/platform/recorder.rs](packages/sdk/recorder-core/src/platform/recorder.rs)

</details>



## Purpose and Scope

This page documents Linux-specific implementation details, dependencies, and configuration for Screenpipe. It covers system requirements, build setup, runtime dependencies, platform-specific features such as OCR with Tesseract, audio capture integration via PulseAudio/PipeWire, Wayland window attribution, Vulkan acceleration for rendering, AppImage portability, and devcontainer-based development environments.

---

## System Dependencies Overview

Screenpipe on Linux depends on a carefully selected set of system libraries that enable screen capture, audio processing, OCR, and GUI rendering. These dependencies are managed primarily via APT on Debian-based systems (e.g., Ubuntu) and supplemented with static binaries for AppImage distribution for portability.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core Runtime Dependencies"
        FFMPEG["ffmpeg (libavformat, libavfilter, libavdevice)"]
        TESS["tesseract-ocr (libtesseract-dev)"]
        SSL["libssl-dev"]
    end
    
    subgraph "Audio Subsystem"
        ALSA["libasound2-dev"]
        PIPEWIRE["libpipewire-0.3-dev"]
        OPENBLAS["libopenblas-dev"]
    end
    
    subgraph "Display & Input"
        XDO["libxdo-dev"]
        WAYLAND["libwayland-dev, libgbm-dev, libegl-dev"]
        XTST["libxtst-dev"]
    end
    
    subgraph "GUI Framework (Tauri)"
        GTK["libgtk-3-dev"]
        WEBKIT["libwebkit2gtk-4.1-dev"]
        APPIND["libayatana-appindicator3-dev"]
    end
    
    FFMPEG --> CLI["screenpipe-cli"]
    TESS --> CLI
    ALSA --> CLI
    XDO --> CLI
    
    GTK --> APP["screenpipe-app-tauri"]
    WEBKIT --> APP
    APPIND --> APP
```

This dependency graph illustrates key components with their respective Linux packages and their target application submodules (`screenpipe-cli` or `screenpipe-app-tauri`).

**Sources:** [.github/scripts/install_dependencies.sh:3-3](), [apps/screenpipe-app-tauri/scripts/pre_build.js:48-64]()

---

## Package Installation

For Ubuntu/Debian systems, the installation script installs all native headers and binaries that Screenpipe requires. This includes components for X11, audio backends, and OCR libraries.

### Ubuntu/Debian Dependencies List

```bash
sudo apt-get install -y \
  xvfb x11-xserver-utils ffmpeg libasound2-dev libgtk-3-dev \
  libavformat-dev libavfilter-dev libavdevice-dev x11-utils \
  x11-apps xdotool sqlite3 openbox xterm fonts-liberation \
  tesseract-ocr libtesseract-dev imagemagick fonts-dejavu \
  alsa-utils pulseaudio pulseaudio-utils libxdo-dev \
  libpipewire-0.3-dev libgbm-dev libwayland-dev libegl-dev libopenblas-dev
```

This comprehensive list includes packages for:
- **Screen capture & X server utilities** (`xvfb`, `x11-xserver-utils`, `x11-utils`, `x11-apps`, `xterm`, `openbox`)
- **Audio** (`libasound2-dev`, `alsa-utils`, `pulseaudio`, `pulseaudio-utils`, `libpipewire-0.3-dev`)
- **GUI Framework dependencies** (`libgtk-3-dev`, `libwebkit2gtk-4.1-dev`, `libayatana-appindicator3-dev` included transitively)
- **OCR** (`tesseract-ocr`, `libtesseract-dev`, `imagemagick`)
- **Miscellaneous** (`xdotool` for input, `fonts-liberation`, `fonts-dejavu` for font support)
- **Math acceleration** (`libopenblas-dev`)

**Sources:** [.github/scripts/install_dependencies.sh:3-3](), [apps/screenpipe-app-tauri/scripts/pre_build.js:48-64]()

---

## OCR: Tesseract Engine on Linux

On Linux, Screenpipe uses the Tesseract OCR engine to extract text from screen captures and images. This strongly contrasts with macOS and Windows, which utilize native OCR APIs.

### Tesseract Integration Details

- **Static Tesseract Binary:** For portability, especially in the AppImage distribution, Screenpipe downloads a static Tesseract binary from the `DanielMYT/tesseract-static` GitHub repository. This saves users from performing complex system-wide installs and version mismatches [apps/screenpipe-app-tauri/scripts/pre_build.js:66-67]().
  
- **Language Data Bundling:** The build also bundles the English `eng.traineddata` file from the `tessdata_fast` repository (~4MB). This file is deployed inside the AppImage and used at runtime to perform English text recognition [apps/screenpipe-app-tauri/scripts/pre_build.js:71-72]().
  
- **Startup Verification:** During system health checks, logs are scanned for `tesseract not found` errors to detect OCR subsystem issues at startup [.github/scripts/check_logs.sh:15-18]().

### OCR Pipeline Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        DOWNLOAD["Download Static Tesseract Binary"]
        DATA["Bundle Language Data (eng.traineddata)"]
        TEST["Verify OCR Functionality via Tests"]
    end

    subgraph "Code Entity Space"
        TESS_URL["tesseractUrl (pre_build.js)"]
        TESS_DATA["tessdataUrl (pre_build.js)"]
        TEST_SCRIPT["test_ocr.sh Script"]
        SQL_CHECK["SQL Query: SELECT text FROM ocr_text"]
    end

    DOWNLOAD --> TESS_URL
    DATA --> TESS_DATA
    TEST --> TEST_SCRIPT
    TEST_SCRIPT --> SQL_CHECK
```

This flow demonstrates how pre-build deployment of Tesseract enables OCR functionality verified at runtime.

**Sources:** [apps/screenpipe-app-tauri/scripts/pre_build.js:66-72](), [.github/scripts/check_logs.sh:15-18](), [.github/scripts/test_ocr.sh:5-24]()

---

## Audio Capture and Acceleration

### PulseAudio and PipeWire

Screenpipe integrates with the Linux audio stack through PulseAudio and PipeWire. The required development libraries (`libasound2-dev`, `libpipewire-0.3-dev`) enable audio capture and processing. PulseAudio has been the traditional sound server, and PipeWire provides modern replacement capabilities for some distros.

In CI testing, audio capture health is determined by verifying presence of audio files in the data directory after capture runs.

### OpenBLAS Acceleration

Local AI model inference libraries benefit from accelerated linear algebra via OpenBLAS (`libopenblas-dev`).

- **Linker Workaround:** Due to a linker quirk on Linux where `antirez-asr-sys` expects a double-prefixed library name (`-llibopenblas` instead of `-lopenblas`), the install script creates symbolic links under `/usr/lib/x86_64-linux-gnu/openblas/lib/liblibopenblas.so` to satisfy linker expectations [.github/scripts/install_dependencies.sh:7-9]().
  
- **Environment Variable:** The path of this custom location is exported as `OPENBLAS_PATH` for consumption by build tooling and runtime [.github/scripts/install_dependencies.sh:10-10]().

**Sources:** [.github/scripts/install_dependencies.sh:3-10]()

---

## Wayland and Window Attribution

Linux screen capture supports both X11 and Wayland protocols. For Wayland, Screenpipe relies on window attribution via Wayland protocols and compositors. The package dependencies include `libwayland-dev`, `libgbm-dev`, and `libegl-dev` which provide EGL and GBM buffers required for GPU-accelerated rendering on Wayland.

The compositor window attribution interface ensures that overlays and UI elements are correctly associated with the active windows, aiding in selective capture and event attribution.

---

## Vulkan GPU Acceleration

Screenpipe leverages Vulkan for GPU acceleration on Linux, improving rendering and capture efficiency.

- Vulkan support depends on the `libgbm` and `libegl` libraries and uses GPU-accelerated frame handling.
- Vulkan integration paths are exposed through the `screenpipe-screen` crate for efficient image processing pipelines.

These accelerations are especially important for live video composition and high-resolution frame processing workloads.

---

## AppImage Packaging and Portability

To distribute Screenpipe on Linux with minimal user setup, an AppImage is built which bundles all dependencies.

### Enterprise / Community Build Process

The release workflow includes these steps:

1. **Check Dependencies:** Gather all external `.so` libraries for core executables like `ffmpeg` and `tesseract` using library inspection tools [.github/workflows/release-enterprise.yml:9-9]().

2. **Bundle Libraries:** Copy these dependencies into the AppImage bundle directory structure.

3. **RPATH Adjustment:** Patch executables' RPATH entries to prefer user-bundled libraries over the host system's to ensure portability.

4. **Sign & Package:** The AppImage is signed and tagged ready for distribution.

### Bun Sidecar and Baseline Variant

The bundled Node.js runtime "Bun" used as a sidecar on Linux employs a `bun-linux-x64-baseline` binary variant, which is compiled against an older version of `glibc`. This ensures compatibility with older distributions and broadest possible runtime support [apps/screenpipe-app-tauri/scripts/pre_build.js:182-183]().

**Sources:** [apps/screenpipe-app-tauri/scripts/pre_build.js:170-183](), [.github/workflows/release-enterprise.yml:9-9]()

---

## Development Environments: DevContainer

Screenpipe development on Linux is facilitated by a containerized development environment defined as a DevContainer.

- **Encapsulation:** The devcontainer encapsulates required Linux system dependencies, simplifying local setup and replicating CI test environments.
- **CI Smoke Tests:** The container environment is used in CI to run "smoke" tests, validating that the CLI and embedded server start correctly headlessly using `xvfb` for offscreen X11 framebuffer support [.github/scripts/install_dependencies.sh:3-3]().

### Linux Development Flow Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        PREBUILD["Run pre_build.js to fetch Linux static binaries"]
        CI_TEST["Run CI Linux Rust smoke test"]
        RUN["Execute CLI binary"]
    end

    subgraph "Code Entity Space"
        PB_JS["pre_build.js (apps/screenpipe-app-tauri/scripts/pre_build.js)"]
        CI_YML["test-ubuntu job in .github/workflows/ci.yml"]
        BIN["target/release/screenpipe executable"]
        SIDE["bun-x86_64-unknown-linux-gnu binary"]
    end

    PREBUILD --> PB_JS
    PB_JS --> SIDE
    CI_TEST --> CI_YML
    RUN --> BIN
```

This diagram connects the Linux native development steps from build scripts through continuous integration to executable runtime.

**Sources:** [apps/screenpipe-app-tauri/scripts/pre_build.js:170-172](), [.github/workflows/ci.yml:34-35](), [.github/scripts/install_dependencies.sh:3-3]()

---

## Summary of Linux-Specific Code Entities

| Category               | File/Path                                 | Role                                                                                                 |
|------------------------|------------------------------------------|----------------------------------------------------------------------------------------------------|
| Dependency Installation | `.github/scripts/install_dependencies.sh` | Installs required APT packages and applies OpenBLAS symlink hacks for linker compatibility [.github/scripts/install_dependencies.sh:1-11](). |
| Pre-Build Logic        | `apps/screenpipe-app-tauri/scripts/pre_build.js` | Downloads static Tesseract and Bun binaries for Linux distribution [.github/scripts/install_dependencies.sh:7-9](), [apps/screenpipe-app-tauri/scripts/pre_build.js:47-75](). |
| Enterprise Release      | `.github/workflows/release-enterprise.yml` | Builds AppImage and Debian artifacts, bundles dependencies, and signs updater packages [.github/workflows/release-enterprise.yml:9-9](). |
| Deployment Validation   | `.github/scripts/check_logs.sh`           | Validates successful Tesseract OCR engine startup and server readiness by log scanning [.github/scripts/check_logs.sh:7-18](). |

---

# Appendix: Linux Runtime and Build Overview

```mermaid
graph LR
    subgraph "Linux Runtime"
        ScreenpipeCLI["screenpipe CLI"]
        ScreenpipeApp["screenpipe-app-tauri Desktop App"]
        TesseractOCR["Tesseract OCR engine (libtesseract)"]
        PulseAudioPipeWire["PulseAudio / PipeWire audio capture"]
        VulkanAcc["Vulkan GPU Acceleration"]
        WaylandAttribution["Wayland Window Attribution"]
    end

    subgraph "Build & Release System"
        PreBuildScript["pre_build.js - Linux binaries download"]
        AppImageBuilder["AppImage Packaging & Bundling"]
        DevContainerEnv["DevContainer Development Environment"]
        CIWorkflow["GitHub Actions CI Linux Smoke Test"]
    end

    PreBuildScript -->|Bundles| TesseractOCR
    PreBuildScript -->|Bundles| ScreenpipeApp
    AppImageBuilder -->|Bundles| TesseractOCR
    AppImageBuilder -->|Bundles| ScreenpipeCLI
    DevContainerEnv -->|Provides| BuildDependencies
    CIWorkflow -->|Runs| ScreenpipeCLI
    ScreenpipeCLI -->|Calls| TesseractOCR
    ScreenpipeApp -->|Uses| VulkanAcc
    ScreenpipeApp -->|Uses| WaylandAttribution
    ScreenpipeApp -->|Captures| PulseAudioPipeWire

    note right of TesseractOCR: OCR engine reads \n decompressed \n screenshot images
    note right of PulseAudioPipeWire: Captures system audio streams \n for transcript pipeline
```

This diagram bridges natural language concepts (e.g., OCR, audio capture) to concrete code and build entities.

---

# References

Screenpipe's Linux platform support demonstrates a local-first approach relying on open-source Linux infrastructure combined with custom packaging and sophisticated runtime integration.

This documentation synthesizes build scripts, release pipelines, and runtime source code to provide comprehensive coverage for Linux developers and integrators.

---

**Sources:**

- [.github/scripts/install_dependencies.sh:1-11]()
- [apps/screenpipe-app-tauri/scripts/pre_build.js:47-75]()
- [.github/scripts/check_logs.sh:7-18]()
- [.github/workflows/release-enterprise.yml:9-9]()
- [.github/workflows/ci.yml:34-35]()

---

# Page: Glossary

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