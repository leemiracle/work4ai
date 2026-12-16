<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 3 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GuiScaler.au3](GuiScaler.au3)
- [UniExtract.au3](UniExtract.au3)
- [def/sgb.ini](def/sgb.ini)
- [def/sim.ini](def/sim.ini)
- [docs/FORMATS.md](docs/FORMATS.md)
- [docs/changelog.txt](docs/changelog.txt)
- [docs/helper_binaries_info.txt](docs/helper_binaries_info.txt)

</details>



This document describes the user interface components and architecture of Universal Extractor 2. It covers the main application window, dialog boxes, status display, tray icon functionality, context menu integration, and accessibility features. For information about the extraction process itself, see [Extraction Process](#2.2). For command-line usage, see [Command-line Interface](#2.3).

## UI Architecture Overview

Universal Extractor 2's user interface is designed to be intuitive and efficient, providing access to the application's extensive extraction capabilities while remaining accessible to users of all levels. The UI is built using AutoIt, with a focus on adaptability for different screen resolutions, languages, and accessibility needs.

### UI Component Architecture

```mermaid
graph TD
    MainUI["Main Window<br>(CreateGUI function)"] --> FileSel["File Selection<br>(filecont, filebut)"]
    MainUI --> DirSel["Directory Selection<br>(dircont, dirbut)"]
    MainUI --> ActionButtons["Action Buttons<br>(GUI_Main_Extract, GUI_Main_Scan)"]
    MainUI --> OptionsUI["Options<br>(GUI_Main_Lock)"]
    
    MainUI --> StatusBox["Status Box<br>(Tray_Statusbox)"]
    MainUI --> TrayIcon["Tray Icon<br>(Tray_Create function)"]
    
    MainUI --> Dialogs["Dialog Windows"]
    
    Dialogs --> PrefsDlg["Preferences<br>(GUI_Prefs)"]
    Dialogs --> BatchDlg["Batch Processing<br>(GUI_Batch_*)"]
    Dialogs --> MethodDlg["Method Selection<br>(GUI_MethodSelectList)"]
    Dialogs --> FirstStartDlg["First Start Assistant<br>(GUI_FirstStart)"]
    Dialogs --> FeedbackDlg["Feedback<br>(GUI_Feedback)"]
    
    MainUI --> CMIntegration["Context Menu Integration<br>(CM_Shells array)"]
```

Sources: [UniExtract.au3:133-194](), [UniExtract.au3:305-318]()

## Main Window

The main window is the primary interface for selecting files and initiating extractions. It provides fields for selecting input files and configuring output locations, along with buttons to start extraction or scanning operations.

### Main Window Layout

```mermaid
graph TD
    subgraph "Main Window"
        FileLabel["File Label"] --> FileInput["File Input Field<br>(filecont)"]
        FileInput --> FileHistory["File History Dropdown"]
        FileInput --> FileBrowse["Browse Button<br>(filebut)"]
        
        DirLabel["Output Directory Label<br>(GUI_Main_Destination_Label)"] --> DirInput["Directory Input Field<br>(dircont)"]
        DirInput --> DirHistory["Directory History Dropdown"]
        DirInput --> DirBrowse["Browse Button<br>(dirbut)"]
        
        LockDir["Lock Directory Checkbox<br>(GUI_Main_Lock)"]
        
        Extract["Extract Button<br>(GUI_Main_Extract)"]
        Scan["Scan Button<br>(GUI_Main_Scan)"]
        
        MenuBar["Menu Bar"]
        MenuBar --> FileMenu["File Menu"]
        MenuBar --> EditMenu["Edit Menu"]
        MenuBar --> HelpMenu["Help Menu"]
    end
```

Sources: [UniExtract.au3:186-188]()

The main window components include:

| Component | Description | Variable |
|-----------|-------------|----------|
| File input field | Text field with dropdown for file history | `$filecont` |
| File browse button | Opens file selection dialog | `$filebut` |
| Directory input field | Text field with dropdown for directory history | `$dircont` |
| Directory browse button | Opens folder selection dialog | `$dirbut` |
| Lock directory checkbox | Keeps the same output directory for sequential extractions | `$GUI_Main_Lock` |
| Extract button | Starts extraction of the selected file | `$GUI_Main_Extract` |
| Scan button | Identifies file type without extraction | `$GUI_Main_Scan` |
| Menu bar | Provides access to additional functions | Multiple menu items |

Sources: [UniExtract.au3:186-188]()

### Menu System

The main window includes a menu bar with several menus:

1. **File Menu**: Options for opening files, directories, and history management
2. **Edit Menu**: Access to preferences and operational settings
3. **Help Menu**: Access to help documentation, about information, and web resources

Sources: [UniExtract.au3:186-188]()

## Status Box

During extraction, a status box is displayed to provide real-time feedback about the ongoing operation:

```mermaid
graph TD
    StatusBox["Status Box<br>(Tray_Statusbox)"] --> TitleBar["Title Bar<br>(File name)"]
    StatusBox --> ProgressIndicator["Progress Indicator<br>(idProgress)"]
    StatusBox --> StatusText["Status Text<br>(Current operation)"]
    StatusBox --> OutputInfo["Output Directory Info<br>(Size, Files count)"]
```

Sources: [UniExtract.au3:146-148](), [UniExtract.au3:183-184]()

The status box includes:
- Progress indicator (percentage or activity indicator)
- Current operation details
- Success or failure messages
- Output directory size information

Key features of the status box:
- Can be configured to hide automatically when a fullscreen application is running ("Game Mode")
- Can be disabled entirely through preferences
- In newer versions, allows clicking through the status box to access windows behind it

Sources: [UniExtract.au3:146-148](), [docs/changelog.txt:31-32](), [docs/changelog.txt:48-49]()

## Dialog Windows

Universal Extractor 2 includes several specialized dialog windows for various functions:

### Preferences Dialog

The preferences dialog allows configuration of application settings, including:

```mermaid
graph TD
    PrefsDialog["Preferences Dialog<br>(GUI_Prefs)"] --> GeneralTab["General Settings"]
    PrefsDialog --> ExtractTab["Extraction Settings"]
    PrefsDialog --> UpdateTab["Update Settings"]
    PrefsDialog --> UITab["Interface Settings"]
    
    GeneralTab --> LangSelect["Language Selection<br>(langselect)"]
    GeneralTab --> HistoryOpt["History Option<br>(historyopt)"]
    
    ExtractTab --> DeleteSrc["Delete Source File<br>(idOptDeleteSourceFile)"]
    ExtractTab --> ExtractVideo["Extract Video Tracks<br>(VideoTrackOpt)"]
    ExtractTab --> WarnExec["Warn Before Executing<br>(idOptWarnExecute)"]
    ExtractTab --> SpaceCheck["Check Free Space<br>(idOptCheckFreeSpace)"]
    
    UITab --> NoTrayIcon["No Tray Icon<br>(idOptNoTrayIcon)"]
    UITab --> NoStatusBox["No Status Box<br>(idOptNoStatusBox)"]
    UITab --> GameMode["Game Mode<br>(idOptGameMode)"]
    UITab --> RememberPos["Remember Window Position<br>(StoreGUIPositionOpt)"]
```

Sources: [UniExtract.au3:187-192](), [docs/changelog.txt:210-211]()

### Batch Processing Interface

The batch processing interface allows extracting multiple files sequentially:

```mermaid
graph TD
    BatchUI["Batch Processing UI<br>(GUI_Batch)"] --> FileList["File Queue List"]
    BatchUI --> AddButton["Add Files Button"]
    BatchUI --> AddDirButton["Add Directory Button"]
    BatchUI --> RemoveButton["Remove Selected Button"]
    BatchUI --> ClearButton["Clear All Button"]
    BatchUI --> StartButton["Start Processing Button"]
```

Files can be added to the batch queue via:
- The batch interface
- Drag and drop operation
- Command-line parameter (`/batch`)
- Context menu with multiple file selection

Sources: [UniExtract.au3:367-369](), [docs/changelog.txt:120-121](), [docs/changelog.txt:298]()

### Method Selection Dialog

When Universal Extractor cannot automatically determine the file type or when multiple extraction methods are available, the Method Selection dialog allows users to manually choose the extraction method.

Sources: [UniExtract.au3:661-681]()

### First Start Assistant

When first launched, Universal Extractor displays a First Start Assistant that guides new users through initial setup:

```mermaid
graph LR
    Step1["Welcome Page"] --> Step2["Privacy Settings"]
    Step2 --> Step3["FFmpeg Download"]
    Step3 --> Step4["Context Menu Setup"]
    Step4 --> Step5["Completion"]
```

Sources: [UniExtract.au3:342-347]()

## Tray Icon and Menu

Universal Extractor 2 includes a system tray icon that provides quick access to common functions:

```mermaid
graph TD
    TrayIcon["Tray Icon<br>(Tray_Create)"] --> TrayMenu["Tray Menu"]
    
    TrayMenu --> ShowHide["Show/Hide Main Window"]
    TrayMenu --> OpenOutDir["Open Output Directory"]
    TrayMenu --> OpenLogDir["Open Log Directory"]
    TrayMenu --> OpenConfFile["Open Configuration File"]
    TrayMenu --> ClearQueue["Clear Batch Queue"]
    TrayMenu --> Exit["Exit Application"]
```

The tray icon can be disabled through preferences if desired.

Sources: [UniExtract.au3:133-136](), [UniExtract.au3:332](), [docs/changelog.txt:23]()

## Context Menu Integration

Universal Extractor 2 can integrate with the Windows Explorer context menu, allowing direct extraction from File Explorer:

```mermaid
graph TD
    ContextMenu["Windows Explorer<br>Context Menu"] --> UniExtractMenu["Universal Extractor Entries<br>(CM_Shells array)"]
    
    UniExtractMenu --> ExtractFiles["Extract Files<br>(uniextract_files)"]
    UniExtractMenu --> ExtractHere["Extract Here<br>(uniextract_here)"]
    UniExtractMenu --> ExtractSub["Extract to Subdirectory<br>(uniextract_sub)"]
    UniExtractMenu --> ExtractLast["Extract to Last Directory<br>(uniextract_last)"]
    UniExtractMenu --> ScanFile["Scan File<br>(uniextract_scan)"]
```

The context menu integration can be configured in two modes:
1. **Simple Menu**: Individual entries directly in the context menu
2. **Cascading Menu**: A Universal Extractor submenu containing extraction options

The integration is managed through the registry keys defined in the variables `$regcurrent` and `$regall`.

Sources: [UniExtract.au3:299-318](), [docs/changelog.txt:294-295]()

## GUI Scaling and Accessibility

Universal Extractor 2 includes comprehensive support for different display configurations and accessibility needs:

### DPI Awareness

The application automatically scales its UI elements based on the system's DPI settings, ensuring correct appearance on high-resolution displays:

```mermaid
graph TD
    DPIChange["DPI Change Event<br>(_GUI_WM_DPICHANGED)"] --> Resize["GUI Resize<br>(_GUI_Resize)"]
    
    Resize --> ScaleControls["Scale Controls<br>(Position, Size)"]
    Resize --> ScaleFonts["Scale Fonts<br>(Size)"]
    Resize --> SpecialHandling["Special Handling<br>(ListView, TreeView)"]
    
    InitialScaling["Initial UI Creation<br>(_GUI_SetResizing)"] --> StoreInfo["Store Original Info<br>(Size, Position, DPI)"]
    
    MonitorChange["Monitor Change<br>(Different DPI)"] --> ReapplyScaling["Reapply Scaling<br>For New DPI"]
```

This functionality is implemented in `GuiScaler.au3`, which handles:
- Initial scaling based on monitor DPI
- Dynamic rescaling when moved between monitors with different DPI
- Proper scaling of all UI elements including fonts and controls
- Special handling for complex controls like ListViews

Sources: [GuiScaler.au3:10-16](), [GuiScaler.au3:50-59](), [UniExtract.au3:64]()

### High Contrast Support

The UI adapts to Windows high contrast mode, ensuring all UI elements remain visible when accessibility features are enabled:

```mermaid
graph TD
    StartUp["Application Start"] --> CheckContrast["Check High Contrast Mode<br>(_IsHighContrastMode)"]
    CheckContrast --> CheckTheme["Check System Theme<br>(_AppsUseLightTheme)"]
    CheckContrast --> AdjustUI["Adjust UI Colors and Contrast"]
```

Sources: [UniExtract.au3:306-307](), [docs/changelog.txt:33-34]()

### Additional Accessibility Features

- Window position and size memory
- Support for right-to-left UI for languages like Arabic and Hebrew
- Adaptable to system themes (light/dark)

Sources: [UniExtract.au3:171-172](), [docs/changelog.txt:271]()

## Localization System

Universal Extractor 2 supports multiple languages through a comprehensive localization system:

```mermaid
graph TD
    LangFiles["Language Files<br>(.ini files in lang directory)"] --> LangLoad["Language Loading<br>(t function)"]
    
    LangLoad --> UIElements["UI Text Elements"]
    
    UIElements --> Labels["Labels & Buttons"]
    UIElements --> Menus["Menu Items"]
    UIElements --> Messages["Dialog Messages"]
    UIElements --> StatusText["Status Messages"]
    
    SystemLang["System Language<br>(_WinAPI_GetLocaleInfo)"] --> LangDetect["Language Detection"]
    LangDetect --> FallbackChain["Fallback Chain<br>(System → _GetOSLanguage → English)"]
```

The application automatically detects the system language on first run and selects the appropriate language file. If no matching language file is found, it falls back to English.

Key aspects of the localization system:
- Language files stored as INI files in the `lang` directory
- Translation function `t()` handles string substitution and formatting
- Default fallback to English if a translation is missing
- Language can be manually selected in preferences dialog

Sources: [UniExtract.au3:84-85](), [UniExtract.au3:557-586](), [UniExtract.au3:725-741](), [UniExtract.au3:776-785]()

## Summary

The Universal Extractor 2 user interface provides a comprehensive and adaptable way to access the application's file extraction capabilities. Its design focuses on usability, accessibility, and integration with the Windows environment, making it suitable for users of all skill levels while providing advanced features for power users.

---

