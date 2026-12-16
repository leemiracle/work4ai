<!-- source: DeepWiki mcp.deepwiki.com · repo deathmarine/Luyten · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/resources/Luyten.png](src/resources/Luyten.png)
- [src/us/deathmarine/luyten/JFontChooser.java](src/us/deathmarine/luyten/JFontChooser.java)
- [src/us/deathmarine/luyten/MainMenuBar.java](src/us/deathmarine/luyten/MainMenuBar.java)
- [src/us/deathmarine/luyten/MainWindow.java](src/us/deathmarine/luyten/MainWindow.java)
- [src/us/deathmarine/luyten/OpenFile.java](src/us/deathmarine/luyten/OpenFile.java)

</details>



## Purpose and Scope

This document provides a detailed overview of the Luyten decompiler's user interface components and their interactions. It covers the main application window, menu system, file display mechanisms, search functionality, and dialog boxes. For information about the decompilation process itself, see [Decompilation](#5), and for details about configuration settings, see [Configuration](#7).

## UI Architecture Overview

The Luyten decompiler features a modern Java Swing interface with a multi-document interface (MDI) design, allowing users to view multiple decompiled files simultaneously through a tabbed interface.

```mermaid
flowchart TD
    User(("User"))
    
    subgraph "Luyten UI"
        MW["MainWindow"]
        MMB["MainMenuBar"]
        JTP["JTabbedPane"]
        OpenFiles["OpenFile instances"]
        Dialogs["Dialog Boxes"]
        
        MW --> MMB
        MW --> JTP
        JTP --> OpenFiles
        MW --> Dialogs
    end
    
    User -- "Interacts with" --> MW
    
    subgraph "External Components"
        RSyntaxTextArea["RSyntaxTextArea"]
        DecompilerCore["Decompiler Core"]
    end
    
    OpenFiles -- "Uses" --> RSyntaxTextArea
    MW -- "Calls" --> DecompilerCore
```

The UI is built around several key components:
- `MainWindow`: The primary container and entry point for user interaction
- `MainMenuBar`: Provides access to all application functions
- `OpenFile`: Handles the display of decompiled code with syntax highlighting
- Various dialog boxes for specific functions (find, font selection, etc.)

Sources: [src/us/deathmarine/luyten/MainWindow.java:30-135](), [src/us/deathmarine/luyten/MainMenuBar.java:45-77]()

## Main Window

The `MainWindow` class serves as the application's primary container, managing the overall layout and coordination between components.

```mermaid
classDiagram
    class MainWindow {
        -JProgressBar bar
        -JLabel label
        -FindBox findBox
        -FindAllBox findAllBox
        -ConfigSaver configSaver
        -JTabbedPane jarsTabbedPane
        -Map~String, Model~ jarModels
        -MainMenuBar mainMenuBar
        +onOpenFileMenu()
        +loadNewFile(File)
        +onCloseFileMenu()
        +onSaveAsMenu()
        +onSaveAllMenu()
        +onFindMenu()
        +onFindAllMenu()
    }
```

Key features of the main window include:
- A tabbed interface (`jarsTabbedPane`) that allows multiple files to be open simultaneously
- Status bar with progress indicator for long-running operations
- Support for drag-and-drop file opening
- Management of file loading, closing, and saving operations

The main window initializes with either a default empty tab or a file specified from the command line. When a JAR or class file is loaded, a new tab is created to display its content.

Sources: [src/us/deathmarine/luyten/MainWindow.java:49-142](), [src/us/deathmarine/luyten/MainWindow.java:160-194]()

## Menu System

The menu system is implemented through the `MainMenuBar` class, providing access to all application functionality through a hierarchical menu structure.

