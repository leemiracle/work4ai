<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 6 Script Editor · fetched 2026-11-16 -->

# Script Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Tabs/TextEditorPanel.xaml](UE Explorer/UI/Tabs/TextEditorPanel.xaml)
- [UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs](UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs)
- [UE Explorer/UI/Tabs/UC_UClassFile.cs](UE Explorer/UI/Tabs/UC_UClassFile.cs)

</details>



## Purpose and Scope

The Script Editor provides functionality for viewing and editing UnrealScript source files (`.uc` and `.uci` extensions) within UE Explorer. This component implements a standalone text editor tab that leverages the AvalonEdit WPF library for rich text editing capabilities including syntax highlighting, line numbering, and search functionality.

For information about viewing decompiled UnrealScript from binary packages, see [Decompilation System](#4.3). For information about the general tab management system, see [Tab Management](#8).

---

## Component Architecture

The Script Editor consists of three primary components that bridge Windows Forms and WPF technologies:

```mermaid
graph TB
    subgraph "Windows Forms Layer"
        UC_UClassFile["UC_UClassFile<br/>(UserControl_Tab)"]
        TableLayoutPanel["TableLayoutPanel<br/>_EditorLayout"]
        ElementHost["ElementHost<br/>_WpfHost"]
    end
    
    subgraph "WPF Layer"
        TextEditorPanel["TextEditorPanel<br/>(UserControl)"]
        AvalonTextEditor["AvalonEdit.TextEditor<br/>Third-party component"]
        SearchPanel["SearchPanel<br/>Built-in search UI"]
    end
    
    subgraph "Configuration"
        XSHDFile["UnrealScript.xshd<br/>Syntax definition"]
        SyntaxHighlighting["IHighlightingDefinition<br/>Loaded syntax rules"]
    end
    
    UC_UClassFile --> TableLayoutPanel
    TableLayoutPanel --> ElementHost
    ElementHost --> TextEditorPanel
    TextEditorPanel --> AvalonTextEditor
    SearchPanel --> AvalonTextEditor
    
    XSHDFile --> SyntaxHighlighting
    SyntaxHighlighting --> AvalonTextEditor
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:9-24](), [UE Explorer/UI/Tabs/TextEditorPanel.xaml:1-29](), [UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs:9-18]()

### Component Responsibilities

| Component | Type | Responsibility |
|-----------|------|----------------|
| `UC_UClassFile` | Windows Forms UserControl | Top-level container, inherits from `UserControl_Tab` to integrate with tab system |
| `ElementHost` | WinForms-WPF Bridge | Hosts WPF content (`_WpfHost`) within Windows Forms layout |
| `TableLayoutPanel` | Layout Manager | Manages editor layout (`_EditorLayout`) with docking |
| `TextEditorPanel` | WPF UserControl | Wrapper for AvalonEdit control with context menu |
| `TextEditor` | AvalonEdit Component | Provides actual text editing, syntax highlighting, line numbers |
| `SearchPanel` | AvalonEdit Feature | Built-in search functionality registered to text editor |

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:11-16](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:51-94]()

---

## Initialization and File Loading

The Script Editor follows a two-phase initialization process to load files and configure syntax highlighting:

```mermaid
sequenceDiagram
    participant Tab as TabsCollection
    participant UC as UC_UClassFile
    participant Host as ElementHost
    participant Panel as TextEditorPanel
    participant Editor as TextEditor
    participant FS as File System
    
    Tab->>UC: Constructor()
    UC->>UC: InitializeComponent()
    UC->>Host: Create _WpfHost
    UC->>Panel: Create _MyTextEditor1
    Host->>Panel: Set as Child
    
    Tab->>UC: Load event
    UC->>FS: Check UnrealScript.xshd exists
    FS-->>UC: File path
    UC->>Editor: Load syntax highlighting
    Editor->>Editor: Apply XSHD definition
    
    Tab->>UC: PostInitialize()
    UC->>Editor: Set IsReadOnly = false
    UC->>Editor: Load(FileName)
    Editor->>FS: Read file content
    FS-->>Editor: File text
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:21-49]()

