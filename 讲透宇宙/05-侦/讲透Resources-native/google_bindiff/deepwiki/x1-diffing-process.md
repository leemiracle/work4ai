<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · extra page Diffing Process · fetched 2026-11-16 -->

# Diffing Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/config/ThemeConfigItem.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/config/ThemeConfigItem.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/graph/BinDiffGraph.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/graph/BinDiffGraph.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/graph/eventhandlers/GraphLayoutEventHandler.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/graph/eventhandlers/GraphLayoutEventHandler.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DirectoryDiffDialog.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DirectoryDiffDialog.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/viewtabpanel/ViewTabPanelFunctions.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/viewtabpanel/ViewTabPanelFunctions.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/Workspace.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/project/Workspace.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/DiffLoader.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/DiffLoader.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/FunctionDiffViewSaver.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/FunctionDiffViewSaver.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/socketserver/SocketServer.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/socketserver/SocketServer.java)

</details>



This document explains how the BinDiff Java UI initiates and manages binary diffing operations. It covers the interaction between the UI components and the diffing engine, the flow of data through the system, and how results are processed and displayed. For information about the underlying matching algorithms, see [Matching Algorithms](#2.4).

## Overview

The diffing process in BinDiff is the core operation that compares two binary files to identify similarities and differences. The Java UI provides two methods for initiating diffs: single file diffing ("New Diff") and batch diffing ("Directory Diff").

```mermaid
flowchart TD
    subgraph "Diffing Process Overview"
        Start["User initiates diff"] --> Selection["File Selection"]
        Selection --> FilePrep["File Preparation\n(Export or Copy)"]
        FilePrep --> Engine["BinDiff Engine\nExecution"]
        Engine --> Results["Results Processing"]
        Results --> UI["Visualization in UI"]
    end
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:104-160](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java:166-248]()

## Single File Diffing Process

The single file diffing process allows users to compare two specific binary files.

```mermaid
sequenceDiagram
    participant User
    participant TabPanel as "WorkspaceTabPanelFunctions"
    participant NewDiff as "NewDiffImplementation"
    participant DiffProcess as "DiffProcess"
    participant Engine as "BinDiff Engine"
    
    User->>TabPanel: Call newDiff()
    TabPanel->>NewDiff: Create implementation
    
    alt IDA database files
        NewDiff->>NewDiff: exportSingleIdb()
    else BinExport files
        NewDiff->>NewDiff: copyBinExport()
    end
    
    NewDiff->>DiffProcess: startDiffProcess()
    DiffProcess->>Engine: Execute with parameters
    Engine-->>DiffProcess: Return exit code
    DiffProcess-->>NewDiff: Return .BinDiff file path
    NewDiff->>TabPanel: Add diff to workspace
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java:684-716](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java:166-276]()

### Implementation Details

1. **Initiation**
   - The process starts when the user selects "New Diff" in the UI
   - `WorkspaceTabPanelFunctions.newDiff()` creates a dialog for file selection
   - Upon user confirmation, a `NewDiffImplementation` is created and executed

2. **File Preparation**
   - If IDA database files are selected, they're exported to BinExport format:
     ```
     ExportProcess.startExportProcess(idaExe, destinationDirectory, idbFile, targetName);
     ```
   - If BinExport files are already available, they're copied to the destination:
     ```
     ByteStreams.copy(new FileInputStream(binexport), new FileOutputStream(targetBinExport));
     ```

3. **Diff Execution**
   - `DiffProcess.startDiffProcess()` runs the BinDiff engine with appropriate parameters:
     ```
     DiffProcess.startDiffProcess(
         ExternalAppUtils.getBinDiffEngine(),
         primaryBinExportPath,
         secondaryBinExportPath,
         destinationDirectory);
     ```
   - The output file path is generated using `getBinDiffFilename()`

4. **Result Processing**
   - The diff is preloaded using `DiffLoader.preloadDiffMatches()`
   - The diff is added to the workspace with `workspace.addDiff()`

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java:104-248](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:93-160]()

## Directory Diffing Process

The directory diffing process allows batch comparison of multiple file pairs from two directories.

