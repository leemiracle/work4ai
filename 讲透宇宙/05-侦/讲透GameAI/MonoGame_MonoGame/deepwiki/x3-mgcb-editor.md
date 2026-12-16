<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · extra page MGCB Editor · fetched 2026-11-12 -->

# MGCB Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Tests/Assets/Projects/Content/Content.mgcb
- Tools/MonoGame.Content.Builder.Editor.Launcher.Bootstrap/MonoGame.Content.Builder.Editor.Launcher.Bootstrap.csproj
- Tools/MonoGame.Content.Builder.Editor.Launcher/MonoGame.Content.Builder.Editor.Launcher.Linux.csproj
- Tools/MonoGame.Content.Builder.Editor.Launcher/MonoGame.Content.Builder.Editor.Launcher.Mac.csproj
- Tools/MonoGame.Content.Builder.Editor.Launcher/MonoGame.Content.Builder.Editor.Launcher.Windows.csproj
- Tools/MonoGame.Content.Builder.Editor/Common/PipelineController.cs
- Tools/MonoGame.Content.Builder.Editor/Common/Util.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/BuildItem.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/DrawInfo.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/ProjectControl.eto.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/PropertyCells/CellBase.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/PropertyCells/CellBool.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/PropertyCells/CellChar.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/PropertyCells/CellCombo.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/PropertyCells/CellNumber.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/PropertyCells/CellText.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/PropertyGridTable.cs
- Tools/MonoGame.Content.Builder.Editor/Controls/PropertyGridTable.eto.cs
- Tools/MonoGame.Content.Builder.Editor/Dialogs/PathDialog.eto.cs
- Tools/MonoGame.Content.Builder.Editor/Icon.icns
- Tools/MonoGame.Content.Builder.Editor/Info.plist
- Tools/MonoGame.Content.Builder.Editor/MainWindow.cs
- Tools/MonoGame.Content.Builder.Editor/MainWindow.eto.cs
- Tools/MonoGame.Content.Builder.Editor/Platform/Mac/Styles.Mac.cs
- Tools/MonoGame.Content.Builder.Editor/Program.cs
- Tools/MonoGame.Content.Builder/BuildContent.cs
- Tools/MonoGame.Content.Builder/CommandLineParser.cs
- Tools/MonoGame.Content.Builder/Program.cs
- Tools/MonoGame.Tools.Tests/StringToColorConverterTests.cs

</details>



## Purpose and Scope
The MGCB Editor (`MonoGame.Content.Builder.Editor`) is the cross-platform graphical user interface for managing, configuring, and building MonoGame content projects (`.mgcb`). Built using the **Eto.Forms** UI abstraction framework, it provides project tree visualization, an asset property inspector, build execution with real-time log output, and integration with content importers and processors. This document covers its structural components, including `PipelineController`, `MainWindow`, the property grid subsystem, and the platform-specific launcher projects.

Sources: `[Tools/MonoGame.Content.Builder.Editor/Program.cs:11-82]()`, `[Tools/MonoGame.Content.Builder.Editor.Launcher/MonoGame.Content.Builder.Editor.Launcher.Mac.csproj:1-25]()`

---

## PipelineController (Core Controller)
The `PipelineController` class (`[Tools/MonoGame.Content.Builder.Editor/Common/PipelineController.cs:19-110]`) acts as the central orchestrator and state machine for the editor, implementing the `IController` interface. It maintains references to the active `PipelineProject` instance, manages selected project items, handles command actions (New, Open, Save, Build), and spawns the underlying content builder processes.

```mermaid
graph TD
    subcode["Code Entity Space"]
    PC["PipelineController<br/>Tools/MonoGame.Content.Builder.Editor/Common/PipelineController.cs"]
    PP["PipelineProject<br/>MonoGame.Content.Builder"]
    IV["IView / MainWindow<br/>Tools/MonoGame.Content.Builder.Editor/MainWindow.cs"]
    
    PC -->|"manages"| PP
    PC -->|"updates"| IV
    IV -->|"triggers events"| PC
```
*Figure 1: PipelineController and its core associations.*

Sources: `[Tools/MonoGame.Content.Builder.Editor/Common/PipelineController.cs:19-110]()`, `[Tools/MonoGame.Content.Builder.Editor/MainWindow.cs:26-72]()`

---

## MainWindow and UI Layout (Eto.Forms Architecture)
`MainWindow` (`[Tools/MonoGame.Content.Builder.Editor/MainWindow.cs:26-72]`) inherits from `Eto.Forms.Form` (or `DynamicLayout` when embedded as an IDE extension) and implements `IView`. It hosts the primary docking pads using Eto `Splitter` controls (`[Tools/MonoGame.Content.Builder.Editor/MainWindow.eto.cs:49-100]()`).

