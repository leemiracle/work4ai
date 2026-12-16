<!-- source: DeepWiki mcp.deepwiki.com · repo CYRUS-STUDIO/ApkToolPlus · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/gradle.xml](.idea/gradle.xml)
- [.idea/vcs.xml](.idea/vcs.xml)
- [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java](app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java](app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java](app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java)
- [app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml](app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml)

</details>



This page covers the JavaFX UI architecture used in ApkToolPlus: the `Activity` base class, the FXML/controller binding pattern, the `ToggleGroup`-based pane switching, and the `TaskManager` async pattern that keeps the UI responsive during long-running APK operations.

For details on what each UI module *does* (the underlying APK operations they invoke), see the module-specific child pages: [ApkTool Module](#5.1), [APK Info Printer](#5.2), and [Settings](#5.3). For the core operation logic itself, see [Core APK Operations](#3).

---

## Architecture Overview

The UI layer is built on JavaFX with an FXML-based MVC pattern. Each screen is divided into two layers:

- A **View class** (e.g. `ApkToolView`) declares `@FXML`-injected controls and wires up `ToggleGroup` logic.
- An **Activity class** (e.g. `ApkToolActivity`) extends the View and provides `@FXML` action handler methods.

Both inherit from the `Activity` base class, which provides shared utilities such as `showToast()` and `Global.toast()`.

**UI Class Hierarchy and FXML Binding**

```mermaid
classDiagram
    class Activity {
        +showToast(msg)
    }
    class ApkToolView {
        +toggleDecompile: ToggleButton
        +toggleRecompile: ToggleButton
        +toggleApkSign: ToggleButton
        +paneDecompile: StackPane
        +paneRecompile: StackPane
        +paneApkSign: StackPane
        +initialize(URL, ResourceBundle)
        #togglePage(flag: Integer)
    }
    class ApkToolActivity {
        -decompileApkList: List~File~
        -recompileApkDir: File
        -signApkList: List~File~
        -isDecompiling: boolean
        -isRecompiling: boolean
        -isSigning: boolean
        +selectDecompileApk()
        +startDecompile()
        +selectRecompileApk()
        +startRecompile()
        +selectSignApk()
        +startApkSignV1()
        +startApkSignV2()
        +installSignApk()
    }
    class ApkInfoPrinterActivity {
        +printApk()
        +onDragOverLinkFile(DragEvent)
        +onDragDroppedHandleFiles(DragEvent)
        -showManifest(file: File)
        -buildMetaDataTree(ApkMeta): String
        +close()
    }

    Activity <|-- ApkToolView
    ApkToolView <|-- ApkToolActivity
    Activity <|-- ApkInfoPrinterActivity
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:1-124](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:1-377](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:1-168]()

---

## FXML/Controller Binding Pattern

Each UI module consists of a paired `.fxml` layout file and a controller class. The `fx:controller` attribute in the FXML root element names the controller class that JavaFX instantiates and injects `@FXML` fields into.

| FXML File | `fx:controller` | Purpose |
|---|---|---|
| `apktool.fxml` | `ApkToolActivity` | Decompile / recompile / sign panes |
| *(apkinfoprinter.fxml)* | `ApkInfoPrinterActivity` | APK metadata and manifest viewer |
| *(settings.fxml)* | `ApkToolSettingsActivity` | Tool paths and keystore configuration |
| *(about.fxml)* | `AboutSettingsActivity` | Blog and GitHub links |

The `apktool.fxml` root element declares the binding:

```
fx:controller="com.linchaolong.apktoolplus.module.apktool.ApkToolActivity"
```

Button `onAction` attributes reference controller methods by name, e.g.:

```
onAction="#selectDecompileApk"
onAction="#startDecompile"
onAction="#openDecompileOut"
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/apktool.fxml:16-127]()

---

## ToggleGroup-Based Pane Switching

The ApkTool module displays three mutually exclusive panes — decompile, recompile, and sign — controlled by a `ToggleGroup`. This pattern is implemented in `ApkToolView.initialize()`.

**ToggleGroup wiring**

```mermaid
flowchart TD
    TG["ToggleGroup"]
    TD["toggleDecompile\nuserData=1"]
    TR["toggleRecompile\nuserData=2"]
    TS["toggleApkSign\nuserData=3"]
    TG --> TD
    TG --> TR
    TG --> TS

    L["selectedToggleProperty\nListener"]
    TG --> L

    L -- "flag=1" --> PD["paneDecompile.setVisible(true)"]
    L -- "flag=2" --> PR["paneRecompile.setVisible(true)"]
    L -- "flag=3" --> PA["paneApkSign.setVisible(true)"]

    L -- "on change" --> HIDE["all panes setVisible(false)"]
    HIDE --> PD
    HIDE --> PR
    HIDE --> PA
```

Each `ToggleButton` stores an integer flag in its `userData`. When the `ToggleGroup`'s selected toggle changes, the listener reads the `userData` integer and calls `togglePage(flag)`, which hides all three `StackPane`s and then sets only the matching one visible.

If the user attempts to deselect all toggles (i.e., `newValue == null`), the listener re-selects the previous toggle via `toggleGroup.selectToggle(oldValue)` to prevent a state where no pane is shown.