```mermaid
flowchart TD
    subgraph "MainMenuBar"
        direction LR
        FileMenu["File Menu"]
        EditMenu["Edit Menu"]
        ThemesMenu["Themes Menu"]
        OperationMenu["Operation Menu"]
        SettingsMenu["Settings Menu"]
        HelpMenu["Help Menu"]
    end
    
    FileMenu --> Open["Open File"]
    FileMenu --> Close["Close File"]
    FileMenu --> Save["Save As..."]
    FileMenu --> SaveAll["Save All..."]
    FileMenu --> Recent["Recent Files"]
    FileMenu --> Exit["Exit"]
    
    EditMenu --> Cut["Cut"]
    EditMenu --> Copy["Copy"]
    EditMenu --> Paste["Paste"]
    EditMenu --> SelectAll["Select All"]
    EditMenu --> Find["Find..."]
    EditMenu --> FindNext["Find Next"]
    EditMenu --> FindPrev["Find Previous"]
    EditMenu --> FindAll["Find All"]
    
    ThemesMenu --> Default["Default Theme"]
    ThemesMenu --> DefaultAlt["Default-Alt Theme"]
    ThemesMenu --> Dark["Dark Theme"]
    ThemesMenu --> Eclipse["Eclipse Theme"]
    ThemesMenu --> VS["Visual Studio Theme"]
    ThemesMenu --> IntelliJ["IntelliJ Theme"]
    
    OperationMenu --> PackageExplorer["Package Explorer Style"]
    OperationMenu --> FilterInner["Filter Out Inner Class Entries"]
    OperationMenu --> SingleClick["Single Click Open"]
    OperationMenu --> ExitByEsc["Exit By Esc"]
    
    SettingsMenu --> DecompilerOptions["Decompiler Options"]
    SettingsMenu --> Languages["Output Languages"]
    
    HelpMenu --> Legal["Legal"]
    HelpMenu --> Debug["Debug"]
    HelpMenu --> About["About"]
```

The menu system is constructed lazily in a background thread to improve application startup time. Each menu provides a specific category of functionality:

1. **File Menu**: File operations (open, close, save)
2. **Edit Menu**: Text editing and search functions
3. **Themes Menu**: UI theme selection
4. **Operation Menu**: Tree view and UI behavior settings
5. **Settings Menu**: Decompiler configuration options
6. **Help Menu**: Information and documentation

The menus are highly configurable, with options that can be enabled or disabled based on the current application state and user preferences.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:74-141](), [src/us/deathmarine/luyten/MainMenuBar.java:179-262](), [src/us/deathmarine/luyten/MainMenuBar.java:345-376]()

## File Display

The `OpenFile` class is responsible for displaying decompiled code with syntax highlighting and navigation capabilities.

```mermaid
classDiagram
    class OpenFile {
        -RSyntaxTextArea textArea
        -RTextScrollPane scrollPane
        -String name
        -String path
        -LinkProvider linkProvider
        -TreeMap selectionToUniqueStrTreeMap
        -Map isNavigableCache
        -Map readableLinksCache
        +setContent(String)
        +decompile()
        +enableLinks()
        +onNavigationClicked(String)
    }
```

Key features of the file display include:

1. **Syntax Highlighting**: Uses `RSyntaxTextArea` to provide syntax highlighting for various file types, not just Java code
2. **Navigation Links**: Enables clicking on identifiers to navigate to their definitions
3. **Font Customization**: Allows changing the font and size through a context menu
4. **Multiple File Type Support**: Can display and highlight syntax for various file types including Java, XML, HTML, CSS, JavaScript, etc.
5. **Scrolling with Position Memory**: Remembers scroll position when switching between files

The class implements sophisticated hyperlinking functionality that allows users to navigate through code by Ctrl+clicking on identifiers. It maintains caches of navigation links for performance and provides visual feedback when hovering over navigable elements.

Sources: [src/us/deathmarine/luyten/OpenFile.java:49-150](), [src/us/deathmarine/luyten/OpenFile.java:195-223]()

## Font Selection

Luyten provides a dedicated font chooser dialog to customize the text display.

```mermaid
flowchart TD
    JFontChooser["JFontChooser"]
    FamilyPanel["Font Family Panel"]
    StylePanel["Font Style Panel"]
    SizePanel["Font Size Panel"]
    SamplePanel["Sample Panel"]
    
    JFontChooser --> FamilyPanel
    JFontChooser --> StylePanel
    JFontChooser --> SizePanel
    JFontChooser --> SamplePanel
    
    FamilyPanel --> FamilyList["JList of Font Families"]
    StylePanel --> StyleList["JList of Styles\n(Plain, Bold, Italic, BoldItalic)"]
    SizePanel --> SizeList["JList of Font Sizes"]
    SamplePanel --> SampleText["Sample Text Display"]
```

The `JFontChooser` provides an intuitive interface for selecting fonts:
- Font family selection from all system-installed fonts
- Style selection (Plain, Bold, Italic, Bold+Italic)
- Size selection with common preset sizes
- Live preview of the selected font