The window layout is structured into three main UI pads:
1. `ProjectControl`: A `TreeGridView`-based control (`[Tools/MonoGame.Content.Builder.Editor/Controls/ProjectControl.eto.cs:13-40]()`) displaying the hierarchical structure of content items, folders, and the project root.
2. `PropertyGridControl`: Hosts the property reflection inspection table for selected assets.
3. `BuildOutput`: Captures and displays real-time compilation logs from the builder process.

```mermaid
graph TD
    subcode["Code Entity Space"]
    MW["MainWindow<br/>Tools/MonoGame.Content.Builder.Editor/MainWindow.cs"]
    PCtrl["ProjectControl<br/>Tools/MonoGame.Content.Builder.Editor/Controls/ProjectControl.eto.cs"]
    PGC["PropertyGridControl<br/>Tools/MonoGame.Content.Builder.Editor/Controls/PropertyGridTable.cs"]
    BO["BuildOutput<br/>Tools/MonoGame.Content.Builder.Editor/Controls/BuildItem.cs"]
    
    MW -->|"contains"| PCtrl
    MW -->|"contains"| PGC
    MW -->|"contains"| BO
```
*Figure 2: MainWindow pad hierarchy.*

Sources: `[Tools/MonoGame.Content.Builder.Editor/MainWindow.cs:26-72]()`, `[Tools/MonoGame.Content.Builder.Editor/MainWindow.eto.cs:49-100]()`, `[Tools/MonoGame.Content.Builder.Editor/Controls/ProjectControl.eto.cs:13-40]()`, `[Tools/MonoGame.Content.Builder.Editor/Controls/BuildItem.cs:7-114]()`

---

## Property Grid Subsystem
The property grid system uses a custom-drawn `PropertyGridTable` (`[Tools/MonoGame.Content.Builder.Editor/Controls/PropertyGridTable.cs:14-47]()`) combined with reflection-mapped property cells derived from `CellBase`. 

### Property Cell Resolution and Data Flow
When project items or the project itself are selected, `PipelineController` notifies the view via `UpdateProperties()` (`[Tools/MonoGame.Content.Builder.Editor/MainWindow.cs:206-209]()`). `PropertyGridTable` dynamically scans the assembly for subclasses of `CellBase` using `CellAttribute` matching to resolve appropriate UI editors (e.g., `CellText`, `CellBool`, `CellNumber`, `CellCombo`) for each object property (`[Tools/MonoGame.Content.Builder.Editor/Controls/PropertyGridTable.cs:37-113]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    SIC["PipelineController.SelectionChanged()<br/>Tools/MonoGame.Content.Builder.Editor/Common/PipelineController.cs"]
    UP["MainWindow.UpdateProperties()<br/>Tools/MonoGame.Content.Builder.Editor/MainWindow.cs"]
    PGT["PropertyGridTable.AddEntry()<br/>Tools/MonoGame.Content.Builder.Editor/Controls/PropertyGridTable.cs"]
    CB["CellBase / CellText / CellBool<br/>Tools/MonoGame.Content.Builder.Editor/Controls/PropertyCells/CellBase.cs"]
    
    SIC -->|"notifies"| UP
    UP -->|"calls SetObjects"| PGT
    PGT -->|"instantiates"| CB
```
*Figure 3: Property inspection and cell resolution data flow.*

Sources: `[Tools/MonoGame.Content.Builder.Editor/MainWindow.cs:206-209]()`, `[Tools/MonoGame.Content.Builder.Editor/Controls/PropertyGridTable.cs:14-113]()`

---

## Launcher Projects and Packaging
The MGCB Editor is packaged as a cross-platform .NET Global Tool using launcher wrapper projects located under `Tools/MonoGame.Content.Builder.Editor.Launcher/`. 

Each platform-specific launcher project (such as `MonoGame.Content.Builder.Editor.Launcher.Mac.csproj` `[Tools/MonoGame.Content.Builder.Editor.Launcher/MonoGame.Content.Builder.Editor.Launcher.Mac.csproj:1-25]()`) configures:
- `<PackAsTool>true</PackAsTool>` to package the application for NuGet distribution.
- `<ToolCommandName>mgcb-editor-mac</ToolCommandName>` (or equivalent per platform).
- Content inclusion rules referencing prebuilt application bundles (`.app` on macOS, binary outputs on Windows and Linux) from `Artifacts/MonoGame.Content.Builder.Editor`.

Sources: `[Tools/MonoGame.Content.Builder.Editor.Launcher/MonoGame.Content.Builder.Editor.Launcher.Mac.csproj:1-25]()`

---

