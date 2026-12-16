<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/open-computer-use · page 9 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift](apps/OpenComputerUse/Sources/OpenComputerUse/PermissionOnboardingApp.swift)
- [apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift](apps/OpenComputerUseFixture/Sources/OpenComputerUseFixture/main.swift)
- [apps/OpenComputerUseLinux/main.go](apps/OpenComputerUseLinux/main.go)
- [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift](apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift)
- [apps/OpenComputerUseWindows/main.go](apps/OpenComputerUseWindows/main.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/IMAGE_CAPTURE.md](docs/IMAGE_CAPTURE.md)
- [docs/exec-plans/active/20260418-standalone-cursor-lab.md](docs/exec-plans/active/20260418-standalone-cursor-lab.md)
- [docs/histories/2026-04/20260418-1430-standalone-cursor-lab.md](docs/histories/2026-04/20260418-1430-standalone-cursor-lab.md)
- [docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md](docs/histories/2026-04/20260420-1828-fix-hardened-runtime-for-notarization.md)
- [docs/histories/2026-05/20260507-1825-polish-accessibility-formatting.md](docs/histories/2026-05/20260507-1825-polish-accessibility-formatting.md)
- [docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md](docs/histories/2026-05/20260507-2040-refresh-permission-onboarding.md)
- [docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md](docs/histories/2026-05/20260508-1022-align-feishu-state-wrappers.md)
- [docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md](docs/histories/2026-05/20260520-1641-fix-permission-onboarding-stale-panel.md)
- [docs/releases/feature-release-notes.md](docs/releases/feature-release-notes.md)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift)
- [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift](packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift)
- [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift](packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift)
- [scripts/build-cursor-motion-dmg.sh](scripts/build-cursor-motion-dmg.sh)
- [scripts/npm/build-packages.mjs](scripts/npm/build-packages.mjs)
- [scripts/run-tool-smoke-tests.sh](scripts/run-tool-smoke-tests.sh)

</details>



This glossary defines the core technical terms, domain concepts, and abbreviations used throughout the Open Computer Use codebase. It serves as a reference for onboarding engineers to understand the implementation of cross-platform GUI automation and the specific data structures used in the system.

## Core System Concepts

### App Agent Proxy
On macOS, the CLI tools (`mcp`, `call`, `snapshot`) do not perform automation directly. Instead, they act as a proxy that forwards requests to a running `.app` bundle via a Unix domain socket [docs/ARCHITECTURE.md:42-43](). This ensures that Accessibility and Screen Recording permissions are tied to the signed `.app` bundle rather than the terminal emulator [docs/ARCHITECTURE.md:49-51]().

### ComputerUseService
The central engine in `OpenComputerUseKit` that maps tool requests to platform-specific capabilities [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:63-65](). It handles coordinate transformations, click fallbacks, and input simulation [docs/ARCHITECTURE.md:63-65]().

### Element Index
A numeric identifier assigned to UI elements during a `get_app_state` call. It allows subsequent action tools (like `click` or `set_value`) to target specific elements without recalculating coordinates [docs/ARCHITECTURE.md:67-69](). Indices are derived from the order of elements in the rendered accessibility tree [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:8-10]().

### TCC (Transparency, Consent, and Control)
The macOS security framework governing permissions for Accessibility and Screen Recording. The system uses `PermissionDiagnostics` to check both persisted TCC records and runtime preflight status [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:71-86]().

## Technical Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AX** | Accessibility (specifically Apple's Accessibility API). | [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:40-41]() |
| **MCP** | Model Context Protocol. The JSON-RPC 2.0 based protocol used for agent communication. | [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:6-10]() |
| **SCK** | ScreenCaptureKit. The high-performance macOS framework used for screenshotting. | [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:50-51]() |
| **UIA** | UI Automation. The Windows framework used by the Windows runtime. | [apps/OpenComputerUseWindows/main.go:24-25]() |
| **AT-SPI** | Assistive Technology Service Provider Interface. The Linux accessibility framework. | [apps/OpenComputerUseLinux/main.go:27-28]() |

**Sources:** [docs/ARCHITECTURE.md:42-51](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:8-10](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/Permissions.swift:71-86]()

