<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 7 Browser Management · fetched 2026-11-17 -->

# Browser Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [cspell.json](cspell.json)
- [lib/launcher/browser.go](lib/launcher/browser.go)
- [lib/launcher/launcher.go](lib/launcher/launcher.go)
- [lib/launcher/launcher_test.go](lib/launcher/launcher_test.go)
- [lib/launcher/private_test.go](lib/launcher/private_test.go)
- [lib/launcher/url_parser.go](lib/launcher/url_parser.go)
- [lib/launcher/utils.go](lib/launcher/utils.go)

</details>



Browser Management in Rod encompasses the complete lifecycle of browser processes, from binary acquisition through process launch, connection establishment, and cleanup. This page provides an overview of the browser management system and how its components work together.

For detailed information on specific aspects:
- For binary downloads and process launching, see [Launching Browsers](#7.1)
- For configuration options and runtime settings, see [Browser Configuration](#7.2)
- For browser-level operations after connection, see [Browser Object](#3.1)

## Overview

Rod's browser management system separates concerns across three primary types:

| Type | Location | Purpose |
|------|----------|---------|
| `launcher.Browser` | [lib/launcher/browser.go]() | Downloads and validates browser binaries |
| `launcher.Launcher` | [lib/launcher/launcher.go]() | Configures and launches browser processes |
| `rod.Browser` | [browser.go]() | Controls connected browser via CDP |

This separation allows Rod to:
- Download browser binaries from multiple hosts with automatic fallback
- Launch browsers with extensive configuration options
- Reconnect to existing browser instances
- Support both local and remote browser automation

Sources: [lib/launcher/launcher.go:1-567](), [lib/launcher/browser.go:1-281](), [browser.go:1-544]()

## Browser Lifecycle

**Browser Lifecycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> BinaryCheck: "launcher.Browser.Get()"
    
    BinaryCheck --> BinaryValid: "Binary exists & valid"
    BinaryCheck --> Download: "Binary missing/invalid"
    
    Download --> RaceHosts: "Race HostGoogle, HostNPM, HostPlaywright"
    RaceHosts --> ValidateBinary: "Download complete"
    ValidateBinary --> BinaryValid: "Validation passed"
    
    BinaryValid --> ConfigureLauncher: "launcher.New()"
    ConfigureLauncher --> LaunchProcess: "Launcher.Launch()"
    
    LaunchProcess --> ParseURL: "exec.Command(bin, args...)"
    ParseURL --> URLExtracted: "URLParser extracts ws://host:port/..."
    URLExtracted --> Connect: "rod.Browser.Connect()"
    
    Connect --> CDPHandshake: "cdp.StartWithURL()"
    CDPHandshake --> InitEvents: "Browser.initEvents()"
    InitEvents --> EnableDiscovery: "TargetSetDiscoverTargets"
    EnableDiscovery --> BrowserReady: "Browser operational"
    
    BrowserReady --> InUse: "Create pages, interact"
    InUse --> InUse: "Automation operations"
    
    InUse --> Cleanup: "Browser.Close()"
    Cleanup --> KillProcess: "Launcher.Kill()"
    KillProcess --> RemoveData: "Launcher.Cleanup()"
    RemoveData --> [*]
    
    BinaryValid --> ReconnectAttempt: "Port already open"
    ReconnectAttempt --> Connect: "ResolveURL succeeds"
```

Sources: [lib/launcher/launcher.go:420-479](), [lib/launcher/browser.go:153-166](), [browser.go:148-175]()

## Key Components

**Browser Management Component Architecture**

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Binary Management"
        BrowserType["launcher.Browser"]
        BrowserGet["Browser.Get()"]
        BrowserDownload["Browser.Download()"]
        BrowserValidate["Browser.Validate()"]
        Hosts["Hosts: HostGoogle, HostNPM, HostPlaywright"]
        LockPort["LockPort: 2968"]
    end
    
    subgraph "Process Launch"
        LauncherType["launcher.Launcher"]
        LauncherNew["New() / NewUserMode() / NewAppMode()"]
        Flags["Flags map[Flag][]string"]
        FormatArgs["FormatArgs()"]
        Launch["Launch()"]
        URLParser["URLParser"]
        Kill["Kill()"]
        Cleanup["Cleanup()"]
    end
    
    subgraph "Browser Control"
        RodBrowser["rod.Browser"]
        ControlURL["ControlURL"]
        Client["CDPClient"]
        Connect["Connect()"]
        Page["Page()"]
        Close["Close()"]
    end
    
    subgraph "Process Execution"
        ExecCommand["exec.Command"]
        LeaklessLauncher["leakless.Launcher"]
        StdoutStderr["stdout/stderr pipes"]
    end
    
    User --> LauncherNew
    LauncherNew --> Flags
    Flags --> FormatArgs
    FormatArgs --> Launch
    
    Launch --> BrowserGet
    BrowserGet --> BrowserValidate
    BrowserValidate --> BrowserDownload
    BrowserDownload --> Hosts
    BrowserGet --> LockPort
    
    Launch --> ExecCommand
    Launch --> LeaklessLauncher
    ExecCommand --> StdoutStderr
    StdoutStderr --> URLParser
    URLParser --> RodBrowser
    
    User --> RodBrowser
    RodBrowser --> ControlURL
    ControlURL --> Connect
    Connect --> Client
    RodBrowser --> Page
    RodBrowser --> Close
    
    Close --> Kill
    Kill --> Cleanup
```

Sources: [lib/launcher/launcher.go:26-44](), [lib/launcher/browser.go:76-98](), [browser.go:32-63]()

### launcher.Browser

The `launcher.Browser` type manages browser binary acquisition and validation. It handles:

- **Binary Download**: Racing multiple hosts to find the fastest download source
- **Revision Management**: Supporting specific Chromium revision numbers
- **Path Resolution**: Computing platform-specific binary paths
- **Validation**: Verifying downloaded binaries are functional

Key methods:
- `Get()`: Smart helper that downloads if needed, validates, and returns path
- `Download()`: Races hosts using `fetchup` library to download from fastest source
- `Validate()`: Executes `--headless --dump-dom about:blank` to verify binary works
- `BinPath()`: Returns platform-specific path to executable

Default download hosts (in race order):
1. `HostGoogle`: `https://storage.googleapis.com/chromium-browser-snapshots`
2. `HostNPM`: `https://registry.npmmirror.com/-/binary/chromium-browser-snapshots`
3. `HostPlaywright`: `https://playwright.azureedge.net/builds/chromium`

Sources: [lib/launcher/browser.go:76-200](), [lib/launcher/browser.go:36-66]()

### launcher.Launcher

The `launcher.Launcher` type configures and launches browser processes. It provides:

- **Flag Management**: Fluent API for setting Chrome command-line flags
- **Preset Modes**: `New()`, `NewUserMode()`, `NewAppMode()` for common configurations
- **Process Control**: Launching, monitoring, and killing browser processes
- **URL Extraction**: Parsing WebSocket debug URL from browser output

Key methods:
- `Set()`, `Get()`, `Has()`, `Delete()`, `Append()`: Flag manipulation
- `Headless()`, `NoSandbox()`, `Proxy()`, `UserDataDir()`: Common configurations
- `Launch()`: Starts browser process and returns WebSocket URL
- `Kill()`: Terminates browser process
- `Cleanup()`: Waits for exit and removes user data directory

Default flags include:
- `--headless`: Enabled by default (unless `defaults.Show = true`)
- `--remote-debugging-port=0`: Random port by default
- `--user-data-dir`: Temp directory (auto-generated)
- Performance flags: Disables background networking, IPC flooding protection, etc.
- `--leakless`: Enabled by default for process cleanup

Sources: [lib/launcher/launcher.go:26-122](), [lib/launcher/launcher.go:167-366](), [lib/launcher/launcher.go:420-479]()

### rod.Browser

The `rod.Browser` type represents a connected browser instance and provides:

- **Connection Management**: Establishing and maintaining CDP WebSocket connection
- **Page Creation**: Creating new tabs/windows
- **Browser-Wide Operations**: Cookies, downloads, incognito contexts
- **Event Handling**: Subscribing to browser-level CDP events

Connection methods:
- `ControlURL()`: Sets WebSocket URL for existing browser
- `Client()`: Sets custom CDP client
- `Connect()`: Establishes connection (auto-launches if no URL/client set)
- `Close()`: Closes browser or browser context

Sources: [browser.go:32-183]()

## Configuration Presets

Rod provides three launcher presets for common scenarios:

**Launcher Preset Comparison**

| Preset | Function | Use Case | Key Flags |
|--------|----------|----------|-----------|
| Default | `launcher.New()` | Automated testing, scraping | `--headless`, `--leakless`, random port, temp user-data-dir |
| User Mode | `launcher.NewUserMode()` | Personal browser automation | Uses system Chrome, port 37712, no user-data-dir changes |
| App Mode | `launcher.NewAppMode(url)` | Standalone app experience | `--app=<url>`, no automation markers, visible UI |

Sources: [lib/launcher/launcher.go:46-156]()

## Connection Strategies

Rod supports multiple strategies for connecting to browsers:

### Strategy 1: Auto-Launch

Most common for automation:

```
rod.New().MustConnect()
```

This internally:
1. Calls `launcher.New().Launch()` if no URL set
2. Downloads browser via `launcher.Browser.Get()` if needed
3. Launches process with default flags
4. Extracts WebSocket URL from stdout
5. Connects via `cdp.StartWithURL()`

Sources: [browser.go:148-175]()

### Strategy 2: Control URL

Connect to existing browser:

```
rod.New().ControlURL("ws://127.0.0.1:9222/devtools/browser/...").MustConnect()
```

This skips the launcher entirely and connects directly. Useful for:
- Remote browsers
- Manually launched browsers
- Browser services (e.g., docker containers)

Sources: [browser.go:97-101]()

### Strategy 3: Custom Client

For advanced scenarios:

```
rod.New().Client(customCDPClient).MustConnect()
```

Allows full control over the CDP communication layer.

Sources: [browser.go:127-131]()

### Strategy 4: Port Reconnection

When using fixed port with leakless disabled:

```
launcher.New().Leakless(false).RemoteDebuggingPort(9222).MustLaunch()
```

If port 9222 is already open, `ResolveURL()` attempts to reconnect instead of launching.

Sources: [lib/launcher/launcher.go:443-447](), [lib/launcher/url_parser.go:98-139]()

## URL Extraction

The `URLParser` extracts the WebSocket debug URL from browser stdout using regex:

**URLParser Extraction Flow**

```mermaid
sequenceDiagram
    participant Launcher
    participant Process as "Browser Process"
    participant URLParser
    participant StdoutPipe as "cmd.Stdout"
    
    Launcher->>Process: "exec.Command(bin, args...)"
    Launcher->>URLParser: "Create URLParser"
    Launcher->>StdoutPipe: "cmd.Stdout = URLParser"
    
    Process->>StdoutPipe: "Write: DevTools listening on ws://127.0.0.1:9222/devtools/browser/abc123"
    StdoutPipe->>URLParser: "Write([]byte)"
    
    URLParser->>URLParser: "Buffer += string"
    URLParser->>URLParser: "regWS.FindString(Buffer)"
    URLParser->>URLParser: "Match: ws://127.0.0.1:9222/"
    
    URLParser->>URLParser: "url.Parse(match)"
    URLParser->>Launcher: "Send on URL channel: http://127.0.0.1:9222"
    
    Launcher->>Launcher: "ResolveURL(received URL)"
    Launcher->>Launcher: "HTTP GET /json/version"
    Launcher->>Launcher: "Extract webSocketDebuggerUrl"
    Launcher-->>Launcher: "Return: ws://127.0.0.1:9222/devtools/browser/abc123"
```

The regex pattern is `ws://.+/` which matches WebSocket URLs in browser output.

Sources: [lib/launcher/url_parser.go:19-84](), [lib/launcher/launcher.go:506-516]()

## Process Management

### Leakless Mode

By default, Rod uses the `leakless` library to ensure browser processes are killed when the parent Go process exits:

```
launcher.New().Leakless(true) // default
```

Leakless wraps the browser process and monitors the parent. If the parent dies unexpectedly, the browser is forcefully terminated. This prevents orphaned browser processes during crashes or SIGKILL.

On platforms without leakless support, Rod falls back to standard `exec.Command`.

Sources: [lib/launcher/launcher.go:434-461]()

### Process Termination

The `Kill()` method terminates browser processes:

1. Sleeps 1 second to allow child processes to initialize
2. Calls `killGroup(PID)` to kill process group (platform-specific)
3. Calls `p.Kill()` on the process handle

The `Cleanup()` method additionally:
1. Waits for the `exit` channel (process exit)
2. Removes the user data directory

Sources: [lib/launcher/launcher.go:543-566]()

### User Data Directory

The user data directory stores browser state (cookies, cache, preferences):

- **Default**: `os.TempDir()/rod/user-data/<random>` - cleaned by OS after reboot
- **Custom**: Set via `UserDataDir(path)` for session persistence
- **Empty**: Uses OS home directory (system default)

Preferences can be set via:
```
Launcher.Preferences(`{"plugins":{"always_open_pdf_externally": true}}`)
```

Or the convenience method:
```
Launcher.AlwaysOpenPDFExternally()
```

Sources: [lib/launcher/launcher.go:23-24](), [lib/launcher/launcher.go:257-268](), [lib/launcher/launcher.go:304-326]()

## Browser Binary Management

### Revision System

Rod tracks Chromium via revision numbers:

- `RevisionDefault`: Current tested/recommended revision
- `RevisionPlaywright`: Special revision for ARM64 Linux

Custom revisions can be specified:
```
launcher.New().Revision(123456)
```

Sources: [lib/launcher/browser.go:84-85](), [lib/launcher/launcher.go:218-222]()

### Download Location

Binaries download to:
- **Unix**: `$HOME/.cache/rod/browser/chromium-<revision>/`
- **Windows**: `%APPDATA%\rod\browser\chromium-<revision>\`

The `BinPath()` method returns the platform-specific executable path:
- **macOS**: `Chromium.app/Contents/MacOS/Chromium`
- **Linux**: `chrome`
- **Windows**: `chrome.exe`

Sources: [lib/launcher/browser.go:69-126]()

### Binary Lookup

The `LookPath()` function searches common locations for installed browsers:

**macOS**:
- `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`
- `/Applications/Chromium.app/Contents/MacOS/Chromium`
- `/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge`

**Linux**:
- `/usr/bin/google-chrome`
- `/usr/bin/chromium`
- `/snap/bin/chromium`
- `/data/data/com.termux/files/usr/bin/chromium-browser` (Termux)

**Windows**:
- `%ProgramFiles%\Google\Chrome\Application\chrome.exe`
- `%LocalAppData%\Google\Chrome\Application\chrome.exe`

Sources: [lib/launcher/browser.go:202-251]()

## Command Line Arguments

The launcher manages Chrome command-line flags through a map structure:

```
Launcher.Flags map[flags.Flag][]string
```

**Key Flag Methods**

| Method | Purpose | Example |
|--------|---------|---------|
| `Set(name, values...)` | Set flag with values | `Set("proxy-server", "host:port")` |
| `Get(name)` | Get first value | `Get("remote-debugging-port")` |
| `Has(name)` | Check existence | `Has("headless")` |
| `Delete(name)` | Remove flag | `Delete("headless")` |
| `Append(name, values...)` | Add values | `Append("disable-features", "TranslateUI")` |

The `FormatArgs()` method converts the flags map to CLI arguments:
- Boolean flags: `--headless`
- Value flags: `--proxy-server=host:port`
- Multi-value flags: `--disable-features=feature1,feature2`

Special handling:
- `flags.UserDataDir`: Converted to absolute path (Chrome bug workaround)
- Flags starting with `rod-`: Excluded from CLI args (internal use)
- `flags.Arguments`: Appended as-is without `--` prefix

Sources: [lib/launcher/launcher.go:167-397]()

## Error Handling

Common error scenarios:

| Error | Cause | Solution |
|-------|-------|----------|
| `ErrAlreadyLaunched` | `Launch()` called twice | Create new Launcher instance |
| Binary not found | No browser installed | Auto-downloads via `Browser.Get()` |
| Port in use | Previous browser still running | Use `Leakless(true)` or different port |
| Missing shared libraries | Linux dependency issue | Install dependencies (treated as valid by validator) |
| Invalid debug URL | Browser crashed during startup | Check browser logs via `Logger()` |

The `URLParser.Err()` method provides detailed error context from browser stdout/stderr.

Sources: [lib/launcher/url_parser.go:72-84](), [lib/launcher/browser.go:177-200]()

## Environment Variables

Rod respects several environment variables for quick configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `rod` | Control URL | Empty (auto-launch) |
| `show` | Show browser UI | `false` (headless) |
| `devtools` | Auto-open devtools | `false` |
| `slow` | Slow motion delay | `0` |
| `monitor` | Monitor server URL | Empty |
| `trace` | Visual tracing | `false` |
| `proxy` | Proxy server | Empty |

These are accessed via the `defaults` package and can be overridden programmatically.

Sources: [browser.go:69-82]()

## Integration Example

**Complete Browser Management Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Launcher as "launcher.Launcher"
    participant BrowserMgr as "launcher.Browser"
    participant Process as "Browser Process"
    participant RodBrowser as "rod.Browser"
    participant CDP as "CDP Client"
    
    App->>RodBrowser: "rod.New().MustConnect()"
    RodBrowser->>Launcher: "launcher.New().Launch()"
    
    Launcher->>BrowserMgr: "Browser.Get()"
    BrowserMgr->>BrowserMgr: "Validate() fails"
    BrowserMgr->>BrowserMgr: "Download() from HostGoogle"
    BrowserMgr-->>Launcher: "Return: /path/to/chrome"
    
    Launcher->>Launcher: "FormatArgs()"
    Launcher->>Process: "exec.Command(bin, args)"
    Process->>Process: "Start browser"
    
    Process-->>Launcher: "stdout: DevTools listening on ws://..."
    Launcher->>Launcher: "URLParser extracts URL"
    Launcher->>Launcher: "ResolveURL(port) -> full URL"
    Launcher-->>RodBrowser: "Return: ws://127.0.0.1:9222/devtools/browser/xyz"
    
    RodBrowser->>CDP: "cdp.StartWithURL(url)"
    CDP->>CDP: "WebSocket handshake"
    CDP-->>RodBrowser: "Connected"
    
    RodBrowser->>RodBrowser: "initEvents()"
    RodBrowser->>CDP: "TargetSetDiscoverTargets"
    CDP-->>RodBrowser: "Discovery enabled"
    
    RodBrowser-->>App: "Browser ready"
    
    App->>RodBrowser: "Do automation..."
    
    App->>RodBrowser: "Close()"
    RodBrowser->>CDP: "BrowserClose"
    CDP->>Process: "Shutdown signal"
    Process->>Process: "Exit"
    
    RodBrowser->>Launcher: "Kill()"
    Launcher->>Process: "SIGKILL (if needed)"
    Launcher->>Launcher: "Cleanup() removes user-data-dir"
```

Sources: [browser.go:148-175](), [lib/launcher/launcher.go:420-479]()

---

