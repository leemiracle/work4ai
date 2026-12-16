<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 11 Desktop & Packaged Applications · fetched 2026-11-19 -->

# Desktop & Packaged Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/tests/update-lifecycle-observations.test.ts](apps/daemon/tests/update-lifecycle-observations.test.ts)
- [apps/desktop/src/main/index.ts](apps/desktop/src/main/index.ts)
- [apps/desktop/src/main/runtime.ts](apps/desktop/src/main/runtime.ts)
- [apps/desktop/tests/main/shutdown.test.ts](apps/desktop/tests/main/shutdown.test.ts)
- [apps/packaged/package.json](apps/packaged/package.json)
- [apps/packaged/src/index.ts](apps/packaged/src/index.ts)
- [apps/packaged/src/launcher-after-quit.ts](apps/packaged/src/launcher-after-quit.ts)
- [apps/packaged/src/payload-desktop-launch.ts](apps/packaged/src/payload-desktop-launch.ts)
- [apps/packaged/src/prewarm.ts](apps/packaged/src/prewarm.ts)
- [apps/packaged/src/protocol.ts](apps/packaged/src/protocol.ts)
- [apps/packaged/src/sidecars.ts](apps/packaged/src/sidecars.ts)
- [apps/packaged/src/workspace-team.ts](apps/packaged/src/workspace-team.ts)
- [apps/packaged/tests/entry-handoff.test.ts](apps/packaged/tests/entry-handoff.test.ts)
- [apps/packaged/tests/launcher-after-quit.test.ts](apps/packaged/tests/launcher-after-quit.test.ts)
- [apps/packaged/tests/payload-desktop-launch.test.ts](apps/packaged/tests/payload-desktop-launch.test.ts)
- [apps/packaged/tests/prewarm.test.ts](apps/packaged/tests/prewarm.test.ts)
- [apps/packaged/tests/protocol.test.ts](apps/packaged/tests/protocol.test.ts)
- [apps/packaged/tests/sidecars.test.ts](apps/packaged/tests/sidecars.test.ts)
- [apps/packaged/tests/workspace-team.test.ts](apps/packaged/tests/workspace-team.test.ts)
- [docs/observability/update-lifecycle.md](docs/observability/update-lifecycle.md)
- [docs/testing/updater-lifecycle.md](docs/testing/updater-lifecycle.md)
- [packages/contracts/src/analytics/update-lifecycle.ts](packages/contracts/src/analytics/update-lifecycle.ts)
- [packages/contracts/tests/analytics-update-lifecycle.test.ts](packages/contracts/tests/analytics-update-lifecycle.test.ts)
- [packages/download/package.json](packages/download/package.json)
- [packages/host/package.json](packages/host/package.json)

</details>



This page provides an overview of the shipped desktop experience and packaged runtime infrastructure in Open Design. It encompasses the Electron desktop application (`apps/desktop`), the packaged multi-process runtime (`apps/packaged`), supporting platform and sidecar protocol packages, and the POSIX/PowerShell terminal shell carriers.