This component is accessible through the context menu of the code display area, allowing users to customize the reading experience to their preferences.

Sources: [src/us/deathmarine/luyten/JFontChooser.java:51-771](), [src/us/deathmarine/luyten/OpenFile.java:156-170]()

## Search Functionality

Luyten offers comprehensive search capabilities through dedicated dialog boxes.

```mermaid
flowchart TD
    MainWindow["MainWindow"] --> FindBox["FindBox"]
    MainWindow --> FindAllBox["FindAllBox"]
    
    FindBox --> TextArea["Current RSyntaxTextArea"]
    FindAllBox --> AllModels["All Open Models"]
    
    FindBox -- "Find Next" --> NextMatch["Navigate to Next Match"]
    FindBox -- "Find Previous" --> PrevMatch["Navigate to Previous Match"]
    
    FindAllBox -- "Search Results" --> ResultsList["List of Matches"]
    ResultsList -- "Select Result" --> OpenMatch["Open File & Navigate to Match"]
```

The search functionality includes:

1. **Find in Current File**: Accessible through Edit menu or Ctrl+F keyboard shortcut
2. **Find Next/Previous**: Navigate through matches with F3/Shift+F3
3. **Find All**: Search across all open files with Ctrl+G

Both find dialogs are modal windows that automatically hide when the main window regains focus, providing a clean interface while maintaining search state.

Sources: [src/us/deathmarine/luyten/MainWindow.java:253-275](), [src/us/deathmarine/luyten/MainMenuBar.java:299-342]()

## UI Workflow

The typical workflow in Luyten follows a pattern of file opening, decompilation, navigation, and optionally saving the decompiled code.

```mermaid
sequenceDiagram
    actor User
    participant MainWindow
    participant FileDialog
    participant Model
    participant OpenFile
    
    User->>MainWindow: Open File (Menu/Drag-Drop)
    MainWindow->>FileDialog: doOpenDialog()
    FileDialog-->>MainWindow: selectedFile
    MainWindow->>Model: loadFile(selectedFile)
    Model->>Model: processFile()
    Model-->>MainWindow: updateTreeView()
    
    User->>MainWindow: Select class in tree
    MainWindow->>Model: navigateTo(className)
    Model->>OpenFile: setType(typeDefinition)
    Model->>OpenFile: decompile()
    OpenFile-->>MainWindow: Display decompiled code
    
    User->>OpenFile: Click on code reference
    OpenFile->>OpenFile: onNavigationClicked(reference)
    alt Internal navigation
        OpenFile->>OpenFile: doLocalNavigation()
    else External navigation
        OpenFile->>MainWindow: onNavigationRequest(reference)
        MainWindow->>Model: navigateTo(reference)
    end
    
    opt Save decompiled code
        User->>MainWindow: Save As (Menu)
        MainWindow->>FileDialog: doSaveDialog()
        FileDialog-->>MainWindow: targetFile
        MainWindow->>FileSaver: saveText(content, targetFile)
    end
```

This workflow illustrates how users interact with Luyten to open files, navigate through decompiled code, and save results when needed.

Sources: [src/us/deathmarine/luyten/MainWindow.java:152-158](), [src/us/deathmarine/luyten/MainWindow.java:201-214](), [src/us/deathmarine/luyten/OpenFile.java:677-756]()

## UI Component Hierarchy

The Luyten interface is organized in a hierarchical structure of Swing components:

```mermaid
flowchart TD
    subgraph "UI Component Hierarchy"
        direction TB
        MainWindow["MainWindow (JFrame)"] --> MainMenuBar["MainMenuBar (JMenuBar)"]
        MainWindow --> JarsTabbedPane["jarsTabbedPane (JTabbedPane)"]
        MainWindow --> StatusPanel["Status Panel (JSplitPane)"]
        
        JarsTabbedPane --> ModelTabs["Model Tabs"]
        
        ModelTabs --> TreeView["Tree View (JTree)"]
        ModelTabs --> ContentTabs["Content Tabs (JTabbedPane)"]
        
        ContentTabs --> OpenFiles["OpenFile instances"]
        
        OpenFiles --> RSyntaxTextArea["RSyntaxTextArea"]
        OpenFiles --> RTextScrollPane["RTextScrollPane"]
        
        StatusPanel --> StatusLabel["Status Label (JLabel)"]
        StatusPanel --> ProgressBar["Progress Bar (JProgressBar)"]
    end
```

