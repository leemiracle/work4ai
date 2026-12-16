<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · page 2 Architecture · fetched 2026-11-19 -->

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

