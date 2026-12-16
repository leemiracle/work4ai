<!-- source: DeepWiki mcp.deepwiki.com · repo 4ian/GDevelop · page 4 Electron Application · fetched 2026-11-12 -->

# Electron Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/.gitignore
- newIDE/app/package-lock.json
- newIDE/app/package.json
- newIDE/app/public/index.html
- newIDE/app/scripts/make-version-metadata.js
- newIDE/app/src/Utils/Analytics/EventSender.js
- newIDE/app/src/Utils/Window.js
- newIDE/app/src/Version/index.js
- newIDE/app/src/index.js
- newIDE/electron-app/.env.dist
- newIDE/electron-app/app/LocalFileUploader.js
- newIDE/electron-app/app/Utils/UrlLoader.js
- newIDE/electron-app/app/main.js
- newIDE/electron-app/app/package-lock.json
- newIDE/electron-app/app/package.json
- newIDE/electron-app/build/entitlements.mac.inherit.plist
- newIDE/electron-app/package-lock.json
- newIDE/electron-app/package.json
- newIDE/electron-app/scripts/app-build.js
- newIDE/electron-app/scripts/build.js
- newIDE/electron-app/scripts/electron-builder-after-sign.js

</details>



This document covers the Electron wrapper for GDevelop's IDE, explaining how it enables the application to run as a desktop program with access to native system capabilities. It details the main process architecture, IPC communication mechanisms, and build system.

