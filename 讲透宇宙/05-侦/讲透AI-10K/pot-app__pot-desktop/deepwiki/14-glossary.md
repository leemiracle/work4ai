<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_KR.md](README_KR.md)
- [com.pot_app.pot.metainfo.xml](com.pot_app.pot.metainfo.xml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/cmd.rs](src-tauri/src/cmd.rs)
- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/window.rs](src-tauri/src/window.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.jsx](src/App.jsx)
- [src/i18n/locales/en_US.json](src/i18n/locales/en_US.json)
- [src/i18n/locales/zh_CN.json](src/i18n/locales/zh_CN.json)
- [src/services/translate/index.jsx](src/services/translate/index.jsx)
- [src/window/Config/pages/General/index.jsx](src/window/Config/pages/General/index.jsx)
- [src/window/Recognize/ImageArea/index.jsx](src/window/Recognize/ImageArea/index.jsx)
- [src/window/Translate/components/LanguageArea/index.jsx](src/window/Translate/components/LanguageArea/index.jsx)
- [src/window/Translate/components/SourceArea/index.jsx](src/window/Translate/components/SourceArea/index.jsx)
- [src/window/Translate/components/TargetArea/index.jsx](src/window/Translate/components/TargetArea/index.jsx)
- [src/window/Translate/index.jsx](src/window/Translate/index.jsx)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the Pot Desktop project. It serves as a technical reference for onboarding engineers to understand the interaction between the Tauri Rust backend and the React frontend.

## System Architecture Concepts

### Multi-Window Management
Pot Desktop utilizes a multi-window architecture where each functional area (Translation, Recognition, Configuration) is a separate Tauri window instance.

*   **Daemon Window**: A hidden window (`daemon`) used as a background controller. It is responsible for global tasks and coordinate calculations [src-tauri/src/window.rs:17-35]().
*   **Window Labels**: Unique identifiers used by the `AppHandle` to manage window instances. Common labels include `daemon`, `translate`, `config`, `recognize`, and `screenshot` [src-tauri/src/window.rs:61-114]().
*   **Follow Mouse Pattern**: A specific window positioning logic that calculates the current monitor based on physical mouse coordinates to spawn windows (like the translation popup) near the user's cursor [src-tauri/src/window.rs:38-58]().

### State & Communication
*   **AppHandle (Global)**: Stored in a `OnceCell`, this allows any part of the Rust backend to access the Tauri application instance for window management or event emitting [src-tauri/src/main.rs:39-40]().
*   **StringWrapper**: A thread-safe `Mutex<String>` used to share the current text-to-be-translated across different backend modules [src-tauri/src/main.rs:42-42]().
*   **Jotai Atoms**: Frontend state units used for cross-component synchronization (e.g., `sourceTextAtom`, `targetLanguageAtom`) [src/window/Translate/components/TargetArea/index.jsx:74-76]().

**Data Flow: Translation Trigger**
The following diagram illustrates how a translation request moves from a system event to the UI.

Title: Translation Request Data Flow
```mermaid
graph TD
    subgraph "System Space"
        HK["Global Hotkey"] -- "hotkey.rs" --> RSH["register_shortcut"]
        CB["Clipboard Monitor"] -- "clipboard.rs" --> CBM["start_clipboard_monitor"]
    end

    subgraph "Rust Backend (Code Entity Space)"
        RSH --> APP_H["APP: AppHandle"]
        CBM --> APP_H
        APP_H -- "emit('root_translate')" --> EV["Tauri Event System"]
    end

    subgraph "Frontend Space (React/Jotai)"
        EV -- "listen()" --> TR_WIN["Translate Window"]
        TR_WIN --> STA["sourceTextAtom"]
        STA --> TA_COMP["TargetArea Component"]
        TA_COMP -- "invoke_plugin()" --> PL["Plugin System"]
    end
```
Sources: `[src-tauri/src/main.rs:39-128]()`, `[src-tauri/src/window.rs:125-204]()`, `[src/window/Translate/components/TargetArea/index.jsx:96-124]()`

---

## Service & Plugin Terminology

