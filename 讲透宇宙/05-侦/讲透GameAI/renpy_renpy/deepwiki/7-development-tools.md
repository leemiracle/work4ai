<!-- source: DeepWiki mcp.deepwiki.com · repo renpy/renpy · page 7 Development Tools · fetched 2026-11-12 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/game/ability.rpy](launcher/game/ability.rpy)
- [launcher/game/editor.rpy](launcher/game/editor.rpy)
- [launcher/game/front_page.rpy](launcher/game/front_page.rpy)
- [launcher/game/images/folder.svg](launcher/game/images/folder.svg)
- [launcher/game/interface.rpy](launcher/game/interface.rpy)
- [launcher/game/navigation.rpy](launcher/game/navigation.rpy)
- [launcher/game/new_project.rpy](launcher/game/new_project.rpy)
- [launcher/game/preferences.rpy](launcher/game/preferences.rpy)
- [launcher/game/project.rpy](launcher/game/project.rpy)
- [launcher/game/style.rpy](launcher/game/style.rpy)
- [launcher/game/updater.rpy](launcher/game/updater.rpy)
- [launcher/game/util.rpy](launcher/game/util.rpy)
- [renpy/common/_layout/screen_main_menu.rpym](renpy/common/_layout/screen_main_menu.rpym)
- [renpy/lint.py](renpy/lint.py)
- [sphinx/source/launcher.rst](sphinx/source/launcher.rst)

</details>



This section covers Ren'Py's development tools system: project management, building and distribution, error handling and debugging, automated testing, documentation generation, update and security mechanisms, and in-app purchases/cloud sync. The ecosystem is primarily powered by the Ren'Py launcher—a standalone Ren'Py game located in `launcher/game/`—alongside built-in engine subsystems, testing frameworks, and build pipelines.

