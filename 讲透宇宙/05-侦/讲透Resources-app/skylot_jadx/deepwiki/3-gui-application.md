<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 3 GUI Application · fetched 2026-11-16 -->

# GUI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-gui/src/main/java/jadx/gui/JadxGUI.java](jadx-gui/src/main/java/jadx/gui/JadxGUI.java)
- [jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java](jadx-gui/src/main/java/jadx/gui/cache/code/CodeCacheMode.java)
- [jadx-gui/src/main/java/jadx/gui/logs/LogPanel.java](jadx-gui/src/main/java/jadx/gui/logs/LogPanel.java)
- [jadx-gui/src/main/java/jadx/gui/settings/GuiConfigLocale.java](jadx-gui/src/main/java/jadx/gui/settings/GuiConfigLocale.java)
- [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java](jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java)
- [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java](jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignatureNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignatureNode.java)
- [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java](jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java)
- [jadx-gui/src/main/java/jadx/gui/ui/action/ActionCategory.java](jadx-gui/src/main/java/jadx/gui/ui/action/ActionCategory.java)
- [jadx-gui/src/main/java/jadx/gui/utils/NLS.java](jadx-gui/src/main/java/jadx/gui/utils/NLS.java)
- [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties](jadx-gui/src/main/resources/i18n/Messages_de_DE.properties)
- [jadx-gui/src/main/resources/i18n/Messages_en_US.properties](jadx-gui/src/main/resources/i18n/Messages_en_US.properties)
- [jadx-gui/src/main/resources/i18n/Messages_es_ES.properties](jadx-gui/src/main/resources/i18n/Messages_es_ES.properties)
- [jadx-gui/src/main/resources/i18n/Messages_id_ID.properties](jadx-gui/src/main/resources/i18n/Messages_id_ID.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties](jadx-gui/src/main/resources/i18n/Messages_ko_KR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties](jadx-gui/src/main/resources/i18n/Messages_pt_BR.properties)
- [jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties](jadx-gui/src/main/resources/i18n/Messages_ru_RU.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties](jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties)
- [jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties](jadx-gui/src/main/resources/i18n/Messages_zh_TW.properties)
- [jadx-gui/src/test/java/jadx/gui/TestI18n.java](jadx-gui/src/test/java/jadx/gui/TestI18n.java)
- [jadx-gui/src/test/java/jadx/gui/ui/codearea/ConvertNumberActionTest.java](jadx-gui/src/test/java/jadx/gui/ui/codearea/ConvertNumberActionTest.java)
- [jadx-gui/src/test/java/jadx/gui/utils/CertificateManagerTest.java](jadx-gui/src/test/java/jadx/gui/utils/CertificateManagerTest.java)

</details>



This wiki page introduces the JADX GUI application (`jadx-gui`), a Swing-based graphical interface for decompiling and analyzing Android applications and Java bytecode [jadx-gui/src/main/java/jadx/gui/JadxGUI.java:40-46](). It serves as a parent page providing a high-level overview of the GUI architecture, its major subsystems, and its integration with the core decompilation engine.

For details on the command-line interface, see [Command Line Interface](#4). For information about the underlying decompilation engine, see [Core Decompilation Engine](#2).

## Overview

The GUI application uses a modular hub-and-spoke architecture where `MainWindow` orchestrates various loosely coupled subsystems [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:183-254](). It manages file loading, project files, background workers, code display, user configuration, and navigation states.

**Key Architectural Patterns:**
- **Hub-and-Spoke**: `MainWindow` connects all panels, menus, and actions.
- **Facade Pattern**: `JadxWrapper` and `JadxSettings` provide simplified abstractions over the core decompiler engine and configuration storage [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:1-50](), [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-62]().
- **Event-Driven**: Event dispatching via `JadxGuiEventsImpl` coordinates updates across components [jadx-gui/src/main/java/jadx/gui/events/types/JadxGuiEventsImpl.java:1-30]().

Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:183-254](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:1-50](), [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-62]()

## Main Window and Core Architecture

`MainWindow` acts as the root container and central coordinator [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:183-254](). It sets up the menu structure (`JadxMenuBar`), project tree views (`JTree`), tabbed editors (`TabbedPane`), and background tasks, bridging user interactions directly to the decompiler through `JadxWrapper`.

Title: "MainWindow and Core Architecture Bridge"
```mermaid
graph TB
    subgraph code["Code Entity Space"]
        MW["MainWindow.java"] --> JW["JadxWrapper.java"]
        MW --> MB["JadxMenuBar.java"]
        MW --> TP["TabbedPane.java"]
        MW --> BE["BackgroundExecutor.java"]
        JW --> JD["JadxDecompiler.java"]
    end
```
Sources: [jadx-gui/src/main/java/jadx/gui/ui/MainWindow.java:183-254](), [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java:1-50]()