### Initialization Phases

#### Phase 1: Control Construction [UC_UClassFile.cs:51-94]()

The `InitializeComponent()` method creates the Windows Forms hierarchy:
- Creates `ElementHost` instance (`_WpfHost`) with docking set to `Fill`
- Instantiates `TextEditorPanel` (`_MyTextEditor1`) and assigns it as the `ElementHost.Child`
- Configures `TableLayoutPanel` layout with 2 rows (2.91% header space, 97.09% editor space)

#### Phase 2: Load Event [UC_UClassFile.cs:26-43]()

During the `UC_UClassFile_Load` event handler:
1. Constructs path to syntax definition: `Application.StartupPath/Config/UnrealScript.xshd`
2. Validates file existence
3. Loads XSHD syntax definition using `HighlightingLoader.Load()` with `XmlTextReader`
4. Assigns loaded `IHighlightingDefinition` to `TextEditor.SyntaxHighlighting` property
5. Exception handling displays error dialog on malformed XSHD files

#### Phase 3: Post-Initialization [UC_UClassFile.cs:45-49]()

The `PostInitialize()` method finalizes setup:
- Sets `TextEditor.IsReadOnly = false` to enable editing (default is read-only)
- Calls `TextEditor.Load(FileName)` to load file contents from disk

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:26-49]()

---

## Syntax Highlighting System

Syntax highlighting is provided through AvalonEdit's extensible highlighting framework using XSHD (eXtensible Syntax Highlighting Definition) XML files.

```mermaid
graph LR
    subgraph "Configuration File"
        XSHD["UnrealScript.xshd<br/>XML definition"]
    end
    
    subgraph "AvalonEdit Framework"
        Loader["HighlightingLoader.Load()"]
        Manager["HighlightingManager.Instance"]
        Definition["IHighlightingDefinition<br/>Syntax rules object"]
    end
    
    subgraph "Text Editor"
        Editor["TextEditor component"]
        Renderer["Syntax colorization"]
    end
    
    XSHD --> Loader
    Manager --> Loader
    Loader --> Definition
    Definition --> Editor
    Editor --> Renderer
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:28-42]()

### XSHD File Loading Process

The syntax highlighting loading sequence [UC_UClassFile.cs:28-42]():

1. **Path Construction**: `Path.Combine(Application.StartupPath, "Config", "UnrealScript.xshd")`
2. **Existence Check**: `File.Exists(langPath)` validates file availability
3. **XML Parsing**: Creates `XmlTextReader` to parse XSHD file
4. **Highlighting Loading**: `HighlightingLoader.Load()` converts XML to `IHighlightingDefinition`
5. **Assignment**: Sets `_MyTextEditor1.TextEditor.SyntaxHighlighting` property
6. **Error Handling**: Try-catch block shows `ExceptionDialog` for loading failures

### TextEditor Visual Configuration

The TextEditor component is configured through XAML attributes [TextEditorPanel.xaml:10-18]():

| Property | Value | Purpose |
|----------|-------|---------|
| `ShowLineNumbers` | `True` | Displays line numbers in left margin |
| `IsReadOnly` | `True` | Default read-only mode (changed to false in PostInitialize) |
| `FontFamily` | `"Consolas"` | Monospace font for code |
| `FontSize` | `"10pt"` | Fixed font size |
| `Background` | `SystemColors.InfoBrushKey` | System theme background color |
| `Foreground` | `SystemColors.InfoTextBrushKey` | System theme text color |
| `Padding` | `"4,4,4,4"` | Inner padding around text area |

**Sources:** [UE Explorer/UI/Tabs/TextEditorPanel.xaml:10-18]()

---

## Text Editing Capabilities

The TextEditor provides standard text editing functionality through the AvalonEdit component with programmatic read/write access.

```mermaid
graph TB
    subgraph "Edit Operations"
        Edit["User Types/Edits"]
        Selection["Text Selection"]
        Caret["Caret Movement"]
    end
    
    subgraph "TextEditor Component"
        TextProp["Text Property"]
        CaretOffset["CaretOffset Property"]
        Document["TextArea.Document"]
        Modified["IsModified Flag"]
    end
    
    subgraph "File Operations"
        Load["Load(fileName)"]
        Save["Save(fileName)"]
        FileIO["File System I/O"]
    end
    
    Edit --> TextProp
    Selection --> CaretOffset
    Caret --> CaretOffset
    
    TextProp --> Modified
    Document --> TextProp
    
    Load --> FileIO
    Save --> FileIO
    FileIO --> TextProp
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:45-49](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-99]()

