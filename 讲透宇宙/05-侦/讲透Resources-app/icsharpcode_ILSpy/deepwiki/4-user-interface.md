<!-- source: DeepWiki mcp.deepwiki.com · repo icsharpcode/ILSpy · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ILSpy.Tests/Docking/DockWorkspaceTests.cs](ILSpy.Tests/Docking/DockWorkspaceTests.cs)
- [ILSpy.Tests/Docking/DocumentTabContextMenuTests.cs](ILSpy.Tests/Docking/DocumentTabContextMenuTests.cs)
- [ILSpy.Tests/Docking/LayoutPersistenceTests.cs](ILSpy.Tests/Docking/LayoutPersistenceTests.cs)
- [ILSpy.Tests/Docking/SetActiveDockableTests.cs](ILSpy.Tests/Docking/SetActiveDockableTests.cs)
- [ILSpy.Tests/MainWindow/LanguageVersionPersistenceTests.cs](ILSpy.Tests/MainWindow/LanguageVersionPersistenceTests.cs)
- [ILSpy.Tests/MainWindow/MainMenuTests.cs](ILSpy.Tests/MainWindow/MainMenuTests.cs)
- [ILSpy.Tests/MainWindow/MainWindowTests.cs](ILSpy.Tests/MainWindow/MainWindowTests.cs)
- [ILSpy.Tests/MainWindow/StartupBindingErrorTests.cs](ILSpy.Tests/MainWindow/StartupBindingErrorTests.cs)
- [ILSpy.Tests/MainWindow/WindowMenuOpenDocumentsTests.cs](ILSpy.Tests/MainWindow/WindowMenuOpenDocumentsTests.cs)
- [ILSpy.Tests/Resources/IconCompositionTests.cs](ILSpy.Tests/Resources/IconCompositionTests.cs)
- [ILSpy/App.axaml](ILSpy/App.axaml)
- [ILSpy/App.axaml.cs](ILSpy/App.axaml.cs)
- [ILSpy/Assets/Icons/ViewCode.svg](ILSpy/Assets/Icons/ViewCode.svg)
- [ILSpy/Commands/WindowCommands.cs](ILSpy/Commands/WindowCommands.cs)
- [ILSpy/Controls/GrayscaleAwareImage.cs](ILSpy/Controls/GrayscaleAwareImage.cs)
- [ILSpy/Docking/ILSpyDockFactory.cs](ILSpy/Docking/ILSpyDockFactory.cs)
- [ILSpy/Docking/ILSpyDockJson.cs](ILSpy/Docking/ILSpyDockJson.cs)
- [ILSpy/Images.cs](ILSpy/Images.cs)
- [ILSpy/Languages/LanguageService.cs](ILSpy/Languages/LanguageService.cs)
- [ILSpy/Themes/BoolToBrushConverter.cs](ILSpy/Themes/BoolToBrushConverter.cs)
- [ILSpy/Themes/PreviewTabClassBehavior.cs](ILSpy/Themes/PreviewTabClassBehavior.cs)
- [ILSpy/Themes/PreviewTabContextMenuBehavior.cs](ILSpy/Themes/PreviewTabContextMenuBehavior.cs)
- [ILSpy/Themes/PreviewTabFreezeButtonBehavior.cs](ILSpy/Themes/PreviewTabFreezeButtonBehavior.cs)
- [ILSpy/ViewModels/ContentTabPage.cs](ILSpy/ViewModels/ContentTabPage.cs)
- [ILSpy/ViewModels/MainWindowViewModel.cs](ILSpy/ViewModels/MainWindowViewModel.cs)
- [ILSpy/ViewModels/TabPageMenuItem.cs](ILSpy/ViewModels/TabPageMenuItem.cs)
- [ILSpy/ViewModels/ToolPaneModel.cs](ILSpy/ViewModels/ToolPaneModel.cs)
- [ILSpy/Views/MainMenu.axaml.cs](ILSpy/Views/MainMenu.axaml.cs)
- [ILSpy/Views/MainToolBar.axaml](ILSpy/Views/MainToolBar.axaml)
- [ILSpy/Views/MainToolBar.axaml.cs](ILSpy/Views/MainToolBar.axaml.cs)
- [ILSpy/Views/MainWindow.axaml](ILSpy/Views/MainWindow.axaml)
- [ILSpy/Views/MainWindow.axaml.cs](ILSpy/Views/MainWindow.axaml.cs)

