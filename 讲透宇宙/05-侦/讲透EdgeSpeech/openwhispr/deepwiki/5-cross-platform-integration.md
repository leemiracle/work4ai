<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 5 Cross-Platform Integration · fetched 2026-11-25 -->

# Cross-Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/linux-fast-paste.c](resources/linux-fast-paste.c)
- [resources/macos-text-monitor.swift](resources/macos-text-monitor.swift)
- [resources/windows-fast-paste.c](resources/windows-fast-paste.c)
- [scripts/build-linux-fast-paste.js](scripts/build-linux-fast-paste.js)
- [src/helpers/clipboard.js](src/helpers/clipboard.js)
- [src/helpers/selectionManager.js](src/helpers/selectionManager.js)
- [test/helpers/clipboardRestore.test.js](test/helpers/clipboardRestore.test.js)
- [test/helpers/linuxTerminalClasses.test.js](test/helpers/linuxTerminalClasses.test.js)
- [test/helpers/selectionManager.test.js](test/helpers/selectionManager.test.js)

</details>



This document describes OpenWhispr's cross-platform architecture and platform-specific implementations for macOS, Windows, and Linux. It covers how the application detects and adapts to different operating systems, window managers, and desktop environments, as well as the native binaries and system APIs used to provide seamless dictation functionality.

