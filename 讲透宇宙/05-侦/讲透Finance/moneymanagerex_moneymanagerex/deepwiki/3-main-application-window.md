<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 3 Main Application Window · fetched 2026-11-12 -->

# Main Application Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/constants.cpp](src/constants.cpp)
- [src/constants.h](src/constants.h)
- [src/images_list.cpp](src/images_list.cpp)
- [src/images_list.h](src/images_list.h)
- [src/mmframe.cpp](src/mmframe.cpp)
- [src/mmframe.h](src/mmframe.h)
- [src/mmframereport.cpp](src/mmframereport.cpp)
- [src/util.cpp](src/util.cpp)
- [src/util.h](src/util.h)

</details>



## Purpose and Scope

This document describes the architecture of the main application window (`mmGUIFrame`), which serves as the primary container and coordinator for all user interface components in MoneyManagerEx. The main window manages the application lifecycle, coordinates between the navigation system and content panels, and integrates the menu bar, toolbar, and status bar into a unified interface using wxWidgets' Advanced User Interface (AUI) framework.

For information about the navigation tree structure and content switching, see [Navigation System](#3.1). For details about individual panel implementations, see [Panel Architecture](#3.2). For theme and icon management, see [Theme and Icon System](#3.3).

## Main Window Class: mmGUIFrame

The `mmGUIFrame` class ([src/mmframe.h:71-438]()) inherits from `wxFrame` and serves as the top-level window for the entire application. It is instantiated by `mmGUIApp` during application startup and remains active throughout the application lifecycle.

### Class Structure

```mermaid
classDiagram
    class wxFrame {
        <<wxWidgets>>
    }
    
    class mmGUIFrame {
        -mmGUIApp* m_app
        -wxAuiManager m_mgr
        -wxTreeCtrl* m_nav_tree_ctrl
        -wxMenuBar* menuBar_
        -wxAuiToolBar* toolBar_
        -wxPanel* homePanel_
        -mmPanelBase* panelCurrent_
        -wxSharedPtr~wxSQLite3Database~ m_db
        -wxString m_filename
        -wxTimer autoRepeatTransactionsTimer_
        +mmGUIFrame(mmGUIApp*, wxString, wxPoint, wxSize)
        +~mmGUIFrame()
        +setNavTreeSection(wxString)
        +setNavTreeAccount(wxString)
        +menuPrintingEnable(bool)
        +RefreshNavigationTree()
        -createMenu()
        -createToolBar()
        -createControls()
        -createHomePage()
        -DoRecreateNavTreeControl(bool)
        -cleanup()
    }
    
    class mmGUIApp {
        <<Application Controller>>
    }
    
    class wxAuiManager {
        <<wxWidgets Layout Manager>>
        +SetManagedWindow(wxWindow*)
        +AddPane(wxWindow*, wxAuiPaneInfo)
        +LoadPerspective(wxString)
        +SavePerspective() wxString
        +Update()
    }
    
    class mmPanelBase {
        <<Abstract Base>>
    }
    
    wxFrame <|-- mmGUIFrame
    mmGUIFrame o-- mmGUIApp
    mmGUIFrame o-- wxAuiManager
    mmGUIFrame o-- mmPanelBase
```

**Sources:** [src/mmframe.h:71-438](), [src/mmframe.cpp:279-413]()

### Constructor and Initialization

The `mmGUIFrame` constructor performs a comprehensive initialization sequence:

```mermaid
sequenceDiagram
    participant App as mmGUIApp
    participant Frame as mmGUIFrame
    participant AUI as wxAuiManager
    participant DB as Database
    participant Theme as Theme System
    
    App->>Frame: mmGUIFrame(app, title, pos, size)
    Frame->>Frame: SetIcon(mmex::getProgramIcon())
    Frame->>Frame: SetMinSize(480x275)
    Frame->>AUI: SetManagedWindow(this)
    
    Frame->>Frame: Check SHOWBEGINAPP setting
    alt Show app start dialog
        Frame->>Frame: Set from_scratch = true
    else Use last database
        Frame->>Frame: Get last DB path
    end
    
    Frame->>Frame: getNewsRSS() if enabled
    Frame->>Frame: mmFontSize(this)
    Frame->>Theme: LoadTheme()
    Frame->>Frame: createMenu()
    Frame->>Frame: createControls()
    Frame->>Frame: createToolBar()
    Frame->>Frame: CreateStatusBar()
    
    Frame->>Frame: Load m_recentFiles history
    Frame->>AUI: LoadPerspective(auiPerspective)
    Frame->>AUI: AddPane(toolBar_)
    Frame->>AUI: Configure art provider colors
    Frame->>AUI: Update()
    
    alt Database file provided
        Frame->>DB: openFile(dbpath)
        Frame->>Frame: DoRecreateNavTreeControl(true)
    else No database
        Frame->>Frame: showBeginAppDialog()
    end
    
    Frame->>Frame: Setup accelerator table
    Frame->>Frame: Start autoRepeatTransactionsTimer_
```

**Sources:** [src/mmframe.cpp:279-413]()

### Key Member Variables

| Member Variable | Type | Purpose |
|----------------|------|---------|
| `m_app` | `mmGUIApp*` | Reference to application instance |
| `m_mgr` | `wxAuiManager` | Layout manager for dockable panes |
| `m_nav_tree_ctrl` | `wxTreeCtrl*` | Navigation tree control |
| `menuBar_` | `wxMenuBar*` | Main menu bar |
| `toolBar_` | `wxAuiToolBar*` | Main toolbar |
| `homePanel_` | `wxPanel*` | Container for home page content |
| `panelCurrent_` | `mmPanelBase*` | Currently active content panel |
| `m_db` | `wxSharedPtr<wxSQLite3Database>` | Database connection |
| `m_filename` | `wxString` | Currently open database file path |
| `autoRepeatTransactionsTimer_` | `wxTimer` | Timer for scheduled transaction processing |

**Sources:** [src/mmframe.h:109-139]()

## wxAuiManager Integration

MoneyManagerEx uses wxWidgets' Advanced User Interface (AUI) manager (`wxAuiManager`) to create a flexible, dockable pane layout. The AUI manager controls the position and visibility of the navigation panel, toolbar, and central content area.

### Pane Configuration

The main window consists of three primary panes managed by `wxAuiManager`:

```mermaid
graph TB
    subgraph "mmGUIFrame Window"
        Toolbar["Toolbar Pane<br/>(toolBar_)<br/>Top, Fixed Height"]
        Navigation["Navigation Pane<br/>(m_nav_tree_ctrl)<br/>Left, Min 100x100"]
        Home["Home/Content Pane<br/>(homePanel_)<br/>Center, No Border"]
    end
    
    Toolbar -->|Managed by| AUI[wxAuiManager]
    Navigation -->|Managed by| AUI
    Home -->|Managed by| AUI
```

The AUI pane setup occurs in the constructor ([src/mmframe.cpp:335-360]()):

1. **Toolbar Pane**: Added as a top toolbar pane with fixed height, not dockable to left/right
2. **Navigation Pane**: Named "Navigation", positioned left, best size 200x100, minimum 100x100
3. **Home Pane**: Center pane with no border, serves as content container

**Sources:** [src/mmframe.cpp:289-361]()

### AUI Perspective Management

The window layout (perspective) is persisted to the database and restored on startup:

```mermaid
sequenceDiagram
    participant Frame as mmGUIFrame
    participant AUI as wxAuiManager
    participant Settings as Model_Setting
    
    Note over Frame,Settings: On Startup
    Frame->>Settings: getString("AUIPERSPECTIVE")
    Settings-->>Frame: perspective string
    Frame->>AUI: LoadPerspective(perspective)
    
    Note over Frame,Settings: On Shutdown
    Frame->>AUI: SavePerspective()
    AUI-->>Frame: perspective string
    Frame->>Settings: setString("AUIPERSPECTIVE", perspective)
```

The perspective string contains serialized information about pane positions, sizes, and visibility states.

**Sources:** [src/mmframe.cpp:331-332](), [src/mmframe.cpp:717]()

### AUI Art Provider Customization

The AUI art provider is customized to match the application theme ([src/mmframe.cpp:349-355]()):

```cpp
// Custom toolbar art
toolBar_->SetArtProvider(new mmToolbarArt);

// Configure dock art colors
m_mgr.GetArtProvider()->SetColour(wxAUI_DOCKART_BACKGROUND_COLOUR, 
    mmThemeMetaColour(meta::COLOR_TOOLBAR));
m_mgr.GetArtProvider()->SetColour(wxAUI_DOCKART_SASH_COLOUR, 
    mmThemeMetaColour(meta::COLOR_LISTPANEL));
m_mgr.GetArtProvider()->SetColour(wxAUI_DOCKART_BORDER_COLOUR, 
    mmThemeMetaColour(meta::COLOR_LISTPANEL));
```

The custom `mmToolbarArt` class ([src/mmframe.cpp:94-128]()) provides themed rendering for toolbar buttons, including hover and pressed states that respect dark mode settings.

**Sources:** [src/mmframe.cpp:94-128](), [src/mmframe.cpp:349-355]()

## Window Lifecycle Management

### Initialization Sequence

The main window initialization follows this sequence:

1. **Window Setup** ([src/mmframe.cpp:289-298]()):
   - Set icon and minimum size
   - Enable fullscreen view on macOS
   - Initialize AUI manager

2. **Database Decision** ([src/mmframe.cpp:300-308]()):
   - Check for command-line database parameter
   - Check SHOWBEGINAPP setting
   - Determine if starting from scratch or loading last database

3. **News Retrieval** ([src/mmframe.cpp:310-312]()):
   - Fetch RSS news if checking is enabled

4. **UI Construction** ([src/mmframe.cpp:315-324]()):
   - Set font sizes
   - Load theme
   - Create menu bar
   - Create controls (navigation tree and home panel)
   - Create toolbar
   - Create status bar

5. **History and Perspective** ([src/mmframe.cpp:325-361]()):
   - Initialize recent files menu
   - Load AUI perspective
   - Configure panes
   - Apply theme colors

6. **License and Updates** ([src/mmframe.cpp:363-370]()):
   - Show license agreement on first run
   - Check for updates if enabled

7. **Database Loading** ([src/mmframe.cpp:372-388]()):
   - Open database file or show app start dialog
   - Recreate navigation tree
   - Load colors from database

8. **Post-Initialization** ([src/mmframe.cpp:390-412]()):
   - Setup keyboard accelerators
   - Clean deleted transactions
   - Refresh stock quotes if enabled

**Sources:** [src/mmframe.cpp:279-413]()

### Cleanup and Shutdown

The destructor and cleanup sequence ensures proper resource deallocation:

```mermaid
sequenceDiagram
    participant Frame as mmGUIFrame
    participant Nav as Navigation Tree
    participant AUI as wxAuiManager
    participant DB as Database
    participant Theme as Theme System
    
    Frame->>Frame: ~mmGUIFrame()
    Frame->>Frame: cleanup()
    
    Frame->>Frame: Stop autoRepeatTransactionsTimer_
    
    alt Filename not empty
        Frame->>Frame: saveSettings()
    end
    
    Frame->>Nav: Get rootitem
    Frame->>Frame: cleanupNavTreeControl(rootitem)
    Frame->>AUI: UnInit()
    Frame->>Frame: cleanupHomePanel(false)
    Frame->>DB: ShutdownDatabase()
    Frame->>Theme: CloseTheme()
    
    alt Database updated and backup enabled
        Frame->>DB: BackupDB(BACKUPTYPE::CLOSE)
    end
```

The `cleanup()` method ([src/mmframe.cpp:433-459]()) performs:
- Timer shutdown
- Settings persistence
- Navigation tree cleanup (recursive deletion of tree item data)
- AUI uninitialization
- Home panel cleanup
- Database shutdown
- Theme closure
- Optional database backup

**Sources:** [src/mmframe.cpp:416-459]()

### Settings Persistence

Window state is saved to the database on shutdown ([src/mmframe.cpp:708-733]()):

```mermaid
graph LR
    A[Window State] --> B[LASTFILENAME]
    A --> C[AUIPERSPECTIVE]
    A --> D[ORIGINX/ORIGINY<br/>Position]
    A --> E[SIZEW/SIZEH<br/>Size]
    A --> F[ISMAXIMIZED]
    
    B --> G[Model_Setting]
    C --> G
    D --> G
    E --> G
    F --> G
```

**Sources:** [src/mmframe.cpp:708-733]()

## Component Hierarchy

The main window contains several key UI components organized hierarchically:

```mermaid
graph TB
    Frame["mmGUIFrame<br/>(wxFrame)"]
    
    MenuBar["menuBar_<br/>(wxMenuBar)"]
    ToolBar["toolBar_<br/>(wxAuiToolBar)"]
    StatusBar["StatusBar<br/>(wxStatusBar)"]
    NavTree["m_nav_tree_ctrl<br/>(wxTreeCtrl)"]
    HomePanel["homePanel_<br/>(wxPanel)"]
    CurrentPanel["panelCurrent_<br/>(mmPanelBase*)"]
    
    Frame --> MenuBar
    Frame --> ToolBar
    Frame --> StatusBar
    Frame --> NavTree
    Frame --> HomePanel
    Frame --> CurrentPanel
    
    HomePanel -.contains.-> HomePage["mmHomePagePanel<br/>(when active)"]
    CurrentPanel -.one of.-> CheckingPanel["mmCheckingPanel"]
    CurrentPanel -.one of.-> BillsPanel["mmBillsDepositsPanel"]
    CurrentPanel -.one of.-> StocksPanel["mmStockPanel"]
    CurrentPanel -.one of.-> BudgetPanel["mmBudgetingPanel"]
    CurrentPanel -.one of.-> AssetsPanel["mmAssetsPanel"]
    CurrentPanel -.one of.-> ReportsPanel["mmReportsPanel"]
```

**Sources:** [src/mmframe.h:134-139]()

### Control Creation

The `createControls()` method ([src/mmframe.cpp:807-848]()) sets up the navigation tree and home panel:

```cpp
m_nav_tree_ctrl = new wxTreeCtrl(
    this, ID_NAVTREECTRL, wxDefaultPosition, wxDefaultSize,
    wxTR_SINGLE | wxTR_HAS_BUTTONS | wxTR_NO_LINES | 
    wxTR_TWIST_BUTTONS | wxTR_HIDE_ROOT | wxTR_LINES_AT_ROOT
);

m_nav_tree_ctrl->SetMinSize(wxSize(100, 100));
mmThemeMetaColour(m_nav_tree_ctrl, meta::COLOR_NAVPANEL);
mmThemeMetaColour(m_nav_tree_ctrl, meta::COLOR_NAVPANEL_FONT, true);

const auto navIconSize = Option::instance().getNavigationIconSize();
m_nav_tree_ctrl->SetImages(navtree_images_list(navIconSize));
m_nav_tree_ctrl->SetIndent(10);
```

The tree control uses:
- Single selection mode
- Custom icons from the theme system
- Theme-based colors
- Event handlers for selection and right-click

**Sources:** [src/mmframe.cpp:807-848]()

## Menu and Toolbar System

### Menu Bar Construction

The menu bar is created in `createMenu()` (implementation not shown in provided files but referenced in [src/mmframe.cpp:317]()). The menu structure includes:

- **File Menu**: New, Open, Save As, Export, Import, Recent Files, Exit
- **Edit Menu**: New Transaction, Account operations, Categories, Payees, Tags
- **View Menu**: Toolbar, Links, Account filters, Budget options
- **Tools Menu**: Options, Currency, Rates, Reports, Database utilities
- **Help Menu**: Help, Check Updates, Report Bug, About

Menu items are enabled/disabled based on database state using `menuEnableItems()` ([src/mmframe.cpp:736-796]()).

**Sources:** [src/mmframe.cpp:317](), [src/mmframe.cpp:736-796]()

### Toolbar Configuration

The toolbar (`toolBar_`) is created in `createToolBar()` and managed as an AUI pane:

```mermaid
graph LR
    A[createToolBar] --> B[Create wxAuiToolBar]
    B --> C[Add Tool Buttons]
    C --> D[Apply mmToolbarArt]
    D --> E[Add to AUI Manager]
    
    C --> C1[New Database]
    C --> C2[Open]
    C --> C3[New Account]
    C --> C4[Home]
    C --> C5[Categories]
    C --> C6[Payees]
    C --> C7[Currency]
    C --> C8[Reports]
    C --> C9[Options]
    C --> C10[New Transaction]
    C --> C11[Print]
```

The toolbar uses `mmBitmapBundle()` to load themed icons with proper DPI scaling ([src/images_list.cpp:238]()).

**Sources:** [src/mmframe.cpp:319](), [src/mmframe.cpp:335-347]()

### Event Handling

The main window uses wxWidgets event tables to route menu and toolbar events ([src/mmframe.cpp:132-251]()):

```cpp
wxBEGIN_EVENT_TABLE(mmGUIFrame, wxFrame)
EVT_MENU(MENU_NEW, mmGUIFrame::OnNew)
EVT_MENU(MENU_OPEN, mmGUIFrame::OnOpen)
EVT_MENU(MENU_SAVE_AS, mmGUIFrame::OnSaveAs)
EVT_MENU(wxID_EXIT, mmGUIFrame::OnQuit)
EVT_MENU(MENU_NEWACCT, mmGUIFrame::OnNewAccount)
// ... many more event mappings
wxEND_EVENT_TABLE()
```

Key event handler categories:
- **File Operations**: New, Open, Save, Import, Export
- **Account Management**: New account, Edit account, Delete account
- **Data Management**: Categories, Payees, Tags, Custom fields
- **Navigation**: Home, Account list, Bills, Assets, Stocks
- **Reporting**: Transaction report, General reports, Custom SQL
- **Configuration**: Options, Currency, Theme manager
- **Help**: Help content, Check updates, About dialog

**Sources:** [src/mmframe.cpp:132-251]()

## Status Bar

The status bar is created during initialization ([src/mmframe.cpp:321-324]()):

```cpp
#if wxUSE_STATUSBAR
CreateStatusBar();
mmThemeMetaColour(GetStatusBar(), meta::COLOR_LISTPANEL);
#endif
```

The status bar:
- Displays transient status messages
- Uses theme-appropriate background color
- Provides user feedback during operations
- Updates during database operations and report generation

**Sources:** [src/mmframe.cpp:321-324]()

## Window State Management

### Temporary View State

The frame maintains a temporary view state (`m_temp_view`) used to track temporary changes to account visibility filters. This allows users to temporarily view all accounts, open accounts, or closed accounts without permanently changing the stored preference.

**Sources:** [src/mmframe.h:118]()

### Navigation Tree State Persistence

Navigation tree expand/collapse states are saved to JSON and restored on startup:

- `navTreeStateToJson()`: Serializes tree state to JSON
- `loadNavigationTreeItemsStatusFromJson()`: Restores tree state from JSON

This ensures that users return to the same navigation tree structure they last used.

**Sources:** [src/mmframe.h:183](), [src/mmframe.h:302]()

## Account Section Mapping

The window maintains a static mapping of account types to navigation sections ([src/mmframe.cpp:254-276]()):

```cpp
const std::vector<std::pair<Model_Account::TYPE_ID, wxString> > 
    mmGUIFrame::ACCOUNT_SECTION_TABLE = {
    { Model_Account::TYPE_ID_CASH,        _n("Cash Accounts") },
    { Model_Account::TYPE_ID_CHECKING,    _n("Bank Accounts") },
    { Model_Account::TYPE_ID_CREDIT_CARD, _n("Credit Card Accounts") },
    { Model_Account::TYPE_ID_LOAN,        _n("Loan Accounts") },
    { Model_Account::TYPE_ID_TERM,        _n("Term Accounts") },
    { Model_Account::TYPE_ID_INVESTMENT,  _n("Stock Portfolios") },
    { Model_Account::TYPE_ID_ASSET,       _n("Assets") },
    { Model_Account::TYPE_ID_SHARES,      _n("Share Accounts") },
};
```

This mapping is used throughout the navigation system to organize accounts by type in the tree control.

**Sources:** [src/mmframe.cpp:254-276]()

## Printing Support

The main window controls printing functionality through:

- `menuPrintingEnable(bool)` ([src/mmframe.cpp:799-804]()): Enables/disables print menu items and toolbar buttons
- `OnPrintPage()` event handler: Initiates printing of current panel content

Printing is only enabled when a printable panel (report, transaction list, etc.) is active.

**Sources:** [src/mmframe.cpp:799-804](), [src/mmframe.h:95]()

## Accelerator Keys

The window defines custom keyboard shortcuts ([src/mmframe.cpp:390-397]()):

| Key | Action |
|-----|--------|
| F9 | New transaction (wxID_NEW) |
| F5 | Refresh panel (wxID_REFRESH) |
| F6 | Toggle navigation links (MENU_VIEW_LINKS) |

**Sources:** [src/mmframe.cpp:390-397]()

## Fullscreen Support

The window supports fullscreen mode on macOS through the `EnableFullScreenView(true)` call ([src/mmframe.cpp:294-298]()). This enables the green maximize button on macOS to enter fullscreen mode following platform conventions.

**Sources:** [src/mmframe.cpp:294-298]()

## Scheduled Transaction Timer

The `autoRepeatTransactionsTimer_` ([src/mmframe.h:130]()) automatically processes scheduled transactions at intervals. When triggered:

1. Checks for WebApp updates if enabled
2. Processes manual execution scheduled transactions (shows dialog)
3. Processes silent execution scheduled transactions (automatic)
4. Refreshes panel data after processing

The timer implementation is in `OnAutoRepeatTransactionsTimer()` ([src/mmframe.cpp:582-705]()).

**Sources:** [src/mmframe.h:130](), [src/mmframe.cpp:582-705]()

## Theme Integration

The main window integrates with the theme system at multiple levels:

```mermaid
graph TB
    Frame[mmGUIFrame] --> LoadTheme[LoadTheme]
    LoadTheme --> ProcessThemes[processThemes]
    ProcessThemes --> ParseJSON[Parse _theme.json]
    ProcessThemes --> LoadSVG[Load SVG Icons]
    ProcessThemes --> ConvertPNG[Convert to PNG at multiple DPIs]
    
    Frame --> ApplyColors[Apply Theme Colors]
    ApplyColors --> AUIColors[AUI Art Provider Colors]
    ApplyColors --> NavColors[Navigation Panel Colors]
    ApplyColors --> StatusColors[Status Bar Colors]
    ApplyColors --> ToolbarColors[Toolbar Colors]
    
    Frame --> UseIcons[Use Theme Icons]
    UseIcons --> MenuIcons[Menu Icons]
    UseIcons --> ToolbarIcons[Toolbar Icons]
    UseIcons --> NavIcons[Navigation Tree Icons]
```

Theme loading occurs early in initialization ([src/mmframe.cpp:316]()) to ensure all UI components use consistent colors and icons.

**Sources:** [src/mmframe.cpp:316](), [src/images_list.cpp:286-418]()

---

