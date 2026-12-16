<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [crates/core/src/distro.rs](crates/core/src/distro.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/protocol.rs](crates/core/src/protocol.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [crates/ui-egui/src/model.rs](crates/ui-egui/src/model.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions for codebase-specific terms, domain concepts, data models, architectural roles, and external tool integrations used across the `artcraft-launcher` workspace. Every term links to its corresponding code implementation, defining data flows, structures, and system interactions.

---

## 1. Catalog, App Suite & Distribution Terms

### Craft App Suite
The collection of creative desktop applications managed by ArtCraft Launcher, including PhotoCraft, LightCraft, FilmCraft, DesignCraft, VectorCraft, PdfCraft, EffectCraft, WordCraft, DeckCraft, GridCraft, CADCraft, SoundCraft, and FigCraft (`README.md:14-15`). Defined statically in the core catalog structure `crates/core/src/catalog.rs`, each application entry defines its unique identifier, display name, group, and release repository mapping.

### AppEntry
The composite UI state model (`crates/ui-egui/src/model.rs:11-25`) representing an application in the user interface. It binds static catalog definitions (`CraftApp`) with dynamic runtime properties including `latest` release metadata (`LatestRelease`), `installed` status (`Installed`), job progress phases (`JobPhase`), API fetch `origin`, and `paused` download states.

### PackageKind
An enum (`crates/core/src/platform.rs`) representing target packaging formats supported across operating systems (`PackageKind::Dmg`, `PackageKind::Msi`, `PackageKind::Deb`, `PackageKind::Rpm`, `PackageKind::AppImage`, `PackageKind::Flatpak`, `PackageKind::Tarball`, `PackageKind::FreeBsdPkg`). It dictates asset selection heuristics via `pick_asset` (`crates/core/src/platform.rs`) based on host platform capabilities and distribution detection (`crates/core/src/distro.rs`).

### Feed
The centralized ArtCraft release metadata aggregation API (`crates/core/src/feed.rs`, `crates/core/src/protocol.rs:113-118`). It polls GitHub releases across all suite repositories and serves structured JSON feeds (`Origin::ArtCraftApi`) consumed by `crates/core/src/release.rs` as a primary alternative to direct GitHub API rate-limited queries (`Origin::GitHub`).

### FeedThrottle
Mechanism ensuring release check frequency is rate-limited and cached, preventing excessive network calls or hitting GitHub/API rate limits when users switch views or restart the application frequently.

### Local Mirror
A developer-specific loopback asset source enabled via `ARTCRAFT_LAUNCHER_DOWNLOAD_BASE` and the `local-mirror` cargo feature (`AGENTS.md:59-63`). It redirects release metadata and binary downloads to a local server instance, bypassing external network fetches during development and integration testing.

```mermaid
graph TD
    "CraftAppSuite" --> |InstantiatedAs| AppEntry["AppEntry (crates/ui-egui/src/model.rs)"]
    AppEntry --> |ResolvedVia| PackageKind["PackageKind (crates/core/src/platform.rs)"]
    Feed["Feed (crates/core/src/feed.rs)"] --> |ParsesRelease| Release["Release (crates/core/src/release.rs)"]
    LocalMirror["LocalMirror (ARTCRAFT_LAUNCHER_DOWNLOAD_BASE)"] --> |OverridesFeed| Feed
```

Sources: `README.md`, `crates/core/src/catalog.rs`, `crates/core/src/platform.rs`, `crates/core/src/feed.rs`, `crates/core/src/protocol.rs`, `crates/ui-egui/src/model.rs`, `AGENTS.md`

---

## 2. Execution, Jobs & System Integration Terms

### Install
The lifecycle routine handling verification of downloaded release assets against `SHA256SUMS.txt`, executing platform installers (such as Windows MSI via Windows Installer, package managers on Linux via `dpkg`/`rpm`, or atomic `.app` replacement on macOS), and updating installation registry state (`README.md:108-119`).

### JobPhase
An enum (`crates/core/src/protocol.rs:76-93`) representing the live progress state of an asynchronous background task (such as `JobPhase::Downloading`, `JobPhase::Reconnecting`, `JobPhase::Verifying`, `JobPhase::Waiting`, `JobPhase::Installing`, or `JobPhase::Removing`). It drives progress bars and status banners in `crates/ui-egui/src/model.rs`.

### Portable Mode
An execution mode where the launcher and its managed applications are contained within a single directory sandbox (e.g., inside Flatpak or standalone extraction roots), storing configuration files locally beside the executable rather than system global profile paths (`README.md:117`).

### Instance Claim
Single-instance locking mechanism ensuring only one instance of ArtCraft Launcher runs concurrently on the host system, focusing the existing window when a second launch is attempted.

### Waker
Asynchronous synchronization primitive used by background worker threads (`crates/native/src/backend.rs`) to signal the egui UI event loop (`crates/ui-egui/src/app.rs`) that new `Event` messages are ready for draining.

### StatusNotifierItem
The Linux desktop system tray integration interface (via `ksni`) supporting modern desktop environments implementing DBus status notifier specifications.

### OSTree
The transactional storage and filesystem revisioning system utilized by Flatpak containers to manage application runtimes and immutable layers.

### AppUserModelID
Windows application user model ID string registered by installers to group taskbar items and route desktop notifications correctly for the launcher and managed suite applications.

### flatpak-spawn
A host-command invocation utility allowing sandboxed Flatpak instances to execute commands or package management utilities on the host system securely.

### zsync
An HTTP file transfer utility supporting delta downloads, enabling efficient partial file updates by fetching only changed blocks of release packages.

### nfpm
A packaging tool utilized by `xtask` scripts to build native Linux distribution packages (`.deb` and `.rpm`) from compiled binaries and asset trees.

### xtask
The cargo task runner crate (`xtask/`) implementing workspace automation commands (`cargo xtask ci`, `cargo xtask wasm`, `cargo xtask version`, `cargo xtask ico`) for building, packaging, and version management (`AGENTS.md:30`).

```mermaid
graph TD
    JobPhase["JobPhase (crates/core/src/protocol.rs)"] --> |ReportedBy| BackgroundWorker["Background Worker (crates/native/src/backend.rs)"]
    BackgroundWorker --> |SignalledBy| Waker["Waker Thread Sync"]
    Waker --> |QueuedEvents| UiLoop["LauncherUi Loop (crates/ui-egui/src/app.rs)"]
    UiLoop --> |Orchestrates| InstallRoutine["Install Routine (SHA-256 + MSI/Deb/Dmg)"]
    InstallRoutine --> |AutomatedBy| Xtask["xtask Automation (xtask/)"]
```

Sources: `README.md`, `AGENTS.md`, `crates/core/src/protocol.rs`, `crates/ui-egui/src/model.rs`, `crates/ui-egui/src/app.rs`, `xtask/`

---

## 3. UI, Design System & Layout Terms

### Tokens
The design token structure (`crates/ui-egui/src/theme.rs`) defining color roles (`Tokens::good`, `Tokens::warn`, `Tokens::accent_ink`, `Tokens::muted`, `Tokens::faint`, `Tokens::hairline`), background fills, and text styling variables mirroring `getartcraft.com` design standards.

### ThemeChoice
User preference setting governing interface appearance (Dark, Light, or Auto matching system color schemes).

### Host
A platform-abstracting trait (`crates/ui-egui/src/app.rs`) implemented by shells (desktop eframe shell and web wasm shell) to provide platform-specific capabilities like opening URLs, reading clipboard data, managing windows, and querying reduced-motion preferences.

### TitleBar
Custom window title bar implementation (`crates/ui-egui/src/widgets.rs:143-147`) supporting window dragging (`title_bar_drag`), maximize/restore double-click behaviors, and custom window edge resizing controls.

### Hairline
A 1_px visual separator element (`crates/ui-egui/src/widgets.rs:95-99`) used extensively across tables, headers, and cards in place of drop shadows, adhering to the hard-edged design system.

### HUD Mono
An upper-case typography style using Geist Mono (`crates/ui-egui/src/widgets.rs:29-32`), characterized by 11 px font size and expanded letter spacing for badges, tags, section eyebrows, and metadata labels.

### Galley
An instance of `egui::Galley` (`crates/ui-egui/src/widgets.rs:24-27`), representing pre-laid-out, multi-section text ready for GPU painting and hit-testing by the egui painter.

### Cells
Structured grid and table cell layouts (`crates/ui-egui/src/views.rs`) used to render app attributes, status indicators, and version numbers across grid and sortable table view modes.

### Wordmark
The official brand typography and logo lockup representing ArtCraft across headers and splash screens.

### ViewMode
An enumerated view layout selector (`crates/ui-egui/src/views.rs`) toggling between card-based grid layouts (`ViewMode::Grid`) and sortable column-based tables (`ViewMode::Table`) (`README.md:54`).

### Filter
Catalog filtering logic narrowing displayed applications by installation status, search queries, or group membership.

### Primary action
The prominent interactive button on an application entry card (e.g., "Install", "Update", "Open") which triggers the default context-sensitive command (`Command::Install`, `Command::Launch`, etc.).

```mermaid
graph TD
    ThemeChoice["ThemeChoice / Tokens (crates/ui-egui/src/theme.rs)"] --> |AppliesStyling| Widgets["UI Primitives (crates/ui-egui/src/widgets.rs)"]
    Widgets --> HUD["hud_galley / HUD Mono"]
    Widgets --> Hairline["rule / Hairline"]
    Widgets --> TitleBar["title_bar_drag"]
    Host["Host Trait (crates/ui-egui/src/app.rs)"] --> |Drives| StateMachine["LauncherUi State Machine"]
    StateMachine --> ViewMode["ViewMode (Grid / Table)"]
    ViewMode --> Cells["Cells & Primary Action"]
```

Sources: `README.md`, `crates/ui-egui/src/theme.rs`, `crates/ui-egui/src/widgets.rs`, `crates/ui-egui/src/app.rs`, `crates/ui-egui/src/views.rs`