For details on specific subsystems, see the child pages:
- [Clipboard and Paste Automation](#5.1)
- [Global Hotkey System](#5.2)
- [Permissions and System Integration](#5.3)
- [Platform-Specific Features](#5.4)

## Purpose and Scope

OpenWhispr runs as an Electron application on macOS, Windows, and Linux. It requires extensive platform-specific code to handle:

- **Clipboard operations and paste automation** with multi-tiered strategies and terminal-specific detection [src/helpers/clipboard.js:15-64]().

- **Global hotkey registration** including the macOS Globe key and Linux Wayland D-Bus protocols [src/helpers/windowManager.js:1-50]().

- **System permissions** for microphone access, accessibility, screen recording, and system audio capture [src/helpers/clipboard.js:11-14]().

- **Window management** behaviors such as click-through transparency and always-on-top enforcement [src/helpers/windowManager.js:109-126]().

- **Native binary integration** for low-latency transcription and input simulation, including platform-specific fast-paste binaries [src/helpers/whisper.js:154-165](), [resources/linux-fast-paste.c:20-140]().

The codebase abstracts these platform differences through manager classes like `ClipboardManager`, `HotkeyManager`, and `WindowManager`, while maintaining platform-specific code paths and native helper binaries.

---

## Platform Detection and Configuration

### Runtime Platform Detection

OpenWhispr detects the runtime environment primarily using `process.platform`. Additional Linux session detections refine input simulation strategies based on the session type (X11 vs. Wayland) and desktop environment (GNOME, KDE, Hyprland).

| Platform   | Detection Logic                             | Purpose                                                                    |
|------------|--------------------------------------------|----------------------------------------------------------------------------|
| macOS      | `process.platform === "darwin"`             | Enable Globe key listener, native `macos-fast-paste`, accessibility checks |
| Windows    | `process.platform === "win32"`               | Use native `windows-fast-paste.exe` and Windows features                   |
| Linux X11  | `process.env.XDG_SESSION_TYPE !== "wayland"` | Use `linux-fast-paste` with XTest and X11 clipboard APIs                   |
| Linux Wayland | `process.env.XDG_SESSION_TYPE === "wayland"` | Use D-Bus portals, `uinput` for input simulation in GNOME/KDE/Hyprland    |

### Platform-Specific Initialization

The main process configures platform-dependent settings at startup, including environment variables to ensure Wayland compatibility, forcing XWayland for specific compositors to support transparency and global shortcuts.

```mermaid
graph TB
  Start["App Startup"]
  DetectPlat["Detect `process.platform`"]
  DetectSession["Detect Linux session type & DE"]
  InitConfig["Apply platform-specific initialization"]

  Start --> DetectPlat
  DetectPlat --> DetectSession
  DetectSession --> InitConfig

  subgraph Code Entities
    main["main.js"]
    getLinuxSessionInfo["getLinuxSessionInfo()"]
    getLinuxDesktopEnv["getLinuxDesktopEnv()"]
  end

  DetectPlat --> main
  DetectSession --> getLinuxSessionInfo
  getLinuxSessionInfo --> getLinuxDesktopEnv
  InitConfig --> main
```

**Sources:** [src/helpers/clipboard.js:15-46](), [src/helpers/clipboard.js:96-100](), [main.js:1-17]()

---

## Native Binary Resolution

OpenWhispr leverages platform-tailored native binaries for performance-critical operations such as clipboard control and transcription:

| Binary                   | Platform | Purpose                               | Manager / Code Location     |
|--------------------------|----------|-------------------------------------|----------------------------|
| `macos-fast-paste`       | macOS    | CGEvent-based fast paste simulation | `ClipboardManager`          |
| `windows-fast-paste.exe` | Windows  | SendInput-based fast paste           | `ClipboardManager`          |
| `linux-fast-paste`       | Linux    | X11 XTest, uinput, portal paste      | `ClipboardManager` + native code |
| `nircmd.exe`             | Windows  | Fallback paste automation             | `ClipboardManager`          |
| `whisper-server`         | All      | Local Whisper transcription server   | `WhisperManager`            |

The Linux native binary is built from `resources/linux-fast-paste.c`. It supports advanced input simulation methods including uinput for Wayland and D-Bus portals, with fallbacks to X11 methods. Building this binary is automated via `scripts/build-linux-fast-paste.js`, which checks for available dependencies like `libx11` and `atspi` to enable features.

**Sources:** [src/helpers/clipboard.js:72-84](), [src/helpers/whisper.js:156-165](), [resources/linux-fast-paste.c:20-136](), [scripts/build-linux-fast-paste.js:14-215]()

---

## Clipboard and Paste Automation

The `ClipboardManager` implements a multi-tiered paste strategy optimized for each platform. It attempts to use native fast-paste binaries, falling back to system scripts and clipboard APIs as needed. It also handles complex cases like terminal emulator detection and Wayland clipboard synchronization challenges.

### Paste Strategy Overview

```mermaid
graph TB
  PASTE["ClipboardManager.pasteText()"]
  Platform{"Platform?"}
  Mac["macos-fast-paste\n(CGEvent)"]
  Win["windows-fast-paste.exe\n(SendInput)"]
  Linux["linux-fast-paste\n(uinput/XTest/Portal)"]
  PrimarySel["_writePrimarySelection()\n(xclip/wl-copy)"]

  FallbackMac["AppleScript (osascript Key Code 9)"]
  FallbackWin["nircmd.exe"]

  PASTE --> Platform
  Platform -->|macOS| Mac
  Platform -->|Windows| Win
  Platform -->|Linux| Linux
  Linux --> PrimarySel
  Mac --> FallbackMac
  Win --> FallbackWin
```

On Linux, the `PRIMARY` selection (X11's highlight-to-copy buffer) is mirrored along with the clipboard to support reliable pasting in terminal emulators, which frequently bind Shift+Insert to this buffer.

The manager also caches and probes window classes and process executables to detect terminal emulators, selectively sending terminal-friendly paste sequences (`Ctrl+Shift+V`) instead of normal paste (`Ctrl+V`).

**Sources:** [src/helpers/clipboard.js:15-64](), [src/helpers/clipboard.js:102-152](), [resources/linux-fast-paste.c:20-140]()

---

## Global Hotkey System

The `HotkeyManager` controls registering global hotkeys across platforms. It uses Electron's `globalShortcut` API as the baseline and integrates native platform features for specialized keys and modes.

| Feature          | macOS                | Windows                         | Linux                                  |
|------------------|----------------------|--------------------------------|---------------------------------------|
| Standard Hotkey  | Electron `globalShortcut` | Electron `globalShortcut`        | Electron `globalShortcut`               |
| Push-to-Talk     | `macCompoundPushState` (Globe key) | Win32 hooks `winPushState`         | D-Bus, KDE, GNOME, Hyprland integrations |
| Special Keys     | Globe (Fn) key listener | Modifier-only keys & hooks     | Custom keycodes via D-Bus, uinput       |

Special keys like the macOS Globe key are handled with dedicated listeners to enable push-to-talk or context-sensitive hotkeys. Linux desktops integrate via various D-Bus interfaces, including GNOME and KDE, with some Wayland compositors like Hyprland receiving specific handling.

For detailed platform strategies and validation UI experience, see the child page [Global Hotkey System](#5.2).

**Sources:** [src/helpers/windowManager.js:1-50](), [main.js:22]()

---

## Permissions and System Integration

OpenWhispr requests necessary permissions per platform to enable features:

- **macOS Accessibility**: Required for `macos-fast-paste` and AppleScript paste fallbacks. Verified using Electron's `systemPreferences.isTrustedAccessibilityClient()` [src/helpers/clipboard.js:11-14]().
- **Linux uinput**: Requires additional setup for native input emulation on Wayland compositors.
- **Microphone and Screen Recording**: Electron APIs request these permissions and react UI guides the user.
- **Auto-Start / Installer Integration**: Platform-dependent post-install scripts configure autostart.
- **System Audio Capture**: Permissions on macOS and Windows managed via platform-specific APIs.

Linux systems use uinput and atspi support for input simulation and terminal detection, with fallback mechanisms for Wayland portals [scripts/build-linux-fast-paste.js:50-160]().

For full details, see the child page [Permissions and System Integration](#5.3).

**Sources:** [src/helpers/clipboard.js:11-14](), [scripts/build-linux-fast-paste.js:169-174](), [main.js:28]()

---

## Platform-Specific Features

OpenWhispr implements various enhancements tailored per OS to improve usability and integration:

| Platform | Features |
|----------|----------|
| macOS    | Tray icons with proper template support, dock icon management, native accessibility integration, Globe key support, CoreAudio Tap for system audio [src/helpers/tray.js:70-80]() |
| Windows  | Single taskbar entry grouping using `app.setAppUserModelId`, native tray helpers, classic hotkey hooks [main.js:120-140]() |
| Linux    | Desktop entry matching to integrate with GNOME, KDE, Hyprland Wayland compositors, handling transparent windows and visual consistency with compositor quirks [main.js:100-114](), [src/helpers/clipboard.js:15-64]() |

### Code Entity to System Mapping: Platform Features

```mermaid
graph LR
  MacOS["macOS Platform Features"]
  WinOS["Windows Platform Features"]
  LinuxOS["Linux Platform Features"]

  TrayMgr["TrayManager"]
  WinMgr["WindowManager"]
  ClipMgr["ClipboardManager"]
  MainProc["main.js"]

  MacOS --> |"Tray, Clipboard, Globe Key"| TrayMgr
  MacOS --> |"Clipboard & Accessibility"| ClipMgr
  WinOS --> |"AppUserModelId, Windows Helpers"| MainProc
  LinuxOS --> |"Wayland D-Bus, Clipboard"| ClipMgr
  LinuxOS --> |"Window Management"| WinMgr
  WinMgr --> |"Platform Window Behaviors"| MacOS
  WinMgr --> |"Platform Window Behaviors"| LinuxOS
```

See the child page [Platform-Specific Features](#5.4) for a deep dive into these.

**Sources:** [src/helpers/tray.js:70-80](), [src/helpers/windowManager.js:109-126](), [main.js:100-140](), [src/helpers/clipboard.js:15-64]()

---

# References

- ClipboardManager primary paste and terminal detection: [src/helpers/clipboard.js:15-64]()
- Linux native paste binary and build script: [resources/linux-fast-paste.c:20-136](), [scripts/build-linux-fast-paste.js:14-215]()
- Windows native paste binary: [resources/windows-fast-paste.c:1-200]()
- Clipboard selection capturing: [src/helpers/selectionManager.js:90-170]()
- HotkeyManager and platform adaptations: [src/helpers/windowManager.js:1-54]()
- macOS Accessibility Monitor: [resources/macos-text-monitor.swift:1-185]()
- Main platform initialization: [main.js:1-140]()

---

This overview introduces the core platform-specific integrations in OpenWhispr. Refer to the following child pages for comprehensive technical documentation:

- [Clipboard and Paste Automation](#5.1)
- [Global Hotkey System](#5.2)
- [Permissions and System Integration](#5.3)
- [Platform-Specific Features](#5.4)

---