### Read/Write Mode Control

The editor's editability is controlled through the `IsReadOnly` property:
- **Default State**: Set to `true` in XAML [TextEditorPanel.xaml:10]()
- **Script Editor Mode**: Changed to `false` in `PostInitialize()` [UC_UClassFile.cs:47]() to allow editing
- **Decompiled Code Mode**: Remains `true` when displaying decompiled UnrealScript (used elsewhere)

### File I/O Operations

#### Loading Files [UC_UClassFile.cs:48]()
- Calls `TextEditor.Load(FileName)` 
- AvalonEdit handles file reading and encoding detection
- Populates `TextEditor.Text` property with file contents

#### Saving Files [UC_UClassFile.cs:96-99]()
- Override of `TabSave()` from `UserControl_Tab` base class
- Calls `TextEditor.Save(FileName)` to persist changes
- Preserves file encoding from original load operation

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:45-49](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-99]()

---

## Search and Find Functionality

The Script Editor implements two distinct search mechanisms: AvalonEdit's built-in search panel and a custom find dialog.

```mermaid
graph TB
    subgraph "Built-in Search (AvalonEdit)"
        SearchPanel["SearchPanel.Install()"]
        Commands["RegisterCommands()"]
        CommandBindings["TextEditor.CommandBindings"]
    end
    
    subgraph "Custom Find Dialog"
        TabFind["TabFind() Override"]
        FindDialog["FindDialog Instance"]
        EditorUtil["EditorUtil.FindText()"]
    end
    
    subgraph "Search Operations"
        IndexOf["String.IndexOf()"]
        GetLocation["Document.GetLocation()"]
        ScrollTo["ScrollTo(line, column)"]
        Select["Select(offset, length)"]
        UpdateCaret["CaretOffset Update"]
    end
    
    SearchPanel --> Commands
    Commands --> CommandBindings
    
    TabFind --> FindDialog
    FindDialog --> EditorUtil
    EditorUtil --> IndexOf
    IndexOf --> GetLocation
    GetLocation --> ScrollTo
    GetLocation --> Select
    Select --> UpdateCaret
```

**Sources:** [UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs:15-16](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:101-107](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:112-138]()

### Built-in Search Panel

Initialized in `TextEditorPanel` constructor [TextEditorPanel.xaml.cs:15-16]():
```
var searchPanel = SearchPanel.Install(TextEditor);
searchPanel.RegisterCommands(TextEditor.CommandBindings);
```

This provides AvalonEdit's standard search UI activated by keyboard shortcuts (typically Ctrl+F).

### Custom Find Dialog

The `TabFind()` override [UC_UClassFile.cs:101-107]() provides integration with UE Explorer's unified find system:
- Creates `FindDialog` instance with `_MyTextEditor1` as parameter
- Shows modal dialog via `ShowDialog()`
- Find logic delegates to `EditorUtil.FindText()` static method

### Find Algorithm Implementation

The `EditorUtil.FindText()` method [UC_UClassFile.cs:112-138]() implements case-insensitive search with wrap-around:

#### Search Logic Flow