For details, see [Main Window and Core Architecture](#3.1).

## Settings and Configuration

User configuration is managed by `JadxSettings` and structured via `JadxSettingsData`, persisting preferences across sessions using `JadxConfigAdapter` [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-68](). The `JadxSettingsWindow` provides a graphical tree-based options panel for customizing fonts, decompilation modes, deobfuscation rules, and themes [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:84-156]().

Title: "Settings Flow Code Bridge"
```mermaid
graph LR
    subgraph code["Code Entity Space"]
        JSW["JadxSettingsWindow.java"] -->|updates| JS["JadxSettings.java"]
        JS -->|reads/writes| JSD["JadxSettingsData.java"]
        JSD -->|persists via| JCA["JadxConfigAdapter.java"]
        JS -->|converts to| JA["JadxArgs.java"]
    end
```
Sources: [jadx-gui/src/main/java/jadx/gui/settings/JadxSettings.java:48-141](), [jadx-gui/src/main/java/jadx/gui/settings/ui/JadxSettingsWindow.java:84-156]()

For details, see [Settings and Configuration](#3.2).

## Code Display and Navigation

Decompiled source code, bytecode, and resources are rendered inside `TabbedPane`, which embeds `ContentPanel` and specialized text editor components like `AbstractCodeArea` [jadx-gui/src/main/java/jadx/gui/ui/tab/TabbedPane.java:161](), [jadx-gui/src/main/java/jadx/gui/ui/codearea/AbstractCodeArea.java:134](). `NavigationController` tracks history to allow quick back and forward jumps between references [jadx-gui/src/main/java/jadx/gui/ui/tab/NavigationController.java:59]().

For details, see [Code Display and Navigation](#3.3).

Sources: [jadx-gui/src/main/java/jadx/gui/ui/tab/TabbedPane.java:161](), [jadx-gui/src/main/java/jadx/gui/ui/codearea/AbstractCodeArea.java:134](), [jadx-gui/src/main/java/jadx/gui/ui/tab/NavigationController.java:59]()

## Background Processing and Caching

Heavy operations like asynchronous class loading (`DecompileTask`) and project exports (`ExportTask`) run on `BackgroundExecutor` to maintain UI responsiveness [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:105-110](). Memory and performance are optimized by a multi-tier code cache managed through `CacheManager` [jadx-gui/src/main/java/jadx/gui/cache/manager/CacheManager.java:101]().

For details, see [Background Processing and Caching](#3.4).

Sources: [jadx-gui/src/main/java/jadx/gui/jobs/BackgroundExecutor.java:105-110](), [jadx-gui/src/main/java/jadx/gui/cache/manager/CacheManager.java:101]()

## Internationalization

Multi-language support in the GUI is powered by the `NLS` utility class, which reads localized resource bundles (`Messages_*.properties`) from the `i18n` package [jadx-gui/src/main/java/jadx/gui/utils/NLS.java:1-30](). Supported locales include English, Chinese, German, Spanish, Korean, and Portuguese [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1-10](), [jadx-gui/src/main/resources/i18n/Messages_zh_CN.properties:1-5](), [jadx-gui/src/main/resources/i18n/Messages_de_DE.properties:1-5]().

For details, see [Internationalization](#3.5).

Sources: [jadx-gui/src/main/java/jadx/gui/utils/NLS.java:1-30](), [jadx-gui/src/main/resources/i18n/Messages_en_US.properties:1-10]()

## Search and Dialogs

The search subsystem (`SearchDialog`, `CommonSearchDialog`) indexes code tokens, text, and comments via `TextSearchIndex` for rapid queries [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java:143](). Specialized helper dialogs manage refactoring services (`RenameService`) and connection setups (`ADBDialog`) [jadx-gui/src/main/java/jadx/gui/events/services/RenameService.java:103](), [jadx-gui/src/main/java/jadx/gui/ui/dialog/ADBDialog.java:138]().

For details, see [Search and Dialogs](#3.6).

Sources: [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java:143](), [jadx-gui/src/main/java/jadx/gui/events/services/RenameService.java:103](), [jadx-gui/src/main/java/jadx/gui/ui/dialog/ADBDialog.java:138]()

## Android Device Debugger

The integrated Android Device Debugger connects to real devices or emulators using ADB protocols, coordinating live inspection via `DebugController`, `SmaliDebugger`, and `BreakpointManager` [jadx-gui/src/main/java/jadx/gui/device/debugger/BreakpointManager.java:1-40](). UI components such as `JDebuggerPanel` and `LogcatPanel` present real-time execution states and device logs.

For details, see [Android Device Debugger](#3.7).

Sources: [jadx-gui/src/main/java/jadx/gui/device/debugger/BreakpointManager.java:1-40]()

---

