<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 7 Application Controllers · fetched 2026-11-16 -->

# Application Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs](Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs)
- [Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs](Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)

</details>



This page documents the **Diz.Controllers** layer — the orchestration tier that sits between the UI and domain libraries. Controllers receive user intent from views, invoke domain operations, and notify views of resulting state changes.

For details on the domain model that controllers operate on, see [Core Data Model](#3). For the WinForms UI layer that drives these controllers, see [WinForms User Interface](#8). For ROM import workflows triggered through these controllers, see [ROM Import](#7.1). For assembly export, see [Assembly Export](#7.2).

---

## Architectural Position

The controller layer decouples the UI from the domain. Views depend on controller interfaces; controllers depend on domain service interfaces. Neither side needs to know the concrete type of the other.

**Controller layer position in the solution**

```mermaid
graph TD
    UI["Diz.App.Winforms / Diz.App.Eto"]
    Controllers["Diz.Controllers\n(IProjectController / ProjectController)"]
    Domain["Diz.Core / Diz.Cpu.65816 / Diz.LogWriter / Diz.Import"]
    DI["LightInject IoC Container"]

    UI -->|"calls via interface"| Controllers
    Controllers -->|"calls via interface"| Domain
    DI -->|"wires together"| Controllers
    DI -->|"wires together"| UI
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:1-35](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:1-66]()

---

## Interface Hierarchy

`IProjectController` is a composite interface that extends three sub-interfaces, grouping responsibilities by concern.

**IProjectController interface composition**

```mermaid
classDiagram
    class IProjectController {
        +Project Project
        +IProjectView ProjectView
        +event ProjectChangedEvent ProjectChanged
        +OpenProject(filename) bool
        +SaveProject(filename) string
        +ImportRomAndCreateNewProject(romFilename) bool
        +ImportLabelsCsv(labelEditor, replaceAll)
        +SelectOffset(offset, historyArgs)
        +ConfirmSettingsThenExportAssembly() bool
        +ExportAssemblyWithCurrentSettings() bool
        +MarkChanged()
    }

    class ITraceLogImporters {
        +ImportBizHawkCdl(filename)
        +ImportBsnesUsageMap(fileName) long
        +ImportBsnesTraceLogs(fileNames) long
    }

    class IFixInstructionUtils {
        +RescanForInOut() bool
    }

    class IDataUtilities {
        <<defined elsewhere>>
    }

    IProjectController --|> ITraceLogImporters
    IProjectController --|> IFixInstructionUtils
    IProjectController --|> IDataUtilities
```

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:25-95]()

---

## ProjectController: Constructor Dependencies

`ProjectController` is constructed entirely through constructor injection. All dependencies are interfaces or `Func` factories, keeping the class testable and avoiding premature instantiation.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:27-34]()

| Parameter | Type | Role |
|---|---|---|
| `commonGui` | `ICommonGui` | Show confirm/error/warning dialogs without knowing the UI toolkit |
| `fs` | `IFilesystemService` | Filesystem operations (used to validate export path settings) |
| `controllerFactory` | `IControllerFactory` | Creates sub-controllers (ROM import dialog, export settings, large file reader) |
| `projectImporterFactoryCreate` | `Func<ImportRomSettings, IProjectFactoryFromRomImportSettings>` | Lazy factory: builds a project from ROM import settings |
| `projectFileManagerCreate` | `Func<IProjectFileManager>` | Lazy factory: creates a file manager for open/save |
| `progressViewFactoryCreate` | `Func<IProgressView>` | Lazy factory: creates a progress bar view for long-running tasks |

The `Func<>` wrapping defers instantiation to the point of use, which is important for objects that own UI resources.

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:27-56](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:25-65]()

---

## IControllerFactory and IViewFactory

Two autofactory interfaces are resolved by the DI container to produce controllers and views on demand. See [Dependency Injection and Service Registration](#10) for how these are wired.

```mermaid
classDiagram
    class IControllerFactory {
        +GetAssemblyExporterSettingsController() ILogCreatorSettingsEditorController
        +GetImportRomDialogController() IImportRomDialogController
        +GetLargeFileReaderProgressController() ILargeFilesReaderController
    }

    class IViewFactory {
        +GetImportRomView() IImportRomDialogView
        +GetProgressBarView() IProgressView
        +GetExportDisassemblyView() ILogCreatorSettingsEditorView
        +GetLabelEditorView() ILabelEditorView
        +GetMainGridWindowView() IMainGridWindowView
        +GetAboutView() IFormViewer
        +GetRegionEditorView() IRegionListView
    }

    class ProjectController {
        -controllerFactory IControllerFactory
    }

    ProjectController --> IControllerFactory
```

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs:62-78]()

---

## The ProjectChangedEvent System

`ProjectController` exposes `event ProjectChangedEvent ProjectChanged` which fires whenever the project lifecycle changes. Subscribers (typically the main window) react by updating their UI state.

**ProjectChangedEventArgs.ProjectChangedType values:**

| Value | When fired |
|---|---|
| `Opened` | After a project is successfully opened or imported |
| `Saved` | Reserved (not explicitly fired in current code; `OnProjectSaved` on the view is called instead) |
| `Imported` | After a BizHawk CDL import completes |
| `Closing` | Just before a project is set to `null` in `CloseProject` |

The event signature is defined at [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:50-51]() and the invocations are at [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:107-113](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:151-157](), and [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:359-365]().

```mermaid
sequenceDiagram
    participant View as "IProjectView"
    participant PC as "ProjectController"
    participant PM as "IProjectFileManager"

    View->>PC: "OpenProject(filename)"
    PC->>PM: "Open(filename)"
    PM-->>PC: "ProjectOpenResult"
    PC->>PC: "OnProjectOpenSuccess(...)"
    PC-->>View: "ProjectChanged (Opened)"
    PC-->>View: "ProjectView.Project = project"
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:58-113](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:34-51]()

