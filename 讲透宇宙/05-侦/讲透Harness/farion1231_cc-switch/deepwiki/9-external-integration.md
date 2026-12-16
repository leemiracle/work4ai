<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 9 External Integration · fetched 2026-11-13 -->

# External Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/misc.rs](src-tauri/src/commands/misc.rs)
- [src-tauri/src/dsh_config.rs](src-tauri/src/dsh_config.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/linux_fix.rs](src-tauri/src/linux_fix.rs)
- [src-tauri/src/tray_panel.rs](src-tauri/src/tray_panel.rs)
- [src-tauri/tests/dsh_commands.rs](src-tauri/tests/dsh_commands.rs)
- [src/components/settings/DirectorySettings.tsx](src/components/settings/DirectorySettings.tsx)
- [src/components/settings/sections/AppConfigSection.tsx](src/components/settings/sections/AppConfigSection.tsx)
- [src/hooks/useDirectorySettings.ts](src/hooks/useDirectorySettings.ts)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/tray-panel/tray-panel.css](src/tray-panel/tray-panel.css)
- [tests/components/TrayPanel.styles.test.ts](tests/components/TrayPanel.styles.test.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of CC Switch's external integration mechanisms, detailing how the application interacts with external AI CLI tools, system features, and import protocols. CC Switch bridges the gap between centralized management in SQLite and live external systems across multiple operating systems and environments.

For detailed technical specifications, refer to the child pages:
- **AI Application Configuration** — Configuration formats and file locations for managed apps (including DeepSeek Harness profiles, Oh My Pi, Kimi Code, MiniMax Code), tool installation/version management, npm bin collisions, and environment conflict detection: see [AI Application Configuration](#9.1)
- **Deep Links and Import** — The `ccswitch://` URL scheme, deep link parsing, Base64 decoding, provider import dialogs, and single-instance handling: see [Deep Links and Import](#9.2)
- **System Tray and Tray Panel** — Document the system tray menu, tray quick panel window, quick provider switching, usage cache display, lightweight mode, and silent startup: see [System Tray and Tray Panel](#9.3)
- **Terminal Integration** — Explain the 'Open Terminal' feature, cross-platform terminal abstraction, shell escaping, login shell PATH resolution, and WSL support: see [Terminal Integration](#9.4)

---

## Integration Architecture Overview

CC Switch integrates with external systems through distinct Tauri IPC commands and backend services that map external application actions to internal state handlers.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace ["External Systems"]"
        CLI["AI_CLI_Tools"]
        TraySys["System_Tray_And_Panel"]
        TermApp["Terminal_Emulators"]
        Protocol["ccswitch://_Protocol_URL"]
    end

    subgraph "CodeEntitySpace ["Tauri & Frontend Bridge"]"
        ToolVer["get_tool_versions() <br/>[src-tauri/src/commands/misc.rs:157-171]()"]
        TrayPanel["tray_panel.rs <br/>[src-tauri/src/tray_panel.rs:25-32]()"]
        DshCfg["dsh_config.rs <br/>[src-tauri/src/dsh_config.rs:18-26]()"]
        DeepLink["decodeBase64Utf8() <br/>[src/lib/utils/base64.ts:32-66]()"]
    end

    CLI --> ToolVer
    CLI --> DshCfg
    TraySys --> TrayPanel
    Protocol --> DeepLink
```

**External Integration Architecture**

CC Switch integrates with external systems through four primary mechanisms:
1. **Configuration Synchronization** — Live configuration file synchronization for tools like Claude, Codex, Gemini, and DeepSeek Harness (`dsh_config.rs`) [src-tauri/src/dsh_config.rs:18-26]() via backend storage coordination.
2. **Protocol Integration** — Custom URL schemes (`ccswitch://`) handled via frontend Base64 decoders (`decodeBase64Utf8`) [src/lib/utils/base64.ts:32-66]() and safety classification utilities.
3. **Tool Lifecycle Management** — Detection and versioning of external CLI binaries (`VALID_TOOLS` list covering 13 managed apps) [src-tauri/src/commands/misc.rs:173-176]() across native and WSL environments.
4. **System Shell Integration** — Launching platform-specific terminal emulators and managing system tray state (`tray_panel.rs`) [src-tauri/src/tray_panel.rs:25-32]().

Sources: `[src-tauri/src/commands/misc.rs:157-176]`, `[src-tauri/src/dsh_config.rs:18-26]`, `[src-tauri/src/tray_panel.rs:25-32]`, `[src/lib/utils/base64.ts:32-66]()`

---

## Deep Link Protocol (`ccswitch://`)

The deep link system enables external sources (such as web pages or documentation) to invoke configuration imports safely. CC Switch applies client-side safety classification to prevent accidental security regressions.

```mermaid
sequenceDiagram
    participant OS as "OperatingSystem"
    participant Decoder as "decodeBase64Utf8() <br/>[src/lib/utils/base64.ts:32-66]()"
    participant Parser as "classifyEndpoint() <br/>[src/utils/deeplinkRisk.ts:140-187]()"
    participant UI as "DeepLinkImportDialog"

    OS->>Decoder: "ccswitch://v1/import?payload=..."
    Decoder->>Parser: "Extract payload string & parse JSON"
    Parser->>UI: "Classify risk level & render confirmation UI"
```

**Deep Link Processing Pipeline**

- **Decoding & Normalization**: Incoming URIs are processed using `decodeBase64Utf8` [src/lib/utils/base64.ts:32-66]() to support URL-safe Base64 alphabets and missing padding.
- **Risk Classification**: Security filters identify potential issues (e.g., local/private endpoints or shell execution wrappers) to surface clear warnings in the UI before committing changes.

For details, see [Deep Links and Import](#9.2).

Sources: `[src/lib/utils/base64.ts:32-66]`, `[src/utils/deeplinkRisk.ts:140-187]()`

---

## System Tray and Environment Conflicts

CC Switch maintains background operational states and monitors host environments for variable pollution or conflicts.

- **System Tray Panel**: The tray panel architecture supports native glass (macOS `NSGlassEffectView` / `NSVisualEffectView`) and frosted canvas modes (Windows and Linux) [src-tauri/src/tray_panel.rs:25-32]() to display quick provider switching and usage metrics.
- **Versioning and Diagnostics**: Tool states are checked via `get_tool_versions` [src-tauri/src/commands/misc.rs:157-171]() to distinguish between uninstalled tools and broken runtimes across supported apps (`claude`, `codex`, `gemini`, `grok`, `opencode`, `openclaw`, `hermes`, `pi`, `mcode`, `kimi`, `dsh`, `agy`, `omp`) [src-tauri/src/commands/misc.rs:173-176]().

For details, see [System Tray and Tray Panel](#9.3) and [AI Application Configuration](#9.1).

Sources: `[src-tauri/src/tray_panel.rs:25-32]`, `[src-tauri/src/commands/misc.rs:157-176]()`

---

## Terminal and Shell Integration

CC Switch allows users to open pre-configured terminal sessions bound to specific application profiles or working directories.

| Component | Responsibility | Code Identifier |
| :--- | :--- | :--- |
| **Terminal Launcher** | Spawns platform-specific terminals & shells | `launch_terminal` [src-tauri/src/session_manager/terminal/mod.rs:3-32]() |
| **Terminal Selection UI** | Platform-specific options dropdown | `TerminalSelect` [src/components/settings/TerminalSettings.tsx:83-109]() |
| **Linux Webview Patch** | Fixes input regions and focus | `configure_webview` [src-tauri/src/linux_fix.rs:43-60]() |

The terminal integration abstraction layer handles platform differences (macOS AppleScript automation vs. Linux/Windows terminal invocation arguments) and provides robust shell escaping and login shell PATH resolution.

For details, see [Terminal Integration](#9.4).

Sources: `[src-tauri/src/session_manager/terminal/mod.rs:3-32]`, `[src/components/settings/TerminalSettings.tsx:83-109]`, `[src-tauri/src/linux_fix.rs:43-60]()`

---

