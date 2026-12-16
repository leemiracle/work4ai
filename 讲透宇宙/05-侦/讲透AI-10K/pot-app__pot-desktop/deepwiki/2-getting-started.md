<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.node-version](.node-version)
- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_KR.md](README_KR.md)
- [com.pot_app.pot.metainfo.xml](com.pot_app.pot.metainfo.xml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This page guides you through installing Pot Desktop on your platform, configuring the application on first run, and understanding the basic workflow patterns. For detailed architecture information, see [Architecture](#3). For advanced translation features, see [Translation System](#4). For OCR functionality, see [OCR and Recognition](#5).

---

## System Requirements

The application has minimal runtime requirements but varies by platform:

| Platform | Minimum Requirements | Notes |
|----------|---------------------|--------|
| **Windows** | WebView2 Runtime | Bundled in most Windows 10/11 installations |
| **macOS** | macOS 10.15+ | Apple Silicon and Intel supported |
| **Linux** | glibc 2.28+, openssl-1.1 | Debian/Ubuntu packages available |

**For manual compilation:**
- Node.js >= 21 [ .node-version:1-1 ]()
- pnpm >= 8.5.0  
- Rust >= 1.80.0

**Sources:** [README.md:418-427](), [README_EN.md:418-425](), [.node-version:1-1]()

---

## Installation by Platform

### Windows Installation

#### Method 1: Winget (Recommended)

```powershell
winget install Pylogmon.pot
```

The package identifier is `Pylogmon.pot` as configured in the WinGet package manager integration [README.md:181-182]().

#### Method 2: Manual Installation

1. Download the appropriate installer from the [GitHub Releases](https://github.com/pot-app/pot-desktop/releases/latest) page:
   - 64-bit systems: `pot_{version}_x64-setup.exe` [README.md:188-188]()
   - 32-bit systems: `pot_{version}_x86-setup.exe` [README.md:189-189]()
   - ARM64 systems: `pot_{version}_arm64-setup.exe` [README.md:190-190]()

2. Execute the installer.

The installer is built using NSIS and configured in [src-tauri/tauri.conf.json:65-104]() with bundle settings including product name `pot` and identifier `com.pot-app.desktop` [src-tauri/tauri.conf.json:10-70]().

#### Troubleshooting: WebView2 Issues

**Symptom:** Application launches but no window appears, tray icon unresponsive.

**Cause:** Missing or disabled `Microsoft.Web.WebView2` runtime [README.md:198-198]().

**Solution:**
1. Install WebView2 from Microsoft's official distribution.
2. For enterprise environments where WebView2 cannot be installed, download the bundled runtime version: `pot_{version}_{arch}_fix_webview2_runtime-setup.exe` [README.md:200-201]().

**Sources:** [README.md:176-203](), [README_EN.md:176-202](), [src-tauri/tauri.conf.json:10-104]()

---

### macOS Installation

#### Method 1: Homebrew (Recommended)

```bash
# Add the Pot tap
brew tap pot-app/homebrew-tap

# Install
brew install --cask pot
```

#### Method 2: Manual Installation

1. Download the DMG installer from [GitHub Releases](https://github.com/pot-app/pot-desktop/releases/latest):
   - Apple Silicon (M1/M2/M3): `pot_{version}_aarch64.dmg` [README.md:214-214]()
   - Intel processors: `pot_{version}_x64.dmg` [README.md:213-213]()

2. Open the DMG file and drag `pot.app` to the Applications folder.

#### Troubleshooting: Gatekeeper and Code Signing

**Symptom:** "pot cannot be opened because the developer cannot be verified."

**Solution:** As of version 3.0.7, macOS builds are officially code-signed to prevent verification issues [CHANGELOG:5-5](). If issues persist, use `xattr -d com.apple.quarantine /Applications/pot.app` [README.md:224-224]().

**Symptom:** Screenshot issues on macOS.
**Fix:** Version 3.0.7 fixed specific macOS screenshot bugs [CHANGELOG:9-9]().

**Sources:** [README.md:204-244](), [README_EN.md:204-243](), [CHANGELOG:1-11]()

---

### Linux Installation

#### Debian/Ubuntu

```bash
# Install with apt
sudo apt-get install ./pot_{version}_amd64.deb
```

**Required dependencies** (declared in build configuration):
- `libxdo-dev`
- `libxcb1`
- `libxrandr2`
- `tesseract-ocr` (for System OCR on Linux) [src-tauri/tauri.conf.json:83-88]()

#### Arch Linux / Manjaro

Available via AUR as `pot-translation` or `pot-translation-bin` [README.md:256-261]().

#### Flatpak

Available as `com.pot_app.pot` on Flathub [README.md:281-282]().

**Sources:** [README.md:245-287](), [README_EN.md:245-282](), [src-tauri/tauri.conf.json:82-97]()

---

## Manual Compilation

For development or custom builds:

```bash
# Clone repository
git clone https://github.com/pot-app/pot-desktop.git
cd pot-desktop

# Install JavaScript dependencies
pnpm install

# Build/Dev commands (defined in tauri.conf.json)
pnpm dev   # beforeDevCommand: pnpm dev
pnpm build # beforeBuildCommand: pnpm build
```

The build process uses Vite (dev server at `localhost:1420`) and outputs to `../dist` [src-tauri/tauri.conf.json:3-6]().

**Sources:** [src-tauri/tauri.conf.json:1-8]()

---

## First Launch Configuration

### Initial Window and Permissions

On first launch, Pot Desktop initializes the system tray and loads the background daemon.

```mermaid
graph TD
    Launch["First Launch<br/>pot executable"]
    CheckPerms["Permission Check"]
    
    WindowsPerms["Windows:<br/>No special permissions"]
    MacOSPerms["macOS:<br/>Accessibility & Screen Recording"]
    LinuxPerms["Linux:<br/>X11/Wayland dependencies"]
    
    CreateTray["Create System Tray Icon<br/>src-tauri/tauri.conf.json"]
    LoadDaemon["Load Daemon Window<br/>label: 'daemon'"]
    
    Launch --> CheckPerms
    CheckPerms --> WindowsPerms
    CheckPerms --> MacOSPerms
    CheckPerms --> LinuxPerms
    
    WindowsPerms --> CreateTray
    MacOSPerms --> CreateTray
    LinuxPerms --> CreateTray
    
    CreateTray --> LoadDaemon
```

The **Daemon** window is the only window predefined in the Tauri configuration; it runs `daemon.html` and is invisible by default [src-tauri/tauri.conf.json:110-117]().

**Sources:** [src-tauri/tauri.conf.json:110-122]()

---

## Basic Workflow Overview

Pot Desktop provides several primary interaction modes:

```mermaid
graph LR
    subgraph "Input Methods (Natural Language Space)"
        Selection["Selection Translate"]
        Input["Input Translate"]
        Clipboard["Clipboard Monitor"]
        OCR["Screenshot OCR"]
    end
    
    subgraph "Code Entities (Code Entity Space)"
        TWindow["Window: 'translate'"]
        RWindow["Window: 'recognize'"]
        DWindow["Window: 'daemon'"]
        Tray["SystemTray"]
    end
    
    Selection --> TWindow
    Input --> TWindow
    Clipboard --> DWindow
    OCR --> RWindow
    
    Tray --> TWindow
    Tray --> RWindow
```

### Workflow 1: Selection Translation
Select text and press the hotkey. The software captures the selection and opens the translation window [README.md:47-50]().

### Workflow 2: Input Translation
Press the hotkey to call up the translation window, type text, and press Enter [README.md:49-50]().

### Workflow 3: Clipboard Monitoring
Enable via the icon in the translation panel. Any text copied to the clipboard will be automatically translated [README.md:52-55]().

### Workflow 4: Screenshot OCR/Translate
Press the hotkey, select an area, and the software performs OCR (using engines like `Windows.Media.OCR` or `Apple Vision`) and optionally translates the result [README.md:52-55](), [README_EN.md:109-112]().

**Sources:** [README.md:45-56](), [README_EN.md:45-57](), [src-tauri/tauri.conf.json:110-122]()

---

## Core Application Components

### Window Architecture

| Window Label | URL | Role | Config |
|--------------|-----|------|--------|
| `daemon` | `daemon.html` | Background process, event handling | [src-tauri/tauri.conf.json:113-115]() |
| `translate` | (Dynamic) | Main translation interface | Runtime Generated |
| `recognize` | (Dynamic) | OCR result and image display | Runtime Generated |

The application uses a strict Content Security Policy (CSP) allowing `asset:` protocols for local files and `https:` for external services [src-tauri/tauri.conf.json:107-108]().

### Service System

Pot supports parallel execution across multiple service types:
- **Translation:** OpenAI, Gemini, DeepL, etc. [README_EN.md:81-103]()
- **OCR:** System OCR, Baidu, Tencent, etc. [README_EN.md:107-123]()
- **TTS:** Lingva [README_EN.md:127-129]()
- **Collection:** Anki, Eudic [README_EN.md:133-138]()

### Update System
The application includes an auto-updater configured with public key `dW50cnVzdGVk...` and endpoints pointing to GitHub releases [src-tauri/tauri.conf.json:123-131]().

**Sources:** [src-tauri/tauri.conf.json:107-131](), [README_EN.md:81-140]()

---

## External Integration

Pot Desktop listens on a local port for external calls, allowing integration with other productivity tools:

| Tool | Platform | Integration Method |
|------|----------|--------------------|
| **PopClip** | macOS | Extension |
| **SnipDo** | Windows | Extension |
| **Raycast** | macOS | Extension |

**Sources:** [README.md:289-365](), [README_EN.md:286-360]()

---

