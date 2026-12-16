<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · page 7 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/tests/ui.rs](crates/ui-egui/tests/ui.rs)

</details>



This page provides a high-level overview of the testing strategy across the `artcraft-launcher` workspace. The test suite is partitioned into UI integration tests that validate rendering and user interactions using a headless harness, and core tests covering protocol parsing, release metadata, and internationalization catalogs.

For detailed information on specific testing domains, refer to the child pages:
- [UI Integration & Snapshot Tests](#7.1) — covers `egui_kittest::Harness`, the `Fake` backend, mock `Host` implementations, snapshot assertions, and the `ARTCRAFT_LAUNCHER_SNAPSHOTS` environment variable.
- [Localization & Core Tests](#7.2) — covers per-language rendering verification, i18n catalog validation, and core fixtures for release parsing.

---

## 7.1. UI Integration & Snapshot Tests

The user interface crate (`artcraft-launcher-ui-egui`) employs integration tests that drive `LauncherUi` against a simulated environment without spawning a physical window or GPU context. This is achieved using the `egui_kittest` harness [crates/ui-egui/tests/ui.rs:19-20] coupled with a mock backend implementation (`Fake`) that conforms to the `Backend` trait [crates/ui-egui/tests/ui.rs:51-94].

Tests simulate asynchronous event polling, screenshot fetch behaviors, and user commands (`Command` and `Event` flow). By setting `ARTCRAFT_LAUNCHER_SNAPSHOTS`, developers can capture visual regression frames. Because graphics driver loaders may have thread-safety constraints, these tests run sequentially (`-- --test-threads=1`) [crates/ui-egui/tests/ui.rs:1-4].

```mermaid
graph TD
    TestRunner["ui.rs Test Runner"] -->|instantiates| HarnessNode["egui_kittest::Harness"]
    HarnessNode -->|drives| LauncherUiNode["LauncherUi"]
    LauncherUiNode -->|sends Command| FakeBackend["Fake (Backend)"]
    FakeBackend -->|polls Event| LauncherUiNode
    FakeBackend -->|generates test JPEGs| ScreenshotFlow["test_jpeg()"]

    sub5["Sources: crates/ui-egui/tests/ui.rs:19-94"]
    style sub5 fill:none,stroke:none
```
Sources: [crates/ui-egui/tests/ui.rs:19-94]()

For complete details on harness setup, mock host definitions, and snapshot workflows, see [UI Integration & Snapshot Tests](#7.1).

---

## 7.2. Localization & Core Tests

Core domain logic, feed parsers, and localization engines are tested independently of any graphical user interface. These tests ensure that version comparison rules, asset pickers, platform/architecture identification, and internationalization strings maintain correctness across updates.

The core test suite validates translation catalogs, pluralization rules, and TSV parsing, ensuring that missing keys or malformed translation entries fail the build or test pass.

```mermaid
graph TD
    CoreTest["Core Test Suite"] -->|validates| I18nEngine["i18n Catalogs & TSV"]
    CoreTest -->|parses fixtures| ReleaseParser["release.rs / feed.rs"]
    CoreTest -->|checks matching| AssetSelector["pick_asset() & Platform"]

    sub6["Sources: crates/ui-egui/tests/ui.rs:10-18"]
    style sub6 fill:none,stroke:none
```
Sources: [crates/ui-egui/tests/ui.rs:10-18]()

For complete details on per-language rendering assertions, catalog validation scripts, and core test fixtures, see [Localization & Core Tests](#7.2).

---

