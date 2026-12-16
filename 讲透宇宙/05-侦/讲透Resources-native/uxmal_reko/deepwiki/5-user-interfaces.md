<!-- source: DeepWiki mcp.deepwiki.com · repo uxmal/reko · page 5 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Expressions/Conversion.cs](src/Core/Expressions/Conversion.cs)
- [src/Core/Loading/ILoader.cs](src/Core/Loading/ILoader.cs)
- [src/Core/Program.cs](src/Core/Program.cs)
- [src/Core/Project.cs](src/Core/Project.cs)
- [src/Core/Serialization/ProjectLoader.cs](src/Core/Serialization/ProjectLoader.cs)
- [src/Core/Serialization/ProjectSaver.cs](src/Core/Serialization/ProjectSaver.cs)
- [src/Core/Serialization/Project_v3.cs](src/Core/Serialization/Project_v3.cs)
- [src/Core/Serialization/Project_v4.cs](src/Core/Serialization/Project_v4.cs)
- [src/Core/Serialization/Project_v5.cs](src/Core/Serialization/Project_v5.cs)
- [src/Core/UserData.cs](src/Core/UserData.cs)
- [src/Decompiler/Decompiler.cs](src/Decompiler/Decompiler.cs)
- [src/Decompiler/Loading/Loader.cs](src/Decompiler/Loading/Loader.cs)
- [src/Drivers/AvaloniaShell/AvaloniaShell.csproj](src/Drivers/AvaloniaShell/AvaloniaShell.csproj)
- [src/Drivers/CmdLine/CmdLineDriver.cs](src/Drivers/CmdLine/CmdLineDriver.cs)
- [src/Drivers/CmdLine/CmdLineListener.cs](src/Drivers/CmdLine/CmdLineListener.cs)
- [src/Environments/SysV/SysV.csproj](src/Environments/SysV/SysV.csproj)
- [src/Environments/Windows/Windows.csproj](src/Environments/Windows/Windows.csproj)
- [src/Gui/Controls/KeyEventArgs.cs](src/Gui/Controls/KeyEventArgs.cs)
- [src/Gui/Forms/IJumpTableDialog.cs](src/Gui/Forms/IJumpTableDialog.cs)
- [src/Gui/Forms/IMainForm.cs](src/Gui/Forms/IMainForm.cs)
- [src/Gui/Forms/ISegmentEditorDialog.cs](src/Gui/Forms/ISegmentEditorDialog.cs)
- [src/Gui/Forms/InitialPageInteractor.cs](src/Gui/Forms/InitialPageInteractor.cs)
- [src/Gui/Forms/MainFormInteractor.cs](src/Gui/Forms/MainFormInteractor.cs)
- [src/Gui/Gui.csproj](src/Gui/Gui.csproj)
- [src/Gui/ICommandTarget.cs](src/Gui/ICommandTarget.cs)
- [src/Gui/Images/info.png](src/Gui/Images/info.png)
- [src/Gui/JumpVectorNavigator.cs](src/Gui/JumpVectorNavigator.cs)
- [src/Gui/Services/IStatusBarService.cs](src/Gui/Services/IStatusBarService.cs)
- [src/Gui/ViewModels/Tools/ProcedureListViewModel.cs](src/Gui/ViewModels/Tools/ProcedureListViewModel.cs)
- [src/Gui/decompiler-menus.xml](src/Gui/decompiler-menus.xml)
- [src/UnitTests/Core/ProgramTests.cs](src/UnitTests/Core/ProgramTests.cs)
- [src/UnitTests/Core/Serialization/ProjectLoaderTests.cs](src/UnitTests/Core/Serialization/ProjectLoaderTests.cs)
- [src/UnitTests/Core/Serialization/ProjectSerializerTests.cs](src/UnitTests/Core/Serialization/ProjectSerializerTests.cs)
- [src/UnitTests/Core/Serialization/SerializedProjectTests.cs](src/UnitTests/Core/Serialization/SerializedProjectTests.cs)
- [src/UnitTests/Gui/Design/ProgramDesignerTests.cs](src/UnitTests/Gui/Design/ProgramDesignerTests.cs)
- [src/UnitTests/Mocks/FakeDecompilerEventListener.cs](src/UnitTests/Mocks/FakeDecompilerEventListener.cs)
- [src/UnitTests/Mocks/FakeStatusBarService.cs](src/UnitTests/Mocks/FakeStatusBarService.cs)
- [src/UnitTests/Mocks/MockFactory.cs](src/UnitTests/Mocks/MockFactory.cs)
- [src/UserInterfaces/AvaloniaUI/App.axaml.cs](src/UserInterfaces/AvaloniaUI/App.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Assets/App.ico](src/UserInterfaces/AvaloniaUI/Assets/App.ico)
- [src/UserInterfaces/AvaloniaUI/AvaloniaUI.csproj](src/UserInterfaces/AvaloniaUI/AvaloniaUI.csproj)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaEventListener.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaEventListener.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaServiceFactory.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaServiceFactory.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaStatusBarService.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaStatusBarService.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaTabControlHostService.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaTabControlHostService.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaUiPreferencesService.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaUiPreferencesService.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/CommandItem.cs](src/UserInterfaces/AvaloniaUI/ViewModels/CommandItem.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/CommandItemAdapter.cs](src/UserInterfaces/AvaloniaUI/ViewModels/CommandItemAdapter.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/DockFactory.cs](src/UserInterfaces/AvaloniaUI/ViewModels/DockFactory.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/Documents/SegmentListViewModel.cs](src/UserInterfaces/AvaloniaUI/ViewModels/Documents/SegmentListViewModel.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/MainViewModel.cs](src/UserInterfaces/AvaloniaUI/ViewModels/MainViewModel.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/MenuStatusSetter.cs](src/UserInterfaces/AvaloniaUI/ViewModels/MenuStatusSetter.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/MenuSystem.cs](src/UserInterfaces/AvaloniaUI/ViewModels/MenuSystem.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Documents/SegmentListView.axaml](src/UserInterfaces/AvaloniaUI/Views/Documents/SegmentListView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/MainView.axaml](src/UserInterfaces/AvaloniaUI/Views/MainView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/MainView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/MainView.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml](src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/DiagnosticsView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/Tools/DiagnosticsView.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml](src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml.cs)
- [src/UserInterfaces/WindowsForms/Controls/CommandMenuItem.cs](src/UserInterfaces/WindowsForms/Controls/CommandMenuItem.cs)
- [src/UserInterfaces/WindowsForms/Controls/MenuStatusSetter.cs](src/UserInterfaces/WindowsForms/Controls/MenuStatusSetter.cs)
- [src/UserInterfaces/WindowsForms/Forms/MainForm.Designer.cs](src/UserInterfaces/WindowsForms/Forms/MainForm.Designer.cs)
- [src/UserInterfaces/WindowsForms/Forms/MainForm.cs](src/UserInterfaces/WindowsForms/Forms/MainForm.cs)
- [src/UserInterfaces/WindowsForms/Forms/MainForm.resx](src/UserInterfaces/WindowsForms/Forms/MainForm.resx)
- [src/UserInterfaces/WindowsForms/Forms/SegmentListViewInteractor.cs](src/UserInterfaces/WindowsForms/Forms/SegmentListViewInteractor.cs)
- [src/UserInterfaces/WindowsForms/ProcedureListService.cs](src/UserInterfaces/WindowsForms/ProcedureListService.cs)
- [src/UserInterfaces/WindowsForms/WindowsDecompilerEventListener.cs](src/UserInterfaces/WindowsForms/WindowsDecompilerEventListener.cs)
- [src/UserInterfaces/WindowsForms/WindowsFormsRegistryService.cs](src/UserInterfaces/WindowsForms/WindowsFormsRegistryService.cs)
- [src/UserInterfaces/WindowsForms/WindowsServiceFactory.cs](src/UserInterfaces/WindowsForms/WindowsServiceFactory.cs)
- [src/tests/Core/SudSaveProject.exp](src/tests/Core/SudSaveProject.exp)
- [src/tests/Core/SudWrite.exp](src/tests/Core/SudWrite.exp)