---

## DoLongRunningTask Pattern

Any operation that may take noticeable time is wrapped in `DoLongRunningTask`. This method:

1. Creates an `IProgressView` via the `progressViewFactoryCreate` factory.
2. Passes the task `Action` and a description string to `ProjectView.TaskHandler`.
3. Falls back to calling the task directly if `ProjectView.TaskHandler` is `null`.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:44-56]()

The `IProjectView.TaskHandler` delegate is the seam where the UI decides how to display progress (modal dialog, status bar, etc.) without the controller needing to know the mechanism.

**Operations wrapped in DoLongRunningTask:**

| Method | Description string |
|---|---|
| `OpenProject` | `"Opening {filename}..."` |
| `SaveProject` | `"Saving {filename}..."` |
| `WriteAssemblyOutput` (private) | `"Exporting assembly source code..."` |
| `ImportBsnesUsageMap` | `"Import usage map + fixup flags + rescan IN/Out"` |

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:44-56](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:63-79](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:130-133](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:223-226](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:288-302]()

---

## ICommonGui: Platform-Agnostic Dialogs

`ICommonGui` abstracts the three most common modal interactions so controllers never reference a UI-toolkit type directly.

[Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:110-117]()

| Method | Usage in ProjectController |
|---|---|
| `PromptToConfirmAction(msg)` | Confirm WRAM label normalization; confirm aborting/retrying invalid export settings |
| `ShowError(msg)` | (Available; used in other parts of the codebase) |
| `ShowWarning(msg)` | (Available) |
| `ShowMessage(msg)` | (Available) |

---

## Key Workflows

### Open Project

```mermaid
flowchart TD
    A["OpenProject(filename)"] --> B["DoLongRunningTask"]
    B --> C["CreateProjectFileManager()"]
    C --> D["IProjectFileManager.Open(filename)"]
    D -->|"success"| E["OnProjectOpenSuccess()"]
    D -->|"exception"| F["ProjectView.OnProjectOpenFail(errorMsg)"]
    E --> G["fire ProjectChanged (Opened)"]
    E --> H["ProjectView.Project = project"]
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:58-113]()

---

### ROM Import and New Project

```mermaid
flowchart TD
    A["ImportRomAndCreateNewProject(romFilename)"] --> B["SetupImportController()"]
    B --> C["IControllerFactory.GetImportRomDialogController()"]
    C --> D["IImportRomDialogController.PromptUserForImportOptions(romFilename)"]
    D -->|"null = cancelled"| Z["return false"]
    D -->|"ImportRomSettings"| E["CloseProject()"]
    E --> F["projectImporterFactoryCreate(importSettings)"]
    F --> G["IProjectFactoryFromRomImportSettings.Read()"]
    G --> H["OnProjectOpenSuccess()"]
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:159-187]()

