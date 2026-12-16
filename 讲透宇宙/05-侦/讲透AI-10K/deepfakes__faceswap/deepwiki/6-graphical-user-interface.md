<!-- source: DeepWiki mcp.deepwiki.com · repo deepfakes/faceswap · page 6 Graphical User Interface · fetched 2026-11-19 -->

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/full/lib/git.rst](docs/full/lib/git.rst)
- [lib/git.py](lib/git.py)
- [lib/gui/.cache/themes/default.json](lib/gui/.cache/themes/default.json)
- [lib/gui/analysis/event_reader.py](lib/gui/analysis/event_reader.py)
- [lib/gui/analysis/stats.py](lib/gui/analysis/stats.py)
- [lib/gui/command.py](lib/gui/command.py)
- [lib/gui/control_helper.py](lib/gui/control_helper.py)
- [lib/gui/custom_widgets.py](lib/gui/custom_widgets.py)
- [lib/gui/display.py](lib/gui/display.py)
- [lib/gui/display_analysis.py](lib/gui/display_analysis.py)
- [lib/gui/display_command.py](lib/gui/display_command.py)
- [lib/gui/display_graph.py](lib/gui/display_graph.py)
- [lib/gui/display_page.py](lib/gui/display_page.py)
- [lib/gui/menu.py](lib/gui/menu.py)
- [lib/gui/options.py](lib/gui/options.py)
- [lib/gui/popup_configure.py](lib/gui/popup_configure.py)
- [lib/gui/popup_session.py](lib/gui/popup_session.py)
- [lib/gui/project.py](lib/gui/project.py)
- [lib/gui/theme.py](lib/gui/theme.py)
- [lib/gui/wrapper.py](lib/gui/wrapper.py)
- [lib/keypress.py](lib/keypress.py)
- [lib/logger.py](lib/logger.py)
- [lib/serializer.py](lib/serializer.py)
- [lib/sysinfo.py](lib/sysinfo.py)
- [scripts/gui.py](scripts/gui.py)

</details>



The Faceswap GUI provides a user-friendly interface for interacting with the Faceswap application. It wraps the command-line functionality of Faceswap in an intuitive interface that allows users to configure, execute, and monitor the three main processes of Faceswap: Extract, Train, and Convert. This page describes the architecture and components of the GUI, how they interact, and how the GUI manages process execution.