</details>



This page documents the user interface architecture in the Reko decompiler. It covers the different user interfaces supported by Reko, their architecture, how they interact with the core decompiler engine, and their main components.

## Overview

Reko supports multiple user interfaces that provide different ways to interact with the core decompilation engine:

1.  **Windows GUI** - A feature-rich graphical interface based on Windows Forms.
2.  **Avalonia UI** - A modern, cross-platform UI utilizing the MVVM pattern.
3.  **Command Line Interface (CLI)** - A console-based interface for batch processing and scripting.
4.  **Web Interface** - A browser-based interface for remote interaction.

Each interface interacts with the core `Decompiler` class [src/Decompiler/Decompiler.cs:47-48](), which acts as the main driver for loading, scanning, and analyzing binaries.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["CmdLineDriver"]
        GUI["MainForm (WinForms)"]
        AV["MainViewModel (Avalonia)"]
    end
    
    subgraph "Application Services"
        DS["IDecompilerService"]
        LDR["ILoader"]
        CFG["IConfigurationService"]
        EL["IDecompilerEventListener"]
    end
    
    subgraph "Decompiler Engine"
        DEC["Decompiler"]
    end
    
    CLI --> DS
    GUI --> DS
    AV --> DS
    
    DS --> DEC
    DEC --> LDR
    DEC --> CFG
    DEC --> EL
