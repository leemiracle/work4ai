<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [po/ar_SA.po](po/ar_SA.po)
- [po/be_BY.po](po/be_BY.po)
- [po/bg_BG.po](po/bg_BG.po)
- [po/ca_ES.po](po/ca_ES.po)
- [po/cs_CZ.po](po/cs_CZ.po)
- [po/de_DE.po](po/de_DE.po)
- [po/el_GR.po](po/el_GR.po)
- [po/es_ES.po](po/es_ES.po)
- [po/fr_FR.po](po/fr_FR.po)
- [po/he_IL.po](po/he_IL.po)
- [po/hr_HR.po](po/hr_HR.po)
- [po/hu_HU.po](po/hu_HU.po)
- [po/it_IT.po](po/it_IT.po)
- [po/ja_JP.po](po/ja_JP.po)
- [po/nl_NL.po](po/nl_NL.po)
- [po/pl_PL.po](po/pl_PL.po)
- [po/pt_BR.po](po/pt_BR.po)
- [po/pt_PT.po](po/pt_PT.po)
- [po/ru_RU.po](po/ru_RU.po)
- [po/sv_SE.po](po/sv_SE.po)
- [po/tr_TR.po](po/tr_TR.po)
- [po/zh_CN.po](po/zh_CN.po)
- [src/constants.cpp](src/constants.cpp)
- [src/constants.h](src/constants.h)
- [src/dbwrapper.cpp](src/dbwrapper.cpp)
- [src/dbwrapper.h](src/dbwrapper.h)
- [src/filtertransdialog.cpp](src/filtertransdialog.cpp)
- [src/filtertransdialog.h](src/filtertransdialog.h)
- [src/images_list.cpp](src/images_list.cpp)
- [src/images_list.h](src/images_list.h)
- [src/mmchecking_list.cpp](src/mmchecking_list.cpp)
- [src/mmchecking_list.h](src/mmchecking_list.h)
- [src/mmcheckingpanel.cpp](src/mmcheckingpanel.cpp)
- [src/mmcheckingpanel.h](src/mmcheckingpanel.h)
- [src/mmex.cpp](src/mmex.cpp)
- [src/mmex.h](src/mmex.h)
- [src/mmframe.cpp](src/mmframe.cpp)
- [src/mmframe.h](src/mmframe.h)
- [src/mmframereport.cpp](src/mmframereport.cpp)
- [src/reports/transactions.cpp](src/reports/transactions.cpp)
- [src/reports/transactions.h](src/reports/transactions.h)
- [src/util.cpp](src/util.cpp)
- [src/util.h](src/util.h)

</details>



MoneyManagerEx (MMEX) is a cross-platform personal finance management application written in C++ using the wxWidgets framework. It provides comprehensive tools for managing bank accounts, tracking expenses, creating budgets, analyzing financial data through reports, and handling multi-currency transactions. The application stores all financial data in an encrypted SQLite database and supports data import/export in multiple formats (CSV, QIF, OFX, XML, JSON).

