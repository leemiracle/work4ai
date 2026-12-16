<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · page 6 Desktop App & Release · fetched 2026-11-13 -->

# Desktop App & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build/background.png](build/background.png)
- [build/background@2x.png](build/background@2x.png)
- [docs/assets/lh_banner_dark.svg](docs/assets/lh_banner_dark.svg)
- [docs/assets/lh_banner_light.svg](docs/assets/lh_banner_light.svg)
- [docs/desktop-release.md](docs/desktop-release.md)
- [electron-builder.yml](electron-builder.yml)
- [electron/server-title-guard.cjs](electron/server-title-guard.cjs)
- [next-env.d.ts](next-env.d.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/verify-release.ts](scripts/verify-release.ts)
- [tests/graph-context.test.ts](tests/graph-context.test.ts)
- [tests/server-title-guard.test.ts](tests/server-title-guard.test.ts)
- [tests/verify-release.test.ts](tests/verify-release.test.ts)

</details>



This page provides a high-level overview of the Electron desktop shell, packaging configuration, and release pipeline for LearnHarness. The desktop application wraps the compiled Next.js production standalone server inside a native application shell while maintaining isolated user data directories (`LH_DATA_DIR`) and background service helpers [package.json:14](), [electron/main.cjs:5-10]().

For detailed technical breakdowns, see the following child pages:
- **[Electron Shell](#6.1)** — Window lifecycle management in `electron/main.cjs`, preload bridge, browser-service readiness guarantees, and update banners.
- **[Packaging & Distribution](#6.2)** — Configuration in `electron-builder.yml`, standalone server bundling via `extraResources`, signing, notarization, and icon generation assets.
- **[Release Pipeline & Scripts](#6.3)** — GitHub release automation workflows in `.github/workflows/release.yml`, verification scripts in `scripts/verify-release.ts`, and smoke tests.

---

## 6.1 Electron Shell

The desktop application uses a thin launcher and security boundary located in `electron/main.cjs`. Rather than embedding business logic within the native process, the Electron main process spawns the compiled Next.js standalone server as a child process bound to loopback (`127.0.0.1`), passing configuration via environment variables and managing the isolated user data directory [package.json:14](), [electron/main.cjs:5-10]().

It also instantiates a helper process (`--browser-service`) that utilizes the application's underlying Chromium instance for tasks requiring JavaScript execution, connecting over Chrome DevTools Protocol (CDP) [electron/main.cjs:64-70](). Startup readiness and loopback verification are strictly validated using helper readiness routines before any client can access the CDP endpoint [docs/desktop-release.md:20-35]().

### Diagram: Electron Shell & Browser Service Boot Sequence

```mermaid
graph TD
  Start["app.whenReady()"] --> CheckInstance{"requestSingleInstanceLock()"}
  CheckInstance -- "False" --> Quit["app.quit()"]
  CheckInstance -- "True" --> CheckArgs{"args.includes('--browser-service')"}
  CheckArgs -- "Yes" --> BrowserSvc["waitForBrowserService() on CDP port"]
  CheckArgs -- "No" --> SpawnServer["spawn('node', [server.js])"]
  SpawnServer --> CreateWin["new BrowserWindow()"]
```
*Figure 1: Control flow distinguishing the primary application window lifecycle from the isolated browser service helper process in `electron/main.cjs`.*

Sources: `electron/main.cjs`, `package.json`, `docs/desktop-release.md`

---

## 6.2 Packaging & Distribution

Packaging is driven by `electron-builder` configured in `electron-builder.yml` [electron-builder.yml:1-12](). To avoid issues with read-only ASAR archives and native module loading, the production Next.js standalone server bundle is shipped uncompressed outside the ASAR container via the `extraResources` mapping [electron-builder.yml:4-8]().

The build configuration secures macOS execution through the hardened runtime, manual entitlements (`build/entitlements.mac.plist`), Developer ID application certificate code-signing, and automated notarization and ticket stapling [electron-builder.yml:117-128](). Asset pipelines generate multi-resolution platform icons for macOS (`build/icon.icon`), Windows (`build/icon.ico`), and Linux (`build/icon.png`) targets [electron-builder.yml:16-28]().

### Diagram: Packaging and Resource Layout

```mermaid
graph TD
  subgraph "electron-builder.yml"
    NextBuild[".next/standalone (server build)"] --> ExtraRes["extraResources -> server/"]
    MainSrc["electron/main.cjs & package.json"] --> AsarPack["app.asar (Electron Shell)"]
    Guard["electron/server-title-guard.cjs"] --> ExtraResMac["macOS extraResources"]
  end
  ExtraRes --> FinalDist["dist/ (electron-builder Output)"]
  AsarPack --> FinalDist
  ExtraResMac --> FinalDist
```
*Figure 2: Separation of the ASAR application shell from the uncompressed standalone server binaries and title guard in `extraResources` during distribution builds.*

Sources: `electron-builder.yml`, `electron/server-title-guard.cjs`, `docs/desktop-release.md`

---

## 6.3 Release Pipeline & Scripts

The release process relies on automated scripts defined in `package.json` and workflow definitions in `.github/workflows/release.yml` [package.json:15-25](), [.github/workflows/release.yml:1-10](). The primary packaging command (`desktop:dist`) cleans prior artifacts, builds the Next.js application, executes provider and runtime smoke tests, and invokes `electron-builder` with appropriate developer identities and keychain profiles [package.json:24]().

Post-build verification is automated via `scripts/verify-release.ts`, which inspects release drafts and update feeds (such as `latest-mac.yml`) to ensure strict asset inventory completeness across macOS, Windows, and Linux distribution targets [docs/desktop-release.md:60-78](), [tests/verify-release.test.ts:66-81]().

Sources: `package.json`, `.github/workflows/release.yml`, `scripts/verify-release.ts`, `docs/desktop-release.md`

---