```

Sources:
- [src/Decompiler/Decompiler.cs:42-154]()
- [src/Drivers/CmdLine/CmdLineDriver.cs:50-73]()
- [src/Gui/Forms/MainFormInteractor.cs:49-138]()

## Service-based Architecture

All user interfaces in Reko use a service-based architecture to interact with the core decompiler. Services are registered with a `ServiceContainer` [src/Drivers/CmdLine/CmdLineDriver.cs:52-70]() and are used to decouple the UI from the core logic.

### Core Services

The following table describes the primary services used across interfaces:

| Service | Interface | Purpose |
|---------|-----------|---------|
| `IDecompilerService` | `IDecompilerService` | Holds the active `Decompiler` instance. |
| `IConfigurationService` | `IConfigurationService` | Manages `reko.config` and plugin discovery. |
| `ILoader` | `ILoader` | Handles loading binaries into `Project` or `Program` objects. |
| `IFileSystemService` | `IFileSystemService` | Provides abstracted file I/O. |
| `IDecompilerEventListener` | `IDecompilerEventListener` | Routes engine events (progress, errors) to the UI. |

Sources:
- [src/Decompiler/Decompiler.cs:58-67]()
- [src/Gui/Forms/MainFormInteractor.cs:154-200]()
- [src/Drivers/CmdLine/CmdLineDriver.cs:52-70]()

## Graphical User Interfaces

Reko provides two primary graphical frontends. For detailed technical information on their implementation, see **[Windows Forms and Avalonia GUI](#5.1)**.

### Windows Forms
The legacy but feature-complete interface. It uses the `MainFormInteractor` [src/Gui/Forms/MainFormInteractor.cs:49-52]() to manage state and communication between the `MainForm` and the decompiler engine. It follows a "Phase" model where the user progresses through `Initial`, `Scanned`, `Analyzed`, and `Final` states [src/Gui/Forms/MainFormInteractor.cs:140-153]().

### Avalonia UI
A cross-platform alternative using the ReactiveUI framework. It relies on `MainViewModel` and a `DockFactory` to provide a flexible, pane-based layout similar to modern IDEs.

Sources:
- [src/Gui/Forms/MainFormInteractor.cs:140-153]()
- [src/UserInterfaces/AvaloniaUI/ViewModels/MainViewModel.cs]()
- [src/UserInterfaces/AvaloniaUI/ViewModels/DockFactory.cs]()

## Command-Line Interface and Scripting

The CLI is driven by the `CmdLineDriver` [src/Drivers/CmdLine/CmdLineDriver.cs:41-42](). It is designed for non-interactive use, automation, and headless environments.

For details on arguments, commands, and the Python scripting integration, see **[Command-Line Interface and Scripting](#5.2)**.

### Execution Flow
The `CmdLineDriver.Execute` method [src/Drivers/CmdLine/CmdLineDriver.cs:88-126]() parses `CmdLineOptions` and dispatches to specific actions:
*   **Decompile**: Invokes the full pipeline via `ldr.Load` and `Decompiler.Decompile` [src/Drivers/CmdLine/CmdLineDriver.cs:181-195]().
*   **Assemble**: Uses `IAssembler` to convert source to binary [src/Drivers/CmdLine/CmdLineDriver.cs:107-109]().
*   **Dump**: Outputs internal metadata or raw information [src/Drivers/CmdLine/CmdLineDriver.cs:110-113]().

Sources:
- [src/Drivers/CmdLine/CmdLineDriver.cs:88-195]()
- [src/Decompiler/Loading/Loader.cs:139-154]()

## Project Serialization

User interfaces interact with the filesystem primarily through Reko Project files (`.dcproject`). These files are serialized versions of the `Project` [src/Core/Project.cs]() class, which aggregates multiple `Program` [src/Core/Program.cs]() objects.

Serialization is handled by:
*   `ProjectLoader`: Deserializes XML into `Project` instances, supporting versions v3, v4, and v5 [src/Core/Serialization/ProjectLoader.cs:144-171]().
*   `ProjectSaver`: Serializes the current state of a `Project` (including user-defined procedures and register values) back to XML [src/Core/Serialization/ProjectSaver.cs:58-82]().

```mermaid
classDiagram
    class Project {
        +List~Program~ Programs
        +TypeLibrary Metadata
    }
    class Program {
        +IMemory Memory
        +IProcessorArchitecture Architecture
        +IPlatform Platform
        +UserData User
    }
    class UserData {
        +List~UserProcedure~ Procedures
        +List~ImageSegment~ Segments
    }
    Project *-- Program
    Program *-- UserData
```

Sources:
- [src/Core/Project.cs]()
- [src/Core/Program.cs:52-121]()
- [src/Core/Serialization/ProjectLoader.cs:157-171]()
- [src/Core/Serialization/ProjectSaver.cs:85-127]()

---

