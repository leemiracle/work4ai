<!-- source: DeepWiki mcp.deepwiki.com · repo morkt/GARbro · page 3 Main Application · fetched 2026-11-16 -->

# Main Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/CreateArchive.xaml.cs](GUI/CreateArchive.xaml.cs)
- [GUI/GarConvert.cs](GUI/GarConvert.cs)
- [GUI/GarExtract.cs](GUI/GarExtract.cs)
- [GUI/ImagePreview.cs](GUI/ImagePreview.cs)
- [GUI/MainWindow.xaml](GUI/MainWindow.xaml)
- [GUI/MainWindow.xaml.cs](GUI/MainWindow.xaml.cs)
- [GUI/Shell.cs](GUI/Shell.cs)
- [GUI/Strings/guiStrings.Designer.cs](GUI/Strings/guiStrings.Designer.cs)
- [GUI/Strings/guiStrings.ja-JP.resx](GUI/Strings/guiStrings.ja-JP.resx)
- [GUI/Strings/guiStrings.ko-KR.resx](GUI/Strings/guiStrings.ko-KR.resx)
- [GUI/Strings/guiStrings.resx](GUI/Strings/guiStrings.resx)
- [GUI/Strings/guiStrings.ru-RU.resx](GUI/Strings/guiStrings.ru-RU.resx)
- [GUI/Strings/guiStrings.zh-Hans.resx](GUI/Strings/guiStrings.zh-Hans.resx)

</details>



