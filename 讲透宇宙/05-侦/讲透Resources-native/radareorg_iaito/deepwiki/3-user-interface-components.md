<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/iaito · page 3 User Interface Components · fetched 2026-11-16 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)
- [src/widgets/DisassemblyWidget.cpp](src/widgets/DisassemblyWidget.cpp)
- [src/widgets/DisassemblyWidget.h](src/widgets/DisassemblyWidget.h)
- [src/widgets/HexdumpWidget.cpp](src/widgets/HexdumpWidget.cpp)
- [src/widgets/HexdumpWidget.h](src/widgets/HexdumpWidget.h)
- [src/widgets/HexdumpWidget.ui](src/widgets/HexdumpWidget.ui)

</details>



This document provides an overview of iaito's user interface architecture and the main UI components that comprise the graphical reverse engineering environment. It covers the widget system, memory visualization components, analysis views, dialogs, and user interaction mechanisms.

For information about the application core and backend integration, see [Application Core](#2.1). For details about the build system and development setup, see [Build System and Development](#4).

## Overall UI Architecture

The iaito UI is built around a central `MainWindow` that coordinates multiple specialized dock widgets. The architecture follows Qt's dock widget pattern, allowing users to customize layouts by moving, tabbing, and resizing panels.

### Main Window Architecture

```mermaid
graph TB
    subgraph "MainWindow"
        MW[MainWindow<br/>"Central coordinator"]
        TB[mainToolBar<br/>"Main toolbar"]
        VN[VisualNavbar<br/>"Visual navigation"]
        OB[Omnibar<br/>"Command/navigation bar"]
        SB[StatusBar<br/>"Status display"]
    end
    
    subgraph "Memory Widgets"
        HW[HexdumpWidget<br/>"Raw memory view"]
        DW[DisassemblyWidget<br/>"Assembly view"]
        GW[GraphWidget<br/>"Control flow graphs"]
        DeW[DecompilerWidget<br/>"Decompiled code"]
    end
    
    subgraph "Analysis Widgets"
        FW[FunctionsWidget<br/>"Function list"]
        SW[SectionsWidget<br/>"Binary sections"]
        StW[StringsWidget<br/>"String data"]
        IW[ImportsWidget<br/>"Import table"]
        EW[ExportsWidget<br/>"Export table"]
    end
    
    subgraph "Utility Widgets"
        CW[ConsoleWidget<br/>"R2 console"]
        DashW[Dashboard<br/>"Overview panel"]
        SearchW[SearchWidget<br/>"Search interface"]
    end
    
    MW --> TB
    MW --> VN
    MW --> OB
    MW --> SB
    MW --> HW
    MW --> DW
    MW --> GW
    MW --> DeW
    MW --> FW
    MW --> SW
    MW --> StW
    MW --> IW
    MW --> EW
    MW --> CW
    MW --> DashW
    MW --> SearchW
```

Sources: [src/core/MainWindow.cpp:138-310](), [src/core/MainWindow.h:66-355]()

### Widget Registration and Management

The main window manages widgets through a registration system and constructor mapping:

```mermaid
graph LR
    subgraph "Widget Management"
        WTM[widgetTypeToConstructorMap<br/>"Type to constructor mapping"]
        DW_LIST[dockWidgets<br/>"QList&lt;IaitoDockWidget*&gt;"]
        PD[pluginDocks<br/>"Plugin widget list"]
    end
    
    subgraph "Widget Creation"
        GNI[getNewInstance&lt;T&gt;<br/>"Template constructor"]
        AW[addWidget<br/>"Registration method"]
        ANMW[addNewMemoryWidget<br/>"Memory widget factory"]
    end
    
    WTM --> GNI
    GNI --> AW
    AW --> DW_LIST
    ANMW --> DW_LIST
    PD --> DW_LIST
```

Sources: [src/core/MainWindow.cpp:121-125](), [src/core/MainWindow.cpp:174-180](), [src/core/MainWindow.cpp:1060-1061]()

## Widget Hierarchy and Organization

The UI components follow a structured inheritance hierarchy that provides consistent behavior and specialized functionality.

### Base Widget Classes

```mermaid
graph TB
    QDW[QDockWidget<br/>"Qt base class"]
    IDW[IaitoDockWidget<br/>"Base iaito widget"]
    MDW[MemoryDockWidget<br/>"Memory-aware base"]
    LDW[ListDockWidget<br/>"List display base"]
    ADW[AddressableDockWidget<br/>"Address navigation"]
    
    QDW --> IDW
    IDW --> MDW
    IDW --> LDW
    IDW --> ADW
    
    subgraph "Memory Widgets"
        MDW --> HW2[HexdumpWidget]
        MDW --> DW2[DisassemblyWidget]
        MDW --> GW2[GraphWidget]
        MDW --> DeW2[DecompilerWidget]
    end
    
    subgraph "List Widgets"
        LDW --> FW2[FunctionsWidget]
        LDW --> SW2[SectionsWidget]
        LDW --> StW2[StringsWidget]
        LDW --> IW2[ImportsWidget]
    end
    
    subgraph "Other Widgets"
        IDW --> CW2[ConsoleWidget]
        IDW --> DashW2[Dashboard]
        ADW --> SearchW2[SearchWidget]
    end
```

Sources: [src/core/MainWindow.cpp:396-493](), [src/core/MainWindow.h:253-292]()

### Memory Widget Types

Memory widgets provide synchronized views of binary content with different representations:

```mermaid
graph TB
    MWT[MemoryWidgetType<br/>"Enumeration"]
    
    subgraph "Widget Types"
        MWT --> DISASM["Disassembly<br/>'Assembly instructions'"]
        MWT --> HEXDUMP["Hexdump<br/>'Raw memory view'"]
        MWT --> GRAPH["Graph<br/>'Control flow visualization'"]
        MWT --> DECOMP["Decompiler<br/>'High-level code'"]
    end
    
    subgraph "Implementation Classes"
        DISASM --> DW3[DisassemblyWidget<br/>"DisassemblyTextEdit"]
        HEXDUMP --> HW3[HexdumpWidget<br/>"HexWidget"]
        GRAPH --> GW3[GraphWidget<br/>"DisassemblerGraphView"]
        DECOMP --> DeW3[DecompilerWidget<br/>"Decompiler output"]
    end
```

Sources: [src/core/MainWindow.cpp:1008-1014](), [src/core/MainWindow.cpp:1050-1062]()

## Memory Visualization Components

The memory visualization widgets provide different perspectives on the same binary data, synchronized through the `IaitoSeekable` interface.

### HexdumpWidget Structure

The `HexdumpWidget` provides raw memory visualization with multiple analysis tabs:

```mermaid
graph TB
    subgraph "HexdumpWidget"
        HTV[hexTextView<br/>"HexWidget - main hex display"]
        HST[hexSideTab_2<br/>"QTabWidget - analysis panels"]
    end
    
    subgraph "Side Panel Tabs"
        HST --> TAB0["Parsing<br/>'Disassembly interpretation'"]
        HST --> TAB1["Hash<br/>'Cryptographic hashes'"]
        HST --> TAB2["Values<br/>'Data type interpretation'"]
        HST --> TAB3["Format<br/>'Struct interpretation'"]
        HST --> TAB4["Art<br/>'Visual histograms'"]
    end
    
    subgraph "Parsing Controls"
        TAB0 --> PTC[parseTypeComboBox<br/>"Output format"]
        TAB0 --> PAC[parseArchComboBox<br/>"Architecture"]
        TAB0 --> PBC[parseBitsComboBox<br/>"Bit width"]
        TAB0 --> PEC[parseEndianComboBox<br/>"Endianness"]
    end
```

Sources: [src/widgets/HexdumpWidget.ui:35-48](), [src/widgets/HexdumpWidget.ui:68-280](), [src/widgets/HexdumpWidget.cpp:30-226]()

### DisassemblyWidget Architecture

The `DisassemblyWidget` provides assembly instruction view with context menu integration:

```mermaid
graph TB
    subgraph "DisassemblyWidget"
        DSA[mDisasScrollArea<br/>"DisassemblyScrollArea"]
        DTE[mDisasTextEdit<br/>"DisassemblyTextEdit"] 
        DLP[leftPanel<br/>"DisassemblyLeftPanel"]
        DCM[mCtxMenu<br/>"DisassemblyContextMenu"]
    end
    
    subgraph "Text Display"
        DTE --> TB[TextBlocks<br/>"DisassemblyLine data"]
        TB --> TBUD[DisassemblyTextBlockUserData<br/>"Line metadata"]
    end
    
    subgraph "Visual Elements"
        DLP --> ARROWS["Jump arrows<br/>'Control flow visualization'"]
        DLP --> BP["Breakpoint indicators<br/>'Debug markers'"]
    end
    
    subgraph "Context Menu"
        DCM --> EDIT_MENU["Edit submenu<br/>'Instruction modification'"]
        DCM --> SET_MENU["Set As submenu<br/>'Data type conversion'"]
        DCM --> DEBUG_MENU["Debug submenu<br/>'Breakpoints & execution'"]
    end
```

Sources: [src/widgets/DisassemblyWidget.cpp:43-226](), [src/widgets/DisassemblyWidget.h:20-106]()

## Analysis and Information Views

Analysis widgets provide structured views of binary metadata and analysis results.

### Information Widget Categories

```mermaid
graph TB
    subgraph "Binary Structure"
        SECT[SectionsWidget<br/>"Binary sections"]
        SEGM[SegmentsWidget<br/>"Memory segments"] 
        HEAD[HeadersWidget<br/>"File headers"]
    end
    
    subgraph "Symbol Information"
        FUNC[FunctionsWidget<br/>"Function list"]
        SYMS[SymbolsWidget<br/>"Symbol table"]
        IMPS[ImportsWidget<br/>"Import table"]
        EXPS[ExportsWidget<br/>"Export table"]
    end
    
    subgraph "Data Analysis"
        STRS[StringsWidget<br/>"String data"]
        RELS[RelocsWidget<br/>"Relocations"]
        CLSS[ClassesWidget<br/>"Class definitions"]
        TYPS[TypesWidget<br/>"Type information"]
    end
    
    subgraph "Debug Information"
        STACK[StackWidget<br/>"Stack frames"]
        REGS[RegistersWidget<br/>"CPU registers"]
        BREAK[BreakpointWidget<br/>"Breakpoint management"]
        THREADS[ThreadsWidget<br/>"Thread list"]
    end
```

Sources: [src/core/MainWindow.cpp:411-448](), [src/core/MainWindow.h:257-292]()

### Console and Command Interface

The `ConsoleWidget` provides direct access to radare2 commands:

```mermaid
graph LR
    subgraph "ConsoleWidget"
        INPUT[Command Input<br/>"QLineEdit"]
        OUTPUT[Command Output<br/>"QTextEdit"]
        HISTORY[Command History<br/>"Navigation"]
    end
    
    subgraph "Core Integration"
        IC[IaitoCore<br/>"Command execution"]
        R2[radare2<br/>"Backend engine"]
    end
    
    INPUT --> IC
    IC --> R2
    R2 --> OUTPUT
    OUTPUT --> HISTORY
```

Sources: [src/core/MainWindow.cpp:399](), [src/core/MainWindow.cpp:221-222]()

## Dialog Components and User Workflows

Dialog components handle file management, configuration, and specialized analysis tasks.

### Primary Dialog Types

```mermaid
graph TB
    subgraph "File Management"
        NFD[NewFileDialog<br/>"File opening workflow"]
        IOD[InitialOptionsDialog<br/>"Analysis configuration"]
        SPD[SaveProjectDialog<br/>"Project persistence"]
    end
    
    subgraph "Analysis Dialogs"
        XRD[XrefsDialog<br/>"Cross-reference display"]
        EFD[EditFunctionDialog<br/>"Function modification"]
        CFD[CommentsDialog<br/>"Comment management"]
    end
    
    subgraph "Configuration"
        PREF[PreferencesDialog<br/>"Global settings"]
        LM[LayoutManager<br/>"UI layout management"]
        PMGR[PackageManagerDialog<br/>"Plugin management"]
    end
    
    subgraph "Utility Dialogs"
        ABOUT[AboutDialog<br/>"Application info"]
        WELCOME[WelcomeDialog<br/>"First-run setup"]
        FORTUNE[FortuneDialog<br/>"Tips and tricks"]
    end
```

Sources: [src/core/MainWindow.cpp:15-27](), [src/dialogs/NewFileDialog.h](), [src/dialogs/InitialOptionsDialog.h]()

### Dialog Integration Flow

```mermaid
graph TB
    START[Application Start]
    
    START --> NEWFILE{New File?}
    NEWFILE -->|Yes| NFD2[NewFileDialog]
    NEWFILE -->|No| EXISTING[Existing Project]
    
    NFD2 --> IOD2[InitialOptionsDialog]
    IOD2 --> ANALYSIS[Analysis Setup]
    ANALYSIS --> MAIN[MainWindow Display]
    
    EXISTING --> MAIN
    
    subgraph "Runtime Dialogs"
        MAIN --> CTX_MENU[Context Menus]
        MAIN --> PREFS[Preferences]
        MAIN --> XREFS[Cross References]
    end
```

Sources: [src/core/MainWindow.cpp:649-676](), [src/core/MainWindow.cpp:585-621]()

## Context Menus and User Interaction

Context menus provide rich interaction capabilities for different UI components.

### DisassemblyContextMenu Structure

The disassembly context menu provides extensive functionality for code analysis and modification:

```mermaid
graph TB
    subgraph "DisassemblyContextMenu"
        COPY_SECTION["Copy Operations<br/>'actionCopy, actionCopyAddr'"]
        EDIT_SECTION["Edit Operations<br/>'Edit instructions, bytes'"]
        ANALYSIS_SECTION["Analysis Operations<br/>'Comments, functions, flags'"]
        DATA_SECTION["Data Operations<br/>'Set as code/data/string'"]
        DEBUG_SECTION["Debug Operations<br/>'Breakpoints, PC control'"]
    end
    
    subgraph "Dynamic Content"
        SHOW_IN[showInSubmenu<br/>"Show in other widgets"]
        STRUCT_MENU[structureOffsetMenu<br/>"Structure interpretation"]
        RELATIVE_MENU[relativeToMenu<br/>"Relative addressing"]
        PLUGIN_MENU[pluginMenu<br/>"Plugin extensions"]
    end
    
    subgraph "Context Awareness"
        OFFSET[Current Offset<br/>"RVA context"]
        HIGHLIGHT[curHighlightedWord<br/>"Selected text"]
        CANOPY[canCopy<br/>"Selection state"]
    end
    
    COPY_SECTION --> OFFSET
    EDIT_SECTION --> OFFSET
    ANALYSIS_SECTION --> HIGHLIGHT
    DATA_SECTION --> OFFSET
    DEBUG_SECTION --> OFFSET
```

Sources: [src/menus/DisassemblyContextMenu.cpp:23-228](), [src/menus/DisassemblyContextMenu.h:100-298]()

### Context Menu Action Categories

```mermaid
graph TB
    subgraph "Editing Actions"
        EDIT_INST[actionEditInstruction<br/>"Modify assembly"]
        EDIT_BYTES[actionEditBytes<br/>"Modify raw bytes"]
        NOP_INST[actionNopInstruction<br/>"Convert to NOP"]
        JMP_REV[actionJmpReverse<br/>"Reverse jump condition"]
    end
    
    subgraph "Analysis Actions"
        ADD_COMMENT[actionAddComment<br/>"Add/edit comments"]
        RENAME[actionRename<br/>"Rename symbols"]
        ANALYZE_FUNC[actionAnalyzeFunction<br/>"Define function"]
        XREFS[actionXRefs<br/>"Show cross-references"]
    end
    
    subgraph "Data Type Actions"
        SET_CODE[actionSetToCode<br/>"Interpret as code"]
        SET_STRING[actionSetAsString<br/>"Interpret as string"]
        SET_DATA[actionSetToData<br/>"Interpret as data"]
        LINK_TYPE[actionLinkType<br/>"Link to type"]
    end
```

Sources: [src/menus/DisassemblyContextMenu.cpp:386-431](), [src/menus/DisassemblyContextMenu.h:131-213]()

---

