<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 5 Financial Entity Management · fetched 2026-11-12 -->

# Financial Entity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [po/mmex.pot](po/mmex.pot)
- [src/categdialog.cpp](src/categdialog.cpp)
- [src/categdialog.h](src/categdialog.h)
- [src/constants.cpp](src/constants.cpp)
- [src/constants.h](src/constants.h)
- [src/images_list.cpp](src/images_list.cpp)
- [src/images_list.h](src/images_list.h)
- [src/mmframe.cpp](src/mmframe.cpp)
- [src/mmframe.h](src/mmframe.h)
- [src/mmframereport.cpp](src/mmframereport.cpp)
- [src/model/Model_Category.cpp](src/model/Model_Category.cpp)
- [src/model/Model_Category.h](src/model/Model_Category.h)
- [src/model/Model_Payee.cpp](src/model/Model_Payee.cpp)
- [src/model/Model_Payee.h](src/model/Model_Payee.h)
- [src/payeedialog.cpp](src/payeedialog.cpp)
- [src/payeedialog.h](src/payeedialog.h)
- [src/util.cpp](src/util.cpp)
- [src/util.h](src/util.h)

</details>



## Purpose and Scope

This page provides an overview of the financial entity management system in MoneyManagerEx. Financial entities are the core reference data objects used throughout the application: **categories**, **payees**, **accounts**, **currencies**, and **tags**. These entities are managed through dedicated dialogs and backed by Model classes that handle database persistence and business logic.