This document covers the user-facing components and application configuration of GARbro, including the main user interface, file operations, preview system, and user interaction patterns. For information about the core resource handling abstractions, see [GameRes Core Library](#2.1). For details about format detection and processing, see [ArcFormats Main Library](#4.1).

## Main Window Architecture

The GARbro application is built around a central `MainWindow` class that orchestrates all user interactions. The window provides a dual-pane interface with file browsing on the left and content preview on the right.

### Core Window Components

```mermaid
graph TD
    MainWindow["MainWindow"] --> ViewModel["DirectoryViewModel"]
    MainWindow --> CurrentDirectory["CurrentDirectory (ListView)"]
    MainWindow --> PreviewPane["PreviewPane (Grid)"]
    MainWindow --> ToolBar["MainToolBar (DockPanel)"]
    MainWindow --> StatusBar["AppStatusBar (StackPanel)"]
    
    ViewModel --> VFS["Virtual File System"]
    CurrentDirectory --> EntryViewModel["EntryViewModel items"]
    
    PreviewPane --> ImageView["ImageView (ScrollViewer)"]
    PreviewPane --> TextView["TextView (TextViewer)"]
    PreviewPane --> ActiveViewer["ActiveViewer (UIElement)"]
    
    ToolBar --> pathLine["pathLine (ExtAutoCompleteBox)"]
    ToolBar --> EncodingChoice["EncodingChoice (ComboBox)"]
    ToolBar --> NavigationButtons["Back/Forward Buttons"]
    
    StatusBar --> appStatusText["appStatusText"]
    StatusBar --> appResourceText["appResourceText"]
    StatusBar --> appPlaybackControl["appPlaybackControl"]
```

The `MainWindow` maintains a `DirectoryViewModel` that represents the current location in either the file system or within an archive. The view model is updated through the `ViewModel` property setter which handles UI updates and file system watching.

Sources: [GUI/MainWindow.xaml.cs:275-306](), [GUI/MainWindow.xaml:271-370]()

### Application State Management

The application manages several key state components:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DirectoryViewModel` | Current directory/archive contents | `GetNewViewModel()`, `PushViewModel()` |
| Navigation History | Back/forward navigation | `SaveCurrentPosition()`, `ChangePosition()` |
| File System Watcher | Auto-refresh on file changes | `WatchDirectoryChanges()`, `StopWatchDirectoryChanges()` |
| Preview State | Current preview content | `PreviewEntry()`, `UpdatePreviewPane()` |

Sources: [GUI/MainWindow.xaml.cs:317-376](), [GUI/MainWindow.xaml.cs:761-832](), [GUI/MainWindow.xaml.cs:377-416]()

## File Operations System

GARbro provides three primary file operations through specialized classes that handle complex workflows with progress tracking and error handling.

### File Operations Architecture

```mermaid
graph TD
    MainWindow --> GarExtract["GarExtract"]
    MainWindow --> GarConvertMedia["GarConvertMedia"] 
    MainWindow --> CreateArchiveDialog["CreateArchiveDialog"]
    
    GarExtract --> ProgressDialog1["ProgressDialog"]
    GarConvertMedia --> ProgressDialog2["ProgressDialog"]
    CreateArchiveDialog --> ArchiveFormat["ArchiveFormat"]
    
    GarExtract --> ExtractWorker["ExtractWorker()"]
    ExtractWorker --> ExtractEntryAsIs["ExtractEntryAsIs()"]
    ExtractWorker --> ExtractImage["ExtractImage()"]
    ExtractWorker --> ExtractAudio["ExtractAudio()"]
    
    GarConvertMedia --> ConvertWorker["ConvertWorker()"]
    ConvertWorker --> ConvertImage["ConvertImage()"]
    ConvertWorker --> ConvertAudio["ConvertAudio()"]
    
    subgraph "Error Handling"
        FileErrorDialog["FileErrorDialog"]
        FileExistsDialog["FileExistsDialog"]
        SkipExistingFileException["SkipExistingFileException"]
    end
    
    ExtractWorker --> FileErrorDialog
    ConvertWorker --> FileErrorDialog
    ExtractWorker --> FileExistsDialog
```

### Extract Operations

The `GarExtract` class handles file extraction with support for format conversion during extraction. It can extract entire archives or selected files, with options to skip certain file types and convert images to different formats.

Key extraction workflow:
1. `ExtractItemExec()` - Command handler that initiates extraction
2. `GarExtract` constructor - Sets up extraction context 
3. `ExtractAll()` or `Extract()` - Prepares file list and shows dialog
4. `ExtractWorker()` - Background thread that processes files
5. `OnExtractComplete()` - Cleanup and status reporting

Sources: [GUI/GarExtract.cs:47-102](), [GUI/GarExtract.cs:164-194](), [GUI/GarExtract.cs:275-321]()

### Convert Operations

The `GarConvertMedia` class provides media conversion functionality, supporting both image and audio format conversion with batch processing capabilities.

Sources: [GUI/GarConvert.cs:46-90](), [GUI/GarConvert.cs:109-289]()

## Preview System

The preview system provides real-time content viewing for images, text files, and other supported formats. It uses a background worker pattern to avoid blocking the UI during preview generation.

### Preview Architecture

```mermaid
graph TD
    PreviewEntry["PreviewEntry(Entry)"] --> UpdatePreviewPane["UpdatePreviewPane()"]
    UpdatePreviewPane --> IsPreviewPossible{"IsPreviewPossible()"}
    
    IsPreviewPossible -->|Image| PreviewWorker["m_preview_worker"]
    IsPreviewPossible -->|Text/Script| LoadPreviewText["LoadPreviewText()"]
    IsPreviewPossible -->|Not Supported| ResetPreviewPane["ResetPreviewPane()"]
    
    PreviewWorker --> LoadPreviewImage["LoadPreviewImage()"]
    LoadPreviewImage --> SetPreviewImage["SetPreviewImage()"]
    SetPreviewImage --> ImageCanvas["ImageCanvas.Source"]
    
    LoadPreviewText --> TextViewDisplayStream["TextView.DisplayStream()"]
    TextViewDisplayStream --> ActiveViewer["ActiveViewer = TextView"]
    
    SetPreviewImage --> ActiveViewerImage["ActiveViewer = ImageView"]
    ActiveViewerImage --> ApplyDownScaleSetting["ApplyDownScaleSetting()"]
```

The preview system maintains a `PreviewFile` cache to avoid redundant processing and uses the `ActiveViewer` property to switch between different viewer controls.

Sources: [GUI/ImagePreview.cs:88-97](), [GUI/ImagePreview.cs:140-187](), [GUI/ImagePreview.cs:237-277]()

### Text Encoding Support

The preview system supports multiple text encodings with automatic detection:

```mermaid
graph LR
    EncodingChoice["EncodingChoice ComboBox"] --> GetEncodingList["GetEncodingList()"]
    GetEncodingList --> Encodings["System.Default, OEM, UTF-8, UTF-16, etc."]
    OnEncodingSelect["OnEncodingSelect()"] --> TextViewCurrentEncoding["TextView.CurrentEncoding"]
    GuessEncoding["TextView.GuessEncoding()"] --> AutoDetection["Automatic Encoding Detection"]
```

Sources: [GUI/ImagePreview.cs:99-127](), [GUI/ImagePreview.cs:129-135]()

## User Interaction Components

The application provides rich user interaction through keyboard shortcuts, context menus, and mouse operations.

### Command System

GARbro uses WPF's command pattern with custom commands defined in the `Commands` class:

| Command | Gesture | Handler Method |
|---------|---------|----------------|
| `OpenFile` | Ctrl+O | `OpenFileExec()` |
| `ExtractItem` | F4 | `ExtractItemExec()` |
| `ConvertMedia` | F6 | `ConvertMediaExec()` |
| `CreateArchive` | F3 | (CreateArchive dialog) |
| `GoBack` | Alt+Left | `GoBackExec()` |
| `GoForward` | Alt+Right | `GoForwardExec()` |

### List View Interactions

The main file list supports sophisticated interaction patterns:

- **Type-ahead search**: `LookupItem()` method provides incremental filename searching
- **Sorting**: Column header clicks trigger `lv_ColumnHeaderClicked()` 
- **Context menus**: Right-click provides format-specific operations
- **Drag and drop**: Files can be dropped onto the window

Sources: [GUI/MainWindow.xaml.cs:494-498](), [GUI/MainWindow.xaml.cs:694-733](), [GUI/MainWindow.xaml.cs:557-594]()

### Navigation History

The application maintains a navigation history using a `HistoryStack<DirectoryPosition>`:

```mermaid
graph LR
    DirectoryPosition["DirectoryPosition"] --> Path["Path (IEnumerable<string>)"]
    DirectoryPosition --> Item["Item (EntryViewModel)"]
    
    HistoryStack["HistoryStack<DirectoryPosition>"] --> Push["Push()"]
    HistoryStack --> Undo["Undo()"]
    HistoryStack --> Redo["Redo()"]
    
    GetCurrentPosition["GetCurrentPosition()"] --> SaveCurrentPosition["SaveCurrentPosition()"]
    SaveCurrentPosition --> Push
    SetCurrentPosition["SetCurrentPosition()"] --> VFSFullPath["VFS.FullPath"]
```

Sources: [GUI/MainWindow.xaml.cs:767-807](), [GUI/MainWindow.xaml.cs:809-831]()

## Application Lifecycle

### Initialization Sequence

The application startup follows this sequence:

1. `WindowLoaded()` - Sets up sorting and DPI settings
2. `WindowRendered()` - Creates initial ViewModel from command line or current directory  
3. `InitPreviewPane()` - Sets up preview worker and default viewer
4. `InitDirectoryChangesWatcher()` - Configures file system monitoring

### Settings Persistence

The application uses `Settings.Default` for persistent configuration:

| Setting | Purpose |
|---------|---------|
| `winTop`, `winLeft`, `winWidth`, `winHeight` | Window position and size |
| `lvSortColumn`, `lvSortDirection` | List view sorting preferences |
| `appLastDirectory` | Last accessed directory |
| `appRecentFiles` | Recent file list (max 9 items) |
| `appTextEncoding` | Default text encoding for preview |

The `SaveSettings()` method is called during window close to persist user preferences.

Sources: [GUI/MainWindow.xaml.cs:91-117](), [GUI/MainWindow.xaml.cs:140-182](), [GUI/MainWindow.xaml.cs:239-269]()

### Resource Management

The application properly manages resources through:
- `IDisposable` implementation for operation classes
- Audio device cleanup in `OnClosing()`
- File stream disposal in preview operations
- Background worker cancellation support

Sources: [GUI/MainWindow.xaml.cs:140-154](), [GUI/GarExtract.cs:431-446](), [GUI/ImagePreview.cs:189-201]()

---

