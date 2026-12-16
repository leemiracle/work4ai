<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · page 6 Desktop Application · fetched 2026-11-13 -->

# 6. Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.md](.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.md)
- [.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.zh.md](.agents/notes/implemented/bug-fix/2026-09-11-desktop-second-instance-destroy-and-maid-atelier-top-trim.zh.md)
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.i18n.yaml](.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md](.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md)
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.zh.md](.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.zh.md)
- [desktop/README.i18n.yaml](desktop/README.i18n.yaml)
- [desktop/README.md](desktop/README.md)
- [desktop/README.zh.md](desktop/README.zh.md)
- [desktop/src/attention-observer.js](desktop/src/attention-observer.js)
- [desktop/src/main.cjs](desktop/src/main.cjs)
- [desktop/src/preload.cjs](desktop/src/preload.cjs)
- [desktop/src/runtime.cjs](desktop/src/runtime.cjs)
- [desktop/tests/attention.test.mjs](desktop/tests/attention.test.mjs)
- [desktop/tests/runtime.test.mjs](desktop/tests/runtime.test.mjs)

</details>



This section presents a high-level overview of the DeepSeek Harness (DSH) Desktop Application, an Electron-based desktop wrapper that bundles the DSH host and the web profile into a cohesive installable app for macOS and Windows. It leverages a dedicated internal Node.js runtime, integrated presets, and native desktop integrations to provide a seamless, zero-dependency desktop experience that runs independently but side-by-side with the user's existing `dsh web` CLI instances.

---

## 6.1 Purpose and Scope

The Desktop Application (`desktop/` folder) exists to:

- Create a native Electron shell that runs the DSH Web GUI as a desktop app.
- Bundle:
  - Its own Node.js runtime (with npm and pnpm),
  - The DSH host binary,
  - A preinstalled, bundled web profile that includes the full `dsh-web` plugin collection and official web bundles.
- Manage its own instance of the DSH host on a dedicated loopback port exclusive from the plain CLI defaults, to avoid interference.
- Seed the user's DSH profiles from a built-in, version-validated bundled profile,
- Enforce a single-instance window per machine,
- Provide a secure and sandboxed browser window environment with strict local loopback-only navigation,
- Offer background attention reminders via native UI capabilities, which the web GUI alone cannot provide,
- Enable in-app plugin management via the bundled pnpm runtime.

These features allow the app to launch and run out of the box without requiring Node, npm, or any separate `dsh` CLI setups on the user machine, while sharing the user's existing DSH data directory (`~/.dsh`) safely. The Desktop Application lives alongside any user-launched `dsh web` processes, each with separate hosts, ports, and GUI sessions.

---

## 6.2 Core Architectural Components

The Desktop Application primarily consists of:

- **Electron Main Process (`main.cjs`):**  
  Owns lifecycle management of the spawned DSH host process, the Electron browser window, IPC communication channels, and system integrations such as filesystem access, shell operations, and window management.  
  It starts by seeding the local `~/.dsh/profiles/web` if missing, with the bundled profile seed, then spawns the host on a dedicated loopback port (never the default CLI 3080/3081). It waits for the host to print a tokenized GUI URL and then loads this URL into the secure renderer window. On quitting, it requests graceful host shutdown.  
  It also implements background attention reminder policy, reacting to signals from the renderer to flash the taskbar or play system sounds under controlled cooldowns.  
  (See [desktop/src/main.cjs:1-198]())

- **Runtime Helpers (`runtime.cjs`):**  
  Pure helper functions without direct Electron dependencies for managing host runtime paths, environment variable setup, DSH home resolution, profile seeding actions, port scanning, and token parsing. These simplify testing and ensure correct environment isolation for the embedded host process.  
  (See [desktop/src/runtime.cjs:1-158]())

- **Preload Script (`preload.cjs`):**  
  Exposes a minimal secure IPC bridge to the web GUI renderer, limited to an attention notification API and status/error event handlers. There is no Node integration or direct host access here; the GUI communicates to the host purely over HTTP loopback, with the preload serving as the channel for attention signals (such as approval requests or conversation turn completions) from the GUI DOM observer to the main process.  
  (See [desktop/src/preload.cjs:1-27]())

- **Attention Observer (`attention-observer.js`):**  
  Injected pure browser script that runs inside the GUI page after each load. It uses a mutation observer on the DOM to detect significant conversation events via specific data-attributes (hooks) and reports these attention signals (`approval`, `completed`, `interrupted`) to the preload bridge.  
  This feature addresses issue #1498, enabling native taskbar flashes and system sounds when the user’s attention is required, something not possible in a pure web environment.  
  (See [desktop/src/attention-observer.js:1-143]())

---

## 6.3 Desktop Application Lifecycle Overview

Below is a simplified diagram illustrating the main runtime flow and the relationship between the shell components, the bundled host, and the web GUI profile:

