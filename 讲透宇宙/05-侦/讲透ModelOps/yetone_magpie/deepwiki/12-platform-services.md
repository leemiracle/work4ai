<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 12 Platform Services · fetched 2026-11-28 -->

# Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/serve_follow.go](internal/cli/serve_follow.go)
- [internal/cli/serve_follow_test.go](internal/cli/serve_follow_test.go)
- [internal/cli/update_cli.go](internal/cli/update_cli.go)
- [internal/cli/update_find.go](internal/cli/update_find.go)
- [internal/cli/update_find_test.go](internal/cli/update_find_test.go)
- [internal/cli/update_restart_cli_test.go](internal/cli/update_restart_cli_test.go)
- [internal/gateway/restart.go](internal/gateway/restart.go)
- [internal/gateway/restart_test.go](internal/gateway/restart_test.go)
- [internal/gui/update.go](internal/gui/update.go)
- [internal/gui/update_autorestart_test.go](internal/gui/update_autorestart_test.go)
- [internal/gui/update_beside.go](internal/gui/update_beside.go)
- [internal/gui/update_fresh_test.go](internal/gui/update_fresh_test.go)
- [internal/gui/update_notes_test.go](internal/gui/update_notes_test.go)
- [internal/gui/update_test.go](internal/gui/update_test.go)
- [internal/gui/update_wait.go](internal/gui/update_wait.go)
- [internal/gui/update_wait_test.go](internal/gui/update_wait_test.go)
- [internal/netproxy/boot_test.go](internal/netproxy/boot_test.go)
- [internal/netproxy/desktop.go](internal/netproxy/desktop.go)
- [internal/netproxy/desktop_test.go](internal/netproxy/desktop_test.go)
- [internal/netproxy/netproxy.go](internal/netproxy/netproxy.go)
- [internal/netproxy/netproxy_test.go](internal/netproxy/netproxy_test.go)
- [internal/netproxy/scutil.go](internal/netproxy/scutil.go)
- [internal/netproxy/stuckread_test.go](internal/netproxy/stuckread_test.go)
- [internal/netproxy/system_darwin.go](internal/netproxy/system_darwin.go)
- [internal/netproxy/system_linux.go](internal/netproxy/system_linux.go)
- [internal/netproxy/system_linux_test.go](internal/netproxy/system_linux_test.go)
- [internal/netproxy/system_other.go](internal/netproxy/system_other.go)
- [internal/netproxy/system_windows.go](internal/netproxy/system_windows.go)
- [internal/netproxy/windows.go](internal/netproxy/windows.go)
- [internal/update/update.go](internal/update/update.go)

</details>



Magpie implements a set of cross-cross-cutting host services that manage user preferences, resolve network proxy configurations, handle application self-updates, support cloud synchronization/backups, and provide miscellaneous host utilities. These services operate independently of the local HTTP gateway and desktop GUI, providing foundational infrastructure across CLI, TUI, and desktop environments.

