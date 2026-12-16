<!-- source: DeepWiki mcp.deepwiki.com · repo upscayl/upscayl · page 2 Application Architecture · fetched 2026-11-19 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/commands/custom-models-select.ts](electron/commands/custom-models-select.ts)
- [electron/commands/get-models-list.ts](electron/commands/get-models-list.ts)
- [electron/commands/select-file.ts](electron/commands/select-file.ts)
- [electron/commands/select-folder.ts](electron/commands/select-folder.ts)
- [electron/commands/stop.ts](electron/commands/stop.ts)
- [electron/index.ts](electron/index.ts)
- [electron/main-window.ts](electron/main-window.ts)
- [electron/utils/config-variables.ts](electron/utils/config-variables.ts)
- [electron/utils/get-models.ts](electron/utils/get-models.ts)
- [electron/utils/logit.ts](electron/utils/logit.ts)
- [renderer/pages/index.tsx](renderer/pages/index.tsx)

</details>



This page provides an overview of Upscayl's core architecture, explaining the high-level organization of the application and how its major components interact. For detailed information about specific subsystems, see [Main Process](#2.1), [Renderer Process](#2.2), and [State Management](#2.3).

## System Overview

Upscayl is built as an Electron application with a Next.js React frontend. It follows the standard Electron architecture with a main process that handles system-level operations and a renderer process that manages the user interface. The application's core functionality revolves around AI-powered image upscaling, which is performed by platform-specific `upscayl-bin` executables.

```mermaid
graph TB
    subgraph "Main Process (electron/)"
        ElectronIndex["index.ts"]
        MainWindow["main-window.ts"]
        Commands["commands/"]
        ConfigVars["utils/config-variables.ts"]
    end

    subgraph "Renderer Process (renderer/)"
        NextApp["Next.js Application"]
        HomePage["pages/index.tsx"]
        JotaiAtoms["atoms/"]
        Components["components/"]
    end

    subgraph "External Systems"
        UpscaylBin["upscayl-bin executables"]
        AIModels["AI Models (.param/.bin)"]
        FileSystem["File System"]
    end

    ElectronIndex --> MainWindow
    ElectronIndex --> Commands
    MainWindow --> NextApp
    HomePage --> JotaiAtoms
    HomePage --> Components
    Commands --> ConfigVars
    Commands --> UpscaylBin
    Commands --> AIModels
    Commands --> FileSystem
    
    NextApp <--> ElectronIndex
```

Sources: [electron/index.ts:1-125](), [electron/main-window.ts:1-82](), [renderer/pages/index.tsx:1-360](), [electron/utils/config-variables.ts:1-126]()

## Process Architecture

Upscayl follows Electron's process model with two main types of processes:

1. **Main Process**: A single Node.js process that controls the application lifecycle, manages windows, and handles system-level operations
2. **Renderer Process**: A Chromium-based process that renders the user interface using Next.js and React

```mermaid
flowchart TB
    subgraph "Electron Application"
        subgraph "Main Process (Node.js)"
            IndexTS["index.ts"]
            MainWindowTS["main-window.ts"]
            SelectFile["commands/select-file.ts"]
            SelectFolder["commands/select-folder.ts"]
            ImageUpscayl["commands/image-upscayl.ts"]
            BatchUpscayl["commands/batch-upscayl.ts"]
            ConfigVars["utils/config-variables.ts"]
            LogitUtil["utils/logit.ts"]
        end

        subgraph "Renderer Process (Chromium + Next.js)"
            HomeComponent["pages/index.tsx"]
            SidebarComponent["components/sidebar"]
            MainContentComponent["components/main-content"]
            UserSettingsAtom["atoms/user-settings-atom"]
            ModelsListAtom["atoms/models-list-atom"]
            TranslationsAtom["atoms/translations-atom"]
        end
        
        subgraph "IPC Communication"
            ElectronCommands["ELECTRON_COMMANDS"]
            IPCMain["ipcMain handlers"]
            WindowElectron["window.electron API"]
        end
    end

    IndexTS --> MainWindowTS
    IndexTS --> IPCMain
    IPCMain --> SelectFile
    IPCMain --> SelectFolder
    IPCMain --> ImageUpscayl
    IPCMain --> BatchUpscayl
    SelectFile --> ConfigVars
    SelectFolder --> ConfigVars
    
    HomeComponent --> UserSettingsAtom
    HomeComponent --> ModelsListAtom
    HomeComponent --> TranslationsAtom
    HomeComponent --> SidebarComponent
    HomeComponent --> MainContentComponent
    
    HomeComponent <--> WindowElectron
    WindowElectron <--> ElectronCommands
    ElectronCommands <--> IPCMain
    
    LogitUtil --> WindowElectron
```