---

### Assembly Export

The export flow has two entry points:

- `ExportAssemblyWithCurrentSettings()` — uses existing `Project.LogWriterSettings`; if invalid, falls back to `ConfirmSettingsThenExportAssembly()`.
- `ConfirmSettingsThenExportAssembly()` — shows the settings editor in a loop until settings are valid or the user aborts.

```mermaid
flowchart TD
    A["ExportAssemblyWithCurrentSettings()"] --> B{"WriteAssemblyOutputIfSettingsValid()"}
    B -->|"valid"| C["WriteAssemblyOutput()"]
    B -->|"invalid"| D["ConfirmSettingsThenExportAssembly()"]
    D --> E["ShowSettingsEditorUntilValid()"]
    E --> F["IControllerFactory.GetAssemblyExporterSettingsController()"]
    F --> G["ILogCreatorSettingsEditorController.PromptSetupAndValidateExportSettings()"]
    G -->|"invalid, user continues"| E
    G -->|"valid"| H["WriteAssemblyOutputIfSettingsValid(newSettings)"]
    H --> I["UpdateExportSettings()"]
    I --> J["SaveProject(...)"]
    J --> C
    C --> K["LogCreator.CreateLog()"]
    K --> L["ProjectView.OnExportFinished(result)"]
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:371-451]()

---

### Trace Log and CDL Import

`ProjectController` implements `ITraceLogImporters` with three methods. Each delegates to a domain-layer importer class and calls `MarkChanged()` if bytes were modified.

| Method | Importer class | Notes |
|---|---|---|
| `ImportBizHawkCdl` | `BizHawkCdlImporter.Import(...)` | Static import; fires `ProjectChanged (Imported)` |
| `ImportBsnesTraceLogs` | `BsnesTraceLogImporter` | Text-format; uses `ILargeFilesReaderController` for progress |
| `ImportBsnesTraceLogsBinary` | `BsnesTraceLogImporter` | Binary 22-byte packet format; reads files directly |
| `ImportBsnesUsageMap` | `BsnesUsageMapImporter` | Runs `FixMisalignedFlags` + `RescanForInOut` as cleanup |

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:147-352]()

---

## IProjectView Contract

`ProjectController` interacts back with the UI through `IProjectView`. The controller holds a reference via `ProjectView { get; set; }`.

Relevant callbacks on `IProjectView` that `ProjectController` calls:

| Callback | Triggered by |
|---|---|
| `OnProjectOpenFail(errorMsg)` | `OpenProject` on exception |
| `OnProjectOpenWarnings(warnings)` | `OpenProject` when warnings list is non-empty |
| `OnProjectSaved()` | `SaveProject` on success |
| `OnExportFinished(result)` | `WriteAssemblyOutput` after `LogCreator.CreateLog()` |
| `SelectOffset(offset, historyArgs)` | `SelectOffset` delegation |
| `AskToSelectNewRomFilename(...)` | ROM re-link prompt during file open |
| `TaskHandler(task, description, progressView)` | Inside `DoLongRunningTask` |

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:44-56](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:81-93](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:121-145](), [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:207-227]()

---

## Utility Operations on Project Data

Several smaller methods delegate directly to the domain (`ISnesData` via `Project.Data.GetSnesApi()`):

| Method | Domain call | Side-effect |
|---|---|---|
| `FixMisalignedFlags()` | `ISnesData.FixMisalignedFlags()` | Calls `MarkChanged()` if count > 0 |
| `RescanForInOut()` | `ISnesData.RescanInOutPoints()` | Always calls `MarkChanged()` |
| `NormalizeWramLabels()` | `ISnesData.NormalizeWramLabels()` | Prompts via `ICommonGui` first |
| `MarkChanged()` | Sets `Project.Session.UnsavedChanges = true` | Tracks unsaved state |
| `UpdateExportSettings(settings)` | Sets `Project.LogWriterSettings` | Sets `UnsavedChanges` if settings differ |

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:243-308]()

---

