<!-- source: DeepWiki mcp.deepwiki.com · repo anywhere-labs/dsh-desktop · page 7 Updates & Desktop Terminal · fetched 2026-11-13 -->

# Updates & Desktop Terminal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.zh.md)
- [dsh-plugin-desktop/src/desktop-cli.ts](dsh-plugin-desktop/src/desktop-cli.ts)
- [dsh-plugin-desktop/src/desktop-terminal.ts](dsh-plugin-desktop/src/desktop-terminal.ts)
- [dsh-plugin-desktop/src/terminal.ts](dsh-plugin-desktop/src/terminal.ts)
- [dsh-plugin-desktop/src/update-download.ts](dsh-plugin-desktop/src/update-download.ts)
- [dsh-plugin-desktop/src/update-lifecycle.ts](dsh-plugin-desktop/src/update-lifecycle.ts)
- [dsh-plugin-desktop/src/updates.ts](dsh-plugin-desktop/src/updates.ts)
- [dsh-plugin-desktop/src/windows-volume-diagnostics.ts](dsh-plugin-desktop/src/windows-volume-diagnostics.ts)
- [dsh-plugin-desktop/tests/desktop-terminal.spec.ts](dsh-plugin-desktop/tests/desktop-terminal.spec.ts)
- [dsh-plugin-desktop/tests/terminal.spec.ts](dsh-plugin-desktop/tests/terminal.spec.ts)
- [dsh-plugin-desktop/tests/update-download.spec.ts](dsh-plugin-desktop/tests/update-download.spec.ts)
- [dsh-plugin-desktop/tests/updates.spec.ts](dsh-plugin-desktop/tests/updates.spec.ts)
- [dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts](dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts)

</details>



This page documents the two primary system-level features of the DSH Desktop environment: the automated update delivery pipeline and the integrated per-profile terminal environment.

## Update System

The update system is a generation-scoped subsystem managed by the `desktop-updates` Cordis plugin. It coordinates background polling, user notifications, artifact validation, and native installer handoff.

### Architecture & Lifecycle

Update operations are encapsulated within the `DesktopUpdateLifecycleOwner` class, which manages the transition between polling, confirmation, and downloading states.

**Update Lifecycle Flow**

```mermaid
graph TD
  subgraph "Host Generation (Cordis)"
    Plugin["desktop-updates plugin"] -- "apply()" --> Lifecycle["DesktopUpdateLifecycleOwner"]
  end

  subgraph "State & Scheduling"
    Lifecycle -- "loadState()" --> StateFile["state.json (v3)"]
    Lifecycle -- "setTimeout" --> PollTimer["Background Poll"]
  end

  subgraph "Version Discovery"
    PollTimer -- "checkForStableUpdate()" --> Remote["dshdesktop.cn API"]
    Tray["Tray: Check for Updates"] -- "runManualCheck()" --> Remote
  end

  subgraph "Handoff"
    Remote -- "update-available" --> Notify["Desktop Notification"]
    Notify -- "confirmDownload()" --> Dialog["Native Confirm Dialog"]
    Dialog -- "Yes" --> Downloader["downloadDesktopUpdate()"]
    Downloader -- "Atomic Write" --> DownloadsDir["Downloads Folder"]
    Downloader -- "spawn" --> Installer["Native Installer (NSIS/DMG)"]
  end
```

**Sources:**
- `dsh-plugin-desktop/src/updates.ts:41-51` (Plugin application)
- `dsh-plugin-desktop/src/update-lifecycle.ts:61-89` (Lifecycle owner initialization)
- `.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.md:52-66` (Lifecycle diagram)

### Implementation Details

*   **Version Check**: The system polls `https://www.dshdesktop.cn/api/downloads/[mac|windows]` to compare `currentVersion` against the latest stable release [dsh-plugin-desktop/src/update-download.ts:13-16]().
*   **State Persistence**: User notification history is stored in a private `state.json` (limited to 4KB) to prevent duplicate alerts for the same version [dsh-plugin-desktop/src/update-lifecycle.ts:19-52]().
*   **Artifact Validation**:
    *   **Windows**: Validates the presence of `MZ` and `PE` signatures in the downloaded `.exe` [dsh-plugin-desktop/src/update-download.ts:78-80]().
    *   **macOS**: Validates the `koly` trailer magic in the `.dmg` file [dsh-plugin-desktop/src/update-download.ts:76-77]().