</details>



This page provides an overview of the Avalonia-based UI architecture of ILSpy [ILSpy/App.axaml:1-21](). It covers the main application shell, docking system, assembly tree, decompiler text view, and supporting subsystems, linking to child pages for technical details.

## Overview of UI Architecture

ILSpy follows an MVVM pattern paired with a MEF-based composition model using `System.Composition` [ILSpy/App.axaml.cs:42-68](). The top-level UI container is `MainWindow`, bound to `MainWindowViewModel`, which hosts tool panes and document tabs via the `Dock.Avalonia` layout engine [ILSpy/Views/MainWindow.axaml:12-62]().

### UI Component and Class Mapping

```mermaid
graph TD
    subgraph "Application Shell [ILSpy/Views/]"
        MainWindow["MainWindow"]
        MainWindowViewModel["MainWindowViewModel"]
        MainToolBar["MainToolBar"]
    end

    subgraph "Docking Subsystem [ILSpy/Docking/]"
        DockWorkspace["DockWorkspace"]
        ILSpyDockFactory["ILSpyDockFactory"]
        ToolPaneModel["ToolPaneModel"]
        ContentTabPage["ContentTabPage"]
    end

    MainWindow --> MainWindowViewModel
    MainWindowViewModel --> DockWorkspace
    DockWorkspace --> ILSpyDockFactory
    ILSpyDockFactory --> ContentTabPage
    ILSpyDockFactory --> ToolPaneModel
```

Sources:
* [ILSpy/Views/MainWindow.axaml:12-62]()
* [ILSpy/Docking/ILSpyDockFactory.cs:35-49]()
* [ILSpy/ViewModels/ToolPaneModel.cs:44-54]()

## Main Window and Docking Layout

The `MainWindow` class initializes core input routing, command key bindings (such as `Ctrl+R` for analysis and browser navigation pointers), and theme application [ILSpy/Views/MainWindow.axaml.cs:38-86](). Layout persistence is handled by `ILSpyDockFactory`, which serializes the docking tree and ensures tool panes map back to their singleton MEF instances upon reload [ILSpy.Tests/Docking/LayoutPersistenceTests.cs:39-47]().

```mermaid
graph TD
    subgraph "Layout Persistence [ILSpy/Docking/]"
        SaveLayout["ILSpyDockFactory.SaveLayout"]
        LoadLayout["ILSpyDockFactory.LoadLayout"]
        DockWorkspace["DockWorkspace"]
    end

    subgraph "State Management"
        SessionSettings["SettingsService"]
    end

    DockWorkspace --> SaveLayout
    SaveLayout --> SessionSettings
    SessionSettings --> LoadLayout
    LoadLayout --> DockWorkspace
```

Sources:
* [ILSpy/Views/MainWindow.axaml.cs:38-86]()
* [ILSpy.Tests/Docking/LayoutPersistenceTests.cs:39-47]()

## Subsystems and Child Pages

The user interface is partitioned into several major functional areas. Detailed documentation for each subsystem is available on its respective child page:

- **Assembly Tree View**: For details on how the assembly tree is constructed and interacted with using `AssemblyTreeNode`, `AssemblyListTreeNode`, member tree nodes, resource nodes, `SharpTreeView`, `AssemblyTreeModel`, `DockWorkspace`, and `NavigationHistory`, see [Assembly Tree View](#4.1).
- **Decompiled Code Display**: For details on how decompiled code is rendered using `DecompilerTextView`, `AvaloniaEditTextOutput`, `ReferenceSegment`, syntax highlighting, folding, themes, and tooltips, see [Decompiled Code Display](#4.2).
- **Application Flow**: For documentation on application lifecycle, command-line handling, single-instance communication, session settings, assembly list management, options dialogs, and MEF extensibility, see [Application Flow](#4.3).
- **Metadata and PE Viewer**: For documentation on the PE/metadata explorer UI including `MetadataTreeNode`, PE header nodes, metadata tables, filtering, and token navigation, see [Metadata and PE Viewer](#4.4).

Sources:
* [ILSpy/App.axaml:1-21]()
* [ILSpy/Views/MainWindow.axaml:1-64]()

---

