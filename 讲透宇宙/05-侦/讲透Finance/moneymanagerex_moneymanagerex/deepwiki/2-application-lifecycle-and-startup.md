<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 2 Application Lifecycle and Startup · fetched 2026-11-12 -->

# Application Lifecycle and Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/dbwrapper.cpp](src/dbwrapper.cpp)
- [src/dbwrapper.h](src/dbwrapper.h)
- [src/mmex.cpp](src/mmex.cpp)
- [src/mmex.h](src/mmex.h)
- [src/paths.cpp](src/paths.cpp)
- [src/paths.h](src/paths.h)
- [src/wizard_update.cpp](src/wizard_update.cpp)
- [src/wizard_update.h](src/wizard_update.h)

</details>



## Purpose and Scope

This page documents how MoneyManagerEx initializes, processes command-line arguments, manages application resources, and handles shutdown. It covers the startup sequence from application entry point through main window creation, including portable mode detection, settings database initialization, localization setup, and resource loading strategies.

For information about the main window structure after initialization, see [Main Application Window](#3). For database management details including encryption and migration, see [Database Management](#2.1). For path resolution and portable mode implementation, see [Path and Resource Management](#2.3).

---

## Application Entry Point and Command-Line Processing

MoneyManagerEx uses the wxWidgets application framework with `mmGUIApp` as the main application class. The application supports command-line arguments for controlling startup behavior and specifying database locations.

### Command-Line Arguments

| Argument | Long Form | Description | Type |
|----------|-----------|-------------|------|
| `-h` | `--help` | Display help message | Switch |
| `-s` | `--silent` | Suppress warning messages at startup | Switch |
| `-i <path>` | `--mmexini <path>` | Specify custom path to settings database (mmexini.db3) | Option |
| (positional) | N/A | Database file (.mmb) to open at startup | Parameter |

The command-line parser is configured in [src/mmex.cpp:43-53]() using wxWidgets' `wxCmdLineParser` with descriptors defined in `g_cmdLineDesc`. Parameters are extracted in `OnCmdLineParsed()` [src/mmex.cpp:150-165]() and stored in member variables `m_optParam1` (database file), `m_optParam2` (settings file), and `m_optParamSilent`.

```mermaid
graph TB
    Entry["wxIMPLEMENT_APP(mmGUIApp)<br/>[mmex.cpp:40]"]
    CmdInit["OnInitCmdLine()<br/>[mmex.cpp:145-148]"]
    CmdParse["OnCmdLineParsed()<br/>[mmex.cpp:150-165]"]
    OnInit["OnInit()<br/>[mmex.cpp:432-460]"]
    OnInitImpl["OnInitImpl(mmGUIApp*)<br/>[mmex.cpp:234-429]"]
    
    Entry --> CmdInit
    CmdInit --> CmdParse
    CmdParse --> OnInit
    OnInit --> OnInitImpl
    
    CmdParse -->|stores| Params["m_optParam1: database file<br/>m_optParam2: ini file path<br/>m_optParamSilent: bool"]
```

**Sources:** [src/mmex.cpp:40-165](), [src/mmex.h:33-65]()

---

## Initialization Sequence

The main initialization logic is split between `OnInit()` (exception handler wrapper) and `OnInitImpl()` (actual initialization work). This separation allows for comprehensive error handling during startup.

```mermaid
sequenceDiagram
    participant WX as wxApp Framework
    participant App as mmGUIApp
    participant Init as OnInitImpl()
    participant Settings as Settings DB
    participant Locale as Localization
    participant Resources as Resource System
    participant Frame as mmGUIFrame
    
    WX->>App: OnInit()
    App->>Init: OnInitImpl(this)
    
    Init->>Init: SetAppName("MMEX")
    Init->>Settings: Open mmexini.db3
    Note over Settings: Portable mode detection<br/>User dir vs app dir
    
    Init->>Settings: Model_Setting::instance()
    Init->>Settings: Model_Usage::instance()
    Init->>Init: Option::instance().load(false)
    
    Init->>Locale: wxTranslations setup
    Init->>Locale: setGUILanguage()
    
    Init->>Init: wxImage::AddHandler(wxPNGHandler)
    
    alt Windows or macOS
        Init->>Resources: wxMemoryFSHandler setup
        Init->>Resources: Copy resources to VFS
    else Linux
        Init->>Resources: Copy to temp folder
    end
    
    alt Windows
        Init->>Init: Registry configuration<br/>Browser emulation mode
    end
    
    Init->>Init: curl_global_init()
    Init->>Init: wxInitAllImageHandlers()
    
    Init->>Init: Load window position/size<br/>from Model_Setting
    Init->>Frame: new mmGUIFrame(...)
    Init->>Frame: Show()
    Init->>Frame: Maximize(isMax)
    
    Frame-->>App: Ready
```

**Sources:** [src/mmex.cpp:234-460]()

### Initialization Steps Detail

1. **Application Name Setup** [src/mmex.cpp:238]()
   - Sets app name to value from `mmex::GetAppName()`

2. **Settings Database Initialization** [src/mmex.cpp:240-253]()
   - Creates `wxSQLite3Database` instance
   - Determines settings file path using `mmex::getPathUser(mmex::SETTINGS)`
   - Overrides with `-i` parameter if provided
   - Opens database and initializes `Model_Setting` singleton

3. **Usage Tracking Setup** [src/mmex.cpp:252-253]()
   - Shrinks usage table (cleanup old entries)
   - Initializes `Model_Usage` singleton

4. **Configuration Loading** [src/mmex.cpp:256]()
   - `Option::instance().load(false)` loads custom settings

5. **Localization Initialization** [src/mmex.cpp:263-268]()
   - Creates `wxTranslations` object
   - Sets default language
   - Adds standard catalog
   - Adds "mmex" catalog for English (fallback)
   - Later calls `setGUILanguage()` [src/mmex.cpp:351]() with user preference

6. **Image Handlers** [src/mmex.cpp:270]()
   - Registers PNG handler for icon/image support

7. **Resource Loading** [src/mmex.cpp:272-325]()
   - Platform-specific strategies (see Resource Management section)

8. **Windows-Specific Configuration** [src/mmex.cpp:327-342]()
   - Registry key for IE browser emulation mode (11001)
   - Dark theme detection via registry

9. **CURL Initialization** [src/mmex.cpp:345]()
   - `curl_global_init(CURL_GLOBAL_ALL)` for network operations

10. **Additional Image Handlers** [src/mmex.cpp:348]()
    - `wxInitAllImageHandlers()` for comprehensive image format support

11. **Window Position Restoration** [src/mmex.cpp:353-410]()
    - Loads saved position (ORIGINX, ORIGINY, SIZEW, SIZEH)
    - Validates against current display configuration
    - Checks if 20% of window visible on any display
    - Falls back to sensible defaults if off-screen

12. **Main Frame Creation** [src/mmex.cpp:412-422]()
    - Creates `mmGUIFrame` with restored position/size
    - Applies dark mode on Windows if needed
    - Shows frame
    - Maximizes if previously maximized (ISMAXIMIZED setting)

**Sources:** [src/mmex.cpp:234-429]()

---

## Settings Database and Portable Mode

MoneyManagerEx uses a dual-database architecture: a settings database (`mmexini.db3`) separate from user data files (`.mmb` files). The settings database location determines whether the application runs in portable or installed mode.

### Portable Mode Detection

```mermaid
graph TD
    Start["Application Starts"]
    GetShared["Get application directory<br/>mmex::GetSharedDir()"]
    CheckPortable["Check if mmexini.db3 exists<br/>in application directory"]
    IsWritable{"File readable<br/>and writable?"}
    PortableMode["Portable Mode<br/>Use application directory"]
    GetUserData["Get user data directory<br/>wxStandardPaths::Get()<br/>.GetUserDataDir()"]
    CreateDir{"Directory<br/>exists?"}
    MkDir["Create directory<br/>with 0700 permissions"]
    InstalledMode["Installed Mode<br/>Use user data directory"]
    
    Start --> GetShared
    GetShared --> CheckPortable
    CheckPortable --> IsWritable
    IsWritable -->|Yes| PortableMode
    IsWritable -->|No| GetUserData
    GetUserData --> CreateDir
    CreateDir -->|No| MkDir
    CreateDir -->|Yes| InstalledMode
    MkDir --> InstalledMode
```

The portable mode detection logic in `mmex::GetUserDir()` [src/paths.cpp:78-103]() follows this algorithm:

1. Check if `mmexini.db3` exists in application directory (`getSettingsPathPortable()`)
2. Verify file is both readable and writable
3. If yes: use application directory (portable mode)
4. If no: use `wxStandardPaths::Get().GetUserDataDir()` (installed mode)
   - On Windows: `C:\Users\<username>\AppData\Roaming\mmex`
   - On Linux: `~/.mmex` or `~/.local/share/mmex`
   - On macOS: `~/Library/Application Support/mmex`

The helper function `mmex::isPortableMode()` [src/paths.cpp:121-125]() compares the resolved settings path with the portable path to determine the current mode.

**Sources:** [src/paths.cpp:55-103](), [src/paths.cpp:121-125]()

### Settings Database Opening

```mermaid
graph LR
    App["mmGUIApp"]
    GetPath["getPathUser(SETTINGS)"]
    CheckParam{"Custom -i<br/>parameter?"}
    UseParam["Use parameter path"]
    UseDefault["Use default path"]
    OpenDB["Open(file_path)"]
    InitModel["Model_Setting::instance(db)"]
    
    App --> GetPath
    GetPath --> CheckParam
    CheckParam -->|Yes| UseParam
    CheckParam -->|No| UseDefault
    UseParam --> OpenDB
    UseDefault --> OpenDB
    OpenDB --> InitModel
```

The settings database is opened during `OnInitImpl()` [src/mmex.cpp:240-250]():

1. Create `wxSQLite3Database` instance
2. Determine path: `mmex::getPathUser(mmex::SETTINGS)` or custom `-i` parameter
3. Open database with `GetSettingDB()->Open(file_path)`
4. Initialize singleton: `Model_Setting::instance(app->GetSettingDB())`

**Sources:** [src/mmex.cpp:240-250](), [src/paths.cpp:222-239]()

---

## Resource Loading Strategy

MoneyManagerEx uses different resource loading strategies depending on the platform to balance performance, disk usage, and system integration requirements.

### Platform-Specific Resource Management

| Platform | Strategy | Handler | Location |
|----------|----------|---------|----------|
| Windows | Virtual File System (VFS) | `wxMemoryFSHandler` | In-memory |
| macOS | Virtual File System (VFS) | `wxMemoryFSHandler` | In-memory |
| Linux | Temporary Folder Copy | File system | `~/.mmex_<user>_tmp/` or `<appdir>/tmp/` |

### Resource Loading Implementations

**Windows/macOS VFS Approach** [src/mmex.cpp:272-298]():

```mermaid
graph TD
    Start["Resource Loading Start"]
    AddHandler["wxMemoryFSHandler registered"]
    GetResDir["mmex::GetResourceDir()"]
    ScanFiles["wxDir::GetAllFiles(res_dir)"]
    Loop["For each source file"]
    CheckExt{"Extension in<br/>mo|css|mmextheme|grm?"}
    Skip["Skip file"]
    ReadFile["wxFileInputStream(source)"]
    ToMem["Copy to wxMemoryOutputStream"]
    AddToVFS["wxMemoryFSHandler::AddFile()"]
    Done["VFS Ready"]
    
    Start --> AddHandler
    AddHandler --> GetResDir
    GetResDir --> ScanFiles
    ScanFiles --> Loop
    Loop --> CheckExt
    CheckExt -->|Yes| Skip
    CheckExt -->|No| ReadFile
    ReadFile --> ToMem
    ToMem --> AddToVFS
    AddToVFS --> Loop
    Loop --> Done
```

Files are loaded into memory and accessed via `memory:` URLs (e.g., `memory:home_page.htt`). Excluded extensions (`.mo`, `.css`, `.mmextheme`, `.grm`) are loaded differently or on-demand.

**Linux Temporary Folder Approach** [src/mmex.cpp:299-324]():

```mermaid
graph TD
    Start["Resource Loading Start"]
    GetResDir["mmex::GetResourceDir()"]
    GetTempDir["mmex::getTempFolder()"]
    MkDir["Create temp directory<br/>permissions 511 (0777)"]
    ScanFiles["wxDir::GetAllFiles(res_dir)"]
    Loop["For each source file"]
    CheckExt{"Extension in<br/>mo|css|mmextheme|grm?"}
    Skip["Skip file"]
    CheckExists{"Target file<br/>exists?"}
    CheckMTime{"Source newer<br/>than target?"}
    CopyFile["wxCopyFile(source, target)"]
    NextFile["Next file"]
    Done["Temp folder ready"]
    
    Start --> GetResDir
    GetResDir --> GetTempDir
    GetTempDir --> MkDir
    MkDir --> ScanFiles
    ScanFiles --> Loop
    Loop --> CheckExt
    CheckExt -->|Yes| Skip
    CheckExt -->|No| CheckExists
    CheckExists -->|No| CopyFile
    CheckExists -->|Yes| CheckMTime
    CheckMTime -->|Yes| CopyFile
    CheckMTime -->|No| NextFile
    CopyFile --> NextFile
    Skip --> NextFile
    NextFile --> Loop
    Loop --> Done
```

The temporary folder path is determined by `mmex::getTempFolder()` [src/paths.cpp:280-286]():
- Portable mode: `<app_dir>/tmp/`
- Installed mode: `<system_temp>/mmex_<userid>_tmp/`

This folder is deleted during application exit [src/mmex.cpp:489]().

**Sources:** [src/mmex.cpp:272-325](), [src/paths.cpp:280-286](), [src/mmex.cpp:489]()

---

## Localization and Language Selection

MoneyManagerEx supports 22 languages with runtime language switching. The localization system uses GNU gettext with wxWidgets integration.

### Language Initialization Sequence

```mermaid
sequenceDiagram
    participant Init as OnInitImpl()
    participant Trans as wxTranslations
    participant Option as Option Singleton
    participant App as mmGUIApp
    
    Init->>Trans: new wxTranslations()
    Init->>Trans: SetLanguage(wxLANGUAGE_DEFAULT)
    Init->>Trans: AddStdCatalog()
    Init->>Trans: AddCatalog("mmex", wxLANGUAGE_ENGLISH_US)
    Init->>Trans: wxTranslations::Set(trans)
    Note over Init,Trans: Temporary English setup
    
    Init->>Option: getLanguageID()
    Option-->>Init: wxLanguage lang
    Init->>App: setGUILanguage(lang)
    
    App->>Trans: new wxTranslations()
    App->>Trans: SetLanguage(wxLANGUAGE_ENGLISH_US)
    App->>Trans: AddCatalog("common", ENGLISH_US)
    App->>Trans: SetLanguage(lang)
    App->>Trans: AddStdCatalog()
    App->>Trans: AddCatalog("mmex", ENGLISH_US)
    
    alt Catalog found or English
        Trans-->>App: Success
        App->>Trans: wxTranslations::Set(trans)
        App->>Option: setLanguage(lang)
        App-->>Init: true
    else Catalog not found
        App->>Trans: GetAvailableTranslations("mmex")
        Trans-->>App: Available languages list
        App->>App: Build language names list
        App->>App: Show error dialog with options
        App->>App: m_lang = wxLANGUAGE_DEFAULT
        App->>Option: setLanguage(DEFAULT)
        App-->>Init: false
    end
```

### Language Selection Logic

The `setGUILanguage()` method [src/mmex.cpp:72-143]() implements the following logic:

1. **Early Return**: If requested language matches current, return false (no change)

2. **Create New Translations Object**:
   - Set English as base with "common" catalog
   - Switch to requested language
   - Add standard wxWidgets catalog
   - Add "mmex" catalog with English fallback

3. **Success Path**:
   - Set as active translations
   - Update `m_lang` member
   - Save to `Option::instance().setLanguage(lang)`

4. **Failure Path** (catalog not found):
   - Get list of available translations
   - Extract language names via `wxLocale::FindLanguageInfo()`
   - Sort alphabetically
   - Show error dialog listing available languages
   - Fall back to `wxLANGUAGE_DEFAULT`
   - Save default to settings

The translation catalog files (`.mo` files compiled from `.po` sources) must be available in the locale directory for the requested language. See [Internationalization System](#10) for details on translation file locations.

**Sources:** [src/mmex.cpp:67-143](), [src/mmex.cpp:263-268](), [src/mmex.cpp:351]()

---

## Window Position and Multi-Monitor Support

The application saves and restores window position and size across sessions, with intelligent handling of multi-monitor configurations and display changes.

### Position Restoration Algorithm

```mermaid
graph TD
    Start["Load Window Position"]
    LoadSettings["Load from Model_Setting:<br/>ORIGINX, ORIGINY<br/>SIZEW, SIZEH"]
    GetDefaults["Calculate defaults:<br/>Monitor rect * 75%<br/>Offset +50,+50"]
    HasSettings{"Saved values<br/>exist?"}
    CheckDisplays["For each display (i=0 to count)"]
    GetGeometry["display->GetGeometry()"]
    ExactFit{"Saved position<br/>contained in display?"}
    PartialFit["Calculate intersection"]
    CalcPercent["percent = intersection area<br/>/ total area * 2"]
    CheckPercent{"> 20%?"}
    UseSaved["Use saved position"]
    UseDefaults["Use default position"]
    CreateFrame["Create mmGUIFrame(x,y,w,h)"]
    LoadMaximized["Load ISMAXIMIZED setting"]
    CheckMax{"Was maximized?"}
    Maximize["frame->Maximize(true)"]
    Done["Window Ready"]
    
    Start --> LoadSettings
    LoadSettings --> GetDefaults
    GetDefaults --> HasSettings
    HasSettings -->|Yes| CheckDisplays
    HasSettings -->|No| UseDefaults
    CheckDisplays --> GetGeometry
    GetGeometry --> ExactFit
    ExactFit -->|Yes| UseSaved
    ExactFit -->|No| PartialFit
    PartialFit --> CalcPercent
    CalcPercent --> CheckPercent
    CheckPercent -->|Yes| UseSaved
    CheckPercent -->|No| CheckDisplays
    CheckDisplays -->|No more displays| UseDefaults
    UseSaved --> CreateFrame
    UseDefaults --> CreateFrame
    CreateFrame --> LoadMaximized
    LoadMaximized --> CheckMax
    CheckMax -->|Yes| Maximize
    CheckMax -->|No| Done
    Maximize --> Done
```

The position validation logic [src/mmex.cpp:353-410]() ensures the window is visible:

1. **Load Settings**:
   - `ORIGINX`, `ORIGINY`: Window top-left corner
   - `SIZEW`, `SIZEH`: Window dimensions
   - Default: 75% of primary monitor size, offset by (50, 50)

2. **Multi-Monitor Validation**:
   - Iterate through all displays (`wxDisplay::GetCount()`)
   - For each display, check if saved position fits

3. **Fit Criteria**:
   - **Exact Fit**: Saved rectangle completely contained in display
   - **Partial Fit**: At least 20% of window area visible on display
   - Calculation: `intersection_area * 2 / (display_area + saved_area)`

4. **Fallback**: If no display contains ≥20%, use defaults

5. **Maximized State**: Restored via `ISMAXIMIZED` setting after frame creation

**Sources:** [src/mmex.cpp:353-422]()

---

## Error Handling and Exception Management

MoneyManagerEx implements comprehensive error handling for startup failures, runtime exceptions, and fatal errors.

### Exception Handling Architecture

```mermaid
graph TB
    subgraph "Application Level"
        OnInit["OnInit()"]
        TryCatch["try-catch block"]
        OnInitImpl["OnInitImpl(this)"]
    end
    
    subgraph "Event Level"
        HandleEvent["HandleEvent()<br/>[mmex.cpp:193-207]"]
        EventHandler["wxEvtHandler"]
        EventFunc["wxEventFunction"]
    end
    
    subgraph "Fatal Errors"
        OnFatal["OnFatalException()<br/>[mmex.cpp:228-231]"]
        ReportFatal["ReportFatalException()<br/>[mmex.cpp:171-189]"]
        DebugReport["wxDebugReport"]
    end
    
    OnInit --> TryCatch
    TryCatch -->|success| OnInitImpl
    TryCatch -->|wxSQLite3Exception| LogError["wxLogError(e.GetMessage())"]
    TryCatch -->|std::exception| LogError2["wxLogError(e.what())"]
    TryCatch -->|failure| CloseDB["Close settings database"]
    
    HandleEvent --> EventHandler
    EventHandler --> EventFunc
    EventFunc -->|wxSQLite3Exception| LogErr["wxLogError"]
    EventFunc -->|std::exception| LogErr
    
    FatalCrash["Fatal Exception"] --> OnFatal
    OnFatal --> ReportFatal
    ReportFatal --> DebugReport
    DebugReport --> Preview["wxDebugReportPreviewStd"]
```

### Exception Handling Mechanisms

**1. Startup Exception Handling** [src/mmex.cpp:432-460]():
- `OnInit()` wraps `OnInitImpl()` in try-catch
- Catches `wxSQLite3Exception` and `std::exception`
- Logs error messages
- Closes settings database on failure
- Returns false to abort startup

**2. Event Handler Exception Wrapping** [src/mmex.cpp:193-207]():
- `HandleEvent()` overrides wxApp method
- Wraps all event handler calls in try-catch
- Prevents uncaught exceptions from crashing the application
- Logs database and standard exceptions

**3. Fatal Exception Reporting** [src/mmex.cpp:228-231](), [src/mmex.cpp:171-189]():
- Enabled via `wxHandleFatalExceptions(true)` in constructor [src/mmex.cpp:61-64]()
- `OnFatalException()` triggered on crash (segfault, access violation, etc.)
- Creates `wxDebugReportCompress` with context information
- Shows preview dialog to user
- Can be extended to upload crash reports

**4. Event Filtering for Usage Tracking** [src/mmex.cpp:209-224]():
- `FilterEvent()` intercepts `wxEVT_SHOW` events
- Records page views for top-level windows (dialogs, frames)
- Calls `Model_Usage::instance().pageview(win)`
- Excludes main frame from tracking

**Sources:** [src/mmex.cpp:61-64](), [src/mmex.cpp:171-207](), [src/mmex.cpp:228-231](), [src/mmex.cpp:432-460]()

---

## Application Shutdown and Cleanup

The shutdown process ensures proper resource cleanup, data persistence, and state saving for the next session.

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant User
    participant Frame as mmGUIFrame
    participant App as mmGUIApp
    participant Usage as Model_Usage
    participant SettingsDB as Settings Database
    participant CURL
    participant FS as File System
    
    User->>Frame: Close Window
    Frame->>Frame: OnClose event
    Frame->>App: Exit requested
    
    App->>App: OnExit()
    
    alt Not macOS
        App->>Frame: Destroy() if not being deleted
    end
    
    App->>Usage: Create usage record
    Note over Usage: USAGEDATE = today
    App->>Usage: To_JSON_String()
    Usage-->>App: JSON content
    App->>Usage: Save JSONCONTENT
    
    App->>SettingsDB: Close()
    App->>SettingsDB: ShutdownSQLite()
    
    App->>CURL: curl_global_cleanup()
    
    App->>FS: Delete temp folder
    Note over FS: wxFileName::Rmdir(getTempFolder(),<br/>wxPATH_RMDIR_RECURSIVE)
    
    App-->>User: Exit code 0
```

### OnExit() Implementation

The `OnExit()` method [src/mmex.cpp:462-493]() performs cleanup in this order:

1. **Frame Destruction** [src/mmex.cpp:466-469]():
   - Skip on macOS (handled differently)
   - Check if frame exists and not being deleted
   - Call `m_frame->Destroy()`

2. **Usage Statistics** [src/mmex.cpp:471-478]():
   - Create new `Model_Usage::Data` record
   - Set `USAGEDATE` to today's ISO date
   - Serialize entire usage table to JSON
   - Log JSON content (debug builds)
   - Save `JSONCONTENT` field

3. **Database Cleanup** [src/mmex.cpp:480-483]():
   - Close settings database: `m_setting_db->Close()`
   - Shutdown SQLite engine: `m_setting_db->ShutdownSQLite()`

4. **CURL Cleanup** [src/mmex.cpp:486]():
   - `curl_global_cleanup()` releases network resources

5. **Temporary Folder Deletion** [src/mmex.cpp:489]():
   - `wxFileName::Rmdir(mmex::getTempFolder(), wxPATH_RMDIR_RECURSIVE)`
   - Removes all copied resources (Linux) or other temp files
   - Recursive deletion of entire folder tree

6. **Return**: Exit code 0 (success)

**Sources:** [src/mmex.cpp:462-493]()

### macOS-Specific Termination

On macOS, the application can be closed via the dock icon. The `OSXOnShouldTerminate()` method [src/mmex.cpp:512-521]() handles this:

```mermaid
graph TD
    DockClose["User closes from dock"]
    CheckModals["findModal(GetTopWindow())"]
    HasModals{"Modal dialogs<br/>open?"}
    BlockClose["Return true<br/>(don't close)"]
    CloseWindow["GetTopWindow()->Close()"]
    AllowClose["Return true"]
    
    DockClose --> CheckModals
    CheckModals --> HasModals
    HasModals -->|Yes| BlockClose
    HasModals -->|No| CloseWindow
    CloseWindow --> AllowClose
```

The `findModal()` helper [src/mmex.cpp:498-511]() recursively searches for open `wxDialog` instances in the window hierarchy. If any are found, closure is prevented to avoid data loss from unsaved dialogs.

**Sources:** [src/mmex.cpp:495-522]()

---

## Platform-Specific Initialization

### Windows Platform

**Registry Configuration** [src/mmex.cpp:327-342]():

1. **Browser Emulation Mode**:
   - Key: `HKCU\Software\Microsoft\Internet Explorer\Main\FeatureControl\FEATURE_BROWSER_EMULATION`
   - Sets executable name to value `11001` (IE11 document mode)
   - Required for wxWebView to use modern HTML5 features
   - Assertion failure if cannot set

2. **Dark Mode Detection**:
   - Key: `HKCU\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize`
   - Reads `AppsUseLightTheme` value
   - Logs whether light theme is active
   - Used by frame initialization [src/mmex.cpp:413-415]()

**Dark Mode Application** [src/mmex.cpp:413-415]():
```cpp
enableMSWDarkMode(app->m_frame, mmex::isDarkMode());
```

### macOS Platform

**Bundle Information** [CMakeLists.txt:531-549]():
- `MACOSX_BUNDLE_INFO_PLIST`: Auto-generated from template
- Properties set: Bundle name, executable, identifier, version, copyright, icon
- Resources installed to `Contents/Resources` and `Contents/SharedSupport`

**Dock Closure Handling**: See macOS-Specific Termination section above.

### Linux Platform

**Standard Paths**:
- User directory: `~/.mmex` or `~/.local/share/mmex`
- Temp folder: `~/.mmex_<userid>_tmp/`
- Resources: `/usr/share/mmex/res/`

**Desktop Integration** [CMakeLists.txt:676-733]():
- `.desktop` file installation to `share/applications`
- MIME type registration: `share/mime/packages`
- AppStream metadata generation from NEWS file
- Icon installation: `share/icons/hicolor/scalable/apps`

**Sources:** [src/mmex.cpp:327-342](), [src/mmex.cpp:413-415](), [CMakeLists.txt:531-549](), [CMakeLists.txt:676-733]()

---

## Version Information and Build System

Version information is extracted at build time from the NEWS file and embedded into the application.

### Version Extraction Process

```mermaid
graph LR
    NEWS["NEWS file<br/>Version X.Y.Z format"]
    CMake["CMakeLists.txt<br/>Regex parsing"]
    BuildH["src/build.h<br/>Generated"]
    Compiled["Compiled into<br/>mmex executable"]
    
    NEWS -->|"file(STRINGS...)"| CMake
    CMake -->|"REGEX matching"| Extract["Extract:<br/>MAJOR.MINOR.PATCH<br/>Alpha/Beta/RC<br/>Release number"]
    Extract -->|"FILE(WRITE...)"| BuildH
    BuildH -->|"#include"| Compiled
```

**Version Format**: `MAJOR.MINOR.PATCH[-TYPE[.NUMBER]]`
- Examples: `1.7.0`, `1.7.0-alpha`, `1.7.0-alpha.1`, `1.7.0-rc.3`

**Build Information Generated** [CMakeLists.txt:103-106]():

File: `src/build.h`
```cpp
#define BUILD_DATE __DATE__
#define BUILD_TIME __TIME__
#define MMEX_VERSION_WITH_UNSTABLE "X.Y.Z[-type[.N]]"
```

**Git Information** [CMakeLists.txt:108-127]():
- `GIT_BRANCH`: Current branch name
- `GIT_COMMIT_HASH`: Abbreviated commit hash
- `GIT_COMMIT_DATE`: Commit date (ISO format)

These are used for version display and diagnostics throughout the application.

**Sources:** [CMakeLists.txt:20-106](), [CMakeLists.txt:108-127]()

---

## Summary: Key Classes and Functions

| Component | Location | Purpose |
|-----------|----------|---------|
| `mmGUIApp` | [src/mmex.h](), [src/mmex.cpp]() | Main application class, extends wxApp |
| `OnInit()` | [src/mmex.cpp:432-460]() | Entry point with exception handling |
| `OnInitImpl()` | [src/mmex.cpp:234-429]() | Actual initialization logic |
| `OnCmdLineParsed()` | [src/mmex.cpp:150-165]() | Command-line argument processing |
| `setGUILanguage()` | [src/mmex.cpp:72-143]() | Localization setup with fallback |
| `OnExit()` | [src/mmex.cpp:462-493]() | Cleanup and shutdown |
| `HandleEvent()` | [src/mmex.cpp:193-207]() | Event exception wrapper |
| `OnFatalException()` | [src/mmex.cpp:228-231]() | Fatal error reporting |
| `mmex::GetUserDir()` | [src/paths.cpp:78-103]() | User directory with portable mode detection |
| `mmex::isPortableMode()` | [src/paths.cpp:121-125]() | Portable mode check |
| `mmex::getTempFolder()` | [src/paths.cpp:280-286]() | Temporary resource folder path |
| `mmDBWrapper::Open()` | [src/dbwrapper.cpp:39-129]() | Database opening with encryption support |

**Sources:** All files in this document, particularly [src/mmex.cpp](), [src/mmex.h](), [src/paths.cpp](), [src/paths.h](), [src/dbwrapper.cpp](), [CMakeLists.txt]()

---