1. **Initialize**: Get `currentIndex` from `CaretOffset` [UC_UClassFile.cs:116]()
2. **Bounds Check**: Return early if caret is beyond text length [UC_UClassFile.cs:117-118]()
3. **Search Forward**: Use `IndexOf(text, currentIndex, StringComparison.OrdinalIgnoreCase)` [UC_UClassFile.cs:121]()
4. **Wrap Around**: If not found (`textIndex == -1`), reset to index 0 and retry once [UC_UClassFile.cs:122-130]()
5. **No Match**: Return if still not found after wrap-around [UC_UClassFile.cs:125-126]()
6. **Navigate**: Get line/column position via `Document.GetLocation(textIndex)` [UC_UClassFile.cs:132]()
7. **Display**: Call `ScrollTo(line.Line, line.Column)` to bring match into view [UC_UClassFile.cs:134]()
8. **Highlight**: Call `Select(textIndex, text.Length)` to highlight matched text [UC_UClassFile.cs:135]()
9. **Update Caret**: Set `CaretOffset` to end of match for next search [UC_UClassFile.cs:137]()

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:110-139]()

---

## Context Menu Features

The TextEditor includes a context menu with search and navigation options defined in XAML.

```mermaid
graph LR
    subgraph "Context Menu Items"
        Copy["copy<br/>Copy selected text"]
        SearchDoc["searchDocument<br/>Find in current file"]
        SearchPkg["searchPackage<br/>Search in classes"]
        SearchObj["searchObject<br/>Search as object"]
        SearchWiki["searchWiki<br/>Search UnrealWiki"]
    end
    
    subgraph "Menu Item Properties"
        Header["Header attribute<br/>Display text"]
        Name["Name attribute<br/>Code reference"]
    end
    
    Copy --> Header
    SearchDoc --> Header
    SearchPkg --> Header
    SearchObj --> Header
    SearchWiki --> Header
    
    Copy --> Name
    SearchDoc --> Name
    SearchPkg --> Name
    SearchObj --> Name
    SearchWiki --> Name
```

**Sources:** [UE Explorer/UI/Tabs/TextEditorPanel.xaml:19-27]()

### Context Menu Items

Defined in XAML [TextEditorPanel.xaml:19-27]():

| Name | Header Text | Purpose |
|------|-------------|---------|
| `copy` | "Copy" | Copy selected text to clipboard |
| `searchDocument` | "Search in document" | Find text within current file |
| `searchPackage` | "Search in classes" | Search across all classes in package |
| `searchObject` | "Search as object" | Look up selected text as object name |
| `searchWiki` | "Search UnrealWiki" | Open UnrealWiki with selected term |

### Context Menu Structure

The context menu is attached to the TextEditor component [TextEditorPanel.xaml:19-27]():
- Defined as `<avalonedit:TextEditor.ContextMenu>` nested element
- Contains `<ContextMenu Name="contextMenu">` with child `<MenuItem>` elements
- Each menu item specifies both `Header` (display text) and `Name` (programmatic identifier)

**Note**: The menu item handlers are defined in code-behind or event bindings not visible in the provided files. These items provide integration points for broader UE Explorer search functionality.

**Sources:** [UE Explorer/UI/Tabs/TextEditorPanel.xaml:19-27]()

---

## Save Operations

The Script Editor implements tab save functionality through the `UserControl_Tab` base class interface.