```mermaid
flowchart TB
  App[Electron Desktop App (main.cjs)]
  Seed[Profile Seed (resources/runtime/profile-web)]
  Host[DSH Host Process (spawned Node.js host)]
  Loopback[Dedicated Loopback Port 3082-3181]
  GUI[Electron BrowserWindow (web GUI loaded from loopback URL)]
  Preload[Preload Bridge (preload.cjs)]
  Observer[Attention Observer (attention-observer.js)]
  HostLog[Host Log Stream]

  App --> Seed
  App --> Host
  Host -. exposes GUI URL .-> Loopback
  Loopback --> GUI
  GUI --> Preload
  GUI --> Observer
  Observer --> Preload
  Preload --> App
  Host -. logs stdout/stderr .-> HostLog
  App -->|Graceful shutdown| Host
```

- The Electron main process seeds the profile directory if missing, spawns the host process using the bundled runtime on a dedicated port, and waits for the host to announce the local GUI URL with a per-process token.
- The BrowserWindow loads the GUI from this loopback URL with strict navigation restrictions.
- The Attention Observer runs inside the GUI context, watching the DOM for interaction signals and reporting them back to the main process via the preload bridge.
- The main process manages window focus, background attention flashing, and host lifecycle events.
- Host logs are captured and exposed for error reporting and diagnostics.

Sources: [desktop/src/main.cjs:1-198](), [desktop/src/runtime.cjs:1-158](), [desktop/src/preload.cjs:1-27](), [desktop/src/attention-observer.js:1-143]()

---

## 6.4 Port Management and Isolation

The Desktop Application carefully manages loopback ports to avoid conflicting with the plain `dsh web` CLI. The key port design is:

- **Reserved CLI Ports:** `3080` and `3081` belong to the plain `dsh web` CLI instances and are never used by the Desktop app.
- **Desktop Port Range:** `3082` to `3181` is dedicated for the desktop host process, ensuring stable port assignment across launches.
- **Fallback:** If the preferred range is exhausted, the app falls back to an OS-assigned ephemeral port.

This isolation guarantees the Desktop Application and the user's CLI instances can run simultaneously without interfering.

```mermaid
graph LR
  CLI["dsh web CLI"] --> Ports3080_3081["Ports 3080-3081 (Reserved)"]
  DesktopApp["Desktop App Host"] --> PortsDesktop["Ports 3082-3181 (Dedicated for desktop)"]
  DesktopApp --> PortFallback["Fallback: OS-assigned ephemeral port"]
```

Port reservation and scanning logic are implemented in runtime helpers.

Sources: [desktop/src/runtime.cjs:10-23](), [desktop/tests/runtime.test.mjs:11-25]()

---

## 6.5 Profile Seeding and Version Management

At startup, the Desktop Application seeds the user's DSH profile directory (~/.dsh/profiles/web) from the bundled profile-web seed if the profile is missing or outdated.

- The seed marker file `.dsh-desktop-seed.json` records the bundled runtime version stamp to detect updates.
- Profiles without this marker are considered user-managed and left untouched.
- On reseeding, the user’s `cordis.patch.yml` layer is preserved, so customizations survive upgrades.

This ensures the desktop app runs a consistent baseline of plugins and web bundles while respecting user modifications.

Sources: [desktop/src/runtime.cjs:25-26, 86-120](), [desktop/tests/runtime.test.mjs:85-119]()

---

## 6.6 Security and Sandboxing Model

The desktop wrapper enforces a strict security model with the following guarantees:

- The DSH host only binds to `127.0.0.1` localhost; requests to bind publicly (`0.0.0.0`) are rejected by the host.
- The Electron BrowserWindow has **no Node integration**, runs with **context isolation** and **sandboxing enabled**.
- Renderer navigation is restricted strictly to the localhost GUI URL and local splash/error pages.
- External links open in the user’s default system browser instead of inside the app window.
- The preload IPC bridge is minimal and only exposes a narrow attention signaling channel and error/status reporting.
- The bundled Node.js distributions and downloaded payloads are integrity-verified at build time.
- The application only writes into its resolved `$DSH_HOME`, Electron logs, and its own installation directory, avoiding rogue writes.

This is designed to minimize attack surface and safeguard user data.

Sources: [desktop/README.md:69-75](), [desktop/src/main.cjs:180-190]()

---

## 6.7 Background Attention Reminders

A unique feature of the desktop app is the **background attention reminder system** that notifies the user when:

- A run requires approval,
- A conversation turn ends,
- A turn ends with an error or interruption.

### How it works:

- The **Attention Observer** (`attention-observer.js`) is injected into the GUI page after each load and watches the DOM for semantic data attributes indicating run or turn statuses.
- It reports `approval`, `completed`, or `interrupted` signals via the preload bridge.
- The main process validates the signals and, if the window is unfocused, flashes the taskbar and/or plays a system beep sound according to user-configurable policies (`desktop-attention.json`).
- A 4-second cooldown coalesces bursts of signals, and focused windows suppress alerts.
- This work-around exists because browser-based GUIs cannot flash taskbar icons or play system sounds directly.