This document provides a high-level overview of the MMEX architecture, core components, and how the major subsystems interact. For detailed information about specific subsystems:
- Application startup and database initialization: see [Application Lifecycle and Startup](#2)
- Transaction management workflows: see [Transaction Management](#4)
- Entity management (accounts, categories, payees): see [Financial Entity Management](#5)
- Report generation: see [Reporting System](#8)
- Data import/export: see [Import and Export System](#9)
- Internationalization: see [Internationalization System](#10)

---

## Application Architecture

MoneyManagerEx follows a layered architecture with clear separation between presentation (UI), business logic (Models), and data access (Database). The application uses wxWidgets framework and is structured around `mmGUIFrame` as the main window controller.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Application Entry"
        wxIMPLEMENT_APP["wxIMPLEMENT_APP macro<br/>src/mmex.cpp"]
        mmGUIApp["mmGUIApp : wxApp<br/>OnInit, OnExit<br/>FilterEvent"]
    end
    
    subgraph "Main Window Controller"
        mmGUIFrame["mmGUIFrame : wxFrame<br/>m_nav_tree_ctrl : wxTreeCtrl<br/>panelCurrent_ : wxPanel*<br/>m_mgr : wxAuiManager<br/>menuBar_ : wxMenuBar*<br/>toolBar_ : wxAuiToolBar*"]
    end
    
    subgraph "Financial View Panels"
        mmHomePagePanel["mmHomePagePanel<br/>browser_ : wxWebView*"]
        mmCheckingPanel["mmCheckingPanel<br/>m_lc : TransactionListCtrl*<br/>m_account : Model_Account::Data*"]
        mmBillsDepositsPanel["mmBillsDepositsPanel<br/>listCtrlAccount_ : wxListCtrl*"]
        mmAssetsPanel["mmAssetsPanel<br/>listCtrlAssets_ : wxListCtrl*"]
        mmStocksPanel["mmStocksPanel<br/>listCtrlAccount_ : StocksListCtrl*"]
        mmBudgetingPanel["mmBudgetingPanel<br/>budgetYearListBox_ : wxListBox*"]
        mmReportsPanel["mmReportsPanel<br/>browser_ : wxWebView*"]
    end
    
    subgraph "Data Entry Dialogs"
        mmTransDialog["mmTransDialog : wxDialog<br/>m_transaction : Model_Checking::Data*<br/>accountDropDown_ : mmComboBoxAccount*<br/>payeeComboBox_ : mmComboBoxPayee*<br/>bCategory_ : mmComboBoxCategory*"]
        mmSplitTransactionDialog["mmSplitTransactionDialog<br/>listCtrlSplit_ : wxListCtrl*"]
        mmBDDialog["mmBDDialog<br/>m_bill : Model_Billsdeposits::Data*"]
        mmAccountDialog["mmAccountDialog<br/>m_account : Model_Account::Data*"]
        mmCategDialog["mmCategDialog<br/>m_treeCtrl : wxTreeCtrl*"]
        mmPayeeDialog["mmPayeeDialog<br/>payeeListBox_ : wxListBox*"]
    end
    
    subgraph "Model Layer (Singleton Pattern)"
        Model_Checking["Model_Checking<br/>CHECKINGACCOUNT_V1<br/>instance(), all(), get()"]
        Model_Account["Model_Account<br/>ACCOUNTLIST_V1"]
        Model_Category["Model_Category<br/>CATEGORY_V1"]
        Model_Payee["Model_Payee<br/>PAYEE_V1"]
        Model_Billsdeposits["Model_Billsdeposits<br/>BILLSDEPOSITS_V1"]
        Model_Stock["Model_Stock<br/>STOCK_V1"]
        Model_Asset["Model_Asset<br/>ASSETS_V1"]
        Model_Budget["Model_Budget<br/>BUDGETTABLE_V1"]
    end
    
    subgraph "Database Layer"
        mmDBWrapper["mmDBWrapper<br/>m_db : wxSQLite3Database*<br/>Open(), Close()<br/>Begin(), Commit()"]
        UserDB[("m_filename.mmb<br/>SQLCipher v4<br/>AES-256")]
        SettingsDB[("mmexini.db3<br/>SQLite3")]
    end
    
    subgraph "Cross-Cutting"
        Option["Option (Singleton)<br/>Model_Setting cache<br/>Model_Infotable cache"]
        mmWebApp["mmWebApp<br/>WebApp_CheckEnabled()"]
        univCSVDialog["univCSVDialog<br/>CSV import/export"]
    end
    
    wxIMPLEMENT_APP --> mmGUIApp
    mmGUIApp --> mmGUIFrame
    
    mmGUIFrame --> mmHomePagePanel
    mmGUIFrame --> mmCheckingPanel
    mmGUIFrame --> mmBillsDepositsPanel
    mmGUIFrame --> mmAssetsPanel
    mmGUIFrame --> mmStocksPanel
    mmGUIFrame --> mmBudgetingPanel
    mmGUIFrame --> mmReportsPanel
    
    mmCheckingPanel --> mmTransDialog
    mmTransDialog --> mmSplitTransactionDialog
    mmBillsDepositsPanel --> mmBDDialog
    mmGUIFrame --> mmAccountDialog
    mmGUIFrame --> mmCategDialog
    mmGUIFrame --> mmPayeeDialog
    
    mmTransDialog --> Model_Checking
    mmTransDialog --> Model_Payee
    mmTransDialog --> Model_Category
    mmCheckingPanel --> Model_Checking
    mmBDDialog --> Model_Billsdeposits
    mmAccountDialog --> Model_Account
    mmStocksPanel --> Model_Stock
    mmAssetsPanel --> Model_Asset
    mmBudgetingPanel --> Model_Budget
    
    Model_Checking --> mmDBWrapper
    Model_Account --> mmDBWrapper
    Model_Category --> mmDBWrapper
    Model_Payee --> mmDBWrapper
    Model_Billsdeposits --> mmDBWrapper
    Model_Stock --> mmDBWrapper
    Model_Asset --> mmDBWrapper
    Model_Budget --> mmDBWrapper
    
    mmDBWrapper --> UserDB
    mmDBWrapper --> SettingsDB
    
    Option --> Model_Setting["Model_Setting<br/>SETTING_V1"]
    Option --> Model_Infotable["Model_Infotable<br/>INFOTABLE_V1"]
    Model_Setting --> mmDBWrapper
    Model_Infotable --> mmDBWrapper
    
    mmGUIApp -.uses.-> Option
    mmGUIFrame -.uses.-> Option
    mmGUIFrame -.uses.-> mmWebApp
    mmGUIFrame -.uses.-> univCSVDialog
```

**Key Architectural Patterns:**

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| Singleton | All `Model_*` classes use `instance()` | Single point of access to data models |
| MVC | Panels (View) + Dialogs (Controller) + Models (Model) | Separation of concerns |
| Observer | wxWidgets event system (`EVT_*` macros) | UI event handling |
| Template Method | `mmPanelBase` abstract class | Common panel lifecycle |
| Factory | `Model_*::create()` methods | Object creation |
| Facade | `mmDBWrapper` over `wxSQLite3Database` | Simplified database interface |

**Sources:**
- [src/mmframe.h]()
- [src/mmframe.cpp:279-413]()
- [src/mmex.cpp:1-100]()
- [src/mmcheckingpanel.h]()
- [src/mmcheckingpanel.cpp:92-146]()
- [src/model/Model_Checking.h]()
- [src/db/DB_Table.h]()

---

## Core Components

### Application Instance and Lifecycle

The `mmGUIApp` class (derived from `wxApp`) manages application lifecycle. It uses two SQLite databases:

- **User Database** (`m_filename`, `.mmb` extension): Financial data encrypted with SQLCipher v4 (AES-256)
- **Settings Database** (`mmexini.db3`): Preferences, stored in `mmex::getPathUser()` directory

### Application Initialization Sequence

```mermaid
graph TB
    OSLaunch["OS launches application"]
    wxIMPLEMENT_APP_macro["wxIMPLEMENT_APP(mmGUIApp)<br/>src/mmex.cpp"]
    OnInit["mmGUIApp::OnInit()<br/>src/mmex.cpp:133-257"]
    
    ParseCmdLine["Parse command line<br/>wxCmdLineParser<br/>Extract database path"]
    
    InitPaths["mmex::InitializePathVariables()<br/>mmex::setGUIMode()<br/>mmex::getPathShared()<br/>mmex::getPathUser()"]
    
    LoadSettings["Open mmexini.db3<br/>Model_Setting::instance()<br/>Model_Infotable::instance()"]
    
    LoadTranslations["wxTranslations::Get()<br/>Load .mo catalogs<br/>Set UI language"]
    
    CreateFrame["new mmGUIFrame(this)<br/>m_frame = frame"]
    
    FrameConstructor["mmGUIFrame::mmGUIFrame()<br/>src/mmframe.cpp:279-413"]
    
    LoadTheme["LoadTheme()<br/>mmThemeMetaColour()"]
    
    CreateControls["createControls()<br/>m_nav_tree_ctrl : wxTreeCtrl<br/>homePanel_ : wxPanel"]
    
    CreateMenu["createMenu()<br/>menuBar_ : wxMenuBar"]
    
    CreateToolbar["createToolBar()<br/>toolBar_ : wxAuiToolBar"]
    
    LoadRecentFiles["m_recentFiles : mmFileHistory<br/>LoadHistory()"]
    
    CheckAppStart["Check SHOWBEGINAPP setting<br/>showBeginAppDialog()"]
    
    OpenDatabase["openFile(dbpath)<br/>mmDBWrapper::Open()<br/>SQLCipher key setup<br/>dbUpgrade::UpgradeToCurrentVersion()"]
    
    DoRecreateNav["DoRecreateNavTreeControl(true)<br/>createHomePage()"]
    
    StartTimer["autoRepeatTransactionsTimer_<br/>Start(REPEAT_TRANS_DELAY_TIME)<br/>ID=AUTO_REPEAT_TRANSACTIONS_TIMER_ID"]
    
    EventLoop["wxApp::OnRun()<br/>Event loop starts"]
    
    OSLaunch --> wxIMPLEMENT_APP_macro
    wxIMPLEMENT_APP_macro --> OnInit
    OnInit --> ParseCmdLine
    ParseCmdLine --> InitPaths
    InitPaths --> LoadSettings
    LoadSettings --> LoadTranslations
    LoadTranslations --> CreateFrame
    CreateFrame --> FrameConstructor
    FrameConstructor --> LoadTheme
    FrameConstructor --> CreateControls
    FrameConstructor --> CreateMenu
    FrameConstructor --> CreateToolbar
    FrameConstructor --> LoadRecentFiles
    FrameConstructor --> CheckAppStart
    CheckAppStart --> OpenDatabase
    OpenDatabase --> DoRecreateNav
    DoRecreateNav --> StartTimer
    StartTimer --> EventLoop
```

### Auto-Repeat Transaction Timer

The `autoRepeatTransactionsTimer_` (type `wxTimer`) fires every 3 seconds to check for due scheduled transactions:

```mermaid
graph LR
    TimerEvent["EVT_TIMER<br/>AUTO_REPEAT_TRANSACTIONS_TIMER_ID"]
    OnAutoRepeat["mmGUIFrame::OnAutoRepeatTransactionsTimer<br/>src/mmframe.cpp:582-705"]
    CheckWebApp["mmWebApp::WebApp_CheckEnabled()<br/>Check for WebApp updates"]
    IterateBills["Model_Billsdeposits::instance().all()<br/>Iterate through bills"]
    CheckDue["bills.decode_fields()<br/>bills.requireExecution()"]
    AutoManual["bills.autoExecuteManual()?<br/>Show mmBDDialog"]
    AutoSilent["bills.autoExecuteSilent()?<br/>Create Model_Checking::Data<br/>Save splits, tags, custom fields"]
    Complete["Model_Billsdeposits::completeBDInSeries()"]
    RefreshPanel["refreshPanelData()"]
    
    TimerEvent --> OnAutoRepeat
    OnAutoRepeat --> CheckWebApp
    OnAutoRepeat --> IterateBills
    IterateBills --> CheckDue
    CheckDue --> AutoManual
    CheckDue --> AutoSilent
    AutoManual --> Complete
    AutoSilent --> Complete
    Complete --> RefreshPanel
```

**Database Opening Details:**

The `mmGUIFrame::openFile()` method [src/mmframe.cpp:1181-1352]() performs:
1. Check file exists with `wxFileName::FileExists()`
2. Create `mmDBWrapper` instance stored in `m_db`
3. Call `m_db->Open(filename, password)` which:
   - Calls `wxSQLite3Database::Open()`
   - Executes `PRAGMA key = 'password'` for SQLCipher
   - Executes `PRAGMA cipher_compatibility = 4`
4. Run `dbUpgrade::UpgradeToCurrentVersion(m_db.get())`
5. Check database lock with `Model_Infotable::instance().getBool("ISUSED", false)`
6. Set commit hook with `m_db->SetCommitHook()`

**Sources:**
- [src/mmex.cpp:133-257]()
- [src/mmframe.cpp:279-413]()
- [src/mmframe.cpp:582-705]()
- [src/mmframe.cpp:1181-1352]()
- [src/paths.h]()
- [src/paths.cpp]()

---

### Main Window and Navigation

`mmGUIFrame` (inherits from `wxFrame`) manages the main window with these member variables:

| Member Variable | Type | Purpose |
|-----------------|------|---------|
| `m_nav_tree_ctrl` | `wxTreeCtrl*` | Left navigation tree |
| `panelCurrent_` | `wxPanel*` | Currently displayed panel |
| `homePanel_` | `wxPanel*` | Container for home page |
| `m_mgr` | `wxAuiManager` | Docking manager for panes |
| `menuBar_` | `wxMenuBar*` | Top menu bar |
| `toolBar_` | `wxAuiToolBar*` | Toolbar with icons |
| `m_db` | `std::unique_ptr<mmDBWrapper>` | Database connection |
| `m_filename` | `wxString` | Current database file path |
| `m_recentFiles` | `mmFileHistory*` | Recent file list |
| `autoRepeatTransactionsTimer_` | `wxTimer` | Timer for scheduled transactions |

### Navigation Tree Structure

The navigation tree uses `mmTreeItemData` attached to each `wxTreeItemId`. The tree structure is created in `mmGUIFrame::DoRecreateNavTreeControl()` [src/mmframe.cpp:866-1009]():

```mermaid
graph TB
    Root["Root (hidden)<br/>wxTreeCtrl::AddRoot()"]
    
    Dashboard["Dashboard<br/>mmTreeItemData::HOME_PAGE<br/>img::HOUSE_PNG"]
    
    AllTrans["All Transactions<br/>mmTreeItemData::CHECKING<br/>dataId = -1<br/>img::ALLTRANSACTIONS_PNG"]
    
    Scheduled["Scheduled Transactions<br/>mmTreeItemData::BILLS<br/>img::SCHEDULE_PNG"]
    
    Favorites["Favorites<br/>mmTreeItemData::CHECKING<br/>dataId = -3<br/>img::FAVOURITE_PNG"]
    
    BankAccounts["Bank Accounts<br/>mmTreeItemData::CHECKING<br/>dataId = -(4+TYPE_ID_CHECKING)<br/>img::SAVINGS_ACC_NORMAL_PNG"]
    
    CreditCards["Credit Card Accounts<br/>mmTreeItemData::CHECKING<br/>dataId = -(4+TYPE_ID_CREDIT_CARD)<br/>img::CARD_ACC_NORMAL_PNG"]
    
    Loans["Loan Accounts<br/>mmTreeItemData::CHECKING<br/>dataId = -(4+TYPE_ID_LOAN)<br/>img::LOAN_ACC_NORMAL_PNG"]
    
    Terms["Term Accounts<br/>mmTreeItemData::CHECKING<br/>dataId = -(4+TYPE_ID_TERM)<br/>img::TERMACCOUNT_NORMAL_PNG"]
    
    Investments["Stock Portfolios<br/>mmTreeItemData::HELP_PAGE_STOCKS<br/>dataId = -1<br/>img::STOCK_ACC_NORMAL_PNG"]
    
    Assets["Assets<br/>mmTreeItemData::ASSETS<br/>dataId = -1<br/>img::ASSET_NORMAL_PNG"]
    
    Shares["Share Accounts<br/>mmTreeItemData::CHECKING<br/>dataId = -(4+TYPE_ID_SHARES)<br/>img::STOCK_ACC_NORMAL_PNG"]
    
    Budget["Budget Planner<br/>mmTreeItemData::HELP_BUDGET<br/>img::CALENDAR_PNG"]
    
    TxnFilter["Transaction Report<br/>mmTreeItemData::FILTER<br/>img::FILTER_PNG"]
    
    Reports["Reports<br/>mmTreeItemData::HELP_REPORT<br/>img::PIECHART_PNG"]
    
    GRM["General Report Manager<br/>mmTreeItemData::HELP_PAGE_GRM<br/>img::CUSTOM_PNG"]
    
    Deleted["Deleted Transactions<br/>mmTreeItemData::CHECKING<br/>dataId = -2<br/>img::TRASH_PNG"]
    
    Help["Help<br/>mmTreeItemData::HELP_PAGE_MAIN<br/>img::HELP_PNG"]
    
    Root --> Dashboard
    Root --> AllTrans
    Root --> Scheduled
    Root --> Favorites
    Root --> BankAccounts
    Root --> CreditCards
    Root --> Loans
    Root --> Terms
    Root --> Investments
    Root --> Assets
    Root --> Shares
    Root --> Budget
    Root --> TxnFilter
    Root --> Reports
    Root --> GRM
    Root --> Deleted
    Root --> Help
```

### Navigation Tree Event Handling

When user clicks a tree item, `mmGUIFrame::OnSelChanged()` [src/mmframe.cpp:1049-1144]() handles navigation:

```cpp
void mmGUIFrame::OnSelChanged(wxTreeEvent& event) {
    wxTreeItemId selectedItem = event.GetItem();
    mmTreeItemData* iData = dynamic_cast<mmTreeItemData*>(
        m_nav_tree_ctrl->GetItemData(selectedItem)
    );
    
    // Create appropriate panel based on iData->getType()
    switch (iData->getType()) {
        case mmTreeItemData::HOME_PAGE:
            // Show mmHomePagePanel
            break;
        case mmTreeItemData::CHECKING:
            // Show mmCheckingPanel with account ID
            break;
        case mmTreeItemData::BILLS:
            // Show mmBillsDepositsPanel
            break;
        // ... other cases
    }
}
```

**Sources:**
- [src/mmframe.h]()
- [src/mmframe.cpp:866-1009]()
- [src/mmframe.cpp:1049-1144]()
- [src/mmTreeItemData.h]()

---

### Data Model Layer

All financial entities are managed through Model classes that follow a singleton pattern and provide CRUD (Create, Read, Update, Delete) operations. Each model class corresponds to a database table and provides type-safe access to data.

```mermaid
graph TB
    subgraph "Core Transaction Models"
        Model_Checking["Model_Checking<br/>CHECKINGACCOUNT_V1 table<br/>Single Transactions"]
        Model_Splittransaction["Model_Splittransaction<br/>SPLITTRANSACTIONS_V1<br/>Category Splits"]
        Model_Billsdeposits["Model_Billsdeposits<br/>BILLSDEPOSITS_V1<br/>Scheduled/Recurring"]
    end
    
    subgraph "Reference Data Models"
        Model_Account["Model_Account<br/>ACCOUNTLIST_V1<br/>Bank/Credit/Investment"]
        Model_Category["Model_Category<br/>CATEGORY_V1<br/>Hierarchical Categories"]
        Model_Subcategory["Model_Subcategory<br/>SUBCATEGORY_V1<br/>Nested Structure"]
        Model_Payee["Model_Payee<br/>PAYEE_V1<br/>Transaction Partners"]
        Model_Currency["Model_Currency<br/>CURRENCYFORMATS_V1<br/>Multi-Currency"]
        Model_Tag["Model_Tag<br/>TAG_V1<br/>Transaction Tags"]
    end
    
    subgraph "Asset & Investment Models"
        Model_Asset["Model_Asset<br/>ASSETS_V1<br/>Physical Assets"]
        Model_Stock["Model_Stock<br/>STOCK_V1<br/>Investment Holdings"]
        Model_StockHistory["Model_StockHistory<br/>STOCKHISTORY_V1<br/>Price History"]
    end
    
    subgraph "Budget Models"
        Model_Budget["Model_Budget<br/>BUDGETTABLE_V1<br/>Budget Setup"]
        Model_Budgetsplittransaction["Model_Budgetsplittransaction<br/>Budget Split Cats"]
        Model_Budgetyear["Model_Budgetyear<br/>Fiscal Year Config"]
    end
    
    subgraph "Configuration Models"
        Model_Setting["Model_Setting<br/>SETTING_V1<br/>User Preferences"]
        Model_Infotable["Model_Infotable<br/>INFOTABLE_V1<br/>App Metadata"]
        Model_CustomField["Model_CustomField<br/>Custom Field Defs"]
        Model_CustomFieldData["Model_CustomFieldData<br/>Custom Field Values"]
    end
    
    subgraph "Supporting Models"
        Model_Taglink["Model_Taglink<br/>Many-to-Many Tags"]
        Model_Attachment["Model_Attachment<br/>File Attachments"]
        Model_Usage["Model_Usage<br/>Usage Statistics"]
        Model_Report["Model_Report<br/>Custom Report Defs"]
    end
    
    Model_Checking --> Model_Account
    Model_Checking --> Model_Category
    Model_Checking --> Model_Payee
    Model_Checking --> Model_Currency
    Model_Splittransaction --> Model_Checking
    Model_Splittransaction --> Model_Category
    Model_Billsdeposits --> Model_Account
    Model_Billsdeposits --> Model_Category
    Model_Billsdeposits --> Model_Payee
    
    Model_Category --> Model_Subcategory
    
    Model_Asset --> Model_Account
    Model_Asset --> Model_Currency
    Model_Stock --> Model_Account
    Model_Stock --> Model_Currency
    Model_StockHistory --> Model_Stock
    
    Model_Budget --> Model_Category
    Model_Budgetsplittransaction --> Model_Budget
    
    Model_Taglink --> Model_Checking
    Model_Taglink --> Model_Billsdeposits
    Model_Taglink --> Model_Tag
    
    Model_Attachment --> Model_Checking
    Model_Attachment --> Model_Billsdeposits
    Model_Attachment --> Model_Account
    Model_Attachment --> Model_Asset
    
    Model_CustomFieldData --> Model_CustomField
    Model_CustomFieldData --> Model_Checking
```

All model classes inherit from a common pattern providing:
- `instance()`: Singleton accessor
- `all()`: Retrieve all records
- `find()`: Query with conditions
- `get()`: Retrieve single record by ID
- `save()`: Insert or update record
- `remove()`: Delete record
- Cache management for performance

**Sources:**
- [src/model/allmodel.h]()
- [src/model/Model_Checking.h]()
- [src/model/Model_Account.h]()
- [src/model/Model_Category.h]()
- [src/model/Model_Payee.h]()

---

### Database Layer

The `mmDBWrapper` class provides abstraction over SQLite database operations and manages:

- **Connection Management**: Opening, closing, and transaction handling
- **Encryption**: Integration with SQLCipher v4 for AES-256 encryption
- **Schema Upgrades**: Versioned schema migrations via `dbUpgrade`
- **Statement Execution**: Prepared statements and query execution
- **Error Handling**: Database error detection and reporting

Database files:
- User database (`.mmb`): Stores all financial data with SQLCipher encryption
- Settings database (`mmexini.db3`): Stores application preferences without encryption

**Sources:**
- [src/db/dbwrapper.h]()
- [src/db/dbwrapper.cpp]()
- [src/db/dbupgrade.h]()
- [src/db/dbupgrade.cpp]()

---

## Key Subsystems

### Transaction Management
Transactions are the core financial records in MMEX. The system supports:
- Single transactions with deposit/withdrawal/transfer types
- Split transactions across multiple categories
- Scheduled/recurring transactions with auto-execution
- Transaction status (None, Reconciled, Void, Follow-up, Duplicate)
- Custom fields for extensibility
- Tags for flexible categorization
- Attachments for documentation

See [Transaction Management](#4) for details.

### Financial Entities
Reference data entities include:
- **Accounts**: Bank accounts, credit cards, loans, investment accounts, assets, share accounts (8 types)
- **Categories**: Hierarchical category/subcategory structure for income and expenses
- **Payees**: Transaction counterparties with pattern matching for auto-assignment
- **Currencies**: Multi-currency support with exchange rate history
- **Tags**: Flexible labeling system with many-to-many relationships

See [Financial Entity Management](#5) for details.

### Budgeting
The budgeting system allows users to:
- Define budget amounts per category/subcategory
- Set budget periods (daily, weekly, monthly, quarterly, yearly)
- Track actual vs. budgeted spending
- View budget performance reports
- Handle split budget entries

See [Budgeting System](#7) for details.

### Reporting and Analysis
MMEX provides comprehensive reporting capabilities:
- **Built-in Reports**: Transaction lists, cash flow, income vs. expenses, category summaries, payee reports, stock summaries
- **Custom Reports**: SQL queries with Lua scripting and HTML templates
- **Interactive Charts**: ApexCharts.js integration for visualizations
- **HTML Export**: All reports rendered as HTML with embedded CSS/JavaScript

See [Reporting System](#8) for details.

### Import and Export
Data portability is provided through:
- **CSV Import/Export**: Universal CSV dialog with field mapping and presets
- **QIF Import/Export**: Quicken Interchange Format support
- **OFX Import**: Open Financial Exchange (bank statement) format
- **XML/JSON Export**: Structured data export
- **Payee Pattern Matching**: Automatic categorization during import
- **Duplicate Detection**: Prevents re-importing existing transactions

See [Import and Export System](#9) for details.

### Internationalization
MMEX supports 21 languages through the GNU gettext system:
- Translation workflow: `.pot` (template) → `.po` (translations) → `.mo` (compiled catalogs)
- Crowdin integration for collaborative translation
- Runtime language selection without restart capability
- Complex plural form support
- Right-to-left language support (Arabic, Hebrew)

Languages: Belarusian, French, Hungarian, Spanish, Portuguese (BR), Greek, Russian, Italian, Hebrew, Swedish, German, Dutch, Chinese (Simplified), Polish, Croatian, Turkish, Czech, Bulgarian, Japanese, Portuguese (PT), Arabic

See [Internationalization System](#10) for details.

---

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Programming Language** | C++11/14 | Core application logic |
| **GUI Framework** | wxWidgets 3.x | Cross-platform user interface |
| **Database Engine** | SQLite 3 | Embedded relational database |
| **Encryption** | SQLCipher v4 | AES-256 database encryption |
| **Build System** | CMake | Cross-platform build configuration |
| **Internationalization** | GNU gettext | Multi-language support |
| **Translation Platform** | Crowdin | Collaborative translation management |
| **Charting** | ApexCharts.js | Interactive HTML charts in reports |
| **Version Control** | Git / GitHub | Source code management |
| **Web Integration** | libcurl | HTTP requests for currency/stock updates |

**Sources:**
- [CMakeLists.txt:1-50]()
- [src/mmex.cpp:1-50]()

---

## Data Flow: Transaction Entry Example

This example traces a complete transaction entry from UI to database, showing actual code paths and method calls.

### Transaction Entry Sequence

```mermaid
sequenceDiagram
    participant User
    participant mmCheckingPanel
    participant mmTransDialog
    participant Model_Checking
    participant Model_Splittransaction
    participant mmDBWrapper
    participant SQLite
    
    User->>mmCheckingPanel: Click "New" button
    mmCheckingPanel->>mmTransDialog: new mmTransDialog(this, -1, -1)
    mmTransDialog->>User: Display dialog
    User->>mmTransDialog: Enter data, click OK
    mmTransDialog->>mmTransDialog: OnOk(wxCommandEvent&)
    mmTransDialog->>mmTransDialog: ValidateData()
    
    alt Data valid
        mmTransDialog->>Model_Checking: instance().create()
        Model_Checking-->>mmTransDialog: Model_Checking::Data* tran
        mmTransDialog->>mmTransDialog: Fill tran fields
        mmTransDialog->>Model_Checking: instance().save(tran)
        Model_Checking->>mmDBWrapper: Begin()
        Model_Checking->>SQLite: INSERT INTO CHECKINGACCOUNT_V1
        
        alt Has splits
            mmTransDialog->>Model_Splittransaction: instance().save(splits)
            Model_Splittransaction->>SQLite: INSERT INTO SPLITTRANSACTIONS_V1
        end
        
        Model_Checking->>mmDBWrapper: Commit()
        Model_Checking->>Model_Checking: Update cache_
        mmTransDialog->>mmCheckingPanel: EndModal(wxID_OK)
        mmCheckingPanel->>mmCheckingPanel: refreshPanelData()
        mmCheckingPanel->>Model_Checking: instance().find()
        Model_Checking-->>mmCheckingPanel: Return cached results
        mmCheckingPanel->>User: Display updated list
    else Data invalid
        mmTransDialog->>User: Show error message
    end
```

### Code Path Details

**1. Opening Transaction Dialog**

[src/mmcheckingpanel.cpp:850-889]() - `mmCheckingPanel::onNewTransaction()`:
```cpp
void mmCheckingPanel::onNewTransaction(wxCommandEvent& event) {
    int64 transaction_id = -1;
    mmTransDialog dlg(this, m_account_id, transaction_id);
    if (dlg.ShowModal() == wxID_OK) {
        refreshPanelData();
    }
}
```

**2. Dialog Initialization**

[src/transdialog.cpp:120-350]() - `mmTransDialog::mmTransDialog()`:
- Initializes `m_transaction` pointer (nullptr for new)
- Creates `accountDropDown_` (`mmComboBoxAccount`)
- Creates `payeeComboBox_` (`mmComboBoxPayee`)
- Creates `bCategory_` (`mmComboBoxCategory`)
- Loads account data from `Model_Account::instance().all()`

**3. Data Validation**

[src/transdialog.cpp:680-780]() - `mmTransDialog::OnOk()`:
```cpp
void mmTransDialog::OnOk(wxCommandEvent& /*event*/) {
    if (!ValidateData()) {
        return; // Stay in dialog
    }
    
    // Create or update transaction
    if (!m_transaction) {
        m_transaction = Model_Checking::instance().create();
    }
    
    // Fill fields
    m_transaction->ACCOUNTID = accountDropDown_->GetAccountID();
    m_transaction->PAYEEID = payeeComboBox_->GetPayeeID();
    m_transaction->TRANSCODE = getTransactionType();
    m_transaction->TRANSAMOUNT = getAmount();
    // ... more fields
    
    // Save
    const int64 transID = Model_Checking::instance().save(m_transaction);
    
    // Handle splits
    if (hasSplit()) {
        Model_Splittransaction::instance().save(m_splits);
    }
    
    EndModal(wxID_OK);
}
```

**4. Model Save Operation**

[src/model/Model_Checking.cpp]() - `Model_Checking::save()`:
```cpp
int64 Model_Checking::save(Data* r) {
    r->save(db_); // Calls DB_Table::save()
    cache_.push_back(r); // Update cache
    return r->TRANSID;
}
```

**5. Database Write**

[src/model/DB_Table.h]() - `DB_Table::save()` template method:
```cpp
template<class V>
int64 DB_Table<V>::save(V* r) {
    if (r->id() == -1) {
        // INSERT
        wxString sql = wxString::Format(
            "INSERT INTO %s (%s) VALUES (%s)",
            table_name(), field_list(), value_list()
        );
        db_->ExecuteUpdate(sql);
        r->id(db_->GetLastRowId());
    } else {
        // UPDATE
        wxString sql = wxString::Format(
            "UPDATE %s SET %s WHERE TRANSID = %lld",
            table_name(), update_list(), r->id()
        );
        db_->ExecuteUpdate(sql);
    }
    return r->id();
}
```

**6. Panel Refresh**

[src/mmcheckingpanel.cpp:620-710]() - `mmCheckingPanel::refreshPanelData()`:
```cpp
void mmCheckingPanel::refreshPanelData() {
    m_lc->refreshVisualList(); // Refresh TransactionListCtrl
}
```

**Sources:**
- [src/mmcheckingpanel.cpp:850-889]()
- [src/transdialog.cpp:120-350]()
- [src/transdialog.cpp:680-780]()
- [src/model/Model_Checking.cpp]()
- [src/model/Model_Checking.h]()
- [src/model/DB_Table.h]()
- [src/mmcheckingpanel.cpp:620-710]()

---

## File Organization

### Source Code Structure

The repository is organized as follows, with key files and their primary classes:

```
moneymanagerex/
├── src/
│   ├── mmex.cpp                    # mmGUIApp class (wxApp entry point)
│   ├── mmframe.h, mmframe.cpp      # mmGUIFrame class (main window)
│   ├── mmcheckingpanel.h, .cpp     # mmCheckingPanel, TransactionListCtrl
│   ├── mmhomepagepanel.h, .cpp     # mmHomePagePanel (dashboard)
│   ├── transdialog.h, .cpp         # mmTransDialog (transaction entry)
│   ├── accountdialog.h, .cpp       # mmAccountDialog
│   ├── billsdepositsdialog.h, .cpp # mmBDDialog (scheduled transactions)
│   ├── filtertransdialog.h, .cpp   # mmFilterTransactionsDialog
│   ├── util.h, util.cpp            # Utility functions, mmDateRange
│   ├── constants.h, constants.cpp  # Global constants, icons
│   ├── paths.h, paths.cpp          # mmex::getPathUser(), getPathShared()
│   ├── option.h, option.cpp        # Option singleton (settings cache)
│   │
│   ├── model/                      # Data Model Layer
│   │   ├── allmodel.h             # Include all model headers
│   │   ├── DB_Table.h             # DB_Table<T> template base class
│   │   ├── Model_Checking.h, .cpp # CHECKINGACCOUNT_V1 table
│   │   ├── Model_Account.h, .cpp  # ACCOUNTLIST_V1 table
│   │   ├── Model_Category.h, .cpp # CATEGORY_V1, SUBCATEGORY_V1
│   │   ├── Model_Payee.h, .cpp    # PAYEE_V1 table
│   │   ├── Model_Billsdeposits.h  # BILLSDEPOSITS_V1 table
│   │   ├── Model_Stock.h          # STOCK_V1 table
│   │   ├── Model_Asset.h          # ASSETS_V1 table
│   │   ├── Model_Budget.h         # BUDGETTABLE_V1 table
│   │   ├── Model_Currency.h       # CURRENCYFORMATS_V1 table
│   │   ├── Model_Setting.h        # SETTING_V1 table
│   │   └── Model_Infotable.h      # INFOTABLE_V1 table
│   │
│   ├── db/                         # Database Layer
│   │   ├── dbwrapper.h, .cpp      # mmDBWrapper (SQLite wrapper)
│   │   ├── dbupgrade.h, .cpp      # dbUpgrade::UpgradeToCurrentVersion()
│   │   └── dbcheck.h, .cpp        # Database integrity checks
│   │
│   ├── reports/                    # Report Generation
│   │   ├── htmlbuilder.h, .cpp    # mmHTMLBuilder (HTML generation)
│   │   ├── allreport.h            # Include all report headers
│   │   ├── cashflow.h, .cpp       # mmReportCashFlow
│   │   ├── incexpenses.h, .cpp    # mmReportIncomeExpenses
│   │   ├── transactions.h, .cpp   # mmReportTransactions
│   │   └── summarystocks.h, .cpp  # mmReportSummaryStocks
│   │
│   ├── import_export/              # Data Import/Export
│   │   ├── univcsvdialog.h, .cpp  # Universal CSV import/export
│   │   ├── qif_import_gui.h, .cpp # QIF import dialog
│   │   ├── qif_export.h, .cpp     # QIF export dialog
│   │   └── ofx_import_gui.h, .cpp # OFX import dialog
│   │
│   └── themes/                     # Theme management
│       └── mmtheme.h, .cpp        # Theme loading, mmThemeMetaColour()
│
├── po/                             # Internationalization
│   ├── mmex.pot                   # Translation template (2600+ strings)
│   ├── be_BY.po                   # Belarusian translations
│   ├── fr_FR.po                   # French translations
│   ├── de_DE.po                   # German translations
│   ├── es_ES.po                   # Spanish translations
│   ├── ru_RU.po                   # Russian translations
│   ├── it_IT.po                   # Italian translations
│   ├── zh_CN.po                   # Chinese Simplified
│   └── ... (21 total languages)
│
├── resources/
│   ├── master.css                 # CSS for HTML reports
│   ├── sorttable.js               # JavaScript for sortable tables
│   └── kaching.wav                # Transaction sound effect
│
├── CMakeLists.txt                  # Main CMake build configuration
└── NEWS                            # Version history (VERSION_STRING extracted)
```

### Key Directory Purposes

| Directory | Purpose | Key Classes |
|-----------|---------|-------------|
| `src/` | UI controllers, dialogs, panels | `mmGUIFrame`, `mmTransDialog`, `mmCheckingPanel` |
| `src/model/` | Data access layer (DAL) | `Model_Checking`, `Model_Account`, `DB_Table<T>` |
| `src/db/` | Database connection and schema | `mmDBWrapper`, `dbUpgrade` |
| `src/reports/` | Report generation | `mmHTMLBuilder`, `mmReportCashFlow` |
| `src/import_export/` | Data portability | `univCSVDialog`, `qif_import_gui` |
| `po/` | Localization files | `.po`, `.pot` files for gettext |

**Sources:**
- [CMakeLists.txt:1-50]()
- [src/model/allmodel.h]()
- [src/model/DB_Table.h]()
- Repository structure

---

This overview provides the foundation for understanding MoneyManagerEx's architecture. For detailed information about specific subsystems, refer to the linked wiki pages at the beginning of this document.

---