Sources: [electron/index.ts:1-125](), [electron/main-window.ts:1-82](), [renderer/pages/index.tsx:1-360](), [electron/commands/select-file.ts:1-87](), [electron/commands/select-folder.ts:1-50](), [electron/utils/config-variables.ts:1-126]()

## Initialization Flow

When Upscayl starts, it follows this initialization sequence:

```mermaid
sequenceDiagram
    participant ElectronApp as "app (Electron)"
    participant IndexTS as "electron/index.ts"
    participant MainWindowTS as "electron/main-window.ts"
    participant HomeComponent as "renderer/pages/index.tsx"
    participant JotaiAtoms as "Jotai Atoms"
    
    ElectronApp->>IndexTS: "ready" event
    IndexTS->>IndexTS: prepareNext("./renderer")
    IndexTS->>IndexTS: Register file/public protocols
    IndexTS->>IndexTS: Register ipcMain handlers
    IndexTS->>MainWindowTS: createMainWindow()
    MainWindowTS->>MainWindowTS: new BrowserWindow()
    MainWindowTS->>MainWindowTS: loadURL(renderer path)
    MainWindowTS->>MainWindowTS: fetchLocalStorage()
    MainWindowTS->>IndexTS: Check autoUpdater.checkForUpdates()
    
    HomeComponent->>HomeComponent: useState for local state
    HomeComponent->>JotaiAtoms: useAtomValue/useSetAtom hooks
    HomeComponent->>HomeComponent: initCustomModels()
    HomeComponent->>HomeComponent: Set up IPC event listeners
    HomeComponent->>IndexTS: Listen for ELECTRON_COMMANDS events
    
    Note over IndexTS,HomeComponent: IPC bridge established
    IndexTS->>HomeComponent: Send OS platform info
    IndexTS->>HomeComponent: Send custom model files list
```

Sources: [electron/index.ts:28-71](), [electron/main-window.ts:12-75](), [renderer/pages/index.tsx:27-295](), [electron/utils/config-variables.ts:82-125]()

## Command-based Architecture

Upscayl uses a command-based architecture for communication between the main and renderer processes. Commands are defined in a shared constants file and handled by dedicated handler functions in the main process.

### Command Registration

The main process registers IPC handlers using `ipcMain.handle()` for request-response patterns and `ipcMain.on()` for fire-and-forget commands:

