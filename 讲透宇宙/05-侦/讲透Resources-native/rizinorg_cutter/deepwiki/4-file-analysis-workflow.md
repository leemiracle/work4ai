<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/cutter · page 4 File Analysis Workflow · fetched 2026-11-16 -->

# File Analysis Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user-docs/command-line.rst](docs/source/user-docs/command-line.rst)
- [src/CutterApplication.cpp](src/CutterApplication.cpp)
- [src/common/InitialOptions.h](src/common/InitialOptions.h)
- [src/dialogs/InitialOptionsDialog.cpp](src/dialogs/InitialOptionsDialog.cpp)
- [src/dialogs/InitialOptionsDialog.h](src/dialogs/InitialOptionsDialog.h)
- [src/dialogs/InitialOptionsDialog.ui](src/dialogs/InitialOptionsDialog.ui)
- [src/dialogs/NewFileDialog.cpp](src/dialogs/NewFileDialog.cpp)
- [src/dialogs/NewFileDialog.h](src/dialogs/NewFileDialog.h)

</details>



This document describes the complete workflow for opening, configuring, and analyzing binary files in Cutter. It covers the user interface flow from file selection through initial analysis, explaining the different options available at each stage of the process and how they affect the analysis results.

For information on specific analysis widgets and their usage after a file is loaded, see [Binary Information Widgets](#3.3). For debugging capabilities, see [Debugging Capabilities](#6).

## Overview of the File Analysis Process

The file analysis process in Cutter consists of three main stages:

1. **File Selection** - Choosing a binary file to analyze
2. **Analysis Configuration** - Setting initial options for the analysis
3. **Analysis Execution** - Performing the actual analysis of the binary

Each stage involves specific UI components and options that control the analysis behavior.

```mermaid
flowchart TD
    subgraph "1. File Selection"
        NewFile["New File Dialog"]
        RecentList["Recent Files List"]
        Project["Project Files"]
        DragDrop["Drag and Drop"]
        CmdLine["Command Line"]
    end
    
    subgraph "2. Analysis Configuration"
        InitOpt["Initial Options Dialog"]
        AnalLevel["Analysis Level"]
        ArchCPU["Architecture & CPU"]
        BinOpt["Binary Options"]
        AdvOpt["Advanced Options"]
    end
    
    subgraph "3. Analysis Execution"
        AnalTask["Analysis Task"]
        rizinCore["Rizin Core"]
        AsyncTask["Async Task Manager"]
    end
    
    NewFile --> InitOpt
    RecentList --> InitOpt
    Project --> MainWin
    DragDrop --> InitOpt
    CmdLine --> InitOpt
    
    InitOpt --> AnalTask
    AnalLevel --> AnalTask
    ArchCPU --> AnalTask
    BinOpt --> AnalTask
    AdvOpt --> AnalTask
    
    AnalTask --> rizinCore
    AnalTask --> AsyncTask
    
    AsyncTask --> MainWin["Main Window UI"]
    rizinCore --> MainWin
```

Sources: [src/CutterApplication.cpp:142-152](), [src/dialogs/NewFileDialog.cpp:317-347](), [src/dialogs/InitialOptionsDialog.cpp:352-371]()

## File Selection

The file selection stage is handled by the `NewFileDialog` class, which provides multiple ways to select a file for analysis.

### New File Dialog

When Cutter starts without a file specified on the command line, it displays the New File Dialog, which offers several methods for opening files:

1. **Direct File Selection** - Select a file using the file browser
2. **Recent Files** - Select from a list of recently opened files
3. **Projects** - Open an existing Cutter project
4. **IO Plugins** - Use special IO plugins for opening files
5. **Shellcode** - Input raw shellcode for analysis

```mermaid
classDiagram
    class NewFileDialog {
        +loadFile(filename)
        +loadProject(project)
        +loadShellcode(shellcode, size)
        +fillRecentFilesList()
        +fillProjectsList()
        +fillIOPluginsList()
    }
    
    class MainWindow {
        +openNewFile(options, askOptions)
        +openProject(project)
    }
    
    NewFileDialog --> MainWindow : calls
```

Sources: [src/dialogs/NewFileDialog.cpp:54-82](), [src/dialogs/NewFileDialog.cpp:317-347]()

### File Selection Methods

#### Direct File Selection
Users can click the "Select" button to open a file browser dialog and choose a binary file for analysis.

#### Recent Files
The dialog displays a list of recently opened files with visual icons. Clicking on a recent file loads it, and double-clicking opens it immediately.

#### Projects
Previously saved projects can be loaded directly from the Projects tab.

#### Drag and Drop
Files can also be dragged and dropped onto the Cutter window to open them for analysis.

Sources: [src/dialogs/NewFileDialog.cpp:92-102](), [src/dialogs/NewFileDialog.cpp:213-231]()

## Analysis Configuration

After selecting a file, the `InitialOptionsDialog` is displayed, allowing the user to configure analysis options.

```mermaid
classDiagram
    class InitialOptionsDialog {
        +setupAndStartAnalysis()
        +loadOptions(options)
        +getSelectedArch()
        +getSelectedCPU()
        +getSelectedBits()
        +getSelectedEndianness()
        +getSelectedOS()
        +getSelectedAdvancedAnalCmds()
    }
    
    class InitialOptions {
        +filename: String
        +analysisCmd: List~CommandDescription~
        +arch: String
        +bits: int
        +endian: Endianness
        +loadBinInfo: bool
        +useVA: bool
        +writeEnabled: bool
    }
    
    class AnalysisTask {
        +setOptions(options)
        +run()
    }
    
    InitialOptionsDialog --> InitialOptions : creates
    InitialOptionsDialog --> AnalysisTask : creates
    AnalysisTask --> InitialOptions : uses
```

Sources: [src/dialogs/InitialOptionsDialog.cpp:19-82](), [src/dialogs/InitialOptionsDialog.cpp:297-375]()

### Analysis Levels

The dialog provides a slider to select the analysis level:

| Level | Description | Command | Purpose |
|-------|-------------|---------|---------|
| 0 | No analysis | - | Open file without analysis |
| 1 | Auto Analysis | `aaa` | Standard auto-analysis |
| 2 | Auto Analysis Experimental | `aaaa` | Experimental auto-analysis (more thorough) |
| 3 | Advanced | Custom | Custom analysis commands selected by user |

When "Advanced" is selected, additional checkboxes appear that allow selecting specific analysis commands.

Sources: [src/dialogs/InitialOptionsDialog.cpp:55-75](), [src/dialogs/InitialOptionsDialog.cpp:389-422]()

### Available Analysis Commands

When using the Advanced analysis level, the following commands can be individually selected:

| Command | Description |
|---------|-------------|
| `aa` | Analyze all symbols |
| `aar` | Analyze instructions for references |
| `aac` | Analyze function calls |
| `aab` | Analyze all basic blocks |
| `aao` | Analyze all objc references |
| `avrr` | Recover class information from RTTI |
| `aan` | Autoname functions based on context |
| `aae` | Emulate code to find computed references |
| `aafr` | Analyze all consecutive functions |
| `aaft` | Type and Argument matching analysis |
| `aaT` | Analyze code after trap-sleds |
| `aap` | Analyze function preludes |
| `analysis.jmp.tbl` | Analyze jump tables in switch statements |
| `analysis.pushret` | Analyze PUSH+RET as JMP |
| `analysis.hasnext` | Continue analysis after each function |

Sources: [src/dialogs/InitialOptionsDialog.cpp:55-75]()

### Architecture and CPU Options

The dialog allows specifying the following architecture-related options:

- **Architecture** - The architecture of the binary (e.g., x86, ARM, MIPS)
- **CPU** - Specific CPU model
- **Bits** - 8, 16, 32, or 64-bit
- **Endianness** - Big endian, little endian, or auto-detect
- **Operating System** - The OS the binary targets

The available CPU choices update based on the selected architecture.

Sources: [src/dialogs/InitialOptionsDialog.cpp:107-131](), [src/dialogs/InitialOptionsDialog.cpp:240-281]()

### Binary Loading Options

Additional options for binary loading include:

- **Load in write mode** - Open the file with write permissions
- **Do not load bin information** - Skip loading binary information
- **Use virtual addressing** - Use virtual addresses instead of physical
- **Import demangled symbols** - Apply name demangling to imported symbols
- **Load PDB file** - Load debugging symbols from a PDB file
- **Load script file** - Run a custom Rizin script when loading

Sources: [src/dialogs/InitialOptionsDialog.cpp:297-332]()

### Advanced Options

Advanced options allow more precise control over how the binary is loaded:

- **Load bin offset** - Specify the base offset where the binary header is located
- **Map offset** - Specify where to map the file once loaded
- **Format** - Force a specific binary format plugin

Sources: [src/dialogs/InitialOptionsDialog.cpp:425-434]()

## Analysis Execution

After configuring the analysis options, pressing the "OK" button starts the analysis process.

```mermaid
sequenceDiagram
    participant User
    participant InitOpt as InitialOptionsDialog
    participant AnalTask as AnalysisTask
    participant AsyncMgr as AsyncTaskManager
    participant Core as CutterCore
    participant MainWin as MainWindow
    
    User->>InitOpt: Click "OK"
    InitOpt->>InitOpt: setupAndStartAnalysis()
    InitOpt->>AnalTask: create AnalysisTask
    InitOpt->>AnalTask: setOptions(options)
    InitOpt->>AsyncMgr: start(analysisTask)
    AsyncMgr->>AnalTask: run()
    AnalTask->>Core: openFile(options)
    AnalTask->>Core: performAnalysis(options.analysisCmd)
    AnalTask-->>MainWin: signal: finished
    MainWin->>MainWin: finalizeOpen()
    MainWin-->>User: Display analyzed binary
```

Sources: [src/dialogs/InitialOptionsDialog.cpp:352-375](), [src/dialogs/InitialOptionsDialog.cpp:378-381]()

### Analysis Task Execution

The `AnalysisTask` is executed asynchronously in the background, allowing a progress dialog to be shown during analysis. The process involves:

1. An `AnalysisTask` is created with the configured options
2. The task is started using the `AsyncTaskManager`
3. The task opens the file using the rizin core
4. Analysis commands are executed based on the selected level
5. Upon completion, the UI is updated with the analysis results

Sources: [src/dialogs/InitialOptionsDialog.cpp:352-371]()

## Command Line File Analysis

Cutter supports opening files and configuring analysis through command-line arguments, bypassing the UI dialogs.

### Command Line Options

The following command-line options control file analysis:

| Option | Description |
|--------|-------------|
| `<filename>` | Specify a file to open |
| `-A, --analysis <level>` | Set analysis level (0, 1, or 2) |
| `-a, --arch <arch>` | Set a specific architecture |
| `-b, --bits <bits>` | Set architecture bits |
| `-c, --cpu <cpu>` | Set a specific CPU |
| `-o, --os <os>` | Set a specific operating system |
| `-e, --endian <big\|little>` | Set endianness |
| `-F, --format <name>` | Force a specific file format |
| `-B, --base <addr>` | Load binary at a specific base address |
| `-m, --map <addr>` | Map the binary at a specific address |
| `-i <file>` | Run script file |
| `-p, --project <file>` | Load project file |
| `-w, --writemode` | Open file in write mode |
| `-P, --phymode` | Disable virtual addressing |

When using the `-A` option with a filename, Cutter will automatically open and analyze the file without showing the initial dialogs.

Sources: [src/CutterApplication.cpp:378-594](), [docs/source/user-docs/command-line.rst:1-113]()

### Command Line Analysis Process

```mermaid
flowchart TD
    Start["Application Start"] --> ParseCL["Parse Command Line"]
    ParseCL --> HasFile{"File Specified?"}
    
    HasFile -->|Yes| HasAnalysis{"Analysis Level Specified?"}
    HasFile -->|No| ShowDialog["Show New File Dialog"]
    
    HasAnalysis -->|Yes| OpenFile["Open File with Options"]
    HasAnalysis -->|No| ShowInitOpt["Show Initial Options Dialog"]
    
    ShowDialog --> UserSelectFile["User Selects File"]
    UserSelectFile --> ShowInitOpt
    
    ShowInitOpt --> UserConfigOpt["User Configures Options"]
    UserConfigOpt --> OpenFile
    
    OpenFile --> RunAnalysis["Run Analysis"]
    RunAnalysis --> UpdateUI["Update UI with Results"]
```

Sources: [src/CutterApplication.cpp:141-153](), [src/CutterApplication.cpp:378-594]()

## Typical File Analysis Workflow

Here's a step-by-step walkthrough of the typical file analysis workflow:

1. **Start Cutter** 
   - Either from the application launcher or command line

2. **Select a File**
   - From the New File Dialog by:
     - Clicking "Select" and browsing for a file
     - Selecting a recent file
     - Dragging and dropping a file
     - Entering shellcode

3. **Configure Analysis Options**
   - Choose analysis level
   - Adjust architecture settings if needed
   - Configure advanced options if necessary

4. **Start Analysis**
   - Click "OK" to begin analysis
   - Wait for the analysis to complete (progress shown in a dialog)

5. **Explore the Analyzed Binary**
   - Once analysis completes, the main interface displays with:
     - Disassembly view
     - Functions list
     - Sections list
     - Other relevant binary information

Sources: [src/CutterApplication.cpp:141-153](), [src/dialogs/NewFileDialog.cpp:317-347](), [src/dialogs/InitialOptionsDialog.cpp:352-375]()

## Best Practices

### Analysis Level Selection

- **No Analysis**: Use for very large binaries when you want to manually control what gets analyzed
- **Auto Analysis (aaa)**: Good balance between analysis depth and speed for most binaries
- **Auto Analysis Experimental (aaaa)**: More thorough but slower analysis, useful for complex binaries
- **Advanced**: When you need precise control over which analyses are performed

### Performance Considerations

For large binaries, consider:
- Starting with lower analysis levels and then selectively running additional analysis commands
- Disabling unnecessary analysis features
- Using the command line with specific options to target only needed areas

### Project Files

For complex analysis work that will span multiple sessions:
- After completing initial analysis, save your work as a project file
- Projects save all analysis data, comments, flags, and UI state
- Use the Projects tab in the New File Dialog to quickly resume work

Sources: [src/dialogs/InitialOptionsDialog.cpp:55-75](), [src/dialogs/InitialOptionsDialog.cpp:389-422]()

---