This hierarchy shows how the UI components are nested within the application:
1. The `MainWindow` contains the menu bar, a tabbed pane for open files, and a status panel
2. Each tab in the jar tabbed pane contains a `Model` instance
3. Each `Model` has a tree view for navigation and a tabbed pane for content
4. Each content tab contains an `OpenFile` instance
5. Each `OpenFile` uses `RSyntaxTextArea` for code display

This structure enables the multi-document interface while maintaining a clean separation of concerns between components.

Sources: [src/us/deathmarine/luyten/MainWindow.java:66-115](), [src/us/deathmarine/luyten/OpenFile.java:86-172]()

## Keyboard Shortcuts

Luyten provides numerous keyboard shortcuts for efficient operation:

| Action | Shortcut (Windows/Linux) | Shortcut (macOS) |
|--------|--------------------------|------------------|
| Open File | Ctrl+O | ⌘+O |
| Close File | Ctrl+W | ⌘+W |
| Save As | Ctrl+E | ⌘+E |
| Save All | Ctrl+E | ⌘+E |
| Exit | Alt+F4 | ⌘+Q (handled by macOS) |
| Copy | Ctrl+C | ⌘+C |
| Select All | Ctrl+A | ⌘+A |
| Find | Ctrl+F | ⌘+F |
| Find Next | F3 | F3 |
| Find Previous | Shift+F3 | Shift+F3 |
| Find All | Ctrl+G | ⌘+G |
| Zoom In | Ctrl+Mouse Wheel Up | ⌘+Mouse Wheel Up |
| Zoom Out | Ctrl+Mouse Wheel Down | ⌘+Mouse Wheel Down |

These shortcuts provide convenient access to frequently used functions without requiring menu navigation.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:182-184](), [src/us/deathmarine/luyten/MainMenuBar.java:193-195](), [src/us/deathmarine/luyten/MainMenuBar.java:211-214](), [src/us/deathmarine/luyten/MainMenuBar.java:222-225](), [src/us/deathmarine/luyten/MainMenuBar.java:273-276](), [src/us/deathmarine/luyten/MainMenuBar.java:300-302](), [src/us/deathmarine/luyten/MainMenuBar.java:311-312](), [src/us/deathmarine/luyten/MainMenuBar.java:321-323](), [src/us/deathmarine/luyten/MainMenuBar.java:333-334](), [src/us/deathmarine/luyten/OpenFile.java:246-250]()

## Theme System

Luyten supports multiple UI themes that affect the appearance of the code display area:

```mermaid
flowchart LR
    ThemeXml["Theme XML Files"] --> ThemeAction["ThemeAction Class"]
    ThemeAction --> RSyntaxTheme["RSyntaxTextArea Theme"]
    RSyntaxTheme --> TextArea["Code Display"]
    
    ThemeXml -- "Selected via" --> MainMenuBar["Theme Menu"]
    MainMenuBar -- "Applies to" --> OpenFiles["All Open Files"]
```

The themes available include:
- Default
- Default-Alt
- Dark
- Eclipse
- Visual Studio
- IntelliJ

The theme system uses XML configuration files from RSyntaxTextArea to define syntax highlighting colors, background, and other visual elements. Themes can be selected through the Themes menu and are applied instantly to all open files.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:345-376](), [src/us/deathmarine/luyten/MainMenuBar.java:632-646](), [src/us/deathmarine/luyten/MainWindow.java:349-354]()

## Platform-Specific UI Features

Luyten provides special handling for different platforms to ensure a native look and feel:

- **macOS**: Uses Apple Java extensions for better integration with the macOS user interface guidelines
  - Menu bar appears at the top of the screen
  - No explicit Exit menu item (handled by macOS)
  - Support for macOS keyboard shortcuts

- **Windows/Linux**: Standard window management
  - Exit menu item included
  - Standard keyboard shortcuts

This platform-specific handling ensures that Luyten feels native on each operating system while maintaining consistent functionality.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:252-262]()

## Conclusion

The Luyten user interface provides a comprehensive set of features for decompiling and exploring Java bytecode. Its multi-document interface, syntax highlighting, navigation capabilities, and customization options make it a powerful tool for developers working with compiled Java code. The clean separation of UI components and logical organization of menus ensure that all functionality is readily accessible, while keyboard shortcuts provide efficient operation for experienced users.

---