```mermaid
graph TB
    subgraph "IPC Registration in electron/index.ts"
        IPCMain["ipcMain"]
        
        subgraph "Handle Commands (Request-Response)"
            SelectFileCmd["ELECTRON_COMMANDS.SELECT_FILE"]
            SelectFolderCmd["ELECTRON_COMMANDS.SELECT_FOLDER"]
            CustomModelsCmd["ELECTRON_COMMANDS.SELECT_CUSTOM_MODEL_FOLDER"]
            GetGPUInfo["get-gpu-info"]
            GetAppVersion["get-app-version"]
        end
        
        subgraph "On Commands (Fire-and-Forget)"
            StopCmd["ELECTRON_COMMANDS.STOP"]
            OpenFolderCmd["ELECTRON_COMMANDS.OPEN_FOLDER"]
            GetModelsCmd["ELECTRON_COMMANDS.GET_MODELS_LIST"]
            UpscaylCmd["ELECTRON_COMMANDS.UPSCAYL"]
            FolderUpscaylCmd["ELECTRON_COMMANDS.FOLDER_UPSCAYL"]
            DoubleUpscaylCmd["ELECTRON_COMMANDS.DOUBLE_UPSCAYL"]
            PasteImageCmd["ELECTRON_COMMANDS.PASTE_IMAGE"]
        end
    end
    
    subgraph "Command Handlers"
        SelectFileHandler["commands/select-file.ts"]
        SelectFolderHandler["commands/select-folder.ts"]
        CustomModelsHandler["commands/custom-models-select.ts"]
        StopHandler["commands/stop.ts"]
        ImageUpscaylHandler["commands/image-upscayl.ts"]
        BatchUpscaylHandler["commands/batch-upscayl.ts"]
        DoubleUpscaylHandler["commands/double-upscayl.ts"]
        PasteImageHandler["commands/paste-image.ts"]
    end
    
    SelectFileCmd --> SelectFileHandler
    SelectFolderCmd --> SelectFolderHandler
    CustomModelsCmd --> CustomModelsHandler
    StopCmd --> StopHandler
    UpscaylCmd --> ImageUpscaylHandler
    FolderUpscaylCmd --> BatchUpscaylHandler
    DoubleUpscaylCmd --> DoubleUpscaylHandler
    PasteImageCmd --> PasteImageHandler
```

Sources: [electron/index.ts:84-124](), [electron/commands/select-file.ts:8-86](), [electron/commands/select-folder.ts:10-49](), [electron/commands/stop.ts:5-16](), [electron/commands/custom-models-select.ts:14-68]()

### Configuration Management

The application uses a hybrid configuration approach with three storage layers:

```mermaid
graph TB
    subgraph "Configuration Storage Layers"
        subgraph "Main Process Variables"
            SavedImagePath["savedImagePath"]
            SavedBatchPath["savedBatchUpscaylFolderPath"]
            SavedCustomModels["savedCustomModelsPath"]
            ChildProcesses["childProcesses[]"]
            TurnOffNotifications["turnOffNotifications"]
        end
        
        subgraph "Persistent Storage"
            ElectronSettings["electron-settings"]
            LocalStorage["localStorage (renderer)"]
        end
        
        subgraph "Runtime State"
            JotaiAtoms["Jotai Atoms"]
        end
    end
    
    subgraph "Synchronization Flow"
        FetchLocalStorage["fetchLocalStorage()"]
        SetConfigVars["setSaved...() functions"]
        MainWindowTS["main-window.ts"]
    end
    
    LocalStorage --> FetchLocalStorage
    FetchLocalStorage --> SetConfigVars
    SetConfigVars --> SavedImagePath
    SetConfigVars --> SavedBatchPath
    SetConfigVars --> SavedCustomModels
    SetConfigVars --> TurnOffNotifications
    
    ElectronSettings --> SavedCustomModels
    MainWindowTS --> FetchLocalStorage
    
    JotaiAtoms <--> LocalStorage
```

**Configuration Variables:**

| Variable | Storage | Purpose |
|----------|---------|---------|
| `savedImagePath` | Main process memory | Last selected image path for file dialogs |
| `savedBatchUpscaylFolderPath` | Main process memory | Last selected folder path for batch operations |
| `savedCustomModelsPath` | Main process memory | Custom models folder location |
| `childProcesses` | Main process memory | Active upscaling processes for cancellation |
| `turnOffNotifications` | Main process memory | Notification preferences |

Sources: [electron/utils/config-variables.ts:1-126](), [electron/main-window.ts:53-70](), [electron/commands/select-file.ts:36-39](), [electron/commands/select-folder.ts:11-22]()

## Resource Management

Upscayl manages platform-specific resources, particularly the AI upscaling binaries and model files:

```mermaid
graph TB
    subgraph "Resources"
        Binaries["Platform-specific Binaries"]
        Models["AI Models"]
        Icons["Application Icons"]
    end
    
    subgraph "Package Structure"
        Resources["resources folder"]
        PlatformRes["resources/{os}/bin"]
        ModelsRes["resources/models"]
        IconsRes["resources/icons"]
    end
    
    Resources --> PlatformRes
    Resources --> ModelsRes
    Resources --> IconsRes
    
    PlatformRes --> Binaries
    ModelsRes --> Models
    IconsRes --> Icons
```

Sources: [package.json:82-104]()

## Build System

Upscayl supports multiple platforms with specialized build configurations for each:

| Platform | Build Targets | Special Handling |
|----------|---------------|------------------|
| Windows  | NSIS installer, ZIP | - |
| macOS    | DMG, ZIP, Universal binary | Notarization, hardened runtime |
| Linux    | AppImage, Flatpak, DEB, RPM | - |
| Mac App Store | MAS package | Special entitlements, in-process GPU |

Sources: [package.json:38-71](), [package.json:127-195](), [electron/index.ts:78-82]()

## Platform-specific Considerations

Upscayl includes platform-specific code paths to handle differences between operating systems:

```mermaid
flowchart TB
    subgraph "Platform Detection"
        getPlatform["getPlatform()"]
    end
    
    subgraph "Platform-specific Features"
        TitleBar["titleBarStyle setting"]
        AppStore["App Store Build"]
        SecurityScoped["Security-scoped Bookmarks"]
    end
    
    getPlatform -- "mac" --> TitleBar
    FeatureFlags["FEATURE_FLAGS.APP_STORE_BUILD"] -- "true" --> AppStore
    AppStore --> SecurityScoped
    AppStore -- "enables" --> InProcessGPU["in-process-gpu"]
```

Sources: [electron/main-window.ts:30](), [electron/index.ts:78-82](), [electron/commands/select-file.ts:36-39]()

## IPC Communication Pattern

The application uses a bidirectional IPC (Inter-Process Communication) pattern with two primary communication methods:

**Request-Response Pattern (invoke/handle):**
```mermaid
sequenceDiagram
    participant HomeComponent as "pages/index.tsx"
    participant WindowElectron as "window.electron"
    participant IPCMain as "ipcMain"
    participant SelectFileCmd as "select-file.ts"
    
    HomeComponent->>WindowElectron: invoke(ELECTRON_COMMANDS.SELECT_FILE)
    WindowElectron->>IPCMain: handle(SELECT_FILE)
    IPCMain->>SelectFileCmd: selectFile()
    SelectFileCmd->>SelectFileCmd: dialog.showOpenDialog()
    SelectFileCmd->>IPCMain: return filePath
    IPCMain->>WindowElectron: return result
    WindowElectron->>HomeComponent: resolve promise
```

**Event Broadcasting Pattern (on/send):**
```mermaid
sequenceDiagram
    participant ImageUpscaylCmd as "image-upscayl.ts"
    participant MainWindow as "mainWindow"
    participant HomeComponent as "pages/index.tsx"
    participant HandleErrors as "handleErrors()"
    
    ImageUpscaylCmd->>MainWindow: webContents.send(UPSCAYL_PROGRESS)
    MainWindow->>HomeComponent: Event: UPSCAYL_PROGRESS
    HomeComponent->>HomeComponent: setProgress(data)
    HomeComponent->>HandleErrors: handleErrors(data)
    HandleErrors->>HomeComponent: toast error or resetImagePaths()
```

**IPC Event Listeners in Renderer:**
The `Home` component sets up listeners for these events:
- `ELECTRON_COMMANDS.LOG` - Backend logging
- `ELECTRON_COMMANDS.SCALING_AND_CONVERTING` - Processing status
- `ELECTRON_COMMANDS.UPSCAYL_PROGRESS` - Single image progress
- `ELECTRON_COMMANDS.FOLDER_UPSCAYL_PROGRESS` - Batch progress
- `ELECTRON_COMMANDS.DOUBLE_UPSCAYL_PROGRESS` - Double upscaling progress
- `ELECTRON_COMMANDS.UPSCAYL_DONE` - Single image completion
- `ELECTRON_COMMANDS.FOLDER_UPSCAYL_DONE` - Batch completion
- `ELECTRON_COMMANDS.DOUBLE_UPSCAYL_DONE` - Double upscaling completion
- `ELECTRON_COMMANDS.CUSTOM_MODEL_FILES_LIST` - Custom models list update