### Service Types
The application categorizes integrations into four primary service types [src/window/Translate/components/TargetArea/index.jsx:45-50]():
1.  **Translate**: Text-to-text translation providers (e.g., OpenAI, DeepL).
2.  **Recognize (OCR)**: Image-to-text recognition (e.g., Tesseract, System OCR).
3.  **TTS**: Text-to-speech synthesis (e.g., Lingva TTS).
4.  **Collection**: External vocabulary/notebanking apps (e.g., Anki, Eudic).

### Plugin System
*   **.potext**: The custom file extension for external plugins [README.md:154-154]().
*   **invoke_plugin**: A frontend utility function that dynamically executes plugin logic, abstracting the difference between built-in and external services [src/window/Translate/components/TargetArea/index.jsx:38-38]().
*   **Service Instance**: A specific configuration of a service. Users can create multiple instances of the same service (e.g., two different OpenAI instances with different API keys) [src/window/Translate/components/TargetArea/index.jsx:55-61]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **OCR** | Optical Character Recognition. Converting images to text. | `[src-tauri/src/system_ocr.rs]()` |
| **Tray Event** | Interaction with the system tray icon (left/right click). | `[src-tauri/src/main.rs:152-152]()` |
| **Selection Translate** | The process of getting selected text from other apps via system APIs. | `[src-tauri/Cargo.toml:25-25]()` |
| **WebDAV** | Protocol used for syncing user configuration and history to private clouds. | `[src-tauri/src/main.rs:146-146]()` |
| **WebView2** | The Windows web engine required for the Tauri frontend to render. | `[README.md:198-198]()` |
| **Allowlist** | Security configuration in `tauri.conf.json` defining permitted APIs. | `[src-tauri/tauri.conf.json:14-64]()` |

---

## Configuration & Storage

### Store Keys
The application uses `tauri-plugin-store` for persistence. Key settings include:
*   `translate_auto_copy`: Determines if results are automatically sent to the clipboard [src/window/Translate/components/TargetArea/index.jsx:77-77]().
*   `clipboard_monitor`: Boolean flag for the auto-translate-on-copy feature [src-tauri/src/main.rs:117-123]().
*   `translate_detect_engine`: The engine used to identify source language (e.g., "local", "baidu") [src-tauri/src/main.rs:112-116]().

**System Component Interaction**
This diagram maps logical features to their implementation files and specific Rust/JS entities.

Title: Feature-to-Code Mapping
```mermaid
graph LR
    subgraph "Feature: Screenshot OCR"
        SO["Screenshot OCR"] --> SRC_S["screenshot.rs"]
        SRC_S -- "invoke" --> CMD_S["cmd::screenshot"]
        CMD_S --> WIN_S["window::build_window('screenshot')"]
    end

    subgraph "Feature: Translation"
        TR["Multi-engine Translation"] --> TA_JSX["TargetArea/index.jsx"]
        TA_JSX -- "SQL" --> HIST["history.db"]
        TA_JSX -- "Rust Bridge" --> LD["lang_detect.rs"]
    end

    subgraph "Feature: System Integration"
        SI["System Integration"] --> TRAY["tray.rs::update_tray"]
        SI --> HK_R["hotkey.rs::register_shortcut"]
    end
```
Sources: `[src-tauri/src/main.rs:88-128]()`, `[src-tauri/src/window.rs:61-114]()`, `[src/window/Translate/components/TargetArea/index.jsx:127-148]()`

---

## File Formats
*   **update.json**: Manifest file for the auto-updater containing version info and download signatures [src-tauri/tauri.conf.json:123-131]().
*   **history.db**: A SQLite database managed via `tauri-plugin-sql` storing translation logs [src/window/Translate/components/TargetArea/index.jsx:128-148]().
*   **locales/*.json**: I18n files used by `react-i18next` for UI localization [src/i18n/locales/zh_CN.json:1-44]().

Sources: `[src-tauri/tauri.conf.json:1-133]()`, `[src-tauri/src/main.rs:1-161]()`, `[src-tauri/src/window.rs:1-210]()`, `[src/window/Translate/components/TargetArea/index.jsx:1-190]()`