For information about CLI commands, see [Command Line Interface](#5).

## GUI Architecture Overview

The Faceswap GUI is built using Tkinter, Python's standard GUI toolkit. It follows a layout pattern with several key areas:

```mermaid
graph TB
    subgraph "Main Window Structure"
        Root["FaceswapGui (Root Window)"]
        MenuBar["MainMenuBar"]
        TaskBar["TaskBar (Top Bar)"]
        MainContainer["Main Container (PanedWindow)"]
        StatusBar["StatusBar (Bottom Bar)"]
        
        Root --> MenuBar
        Root --> TaskBar
        Root --> MainContainer
        Root --> StatusBar
        
        MainContainer --> TopContainer["Top Container (PanedWindow)"]
        MainContainer --> BottomContainer["Bottom Container (Frame)"]
        
        TopContainer --> CommandNotebook["Command Notebook (Left Panel)"]
        TopContainer --> DisplayNotebook["Display Notebook (Right Panel)"]
        
        BottomContainer --> ConsoleOut["Console Output"]
    end
```

Sources:
- [scripts/gui.py:52-74]()
- [scripts/gui.py:78-98]()

### Key Components

The GUI consists of several key components that work together:

1. **Main Window (FaceswapGui)**: The root Tkinter window that contains all other elements.
2. **Menu Bar**: Provides access to file operations, settings, and help.
3. **Task Bar**: Quick access to common tasks.
4. **Command Notebook**: Left panel that contains tabs for different Faceswap commands (Extract, Train, Convert, Tools).
5. **Display Notebook**: Right panel that shows outputs, previews, and analysis.
6. **Console Output**: Bottom panel that displays command output.
7. **Status Bar**: Shows current status and progress information.

## Command Notebook

The Command Notebook is the primary interface for configuring and executing Faceswap operations. It's implemented as a ttk.Notebook with tabs for the main Faceswap commands.

```mermaid
graph TD
    subgraph "Command Notebook Structure"
        CommandNotebook["CommandNotebook"]
        CommandNotebook --> ExtractTab["Extract Tab"]
        CommandNotebook --> TrainTab["Train Tab"]
        CommandNotebook --> ConvertTab["Convert Tab"]
        CommandNotebook --> ToolsNotebook["Tools Notebook Tab"]
        
        ToolsNotebook --> EffmpegTab["Effmpeg Tool"]
        ToolsNotebook --> AlignTab["Align Tool"]
        ToolsNotebook --> PreviewTab["Preview Tool"]
        ToolsNotebook --> OtherTools["...Other Tools"]
        
        subgraph "Tab Structure"
            CommandTab["CommandTab"]
            CommandTab --> ControlPanel["ControlPanel (Options)"]
            CommandTab --> Separator["Separator"]
            CommandTab --> ActionFrame["ActionFrame (Buttons)"]
            
            ActionFrame --> GenerateBtn["Generate Button"]
            ActionFrame --> ExecuteBtn["Execute Button"]
        end
    end
```

Sources:
- [lib/gui/command.py:21-68]()
- [lib/gui/command.py:106-112]()
- [lib/gui/command.py:114-151]()
- [lib/gui/command.py:153-200]()

### Control Panels

Each command tab contains a control panel that displays the configuration options for that command. These options are generated from the command-line arguments defined in the CLI modules.

The ControlPanel is a flexible widget that can display various types of options:
- Text entries
- Checkboxes
- Comboboxes
- Radio buttons
- Sliders
- File/directory browsers

```mermaid
graph TD
    subgraph "Control Panel Hierarchy"
        ControlPanel["ControlPanel"]
        ControlPanel --> GroupFrames["Group Frames"]
        GroupFrames --> SubgroupFrames["Subgroup Frames"]
        SubgroupFrames --> Controls["Controls (Entry, Checkbox, etc.)"]
        
        ControlPanel --> InfoHeader["Information Header"]
        ControlPanel --> AutoFillContainer["AutoFillContainer (Column Management)"]
    end
```

Sources:
- [lib/gui/control_helper.py:98-152]()
- [lib/gui/control_helper.py:356-497]()
- [lib/gui/control_helper.py:585-747]()

### Action Frame

Each command tab has an Action Frame that contains buttons to:
1. **Generate**: Output the command-line equivalent to the console
2. **Execute**: Run the configured command

When a command is running, the Execute button changes to a Stop button, allowing users to terminate the process.

Sources:
- [lib/gui/command.py:153-200]()

## Display Notebook

The Display Notebook shows outputs, previews, and analysis. It always contains the Analysis tab and dynamically adds other tabs based on the currently running process.

```mermaid
graph TD
    subgraph "Display Notebook Structure"
        DisplayNotebook["DisplayNotebook"]
        DisplayNotebook --> AnalysisTab["Analysis Tab (Always Present)"]
        DisplayNotebook --> PreviewExtractTab["Preview Extract Tab (When Extracting)"]
        DisplayNotebook --> PreviewTrainTab["Preview Train Tab (When Training)"]
        DisplayNotebook --> GraphDisplayTab["Graph Display Tab (When Training)"]
        
        subgraph "Tab Inheritance"
            DisplayPage["DisplayPage (Base Class)"]
            DisplayPage --> DisplayOptionalPage["DisplayOptionalPage"]
            DisplayOptionalPage --> PreviewExtract["PreviewExtract"]
            DisplayOptionalPage --> PreviewTrain["PreviewTrain"]
            DisplayOptionalPage --> GraphDisplay["GraphDisplay"]
        end
    end
```

Sources:
- [lib/gui/display.py:26-60]()
- [lib/gui/display_page.py:19-63]()
- [lib/gui/display_page.py:66-137]()
- [lib/gui/display_command.py:29-81]()
- [lib/gui/display_command.py:83-164]()
- [lib/gui/display_command.py:166-430]()

### Analysis Tab

The Analysis tab provides statistics and analysis for training sessions. It displays information about:
- Session duration
- Iteration counts
- Training rates
- Loss values

Users can view details for all training sessions and analyze model performance.

```mermaid
graph TD
    subgraph "Analysis Tab Structure"
        Analysis["Analysis Tab"]
        Analysis --> SessionStats["Session Statistics"]
        Analysis --> Options["Options (Load/Save/Clear)"]
        
        SessionStats --> TreeView["Tree View of Sessions"]
        TreeView --> SessionPopup["Session Graph Popup"]
    end
```

Sources:
- [lib/gui/display_analysis.py:26-272]()
- [lib/gui/display_analysis.py:369-512]()
- [lib/gui/popup_session.py:71-321]()

### Preview Tabs

#### Extract/Convert Preview
Shows thumbnails of extracted faces or converted images, updating as the process runs.

#### Training Preview
Displays training preview images showing the model's current output, including optional mask overlay.

Sources:
- [lib/gui/display_command.py:29-81]()
- [lib/gui/display_command.py:83-164]()

### Graph Display

Shows real-time graphs of training loss values, with options to:
- Display raw or smoothed data
- Adjust the display iterations
- Set smoothing amount

Sources:
- [lib/gui/display_command.py:166-430]()
- [lib/gui/display_graph.py:32-119]()

## Process Execution

The GUI uses a wrapper system to execute Faceswap commands as separate processes and capture their output.

```mermaid
graph TB
    subgraph "Process Execution Flow"
        ActionButton["Action Button Click"]
        ActionButton --> TkVar["action_command Trace"]
        TkVar --> ProcessWrapper["ProcessWrapper._action_command()"]
        ProcessWrapper --> BuildArgs["Build Command Arguments"]
        BuildArgs --> FaceswapControl["FaceswapControl.execute_script()"]
        FaceswapControl --> Subprocess["Start Subprocess (Popen)"]
        Subprocess --> StdoutThread["Read Stdout Thread"]
        Subprocess --> StderrThread["Read Stderr Thread"]
        
        StdoutThread --> CaptureOutput["Capture & Format Output"]
        StderrThread --> CaptureOutput
        
        CaptureOutput --> UpdateConsole["Update Console"]
        CaptureOutput --> UpdateStatus["Update Status Bar"]
        CaptureOutput --> TriggerCallbacks["Trigger Callbacks (Preview, Graph)"]
    end
```

Sources:
- [lib/gui/wrapper.py:26-217]()
- [lib/gui/wrapper.py:219-399]()
- [lib/gui/command.py:71-105]()

### ProcessWrapper

The ProcessWrapper class is responsible for:
1. Building command-line arguments for Faceswap scripts
2. Launching the process as a subprocess
3. Updating the GUI based on process output
4. Terminating processes when requested

It creates and manages the FaceswapControl object that directly handles process communication.

Sources:
- [lib/gui/wrapper.py:26-217]()

### FaceswapControl

FaceswapControl handles:
1. Process execution through subprocess.Popen
2. Reading from stdout and stderr in separate threads
3. Capturing and parsing output (loss values, TQDM progress, FFmpeg output)
4. Updating the status bar and GUI elements
5. Terminating processes gracefully or forcefully

Sources:
- [lib/gui/wrapper.py:219-699]()

### Output Capture and Display

Process output is captured from stdout and stderr and:
1. Displayed in the console output area
2. Used to update progress bars
3. Used to update analysis data and graphs
4. Used to trigger preview image updates

Regular expressions are used to parse specific output formats like:
- Loss values during training
- TQDM progress bars
- FFmpeg encoding information

Sources:
- [lib/gui/wrapper.py:296-317]()
- [lib/gui/wrapper.py:424-562]()

## Configuration System

The GUI has a comprehensive configuration system for managing settings, projects, and tasks.

```mermaid
graph TD
    subgraph "Configuration System"
        UserConfig["User Configuration (.faceswap)"]
        ProjectConfig["Project Files (.fsw)"]
        TaskConfig["Task Files (.fst)"]
        
        SettingsDialog["Settings Dialog"]
        SettingsDialog --> UserConfig
        
        ProjectMenu["Project Menu"]
        ProjectMenu --> ProjectConfig
        
        TaskMenu["Task Menu"]
        TaskMenu --> TaskConfig
        
        UserConfig --> GUIBehavior["GUI Behavior"]
        ProjectConfig --> CommandState["Command State (All Tabs)"]
        TaskConfig --> SingleCommand["Single Command State"]
    end
```

Sources:
- [lib/gui/popup_configure.py:32-559]()
- [lib/gui/project.py:14-527]()

### Settings Dialog

The GUI has a settings dialog that allows users to configure global settings, accessed from the "Settings" menu. Settings categories include:
- GUI behavior and appearance
- Default values for commands
- Plugin-specific configurations

Settings are stored in a `.faceswap` configuration file.

Sources:
- [lib/gui/popup_configure.py:110-248]()
- [lib/gui/popup_configure.py:387-559]()
- [lib/gui/menu.py:61-83]()

### Project and Task Management

Projects and tasks can be saved and loaded:
- **Projects** (.fsw files): Save the state of all commands
- **Tasks** (.fst files): Save the state of a single command

This allows users to save their configurations for later use or sharing.

Sources:
- [lib/gui/project.py:14-527]()
- [lib/gui/menu.py:86-152]()

## Menu System

The GUI provides a comprehensive menu system with three main menus:

```mermaid
graph LR
    subgraph "Main Menu Structure"
        MainMenuBar["MainMenuBar"]
        MainMenuBar --> FileMenu["File Menu"]
        MainMenuBar --> SettingsMenu["Settings Menu"]
        MainMenuBar --> HelpMenu["Help Menu"]
        
        FileMenu --> NewProject["New Project"]
        FileMenu --> OpenProject["Open Project"]
        FileMenu --> SaveProject["Save Project"]
        FileMenu --> OpenTask["Open Task"]
        FileMenu --> RecentFiles["Recent Files"]
        
        SettingsMenu --> Configure["Configure Settings"]
        
        HelpMenu --> UpdateCheck["Check for Updates"]
        HelpMenu --> Resources["Resources"]
        HelpMenu --> SystemInfo["System Information"]
    end
```

Sources:
- [lib/gui/menu.py:38-58]()
- [lib/gui/menu.py:86-224]()
- [lib/gui/menu.py:227-423]()

### File Menu

The File menu provides options for:
- Managing projects (New, Open, Save)
- Managing tasks (Open, Save)
- Accessing recently opened files
- Exiting the application

Sources:
- [lib/gui/menu.py:86-224]()

### Settings Menu

The Settings menu provides access to the configuration dialog.

Sources:
- [lib/gui/menu.py:61-83]()

### Help Menu

The Help menu offers:
- Check for updates
- Branch switching
- Access to resources (website, forum, etc.)
- System information display

Sources:
- [lib/gui/menu.py:227-423]()

## GUI Components and Widgets

The GUI uses a mix of standard Tkinter widgets and custom widgets designed specifically for Faceswap.

### Custom Widgets

```mermaid
graph TD
    subgraph "Custom Widgets"
        CustomWidgets["Custom Widgets"]
        
        CustomWidgets --> Tooltip["Tooltip"]
        CustomWidgets --> ContextMenu["ContextMenu"]
        CustomWidgets --> ToggledFrame["ToggledFrame"]
        CustomWidgets --> MultiOption["MultiOption"]
        CustomWidgets --> ConsoleOut["ConsoleOut"]
        CustomWidgets --> StatusBar["StatusBar"]
        
        ToggledFrame --> CollapsiblePanel["Collapsible Panel Widget"]
        MultiOption --> CheckButtonGroup["Multi-selection Checkbox Group"]
    end
```

Sources:
- [lib/gui/custom_widgets.py:19-73]()
- [lib/gui/custom_widgets.py:75-109]()
- [lib/gui/custom_widgets.py:112-251]()
- [lib/gui/custom_widgets.py:254-447]()
- [lib/gui/custom_widgets.py:1077-1219]()

### Control Helpers

The control_helper module provides several classes for building and managing GUI controls:

- **ControlPanelOption**: Defines a control panel option with its data type, default value, etc.
- **ControlPanel**: A container for control panel options with automatic layout
- **AutoFillContainer**: Manages dynamic column layout for control panels

Sources:
- [lib/gui/control_helper.py:99-354]()
- [lib/gui/control_helper.py:356-584]()
- [lib/gui/control_helper.py:585-832]()

## Event Handling and Data Flow

The GUI uses Tkinter's event system and variable tracing to handle user interactions and update the interface. Key flows include:

```mermaid
flowchart TD
    subgraph "GUI Event Flow"
        UserInput["User Input (Button Click, Option Change)"]
        UserInput --> TkVars["TkVars (tk.BooleanVar, tk.StringVar, etc.)"]
        TkVars --> VarTraces["Variable Traces (Callbacks)"]
        VarTraces --> UIUpdate["UI Updates"]
        VarTraces --> CommandExecution["Command Execution"]
        
        ProcessOutput["Process Output"]
        ProcessOutput --> OutputParsing["Output Parsing (RegEx)"]
        OutputParsing --> ConsoleUpdate["Console Update"]
        OutputParsing --> ProgressUpdate["Progress/Status Update"]
        OutputParsing --> PreviewUpdate["Preview Update"]
        OutputParsing --> GraphUpdate["Graph Update"]
    end
```

Sources:
- [lib/gui/wrapper.py:47-73]()
- [lib/gui/display_command.py:93-96]()
- [lib/gui/display_command.py:110-129]()
- [lib/gui/display_command.py:226-271]()

### Variable Tracing

The GUI makes extensive use of Tkinter's variable tracing mechanism to trigger actions when variables change:
- `action_command` for executing commands
- `generate_command` for generating command lines
- `refresh_graph` for updating graphs
- `running_task` for updating UI state when a task starts or stops

Sources:
- [lib/gui/wrapper.py:47-62]()
- [lib/gui/command.py:54-65]()

### Long-Running Tasks

GUI operations that might take significant time are executed in separate threads using the `LongRunningTask` class to prevent the UI from freezing.

Sources:
- [lib/gui/display_analysis.py:184-206]()
- [lib/gui/wrapper.py:563-579]()

## Integration with Core Faceswap Components

The GUI integrates with the core Faceswap components (extract, train, convert) by:
1. Building command-line arguments for each process
2. Executing the appropriate script as a subprocess
3. Capturing and parsing the output
4. Updating the UI with relevant information

```mermaid
flowchart TD
    subgraph "GUI to Core Integration"
        GUI["GUI Interface"]
        GUI --> CommandArgs["Command Arguments Builder"]
        CommandArgs --> ScriptExecution["Script Execution"]
        ScriptExecution --> CoreModules["Core Modules (extract.py, train.py, convert.py)"]
        CoreModules --> Output["Command Output"]
        Output --> OutputParser["Output Parser"]
        OutputParser --> UIUpdates["UI Updates"]
        
        UIUpdates --> Console["Console Output"]
        UIUpdates --> StatusBar["Status Bar"]
        UIUpdates --> Previews["Preview Images"]
        UIUpdates --> Graphs["Training Graphs"]
        UIUpdates --> Analysis["Analysis Data"]
    end
```

Sources:
- [lib/gui/wrapper.py:128-177]()
- [lib/gui/wrapper.py:249-278]()
- [lib/gui/wrapper.py:349-378]()
- [lib/gui/analysis/event_reader.py:40-579]()

## Logging and Error Handling

The GUI includes comprehensive logging and error handling mechanisms:

1. All GUI components use Python's logging system for detailed logs
2. Errors are displayed in the console output
3. Critical errors show popup message boxes
4. The GUI can generate crash reports with system information

Sources:
- [lib/logger.py:29-70]()
- [lib/logger.py:127-259]()
- [lib/sysinfo.py:20-147]()

## Conclusion

The Faceswap GUI provides a comprehensive interface for the Faceswap application, making it accessible to users who prefer a graphical interface over command-line operations. Its modular design allows for flexibility and extensibility, while maintaining a consistent user experience across different Faceswap operations.

The GUI effectively bridges the gap between the user and the underlying Faceswap functionality, providing intuitive controls for configuration, real-time feedback during processing, and detailed analysis of results.

---