For detailed specifications, see the child pages:
- [Settings Persistence](#12.1) — settings.json schema, validation, migration, lightweight mode, app directories ([internal/appdir/appdir.go]()), shortcuts/autostart.
- [Network Proxy Detection](#12.2) — [internal/netproxy/netproxy.go](): scutil on macOS, Windows registry, generic fallback, LAN and IPv4 fallback.
- [Self-Update](#12.3) — [internal/update/update.go]() download, CLI shim paths, process handoff, rollback on Windows, release notes, GUI restart flow.
- [Backup & Cloud Sync (WebDAV/S3)](#12.4) — internal/davsync and internal/backup: config snapshots, WebDAV/S3 remotes, usage sync, conflict handling, webdav_cli and GUI backup.
- [Misc Host Utilities](#12.5) — awake (sleep prevention), fonts, filememo, redact, steady, omarchy widget, stats, source, proc helpers.

Title: Platform Services Subsystem Architecture
```mermaid
graph TD
  PS["PlatformServices"] --> ST["settings.Load\ninternal/settings/settings.go"]
  PS --> AD["appdir.Resolve\ninternal/appdir/appdir.go"]
  PS --> NP["netproxy.Func\ninternal/netproxy/netproxy.go"]
  PS --> UP["update.LatestIn\ninternal/update/update.go"]
  PS --> BK["backup.Export\ninternal/backup"]
  ST --> SJSON["settings.json"]
  AD --> DDIR["appdirPath"]
```
Sources: [internal/settings/settings.go:1-20](), [internal/netproxy/netproxy.go:77-92](), [internal/update/update.go:137-140]()

---

## 12.1 Settings Persistence

The settings subsystem manages persistent user configurations, including UI themes, localization, currency choices, warm-up policies, and masking rules. Settings are serialized to disk inside the standard XDG configuration directory or portable data folder (`settings.json`). The module provides automatic fallback to default configurations when fields are omitted, validates allowed theme values, currency types (`usd`, `cny`), and handles legacy data migrations from older installation paths via [internal/settings/settings.go]() and [internal/appdir/appdir.go]().

For details, see [Settings Persistence](#12.1).

Title: Settings Persistence Flow
```mermaid
graph TD
  MIG["settings.Load()\ninternal/settings/settings.go"] --> CHK["settings.LoadChecked()\ninternal/settings/settings.go"]
  CHK --> |"Valid"| MERGE["settings.Merge()\ninternal/settings/settings.go"]
  MERGE --> SAVE["settings.Save()\ninternal/settings/settings.go"]
  SAVE --> DISK["Write settings.json"]
```
Sources: [internal/settings/settings.go:1-50](), [internal/appdir/appdir.go:1-30]()

---

## 12.2 Network Proxy Detection

Magpie includes a dedicated network proxy detection package ([internal/netproxy/netproxy.go]()) that queries underlying operating system settings to route outbound requests correctly when users operate behind corporate or local proxies. On macOS, it inspects system configurations using `scutil`; on Windows, it reads proxy parameters directly from the system registry; and it provides generic environment variable fallbacks for cross-platform compatibility through functions like `netproxy.Func` [internal/netproxy/netproxy.go:77-92]() and proxy chaining via `netproxy.With` [internal/netproxy/netproxy.go:129-147]().

For details, see [Network Proxy Detection](#12.2).

Title: Network Proxy Routing Pipeline
```mermaid
graph TD
  REQ["http.Request"] --> HELD["netproxy.Held\ninternal/netproxy/netproxy.go"]
  HELD --> |"No Hold"| LOOP["netproxy.loopback\ninternal/netproxy/netproxy.go"]
  LOOP --> |"External"| CHC["netproxy.choiceOf\ninternal/netproxy/netproxy.go"]
  CHC --> |"Global or Custom"| FOR["netproxy.For\ninternal/netproxy/netproxy.go"]
  FOR --> PROXY["URL Proxy Result"]
```
Sources: [internal/netproxy/netproxy.go:77-92](), [internal/netproxy/netproxy_test.go:81-118]()

---

## 12.3 Self-Update

The self-update subsystem ([internal/update/update.go]() and [internal/gui/update.go]()) enables Magpie binaries to update themselves in place. It handles checking remote release channels via `update.LatestIn` [internal/update/update.go:137-140](), securely downloading binary updates through `fileClient` [internal/update/update.go:95-99](), executing process handoffs, and signaling the desktop graphical interface to restart cleanly upon completion while honoring active gateway request drains (`restartDrain`) [internal/gui/update_wait.go:27-31]().

For details, see [Self-Update](#12.3).

Title: Self Update and Release Resolution Flow
```mermaid
graph TD
  CHK["update.Latest\ninternal/update/update.go"] --> FEED["update.Feed\ninternal/update/update.go"]
  FEED --> CLI["update.client\ninternal/update/update.go"]
  CLI --> REL["update.Release struct"]
  REL --> UGR["updater.check\ninternal/gui/update.go"]
  UGR --> WAIT["updater.waitIdle\ninternal/gui/update_wait.go"]
```
Sources: [internal/update/update.go:49-54](), [internal/update/update.go:132-133](), [internal/gui/update_wait.go:98-118]()

---

## 12.4 Backup & Cloud Sync (WebDAV/S3)

The backup and synchronization subsystem (`internal/davsync` and `internal/backup`) manages configuration snapshots, remote synchronization via WebDAV or S3 storage backends, usage statistics sync, and conflict resolution policies. It supports CLI commands (`webdav_cli`) as well as desktop GUI backup operations.

For details, see [Backup & Cloud Sync (WebDAV/S3)](#12.4).

Sources: [internal/cli/settings_parity_test.go:182-198]()

---

## 12.5 Misc Host Utilities

Magpie hosts various platform-level utilities including sleep prevention (`awake`), font loading, file memoization (`internal/filememo`), log/data redaction (`internal/redact`), steady state tracking, UI widgets, and usage statistics.

For details, see [Misc Host Utilities](#12.5).

Sources: [internal/cli/settings_parity_test.go:182-198]()

---

