<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 13 Settings and Configuration · fetched 2026-11-12 -->

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/constants.cpp](src/constants.cpp)
- [src/constants.h](src/constants.h)
- [src/dbwrapper.cpp](src/dbwrapper.cpp)
- [src/dbwrapper.h](src/dbwrapper.h)
- [src/images_list.cpp](src/images_list.cpp)
- [src/images_list.h](src/images_list.h)
- [src/mmex.cpp](src/mmex.cpp)
- [src/mmex.h](src/mmex.h)
- [src/mmframe.cpp](src/mmframe.cpp)
- [src/mmframe.h](src/mmframe.h)
- [src/mmframereport.cpp](src/mmframereport.cpp)
- [src/util.cpp](src/util.cpp)
- [src/util.h](src/util.h)

</details>



## Purpose and Scope

This page documents the settings and configuration system in MoneyManagerEx, including how application preferences are stored, retrieved, and managed across multiple storage locations. This covers the architecture of the settings system, the various settings categories, theme configuration, and window state persistence.

For information about database management and file operations, see [Database Management](#2.1). For theme loading and icon management details, see [Theme and Icon System](#3.3).

---

## Settings Architecture Overview

MoneyManagerEx employs a dual-database architecture for settings storage: global application settings are stored in `mmexini.db3`, while database-specific settings are stored within each user database file.

### Storage Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP["mmGUIApp<br/>Application Instance"]
        FRAME["mmGUIFrame<br/>Main Window"]
        OPTIONDLG["mmOptionDialog<br/>Settings Dialog"]
    end
    
    subgraph "Settings Management Layer"
        OPTION["Option Singleton<br/>option.h/cpp"]
        MODEL_SETTING["Model_Setting<br/>Global Settings"]
        MODEL_INFO["Model_Infotable<br/>DB-Specific Settings"]
    end
    
    subgraph "Storage Layer"
        SETTINGSDB[("mmexini.db3<br/>Settings Database<br/>SETTING_V1 table")]
        USERDB[("user.mmb<br/>User Database<br/>INFOTABLE_V1 table")]
    end
    
    subgraph "Configuration Sources"
        CMDLINE["Command Line<br/>--mmexini parameter"]
        DEFAULTS["Default Values<br/>Hardcoded"]
        THEME["Theme Files<br/>.mmextheme"]
    end
    
    APP -->|"load() at startup"| OPTION
    FRAME -->|"access settings"| OPTION
    OPTIONDLG -->|"modify settings"| OPTION
    
    OPTION -->|"reads/writes"| MODEL_SETTING
    OPTION -->|"reads/writes"| MODEL_INFO
    
    MODEL_SETTING -->|"CRUD operations"| SETTINGSDB
    MODEL_INFO -->|"CRUD operations"| USERDB
    
    CMDLINE -->|"specify location"| SETTINGSDB
    DEFAULTS -->|"initial values"| OPTION
    THEME -->|"color/icon metadata"| MODEL_INFO
```

**Diagram: Settings Storage and Access Pattern**

The settings system uses three main components:
- **Option singleton**: High-level API for accessing settings with type safety and defaults
- **Model_Setting**: Persistent storage for global application settings
- **Model_Infotable**: Persistent storage for database-specific settings

Sources: [src/mmex.cpp:234-256](), [src/mmframe.cpp:279-413](), [src/util.cpp:208-217]()

---

## Settings Storage Components

### Model_Setting: Global Application Settings

The `Model_Setting` class manages settings stored in the `mmexini.db3` database, which are shared across all user databases.

```mermaid
graph LR
    subgraph "Model_Setting Interface"
        GET_BOOL["getBool(key, default)"]
        GET_INT["getInt(key, default)"]
        GET_STRING["getString(key, default)"]
        SET_BOOL["setBool(key, value)"]
        SET_INT["setInt(key, value)"]
        SET_STRING["setString(key, value)"]
    end
    
    subgraph "Storage"
        TABLE["SETTING_V1 table<br/>in mmexini.db3"]
    end
    
    subgraph "Example Keys"
        LASTFILE["LASTFILENAME"]
        AUIPERSP["AUIPERSPECTIVE"]
        ORIGIN["ORIGINX, ORIGINY"]
        SIZE["SIZEW, SIZEH"]
        MAXIMIZED["ISMAXIMIZED"]
        SHOWBEGIN["SHOWBEGINAPP"]
        SHOWTOOL["SHOWTOOLBAR"]
        UPDATECHECK["UPDATECHECK"]
    end
    
    GET_BOOL --> TABLE
    SET_BOOL --> TABLE
    GET_INT --> TABLE
    SET_INT --> TABLE
    GET_STRING --> TABLE
    SET_STRING --> TABLE
    
    TABLE --> LASTFILE
    TABLE --> AUIPERSP
    TABLE --> ORIGIN
    TABLE --> SIZE
    TABLE --> MAXIMIZED
    TABLE --> SHOWBEGIN
    TABLE --> SHOWTOOL
    TABLE --> UPDATECHECK
```

**Diagram: Model_Setting Key-Value Storage**

Key global settings managed by `Model_Setting`:

| Setting Key | Type | Purpose | Default |
|------------|------|---------|---------|
| `LASTFILENAME` | String | Last opened database file path | Empty |
| `AUIPERSPECTIVE` | String | wxAuiManager window layout state | Empty |
| `ORIGINX`, `ORIGINY` | Integer | Window position | Monitor-based |
| `SIZEW`, `SIZEH` | Integer | Window dimensions | Monitor-based |
| `ISMAXIMIZED` | Boolean | Window maximized state | true |
| `SHOWBEGINAPP` | Boolean | Show startup dialog | true |
| `SHOWTOOLBAR` | Boolean | Toolbar visibility | true |
| `UPDATECHECK` | Boolean | Automatic update checking | true |
| `BACKUPDB_UPDATE` | Boolean | Backup on database update | false |
| `MAX_BACKUP_FILES` | Integer | Maximum backup files to keep | 4 |

Sources: [src/mmframe.cpp:303-338](), [src/mmframe.cpp:710-733](), [src/mmex.cpp:241-253]()

### Model_Infotable: Database-Specific Settings

The `Model_Infotable` class stores settings within each user database, allowing different configurations per database file.

```mermaid
graph TB
    subgraph "Database-Specific Settings"
        COLORS["User-Defined Colors<br/>USER_COLOR1-7"]
        HIDDEN["Hidden Reports<br/>HIDDEN_REPORTS array"]
        NAVSTATE["Navigation Tree State<br/>NAV_TREE_STATUS JSON"]
        DATERANGE["Date Range Definitions<br/>JSON format"]
        USAGESTAT["Usage Statistics<br/>ISUSED flag"]
    end
    
    subgraph "Model_Infotable Methods"
        GETBOOL["getBool(key, default)"]
        SETBOOL["setBool(key, value)"]
        GETCOLOUR["getColour(key, default)"]
        SETCOLOUR["setColour(key, value)"]
        GETARRAY["getArrayString(key)"]
        SETARRAY["setArrayString(key, array)"]
    end
    
    COLORS --> GETCOLOUR
    COLORS --> SETCOLOUR
    HIDDEN --> GETARRAY
    HIDDEN --> SETARRAY
    NAVSTATE --> GETARRAY
    NAVSTATE --> SETARRAY
    DATERANGE --> GETARRAY
    USAGESTAT --> GETBOOL
    USAGESTAT --> SETBOOL
```

**Diagram: Model_Infotable Database-Specific Configuration**

Common database-specific settings:

| Setting Key | Type | Purpose |
|------------|------|---------|
| `USER_COLOR1-7` | Color | User-defined transaction colors |
| `HIDDEN_REPORTS` | Array | List of hidden report names |
| `NAV_TREE_STATUS` | JSON | Navigation tree expand/collapse state |
| `ISUSED` | Boolean | Database in-use lock flag |

Sources: [src/util.cpp:208-217](), [src/mmframe.cpp:466-469](), [src/mmframereport.cpp:120]()

### Option Singleton: Unified Settings Access

The `Option` singleton provides a high-level API for accessing settings with type-safe methods and default value handling.

```mermaid
graph TB
    subgraph "Option Singleton API"
        LOAD["load(bool)"]
        GETLANG["getLanguageID()"]
        SETLANG["setLanguage(wxLanguage)"]
        GETDATE["getDateFormat()"]
        GETICONSIZE["getIconSize()"]
        GETNAVSIZE["getNavigationIconSize()"]
        GETCHECKNEWS["getCheckNews()"]
        GETFINANCIAL["getFinancialFirstDay()<br/>getFinancialFirstMonth()"]
        GETDBUPDATE["getDatabaseUpdated()"]
        SETDBUPDATE["setDatabaseUpdated(bool)"]
    end
    
    subgraph "Backing Storage"
        MODELSETTING["Model_Setting"]
        MODELINFO["Model_Infotable"]
        MEMORY["In-Memory Cache"]
    end
    
    LOAD -->|"reads from"| MODELSETTING
    LOAD -->|"reads from"| MODELINFO
    LOAD -->|"populates"| MEMORY
    
    GETLANG --> MEMORY
    SETLANG --> MEMORY
    SETLANG --> MODELSETTING
    GETDATE --> MEMORY
    GETICONSIZE --> MEMORY
    GETNAVSIZE --> MEMORY
    GETCHECKNEWS --> MEMORY
    GETFINANCIAL --> MEMORY
    GETDBUPDATE --> MEMORY
    SETDBUPDATE --> MEMORY
```

**Diagram: Option Singleton Access Pattern**

The `Option` singleton is loaded once at application startup [src/mmex.cpp:256]() and caches settings in memory for fast access throughout the application lifecycle.

Sources: [src/mmex.cpp:256](), [src/mmframe.cpp:311](), [src/util.cpp:47]()

---

## Settings Categories

MMEX organizes settings into logical categories, typically presented as tabs or sections in the settings dialog.

### Category Structure

```mermaid
graph TB
    SETTINGS["mmOptionDialog<br/>Settings Dialog"]
    
    SETTINGS --> GENERAL["General Settings<br/>GENERAL icon"]
    SETTINGS --> VIEW["View Settings<br/>VIEW icon"]
    SETTINGS --> TRANSACTION["Transaction Settings"]
    SETTINGS --> NETWORK["Network Settings<br/>NETWORK icon"]
    SETTINGS --> ATTACHMENT["Attachment Settings<br/>ATTACHMENTS icon"]
    SETTINGS --> MISC["Miscellaneous<br/>OTHERS icon"]
    
    GENERAL --> LANG["Language Selection"]
    GENERAL --> DATE["Date Format"]
    GENERAL --> CURRENCY["Base Currency"]
    GENERAL --> FINANCIAL["Financial Year Start"]
    
    VIEW --> THEME["Theme Selection"]
    VIEW --> ICONS["Icon Size"]
    VIEW --> TOOLBAR["Toolbar Visibility"]
    VIEW --> TOOLTIPS["Tooltip Settings"]
    VIEW --> BUDGET["Budget Display Options"]
    
    TRANSACTION --> SOUND["Transaction Sound"]
    TRANSACTION --> DATEDEFAULT["Default Date Behavior"]
    TRANSACTION --> STATEDEFAULT["Default Status on Paste"]
    
    NETWORK --> PROXY["Proxy Settings"]
    NETWORK --> WEBAPP["WebApp Integration"]
    NETWORK --> UPDATES["Update Checking"]
    NETWORK --> USAGE["Usage Statistics"]
    
    ATTACHMENT --> FOLDER["Attachment Folder"]
    ATTACHMENT --> TRASH["Deleted Items Handling"]
    
    MISC --> VARIOUS["Various Options"]
```

**Diagram: Settings Category Organization**

Sources: [src/images_list.cpp:126-131](), [src/constants.cpp:105-110](), [src/mmframe.h:56]()

### General Settings

General settings control fundamental application behavior.

| Setting | Constant/Key | Type | Description |
|---------|-------------|------|-------------|
| Language | `LANGUAGE_PARAMETER` | wxLanguage | GUI display language (22 supported languages) |
| Date Format | Via `Option` | String | Date display format (e.g., "%Y-%m-%d", "%d/%m/%Y") |
| Base Currency | Via `Model_Currency` | String | Default currency for the application |
| Financial Year Start | `FinancialFirstDay`<br/>`FinancialFirstMonth` | Integer<br/>Month | Custom financial year start date |
| Show Begin Dialog | `SHOWBEGINAPP` | Boolean | Display startup dialog on launch |
| Check for Updates | `UPDATECHECK` | Boolean | Automatic update checking |

The language setting is managed through wxWidgets' translation system [src/mmex.cpp:72-143](). When the language is changed, the application loads the appropriate `.mo` catalog file and updates the GUI.

Sources: [src/constants.cpp:189-195](), [src/mmex.cpp:67-143](), [src/util.cpp:565-579]()

### View Settings

View settings control visual appearance and UI element visibility.

```mermaid
graph LR
    subgraph "View Settings"
        THEME["Theme/Color Scheme"]
        ICONS["Icon Sizes"]
        VISIBILITY["UI Element Visibility"]
        DISPLAY["Display Options"]
    end
    
    subgraph "Theme Components"
        THEMEFILES[".mmextheme files"]
        METADATA["Theme Metadata JSON"]
        COLORS["Color Definitions"]
        SVGICONS["SVG Icon Files"]
    end
    
    subgraph "Visibility Toggles"
        TOOLBAR2["SHOWTOOLBAR"]
        LINKS["Show Links"]
        SHAREACCTS["Hide Share Accounts"]
        DELTRANS["Hide Deleted Transactions"]
    end
    
    subgraph "Display Preferences"
        BUDGETFY["Budget Financial Years"]
        BUDGETTRANS["Budget Transfer Total"]
        BUDGETCAT["Budget Category Summary"]
        IGNOREFUTURE["Ignore Future Transactions"]
        TOOLTIPS2["Show Tooltips"]
        MONEYTIPS["Show Money Tips"]
    end
    
    THEME --> THEMEFILES
    THEMEFILES --> METADATA
    THEMEFILES --> COLORS
    THEMEFILES --> SVGICONS
    
    VISIBILITY --> TOOLBAR2
    VISIBILITY --> LINKS
    VISIBILITY --> SHAREACCTS
    VISIBILITY --> DELTRANS
    
    DISPLAY --> BUDGETFY
    DISPLAY --> BUDGETTRANS
    DISPLAY --> BUDGETCAT
    DISPLAY --> IGNOREFUTURE
    DISPLAY --> TOOLTIPS2
    DISPLAY --> MONEYTIPS
```

**Diagram: View Settings Structure**

Icon size options:
- Navigation tree icons: 16, 24, 32, or 48 pixels [src/images_list.cpp:202]()
- Toolbar icons: Similar size options
- High-DPI support through wxBitmapBundle and SVG rendering

Sources: [src/mmframe.cpp:187-196](), [src/images_list.cpp:200-204](), [src/mmframe.cpp:338]()

### Transaction Settings

Transaction-specific behavior settings.

| Setting | Constant | Type | Description |
|---------|----------|------|-------------|
| Transaction Sound | `INIDB_USE_TRANSACTION_SOUND` | Boolean | Play sound on transaction save |
| Use Original Date on Copy/Paste | `INIDB_USE_ORG_DATE_COPYPASTE` | Boolean | Preserve date when copying transactions |
| Use Original Date on Duplicate | `INIDB_USE_ORG_DATE_DUPLICATE` | Boolean | Preserve date when duplicating |
| Use Original State on Duplicate/Paste | `INIDB_USE_ORG_STATE_DUPLICATE_PASTE` | Boolean | Preserve status when duplicating/pasting |

Sources: [src/constants.cpp:190-193]()

### Network Settings

Network and online service settings.

| Setting | Constant/Key | Type | Description |
|---------|-------------|------|-------------|
| Send Usage Statistics | `INIDB_SEND_USAGE_STATS` | String | User consent for anonymous usage data |
| Refresh Stock Quotes on Open | `REFRESH_STOCK_QUOTES_ON_OPEN` | Boolean | Auto-update stock prices at startup |
| Check News | Via `Option` | Boolean | Check RSS news feed |
| WebApp Integration | Via `mmWebApp` | Various | Cloud sync settings |

Sources: [src/constants.cpp:194](), [src/mmframe.cpp:404-409](), [src/mmframe.cpp:310-312]()

### Attachment Settings

File attachment configuration.

Attachment folder location can use special tokens:
- `%DOCUMENTS%` → User's documents folder
- `%DATABASE%` → Database file directory
- `%USERPROFILE%` → User profile directory
- `%APPDATA%` → Application data directory

Sources: [src/constants.cpp:201-204]()

---

## Theme and Appearance Configuration

Themes in MMEX are packaged as `.mmextheme` ZIP archives containing SVG icons and a `_theme.json` metadata file.

### Theme Metadata Structure

```mermaid
graph TB
    subgraph "Theme File (.mmextheme)"
        ZIP["ZIP Archive"]
    end
    
    subgraph "Theme Contents"
        META["_theme.json<br/>Theme Metadata"]
        SVGICONS["*.svg<br/>Icon Files"]
        DARKSVG["dark-*.svg<br/>Dark Mode Variants"]
    end
    
    subgraph "Metadata Fields"
        NAME["theme/name"]
        AUTHOR["theme/author"]
        DESC["theme/description"]
        URL["colors/url"]
    end
    
    subgraph "Color Definitions"
        NAV["navigationPanel<br/>navigationPanelFont"]
        TOOLBAR["toolbar"]
        BUTTON["button"]
        LIST["listPanel<br/>list<br/>listAlternative1/2"]
        REPORT["reports/altRow<br/>reports/credit<br/>reports/debit"]
        HTML["htmlPanel/background<br/>htmlPanel/foreColor"]
    end
    
    ZIP --> META
    ZIP --> SVGICONS
    ZIP --> DARKSVG
    
    META --> NAME
    META --> AUTHOR
    META --> DESC
    META --> URL
    
    META --> NAV
    META --> TOOLBAR
    META --> BUTTON
    META --> LIST
    META --> REPORT
    META --> HTML
```

**Diagram: Theme Package Structure**

### Theme Metadata Fields

The `_theme.json` file contains metadata and color definitions. Key metadata items [src/images_list.cpp:154-198]():

| Metadata ID | JSON Path | Type | Mandatory | Description |
|------------|-----------|------|-----------|-------------|
| `THEME_NAME` | `/theme/name` | String | Yes | Theme display name |
| `THEME_AUTHOR` | `/theme/author` | String | No | Theme creator |
| `THEME_DESCRIPTION` | `/theme/description` | String | Yes | Theme description |
| `THEME_URL` | `/colors/url` | String | No | Related URL |

### Color Settings

Themes define colors for various UI elements:

| Color ID | JSON Path | Default | Purpose |
|---------|-----------|---------|---------|
| `COLOR_NAVPANEL` | `/colors/navigationPanel` | System color | Navigation tree background |
| `COLOR_NAVPANEL_FONT` | `/colors/navigationPanelFont` | Auto | Navigation tree text |
| `COLOR_TOOLBAR` | `/colors/toolbar` | System 3D face | Toolbar background |
| `COLOR_BUTTON` | `/colors/button` | System color | Button color |
| `COLOR_LISTPANEL` | `/colors/listPanel` | System 3D face | List panel background |
| `COLOR_LIST` | `/colors/list` | #FFFFFF | List background |
| `COLOR_LISTALT0` | `/colors/listAlternative1` | #F0F5EB | First alternate row |
| `COLOR_LISTALT0A` | `/colors/listAlternative2` | #E0E7F0 | Second alternate row |
| `COLOR_LISTTOTAL` | `/colors/listTotal` | #7486A8 | Total row color |
| `COLOR_LISTBORDER` | `/colors/listBorder` | #000000 | List border |
| `COLOR_LISTFUTURE` | `/colors/listFutureDate` | #7486A8 | Future date indicator |

Report-specific colors:

| Color ID | JSON Path | Default | Purpose |
|---------|-----------|---------|---------|
| `COLOR_REPORT_ALTROW` | `/colors/reports/altRow` | #F5F5F5 | Report alternate row |
| `COLOR_REPORT_CREDIT` | `/colors/reports/credit` | #50B381 | Credit/income |
| `COLOR_REPORT_DEBIT` | `/colors/reports/debit` | #F75E51 | Debit/expense |
| `COLOR_REPORT_DELTA` | `/colors/reports/delta` | #008FFB | Change indicator |
| `COLOR_REPORT_PERF` | `/colors/reports/perf` | #FF6307 | Performance indicator |
| `COLOR_REPORT_FORECOLOR` | `/colors/reports/foreColor` | #373D3F | Report text color |
| `COLOR_REPORT_PALETTE` | `/colors/reports/palette` | Multi-color string | Chart color palette |

Sources: [src/images_list.cpp:154-198](), [src/images_list.cpp:286-414]()

### Dark Mode Support

Themes can provide dark mode variants of icons by prefixing SVG files with `dark-`. The theme loading system detects dark mode capability [src/images_list.cpp:347-361]() and selects appropriate icon variants based on the system theme [src/mmex.cpp:334-340]().

```mermaid
graph LR
    DETECT["Detect System Theme"]
    CHECK["Check for dark-* files"]
    LOAD["Load Icon Variant"]
    
    DETECT -->|"Dark Mode"| CHECK
    DETECT -->|"Light Mode"| CHECK
    
    CHECK -->|"dark-*.svg exists"| DARKLOAD["Load dark-*.svg"]
    CHECK -->|"dark-*.svg missing"| LIGHTLOAD["Load *.svg"]
    
    DARKLOAD --> LOAD
    LIGHTLOAD --> LOAD
```

**Diagram: Dark Mode Icon Selection**

Sources: [src/images_list.cpp:347-361](), [src/mmex.cpp:334-340]()

### Theme Loading Process

```mermaid
sequenceDiagram
    participant APP as mmGUIApp
    participant FRAME as mmGUIFrame
    participant LOAD as LoadTheme()
    participant ZIP as Theme ZIP
    participant META as Metadata Parser
    participant CACHE as Icon Cache
    
    APP->>FRAME: Initialize
    FRAME->>LOAD: LoadTheme()
    LOAD->>ZIP: Open .mmextheme file
    
    ZIP->>META: Read _theme.json
    META->>META: Parse JSON metadata
    META->>META: Extract color definitions
    
    ZIP->>CACHE: Extract SVG files
    CACHE->>CACHE: Process icon size variants
    CACHE->>CACHE: Render to wxBitmapBundle
    
    LOAD-->>FRAME: Theme ready
```

**Diagram: Theme Loading Sequence**

Theme files are scanned from the resources directory, and the selected theme is loaded into memory. Icons are rendered at multiple sizes (16, 24, 32, 48 pixels) to support different UI contexts and HiDPI displays.

Sources: [src/images_list.cpp:286-414](), [src/mmframe.cpp:316]()

---

## Language and Localization Settings

MMEX supports 22 languages through the wxWidgets translation system and Gettext catalogs.

### Language Selection Architecture

```mermaid
graph TB
    subgraph "Language Setting Storage"
        OPTION_LANG["Option::getLanguageID()"]
        MODEL_LANG["Model_Setting<br/>LANGUAGE key"]
    end
    
    subgraph "Translation System"
        WXTRANS["wxTranslations"]
        CATALOG["*.mo Catalog Files"]
        LOCALE["wxLocale"]
    end
    
    subgraph "Language Change Process"
        SETGUI["mmGUIApp::setGUILanguage()"]
        LOADCAT["Load Catalog"]
        VALIDATE["Validate Translation"]
    end
    
    OPTION_LANG -->|"reads from"| MODEL_LANG
    
    SETGUI -->|"creates"| WXTRANS
    SETGUI -->|"sets language"| WXTRANS
    WXTRANS -->|"loads"| CATALOG
    WXTRANS -->|"adds catalog"| LOADCAT
    
    LOADCAT -->|"success"| VALIDATE
    LOADCAT -->|"failure"| FALLBACK["Fallback to English"]
    
    VALIDATE -->|"store"| MODEL_LANG
```

**Diagram: Language Selection and Loading**

### Supported Languages

The application supports these languages (from locale list in [src/constants.cpp:227-401]()):

- English (en_US, en_GB, and variants)
- Spanish (es_ES, es_MX, and variants)
- French (fr_FR, fr_CA, and variants)
- German (de_DE, de_AT, de_CH)
- Italian (it_IT)
- Portuguese (pt_PT, pt_BR)
- Russian (ru_RU)
- Chinese (zh_CN, zh_TW)
- Japanese (ja_JP)
- Polish (pl_PL)
- And 12 additional languages

### Language Change Process

When the user changes the language [src/mmex.cpp:72-143]():

1. `mmGUIApp::setGUILanguage(wxLanguage lang)` is called
2. A new `wxTranslations` object is created
3. The standard catalog is added for common UI elements
4. The `mmex` catalog is loaded for the selected language
5. If the catalog is found, the language is set and stored
6. If not found, a list of available languages is shown
7. The setting is persisted via `Option::instance().setLanguage(lang)`

Sources: [src/mmex.cpp:67-143](), [src/constants.cpp:189]()

---

## Window State Persistence

MMEX saves and restores window position, size, and layout state between sessions.

### Persisted Window Properties

```mermaid
graph TB
    subgraph "Window State Settings"
        ORIGIN["ORIGINX, ORIGINY<br/>Window Position"]
        SIZE["SIZEW, SIZEH<br/>Window Dimensions"]
        MAX["ISMAXIMIZED<br/>Maximized State"]
        AUI["AUIPERSPECTIVE<br/>Panel Layout"]
        TOOLBAR_VIS["SHOWTOOLBAR<br/>Toolbar Visibility"]
    end
    
    subgraph "Save Process"
        DETECT["Detect Window State"]
        VALIDATE["Validate Position"]
        SAVE["Model_Setting::save()"]
    end
    
    subgraph "Restore Process"
        LOAD["Model_Setting::load()"]
        FITCHECK["Check Display Fit"]
        APPLY["Apply to Window"]
    end
    
    DETECT -->|"on shutdown"| VALIDATE
    VALIDATE -->|"ignore if iconized"| SAVE
    
    LOAD -->|"on startup"| FITCHECK
    FITCHECK -->|"fits display"| APPLY
    FITCHECK -->|"out of bounds"| DEFAULT["Use Default Position"]
    DEFAULT --> APPLY
    
    SAVE --> ORIGIN
    SAVE --> SIZE
    SAVE --> MAX
    SAVE --> AUI
    SAVE --> TOOLBAR_VIS
```

**Diagram: Window State Persistence Flow**

### Save Process

Window state is saved during application shutdown [src/mmframe.cpp:710-733]():

1. Check if window is iconized (minimized) - if so, restore it first
2. Call `GetPosition()` to retrieve X, Y coordinates
3. Call `GetSize()` to retrieve width and height
4. Call `IsMaximized()` to get maximized state
5. Store values in `Model_Setting` with keys `ORIGINX`, `ORIGINY`, `SIZEW`, `SIZEH`, `ISMAXIMIZED`
6. Save wxAuiManager perspective string to `AUIPERSPECTIVE`

### Restore Process

Window state is restored during application initialization [src/mmex.cpp:353-422]():

1. Load default values based on primary monitor geometry
2. Retrieve saved values from `Model_Setting`
3. Check if saved position fits on any available display:
   - Exact fit check
   - Partial fit check (at least 20% visible)
4. If position doesn't fit any display, use default values
5. Apply position and size to window
6. Restore maximized state if `ISMAXIMIZED` is true
7. Load wxAuiManager perspective to restore panel layout

### Multi-Monitor Validation

The application validates that the saved window position is visible on at least one connected display [src/mmex.cpp:365-401](). This prevents the window from appearing off-screen when monitor configurations change.

Sources: [src/mmframe.cpp:710-733](), [src/mmex.cpp:353-422]()

---

## wxAuiManager Perspective Persistence

The wxAuiManager perspective string encodes the complete layout state of dockable panels, including:
- Panel positions (left, right, top, bottom, center)
- Panel sizes
- Docking states (docked, floating, hidden)
- Toolbar positions and visibility

The perspective is saved as a single string [src/mmframe.cpp:717]() and restored at startup [src/mmframe.cpp:332](). This allows MMEX to preserve complex window layouts across sessions.

```mermaid
graph LR
    MANAGER["wxAuiManager"]
    SAVE["SavePerspective()"]
    LOAD["LoadPerspective()"]
    STRING["AUIPERSPECTIVE string"]
    
    MANAGER -->|"on close"| SAVE
    SAVE --> STRING
    STRING -->|"on startup"| LOAD
    LOAD --> MANAGER
```

**Diagram: AUI Perspective Persistence**

Sources: [src/mmframe.cpp:331-332](), [src/mmframe.cpp:717]()

---

## Configuration File Locations

### Settings Database Location

The `mmexini.db3` file is located based on the following priority:

1. **Command-line parameter**: `--mmexini <path>` [src/mmex.cpp:46-50]()
2. **User home directory**: Platform-specific default
3. **Application directory**: For portable mode

The location is determined by `mmex::getPathUser(mmex::SETTINGS)` [src/mmex.cpp:241]().

### User Database Settings

Each user database file (`.mmb`) contains its own `INFOTABLE_V1` table with database-specific settings. These settings include:
- User-defined colors
- Hidden reports list  
- Navigation tree state
- Custom date ranges

### Resource Files

Theme files and other resources are loaded from:
- **Installed mode**: System resource directory
- **Portable mode**: Application subdirectories
- **Virtual filesystem**: Resources are copied to memory on platforms like Windows and macOS [src/mmex.cpp:272-297]()

Sources: [src/mmex.cpp:241-249](), [src/mmex.cpp:272-325]()

---

## Settings Access Patterns

### Read-Only Access

Most code reads settings through the `Option` singleton:

```cpp
// Example: Check if news should be fetched
if (Option::instance().getCheckNews())
    getNewsRSS(websiteNewsArray_);
```

### Modification Pattern

Settings are typically modified through dialogs:

```mermaid
sequenceDiagram
    participant USER as User
    participant DLG as mmOptionDialog
    participant OPT as Option Singleton
    participant MODEL as Model_Setting
    participant DB as mmexini.db3
    
    USER->>DLG: Open Preferences
    DLG->>OPT: Load current values
    OPT->>MODEL: Read settings
    MODEL->>DB: SELECT queries
    DB-->>DLG: Display values
    
    USER->>DLG: Modify settings
    USER->>DLG: Click OK
    
    DLG->>OPT: Save changes
    OPT->>MODEL: Write settings
    MODEL->>DB: UPDATE queries
    
    DLG->>DLG: Apply changes to UI
```

**Diagram: Settings Modification Flow**

### Startup Loading Sequence

```mermaid
sequenceDiagram
    participant MAIN as main()
    participant APP as mmGUIApp::OnInit()
    participant SETTING as Model_Setting
    participant OPTION as Option::load()
    participant FRAME as mmGUIFrame constructor
    
    MAIN->>APP: Start
    APP->>APP: Open mmexini.db3
    APP->>SETTING: Initialize instance
    APP->>OPTION: load(false)
    OPTION->>SETTING: Read all settings
    OPTION->>OPTION: Cache in memory
    
    APP->>FRAME: Create main window
    FRAME->>OPTION: getIconSize()
    FRAME->>OPTION: getDateFormat()
    FRAME->>SETTING: Read window position/size
    FRAME->>FRAME: Apply settings to UI
```

**Diagram: Settings Loading at Startup**

Sources: [src/mmex.cpp:234-256](), [src/mmframe.cpp:279-413]()

---

## Notable Setting Constants

### Boolean Flags

| Constant | Purpose |
|----------|---------|
| `INIDB_USE_TRANSACTION_SOUND` | Play sound on transaction save |
| `INIDB_USE_ORG_DATE_COPYPASTE` | Preserve original date on copy/paste |
| `INIDB_USE_ORG_DATE_DUPLICATE` | Preserve original date on duplicate |
| `INIDB_USE_ORG_STATE_DUPLICATE_PASTE` | Preserve status on duplicate/paste |
| `INIDB_SEND_USAGE_STATS` | Send anonymous usage statistics |

### Special Settings

| Setting | Key/Constant | Type | Purpose |
|---------|-------------|------|---------|
| News Last Read | `INIDB_NEWS_LAST_READ_DATE` | ISO Date | Track last news check date |
| Language | `LANGUAGE_PARAMETER` | String | GUI language code |
| Last Filename | `LASTFILENAME` | String | Most recently opened database |
| AUI Perspective | `AUIPERSPECTIVE` | String | Window layout configuration |

Sources: [src/constants.cpp:189-207]()

---

## Summary

The MMEX settings system provides a robust, multi-layered configuration architecture:

- **Dual storage**: Global settings in `mmexini.db3`, database-specific settings in user databases
- **Singleton access**: The `Option` class provides a unified, type-safe API
- **Theme system**: Pluggable themes with JSON metadata and SVG icons
- **State persistence**: Window position, size, and layout preserved across sessions
- **Multi-language**: 22 supported languages with Gettext integration
- **Validation**: Position validation for multi-monitor setups

This architecture allows MMEX to maintain both global application preferences and per-database configurations, while providing a clean API for accessing settings throughout the codebase.

Sources: [src/mmex.cpp:234-461](), [src/mmframe.cpp:279-795](), [src/images_list.cpp:154-414](), [src/constants.cpp:189-207]()

---