On startup, `toggleGroup.selectToggle(toggleDecompile)` defaults to the decompile pane.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:96-122](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:1-30]()

---

## Async Task Pattern (TaskManager + Loading)

All APK operations (decompile, recompile, sign) are long-running. To avoid freezing the JavaFX UI thread, they are dispatched to `TaskManager.get().queue(Runnable)`. A `Loading` indicator is shown on the pane before dispatch and hidden when the task completes.

**Async operation lifecycle**

```mermaid
sequenceDiagram
    participant UI as "JavaFX UI Thread"
    participant TM as "TaskManager.get()"
    participant Core as "ApkToolPlus"

    UI->>UI: "Set isDecompiling = true"
    UI->>UI: "ViewUtils.showLoading(paneDecompile, ..., timeout)"
    UI->>TM: "queue(Runnable)"
    TM-->>Core: "ApkToolPlus.decompile(apk, dir, callback)"
    Core-->>TM: "returns boolean isSuccess"
    TM->>UI: "isDecompiling = false"
    TM->>UI: "ViewUtils.hideLoading(paneDecompile, loading)"
    TM->>UI: "btnOpenDecompileOut.setVisible(true)"
    TM->>UI: "showToast(...)"
```

The guard flags (`isDecompiling`, `isRecompiling`, `isSigning`) prevent double-submission: if a user clicks the action button while an operation is already running, `showToast("正在反编译..")` is displayed and the method returns immediately.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:58-96](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:139-178](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:220-314]()

---

## UI Utility Classes

The following utility classes are used across the UI layer:

| Class | Package | Role |
|---|---|---|
| `FileSelecter` | `com.linchaolong.apktoolplus.ui` | Wraps `FileChooser`; supports single and multi-file dialogs, extension filters, and initial directory |
| `DirectorySelecter` | `com.linchaolong.apktoolplus.ui` | Wraps `DirectoryChooser`; supports initial directory |
| `Loading` | `com.linchaolong.apktoolplus.ui` | Overlay indicator shown on a `Pane` during async operations |
| `DialogPlus` | `com.linchaolong.apktoolplus.ui` | Displays alert dialogs (used in `ApkInfoPrinterActivity` on parse errors) |
| `ViewUtils` | `com.linchaolong.apktoolplus.utils` | Static helpers: `showLoading(Pane, message, timeout)`, `hideLoading(Pane, Loading)` |

`FileSelecter` usage follows a builder pattern:

```
FileSelecter.create(window)
    .setTitle("选择apk（可多选）")
    .addFilter("apk")
    .setInitDir(lastDir)
    .showMultiDialog();
```

`DirectorySelecter` follows the same pattern but calls `showDialog()` and returns a single `File`.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:36-50](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:120-134](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:51-61]()

---

## Module Map

**UI modules and their code entities**

```mermaid
graph TD
    subgraph "JavaFX Entry"
        Main["Main\n(JavaFX Application)"]
    end

    subgraph "ApkTool Module\napktool.fxml"
        ATV["ApkToolView\n@FXML controls\nToggleGroup init"]
        ATA["ApkToolActivity\naction handlers\n(startDecompile, startRecompile,\nstartApkSignV1, startApkSignV2)"]
        ATV --> ATA
    end

    subgraph "ApkInfo Module\napkinfoprinter.fxml"
        AIPA["ApkInfoPrinterActivity\n(printApk, showManifest,\nonDragDroppedHandleFiles)"]
    end

    subgraph "Settings Module\nsettings.fxml"
        ATSA["ApkToolSettingsActivity\n(tool paths, keystore)"]
        ASA["AboutSettingsActivity\n(blog, github)"]
    end

    Main --> ATA
    Main --> AIPA
    Main --> ATSA
    Main --> ASA

    ATA --> ATP["ApkToolPlus\n(core facade)"]
    AIPA --> AParseer["ApkParser\n+ AXMLPrinter"]
    ATSA --> Cfg["Config\n(config.properties)"]
```

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolView.java:1-20](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:1-20](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:1-35]()

---

## Config Persistence for UI State

Each module saves and restores the last-opened directory using `Config.set()` and `Config.getDir()`. This allows file/directory dialogs to open in the same location the user last navigated to.

| Config Key | Module | Used By |
|---|---|---|
| `Config.kLastOpenDecompileDir` | ApkTool | `selectDecompileApk()` |
| `Config.kLastOpenRecompileDir` | ApkTool | `selectRecompileApk()`, `openRecompileOut()` |
| `Config.kLastOpenApkSignDir` | ApkTool | `selectSignApk()`, `openApkSignOut()` |
| `Config.kLastOpenApkInfoDir` | ApkInfo | `printApk()`, `showManifest()` |

See [Config](#2.2) for the full list of configuration keys and the async save mechanism.

Sources: [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:36-49](), [app/src/com/linchaolong/apktoolplus/module/apktool/ApkToolActivity.java:120-133](), [app/src/com/linchaolong/apktoolplus/module/apkinfoprinter/ApkInfoPrinterActivity.java:52-78]()

---

