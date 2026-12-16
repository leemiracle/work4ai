<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 9 Platform Abstraction Layer · fetched 2026-11-16 -->

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/platform/fallback.rs](src/platform/fallback.rs)
- [src/platform/linux.rs](src/platform/linux.rs)
- [src/platform/macos.rs](src/platform/macos.rs)
- [src/platform/mod.rs](src/platform/mod.rs)
- [src/platform/unix_common.rs](src/platform/unix_common.rs)
- [src/platform/windows.rs](src/platform/windows.rs)
- [src/selection.rs](src/selection.rs)
- [src/sound.rs](src/sound.rs)

</details>



The **Platform Abstraction Layer (PAL)** in herdr isolates core application logic from operating system-specific details. This separation ensures that features like process discovery, clipboard management, desktop notifications, input method editor (IME) toggling, and sound playback operate consistently across macOS, Linux, and Windows without scattering conditional compilation (`#[cfg]`) branches throughout product code.

The PAL is orchestrated primarily through `src/platform/mod.rs` [src/platform/mod.rs:1-5](), which delegates OS-specific implementations to specialized child modules (`macos.rs`, `linux.rs`, `windows.rs`, `unix_common.rs`, and `fallback.rs`) [src/platform/macos.rs:1-35](), [src/platform/linux.rs:1-35](), [src/platform/windows.rs:1-25]().

---

### Platform Capabilities and Dispatch

At runtime, herdr queries the platform abstraction layer to evaluate host capabilities. This allows the core application to enable or disable features gracefully based on what the underlying operating system supports, such as live handoff or direct terminal attach.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HostCaps["Host Capabilities"]
        UnixPlatform["Unix Runtime"]
        WinPlatform["Windows Runtime"]
    end

    subgraph "Code Entity Space"
        HostCaps --> ModRs["src/platform/mod.rs"]
        UnixPlatform --> UnixCommon["src/platform/unix_common.rs"]
        WinPlatform --> WindowsMod["src/platform/windows.rs"]
    end

    ModRs --> UnixCommon
    ModRs --> WindowsMod
```
Sources: [src/platform/mod.rs:1-45]()

For in-depth details on Unix vs. Windows architecture and process dispatch, refer to the respective child pages:
- For macOS and Linux specifics, see [macOS and Linux Platform Implementations](#9.1).
- For Windows ConPTY and Toolhelp APIs, see [Windows Platform and ConPTY](#9.2).

---

### Foreground Process Discovery

A core pillar of herdr's intelligence is foreground process detection inside terminal panes. This capability allows the server to track active commands, understand shell states, and coordinate agent integrations accurately.

The PAL unifies process discovery behind abstract types like `ForegroundJob` and `ForegroundProcess`, dispatching to native OS APIs under the hood [src/platform/mod.rs:139-153]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        JobDef["Foreground Job Definition"]
        ProcInfo["Process Information"]
        ScanFunc["Foreground Scanning Function"]
    end

    subgraph "Code Entity Space"
        JobDef --> FGJobStruct["ForegroundJob src/platform/mod.rs"]
        ProcInfo --> FGProcStruct["ForegroundProcess src/platform/mod.rs"]
        ScanFunc --> ForegroundJobFunc["foreground_job src/platform/linux.rs"]
    end

    ForegroundJobFunc -- "Linux Procfs" --> ProcFs["/proc traversal"]
    ForegroundJobFunc -- "macOS Sysctl" --> MacSys["proc_pidinfo syscall"]
    ForegroundJobFunc -- "Windows Toolhelp" --> WinTool["CreateToolhelp32Snapshot"]
```
Sources: [src/platform/mod.rs:139-153](), [src/platform/linux.rs:30-80](), [src/platform/windows.rs:3-178]()

- **Linux:** Crawls `/proc` iteratively using bounded work budgets to inspect task lists and child pids safely [src/platform/linux.rs:30-80]().
- **Windows:** Uses Toolhelp snapshots, WMI queries, and job objects [src/platform/windows.rs:3-178]().

For detailed implementation logic, see [macOS and Linux Platform Implementations](#9.1) and [Windows Platform and ConPTY](#9.2).

---

### Clipboard, Notifications, and IME

The PAL abstracts host interaction utilities such as system clipboards, desktop notifications, and Input Method Editors (IME):
- **Clipboards:** Integrates with native utilities like `pbcopy`/`pbpaste` on macOS, `wl-copy`/`xclip` on Linux, and Win32 APIs on Windows.
- **Notifications:** Manages desktop notification dispatch across platforms [src/platform/windows.rs:18-24]().
- **IME:** Toggles keyboard input source states (e.g., using Carbon TIS on macOS [src/platform/macos.rs:43-45]() and Win32 window messages on Windows).

For platform-specific implementations and sequence details, consult [macOS and Linux Platform Implementations](#9.1) and [Windows Platform and ConPTY](#9.2).

Sources: [src/platform/macos.rs:43-45](), [src/platform/windows.rs:16-24]()

---

### Sound Playback

Herdr embeds notification audio assets (`done.mp3` and `request.mp3`) directly into the binary (`src/sound.rs`) and invokes lightweight native media players to provide feedback for agent state transitions (e.g., when an agent completes a task or requests input) [src/sound.rs:1-38]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentEvent["Agent State Change"]
        SoundAsset["Embedded Audio Asset"]
        PlayerBackend["System Audio Player"]
    end

    subgraph "Code Entity Space"
        AgentEvent --> PlayFn["play function src/sound.rs"]
        SoundAsset --> SoundDone["SOUND_DONE done.mp3"]
        SoundAsset --> SoundReq["SOUND_REQUEST request.mp3"]
        PlayerBackend --> RunPlayer["run_player src/sound.rs"]
    end

    PlayFn --> RunPlayer
    RunPlayer -- "macOS" --> AfplayCmd["afplay"]
    RunPlayer -- "Windows" --> WinPlayer["PowerShell MediaPlayer"]
    RunPlayer -- "Linux" --> LinuxPlayer["run_linux_player"]
```
Sources: [src/sound.rs:1-200]()

Platform audio backends:
- **macOS:** Uses the `afplay` command-line utility [src/sound.rs:118-124]().
- **Windows:** Invokes `System.Windows.Media.MediaPlayer` through PowerShell [src/sound.rs:131-200]().
- **Linux:** Relies on available audio players like `paplay`, `aplay`, or `ffplay`.

---

### Platform Child Pages

For comprehensive, platform-specific technical details, refer to the dedicated child pages:
- **[macOS and Linux Platform Implementations](#9.1)** — Covers macOS Carbon TIS, `sysctl`, `pbcopy`, Linux `/proc` crawling, WSL detection, `wl-copy`/`xclip`, and sound playback bindings.
- **[Windows Platform and ConPTY](#9.2)** — Covers Toolhelp snapshots, job objects, WMI queries, IME toggling, Named Pipes, and ConPTY integration via `portable-pty`.

---

