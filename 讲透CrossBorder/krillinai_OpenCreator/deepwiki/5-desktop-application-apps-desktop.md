<!-- source: DeepWiki mcp.deepwiki.com · repo krillinai/OpenCreator · page 5 Desktop Application (apps/desktop) · fetched 2026-11-17 -->

# Desktop Application (apps/desktop)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/e2e/creator-packaged-app.spec.ts](apps/desktop/e2e/creator-packaged-app.spec.ts)
- [apps/desktop/e2e/desktop.spec.ts](apps/desktop/e2e/desktop.spec.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src/main/main.ts](apps/desktop/src/main/main.ts)
- [apps/desktop/src/main/settings-store.ts](apps/desktop/src/main/settings-store.ts)
- [apps/desktop/src/main/telemetry.ts](apps/desktop/src/main/telemetry.ts)
- [apps/desktop/src/shared/types.ts](apps/desktop/src/shared/types.ts)
- [apps/desktop/test/settings-store.test.ts](apps/desktop/test/settings-store.test.ts)
- [apps/desktop/test/telemetry.test.ts](apps/desktop/test/telemetry.test.ts)
- [apps/web/src/features/settings/OpenCreatorSettingsView.test.tsx](apps/web/src/features/settings/OpenCreatorSettingsView.test.tsx)

</details>



## Purpose and Scope

The `apps/desktop` package serves as the Electron host wrapper for OpenCreator. It coordinates the lifecycle of the desktop window [apps/desktop/src/main/main.ts:162-171](), manages single-instance guarantees [apps/desktop/src/main/main.ts:59-62](), supervises the local Fastify daemon backend [apps/desktop/src/main/main.ts:116](), persists user configurations [apps/desktop/src/main/settings-store.ts:31-68](), records privacy-preserving desktop telemetry [apps/desktop/src/main/telemetry.ts:33-152](), and implements build/packaging pipelines via `electron-builder` [apps/desktop/package.json:23-26](). 

As a parent documentation page, this section offers a high-level summary of the Electron host architecture. For detailed technical specifications, refer to the child pages:
- [Electron Main Process & IPC](#5.1) — Covers `main.ts` window/tray lifecycle, settings store, telemetry, bootstrap state, `opencreator-app://` protocol handling, daemon supervision, and IPC security.
- [Packaging & Bundled Runtimes](#5.2) — Covers `electron-builder` configurations, runtime staging scripts (`prepare-daemon`, `prepare-creator-runtime`), bundling `ffmpeg`, `yt-dlp`, and Codex CLI, along with package verification and code signing.

---

## Desktop Host Architecture & Initialization

The desktop runtime sequence is initiated in `apps/desktop/src/main/main.ts` [apps/desktop/src/main/main.ts:71]() immediately after acquiring the single-instance lock [apps/desktop/src/main/main.ts:59](). It establishes core paths via `@opencreator/config` [apps/desktop/src/main/main.ts:106](), initializes the configuration persistence layer (`SettingsStore`) [apps/desktop/src/main/main.ts:115](), and coordinates system services.

```mermaid
graph TD
    A["app.whenReady()"] --> B["createSettingsStore()"]
    B --> C["DaemonManager"]
    B --> D["BootstrapController"]
    C --> E["Fastify Daemon (apps/daemon)"]
    D --> F["Codex CLI / Runtime Staging"]
    D --> G["WindowManager"]
    G --> H["React SPA (apps/web)"]
```
*Sources: [apps/desktop/src/main/main.ts:71-205](), [apps/desktop/src/main/settings-store.ts:31-68]()*

---

## Sub-Topics and Child Links

### 5.1 Electron Main Process & IPC

The main process coordinates native window state, system tray behaviors, and secure Inter-Process Communication (IPC). The bootstrapping engine (`BootstrapController`) tracks startup phases from initial IDLE state through Codex resolution, daemon startup, and runtime probing [apps/desktop/src/shared/types.ts:1-9](). Renderer processes interact with the host safely via a preload bridge [apps/desktop/package.json:15]() implementing the `DesktopApi` contract [apps/desktop/src/shared/types.ts:99-126]().

For detailed implementation patterns, state machine transitions, protocol registration (`opencreator-app://`), and security hardening, see [Electron Main Process & IPC](#5.1).

Sources:
- [apps/desktop/src/main/main.ts:1-569]()
- [apps/desktop/src/main/settings-store.ts:1-153]()
- [apps/desktop/src/main/telemetry.ts:1-280]()
- [apps/desktop/src/shared/types.ts:1-150]()

---

### 5.2 Packaging & Bundled Runtimes

The packaging subsystem builds and packages OpenCreator for production distribution across macOS, Windows, and Linux. Scripts defined in `apps/desktop/package.json` [apps/desktop/package.json:9-35]() orchestrate dependency staging (`prepare:daemon`, `prepare:codex-runtime`, `prepare:creator-runtime`, `prepare:stickman-runtime`), asset bundling (`ffmpeg`, `ffprobe`, `yt-dlp`, and headless Chrome for Remotion animations), and release packaging via `electron-builder`.

For detailed specifications on packaging scripts, ASAR bundling, environment digestion, and code signing, see [Packaging & Bundled Runtimes](#5.2).

Sources:
- [apps/desktop/package.json:1-54]()
- [apps/desktop/e2e/creator-packaged-app.spec.ts:1-1307]()
- [apps/desktop/e2e/desktop.spec.ts:1-1439]()

---

