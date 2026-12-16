<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 4 Desktop and Platform Support · fetched 2026-11-19 -->

# Desktop and Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/desktop-identity.js](lib/desktop-identity.js)
- [lib/desktop.js](lib/desktop.js)
- [lib/extract-asar.js](lib/extract-asar.js)
- [lib/reapply.js](lib/reapply.js)
- [lib/surface.js](lib/surface.js)
- [test/desktop-identity.test.mjs](test/desktop-identity.test.mjs)

</details>



## Purpose and Scope

The `dsh-purge-community` plugin operates across diverse runtime environments, supporting standard web server deployments as well as packaged desktop applications built on Electron. Managing a desktop host requires handling sealed ASAR archives (`app.asar`), bypassing OS-level file locks (particularly on Windows), detecting execution surfaces (`lib/surface.js`), and orchestrating host restarts after patches are applied.

This page provides a high-level overview of desktop and platform support architecture. For granular details, refer to the child pages:
- [Desktop Electron Management and ASAR Handling](#4.1)
- [Windows ASAR Handoff and Process Broker](#4.2)

---

## Surface Detection and Platform Architecture

The plugin dynamically detects whether it is running inside a web browser context, a desktop Electron container, or auxiliary surfaces using `detectSurface()` [lib/surface.js:77-83] and `isDesktopSurface()` [lib/surface.js:62-70]. Desktop hosts bundle application code inside Electron ASAR archives, requiring specialized filesystem virtualization via `hostFs` and `diskFs` (`original-fs`) [lib/extract-asar.js:15-32].

```mermaid
graph TD
    subgraph "Natural Language Space: Surface Detection"
        A["Detect Runtime Environment"] --> B["Check Forced Environment (DSH_SURFACE)"]
        A --> C["Inspect Executable & Resources Path"]
        C --> D["Verify Desktop Package Identity"]
    end

    subgraph "Code Entity Space: Surface & Identity"
        B --> E["detectSurface() [lib/surface.js:77-83]"]
        C --> F["isDesktopSurface() [lib/surface.js:62-70]"]
        D --> G["desktopIdentity() [lib/desktop-identity.js:83-100]"]
        G --> H["hasDesktopIdentity() [lib/desktop-identity.js:101-103]"]
    end
```
*Sources: [lib/surface.js:62-83](), [lib/desktop-identity.js:83-103]()*

---

## 4.1 Desktop Electron Management and ASAR Handling

Desktop application instances enclose their core logic within compiled Electron archive structures (`app.asar`). The plugin discovers desktop installation roots using `listDesktopInstallRoots()`, inspects archive sealing states via `isAsarSealedPath()`, and extracts or unseals archives to enable host patching. When official CLI commands or desktop shims are modified, companion repair logic updates command wrappers.

For comprehensive details on desktop application discovery, ASAR archive inspection, CLI shim repair, and restart orchestration, see [Desktop Electron Management and ASAR Handling](#4.1).

*Sources: [lib/desktop.js:1-63]()*, [lib/extract-asar.js:120-139]()

---

## 4.2 Windows ASAR Handoff and Process Broker

On Windows systems, running Electron applications lock `app.asar` files while active, preventing direct in-place modifications. To bypass Windows sharing violations and file locks, the plugin implements a dedicated handoff and process broker mechanism via `scheduleWindowsAsarHandoff()` and the `WINDOWS_ASAR_HANDOFF_PS1` PowerShell helper. This coordinates safe termination, file movement, verification, and host relaunch through distinct lifecycle phases.

For a deep dive into the Windows-specific ASAR replacement system, broker lifecycle phases, Win32 error handling, SHA-256 verification, and fallback recovery, see [Windows ASAR Handoff and Process Broker](#4.2).

*Sources: [lib/desktop.js:6](), [lib/windows-asar-handoff.js:1-50]() (referenced)*

---

## Platform-Specific Execution Flow

The following diagram illustrates how platform differences and ASAR sealing states dictate filesystem routing and patch application strategies across platforms:

```mermaid
graph TD
    subgraph "Natural Language Space: Execution Flow"
        S1["Initialize Purge Plugin"] --> S2["Query Host Surface & ASAR Status"]
        S2 -->|Web / Unsealed| S3["Use Standard node:fs"]
        S2 -->|Sealed Desktop (macOS/Linux)| S4["Rename ASAR Aside & Extract to Side"]
        S2 -->|Sealed Desktop (Windows)| S5["Trigger Windows ASAR Handoff Broker"]
    end

    subgraph "Code Entity Space: Platform Handlers"
        S3 --> E1["hostFs [lib/extract-asar.js:168-182]"]
        S4 --> E2["renameAsarAside() [lib/extract-asar.js:195-203]"]
        S5 --> E3["scheduleWindowsAsarHandoff() [lib/windows-asar-handoff.js:1-50]"]
    end
```
*Sources: [lib/extract-asar.js:133-203](), [lib/desktop.js:6]*

---

