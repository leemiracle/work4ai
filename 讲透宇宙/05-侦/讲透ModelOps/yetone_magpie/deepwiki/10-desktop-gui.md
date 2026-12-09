<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 10 Desktop GUI · fetched 2026-11-28 -->

# Desktop GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/cors.go](internal/gateway/cors.go)
- [internal/gateway/cors_test.go](internal/gateway/cors_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/key_limit.go](internal/gateway/key_limit.go)
- [internal/gateway/key_slots.go](internal/gateway/key_slots.go)
- [internal/gateway/key_slots_test.go](internal/gateway/key_slots_test.go)
- [internal/gateway/lan.go](internal/gateway/lan.go)
- [internal/gateway/lan_test.go](internal/gateway/lan_test.go)
- [internal/gateway/oneport.go](internal/gateway/oneport.go)
- [internal/gateway/readonly.go](internal/gateway/readonly.go)
- [internal/gateway/readonly_test.go](internal/gateway/readonly_test.go)
- [internal/gateway/realtime.go](internal/gateway/realtime.go)
- [internal/gateway/realtime_test.go](internal/gateway/realtime_test.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gui/api.go](internal/gui/api.go)
- [internal/gui/app.go](internal/gui/app.go)
- [internal/gui/assets/app.css](internal/gui/assets/app.css)
- [internal/gui/assets/app.js](internal/gui/assets/app.js)
- [internal/gui/assets/i18n.js](internal/gui/assets/i18n.js)
- [internal/gui/assets/index.html](internal/gui/assets/index.html)
- [internal/gui/assets/plugins/routing/client.js](internal/gui/assets/plugins/routing/client.js)
- [internal/gui/assets/plugins/routing/i18n.js](internal/gui/assets/plugins/routing/i18n.js)
- [internal/gui/assets/plugins/routing/routing.css](internal/gui/assets/plugins/routing/routing.css)
- [internal/gui/assets/plugins/usage/client.js](internal/gui/assets/plugins/usage/client.js)
- [internal/gui/assets/plugins/usage/i18n.js](internal/gui/assets/plugins/usage/i18n.js)
- [internal/gui/assets/plugins/usage/page.js](internal/gui/assets/plugins/usage/page.js)
- [internal/gui/assets/wincap.js](internal/gui/assets/wincap.js)
- [internal/gui/core_budget_test.go](internal/gui/core_budget_test.go)
- [internal/gui/groups.go](internal/gui/groups.go)
- [internal/gui/lightweight.go](internal/gui/lightweight.go)
- [internal/gui/mainwindow.go](internal/gui/mainwindow.go)
- [internal/gui/mainwindow_test.go](internal/gui/mainwindow_test.go)
- [internal/gui/providers.go](internal/gui/providers.go)
- [internal/gui/settings_keep_test.go](internal/gui/settings_keep_test.go)
- [internal/gui/tests/README.md](internal/gui/tests/README.md)
- [internal/gui/tests/brand.test.cjs](internal/gui/tests/brand.test.cjs)
- [internal/gui/tests/cors-origins.test.cjs](internal/gui/tests/cors-origins.test.cjs)
- [internal/gui/tests/header-centre.test.cjs](internal/gui/tests/header-centre.test.cjs)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/gui/web.go](internal/gui/web.go)
- [internal/gui/web_test.go](internal/gui/web_test.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/origins.go](internal/settings/origins.go)
- [internal/settings/origins_test.go](internal/settings/origins_test.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)

</details>



The Desktop GUI is a cross-platform desktop application built on Wails v3 [internal/gui/app.go]() that provides a compact menu bar drop-down panel and a fully-featured main window [docs/subsystems/gui-shell.md:3-8](). It embeds a zero-build-step web UI directly into the Go binary via `embed.FS` [docs/subsystems/gui-shell.md:4-6](), communicating with the Go host through an embedded JSON API [docs/subsystems/gui-shell.md:5-6] rather than complex framework bindings or heavy frontend bundlers.

---

## 10.1 Go Host & HTTP API

The Go host orchestrates the Wails application lifecycle, window management, system tray integration, and local HTTP API endpoints [docs/subsystems/gui-shell.md:14-16](). It manages single-instance handover, platform deep linking (`magpie://`), background gateway initiation, and desktop font catalog discovery.

For details, see [Go Host & HTTP API](#10.1).

*Sources: [internal/gui/app.go](), [docs/subsystems/gui-shell.md:14-16]*

---

## 10.2 Frontend Application (app.js)

The frontend application consists of vanilla JavaScript powering the single-page interface inside the webview [docs/subsystems/gui-shell.md:18]() without frameworks or build tools [docs/subsystems/gui-shell.md:5-7](). It maintains client-side state models per view, handles pickers, dropdowns, and surgical editors, and communicates asynchronously with the Go API client [docs/subsystems/gui-shell.md:18]().

For details, see [Frontend Application (app.js)](#10.2).

*Sources: [internal/gui/assets/app.js](), [docs/subsystems/gui-shell.md:18]*

---

## 10.3 Styling & Theming

Styling utilizes CSS design tokens supporting light and dark mode palettes, smooth transition animations, platform-specific translucency settings (such as macOS translucent panel backing), and embedded vector icon assets [docs/subsystems/gui-shell.md:18]().

For details, see [Styling & Theming](#10.3).

*Sources: [internal/gui/assets/app.css](), [docs/subsystems/gui-shell.md:18]*

---

## 10.4 Localization (i18n)

Localization is managed through an embedded dictionary supporting multiple languages (including Chinese, Japanese, and German, with English serving as the key and fallback) [docs/subsystems/gui-shell.md:18](). The frontend utilizes translation functions like `t()` and elements annotated with `data-t` attributes [docs/subsystems/gui-shell.md:18]().

For details, see [Localization (i18n)](#10.4).

*Sources: [internal/gui/assets/i18n.js](), [docs/subsystems/gui-shell.md:18]*

---

## 10.5 Tray, Quota Badges & Frontend Test Harness

This subsystem covers system tray visual interactions, such as tray animations (`trayflap` / `trayimage`), interactive tray panels (`trayflap`), quota and status badges, what's-new dialogs, and the node-based frontend test harness under `internal/gui/tests` [docs/subsystems/gui-shell.md:3-8]().

For details, see [Tray, Quota Badges & Frontend Test Harness](#10.5).

*Sources: [internal/gui/tests/README.md](), [docs/subsystems/gui-shell.md:3-8]*

---

## GUI Architecture & Component Mapping

Title: "Desktop GUI Architecture and Component Mapping"

```mermaid
graph TD
    subgraph "Go Host"
        HostStruct["host struct\ninternal/gui/api.go:156"] --> WailsApp["application.App\ninternal/gui/app.go"]
        WailsApp --> TrayPanel["panel Window\ninternal/gui/app.go"]
        WailsApp --> MainWindow["main Window\ninternal/gui/app.go"]
        WailsApp --> SystemTray["tray struct\ninternal/gui/app.go"]
    end

    subgraph "HTTP API & Web UI"
        APIHandler["Handler()\ninternal/gui/api.go:18"] --> StaticAssets["embedded assets/\ninternal/gui/api.go:18"]
        APIHandler --> StateRoute["/api/state\ninternal/gui/api.go:123"]
        APIHandler --> SetRoute["/api/settings\ninternal/gui/api.go:131"]
        StaticAssets --> FrontendApp["app.js\ninternal/gui/assets/app.js:1"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [internal/gui/api.go:1-190](), [internal/gui/assets/app.js:1-10](), [docs/subsystems/gui-shell.md:14-18]*

---