For deep technical details, see the child pages:
- [Electron Main Process & Updater](#11.1)
- [Packaged Runtime & Sidecars](#11.2)
- [Terminal Shell Distribution](#11.3)

---

## Desktop & Packaged Architecture

The Open Design desktop experience bridges native operating system windows with a multi-process sidecar architecture. The Electron application initializes the main process, manages window chrome, coordinates preload security bridges, and hosts the auto-updater [apps/desktop/src/main/index.ts:1-176](), [apps/desktop/src/main/runtime.ts:1-174](). Behind the scenes, packaged distributions spawn separate daemon and web server sidecars to maintain isolation and resilience [apps/packaged/src/sidecars.ts:1-205]().

```mermaid
graph TD
    sub-desktop["Electron Desktop App (apps/desktop)"]
      mainProcess["main/index.ts & runtime.ts"]
      updater["updater.ts & Release Lifecycle"]
    sub-packaged["Packaged Runtime (apps/packaged)"]
      packagedEntry["src/index.ts"]
      sidecarSup["src/sidecars.ts Supervisor"]
    sub-packages["Supporting Packages"]
      sidecarPkg["packages/sidecar"]
      platformPkg["packages/platform"]
      hostPkg["packages/host"]

    mainProcess --> packagedEntry
    packagedEntry --> sidecarSup
    sidecarSup --> sidecarPkg
    platformPkg --> sidecarSup
    mainProcess --> hostPkg
    updater --> packagedEntry

    click mainProcess "#11.1"
    click sidecarSup "#11.2"
    click packagedEntry "#11.2"
```

Sources: [apps/desktop/src/main/index.ts:1-176](), [apps/desktop/src/main/runtime.ts:1-174](), [apps/desktop/src/main/updater.ts:1-214](), [apps/packaged/src/index.ts:1-172](), [apps/packaged/src/sidecars.ts:1-205](), [packages/host/package.json:1-43]()

---

## 11.1 Electron Main Process & Updater

The `apps/desktop` package governs the native window lifecycle, security boundaries, and update mechanics. The main process bootstraps Chromium flags, handles IPC channels via preload bridges, manages splash screens, and performs deck captures and PDF/PPTX exports [apps/desktop/src/main/index.ts:1-176](), [apps/desktop/src/main/runtime.ts:1-174](). It also includes logic for handling deep links and uncaught exceptions [apps/desktop/src/main/index.ts:43-44](), [apps/desktop/src/main/index.ts:52-52]().

The built-in auto-updater supports multi-channel release feeds (stable, beta, prerelease), staging directories, checksum verification, and deferred execution using platform-specific installer helpers [apps/desktop/src/main/updater.ts:1-214](), [docs/testing/updater-lifecycle.md:1-96]().

For details, see [Electron Main Process & Updater](#11.1).

Sources: [apps/desktop/src/main/index.ts:1-176](), [apps/desktop/src/main/runtime.ts:1-174](), [apps/desktop/src/main/updater.ts:1-214](), [docs/testing/updater-lifecycle.md:1-96]()

---

## 11.2 Packaged Runtime & Sidecars

The `apps/packaged` workspace orchestrates the standalone production distribution. Rather than running as a monolith, it boots separate daemon and web processes via the `packages/sidecar` supervision engine [apps/packaged/package.json:1-47](), [apps/packaged/src/sidecars.ts:1-205](). The `apps/packaged/src/index.ts` file serves as the entry point for the packaged application, handling configuration, headless requests, and initial Electron setup [apps/packaged/src/index.ts:1-172]().

Key responsibilities include process log rotation, socket communication timeouts, platform toolchain path resolution [apps/packaged/tests/sidecars.test.ts:1-166](), and startup telemetry reporting for unhandled initialization failures [apps/packaged/src/index.ts:87-101](). The `od://` protocol is registered to proxy requests to the web sidecar, ensuring proper routing and handling of internal application resources [apps/packaged/src/protocol.ts:1-166](), [apps/packaged/tests/protocol.test.ts:1-158]().

For details, see [Packaged Runtime & Sidecars](#11.2).

Sources: [apps/packaged/package.json:1-47](), [apps/packaged/src/sidecars.ts:1-205](), [apps/packaged/tests/sidecars.test.ts:1-166](), [apps/packaged/src/index.ts:1-172](), [apps/packaged/src/protocol.ts:1-166](), [apps/packaged/tests/protocol.test.ts:1-158]()

---

## 11.3 Terminal Shell Distribution

The `shells/terminal` package provides pnpm-free POSIX shell (`sh`) and PowerShell carrier scripts for headless and terminal-driven environments. These scripts verify pinned Node.js runtime carriers, inspect install manifests and cryptographic digests, evaluate scene contracts, and unpack offline release archives.

For details, see [Terminal Shell Distribution](#11.3).

Sources: [apps/packaged/package.json:1-47]()

---

## Supporting Infrastructure & Protocol Mapping

The desktop and packaged applications rely on a shared ecosystem of supporting packages (`@open-design/host`, `@open-design/sidecar`, `@open-design/platform`, `@open-design/download`, `@open-design/launcher-proto`) to negotiate IPC boundaries and cross-process data flows.

```mermaid
graph LR
    sub-codespace["Code Entity Space"]
      hostProtocol["@open-design/host (packages/host)"]
      sidecarEngine["@open-design/sidecar (packages/sidecar)"]
      platformTools["@open-design/platform (packages/platform)"]
      downloadMgr["@open-design/download (packages/download)"]
      launcherProto["@open-design/launcher-proto (packages/launcher-proto)"]

    desktopApp["apps/desktop/src/main/runtime.ts"] --> hostProtocol
    packagedApp["apps/packaged/src/sidecars.ts"] --> sidecarEngine
    packagedApp --> platformTools
    desktopUpdater["apps/desktop/src/main/updater.ts"] --> downloadMgr
    desktopUpdater --> launcherProto
    packagedAppEntry["apps/packaged/src/index.ts"] --> launcherProto

    click hostProtocol "https://github.com/nexu-io/open-design"
    click sidecarEngine "https://github.com/nexu-io/open-design"
    click platformTools "https://github.com/nexu-io/open-design"
    click downloadMgr "https://github.com/nexu-io/open-design"
    click launcherProto "https://github.com/nexu-io/open-design"
```

Sources: [packages/host/package.json:1-43](), [apps/desktop/src/main/runtime.ts:1-174](), [apps/desktop/src/main/updater.ts:1-214](), [apps/packaged/src/sidecars.ts:1-205](), [packages/download/package.json:1-34](), [apps/packaged/src/index.ts:1-172]()

---