```mermaid
flowchart TD
    subgraph "Directory Diffing Process"
        Start["directoryDiff()"] --> Dialog["DirectoryDiffDialog\nSelect directories & files"]
        Dialog --> Implementation["DirectoryDiffImplementation"]
        Implementation --> Loop["For each file pair"]
        
        Loop --> ExportPrimary["Export primary IDB"]
        ExportPrimary --> ExportSecondary["Export secondary IDB"]
        ExportSecondary --> RunDiff["startDiffProcess()"]
        RunDiff --> AddResult["Add diff to results list"]
        AddResult --> CheckMore{"More pairs?"}
        CheckMore -->|"Yes"| Loop
        CheckMore -->|"No"| PreloadDiffs["Preload diffs"]
        PreloadDiffs --> AddToWorkspace["Add diffs to workspace"]
    end
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java:531-571](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java:106-270]()

### Implementation Details

1. **Initiation**
   - The process begins when `WorkspaceTabPanelFunctions.directoryDiff()` is called
   - A `DirectoryDiffDialog` is shown for directory and file selection
   - A `DirectoryDiffImplementation` is created and executed

2. **Batch Processing**
   - For each selected file pair:
     - Primary and secondary IDB files are exported to BinExport format
     - `DiffProcess.startDiffProcess()` is called
     - The path to the resulting .BinDiff file is stored

3. **Result Collection**
   - After all diffs are complete, each diff is preloaded:
     ```
     DiffMetadata preloadedMatches = DiffLoader.preloadDiffMatches(newMatchesDatabase);
     ```
   - Each diff is added to the workspace:
     ```
     workspace.addDiff(newMatchesDatabase, preloadedMatches, false);
     ```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java:106-308](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DirectoryDiffDialog.java:56-99]()

## Core Diffing Engine Execution

The heart of the diffing process is the execution of the BinDiff engine through the `DiffProcess.startDiffProcess()` method.

```mermaid
sequenceDiagram
    participant Caller
    participant DiffProcess
    participant ProcessBuilder
    participant Process
    participant Engine as "BinDiff Engine"
    
    Caller->>DiffProcess: startDiffProcess(differExe, primaryExport, secondaryExport, outputDir)
    DiffProcess->>ProcessBuilder: Create with arguments
    Note over ProcessBuilder: Configure arguments:<br>--nologo<br>--primary<br>--secondary<br>--output_dir<br>--output_format
    ProcessBuilder->>Process: start()
    Process->>Engine: Execute engine
    Engine-->>Process: Complete with exit code
    Process-->>DiffProcess: waitFor() returns exit code
    DiffProcess->>DiffProcess: handleExitCode(exitCode)
    DiffProcess-->>Caller: Return or throw DifferException
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:104-160]()

### Engine Execution Details

1. **Process Setup**
   ```java
   final ProcessBuilder processBuilder =
       new ProcessBuilder(
           differExe.getPath(),
           "--nologo",
           "--primary=" + primaryExportedName,
           "--secondary=" + secondaryExportedName,
           "--output_dir=" + outputDir.getPath(),
           "--output_format=bin");
   ```

2. **Stream Handling**
   - Stream readers are created to avoid deadlocks:
   ```java
   s1 = new ProcessOutputStreamReader("BinDiff - stdout", diffProcess.getInputStream());
   s2 = new ProcessOutputStreamReader("BinDiff - stderr", diffProcess.getErrorStream());
   ```

3. **Execution and Result Handling**
   - The process is started and monitored:
   ```java
   exitCode = diffProcess.waitFor();
   handleExitCode(exitCode);
   ```
   - If the exit code is non-zero, a `DifferException` is thrown

4. **Path Generation**
   - The output .BinDiff path is generated using:
   ```java
   String diffBinaryPath = DiffProcess.getBinDiffFilename(primaryExportedName, secondaryExportedName);
   ```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:104-160](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:33-92]()

## Loading and Visualizing Diff Results

After the diffing process completes, the results must be loaded and visualized.