For detailed information about specific entity types, see:
- [Category System](#5.1) - Hierarchical category organization
- [Payee Management](#5.2) - Payee records with pattern matching
- [Account Management](#5.3) - Bank accounts, credit cards, investments, etc.
- [Currency System](#5.4) - Multi-currency support and exchange rates

For information about how entities are used in transactions, see [Transaction Management](#4).

---

## System Architecture Overview

The entity management system follows a consistent architectural pattern across all entity types:

```mermaid
graph TB
    subgraph "User Interface Layer"
        MenuBar["Menu Bar<br/>mmframe.cpp"]
        CategDialog["mmCategDialog<br/>Category Management"]
        PayeeDialog["mmPayeeDialog<br/>Payee Management"]
        AcctDialog["mmAccountDialog<br/>Account Management"]
        CurrDialog["mmCurrencyDialog<br/>Currency Management"]
        TagDialog["mmTagDialog<br/>Tag Management"]
    end
    
    subgraph "Business Logic Layer"
        ModelCateg["Model_Category<br/>Category Data & Logic"]
        ModelPayee["Model_Payee<br/>Payee Data & Logic"]
        ModelAcct["Model_Account<br/>Account Data & Logic"]
        ModelCurr["Model_Currency<br/>Currency Data & Logic"]
        ModelTag["Model_Tag<br/>Tag Data & Logic"]
    end
    
    subgraph "Data Layer"
        DB[("SQLite Database<br/>CATEGORY_V1<br/>PAYEE_V1<br/>ACCOUNTLIST_V1<br/>CURRENCYFORMATS_V1<br/>TAG_V1")]
    end
    
    subgraph "Cross-Cutting Concerns"
        Validation["Validation Logic<br/>Usage Checking<br/>Referential Integrity"]
        Search["Search & Filter<br/>Pattern Matching"]
        Hidden["Hidden Status<br/>Active/Inactive Mgmt"]
    end
    
    MenuBar -->|"MENU_ORGCATEGS"| CategDialog
    MenuBar -->|"MENU_ORGPAYEE"| PayeeDialog
    MenuBar -->|"MENU_NEWACCT"| AcctDialog
    MenuBar -->|"MENU_CURRENCY"| CurrDialog
    MenuBar -->|"MENU_ORGTAGS"| TagDialog
    
    CategDialog -->|"CRUD Operations"| ModelCateg
    PayeeDialog -->|"CRUD Operations"| ModelPayee
    AcctDialog -->|"CRUD Operations"| ModelAcct
    CurrDialog -->|"CRUD Operations"| ModelCurr
    TagDialog -->|"CRUD Operations"| ModelTag
    
    ModelCateg --> DB
    ModelPayee --> DB
    ModelAcct --> DB
    ModelCurr --> DB
    ModelTag --> DB
    
    ModelCateg -.->|"Uses"| Validation
    ModelPayee -.->|"Uses"| Validation
    ModelAcct -.->|"Uses"| Validation
    
    CategDialog -.->|"Uses"| Search
    PayeeDialog -.->|"Uses"| Search
    
    CategDialog -.->|"Manages"| Hidden
    PayeeDialog -.->|"Manages"| Hidden
    AcctDialog -.->|"Manages"| Hidden
```

**Sources:** [src/mmframe.cpp:114-116](), [src/mmframe.cpp:139-140](), [src/categdialog.cpp:37-57](), [src/payeedialog.cpp:36-68](), [src/model/Model_Category.h:20-88](), [src/model/Model_Payee.h:21-88]()

---

## Entity Types and Characteristics

| Entity Type | Primary Key | Key Features | Database Table |
|-------------|-------------|--------------|----------------|
| **Category** | `CATEGID` | Hierarchical (parent-child), hidden status, colon-delimited full names | `CATEGORY_V1` |
| **Payee** | `PAYEEID` | Pattern matching, default category, reference numbers, hidden status | `PAYEE_V1` |
| **Account** | `ACCOUNTID` | Multiple types (checking, savings, credit card, etc.), currency, status | `ACCOUNTLIST_V1` |
| **Currency** | `CURRENCYID` | Base currency, exchange rates, historical tracking | `CURRENCYFORMATS_V1` |
| **Tag** | `TAGID` | Simple labels, many-to-many with transactions | `TAG_V1` |

**Sources:** [src/model/Model_Category.h:20-88](), [src/model/Model_Payee.h:21-88]()

---

## Common Entity Management Patterns

### Hidden Status and Filtering

Most entities support a hidden/inactive status that allows users to deactivate entities without deleting them:

```mermaid
graph LR
    User["User Action"]
    Dialog["Entity Dialog<br/>Show All Toggle"]
    Filter["Filter Logic"]
    Display["Display List"]
    
    User -->|"Toggle Show All"| Dialog
    Dialog -->|"m_tbShowAll->GetValue()"| Filter
    Filter -->|"Active Entities"| Display
    Filter -->|"All Entities"| Display
```

- Categories: `Model_Category::is_hidden()` [src/model/Model_Category.cpp:241-246]()
- Payees: `Model_Payee::is_hidden()` [src/model/Model_Payee.cpp:105-108]()
- Accounts: `Model_Account::status_id()` checks for OPEN vs CLOSED status

**Sources:** [src/categdialog.cpp:146-161](), [src/payeedialog.cpp:76-95]()

### Usage Checking and Referential Integrity

Before allowing deletion, the system checks if an entity is referenced by transactions:

```mermaid
graph TD
    DeleteRequest["User Requests<br/>Entity Deletion"]
    CheckUsage["Model::is_used()<br/>Query Transactions"]
    HasRefs{"Referenced by<br/>Transactions?"}
    ShowWarning["Show Warning Dialog<br/>Cannot Delete"]
    ConfirmDelete["Confirm Deletion"]
    DoDelete["Model::remove()"]
    
    DeleteRequest --> CheckUsage
    CheckUsage --> HasRefs
    HasRefs -->|"Yes"| ShowWarning
    HasRefs -->|"No"| ConfirmDelete
    ConfirmDelete --> DoDelete
```

Key methods:
- `Model_Category::is_used(int64 id)` [src/model/Model_Category.cpp:247-257]()
- `Model_Payee::is_used(int64 id)` [src/model/Model_Payee.cpp:109-117]()

**Sources:** [src/model/Model_Category.cpp:247-257](), [src/model/Model_Payee.cpp:109-117]()

### Search and Pattern Matching

Entity dialogs provide search functionality with wildcard support:

- **Simple Search**: Uses `wxString::Matches()` with `*` and `?` wildcards
- **Pattern Matching** (Payees): Supports both wildcards and regex patterns (prefix with `regex:`)

```mermaid
graph LR
    SearchCtrl["wxSearchCtrl<br/>m_maskTextCtrl"]
    TextChanged["EVT_TEXT"]
    FilterLogic["Filter/Match Logic"]
    UpdateDisplay["Refresh Display"]
    
    SearchCtrl -->|"User Types"| TextChanged
    TextChanged --> FilterLogic
    FilterLogic -->|"Wildcard Match"| UpdateDisplay
    FilterLogic -->|"Regex Match"| UpdateDisplay
```

**Sources:** [src/categdialog.cpp:307-310](), [src/payeedialog.cpp:137-142](), [src/model/Model_Payee.cpp:85-103]()

---

## Entity Management Dialogs

### Dialog Class Hierarchy

```mermaid
classDiagram
    class wxDialog {
        <<wxWidgets>>
    }
    
    class mmCategDialog {
        -mmCategDialogTreeCtrl* m_treeCtrl
        -wxSearchCtrl* m_maskTextCtrl
        -wxToggleButton* m_tbShowAll
        +fillControls()
        +OnAdd()
        +OnEdit()
        +OnDelete()
    }
    
    class mmPayeeDialog {
        -wxListView* payeeListBox_
        -wxSearchCtrl* m_maskTextCtrl
        -wxToggleButton* m_tbShowAll
        +fillControls()
        +OnMenuSelected()
    }
    
    class mmEditPayeeDialog {
        -wxTextCtrl* m_payeeName
        -mmComboBoxCategory* m_category
        -wxGrid* m_patternTable
        +fillControls()
        +OnOk()
    }
    
    class mmAccountDialog {
        -wxTextCtrl* accountName_
        -wxChoice* accountType_
        -mmComboBoxCurrency* cbCurrency_
        +fillControls()
        +OnOk()
    }
    
    wxDialog <|-- mmCategDialog
    wxDialog <|-- mmPayeeDialog
    wxDialog <|-- mmEditPayeeDialog
    wxDialog <|-- mmAccountDialog
```

**Sources:** [src/categdialog.h:31-132](), [src/payeedialog.h:35-67](), [src/payeedialog.h:79-128]()

### Menu Integration

Entity management dialogs are accessible from the main application menu:

| Menu Item | Handler | Dialog Class |
|-----------|---------|--------------|
| Tools → Organize Categories | `OnOrgCategories()` | `mmCategDialog` |
| Tools → Organize Payees | `OnOrgPayees()` | `mmPayeeDialog` |
| Tools → Organize Tags | `OnOrgTags()` | `mmTagDialog` |
| Tools → Organize Currencies | `OnCurrency()` | `mmCurrencyDialog` |
| Accounts → New Account | `OnNewAccount()` | `mmAccountDialog` |

**Sources:** [src/mmframe.cpp:114-116](), [src/mmframe.cpp:139-140](), [src/mmframe.cpp:2417-2434]()

---

## Data Model Architecture

### Model Class Pattern

All entity models inherit from `Model<DB_Table>` and follow a singleton pattern:

```mermaid
classDiagram
    class Model~T~ {
        <<template>>
        #wxSQLite3Database* db_
        #Cache cache_
        +instance(db)$
        +instance()$
        +get(id)
        +save(data)
        +remove(id)
        +all()
        +find(conditions)
    }
    
    class Model_Category {
        +full_name(id)$
        +sub_category(data)$
        +sub_tree(data)$
        +is_hidden(id)$
        +is_used(id)$
    }
    
    class Model_Payee {
        +is_hidden(data)$
        +is_used(id)$
        +FilterPayees(pattern)
        +findMatches(text, results)$
    }
    
    class Model_Account {
        +type_id(data)$
        +status_id(data)$
        +balance(data, id)
        +is_used(currency)$
    }
    
    class Model_Currency {
        +GetBaseCurrencySymbol(symbol)$
        +getDayRate(id, date)$
    }
    
    Model~T~ <|-- Model_Category
    Model~T~ <|-- Model_Payee
    Model~T~ <|-- Model_Account
    Model~T~ <|-- Model_Currency
```

**Sources:** [src/model/Model_Category.h:28-88](), [src/model/Model_Payee.h:27-88]()

### Key Model Methods

#### Category Model

- **`full_name(int64 category_id)`**: Returns hierarchical name like "Expenses:Food:Groceries" [src/model/Model_Category.cpp:151-170]()
- **`sub_category(const Data& r)`**: Returns immediate child categories [src/model/Model_Category.cpp:121-127]()
- **`sub_tree(const Data& r)`**: Returns all descendant categories recursively [src/model/Model_Category.cpp:129-142]()

#### Payee Model

- **`findMatches(const wxString& text, std::map<...>& results)`**: Matches text against all payee patterns [src/model/Model_Payee.cpp:85-103]()
- **`FilterPayees(const wxString& pattern)`**: Returns payees matching wildcard pattern [src/model/Model_Payee.cpp:69-83]()

**Sources:** [src/model/Model_Category.cpp:121-170](), [src/model/Model_Payee.cpp:69-103]()

---

## Category System Specifics

### Hierarchical Structure

Categories support unlimited nesting levels with parent-child relationships:

```mermaid
graph TD
    Root["Root Categories<br/>PARENTID = -1"]
    
    Income["Income<br/>CATEGID=1"]
    Expenses["Expenses<br/>CATEGID=2"]
    
    Salary["Salary<br/>CATEGID=3<br/>PARENTID=1"]
    Bonus["Bonus<br/>CATEGID=4<br/>PARENTID=1"]
    
    Food["Food<br/>CATEGID=5<br/>PARENTID=2"]
    Transport["Transport<br/>CATEGID=6<br/>PARENTID=2"]
    
    Groceries["Groceries<br/>CATEGID=7<br/>PARENTID=5"]
    Dining["Dining Out<br/>CATEGID=8<br/>PARENTID=5"]
    
    Root --> Income
    Root --> Expenses
    Income --> Salary
    Income --> Bonus
    Expenses --> Food
    Expenses --> Transport
    Food --> Groceries
    Food --> Dining
```

The full name is constructed with colon delimiter: `"Expenses:Food:Groceries"`

**Sources:** [src/model/Model_Category.cpp:151-170](), [src/categdialog.cpp:162-184]()

### Tree Control Implementation

`mmCategDialogTreeCtrl` extends `wxTreeCtrl` with custom sorting:

```cpp
int mmCategDialogTreeCtrl::OnCompareItems(const wxTreeItemId& item1, const wxTreeItemId& item2)
{
    return CaseInsensitiveLocaleCmp(GetItemText(item1).Lower(),GetItemText(item2).Lower());
}
```

**Sources:** [src/categdialog.cpp:59-70]()

---

## Payee System Specifics

### Pattern Matching for Auto-Assignment

Payees support pattern-based matching for automatic assignment during import:

```mermaid
graph LR
    ImportTxn["Imported Transaction<br/>Description Text"]
    PayeeDB["Payee Database<br/>with Patterns"]
    MatchEngine["Pattern Matching<br/>Wildcard + Regex"]
    Result["Matched Payee<br/>or Null"]
    
    ImportTxn -->|"Description"| MatchEngine
    PayeeDB -->|"PATTERN JSON"| MatchEngine
    MatchEngine --> Result
```

Pattern format stored as JSON in `PAYEE_V1.PATTERN` field:
```json
{
  "1": "walmart*",
  "2": "regex:^amazon\\.com.*",
  "3": "*grocery*"
}
```

The patterns are tested in order, and the first match wins.

**Sources:** [src/payeedialog.cpp:173-195](), [src/model/Model_Payee.cpp:85-103]()

### Payee Dialog Structure

The `mmPayeeDialog` uses a `wxListView` for displaying payee information:

| Column | Field | Description |
|--------|-------|-------------|
| PAYEE_NAME | `PAYEENAME` | Display name |
| PAYEE_HIDDEN | `ACTIVE` | Hidden status (0/1) |
| PAYEE_CATEGORY | `CATEGID` | Default category full name |
| PAYEE_NUMBER | `NUMBER` | Reference number |
| PAYEE_WEBSITE | `WEBSITE` | URL |
| PAYEE_NOTES | `NOTES` | Additional notes |
| PAYEE_PATTERN | `PATTERN` | Match patterns count |
| PAYEE_USED | - | Transaction count |

**Sources:** [src/payeedialog.h:93-103]()

---

## Integration with Transactions

### Entity References in Transactions

```mermaid
graph LR
    subgraph "Transaction Record"
        Txn["Model_Checking::Data<br/>TRANSID"]
    end
    
    subgraph "Entity References"
        Acct["ACCOUNTID<br/>Model_Account"]
        ToAcct["TOACCOUNTID<br/>Model_Account<br/>(for transfers)"]
        Payee["PAYEEID<br/>Model_Payee"]
        Categ["CATEGID<br/>Model_Category"]
    end
    
    subgraph "Additional Links"
        Split["Model_Splittransaction<br/>Multiple CATEGID"]
        Tags["Model_Taglink<br/>Multiple TAGID"]
    end
    
    Txn --> Acct
    Txn --> ToAcct
    Txn --> Payee
    Txn --> Categ
    Txn --> Split
    Txn --> Tags
```

**Sources:** [src/model/Model_Category.cpp:247-257](), [src/model/Model_Payee.cpp:109-117]()

### Usage Queries

When checking if an entity is used, the models query the transaction tables:

```cpp
// Category usage check
bool Model_Category::is_used(int64 id)
{
    return Model_Category::instance().is_used(id, Model_Checking::instance().cache_)
        || Model_Category::instance().is_used(id, Model_Billsdeposits::instance().cache_);
}

// Payee usage check  
bool Model_Payee::is_used(int64 id)
{
    return !Model_Checking::instance().find(PAYEEID(id)).empty()
        || !Model_Billsdeposits::instance().find(PAYEEID(id)).empty();
}
```

**Sources:** [src/model/Model_Category.cpp:247-257](), [src/model/Model_Payee.cpp:109-117]()

---

## Entity Relocation Tools

### Merging and Relocating Entities

MMEX provides tools to merge or relocate entity references in bulk:

```mermaid
graph TD
    Relocate["Relocation Dialog<br/>MENU_*_RELOCATION"]
    Select["Select Source<br/>and Destination"]
    Confirm["Confirm Operation"]
    Update["Update All<br/>Transaction References"]
    Delete["Delete Source<br/>Entity (optional)"]
    
    Relocate --> Select
    Select --> Confirm
    Confirm --> Update
    Update --> Delete
```

Available relocation dialogs:
- `mmRelocateCategoryDialog` - Merge categories [src/mmframe.cpp:160]()
- `mmRelocatePayeeDialog` - Merge payees [src/mmframe.cpp:161]()
- `mmRelocateTagDialog` - Merge tags [src/mmframe.cpp:162]()

**Sources:** [src/mmframe.cpp:160-162]()

---

## Database Schema

### Core Entity Tables

```mermaid
erDiagram
    CATEGORY_V1 {
        INTEGER CATEGID PK
        TEXT CATEGNAME
        INTEGER PARENTID FK
        INTEGER ACTIVE
    }
    
    PAYEE_V1 {
        INTEGER PAYEEID PK
        TEXT PAYEENAME
        INTEGER CATEGID FK
        TEXT NUMBER
        TEXT WEBSITE
        TEXT NOTES
        INTEGER ACTIVE
        TEXT PATTERN
    }
    
    ACCOUNTLIST_V1 {
        INTEGER ACCOUNTID PK
        TEXT ACCOUNTNAME
        TEXT ACCOUNTTYPE
        TEXT ACCOUNTNUM
        TEXT STATUS
        INTEGER CURRENCYID FK
        INTEGER FAVORITEACCT
    }
    
    CURRENCYFORMATS_V1 {
        INTEGER CURRENCYID PK
        TEXT CURRENCYNAME
        TEXT CURRENCY_SYMBOL
        TEXT BASECONVRATE
    }
    
    CHECKINGACCOUNT_V1 {
        INTEGER TRANSID PK
        INTEGER ACCOUNTID FK
        INTEGER TOACCOUNTID FK
        INTEGER PAYEEID FK
        INTEGER CATEGID FK
    }
    
    CATEGORY_V1 ||--o{ CATEGORY_V1 : "parent-child"
    CATEGORY_V1 ||--o{ PAYEE_V1 : "default category"
    CATEGORY_V1 ||--o{ CHECKINGACCOUNT_V1 : "categorizes"
    PAYEE_V1 ||--o{ CHECKINGACCOUNT_V1 : "pays to"
    ACCOUNTLIST_V1 ||--o{ CHECKINGACCOUNT_V1 : "from account"
    ACCOUNTLIST_V1 ||--o{ CHECKINGACCOUNT_V1 : "to account"
    CURRENCYFORMATS_V1 ||--o{ ACCOUNTLIST_V1 : "denominated in"
```

**Sources:** Database schema defined in [src/db/DB_Table_Category_V1.h](), [src/db/DB_Table_Payee_V1.h]()

---

## Best Practices for Entity Management

1. **Use Hidden Status**: Deactivate unused entities instead of deleting them to maintain historical data integrity
2. **Hierarchical Categories**: Organize categories with meaningful hierarchy for better reporting
3. **Payee Patterns**: Define patterns in order from most specific to most general
4. **Default Categories**: Assign default categories to frequently-used payees for faster transaction entry
5. **Search Before Creating**: Use the search functionality to avoid creating duplicate entities

**Sources:** [src/categdialog.cpp:146-161](), [src/payeedialog.cpp:173-195]()

---

