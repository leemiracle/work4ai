<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/open-computer-use · page 3 Platform Runtimes · fetched 2026-11-18 -->

# Platform Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [apps/OpenComputerUseLinux/main.go](apps/OpenComputerUseLinux/main.go)
- [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift](apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift)
- [apps/OpenComputerUseWindows/main.go](apps/OpenComputerUseWindows/main.go)
- [docs/releases/feature-release-notes.md](docs/releases/feature-release-notes.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift)

</details>



Open Computer Use provides a unified automation interface across macOS, Linux, and Windows. While the underlying implementation for each platform differs—ranging from native Swift on macOS to embedded script bridges on Linux and Windows—all three runtimes expose the same 9-tool surface to the MCP client and CLI [README.md:83-88]().

### Unified Tool Surface

Regardless of the platform, the following tools are available with consistent schemas and behaviors:
1.  `list_apps`
2.  `get_app_state`
3.  `click`
4.  `drag`
5.  `scroll`
6.  `type_text`
7.  `press_key`
8.  `set_value`
9.  `perform_secondary_action`

### Platform Abstraction Model

The system bridges high-level Natural Language intents to platform-specific Code Entities through a request/response model.

**Runtime Communication Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent (e.g. 'Click the Login button')"]
    end

    subgraph "MCP / CLI Layer"
        ToolCall["MCP Tool Call (tools/call)"]
        Dispatcher["ComputerUseToolDispatcher"]
    end

    subgraph "Code Entity Space (Platform Runtimes)"
        MacOS["macOS Runtime (Swift)"]
        Linux["Linux Runtime (Go + Python)"]
        Windows["Windows Runtime (Go + PowerShell)"]
    end

    UserIntent --> ToolCall
    ToolCall --> Dispatcher
    Dispatcher --> MacOS
    Dispatcher --> Linux
    Dispatcher --> Windows

    MacOS -.-> AXAPI["Accessibility API / ScreenCaptureKit"]
    Linux -.-> ATSPI["AT-SPI2 / runtime.py"]
    Windows -.-> UIA["UI Automation / runtime.ps1"]
```
**Sources:** [README.md:8-10](), [apps/OpenComputerUseLinux/main.go:24-25](), [apps/OpenComputerUseWindows/main.go:21-22]()

---

### macOS Runtime

The macOS runtime is the primary and most feature-complete implementation. It is built using Swift and the `OpenComputerUseKit` library. It leverages native Apple frameworks like `AppKit`, `Accessibility` (AXUIElement), and `ScreenCaptureKit` for high-performance screen recording and UI manipulation [README.md:61-71]().

*   **Technology:** Swift, AppKit, ScreenCaptureKit.
*   **Security:** Managed via TCC (Transparency, Consent, and Control) permissions for Accessibility and Screen Recording [README.md:22-26]().
*   **Special Features:** Adaptive image downsampling to fit MCP byte budgets [README.md:68-70](), and a visual software cursor overlay [docs/releases/feature-release-notes.md:31-31]().

For details, see [macOS Runtime](#3.1).

**Sources:** [README.md:61-71](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift:3-3]()

---

### Linux Runtime (Experimental)

The Linux runtime is an experimental implementation that uses a Go binary to orchestrate a Python-based bridge. The Go side handles the MCP/CLI interface, while `runtime.py` interacts with the desktop via the AT-SPI2 bus [apps/OpenComputerUseLinux/main.go:24-27]().

*   **Technology:** Go, Python, AT-SPI2.
*   **Mechanism:** The Go binary embeds `runtime.py` using `//go:embed` and executes it to perform actions [apps/OpenComputerUseLinux/main.go:24-25]().
*   **Environment:** Dynamically discovers `DBUS_SESSION_BUS_ADDRESS` and `DISPLAY` to operate within the user's graphical session [docs/releases/feature-release-notes.md:27-27]().

For details, see [Linux Runtime](#3.2).

**Sources:** [apps/OpenComputerUseLinux/main.go:1-27](), [docs/releases/feature-release-notes.md:27-28]()

---

### Windows Runtime (Experimental)

The Windows runtime follows a similar architecture to the Linux version, using a Go binary to wrap a PowerShell-based automation bridge. It targets the Windows UI Automation (UIA) framework [apps/OpenComputerUseWindows/main.go:21-24]().

*   **Technology:** Go, PowerShell, UI Automation.
*   **Mechanism:** The Go binary embeds `runtime.ps1` and invokes it to traverse the UI tree and send inputs [apps/OpenComputerUseWindows/main.go:21-22]().
*   **Fallback:** Uses Win32 window messages when UIA patterns are not supported by the target application [apps/OpenComputerUseWindows/main.go:24-24]().

For details, see [Windows Runtime](#3.3).

**Sources:** [apps/OpenComputerUseWindows/main.go:1-24](), [docs/releases/feature-release-notes.md:32-32]()

---

### Platform Comparison

| Feature | macOS | Linux | Windows |
| :--- | :--- | :--- | :--- |
| **Primary Language** | Swift [README.md:80-84]() | Go + Python [apps/OpenComputerUseLinux/main.go:24-25]() | Go + PowerShell [apps/OpenComputerUseWindows/main.go:21-22]() |
| **UI Framework** | Accessibility (AX) [README.md:8]() | AT-SPI2 [apps/OpenComputerUseLinux/main.go:27]() | UI Automation (UIA) [apps/OpenComputerUseWindows/main.go:24]() |
| **Screenshot** | ScreenCaptureKit [README.md:67]() | Native/X11 [apps/OpenComputerUseLinux/main.go:74]() | Native [apps/OpenComputerUseWindows/main.go:74]() |
| **Image Tuning** | Supported (Env Vars) [README.md:63]() | Native size only [README.md:74]() | Native size only [README.md:74]() |
| **Permissions** | TCC (AX/Screen) [README.md:22]() | Session Bus access [docs/releases/feature-release-notes.md:27]() | Standard User [README.md:22]() |

**Runtime Interaction Mapping**

```mermaid
classDiagram
    class ComputerUseService {
        <<Interface>>
        +list_apps()
        +get_app_state()
        +click()
        +type_text()
    }

    class MacOSRuntime {
        +SCScreenshotManager
        +AXUIElement
        +TreeRenderer
    }

    class LinuxRuntime {
        +main.go
        +runtime.py
        +AT-SPI2
    }

    class WindowsRuntime {
        +main.go
        +runtime.ps1
        +UIAutomation
    }

    ComputerUseService <|-- MacOSRuntime
    ComputerUseService <|-- LinuxRuntime
    ComputerUseService <|-- WindowsRuntime
```
**Sources:** [apps/OpenComputerUseLinux/main.go:170-208](), [apps/OpenComputerUseWindows/main.go:167-204](), [README.md:61-75]()

---