Sources: [renderer/pages/index.tsx:52-64](), [renderer/pages/index.tsx:168-294](), [electron/index.ts:88-90](), [electron/commands/select-file.ts:8-84](), [electron/utils/logit.ts:5-15]()

## Error Handling

Upscayl implements a centralized error handling mechanism that categorizes different error types:

```mermaid
flowchart TD
    subgraph "Error Sources"
        MainProcessError["Main Process Errors"]
        UpscaylBinaryError["upscayl-bin Process Errors"]
        ValidationError["File Validation Errors"]
    end
    
    subgraph "Error Detection in handleErrors()"
        GPUError["data.includes('Invalid GPU')"]
        ReadWriteError["data.includes('write' || 'read')"]
        TileSizeError["data.includes('tile size')"]
        ExceptionError["data.includes('uncaughtException')"]
    end
    
    subgraph "Error Responses"
        GPUToast["GPU Error Toast + Copy Error + Open Docs"]
        ReadWriteToast["Read/Write Error Toast + Copy Error"]
        TileSizeToast["Tile Size Error Toast"]
        ExceptionToast["Exception Error Toast"]
        ResetPaths["resetImagePaths()"]
    end
    
    MainProcessError --> UpscaylBinaryError
    UpscaylBinaryError --> GPUError
    UpscaylBinaryError --> ReadWriteError
    UpscaylBinaryError --> TileSizeError
    UpscaylBinaryError --> ExceptionError
    
    GPUError --> GPUToast
    ReadWriteError --> ReadWriteToast
    TileSizeError --> TileSizeToast
    ExceptionError --> ExceptionToast
    
    GPUToast --> ResetPaths
    ReadWriteToast --> ResetPaths
    TileSizeToast --> ResetPaths
    ExceptionToast --> ResetPaths
```

**Error Handling Flow:**
1. Errors are detected in progress updates or explicit error events
2. The `handleErrors()` function categorizes errors by content matching
3. Appropriate toast notifications are shown with actionable buttons
4. Application state is reset via `resetImagePaths()`
5. Some errors include "Copy Error" and "Open Docs" actions

**Error Event Types:**
- `ELECTRON_COMMANDS.UPSCAYL_ERROR` - Explicit error events
- `ELECTRON_COMMANDS.UPSCAYL_WARNING` - Warning notifications
- Progress events containing error text (GPU, read/write, tile size, exceptions)

Sources: [renderer/pages/index.tsx:105-166](), [renderer/pages/index.tsx:179-191](), [renderer/pages/index.tsx:308-319]()

## Application Structure Overview

The following table summarizes the key directories and their purposes in the Upscayl codebase:

| Directory | Purpose |
|-----------|---------|
| `electron/` | Contains the main process code |
| `electron/commands/` | Command handlers for IPC messages |
| `electron/utils/` | Utility functions used by the main process |
| `renderer/` | Contains the renderer process code (React application) |
| `renderer/pages/` | React page components |
| `renderer/components/` | Reusable React components |
| `renderer/atoms/` | Jotai atoms for state management |
| `common/` | Shared code between main and renderer processes |
| `resources/` | Application resources including binaries and models |

Sources: [package.json:37](), [package.json:82-104](), [electron/index.ts:3-22]()

## Summary

Upscayl follows a clean separation of concerns with the Electron main process handling system-level operations and the React renderer process providing the user interface. Communication between these processes occurs through a well-defined IPC mechanism using a command pattern. The application is designed to be cross-platform, with specialized handling for platform-specific requirements, particularly for the Mac App Store build.

For more detailed information about specific subsystems, see [Main Process](#2.1), [Renderer Process](#2.2), and [State Management](#2.3).

---