```mermaid
sequenceDiagram
  GUI->>Observer: DOM mutation detected (run waiting, turn ended)
  Observer->>Preload: notify('approval' | 'completed' | 'interrupted')
  Preload->>MainProcess: ipcRenderer.send('desktop:attention', { kind })
  MainProcess->>MainProcess: validate signal & enforce cooldown
  alt Window unfocused
    MainProcess->>Taskbar: flashFrame (taskbar)
    MainProcess->>System: play beep
  else Window focused
    Note right of MainProcess: Do nothing
  end
```

The signals and observer logic are designed with robustness and non-intrusiveness in mind, avoiding false positives due to reloads or session switches.

Sources: [desktop/src/attention-observer.js:1-143](), [desktop/src/preload.cjs:6-26](), [desktop/src/main.cjs:53-77](), [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md]()

---

## 6.8 Single-Instance Behavior and Window Management

The app is single-instance per machine:

- On second launches by the user, the existing window is restored and focused, rather than starting a new instance.
- Programmatic launches (CLI helpers, background retries) do not steal focus or raise the window to avoid annoying focus-stealing loops.
- When the main window closes, the app initiates a graceful shutdown of the host process.
- The host is stopped gracefully with a SIGTERM (or `taskkill /T` on Windows) and forcibly killed after 5 seconds if necessary.

This behavior guarantees smooth user experience without multiple window clutter or orphaned host processes.

Sources: [desktop/src/runtime.cjs:34-60](), [desktop/src/main.cjs:37-92]()

---

## 6.9 In-App Plugin Management Support

The Desktop Application supports managing DSH plugins from inside itself by:

- Forwarding plugin commands (`dsh plugin add/remove`) to the bundled pnpm (version 11.24.0 installed alongside the bundled npm) within the packaged Node.js runtime.
- Users do not need to install Node or pnpm separately to manage plugins.
- This tightly integrated runtime environment maintains consistency with the repository toolchain.

This promotes ease of use and seamless workflows by shipping a fully-contained environment.

Sources: [desktop/README.md:13]()

---

## 6.10 Links to Child Pages

For more detailed technical information on the Desktop Application's implementation, please refer to the following child pages:

- **[Electron Main, Runtime & Preload](#6.1)**  
  Detailed exploration of `main.cjs` including window and second-instance handling, spawning and monitoring the host process in `runtime.cjs`, and the preload bridge plus attention observer mechanics.

- **[Desktop Build & Packaging](#6.2)**  
  Build system details covering `build-runtime.mjs`, fetching the Node runtime binaries, post-pack steps, `electron-builder` configuration, the bundled profile-web workspace, and release workflows.

---

# Summary Table

| Aspect                        | Description                                                                                      | Code References                                                                              |
|-------------------------------|--------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| Electron Shell                | Runs DSH Web GUI in sandboxed BrowserWindow with no Node.js integration                       | `desktop/src/main.cjs`, `desktop/src/preload.cjs`                                           |
| Bundled Host Process          | Spawns embedded host on dedicated loopback port, manages lifecycle                           | `desktop/src/main.cjs`                                                                       |
| Profile Seeding & Updates     | Seeds bundled profile to user `~/.dsh`, preserves user overrides                              | `desktop/src/runtime.cjs`                                                                    |
| Port Isolation                | Avoids CLI ports 3080/3081, prefers 3082-3181, falls back to OS ephemeral ports                 | `desktop/src/runtime.cjs`, `desktop/tests/runtime.test.mjs`                                  |
| Background Attention Reminders| Injects DOM observer to emit signals; main flashes taskbar & plays sounds respecting cooldown   | `desktop/src/attention-observer.js`, `desktop/src/preload.cjs`, `desktop/src/main.cjs`      |
| Single-Instance Management    | Focus existing window on second launch; graceful host shutdown on quit                         | `desktop/src/runtime.cjs`, `desktop/src/main.cjs`                                            |
| Plugin Management Support     | Enables in-app plugin add/remove via bundled pnpm inside the embedded runtime                  | `desktop/README.md`                                                                          |
| Security Model                | Loopback-only host, strict navigation rules, sandboxed context isolation in BrowserWindow      | `desktop/src/main.cjs`, `desktop/README.md`                                                 |

---

This overview summarizing the architecture, runtime behavior, important policies, and desktop-specific features facilitates understanding the Desktop Application's role and integration in the DSH ecosystem.

For detailed implementation and build instructions, see the linked child pages:

- [Electron Main, Runtime & Preload](#6.1)  
- [Desktop Build & Packaging](#6.2)  

---

# End of Section 6

Sources:  
- [desktop/src/main.cjs:1-198]()  
- [desktop/src/runtime.cjs:1-158]()  
- [desktop/src/preload.cjs:1-27]()  
- [desktop/src/attention-observer.js:1-143]()  
- [desktop/tests/runtime.test.mjs:11-25,85-119]()  
- [desktop/README.md:5-82]()  
- [.agents/notes/implemented/feature/2026-09-13-desktop-attention-reminders.md]()

---

