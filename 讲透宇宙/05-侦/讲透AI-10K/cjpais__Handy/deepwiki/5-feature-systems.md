<!-- source: DeepWiki mcp.deepwiki.com · repo cjpais/Handy · page 5 Feature Systems · fetched 2026-11-19 -->

# Feature Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/src/shortcut/mod.rs](src-tauri/src/shortcut/mod.rs)
- [src/bindings.ts](src/bindings.ts)
- [src/stores/settingsStore.ts](src/stores/settingsStore.ts)

</details>



## Purpose and Scope

This document provides an overview of the six major feature subsystems that provide user-facing functionality on top of Handy's core managers. These systems translate user intent (via shortcuts, audio triggers, or settings UI) into orchestrated operations across the audio, transcription, post-processing, and input pipelines.

- For settings architecture and persistence, see [Settings System](#5.1)
- For shortcut registration and action handling, see [Actions and Shortcuts](#5.2)
- For clipboard and input simulation, see [Clipboard and Input System](#5.3)
- For AI-driven text refinement, see [Post-Processing System](#5.4)
- For recording overlay UI and platform-specific windows, see [Recording Overlay System](#5.5)
- For sound effects and audio feedback, see [Audio Feedback and Sound Themes](#5.6)

This overview explains how these systems relate to each other and integrate with the core backend managers described in [Core Backend Systems](#4).

Sources: [src-tauri/src/lib.rs:1-35](), [src-tauri/src/settings.rs:1-22]()

## Architecture Overview

The feature systems layer sits between the core backend managers and the user interface. They consume services from managers such as `AudioRecordingManager` and `TranscriptionManager` [src-tauri/src/lib.rs:43-46](), exposing user-configurable behavior through `AppSettings` [src-tauri/src/settings.rs:81-150]() and Zustand stores [src/stores/settingsStore.ts:17-77]().

Title: Feature Systems Architecture Overview
```mermaid
graph TB
    subgraph "Frontend Layer"
        useSettingsStore["useSettingsStore<br/>(settingsStore.ts)"]
        SettingsUI["Settings UI Components"]
    end
    
    subgraph "Tauri Commands Bridge"
        Commands["Tauri Commands<br/>change_binding<br/>change_paste_method_setting<br/>(bindings.ts)"]
    end
    
    subgraph "Backend Feature Systems"
        AppSettings["AppSettings struct<br/>(settings.rs)"]
        
        ShortcutHandler["Shortcut Handler<br/>(shortcut/mod.rs)"]
        
        ClipboardSystem["Clipboard & Input<br/>(clipboard/mod.rs)<br/>(input/mod.rs)"]
        
        PostProcess["Post-Processing System<br/>(actions.rs)<br/>(apple_intelligence.rs)<br/>(llm_client.rs)"]
        
        OverlaySystem["Overlay System<br/>(overlay/mod.rs)"]
    end
    
    subgraph "Core Managers"
        ARM["AudioRecordingManager"]
        TM["TranscriptionManager"]
        TC["TranscriptionCoordinator"]
    end
    
    SettingsUI --> useSettingsStore
    useSettingsStore --> Commands
    
    Commands --> AppSettings
    
    ShortcutHandler --> TC
    TC --> ARM
    TC --> TM
    
    TM --> PostProcess
    PostProcess --> ClipboardSystem
    
    ARM --> OverlaySystem
    TM --> OverlaySystem
    
    AppSettings -.->|"configures"| ShortcutHandler
    AppSettings -.->|"configures"| ClipboardSystem
```

Sources: [src-tauri/src/lib.rs:43-52](), [src/stores/settingsStore.ts:17-77](), [src-tauri/src/shortcut/mod.rs:34-61]()

### Subsystem Flow Mapping

To bridge natural language functionality to concrete code entities across the pipeline:

Title: Natural Language to Code Entity Mapping
```mermaid
graph LR
    UserIntent["User Intent"] -->|"Shortcut Pressed"| ShortcutModule["shortcut::init_shortcuts<br/>(shortcut/mod.rs)"]
    ShortcutModule -->|"Trigger Action"| ActionTrait["ShortcutAction::start<br/>(actions.rs)"]
    ActionTrait -->|"Record Audio"| AudioMgr["AudioRecordingManager<br/>(managers/audio.rs)"]
    AudioMgr -->|"Transcribe"| TranscribeMgr["TranscriptionManager<br/>(managers/transcription.rs)"]
    TranscribeMgr -->|"Refine Text"| PostProc["post_process_transcription<br/>(actions.rs)"]
    PostProc -->|"Insert Text"| PasteModule["paste_text / simulate_typing<br/>(clipboard/mod.rs)"]
```

Sources: [src-tauri/src/shortcut/mod.rs:34-61](), [src-tauri/src/actions.rs:1-54]()

## Settings System

The Settings System provides centralized configuration management with a dual-layer architecture. The `AppSettings` struct in Rust defines the schema, while `useSettingsStore` in TypeScript manages the UI state and synchronization. For full implementation details, migration logic, and default values, see [Settings System](#5.1).

Sources: [src/stores/settingsStore.ts:1-77](), [src-tauri/src/settings.rs:81-150]()

## Actions and Shortcuts

The Actions and Shortcuts system provides a unified interface for keyboard shortcuts with multiple backend implementations (`Tauri` vs `handy_keys`) governed by `KeyboardImplementation` [src-tauri/src/shortcut/mod.rs:39-60](). Actions implement the action traits and are coordinated via the `TranscriptionCoordinator`. For details on global shortcut registration, the action registry, and cancellation handling, see [Actions and Shortcuts](#5.2).

Sources: [src-tauri/src/shortcut/mod.rs:34-61](), [src-tauri/src/lib.rs:29-52]()

## Clipboard and Input System

The Clipboard and Input System handles the final delivery of transcribed text into the focused application window using clipboard pasting, direct typing simulation, or platform-specific backends [src-tauri/src/settings.rs:164-172](). It also supports auto-submit capabilities [src-tauri/src/settings.rs:190-195](). For deep technical details on Linux native tool integration and paste pipelines, see [Clipboard and Input System](#5.3).

Sources: [src-tauri/src/settings.rs:164-172](), [src-tauri/src/settings.rs:190-195](), [src/bindings.ts:1-35]()

## Post-Processing System

The Post-Processing System refines raw transcripts using LLM APIs or platform intelligence bridges like Apple Intelligence before insertion [src-tauri/src/lib.rs:2-3](). It handles prompt templates, structured output parsing, and word correction thresholds. For details on provider architectures and prompt handling, see [Post-Processing System](#5.4).

Sources: [src-tauri/src/lib.rs:1-35](), [src-tauri/src/settings.rs:90-123]()

## Recording Overlay System

The Recording Overlay System provides visual feedback via platform-specific floating windows (such as `NSPanel` on macOS or equivalent windows) reflecting recording, streaming, and processing phases [src-tauri/src/lib.rs:21-22](). For information on window creation, positioning logic, and live text streaming panels, see [Recording Overlay System](#5.5).

Sources: [src-tauri/src/lib.rs:21-22](), [src-tauri/src/settings.rs:124-147]()

## Audio Feedback and Sound Themes

The Audio Feedback and Sound Themes subsystem manages start and stop sound effects, audio output device selection, volume controls, and bundled audio resources [src-tauri/src/lib.rs:4](). It allows users to configure custom sound themes or test feedback sounds directly from settings [src/stores/settingsStore.ts:43-46](). For details on sound synthesis, volume scaling, and audio resource bundling, see [Audio Feedback and Sound Themes](#5.6).

Sources: [src-tauri/src/lib.rs:4](), [src/stores/settingsStore.ts:17-77]()

---