```mermaid
flowchart TB
    subgraph "Diff Loading Process"
        Start["loadDiff()"] --> Metadata["Load diff metadata"]
        Metadata --> Matches["Load function matches"]
        Matches --> CallGraphs["Load call graphs"]
        CallGraphs --> FunctionMatches["Set function matches"]
        FunctionMatches --> CallMatches["Set call matches"]
        CallMatches --> UI["Update UI"]
    end
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/DiffLoader.java:174-215]()

### Loading and Visualization Details

1. **Diff Preloading**
   - Basic metadata is loaded from the .BinDiff file:
   ```java
   DiffMetadata preloadedMatches = DiffLoader.preloadDiffMatches(newMatchesDatabase);
   ```

2. **Diff Loading**
   - When a diff is selected, `DiffLoader.loadDiff()` loads the full content:
     - Function matches are loaded from the database
     - Call graphs are loaded from BinExport files
     - Function and call matches are set

3. **Visualization**
   - Call Graph View: Displays function-level matches through `CallGraphViewLoader`
   - Flow Graph View: Shows basic block and instruction matches via `FlowGraphViewLoader`
   - Views are updated to reflect the match information

4. **User Interaction**
   - Users can navigate matches, explore differences, and perform actions like:
     - Manually adding matches
     - Removing matches
     - Saving changes

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/DiffLoader.java:174-599](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java:797-846]()

## Key Components and Their Relationships

The following diagram shows the main components involved in the diffing process and their relationships:

```mermaid
classDiagram
    class WorkspaceTabPanelFunctions {
        +newDiff()
        +directoryDiff()
        +openFlowGraphView()
        +openCallGraphView()
    }
    
    class DiffProcess {
        +startDiffProcess()
        +getBinDiffFilename()
        -handleExitCode()
    }
    
    class NewDiffImplementation {
        -createNewDiff()
        -exportSingleIdb()
        -copyBinExport()
    }
    
    class DirectoryDiffImplementation {
        -directoryDiff()
        -runExpensiveCommand()
    }
    
    class DiffLoader {
        +loadDiff()
        +loadDiffMatches()
        +loadRawCallGraphs()
    }
    
    class Workspace {
        +addDiff()
        +getDiffList()
        +saveWorkspace()
    }
    
    class Diff {
        +isLoaded()
        +getDiffName()
        +getMatchesDatabase()
    }
    
    WorkspaceTabPanelFunctions --> NewDiffImplementation: creates
    WorkspaceTabPanelFunctions --> DirectoryDiffImplementation: creates
    NewDiffImplementation --> DiffProcess: uses
    DirectoryDiffImplementation --> DiffProcess: uses
    WorkspaceTabPanelFunctions --> DiffLoader: uses
    DiffLoader --> Diff: loads
    WorkspaceTabPanelFunctions --> Workspace: manages
    Workspace --> Diff: contains
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java:90-906](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/Workspace.java:33-259]()

## Socket Server Integration

The BinDiff Java UI also supports receiving diffing requests via a socket server, allowing integration with external tools like IDA Pro.

```mermaid
sequenceDiagram
    participant External as "External Tool (e.g. IDA Pro)"
    participant Socket as "SocketServer"
    participant Controller as "WorkspaceTabPanelFunctions"
    participant ViewLoader as "CallGraph/FlowGraphViewLoader"
    
    External->>Socket: Send XML diff request
    Socket->>Socket: Parse request XML
    
    alt Flow Graph Request
        Socket->>Controller: openFunctionDiffView()
    else Call Graph Request
        Socket->>Controller: openCallGraphDiffView()
    end
    
    Controller->>ViewLoader: Create and load view
    ViewLoader-->>Controller: Return loaded view
    Controller-->>Socket: View displayed
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/socketserver/SocketServer.java:43-146](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:287-303]()

## Summary

The diffing process in BinDiff's Java UI coordinates several components:

1. **User Interface**: Provides dialogs for file selection and diff initiation
2. **Implementation Classes**: Handle the details of file preparation and diff execution
3. **Diffing Engine**: Performs the actual binary comparison
4. **Loading System**: Processes the diff results into model objects
5. **Visualization Components**: Present the results to the user

This process enables users to efficiently compare binaries, identify similarities and differences, and analyze changes between versions of software.

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:15-161](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java:47-277](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java:46-308]()

---

