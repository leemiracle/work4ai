<!-- source: DeepWiki mcp.deepwiki.com · repo cjpais/Handy · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/webkit_renderer.rs](src-tauri/src/webkit_renderer.rs)

</details>



This page guides you through the initial setup of Handy, covering platform installation, first-run permission onboarding, model downloading, and basic operational usage. Handy is designed to operate locally as a privacy-focused speech-to-text desktop application [README.md:5-7]().

For architectural details, see [Architecture Overview](). For configuration definitions, see [Configuration Reference]().

---

## 2.1. Installation and First Run

Handy is distributed as platform-specific installers (`.dmg`, `.msi`, `.deb`, `.rpm`, `.AppImage`) and package manager entries (`brew`, `winget`) [README.md:37-43](). Upon launching for the first time, Handy initiates an onboarding flow via `src/App.tsx` and related onboarding components to secure necessary system permissions—such as microphone capture and accessibility for text injection—before presenting local speech recognition model downloads [README.md:46-49]().

### Diagram: Installation and Onboarding Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Launch["User launches Handy for the first time"]
        NL_Perms["User grants Microphone & Accessibility permissions"]
        NL_Model["User selects and downloads a model"]
    end

    subgraph "Code Entity Space"
        App["App.tsx"] --> Onboarding["AccessibilityOnboarding.tsx"]
        Onboarding --> MicCheck["checkMicrophonePermission()"]
        Onboarding --> AccCheck["checkAccessibilityPermission()"]
        AccCheck --> ModelStore["useModelStore()"]
        ModelStore --> RustCmd["commands.download_model()"]
    end

    NL_Launch --> App
    NL_Perms --> MicCheck
    NL_Model --> ModelStore
```
Sources: [README.md:46-49](), [AGENTS.md:78-82]()

For deep dives into platform installers, runtime permissions, portable configurations, autostart parameters, and full onboarding steps, see [Installation and First Run](#2.1).

---

## 2.2. CLI and Headless Usage

Beyond interactive graphical usage, Handy exposes a command-line interface defined using `clap` [src-tauri/src/main.rs:4-5](). Running instances listen for remote control flags (such as `--toggle-transcription`, `--toggle-post-process`, and `--cancel`) via Tauri's single-instance plugin [README.md:96-102](). Additionally, startup flags like `--start-hidden` and `--no-tray` allow customized execution behavior [README.md:104-111]().

### Diagram: CLI and Remote Control Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI_Input["User executes CLI command in terminal"]
        Signal_Event["User triggers remote control flag"]
    end

    subgraph "Code Entity Space"
        CliParser["CliArgs (src-tauri/src/main.rs)"] --> Main["main.rs"]
        Main --> SingleInstance["tauri_plugin_single_instance"]
        SignalHandler["run(cli_args)"] --> Coord["TranscriptionCoordinator"]
    end

    CLI_Input --> CliParser
    Signal_Event --> SignalHandler
```
Sources: [src-tauri/src/main.rs:28-29](), [README.md:96-102]()

For complete documentation of `CliArgs` flags, single-instance window activation behavior, and headless file transcription workflows, see [CLI and Headless Usage](#2.2).

---