For information about the actual IDE components running within Electron, see [IDE Components](#3).

## Architecture Overview

The GDevelop Electron application wraps the React-based IDE in an Electron shell, providing native desktop capabilities while maintaining compatibility with the web version. The application uses Electron version 18.2.2.

**Electron Application Structure**

```mermaid
graph TB
    subgraph "newIDE/electron-app/"
        MainEntry["app/main.js<br/>(Main Process Entry)"]
        AppPkg["app/package.json<br/>v5.6.251"]
        
        subgraph "app/ - Main Process Modules"
            LocalUpload["LocalFileUploader.js<br/>uploadLocalFile()"]
            LocalDownload["LocalFileDownloader.js<br/>downloadLocalFile()"]
            ServeFolder["ServeFolder.js<br/>serveFolder()"]
            DebugServer["DebuggerServer.js<br/>startDebuggerServer()"]
            PreviewWin["PreviewWindow.js<br/>openPreviewWindow()"]
            MainMenu["MainMenu.js<br/>buildElectronMenuFromDeclarativeTemplate()"]
            FSWatch["LocalFilesystemWatcher.js<br/>setupWatcher()"]
            URLLoad["Utils/UrlLoader.js<br/>load(), registerGdideProtocol()"]
            ExtEditor["LocalExternalEditorWindow.js<br/>loadExternalEditorWindow()"]
            Discord["DiscordRichPresence.js<br/>setUpDiscordRichPresence()"]
        end
        
        BuildScripts["scripts/build.js<br/>scripts/app-build.js"]
        ElectronBuilderCfg["electron-builder-config.js"]
    end
    
    subgraph "newIDE/app/ - Renderer Process"
        IndexHTML["public/index.html<br/>&lt;div id='root'&gt;"]
        Bootstrap["src/index.js<br/>Bootstrapper component"]
        LocalApp["src/LocalApp.js<br/>Desktop-specific UI"]
        WindowUtil["src/Utils/Window.js<br/>setTitle(), setBounds()"]
        OptReq["src/Utils/OptionalRequire.js<br/>optionalRequire()"]
        EventSender["src/Utils/Analytics/EventSender.js<br/>recordEvent()"]
    end
    
    MainEntry --> LocalUpload
    MainEntry --> LocalDownload
    MainEntry --> ServeFolder
    MainEntry --> DebugServer
    MainEntry --> PreviewWin
    MainEntry --> MainMenu
    MainEntry --> FSWatch
    MainEntry --> URLLoad
    MainEntry --> ExtEditor
    MainEntry --> Discord
    
    MainEntry -.loads.-> IndexHTML
    IndexHTML --> Bootstrap
    Bootstrap --> LocalApp
    LocalApp --> WindowUtil
    LocalApp --> OptReq
    LocalApp --> EventSender
    
    IPC["ipcMain ↔ ipcRenderer"]
    Remote["@electron/remote v2.0.8"]
    
    MainEntry <--> IPC
    LocalApp <--> IPC
    MainEntry <--> Remote
    WindowUtil --> Remote
```

**Key Characteristics:**
- **Main Process**: Node.js environment running `app/main.js` with access to Electron APIs and Node modules
- **Renderer Process**: Chromium environment running the React application with limited Node.js access via `nodeIntegration: true`
- **IPC Mechanisms**: Uses both `ipcMain`/`ipcRenderer` for async communication and `@electron/remote` for synchronous remote calls
- **Build Output**: Packaged into platform-specific installers (.exe for Windows, .dmg for macOS, .AppImage for Linux)

Sources: [newIDE/electron-app/app/main.js:1-10](), [newIDE/electron-app/app/package.json:1-10](), [newIDE/app/src/index.js:1-25](), [newIDE/app/public/index.html:1-15]()

## Main Process

The main process (`main.js`) serves as the entry point for the Electron application. It handles initialization, window management, and provides native system capabilities through IPC handlers.

### Application Initialization

**Main Process Startup Sequence**

```mermaid
sequenceDiagram
    participant Electron as "electron.app"
    participant Main as "main.js"
    participant Protocol as "protocol.registerSchemesAsPrivileged()"
    participant BrowserWin as "new BrowserWindow()"
    participant Remote as "@electron/remote"
    participant URLLoader as "UrlLoader.load()"
    participant AutoUpd as "autoUpdater"
    
    Electron->>Main: "app.on('ready')"
    Main->>Main: "parseArgs(process.argv)"
    Note over Main: "args = { dev-tools, disable-update-check, mode, width, height }"
    Main->>Protocol: "registerGdideProtocol({ isDev })"
    Note over Protocol: "Register gdide:// for HTML modules"
    Main->>BrowserWin: "width: 800, height: 600<br/>webPreferences: { nodeIntegration: true }"
    BrowserWin-->>Main: "mainWindow"
    Main->>Remote: "initialize(); enable(mainWindow.webContents)"
    Main->>URLLoader: "load({ window, isDev, path: '/index.html' })"
    Note over URLLoader: "Dev: http://localhost:3000<br/>Prod: file://app/www/index.html"
    Main->>Main: "Menu.setApplicationMenu(buildPlaceholderMainMenu())"
    Main->>Main: "Setup IPC handlers (163+ lines)"
    Main->>AutoUpd: "autoUpdater.logger = log"
    Main->>Main: "setUpDiscordRichPresence(ipcMain)"
```

**Initialization Steps:**

1. **Argument Parsing** ([main.js:62-68]()): Parses command-line arguments using `minimist`, supporting `--dev-tools`, `--disable-update-check`, and window dimensions
2. **Protocol Registration** ([main.js:71]()): Registers `gdide://` scheme for loading JavaScript modules (required for HTML module support)
3. **Window Creation** ([main.js:86-131]()): Creates `BrowserWindow` with `nodeIntegration: true` and `contextIsolation: false` to allow Node.js access in renderer
4. **Remote Module** ([main.js:46, 135]()): Initializes `@electron/remote` to enable synchronous IPC calls from renderer
5. **Content Loading** ([main.js:146-151]()): Loads either development server (`http://localhost:3000`) or production build (`file://app/www/index.html`)
6. **IPC Handlers** ([main.js:163-390]()): Registers all IPC handlers for file operations, preview windows, external editors, debugging, etc.
7. **Auto-Updater** ([main.js:54-56, 392-460]()): Configures `electron-updater` with logging and sets up update event handlers
8. **Discord Integration** ([main.js:462]()): Enables Discord Rich Presence for showing game development activity

Sources: [newIDE/electron-app/app/main.js:1-80](), [newIDE/electron-app/app/main.js:86-164](), [newIDE/electron-app/app/Utils/UrlLoader.js:11-21]()

### Native Capabilities

The main process provides various native capabilities:

1. **File System Access**:
   - Local file uploading: `LocalFileUploader.js`
   - Local file downloading: `LocalFileDownloader.js`
   - File system watching: `LocalFilesystemWatcher.js`

2. **Networking**:
   - Local development server: `ServeFolder.js`
   - Network IP discovery
   - Debugger WebSocket server: `DebuggerServer.js`

3. **Window Management**:
   - Preview windows: `PreviewWindow.js`
   - External editor windows (Piskel, JFXR, Yarn)
   - Title bar customization

4. **System Integration**:
   - Auto-updates via `electron-updater`
   - Discord Rich Presence
   - URL handling

Sources: [newIDE/electron-app/app/main.js:176-424]()

## IPC Communication

The Electron application uses two IPC patterns:

1. **`ipcMain.handle()` / `ipcRenderer.invoke()`**: Async request-response pattern (returns Promise)
2. **`ipcMain.on()` / `ipcRenderer.send()`**: One-way or callback-based messaging

**IPC Communication Flow**

```mermaid
sequenceDiagram
    participant Renderer as "LocalApp.js<br/>(Renderer)"
    participant IPCRenderer as "ipcRenderer"
    participant IPCMain as "ipcMain"
    participant Handler as "main.js<br/>Handler"
    participant Module as "PreviewWindow.js"
    
    Note over Renderer: "User triggers preview"
    Renderer->>IPCRenderer: "ipcRenderer.invoke('preview-open', options)"
    IPCRenderer->>IPCMain: "IPC message"
    IPCMain->>Handler: "ipcMain.handle('preview-open')"
    Handler->>Module: "openPreviewWindow({ parentWindow, ... })"
    Module-->>Handler: "{ id: windowId }"
    Handler-->>IPCMain: "return { id }"
    IPCMain-->>IPCRenderer: "Promise resolves"
    IPCRenderer-->>Renderer: "{ id: windowId }"
    
    Note over Renderer: "Auto-updater check"
    Renderer->>IPCRenderer: "ipcRenderer.on('update-status', callback)"
    Note over Handler: "autoUpdater fires event"
    Handler->>IPCMain: "mainWindow.webContents.send('update-status', status)"
    IPCMain->>IPCRenderer: "Event message"
    IPCRenderer->>Renderer: "callback(status)"
```

**IPC Handlers Implemented in main.js**

| IPC Channel | Type | Handler Location | Implementation Module | Purpose |
|-------------|------|------------------|----------------------|---------|
| `preview-open` | `handle` | [main.js:185-196]() | `PreviewWindow.openPreviewWindow()` | Create game preview window with capture options |
| `preview-close` | `handle` | [main.js:197-199]() | `PreviewWindow.closePreviewWindow()` | Close specific preview by window ID |
| `preview-close-all` | `handle` | [main.js:201-203]() | `PreviewWindow.closeAllPreviewWindows()` | Close all open preview windows |
| `piskel-load` | `handle` | [main.js:206-213]() | `loadExternalEditorWindow()` | Load Piskel sprite editor |
| `jfxr-load` | `handle` | [main.js:216-223]() | `loadExternalEditorWindow()` | Load JFXR sound effect generator |
| `yarn-load` | `handle` | [main.js:226-233]() | `loadExternalEditorWindow()` | Load Yarn dialogue tree editor |
| `local-file-upload` | `on` | [main.js:236-258]() | `LocalFileUploader.uploadLocalFile()` | Upload local file to signed URL with progress |
| `titlebar-set-overlay-options` | `handle` | [main.js:261-272]() | `mainWindow.setTitleBarOverlay()` | Customize Windows titlebar colors |
| `window-maximize-toggle` | `handle` | [main.js:275-283]() | `mainWindow.isMaximized()` | Toggle window maximize/restore |
| `local-file-download` | `handle` | [main.js:286-289]() | `LocalFileDownloader.downloadLocalFile()` | Download file from URL to local path |
| `local-file-save-from-arraybuffer` | `handle` | [main.js:290-299]() | `saveLocalFileFromArrayBuffer()` | Save ArrayBuffer to local file |
| `local-filesystem-watcher-setup` | `handle` | [main.js:302-314]() | `setupWatcher()` | Watch folder for file changes |
| `local-filesystem-watcher-disable` | `handle` | [main.js:315-320]() | `disableWatcher()` | Stop file system watcher by ID |
| `serve-folder` | `on` | [main.js:323-332]() | `ServeFolder.serveFolder()` | Start local HTTP server for folder |
| `stop-server` | `on` | [main.js:334-340]() | `ServeFolder.stopServer()` | Stop local HTTP server |
| `get-local-network-ip` | `on` | [main.js:342-344]() | `findLocalIp()` | Get device's local network IP address |
| `setup-local-gdjs-development-watcher` | `on` | [main.js:347-349]() | `setupLocalGDJSDevelopmentWatcher()` | Watch GDJS runtime for hot-reload |
| `close-local-gdjs-development-watcher` | `on` | [main.js:351-353]() | `closeLocalGDJSDevelopmentWatcher()` | Stop GDJS runtime watcher |
| `debugger-start-server` | `on` | [main.js:364-380]() | `DebuggerServer.startDebuggerServer()` | Start WebSocket server for game debugging |
| `debugger-send-message` | `on` | [main.js:382-386]() | `DebuggerServer.sendMessage()` | Send message to debugger client |
| `debugger-close-all-connections` | `on` | [main.js:388-390]() | `DebuggerServer.closeAllConnections()` | Close all debugger WebSocket connections |
| `updates-check-and-download` | `on` | [main.js:392-398]() | `autoUpdater.checkForUpdatesAndNotify()` | Check and auto-download updates |
| `updates-check` | `on` | [main.js:400-404]() | `autoUpdater.checkForUpdates()` | Check for updates without downloading |
| `set-main-menu` | `on` | [main.js:163-167]() | `buildElectronMenuFromDeclarativeTemplate()` | Update application menu from template |

**Renderer to Main Communication**

The renderer process accesses these handlers through utility wrappers that provide a clean API:

```javascript
// Example: Window.js uses @electron/remote for synchronous calls
const browserWindow = remote.getCurrentWindow();
browserWindow.setTitle(title);

// Example: Direct IPC for async operations
ipcRenderer.invoke('preview-open', options);
```

Sources: [newIDE/electron-app/app/main.js:163-404](), [newIDE/app/src/Utils/Window.js:8-12]()

## Renderer Process Integration

The renderer process (React app) integrates with Electron through utility modules that provide an abstraction layer over Electron APIs, ensuring compatibility with both desktop and web environments.

### Renderer Process Utilities

The renderer process uses several utilities to abstract platform differences between Electron and web environments.

**Window.js - Platform-Agnostic Window Operations**

```mermaid
graph LR
    subgraph "Window.js Static Methods"
        SetTitle["setTitle(title)"]
        SetBounds["setBounds(x, y, w, h)"]
        SetBgColor["setWindowBackgroundColor(color)"]
        ShowMsg["showMessageBox(message, type)"]
        OpenURL["openExternalURL(url)"]
        GetArgs["getArguments()"]
        IsDev["isDev()"]
        ToggleMax["toggleMaximize()"]
    end
    
    subgraph "Electron Environment"
        Remote["@electron/remote"]
        RemoteWin["remote.getCurrentWindow()"]
        IPC["ipcRenderer"]
    end
    
    subgraph "Web Environment"
        DocTitle["document.title"]
        WinOpen["window.open()"]
        URLParams["URLSearchParams"]
    end
    
    SetTitle --> Remote
    SetTitle --> DocTitle
    SetBounds --> RemoteWin
    SetBgColor --> IPC
    SetBgColor --> DocTitle
    ShowMsg --> Remote
    ShowMsg --> DocTitle
    OpenURL --> Remote
    OpenURL --> WinOpen
    GetArgs --> Remote
    GetArgs --> URLParams
    ToggleMax --> IPC
```

**Key Window.js Methods:**

| Method | Electron Implementation | Web Fallback | Source |
|--------|------------------------|--------------|--------|
| `setTitle(title)` | `remote.getCurrentWindow().setTitle()` | `document.title = title` | [Window.js:79-95]() |
| `setWindowBackgroundColor(color)` | `ipcRenderer.invoke('titlebar-set-overlay-options')` | `document.body.style.backgroundColor` | [Window.js:97-130]() |
| `setBounds(x, y, w, h)` | `remote.getCurrentWindow().setBounds()` | Not available | [Window.js:132-156]() |
| `showMessageBox(message, type)` | `remote.dialog.showMessageBoxSync()` | `alert(message)` | [Window.js:251-266]() |
| `showConfirmDialog(message, type)` | `remote.dialog.showMessageBoxSync()` | `confirm(message)` | [Window.js:300-317]() |
| `openExternalURL(url)` | `electron.shell.openExternal(url)` | `window.open(url)` | [Window.js:354-370]() |
| `getArguments()` | `remote.getGlobal('args')` | Parse `URLSearchParams` | [Window.js:208-224]() |
| `isDev()` | `remote.require('electron-is-dev')` | `process.env.NODE_ENV` | [Window.js:385-401]() |
| `toggleMaximize()` | `ipcRenderer.invoke('window-maximize-toggle')` | Not available | [Window.js:410-414]() |

**OptionalRequire.js - Conditional Module Loading**

```javascript
// Implementation allows safe requiring of Electron modules
const optionalRequire = (module) => {
  try {
    return require(module);
  } catch (error) {
    return null;
  }
};

// Usage in Window.js
const electron = optionalRequire('electron');
const remote = optionalRequire('@electron/remote');

// Usage pattern allows cross-platform code
if (electron) {
  // Electron-specific code
} else {
  // Web-specific code
}
```

This pattern is used throughout the codebase to conditionally access Electron APIs, ensuring the same code runs in both desktop and web environments.

Sources: [newIDE/app/src/Utils/Window.js:1-415](), [newIDE/app/src/Utils/OptionalRequire.js]()

## Build and Distribution

The Electron application uses `electron-builder` for packaging and distribution across platforms.

**Build Pipeline**

```mermaid
graph TD
    subgraph "Build Scripts"
        BuildJS["scripts/build.js"]
        AppBuildJS["scripts/app-build.js"]
        AfterSignJS["scripts/electron-builder-after-sign.js"]
    end
    
    subgraph "app-build.js Process"
        CheckSize["checkLibGDjsSize()<br/>Verify libGD.js < 2 MiB"]
        ReactBuild["cd ../app && npm run build"]
        CopyWWW["cp -r ../app/build/* app/www/"]
    end
    
    subgraph "electron-builder"
        Config["electron-builder-config.js<br/>appId: com.gdevelop-app.ide"]
        Builder["electron-builder --config"]
        PlatformBuilds["Platform Packaging"]
    end
    
    subgraph "Platform Outputs"
        WinEXE["Windows: .exe installer<br/>NSIS with auto-updater"]
        MacDMG["macOS: .dmg<br/>+ notarization"]
        LinuxPkg["Linux: .AppImage, .deb, .rpm"]
    end
    
    BuildJS --> AppBuildJS
    AppBuildJS --> CheckSize
    CheckSize --> ReactBuild
    ReactBuild --> CopyWWW
    
    BuildJS --> Builder
    Builder --> Config
    Config --> PlatformBuilds
    
    PlatformBuilds --> WinEXE
    PlatformBuilds --> MacDMG
    PlatformBuilds --> LinuxPkg
    
    MacDMG --> AfterSignJS
    AfterSignJS --> Notarize["@electron/notarize<br/>Apple ID notarization"]
```

**Build Process Steps:**

1. **Pre-build Validation** ([app-build.js:13-45]()):
   - Checks `libGD.js` size is under 2 MiB (ensures production build, not debug)
   - Verifies `libGD.wasm` exists

2. **React App Build** ([app-build.js:48-54]()):
   - Runs `npm run build` in `newIDE/app/`
   - Generates optimized production bundle in `newIDE/app/build/`

3. **Copy to Electron** ([app-build.js:56-63]()):
   - Clears `electron-app/app/www/`
   - Copies React build to `app/www/` (loaded by main.js)

4. **Electron Packaging** ([build.js:18-34]()):
   - Invokes `electron-builder` with configuration
   - Supports platforms: `--mac`, `--win`, `--linux`
   - Uses configuration from `electron-builder-config.js`

5. **macOS Notarization** ([electron-builder-after-sign.js:6-58]()):
   - Triggered via `afterSign` hook in electron-builder
   - Uses `@electron/notarize` with Apple ID credentials from `.env`
   - Required for distribution outside Mac App Store

**Build Configuration**

The `electron-builder-config.js` specifies:
- **App ID**: `com.gdevelop-app.ide`
- **Product Name**: GDevelop 5
- **Windows**: NSIS installer with one-click installation
- **macOS**: DMG with code signing and notarization
- **Linux**: AppImage, deb, and rpm packages
- **Auto-updater**: Integrated via `electron-updater`

**Package.json Scripts**

| Script | Command | Purpose |
|--------|---------|---------|
| `app-build` | `node scripts/app-build.js` | Build React app and copy to Electron |
| `build` | `node scripts/build.js` | Full build including packaging |
| `start` | `electron app` | Run Electron app in development |

Sources: [newIDE/electron-app/scripts/build.js:1-35](), [newIDE/electron-app/scripts/app-build.js:1-65](), [newIDE/electron-app/scripts/electron-builder-after-sign.js:1-58](), [newIDE/electron-app/package.json:11-20]()

### Auto-Updates

The application uses `electron-updater` v4.2.0 for automatic updates.

**Auto-Update Flow**

```mermaid
sequenceDiagram
    participant User as "User/IDE"
    participant Renderer as "Renderer Process"
    participant IPC as "IPC"
    participant Main as "main.js"
    participant Updater as "autoUpdater"
    participant Server as "Update Server"
    
    User->>Renderer: "Check for updates"
    Renderer->>IPC: "ipcRenderer.send('updates-check')"
    IPC->>Main: "ipcMain.on('updates-check')"
    Main->>Updater: "autoUpdater.checkForUpdates()"
    Updater->>Server: "GET latest.yml"
    
    alt Update Available
        Server-->>Updater: "New version metadata"
        Updater-->>Main: "Event: 'update-available'"
        Main->>IPC: "send('update-status', { status: 'update-available' })"
        IPC-->>Renderer: "Update notification"
        
        opt Auto-download enabled
            Main->>Updater: "autoUpdater.autoDownload = true"
            Updater->>Server: "Download update"
            Updater-->>Main: "Event: 'download-progress'"
            Main->>IPC: "send('update-status', { percent, bytesPerSecond })"
            Updater-->>Main: "Event: 'update-downloaded'"
            Main->>IPC: "send('update-status', { status: 'update-downloaded' })"
            Note over Main: "Update installed on restart"
        end
    else No Update
        Server-->>Updater: "Already on latest"
        Updater-->>Main: "Event: 'update-not-available'"
        Main->>IPC: "send('update-status', { status: 'update-not-available' })"
    end
```

**Configuration** ([main.js:54-56]()):
```javascript
autoUpdater.logger = log; // electron-log
autoUpdater.logger.transports.file.level = 'info';
autoUpdater.autoDownload = false; // Manually controlled
```

**Update Modes:**

1. **Manual Check** (`updates-check`): Checks without auto-downloading
2. **Auto-download** (`updates-check-and-download`): Checks and downloads immediately

**Update Events** ([main.js:406-460]()):
- `checking-for-update`: Initial check started
- `update-available`: New version found
- `update-not-available`: Already on latest
- `download-progress`: Download progress with percentage
- `update-downloaded`: Ready to install on restart
- `error`: Update check/download failed

**Update Logs**: Stored in OS-specific locations via `electron-log`:
- Linux: `~/.config/GDevelop 5/log.log`
- macOS: `~/Library/Logs/GDevelop 5/log.log`
- Windows: `%USERPROFILE%\AppData\Roaming\GDevelop 5\log.log`

Sources: [newIDE/electron-app/app/main.js:50-56](), [newIDE/electron-app/app/main.js:392-460](), [newIDE/electron-app/app/package.json:21]()

## Platform-Specific Features

The Electron application includes platform-specific configurations and features for Windows, macOS, and Linux.

**Platform-Specific Window Configuration**

```mermaid
graph TB
    subgraph "Windows-Specific"
        WinTitle["titleBarStyle: 'hidden'<br/>titleBarOverlay: { color, symbolColor }"]
        WinBounds["setBounds() with scaleFactor<br/>display.scaleFactor adjustment"]
        WinAppId["app.setAppUserModelId('gdevelop.ide')"]
    end
    
    subgraph "macOS-Specific"
        MacTitle["titleBarStyle: 'hidden'<br/>trafficLightPosition: { x: 12, y: 12 }"]
        MacDock["app.dock.hide() in integrated mode"]
        MacNotarize["electron-builder-after-sign.js<br/>@electron/notarize"]
        MacEntitlements["entitlements.mac.inherit.plist<br/>JIT, unsigned memory"]
    end
    
    subgraph "Linux-Specific"
        LinuxPkg["electron-builder targets:<br/>AppImage, deb, rpm"]
        LinuxDesktop["Desktop integration via .desktop files"]
    end
    
    MainJS["main.js initialization"]
    WindowJS["Window.js utilities"]
    BuilderConfig["electron-builder-config.js"]
    
    MainJS --> WinTitle
    MainJS --> MacDock
    MainJS --> WinAppId
    WindowJS --> WinBounds
    BuilderConfig --> MacNotarize
    BuilderConfig --> MacEntitlements
    BuilderConfig --> LinuxPkg
```

### Windows

**Custom Title Bar** ([main.js:102-106]()):
```javascript
titleBarStyle: 'hidden',
titleBarOverlay: {
  color: '#000000',      // Background color
  symbolColor: '#ffffff', // Control buttons color
}
```

The title bar color is updated dynamically via IPC based on the current theme ([Window.js:103-111]()):
```javascript
ipcRenderer.invoke('titlebar-set-overlay-options', {
  color: newColor,
  symbolColor: isLightRgbColor(hexToRGBColor(newColor)) ? '#000000' : '#ffffff',
});
```

**Scale Factor Handling** ([Window.js:136-142]()): Windows requires DPI-aware bounds calculations:
```javascript
const rect = { x, y, width, height };
const display = remote.screen.getDisplayMatching(rect);
scaleFactor = display.scaleFactor;
browserWindow.setBounds({
  x: Math.round(x / scaleFactor),
  y: Math.round(y / scaleFactor),
  // ...
});
```

**App User Model ID** ([main.js:75-77]()): Required for proper notification display:
```javascript
if (process.platform === 'win32') {
  app.setAppUserModelId('gdevelop.ide');
}
```

### macOS

**Window Controls** ([main.js:102-107]()):
```javascript
titleBarStyle: 'hidden',
titleBarOverlay: { color: '#000000', symbolColor: '#ffffff' },
trafficLightPosition: { x: 12, y: 12 }, // Position of red/yellow/green buttons
```

**Dock Integration** ([main.js:90-92]()): Hides dock icon in integrated mode:
```javascript
if (isIntegrated && app.dock) {
  app.dock.hide();
}
```

**Notarization** ([electron-builder-after-sign.js:6-58]()): Required for distribution:
- Uses Apple ID credentials from `.env` file
- Submits app to Apple's notary service
- Staples notarization ticket to the app
- Environment variables: `APPLEID`, `APPLEIDPASS`, `APPLETEAMID`

**Entitlements** ([entitlements.mac.inherit.plist:1-15]()): Allows JIT compilation and unsigned executable memory for V8/WebAssembly:
```xml
<key>com.apple.security.cs.allow-jit</key>
<true/>
<key>com.apple.security.cs.allow-unsigned-executable-memory</key>
<true/>
```

### Linux

**Package Formats**: Configured in `electron-builder-config.js`:
- **AppImage**: Self-contained executable (no installation required)
- **deb**: Debian/Ubuntu package manager
- **rpm**: Red Hat/Fedora package manager

**Desktop Integration**: Includes `.desktop` files for application launcher integration, file associations, and MIME type handling.

Sources: [newIDE/electron-app/app/main.js:75-92](), [newIDE/electron-app/app/main.js:97-107](), [newIDE/app/src/Utils/Window.js:103-142](), [newIDE/electron-app/scripts/electron-builder-after-sign.js:6-58](), [newIDE/electron-app/build/entitlements.mac.inherit.plist:1-15]()

## Dependencies

The Electron application relies on several key dependencies:

| Dependency | Purpose |
|------------|---------|
| `@electron/remote` | Communication between main and renderer processes |
| `electron-updater` | Auto-update functionality |
| `electron-log` | Logging for desktop app |
| `electron-is-dev` | Environment detection |
| `chokidar` | File system watching |
| `discord-rich-presence` | Discord integration |
| `electron-builder` | Building and packaging |

Sources: [newIDE/electron-app/app/package.json:10-28](), [newIDE/electron-app/package.json:22-34]()

The Electron application serves as a robust native wrapper for the GDevelop IDE, providing access to system capabilities while maintaining compatibility with the web version through careful abstraction of platform-specific code.

---