```mermaid
sequenceDiagram
    participant User
    participant TabSystem as TabsCollection
    participant UC as UC_UClassFile
    participant Editor as TextEditor
    participant FS as File System
    
    User->>TabSystem: Ctrl+S or File > Save
    TabSystem->>UC: TabSave() override
    UC->>Editor: Save(FileName)
    Editor->>Editor: Check IsModified flag
    Editor->>FS: Write to FileName
    FS-->>Editor: Write complete
    Editor->>Editor: Clear IsModified flag
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-99]()

### TabSave Implementation

The `TabSave()` method [UC_UClassFile.cs:96-99]() overrides the virtual method from `UserControl_Tab`:

```
public override void TabSave()
{
    _MyTextEditor1.TextEditor.Save(FileName);
}
```

### Save Behavior

- **File Path**: Uses the `FileName` property set during initialization [UC_UClassFile.cs:11]()
- **AvalonEdit Handling**: Delegates to AvalonEdit's `Save()` method which handles:
  - Encoding preservation from original file
  - Modified flag management
  - Atomic file writing
  - Error handling for I/O exceptions

### Integration with Tab System

The save operation integrates with UE Explorer's tab system:
- Tab system tracks modified state through AvalonEdit's `IsModified` property
- Save triggers can come from menu commands, keyboard shortcuts, or tab close operations
- Modified indicator typically displayed in tab title (implementation in tab system)

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-99](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:11]()

---

## Integration with Tab System

The Script Editor participates in UE Explorer's tab management system as a specialized tab type.

```mermaid
graph TB
    subgraph "Tab Base Class"
        UserControlTab["UserControl_Tab<br/>Abstract base"]
        TabSave["TabSave() virtual"]
        TabFind["TabFind() virtual"]
    end
    
    subgraph "Script Editor Implementation"
        UC_UClassFile["UC_UClassFile<br/>: UserControl_Tab"]
        TabSaveImpl["TabSave() override<br/>Saves to FileName"]
        TabFindImpl["TabFind() override<br/>Shows FindDialog"]
    end
    
    subgraph "Tab System Management"
        TabsCollection["TabsCollection<br/>Tab container"]
        ITabComponent["ITabComponent<br/>Tab interface"]
    end
    
    subgraph "Properties"
        FileName["FileName property<br/>File path storage"]
        Constructor["UC_UClassFile()<br/>Initialization"]
        PostInit["PostInitialize()<br/>File loading"]
    end
    
    UserControlTab --> UC_UClassFile
    TabSave --> TabSaveImpl
    TabFind --> TabFindImpl
    
    UC_UClassFile --> TabSaveImpl
    UC_UClassFile --> TabFindImpl
    UC_UClassFile --> FileName
    UC_UClassFile --> Constructor
    UC_UClassFile --> PostInit
    
    TabsCollection --> ITabComponent
    ITabComponent --> UC_UClassFile
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:9-24](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-107]()

### Tab Lifecycle Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| Constructor | Creates component hierarchy | [UC_UClassFile.cs:21-24]() |
| `Load` event | Configures syntax highlighting | [UC_UClassFile.cs:26-43]() |
| `PostInitialize()` | Loads file into editor | [UC_UClassFile.cs:45-49]() |
| `TabSave()` | Persists changes to disk | [UC_UClassFile.cs:96-99]() |
| `TabFind()` | Opens find dialog | [UC_UClassFile.cs:101-107]() |

### Tab Properties

- **FileName**: String property storing absolute path to loaded file [UC_UClassFile.cs:11]()
- Set by tab creation code before `PostInitialize()` is called
- Used by both `PostInitialize()` and `TabSave()` for file operations

### Tab System Interaction

The Script Editor integrates with the broader tab system (see [Tab Management](#8)) by:
1. Inheriting from `UserControl_Tab` base class [UC_UClassFile.cs:9]()
2. Implementing required virtual methods (`TabSave`, `TabFind`)
3. Participating in tab lifecycle through Load event and PostInitialize
4. Supporting tab-level commands (save, find) through base class interface

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:9-109]()

---

## Summary

The Script Editor (`UC_UClassFile`) provides a specialized tab type for editing UnrealScript source files within UE Explorer. Key architectural characteristics:

- **Technology Bridge**: Uses `ElementHost` to embed WPF-based AvalonEdit within Windows Forms application
- **Syntax Highlighting**: Loads XSHD definition files for UnrealScript syntax colorization
- **Dual Search**: Provides both built-in AvalonEdit search and custom FindDialog integration
- **Tab Integration**: Implements `UserControl_Tab` interface for unified tab management
- **File Operations**: Handles loading and saving through AvalonEdit's built-in file I/O

The component is relatively simple compared to the Package Explorer [Package Explorer](#4), focusing on text editing rather than binary parsing and decompilation. Its primary value is providing a consistent editing experience for external UnrealScript files within the same application used for package inspection.

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:1-141](), [UE Explorer/UI/Tabs/TextEditorPanel.xaml:1-29](), [UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs:1-20]()

---