*   **Atomic Downloads**: Installers are written to a `.partial` file and only renamed to the final destination after successful validation [dsh-plugin-desktop/src/update-download.ts:137-144]().
*   **Cleanup**: The system tracks `pending-installer.json` to allow the application to clean up artifacts after a successful upgrade [dsh-plugin-desktop/src/update-download.ts:96-98]().

**Sources:**
- `dsh-plugin-desktop/src/update-download.ts:104-156` (Download and validation logic)
- `dsh-plugin-desktop/src/update-lifecycle.ts:129-135` (Notification logic)

---

## Desktop Terminal

The Desktop Terminal feature provides an isolated shell environment pre-configured for a specific DSH profile. It shims `node`, `pnpm`, and `dsh` to ensure they execute within the Electron-based runtime context.

### Shim Generation & Environment

When a terminal is opened, the system creates a temporary `stateDir` containing platform-specific shims.

| Entity | Role |
| :--- | :--- |
| `dsh` Shim | Injects `--profile` and calls `dsh-terminal-bootstrap.js` via Electron [dsh-plugin-desktop/src/desktop-terminal.ts:121-123](). |
| `pnpm` Shim | Configures `npm_config_runtime=electron` and sets headers for native module compilation [dsh-plugin-desktop/src/desktop-terminal.ts:124-125](). |
| `node` Shim | Aliases the Electron executable with `ELECTRON_RUN_AS_NODE=1` [dsh-plugin-desktop/src/desktop-terminal.ts:126-127](). |
| `welcome` Script | An interactive script that prints the profile status and sets the shell `PATH` [dsh-plugin-desktop/src/desktop-terminal.ts:128-129](). |

**Terminal Bootstrap Mapping**

```mermaid
graph LR
  subgraph "Code Entities"
    Launch["openDesktopTerminal()"]
    Bootstrap["runDesktopDshCli()"]
    Recovery["DesktopInstallRecoveryStore"]
  end

  subgraph "System Concepts"
    Env["Process Environment"]
    Profile["Active Profile Context"]
    Shim["PATH Shims"]
  end

  Launch -- "generates" --> Shim
  Shim -- "sets" --> Env
  Env -- "consumed by" --> Bootstrap
  Bootstrap -- "wraps 'plugin add'" --> Recovery
  Recovery -- "ensures" --> Profile
```

**Sources:**
- `dsh-plugin-desktop/src/desktop-terminal.ts:118-133` (`DesktopTerminalLaunch` interface)
- `dsh-plugin-desktop/src/desktop-cli.ts:172-183` (`runDesktopDshCli` implementation)

### Execution Safety & Recovery

1.  **ELECTRON_RUN_AS_NODE**: The bootstrap script (`desktop-cli.ts`) explicitly clears this environment variable before invoking the `dsh` entry point to prevent Electron-specific behaviors from leaking into child processes [dsh-plugin-desktop/src/desktop-cli.ts:22-26]().
2.  **Install Recovery**: When running `dsh plugin add` within the terminal, the command is wrapped in a `DesktopInstallRecoveryStore` transaction. This ensures that if a plugin installation fails mid-way, the Desktop's startup recovery system can detect and roll back the changes [dsh-plugin-desktop/src/desktop-cli.ts:116-163]().
3.  **Profile Isolation**: Shims are stored in a directory named by a SHA-256 hash of the profile name, ensuring that multiple open terminals for different profiles do not conflict [dsh-plugin-desktop/src/desktop-terminal.ts:141-146]().

### Windows-Specific Launching

On Windows, the terminal attempts to locate `wt.exe` (Windows Terminal). If unavailable, it falls back to `powershell.exe` or `cmd.exe`. It uses a "Welcome Broker" script to ensure the environment variables are correctly inherited by the interactive shell session [dsh-plugin-desktop/src/desktop-terminal.ts:22-31]().

**Sources:**
- `dsh-plugin-desktop/src/desktop-terminal.ts:187-210` (Windows launcher logic)
- `dsh-plugin-desktop/tests/desktop-terminal.spec.ts:106-116` (Profile isolation tests)

---