For information about the core engine systems that power game execution, see [Core Engine](#2). For details about the rendering and display systems, see [Rendering System](#3).

## Subsystem Map

The following subsections are covered by child pages:

| Section | Title | Primary Files |
|---------|-------|---------------|
| [Launcher and Project Management](#7.1) | Launcher and Project Management | `launcher/game/project.rpy`, `launcher/game/front_page.rpy`, `launcher/game/editor.rpy` |
| [Build and Distribution System](#7.2) | Build and Distribution System | `launcher/game/distribute.rpy`, `launcher/game/android.rpy`, `launcher/game/ios.rpy` |
| [Error Handling and Debugging](#7.3) | Error Handling and Debugging | `renpy/errorhandling.py`, `renpy/common/_developer/developer.rpym`, `renpy/lint.py` |
| [Testing Framework](#7.4) | Testing Framework | `renpy/test/`, `unittests/`, `testcases/` |
| [Documentation Generation](#7.5) | Documentation Generation | `renpy/doc.py`, `sphinx/` |
| [Updater and Security](#7.6) | Updater and Security | `renpy/updater.py`, `renpy/ecsign.py`, `launcher/game/updater.rpy` |
| [In-App Purchases, Achievements, and Cloud Sync](#7.7) | In-App Purchases, Achievements, and Cloud Sync | `renpy/iap.py`, `renpy/_sync.rpy` |

## Overview

The development tools architecture bridges script authoring, asset packaging, runtime debugging, and deployment. The launcher runs as a standard Ren'Py game that interacts with project structures via `project.rpy` [launcher/game/project.rpy:1-1127]() and interfaces with external compilers and distribution targets.

```mermaid
graph TB
    Launcher["Launcher Application\n(launcher/game/)"]
    ProjectMgr["ProjectManager & Project\n(project.rpy:61-574)"]
    BuildSys["Build & Distribution\n(distribute.rpy, android.rpy, ios.rpy)"]
    DebugTools["Error Handling & Debug\n(_errorhandling, developer.rpym)"]
    TestFramework["Testing Framework\n(renpy/test/)"]
    DocGen["Documentation Pipeline\n(renpy/doc.py, sphinx/)"]
    Security["Updater & Security\n(renpy/updater.py, ecsign.py)"]

    Launcher --> ProjectMgr
    Launcher --> BuildSys
    Launcher --> DebugTools
    Launcher --> TestFramework
    Launcher --> DocGen
    Launcher --> Security
```

Sources: [launcher/game/project.rpy:1-1127](), [launcher/game/front_page.rpy:1-315]()

---

## 7.1 Launcher and Project Management

The launcher provides project discovery, creation, configuration, and editor integration. The core management logic is centered around the `Project` and `ProjectManager` classes (`launcher/game/project.rpy`), which scan project directories, read and write `project.json` metadata files, and manage temporary build artifacts [launcher/game/project.rpy:61-574]().

The user interface relies on screens like `front_page` (`launcher/game/front_page.rpy`) to list projects and present action panels for launching, editing files, navigating script structure (`navigation.rpy`), and configuring preferences (`preferences.rpy`) [launcher/game/front_page.rpy:32-315](), [launcher/game/preferences.rpy:105-204](), [launcher/game/navigation.rpy:163-295](). Editor integration (`launcher/game/editor.rpy`) scans for `*.edit.py` handlers to support Visual Studio Code and external text editors [launcher/game/editor.rpy:48-100]().

For details, see [Launcher and Project Management](#7.1).

Sources: [launcher/game/project.rpy:61-574](), [launcher/game/front_page.rpy:32-315](), [launcher/game/preferences.rpy:105-204](), [launcher/game/editor.rpy:48-100](), [sphinx/source/launcher.rst:1-38]()

---

## 7.2 Build and Distribution System

Ren'Py includes a comprehensive build and packaging pipeline managed by the `Distributor` class and specialized scripts for desktop, mobile, and web targets. The mobile pipelines (`android.rpy` and `ios.rpy`) coordinate with external toolchains like RAPT and RENIOS via `mobilebuild.rpy` [launcher/game/android.rpy:107-295](), [launcher/game/ios.rpy:43-240]().

The build configuration uses `build` namespace commands within `options.rpy` to classify files, create archive (`.rpa`) files, and package distributions for itch.io and other platforms. Cython compilation scripts (`setup.py`, `setuplib.py`) compile performance-critical components.

For details, see [Build and Distribution System](#7.2).

Sources: [launcher/game/android.rpy:107-295](), [launcher/game/ios.rpy:43-240]()

---

## 7.3 Error Handling and Debugging

Runtime error handling (`renpy/errorhandling.py`) intercepts exceptions, generates traceback logs, and presents debug screens. The developer menu (`renpy/common/_developer/developer.rpym`) provides runtime debugging utilities such as the variable viewer, image inspector, interactive director, and script reloading (Shift+R) [renpy/lint.py:36-56]().

Additionally, static analysis tool (`renpy/lint.py`) scans scripts for uninitialized variables, missing image files, invalid jump targets, and undefined labels, reporting potential problems to `lint.txt`.

For details, see [Error Handling and Debugging](#7.3).

Sources: [renpy/lint.py:36-247]()

---

## 7.4 Testing Framework

Ren'Py features an automated testing framework (`renpy/test/`) consisting of a `TestCase` and `TestSuite` execution model, custom test AST nodes, a test parser, and input simulation helpers for mouse, keyboard, and focus management. 

This framework integrates with the `testcases/` project and the `unittests/` pytest suite to ensure regression testing across engine versions.

For details, see [Testing Framework](#7.4).

---

## 7.5 Documentation Generation

The documentation pipeline (`renpy/doc.py` and the `sphinx/` directory) automatically parses Ren'Py scripts, docstrings, configuration variables, and shader definitions to build the HTML manual. 

It coordinates with script orchestration (`script.rpy`), keyword assembly (`sphinx/source/keywords.py`), and shader documentation generators (`shaderdoc`).

For details, see [Documentation Generation](#7.5).

---

## 7.6 Updater and Security

The updater subsystem (`renpy/updater.py` and `launcher/game/updater.rpy`) manages SDK and game updates via an update state machine, downloading `updates.json` manifests, verifying ECDSA signatures (`renpy.ecsign`), and handling package unpacking and restarts [launcher/game/updater.rpy:22-183]().

Security utilities also manage token verification and cryptographic signing for save files and update channels.

For details, see [Updater and Security](#7.6).

Sources: [launcher/game/updater.rpy:22-183]()

---

## 7.7 In-App Purchases, Achievements, and Cloud Sync

Ren'Py provides cross-platform monetization and synchronization layers. The IAP module (`renpy/iap.py`) handles registration, purchases, and restoration across store backends.

Achievement management integrates with Steam and platform-specific backends, while the Ren'Py Save Sync system (`renpy/_sync.rpy`) handles cloud synchronization using secure hashes, sync IDs, and upload/download endpoints.

For details, see [In-App Purchases, Achievements, and Cloud Sync](#7.7).

---