## Visual Cursor System

### Software Cursor Overlay
A transparent `NSPanel` (specifically `CursorPanel`) that renders a simulated cursor over the target application [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:186-194](). This provides visual feedback of agent actions without moving the user's actual physical mouse pointer [docs/ARCHITECTURE.md:70-72]().

### Heading-Driven Motion
A motion model that calculates cursor paths based on the current "heading" (orientation) of the cursor. It generates C-shaped or arched trajectories to mimic human-like movement [docs/ARCHITECTURE.md:70-72]().

### Visual Dynamics State
The internal state tracking the cursor's physical properties during movement, including velocity, rotation, and "fog" (motion blur/transparency) [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:195-196]().

### Cursor Motion to Code Mapping
The following diagram bridges the natural language description of cursor movement to the specific Swift entities responsible for the physics and rendering.

**Cursor Motion Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cursor Path"]
        B["Spring Physics"]
        C["Visual Effects"]
        D["Idle Movement"]
    end

    subgraph "Code Entity Space"
        A1["HeadingDrivenCursorMotionModel"]
        B1["CursorMotionProgressAnimator"]
        C1["SoftwareCursorGlyphRenderer"]
        D1["visualCursorIdleRotationAmplitude"]
    end

    A -- "defines" --> A1
    B -- "calculates" --> B1
    C -- "renders" --> C1
    D -- "configures" --> D1
```
**Sources:** [docs/ARCHITECTURE.md:70-73](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:75-77](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/SoftwareCursorOverlay.swift:195-200]()

## Data Structures & Flow

### ElementRecord
A data structure representing a single interactive node in the accessibility tree. It contains the element's index, its `AXUIElement` reference, its frame, and supported actions [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:7-15]().

### ImageCaptureConfig
A configuration struct that governs how screenshots are captured and downsampled. It includes settings for `maxPNGBytes`, `maxDimension`, and `minScale` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:66-70](). These can be tuned via environment variables like `OPEN_COMPUTER_USE_IMAGE_MAX_BYTES` [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/AccessibilitySnapshot.swift:52-54]().

### Tool Call Flow
The following diagram illustrates the data flow from a Natural Language intent to the execution of a tool within the code.

**Intent to Tool Execution Bridge**
```mermaid
sequenceDiagram
    participant Agent as "Agent Intent"
    participant MCP as "StdioMCPServer"
    participant Dispatcher as "ComputerUseToolDispatcher"
    participant Service as "ComputerUseService"
    participant Platform as "Platform Runtime (Swift/Go)"

    Agent->>MCP: "Click the 'Login' button"
    Note over MCP: JSON-RPC tools/call
    MCP->>Dispatcher: callTool(name: "click", args: {...})
    Dispatcher->>Service: performClick(app: "...", element_index: 5)
    Service->>Platform: AXUIElementPerformAction(kAXPressAction)
    Platform-->>Service: Success
    Service-->>Dispatcher: ToolCallResult
    Dispatcher-->>MCP: JSON Result
    MCP-->>Agent: "Click performed"
```
**Sources:** [apps/OpenComputerUseSmokeSuite/Sources/OpenComputerUseSmokeSuite/main.swift:52-56](), [packages/OpenComputerUseKit/Sources/OpenComputerUseKit/ComputerUseService.swift:63-65](), [apps/OpenComputerUseLinux/main.go:170-175](), [apps/OpenComputerUseWindows/main.go:167-172]()

## Platform Runtimes

*   **macOS Runtime**: Implemented in Swift using `AppKit` and `Accessibility` frameworks. It is the primary runtime [docs/ARCHITECTURE.md:7-8]().
*   **Linux Runtime**: Experimental Go binary that embeds a Python script (`runtime.py`) to interface with the `AT-SPI2` bus [apps/OpenComputerUseLinux/main.go:24-25]().
*   **Windows Runtime**: Experimental Go binary that embeds a PowerShell script (`runtime.ps1`) to interface with `UI Automation` [apps/OpenComputerUseWindows/main.go:21-22]().

**Sources:** [docs/ARCHITECTURE.md:13-16](), [apps/OpenComputerUseLinux/main.go:24-28](), [apps/OpenComputerUseWindows/main.go:21-25]()